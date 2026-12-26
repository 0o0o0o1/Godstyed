--!nonstrict
-- 보스 등장 "차원 균열" 연출의 카메라 샷 + 도입부 화면 찢김 (2026-12-26, 문제 8·10). Rift 본체가 부른다.
-- 약속: 저장소 docs/handoff/보스연출_나눠하기.md / 정한 수치: docs/handoff/보스연출_4_카메라도입부.md
--   step(now, dt)   도입부: 화면 가운데에 보스 균열과 같은 틈이 그어지고 → 두 번 뜯기며 벌어지고 → 검은 속이 화면을 삼켜 암전으로 이어짐
--   camera(now, dt) eye, look, fov, roll (BACK 뒤 화면이 까맣게 닫힐 때까지 샷 4 그대로. 내 시점으로 돌아가는 컷은 본체). 흔들림은 본체가 더한다
--   샷 2 틈  = 정면·눈높이, 틈이 띠 사이를 채움 / 샷 3 걸음 = 옆·위에서 내려다보며 옆으로 돎 / 샷 4 포효 = 반대쪽 땅바닥에서 올려다봄
-- 틈은 그림이 아니라 선·띠로 그린다 (첫 실행에 그림이 늦게 떠도 비지 않고, 크게 늘려도 흐리지 않음). 크기는 모두 화면 높이 비율.

local Shots = {}

-- 색은 균열 플립북과 같은 결 (흰 주황 → 주황 → 검붉음 → 검정)
local HOT = Color3.fromRGB(255, 206, 172)
local EDGE = Color3.fromRGB(255, 104, 58)
local DEEP = Color3.fromRGB(112, 16, 12)
local VOID = Color3.fromRGB(8, 0, 3)
local BLACK = Color3.new(0, 0, 0)

-- 도입부 시간 (초)
local LINE, TUG1, TUG2, GULP, FULL = 0.25, 0.52, 0.82, 0.92, 1.08
local POINTS = 41 -- 틈 가장자리 꺾임점 (Path2D 는 50개까지)
local STRIPS = 90 -- 틈 속을 채우는 가로 띠
local HALF_LEN = 0.66 -- 다 그어졌을 때 틈 반 길이 (화면 높이 비율, 0.5 보다 커서 위아래로 빠져나감)

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end

local function lerp(a: number, b: number, k: number): number
	return a + (b - a) * k
end

local function easeOut(x: number): number
	return 1 - (1 - clamp01(x)) ^ 3
end

local function easeInOut(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end

local function create(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		inst[k] = v
	end
	inst.Parent = parent
	return inst
end

---------------------------------------------------------------- 도입부: 화면에 그어지는 틈

local function buildTear(gui: ScreenGui)
	local rng = Random.new()
	local holder = create("Frame", { Name = "RiftTear", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 0 }, gui)
	local t = { holder = holder, strips = {}, pts = {}, edges = {}, branches = {}, embers = {} }

	-- 가운데 선: 위아래로 조금 기울고 들쭉날쭉. l·r = 양쪽이 벌어지는 정도 (크고 느린 굴곡 → 균열 그림처럼 불규칙),
	--   jl·jr = 벌어져도 커지지 않는 잔 뜯김 (비율로 키우면 만화 같은 톱니가 됨)
	local wander, sl, sr = 0, rng:NextNumber() * 50, rng:NextNumber() * 50
	local function bulge(i: number, seed: number): number
		return math.clamp(1 + 0.55 * math.noise(i * 0.16, seed) + 0.22 * math.noise(i * 0.43, seed + 9), 0.72, 1.4)
	end
	for i = 1, POINTS do
		local v = (i - 1) / (POINTS - 1) * 2 - 1
		wander = wander * 0.72 + (rng:NextNumber() - 0.5) * 0.05
		t.pts[i] = {
			v = v,
			c = -0.07 * v + wander,
			l = bulge(i, sl),
			r = bulge(i, sr),
			jl = (rng:NextNumber() - 0.5) * 0.03,
			jr = (rng:NextNumber() - 0.5) * 0.03,
		}
	end

	for i = 1, STRIPS do
		local f = create("Frame", { Name = "S", BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, Visible = false, ZIndex = -3 }, holder)
		t.strips[i] = { frame = f, grad = create("UIGradient", {}, f) }
	end

	local function path(name: string, color: Color3, thick: number, alpha: number, z: number)
		local p = create("Path2D", { Name = name, Color3 = color, Thickness = 1, Visible = false, ZIndex = z }, holder)
		local g = create("UIGradient", { Color = ColorSequence.new(color), Transparency = NumberSequence.new(alpha) }, p)
		return { path = p, grad = g, thick = thick, alpha = alpha }
	end
	-- 가장자리 빛: 넓고 옅은 것부터 가는 심까지 겹침
	for _, side in { "l", "r" } do
		table.insert(t.edges, {
			side = side,
			layers = {
				path("Glow", DEEP, 0.075, 0.86, -2),
				path("Glow", EDGE, 0.042, 0.84, -2),
				path("Glow", EDGE, 0.02, 0.62, -1),
				path("Core", HOT, 0.0065, 0, 0),
			},
		})
	end

	-- 옆으로 번지는 잔금 (끝으로 갈수록 옅어짐)
	for i = 1, 7 do
		local sgn = if i % 2 == 0 then 1 else -1
		local at = math.floor(lerp(8, POINTS - 7, (i - 0.5) / 7) + 0.5)
		local pts, x, y = { Vector2.zero }, 0, 0
		local slope = (rng:NextNumber() - 0.5) * 1.3
		for _ = 1, 5 do
			x += sgn * (0.018 + rng:NextNumber() * 0.035)
			y += slope * 0.03 + (rng:NextNumber() - 0.5) * 0.04
			table.insert(pts, Vector2.new(x, y))
		end
		local layers = { path("Branch", EDGE, 0.016, 0.7, -2), path("Branch", HOT, 0.0036, 0.05, -1) }
		for _, l in layers do
			l.grad.Rotation = if sgn > 0 then 0 else 180
			l.grad.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, l.alpha), NumberSequenceKeypoint.new(0.5, l.alpha), NumberSequenceKeypoint.new(1, 1) })
			l.grad.Color = ColorSequence.new(HOT, EDGE)
		end
		table.insert(t.branches, { at = at, sgn = sgn, pts = pts, layers = layers, t0 = (if i <= 3 then TUG1 else TUG2 - 0.12) + rng:NextNumber() * 0.1 })
	end

	-- 뜯길 때 튀는 불티
	for i = 1, 22 do
		local sgn = if i % 2 == 0 then 1 else -1
		local f = create("Frame", { Name = "Ember", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = HOT:Lerp(EDGE, rng:NextNumber()), BorderSizePixel = 0, Visible = false, ZIndex = 0 }, holder)
		table.insert(t.embers, {
			frame = f,
			sgn = sgn,
			at = rng:NextInteger(9, POINTS - 8),
			t0 = (if i <= 9 then TUG1 else TUG2) + rng:NextNumber() * 0.05,
			vel = Vector2.new(sgn * (0.25 + rng:NextNumber() * 0.7), (rng:NextNumber() - 0.65) * 0.7),
			size = 0.0025 + rng:NextNumber() * 0.004,
			life = 0.3 + rng:NextNumber() * 0.3,
		})
	end
	t.black = create("Frame", { Name = "Black", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLACK, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 0 }, holder)
	return t
end

local function updateTear(t, now: number)
	local abs = t.holder.AbsoluteSize
	local H = math.max(abs.Y, 1)
	local aspect = abs.X / H
	if now >= FULL then
		-- 다 삼킴: 검은 화면으로 두고 나머지는 끔 (암전이 끝날 때 통째로 지워짐)
		if not t.full then
			t.full = true
			for _, c in t.holder:GetChildren() do
				if c ~= t.black then
					c.Visible = false
				end
			end
			t.black.BackgroundTransparency = 0
		end
		return
	end
	if now < LINE then
		return
	end

	-- 길이·벌어짐 (화면 높이 비율)
	local reach = 0.72 * easeOut((now - LINE) / 0.24) + 0.28 * easeOut((now - TUG1) / 0.16)
	local open = 0.0025 * clamp01((now - LINE) / 0.1)
		+ 0.034 * easeOut((now - TUG1) / 0.13)
		+ 0.014 * clamp01((now - TUG1) / (TUG2 - TUG1))
		+ 0.075 * easeOut((now - TUG2) / 0.12)
	local gulp = clamp01((now - GULP) / (FULL - GULP - 0.02)) ^ 2.4
	local dim = easeInOut((gulp - 0.25) / 0.6) -- 삼킬 때 붉은 결이 검정으로 가라앉음
	local gulpW = gulp * (aspect / 2 + 0.35) / 0.72

	local ys, xl, xr = {}, {}, {}
	for i, p in t.pts do
		local breathe = 1 + 0.1 * math.noise(now * 7, i * 0.7)
		local w = open * (1 - math.abs(p.v) ^ 1.8) * breathe + gulpW
		ys[i] = 0.5 + p.v * HALF_LEN * reach
		local jag = math.min(1, w / 0.05)
		xl[i] = p.c - w * p.l + p.jl * jag
		xr[i] = p.c + w * p.r + p.jr * jag
	end
	local function ux(x: number): number
		return 0.5 + x / aspect
	end

	-- 속: 가로 띠마다 가장자리 빛 → 검붉음 → 검정, 가운데엔 위로 흐르는 결
	local seg, glowW = 1, 0.03
	for i, s in t.strips do
		local y = (i - 0.5) / STRIPS
		local f = s.frame
		while seg < POINTS - 1 and ys[seg + 1] < y do
			seg += 1
		end
		if y < ys[1] or y > ys[POINTS] then
			f.Visible = gulp > 0.05
			if f.Visible then
				-- 틈 끝보다 바깥 줄 (삼킬 때만)
				local e = if y < ys[1] then 1 else POINTS
				f.Position, f.Size = UDim2.fromScale(ux(xl[e]), (i - 1) / STRIPS), UDim2.new((xr[e] - xl[e]) / aspect, 0, 1 / STRIPS, 1)
			end
			continue
		end
		local k = clamp01((y - ys[seg]) / math.max(ys[seg + 1] - ys[seg], 1e-4))
		local a, b = lerp(xl[seg], xl[seg + 1], k), lerp(xr[seg], xr[seg + 1], k)
		local w = math.max(b - a, 1e-4)
		f.Visible = true
		f.Position = UDim2.fromScale(ux(a), (i - 1) / STRIPS)
		f.Size = UDim2.new(w / aspect, 0, 1 / STRIPS, 1) -- 1픽셀 겹쳐 줄 사이가 비지 않게
		local e = math.min(glowW / w, 0.3)
		local function streak(n: number): Color3
			local v = clamp01(0.35 + math.noise(y * 5 + now * 4, n * 3.7, now * 1.5) * 1.1)
			return VOID:Lerp(DEEP, v * 0.75):Lerp(BLACK, dim)
		end
		local deep = DEEP:Lerp(BLACK, dim)
		s.grad.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, HOT),
			ColorSequenceKeypoint.new(e * 0.3, EDGE),
			ColorSequenceKeypoint.new(e, deep),
			ColorSequenceKeypoint.new(e + (0.5 - e) * 0.45, streak(1)),
			ColorSequenceKeypoint.new(0.5, streak(2)),
			ColorSequenceKeypoint.new(1 - e - (0.5 - e) * 0.45, streak(3)),
			ColorSequenceKeypoint.new(1 - e, deep),
			ColorSequenceKeypoint.new(1 - e * 0.3, EDGE),
			ColorSequenceKeypoint.new(1, HOT),
		})
	end

	-- 가장자리 빛 (천천히 숨 쉬듯, 번쩍이지 않게)
	local flow = 0.92 + 0.08 * math.noise(now * 6, 9)
	for _, e in t.edges do
		local xs = if e.side == "l" then xl else xr
		local cps = table.create(POINTS)
		for i = 1, POINTS do
			cps[i] = Path2DControlPoint.new(UDim2.fromScale(ux(xs[i]), ys[i]))
		end
		for _, l in e.layers do
			l.path.Visible = true
			l.path.Thickness = math.max(1, l.thick * H * flow)
			l.path:SetControlPoints(cps)
		end
	end

	for _, b in t.branches do
		local k = easeOut((now - b.t0) / 0.22)
		if k <= 0 then
			continue
		end
		local ox, oy = if b.sgn > 0 then xr[b.at] else xl[b.at], ys[b.at]
		local cps, n = {}, k * (#b.pts - 1)
		for i, p in b.pts do
			local q = p
			if i - 1 > n then
				q = b.pts[i - 1]:Lerp(p, clamp01(n - (i - 2)))
			end
			table.insert(cps, Path2DControlPoint.new(UDim2.fromScale(ux(ox + q.X), oy + q.Y)))
			if i - 1 > n then
				break
			end
		end
		for _, l in b.layers do
			l.path.Visible = true
			l.path.Thickness = math.max(1, l.thick * H)
			l.path:SetControlPoints(cps)
		end
	end

	for _, e in t.embers do
		local age = now - e.t0
		local f = e.frame
		if age < 0 or age > e.life then
			f.Visible = false
			continue
		end
		if not e.from then
			e.from = Vector2.new(if e.sgn > 0 then xr[e.at] else xl[e.at], ys[e.at])
		end
		local travel = (1 - math.exp(-age * 3.5)) / 3.5
		local pos = e.from + e.vel * travel + Vector2.new(0, 0.5 * age * age)
		local v = Vector2.new(e.vel.X * math.exp(-age * 3.5), e.vel.Y * math.exp(-age * 3.5) + age)
		f.Visible = true
		f.Position = UDim2.fromScale(ux(pos.X), pos.Y)
		f.Size = UDim2.fromScale(e.size * (1.5 + v.Magnitude * 5) / aspect, e.size)
		f.Rotation = math.deg(math.atan2(v.Y, v.X))
		f.BackgroundTransparency = math.max((age / e.life) ^ 2, dim)
	end
end

---------------------------------------------------------------- 카메라

-- 가로가 좁은 화면(4:3·세로)에서도 좌우가 잘리지 않게 시야각을 넓힘
local function fitFov(camera: Camera, fov: number): number
	local vp = camera.ViewportSize
	local aspect = vp.X / math.max(vp.Y, 1)
	if aspect >= 1.5 then
		return fov
	end
	return math.min(85, math.deg(2 * math.atan(math.tan(math.rad(fov / 2)) * 1.5 / math.max(aspect, 0.4))))
end

-- point 가 화면 세로 ny 자리(-1 아래 ~ 1 위)에 오도록 볼 곳을 정함
local function aim(eye: Vector3, point: Vector3, fov: number, ny: number): Vector3
	local d = point - eye
	local flat = Vector3.new(d.X, 0, d.Z)
	local pitch = math.atan2(d.Y, flat.Magnitude) - math.atan(ny * math.tan(math.rad(fov / 2)))
	pitch = math.clamp(pitch, -1.3, 1.3)
	return eye + (flat.Unit * math.cos(pitch) + Vector3.yAxis * math.sin(pitch)) * 50
end

function Shots.new(ctx)
	local T, L, R, U, F, C = ctx.T, ctx.L, ctx.R, ctx.U, ctx.F, ctx.C
	local camera: Camera = ctx.camera
	local riftH = ctx.size.Y
	local tear, light = nil, nil
	local solved = {}
	local fired = {}
	local self = {}

	local function dropTear()
		if tear then
			tear.holder:Destroy()
			tear = nil
		end
		if light then
			light:Destroy()
			light = nil
		end
	end

	local function shakeOnce(name: string, at: number, now: number, amount: number)
		if not fired[name] and now >= at then
			fired[name] = true
			ctx.shake(amount)
		end
	end

	function self:step(now: number, _dt: number)
		if now >= T.CUT then
			dropTear()
			return
		end
		if now < 0 or fired.dead then
			return
		end
		if not tear then
			tear = buildTear(ctx.lb.gui)
			-- 틈의 빛이 내 캐릭터와 땅에 비침
			light = create("Part", { Name = "TearLight", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one * 0.2, CFrame = ctx.savedCf * CFrame.new(0, 0, -5) }, ctx.temp)
			create("PointLight", { Color = EDGE, Range = 26, Brightness = 0, Shadows = false }, light)
		end
		shakeOnce("line", LINE, now, 0.3)
		shakeOnce("tug1", TUG1, now, 0.5)
		shakeOnce("tug2", TUG2, now, 0.65)
		light.PointLight.Brightness = 0.7 * easeOut((now - LINE) / 0.2) + 1.1 * easeOut((now - TUG1) / 0.15) + 1.4 * easeOut((now - TUG2) / 0.15)
		local ok, err = pcall(updateTear, tear, now)
		if not ok then
			fired.dead = true
			dropTear()
			error(err, 0)
		end
	end

	-- 도는 자리: 기준점에서 보스가 보는 쪽 앞, 옆으로 deg 도, 거리 dist, 높이 h
	local function around(base: Vector3, side: number, deg: number, dist: number, h: number): Vector3
		local a = math.rad(deg)
		return base + (L * math.cos(a) + R * side * math.sin(a)) * dist + U * h
	end

	-- 후보를 좋은 순서대로 보고 처음~끝 길이 모두 트인 첫 자리, 없으면 가장 많이 트인 자리 (막힌 만큼 당김).
	-- 샷을 시작할 때 한 번만 (연출 0초엔 먼 자리의 건물이 아직 안 불러와져 가림 검사가 헛통과함)
	local function solve(target: Vector3, cands)
		local best, bestFree
		for _, c in cands do
			local free = 1
			for _, k in { 0, 0.5, 1 } do
				local _, f = ctx.clearSpot(target, c.at(k), ctx.params)
				free = math.min(free, f)
			end
			if free >= 0.97 then
				return { at = c.at, target = target, free = 1, info = c }
			end
			if not bestFree or free > bestFree then
				best, bestFree = c, free
			end
		end
		return { at = best.at, target = target, free = bestFree, info = best }
	end
	local function spot(s, k: number): Vector3
		local p = s.at(k)
		return if s.free >= 1 then p else s.target + (p - s.target) * s.free
	end
	-- (옆 방향 × 각도 배율 × 높이 더하기) 후보. 바라던 쪽을 먼저
	local function candidates(sides, degMuls, lifts, make)
		local list = {}
		for _, lift in lifts do
			for _, mul in degMuls do
				for _, side in sides do
					table.insert(list, { side = side, mul = mul, lift = lift, at = make(side, mul, lift) })
				end
			end
		end
		return list
	end

	-- 샷 2: 정면 눈높이. k = 0 (먼 쪽) ~ 1 (가까운 쪽)
	local function solve2()
		return solve(C + U * riftH * 0.45, candidates({ 1, -1 }, { 1, 2.2, 0.2 }, { 0, 5, 11 }, function(side, mul, lift)
			return function(k)
				return around(C, side, 9 * mul, riftH * lerp(1.5, 1.14, k), riftH * 0.2 + lift)
			end
		end))
	end
	-- 샷 2 앞부분: 셔터 코앞, 샷 2 와 같은 쪽
	local function solveClose()
		local want = solved.s2.info.side
		return solve(C + U * riftH * 0.4, candidates({ want, -want }, { 1, 0.3, 2 }, { 0 }, function(side, mul)
			return function(k)
				return around(C, side, 11 * mul, riftH * lerp(0.8, 0.64, k), riftH * 0.13)
			end
		end))
	end
	-- 샷 3: 샷 2 반대쪽 위에서 내려다봄. 보스가 틈을 다 나올 때까지는 틈 앞쪽에 머물고, 그 뒤 옆으로 돎
	--   (옆에서 보면 틈 판 뒤에 있는 보스가 틈 밖 허공에 비침)
	local function solve3()
		local want = -(solved.s2 and solved.s2.info.side or 1)
		return solve(F + U * 12, candidates({ want, -want }, { 1, 0.75, 1.2 }, { 0, -6, 6 }, function(side, mul, lift)
			return function(k)
				local a = around(C, side, 25 * mul, 32, 21 + lift)
				local b = around(F, side, 45 * mul, 35, 15 + lift)
				return a:Lerp(b, k) + (L * 5) * math.sin(math.pi * k) -- 곧게 가로지르지 않고 둥글게
			end
		end))
	end
	-- 샷 4: 다시 반대쪽, 땅바닥에서 올려다봄. 샷 2 와 같은 쪽이라 각도를 크게 벌림 (20도였을 때 샷 2 와 같은 건물이 배경에 나왔음)
	local function solve4()
		local want = -(solved.s3 and solved.s3.info.side or -1)
		return solve(F + U * 9, candidates({ want, -want }, { 1, 0.8, 1.2 }, { 0, 3, 8 }, function(side, mul, lift)
			return function(k)
				return around(F, side, 44 * mul, lerp(31, 27, k), 3 + lift)
			end
		end))
	end

	function self:camera(now: number, dt: number)
		if now >= T.CUT then
			dropTear()
		end
		if now < FULL + 0.02 and now < T.CUT then
			-- 내 시점: 틈 쪽으로 천천히 빨려 들어감
			local cf = ctx.savedCf
			local k = easeInOut(now / FULL)
			local pull = easeOut((now - TUG2) / 0.25)
			local eye = cf.Position + cf.LookVector * (0.5 * k + 0.7 * pull)
			return eye, eye + cf.LookVector * 50, ctx.savedFov - 7 * k - 5 * pull, math.rad(-1.2 * k - 1.3 * pull)
		elseif now < T.RISE then
			-- 암전 동안 벌써 여기 있음. 화면이 밝아지기 직전에 가림을 한 번 더 봄 (그사이 맵이 불러와짐)
			if not solved.s2 or (not solved.s2b and now >= T.CUT - 0.1) then
				solved.s2b = solved.s2 ~= nil
				solved.s2, solved.sc = solve2(), nil
			end
			if now < T.BURST then
				-- 2-가 터지기 전: 낮은 자리에서 셔터를 화면 가득, 조여 들어감. 땅·풀은 카메라가 온 뒤 1초 넘게(약 2.4초까지) 걸려 제 모습이 되므로
				--   지평선을 아래 검은 띠(화면 1/10) 밑에 둬 땅이 안 보이게 하고, 넓은 샷은 섬광 속에서 컷
				solved.sc = solved.sc or solveClose()
				local c = easeInOut((now - T.CUT) / (T.BURST - T.CUT))
				local eye = spot(solved.sc, c)
				local fov = fitFov(camera, 42)
				local ahead = Vector3.new(C.X - eye.X, 0, C.Z - eye.Z).Magnitude
				local low = Vector3.new(C.X, eye.Y + ahead * math.tan(math.rad(2.5)), C.Z) -- 띠 바로 위에 올 점 (지평선보다 2.5도 위)
				return eye, aim(eye, low, fov, -0.8), fov, math.rad(1.2 * solved.sc.info.side * (1 - c))
			end
			-- 2-나 터지면 넓은 샷: 밀려났다가 다시 천천히 다가감
			local k = lerp(0.7, 0.35, easeOut((now - T.BURST) / 0.3)) + 0.65 * easeInOut((now - T.BURST - 0.2) / (T.RISE - T.BURST - 0.2))
			local eye = spot(solved.s2, k)
			local fov = fitFov(camera, 52)
			local settle = 1 - easeOut((now - T.BURST) / (T.RISE - T.BURST))
			return eye, aim(eye, C + U * riftH * 0.48, fov, 0), fov, math.rad(2.5 * solved.s2.info.side * settle)
		elseif now < T.HERO then
			solved.s3 = solved.s3 or solve3()
			local x = (now - T.RISE) / (T.HERO - T.RISE)
			local k = easeInOut((x - 0.42) / 0.58)
			local eye = spot(solved.s3, k)
			local fov = fitFov(camera, lerp(46, 50, k))
			-- 틈 가운데 → 걸어 나오는 보스 몸 가운데 (판을 넘은 만큼만 따라감, 걸음의 흔들림은 빼고 앞뒤 자리만)
			local ahead = 0
			if ctx.model and ctx.model.Parent then
				ahead = math.clamp((ctx.model:GetPivot().Position - C):Dot(L), 0, (F - C):Dot(L))
			end
			local subject = C + L * ahead + U * 11.5
			solved.follow = if solved.follow then solved.follow:Lerp(subject, 1 - math.exp(-dt * 6)) else subject
			return eye, aim(eye, solved.follow, fov, 0), fov, 0
		end
		if not solved.s4 then
			solved.s4 = solve4()
			-- 얼굴 높이는 시작할 때 한 번만 (포효로 머리가 흔들려도 화면은 안 흔들림)
			local ok, head = pcall(ctx.bossHead)
			solved.headY = math.clamp(if ok and typeof(head) == "Vector3" then head.Y - F.Y else 17, 9, 28)
		end
		local k = easeOut((now - T.HERO) / (T.BACK - T.HERO))
		local eye = spot(solved.s4, k)
		local fov = fitFov(camera, 56)
		-- 아래 1/4 은 이름 카드 띠 → 얼굴을 화면 가운데보다 위에
		return eye, aim(eye, F + U * solved.headY, fov, 0.32), fov, math.rad(-1.5 * solved.s4.info.side)
	end

	function self:cleanup()
		dropTear()
	end

	return self
end

return Shots
