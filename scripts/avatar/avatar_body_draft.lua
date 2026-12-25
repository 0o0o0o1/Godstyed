--!strict
-- ⚠ 초안 (2026-12-26). Studio 에서 한 번도 돌려 보지 않음. 게임에 없음.
--   시험해서 맞으면 Services 패키지의 AvatarBody 로 넣고, 원본을 scripts/packages/Services/AvatarBody.lua 로 옮긴 뒤 이 파일은 지울 것.
-- 모든 플레이어의 몸을 네모 R15 (시험용 몸 workspace.AnimRig 과 같은 치수) 로, 옷을 게임 작업복으로 통일한다.
-- 얼굴·머리·모자·눈썹·속눈썹·화장·피부색은 플레이어 것을 그대로 둔다.
--
-- AvatarRules (Humanoid:ApplyAvatarRulesAsync) 를 안 쓰는 까닭: 옷 칸이 Shirt·Pants "에셋" ID 만 받음 (우리 것은 그림 = Image, 옷 에셋 등록은 한 벌에 80 Robux),
--   깊이(DepthScale) 를 못 정함, 적용할 때마다 게임 전체의 StarterPlayer.AllowCustomAnimations 가 바뀜.

local AvatarBody = {}

local SHIRT, PANTS = "", "" -- TODO: 그룹으로 올린 Workwear_Shirt · Workwear_Pants 그림 ID (rbxassetid://...)

-- TODO: AnimRig 의 Humanoid 에 적용된 값을 읽어 채울 것 ("부위 0 + 크기 1" 이 AnimRig 과 같다고 짐작하지 말 것)
local SCALE = { HeightScale = 1, WidthScale = 1, DepthScale = 1, HeadScale = 1, BodyTypeScale = 0, ProportionScale = 0 }
local BODY = { "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" } -- Head 는 안 건드림 (0 으로 하면 움직이는 얼굴이 사라짐)

local KEEP = {
	[Enum.AccessoryType.Hat] = true,
	[Enum.AccessoryType.Hair] = true, -- 입체 머리카락(레이어드)도 이 종류라 IsLayered 로 거르면 안 됨
	[Enum.AccessoryType.Face] = true,
	[Enum.AccessoryType.Eyebrow] = true,
	[Enum.AccessoryType.Eyelash] = true,
}

-- 플레이어 모습 → 게임 모습 (원본은 안 바꿈). 시험에서 다른 유저의 모습도 이 함수에 넣어 볼 것.
function AvatarBody.convert(source: HumanoidDescription): HumanoidDescription
	local d = source:Clone()
	for _, name in BODY do
		(d :: any)[name] = 0
	end
	for name, value in SCALE do
		(d :: any)[name] = value
	end
	d.Shirt, d.Pants, d.GraphicTShirt = 0, 0, 0
	d.UseAvatarSettings = false
	for _, child in d:GetChildren() do
		if child:IsA("AccessoryDescription") and not KEEP[child.AccessoryType] then
			child:Destroy()
		end
	end
	return d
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

-- 태어날 때마다 한 번. 실패해도 BodyReady 는 달아 준다 (안 달면 방어구가 영영 안 입혀짐).
function AvatarBody.apply(character: Model)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.RigType == Enum.HumanoidRigType.R15 then
		local ok, err = pcall(function()
			humanoid:ApplyDescriptionAsync(AvatarBody.convert(humanoid:GetAppliedDescription()))
		end)
		if not ok then
			warn("[AvatarBody] 몸 바꾸기 실패:", err)
		end
		dress(character)
	end
	character:SetAttribute("BodyReady", true)
end

return AvatarBody
