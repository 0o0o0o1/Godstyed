--!strict
-- 칼 둘레 나비 (서리날개 레이피어 1번 스킬). FrostBurst 가 불러서 도구(T)를 넘겨줌. 2026-12-24
--   1. 켤 때     cast   둘레 허공에서 가루가 뭉치듯 나비가 하나씩 생겨나 살랑거리다가, 저마다 다른 때에 칼날에 내려앉아 스며듦. 다 스미면 칼이 푸르게 빛남
--                      (2026-12-24 사용자: 많이·한꺼번에·빠르게 모으면 메뚜기떼 같다 → 수를 줄이고 천천히)
--   2. 맞힐 때   캐릭터 속성 SwarmHits(지금까지 맞힌 수)만큼 칼 둘레를 돎. 새 나비는 칼끝에서 나와 제자리로
--   3. 마지막 찌르기   닿기 0.15초 전에 칼끝에서 적 가슴으로 날아들어 빙빙 돌며 기다림 → 터짐 신호가 오면 burst 로 빨려 들어감 / 빗나가면 칼로 돌아옴
--   4. 꺼질 때   SwarmHits 가 없어지거나(시간 끝·죽음·무기 바꿈) 무기가 사라지면 날개 끝에서부터 가루로 흩어짐
-- 모든 사람 화면에서 스스로 돎: 찌르기 시작은 검흔(SwingTrails)처럼 Animator.AnimationPlayed 로 앎 (CombatController 는 안 건드림)
-- 터짐은 언제나 서버 신호가 정함. 여기서는 신호를 기다리기만 하고 늦추지 않음
-- 자리는 모두 몸 가운데(HumanoidRootPart) 기준, 방향은 세상 기준 → 달려도 안 뒤처지고, 칼을 휘두르거나 돌면 한 박자 늦게 따라옴
-- 원본: 저장소 scripts/packages/Controllers/Vfx_FrostBurst_Swarm.lua

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage.Shared
local GameClock = require(Shared.Util.GameClock) -- 게임 일시정지 동안 멈추는 시간
local os = GameClock.os
local RunService = GameClock.RunService
local CombatConfig = require(Shared.Config.CombatConfig)
local HitBox = require(Shared.Util.HitBox)
local PartyUtil = require(Shared.Util.PartyUtil)
local WeaponAnim = require(Shared.Util.WeaponAnim)
local WeaponSkill = require(Shared.Util.WeaponSkill)
local Skills = require(Shared.Data.Skills)

-- 조정용
local COUNT, SKILL, WEAPON = "SwarmHits", "frostwing_swarm", "frostwing_rapier"
local FLY_IN = 0.15 -- 닿기 몇 초 전에 칼을 떠나는지 (견본 HIT 과 같음)
local ARRIVE = 0.03 -- 닿고 몇 초 뒤에 가슴에 이르는지. 터짐 신호는 닿고 0.05초쯤부터 옴
local WAIT_MINE, WAIT_OTHER = 0.35, 0.45 -- 닿은 뒤 이만큼 신호가 없으면 빗나간 것으로 봄
local SINK = 0.05 -- 터질 때 남은 거리를 좁히는 시간 (번쩍임에 묻힘)
local FADE = 0.6 -- 꺼질 때 흩어지는 시간
local ORBIT, LOOSE, LOOSE_TIME = 17, 5.5, 0.5 -- 따라오는 세기: 평소, 막 나왔거나 돌아올 때, 평소로 돌아가는 시간
local CAST_FLIES = { Uncommon = 4, Rare = 5, Epic = 6, Legendary = 7, Deicide = 8 }
local CAST_TIME, CAST_LIFE = 2.65, 1.45 -- 켤 때 마지막 나비가 칼에 스미는 때, 한 마리가 생겨나서 스밀 때까지
local FORM, FORM_HIT = 0.5, 0.24 -- 가루가 뭉쳐 나비가 되는 시간: 켤 때, 맞혀서 생길 때
local FAR = 150
local BIG, ORBIT_R = 1.45, 1.05 -- 칼 둘레 나비 크기 배율(견본 gather 크기에 곱함)과 도는 반지름. 무기의 푸른빛에 안 묻히게 (녹화로 맞춤)
local RING, RING_END, REACH = 1.7, 0.7, 1.35 -- 날아들어 가슴 앞에서 빙빙 도는 반지름(처음 → 0.2초 뒤)과 가슴에서 내 쪽으로 나온 거리
local TAIL = 0.1 -- 빠르게 날 때 나비 뒤에 남는 가는 빛줄기 길이(초)

local V = Vector3.new
local exp, sin, cos, max, min, clamp, floor, pi = math.exp, math.sin, math.cos, math.max, math.min, math.clamp, math.floor, math.pi
local UP = Vector3.yAxis
local me = Players.LocalPlayer

local T: any = nil -- FrostBurst 의 도구
local Swarm = {}

type Tail = { trail: Trail, a: Attachment, b: Attachment, w: number, on: boolean }
type Moth = {
	fly: any, tail: Tail, slot: number, size: number, ph: number, a: number, born: number, loose: number,
	p: Vector3, v: Vector3, face: Vector3, side: Vector3,
	from: Vector3, extra: boolean, fade: number?, sink: number?, -- 흩어지기·빨려 들기 시작한 때
	come: { t0: number, life: number, r: number, a: number, y: number, sweep: number, at: number }?, -- 켤 때 날아오는 길
	veil: number, veiled: number, still: boolean, crumb: number, -- 비치는 정도(바라는 것, 지금 것), 빛줄기 끄기, 가루 양
}
type Nest = {
	character: Model, folder: Folder, air: BasePart, origin: Vector3, root: BasePart?, part: BasePart?, x: Vector3,
	count: number?, need: number, kind: string, moths: { Moth }, leaving: { Moth }, comers: { Moth }, pool: { { fly: any, tail: Tail } },
	thrust: { at: number, speed: number, track: AnimationTrack }?,
	dive: { t0: number, t1: number, contact: number, untilTime: number, target: Model?, goal: Vector3, judged: boolean, track: AnimationTrack }?,
	wait: number?, sinkTo: Vector3, animator: Animator?, heard: RBXScriptConnection?, last: number, gone: boolean,
	glow: Beam, glint: any, lamp: PointLight, sparks: { { at: Attachment, e: ParticleEmitter } }, fill: number, cast: number?, castEnd: number, rang: boolean, quiet: boolean,
}
local nests: { [Instance]: Nest } = {}

local combo: { [string]: boolean } = {}
for _, id in ((CombatConfig.ANIMATIONS :: any).R15.combo[WEAPON] or {}) :: { string } do
	combo[id] = true
end
local spec = (CombatConfig.WEAPON_TYPES :: any)[WEAPON] or CombatConfig.DEFAULT_WEAPON_TYPE
local reach = { range = spec.range + 3, width = spec.width + 1, height = spec.height } -- 닿기 전에는 한 걸음 다가갈 것까지 봄

local function flat(v: Vector3): Vector3
	return V(v.X, 0, v.Z)
end

---------------------------------------------------------------- 둥지 (캐릭터마다 하나)

-- 켤 때마다 지금 Animator 에 이어 둠 (멀어졌다 돌아오면 몸이 새로 만들어질 수 있음)
local function listen(nest: Nest)
	local humanoid = nest.character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator or animator == nest.animator then
		return
	end
	if nest.heard then
		nest.heard:Disconnect()
	end
	nest.animator = animator
	nest.heard = animator.AnimationPlayed:Connect(function(track)
		if track.Animation and combo[track.Animation.AnimationId] then
			nest.thrust = { at = os.clock(), speed = if track.Speed > 0 then track.Speed else 1, track = track }
		end
	end)
end

local function gradeOf(character: Instance): string
	return (character:GetAttribute("HeldGrade") :: string?) or "Uncommon"
end

local function nestOf(character: Model): Nest
	local nest = nests[character]
	if nest then
		return nest
	end
	local folder = Instance.new("Folder")
	folder.Name = "FrostSwarm"
	local air = Instance.new("Part")
	air.Name = "Air"
	air.Size, air.Transparency = V(0.2, 0.2, 0.2), 1
	T.Kit.decor(air)
	air.Parent = folder
	folder.Parent = workspace -- 그림 칸 자리는 workspace 에 들어간 뒤에 정해야 먹음
	local glow = T.wingBeam(air, T.IMG.glit, 1) -- 칼날을 따라 번지는 빛 (부드러운 점을 길게 늘임)
	glow.FaceCamera, glow.Segments, glow.LightEmission, glow.Brightness, glow.ZOffset = true, 1, 1, 2.6, 1
	glow.Color = ColorSequence.new(Color3.fromRGB(96, 176, 255))
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Shadows, lamp.Enabled = Color3.fromRGB(71, 158, 255), 11, false, false
	lamp.Parent = air
	local sparks = {}
	for i = 1, 4 do -- 다 스미는 순간 칼날을 따라 튀는 얼음 가루
		local at = T.attach(air)
		sparks[i] = { at = at, e = T.emitter(at, { Lifetime = NumberRange.new(0.25, 0.7), Speed = NumberRange.new(1.5, 7), Drag = 5, Size = T.dustSize(0.075), Transparency = T.DUST_FADE, Color = ColorSequence.new(T.ICE_WHITE, T.ICE_BLUE), Brightness = 2.2, ZOffset = 0.6 }) }
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	local new: Nest = {
		character = character, folder = folder, air = air, origin = if root and root:IsA("BasePart") then root.Position else Vector3.zero, root = nil, part = nil, x = Vector3.xAxis,
		count = nil, need = 3, kind = "small", moths = {}, leaving = {}, comers = {}, pool = {}, thrust = nil, dive = nil, wait = nil, sinkTo = Vector3.zero,
		animator = nil, heard = nil, last = os.clock(), gone = false,
		glow = glow, glint = T.flashCard(air, 0, Vector3.zero, 1.4, 0.4, 1.6), lamp = lamp, sparks = sparks, fill = 0, cast = nil, castEnd = 0, rang = true, quiet = false,
	}
	nests[character] = new
	return new
end

local function drop(nest: Nest)
	nests[nest.character] = nil
	if nest.heard then
		nest.heard:Disconnect()
	end
	nest.folder:Destroy()
end

-- 나비 한 벌: FrostBurst 의 작은 나비 + 가는 빛줄기 하나
local function newKit(nest: Nest): { fly: any, tail: Tail }
	local a, b = T.attach(nest.air), T.attach(nest.air)
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1, trail.FaceCamera = a, b, true
	trail.Lifetime, trail.MinLength, trail.LightEmission, trail.LightInfluence, trail.Brightness = TAIL, 0.04, 1, 0, 1.3
	trail.Color = ColorSequence.new(Color3.fromRGB(120, 190, 255), T.ICE_BLUE)
	trail.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.45, 0.6), NumberSequenceKeypoint.new(1, 1) })
	trail.WidthScale = NumberSequence.new(1, 0)
	trail.Enabled = false
	trail.Parent = nest.air
	return { fly = T.newFly(nest.air, {}), tail = { trail = trail, a = a, b = b, w = 0, on = false } }
end
local function newMoth(nest: Nest, slot: number, size: number, p: Vector3, v: Vector3): Moth
	local now = os.clock()
	local kit = table.remove(nest.pool) or newKit(nest)
	kit.tail.w = 0
	local side = flat(v)
	return {
		fly = kit.fly, tail = kit.tail, slot = slot, size = size, ph = math.random(), a = 2.4 * slot, born = now, loose = now,
		p = p, v = v, face = v, side = if side.Magnitude > 0.1 then side.Unit else Vector3.zAxis, from = p, extra = false, fade = nil, sink = nil, come = nil,
		veil = 0, veiled = -1, still = false, crumb = 90,
	}
end
local function retire(nest: Nest, m: Moth)
	local f = m.fly
	T.showFly(f, false)
	T.setRate(f.trail, 0)
	T.setRate(f.crumbs[1], 0)
	T.setRate(f.crumbs[2], 0)
	if m.tail.on then
		m.tail.on, m.tail.trail.Enabled = false, false
	end
	table.insert(nest.pool, { fly = f, tail = m.tail })
end
local function fadeOut(nest: Nest, m: Moth, now: number)
	m.fade = now
	m.v = m.v * 0.35 + V((math.random() - 0.5) * 3, 1.6 + math.random(), (math.random() - 0.5) * 3)
	table.insert(nest.leaving, m)
end
local function scatter(nest: Nest, now: number) -- 모두 흩어짐
	for _, list in { nest.moths, nest.comers } do
		for _, m in list do
			if m.come and now <= m.come.t0 then -- 아직 생겨나지 않은 나비
				retire(nest, m)
			else
				fadeOut(nest, m, now)
			end
		end
		table.clear(list)
	end
	nest.dive, nest.thrust, nest.wait = nil, nil, nil
	nest.castEnd = min(nest.castEnd, now)
end

---------------------------------------------------------------- 칼

-- 손에 든 칼: 손 자리(몸 기준), 칼끝 방향, 길이. 안 보이면 nil
local function bladeOf(nest: Nest): (Vector3?, Vector3, number)
	local character = nest.character
	local hand = character:FindFirstChild("RightHand")
	local part = nest.part
	if not part or not part:IsDescendantOf(character) then
		part = nil
		local weapon = character:FindFirstChild("HeldWeapon")
		if weapon and character:GetAttribute("HeldWeaponId") == WEAPON then
			for _, d in weapon:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 1 and (not part or d.Size.Magnitude > (part :: BasePart).Size.Magnitude) then
					part = d
				end
			end
		end
		nest.part = part
	end
	if not part or not hand or not hand:IsA("BasePart") then
		return nil, UP, 0
	end
	local size = part.Size
	local axis = if size.X >= size.Y and size.X >= size.Z then Vector3.xAxis elseif size.Y >= size.Z then Vector3.yAxis else Vector3.zAxis
	local half = max(size.X, size.Y, size.Z) / 2
	local a, b, h = part.CFrame * (axis * half), part.CFrame * (axis * -half), hand.Position
	local tip = if (a - h).Magnitude > (b - h).Magnitude then a else b
	return h - nest.origin, (tip - h).Unit, (tip - h).Magnitude
end

-- 찌르기가 맞힐 적 (서버와 같은 상자, 가장 가까운 몸). box 가 넓으면 아직 닿기 전의 짐작
local function victimOf(nest: Nest, box: any): Model?
	local root = nest.root
	if not root then
		return nil
	end
	local look = flat(root.CFrame.LookVector)
	if look.Magnitude < 1e-3 then
		return nil
	end
	local owner = Players:GetPlayerFromCharacter(nest.character)
	local best: Model?, near = nil, math.huge
	for _, humanoid in HitBox.findTargets(nest.character, root, box, look.Unit) do
		local model = humanoid.Parent :: Model
		local body = model:FindFirstChild("HumanoidRootPart")
		if body and body:IsA("BasePart") and (CombatConfig.PVP_ENABLED or not Players:GetPlayerFromCharacter(model)) and not (owner and PartyUtil.isAllyModel(owner, model)) then
			local d = (body.Position - root.Position).Magnitude
			if d < near then
				best, near = model, d
			end
		end
	end
	return best
end

---------------------------------------------------------------- 그리기

-- 한 마리 놓기. d = 나는 방향, c = 흩어진 정도(0~1)
local function draw(m: Moth, d: Vector3, s: number, glow: number, trail: number, c: number, show: boolean)
	local f = m.fly
	local side = flat(d)
	if side.Magnitude > 0.4 then
		m.side = side.Unit
	else
		d += m.side * 0.4 -- 멈춘 듯 떠 있을 때는 마지막에 보던 쪽
	end
	local X, Y, Z = T.heading(d, 1.3, Vector3.zero)
	local shape = T.wingCurve(T.flap, m.ph, 0.95, -2)
	T.setWing(f.wings[1], m.p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, glow)
	T.setWing(f.wings[2], m.p, X, Y, Z, s, 0.34, 5.14, shape, 1, 2.5, glow)
	T.setStage(f, if c < 0.04 then 0 else clamp(floor((c - 0.1) / 0.1333 + 1.5), 1, 7))
	local veil = floor(m.veil * 20 + 0.5) / 20
	if m.veiled ~= veil then
		m.veiled = veil
		local see = NumberSequence.new(veil)
		f.wings[1].beam.Transparency, f.wings[2].beam.Transparency = see, see
	end
	T.showFly(f, show)
	f.trailAt.Position = m.p
	T.setRate(f.trail, if show then trail else 0)
	local tail = m.tail -- 빠를 때만 가는 줄기. 느려지면 스스로 가늘어져 사라짐
	tail.w += ((if m.still then 0 else clamp((m.v.Magnitude - 7) / 16, 0, 1)) - tail.w) * 0.35
	local streak = show and c == 0 and tail.w > 0.08
	if streak then
		local half = Z * (0.17 * s * tail.w)
		tail.a.Position, tail.b.Position = m.p + half, m.p - half
	end
	if tail.on ~= streak then
		tail.on, tail.trail.Enabled = streak, streak
	end
	local crumb = if show and c > 0 and c < 0.95 then m.crumb else 0
	if c > 0 then -- 흩어지는 가장자리를 따라 가루가 돋음
		local k = 1 - 0.85 * c
		local out, up, y = shape[3] * k * s, shape[4] * k * s, Y * (sin(c * 23) * 1.5 * s * k)
		f.tips[1].Position, f.tips[2].Position = m.p + X * out + Z * up + y, m.p - X * out + Z * up - y
	end
	T.setRate(f.crumbs[1], crumb)
	T.setRate(f.crumbs[2], crumb)
end

local function follow(m: Moth, goal: Vector3, w: number, dt: number) -- 출렁임 없이 따라가기
	local a = m.p - goal
	local b = m.v + a * w
	local e = exp(-w * dt)
	m.p, m.v = goal + (a + b * dt) * e, (m.v - b * w * dt) * e
end

---------------------------------------------------------------- 매 장

local function miss(nest: Nest, now: number) -- 빗나감: 칼로 돌아옴, 마지막에 칼끝에서 나온 한 마리는 흩어짐
	nest.dive = nil
	for i = #nest.moths, 1, -1 do
		local m = nest.moths[i]
		if m.extra then
			table.remove(nest.moths, i)
			fadeOut(nest, m, now)
		else
			m.loose = now
			m.v = m.v * 0.3 + V((math.random() - 0.5) * 6, 5 + 3 * math.random(), (math.random() - 0.5) * 6)
		end
	end
end

local function step(nest: Nest, now: number, dt: number, camera: Camera)
	local character = nest.character
	local root = character:FindFirstChild("HumanoidRootPart")
	nest.root = if root and root:IsA("BasePart") then root else nil
	if nest.root and not nest.gone then
		nest.origin = nest.root.Position
	end
	local origin = nest.origin
	nest.air.CFrame = CFrame.new(origin)
	local hand: Vector3?, dir, long = nil, UP, 0
	if not nest.gone then
		hand, dir, long = bladeOf(nest)
	end
	if not hand and (#nest.moths > 0 or #nest.comers > 0) then
		scatter(nest, now) -- 무기가 없어짐
	end
	local grip = hand or Vector3.zero

	local mine = character == me.Character
	local away = (camera.CFrame.Position - origin).Magnitude
	local show = away < FAR and T.ready(T.IMG.wingA) and (mine or not character:GetAttribute("Stealthed")) -- 은신한 남의 자리를 나비로 들키지 않게
	local dust = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then 0.45 else 1
	local ride = if nest.root then nest.root.AssemblyLinearVelocity * 0.6 else Vector3.zero -- 달리면 달리는 쪽을 봄

	-- 칼을 도는 자리의 두 축: 칼이 곧추서도 튀지 않게 앞 장의 축을 이어 씀
	local x = nest.x - dir * nest.x:Dot(dir)
	x = if x.Magnitude > 0.05 then x.Unit else dir:Cross(if math.abs(dir.Y) < 0.9 then UP else Vector3.xAxis).Unit
	nest.x = x
	local y = dir:Cross(x)

	-- 마지막 찌르기
	local pull = 0 -- 찌르기 전 칼끝으로 모이는 정도
	local thrust, last = nest.thrust, nest.count == nest.need - 1 and #nest.moths > 0
	if thrust and not nest.dive then
		local t = (now - thrust.at) * thrust.speed
		if t >= spec.windup or not thrust.track.IsPlaying then
			nest.thrust = nil
		elseif last and hand then
			pull = clamp(t / (spec.windup - FLY_IN), 0, 1)
			if pull >= 1 then
				local contact = thrust.at + spec.windup / thrust.speed
				nest.dive = { t0 = now, t1 = max(contact + ARRIVE, now + 0.06), contact = contact, untilTime = contact + WAIT_OTHER, target = victimOf(nest, reach), goal = grip + dir * (long + 2.5), judged = false, track = thrust.track }
				nest.thrust = nil
				for _, m in nest.moths do
					m.from = m.p
				end
				local extra = newMoth(nest, #nest.moths + 1, nest.moths[1].size * 1.15, grip + dir * long, dir * 20) -- 마지막 한 마리는 찌르는 칼끝에서
				extra.extra = true
				table.insert(nest.moths, extra)
			end
		end
	end
	local dive = nest.dive
	if dive then
		if not dive.judged then
			if now < dive.contact then
				if not dive.track.IsPlaying then -- 대시·기절로 끊김
					miss(nest, now)
				elseif not dive.target then
					dive.target = victimOf(nest, reach)
				end
			else
				dive.judged = true
				if mine then -- 내 화면은 서버에 보내는 것과 같은 상자라 바로 앎
					dive.target = victimOf(nest, spec)
					dive.untilTime = if dive.target then now + WAIT_MINE else now
				elseif not dive.target then
					dive.untilTime = now + 0.1
				end
			end
		end
		if nest.dive and dive.judged and now >= dive.untilTime and not nest.wait then
			miss(nest, now)
		end
		local body = dive.target and dive.target:FindFirstChild("HumanoidRootPart")
		if body and body:IsA("BasePart") then
			dive.goal = body.Position - origin
		elseif not dive.judged then
			dive.goal = grip + dir * (long + 2.5)
		end
		dive = nest.dive
	end
	if nest.wait and now > nest.wait then -- 다 모였는데 터짐 신호가 안 옴
		nest.wait, nest.dive, dive = nil, nil, nil
		for _, m in nest.moths do
			fadeOut(nest, m, now)
		end
		table.clear(nest.moths)
	end

	-- 칼 둘레
	local rows = T.DATA[nest.kind].gather
	local function seat(m: Moth): Vector3
		local g = rows[(m.slot - 1) % max(#rows - 1, 1) + 1]
		local k = m.slot - 1
		local q = (ORBIT_R + 0.14 * sin(3.1 * now + k)) * (1 - 0.45 * pull)
		local along = g[1] + (0.98 - g[1]) * 0.75 * pull -- 찌르기 직전 칼끝으로 쏠림
		return grip + dir * (long * 1.08 * along + 0.22 * sin(2.2 * now + 2 * k)) + (x * cos(m.a) + y * sin(m.a)) * q
	end
	for _, m in nest.moths do
		local age = now - m.born
		local form = 1 - clamp(age / FORM_HIT, 0, 1) -- 가루가 뭉쳐 나비가 됨 (확 튀어나오지 않게)
		local rate, glow, trail, s = 3.4, T.WING_GLOW, 28, m.size * (1 - 0.55 * form * form)
		m.veil, m.still = 0.7 * form, dive ~= nil and now > dive.t1 -- 가슴 앞에서 도는 동안은 줄기를 끔 (하얀 고리로 보임)
		m.a += (2.6 * (1 + 0.15 * (m.slot - 1)) + 9 * pull) * dt
		if dive then
			local k = clamp((now - dive.t0) / (dive.t1 - dive.t0), 0, 1)
			local e = k ^ 1.7
			local spin = 2.4 * m.slot + 5 * k + 13 * max(now - dive.t1, 0)
			local back = flat(-dive.goal) -- 나를 보는 쪽 (몸에 묻히지 않게 가슴 앞에서 돎)
			back = if back.Magnitude > 0.1 then back.Unit else Vector3.zAxis
			local right = back:Cross(UP)
			local ring = RING + (RING_END - RING) * clamp((now - dive.t1) / 0.2, 0, 1)
			local hover = dive.goal + back * REACH + (right * cos(spin) + UP * sin(spin)) * ring
			local from = m.from + (grip + dir * long * 0.9 - m.from) * min(1, k * 1.6) -- 칼끝을 지나서
			local p = from * (1 - e) + hover * e + (right * cos(spin) + UP * sin(spin)) * (0.9 * sin(pi * k))
			m.v = if dt > 0 then (p - m.p) / dt else m.v
			m.p = p
			rate, glow, trail, s = 7, T.WING_GLOW * (1 + 1.6 * k), 110, s * (1 - 0.2 * k)
		else
			local w = LOOSE + (ORBIT - LOOSE) * clamp((now - m.loose) / LOOSE_TIME, 0, 1)
			follow(m, seat(m), w + 8 * pull, dt)
			rate += 3 * pull
		end
		m.ph += rate * dt
		m.face = m.face:Lerp(m.v + ride, 1 - exp(-14 * dt))
		draw(m, m.face, s, glow, trail * dust, form, show)
	end

	-- 떠나는 나비: 터짐에 빨려 들거나 가루로 흩어짐
	for i = #nest.leaving, 1, -1 do
		local m = nest.leaving[i]
		local done
		if m.sink then
			local k = (now - m.sink) / SINK
			done = k >= 1
			m.p = m.from:Lerp(nest.sinkTo - origin, clamp(k, 0, 1))
			m.ph += 7 * dt
			draw(m, m.face, m.size * (1 - 0.5 * clamp(k, 0, 1)), T.WING_GLOW * 2.6, 110 * dust, 0, show and not done)
		else
			local c = (now - (m.fade :: number)) / FADE
			done = c >= 1
			m.v = m.v * exp(-2.2 * dt) + V(0, 1.2 * dt, 0)
			m.p += m.v * dt
			m.ph += 3 * dt
			m.face = m.face:Lerp(m.v, 1 - exp(-6 * dt))
			m.veil = max(m.veil - 2 * dt, 0.6 * c ^ 2)
			draw(m, m.face, m.size, T.WING_GLOW, 20 * dust, clamp(c, 0.05, 1), show and not done)
		end
		if done then
			table.remove(nest.leaving, i)
			retire(nest, m)
		end
	end

	-- 켤 때: 허공에서 생겨나 살랑거리다가 칼날에 내려앉아 스며듦
	for i = #nest.comers, 1, -1 do
		local m = nest.comers[i]
		local c = m.come :: any
		local t = now - c.t0
		if t <= 0 then
			continue
		end
		local u = min(t / c.life, 1)
		local q = clamp((u - 0.2) / 0.8, 0, 1) ^ 1.15 -- 앞 5분의 1은 제자리
		local e = q * q * (3 - 2 * q) -- 천천히 떠나 천천히 내려앉음
		local a = c.a + c.sweep * (0.12 * u + 0.88 * e)
		local w = 6.28 * t
		local sway = 1 - e * e -- 나비답게 오르락내리락하며 비틀거림
		local p = V(0, c.y, 0):Lerp(grip + dir * (long * c.at), e) + V(cos(a), 0, -sin(a)) * (c.r * (1 - e) + 0.16 * sway * sin(0.9 * w + 5 * c.at))
			+ V(0, sway * (0.2 * sin(1.25 * w + 9 * c.at) + 0.09 * sin(2.7 * w)), 0)
		local v = if m.p == Vector3.zero or dt <= 0 then V(-sin(a), 0.2, -cos(a)) * 2 else (p - m.p) / dt
		if m.p == Vector3.zero then
			m.face = v
		end
		m.v, m.p = v, p
		m.face = m.face:Lerp(v, 1 - exp(-9 * dt))
		m.ph += (2.7 + 0.16 * min(v.Magnitude, 12)) * dt
		local form, melt = 1 - clamp(t / FORM, 0, 1), clamp((u - 0.86) / 0.14, 0, 1)
		m.veil, m.still, m.crumb = max(0.85 * form, 0.6 * melt), true, 40
		draw(m, m.face, m.size * (1 - 0.6 * form * form) * (1 - 0.5 * melt), T.WING_GLOW * (1 + 0.5 * melt), 16 * dust, max(form, 0.9 * melt), show)
		if u >= 1 then
			table.remove(nest.comers, i)
			if show then
				m.fly.trail:Emit(floor(7 * dust))
			end
			nest.cast = min((nest.cast or 0) + 1, 99)
			retire(nest, m)
		end
	end

	-- 칼날 빛: 나비가 스밀 때마다 차오르고, 다 스미면 칼끝에서 번쩍인 뒤 가라앉음
	local lit = 0
	if hand and now < nest.castEnd + 0.7 and nest.cast then
		local total = CAST_FLIES[gradeOf(character)] or 4
		local fill = min((nest.cast :: number) / total, 1)
		local after = now - nest.castEnd
		nest.fill += (fill - nest.fill) * (1 - exp(-6 * dt)) -- 한 마리 스밀 때마다 부드럽게 차오름
		lit = nest.fill * (if after < 0 then 0.6 else 0.6 + 0.75 * exp(-((after - 0.1) / 0.13) ^ 2)) * clamp((0.7 - after) / 0.3, 0, 1)
	elseif nest.cast and now >= nest.castEnd + 0.7 then
		nest.cast = nil
	end
	local glow = nest.glow
	local on = lit > 0.02 and show
	if on then
		(glow.Attachment0 :: Attachment).Position, (glow.Attachment1 :: Attachment).Position = grip + dir * (0.05 * long), grip + dir * (1.12 * long)
		glow.Width0, glow.Width1 = 0.6 + 1.3 * lit, 0.5 + 0.9 * lit
		glow.Transparency = NumberSequence.new(1 - clamp(0.85 * lit, 0, 0.95))
	end
	if glow.Enabled ~= on then
		glow.Enabled = on
	end
	nest.lamp.Enabled = on
	nest.lamp.Brightness = 2.2 * lit
	if not nest.rang and nest.cast and now >= nest.castEnd then -- 다 스민 순간 한 번
		nest.rang = true
		if hand and show then
			for i, sp in nest.sparks do
				sp.at.Position = grip + dir * (long * (0.3 * i - 0.15))
				sp.e:Emit(floor(11 * dust))
			end
		end
	end
	local flash = if nest.cast and not nest.quiet then (now - nest.castEnd) / 0.14 else -1
	T.drawFlash(nest.glint, if nest.cast and hand and show then flash else -1, origin + grip + dir * (0.82 * long))

	if #nest.moths + #nest.leaving + #nest.comers > 0 or nest.count or nest.cast then
		nest.last = now
	end
end

---------------------------------------------------------------- 바깥에서 부르는 것

-- 스킬을 켬
function Swarm.cast(character: Instance?)
	if not character or not character:IsA("Model") or not character:FindFirstChild("HeldWeapon") then
		return
	end
	local nest = nestOf(character)
	listen(nest)
	local now = os.clock()
	local n = CAST_FLIES[gradeOf(character)] or 4
	local turn = math.random() * 2 * pi
	for i = 1, n do
		local m = newMoth(nest, i, 0.24 + 0.1 * math.random() ^ 1.4, Vector3.zero, Vector3.zAxis)
		local q = if i == n then 1 elseif i == 1 then 0 else (i - 1 + 0.5 * (math.random() - 0.5)) / (n - 1)
		m.come = { -- 하나씩 차례로 생겨남. 이웃한 차례는 서로 먼 쪽에서
			t0 = now + (CAST_TIME - CAST_LIFE) * q, life = CAST_LIFE,
			r = 2.5 + 1.3 * math.random(), a = turn + 2.39996 * i, y = -0.9 + 3.1 * ((i * 0.618) % 1), sweep = 1.1 + 0.8 * math.random(),
			at = 0.25 + 0.65 * ((i * 0.382) % 1),
		}
		table.insert(nest.comers, m)
	end
	nest.fill = 0
	nest.cast, nest.castEnd, nest.rang, nest.quiet = 0, now + CAST_TIME, false, false
end

-- 터짐 신호가 옴: 칼 둘레 나비는 모두 그 자리로 빨려 들어가 번쩍임에 묻힘
function Swarm.burst(character: Instance?, at: Vector3)
	local nest = character and nests[character]
	if not nest then
		return
	end
	local now = os.clock()
	nest.sinkTo, nest.dive, nest.thrust, nest.wait = at, nil, nil, nil
	if now < nest.castEnd then -- 모여드는 도중에 벌써 터졌으면 마무리 번쩍임은 안 함
		nest.rang, nest.quiet = true, true
	end
	for _, m in nest.moths do
		m.sink, m.from, m.veil = now, m.p, 0
		table.insert(nest.leaving, m)
	end
	table.clear(nest.moths)
end

-- 레이피어를 듦: 켤 때 끊기지 않게 나비를 미리 만들어 둠
function Swarm.warm(character: Instance?, grade: string?)
	if character and character:IsA("Model") and character.Parent then
		local nest = nestOf(character)
		for _ = #nest.pool + 1, (CAST_FLIES[grade or "Uncommon"] or 4) + 3 do
			table.insert(nest.pool, newKit(nest))
		end
	end
end

---------------------------------------------------------------- 지켜보기

local function onCount(character: Model)
	local n = character:GetAttribute(COUNT)
	local nest = nests[character]
	local now = os.clock()
	if type(n) ~= "number" then
		if nest then
			nest.count = nil
			scatter(nest, now)
		end
		return
	end
	local grade = gradeOf(character)
	nest = nest or nestOf(character)
	listen(nest)
	nest.count, nest.kind = n, T.LOOK[grade] or "small"
	nest.need = (WeaponSkill.atGrade((Skills :: any)[SKILL], grade) :: any).burstHits or 3
	local moths = nest.moths
	if n == 0 then
		if #moths > 0 then
			nest.wait = now + 0.3 -- 다 모였음: 곧 터짐 신호가 옴 (먼저 왔으면 여기엔 아무도 없음)
		end
		return
	end
	while #moths > n do
		fadeOut(nest, table.remove(moths) :: Moth, now)
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		nest.origin = root.Position
	end
	local hand, dir, long = bladeOf(nest)
	if not hand then
		return
	end
	local rows = T.DATA[nest.kind].gather
	for i = #moths + 1, n do
		local size = rows[(i - 1) % #rows + 1][3] * BIG
		table.insert(moths, newMoth(nest, i, size, hand + dir * long, V((math.random() - 0.5) * 5, 2.5 + 2 * math.random(), (math.random() - 0.5) * 5) - dir * 3))
	end
end

local function watch(character: Model)
	character:GetAttributeChangedSignal(COUNT):Connect(function()
		onCount(character)
	end)
	if character:GetAttribute(COUNT) ~= nil then -- 이미 켜 둔 사람이 있는 서버에 들어옴
		onCount(character)
	end
end
local function watchPlayer(player: Player)
	player.CharacterAdded:Connect(watch)
	player.CharacterRemoving:Connect(function(character)
		local nest = nests[character]
		if nest then
			nest.gone, nest.count = true, nil
			scatter(nest, os.clock())
		end
	end)
	if player.Character then
		watch(player.Character)
	end
end

function Swarm.start(tools: any)
	T = tools
	Players.PlayerAdded:Connect(watchPlayer)
	for _, player in Players:GetPlayers() do
		watchPlayer(player)
	end
	local before = os.clock()
	RunService.RenderStepped:Connect(function()
		local now = os.clock()
		local dt = min(now - before, 0.1)
		before = now
		local camera = workspace.CurrentCamera
		if next(nests) == nil or not camera then
			return
		end
		for character, nest in nests do
			local held = character.Parent ~= nil and character:GetAttribute("HeldWeaponId") == WEAPON
			if now - nest.last > (if nest.gone then 1.5 elseif held then math.huge else 20) then
				drop(nest)
			elseif now - nest.last < 2 or nest.count or #nest.comers > 0 then
				step(nest, now, dt, camera)
			end
		end
	end)
end

return Swarm
