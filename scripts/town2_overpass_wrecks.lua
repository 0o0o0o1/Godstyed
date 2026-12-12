-- Town2 고가도로 폐차 (데크 + 동쪽 램프, 2026-12-12 사용자 "차들도 다른 도로처럼") — 마을 place 82342558870429
-- 땅 폐차(town2_wrecks_place.lua → Props.Wrecks)와 따로: Workspace.Town2_Props.WrecksOverpass (다시 돌리면 지우고 같은 시드로 새로).
-- 밀도 = 땅과 같음 (35 스터드에 1대). 무리: jam 줄지어 멈춤 · crash 추돌 2~3 · curb 방호벽 쪽 · single 외톨이. 방향은 우측 통행.
-- 조건: 네 귀퉁이가 포장 위, 꺾이는 이음매에 걸치지 않음, 방호벽·분리대·가로등·다른 차와 겹침 0 (보이는 파트까지),
--   어느 단면이든 사람이 지나갈 틈 PASS 이상. 이걸 돌린 뒤 town2_overpass_place.lua 를 돌릴 것 (손상·풀이 차를 피함).
-- 먼저 town2_overpass_fix_endcap.lua (동쪽 고가 끝 칸 고침, 2026-12-12 이미 함).
-- 되돌리기: _G.OPW = { UNDO = true }
local SEED, WANT, PASS = 20261219, 76, 3.5
local SS, CHS = game:GetService("ServerStorage"), game:GetService("ChangeHistoryService")
local props, BL = workspace.Town2_Props, workspace.Town2_Blockout
local LIB = SS.Assets.Wrecks
local Y = Vector3.yAxis
do local o = props:FindFirstChild("WrecksOverpass"); if o then o:Destroy() end end
if _G.OPW and _G.OPW.UNDO then CHS:SetWaypoint("OPW undo"); return "되돌림" end
local rng = Random.new(SEED)
local function R(a, b) return rng:NextNumber(a, b) end

-- 면: 데크 윗판 + 곡선 판 + 램프 (레이 대상), 길 = 가운데 줄
local surf, joints = {}, {}
local roads = { -- {이름, 축, 가운데 x, 가운데 z, 시작, 끝, 왼쪽 한계, 오른쪽 한계} (v = 축의 오른쪽 side 방향)
	{ "동쪽고가", "z", 840, 0, -1955, -912, -18, 18, 22 },
	{ "큰길고가", "x", 0, -1160, 236, 815, -18, 18, 13 },
	{ "L1고가서", "x", 0, -1536, -438, -64, -18, 18, 9 },
	{ "L1고가동", "x", 0, -1536, 64, 815, -18, 18, 20 },
	{ "동쪽램프", "x", 0, -1484, 482, 752, nil, nil, 8 },
}
for _, f in BL["고가도로"]:GetChildren() do
	local t = f:FindFirstChild("윗판")
	if t and t.Material == Enum.Material.Asphalt then
		table.insert(surf, t)
		for _, q in f:GetChildren() do if q.Name == "신축이음" then table.insert(joints, q) end end
	elseif f.Name == "갈림목 곡선 판" and f:IsA("BasePart") then table.insert(surf, f) end
end
local ramp = BL["오르내림"]["동쪽 램프 포장"]
table.insert(surf, ramp)
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = surf
local function ground(x, z) -- 고가끼리 위아래로 겹치는 곳 없음
	local r = workspace:Raycast(Vector3.new(x, 130, z), Vector3.new(0, -135, 0), rp)
	return r and r.Position.Y
end

-- 변형: 종마다 녹 12 · 찌 5 · 불 2 = 76
local pool = {}
for _, t in { "Sedan", "Hatch", "Pickup", "Van" } do
	local by = { Rust = {}, Crash = {}, Burnt = {} }
	for _, m in LIB:GetChildren() do
		if m:GetAttribute("WreckType") == t and m:GetAttribute("WreckPaint") then table.insert(by[m:GetAttribute("WreckState")], m.Name) end
	end
	for st, n in { Rust = 12, Crash = 5, Burnt = 2 } do
		table.sort(by[st])
		for i = 1, n do table.insert(pool, by[st][(i - 1) % #by[st] + 1]) end
	end
end
table.sort(pool)
for i = #pool, 2, -1 do local j = rng:NextInteger(1, i); pool[i], pool[j] = pool[j], pool[i] end
assert(#pool == WANT, "변형 " .. #pool)

local out = Instance.new("Folder"); out.Name = "WrecksOverpass"; out.Parent = props
-- 보이는 파트까지 겹침을 보려고 잠깐 CanQuery 켬
local tmp = {}
local function on(root) for _, q in root:GetDescendants() do if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmp, q) end end end
on(props.Wrecks); on(props.StreetFurniture)
local ex = { workspace.Terrain, props.RoadPaint, ramp, BL["오르내림"]["동쪽 도로 램프 L0→L1"] }
for _, n in { "Overpass7", "RoadDamage", "RoadDamage2", "RoadDamage4", "Nature10", "Puddles11", "SidewalkWeeds7", "SidewalkDamage5" } do local f = props:FindFirstChild(n); if f then table.insert(ex, f) end end
if BL:FindFirstChild("길표시") then table.insert(ex, BL["길표시"]) end
for _, p in surf do table.insert(ex, p) end
for _, p in joints do table.insert(ex, p) end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
local rejName = {}
local function overlaps(m)
	op.FilterDescendantsInstances = ex; op:AddToFilter(m)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local h = workspace:GetPartsInPart(p, op)
			if #h > 0 then rejName[h[1].Name] = (rejName[h[1].Name] or 0) + 1; return true end
		end
	end
	return false
end

-- 이미 있는 차 (땅 스크립트가 고가에 놓은 것) 도 단면 검사에 넣음
local placed = {} -- { road, u, v, hu, lo, hi, name, pos }
local function spanOf(L, yaw) -- 충돌 몸통 (폭 10.4) 의 길이·폭 방향 반폭
	local s, c = math.abs(math.sin(yaw)), math.abs(math.cos(yaw))
	return L / 2 * c + 5.2 * s, L / 2 * s + 5.2 * c
end
local function axes(r) -- 길이 방향, 옆 방향(+v)
	if r[2] == "x" then return Vector3.xAxis, Vector3.zAxis end
	return Vector3.zAxis, Vector3.xAxis
end
local function limits(r)
	if r[7] then return r[7], r[8] end
	return -13.4, 15.4 -- 램프: 북쪽(−Z) 절벽이 2 들어와 있음
end
for _, m in props.Wrecks:GetChildren() do
	local p = m:GetPivot().Position
	for ri, r in roads do
		local a, s = axes(r)
		local c = Vector3.new(r[3], 0, r[4])
		local u, v = p:Dot(a), (p - c):Dot(s)
		if p.Y > 35 and ri < 5 and u > r[5] - 10 and u < r[6] + 10 and math.abs(v) < 18 then
			local f = -m:GetPivot().RightVector
			local hu, hv = spanOf(27, math.acos(math.clamp(math.abs(f:Dot(a)), 0, 1)))
			table.insert(placed, { r = ri, u = u, hu = hu, lo = v - hv, hi = v + hv, name = m.Name:sub(5), pos = p })
		end
	end
end
local nOld = #placed
local function passOK(ri, me) -- me 와 나란한 차들 사이에 틈 PASS 가 있나 (me 가 걸치는 단면마다)
	local lo, hi = limits(roads[ri])
	for _, du in { -1, -0.5, 0, 0.5, 1 } do
		local u = me.u + du * me.hu
		local iv = {}
		for _, q in placed do if q.r == ri and math.abs(q.u - u) < q.hu + 1.5 then table.insert(iv, q) end end
		table.insert(iv, me)
		table.sort(iv, function(a, b) return a.lo < b.lo end)
		local cur, best = lo, 0
		for _, q in iv do best = math.max(best, q.lo - cur); cur = math.max(cur, q.hi) end
		if math.max(best, hi - cur) < PASS then return false end
	end
	return true
end

local k, stat, big, angSum = 0, {}, 0, 0
local function tryCar(ri, u, v, yaw)
	if k >= WANT then return false end
	local r = roads[ri]
	if u < r[5] + 14 or u > r[6] - 14 then return false end
	local a, s = axes(r)
	-- 앞으로 쓸 변형 가운데 이웃(60 안)과 안 겹치는 것
	local base = Vector3.new(r[3], 0, r[4]) + (r[2] == "x" and Vector3.new(u, 0, 0) or Vector3.new(0, 0, u)) + s * v
	local pick
	for pass = 1, 2 do -- 1: 똑같은 차 90 안 금지 + 같은 종 30 안 금지, 2: 똑같은 차만 금지
		for j = k + 1, #pool do
			local ok = true
			for _, q in placed do
				local d = (Vector3.new(q.pos.X, 0, q.pos.Z) - base).Magnitude
				if q.name == pool[j] and d < 90 or (pass == 1 and q.name:match("^Wreck_(%a+)") == pool[j]:match("^Wreck_(%a+)") and d < 30) then ok = false break end
			end
			if ok then pick = j break end
		end
		if pick then break end
	end
	if not pick then return false, "변형" end
	local proto = LIB[pool[pick]]
	local _, size = proto:GetBoundingBox()
	local f = CFrame.fromAxisAngle(Y, yaw) * a
	local sd = Y:Cross(f)
	local hl, hw = size.X * 0.4, 4
	local function g(p) return ground(p.X, p.Z) end
	local hF, hB, hL, hR, hC = g(base + f * hl), g(base - f * hl), g(base + sd * hw), g(base - sd * hw), g(base)
	if not (hF and hB and hL and hR and hC) then return false, "땅" end
	if math.abs(hC - (hF + hB) / 2) > 0.12 then return false, "꺾임" end
	for _, c in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do if not g(base + f * hl * 1.2 * c[1] + sd * 5 * c[2]) then return false, "땅" end end
	local fv = (f * 2 * hl + Y * (hF - hB)).Unit
	local up = (sd * 2 * hw + Y * (hL - hR)).Unit:Cross(fv); if up.Y < 0 then up = -up end
	local dev = math.abs(math.asin(math.clamp(f:Dot(s), -1, 1)))
	local hu, hv = spanOf(size.X, dev)
	local me = { r = ri, u = u, hu = hu, lo = v - hv, hi = v + hv, name = pool[pick], pos = base + Y * hC }
	if not passOK(ri, me) then return false, "통로" end
	local m = proto:Clone()
	for _, q in m:GetDescendants() do if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmp, q) end end
	m:PivotTo(CFrame.fromMatrix(base + Y * hC, -fv, up)) -- 앞 = 모델 −X
	m.Parent = out
	if overlaps(m) then m:Destroy(); return false, "겹침" end
	k += 1; pool[k], pool[pick] = pool[pick], pool[k]
	m.Name = string.format("O%02d_%s", k, me.name)
	m:SetAttribute("Slot", "고가_" .. r[1])
	table.insert(placed, me)
	stat[r[1]] = (stat[r[1]] or 0) + 1
	angSum += math.deg(dev); if math.deg(dev) >= 10 then big += 1 end
	if k % 4 == 0 then task.wait() end
	return true
end

-- 놓기: 길마다 몫을 채울 때까지 무리를 뿌림
local rej = {}
local function attempt(ri, u, v, spread, dir) -- 크게 비튼 것부터 시도하고 조금씩 줄임 (땅: "더 흩트려")
	local wig = math.rad(R(spread[1], spread[2])) * (rng:NextNumber() < 0.5 and -1 or 1)
	for _, ws in { 1, 0.85, 0.7, 0.55, 0.4, 0.2 } do
		for _, sg in { 1, -1 } do
			for _, off in { 0, 0.7, -0.7, 1.4, -1.4, 2.1, -2.1 } do
				local ok, why = tryCar(ri, u, v + off, dir + wig * ws * sg)
				if ok then return true end
				if why then rej[why] = (rej[why] or 0) + 1 end
			end
		end
	end
	return false
end
for ri, r in roads do
	local want, got, guard = r[9], 0, 0
	local isRamp = ri == 5
	local lo, hi = limits(r)
	while got < want and guard < 400 and k < WANT do
		guard += 1
		local roll = rng:NextNumber()
		local kind = roll < 0.35 and "jam" or roll < 0.55 and "crash" or roll < 0.8 and "curb" or "single"
		local n = kind == "jam" and rng:NextInteger(3, 5) or kind == "crash" and rng:NextInteger(2, 3) or kind == "curb" and rng:NextInteger(1, 3) or 1
		n = math.min(n, want - got)
		local side = rng:NextNumber() < 0.5 and -1 or 1
		local mid = (lo + hi) / 2
		-- 우측 통행: 진행 방향 a 의 오른쪽 = a×Y. x 길: +Z 쪽 차가 +X 로, z 길: +X 쪽 차가 −Z 로
		local dir = (r[2] == "x") == (side > 0) and 0 or math.pi
		if rng:NextNumber() < 0.08 then dir += math.pi end
		local u = R(r[5] + 14, r[6] - 14)
		-- 다른 무리에서 떨어뜨림 (빈 구간이 생기게)
		local near = false
		for _, q in placed do if q.r == ri and math.abs(q.u - u) < (guard < 200 and 40 or 15) then near = true end end
		if not near then
			for _ = 1, n do
				local v, spread
				if isRamp then v = mid + side * R(3, 8.5); spread = kind == "jam" and { 5, 25 } or { 15, 70 }
				elseif kind == "curb" then v = side * R(11, 12.2); spread = { 2, 12 }
				else v = side * R(8, 11); spread = kind == "jam" and { 4, 18 } or { 12, 32 } end
				if attempt(ri, u, v, spread, dir) then got += 1 end
				u += kind == "crash" and R(24.5, 28) or R(28, 38)
				if u > r[6] - 14 then break end
			end
		end
	end
end

-- 검사: 서로·둘레 겹침, 통로, 바닥 높이
local ov, pass = 0, 0
for _, m in out:GetChildren() do if overlaps(m) then ov += 1 end end
for i, q in placed do table.remove(placed, i); if i > nOld and not passOK(q.r, q) then pass += 1 end; table.insert(placed, i, q) end
for _, q in tmp do if q.Parent then q.CanQuery = false end end
CHS:SetWaypoint("Town2 overpass wrecks")
local H = game:GetService("HttpService")
return ("폐차 %d (원래 있던 고가 차 %d) %s | 평균 틀어짐 %.1f°, 10° 이상 %d | 검사: 겹침 %d, 통로 막힘 %d | 버림 %s | 걸린 것 %s"):format(
	#out:GetChildren(), nOld, H:JSONEncode(stat), angSum / math.max(k, 1), big, ov, pass, H:JSONEncode(rej), H:JSONEncode(rejName))
