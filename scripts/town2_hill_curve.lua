-- 언덕길 ↔ L1 서끝 굽이 펴기 + 차선 다시 잇기 (마을 place 82342558870429, 2026-12-20)
-- 사용자: "여기도 문제 수정해줘" "차선뿐만 아니라 차도도" → town2_hill_join.lua(HJ) 위에 얹음. HJ 는 안 고침.
--  · 남쪽 연석 S자: 반지름 52.2 (x −490..−423.4) → 107.3 (x −522..−423.4), 옛 차도 남는 자리는 보도로 덮음
--  · 북쪽 안쪽 모서리: R 16 한 번에 꺾임 → 반지름 110 으로 천천히 벌어진 뒤 R 10 (계단 기둥 −486,−1541 은 보도에 그대로)
--  · 흰 가장자리 선: 양쪽 연석에서 1.5 안쪽을 따라 이음 / 노란 실선 두 줄: 분리대 끝 → 굽이 가운데 → 언덕길 전체 → L2 (다른 길과 같은 ±0.7, 옛 점선·토막 치움)
-- _G.HC_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사.  HJ 0 보다 HC 0 을 먼저.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.HC_STAGE or 1
local SS, PFS, WS = game:GetService("ServerStorage"), game:GetService("PathfindingService"), workspace
local HJ, HILL, PROPS = WS.Town2_HillJoin, WS.Town2_HillRoad, WS.Town2_Props
local OUT_NAME, STASH_NAME = "Town2_HillCurve", "Town2_HillCurveStash"
local V2, V3 = Vector2.new, Vector3.new
local OUT = {}
local function log(s) table.insert(OUT, s) end
local YB, YR, YW = 23.95, 24.6, 25.1
-- 남쪽 S자
local XS, XE = -522, -423.4
local RS = (((XE - XS) / 2) ^ 2 + 144) / 24
local TH = math.deg(math.acos(1 - 12 / RS))
local C1, C2 = V2(XS, -1576 + RS), V2(XE, -1552 - RS)
-- 북쪽: 큰 호 (가운데 CN) → 모서리 (가운데 F)
local RN, RF, F = 110, 10, V2(-495, -1540)
local CN = V2(F.X - math.sqrt((RN - RF) ^ 2 - (RN - 16) ^ 2), -1556 + RN)
local AN = math.deg(math.asin((F.X - CN.X) / (RN - RF)))
-- HJ 의 옛 남쪽 S자 (연석 앞면)
local function oldS(x)
	local r, e = 52.2037, -423.4
	if x <= -490 then return -1576, 0 end
	local half = (e + 490) / 2
	if x <= -490 + half then local d = x + 490; local q = math.sqrt(r * r - d * d); return -1576 + r - q, d / q end
	local d = e - x; local q = math.sqrt(math.max(0, r * r - d * d)); return -1552 - r + q, d / q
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
		if tb then local c = tb:GetAttribute("Corner"); WS.Terrain:PasteRegion(tb, Vector3int16.new(c.X, c.Y, c.Z), true) end
		s:Destroy()
	end
	log(string.format("되돌림: 보관에서 꺼냄 %d, 제자리 %d", k, q))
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


local function join(...) local t = {}; for _, l in { ... } do for _, p in l do table.insert(t, p) end end; return t end
local function quad(t, name, a, b, c, d, y0, y1, par)   -- a-b 앞줄, d-c 뒷줄
	if (a - d).Magnitude < 0.03 and (b - c).Magnitude < 0.03 then return end
	tri(t, name, a, b, c, y0, y1, par); tri(t, name, a, c, d, y0, y1, par)
end
local function southPts(o)   -- 연석 앞면에서 차도 쪽으로 o
	return join(arcPts(C1, RS - o, -90, -90 + TH, 16), arcPts(C2, RS + o, 90 + TH, 90, 16))
end
local function northPts(o)
	return join(arcPts(CN, RN + o, -90, -90 + AN, 10), arcPts(F, RF + o, -90 + AN, 0, 10))
end

local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local function fold(n) local f = Instance.new("Folder"); f.Name = n; f.Parent = root; return f end
	local fR, fC, fW, fP = fold("Road"), fold("Curb"), fold("Walk"), fold("Paint")
	local tR, tC, tW = HJ.Road["L1 서끝 차도"], HJ.Curb["L1 서쪽 연석"], HJ.Walk["L1 서쪽 보도"]
	local colH, colL = HJ.Curb["언덕길 북쪽 연석 (이음)"].Color, tC.Color
	-- 치울 것
	local del = { ["안쪽 모서리 연석"] = 1, ["언덕길 북쪽 연석 (이음)"] = 1, ["언덕길 남쪽 연석 (이음)"] = 1, ["S자 연석"] = 1, ["안쪽 모서리 보도"] = 1, ["차고지 앞 보도"] = 1, ["안쪽 모서리 차도"] = 1 }
	for _, p in HJ:GetDescendants() do if del[p.Name] or p.Parent.Name == "Paint" then stashObj(p) end end
	for _, p in HILL["가장자리"]:GetChildren() do
		local q = p.Position
		if p.Name == "연석" and ((q.X > -528 and q.X < -506 and math.abs(q.Z + 1555.5) < 0.2) or (q.X > -520 and q.X < -506 and math.abs(q.Z + 1576.5) < 0.2)) then stashObj(p) end
	end
	local hillDash = {}
	for _, p in HILL["차선"]:GetChildren() do if p.Name == "점선" then
		table.insert(hillDash, p)
	end end
	local tw, te, ty, endS = {}, {}, {}, nil      -- 흰 선 · 많이 닳은 흰 선 · 노란 선 본보기
	local seen = {}
	for _, p in PROPS.RoadPaint:GetDescendants() do if p:IsA("BasePart") then
		local q = p.Position
		local sa = p:FindFirstChildWhichIsA("SurfaceAppearance")
		local yel = sa and sa.Color.B < 0.4
		local key = p.Name .. (yel and "Y" or "W")
		if sa and not seen[key] then
			seen[key] = true
			if yel and (p.Name:find("Mid") or p.Name:find("End")) then table.insert(ty, { p.Name, p:Clone() })
			elseif not yel and p.Name:find("End") then table.insert(te, { p.Name, p:Clone() }) end
		end
		if q.Y > 24 and q.Y < 25 and q.X > -472 and q.X < -300 then
			if math.abs(q.Z + 1550.5) < 0.3 then
				if p.Name == "RP_EndS_B" and q.X < -450 then endS = p:Clone() elseif p.Name:find("Mid") and #tw < 8 then table.insert(tw, p:Clone()) end
				if q.X < -423 then stashObj(p) end
			elseif math.abs(q.Z + 1536) < 1 and q.X < -446 then stashObj(p) end
		end
	end end
	for _, l in { te, ty } do table.sort(l, function(a, b) return a[1] < b[1] end); for i, v in l do l[i] = v[2] end end
	assert(endS and #tw > 3 and #te > 3 and #ty > 3, "본보기 없음")
	local rng = Random.new(22)

	-- 북쪽: 차도·연석·보도
	local e = northPts(-0.1)
	for i = 1, #e - 1 do quad(tR, "모서리 차도", V2(e[i].X, -1556), V2(e[i + 1].X, -1556), e[i + 1], e[i], YB, YR, fR) end
	box(tR, "모서리 차도", -486.5, -484.8, YB, YR, -1556, -1544.5, fR)   -- 마지막 얇은 조각 틈 메움
	box(tC, "언덕길 북쪽 연석", -530, CN.X + 0.02, YB, 25.3, -1556, -1555, fC).Color = colH
	ring(tC, "북쪽 연석", CN, RN - 1, RN, -90, -90 + AN, 8, YB, 25.3, 25.25, colH, colH:Lerp(colL, 0.6), fC)
	ring(tC, "모서리 연석", F, RF - 0.85, RF, -90 + AN, 0, 10, YB, 25.25, 25.2, colH:Lerp(colL, 0.6), colL, fC)
	local w = northPts(-0.75); table.insert(w, 1, V2(-532.6, -1555.25))
	for i = 1, #w - 1 do quad(tW, "차고지 앞 보도", w[i], w[i + 1], V2(w[i + 1].X, -1540), V2(w[i].X, -1540), YB, YW, fW) end
	-- 남쪽: 연석·보도 (옛 차도 위에 얹음)
	ring(tC, "남쪽 연석", C1, RS, RS + 1, -90, -90 + TH, 14, YB, 25.3, 25.25, colH, colH:Lerp(colL, 0.5), fC)
	ring(tC, "남쪽 연석", C2, RS - 1, RS, 90 + TH, 90, 14, YB, 25.25, 25.2, colH:Lerp(colL, 0.5), colL, fC)
	local s = southPts(-0.9)
	local function back(x) local z, g = oldS(x); return V2(x, z - 0.93 * math.sqrt(1 + g * g)) end
	for i = 1, #s - 1 do
		local a, b, c, d = s[i], s[i + 1], back(s[i + 1].X), back(s[i].X)
		if b.X - a.X > 0.01 then
			if a.Y < d.Y then d = a end
			if b.Y < c.Y then c = b end
			quad(tW, "남쪽 보도", a, b, c, d, YB, YW, fW)
		end
	end

	-- 차선
	local nL = 0
	local function line(a, b)
		nL += 1
		local src = nL % 2 == 0 and te or tw
		local q = src[rng:NextInteger(1, #src)]:Clone(); q.Transparency = nL % 9 == 4 and 0.72 or rng:NextNumber(0.2, 0.5)   -- 군데군데 거의 지워진 토막 (빼면 끊겨 보임)
		if rng:NextInteger(1, 2) == 1 then a, b = b, a end
		local m = (a + b) / 2; local y = YR + 0.01 + (nL % 2) * 0.002
		q.Size = V3(q.Size.X, q.Size.Y, (b - a).Magnitude * 1.06)
		q.CFrame = CFrame.lookAt(V3(m.X, y, m.Y), V3(b.X, y, b.Y)); q.Name = "흰 선"; q.Parent = fP
	end
	local function poly(P, seg)
		local acc = { 0 }
		for i = 2, #P do acc[i] = acc[i - 1] + (P[i] - P[i - 1]).Magnitude end
		local function at(v) for i = 2, #P do if v <= acc[i] + 1e-6 and acc[i] > acc[i - 1] then return P[i - 1]:Lerp(P[i], (v - acc[i - 1]) / (acc[i] - acc[i - 1])) end end return P[#P] end
		local n = math.max(1, math.round(acc[#P] / seg))
		for i = 1, n do line(at(acc[#P] * (i - 1) / n), at(acc[#P] * i / n)) end
	end
	local function fine(c, r, a, b) return arcPts(c, r, a, b, 40) end
	poly(join(fine(C1, RS - 1.5, -90, -90 + TH), fine(C2, RS + 1.5, 90 + TH, 90), { V2(-422.1, -1550.5) }), 9)
	poly(join(fine(CN, RN + 1.5, -90, -90 + AN)), 9)
	poly(join(fine(F, RF + 1.5, -90 + AN, 0), { V2(-483.5, -1532) }), 3)
	poly(join(fine(V2(-473, -1532), 10.5, 180, 90), { V2(-470, -1521.5) }), 3)
	for _, v in { V2(XS - 5.95, -1574.5), V2(CN.X - 5.95, -1557.5) } do
		local q = endS:Clone(); q.Transparency = 0.35; q.CFrame = endS.CFrame - endS.Position + V3(v.X, YR + 0.01, v.Y); q.Name = "흰 선 끝"; q.Parent = fP
	end
	-- 노란 실선 두 줄: 두 연석에서 같은 거리 (재서 구함). 북쪽 연석이 북으로 꺾인 뒤(x −496 동쪽)는 남쪽 연석에서의 거리를 서서히 늘려 분리대 끝까지
	local north = {}
	for _, v in northPts(0) do table.insert(north, v) end
	table.insert(north, 1, V2(-560, -1556))
	local function distN(p)
		local best = 1e9
		for i = 2, #north do local a, b = north[i - 1], north[i]; local d = b - a
			local u = math.clamp((p - a):Dot(d) / d:Dot(d), 0, 1); best = math.min(best, (p - (a + d * u)).Magnitude) end
		return best
	end
	local path, dTh = { V2(-533.8, -1566) }, nil
	local function centre(q, nrm)
		local d
		if q.X < -497 then
			d = 10; for _ = 1, 30 do d = (d + distN(q + nrm * d)) / 2 end; dTh = d
		else
			local u = math.clamp((q.X + 497) / (-443 + 497), 0, 1); d = dTh + (17 - dTh) * u * u * (3 - 2 * u)
		end
		local p = q + nrm * d
		if p.X > path[#path].X and p.X < -446.2 then table.insert(path, p) end
	end
	for i = 0, 60 do local a = math.rad(-90 + TH * i / 60); local u = V2(math.cos(a), math.sin(a)); centre(C1 + u * RS, -u) end
	for i = 1, 60 do local a = math.rad(90 + TH * (1 - i / 60)); local u = V2(math.cos(a), math.sin(a)); centre(C2 + u * RS, u) end
	root.Parent = WS
	for _, p in hillDash do stashObj(p) end
	-- 길 높이 (차도 윗면)
	local ry = RaycastParams.new(); ry.FilterType = Enum.RaycastFilterType.Include
	ry.FilterDescendantsInstances = { HILL["차도"], HJ.Road, root.Road, WS.Town2_Blockout["길"] }
	local lastY = 24.6
	local function roadY(q)
		local h = WS:Raycast(V3(q.X, lastY + 8, q.Y), V3(0, -16, 0), ry)
		if h then lastY = h.Position.Y end
		return h and h.Position.Y
	end
	local nY, nMiss = 0, 0
	-- 점 목록을 따라 두 줄 (±0.7). seg 마다 한 토막, 꺾이는 곳은 안 건너뜀
	local function double(P, seg)
		local acc = { 0 }
		for i = 2, #P do acc[i] = acc[i - 1] + (P[i] - P[i - 1]).Magnitude end
		local function at(v)
			for i = 2, #P do if v <= acc[i] + 1e-6 and acc[i] > acc[i - 1] then return P[i - 1]:Lerp(P[i], (v - acc[i - 1]) / (acc[i] - acc[i - 1])) end end
			return P[#P]
		end
		local n = math.max(1, math.round(acc[#P] / seg)); local L = acc[#P]
		local function nrm(v) local a, b = at(math.max(0, v - 0.3)), at(math.min(L, v + 0.3)); local d = (b - a).Unit; return V2(-d.Y, d.X) end
		for i = 1, n do
			local s0, s1 = L * (i - 1) / n, L * i / n
			local a0, b0, n0, n1 = at(s0), at(s1), nrm(s0), nrm(s1)
			local base = lastY
			for _, o in { -0.7, 0.7 } do
				lastY = base
				local a, b = a0 + n0 * o, b0 + n1 * o
				local ya, ym, yb = roadY(a), roadY((a + b) / 2), roadY(b)
				if ya and ym and yb then
					nY += 1
					-- 굽은 비탈은 차도 삼각판이 물결져서(±0.05) 토막 안을 촘촘히 재 가장 솟은 곳 위로
					local up, side = 0, (b - a).Unit; side = V2(-side.Y, side.X)
					for k = 0, 16 do for _, w in { -0.42, 0, 0.42 } do
						local y = roadY(a:Lerp(b, k / 16) + side * w)
						if y then up = math.max(up, y - (ya + (yb - ya) * k / 16)) end
					end end
					local lift = 0.014 + (nY % 2) * 0.002 + math.min(up, 0.15); lastY = yb
					local A, B = V3(a.X, ya + lift, a.Y), V3(b.X, yb + lift, b.Y)
					local q = ty[rng:NextInteger(1, #ty)]:Clone()
					q.Size = V3(0.84, q.Size.Y, (B - A).Magnitude * 1.05)
					q.Transparency = nY % 13 == 5 and 0.65 or rng:NextNumber(0.15, 0.42)
					q.CFrame = CFrame.lookAt((A + B) / 2, B) * CFrame.Angles(0, rng:NextInteger(0, 1) * math.pi, 0)
					q.Name = "노란 선"; q:SetAttribute("Off", o); q.Parent = fP
				else nMiss += 1 end
			end
		end
	end
	double(path, 8)
	-- 언덕길 가운데 (town2_hill_road.lua 의 PATH 와 같음)
	lastY = 24.6
	local cur = V2(-533.8, -1566)
	local function L(x, z) local b = V2(x, z); double({ cur, b }, 11.8); cur = b end
	local function A(cx, cz, deg)       -- 가운데, 도는 각 (+ = x→z 쪽)
		local c = V2(cx, cz); local d = cur - c; local a0 = math.deg(math.atan2(d.Y, d.X))
		local P = arcPts(c, d.Magnitude, a0, a0 + deg, 48); double(P, 3); cur = P[#P]
	end
	L(-640, -1566); A(-640, -1586, 90); L(-660, -1736); A(-680, -1736, -90)
	L(-860, -1756); A(-860, -1776, 180); L(-740, -1796); A(-740, -1816, -180)
	L(-860, -1836); A(-860, -1856, 180); L(-740, -1876); A(-740, -1896, -90); A(-700, -1896, 90)
	L(-334, -1916); A(-334, -1936, -90); L(-314, -2060); A(-294, -2060, 90)
	L(-40, -2080)
	log(string.format("가운데: 목 %.2f, 노란 실선 %d 토막 (길 못 찾음 %d), 끝 (%.1f,%.1f), 언덕길 점선 %d 치움", dTh, nY, nMiss, cur.X, cur.Y, #hillDash))
	-- 길·보도 밑 지형 잔디 → 흙 (잔디 잎이 차도를 뚫고 나옴). 칸에 길이 조금이라도 걸리면 바꿈
	do
		local T = WS.Terrain
		local c0, c1 = Vector3int16.new(-142, 4, -396), Vector3int16.new(-103, 8, -382)
		local tb = T:CopyRegion(Region3int16.new(c0, c1)); tb.Name = "TB"; tb:SetAttribute("Corner", V3(c0.X, c0.Y, c0.Z)); tb.Parent = stash()
		local reg = Region3.new(V3(-568, 16, -1584), V3(-408, 36, -1524))
		local mat, occ = T:ReadVoxels(reg, 4)
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
		rp.FilterDescendantsInstances = { WS.Town2_Blockout["길"], HILL, HJ, root }
		local ng, nk = 0, 0
		for i = 1, occ.Size.X do for k = 1, occ.Size.Z do
			local x, z = -568 + (i - 1) * 4, -1584 + (k - 1) * 4
			local hit = false
			for _, dx in { 0.3, 2, 3.7 } do for _, dz in { 0.3, 2, 3.7 } do if WS:Raycast(V3(x + dx, 30, z + dz), V3(0, -8, 0), rp) then hit = true end end end
			for j = 1, occ.Size.Y do if mat[i][j][k] == Enum.Material.Grass or mat[i][j][k] == Enum.Material.LeafyGrass then
				ng += 1; if hit then mat[i][j][k] = Enum.Material.Ground; nk += 1 end
			end end
		end end
		T:WriteVoxels(reg, 4, mat, occ)
		log(string.format("지형 잔디 칸 %d 중 길 밑 %d → 흙", ng, nk))
	end
	local np = 0; for _, p in root:GetDescendants() do if p:IsA("BasePart") then np += 1 end end
	log(string.format("세움: 새 파트 %d, 보관 %d, 굽이 반지름 %.1f, 북쪽 벌어짐 %.1f도", np, #sub("Objects"):GetChildren(), RS, AN))
end

local function check()
	local root = WS:FindFirstChild(OUT_NAME); if not root then log("세운 것 없음"); return end
	-- 바닥: 구멍·높이
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { WS.Town2_Blockout["길"], HILL, HJ, root, WS.Terrain }
	local n, hole, ter, odd, ex = 0, 0, 0, 0, {}
	for x = -545.3, -410, 0.9 do
		for z = -1580.2, -1522, 0.9 do
			n += 1
			local r = WS:Raycast(V3(x, 30, z), V3(0, -12, 0), rp)
			local y = r and r.Position.Y
			local inRoad = z > oldS(x) and z < -1540
			if not r then hole += 1
			elseif r.Instance == WS.Terrain then if inRoad and not (x < -532.6 and z > -1555) then ter += 1; table.insert(ex, string.format("(%.0f,%.0f)", x, z)) end
			elseif y < 24.55 or y > 25.45 then odd += 1; if #ex < 8 then table.insert(ex, string.format("%s(%.0f,%.0f) %.2f", r.Instance.Name, x, z, y)) end end
		end
	end
	log(string.format("바닥 %d점: 구멍 %d, 길에 흙 %d, 높이 벗어남 %d %s", n, hole, ter, odd, table.concat(ex, " ", 1, math.min(8, #ex))))
	-- 선 뜸
	local rr = RaycastParams.new(); rr.FilterType = Enum.RaycastFilterType.Include; rr.FilterDescendantsInstances = { WS.Town2_Blockout["길"], HILL["차도"], HJ.Road, HJ.Walk, HJ.Curb, root.Road, root.Walk, root.Curb }
	local bad, be = 0, {}
	local hiMax = 0
	for _, p in root.Paint:GetChildren() do for k = -8, 8 do for _, w in { -0.4, 0.4 } do
		local q = p.CFrame * V3(p.Size.X * w, 0, p.Size.Z * k / 16.5); local r = WS:Raycast(q + V3(0, 3, 0), V3(0, -6, 0), rr)
		local d = r and q.Y - r.Position.Y
		if d then hiMax = math.max(hiMax, d) end
		if not d or d < 0.002 or d > 0.2 then bad += 1; if #be < 10 then table.insert(be, string.format("(%.1f,%.1f,%.1f %s)", q.X, q.Y, q.Z, d and string.format("%.3f", d) or "없음")) end end
	end end end
	log(string.format("선이 노면에서 가장 높은 곳 %.3f", hiMax))
	log("차선이 차도 밖·묻힘·뜸: " .. bad .. " " .. table.concat(be, " "))
	local rc = RaycastParams.new(); rc.FilterType = Enum.RaycastFilterType.Include; rc.FilterDescendantsInstances = { root.Curb, HILL["가장자리"], HJ.Curb }
	local l3 = {}
	for _, p in root.Paint:GetChildren() do if p.Name == "노란 선" and p:GetAttribute("Off") > 0 and p.Position.X > -545 and p.Position.Z > -1580 then
		local o = V3(p.Position.X, 25, p.Position.Z); local a, b = WS:Raycast(o, p.CFrame.XVector * 40, rc), WS:Raycast(o, -p.CFrame.XVector * 40, rc)
		table.insert(l3, { p.Position.X, string.format("x%.0f %.1f/%.1f", p.Position.X, a and a.Distance or -1, b and b.Distance or -1) })
	end end
	table.sort(l3, function(a, b) return a[1] < b[1] end); for i, v in l3 do l3[i] = v[2] end
	log("노란 선(두 줄 중 한 줄, 가운데에서 0.7)에서 두 연석까지: " .. table.concat(l3, ", "))
	-- 새 조각 × 건물·시설·폐차·잔해
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { WS.Terrain, root, HJ, HILL, WS.Town2_Blockout["길"] }
	local set, l = {}, {}
	for _, f in { root.Curb, root.Walk } do for _, p in f:GetChildren() do for _, q in WS:GetPartsInPart(p, op) do
		local k = p.Name .. "×" .. q.Parent.Name .. "." .. q.Name; set[k] = (set[k] or 0) + 1 end end end
	for k, v in set do table.insert(l, k .. " " .. v) end
	log("겹침: " .. table.concat(l, ", "))
	-- 차 (11.6×27, 뒷바퀴 축 기준 가운데 +9)
	local pr = Instance.new("Part"); pr.Anchored = true; pr.CanCollide = false; pr.Transparency = 1; pr.Size = V3(11.6, 3, 27); pr.Parent = WS
	local oc = OverlapParams.new(); oc.FilterType = Enum.RaycastFilterType.Exclude
	local exc = { WS.Terrain, pr }
	for _, nm in { "RoadPaint", "RoadDamage", "RoadDamage2", "RoadDamage4", "Puddles11", "Nature10", "SidewalkDamage5", "SidewalkWeeds7", "CurbDamage8" } do table.insert(exc, PROPS:FindFirstChild(nm)) end
	table.insert(exc, root.Paint); table.insert(exc, HILL["차선"])
	oc.FilterDescendantsInstances = exc
	for _, dir in { 1, -1 } do
		local best
		for _, z0 in { -1562, -1564, -1566, -1568, -1570 } do for x0 = -540, -504, 6 do for x1 = -480, -424, 4 do for _, z1 in { -1545.5, -1546 } do
			local hx, hz = (x1 - x0) / 2, (z1 - z0) / 2; local r = (hx * hx + hz * hz) / (2 * hz)
			local hit, names = 0, {}
			for x = -552, -420, 3 do
				local z, u
				if x <= x0 then z, u = z0, V2(1, 0) elseif x >= x1 then z, u = z1, V2(1, 0)
				elseif x <= x0 + hx then local d = x - x0; local q = math.sqrt(r * r - d * d); z, u = z0 + r - q, V2(q, d).Unit
				else local d = x1 - x; local q = math.sqrt(r * r - d * d); z, u = z1 - r + q, V2(q, d).Unit end
				u *= dir; local c = V2(x, z) + u * 9; local pos = V3(c.X, YR + 1.85, c.Y)
				pr.CFrame = CFrame.lookAt(pos, pos + V3(u.X, 0, u.Y))
				local g = WS:GetPartsInPart(pr, oc); if #g > 0 then hit += 1; names[g[1].Parent.Name .. "." .. g[1].Name] = true end
			end
			if not best or hit < best[1] or (hit == best[1] and r > best[2]) then best = { hit, r, z0, x0, x1, names } end
		end end end task.wait() end
		local l2 = {}; for k in best[6] do table.insert(l2, k) end
		log(string.format("차 %s: 막힘 %d, 반지름 %.0f (z0 %.1f, x %d→%d) %s", dir == 1 and "언덕→L1" or "L1→언덕", best[1], best[2], best[3], best[4], best[5], table.concat(l2, ", ")))
	end
	pr:Destroy()
	for _, p in { { V3(-420, 27.6, -1560), V3(-545, 27.1, -1566) }, { V3(-516, 27.6, -1546), V3(-425, 27.6, -1562) }, { V3(-489, 27.6, -1530), V3(-535, 27.1, -1566) } } do
		local a = PFS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false }); a:ComputeAsync(p[1], p[2]); log("길찾기 " .. a.Status.Name)
	end
end

if STAGE == 0 then undo() elseif STAGE == 1 then undo(); build() elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
