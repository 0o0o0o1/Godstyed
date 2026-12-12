-- Town2 블록아웃 빌더 (템플릿). 자료 줄은 scripts/town2_blockout.py 가 아래 DATA 자리에 넣는다.
-- 줄 종류: B 상자(+로터리 원 자르기) / W 쐐기 / T 기울인 판 / C 원기둥 / R 고리(입구 잘림) / D 점선 / Z 횡단보도 / Q 원 점선
--         고가: G 데크 한 칸 / P T자 교각 / LP 가로등 / S 표지판 문 / RB 끊긴 면 철근 / RU 잔해 더미 / L 기울인 원기둥
local D = {
--@@DATA@@
}
local M = Enum.Material
local STY = { -- 색, 재질
	L0 = {Color3.fromRGB(196, 190, 176), M.Ground}, L1 = {Color3.fromRGB(170, 178, 146), M.Ground}, L2 = {Color3.fromRGB(146, 162, 124), M.Ground},
	WALL = {Color3.fromRGB(140, 134, 124), M.Concrete}, CLIFF = {Color3.fromRGB(110, 98, 86), M.Rock}, HILL = {Color3.fromRGB(110, 132, 84), M.Grass},
	STAIR = {Color3.fromRGB(196, 130, 100), M.Concrete}, ROAD = {Color3.fromRGB(62, 62, 64), M.Asphalt}, WALK = {Color3.fromRGB(158, 155, 148), M.Pavement},
	CURB = {Color3.fromRGB(190, 188, 180), M.Concrete}, LINE = {Color3.fromRGB(232, 232, 226), M.SmoothPlastic}, YLINE = {Color3.fromRGB(222, 178, 44), M.SmoothPlastic},
	GRASS = {Color3.fromRGB(98, 128, 76), M.Grass}, HWY = {Color3.fromRGB(150, 147, 140), M.Concrete}, PIER = {Color3.fromRGB(160, 157, 150), M.Concrete},
	BROKEN = {Color3.fromRGB(181, 69, 43), M.Concrete}, DEBRIS = {Color3.fromRGB(128, 100, 72), M.Pebble},
	BARRIER = {Color3.fromRGB(178, 175, 166), M.Concrete}, JOINT = {Color3.fromRGB(58, 58, 60), M.DiamondPlate},
	LAMP = {Color3.fromRGB(84, 88, 92), M.Metal}, LIGHT = {Color3.fromRGB(255, 226, 170), M.Neon},
	SIGN = {Color3.fromRGB(34, 96, 62), M.Metal}, REBAR = {Color3.fromRGB(112, 70, 46), M.CorrodedMetal},
	RUBBLE = {Color3.fromRGB(150, 144, 134), M.Concrete},
	EXIST = {Color3.fromRGB(91, 111, 140), M.SmoothPlastic}, BUNDLE = {Color3.fromRGB(122, 91, 140), M.SmoothPlastic},
	PLAN = {Color3.fromRGB(192, 138, 62), M.SmoothPlastic}, NEW = {Color3.fromRGB(62, 140, 106), M.SmoothPlastic},
}
local old = workspace:FindFirstChild("Town2_Blockout")
if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "Town2_Blockout"

-- 쐐기 방향 확인: 키 큰 쪽이 로컬 +Z 인지
local tw = Instance.new("WedgePart"); tw.Anchored = true; tw.Size = Vector3.new(4, 10, 20)
tw.CFrame = CFrame.new(0, 5000, 0); tw.Parent = workspace
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {tw}
local hb = workspace:Raycast(Vector3.new(0, 5100, 8), Vector3.new(0, -200, 0), rp)
local hf = workspace:Raycast(Vector3.new(0, 5100, -8), Vector3.new(0, -200, 0), rp)
local tallBack = (hb and hb.Position.Y or 0) > (hf and hf.Position.Y or 0)
tw:Destroy()

local tmp = Instance.new("Folder"); tmp.Name = "Town2_tmp"; tmp.Parent = workspace
local groups, counts, fails, ncsg = {}, {}, {}, 0
local function grp(n)
	if not groups[n] then local f = Instance.new("Folder"); f.Name = n; groups[n] = f; counts[n] = 0 end
	return groups[n]
end
local function label(p, text)
	if not text or text == "" then return end
	local bb = Instance.new("BillboardGui"); bb.Size = UDim2.fromOffset(220, 36); bb.AlwaysOnTop = true
	bb.MaxDistance = 4000; bb.StudsOffsetWorldSpace = Vector3.new(0, 6, 0); bb.LightInfluence = 0
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1
	t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0.3; t.Text = text; t.Parent = bb; bb.Parent = p
end
local function style(p, col, tr)
	local s = STY[col] or {Color3.new(1, 0, 1), M.SmoothPlastic}
	p.Anchored = true; p.Color = s[1]; p.Material = s[2]; p.Transparency = tr
	if tr > 0.3 then p.CastShadow = false end
	if col == "LINE" or col == "YLINE" then p.CanCollide = false; p.CastShadow = false end
end
local function mk(cls, n, col, tr)
	local p = Instance.new(cls); p.Name = n; style(p, col, tr); return p
end
local function boxP(n, col, tr, x0, x1, y0, y1, z0, z1)
	local p = mk("Part", n, col, tr)
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	return p
end
local function cylP(n, col, tr, cx, cz, r, y0, y1)
	local p = mk("Part", n, col, tr); p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(y1 - y0, r * 2, r * 2)
	p.CFrame = CFrame.new(cx, (y0 + y1) / 2, cz) * CFrame.Angles(0, 0, math.pi / 2)
	return p
end
local function csg(p, cutters, n, col, tr)
	p.Parent = tmp
	for _, c in cutters do c.Parent = tmp end
	local u = p:SubtractAsync(cutters, Enum.CollisionFidelity.Default)
	for _, c in cutters do c:Destroy() end
	p:Destroy()
	if not u then return nil end -- 통째로 잘려 없어짐 (로터리 원 안 모퉁이 연석)
	u.Name = n; u.UsePartColor = true; style(u, col, tr)
	ncsg += 1
	return u
end
-- 분리대 안 교각 보호 받침 (2026-12-12, scripts/town2_pier_footing.lua 와 같은 모양 — 치수는 둘 다 고칠 것)
-- 길 방향(X)으로 긴 여덟모, 폭 5.6, 분리대 위 0.7, 윗 모서리 경사, 밑 0.12 묻힘
local function pierFooting(x, yMed, z, half, col, tr)
	local W, UP, SUNK, CX, CZ, RISE = 5.6, 0.7, 0.12, 2.0, 1.7, 0.3
	local at = Vector3.new(x, yMed + UP, z)
	local b = boxP("b", col, tr, x - half, x + half, yMed - SUNK, yMed + UP, z - W / 2, z + W / 2)
	local cut = {}
	local function plane(pt, n) -- pt 를 지나는 면의 바깥(n 쪽)을 잘라 냄
		n = n.Unit
		local c = mk("Part", "c", col, 0); c.Size = Vector3.new(30, 30, 10)
		c.CFrame = CFrame.lookAt(at + pt + n * 5, at + pt + n * 10, math.abs(n.Y) > 0.9 and Vector3.xAxis or Vector3.yAxis)
		table.insert(cut, c)
	end
	local function slope(pt, n, inset) plane(pt - Vector3.new(0, RISE, 0), n.Unit * RISE + Vector3.new(0, inset, 0)) end
	for _, s in {1, -1} do
		slope(Vector3.new(0, 0, s * W / 2), Vector3.new(0, 0, s), 0.2)
		slope(Vector3.new(s * half, 0, 0), Vector3.new(s, 0, 0), 0.55)
		for _, t in {1, -1} do
			local pt, n = Vector3.new(s * half, 0, t * (W / 2 - CZ)), Vector3.new(s * CZ, 0, t * CX)
			plane(pt, n); slope(pt, n, 0.4)
		end
	end
	return csg(b, cut, "기둥 밑", col, tr)
end
local function sgn(v) return v >= 0 and 1 or -1 end
-- cf 기준(가운데, 데크 방향 = LookVector) 으로 붙는 조각. ox 오른쪽, oy 위, oz 뒤(+Z). w 가로, h 높이, len 길이
local function along(f, cf, n, col, tr, ox, oy, oz, w, h, len)
	local p = mk("Part", n, col, tr); p.Size = Vector3.new(w, h, len)
	p.CFrame = cf * CFrame.new(ox, oy, oz); p.Parent = f; return p
end
-- 단면 쐐기: tall = 키 큰 쪽 (+1 오른쪽, -1 왼쪽), down = 평평한 면이 위
local function alongW(f, cf, n, col, tr, ox, oy, oz, w, h, len, tall, down)
	local p = mk("WedgePart", n, col, tr); p.Size = Vector3.new(len, h, w)
	local Rv, Uv = cf.RightVector, cf.UpVector
	local tdir = tall > 0 and Rv or -Rv
	local Zw = tallBack and tdir or -tdir
	local Yw = down and -Uv or Uv
	local Xw = Yw:Cross(Zw)
	local pos = (cf * CFrame.new(ox, oy, oz)).Position
	p.CFrame = CFrame.fromMatrix(pos, Xw, Yw, Zw); p.Parent = f; return p
end
local function rod(f, n, col, tr, a, b, r)
	local p = mk("Part", n, col, tr); p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new((b - a).Magnitude, r * 2, r * 2)
	p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0); p.Parent = f; return p
end
local function dashes(f, cf, n, col, ox, oy, w, h, len, dash, gap)
	local t = -len / 2 + gap / 2
	while t < len / 2 - 0.5 do
		local e = math.min(t + dash, len / 2)
		along(f, cf, n, col, 0, ox, oy, -(t + e) / 2, w, h, e - t)
		t = e + gap
	end
end
-- 데크 단면: 윗판 40×1.5, 거더 가운데 상자 24×5 + 양옆 쐐기 8×5 (사다리꼴), 방호벽 3.5 (밑 넓음), 분리대 1.3
local function deck(f, a, b, fl, col, tr)
	local len = (b - a).Magnitude
	local cf = CFrame.lookAt((a + b) / 2, b)
	along(f, cf, "윗판", col, tr, 0, -0.75, 0, 40, 1.5, len)
	along(f, cf, "거더", col, tr, 0, -4, 0, 24, 5, len)
	for _, sd in {1, -1} do
		alongW(f, cf, "거더 옆", col, tr, sd * 16, -4, 0, 8, 5, len, -sd, true)
		local open = (sd < 0 and string.find(fl, "l")) or (sd > 0 and string.find(fl, "r"))
		if not open then
			along(f, cf, "방호벽", "BARRIER", tr, sd * 19.4, 1.75, 0, 1.2, 3.5, len)
			alongW(f, cf, "방호벽 밑", "BARRIER", tr, sd * 18.4, 0.6, 0, 0.8, 1.2, len, sd, false)
		end
		along(f, cf, "가장자리 선", "LINE", 0, sd * 17.3, 0.02, 0, 0.5, 0.04, len)
		dashes(f, cf, "차선 점선", "LINE", sd * 9.2, 0.02, 0.5, 0.04, len, 10, 10)
	end
	if string.find(fl, "E") then -- 땅 위 접속로로 이어지는 끝: 방호벽·분리대를 끝 4 에서 경사로 낮춤
		for _, c in f:GetChildren() do
			if c.Name == "방호벽" or c.Name == "방호벽 밑" then
				c.Size = Vector3.new(c.Size.X, c.Size.Y, len - 4); c.CFrame = c.CFrame * CFrame.new(0, 0, 2)
			end
		end
		local function taper(ox, w, h)
			local p = mk("WedgePart", "방호벽 끝", "BARRIER", tr); p.Size = Vector3.new(w, h, 4)
			p.CFrame = cf * CFrame.new(ox, h / 2, -(len / 2 - 2)) * (tallBack and CFrame.new() or CFrame.Angles(0, math.pi, 0))
			p.Parent = f
		end
		for _, sd in {1, -1} do
			local open = (sd < 0 and string.find(fl, "l")) or (sd > 0 and string.find(fl, "r"))
			if not open then taper(sd * 19.4, 1.2, 3.5) end
		end
		if string.find(fl, "M") then
			along(f, cf, "분리대", "BARRIER", tr, 0, 0.65, 2, 0.6, 1.3, len - 4)
			along(f, cf, "분리대 밑", "BARRIER", tr, 0, 0.2, 0, 1.8, 0.4, len)
			taper(0, 0.6, 1.3)
			for _, sd in {1, -1} do along(f, cf, "노란 선", "YLINE", 0, sd * 1.5, 0.02, 0, 0.4, 0.04, len) end
			fl = string.gsub(fl, "M", "")
		end
	end
	if string.find(fl, "M") then
		along(f, cf, "분리대", "BARRIER", tr, 0, 0.65, 0, 0.6, 1.3, len)
		along(f, cf, "분리대 밑", "BARRIER", tr, 0, 0.2, 0, 1.8, 0.4, len)
		for _, sd in {1, -1} do along(f, cf, "노란 선", "YLINE", 0, sd * 1.5, 0.02, 0, 0.4, 0.04, len) end
	end
	if string.find(fl, "J") then
		along(f, cf, "신축이음", "JOINT", 0, 0, 0.04, len / 2 - 0.6, 37.5, 0.08, 1.2)
	end
end
local DIR = { N = Vector3.new(0, 0, -1), S = Vector3.new(0, 0, 1), E = Vector3.new(1, 0, 0), W = Vector3.new(-1, 0, 0) }
local function put(g, p, lab)
	label(p, lab); p.Parent = grp(g); counts[g] += 1
end

-- ===== 아포칼립스 꾸밈 (XA 차도 / XW 보도 / CB 연석 / FL·D·Z·Q 닳은 선 / XR 로터리 / G 데크) =====
-- 원칙: 검은 지그재그 금 대신 '색으로' 낡음 — 메운 땜질·색 얼룩·연석 밑 모래 쌓임·이음새 풀·포트홀. 금은 짙은 회색 반투명, 짧고 드물게.
-- 높이(바닥 위): 닳음 .03 / 구멍 .04 / 땜질 .055 / 금 .07 / 맨홀 .09 (+ 겹침 깜빡임 막는 0~.02 흔들기)
local DK = {wear = 0.03, hole = 0.04, patch = 0.055, crack = 0.07, manhole = 0.09}
local MASKR, MASKC, CURBR, ROPEN, DC = {}, {}, {}, {}, {}
for _, r in D do
	if r[1] == "CB" then table.insert(CURBR, {r[6], r[7], r[8], r[9]})
	elseif r[1] == "B" and r[4] == "CURB" then table.insert(CURBR, {r[6], r[7], r[10], r[11]})
	elseif r[1] == "R" and r[3] == "로터리 보도 고리" then
		for j = 13, #r, 4 do table.insert(ROPEN, {r[j], r[j + 1], r[j + 2], r[j + 3]}) end
	end
end
local function inR(list, x, z, pad)
	for _, m in list do
		if x > m[1] - pad and x < m[2] + pad and z > m[3] - pad and z < m[4] + pad then return true end
	end
	return false
end
local function masked(x, z, pad, circ)
	if inR(MASKR, x, z, pad) then return true end
	if circ then
		for _, c in MASKC do
			local dx, dz = x - c[1], z - c[2]
			if dx * dx + dz * dz < (c[4] + pad) ^ 2 then return true end
		end
	end
	return false
end
local zj = 0
local function jy() zj = (zj + 1) % 9; return zj * 0.0022 end
local function jc(c, rnd, a) -- 색 흔들기 (밝기 + 살짝 색)
	local k = rnd:NextNumber(-a, a)
	local function q(v) return math.clamp(v + k + rnd:NextNumber(-a, a) * 0.25, 0, 255) end
	return Color3.fromRGB(q(c[1]), q(c[2]), q(c[3]))
end
local function deflags(p)
	p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
end
local function dp(f, kind, n, color, mat, tr, size, cf, shape)
	local p = Instance.new(shape == "W" and "WedgePart" or "Part")
	if shape == "C" then p.Shape = Enum.PartType.Cylinder end
	p.Name = n; deflags(p); p.Color = color; p.Material = mat; p.Transparency = tr or 0
	p.Size = size; p.CFrame = cf; p.Parent = f
	DC[kind] = (DC[kind] or 0) + 1
	return p
end
-- 바닥(s) 위 납작 판: 가운데 x z, 높이 dk, 로컬 X 길이 a, Z 길이 b, 돌림 yaw
local function slab(f, kind, n, color, mat, tr, x, s, dk, z, a, b, yaw)
	local th = dk + jy() + 0.02
	return dp(f, kind, n, color, mat, tr, Vector3.new(a, th, b), CFrame.new(x, s - 0.02 + th / 2, z) * CFrame.Angles(0, yaw or 0, 0))
end
local function disc(f, kind, n, color, mat, tr, x, s, dk, z, rad)
	local th = dk + jy() + 0.02
	return dp(f, kind, n, color, mat, tr, Vector3.new(th, rad * 2, rad * 2), CFrame.new(x, s - 0.02 + th / 2, z) * CFrame.Angles(0, 0, math.pi / 2), "C")
end
-- 쌓인 흙·모래 쐐기: 키 큰 쪽이 tdir (벽·연석 쪽)
local function drift(f, kind, color, mat, x, s, z, len, run, h, tdir)
	local pos = Vector3.new(x, s - 0.02 + h / 2, z)
	local zdir = tallBack and tdir or -tdir
	return dp(f, kind, "흙 쌓임", color, mat, 0, Vector3.new(len, h, run), CFrame.lookAt(pos, pos - zdir), "W")
end
local SAND = {{136, 118, 90}, {118, 102, 78}, {102, 90, 70}, {128, 116, 96}}
local WEED = {{96, 108, 60}, {116, 116, 68}, {82, 96, 54}, {132, 124, 80}}
local function weeds(f, kind, rnd, x, s, z, rad)
	for _ = 1, rnd:NextInteger(1, 3) do
		local w = rnd:NextNumber(0.3, 0.9)
		local h = rnd:NextNumber(0.12, 0.45)
		local px, pz = x + rnd:NextNumber(-rad, rad), z + rnd:NextNumber(-rad, rad)
		dp(f, kind, "풀", jc(WEED[rnd:NextInteger(1, 4)], rnd, 8), M.LeafyGrass, 0, Vector3.new(w, h, rnd:NextNumber(0.3, 0.9)),
			CFrame.new(px, s + h * 0.3, pz) * CFrame.Angles(rnd:NextNumber(-0.25, 0.25), rnd:NextNumber(0, 6.28), rnd:NextNumber(-0.25, 0.25)))
	end
end
local function gravel(f, kind, rnd, x, s, z, rad, cnt, col)
	for _ = 1, cnt do
		local sz = rnd:NextNumber(0.25, 0.75)
		dp(f, kind, "부스러기", jc(col, rnd, 10), M.Concrete, 0, Vector3.new(sz, sz * 0.6, sz * rnd:NextNumber(0.7, 1.3)),
			CFrame.new(x + rnd:NextNumber(-rad, rad), s + sz * 0.15, z + rnd:NextNumber(-rad, rad)) * CFrame.Angles(rnd:NextNumber(-0.6, 0.6), rnd:NextNumber(0, 6.28), rnd:NextNumber(-0.6, 0.6)))
	end
end
local ASPH = {62, 62, 64}
-- 포트홀: 깨진 가장자리 원 여러 개 + 속 + (반) 물웅덩이 + 부스러기
local function pothole(f, kind, rnd, x, s, z)
	local rr = rnd:NextNumber(1.0, 2.2)
	for _ = 1, rnd:NextInteger(2, 3) do
		disc(f, kind, "포트홀 가장자리", jc({44, 42, 40}, rnd, 4), M.Asphalt, 0, x + rnd:NextNumber(-rr, rr) * 0.5, s, DK.hole, z + rnd:NextNumber(-rr, rr) * 0.5, rr * rnd:NextNumber(0.6, 1))
	end
	disc(f, kind, "포트홀 속", jc({30, 28, 26}, rnd, 4), M.Ground, 0, x, s, DK.hole + 0.008, z, rr * 0.55)
	if rnd:NextNumber() < 0.5 then
		local p = disc(f, kind, "물웅덩이", Color3.fromRGB(40, 44, 42), M.SmoothPlastic, 0.1, x, s, DK.hole + 0.016, z, rr * 0.45)
		p.Reflectance = 0.08
	end
	gravel(f, kind, rnd, x, s, z, rr + 1, rnd:NextInteger(2, 5), {58, 58, 58})
end
local function manhole(f, kind, rnd, x, s, z)
	slab(f, kind, "맨홀 둘레 땜질", jc({54, 53, 51}, rnd, 4), M.Asphalt, 0, x, s, DK.patch, z, 4.4, 4.4, rnd:NextNumber(0, 6.28))
	if rnd:NextNumber() < 0.15 then -- 뚜껑 없어진 맨홀
		disc(f, kind, "열린 맨홀", Color3.fromRGB(12, 12, 12), M.SmoothPlastic, 0, x, s, DK.manhole, z, 1.5)
		local a = rnd:NextNumber(0, 6.28)
		dp(f, kind, "맨홀 뚜껑", jc({66, 62, 58}, rnd, 6), M.Metal, 0, Vector3.new(0.18, 3.2, 3.2),
			CFrame.new(x + math.cos(a) * 3, s + 0.2, z + math.sin(a) * 3) * CFrame.Angles(0, a, math.pi / 2 + 0.06), "C")
	else
		disc(f, kind, "맨홀", jc({66, 62, 58}, rnd, 6), M.Metal, 0, x, s, DK.manhole, z, 1.6)
	end
end
-- 메운 금(짙은 회색 반투명 띠): (ux,uz)=진행 방향, 조각 몇 개로 살짝 꺾임
local function sealed(f, kind, rnd, x, s, z, ux, uz, len)
	local nseg = math.max(1, math.floor(len / rnd:NextNumber(3, 6)))
	local sl = len / nseg
	local px, pz = x - ux * len / 2, z - uz * len / 2
	local yaw = math.atan2(-uz, ux)
	for _ = 1, nseg do
		local dy = yaw + rnd:NextNumber(-0.15, 0.15)
		local dx, dz = math.cos(dy), -math.sin(dy)
		if rnd:NextNumber() > 0.2 then
			slab(f, kind, "메운 금", jc({40, 40, 42}, rnd, 3), M.Asphalt, rnd:NextNumber(0.25, 0.45), px + dx * sl / 2, s, DK.crack, pz + dz * sl / 2, sl + 0.2, rnd:NextNumber(0.3, 0.55), dy)
			if rnd:NextNumber() < 0.12 then weeds(f, kind, rnd, px + dx * sl / 2, s, pz + dz * sl / 2, 0.6) end
		end
		px, pz = px + dx * sl, pz + dz * sl
	end
end
local function fade(col, rnd) -- 닳은 차선 색: 아스팔트 쪽으로 섞음
	local c = STY[col][1]
	return c:Lerp(Color3.fromRGB(ASPH[1], ASPH[2], ASPH[3]), rnd:NextNumber(0.2, 0.55))
end
local function linePiece(f, n, col, rnd, x0, x1, y0, y1, z0, z1)
	local p = boxP(n, col, 0, x0, x1, y0, y1, z0, z1)
	deflags(p); p.Color = fade(col, rnd); p.Transparency = rnd:NextNumber(0.1, 0.45); p.Parent = f
	DC.line = (DC.line or 0) + 1
	return p
end
-- 고가 데크 꾸밈: 방호벽 밑 흙·풀, 땜질, 메운 금, 가끔 포트홀 (데크 기울기 따라 cf 기준)
local function deckDeco(f, a, b, fl, rnd)
	local len = (b - a).Magnitude
	local cf = CFrame.lookAt((a + b) / 2, b)
	local function ad(n, color, mat, tr, ox, dk, oz, w, l, yaw)
		local th = dk + jy() + 0.02
		return dp(f, "G", n, color, mat, tr, Vector3.new(w, th, l), cf * CFrame.new(ox, -0.02 + th / 2, oz) * CFrame.Angles(0, yaw or 0, 0))
	end
	for _, sd in {1, -1} do
		local open = (sd < 0 and string.find(fl, "l")) or (sd > 0 and string.find(fl, "r"))
		if not open then
			local t = -len / 2 + rnd:NextNumber(0, 6)
			while t < len / 2 - 2 do
				local l = math.min(rnd:NextNumber(4, 14), len / 2 - t)
				if rnd:NextNumber() < 0.65 then
					local run, h = rnd:NextNumber(0.8, 2.4), rnd:NextNumber(0.12, 0.35)
					local p = alongW(f, cf, "흙 쌓임", "DEBRIS", 0, sd * (18 - run / 2), h / 2 - 0.02, -(t + l / 2), run, h, l, sd, false)
					p.Color = jc(SAND[rnd:NextInteger(1, 4)], rnd, 6); p.Material = rnd:NextNumber() < 0.6 and M.Sand or M.Ground; deflags(p)
					DC.G = (DC.G or 0) + 1
					if rnd:NextNumber() < 0.3 then
						local wp = (cf * CFrame.new(sd * 17.6, 0, -(t + rnd:NextNumber(0, l)))).Position
						weeds(f, "G", rnd, wp.X, wp.Y + h * 0.5, wp.Z, 0.5)
					end
				end
				t += l + rnd:NextNumber(1, 10)
			end
		end
	end
	for _ = 1, rnd:NextInteger(0, 2) do
		local l, w = rnd:NextNumber(4, 12), rnd:NextNumber(3, 7)
		ad("땜질", jc(rnd:NextNumber() < 0.6 and {44, 44, 46} or {74, 73, 70}, rnd, 4), M.Asphalt, 0, rnd:NextNumber(-14, 14), DK.patch, rnd:NextNumber(-len / 2 + l / 2, len / 2 - l / 2), w, l)
	end
	ad("색 얼룩", jc(rnd:NextNumber() < 0.6 and {92, 90, 86} or {46, 46, 48}, rnd, 5), M.Asphalt, rnd:NextNumber(0.55, 0.75), rnd:NextNumber(-8, 8), DK.wear, rnd:NextNumber(-len / 4, len / 4), rnd:NextNumber(8, 18), math.min(len - 2, rnd:NextNumber(12, 30)))
	if rnd:NextNumber() < 0.6 then
		local oz = rnd:NextNumber(-len / 2 + 2, len / 2 - 2)
		local ox = 0
		for _ = 1, rnd:NextInteger(3, 6) do
			local sl = rnd:NextNumber(3, 6)
			if rnd:NextNumber() > 0.2 and math.abs(ox) < 15 then
				ad("메운 금", jc({40, 40, 42}, rnd, 3), M.Asphalt, rnd:NextNumber(0.25, 0.45), ox + sl / 2 - 16, DK.crack, oz, sl + 0.2, rnd:NextNumber(0.3, 0.5), rnd:NextNumber(-0.12, 0.12))
			end
			ox += sl; oz += rnd:NextNumber(-0.6, 0.6)
		end
	end
	if rnd:NextNumber() < 0.15 and math.abs(b.Y - a.Y) / len < 0.02 then
		local p = (cf * CFrame.new(rnd:NextNumber(-12, 12), 0, rnd:NextNumber(-len / 3, len / 3))).Position
		pothole(f, "G", rnd, p.X, p.Y, p.Z)
	end
end
for i, r in D do
	local ok, err = pcall(function()
		local k, g, n, col, tr = r[1], r[2], r[3], r[4], r[5]
		if k == "B" then
			local p = boxP(n, col, tr, r[6], r[7], r[8], r[9], r[10], r[11])
			if r[13] then
				p = csg(p, {cylP("c", col, 0, r[13], r[14], r[15], r[8] - 1, r[9] + 1)}, n, col, tr)
			end
			if p then put(g, p, r[12]) end
		elseif k == "W" then
			local p = mk("WedgePart", n, col, tr)
			local d = DIR[r[12]]
			local wx, wz = r[7] - r[6], r[11] - r[10]
			local run = (d.X ~= 0) and wx or wz
			local wid = (d.X ~= 0) and wz or wx
			p.Size = Vector3.new(wid, r[9] - r[8], run)
			local c = Vector3.new((r[6] + r[7]) / 2, (r[8] + r[9]) / 2, (r[10] + r[11]) / 2)
			local back = tallBack and d or -d -- 로컬 +Z 가 가리킬 방향
			p.CFrame = CFrame.lookAt(c, c - back)
			put(g, p, r[13])
		elseif k == "T" then
			local p = mk("Part", n, col, tr)
			local a, b = Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11])
			local w, th = r[12], r[13]
			p.Size = Vector3.new(w, th, (b - a).Magnitude)
			p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -th / 2, 0)
			put(g, p, r[14])
		elseif k == "C" then
			put(g, cylP(n, col, tr, r[6], r[7], r[8], r[9], r[10]), r[11])
		elseif k == "R" then -- cx cz rin rout y0 y1 lab, 입구 사각형들
			local cx, cz, y0, y1 = r[6], r[7], r[10], r[11]
			local cut = {cylP("c", col, 0, cx, cz, r[8], y0 - 1, y1 + 1)}
			for j = 13, #r, 4 do
				table.insert(cut, boxP("c", col, 0, r[j], r[j + 1], y0 - 1, y1 + 1, r[j + 2], r[j + 3]))
			end
			put(g, csg(cylP(n, col, tr, cx, cz, r[9], y0, y1), cut, n, col, tr), r[12])
		elseif k == "D" or k == "Z" then -- 점선(긴 축 따라) / 횡단보도(줄 반복 축)
			local x0, x1, y0, y1, z0, z1, ax = r[6], r[7], r[8], r[9], r[10], r[11], r[12]
			local f = Instance.new("Folder"); f.Name = n
			local dash, gap = 2, 2
			if k == "D" then dash, gap = r[13], r[14] end
			local sd = (k == "D") and r[15] or r[13]
			local rnd = Random.new(sd or 1)
			local a0, a1 = (ax == "x") and x0 or z0, (ax == "x") and x1 or z1
			local t = a0
			while t < a1 - 0.5 do
				local e = math.min(t + dash, a1)
				if not sd then
					local p = (ax == "x") and boxP(n, col, tr, t, e, y0, y1, z0, z1) or boxP(n, col, tr, x0, x1, y0, y1, t, e)
					p.Parent = f
				elseif k == "D" then -- 닳은 점선: 가끔 빠지고 짧아짐
					if rnd:NextNumber() > 0.1 then
						local e2 = e - (rnd:NextNumber() < 0.3 and rnd:NextNumber(0, dash * 0.5) or 0)
						if ax == "x" then linePiece(f, n, col, rnd, t, e2, y0, y1, z0, z1) else linePiece(f, n, col, rnd, x0, x1, y0, y1, t, e2) end
					end
				else -- 닳은 횡단보도: 줄마다 몇 토막으로, 가끔 빠짐
					local c0, c1 = (ax == "x") and z0 or x0, (ax == "x") and z1 or x1
					local u = c0
					while u < c1 - 0.2 do
						local v = math.min(u + rnd:NextNumber(3, 9), c1)
						if rnd:NextNumber() > 0.15 then
							if ax == "x" then linePiece(f, n, col, rnd, t, e, y0, y1, u, v) else linePiece(f, n, col, rnd, u, v, y0, y1, t, e) end
						end
						u = v + (rnd:NextNumber() < 0.4 and rnd:NextNumber(0.2, 0.8) or 0)
					end
				end
				t = e + gap
			end
			put(g, f)
		elseif k == "FL" then -- 닳은 실선: x0 x1 y0 y1 z0 z1 축 씨앗
			local x0, x1, y0, y1, z0, z1, ax = r[6], r[7], r[8], r[9], r[10], r[11], r[12]
			local rnd = Random.new(r[13])
			local f = Instance.new("Folder"); f.Name = n
			local a0, a1 = (ax == "x") and x0 or z0, (ax == "x") and x1 or z1
			local t = a0
			while t < a1 - 0.3 do
				local e = math.min(t + rnd:NextNumber(10, 30), a1)
				if rnd:NextNumber() > 0.1 then
					if ax == "x" then linePiece(f, n, col, rnd, t, e, y0, y1, z0, z1) else linePiece(f, n, col, rnd, x0, x1, y0, y1, t, e) end
				end
				t = e + (rnd:NextNumber() < 0.5 and rnd:NextNumber(0.3, 2.5) or 0)
			end
			put(g, f)
		elseif k == "K" then -- 꾸밈 빼는 곳 (사각형 x0 x1 zmin zmax)
			table.insert(MASKR, {r[6], r[7], r[8], r[9]})
		elseif k == "KC" then -- 꾸밈 빼는 원 (로터리: 직선 길 꾸밈은 반지름 r[9] 안에서 안 함)
			table.insert(MASKC, {r[6], r[7], r[8], r[9]})
		elseif k == "XA" then -- 차도 꾸밈: x0 x1 z0 z1 윗면 축 씨앗 방향당차로 밀도
			local x0, x1, z0, z1, s, ax, nl, dn = r[6], r[7], r[8], r[9], r[10], r[11], r[13], r[14]
			local rnd = Random.new(r[12])
			local f = Instance.new("Folder"); f.Name = n
			local a0, a1, b0, b1 = x0, x1, z0, z1
			if ax == "z" then a0, a1, b0, b1 = z0, z1, x0, x1 end
			local L, W, bm = a1 - a0, b1 - b0, (b0 + b1) / 2
			local yaw0 = (ax == "z") and math.pi / 2 or 0
			local vdir = (ax == "x") and Vector3.new(0, 0, 1) or Vector3.new(1, 0, 0)
			local function XZ(u, v) if ax == "x" then return u, v end return v, u end
			local function free(u, v, pad) local x, z = XZ(u, v); return not masked(x, z, pad, true) end
			local lanes = {}
			for kk = 0, nl - 1 do
				table.insert(lanes, bm + (kk + 0.5) * W / 2 / nl); table.insert(lanes, bm - (kk + 0.5) * W / 2 / nl)
			end
			local function cnt(per) local v = per * dn; return math.floor(v) + ((rnd:NextNumber() < v % 1) and 1 or 0) end
			-- 1) 큰 색 얼룩 (닳아 밝은 곳 / 젖어 짙은 곳)
			for _ = 1, cnt(L * W / 1800) do
				local a, b = rnd:NextNumber(12, 40), rnd:NextNumber(6, math.max(6.5, math.min(W - 2, 20)))
				local u, v = rnd:NextNumber(a0 + a / 2, math.max(a0 + a / 2, a1 - a / 2)), rnd:NextNumber(b0 + b / 2, math.max(b0 + b / 2, b1 - b / 2))
				if free(u, v, 0) then
					local x, z = XZ(u, v)
					local light = rnd:NextNumber() < 0.6
					slab(f, "XA", "색 얼룩", jc(light and {92, 90, 86} or {46, 46, 48}, rnd, 5), M.Asphalt, rnd:NextNumber(0.4, 0.6), x, s, DK.wear, z, a, b, yaw0 + rnd:NextNumber(-0.04, 0.04))
				end
			end
			-- 1b) 바람에 날려 온 흙먼지 (연석 쪽에서 차도로 번짐)
			for _ = 1, cnt(L * W / 2600) do
				local a, b = rnd:NextNumber(15, 45), rnd:NextNumber(4, math.min(12, W / 2))
				local sg = rnd:NextNumber() < 0.5 and -1 or 1
				local v = ((sg < 0) and b0 or b1) - sg * (b / 2 + rnd:NextNumber(0, 2))
				local u = rnd:NextNumber(a0 + a / 2, math.max(a0 + a / 2, a1 - a / 2))
				if free(u, v, 0) then
					local x, z = XZ(u, v)
					slab(f, "XA", "흙먼지", jc({128, 114, 92}, rnd, 8), M.Sand, rnd:NextNumber(0.35, 0.6), x, s, DK.wear + 0.005, z, a, b, yaw0 + rnd:NextNumber(-0.05, 0.05))
				end
			end
			-- 2) 땜질 (네모, 가끔 길쭉한 배관 공사 자국)
			for _ = 1, cnt(L / 55 * nl) do
				local trench = rnd:NextNumber() < 0.2
				local a = trench and rnd:NextNumber(18, 50) or rnd:NextNumber(4, 14)
				local b = trench and rnd:NextNumber(1.6, 2.4) or math.min(rnd:NextNumber(3, 9), W - 3)
				local u, v = rnd:NextNumber(a0 + a / 2, math.max(a0 + a / 2, a1 - a / 2)), rnd:NextNumber(b0 + 1.5 + b / 2, math.max(b0 + 1.5 + b / 2, b1 - 1.5 - b / 2))
				if free(u, v, 2) then
					local x, z = XZ(u, v)
					slab(f, "XA", trench and "공사 자국 땜질" or "땜질", jc(rnd:NextNumber() < 0.6 and {44, 44, 46} or {74, 73, 70}, rnd, 4), M.Asphalt, 0, x, s, DK.patch, z, a, b, yaw0 + rnd:NextNumber(-0.03, 0.03))
				end
			end
			-- 3) 메운 금: 가로 (폭 전체를 다 가지 않음) + 차로 사이 세로
			local t = a0 + rnd:NextNumber(10, 50)
			while t < a1 - 5 do
				local len = rnd:NextNumber(0.4, 0.9) * (W - 2)
				local v = rnd:NextNumber(b0 + 1 + len / 2, math.max(b0 + 1 + len / 2, b1 - 1 - len / 2))
				if free(t, v, 1) then
					local x, z = XZ(t, v)
					local ux, uz = XZ(0, 1)
					sealed(f, "XA", rnd, x, s, z, ux, uz, len)
				end
				t += rnd:NextNumber(45, 100) / dn
			end
			for _ = 1, cnt(L / 90) do
				local len = rnd:NextNumber(8, 26)
				local u = rnd:NextNumber(a0 + len / 2, math.max(a0 + len / 2, a1 - len / 2))
				local v = bm + (rnd:NextNumber() < 0.5 and 0 or (rnd:NextNumber() < 0.5 and 1 or -1) * W / 2 / nl) + rnd:NextNumber(-0.8, 0.8)
				if nl == 1 then v = bm + rnd:NextNumber(-0.8, 0.8) + (rnd:NextNumber() < 0.5 and 0 or rnd:NextNumber(-W / 4, W / 4)) end
				if free(u, v, 1) then
					local x, z = XZ(u, v)
					local ux, uz = XZ(1, 0)
					sealed(f, "XA", rnd, x, s, z, ux, uz, len)
				end
			end
			-- 4) 포트홀 (바퀴 자리)
			for _ = 1, cnt(L / 130 * nl) do
				local u, v = rnd:NextNumber(a0 + 4, a1 - 4), lanes[rnd:NextInteger(1, #lanes)] + (rnd:NextNumber() < 0.5 and 2.4 or -2.4)
				if free(u, v, 3) then local x, z = XZ(u, v); pothole(f, "XA", rnd, x, s, z) end
			end
			-- 5) 맨홀 (차로 가운데, 120~220 간격)
			for _, ln in lanes do
				local u = a0 + rnd:NextNumber(20, 160)
				while u < a1 - 6 do
					if free(u, ln, 3) then local x, z = XZ(u, ln + rnd:NextNumber(-1, 1)); manhole(f, "XA", rnd, x, s, z) end
					u += rnd:NextNumber(120, 220) / dn
				end
			end
			-- 6) 연석 쪽 빗물받이 + 모래·흙 쌓임 + 풀
			for _, sg in {-1, 1} do
				local ve = (sg < 0) and b0 or b1
				local u = a0 + rnd:NextNumber(30, 90)
				while u < a1 - 3 do
					if free(u, ve - sg * 0.8, 1) then
						local x, z = XZ(u, ve - sg * 0.8)
						slab(f, "XA", "빗물받이", jc({60, 58, 56}, rnd, 4), M.DiamondPlate, 0, x, s, DK.manhole, z, 3.2, 1.4, yaw0)
					end
					u += rnd:NextNumber(80, 140)
				end
				u = a0 + rnd:NextNumber(0, 6)
				while u < a1 - 1 do
					local len = math.min(rnd:NextNumber(4, 16), a1 - u)
					if rnd:NextNumber() < 0.5 * math.min(dn, 1.2) then
						local run, h = rnd:NextNumber(0.8, 3.2), rnd:NextNumber(0.12, 0.35)
						local v = ve - sg * run / 2
						if free(u + len / 2, v, 0.5) then
							local x, z = XZ(u + len / 2, v)
							local sc = SAND[rnd:NextInteger(1, 4)]
							drift(f, "XA", jc(sc, rnd, 6), rnd:NextNumber() < 0.6 and M.Sand or M.Ground, x, s, z, len, run, h, vdir * sg)
							if rnd:NextNumber() < 0.35 then
								local wx, wz = XZ(u + rnd:NextNumber(0, len), ve - sg * 0.4)
								weeds(f, "XA", rnd, wx, s + h * 0.6, wz, 0.5)
							end
						end
					end
					u += len + rnd:NextNumber(1, 12)
				end
			end
			-- 7) 기름 얼룩 (차로 가운데)
			for _ = 1, cnt(L / 170 * nl) do
				local u, v = rnd:NextNumber(a0 + 3, a1 - 3), lanes[rnd:NextInteger(1, #lanes)] + rnd:NextNumber(-1.5, 1.5)
				if free(u, v, 2) then local x, z = XZ(u, v); disc(f, "XA", "기름 얼룩", jc({24, 24, 26}, rnd, 3), M.SmoothPlastic, rnd:NextNumber(0.5, 0.7), x, s, DK.wear, z, rnd:NextNumber(0.8, 2.2)) end
			end
			put(g, f)
		elseif k == "XW" then -- 보도 꾸밈: x0 x1 z0 z1 윗면 씨앗 밀도 (판 격자 5)
			local x0, x1, z0, z1, s, dn = r[6], r[7], r[8], r[9], r[10], r[12]
			local rnd = Random.new(r[11])
			local f = Instance.new("Folder"); f.Name = n
			local A = (x1 - x0) * (z1 - z0)
			local function cnt(per) local v = per * dn; return math.floor(v) + ((rnd:NextNumber() < v % 1) and 1 or 0) end
			local function cell()
				local cx = math.floor(rnd:NextNumber(x0, x1) / 5) * 5 + 2.5
				local cz = math.floor(rnd:NextNumber(z0, z1) / 5) * 5 + 2.5
				if cx - 2.5 < x0 or cx + 2.5 > x1 or cz - 2.5 < z0 or cz + 2.5 > z1 then return nil end
				if masked(cx, cz, 2.5, true) or inR(CURBR, cx, cz, 2.4) then return nil end
				return cx, cz
			end
			local PAV = {158, 155, 148}
			-- 빠진 판 (흙 + 풀 + 부스러기)
			for _ = 1, cnt(A / 1100) do
				local cx, cz = cell()
				if cx then
					slab(f, "XW", "빠진 판 흙", jc({102, 88, 68}, rnd, 8), M.Ground, 0, cx, s, 0.03, cz, 4.8, 4.8, 0)
					if rnd:NextNumber() < 0.6 then weeds(f, "XW", rnd, cx, s, cz, 1.6) end
					gravel(f, "XW", rnd, cx, s, cz, 2.2, rnd:NextInteger(1, 3), PAV)
				end
			end
			-- 들린 판 (나무뿌리·지반 침하) — 한 변은 붙고 반대 변이 들림, 밑에 흙 그늘
			for _ = 1, cnt(A / 1100) do
				local cx, cz = cell()
				if cx then
					local a = rnd:NextNumber(0.05, 0.12)
					slab(f, "XW", "들린 판 밑", Color3.fromRGB(70, 60, 48), M.Ground, 0, cx, s, 0.01, cz, 4.8, 4.8, 0)
					dp(f, "XW", "들린 판", jc(PAV, rnd, 6), M.Pavement, 0, Vector3.new(4.9, 0.5, 4.9),
						CFrame.new(cx, s, cz) * CFrame.Angles(0, rnd:NextInteger(0, 3) * math.pi / 2, 0) * CFrame.new(-2.45, 0, 0) * CFrame.Angles(0, 0, a) * CFrame.new(2.45, -0.25, 0))
				end
			end
			-- 색 다른 판 (때·모래)
			for _ = 1, cnt(A / 480) do
				local cx, cz = cell()
				if cx then
					local pick = rnd:NextNumber()
					local c = pick < 0.45 and {124, 120, 112} or (pick < 0.75 and {178, 174, 166} or {150, 136, 108})
					slab(f, "XW", "색 다른 판", jc(c, rnd, 5), M.Pavement, rnd:NextNumber(0.45, 0.7), cx, s, 0.02, cz, 4.8, 4.8, 0)
				end
			end
			-- 금 간 판 (옅은 회색, 짧게)
			for _ = 1, cnt(A / 950) do
				local cx, cz = cell()
				if cx then
					slab(f, "XW", "판 금", jc({96, 94, 90}, rnd, 4), M.Pavement, rnd:NextNumber(0.25, 0.45), cx, s, 0.03, cz, rnd:NextNumber(3.5, 6), 0.2, rnd:NextNumber(0, 3.14))
				end
			end
			-- 이음새 풀
			for _ = 1, cnt(A / 750) do
				local cx, cz = cell()
				if cx then
					local alongX = rnd:NextNumber() < 0.5
					local jx, jz = cx + (alongX and 0 or 2.5), cz + (alongX and 2.5 or 0)
					slab(f, "XW", "이음새 풀", jc(WEED[rnd:NextInteger(1, 4)], rnd, 6), M.LeafyGrass, 0, jx, s, 0.06, jz, alongX and rnd:NextNumber(1.5, 4.5) or 0.4, alongX and 0.4 or rnd:NextNumber(1.5, 4.5), 0)
					if rnd:NextNumber() < 0.4 then weeds(f, "XW", rnd, jx, s, jz, 0.8) end
				end
			end
			-- 연석이 아닌 긴 변(건물·잔해 띠 쪽): 흙 쌓임 + 풀
			local ax = (x1 - x0) >= (z1 - z0) and "x" or "z"
			local a0, a1 = (ax == "x") and x0 or z0, (ax == "x") and x1 or z1
			for _, ve in {(ax == "x") and z0 or x0, (ax == "x") and z1 or x1} do
				local sg = (ve == ((ax == "x") and z0 or x0)) and -1 or 1
				local vdir = (ax == "x") and Vector3.new(0, 0, sg) or Vector3.new(sg, 0, 0)
				local u = a0 + rnd:NextNumber(0, 5)
				while u < a1 - 1 do
					local len = math.min(rnd:NextNumber(3, 12), a1 - u)
					local run, h = rnd:NextNumber(0.8, 2.6), rnd:NextNumber(0.15, 0.4)
					local um, vm = u + len / 2, ve - sg * run / 2
					local x, z = (ax == "x") and um or vm, (ax == "x") and vm or um
					local ex, ez = (ax == "x") and um or ve, (ax == "x") and ve or um
					if rnd:NextNumber() < 0.4 * math.min(dn, 1.2) and not inR(CURBR, ex, ez, 1.5) and not masked(x, z, 0.5, true) then
						drift(f, "XW", jc(SAND[rnd:NextInteger(1, 4)], rnd, 6), rnd:NextNumber() < 0.5 and M.Sand or M.Ground, x, s, z, len, run, h, vdir)
						if rnd:NextNumber() < 0.5 then weeds(f, "XW", rnd, x + (vdir.X * run * 0.3), s + h * 0.5, z + (vdir.Z * run * 0.3), 0.6) end
					end
					u += len + rnd:NextNumber(1, 8)
				end
			end
			put(g, f)
		elseif k == "CB" then -- 연석: x0 x1 z0 z1 y0 y1 긴축 차도쪽부호 씨앗 차도윗면 — 마디마다 색, 가끔 빠짐·기욺·깨짐
			local x0, x1, z0, z1, y0, y1, ax, ns, yc = r[6], r[7], r[8], r[9], r[10], r[11], r[12], r[13], r[15]
			local rnd = Random.new(r[14])
			local f = Instance.new("Folder"); f.Name = n
			local a0, a1 = (ax == "x") and x0 or z0, (ax == "x") and x1 or z1
			local b0, b1 = (ax == "x") and z0 or x0, (ax == "x") and z1 or x1
			local bm, bw = (b0 + b1) / 2, b1 - b0
			local function XZ(u, v) if ax == "x" then return u, v end return v, u end
			local function seg(t0, t1, name, col3, dy, tilt)
				local um = (t0 + t1) / 2
				local x, z = XZ(um, bm)
				local p = mk("Part", name, "CURB", 0)
				p.Color = col3
				p.Size = (ax == "x") and Vector3.new(t1 - t0, y1 - y0, bw) or Vector3.new(bw, y1 - y0, t1 - t0)
				local cf = CFrame.new(x, (y0 + y1) / 2 + dy, z)
				if tilt ~= 0 then cf = cf * ((ax == "x") and CFrame.Angles(tilt * ns, 0, 0) or CFrame.Angles(0, 0, -tilt * ns)) end
				p.CFrame = cf; p.Parent = f
				DC.CB = (DC.CB or 0) + 1
			end
			local function ccol()
				return jc(rnd:NextNumber() < 0.2 and {170, 162, 146} or {190, 188, 180}, rnd, 10)
			end
			local function chunks(t0, t1, cnt)
				for _ = 1, cnt do
					local x, z = XZ(rnd:NextNumber(t0, t1), b0 + (ns > 0 and bw or 0) + ns * rnd:NextNumber(0.3, 1.8))
					gravel(f, "CB", rnd, x, yc, z, 0.4, 1, {182, 180, 172})
				end
			end
			local rs, rc, t = a0, ccol(), a0
			local runLen = rnd:NextNumber(18, 36)
			local function flush(e) if e - rs > 0.05 then seg(rs, e, "연석", rc, 0, 0) end rc = ccol(); rs = e; runLen = rnd:NextNumber(18, 36) end
			while t < a1 - 0.01 do
				local L = math.min(rnd:NextNumber(3, 6), a1 - t)
				local ev = rnd:NextNumber()
				if L >= 2 and ev < 0.045 then -- 빠짐: 흙 + 부스러기
					flush(t)
					local x, z = XZ(t + L / 2, bm)
					slab(f, "CB", "빠진 연석 흙", jc({98, 86, 68}, rnd, 6), M.Ground, 0, x, y0 + 0.15, 0, z, (ax == "x") and L or bw, (ax == "x") and bw or L, 0)
					chunks(t, t + L, rnd:NextInteger(2, 3)); rs = t + L
				elseif L >= 2 and ev < 0.095 then -- 차도 쪽으로 기울고 내려앉음
					flush(t); seg(t, t + L, "기운 연석", ccol(), -0.15, rnd:NextNumber(0.08, 0.2)); rs = t + L
				elseif L >= 2 and ev < 0.15 then -- 윗모서리 깨짐 (낮은 마디 + 조각)
					flush(t); seg(t, t + L, "깨진 연석", ccol(), -0.28, 0); chunks(t, t + L, 1); rs = t + L
				elseif t + L - rs > runLen then
					flush(t + L)
				end
				t += L
			end
			flush(a1)
			put(g, f)
		elseif k == "XR" then -- 로터리 꾸밈: cx cz 도로 rin rout 높이 씨앗, 보도 고리 rin rout 높이
			local cx, cz, rin, rout, s, wrin, wrout, ws = r[6], r[7], r[8], r[9], r[10], r[12], r[13], r[14]
			local rnd = Random.new(r[11])
			local f = Instance.new("Folder"); f.Name = n
			local function pol(rad, a) return cx + math.cos(a) * rad, cz + math.sin(a) * rad end
			local Ar = math.pi * (rout ^ 2 - rin ^ 2)
			local function yawOf(a) local tx, tz = -math.sin(a), math.cos(a); return math.atan2(-tz, tx) end
			for _ = 1, math.floor(Ar / 1800) do -- 색 얼룩
				local a, rad = rnd:NextNumber(0, 6.28), rnd:NextNumber(rin + 6, rout - 6)
				local x, z = pol(rad, a)
				slab(f, "XR", "색 얼룩", jc(rnd:NextNumber() < 0.6 and {92, 90, 86} or {46, 46, 48}, rnd, 5), M.Asphalt, rnd:NextNumber(0.55, 0.75), x, s, DK.wear, z, rnd:NextNumber(12, 30), rnd:NextNumber(6, 12), yawOf(a))
			end
			for _ = 1, math.floor(Ar / 900) do -- 땜질
				local a, rad = rnd:NextNumber(0, 6.28), rnd:NextNumber(rin + 4, rout - 4)
				local x, z = pol(rad, a)
				slab(f, "XR", "땜질", jc(rnd:NextNumber() < 0.6 and {44, 44, 46} or {74, 73, 70}, rnd, 4), M.Asphalt, 0, x, s, DK.patch, z, rnd:NextNumber(4, 12), rnd:NextNumber(3, 7), yawOf(a) + rnd:NextNumber(-0.2, 0.2))
			end
			for _ = 1, math.floor(Ar / 1400) do -- 메운 금 (반지름 방향)
				local a, len = rnd:NextNumber(0, 6.28), rnd:NextNumber(10, 30)
				local rad = rnd:NextNumber(rin + 2 + len / 2, rout - 2 - len / 2)
				local x, z = pol(rad, a)
				sealed(f, "XR", rnd, x, s, z, math.cos(a), math.sin(a), len)
			end
			for _ = 1, 6 do local x, z = pol(rnd:NextNumber(rin + 8, rout - 8), rnd:NextNumber(0, 6.28)); pothole(f, "XR", rnd, x, s, z) end
			for _ = 1, 3 do local x, z = pol(rnd:NextNumber(rin + 15, rout - 15), rnd:NextNumber(0, 6.28)); manhole(f, "XR", rnd, x, s, z) end
			-- 바깥 연석 밑·섬 연석 밑 흙 쌓임
			for _, e in {{rout, 1}, {rin, -1}} do
				local re, sg = e[1], e[2]
				local a = rnd:NextNumber(0, 0.2)
				while a < 6.28 do
					local len = rnd:NextNumber(4, 14)
					local run, h = rnd:NextNumber(0.8, 3), rnd:NextNumber(0.12, 0.35)
					local am = a + len / 2 / re
					local x, z = pol(re - sg * run / 2, am)
					local ox, oz = pol(re + sg * 5, am)
					if rnd:NextNumber() < 0.7 and not masked(ox, oz, 1, false) then
						drift(f, "XR", jc(SAND[rnd:NextInteger(1, 4)], rnd, 6), rnd:NextNumber() < 0.6 and M.Sand or M.Ground, x, s, z, len, run, h, Vector3.new(math.cos(am) * sg, 0, math.sin(am) * sg))
						if rnd:NextNumber() < 0.35 then weeds(f, "XR", rnd, x, s + h * 0.5, z, 0.6) end
					end
					a += (len + rnd:NextNumber(1, 12)) / re
				end
			end
			-- 보도 고리: 빠진 판·색 다른 판·바깥 변 흙 쌓임 (입구 열린 곳 빼고)
			local Aw = math.pi * (wrout ^ 2 - wrin ^ 2)
			local function ringFree(x, z) return not inR(ROPEN, x, z, 3) and not masked(x, z, 2.5, false) end
			for _ = 1, math.floor(Aw / 700) do
				local a, rad = rnd:NextNumber(0, 6.28), rnd:NextNumber(wrin + 3.5, wrout - 3)
				local x, z = pol(rad, a)
				if ringFree(x, z) then
					slab(f, "XR", "빠진 판 흙", jc({102, 88, 68}, rnd, 8), M.Ground, 0, x, ws, 0.03, z, 4.8, 4.8, yawOf(a))
					if rnd:NextNumber() < 0.6 then weeds(f, "XR", rnd, x, ws, z, 1.6) end
				end
			end
			for _ = 1, math.floor(Aw / 260) do
				local a, rad = rnd:NextNumber(0, 6.28), rnd:NextNumber(wrin + 3.5, wrout - 3)
				local x, z = pol(rad, a)
				if ringFree(x, z) then
					local pick = rnd:NextNumber()
					local c = pick < 0.45 and {124, 120, 112} or (pick < 0.75 and {178, 174, 166} or {150, 136, 108})
					slab(f, "XR", "색 다른 판", jc(c, rnd, 5), M.Pavement, rnd:NextNumber(0.45, 0.7), x, ws, 0.02, z, 4.8, 4.8, yawOf(a))
				end
			end
			local a = rnd:NextNumber(0, 0.2)
			while a < 6.28 do
				local len = rnd:NextNumber(3, 12)
				local run, h = rnd:NextNumber(0.8, 2.6), rnd:NextNumber(0.15, 0.4)
				local am = a + len / 2 / wrout
				local x, z = pol(wrout - run / 2, am)
				if rnd:NextNumber() < 0.6 and ringFree(x, z) then
					drift(f, "XR", jc(SAND[rnd:NextInteger(1, 4)], rnd, 6), rnd:NextNumber() < 0.5 and M.Sand or M.Ground, x, ws, z, len, run, h, Vector3.new(math.cos(am), 0, math.sin(am)))
					if rnd:NextNumber() < 0.5 then weeds(f, "XR", rnd, x, ws + h * 0.5, z, 0.6) end
				end
				a += (len + rnd:NextNumber(1, 8)) / wrout
			end
			put(g, f)
		elseif k == "G" then
			local f = Instance.new("Folder"); f.Name = n
			deck(f, Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11]), r[12], col, tr)
			if (r[14] or 0) > 0 then deckDeco(f, Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11]), r[12], Random.new(r[14])) end
			put(g, f, nil)
			if r[13] ~= "" then label(f:FindFirstChild("윗판"), r[13]) end
		elseif k == "P" then -- x z y0 top fx fz r [분리대 윗면 y, 받침 길이 절반] : 기둥 + 해머헤드 머리보(폭 32, 높이 6, 끝 2.5) + 받침
			local x, z, y0, top, r0 = r[6], r[7], r[8], r[9], r[12]
			local f = Instance.new("Folder"); f.Name = n
			local base = Vector3.new(x, top, z)
			local cf = CFrame.lookAt(base, base + Vector3.new(r[10], 0, r[11]))
			cylP("기둥", col, tr, x, z, r0, y0, top - 5.5).Parent = f
			if r[13] then pierFooting(x, r[13], z, r[14], col, tr).Parent = f -- 분리대 위: 윗면 y, 길이 절반
			else cylP("기둥 밑", col, tr, x, z, r0 + 1.2, y0, y0 + 1.2).Parent = f end
			along(f, cf, "머리보", col, tr, 0, -3, 0, 14, 6, 7)
			for _, sd in {1, -1} do
				along(f, cf, "머리보 끝", col, tr, sd * 11.5, -1.25, 0, 9, 2.5, 7)
				alongW(f, cf, "머리보 쐐기", col, tr, sd * 11.5, -4.25, 0, 9, 3.5, 7, -sd, true)
				along(f, cf, "받침", "JOINT", 0, sd * 8, 0.25, 0, 3, 0.5, 3)
			end
			put(g, f, nil)
		elseif k == "LP" then -- 받침 위치(방호벽 위) + 팔 방향
			local f = Instance.new("Folder"); f.Name = n
			local b0 = Vector3.new(r[6], r[7], r[8]); local d = Vector3.new(r[9], 0, r[10])
			rod(f, "기둥", col, tr, b0, b0 + Vector3.new(0, 10, 0), 0.25)
			local tip = b0 + Vector3.new(0, 10.4, 0) + d * 4.5
			rod(f, "팔", col, tr, b0 + Vector3.new(0, 9.6, 0), tip, 0.15)
			local hd = mk("Part", "등", "LIGHT", 0); hd.Size = Vector3.new(0.9, 0.35, 2)
			hd.CFrame = CFrame.lookAt(tip - Vector3.new(0, 0.3, 0), tip - Vector3.new(0, 0.3, 0) + d) ; hd.Parent = f
			put(g, f, nil)
		elseif k == "S" then -- 가운데 윗면 + 진행 방향 + 글 2개
			local f = Instance.new("Folder"); f.Name = n
			local c = Vector3.new(r[6], r[7], r[8])
			local cf = CFrame.lookAt(c, c + Vector3.new(r[9], 0, r[10]))
			for _, sd in {1, -1} do
				along(f, cf, "기둥", col, tr, sd * 19.4, 8.5, 0, 0.9, 10, 0.9)
				local bd = along(f, cf, "표지판", "SIGN", 0, sd * 9.5, 11.6, 0.9, 15, 4.6, 0.3)
				local sgui = Instance.new("SurfaceGui"); sgui.Face = Enum.NormalId.Back; sgui.PixelsPerStud = 20
				local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1
				t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.new(1, 1, 1)
				t.Text = sd < 0 and r[11] or r[12]; t.Parent = sgui; sgui.Parent = bd
			end
			along(f, cf, "보 위", col, tr, 0, 14, 0, 40, 0.8, 0.8)
			along(f, cf, "보 아래", col, tr, 0, 9.0, 0, 40, 0.5, 0.5)
			put(g, f, nil)
		elseif k == "RB" then -- 끊긴 면 철근: x y z(윗면 가운데) 바깥 ox oz 개수 씨앗 폭
			local f = Instance.new("Folder"); f.Name = n
			local rnd = Random.new(r[12])
			local o = Vector3.new(r[9], 0, r[10]); local lat = Vector3.new(-r[10], 0, r[9])
			local c = Vector3.new(r[6], r[7], r[8])
			for j = 1, r[11] do
				local u = rnd:NextNumber(-r[13] / 2 + 1, r[13] / 2 - 1)
				local dy = (math.abs(u) < 11 and rnd:NextNumber() < 0.5) and -rnd:NextNumber(2, 6) or -rnd:NextNumber(0.3, 1.2)
				local p0 = c + lat * u + Vector3.new(0, dy, 0) - o * 0.5
				local L = rnd:NextNumber(2, 7)
				local p1 = p0 + o * L + lat * rnd:NextNumber(-1, 1) + Vector3.new(0, -rnd:NextNumber(0.3, L * 0.6), 0)
				local rb = rod(f, "철근", col, tr, p0, p1, 0.12); rb.CanCollide = false -- 걸려 넘어지지 않게 (무너진 칸 비탈로 걸어 올라감)
			end
			put(g, f, nil)
		elseif k == "RU" then -- 잔해 더미: x y(땅) z 반지름 개수 최소 최대 씨앗
			local f = Instance.new("Folder"); f.Name = n
			local rnd = Random.new(r[13])
			for j = 1, r[10] do
				local a, d = rnd:NextNumber(0, math.pi * 2), r[9] * math.sqrt(rnd:NextNumber())
				local sz = Vector3.new(rnd:NextNumber(r[11], r[12]), rnd:NextNumber(r[11], r[12]) * 0.6, rnd:NextNumber(r[11], r[12]))
				local p = mk("Part", "잔해", col, tr); p.Size = sz
				p.CFrame = CFrame.new(r[6] + math.cos(a) * d, r[7] + sz.Y * 0.25, r[8] + math.sin(a) * d)
					* CFrame.Angles(rnd:NextNumber(-0.5, 0.5), rnd:NextNumber(0, 6.28), rnd:NextNumber(-0.5, 0.5))
				p.Parent = f
			end
			put(g, f, nil)
		elseif k == "L" then
			put(g, rod(Instance.new("Folder"), n, col, tr, Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11]), r[12]), r[13])
		elseif k == "Q" then -- cx cz 반지름 개수 길이 폭 y0 y1
			local f = Instance.new("Folder"); f.Name = n
			for j = 0, r[9] - 1 do
				local a = j / r[9] * math.pi * 2
				local pos = Vector3.new(r[6] + math.cos(a) * r[8], (r[12] + r[13]) / 2, r[7] + math.sin(a) * r[8])
				local rnd = r[14] and Random.new(r[14] + j)
				if not rnd or rnd:NextNumber() > 0.08 then
					local p = mk("Part", n, col, tr)
					p.Size = Vector3.new(r[11], r[13] - r[12], r[10])
					p.CFrame = CFrame.lookAt(pos, pos + Vector3.new(-math.sin(a), 0, math.cos(a)))
					p.Parent = f
					if rnd then deflags(p); p.Color = fade(col, rnd); p.Transparency = rnd:NextNumber(0, 0.3) end
				end
			end
			put(g, f)
		else
			error("모르는 줄 종류 " .. tostring(k))
		end
	end)
	if not ok then table.insert(fails, i .. ":" .. tostring(err)) end
end
tmp:Destroy()
root.Parent = workspace
for n, f in groups do f.Parent = root; task.wait() end

-- 검사: 맵 범위, 기존 맵과 겹침, 지형
local zmax, zmin, xmin, xmax, np = -1e9, 1e9, 1e9, -1e9, 0
for _, p in root:GetDescendants() do
	if p:IsA("BasePart") then
		np += 1
		local cf, s = p.CFrame, p.Size
		local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2
		local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2
		zmax = math.max(zmax, cf.Z + hz); zmin = math.min(zmin, cf.Z - hz)
		xmin = math.min(xmin, cf.X - hx); xmax = math.max(xmax, cf.X + hx)
	end
end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = {root}
local others = workspace:GetPartBoundsInBox(CFrame.new(0, 100, -1480), Vector3.new(1840, 400, 1420), op)
local trp = RaycastParams.new(); trp.FilterType = Enum.RaycastFilterType.Include; trp.FilterDescendantsInstances = {workspace.Terrain}
local terr = 0
for x = -900, 900, 40 do for z = -780, -2180, -40 do
	if workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -500, 0), trp) then terr += 1 end
end end
local cs = {}
for n, c in counts do table.insert(cs, n .. " " .. c) end
-- 로터리 둘레 보도 이어짐: 반지름 114 원 위 72 점 중 보도/연석 높이(0.9 이상) 또는 차도 입구
local chk = RaycastParams.new(); chk.FilterType = Enum.RaycastFilterType.Include; chk.FilterDescendantsInstances = {root}
local walk, road, hole = 0, 0, 0
for j = 0, 71 do
	local a = j / 72 * math.pi * 2
	local h = workspace:Raycast(Vector3.new(math.cos(a) * 114, 50, -1160 + math.sin(a) * 114), Vector3.new(0, -60, 0), chk)
	if not h then hole += 1 elseif h.Position.Y > 0.9 then walk += 1 else road += 1 end
end
-- 고가 윗면 높이 확인 + 대계단 위 지나갈 수 있는지
local hwc = {}
for _, c in (--@@CHECK@@) do
	local h = workspace:Raycast(Vector3.new(c[2], 300, c[3]), Vector3.new(0, -400, 0), chk)
	table.insert(hwc, string.format("%s %.1f/%.1f", c[1], h and h.Position.Y or -1, c[4]))
end
local function clear(x, z, y0)
	local up = workspace:Raycast(Vector3.new(x, y0 + 0.5, z), Vector3.new(0, 200, 0), chk)
	return up and (up.Position.Y - y0) or 999
end
local stairs = string.format("대계단 위 머리 공간 x0 z-1526 %.1f, x0 z-1536 %.1f, x-30 z-1536 %.1f", clear(0, -1526, 24.5), clear(0, -1536, 24.5), clear(-30, -1536, 24.5))
local fallenOk = workspace:Raycast(Vector3.new(0, 30, -1526), Vector3.new(0, -60, 0), chk)
stairs ..= string.format(", 계단 끝 바닥 %.1f", fallenOk and fallenOk.Position.Y or -1)
local dcs = {}
local dtot = 0
for kk, c in DC do table.insert(dcs, kk .. " " .. c); dtot += c end
return string.format("꾸밈 파트 %d (%s)\n", dtot, table.concat(dcs, ", ")) .. string.format("고가: %s\n%s\n", table.concat(hwc, ", "), stairs) .. string.format("줄 %d, 파트 %d, CSG %d, 실패 %d %s\n%s\n범위 x %.0f..%.0f z %.0f..%.0f\n다른 파트 겹침 %d, 지형 %d\n로터리 r114: 보도 %d 차도 %d 빈칸 %d",
	#D, np, ncsg, #fails, table.concat(fails, " | "), table.concat(cs, ", "), xmin, xmax, zmin, zmax, #others, terr, walk, road, hole)
