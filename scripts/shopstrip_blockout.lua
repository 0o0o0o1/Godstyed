-- 작은 상가 줄 + 버스 정류장 블록아웃 (마을 place, 2026-12-09)
-- Studio execute_luau 로 이 파일 내용을 그대로 실행 → Workspace.ShopStrip_Blockout 새로 만듦 (있으면 지우고 다시)
-- 좌표는 전부 월드. 바닥: 보도 윗면 0.5, 골목 0, 큰길(남쪽 SideStreet) 0. 정면 = 남쪽(+z, 큰길 z 336..364)
-- 서쪽 블록 x −668..−536 (가게 1 편의점 −668..−616 · 2 분식집 −616..−576(지붕 내려앉음) · 3 세탁소 −576..−536)
-- 동쪽 블록 x −512..−372 (가게 4 미용실 −512..−472 · 5 철물점 −472..−424 · 6 부동산 −424..−372)
-- z 뒤벽 290..291, 앞벽 321..322. 바닥 윗면 0.8, 벽 0.8..14, 지붕판 14..14.8, 난간벽 14.8..17.8

local old = workspace:FindFirstChild("ShopStrip_Blockout")
if old then old:Destroy() end
local root = Instance.new("Model")
root.Name = "ShopStrip_Blockout"

local GRAY = Color3.fromRGB(163, 162, 165)
local DARK = Color3.fromRGB(90, 90, 95)
local GLASS = Color3.fromRGB(170, 200, 215)
local FURN = Color3.fromRGB(140, 120, 100)
local SIGN = Color3.fromRGB(120, 140, 160)

local folders = {}
local function folder(n)
	if not folders[n] then
		local f = Instance.new("Folder")
		f.Name = n
		f.Parent = root
		folders[n] = f
	end
	return folders[n]
end

local count = 0
local function part(fold, name, cf, size, color, opts)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = true
	p.Size = size
	p.CFrame = cf
	p.Color = color or GRAY
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if opts and opts.glass then
		p.Transparency = 0.6
		p.Color = GLASS
	end
	p.Parent = folder(fold)
	count += 1
	return p
end
-- 축 정렬 상자 (범위)
local function box(fold, name, x0, x1, y0, y1, z0, z1, color, opts)
	return part(fold, name,
		CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
		Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0)), color, opts)
end

local FLOOR, WALLTOP, ROOFTOP, PARA = 0.8, 14, 14.8, 17.8
local ZB, ZF = 290, 322 -- 뒤벽 바깥, 앞벽 바깥

-- 블록 공통: 바닥·뒤벽(문 뚫림)·끝벽·지붕·난간
local function block(fold, x0, x1, backDoors, roofSkip, frontParaSkip, backParaSkip)
	box(fold, "Floor", x0, x1, 0.5, FLOOR, ZB, ZF)
	-- 뒤벽: 문 사이 조각
	local cuts = {}
	for _, d in ipairs(backDoors) do table.insert(cuts, d) end
	table.sort(cuts, function(a, b) return a[1] < b[1] end)
	local cx = x0
	for _, d in ipairs(cuts) do
		box(fold, "BackWall", cx, d[1], FLOOR, WALLTOP, ZB, ZB + 1)
		box(fold, "BackDoorHead", d[1], d[2], 8, WALLTOP, ZB, ZB + 1)
		cx = d[2]
	end
	box(fold, "BackWall", cx, x1, FLOOR, WALLTOP, ZB, ZB + 1)
	-- 끝벽
	box(fold, "EndWall", x0, x0 + 1, FLOOR, WALLTOP, ZB + 1, ZF - 1)
	box(fold, "EndWall", x1 - 1, x1, FLOOR, WALLTOP, ZB + 1, ZF - 1)
	-- 지붕 (roofSkip = {x0,x1,zFrom} 구간은 zFrom 까지만)
	if roofSkip then
		box(fold, "Roof", x0, roofSkip[1], WALLTOP, ROOFTOP, ZB, ZF)
		box(fold, "Roof", roofSkip[1], roofSkip[2], WALLTOP, ROOFTOP, ZB, roofSkip[3])
		box(fold, "Roof", roofSkip[2], x1, WALLTOP, ROOFTOP, ZB, ZF)
	else
		box(fold, "Roof", x0, x1, WALLTOP, ROOFTOP, ZB, ZF)
	end
	-- 난간벽
	local function para(z0, z1, skip)
		if skip then
			box(fold, "Parapet", x0, skip[1], ROOFTOP, PARA, z0, z1)
			box(fold, "Parapet", skip[2], x1, ROOFTOP, PARA, z0, z1)
		else
			box(fold, "Parapet", x0, x1, ROOFTOP, PARA, z0, z1)
		end
	end
	para(ZF - 1, ZF, frontParaSkip)
	para(ZB, ZB + 1, backParaSkip)
	box(fold, "Parapet", x0, x0 + 1, ROOFTOP, PARA, ZB + 1, ZF - 1)
	box(fold, "Parapet", x1 - 1, x1, ROOFTOP, PARA, ZB + 1, ZF - 1)
end

local function partyWall(fold, x)
	box(fold, "PartyWall", x - 0.5, x + 0.5, FLOOR, WALLTOP, ZB + 1, ZF - 1)
end

-- 앞면: 기둥(양쪽 2) + 간판 띠(10..14) + 채움(glass/shutter 목록)
local function front(fold, b0, b1, opts)
	opts = opts or {}
	box(fold, "Pier", b0, b0 + 2, FLOOR, opts.leftTop or WALLTOP, ZF - 1, ZF)
	box(fold, "Pier", b1 - 2, b1, FLOOR, opts.rightTop or WALLTOP, ZF - 1, ZF)
	if not opts.noSign then
		box(fold, "SignBand", b0 + 2, b1 - 2, 10, WALLTOP, ZF - 1, ZF)
		box(fold, "Sign", b0 + 3, b1 - 3, 10.5, 13.5, ZF, ZF + 0.4, SIGN)
	end
	for _, g in ipairs(opts.glass or {}) do
		box(fold, "Glass", g[1], g[2], FLOOR, 10, ZF - 0.7, ZF - 0.3, nil, { glass = true })
	end
	for _, s in ipairs(opts.shutter or {}) do
		box(fold, "Shutter", s[1], s[2], s[3], 10, ZF - 0.6, ZF - 0.2, DARK)
	end
end

------------------------------------------------------------------ 서쪽 블록
local W = "West"
block(W, -668, -536,
	{ { -624, -620 }, { -590, -586 }, { -545, -541 } },
	{ -615.5, -576.5, 296 }, -- 분식집 지붕: 뒤 6 만 남음
	{ -616, -576 }, nil)
partyWall(W, -616)
partyWall(W, -576)

-- 1 편의점: 유리 일부 남음, 가운데 깨져 열림
front(W, -668, -616, { glass = { { -666, -656 }, { -632, -618 } } })
-- 뒤 창고 (z 291..299, 문 x −660..−656)
box(W, "S1_StoreWallE", -630, -629, FLOOR, WALLTOP, 291, 300)
box(W, "S1_StoreWall", -667, -660, FLOOR, WALLTOP, 299, 300)
box(W, "S1_StoreWall", -656, -630, FLOOR, WALLTOP, 299, 300)
box(W, "S1_StoreDoorHead", -660, -656, 8, WALLTOP, 299, 300)
for i, x in ipairs({ -660, -652, -636 }) do
	box(W, "S1_Shelf", x, x + 2, FLOOR, 5.8, 304, 316, FURN)
end
-- 넘어진 진열대 (옆으로 누움)
box(W, "S1_ShelfFallen", -647, -642, FLOOR, 2.8, 304, 316, FURN)
box(W, "S1_Fridge", -619.5, -616.5, FLOOR, 8.3, 293, 318, FURN)
box(W, "S1_Counter", -628, -621, FLOOR, 4.3, 312, 314, FURN)
-- 창고 선반
box(W, "S1_StoreShelf", -667, -665, FLOOR, 7, 291, 299, FURN)

-- 2 분식집: 지붕판이 뒤 z 296 에서 꺾여 앞 바닥까지 내려앉음 (지붕으로 오르는 길)
front(W, -616, -576, { noSign = true, rightTop = 9 })
do
	local zTop, yTop, zLow, yLow = 296, ROOFTOP, 320, 1.6
	local dz, dy = zLow - zTop, yTop - yLow
	local len = math.sqrt(dz * dz + dy * dy)
	local a = math.atan2(dy, dz)
	local n = Vector3.new(0, math.cos(a), math.sin(a))
	local topC = Vector3.new(-596, (yTop + yLow) / 2, (zTop + zLow) / 2)
	local c = topC - n * 0.4
	part(W, "S2_CollapsedRoof", CFrame.new(c) * CFrame.Angles(a, 0, 0), Vector3.new(36, 0.8, len))
end
box(W, "S2_KitchenCounter", -615.5, -612.5, FLOOR, 4.3, 292, 308, FURN)
for _, z in ipairs({ 297, 303 }) do
	box(W, "S2_Table", -606, -602, FLOOR, 3.3, z, z + 2.5, FURN)
	box(W, "S2_Table", -594, -590, FLOOR, 3.3, z, z + 2.5, FURN)
end
-- 떨어진 간판 (보도에 누움)
part(W, "S2_FallenSign", CFrame.new(-597, 0.75, 324.5) * CFrame.Angles(0, math.rad(4), 0), Vector3.new(30, 0.5, 3), SIGN)
box(W, "S2_Rubble", -612, -607, 0.5, 2, 322.5, 325, DARK)

-- 3 세탁소: 셔터 다 내려옴 (뒷문으로 들어감)
front(W, -576, -536, { shutter = { { -574, -538, FLOOR } } })
box(W, "S3_Counter", -570, -548, FLOOR, 4.3, 312, 314, FURN)
box(W, "S3_Rail", -572, -546, 2, 7, 297, 298.5, FURN)
box(W, "S3_Washer", -556, -548, FLOOR, 5.8, 291, 295, FURN)
box(W, "S3_Shelf", -574.5, -572.5, FLOOR, 7, 302, 318, FURN)

------------------------------------------------------------------ 동쪽 블록
local E = "East"
block(E, -512, -372,
	{ { -480, -476 }, { -432, -428 }, { -416, -412 } },
	nil, nil, { -378, -373 })
partyWall(E, -472)
partyWall(E, -424)

-- 4 미용실: 유리 거의 멀쩡, 문만 열림
front(E, -512, -472, { glass = { { -510, -494 }, { -489, -474 } } })
box(E, "S4_Mirror", -511, -510.5, 3, 9, 294, 318, FURN)
for _, z in ipairs({ 296, 302, 308, 314 }) do
	box(E, "S4_Chair", -508, -505.5, FLOOR, 4, z, z + 2.5, FURN)
end
box(E, "S4_Sink", -500, -488, FLOOR, 3.8, 291, 294, FURN)
box(E, "S4_Sofa", -484, -474, FLOOR, 3.3, 304, 306.5, FURN)

-- 5 철물점: 셔터 반쯤 (밑 0.8..6.5 열림), 앞 보도에 진열 상자
front(E, -472, -424, { shutter = { { -470, -426, 6.5 } } })
box(E, "S5_ShelfW", -471, -469, FLOOR, 8, 292, 318, FURN)
box(E, "S5_ShelfE", -427, -425, FLOOR, 8, 292, 318, FURN)
box(E, "S5_Island", -455, -441, FLOOR, 5.3, 300, 306, FURN)
box(E, "S5_Counter", -440, -432, FLOOR, 4.3, 312, 314, FURN)
box(E, "S5_Display", -468, -464, 0.5, 3.5, 323, 325, FURN)
box(E, "S5_Display", -436, -432, 0.5, 3.5, 323, 325, FURN)

-- 6 부동산: 가운데 유리 깨짐
front(E, -424, -372, { glass = { { -422, -410 }, { -386, -374 } } })
box(E, "S6_Desk", -414, -408, FLOOR, 3.6, 300, 303, FURN)
box(E, "S6_Desk", -398, -392, FLOOR, 3.6, 300, 303, FURN)
box(E, "S6_Sofa", -390, -380, FLOOR, 3.3, 312, 314.5, FURN)
box(E, "S6_Board", -373, -372.6, 3, 10, 296, 316, SIGN)

-- 뒤 철계단 (동쪽 끝, 뒤벽 바깥 z 285.5..289.5, x −404 → −378 로 오름) + 꼭대기 발판
do
	local x0, y0, x1, y1 = -404, 0.5, -378, ROOFTOP
	local dx, dy = x1 - x0, y1 - y0
	local len = math.sqrt(dx * dx + dy * dy)
	local b = math.atan2(dy, dx)
	local n = Vector3.new(-math.sin(b), math.cos(b), 0)
	local topC = Vector3.new((x0 + x1) / 2, (y0 + y1) / 2, 287.5)
	part(E, "RearStair", CFrame.new(topC - n * 0.4) * CFrame.Angles(0, 0, b), Vector3.new(len, 0.8, 4), DARK)
	box(E, "RearLanding", -378, -372, ROOFTOP - 0.8, ROOFTOP, 285.5, 290, DARK)
end

------------------------------------------------------------------ 버스 정류장 (편의점·분식집 앞 보도, 큰길 쪽)
local B = "BusStop"
for _, p in ipairs({ { -607.8, 328.4 }, { -588.2, 328.4 }, { -607.8, 333.8 }, { -588.2, 333.8 } }) do
	box(B, "Post", p[1] - 0.2, p[1] + 0.2, 0.5, 10.8, p[2] - 0.2, p[2] + 0.2, DARK)
end
-- 지붕 높이 10.8: 9 로 하면 길 찾기가 지붕 밑을 막힌 곳으로 봄 (실제 정류장 약 2.7m 와도 맞음)
box(B, "Roof", -609, -587, 10.8, 11.2, 327.5, 335, GLASS)
box(B, "BackGlass", -607, -601, 1.5, 8, 328.3, 328.6, nil, { glass = true })
box(B, "BackGlass", -595, -589, 1.5, 8, 328.3, 328.6, nil, { glass = true })
box(B, "AdPanel", -608.4, -607.9, 1, 8.5, 328.6, 332.5, SIGN)
box(B, "Bench", -604, -592, 0.5, 2.3, 328.7, 330.1, FURN)
box(B, "Display", -600, -596, 9.3, 10.3, 328.8, 329.2, DARK)
box(B, "RouteBoard", -587, -586.6, 2, 8.5, 332, 334.5, SIGN)
box(B, "SignPole", -611.2, -610.9, 0.5, 10, 333.6, 333.9, DARK)
box(B, "SignPlate", -612.2, -609.9, 8, 10, 333.6, 333.9, SIGN)

-- 버려진 시내버스 (정류장 조금 지나 세탁소 앞 도로, 3° 틀어짐 — 정류장 바로 앞은 도로 웅덩이·풀·잔해 더미와 겹침)
do
	local c = CFrame.new(-548, 0, 345.5) * CFrame.Angles(0, math.rad(3), 0)
	part(B, "Bus_Body", c * CFrame.new(0, 5.85, 0), Vector3.new(36, 9.3, 9), Color3.fromRGB(80, 120, 90))
	for _, w in ipairs({ { -12, -4 }, { -12, 4 }, { 11, -4 }, { 11, 4 } }) do
		part(B, "Bus_Wheel", c * CFrame.new(w[1], 1.2, w[2]), Vector3.new(3.6, 2.4, 1.2), DARK)
	end
end

------------------------------------------------------------------ 배치
root.Parent = workspace

-- 자리 표시 숨김, 가게 1 안 풀 치움
local mk = workspace:FindFirstChild("BuildingPlanMarkers")
local m = mk and mk:FindFirstChild("[보조] 작은 상가 줄 + 버스 정류장")
if m then m.Transparency = 1; m.CanCollide = false; m.CanQuery = false
	for _, d in ipairs(m:GetDescendants()) do if d:IsA("BillboardGui") or d:IsA("SurfaceGui") then d.Enabled = false end end
end
local dr = workspace:FindFirstChild("ShopRow_Site") and workspace.ShopRow_Site:FindFirstChild("Dressing")
local removed = 0
if dr then
	for _, t in ipairs(dr:GetChildren()) do
		if t:IsA("Model") then
			local p = t:GetPivot().Position
			if p.X > -669 and p.X < -535 and p.Z > 289 and p.Z < 323 then t:Destroy(); removed += 1 end
			if p.X > -513 and p.X < -371 and p.Z > 289 and p.Z < 323 then t:Destroy(); removed += 1 end
		end
	end
end
return ("parts %d, removed props %d"):format(count, removed)
