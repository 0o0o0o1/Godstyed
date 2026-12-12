-- Town2 ⑦-6c 고인 물웅덩이 (Kit11 8종) 배치. 마을 place 82342558870429.
-- 에셋: ServerStorage.Assets.Kit11 (모델 123400600240010, SA = texture_ids.json "Puddle", AlphaMode Transparency).
--   MeshPart 가운데 = 메시 상자 가운데, 두께 0.001 → 놓는 높이 = 차도 윗면 + LIFT (차선 페인트 윗면 +0.0105 보다 위).
--   도랑(PD_Gutter_A/B): 곧은 변(연석 쪽) = 지역 +Z (EditableMesh 로 확인: 끝 꼭짓점 +Z 43/57 개, −Z 5/11 개).
-- 놓는 곳:
--   1) 도랑: 보도 띠(MaterialVariant Town2_Sidewalk)의 차도 쪽 연석 면 (레이캐스트로 찾음) — 배수구(RoadDamage2 *_RD_Drain) 근처는 확률 높임.
--   2) 차도 위: 차도 파트 안 무작위, 가장자리 EDGE 안쪽, 길 방향 ±12° (바퀴 자국 PD_Rut_A 는 ±4°).
-- 버리는 조건: 바닥 9점이 같은 높이 차도(±0.03)가 아님 · 횡단보도 · CanQuery 꺼진 RoadDamage/RoadDamage2/Wrecks/Debris AABB
--   · Nature10 풀 가까움 · 서로 가까움 · 몸통 상자(높이 0.6) GetPartsInPart 로 걸리는 것 (길·지형·납작 데칼 층 빼고).
-- 출력: Workspace.Town2_Props.Puddles11 (속성 Puddle11 = Gutter/Lane).
-- 시험: _G.PD11 = { CLIP = {x0=-700,x1=-380,z0=-1215,z1=-1105} }, 전체 _G.PD11 = nil, 되돌리기 _G.PD11 = { UNDO = true }
local SEED = 20261213
local C = {
	MAX = 110, MAX_GUT = 75, LIFT = 0.016,
	GUT_GAP = { 20, 50 }, P_GUT = 0.6, P_GUT_DRAIN = 0.9, DRAIN_R = 14, END_KEEP = 5,
	LANE_PER_1000 = 1.3,    -- 차도 1000 스터드²당 시도 수
	EDGE = 2.5, SEP = 9, SEP_GRASS = 1.2, GUT_TRY = 4,
}
local CLIP, UNDO = nil, false
if _G.PD11 then
	CLIP = _G.PD11.CLIP; UNDO = _G.PD11.UNDO
	for k, v in _G.PD11 do if C[k] ~= nil then C[k] = v end end
end

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local kit = SS.Assets.Kit11
local props = workspace.Town2_Props
local BL = workspace.Town2_Blockout
local roadRoot = BL["길"]
local Y = Vector3.yAxis

do local o = props:FindFirstChild("Puddles11"); if o then o:Destroy() end end
if UNDO then CHS:SetWaypoint("Puddles11 undo"); return "되돌림: Puddles11 지움" end

local W_LANE = { { "PD_Small_A", 0.2 }, { "PD_Small_B", 0.2 }, { "PD_Mid_A", 0.17 }, { "PD_Mid_B", 0.15 }, { "PD_Large_A", 0.1 }, { "PD_Rut_A", 0.18 } }
local W_GUT = { { "PD_Gutter_A", 0.45 }, { "PD_Gutter_B", 0.35 }, { "PD_Small_B", 0.1 }, { "PD_Mid_A", 0.1 } }

local out = Instance.new("Folder"); out.Name = "Puddles11"; out.Parent = props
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
	return list[1][1]
end
local function inClip(p)
	return not CLIP or (p.X >= CLIP.x0 and p.X <= CLIP.x1 and p.Z >= CLIP.z0 and p.Z <= CLIP.z1)
end

-- ── 길 모으기
local strips, roads, roadParts = {}, {}, {}
for _, d in roadRoot:GetChildren() do
	if d:IsA("BasePart") then
		if d.MaterialVariant == "Town2_Sidewalk" then
			local s = d.Size
			if d.Name ~= "로터리 보도 고리" and d.Name ~= "테라스 광장 포장" and math.max(s.X, s.Z) >= 30 and d.Orientation.Magnitude < 0.5 then
				table.insert(strips, d)
			end
		elseif d.Name:find("차도") or d.Name == "로터리" then
			table.insert(roadParts, d)
			if d.Name ~= "로터리" and d.Orientation.Magnitude < 0.5 then
				local p, s = d.Position, d.Size
				table.insert(roads, { part = d, x0 = p.X - s.X / 2, x1 = p.X + s.X / 2, z0 = p.Z - s.Z / 2, z1 = p.Z + s.Z / 2, top = p.Y + s.Y / 2 })
			end
		end
	end
end
local function roadAt(p, y)
	for _, r in roads do
		if p.X > r.x0 and p.X < r.x1 and p.Z > r.z0 and p.Z < r.z1 and math.abs(r.top - y) < 3 then return r end
	end
	return nil
end
local rpRD = RaycastParams.new(); rpRD.FilterType = Enum.RaycastFilterType.Include; rpRD.FilterDescendantsInstances = roadParts
local rpAll = RaycastParams.new(); rpAll.FilterType = Enum.RaycastFilterType.Include; rpAll.FilterDescendantsInstances = { roadRoot, workspace.Terrain }
-- 위에서 쏴서 처음 맞는 것이 차도여야 함 (연석·보도·지형이면 nil)
local function roadY(p, yHint)
	local r = workspace:Raycast(Vector3.new(p.X, yHint + 4, p.Z), Vector3.new(0, -8, 0), rpAll)
	if r and r.Instance and table.find(roadParts, r.Instance) then return r.Position.Y end
	return nil
end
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
for _, n in { "RoadDamage4", "SidewalkDamage5", "RoadPaint", "SidewalkWeeds7", "Nature10", "CurbDamage8" } do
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
local boxes, cross, drains, grass = {}, {}, {}, {}
for _, n in { "RoadDamage", "RoadDamage2", "Wrecks", "Debris" } do
	local f = props:FindFirstChild(n)
	if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") and not d.CanQuery then table.insert(boxes, aabb(d, 0.3)) end end end
end
for _, d in props.RoadDamage2:GetChildren() do
	if d:IsA("BasePart") and d.Name:find("RD_Drain") then table.insert(drains, Vector3.new(d.Position.X, 0, d.Position.Z)) end
end
if props:FindFirstChild("RoadPaint") then
	for _, d in props.RoadPaint:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("RoadPaint") == "Cross" then table.insert(cross, aabb(d, 0.8)) end
	end
end
if props:FindFirstChild("Nature10") then
	for _, m in props.Nature10:GetChildren() do local p = m:GetPivot().Position; table.insert(grass, Vector3.new(p.X, 0, p.Z)) end
end

local stat = { gutter = 0, lane = 0, blocked = 0, near = 0, cross = 0, box = 0, notFlat = 0, grass = 0, noCurb = 0, gutCand = 0, laneTry = 0 }
local placed = {}
local function near2(p, list, sep)
	for _, q in list do if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < sep then return true end end
	return false
end
-- 웅덩이 하나 놓기. cf0 = 바닥 가운데 CFrame (Y 위, 지역 축 = 메시 축)
local function placeOne(var, cf0, yHint, tag)
	local p = cf0.Position
	if not inClip(p) then return false end
	local proto = kit[var]
	local sx, sz = proto.Size.X, proto.Size.Z
	local rad = math.max(sx, sz) / 2
	if near2(p, placed, C.SEP + rad * 0.6) then stat.near += 1; return false end
	if near2(p, grass, C.SEP_GRASS + math.min(sx, sz) * 0.4) then stat.grass += 1; return false end
	-- 바닥 9점 (발자국 0.8배 안) 모두 같은 높이 차도
	local gy = roadY(p, yHint); if not gy then stat.notFlat += 1; return false end
	for _, u in { -0.4, 0, 0.4 } do
		for _, w in { -0.4, 0, 0.4 } do
			local q = cf0 * Vector3.new(u * sx, 0, w * sz)
			local y = roadY(q, yHint)
			if not y or math.abs(y - gy) > 0.03 then stat.notFlat += 1; return false end
		end
	end
	-- 발자국 AABB (물 몸통 ≈ 0.75배)
	local cf = CFrame.new(p.X, gy + C.LIFT, p.Z) * cf0.Rotation
	local core = aabb({ CFrame = cf, Size = Vector3.new(sx * 0.75, 0.001, sz * 0.75) }, 0)
	for _, b in cross do
		if b.x0 < core.x1 and b.x1 > core.x0 and b.z0 < core.z1 and b.z1 > core.z0 then stat.cross += 1; return false end
	end
	for _, b in boxes do
		if b.x0 < core.x1 and b.x1 > core.x0 and b.z0 < core.z1 and b.z1 > core.z0 then stat.box += 1; return false end
	end
	-- 몸통 상자로 세운 것들(가로등·소품 등) 검사
	local probe = Instance.new("Part")
	probe.Size = Vector3.new(sx * 0.75, 0.6, sz * 0.75); probe.CFrame = cf * CFrame.new(0, 0.35, 0)
	probe.Anchored = true; probe.CanCollide = false
	local hits = workspace:GetPartsInPart(probe, opO)
	probe:Destroy()
	for _, hit in hits do
		local a = aabb(hit, 0)
		if a.y1 > gy + 0.12 then
			local src = hit; while src.Parent and src.Parent ~= workspace and src.Parent ~= props do src = src.Parent end
			local key = "by_" .. src.Name:sub(1, 16); stat[key] = (stat[key] or 0) + 1
			stat.blocked += 1; return false
		end
	end
	local m = proto:Clone()
	m.CFrame = cf
	m:SetAttribute("Puddle11", tag)
	m.Parent = out
	table.insert(placed, Vector3.new(p.X, 0, p.Z))
	stat[tag:lower()] += 1
	return true
end
local function flatCF(right, look)
	-- 지역 X = right, Z = look (둘 다 수평)
	return CFrame.fromMatrix(Vector3.zero, right.Unit, Y, look.Unit)
end

-- ── 1) 도랑 (연석 옆)
local cand = {}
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
		local edge
		if ax == "X" then edge = sg > 0 and r.z0 or r.z1 else edge = sg > 0 and r.x0 or r.x1 end
		local swEdge = (ax == "X" and p.Z or p.X) + sg * W / 2
		if math.abs(edge - swEdge) < 4 then
			local p0 = ax == "X" and Vector3.new(p.X, 0, edge) or Vector3.new(edge, 0, p.Z)
			local t = -L / 2 + C.END_KEEP + R(0, C.GUT_GAP[1])
			while t < L / 2 - C.END_KEEP do
				local base = p0 + A * t
				local pr = near2(base, drains, C.DRAIN_R) and C.P_GUT_DRAIN or C.P_GUT
				if inClip(base) then
					stat.gutCand += 1
					if rng:NextNumber() < pr then table.insert(cand, { base = base, A = A, inward = N * sg, y = r.top }) end
				end
				t += R(C.GUT_GAP[1], C.GUT_GAP[2])
			end
		end
	end
end
for i = #cand, 2, -1 do local j = rng:NextInteger(1, i); cand[i], cand[j] = cand[j], cand[i] end
local nAll, last = 0, nil
for i, q in cand do
	if nAll >= C.MAX_GUT then break end
	-- 한 후보에서 연석 따라 조금씩 옮기며 GUT_TRY 번까지
	for k = 1, C.GUT_TRY do
		local base = q.base + q.A * ((k - 1) * R(3, 6) * (k % 2 == 0 and 1 or -1))
		local face = curbFace(base, q.inward, q.y)
		if not face then stat.noCurb += 1; continue end
		local var = pickW(W_GUT, last)
		local sz = kit[var].Size.Z
		local cf0
		if var:find("Gutter") then
			-- 지역 +Z = 연석 쪽 (−inward), 곧은 변을 연석 면에 붙임
			local look = -q.inward
			cf0 = CFrame.new(face + q.inward * (sz / 2 + 0.05)) * flatCF(Y:Cross(look), look)
		else
			local a = math.rad(R(-15, 15))
			local right = CFrame.Angles(0, a, 0):VectorToWorldSpace(q.A)
			cf0 = CFrame.new(face + q.inward * (sz / 2 + R(0.2, 0.8))) * flatCF(right, right:Cross(Y))
		end
		if placeOne(var, cf0, q.y, "Gutter") then nAll += 1; last = var; break end
	end
	if i % 30 == 0 then task.wait() end
end

-- ── 2) 차도 위
local tries = {}
for _, r in roads do
	local w, d = r.x1 - r.x0, r.z1 - r.z0
	if math.min(w, d) > 10 then
		local n = math.floor(w * d / 1000 * C.LANE_PER_1000 + rng:NextNumber())
		for _ = 1, n do
			local p = Vector3.new(R(r.x0 + C.EDGE + 3, r.x1 - C.EDGE - 3), 0, R(r.z0 + C.EDGE + 3, r.z1 - C.EDGE - 3))
			if inClip(p) then table.insert(tries, { p = p, along = w > d and Vector3.xAxis or Vector3.zAxis, y = r.top }) end
		end
	end
end
stat.laneTry = #tries
for i = #tries, 2, -1 do local j = rng:NextInteger(1, i); tries[i], tries[j] = tries[j], tries[i] end
for i, q in tries do
	if nAll >= C.MAX then break end
	local var = pickW(W_LANE, last)
	local spread = var == "PD_Rut_A" and 4 or 12
	local right = CFrame.Angles(0, math.rad(R(-spread, spread) + (rng:NextNumber() < 0.5 and 0 or 180)), 0):VectorToWorldSpace(q.along)
	local cf0 = CFrame.new(q.p) * flatCF(right, right:Cross(Y))
	if placeOne(var, cf0, q.y, "Lane") then nAll += 1; last = var end
	if i % 30 == 0 then task.wait() end
end

local kinds = {}
for _, m in out:GetChildren() do kinds[m.Name] = (kinds[m.Name] or 0) + 1 end
CHS:SetWaypoint("Puddles11 place")
local keys = {}
for k, v in stat do table.insert(keys, k .. "=" .. v) end
table.sort(keys)
local kk = {}
for k, v in kinds do table.insert(kk, k:gsub("PD_", "") .. "=" .. v) end
table.sort(kk)
return string.format("웅덩이 %d (도랑 %d, 차도 %d) | %s | %s", #out:GetChildren(), stat.gutter, stat.lane, table.concat(kk, " "), table.concat(keys, " "))
