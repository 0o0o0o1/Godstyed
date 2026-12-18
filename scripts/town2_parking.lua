-- 주차 빌딩 (Town2 L1, 인수인계 ⑦-19) 상자 모형·검사. 자료는 scripts/parking_layout.py 가 채움.
--   python scripts/parking_layout.py && python scripts/upload_luau.py Town2Parking exports/town2_parking.lua
-- _G.PK_STAGE = 0 되돌리기 / 1 상자 모형 세우기 / 2 검사 (겹침·길찾기)
-- 출력 Workspace.Town2_Parking.Collision. 블록아웃 상자 '주차 빌딩' 과 '주차 빌딩 잔해 띠' → ServerStorage.Town2_BuildingsReplaced (속성 OrigParent).
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local DATA = {
--@DATA@
}
local STAGE = _G.PK_STAGE or 2
local C, S_, K = Enum.Material.Concrete, Enum.Material.SmoothPlastic, Enum.Material.CorrodedMetal
local COL = {
	ground = { Enum.Material.Asphalt, 70, 70, 72 }, deck = { C, 140, 138, 132 }, roof = { C, 104, 104, 102 }, para = { C, 176, 172, 162 },
	col = { C, 160, 156, 148 }, wall = { C, 150, 148, 142 }, core = { C, 190, 184, 170 }, step = { C, 128, 126, 120 },
	ramp0 = { C, 120, 118, 112 }, ramp = { C, 120, 118, 112 }, wedge = { Enum.Material.Pebble, 128, 122, 112 },
	curb = { C, 150, 148, 142 }, booth = { S_, 196, 160, 60 }, rail = { K, 84, 80, 76 }, car = { S_, 150, 60, 50 }, prop = { S_, 72, 96, 130 },
}
local function bin()
	local b = SS:FindFirstChild("Town2_BuildingsReplaced")
	if not b then b = Instance.new("Folder"); b.Name = "Town2_BuildingsReplaced"; b.Parent = SS end
	return b
end
local OLD = { { "건물", "주차 빌딩" }, { "잔해띠", "주차 빌딩 잔해 띠" } }

if STAGE == 0 then
	local f = workspace:FindFirstChild("Town2_Parking")
	if f then f:Destroy() end
	for _, o in OLD do
		local box = bin():FindFirstChild(o[2])
		if box then box.Parent = workspace.Town2_Blockout[o[1]] end
	end
	return "되돌림"
end

if STAGE == 1 then
	local f = workspace:FindFirstChild("Town2_Parking")
	if not f then f = Instance.new("Folder"); f.Name = "Town2_Parking"; f.Parent = workspace end
	local old = f:FindFirstChild("Collision")
	local hidden = old and old:GetAttribute("Hidden")
	if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = "Collision"
	local oc = f:FindFirstChild("CarSlots"); if oc then oc:Destroy() end
	local cars = Instance.new("Model"); cars.Name = "CarSlots"   -- 폐차 자리 (폐차 배치 때 실제 차로 바꾸고 지움 — 투명 충돌로 남기지 않음)
	for _, r in DATA do
		local p = Instance.new((r[2] == "wedge" or r[2] == "ramp0") and "WedgePart" or "Part")
		local c = COL[r[2]]
		p.Name = r[1]; p.Material = c[1]; p.Color = Color3.fromRGB(c[2], c[3], c[4])
		if r[2] == "car" then p.Transparency = .35 end
		p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Size = V(r[6], r[7], r[8])
		p.CFrame = CFrame.new(r[3], r[4], r[5]) * CFrame.fromEulerAnglesYXZ(math.rad(r[9]), math.rad(r[10]), math.rad(r[11]))
		if r[2] == "car" then p:SetAttribute("CarSlot", true) end
		if hidden and r[2] ~= "car" then p.Transparency = 1; p.CastShadow = false end
		p.Parent = r[2] == "car" and cars or m
	end
	if hidden then m:SetAttribute("Hidden", true) end
	m.Parent = f
	if f:FindFirstChild("Cars") then cars:Destroy() else cars.Parent = f end   -- 실제 폐차(parking_cars.lua)가 있으면 빨간 상자는 안 만듦
	local moved = 0
	for _, o in OLD do
		local box = workspace.Town2_Blockout[o[1]]:FindFirstChild(o[2])
		if box then box:SetAttribute("OrigParent", box.Parent:GetFullName()); box.Parent = bin(); moved += 1 end
	end
	game:GetService("ChangeHistoryService"):SetWaypoint("주차 빌딩 상자 모형")
	return "상자 " .. #DATA .. ", 블록아웃 옮김 " .. moved
end

-- 2) 검사
local out = {}
local F = workspace.Town2_Parking
local changed = {}
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and not p:IsDescendantOf(F) and p.Position.X > 420 and p.Position.X < 710 and p.Position.Z < -1740 and p.Position.Z > -1890 then
		p.CanQuery = true; table.insert(changed, p)
	end
end
task.wait()
local op = OverlapParams.new(); op.FilterDescendantsInstances = { F }; op.MaxParts = 400
local hits = {}
local mine = F.Collision:GetChildren()
if F:FindFirstChild("Cars") then for _, p in F.Cars:GetDescendants() do if p:IsA("BasePart") and p.CanQuery then table.insert(mine, p) end end end
if F:FindFirstChild("CarSlots") then for _, p in F.CarSlots:GetChildren() do table.insert(mine, p) end end
for _, p in mine do
	for _, q in workspace:GetPartsInPart(p, op) do
		if not q:IsA("Terrain") then hits[p.Name .. " x " .. q:GetFullName():sub(1, 90)] = true end
	end
end
local n = 0
for k in hits do n += 1; if n <= 30 then table.insert(out, "겹침 " .. k) end end
table.insert(out, "겹침(밖) " .. n .. " (CanQuery 잠깐 켠 것 " .. #changed .. ")")
for _, p in changed do p.CanQuery = false end
-- 지형이 바닥 위로 솟은 곳 (지상 바닥 윗면 25.0 위 0.3 넘게)
local tr = 0
for x = 452, 664, 8 do
	for z = -1866, -1770, 8 do
		local r = workspace:Raycast(V(x, 200, z), V(0, -200, 0), (function() local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { workspace.Terrain }; return rp end)())
		if r and r.Position.Y > 25.3 then tr += 1 end
	end
end
table.insert(out, "바닥 위로 솟은 지형 점 " .. tr)
local PS = game:GetService("PathfindingService")
local Y = { 25, 37, 49, 61, 73, 85 }
local function at(k, x, z) return V(x, Y[k + 1] + 2.5, z) end
local ent = at(0, 655, -1777)
-- 그 길이 정말 그 시설을 지나는지 (경사로 대신 계단으로 가도 Success 가 나오므로): {x0,x1,z0,z1,y0,y1}
local RAMP = { 644, 667, -1848, -1788, 25, 90 }
local function coreB(ca) return { ca, ca + 12.5, -1830, -1806, 25, 90 } end
local SLAB = { 449, 502, -1847, -1789, 73.5, 86 }
local goals = {
	{ "L1 앞길→입구", V(720, 27, -1560), ent },
	{ "둘레 서쪽→남쪽 사잇길", V(436, 27, -1818), V(560, 27, -1752) },
	{ "사잇길→남쪽 틈 안", V(511, 27, -1752), at(0, 511, -1778) },
	{ "서쪽 틈→안", V(436, 27, -1833), at(0, 462, -1833) },
	{ "입구→1층 북쪽 통로", ent, at(0, 560, -1858) },
	{ "입구→1층 서쪽 통로", ent, at(0, 462, -1818) },
	-- 차 흐름 (2026-12-18 입구·출구 나눔): 사람 길찾기로 걸을 수 있는지만 — 구간마다 그 틈을 정말 지나는지
	{ "앞마당 북쪽→입구 틈→북쪽 통로", V(700, 27, -1860), at(0, 630, -1858), { 662, 674, -1867, -1848, 24, 30 } },
	{ "북쪽 통로→서쪽 통로", at(0, 600, -1858), at(0, 462, -1818) },
	{ "서쪽 통로→남쪽 통로", at(0, 462, -1818), at(0, 560, -1777) },
	{ "남쪽 통로→경사로 밑", at(0, 560, -1777), at(0, 655, -1777) },
	{ "경사로 밑→출구 틈→앞마당", at(0, 655, -1777), V(700, 27, -1776), { 662, 674, -1788, -1767, 24, 30 } },
}
for k = 1, 5 do
	-- 경사로 한 칸씩 (입구→위층 전체로 재면 계단이 더 짧아 경사로를 안 지나는 일이 있음)
	table.insert(goals, { k .. "층→" .. (k + 1) .. "층 경사로", at(k - 1, 655, -1777), at(k, 655, -1860), RAMP })
	table.insert(goals, { (k + 1) .. "층 북쪽→남쪽 통로 서", at(k, 560, -1858), at(k, k == 5 and 530 or 462, -1777) })
	table.insert(goals, { "코어 서 1층→" .. (k + 1) .. "층", at(0, 508, -1809), at(k, 508, -1809), coreB(505) })
	table.insert(goals, { "코어 동 1층→" .. (k + 1) .. "층", at(0, 592, -1809), at(k, 592, -1809), coreB(589) })
end
table.insert(goals, { "무너진 옥상판 5층→옥상", at(4, 476, -1856), at(5, 476, -1776), SLAB })
table.insert(goals, { "옥상 경사로 끝→옥상 서쪽", at(5, 655, -1860), at(5, 520, -1858) })
local bad = 0
for _, g in goals do
	for pass = 1, 2 do
		local p0, p1 = g[pass + 1], g[4 - pass]
		local path = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok, e = pcall(function() path:ComputeAsync(p0, p1) end)
		local w, L = path:GetWaypoints(), 0
		for i = 2, #w do L += (w[i].Position - w[i - 1].Position).Magnitude end
		local s = ok and path.Status.Name or tostring(e)
		local via = ""
		if g[4] and s == "Success" then
			local q, hit = g[4], false
			for _, wp in w do
				local P = wp.Position
				if P.X > q[1] and P.X < q[2] and P.Z > q[3] and P.Z < q[4] and P.Y > q[5] and P.Y < q[6] + 3 then hit = true; break end
			end
			via = hit and " (지남)" or " (안 지남!)"
			if not hit then bad += 1 end
		end
		if s ~= "Success" then bad += 1 end
		if pass == 1 or s ~= "Success" or via == " (안 지남!)" then table.insert(out, string.format("%s%s: %s %.0f%s", g[1], pass == 2 and " (거꾸로)" or "", s, L, via)) end
	end
end
table.insert(out, "길 실패 " .. bad .. " / " .. #goals * 2)
-- 차 상자 훑기 (parking_layout.py FLOW, 13.4×4×27, 지상 바닥 위 0.15..4.15): 맵 전체 파트 (지형·경사로 1층 판·Town2_Parking.Mesh 빼고, CanQuery 꺼진 것 잠깐 켬)
local FLOW = {
--@FLOW@
}
local chg = {}
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and p.Position.X > 420 and p.Position.X < 760 and p.Position.Z < -1740 and p.Position.Z > -1890
		and not (F:FindFirstChild("Mesh") and p:IsDescendantOf(F.Mesh)) then -- 건물 메시는 충돌 없음 (CanCollide 꺼짐), 경계 상자가 차로를 다 덮어 가짜로 걸림 → 뺌 (메시 겹침은 정밀 복사본 검사로)
		p.CanQuery = true; table.insert(chg, p)
	end
end
task.wait()
local cop = OverlapParams.new(); cop.MaxParts = 50
local blocked, nbox, seen = 0, 0, {}
for _, f in FLOW do
	local L = math.max(math.abs(f[4] - f[2]), math.abs(f[5] - f[3])); local k = math.max(1, math.floor(L / 2))
	for i = 0, k do
		local t = i / k
		local cf = CFrame.new(f[2] + (f[4] - f[2]) * t, 25.0 + 0.15 + 2.0, f[3] + (f[5] - f[3]) * t) * CFrame.Angles(0, math.rad(f[6]), 0)
		nbox += 1
		local hit
		for _, q in workspace:GetPartBoundsInBox(cf, V(13.4, 4, 27), cop) do
			if not q:IsA("Terrain") and q.Name ~= "경사로 1층" then hit = q; break end
		end
		if hit then
			blocked += 1
			local key = f[1] .. " x " .. hit:GetFullName():sub(1, 80)
			if not seen[key] then seen[key] = true; table.insert(out, string.format("차 막힘 %s (%.0f,%.0f)", key, cf.X, cf.Z)) end
		end
	end
end
for _, p in chg do p.CanQuery = false end
table.insert(out, "차 상자 " .. nbox .. "곳, 막힘 " .. blocked)
return table.concat(out, "\n")
