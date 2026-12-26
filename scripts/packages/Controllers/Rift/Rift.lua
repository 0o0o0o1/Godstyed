--!nonstrict
-- 보스 등장 "차원 균열" 연출 (2026-12-04, 셔터 갑각). BossEventConfig.PROFILES[id].style == "rift" 일 때 BossEventController 가 부른다.
-- 기획: 저장소 docs/보스등장연출_개선_계획서.md
--   ① 0 ~ CUT       내 시점: 화면이 찢어지듯 어긋남 (카메라 순간 어긋남·FOV 튀·가로 조각 UI·내 캐릭터 잔상). 화면 왜곡 후처리가 없어 근사
--   ② CUT ~ RISE    출현 자리 하드 컷: 허공에 녹슨 셔터가 나타나고(SEAM 균열 빛 선) BURST 에 셔터가 튀어 나가며 차원 틈이 열림
--   ③ RISE ~ HERO   손 클로즈업 → 뒤로 빠지며 보스가 틈을 비집고 걸어 나옴 (끝이 서버 최종 자리와 정확히 같음)
--   ④ HERO ~ BACK   로우 앵글 + 이름 카드
--   ⑤ BACK ~ DONE   암전하고 내 시점으로 컷 (2026-12-26, 예전에는 날아가다 건물 속을 지나감)
-- 카메라 (roblox-camera 스킬): RenderPriority.Last 에 묶어 다른 카메라 코드가 덮지 못하게, 흔들림은 위치+회전 노이즈(세기²),
--   샷 자리는 Spherecast 로 가림 검사(양쪽 후보 중 덜 막힌 쪽, 막히면 막히기 직전까지). 끝은 현재 캐릭터 기준으로 복구.
-- 정리는 cleanup 하나 (정상 끝·오류·취소 모두). 균열 자체는 연출 뒤 닫힌다 (Rift.close).
-- 균열 = Blender 플립북 두 장 (저장소 scripts/vfx_boss_rift.py, 2026-12-04): 열림 1회(빛 선 → 뜯기며 벌어짐) + 속 차원 반복.
--   판 = 균열 평면의 SurfaceGui ImageLabel 2장(4x4 칸, 반복은 앞뒤 칸을 섞어 부드럽게). 틈 속은 불투명이라 판 뒤 보스를 가리고,
--   틈 밖(투명) 으로 비칠 보스 부위는 판을 지날 때까지 LocalTransparencyModifier 로 숨김 (틈에서 빠져나오는 듯).
-- 포효 동작은 다음 단계 (지금은 공격 동작 임시).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config.BossEventConfig)
local EnemyConfig = require(ReplicatedStorage.Shared.Config.EnemyConfig)
local EnemyDatabase = require(ReplicatedStorage.Shared.Data.EnemyDatabase)

local ATTR = Config.ATTR
local IMG = Config.IMAGES
local player = Players.LocalPlayer

local SheetWall = require(script.SheetWall)
local Depth = require(script.Depth)

local Rift = {}

local STEEL = Color3.fromRGB(92, 96, 100) -- 상가 셔터 (아연 도금 회색)
local STEEL_DARK = Color3.fromRGB(46, 48, 52)
local RUST = Color3.fromRGB(104, 60, 42)
local FRAME = Color3.fromRGB(34, 34, 38)
local VOID = Color3.fromRGB(8, 0, 3)
local EDGE = Color3.fromRGB(255, 92, 64)
local HOT = Color3.fromRGB(255, 190, 160)
local BIND = "BossEventRiftCamera"
-- 플립북 (그룹 597081155 소유, 저장소 exports/texture_ids.json VFX.BossRift)
-- v2 (2026-12-04): 틈 속 결 노이즈 detail 7→3·결 폭 넓힘 (가까이서 얼룩덜룩 고침). 예전: 129940164269876 / 90237700173969
local SHEET_OPEN = "rbxassetid://85008142258770"
local SHEET_LOOP = "rbxassetid://119604113768735"
local CELL = 256 -- 4x4 칸, 1024 시트
local OPEN_DUR = 0.55 -- 열림 16칸 재생 시간
local LOOP_DUR = 2.4 -- 반복 16칸 한 바퀴
local PLANE_W, PLANE_H = 1.2, 1.06 -- 판 = RIFT_SIZE x 이 비율 (시트를 그린 비율과 같아야 함)
local COVER_IN, COVER_AT = 0.5, 0.35 -- CUT 이 시간 전부터 암전 / 다 어두워져 카메라를 출현 자리로 (풀·셔터 재질이 암전 뒤에서 준비됨, 2026-12-26)
local BACK_FADE, BACK_HOLD = 0.15, 0.5 -- BACK 뒤 이만큼에 다 어두워져 내 시점으로 컷 / 이때부터 밝아짐
local SMOKE_TIME = 1.75 -- 셔터 폭발 연기 길이. BURST 부터 다음 샷(RISE)까지 1.3초보다 길게 = 옅어지는 연기가 컷을 넘어 이어짐
local TITLE_BAR = 0.25 -- 이름 카드가 들어가는 아래 검은 띠 높이 (화면 비율)

local live = nil -- 남아 있는 균열 { root, ... } (연출 뒤 닫기용)

-- 셔터 조각 메시 (2026-12-04, Blender: 저장소 scripts/shutter_shards_build.py, 그룹 에셋 86181378510438) = ReplicatedStorage.Assets.Vfx.ShutterShards
--   닫힌 판 SlatA·B / 터질 때 바꿔 끼우는 휜 판 SlatBent·Folded·Torn·Twisted / 틀 Rail·Housing·BottomBar / 자잘한 조각 Scrap1~3·Bolt
--   메시 기준: 판 폭 18.86 × 한 장 높이 1.4625 (RIFT_SIZE 23x30), 앞면 = -Z (균열 cf 앞), 레일 입 = -X. 재질 = 상가 맵 셔터 MaterialVariant
--   템플릿이 없으면 예전 Part 셔터로 그림
local SHARD_W, SHARD_PITCH = 23 * 0.82, 30 * 0.78 / 16
local SHUTTER_VARIANTS = { "Shop_Shutter_GreyRust", "Shop_Shutter_GreyRust1", "Shop_Shutter_GreyRust2", "Shop_Shutter_GreyRust3" }
local BURST_SLATS = { "SlatBent", "SlatFolded", "SlatTorn", "SlatTwisted" }
local SCRAPS = { "Scrap1", "Scrap2", "Scrap3", "Scrap1", "Bolt" }
local SHUTTER_COLOR = Color3.fromRGB(112, 128, 146) -- 맵 셔터(150,148,142)보다 차갑게: 따뜻한 햇빛을 정면으로 받으면 나무판처럼 보였음 (2026-12-26)

local function shardTemplates(): Instance?
	local a = ReplicatedStorage:FindFirstChild("Assets")
	local v = a and a:FindFirstChild("Vfx")
	return v and v:FindFirstChild("ShutterShards")
end

-- 그림·셔터 재질 미리 받기 (한 번). 받기만 하면 처음 보일 때 또 늦으므로 연출 시작에 warmUp 으로 화면에도 한 번 그린다
local preloaded = false
local function preload()
	if preloaded then
		return
	end
	preloaded = true
	task.spawn(function()
		local list = { SHEET_OPEN, SHEET_LOOP, SheetWall.FIRE, SheetWall.SPARK }
		for _, ids in { SheetWall.BURST, SheetWall.ROAR } do
			table.move(ids, 1, #ids, #list + 1, list)
		end
		for _, name in SHUTTER_VARIANTS do
			local v = game:GetService("MaterialService"):FindFirstChild(name, true)
			if v and v:IsA("MaterialVariant") then
				table.insert(list, v) -- 그림 주소(ColorMap 등)는 게임 스크립트가 읽을 수 없어 통째로 넘김
			end
		end
		local src = shardTemplates()
		if src then
			table.insert(list, src)
		end
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(list)
		end)
	end)
end
if Config.enabledHere() then
	preload()
end

-- 조각 메시 복제 (sx·sy·sz = 크기 배율, 기본 숨김). 템플릿이 없으면 nil
local function shard(src: Instance?, name: string, sx: number, sy: number, sz: number?, variant: string?, parent: Instance?): MeshPart?
	local t = src and src:FindFirstChild(name)
	if not t then
		return nil
	end
	local p = t:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CastShadow = true
	p.Material = Enum.Material.CorrodedMetal
	p.MaterialVariant = variant or SHUTTER_VARIANTS[math.random(#SHUTTER_VARIANTS)]
	local tint = 0.86 + math.random() * 0.16
	p.Color = Color3.new(SHUTTER_COLOR.R * tint, SHUTTER_COLOR.G * tint, SHUTTER_COLOR.B * tint)
	p.Transparency = 1
	p.Size = t.Size * Vector3.new(sx, sy, sz or 1)
	p.Parent = parent
	return p
end

local function create(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		inst[k] = v
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end

local function tween(inst: Instance, time: number, props, style: Enum.EasingStyle?, dir: Enum.EasingDirection?)
	local tw = TweenService:Create(inst, TweenInfo.new(time, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end

local function easeOut(x: number): number
	x = clamp01(x)
	return 1 - (1 - x) ^ 3
end

local function easeInOut(x: number): number
	x = clamp01(x)
	return if x < 0.5 then 4 * x * x * x else 1 - (-2 * x + 2) ^ 3 / 2
end

local function part(name: string, props, parent: Instance): BasePart
	local base = {
		Name = name,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		TopSurface = Enum.SurfaceType.Smooth,
		BottomSurface = Enum.SurfaceType.Smooth,
	}
	for k, v in props do
		base[k] = v
	end
	return create("Part", base, parent)
end

local function ns(points): NumberSequence
	local kps = {}
	for _, p in points do
		table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	return NumberSequence.new(kps)
end

---------------------------------------------------------------- 균열

-- 균열 만들기: base = 균열 아래 가운데(땅), L = 보스가 나오는 방향(균열 앞면이 향함)
local function buildRift(parent: Instance, base: Vector3, L: Vector3, size: Vector2)
	local W, H = size.X, size.Y
	local center = base + Vector3.new(0, H / 2, 0)
	local cf = CFrame.lookAt(center, center + L) -- LookVector = 앞면(Front) = L
	local r = { root = parent, cf = cf, W = W, H = H, open = 0, seam = 0, slats = {}, edges = {}, flying = {} }

	-- 차원 틈: 플립북 판 (판 자체는 투명, 그림의 틈 속은 불투명)
	r.void = part("RiftVoid", { Size = Vector3.new(W * PLANE_W, H * PLANE_H, 0.05), CFrame = cf, Transparency = 1 }, parent)
	local sg = create("SurfaceGui", {
		Name = "RiftSheet",
		Face = Enum.NormalId.Front,
		SizingMode = Enum.SurfaceGuiSizingMode.FixedSize,
		CanvasSize = Vector2.new(2048, 2048), -- 깊이 겹이 조금씩 움직일 때 한 칸씩 튀지 않게 촘촘히
		LightInfluence = 0,
		Brightness = 1.4,
		AlwaysOnTop = false,
		ResetOnSpawn = false,
	}, r.void)
	-- 라벨마다 시트를 고정 (재생 중 Image 를 바꾸면 새로 받는 동안 틈이 사라짐, 2026-12-26)
	r.fbOpen = create("ImageLabel", { Name = "Open", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = SHEET_OPEN, ImageRectSize = Vector2.new(CELL, CELL), ImageTransparency = 1, ZIndex = 1 }, sg)
	r.fbA = create("ImageLabel", { Name = "A", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = SHEET_LOOP, ImageRectSize = Vector2.new(CELL, CELL), ImageTransparency = 1, ZIndex = 1 }, sg)
	r.fbB = create("ImageLabel", { Name = "B", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = SHEET_LOOP, ImageRectSize = Vector2.new(CELL, CELL), ImageTransparency = 1, ZIndex = 2 }, sg)
	r.fb = { mode = "hidden", t0 = 0, level = 0 }
	-- 틈 속 깊이: 카메라에 따라 어긋나는 안쪽 겹 + 빨려 드는 불씨·쇳조각 (Depth 모듈, 틈이 지워질 때 저절로 끝남)
	r.depth = Depth.new(r, sg, SheetWall.SPARK, function(name: string, scale: number)
		return shard(shardTemplates(), name, scale, scale, scale, nil, parent)
	end)

	-- 빛 (열리면 주변이 붉게)
	r.lightPart = part("RiftLight", { Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = cf * CFrame.new(0, -H * 0.1, -4) }, parent)
	r.light = create("PointLight", { Color = Color3.fromRGB(255, 50, 36), Range = 50, Brightness = 0, Shadows = true }, r.lightPart)

	-- 셔터: 상가 롤 셔터를 뜯어 온 모양 (주름 진 판 16장 + 양쪽 레일 + 위 하우징). 틈 앞에 걸려 있음
	local n = 16
	local SW, SH = W * 0.82, H * 0.78
	local h = SH / n
	local y0 = -H / 2 + 1.2
	r.slatCount = n
	local src = shardTemplates()
	local sx, sy = SW / SHARD_W, h / SHARD_PITCH
	r.shardSrc, r.sx, r.sy = src, sx, sy
	for i = 1, n do
		local y = y0 + h * (i - 0.5)
		local home = cf * CFrame.new(0, y, -0.5)
		local mesh = shard(src, if i % 2 == 0 then "SlatA" else "SlatB", sx, sy, 1, nil, parent)
		if mesh then
			mesh.Name = "Slat" .. i
			mesh.CFrame = home
			table.insert(r.slats, { part = mesh, home = home, i = i })
			continue
		end
		local rusty = (i * 7) % 5 == 0
		local slat = part("Slat" .. i, {
			Size = Vector3.new(SW, h * 0.78, 0.22),
			CFrame = home,
			Color = if rusty then RUST else STEEL,
			Material = if rusty then Enum.Material.CorrodedMetal else Enum.Material.Metal,
			Transparency = 1,
			CastShadow = true,
		}, parent)
		-- 주름 골 (어둡고 조금 뒤로 들어감 → 가로 줄무늬 음영)
		local groove = part("Groove", { Size = Vector3.new(SW, h * 0.3, 0.12), CFrame = home * CFrame.new(0, h * 0.5, 0.06), Color = STEEL_DARK, Material = Enum.Material.Metal, Transparency = 1 }, parent)
		table.insert(r.slats, { part = slat, groove = groove, home = home, i = i })
	end
	-- 틀: 양쪽 레일·위 하우징·아래 바 (셔터와 같이 튀어 나감)
	r.frame = {}
	local function framePart(name, size, offset, mesh, rot)
		local home = cf * CFrame.new(offset) * (rot or CFrame.identity)
		local p = shard(src, mesh, sx, sy, 1, "Shop_Shutter_GreyRust3", parent)
		if p then
			p.Name = name
			p.Color = Color3.fromRGB(88, 100, 114) -- 틀은 판보다 어둡게
			p.CFrame = home
		else
			p = part(name, { Size = size, CFrame = home, Color = FRAME, Material = Enum.Material.Metal, Transparency = 1, CastShadow = true }, parent)
		end
		table.insert(r.frame, { part = p, home = home })
	end
	framePart("RailL", Vector3.new(0.7, SH + 1, 0.6), Vector3.new(-SW / 2 - 0.35, y0 + SH / 2, -0.5), "Rail", CFrame.Angles(0, 0, math.pi)) -- 입이 안쪽(+X)
	framePart("RailR", Vector3.new(0.7, SH + 1, 0.6), Vector3.new(SW / 2 + 0.35, y0 + SH / 2, -0.5), "Rail")
	framePart("Housing", Vector3.new(SW + 2.2, 1.9, 1.6), Vector3.new(0, y0 + SH + 0.9, -0.8), "Housing")
	framePart("BottomBar", Vector3.new(SW, 0.45, 0.5), Vector3.new(0, y0 + 0.1, -0.55), "BottomBar")

	-- 갈라진 선 (셔터 앞, 세로 지그재그 Neon)
	local pts = {}
	local seg = 12
	for i = 0, seg do
		table.insert(pts, Vector2.new((math.random() - 0.5) * 2.2, -H / 2 + H * i / seg))
	end
	r.seamPts = pts
	r.seamParts = {}
	for i = 1, seg do
		r.seamParts[i] = part("Seam" .. i, { Material = Enum.Material.Neon, Color = HOT, Transparency = 1, Size = Vector3.new(0.3, 1, 0.3) }, parent)
	end

	-- 터질 때 (2026-12-26 전용 그림): 불덩이 = 짧게 번쩍 / 불티 = 날아가는 쇳불 줄기 / 연기 = 양옆·아래로 밀려 나오는 한 장면(가운데 틈은 비어 있어 열리는 모습을 안 가림)
	r.burstBox = part("BurstBox", { Size = Vector3.new(SW * 0.62, SH * 0.7, 0.4), CFrame = cf * CFrame.new(0, y0 + SH * 0.45, -0.9), Transparency = 1 }, parent)
	r.fire = create("ParticleEmitter", {
		Name = "Fire",
		Texture = SheetWall.FIRE,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		FlipbookBlendFrames = true,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(50, 50),
		Speed = NumberRange.new(6, 16),
		Drag = 3,
		Lifetime = NumberRange.new(0.38, 0.62),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-25, 25),
		Size = ns({ { 0, 13, 4 }, { 1, 21, 5 } }),
		LightEmission = 0.6, -- 1 이면 검붉게 식는 끝이 안 보임
		LightInfluence = 0,
		Brightness = 1.6,
		Rate = 0,
		Enabled = true,
	}, r.burstBox)
	r.sparks = create("ParticleEmitter", {
		Name = "Sparks",
		Texture = SheetWall.SPARK,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.Loop,
		FlipbookFramerate = NumberRange.new(0, 0), -- 칸이 안 넘어감: 불티마다 다른 모양 하나
		FlipbookStartRandom = true,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(72, 72),
		Speed = NumberRange.new(30, 120),
		Acceleration = Vector3.new(0, -75, 0),
		Drag = 1.1,
		Lifetime = NumberRange.new(0.55, 1.25),
		Size = ns({ { 0, 4.5, 2 }, { 0.6, 3.4, 1.5 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.75, 0.1 }, { 1, 1 } }),
		LightEmission = 1,
		LightInfluence = 0,
		Brightness = 4,
		Rate = 0,
		Enabled = true,
	}, r.burstBox)
	r.smokeWalls = {}
	for _, w in {
		{ front = 1.6, size = Vector2.new(72, 36), alpha = 1, soft = 0.12 },
		{ front = 7, size = Vector2.new(84, 11), alpha = 0.7, soft = 0.4, flip = true, delay = 0.08 }, -- 앞바닥으로 깔리는 낮은 연기 (큰 판이 땅과 만나는 선을 덮음)
	} do
		table.insert(r.smokeWalls, SheetWall.new({
			ids = SheetWall.BURST,
			parent = parent,
			at = base + L * w.front,
			facing = L,
			size = w.size * (W / 23),
			time = SMOKE_TIME,
			alpha = w.alpha,
			soft = w.soft,
			flip = w.flip,
			delay = w.delay,
			influence = 0.6,
		}))
	end
	return r
end

-- 선분 a→b 에 길게 놓기 (균열 평면 좌표, z = 앞뒤)
local function placeSegment(p: BasePart, cf: CFrame, a: Vector2, b: Vector2, z: number, thick: number)
	local pa = (cf * CFrame.new(a.X, a.Y, z)).Position
	local pb = (cf * CFrame.new(b.X, b.Y, z)).Position
	local mid = (pa + pb) / 2
	local len = (pb - pa).Magnitude
	p.Size = Vector3.new(thick, len + thick * 0.6, thick)
	p.CFrame = CFrame.lookAt(mid, mid + cf.LookVector, (pb - pa).Unit)
end

local function setCell(label: ImageLabel, i: number)
	label.ImageRectOffset = Vector2.new((i % 4) * CELL, (i // 4) * CELL)
end

-- 플립북 상태 바꾸기: hidden / seam(빛 선, 셔터 뒤) / open(1회) → loop / close(열림 거꾸로)
local function setMode(r, mode: string, dur: number?)
	r.fb.mode = mode
	r.fb.t0 = os.clock()
	r.fb.dur = dur
end

local function updateSheet(r)
	local fb = r.fb
	local t = os.clock() - fb.t0
	if fb.mode == "hidden" then
		r.fbOpen.ImageTransparency, r.fbA.ImageTransparency, r.fbB.ImageTransparency = 1, 1, 1
	elseif fb.mode == "seam" then
		-- 셔터 뒤에서 갈라진 빛 선 (위아래 끝은 셔터 밖으로 보임), 떨림
		setCell(r.fbOpen, if math.noise(os.clock() * 12, 3) > 0.25 then 1 else 0)
		r.fbOpen.ImageTransparency = 1 - clamp01(t / 0.2) * (0.75 + 0.25 * math.noise(os.clock() * 25, 1))
		r.fbA.ImageTransparency, r.fbB.ImageTransparency = 0.99, 0.99 -- 거의 투명하게 그려 두어 반복 시트를 붙들어 둠
	elseif fb.mode == "open" then
		local i = math.floor(t / OPEN_DUR * 16)
		if i >= 15 and r.fbA.IsLoaded and r.fbB.IsLoaded then -- 반복 시트가 아직이면 열린 마지막 칸에 머묾
			setMode(r, "loop")
			return updateSheet(r)
		end
		setCell(r.fbOpen, math.clamp(i, 0, 15))
		r.fbOpen.ImageTransparency, r.fbA.ImageTransparency, r.fbB.ImageTransparency = 0, 0.99, 0.99
	elseif fb.mode == "loop" then
		local f = (t / LOOP_DUR * 16) % 16
		local i = math.floor(f)
		setCell(r.fbA, i)
		setCell(r.fbB, (i + 1) % 16)
		r.fbOpen.ImageTransparency = 1
		r.fbA.ImageTransparency = 0
		r.fbB.ImageTransparency = 1 - (f - i)
	elseif fb.mode == "close" then
		local k = clamp01(t / (fb.dur or 1.2))
		setCell(r.fbOpen, math.clamp(15 - math.floor(easeInOut(k) * 16), 0, 15))
		r.fbOpen.ImageTransparency = if k > 0.8 then (k - 0.8) / 0.2 else 0
		r.fbA.ImageTransparency, r.fbB.ImageTransparency = 1, 1
	end
end

-- 매 프레임 균열 (플립북 + seam 0~1 = 셔터 앞 갈라진 선 밝기)
local function updateRift(r, now: number)
	updateSheet(r)
	-- 갈라진 선: 셔터 앞에서 떨리며 빛남
	for i, p in r.seamParts do
		local flicker = 0.75 + 0.25 * math.noise(now * 20, i)
		p.Transparency = 1 - r.seam * flicker
		placeSegment(p, r.cf, r.seamPts[i], r.seamPts[i + 1], -0.75, 0.22 + 0.25 * r.seam)
	end
end

-- 셔터가 튀어 나감 (파트를 직접 움직임, 물리 없음)
local function burstSlats(r, L: Vector3)
	local R = r.cf.RightVector
	for _, fp in r.frame do
		local side = if (fp.part.Position - r.cf.Position):Dot(R) < 0 then -1 else 1
		table.insert(r.flying, {
			parts = { fp.part },
			pos = fp.part.Position,
			rot = fp.part.CFrame - fp.part.Position,
			rel = CFrame.identity,
			vel = L * (14 + math.random() * 12) + R * side * (18 + math.random() * 16) + Vector3.new(0, 6 + math.random() * 8, 0),
			spin = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 5,
			born = os.clock(),
		})
	end
	local mid = (r.slatCount + 1) / 2
	local src = r.shardSrc
	for _, s in r.slats do
		local side = if math.random() < 0.5 then -1 else 1
		local fromMid = (s.i - mid) / mid
		-- 메시 셔터: 터지는 순간(섬광) 대부분 휘고 찢긴 판으로 바꿔 끼움
		if src and not s.groove and math.random() < 0.8 then
			local name = BURST_SLATS[math.random(#BURST_SLATS)]
			local b = shard(src, name, r.sx, r.sy, 1, s.part.MaterialVariant, r.root)
			if b then
				b.Name = s.part.Name
				b.Color = s.part.Color
				b.Transparency = 0
				-- 찢긴 판은 폭이 좁음 → 남은 쪽 끝(+X)을 원래 자리에 맞춤
				local dx = if name == "SlatTorn" then (SHARD_W * r.sx - b.Size.X) / 2 else 0
				b.CFrame = s.part.CFrame * CFrame.new(dx * side, 0, 0) * (if side < 0 then CFrame.Angles(0, 0, math.pi) else CFrame.identity)
				s.part:Destroy()
				s.part = b
			end
		end
		table.insert(r.flying, {
			parts = { s.part, s.groove },
			pos = s.part.Position,
			rot = s.part.CFrame - s.part.Position,
			rel = if s.groove then s.part.CFrame:ToObjectSpace(s.groove.CFrame) else CFrame.identity,
			vel = L * (28 + math.random() * 30) + R * side * (8 + math.random() * 26) + Vector3.new(0, 10 + fromMid * 14 + math.random() * 10, 0),
			spin = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 9,
			born = os.clock(),
		})
	end
	-- 자잘한 쇠조각·볼트: 셔터 면 곳곳에서 판보다 빠르게, 많이 돌며 튐
	if src then
		for _ = 1, 28 do
			local name = SCRAPS[math.random(#SCRAPS)]
			local sc = if name == "Bolt" then 1.6 else 0.9 + math.random() * 0.9
			local p = shard(src, name, sc, sc, sc, nil, r.root)
			if p then
				local at = Vector3.new((math.random() - 0.5) * r.W * 0.8, (math.random() - 0.5) * r.H * 0.75, -0.7)
				p.CastShadow = false
				p.Transparency = 0
				p.CFrame = r.cf * CFrame.new(at) * CFrame.Angles(math.random() * 6.28, math.random() * 6.28, math.random() * 6.28)
				table.insert(r.flying, {
					parts = { p },
					pos = p.Position,
					rot = p.CFrame - p.Position,
					rel = CFrame.identity,
					vel = L * (34 + math.random() * 46) + R * (at.X / (r.W / 2)) * (10 + math.random() * 30) + Vector3.new(0, 8 + math.random() * 24, 0),
					spin = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 24,
					born = os.clock(),
				})
			end
		end
	end
end

local function updateFlying(r, dt: number)
	for i = #r.flying, 1, -1 do
		local f = r.flying[i]
		local age = os.clock() - f.born
		f.vel += Vector3.new(0, -90 * dt, 0)
		f.pos += f.vel * dt
		f.rot = f.rot * CFrame.Angles(f.spin.X * dt, f.spin.Y * dt, f.spin.Z * dt)
		local cf = CFrame.new(f.pos) * f.rot
		f.parts[1].CFrame = cf
		if f.parts[2] then
			f.parts[2].CFrame = cf * f.rel
		end
		if age > 1.4 then
			for _, p in f.parts do
				p.Transparency = math.min(1, p.Transparency + dt * 3)
			end
		end
		if age > 1.8 then
			for _, p in f.parts do
				p:Destroy()
			end
			table.remove(r.flying, i)
		end
	end
end

-- 연출 뒤 균열 닫기 (보스 상태가 끝나거나 일정 시간 뒤)
function Rift.close(time: number?)
	local r = live
	if not r then
		return
	end
	live = nil
	time = time or 1.2
	local t0 = os.clock()
	if r.fb.mode ~= "hidden" then
		setMode(r, "close", time)
	end
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local k = clamp01((os.clock() - t0) / time)
		r.seam = 0
		updateRift(r, os.clock())
		r.light.Brightness = 4 * (1 - k)
		if k >= 1 then
			conn:Disconnect()
			r.root:Destroy()
		end
	end)
end

---------------------------------------------------------------- 빛기둥 (보스가 사는 동안)
-- 기획: 하늘의 눈 대신 균열 자리에 맵 어디서든 보이는 빛기둥 (2026-12-04). 연출이 끝난 뒤(active) 켜지고, 보스 상태가 끝나면 사라짐.
--   색 = 균열과 같은 흰 주황 심 → 주황 → 검붉은 겡. 빔 3겹(카메라를 봄, 위로 갈수록 흐려짐) + 솟는 불씨·연기 + 밑동 빛. 화면 전체 붉은 보정 없음.
local PILLAR_HEIGHT = 520
local pillar = nil -- { root, pos, conn, beams, born, closing }

function Rift.showPillar(pos: Vector3, profile)
	if pillar and not pillar.closing and (pillar.pos - pos).Magnitude < 1 then
		return
	end
	if pillar then
		Rift.hidePillar(0.3)
	end
	local face = workspace:GetAttribute(ATTR.FACE)
	local C = pos
	if typeof(face) == "Vector3" and face.Magnitude > 0.1 then
		C = pos - Vector3.new(face.X, 0, face.Z).Unit * (profile.RIFT_BACK or 0)
	end
	local root = create("Folder", { Name = "BossRiftPillar" }, workspace.CurrentCamera)
	local base = part("PillarBase", { Size = Vector3.new(9, 0.2, 9), CFrame = CFrame.new(C + Vector3.new(0, 0.3, 0)), Transparency = 1 }, root)
	local a0 = create("Attachment", { Name = "Bottom" }, base)
	local a1 = create("Attachment", { Name = "Top", Position = Vector3.new(0, PILLAR_HEIGHT, 0) }, base)
	local function beam(name, color: ColorSequence, alpha: number, width: number, speed: number, texLen: number, bright: number)
		local b = create("Beam", {
			Name = name,
			Attachment0 = a0,
			Attachment1 = a1,
			Texture = IMG.beam,
			TextureMode = Enum.TextureMode.Wrap,
			TextureLength = texLen,
			TextureSpeed = speed,
			FaceCamera = true,
			LightEmission = 1,
			LightInfluence = 0,
			Brightness = bright, -- 상가 맵 짙은 대기(Density 0.5)를 뚫고 보이게 (2026-12-04 상가에서 확인)
			Segments = 1,
			Color = color,
			-- 아래(땅)는 짙고 위로 갈수록 흐려져 하늘에서 끊김 없이 사라짐
			Transparency = ns({ { 0, alpha }, { 0.12, alpha }, { 0.65, math.min(1, alpha + 0.25) }, { 1, 1 } }),
			Width0 = 0,
			Width1 = 0,
		}, base)
		return { beam = b, width = width }
	end
	local beams = {
		beam("Haze", ColorSequence.new(Color3.fromRGB(150, 20, 16), Color3.fromRGB(90, 8, 10)), 0.78, 11, -0.8, 90, 2),
		beam("Glow", ColorSequence.new(EDGE, Color3.fromRGB(220, 50, 36)), 0.4, 4.5, -2.2, 60, 3),
		beam("Core", ColorSequence.new(HOT, Color3.fromRGB(255, 150, 110)), 0.05, 1.3, -4, 40, 4),
	}
	-- 땅에서 솟는 불씨 + 느린 검붉은 연기
	local embers = create("ParticleEmitter", {
		Name = "Embers",
		Texture = IMG.glow,
		Shape = Enum.ParticleEmitterShape.Disc,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		EmissionDirection = Enum.NormalId.Top,
		Speed = NumberRange.new(14, 40),
		Acceleration = Vector3.new(0, 6, 0),
		Drag = 0.3,
		Lifetime = NumberRange.new(2.5, 4.5),
		Size = ns({ { 0, 0.5 }, { 0.4, 0.8 }, { 1, 0 } }),
		Color = ColorSequence.new(HOT, EDGE),
		LightEmission = 1,
		LightInfluence = 0,
		Brightness = 3,
		Rate = 0,
	}, base)
	local haze = create("ParticleEmitter", {
		Name = "Haze",
		Texture = IMG.wisp,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Shape = Enum.ParticleEmitterShape.Disc,
		EmissionDirection = Enum.NormalId.Top,
		Speed = NumberRange.new(3, 8),
		Lifetime = NumberRange.new(3, 5),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-25, 25),
		Size = ns({ { 0, 5 }, { 1, 14 } }),
		Transparency = ns({ { 0, 1 }, { 0.2, 0.6 }, { 1, 1 } }),
		Color = ColorSequence.new(Color3.fromRGB(120, 30, 26), Color3.fromRGB(40, 8, 10)),
		LightEmission = 0.3,
		LightInfluence = 0.5,
		Rate = 0,
	}, base)
	local light = create("PointLight", { Color = EDGE, Range = 22, Brightness = 0, Shadows = false }, create("Attachment", { Name = "Light", Position = Vector3.new(0, 7, 0) }, base))
	local p = { root = root, pos = pos, beams = beams, born = os.clock(), closing = false, light = light, embers = embers, haze = haze }
	pillar = p
	p.conn = RunService.RenderStepped:Connect(function()
		local t = os.clock()
		local k = if p.closing then 1 - clamp01((t - p.closeT) / p.closeDur) else easeOut((t - p.born) / 1.4)
		local pulse = 1 + 0.1 * math.sin(t * 2.4) + 0.05 * math.noise(t * 6, 2)
		-- 멀수록 굵게 (150 스터드부터, 최대 4배) → 안개 속 먼 곳에서도 선으로 보임
		local far = math.clamp((workspace.CurrentCamera.CFrame.Position - base.Position).Magnitude / 150, 1, 4)
		for i, b in p.beams do
			local w = b.width * k * far * (pulse + (i - 2) * 0.03 * math.sin(t * 5 + i))
			b.beam.Width0, b.beam.Width1 = w, w * 0.55
		end
		light.Brightness = 1.2 * k * pulse
		embers.Rate = 30 * k
		haze.Rate = 3 * k
		if p.closing and k <= 0 then
			p.conn:Disconnect()
			embers.Enabled, haze.Enabled = false, false
			task.delay(5, function()
				root:Destroy()
			end)
		end
	end)
end

function Rift.hidePillar(time: number?)
	local p = pillar
	if not p or p.closing then
		return
	end
	pillar = nil
	p.closing, p.closeT, p.closeDur = true, os.clock(), time or 1.5
end

---------------------------------------------------------------- 화면 찢김 (근사)

local function sliceBurst(gui: ScreenGui, count: number)
	local frames = {}
	for _ = 1, count do
		local y = math.random()
		local hgt = 0.01 + math.random() * 0.05
		local dark = math.random() < 0.6
		local f = create("Frame", {
			Name = "Slice",
			Position = UDim2.fromScale(-0.1 + math.random() * 0.5, y),
			Size = UDim2.fromScale(0.3 + math.random() * 0.9, if dark then hgt else hgt * 0.25),
			BackgroundColor3 = if dark then Color3.fromRGB(6, 0, 2) else Color3.fromRGB(255, 90, 70),
			BackgroundTransparency = if dark then 0.25 else 0.7,
			BorderSizePixel = 0,
			ZIndex = 4,
		}, gui)
		table.insert(frames, f)
	end
	task.delay(0.06 + math.random() * 0.05, function()
		for _, f in frames do
			f:Destroy()
		end
	end)
end

-- 내 캐릭터 잔상 (옆으로 밀린 반투명 복제, 잠깐)
local function ghostCharacter(parent: Instance, offset: Vector3, color: Color3)
	local char = player.Character
	if not char then
		return
	end
	local ghosts = {}
	for _, p in char:GetDescendants() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.9 then
			local ok, g = pcall(function()
				local c = p:Clone()
				c:ClearAllChildren()
				return c
			end)
			if ok and g then
				g.Anchored, g.CanCollide, g.CanQuery, g.CanTouch, g.CastShadow = true, false, false, false, false
				g.Material = Enum.Material.Neon
				g.Color = color
				g.Transparency = 0.55
				if g:IsA("MeshPart") then
					g.TextureID = ""
				end
				g.CFrame = p.CFrame + offset
				g.Parent = parent
				table.insert(ghosts, g)
			end
		end
	end
	task.delay(0.12, function()
		for _, g in ghosts do
			g:Destroy()
		end
	end)
end

---------------------------------------------------------------- 이름 카드

local TITLE_FONT = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Bold)
local SMALL_FONT = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Regular)

local function buildTitle(gui: ScreenGui, name: string, kicker: string, tagline: string)
	-- 카드 전체가 아래 검은 띠(TITLE_BAR) 안에 들어감 → 보스 몸과 겹치지 않고 작은 글씨도 읽힘 (2026-12-26)
	local view = workspace.CurrentCamera.ViewportSize
	local big = math.floor(math.min(view.Y * TITLE_BAR * 0.42, view.X * 0.8 / (0.6 * math.max(#name, 1)))) -- 좁은 화면에서도 이름이 넘치지 않게
	local card = create("Frame", { Name = "TitleCard", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, TITLE_BAR), BackgroundTransparency = 1, ZIndex = 3 }, gui)
	local k = create("TextLabel", {
		Name = "Kicker",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.05),
		Size = UDim2.fromScale(0.9, 0.2),
		BackgroundTransparency = 1,
		FontFace = SMALL_FONT,
		TextScaled = true,
		Text = kicker,
		TextColor3 = Color3.fromRGB(255, 138, 120),
		TextTransparency = 1,
		ZIndex = 3,
	}, card)
	-- 글자마다 따로 (자간이 넓게 퍼졌다 모임)
	local row = create("Frame", { Name = "Name", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, 0, 0, big), BackgroundTransparency = 1, ZIndex = 3 }, card)
	local layout = create("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		SortOrder = Enum.SortOrder.LayoutOrder,
		Padding = UDim.new(0, big * 0.9),
	}, row)
	local letters = {}
	for i = 1, #name do
		local ch = name:sub(i, i)
		local lbl = create("TextLabel", {
			Name = "L" .. i,
			LayoutOrder = i,
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.new(0, if ch == " " then big * 0.25 else 0, 1, 0),
			BackgroundTransparency = 1,
			FontFace = TITLE_FONT,
			TextSize = big,
			Text = ch,
			TextColor3 = Color3.fromRGB(250, 236, 228),
			TextStrokeColor3 = Color3.fromRGB(70, 0, 0),
			TextStrokeTransparency = 1,
			TextTransparency = 1,
			ZIndex = 3,
		}, row)
		table.insert(letters, lbl)
	end
	local lineL = create("Frame", { Name = "LineL", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(0.5, -big * 0.4, 0.735, 0), Size = UDim2.new(0, 0, 0, 2), BackgroundColor3 = Color3.fromRGB(255, 70, 56), BorderSizePixel = 0, ZIndex = 3 }, card)
	local lineR = create("Frame", { Name = "LineR", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0.5, big * 0.4, 0.735, 0), Size = UDim2.new(0, 0, 0, 2), BackgroundColor3 = Color3.fromRGB(255, 70, 56), BorderSizePixel = 0, ZIndex = 3 }, card)
	local tag = create("TextLabel", {
		Name = "Tagline",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.765),
		Size = UDim2.fromScale(0.9, 0.19),
		BackgroundTransparency = 1,
		FontFace = SMALL_FONT,
		TextScaled = true,
		Text = tagline,
		TextColor3 = Color3.fromRGB(238, 214, 206),
		TextTransparency = 1,
		ZIndex = 3,
	}, card)
	return { card = card, kicker = k, layout = layout, letters = letters, lineL = lineL, lineR = lineR, tag = tag, big = big }
end

local function showTitle(t)
	tween(t.kicker, 0.5, { TextTransparency = 0 })
	local tw = TweenService:Create(t.layout, TweenInfo.new(1.6, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Padding = UDim.new(0, math.floor(t.big * 0.06)) })
	tw:Play()
	for i, l in t.letters do
		task.delay(0.03 * i, function()
			tween(l, 0.5, { TextTransparency = 0, TextStrokeTransparency = 0.35 })
		end)
	end
	task.delay(0.35, function()
		tween(t.lineL, 0.9, { Size = UDim2.new(0.22, 0, 0, 2) }, Enum.EasingStyle.Quart)
		tween(t.lineR, 0.9, { Size = UDim2.new(0.22, 0, 0, 2) }, Enum.EasingStyle.Quart)
		tween(t.tag, 0.7, { TextTransparency = 0.1 })
	end)
end

local function hideTitle(t, time: number)
	for _, l in t.letters do
		tween(l, time, { TextTransparency = 1, TextStrokeTransparency = 1 })
	end
	tween(t.kicker, time, { TextTransparency = 1 })
	tween(t.tag, time, { TextTransparency = 1 })
	tween(t.lineL, time, { BackgroundTransparency = 1 })
	tween(t.lineR, time, { BackgroundTransparency = 1 })
end

---------------------------------------------------------------- 카메라

-- 나뭇잎은 CanQuery 가 꺼져 있어 Spherecast 에 안 잡힘 (2026-12-26, 샷 3 을 나무가 가렸음) → 상자로 직접 잰다.
-- 0.5초마다 새로 모음 (연출 도중에 맵이 불러와지므로)
local leafAt, leafList = -1, {}
local function leavesNear(target: Vector3)
	if os.clock() - leafAt > 0.5 then
		leafAt = os.clock()
		table.clear(leafList)
		for _, p in workspace:QueryDescendants("MeshPart[CanQuery = false]") do
			if p.Anchored and p.Transparency < 0.9 and math.min(p.Size.X, p.Size.Y, p.Size.Z) > 2.5 and (p.Position - target).Magnitude < 130 then
				table.insert(leafList, p)
			end
		end
	end
	return leafList
end
-- target → want 선분이 처음 나뭇잎 상자에 닿는 비율 (안 닿으면 1). target 을 품은 상자(속 빈 건물 등)는 뺌
local function leafFree(target: Vector3, want: Vector3, params: RaycastParams): number
	local best = 1
	for _, p in leavesNear(target) do
		local a, b = p.CFrame:PointToObjectSpace(target), p.CFrame:PointToObjectSpace(want)
		local h = p.Size * 0.5 + Vector3.one * 1.5
		local t0, t1 = 0, 1
		for _, ax in { "X", "Y", "Z" } do
			local o, d, e = (a :: any)[ax], (b :: any)[ax] - (a :: any)[ax], (h :: any)[ax]
			if math.abs(d) < 1e-4 then
				if math.abs(o) > e then
					t0 = 2
				end
			else
				local u, v = (-e - o) / d, (e - o) / d
				t0, t1 = math.max(t0, math.min(u, v)), math.min(t1, math.max(u, v))
			end
		end
		if t0 <= t1 and t0 > 0 and t0 < best then
			local skip = false
			for _, x in params.FilterDescendantsInstances do
				skip = skip or p == x or p:IsDescendantOf(x)
			end
			if not skip then
				best = t0
			end
		end
	end
	return best
end

-- target 에서 want 쪽으로 카메라가 설 자리 (막히면 막히기 직전). 두 번째 값 = 트인 비율 (1 = 안 막힘)
local function clearSpot(target: Vector3, want: Vector3, params: RaycastParams): (Vector3, number)
	local d = want - target
	local len = d.Magnitude
	if len < 0.5 then
		return want, 1
	end
	local hit
	for _ = 1, 6 do
		hit = workspace:Spherecast(target, 1.6, d, params)
		-- 보이지 않는 충돌 상자·영역 파트는 가림이 아니다 → 빼고 다시
		if hit and hit.Instance:IsA("BasePart") and hit.Instance.Transparency > 0.9 then
			local list = params.FilterDescendantsInstances
			table.insert(list, hit.Instance)
			params.FilterDescendantsInstances = list
		else
			break
		end
	end
	local leaf = leafFree(target, want, params)
	if not hit and leaf >= 1 then
		return want, 1
	end
	local free = math.max(4, math.min(if hit then hit.Distance else len, leaf * len) - 1.5)
	return target + d.Unit * free, free / len
end

-- 샷 자리 고르기: 양쪽(side ±1) x 높이 더하기(lift) 후보 중 안 막힌 첫 자리, 다 막히면 가장 멀리 트인 자리.
-- 막혔다고 카메라를 보스 코앞으로 당기지 않고 다른 자리(반대쪽·더 높이)를 먼저 찾는다. build(side, lift) -> (target, want)
local LIFTS = { 0, 6, 12, 20 }
local function pickShot(build, params: RaycastParams): (number, number)
	local bestSide, bestLift, bestDist = 1, 0, -1
	for _, lift in LIFTS do
		for _, side in { 1, -1 } do
			local target, want = build(side, lift)
			local _, free = clearSpot(target, want, params)
			if free >= 0.97 then
				return side, lift
			end
			local dist = free * (want - target).Magnitude
			if dist > bestDist then
				bestSide, bestLift, bestDist = side, lift, dist
			end
		end
	end
	return bestSide, bestLift
end

---------------------------------------------------------------- 연출

-- 연출 시작 때 반복 시트·셔터 재질·조각 메시를 화면에 한 번 그려 둔다 (안 보이게) → 컷 뒤 처음 보일 때 늦게 뜨지 않음 (2026-12-26)
--   그림 = 화면 전체에 거의 투명하게 / 메시 = 위 검은 띠에 가려지는 자리의 아주 작은 조각
local function warmUp(gui: ScreenGui, parent: Instance)
	preload()
	local w = { items = {}, parts = {} }
	local sheets = table.move(Depth.IMAGES, 1, #Depth.IMAGES, #SheetWall.BURST + 1, table.clone(SheetWall.BURST))
	for _, sheet in { SHEET_OPEN, SHEET_LOOP, SheetWall.FIRE, SheetWall.SPARK, table.unpack(sheets) } do
		table.insert(w.items, create("ImageLabel", { Name = "Warm", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = sheet, ImageTransparency = 0.99, ZIndex = 0 }, gui))
	end
	local src = shardTemplates()
	for i, t in src and src:GetChildren() or {} do
		local p = shard(src, t.Name, 0.01, 0.05, 0.05, SHUTTER_VARIANTS[(i - 1) % #SHUTTER_VARIANTS + 1], parent)
		if p then
			p.CastShadow = false
			table.insert(w.parts, p)
			table.insert(w.items, p)
		end
	end
	-- 입자 그림은 라벨로 그려도 준비되지 않아 처음 뿜을 때 0.4초 늦었음 (2026-12-26) → 카메라 앞에서 거의 투명한 입자를 계속 뿜어 둠
	local fx = part("WarmFx", { Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1 }, parent)
	table.insert(w.items, fx)
	for _, id in { SheetWall.FIRE, SheetWall.SPARK } do
		create("ParticleEmitter", {
			Texture = id,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			LockedToPart = true,
			Speed = NumberRange.new(0),
			Lifetime = NumberRange.new(0.5),
			Size = NumberSequence.new(2),
			Transparency = NumberSequence.new(0.985),
			Rate = 12,
		}, fx)
	end
	function w.follow(cam: CFrame)
		fx.CFrame = cam * CFrame.new(0, 0, -6)
	end
	function w.place(cam: CFrame, fov: number, covered: boolean)
		local d = 5
		local y = math.tan(math.rad(fov / 2)) * d * 0.92
		for i, p in w.parts do
			p.Transparency = if covered then 0 else 0.97
			p.CFrame = cam * CFrame.new((i - #w.parts / 2) * 0.22, y, -d)
		end
	end
	function w.hideParts()
		for _, p in w.parts do
			p:Destroy()
		end
		table.clear(w.parts)
	end
	function w.clear()
		for _, x in w.items do
			x:Destroy()
		end
		table.clear(w.items)
		table.clear(w.parts)
	end
	return w
end

-- 보스가 나오는 맵에서는 들어온 뒤 틈 그림을 미리 받아 작게 그려 붙들어 둠 (연출 시작 때 받으면 2초 넘게 걸려 첫 등장에 틈 속이 늦음, 2026-12-26)
if Config.enabledHere() then
	task.delay(8, function()
		local gui = create("ScreenGui", { Name = "BossEventHold", ResetOnSpawn = false, DisplayOrder = -100 }, player:WaitForChild("PlayerGui"))
		for i, id in { SHEET_OPEN, SHEET_LOOP, table.unpack(Depth.IMAGES) } do
			create("ImageLabel", { Size = UDim2.fromOffset(2, 2), Position = UDim2.fromOffset(i * 2, 0), BackgroundTransparency = 1, Image = id, ImageTransparency = 0.99 }, gui)
		end
	end)
end

-- 나눠 만든 연출 조각 (자식 모듈 Walk·Roar·Shots, 약속: 저장소 docs/handoff/보스연출_나눠하기.md). 없거나 오류가 나면 본체의 기본 동작
local function loadPiece(name: string, ctx)
	local m = script:FindFirstChild(name)
	if not m then
		return nil
	end
	local ok, obj = pcall(function()
		return (require(m) :: any).new(ctx)
	end)
	if not ok then
		warn("[BossEvent.Rift] " .. name .. ": " .. tostring(obj))
		return nil
	end
	return obj
end

-- api: BossEventController 가 넘겨 주는 것 { eventTime, letterbox, hideHud, holdCharacter, bossModel }
function Rift.run(api, pos: Vector3, profile)
	local T = profile.T
	local camera = workspace.CurrentCamera
	local savedCf, savedFov = camera.CFrame, camera.FieldOfView
	local face = workspace:GetAttribute(ATTR.FACE)
	if typeof(face) ~= "Vector3" or face.Magnitude < 0.1 then
		local d = Vector3.new(savedCf.Position.X - pos.X, 0, savedCf.Position.Z - pos.Z)
		face = if d.Magnitude > 1 then d.Unit else Vector3.new(0, 0, -1)
	end
	local L = Vector3.new(face.X, 0, face.Z).Unit -- 보스가 보는 쪽 (카메라는 이쪽 앞에)
	local R = L:Cross(Vector3.yAxis).Unit
	local U = Vector3.yAxis
	local F = pos -- 보스 최종 자리(땅)
	local C = F - L * profile.RIFT_BACK -- 균열 아래 가운데
	local size = profile.RIFT_SIZE

	local st = { cancelled = false }
	local root = create("Folder", { Name = "BossEventFx" }, camera) -- GamePauseController 가 이 폴더는 멈추지 않음
	local temp = create("Folder", { Name = "Temp" }, root)
	local lb = api.letterbox()
	local hidden, release = {}, nil
	local walkTrack, roarTrack = nil, nil
	local roarSpeed = 0.8 -- 공격 동작으로 대신할 때는 느리게, 전용 포효는 제 속도
	local model, finalPivot, startPivot = nil, nil, nil
	local bossParts = {} -- 판 뒤에서는 숨길 부위
	local function revealAll()
		for _, p in bossParts do
			if p.Parent then
				p.LocalTransparencyModifier = 0
			end
		end
		table.clear(bossParts)
	end
	local bossHead = F + U * 17

	if live then
		Rift.close(0.2)
	end
	local r = buildRift(root, C, L, size)
	live = r

	-- 가림 검사용 (연출 효과·캐릭터·적 제외)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = { root }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(ignore, p.Character)
		end
	end
	local enemies = workspace:FindFirstChild("Enemies")
	if enemies then
		table.insert(ignore, enemies)
	end
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = false -- 충돌 없는 장식 메쉬(난간 등)도 화면을 가리니 같이 본다 (투명한 것은 clearSpot 이 뺀다)

	-- 샷별 방향 (덜 가리는 쪽)
	local side2, lift2 = pickShot(function(s, lift)
		return C + U * 13, F + L * 46 + R * 9 * s + U * (7 + lift)
	end, params)
	local side3, lift3 = pickShot(function(s, lift)
		return F + U * 12, F + L * 40 + R * 12 * s + U * (8 + lift)
	end, params)
	local side4, lift4 = pickShot(function(s, lift)
		return F + U * 6, F + L * 34 + R * 7 * s + U * (2.5 + lift)
	end, params)

	-- 소리·음악
	local sounds = {}
	for _, info in profile.sounds do
		local snd = create("Sound", { SoundId = info.id, Volume = info.volume, PlaybackSpeed = info.speed or 1, Looped = info.loop == true }, lb.gui)
		table.insert(sounds, { info = info, sound = snd })
	end
	local music = profile.music
	local musicSound = create("Sound", { Name = "BossEventMusic", SoundId = music.id, Volume = 0 }, SoundService)
	musicSound.Ended:Once(function()
		musicSound:Destroy()
	end)
	task.delay(40, function()
		if musicSound.Parent then
			musicSound:Destroy()
		end
	end)
	local musicStarted = false

	local flash = create("Frame", { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 0.93, 0.9), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 6 }, lb.gui)
	local title = buildTitle(lb.gui, string.upper(workspace:GetAttribute(ATTR.NAME) or "BOSS"), profile.kicker or "BOSS", profile.tagline or "")

	local warm = warmUp(lb.gui, temp)
	local grade = nil -- 연출 샷 동안의 톤 (profile.grade), 암전 뒤에서 켜고 끔
	local coverIn, coverAt, backAt = T.CUT - COVER_IN, T.CUT - COVER_AT, T.BACK + BACK_FADE
	local trauma = 0
	local fovPunch = 0
	local function bossHeadNow(): Vector3
		local h = model and model.Parent and model:FindFirstChild("Head")
		return if h then h.Position else bossHead
	end
	local ctx = {
		T = T, profile = profile, F = F, C = C, L = L, R = R, U = U, size = size, rift = r,
		savedCf = savedCf, savedFov = savedFov, camera = camera, params = params,
		temp = temp, root = root, lb = lb,
		shake = function(x: number)
			trauma = math.max(trauma, math.clamp(x, 0, 1))
		end,
		fovPunch = function(x: number)
			fovPunch = x
		end,
		clearSpot = clearSpot, pickShot = pickShot, bossHead = bossHeadNow,
	}
	local pieces = {}
	for _, name in { "Walk", "Roar", "Shots" } do
		pieces[name] = loadPiece(name, ctx)
	end
	-- 조각의 메서드 부르기. 돌려줌: 됐는가, 값들. 오류가 나면 그 조각을 끄고 본체 기본 동작으로
	local function call(name: string, method: string, ...)
		local obj = pieces[name]
		if not obj or not obj[method] then
			return false
		end
		local res = table.pack(pcall(obj[method], obj, ...))
		if not res[1] then
			warn(("[BossEvent.Rift] %s.%s: %s"):format(name, method, tostring(res[2])))
			pieces[name] = nil
			if obj.cleanup and method ~= "cleanup" then
				pcall(obj.cleanup, obj)
			end
			return false
		end
		return table.unpack(res, 1, res.n)
	end

	-- 레터박스 들어옴
	tween(lb.top, 0.6, { Size = UDim2.fromScale(1, 0.1) }, Enum.EasingStyle.Quart)
	tween(lb.bottom, 0.6, { Size = UDim2.fromScale(1, 0.1) }, Enum.EasingStyle.Quart)

	local function cleanup()
		pcall(RunService.UnbindFromRenderStep, RunService, BIND)
		for _, name in { "Walk", "Roar", "Shots" } do
			call(name, "cleanup")
		end
		if walkTrack then
			walkTrack:Stop(0.2)
		end
		if roarTrack then
			roarTrack:Stop(0.3)
		end
		if model and model.Parent then
			model:SetAttribute("Alerted", nil)
			model:SetAttribute("FxHidden", nil) -- 잔상은 연출 내내 꺼 둠 (재질을 덮음, 2026-12-26)
		end
		revealAll()
		camera.CameraType = Enum.CameraType.Custom
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if hum then
			camera.CameraSubject = hum -- 연출 중 리스폰해도 지금 캐릭터 기준
		end
		camera.FieldOfView = savedFov
		if release then
			release()
		end
		for _, g in hidden do
			if g.Parent then
				g.Enabled = true
			end
		end
		temp:Destroy()
		lb.gui:Destroy()
		if grade then
			grade:Destroy()
		end
		-- 균열은 조금 더 남았다 닫힘
		r.depth.pull = false
		local idle = RunService.RenderStepped:Connect(function()
			if live == r then
				updateRift(r, os.clock()) -- 닫히기 전까지 틈 그림이 굳지 않게
			end
		end)
		task.delay(1.5, function()
			idle:Disconnect()
			if live == r then
				Rift.close(1.2)
			end
		end)
	end

	-- 글리치 순간들 (① 내 시점)
	local jolts = { 0.3, 0.55, 0.85, 1.02, 1.3, 1.45 }
	local joltDone = {}
	local jolt = nil -- { untilT, offset, roll, fov }
	local phase = {}
	local function once(name: string, t: number, now: number, fn)
		if not phase[name] and now >= t then
			phase[name] = true
			fn()
		end
	end
	local lastNow = api.eventTime()

	local function step(dt: number)
		local now = api.eventTime()
		if st.cancelled then
			return
		end
		local realDt = math.clamp(now - lastNow, 0, 0.1)
		lastNow = now

		-- 연출 도중 다른 코드가 켠 화면도 숨김 (끝나면 같이 다시 켬)
		if phase.hold and now >= (st.nextHide or 0) then
			st.nextHide = now + 0.1
			for _, g in api.hideHud() do
				table.insert(hidden, g)
			end
		end

		-- 소리
		if not musicStarted and now >= music.at then
			musicStarted = true
			musicSound.TimePosition = music.start + math.max(0, now - music.at)
			musicSound:Play()
			tween(musicSound, music.fadeIn, { Volume = music.volume }, Enum.EasingStyle.Sine)
		end
		for _, s in sounds do
			if not s.played and now >= s.info.at and now < s.info.at + 1 then
				s.played = true
				s.sound.TimePosition = s.info.start or 0 -- 음원 중간부터 (포효가 터지는 부분)
				s.sound:Play()
			end
			if s.info.stop and not s.stopped and now >= s.info.stop then
				s.stopped = true
				tween(s.sound, 0.6, { Volume = 0 })
			end
		end

		-- ① 화면 찢김
		once("hold", 0, now, function()
			hidden = api.hideHud()
			release = api.holdCharacter()
			camera.CameraType = Enum.CameraType.Scriptable
		end)
		local shotsIntro = pieces.Shots and pieces.Shots.step
		if shotsIntro and phase.hold and now < coverAt then
			call("Shots", "step", now, realDt)
		end
		for i, jt in jolts do
			if not shotsIntro and not joltDone[i] and now >= jt and now < coverIn then
				joltDone[i] = true
				local k = i / #jolts -- 갈수록 세게
				local sgn = if math.random() < 0.5 then -1 else 1
				jolt = {
					untilT = now + 0.05 + 0.04 * k,
					offset = savedCf.RightVector * sgn * (0.4 + 1.2 * k) + Vector3.new(0, (math.random() - 0.5) * 0.6, 0),
					roll = math.rad(sgn * (2 + 5 * k)),
					fov = (math.random() - 0.3) * 14 * k,
				}
				sliceBurst(lb.gui, 3 + math.floor(6 * k))
				if i % 2 == 0 then
					ghostCharacter(temp, savedCf.RightVector * sgn * (1 + k), if sgn > 0 then Color3.fromRGB(255, 60, 50) else Color3.fromRGB(80, 200, 255))
				end
			end
		end

		-- ② 균열. 컷 전에 암전하고 그 뒤에서 카메라·셔터를 먼저 준비 → 풀·재질이 다 뜬 채로 밝아짐
		once("coverIn", coverIn, now, function()
			tween(lb.fade, COVER_IN - COVER_AT, { BackgroundTransparency = 0 }, Enum.EasingStyle.Linear)
		end)
		once("cover", coverAt, now, function()
			lb.fade.BackgroundTransparency = 0
			-- 낮의 파란 하늘만 누름. 밤은 안개로 이미 잿빛이라 켜면 틈의 붉은빛만 갈색으로 바램 (첫 출현은 늘 밤 20시쯤, 2026-12-26)
			if profile.grade and game:GetService("Lighting"):GetAttribute("DayPhase") ~= "Night" then
				grade = create("ColorCorrectionEffect", profile.grade, camera)
			end
			for _, s in r.slats do
				s.part.Transparency = 0
				if s.groove then
					s.groove.Transparency = 0
				end
			end
			for _, fp in r.frame do
				fp.part.Transparency = 0
			end
		end)
		once("cut", T.CUT, now, function()
			tween(lb.fade, 0.1, { BackgroundTransparency = 1 }, Enum.EasingStyle.Linear)
			r.light.Brightness = 0.6
			setMode(r, "seam")
		end)
		if phase.cut and not phase.burst then
			-- 공간이 셔터 둘레로 갈라지고(틈이 퍼짐), 셔터가 떨리다 부풀어 오름
			r.open = 1.0 * easeOut((now - T.CUT) / 0.35)
			local k = clamp01((now - T.SEAM) / (T.BURST - T.SEAM))
			r.seam = if now >= T.SEAM then 0.3 + 0.7 * k else 0
			local mid = (r.slatCount + 1) / 2
			for _, s in r.slats do
				local bulge = k * k * (1.2 - math.abs(s.i - mid) / mid) * 1.8
				local jit = (math.noise(now * 30, s.i) * 0.25 + (if now < T.CUT + 0.25 then (math.random() - 0.5) * 0.8 else 0)) * (0.3 + k)
				local cf = s.home * CFrame.new(jit, 0, -bulge) * CFrame.Angles(math.rad(jit * 6), 0, 0)
				s.part.CFrame = cf
				if s.groove then
					s.groove.CFrame = cf * CFrame.new(0, s.part.Size.Y / 0.78 * 0.5, 0.06)
				end
			end
			r.light.Brightness = 0.6 + 2.5 * k
		end
		once("burst", T.BURST, now, function()
			burstSlats(r, L)
			r.seam = 0
			r.fire:Emit(8)
			r.sparks:Emit(110)
			setMode(r, "open")
			r.light.Brightness = 7
			tween(r.light, 1.5, { Brightness = 1.6 }) -- 보스가 분홍으로 하얗게 뜨지 않게 낮게
			trauma = 1
			fovPunch = 14
			flash.BackgroundTransparency = 0.15
			tween(flash, 0.25, { BackgroundTransparency = 1 })
		end)
		r.depth.pull = now >= T.BURST + 0.35 and now < T.RISE -- 쇳조각은 보스가 나오는 컷 전까지만
		if phase.burst then
			for _, w in r.smokeWalls do
				w:update(now - T.BURST)
			end
			-- 터지며 틈이 한 번 더 벌어졌다 자리 잡음
			local k = clamp01((now - T.BURST) / 0.8)
			r.open = 1 + 0.18 * math.sin(math.pi * k) * (1 - k * 0.5)
		end
		updateFlying(r, realDt)
		updateRift(r, now)

		once("warmDone", T.RISE, now, warm.clear)
		once("shardsGone", T.RISE, now, function()
			r.depth:clearShards() -- 샷이 바뀌는 순간에 치움 (판 앞에 떠 있어 걸어 나오는 보스 몸 앞에 보임)
		end)

		-- ③ 보스가 비집고 나옴
		if now >= T.RISE and model == nil then
			local m = api.bossModel()
			local depth = workspace:GetAttribute(ATTR.DEPTH) or 0
			if m and depth > 0 and m:GetPivot().Position.Y < F.Y - depth * 0.4 then
				model = m
				finalPivot = m:GetPivot() + Vector3.new(0, depth, 0)
				startPivot = finalPivot - L * (profile.RIFT_BACK + 10) -- 보스 앞뒤 길이 18: 처음엔 판 뒤에 다 숨어 있게 (몸 앞이 판 뒤 1)
				local head = m:FindFirstChild("Head")
				if head then
					bossHead = (finalPivot * m:GetPivot():ToObjectSpace(head.CFrame)).Position
				end
				local def = EnemyDatabase.get(workspace:GetAttribute(ATTR.ID))
				local animator = m:FindFirstChildWhichIsA("Animator", true)
				if def and def.animations and animator then
					local walkId = def.animations.walk or EnemyConfig.ZOMBIE_ANIMATIONS.walk -- 전용 걷기가 없으면 공통 좀비 걷기 (공장 Foreman)
					if walkId and walkId ~= "" then
						local a = create("Animation", { AnimationId = walkId })
						walkTrack = animator:LoadAnimation(a)
						walkTrack.Priority = Enum.AnimationPriority.Action
						if not pieces.Walk then
							walkTrack:Play(0.2, 1, profile.walkAnimSpeed or 0.95)
						end
					end
					local ownRoar = profile.roarAnim or def.animations.roar
					local roarId = ownRoar or def.animations.attack -- 전용 포효가 없으면 공격 동작
					if ownRoar then
						roarSpeed = 1
					end
					if roarId then
						roarTrack = animator:LoadAnimation(create("Animation", { AnimationId = roarId }))
						roarTrack.Priority = Enum.AnimationPriority.Action2
						-- 젤히며 울부짖는 순간 화면 흔들림
						roarTrack:GetMarkerReachedSignal(profile.roarMarker or "Roar"):Connect(function()
							trauma = math.max(trauma, 0.5)
							call("Roar", "marker", api.eventTime())
						end)
					end
				end
				m:SetAttribute("Alerted", true) -- 톱니가 빨리 (GearSpinController, 내 화면에서만)
				for _, p in m:GetDescendants() do
					if p:IsA("BasePart") then
						table.insert(bossParts, p)
					end
				end
				m:SetAttribute("FxHidden", true) -- 분홍·하늘 잔상·괤도 잔해(DimensionFxController)는 모델 밖 복제라 따로 숨김
				ctx.model, ctx.finalPivot, ctx.startPivot = m, finalPivot, startPivot
				ctx.animator, ctx.walkTrack, ctx.roarTrack = animator, walkTrack, roarTrack
				call("Walk", "begin", now)
			else
				model = false
			end
		end
		if model and model.Parent and now <= T.RISE + T.RISE_TIME + 0.1 then
			-- 처음엔 힘주며 조금(끜 듯 멈칫), 그다음 쭉 걸어 나옴. 끝은 정확히 최종 자리
			local x = clamp01((now - T.RISE) / T.RISE_TIME)
			local k
			-- 처음 1초(가까이 보는 샷)에 몸 앞부분이 틈을 뚫고 나오게 (0.3 = 7 스터드)
			if x < 0.3 then
				k = 0.3 * easeOut(x / 0.3)
			elseif x < 0.42 then
				k = 0.3 + 0.02 * (x - 0.3) / 0.12
			else
				k = 0.32 + 0.68 * easeInOut((x - 0.42) / 0.58)
			end
			local walked = call("Walk", "step", now, realDt) -- 등장 동작 조각이 있으면 자리·투명도를 맡음
			if not walked then
				if walkTrack and not walkTrack.IsPlaying and x < 1 then
					walkTrack:Play(0.2, 1, profile.walkAnimSpeed or 0.95)
				end
				local wobble = if x < 0.42 then math.noise(now * 14, 7) * 0.5 else 0
				model:PivotTo(startPivot:Lerp(finalPivot, k) * CFrame.new(wobble, 0, 0))
			end
			-- 판(균열 평면) 뒤 부위는 숨김 → 판을 지나며 나타남. 틈 속은 그림이 불투명이라 안 보이고, 틈 밖으로 비치는 것만 막음
			for _, p in if walked then {} else bossParts do
				local s = (p.Position - C):Dot(L)
				p.LocalTransparencyModifier = math.clamp(1 - (s + 0.3) / 1.8, 0, 1)
			end
			if x >= 1 and not walked and walkTrack and walkTrack.IsPlaying then
				walkTrack:Stop(0.3)
			end
		end
		once("walkEnd", T.RISE + T.RISE_TIME, now, function()
			if not call("Walk", "finish") then
				if walkTrack then
					walkTrack:Stop(0.3)
				end
				trauma = math.max(trauma, 0.55)
			end
			revealAll()
		end)

		-- ④ 이름
		once("roar", T.HERO + 0.05, now, function()
			if roarTrack then
				roarTrack:Play(0.15, 1, roarSpeed)
			end
			call("Roar", "start", now)
		end)
		if now >= T.HERO and now < backAt then
			call("Roar", "step", now, realDt)
		end
		-- 이름 카드 자리: 로우 앵글 컷과 함께 아래 검은 띠가 커짐
		once("titleBar", T.HERO, now, function()
			tween(lb.bottom, 0.45, { Size = UDim2.fromScale(1, TITLE_BAR) }, Enum.EasingStyle.Quart)
		end)
		once("title", T.TITLE, now, function()
			showTitle(title)
		end)
		once("back", T.BACK, now, function()
			-- 내 자리까지 날아가면 건물 속을 지나감 → 암전하고 컷 (2026-12-26)
			hideTitle(title, BACK_FADE)
			tween(lb.fade, BACK_FADE, { BackgroundTransparency = 0 }, Enum.EasingStyle.Linear)
		end)
		once("backCut", backAt, now, function()
			lb.fade.BackgroundTransparency = 0
			lb.top.Size, lb.bottom.Size = UDim2.fromScale(1, 0), UDim2.fromScale(1, 0)
			trauma, fovPunch = 0, 0
			if grade then
				grade.Enabled = false
			end
			call("Roar", "leave")
		end)
		once("backShow", T.BACK + BACK_HOLD, now, function()
			tween(lb.fade, math.max(0.1, T.DONE - T.BACK - BACK_HOLD - 0.04), { BackgroundTransparency = 1 }, Enum.EasingStyle.Sine)
		end)

		---------------- 카메라
		if not phase.hold then
			warm.place(camera.CFrame, camera.FieldOfView, false)
			warm.follow(camera.CFrame)
			return -- 연출 0초 전(LEAD)에는 내 카메라 그대로
		end
		trauma = math.max(0, trauma - realDt * 1.3)
		fovPunch = fovPunch * math.exp(-realDt * 7)
		local eye, look, fov, roll
		if now < backAt then
			local ok, e, l, f, ro = call("Shots", "camera", now, realDt)
			if ok and e and l then
				eye, look, fov, roll = e, l, f or savedFov, ro or 0
			end
		end
		if eye then
			-- 카메라 조각이 정함
		elseif now < coverAt then
			-- ① 내 시점, 천천히 조임
			local k = clamp01(now / T.CUT)
			eye = savedCf.Position
			look = savedCf.Position + savedCf.LookVector * 50
			fov = savedFov - 8 * easeInOut(k)
			roll = 0
			if jolt and now < jolt.untilT then
				eye += jolt.offset
				look += jolt.offset * 0.5
				roll = jolt.roll
				fov += jolt.fov
			end
		elseif now < T.RISE then
			-- ② 균열 와이드, 천천히 다가감 + 살짝 롤
			local k = easeOut((now - T.CUT) / (T.RISE - T.CUT))
			local target = C + U * 13
			local want = F + L * (46 - 8 * k) + R * 9 * side2 + U * (7 + lift2 - 1.5 * k)
			fov = 62 - 4 * k
			roll = math.rad(-2 * side2 * (1 - k))
			if now < T.BURST then
				-- 터지기 전: 셔터를 화면 가득. 땅·풀은 카메라가 온 뒤 1초 넘게 걸려 제 모습이 되므로, 바뀌는 순간이 화면 밖·섬광 속에 있게 (2026-12-26)
				local c = clamp01((now - T.CUT) / (T.BURST - T.CUT))
				want = C + L * (27 - 3 * c) + R * 6 * side2 + U * 15
				target = C + U * 15
				fov = 42
			end
			eye = clearSpot(target, want, params)
			look = target
		elseif now < T.HERO then
			-- ③ 손 클로즈업(낮게) → 뒤로 빠지며 전신, 보스 머리를 따라감
			local x = (now - T.RISE) / (T.HERO - T.RISE)
			local k = easeInOut((x - 0.3) / 0.7)
			local near = C + L * 27 + R * 9 * side3 + U * (5 + lift3)
			local far = F + L * 40 + R * 12 * side3 + U * (8 + lift3)
			local target = F + U * 12
			eye = clearSpot(target, near:Lerp(far, k), params)
			local head = bossHeadNow()
			look = (C + L * 2 + U * 12):Lerp(head - U * 5, easeInOut(x * 1.4))
			fov = 50 + 8 * k
			roll = 0
		elseif now < backAt then
			-- ④ 로우 앵글 히어로, 아주 느린 돌리 인
			local k = easeOut((now - T.HERO) / (T.BACK - T.HERO))
			local want = F + L * (34 - 5 * k) + R * 7 * side4 + U * (2.5 + lift4)
			eye = clearSpot(F + U * 6, want, params)
			look = F + U * 9 -- 배 쪽 (아래 검은 띠 위로 얼굴·가슴이 오게)
			fov = 50 - 6 * k
			roll = 0
		else
			-- ⑤ 내 시점 (암전 뒤에서 컷)
			eye = savedCf.Position
			look = eye + savedCf.LookVector * 10
			fov = savedFov
			roll = 0
		end
		-- 흔들림: 위치 + 회전 노이즈, 세기²
		local s = trauma * trauma
		local n1, n2, n3 = math.noise(now * 22, 1), math.noise(now * 22, 2), math.noise(now * 22, 3)
		local cf = CFrame.lookAt(eye + Vector3.new(n1, n2, n3) * 0.6 * s, look, U)
		cf *= CFrame.Angles(n1 * 0.04 * s, n2 * 0.04 * s, roll + n3 * 0.05 * s)
		camera.CFrame = cf
		camera.FieldOfView = math.clamp(fov + fovPunch, 20, 100)
		if now < T.BURST then
			warm.follow(cf)
		end
		if now < T.CUT then
			warm.place(cf, camera.FieldOfView, true) -- 위 검은 띠·암전 뒤라 안 보임
		elseif #warm.parts > 0 then
			warm.hideParts()
		end
	end

	local ok, err = pcall(function()
		RunService:BindToRenderStep(BIND, Enum.RenderPriority.Last.Value, function(dt)
			local fine, e = pcall(step, dt)
			if not fine then
				warn("[BossEvent.Rift] " .. tostring(e))
				st.cancelled = true
			end
		end)
		while not st.cancelled and api.eventTime() < T.DONE do
			task.wait()
		end
	end)
	cleanup()
	if not ok then
		error(err, 0)
	end
end

return Rift
