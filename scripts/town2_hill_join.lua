-- 언덕길 윗끝 ↔ L1 서끝 잇기 (Town2 ⑦-20 ④ A 안, 마을 place 82342558870429, 2026-12-19)
-- 사용자: 언덕길 윗끝이 L1 과 어긋나 보도·잔해에 막혀 "애초에 불가능한 길" → A 안 "이어서 진짜 길로"
--  · 언덕길 남쪽 가장자리 z −1576 (x −490) → L1 남쪽 연석 −1552 (x −423.4): 반지름 52.2 두 호 S자 (C1 (−490,−1523.8) 안쪽 / C2 (−423.4,−1604.2) 바깥쪽)
--  · L1 서쪽 면 x −485 (버스 차고지 바깥 계단 기둥 x −487..−486 을 보도에 남기려고 −490 이 아니라 −485)
--    안쪽 모서리 (−485,−1556) R 16 (가운데 −501,−1540), 북서 바깥 모서리 (−485,−1520) R 12 (가운데 −473,−1532, 차도 안쪽)
--  · 보도: 북쪽 보도 x −493 까지, 서쪽 보도 x −493..−486, 차고지 사무실 남쪽 문(x −519..−513) 앞 마당 x −532.6..−493 z −1555..−1540,
--    남쪽 보도는 S자 연석 뒤 ~ z −1568 (x −464.5 부터 뾰족하게 시작)
--  · 연석 높이·색은 언덕길(25.3, 128,126,122) → L1(25.2, 190,188,180) 로 호를 따라 서서히
--  · C 흙더미(지형) 걷어 냄 (x −508..−428, z −1580..−1500, y 24 위 + 밑 칸 0.62) — 원본 TerrainRegion 보관
--  · 남쪽 차로를 막던 RoadEnds 잔해 Slab_C1·Rubble_C1·Slab_C2·Column_C 와 고가 잔해 조각 → 북쪽 차로(막힌 쪽) 더미로 (z −1532 북쪽)
--  · 길 파트는 속성 HJ_OrigCF/HJ_OrigSize (RC_·RE_ 와 따로), 새 조각은 전부 Workspace.Town2_HillJoin
-- _G.HJ_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사
-- 되돌리기 순서: HJ 0 → (필요하면) RC 0 → RE … (HJ 가 RC/RE 가 바꾼 파트 위에 올라가 있음)
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.HJ_STAGE or 1
local SS = game:GetService("ServerStorage")
local PFS = game:GetService("PathfindingService")
local WS = workspace
local T = WS.Terrain
local ROAD = WS.Town2_Blockout["길"]
local HILL = WS.Town2_HillRoad
local PROPS = WS.Town2_Props
local ENDS = WS.Town2_RoadEnds
local OUT_NAME, STASH_NAME = "Town2_HillJoin", "Town2_HillJoinStash"
local V2, V3 = Vector2.new, Vector3.new
local OUT = {}
local function log(s) table.insert(OUT, s) end

-- ── 수치 ─────────────────────────────────────────────
local YB = 23.9                       -- 새 조각 밑면 (지형 24 보다 아래)
local Y_ROAD, Y_WALK = 24.6, 25.1
local Y_CURB_L1, Y_CURB_HILL = 25.2, 25.3
local COL_L1, COL_HILL = Color3.fromRGB(190, 188, 180), Color3.fromRGB(128, 126, 122)
local XW = -485                       -- L1 서쪽 면
local RS = ((66.6 / 2) ^ 2 + 144) / 24   -- 52.2: S자 끝 XE = −423.4 (원래 남쪽 연석 깨진 틈 x −423.4..−419.9 의 서쪽 끝) → 분리대 끝(x −446) 앞 차로가 넓어짐
local TH = math.acos(1 - 12 / RS)     -- S자 한 호 각 (라디안)
local XE = -490 + 2 * RS * math.sin(TH)   -- −432.857
local C1, C2 = V2(-490, -1576 + RS), V2(XE, -1552 - RS)
local A1s, A1e = -90, -90 + math.deg(TH)              -- C1 호 (도)
local A2s, A2e = 90 + math.deg(TH), 90                -- C2 호 (C1→접점 방향의 반대)
local ICC, NWC = V2(-501, -1540), V2(-473, -1532)     -- 안쪽(R 16)·북서(R 12) 모서리 가운데
local RI = 16   -- 안쪽 모서리: 차가 S자를 돌 자리 (계단 기둥 −486.5,−1540.5 은 보도 쪽 r 14.5)
local R = 12

local function S(x)   -- 차도 남쪽 끝 (연석 앞면) z
	if x <= -490 then return -1576 end
	if x <= C1.X + RS * math.sin(TH) then return C1.Y - math.sqrt(math.max(0, RS * RS - (x - C1.X) ^ 2)) end
	if x <= XE then return C2.Y + math.sqrt(math.max(0, RS * RS - (x - XE) ^ 2)) end
	return -1552
end
local function dS(x)  -- 기울기
	local h = 0.05
	return (S(x + h) - S(x - h)) / (2 * h)
end

-- ── 보관 ─────────────────────────────────────────────
local function stash()
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then s = Instance.new("Folder"); s.Name = STASH_NAME; s.Parent = SS end
	return s
end
local function sub(name)
	local s = stash()
	local f = s:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = s end
	return f
end
local function stashObj(o)
	if not o or o:IsDescendantOf(SS) then return end
	local v = Instance.new("ObjectValue")
	v.Name = "obj"; v.Value = o
	v:SetAttribute("OrigParentPath", o.Parent:GetFullName())
	v.Parent = sub("Objects")
	o.Parent = v
end
local function findPath(path)
	local par = game
	for seg in string.gmatch(path, "[^%.]+") do
		if par == game and seg == "Workspace" then par = WS else par = par and par:FindFirstChild(seg) end
	end
	return par
end
local function keepOrig(p)
	if p:GetAttribute("HJ_OrigCF") == nil then
		p:SetAttribute("HJ_OrigCF", p.CFrame)
		p:SetAttribute("HJ_OrigSize", p.Size)
	end
end
local function moveRec(u)
	local m = Instance.new("ObjectValue"); m.Name = string.format("m%03d", #sub("Moved"):GetChildren()); m.Value = u
	m:SetAttribute("OrigPivot", u:GetPivot())
	if u:IsA("Model") then m:SetAttribute("OrigScale", u:GetScale()) end
	m.Parent = sub("Moved")
end

local function undo()
	local f = WS:FindFirstChild(OUT_NAME)
	if f then f:Destroy() end
	local n = 0
	for _, p in ROAD:GetChildren() do
		if p:GetAttribute("HJ_OrigCF") ~= nil then
			p.Size = p:GetAttribute("HJ_OrigSize"); p.CFrame = p:GetAttribute("HJ_OrigCF")
			p:SetAttribute("HJ_OrigCF", nil); p:SetAttribute("HJ_OrigSize", nil); n += 1
		end
	end
	local s = SS:FindFirstChild(STASH_NAME)
	local k, q, tr = 0, 0, 0
	if s then
		local mv = s:FindFirstChild("Moved")
		if mv then
			local l = mv:GetChildren()
			for i = #l, 1, -1 do
				local v = l[i]
				if v.Value then
					if v:GetAttribute("OrigScale") then v.Value:ScaleTo(v:GetAttribute("OrigScale")) end
					v.Value:PivotTo(v:GetAttribute("OrigPivot")); q += 1
				end
			end
		end
		local ob = s:FindFirstChild("Objects")
		if ob then
			for _, v in ob:GetChildren() do
				local o, par = v.Value, findPath(v:GetAttribute("OrigParentPath"))
				if o and par then o.Parent = par; k += 1 end
			end
		end
		local tb = s:FindFirstChild("TB")
		if tb then local c = tb:GetAttribute("Corner"); T:PasteRegion(tb, Vector3int16.new(c.X, c.Y, c.Z), true); tr = 1 end
		s:Destroy()
	end
	log(string.format("되돌림: 길 파트 원래대로 %d, 보관에서 꺼냄 %d, 제자리 %d, 지형 %d", n, k, q, tr))
end

-- ── 도형 도우미 (town2_road_corners.lua 와 같음) ─────────────
local function aabb(p)
	local cf, s = p.CFrame, p.Size / 2
	local ex = V3(
		math.abs(cf.XVector.X) * s.X + math.abs(cf.YVector.X) * s.Y + math.abs(cf.ZVector.X) * s.Z,
		math.abs(cf.XVector.Y) * s.X + math.abs(cf.YVector.Y) * s.Y + math.abs(cf.ZVector.Y) * s.Z,
		math.abs(cf.XVector.Z) * s.X + math.abs(cf.YVector.Z) * s.Y + math.abs(cf.ZVector.Z) * s.Z)
	return cf.Position - ex, cf.Position + ex
end
local function copyLook(dst, tmpl)
	dst.Anchored = true
	dst.Material = tmpl.Material
	dst.MaterialVariant = tmpl.MaterialVariant
	dst.Color = tmpl.Color
	dst.Reflectance = tmpl.Reflectance
	dst.CanCollide = tmpl.CanCollide
	dst.CastShadow = tmpl.CastShadow
	dst.TopSurface = Enum.SurfaceType.Smooth; dst.BottomSurface = Enum.SurfaceType.Smooth
end
local function box(tmpl, name, x0, x1, y0, y1, z0, z1, parent)
	if x1 - x0 < 0.01 or z1 - z0 < 0.01 then return end
	local p = Instance.new("Part")
	copyLook(p, tmpl)
	p.Name = name
	p.Size = V3(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Parent = parent
	return p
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
	for _, e in {{l1, (a + b) / 2, right, back}, {l2, (a + c) / 2, -right, -back}} do
		if e[1] > 0.01 and h > 0.01 then
			local w = Instance.new("WedgePart")
			copyLook(w, tmpl)
			w.Name = name
			w.Size = V3(th, h, e[1])
			w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4])
			w.Parent = parent
		end
	end
end
local function arcPts(c, r, a0, a1, n)
	local t = {}
	for i = 0, n do
		local a = math.rad(a0 + (a1 - a0) * i / n)
		table.insert(t, V2(c.X + r * math.cos(a), c.Y + r * math.sin(a)))
	end
	return t
end
local function fan(tmpl, name, apex, pts, y0, y1, parent)
	for i = 1, #pts - 1 do tri(tmpl, name, apex, pts[i], pts[i + 1], y0, y1, parent) end
end
-- 호 연석: 조각마다 윗면 높이·색을 A→B 로
local function ring(tmpl, name, c, rIn, rOut, a0, a1, n, y0, topA, topB, colA, colB, parent)
	local d = math.rad((a1 - a0) / n)
	for i = 0, n - 1 do
		local t = (i + 0.5) / n
		local top = topA + (topB - topA) * t
		local m = math.rad(a0) + d * (i + 0.5)
		local rm = (rIn + rOut) / 2
		local p = Instance.new("Part")
		copyLook(p, tmpl)
		p.Name = name
		p.Color = colA:Lerp(colB, t)
		p.Size = V3(rOut - rIn, top - y0, 2 * rOut * math.sin(math.abs(d) / 2) + 0.04)
		p.CFrame = CFrame.new(c.X + rm * math.cos(m), (y0 + top) / 2, c.Y + rm * math.sin(m)) * CFrame.Angles(0, math.atan2(-math.sin(m), math.cos(m)), 0)
		p.Parent = parent
	end
end
-- 띠: 아래 곡선 점들(z 작은 쪽)과 위쪽 직선 zTop 사이 (곡선이 오르면 rect+tri, 내리면 반대)
local function stripUp(tmpl, name, pts, zTop, y0, y1, parent)
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local hi = math.max(a.Y, b.Y)
		box(tmpl, name, math.min(a.X, b.X), math.max(a.X, b.X), y0, y1, hi, zTop, parent)
		if math.abs(a.Y - b.Y) > 0.005 then
			local lowX = a.Y < b.Y and a.X or b.X
			tri(tmpl, name, a, b, V2(lowX, hi), y0, y1, parent)
		end
	end
end
-- 띠: 위 곡선 점들(z 큰 쪽)과 아래 직선 zBot 사이
local function stripDown(tmpl, name, pts, zBot, y0, y1, parent)
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local lo = math.min(a.Y, b.Y)
		box(tmpl, name, math.min(a.X, b.X), math.max(a.X, b.X), y0, y1, zBot, lo, parent)
		if math.abs(a.Y - b.Y) > 0.005 then
			local hiX = a.Y > b.Y and a.X or b.X
			tri(tmpl, name, a, b, V2(hiX, lo), y0, y1, parent)
		end
	end
end

local function surf(x, z, inc, top)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = inc
	local r = WS:Raycast(V3(x, (top or 30) + 0, z), V3(0, -12, 0), rp)
	return r and r.Position.Y, r and r.Instance
end

-- 길 파트 찾기 (aabb 로)
local function findRoad(namePat, x0, z0, z1)
	for _, p in ROAD:GetChildren() do
		if p:IsA("BasePart") and p.Name:find(namePat) then
			local a, b = aabb(p)
			if math.abs(a.X - x0) < 0.2 and math.abs(a.Z - z0) < 0.2 and math.abs(b.Z - z1) < 0.2 and a.Y > 23 and a.Y < 26 then return p end
		end
	end
end
local function setX0(p, x0)   -- 서쪽 끝만 옮김
	keepOrig(p)
	local a, b = aabb(p)
	p.Size = V3(b.X - x0, p.Size.Y, p.Size.Z)
	p.CFrame = CFrame.new((x0 + b.X) / 2, p.Position.Y, p.Position.Z)
end

-- 꾸밈 모음 (Town2_Props 폴더 단위)
local ZONE = {-540, -418, -1582, -1500}
local function units()
	local t = {}
	local function add(u, folder)
		if u:IsA("Folder") then for _, v in u:GetChildren() do add(v, folder) end
		elseif u:IsA("Model") or u:IsA("BasePart") then table.insert(t, {u, folder}) end
	end
	for _, f in PROPS:GetChildren() do
		if f:IsA("Folder") then for _, u in f:GetChildren() do add(u, f.Name) end else add(f, "") end
	end
	return t
end
local function unitInfo(u)
	if u:IsA("Model") then
		local cf, s = u:GetBoundingBox()
		return cf.X, cf.Z, cf.Y - s.Y / 2
	end
	local a = aabb(u)
	return u.Position.X, u.Position.Z, a.Y
end
local function zoneUnits()
	local t = {}
	for _, e in units() do
		local pv = e[1]:GetPivot().Position
		if pv.X > ZONE[1] and pv.X < ZONE[2] and pv.Z > ZONE[3] and pv.Z < ZONE[4] and pv.Y > 20 and pv.Y < 45 then
			local x, z, bot = unitInfo(e[1])
			table.insert(t, {u = e[1], folder = e[2], x = x, z = z, bot = bot})
		end
	end
	return t
end

-- 모델 옮기기: 바운딩 가운데를 (x,z), 밑면을 y − sink 로, 돌림은 그대로 (+ 추가 yaw)
local function placeModel(m, x, z, y, sink, yaw)
	moveRec(m)
	if yaw then m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw), 0) * (m:GetPivot() - m:GetPivot().Position)) end
	local cf, s
	if m:IsA("Model") then cf, s = m:GetBoundingBox() else local a, b = aabb(m); cf, s = CFrame.new((a + b) / 2), b - a end
	m:PivotTo(m:GetPivot() + V3(x - cf.X, (y - sink) - (cf.Y - s.Y / 2), z - cf.Z))
end

-- ── 세우기 ─────────────────────────────────────────────
local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local fR = Instance.new("Folder"); fR.Name = "Road"; fR.Parent = root
	local fC = Instance.new("Folder"); fC.Name = "Curb"; fC.Parent = root
	local fW = Instance.new("Folder"); fW.Name = "Walk"; fW.Parent = root

	-- 본보기 (L1 서쪽 파트)
	local road0 = findRoad("L1 앞길 차도", -482, -1552, -1520)
	local walkS = findRoad("L1 앞길 보도", -482, -1568, -1553)
	local walkN = findRoad("L1 앞길 보도", -482, -1519, -1504)
	local curbS1 = findRoad("L1 앞길 연석", -482, -1553, -1552)
	local curbS2 = findRoad("L1 앞길 연석", -454.1, -1553, -1552)
	local curbN = findRoad("L1 앞길 연석", -482, -1520, -1519)
	assert(road0 and walkS and walkN and curbS1 and curbS2 and curbN, "L1 서쪽 파트를 못 찾음 (이미 바뀌었나?)")
	local hillRoad = HILL["차도"]["차도_1"]
	log(string.format("본보기 차도 색 L1 %s / 언덕 %s", tostring(road0.Color), tostring(hillRoad.Color)))

	-- 꾸밈: 바꾸기 전 바닥
	local zu = zoneUnits()
	local incPre = {ROAD, HILL, T}
	for _, e in zu do e.pre, e.preInst = surf(e.x, e.z, incPre) end

	-- (가) 지형: C 흙더미 걷기 (원본 보관)
	do
		local a, b = Vector3int16.new(-127, 5, -395), Vector3int16.new(-108, 9, -376)   -- y 20..40 (밑 칸 낮춤까지 되돌림)
		local tb = T:CopyRegion(Region3int16.new(a, b))
		tb.Name = "TB"; tb:SetAttribute("Corner", Vector3.new(a.X, a.Y, a.Z)); tb.Parent = stash()
		T:FillBlock(CFrame.new(-468, 32, -1540), V3(80, 16, 80), Enum.Material.Air)
		-- 밑 칸(y 20..24)도 흙더미 때문에 차 있음 → 주변 평지 값 0.62 (윗면 24.5) 로
		local reg = Region3.new(V3(-508, 20, -1580), V3(-428, 24, -1500))
		local mat, occ = T:ReadVoxels(reg, 4)
		local nc = 0
		for i = 1, occ.Size.X do for k = 1, occ.Size.Z do
			if occ[i][1][k] > 0.62 then occ[i][1][k] = 0.62; nc += 1 end
		end end
		T:WriteVoxels(reg, 4, mat, occ)
		log("지형: x −508..−428 · z −1580..−1500 · y 24 위 걷음, 밑 칸 낮춤 " .. nc)
	end

	-- (나) L1 파트 자르기
	setX0(road0, -473)
	setX0(curbN, -473)
	local _, cb2 = aabb(curbS2)
	if XE >= cb2.X - 0.05 then stashObj(curbS2) else setX0(curbS2, XE) end   -- S자가 이 연석 끝(깨진 틈)까지 옴
	setX0(walkS, XE)
	stashObj(curbS1)
	log(string.format("L1: 차도·북쪽 연석 서끝 −482→−473, 남쪽 보도 서끝 → %.2f, 남쪽 연석 x −482..−423.4 보관", XE))

	-- (다) 차도
	local rT = road0
	-- S자 띠 (x −490..XE): 차도 남쪽 끝 곡선 ~ 위쪽 (x<−485 는 −1556, 그 뒤는 −1552)
	local xs = {}
	for x = -490, XE - 0.001, 2.5 do table.insert(xs, x) end
	table.insert(xs, XE)
	local has485 = false
	for _, x in xs do if math.abs(x - XW) < 0.01 then has485 = true end end
	if not has485 then table.insert(xs, XW); table.sort(xs) end
	local ptsW, ptsE = {}, {}
	for _, x in xs do
		local z = S(x) - (x > -489.99 and 0.1 or 0)   -- 연석 밑으로 0.1 (실틈 없게)
		if x <= XW + 0.001 then table.insert(ptsW, V2(x, z)) end
		if x >= XW - 0.001 then table.insert(ptsE, V2(x, z)) end
	end
	stripUp(rT, "S자 차도", ptsW, -1556, YB, Y_ROAD, fR)
	stripUp(rT, "S자 차도", ptsE, -1552, YB, Y_ROAD, fR)
	box(rT, "L1 서끝 차도", XW - 0.1, -473, YB, Y_ROAD, -1552, -1532, fR)
	fan(rT, "L1 북서 모서리 차도", NWC, arcPts(NWC, R + 0.1, 90, 180, 10), YB, Y_ROAD, fR)
	fan(rT, "안쪽 모서리 차도", V2(XW, -1556), arcPts(ICC, RI - 0.1, -90, 0, 12), YB, Y_ROAD, fR)

	-- (라) 연석
	local cT = curbN
	box(cT, "언덕길 북쪽 연석 (이음)", -506, ICC.X, YB, Y_CURB_HILL, -1556, -1555, fC).Color = COL_HILL
	ring(cT, "안쪽 모서리 연석", ICC, RI - 0.85, RI, -90, 0, 12,   -- 0.85 폭: 계단 기둥 Post_330 (r 15.03) 과 안 닿게
		 YB, Y_CURB_HILL, Y_CURB_L1, COL_HILL, COL_L1, fC)
	box(cT, "L1 서쪽 연석", XW - 1, XW, YB, Y_CURB_L1, ICC.Y, -1532, fC)
	ring(cT, "L1 북서 모서리 연석", NWC, R, R + 1, 180, 90, 10, YB, Y_CURB_L1, Y_CURB_L1, COL_L1, COL_L1, fC)
	box(cT, "언덕길 남쪽 연석 (이음)", -506, -490, YB, Y_CURB_HILL, -1577, -1576, fC).Color = COL_HILL
	local ymid = (Y_CURB_HILL + Y_CURB_L1) / 2
	local cmid = COL_HILL:Lerp(COL_L1, 0.5)
	ring(cT, "S자 연석", C1, RS, RS + 1, A1s, A1e, 18, YB, Y_CURB_HILL, ymid, COL_HILL, cmid, fC)
	ring(cT, "S자 연석", C2, RS - 1, RS, A2s, A2e + math.deg(0.03 / RS), 18,   -- 끝 조각이 연석 깨진 틈(장식)으로 안 삐져나오게
		 YB, ymid, Y_CURB_L1, cmid, COL_L1, fC)

	-- (마) 보도
	local wT = walkN
	box(wT, "L1 북쪽 보도 (서쪽으로)", -493, -482, YB, Y_WALK, -1519, -1504, fW)
	fan(wT, "L1 북서 모서리 보도", V2(XW - 1, -1519), arcPts(NWC, R + 0.9, 90, 180, 10), YB, Y_WALK, fW)
	box(wT, "L1 서쪽 보도", -493, XW - 1, YB, Y_WALK, ICC.Y, -1519, fW)
	fan(wT, "안쪽 모서리 보도", ICC, arcPts(ICC, RI - 0.75, -90, 0, 12), YB, Y_WALK, fW)
	box(wT, "차고지 앞 보도", -532.6, ICC.X, YB, Y_WALK, -1555, -1540, fW)
	-- 남쪽: 연석 뒤 곡선 ~ z −1568
	local back = {}
	local aS = math.deg(math.asin((-1568 - C1.Y) / (RS + 0.9)))   -- C1 뒤 곡선이 −1568 과 만나는 각
	for i = 0, 3 do local a = math.rad(aS + (A1e - aS) * i / 3); table.insert(back, V2(C1.X + (RS + 0.9) * math.cos(a), C1.Y + (RS + 0.9) * math.sin(a))) end
	for i = 1, 20 do local a = math.rad(A2s + (A2e - A2s) * i / 20); table.insert(back, V2(C2.X + (RS - 0.9) * math.cos(a), C2.Y + (RS - 0.9) * math.sin(a))) end
	back[1] = V2(back[1].X, -1568)
	back[#back] = V2(XE, back[#back].Y)
	stripDown(wT, "S자 남쪽 보도", back, -1568, YB, Y_WALK, fW)
	root.Parent = WS
	local nP = 0
	for _, d in root:GetDescendants() do if d:IsA("BasePart") then nP += 1 end end
	log(string.format("새 조각 %d (차도 %d · 연석 %d · 보도 %d), XE %.3f", nP, #fR:GetChildren(), #fC:GetChildren(), #fW:GetChildren(), XE))

	-- (바) 잔해: 남쪽 차로 → 북쪽 차로 더미 (z ≥ −1537)
	local g = Y_ROAD
	local moved = {}
	local function mv(name, x, z, sink, yaw)
		local m = ENDS:FindFirstChild(name)
		if m then placeModel(m, x, z, g, sink, yaw); table.insert(moved, name) end
	end
	local rc1 = ENDS:FindFirstChild("Rubble_C1")
	if rc1 and rc1:GetScale() > 0.75 then moveRec(rc1); rc1:ScaleTo(rc1:GetScale() * 0.72) end
	mv("Rubble_C1", -458, -1524, 0.8)
	local rc2 = ENDS:FindFirstChild("Rubble_C2")   -- 밑판 윗면이 보도 윗면과 같은 높이(25.1)라 깜빡임 → 0.05 올림
	if rc2 then moveRec(rc2); rc2:PivotTo(rc2:GetPivot() + V3(0, 0.05, 0)) end
	mv("Column_C", -471, -1521, 0.6)
	mv("Slab_C2", -464, -1524, 0.6)
	mv("Slab_C1", -450, -1524.5, 0.6, 180)
	-- 고가 잔해 조각: 남쪽 차로 한가운데 것은 더미 쪽으로, 분리대 끝 서쪽(x −472..−444)에서 z −1533 남쪽으로 삐져나온 것은 북쪽으로 밀기
	local GA = WS.Town2_Blockout["고가도로"]:FindFirstChild("L1 고가 잔해")
	if GA then
		local nk = 0
		for _, p in GA:GetChildren() do
			if p:IsA("BasePart") then
				local a, b = aabb(p)
				if b.Z < -1540 and a.Z > -1550 and a.X > -465 and b.X < -456 then
					moveRec(p)
					p.CFrame = p.CFrame + V3(-2, 0, 15)
					table.insert(moved, "고가 잔해 조각(가운데)")
				elseif b.X > -472 and a.X < -444 and a.Z < -1531 and b.Z > -1545 then
					moveRec(p)
					p.CFrame = p.CFrame + V3(0, 0, -1531 - a.Z)
					nk += 1
				end
			end
		end
		table.insert(moved, "고가 잔해 조각 북쪽으로 " .. nk)
	end
	log("옮긴 잔해: " .. table.concat(moved, ", "))

	-- (사) 꾸밈 다시 놓기 — 장식은 한 벌(이름에서 _Break·_Dirt 뗀 것)로 판단: 한 조각이라도 바닥이 바뀌면 벌 전체 보관
	local incPost = {ROAD, HILL, root, T}
	local st, mvd = 0, 0
	local pr = sub("Props")
	local function kind(i) return i and (i:IsA("Terrain") and "땅" or i.Name:find("보도") and "보도" or i.Name:find("연석") and "연석" or "차도") end
	local function isDeco(f) return f:find("^Sidewalk") or f:find("^Curb") or f:find("^Road") or f:find("Puddles") or f:find("Nature") end
	local function setKey(e) local n = e.u.Name:gsub("_Break$", ""):gsub("_Dirt$", ""); return e.folder .. "|" .. n end
	local gone = {}
	for _, e in zu do
		e.post, e.postInst = surf(e.x, e.z, incPost)
		e.changed = kind(e.preInst) ~= kind(e.postInst) or (e.post and e.pre and math.abs(e.post - e.pre) > 0.02)
		if e.changed and isDeco(e.folder) then gone[setKey(e)] = true end
	end
	for _, e in zu do
		local u = e.u
		if isDeco(e.folder) then
			if gone[setKey(e)] then stashObj(u); st += 1 end
		elseif e.changed then
			local rec = Instance.new("ObjectValue"); rec.Name = "p"; rec.Value = u
			rec:SetAttribute("PreGap", e.pre and (e.bot - e.pre) or 99)
			rec:SetAttribute("X", e.x); rec:SetAttribute("Z", e.z)
			rec.Parent = pr
			if e.post and e.pre then moveRec(u); u:PivotTo(u:GetPivot() + V3(0, e.post - e.pre, 0)); mvd += 1 end
		end
	end
	log(string.format("꾸밈 %d 곳 중 바닥 바뀐 장식 보관 %d (벌 단위), 높이 맞춤 %d", #zu, st, mvd))

	-- (아) 노란 가운데 점선: 언덕길 점선(10 간격, 0.5×0.05×3.6)을 S자 따라 분리대 끝 (−446,−1536) 까지
	local fP = Instance.new("Folder"); fP.Name = "Paint"; fP.Parent = root
	local dashes, tmplDash = {}, nil
	for _, d in HILL["차선"]:GetChildren() do
		if d:IsA("BasePart") and d.Name == "점선" and math.abs(d.Position.Z - -1566) < 0.2 and d.Position.X > -508 and d.Position.X < -490 then table.insert(dashes, d) end
		if d:IsA("BasePart") and d.Name == "점선" then tmplDash = tmplDash or d end
	end
	table.sort(dashes, function(a, b) return a.Position.X < b.Position.X end)
	local s0 = -523.8   -- 이 점선(그대로)부터 길이를 잼
	local P0, P1 = V2(-516, -1566), V2(-446, -1536)
	local half, dz = (P1.X - P0.X) / 2, (P1.Y - P0.Y) / 2
	local th = 2 * math.atan2(dz, half)
	local rr = half / math.sin(th)
	local K1, K2 = V2(P0.X, P0.Y + rr), V2(P1.X, P1.Y - rr)
	local function cz(x)
		if x <= P0.X then return P0.Y end
		if x <= P0.X + half then return K1.Y - math.sqrt(rr * rr - (x - K1.X) ^ 2) end
		return K2.Y + math.sqrt(rr * rr - (x - K2.X) ^ 2)
	end
	local want, idx, acc, px, pz, nD = 20, 1, 0, s0, cz(s0), 0
	for x = s0 + 0.05, -447.8, 0.05 do
		local z = cz(x)
		acc += math.sqrt((x - px) ^ 2 + (z - pz) ^ 2)
		if acc >= want then
			local tg = V2(x - px, z - pz).Unit
			local pos = V3(x, Y_ROAD + 0.05, z)
			local cf = CFrame.lookAt(pos, pos + V3(tg.X, 0, tg.Y))
			local d = dashes[idx]
			if d then moveRec(d); d.CFrame = cf; idx += 1
			else
				d = tmplDash:Clone(); d.CFrame = cf; d.Parent = fP
			end
			nD += 1
			want += 10
		end
		px, pz = x, z
	end
	log(string.format("가운데 점선 %d (언덕길 것 %d 옮김, 반지름 %.1f)", nD, idx - 1, rr))

	-- (자) L1 입구를 막던 것 치우기 (원래 자리는 Moved 에)
	local W = PROPS:FindFirstChild("Wrecks")
	local van = W and W:FindFirstChild("192_Wreck_Van_Burnt_V")
	local rpG = RaycastParams.new(); rpG.FilterType = Enum.RaycastFilterType.Include
	rpG.FilterDescendantsInstances = {T, WS.Town2_Blockout:FindFirstChild("잔해띠")}
	if van then
		local g2 = WS:Raycast(V3(-455, 40, -1581), V3(0, -30, 0), rpG)
		placeModel(van, -455, -1581, g2 and g2.Position.Y or 24.8, 0.05)
		log("불탄 승합 192: L1 남쪽 차로 (x −449..−421) → 길 밖 병원 앞 흙바닥 (−455,−1581)")
	end
	local jb
	for _, c in PROPS.StreetFurniture:GetChildren() do
		if c.Name == "JerseyBarrier" then local q = c:GetPivot().Position; if math.abs(q.X + 410) < 3 and math.abs(q.Z + 1545) < 3 then jb = c end end
	end
	if jb then
		placeModel(jb, -437, -1523, Y_ROAD, 0, nil)
		log("방호벽 (−410,−1545 남쪽 차로 한가운데) → 막힌 북쪽 차로 (−437,−1523)")
	end
	local pk = W and W:FindFirstChild("133_Wreck_Pickup_Crash_Gray")
	if pk then
		local zmin = 1e9   -- 월드 축 범위 (GetBoundingBox 는 돌아간 상자라 안 씀)
		for _, q in pk:GetDescendants() do if q:IsA("BasePart") then local a = aabb(q); zmin = math.min(zmin, a.Z) end end
		if zmin < -1539.9 then moveRec(pk); pk:PivotTo(pk:GetPivot() + V3(0, 0, -1539.9 - zmin)); log(string.format("픽업 133 북쪽으로 %.2f (분리대 위로)", -1539.9 - zmin)) end
	end
end

-- ── 검사 ─────────────────────────────────────────────
local function backZ(x)   -- 연석 뒤 (남쪽 보도 시작) z
	if x <= -490 then return -1577 end
	if x <= C1.X + (RS + 1) * math.sin(TH) then return C1.Y - math.sqrt(math.max(0, (RS + 1) ^ 2 - (x - C1.X) ^ 2)) end
	if x <= XE then return C2.Y + math.sqrt(math.max(0, (RS - 1) ^ 2 - (x - XE) ^ 2)) end
	return -1553
end
local function expected(x, z)
	if x < -532.3 then return false end
	if x < -493 then return z > -1576.7 and z < -1540.3 end
	if x < -490 then return z > -1576.7 and z < -1504.3 end
	return z > math.min(backZ(x), -1568) + 0.3 and z < -1504.3
end

local function check()
	local root = WS:FindFirstChild(OUT_NAME)
	assert(root, "없음 — HJ_STAGE 1 먼저")
	local mine = {}
	for _, p in root:GetDescendants() do if p:IsA("BasePart") then table.insert(mine, p) end end
	-- (가) 겹침
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {root, ROAD, HILL, T}
	local hits = {}
	local function top(q)
		local t = q
		while t.Parent and t.Parent ~= WS and t.Parent.Parent ~= WS and t.Parent.Parent.Parent ~= WS do t = t.Parent end
		return (t:GetFullName():gsub("^Workspace%.", ""))
	end
	for _, p in mine do
		for _, q in WS:GetPartsInPart(p, op) do
			local k = top(q)
			if q.Name:find("^Post_") and p.Name:find("보도") then k = "(일부러) 보도에 선 차고지 바깥 계단 기둥" end
			if q:IsDescendantOf(ENDS) then k = "(일부러) 잔해 밑면이 보도·차도에 묻힘: " .. k end
			hits[k] = (hits[k] or 0) + 1
		end
	end
	local hl = {}
	for k, v in hits do table.insert(hl, k .. " ×" .. v) end
	table.sort(hl)
	log("겹침(새 조각) " .. #hl .. (#hl > 0 and ("\n  " .. table.concat(hl, "\n  ")) or ""))
	-- 옮긴 잔해 × 건물·시설·폐차
	local opD = OverlapParams.new()
	opD.FilterType = Enum.RaycastFilterType.Include
	opD.FilterDescendantsInstances = {WS.Town2_Buildings, PROPS:FindFirstChild("StreetFurniture"), PROPS:FindFirstChild("Wrecks")}
	local dh = {}
	for _, n in {"Rubble_C1", "Column_C", "Slab_C2", "Slab_C1"} do
		local m = ENDS:FindFirstChild(n)
		if m then for _, p in m:GetDescendants() do if p:IsA("BasePart") then for _, q in WS:GetPartsInPart(p, opD) do dh[n .. "→" .. top(q)] = true end end end end
	end
	local dl = {} for k in dh do table.insert(dl, k) end
	log("옮긴 잔해 × 건물·시설·폐차 " .. #dl .. (#dl > 0 and (": " .. table.concat(dl, ", ")) or ""))

	-- (나) 구멍·높이·지형
	local inc = {ROAD, HILL["차도"], HILL["가장자리"], root.Road, root.Curb, root.Walk}   -- 점선(24.675) 은 뺌
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = {T}
	local npt, holes, odd, terr = 0, {}, 0, 0
	for x = -532.237, -430, 0.5 do          -- 조각 모서리 선 위에 정확히 떨어지지 않게 0.013 비킴
		for z = -1579.737, -1504, 0.5 do
			if expected(x, z) then
				npt += 1
				local y, yi = surf(x, z, inc)
				local gap = x > -454.9 and x < -452.4 and z > -1520 and z < -1519   -- 원래 있던 연석 깨진 틈 (CurbCut)
				if not y and gap then
				elseif not y then if #holes < 12 then table.insert(holes, string.format("(%.2f,%.2f)", x, z)) end; holes.n = (holes.n or 0) + 1
				else
					if (y < Y_ROAD - 0.06 or y > Y_CURB_HILL + 0.06) and yi.Name ~= "분리대" then odd += 1 end
					local tr = WS:Raycast(V3(x, 40, z), V3(0, -20, 0), rpT)
					if tr and tr.Position.Y > y + 0.02 then terr += 1; if terr <= 6 then table.insert(holes, string.format("[지형 %.1f,%.1f +%.2f]", x, z, tr.Position.Y - y)) end end
				end
			end
		end
		if x % 20 < 0.5 then task.wait() end
	end
	log(string.format("바닥 %d 점: 구멍 %d %s / 높이 벗어남 %d / 지형 솟음 %d", npt, holes.n or 0, table.concat(holes, " "), odd, terr))

	-- (다) 높이 이음 (같은 종류끼리 0.15 넘는 턱): 차도 위 0.5 간격 이웃 비교
	local step = 0
	for x = -489.75, -431, 0.5 do
		local y0
		for z = S(x) + 0.3, -1553, 0.5 do
			local y = surf(x, z, inc)
			if y and y0 and math.abs(y - y0) > 0.02 and y < 24.8 and y0 < 24.8 then step += 1 end
			y0 = y
		end
	end
	log("차도 안 높이 어긋남 " .. step)

	-- (라) 꾸밈: 옮긴 것 높이 + 구역 안 장식이 제 바닥 위에 있는지 (연석 장식은 1.5 안에 연석, 보도 장식은 보도 위, 길 장식은 차도 위)
	local pr = SS:FindFirstChild(STASH_NAME) and SS[STASH_NAME]:FindFirstChild("Props")
	local fl = {}
	if pr then
		for _, v in pr:GetChildren() do
			local u = v.Value
			if u and u:IsDescendantOf(PROPS) then
				local _, _, bot = unitInfo(u)
				local y = surf(v:GetAttribute("X"), v:GetAttribute("Z"), {ROAD, HILL, root, T})
				local pre = v:GetAttribute("PreGap")
				if y and pre < 50 and math.abs((bot - y) - pre) > 0.1 then table.insert(fl, string.format("%s %.2f→%.2f", u.Name, pre, bot - y)) end
			end
		end
	end
	local opK = OverlapParams.new(); opK.FilterType = Enum.RaycastFilterType.Include
	opK.FilterDescendantsInstances = {ROAD, root.Curb, HILL["가장자리"]}
	local nDeco = 0
	for _, e in zoneUnits() do
		local f = e.folder
		local y, yi = surf(e.x, e.z, {ROAD, HILL["차도"], HILL["가장자리"], root.Road, root.Curb, root.Walk})
		local k = yi and (yi.Name:find("보도") and "보도" or yi.Name:find("연석") and "연석" or "차도")
		local bad
		if f:find("^Curb") then
			nDeco += 1
			local a, b = aabb(e.u)
			local near = false
			for _, q in WS:GetPartBoundsInBox(CFrame.new((a + b) / 2), (b - a) + V3(3, 2, 3), opK) do if q.Name:find("연석") then near = true; break end end
			if not near then bad = "연석 없음" end
		elseif f:find("^Sidewalk") and (e.x < -473 or (e.x < XE and e.z < -1540)) then   -- 바꾼 곳만 (원래 연석 틈 잡초는 그대로)
			nDeco += 1
			if k ~= "보도" then bad = "보도 아님(" .. tostring(k) .. ")" end
		elseif f:find("^Road") or f:find("Puddles") then
			nDeco += 1
			if k == "보도" then bad = "보도 위" end
		end
		if bad then table.insert(fl, f .. "." .. e.u.Name .. " " .. bad) end
	end
	log(string.format("꾸밈 문제 %d (구역 장식 %d 개 봄)", #fl, nDeco) .. (#fl > 0 and (": " .. table.concat(fl, ", ")) or ""))

	-- 옮긴 것 × 건물·시설·폐차·고가
	local opM = OverlapParams.new(); opM.FilterType = Enum.RaycastFilterType.Include
	opM.FilterDescendantsInstances = {WS.Town2_Buildings, PROPS:FindFirstChild("StreetFurniture"), PROPS:FindFirstChild("Wrecks"), WS.Town2_Blockout["고가도로"]}
	local mh = {}
	local mvF = SS[STASH_NAME]:FindFirstChild("Moved")
	for _, v in (mvF and mvF:GetChildren() or {}) do
		local u = v.Value
		if u and (u:IsA("Model") and (u:IsDescendantOf(PROPS:FindFirstChild("Wrecks")) or u:IsDescendantOf(PROPS:FindFirstChild("StreetFurniture")))) then
			for _, p in u:GetDescendants() do
				if p:IsA("BasePart") then for _, q in WS:GetPartsInPart(p, opM) do if not q:IsDescendantOf(u) then mh[u.Name .. "→" .. top(q)] = true end end end
			end
		end
	end
	local ml = {} for k in mh do table.insert(ml, k) end
	log("옮긴 폐차·방호벽 겹침 " .. #ml .. (#ml > 0 and (": " .. table.concat(ml, ", ")) or ""))

	-- (마) 차 상자: 차로 한 칸 (폐차 폭 10.8 + 0.8) × 27, 언덕길 x −524 → L1 x −446 (분리대 끝), 두 차로
	local probe = Instance.new("Part")
	probe.Anchored = true; probe.CanCollide = false; probe.Transparency = 1; probe.Name = "_HJ_CarProbe"
	probe.Size = V3(11.6, 3, 27)
	probe.Parent = WS
	local opC = OverlapParams.new()
	opC.FilterType = Enum.RaycastFilterType.Exclude
	local exc = {T, probe}
	for _, n in {"RoadPaint", "RoadDamage", "RoadDamage2", "RoadDamage4", "Puddles11", "Nature10", "SidewalkDamage5", "SidewalkWeeds7", "CurbDamage8"} do
		local f = PROPS:FindFirstChild(n); if f then table.insert(exc, f) end
	end
	opC.FilterDescendantsInstances = exc
	local wreck = {}
	-- 차 길: 언덕길 가운데 (x0, −1566) → L1 남쪽 차로 가운데 (x1, −1545.5), 같은 반지름 두 호. 뒷바퀴 축이 길 위, 차 가운데 = 축 + 앞으로 9 (양쪽 방향)
	local function sweep(x0, x1, keep, z0, dirs, z1)
		local PA, PB = V2(x0, z0), V2(x1, z1)
		local dz = (PB.Y - PA.Y) / 2
		local half = (PB.X - PA.X) / 2
		local th = 2 * math.atan2(dz, half)
		local rr = half / math.sin(th)
		local K1, K2 = V2(PA.X, PA.Y + rr), V2(PB.X, PB.Y - rr)
		local function pathAt(x)
			if x <= PA.X then return V2(x, PA.Y), V2(1, 0) end
			if x >= PB.X then return V2(x, PB.Y), V2(1, 0) end
			if x <= PA.X + half then
				local zz = K1.Y - math.sqrt(rr * rr - (x - K1.X) ^ 2)
				return V2(x, zz), V2(K1.Y - zz, x - K1.X).Unit
			end
			local zz = K2.Y + math.sqrt(rr * rr - (x - K2.X) ^ 2)
			return V2(x, zz), V2(zz - K2.Y, -(x - K2.X)).Unit
		end
		local blocked, nb = {}, 0
		for _, dir in dirs do
			for x = -548, -420, 2 do   -- 뒷바퀴 축 x −420 = 차 앞 −397 까지 (L1 안쪽)
				local p, t = pathAt(x)
				local hd = t * dir
				local c = p + hd * 9
				local pos = V3(c.X, Y_ROAD + 0.3 + 1.5, c.Y)
				probe.CFrame = CFrame.lookAt(pos, pos + V3(hd.X, 0, hd.Y))
				nb += 1
				local got = {}
				for _, q in WS:GetPartsInPart(probe, opC) do got[top(q)] = true end   -- 폐차·시설도 막힘으로 셈
				local l = {} for k in got do table.insert(l, k) end
				if #l > 0 then table.insert(blocked, string.format("%s x%d: %s", dir == 1 and "→L1" or "→언덕", x, table.concat(l, ", "))) end
			end
		end
		return blocked, nb, rr
	end
	-- 방향마다 따로: 언덕길 차로 (북 −1561 · 가운데 −1566 · 남 −1571) 중 되는 것
	local blocked, nb = {}, 0
	for _, dir in {1, -1} do
		local best
		for _, z0 in {-1561, -1566, -1571} do
			for x0 = -548, -496, 4 do
				for x1 = -480, -446, 2 do
					for _, z1 in {-1545.5, -1546} do
						if x1 - x0 > 30 then
							local b, n, rr = sweep(x0, x1, false, z0, {dir}, z1)
							if not best or #b < #best[1] or (#b == #best[1] and rr > best[5]) then best = {b, n, x0, x1, rr, z0, z1} end
						end
					end
				end
				task.wait()
			end
		end
		local b, n = sweep(best[3], best[4], true, best[6], {dir}, best[7])
		for _, v in b do table.insert(blocked, v) end
		nb += n
		log(string.format("차 길 %s: 언덕길 z %d 차로, x %d 에서 틀어 L1 x %d · z %.1f 에서 곧게, 반지름 %.1f, 막힘 %d", dir == 1 and "언덕→L1" or "L1→언덕", best[6], best[3], best[4], best[7], best[5], #b))
	end
	probe:Destroy()
	local wl = {} for k in wreck do table.insert(wl, k) end
	log(string.format("차 상자 막힘 %d / %d", #blocked, nb) .. (#blocked > 0 and ("\n  " .. table.concat(blocked, "\n  ")) or "") .. (#wl > 0 and ("\n  (폐차 닿음, 원래 자리: " .. table.concat(wl, ", ") .. ")") or ""))

	-- (바) 길찾기
	local P = {
		{"L1 남쪽 보도 → 언덕길", V3(-420, 27.6, -1560), V3(-545, 27.1, -1566)},
		{"차고지 문 → L1 북쪽 보도", V3(-516, 27.6, -1546), V3(-440, 27.6, -1510)},
		{"차고지 앞 → L1 남쪽 보도", V3(-525, 27.6, -1548), V3(-425, 27.6, -1562)},
		{"서쪽 보도 → 언덕길", V3(-489, 27.6, -1530), V3(-520, 27.1, -1570)},
	}
	local okN, fails = 0, {}
	for _, p in P do
		local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false})
		local ok = pcall(function() path:ComputeAsync(p[2], p[3]) end)
		if ok and path.Status == Enum.PathStatus.Success then okN += 1 else table.insert(fails, p[1] .. " " .. tostring(path.Status)) end
	end
	log(string.format("길찾기 %d/%d", okN, #P) .. (#fails > 0 and (" 실패: " .. table.concat(fails, ", ")) or ""))
end

if STAGE == 0 then undo()
elseif STAGE == 1 then undo(); build()
elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
