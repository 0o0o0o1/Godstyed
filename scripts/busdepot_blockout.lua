-- 버스 차고지 블록아웃 (2026-12-09). Studio execute_luau 로 그대로 실행 → 지우고 다시 만듦.
-- 자리: PG 건물 북쪽 빈 보도 (보조 자리 [버스 차고지]). 땅(보도) 윗면 24.5, 북쪽 연석 z −336, 도로 z −362..−337.
-- PG 북쪽 난간 z −267..−266 윗면 37.7, PG 옥상(보스 자리) 36.5. 그 사이 테라스 z −278..−268 윗면 24.5.
-- 결정(사용자): 트인 철지붕 차고 (벽은 허리까지, 북쪽 = 버스 출입구 트임) + 동쪽 끝 2층 사무동 ·
--   가운데 지붕 한 칸(x 210..230) 주저앉아 버스 한 대 깔림, 무너진 지붕판 = 땅→지붕 경사로 ·
--   지붕(윗면 39.5)과 PG 보스 옥상을 무너진 다리로 이음 (x 268..280).
-- 기둥 x 110,130,...,330 (11칸, 칸 폭 20) × z −330(북)·−282(남). 가운데 기둥 없음 (버스가 지나감, 큰 보 깊이 2).
-- 지붕판 38..39.5, 큰 보 밑 36. 사무동 x 331..371, z −330..−290, 1층 24.5..38, 2층 바닥 윗면 39.5 (= 지붕), 2층 지붕 51.
local old = workspace:FindFirstChild("BusDepot_Blockout")
if old then old:Destroy() end
local root = Instance.new("Model")
root.Name = "BusDepot_Blockout"

local folders = {}
local function F(name)
	if not folders[name] then
		local f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		folders[name] = f
	end
	return folders[name]
end

local count = 0
local function setup(p, folder, name, color)
	p.Name = name
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Color = color or Color3.fromRGB(163, 162, 165)
	p.Parent = F(folder)
	count += 1
	return p
end
local function P(folder, name, x0, x1, y0, y1, z0, z1, color)
	local p = Instance.new("Part")
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	return setup(p, folder, name, color)
end
local function R(folder, name, cf, size, color)
	local p = Instance.new("Part")
	p.Size = size
	p.CFrame = cf
	return setup(p, folder, name, color)
end
-- 두 점 사이 판·막대 (w = 옆 폭, h = 두께)
local function Bar(folder, name, a, b, w, h, color)
	local d = (b - a).Magnitude
	return R(folder, name, CFrame.lookAt((a + b) / 2, b), Vector3.new(w, h or w, d), color)
end

local STEEL = Color3.fromRGB(96, 88, 82)
local ROOF = Color3.fromRGB(120, 116, 110)
local CONC = Color3.fromRGB(150, 146, 138)
local WALL = Color3.fromRGB(170, 160, 140)
local BUS = Color3.fromRGB(150, 120, 60)
local MISC = Color3.fromRGB(110, 110, 112)
local WOOD = Color3.fromRGB(120, 95, 65)

local G = 24.5 -- 땅
local XS = {}
for x = 110, 330, 20 do table.insert(XS, x) end
local ZN, ZS = -330, -282 -- 북·남 기둥 줄
local RT, RB = 39.5, 38 -- 지붕판 윗면·밑면
local GB = 36 -- 큰 보 밑면
local CX0, CX1 = 210, 230 -- 무너진 칸
local function inCollapse(x) return x > CX0 - 0.1 and x < CX1 + 0.1 end

------------------------------------------------------------ 바닥 (보도 위 얇은 콘크리트 판)
P("Floor", "Slab", 108, 331, G, G + 0.3, -334, -279, CONC)
P("Floor", "OfficeSlab", 331, 371, G, G + 0.3, -330, -290, CONC)

------------------------------------------------------------ 기둥 + 큰 보 (z 방향) + 테두리 보 (x 방향)
for _, x in ipairs(XS) do
	for _, z in ipairs({ZN, ZS}) do
		local top = GB
		local broken = (z == ZN and (x == CX0 or x == CX1))
		if broken then top = (x == CX0) and 30.5 or 28 end -- 북쪽 두 기둥 끊김
		P("Columns", ("Col_%d_%d"):format(x, -z), x - 0.6, x + 0.6, G + 0.3, top, z - 0.6, z + 0.6, STEEL)
		P("Columns", ("Base_%d_%d"):format(x, -z), x - 1.2, x + 1.2, G + 0.3, G + 0.9, z - 1.2, z + 1.2, CONC)
	end
	if not inCollapse(x) then
		P("Girders", ("GZ_%d"):format(x), x - 0.5, x + 0.5, GB, RB, ZN - 0.6, ZS + 0.6, STEEL)
	end
end
-- 무너진 칸 두 큰 보: 남쪽 끝은 지붕에 붙고 북쪽 끝은 땅으로 (경사로 옆선)
for _, x in ipairs({CX0, CX1}) do
	Bar("Girders", ("GZ_%d_Fallen"):format(x), Vector3.new(x, 36.8, ZS - 4), Vector3.new(x, G + 1.6, ZN - 2), 1, 2, STEEL)
end
for i = 1, #XS - 1 do
	local xa, xb = XS[i], XS[i + 1]
	if not (xa == CX0) then
		P("Girders", ("GX_N_%d"):format(xa), xa + 0.6, xb - 0.6, GB + 0.5, RB, ZN - 0.4, ZN + 0.4, STEEL)
	end
	P("Girders", ("GX_S_%d"):format(xa), xa + 0.6, xb - 0.6, GB + 0.5, RB, ZS - 0.4, ZS + 0.4, STEEL)
end

------------------------------------------------------------ 지붕판 (무너진 칸은 남쪽 띠만 남음) + 채광창 구멍
local SKY = {[150] = true, [270] = true, [310] = true} -- 칸 시작 x: 가운데 채광창 (4×16 구멍, 테두리 턱)
for i = 1, #XS - 1 do
	local xa, xb = XS[i], XS[i + 1]
	if xb == 330 then xb = 331 end -- 사무동 벽까지 붙임 (틈 없이)
	if xa == CX0 then
		P("Roof", "Roof_StripS", xa, xb, RB, RT, ZS - 4, ZS + 1, ROOF) -- 남쪽 띠 (다리 쪽 길)
	elseif SKY[xa] then
		P("Roof", ("Roof_%d_N"):format(xa), xa, xb, RB, RT, ZN - 1, -314, ROOF)
		P("Roof", ("Roof_%d_S"):format(xa), xa, xb, RB, RT, -298, ZS + 1, ROOF)
		P("Roof", ("Roof_%d_W"):format(xa), xa, xa + 8, RB, RT, -314, -298, ROOF)
		P("Roof", ("Roof_%d_E"):format(xa), xb - 8, xb, RB, RT, -314, -298, ROOF)
		P("Roof", ("Sky_%d_RimN"):format(xa), xa + 7.5, xb - 7.5, RT, RT + 1, -314.5, -314, STEEL)
		P("Roof", ("Sky_%d_RimS"):format(xa), xa + 7.5, xb - 7.5, RT, RT + 1, -298, -297.5, STEEL)
	else
		P("Roof", ("Roof_%d"):format(xa), xa, xb, RB, RT, ZN - 1, ZS + 1, ROOF)
	end
end
-- 지붕 끝 낮은 턱 (높이 1.5, 다리 자리 x 268..280 · 무너진 칸 북쪽은 비움)
P("Roof", "Lip_W", 110, 110.6, RT, RT + 1.5, ZN - 1, ZS + 1, STEEL)
P("Roof", "Lip_N_W", 110, CX0, RT, RT + 1.5, ZN - 1, ZN - 0.4, STEEL)
P("Roof", "Lip_N_E", CX1, 331, RT, RT + 1.5, ZN - 1, ZN - 0.4, STEEL)
P("Roof", "Lip_S_W", 110, 268, RT, RT + 1.5, ZS + 0.4, ZS + 1, STEEL)
P("Roof", "Lip_S_E", 280, 331, RT, RT + 1.5, ZS + 0.4, ZS + 1, STEEL)
-- 지붕 위 엄폐물 (승강장 싸움 자리): 환기 장치·물탱크·판넬 더미
P("RoofProps", "Vent1", 124, 132, RT, RT + 4, -322, -316, MISC)
P("RoofProps", "Vent2", 186, 192, RT, RT + 3.5, -300, -290, MISC)
P("RoofProps", "Tank", 296, 304, RT, RT + 7, -322, -314, MISC)
P("RoofProps", "TankLegFrame", 295, 305, RT, RT + 1, -323, -313, STEEL)
P("RoofProps", "PanelStack", 246, 256, RT, RT + 2, -326, -320, ROOF)
P("RoofProps", "Vent3", 316, 322, RT, RT + 3.5, -296, -288, MISC)

------------------------------------------------------------ 무너진 지붕판 = 경사로 (낮은 끝은 땅 속에 묻어 턱 없앰, 땅 z −338 → 남쪽 띠 z −286, 버스 위에 얹힘)
Bar("Collapse", "RoofSlab", Vector3.new(220, G - 0.3, -338), Vector3.new(220, RT - 0.75, ZS - 4), 18.6, 1.5, ROOF)
P("Collapse", "Debris1", 211, 216, G + 0.3, G + 2.3, -337, -333, CONC)
P("Collapse", "Debris2", 224, 230, G + 0.3, G + 1.6, -338, -334.5, CONC)
R("Collapse", "BentPurlin", CFrame.new(214, 27, -322) * CFrame.Angles(0, math.rad(20), math.rad(35)), Vector3.new(0.6, 0.6, 14), STEEL)

------------------------------------------------------------ 버스 (10×11×37, 코를 북쪽 출입구로) — 칸 가운데
local function Bus(name, cx, cz, rotY, h)
	h = h or 11
	R("Buses", name, CFrame.new(cx, G + 0.3 + h / 2, cz) * CFrame.Angles(0, math.rad(rotY or 0), 0), Vector3.new(10, h, 37), BUS)
end
Bus("Bus_140", 140, -309.5, 0)
Bus("Bus_180", 180, -310, 2)
-- 깔린 버스 (2026-12-09 메시 단계에서 고침): 예전 상자(높이 6.2, z −328.5..−291.5)가 지붕판 경사로 위로 3.4 튀어나와
-- 경사로 가운데에 벽이 생겼음. → 코(북쪽)가 납작한 쐐기, 윗면 = 지붕판 밑면 − 0.05 (z −324.5 에서 27.15 → z −287.5 에서 37.5).
P("Buses", "Bus_Crushed_Low", 215, 225, G + 0.3, 27.15, -324.5, -287.5, BUS)
do
	local w = Instance.new("WedgePart") -- 기본 방향: 높은 끝 = +Z (남쪽)
	w.Size = Vector3.new(10, 37.5 - 27.15, 37)
	w.CFrame = CFrame.new(220, (27.15 + 37.5) / 2, -306)
	setup(w, "Buses", "Bus_Crushed_Wedge", BUS)
end
Bus("Bus_280", 280, -309, -1)
Bus("Bus_300_Out", 300, -323, 6) -- 반쯤 빠져나와 도로로 비뚤게

------------------------------------------------------------ 벽: 남·서 허리벽 (높이 6.5) + 남쪽 뒷문 2
local WH = G + 7
P("Walls", "W_West", 108, 109, G + 0.3, WH, ZN, ZS + 1, WALL)
P("Walls", "W_South_1", 109, 158, G + 0.3, WH, ZS + 0.5, ZS + 1.5, WALL)
P("Walls", "W_South_2", 164, 262, G + 0.3, WH, ZS + 0.5, ZS + 1.5, WALL) -- 문 x 158..164
P("Walls", "W_South_3", 268, 331, G + 0.3, WH, ZS + 0.5, ZS + 1.5, WALL) -- 문 x 262..268

------------------------------------------------------------ 정비 구역 (서쪽 칸 110..130, 남쪽 벽 따라 작업대)
P("Shop", "Bench1", 112, 128, G + 0.3, G + 3.3, -286, -283, WOOD)
P("Shop", "Bench2", 192, 206, G + 0.3, G + 3.3, -286, -283, WOOD)
P("Shop", "Bench3", 238, 252, G + 0.3, G + 3.3, -286, -283, WOOD)
P("Shop", "Locker", 112, 115, G + 0.3, G + 7.3, -310, -298, MISC)
P("Shop", "Tires1", 114, 118, G + 0.3, G + 4.3, -325, -321, Color3.fromRGB(40, 40, 42))
P("Shop", "Tires2", 120, 124, G + 0.3, G + 3.3, -327, -323, Color3.fromRGB(40, 40, 42))
P("Shop", "Drums", 312, 318, G + 0.3, G + 3.3, -288, -284, Color3.fromRGB(90, 60, 45))
P("Shop", "LiftPostA", 245, 247, G + 0.3, G + 7.3, -318, -316, STEEL)
P("Shop", "LiftPostB", 253, 255, G + 0.3, G + 7.3, -302, -300, STEEL)

------------------------------------------------------------ 사무동 (x 331..371, z −330..−290)
local OX0, OX1, OZ0, OZ1 = 331, 371, -330, -290
local F1, F2B, F2, R2 = G + 0.3, 38, RT, 51
-- 1층 벽 (서 = 차고 쪽 문 z −312..−306, 북 = 문 x 345..351 + 창, 동 = 창, 남 = 창)
P("Office", "F1_W_a", OX0, OX0 + 1, F1, F2B, OZ0, -312, WALL)
P("Office", "F1_W_b", OX0, OX0 + 1, F1, F2B, -306, OZ1, WALL)
P("Office", "F1_W_top", OX0, OX0 + 1, F1 + 9, F2B, -312, -306, WALL)
P("Office", "F1_N_a", OX0, 345, F1, F2B, OZ0, OZ0 + 1, WALL)
P("Office", "F1_N_b", 351, OX1, F1, F2B, OZ0, OZ0 + 1, WALL)
P("Office", "F1_N_top", 345, 351, F1 + 9, F2B, OZ0, OZ0 + 1, WALL)
P("Office", "F1_E", OX1 - 1, OX1, F1, F2B, OZ0, OZ1, WALL)
P("Office", "F1_S", OX0, OX1, F1, F2B, OZ1 - 1, OZ1, WALL)
-- 2층 바닥 (= 차고 지붕 높이) — 안 계단 구멍 x 362..370, z −318..−298
P("Office", "F2_Floor_a", OX0, 362, F2B, F2, OZ0, OZ1, CONC)
P("Office", "F2_Floor_b", 362, OX1, F2B, F2, OZ0, -318, CONC)
P("Office", "F2_Floor_c", 362, OX1, F2B, F2, -298, OZ1, CONC)
-- 안 계단 (1층 남 → 2층 북): 경사판
Bar("Office", "InStair", Vector3.new(366, F1 - 0.5, -296), Vector3.new(366, F2 - 0.5, -318.5), 7, 1, WOOD)
-- 2층 벽 (서 = 지붕으로 나가는 문 z −312..−306, 동 = 바깥 철계단 문 z −328..−322)
P("Office", "F2_W_a", OX0, OX0 + 1, F2, R2, OZ0, -312, WALL)
P("Office", "F2_W_b", OX0, OX0 + 1, F2, R2, -306, OZ1, WALL)
P("Office", "F2_W_top", OX0, OX0 + 1, F2 + 9, R2, -312, -306, WALL)
P("Office", "F2_E_a", OX1 - 1, OX1, F2, R2, OZ0, -328, WALL)
P("Office", "F2_E_b", OX1 - 1, OX1, F2, R2, -322, OZ1, WALL)
P("Office", "F2_E_top", OX1 - 1, OX1, F2 + 9, R2, -328, -322, WALL)
P("Office", "F2_N", OX0, OX1, F2, R2, OZ0, OZ0 + 1, WALL)
P("Office", "F2_S", OX0, OX1, F2, R2, OZ1 - 1, OZ1, WALL)
P("Office", "Roof", OX0, OX1, R2, R2 + 1, OZ0, OZ1, ROOF)
P("Office", "Parapet", OX0, OX1, R2 + 1, R2 + 3, OZ1 - 1, OZ1, WALL)
-- 사무동 안 소품
P("OfficeProps", "Counter", 336, 350, F1, F1 + 3.5, -318, -315, WOOD)
P("OfficeProps", "KeyBoard", 332, 333, F1 + 3, F1 + 8, -300, -292, WOOD)
P("OfficeProps", "Desk1", 338, 346, F2, F2 + 3, -302, -296, WOOD)
P("OfficeProps", "Desk2", 348, 356, F2, F2 + 3, -320, -314, WOOD)
P("OfficeProps", "Shelf", 332, 335, F2, F2 + 7, -326, -316, MISC)

------------------------------------------------------------ 바깥 철계단 (사무동 동쪽): 땅 z −284 → 꼭대기 발판 z −331..−319
P("OutStair", "Landing", OX1, OX1 + 7, F2 - 1, F2, -331, -319, STEEL)
Bar("OutStair", "Flight", Vector3.new(OX1 + 3.5, G - 0.5, -284), Vector3.new(OX1 + 3.5, F2 - 0.5, -319), 6, 1, STEEL)
P("OutStair", "Rail", OX1 + 6.8, OX1 + 7, F2, F2 + 3.5, -331, -319, STEEL)
for _, z in ipairs({-330.5, -319.5}) do
	P("OutStair", ("Post_%d"):format(-z), OX1 + 6, OX1 + 7, G, F2 - 1, z - 0.5, z + 0.5, STEEL)
end

------------------------------------------------------------ 무너진 다리: 차고 지붕 남쪽 끝 (z −281, 39.5) → PG 난간 윗면 (z −266.5, 37.7) → PG 옥상
local BX = 274
Bar("Bridge", "PlateA", Vector3.new(BX, RT - 0.5, ZS + 1), Vector3.new(BX - 0.8, 37.4, -273), 8, 1, STEEL) -- 처진 판
Bar("Bridge", "PlateB", Vector3.new(BX - 0.8, 37.4, -273), Vector3.new(BX, 38.2, -266.2), 8, 1, STEEL) -- 난간에 걸침
Bar("Bridge", "DebrisRamp", Vector3.new(BX, 37.9, -265.7), Vector3.new(BX, 36.7, -260), 7, 0.8, CONC) -- PG 옥상 쪽으로 내려옴
P("Bridge", "Rail", BX + 3.8, BX + 4, 38, 41, -281, -276, STEEL)
-- 밑 받침 (비계 기둥, 테라스 땅에서)
for _, xz in ipairs({{BX - 3, -274}, {BX + 3, -274}}) do
	P("Bridge", ("Prop_%d"):format(xz[1]), xz[1] - 0.3, xz[1] + 0.3, G, 37, xz[2] - 0.3, xz[2] + 0.3, STEEL)
end
Bar("Bridge", "PropBrace", Vector3.new(BX - 3, G + 1, -274), Vector3.new(BX + 3, 36, -274), 0.3, 0.3, STEEL)

root.Parent = workspace

------------------------------------------------------------ 자리 표시 숨김 + 자리 안 LotDressing 치움 (ServerStorage 에 원래 부모 기록)
local mk = workspace:FindFirstChild("BuildingPlanMarkers")
local m = mk and mk:FindFirstChild("[보조] 버스 차고지")
if m then
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then d.Transparency = 1 end
		if d:IsA("BillboardGui") then d.Enabled = false end
	end
	if m:IsA("BasePart") then m.Transparency = 1 end
end
local store = game.ServerStorage:FindFirstChild("BusDepot_RemovedDressing")
if not store then
	store = Instance.new("Folder")
	store.Name = "BusDepot_RemovedDressing"
	store.Parent = game.ServerStorage
end
local moved = 0
local ld = workspace:FindFirstChild("LotDressing")
if ld then
	for _, lot in ipairs(ld:GetChildren()) do
		for _, item in ipairs(lot:GetChildren()) do
			if item:IsA("Model") or item:IsA("BasePart") then
				local cf, sz
				if item:IsA("Model") then cf, sz = item:GetBoundingBox() else cf, sz = item.CFrame, item.Size end
				local p = cf.Position
				if p.X > 104 and p.X < 384 and p.Z > -340 and p.Z < -277 then
					item:SetAttribute("OrigParent", item.Parent:GetFullName())
					item.Parent = store
					moved += 1
				end
			end
		end
	end
end
return "parts " .. count .. ", 치운 LotDressing " .. moved
