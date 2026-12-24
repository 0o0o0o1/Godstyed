--!nonstrict
-- 떨어짐 되돌리기 (모든 맵. 2026-12-24 Raid 에서 떼어 냄 — 마을·Town2 에서도 되게)
-- 맵 밖으로 나가지는 것은 버그지만, 그래도 떨어지면 체력을 깎지 않고 마지막으로 서 있던 땅으로 돌려보낸다.
-- 서버가 INTERVAL 마다 본다. 마지막 땅보다 DEPTH 아래이고 그 밑에 아무것도 없을 때만 되돌린다
--   (밑에 땅이 있으면 구덩이·아래층으로 내려가는 중이니 그대로 둔다)
-- 다른 코드에서 쓰기:
--   FallRescue.set(플레이어, 땅 위치)  땅이 아직 안 불려 왔을 수 있는 먼 곳으로 옮길 때 (Raid 도착).
--     탑 층 이동처럼 땅 바로 위로 옮기면 0.4초 안에 새 자리를 기억하므로 안 불러도 된다
--   FallRescue.get(플레이어)           지금 캐릭터가 마지막으로 서 있던 땅 (없으면 nil). Raid 가 사망 상자 자리에 쓴다

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간
local task = GameClock.task
local Players = game:GetService("Players")

local INTERVAL = 0.2 -- 검사 간격(초)
local SAFE_RAY = 8 -- 루트에서 이 거리 안에 땅이 있으면 서 있는 것
local RETURN_HEIGHT = 5 -- 땅에서 이만큼 위에 놓는다
local DESTROY_MARGIN = 40 -- 캐릭터가 지워지는 높이(FallenPartsDestroyHeight)까지 이만큼 남으면 DEPTH 만큼 안 떨어졌어도 본다 (바닥이 아주 낮은 맵)

local FallRescue = {}
FallRescue.DEPTH = 60 -- 마지막으로 선 땅보다 이만큼 아래면 떨어진 것으로 의심한다

local states = {} -- [Player] = { character, safe = Vector3?, candidate = Vector3? (한 번 더 확인하면 safe) }. 캐릭터가 바뀌면 새로 시작

local function stateOf(player: Player)
	local state = states[player]
	if not state or state.character ~= player.Character then
		state = { character = player.Character, safe = nil, candidate = nil }
		states[player] = state
	end
	return state
end

function FallRescue.get(player: Player): Vector3?
	local state = states[player]
	return if state and state.character == player.Character then state.safe else nil
end

function FallRescue.set(player: Player, spot: Vector3)
	if player.Parent then
		local state = stateOf(player)
		state.safe, state.candidate = spot, nil
	end
end

local function update()
	if GameClock.isPaused() then
		return
	end
	local ignore = {}
	for _, name in { "Enemies", "Drops", "DeathChests" } do
		local folder = workspace:FindFirstChild(name)
		if folder then
			table.insert(ignore, folder)
		end
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignore, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	params.IgnoreWater = true
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not (humanoid and root) or humanoid.Health <= 0 or root.Anchored then
			continue
		end
		local state = stateOf(player)
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -SAFE_RAY, 0), params)
		if hit then
			-- 평평하고 고정된 마른 땅만 (물·용암·움직이는 파트 제외). 두 번 연속(0.2초)이어야 기억한다
			if hit.Normal.Y > 0.7 and (hit.Instance == workspace.Terrain or hit.Instance.Anchored) and hit.Material ~= Enum.Material.Neon and not character:GetAttribute("WaterSpeedMult") then
				if state.candidate then
					state.safe = state.candidate
				end
				state.candidate = hit.Position
			else
				state.candidate = nil
			end
			continue
		end
		state.candidate = nil
		local safe = state.safe
		if not safe or root.Position.Y > math.max(safe.Y - FallRescue.DEPTH, workspace.FallenPartsDestroyHeight + DESTROY_MARGIN) then
			continue
		end
		local depth = root.Position.Y - workspace.FallenPartsDestroyHeight
		if depth > 0 and workspace:Raycast(root.Position, Vector3.new(0, -depth, 0), params) then
			continue -- 아래에 땅이 있다 (구덩이로 내려가는 중)
		end
		character:PivotTo(CFrame.new(safe + Vector3.new(0, RETURN_HEIGHT, 0)) * root.CFrame.Rotation)
		root.AssemblyLinearVelocity = Vector3.zero
		root.AssemblyAngularVelocity = Vector3.zero
	end
end

function FallRescue.init()
	Players.PlayerRemoving:Connect(function(player)
		states[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(INTERVAL)
			local ok, err = pcall(update)
			if not ok then
				warn("[FallRescue] " .. tostring(err))
			end
		end
	end)
end

return FallRescue
