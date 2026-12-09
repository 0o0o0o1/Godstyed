--!nonstrict
-- 카메라 막힘 보정 (공용 패키지 Controllers 의 모듈 CameraOcclusionController, 모든 place)
-- 건물 메시는 충돌이 꺼져 있고, 걷는 충돌은 투명 상자(건물 안 Collision / Colliders 폴더)가 맡는다.
-- 로블록스 기본 카메라(Poppercam)는 "충돌 켜짐 + 투명도 0.25 미만" 만 벽으로 보므로 둘 다 무시하고
-- 천장·벽을 뚫고 나가 2층 바닥 윗면이 보였다 (2026-12-09).
-- 기본 카메라가 자리를 잡은 뒤(Camera 순서 + 2), 초점 → 카메라 사이를 투명 충돌 상자로만 구 캐스트해서
-- 걸리면 카메라를 그 앞으로 당긴다. 기본 카메라는 매 프레임 줌 값으로 다시 계산하므로 줌 상태는 그대로.
-- 원본: 저장소 scripts/packages/Controllers/CameraOcclusionController.lua (패키지 코드는 마을 place 에서만 수정, CLAUDE.md)

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local CameraOcclusionController = {}

local BIND_NAME = "CameraOcclusionFix"
local FOLDER_NAMES = { Collision = true, Colliders = true }
local RADIUS = 0.4 -- 근평면이 벽을 비집고 나가지 않을 만큼
local MIN_DIST = 0.5 -- 이보다 가까이는 당기지 않음 (1인칭)
local FADE_START = 2 -- 이 거리 안으로 당겨지면 내 캐릭터를 흐리게 (기본 카메라는 당기기 전 거리로 판단하므로)

local folders = {}
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.RespectCanCollide = true
params.IgnoreWater = true

local function refreshFilter()
	local list = {}
	for f in pairs(folders) do
		if f.Parent then
			table.insert(list, f)
		else
			folders[f] = nil
		end
	end
	params.FilterDescendantsInstances = list
end

local function watch(inst)
	if inst:IsA("Folder") and FOLDER_NAMES[inst.Name] and not folders[inst] then
		folders[inst] = true
		refreshFilter()
	end
end

-- 내 캐릭터 흐리게 (당겨졌을 때만, 기본 카메라가 매 프레임 값을 다시 쓰므로 되돌릴 필요 없음)
local fadeParts, fadeChar = {}, nil
local function fadeCharacter(char, alpha)
	if char ~= fadeChar then
		fadeChar = char
		fadeParts = {}
		for _, d in ipairs(char:GetDescendants()) do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(fadeParts, d)
			end
		end
	end
	for _, p in ipairs(fadeParts) do
		if p.Parent and p.LocalTransparencyModifier < alpha then
			p.LocalTransparencyModifier = alpha
		end
	end
end

local function update()
	local cam = workspace.CurrentCamera
	if not cam or cam.CameraType ~= Enum.CameraType.Custom then
		return
	end
	if #params.FilterDescendantsInstances == 0 then
		return
	end
	local focus = cam.Focus.Position
	local camCf = cam.CFrame
	local offset = camCf.Position - focus
	local dist = offset.Magnitude
	if dist <= MIN_DIST + 0.05 then
		return
	end
	local dir = offset.Unit
	local char = Players.LocalPlayer.Character
	local hit = workspace:Spherecast(focus, RADIUS, offset, params)
	if not hit then
		return
	end
	local newDist = math.max(hit.Distance, MIN_DIST)
	if newDist >= dist then
		return
	end
	cam.CFrame = camCf.Rotation + focus + dir * newDist
	if char and newDist < FADE_START then
		fadeCharacter(char, math.clamp(1 - (newDist - MIN_DIST) / (FADE_START - MIN_DIST), 0, 1))
	end
end

function CameraOcclusionController.init()
	for _, d in ipairs(workspace:GetDescendants()) do
		watch(d)
	end
	refreshFilter()
	workspace.DescendantAdded:Connect(watch)
	workspace.DescendantRemoving:Connect(function(d)
		if folders[d] then
			folders[d] = nil
			task.defer(refreshFilter)
		end
	end)
	RunService:BindToRenderStep(BIND_NAME, Enum.RenderPriority.Camera.Value + 2, update)
end

return CameraOcclusionController
