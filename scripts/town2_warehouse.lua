-- 물류 창고 (Town2 L1, 인수인계 ⑦-24) 상자 모형·검사. 자료는 scripts/warehouse_layout.py 가 채움.
--   python scripts/warehouse_layout.py && python scripts/upload_luau.py Town2Warehouse exports/town2_warehouse.lua
-- _G.WH_STAGE = 0 되돌리기 / 1 상자 모형 세우기 / 2 검사 (바깥 겹침·길찾기)
-- 출력 Workspace.Town2_Warehouse.Collision. 블록아웃 상자·잔해 띠 → ServerStorage.Town2_BuildingsReplaced
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local DATA = {
--@DATA@
}
local STAGE = _G.WH_STAGE or 2
local E = Enum.Material
local C, S_, K = E.Concrete, E.SmoothPlastic, E.CorrodedMetal
local COL = {
	floor = { C, 138, 136, 130 }, base = { C, 168, 164, 154 }, sheet = { S_, 112, 132, 138 }, roof = { S_, 128, 92, 72 }, glass = { E.Glass, 190, 205, 200 },
	door = { S_, 190, 150, 60 }, steel = { S_, 92, 84, 78 }, core = { C, 196, 190, 176 }, deck = { S_, 104, 106, 110 }, rail = { S_, 200, 165, 50 },
	step = { C, 122, 120, 116 }, rack = { S_, 50, 84, 140 }, shelf = { S_, 196, 104, 44 }, prop = { S_, 168, 130, 86 }, fork = { S_, 214, 170, 40 },
	truck = { S_, 150, 60, 50 }, road = { E.Asphalt, 88, 88, 90 }, fallen = { C, 186, 186, 184 }, rubble = { E.Pebble, 128, 122, 112 },
}
local OLD = { { "건물", "물류 창고" }, { "잔해띠", "물류 창고 잔해 띠" } }
local function bin()
	local b = SS:FindFirstChild("Town2_BuildingsReplaced")
	if not b then b = Instance.new("Folder"); b.Name = "Town2_BuildingsReplaced"; b.Parent = SS end
	return b
end
if STAGE == 0 then
	local f = workspace:FindFirstChild("Town2_Warehouse"); if f then f:Destroy() end
	for _, o in OLD do local x = bin():FindFirstChild(o[2]); if x then x.Parent = workspace.Town2_Blockout[o[1]] end end
	return "되돌림"
end
if STAGE == 1 then
	local f = workspace:FindFirstChild("Town2_Warehouse")
	if not f then f = Instance.new("Folder"); f.Name = "Town2_Warehouse"; f.Parent = workspace end
	local old = f:FindFirstChild("Collision"); local hidden = old and old:GetAttribute("Hidden")
	if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = "Collision"
	for _, r in DATA do
		local w = r[2]:sub(1, 2) == "w:"
		local c = COL[w and r[2]:sub(3) or r[2]]
		local p = Instance.new(w and "WedgePart" or "Part")
		p.Name = r[1]; p.Material = c[1]; p.Color = Color3.fromRGB(c[2], c[3], c[4]); p.Anchored = true
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Transparency = r[2] == "glass" and .5 or 0
		p.Size = V(r[6], r[7], r[8])
		p.CFrame = CFrame.new(r[3], r[4], r[5]) * CFrame.fromEulerAnglesYXZ(math.rad(r[9]), math.rad(r[10]), math.rad(r[11]))
		if hidden then p.Transparency = 1; p.CastShadow = false end
		p.Parent = m
	end
	if hidden then m:SetAttribute("Hidden", true) end
	m.Parent = f
	local n = 0
	for _, o in OLD do
		local x = workspace.Town2_Blockout[o[1]]:FindFirstChild(o[2])
		if x then x:SetAttribute("OrigParent", x.Parent:GetFullName()); x.Parent = bin(); n += 1 end
	end
	game:GetService("ChangeHistoryService"):SetWaypoint("물류 창고 상자 모형")
	return "상자 " .. #DATA .. ", 블록아웃 옮김 " .. n
end
-- 2) 검사
local out, changed = {}, {}
local FO = workspace.Town2_Warehouse
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and not p:IsDescendantOf(FO) and p.Position.X > -720 and p.Position.X < -480 and p.Position.Z < -1720 and p.Position.Z > -1900 then p.CanQuery = true; table.insert(changed, p) end
end
task.wait()
local op = OverlapParams.new(); op.FilterDescendantsInstances = { FO }; op.MaxParts = 400
local hits, n = {}, 0
for _, p in FO.Collision:GetChildren() do
	for _, q in workspace:GetPartsInPart(p, op) do if not q:IsA("Terrain") then hits[p.Name .. " x " .. q:GetFullName():sub(1, 100)] = true end end
end
for k in hits do n += 1; if n <= 30 then table.insert(out, "겹침 " .. k) end end
table.insert(out, "겹침(밖) " .. n)
for _, p in changed do p.CanQuery = false end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { workspace.Terrain }
local tr = 0
for x = -682, -522, 4 do for z = -1862, -1776, 4 do
	if x < -564 or z < -1794 then
		local r = workspace:Raycast(V(x, 200, z), V(0, -190, 0), rp)
		if r and r.Position.Y > (x < -564 and 28.4 or 24.75) then tr += 1 end
	end
end end
table.insert(out, "바닥 위로 솟은 지형 점 " .. tr)
local PS = game:GetService("PathfindingService")
local f1, f2, g = 31, 42, 27
local GOALS = {
	{ "마당→지게차 경사로→안", V(-640, g, -1752), V(-650, f1, -1786), { -657, -645, -1778, -1764, 24, 32 } },
	{ "마당→사람 문", V(-672, g, -1760), V(-672, f1, -1784), { -677, -667, -1778, -1766, 24, 32 } },
	{ "절벽 밑→북문", V(-600, g, -1868), V(-633, f1, -1856), { -638, -628, -1870, -1860, 24, 32 } },
	{ "남쪽 마당→달개→찢긴 곳→안", V(-559, g, -1790), V(-588, f1, -1800), { -568, -556, -1822, -1804, 24, 33 } },
	{ "계단 서→2층 데크", V(-650, f1, -1794), V(-670, f2, -1812), { -676, -654, -1798, -1790, 28, 41 } },
	{ "계단 동→북쪽 통로", V(-606, f1, -1850), V(-610, f2, -1857), { -598, -575, -1854, -1846, 28, 41 } },
	{ "데크→사무실 2층→북쪽 통로", V(-670, f2, -1812), V(-640, f2, -1857), { -681, -659, -1860, -1826, 39, 44 } },
	{ "데크→가운데 다리 끝", V(-670, f2, -1812), V(-598, f2, -1802), { -660, -600, -1806, -1798, 39, 44 } },
	{ "바깥→고가 상판 위→북쪽 통로", V(-528, g, -1839), V(-600, f2, -1857), { -565, -540, -1857, -1823, 28, 40 } },
	{ "1층 사무실", V(-654, f1, -1839), V(-670, f1, -1840) },
	{ "골목 A (사무실~선반)", V(-654, f1, -1800), V(-654, f1, -1849), { -660, -648, -1844, -1806, 28, 33 } },
	{ "골목 B~C", V(-588.5, f1, -1800), V(-588.5, f1, -1844), { -594, -583, -1844, -1806, 28, 33 } },
	{ "싸움터 가운데", V(-622, f1, -1786), V(-622, f1, -1848), { -640, -602, -1844, -1806, 28, 33 } },
	{ "트레일러 안", V(-588, f1, -1796), V(-573.8, f1, -1760), { -580, -568, -1776, -1758, 28, 33 } },
}
local bad = 0
for _, q in GOALS do
	local path = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
	local ok, e = pcall(function() path:ComputeAsync(q[2], q[3]) end)
	local s = ok and path.Status.Name or tostring(e)
	local via = ""
	if s == "Success" and q[4] then
		local b, hit = q[4], false
		for _, wp in path:GetWaypoints() do local P = wp.Position; if P.X > b[1] and P.X < b[2] and P.Z > b[3] and P.Z < b[4] and P.Y > b[5] and P.Y < b[6] + 3 then hit = true; break end end
		via = hit and " (지남)" or " (안 지남!)"; if not hit then bad += 1 end
	elseif s ~= "Success" then bad += 1 end
	table.insert(out, q[1] .. ": " .. s .. via)
end
table.insert(out, "길 실패 " .. bad .. " / " .. #GOALS)
local en = SS:FindFirstChild("Assets") and SS.Assets:FindFirstChild("Enemies")
if en then for _, m in en:GetChildren() do if m:IsA("Model") then local s = m:GetExtentsSize(); table.insert(out, string.format("몬스터 %s %.1f×%.1f×%.1f", m.Name, s.X, s.Y, s.Z)) end end end
return table.concat(out, "\n")
