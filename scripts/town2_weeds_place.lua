-- Town2 ⑦-3b 2번 틈 잡초 (Kit7: 민들레·풀 무더기 10종) 깔기. 마을 place 82342558870429.
-- 키트: scripts/sidewalk_weeds_build.py + sidewalk_weeds_blender.py → 모델 94962769676816, 원본 ServerStorage.Assets.SidewalkWeeds7
--   (SA AlphaMode Transparency, 그림자 끔, 텍스처 exports/texture_ids.json "Weeds7").
-- 결과: Workspace.Town2_Props.SidewalkWeeds7 (다시 돌리면 지우고 같은 시드로 새로). 속성 Weed = 자리 종류 (X 교차점, G 줄눈, M 빠진 판, E 손상 판 가장자리, K 연석 쪽).
-- 대상: MaterialVariant "Town2_Sidewalk" **Part** (회전 0) 만, Union 9개 뺌 (격자 +0.75 어긋남).
-- 줄눈 (파트마다, Kit5 와 같은 표): x = xmax − U[i] − 10k, z = zmax − V[j] − 10m.
-- 자리: 줄눈 교차점 (기본 확률 낮게, 이웃 판이 Kit5 손상이면 크게), 줄눈 한가운데 (Weed_Line 을 줄눈 방향으로),
--   빠진 판(M) 흙 안, 들린(L)/깨진(B) 판 가장자리 틈, 연석 쪽 파트 가장자리. 잡초 구간 / 깨끗한 구간 번갈아 (뭉침).
-- 놓기: 뿌리 = (x, 보도 윗면, z), CFrame = CFrame.new(뿌리) * 회전Y * CFrame.new(off * s) (off = kit7_mesh.json, s = 크기 배율).
-- 시험: _G.WD7 = { ONLY = {"큰길 동서 보도"}, CLIP = {x0=-900, x1=-456} } 후 실행, 전체는 _G.WD7 = nil.
-- Studio 소스: ServerStorage.WD7_PlaceSrc (StringValue) → `_G.WD7 = {...}; return loadstring(game.ServerStorage.WD7_PlaceSrc.Value)()` (파일 고치면 같이).
local ONLY, CLIP = nil, nil
local SEED = 20261218
-- 확률 (2026-12-12 첫 시험 큰길 801개·삼각형 5만 → 전체 약 9천개라 너무 많아 낮춤)
local C = {
	PX = 0.03,       -- 교차점 기본 확률 (잡초 구간 안)
	PX_DMG = 0.16,   -- 이웃 판에 Kit5 손상(M/L/B) 이 있을 때 교차점 확률 (처음 0.45)
	PG = 0.02,       -- 줄눈 한가운데 (Line) 기본 확률
	PG_DMG = 0.10,   -- 손상 판 가장자리 변마다 (처음 0.30)
	PM = 0.45,       -- 빠진 판 흙 안에 잡초가 날 확률 (나면 1~2 개, 처음 0.75)
	PK = 0.04,       -- 연석 쪽 가장자리
	CLEAN_MUL = 0.15, -- 깨끗한 구간에서 확률 배율 (손상 근처는 제외)
	NEAR = 4,        -- 같은 변형끼리 최소 거리
	MIN_GAP = 0.55,  -- 아무 잡초끼리 최소 거리
	EDGE = 0.45,     -- 파트 가장자리에서 띄울 거리
}
-- _G.WD7 = { ONLY = {...}, CLIP = {x0, x1}, PX_DMG = 0.2, ... } 로 아무 값이나 바꿈
if _G.WD7 then
	ONLY = _G.WD7.ONLY; CLIP = _G.WD7.CLIP
	for k, v in _G.WD7 do if C[k] ~= nil then C[k] = v end end
end
local PX, PX_DMG, PG, PG_DMG, PM, PK, CLEAN_MUL = C.PX, C.PX_DMG, C.PG, C.PG_DMG, C.PM, C.PK, C.CLEAN_MUL
local NEAR, MIN_GAP, EDGE = C.NEAR, C.MIN_GAP, C.EDGE
local SEG_WEED = { 10, 36 }
local SEG_CLEAN = { 8, 30 }

local U = { -0.03, 1.815, 3.85, 5.89, 7.94, 9.97 }
local V = { -0.02, 1.97, 3.975, 5.975, 7.97, 9.98 }
-- off (kit7_mesh.json, Roblox 지역 bbox 가운데 − 뿌리), tris = 삼각형 수
local OFF = {
	Weed_Dand_A = Vector3.new(-0.1266, 0.1256, -0.0777),
	Weed_Dand_B = Vector3.new(0.0874, 0.0802, -0.1452),
	Weed_Dand_C = Vector3.new(0.0184, 0.0218, 0.0054),
	Weed_Dand_F = Vector3.new(-0.0235, 0.0581, 0.0435),
	Weed_Grass_A = Vector3.new(-0.0277, 0.2998, -0.0054),
	Weed_Grass_B = Vector3.new(0.044, 0.1658, -0.0123),
	Weed_Grass_C = Vector3.new(-0.0431, 0.1919, 0.063),
	Weed_Line_A = Vector3.new(-0.0038, 0.1965, 0.0184),
	Weed_Line_B = Vector3.new(-0.0564, 0.0947, 0.1042),
	Weed_Mix_A = Vector3.new(-0.0062, 0.2154, -0.0311),
}
local TRIS = { Weed_Dand_A = 72, Weed_Dand_B = 60, Weed_Dand_C = 48, Weed_Dand_F = 64, Weed_Grass_A = 72,
	Weed_Grass_B = 56, Weed_Grass_C = 64, Weed_Line_A = 72, Weed_Line_B = 56, Weed_Mix_A = 72 }
local kit = game:GetService("ServerStorage").Assets.SidewalkWeeds7
for _, p in kit:GetChildren() do
	if p:IsA("MeshPart") then p.DoubleSided = false end
end

-- 자리별 변형 (가중치)
local POOL = {
	X = { { "Weed_Dand_A", 1 }, { "Weed_Dand_B", 1.2 }, { "Weed_Dand_C", 1.4 }, { "Weed_Dand_F", 0.5 },
		{ "Weed_Grass_A", 1.1 }, { "Weed_Grass_B", 1.3 }, { "Weed_Grass_C", 0.8 }, { "Weed_Mix_A", 0.9 } },
	G = { { "Weed_Line_A", 1 }, { "Weed_Line_B", 1.6 }, { "Weed_Grass_B", 0.5 } },
	M = { { "Weed_Dand_A", 1.3 }, { "Weed_Dand_F", 0.9 }, { "Weed_Grass_A", 1.2 }, { "Weed_Grass_C", 1 }, { "Weed_Mix_A", 1.2 } },
	E = { { "Weed_Line_A", 1 }, { "Weed_Line_B", 1.2 }, { "Weed_Grass_B", 0.8 }, { "Weed_Dand_C", 0.7 } },
	K = { { "Weed_Line_A", 1.2 }, { "Weed_Line_B", 1 }, { "Weed_Grass_B", 0.8 }, { "Weed_Grass_A", 0.5 } },
}
local LINE = { Weed_Line_A = true, Weed_Line_B = true }

local props = workspace.Town2_Props
do local o = props:FindFirstChild("SidewalkWeeds7"); if o then o:Destroy() end end
local out = Instance.new("Folder"); out.Name = "SidewalkWeeds7"

-- Kit5 손상 판 (균열 C 빼고, _Skirt 빼고): 위치 → 파트마다 판 번호로 바꿈
local dmgList = {}
local d5 = props:FindFirstChild("SidewalkDamage5")
if d5 then
	for _, p in d5:GetChildren() do
		local t = p:GetAttribute("SWDmg")
		if t and t ~= "C" and not p.Name:find("_Skirt") then table.insert(dmgList, { p = p.Position, t = t }) end
	end
end

-- 대상 파트
local parts, allSW = {}, {}
for _, d in workspace.Town2_Blockout:GetDescendants() do
	if d:IsA("BasePart") and d.MaterialVariant == "Town2_Sidewalk" then
		table.insert(allSW, d)
		if d:IsA("Part") and d.CFrame.Rotation:FuzzyEq(CFrame.identity, 1e-4) then
			local ok = ONLY == nil
			if ONLY then for _, n in ONLY do if n == d.Name then ok = true end end end
			if ok then table.insert(parts, d) end
		end
	end
end
table.sort(parts, function(a, b)
	if a.Position.X ~= b.Position.X then return a.Position.X < b.Position.X end
	return a.Position.Z < b.Position.Z
end)

-- 겹침 검사: 보도·지형·길표시·Kit5 빼고 전부 (상자는 윗면 +0.15 부터 → 연석 +0.1 은 안 걸림)
local ovP = OverlapParams.new()
ovP.FilterType = Enum.RaycastFilterType.Exclude
local ex = { workspace.Terrain, workspace.Town2_Blockout["길표시"], table.unpack(allSW) }
if d5 then table.insert(ex, d5) end
ovP.FilterDescendantsInstances = ex
local tmpQ = {}
for i, q in workspace:GetDescendants() do
	if q:IsA("BasePart") and not q.CanQuery and not q:IsA("Terrain") then q.CanQuery = true; table.insert(tmpQ, q) end
	if i % 20000 == 0 then task.wait() end
end

local rng = Random.new(SEED)
local placed = {}
local grid = {}  -- 4 스터드 칸 → 놓인 것 목록 (가까움 검사)
local stat = { X = 0, G = 0, M = 0, E = 0, K = 0, rej_hit = 0, rej_near = 0, cand = 0, tris = 0 }

local function pick(pool)
	local s = 0; for _, e in pool do s += e[2] end
	local r = rng:NextNumber() * s
	for _, e in pool do r -= e[2]; if r <= 0 then return e[1] end end
	return pool[#pool][1]
end
local function cell(x, z) return math.floor(x / 4) .. "," .. math.floor(z / 4) end
local function nearOK(x, z, name)
	local cx, cz = math.floor(x / 4), math.floor(z / 4)
	for a = -1, 1 do for b = -1, 1 do
		local l = grid[(cx + a) .. "," .. (cz + b)]
		if l then for _, q in l do
			local dd = math.sqrt((q.x - x) ^ 2 + (q.z - z) ^ 2)
			if dd < MIN_GAP or (q.n == name and dd < NEAR) then return false end
		end end
	end end
	return true
end

-- kind: 자리 종류, dir: Line 방향 ("x" = 줄눈이 월드 X 방향, "z"), nil 이면 자유
local function tryPlace(kind, x, top, z, dir, scaleMul)
	stat.cand += 1
	local name = pick(POOL[kind])
	if not nearOK(x, z, name) then
		-- 다른 변형으로 한 번 더
		name = pick(POOL[kind])
		if not nearOK(x, z, name) then stat.rej_near += 1; return false end
	end
	local src = kit[name]
	local s = rng:NextNumber(0.8, 1.2) * (scaleMul or 1)
	local hb = math.max(src.Size.X, src.Size.Z) * s * 0.5
	local hits = workspace:GetPartBoundsInBox(CFrame.new(x, top + 0.15 + 0.6, z), Vector3.new(hb * 1.6, 1.2, hb * 1.6), ovP)
	if #hits > 0 then stat.rej_hit += 1; return false end
	local th
	if LINE[name] and dir then
		th = (dir == "x" and 0 or math.pi / 2) + (rng:NextNumber() < 0.5 and 0 or math.pi) + math.rad(rng:NextNumber(-4, 4))
	else
		th = rng:NextNumber(0, 2 * math.pi)
	end
	local c = src:Clone()
	c.Size = src.Size * s
	c.CFrame = CFrame.new(x, top, z) * CFrame.Angles(0, th, 0) * CFrame.new(OFF[name] * s)
	c.Name = string.format("%04d_%s", #placed + 1, name)
	c:SetAttribute("Weed", kind)
	stat.tris += TRIS[name]
	c.Parent = out
	local e = { x = x, z = z, n = name }
	table.insert(placed, e)
	local ck = cell(x, z); grid[ck] = grid[ck] or {}; table.insert(grid[ck], e)
	stat[kind] += 1
	return true
end

for pi, part in parts do
	local sz, pos = part.Size, part.Position
	local xmin, xmax = pos.X - sz.X / 2, pos.X + sz.X / 2
	local zmin, zmax = pos.Z - sz.Z / 2, pos.Z + sz.Z / 2
	local top = pos.Y + sz.Y / 2
	local longX = sz.X >= sz.Z
	local function inClip(x) return CLIP == nil or (x >= CLIP.x0 and x <= CLIP.x1) end
	-- 잡초 구간 표
	local L0, L1 = longX and xmin or zmin, longX and xmax or zmax
	local segs, t, wd = {}, L0 - rng:NextNumber(0, 30), rng:NextNumber() < 0.6
	while t < L1 do
		local len = wd and rng:NextNumber(SEG_WEED[1], SEG_WEED[2]) or rng:NextNumber(SEG_CLEAN[1], SEG_CLEAN[2])
		if wd then table.insert(segs, { t, t + len }) end
		t += len; wd = not wd
	end
	local function mul(x, z)
		local a = longX and x or z
		for _, s in segs do if a >= s[1] and a <= s[2] then return 1 end end
		return CLEAN_MUL
	end
	-- 이 파트의 손상 판 (가운데 → 종류), 판 범위로 찾기
	local slabT = {}  -- "col,row" → 종류
	local nk, nm = math.ceil(sz.X / 10) + 1, math.ceil(sz.Z / 10) + 1
	local function colOf(x)  -- 월드 x → 판 열 번호 (5k+i), 범위 밖 nil
		local u = xmax - x
		local k = math.floor((u - U[1]) / 10)
		local uu = u - 10 * k
		for i = 0, 4 do if uu >= U[i + 1] and uu < U[i + 2] then return 5 * k + i end end
		return nil
	end
	local function rowOf(z)
		local v = zmax - z
		local m = math.floor((v - V[1]) / 10)
		local vv = v - 10 * m
		for j = 0, 4 do if vv >= V[j + 1] and vv < V[j + 2] then return 5 * m + j end end
		return nil
	end
	local function gx(col) local k, i = col // 5, col % 5; return xmax - U[i + 1] - 10 * k, xmax - U[i + 2] - 10 * k end -- (오른쪽 줄눈, 왼쪽 줄눈)
	local function gz(row) local m, j = row // 5, row % 5; return zmax - V[j + 1] - 10 * m, zmax - V[j + 2] - 10 * m end
	local myDmg = {}
	for _, d in dmgList do
		local p = d.p
		if p.X > xmin and p.X < xmax and p.Z > zmin and p.Z < zmax and math.abs(p.Y - top) < 0.6 then
			local c, r = colOf(p.X), rowOf(p.Z)
			if c and r then slabT[c .. "," .. r] = d.t; table.insert(myDmg, { c = c, r = r, t = d.t }) end
		end
	end
	local function ok(x, z) return x >= xmin + EDGE and x <= xmax - EDGE and z >= zmin + EDGE and z <= zmax - EDGE and inClip(x) end

	-- 1) 빠진 판 흙 안 / 손상 판 가장자리 틈
	for _, d in myDmg do
		local xr, xl = gx(d.c); local zr, zl = gz(d.r)
		if d.t == "M" then
			if rng:NextNumber() < PM then
				local n = rng:NextNumber() < 0.45 and 2 or 1
				for _ = 1, n do
					local x = rng:NextNumber(xl + 0.45, xr - 0.45)
					local z = rng:NextNumber(zl + 0.45, zr - 0.45)
					if ok(x, z) then tryPlace("M", x, top, z, nil, 1.1) end
				end
			end
		else
			-- 네 변 중 1~2 곳, 변 바깥 0.12 (이웃 판 줄눈 틈)
			for side = 1, 4 do
				if rng:NextNumber() < PG_DMG then
					local x, z, dir
					if side == 1 then x, z, dir = xr + 0.12, rng:NextNumber(zl + 0.3, zr - 0.3), "z"
					elseif side == 2 then x, z, dir = xl - 0.12, rng:NextNumber(zl + 0.3, zr - 0.3), "z"
					elseif side == 3 then x, z, dir = rng:NextNumber(xl + 0.3, xr - 0.3), zr + 0.12, "x"
					else x, z, dir = rng:NextNumber(xl + 0.3, xr - 0.3), zl - 0.12, "x" end
					if ok(x, z) and not slabT[(colOf(x) or -99) .. "," .. (rowOf(z) or -99)] then tryPlace("E", x, top, z, dir) end
				end
			end
		end
	end

	-- 2) 교차점과 줄눈 한가운데
	for k = 0, nk do
		for i = 0, 4 do
			local x = xmax - U[i + 1] - 10 * k
			for m = 0, nm do
				for j = 0, 4 do
					local z = zmax - V[j + 1] - 10 * m
					if ok(x, z) then
						local c, r = 5 * k + i, 5 * m + j  -- 교차점 오른쪽 위 판 = (c, r); 이웃 판 (c-1..c, r-1..r)
						local dmgN = slabT[c .. "," .. r] or slabT[(c - 1) .. "," .. r] or slabT[c .. "," .. (r - 1)] or slabT[(c - 1) .. "," .. (r - 1)]
						local p = dmgN and PX_DMG or PX * mul(x, z)
						if rng:NextNumber() < p then
							local jx, jz = rng:NextNumber(-0.06, 0.06), rng:NextNumber(-0.06, 0.06)
							tryPlace("X", x + jx, top, z + jz, nil, dmgN and 1.1 or 1)
						end
					end
					-- 줄눈 한가운데: 이 교차점에서 −x 쪽 (월드 X 방향 줄눈) / −z 쪽 (월드 Z 방향 줄눈)
					local xm = x - (U[i + 2] - U[i + 1]) / 2
					if ok(xm, z) and rng:NextNumber() < PG * mul(xm, z) then
						tryPlace("G", xm + rng:NextNumber(-0.35, 0.35), top, z + rng:NextNumber(-0.03, 0.03), "x")
					end
					local zm = z - (V[j + 2] - V[j + 1]) / 2
					if ok(x, zm) and rng:NextNumber() < PG * mul(x, zm) then
						tryPlace("G", x + rng:NextNumber(-0.03, 0.03), top, zm + rng:NextNumber(-0.35, 0.35), "z")
					end
				end
			end
		end
	end

	-- 3) 연석 쪽: 긴 변 두 곳 가장자리를 따라 (겹침 검사가 건물 쪽을 걸러 줌)
	local A0, A1 = longX and xmin or zmin, longX and xmax or zmax
	local a = A0 + rng:NextNumber(0.5, 2)
	while a < A1 - 0.5 do
		for sgn = -1, 1, 2 do
			if rng:NextNumber() < PK * (mul(longX and a or 0, longX and 0 or a) > 0.5 and 1 or CLEAN_MUL) then
				local x, z, dir
				if longX then x, z, dir = a, (sgn < 0 and zmin + EDGE or zmax - EDGE), "x"
				else x, z, dir = (sgn < 0 and xmin + EDGE or xmax - EDGE), a, "z" end
				if inClip(x) then tryPlace("K", x, top, z, dir) end
			end
		end
		a += rng:NextNumber(1.2, 2.4)
	end
	if pi % 3 == 0 then task.wait() end
end
for _, q in tmpQ do q.CanQuery = false end
out.Parent = props
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 SidewalkWeeds7")
return string.format("파트 %d | 놓음 %d (교차 %d, 줄눈 %d, 빠진판 %d, 손상가장자리 %d, 연석 %d) | 삼각형 %d | 후보 %d | 버림 막힘 %d, 가까움 %d | Kit5 손상 %d | CanQuery 되돌림 %d",
	#parts, #placed, stat.X, stat.G, stat.M, stat.E, stat.K, stat.tris, stat.cand, stat.rej_hit, stat.rej_near, #dmgList, #tmpQ)
