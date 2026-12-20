-- L1 앞길 동끝 ↔ 램프 출구 큰 곡선 (Town2 ⑦-20 ④-2 첫째, 마을 place 82342558870429)
--  · 바깥 연석: 남쪽 연석 z −1552 → 반지름 24 호 (가운데 776,−1528) → x 800 (램프 꼭대기 참 x 760..800 과 같은 폭) → z −1500
--    (문서의 816 대신 800: 램프 위가 800 에서 끝나 800..816 은 갈 곳이 없음. 차 궤적은 800·816, 반지름 12~30 차이 없음)
--  · 분리대 동끝 800 → 769 (반원 끝): 안 줄이면 램프에서 나온 차가 분리대에 막힘. 교각 받침(x ..764.5) 때문에 더는 못 줄임
--  · 바깥 보도 x 801..808 + 모서리, 흙더미는 x 808 부터 (지형 x 800..808 걷음, 원본은 이 스크립트 보관함 TB — RE 의 TB_A 는 건드리지 않음)
--  · 방호벽 JB_A_L11..14 는 새 보도 위로, 남쪽에 2개 더
-- _G.LE_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사
-- 되돌리기 순서: LE 0 → (HJ 0) → RC 0 → 주차 길(PR) → RE. 그 스크립트들을 다시 돌릴 때도 LE 0 먼저, 끝나고 LE 1.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.LE_STAGE or 1
local SS = game:GetService("ServerStorage")
local PFS = game:GetService("PathfindingService")
local WS = workspace
local T = WS.Terrain
local ROAD = WS.Town2_Blockout["길"]
local PARK = WS.Town2_ParkingRoad.Road
local PROPS = WS.Town2_Props
local ENDS = WS.Town2_RoadEnds
local OUT_NAME, STASH_NAME = "Town2_L1East", "Town2_L1EastStash"
local V2, V3 = Vector2.new, Vector3.new
local OUT = {}
local function log(s) table.insert(OUT, s) end
local function clean(s)
	while true do
		local n, p = utf8.len(s)
		if n then return s end
		s = s:sub(1, p - 1) .. "?" .. s:sub(p + 1)
	end
end

local R, C = 24, V2(776, -1528)
local XE, XW = 800, 808          -- 차도 동끝, 보도 동끝
local NOSE = 766                 -- 분리대 반원 가운데 x (끝 = +3)
local Y0, YR, YW, YC, YM = 24.5, 24.6, 25.1, 25.2, 25.4

-- ── 보관 (건드린 것은 모두 여기 기록 → 되돌리기가 폴더 훑기에 기대지 않음) ──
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
	local v = rec("Objects", o)
	par.Parent = v
	o.Parent = v
end
local function setX1(p, x1)   -- 동쪽 끝만 옮김
	local v = rec("Cut", p)
	v:SetAttribute("CF", p.CFrame); v:SetAttribute("Size", p.Size)
	local x0 = p.Position.X - p.Size.X / 2
	local c, s = p.Position, p.Size
	p.Size = V3(x1 - x0, s.Y, s.Z)
	p.CFrame = CFrame.new((x0 + x1) / 2, c.Y, c.Z)
end
local function undo()
	local f = WS:FindFirstChild(OUT_NAME)
	if f then f:Destroy() end
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then log("되돌릴 것 없음"); return end
	local n = {0, 0, 0, 0}
	for _, v in sub("Cut"):GetChildren() do
		if v.Value then v.Value.Size = v:GetAttribute("Size"); v.Value.CFrame = v:GetAttribute("CF"); n[1] += 1 end
	end
	for _, v in sub("Moved"):GetChildren() do
		if v.Value then v.Value:PivotTo(v:GetAttribute("OrigPivot")); n[2] += 1 end
	end
	local lost = 0
	for _, v in sub("Objects"):GetChildren() do
		if v.Value and v.par.Value then v.Value.Parent = v.par.Value; n[3] += 1 else lost += 1 end
	end
	local tb = s:FindFirstChild("TB")
	if tb then local c = tb:GetAttribute("Corner"); T:PasteRegion(tb, Vector3int16.new(c.X, c.Y, c.Z), true); n[4] = 1 end
	assert(lost == 0, "돌려놓을 곳을 잃은 보관물 " .. lost .. " — 보관함을 지우지 않음")
	s:Destroy()
	log(string.format("되돌림: 크기 %d, 제자리 %d, 꺼냄 %d, 지형 %d", n[1], n[2], n[3], n[4]))
end

-- ── 도형 도우미 (town2_hill_join.lua 와 같음) ─────────────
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
-- 이름·자리로 파트 하나 찾기 (z 가운데, 동쪽 끝 x)
local function find1(par, name, z, x1)
	local got
	for _, p in par:GetChildren() do
		if p:IsA("Part") and p.Name == name and math.abs(p.Position.Z - z) < 0.2 and math.abs(p.Position.X + p.Size.X / 2 - x1) < 0.3 and p.Position.Y > 24 and p.Position.Y < 26 then
			assert(not got, "둘 이상: " .. name); got = p
		end
	end
	return assert(got, string.format("없음: %s z %.1f x1 %.1f", name, z, x1))
end

local function build()
	local road0 = find1(ROAD, "L1 앞길 차도_1", -1536, 816)
	local exitR = find1(ROAD, "램프 출구 차도", -1510, 816)
	local curbA = find1(ROAD, "L1 앞길 연석", -1552.5, 792.45)
	local curbB = find1(ROAD, "L1 앞길 연석", -1552.5, 816)
	local walk = find1(PARK, "L1 앞길 보도", -1560.5, 816)
	local med = find1(PARK, "분리대", -1536, 800)

	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local fR, fD, fP, fB = Instance.new("Folder"), Instance.new("Folder"), Instance.new("Folder"), Instance.new("Folder")
	fR.Name, fD.Name, fP.Name, fB.Name = "Road", "Decor", "Paint", "Barrier"
	fR.Parent, fD.Parent, fP.Parent, fB.Parent = root, root, root, root

	-- (가) 지형: x 800..808 흙더미 걷기
	do
		local a, b = Vector3int16.new(193, 4, -395), Vector3int16.new(204, 10, -372)
		local tb = T:CopyRegion(Region3int16.new(a, b))
		tb.Name = "TB"; tb:SetAttribute("Corner", V3(a.X, a.Y, a.Z)); sub("Cut"); tb.Parent = SS[STASH_NAME]
		local reg = Region3.new(V3(800, 20, -1572), V3(808, 36, -1496))
		local mat, occ = T:ReadVoxels(reg, 4)
		for i = 1, occ.Size.X do for k = 1, occ.Size.Z do
			if occ[i][1][k] > 0.62 then occ[i][1][k] = 0.62 end
			for j = 2, occ.Size.Y do occ[i][j][k] = 0; mat[i][j][k] = Enum.Material.Air end
		end end
		T:WriteVoxels(reg, 4, mat, occ)
		-- 새 바닥 밑 Grass → Ground (풀잎이 차도를 뚫고 나옴)
		local rg = Region3.new(V3(772, 20, -1572), V3(808, 24, -1496))
		local m2, o2 = T:ReadVoxels(rg, 4)
		for i = 1, o2.Size.X do for k = 1, o2.Size.Z do
			if m2[i][1][k] == Enum.Material.Grass or m2[i][1][k] == Enum.Material.LeafyGrass then m2[i][1][k] = Enum.Material.Ground end
		end end
		T:WriteVoxels(rg, 4, m2, o2)
	end

	-- (나) 원래 파트 자르기
	setX1(road0, C.X); setX1(exitR, XE); setX1(curbA, C.X); setX1(walk, XW); setX1(med, NOSE)
	stashObj(curbB)

	-- (다) 새 바닥
	box(road0, "L1 동끝 차도", C.X, XE, Y0, YR, C.Y, -1520, fR)
	fan(road0, "L1 동끝 차도", C, arcPts(C, R + 0.1, -90, 0, 12), Y0, YR, fR)
	ring(curbA, "L1 동끝 연석", C, R, R + 1, -90, 0, 12, Y0, YC, YC, curbA.Color, curbA.Color, fR)
	box(curbA, "L1 동끝 연석", XE, XE + 1, Y0, YC, C.Y, -1500, fR)
	local ro = R + 0.94
	fan(walk, "L1 동끝 보도", V2(C.X + ro, -1553), arcPts(C, ro, -90, 0, 12), Y0, YW, fR)
	box(walk, "L1 동끝 보도", C.X + ro, XW, Y0, YW, -1553, -1498, fR)
	fan(med, "분리대 끝", V2(NOSE, -1536), arcPts(V2(NOSE, -1536), 3, -90, 90, 12), Y0, YM, fR)

	-- (라) 바닥이 바뀐 자리의 연석 깨짐(벌째)·노면 선 치우기
	local nS = 0
	for _, u in PROPS.CurbDamage8:GetChildren() do
		if u.Name:find("^0094_") then stashObj(u); nS += 1 end
	end
	local tpl = {}
	for _, u in PROPS.RoadPaint:GetDescendants() do   -- 'c' 폴더가 여러 개
		local p = u:IsA("BasePart") and u.Position or V3()
		if math.abs(p.Y - 24.61) < 0.1 and p.X > 750 and p.X < 800 then
			local far, near = math.abs(p.Z + 1550.5) < 0.2, math.abs(p.Z + 1521.5) < 0.2
			if u.Name:find("RP_Mid") then table.insert(tpl, u) end
			if (far and p.X > 776) or (near and p.X > 765) then stashObj(u); nS += 1 end
		end
	end
	assert(#tpl > 0, "노면 선 본보기 없음")
	table.sort(tpl, function(a, b) return a.Name < b.Name end)
	-- 바깥 가장자리 선: 연석에서 1.5 안쪽 호 + 곧은 선
	local function line(i, x, z, tx, tz, len)
		local q = tpl[(i - 1) % #tpl + 1]:Clone()
		q.Size = V3(q.Size.X, q.Size.Y, len)
		local pos = V3(x, 24.61, z)
		q.CFrame = CFrame.lookAt(pos, pos + V3(tx, 0, tz))
		q.Parent = fP
	end
	local rl, nl = R - 1.5, 9
	for i = 1, nl do
		local a = math.rad(-90 + 90 * (i - 0.5) / nl)
		line(i, C.X + rl * math.cos(a), C.Y + rl * math.sin(a), -math.sin(a), math.cos(a), 2 * rl * math.sin(math.rad(45 / nl)) + 0.03)
	end
	line(2, XE - 1.5, -1522, 0, 1, 12); line(4, XE - 1.5, -1510, 0, 1, 12)

	-- (마) 방호벽: 새 보도 위로 (+0.5), 밀려난 L14 는 보도 안으로, 남쪽 2개 더
	for _, n in {"L11", "L12", "L13", "L14"} do
		local u = ENDS["JB_A_" .. n]
		rec("Moved", u):SetAttribute("OrigPivot", u:GetPivot())
		u:PivotTo(u:GetPivot() + V3(n == "L14" and 2.4 or (n == "L11" and -0.4 or 0), 0.5, 0))
	end
	for i, e in {{806.1, -1552.5, 4}, {805.6, -1563, -5}} do
		local q = ENDS.JB_A_L12:Clone(); q.Name = "JB_A_L1" .. (4 + i)
		local pv = ENDS.JB_A_L12:GetPivot()
		q:PivotTo(CFrame.new(e[1], pv.Y, e[2]) * CFrame.Angles(0, math.rad(e[3]), 0))
		q.Parent = fB
	end

	-- (바) 새 보도 낡음: 옆 보도의 깨짐·잡초를 벌째 복사 (깨짐은 2 배수로 옮겨 보도블록 줄 맞춤)
	local nD = 0
	local function dup(folder, id, dx, dz)
		for _, u in PROPS[folder]:GetChildren() do
			if u.Name:find("^" .. id .. "_") then
				local q = u:Clone(); q:PivotTo(q:GetPivot() + V3(dx, 0, dz)); q.Parent = fD; nD += 1
			end
		end
	end
	for _, e in {{"2862", 24, 52}, {"2859", 6, 28}, {"2863", 26, 20}, {"2861", 10, 48}, {"2866", 34, 28}, {"2864", 30, 62}} do dup("SidewalkDamage5", e[1], e[2], e[3]) end
	for _, e in {{"3301", 4.3, 57}, {"3373", 25.8, 37}, {"3374", 24.2, 47}, {"3375", 32.3, 26}, {"3377", 42.4, 19}, {"3379", 46.6, 26}, {"3371", 4.5, 14}, {"3372", 23.3, 64}} do dup("SidewalkWeeds7", e[1], e[2], e[3]) end
	root.Parent = WS
	log(string.format("세움: 바닥 %d, 치움 %d, 선 %d, 낡음 %d", #fR:GetChildren(), nS, #fP:GetChildren(), nD))
end

local function check()
	local root = assert(WS:FindFirstChild(OUT_NAME), "LE_STAGE 1 먼저")
	local ramp = WS.Town2_EastRamp
	local inc = {ROAD, PARK, root.Road, WS.Town2_RoadCorners, ramp}
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = inc
	local rt = RaycastParams.new(); rt.FilterType = Enum.RaycastFilterType.Include; rt.FilterDescendantsInstances = {T}
	local n, hole, odd, ter, terEdge, ex = 0, 0, 0, 0, 0, {}
	for x = 764.27, 807.75, 0.5 do   -- .27/.19: 쐐기 이음선(45도 등) 위를 정확히 찍으면 레이가 빠짐
		for z = -1567.81, -1498.25, 0.5 do
			if not (z > -1500.2 and x < 801) then
				n += 1
				local d = math.sqrt((x - C.X) ^ 2 + (z - C.Y) ^ 2)
				local inArc = x > C.X and z < C.Y
				local out   -- 연석 앞면에서 바깥으로 거리
				if inArc then out = d - R elseif x >= C.X then out = x - XE else out = -1552 - z end
				if z > -1553 and x <= C.X then out = -1552 - z end
				local want = out < 0 and YR or out < 1 and YC or YW
				local mdx = math.max(0, x - NOSE)
				local mr = math.sqrt(mdx * mdx + (z + 1536) ^ 2)
				if mr < 3 then want = YM end
				local edge = math.abs(out) < 0.12 or math.abs(out - 1) < 0.12 or math.abs(mr - 3) < 0.12
				local r = WS:Raycast(V3(x, 27.5, z), V3(0, -4, 0), rp)
				if not r then hole += 1; if #ex < 8 then table.insert(ex, string.format("구멍 %.1f,%.1f", x, z)) end
				elseif not edge and math.abs(r.Position.Y - want) > 0.03 and not (mr < 4.6 + 3 and r.Position.Y > 25.2 and x < 764.6) then
					odd += 1; if #ex < 8 then table.insert(ex, string.format("높이 %.1f,%.1f %.2f≠%.2f %s", x, z, r.Position.Y, want, r.Instance.Name)) end
				end
				local g = WS:Raycast(V3(x, 40, z), V3(0, -20, 0), rt)
				if r and g and g.Position.Y > r.Position.Y + 0.01 then if x > 805 then terEdge += 1 else ter += 1 end end
			end
		end
	end
	log(string.format("바닥 %d점: 구멍 %d · 높이 벗어남 %d · 흙 솟음 %d (방호벽 뒤 보도 끝 %d)  %s", n, hole, odd, ter, terEdge, table.concat(ex, " / ")))

	-- 뜬/묻힌 꾸밈: 피벗 아래 바닥과 차이
	local bad = {}
	for _, f in {root.Decor, root.Paint} do
		for _, u in f:GetChildren() do
			local a = aabb(u)
			local r = WS:Raycast(V3(u.Position.X, 27.5, u.Position.Z), V3(0, -4, 0), rp)
			local g = r and a.Y - r.Position.Y
			if not g or g > 0.08 or g < -0.5 then table.insert(bad, string.format("%s %.2f", u.Name, g or 99)) end
		end
	end
	log("뜬 꾸밈 " .. #bad .. " " .. table.concat(bad, ", "))
	local jb = {}
	for _, u in {ENDS.JB_A_L11, ENDS.JB_A_L12, ENDS.JB_A_L13, ENDS.JB_A_L14, root.Barrier.JB_A_L15, root.Barrier.JB_A_L16} do
		local lo, x0 = 1e9, 1e9
		for _, p in u:GetDescendants() do if p:IsA("BasePart") then local a = aabb(p); lo = math.min(lo, a.Y); x0 = math.min(x0, a.X) end end
		table.insert(jb, string.format("%s 밑 %.2f 서쪽 %.1f", u.Name, lo, x0))
	end
	log("방호벽 " .. table.concat(jb, " | "))

	-- 겹침: 새 바닥 × 길 밖 것
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {root, ROAD, PARK, WS.Town2_RoadCorners, T}
	local hits = {}
	for _, p in root.Road:GetChildren() do for _, q in WS:GetPartsInPart(p, op) do hits[q.Parent.Name .. "|" .. q.Name] = true end end
	local hl = {}; for k in hits do table.insert(hl, k) end; table.sort(hl)
	log("겹침 " .. #hl .. " " .. table.concat(hl, ", "))

	-- 차 상자: 가까운 차로 → 오른쪽으로 꺾어 램프 출구 (폐차·시설 포함)
	local pb = Instance.new("Part"); pb.Anchored = true; pb.CanCollide = false; pb.Transparency = 1; pb.Size = V3(11.6, 3, 27); pb.Parent = WS
	local oc = OverlapParams.new(); oc.FilterType = Enum.RaycastFilterType.Include
	oc.FilterDescendantsInstances = {ROAD, PARK, root, WS.Town2_RoadCorners, ENDS, PROPS.Wrecks, PROPS.StreetFurniture, WS.Town2_Blockout}
	local nb, bl = 0, {}
	for i = 0, 9 do
		local a = math.rad(-90 + 10 * i)
		local ax = V2(766 + 19.5 * math.cos(a), -1507 + 19.5 * math.sin(a))
		local t = V2(-math.sin(a), math.cos(a))
		local c = ax + t * 9
		local pos = V3(c.X, 24.7 + 1.5, c.Y)
		pb.CFrame = CFrame.lookAt(pos, pos + V3(t.X, 0, t.Y)); nb += 1
		local s = {}
		for _, q in WS:GetPartsInPart(pb, oc) do s[q.Parent.Name .. "|" .. q.Name] = true end
		for k in s do table.insert(bl, (10 * i) .. "도 " .. k) end
	end
	pb:Destroy()
	log(string.format("차 상자(가까운 차로→램프) %d곳, 막힘 %d %s", nb, #bl, table.concat(bl, ", ")))

	-- 길찾기
	local ok, fail = 0, {}
	for i, e in {{V3(745, 27, -1546), V3(790, 27, -1505)}, {V3(745, 27, -1526), V3(790, 27, -1505)}, {V3(770, 27.5, -1562), V3(803, 27.5, -1505)}, {V3(790, 27, -1515), V3(798, 27.5, -1560)}} do
		local path = PFS:CreatePath({AgentRadius = 2, AgentHeight = 5})
		local s = pcall(function() path:ComputeAsync(e[1], e[2]) end)
		if s and path.Status == Enum.PathStatus.Success then ok += 1 else table.insert(fail, i .. " " .. path.Status.Name) end
	end
	log("길찾기 " .. ok .. "/4 " .. table.concat(fail, ", "))
end

if STAGE == 0 then undo()
elseif STAGE == 1 then undo(); build(); game:GetService("ChangeHistoryService"):SetWaypoint("L1 동끝 곡선")
elseif STAGE == 2 then check() end
return clean(table.concat(OUT, "\n"))
