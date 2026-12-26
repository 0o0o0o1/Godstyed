--!nonstrict
-- 보스 "차원 균열" 등장 동작 (2026-12-26). 부르는 곳: BossEventController.Rift 본체 (약속: 저장소 docs/handoff/보스연출_나눠하기.md)
-- 흐름 (RISE 부터 초): 틈 안에 검은 윤곽이 통째로 서 있음 → 두 손으로 틈을 벌림(PRY) → 세 걸음 걸어 나오며 제 색 → 발을 모으며 정확히 finalPivot
-- 걸음: 나아간 거리 = 디딘 발이 몸 기준으로 뒤로 간 거리 (걷기 동작에서 잰 표). 시각표를 끝에서 거꾸로 맞춰 출발 자리를 정하므로 발이 미끄러지지 않고 끝도 정확함
-- 윤곽: 균열 그림은 불투명이라 뒤에 선 보스가 안 보임 → 보스가 나오는 동안만 그림 판을 카메라에서 본 모습 그대로(카메라 눈 기준 닮음) 보스 뒤로 밀어 둠
--   → 화면의 틈은 그대로인데 보스는 틈 안에 통째로 보임. 몸이 빠져나오면 판도 저절로 제자리

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local EnemyDatabase = require(ReplicatedStorage.Shared.Data.EnemyDatabase)
local BossEventConfig = require(ReplicatedStorage.Shared.Config.BossEventConfig)

local Walk = {}
Walk.__index = Walk

local BIND = "BossEventWalkSheet"
local PRY = 0.7 -- 틈을 벌리는 시간 (그 뒤 첫 걸음)
local STEP_COLOR = Color3.fromRGB(158, 148, 134) -- 발 먼지
local DUST = "rbxassetid://110038090757806" -- VfxConfig EbDust (흙먼지 4x4 플립북, 흰색)
local SND_STEP = "rbxassetid://9118270361" -- 등장 연출 stomp 와 같은 소리
local SND_ROCK = "rbxassetid://9118617342" -- GroundSlam 바위 충격
local SND_PRY = "rbxassetid://9125870973" -- 등장 연출 burst 와 같은 소리
local DARK = Color3.fromRGB(7, 2, 4)

-- 걷기 동작별 발 표. foot = 발의 앞뒤 자리(몸 기준, + 가 뒤, 크기 1 일 때)를 한 바퀴 동안 같은 간격으로 잰 것. 반대 발은 반 바퀴 뒤
--   contact = 그 발이 땅에 닿는 순간(초), start = 출발 순간(그 발이 몸 아래를 지날 때), idle = 가만히 선 자세의 발 자리
--   gather = 마지막에 딛고 나서 발을 모으기까지(초), back = 몸 뒤쪽 두께(크기 1), reach = 틈을 벌린 손이 가운데에서 떨어진 거리
local GAIT = {
	["94466234391338"] = { -- 셔터 갑각 (오른발)
		len = 2, contact = 0.11, start = 0.42, gather = 0.5, idle = -0.81, back = 3.8, reach = 7.2,
		foot = { -4.21, -3.85, -3.22, -2.35, -1.33, -0.28, 0.70, 1.49, 2.04, 2.32, 2.29, 2.53, 2.64, 2.47, 2.00, 1.29, 0.31, -0.99, -2.43, -3.63 },
	},
	["103038487537875"] = { -- 공장 Foreman (왼발)
		len = 1.444, contact = 0.05, start = 0.42, gather = 0.46, idle = 0, back = 2, reach = 5.4,
		foot = { -1.02, -0.89, -0.74, -0.58, -0.41, -0.25, -0.08, 0.08, 0.24, 0.38, 0.51, 0.63, 0.74, 0.78, 0.61, 0.31, -0.07, -0.46, -0.79, -0.99 },
	},
}

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end

local function smooth(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end

local function make(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		inst[k] = v
	end
	inst.Parent = parent
	return inst
end

task.spawn(function()
	local list = {}
	for _, id in { SND_STEP, SND_ROCK, SND_PRY } do
		table.insert(list, make("Sound", { SoundId = id }))
	end
	table.insert(list, DUST)
	pcall(ContentProvider.PreloadAsync, ContentProvider, list)
end)

-- 한 바퀴 표에서 t 초의 발 자리 (부드럽게 이음)
local function footAt(gait, t: number): number
	local n = #gait.foot
	local f = (t / gait.len * n) % n
	local i = math.floor(f)
	local k = f - i
	local function at(j)
		return gait.foot[j % n + 1]
	end
	local a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
	return b + 0.5 * k * (c - a + k * (2 * a - 5 * b + 4 * c - d + k * (3 * (b - c) + d - a)))
end

-- 걸음 시각표: 시각마다 동작 자리(phase)·동작 세기(w)·끝까지 남은 거리(left), 발 닿는 시각(falls)
local DT = 1 / 240
local function plan(gait, scale: number, total: number)
	local half = gait.len / 2
	local c1 = gait.contact + half -- 첫 발(반대 발)이 닿는 순간
	local c3 = c1 + half * 2
	local stop = c3 + gait.gather
	local walkTime = total - PRY
	-- 처음 0.25초는 힘을 받으며, 마지막 0.2초는 느려지며
	local function rate(t)
		return 0.25 + 0.75 * math.min(smooth(t / 0.25), smooth((walkTime - t) / 0.2))
	end
	local n = math.floor(total / DT + 0.5)
	local sum = 0
	for i = 1, n do
		local t = (i - 0.5) * DT - PRY
		if t > 0 then
			sum += rate(t) * DT
		end
	end
	local speed = (stop - gait.start) / sum
	local phase, weight, dist, falls = {}, {}, {}, {}
	local p, s = gait.start, 0
	local function weightAt(q)
		return math.min(smooth((q - gait.start) / (half * 0.55)), smooth((stop - q) / (gait.gather * 0.95)))
	end
	-- 디딘 발: 0번째 = 표의 발, 그다음부터 번갈아
	local function stanceZ(q, k)
		local w = weightAt(q)
		return (gait.idle * (1 - w) + footAt(gait, q + k * half) * w) * scale
	end
	phase[0], weight[0], dist[0] = p, 0, 0
	for i = 1, n do
		local t = (i - 0.5) * DT - PRY
		local q = if t > 0 then math.min(stop, p + rate(t) * speed * DT) else p
		local k = math.max(0, math.floor((p - gait.contact) / half + 1e-6))
		s += math.max(0, stanceZ(q, k) - stanceZ(p, k))
		local k2 = math.max(0, math.floor((q - gait.contact) / half + 1e-6))
		if k2 > k then
			table.insert(falls, i * DT)
		end
		p = q
		phase[i], weight[i], dist[i] = p, weightAt(p), s
	end
	return { n = n, phase = phase, weight = weight, dist = dist, falls = falls, travel = s, speed = speed }
end
Walk.makePlan = plan -- 시험용
Walk.GAIT = GAIT

local function sample(list, n: number, t: number): number
	local f = math.clamp(t / DT, 0, n)
	local i = math.min(math.floor(f), n - 1)
	return list[i] + (list[i + 1] - list[i]) * (f - i)
end

function Walk.new(ctx)
	local self = setmetatable({ ctx = ctx, parts = {}, iks = {}, done = false }, Walk)
	-- 먼지·소리는 처음부터 만들어 둠 (첫 발에 늦게 뜨지 않게)
	local pad = make("Part", {
		Name = "BossStepDust", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false,
		Transparency = 1, Size = Vector3.new(1, 1, 1), CFrame = CFrame.new(ctx.C - Vector3.new(0, 6, 0)),
	}, ctx.temp)
	self.pad, self.dust = pad, {}
	for i = 1, 8 do
		local a = make("Attachment", { CFrame = CFrame.Angles(0, math.pi * 2 * i / 8, 0) * CFrame.new(0, 0, -1.6) }, pad)
		local e = make("ParticleEmitter", {
			Texture = DUST,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			EmissionDirection = Enum.NormalId.Front,
			SpreadAngle = Vector2.new(16, 8),
			Speed = NumberRange.new(9, 17),
			Drag = 3,
			Acceleration = Vector3.new(0, 2, 0),
			Lifetime = NumberRange.new(0.8, 1.3),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-25, 25),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.8), NumberSequenceKeypoint.new(1, 5.5) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 1) }),
			Color = ColorSequence.new(STEP_COLOR),
			LightInfluence = 0.8,
			LightEmission = 0,
			Rate = 0,
		}, a)
		table.insert(self.dust, e)
	end
	self.dust[1]:Emit(1) -- 땅속에서 한 알: 그림을 미리 받게
	-- 틈 아래에서 흘러나오는 검붉은 안개 (틈 속과 땅이 만나는 선·발밑을 덮어 틈 안에 서 있게 보임)
	local floor = make("Part", {
		Name = "BossRiftMist", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1,
		Size = Vector3.new(12, 0.6, 9), CFrame = CFrame.lookAt(ctx.C - ctx.L * 5 + ctx.U * 1.8, ctx.C + ctx.U * 1.8),
	}, ctx.temp)
	self.mist = make("ParticleEmitter", {
		Texture = BossEventConfig.IMAGES.wisp,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(35, 8),
		Speed = NumberRange.new(1.5, 4),
		Drag = 0.8,
		Lifetime = NumberRange.new(1, 1.7),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-20, 20),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 3.2), NumberSequenceKeypoint.new(1, 6.5) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.35), NumberSequenceKeypoint.new(0.5, 0.5), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(56, 10, 12), Color3.fromRGB(24, 5, 8)),
		LightInfluence = 0,
		LightEmission = 0,
		Rate = 45,
		Enabled = false,
	}, floor)
	-- 컷 1초 전부터 틈 뒤에 깔아 둠 (컷 순간 갑자기 생기지 않게)
	local start = workspace:GetAttribute(BossEventConfig.ATTR.START)
	local now = if type(start) == "number" then workspace:GetServerTimeNow() - start else 0
	task.delay(math.max(0, ctx.T.RISE - 1 - now), function()
		if not self.done and self.mist.Parent then
			self.mist.Enabled = true
		end
	end)
	local function sound(id, volume, speed)
		return make("Sound", { SoundId = id, Volume = volume, PlaybackSpeed = speed }, ctx.lb.gui)
	end
	self.pry = sound(SND_PRY, 0.55, 0.45)
	self.stepSounds = {}
	for i = 1, 3 do
		self.stepSounds[i] = { sound(SND_STEP, 0.75 + 0.1 * i, 0.62 - 0.03 * i), sound(SND_ROCK, 0.35 + 0.08 * i, 0.7) }
	end
	return self
end

function Walk:begin(_now)
	local ctx = self.ctx
	local model = ctx.model
	if not model then
		return
	end
	self.model = model
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = 1
			table.insert(self.parts, p)
		end
	end
	self.shown = false
	local track = ctx.walkTrack
	local id = track and track.Animation and string.match(track.Animation.AnimationId, "%d+")
	local gait = id and GAIT[id]
	local def = EnemyDatabase.get(workspace:GetAttribute(BossEventConfig.ATTR.ID))
	local scale = def and def.scale or 1
	if gait then
		self.plan = plan(gait, scale, ctx.T.RISE_TIME)
		self.travel = self.plan.travel
	else
		self.travel = 18 -- 표가 없는 동작: 고른 속도로 (발은 완전히 맞지 않음)
	end
	self.reach = gait and gait.reach or 6
	self.back = (gait and gait.back or 4) * (if gait then scale else 1) + 1.5
	self.startS = ctx.profile.RIFT_BACK - self.travel -- 균열 판 기준 앞뒤 자리 (- 가 뒤)

	-- 판을 뒤로 밀 수 있는 거리: 균열 뒤에 벽·나무가 있으면 그 앞까지만
	local room = 0
	local need = math.max(0, self.back - self.startS)
	if need > 0 then
		room = need
		for _, y in { 5, 12, 20 } do
			for _, x in { -5, 0, 5 } do
				local from = ctx.C + ctx.U * y + ctx.R * x
				local hit = workspace:Raycast(from, -ctx.L * (need + 1), ctx.params)
				if hit then
					room = math.min(room, math.max(0, hit.Distance - 1))
				end
			end
		end
	end
	self.room = room

	-- 검은 윤곽 (몸 전체에 한 겹, 나오면서 걷힘)
	self.shade = make("Highlight", {
		Name = "BossShade", Adornee = model, FillColor = DARK, FillTransparency = 0.14,
		OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.Occluded,
	}, ctx.temp)

	self.mist.Enabled = true

	-- 두 손으로 틈 가장자리를 잡음
	local hum = model:FindFirstChildOfClass("Humanoid")
	local grip = make("Part", {
		Name = "BossGrip", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false,
		Transparency = 1, Size = Vector3.new(0.2, 0.2, 0.2), CFrame = CFrame.lookAt(ctx.C, ctx.C + ctx.L),
	}, ctx.temp)
	for side, name in { [1] = "Right", [-1] = "Left" } do
		local hand, arm = model:FindFirstChild(name .. "Hand"), model:FindFirstChild(name .. "UpperArm")
		if hum and hand and arm then
			local at = make("Attachment", { Name = name }, grip)
			local pole = make("Attachment", { Name = name .. "Pole", Position = Vector3.new(side * 9, 4, 3) }, grip)
			local ik = make("IKControl", {
				Name = "BossGrip" .. name, Type = Enum.IKControlType.Position, EndEffector = hand, ChainRoot = arm,
				Target = at, Pole = pole, SmoothTime = 0.08, Weight = 1,
			}, hum)
			table.insert(self.iks, { ik = ik, at = at, side = side })
		end
	end

	if track then
		track:Play(0, if gait then 0.001 else 1, if gait then 0 else 1) -- 세기·시각은 step 이 정함
	end

	-- 카메라가 정해진 뒤 같은 프레임에 그림 판을 맞춤
	local void = ctx.rift and ctx.rift.void
	if void then
		self.void, self.voidCf, self.voidSize = void, void.CFrame, void.Size
		RunService:BindToRenderStep(BIND, Enum.RenderPriority.Last.Value + 1, function()
			self:placeSheet()
		end)
	end
end

-- 균열 그림을 카메라 눈 기준으로 닮음 확대해 뒤로 옮김 (화면에서는 그대로)
function Walk:placeSheet()
	local void = self.void
	if not void or not void.Parent or not self.s then
		return
	end
	local ctx = self.ctx
	local push = math.clamp(self.back - self.s, 0, self.room)
	local eye = ctx.camera.CFrame.Position
	local e = (eye - self.voidCf.Position):Dot(ctx.L)
	local k = if e > 8 then (e + push) / e else 1
	local wide = self.wide or 1
	void.Size = Vector3.new(self.voidSize.X * k * wide, self.voidSize.Y * k, self.voidSize.Z)
	void.CFrame = CFrame.new(eye + (self.voidCf.Position - eye) * k) * self.voidCf.Rotation
end

function Walk:footfall(i: number)
	local ctx, model = self.ctx, self.model
	local a, b = model:FindFirstChild("LeftFoot"), model:FindFirstChild("RightFoot")
	local at = ctx.F
	if a and b then
		-- 방금 닿은 발 = 앞에 나간 발
		local front = if (a.Position - b.Position):Dot(ctx.L) > 0 then a else b
		at = Vector3.new(front.Position.X, ctx.F.Y, front.Position.Z)
	end
	self.pad.CFrame = CFrame.new(at + Vector3.new(0, 0.6, 0)) * CFrame.Angles(0, math.random() * math.pi, 0)
	for _, e in self.dust do
		e:Emit(3)
	end
	for _, s in self.stepSounds[math.min(i, #self.stepSounds)] or {} do
		s:Play()
	end
	ctx.shake(0.62 + 0.06 * i)
end

function Walk:step(now: number, _dt: number)
	local ctx, model = self.ctx, self.model
	if self.done or not model or not model.Parent then
		return
	end
	local total = ctx.T.RISE_TIME
	local t = math.clamp(now - ctx.T.RISE, 0, total)

	-- 자리
	local gone
	if self.plan then
		local pl = self.plan
		gone = sample(pl.dist, pl.n, t)
		local track = ctx.walkTrack
		if track then
			if not track.IsPlaying then
				track:Play(0, 1, 0)
			end
			track:AdjustSpeed(0)
			track:AdjustWeight(math.max(0.001, sample(pl.weight, pl.n, t)), 0)
			if track.Length > 0 then
				track.TimePosition = sample(pl.phase, pl.n, t) % track.Length
			end
		end
	else
		gone = self.travel * smooth((t - PRY) / (total - PRY))
	end
	model:PivotTo(ctx.finalPivot - ctx.L * (self.travel - gone))
	local s = self.startS + gone
	self.s = s

	-- 틈 안에서 통째로 드러남 (부위마다가 아니라 한꺼번에). 판을 충분히 못 민 자리에서만 판 뒤 부위를 숨김
	local fade = 1 - smooth(t / 0.3)
	local blocked = self.back - self.s > self.room + 0.1
	if fade > 0 or blocked or not self.shown then
		self.shown = fade == 0 and not blocked
		for _, p in self.parts do
			local hide = fade
			if blocked then
				local d = (p.Position - ctx.C):Dot(ctx.L) + self.room
				hide = math.max(hide, clamp01(1 - (d + 0.3) / 1.2))
			end
			p.LocalTransparencyModifier = hide
		end
	end
	if self.shade then
		self.shade.FillTransparency = 0.14 + 0.86 * smooth((s + 3.5) / 9)
	end
	if self.mist and self.mist.Enabled and s > 1 then
		self.mist.Enabled = false
	end
	if s > 4 and model:GetAttribute("FxHidden") then
		model:SetAttribute("FxHidden", nil) -- 잔상·잔해는 몸이 다 나온 뒤
	end

	-- 두 손으로 벌림: 안쪽 → 가장자리, 힘주며 떨림
	local pull = clamp01((t - 0.15) / (PRY - 0.1))
	local open = smooth(pull) ^ 1.4 -- 버티다가 확 벌어짐
	self.wide = 0.74 + 0.44 * open - 0.18 * smooth((s - 6) / 6)
	local strain = (1 - pull) * math.noise(now * 18, 5) * 0.5
	local weight = 1 - smooth((s + 2) / 5)
	for _, g in self.iks do
		g.at.Position = Vector3.new(g.side * (1.9 + (self.reach - 1.9) * open + strain), 13.6 + 0.8 * open + strain, -0.6)
		g.ik.Weight = weight
		g.ik.Enabled = weight > 0
	end
	if t >= 0.2 and not self.pried then
		self.pried = true
		self.pry:Play()
		ctx.shake(0.5)
	end

	-- 발 (마지막 모으는 발은 본체의 HERO 쿵과 겹치므로 소리는 본체 것)
	if self.plan then
		self.nextFall = self.nextFall or 1
		local f = self.plan.falls[self.nextFall]
		if f and t >= f then
			self:footfall(self.nextFall)
			self.nextFall += 1
		end
	end
end

-- 끝난 뒤 남지 않게 되돌림 (여러 번 불려도 됨)
function Walk:restore()
	pcall(RunService.UnbindFromRenderStep, RunService, BIND)
	if self.void and self.void.Parent then
		self.void.CFrame, self.void.Size = self.voidCf, self.voidSize
	end
	self.void = nil
	for _, g in self.iks do
		g.ik:Destroy()
	end
	table.clear(self.iks)
	if self.shade then
		self.shade:Destroy()
		self.shade = nil
	end
	for _, p in self.parts do
		if p.Parent then
			p.LocalTransparencyModifier = 0
		end
	end
	table.clear(self.parts)
	if self.model and self.model.Parent then
		self.model:SetAttribute("FxHidden", nil)
	end
end

function Walk:finish()
	if self.done then
		return
	end
	self.done = true
	if self.model and self.model.Parent then
		self.model:PivotTo(self.ctx.finalPivot)
	end
	if self.ctx.walkTrack then
		self.ctx.walkTrack:Stop(0.25)
	end
	self:restore()
end

function Walk:cleanup()
	self.done = true
	if self.ctx.walkTrack then
		self.ctx.walkTrack:Stop(0.2)
	end
	self:restore()
end

return Walk

