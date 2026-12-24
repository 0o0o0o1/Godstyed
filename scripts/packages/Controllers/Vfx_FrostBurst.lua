--!strict
-- 서리 나비 폭발 (서리날개 레이피어 1번 스킬: 기본공격을 정한 횟수만큼 맞히면 적에게서 터짐). 2026-12-24
--   견본(Blender)의 길·시간·크기를 그대로 옮김: 저장소 scripts/rapier_fx/burst_time.py·burst_swarm.py → burst_export.py 가 아래 Data 표로 뽑음.
--   시각 t: 0 = 터지는 순간
--     ~ -0.15        칼 둘레에 모인 나비가 돎 (payload.gather 가 있을 때만)
--     -0.15 ~ 0      마지막 찌르기가 닿음 → 모인 나비가 모두 적 가슴으로
--     0              번쩍임 0.09초 + 바늘 빛줄 → 깨진 얼음 고리(끊긴 호)·조각
--     언커먼(small)    나비 16마리가 나선으로 퍼지며 날개 끝에서부터 가루로
--     레어(rare)       얼음 조각이 위로 솟구치고 22마리가 두 줄기로 꼬이며 솟음 (아래는 좁고 위로 갈수록 넓게)
--     에픽(epic)       옆으로 기운 얼음 고리가 하나 더 엇갈리고, 28마리가 네 갈래로 갈라짐
--     레전더리(legend) 기운 고리 + 19마리가 낮고 넓게 → 0.34초에 두 번째 물결: 위쪽 고리·번쩍임과 함께 17마리가 가운데서 솟음
--     데이사이드(grand) 큰 나비 한 마리가 날개를 확 펼침 → 0.44초부터 끝에서부터 46마리 떼로 흩어짐
--     끝까지          찬 김과 바닥 서리
--   날개는 Beam: 주변 빛을 안 받아 밤에도 색이 그대로고, 두 끝 방향으로 진짜 날개처럼 휨. 흩어지는 단계는 그림 띠에 구워 둠(위 → 아래).
--   켤 때 칼에 스미는 나비·맞힐수록 점점 빛나는 무기 = 아래 Swarm 모듈 (캐릭터 속성 SwarmHits 를 읽음)
--   한 벌(rig)을 만들어 두고 돌려 씀 — 3대마다 터지는 스킬이라 매번 새로 만들면 끊김.
-- payload: { phase = "begin" } = 스킬을 켬 / { phase = "prepare", grade } = 레이피어를 듦 /
--   { phase = "burst", origin = 때린 사람 CFrame, target = 맞은 자리(가슴), grade = 등급, victim = 맞은 모델?, gather = 칼 둘레에서 도는 시간?, lead = 신호부터 터지기까지?, timeScale? }
--   게임은 lead = 0 (Skill.SwarmState): 찌르기가 닿았다는 신호가 온 바로 그때 터짐. lead 가 없으면(미리보기) 나비가 날아드는 0.15초부터 나옴
-- 원본: 저장소 scripts/packages/Controllers/Vfx_FrostBurst.lua (Data = Vfx_FrostBurst_Data.lua, Preview = Vfx_FrostBurst_Preview.lua, Swarm = Vfx_FrostBurst_Swarm.lua)

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지 동안 멈추는 시간
local realTask = task -- 그림 받기는 게임이 멈춘 동안에도 계속
local os, task = GameClock.os, GameClock.task
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Kit = require(script.Parent.Parent.VfxKit)
local CameraShake = require(game:GetService("ReplicatedStorage").Shared.Util.CameraShake)
local DATA = require(script.Data) :: any
local seq = Kit.seq
local swarm: any = nil -- 칼의 빛과 켤 때 나비 (Swarm 모듈, 맨 아래에서 켬)

-- 그림: 저장소 scripts/rapier_fx/game_tex.py, 번호 exports/texture_ids.json RapierFx
local function id(n: number): string
	return "rbxassetid://" .. string.format("%d", n)
end
local IMG = {
	wingA = id(87354764466682), -- 작은 나비 한쪽 날개, 여덟 단계
	fore = { id(80961052086137), id(70429561727925), id(117040515229244) }, -- 큰 나비 앞날개, 네 단계씩 세 장
	hind = { id(76997013808521), id(70895979527574), id(99704364522353) },
	body = id(110930840773394),
	shard = id(124213743855081), -- 얼음 조각 네 가지
	flash = id(108287489283271),
	floor = id(98229818628378),
	glit = id(131489179291373),
	mist = { id(95169735442962), id(118119420459654), id(97465443832398), id(93100877546879) },
}

-- 조정용 (크기·빠르기·나비 수는 견본 숫자라 burst_time.py 에서)
local LOOK = { Uncommon = "small", Rare = "rare", Epic = "epic", Legendary = "legend", Deicide = "grand" } -- 등급 → Data 의 덩어리 이름
local HIT, BIG_AT, BIG_BREAK, BIG_D, BIG_S = -0.15, 0.02, 0.44, 0.36, 1.52
local WING_GLOW, BIG_GLOW, SHARD_GLOW = 1.12, 1.45, 1.15 -- 밝기 배율
local LIGHT_POWER = 1.7
local FAR = 150 -- 이보다 먼 폭발은 가루·조각을 줄임
local KEEP, MAX_IDLE = 40, 3 -- 안 쓰는 벌을 두는 시간(초), 등급마다 남겨 두는 수
-- 등급마다 다른 값: stop = 벌을 거두는 때, frost = 바닥 서리가 다 사라지는 때, lamp = 등불이 닿는 거리, wide·tall = 터질 때 솟는 김의 넓이·크기, shake = 화면 흔들림
local KIND = {
	small = { stop = 1.35, frost = 1.3, lamp = 20, wide = 1.5, tall = 1, shake = 0.34 },
	rare = { stop = 1.44, frost = 1.39, lamp = 22, wide = 1.76, tall = 1.15, shake = 0.38 },
	epic = { stop = 1.53, frost = 1.48, lamp = 24, wide = 2.03, tall = 1.3, shake = 0.42 },
	legend = { stop = 1.85, frost = 1.78, lamp = 26, wide = 2.29, tall = 1.45, shake = 0.46 },
	grand = { stop = 2.15, frost = 2.05, lamp = 28, wide = 2.55, tall = 1.6, shake = 0.5 },
}

-- 터지는 소리 (2026-12-24 사용자가 고름: 4나 서리 돌풍 + 두 번째 소리. 직접 만든 소리, docs/handoff/레이피어_소리.md)
--   소리는 틀고 나서 0.04초쯤 뒤에 들려서, 신호를 받자마자 틀어야 다음 장에 그려지는 번쩍임과 맞음
local SMALL, GRAND, WAVE = "rbxassetid://122896349011128", "rbxassetid://102868160063796", "rbxassetid://101256898705044"
local SOUNDS = {
	small = { id = SMALL, volume = 0.9, speed = 1.04, range = 160 },
	rare = { id = SMALL, volume = 0.95, speed = 0.98, range = 170 },
	epic = { id = GRAND, volume = 0.9, speed = 1.08, range = 180 },
	legend = { id = GRAND, volume = 0.95, speed = 1.03, range = 190 },
	grand = { id = GRAND, volume = 1, speed = 0.98, range = 200 },
}
local AGAIN = { -- 레전더리: 두 번째 물결 / 데이사이드: 큰 나비가 떼로 흩어질 때
	legend = { id = WAVE, volume = 0.85, speed = 1.04, range = 190 },
	grand = { id = WAVE, volume = 0.9, speed = 0.96, range = 200 },
}
Kit.preloadSounds(SOUNDS)
Kit.preloadSounds(AGAIN)

-- 마을은 화면 전체에 따뜻한 색 보정(255,238,210)이 걸려 파랑이 청록·흰색이 누렇게 보임 → 그만큼 파랗게 당겨 둠
local WING_TINT, SHARD_TINT = ColorSequence.new(Color3.fromRGB(216, 212, 255)), ColorSequence.new(Color3.fromRGB(188, 216, 255))
local ICE_WHITE, ICE_BLUE = Color3.fromRGB(186, 224, 255), Color3.fromRGB(66, 156, 255)
local MIST_COLOR = Color3.fromRGB(196, 218, 255)
local V, CF = Vector3.new, CFrame.fromMatrix
local exp, sin, cos, sqrt, abs, max, min, clamp, floor, pi = math.exp, math.sin, math.cos, math.sqrt, math.abs, math.max, math.min, math.clamp, math.floor, math.pi
local UP = Vector3.yAxis
local LAMP = V(-0.35, 0.82, 0.45).Unit -- 날개 면의 밝기를 가르는 빛 방향
local CHEST = V(0, 3.1, 0)
local WAVE_AT = V(0, 5.6, 0) -- 두 번째 물결이 터지는 자리

local FrostBurst = {}

---------------------------------------------------------------- 견본의 식 (burst_swarm.py 와 같게. 한쪽을 바꾸면 같이)

local function ease(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function back(x: number, k: number): number -- 살짝 넘쳤다 돌아오는 커짐
	x = clamp(x, 0, 1) - 1
	return 1 + (k + 1) * x * x * x + k * x * x
end
local function flap(ph: number): number -- 작은 나비 날갯짓 (도): 빠르게 내려치고 천천히 올림
	ph %= 1
	if ph < 0.42 then
		return 74 - 96 * (0.5 - 0.5 * cos(pi * ph / 0.42))
	end
	return -22 + 96 * (0.5 - 0.5 * cos(pi * (ph - 0.42) / 0.58))
end
local BIG_KEYS = { { 0, 80 }, { 0.03, 78 }, { 0.15, 2 }, { 0.2, 9 }, { 0.32, 17 }, { 0.4, 34 }, { 0.44, 38 }, { 0.53, -14 }, { 0.7, -8 }, { 1.2, 6 } }
local function bigFlap(t: number): number -- 큰 나비: 접힘 → 확 펼침 → 숨 고르기 → 들었다가 힘껏 내려치며 흩어짐
	if t <= 0 then
		return 80
	end
	for i = 2, #BIG_KEYS do
		local b = BIG_KEYS[i]
		if t < b[1] then
			local a = BIG_KEYS[i - 1]
			return a[2] + (b[2] - a[2]) * ease((t - a[1]) / (b[1] - a[1]))
		end
	end
	return 6
end
local function glowAt(grand: boolean, wave: number?, t: number): number -- 폭발 빛 세기
	local function L(t0: number, a: number): number
		return if t < t0 then 0 else a * (0.75 * exp(-(t - t0) / 0.07) + 0.25 * exp(-(t - t0) / 0.32))
	end
	local v = L(HIT, 0.16) + L(0, 1)
	if grand then
		v += L(BIG_AT, 0.5) + L(BIG_BREAK, 0.75) + 0.3 * ease(t / 0.1) * (1 - ease((t - 0.5) / 0.4))
	elseif wave then
		v += L(wave, 0.6)
	end
	return v
end
-- 나비 길: f = { 태어남, 사는 시간, 크기, 끝 거리, 오르는 높이, 날갯짓 빠르기, 첫 위상, 시작 각도, 도는 각도, 시작 거리, 시작 높이 }
local function pathAt(f: { number }, t: number): Vector3
	local dt = max(t - f[1], 0)
	local u = dt / f[2]
	local r = f[10] + (f[4] - f[10]) * (1 - exp(-3.8 * u)) / 0.978 + 0.5 * u
	local a = f[8] + f[9] * (1 - exp(-2.3 * u)) / 0.9
	local y = f[11] + f[5] * (1 - exp(-2.6 * u)) / 0.926 + 0.7 * u * u + 0.13 * sin(2 * pi * (f[7] + f[6] * (t - f[1]) - 0.3)) * min(1, u * 5) * (f[3] / 0.4)
	return V(r * cos(a), max(y, 0.75), -r * sin(a))
end
FrostBurst.pathAt = pathAt
-- 나는 자세: 나는 쪽으로 머리, 도는 안쪽으로 기울임. X = 오른 날개, Y = 머리, Z = 등
local function heading(d: Vector3, lift: number, bank: Vector3): (Vector3, Vector3, Vector3)
	local y = (d + V(0, lift * max(d.Magnitude, 1.5), 0)).Unit
	local up = UP + bank
	local z = (up - y * up:Dot(y)).Unit
	return y:Cross(z), y, z
end

---------------------------------------------------------------- 날개 (Beam 한 장)

-- 날개 옆모습: 가로 x 가 뿌리에서 얼마나 떨어졌나 → (옆, 위). 끝이 늦게 따라오며 휨
local function profile(angle: (number) -> number, ph: number, amp: number, off: number, x: number): (number, number)
	local r = max(0, x) / 2.9
	local t = math.rad(angle(ph - 0.1 * r ^ 1.5) * amp + off)
	local z = 0.16 * r * (1 - r)
	return x * cos(t) - z * sin(t), x * sin(t) + z * cos(t)
end

type Wing = { a0: Attachment, a1: Attachment, beam: Beam, side: number, stage: number }

local function wingBeam(part: BasePart, texture: string, stages: number): Beam
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = Instance.new("Attachment"), Instance.new("Attachment")
	b.Attachment0.Parent, b.Attachment1.Parent = part, part
	b.Texture = texture
	b.TextureMode = Enum.TextureMode.Stretch
	b.TextureLength = 1 / stages
	b.TextureSpeed = 0
	b.LightInfluence = 0
	b.LightEmission = 0
	b.Color = WING_TINT
	b.Transparency = NumberSequence.new(0)
	b.Segments = 6
	b.FaceCamera = false
	b.Enabled = false
	b.Parent = part
	return b
end
local function newWing(part: BasePart, texture: string, stages: number, side: number): Wing
	local b = wingBeam(part, texture, stages)
	return { a0 = b.Attachment0 :: Attachment, a1 = b.Attachment1 :: Attachment, beam = b, side = side, stage = -1 }
end
-- p = 몸 가운데, X·Y·Z = 자세, s = 크기, mid = 이 날개 그림의 가운데가 머리 쪽으로 얼마나, wide = 그림 세로 길이
-- (x0,y0)-(x1,y1) = 뿌리·끝, (tx,ty) = 그 자리에서 뻗는 방향. 밝기는 면이 빛을 보는 정도
local function setWing(w: Wing, p: Vector3, X: Vector3, Y: Vector3, Z: Vector3, s: number, mid: number, wide: number, c: { number }, lo: number, hi: number, glow: number)
	local side = X * w.side
	local at = p + Y * (mid * s)
	local d0, d1 = side * c[5] + Z * c[6], side * c[7] + Z * c[8]
	local tail = -Y
	w.a0.CFrame = CF(at + (side * c[1] + Z * c[2]) * s, d0, tail)
	w.a1.CFrame = CF(at + (side * c[3] + Z * c[4]) * s, d1, tail)
	local b = w.beam
	b.CurveSize0, b.CurveSize1 = c[9] * s, c[9] * s
	b.Width0, b.Width1 = wide * s, wide * s
	b.Brightness = (lo + abs(d1:Cross(tail):Dot(LAMP)) ^ 1.6 * (hi - lo)) * glow
end
local curve = table.create(9, 0)
local function wingCurve(angle: (number) -> number, ph: number, amp: number, off: number): { number }
	local x0, y0 = profile(angle, ph, amp, off, -0.2)
	local xa, ya = profile(angle, ph, amp, off, 0.5)
	local xb, yb = profile(angle, ph, amp, off, 2.4)
	local x1, y1 = profile(angle, ph, amp, off, 3)
	local la, lb = sqrt((xa - x0) ^ 2 + (ya - y0) ^ 2), sqrt((x1 - xb) ^ 2 + (y1 - yb) ^ 2)
	local c = curve
	c[1], c[2], c[3], c[4] = x0, y0, x1, y1
	c[5], c[6], c[7], c[8] = (xa - x0) / la, (ya - y0) / la, (x1 - xb) / lb, (y1 - yb) / lb
	c[9] = sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2) / 3
	return c
end

---------------------------------------------------------------- 한 벌 만들기

local function emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.LightInfluence, e.LightEmission = 0, 0, 1
	e.Texture = IMG.glit
	e.SpreadAngle = Vector2.new(180, 180)
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	return e
end
local DUST_FADE = seq({ { 0, 0.1 }, { 0.4, 0.15 }, { 1, 1 } })
local function dustSize(a: number): NumberSequence
	return seq({ { 0, a, a * 0.45 }, { 1, a * 0.4, a * 0.2 } })
end
local function attach(part: BasePart, p: Vector3?): Attachment
	local a = Instance.new("Attachment")
	if p then
		a.Position = p
	end
	a.Parent = part
	return a
end

type Fly = { f: { number }, wings: { Wing }, trailAt: Attachment, trail: ParticleEmitter, tips: { Attachment }, crumbs: { ParticleEmitter }, on: boolean, crumb: boolean, trailOn: boolean }
type Ice = { beam: Beam, a0: Attachment, a1: Attachment, on: boolean, d: { number }, arc: { number }?, wide: number }

local function newFly(air: BasePart, f: { number }): Fly
	local at = attach(air)
	local tips = { attach(air), attach(air) }
	local crumbs = {}
	for i = 1, 2 do
		crumbs[i] = emitter(tips[i], { Lifetime = NumberRange.new(0.22, 0.6), Speed = NumberRange.new(0.3, 2.2), Drag = 3, Size = dustSize(0.042), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 1.8 })
	end
	return {
		f = f,
		wings = { newWing(air, IMG.wingA, 8, 1), newWing(air, IMG.wingA, 8, -1) },
		trailAt = at,
		trail = emitter(at, { Lifetime = NumberRange.new(0.2, 0.55), Speed = NumberRange.new(0.1, 0.8), Drag = 3, Size = dustSize(0.034), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 1.6 }),
		tips = tips,
		crumbs = crumbs,
		on = false,
		crumb = false,
		trailOn = false,
	}
end
local function newIce(air: BasePart, k: number, d: { number }, arc: { number }?): Ice
	local b = wingBeam(air, IMG.shard, 4)
	b.FaceCamera = true
	b.Segments = 1
	b.LightEmission = 0.15
	b.Color = SHARD_TINT
	b.Transparency = NumberSequence.new(0.04)
	b.Brightness = SHARD_GLOW * (0.75 + 0.85 * ((k * 0.618) % 1) ^ 2) -- 조각마다 반짝임이 다름
	return { beam = b, a0 = b.Attachment0 :: Attachment, a1 = b.Attachment1 :: Attachment, on = false, d = d, arc = arc, wide = 0 }
end

type Rig = {
	kind: string, grand: boolean, look: any, wave: number?, data: any, folder: Folder, base: BasePart, air: BasePart,
	flies: { Fly }, gather: { Fly }, ices: { Ice }, rays: { Ice }, big: { fore: { Wing }, hind: { Wing }, body: Wing }?,
	burst: { ParticleEmitter }, again: { ParticleEmitter }, wingDust: { { e: ParticleEmitter, at: Attachment, d: { number }, fired: boolean } },
	mist: { { e: ParticleEmitter, at: number, fired: boolean } }, flash: { Flash },
	floorPart: BasePart, floor: ImageLabel, light: PointLight, offsets: boolean, freed: number, bigOn: boolean,
}
local idle: { [string]: { Rig } } = {}
for kind in KIND do
	idle[kind] = {}
end

-- 번쩍임 한 장: 화면을 똑바로 보게 매 장 놓는 Beam (FaceCamera 를 켜면 그림이 좌우로 뒤집힘). (BillboardGui 는 켠 첫 장에 크기 계산이 늦어, 제일 밝은 순간이 반 칸 옆에 찍힘 - 2026-12-24 마을 녹화로 확인)
type Flash = { beam: Beam, a0: Attachment, a1: Attachment, t0: number, pos: Vector3, size: number, rot: number, near: number }
local function flashCard(air: BasePart, t0: number, pos: Vector3, size: number, rot: number, near: number): Flash
	local b = wingBeam(air, IMG.flash, 1)
	b.Segments, b.Brightness = 1, 3
	b.Color = ColorSequence.new(Color3.fromRGB(206, 236, 255))
	return { beam = b, a0 = b.Attachment0 :: Attachment, a1 = b.Attachment1 :: Attachment, t0 = t0, pos = pos, size = size, rot = rot, near = near }
end

local function build(kind: string): Rig
	local D = DATA[kind]
	local set = D.set
	local grand, look = kind == "grand", (KIND :: any)[kind]
	local wave: number? = set.wave -- 두 번째 물결이 터지는 때 (레전더리만)
	local folder = Instance.new("Folder")
	folder.Name = "FrostBurstRig"
	folder:SetAttribute("Kind", kind)
	local function plate(name: string): BasePart
		local p = Instance.new("Part")
		p.Name = name
		p.Size = V(0.2, 0.2, 0.2)
		p.Transparency = 1
		Kit.decor(p)
		p.Parent = folder
		return p
	end
	local base, air = plate("Ground"), plate("Air")
	local rig: any = { kind = kind, grand = grand, look = look, wave = wave, data = D, folder = folder, base = base, air = air, flies = {}, gather = {}, ices = {}, rays = {}, burst = {}, again = {}, wingDust = {}, mist = {}, flash = {}, offsets = false, freed = 0, bigOn = false }

	for i, f in D.fly do
		rig.flies[i] = newFly(air, f)
	end
	for i, g in D.gather do
		rig.gather[i] = newFly(air, g)
	end
	for i, d in D.spray do
		table.insert(rig.ices, newIce(air, i, d))
	end
	for i, d in D.ring do
		table.insert(rig.ices, newIce(air, i + 7, d, D.arc[d[1]]))
	end
	for i, d in D.ray do -- 바늘처럼 뻗는 빛줄 (그림 없이 끝으로 갈수록 가늘게)
		local r = newIce(air, i, d)
		r.beam.Texture = ""
		r.beam.LightEmission, r.beam.Brightness = 1, 1.7
		r.beam.Color = ColorSequence.new(Color3.fromRGB(150, 204, 255))
		rig.rays[i] = r
	end
	if grand then
		local big = { fore = {}, hind = {} } :: any
		for i, side in { 1, -1 } do
			big.hind[i] = newWing(air, IMG.hind[1], 4, side)
			big.fore[i] = newWing(air, IMG.fore[1], 4, side)
			big.hind[i].beam.Segments, big.fore[i].beam.Segments = 12, 12
			big.hind[i].beam.LightEmission, big.fore[i].beam.LightEmission = 0.3, 0.3 -- 큰 나비는 빛이 번지게
		end
		big.body = newWing(air, IMG.body, 1, 1)
		big.body.beam.FaceCamera, big.body.beam.Segments, big.body.beam.LightEmission = true, 1, 0.5
		big.body.beam.ZOffset = 0.05
		rig.big = big
		for i, d in D.wingdust do
			local at = attach(air)
			rig.wingDust[i] = { at = at, d = d, fired = false, e = emitter(at, {
				Lifetime = NumberRange.new(0.3, 0.95), Speed = NumberRange.new(1, 6.5), Drag = 4.2, SpreadAngle = Vector2.new(48, 48), EmissionDirection = Enum.NormalId.Top,
				Size = dustSize(0.046), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 1.8,
			}) }
		end
	end

	-- 가운데서 터지는 가루 (흰 것·푸른 것)
	local function pop(at: Vector3, list: { ParticleEmitter }, reach: number)
		local chest = attach(air, at)
		for i, tint in { ICE_WHITE, ICE_BLUE } do
			list[i] = emitter(chest, { Lifetime = NumberRange.new(0.25, 0.75), Speed = NumberRange.new(reach * 0.5, reach * 3.2), Drag = 4.6, Acceleration = V(0, -1, 0), Size = dustSize(0.05), Transparency = DUST_FADE, Color = ColorSequence.new(tint), Brightness = 2 })
		end
	end
	pop(CHEST, rig.burst, set.ring)
	if wave then
		pop(WAVE_AT, rig.again, set.ring * 0.75)
	end

	-- 찬 김: 덩이마다 바깥으로 밀려 나가다 멈춤 (Drag 로 견본의 1 - e^(-3.4q) 와 같은 길)
	local function puff(at: number, from: Vector3, to: Vector3, life: number, s0: number, s1: number, rot: number, spin: number, thick: number, k: number, near: number) -- near = 카메라 쪽으로 당겨 그림 (바닥에 묻혀 네모나게 잘리지 않게)
		local go = to - from
		local a = attach(base, from)
		a.CFrame = CFrame.lookAt(from, to)
		local sizes, fades = {}, {}
		for i = 0, 6 do
			local q = i / 6
			sizes[i + 1] = { q, s0 + (s1 - s0) * (1 - exp(-3.4 * q)) }
			fades[i + 1] = { q, 1 - thick * min(1, q / 0.06) * (1 - q) ^ 0.8 }
		end
		table.insert(fades, 2, { 0.06, 1 - thick * 0.95 })
		local e = emitter(a, {
			Texture = IMG.mist[k % 4 + 1], FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			LightInfluence = 0.7, LightEmission = 0, Color = ColorSequence.new(MIST_COLOR), Size = seq(sizes), Transparency = seq(fades),
			Lifetime = NumberRange.new(life), Speed = NumberRange.new(go.Magnitude * 3.4 / life), Drag = 3.4 / life / math.log(2), SpreadAngle = Vector2.zero, EmissionDirection = Enum.NormalId.Front,
			Rotation = NumberRange.new(math.deg(rot)), RotSpeed = NumberRange.new(math.deg(spin) / life), ZOffset = near,
		})
		table.insert(rig.mist, { e = e, at = at, fired = false })
	end
	for i, m in D.mist do -- { 각도, 거리, 시작, 사는 시간, 크기, 돌림, 도는 정도 }
		local a, s = m[1] + 0.45, m[5]
		local x, z = m[2] * cos(a), -m[2] * sin(a)
		local near = if z > 0 and math.abs(x) < 2.6 then 0 else 2 -- 때린 사람 앞으로 오는 덩이는 안 당김 (등을 덮음)
		puff(m[3], V(0, 0.35 + s * 0.23, 0), V(x, 0.6 + s * 0.59, z), m[4], s * 0.55, s * 1.4, m[6], m[7], 0.57, i, near)
	end
	for i, m in D.puff do
		local w, z = look.wide, look.tall
		puff(0.01 * i, CHEST, CHEST + V(w * cos(m[1]), m[2], -0.5 * sin(m[1])), 0.42, 1.2 * z, 2.9 * z, m[1], 0.8, 0.6, i + 1, 0)
	end

	table.insert(rig.flash, flashCard(air, HIT, V(0, 3.1, 0.9), 1.1, 0.9, 0.8))
	table.insert(rig.flash, flashCard(air, 0, CHEST, set.flash, 0, 2.5)) -- 팔이 옆으로 2칸까지 나와 있어 그보다 앞에 (견본 1.7 이면 옆에서 볼 때 팔이 가운데를 덮음)
	if grand then
		table.insert(rig.flash, flashCard(air, BIG_BREAK + 0.03, V(0, 6, -0.3), 3.4, 1.2, 1.2))
	elseif wave then
		table.insert(rig.flash, flashCard(air, wave, WAVE_AT, 3.2, 0.8, 1.6))
	end

	-- 바닥 서리
	local fp = plate("Frost")
	fp.Size = V(set.floor * 2, 0.05, set.floor * 2)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.LightInfluence, gui.Brightness, gui.ZOffset = 1, 1.2, 1
	gui.SizingMode, gui.PixelsPerStud = Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
	gui.Parent = fp
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.AnchorPoint, img.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	img.Image, img.ImageColor3 = IMG.floor, MIST_COLOR
	img.ImageTransparency = 1
	img.Parent = gui
	rig.floorPart, rig.floor = fp, img

	local lamp = Instance.new("PointLight")
	lamp.Color = Color3.fromRGB(71, 158, 255)
	lamp.Range = look.lamp
	lamp.Shadows = false
	lamp.Enabled = false
	lamp.Parent = attach(air, V(0, 5.2, 0.4))
	rig.light = lamp
	return rig
end

-- 벌을 쉬게 함: 다 끄고 다음 폭발을 기다림
local function rest(rig: Rig)
	for _, list in { rig.flies, rig.gather } do
		for _, f in list do
			f.on, f.crumb, f.trailOn = false, false, false
			for _, w in f.wings do
				w.beam.Enabled = false
			end
			f.trail.Rate, f.crumbs[1].Rate, f.crumbs[2].Rate = 0, 0, 0
		end
	end
	for _, list in { rig.ices, rig.rays } do
		for _, i in list do
			i.on = false
			i.beam.Enabled = false
		end
	end
	rig.bigOn = false
	if rig.big then
		for _, w in { rig.big.fore[1], rig.big.fore[2], rig.big.hind[1], rig.big.hind[2], rig.big.body } do
			w.beam.Enabled = false
		end
	end
	for _, f in rig.flash do
		f.beam.Enabled = false
	end
	for _, m in rig.mist do
		m.fired = false
	end
	for _, w in rig.wingDust do
		w.fired = false
		w.e.Rate = 0
	end
	rig.floor.ImageTransparency = 1
	rig.light.Enabled = false
end
local function take(kind: string): Rig
	local rig = table.remove(idle[kind])
	if not rig then
		rig = build(kind)
	end
	local r = rig :: Rig
	r.folder.Parent = workspace
	if not r.offsets then -- 그림 띠의 칸 자리는 workspace 에 들어간 뒤 한 번 (조각은 그 뒤로 안 바뀜)
		r.offsets = true
		for i, ice in r.ices do
			ice.beam:SetTextureOffset((i % 4) / 4)
		end
	end
	return r
end
local function give(rig: Rig)
	rest(rig)
	rig.freed = os.clock()
	local list = idle[rig.kind]
	table.insert(list, rig)
	if #list > MAX_IDLE then
		table.remove(list, 1).folder:Destroy()
	end
	task.delay(KEEP, function()
		local i = table.find(list, rig)
		if i and os.clock() - rig.freed >= KEEP - 0.5 then
			table.remove(list, i)
			rig.folder:Destroy()
		end
	end)
end

---------------------------------------------------------------- 그림 붙들기
-- 마을에서 확인한 것 (2026-12-24):
--   1. 접속 때 한꺼번에 받으면 일부가 '실패'로 끝나고, 다시 달라고 하기 전에는 계속 실패로 남음 (다시 달라고 하면 3초 안에 받음)
--   2. 받은 그림도 그 그림을 단 물건이 하나도 없으면 기억에서 빠져, 다음에 쓸 때 또 몇 초 걸림 (큰 나비 날개가 흰 판으로 보이던 까닭)
--   → 그림마다 안 보이는 물건에 하나씩 달아 계속 두고, 다 받을 때까지 다시 달라고 함

local function ready(texture: string): boolean -- 기억해 두지 않고 그때그때 봄 (받았던 것도 빠질 수 있음)
	return ContentProvider:GetAssetFetchStatus(texture) == Enum.AssetFetchStatus.Success
end
local holding = false
local function hold()
	if holding then
		return
	end
	holding = true
	local part = Instance.new("Part")
	part.Name = "FrostBurstImages"
	part.Size, part.Transparency = V(0.2, 0.2, 0.2), 1
	Kit.decor(part)
	part.CFrame = CFrame.new(0, 600, 0)
	local held: { [string]: Instance } = {}
	for _, list in { { IMG.wingA, IMG.body, IMG.shard, IMG.flash }, IMG.fore, IMG.hind } do
		for _, texture in list do
			held[texture] = wingBeam(part, texture, 1) -- 꺼 둔 채로
		end
	end
	for _, list in { { IMG.glit }, IMG.mist } do
		for _, texture in list do
			held[texture] = emitter(part, { Texture = texture })
		end
	end
	local gui = Instance.new("SurfaceGui")
	gui.Parent = part
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency, img.ImageTransparency = 1, 1
	img.Image = IMG.floor
	img.Parent = gui
	held[IMG.floor] = img
	part.Parent = workspace
	realTask.spawn(function()
		local gap = 1
		while part.Parent do
			local missing = {}
			for texture, thing in held do
				if not ready(texture) then
					table.insert(missing, thing)
				end
			end
			if #missing > 0 then
				pcall(function()
					ContentProvider:PreloadAsync(missing)
				end)
				realTask.wait(gap)
				gap = min(gap * 1.5, 15)
			else
				gap = 1
				realTask.wait(10)
			end
		end
		holding = false
	end)
end

-- 미리 불러 두면 첫 폭발에서 끊기지 않고 빠지는 겹도 없음. 그림을 받는 데 몇 초 걸리므로 스킬을 켤 때보다 일찍, 레이피어를 드는 순간이 좋음
function FrostBurst.prepare(grade: string?, character: Instance?)
	hold()
	if swarm then
		swarm.warm(character, grade)
	end
	local kind = LOOK[grade or "Uncommon"] or "small"
	if #idle[kind] == 0 then
		give(take(kind))
	end
end

---------------------------------------------------------------- 매 프레임

local function showFly(f: Fly, on: boolean)
	if f.on ~= on then
		f.on = on
		f.wings[1].beam.Enabled, f.wings[2].beam.Enabled = on, on
	end
end
local function setStage(f: Fly, k: number)
	if f.wings[1].stage ~= k then
		for _, w in f.wings do
			w.stage = k
			w.beam:SetTextureOffset(k / 8)
		end
	end
end
local function setRate(e: ParticleEmitter, r: number)
	if e.Rate ~= r then
		e.Rate = r
	end
end

local function stepSwarm(rig: Rig, t: number, dust: number)
	for _, f in rig.flies do
		local d = f.f
		local age = t - d[1]
		local a = age / d[2]
		if a <= 0 or a >= 1 then
			showFly(f, false)
			setRate(f.trail, 0)
			setRate(f.crumbs[1], 0)
			setRate(f.crumbs[2], 0)
			continue
		end
		local p0, p, p2 = pathAt(d, t - 0.02), pathAt(d, t), pathAt(d, t + 0.02)
		local acc = (p2 - p * 2 + p0) / 0.0004
		local X, Y, Z = heading((p2 - p0) / 0.04, 1.1, V(clamp(acc.X * 0.012, -0.7, 0.7), 0, clamp(acc.Z * 0.012, -0.7, 0.7)))
		local s = d[3] * (back(age / 0.1, 1.4) * 0.85 + 0.15)
		local c = clamp((a - 0.5) / 0.48, 0, 1) -- 흩어진 정도
		local shape = wingCurve(flap, d[7] + d[6] * age, 0.95, -2)
		local glow = WING_GLOW * (1 + 1.1 * exp(-age / 0.1))
		setWing(f.wings[1], p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, glow)
		setWing(f.wings[2], p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, glow)
		setStage(f, if c < 0.04 then 0 else clamp(floor((c - 0.1) / 0.1333 + 1.5), 1, 7))
		showFly(f, true)
		f.trailAt.Position = p
		setRate(f.trail, if a < 0.8 then 55 * dust else 0)
		if c > 0 then -- 흩어지는 가장자리를 따라 가루가 돋음
			local k = 1 - 0.85 * c
			local side, up = shape[3] * k * s, shape[4] * k * s
			local y = Y * (sin(age * 43) * 1.5 * s * k)
			f.tips[1].Position = p + X * side + Z * up + y
			f.tips[2].Position = p - X * side + Z * up - y
			local r = if c < 0.95 then 80 * dust else 0
			setRate(f.crumbs[1], r)
			setRate(f.crumbs[2], r)
		end
	end
end

local function stepGather(rig: Rig, t: number, blade: () -> (Vector3, Vector3, number), dust: number)
	local n = #rig.gather
	if t >= 0 then
		for _, f in rig.gather do
			showFly(f, false)
			setRate(f.trail, 0)
		end
		return
	end
	local hand, dir, long = blade()
	local x = dir:Cross(UP)
	x = if x.Magnitude < 0.05 then Vector3.xAxis else x.Unit
	local y = x:Cross(dir)
	local function onBlade(i: number, at: number): Vector3
		if i == n then
			return hand + dir * long -- 마지막 한 마리는 찌른 끝에서 나옴
		end
		local g = rig.gather[i].f
		local k = i - 1
		local a = g[2] + 2.6 * at * (1 + 0.15 * k)
		local q = 0.74 + 0.12 * sin(3.1 * at + k)
		return hand + dir * (long * 1.08 * g[1] + 0.22 * sin(2.2 * at + 2 * k)) + (x * cos(a) + y * sin(a)) * q
	end
	local function at(i: number, when: number): Vector3
		if when <= HIT then
			return onBlade(i, when)
		end
		local k = min(1, (when - HIT) / -HIT)
		local e = k ^ 1.7
		local a = rig.gather[i].f[2] + 5 * k
		local w = 1.15 * sin(pi * k) * (if i < n then 0.8 else 1.5)
		return onBlade(i, HIT) * (1 - e) + CHEST * e + V(cos(a), sin(a), 0.25) * w
	end
	for i, f in rig.gather do
		if i == n and t < HIT then
			showFly(f, false)
			continue
		end
		local p0, p, p2 = at(i, t - 0.012), at(i, t), at(i, t + 0.012)
		local X, Y, Z = heading((p2 - p0) / 0.024, 1.3, Vector3.zero)
		local k = max(0, (t - HIT) / -HIT)
		local s = f.f[3] * (1 - 0.35 * k)
		local shape = wingCurve(flap, (i - 1) * 0.37 + t * (if t < HIT then 3.4 else 7), 0.95, -2)
		setWing(f.wings[1], p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, WING_GLOW * (1 + 1.6 * k))
		setWing(f.wings[2], p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, WING_GLOW * (1 + 1.6 * k))
		setStage(f, 0)
		showFly(f, true)
		f.trailAt.Position = p
		setRate(f.trail, (if k > 0 then 110 else 28) * dust)
	end
end

local BIG_Z = V(0.46, 0.3, 0.84).Unit
local BIG_Y = (V(-0.03, 0.95, -0.3) - BIG_Z * V(-0.03, 0.95, -0.3):Dot(BIG_Z)).Unit
local BIG_X = BIG_Y:Cross(BIG_Z)
local function bigAt(t: number): (Vector3, number)
	local k = max(t - BIG_AT, 0)
	local e = 1 - exp(-k / 0.055)
	return V(0, 3 + 3 * e + 0.5 * clamp(k - 0.4, 0, 1), -(0.2 + 0.3 * e)), BIG_S * (0.22 + 0.78 * back(k / 0.19, 1.5))
end
local function stepBig(rig: Rig, t: number, dust: number)
	local big = rig.big
	if not big then
		return
	end
	local on = t >= BIG_AT and t < BIG_BREAK + BIG_D * 1.02
	local all = { big.hind[1], big.hind[2], big.fore[1], big.fore[2] }
	local p, s = bigAt(t)
	if on then
		local c = clamp((t - BIG_BREAK) / BIG_D, 0, 1)
		local k = if c < 0.03 then 0 else clamp(floor((c - 0.06) / 0.086 + 1.5), 1, 11)
		local glow = BIG_GLOW * (1 + 1.3 * exp(-(t - BIG_AT) / 0.07) + 0.5 * exp(-abs(t - BIG_BREAK) / 0.05))
		for i, w in all do
			local hind = i <= 2
			local shape = wingCurve(bigFlap, t - BIG_AT - (if hind then 0.06 else 0), if hind then 0.82 else 1, if hind then -6 else 0)
			setWing(w, p, BIG_X, BIG_Y, BIG_Z, s, if hind then -0.68 else 1.36, 3.1, shape, 0.82, 1.32, glow)
			local sheet = (if hind then IMG.hind else IMG.fore)[k // 4 + 1]
			if w.stage ~= k then
				w.stage = k
				if w.beam.Texture ~= sheet then
					w.beam.Texture = sheet
				end
				w.beam:SetTextureOffset((k % 4) / 4)
			end
			w.beam.Enabled = ready(sheet)
		end
		local b = big.body
		b.a0.Position, b.a1.Position = p - BIG_Y * s + BIG_Z * (0.03 * s), p + BIG_Y * (1.4 * s) + BIG_Z * (0.03 * s)
		b.beam.Width0, b.beam.Width1 = 1.2 * s, 1.2 * s
		b.beam.Brightness = 1.6 * glow
		b.beam.Transparency = NumberSequence.new(clamp((c - 0.78) / 0.2, 0, 1))
		b.beam.Enabled = ready(IMG.body)
	elseif rig.bigOn then -- 몸통 그림이 없어도 날개는 꼭 끔
		for _, w in all do
			w.beam.Enabled = false
		end
		big.body.beam.Enabled = false
	end
	rig.bigOn = on
	-- 날개에서 돋는 가루: 끝에서부터 차례로 (d = 앞날개?, 좌우, 가로, 세로, 뿌리에서 먼 정도)
	for _, w in rig.wingDust do
		local d = w.d
		local born = BIG_BREAK + (1 - d[5] / 1.22) * BIG_D
		if t < BIG_AT + 0.08 or w.fired then
			continue
		end
		local lag, amp, off = 0, 1, 0
		if d[1] < 0.5 then
			lag, amp, off = 0.06, 0.82, -6
		end
		local side, up = profile(bigFlap, t - BIG_AT - lag, amp, off, -0.2 + 3.2 * d[3])
		local fwd = ((if d[1] > 0.5 then 3 else 0.9) - 3.2 * d[4]) * 0.97
		local out = BIG_X * (d[2] * side) + BIG_Y * fwd + BIG_Z * up
		local away = out.Unit
		w.at.CFrame = CF(p + out * s, away:Cross(BIG_Z).Unit, away)
		if t >= born then
			w.fired = true
			w.e.Rate = 0
			w.e:Emit(floor(42 * dust + 0.5))
		else
			setRate(w.e, 14 * dust)
		end
	end
end

local function unit(v: Vector3): Vector3
	return if v.Magnitude > 1e-4 then v.Unit else UP
end
local function stepIce(rig: Rig, t: number, share: number)
	local show = ready(IMG.shard)
	for n, ice in rig.ices do
		local d, arc = ice.d, ice.arc
		local t0, life = if arc then d[2] else d[1], if arc then d[3] else d[2]
		local a = t - t0
		local q = a / life
		if a <= 0 or q >= 1 or not show or (share < 1 and n % 2 == 0) then
			if ice.on then
				ice.on = false
				ice.beam.Enabled = false
			end
			continue
		end
		local long, wide = if arc then d[4] else d[3], if arc then d[5] else d[4]
		long *= min(1, a / 0.035 + 0.35) * clamp((1 - q) * 2.2, 0, 1) ^ 0.7
		wide *= 2 * clamp((1 - q) * 1.6, 0, 1)
		local p, axis
		if arc then -- 깨진 고리: { 고리, 때, 사는 시간, 길이, 폭, 각도, 거리, 비틀림, 들림, 구름, 도는 빠르기 }, 고리 = { 가운데, x, y, 축 }
			local A = d[6] + 0.55 * (1 - exp(-a / 0.16))
			local nr = V(arc[10], arc[11], arc[12])
			local o = V(arc[4], arc[5], arc[6]) * cos(A) + V(arc[7], arc[8], arc[9]) * sin(A)
			local sk = d[8] * (1 + 1.6 * q)
			p = V(arc[1], arc[2], arc[3]) + o * (d[7] * (0.18 + 0.82 * (1 - exp(-a / 0.062))) + 0.8 * q) + nr * (d[9] * (1 + 3 * q))
			axis = nr:Cross(o) * cos(sk) + o * sin(sk) + nr * (0.25 * d[8])
		else -- 튀는 조각: { 때, 사는 시간, 길이, 폭, 가운데 3, 방향 3, 빠르기, 옆 3, 도는 빠르기 }
			local dir = V(d[8], d[9], d[10])
			p = V(d[5], d[6], d[7]) + dir * (0.5 + d[11] * (1 - exp(-6.5 * a)) / 6.5) - V(0, 5 * a * a, 0)
			axis = dir + V(d[12], d[13], d[14]) * (0.9 * d[15] * a * q)
		end
		axis = unit(axis)
		p = V(p.X, max(p.Y, 0.12), p.Z)
		ice.a0.Position, ice.a1.Position = p - axis * (long * 0.38), p + axis * (long * 0.62)
		if abs(wide - ice.wide) > 0.004 then
			ice.wide = wide
			ice.beam.Width0, ice.beam.Width1 = wide, wide
		end
		if not ice.on then
			ice.on = true
			ice.beam.Enabled = true
		end
	end
	local q = t / 0.16
	for _, r in rig.rays do
		local on = q > 0 and q < 1
		if on then
			local d = r.d
			local dir = V(d[1], d[2], d[3])
			local e = 1 - (1 - q) ^ 2
			local mid, long = d[5] + e * d[4] * 1.5, d[4] * (0.4 + 0.9 * q) * (1 - q) ^ 0.4
			r.a0.Position, r.a1.Position = CHEST + dir * (mid - long * 0.38), CHEST + dir * (mid + long * 0.62)
			r.beam.Width0, r.beam.Width1 = 0.075, 0
			r.beam.Transparency = NumberSequence.new(q * q)
		end
		if r.on ~= on then
			r.on = on
			r.beam.Enabled = on
		end
	end
end

local function drawFlash(f: Flash, k: number, mid: Vector3) -- 번쩍임: 아주 짧게 세 단계 (k = 0~1). mid = 세상 자리
	local camera = workspace.CurrentCamera
	local on = k >= 0 and k < 1 and camera ~= nil and ready(IMG.flash)
	if on then
		local s = f.size * 2 * (0.62 + 0.6 * sqrt(k))
		local view = camera.CFrame
		local a = f.rot + 0.1 * k -- 화면에서 시계 방향으로 돌린 정도
		local up, right = view.UpVector * cos(a) + view.RightVector * sin(a), view.RightVector * cos(a) - view.UpVector * sin(a)
		mid += (view.Position - mid).Unit * f.near -- 몸에 묻히지 않게 카메라 쪽으로
		f.a0.WorldCFrame, f.a1.WorldCFrame = CF(mid + up * (s / 2), -up, -right), CF(mid - up * (s / 2), -up, -right) -- 그림 위 → 아래
		f.beam.Width0, f.beam.Width1 = s, s
		f.beam.Transparency = NumberSequence.new(if k < 0.34 then 0 elseif k < 0.67 then 0.15 else 0.62)
	end
	if f.beam.Enabled ~= on then
		f.beam.Enabled = on
	end
end

local function stepRest(rig: Rig, t: number)
	for _, f in rig.flash do
		drawFlash(f, (t - f.t0) / 0.09, rig.air.CFrame * f.pos)
	end
	for _, m in rig.mist do
		if not m.fired and t >= m.at then
			m.fired = true
			m.e:Emit(1)
		end
	end
	local last = rig.look.frost
	if t > 0 then
		local e = min(1, 0.45 + 0.55 * (1 - exp(-t / 0.05)))
		rig.floor.Size = UDim2.fromScale(e, e)
		rig.floor.ImageTransparency = 1 - 0.85 * min(1, t / 0.05) * clamp((last - t) / 0.55, 0, 1)
	end
	local b = glowAt(rig.grand, rig.wave, t) * LIGHT_POWER
	rig.light.Enabled = b > 0.02
	rig.light.Brightness = b
end

---------------------------------------------------------------- 재생

-- 손에 든 무기에서 칼날 찾기: (손 자리, 칼끝 방향, 길이). 폭발 기준 좌표로. 무기가 없으면 견본의 찌른 자세
local function bladeOf(character: Instance?, frame: CFrame): () -> (Vector3, Vector3, number)
	local weapon = character and character:FindFirstChild("HeldWeapon")
	local hand = character and (character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm"))
	local part: BasePart? = nil
	if weapon and hand and hand:IsA("BasePart") then
		for _, d in weapon:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 and (not part or d.Size.Magnitude > part.Size.Magnitude) then
				part = d
			end
		end
	end
	return function()
		if part and part.Parent and hand then
			local size = part.Size
			local axis = if size.X >= size.Y and size.X >= size.Z then Vector3.xAxis elseif size.Y >= size.Z then Vector3.yAxis else Vector3.zAxis
			local half = max(size.X, size.Y, size.Z) / 2
			local a, b = part.CFrame * (axis * half), part.CFrame * (axis * -half)
			local h = (hand :: BasePart).Position
			local tip = if (a - h).Magnitude > (b - h).Magnitude then a else b
			local from, to = frame:PointToObjectSpace(h), frame:PointToObjectSpace(tip)
			return from, (to - from).Unit, (to - from).Magnitude
		end
		return V(0.62, 3.15, 4.55), V(-0.115, -0.02, -1).Unit, 5
	end
end

local function groundUnder(at: Vector3, ignore: { Instance }): (Vector3, Vector3)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(at + V(0, 1, 0), V(0, -14, 0), params)
	if hit then
		return hit.Position, hit.Normal
	end
	return at - V(0, 3.1, 0), UP
end

local function burst(p: any, character: Instance?)
	hold()
	local kind = LOOK[p.grade or "Uncommon"] or "small"
	local at: Vector3 = p.target or (p.origin * CFrame.new(0, 0, -7)).Position
	local ignore: { Instance } = {}
	if character then
		table.insert(ignore, character)
	end
	if p.victim then
		table.insert(ignore, p.victim)
	end
	local ground, normal = groundUnder(at, ignore)
	local look = at - p.origin.Position
	look = V(look.X, 0, look.Z)
	look = if look.Magnitude > 0.5 then look.Unit else V(p.origin.LookVector.X, 0, p.origin.LookVector.Z).Unit

	local rig = take(kind)
	local base = CFrame.lookAt(ground, ground + look)
	local lift = clamp(at.Y - ground.Y - 3.1, -0.6, 8) -- 키 큰 적은 가슴 높이만큼 올림 (김·바닥 서리는 그대로)
	local air = base * CFrame.new(0, lift, 0)
	rig.base.CFrame, rig.air.CFrame = base, air
	local side = if abs(normal.Y) > 0.3 then look:Cross(normal).Unit else Vector3.xAxis
	rig.floorPart.CFrame = CF(ground + normal * 0.06, side, normal) * CFrame.Angles(0, math.random() * 2 * pi, 0)

	local camera = workspace.CurrentCamera
	local away = if camera then (camera.CFrame.Position - at).Magnitude else 0
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local dust = if away > FAR then 0.25 elseif touch then 0.45 else 1
	local share = if away > FAR or touch then 0.5 else 1

	local lead = p.lead or (max(p.gather or 0, 0) - HIT) -- 터지기 전 시간
	local life = lead + rig.look.stop
	local ctx = Kit.begin("FrostBurst", life + 0.2, p.timeScale)
	for _, list in { rig.burst, rig.again } do
		for _, e in list do
			e.TimeScale = ctx.scale
		end
	end
	for _, list in { rig.flies, rig.gather } do
		for _, f in list do
			f.trail.TimeScale, f.crumbs[1].TimeScale, f.crumbs[2].TimeScale = ctx.scale, ctx.scale, ctx.scale
		end
	end
	for _, m in rig.mist do
		m.e.TimeScale = ctx.scale
	end
	for _, w in rig.wingDust do
		w.e.TimeScale = ctx.scale
	end

	local blade = bladeOf(character, air)
	local fired, broke, done = false, false, false
	local second = if rig.grand then BIG_BREAK else rig.wave
	local mine = character ~= nil and Players.LocalPlayer ~= nil and character == Players.LocalPlayer.Character
	local shake = if mine then 1 else clamp(1 - away / 70, 0, 1) * 0.6
	local function boom()
		if not p.timeScale then
			Kit.sound(SOUNDS[kind], if mine then nil else at)
		end
	end
	if lead <= 0 then
		boom()
	end
	local late: number? = nil
	ctx:step(life + 0.1, function(clock)
		if done then
			return
		end
		late = late or min(clock, 0.1) -- 첫 장이 나올 때까지 지난 시간은 뺌: 바로 터질 때 제일 밝은 번쩍임을 건너뛰지 않게
		clock -= late :: number
		local t = clock - lead
		if ready(IMG.wingA) then
			stepGather(rig, t, blade, dust)
			if t > 0 then
				stepSwarm(rig, t, dust)
			end
		end
		stepBig(rig, t, dust)
		stepIce(rig, t, share)
		stepRest(rig, t)
		if t >= 0 and not fired then
			fired = true
			if lead > 0 then
				boom()
			end
			for _, e in rig.burst do
				e:Emit(floor(rig.data.set.dust * 0.45 * dust))
			end
			if shake > 0.05 and not p.timeScale then
				CameraShake.shake(rig.look.shake * shake, 0.2)
			end
		end
		if second and t >= second and not broke then -- 큰 나비가 흩어질 때 / 두 번째 물결
			broke = true
			if AGAIN[kind] and not p.timeScale then
				Kit.sound(AGAIN[kind], if mine then nil else at)
			end
			for _, e in rig.again do
				e:Emit(floor(rig.data.set.dust * 0.3 * dust))
			end
			if shake > 0.05 and not p.timeScale then
				CameraShake.shake(0.26 * shake, 0.16)
			end
		end
		if clock >= life then
			done = true
			give(rig)
		end
	end)
	if swarm and p.lead then -- 게임에서 터짐: 칼의 빛이 빠져나감 (미리보기는 견본대로 stepGather)
		swarm.burst(character)
	end
	return rig
end

function FrostBurst.play(p: any, character: Instance?)
	if p.phase == "prepare" then
		FrostBurst.prepare(p.grade, character)
	elseif p.phase == "begin" then
		hold()
		if swarm then
			swarm.cast(character)
		end
	elseif p.phase == "burst" then
		burst(p, character)
	end
end

-- 칼의 빛과 켤 때 나비: 켜 두면 스스로 지켜봄 (모든 사람 화면)
if RunService:IsRunning() then
	local ok, err = pcall(function()
		local module: any = require(script.Swarm)
		module.start({
			Kit = Kit, DATA = DATA, LOOK = LOOK, IMG = IMG, WING_GLOW = WING_GLOW, ready = ready, back = back, flap = flap, heading = heading,
			wingBeam = wingBeam, wingCurve = wingCurve, setWing = setWing, setStage = setStage, setRate = setRate, showFly = showFly, newFly = newFly, flashCard = flashCard, drawFlash = drawFlash,
			emitter = emitter, attach = attach, dustSize = dustSize, DUST_FADE = DUST_FADE, ICE_WHITE = ICE_WHITE, ICE_BLUE = ICE_BLUE,
		})
		swarm = module
	end)
	if not ok then
		warn("[FrostBurst] 칼의 빛을 켜지 못함: " .. tostring(err))
	end
end

-- 스튜디오에서만: 내 화면에서 눌러 보는 시험 (게임에는 안 들어감)
if RunService:IsStudio() and RunService:IsRunning() then
	local preview = script:FindFirstChild("Preview")
	if preview then
		task.defer(function()
			(require(preview) :: any).start(FrostBurst)
		end)
	end
end

return FrostBurst
