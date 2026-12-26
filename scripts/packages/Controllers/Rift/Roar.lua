--!nonstrict
-- 보스 등장 "차원 균열" ③ 포효의 힘 + 온통 빨간 색 고치기 (2026-12-26). Rift 본체가 new(ctx) 로 부른다.
-- 연결 약속: 저장소 docs/handoff/보스연출_나눠하기.md / 확인한 원인·수치: docs/handoff/보스연출_3_포효색.md
-- 색: 빨강은 세 가지가 겹친 것 → 연출 동안만 줄임 (싸움 중 모습은 그대로, cleanup 에서 되돌림)
--   1) 균열 빛 RiftLight(범위 50)이 땅과 몸 전체  2) 보스 몸의 PointLight 6개가 가슴·머리 둘레  3) 분홍·하늘 네온 잔상(DimensionFx)이 재질을 덮음
--   몸의 빛은 BossGlowController 가 Brightness·Range 를 매 프레임 다시 써서 Color 로 줄인다
-- 포효: 동작은 그대로 두고 관절 C0 에 덧댐 (얼굴을 카메라 쪽으로, 몸을 두 번 내밀며 떪) + 충격파·땅 먼지·파편·흔들림

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local IMG = require(ReplicatedStorage.Shared.Config.BossEventConfig).IMAGES
local SheetWall = require(script.Parent.SheetWall)

-- 먼지 벽 (2026-12-26, 저장소 scripts/vfx_boss_roar.py 3D 유체 시뮬레이션). 두 번 내지르는 것(0초·SURGE)까지 한 장면이라 이음매가 없음
--   카메라가 낮아 바닥 고리는 안 보였음 → 충격파가 땅을 훑으며 먼지를 말아 올리는 모습을 세운 판에 통째로 재생
local WALL = SheetWall.ROAR
local WALL_TIME = 1.7 -- 시뮬레이션 길이 (바꾸면 SURGE 와 어긋남)
-- 겹 (모두 카메라 쪽을 봄). back = 보스에서 카메라 반대쪽으로 스터드
local WALL_LAYERS = {
	{ back = 21, size = Vector2.new(116, 58), alpha = 1, delay = 0 }, -- 큰 벽: 비스듬히 선 균열 판(끝이 뒤로 19)보다 뒤
	{ back = -8, size = Vector2.new(62, 13), alpha = 0.8, delay = 0.05, flip = true }, -- 발 앞을 훑고 지나가는 낮은 먼지 (납작하게, 다리만 스침)
}
local WALL_COLOR = Color3.fromRGB(196, 203, 210) -- 밤의 주황빛을 받아 살구색으로 뜨지 않게

local BODY_LIGHT = 0.3 -- 몸의 빛 색 배율
local FACE_LIGHT = 0.7 -- 얼굴 빛은 조금만 줄임
local RIFT_COLOR = Color3.fromRGB(88, 34, 22) -- 틈이 열린 뒤 균열 빛 (붉은 기만 남김)
local RIFT_BURST_COLOR = Color3.fromRGB(120, 66, 44) -- 터지는 순간의 빛
local RIFT_RANGE = 34
local KEY_BRIGHTNESS = 0.9 -- 재질을 읽히게 하는 중립색 빛
-- 카메라가 멀리 건너뛰면 그 자리의 PointLight·SpotLight 가 연출이 끝나도록 안 그려져 보스가 까맣게 나옴 (상가 1,400 스터드에서 매번, 70 스터드에서는 정상. 2026-12-26)
-- → 멀 때만 주변광을 올림 (바로 적용되고 재질도 읽힘). 보스가 나올 때 서서히 올리고 암전 뒤에서 되돌림
local FAR_JUMP = 350
local FAR_AMBIENT, FAR_OUTDOOR = Color3.fromRGB(130, 112, 94), Color3.fromRGB(210, 182, 150)
local FAR_TIME = 2 -- 올리는 데 걸리는 초

local AIM = 0.85 -- 얼굴을 카메라로 돌리는 정도 (남는 만큼 원래 젖힘·떨림)
local AIM_MAX = math.rad(62)
local HOLD = 1.15 -- 마커 뒤 이만큼 버티고 동작의 숨 고르기로 넘김
local SURGE = 0.62 -- 두 번째로 내지르는 때 (마커 뒤 초)

local Roar = {}
Roar.__index = Roar

local function create(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		inst[k] = v
	end
	inst.Parent = parent
	return inst
end

local function ns(points): NumberSequence
	local kps = {}
	for _, p in points do
		table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	return NumberSequence.new(kps)
end

local function smooth(a: number, b: number, x: number): number
	local k = math.clamp((x - a) / (b - a), 0, 1)
	return k * k * (3 - 2 * k)
end

local function scaled(c: Color3, k: number): Color3
	return Color3.new(c.R * k, c.G * k, c.B * k)
end

local function holder(name: string, cf: CFrame, size: Vector3, parent: Instance): BasePart
	return create("Part", {
		Name = name,
		Size = size,
		CFrame = cf,
		Transparency = 1,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
	}, parent)
end

function Roar.new(ctx)
	local self = setmetatable({ ctx = ctx, lights = {}, joints = {}, chips = {} }, Roar)

	-- 그림 미리 받기: 화면에 실제로 그려져야 불러와지므로 거의 투명하게 띄워 둠 (첫 실행에 비어 보이지 않게)
	for i, id in { WALL[1], WALL[2], WALL[3], WALL[4], IMG.glow } do
		create("ImageLabel", {
			Name = "RoarPreload" .. i,
			Size = UDim2.fromOffset(4, 4),
			Position = UDim2.fromOffset(i * 6, 2),
			BackgroundTransparency = 1,
			ImageTransparency = 0.98,
			Image = id,
		}, ctx.lb.gui)
	end

	-- 균열 빛: 땅·풀이 통째로 빨개지던 원인. 터질 때(밝기 7)도 붉은 단색이 되지 않게 처음부터 옅은 색으로.
	-- 이 빛이 실행마다 늦게 그려져 색이 갑자기 바뀌어 보였음 → 그림자 끔 (늦는 까닭은 추측)
	local light = ctx.rift and ctx.rift.light
	if light then
		light.Color = RIFT_BURST_COLOR
		light.Shadows = false
	end

	self.conn = RunService.RenderStepped:Connect(function(dt)
		self:grade(dt)
	end)
	return self
end

---------------------------------------------------------------- 색

function Roar:grade(dt: number)
	local ctx = self.ctx
	local rift = ctx.rift
	-- 균열 빛: 터지는 순간의 번쩍임은 두고, 잦아드는 동안 붉은 기를 뺌 (균열은 연출 뒤 없어지므로 되돌리지 않음)
	if rift and rift.light and rift.light.Parent and rift.open >= 1 and rift.fb and (rift.fb.mode == "loop" or self.riftK) then
		self.riftFrom = self.riftFrom or { color = rift.light.Color, range = rift.light.Range }
		self.riftK = math.min(1, (self.riftK or 0) + dt / 0.8)
		rift.light.Color = self.riftFrom.color:Lerp(RIFT_COLOR, self.riftK)
		rift.light.Range = self.riftFrom.range + (RIFT_RANGE - self.riftFrom.range) * self.riftK
	end
	local model = ctx.model
	if model and model.Parent and not self.left then
		self:fill(dt)
	end
	if not model or not model.Parent or self.graded then
		return
	end
	self.graded = true
	for _, d in model:GetDescendants() do
		if d:IsA("Light") and d:GetAttribute("RageGlow") == true then
			local face = d:FindFirstAncestor("Head__GlowRed") ~= nil
			table.insert(self.lights, { inst = d, color = d.Color })
			d.Color = scaled(d.Color, if face then FACE_LIGHT else BODY_LIGHT)
		end
	end
	-- 앞 위에서 비추는 중립색 빛: 셔터·녹 재질이 읽히게
	local F, L, R, U = ctx.F, ctx.L, ctx.R, ctx.U
	local from = F + L * 30 - R * 14 + U * 22
	local p = holder("RoarKey", CFrame.lookAt(from, F + U * 11), Vector3.new(0.2, 0.2, 0.2), ctx.temp)
	self.key = create("SpotLight", { Color = Color3.fromRGB(255, 240, 222), Face = Enum.NormalId.Front, Angle = 50, Range = 58, Brightness = KEY_BRIGHTNESS, Shadows = false }, p)
end

-- 멀리서 보는 플레이어: 주변광으로 몸을 밝힘
function Roar:fill(dt: number)
	local ctx = self.ctx
	local amb = self.amb
	if not amb then
		if (ctx.savedCf.Position - ctx.F).Magnitude < FAR_JUMP then
			self.left = true
			return
		end
		amb = { k = 0, Ambient = Lighting.Ambient, OutdoorAmbient = Lighting.OutdoorAmbient }
		self.amb = amb
	end
	if amb.k < 1 then
		amb.k = math.min(1, amb.k + dt / FAR_TIME)
		local k = smooth(0, 1, amb.k)
		Lighting.Ambient = amb.Ambient:Lerp(FAR_AMBIENT, k)
		Lighting.OutdoorAmbient = amb.OutdoorAmbient:Lerp(FAR_OUTDOOR, k)
	end
end

-- 암전 뒤(또는 정리할 때) 주변광 되돌리기
function Roar:leave()
	self.left = true
	if self.amb then
		Lighting.Ambient, Lighting.OutdoorAmbient = self.amb.Ambient, self.amb.OutdoorAmbient
		self.amb = nil
	end
end

---------------------------------------------------------------- 자세

function Roar:grabJoints()
	local model = self.ctx.model
	if not model then
		return
	end
	for _, d in model:GetDescendants() do
		if d:IsA("Motor6D") and (d.Name == "Neck" or d.Name == "Waist" or d.Name == "LeftShoulder" or d.Name == "RightShoulder") then
			self.joints[d.Name] = { inst = d, base = d.C0 }
		end
	end
end

function Roar:releaseJoints()
	for _, j in self.joints do
		if j.inst.Parent then
			j.inst.C0 = j.base
		end
	end
end

-- u = 마커 뒤 초, w = 덧대는 세기 0~1
function Roar:pose(now: number, u: number, w: number)
	-- 숨을 터뜨리며 앞으로 내밀고(0.35), 한 번 뒤로 모았다 더 세게 내지름(SURGE)
	local push = 13 * smooth(0.06, 0.34, u) - 19 * smooth(0.38, SURGE - 0.06, u) + 32 * smooth(SURGE - 0.04, SURGE + 0.12, u)
	local buzz = 1 + 0.8 * math.exp(-math.abs(u - SURGE) * 6)
	local j = self.joints
	if j.Waist then
		j.Waist.inst.C0 = j.Waist.base
			* CFrame.Angles(math.rad((-push + math.noise(now * 17, 4) * 2.4 * buzz) * w), math.rad(math.sin(u * 7) * 4 * w), math.rad(math.noise(now * 15, 9) * 2 * buzz * w))
	end
	local spread = 14 * smooth(SURGE - 0.04, SURGE + 0.14, u) - 16 * smooth(0.4, SURGE - 0.06, u) * (1 - smooth(SURGE - 0.04, SURGE + 0.1, u))
	for name, sgn in { LeftShoulder = -1, RightShoulder = 1 } do
		if j[name] then
			j[name].inst.C0 = j[name].base
				* CFrame.Angles(math.rad((push * 0.8 + math.noise(now * 16, sgn * 3) * 5 * buzz) * w), 0, math.rad(sgn * spread * w))
		end
	end
	-- 얼굴: 지금 동작에서 보는 쪽을 카메라 쪽으로 최단으로 돌림 + 좌우로 턺
	local neck = j.Neck
	local torso = neck and neck.inst.Part0
	if torso then
		local tr = neck.inst.Transform
		local joint = torso.CFrame * neck.base * tr
		local look = joint.LookVector
		local want = (self.ctx.camera.CFrame.Position - joint.Position).Unit
		local axis = look:Cross(want)
		local turn = CFrame.identity
		if axis.Magnitude > 1e-3 then
			turn = CFrame.fromAxisAngle(axis.Unit, math.min(math.acos(math.clamp(look:Dot(want), -1, 1)) * AIM, AIM_MAX) * w)
		end
		local shake = CFrame.Angles(math.rad(math.noise(now * 19, 6) * 5 * buzz * w), math.rad(math.sin(u * 31) * 5 * buzz * w), math.rad(math.sin(u * 23) * 6 * buzz * w))
		local goal = turn * joint.Rotation * shake
		neck.inst.C0 = CFrame.new(neck.base.Position) * (torso.CFrame.Rotation:Inverse() * goal * tr.Rotation:Inverse())
	end
end

---------------------------------------------------------------- 충격파·먼지·파편

function Roar:buildWall()
	local ctx = self.ctx
	local cam = ctx.camera.CFrame.Position - ctx.F
	local toCam = Vector3.new(cam.X, 0, cam.Z).Unit
	-- 그림 속 주황빛은 왼쪽 = 균열이 보이는 쪽. 균열이 화면 오른쪽이면 좌우로 뒤집음
	local riftRight = (ctx.C - ctx.F):Dot(ctx.camera.CFrame.RightVector) > 0
	self.wall = {}
	for _, info in WALL_LAYERS do
		table.insert(self.wall, SheetWall.new({
			ids = WALL,
			parent = ctx.temp,
			at = ctx.F - toCam * info.back,
			facing = toCam,
			size = info.size,
			time = WALL_TIME,
			alpha = info.alpha,
			delay = info.delay,
			color = WALL_COLOR,
			flip = riftRight ~= (info.flip == true),
		}))
	end
end

function Roar:updateWall(u: number)
	for _, layer in self.wall or {} do
		layer:update(u)
	end
end

-- 발밑에서 튀어 오르는 쇳조각 (셔터가 터질 때 쓴 조각 메시)
function Roar:throwChips(count: number)
	local ctx = self.ctx
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local vfx = assets and assets:FindFirstChild("Vfx")
	local src = vfx and vfx:FindFirstChild("ShutterShards")
	if not src then
		return
	end
	for i = 1, count do
		local t = src:FindFirstChild(({ "Scrap1", "Scrap2", "Scrap3", "Bolt" })[i % 4 + 1])
		if t then
			local ang = math.random() * math.pi * 2
			local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
			local p = t:Clone()
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Material = Enum.Material.CorrodedMetal
			p.MaterialVariant = "Shop_Shutter_GreyRust" .. math.random(1, 3)
			p.Color = Color3.fromRGB(140, 134, 126)
			p.Transparency = 0
			p.Size = t.Size * (0.5 + math.random() * 0.6)
			p.CFrame = CFrame.new(ctx.F + dir * (5 + math.random() * 7) + ctx.U * 0.3)
			p.Parent = ctx.temp
			table.insert(self.chips, {
				part = p,
				vel = dir * (10 + math.random() * 22) + ctx.U * (22 + math.random() * 26),
				spin = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 24,
			})
		end
	end
end

-- 얼굴에서 카메라 쪽으로 뿜어지는 바람 줄기 (유리 공 일그러짐은 뒤의 균열 그림을 지워서 안 씀)
function Roar:breath(count: number)
	local ctx = self.ctx
	local head = ctx.model and ctx.model:FindFirstChild("Head")
	local at = if head then head.Position else ctx.F + ctx.U * 16
	local e = create("ParticleEmitter", {
		Texture = IMG.glow,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Color = ColorSequence.new(Color3.fromRGB(255, 236, 214)),
		LightEmission = 0.6,
		LightInfluence = 0,
		Size = ns({ { 0, 0.3 }, { 0.3, 0.8 }, { 1, 0.2 } }),
		Squash = ns({ { 0, 3 }, { 1, 3 } }),
		Transparency = ns({ { 0, 0.4 }, { 0.6, 0.6 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.25, 0.5),
		Speed = NumberRange.new(50, 120),
		Drag = 1,
		SpreadAngle = Vector2.new(65, 65),
		EmissionDirection = Enum.NormalId.Front,
		Rate = 0,
	}, holder("RoarBreath", CFrame.lookAt(at, ctx.camera.CFrame.Position) * CFrame.new(0, 0, -2), Vector3.new(0.2, 0.2, 0.2), ctx.temp))
	e:Emit(count)
end

function Roar:updateFx(dt: number)
	local floor = self.ctx.F.Y + 0.25
	for _, c in self.chips do
		if not c.rest then
			c.vel -= Vector3.new(0, 95 * dt, 0)
			local pos = c.part.Position + c.vel * dt
			if pos.Y < floor and c.vel.Y < 0 then
				pos = Vector3.new(pos.X, floor, pos.Z)
				c.vel = Vector3.new(c.vel.X * 0.45, -c.vel.Y * 0.28, c.vel.Z * 0.45)
				c.spin *= 0.5
				c.rest = c.vel.Magnitude < 4
			end
			c.part.CFrame = CFrame.new(pos) * CFrame.Angles(c.spin.X * dt, c.spin.Y * dt, c.spin.Z * dt) * c.part.CFrame.Rotation
		end
	end
end

---------------------------------------------------------------- 본체가 부르는 것

function Roar:start(now: number)
	self.startAt = now
	self:grabJoints()
end

function Roar:marker(now: number)
	if self.markAt then
		return
	end
	self.markAt = now
	local ctx = self.ctx
	ctx.shake(1)
	ctx.fovPunch(-9)
	self:buildWall()
	self:throwChips(14)
	self:breath(46)
end

function Roar:step(now: number, dt: number)
	local ctx = self.ctx
	local model = ctx.model
	-- 잔상(분홍·하늘 네온)이 재질을 덮으므로 HERO 샷 동안 치움
	if model and model.Parent and model:GetAttribute("FxHidden") ~= true then
		model:SetAttribute("FxHidden", true)
	end
	self:updateFx(dt)
	if self.startAt and not self.markAt and now - self.startAt > 1.3 then
		self:marker(now) -- 마커가 없는 동작
	end
	if not self.markAt then
		return
	end
	local u = now - self.markAt
	self:updateWall(u)
	if u >= SURGE and not self.surged then
		self.surged = true
		ctx.shake(0.95)
		ctx.fovPunch(-5)
		self:throwChips(6)
		self:breath(30)
	elseif u < HOLD then
		ctx.shake(0.62) -- 울부짖는 동안 계속 떨림
	end
	local w = smooth(0, 0.14, u) * (1 - smooth(HOLD, HOLD + 0.4, u))
	if w > 0 then
		self:pose(now, u, w)
	elseif u > HOLD then
		self:releaseJoints()
	end
end

function Roar:cleanup()
	if self.conn then
		self.conn:Disconnect()
		self.conn = nil
	end
	self:leave()
	self:releaseJoints()
	for _, l in self.lights do
		if l.inst.Parent then
			l.inst.Color = l.color
		end
	end
	table.clear(self.lights)
	table.clear(self.joints)
	self.wall = nil
	table.clear(self.chips)
	local model = self.ctx.model
	if model and model.Parent then
		model:SetAttribute("FxHidden", nil)
	end
end

return Roar
