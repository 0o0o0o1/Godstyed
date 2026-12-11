-- Town2 폐차 40대 배치 (마을 place 82342558870429, execute_luau 에 그대로)
-- 자리: Workspace.Town2_Props.WreckSlots 의 폐차자리_* 23 + Props 안 WreckSwap=true 주차 차 17
-- 변형 (속성 WreckType/WreckState/WreckPaint): ServerStorage.Assets.Wrecks 의 Wreck_<종>_<Rust|Crash>_<색>, Wreck_<종>_Burnt_V (앞 = 모델 −X, 피벗 바닥 가운데)
-- 처음 실행 때 자리 상자 폴더·원래 차를 ServerStorage.Town2_WreckReplaced 로 옮김 (지우지 않음).
-- 다시 돌리면 거기서 자리를 읽어 같은 결과 (시드 고정).
local SEED = 20261211
local SS = game:GetService("ServerStorage")
local T2 = workspace.Town2_Props
local LIB = SS.Assets.Wrecks
local BK = SS:FindFirstChild("Town2_WreckReplaced") or Instance.new("Folder")
BK.Name = "Town2_WreckReplaced"; BK.Parent = SS
local rng = Random.new(SEED)

-- 1) 자리 모으기 -------------------------------------------------------------
local slotFolder = T2:FindFirstChild("WreckSlots") or BK:FindFirstChild("WreckSlots")
local carBk = BK:FindFirstChild("ParkedCars") or Instance.new("Folder")
carBk.Name = "ParkedCars"; carBk.Parent = BK
local slots = {}
local slotParts = slotFolder:GetChildren()
table.sort(slotParts, function(a, b) return tonumber(a.Name:match("%d+")) < tonumber(b.Name:match("%d+")) end)
for _, s in slotParts do
	local label = s:GetAttribute("WreckSlot") or ""
	local along = (s.Size.X >= s.Size.Z) and Vector3.xAxis or Vector3.zAxis
	table.insert(slots, { name = s.Name, pos = s.Position, top = s.Position.Y + s.Size.Y / 2,
		axis = along, wiggle = not label:find("고가"), label = label })
end
local cars = {}
for _, d in T2.Props:GetDescendants() do
	if d:IsA("Model") and d:GetAttribute("WreckSwap") then table.insert(cars, d) end
end
for _, d in carBk:GetChildren() do table.insert(cars, d) end
table.sort(cars, function(a, b)
	local pa, pb = a:GetPivot().Position, b:GetPivot().Position
	if math.abs(pa.Z - pb.Z) > 1 then return pa.Z < pb.Z end
	return pa.X < pb.X
end)
local park = {}
for _, c in cars do
	local cf = c:GetBoundingBox()
	local r = cf.RightVector -- 원래 차 긴 축
	local axis = (math.abs(r.X) >= math.abs(r.Z)) and Vector3.xAxis or Vector3.zAxis
	local p = c:GetPivot().Position
	table.insert(park, { name = "주차_" .. (c:GetAttribute("OrigLot") or c.Parent.Name) .. "_" .. math.floor(p.X),
		pos = p, top = p.Y + 6, axis = axis, wiggle = false, park = true, car = c })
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

-- 2) 변형 고르기: 종마다 녹 6(색마다 2)·찌 3(색마다 1)·불 1 = 40 ---------------
local TYPES = { "Sedan", "Hatch", "Pickup", "Van" }
local pool = {}
for _, t in TYPES do
	for _, m in LIB:GetChildren() do
		local ty, st, pt = m:GetAttribute("WreckType"), m:GetAttribute("WreckState"), m:GetAttribute("WreckPaint")
		if ty == t and pt then
			if st == "Rust" then table.insert(pool, m.Name); table.insert(pool, m.Name)
			elseif st == "Crash" or st == "Burnt" then table.insert(pool, m.Name) end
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
			if pool[j] == a and d < 150 then c += 1 end
			if typeOf(pool[j]) == typeOf(a) and d < 30 then c += 1 end
		end
	end
	return c
end
for _ = 1, 4000 do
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

-- 3) 원래 것 치우기 (지우지 않고 ServerStorage 로) ------------------------------
if slotFolder.Parent ~= BK then slotFolder.Parent = BK end
for _, c in cars do
	if c.Parent ~= carBk then c:SetAttribute("OrigLot", c.Parent.Name); c.Parent = carBk end
end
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
	local ex = { out, BK }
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
	op.FilterDescendantsInstances = { m, workspace.Terrain, BK }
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
for i, s in slots do
	local m = LIB[pool[i]]:Clone()
	local _, size = m:GetBoundingBox()
	local L, Wd = size.X, size.Z
	local base = (rng:NextNumber() < 0.5) and 0 or math.pi
	local wig = 0
	if s.wiggle then wig = math.rad(rng:NextNumber(-8, 8)) end
	if s.park then wig = math.rad(rng:NextNumber(-1.5, 1.5)) end
	m.Name = string.format("%02d_%s", i, pool[i])
	m:SetAttribute("Slot", s.name)
	m.Parent = out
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
	if not best then
		table.insert(notes, s.name .. " 땅 못 찾음"); m:Destroy()
	else
		placeAt(m, s, L, Wd, base + wig * best.ws, best.off)
		hitNames[s.name] = best.hit.Name
		if best.note then table.insert(notes, s.name .. " " .. best.note) end
		if best.grass then grassN += 1 end
		if best.off ~= 0 or best.ws ~= 1 then
			table.insert(moved, ("%s 옆 %.2f 흔들기×%.1f"):format(s.name, best.off, best.ws))
		end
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
local res = { ("놓음 %d / 자리 %d | 녹 %d 찌 %d 불 %d | 세단 %d 해치 %d 픽업 %d 승합 %d | 이웃 같은 변형 %d"):format(
	#out:GetChildren(), #slots, cnt.Rust, cnt.Crash, cnt.Burnt, tc.Sedan or 0, tc.Hatch or 0, tc.Pickup or 0, tc.Van or 0, left),
	"겹친 자리 " .. #report .. " (풀 닿음 " .. grassN .. " 은 셈 안 함)" }
for _, n in notes do table.insert(res, "주의 " .. n) end
for _, r in report do table.insert(res, "겹침 " .. r) end
table.insert(res, "옮김: " .. table.concat(moved, " / "))
local gh = {}
for _, v in hitNames do gh[v] = (gh[v] or 0) + 1 end
local g = {} for k, v in gh do table.insert(g, k .. "×" .. v) end
table.sort(g)
table.insert(res, "땅: " .. table.concat(g, ", "))
return table.concat(res, "\n")
