-- 작은 가게 줄 블록아웃 (마을 place, 0-15, 2026-12-09)
-- ⚠ 2026-12-09 사용자 취소 (성당 앞이라 어색) — 기록용으로만 남김
-- Studio execute_luau 로 이 파일 내용을 그대로 실행 → Workspace.SmallShops_Blockout 새로 만듦 (있으면 지우고 다시)
-- 좌표는 전부 월드. 자리: 시청 광장 건물(BT) 북쪽 보도(z −108..−95, 윗면 0.5) 건너편 풀밭 테라스(윗면 0.5).
-- 정면 = 남쪽(+z, 보도 쪽). 북서쪽은 풀 비탈(Sidewalks.Slope)이 올라와서 서쪽 두 칸은 바닥을 올림.
-- x −324..−134 (190), z 뒤벽 바깥 −134 · 앞벽 바깥 −110 (깊이 24). 바닥판은 연석(z −109.1)까지.
-- 가게(서→동): 1 꽃집 −324..−282 (바닥 3.1, 앞 띠 0.8 + 경사) · 2 휴대폰 가게 −282..−246 (뒤 단 1.8, 반 셔터)
--   · 3 치킨집 −246..−208 (불탐, 지붕 구멍) · 4 문구점 −208..−174 · 5 정육점 −174..−134 (냉동 창고)
-- 벽 0.8..14, 지붕판 14..14.8, 난간벽 14.8..17.8. 뒤 철계단 x −200 → −174 (문구점 뒤).

local old = workspace:FindFirstChild("SmallShops_Blockout")
if old then old:Destroy() end
local root = Instance.new("Model")
root.Name = "SmallShops_Blockout"

local GRAY = Color3.fromRGB(163, 162, 165)
local DARK = Color3.fromRGB(90, 90, 95)
local BURNT = Color3.fromRGB(55, 50, 48)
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
local function box(fold, name, x0, x1, y0, y1, z0, z1, color, opts)
	return part(fold, name,
		CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
		Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0)), color, opts)
end
-- z 방향 경사판 (두께 0.8): 윗면이 (zA, yA) ~ (zB, yB) 를 지남, 폭 x0..x1
local function rampZ(fold, name, x0, x1, zA, yA, zB, yB, color)
	local dy, dz = yB - yA, zB - zA
	local len = math.sqrt(dy * dy + dz * dz)
	local up = (dz > 0) and Vector3.new(0, dz, -dy).Unit or Vector3.new(0, -dz, dy).Unit
	local topC = Vector3.new((x0 + x1) / 2, (yA + yB) / 2, (zA + zB) / 2)
	local c = topC - up * 0.4
	return part(fold, name, CFrame.fromMatrix(c, Vector3.new(1, 0, 0), up), Vector3.new(x1 - x0, 0.8, len), color)
end
-- x 방향 경사판 (두께 0.8): 윗면이 (xA, yA) ~ (xB, yB), 폭 z0..z1
local function rampX(fold, name, z0, z1, xA, yA, xB, yB, color)
	local dx, dy = xB - xA, yB - yA
	local len = math.sqrt(dx * dx + dy * dy)
	local b = math.atan2(dy, dx)
	local n = Vector3.new(-math.sin(b), math.cos(b), 0)
	local topC = Vector3.new((xA + xB) / 2, (yA + yB) / 2, (z0 + z1) / 2)
	return part(fold, name, CFrame.new(topC - n * 0.4) * CFrame.Angles(0, 0, b), Vector3.new(len, 0.8, z1 - z0), color)
end

local FLOOR, WALLTOP, ROOFTOP, PARA = 0.8, 14, 14.8, 17.8
local ZB, ZF, ZC = -134, -110, -109.1 -- 뒤벽 바깥, 앞벽 바깥, 연석
local X0, X1 = -324, -134
local S = "Shell"

------------------------------------------------------------------ 껍데기
box(S, "Floor", X0, X1, 0.3, FLOOR, ZB, ZC)

-- 뒷문 {x0, x1, 바닥 높이}
local backDoors = {
	{ -300, -296, 3.1 }, -- 꽃집 (비탈 쪽, 바깥 디딤 경사)
	{ -252, -248, 1.8 }, -- 휴대폰 (뒤 단, 바깥 디딤 경사)
	{ -220, -216, FLOOR }, -- 치킨집
	{ -206, -202, FLOOR }, -- 문구점 (철계단 시작 −200 서쪽)
	{ -150, -146, FLOOR }, -- 정육점 (냉동 창고 동쪽)
}
do
	local cx = X0
	for _, d in ipairs(backDoors) do
		box(S, "BackWall", cx, d[1], FLOOR, WALLTOP, ZB, ZB + 1)
		box(S, "BackDoorHead", d[1], d[2], d[3] + 7.2, WALLTOP, ZB, ZB + 1)
		if d[3] > FLOOR then
			box(S, "BackDoorSill", d[1], d[2], FLOOR, d[3], ZB, ZB + 1)
		end
		cx = d[2]
	end
	box(S, "BackWall", cx, X1, FLOOR, WALLTOP, ZB, ZB + 1)
end
-- 끝벽
box(S, "EndWall", X0, X0 + 1, FLOOR, WALLTOP, ZB + 1, ZF - 1)
box(S, "EndWall", X1 - 1, X1, FLOOR, WALLTOP, ZB + 1, ZF - 1)
-- 칸막이벽
for _, x in ipairs({ -282, -246, -208, -174 }) do
	box(S, "PartyWall", x - 0.5, x + 0.5, FLOOR, WALLTOP, ZB + 1, ZF - 1)
end
-- 지붕 (치킨집 구멍 x −236..−220, z −128..−116)
local HX0, HX1, HZ0, HZ1 = -236, -220, -128, -116
box(S, "Roof", X0, HX0, WALLTOP, ROOFTOP, ZB, ZF)
box(S, "Roof", HX1, X1, WALLTOP, ROOFTOP, ZB, ZF)
box(S, "Roof", HX0, HX1, WALLTOP, ROOFTOP, ZB, HZ0)
box(S, "Roof", HX0, HX1, WALLTOP, ROOFTOP, HZ1, ZF)
-- 난간벽 (뒤는 철계단 꼭대기 x −174..−169 틈)
box(S, "Parapet", X0, X1, ROOFTOP, PARA, ZF - 1, ZF)
box(S, "Parapet", X0, -174, ROOFTOP, PARA, ZB, ZB + 1)
box(S, "Parapet", -169, X1, ROOFTOP, PARA, ZB, ZB + 1)
box(S, "Parapet", X0, X0 + 1, ROOFTOP, PARA, ZB + 1, ZF - 1)
box(S, "Parapet", X1 - 1, X1, ROOFTOP, PARA, ZB + 1, ZF - 1)

-- 앞면: 기둥(양쪽 2) + 간판 띠(10..14) + 채움
local function front(fold, b0, b1, opts)
	opts = opts or {}
	box(fold, "Pier", b0, b0 + 2, FLOOR, WALLTOP, ZF - 1, ZF)
	box(fold, "Pier", b1 - 2, b1, FLOOR, WALLTOP, ZF - 1, ZF)
	box(fold, "SignBand", b0 + 2, b1 - 2, 10, WALLTOP, ZF - 1, ZF, opts.burnt and BURNT or nil)
	if not opts.noSign then
		box(fold, "Sign", b0 + 3, b1 - 3, 10.5, 13.5, ZF, ZF + 0.4, SIGN)
	end
	for _, g in ipairs(opts.glass or {}) do
		box(fold, "Glass", g[1], g[2], FLOOR, 10, ZF - 0.7, ZF - 0.3, nil, { glass = true })
	end
	for _, s in ipairs(opts.shutter or {}) do
		box(fold, "Shutter", s[1], s[2], s[3], 10, ZF - 0.6, ZF - 0.2, DARK)
	end
end

------------------------------------------------------------------ 1 꽃집 (비탈: 앞 띠 0.8 → 경사 → 바닥 3.1)
local F1 = "S1_Flower"
front(F1, -324, -282, { glass = { { -322, -316 } } }) -- 유리 서쪽 조각만 남음
rampZ(F1, "S1_EntryRamp", -323, -282.5, -114, FLOOR, -118.2, 3.1)
box(F1, "S1_Platform", -323, -282.5, FLOOR, 3.1, ZB + 1, -118.2)
rampZ(F1, "S1_BackStep", -300, -296, ZB - 3, 2.6, ZB, 3.1) -- 뒷문 바깥 디딤 (비탈에 묻힘)
box(F1, "S1_FlowerFridge", -323, -320, 3.1, 10, -132, -121, FURN)
box(F1, "S1_WorkTable", -310, -298, 3.1, 6.6, -128, -125, FURN)
box(F1, "S1_Shelf", -285.5, -283, 3.1, 8.6, -132, -121, FURN)
box(F1, "S1_BucketStand", -318, -313, 0.5, 3, -109, -106.5, FURN) -- 보도 위 꽃 양동이 단
part(F1, "S1_StandFallen", CFrame.new(-306, 0.9, -106.8) * CFrame.Angles(0, math.rad(12), 0), Vector3.new(5, 0.8, 2.4), FURN)

------------------------------------------------------------------ 2 휴대폰 가게 (반 셔터 + 뒤 단 1.8)
local F2 = "S2_Phone"
front(F2, -282, -246, { shutter = { { -280, -248, 7 } } }) -- 셔터 7..10 으로 비틀려 올라감, 유리는 다 깨짐
rampZ(F2, "S2_StepRamp", -281.5, -246.5, -120, FLOOR, -122, 1.8)
box(F2, "S2_Platform", -281.5, -246.5, FLOOR, 1.8, ZB + 1, -122)
rampZ(F2, "S2_BackStep", -252, -248, ZB - 3.5, 0.5, ZB, 1.8)
box(F2, "S2_Counter", -276, -258, 1.8, 5.3, -126, -124, FURN)
box(F2, "S2_Table", -275, -269, FLOOR, 4.3, -117, -113.5, FURN)
box(F2, "S2_Table", -261, -255, FLOOR, 4.3, -117, -113.5, FURN)
box(F2, "S2_WallDisplay", -249.5, -247, 1.8, 9.8, -132, -123, FURN)

------------------------------------------------------------------ 3 치킨집 (불탐: 앞 다 뚫림, 간판 없음, 지붕 구멍 아래 잔해)
local F3 = "S3_Chicken"
front(F3, -246, -208, { noSign = true, burnt = true })
box(F3, "S3_FryerCounter", -244.5, -230, FLOOR, 4.3, -133, -130, BURNT)
box(F3, "S3_Rubble", -233, -225, FLOOR, 2.4, -125, -120, BURNT)
part(F3, "S3_FallenRoofChunk", CFrame.new(-224, 2.2, -122) * CFrame.Angles(0, math.rad(20), math.rad(18)), Vector3.new(7, 0.8, 5), BURNT)
box(F3, "S3_TableTipped", -217, -213, FLOOR, 2.2, -128, -125, BURNT)
box(F3, "S3_TableTipped", -242, -238, FLOOR, 2.2, -121, -118, BURNT)
box(F3, "S3_Table", -216, -212, FLOOR, 3.3, -118, -115.5, BURNT)

------------------------------------------------------------------ 4 문구점
local F4 = "S4_Stationery"
front(F4, -208, -174, { glass = { { -206, -198 }, { -184, -176 } } })
box(F4, "S4_Shelf", -202, -200, FLOOR, 6.8, -130, -118, FURN)
box(F4, "S4_Shelf", -192, -190, FLOOR, 6.8, -130, -118, FURN)
box(F4, "S4_WallShelf", -177.5, -175, FLOOR, 8.8, -132, -120, FURN)
box(F4, "S4_Counter", -186, -178, FLOOR, 4.3, -117, -115, FURN)
box(F4, "S4_CapsuleMachine", -186, -182, 0.5, 5, -109, -107, FURN) -- 보도 위 뽑기 기계
box(F4, "S4_CapsuleMachine", -181, -177, 0.5, 5, -109, -107, FURN)

------------------------------------------------------------------ 5 정육점 (유리 + 가운데 문, 냉장 진열대, 냉동 창고)
local F5 = "S5_Butcher"
front(F5, -174, -134, { glass = { { -172, -160 }, { -150, -136 } } })
box(F5, "S5_Showcase", -171, -153, FLOOR, 4.8, -117, -114.5, FURN)
box(F5, "S5_CoolerWallS", -173.5, -168, FLOOR, WALLTOP, -125, -124)
box(F5, "S5_CoolerWallS", -164, -160, FLOOR, WALLTOP, -125, -124)
box(F5, "S5_CoolerDoorHead", -168, -164, 8, WALLTOP, -125, -124)
box(F5, "S5_CoolerWallE", -161, -160, FLOOR, WALLTOP, -133, -125)
box(F5, "S5_HookRail", -156, -140, 9, 9.5, -130, -129.5, DARK)
box(F5, "S5_CutTable", -150, -140, FLOOR, 4.3, -126, -123, FURN)

------------------------------------------------------------------ 뒤 철계단 (문구점 뒤, 뒤벽 바깥 z −138.5..−134.5, x −200 → −174) + 꼭대기 발판
do
	local R = "RearStair"
	rampX(R, "RearStair", -138.5, -134.5, -200, 0.5, -174, ROOFTOP, DARK)
	box(R, "RearLanding", -174, -168, ROOFTOP - 0.8, ROOFTOP, -138.5, -134, DARK)
end

------------------------------------------------------------------ 배치
root.Parent = workspace

-- 자리 표시 숨김
local mk = workspace:FindFirstChild("BuildingPlanMarkers")
local m = mk and mk:FindFirstChild("[보조] 작은 가게 줄")
if m then
	m.Transparency = 1; m.CanCollide = false; m.CanQuery = false
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BillboardGui") or d:IsA("SurfaceGui") then d.Enabled = false end
	end
end
return ("parts %d"):format(count)
