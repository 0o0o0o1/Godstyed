-- Town2 폐차 240대 배치 (40 + 길 위 추가 200, 2026-12-11) (마을 place 82342558870429, execute_luau 에 그대로)
-- 자리: 아래 SLOT_DATA (원래 폐차자리 상자 23) + PARK_DATA (원래 주차 차 17) — 둘 다 2026-12-11 Studio 에서 지우고 표로 옮김
-- 변형 (속성 WreckType/WreckState/WreckPaint): ServerStorage.Assets.Wrecks 의 Wreck_<종>_<Rust|Crash>_<색>, Wreck_<종>_Burnt_V (앞 = 모델 −X, 피벗 바닥 가운데)
-- 다시 돌리면 같은 결과 (시드 고정). 결과: Workspace.Town2_Props.Wrecks
local SEED = 20261211
local SS = game:GetService("ServerStorage")
local T2 = workspace.Town2_Props
local LIB = SS.Assets.Wrecks
local rng = Random.new(SEED)

local SLOT_DATA = { -- {이름, x, y, z, sizeX, sizeY, sizeZ, 라벨} (원래 자리 상자, 2026-12-11 지움)
	{ "폐차자리_1", -816, 4.0999994277954102, -1153, 28, 7, 14, "큰길" },
	{ "폐차자리_2", -586, 4.0999994277954102, -1139, 28, 7, 14, "큰길" },
	{ "폐차자리_4", 334, 4.0999994277954102, -1181, 28, 7, 14, "큰길" },
	{ "폐차자리_5", 564, 4.0999994277954102, -1153, 28, 7, 14, "큰길" },
	{ "폐차자리_7", -158, 4.0999994277954102, -1444, 28, 7, 14, "북쪽 길" },
	{ "폐차자리_8", 72, 4.0999994277954102, -1428, 28, 7, 14, "북쪽 길" },
	{ "폐차자리_10", 532, 4.0999994277954102, -1428, 28, 7, 14, "북쪽 길" },
	{ "폐차자리_11", 762, 4.0999994277954102, -1444, 28, 7, 14, "북쪽 길" },
	{ "폐차자리_13", -432, 4.1500005722045898, -1320, 14, 7, 28, "서쪽 길" },
	{ "폐차자리_14", -448, 4.1500005722045898, -860, 14, 7, 28, "서쪽 길" },
	{ "폐차자리_16", -386, 28.099998474121094, -1528, 28, 7, 14, "L1 앞길" },
	{ "폐차자리_17", -156, 28.099998474121094, -1544, 28, 7, 14, "L1 앞길" },
	{ "폐차자리_19", 304, 28.099998474121094, -1544, 28, 7, 14, "L1 앞길" },
	{ "폐차자리_20", 534, 28.099998474121094, -1528, 28, 7, 14, "L1 앞길" },
	{ "폐차자리_22", 44, 108.10000610351562, -2072, 28, 7, 14, "L2 길" },
	{ "폐차자리_23", 274, 108.10000610351562, -2088, 28, 7, 14, "L2 길" },
	{ "폐차자리_25", 734, 108.10000610351562, -2088, 28, 7, 14, "L2 길" },
	{ "폐차자리_26", 849.5, 108.14999389648438, -2012, 14, 7, 28, "고가 접속로" },
	{ "폐차자리_28", 834.5, 74.378677368164062, -1605, 12, 7, 28, "동쪽 고가" },
	{ "폐차자리_29", 853.5, 102.46065521240234, -1895, 12, 7, 28, "동쪽 고가" },
	{ "폐차자리_31", 700, 72, -1522.5, 28, 7, 12, "L1 고가" },
	{ "폐차자리_32", 410, 72, -1541.5, 28, 7, 12, "L1 고가" },
	{ "폐차자리_34", -170, 72, -1541.5, 28, 7, 12, "L1 고가" },
}
local PARK_DATA = { -- {원래 Lot, 피벗 x, y, z, 긴 축 'x'|'z'} (원래 단색 주차 차, 2026-12-11 지움)
	{ "Lot_087", 76, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 88, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 124, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 148, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 172, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 196, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 208, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 244, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 268, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_087", 316, 104.59999847412109, -2132.90966796875, "z" },
	{ "Lot_037", 510, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 522, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 534, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 570, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 594, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 642, 104.59999847412109, -2133.447998046875, "z" },
	{ "Lot_037", 714, 104.59999847412109, -2133.447998046875, "z" },
}

-- 1) 자리 모으기 -------------------------------------------------------------
local slots = {}
for _, d in SLOT_DATA do
	local name, x, y, z, sx, sy, sz, label = table.unpack(d)
	local along = (sx >= sz) and Vector3.xAxis or Vector3.zAxis
	table.insert(slots, { name = name, pos = Vector3.new(x, y, z), top = y + sy / 2,
		axis = along, wiggle = not label:find("고가"), label = label })
end
local park = {}
for _, d in PARK_DATA do
	local lot, x, y, z, ax = table.unpack(d)
	local p = Vector3.new(x, y, z)
	table.insert(park, { name = "주차_" .. lot .. "_" .. math.floor(x), pos = p, top = y + 6,
		axis = (ax == "x") and Vector3.xAxis or Vector3.zAxis, wiggle = false, park = true })
end
-- 같은 줄에서 12 간격으로 붙은 주차 자리는 13.6 으로 벌림 (폐차 폭 12.6~13.4)
table.sort(park, function(a, b)
	if math.abs(a.pos.Z - b.pos.Z) > 1 then return a.pos.Z < b.pos.Z end
	return a.pos.X < b.pos.X
end)
local GAP = 13.6
for _ = 1, 20 do
	for i = 1, #park - 1 do
		local a, b = park[i], park[i + 1]
		if math.abs(a.pos.Z - b.pos.Z) < 1 and a.axis == Vector3.zAxis then
			local g = b.pos.X - a.pos.X
			if g < GAP then
				local d = (GAP - g) / 2
				a.pos -= Vector3.new(d, 0, 0); b.pos += Vector3.new(d, 0, 0)
			end
		end
	end
end
for _, p in park do table.insert(slots, p) end

-- 1-b) 길 위 추가 200 (2026-12-11 사용자: "차가 너무 적어" → 80, "더 흩트르고 3배 많이" → 240) ----
-- 길 8개를 따라 걸으며 무리를 무작위로 뿌림. 무리 종류:
--   jam   = 한 차선에 줄지어 멈춘 차 3~7 (대부분 같은 방향, 15% 는 반대, 간격 26~34, ±25° + 30% 는 30~70°)
--   crash = 충돌 뭉치 2~4 (반지름 11~15, 각도 아무렇게나)
--   curb  = 가장자리에 비뚤게 세운 차 2~5 (간격 27~36, ±20° + 20% 는 25~50°)
--   single= 외톨이 1 (각도 아무렇게나)
-- 후보를 넉넉히 만들어 섞은 뒤 앞 200 을 쓰고 나머지는 예비 (겹침이 안 풀리면 예비 자리로 바꿔 놓음).
-- {이름, 축, 중심 x, 중심 z, 높이 y, 길이, 폭}
local ROADS = {
	{ "큰길", "x", -50, -1160, 0, 1700, 56 },
	{ "중앙대로", "z", 0, -1124, 0, 688, 48 },
	{ "서쪽길", "z", -440, -1092, 0, 624, 32 },
	{ "동쪽길", "z", 440, -1124, 0, 688, 32 },
	{ "북쪽길", "x", 164, -1436, 0, 1272, 32 },
	{ "L1앞길서", "x", -257, -1536, 24, 426, 32 },
	{ "L1앞길동", "x", 422, -1536, 24, 756, 32 },
	{ "L2길", "x", 430, -2080, 104, 940, 32 },
}
local WANT_EXTRA = 200
local function avoid(p) -- 로터리 (0,-1160) 반지름 118, 검문소 상자
	if (Vector3.new(p.X, 0, p.Z) - Vector3.new(0, 0, -1160)).Magnitude < 118 then return true end
	if p.X > -42 and p.X < 37 and p.Z > -952 and p.Z < -888 then return true end
	return false
end
local oldPos = {}
for _, s in slots do table.insert(oldPos, s.pos) end
local newPos = {}
-- 원래 자리와는 24, 추가 자리끼리는 14 (충돌 뭉치는 서로 가까워야 함)
local function freeSpot(p)
	if avoid(p) then return false end
	for _, q in oldPos do
		if (Vector3.new(p.X, 0, p.Z) - Vector3.new(q.X, 0, q.Z)).Magnitude < 24 then return false end
	end
	for _, q in newPos do
		if (Vector3.new(p.X, 0, p.Z) - Vector3.new(q.X, 0, q.Z)).Magnitude < 14 then return false end
	end
	return true
end
local cand = {}
local nCl = 0
for pass = 1, 3 do
	for _, r in ROADS do
		local rname, ax, cx, cz, y, len, wd = table.unpack(r)
		local along = (ax == "x") and Vector3.xAxis or Vector3.zAxis
		local side = Vector3.yAxis:Cross(along)
		local u = -len / 2 + rng:NextNumber(10, 40)
		while u < len / 2 - 15 do
			nCl += 1
			local roll = rng:NextNumber()
			local kind = roll < 0.35 and "jam" or roll < 0.55 and "crash" or roll < 0.8 and "curb" or "single"
			local n = kind == "jam" and rng:NextInteger(3, 7) or kind == "crash" and rng:NextInteger(2, 4)
				or kind == "curb" and rng:NextInteger(2, 5) or 1
			local lat
			if kind == "curb" then lat = (rng:NextNumber() < 0.5 and -1 or 1) * (wd / 2 - 7)
			else lat = rng:NextNumber(-(wd / 2 - 8), wd / 2 - 8) end
			local dirBase = (rng:NextNumber() < 0.5) and 0 or math.pi
			local cc = Vector3.new(cx, y, cz) + along * u + side * lat
			for k = 1, n do
				local p, spread, base = nil, 180, nil
				if kind == "jam" then
					p = cc + along * (k - 1) * rng:NextNumber(26, 34) + side * rng:NextNumber(-5, 5)
					spread = 25
					base = (rng:NextNumber() < 0.15) and dirBase + math.pi or dirBase
				elseif kind == "crash" then
					local a = (k - 1) / n * math.pi * 2 + rng:NextNumber(-0.5, 0.5)
					p = cc + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(11, 15)
				elseif kind == "curb" then
					p = cc + along * (k - 1) * rng:NextNumber(27, 36) + side * rng:NextNumber(-3, 3)
					spread = 20
				else
					p = cc
				end
				local along2 = (p - Vector3.new(cx, y, cz)):Dot(along)
				if math.abs(along2) < len / 2 - 10 and freeSpot(p) then
					table.insert(newPos, p)
					table.insert(cand, { name = ("길_%s_%d_%s%d"):format(rname, nCl, kind, k), pos = p, top = y + 6,
						axis = along, wiggle = true, label = rname, spread = spread, base = base, extra = true, kind = kind })
				end
			end
			local used = (kind == "jam" or kind == "curb") and n * 31 or 30
			u += used + rng:NextNumber(10, 50)
		end
	end
	if #cand >= WANT_EXTRA + 40 then break end
end
local nCand = #cand
for i = #cand, 2, -1 do local j = rng:NextInteger(1, i); cand[i], cand[j] = cand[j], cand[i] end
assert(#cand >= WANT_EXTRA, ("추가 후보 %d < %d"):format(#cand, WANT_EXTRA))
local reserve = {}
for i, s in cand do
	if i <= WANT_EXTRA then table.insert(slots, s) else table.insert(reserve, s) end
end

-- 2) 변형 고르기: 종마다 녹 36(색마다 12)·찌 18(색마다 6)·불 6 = 240 ---------------
local TYPES = { "Sedan", "Hatch", "Pickup", "Van" }
local pool = {}
for _, t in TYPES do
	for _, m in LIB:GetChildren() do
		local ty, st, pt = m:GetAttribute("WreckType"), m:GetAttribute("WreckState"), m:GetAttribute("WreckPaint")
		if ty == t and pt then
			local reps = (st == "Rust") and 12 or (st == "Crash" or st == "Burnt") and 6 or 0
			for _ = 1, reps do table.insert(pool, m.Name) end
		end
	end
end
table.sort(pool)
assert(#pool == #slots, ("변형 %d ≠ 자리 %d"):format(#pool, #slots))
for i = #pool, 2, -1 do local j = rng:NextInteger(1, i); pool[i], pool[j] = pool[j], pool[i] end
local function typeOf(n) return n:match("^Wreck_(%a+)_") end
local function conflicts(i, a)
	local c = 0
	for j, s in slots do
		if j ~= i then
			local d = (Vector3.new(s.pos.X, 0, s.pos.Z) - Vector3.new(slots[i].pos.X, 0, slots[i].pos.Z)).Magnitude
			if pool[j] == a and d < 60 then c += 1 end
			if typeOf(pool[j]) == typeOf(a) and d < 25 then c += 1 end
		end
	end
	return c
end
for _ = 1, 6000 do
	local i, j = rng:NextInteger(1, #pool), rng:NextInteger(1, #pool)
	if pool[i] ~= pool[j] then
		local before = conflicts(i, pool[i]) + conflicts(j, pool[j])
		pool[i], pool[j] = pool[j], pool[i]
		local after = conflicts(i, pool[i]) + conflicts(j, pool[j])
		if after > before then pool[i], pool[j] = pool[j], pool[i] end
	end
end
local left = 0
for i in slots do left += conflicts(i, pool[i]) end

-- 3) 결과 폴더 ------------------------------------------------------------------
local out = T2:FindFirstChild("Wrecks") or Instance.new("Folder")
out.Name = "Wrecks"; out:ClearAllChildren(); out.Parent = T2

-- 4) 놓기 + 겹침 검사 ----------------------------------------------------------
-- 높이·기울기 = 레이캐스트 5점 (풀·방호벽·분리대·기둥 등 '땅 아닌 것'은 건너뜀).
-- 겹침 (GetPartsInPart, 지형·자리 상자·풀 제외) 이 있으면 옆으로 0.75 씩 (최대 ±4.5) 밀고,
-- 그래도 있으면 흔들기를 반·0 으로 줄여 다시. 처음으로 겹침 0 인 자리를 씀.
local NOT_GROUND = { "방호벽", "분리대", "기둥", "Grass", "Foliage", "Tuft" }
local function notGround(inst)
	local m = inst:FindFirstAncestorOfClass("Model")
	for _, w in NOT_GROUND do
		if inst.Name:find(w) or (m and m.Name:find(w)) then return true end
	end
	return false
end
local function ground(p, top)
	local ex = { out }
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	for _ = 1, 6 do
		rp.FilterDescendantsInstances = ex
		local r = workspace:Raycast(Vector3.new(p.X, top + 4, p.Z), Vector3.new(0, -60, 0), rp)
		if not r or not notGround(r.Instance) then return r end
		table.insert(ex, r.Instance)
	end
	return nil
end
local op = OverlapParams.new()
op.FilterType = Enum.RaycastFilterType.Exclude
local function overlaps(m)
	op.FilterDescendantsInstances = { m, workspace.Terrain }
	local set, grass = {}, false
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.CanQuery then
			for _, h in workspace:GetPartsInPart(p, op) do
				local top = h:FindFirstAncestorOfClass("Model")
				if h.Name:find("Grass") or (top and top.Name:find("Tuft")) then grass = true
				elseif h:IsDescendantOf(out) then set["폐차:" .. top.Name] = true
				else set[(top and top.Name .. "/" or "") .. h.Name] = true end
			end
		end
	end
	local keys = {}
	for k in set do table.insert(keys, k) end
	table.sort(keys)
	return keys, grass
end
local function placeAt(m, s, L, Wd, yaw, off)
	local f = CFrame.fromAxisAngle(Vector3.yAxis, yaw) * s.axis -- 앞 방향 (수평)
	local side = Vector3.yAxis:Cross(f)
	local c = Vector3.new(s.pos.X, 0, s.pos.Z) + side * off
	local pts = { c + f * L * 0.4, c - f * L * 0.4, c + side * Wd * 0.35, c - side * Wd * 0.35 }
	local rc = ground(c, s.top)
	if not rc then return nil, "땅 못 찾음" end
	local h = {}
	for k, p in pts do
		local r = ground(p, s.top)
		h[k] = r and r.Position.Y or rc.Position.Y
	end
	local pF, pB = pts[1] + Vector3.yAxis * h[1], pts[2] + Vector3.yAxis * h[2]
	local pL, pR = pts[3] + Vector3.yAxis * h[3], pts[4] + Vector3.yAxis * h[4]
	local fv = (pF - pB).Unit
	local up = (pL - pR).Unit:Cross(fv); if up.Y < 0 then up = -up end
	local note
	if up.Y < 0.97 or math.abs(h[1] - h[2]) > 2.5 or math.abs(h[3] - h[4]) > 1.5 then
		note = ("기울기 큼 dF-B %.1f dL-R %.1f → 수평"):format(h[1] - h[2], h[3] - h[4])
		up = Vector3.yAxis
	end
	local fo = (fv - up * fv:Dot(up)).Unit
	local y = math.min(rc.Position.Y, (h[1] + h[2] + h[3] + h[4]) / 4)
	m:PivotTo(CFrame.fromMatrix(Vector3.new(c.X, y, c.Z), -fo, up)) -- 앞 = 모델 −X
	return rc.Instance, note
end
local OFFS = { 0 }
for k = 1, 6 do table.insert(OFFS, 0.75 * k); table.insert(OFFS, -0.75 * k) end
local hitNames, notes, report, grassN, moved = {}, {}, {}, 0, {}
local bigTilt, swapped = 0, 0
-- 각도 (2026-12-11 "너무 가지런해" → "더 흩트려"): 원래 길 자리 ±25° + 35% 는 30~80°,
-- 고가 ±8°, 주차 ±10°, 추가 자리는 무리 종류별 spread (+ 30% 는 30~70°). 겹치면 ws 로 줄여 다시.
local function pickYaw(s)
	local base = s.base or ((rng:NextNumber() < 0.5) and 0 or math.pi)
	local function big(lo, hi) return math.rad(rng:NextNumber(lo, hi) * (rng:NextNumber() < 0.5 and -1 or 1)) end
	local wig
	if s.spread then
		wig = math.rad(rng:NextNumber(-s.spread, s.spread))
		if s.spread < 90 and rng:NextNumber() < 0.3 then wig = big(30, 70) end
	elseif s.park then
		wig = math.rad(rng:NextNumber(-10, 10))
	elseif s.wiggle then
		wig = math.rad(rng:NextNumber(-25, 25))
		if rng:NextNumber() < 0.35 then wig = big(30, 80) end
	else
		wig = math.rad(rng:NextNumber(-8, 8))
	end
	return base, wig
end
local function tryPlace(m, s, L, Wd, base, wig)
	local best
	for _, ws in { 1, 0.5, 0 } do
		for _, off in OFFS do
			local hit, note = placeAt(m, s, L, Wd, base + wig * ws, off)
			if hit then
				local keys, grass = overlaps(m)
				if not best then best = { ws = ws, off = off, keys = keys, grass = grass, hit = hit, note = note } end
				if #keys == 0 then best = { ws = ws, off = off, keys = keys, grass = grass, hit = hit, note = note }; break end
			end
		end
		if best and #best.keys == 0 then break end
	end
	return best
end
for i, s in slots do
	local m = LIB[pool[i]]:Clone()
	local _, size = m:GetBoundingBox()
	local L, Wd = size.X, size.Z
	local base, wig = pickYaw(s)
	m.Name = string.format("%03d_%s", i, pool[i])
	m.Parent = out
	local best = tryPlace(m, s, L, Wd, base, wig)
	-- 추가 자리에서 겹침이 안 풀리면 예비 자리로 바꿔 (최대 6번)
	local tries = 0
	while s.extra and (not best or #best.keys > 0) and #reserve > 0 and tries < 6 do
		tries += 1
		s = table.remove(reserve, 1)
		base, wig = pickYaw(s)
		best = tryPlace(m, s, L, Wd, base, wig)
		swapped += 1
	end
	m:SetAttribute("Slot", s.name)
	if not best then
		table.insert(notes, s.name .. " 땅 못 찾음"); m:Destroy()
	else
		placeAt(m, s, L, Wd, base + wig * best.ws, best.off)
		hitNames[s.name] = best.hit.Name
		if math.abs(math.deg(wig * best.ws)) >= 20 then bigTilt += 1 end
		if best.note then table.insert(notes, s.name .. " " .. best.note) end
		if best.grass then grassN += 1 end
		if best.off ~= 0 or best.ws ~= 1 then table.insert(moved, s.name) end
		if #best.keys > 0 then table.insert(report, s.name .. " " .. m.Name .. " ← " .. table.concat(best.keys, ", ")) end
	end
	if i % 5 == 0 then task.wait() end
end

-- 5) 결과 -------------------------------------------------------------------
local cnt = { Rust = 0, Crash = 0, Burnt = 0 }
local tc = {}
for _, n in pool do
	local t, st = n:match("^Wreck_(%a+)_(%a+)")
	cnt[st] += 1; tc[t] = (tc[t] or 0) + 1
end
local res = { ("놓음 %d / 자리 %d (추가 후보 %d, 예비로 바꿈 %d) | 녹 %d 찌 %d 불 %d | 세단 %d 해치 %d 픽업 %d 승합 %d | 이웃 같은 변형 %d | 20° 이상 틀어짐 %d"):format(
	#out:GetChildren(), #slots, nCand, swapped, cnt.Rust, cnt.Crash, cnt.Burnt, tc.Sedan or 0, tc.Hatch or 0, tc.Pickup or 0, tc.Van or 0, left, bigTilt),
	"겹친 자리 " .. #report .. " (풀 닿음 " .. grassN .. " 은 셈 안 함), 옆으로 밀거나 각도 줄인 것 " .. #moved }
for _, n in notes do table.insert(res, "주의 " .. n) end
for _, r in report do table.insert(res, "겹침 " .. r) end
local gh = {}
for _, v in hitNames do gh[v] = (gh[v] or 0) + 1 end
local g = {} for k, v in gh do table.insert(g, k .. "×" .. v) end
table.sort(g)
table.insert(res, "땅: " .. table.concat(g, ", "))
return table.concat(res, "\n")
