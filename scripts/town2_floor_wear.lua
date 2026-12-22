-- Town2 바닥 통일 4단계: 바닥 낡음 조각 (2026-12-22). docs/handoff/바닥_통일_계획.md "4단계".
--   _G.FW4_STAGE = 1 → 놓기 (있던 것은 지우고 다시, 같은 seed 면 같은 자리) / 0 → 지우기 (폴더째)
--   _G.FW4_SEED  = 41 (바꾸면 자리 전부 새로)
-- 되돌리기 = workspace.Town2_FloorWear 폴더 삭제 (+ 틀 ServerStorage.Town2_FloorWear_Quads). 다른 것은 안 건드림.
-- 판 메시 = 모델 78943830756161 (scripts/floor_wear_quads.py, 칸마다 1×1 판 FW_<아틀라스>_<칸>).
--   그림: wearf·wearg = 주차 빌딩 (texture_ids.json Parking), tarc = 타르로 메운 금·땜질·밝은 먼지·연석 밑 모래 (FloorWear, floor_wear_textures.py).
-- 자리: 위에서 레이 (길 폴더 + 지형만) 로 바닥 높이, 조각마다 3×3 점 평면 맞춤 → 어긋남 > 0.12 이면 줄여서 한 번 더, 안 되면 뺌
--   (연석 턱은 못 넘음 = 일부러). 바닥 + 14 에서 내려 쏜 레이가 다른 것(건물·차·소품·풀)에 먼저 맞으면 뺌.
--   밀도는 math.noise 뭉침 지도로 몰리고 비게, 큰 것 옆에 작은 것. 같은 종류끼리 최소 간격.
-- 재질은 주차 빌딩 parking_place.lua 와 같음: SA AlphaMode Transparency + MeshPart.Transparency .02, 그림자·충돌·쿼리·터치 끔.
local STAGE = _G.FW4_STAGE or 1
local SEED = _G.FW4_SEED or 41
-- _G.FW4_ONLY8C = true → 1~9 단계는 건너뛰고 8c 만 workspace.Town2_FloorWear_8c 에 놓음 (2026-12-22 다듬기 4:
--   씬이 바뀌어 STAGE 1 을 다시 돌리면 레이가 조금 달라져 rng 가 어긋나고 기존 조각 자리가 다 바뀜 → 기존 것은 exports/floor_wear_pieces.txt 로 남기고 8c 만 더함)
local ONLY8C = _G.FW4_ONLY8C
local SS = game:GetService("ServerStorage")
local B = workspace.Town2_Blockout
local ROADS = B["길"]
local old = workspace:FindFirstChild(ONLY8C and "Town2_FloorWear_8c" or "Town2_FloorWear")
if old then old:Destroy() end
if STAGE == 0 then
	local q = SS:FindFirstChild("Town2_FloorWear_Quads")
	if q then q:Destroy() end
	return "지움"
end

-- ---------- 틀 ----------
local Q = SS:FindFirstChild("Town2_FloorWear_Quads")
if not Q then
	local m = game:GetService("InsertService"):LoadAsset(78943830756161)
	Q = m:FindFirstChildWhichIsA("Model") or m
	Q.Name = "Town2_FloorWear_Quads"; Q.Parent = SS
end
local TEX = {
	wearf = { 123335874256624, 115809919445062, 104224641226662 },
	wearg = { 102121780650576, 109073072816262, 76060867367095 },
	tarc = { 106550221459056, 128080062674751, 86315615269555 }, -- 거칠기 2026-12-22 다시 (타르 0.4 → 0.78, 하늘 반사 푸른기)
}
local TPL = {}
local pw = workspace:FindFirstChild("Town2_Parking") and workspace.Town2_Parking:FindFirstChild("ParkingWear_wearf", true)
local SA0 = pw and pw:FindFirstChildOfClass("SurfaceAppearance")
for _, p in Q:GetDescendants() do
	if p:IsA("MeshPart") then
		local atlas = p.Name:match("^FW_(%a+)_")
		local t = TEX[atlas]
		for _, c in p:GetChildren() do c:Destroy() end
		-- Instance.new 로 만든 SA 는 Studio 에서 그림을 안 받음 (2026-12-22 시험: 하얗거나 안 보임) → 주차 빌딩 낡음 조각 SA 를 복제해 맵만 바꿈
		local sa = SA0 and SA0:Clone() or Instance.new("SurfaceAppearance")
		sa.Name = "FloorWearSA"
		sa.ColorMap = "rbxassetid://" .. t[1]; sa.NormalMap = "rbxassetid://" .. t[2]; sa.RoughnessMap = "rbxassetid://" .. t[3]
		sa.AlphaMode = Enum.AlphaMode.Transparency
		sa.Parent = p
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		p.Transparency = 0.02; p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1)
		p.DoubleSided = false
		TPL[p.Name] = p
	end
end

-- ---------- 바닥 레이 ----------
local X0, X1, Z0, Z1 = -600, 900, -2180, -780
local hp = RaycastParams.new()
hp.FilterType = Enum.RaycastFilterType.Include
local inc = { workspace.Terrain }
for _, p in ROADS:GetDescendants() do
	if p:IsA("BasePart") and not p.Name:find("난간") and p.Transparency < 0.5 then table.insert(inc, p) end
end
hp.FilterDescendantsInstances = inc
local op = RaycastParams.new()
op.FilterType = Enum.RaycastFilterType.Exclude
local FOLDER = Instance.new("Folder"); FOLDER.Name = ONLY8C and "Town2_FloorWear_8c" or "Town2_FloorWear"; FOLDER.Parent = workspace -- 처음부터 넣음 (조각은 CanQuery 끔 → 레이에 안 맞음, 덩어리째 넣는 멈춤 없음)
op.FilterDescendantsInstances = { FOLDER, B["잔해띠"] }
op.RespectCanCollide = false

local M = Enum.Material
local CLS = { -- 바닥 종류: road 차도 · walk 보도·광장 · conc 연석 등 · dirt 흙 · grass 풀 · nil 안 됨
	[M.Asphalt] = "road", [M.Pavement] = "walk", [M.Concrete] = "conc", [M.Ground] = "dirt", [M.Mud] = "dirt",
	[M.Grass] = "grass", [M.LeafyGrass] = "grass", [M.Sand] = "dirt", [M.Pebble] = "dirt",
}
local DOWN = Vector3.new(0, -500, 0)
local function floorAt(x, z)
	local r = workspace:Raycast(Vector3.new(x, 300, z), DOWN, hp)
	if not r or r.Normal.Y < 0.94 then return nil end
	local y = r.Position.Y
	local o = workspace:Raycast(Vector3.new(x, y + 14, z), Vector3.new(0, -14.2, 0), op)
	if o and o.Position.Y > y + 0.3 then return nil end -- 위에 다른 것 (건물·차·소품·풀 메시; +14 = 큰 콘크리트 덩어리 안에서 쏘지 않게, 고가 밑면은 더 높음)
	local cls = CLS[r.Material]
	if r.Instance:IsA("BasePart") and r.Instance.Material == M.Grass then cls = "grass" end
	return y, cls, r.Instance
end

-- 3×3 점 평면 맞춤: 가운데 c, 방향 d (u 축), 반폭 hw (u), 반높이 hh (v). ok 이면 (중심 높이, 법선, 종류 목록) 돌려줌
local function fit(cx, cz, d, hw, hh, allow, need)
	local dx, dz = d.X, d.Z
	local px, pz = -dz, dx
	local S, Sx, Sz, Sy, Sxx, Szz, Sxz, Sxy, Szy = 0, 0, 0, 0, 0, 0, 0, 0, 0
	local pts, cnt = {}, {}
	for i = -1, 1 do
		for j = -1, 1 do
			local a, b = i * hw * 0.92, j * hh * 0.92
			local x, z = cx + dx * a + px * b, cz + dz * a + pz * b
			local y, cls = floorAt(x, z)
			if not y or not cls or not allow[cls] then return nil end
			cnt[cls] = (cnt[cls] or 0) + 1
			table.insert(pts, { x - cx, y, z - cz })
			local lx, lz = x - cx, z - cz
			S += 1; Sx += lx; Sz += lz; Sy += y; Sxx += lx * lx; Szz += lz * lz; Sxz += lx * lz; Sxy += lx * y; Szy += lz * y
		end
	end
	if need and (cnt[need] or 0) < 7 then return nil end
	-- y = a + b x + c z (가운데 기준이라 Sx=Sz=0 에 가까움 → 2×2 풀기)
	local my = Sy / S
	local det = Sxx * Szz - Sxz * Sxz
	if math.abs(det) < 1e-6 then return nil end
	local bx = ((Sxy - Sx * my) * Szz - (Szy - Sz * my) * Sxz) / det
	local bz = ((Szy - Sz * my) * Sxx - (Sxy - Sx * my) * Sxz) / det
	local worst = 0
	for _, p in pts do worst = math.max(worst, math.abs(p[2] - (my + bx * p[1] + bz * p[3]))) end
	local tol = (cnt.dirt or 0) + (cnt.grass or 0) == 9 and 0.22 or 0.12 -- 흙만 덮는 조각은 3단계 Rock·Mud 울퉁불퉁 때문에 조금 더 허용
	if worst > tol then return nil end
	if tol > 0.12 then my += worst * 0.5 end -- 들쭉날쭉한 흙에 묻히지 않게 조금 올림
	local n = Vector3.new(-bx, 1, -bz).Unit
	if n.Y < 0.95 then return nil end
	return my, n, cnt
end

-- ---------- 뭉침 지도 ----------
local rng = Random.new(SEED)
local function U(a, b) return a + (b - a) * rng:NextNumber() end
local so = SEED * 13.37
local function patchy(x, z, sc)
	sc = sc or 1
	local v = math.noise(x / (110 * sc), z / (110 * sc), so) + 0.55 * math.noise(x / (37 * sc), z / (37 * sc), so + 7.1) + 0.25 * math.noise(x / 13, z / 13, so + 3.3)
	return v -- 대략 −1..1
end
local function accept(x, z, bias, sc)
	local v = patchy(x, z, sc) + (bias or 0)
	return rng:NextNumber() < math.clamp((v + 0.35) * 1.3, 0.03, 1)
end

-- 같은 종류 최소 간격 (격자 해시)
local HASH = {}
local SPACE = { broad = 0.22, pale = 0.3, grime = 0 } -- 넓은 얼룩·밝은 먼지는 많이 겹쳐도 됨 (겹쳐야 얼룩덜룩), 나머지 0.5
local function far(kind, x, z, r)
	local sp = SPACE[kind] or 0.5
	local H = HASH[kind]
	if not H then H = {}; HASH[kind] = H end
	local g = 16
	local gx, gz = math.floor(x / g), math.floor(z / g)
	for i = -2, 2 do
		for j = -2, 2 do
			local c = H[(gx + i) * 100000 + gz + j]
			if c then
				for _, e in c do
					if (e[1] - x) ^ 2 + (e[2] - z) ^ 2 < ((e[3] + r) * sp) ^ 2 then return false end
				end
			end
		end
	end
	return true
end
local function mark(kind, x, z, r)
	local H = HASH[kind]
	local g = 16
	local k = math.floor(x / g) * 100000 + math.floor(z / g)
	H[k] = H[k] or {}
	table.insert(H[k], { x, z, r })
end

-- ---------- 놓기 ----------
local WARM = { tar = Color3.new(1, .88, .72), patch = Color3.new(1, .92, .8) } -- 2026-12-22: 타르가 하늘을 비춰 푸르게 보여 따뜻하게 (+ tarc 타르 거칠기 0.4 → 0.78, 바탕색 22,21,20 → 32,27,21)
local LAYER = { pale = 1, broad = 0, grime = 1, sand = 1, dust = 2, puddle = 2, oil = 3, tire = 3, tar = 3, patch = 2, moss = 3, debris = 4 }
-- 주의 (2026-12-22 시험): DataModel 밖 폴더에 모은 뒤 폴더째 넣으면 SurfaceAppearance 그림이 안 받아짐 (안 보임).
--   그래서 묶음 폴더를 먼저 workspace 안에 넣고 조각을 하나씩 넣음.
local function newChunk() local f = Instance.new("Folder"); f.Name = "조각"; f.Parent = FOLDER; return f end
local chunk, chunkN, total, byKind = newChunk(), 0, 0, {}
local reject = {}
local function flush(last)
	if chunkN > 0 then chunk = newChunk(); chunkN = 0 end
	task.wait()
end
local DIM = { pale = { 0.5, 0.82 }, sand = { 0.68, 0.95 } }
local function put(kind, atlas, cell, x, z, d, w, h, allow, need, flipZ)
	if not far(kind, x, z, math.max(w, h)) then reject.near = (reject.near or 0) + 1; return false end
	local y, n = fit(x, z, d, w / 2, h / 2, allow, need)
	if not y then
		w, h = w * 0.7, h * 0.7
		y, n = fit(x, z, d, w / 2, h / 2, allow, need)
		if not y then reject[kind] = (reject[kind] or 0) + 1; return false end
	end
	local ax = (d - n * d:Dot(n)).Unit
	local az = ax:Cross(n)
	if flipZ then ax, az = -ax, -az end -- 판을 Y 축으로 180° (이미지 아래 쪽 바꿈)
	local p = TPL[("FW_%s_%d"):format(atlas, cell)]:Clone()
	p.Size = Vector3.new(w, 0.05, h)
	local dim = DIM[kind]
	if dim then local g = U(dim[1], dim[2]); p:FindFirstChildOfClass("SurfaceAppearance").Color = Color3.new(g, g * U(.97, 1), g * U(.93, 1)) end -- 밝은 것은 조각마다 밝기 다르게 (같은 모양 흰 얼룩이 줄지어 튀지 않게)
	if WARM[kind] then p:FindFirstChildOfClass("SurfaceAppearance").Color = WARM[kind] end -- 타르 푸른기 덜기 (rng 안 씀 = 자리 그대로)
	p.CFrame = CFrame.fromMatrix(Vector3.new(x, y, z) + n * (0.04 + 0.012 * LAYER[kind]), ax, n, az)
	p.Name = kind
	p.Parent = chunk
	chunkN += 1; total += 1; byKind[kind] = (byKind[kind] or 0) + 1
	mark(kind, x, z, math.max(w, h))
	if chunkN >= 400 then flush() end
	return true
end
local function rdir() local a = U(0, math.pi * 2); return Vector3.new(math.cos(a), 0, math.sin(a)) end
local function pick(t) return t[rng:NextInteger(1, #t)] end
local function sz(lo, hi) return lo + (hi - lo) * rng:NextNumber() ^ 2.2 end -- 작은 것 많고 큰 것 드물게

local ANY = { road = true, walk = true, conc = true, dirt = true }
local ANYG = { road = true, walk = true, conc = true, dirt = true, grass = true }
local ROADONLY = { road = true }
local WALKISH = { walk = true, dirt = true, conc = true }

-- 차도 파트 (길 폴더의 Asphalt) — 축·범위
local road = {}
local roadArea = 0
for _, p in ROADS:GetDescendants() do
	if p:IsA("BasePart") and p.Material == M.Asphalt and p.Size.X > 1 then
		local alongX = p.Size.X >= p.Size.Z
		table.insert(road, { p = p, top = p.Position.Y + p.Size.Y / 2, cx = p.Position.X, cz = p.Position.Z, hx = p.Size.X / 2, hz = p.Size.Z / 2,
			ax = alongX and Vector3.xAxis or Vector3.zAxis, area = p.Size.X * p.Size.Z })
		roadArea += p.Size.X * p.Size.Z
	end
end
local function inArea(x, z) return x > X0 and x < X1 and z > Z0 and z < Z1 end
local function roadPoint()
	local t = rng:NextNumber() * roadArea
	for _, r in road do
		t -= r.area
		if t <= 0 then return r, r.cx + U(-r.hx, r.hx), r.cz + U(-r.hz, r.hz) end
	end
	local r = road[#road]; return r, r.cx, r.cz
end

local function progress(name, i, n) print(("PGT|%s|%d|%d|%s"):format("바닥 낡음 조각", i, n, name)) end
local STEPS, step = 11, 0
local function stepDone(name) step += 1; progress(name, step, STEPS) end

if not ONLY8C then
-- 1) 연석 밑 모래·먼지 띠: 차도 긴 가장자리를 따라 걸으며, 바깥 0.6 이 차도보다 0.3+ 높으면(연석) 차도 쪽에 띠.
--    tarc 14~15 (밝은 모래, 이미지 아래 = 진한 쪽) 의 진한 변을 연석에 붙임 (주차 wearg 흙때는 아스팔트 위에서 안 보여 바꿈). 뭉침 지도 따라 끊기고 이어짐, 띠 앞에 부스러기·흙먼지 딸림.
for _, r in road do
	local alongX = r.ax == Vector3.xAxis
	local len = alongX and r.hx or r.hz
	local hw = alongX and r.hz or r.hx
	for _, side in { -1, 1 } do
		local t = -len + U(0, 4)
		while t < len do
			local ex = alongX and r.cx + t or r.cx + side * hw
			local ez = alongX and r.cz + side * hw or r.cz + t
			local w = U(6, 16)
			if inArea(ex, ez) and accept(ex, ez, 0.25, 0.6) then
				local oy = floorAt(alongX and ex or ex + side * 0.6, alongX and ez + side * 0.6 or ez)
				if oy and oy > r.top + 0.3 then
					local h = U(2.6, 5.5) * (0.75 + 0.5 * math.max(0, patchy(ex, ez, 0.5))) -- 모래는 칸 아래 절반에만 있어 실제 띠 폭 ≈ h × .45
					local inx, inz = alongX and 0 or -side, alongX and -side or 0 -- 차도 안쪽 방향
					local cx, cz = ex + inx * (h / 2 + 0.02), ez + inz * (h / 2 + 0.02)
					-- 판 Z 축 = ax × n = 연석 반대(차도 안쪽)가 되도록 d 방향 고름: 이미지 아래(−Z)가 연석 쪽
					local d = r.ax
					local az = d:Cross(Vector3.yAxis)
					local flip = (az.X * inx + az.Z * inz) < 0
					if put("sand", "tarc", rng:NextInteger(14, 15), cx, cz, d, w, h, ROADONLY, nil, flip) then
						for _ = 1, rng:NextInteger(0, 3) do
							local e = U(1.5, 5)
							local fx, fz = cx + d.X * U(-w / 2, w / 2) + inx * U(0.5, 4), cz + d.Z * U(-w / 2, w / 2) + inz * U(0.5, 4)
							if rng:NextNumber() < 0.55 then put("debris", "wearg", rng:NextInteger(12, 15), fx, fz, rdir(), e, e * U(.6, 1), ANY)
							else put("pale", "tarc", 13, fx, fz, rdir(), e * 1.8, e * U(.7, 1.1), ANY) end
						end
					end
				end
			end
			t += w * U(0.55, 1.1)
		end
	end
	task.wait()
end
flush(); stepDone("연석 밑 모래 띠")

-- 2) 타르로 메운 금: 차도만. 70% 길 방향(세로 이음), 20% 가로, 10% 아무 방향. 길이 6~20, 폭 = 길이 × .32. 뭉쳐서 한 자리에 여러 줄.
local function tarAt(r, x, z)
	local d = rng:NextNumber() < 0.7 and r.ax or (rng:NextNumber() < 0.67 and r.ax:Cross(Vector3.yAxis) or rdir())
	local a = U(-0.18, 0.18); d = Vector3.new(d.X * math.cos(a) - d.Z * math.sin(a), 0, d.X * math.sin(a) + d.Z * math.cos(a))
	local L = sz(6, 22)
	if rng:NextNumber() < 0.12 then
		local s = sz(3.5, 9); return put("patch", "tarc", 12, x, z, r.ax, s, s * U(.8, 1.2), ROADONLY, "road")
	end
	return put("tar", "tarc", rng:NextInteger(0, 11), x, z, d, L, L * U(.28, .38), ROADONLY, "road")
end
local n, tries = 0, 0
while n < 620 and tries < 9000 do
	tries += 1
	local r, x, z = roadPoint()
	if inArea(x, z) and accept(x, z, 0.05, 0.8) then
		if tarAt(r, x, z) then
			n += 1
			for _ = 1, rng:NextInteger(0, 2) do
				if tarAt(r, x + U(-14, 14), z + U(-14, 14)) then n += 1 end
			end
		end
	end
	if tries % 300 == 0 then task.wait() end
end
flush(); stepDone("타르 금")

-- 3) 기름 (차도 위주, 길가에 몰림) + 방울
n, tries = 0, 0
while n < 380 and tries < 8000 do
	tries += 1
	local r, x, z = roadPoint()
	local alongX = r.ax == Vector3.xAxis
	if rng:NextNumber() < 0.6 then -- 길가 쪽으로 당김 (세워 둔 차 자리)
		if alongX then z = r.cz + (rng:NextNumber() < .5 and -1 or 1) * (r.hz - U(2, 7)) else x = r.cx + (rng:NextNumber() < .5 and -1 or 1) * (r.hx - U(2, 7)) end
	end
	if inArea(x, z) and accept(x, z, 0, 0.7) then
		local s = sz(2.5, 9)
		if put("oil", "wearf", rng:NextInteger(0, 3), x, z, rdir(), s, s * U(.6, 1), { road = true, walk = true, conc = true }) then
			n += 1
			for _ = 1, (rng:NextNumber() < .4 and 1 or 0) do
				local e = s * U(.25, .5)
				if put("oil", "wearf", rng:NextInteger(0, 3), x + U(-1, 1) * s, z + U(-1, 1) * s, rdir(), e, e, { road = true, walk = true, conc = true }) then n += 1 end
			end
		end
	end
	if tries % 300 == 0 then task.wait() end
end
flush(); stepDone("기름")

-- 4) 타이어 자국 (차도, 길 방향 ±12°)
n, tries = 0, 0
while n < 170 and tries < 5000 do
	tries += 1
	local r, x, z = roadPoint()
	if inArea(x, z) and accept(x, z, -0.05, 1.2) then
		local a = U(-0.21, 0.21); local d = r.ax
		d = Vector3.new(d.X * math.cos(a) - d.Z * math.sin(a), 0, d.X * math.sin(a) + d.Z * math.cos(a))
		if put("tire", "wearf", rng:NextInteger(8, 11), x, z, d, sz(9, 26), U(3, 5.5), ROADONLY, "road") then n += 1 end
	end
	if tries % 300 == 0 then task.wait() end
end
flush(); stepDone("타이어 자국")

-- 5~8) 어디나 (차도·보도·연석·흙, 평평하면 경계를 가로지름): 넓은 얼룩 · 흙먼지 · 웅덩이 · 부스러기
local function anyPoint(roadShare)
	if rng:NextNumber() < (roadShare or 0.45) then local _, x, z = roadPoint(); return x, z end
	return U(X0, X1), U(Z0, Z1)
end
local function scatter(kind, atlas, cells, want, lo, hi, allow, bias, after, roadShare)
	local c, tr = 0, 0
	while c < want and tr < want * 60 do
		tr += 1
		local x, z = anyPoint(roadShare)
		if accept(x, z, bias, 1) then
			local s = sz(lo, hi)
			if put(kind, atlas, pick(cells), x, z, rdir(), s, s * U(.55, 1), allow) then
				c += 1
				if after then c += after(x, z, s) end
			end
		end
		if tr % 300 == 0 then task.wait() end
	end
	return c
end
local small = function(x, z, s) -- 큰 것 옆에 작은 것
	local k = 0
	for _ = 1, rng:NextInteger(1, 3) do
		local e = U(1.5, 5); local a, b = x + U(-.7, .7) * s, z + U(-.7, .7) * s
		if rng:NextNumber() < .5 then k += put("debris", "wearg", rng:NextInteger(12, 15), a, b, rdir(), e, e * U(.6, 1), ANYG) and 1 or 0
		else k += put("dust", "wearf", rng:NextInteger(14, 15), a, b, rdir(), e * 1.5, e, ANY) and 1 or 0 end
	end
	return k
end
-- 2026-12-22 화면 색 재기: 3.9k 개로는 기준 화면 덮임 ≈ 1% (밝기 79 → 78) → 넓은 얼룩은 크게·많이·겹쳐 (어두운 그림이라 보도·연석·흙 위만),
--   차도는 밝은 먼지(tarc 13)를 크게. 어두운 주차 그림은 아스팔트(화면 밝기 ≈ 79)와 색이 같아 차도에서 안 보임.
scatter("broad", "wearg", { 4, 5, 6, 7 }, 900, 15, 45, WALKISH, 0.1, small, 0); flush(); stepDone("넓은 얼룩")
scatter("dust", "wearf", { 14, 15 }, 300, 4, 16, ANY, 0, nil); scatter("pale", "tarc", { 13, 13, 14, 15 }, 700, 10, 34, ANY, 0.05, nil, 0.7); flush(); stepDone("흙먼지")
scatter("puddle", "wearf", { 4, 5, 6, 7 }, 240, 3, 15, { road = true, walk = true, dirt = true, conc = true }, -0.05, nil); flush(); stepDone("웅덩이 자국")
scatter("debris", "wearg", { 12, 13, 14, 15 }, 380, 2, 8, ANYG, 0, nil); flush(); stepDone("부스러기")

-- 8b) 보도 얼룩: 보도는 폭이 좁아 큰 얼룩이 안 들어감 → 보도 파트 안에서 보도 폭에 맞춰 (어두운 주차 그림은 보도 화면 밝기 ≈ 89 에서 보임)
do
	local ws = {}
	for _, p in ROADS:GetDescendants() do
		if p:IsA("BasePart") and p.Material == M.Pavement then table.insert(ws, p) end
	end
	local c, tr = 0, 0
	while c < 520 and tr < 12000 do
		tr += 1
		local p = ws[rng:NextInteger(1, #ws)]
		local x, z = p.Position.X + U(-.5, .5) * p.Size.X, p.Position.Z + U(-.5, .5) * p.Size.Z
		if inArea(x, z) and accept(x, z, 0.1, 0.7) then
			local s = sz(3, 11)
			local kind = rng:NextNumber() < 0.6 and "broad" or "dust"
			local ok = kind == "broad" and put("broad", "wearg", rng:NextInteger(4, 7), x, z, rdir(), s, s * U(.5, .9), WALKISH)
				or kind == "dust" and put("dust", "wearf", rng:NextInteger(14, 15), x, z, rdir(), s, s * U(.6, 1), WALKISH)
			if ok then c += 1 end
		end
		if tr % 400 == 0 then task.wait() end
	end
end
flush()

-- 9) 보도 이끼·찌든 때 (보도·흙 쪽, 보도 바깥 가장자리 근처)
local walks = {}
for _, p in ROADS:GetDescendants() do
	if p:IsA("BasePart") and p.Material == M.Pavement then table.insert(walks, p) end
end
n, tries = 0, 0
while n < 170 and tries < 6000 do
	tries += 1
	local p = pick(walks)
	local x, z = p.Position.X + U(-.5, .5) * p.Size.X, p.Position.Z + U(-.5, .5) * p.Size.Z
	if inArea(x, z) and accept(x, z, 0, 0.8) then
		local s = sz(1.5, 7)
		if put("moss", "wearf", rng:NextInteger(12, 13), x, z, rdir(), s, s * U(.5, 1), WALKISH) then n += 1 end
	end
	if tries % 300 == 0 then task.wait() end
end
flush(); stepDone("보도 이끼")
end -- not ONLY8C

-- 8c) 보도 길쭉한 물때·찌든 때 (다듬기 4, 2026-12-22): 8b 조각은 작아 멀리서 보도가 깨끗한 밝은 띠로 보임 →
--   보도 파트를 따라 걸으며 보도 폭 0.7~1.0 × 길이 2~4배 의 넓은 얼룩(wearg 4~7, kind grime)을 뭉침 지도로 이어 붙임.
--   연석(차도) 쪽에 좁은 얼룩을 한 겹 더 (빗물 흐른 자국 = 더 진함), 건물 쪽엔 흙먼지(wearf 14~15).
--   자기 rng(SEED+800) 만 씀 → 1~9 단계 조각 자리는 그대로. grime 은 간격 검사 안 함 (걸으며 이어 붙여 겹침이 일부러).
do
	local r8 = Random.new(SEED + 800)
	local function V(a, b) return a + (b - a) * r8:NextNumber() end
	local so8 = so + 50.5
	local function streaky(x, z)
		return math.noise(x / 70, z / 70, so8) + 0.5 * math.noise(x / 23, z / 23, so8 + 2.2)
	end
	local TH = _G.FW4_GRIME_TH or 0 -- 낮출수록 많이 덮음
	local KMAX = _G.FW4_GRIME_K or 3 -- 2026-12-22 시험: SA 색을 어둡게 해도 그림 알파가 옅어 거의 안 변함 → 거의 같은 자리에 다른 칸을 2~KMAX 겹 쌓아 진하게 (1−(1−a)^k)
	local STK = _G.FW4_GRIME_STK or 0.25 -- 뭉침이 TH + STK 넘는 곳은 한 겹 더 (진한 자리와 빈 자리 대비)
	local ws = {}
	for _, p in ROADS:GetDescendants() do
		if p:IsA("BasePart") and p.Material == M.Pavement then table.insert(ws, p) end
	end
	table.sort(ws, function(a, b) return a.Position.X + a.Position.Z * 0.001 < b.Position.X + b.Position.Z * 0.001 end)
	local cnt, curbN, dustN, walked, covered, stackN = 0, 0, 0, 0, 0, 0
	for _, p in ws do
		local alongX = p.Size.X >= p.Size.Z
		local L0 = alongX and p.Size.X or p.Size.Z
		local W0 = alongX and p.Size.Z or p.Size.X
		local u = alongX and Vector3.xAxis or Vector3.zAxis
		local v = alongX and Vector3.zAxis or Vector3.xAxis
		local c0 = p.Position
		-- 연석(차도) 쪽: 긴 변 바깥 2·5 스터드를 세 군데 재서 차도이거나 더 낮은 쪽
		local score = 0
		for _, k in { -0.35, 0, 0.35 } do
			for _, sgn in { 1, -1 } do
				for _, off in { 2, 5 } do
					local q = c0 + u * (k * L0) + v * sgn * (W0 / 2 + off)
					local y, cls = floorAt(q.X, q.Z)
					local s = 0
					if cls == "road" then s += 2 elseif y and y < c0.Y + p.Size.Y / 2 - 0.3 then s += 1 end
					score += s * sgn
				end
			end
		end
		local curb = score > 0 and 1 or score < 0 and -1 or (r8:NextNumber() < .5 and 1 or -1)
		local We = math.min(W0, V(14, 24))
		local t = -L0 / 2 + V(0, 8)
		while t < L0 / 2 - 3 do
			local q = c0 + u * t
			if inArea(q.X, q.Z) then walked += 1 end
			local sv = streaky(q.X, q.Z)
			if sv > TH and inArea(q.X, q.Z) then
				local L = math.min(We * V(2, 4), L0 / 2 - t + 4)
				local w = We * V(.7, 1)
				local lat = (W0 - w) / 2 * V(-.6, .6)
				local m = c0 + u * (t + L / 2) + v * lat
				local a = math.rad(V(-3, 3))
				local d = u * math.cos(a) + v * math.sin(a)
				if L > 6 and put("grime", "wearg", r8:NextInteger(4, 7), m.X, m.Z, d, L, w, WALKISH, nil, r8:NextNumber() < .5) then
					cnt += 1; covered += L
					for _ = 2, r8:NextInteger(2, KMAX) do -- 같은 자리에 겹 (다른 칸·뒤집기·크기 ±5%·0.3 어긋남)
						local mm = m + u * V(-.3, .3) + v * V(-.3, .3)
						if put("grime", "wearg", r8:NextInteger(4, 7), mm.X, mm.Z, d, L * V(.95, 1.05), w * V(.95, 1.05), WALKISH, nil, r8:NextNumber() < .5) then stackN += 1 end
					end
					if sv > TH + STK then -- 진한 자리: 다른 칸·뒤집기로 한 겹 더 (같은 모양 겹침 피함)
						local L3, w3 = L * V(.5, .85), w * V(.55, .9)
						local m4 = c0 + u * (t + L / 2 + V(-.2, .2) * L) + v * (lat + (W0 - w3) / 2 * V(-.3, .3))
						if put("grime", "wearg", r8:NextInteger(4, 7), m4.X, m4.Z, d, L3, w3, WALKISH, nil, r8:NextNumber() < .5) then stackN += 1 end
					end
					if r8:NextNumber() < (_G.FW4_GRIME_CURB or 0.9) then -- 연석 쪽 진한 줄
						local w2 = W0 * V(.22, .4)
						local L2 = L * V(.5, .9)
						local m2 = c0 + u * (t + L / 2 + V(-.2, .2) * L) + v * curb * (W0 / 2 - w2 / 2 - V(.2, .8))
						if put("grime", "wearg", r8:NextInteger(4, 7), m2.X, m2.Z, u, L2, w2, WALKISH, nil, r8:NextNumber() < .5) then curbN += 1 end
					end
					if r8:NextNumber() < 0.5 then -- 건물 쪽 흙먼지
						local s2 = V(4, 9)
						local m3 = c0 + u * (t + V(0, 1) * L) - v * curb * (W0 / 2 - s2 / 2 - V(.3, 1.5))
						if put("dust", "wearf", r8:NextInteger(14, 15), m3.X, m3.Z, u, s2, s2 * V(.5, .9), WALKISH, nil, r8:NextNumber() < .5) then dustN += 1 end
					end
					t += L * V(.6, .95)
				else
					t += V(4, 8)
				end
			else
				t += V(6, 14)
			end
		end
		task.wait()
	end
	_G.FW4_GRIME_INFO = ("grime %d stack %d curb %d dust %d streaklen %d steps %d"):format(cnt, stackN, curbN, dustN, covered, walked)
end
flush(); stepDone("보도 긴 얼룩")

stepDone("끝")
print("PGT|바닥 낡음 조각|end")
local parts = {}
for k, v in byKind do table.insert(parts, k .. " " .. v) end
local rj = {}
for k, v in reject do table.insert(rj, k .. " " .. v) end
table.sort(parts); table.sort(rj)
return ("조각 %d · %s\n뺀 것: %s"):format(total, table.concat(parts, " · "), table.concat(rj, " · "))
