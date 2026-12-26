--!nonstrict
-- 공장 보스 등장 "고철이 모여 조립"의 몸 (2026-12-26). 보스의 실제 메쉬를 복제해 마당에 흩어 두고, 끌고 와 부딪혀 붙인다.
--   모든 자리·자세는 시각(now)만으로 정해지는 순수 계산 → 프레임이 튀어도 어긋나지 않고, 시험 때 아무 시각에나 멈춰 볼 수 있음
--   자세는 보스 관절 값(Attachment)으로 직접 계산(뼈대 순서대로) → 물리·서버 동작과 상관없음. 진짜 보스는 HERO 컷에서 나타남
--   안에 갇힌 사람(머리·조끼·왼팔)은 날아다니지 않는다: 처음부터 운전실 안에 웅크려 있다가 마지막에 밀고 나옴

local Body = {}
Body.__index = Body

local rad, sin, cos, exp = math.rad, math.sin, math.cos, math.exp
local clamp = math.clamp

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function lerp(a: number, b: number, k: number): number
	return a + (b - a) * k
end
-- 시각표 { {t, 값}, ... } 를 부드럽게 이음
local function keys(now: number, list): number
	if now <= list[1][1] then
		return list[1][2]
	end
	for i = 2, #list do
		if now < list[i][1] then
			local a, b = list[i - 1], list[i]
			return lerp(a[2], b[2], smooth((now - a[1]) / (b[1] - a[1])))
		end
	end
	return list[#list][2]
end
-- 맞은 순간의 휘청임 (한 번 튀고 잦아듦)
local function kick(now: number, t: number, amp: number, freq: number, decay: number): number
	local u = now - t
	return if u <= 0 or u > 3 then 0 else amp * exp(-decay * u) * sin(freq * u)
end

-- 붙는 순서. t0 끌려가기 시작 / t1 부딪힘(비뚤게) / 그 뒤 WRENCH 초에 비틀려 제자리로
--   ang = 보스 앞에서 오른쪽으로 잰 각도, r = 거리(스터드), rot = 누운 자세(도), hop = 솟는 높이, off = 비뚤게 부딪힌 만큼(도)
local WRENCH = 0.14
Body.WRENCH = WRENCH
local UNITS = {
	{ id = "FootL", limb = "LeftFoot", main = "Steel", add = { "Rust" }, t0 = 1.7, t1 = 2.2, ang = -62, r = 13, rot = { 8, 50, 172 }, hop = 5, drop = true, off = { 0, 24, 9 }, w = 0.8, foot = true },
	{ id = "FootR", limb = "RightFoot", main = "Steel", add = { "Rust" }, t0 = 1.8, t1 = 2.34, ang = 70, r = 15, rot = { 95, 20, 10 }, hop = 5, drop = true, off = { 0, -20, -9 }, w = 0.9, foot = true },
	{ id = "ShinL", limb = "LeftLowerLeg", main = "Paint", add = { "Cloth" }, t0 = 1.87, t1 = 2.49, ang = -96, r = 17, rot = { 88, 30, 20 }, hop = 4, off = { 10, 30, -20 }, w = 0.7 },
	{ id = "ShinR", limb = "RightLowerLeg", main = "Paint", add = { "Cloth" }, t0 = 1.93, t1 = 2.58, ang = 104, r = 16, rot = { 85, -40, 5 }, hop = 4, off = { -8, -30, 22 }, w = 0.7 },
	{ id = "ShinLp", limb = "LeftLowerLeg", main = "Rust", t0 = 2.07, t1 = 2.64, ang = -40, r = 14, rot = { 80, 0, 40 }, turns = 1, hop = 3, off = { 0, 40, 25 }, w = 0.4 },
	{ id = "ShinRp", limb = "RightLowerLeg", main = "Rust", t0 = 2.13, t1 = 2.72, ang = 48, r = 13, rot = { 78, 60, 0 }, turns = 1, hop = 3, off = { 0, -40, -25 }, w = 0.4 },
	{ id = "ThighL", limb = "LeftUpperLeg", main = "Paint", add = { "Cloth" }, t0 = 2.13, t1 = 2.75, ang = -128, r = 15, rot = { 92, 10, 0 }, hop = 5, off = { 14, 20, 20 }, w = 0.7 },
	{ id = "ThighR", limb = "RightUpperLeg", main = "Paint", add = { "Cloth" }, t0 = 2.2, t1 = 2.84, ang = 132, r = 14, rot = { 86, 70, 0 }, hop = 5, off = { -14, -20, -20 }, w = 0.7 },
	{ id = "ThighLp", limb = "LeftUpperLeg", main = "Rust", t0 = 2.32, t1 = 2.91, ang = -80, r = 21, rot = { 84, 0, 60 }, turns = 1, hop = 5, off = { 0, 40, 20 }, w = 0.4 },
	{ id = "ThighRp", limb = "RightUpperLeg", main = "Rust", t0 = 2.38, t1 = 3.02, ang = 84, r = 22, rot = { 84, 90, 0 }, turns = 1, hop = 5, off = { 0, -40, -20 }, w = 0.4 },
	{ id = "Hips", limb = "LowerTorso", main = "Paint", add = { "Cloth", "Rust" }, t0 = 2.26, t1 = 3.09, ang = -146, r = 14, rot = { 70, 25, 8 }, hop = 4, drop = true, off = { 6, 18, -12 }, w = 1 },
	{ id = "Cab", limb = "UpperTorso", main = "Paint", add = { "Dark", "Rust", "Glass" }, t0 = 2.44, t1 = 3.7, ang = 164, r = 17, rot = { -8, 24, 82 }, hop = 7, drop = true, off = { -5, 16, 9 }, w = 2, cab = true },
	{ id = "BoomA", limb = "RightUpperArm", main = "Paint", t0 = 3.4, t1 = 4.3, ang = 98, r = 19, rot = { 88, 0, 64 }, hop = 6, off = { 18, 10, -26 }, w = 1.2, side = 1 },
	{ id = "BoomAp", limb = "RightUpperArm", main = "Rust", t0 = 3.64, t1 = 4.41, ang = 122, r = 22, rot = { 85, 30, 0 }, turns = 1, hop = 7, off = { 0, 40, -14 }, w = 0.6, side = 1 },
	{ id = "BoomB", limb = "RightLowerArm", main = "Paint", t0 = 3.7, t1 = 4.51, ang = 74, r = 18, rot = { 90, 0, 20 }, hop = 5, off = { -24, 0, 18 }, w = 1, side = 1 },
	{ id = "BoomBp", limb = "RightLowerArm", main = "Rust", t0 = 3.83, t1 = 4.59, ang = 60, r = 17, rot = { 85, 70, 0 }, turns = 1, hop = 4, off = { 0, 50, 0 }, w = 0.5, side = 1 },
	{ id = "Sheave", limb = "RightHand", main = "Paint", t0 = 3.9, t1 = 4.67, ang = 112, r = 15, rot = { 20, 40, 90 }, turns = 1, hop = 5, off = { 20, 30, 0 }, w = 0.6, side = 1 },
	{ id = "Hook", limb = "RightHand", main = "Hook", add = { "Rust" }, t0 = 3.96, t1 = 4.85, ang = 88, r = 25, rot = { 84, 0, 76 }, hop = 5, off = { -42, 0, 14 }, w = 1.3, side = 1, chain = true },
	{ id = "Mega", limb = "LeftHand", main = "Mega", add = { "Dark", "Rust" }, t0 = 4.76, t1 = 5.4, ang = -70, r = 13, rot = { 74, 40, 0 }, turns = 1, hop = 6, off = { 20, -30, 0 }, w = 1.1, side = -1, arm = true },
}
Body.UNITS = UNITS

-- 사람이 운전실 안에서 하는 일
local BANGS = { 1.35, 1.53, 1.67, 5.9, 6.15 } -- 안에서 두드림 (마당에서 세 번, 얼굴이 나오기 전 두 번)
local ARM_OUT, PLATE_OFF, LUNGE = 5.1, 6.4, 6.42
Body.BANGS, Body.ARM_OUT, Body.PLATE_OFF, Body.LUNGE, Body.EYES = BANGS, ARM_OUT, PLATE_OFF, LUNGE, 6.8

local MAN_TORSO = { Cloth = true, Vest = true, Strip = true, Skin = true }

local function plainClone(p: BasePart, parent: Instance): BasePart
	local c = p:Clone()
	for _, d in c:GetChildren() do
		if not d:IsA("SurfaceAppearance") then
			d:Destroy()
		end
	end
	c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.Massless = true, false, false, false, true
	c.LocalTransparencyModifier = 0
	c.Parent = parent
	return c
end

-- o: model, hrp(최종 자리의 HumanoidRootPart CFrame), F, L, R, parent, groundAt(Vector3)->number, scrap(Folder?), cut
function Body.new(o)
	local self = setmetatable({ o = o, units = {}, by = {}, extras = {}, parts = {} }, Body)
	local model = o.model
	local s = model:GetScale()
	self.s = s

	-- 관절
	self.joints = {}
	for _, d in model:GetDescendants() do
		if d:IsA("AnimationConstraint") and d.Attachment0 and d.Attachment1 then
			self.joints[d.Name] = { a = d.Attachment0.CFrame, b = d.Attachment1.CFrame:Inverse(), p = d.Attachment0.Parent.Name, c = d.Attachment1.Parent.Name }
		elseif d:IsA("Motor6D") and d.Part0 and d.Part1 then
			self.joints[d.Name] = { a = d.C0, b = d.C1:Inverse(), p = d.Part0.Name, c = d.Part1.Name }
		end
	end

	-- 메쉬마다 뼈대 부위 기준 자리
	local rel = {}
	local function mesh(name: string, limb: string)
		local p, l = model:FindFirstChild(name), model:FindFirstChild(limb)
		if not p or not l then
			return nil
		end
		local c = plainClone(p, o.parent)
		local info = { part = c, rel = l.CFrame:ToObjectSpace(p.CFrame), size = p.Size, limb = limb }
		rel[name] = info
		table.insert(self.parts, info)
		return info
	end
	local limbs = self:pose(3) -- 다 선 자세 (크기 재기용)

	for _, d in UNITS do
		local main = mesh(d.limb .. "__" .. d.main, d.limb)
		if main then
			local u = { d = d, main = main, list = { main } }
			for _, k in d.add or {} do
				local m = mesh(d.limb .. "__" .. k, d.limb)
				if m then
					table.insert(u.list, m)
				end
			end
			for _, m in u.list do
				m.toMain = main.rel:ToObjectSpace(m.rel)
			end
			u.t0, u.t1, u.t2 = d.t0, d.t1, d.t1 + WRENCH
			u.rest = self:lay(main.size, d.ang, d.r, CFrame.Angles(0, rad(d.rot[2]), 0) * CFrame.Angles(rad(d.rot[1]), 0, rad(d.rot[3])))
			u.off = CFrame.Angles(rad(d.off[1]), rad(d.off[2]), rad(d.off[3]))
			u.seed = #self.units * 7.3 + 1
			table.insert(self.units, u)
			self.by[d.id] = u
		end
	end

	-- 사람
	self.man, self.head, self.arm = {}, {}, {}
	for _, p in model:GetChildren() do
		local limb, key = p.Name:match("^(.-)__(.+)$")
		if limb and p:IsA("BasePart") and not rel[p.Name] then
			local info = mesh(p.Name, limb)
			if info then
				if limb == "UpperTorso" and MAN_TORSO[key] then
					table.insert(self.man, info)
				elseif limb == "Head" then
					table.insert(self.head, info)
					if key == "Glow" then
						info.part.Color = Color3.fromRGB(12, 7, 5)
						self.eyes = { part = info.part, color = p.Color }
					end
				elseif limb == "LeftUpperArm" or limb == "LeftLowerArm" or limb == "LeftHand" then
					table.insert(self.arm, info)
				else
					info.loose = true -- 표에 없는 부위: 그 뼈대가 붙은 뒤로 따라감 (모델이 바뀌어도 빠지지 않게)
				end
			end
		end
	end
	self.limbs0 = limbs
	self:buildExtras()
	return self
end

-- 땅에 눕힌 자리: 크기·회전으로 바닥에 닿는 높이를 잰다 (조금 묻힘)
function Body:lay(size: Vector3, ang: number, r: number, rot: CFrame): CFrame
	local o = self.o
	local a = rad(ang)
	local at = o.F + (o.L * cos(a) + o.R * sin(a)) * r
	local base = CFrame.lookAt(Vector3.zero, o.L) * rot
	local h = (math.abs(base.RightVector.Y) * size.X + math.abs(base.UpVector.Y) * size.Y + math.abs(base.LookVector.Y) * size.Z) / 2
	return CFrame.new(at.X, o.groundAt(at) + h * 0.86, at.Z) * base
end

---------------------------------------------------------------- 자세

function Body:pose(now: number)
	local j, s = self.joints, self.s
	local out = {}
	-- 다리: 아직 짐이 없을 때 구부정 → 운전실이 떨어지면 푹 꺼짐 → 버티고 일어섬
	local crouch = keys(now, { { 3.04, 16 }, { 3.64, 11 }, { 3.7, 12 }, { 3.79, 40 }, { 4.19, 22 }, { 4.81, 18 }, { 5.66, 20 }, { 6.4, 22 }, { 6.73, 12 }, { 7.28, 9 } })
	crouch += kick(now, 4.3, 7, 15, 5) + kick(now, 4.85, 9, 14, 4.5) + kick(now, 5.4, 6, 16, 5) + kick(now, 3.1, 8, 18, 6)
	crouch = clamp(crouch, 0, 48)
	local breath = sin(now * 5.2) * smooth((now - 5.36) / 0.44)
	local lean = keys(now, { { 3.7, 0 }, { 3.8, -24 }, { 4.22, -12 }, { 5.43, -10 }, { 5.73, -15 }, { 6.38, -13 }, { 6.59, -2 }, { 7.28, -6 } }) + breath * 1.1
	local roll = kick(now, 3.7, 7, 9, 3) - kick(now, 4.3, 15, 9, 3.6) - kick(now, 4.51, 8, 12, 5) - kick(now, 4.85, 14, 8, 3) + kick(now, 5.4, 11, 11, 4)
	local yaw = -kick(now, 4.3, 14, 8, 3.2) - kick(now, 4.85, 12, 7, 3) + kick(now, 5.4, 16, 9, 3.6) + kick(now, ARM_OUT, 9, 10, 4)
	for i, t in BANGS do
		if i > 3 then
			lean += kick(now, t, -5, 26, 9)
			roll += kick(now, t, if i % 2 == 0 then 3 else -3, 30, 9)
		end
	end
	lean += kick(now, PLATE_OFF, -9, 16, 6)
	local agony = smooth((now - 6.42) / 0.19) * (1 - smooth((now - 7.05) / 0.45)) -- 밀고 나오며 온몸을 떪
	lean += math.noise(now * 17, 3) * 5 * agony
	roll += math.noise(now * 15, 8) * 5 * agony

	local a = rad(crouch)
	local hip, knee = j.LeftHip, j.LeftKnee
	local thigh = if hip and knee then ((hip.b * knee.a).Position).Magnitude else 1.3 * s
	local shin = if knee and j.LeftAnkle then ((knee.b * j.LeftAnkle.a).Position).Magnitude else 1.4 * s
	-- 무릎만 -2a 굽혀 발은 제자리: 허벅지와 정강이가 같은 각도로 접힘
	local dropY = (thigh + shin) * (1 - cos(a))
	local backZ = -(thigh - shin) * sin(a)

	local T = {
		Root = CFrame.new(0, -dropY, -backZ),
		LeftHip = CFrame.Angles(a, 0, 0), RightHip = CFrame.Angles(a, 0, 0),
		LeftKnee = CFrame.Angles(-2 * a, 0, 0), RightKnee = CFrame.Angles(-2 * a, 0, 0),
		LeftAnkle = CFrame.Angles(a, 0, 0), RightAnkle = CFrame.Angles(a, 0, 0),
		Waist = CFrame.Angles(rad(lean), rad(yaw), rad(roll)),
	}
	-- 붐: 무게에 끌려 처졌다가, 갈고리가 매달리면 앞으로 흔들림
	local shR = keys(now, { { 4.35, 4 }, { 4.64, 18 }, { 4.85, 26 }, { 5.22, 22 }, { 6.4, 24 }, { 6.78, 32 }, { 7.28, 26 } }) + kick(now, 4.51, 18, 10, 4) + kick(now, 4.85, -30, 7, 2.2)
	T.RightShoulder = CFrame.Angles(rad(shR), 0, rad(7 + kick(now, 4.3, 16, 11, 4) + kick(now, 4.85, 10, 7, 2.4)))
	T.RightElbow = CFrame.Angles(rad(keys(now, { { 4.52, 8 }, { 4.88, 20 }, { 7.28, 18 } }) + kick(now, 4.67, 14, 12, 5) + kick(now, 4.85, 16, 8, 2.6)), 0, 0)
	T.RightWrist = CFrame.Angles(rad(-(shR * 0.7) + kick(now, 4.85, 26, 6, 1.9)), 0, rad(-6))
	-- 왼팔(사람): 뚫고 나와 허공을 움켜쥐다가 확성기가 손에 녹아 붙고, 축 늘어짐
	local reach = keys(now, { { ARM_OUT, 0 }, { ARM_OUT + 0.18, 1 }, { 5.4, 0.9 }, { 5.45, 0.45 }, { 5.66, 0.55 }, { 6.01, 0.1 }, { 6.38, 0.1 }, { 6.59, 0.5 }, { 7.28, 0.12 } })
	local twitch = math.noise(now * 13, 21) * (if now > ARM_OUT and now < 5.85 then 14 else 3 + 9 * agony)
	T.LeftShoulder = CFrame.Angles(rad(78 * reach + twitch), 0, rad(-34 * reach - 5 - kick(now, 5.4, 18, 12, 4)))
	T.LeftElbow = CFrame.Angles(rad(12 + 26 * math.abs(reach - 0.5) + twitch), 0, 0)
	T.LeftWrist = CFrame.Angles(rad(-60 * reach + kick(now, 5.4, 30, 14, 4)), 0, 0)
	-- 머리: 안에서 떨구고 있다가 밀고 나오며 천천히 들어 정면을 봄
	T.Neck = CFrame.Angles(
		rad(keys(now, { { 6.42, -52 }, { 6.69, -44 }, { 6.83, -46 }, { 7.28, -14 } }) + math.noise(now * 21, 5) * 7 * agony),
		rad(math.noise(now * 16, 2) * 9 * agony),
		rad(keys(now, { { 6.4, 14 }, { 6.78, 12 }, { 7.33, -5 } }) + math.noise(now * 18, 9) * 6 * agony)
	)

	out.HumanoidRootPart = self.o.hrp
	local function solve(name: string)
		local k = j[name]
		if k and out[k.p] then
			out[k.c] = out[k.p] * k.a * (T[name] or CFrame.identity) * k.b
		end
	end
	for _, n in { "Root", "Waist", "Neck", "LeftShoulder", "LeftElbow", "LeftWrist", "RightShoulder", "RightElbow", "RightWrist", "LeftHip", "LeftKnee", "LeftAnkle", "RightHip", "RightKnee", "RightAnkle" } do
		solve(n)
	end
	return out
end

---------------------------------------------------------------- 조각 움직임

-- 마당의 떨림: 컷부터 점점 세지다가 끌려가면 사라짐
local function rattle(now: number, seed: number, cut: number, w: number): CFrame
	local amp = (0.2 + 0.8 * smooth((now - cut + 0.25) / 0.5)) / (0.6 + w * 0.7)
	local beat = 17 + (seed * 3.7) % 9
	local hop = math.max(0, math.noise(now * 6, seed)) * 1.6
	return CFrame.new(math.noise(now * beat, seed) * 0.16 * amp, math.abs(sin(now * beat + seed)) * 0.34 * amp * hop, math.noise(now * beat, seed + 5) * 0.16 * amp)
		* CFrame.Angles(math.noise(now * beat, seed + 9) * 0.09 * amp, math.noise(now * beat * 0.6, seed + 13) * 0.06 * amp, math.noise(now * beat, seed + 17) * 0.09 * amp)
end

-- 끌려가 붙을 때까지. rest(누운 자리) → goal
local LIFT = 0.42 -- 이 뒤로 땅에서 떠오름
local function travel(rest: CFrame, goal: CFrame, x: number, hop: number, drop: boolean?, turns: number?, seed: number, groundY: number): CFrame
	-- 처음엔 버티다 끌리고, 갈수록 빨라져 세게 부딪힘
	local e = if drop then smooth(clamp(x / 0.9, 0, 1) ^ 1.35) else 0.1 * x + 0.9 * x ^ 2.6
	local p = rest.Position:Lerp(goal.Position, e)
	local v = clamp((x - LIFT) / (1 - LIFT), 0, 1)
	local y
	if drop then
		-- 솟구쳤다가 위에서 떨어져 박힘
		if v < 0.66 then
			y = lerp(rest.Y, goal.Y + hop, smooth(v / 0.66))
		else
			y = goal.Y + hop * (1 - ((v - 0.66) / 0.34) ^ 2)
		end
	else
		y = lerp(rest.Y, goal.Y, smooth(v)) + hop * sin(math.pi * v) * (1 - 0.35 * v)
	end
	-- 끌릴 때 땅에 걸려 덜컥거림
	local bump = math.abs(sin(x * 34 + seed)) * 0.55 * sin(math.pi * clamp(x / LIFT, 0, 1))
	local flat = Vector3.new(goal.X - rest.X, 0, goal.Z - rest.Z)
	local axis = if flat.Magnitude > 0.1 then Vector3.yAxis:Cross(flat.Unit) else Vector3.xAxis
	local spin = CFrame.fromAxisAngle(axis, 2 * math.pi * (turns or 0) * e + sin(x * 23 + seed) * 0.12 * sin(math.pi * x))
	local rot = rest.Rotation:Lerp(goal.Rotation, if drop then smooth((x - 0.3) / 0.62) else smooth((x - 0.12) / 0.88))
	return CFrame.new(p.X, math.max(y, groundY) + bump, p.Z) * spin * rot
end

function Body:unitAt(u, now: number, limbs): CFrame
	local d = u.d
	local o = self.o
	local goal = limbs[d.limb] * u.main.rel
	if now >= u.t2 then
		return goal
	end
	local shaken = rattle(now, u.seed, o.cut, d.w)
	if d.cab then
		-- 안에서 두드리면 운전실이 통째로 들썩임
		for i = 1, 3 do
			local q = now - BANGS[i]
			if q > 0 and q < 0.6 then
				local k = exp(-9 * q) * sin(math.min(q * 26, math.pi))
				shaken *= CFrame.new(0.25 * k, 0, 0) * CFrame.Angles(0.02 * k, 0.03 * k, (if i % 2 == 0 then -0.10 else 0.12) * k)
			end
		end
	end
	if now < u.t0 then
		return u.rest * shaken
	end
	-- 비뚤게 부딪힌 자리: 들어온 쪽으로 조금 못 미치고 돌아가 있음
	local from = u.rest.Position - goal.Position
	local flat = Vector3.new(from.X, 0, from.Z)
	local gap = if d.foot then Vector3.zero elseif d.drop then Vector3.new(0, 0.5, 0) else (if flat.Magnitude > 0.1 then flat.Unit else Vector3.zero) * 0.55
	local bad = CFrame.new(goal.Position + gap) * goal.Rotation * u.off
	if now < u.t1 then
		local x = (now - u.t0) / (u.t1 - u.t0)
		return travel(u.rest * CFrame.identity:Lerp(shaken, 1 - smooth(x / 0.3)), bad, x, d.hop, d.drop, d.turns, u.seed, o.F.Y + 0.2)
	end
	-- 걸려서 부르르 떨다가 비틀려 박힘
	local q = (now - u.t1) / WRENCH
	local k = smooth((q - 0.45) / 0.55) ^ 1.6
	local grind = CFrame.Angles(math.noise(now * 60, u.seed) * 0.05 * (1 - k), 0, math.noise(now * 60, u.seed + 4) * 0.05 * (1 - k))
	return (bad * grind):Lerp(goal, k)
end

-- 부딪혀 찌그러짐: 잠깐 눌렸다가 정확히 제 크기로
local function crush(size: Vector3, u: number): Vector3
	if u <= 0 or u > 0.7 then
		return size
	end
	local k = exp(-8 * u) * cos(u * 24) * (1 - smooth(u / 0.7))
	return size * Vector3.new(1 + 0.05 * k, 1 - 0.11 * k, 1 + 0.05 * k)
end

function Body:update(now: number)
	if self.gone then
		for _, e in self.extras do
			self:updateExtra(e, now)
		end
		return
	end
	local limbs = self:pose(now)
	self.limbs = limbs
	local cabUT = limbs.UpperTorso
	for _, u in self.units do
		local cf = self:unitAt(u, now, limbs)
		u.cf = cf
		if u.d.cab then
			cabUT = cf * u.main.rel:Inverse()
		end
		local hit = now - u.t1
		for _, m in u.list do
			m.part.CFrame = cf * m.toMain
			if hit > 0 and not m.sized then
				m.part.Size = crush(m.size, hit)
				m.sized = hit > 0.7
			end
		end
	end
	self.cabUT = cabUT
	local s = self.s
	-- 사람: 운전실 안에 웅크림 → 앞창을 밀고 나옴
	local out = smooth((now - LUNGE) / 0.32)
	local bang = 0
	for i, t in BANGS do
		local q = now - t + 0.05
		if q > 0 and q < 0.3 then
			bang = math.max(bang, sin(math.pi * q / 0.3))
		end
	end
	local over = kick(now, LUNGE + 0.26, 0.12, 14, 6)
	local inside = CFrame.new(0, -0.22 * s * (1 - out), (0.95 * (1 - out) - 0.18 * bang * (1 - out) - over) * s) * CFrame.Angles(rad(-10 * (1 - out)), 0, 0)
	local man = cabUT * inside
	local back = limbs.UpperTorso:Inverse()
	for _, m in self.man do
		m.part.CFrame = man * m.rel
	end
	for _, m in self.head do
		m.part.CFrame = man * (back * limbs.Head) * m.rel
	end
	local seen = now >= PLATE_OFF
	if self.seen ~= seen then
		self.seen = seen
		for _, m in self.head do
			m.part.LocalTransparencyModifier = if seen then 0 else 1 -- 철판에 가려진 동안은 안 보이는 게 맞음 (숙인 안전모가 밑으로 삐져나옴)
		end
	end
	self.headCf = man * (back * limbs.Head)
	-- 왼팔: 옆창 안쪽 → 뚫고 나옴
	local a = smooth((now - ARM_OUT) / 0.16)
	local tuck = cabUT * CFrame.new(0.85 * s * (1 - a), 0.1 * s * (1 - a), 0.1 * s * (1 - a))
	for _, m in self.arm do
		m.part.CFrame = tuck * (back * limbs[m.limb]) * m.rel
	end
	for _, m in self.parts do
		if m.loose then
			m.part.CFrame = limbs[m.limb] * m.rel
		end
	end
	self:updatePlate(now, cabUT)
	for _, e in self.extras do
		self:updateExtra(e, now)
	end
end

---------------------------------------------------------------- 그 밖의 고철

-- 앞창을 막은 철판 (고철 조각 WindowPlate). 안에서 치면 부풀고, 끝에 뜯겨 카메라 옆으로 날아감
local PLATE = CFrame.new(-0.14, 0.80, -1.04) * CFrame.Angles(rad(-7), 0, rad(1.5))
function Body:updatePlate(now: number, cabUT: CFrame)
	local p = self.plate
	if not p then
		return
	end
	local s = self.s
	local home = cabUT * CFrame.new(PLATE.Position * s) * PLATE.Rotation
	if now < PLATE_OFF then
		local push, tilt = 0, 0
		for i, t in BANGS do
			local q = now - t
			if q > 0 then
				local k = if i > 3 then 1 else 0.35
				push += k * (0.30 * exp(-10 * q) * sin(math.min(q * 40, math.pi)))
				if i > 3 then
					tilt += rad(5.5) * smooth(q / 0.07) -- 칠 때마다 한쪽이 들림
					push += 0.07 * smooth(q / 0.07)
				end
			end
		end
		self.plateCf = home * CFrame.new(0, 0, -push * s) * CFrame.new(1.0 * s, 0, 0) * CFrame.Angles(0, -tilt, tilt * 0.3) * CFrame.new(-1.0 * s, 0, 0)
		p.CFrame = self.plateCf
		return
	end
	-- 뜯겨 나감: 카메라 오른쪽 아래로 돌며 날아가 땅에 눕는다 (착지 자리를 미리 구해 튀지 않게)
	local o = self.o
	local u = now - PLATE_OFF
	local fly = self.fly
	if not fly then
		local from = self.plateCf or home
		local v = o.L * 34 - o.R * 17 * (o.plateSide or 1) + Vector3.yAxis * 7
		local g, time = 60, 0.8
		local floor = o.F.Y
		for _ = 1, 3 do
			floor = o.groundAt(from.Position + Vector3.new(v.X, 0, v.Z) * time) + 0.35
			time = (v.Y + math.sqrt(math.max(0, v.Y * v.Y + 2 * g * (from.Y - floor)))) / g
		end
		fly = { from = from, v = v, g = g, time = math.max(time, 0.2), rest = CFrame.new(from.X + v.X * time, floor, from.Z + v.Z * time) * CFrame.Angles(rad(90), 0, 0.6) }
		self.fly = fly
	end
	if u >= fly.time then
		local b = u - fly.time
		local hop = math.max(0, 8 * b - 40 * b * b)
		p.CFrame = CFrame.new(0, hop, 0) * fly.rest * CFrame.Angles(hop * 0.3, 0, 0)
		return
	end
	local pos = fly.from.Position + fly.v * u - Vector3.yAxis * (0.5 * fly.g * u * u)
	local spin = fly.from.Rotation * CFrame.Angles(-u * 7.5, u * 3.2, u * 2)
	p.CFrame = CFrame.new(pos) * spin:Lerp(fly.rest.Rotation, smooth((u / fly.time - 0.45) / 0.55))
end

local EXTRA = {
	-- 무너진 크레인 줄기: 운전실 뒤로 길게 누워 있음 (끌리다 멈춤)
	{ "BoomLong", 138, 26, { 90, 62, 12 }, 1.35 }, { "BoomLong", 118, 36, { 88, 70, -8 }, 1.35 }, { "BoomShort", 178, 27, { 84, -30, 20 }, 1.25 },
	{ "IBeam", -158, 21, { 90, 36, 90 }, 1.1 }, { "IBeam", -108, 27, { 88, -50, 60 }, 1.0 }, { "Drum", -138, 23, { 90, 12, 0 }, 1.0 }, { "Drum", 150, 24, { 0, 0, 5 }, 1.0 },
	{ "Corrugated", -122, 20, { 84, 10, 0 }, 1.2 }, { "Corrugated", 176, 18, { 80, 70, 0 }, 1.0 }, { "Cable", -90, 26, { 0, 0, 4 }, 1.1 }, { "Panel", 106, 28, { 86, 0, 30 }, 1.1 },
	{ "Rebars", 142, 18, { 90, -20, 0 }, 1.0 }, { "Pipe", -168, 15, { 90, 80, 0 }, 1.0 }, { "BoomShort", -84, 31, { 90, 20, 0 }, 1.2 }, { "Panel", -150, 29, { 78, 50, 0 }, 1.2 },
	-- 날아와 몸에 부딪히고 떨어짐: hit = { 때리는 시각, 높이, 앞뒤 각도 }
	{ "Panel", -52, 12, { 90, 0, 0 }, 0.42, hit = { 2.53, 3.5 } }, { "Pipe", 64, 18, { 90, 10, 0 }, 0.8, hit = { 2.68, 5 } }, { "Corrugated", 100, 12, { 88, 40, 0 }, 0.42, hit = { 2.87, 6 } },
	{ "Pulley", -74, 17, { 86, 0, 0 }, 0.9, hit = { 2.98, 6.5 } }, { "Panel", -104, 23, { 88, 30, 0 }, 0.8, hit = { 3.91, 11 } }, { "Panel", 56, 15, { 88, 0, 0 }, 0.5, hit = { 3.99, 12 } },
	{ "Rebars", 128, 26, { 90, 40, 0 }, 0.75, hit = { 4.1, 13 } }, { "Corrugated", 80, 27, { 86, 20, 0 }, 0.7, hit = { 4.45, 14 } }, { "Corrugated", 92, 14, { 90, 0, 0 }, 0.38, hit = { 4.56, 11 } },
	{ "Pulley", 108, 20, { 88, 0, 0 }, 1.0, hit = { 4.73, 10 } }, { "Pipe", -96, 19, { 90, 60, 0 }, 0.85, hit = { 4.93, 12 } }, { "Panel", -60, 16, { 90, 0, 0 }, 0.46, hit = { 5.26, 13 } },
	{ "Pipe", -88, 14, { 90, 50, 0 }, 0.6, hit = { 5.51, 10 } }, { "Panel", 38, 11, { 90, 20, 0 }, 0.4 }, { "Corrugated", -30, 10, { 90, 70, 0 }, 0.45 }, { "Panel", 158, 11, { 90, 0, 0 }, 0.36 },
}

function Body:buildExtras()
	local o, s = self.o, self.s
	local src = o.scrap
	if not src then
		return
	end
	local function get(name: string, scale: number)
		local t = src:FindFirstChild("CS_" .. name)
		if not t then
			return nil
		end
		local c = t:Clone()
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
		c.Size = t.Size * s * scale
		c.Parent = o.parent
		return c
	end
	self.plate = get("WindowPlate", 1.14)
	for i, x in EXTRA do
		local p = get(x[1], x[5])
		if p then
			local r = x[4]
			local rest = self:lay(p.Size, x[2], x[3], CFrame.Angles(0, rad(r[2]), 0) * CFrame.Angles(rad(r[1]), 0, rad(r[3])))
			local e = { part = p, rest = rest, seed = i * 5.1, w = p.Size.Magnitude / 6, hit = x.hit }
			local toC = Vector3.new(o.F.X - rest.X, 0, o.F.Z - rest.Z)
			if x.hit then
				local dir = -toC.Unit -- 온 쪽
				e.t1, e.t0 = x.hit[1], x.hit[1] - 0.62 - (i % 4) * 0.05
				e.at = CFrame.new(o.F + dir * 3.4 + Vector3.yAxis * x.hit[2]) * CFrame.Angles(i, i * 2.1, i * 0.7)
				-- 튕겨 떨어지는 길
				local side = Vector3.yAxis:Cross(dir) * (if i % 2 == 0 then 1 else -1)
				e.vel = dir * (5 + i % 5) + side * (4 + i % 4) + Vector3.yAxis * (6 + i % 6)
				local fall = 0
				local y0 = e.at.Y
				local land = e.at.Position + e.vel * 0.7
				local floor = o.groundAt(land)
				local vy, g = e.vel.Y, 90
				fall = (vy + math.sqrt(math.max(0, vy * vy + 2 * g * (y0 - floor)))) / g
				land = e.at.Position + Vector3.new(e.vel.X, 0, e.vel.Z) * fall
				e.fall, e.g = fall, g
				local h = math.min(p.Size.X, p.Size.Y, p.Size.Z) / 2
				e.land = CFrame.new(land.X, floor + h * 0.9, land.Z) * CFrame.Angles(0, i * 1.7, 0) * (if p.Size.Y <= p.Size.Z then CFrame.identity else CFrame.Angles(rad(90), 0, 0))
			else
				-- 안쪽으로 조금 끌려오다 멈춤
				e.t0, e.t1 = 1.6 + (i % 5) * 0.2, 3.7
				e.slide = toC.Unit * math.min(4.5, toC.Magnitude * 0.18)
				local to = rest.Position + e.slide
				e.slide += Vector3.yAxis * (o.groundAt(to) - o.groundAt(rest.Position))
			end
			table.insert(self.extras, e)
		end
	end
end

function Body:updateExtra(e, now: number)
	if e.done then
		return
	end
	local p = e.part
	local shaken = rattle(now, e.seed, self.o.cut, e.w)
	local calm = 1 - smooth((now - 5.22) / 0.58) -- 다 붙으면 마당이 잠잠해짐
	if not e.hit then
		local x = clamp((now - e.t0) / (e.t1 - e.t0), 0, 1)
		-- 덜컥덜컥 끊어 끌림
		local k = (math.floor(x * 5) + smooth((x * 5 % 1) / 0.55)) / 5
		p.CFrame = (e.rest + e.slide * math.min(k, 1)) * CFrame.identity:Lerp(shaken, calm)
		if calm <= 0 then
			e.done = true
		end
		return
	end
	if now < e.t0 then
		p.CFrame = e.rest * shaken
	elseif now < e.t1 then
		local x = (now - e.t0) / (e.t1 - e.t0)
		p.CFrame = travel(e.rest * CFrame.identity:Lerp(shaken, 1 - smooth(x / 0.3)), e.at, x, 3, false, 1, e.seed, self.o.F.Y + 0.2)
	else
		local u = now - e.t1
		if u < e.fall then
			local pos = e.at.Position + Vector3.new(e.vel.X * u, e.vel.Y * u - 0.5 * e.g * u * u, e.vel.Z * u)
			pos += Vector3.yAxis * (e.land.Y - (e.at.Y + e.vel.Y * e.fall - 0.5 * e.g * e.fall * e.fall)) * (u / e.fall)
			p.CFrame = CFrame.new(pos) * e.at.Rotation:Lerp(e.land.Rotation, smooth(u / e.fall))
		else
			-- 한 번 튀고 눕는다
			local b = u - e.fall
			local hop = math.max(0, 9 * b - 45 * b * b)
			p.CFrame = CFrame.new(0, hop, 0) * e.land * CFrame.Angles(hop * 0.25, 0, hop * 0.2)
			if b > 0.25 then
				p.CFrame = e.land
				e.done = true
			end
		end
	end
end

function Body:setEyes(k: number)
	if self.eyes then
		self.eyes.part.Color = Color3.fromRGB(12, 7, 5):Lerp(self.eyes.color, clamp(k, 0, 1))
	end
end

-- 보스 메쉬 복제만 지움 (고철은 마당에 남음)
function Body:dropBoss()
	for _, m in self.parts do
		m.part:Destroy()
	end
	table.clear(self.parts)
	self.gone = true
end

return Body
