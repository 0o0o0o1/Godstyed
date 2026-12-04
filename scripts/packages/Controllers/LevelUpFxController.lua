--!strict
-- 레벨업 이펙트 (캐릭터 주변, 모든 플레이어에게 보임). 기획: 인수인계 "레벨업 이펙트 — 기획 확정" (2026-12-03)
-- 색 = 금빛 불씨 (LV 배지 금빛 → 끝은 주황·녹슨 붉은빛), 빛 기둥 없음. 화면 쪽(배너·배지)은 따로.
-- 트리거: 플레이어 속성 Level(서버 Level 서비스가 넣음)이 올라갈 때. 처음 값이 들어올 때(접속·이동)는 무시.
-- 다른 플레이어의 레벨업은 작게(OTHER_SCALE). 휴대폰은 불씨 수를 줄임.
-- 시간표: 0.0 발밑 금빛 충격파 고리(플립북) + 도넛 연기 고리(플립북) + 소리 + 바깥으로 튀는 불씨 / 0.05 따뜻한 빛 0.35초
--         0.1~1.2 몸 둘레 나선으로 솟는 불씨·재 / 0.1~1.0 몸 금빛 테두리(Highlight)
-- 시트: Blender scripts/vfx_levelup.py (LevelUpRing 8x8 칸128 0.6초, LevelUpEmber 4x4 칸64 반복, LevelUpSmoke 8x8 칸128 1.2초). ID = exports/texture_ids.json VFX.LevelUp
-- 원본: 저장소 scripts/packages/Controllers/LevelUpFxController.lua

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local VfxKit = require(script.Parent.SkillController.VfxKit)
local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 보스 등장 일시정지 중이면 풀린 뒤에 (배너·HUD 연출과 같이)

local LevelUpFxController = {}

local TEX = {
	ring = "rbxassetid://131025345436263", -- LevelUpRing v3 8x8 (칸 128). v2 100897520814534 은 안쪽 꼬리가 진해 판 안이 크림색으로 차 보였음
	ember = "rbxassetid://135073716157347", -- LevelUpEmber 4x4 (칸 64) 반복
	smoke = "rbxassetid://127535842436726", -- LevelUpSmoke 8x8 (칸 128) 1.2초: 한 줄로 이어진 도넛 연기 고리 (시트 끝 중심 반지름 0.8)
}
-- 레벨업 소리 (2026-12-04 사용자 선택 "B"): Rewards Level Up - Next Tier(Los Calientes Studio) + 같은 소리 반 속도(한 옥타브 낮고 2배 길게)
-- 내 레벨업은 화면 가운데서(위치 없음), 다른 플레이어는 그 캐릭터 자리에서 작게(OTHER_VOLUME)
local SOUND_ID = "rbxassetid://134821092416328"
local SOUND_LAYERS = { { volume = 0.55, speed = 1 }, { volume = 0.5, speed = 0.5 } }
local OTHER_VOLUME = 0.6
local GOLD = Color3.fromRGB(255, 196, 96)
local EMBER_COLOR = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 236, 170)),
	ColorSequenceKeypoint.new(0.35, Color3.fromRGB(255, 170, 60)),
	ColorSequenceKeypoint.new(0.75, Color3.fromRGB(210, 80, 30)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(110, 30, 18)),
})
local ASH_COLOR = ColorSequence.new(Color3.fromRGB(70, 60, 56), Color3.fromRGB(40, 36, 34))

local RING_RADIUS = 6 -- 충격파 고리 다 퍼졌을 때 반지름 (지름 12)
local RING_TIME = 0.6 -- 시트 64칸 재생 시간
local OTHER_SCALE = 0.7 -- 다른 플레이어 레벨업 크기·개수 배율
local SPIRAL_TIME = 1.1 -- 나선 불씨가 발에서 머리 위까지 오르는 시간
local SPIRAL_ARMS = 3

local isPhone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

local function playAt(character: Model, isMine: boolean, timeScale: number?)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local size = if isMine then 1 else OTHER_SCALE
	local amount = size * (if isPhone then 0.6 else 1)
	local ctx = VfxKit.begin("LevelUpFx", 3, timeScale)
	local ground = VfxKit.ground(root.Position, { character })

	-- 0.0 금빛 충격파 고리: 바닥에 눕힌 판 + 플립북 (시트 끝 반지름 0.9 → 판 크기 = 반지름*2/0.9)
	local radius = RING_RADIUS * size
	local plate = VfxKit.holder(ctx, CFrame.new(ground + Vector3.new(0, 0.1, 0)) * CFrame.Angles(0, math.random() * math.pi * 2, 0), "LevelUpRing")
	plate.Size = Vector3.new(radius * 2 / 0.9, 0.05, radius * 2 / 0.9)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.LightInfluence = 0
	gui.Brightness = 2
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 12
	gui.ZOffset = 2
	gui.Parent = plate
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Image = TEX.ring
	label.ImageRectSize = Vector2.new(128, 128)
	label.Parent = gui
	ctx:step(RING_TIME, function(t)
		local i = math.floor(t / RING_TIME * 64)
		if i >= 64 then
			label.Visible = false
			return
		end
		label.ImageRectOffset = Vector2.new((i % 8) * 128, (i // 8) * 128)
	end)

	-- 0.0 도넛 연기 고리: 한 줄로 이어진 연기 관이 굴러가며 퍼짐 (2026-12-04 사용자: "담배 연기 도넛처럼")
	-- 전에 쓴 공용 연기 고리(VfxKit.smokeRing)는 따로 떨어진 가닥이 흩어져 보여서 뺌
	local smokeRadius = radius * 0.85
	local smokePlate = VfxKit.holder(ctx, CFrame.new(ground + Vector3.new(0, 0.15, 0)) * CFrame.Angles(0, math.random() * math.pi * 2, 0), "LevelUpSmoke")
	smokePlate.Size = Vector3.new(smokeRadius * 2 / 0.8, 0.05, smokeRadius * 2 / 0.8)
	local smokeGui = Instance.new("SurfaceGui")
	smokeGui.Face = Enum.NormalId.Top
	smokeGui.LightInfluence = 0.6
	smokeGui.Brightness = 1.3
	smokeGui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	smokeGui.PixelsPerStud = 12
	smokeGui.ZOffset = 1
	smokeGui.Parent = smokePlate
	local smokeLabel = Instance.new("ImageLabel")
	smokeLabel.BackgroundTransparency = 1
	smokeLabel.Size = UDim2.fromScale(1, 1)
	smokeLabel.Image = TEX.smoke
	smokeLabel.ImageColor3 = Color3.fromRGB(215, 185, 150) -- 따뜻한 잿빛 연기
	smokeLabel.ImageRectSize = Vector2.new(128, 128)
	smokeLabel.Parent = smokeGui
	local SMOKE_TIME = 1.2
	ctx:step(SMOKE_TIME, function(t)
		local i = math.floor(t / SMOKE_TIME * 64)
		if i >= 64 then
			smokeLabel.Visible = false
			return
		end
		smokeLabel.ImageRectOffset = Vector2.new((i % 8) * 128, (i // 8) * 128)
	end)

	-- 0.0 소리
	for _, layer in SOUND_LAYERS do
		local s = Instance.new("Sound")
		s.SoundId = SOUND_ID
		s.PlaybackSpeed = layer.speed
		if isMine then
			s.Volume = layer.volume
			s.Parent = game:GetService("SoundService")
		else
			s.Volume = layer.volume * OTHER_VOLUME
			s.RollOffMinDistance = 10
			s.RollOffMaxDistance = 80
			s.Parent = smokePlate -- 그 플레이어 발밑에서
		end
		s:Play()
		s.Ended:Once(function()
			s:Destroy()
		end)
	end

	-- 0.0 발밑에서 바깥·위로 튀는 불씨
	local burstHolder = VfxKit.holder(ctx, CFrame.new(ground + Vector3.new(0, 0.4, 0)), "LevelUpBurst")
	local burst = VfxKit.emitter(ctx, burstHolder, {
		Texture = TEX.ember,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.Loop,
		FlipbookFramerate = NumberRange.new(14, 22),
		Color = EMBER_COLOR,
		LightEmission = 1,
		Size = VfxKit.seq({ { 0, 0.32 * size }, { 0.7, 0.22 * size }, { 1, 0 } }),
		Transparency = VfxKit.seq({ { 0, 0 }, { 0.8, 0.2 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.5, 1.0),
		Speed = NumberRange.new(8 * size, 15 * size),
		Drag = 3.5,
		Acceleration = Vector3.new(0, 7, 0),
		SpreadAngle = Vector2.new(72, 72), -- 위쪽 넓은 원뿔 → 끌림(Drag)으로 바깥·위로 퍼졌다 떠오름
		EmissionDirection = Enum.NormalId.Top,
		RotSpeed = NumberRange.new(-90, 90),
		ZOffset = 1,
	})
	burst:Emit(math.floor(26 * amount + 0.5))

	-- 0.05 따뜻한 빛
	local light = Instance.new("PointLight")
	light.Color = GOLD
	light.Range = 16 * size
	light.Brightness = 0
	light.Shadows = false
	light.Parent = burstHolder
	ctx:at(0.05, function()
		light.Brightness = 4
		ctx:tween(light, 0.35, { Brightness = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end)

	-- 0.1~1.2 몸 둘레 나선으로 솟는 불씨·재: 팔마다 보이지 않는 자리가 캐릭터를 따라가며 돌고 올라감
	local arms = {}
	for a = 1, SPIRAL_ARMS do
		local h = VfxKit.holder(ctx, root.CFrame, "LevelUpSpiral")
		local e = VfxKit.emitter(ctx, h, {
			Texture = TEX.ember,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop,
			FlipbookFramerate = NumberRange.new(14, 22),
			Color = EMBER_COLOR,
			LightEmission = 1,
			Size = VfxKit.seq({ { 0, 0.34 * size }, { 1, 0 } }),
			Transparency = VfxKit.seq({ { 0, 0 }, { 0.75, 0.25 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.5, 0.9),
			Speed = NumberRange.new(0.6, 1.6),
			Drag = 1,
			Acceleration = Vector3.new(0, 3.5, 0),
			SpreadAngle = Vector2.new(180, 180),
			RotSpeed = NumberRange.new(-60, 60),
			Rate = 0,
		})
		table.insert(arms, { holder = h, emitter = e, phase = (a - 1) / SPIRAL_ARMS * math.pi * 2 })
	end
	-- 재: 어두운 조각이 천천히 떠오름 (불씨 시트를 어둡게, 빛 없음)
	local ashHolder = VfxKit.holder(ctx, root.CFrame, "LevelUpAsh")
	local ash = VfxKit.emitter(ctx, ashHolder, {
		Texture = TEX.ember,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.Loop,
		Color = ASH_COLOR,
		LightEmission = 0,
		LightInfluence = 0.6,
		Size = VfxKit.seq({ { 0, 0.18 * size }, { 1, 0.1 * size } }),
		Transparency = VfxKit.seq({ { 0, 0.3 }, { 0.7, 0.5 }, { 1, 1 } }),
		Lifetime = NumberRange.new(1.4, 2.2),
		Speed = NumberRange.new(0.5, 1.5),
		Acceleration = Vector3.new(0, 1.8, 0),
		SpreadAngle = Vector2.new(180, 180),
		RotSpeed = NumberRange.new(-120, 120),
		Rotation = NumberRange.new(0, 360),
	})
	ctx:at(0.1, function()
		for _, arm in arms do
			arm.emitter.Rate = 55 * amount
		end
		ash:Emit(math.floor(10 * amount + 0.5))
	end)
	ctx:at(0.1 + SPIRAL_TIME, function()
		for _, arm in arms do
			arm.emitter.Enabled = false
		end
	end)
	local spin = 7 -- 초당 회전(라디안)
	ctx:step(0.1 + SPIRAL_TIME + 0.05, function(t)
		local r = character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not r then
			return
		end
		local k = math.clamp((t - 0.1) / SPIRAL_TIME, 0, 1)
		local height = -2.6 + 5.4 * (1 - (1 - k) ^ 1.6) -- 발(-2.6) → 머리 위(+2.8)
		local rad = (1.7 - 0.5 * k) * size
		for _, arm in arms do
			local ang = arm.phase + t * spin
			arm.holder.CFrame = CFrame.new(r.Position + Vector3.new(math.cos(ang) * rad, height * size, math.sin(ang) * rad))
		end
		ashHolder.CFrame = CFrame.new(r.Position + Vector3.new(0, -1.5 * size, 0))
	end)

	-- 0.1~1.0 몸 금빛 테두리
	local hl = Instance.new("Highlight")
	hl.Adornee = character
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.FillColor = GOLD
	hl.OutlineColor = Color3.fromRGB(255, 235, 180)
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.Parent = ctx.folder
	ctx:at(0.1, function()
		ctx:tween(hl, 0.15, { FillTransparency = 0.72, OutlineTransparency = 0.1 })
		ctx:tween(hl, 0.6, { FillTransparency = 1, OutlineTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.3)
	end)
end

-- 테스트용: 플레이 중 명령줄에서 require(...).play(캐릭터, 내것인지, timeScale) — timeScale 0.15 = 약 7배 느리게(화면 검수용)
function LevelUpFxController.play(character: Model, isMine: boolean?, timeScale: number?)
	playAt(character, isMine ~= false, timeScale)
end

local function watch(player: Player)
	local last = player:GetAttribute("Level")
	local waiting = false
	player:GetAttributeChangedSignal("Level"):Connect(function()
		local now = player:GetAttribute("Level")
		local before = last
		last = now
		if type(before) ~= "number" or type(now) ~= "number" or now <= before then
			return -- 처음 값(접속·장소 이동) 또는 내려감(개발용 설정)은 무시
		end
		if waiting then
			return -- 일시정지가 풀리길 기다리는 중에 또 오름: 한 번으로 합침
		end
		waiting = true
		task.spawn(function()
			GameClock.waitWhilePaused() -- 보스 등장 일시정지 중이면 풀린 뒤에 소리·이펙트 (2026-12-04)
			waiting = false
			local character = player.Character
			if character and player.Parent then
				playAt(character, player == Players.LocalPlayer)
			end
		end)
	end)
end

function LevelUpFxController.init()
	-- 소리·시트 미리 받기 (처음 레벨업 때 늦게 나오지 않게)
	task.spawn(function()
		local s = Instance.new("Sound")
		s.SoundId = SOUND_ID
		game:GetService("ContentProvider"):PreloadAsync({ s, TEX.ring, TEX.ember, TEX.smoke })
		s:Destroy()
	end)
	for _, p in Players:GetPlayers() do
		watch(p)
	end
	Players.PlayerAdded:Connect(watch)
end

return LevelUpFxController
