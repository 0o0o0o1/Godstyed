-- Town2 ⑦-6a 도로 틈 풀 (Kit10 풀 7종) 배치. 마을 place 82342558870429.
-- 2026-12-12 사용자: 어린 나무(Sap_A~D) "맘에 안 들어 안 만들 거야" → Studio Assets.Kit10 에서 지움, 이 스크립트는 풀만.
-- 에셋: ServerStorage.Assets.Kit10 (모델 136972920828735). 피벗 = 뿌리, 아스팔트 윗면 Y 0. RG_Line 금 방향 = 지역 X.
-- 놓는 곳:
--   1) 균열: Workspace.Town2_Props.RoadDamage4 (거북등 113, 긴 금은 이미 치움) — 데칼 FOOT 칸(금 있는 칸) 위에 0~3 포기.
--   2) 도로 가장자리: 보도 띠(MaterialVariant Town2_Sidewalk)마다 옆 차도 가장자리(연석 밑) 띄엄띄엄, 가끔 2~3 무더기.
--      + 지상 중앙분리대(분리대 y<5) 양쪽 밑.
-- 겹침: 놓은 파트 GetPartsInPart (길·지형·RoadDamage4·RoadPaint·SidewalkDamage5·SidewalkWeeds7·길표시 빼고, 윗면 땅+0.15 아래 받침 빼고)
--   + CanQuery 꺼진 RoadDamage·RoadDamage2·Wrecks·Debris 는 AABB, 횡단보도(RoadPaint=Cross)는 납작해도 피함. 풀끼리 최소 거리.
-- 예산: 풀 MAX_GRASS(400) 이하 — 균열 먼저, 가장자리 후보는 남은 예산만큼 고르게 솎음.
-- 출력: Workspace.Town2_Props.Nature10 (모델 속성 Nature10 = Crack/Gutter/Median, 이름 = 변형).
-- 시험: _G.NP10 = { CLIP = {x0=-700,x1=-380,z0=-1215,z1=-1105} }, 전체 _G.NP10 = nil, 되돌리기 _G.NP10 = { UNDO = true }
local SEED = 20261212
local C = {
	MAX_GRASS = 400,
	CRACK_N = { { 0, 0.15 }, { 1, 0.35 }, { 2, 0.32 }, { 3, 0.18 } }, -- 균열 하나에 포기 수
	GUT_GAP = { 9, 30 }, P_GUT = 0.7, P_CLUMP = 0.3,  -- 가장자리 간격·확률·무더기(2~3)
	END_KEEP = 6,
	SEP_CRACK = 1.3, SEP = 1.6,
}
local CLIP, UNDO = nil, false
if _G.NP10 then
	CLIP = _G.NP10.CLIP; UNDO = _G.NP10.UNDO
	for k, v in _G.NP10 do if C[k] ~= nil then C[k] = v end end
end

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local kit = SS.Assets.Kit10
local k4 = SS.Assets.RoadDamage4
local props = workspace.Town2_Props
local BL = workspace.Town2_Blockout
local roadRoot = BL["길"]
local Y = Vector3.yAxis

do local o = props:FindFirstChild("Nature10"); if o then o:Destroy() end end
if UNDO then CHS:SetWaypoint("Nature10 undo"); return "되돌림: Nature10 지움" end

-- 거북등 균열 데칼의 금 있는 칸 (town2_roaddmg4_place.lua FOOT, 지역 x,z, 배율 1)
local FOOT = {
	RD_ScanG_A = { {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25} },
	RD_ScanG_B = { {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-0.75}, {3.75,0.75} },
	RD_ScanG_C = { {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,0.75} },
	RD_ScanG_D = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-3.75}, {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-3.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-3.75}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25}, {5.25,-2.25}, {5.25,-0.75}, {5.25,0.75}, {5.25,2.25} },
}
-- 변형: 가로 반폭(지역 Z, 연석에서 띄울 거리)
local HALF = { RG_Tuft_A = 1.0, RG_Tuft_B = 1.1, RG_Tuft_C = 0.85, RG_Line_A = 0.8, RG_Line_B = 0.5, RG_Dand_A = 1.0, RG_Patch_A = 1.0 }
local W_CRACK = { { "RG_Tuft_A", 0.24 }, { "RG_Tuft_B", 0.2 }, { "RG_Tuft_C", 0.14 }, { "RG_Patch_A", 0.2 }, { "RG_Dand_A", 0.1 }, { "RG_Line_B", 0.12 } }
local W_GUT = { { "RG_Line_A", 0.28 }, { "RG_Line_B", 0.24 }, { "RG_Tuft_A", 0.15 }, { "RG_Tuft_B", 0.15 }, { "RG_Dand_A", 0.1 }, { "RG_Tuft_C", 0.08 } }

local out = Instance.new("Folder"); out.Name = "Nature10"; out.Parent = props
local rng = Random.new(SEED)
local function R(a, b) return rng:NextNumber(a, b) end
local function pickW(list, avoid)
	for _ = 1, 8 do
		local tot = 0; for _, e in list do tot += e[2] end
		local r = rng:NextNumber() * tot
		local got = list[#list][1]
		for _, e in list do r -= e[2]; if r <= 0 then got = e[1]; break end end
		if got ~= avoid then return got end
	end
	return list[1][1] ~= avoid and list[1][1] or list[2][1]
end
local function inClip(p)
	return not CLIP or (p.X >= CLIP.x0 and p.X <= CLIP.x1 and p.Z >= CLIP.z0 and p.Z <= CLIP.z1)
end
local function rotY(v, deg) return CFrame.Angles(0, math.rad(deg), 0):VectorToWorldSpace(v) end

-- ── 길 모으기
local strips, medians, roads, sidewalkParts, roadParts = {}, {}, {}, {}, {}
for _, d in roadRoot:GetChildren() do
	if d:IsA("BasePart") then
		if d.MaterialVariant == "Town2_Sidewalk" then
			table.insert(sidewalkParts, d)
			local s = d.Size
			if d.Name ~= "로터리 보도 고리" and d.Name ~= "테라스 광장 포장" and math.max(s.X, s.Z) >= 30 and d.Orientation.Magnitude < 0.5 then
				table.insert(strips, d)
			end
		elseif d.Name:find("차도") or d.Name == "로터리" then
			table.insert(roadParts, d)
			if d.Name ~= "로터리" then
				local p, s = d.Position, d.Size
				table.insert(roads, { part = d, x0 = p.X - s.X / 2, x1 = p.X + s.X / 2, z0 = p.Z - s.Z / 2, z1 = p.Z + s.Z / 2, top = p.Y + s.Y / 2 })
			end
		elseif d.Name == "분리대" and d.Position.Y < 5 then
			table.insert(medians, d)
		end
	end
end
local function roadAt(p, y)
	for _, r in roads do
		if p.X > r.x0 and p.X < r.x1 and p.Z > r.z0 and p.Z < r.z1 and math.abs(r.top - y) < 3 then return r end
	end
	return nil
end
-- 바닥: 차도 + 지형 (연석 틈이 지형인 곳 있음). 연석·보도 속에서 쏘면 그 파트는 안 잡힘 → 시작을 차도 윗면 +0.3 으로
local gl = table.clone(roadParts); table.insert(gl, workspace.Terrain)
local rpRD = RaycastParams.new(); rpRD.FilterType = Enum.RaycastFilterType.Include; rpRD.FilterDescendantsInstances = gl
local function groundY(p, yHint)
	local r = workspace:Raycast(Vector3.new(p.X, yHint + 0.3, p.Z), Vector3.new(0, -3, 0), rpRD)
	return r and r.Position.Y or nil
end
-- 연석 면 찾기: 차도 안쪽에서 보도 쪽으로 0.25 씩, 위가 차도 윗면 +0.25 넘게 솟는 첫 자리 (길 전체 + 지형)
local rpAll = RaycastParams.new(); rpAll.FilterType = Enum.RaycastFilterType.Include; rpAll.FilterDescendantsInstances = { roadRoot, workspace.Terrain }
local function curbFace(base, inward, top)
	local start = base + inward * 4
	for i = 0, 40 do
		local q = start - inward * (i * 0.25)
		local r = workspace:Raycast(Vector3.new(q.X, top + 6, q.Z), Vector3.new(0, -10, 0), rpAll)
		if r and r.Position.Y > top + 0.25 then return q + inward * 0.125 end
	end
	return nil
end

-- ── 겹침 준비
local excl = { roadRoot, workspace.Terrain, out }
for _, n in { "RoadDamage4", "SidewalkDamage5", "RoadPaint", "SidewalkWeeds7" } do
	local f = props:FindFirstChild(n); if f then table.insert(excl, f) end
end
if BL:FindFirstChild("길표시") then table.insert(excl, BL["길표시"]) end
local opO = OverlapParams.new(); opO.FilterType = Enum.RaycastFilterType.Exclude; opO.FilterDescendantsInstances = excl
local function aabb(d, pad)
	local cf, s = d.CFrame, d.Size
	local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2 + pad
	local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2 + pad
	local hy = math.abs(cf.RightVector.Y) * s.X / 2 + math.abs(cf.UpVector.Y) * s.Y / 2 + math.abs(cf.LookVector.Y) * s.Z / 2
	return { x0 = cf.X - hx, x1 = cf.X + hx, z0 = cf.Z - hz, z1 = cf.Z + hz, y1 = cf.Y + hy }
end
local boxes, cross = {}, {}
for _, n in { "RoadDamage", "RoadDamage2", "Wrecks", "Debris" } do
	local f = props:FindFirstChild(n)
	if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") and not d.CanQuery then table.insert(boxes, aabb(d, 0)) end end end
end
if props:FindFirstChild("RoadPaint") then
	for _, d in props.RoadPaint:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("RoadPaint") == "Cross" then table.insert(cross, aabb(d, 0.6)) end
	end
end

local stat = { crack = 0, gutter = 0, median = 0, blocked = 0, near = 0, cross = 0, box = 0, noGround = 0, gutCand = 0, noCurb = 0 }
local placed = {}
local function farFrom(p, sep)
	for _, q in placed do if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < sep then return false end end
	return true
end

-- 풀 하나 놓기. right = 지역 X 방향 (Line 은 금·연석 방향)
local function placeGrass(var, p, yHint, right, tag, sep)
	if not inClip(p) then return false end
	if not farFrom(p, sep) then stat.near += 1; return false end
	local gy = groundY(p, yHint); if not gy then stat.noGround += 1; return false end
	local h = HALF[var]
	local fx0, fx1, fz0, fz1 = p.X - h, p.X + h, p.Z - h, p.Z + h
	for _, b in cross do
		if b.x0 < fx1 and b.x1 > fx0 and b.z0 < fz1 and b.z1 > fz0 then stat.cross += 1; return false end
	end
	for _, b in boxes do
		if b.x0 < fx1 and b.x1 > fx0 and b.z0 < fz1 and b.z1 > fz0 and b.y1 > gy + 0.15 then stat.box += 1; return false end
	end
	local m = kit[var]:Clone()
	m:SetAttribute("Nature10", tag)
	local lean = CFrame.fromAxisAngle(rotY(Vector3.xAxis, R(0, 360)), math.rad(R(0, 4)))
	m:PivotTo(CFrame.new(p.X, gy, p.Z) * lean * CFrame.fromMatrix(Vector3.zero, right.Unit, Y))
	m.Parent = out
	for _, part in m:GetDescendants() do
		if part:IsA("BasePart") then
			for _, hit in workspace:GetPartsInPart(part, opO) do
				local a = aabb(hit, 0)
				if a.y1 > gy + 0.15 then
					local src = hit; while src.Parent and src.Parent ~= workspace and src.Parent ~= props do src = src.Parent end
					local key = "by_" .. src.Name:sub(1, 16); stat[key] = (stat[key] or 0) + 1
					m:Destroy(); stat.blocked += 1; return false
				end
			end
		end
	end
	table.insert(placed, Vector3.new(p.X, 0, p.Z))
	stat[tag:lower()] += 1
	return true
end

-- ── 1) 균열 위
local nCrack = 0
for i, c in props.RoadDamage4:GetChildren() do
	local name = c.Name:match("RD_Scan%u_%u")
	local cells = name and FOOT[name]
	if cells and inClip(c.Position) and k4:FindFirstChild(name) then
		local sc = c.Size.X / k4[name].Size.X
		local tot = 0; for _, e in C.CRACK_N do tot += e[2] end
		local r = rng:NextNumber() * tot; local n = 0
		for _, e in C.CRACK_N do r -= e[2]; if r <= 0 then n = e[1]; break end end
		local last
		local got = 0
		for _ = 1, n * 4 do
			if got >= n or nCrack >= C.MAX_GRASS then break end
			local cell = cells[rng:NextInteger(1, #cells)]
			local w = c.CFrame * Vector3.new((cell[1] + R(-0.5, 0.5)) * sc, 0, (cell[2] + R(-0.5, 0.5)) * sc)
			local var = pickW(W_CRACK, last)
			if placeGrass(var, w, c.Position.Y, rotY(Vector3.xAxis, R(0, 360)), "Crack", C.SEP_CRACK) then
				got += 1; nCrack += 1; last = var
			end
		end
	end
	if i % 20 == 0 then task.wait() end
end

-- ── 2) 가장자리 후보 (보도 띠의 차도 쪽 + 지상 분리대 양쪽)
local cand = {}
local function addEdge(p0, A, L, inward, yTop, tag)
	-- p0 = 가장자리 선 가운데 (연석/분리대 밑), A = 따라가는 방향, inward = 차도 안쪽
	local t = -L / 2 + C.END_KEEP + R(0, C.GUT_GAP[2])
	while t < L / 2 - C.END_KEEP do
		if rng:NextNumber() < C.P_GUT then
			local k = rng:NextNumber() < C.P_CLUMP and rng:NextInteger(2, 3) or 1
			local tt = t
			for _ = 1, k do
				table.insert(cand, { base = p0 + A * tt, A = A, inward = inward, y = yTop, tag = tag })
				tt += R(1.6, 3.2)
			end
		end
		t += R(C.GUT_GAP[1], C.GUT_GAP[2])
	end
end
for _, s in strips do
	local p, sz = s.Position, s.Size
	local ax = sz.X > sz.Z and "X" or "Z"
	local A = ax == "X" and Vector3.xAxis or Vector3.zAxis
	local N = ax == "X" and Vector3.zAxis or Vector3.xAxis
	local L, W = ax == "X" and sz.X or sz.Z, ax == "X" and sz.Z or sz.X
	local top = p.Y + sz.Y / 2
	local score, own = { [1] = 0, [-1] = 0 }, {}
	for _, sg in { 1, -1 } do
		for i = 1, 7 do
			local r = roadAt(p + A * (L * (i / 8 - 0.5)) + N * sg * (W / 2 + 5), top)
			if r then score[sg] += 1; own[sg] = own[sg] or r end
		end
	end
	local sg = score[1] >= score[-1] and 1 or -1
	if score[sg] >= 2 then
		local r = own[sg]
		local roadDir = N * sg
		-- 차도 가장자리 좌표 (보도 쪽 변)
		local edge
		if ax == "X" then edge = sg > 0 and r.z0 or r.z1 else edge = sg > 0 and r.x0 or r.x1 end
		local swEdge = (ax == "X" and p.Z or p.X) + sg * W / 2
		if math.abs(edge - swEdge) < 4 then
			local p0 = ax == "X" and Vector3.new(p.X, 0, edge) or Vector3.new(edge, 0, p.Z)
			addEdge(p0, A, L, roadDir, r.top, "Gutter")
		end
	end
end
for _, d in medians do
	local p, sz = d.Position, d.Size
	local ax = sz.X > sz.Z and "X" or "Z"
	local A = ax == "X" and Vector3.xAxis or Vector3.zAxis
	local N = ax == "X" and Vector3.zAxis or Vector3.xAxis
	local L, W = ax == "X" and sz.X or sz.Z, ax == "X" and sz.Z or sz.X
	for _, sg in { 1, -1 } do
		local p0 = Vector3.new(p.X, 0, p.Z) + N * sg * (W / 2)
		local r = roadAt(p0 + N * sg * 3, p.Y)
		if r then addEdge(p0, A, L, N * sg, r.top, "Median") end
	end
end
-- 클립 안 후보만, 남은 예산으로 고르게 솎음
local inC = {}
for _, q in cand do if inClip(q.base) then table.insert(inC, q) end end
stat.gutCand = #inC
local budget = C.MAX_GRASS - nCrack
local keepP = (#inC > 0) and math.min(1, budget * 1.15 / #inC) or 0 -- 막힘 몫 15% 더
local nGut = 0
local last
for i, q in inC do
	if nGut >= budget then break end
	if rng:NextNumber() < keepP then
		local var = pickW(W_GUT, last)
		local face = curbFace(q.base, q.inward, q.y)
		if not face then stat.noCurb += 1; continue end
		local off = HALF[var] * 0.75 + R(0, 0.4)
		local p = face + q.inward * off
		local right = var:find("Line") and q.A * (rng:NextNumber() < 0.5 and 1 or -1) or rotY(Vector3.xAxis, R(0, 360))
		if var:find("Line") then right = rotY(right, R(-6, 6)) end
		if placeGrass(var, p, q.y, right, q.tag, C.SEP) then nGut += 1; last = var end
	end
	if i % 40 == 0 then task.wait() end
end

local kinds = {}
for _, m in out:GetChildren() do kinds[m.Name] = (kinds[m.Name] or 0) + 1 end
CHS:SetWaypoint("Nature10 place")
local keys = {}
for k, v in stat do table.insert(keys, k .. "=" .. v) end
table.sort(keys)
local kk = {}
for k, v in kinds do table.insert(kk, k:gsub("RG_", "") .. "=" .. v) end
table.sort(kk)
return string.format("풀 %d (균열 %d, 가장자리 %d) | %s | %s", #out:GetChildren(), nCrack, nGut, table.concat(kk, " "), table.concat(keys, " "))
