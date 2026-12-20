-- 맵 밖으로 나가는 차도 끝 7곳 "막힌 길" 보강 (Town2 ⑦-20 ④-2, 마을 place 82342558870429)
--  town2_road_ends.lua(A·B·E)·town2_south_block.lua(남쪽 셋)가 만든 둔덕은 그대로 두고 모자란 것만 더한다:
--  · 흙 혀: 자로 자른 듯한 흙 경계를 들쭉날쭉하게 차도·보도 위로 흘림 (지형 높이 = 칸 가운데 + 4×점유 → 높이를 정확히 씀)
--  · 들뜬 아스팔트 판·바위·잔해 더미, 차도·연석·보도를 둔덕 속으로 늘림 (새 파트, 원래 파트는 안 건드림)
--  · 흙에 묻혀 안 보이던 방호벽 JB_A_큰길*·북쪽* 을 앞으로 꺼냄, B·E 는 방호벽 새로
--  · 큰길 동끝: 분리대 끝 800 → 769 (반원) = 유턴 틈, 그 자리 픽업은 북쪽 보도 흙에 반쯤 묻음
--  · 비탈에 떠 있던 잔해(밑판 최대 5~6 뜸)를 비탈 기울기에 맞춰 앉힘
-- _G.RB_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사 (지형 쓴 뒤 레이는 옛 높이 → 꼭 따로 한 번 더)
-- 되돌리기 순서: RB 0 → LE 0 → (HJ 0) → RC 0 → PR → RE. 그 스크립트를 다시 돌릴 때도 RB 0 먼저, 끝나고 RB 1.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.RB_STAGE or 1
local SS = game:GetService("ServerStorage")
local PFS = game:GetService("PathfindingService")
local WS = workspace
local T = WS.Terrain
local ROAD = WS.Town2_Blockout["길"]
local PROPS = WS.Town2_Props
local ENDS, SOUTH = WS.Town2_RoadEnds, WS.Town2_SouthBlock
local AS = SS.Assets
local OUT_NAME, STASH_NAME = "Town2_RoadBlocks", "Town2_RoadBlocksStash"
local V2, V3, CA = Vector2.new, Vector3.new, CFrame.Angles
local GROUND, ROCK, AIR = Enum.Material.Ground, Enum.Material.Rock, Enum.Material.Air
local OUT = {}
local function log(s) table.insert(OUT, s) end
local function clean(s)
	while true do
		local n, p = utf8.len(s)
		if n then return s end
		s = s:sub(1, p - 1) .. "?" .. s:sub(p + 1)
	end
end

-- ── 끝마다 한 줄 ──
-- plate·heap·jb 의 u 는 그 자리 흙 앞줄(−reach)에서 잰 값, 나머지 u 는 절대값
-- plate 기울기 − = 안쪽(마을 쪽) 끝이 들림, + (34 이상) = 흙에서 삐죽 솟음
-- u = 바깥쪽 거리 (0 = 지금 흙이 차도와 만나는 줄), w = 옆 (x 로 나가는 길은 z − cz, z 로 나가는 길은 x − cx)
-- hw 차도 반폭, ww 보도 끝까지, y 차도 밑(= 땅), edge 차도 파트 끝, ext 늘릴 끝, wmin/wmax 흙 폭
-- tong {w, 길이, 폭}: 긴 흙 혀 / bump {u, w, 높이, 폭}: 더미 / plate {u, w, 크기, 기울기, 돌림} / rock {u, w, 반지름}
-- heap {이름, u, w, 돌림} / jb {u, w, 돌림, 기욺, 원래 이름 또는 nil}
local E = {
	{ id = "큰길 동", ax = "x", d = 1, o = 804, c = -1161, hw = 29, ww = 47, y = 0.5, edge = 816, ext = 830, wmin = -55, wmax = 55, seed = 3.3, base = 2.6, uturn = 767,
		tong = { { -23, 12, 5 }, { -38, 10, 6 }, { 35, 11, 5 }, { 11, 6, 5 } },
		bump = { { 9, -37, 5.5, 7 }, { 4, 8, 3.2, 6 } },
		plate = { { 0.5, 2, 9, -14, 20 }, { 4, 12, 9, 46, 30 }, { 3.5, -16, 8.5, 42, -40 }, { 4, 22, 8, 44, -25 } },
		rock = { { -5, 33, 2.3 }, { 1, 24, 2.8 }, { -6, -26, 1.9 }, { 3, -12, 3.1 }, { 5, 39, 3.2 }, { 8, 5, 3 } },
		heap = { { "RubblePile_S", 11, 17, 40 }, { "RubblePile_S", 9, -5, 115 } },
		jb = { { -3.6, -22.5, 4, 0, "JB_A_큰길1" }, { -3.9, -11, -4, 0, "JB_A_큰길2" }, { -8.5, 1.5, 24, 0, "JB_A_큰길3" }, { -3.6, 12.4, -5, 8, "JB_A_큰길4" }, { -4, 22.8, 4, 0, "JB_A_큰길5" } } },
	{ id = "북쪽 길 동", ax = "x", d = 1, o = 804, c = -1436, hw = 16, ww = 32, y = 0.5, edge = 816, ext = 823, wmin = -37, wmax = 38, seed = 9.1, base = 3,
		tong = { { -24, 11, 5 }, { 4, 12, 5 }, { 24, 9, 5 } },
		bump = { { 5, -25, 5, 7 }, { 4, 6, 3.4, 6 } },
		plate = { { 0.5, 0.2, 8.5, -14, 15 }, { 3.5, -9, 8, 46, 35 }, { 3.5, 10, 8, 43, -30 } },
		rock = { { -5, -23, 2.5 }, { 0, -15, 2 }, { -4, 22, 2.1 }, { 4, 15, 3 }, { 6, 27, 3.2 } },
		heap = { { "RubblePile_S", 12, 1, 70 }, { "RubblePile_S", 5, -25, 20 } },
		jb = { { -4, -10.4, -4, 0, "JB_A_북쪽1" }, { -9.5, 2.5, 27, 0, "JB_A_북쪽2" }, { -3.8, 10.4, 5, 8, "JB_A_북쪽3" } } },
	{ id = "큰길 서", ax = "x", d = -1, o = -897, c = -1161, hw = 29, ww = 47, y = 0.5, edge = -912, ext = -928, wmin = -55, wmax = 55, seed = 14.7, base = 2,
		tong = { { -24, 10, 4.5 }, { 10, 12, 4.5 }, { 36, 10, 6 }, { -40, 8, 5 } },
		bump = { { 5, 7, 4.2, 7 }, { 6, -30, 4.5, 7 }, { 12, 22, 3, 7 } },
		plate = { { 1.5, 1.2, 9, -14, -20 }, { 4, -16, 9, 46, 35 }, { 4, 18, 8.5, 42, -30 } },
		rock = { { -6, 34, 2.4 }, { 1, 25, 3 }, { -7, -24, 2 }, { 2, -9, 3.3 }, { 5, -37, 3 }, { 7, 8, 3.6 }, { -9, 9, 1.8 } },
		heap = { { "RubblePile_S", 11, 5, 10 }, { "RubblePile_S", 11, -29, 85 } },
		jb = { { -2, -22, -4, 0 }, { -1.8, -10.6, 4, 0 }, { -7.5, 2, -24, 0 }, { -1.6, 12.4, 3, 8 }, { -2, 23, -5, 0 } } },
	{ id = "L2 동", ax = "x", d = 1, o = 899, c = -2080, hw = 16, ww = 32, y = 104.5, edge = 908, ext = 922, wmin = -38, wmax = 38, seed = 21.9, base = 2.6,
		tong = { { -14, 9, 5 }, { 24, 8, 5 }, { -27, 8, 5 } },
		bump = { { 4, -12, 3.6, 6 }, { 8, 14, 3, 7 } },
		plate = { { 0, 1.5, 8, -14, 25 }, { 3.5, 10, 8, 44, -30 } },
		rock = { { -4, -21, 2.2 }, { 1, 3, 2.6 }, { 3, 18, 3 }, { 5, -24, 3 } },
		heap = { { "RubblePile_S", 10, -8, 50 } },
		jb = { { -2.8, -8.6, 5, 0 } } },
	{ id = "남서", ax = "z", d = 1, o = -788, c = -440, hw = 16, ww = 32, y = 0.5, edge = -780, ext = -766, wmin = -38, wmax = 38, seed = 30.2, base = 0.8, amp = 1.6,
		tong = { { 4, 7, 3 }, { 22, 9, 5 }, { -24, 7, 5 } },
		bump = { { 4, 12, 3.4, 6 } },
		plate = { { 4, 14, 7.5, 45, 25 }, { 3.5, -5, 7, 42, -35 } },
		rock = { { -3, 19, 2 }, { 1, -20, 2.5 }, { 3, 25, 2.9 } }, heap = {}, jb = {} },
	{ id = "중앙 남", ax = "z", d = 1, o = -788, c = 0, hw = 24, ww = 44, y = 0.5, edge = -780, ext = -766, wmin = -50, wmax = 50, seed = 41.4, base = 0.8, amp = 1.6,
		tong = { { -10.5, 8, 3 }, { 32, 9, 5 }, { -36, 7, 5 }, { 10.5, 8, 3 } },
		bump = { { 4, -15, 3.4, 6 }, { 5, 22, 3.6, 6 } },
		plate = { { 4.5, 1, 8, 44, -25 }, { 4.5, 19, 7.5, 42, 35 } },
		rock = { { -3, 27, 2.2 }, { 1, -27, 2.7 }, { 2, 9, 2.4 }, { 4, -35, 3 } }, heap = {}, jb = {} },
	{ id = "동남", ax = "z", d = 1, o = -788, c = 440, hw = 16, ww = 32, y = 0.5, edge = -780, ext = -766, wmin = -38, wmax = 38, seed = 52.8, base = 0.8, amp = 1.6,
		tong = { { -5, 8, 3 }, { 22, 7, 5 }, { -24, 8, 5 } },
		bump = { { 4, -9, 3.4, 6 } },
		plate = { { 4.5, -13, 7.5, 44, -25 }, { 4.5, 5, 7, 42, 35 } },
		rock = { { -3, -19, 2 }, { 1, 19, 2.6 }, { 4, -25, 2.8 } }, heap = {}, jb = {} },
}
local function at(e, u, w)   -- (u, w) → 세계 x, z
	if e.ax == "x" then return e.o + e.d * u, e.c + w end
	return e.c + w, e.o + e.d * u
end
local function uw(e, x, z)
	if e.ax == "x" then return (x - e.o) * e.d, z - e.c end
	return (z - e.o) * e.d, x - e.c
end
local function yaw(e)   -- 로컬 +X = 바깥쪽 이 되는 돌림
	if e.ax == "x" then return e.d == 1 and 0 or math.pi end
	return e.d == 1 and -math.pi / 2 or math.pi / 2
end
local function reach(e, w)
	local r = e.base + (e.amp or 4) * math.noise(w / 7.3, e.seed) + (e.amp or 4) / 2 * math.noise(w / 3.7, e.seed + 5)
	for _, t in e.tong do r = math.max(r, t[2] * math.exp(-((w - t[1]) / t[3]) ^ 2)) end
	return math.clamp(r, 0.5, 13)
end
local function lineU(e, w, half)   -- 폭 안 흙 앞줄의 평균 u
	local t = 0
	for i = -2, 2 do t += reach(e, w + half * i / 2) end
	return -t / 5
end
local function toeH(e, u, w)   -- 흙 높이 (차도 밑 y 기준), 없으면 nil
	if w < e.wmin or w > e.wmax or u > 20 then return nil end
	local s = u + reach(e, w)
	local side = math.min(1, (w - e.wmin) / 8, (e.wmax - w) / 8)
	if e.id == "북쪽 길 동" then side = math.min(1, (e.wmax - w) / 8) end   -- 북쪽은 옹벽에 붙음
	local h = s > 0 and math.min(0.45 + s * 0.17 + s * s * 0.011, 4.4) or -1
	for _, b in e.bump do
		local q = ((u - b[1]) ^ 2 + (w - b[2]) ^ 2) / (b[4] * b[4])
		if s > 0 then h = math.max(h, b[3] * math.exp(-q)) end
	end
	if h <= 0 then return nil end
	return h * side + 0.35 * math.noise(u / 5, w / 5, e.seed)
end

-- ── 보관 ──
local function sub(name)
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then s = Instance.new("Folder"); s.Name = STASH_NAME; s.Parent = SS end
	local f = s:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = s end
	return f
end
local function rec(folder, o)
	local v = Instance.new("ObjectValue"); v.Name = "o"; v.Value = o; v.Parent = sub(folder)
	return v
end
local function stashObj(o)
	local par = Instance.new("ObjectValue"); par.Name = "par"; par.Value = o.Parent
	local v = rec("Objects", o); par.Parent = v; o.Parent = v
end
local function recMove(u) rec("Moved", u):SetAttribute("OrigPivot", u:GetPivot()) end
local function undo()
	local f = WS:FindFirstChild(OUT_NAME)
	if f then f:Destroy() end
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then log("되돌릴 것 없음"); return end
	local n, lost = { 0, 0, 0, 0 }, 0
	for _, v in sub("Cut"):GetChildren() do
		if v.Value then v.Value.Size = v:GetAttribute("Size"); v.Value.CFrame = v:GetAttribute("CF"); n[1] += 1 else lost += 1 end
	end
	for _, v in sub("Moved"):GetChildren() do
		if v.Value then v.Value:PivotTo(v:GetAttribute("OrigPivot")); n[2] += 1 else lost += 1 end
	end
	for _, v in sub("Objects"):GetChildren() do
		if v.Value and v.par.Value then v.Value.Parent = v.par.Value; n[3] += 1 else lost += 1 end
	end
	for _, tb in sub("Terrain"):GetChildren() do
		local c = tb:GetAttribute("Corner"); T:PasteRegion(tb, Vector3int16.new(c.X, c.Y, c.Z), true); n[4] += 1
	end
	assert(lost == 0, "잃은 보관물 " .. lost .. " — 보관함을 지우지 않음")
	s:Destroy()
	log(string.format("되돌림: 크기 %d, 제자리 %d, 꺼냄 %d, 지형 %d", n[1], n[2], n[3], n[4]))
end

-- ── 도형 도우미 (town2_l1_east.lua 와 같음) ──
local function copyLook(dst, tmpl)
	dst.Anchored = true
	dst.Material = tmpl.Material; dst.MaterialVariant = tmpl.MaterialVariant
	dst.Color = tmpl.Color; dst.Reflectance = tmpl.Reflectance
	dst.CanCollide = tmpl.CanCollide; dst.CastShadow = tmpl.CastShadow
	dst.TopSurface = Enum.SurfaceType.Smooth; dst.BottomSurface = Enum.SurfaceType.Smooth
end
local function tri(tmpl, name, a2, b2, c2, y0, y1, parent)
	local ym, th = (y0 + y1) / 2, y1 - y0
	local a, b, c = V3(a2.X, ym, a2.Y), V3(b2.X, ym, b2.Y), V3(c2.X, ym, c2.Y)
	local ab, ac, bc = b - a, c - a, c - b
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then c, a = a, c
	elseif acd > bcd and acd > abd then a, b = b, a end
	ab, ac, bc = b - a, c - a, c - b
	if ac:Cross(ab).Magnitude < 1e-4 then return end
	local right = ac:Cross(ab).Unit
	local up = bc:Cross(right).Unit
	local back = bc.Unit
	local h = math.abs(ab:Dot(up))
	local l1, l2 = math.abs(ab:Dot(back)), math.abs(ac:Dot(back))
	for _, e in { { l1, (a + b) / 2, right, back }, { l2, (a + c) / 2, -right, -back } } do
		if e[1] > 0.01 and h > 0.01 then
			local w = Instance.new("WedgePart")
			copyLook(w, tmpl); w.Name = name
			w.Size = V3(th, h, e[1])
			w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4])
			w.Parent = parent
		end
	end
end
local function minmaxY(m)
	local lo, hi = 1e9, -1e9
	for _, d in (m:IsA("BasePart") and { m } or m:GetDescendants()) do
		if d:IsA("BasePart") then
			local s, cf = d.Size / 2, d.CFrame
			local ey = math.abs(cf.XVector.Y) * s.X + math.abs(cf.YVector.Y) * s.Y + math.abs(cf.ZVector.Y) * s.Z
			lo = math.min(lo, cf.Y - ey); hi = math.max(hi, cf.Y + ey)
		end
	end
	return lo, hi
end

-- ── 지형 높이를 칸에서 바로 읽기 (레이는 고친 직후 옛 값) ──
local function field(x0, x1, z0, z1, y0, y1)
	local f4, c4 = function(v) return math.floor(v / 4) * 4 end, function(v) return math.ceil(v / 4) * 4 end
	x0, z0, y0, x1, z1, y1 = f4(x0), f4(z0), f4(y0), c4(x1), c4(z1), c4(y1)
	local reg = Region3.new(V3(x0, y0, z0), V3(x1, y1, z1))
	local mat, occ = T:ReadVoxels(reg, 4)
	local F = { reg = reg, mat = mat, occ = occ, x0 = x0, y0 = y0, z0 = z0, n = occ.Size }
	function F.cell(i, k)
		i, k = math.clamp(i, 1, F.n.X), math.clamp(k, 1, F.n.Z)
		for j = F.n.Y, 1, -1 do
			if occ[i][j][k] > 0.004 and mat[i][j][k] ~= AIR then return y0 + 4 * j - 2 + 4 * occ[i][j][k] end
		end
		return y0
	end
	function F.h(x, z)
		local a, b = (x - x0) / 4 + 0.5, (z - z0) / 4 + 0.5
		local i, k = math.floor(a), math.floor(b)
		local s, t = a - i, b - k
		return (F.cell(i, k) * (1 - s) + F.cell(i + 1, k) * s) * (1 - t) + (F.cell(i, k + 1) * (1 - s) + F.cell(i + 1, k + 1) * s) * t
	end
	return F
end
local function saveTB(name, a, b)   -- 셀 좌표 a..b
	local tb = T:CopyRegion(Region3int16.new(Vector3int16.new(a.X, a.Y, a.Z), Vector3int16.new(b.X, b.Y, b.Z)))
	tb.Name = name; tb:SetAttribute("Corner", a); tb.Parent = sub("Terrain")
end

local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local function fol(n) local f = Instance.new("Folder"); f.Name = n; f.Parent = root; return f end
	local fExt, fPl, fHp, fJb, fMed = fol("Ext"), fol("Plates"), fol("Heaps"), fol("Barrier"), fol("Median")
	local mainRoad = ROAD["큰길 동서 차도_0"]
	local nExt, nCell = 0, 0
	local paint = {}
	for _, u in PROPS.RoadPaint:GetDescendants() do
		if u:IsA("BasePart") and u.Name:find("RP_Mid") and u.CFrame.YVector.Y > 0.99 then table.insert(paint, u) end
	end
	assert(#paint > 0, "노면 선 본보기 없음")
	table.sort(paint, function(a, b) return a.Name < b.Name end)

	for _, e in E do
		local g = e.y
		-- (가) 흙 혀
		local xa, za = at(e, -18, e.wmin - 4)
		local xb, zb = at(e, 22, e.wmax + 4)
		local F = field(math.min(xa, xb), math.max(xa, xb), math.min(za, zb), math.max(za, zb), g - 8, g + 16)
		saveTB(e.id, V3(F.x0 / 4 - 1, F.y0 / 4 - 1, F.z0 / 4 - 1), V3(F.x0 / 4 + F.n.X, F.y0 / 4 + F.n.Y, F.z0 / 4 + F.n.Z))
		for i = 1, F.n.X do
			for k = 1, F.n.Z do
				local x, z = F.x0 + 4 * i - 2, F.z0 + 4 * k - 2
				local u, w = uw(e, x, z)
				local h = toeH(e, u, w)
				if h and h > 0.2 then
					local H = g + h
					if H > F.cell(i, k) + 0.05 then
						local rk = math.noise(x / 9, z / 9, e.seed) > 0.28 and ROCK or GROUND
						for j = 1, F.n.Y do
							local c = F.y0 + 4 * j - 2
							local o = math.clamp((H - c) / 4, 0, 1)
							if o > F.occ[i][j][k] then F.occ[i][j][k] = o; F.mat[i][j][k] = rk end
						end
						nCell += 1
					end
				end
			end
		end
		T:WriteVoxels(F.reg, 4, F.mat, F.occ)
		-- 바위 (지형 공, 아래 절반 묻힘)
		for _, r in e.rock do
			local x, z = at(e, r[1], r[2])
			T:FillBall(V3(x, math.max(F.h(x, z), g) + r[3] * 0.1, z), r[3], ROCK)
		end

		-- (나) 둔덕 속으로 늘림: 끝에 닿는 차도·보도·연석마다 새 파트
		for _, p in ROAD:GetChildren() do
			if p:IsA("Part") and p.Position.Y > g - 1 and p.Position.Y < g + 1.2 and not p.Name:find("분리대") then
				local c, s = p.Position, p.Size
				local along = e.ax == "x" and c.X + e.d * s.X / 2 or c.Z + e.d * s.Z / 2
				local _, w = uw(e, c.X, c.Z)
				if math.abs(along - e.edge) < 0.3 and math.abs(w) < e.ww then
					local q = p:Clone(); q:ClearAllChildren()
					for a in q:GetAttributes() do q:SetAttribute(a, nil) end
					local len = math.abs(e.ext - e.edge)
					local mid = (e.ext + e.edge) / 2
					if e.ax == "x" then q.Size = V3(len, s.Y, s.Z); q.CFrame = CFrame.new(mid, c.Y, c.Z)
					else q.Size = V3(s.X, s.Y, len); q.CFrame = CFrame.new(c.X, c.Y, mid) end
					q.Parent = fExt; nExt += 1
				end
			end
		end

		-- (다) 들뜬 아스팔트 판: 울퉁불퉁한 6~7각형, 바깥쪽이 들리고 안쪽 끝은 흙·차도에 묻힘
		for i, pl in e.plate do
			local rng = Random.new(math.floor(e.seed * 100) + i)
			local m = Instance.new("Model"); m.Name = "들뜬판_" .. e.id .. i
			local n, pts = rng:NextInteger(6, 7), {}
			for a = 0, n - 1 do
				local t = 2 * math.pi * (a + rng:NextNumber(-0.22, 0.22)) / n
				local r = pl[3] / 2 * rng:NextNumber(0.82, 1.12)
				table.insert(pts, V2(r * math.cos(t), r * 0.8 * math.sin(t)))
			end
			for a = 1, n do tri(mainRoad, "판", V2(0, 0), pts[a], pts[a % n + 1], -0.8, 0, m) end
			for a = 1, n do   -- 깨진 옆면 밑 자갈층 (조금 안쪽)
				tri({ Material = Enum.Material.Concrete, MaterialVariant = "", Color = Color3.fromRGB(96, 90, 82), Reflectance = 0, CanCollide = true, CastShadow = true },
					"판 밑", V2(0, 0), pts[a] * 0.93, pts[a % n + 1] * 0.95, -1.5, -0.8, m)
			end
			-- 찢긴 차선 조각 (맵의 낡은 차선 그대로): 차도였다는 것이 보이게
			local q = paint[(i + math.floor(e.seed)) % #paint + 1]:Clone()
			q.Size = V3(q.Size.X, q.Size.Y, pl[3] * 0.66)
			q.CFrame = CFrame.new(0, q.Size.Y / 2 + 0.005, pl[3] * 0.1) * CA(0, math.pi / 2 + math.rad(6), 0)
			q.Parent = m
			m.WorldPivot = CFrame.new()
			local pu = lineU(e, pl[2], pl[3] / 2) + pl[1]
			local x, z = at(e, pu, pl[2])
			-- 로컬 +X 바깥쪽이 들림 → Z 축 회전 +
			m:PivotTo(CFrame.new(x, 0, z) * CA(0, yaw(e) + math.rad(pl[5]) * 0.5, 0) * CA(math.rad(pl[5] * 0.1), 0, math.rad(pl[4])))
			-- 안쪽 낮은 끝의 윗면이 흙(또는 차도) 윗면보다 조금 아래
			local up = pl[4] < 0 and 1 or -1   -- 낮은 끝 쪽
			local ix, iz = at(e, pu + up * pl[3] * 0.4, pl[2])
			local top = math.max(F.h(ix, iz), g + 0.1) + (pl[4] < 0 and -0.1 or 0.5)
			m:PivotTo(m:GetPivot() + V3(0, top + math.sin(math.rad(math.abs(pl[4]))) * pl[3] * 0.4, 0))
			m.Parent = fPl
		end

		-- (라) 잔해 더미: 흙 비탈에 맞춰 기울이고 밑판을 묻음
		for _, hp in e.heap do
			local m = AS.City.Debris[hp[1]]:Clone(); m.Name = "더미_" .. e.id
			local x, z = at(e, lineU(e, hp[3], 4) + hp[2], hp[3])
			m:PivotTo(CFrame.new(x, g, z) * CA(0, math.rad(hp[4]), 0))
			m.Parent = fHp
			m:SetAttribute("Seat", true)
		end

		-- (마) 방호벽: 긴 쪽이 길을 가로지름
		for i, b in e.jb do
			local m
			if b[5] then m = ENDS[b[5]]; recMove(m)
			else m = AS.City.Props.JerseyBarrier:Clone(); m.Name = "JB_" .. e.id .. i; m.Parent = fJb end
			local x, z = at(e, lineU(e, b[2], 5) + b[1], b[2])
			m:PivotTo(CFrame.new(x, g + 1, z) * CA(0, yaw(e) + math.rad(b[3]), 0) * CA(0, 0, math.rad(b[4])))
			m:PivotTo(m:GetPivot() + V3(0, g + 0.08 - minmaxY(m), 0))
		end
		task.wait()
	end

	-- (바) 큰길 동끝 유턴 틈: 분리대 끝을 769 로 (교각 받침 ..763.7), 위에 있던 꾸밈은 보관
	do
		local med
		for _, p in ROAD:GetChildren() do
			if p.Name == "분리대" and p:IsA("Part") and math.abs(p.Position.Z + 1160) < 0.3 and math.abs(p.Position.X + p.Size.X / 2 - 800) < 0.3 then med = p end
		end
		assert(med, "큰길 분리대 없음")
		local v = rec("Cut", med); v:SetAttribute("CF", med.CFrame); v:SetAttribute("Size", med.Size)
		local x0, c, s, nose = med.Position.X - med.Size.X / 2, med.Position, med.Size, 766
		med.Size = V3(nose - x0, s.Y, s.Z); med.CFrame = CFrame.new((x0 + nose) / 2, c.Y, c.Z)
		local C, pr = V2(nose, c.Z), nil
		for i = 0, 12 do
			local a = math.rad(-90 + 15 * i)
			local q = V2(C.X + s.Z / 2 * math.cos(a), C.Y + s.Z / 2 * math.sin(a))
			if pr then tri(med, "분리대 끝", C, pr, q, c.Y - s.Y / 2, c.Y + s.Y / 2, fMed) end
			pr = q
		end
		local nS = 0
		for _, f in PROPS:GetChildren() do
			if f.Name ~= "Wrecks" then
				for _, u in f:GetDescendants() do
					if u:IsA("BasePart") and not u:FindFirstAncestorWhichIsA("Model") and u.Position.X > 768 and u.Position.X < 801 and math.abs(u.Position.Z - c.Z) < 4.2 and u.Position.Y < 6 and u.Position.Y > 0 then
						stashObj(u); nS += 1
					end
				end
			end
		end
		log("분리대 위 꾸밈 치움 " .. nS)
		-- 틈에 있던 픽업 → 북쪽 보도, 뒤가 흙에 묻힘 (차 앞이 마을 쪽)
		local pk = PROPS.Wrecks["067_Wreck_Pickup_Crash_Gray"]
		recMove(pk)
		local cf = pk:GetPivot()
		pk:PivotTo(CFrame.new(803, 1.1, -1201) * CA(0, math.rad(8), 0) * CFrame.new(-cf.Position) * cf)
		local box = pk:GetBoundingBox()
		pk:PivotTo(pk:GetPivot() + V3(803 - box.X, 0, -1201 - box.Z))
		pk:PivotTo(pk:GetPivot() + V3(0, 1.1 - minmaxY(pk) - 0.5, 0))
		-- 유턴해서 나가는 차로를 막던 승합 → 남쪽 보도 흙에 반쯤 묻음 (길을 피해 돌아가려다 박힌 모습)
		local van = PROPS.Wrecks["228_Wreck_Van_Crash_Beige"]
		recMove(van)
		van:PivotTo(van:GetPivot() * CA(0, math.rad(14), 0))
		local vb = van:GetBoundingBox()
		van:PivotTo(van:GetPivot() + V3(800 - vb.X, 0, -1118 - vb.Z))
		van:PivotTo(van:GetPivot() + V3(0, 1.1 - minmaxY(van) - 0.5, 0))
	end

	-- (바2) L2 동끝 돌릴 자리: 길을 막던 픽업 → 북쪽 보도 흙에 박힘, 불탄 세단 → 북쪽 연석 옆에 나란히 (남쪽 19 비움)
	-- 돌림은 상자의 −Z 방향 (상자 긴 쪽은 X) → 3·184 = 길과 나란히
	for _, v in { { "208_Wreck_Pickup_Rust_Gray", 887, -2104.8, 3, 0.5 }, { "233_Wreck_Sedan_Burnt_V", 856, -2088.6, 184, 0 } } do
		local m = PROPS.Wrecks[v[1]]
		recMove(m)
		local b = m:GetBoundingBox()
		local y0 = math.atan2(-b.LookVector.X, -b.LookVector.Z)
		local bottom = v[5] > 0 and 105.1 or minmaxY(m)
		m:PivotTo(CFrame.new(v[2], b.Y, v[3]) * CA(0, math.rad(v[4]) - y0, 0) * CFrame.new(-b.Position) * m:GetPivot())
		m:PivotTo(m:GetPivot() + V3(0, bottom - v[5] - minmaxY(m), 0))
	end

	-- (사) 비탈에 떠 있던 잔해 + 새 더미 앉히기
	local function seat(m, extra)
		local b = m:FindFirstChild("Base") or m:FindFirstChildWhichIsA("BasePart")
		local c, s = b.Position, b.Size
		local rr = math.min(s.X, s.Z) * 0.45
		local F = field(c.X - 18, c.X + 18, c.Z - 18, c.Z + 18, c.Y - 16, c.Y + 20)
		local hx = (F.h(c.X + rr, c.Z) - F.h(c.X - rr, c.Z)) / (2 * rr)
		local hz = (F.h(c.X, c.Z + rr) - F.h(c.X, c.Z - rr)) / (2 * rr)
		local n = V3(-hx, 1, -hz).Unit
		local up0 = b.CFrame.YVector
		if up0.Y < 0 then up0 = -up0 end
		local ax = up0:Cross(n)
		local R = ax.Magnitude > 1e-4 and CFrame.fromAxisAngle(ax.Unit, math.acos(math.clamp(up0:Dot(n), -1, 1))) or CFrame.new()
		if extra then R = CFrame.fromAxisAngle(n:Cross(V3(0, 0, 1)).Unit, math.rad(extra)) * R end
		m:PivotTo(CFrame.new(c) * R * CFrame.new(-c) * m:GetPivot())
		local gap = -1e9
		for i = -1, 1 do for k = -1, 1 do
			local q = b.CFrame * V3(i * s.X * 0.47, -s.Y / 2, k * s.Z * 0.47)
			gap = math.max(gap, q.Y - F.h(q.X, q.Z))
		end end
		m:PivotTo(m:GetPivot() - V3(0, gap + (extra and -2.2 or 0.7), 0))
	end
	for _, k in { "W", "C", "E" } do
		for _, nm in { "RubbleEdge_", "Rubble_" } do recMove(SOUTH[nm .. k]); seat(SOUTH[nm .. k]) end
		recMove(SOUTH["SlabEdge_" .. k]); seat(SOUTH["SlabEdge_" .. k], 11)
	end
	for _, nm in { "Rubble_B1", "Rubble_B2" } do recMove(ENDS[nm]); seat(ENDS[nm]) end
	for _, m in fHp:GetChildren() do seat(m) end

	root.Parent = WS
	log(string.format("세움: 흙 칸 %d, 늘림 %d, 판 %d, 더미 %d, 새 방호벽 %d", nCell, nExt, #fPl:GetChildren(), #fHp:GetChildren(), #fJb:GetChildren()))
end

local function check()
	local root = assert(WS:FindFirstChild(OUT_NAME), "RB_STAGE 1 먼저")
	local roads = { ROAD, WS.Town2_RoadCorners, root.Median, root.Ext }
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = roads
	local rt = RaycastParams.new(); rt.FilterType = Enum.RaycastFilterType.Include; rt.FilterDescendantsInstances = { T }
	local rc = RaycastParams.new(); rc.FilterType = Enum.RaycastFilterType.Include; rc.FilterDescendantsInstances = { PROPS.CurbDamage8 }
	local function rayY(x, z, y, p) local r = WS:Raycast(V3(x, y, z), V3(0, -60, 0), p); return r and r.Position.Y, r and r.Instance end

	local function reachW(e, w)   -- 지형 칸 4 만큼 옆까지 번짐
		return math.max(reach(e, w - 6), reach(e, w - 3), reach(e, w), reach(e, w + 3), reach(e, w + 6))
	end
	local function nearRock(e, u, w)
		for _, k in e.rock do if (u - k[1]) ^ 2 + (w - k[2]) ^ 2 < (k[3] + 4) ^ 2 then return true end end
	end
	for _, e in E do
		local g, n, hole, odd, ter, peek, broke, ex = e.y, 0, 0, 0, 0, 0, 0, {}
		local front = {}
		for u = -44.27, math.abs(e.ext - e.o) + 1, 1 do
			for w = -e.ww + 0.53, e.ww - 0.5, 1 do
				local x, z = at(e, u, w)
				local ry = rayY(x, z, g + 3, rp)
				local ty = rayY(x, z, g + 40, rt)
				if not ry then ry = rayY(x, z, g + 3, rc); if ry then broke += 1; ry = math.clamp(ry, g + 0.1, g + 0.7) end end   -- 원래 있던 연석 깨짐
				n += 1
				local inExt = u < math.abs(e.ext - e.o) - 0.5
				if not ry then
					if inExt and not (ty and ty > g + 0.3) then hole += 1; if #ex < 5 then table.insert(ex, string.format("구멍 %.0f,%.0f", x, z)) end end
				elseif ry < g + 0.05 or ry > g + 0.95 then
					odd += 1; if #ex < 5 then table.insert(ex, string.format("높이 %.0f,%.0f %.2f", x, z, ry - g)) end
				end
				if ry and ty and ty > ry + 0.02 and u + reachW(e, w) < -5.5 and not nearRock(e, u, w) then
					ter += 1; if #ex < 5 then table.insert(ex, string.format("흙 %.0f,%.0f +%.2f", x, z, ty - ry)) end
				end
				if u > math.abs(e.edge - e.o) and ry and (not ty or ty < ry + 0.3) then peek += 1; if #ex < 5 then table.insert(ex, string.format("드러남 %.0f,%.0f 흙 %.2f 길 %.2f", x, z, ty or -9, ry)) end end
			end
		end
		local lo, hi = 99, -99   -- 흙이 차도를 덮기 시작하는 줄
		for w = -e.ww + 2, e.ww - 2, 2 do
			for u = -20, 12, 0.5 do
				local x, z = at(e, u, w)
				local ry, ty = rayY(x, z, g + 3, rp), rayY(x, z, g + 40, rt)
				if ry and ty and ty > ry then lo = math.min(lo, u); hi = math.max(hi, u); break end
			end
		end
		log(string.format("[%s] %d점 구멍 %d 높이 %d 흙솟음 %d 늘린 끝 드러남 %d (원래 깨진 연석 %d) · 흙 경계 u %.1f..%.1f  %s", e.id, n, hole, odd, ter, peek, broke, lo, hi, table.concat(ex, " / ")))
	end

	-- 뜬 것: 모델 밑 5점 가운데 가장 뜬 값 (Base 또는 전체 밑면)
	local bad = {}
	local function gapOf(m, lim)
		local b = m:FindFirstChild("Base") or m:FindFirstChildWhichIsA("BasePart")
		local worst, best = -1e9, 1e9
		for _, i in { -0.46, 0, 0.46 } do for _, k in { -0.46, 0, 0.46 } do
			local q = b.CFrame * V3(i * b.Size.X, -b.Size.Y / 2, k * b.Size.Z)
			local r = WS:Raycast(V3(q.X, q.Y + 12, q.Z), V3(0, -60, 0), (function()
				local p = RaycastParams.new(); p.FilterType = Enum.RaycastFilterType.Include
				p.FilterDescendantsInstances = { T, ROAD }; return p end)())
			local d = r and q.Y - r.Position.Y or 99
			worst = math.max(worst, d); best = math.min(best, d)
		end end
		if worst > lim or best > 0.15 then table.insert(bad, string.format("%s %.2f..%.2f", m.Name, best, worst)) end
	end
	for _, m in root.Heaps:GetChildren() do gapOf(m, 0.3) end
	for _, k in { "W", "C", "E" } do gapOf(SOUTH["RubbleEdge_" .. k], 0.4); gapOf(SOUTH["Rubble_" .. k], 0.4); gapOf(SOUTH["SlabEdge_" .. k], 3) end
	gapOf(ENDS.Rubble_B1, 0.4); gapOf(ENDS.Rubble_B2, 0.4)
	for _, m in root.Barrier:GetChildren() do gapOf(m, 0.5) end
	for _, e in E do for _, b in e.jb do if b[5] then gapOf(ENDS[b[5]], b[4] ~= 0 and 0.8 or 0.3) end end end
	for _, m in root.Plates:GetChildren() do
		local lo = 1e9
		for _, p in m:GetChildren() do
			local y0 = p.Position.Y + 15
			local hy, ry = rayY(p.Position.X, p.Position.Z, y0, rt) or -99, rayY(p.Position.X, p.Position.Z, y0, rp) or -99
			lo = math.min(lo, (minmaxY(p)) - math.max(hy, ry))
		end
		if lo > 0 then table.insert(bad, m.Name .. string.format(" %.2f", lo)) end
	end
	log("뜬 것 " .. #bad .. " " .. table.concat(bad, ", "))

	-- 겹침: 새로 놓거나 옮긴 것 × 폐차·시설·교각·건물
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include
	local hits = {}
	local pk = PROPS.Wrecks["067_Wreck_Pickup_Crash_Gray"]
	local mv = { pk, PROPS.Wrecks["228_Wreck_Van_Crash_Beige"], PROPS.Wrecks["208_Wreck_Pickup_Rust_Gray"], PROPS.Wrecks["233_Wreck_Sedan_Burnt_V"] }
	for _, f in { root.Plates, root.Heaps, root.Barrier } do for _, m in f:GetChildren() do table.insert(mv, m) end end
	for _, e in E do for _, b in e.jb do if b[5] then table.insert(mv, ENDS[b[5]]) end end end
	for i, m in mv do
		local others = { PROPS.Wrecks, PROPS.StreetFurniture, WS.Town2_Blockout["고가도로"], WS.Town2_RetainingWalls, WS.Town2_Blockout["옹벽절벽"], SOUTH }
		for j, o in mv do if j ~= i then table.insert(others, o) end end
		op.FilterDescendantsInstances = others
		for _, p in (m:GetDescendants()) do
			if p:IsA("BasePart") then
				for _, q in WS:GetPartsInPart(p, op) do
					if not q:IsDescendantOf(m) then hits[m.Name .. " × " .. q.Parent.Name .. "|" .. q.Name] = true end
				end
			end
		end
	end
	local hl = {}; for k in hits do table.insert(hl, k) end; table.sort(hl)
	log("겹침 " .. #hl .. " " .. table.concat(hl, ", ", 1, math.min(#hl, 25)))

	-- 유턴: 차 11.6×27, 뒷바퀴 축 = 원 위 점, 차 가운데 = 축 + 9. 큰길만 (폭 58)
	local pb = Instance.new("Part"); pb.Anchored = true; pb.CanCollide = false; pb.Transparency = 1; pb.Size = V3(11.6, 3, 27); pb.Parent = WS
	local function uturn(e, withW)
		local oc = OverlapParams.new(); oc.FilterType = Enum.RaycastFilterType.Include
		local inc = { root, ENDS, ROAD, WS.Town2_Blockout["고가도로"] }
		if withW then table.insert(inc, PROPS.Wrecks); table.insert(inc, PROPS.StreetFurniture) end
		oc.FilterDescendantsInstances = inc
		local best, bestS, bestI
		for R = 12, 16 do for uc = -50, -18, 2 do for wc = -8, 8, 2 do
			local cnt, over, who = 0, 0, {}
			for i = -4, 20 do   -- 앞뒤 곧은 길 포함
				local a = math.rad(math.clamp(i, 0, 18) * 10)
				local st = i < 0 and i * 5 or (i > 18 and -(i - 18) * 5 or 0)
				if best and cnt * 100 + over >= best then break end
				local ru, rw = uc + R * math.sin(a) + st, wc + R * math.cos(a)
				local tu, tw = math.cos(a), -math.sin(a)
				local cu, cw = ru + 9 * tu, rw + 9 * tw
				local x, z = at(e, cu, cw)
				local x2, z2 = at(e, cu + tu, cw + tw)
				-- 차도 윗면(0.6)+0.65 = 연석(1.2) 위로 앞머리가 나가는 것은 됨, 분리대(1.4)·방호벽은 막힘
				pb.CFrame = CFrame.lookAt(V3(x, e.y + 0.77 + 1.5, z), V3(x2, e.y + 0.77 + 1.5, z2))
				for _, q in WS:GetPartsInPart(pb, oc) do cnt += 1; who[q.Parent.Name .. "|" .. q.Name] = true end
				for _, f in { 0, 17.5 } do for _, sd in { -5, 5 } do   -- 바퀴 4개는 차도 안, 흙 위로 1 넘게 안 올라감
					local wu, ww = ru + f * tu - sd * tw, rw + f * tw + sd * tu
					over += math.max(0, math.abs(ww) - (e.hw - 0.3))
					local tx, tz = at(e, wu, ww)
					local ty = rayY(tx, tz, e.y + 30, rt)
					if ty and ty > e.y + 1 then over += 1 end
				end end
			end
			local score = cnt * 100 + over
			if not best or score < best then best, bestS = score, string.format("반지름 %.1f 가운데 u %.0f w %.0f 막힘 %d 바퀴 벗어남 %.1f", R, uc, wc, cnt, over); bestI = who end
		end end end
		local t = {}; for k in bestI do table.insert(t, k) end
		log(string.format("유턴 [%s] %s: %s %s", e.id, withW and "폐차 포함" or "시설만", bestS, table.concat(t, ", ")))
	end
	for _, e in { E[1], E[3] } do uturn(e, false); uturn(e, true) end
	-- 좁은 길(32)은 세 번에 나눠 돌림: 가로로 선 차(27)가 들어가는 빈 자리
	for _, e in { E[2], E[4], E[5], E[6], E[7] } do
		local oc = OverlapParams.new(); oc.FilterType = Enum.RaycastFilterType.Include
		oc.FilterDescendantsInstances = { root, ENDS, SOUTH, PROPS.Wrecks }
		local ok = {}
		for u = -60, -14, 2 do
			local x, z = at(e, u, 0); local x2, z2 = at(e, u, 1)
			pb.CFrame = CFrame.lookAt(V3(x, e.y + 2.27, z), V3(x2, e.y + 2.27, z2))
			if #WS:GetPartsInPart(pb, oc) == 0 then table.insert(ok, u) end
		end
		log(string.format("가로로 돌릴 자리 [%s] %s", e.id, #ok > 0 and ("u " .. ok[1] .. ".." .. ok[#ok] .. " 중 " .. #ok .. "곳") or "없음 (폐차로 막힌 길)"))
	end
	pb:Destroy()

	-- 길찾기: 양쪽 보도 → 방호벽 앞 가운데, 보도 ↔ 보도
	local ok, tot, fail = 0, 0, {}
	for _, e in E do
		for _, t in { { -55, -(e.hw + 8), -17, 0 }, { -55, e.hw + 8, -17, 4 }, { -24, -(e.hw + 7), -24, e.hw + 7 } } do
			local x1, z1 = at(e, t[1], t[2]); local x2, z2 = at(e, t[3], t[4])
			local path = PFS:CreatePath({ AgentRadius = 2, AgentHeight = 5 })
			tot += 1
			local s = pcall(function() path:ComputeAsync(V3(x1, e.y + 3, z1), V3(x2, e.y + 3, z2)) end)
			if s and path.Status == Enum.PathStatus.Success then ok += 1 else table.insert(fail, e.id .. " " .. t[2] .. " " .. path.Status.Name) end
		end
	end
	log("길찾기 " .. ok .. "/" .. tot .. " " .. table.concat(fail, ", "))
end

if STAGE == 0 then undo()
elseif STAGE == 1 then undo(); build(); game:GetService("ChangeHistoryService"):SetWaypoint("막힌 길 보강")
elseif STAGE == 2 then check() end
return clean(table.concat(OUT, "\n"))
