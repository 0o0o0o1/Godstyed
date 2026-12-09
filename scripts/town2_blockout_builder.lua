-- Town2 블록아웃 빌더 (템플릿). 자료 줄은 scripts/town2_blockout.py 가 아래 DATA 자리에 넣는다.
local D = {
--@@DATA@@
}
local COLORS = {
	L0 = Color3.fromRGB(205, 200, 188), L1 = Color3.fromRGB(176, 186, 156), L2 = Color3.fromRGB(150, 168, 132),
	WALL = Color3.fromRGB(120, 112, 100), CLIFF = Color3.fromRGB(104, 92, 80), HILL = Color3.fromRGB(122, 140, 98),
	STAIR = Color3.fromRGB(196, 120, 90), ROAD = Color3.fromRGB(70, 70, 72), WALK = Color3.fromRGB(165, 163, 158),
	GRASS = Color3.fromRGB(110, 140, 90), HWY = Color3.fromRGB(95, 93, 90), PIER = Color3.fromRGB(130, 128, 124),
	BROKEN = Color3.fromRGB(181, 69, 43), DEBRIS = Color3.fromRGB(140, 105, 70),
	EXIST = Color3.fromRGB(91, 111, 140), BUNDLE = Color3.fromRGB(122, 91, 140), PLAN = Color3.fromRGB(192, 138, 62),
	NEW = Color3.fromRGB(62, 140, 106),
}
local old = workspace:FindFirstChild("Town2_Blockout")
if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "Town2_Blockout"

-- 쐐기 방향 확인: 키 큰 쪽이 로컬 +Z 인지
local tw = Instance.new("WedgePart"); tw.Anchored = true; tw.Size = Vector3.new(4, 10, 20)
tw.CFrame = CFrame.new(0, 5000, 0); tw.Parent = workspace
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {tw}
local hb = workspace:Raycast(Vector3.new(0, 5100, 8), Vector3.new(0, -200, 0), rp)
local hf = workspace:Raycast(Vector3.new(0, 5100, -8), Vector3.new(0, -200, 0), rp)
local tallBack = (hb and hb.Position.Y or 0) > (hf and hf.Position.Y or 0)
tw:Destroy()

local groups, counts, fails = {}, {}, {}
local function grp(n)
	if not groups[n] then local f = Instance.new("Folder"); f.Name = n; groups[n] = f; counts[n] = 0 end
	return groups[n]
end
local function label(p, text)
	if text == "" then return end
	local bb = Instance.new("BillboardGui"); bb.Size = UDim2.fromOffset(220, 36); bb.AlwaysOnTop = true
	bb.MaxDistance = 4000; bb.StudsOffsetWorldSpace = Vector3.new(0, 6, 0); bb.LightInfluence = 0
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1
	t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0.3; t.Text = text; t.Parent = bb; bb.Parent = p
end
local function mk(cls, g, n, col, tr)
	local p = Instance.new(cls); p.Name = n; p.Anchored = true; p.Material = Enum.Material.SmoothPlastic
	p.Color = COLORS[col] or Color3.new(1, 0, 1); p.Transparency = tr; p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if tr > 0.3 then p.CastShadow = false end
	counts[g] += 0
	return p
end
local DIR = { N = Vector3.new(0, 0, -1), S = Vector3.new(0, 0, 1), E = Vector3.new(1, 0, 0), W = Vector3.new(-1, 0, 0) }
for i, r in D do
	local ok, err = pcall(function()
		local k, g, n, col, tr = r[1], r[2], r[3], r[4], r[5]
		grp(g)
		local p, lab
		if k == "B" then
			p = mk("Part", g, n, col, tr)
			p.Size = Vector3.new(r[7] - r[6], r[9] - r[8], r[11] - r[10])
			p.CFrame = CFrame.new((r[6] + r[7]) / 2, (r[8] + r[9]) / 2, (r[10] + r[11]) / 2); lab = r[12]
		elseif k == "W" then
			p = mk("WedgePart", g, n, col, tr)
			local d = DIR[r[12]]
			local wx, wz = r[7] - r[6], r[11] - r[10]
			local run = (d.X ~= 0) and wx or wz
			local wid = (d.X ~= 0) and wz or wx
			p.Size = Vector3.new(wid, r[9] - r[8], run)
			local c = Vector3.new((r[6] + r[7]) / 2, (r[8] + r[9]) / 2, (r[10] + r[11]) / 2)
			local back = tallBack and d or -d -- 로컬 +Z 가 가리킬 방향
			p.CFrame = CFrame.lookAt(c, c - back); lab = r[13]
		elseif k == "T" then
			p = mk("Part", g, n, col, tr)
			local a, b = Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11])
			local w, th = r[12], r[13]
			local cf = CFrame.lookAt((a + b) / 2, b)
			p.Size = Vector3.new(w, th, (b - a).Magnitude)
			p.CFrame = cf * CFrame.new(0, -th / 2, 0); lab = r[14]
		elseif k == "C" then
			p = mk("Part", g, n, col, tr); p.Shape = Enum.PartType.Cylinder
			p.Size = Vector3.new(r[10] - r[9], r[8] * 2, r[8] * 2)
			p.CFrame = CFrame.new(r[6], (r[9] + r[10]) / 2, r[7]) * CFrame.Angles(0, 0, math.pi / 2); lab = r[11]
		end
		label(p, lab or "")
		p.Parent = groups[g]; counts[g] += 1
	end)
	if not ok then table.insert(fails, i .. ":" .. tostring(err)) end
end
root.Parent = workspace
for n, f in groups do f.Parent = root; task.wait() end

-- 검사: 맵 범위, 기존 맵과 겹침, 지형
local zmax, zmin, xmin, xmax = -1e9, 1e9, 1e9, -1e9
for _, p in root:GetDescendants() do
	if p:IsA("BasePart") then
		local cf, s = p.CFrame, p.Size

		local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2
		local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2
		zmax = math.max(zmax, cf.Z + hz); zmin = math.min(zmin, cf.Z - hz)
		xmin = math.min(xmin, cf.X - hx); xmax = math.max(xmax, cf.X + hx)
	end
end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = {root}
local others = workspace:GetPartBoundsInBox(CFrame.new(0, 100, -1480), Vector3.new(1840, 400, 1420), op)
local oname = {}
for i = 1, math.min(#others, 5) do table.insert(oname, others[i]:GetFullName()) end
local trp = RaycastParams.new(); trp.FilterType = Enum.RaycastFilterType.Include; trp.FilterDescendantsInstances = {workspace.Terrain}
local terr = 0
for x = -900, 900, 40 do for z = -780, -2180, -40 do
	if workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -500, 0), trp) then terr += 1 end
end end
local cs = {}
for n, c in counts do table.insert(cs, n .. " " .. c) end
-- 쐐기 확인: 대계단 1 아래쪽(남) 끝이 낮고 북쪽 끝이 높은지
local chk = RaycastParams.new(); chk.FilterType = Enum.RaycastFilterType.Include; chk.FilterDescendantsInstances = {root}
local s1 = workspace:Raycast(Vector3.new(0, 300, -1470), Vector3.new(0, -400, 0), chk)
local s2 = workspace:Raycast(Vector3.new(0, 300, -1486), Vector3.new(0, -400, 0), chk)
return string.format("줄 %d, 실패 %d %s\n%s\n범위 x %.0f..%.0f z %.0f..%.0f\n다른 파트 겹침 %d %s\n지형 맞음 %d\n대계단 높이 %.1f→%.1f (tallBack %s)",
	#D, #fails, table.concat(fails, " | "), table.concat(cs, ", "), xmin, xmax, zmin, zmax, #others,
	table.concat(oname, ", "), terr, s1 and s1.Position.Y or -1, s2 and s2.Position.Y or -1, tostring(tallBack))
