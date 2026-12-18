-- 주차 빌딩 진입로 2판 (Town2, 마을 place 82342558870429) — 2차선 + L1 앞길과 T자 교차로
-- 사용자: "도로가 뚝 끊겨 있고 1차선이면 차가 못 다님, 최소 2차선, 현실성 있게"
--  · 진입로 차도 x 703..733 (폭 30 = 차선 13 × 2 + 가장자리 2), 가운데 노란 겹선 x 717.3/718.7, 흰 가장자리 선 x 705/731
--  · L1 앞길과 교차로: 보도를 끊고 차도를 L1 차도(z −1552)까지 이음, 모서리 연석 반지름 12.35 (호 조각 + 삼각형 채움)
--  · 입구: 횡단보도 (z −1566..−1575.2, RP_Cross 7줄), 양쪽 보도 턱 낮춤 + 노란 점자 블록, 나가는 차로(서쪽) 정지선
--  · L1 중앙분리대 x 698..738 를 틈 (좌회전 진입), 끝은 둥근 머리
--  · 앞마당 x 668..733, z −1798..−1758.5 (요금소 섬 피함), 서북 모서리 반지름 6
-- 재질은 L1 앞길 파트를 그대로 복제, 선은 맵 RoadPaint 판 복제 (노랑/흰색은 SurfaceAppearance.Color 로 고름)
-- _G.PR_STAGE : 0 되돌리기 / 1 세우기 / 2 검사
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.PR_STAGE or 1
local SS = game:GetService("ServerStorage")
local PFS = game:GetService("PathfindingService")
local WS = workspace
local ROAD = WS.Town2_Blockout["길"]
local PROPS = WS.Town2_Props

local OUT = {}
local function log(s) table.insert(OUT, s) end

-- 상수
local Y_ROAD = 24.6   -- 차도 윗면
local Y_WALK = 25.1   -- 보도 윗면
local CY0, CY1 = 24.5, 25.2  -- 연석
local Y_LOWC = 24.65  -- 낮춘 연석 윗면
local AX0, AX1 = 703, 733            -- 진입로 차도 x (연석 면)
local CXL = 718                       -- 가운데 선
local ZE = -1552                      -- L1 차도 북쪽 끝 (북쪽 연석 −1553..−1552)
local R = 12.35                       -- 교차로 모서리 연석 면 반지름
local ZT = ZE - R                     -- 모서리 끝 z (−1564.35)
local CW = Vector2.new(AX0 - R, ZT)   -- 서쪽 모서리 중심 (690.65, −1564.35)
local CE = Vector2.new(AX1 + R, ZT)   -- 동쪽 모서리 중심 (745.35, −1564.35)
local ZC1, ZC0 = -1566, -1575.2       -- 횡단보도 띠 (L1 쪽, 안쪽)
local RW = 3                          -- 보도 턱 낮춤 폭
local FX0 = 668                       -- 앞마당 서쪽 (건물 면)
local FZ0, FZ1 = -1798, -1758.5       -- 앞마당 z
local IS = {x0 = 671, x1 = 689, z0 = -1779.6, z1 = -1775.6}  -- 요금소 섬 (피함)
local RN = 6                          -- 앞마당 서북 모서리 반지름
local CN = Vector2.new(AX0 - RN, FZ1 + RN)  -- (697, −1752.5)
local SWX0, SWX1 = 696, 702           -- 서쪽 보도 (사무실 잔해 띠 x ≤ 695.5)
local SEX0, SEX1 = 734, 740           -- 동쪽 보도
local MED0, MED1 = 698, 738           -- 중앙분리대 틈
local PAINT_Y = 24.605
local Y_FLOOR = 25.0                  -- 주차 지상층 바닥 (충돌 '바닥 1층' 윗면)
local TX1 = 671                       -- 입구 문턱 경사 동쪽 끝 (x 668 → 671)
local TZ0, TZ1 = -1788, -1766         -- 입구 문턱 z (경사로 바깥벽 남쪽 끝 ~ 난간벽)

local function stash()
	local s = SS:FindFirstChild("Town2_ParkingRoadStash")
	if not s then s = Instance.new("Folder"); s.Name = "Town2_ParkingRoadStash"; s.Parent = SS end
	return s
end

local function stashObj(o)
	if not o or o:IsDescendantOf(SS) then return end
	local v = Instance.new("ObjectValue")
	v.Name = o:GetFullName()
	v.Value = o
	v:SetAttribute("OrigParentPath", o.Parent:GetFullName())
	v.Parent = stash()
	o.Parent = v
end

local function undo()
	local f = WS:FindFirstChild("Town2_ParkingRoad")
	if f then f:Destroy() end
	local s = SS:FindFirstChild("Town2_ParkingRoadStash")
	local n = 0
	if s then
		for _, v in s:GetChildren() do
			local o = v.Value
			local path = v:GetAttribute("OrigParentPath")
			local par = game
			for seg in string.gmatch(path, "[^%.]+") do
				if par == game and seg == "Workspace" then par = WS else par = par and par:FindFirstChild(seg) end
			end
			if o and par then o.Parent = par; n += 1 end
		end
		s:Destroy()
	end
	log("되돌림 " .. n)
end

-- ── 도형 도우미 ─────────────────────────────────────────────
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
	local p = tmpl:Clone()
	for _, ch in p:GetChildren() do ch:Destroy() end
	p.Name = name
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Parent = parent
	return p
end

-- 수평 삼각형 판 (웨지 2개). a,b,c = Vector2 (x,z)
local function tri(tmpl, name, a2, b2, c2, y0, y1, parent)
	local ym, th = (y0 + y1) / 2, y1 - y0
	local a, b, c = Vector3.new(a2.X, ym, a2.Y), Vector3.new(b2.X, ym, b2.Y), Vector3.new(c2.X, ym, c2.Y)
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
	for k, e in {{l1, (a + b) / 2, right, back}, {l2, (a + c) / 2, -right, -back}} do
		if e[1] > 0.01 then
			local w = Instance.new("WedgePart")
			copyLook(w, tmpl)
			w.Name = name
			w.Size = Vector3.new(th, h, e[1])
			w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4])
			w.Parent = parent
		end
	end
end

local function arcPts(c, r, a0, a1, n)
	local t = {}
	for i = 0, n do
		local a = math.rad(a0 + (a1 - a0) * i / n)
		table.insert(t, Vector2.new(c.X + r * math.cos(a), c.Y + r * math.sin(a)))
	end
	return t
end

local function fan(tmpl, name, apex, pts, y0, y1, parent)
	for i = 1, #pts - 1 do tri(tmpl, name, apex, pts[i], pts[i + 1], y0, y1, parent) end
end

-- 연석 호: 반지름 rIn..rOut, 각 a0..a1 (도), n 조각
local function curbArc(tmpl, name, c, rIn, rOut, a0, a1, n, parent)
	local d = math.rad((a1 - a0) / n)
	for i = 0, n - 1 do
		local m = math.rad(a0) + d * (i + 0.5)
		local rm = (rIn + rOut) / 2
		local pos = Vector3.new(c.X + rm * math.cos(m), (CY0 + CY1) / 2, c.Y + rm * math.sin(m))
		local tx, tz = -math.sin(m), math.cos(m)
		local len = 2 * rOut * math.sin(math.abs(d) / 2) + 0.04
		local p = tmpl:Clone()
		for _, ch in p:GetChildren() do ch:Destroy() end
		p.Name = name
		p.Size = Vector3.new(rOut - rIn, CY1 - CY0, len)
		p.CFrame = CFrame.new(pos) * CFrame.Angles(0, math.atan2(tx, tz), 0)
		p.Parent = parent
	end
end

-- 보도 턱 낮춤 경사 (x 방향): 높은 쪽 xHigh (보도 25.1) → 낮은 쪽 xLow (Y_LOWC)
local function rampX(tmpl, xHigh, xLow, z0, z1, parent)
	box(tmpl, "보도 턱 낮춤 밑", math.min(xHigh, xLow), math.max(xHigh, xLow), 24.5, Y_LOWC, z0, z1, parent)
	local w = Instance.new("WedgePart")
	copyLook(w, tmpl)
	w.Name = "보도 턱 낮춤"
	w.Size = Vector3.new(z1 - z0, Y_WALK - Y_LOWC, math.abs(xHigh - xLow))
	-- 웨지는 로컬 +Z 쪽이 높음 → 높은 쪽이 xHigh 를 향하게
	local yaw = (xHigh < xLow) and -math.pi / 2 or math.pi / 2
	w.CFrame = CFrame.new((xHigh + xLow) / 2, (Y_WALK + Y_LOWC) / 2, (z0 + z1) / 2) * CFrame.Angles(0, yaw, 0)
	w.Parent = parent
end

-- ── 원본 찾기 ─────────────────────────────────────────────
local function findPart(name, cx, cz, tol)
	for _, c in ROAD:GetChildren() do
		if c.Name == name and math.abs(c.Position.X - cx) < (tol or 0.5) and math.abs(c.Position.Z - cz) < 0.2 then return c end
	end
end

local function bb(o)
	if o:IsA("Model") then local cf, s = o:GetBoundingBox(); return cf.Position, s end
	if o:IsA("BasePart") then return o.Position, o.Size end
end

-- 칠 판 모음: 노랑 / 흰 (SurfaceAppearance.Color)
local function paintPools()
	local yel, wht, crs = {}, {}, {}
	for _, d in PROPS.RoadPaint:GetDescendants() do
		if d:IsA("BasePart") then
			local sa = d:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				if d.Name:match("^RP_Mid_") and d.Size.Z > 11.5 and d.Size.Z < 12.5 then
					if sa.Color.B < 0.4 then table.insert(yel, d) else table.insert(wht, d) end
				elseif d.Name:match("^RP_Cross_") then
					table.insert(crs, d)
				end
			end
			if #yel > 40 and #wht > 40 and #crs > 30 then break end
		end
	end
	return yel, wht, crs
end

local function build()
	undo()
	local root = Instance.new("Folder"); root.Name = "Town2_ParkingRoad"
	local fR = Instance.new("Folder"); fR.Name = "Road"; fR.Parent = root
	local fP = Instance.new("Folder"); fP.Name = "Paint"; fP.Parent = root
	local fD = Instance.new("Folder"); fD.Name = "Dress"; fD.Parent = root

	local tAsph = ROAD:FindFirstChild("L1 앞길 차도_1")
	local tWalk
	for _, c in ROAD:GetChildren() do
		if c.Name == "L1 앞길 보도" and math.abs(c.Position.Z + 1560.5) < 0.1 and c.Position.X > 0 then tWalk = c end
	end
	local curbW = findPart("L1 앞길 연석", 704.3, -1552.5)   -- 690.65..717.95
	local curbE1 = findPart("L1 앞길 연석", 731.9, -1552.5)  -- 722.45..741.35
	local curbE2 = findPart("L1 앞길 연석", 752.2, -1552.5)  -- 743.3..761.1
	local median
	for _, c in ROAD:GetChildren() do
		if c.Name == "분리대" and c.Size.X > 600 and math.abs(c.Position.Z + 1536) < 0.2 then median = c end
	end
	assert(tAsph and tWalk and curbW and curbE1 and curbE2 and median, "원본 파트 없음")
	local tCurb = curbW
	local rnd = Random.new(1758)

	-- 1) 차도 (24.5..24.6)
	local y0, y1 = Y_ROAD - 0.1, Y_ROAD
	box(tAsph, "주차 진입로 차도", AX0, AX1, y0, y1, FZ1, ZE, fR)
	box(tAsph, "주차 앞마당 차도", FX0, AX1, y0, y1, FZ0, IS.z0, fR)
	box(tAsph, "주차 앞마당 차도", FX0, AX1, y0, y1, IS.z1, FZ1, fR)
	box(tAsph, "주차 앞마당 차도", FX0, IS.x0, y0, y1, IS.z0, IS.z1, fR)
	box(tAsph, "주차 앞마당 차도", IS.x1, AX1, y0, y1, IS.z0, IS.z1, fR)
	-- 모서리 채움 (삼각형 부채꼴)
	fan(tAsph, "교차로 모서리 차도", Vector2.new(AX0, ZE), arcPts(CW, R, 0, 90, 10), y0, y1, fR)
	fan(tAsph, "교차로 모서리 차도", Vector2.new(AX1, ZE), arcPts(CE, R, 90, 180, 10), y0, y1, fR)
	fan(tAsph, "앞마당 모서리 차도", Vector2.new(AX0, FZ1), arcPts(CN, RN, -90, 0, 6), y0, y1, fR)

	-- 2) 연석
	curbArc(tCurb, "교차로 모서리 연석", CW, R - 1, R, 0, 90, 10, fR)
	curbArc(tCurb, "교차로 모서리 연석", CE, R - 1, R, 90, 180, 10, fR)
	curbArc(tCurb, "앞마당 모서리 연석", CN, RN - 1, RN, -90, 0, 6, fR)
	-- 진입로 서쪽 (턱 낮춤 자리는 낮춤)
	box(tCurb, "주차 진입로 연석", AX0 - 1, AX0, CY0, CY1, ZC1, ZT, fR)
	box(tCurb, "주차 진입로 낮춘 연석", AX0 - 1, AX0, CY0, Y_LOWC, ZC0, ZC1, fR)
	box(tCurb, "주차 진입로 연석", AX0 - 1, AX0, CY0, CY1, CN.Y, ZC0, fR)
	-- 진입로 동쪽 (앞마당 북쪽 끝까지)
	box(tCurb, "주차 진입로 연석", AX1, AX1 + 1, CY0, CY1, ZC1, ZT, fR)
	box(tCurb, "주차 진입로 낮춘 연석", AX1, AX1 + 1, CY0, Y_LOWC, ZC0, ZC1, fR)
	box(tCurb, "주차 진입로 연석", AX1, AX1 + 1, CY0, CY1, FZ0 - 1, ZC0, fR)
	-- 앞마당 남쪽 (잔해 띠 쪽) · 북쪽
	box(tCurb, "주차 앞마당 연석", FX0, CN.X, CY0, CY1, FZ1, FZ1 + 1, fR)
	box(tCurb, "주차 앞마당 연석", FX0, AX1, CY0, CY1, FZ0 - 1, FZ0, fR)
	-- L1 북쪽 연석: 서쪽 690.65..717.95 → 없앰 (호가 690.65 에서 시작), 동쪽 두 토막 → 745.35..761.1
	local e2x1 = curbE2.Position.X + curbE2.Size.X / 2
	box(tCurb, "L1 앞길 연석", CE.X, e2x1, CY0, CY1, -1553, -1552, fR)

	-- 3) 보도 (Pavement + Town2_Sidewalk, 24.5..25.1)
	local wy0 = 24.5
	local ox0 = tWalk.Position.X - tWalk.Size.X / 2
	local ox1 = tWalk.Position.X + tWalk.Size.X / 2
	box(tWalk, "L1 앞길 보도", ox0, CW.X, wy0, Y_WALK, -1568, -1553, fR)
	box(tWalk, "L1 앞길 보도", CE.X, ox1, wy0, Y_WALK, -1568, -1553, fR)
	-- 모서리 안쪽 (반지름 R−1 부채꼴)
	fan(tWalk, "교차로 모서리 보도", CW, arcPts(CW, R - 1, 0, 90, 10), wy0, Y_WALK, fR)
	fan(tWalk, "교차로 모서리 보도", CE, arcPts(CE, R - 1, 90, 180, 10), wy0, Y_WALK, fR)
	fan(tWalk, "앞마당 모서리 보도", CN, arcPts(CN, RN - 1, -90, 0, 6), wy0, Y_WALK, fR)
	-- 서쪽
	box(tWalk, "주차 진입로 보도", CW.X, SWX1, wy0, Y_WALK, ZC1, ZT, fR)
	box(tWalk, "주차 진입로 보도", CW.X, SWX1 - RW, wy0, Y_WALK, -1568, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SWX0, SWX1 - RW, wy0, Y_WALK, ZC0, -1568, fR)
	rampX(tWalk, SWX1 - RW, SWX1, ZC0, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SWX0, SWX1, wy0, Y_WALK, CN.Y, ZC0, fR)
	box(tWalk, "주차 진입로 보도", SWX0, CN.X, wy0, Y_WALK, FZ1 + 1, CN.Y, fR)
	-- 동쪽
	box(tWalk, "주차 진입로 보도", SEX0, CE.X, wy0, Y_WALK, ZC1, ZT, fR)
	box(tWalk, "주차 진입로 보도", SEX0 + RW, CE.X, wy0, Y_WALK, -1568, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SEX0 + RW, SEX1, wy0, Y_WALK, ZC0, -1568, fR)
	rampX(tWalk, SEX0 + RW, SEX0, ZC0, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SEX0, SEX1, wy0, Y_WALK, FZ0 - 1, ZC0, fR)
	-- 점자 블록 (턱 낮춤 위 끝, 노랑)
	for _, xr in {{SWX1 - RW - 0.8, SWX1 - RW}, {SEX0 + RW, SEX0 + RW + 0.8}} do
		local p = box(tWalk, "점자 블록", xr[1], xr[2], Y_WALK, Y_WALK + 0.04, ZC0 + 0.5, ZC1 - 0.5, fR)
		p.Material = Enum.Material.Plastic; p.MaterialVariant = ""; p.Color = Color3.fromRGB(184, 150, 58)
		p.CanCollide = false
	end

	-- 4) 중앙분리대 틈 (둥근 머리)
	local mx0 = median.Position.X - median.Size.X / 2
	local mx1 = median.Position.X + median.Size.X / 2
	local my0 = median.Position.Y - median.Size.Y / 2
	local my1 = median.Position.Y + median.Size.Y / 2
	local mz0 = median.Position.Z - median.Size.Z / 2
	local mz1 = median.Position.Z + median.Size.Z / 2
	box(median, "분리대", mx0, MED0, my0, my1, mz0, mz1, fR)
	box(median, "분리대", MED1, mx1, my0, my1, mz0, mz1, fR)
	for _, x in {MED0, MED1} do
		local c = median:Clone()
		for _, ch in c:GetChildren() do ch:Destroy() end
		c.Name = "분리대 머리"
		c.Shape = Enum.PartType.Cylinder
		c.Size = Vector3.new(my1 - my0, mz1 - mz0, mz1 - mz0)
		c.CFrame = CFrame.new(x, (my0 + my1) / 2, median.Position.Z) * CFrame.Angles(0, 0, math.rad(90))
		c.Parent = fR
	end

	-- 5) 칠
	local yel, wht, crs = paintPools()
	log(string.format("칠 원본 노랑 %d 흰 %d 횡단 %d", #yel, #wht, #crs))
	local nP = 0
	local function tile(pool, name, cx, cz, yaw, len, wid)
		local s = pool[rnd:NextInteger(1, #pool)]
		local c = s:Clone()
		c.Name = name
		c.Size = Vector3.new(wid or s.Size.X, s.Size.Y, len or s.Size.Z)
		local flip = rnd:NextNumber() < 0.5 and math.pi or 0
		c.CFrame = CFrame.new(cx, PAINT_Y, cz) * CFrame.Angles(0, yaw + flip, 0)
		c.Parent = fP
		nP += 1
		return c
	end
	-- 선: (x0,z0)→(x1,z1) 를 12 안팎 판으로 채움
	local function line(pool, name, x0, z0, x1, z1, gap)
		local dx, dz = x1 - x0, z1 - z0
		local L = math.sqrt(dx * dx + dz * dz)
		local n = math.max(1, math.ceil(L / 12))
		local seg = L / n
		local yaw = math.atan2(dx, dz)
		for i = 0, n - 1 do
			local t = (i + 0.5) / n
			tile(pool, name, x0 + dx * t, z0 + dz * t, yaw, seg - (gap or 0.15))
		end
	end
	local ZSTOP = ZC0 - 1.8           -- 정지선 가운데 (−1577)
	local ZLINE0 = ZC0 - 2.6          -- 가운데 선 시작 (정지선 뒤)
	line(yel, "RP_가운데선", CXL - 0.7, ZLINE0, CXL - 0.7, CN.Y)
	line(yel, "RP_가운데선", CXL + 0.7, ZLINE0, CXL + 0.7, CN.Y)
	line(wht, "RP_가장자리선", AX0 + 2, ZLINE0, AX0 + 2, CN.Y + 2)
	line(wht, "RP_가장자리선", AX1 - 2, ZLINE0, AX1 - 2, CN.Y)
	-- 정지선 (나가는 차로 = 서쪽 차로, 폭 1.6)
	tile(crs, "RP_정지선", (AX0 + 0.6 + CXL - 1.2) / 2, ZSTOP, math.pi / 2, (CXL - 1.2) - (AX0 + 0.6), 1.6)
	-- 횡단보도 7줄 (2.5 × 9.2, 4 간격)
	for k = -3, 3 do
		tile(crs, "RP_횡단보도", CXL + 4 * k, (ZC0 + ZC1) / 2, 0, ZC1 - ZC0, nil)
	end
	-- 앞마당: 요금소 섬 끝에서 들어옴/나감 가르는 선
	line(wht, "RP_앞마당선", IS.x1 + 0.6, (IS.z0 + IS.z1) / 2, AX0 + 4, (IS.z0 + IS.z1) / 2)
	-- 6b) 건물 입구 문턱 (사용자 "건물 들어가는 차도도 건물 옆에서 뚝 끊겨 있어")
	--  앞마당 차도 24.6 ↔ 지상층 바닥 25.0 (충돌 '바닥 1층') 0.4 턱 + 아스팔트가 건물 면에서 끝남
	--  → 콘크리트 문턱 경사 x 671→668 (24.6→25.0), 그 앞 트렌치 배수구 덮개, 들어옴/나감 가름 선을 건물 안까지
	local SLOPE = math.atan2(Y_FLOOR - Y_ROAD, TX1 - FX0)
	local ap = Instance.new("WedgePart")
	copyLook(ap, tCurb)
	ap.Name = "입구 문턱 경사"
	ap.Color = Color3.fromRGB(104, 101, 95)   -- 연석 색은 안 바닥보다 너무 밝아 따로 떠 보임 → 안 바닥 쪽으로 어둡게
	ap.Size = Vector3.new(TZ1 - TZ0, Y_FLOOR - Y_ROAD, TX1 - FX0)
	-- 웨지는 로컬 +Z 쪽이 높음 → 높은 쪽이 건물 면(x 668)을 향하게
	ap.CFrame = CFrame.new((FX0 + TX1) / 2, (Y_ROAD + Y_FLOOR) / 2, (TZ0 + TZ1) / 2) * CFrame.Angles(0, -math.pi / 2, 0)
	ap.Parent = fR
	-- 트렌치 배수구 (x 671.15..672.05, 요금소 섬 자리는 건너뜀): 검은 홈 + 가로 쇠살 + 양쪽 테
	local GX0, GX1 = TX1 + 0.15, TX1 + 1.05
	local nG = 0
	local function gpart(name, x0, x1, ya, yb, z0, z1, mat, col)
		local p = Instance.new("Part")
		p.Anchored = true; p.CanCollide = false; p.CastShadow = false
		p.Material = mat; p.Color = col
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Name = name
		p.Size = Vector3.new(x1 - x0, yb - ya, z1 - z0)
		p.CFrame = CFrame.new((x0 + x1) / 2, (ya + yb) / 2, (z0 + z1) / 2)
		p.Parent = fD
		nG += 1
	end
	local grey, rust = Color3.fromRGB(22, 21, 20), Color3.fromRGB(78, 64, 52)
	for _, zr in {{TZ0 + 0.3, IS.z0 - 0.25}, {IS.z1 + 0.25, TZ1 - 0.3}} do
		gpart("입구 배수구 홈", GX0, GX1, Y_ROAD, Y_ROAD + 0.008, zr[1], zr[2], Enum.Material.SmoothPlastic, grey)
		for _, ex in {{GX0, GX0 + 0.1}, {GX1 - 0.1, GX1}} do
			gpart("입구 배수구 테", ex[1], ex[2], Y_ROAD, Y_ROAD + 0.04, zr[1], zr[2], Enum.Material.CorrodedMetal, rust)
		end
		local nb = math.floor((zr[2] - zr[1]) / 0.42)
		local st = (zr[2] - zr[1]) / nb
		for i = 0, nb - 1 do
			local zc = zr[1] + st * (i + 0.5)
			gpart("입구 배수구 살", GX0 + 0.1, GX1 - 0.1, Y_ROAD, Y_ROAD + 0.035, zc - 0.07, zc + 0.07, Enum.Material.CorrodedMetal, rust)
		end
	end
	-- 가름 선: 요금소 섬 서쪽 끝 → 문턱 경사 위(기울여) → 건물 안 x 652
	local zMid = (IS.z0 + IS.z1) / 2
	local s0 = wht[rnd:NextInteger(1, #wht)]
	local onSlope = s0:Clone()
	onSlope.Name = "RP_입구선"
	local slen = (TX1 - FX0) / math.cos(SLOPE)
	onSlope.Size = Vector3.new(s0.Size.X, s0.Size.Y, slen - 0.1)
	onSlope.CFrame = CFrame.new((FX0 + TX1) / 2, (Y_ROAD + Y_FLOOR) / 2 + 0.005, zMid) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(SLOPE, 0, 0)
	onSlope.Parent = fP; nP += 1
	local n = math.ceil((FX0 - 652) / 12)
	local seg = (FX0 - 652) / n
	for i = 0, n - 1 do
		local c = tile(wht, "RP_입구선", FX0 - seg * (i + 0.5), zMid, math.pi / 2, seg - 0.15)
		c.Position = Vector3.new(c.Position.X, Y_FLOOR + 0.005, c.Position.Z)
	end
	log(string.format("입구 문턱: 경사 1 · 배수구 파트 %d", nG))
	log("칠 판 " .. nP)

	-- 6) 꾸밈 (입구 띠를 치우기 전에 원본을 찾아 복제)
	local R90, RM90 = CFrame.Angles(0, math.rad(90), 0), CFrame.Angles(0, math.rad(-90), 0)
	local nD = 0
	local function find(kit, name, near)
		local f = PROPS:FindFirstChild(kit)
		for _, c in (f and f:GetChildren() or {}) do
			if c.Name == name then
				local p = c:GetPivot().Position
				if not near or (math.abs(p.X - near.X) < 1 and math.abs(p.Z - near.Z) < 1) then return c end
			end
		end
	end
	local function place(kit, name, srcRef, dstCF, near)
		local s = find(kit, name, near)
		if not s then log("원본 없음 " .. kit .. "." .. name); return end
		local c = s:Clone()
		c:PivotTo(dstCF * srcRef:Inverse() * s:GetPivot())
		c.Name = "PR_" .. name
		c.Parent = fD
		nD += 1
	end
	local function curbRef(sx) return CFrame.new(sx, 0, -1552.5) end
	local function W(z) return CFrame.new(AX0 - 0.5, 0, z) * R90 end
	local function E(z) return CFrame.new(AX1 + 0.5, 0, z) * RM90 end
	local function roadAt(x, z, deg) return CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(deg or 90), 0) end
	local function self(v) return CFrame.new(v.X, 0, v.Z) end
	-- 차도 안
	local pa = Vector3.new(722.4, 0, -1546.9)
	place("RoadDamage", "206_RD_Pothole_A", self(pa), roadAt(726, -1612, 90), pa)
	place("RoadDamage", "206_RD_Pothole_A", self(pa), roadAt(709, -1702, -90), pa)
	local pc = Vector3.new(682.0, 0, -1546.7)
	place("RoadDamage", "215_RD_Pothole_C", self(pc), roadAt(700, -1791, 0), pc)
	local g1 = Vector3.new(709.2, 0, -1546.2)
	place("RoadDamage4", "351_RD_ScanG_A", self(g1), roadAt(711, -1660, 90), g1)
	local g2 = Vector3.new(662.9, 0, -1546.8)
	place("RoadDamage4", "349_RD_ScanG_A", self(g2), roadAt(726, -1728, -90), g2)
	place("RoadDamage4", "349_RD_ScanG_A", self(g2), roadAt(684, -1764, 180), g2)
	local pm = Vector3.new(693.0, 0, -1548.8)
	place("Puddles11", "PD_Mid_A", self(pm), roadAt(709, -1740, 90), pm)
	-- 연석 옆
	local dr = Vector3.new(669.8, 0, -1551.2)
	place("RoadDamage2", "210_RD_Drain_C", curbRef(dr.X), W(-1640), dr)
	place("RoadDamage2", "210_RD_Drain_C", curbRef(dr.X), E(-1700), dr)
	local tb = Vector3.new(685.2, 0, -1550.5)
	place("Nature10", "RG_Tuft_B", curbRef(tb.X), W(-1598), tb)
	place("Nature10", "RG_Tuft_B", curbRef(tb.X), E(-1752), tb)
	place("Nature10", "RG_Tuft_B", curbRef(tb.X), E(-1640), tb)
	-- 보도 (L1 북쪽 보도의 금·잡초, 연석 선 기준)
	local sw = {
		{"SidewalkDamage5", "2877_SW_Crack_B", 713.1, -1556.0, -1585, "W"},
		{"SidewalkDamage5", "2890_SW_Crack_B", 673.1, -1556.0, -1661, "W"},
		{"SidewalkDamage5", "2880_SW_Crack_C", 709.1, -1558.0, -1623, "W"},
		{"SidewalkDamage5", "2889_SW_Miss_A", 695.1, -1556.0, -1707, "W"},
		{"SidewalkWeeds7", "3572_Weed_Line_A", 701.5, -1553.5, -1611, "W"},
		{"SidewalkWeeds7", "3572_Weed_Line_A", 701.5, -1553.5, -1683, "W"},
		{"SidewalkWeeds7", "3394_Weed_Grass_B", 706.1, -1554.9, -1648, "W"},
		{"SidewalkWeeds7", "3395_Weed_Dand_F", 706.1, -1557.0, -1700, "W"},
		{"SidewalkWeeds7", "3403_Weed_Dand_F", 696.1, -1557.1, -1741, "W"},
		{"SidewalkWeeds7", "3391_Weed_Line_A", 714.1, -1556.2, -1728, "W"},
		{"SidewalkDamage5", "2872_SW_Crack_B", 733.1, -1556.0, -1600, "E"},
		{"SidewalkDamage5", "2873_SW_Crack_D", 731.1, -1560.0, -1668, "E"},
		{"SidewalkDamage5", "2870_SW_Miss_C", 737.1, -1560.0, -1735, "E"},
		{"SidewalkWeeds7", "3572_Weed_Line_A", 701.5, -1553.5, -1625, "E"},
		{"SidewalkWeeds7", "3394_Weed_Grass_B", 706.1, -1554.9, -1712, "E"},
		{"SidewalkWeeds7", "3395_Weed_Dand_F", 706.1, -1557.0, -1775, "E"},
	}
	for _, e in sw do
		local s = find(e[1], e[2], Vector3.new(e[3], 0, e[4]))
		if s then
			local p = s:GetPivot().Position
			place(e[1], e[2], curbRef(p.X), e[6] == "W" and W(e[5]) or E(e[5]), Vector3.new(e[3], 0, e[4]))
		else log("원본 없음 " .. e[2]) end
	end
	-- 가로등: 서쪽 2, 동쪽 1 (L1 북쪽 StreetLamp, 팔이 길 쪽)
	local lampSrc, lampMove, signMove
	for _, c in PROPS.StreetFurniture:GetChildren() do
		local p = c:GetBoundingBox().Position
		if c.Name == "StreetLamp" and math.abs(p.X - 685.3) < 0.5 and math.abs(p.Z + 1551.9) < 0.5 then lampSrc = c end
		if c.Name == "StreetLamp" and math.abs(p.X - 741.2) < 0.5 and math.abs(p.Z + 1551.9) < 0.5 then lampMove = c end
		if c.Name == "Sign_NoPark_Hang" and math.abs(p.X - 735.9) < 1.5 and math.abs(p.Z + 1554.3) < 1.5 then signMove = c end
	end
	if lampSrc then
		for _, e in {{W, -1630}, {W, -1720}, {E, -1675}} do
			local c = lampSrc:Clone()
			c:PivotTo(e[1](e[2]) * curbRef(685.3):Inverse() * lampSrc:GetPivot())
			c.Name = "PR_StreetLamp"; c.Parent = fD; nD += 1
		end
	else log("가로등 원본 없음") end
	-- 동쪽 모서리에 걸리는 L1 가로등·주차금지 표지는 동쪽으로 옮김 (원본은 보관)
	for _, e in {{lampMove, 755 - 741.2}, {signMove, 766 - 735.9}} do
		if e[1] then
			local c = e[1]:Clone()
			c:PivotTo(CFrame.new(e[2], 0, 0) * e[1]:GetPivot())
			c.Name = "PR_" .. e[1].Name; c.Parent = fD; nD += 1
			stashObj(e[1])
		else log("옮길 원본 없음") end
	end

	-- 분리대 틈 앞 남쪽 차로로 튀어나온 폐차 047 → 남쪽 보도 위에 차선과 나란히 (겹침 0 확인한 자리)
	local wk = PROPS.Wrecks:FindFirstChild("047_Wreck_Pickup_Rust_Red")
	if wk and math.abs(wk:GetPivot().X - 722.8) < 1 then
		local c = wk:Clone()
		c:PivotTo(CFrame.new(722, wk:GetPivot().Y, -1511.5) * CFrame.Angles(0, math.rad(177), 0))
		c.Name = "PR_" .. wk.Name; c.Parent = fD; nD += 1
		stashObj(wk)
	else log("폐차 047 못 찾음") end

	-- 7) 치움: L1 원본 파트, 입구 띠의 꾸밈, 입구를 가로지르는 L1 가장자리 선
	stashObj(curbW); stashObj(curbE1); stashObj(curbE2); stashObj(tWalk); stashObj(median)
	local nS = 0
	local skip = {Wrecks = true, WrecksOverpass = true, RoadPaint = true}
	local sf = {}
	for _, kit in PROPS:GetChildren() do
		if not skip[kit.Name] and not kit.Name:match("^Overpass") then
			for _, c in kit:GetChildren() do
				local p, s = bb(c)
				local yMax = kit.Name == "StreetFurniture" and 40 or 27
				-- 연석 가의 풀·연석 파손은 L1 차도 쪽(−1549.5)까지 치움 (입구 차로 위)
				local zMax = (kit.Name:match("^Nature") or kit.Name:match("^Curb")) and -1549.5 or -1551.6
				if p and p.X > CW.X - 1.5 and p.X < CE.X + 1.5 and p.Z > -1568.5 and p.Z < zMax and p.Y < yMax and p.Y > 23.5 then
					if kit.Name == "StreetFurniture" then table.insert(sf, c.Name) end
					stashObj(c); nS += 1
				end
			end
		end
	end
	if #sf > 0 then log("치운 거리 시설: " .. table.concat(sf, ", ")) end
	-- 분리대 틈 자리 꾸밈
	for _, kit in PROPS:GetChildren() do
		if not skip[kit.Name] and not kit.Name:match("^Overpass") then
			for _, c in kit:GetChildren() do
				local p = bb(c)
				if p and p.X > MED0 - 3 and p.X < MED1 + 3 and p.Z > -1539.5 and p.Z < -1532.5 and p.Y > 24.9 and p.Y < 27 then
					stashObj(c); nS += 1
				end
			end
		end
	end
	local nT, nTr = 0, 0
	for _, d in PROPS.RoadPaint:GetDescendants() do
		if d:IsA("BasePart") and math.abs(d.Position.Z + 1550.5) < 0.3 and d.Position.Y < 26 then
			local half = math.max(d.Size.X, d.Size.Z) / 2
			local x0, x1 = d.Position.X - half, d.Position.X + half
			if x1 > CW.X + 0.3 and x0 < CE.X - 0.3 then
				-- 입구 밖으로 남는 부분은 잘라 다시 놓음
				for _, rg in {{x0, math.min(x1, CW.X - 0.3)}, {math.max(x0, CE.X + 0.3), x1}} do
					if rg[2] - rg[1] > 1.5 then
						local c = d:Clone()
						c.Size = Vector3.new(c.Size.X, c.Size.Y, rg[2] - rg[1])
						c.CFrame = CFrame.new((rg[1] + rg[2]) / 2, d.Position.Y, d.Position.Z) * CFrame.Angles(0, math.pi / 2, 0)
						c.Name = "PR_" .. d.Name; c.Parent = fP; nTr += 1
					end
				end
				stashObj(d); nT += 1
			end
		end
	end
	log(string.format("치움: 꾸밈 %d · L1 가장자리 선 %d (잘라 다시 %d)", nS, nT, nTr))

	root.Parent = WS

	-- 8) 지형: 길 밑 풀 → 흙 (높이는 안 바꿈)
	local reg = Region3.new(Vector3.new(FX0 - 4, 16, FZ0 - 4), Vector3.new(CE.X + 2, 28, -1556)):ExpandToGrid(4)
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Grass, Enum.Material.Ground)
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.LeafyGrass, Enum.Material.Ground)

	log(string.format("세움: 길 %d · 칠 %d · 꾸밈 %d · 보관 %d", #fR:GetChildren(), #fP:GetChildren(), nD, #stash():GetChildren()))
end

-- ── 검사 ─────────────────────────────────────────────
local function worldAABB(p)
	local cf, s = p.CFrame, p.Size / 2
	local r = cf - cf.Position
	local ex = Vector3.new(
		math.abs(r.XVector.X) * s.X + math.abs(r.YVector.X) * s.Y + math.abs(r.ZVector.X) * s.Z,
		math.abs(r.XVector.Y) * s.X + math.abs(r.YVector.Y) * s.Y + math.abs(r.ZVector.Y) * s.Z,
		math.abs(r.XVector.Z) * s.X + math.abs(r.YVector.Z) * s.Y + math.abs(r.ZVector.Z) * s.Z)
	return cf.Position - ex, cf.Position + ex
end

local function check()
	local root = WS:FindFirstChild("Town2_ParkingRoad")
	assert(root, "진입로 없음")
	-- (가) 겹침: 길 파트 × 다른 것 (CanQuery 와 상관없이 상자로, 회전 반영 AABB → 길 파트는 GetPartsInPart 로 정밀)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {root, WS.Terrain}
	local hits = {}
	for _, p in root.Road:GetChildren() do
		for _, q in WS:GetPartsInPart(p, op) do
			local fn = q:GetFullName():gsub("^Workspace%.", "")
			if not fn:find("^Town2_Blockout%.길%.L1 앞길") then
				local k = p.Name .. " × " .. fn
				hits[k] = (hits[k] or 0) + 1
			end
		end
	end
	local hl = {}
	for k, v in hits do table.insert(hl, k .. " ×" .. v) end
	table.sort(hl)
	log("겹침 " .. #hl .. (#hl > 0 and ("\n  " .. table.concat(hl, "\n  ", 1, math.min(#hl, 25))) or ""))

	-- 둘레 파트 모음 (CanQuery 꺼진 소품 포함)
	local near = {}
	for _, f in {PROPS, WS.Town2_Parking, root, WS.Town2_Blockout} do
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and q.Position.X > 600 and q.Position.X < 780 and q.Position.Z > -1810 and q.Position.Z < -1515 then
				local a, b = worldAABB(q)
				table.insert(near, {q, a, b})
			end
		end
	end
	-- (나) 차 지나감: 차 상자 11 × 4 × 26 (바닥 25.0 → 연석 25.2 는 걸림, 칠·포트홀은 안 걸림)
	local function sweep(label, cx, cz, sx, sz)
		local a = Vector3.new(cx - sx / 2, 25.0, cz - sz / 2)
		local b = Vector3.new(cx + sx / 2, 29.0, cz + sz / 2)
		local got = {}
		for _, e in near do
			local q, qa, qb = e[1], e[2], e[3]
			if q.CanCollide or q.Transparency < 1 then
				if qb.X > a.X + 0.05 and qa.X < b.X - 0.05 and qb.Y > a.Y + 0.05 and qa.Y < b.Y - 0.05 and qb.Z > a.Z + 0.05 and qa.Z < b.Z - 0.05 then
					got[q:GetFullName():gsub("^Workspace%.", ""):sub(1, 70)] = true
				end
			end
		end
		local l = {}
		for k in got do table.insert(l, k) end
		return l
	end
	local blocked = {}
	local nb = 0
	for _, lane in {{"서쪽(나감)", AX0 + 2 + 6.5}, {"동쪽(들어옴)", AX1 - 2 - 6.5}} do
		for z = -1548, -1745, -4 do
			local l = sweep(lane[1], lane[2], z, 11, 26)
			nb += 1
			if #l > 0 then table.insert(blocked, string.format("%s z%.0f: %s", lane[1], z, table.concat(l, ", "))) end
		end
	end
	-- 앞마당 (가로로 선 차)
	for _, z in {-1767.5, -1789} do
		for x = 690, 720, 5 do
			local l = sweep("앞마당", x, z, 26, 11)
			nb += 1
			if #l > 0 then table.insert(blocked, string.format("앞마당 x%.0f z%.1f: %s", x, z, table.concat(l, ", "))) end
		end
	end
	-- L1 → 분리대 틈 (좌회전 자리)
	for x = MED0 + 9, MED1 - 9, 4 do
		local l = sweep("분리대 틈", x, -1536, 11, 26)
		nb += 1
		if #l > 0 then table.insert(blocked, string.format("분리대 틈 x%.0f: %s", x, table.concat(l, ", "))) end
	end
	-- 건물 입구 (문턱 경사를 걸쳐 선 차, 기둥·경사로 바깥벽 사이 z −1787..−1767)
	-- (x 655 보다 동쪽은 요금소: 나감 차로는 차단기가 내려가 있고 들어옴 차로엔 넘어진 차단기 팔 — 건물 설계 그대로)
	for _, z in {-1782.5, -1778, -1774.5} do
		for x = 640, 655, 3 do
			local l = sweep("입구", x, z, 26, 11)
			nb += 1
			if #l > 0 then table.insert(blocked, string.format("입구 x%.0f z%.1f: %s", x, z, table.concat(l, ", "))) end
		end
	end
	log(string.format("차 상자 막힘 %d / %d", #blocked, nb) .. (#blocked > 0 and ("\n  " .. table.concat(blocked, "\n  ", 1, math.min(#blocked, 25))) or ""))

	-- (다) 높이 이어짐: 길·L1 차도만 맞힘, 입구 둘레 격자
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	local inc = {root.Road}
	for _, c in ROAD:GetChildren() do if c.Name:find("L1 앞길 차도") then table.insert(inc, c) end end
	rp.FilterDescendantsInstances = inc
	local bad, pts, ymin, ymax = 0, 0, 99, -99
	for x = AX0 + 0.5, AX1 - 0.5, 1 do
		for z = -1525, -1600, -1 do
			local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rp)
			pts += 1
			local y = h and h.Position.Y or -1
			-- 차도 띠 (L1 남쪽 차로 ~ 진입로) 에서는 24.6 이어야 함 (분리대 자리 빼고)
			local inMed = z > -1539 and z < -1533 and (x < MED0 or x > MED1)
			if not inMed then
				ymin = math.min(ymin, y); ymax = math.max(ymax, y)
				if math.abs(y - Y_ROAD) > 0.05 then bad += 1 end
			end
		end
	end
	log(string.format("높이 이어짐: 어긋남 %d / %d점 (최저 %.2f 최고 %.2f)", bad, pts, ymin, ymax))

	-- (다-2) 입구 턱: 앞마당 → 건물 안, 0.25 간격 윗면 높이에서 이웃 점 차이 최대 (차도·문턱·건물 충돌만)
	local rpE = RaycastParams.new()
	rpE.FilterType = Enum.RaycastFilterType.Include
	local incE = {root.Road}
	for _, c in WS.Town2_Parking.Collision:GetChildren() do
		if c.Name:match("^바닥") or c.Name:match("^경사로 1층") then table.insert(incE, c) end
	end
	rpE.FilterDescendantsInstances = incE
	for _, z in {-1786, -1783, -1777.6, -1772, -1768.5} do
		local prev, worst, wx, y0e, y1e = nil, 0, 0, nil, nil
		for x = 680, 648, -0.25 do
			local h = WS:Raycast(Vector3.new(x, 33, z), Vector3.new(0, -12, 0), rpE)
			local y = h and h.Position.Y or -1
			if x > IS.x0 - 0.1 and x <= IS.x1 and z > IS.z0 and z < IS.z1 then y = nil end -- 요금소 섬 자리
			if y then
				y0e = y0e or y; y1e = y
				if prev and math.abs(y - prev) > worst then worst = math.abs(y - prev); wx = x end
				prev = y
			else prev = nil end
		end
		log(string.format("입구 턱 z%.1f: 최대 단차 %.3f (x %.2f), 앞마당 %.2f → 안 %.2f", z, worst, wx, y0e or -1, y1e or -1))
	end

	-- (라) 뜬 꾸밈: 입구·진입로 차도 위 소품 중 바닥이 차도 + 0.2 보다 높은 것
	local fl = {}
	for _, kit in PROPS:GetChildren() do
		if kit.Name ~= "Wrecks" and kit.Name ~= "WrecksOverpass" and not kit.Name:match("^Overpass") then
			for _, c in kit:GetChildren() do
				local cf, s
				if c:IsA("Model") then cf, s = c:GetBoundingBox() elseif c:IsA("BasePart") then cf, s = c.CFrame, c.Size end
				if cf then
					local p = cf.Position
					if p.X > AX0 and p.X < AX1 and p.Z > FZ1 and p.Z < ZE - 0.2 and p.Y < 27 then
						local bottom = p.Y - s.Y / 2
						if bottom > Y_ROAD + 0.2 then table.insert(fl, string.format("%s.%s (%.0f,%.2f,%.0f)", kit.Name, c.Name, p.X, bottom, p.Z)) end
					end
				end
			end
		end
	end
	log("뜬 꾸밈 " .. #fl .. (#fl > 0 and (": " .. table.concat(fl, ", ")) or ""))

	-- (마) 지형 솟음
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = {WS.Terrain}
	local up, n2 = 0, 0
	local function scan(x0, x1, z0, z1, top)
		for x = x0 + 0.5, x1 - 0.5, 2 do
			for z = z0 + 0.5, z1 - 0.5, 2 do
				local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rpT)
				n2 += 1
				if h and h.Position.Y > top - 0.1 then up += 1 end
			end
		end
	end
	scan(AX0, AX1, FZ1, ZE, Y_ROAD)
	scan(FX0, AX1, FZ0, FZ1, Y_ROAD)
	scan(SWX0, SWX1, FZ1, -1568, Y_WALK)
	scan(SEX0, SEX1, FZ0, -1568, Y_WALK)
	scan(CW.X, CE.X, -1568, -1553, Y_WALK)
	log(string.format("지형 솟음 %d / %d점", up, n2))

	-- (바) 길찾기 (반지름 1.5, 점프 없음)
	local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false, WaypointSpacing = 4})
	for _, g in {
		{"L1 남쪽 차로→분리대 틈→주차 지상", Vector3.new(718, 27, -1526), Vector3.new(560, 27, -1777)},
		{"L1→주차 2층", Vector3.new(712, 27, -1545), Vector3.new(560, 39, -1777)},
		{"L1→앞마당", Vector3.new(712, 27, -1545), Vector3.new(720, 27, -1790)},
		{"앞마당→입구 안(들어옴)", Vector3.new(705, 27, -1784), Vector3.new(650, 27, -1784)},
		{"앞마당→입구 안(나감)", Vector3.new(705, 27, -1771), Vector3.new(650, 27, -1771)},
		{"서쪽 보도→횡단보도→동쪽 보도", Vector3.new(698, 27, -1600), Vector3.new(738, 27, -1600)},
		{"L1→경사로 1층 위", Vector3.new(712, 27, -1545), Vector3.new(655, 33, -1820)},
	} do
		local ok = pcall(function() path:ComputeAsync(g[2], g[3]) end)
		local wps = ok and path.Status == Enum.PathStatus.Success and path:GetWaypoints() or {}
		log(string.format("길찾기 %s: %s (점 %d)", g[1], ok and path.Status.Name or "오류", #wps))
	end
end

if STAGE == 0 then undo()
elseif STAGE == 1 then build()
elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
