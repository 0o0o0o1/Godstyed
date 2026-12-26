--!nonstrict
-- 공장 보스 등장 "고철이 모여 조립"의 불꽃·먼지·용접 빛·소리 (2026-12-26)
--   그림은 이미 쓰는 것: 먼지 벽 SheetWall.BURST, 흙먼지 EbDust. 소리는 보스 몸에 든 것과 등장 연출 것
--   빛은 시각으로 계산한 번쩍임 3개만 돌려씀. 화면 전체 색 보정은 하지 않음

local SheetWall = require(script.Parent.Parent.Rift.SheetWall)
local IMG = require(game:GetService("ReplicatedStorage").Shared.Config.BossEventConfig).IMAGES

local DUST = "rbxassetid://110038090757806" -- 흙먼지 4x4 (흰색)
local DUST_COLOR = Color3.fromRGB(150, 138, 120)
local WELD, SPARK = Color3.fromRGB(206, 222, 255), Color3.fromRGB(255, 176, 96)
local rng = Random.new()

local Fx = {}
Fx.__index = Fx

local function make(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		(inst :: any)[k] = v
	end
	inst.Parent = parent
	return inst
end
local function ns(points): NumberSequence
	local list = {}
	for _, p in points do
		table.insert(list, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	return NumberSequence.new(list)
end
local function holder(name: string, parent: Instance, size: Vector3?): BasePart
	return make("Part", { Name = name, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1, Size = size or Vector3.new(0.2, 0.2, 0.2) }, parent)
end

---------------------------------------------------------------- 쇳불똥
-- 그림 입자가 아니라 하나하나 계산하는 가는 쇳부스러기 (2026-12-26 사용자: 그림 불꽃은 "AI스럽다").
--   맞은 쪽으로 쏠려 튀고(대부분 느리고 몇 개만 빠름), 무겁게 떨어져 땅에서 튕기고, 노랑 → 주황 → 검붉게 식으며 가늘어짐
local POOL = 190
local GRAVITY = Vector3.new(0, -82, 0)
local HOT, MID, COLD = Color3.fromRGB(255, 172, 100), Color3.fromRGB(255, 112, 34), Color3.fromRGB(84, 18, 6)
local FAR = CFrame.new(0, -500, 0)

local function dust(parent: Instance, size: number, alpha: number, speed: number)
	return make("ParticleEmitter", {
		Name = "Dust", Texture = DUST, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(80, 80), Speed = NumberRange.new(speed * 0.4, speed), Drag = 3, Acceleration = Vector3.new(0, 1.5, 0),
		Lifetime = NumberRange.new(0.9, 1.7), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-22, 22),
		Size = ns({ { 0, size * 0.4, size * 0.1 }, { 1, size, size * 0.2 } }), Transparency = ns({ { 0, 1 }, { 0.08, alpha }, { 0.5, alpha + (1 - alpha) * 0.45 }, { 1, 1 } }),
		Color = ColorSequence.new(DUST_COLOR), LightInfluence = 0.9, LightEmission = 0, Rate = 0,
	}, parent)
end

-- o: parent(BossEventFx/Temp), gui, F, L, R, model
function Fx.new(o)
	local self = setmetatable({ o = o, spots = {}, next = 1, flashes = {}, lights = {}, walls = {}, drags = {}, welds = {}, live = {}, free = {}, moved = {}, movedTo = {} }, Fx)
	for i = 1, 9 do
		local h = holder("Hit" .. i, o.parent, Vector3.new(4.5, 1.4, 4.5)) -- 넓은 데서 피어나야 공처럼 뭉치지 않음
		self.spots[i] = { part = h, dust = dust(h, 6.5, 0.62, 8) }
	end
	for i = 1, 3 do
		self.lights[i] = make("PointLight", { Range = 17, Brightness = 0, Shadows = false, Color = WELD }, holder("Flash" .. i, o.parent))
	end
	for i = 1, POOL do
		local p = make("Part", { Name = "Spark", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Size = Vector3.new(0.06, 0.06, 0.4), CFrame = FAR }, o.parent)
		make("SpecialMesh", { MeshType = Enum.MeshType.Sphere }, p) -- 파트 크기대로 늘어난 타원: 양 끝이 뾰족한 줄기
		self.free[i] = p
	end
	self.drip = 0 -- 다 붙은 몸에서 뚝뚝 떨어지는 불똥 (초당)
	-- 땅에서 튀는 쇳가루 (떨림)
	self.gritPart = holder("Grit", o.parent, Vector3.new(44, 0.2, 44))
	self.gritPart.CFrame = CFrame.new(o.F + Vector3.yAxis * 0.2)
	self.grit = make("ParticleEmitter", {
		Texture = IMG.glow, EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(25, 25), Speed = NumberRange.new(3, 9), Acceleration = Vector3.new(0, -42, 0),
		Lifetime = NumberRange.new(0.25, 0.45), Size = ns({ { 0, 0.16, 0.08 }, { 1, 0.1 } }), Color = ColorSequence.new(Color3.fromRGB(58, 44, 34)),
		LightEmission = 0, LightInfluence = 1, Rate = 0,
	}, self.gritPart)
	return self
end

-- 처음 뿜는 그림이 늦지 않게, 컷 전에 카메라 앞에서 거의 투명하게 뿜어 둠
function Fx:warm(cam: CFrame?)
	if not cam then
		if self.warmPart then
			self.warmPart:Destroy()
			self.warmPart = nil
		end
		return
	end
	if not self.warmPart then
		self.warmPart = holder("WarmFx", self.o.parent)
		for _, id in { DUST, IMG.glow } do
			local book = id ~= IMG.glow
			make("ParticleEmitter", {
				Texture = id, FlipbookLayout = if book then Enum.ParticleFlipbookLayout.Grid4x4 else Enum.ParticleFlipbookLayout.None,
				LockedToPart = true, Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.5), Size = NumberSequence.new(2), Transparency = NumberSequence.new(0.985), Rate = 12,
			}, self.warmPart)
		end
		self.warmLabels = {}
		for _, id in SheetWall.BURST do
			table.insert(self.warmLabels, make("ImageLabel", { Name = "Warm", Size = UDim2.fromOffset(2, 2), BackgroundTransparency = 1, Image = id, ImageTransparency = 0.99, ZIndex = 0 }, self.o.gui))
		end
	end
	self.warmPart.CFrame = cam * CFrame.new(0, 0, -6)
end

---------------------------------------------------------------- 소리

-- key: 보스 UpperTorso 소리 이름 또는 "rbxassetid://"
function Fx:play(key: string, volume: number, speed: number, start: number?, stop: number?)
	local id = key
	if not key:find("rbx") then
		local torso = self.o.model:FindFirstChild("UpperTorso")
		local src = torso and torso:FindFirstChild(key)
		id = src and src:IsA("Sound") and src.SoundId or ""
	end
	if id == "" then
		return nil
	end
	local snd = make("Sound", { SoundId = id, Volume = volume, PlaybackSpeed = speed }, self.o.gui)
	snd.TimePosition = start or 0
	snd:Play()
	if stop then
		task.delay(stop, function()
			if snd.Parent then
				game:GetService("TweenService"):Create(snd, TweenInfo.new(0.25), { Volume = 0 }):Play()
			end
		end)
	end
	return snd
end

---------------------------------------------------------------- 부딪힘

function Fx:flash(now: number, pos: Vector3, power: number, color: Color3?, len: number?)
	table.insert(self.flashes, { t = now, pos = pos, power = power, color = color or SPARK, len = len or 0.22 })
end

-- n개를 dir 쪽 원뿔로. spread 0(곧게)~1(반구), speed = 가장 빠른 것
function Fx:burst(pos: Vector3, dir: Vector3, n: number, speed: number, spread: number, delay: number?)
	local d = if dir.Magnitude > 0.05 then dir.Unit else Vector3.yAxis
	for _ = 1, n do
		local p = table.remove(self.free)
		if not p then
			return
		end
		local k = rng:NextNumber()
		local v = (d + rng:NextUnitVector() * spread * (0.35 + 0.65 * rng:NextNumber())).Unit * speed * (0.12 + 0.88 * k * k * k) -- 빠른 것은 드묾
		local thick = 0.7 + 0.9 * rng:NextNumber() ^ 2
		table.insert(self.live, {
			part = p, pos = pos + rng:NextUnitVector() * 0.35, vel = v, age = -(delay or 0.07) * rng:NextNumber(),
			life = 0.28 + 0.75 * rng:NextNumber() ^ 1.6, thick = thick, floor = self.o.F.Y + 0.05, hops = 0,
		})
	end
end

function Fx:sparks(dt: number)
	local parts, frames = self.moved, self.movedTo
	table.clear(parts)
	table.clear(frames)
	local eye = workspace.CurrentCamera.CFrame.Position
	for i = #self.live, 1, -1 do
		local q = self.live[i]
		q.age += dt
		if q.age >= q.life then
			table.insert(parts, q.part)
			table.insert(frames, FAR)
			table.insert(self.free, q.part)
			self.live[i] = self.live[#self.live]
			self.live[#self.live] = nil
		elseif q.age > 0 then
			q.vel = (q.vel + GRAVITY * dt) * math.exp(-1.1 * dt)
			q.pos += q.vel * dt
			if q.pos.Y < q.floor and q.vel.Y < 0 then
				q.pos = Vector3.new(q.pos.X, q.floor, q.pos.Z)
				q.hops += 1
				local side = rng:NextUnitVector() * math.abs(q.vel.Y) * 0.22
				q.vel = Vector3.new(q.vel.X * 0.55 + side.X, -q.vel.Y * (if q.hops > 2 then 0 else 0.34), q.vel.Z * 0.55 + side.Z)
			end
			local k = q.age / q.life
			local speed = q.vel.Magnitude
			q.part.Color = if k < 0.35 then HOT:Lerp(MID, k / 0.35) else MID:Lerp(COLD, (k - 0.35) / 0.65)
			local far = (q.pos - eye).Magnitude
			local w = q.thick * (1 - 0.6 * k) * math.clamp(far * 0.0019, 0.012, 0.075) -- 가까이서도 굵은 막대로 안 보이게 화면에서 비슷한 굵기
			q.part.Size = Vector3.new(w, w, math.clamp(speed * 0.026, w, math.max(w, math.min(1.3, far * 0.05)))) -- 카메라 셔터만큼만 늘어남
			table.insert(parts, q.part)
			table.insert(frames, if speed > 0.5 then CFrame.lookAt(q.pos, q.pos + q.vel) else CFrame.new(q.pos))
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

local SOUND_CLANG = "rbxassetid://9118270361"
-- power 0.3(작은 조각) ~ 2(운전실). from = 날아온 쪽
function Fx:hit(now: number, pos: Vector3, from: Vector3, power: number, ground: boolean?, clean: boolean?)
	local s = self.spots[self.next]
	self.next = self.next % #self.spots + 1
	local dir = if from.Magnitude > 0.1 then from.Unit else Vector3.yAxis
	s.part.CFrame = CFrame.new(pos)
	-- 쇠끼리 긁힌 쪽으로 쏠림 + 몇 개는 옆으로 샘
	local side = dir:Cross(Vector3.yAxis)
	side = (if side.Magnitude > 0.1 then side.Unit else Vector3.xAxis) * (if rng:NextNumber() < 0.5 then 1 else -1)
	self:burst(pos, dir * 0.5 + side * 0.8 + Vector3.yAxis * 0.25, math.floor(5 + 11 * power), 34 + 14 * power, 0.5)
	self:burst(pos, dir + Vector3.yAxis * 0.2, math.floor(2 + 4 * power), 20, 0.95)
	if not clean then
		s.dust:Emit(math.floor(1 + 3 * power) + (if ground then 5 else 0))
	end
	self:flash(now, pos + dir * 2, 1.0 + 1.1 * power, SPARK, 0.16 + 0.08 * power)
	local pitch = (1.05 - 0.28 * math.min(power, 2)) * (0.92 + math.random() * 0.16)
	self:play("HitClang", 0.45 + 0.4 * power, pitch * 0.8)
	if power >= 0.7 then
		self:play(SOUND_CLANG, 0.35 + 0.4 * power, 0.72 - 0.1 * power)
	end
	return s
end

-- 비틀려 박히며 용접됨: 파르스름한 빛이 끊기듯 번쩍이고 불똥이 아래로 흘러내림
function Fx:weldAt(now: number, pos: Vector3, out: Vector3, power: number, len: number)
	table.insert(self.welds, { t = now, len = len, pos = pos, out = out, power = power, owe = 0 })
	self:play("HitClang", 0.3 + 0.22 * power, 1.25 + math.random() * 0.2)
end

-- 운전실이 떨어진 순간의 먼지 벽 (가운데가 비어 있는 그림이라 몸을 안 가림)
function Fx:wall(now: number, toCam: Vector3)
	for _, w in {
		{ back = 7, size = Vector2.new(66, 30), alpha = 0.85, soft = 0.14, time = 1.9 },
		{ back = -6.5, size = Vector2.new(62, 9), alpha = 0.6, soft = 0.45, time = 1.7, flip = true, delay = 0.05 },
	} do
		table.insert(self.walls, { t = now, wall = SheetWall.new({
			ids = SheetWall.BURST, parent = self.o.parent, at = self.o.F - toCam * w.back, facing = toCam, size = w.size, time = w.time, alpha = w.alpha,
			soft = w.soft, flip = w.flip, delay = w.delay, influence = 0.9, color = Color3.fromRGB(186, 180, 170),
		}) })
	end
end

function Fx:clearWalls()
	for _, w in self.walls do
		local _, label = next(w.wall.sheets[1]) -- 그림판 파트째로 지움 (SheetWall 에 지우는 함수가 없음)
		if label and label.Parent and label.Parent.Parent then
			label.Parent.Parent:Destroy()
		end
	end
	table.clear(self.walls)
end

-- 끌려가는 무거운 조각 밑의 불꽃·흙먼지. 매 프레임 자리와 켜짐을 알려 줌
function Fx:drag(id: string, pos: Vector3, back: Vector3, on: boolean, power: number)
	local d = self.drags[id]
	if not d then
		if not on then
			return
		end
		local h = holder("Drag" .. id, self.o.parent, Vector3.new(2 + 2 * power, 0.2, 2 + 2 * power))
		d = { part = h, dust = dust(h, 5 + 2 * power, 0.6, 6), seed = #id * 3.1 + pos.X }
		self.drags[id] = d
	end
	d.part.CFrame = CFrame.lookAt(pos, pos + back + Vector3.yAxis * 0.3)
	d.on, d.at, d.back, d.power = on, pos, back, power
	d.dust.Rate = if on then 9 + 9 * power else 0
end

function Fx:step(now: number, dt: number)
	-- 끌리는 조각: 땅에 걸릴 때만 낮게 깔려 튐 (고르게 뿜지 않음)
	for _, d in self.drags do
		if d.on then
			local grip = math.noise(now * 9, d.seed)
			if grip > 0.12 and rng:NextNumber() < dt * 60 * 0.55 then
				self:burst(d.at, d.back + Vector3.yAxis * 0.28, math.ceil(grip * 5 * d.power), 30, 0.35, 0.02)
			end
		end
	end
	if self.drip > 0 and rng:NextNumber() < dt * self.drip then
		local at = self.o.F + Vector3.new(rng:NextNumber(-3.5, 3.5), rng:NextNumber(6, 15), rng:NextNumber(-3.5, 3.5))
		self:burst(at, -Vector3.yAxis, rng:NextInteger(1, 3), 3, 0.8, 0.12)
	end
	-- 번쩍임: 센 것 셋만
	local list = {}
	for i = #self.flashes, 1, -1 do
		local f = self.flashes[i]
		local u = (now - f.t) / f.len
		if u >= 1 or u < 0 then
			table.remove(self.flashes, i)
		else
			table.insert(list, { pos = f.pos, b = f.power * (1 - u) ^ 1.6, color = f.color })
		end
	end
	for i = #self.welds, 1, -1 do
		local w = self.welds[i]
		local u = now - w.t
		if u > w.len then
			table.remove(self.welds, i)
		else
			local arc = math.max(0, math.noise(now * 38, w.t * 7) + 0.35) -- 아크가 끊겼다 붙었다
			w.owe += dt * (55 + 45 * w.power) * arc
			local n = math.floor(w.owe)
			w.owe -= n
			self:burst(w.pos, w.out * 0.7 - Vector3.yAxis * 0.35, n, 15 + 6 * w.power, 0.75, 0.02)
			table.insert(list, { pos = w.pos + w.out * 1.6, b = (1.8 + 1.8 * w.power) * arc * (1 - (u / w.len) ^ 3), color = WELD })
		end
	end
	table.sort(list, function(a, b)
		return a.b > b.b
	end)
	for i, l in self.lights do
		local f = list[i]
		if f then
			l.Parent.CFrame = CFrame.new(f.pos)
			l.Color, l.Brightness = f.color, math.min(f.b * 0.32, 1.1) -- 세게 하면 땅까지 하얘지고, 엔진이 조명을 늦게 켜는 순간(3~5초)이 번쩍 튀어 보임
		else
			l.Brightness = 0
		end
	end
	for _, w in self.walls do
		w.wall:update(now - w.t)
	end
	self:sparks(dt)
end

return Fx
