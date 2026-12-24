--!nonstrict
-- 게임 전체 일시정지 — 서버 쪽 세상 멈추기 (2026-12-02, 보스 등장 연출)
-- 시간은 Shared.Util.GameClock (멈춤·풀림은 BossEvent 가 부른다). 여기서는 물리·애니메이션만:
--   적(workspace.Enemies, 은신 분신 제외) 몸통을 Anchored 로 고정하고 속도를 기억 → 풀릴 때 되돌림
--   서버가 틀고 있는 애니메이션 트랙(적·플레이어 캡터) 속도 0 → 풀릴 때 원래 속도
-- 보스 등장 연출의 보스(모델 속성 BossEvent)는 건드리지 않는다 (연출이 직접 올리고 푼다)
-- 플레이어 캐릭터는 각자 클라이언트가 고정 (Controllers.GamePauseController, 물리 주인이 클라이언트)
-- 입력(공격·스킬·대시)은 Combat·Skill·Movement 가 GameClock.isPaused() 면 버린다
-- Studio 테스트: ServerStorage.GamePauseDebug (BindableFunction) :Invoke("pause") / ("resume") / ("state")

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local GameClock = require(ReplicatedStorage.Shared.Util.GameClock)

local GamePause = {}

local heldRoots = {} -- { { part, linear, angular } }
local heldTracks = {} -- { { track, speed } }

local function holdTracks(model: Instance)
	for _, animator in model:GetDescendants() do
		if animator:IsA("Animator") then
			for _, track in animator:GetPlayingAnimationTracks() do
				table.insert(heldTracks, { track, track.Speed })
				track:AdjustSpeed(0)
			end
		end
	end
end

local function onPaused()
	local enemies = workspace:FindFirstChild("Enemies")
	for _, model in enemies and enemies:GetChildren() or {} do
		if model:IsA("Model") and not model:GetAttribute("BossEvent") then
			local root = model:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") and not root.Anchored then
				table.insert(heldRoots, { root, root.AssemblyLinearVelocity, root.AssemblyAngularVelocity })
				root.Anchored = true
			end
			holdTracks(model)
		end
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			holdTracks(player.Character)
		end
	end
end

local function onResumed()
	local roots, tracks = heldRoots, heldTracks
	heldRoots, heldTracks = {}, {}
	for _, h in roots do
		local root = h[1]
		if root.Parent then
			root.Anchored = false
			pcall(root.SetNetworkOwner, root, nil) -- 고정을 풀면 소유권이 자동으로 돌아가므로 다시 서버 소유로
			root.AssemblyLinearVelocity = h[2]
			root.AssemblyAngularVelocity = h[3]
		end
	end
	for _, h in tracks do
		local track = h[1]
		if track.IsPlaying then
			track:AdjustSpeed(h[2])
		end
	end
end

local function setupDebug()
	if not RunService:IsStudio() then
		return
	end
	local fn = Instance.new("BindableFunction")
	fn.Name = "GamePauseDebug"
	fn.OnInvoke = function(action: string)
		if action == "pause" then
			GameClock.pause("debug")
		elseif action == "resume" then
			GameClock.resume("debug")
		end
		return GameClock.isPaused()
	end
	fn.Parent = ServerStorage
end

function GamePause.init()
	GameClock.Paused:Connect(onPaused)
	GameClock.Resumed:Connect(onResumed)
	setupDebug()
end

return GamePause
