--!strict
-- 서리날개 레이피어 2번 스킬 '자라는 얼음 가시' (1번이 켜져 있는 동안 스킬 키를 다시 누름, Epic부터). 2026-12-24
--   빠르게 세 번 찌를 때마다 칼끝 앞 허공에 얼음 가시 다발이 돋고(커지고, 갈라지고, 위로 솟음) → 빛이 차오르며 떨다가 →
--   마지막 찌르기가 꿰뚫어 와장창 깨짐: 조각이 앞으로 쏟아지고, 찌른 길 바닥에서 서리 가시가 차례로 솟음. 데이사이드는 깨진 길에서 나비가 날아오름
--   처음부터 끝까지 이어지는 이펙트 하나. 깨지는 때 = Skills.frostwing_flurry.heavyAt (서버 Skill.SwarmState 와 같은 값)
--   가시·조각의 자리는 아래 Data 표 (저장소 scripts/rapier_fx/thorn_make.py 가 뽑음). 식(grow·fly)을 바꾸면 그쪽도 같이
--   결정은 Beam 한 장(진짜 유리를 구운 그림)이라 밤에도 색이 그대로고 자라는 길이만 바꾸면 됨. 한 벌(rig)을 만들어 돌려 씀
-- payload: { phase = "prepare", grade } = 레이피어를 듦 (그림을 미리 받음) / { phase = "flurry", origin, grade, range, reach, timeScale? } = 시작
--   { phase = "hit", origin, index(1~4), targets } = 맞은 적 / { phase = "cancel" } = 기절·죽음·무기 바꿈으로 멈춤
-- 원본: 저장소 scripts/packages/Controllers/Vfx_FrostFlurry.lua (Data = Vfx_FrostFlurry_Data.lua)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameClock = require(ReplicatedStorage.Shared.Util.GameClock) -- 게임 일시정지 동안 멈추는 시간
local realTask = task -- 그림 받기는 게임이 멈춘 동안에도 계속
local os, task = GameClock.os, GameClock.task
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Kit = require(script.Parent.Parent.VfxKit)
local CameraShake = require(ReplicatedStorage.Shared.Util.CameraShake)
local Skills = require(ReplicatedStorage.Shared.Data.Skills) :: any
local Combat = script.Parent.Parent.Parent.CombatController
local AttackSlow = require(Combat.AttackSlow)
local AttackAssist = require(Combat.AttackAssist)
local DATA = require(script.Data) :: any
local SKILL = Skills.frostwing_flurry
local seq = Kit.seq

local function id(n: number): string
	return "rbxassetid://" .. string.format("%d", n)
end
-- 번호: 저장소 exports/texture_ids.json RapierFx (가시 = fx_thorn, 나머지는 1번 스킬 FrostBurst 와 같은 그림), RapierAnims.Flurry
local IMG = {
	thorn = { id(80034987749328), id(97775763090060) }, -- 결정 네 가지 (한 장에 둘)
	shard = id(124213743855081),
	wing = id(87354764466682),
	flash = id(108287489283271),
	floor = id(98229818628378),
	glit = id(131489179291373),
	mist = { id(95169735442962), id(118119420459654), id(97465443832398), id(93100877546879) },
}
local ANIM = id(87295111640293) -- scripts/rapier/flurry.py

-- 조정용
local QUICK, HEAVY = SKILL.quickAt, SKILL.heavyAt
local GHOST = 0.12 -- 깨질 때 남는 윤곽
local END = HEAVY + 1.8 -- 다 사라지는 때
local MOTION_FREE = 0.78 -- 이때부터 움직이면 걷기로 넘김
local SLOW, SLOW_TIME = 0.35, 0.8
local FAR = 150
local KEEP, MAX_IDLE = 60, 2
local SHAKE = { Epic = 0.42, Legendary = 0.55, Deicide = 0.72 }
local POWER = { Epic = 1, Legendary = 1.18, Deicide = 1.4 } -- 빛·번쩍임 세기
-- 소리 (2026-12-24 사용자가 고름: 1가 얼음이 돋음 + 2가 유리 와장창, 차오름은 뺌. 직접 만든 소리 scripts/rapier_fx/sound_flurry.py, 설명 docs/handoff/레이피어_소리.md)
--   찌를 때마다 얼음이 돋는 소리(갈수록 길고 높게), 마지막에 깨지는 소리. 맞으면 바로 뒤에 FrostBurst 의 터지는 소리가 이어짐
--   때를 미리 아니까 LEAD 만큼 먼저 틀어, 귀에 들리는 때가 번쩍임을 그리는 장과 맞게 함. 찌르는 소리는 파일의 GROW_AT 자리에서 얼음이 돋음(그 앞은 칼바람)
local SOUNDS = {
	thrust1 = { id = id(116369366960420), volume = 1, range = 90 },
	thrust2 = { id = id(117094829115512), volume = 1, range = 95 },
	thrust3 = { id = id(111451430107983), volume = 1, range = 100 },
	crash = { id = id(126489550012061), volume = 1, range = 170 }, -- 에픽·레전더리
	crashGrand = { id = id(73384262854033), volume = 1, range = 190 }, -- 데이사이드: 무게를 더한 것
}
local VOICE = { -- 등급마다 크기·빠르기 (빠르기가 낮을수록 굵게)
	Epic = { thrust = 0.85, thrustSpeed = 1.05, def = SOUNDS.crash, crash = 0.8, crashSpeed = 1.05 },
	Legendary = { thrust = 0.9, thrustSpeed = 1, def = SOUNDS.crash, crash = 0.85, crashSpeed = 0.97 },
	Deicide = { thrust = 0.95, thrustSpeed = 0.96, def = SOUNDS.crashGrand, crash = 0.8, crashSpeed = 1 },
}
local LEAD, GROW_AT = 0.02, 0.03 -- LEAD = 틀고 나서 들리기까지 (2026-12-25 마을 플레이에서 잼)
Kit.preloadSounds(SOUNDS)
-- 마을은 따뜻한 색 보정(255,238,210)이 걸려 있어 그만큼 파랗게 당김
local ICE_TINT, WING_TINT = ColorSequence.new(Color3.fromRGB(200, 222, 255)), ColorSequence.new(Color3.fromRGB(216, 212, 255))
local ICE_WHITE, ICE_BLUE = Color3.fromRGB(186, 224, 255), Color3.fromRGB(66, 156, 255)
local MIST_COLOR = Color3.fromRGB(196, 218, 255)
local V, CF = Vector3.new, CFrame.fromMatrix
local exp, sin, cos, abs, max, min, clamp, floor, sqrt, pi = math.exp, math.sin, math.cos, math.abs, math.max, math.min, math.clamp, math.floor, math.sqrt, math.pi
local UP = Vector3.yAxis
local HEART = V(0.5, 0.35, -6.4) -- 가시가 돋는 자리 (몸 기준)
local CROWN = V(0.55, 1.7, -6.6) -- 깨질 때 번쩍이는 가운데 (등 뒤에서 머리에 안 가리게 조금 위)
local TIP = { V(0.35, 0.75, -8.6), V(0.3, 0.1, -8.8), V(0.4, 1.5, -8.6) } -- 빠른 찌르기의 칼끝

local FrostFlurry = {}

local function back(x: number): number -- 살짝 넘쳤다 돌아오는 자람
	x = clamp(x, 0, 1) - 1
	return 1 + 2.5 * x * x * x + 1.5 * x * x
end
local function ease(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

---------------------------------------------------------------- 한 벌 만들기

type Piece = { beam: Beam, a0: Attachment, a1: Attachment, on: boolean, wide: number, glow: number, d: { number }, still: boolean, at: Vector3 }
type Fly = { d: { number }, beams: { Beam }, stage: number, on: boolean, trail: ParticleEmitter, at: Attachment }
type Flash = { p: Piece, rot: number }
type Rig = {
	grade: string, data: any, folder: Folder, air: BasePart, still: BasePart, offsets: boolean, freed: number,
	thorns: { Piece }, shards: { Piece }, lanes: { Piece }, rays: { Piece }, flies: { Fly }, lines: { Piece }, flashes: { Piece }, spikes: { Piece },
	pops: { ParticleEmitter }, sparkle: ParticleEmitter, glint: ParticleEmitter, cloud: BasePart, spray: { ParticleEmitter }, mists: { ParticleEmitter }, puff: ParticleEmitter, frost: Beam, frostA: Attachment, frostB: Attachment, light: PointLight, lightAt: Attachment,
}

local function attach(part: BasePart, p: Vector3?): Attachment
	local a = Instance.new("Attachment")
	if p then
		a.Position = p
	end
	a.Parent = part
	return a
end
local function newBeam(part: BasePart, texture: string, stages: number): Beam
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = attach(part), attach(part)
	b.Texture = texture
	b.TextureMode = Enum.TextureMode.Stretch
	b.TextureLength = 1 / stages
	b.TextureSpeed = 0
	b.LightInfluence, b.LightEmission = 0, 0.12
	b.Color = ICE_TINT
	b.Transparency = NumberSequence.new(0)
	b.Segments = 1
	b.FaceCamera = true
	b.Enabled = false
	b.Parent = part
	return b
end
local function newPiece(part: BasePart, texture: string, stages: number, d: { number }): Piece
	local b = newBeam(part, texture, stages)
	return { beam = b, a0 = b.Attachment0 :: Attachment, a1 = b.Attachment1 :: Attachment, on = false, wide = -1, glow = -1, d = d, still = false, at = Vector3.zero }
end
local function newRay(part: BasePart, d: { number }, tint: Color3, bright: number): Piece -- 그림 없는 빛줄
	local p = newPiece(part, "", 1, d)
	p.beam.LightEmission, p.beam.Brightness = 1, bright
	p.beam.Color = ColorSequence.new(tint)
	return p
end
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
local DUST_FADE = seq({ { 0, 0.05 }, { 0.45, 0.15 }, { 1, 1 } })
local function dustSize(a: number): NumberSequence
	return seq({ { 0, a, a * 0.45 }, { 1, a * 0.35, a * 0.2 } })
end
local function mist(parent: Instance, k: number, size: number, life: number, thick: number, props: { [string]: any }): ParticleEmitter
	local e = emitter(parent, {
		Texture = IMG.mist[k % 4 + 1], FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		LightInfluence = 0.3, LightEmission = 0.22, Color = ColorSequence.new(MIST_COLOR),
		Size = seq({ { 0, size * 0.45 }, { 0.25, size * 0.85 }, { 1, size * 1.25 } }),
		Transparency = seq({ { 0, 1 }, { 0.07, 1 - thick }, { 0.5, 1 - thick * 0.6 }, { 1, 1 } }),
		Lifetime = NumberRange.new(life * 0.8, life * 1.15), Speed = NumberRange.new(0.3, 1.2), Drag = 2, SpreadAngle = Vector2.new(180, 180),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-22, 22),
	})
	for key, v in props do
		(e :: any)[key] = v
	end
	return e
end

local function build(grade: string): Rig
	local D = DATA[grade]
	local power = POWER[grade]
	local folder = Instance.new("Folder")
	folder.Name = "FrostFlurryRig"
	local function plate(name: string): BasePart
		local p = Instance.new("Part")
		p.Name = name
		p.Size = V(0.2, 0.2, 0.2)
		p.Transparency = 1
		Kit.decor(p)
		p.Parent = folder
		return p
	end
	local air, still = plate("Air"), plate("Ground") -- Air = 몸을 따라가다 깨질 때 멈춤 / Ground = 세상 자리 그대로
	local heart = attach(air, HEART)
	local rig: any = { grade = grade, data = D, folder = folder, air = air, still = still, offsets = false, freed = 0, thorns = {}, shards = {}, lanes = {}, rays = {}, flies = {}, lines = {}, flashes = {}, spikes = {}, pops = {}, spray = {}, mists = {} }
	for i, d in D.thorn do
		rig.thorns[i] = newPiece(air, IMG.thorn[d[10] // 2 + 1], 2, d)
	end
	for i, d in D.shard do -- 굵은 조각은 가시를 부러뜨린 것, 나머지는 얼음 조각
		rig.shards[i] = newPiece(air, if d[8] >= 0.5 then IMG.thorn[i % 2 + 1] else IMG.shard, if d[8] >= 0.5 then 2 else 4, d)
	end
	for i, d in D.lane do
		rig.lanes[i] = newPiece(still, IMG.thorn[d[9] // 2 + 1], 2, d)
	end
	for i, d in D.ray do
		rig.rays[i] = newRay(air, d, Color3.fromRGB(150, 206, 255), 2.2 * power)
	end
	for i = 1, 3 do -- 빠른 찌르기의 가는 줄
		rig.lines[i] = newRay(air, {}, Color3.fromRGB(176, 220, 255), 2)
	end
	rig.spikes[1] = newRay(air, {}, Color3.fromRGB(70, 150, 255), 2.4 * power) -- 마지막 찌르기: 넓은 푸른 빛
	rig.spikes[2] = newRay(air, {}, Color3.fromRGB(214, 238, 255), 4 * power) -- 흰 심
	for i = 1, 6 do -- 번쩍임: 1~3 빠른 찌르기, 4 가운데, 5·6 겹
		local f = newPiece(air, IMG.flash, 1, {})
		f.beam.FaceCamera, f.beam.LightEmission, f.beam.Brightness = false, 1, 3
		f.beam.Color = ColorSequence.new(if i == 5 then Color3.fromRGB(96, 170, 255) else Color3.fromRGB(206, 236, 255))
		rig.flashes[i] = f
	end
	for i = 1, 3 do -- 돋을 때마다 튀는 가루
		rig.pops[i] = emitter(attach(air, TIP[i]:Lerp(HEART, 0.4)), { Lifetime = NumberRange.new(0.25, 0.7), Speed = NumberRange.new(4, 19), Drag = 5, Acceleration = V(0, -3, 0), Size = dustSize(0.085), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 2.4 })
	end
	-- 가시 둘레에 떠도는 반짝임
	local cloud = Instance.new("Part")
	cloud.Name, cloud.Size, cloud.Transparency = "Cloud", V(6, 6.5, 2.5), 1
	Kit.decor(cloud)
	cloud.Parent = folder
	rig.cloud = cloud
	rig.sparkle = emitter(cloud, { Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Lifetime = NumberRange.new(0.35, 0.9), Speed = NumberRange.new(0.2, 1.4), Drag = 1, Acceleration = V(0, 1.2, 0), Size = seq({ { 0, 0 }, { 0.2, 0.12, 0.07 }, { 1, 0 } }), Transparency = seq({ { 0, 0.1 }, { 0.6, 0.1 }, { 1, 1 } }), Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 2.6, RotSpeed = NumberRange.new(-120, 120) })
	rig.glint = emitter(cloud, { Texture = IMG.flash, Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Lifetime = NumberRange.new(0.12, 0.3), Speed = NumberRange.new(0), Rotation = NumberRange.new(-25, 25), Size = seq({ { 0, 0 }, { 0.4, 0.95 * power, 0.45 }, { 1, 0 } }), Transparency = NumberSequence.new(0), Color = ColorSequence.new(Color3.fromRGB(206, 234, 255)), Brightness = 2.2, ZOffset = 1.2 }) -- 얼음 끝에서 별처럼 반짝
	-- 깨질 때 앞으로 쏟아지는 가루 두 겹 + 사방으로 튀는 한 겹
	local fwd = attach(air)
	fwd.CFrame = CFrame.lookAt(HEART + V(0, 0.8, 0), HEART + V(0, 0.8, -1))
	local far = D.reach - 5
	rig.spray[1] = emitter(fwd, { EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(24, 24), Lifetime = NumberRange.new(0.35, 1), Speed = NumberRange.new(far * 1.2, far * 6), Drag = 4.6, Acceleration = V(0, -5, 0), Size = dustSize(0.10), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 2.6 })
	rig.spray[2] = emitter(fwd, { EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(60, 60), Lifetime = NumberRange.new(0.6, 1.5), Speed = NumberRange.new(3, far * 2.4), Drag = 3.2, Acceleration = V(0, -1.5, 0), Size = dustSize(0.06), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE), Brightness = 2 })
	rig.spray[3] = emitter(heart, { Lifetime = NumberRange.new(0.2, 0.55), Speed = NumberRange.new(10, 34), Drag = 6, Size = dustSize(0.12), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 3 })
	rig.puff = mist(attach(air, HEART + V(0, 0.3, 0)), 1, 1.9, 0.6, 0.3, {})
	for i = 1, 5 do -- 찌른 길의 찬 김
		local z = -5 - far * (i - 0.6) / 4.6
		rig.mists[i] = mist(attach(air, V((i % 2 - 0.5) * (2.2 + 0.4 * i), -1.4 + (i % 3) * 0.5, z)), i, 2.6 + 0.35 * i * power, 1.35, 0.42, { ZOffset = 2.5, SpreadAngle = Vector2.new(30, 30), EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(2, 5) })
	end
	-- 바닥에 번지는 서리
	local frost = newBeam(still, IMG.floor, 1)
	frost.FaceCamera, frost.LightInfluence, frost.LightEmission = false, 0.35, 0.3
	frost.Color, frost.Brightness = ColorSequence.new(Color3.fromRGB(190, 220, 255)), 1.8
	rig.frost, rig.frostA, rig.frostB = frost, frost.Attachment0, frost.Attachment1
	for i, d in D.fly do
		local wings = { newBeam(air, IMG.wing, 8), newBeam(air, IMG.wing, 8) }
		for _, w in wings do
			w.FaceCamera, w.Segments, w.Color, w.Brightness, w.LightEmission = false, 2, WING_TINT, 1.35, 0.2
		end
		local at = attach(air)
		rig.flies[i] = { d = d, beams = wings, stage = -1, on = false, at = at, trail = emitter(at, { Lifetime = NumberRange.new(0.3, 0.8), Speed = NumberRange.new(0.1, 0.9), Drag = 3, Size = dustSize(0.055), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 2 }) }
	end
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Shadows, light.Brightness, light.Enabled = Color3.fromRGB(120, 186, 255), 22 + 6 * power, false, 0, false
	light.Parent = heart
	rig.light = light
	return rig
end

local idle: { [string]: { Rig } } = { Epic = {}, Legendary = {}, Deicide = {} }

local function off(p: Piece)
	if p.on then
		p.on = false
		p.beam.Enabled = false
	end
	p.still = false
end
local function give(rig: Rig)
	for _, p in rig.thorns do -- 깨질 때 바꾼 것을 되돌림
		p.beam.LightEmission, p.beam.Transparency, p.wide = 0.12, NumberSequence.new(0), -1
	end
	for _, list in { rig.thorns, rig.shards, rig.lanes, rig.rays, rig.lines, rig.flashes, rig.spikes } do
		for _, p in list do
			off(p)
		end
	end
	for _, f in rig.flies do
		f.on, f.trail.Rate = false, 0
		f.beams[1].Enabled, f.beams[2].Enabled = false, false
	end
	rig.glint.Rate = 0
	rig.sparkle.Rate, rig.light.Enabled, rig.frost.Enabled = 0, false, false
	local list = idle[rig.grade]
	if #list >= MAX_IDLE then
		rig.folder:Destroy()
		return
	end
	rig.freed = os.clock()
	rig.folder.Parent = nil
	table.insert(list, rig)
	task.delay(KEEP + 1, function() -- 오래 안 쓰면 하나만 남기고 치움
		if #list > 1 and list[1] == rig and os.clock() - rig.freed >= KEEP then
			table.remove(list, 1)
			rig.folder:Destroy()
		end
	end)
end
local function take(grade: string): Rig
	local rig = table.remove(idle[grade]) or build(grade)
	rig.folder.Parent = workspace
	if not rig.offsets then -- 그림 띠의 칸 자리는 workspace 에 들어간 뒤 한 번
		rig.offsets = true
		for _, p in rig.thorns do
			p.beam:SetTextureOffset((p.d[10] % 2) / 2)
		end
		for _, p in rig.lanes do
			p.beam:SetTextureOffset((p.d[9] % 2) / 2)
		end
		for i, p in rig.shards do
			p.beam:SetTextureOffset(if p.d[8] >= 0.5 then (i % 4 // 2) / 2 else (i % 4) / 4)
		end
	end
	return rig
end

---------------------------------------------------------------- 그림 붙들기 (까닭은 FrostBurst 의 hold 설명: 실패로 남거나, 안 쓰면 기억에서 빠짐)

local function ready(texture: string): boolean
	return ContentProvider:GetAssetFetchStatus(texture) == Enum.AssetFetchStatus.Success
end
local holding = false
local function hold()
	if holding then
		return
	end
	holding = true
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency = "FrostFlurryImages", V(0.2, 0.2, 0.2), 1
	Kit.decor(part)
	part.CFrame = CFrame.new(0, 600, 0)
	local held: { [string]: Instance } = {}
	for _, texture in { IMG.thorn[1], IMG.thorn[2], IMG.shard, IMG.wing, IMG.flash, IMG.floor } do
		held[texture] = newBeam(part, texture, 1)
	end
	for _, texture in { IMG.glit, IMG.mist[1], IMG.mist[2], IMG.mist[3], IMG.mist[4] } do
		held[texture] = emitter(part, { Texture = texture })
	end
	part.Parent = workspace
	realTask.spawn(function()
		pcall(function()
			local a = Instance.new("Animation")
			a.AnimationId = ANIM
			ContentProvider:PreloadAsync({ a })
		end)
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

function FrostFlurry.prepare(grade: string?)
	if not (grade and DATA[grade]) then
		return
	end
	hold()
	if #idle[grade] == 0 then
		give(take(grade))
	end
end

---------------------------------------------------------------- 매 프레임

local function show(p: Piece)
	if not p.on then
		p.on = true
		p.beam.Enabled = true
	end
end
local function widen(p: Piece, wide: number, tail: number?)
	if abs(wide - p.wide) > 0.004 then
		p.wide = wide
		p.beam.Width0, p.beam.Width1 = wide, wide * (tail or 1)
	end
end
local function brighten(p: Piece, glow: number)
	if abs(glow - p.glow) > 0.04 then
		p.glow = glow
		p.beam.Brightness = glow
	end
end

type Run = { rig: Rig, character: Instance?, frame: CFrame, clock: () -> number, broken: boolean, fired: { [any]: boolean }, cancelAt: number?, mine: boolean, share: number, stop: ((boolean) -> ())?, voice: { Sound }, cue: number, silent: boolean }
local runs: { [Instance]: Run } = {}

-- 번쩍임 한 장: 화면을 똑바로 보게 (k = 0~1)
local function drawFlash(rig: Rig, f: Piece, k: number, at: Vector3, size: number, rot: number, near: number)
	local camera = workspace.CurrentCamera
	if k < 0 or k >= 1 or not camera or not ready(IMG.flash) then
		off(f)
		return
	end
	local mid = rig.air.CFrame * at
	local s = size * 2 * (0.6 + 0.62 * sqrt(k))
	local view = camera.CFrame
	local a = rot + 0.12 * k
	local up, right = view.UpVector * cos(a) + view.RightVector * sin(a), view.RightVector * cos(a) - view.UpVector * sin(a)
	mid += (view.Position - mid).Unit * near
	f.a0.WorldCFrame, f.a1.WorldCFrame = CF(mid + up * (s / 2), -up, -right), CF(mid - up * (s / 2), -up, -right)
	f.beam.Width0, f.beam.Width1 = s, s
	f.beam.Transparency = NumberSequence.new(k * k * 0.95)
	show(f)
end
-- 곧은 빛줄: 뿌리 a 에서 b 까지, q 가 갈수록 가늘어지고 옅어짐
local function drawLine(p: Piece, q: number, a: Vector3, b: Vector3, w0: number, w1: number)
	if q < 0 or q >= 1 then
		off(p)
		return
	end
	p.a0.Position, p.a1.Position = a, b
	local k = 1 - q
	p.beam.Width0, p.beam.Width1 = w0 * k, w1 * k
	p.beam.Transparency = seq({ { 0, 1 }, { 0.25, 0.1 + 0.8 * q * q }, { 1, 0.1 + 0.8 * q * q } })
	show(p)
end

local function stepThorns(run: Run, t: number, hide: number)
	local rig = run.rig
	local charge = ease((t - QUICK[3] - 0.06) / (HEAVY - QUICK[3] - 0.08)) -- 마지막 찌르기를 앞두고 빛이 차오름
	local flicker = charge * 0.35 * sin(t * 95)
	for i, p in rig.thorns do
		local d = p.d
		local a = t - d[1]
		local ghost = if run.broken then (t - HEAVY) / GHOST else 0 -- 깨지는 순간: 있던 모양이 하얗게 번쩍 남았다 사라짐
		if a <= 0 or d[1] > (run.cancelAt or math.huge) or ghost >= 1 or hide >= 1 or not ready(p.beam.Texture) then
			off(p)
			continue
		end
		if ghost > 0 then
			if p.beam.LightEmission < 1 then
				p.beam.LightEmission = 1
			end
			p.beam.Transparency = NumberSequence.new(0.45 + 0.55 * ghost) -- 여러 장이 겹쳐 하얗게 타므로 옅게
			widen(p, d[9] * (1.1 + 0.4 * ghost))
			brighten(p, 1.5)
			show(p)
			continue
		end
		local q = a / d[11]
		if q < 1.2 or hide > 0 then
			local root, dir = V(d[2], d[3], d[4]), V(d[5], d[6], d[7])
			p.a0.Position, p.a1.Position = root, root + dir * (d[8] * max(0.05, back(q)))
			widen(p, d[9] * min(1, 0.35 + 0.65 * q) * (1 - hide))
		end
		brighten(p, 1.12 + 2.1 * exp(-a / 0.09) + 1.15 * charge + flicker * ((i * 0.618) % 1))
		show(p)
	end
end

local function stepShards(run: Run, a0: number)
	local rig = run.rig
	for i, p in rig.shards do
		local d = p.d
		local a = a0 - d[17]
		local q = a / d[9]
		if a0 < 0 or q >= 1 or (run.share < 1 and i % 2 == 0) or not ready(p.beam.Texture) then
			off(p)
			continue
		end
		a, q = max(a, 0), max(q, 0)
		local e = (1 - exp(-6.2 * a)) / 6.2
		local at = V(d[1] + d[4] * e, d[2] + d[5] * e - 9 * a * a, d[3] + d[6] * e)
		local axis, n = V(d[14], d[15], d[16]), V(d[10], d[11], d[12])
		local w = d[13] * e
		axis = axis * cos(w) + n:Cross(axis) * sin(w) + n * (n:Dot(axis) * (1 - cos(w)))
		local half = axis * (d[7] * min(1, (1 - q) * 2.4) / 2)
		p.a0.Position, p.a1.Position = at - half, at + half
		widen(p, d[8] * min(1, (1 - q) * 1.8))
		brighten(p, 1.15 + 2.4 * exp(-a / 0.1) + 2.8 * max(0, cos(w * 1.3 + i)) ^ 14) -- 돌다가 빛을 받는 순간 반짝
		show(p)
	end
end

local function stepLanes(run: Run, a0: number)
	for _, p in run.rig.lanes do
		local d = p.d
		local a = a0 - d[1]
		local life = d[10]
		if a <= 0 or a >= life + 0.2 or not p.still or not ready(p.beam.Texture) then
			if a >= life + 0.2 then
				off(p)
			end
			continue
		end
		local up = back(a / 0.09)
		local sink = clamp((a - life) / 0.2, 0, 1)
		p.a1.Position = p.at + V(d[4], d[5], d[6]) * (d[7] * max(0.05, up) * (1 - 0.35 * sink))
		widen(p, d[8] * min(1, 0.4 + a / 0.1) * (1 - sink))
		brighten(p, 1.1 + 2.2 * exp(-a / 0.1))
		show(p)
	end
end

-- 나비: 깨진 자리에서 옆·위로 천천히 떠오르다 날개 끝에서부터 가루로
local function stepFlies(run: Run, a0: number)
	for _, f in run.rig.flies do
		local d = f.d
		local u = (a0 - d[1]) / d[9]
		local on = u > 0 and u < 1 and ready(IMG.wing)
		if f.on ~= on then
			f.on = on
			f.beams[1].Enabled, f.beams[2].Enabled = on, on
			f.trail.Rate = if on then 26 else 0
		end
		if not on then
			continue
		end
		local e = 1 - (1 - u) ^ 2.2
		local go = V(d[5], d[6], d[7])
		local at = V(d[2], d[3], d[4]) + go * e + V(d[12] * sin(3 * u), 0.12 * sin(2 * pi * d[10] * u), 0)
		local y = (go.Unit + V(0, 0.8, 0)).Unit -- 머리
		local lift = V(0, 1, 0.9)
		local z = (lift - y * y:Dot(lift)).Unit -- 등
		local x = y:Cross(z)
		local th = math.rad(26 + 48 * cos(2 * pi * (d[10] * u + d[11])))
		local s = d[8] * min(1, u * 9)
		local mid = at + y * (0.35 * s)
		local stage = floor(clamp((u - 0.62) / 0.38 * 8, 0, 7))
		for i, b in f.beams do
			local out = x * ((if i == 1 then 1 else -1) * cos(th)) + z * sin(th)
			local a, c = b.Attachment0 :: Attachment, b.Attachment1 :: Attachment
			a.CFrame, c.CFrame = CF(mid - out * (0.2 * s), out, -y), CF(mid + out * (3 * s), out, -y)
			b.Width0, b.Width1 = 5.3 * s, 5.3 * s
			if f.stage ~= stage then
				b:SetTextureOffset(stage / 8)
			end
		end
		f.stage = stage
		f.at.Position = at
	end
end

local function once(run: Run, key: any): boolean
	if run.fired[key] then
		return false
	end
	run.fired[key] = true
	return true
end

-- 깨지는 순간: 자리를 멈추고, 바닥에서 솟을 가시의 자리를 찾음
local function breakNow(run: Run)
	local rig, frame = run.rig, run.frame
	run.broken = true
	rig.air.CFrame = frame
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local skip: { Instance } = { rig.folder }
	for _, name in { "Enemies", "StealthDecoys" } do
		local f = workspace:FindFirstChild(name)
		if f then
			table.insert(skip, f)
		end
	end
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(skip, p.Character)
		end
	end
	params.FilterDescendantsInstances = skip
	params.RespectCanCollide = true
	local function ground(x: number, z: number): Vector3?
		for _ = 1, 4 do -- 살아 있는 것(허수아비·몬스터)의 몸은 지나침
			local hit = workspace:Raycast(frame * V(x, 0.8, z), V(0, -9, 0), params)
			local model = hit and hit.Instance:FindFirstAncestorOfClass("Model")
			if not (model and model:FindFirstChildOfClass("Humanoid")) then
				return hit and hit.Position
			end
			params:AddToFilter(model)
		end
		return nil
	end
	rig.still.CFrame = frame.Rotation
	for _, p in rig.lanes do
		local at = ground(p.d[2], p.d[3])
		p.still = at ~= nil
		if at then
			p.at = rig.still.CFrame:PointToObjectSpace(at - V(0, 0.15, 0))
			p.a0.Position = p.at
		end
	end
	local a, b = ground(0, -3.4), ground(0, -rig.data.reach - 1)
	if a and b and abs(a.Y - b.Y) < 4 and ready(IMG.floor) then -- 길에 번지는 서리
		local dir = (b - a).Unit
		local right = dir:Cross(UP).Unit
		rig.frostA.WorldCFrame, rig.frostB.WorldCFrame = CF(a + V(0, 0.07, 0), dir, right), CF(b + V(0, 0.07, 0), dir, right)
		rig.frost.Enabled = true
	end
	local s = run.share
	rig.spray[1]:Emit(floor(150 * s))
	rig.spray[2]:Emit(floor(70 * s))
	rig.spray[3]:Emit(floor(60 * s))
	for _, m in rig.mists do
		m:Emit(if s < 1 then 1 else 2)
	end
	if run.mine then
		CameraShake.shake(SHAKE[rig.grade], 0.26)
		Kit.fovKick(5, 0.05, 0.06, 0.32)
	end
end

local function step(run: Run, t: number)
	local rig = run.rig
	local hide = if run.cancelAt then clamp((t - run.cancelAt) / 0.16, 0, 1) else 0
	local a0 = t - HEAVY
	local untilAt = run.cancelAt or math.huge -- 멈춘 뒤의 찌르기는 아무것도 안 그림 (이미 나온 것만 마저 사라짐)
	if not run.broken then
		local root = run.character and run.character:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			local look = root.CFrame.LookVector
			local flat = V(look.X, 0, look.Z)
			if flat.Magnitude > 1e-3 then
				run.frame = CFrame.lookAt(root.Position, root.Position + flat)
			end
		end
		-- 찌를 때마다 통째로 움찔, 깨지기 전에는 잘게 떪
		local kick = 0
		for _, at in QUICK do
			if t >= at and at <= untilAt then
				kick += exp(-(t - at) / 0.045)
			end
		end
		local shake = ease((t - 0.4) / 0.16) * 0.05
		rig.air.CFrame = run.frame * CFrame.new(shake * sin(t * 131), shake * sin(t * 157 + 1), -0.3 * kick)
		if a0 >= 0 and not run.cancelAt then
			breakNow(run)
		end
	end
	stepThorns(run, t, hide)
	for i, at in QUICK do
		local a = if at <= untilAt then t - at else -1
		if a >= 0 and not run.cancelAt and once(run, i) then
			rig.pops[i]:Emit(floor((14 + 8 * i) * run.share))
			rig.puff:Emit(1)
			if run.mine then
				CameraShake.shake(0.1 + 0.04 * i, 0.09)
			end
		end
		drawFlash(rig, rig.flashes[i], a / 0.1, TIP[i], (1.5 + 0.35 * i) * POWER[rig.grade], i * 2.1, 0.6)
		drawLine(rig.lines[i], a / 0.11, TIP[i] * V(1, 1, 0.3), TIP[i] + V(0, 0, -1.2), 0.05, 0.2)
	end
	local power = POWER[rig.grade]
	rig.sparkle.Rate = if t > QUICK[1] and not run.broken and not run.cancelAt then 60 * run.share * min(1, t / QUICK[3]) else 0
	rig.glint.Rate = if run.cancelAt then 0 elseif run.broken then (if a0 < 0.75 then 34 * power * run.share else 0) elseif t > QUICK[2] then 26 * power * run.share else 0
	local drift = if run.broken then (rig.data.reach - 6) * 0.5 * (1 - exp(-5 * a0)) else 0 -- 조각을 따라 앞으로
	rig.cloud.CFrame = rig.air.CFrame * CFrame.new(HEART + V(0, 2.4 - drift * 0.1, -0.4 - drift))
	if run.broken then
		stepShards(run, a0)
		stepLanes(run, a0)
		stepFlies(run, a0)
		drawFlash(rig, rig.flashes[4], a0 / 0.13, CROWN, 4.4 * power, 0.5, 1.5)
		drawFlash(rig, rig.flashes[5], (a0 - 0.02) / 0.2, CROWN, 7.4 * power, 1.25, 1.2)
		drawFlash(rig, rig.flashes[6], (a0 - 0.03) / 0.12, V(0.3, 0.4, -rig.data.reach), 3 * power, 2.6, 0.6)
		local head = -rig.data.reach - 3 * (1 - exp(-a0 / 0.03))
		drawLine(rig.spikes[1], a0 / 0.2, V(0.25, 0.35, -2.2), V(0.3, 0.4, head), 1.5 * power, 0.25)
		drawLine(rig.spikes[2], a0 / 0.13, V(0.25, 0.35, -2.2), V(0.3, 0.4, head - 1), 0.42 * power, 0.08)
		for _, p in rig.rays do -- 사방으로 뻗는 바늘 빛
			local d = p.d
			local q = (a0 - d[6]) / 0.2
			local dir = V(d[1], d[2], d[3])
			local e = 1 - (1 - clamp(q, 0, 1)) ^ 2
			drawLine(p, q, CROWN + dir * (0.5 + e * d[4] * 0.8), CROWN + dir * (0.9 + e * d[4] * 1.5), d[5] * 1.7, 0)
		end
		if rig.frost.Enabled then
			local k = clamp((a0 - 0.75) / 0.8, 0, 1)
			local wide = 4.6 * power * (0.5 + 0.5 * (1 - exp(-a0 / 0.06)))
			rig.frost.Width0, rig.frost.Width1 = wide, wide
			rig.frost.Transparency = NumberSequence.new(0.12 + 0.88 * k)
			if k >= 1 then
				rig.frost.Enabled = false
			end
		end
	end
	local b = 0
	for i, at in QUICK do
		if t >= at and at <= untilAt then
			b += (0.35 + 0.15 * i) * exp(-(t - at) / 0.08) + 0.12
		end
	end
	if run.broken then
		b = (1.7 * exp(-a0 / 0.09) + 0.8 * exp(-a0 / 0.3)) * (1 - ease(a0 / 0.75)) -- 희미한 빛이 오래 남으면 바닥 틈·발밑만 하얗게 보임
	else
		b += 0.55 * ease((t - 0.4) / 0.16)
	end
	b *= power * (1 - hide)
	rig.light.Enabled = b > 0.06
	rig.light.Brightness = b
end

---------------------------------------------------------------- 소리

-- 다음에 낼 소리를 그릴 때보다 조금 먼저 틂. 한 장이 늦으면 늦은 만큼 앞을 건너뜀(얼음이 돋는 자리는 안 건너뜀)
local function stepSound(run: Run, t: number)
	if run.silent or run.cancelAt then
		return
	end
	local voice = (VOICE :: any)[run.rig.grade]
	while run.cue <= #QUICK + 1 do
		local heavy = run.cue > #QUICK
		local speed = if heavy then voice.crashSpeed else voice.thrustSpeed
		local before = if heavy then 0 else GROW_AT
		local late = t - ((if heavy then HEAVY else QUICK[run.cue]) - before / speed - LEAD)
		if late < 0 then
			return
		end
		local def = if heavy then voice.def else (SOUNDS :: any)["thrust" .. run.cue]
		run.cue += 1
		-- 내 것은 화면 전체에, 남의 것은 그 자리에서. 은신한 남의 찌르기는 소리로도 들키지 않게 (깨지는 소리는 터지는 소리처럼 남)
		if heavy or run.mine or not (run.character and run.character:GetAttribute("Stealthed")) then
			local at = if run.mine then nil elseif heavy then run.frame * HEART else run.frame.Position
			table.insert(run.voice, Kit.sound({ id = def.id, volume = def.volume * (if heavy then voice.crash else voice.thrust), speed = speed, range = def.range, startAt = min(late * speed, before) }, at))
		end
	end
end
local function hush(run: Run) -- 도중에 멈춤: 뚝 끊기지 않게 아주 짧게 줄임
	for _, s in run.voice do
		if s.Parent then
			local tween = TweenService:Create(s, TweenInfo.new(0.07), { Volume = 0 })
			tween.Completed:Once(function()
				local holder = s.Parent
				if holder and holder:IsA("BasePart") then
					holder:Destroy()
				else
					s:Destroy()
				end
			end)
			tween:Play()
		end
	end
	table.clear(run.voice)
end

---------------------------------------------------------------- 동작

local function motion(run: Run, character: Model, scale: number)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not (humanoid and animator) or humanoid.Health <= 0 then
		return
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = ANIM
	local ok, track = pcall(animator.LoadAnimation, animator, animation)
	if not ok or not track then
		return
	end
	track.Priority = Enum.AnimationPriority.Action3 -- 찌르는 동안 누른 기본 공격(Action2)이 동작을 덮지 않게
	track.Looped = false
	track:Play(0.05, 1, scale)
	local started = os.clock()
	local connections: { RBXScriptConnection } = {}
	table.insert(connections, animator.AnimationPlayed:Connect(function(other)
		if other ~= track and (os.clock() - started) * scale > HEAVY + 0.06 and other.Priority.Value >= Enum.AnimationPriority.Action2.Value and other.Priority ~= Enum.AnimationPriority.Core then
			track:Stop(0.1) -- 다 찌른 뒤 다음 공격·스킬을 시작함
		end
	end))
	table.insert(connections, RunService.Heartbeat:Connect(function()
		local t = (os.clock() - started) * scale
		local dashing = character:GetAttribute("Dashing") == true
		local want = if dashing or t > HEAVY + 0.05 then Enum.AnimationPriority.Action2 else Enum.AnimationPriority.Action3
		if track.Priority ~= want then
			track.Priority = want
		end
		if t > MOTION_FREE and track.IsPlaying and (humanoid.MoveDirection.Magnitude > 0.05 or humanoid.FloorMaterial == Enum.Material.Air) then
			track:Stop(0.25)
		end
	end))
	track.Stopped:Once(function()
		for _, c in connections do
			c:Disconnect()
		end
	end)
	run.stop = function(soft: boolean)
		if track.IsPlaying then
			track:Stop(if soft then 0.2 else 0.1)
		end
	end
	if run.mine and scale == 1 then
		AttackSlow.begin(character, SLOW_TIME, SLOW)
		AttackAssist.begin(character, { range = 9 }, false, HEAVY + 0.05) -- 기본 공격처럼 가까운 적 쪽으로 방향을 잡아 줌 (마지막까지)
	end
end

local function start(p: any, character: Instance?)
	local grade = if p.grade and DATA[p.grade] then p.grade else "Epic"
	hold()
	local old = character and runs[character]
	if old then
		old.cancelAt = old.cancelAt or old.clock()
		if not old.broken then
			hush(old)
		end
	end
	local scale = clamp(p.timeScale or 1, 0.02, 1)
	local began = os.clock()
	local rig = take(grade)
	local camera = workspace.CurrentCamera
	local share = if camera and (camera.CFrame.Position - p.origin.Position).Magnitude > FAR then 0.5 elseif UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then 0.6 else 1
	local run: Run = {
		rig = rig, character = character, frame = p.origin, broken = false, fired = {}, share = share, voice = {}, cue = 1, silent = p.timeScale ~= nil, -- 느리게 보기는 소리 없이
		mine = character ~= nil and Players.LocalPlayer ~= nil and character == Players.LocalPlayer.Character,
		clock = function(): number
			return (os.clock() - began) * scale
		end,
	}
	if character then
		runs[character] = run
		if character:IsA("Model") then
			motion(run, character, scale)
		end
	end
	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function()
		local t = run.clock()
		local over = t >= END or (run.cancelAt ~= nil and not run.broken and t > run.cancelAt + 0.8)
		if not over then
			stepSound(run, t)
			local ok, err = pcall(step, run, t)
			if not ok then
				warn("[FrostFlurry] " .. tostring(err))
				over = true
			end
		end
		if over then
			conn:Disconnect()
			if character and runs[character] == run then
				runs[character] = nil
			end
			give(rig)
		end
	end)
end

-- 맞은 적마다: 작은 번쩍임 + 얼음 가루. 마지막은 더 크게
local function hit(p: any, character: Instance?)
	if type(p.targets) ~= "table" then
		return
	end
	local heavy = p.index == 4
	local ctx = Kit.begin("FrostFlurryHit", 1.2)
	for _, model in p.targets do
		local root = typeof(model) == "Instance" and model:FindFirstChild("HumanoidRootPart")
		if not (root and root:IsA("BasePart")) then
			continue
		end
		local side = V(math.random() - 0.5, math.random() - 0.3, math.random() - 0.5) * 1.4
		local from = p.origin.Position
		local holder = Kit.holder(ctx, CFrame.lookAt(root.Position + side, root.Position + side + p.origin.LookVector), "Hit")
		local towards = (from - root.Position).Unit
		holder.CFrame += towards * 1.2
		emitter(holder, { EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(48, 48), Lifetime = NumberRange.new(0.2, 0.55), Speed = NumberRange.new(6, if heavy then 34 else 20), Drag = 5, Acceleration = V(0, -8, 0), Size = dustSize(if heavy then 0.12 else 0.09), Transparency = DUST_FADE, Color = ColorSequence.new(ICE_WHITE, ICE_BLUE), Brightness = 2.6 }):Emit(if heavy then 34 else 16)
		emitter(holder, { Texture = IMG.flash, Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.09), Rotation = NumberRange.new(0, 360), Size = seq({ { 0, if heavy then 2.4 else 1.3 }, { 1, if heavy then 3.6 else 2 } }), Transparency = seq({ { 0, 0 }, { 1, 0.8 } }), Color = ColorSequence.new(Color3.fromRGB(200, 232, 255)), Brightness = 3, ZOffset = 1.5 }):Emit(1)
	end
end

function FrostFlurry.play(p: any, character: Instance?)
	if p.phase == "prepare" then
		FrostFlurry.prepare(p.grade)
	elseif p.phase == "flurry" or p.phase == "begin" then -- begin = 개발 명령 /fx
		start(p, character)
	elseif p.phase == "hit" then
		hit(p, character)
	elseif p.phase == "cancel" then
		local run = character and runs[character]
		if run and not run.cancelAt and not run.broken then
			run.cancelAt = run.clock()
			hush(run)
			if run.mine then
				AttackAssist.cancel(character :: Model)
				AttackSlow.releaseHold()
			end
			if run.stop then
				run.stop(true)
			end
		end
	end
end

return FrostFlurry
