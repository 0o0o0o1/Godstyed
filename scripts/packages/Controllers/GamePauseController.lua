--!nonstrict
-- 게임 전체 일시정지 — 내 화면의 세상 멈추기 (2026-12-02, 보스 등장 연출)
-- 상태는 Shared.Util.GameClock (서버가 Workspace 속성 GamePausedAt 으로 알림). 멈출 때:
--   내 캐릭터 몸통 Anchored (속도 기억), Workspace 의 모든 애니메이션 트랙 속도 0, ParticleEmitter.TimeScale 0, 재생 중인 소리 Pause
--   풀릴 때 모두 원래대로 (멈춘 곳에서 이어서)
-- 빼는 것: 보스 등장 연출 효과(Camera.BossEventFx), 연출의 보스(모델 속성 BossEvent). 음악·연출 소리는 Workspace 밖이라 그대로
-- 스킬·전투 코드의 시간·Tween·프레임 루프는 각 모듈이 GameClock 으로 가려서 멈춘다. 입력은 Skill/Combat/MovementController 가 버린다

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameClock = require(ReplicatedStorage.Shared.Util.GameClock)

local player = Players.LocalPlayer

local GamePauseController = {}

local held = nil -- { root, tracks, emitters, sounds }

local function rootsToFreeze(): { Instance }
	local list = {}
	local camera = workspace.CurrentCamera
	for _, child in workspace:GetChildren() do
		if child == camera then
			for _, c in child:GetChildren() do
				if c.Name ~= "BossEventFx" then
					table.insert(list, c)
				end
			end
		elseif child.Name == "Enemies" and child:IsA("Folder") then
			for _, m in child:GetChildren() do
				if not m:GetAttribute("BossEvent") then
					table.insert(list, m)
				end
			end
		elseif not child:IsA("Terrain") then
			table.insert(list, child)
		end
	end
	table.insert(list, workspace.Terrain) -- 대시 효과 등이 Terrain 아래 Attachment 에 붙는다
	return list
end

local function freezeOne(inst: Instance, h)
	if inst:IsA("ParticleEmitter") then
		if inst.TimeScale ~= 0 then
			table.insert(h.emitters, { inst, inst.TimeScale })
			inst.TimeScale = 0
		end
	elseif inst:IsA("Sound") then
		if inst.IsPlaying then
			table.insert(h.sounds, inst)
			inst:Pause()
		end
	elseif inst:IsA("Animator") then
		for _, track in inst:GetPlayingAnimationTracks() do
			table.insert(h.tracks, { track, track.Speed })
			track:AdjustSpeed(0)
		end
	end
end

local function onPaused()
	if held then
		return
	end
	local h = { root = nil, linear = nil, tracks = {}, emitters = {}, sounds = {} }
	held = h
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") and not root.Anchored then
		h.root, h.linear = root, root.AssemblyLinearVelocity
		root.Anchored = true
	end
	for _, r in rootsToFreeze() do
		freezeOne(r, h)
		for _, d in r:GetDescendants() do
			freezeOne(d, h)
		end
	end
end

local function onResumed()
	local h = held
	held = nil
	if not h then
		return
	end
	if h.root and h.root.Parent then
		h.root.Anchored = false
		h.root.AssemblyLinearVelocity = h.linear
	end
	for _, t in h.tracks do
		if t[1].IsPlaying then
			t[1]:AdjustSpeed(t[2])
		end
	end
	for _, e in h.emitters do
		if e[1].Parent then
			e[1].TimeScale = e[2]
		end
	end
	for _, s in h.sounds do
		if s.Parent then
			s:Resume()
		end
	end
end

function GamePauseController.init()
	GameClock.Paused:Connect(onPaused)
	GameClock.Resumed:Connect(onResumed)
	-- 멈춘 동안 새로 생긴 내 캐릭터도 고정
	player.CharacterAdded:Connect(function(character)
		local root = character:WaitForChild("HumanoidRootPart", 5)
		if held and root and root:IsA("BasePart") and not root.Anchored and character == player.Character then
			held.root, held.linear = root, Vector3.zero
			root.Anchored = true
		end
	end)
	if GameClock.isPaused() then
		task.defer(onPaused) -- 멈춘 동안 들어옴
	end
end

return GamePauseController
