--!nonstrict
-- 공장 보스 등장 "고철이 모여 조립"의 카메라 샷과 이름 카드 (2026-12-26)
--   가림 검사는 Rift 의 것과 같은 방법 (그쪽 함수는 파일 안에만 있고 다른 세션이 고치는 중이라 따로 둠)

local TweenService = game:GetService("TweenService")
local Stage = {}

Stage.TITLE_BAR = 0.25

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end
local function smooth(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end
local function easeOut(x: number): number
	return 1 - (1 - clamp01(x)) ^ 3
end
local function lerp(a: number, b: number, k: number): number
	return a + (b - a) * k
end

---------------------------------------------------------------- 가림 검사

-- 나뭇잎은 CanQuery 가 꺼져 있어 따로 상자로 잰다
local function leafFree(target: Vector3, want: Vector3, params: RaycastParams): number
	local best = 1
	for _, p in workspace:QueryDescendants("MeshPart[CanQuery = false]") do
		if p.Anchored and p.Transparency < 0.9 and math.min(p.Size.X, p.Size.Y, p.Size.Z) > 2.5 and (p.Position - target).Magnitude < 110 then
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
	end
	return best
end

local function freeRatio(target: Vector3, want: Vector3, params: RaycastParams): number
	local d = want - target
	local len = d.Magnitude
	local hit
	for _ = 1, 6 do
		hit = workspace:Spherecast(target, 1.4, d, params)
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
		return 1
	end
	return math.max(4, math.min(if hit then hit.Distance else len, leaf * len) - 1.5) / len
end

-- 화면이 넓거나 좁아도 보스가 다 들어오게 (16:9 기준 세로 시야각)
local function fitFov(camera: Camera, fov: number): number
	local v = camera.ViewportSize
	local aspect = if v.Y > 0 then v.X / v.Y else 16 / 9
	if aspect >= 1.6 then
		return fov
	end
	return math.min(100, math.deg(2 * math.atan(math.tan(math.rad(fov / 2)) * math.min(1.6 / aspect, 1.9))))
end
-- point 가 화면 세로 ny(-1 아래 ~ 1 위) 에 오도록 볼 곳
local function aim(eye: Vector3, point: Vector3, fov: number, ny: number): Vector3
	local d = point - eye
	local flat = Vector3.new(d.X, 0, d.Z)
	local pitch = math.atan2(d.Y, flat.Magnitude) - math.atan(ny * math.tan(math.rad(fov / 2)))
	return eye + (flat.Unit * math.cos(pitch) + Vector3.yAxis * math.sin(pitch)) * 50
end

---------------------------------------------------------------- 샷

-- o: F L R camera params T headY savedCf savedFov body
-- 샷마다 { 끝나는 때, 옆(+ 보스 오른쪽), 각도, 거리 a→b, 높이 a→b, 보는 점(now), 화면 세로 자리, 시야각 a→b, 기울임 }
function Stage.new(o)
	local F, U = o.F, Vector3.yAxis
	local T = o.T
	local self = { solved = {} }
	local function around(side: number, deg: number, dist: number, h: number): Vector3
		local a = math.rad(deg)
		return F + (o.L * math.cos(a) + o.R * side * math.sin(a)) * dist + U * h
	end
	local function unitPos(id: string): Vector3
		local u = o.body and o.body.by[id]
		return if u and u.cf then u.cf.Position else F + U * 10
	end
	local shots = {
		-- 1 마당: 쓰러진 크레인과 고철. 낮고 넓게
		{ till = 1.95, side = -1, deg = 14, dist = { 29, 25 }, h = { 6.6, 5.6 }, fov = { 54, 50 }, ny = 0.02, look = function()
			return F + U * 3.2
		end, target = 4 },
		-- 2 발과 다리: 땅바닥에서
		{ till = 3.11, side = 1, deg = 24, dist = { 23, 19 }, h = { 2.0, 2.6 }, fov = { 54, 50 }, ny = -0.05, look = function(now)
			return F + U * lerp(3.0, 7.0, smooth((now - 2.2) / 0.84))
		end, target = 5, roll = 2 },
		-- 3 운전실: 솟구쳤다 떨어져 박힘. 처음엔 끌려오는 운전실을, 솟을 때 함께 올려다봄
		{ till = 4.17, side = -1, deg = 40, dist = { 30, 26 }, h = { 4.6, 3.8 }, fov = { 60, 58 }, ny = 0.05, look = function(now)
			local cab = unitPos("Cab")
			return (F + U * 10):Lerp(Vector3.new(cab.X, math.min(cab.Y, F.Y + 21), cab.Z), 0.55 * (1 - smooth((now - 3.7) / 0.33)))
		end, target = 11, roll = -2 },
		-- 4 갈고리 팔: 보스 오른쪽 앞, 어깨 아래에서
		{ till = 5, side = 1, deg = 47, dist = { 25, 22 }, h = { 6.5, 5.2 }, fov = { 56, 60 }, ny = 0.02, look = function(now)
			return F + o.R * 4.4 + U * lerp(13.5, 9.5, smooth((now - 4.29) / 0.53))
		end, target = 11, roll = 2.5 },
		-- 5 사람 팔과 확성기: 보스 왼쪽 앞
		{ till = 5.7, side = -1, deg = 44, dist = { 21, 17.5 }, h = { 9, 8 }, fov = { 52, 48 }, ny = 0, look = function()
			return F - o.R * 4.2 + U * 12
		end, target = 11, roll = -2 },
		-- 6 막힌 앞창 → 얼굴
		{ till = T.HERO, side = 1, deg = 9, dist = { 21, 12.5 }, h = { 13, 13.4 }, fov = { 40, 34 }, ny = 0.04, look = function(now)
			local head = o.body and o.body.headCf
			local cab = o.body and o.body.cabUT
			local win = if cab then (cab * CFrame.new(-0.1 * o.scale, 1.05 * o.scale, -1.0 * o.scale)).Position else F + U * 15
			return if head then win:Lerp((head * CFrame.new(-0.1 * o.scale, -0.35 * o.scale, -1.2 * o.scale)).Position, smooth((now - 6.4) / 0.38)) else win
		end, target = 14, soft = 7, push = function(now)
			-- 가만히 다가감 → 뜯겨 나갈 때 밀려남 → 눈빛으로 바짝
			return 0.55 * smooth((now - 5.7) / 0.7) - 0.22 * math.exp(-((now - 6.51) / 0.15) ^ 2) + 0.45 * smooth((now - 6.59) / 0.69)
		end },
		-- 7 다 선 보스: 땅에서 올려다봄 + 이름 카드
		{ till = math.huge, side = 1, deg = 27, dist = { 27, 22.5 }, h = { 2.8, 2.4 }, fov = { 56, 54 }, ny = 0.34, look = function()
			return F + U * o.headY
		end, target = 9, roll = 1.5, len = T.BACK - T.HERO },
	}
	self.armAt = shots[3].till
	local from = T.CUT
	for _, s in shots do
		s.from = from
		from = s.till
	end

	local function solve(s)
		local target = F + U * s.target
		local best, bestFree
		for _, lift in { 0, 4, 9 } do
			for _, mul in { 1, 0.5, 1.4 } do
				for _, side in { s.side, -s.side } do
					-- 팔 샷은 반대쪽으로 넘기면 팔이 안 보이므로 높이·각도만 바꿔 봄
					if side == s.side or not (s == shots[4] or s == shots[5]) then
						local free = 1
						for _, k in { 0, 1 } do
							free = math.min(free, freeRatio(target, around(side, s.deg * mul, s.dist[k + 1], s.h[k + 1] + lift), o.params))
						end
						if free >= 0.97 then
							return { side = side, mul = mul, lift = lift, free = 1, target = target }
						end
						if not bestFree or free > bestFree then
							best, bestFree = { side = side, mul = mul, lift = lift, free = free, target = target }, free
						end
					end
				end
			end
		end
		return best
	end

	function self:index(now: number): number
		for i, s in shots do
			if now < s.till then
				return i
			end
		end
		return #shots
	end
	-- 돌려줌: eye, look, fov, roll
	function self:camera(now: number, dt: number)
		local i = self:index(now)
		local s = shots[i]
		local c = self.solved[i]
		-- 첫 샷은 암전 동안 맵이 불러와지므로 밝아지기 직전에 한 번 더 봄
		if not c or (i == 1 and not self.again and now >= T.CUT - 0.1) then
			if i == 1 and c then
				self.again = true
			end
			c = solve(s)
			self.solved[i] = c
		end
		local x = clamp01((now - s.from) / (s.len or (s.till - s.from)))
		local k = if s.push then s.push(now) else (if i == #shots then easeOut(x) else x)
		local eye = around(c.side, s.deg * c.mul, lerp(s.dist[1], s.dist[2], k), lerp(s.h[1], s.h[2], k) + c.lift)
		if c.free < 1 then
			eye = c.target + (eye - c.target) * c.free
		end
		local look = s.look(now)
		-- 보는 곳은 부드럽게 따라감 (몸이 휘청여도 화면은 덜 흔들림)
		if self.shot ~= i then
			self.shot, self.at = i, look
		else
			self.at = self.at:Lerp(look, 1 - math.exp(-dt * (s.soft or 9)))
		end
		local fov = fitFov(o.camera, lerp(s.fov[1], s.fov[2], clamp01(k)))
		return eye, aim(eye, self.at, fov, s.ny), fov, math.rad((s.roll or 0) * c.side * s.side * (1 - 0.6 * x))
	end
	return self
end

---------------------------------------------------------------- 이름 카드 (아래 검은 띠 안)

local TITLE_FONT = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Bold)
local SMALL_FONT = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Regular)
local PAINT = Color3.fromRGB(236, 172, 62) -- 바랜 크레인 노랑

local function create(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		(inst :: any)[k] = v
	end
	inst.Parent = parent
	return inst
end
local function tween(inst: Instance, time: number, props, style: Enum.EasingStyle?)
	TweenService:Create(inst, TweenInfo.new(time, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end

function Stage.title(gui: ScreenGui, name: string, kicker: string, tagline: string)
	local view = workspace.CurrentCamera.ViewportSize
	local bar = Stage.TITLE_BAR
	local big = math.floor(math.min(view.Y * bar * 0.42, view.X * 0.8 / (0.6 * math.max(#name, 1))))
	local card = create("Frame", { Name = "TitleCard", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, bar), BackgroundTransparency = 1, ZIndex = 3 }, gui)
	local function small(n: string, y: number, h: number, text: string, color: Color3)
		return create("TextLabel", { Name = n, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, y), Size = UDim2.fromScale(0.9, h), BackgroundTransparency = 1, FontFace = SMALL_FONT, TextScaled = true, Text = text, TextColor3 = color, TextTransparency = 1, ZIndex = 3 }, card)
	end
	local kick = small("Kicker", 0.05, 0.2, kicker, PAINT)
	local tag = small("Tagline", 0.765, 0.19, tagline, Color3.fromRGB(222, 214, 200))
	local label = create("TextLabel", {
		Name = "Name", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, 0, 0, big), BackgroundTransparency = 1,
		FontFace = TITLE_FONT, TextSize = big, Text = name, TextColor3 = Color3.fromRGB(246, 238, 224), TextTransparency = 1, ZIndex = 3,
	}, card)
	-- 도장 찍듯 쿵: 조금 크게 와서 박힘
	local scale = create("UIScale", { Scale = 1.28 }, label)
	local lines = {}
	for i, sx in { -1, 1 } do
		lines[i] = create("Frame", { Name = "Line" .. i, AnchorPoint = Vector2.new(if sx < 0 then 1 else 0, 0.5), Position = UDim2.new(0.5, sx * big * 0.3, 0.735, 0), Size = UDim2.fromOffset(0, 3), BackgroundColor3 = PAINT, BorderSizePixel = 0, ZIndex = 3 }, card)
	end
	local t = {}
	function t.show()
		tween(label, 0.16, { TextTransparency = 0 })
		tween(scale, 0.2, { Scale = 1 }, Enum.EasingStyle.Quart)
		task.delay(0.2, function()
			tween(kick, 0.45, { TextTransparency = 0 })
			for _, l in lines do
				tween(l, 0.8, { Size = UDim2.new(0.2, 0, 0, 3) }, Enum.EasingStyle.Quart)
			end
		end)
		task.delay(0.4, function()
			tween(tag, 0.6, { TextTransparency = 0.05 })
		end)
	end
	function t.hide(time: number)
		for _, l in { label, kick, tag } do
			tween(l, time, { TextTransparency = 1 })
		end
		for _, l in lines do
			tween(l, time, { BackgroundTransparency = 1 })
		end
	end
	return t
end

return Stage
