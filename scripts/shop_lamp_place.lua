-- 상가맵(상점 지구 place 76856589378956) 보도에 도시 맵 가로등 세우기 (2026-12-24, Town_기록.md 0-20 절 끝).
-- 원본 = 도시 place(76001235376585) PlazaDressing.Street 의 StreetLamp · StreetLampFallen (빛 없음 = 꺼진 가로등).
--   상가에 원본이 없어 같은 메시·같은 재질 번호로 ServerStorage.Assets.StreetLamps 에 만든다 (피벗 = 상자 바닥 가운데, 도시와 같음).
-- 규칙: 직선 길 모델의 Curb 마다, 바깥이 보도(윗면 192.5)인 쪽만 (맵 벽 쪽 연석은 저절로 빠짐). 교차로·커브는 비움.
--   기둥 = 연석 가운데에서 바깥 1.7~2.1, 팔(지역 −X) = 차도 쪽. 간격 40~70 불규칙, 일부 기욺 3~12°, 몇 개만 쓰러짐(연달아 금지).
--   피함: 탈출구 판(36×36)+여유, 스폰, 가게 문·셔터 앞, 나무 줄기·차·건물·소품. 나뭇잎은 가장 덜 닿는 자리를 고르고 점 3개 넘게 닿으면 안 쓴다.
--   CanQuery 꺼진 파트는 속성을 건드리지 않고 상자(OBB)로 따로 검사한다.
-- 실행: _G.SL = { CLIP = {x0=5020,x1=5116,z0=262,z1=751} } (시험 길) / _G.SL = nil (전체) / { UNDO = true } (지움). 다시 돌리면 지우고 새로.
-- 결과: Workspace.ShopRoadProps.StreetLamps (모델 속성 LampKind = Lamp / Tilt / Fallen).
assert(game.PlaceId == 76856589378956, "상가맵(상점 지구) place 가 아님 — 중단")
local CFG = _G.SL or {}
local CLIP = CFG.CLIP
local C = {
	GAP = { 40, 70 }, P_SKIP = 0.06, P_TILT = 0.25, P_FALL = 0.1, TILT = { 3, 12 },
	OUT = { 1.7, 2.1 }, END = 7, MIN_NEAR = 38, SLIDE = 20, LEAF_MAX = 3,
	EXIT_R = 18 + 7, SPAWN_R = 12, DOOR_LAT = 6, DOOR_DEEP = 48, WALK_Y = 192.5,
}
local SS = game:GetService("ServerStorage")
local AS = game:GetService("AssetService")
local CHS = game:GetService("ChangeHistoryService")
local Y = Vector3.yAxis
local MAP = workspace.Map
local props = workspace.ShopRoadProps
local rng = Random.new(CFG.SEED or 20261224)
local function R(a, b) return rng:NextNumber(a, b) end

local old = props:FindFirstChild("StreetLamps")
if CFG.UNDO then
	local n = old and #old:GetChildren() or 0
	if old then old:Destroy() end
	CHS:SetWaypoint("상가 가로등 지움")
	return "지움 " .. n
end

-- ───────── 원본 ─────────
local function proto(kit, name, meshId, size)
	local m = kit:FindFirstChild(name)
	if m then return m end
	local p = AS:CreateMeshPartAsync(Content.fromUri("rbxassetid://" .. meshId))
	p.Name = name .. "_metal"; p.Size = size
	p.Anchored = true; p.Material = Enum.Material.Plastic; p.Color = Color3.fromRGB(163, 162, 165)
	local sa = Instance.new("SurfaceAppearance")
	sa.ColorMap = "rbxassetid://80247272746742"; sa.NormalMap = "rbxassetid://140329234504607"; sa.RoughnessMap = "rbxassetid://132457993464336"
	sa.AlphaMode = Enum.AlphaMode.Overlay -- 도시 원본 값 그대로 (금속 그림은 원래 없음)
	sa.Parent = p
	m = Instance.new("Model"); m.Name = name
	p.CFrame = CFrame.new(0, size.Y / 2, 0); p.Parent = m
	m.WorldPivot = CFrame.new()
	m.Parent = kit
	return m
end
local kit = SS.Assets:FindFirstChild("StreetLamps")
if not kit then
	kit = Instance.new("Folder"); kit.Name = "StreetLamps"
	kit:SetAttribute("From", "도시 place 76001235376585 PlazaDressing.Street")
	kit.Parent = SS.Assets
end
local LAMP = proto(kit, "StreetLamp", 125610860536366, Vector3.new(5.723085880279541, 19.347457885742188, 1.1999999284744263))
local FALLEN = proto(kit, "StreetLampFallen", 126216109264023, Vector3.new(19.162967681884766, 5.290294647216797, 2.6599020957946777))
local POLE_X = 2.34 -- 기둥 = 지역 +X 2.34, 팔 끝 = 지역 −X 2.86 (높이 18.5)

if old then old:Destroy() end
local out = Instance.new("Folder"); out.Name = "StreetLamps"; out.Parent = props

-- ───────── 땅 ─────────
local rpG = RaycastParams.new(); rpG.FilterType = Enum.RaycastFilterType.Include
rpG.FilterDescendantsInstances = { MAP.walk, MAP.road, MAP.Lots, MAP.Greenery }
local function groundY(p)
	local r = workspace:Raycast(Vector3.new(p.X, 215, p.Z), Vector3.new(0, -40, 0), rpG)
	if r and math.abs(r.Position.Y - C.WALK_Y) < 0.05 and not r.Instance:IsDescendantOf(MAP.road) then return r.Position.Y end
	return nil
end

-- ───────── 연석 ─────────
local sides = {}
for _, m in MAP.road:GetChildren() do
	if m.Name:find("^Road_4Lane") then
		local cen, n = Vector3.zero, 0
		for _, d in m:GetChildren() do if d.Name == "Road" and d:IsA("BasePart") then cen += d.Position; n += 1 end end
		cen /= math.max(n, 1)
		for _, c in m:GetChildren() do
			if c.Name == "Curb" and c:IsA("BasePart") then
				local s = c.Size
				local A = s.Z >= s.X and c.CFrame.LookVector or c.CFrame.RightVector
				A = Vector3.new(A.X, 0, A.Z).Unit
				local L = math.max(s.X, s.Z)
				local N = Y:Cross(A).Unit
				if N:Dot(cen - c.Position) < 0 then N = -N end -- N = 차도 쪽
				local ok = 0
				for i = 1, 5 do if groundY(c.Position + A * (L * (i / 6 - 0.5)) - N * 2.2) then ok += 1 end end
				if ok >= 3 then table.insert(sides, { p = c.Position, A = A, N = N, L = L, name = m.Name }) end
			end
		end
	end
end
table.sort(sides, function(a, b) return a.p.X + a.p.Z * 10000 < b.p.X + b.p.Z * 10000 end)

-- ───────── 피할 것 모으기 ─────────
local exits, spawns, doors = {}, {}, {}
local function posOf(d) return d:IsA("BasePart") and d.Position or d:IsA("Model") and d:GetPivot().Position or nil end
for _, d in workspace.RaidExits:GetChildren() do table.insert(exits, posOf(d)) end
for _, f in { workspace.RaidSpawns, MAP.EnemySpawns } do for _, d in f:GetDescendants() do if d:IsA("BasePart") then table.insert(spawns, d.Position) end end end
local cells = {} -- 16 칸 해시: 상자 검사할 파트 (CanQuery 꺼진 것)
local leaves = {}
local function cellAdd(tbl, d, info)
	local cf, s = d.CFrame, d.Size
	local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2 + 1
	local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2 + 1
	if hx > 200 or hz > 200 then return end
	for i = math.floor((cf.X - hx) / 16), math.floor((cf.X + hx) / 16) do
		for j = math.floor((cf.Z - hz) / 16), math.floor((cf.Z + hz) / 16) do
			local k = i * 100000 + j
			local t = tbl[k]; if not t then t = {}; tbl[k] = t end
			table.insert(t, info)
		end
	end
end
local FLAT = { RoadDamage = true, RoadDamage2 = true, RoadDamage4 = true, RoadPaint = true, Puddles11 = true, Nature10 = true }
local flatRoot = {}
for _, f in props:GetChildren() do if FLAT[f.Name] then flatRoot[f] = true end end
local skipRoot = { [out] = true, [MAP.road] = true, [MAP.walk] = true, [MAP.Boundary] = true, [workspace.Terrain] = true, [workspace.RaidSpawns] = true, [workspace.RaidExits] = true, [workspace.RaidArrival] = true }
local nOff = 0
local function scan(root)
	if skipRoot[root] or flatRoot[root] then return end
	if root == props or root == MAP or root == workspace.ShopTrees or root == workspace.FillerBuildings then
		for _, c in root:GetChildren() do scan(c) end
		return
	end
	local list = root:GetDescendants(); table.insert(list, root)
	for _, d in list do
		local l = d.Name:lower()
		if (d:IsA("BasePart") or d:IsA("Model")) and (l == "door" or l == "sidedoor" or l:find("doorcollider") or l:find("^%w+_door") or l:find("_shutter$")) then
			table.insert(doors, posOf(d))
		end
		if d:IsA("BasePart") and d.Transparency < 0.99 and d.Position.Y - d.Size.Magnitude / 2 < 215 then
			if d.Name:find("Leaves") then cellAdd(leaves, d, d)
			elseif not d.CanQuery then nOff += 1; cellAdd(cells, d, d) end
		end
	end
end
for _, c in workspace:GetChildren() do if not c:IsA("Camera") and not c:IsA("LuaSourceContainer") then scan(c) end end

local ov = OverlapParams.new(); ov.FilterType = Enum.RaycastFilterType.Exclude
do
	local t = { MAP.walk, MAP.road, workspace.Terrain, workspace.RaidSpawns, workspace.RaidExits, workspace.RaidArrival, MAP.Boundary, out }
	for f in flatRoot do table.insert(t, f) end
	ov.FilterDescendantsInstances = t
end
-- 점들이 상자 안에 드나 (pad 여유)
local function boxHit(tbl, pts, pad)
	for _, p in pts do
		local t = tbl[math.floor(p.X / 16) * 100000 + math.floor(p.Z / 16)]
		if t then for _, d in t do
			local q, s = d.CFrame:PointToObjectSpace(p), d.Size
			if math.abs(q.X) < s.X / 2 + pad and math.abs(q.Y) < s.Y / 2 + pad and math.abs(q.Z) < s.Z / 2 + pad then return d end
		end end
	end
	return nil
end
local function leafScore(pts)
	local n = 0
	for _, p in pts do
		local t = leaves[math.floor(p.X / 16) * 100000 + math.floor(p.Z / 16)]
		if t then for _, d in t do
			local q, s = d.CFrame:PointToObjectSpace(p), d.Size
			local e = (q.X / s.X) ^ 2 + (q.Y / s.Y) ^ 2 + (q.Z / s.Z) ^ 2
			if e < 0.25 then n += 1; break end
		end end
	end
	return n
end
local LAMP_PTS = {}
for h = 0.3, 18.3, 1 do table.insert(LAMP_PTS, Vector3.new(POLE_X, h, 0)) end
for x = 1.8, -2.8, -0.6 do table.insert(LAMP_PTS, Vector3.new(x, 18.9, 0)) end
local function ptsOf(cf, list) local t = table.create(#list); for i, p in list do t[i] = cf * p end return t end
local why = {}
local function bump(k) why[k] = (why[k] or 0) + 1 end
local placed = {}
local function keepOut(side, p, ex)
	for _, e in exits do if math.abs(p.X - e.X) < C.EXIT_R + ex and math.abs(p.Z - e.Z) < C.EXIT_R + ex then return "탈출구" end end
	for _, e in spawns do if (Vector3.new(p.X - e.X, 0, p.Z - e.Z)).Magnitude < C.SPAWN_R + ex then return "스폰" end end
	for _, e in placed do if (Vector3.new(p.X - e.X, 0, p.Z - e.Z)).Magnitude < C.MIN_NEAR + ex then return "가로등 가까움" end end
	for _, e in doors do
		local w = e - p
		local deep = -w:Dot(side.N)
		if deep > -2 and deep < C.DOOR_DEEP and math.abs(w:Dot(side.A)) < C.DOOR_LAT + ex and math.abs(w.Y) < 14 then return "문 앞" end
	end
	return nil
end
local function poleCF(side, pole, gy) -- 지역 −X(팔) → 차도 N
	return CFrame.new(pole.X, gy, pole.Z) * CFrame.fromMatrix(Vector3.zero, -side.N, Y)
end
local function hard(m)
	for _, d in m:GetDescendants() do if d:IsA("BasePart") then
		for _, q in workspace:GetPartsInPart(d, ov) do
			if q.Transparency < 0.99 or q.CanCollide then return q end
		end
	end end
	return nil
end
local cnt = { Lamp = 0, Tilt = 0, Fallen = 0, skip = 0, fail = 0, leafTouch = 0 }

local function clone(src, kind)
	local m = src:Clone(); m:SetAttribute("LampKind", kind); return m
end
-- t 자리에 세울 수 있나 → (점수, 자리) / nil
local function evalAt(side, t, off)
	local pole = side.p + side.A * t - side.N * off
	if CLIP and not (pole.X >= CLIP.x0 and pole.X <= CLIP.x1 and pole.Z >= CLIP.z0 and pole.Z <= CLIP.z1) then return nil end
	local gy = groundY(pole)
	if not gy or not groundY(pole - side.N * 0.6) or not groundY(pole + side.A * 0.6) or not groundY(pole - side.A * 0.6) then bump("땅"); return nil end
	local k = keepOut(side, pole, 0); if k then bump(k); return nil end
	local cf = poleCF(side, pole, gy) * CFrame.new(-POLE_X, 0, 0)
	local pts = ptsOf(cf, LAMP_PTS)
	local b = boxHit(cells, pts, 0.7); if b then bump("상자 " .. (b.Parent and b.Parent.Name:gsub("%d+", "#") or "")); return nil end
	local ls = leafScore(pts); if ls > C.LEAF_MAX then bump("나뭇잎"); return nil end
	return ls, pole, gy
end
local function placeStanding(side, pole, gy, kind)
	local m = clone(LAMP, kind)
	local tilt, sink = CFrame.identity, 0
	if kind == "Tilt" then
		local a = math.rad(R(C.TILT[1], C.TILT[2]))
		local dir = rng:NextNumber() < 0.5 and side.N or side.A * (rng:NextNumber() < 0.5 and 1 or -1)
		dir = CFrame.Angles(0, math.rad(R(-35, 35)), 0):VectorToWorldSpace(dir)
		tilt = CFrame.fromAxisAngle(Y:Cross(dir).Unit, a)
		sink = 0.55 * math.sin(a) + 0.05
		m:SetAttribute("TiltDeg", math.round(math.deg(a)))
	end
	local face = CFrame.Angles(0, math.rad(R(-4, 4)), 0)
	m:PivotTo(CFrame.new(pole.X, gy - sink, pole.Z) * tilt * face * CFrame.fromMatrix(Vector3.zero, -side.N, Y) * CFrame.new(-POLE_X, 0, 0))
	m.Parent = out
	local q = hard(m) or boxHit(cells, ptsOf(m:GetPivot(), LAMP_PTS), 0.4)
	if q then bump("겹침 " .. (q.Parent and q.Parent.Name:gsub("%d+", "#") or "")); m:Destroy(); return nil end
	return m
end
local FALL_PTS = {}
for x = -9.4, 9.4, 0.8 do for _, z in { -1.1, 0, 1.1 } do table.insert(FALL_PTS, Vector3.new(x, 0.6, z)) end end
local function placeFallen(side, t)
	for _ = 1, 10 do
		local ctr = side.p + side.A * (t + R(-8, 8)) - side.N * R(4, 7)
		if not CLIP or (ctr.X >= CLIP.x0 and ctr.X <= CLIP.x1 and ctr.Z >= CLIP.z0 and ctr.Z <= CLIP.z1) then
			local gy = groundY(ctr)
			local dir = CFrame.Angles(0, math.rad(R(-16, 16)), 0):VectorToWorldSpace(side.A * (rng:NextNumber() < 0.5 and 1 or -1))
			if gy and groundY(ctr + dir * 9.6) and groundY(ctr - dir * 9.6) and not keepOut(side, ctr, 6) then
				local m = clone(FALLEN, "Fallen")
				m:PivotTo(CFrame.fromMatrix(Vector3.new(ctr.X, gy - 0.05, ctr.Z), dir, Y))
				m.Parent = out
				if not hard(m) and not boxHit(cells, ptsOf(m:GetPivot(), FALL_PTS), 0.3) then return m, ctr end
				m:Destroy()
			end
		end
	end
	return nil
end

-- ───────── 세우기 ─────────
local names = 0
for si, side in sides do
	local lo, hi = -side.L / 2 + C.END, side.L / 2 - C.END
	local t = lo + R(0, 28)
	local lastFallen = false
	while t < hi do
		local used
		if rng:NextNumber() < C.P_SKIP then cnt.skip += 1
		else
			local r = rng:NextNumber()
			local kind = (r < C.P_FALL and not lastFallen) and "Fallen" or r < C.P_FALL + C.P_TILT and "Tilt" or "Lamp"
			lastFallen = false
			local m, at
			if kind == "Fallen" then
				m, at = placeFallen(side, t)
				if m then lastFallen = true else kind = "Tilt" end
			end
			if not m then
				local off = R(C.OUT[1], C.OUT[2])
				local cand = {}
				for d = -C.SLIDE, C.SLIDE, 1 do
					if t + d > lo and t + d < hi then
						local s, pole, gy = evalAt(side, t + d, off)
						if s then table.insert(cand, { v = s + math.abs(d) * 0.12, s = s, pole = pole, gy = gy, t = t + d }) end
					end
				end
				table.sort(cand, function(a, b) return a.v < b.v end)
				for _, c in cand do
					m = placeStanding(side, c.pole, c.gy, kind)
					if m then at = c.pole; used = c.t; if c.s > 0 then cnt.leafTouch += 1 end; m:SetAttribute("Leaf", c.s); break end
				end
			end
			if m then
				names += 1; m.Name = string.format("%03d_%s", names, m.Name)
				cnt[kind] += 1; table.insert(placed, at)
			else cnt.fail += 1 end
		end
		t = (used or t) + R(C.GAP[1], C.GAP[2])
	end
	if si % 6 == 0 then task.wait() end
end

-- 빈 구간 메우기: 가장 가까운 가로등이 FILL 넘게 먼 자리를 1 스터드마다 다시 봄 (문 옆 여유만 6 → 4)
local FILL, fill = 46, 0
C.DOOR_LAT = 4
for _, side in sides do
	local t = -side.L / 2 + C.END
	while t < side.L / 2 - C.END do
		local q, far = side.p + side.A * t, true
		for _, e in placed do if (Vector3.new(q.X - e.X, 0, q.Z - e.Z)).Magnitude < FILL then far = false; break end end
		if far then
			local s, pole, gy = evalAt(side, t, R(C.OUT[1], C.OUT[2]))
			local kind = rng:NextNumber() < C.P_TILT and "Tilt" or "Lamp"
			local m = s and placeStanding(side, pole, gy, kind)
			if m then
				names += 1; m.Name = string.format("%03d_%s", names, m.Name); m:SetAttribute("Leaf", s)
				cnt[kind] += 1; fill += 1; table.insert(placed, pole)
				if s > 0 then cnt.leafTouch += 1 end
			end
		end
		t += 1
	end
end

-- ───────── 보고 ─────────
local near = math.huge
for i, a in placed do for j = i + 1, #placed do near = math.min(near, (Vector3.new(a.X - placed[j].X, 0, a.Z - placed[j].Z)).Magnitude) end end
local bad = 0
for _, m in out:GetChildren() do if hard(m) then bad += 1 end end
CHS:SetWaypoint("상가 가로등 세움")
local w = {}
for k, v in why do table.insert(w, { k, v }) end
table.sort(w, function(a, b) return a[2] > b[2] end)
local ws = {}
for i = 1, math.min(12, #w) do ws[i] = w[i][1] .. " " .. w[i][2] end
return "빈 구간 메움 " .. fill .. " · " .. string.format("길 옆 %d 줄 · 선 것 %d · 기운 것 %d · 쓰러진 것 %d · 일부러 비움 %d · 자리 없음 %d · 잎 닿음 %d · 가장 가까운 간격 %.1f · 겹침 %d · 문 %d · 상자검사 파트 %d\n막힌 까닭: %s",
	#sides, cnt.Lamp, cnt.Tilt, cnt.Fallen, cnt.skip, cnt.fail, cnt.leafTouch, near, bad, #doors, nOff, table.concat(ws, " · "))
