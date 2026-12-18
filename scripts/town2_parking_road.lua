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
local FZ1 = -1758.5                    -- 앞마당 남쪽 끝 z (북쪽 끝은 FZN)
local FZN = -1870                     -- 앞마당 북쪽 끝 (건물 북쪽 면과 같은 줄) — 입구·출구 나눔 ③ 으로 넓힘
-- 요금소 섬 두 개 (parking_layout.py ISL·ISL_IN, 메시·충돌은 주차 빌딩 쪽) — 차도는 자리만 비움
local ISL = {x0 = 674, x1 = 692, z0 = -1788, z1 = -1784.4}      -- 출구 섬 (나감 차로 z −1784.4..−1767)
local ISL_IN = {x0 = 674, x1 = 692, z0 = -1851.6, z1 = -1848}   -- 입구 섬 (들어옴 차로 z −1867..−1851.6)
local ISLS = {ISL, ISL_IN}
-- 가운데 연석 화단 섬: 두 틈 사이 경사로 바깥벽(x 667..668, z −1848..−1788) 앞 빈 자리
-- 2026-12-19 사용자 "주차 앞마당 차도는 입구랑 사이즈가 안 맞아": 차로를 건물 틈에 딱 맞춤
--   들어옴 차로 z −1867..−1848 (북쪽 틈 19) · 나감 차로 −1788..−1767 (남쪽 틈 21), 그 사이 막힌 벽 앞은 전부 화단
--   북쪽 끝 −1870 → −1867 (+ 연석·보도 띠), 남쪽 −1758.5 → −1767 (건물 남쪽 면 앞은 보도), 두 모서리 곡선
local PL = {x0 = 668.15, x1 = 710, z0 = -1847.9, z1 = -1788.1, r = 3}   -- x0: 건물 벽 낡음 조각(ParkingWear_wearf)이 0.1 안쪽까지 나옴. 섬(z −1851.6..−1848 / −1788..−1784.4) 과 0.1 띄움
local NZ = -1867                      -- 앞마당 차도 북쪽 끝 (입구 틈 북쪽 면)
local FZS = -1767                     -- 앞마당 나감 차로 남쪽 끝 (출구 틈 남쪽 면)
--   들어옴 차로는 요금소 섬 구간(x ..692)만 틈 폭 19, 그 동쪽은 S자(반지름 8 두 호)로 −1870 까지 넓힘 — 진입로에서 올라와 왼쪽으로 도는 차 (차 상자 13.4×27) 자리
local NZW = -1870                     -- 넓힌 북쪽 끝 (건물 북쪽 면 줄)
local SX0, SR = 692, 8                -- S자 시작 x · 반지름
local SA = math.acos(1 - (NZ - NZW) / (2 * SR))            -- 한 호의 각 (35.7°)
local SC1 = Vector2.new(SX0, NZ - SR)                      -- 첫 호 가운데 (보도 쪽) (692, −1875)
local SC2 = Vector2.new(SX0 + 2 * SR * math.sin(SA), NZW + SR)   -- 둘째 호 가운데 (차도 쪽) (701.3, −1862)
local SX1 = SC2.X                     -- S자 끝 x
local RNE = 8                         -- 북동 모서리 (차도 쪽 볼록) 연석 면 반지름
local CNE = Vector2.new(AX1 - RNE, NZW + RNE)  -- (725, −1862)
local function northEdge(x)           -- 들어옴 차로 북쪽 연석 면 z
	if x <= SX0 then return NZ elseif x >= SX1 then return NZW end
	local xm = SX0 + SR * math.sin(SA)
	if x <= xm then return SC1.Y + math.sqrt(math.max(0, SR * SR - (x - SC1.X) ^ 2)) end
	return SC2.Y - math.sqrt(math.max(0, SR * SR - (x - SC2.X) ^ 2))
end
local RS2 = 6                         -- 남서 모서리 (보도 쪽 볼록) 연석 면 반지름
local CS = Vector2.new(AX0 - RS2, FZS + RS2)   -- (697, −1761)
local LANE_IN, LANE_OUT = -1859.3, -1775.7   -- 들어옴 / 나감 차로 가운데 z
-- (옛 RN·CN 앞마당 서북 모서리 (697, −1752.5) 는 남서 모서리 CS 로 바뀜)
local SWX0, SWX1 = 696, 702           -- 서쪽 보도 (사무실 잔해 띠 x ≤ 695.5)
local SEX0, SEX1 = 734, 740           -- 동쪽 보도
local MED0, MED1 = 698, 738           -- 중앙분리대 틈
local PAINT_Y = 24.605
local Y_FLOOR = 25.0                  -- 주차 지상층 바닥 (충돌 '바닥 1층' 윗면)
local TX1 = 671                       -- 입구 문턱 경사 동쪽 끝 (x 668 → 671)
local TZ0, TZ1 = -1788, -1767         -- 출구(남쪽 틈) 문턱 z (경사로 바깥벽 남쪽 끝 ~ 난간벽 안쪽 면) — 2026-12-19 −1766 → −1767 (틈과 같게)
local TNZ0, TNZ1 = -1867, -1848       -- 입구(북쪽 틈) 문턱 z (끝 기둥 ~ 경사로 바깥벽 북쪽 끝)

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
	local tr = SS:FindFirstChild("Town2_ParkingRoadTerrain")
	if tr then
		local c = tr:GetAttribute("Corner")
		WS.Terrain:PasteRegion(tr, Vector3int16.new(c.X, c.Y, c.Z), true)
		tr:Destroy()
		log("지형 되돌림")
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
	box(tAsph, "주차 진입로 차도", AX0, AX1, y0, y1, FZS, ZE, fR)
	-- 앞마당 (x 668..733, z −1870..−1758.5): 섬 둘·화단 자리만 비움 (옛 섬 구멍은 메움)
	--  섬 메시 옆면(노란 띠, 두께 없는 판)·건물 벽 메시와 딱 닿으면 정밀 충돌 조각이 부풀어 겹침으로 잡힘
	--  → 섬 둘레 0.1, 건물 면 0.02 띄움 (0.05 는 아직 잡혔음, 위에서 안 보임)
	local G = 0.1
	local XW = FX0 + 0.02
	local function yard(x0, x1, z0, z1) box(tAsph, "주차 앞마당 차도", x0, x1, y0, y1, z0, z1, fR) end
	yard(XW, SX1, NZ, CNE.Y); yard(SX1, CNE.X, NZW, CNE.Y); yard(XW, AX1, CNE.Y, ISL_IN.z0 - G)
	do -- S자 넓힘 (z −1867 줄 위쪽): (SX1, NZ) 에서 부채꼴
		local deg = math.deg(SA)
		local pts = arcPts(SC1, SR, 90, 90 - deg, 6)
		for _, q in arcPts(SC2, SR, -90 - deg, -90, 6) do table.insert(pts, q) end
		fan(tAsph, "앞마당 들어옴 넓힘 차도", Vector2.new(SX1, NZ), pts, y0, y1, fR)
	end
	fan(tAsph, "앞마당 북동 모서리 차도", CNE, arcPts(CNE, RNE, -90, 0, 8), y0, y1, fR)
	yard(XW, ISL_IN.x0 - G, ISL_IN.z0 - G, math.min(ISL_IN.z1 + G, PL.z0)); yard(ISL_IN.x1 + G, AX1, ISL_IN.z0 - G, ISL_IN.z1 + G)
	yard(XW, AX1, ISL_IN.z1 + G, PL.z0)
	yard(math.max(PL.x1, ISL_IN.x1 + G), AX1, ISL_IN.z1 + G, ISL.z0 - G)
	yard(XW, AX1, PL.z1, ISL.z0 - G)
	yard(XW, ISL.x0 - G, math.max(ISL.z0 - G, PL.z1), ISL.z1 + G); yard(ISL.x1 + G, AX1, ISL.z0 - G, ISL.z1 + G)
	yard(XW, AX0, ISL.z1 + G, FZS); yard(AX0, AX1, ISL.z1 + G, FZS)
	-- 화단 동쪽 둥근 모서리 바깥 차도
	local PCN = Vector2.new(PL.x1 - PL.r, PL.z0 + PL.r)   -- 북동 모서리 중심 (707, −1841)
	local PCS = Vector2.new(PL.x1 - PL.r, PL.z1 - PL.r)   -- 남동 모서리 중심 (707, −1795)
	fan(tAsph, "앞마당 화단 모서리 차도", Vector2.new(PL.x1, PL.z0), arcPts(PCN, PL.r, -90, 0, 6), y0, y1, fR)
	fan(tAsph, "앞마당 화단 모서리 차도", Vector2.new(PL.x1, PL.z1), arcPts(PCS, PL.r, 0, 90, 6), y0, y1, fR)
	-- 모서리 채움 (삼각형 부채꼴)
	fan(tAsph, "교차로 모서리 차도", Vector2.new(AX0, ZE), arcPts(CW, R, 0, 90, 10), y0, y1, fR)
	fan(tAsph, "교차로 모서리 차도", Vector2.new(AX1, ZE), arcPts(CE, R, 90, 180, 10), y0, y1, fR)
	fan(tAsph, "앞마당 남서 모서리 차도", Vector2.new(AX0, FZS), arcPts(CS, RS2, -90, 0, 6), y0, y1, fR)

	-- 2) 연석
	curbArc(tCurb, "교차로 모서리 연석", CW, R - 1, R, 0, 90, 10, fR)
	curbArc(tCurb, "교차로 모서리 연석", CE, R - 1, R, 90, 180, 10, fR)
	curbArc(tCurb, "앞마당 남서 모서리 연석", CS, RS2 - 1, RS2, -90, 0, 6, fR)
	curbArc(tCurb, "앞마당 북동 모서리 연석", CNE, RNE, RNE + 1, -90, 0, 8, fR)
	-- 진입로 서쪽 (턱 낮춤 자리는 낮춤)
	box(tCurb, "주차 진입로 연석", AX0 - 1, AX0, CY0, CY1, ZC1, ZT, fR)
	box(tCurb, "주차 진입로 낮춘 연석", AX0 - 1, AX0, CY0, Y_LOWC, ZC0, ZC1, fR)
	box(tCurb, "주차 진입로 연석", AX0 - 1, AX0, CY0, CY1, CS.Y, ZC0, fR)
	-- 진입로 동쪽 (앞마당 북쪽 끝까지)
	box(tCurb, "주차 진입로 연석", AX1, AX1 + 1, CY0, CY1, ZC1, ZT, fR)
	box(tCurb, "주차 진입로 낮춘 연석", AX1, AX1 + 1, CY0, Y_LOWC, ZC0, ZC1, fR)
	box(tCurb, "주차 진입로 연석", AX1, AX1 + 1, CY0, CY1, CNE.Y, ZC0, fR)
	-- 앞마당 남쪽 (잔해 띠 쪽) · 북쪽 (건물 북쪽 면 줄)
	box(tCurb, "주차 앞마당 연석", XW, CS.X, CY0, CY1, FZS, FZS + 1, fR)       -- 나감 차로 남쪽 (건물 남쪽 면 앞)
	box(tCurb, "주차 앞마당 연석", XW, SX0, CY0, CY1, NZ - 1, NZ, fR)          -- 들어옴 차로 북쪽 (요금소 구간)
	curbArc(tCurb, "앞마당 들어옴 넓힘 연석", SC1, SR - 1, SR, 90, 90 - math.deg(SA), 5, fR)
	curbArc(tCurb, "앞마당 들어옴 넓힘 연석", SC2, SR, SR + 1, -90 - math.deg(SA), -90, 5, fR)
	box(tCurb, "주차 앞마당 연석", SX1, CNE.X, CY0, CY1, NZW - 1, NZW, fR)
	-- 가운데 화단 섬 테두리 (벽 쪽은 없음, 동쪽 한 토막 깨져 빠짐)
	local fG = Instance.new("Folder"); fG.Name = "Planter"; fG.Parent = root
	local BRK0, BRK1 = -1816.2, -1814.4   -- 동쪽 테두리 빠진 자리
	box(tCurb, "화단 테두리", PL.x0, PCN.X, CY0, CY1, PL.z0, PL.z0 + 1, fG)
	box(tCurb, "화단 테두리", PL.x0, PCS.X, CY0, CY1, PL.z1 - 1, PL.z1, fG)
	box(tCurb, "화단 테두리", PL.x1 - 1, PL.x1, CY0, CY1, PCN.Y, BRK0, fG)
	box(tCurb, "화단 테두리", PL.x1 - 1, PL.x1, CY0, CY1, BRK1, PCS.Y, fG)
	curbArc(tCurb, "화단 테두리", PCN, PL.r - 1, PL.r, -90, 0, 6, fG)
	curbArc(tCurb, "화단 테두리", PCS, PL.r - 1, PL.r, 0, 90, 6, fG)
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
	fan(tWalk, "앞마당 남서 모서리 보도", CS, arcPts(CS, RS2 - 1, -90, 0, 6), wy0, Y_WALK, fR)
	fan(tWalk, "앞마당 북동 모서리 보도", Vector2.new(AX1 + 1, NZW - 1), arcPts(CNE, RNE + 1, -90, 0, 8), wy0, Y_WALK, fR)
	-- 서쪽
	box(tWalk, "주차 진입로 보도", CW.X, SWX1, wy0, Y_WALK, ZC1, ZT, fR)
	box(tWalk, "주차 진입로 보도", CW.X, SWX1 - RW, wy0, Y_WALK, -1568, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SWX0, SWX1 - RW, wy0, Y_WALK, ZC0, -1568, fR)
	rampX(tWalk, SWX1 - RW, SWX1, ZC0, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SWX0, SWX1, wy0, Y_WALK, CS.Y, ZC0, fR)
	box(tWalk, "주차 앞마당 보도", XW, SWX0, wy0, Y_WALK, FZS + 1, FZ1 + 1, fR)   -- 건물 남쪽 면 앞 (옛 앞마당 남쪽 차도 자리)
	box(tWalk, "주차 앞마당 보도", SWX0, CS.X, wy0, Y_WALK, FZS + 1, CS.Y, fR)
	-- 동쪽
	box(tWalk, "주차 진입로 보도", SEX0, CE.X, wy0, Y_WALK, ZC1, ZT, fR)
	box(tWalk, "주차 진입로 보도", SEX0 + RW, CE.X, wy0, Y_WALK, -1568, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SEX0 + RW, SEX1, wy0, Y_WALK, ZC0, -1568, fR)
	rampX(tWalk, SEX0 + RW, SEX0, ZC0, ZC1, fR)
	box(tWalk, "주차 진입로 보도", SEX0, SEX1, wy0, Y_WALK, NZW - 1, ZC0, fR)
	box(tWalk, "주차 앞마당 보도", XW, SX0, wy0, Y_WALK, NZW - 1, NZ - 1, fR)     -- 들어옴 차로 북쪽 띠 (−1871..−1868, 요금소 구간)
	do -- S자 연석 뒤 보도 (z −1871 까지)
		local deg = math.deg(SA)
		local pts = arcPts(SC1, SR - 1, 90, 90 - deg, 5)
		for _, q in arcPts(SC2, SR + 1, -90 - deg, -90, 5) do table.insert(pts, q) end
		fan(tWalk, "앞마당 들어옴 넓힘 보도", Vector2.new(SX0, NZW - 1), pts, wy0, Y_WALK, fR)
	end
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
	-- 가운데 노란 겹선은 앞마당 안 화단 남동 모서리 앞까지 = 들어옴(동)/나감(서) 가름 선
	-- (나가는 차는 남쪽 틈에서 나와 x 718 앞에서 서쪽 차로로 꺾고, 들어오는 차는 동쪽으로 내려가 화단 북쪽에서 서쪽 틈으로 → 안 엇갈림)
	local ZYEL = PL.z1 + 2                -- 노란 겹선 끝 (−1790)
	line(yel, "RP_가운데선", CXL - 0.7, ZLINE0, CXL - 0.7, ZYEL)
	line(yel, "RP_가운데선", CXL + 0.7, ZLINE0, CXL + 0.7, ZYEL)
	line(wht, "RP_가장자리선", AX0 + 2, ZLINE0, AX0 + 2, CS.Y)
	line(wht, "RP_가장자리선", AX1 - 2, ZLINE0, AX1 - 2, CNE.Y)
	-- 정지선 (나가는 차로 = 서쪽 차로, 폭 1.6)
	tile(crs, "RP_정지선", (AX0 + 0.6 + CXL - 1.2) / 2, ZSTOP, math.pi / 2, (CXL - 1.2) - (AX0 + 0.6), 1.6)
	-- 횡단보도 7줄 (2.5 × 9.2, 4 간격)
	for k = -3, 3 do
		tile(crs, "RP_횡단보도", CXL + 4 * k, (ZC0 + ZC1) / 2, 0, ZC1 - ZC0, nil)
	end
	-- 화살표·요금소 정지선 판은 진한 RP_Cross_B 만 (다른 횡단 판은 많이 닳아 끊기거나 짧게 보였음)
	local arw = {}
	for _, c in crs do if c.Name:find("Cross_B") then table.insert(arw, c) end end
	if #arw == 0 then arw = crs end
	-- 요금소 정지선: 들어옴 = 입구 차단기(x 674.6..675.6) 앞, 나감 = 출구 차단기(x 690.4..691.4) 앞, 차로를 가로질러 폭 1.2
	tile(arw, "RP_요금소 정지선", 677.2, (-1867 + ISL_IN.z0) / 2, 0, (ISL_IN.z0 - 0.5) - (-1867 + 0.4), 1.2)
	tile(arw, "RP_요금소 정지선", 688.6, (ISL.z1 + -1767) / 2, 0, (-1767 - 0.4) - (ISL.z1 + 0.5), 1.2)
	-- 방향 화살표 (횡단보도 칠 판 세 조각: 몸통 + 머리 두 획 — 차선 판은 닳은 점선 결이라 몸통이 끊겨 보였음). yaw = 가는 쪽 (sin, cos)
	local function arrow(cx, cz, yaw)
		local d = Vector2.new(math.sin(yaw), math.cos(yaw))
		local c = tile(arw, "RP_화살표", cx - d.X * 0.4, cz - d.Y * 0.4, yaw, 8.4, 0.9)
		local tip = Vector2.new(cx + d.X * 4.0, cz + d.Y * 4.0)
		for _, sg in {1, -1} do
			local a = yaw + math.pi + sg * 0.62
			local e = Vector2.new(math.sin(a), math.cos(a))
			local h = tile(arw, "RP_화살표", tip.X + e.X * 1.55, tip.Y + e.Y * 1.55, a, 3.5, 0.9)
			h.Position += Vector3.new(0, 0.002 * (sg + 2), 0)
		end
	end
	arrow(724.5, -1680, math.pi)                 -- 진입로 들어옴 (−z)
	arrow(710.5, -1688, 0)                       -- 진입로 나감 (+z)
	arrow(723.5, -1828, math.pi)                 -- 앞마당 들어옴: 화단 동쪽으로 내려감
	arrow(704, LANE_IN, -math.pi / 2)            -- 입구 차로: 서쪽 틈으로
	arrow(700, LANE_OUT, math.pi / 2)            -- 출구 차로: 동쪽으로 나옴
	arrow(710.5, -1764, 0)                       -- 나와서 진입로 서쪽 차로로
	-- 6b) 건물 입구 문턱 두 곳 (사용자 "건물 들어가는 차도도 건물 옆에서 뚝 끊겨 있어")
	--  앞마당 차도 24.6 ↔ 지상층 바닥 25.0 (충돌 '바닥 1층') 0.4 턱 → 콘크리트 문턱 경사 x 671→668 (24.6→25.0) + 그 앞 트렌치 배수구
	--  남쪽 틈 = 출구 (z −1788..−1766, 그대로), 북쪽 틈 = 입구 (z −1867..−1848). 섬은 x 674 부터라 배수구(x 671.15..672.05)와 안 겹침 → 배수구는 끊김 없이 한 줄
	local SLOPE = math.atan2(Y_FLOOR - Y_ROAD, TX1 - FX0)
	for _, tz in {{TZ0, TZ1}, {TNZ0, TNZ1}} do
		local ap = Instance.new("WedgePart")
		copyLook(ap, tCurb)
		ap.Name = "입구 문턱 경사"
		ap.Color = Color3.fromRGB(104, 101, 95)   -- 연석 색은 안 바닥보다 너무 밝아 따로 떠 보임 → 안 바닥 쪽으로 어둡게
		ap.Size = Vector3.new(tz[2] - tz[1], Y_FLOOR - Y_ROAD, TX1 - XW)
		-- 웨지는 로컬 +Z 쪽이 높음 → 높은 쪽이 건물 면(x 668, 0.02 띄움)을 향하게
		ap.CFrame = CFrame.new((XW + TX1) / 2, (Y_ROAD + Y_FLOOR) / 2, (tz[1] + tz[2]) / 2) * CFrame.Angles(0, -math.pi / 2, 0)
		ap.Parent = fR
	end
	-- 트렌치 배수구 (x 671.15..672.05): 검은 홈 + 가로 쇠살 + 양쪽 테. 섬 자리와 겹치는 z 는 건너뜀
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
	local runs = {}
	for _, tz in {{TZ0 + 0.3, TZ1 - 0.3}, {TNZ0 + 0.3, TNZ1 - 0.3}} do
		local segs = {{tz[1], tz[2]}}
		for _, isl in ISLS do
			if isl.x0 < GX1 + 0.25 and isl.x1 > GX0 - 0.25 then
				local nxt = {}
				for _, sg in segs do
					if isl.z1 <= sg[1] or isl.z0 >= sg[2] then table.insert(nxt, sg)
					else
						table.insert(nxt, {sg[1], isl.z0 - 0.25}); table.insert(nxt, {isl.z1 + 0.25, sg[2]})
					end
				end
				segs = nxt
			end
		end
		for _, sg in segs do if sg[2] - sg[1] > 1 then table.insert(runs, sg) end end
	end
	for _, zr in runs do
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
	-- (옛 '들어옴/나감 가름 선' RP_입구선 · RP_앞마당선 은 틈이 둘로 나뉘어 없앰 — 건물 안은 주차 빌딩 메시 바닥 화살표·EXIT)
	log(string.format("입구 문턱: 경사 2 · 배수구 %d줄 파트 %d", #runs, nG))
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
	place("RoadDamage", "215_RD_Pothole_C", self(pc), roadAt(722, -1800, 0), pc)  -- 화단 자리(700, −1791)에서 옮김
	local g1 = Vector3.new(709.2, 0, -1546.2)
	place("RoadDamage4", "351_RD_ScanG_A", self(g1), roadAt(711, -1660, 90), g1)
	local g2 = Vector3.new(662.9, 0, -1546.8)
	place("RoadDamage4", "349_RD_ScanG_A", self(g2), roadAt(726, -1728, -90), g2)
	place("RoadDamage4", "349_RD_ScanG_A", self(g2), roadAt(724, -1776, 180), g2)   -- (684, −1764) 은 보도가 됨
	local pm = Vector3.new(693.0, 0, -1548.8)
	place("Puddles11", "PD_Mid_A", self(pm), roadAt(709, -1740, 90), pm)
	-- 앞마당 북쪽 연석 가 (연석 선 기준, L1 북쪽 연석과 같은 쪽: 차도가 +z)
	local tbN = Vector3.new(685.2, 0, -1550.5)
	for _, x in {680, 699, 716} do
		place("Nature10", "RG_Tuft_B", curbRef(tbN.X), CFrame.new(x, 0, northEdge(x) - 0.5), tbN)
	end
	-- 가운데 화단 섬: 흙 (GrandStairs '화단 흙' 결) + 맵 풀 Kit10 무더기 (어린 나무 없음), 깨진 테두리 토막·흘러나온 흙
	do
		local soilT = WS.Town2_GrandStairs["꾸밈"]:FindFirstChild("화단 흙")
		local brkT = WS.Town2_GrandStairs["꾸밈"]:FindFirstChild("화단 테두리 깨짐")
		local SY = 25.02   -- 흙 윗면 (테두리 25.2 보다 0.18 낮음)
		local fG = root.Planter
		box(soilT, "화단 흙", PL.x0, PCN.X, 24.5, SY, PL.z0 + 1, PL.z1 - 1, fG)
		box(soilT, "화단 흙", PCN.X, PL.x1 - 1, 24.5, SY, PCN.Y, PCS.Y, fG)
		fan(soilT, "화단 흙", PCN, arcPts(PCN, PL.r - 1, -90, 0, 6), 24.5, SY, fG)
		fan(soilT, "화단 흙", PCS, arcPts(PCS, PL.r - 1, 0, 90, 6), 24.5, SY, fG)
		-- 빠진 테두리 자리: 흙이 차도로 흘러나옴 (얇은 판) + 떨어진 테두리 토막 2
		box(soilT, "화단 흙 (빠진 자리)", PL.x1 - 1, PL.x1, 24.5, SY - 0.12, BRK0, BRK1, fG)
		local sp = box(soilT, "흘러나온 흙", PL.x1, PL.x1 + 1.9, Y_ROAD, Y_ROAD + 0.06, BRK0 - 0.5, BRK1 + 0.7, fG)
		sp.CanCollide = false
		local sp2 = box(soilT, "흘러나온 흙", PL.x1 + 1.9, PL.x1 + 2.8, Y_ROAD, Y_ROAD + 0.035, BRK0 + 0.1, BRK1 + 0.2, fG)
		sp2.CanCollide = false
		for i, e in {{PL.x1 + 1.2, BRK0 - 1.4, 23}, {PL.x1 + 2.3, BRK1 + 0.9, -61}} do
			local c = tCurb:Clone()
			for _, ch in c:GetChildren() do ch:Destroy() end
			c.Name = "화단 테두리 깨짐"
			c.Color = brkT and brkT.Color or c.Color
			c.Size = i == 1 and Vector3.new(1.0, 0.62, 1.15) or Vector3.new(0.7, 0.45, 0.8)
			c.CFrame = CFrame.new(e[1], Y_ROAD + c.Size.Y / 2 - 0.02, e[2]) * CFrame.Angles(0, math.rad(e[3]), math.rad(i == 1 and 4 or -7))
			c.CanCollide = false
			c.Parent = fG
		end
		-- 풀 무더기: 흙 안쪽(테두리에서 0.9) 에 무작위, 잡음으로 듬성듬성 (돌보지 않은 화단)
		local kit = SS.Assets.Kit10
		local kinds = {{"RG_Tuft_A", 24}, {"RG_Tuft_B", 24}, {"RG_Tuft_C", 22}, {"RG_Patch_A", 16}, {"RG_Dand_A", 10}, {"RG_Line_A", 2}, {"RG_Line_B", 2}}
		local tot = 0; for _, k in kinds do tot += k[2] end
		local pr = Random.new(1848)
		local pts, nT = {}, 0
		local fT = Instance.new("Folder"); fT.Name = "화단 풀"; fT.Parent = fG
		for _ = 1, 2600 do
			local x = pr:NextNumber(PL.x0 + 0.9, PL.x1 - 1.9)
			local z = pr:NextNumber(PL.z0 + 1.9, PL.z1 - 1.9)
			local inCorner = (x > PCN.X and z < PCN.Y and (Vector2.new(x, z) - PCN).Magnitude > PL.r - 1.9)
				or (x > PCS.X and z > PCS.Y and (Vector2.new(x, z) - PCS).Magnitude > PL.r - 1.9)
			local dens = 0.55 + 0.45 * math.noise(x / 9, z / 9, 0.37)
			local ok = not inCorner and pr:NextNumber() < dens
			if ok then
				for _, q in pts do if (q - Vector2.new(x, z)).Magnitude < 1.75 then ok = false; break end end
			end
			if ok then
				table.insert(pts, Vector2.new(x, z))
				local r, nm = pr:NextNumber(0, tot), kinds[1][1]
				for _, k in kinds do r -= k[2]; if r <= 0 then nm = k[1]; break end end
				local src = kit:FindFirstChild(nm)
				if src then
					local c = src:Clone()
					c:ScaleTo(pr:NextNumber(0.85, 1.45))
					c:PivotTo(CFrame.new(x, SY, z) * CFrame.Angles(0, pr:NextNumber(0, 2 * math.pi), 0))
					local bcf, bs = c:GetBoundingBox()
					if bcf.Position.X - bs.X / 2 < PL.x0 + 0.25 then
						c:Destroy()   -- 건물 벽(메시)에 걸치는 것은 버림
					else
						c.Name = "PL_" .. nm
						c.Parent = fT
						nT += 1
					end
				end
			end
		end
		log(string.format("화단: 풀 무더기 %d", nT))
	end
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
	--   (북쪽으로 넓힌 앞마당·입구 섬 앞까지, 절벽 밑 −1876 까지. 바꾸기 전 한 번 보관 → STAGE 0 에서 되돌림)
	local reg = Region3.new(Vector3.new(FX0 - 8, 16, FZN - 8), Vector3.new(CE.X + 2, 28, -1556)):ExpandToGrid(4)
	if not SS:FindFirstChild("Town2_ParkingRoadTerrain") then
		local lo = (reg.CFrame.Position - reg.Size / 2) / 4
		local hi = (reg.CFrame.Position + reg.Size / 2) / 4
		local c0 = Vector3int16.new(math.floor(lo.X + 0.5), math.floor(lo.Y + 0.5), math.floor(lo.Z + 0.5))
		local c1 = Vector3int16.new(math.floor(hi.X + 0.5) - 1, math.floor(hi.Y + 0.5) - 1, math.floor(hi.Z + 0.5) - 1)
		local tr = WS.Terrain:CopyRegion(Region3int16.new(c0, c1))
		tr.Name = "Town2_ParkingRoadTerrain"
		tr:SetAttribute("Corner", Vector3.new(c0.X, c0.Y, c0.Z))
		tr.Parent = SS
	end
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Grass, Enum.Material.Ground)
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.LeafyGrass, Enum.Material.Ground)
	-- 앞마당 북쪽 끝 (z −1872..−1868 칸): 절벽 쪽으로 매끄럽게 올라가 차도 밑면 24.5 위로 0.05 솟음 → 칸 채움 0.62 → 0.59 (약 0.07 내림)
	local rgN = Region3.new(Vector3.new(660, 20, -1872), Vector3.new(748, 24, -1868))
	local vm, vo = WS.Terrain:ReadVoxels(rgN, 4)
	for i = 1, vm.Size.X do for j = 1, vm.Size.Y do for k = 1, vm.Size.Z do vo[i][j][k] = math.min(vo[i][j][k], 0.59) end end end
	WS.Terrain:WriteVoxels(rgN, 4, vm, vo)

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
	local mine = root.Road:GetChildren()
	for _, q in root.Planter:GetChildren() do if q:IsA("BasePart") then table.insert(mine, q) end end
	for _, p in mine do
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

	-- 둘레 파트 모음 (CanQuery 꺼진 소품 포함). 경계 상자가 검사 구역과 닿으면 넣음 (가운데만 보면 긴 난간벽이 빠짐)
	-- 주차 빌딩 메시는 뺌 (CanCollide 꺼짐 + 경계 상자가 차로를 다 덮어 가짜로 걸림 — 메시는 아래 (아) 정밀 복사본으로)
	local MESH = WS.Town2_Parking:FindFirstChild("Mesh")
	local near = {}
	for _, f in {PROPS, WS.Town2_Parking, root, WS.Town2_Blockout} do
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and not (MESH and q:IsDescendantOf(MESH)) then
				local a, b = worldAABB(q)
				if b.X > 600 and a.X < 780 and b.Z > -1880 and a.Z < -1515 and a.Y < 30 and b.Y > 24 then
					table.insert(near, {q, a, b})
				end
			end
		end
	end
	-- (나) 차 지나감: 차 상자 13.4 × 4 × 27 (바닥 25.0 → 연석 25.2 는 걸림, 칠·포트홀은 안 걸림). yaw 도 = 차 긴 축이 +z 에서 돈 각
	local CW_, CL_ = 13.4, 27
	local probe = Instance.new("Part")
	probe.Anchored = true; probe.CanCollide = false; probe.Transparency = 1; probe.Name = "_PR_CarProbe"
	probe.Size = Vector3.new(CW_ - 0.1, 3.9, CL_ - 0.1)
	probe.Parent = WS
	local function sweep(cx, cz, yaw)
		local cf = CFrame.new(cx, 27, cz) * CFrame.Angles(0, math.rad(yaw or 0), 0)
		local hx, hz = CW_ / 2, CL_ / 2
		local got = {}
		for _, e in near do
			local q, qa, qb = e[1], e[2], e[3]
			local grassy = not q.CanCollide and (q.Name:match("^RG_") or q.Name:match("^Weed") or q.Name:match("^PD_"))
			if (q.CanCollide or q.Transparency < 1) and not grassy and qb.Y > 25.05 and qa.Y < 28.95 then
				-- 차 상자(회전) vs 파트 경계 상자: 파트 상자 네 모서리·차 네 모서리 서로 안에 있는지 + 축 분리 (2D, 위에서 본 것)
				local sep = false
				local corners = {Vector3.new(qa.X, 27, qa.Z), Vector3.new(qb.X, 27, qa.Z), Vector3.new(qb.X, 27, qb.Z), Vector3.new(qa.X, 27, qb.Z)}
				-- 차 축 기준
				for _, ax in {{cf.XVector, hx}, {cf.ZVector, hz}} do
					local mn, mx = math.huge, -math.huge
					for _, c in corners do local d = (c - cf.Position):Dot(ax[1]); mn = math.min(mn, d); mx = math.max(mx, d) end
					if mn > ax[2] - 0.05 or mx < -ax[2] + 0.05 then sep = true; break end
				end
				if not sep then
					-- 월드 축 기준
					local ex = math.abs(cf.XVector.X) * hx + math.abs(cf.ZVector.X) * hz
					local ez = math.abs(cf.XVector.Z) * hx + math.abs(cf.ZVector.Z) * hz
					if qb.X < cx - ex + 0.05 or qa.X > cx + ex - 0.05 or qb.Z < cz - ez + 0.05 or qa.Z > cz + ez - 0.05 then sep = true end
				end
				if not sep and q:IsA("MeshPart") then
					-- 메시는 경계 상자가 커서 (가로등 팔 등) 실제 모양으로 다시 봄
					probe.CFrame = CFrame.new(cx, 27, cz) * CFrame.Angles(0, math.rad(yaw or 0), 0)
					local cq0 = q.CanQuery
					q.CanQuery = true
					local opQ = OverlapParams.new(); opQ.FilterType = Enum.RaycastFilterType.Include; opQ.FilterDescendantsInstances = {q}
					sep = #WS:GetPartsInPart(probe, opQ) == 0
					q.CanQuery = cq0
				end
				if not sep then got[q:GetFullName():gsub("^Workspace%.", ""):sub(1, 70)] = true end
			end
		end
		local l = {}
		for k in got do table.insert(l, k) end
		return l
	end
	local blocked, nb = {}, 0
	local function try(label, x, z, yaw)
		local l = sweep(x, z, yaw)
		nb += 1
		if #l > 0 then table.insert(blocked, string.format("%s (%.1f,%.1f,%d°): %s", label, x, z, yaw or 0, table.concat(l, ", "))) end
	end
	for _, lane in {{"진입로 서쪽(나감)", AX0 + 2 + 6.5}, {"진입로 동쪽(들어옴)", AX1 - 2 - 6.5}} do
		for z = -1548, -1745, -4 do try(lane[1], lane[2], z, 0) end
	end
	-- 앞마당 들어옴: 화단 동쪽으로 내려감 (x 714.8..728.2)
	for z = -1760, -1848, -4 do try("앞마당 들어옴", 721.5, z, 0) end
	-- 화단 북동 모서리 돌기 (반지름 15, 가운데 (706.5, −1844.3) — 화단 모서리(707,−1844.9 r3)가 안쪽 반경 8.3 안): 북쪽으로 가다 서쪽으로
	for _, th in {15, 30, 45, 60, 75} do
		local t = math.rad(th)
		try("입구로 돌기", 706.5 + 15 * math.cos(t), -1844.3 - 15 * math.sin(t), th)
	end
	-- 입구 차로 (z −1866..−1852.6) → 북쪽 틈 → 건물 안
	for x = 712, 650, -3 do try("입구 차로", x, LANE_IN, 90) end
	-- 출구 차로: 건물 안 → 남쪽 틈 → 앞마당
	for x = 650, 700, 3 do try("출구 차로", x, LANE_OUT, 90) end
	-- 나와서 진입로 서쪽 차로로 꺾기: 뒷바퀴 축이 남서 모서리 연석과 같은 가운데로 반지름 13.5 (연석 6 + 차 반폭 6.7 + 0.8), 차 가운데 = 축 + 앞으로 9
	for _, th in {0, 15, 30, 45, 60, 75, 90} do
		local t = math.rad(th)
		local ax, az = CS.X + 13.5 * math.sin(t), CS.Y - 13.5 * math.cos(t)
		try("나와서 돌기", ax + 9 * math.cos(t), az + 9 * math.sin(t), 90 - th)
	end
	for z = -1772, -1748, 4 do try("나와서 서쪽 차로", AX0 + 2 + 6.5, z, 0) end
	-- L1 → 분리대 틈 (좌회전 자리)
	for x = MED0 + 10, MED1 - 10, 4 do try("분리대 틈", x, -1536, 0) end  -- 둥근 머리(반지름 약 3) 안쪽, 차 폭 13.4
	probe:Destroy()
	log(string.format("차 상자 막힘 %d / %d", #blocked, nb) .. (#blocked > 0 and ("\n  " .. table.concat(blocked, "\n  ", 1, math.min(#blocked, 25))) or ""))

	-- (다) 높이 이어짐: 길·L1 차도만 맞힘. 진입로·교차로 격자 + 앞마당 전체 (섬·화단·문턱 경사 자리 빼고)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	local inc = {root.Road}
	for _, c in ROAD:GetChildren() do if c.Name:find("L1 앞길 차도") then table.insert(inc, c) end end
	rp.FilterDescendantsInstances = inc
	local function holeAt(x, z)
		for _, i in ISLS do if x > i.x0 - 0.11 and x < i.x1 + 0.11 and z > i.z0 - 0.11 and z < i.z1 + 0.11 then return true end end
		if x < PL.x1 + 0.05 and z > PL.z0 - 0.05 and z < PL.z1 + 0.05 then return true end
		if x < TX1 + 0.05 then return true end
		if z < northEdge(x) + 0.05 or (z > FZS - 0.05 and x < AX0 + 0.05) then return true end   -- 보도·연석 자리
		local dn = Vector2.new(x, z) - CNE
		if x > CNE.X and z < CNE.Y and dn.Magnitude > RNE - 0.05 then return true end
		local ds = Vector2.new(x, z) - CS
		if x > CS.X - 0.05 and z > CS.Y - 0.05 and x < AX0 + 0.05 and ds.Magnitude < RS2 + 0.05 then return true end
		return false
	end
	local bad, pts, ymin, ymax = 0, 0, 99, -99
	local badL = {}
	local function probe(x, z)
		local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rp)
		pts += 1
		local y = h and h.Position.Y or -1
		ymin = math.min(ymin, y); ymax = math.max(ymax, y)
		if math.abs(y - Y_ROAD) > 0.05 then bad += 1; if #badL < 8 then table.insert(badL, string.format("(%.1f,%.1f)=%.2f", x, z, y)) end end
	end
	for x = AX0 + 0.5, AX1 - 0.5, 1 do
		for z = -1525, -1600, -1 do
			local inMed = z > -1539 and z < -1533 and (x < MED0 or x > MED1)
			if not inMed then probe(x, z) end
		end
	end
	for x = FX0 + 0.25, AX1 - 0.25, 1 do
		for z = NZW + 0.25, FZ1 - 0.25, 1 do
			if not holeAt(x, z) then probe(x, z) end
		end
	end
	log(string.format("높이 이어짐: 어긋남 %d / %d점 (최저 %.2f 최고 %.2f) %s", bad, pts, ymin, ymax, table.concat(badL, " ")))

	-- (다-2) 입구 턱 두 곳: 앞마당 → 건물 안, 0.25 간격 윗면 높이에서 이웃 점 차이 최대 (차도·문턱·건물 충돌만, 차로 안 줄만)
	local rpE = RaycastParams.new()
	rpE.FilterType = Enum.RaycastFilterType.Include
	local incE = {root.Road}
	for _, c in WS.Town2_Parking.Collision:GetChildren() do
		if c.Name:match("^바닥") or c.Name:match("^경사로 1층") then table.insert(incE, c) end
	end
	rpE.FilterDescendantsInstances = incE
	for _, z in {-1783, -1777.6, -1772, -1768.5, -1866, -1862, -1858, -1854} do
		local prev, worst, wx, y0e, y1e, miss = nil, 0, 0, nil, nil, 0
		for x = 673, 648, -0.25 do
			local h = WS:Raycast(Vector3.new(x, 33, z), Vector3.new(0, -12, 0), rpE)
			local y = h and h.Position.Y
			if y then
				y0e = y0e or y; y1e = y
				if prev and math.abs(y - prev) > worst then worst = math.abs(y - prev); wx = x end
				prev = y
			else prev = nil; miss += 1 end
		end
		log(string.format("입구 턱 z%.1f: 최대 단차 %.3f (x %.2f), 앞마당 %.2f → 안 %.2f, 빈 점 %d", z, worst, wx, y0e or -1, y1e or -1, miss))
	end

	-- (라) 뜬 꾸밈: 진입로·앞마당 차도 위 소품 중 바닥이 차도 + 0.2 보다 높은 것 + 화단 풀 중 흙 위로 뜬 것
	local fl = {}
	for _, kit in {PROPS, root.Dress} do
		for _, sub in kit:GetChildren() do
			local list = (kit == PROPS) and sub:GetChildren() or {sub}
			if kit == PROPS and (sub.Name == "Wrecks" or sub.Name == "WrecksOverpass" or sub.Name:match("^Overpass")) then list = {} end
			for _, c in list do
				local cf, s
				if c:IsA("Model") then cf, s = c:GetBoundingBox() elseif c:IsA("BasePart") then cf, s = c.CFrame, c.Size end
				if cf then
					local p = cf.Position
					local onRoad = (p.X > AX0 and p.X < AX1 and p.Z > FZ1 and p.Z < ZE - 0.2) or (p.X > FX0 and p.X < AX1 and p.Z > FZN and p.Z < FZ1)
					if onRoad and p.Y < 27 and not c.Name:match("배수구") then
						local bottom = p.Y - s.Y / 2
						if bottom > Y_ROAD + 0.2 then table.insert(fl, string.format("%s (%.0f,%.2f,%.0f)", c.Name, p.X, bottom, p.Z)) end
					end
				end
			end
		end
	end
	local nPL, hiPL = 0, 0
	for _, c in root.Planter["화단 풀"]:GetChildren() do
		local cf, s = c:GetBoundingBox()
		nPL += 1
		if cf.Position.Y - s.Y / 2 > 25.02 + 0.25 then hiPL += 1 end
	end
	log("뜬 꾸밈 " .. #fl .. (#fl > 0 and (": " .. table.concat(fl, ", ")) or "") .. string.format(" · 화단 풀 %d 중 뜬 것 %d", nPL, hiPL))

	-- (마) 지형 솟음
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = {WS.Terrain}
	local up, n2 = 0, 0
	local upL = {}
	local function scan(x0, x1, z0, z1, top)
		for x = x0 + 0.5, x1 - 0.5, 2 do
			for z = z0 + 0.5, z1 - 0.5, 2 do
				local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rpT)
				n2 += 1
				if h and h.Position.Y > top - 0.1 then up += 1; if #upL < 6 then table.insert(upL, string.format("(%.0f,%.0f)=%.2f", x, z, h.Position.Y)) end end
			end
		end
	end
	scan(AX0, AX1, FZ1, ZE, Y_ROAD)
	scan(FX0, AX1, FZN, FZ1, Y_ROAD)
	scan(SWX0, SWX1, FZ1, -1568, Y_WALK)
	scan(SEX0, SEX1, FZN, -1568, Y_WALK)
	scan(CW.X, CE.X, -1568, -1553, Y_WALK)
	scan(PL.x0, PL.x1 - 1, PL.z0 + 1, PL.z1 - 1, 25.02)
	log(string.format("지형 솟음 %d / %d점 %s", up, n2, table.concat(upL, " ")))
	-- 풀밭 남음 (앞마당·입구 섬 둘레 지형 겉 재질)
	local grass = 0
	for x = FX0 + 1, AX1 + 6, 2 do
		for z = FZN - 5, FZ1, 2 do
			local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rpT)
			if h and (h.Material == Enum.Material.Grass or h.Material == Enum.Material.LeafyGrass) then grass += 1 end
		end
	end
	log("앞마당 밑 풀 지형 " .. grass)

	-- (바) 길찾기 (반지름 1.5, 점프 없음)
	local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false, WaypointSpacing = 4})
	for _, g in {
		{"L1 남쪽 차로→분리대 틈→주차 지상", Vector3.new(718, 27, -1526), Vector3.new(560, 27, -1777)},
		{"L1→주차 2층", Vector3.new(712, 27, -1545), Vector3.new(560, 39, -1777)},
		{"L1→앞마당 북쪽", Vector3.new(712, 27, -1545), Vector3.new(722, 27, -1862)},
		{"앞마당→북쪽 틈→건물 안(들어옴)", Vector3.new(705, 27, -1859), Vector3.new(650, 27, -1859)},
		{"건물 안→남쪽 틈→앞마당(나감)", Vector3.new(650, 27, -1776), Vector3.new(705, 27, -1776)},
		{"건물 안→진입로 서쪽 차로", Vector3.new(650, 27, -1776), Vector3.new(710, 27, -1700)},
		{"서쪽 보도→횡단보도→동쪽 보도", Vector3.new(698, 27, -1600), Vector3.new(738, 27, -1600)},
		{"L1→경사로 1층 위", Vector3.new(712, 27, -1545), Vector3.new(655, 33, -1820)},
		{"앞마당→화단 위", Vector3.new(722, 27, -1818), Vector3.new(690, 27, -1818)},
	} do
		local ok = pcall(function() path:ComputeAsync(g[2], g[3]) end)
		local wps = ok and path.Status == Enum.PathStatus.Success and path:GetWaypoints() or {}
		log(string.format("길찾기 %s: %s (점 %d)", g[1], ok and path.Status.Name or "오류", #wps))
	end

	-- (아) 주차 빌딩 메시 밖 겹침: 메시를 정밀 충돌 복사본으로 만들어 진입로 전체(Road·Paint·Dress·Planter)와 GetPartsInPart
	if MESH then
		local AS = game:GetService("AssetService")
		local tmp = Instance.new("Folder"); tmp.Name = "_PR_MeshProbe"; tmp.Parent = WS
		local cq = {}
		for _, d in root:GetDescendants() do
			if d:IsA("BasePart") and not d.CanQuery then d.CanQuery = true; table.insert(cq, d) end
		end
		local opM = OverlapParams.new()
		opM.FilterType = Enum.RaycastFilterType.Include
		opM.FilterDescendantsInstances = {root}
		local mh, nm = {}, 0
		for _, m in MESH:GetDescendants() do
			if m:IsA("MeshPart") then
				local a, b = worldAABB(m)
				if b.X > 660 then
					local ok, cp = pcall(function()
						return AS:CreateMeshPartAsync(m.MeshContent, {CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition})
					end)
					if ok and cp then
						cp.Size = m.Size; cp.CFrame = m.CFrame; cp.Anchored = true; cp.CanCollide = false; cp.Transparency = 1
						cp.Parent = tmp
						nm += 1
						for _, q in WS:GetPartsInPart(cp, opM) do
							local k = m.Name .. " × " .. q:GetFullName():gsub("^Workspace%.Town2_ParkingRoad%.", "")
							mh[k] = (mh[k] or 0) + 1
						end
					else log("정밀 복사본 실패 " .. m.Name) end
				end
			end
		end
		tmp:Destroy()
		for _, d in cq do d.CanQuery = false end
		local ml = {}
		for k, v in mh do table.insert(ml, k .. " ×" .. v) end
		table.sort(ml)
		log(string.format("메시 밖 겹침 %d (메시 %d 개 정밀)", #ml, nm) .. (#ml > 0 and ("\n  " .. table.concat(ml, "\n  ", 1, math.min(#ml, 25))) or ""))
	end
end

if STAGE == 0 then undo()
elseif STAGE == 1 then build()
elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
