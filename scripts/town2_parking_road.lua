-- 주차 빌딩 진입로 (Town2, 마을 place 82342558870429)
-- L1 앞길 북쪽 보도(z −1568..−1553)에서 북쪽으로 x 703..722.5 진입로 → 요금소 앞마당 (x 668..722.5, z −1798..−1758)
-- 재질은 L1 앞길 파트를 그대로 복제 (차도 Asphalt 62,62,64 · 연석 Concrete 190,188,180 · 보도 Pavement+Town2_Sidewalk)
-- 꾸밈은 L1 앞길의 도로 키트 조각을 복제해 같은 높이로 옮김 (새 키트 실행 아님)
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
local AX0, AX1 = 703, 722.5          -- 진입로 차도 x
local AZ0, AZ1 = -1758.5, -1568      -- 진입로 차도 z (북 끝 → 보도)
local FX0, FX1 = 668, 722.5          -- 앞마당 x
local FZ0, FZ1 = -1798, -1758.5      -- 앞마당 z (남쪽 연석이 잔해 띠 z ≥ −1757.5 와 안 겹치게)
local IS = {x0 = 671, x1 = 689, z0 = -1779.6, z1 = -1775.6}  -- 요금소 섬 (피함)
local CURB_W = 1
local SWX0, SWX1 = 696, 702          -- 서쪽 보도 (사무실 잔해 띠 x ≤ 695.5 와 안 겹침)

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
	o:SetAttribute("PR_OrigParent", o.Parent:GetFullName())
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

-- 원본 찾기
local function findCurb(cx)
	for _, c in ROAD:GetChildren() do
		if c.Name == "L1 앞길 연석" and math.abs(c.Position.X - cx) < 0.5 and math.abs(c.Position.Z + 1552.5) < 0.1 then return c end
	end
end
local function src(kit, name)
	local f = PROPS:FindFirstChild(kit)
	return f and f:FindFirstChild(name)
end

local function box(tmpl, name, x0, x1, y0, y1, z0, z1, parent)
	local p = tmpl:Clone()
	for _, ch in p:GetChildren() do ch:Destroy() end
	p.Name = name
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Parent = parent
	return p
end

local function build()
	undo()
	local root = Instance.new("Folder"); root.Name = "Town2_ParkingRoad"
	local fR = Instance.new("Folder"); fR.Name = "Road"; fR.Parent = root
	local fD = Instance.new("Folder"); fD.Name = "Dress"; fD.Parent = root

	local tAsph = ROAD:FindFirstChild("L1 앞길 차도_1")
	local tWalk
	for _, c in ROAD:GetChildren() do
		if c.Name == "L1 앞길 보도" and math.abs(c.Position.Z + 1560.5) < 0.1 and c.Position.X > 0 then tWalk = c end
	end
	local oldCurb = findCurb(704.3)
	assert(tAsph and tWalk and oldCurb, "원본 파트 없음")
	local tCurb = oldCurb

	-- 1) 차도 (0.1 두께, 24.5..24.6 — L1 과 같음)
	local y0, y1 = Y_ROAD - 0.1, Y_ROAD
	box(tAsph, "주차 진입로 차도", AX0, AX1, y0, y1, AZ0, AZ1 + 0, fR)
	-- 보도 북쪽 턱 밑까지 (z −1571..−1568 은 턱 낮춤이 덮음)
	-- 앞마당: 섬을 피해 4 조각
	box(tAsph, "주차 앞마당 차도", FX0, FX1, y0, y1, FZ0, IS.z0, fR)
	box(tAsph, "주차 앞마당 차도", FX0, FX1, y0, y1, IS.z1, FZ1, fR)
	box(tAsph, "주차 앞마당 차도", FX0, IS.x0, y0, y1, IS.z0, IS.z1, fR)
	box(tAsph, "주차 앞마당 차도", IS.x1, FX1, y0, y1, IS.z0, IS.z1, fR)

	-- 2) 연석 (Concrete, 24.5..25.2)
	local cy0, cy1 = 24.5, 25.2
	-- L1 연석: 690.65..717.95 → 690.65..703 (나머지는 진입로 입)
	local x0 = oldCurb.Position.X - oldCurb.Size.X / 2
	box(tCurb, "L1 앞길 연석", x0, AX0, cy0, cy1, -1553, -1552, fR)
	stashObj(oldCurb)
	-- 진입로 서쪽 (보도 쪽) · 동쪽
	box(tCurb, "주차 진입로 연석", AX0 - CURB_W, AX0, cy0, cy1, FZ1 + CURB_W, -1568, fR)
	box(tCurb, "주차 진입로 연석", AX1, AX1 + CURB_W, cy0, cy1, FZ0 - CURB_W, -1568, fR)
	-- 앞마당 남쪽 가 (서쪽 보도 북쪽 끝 포함) · 북쪽 가
	box(tCurb, "주차 앞마당 연석", FX0, AX0, cy0, cy1, FZ1, FZ1 + CURB_W, fR)
	box(tCurb, "주차 앞마당 연석", FX0, AX1, cy0, cy1, FZ0 - CURB_W, FZ0, fR)

	-- 3) 서쪽 보도 (Pavement + Town2_Sidewalk, 24.5..25.1)
	box(tWalk, "주차 진입로 보도", SWX0, SWX1, 24.5, Y_WALK, FZ1 + CURB_W, -1568, fR)

	-- 4) 턱 낮춤 (보도를 끊지 않고 차가 넘어감): 길 쪽 z −1553..−1550, 진입로 쪽 −1571..−1568
	local function ramp(zHigh, zLow)
		local w = Instance.new("WedgePart")
		w.Name = "턱 낮춤"
		w.Anchored = true
		w.Material = tCurb.Material
		w.Color = tCurb.Color
		w.MaterialVariant = tCurb.MaterialVariant
		w.Size = Vector3.new(AX1 - AX0, Y_WALK - Y_ROAD, math.abs(zHigh - zLow))
		-- 웨지: 로컬 +Z 쪽이 높음. 높은 쪽이 zHigh 가 되게 돌림
		local cz = (zHigh + zLow) / 2
		local rot = (zHigh > zLow) and CFrame.new() or CFrame.Angles(0, math.pi, 0)
		w.CFrame = CFrame.new((AX0 + AX1) / 2, (Y_ROAD + Y_WALK) / 2, cz) * rot
		w.TopSurface = Enum.SurfaceType.Smooth; w.BottomSurface = Enum.SurfaceType.Smooth
		w.Parent = fR
		return w
	end
	ramp(-1553, -1550)
	ramp(-1568, -1571)

	-- 턱 낮춤 자리의 L1 꾸밈 치움
	for _, nm in {{"CurbDamage8", "0091_Gap_B"}, {"CurbDamage8", "0091_Gap_B_Dirt"}, {"CurbDamage8", "0091_Gap_B_Break"},
		{"Nature10", "RG_Tuft_A", 714.1, -1550.9}, {"Nature10", "RG_Line_B", 711.2, -1551.5}} do
		local f = PROPS:FindFirstChild(nm[1])
		for _, c in (f and f:GetChildren() or {}) do
			if c.Name == nm[2] then
				local pv = c:GetPivot().Position
				local cf, sz = c:IsA("Model") and c:GetBoundingBox() or c.CFrame, c:IsA("Model") and select(2, c:GetBoundingBox()) or c.Size
				local px, pz = cf.X, cf.Z
				if (nm[3] == nil and px > 700 and px < 725 and pz > -1556 and pz < -1549)
					or (nm[3] and math.abs(px - nm[3]) < 0.3 and math.abs(pz - nm[4]) < 0.3) then
					stashObj(c)
				end
			end
		end
	end

	-- 5) 꾸밈 복제: 원본 자리 틀 Fs → 새 자리 틀 Fd
	local R90, RM90 = CFrame.Angles(0, math.rad(90), 0), CFrame.Angles(0, math.rad(-90), 0)
	local nD = 0
	local function place(kit, name, srcRef, dstCF, near)
		local f = PROPS:FindFirstChild(kit)
		local s
		for _, c in (f and f:GetChildren() or {}) do
			if c.Name == name then
				local p = c:GetPivot().Position
				if not near or (math.abs(p.X - near.X) < 1 and math.abs(p.Z - near.Z) < 1) then s = c; break end
			end
		end
		if not s then log("원본 없음 " .. kit .. "." .. name); return end
		local c = s:Clone()
		c:PivotTo(dstCF * srcRef:Inverse() * s:GetPivot())
		c.Name = "PR_" .. name
		c.Parent = fD
		nD += 1
	end
	-- L1 북쪽 연석 선 (z −1552.5, 길 쪽 +z) 기준 → 서쪽 연석 선 x 702.5 (길 쪽 +x), 동쪽 x 723 (길 쪽 −x)
	local function curbRef(sx) return CFrame.new(sx, 0, -1552.5) end
	local function W(z) return CFrame.new(AX0 - 0.5, 0, z) * R90 end
	local function E(z) return CFrame.new(AX1 + 0.5, 0, z) * RM90 end
	local function roadAt(x, z, deg) return CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(deg or 90), 0) end

	-- 차도 안 (자기 자리 기준)
	local function self(kit, name, near) return CFrame.new(near.X, 0, near.Z) end
	local pa = Vector3.new(722.4, 0, -1546.9)
	place("RoadDamage", "206_RD_Pothole_A", self(nil, nil, pa), roadAt(709, -1612, 90), pa)
	local pc = Vector3.new(682.0, 0, -1546.7)
	place("RoadDamage", "215_RD_Pothole_C", self(nil, nil, pc), roadAt(700, -1791, 0), pc)
	local g1 = Vector3.new(709.2, 0, -1546.2)
	place("RoadDamage4", "351_RD_ScanG_A", self(nil, nil, g1), roadAt(714, -1660, 90), g1)
	local g2 = Vector3.new(662.9, 0, -1546.8)
	place("RoadDamage4", "349_RD_ScanG_A", self(nil, nil, g2), roadAt(709, -1728, -90), g2)
	place("RoadDamage4", "349_RD_ScanG_A", self(nil, nil, g2), roadAt(684, -1764, 180), g2)
	local pm = Vector3.new(693.0, 0, -1548.8)
	place("Puddles11", "PD_Mid_A", self(nil, nil, pm), roadAt(714, -1700, 90), pm)
	-- 연석 옆
	local dr = Vector3.new(669.8, 0, -1551.2)
	place("RoadDamage2", "210_RD_Drain_C", curbRef(dr.X), W(-1640), dr)
	place("RoadDamage2", "210_RD_Drain_C", curbRef(dr.X), E(-1715), dr)
	local tb = Vector3.new(685.2, 0, -1550.5)
	place("Nature10", "RG_Tuft_B", curbRef(tb.X), W(-1598), tb)
	place("Nature10", "RG_Tuft_B", curbRef(tb.X), E(-1752), tb)
	-- 치운 풀은 새 연석 옆에 다시 씀 (보관 폴더의 원본에서 복제)
	local st = SS:FindFirstChild("Town2_ParkingRoadStash")
	local function fromStash(name, ref, dst)
		for _, v in (st and st:GetChildren() or {}) do
			local o = v.Value
			if o and o.Name == name then
				local c = o:Clone(); c:PivotTo(dst * ref:Inverse() * o:GetPivot()); c.Name = "PR_" .. name; c.Parent = fD; nD += 1
				return
			end
		end
	end
	fromStash("RG_Line_B", curbRef(711.2), E(-1630))
	fromStash("RG_Line_B", curbRef(711.2), W(-1690))
	fromStash("RG_Tuft_A", curbRef(714.1), W(-1735))
	fromStash("RG_Tuft_A", curbRef(714.1), E(-1672))
	-- 서쪽 보도 (L1 북쪽 보도, 연석 선 기준 0.5..6.5 안쪽 것)
	local sw = {
		{"SidewalkDamage5", "2877_SW_Crack_B", 713.1, -1556.0, -1585},
		{"SidewalkDamage5", "2890_SW_Crack_B", 673.1, -1556.0, -1661},
		{"SidewalkDamage5", "2880_SW_Crack_C", 709.1, -1558.0, -1623},
		{"SidewalkDamage5", "2889_SW_Miss_A", 695.1, -1556.0, -1707},
		{"SidewalkWeeds7", "3572_Weed_Line_A", 701.5, -1553.5, -1611},
		{"SidewalkWeeds7", "3572_Weed_Line_A", 701.5, -1553.5, -1683},
		{"SidewalkWeeds7", "3394_Weed_Grass_B", 706.1, -1554.9, -1648},
		{"SidewalkWeeds7", "3395_Weed_Dand_F", 706.1, -1557.0, -1700},
		{"SidewalkWeeds7", "3403_Weed_Dand_F", 696.1, -1557.1, -1741},
		{"SidewalkWeeds7", "3391_Weed_Line_A", 714.1, -1556.2, -1728},
	}
	for _, e in sw do
		place(e[1], e[2], curbRef(e[3]), W(e[5]), Vector3.new(e[3], 0, e[4]))
	end
	-- 닳은 흰 가장자리 선: L1 북쪽 선 판 (RP_Mid_*, 길이 12, 연석 가운데에서 2) 을 진입로 양쪽에
	local tiles = {}
	for _, d in PROPS.RoadPaint:GetDescendants() do
		if d:IsA("BasePart") and d.Name:match("^RP_Mid_") and math.abs(d.Position.Z + 1550.5) < 0.05
			and d.Position.X > 600 and d.Position.X < 800 then table.insert(tiles, d) end
	end
	table.sort(tiles, function(a, b) return a.Position.X < b.Position.X end)
	local nT = 0
	if #tiles > 0 then
		for k = 0, 14 do
			local zc = -1578 - 12 * k
			for side = 1, 2 do
				local s = tiles[((k * 3 + side * 5) % #tiles) + 1]
				local c = s:Clone()
				c.CFrame = (side == 1 and W(zc) or E(zc)) * curbRef(s.Position.X):Inverse() * s.CFrame
				c.Name = "PR_" .. s.Name; c.Parent = fD; nD += 1; nT += 1
			end
		end
	end
	log("가장자리 선 판 " .. nT .. " (원본 " .. #tiles .. ")")
	-- 가로등 2 (L1 북쪽 연석의 StreetLamp 그대로, 팔이 진입로 쪽)
	local lp = Vector3.new(685.3, 0, -1551.9)
	local lampSrc
	for _, c in PROPS.StreetFurniture:GetChildren() do
		if c.Name == "StreetLamp" then
			local cf = c:GetBoundingBox()
			if math.abs(cf.X - 685.3) < 0.5 and math.abs(cf.Z + 1551.9) < 0.5 then lampSrc = c end
		end
	end
	if lampSrc then
		for _, z in {-1630, -1720} do
			local c = lampSrc:Clone()
			c:PivotTo(W(z) * curbRef(685.3):Inverse() * lampSrc:GetPivot())
			c.Name = "PR_StreetLamp"; c.Parent = fD; nD += 1
		end
	else log("가로등 원본 없음") end

	root.Parent = WS

	-- 6) 지형: 길 밑 풀 → 흙 (높이는 안 바꿈)
	local reg = Region3.new(Vector3.new(FX0 - 4, 16, FZ0 - 4), Vector3.new(AX1 + 6, 28, -1564)):ExpandToGrid(4)
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Grass, Enum.Material.Ground)
	WS.Terrain:ReplaceMaterial(reg, 4, Enum.Material.LeafyGrass, Enum.Material.Ground)

	log(string.format("세움: 길 %d · 꾸밈 %d · 보관 %d", #fR:GetChildren(), nD, #stash():GetChildren()))
end

local function check()
	local root = WS:FindFirstChild("Town2_ParkingRoad")
	assert(root, "진입로 없음")
	-- 턱 낮춤 방향
	for _, w in root.Road:GetChildren() do
		if w.Name == "턱 낮춤" then
			local cz = w.Position.Z
			local hs = {}
			for _, dz in {-w.Size.Z / 2 + 0.2, w.Size.Z / 2 - 0.2} do
				local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {w}
				local h = WS:Raycast(Vector3.new(w.Position.X, 40, cz + dz), Vector3.new(0, -30, 0), rp)
				table.insert(hs, string.format("z%.1f=%.2f", cz + dz, h and h.Position.Y or -1))
			end
			log("턱 " .. table.concat(hs, " "))
		end
	end
	-- 겹침 (길 파트끼리·지형·L1 길·잔해띠 빼고)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {root, WS.Terrain}
	local hits = {}
	for _, p in root.Road:GetChildren() do
		for _, q in WS:GetPartsInPart(p, op) do
			local fn = q:GetFullName()
			if not fn:find("Town2_Blockout%.길%.L1 앞길") then
				local k = p.Name .. " × " .. fn:gsub("^Workspace%.", "")
				hits[k] = (hits[k] or 0) + 1
			end
		end
	end
	-- CanQuery 꺼진 소품: 상자로 (Town2_Props·Parking)
	local function aabb(p) return p.Position - p.Size / 2, p.Position + p.Size / 2 end
	local roadBoxes = {}
	for _, p in root.Road:GetChildren() do local a, b = aabb(p); table.insert(roadBoxes, {p.Name, a, b}) end
	local nq = 0
	for _, f in {PROPS, WS.Town2_Parking} do
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and not q.CanQuery and q.Position.X > 660 and q.Position.X < 730 and q.Position.Z > -1805 and q.Position.Z < -1545 then
				local qa, qb = q.Position - q.Size / 2, q.Position + q.Size / 2
				for _, r in roadBoxes do
					local a, b = r[2], r[3]
					local ox = math.min(b.X, qb.X) - math.max(a.X, qa.X)
					local oy = math.min(b.Y, qb.Y) - math.max(a.Y, qa.Y)
					local oz = math.min(b.Z, qb.Z) - math.max(a.Z, qa.Z)
					if ox > 0.05 and oy > 0.05 and oz > 0.05 then
						nq += 1
						local k = "(상자) " .. r[1] .. " × " .. q:GetFullName():gsub("^Workspace%.", "")
						hits[k] = (hits[k] or 0) + 1
					end
				end
			end
		end
	end
	local hl = {}
	for k, v in hits do table.insert(hl, k .. " ×" .. v) end
	table.sort(hl)
	log("겹침 " .. #hl .. (#hl > 0 and ("\n  " .. table.concat(hl, "\n  ")) or ""))
	-- 지형 솟음: 길 위 2 간격 레이, 지형만
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {WS.Terrain}
	local up, maxY, nPts = 0, -1e9, 0
	local function scan(x0, x1, z0, z1, top)
		for x = x0 + 0.5, x1 - 0.5, 2 do
			for z = z0 + 0.5, z1 - 0.5, 2 do
				local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rp)
				nPts += 1
				if h then
					maxY = math.max(maxY, h.Position.Y)
					if h.Position.Y > top - 0.1 then up += 1 end
				end
			end
		end
	end
	scan(AX0, AX1, AZ0, AZ1, Y_ROAD)
	scan(FX0, FX1, FZ0, FZ1, Y_ROAD)
	scan(SWX0, SWX1, FZ1, -1568, Y_WALK)
	log(string.format("지형 솟음 %d / %d점 (지형 최고 %.2f)", up, nPts, maxY))
	-- 풀 남음 (지형 재질)
	local mats = {}
	for x = FX0, AX1 + 4, 4 do for z = FZ0, -1568, 4 do
		local h = WS:Raycast(Vector3.new(x, 40, z), Vector3.new(0, -30, 0), rp)
		if h then mats[h.Material.Name] = (mats[h.Material.Name] or 0) + 1 end
	end end
	local ml = {} for k, v in mats do table.insert(ml, k .. " " .. v) end
	log("길 밑 지형 " .. table.concat(ml, ", "))
	-- 길찾기 (반지름 1.5, 점프 없음)
	local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false, WaypointSpacing = 4})
	local starts = {Vector3.new(712, 27, -1536 + 10), Vector3.new(712, 27, -1545)}
	local goals = {
		{"주차 지상 안", Vector3.new(560, 27, -1777)},
		{"주차 2층", Vector3.new(560, 39, -1777)},
		{"앞마당", Vector3.new(700, 27, -1790)},
	}
	for _, g in goals do
		local ok = pcall(function() path:ComputeAsync(starts[2], g[2]) end)
		local wps = ok and path.Status == Enum.PathStatus.Success and path:GetWaypoints() or {}
		local onRoad = 0
		for _, w in wps do
			local p = w.Position
			if p.X > AX0 and p.X < AX1 and p.Z > AZ0 and p.Z < AZ1 then onRoad += 1 end
		end
		log(string.format("길찾기 %s: %s (점 %d, 진입로 위 %d)", g[1], ok and path.Status.Name or "오류", #wps, onRoad))
	end
	-- 앞마당 → 입구 안 (차단기 옆 들어오는 차로, 0.4 턱 넘기)
	for _, g in {{"앞마당→입구 안(들어옴)", Vector3.new(705, 27, -1771), Vector3.new(650, 27, -1771)},
		{"앞마당→입구 안(나감 차로)", Vector3.new(705, 27, -1784), Vector3.new(650, 27, -1784)},
		{"L1→경사로 1층 위", Vector3.new(712, 27, -1545), Vector3.new(655, 33, -1820)}} do
		local ok = pcall(function() path:ComputeAsync(g[2], g[3]) end)
		local wps = ok and path.Status == Enum.PathStatus.Success and path:GetWaypoints() or {}
		log(string.format("길찾기 %s: %s (점 %d)", g[1], ok and path.Status.Name or "오류", #wps))
	end
end

if STAGE == 0 then undo()
elseif STAGE == 1 then build()
elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
