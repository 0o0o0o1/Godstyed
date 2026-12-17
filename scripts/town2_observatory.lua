-- 전망대 (Town2, 인수인계 ⑦-17) 상자 모형·검사. 자료는 scripts/observatory_layout.py 가 채움.
--   python scripts/observatory_layout.py && python scripts/upload_luau.py Town2Observatory exports/town2_observatory.lua
-- _G.OB_STAGE = 0 되돌리기 / 1 상자 모형 세우기 / 2 검사 (겹침·길찾기)
-- 출력 Workspace.Town2_Observatory.Collision. 블록아웃 상자 '전망대' → ServerStorage.Town2_BuildingsReplaced (속성 OrigParent).
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local DATA = {
--@DATA@
}
local STAGE = _G.OB_STAGE or 2
local COL = {
	pave = { Enum.Material.Concrete, 150, 146, 138 }, conc = { Enum.Material.Concrete, 138, 135, 128 }, roof = { Enum.Material.Concrete, 122, 119, 112 },
	wall = { Enum.Material.Concrete, 178, 172, 160 }, rail = { Enum.Material.CorrodedMetal, 74, 57, 47 }, steel = { Enum.Material.CorrodedMetal, 74, 57, 47 },
	shade = { Enum.Material.CorrodedMetal, 92, 78, 66 }, prop = { Enum.Material.SmoothPlastic, 96, 110, 120 },
	cyl = { Enum.Material.Concrete, 138, 135, 128 }, wedge = { Enum.Material.Pebble, 128, 122, 112 },
}

local function bin()
	local b = SS:FindFirstChild("Town2_BuildingsReplaced")
	if not b then b = Instance.new("Folder"); b.Name = "Town2_BuildingsReplaced"; b.Parent = SS end
	return b
end

if STAGE == 0 then
	local f = workspace:FindFirstChild("Town2_Observatory")
	if f then f:Destroy() end
	local box = bin():FindFirstChild("전망대")
	if box then box.Parent = workspace.Town2_Blockout["건물"] end
	return "되돌림"
end

if STAGE == 1 then
	local f = workspace:FindFirstChild("Town2_Observatory")
	if not f then f = Instance.new("Folder"); f.Name = "Town2_Observatory"; f.Parent = workspace end
	local old = f:FindFirstChild("Collision")
	local hidden = old and old:GetAttribute("Hidden")
	if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = "Collision"
	for _, r in DATA do
		local p = Instance.new(r[2] == "wedge" and "WedgePart" or "Part")
		if r[2] == "cyl" then p.Shape = Enum.PartType.Cylinder end
		local c = COL[r[2]]
		p.Name = r[1]; p.Material = c[1]; p.Color = Color3.fromRGB(c[2], c[3], c[4])
		p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Size = V(r[6], r[7], r[8])
		p.CFrame = CFrame.new(r[3], r[4], r[5]) * CFrame.fromEulerAnglesYXZ(math.rad(r[9]), math.rad(r[10]), math.rad(r[11]))
		if hidden then p.Transparency = 1; p.CastShadow = false end
		p.Parent = m
	end
	if hidden then m:SetAttribute("Hidden", true) end
	m.Parent = f
	local box = workspace.Town2_Blockout["건물"]:FindFirstChild("전망대")
	if box then box:SetAttribute("OrigParent", box.Parent:GetFullName()); box.Parent = bin() end
	game:GetService("ChangeHistoryService"):SetWaypoint("전망대 상자 모형")
	return "상자 " .. #DATA
end

-- 2) 검사
local out = {}
local F = workspace.Town2_Observatory
local changed = {}
for _, n in { "Town2_Props", "Town2_CliffStairs" } do
	local x = workspace:FindFirstChild(n)
	if x then for _, p in x:GetDescendants() do if p:IsA("BasePart") and not p.CanQuery and p.Position.Z < -1900 and p.Position.Z > -2070 and math.abs(p.Position.X) < 90 then p.CanQuery = true; table.insert(changed, p) end end end
end
task.wait()
local op = OverlapParams.new(); op.FilterDescendantsInstances = { F }; op.MaxParts = 400
local hits = {}
for _, p in F.Collision:GetChildren() do
	for _, q in workspace:GetPartsInPart(p, op) do
		if not q:IsA("Terrain") then hits[p.Name .. " x " .. q:GetFullName():sub(1, 80)] = true end
	end
end
local n = 0
for k in hits do n += 1; if n <= 25 then table.insert(out, "겹침 " .. k) end end
table.insert(out, "겹침(밖) " .. n)
for _, p in changed do p.CanQuery = false end
local PS = game:GetService("PathfindingService")
local P, R = 104.95, 117.95
local goals = {
	{ "절벽 계단 끝 → 테라스", V(-62, 107, -1947), V(-8, P + 2.5, -1954) },
	{ "절벽 계단 끝 → 계단 → 옥상", V(-62, 107, -1947), V(20, R + 2.5, -1969) },
	{ "무너진 슬래브 → 옥상", V(-20, P + 2.5, -1953), V(-20, R + 2.5, -1985.6) },
	{ "옥상 북서 띠 → 발코니", V(-20, R + 2.5, -1985.6), V(3, R + 2.5, -1953) },
	{ "테라스 → 매점 안", V(-8, P + 2.5, -1965), V(10, P + 2.5, -1980) },
	{ "테라스 → 북쪽 길", V(-8, P + 2.5, -1965), V(0, 107.5, -2053) },
	{ "산책로 동쪽 끝", V(-62, 107, -1947), V(62, P + 2.5, -1946) },
	{ "절벽 밑 → 옥상", V(-62, 27, -1870), V(3, R + 2.5, -1953) },
}
for _, g in goals do
	for pass = 1, 2 do
		local a, b = g[pass + 1], g[4 - pass]
		local path = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok, e = pcall(function() path:ComputeAsync(a, b) end)
		local w, L = path:GetWaypoints(), 0
		for i = 2, #w do L += (w[i].Position - w[i - 1].Position).Magnitude end
		table.insert(out, string.format("%s%s: %s %.0f", g[1], pass == 2 and " (거꾸로)" or "", ok and path.Status.Name or tostring(e), L))
	end
end
return table.concat(out, "\n")
