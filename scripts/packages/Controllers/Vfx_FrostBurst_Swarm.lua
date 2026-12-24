--!strict
-- 칼의 빛과 나비 (서리날개 레이피어 1번 스킬). FrostBurst 가 불러서 도구(T)를 넘겨줌. 2026-12-24
--   1. 켤 때     cast   둘레 허공에서 가루가 뭉치듯 나비가 하나씩 생겨나 살랑거리다가, 저마다 다른 때에 칼날에 내려앉아 스며듦. 다 스미면 칼이 푸르게 빛남
--                      (2026-12-24 사용자: 많이·한꺼번에·빠르게 모으면 메뚜기떼 같다 → 수를 줄이고 천천히)
--   2. 맞힐 때   캐릭터 속성 SwarmHits(지금까지 맞힌 수)만큼 무기 자체가 점점 빛남: 푸른빛이 손잡이에서 칼끝으로 차오르고 무기 전체가 밝아짐. 맞힌 순간마다 한 번 번쩍
--   3. 다 참     한 대만 더 맞히면 터지는 때(armed): 푸른빛이 하얗게 달아오르고 심장처럼 두근거림 + 칼끝이 번쩍 → '다음 타격에 터진다'는 신호
--   4. 터질 때   burst  칼의 빛이 한꺼번에 빠져나가고 다시 처음부터
--   5. 꺼질 때   SwarmHits 가 없어지거나(시간 끝·죽음·무기 바꿈) 무기가 사라지면 빛이 스르르 꺼짐
--   (2026-12-24 사용자: "나비 달리는 거 말고 무기가 점점 빛이 나는 걸로" → 칼 둘레를 돌던 나비와 마지막 찌르기에 날아들던 나비를 뺌. 예전 것은 커밋 c56108c)
-- 모든 사람 화면에서 스스로 돎. 자리는 모두 몸 가운데(HumanoidRootPart) 기준, 방향은 세상 기준
-- 원본: 저장소 scripts/packages/Controllers/Vfx_FrostBurst_Swarm.lua

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage.Shared
local GameClock = require(Shared.Util.GameClock) -- 게임 일시정지 동안 멈추는 시간
local os = GameClock.os
local RunService = GameClock.RunService
local WeaponSkill = require(Shared.Util.WeaponSkill)
local Skills = require(Shared.Data.Skills)

-- 조정용
local COUNT, SKILL, WEAPON = "SwarmHits", "frostwing_swarm", "frostwing_rapier"
local TOUCH = "HitTouched" -- 내 화면에서 타격음이 난 순간 CombatController 가 올리는 수 (나한테만 있음)
local FADE = 0.6 -- 켜는 도중에 꺼지면 나비가 흩어지는 시간
local CAST_FLIES = { Uncommon = 4, Rare = 5, Epic = 6, Legendary = 7, Deicide = 8 }
local CAST_TIME, CAST_LIFE = 2.65, 1.45 -- 켤 때 마지막 나비가 칼에 스미는 때, 한 마리가 생겨나서 스밀 때까지
local FORM = 0.5 -- 가루가 뭉쳐 나비가 되는 시간
local FAR = 150
-- 빛 세기: 스킬이 켜져 있기만 할 때 / 첫 대부터 다 차기 바로 앞까지 / 다 찼을 때 (다 찬 것이 확 갈리게 사이를 벌려 둠)
local IDLE, LOW, HIGH, FULL = 0.06, 0.1, 0.74, 1
local POP = 0.4 -- 맞힌 순간 더 밝아졌다 가라앉는 양
local BEAT = 0.62 -- 다 찼을 때 두근거리는 사이(초)
local BEAT_LEAD = 0.05 -- 떨림 소리는 부풀어 오르는 데 시간이 걸려 빛보다 이만큼 먼저 틂
local BLUE, WHITE = Color3.fromRGB(52, 104, 255), Color3.fromRGB(168, 202, 255) -- 쌓이는 동안, 다 찼을 때. 마을의 따뜻한 색 보정 때문에 더 파랗게 (아니면 청록·누런 흰색으로 보임)

-- 소리 (2026-12-24 사용자가 고름: 1가 2가 3다. 직접 만든 소리 scripts/rapier_fx/sound_make.py, 설명 docs/handoff/레이피어_소리.md)
--   번쩍임을 그리는 바로 그 장에서 냄. speed 는 부를 때 정함
local SOUNDS = {
	fly = { id = "rbxassetid://109058297417387", volume = 0.5, range = 45 }, -- 켤 때 나비 한 마리의 날갯짓
	soak = { id = "rbxassetid://101718479740246", volume = 0.6, range = 60 }, -- 칼에 스밀 때 '팅'
	ring = { id = "rbxassetid://87563177648988", volume = 0.7, range = 90 }, -- 다 스민 순간
	hit = { id = "rbxassetid://70776261994777", volume = 0.8, range = 90 }, -- 맞힐 때마다. 맞힐수록 높게
	beat = { id = "rbxassetid://96995870777088", volume = 0.8, range = 70 }, -- 한 대 남음: 두근거릴 때마다 얼음이 떨림. 갈수록 조금씩 작게
}
local STEPS = { -12, -9, -7, -5, -2, 0 } -- 맞힐 때 음 높이(반음). 등급마다 횟수가 달라도 한 대 남을 때 늘 마지막 음

local V = Vector3.new
local exp, sin, cos, max, min, clamp, floor, pi = math.exp, math.sin, math.cos, math.max, math.min, math.clamp, math.floor, math.pi
local UP = Vector3.yAxis
local me = Players.LocalPlayer

local T: any = nil -- FrostBurst 의 도구
local Swarm = {}

type Moth = {
	fly: any, size: number, ph: number, p: Vector3, v: Vector3, face: Vector3, side: Vector3, fade: number?,
	come: { t0: number, life: number, r: number, a: number, y: number, sweep: number, at: number, rank: number }, -- 켤 때 날아오는 길 (rank = 몇 번째로 스미는지 0~1)
	veil: number, veiled: number, crumb: number, -- 비치는 정도(바라는 것, 지금 것), 가루 양
}
type Nest = {
	character: Model, folder: Folder, air: BasePart, origin: Vector3, last: number, gone: boolean,
	part: BasePart?, line: { Attachment }?, tip: Vector3, blade: Vector3, long: number, -- 칼 몸통, 칼날 표시점 / 칼끝 자리, 칼끝 쪽, 손에서 칼끝까지
	comers: { Moth }, leaving: { Moth }, pool: { any },
	count: number?, need: number, armed: boolean, armedAt: number, hitAt: number,
	power: number, fill: number, heat: number, -- 지금 빛 세기, 빛이 칼끝까지 찬 정도, 하얗게 달아오른 정도 (모두 천천히 따라감)
	shell: MeshPart?, glow: Beam, lamp: PointLight, glint: any, sparks: { { at: Attachment, e: ParticleEmitter } }, motes: { { at: Attachment, e: ParticleEmitter } },
	cast: number?, castEnd: number, castFill: number, rang: boolean, quiet: boolean,
	wings: { Sound }, tone: Sound?, tolled: boolean, -- 지금 나는 날갯짓 소리들, 한 대 남음 소리 / 다 스민 소리를 냈거나 내지 않기로 함
	beats: number, -- 두근거림 소리를 몇 번째까지 냈나
	early: number, earlyAt: number, countAt: number, -- 서버보다 먼저 낸 대(몇 번째)와 그때, 서버 횟수가 먼저 와서 낸 때
}
local nests: { [Instance]: Nest } = {}

local function flat(v: Vector3): Vector3
	return V(v.X, 0, v.Z)
end
-- 두근거림 0~1: 쿵(세게) 쿵(약하게) 쉼
local function beatAt(t: number): number
	local q = t % BEAT
	return exp(-((q - 0.05) / 0.045) ^ 2) + 0.55 * exp(-((q - 0.21) / 0.05) ^ 2)
end

---------------------------------------------------------------- 소리

local function pitchAt(f: number): number -- f = 0~1
	return 2 ^ (STEPS[clamp(floor(f * (#STEPS - 1) + 0.5), 0, #STEPS - 1) + 1] / 12)
end
-- 내 것은 화면 전체에, 남의 것은 그 사람 자리에서. 은신한 남의 자리는 소리로도 들키지 않게
local function say(nest: any, def: any, loud: number, speed: number, skip: number?): Sound?
	local mine = nest.character == me.Character
	if nest.gone or not mine and nest.character:GetAttribute("Stealthed") then
		return nil
	end
	return T.Kit.sound({ id = def.id, volume = def.volume * loud, speed = speed, range = def.range, startAt = skip }, if mine then nil else nest.origin)
end
local function hush(s: Sound?) -- 뚝 끊기지 않게 아주 짧게 줄임
	if s and s.Parent then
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

---------------------------------------------------------------- 둥지 (캐릭터마다 하나)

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
	glow.Color = ColorSequence.new(BLUE)
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Shadows, lamp.Enabled = Color3.fromRGB(71, 158, 255), 11, false, false
	lamp.Parent = air
	local sparks, motes = {}, {}
	for i = 1, 4 do
		local at = T.attach(air) -- 칼날을 따라 튀는 얼음 가루 (다 스민 순간, 다 찬 순간, 터질 때)
		sparks[i] = { at = at, e = T.emitter(at, { Lifetime = NumberRange.new(0.25, 0.7), Speed = NumberRange.new(1.5, 7), Drag = 5, Size = T.dustSize(0.075), Transparency = T.DUST_FADE, Color = ColorSequence.new(T.ICE_WHITE, T.ICE_BLUE), Brightness = 2.2, ZOffset = 0.6 }) }
		at = T.attach(air) -- 빛나는 칼에서 피어오르는 잔가루
		motes[i] = { at = at, e = T.emitter(at, { Lifetime = NumberRange.new(0.35, 0.85), Speed = NumberRange.new(0.2, 1), Drag = 1.5, Acceleration = V(0, 1.6, 0), Size = T.dustSize(0.05), Transparency = T.DUST_FADE, Color = ColorSequence.new(T.ICE_WHITE, T.ICE_BLUE), Brightness = 2, ZOffset = 0.4 }) }
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	local new: Nest = {
		character = character, folder = folder, air = air, origin = if root and root:IsA("BasePart") then root.Position else Vector3.zero, last = os.clock(), gone = false,
		part = nil, line = nil, tip = Vector3.zero, blade = UP, long = 6,
		comers = {}, leaving = {}, pool = {},
		count = nil, need = 3, armed = false, armedAt = 0, hitAt = 0, power = 0, fill = 0, heat = 0,
		shell = nil, glow = glow, lamp = lamp, glint = T.flashCard(air, 0, Vector3.zero, 1.4, 0.4, 1.6), sparks = sparks, motes = motes,
		cast = nil, castEnd = 0, castFill = 0, rang = true, quiet = false,
		wings = {}, tone = nil, tolled = true,
		beats = 0, early = 0, earlyAt = -10, countAt = -10,
	}
	nests[character] = new
	return new
end

local function newMoth(nest: Nest, size: number, come: any): Moth
	return {
		fly = table.remove(nest.pool) or T.newFly(nest.air, {}), size = size, ph = math.random(),
		p = Vector3.zero, v = Vector3.zAxis, face = Vector3.zAxis, side = Vector3.zAxis, fade = nil, come = come, veil = 0, veiled = -1, crumb = 40,
	}
end
local function retire(nest: Nest, m: Moth)
	local f = m.fly
	T.showFly(f, false)
	T.setRate(f.trail, 0)
	T.setRate(f.crumbs[1], 0)
	T.setRate(f.crumbs[2], 0)
	table.insert(nest.pool, f)
end
local function scatter(nest: Nest, now: number) -- 꺼짐: 날아오던 나비는 흩어지고 빛은 스르르
	for _, m in nest.comers do
		if now <= m.come.t0 then -- 아직 생겨나지 않은 나비
			retire(nest, m)
		else
			m.fade = now
			m.v = m.v * 0.35 + V((math.random() - 0.5) * 3, 1.6 + math.random(), (math.random() - 0.5) * 3)
			table.insert(nest.leaving, m)
		end
	end
	table.clear(nest.comers)
	for _, s in nest.wings do
		hush(s)
	end
	table.clear(nest.wings)
	hush(nest.tone)
	nest.tone, nest.tolled = nil, true
	nest.armed = false
	nest.castEnd = min(nest.castEnd, now)
end

---------------------------------------------------------------- 칼

-- 무기 전체를 덮는 빛 껍질: 같은 메시를 조금 키워 Neon 으로. 무기를 바꾸면 새로 만듦
local function newShell(nest: Nest, part: BasePart?)
	if nest.shell then
		nest.shell:Destroy()
		nest.shell = nil
	end
	if part and part:IsA("MeshPart") then
		local shell = part:Clone()
		shell:ClearAllChildren()
		shell.Name = "Glow"
		shell.TextureID, shell.Material, shell.Transparency, shell.Color = "", Enum.Material.Neon, 1, BLUE
		shell.Size = part.Size + V(0.03, 0.03, 0.03)
		T.Kit.decor(shell)
		shell.Parent = nest.folder
		nest.shell = shell
	end
end

-- 손에 든 칼을 찾아 칼끝·방향·길이를 적어 둠. 안 보이면 false
local function findBlade(nest: Nest): boolean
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
		if part ~= nest.part then
			nest.part = part
			newShell(nest, part)
		end
		local a, b = weapon and weapon:FindFirstChild("TrailBase", true), weapon and weapon:FindFirstChild("TrailTip", true)
		nest.line = if a and b and a:IsA("Attachment") and b:IsA("Attachment") then { a, b } else nil
	end
	local line = nest.line
	if not part or not line or not hand or not hand:IsA("BasePart") then
		return false
	end
	-- 검흔이 쓰는 칼날 표시점. 모델 가운데는 손잡이 고리 때문에 칼날에서 비켜 있음
	local base, top = line[1].WorldPosition, line[2].WorldPosition
	nest.blade = (top - base).Unit
	nest.tip = top + nest.blade * 0.2 - nest.origin
	nest.long = (top - hand.Position).Magnitude + 0.2
	return true
end
local function onBlade(nest: Nest, along: number): Vector3 -- 0 = 손, 1 = 칼끝
	return nest.tip - nest.blade * (nest.long * (1 - along))
end
local function spray(nest: Nest, n: number) -- 칼날을 따라 가루가 튐
	for i, sp in nest.sparks do
		sp.at.Position = onBlade(nest, 0.24 * i)
		sp.e:Emit(n)
	end
end

---------------------------------------------------------------- 그리기

-- 나비 한 마리 놓기. s = 크기, c = 흩어진 정도(0~1)
local function draw(m: Moth, s: number, glow: number, trail: number, c: number, show: boolean)
	local f, d = m.fly, m.face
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
	local crumb = if show and c > 0 and c < 0.95 then m.crumb else 0
	if c > 0 then -- 흩어지는 가장자리를 따라 가루가 돋음
		local k = 1 - 0.85 * c
		local out, up, y = shape[3] * k * s, shape[4] * k * s, Y * (sin(c * 23) * 1.5 * s * k)
		f.tips[1].Position, f.tips[2].Position = m.p + X * out + Z * up + y, m.p - X * out + Z * up - y
	end
	T.setRate(f.crumbs[1], crumb)
	T.setRate(f.crumbs[2], crumb)
end

-- 켤 때: 허공에서 생겨나 살랑거리다가 칼날에 내려앉아 스며듦
local function stepMoths(nest: Nest, now: number, dt: number, dust: number, show: boolean)
	for i = #nest.leaving, 1, -1 do
		local m = nest.leaving[i]
		local c = (now - (m.fade :: number)) / FADE
		m.v = m.v * exp(-2.2 * dt) + V(0, 1.2 * dt, 0)
		m.p += m.v * dt
		m.ph += 3 * dt
		m.face = m.face:Lerp(m.v, 1 - exp(-6 * dt))
		m.veil, m.crumb = max(m.veil - 2 * dt, 0.6 * c ^ 2), 90
		draw(m, m.size, T.WING_GLOW, 20 * dust, clamp(c, 0.05, 1), show and c < 1)
		if c >= 1 then
			table.remove(nest.leaving, i)
			retire(nest, m)
		end
	end
	for i = #nest.comers, 1, -1 do
		local m = nest.comers[i]
		local c = m.come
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
		local p = V(0, c.y, 0):Lerp(onBlade(nest, c.at), e) + V(cos(a), 0, -sin(a)) * (c.r * (1 - e) + 0.16 * sway * sin(0.9 * w + 5 * c.at))
			+ V(0, sway * (0.2 * sin(1.25 * w + 9 * c.at) + 0.09 * sin(2.7 * w)), 0)
		local v = if m.p == Vector3.zero or dt <= 0 then V(-sin(a), 0.2, -cos(a)) * 2 else (p - m.p) / dt
		if m.p == Vector3.zero then
			m.face = v
			local wing = say(nest, SOUNDS.fly, 1, 0.9 + 0.22 * math.random())
			if wing then
				table.insert(nest.wings, wing)
			end
		end
		m.v, m.p = v, p
		m.face = m.face:Lerp(v, 1 - exp(-9 * dt))
		m.ph += (2.7 + 0.16 * min(v.Magnitude, 12)) * dt
		local form, melt = 1 - clamp(t / FORM, 0, 1), clamp((u - 0.86) / 0.14, 0, 1)
		m.veil = max(0.85 * form, 0.6 * melt)
		draw(m, m.size * (1 - 0.6 * form * form) * (1 - 0.5 * melt), T.WING_GLOW * (1 + 0.5 * melt), 16 * dust, max(form, 0.9 * melt), show)
		if u >= 1 then
			table.remove(nest.comers, i)
			if show then
				m.fly.trail:Emit(floor(7 * dust))
			end
			nest.cast = min((nest.cast or 0) + 1, 99)
			if not nest.quiet then
				say(nest, SOUNDS.soak, 0.4 + 0.6 * c.rank, pitchAt(0.2 + 0.8 * c.rank)) -- 차례로 높아지고 커짐
			end
			retire(nest, m)
		end
	end
end

-- 무기의 빛: 켤 때 스민 만큼, 그 뒤로는 맞힌 만큼
local function stepGlow(nest: Nest, now: number, dt: number, dust: number, show: boolean)
	-- 켤 때: 나비가 스밀 때마다 차오르고, 다 스미면 칼끝에서 번쩍인 뒤 가라앉음
	local castLit, after = 0, now - nest.castEnd
	if nest.cast then
		if after < 0.7 then
			local fill = min(nest.cast / (CAST_FLIES[gradeOf(nest.character)] or 4), 1)
			nest.castFill += (fill - nest.castFill) * (1 - exp(-6 * dt)) -- 한 마리 스밀 때마다 부드럽게
			castLit = nest.castFill * (if after < 0 then 0.6 else 0.6 + 0.75 * exp(-((after - 0.1) / 0.13) ^ 2)) * clamp((0.7 - after) / 0.3, 0, 1)
		else
			nest.cast = nil
		end
	end

	-- 맞힌 만큼
	local n, armed = nest.count, nest.armed
	local f = if n then min(n / max(nest.need - 1, 1), 1) else 0
	local goal = if not n then 0 elseif armed then FULL elseif n == 0 then IDLE else LOW + (HIGH - LOW) * f
	nest.power += (goal - nest.power) * (1 - exp(-(if goal > nest.power then 22 else 7) * dt))
	nest.fill += (f - nest.fill) * (1 - exp(-14 * dt))
	nest.heat += ((if armed then 1 else 0) - nest.heat) * (1 - exp(-(if armed then 20 else 10) * dt))
	local since = now - nest.armedAt
	local beat = if armed then beatAt(since) else 0
	if armed then
		local k = floor((since + BEAT_LEAD) / BEAT)
		if k >= nest.beats then
			nest.beats = k + 1
			if (since + BEAT_LEAD) % BEAT < 0.15 then
				nest.tone = say(nest, SOUNDS.beat, max(0.45, 1 - 0.14 * k), 1)
			end
		end
	end
	local pop = if n and (n > 0 or now - nest.earlyAt < 1) then POP * exp(-(now - nest.hitAt) / 0.11) else 0
	local lit = max(nest.power * (1 - 0.22 * nest.heat) + pop * (1 - 0.5 * nest.heat) + 0.3 * beat, castLit)
	local on = lit > 0.02 and show
	local tint = BLUE:Lerp(WHITE, clamp(nest.heat + 0.25 * pop, 0, 1))

	local shell, part = nest.shell, nest.part
	if shell and part then
		if on then
			shell.CFrame, shell.Color = part.CFrame, tint
			shell.LocalTransparencyModifier = part.LocalTransparencyModifier -- 1인칭으로 당기면 무기와 함께 흐려짐
		end
		shell.Transparency = if on then 1 - clamp(0.9 * lit, 0, 0.95) else 1
	end
	local glow = nest.glow
	if on then
		local up = max(nest.fill, if castLit > 0 then 1 else 0) -- 빛이 손잡이에서 여기까지 참
		local from, to = glow.Attachment0 :: Attachment, glow.Attachment1 :: Attachment
		from.Position, to.Position = onBlade(nest, 0.05), onBlade(nest, 0.35 + 0.77 * up)
		local wide = 1 - 0.45 * nest.heat -- 다 차면 번지지 않고 칼 모양대로 하얗게
		glow.Width0, glow.Width1 = (0.35 + 1.5 * lit) * wide, (0.3 + 1.05 * lit) * wide
		glow.Color = ColorSequence.new(tint)
		glow.Transparency = NumberSequence.new(1 - clamp(0.8 * lit, 0, 0.95))
	end
	if glow.Enabled ~= on then
		glow.Enabled = on
	end
	nest.lamp.Enabled = on
	nest.lamp.Brightness, nest.lamp.Range = 2.4 * lit * (1 - 0.45 * nest.heat), 11 + 2 * nest.heat
	for i, mo in nest.motes do
		mo.at.Position = onBlade(nest, 0.2 * i + 0.1)
		T.setRate(mo.e, if show and n and n > 0 and i <= 4 * nest.fill + 0.5 then floor((if armed then 9 else 1 + 3 * f) * dust + 0.5) else 0)
	end

	if not nest.tolled and nest.cast and after >= 0 then
		nest.tolled = true
		say(nest, SOUNDS.ring, 1, 1)
	end
	if not nest.rang and nest.cast and after >= 0 then -- 다 스민 순간 한 번
		nest.rang = true
		if show then
			spray(nest, floor(11 * dust))
		end
	end
	-- 칼끝 번쩍임: 다 스민 순간 / 다 찬 순간 크게 한 번, 그 뒤로 두근거릴 때마다 작게
	local k, size = -1, 1.4
	if armed and since >= 0 then
		if since < 0.15 then
			k, size = since / 0.15, 1.7
		else
			k, size = ((since - 0.02) % BEAT) / 0.12, 0.7
		end
	elseif nest.cast and not nest.quiet then
		k = after / 0.14
	end
	nest.glint.size = size
	T.drawFlash(nest.glint, if show then k else -1, nest.origin + onBlade(nest, 0.98))
	if on then
		nest.last = now
	end
end

---------------------------------------------------------------- 매 장

local function step(nest: Nest, now: number, dt: number, camera: Camera)
	local character = nest.character
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") and not nest.gone then
		nest.origin = root.Position
	end
	nest.air.CFrame = CFrame.new(nest.origin)
	local held = not nest.gone and findBlade(nest)
	if not held and #nest.comers > 0 then
		scatter(nest, now) -- 무기가 없어짐
	end
	local show = (camera.CFrame.Position - nest.origin).Magnitude < FAR and T.ready(T.IMG.wingA)
		and (character == me.Character or not character:GetAttribute("Stealthed")) -- 은신한 남의 자리를 빛으로 들키지 않게
	local dust = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then 0.45 else 1
	stepMoths(nest, now, dt, dust, show)
	stepGlow(nest, now, dt, dust, show and held)
	if #nest.leaving + #nest.comers > 0 or nest.count or nest.cast then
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
	local now = os.clock()
	local n = CAST_FLIES[gradeOf(character)] or 4
	local turn = math.random() * 2 * pi
	for i = 1, n do
		local q = if i == n then 1 elseif i == 1 then 0 else (i - 1 + 0.5 * (math.random() - 0.5)) / (n - 1)
		table.insert(nest.comers, newMoth(nest, 0.24 + 0.1 * math.random() ^ 1.4, { -- 하나씩 차례로 생겨남. 이웃한 차례는 서로 먼 쪽에서
			t0 = now + (CAST_TIME - CAST_LIFE) * q, life = CAST_LIFE,
			r = 2.5 + 1.3 * math.random(), a = turn + 2.39996 * i, y = -0.9 + 3.1 * ((i * 0.618) % 1), sweep = 1.1 + 0.8 * math.random(),
			at = 0.25 + 0.65 * ((i * 0.382) % 1), rank = (i - 1) / max(n - 1, 1),
		}))
	end
	nest.cast, nest.castEnd, nest.castFill, nest.rang, nest.quiet = 0, now + CAST_TIME, 0, false, false
	table.clear(nest.wings) -- 앞서 켠 것은 벌써 끝난 소리
	nest.tolled = false
end

-- 터짐 신호가 옴: 칼의 빛이 한꺼번에 빠져나감
function Swarm.burst(character: Instance?)
	local nest = character and nests[character]
	if not nest then
		return
	end
	if os.clock() < nest.castEnd then -- 모여드는 도중에 벌써 터졌으면 마무리 번쩍임은 안 함
		nest.rang, nest.quiet, nest.tolled = true, true, true
	end
	hush(nest.tone) -- 터지는 소리에 자리를 내줌
	nest.tone = nil
	if nest.power > 0.5 and findBlade(nest) then
		spray(nest, 9)
	end
	nest.power, nest.fill, nest.heat, nest.armed = 0, 0, 0, false
	nest.early, nest.earlyAt = 0, -10
	if nest.count then -- 횟수(속성)가 신호보다 늦게 와도 한 장 다시 켜지지 않게
		nest.count = 0
	end
end

-- 레이피어를 듦: 켤 때 끊기지 않게 나비를 미리 만들어 둠
function Swarm.warm(character: Instance?, grade: string?)
	if character and character:IsA("Model") and character.Parent then
		local nest = nestOf(character)
		for _ = #nest.pool + 1, CAST_FLIES[grade or "Uncommon"] or 4 do
			table.insert(nest.pool, T.newFly(nest.air, {}))
		end
	end
end

---------------------------------------------------------------- 지켜보기

-- 한 대 맞힘: 칼이 번쩍이고 '톡'. n = 몇 번째
local function strike(nest: Nest, n: number, now: number)
	nest.hitAt = now
	local f = min(n / max(nest.need - 1, 1), 1)
	say(nest, SOUNDS.hit, 0.62 + 0.38 * f, pitchAt(f))
end

-- 내 칼이 닿은 바로 그 순간 (타격음과 같은 때). 서버 횟수는 다녀오는 만큼 늦게 와서, 기다리면 타격음과 따로 들림
local function onTouch(character: Model)
	local nest = nests[character]
	local count = nest and nest.count
	if not nest or not count then
		return
	end
	local now = os.clock()
	if now - nest.countAt < 0.25 then -- 이번 대의 서버 횟수가 먼저 와서 벌써 냄
		return
	end
	local n = (if now - nest.earlyAt < 1 then max(count, nest.early) else count) + 1
	if n < nest.need then -- 마지막 한 대는 터지는 소리가 맡음
		nest.early, nest.earlyAt = n, now
		strike(nest, n, now)
	end
end

local function onCount(character: Model, late: boolean?) -- late = 쌓이는 것을 못 보고 나중에 봄 (번쩍임 없이)
	local n = character:GetAttribute(COUNT)
	local now = os.clock()
	if type(n) ~= "number" then
		local nest = nests[character]
		if nest then
			nest.count = nil
			scatter(nest, now)
		end
		return
	end
	local nest = nestOf(character)
	nest.need = (WeaponSkill.atGrade((Skills :: any)[SKILL], gradeOf(character)) :: any).burstHits or 3
	local armed = n > 0 and n >= nest.need - 1
	if n > (nest.count or 0) and not late then
		if now - nest.earlyAt >= 1 or nest.early < n then -- 닿는 순간에 벌써 냈으면 또 내지 않음
			strike(nest, n, now)
			nest.countAt = now
		end
	end
	if armed and not nest.armed then
		nest.armedAt = if late then now - 10 else now
		nest.beats = 0
		if not late then
			nest.beats = 1
			nest.tone = say(nest, SOUNDS.beat, 1, 1, 0.035) -- 첫 번은 미리 틀 수 없으니 바로 틀고 부풀어 오르는 앞을 조금 건너뜀
		end
	end
	if n == 0 and nest.armed then -- 다 찼다가 터짐: 신호가 조금 늦게 와도 빛은 여기서 빠짐
		Swarm.burst(character)
	end
	nest.count, nest.armed = n, armed
end

local function watch(character: Model)
	character:GetAttributeChangedSignal(COUNT):Connect(function()
		onCount(character)
	end)
	if character == me.Character then
		character:GetAttributeChangedSignal(TOUCH):Connect(function()
			onTouch(character)
		end)
	end
	if character:GetAttribute(COUNT) ~= nil then -- 이미 켜 둔 사람이 있는 서버에 들어옴
		onCount(character, true)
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
	T.Kit.preloadSounds(SOUNDS)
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
				nests[character] = nil
				nest.folder:Destroy()
			elseif now - nest.last < 2 or nest.count or #nest.comers > 0 then
				step(nest, now, dt, camera)
			end
		end
	end)
end

return Swarm
