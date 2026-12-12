-- Town2 ⑦-5 시설물 배치. 마을 place 82342558870429.
-- 재사용 (맵 원본, 그대로 복제): 가로등 PlazaDressing.Street.StreetLamp (Light 없음 = 원래 꺼진 상태) · 쓰러진 가로등 PlazaDressing.Checkpoint.StreetLampFallen
--   · 벤치 PlazaDressing.Street.Bench · 방호벽 PlazaDressing.Checkpoint.JerseyBarrier  (충돌은 원본 그대로).
-- 새로: ServerStorage.Assets.Kit9 변형 12 (모델 132523727210389). 피벗 = 기둥 밑 땅 Y 0, 앞(글자·렌즈) = 지역 −Z, 신호등 팔 = 지역 −X.
--   Kit9 메시는 충돌 끔 그대로, 서 있는 기둥·소화전만 투명 원기둥 Part "Collision" (CanCollide, CanQuery·CanTouch 끔).
-- 축 메모: 가로등 = 기둥이 피벗 지역 +2.4 X, 팔(등) = 지역 −X. 벤치 = 앞(앉는 쪽) 지역 −Z, 등받이 +Z. 방호벽 = 길이 지역 X 10.
-- 대상: Town2_Blockout.길 의 보도 Part/Union (MaterialVariant Town2_Sidewalk, 긴 변 ≥ 30, 로터리 고리·테라스 광장 빼고) — 모두 축 정렬 직사각형.
--   보도마다 차도 쪽(roadDir)을 긴 변 밖 5 에 찍어 (연석·틈 3) 찾음. d = roadDir × Y = 그 보도 옆 차로(우측 통행)의 진행 방향.
-- 놓는 것:
--   가로등: 연석 안 1.3, 간격 40~70 (가끔 하나 빠짐), 서 있음 / 기욺 3~12° (기둥 밑 기준, 0.25 묻음) / 쓰러짐 (보도와 거의 나란히).
--   교차로 모퉁이 (보도 끝 너머에 다른 차도): 끝 방향 = d 인 끝만 (렌즈가 교차로 쪽을 봄 = 건너편 차가 봄).
--     자기 길이 계속되면(4거리) 신호등 (Signal / Droop / Smashed / 넓은 보도면 Fallen), 자기 길이 거기서 끝나면(T자) 정지 표지판 (앞 = −끝 방향).
--     로터리 모퉁이는 없음. 25% 는 비워 둠 (뽑혀 나감).
--   표지판 (길 가운데): 간격 90~220, Speed_Bent / NoPark_Hang / Bus / OneWay_Fallen (같은 변형 연달아 금지). 앞 = −d 에서 차도 쪽으로 5~15°. 버스 표지판 옆 70% 벤치.
--   소화전: 간격 110~240, 연석 안 1.4, Hydrant / CapOff / Broken, 주둥이(앞) 차도 쪽 ±25°.
--   벤치: 건물 쪽 끝 1.4 안, 간격 260~500 확률 0.5, 앞 = 차도 쪽 (±20°).
--   방호벽: 차도 300 스터드에 무리 하나 꼴 (2~4개 일렬, 차로를 가로질러), 가끔 하나 15~35° 밀림.
-- 겹침: 놓은 복제 파트마다 GetPartsInPart (길·지형·RoadDamage4·SidewalkDamage5·RoadPaint·SidewalkWeeds7·길표시 빼고, 윗면이 땅+0.15 아래인 받침 빼고)
--   + CanQuery 꺼진 RoadDamage·RoadDamage2·Wrecks 파트는 바닥 상자(AABB)로 따로. 막히면 자리 옮겨 다시 (가로등) 또는 건너뜀.
--   기둥 밑 0.8 안 잡초(Kit7)는 ServerStorage.Town2_FurnWeedRemoved 로 (속성 FurnWeed, OrigParent).
-- 출력: Workspace.Town2_Props.StreetFurniture (모델 속성 Furn9 = 종류, FurnVar = 변형).
-- 시험: _G.FP9 = { CLIP = {x0=-700, x1=-380, z0=-1215, z1=-1105} } (큰길 서쪽 + x −440 교차로), 전체 _G.FP9 = nil, 되돌리기 _G.FP9 = { UNDO = true }
local SEED = 20261220
local C = {
	CURB_IN = 1.3,      -- 가로등·표지판 기둥: 보도 차도 쪽 끝에서 안으로
	HYD_IN = 1.4,
	BENCH_IN = 1.4,     -- 건물 쪽 끝에서
	END_KEEP = 10,      -- 보도 끝(모퉁이·횡단보도)에서 띄움 (가로등·소화전·표지판)
	CORNER_BACK = 3.5,  -- 모퉁이 신호등·정지 표지판: 보도 끝에서 안으로
	LAMP_GAP = { 40, 70 }, P_LAMP_SKIP = 0.08,
	P_LAMP_TILT = 0.28, P_LAMP_FALL = 0.09, TILT = { 3, 12 },
	SIGN_GAP = { 90, 220 }, HYD_GAP = { 110, 240 }, BENCH_GAP = { 260, 500 }, P_BENCH = 0.5,
	P_CORNER_EMPTY = 0.25,
	BARRIER_PER = 300,
	MIN_SEP = 4.0,      -- 놓은 것끼리 기둥 간 최소 거리
}
local CLIP, UNDO = nil, false
if _G.FP9 then
	CLIP = _G.FP9.CLIP; UNDO = _G.FP9.UNDO
	for k, v in _G.FP9 do if C[k] ~= nil then C[k] = v end end
end

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local kit = SS.Assets.Kit9
local PD = workspace.PlazaDressing
local SRC = {
	Lamp = PD.Street.StreetLamp, LampFallen = PD.Checkpoint.StreetLampFallen,
	Bench = PD.Street.Bench, Barrier = PD.Checkpoint.JerseyBarrier,
}
local props = workspace.Town2_Props
local BL = workspace.Town2_Blockout
local roadRoot = BL["길"]
local Y = Vector3.yAxis

local function folder(parent, name)
	local f = parent:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = parent end
	return f
end
local weedBin = folder(SS, "Town2_FurnWeedRemoved")

-- ── 되돌리기
do local o = props:FindFirstChild("StreetFurniture"); if o then o:Destroy() end end
local nWeedBack = 0
for _, w in weedBin:GetChildren() do
	local ov = w:FindFirstChild("OrigParent")
	if ov and ov.Value then w.Parent = ov.Value; ov:Destroy(); w:SetAttribute("FurnWeed", nil); nWeedBack += 1 end
end
if UNDO then
	CHS:SetWaypoint("StreetFurniture undo")
	return string.format("되돌림: 시설물 지움, 잡초 제자리 %d", nWeedBack)
end

local out = Instance.new("Folder"); out.Name = "StreetFurniture"; out.Parent = props
local rng = Random.new(SEED)
local function R(a, b) return rng:NextNumber(a, b) end
local function pickW(list)
	local tot = 0; for _, e in list do tot += e[2] end
	local r = rng:NextNumber() * tot
	for _, e in list do r -= e[2]; if r <= 0 then return e[1] end end
	return list[#list][1]
end
local function inClip(p)
	return not CLIP or (p.X >= CLIP.x0 and p.X <= CLIP.x1 and p.Z >= CLIP.z0 and p.Z <= CLIP.z1)
end

-- ── 보도·차도 모으기
local strips, roads, sidewalkParts, roadParts = {}, {}, {}, {}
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
				table.insert(roads, { part = d, name = d.Name, x0 = p.X - s.X / 2, x1 = p.X + s.X / 2, z0 = p.Z - s.Z / 2, z1 = p.Z + s.Z / 2, top = p.Y + s.Y / 2 })
			end
		end
	end
end
local RB = { c = Vector3.new(0, 0, -1160), r = 104 } -- 로터리
local function roadAt(p, y)
	for _, r in roads do
		if p.X > r.x0 and p.X < r.x1 and p.Z > r.z0 and p.Z < r.z1 and math.abs(r.top - y) < 3 then return r end
	end
	if math.abs(y - 0.7) < 3 and (Vector3.new(p.X, 0, p.Z) - RB.c).Magnitude < RB.r then return "ROUND" end
	return nil
end

-- ── 바닥 높이 (보도만 / 차도만)
local rpSW = RaycastParams.new(); rpSW.FilterType = Enum.RaycastFilterType.Include; rpSW.FilterDescendantsInstances = sidewalkParts
local rpRD = RaycastParams.new(); rpRD.FilterType = Enum.RaycastFilterType.Include; rpRD.FilterDescendantsInstances = roadParts
local function groundY(p, onRoad, yHint)
	local r = workspace:Raycast(Vector3.new(p.X, yHint + 4, p.Z), Vector3.new(0, -8, 0), onRoad and rpRD or rpSW)
	return r and r.Position.Y or nil
end

-- ── 겹침
local excl = { roadRoot, workspace.Terrain }
for _, n in { "RoadDamage4", "SidewalkDamage5", "RoadPaint", "SidewalkWeeds7" } do
	local f = props:FindFirstChild(n); if f then table.insert(excl, f) end
end
if BL:FindFirstChild("길표시") then table.insert(excl, BL["길표시"]) end
local opO = OverlapParams.new(); opO.FilterType = Enum.RaycastFilterType.Exclude
-- CanQuery 꺼진 장애물 → AABB
local boxes = {}
for _, n in { "RoadDamage", "RoadDamage2", "Wrecks", "Debris" } do
	local f = props:FindFirstChild(n)
	if f then
		for _, d in f:GetDescendants() do
			if d:IsA("BasePart") and not d.CanQuery then
				local cf, s = d.CFrame, d.Size
				local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2
				local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2
				local hy = math.abs(cf.RightVector.Y) * s.X / 2 + math.abs(cf.UpVector.Y) * s.Y / 2 + math.abs(cf.LookVector.Y) * s.Z / 2
				table.insert(boxes, { x0 = cf.X - hx, x1 = cf.X + hx, z0 = cf.Z - hz, z1 = cf.Z + hz, y1 = cf.Y + hy })
			end
		end
	end
end
local weedsF = props:FindFirstChild("SidewalkWeeds7")
-- 잡초 파트는 CanQuery 꺼짐 → GetPartBoundsInBox 로 못 찾음. 위치 목록으로 직접 (잡초 = weedsF 바로 밑 자식 단위)
local weedList = {}
if weedsF then
	for _, c in weedsF:GetChildren() do
		local pos = c:IsA("BasePart") and c.Position or (c:IsA("Model") and c:GetPivot().Position)
		if pos then table.insert(weedList, { inst = c, pos = pos }) end
	end
end

local stat = { fail = {}, blocked = 0, weeds = 0 }
local function bump(k) stat[k] = (stat[k] or 0) + 1 end
local placed = {} -- 기둥 점들 (XZ)
local function farFromPlaced(p, sep)
	for _, q in placed do
		if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < (sep or C.MIN_SEP) then return false end
	end
	return true
end

-- 복제 m 을 놓아 보고 겹치면 지우고 false. foot = {x0,x1,z0,z1} (AABB 검사용, 없으면 모델 상자)
local function tryPlace(m, gy, foot)
	m.Parent = out
	local list = table.clone(excl); table.insert(list, m)
	opO.FilterDescendantsInstances = list
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Name ~= "Collision" then
			for _, h in workspace:GetPartsInPart(p, opO) do
				-- 받침(윗면이 땅 근처 아래)은 무시
				local cf, s = h.CFrame, h.Size
				local top = cf.Y + math.abs(cf.RightVector.Y) * s.X / 2 + math.abs(cf.UpVector.Y) * s.Y / 2 + math.abs(cf.LookVector.Y) * s.Z / 2
				if top > gy + 0.15 then
					local src = h; while src.Parent and src.Parent ~= workspace and src.Parent ~= props do src = src.Parent end
					local key = "by_" .. src.Name:sub(1, 20); stat[key] = (stat[key] or 0) + 1
					m:Destroy(); stat.blocked += 1; return false, h:GetFullName()
				end
			end
		end
	end
	if not foot then
		local cf, s = m:GetBoundingBox()
		foot = { x0 = cf.X - s.X / 2, x1 = cf.X + s.X / 2, z0 = cf.Z - s.Z / 2, z1 = cf.Z + s.Z / 2 }
	end
	for _, b in boxes do
		if b.x0 < foot.x1 and b.x1 > foot.x0 and b.z0 < foot.z1 and b.z1 > foot.z0 and b.y1 > gy + 0.15 then
			m:Destroy(); stat.blocked += 1; bump("by_box"); return false, "box"
		end
	end
	return true
end
local function clearWeeds(p, gy)
	for _, w in weedList do
		local c = w.inst
		if c.Parent == weedsF and math.abs(w.pos.X - p.X) < 0.9 and math.abs(w.pos.Z - p.Z) < 0.9 and math.abs(w.pos.Y - gy) < 2 then
			local ov = Instance.new("ObjectValue"); ov.Name = "OrigParent"; ov.Value = weedsF; ov.Parent = c
			c:SetAttribute("FurnWeed", true); c.Parent = weedBin; stat.weeds += 1
		end
	end
end
local function addCollider(m, base, h, dia)
	local c = Instance.new("Part")
	c.Name = "Collision"; c.Shape = Enum.PartType.Cylinder; c.Size = Vector3.new(h, dia, dia)
	c.CFrame = CFrame.new(base + Vector3.new(0, h / 2 - 0.3, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	c.Anchored = true; c.CanCollide = true; c.CanQuery = false; c.CanTouch = false; c.Transparency = 1
	c.Parent = m
end
local function clone(kind, var)
	local src = (kind == "Lamp" or kind == "LampFallen" or kind == "Bench" or kind == "Barrier") and SRC[kind] or kit[var]
	local m = src:Clone()
	m:SetAttribute("Furn9", kind); m:SetAttribute("FurnVar", var or kind)
	for _, d in m:GetDescendants() do if d:IsA("PackageLink") then d:Destroy() end end
	return m
end
local function rotY(v, deg)
	return CFrame.Angles(0, math.rad(deg), 0):VectorToWorldSpace(v)
end

-- ── 보도 정보 (차도 쪽, 끝 모퉁이)
local jobs = {}
for _, s in strips do
	local p, sz = s.Position, s.Size
	local ax = sz.X > sz.Z and "X" or "Z"
	local A = ax == "X" and Vector3.xAxis or Vector3.zAxis
	local N = ax == "X" and Vector3.zAxis or Vector3.xAxis
	local L, W = ax == "X" and sz.X or sz.Z, ax == "X" and sz.Z or sz.X
	local top = p.Y + sz.Y / 2
	local score = { [1] = 0, [-1] = 0 }
	local own = { }
	for _, sg in { 1, -1 } do
		for i = 1, 7 do
			local q = p + A * (L * (i / 8 - 0.5)) + N * sg * (W / 2 + 5)
			local r = roadAt(q, top)
			if r then score[sg] += 1; own[sg] = own[sg] or r end
		end
	end
	local sg = score[1] >= score[-1] and 1 or -1
	if score[sg] >= 2 and own[sg] ~= "ROUND" then
		local roadDir = N * sg
		local d = roadDir:Cross(Y)
		local j = { s = s, p = p, A = A, N = N, L = L, W = W, top = top, roadDir = roadDir, d = d, own = own[sg],
			curb = p + roadDir * (W / 2), back = p - roadDir * (W / 2) }
		-- 끝 두 개
		j.ends = {}
		for _, e in { 1, -1 } do
			local endDir = A * e
			local endPt = p + endDir * (L / 2)
			-- 끝 너머 8~24 를 차례로 (모퉁이 보도가 끝에 붙어 있으면 8 로는 차도에 못 닿음)
			local r
			for _, dist in { 8, 14, 20, 26 } do
				r = roadAt(endPt + endDir * dist + roadDir * (W / 2 - 4), top)
				-- 보도와 나란히 긴 차도 조각(램프 입구 등 같은 길의 다음 조각)은 교차로 아님
				if r and r ~= "ROUND" and r ~= j.own then
					local lx, lz = r.x1 - r.x0, r.z1 - r.z0
					if (ax == "X" and lx > lz * 1.5) or (ax == "Z" and lz > lx * 1.5) then bump("endParallel"); r = nil end
				end
				if r then break end
			end
			local info = { dir = endDir, pt = endPt, cross = r }
			if r == "ROUND" then bump("endRound") elseif r == nil then bump("endNone") elseif r == j.own then bump("endOwn") end
			if r and r ~= "ROUND" and r ~= j.own then
				bump(endDir:Dot(d) > 0.9 and "endCrossD" or "endCrossOpp")
				-- 자기 길이 교차로 너머로 계속되나 (4거리) 아니면 끝나나 (T)
				local o = j.own
				local beyond = endPt + endDir * 45 + roadDir * (W / 2 + 6)
				info.through = beyond.X > o.x0 and beyond.X < o.x1 and beyond.Z > o.z0 and beyond.Z < o.z1
				local rw = math.min(r.x1 - r.x0, r.z1 - r.z0)
				info.crossW = rw
			end
			j.ends[e] = info
		end
		table.insert(jobs, j)
	else
		table.insert(stat.fail, s.Name .. "(차도못찾음)")
	end
end

-- ── 놓기 함수
local function placeLamp(j, t)
	-- t = 보도 중심에서 A 방향 거리
	local pole = j.curb - j.roadDir * C.CURB_IN + j.A * t
	if not inClip(pole) or not farFromPlaced(pole) then return false end
	local gy = groundY(pole, false, j.top); if not gy then table.insert(stat.fail, "lamp ground"); return false end
	local r = rng:NextNumber()
	if j.lastFallen then r = math.max(r, C.P_LAMP_FALL) end -- 쓰러진 가로등 연달아 금지
	j.lastFallen = false
	local kind = (r < C.P_LAMP_FALL) and "LampFallen" or (r < C.P_LAMP_FALL + C.P_LAMP_TILT) and "Tilt" or "Lamp"
	if kind == "LampFallen" then
		-- 보도와 거의 나란히 누움, 보도 가운데쯤
		local m = clone("LampFallen")
		local ctr = j.p + j.A * t + j.roadDir * R(-1.5, 1.5)
		local gy2 = groundY(ctr, false, j.top) or gy
		local yawDir = rotY(j.A * (rng:NextNumber() < 0.5 and 1 or -1), R(-12, 12))
		m:PivotTo(CFrame.fromMatrix(Vector3.new(ctr.X, gy2 - 0.05, ctr.Z), yawDir, Y))
		local ok = tryPlace(m, gy2)
		if ok then table.insert(placed, Vector3.new(ctr.X, 0, ctr.Z)); bump("lampFallen"); j.lastFallen = true; return true end
		kind = "Lamp"
	end
	local m = clone("Lamp")
	m:SetAttribute("Furn9", "Lamp")
	local frame = CFrame.fromMatrix(Vector3.zero, -j.roadDir, Y) -- 지역 −X(팔) → 차도
	local sink, tilt = 0, CFrame.identity
	if kind == "Tilt" then
		local lean = rng:NextNumber() < 0.6 and rotY(j.roadDir, R(-35, 35)) or j.A * (rng:NextNumber() < 0.5 and 1 or -1)
		local ang = math.rad(R(C.TILT[1], C.TILT[2]))
		tilt = CFrame.fromAxisAngle(Y:Cross(lean).Unit, ang)
		sink = 0.25
		m:SetAttribute("FurnVar", string.format("Tilt%.0f", math.deg(ang)))
	end
	m:PivotTo(CFrame.new(pole.X, gy - sink, pole.Z) * tilt * frame * CFrame.new(-2.4, 0, 0))
	local foot = { x0 = pole.X - 0.8, x1 = pole.X + 0.8, z0 = pole.Z - 0.8, z1 = pole.Z + 0.8 }
	if tryPlace(m, gy, foot) then
		clearWeeds(pole, gy); table.insert(placed, Vector3.new(pole.X, 0, pole.Z))
		bump(kind == "Tilt" and "lampTilt" or "lamp"); return true
	end
	return false
end

local function placeKitPole(j, var, pole, front, kind, colDia, colH)
	if not inClip(pole) or not farFromPlaced(pole) then return false end
	local gy = groundY(pole, false, j.top); if not gy then table.insert(stat.fail, var .. " ground"); return false end
	local m = clone(kind, var)
	local lean = CFrame.identity
	if colDia then lean = CFrame.fromAxisAngle(Y:Cross(rotY(front, R(0, 360))).Unit, math.rad(R(0, 2.5))) end
	m:PivotTo(CFrame.new(pole.X, gy, pole.Z) * lean * CFrame.lookAt(Vector3.zero, front, Y))
	local foot = { x0 = pole.X - 0.9, x1 = pole.X + 0.9, z0 = pole.Z - 0.9, z1 = pole.Z + 0.9 }
	if kind == "SignFallen" or kind == "SignalFallen" or var == "Hydrant_Broken" then foot = nil end
	local ok = tryPlace(m, gy, foot)
	if not ok then return false end
	if colDia then addCollider(m, Vector3.new(pole.X, gy, pole.Z), colH, colDia) end
	clearWeeds(pole, gy); table.insert(placed, Vector3.new(pole.X, 0, pole.Z))
	bump(var); return true
end

local function placeBench(j, t, depthFromCurb, yawJit)
	local pt = (depthFromCurb and (j.curb - j.roadDir * depthFromCurb) or (j.back + j.roadDir * (C.BENCH_IN + 1))) + j.A * t
	if not inClip(pt) or not farFromPlaced(pt, 3.5) then return false end
	local gy = groundY(pt, false, j.top); if not gy then return false end
	local m = clone("Bench")
	m:PivotTo(CFrame.lookAt(Vector3.new(pt.X, gy, pt.Z), Vector3.new(pt.X, gy, pt.Z) + rotY(j.roadDir, R(-yawJit, yawJit)), Y))
	if tryPlace(m, gy) then table.insert(placed, Vector3.new(pt.X, 0, pt.Z)); bump("bench"); return true end
	return false
end

-- ── 1) 모퉁이 (먼저 — 자리 우선)
for _, j in jobs do
	for _, e in { 1, -1 } do
		local info = j.ends[e]
		if info.cross and info.cross ~= "ROUND" and info.cross ~= j.own and info.dir:Dot(j.d) > 0.9 then
			if rng:NextNumber() < C.P_CORNER_EMPTY then bump("cornerEmpty")
			else
				local pole = info.pt - info.dir * C.CORNER_BACK + j.roadDir * (j.W / 2 - C.CURB_IN)
				if info.through then
					local roadW = math.min(j.own.x1 - j.own.x0, j.own.z1 - j.own.z0)
					local var = pickW({ { "Signal", 0.35 }, { "Signal_Droop", 0.25 }, { "Signal_Smashed", 0.25 }, { "Signal_Fallen", j.W >= 18 and 0.15 or 0 } })
					if roadW < 20 then var = "Sign_Stop" end
					if var == "Signal_Fallen" then
						-- 팔(−X)이 건물 쪽, 기둥(+Z)이 d 쪽으로 누움
						local ok = false
						if inClip(pole) then
							local gy = groundY(pole, false, j.top)
							if gy then
								local m = clone("SignalFallen", var)
								m:PivotTo(CFrame.fromMatrix(Vector3.new(pole.X, gy, pole.Z), j.roadDir, Y))
								ok = tryPlace(m, gy)
								if ok then table.insert(placed, Vector3.new(pole.X, 0, pole.Z)); bump(var) end
							end
						end
						if not ok and inClip(pole) then placeKitPole(j, "Signal_Smashed", pole, j.d, "Signal", 0.9, 17) end
					elseif var == "Sign_Stop" then
						placeKitPole(j, var, pole, -info.dir, "Sign", 0.45, 9)
					else
						-- 팔 −X → 차도: lookAt 앞 = d (= 교차로 쪽)
						if inClip(pole) and farFromPlaced(pole) then
							local gy = groundY(pole, false, j.top)
							if gy then
								local m = clone("Signal", var)
								m:PivotTo(CFrame.fromMatrix(Vector3.new(pole.X, gy, pole.Z), -j.roadDir, Y))
								local foot = { x0 = pole.X - 0.9, x1 = pole.X + 0.9, z0 = pole.Z - 0.9, z1 = pole.Z + 0.9 }
								if tryPlace(m, gy, foot) then
									addCollider(m, Vector3.new(pole.X, gy, pole.Z), 17, 0.9)
									clearWeeds(pole, gy); table.insert(placed, Vector3.new(pole.X, 0, pole.Z)); bump(var)
								end
							end
						end
					end
				else
					placeKitPole(j, "Sign_Stop", pole, -info.dir, "Sign", 0.45, 9)
				end
			end
		end
	end
end

-- ── 2) 보도마다: 표지판·소화전·벤치·가로등
for ji, j in jobs do
	local lo, hi = -j.L / 2 + C.END_KEEP, j.L / 2 - C.END_KEEP
	if hi > lo then
		-- 표지판
		local t = lo + R(10, C.SIGN_GAP[2])
		local lastVar
		while t < hi do
			local var
			for _ = 1, 6 do -- 같은 변형 연달아 금지
				var = pickW({ { "Sign_Speed_Bent", 0.29 }, { "Sign_NoPark_Hang", 0.28 }, { "Sign_Bus", 0.31 }, { "Sign_OneWay_Fallen", 0.12 } })
				if var ~= lastVar then break end
			end
			local pole = j.curb - j.roadDir * C.CURB_IN + j.A * t
			local ok
			if var == "Sign_OneWay_Fallen" then
				ok = false
				if inClip(pole) and farFromPlaced(pole) then
					local gy = groundY(pole, false, j.top)
					if gy then
						local m = clone("SignFallen", var)
						-- 지역 X = d → 지역 +Z(판이 걸친 쪽) = −roadDir (건물 쪽), 기둥은 −d 로 누움
						m:PivotTo(CFrame.fromMatrix(Vector3.new(pole.X, gy, pole.Z), rotY(j.d, R(-8, 8)), Y))
						ok = tryPlace(m, gy)
						if ok then table.insert(placed, Vector3.new(pole.X, 0, pole.Z)); bump(var) end
					end
				end
			else
				local front = rotY(-j.d, 0)
				-- 차도 쪽으로 5~15°
				local ang = R(5, 15)
				local f1, f2 = rotY(front, ang), rotY(front, -ang)
				front = (f1:Dot(j.roadDir) > f2:Dot(j.roadDir)) and f1 or f2
				ok = placeKitPole(j, var, pole, front, "Sign", 0.45, 9)
				if ok and var == "Sign_Bus" and rng:NextNumber() < 0.7 then
					local side = rng:NextNumber() < 0.5 and 1 or -1
					placeBench(j, t + side * R(4, 6), C.CURB_IN + R(4, 5.5), 6)
				end
			end
			if ok then lastVar = var end
			t += ok and R(C.SIGN_GAP[1], C.SIGN_GAP[2]) or R(4, 9)
		end
		-- 소화전
		t = lo + R(5, C.HYD_GAP[2] * 0.6)
		while t < hi do
			local var = pickW({ { "Hydrant", 0.55 }, { "Hydrant_CapOff", 0.27 }, { "Hydrant_Broken", 0.18 } })
			local pole = j.curb - j.roadDir * C.HYD_IN + j.A * t
			local front = rotY(j.roadDir, R(-25, 25))
			local ok = placeKitPole(j, var, pole, front, "Hydrant", var ~= "Hydrant_Broken" and 1.3 or nil, 2.4)
			t += ok and R(C.HYD_GAP[1], C.HYD_GAP[2]) or R(3, 7)
		end
		-- 벤치 (건물 쪽)
		t = lo + R(20, C.BENCH_GAP[1])
		while t < hi do
			local ok = false
			if rng:NextNumber() < C.P_BENCH then ok = placeBench(j, t, nil, 20) end
			t += ok and R(C.BENCH_GAP[1], C.BENCH_GAP[2]) or R(30, 80)
		end
		-- 가로등 (위상 보도마다 다르게)
		t = lo + R(0, C.LAMP_GAP[2] * 0.7)
		while t < hi do
			if rng:NextNumber() < C.P_LAMP_SKIP then
				bump("lampSkip"); t += R(C.LAMP_GAP[1], C.LAMP_GAP[2])
			else
				local ok = placeLamp(j, t)
				local tries = 0
				while not ok and tries < 4 do
					tries += 1
					local tt = t + (tries % 2 == 1 and 1 or -1) * (2 + tries * 2)
					if tt > lo and tt < hi then ok = placeLamp(j, tt) end
				end
				t += R(C.LAMP_GAP[1], C.LAMP_GAP[2])
			end
		end
	end
	if ji % 4 == 0 then task.wait() end
end

-- ── 3) 방호벽 무리 (차도 위)
for _, r in roads do
	local along = (r.x1 - r.x0) > (r.z1 - r.z0)
	local L = along and (r.x1 - r.x0) or (r.z1 - r.z0)
	local W = along and (r.z1 - r.z0) or (r.x1 - r.x0)
	local n = math.floor(L / C.BARRIER_PER + rng:NextNumber())
	for _ = 1, n do
		local A = along and Vector3.xAxis or Vector3.zAxis
		local N = along and Vector3.zAxis or Vector3.xAxis
		local ctr = Vector3.new((r.x0 + r.x1) / 2, 0, (r.z0 + r.z1) / 2)
		local start = ctr + A * R(-L / 2 + 25, L / 2 - 25) + N * R(-W / 2 + 6, W / 2 - 6)
		if inClip(start) then
			local k = rng:NextInteger(2, 4)
			local lineDir = rotY(N * (rng:NextNumber() < 0.5 and 1 or -1), R(-20, 20))
			local pos = start
			local got = 0
			for i = 1, k do
				local gy = groundY(pos, true, r.top)
				if gy and roadAt(pos, r.top) == r then
					local m = clone("Barrier")
					local yaw = R(-6, 6)
					if rng:NextNumber() < 0.25 then yaw += (rng:NextNumber() < 0.5 and 1 or -1) * R(15, 35) end
					local xDir = rotY(lineDir, yaw)
					m:PivotTo(CFrame.fromMatrix(Vector3.new(pos.X, gy, pos.Z), xDir, Y) + rotY(A, 0) * R(-0.6, 0.6))
					if tryPlace(m, gy) then got += 1; bump("barrier") end
				end
				pos += lineDir * R(10.2, 11.5) + A * R(-0.8, 0.8)
			end
			if got > 0 then bump("barrierGroup") end
		end
	end
end

-- Kit9 SA 확인 (텍스처 ID)
local saOK = 0
for _, d in out:GetDescendants() do if d:IsA("SurfaceAppearance") then saOK += 1 end end
CHS:SetWaypoint("StreetFurniture place")
local keys = {}
for k, v in stat do if type(v) == "number" then table.insert(keys, k .. "=" .. v) end end
table.sort(keys)
return string.format("모델 %d | %s | 잡초 치움 %d, SA %d | 실패 %d %s", #out:GetChildren(), table.concat(keys, " "),
	stat.weeds, saOK, #stat.fail, table.concat(stat.fail, ";"):sub(1, 400))
