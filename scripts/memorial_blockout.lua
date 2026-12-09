-- 성당 앞 추모 쉼터 블록아웃 (2026-12-09). Studio execute_luau 로 그대로 실행 → 지우고 다시 만듦.
-- 좌표 전부 월드. 땅(풀 테라스) 윗면 0.5, 포장 윗면 0.7.
local old = workspace:FindFirstChild("Memorial_Blockout")
if old then old:Destroy() end
local root = Instance.new("Model")
root.Name = "Memorial_Blockout"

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
local function P(folder, name, x0, x1, y0, y1, z0, z1, color)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Color = color or Color3.fromRGB(163, 162, 165)
	p.Parent = F(folder)
	count += 1
	return p
end

local STONE = Color3.fromRGB(150, 146, 138)
local PAVE = Color3.fromRGB(120, 118, 112)
local WOOD = Color3.fromRGB(105, 82, 60)
local METAL = Color3.fromRGB(80, 82, 84)
local TARP = Color3.fromRGB(70, 95, 120)
local PLANT = Color3.fromRGB(80, 100, 60)

-- 바닥 포장 (광장 + 입구 길 + 쉼터 정자 쪽 이음 길)
P("Paving", "Plaza", -190, -130, 0.5, 0.7, -150, -111, PAVE)
P("Paving", "EntryPath", -166, -154, 0.5, 0.7, -111, -109.1, PAVE)
P("Paving", "EastLink", -130, -126, 0.5, 0.7, -136, -128, PAVE)
P("Paving", "PergolaFloor", -126, -104, 0.5, 0.7, -146, -124, PAVE)

-- 낮은 담 (높이 0.7..2.3, 두께 1). 남쪽은 가운데 입구 x -166..-154 열림, 동쪽은 정자 길 z -136..-128 열림
P("LowWall", "South_W", -191, -168, 0.5, 2.3, -111, -110, STONE)
P("LowWall", "South_E", -152, -129, 0.5, 2.3, -111, -110, STONE)
P("LowWall", "West", -191, -190, 0.5, 2.3, -151, -111, STONE)
P("LowWall", "North", -190, -129, 0.5, 2.3, -151, -150, STONE)
P("LowWall", "East_N", -130, -129, 0.5, 2.3, -150, -136, STONE)
P("LowWall", "East_S", -130, -129, 0.5, 2.3, -128, -111, STONE)
-- 입구 기둥 2 + 서쪽 잔디 쪽 무너진 담 조각
P("LowWall", "GatePier_W", -168, -166, 0.5, 4.5, -111, -109.5, STONE)
P("LowWall", "GatePier_E", -154, -152, 0.5, 4.5, -111, -109.5, STONE)

-- 추모 벽 (북쪽, 남쪽을 봄): 벽 + 갓돌 + 양 끝 기둥 + 촛불 단 + 앞 디딤
P("MemorialWall", "Wall", -178, -142, 0.7, 7.2, -149.6, -148.2, STONE)
P("MemorialWall", "Coping", -178, -142, 7.2, 7.7, -149.9, -147.9, STONE)
P("MemorialWall", "Pier_W", -180, -178, 0.7, 8.5, -150, -147.6, STONE)
P("MemorialWall", "Pier_E", -142, -140, 0.7, 8.5, -150, -147.6, STONE)
P("MemorialWall", "CandleLedge", -177, -143, 0.7, 1.7, -148.2, -146.4, STONE)
P("MemorialWall", "Step", -177, -143, 0.7, 1.0, -146.4, -145.2, STONE)
-- 벽 앞에 쌓인 꽃·인형·촛불 더미 자리 (나중에 Blender 소품)
P("MemorialWall", "Offerings_1", -172, -164, 0.7, 1.5, -145.2, -142.8, PLANT)
P("MemorialWall", "Offerings_2", -158, -150, 0.7, 1.3, -145.2, -143.4, PLANT)

-- 가운데 화단 (마른 나무 한 그루)
P("Planter", "Bed", -166, -154, 0.7, 1.9, -134, -126, STONE)
P("Planter", "DeadTree", -161, -159, 1.9, 13, -131, -129, WOOD)

-- 벤치 (앉는 높이 1.9 = 포장 + 1.2, 등받이 쪽 바깥) — 서쪽 2 · 동쪽 2 · 화단 남쪽 1 (넘어진 것)
local function bench(name, x0, x1, z0, z1, backSide)
	P("Benches", name .. "_Seat", x0, x1, 0.7, 1.9, z0, z1, WOOD)
	if backSide == "W" then
		P("Benches", name .. "_Back", x0, x0 + 0.4, 1.9, 3.7, z0, z1, WOOD)
	elseif backSide == "E" then
		P("Benches", name .. "_Back", x1 - 0.4, x1, 1.9, 3.7, z0, z1, WOOD)
	end
end
bench("Bench_W1", -188.5, -186.5, -142, -136, "W")
bench("Bench_W2", -188.5, -186.5, -126, -120, "W")
bench("Bench_E1", -133.5, -131.5, -146, -140, "E")
bench("Bench_E2", -133.5, -131.5, -124, -118, "E")
P("Benches", "Bench_Fallen", -150, -144, 0.7, 1.5, -121, -119, WOOD)

-- 생존자 쪽지 게시판 (입구 안쪽 동쪽, 북쪽을 봄)
P("NoticeBoard", "Board", -150.4, -143.6, 2.2, 6.5, -114.4, -114, WOOD)
P("NoticeBoard", "Post_W", -151, -150.4, 0.7, 7, -114.4, -113.8, WOOD)
P("NoticeBoard", "Post_E", -143.6, -143, 0.7, 7, -114.4, -113.8, WOOD)

-- 쉼터 정자 (동쪽, 성당 쪽): 기둥 4 + 방수포 지붕(남쪽으로 기움) + 탁자 + 벤치 2
P("Pergola", "Post_NW", -125, -124, 0.7, 9.9, -145, -144, WOOD)
P("Pergola", "Post_NE", -106, -105, 0.7, 9.9, -145, -144, WOOD)
P("Pergola", "Post_SW", -125, -124, 0.7, 8.9, -126, -125, WOOD)
P("Pergola", "Post_SE", -106, -105, 0.7, 8.9, -126, -125, WOOD)
do
	local p = P("Pergola", "Roof", -126, -104, 0, 0.3, -146, -124, TARP)
	local ang = math.atan2(1, 19) -- 북 10 → 남 9
	p.Size = Vector3.new(22, 0.3, 22.4)
	p.CFrame = CFrame.new(-115, 9.65, -135) * CFrame.Angles(ang, 0, 0)
end
P("Pergola", "Table", -119, -111, 0.7, 3.4, -138, -132, WOOD)
P("Pergola", "Bench_N", -119, -111, 0.7, 1.9, -141, -139.4, WOOD)
P("Pergola", "Bench_S", -119, -111, 0.7, 1.9, -130.6, -129, WOOD)
P("Pergola", "Drum", -108, -105, 0.7, 4.5, -129, -126, METAL)

-- 서쪽 잔디 (담 밖): 나무 2 + 넘어진 벤치
P("WestGrass", "Tree1", -211, -208, 0.5, 14, -138, -135, WOOD)
P("WestGrass", "Tree2", -201, -198, 0.5, 12, -122, -119, WOOD)
P("WestGrass", "Bench_Fallen", -207, -201, 0.5, 1.3, -128, -126, WOOD)

root.Parent = workspace
return "parts " .. count
