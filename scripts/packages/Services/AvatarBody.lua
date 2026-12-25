--!strict
-- 모든 플레이어를 네모 몸 R15 (시험용 몸 workspace.AnimRig 과 같은 치수) + 게임 작업복으로 태어나게 한다. (2026-12-26 사용자 결정)
--   얼굴·머리·머리카락·모자·눈썹·화장·피부색은 플레이어 것 그대로. 옷과 등·허리·어깨·목·앞 장식은 뺀다 (방어구와 겹침).
--   까닭: 공격·걷기 동작이 AnimRig 의 팔다리 길이에 맞춰져 있어, 몸이 다르면 발이 바닥에 묻히고 미끄러진다.
--
-- [태어난 뒤 갈아입히지 않고 처음부터 네모로 불러오는 까닭]
--   ApplyDescriptionAsync 는 부위 14개를 새것으로 갈아 끼워서, 그 부위에 붙은 무기·방어구·잔상이 떨어진다.
--   그래서 로블록스의 자동 불러오기(CharacterAutoLoads)를 끄고 여기서 직접 불러온다 → 몸을 다시 불러올 때는 항상 AvatarBody.spawn 을 쓸 것
--   (player:LoadCharacterAsync() 를 바로 부르면 자기 몸으로 태어난다). 부활 시간은 그대로 Players.RespawnTime.
-- [시작 순서] Data.init 첫 줄에서 부른다. 서버가 코드를 받는 몇 초 사이에 먼저 들어온 사람은 자기 몸으로 이미 태어나 있으므로,
--   다른 서비스가 그 몸에 무언가 붙이기 전에 치우고 새로 불러와야 한다.
-- [AvatarRules 를 안 쓰는 까닭] 옷 칸이 옷 "에셋" 만 받음(우리 것은 그림), 깊이를 못 정함, 게임 전체의 AllowCustomAnimations 를 바꿈.

local Players = game:GetService("Players")

local AvatarBody = {}

-- 작업복 그림 (scripts/avatar/workwear.py, 그룹 소유)
local SHIRT = "rbxassetid://133026332792587"
local PANTS = "rbxassetid://134545761029324"

-- AnimRig 의 Humanoid 에서 읽은 값. 부위 0 = 로블록스 기본 네모
local SCALE = { HeightScale = 1, WidthScale = 1, DepthScale = 1, HeadScale = 1, BodyTypeScale = 0.3, ProportionScale = 1 }
local BODY = { "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" } -- Head 는 안 건드림 (0 으로 하면 움직이는 얼굴이 사라짐)
local TORSO_SIZE = Vector3.new(1.943, 1.698, 1.004) -- 제대로 네모인지 확인용
local LEG_LENGTH = 1.363
local TOLERANCE = 0.05
local SKIN = Color3.fromRGB(204, 142, 105) -- 모습을 못 받았을 때만

-- 남기는 장식. 입체 머리카락(레이어드)도 Hair 라서 IsLayered 로 거르면 안 된다
local KEEP = {
	[Enum.AccessoryType.Hat] = true,
	[Enum.AccessoryType.Hair] = true,
	[Enum.AccessoryType.Face] = true,
	[Enum.AccessoryType.Eyebrow] = true,
	[Enum.AccessoryType.Eyelash] = true,
}

local FETCH_TRIES = 3
local NO_RESPAWN = 1000 -- RespawnTime 이 이보다 길면 자동 부활이 없는 맵 (레이드: Raid.Revive 가 1e6 으로 둠)

local looks: { [Player]: HumanoidDescription } = {} -- 바꿔 둔 모습 (다시 태어날 때 또 받지 않게)
local loading: { [Player]: boolean } = {}
local corrected: { [Player]: boolean } = {}

-- 플레이어 모습 → 게임 모습 (원본은 안 바꿈)
function AvatarBody.convert(source: HumanoidDescription): HumanoidDescription
	local look = source:Clone()
	for _, name in BODY do
		(look :: any)[name] = 0
	end
	for name, value in SCALE do
		(look :: any)[name] = value
	end
	look.Shirt, look.Pants, look.GraphicTShirt = 0, 0, 0
	for _, child in look:GetChildren() do
		if child:IsA("AccessoryDescription") and not KEEP[child.AccessoryType] then
			child:Destroy()
		end
	end
	return look
end

local function plainLook(): HumanoidDescription
	local look = AvatarBody.convert(Instance.new("HumanoidDescription"))
	for _, name in { "HeadColor", "TorsoColor", "LeftArmColor", "RightArmColor", "LeftLegColor", "RightLegColor" } do
		(look :: any)[name] = SKIN
	end
	return look
end

-- 플레이어의 모습을 받아 바꾼다. 못 받으면 민머리 기본 모습 (기억해 두지 않으니 다음에 태어날 때 다시 받아 본다)
local function lookOf(player: Player): HumanoidDescription
	local known = looks[player]
	if known then
		return known
	end
	if player.UserId > 0 then -- 두 명 시험의 가짜 플레이어는 음수
		for try = 1, FETCH_TRIES do
			local ok, result = pcall(Players.GetHumanoidDescriptionFromUserIdAsync, Players, player.UserId)
			if ok then
				local look = AvatarBody.convert(result)
				if player.Parent then
					looks[player] = look
				end
				return look
			end
			warn(("[AvatarBody] %s 모습 받기 실패 (%d/%d): %s"):format(player.Name, try, FETCH_TRIES, tostring(result)))
			if try < FETCH_TRIES then
				task.wait(0.5 * try)
			end
		end
	end
	return plainLook()
end

-- 네모 몸으로 (다시) 태어나게 한다. 끝날 때까지 기다리고, 오류를 내지 않는다 (결제 부활 도중에 부름).
-- source: 이 모습으로 (시험용. 보통은 비움)
function AvatarBody.spawn(player: Player, source: HumanoidDescription?)
	if source then
		looks[player] = AvatarBody.convert(source)
	end
	if loading[player] or not player.Parent then
		return
	end
	loading[player] = true
	local ok, err = pcall(function()
		player:LoadCharacterWithHumanoidDescriptionAsync(lookOf(player))
	end)
	if not ok and player.Parent then
		warn(("[AvatarBody] %s 불러오기 실패, 기본 모습으로: %s"):format(player.Name, tostring(err)))
		ok = pcall(function()
			player:LoadCharacterWithHumanoidDescriptionAsync(plainLook())
		end)
		if not ok and player.Parent then
			pcall(player.LoadCharacterAsync, player) -- 몸이 없는 것보다는 자기 몸이 낫다
		end
	end
	loading[player] = nil
end

local function dress(character: Model)
	for _, child in character:GetChildren() do
		if child:IsA("Shirt") or child:IsA("Pants") or child:IsA("ShirtGraphic") then
			child:Destroy()
		end
	end
	local shirt, pants = Instance.new("Shirt"), Instance.new("Pants")
	shirt.ShirtTemplate, pants.PantsTemplate = SHIRT, PANTS
	shirt.Parent, pants.Parent = character, character
end

local function isSquare(character: Model): boolean
	local torso = character:FindFirstChild("UpperTorso") :: BasePart?
	local leg = character:FindFirstChild("LeftUpperLeg") :: BasePart?
	return torso ~= nil
		and leg ~= nil
		and (torso.Size - TORSO_SIZE).Magnitude < TOLERANCE
		and math.abs(leg.Size.Y - LEG_LENGTH) < TOLERANCE
end

local function onCharacter(player: Player, character: Model)
	dress(character)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if not humanoid then
		return
	end
	-- 죽거나, 죽지 않았는데 몸이 지워졌으면 다시 태어난다 (자동 불러오기를 껐으니 여기서 안 하면 몸 없이 남음)
	local gone = false
	local function comeBack()
		if gone then
			return
		end
		gone = true
		local delay = Players.RespawnTime
		if delay > NO_RESPAWN then
			return
		end
		task.wait(delay)
		if player.Parent and (player.Character == character or not player.Character) then
			AvatarBody.spawn(player)
		end
	end
	humanoid.Died:Once(comeBack)
	character.AncestryChanged:Connect(function()
		if not character:IsDescendantOf(workspace) then
			comeBack()
		end
	end)
	-- 자동 불러오기를 끄는 순간에 이미 오고 있던 자기 몸이 늦게 도착했으면 한 번만 다시 부른다.
	-- 다시 불러도 네모가 아니면 그 place 의 Avatar Settings 가 몸 크기를 바꾸는 것
	if not isSquare(character) then
		local torso = character:FindFirstChild("UpperTorso") :: BasePart?
		warn(("[AvatarBody] %s 의 몸이 네모가 아님: 윗몸 %s"):format(player.Name, if torso then tostring(torso.Size) else "없음"))
		if not corrected[player] and not loading[player] then
			corrected[player] = true
			AvatarBody.spawn(player)
		end
	end
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	AvatarBody.spawn(player)
end

local started = false

-- Data.init 이 먼저 부르고, 서버 Main 이 차례대로 부를 때 한 번 더 불린다
function AvatarBody.init()
	if started then
		return
	end
	started = true
	Players.CharacterAutoLoads = false
	Players.PlayerAdded:Connect(onPlayer)
	Players.PlayerRemoving:Connect(function(player)
		looks[player], loading[player], corrected[player] = nil, nil, nil
	end)
	for _, player in Players:GetPlayers() do
		local early = player.Character
		if early then
			player.Character = nil
			early:Destroy()
		end
		task.spawn(onPlayer, player)
	end
end

return AvatarBody
