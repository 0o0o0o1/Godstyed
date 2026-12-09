-- Town2 블록아웃 빌더 (템플릿). 자료 줄은 scripts/town2_blockout.py 가 아래 DATA 자리에 넣는다.
-- 줄 종류: B 상자(+로터리 원 자르기) / W 쐐기 / T 기울인 판 / C 원기둥 / R 고리(입구 잘림) / D 점선 / Z 횡단보도 / Q 원 점선
local D = {
--@@DATA@@
}
local M = Enum.Material
local STY = { -- 색, 재질
	L0 = {Color3.fromRGB(196, 190, 176), M.Ground}, L1 = {Color3.fromRGB(170, 178, 146), M.Ground}, L2 = {Color3.fromRGB(146, 162, 124), M.Ground},
	WALL = {Color3.fromRGB(140, 134, 124), M.Concrete}, CLIFF = {Color3.fromRGB(110, 98, 86), M.Rock}, HILL = {Color3.fromRGB(110, 132, 84), M.Grass},
	STAIR = {Color3.fromRGB(196, 130, 100), M.Concrete}, ROAD = {Color3.fromRGB(62, 62, 64), M.Asphalt}, WALK = {Color3.fromRGB(158, 155, 148), M.Pavement},
	CURB = {Color3.fromRGB(190, 188, 180), M.Concrete}, LINE = {Color3.fromRGB(232, 232, 226), M.SmoothPlastic}, YLINE = {Color3.fromRGB(222, 178, 44), M.SmoothPlastic},
	GRASS = {Color3.fromRGB(98, 128, 76), M.Grass}, HWY = {Color3.fromRGB(150, 147, 140), M.Concrete}, PIER = {Color3.fromRGB(160, 157, 150), M.Concrete},
	BROKEN = {Color3.fromRGB(181, 69, 43), M.Concrete}, DEBRIS = {Color3.fromRGB(128, 100, 72), M.Pebble},
	EXIST = {Color3.fromRGB(91, 111, 140), M.SmoothPlastic}, BUNDLE = {Color3.fromRGB(122, 91, 140), M.SmoothPlastic},
	PLAN = {Color3.fromRGB(192, 138, 62), M.SmoothPlastic}, NEW = {Color3.fromRGB(62, 140, 106), M.SmoothPlastic},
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

local tmp = Instance.new("Folder"); tmp.Name = "Town2_tmp"; tmp.Parent = workspace
local groups, counts, fails, ncsg = {}, {}, {}, 0
local function grp(n)
	if not groups[n] then local f = Instance.new("Folder"); f.Name = n; groups[n] = f; counts[n] = 0 end
	return groups[n]
end
local function label(p, text)
	if not text or text == "" then return end
	local bb = Instance.new("BillboardGui"); bb.Size = UDim2.fromOffset(220, 36); bb.AlwaysOnTop = true
	bb.MaxDistance = 4000; bb.StudsOffsetWorldSpace = Vector3.new(0, 6, 0); bb.LightInfluence = 0
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1
	t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0.3; t.Text = text; t.Parent = bb; bb.Parent = p
end
local function style(p, col, tr)
	local s = STY[col] or {Color3.new(1, 0, 1), M.SmoothPlastic}
	p.Anchored = true; p.Color = s[1]; p.Material = s[2]; p.Transparency = tr
	if tr > 0.3 then p.CastShadow = false end
	if col == "LINE" or col == "YLINE" then p.CanCollide = false; p.CastShadow = false end
end
local function mk(cls, n, col, tr)
	local p = Instance.new(cls); p.Name = n; style(p, col, tr); return p
end
local function boxP(n, col, tr, x0, x1, y0, y1, z0, z1)
	local p = mk("Part", n, col, tr)
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	return p
end
local function cylP(n, col, tr, cx, cz, r, y0, y1)
	local p = mk("Part", n, col, tr); p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(y1 - y0, r * 2, r * 2)
	p.CFrame = CFrame.new(cx, (y0 + y1) / 2, cz) * CFrame.Angles(0, 0, math.pi / 2)
	return p
end
local function csg(p, cutters, n, col, tr)
	p.Parent = tmp
	for _, c in cutters do c.Parent = tmp end
	local u = p:SubtractAsync(cutters, Enum.CollisionFidelity.Default)
	for _, c in cutters do c:Destroy() end
	p:Destroy()
	u.Name = n; u.UsePartColor = true; style(u, col, tr)
	ncsg += 1
	return u
end
local DIR = { N = Vector3.new(0, 0, -1), S = Vector3.new(0, 0, 1), E = Vector3.new(1, 0, 0), W = Vector3.new(-1, 0, 0) }
local function put(g, p, lab)
	label(p, lab); p.Parent = grp(g); counts[g] += 1
end
for i, r in D do
	local ok, err = pcall(function()
		local k, g, n, col, tr = r[1], r[2], r[3], r[4], r[5]
		if k == "B" then
			local p = boxP(n, col, tr, r[6], r[7], r[8], r[9], r[10], r[11])
			if r[13] then
				p = csg(p, {cylP("c", col, 0, r[13], r[14], r[15], r[8] - 1, r[9] + 1)}, n, col, tr)
			end
			put(g, p, r[12])
		elseif k == "W" then
			local p = mk("WedgePart", n, col, tr)
			local d = DIR[r[12]]
			local wx, wz = r[7] - r[6], r[11] - r[10]
			local run = (d.X ~= 0) and wx or wz
			local wid = (d.X ~= 0) and wz or wx
			p.Size = Vector3.new(wid, r[9] - r[8], run)
			local c = Vector3.new((r[6] + r[7]) / 2, (r[8] + r[9]) / 2, (r[10] + r[11]) / 2)
			local back = tallBack and d or -d -- 로컬 +Z 가 가리킬 방향
			p.CFrame = CFrame.lookAt(c, c - back)
			put(g, p, r[13])
		elseif k == "T" then
			local p = mk("Part", n, col, tr)
			local a, b = Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11])
			local w, th = r[12], r[13]
			p.Size = Vector3.new(w, th, (b - a).Magnitude)
			p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -th / 2, 0)
			put(g, p, r[14])
		elseif k == "C" then
			put(g, cylP(n, col, tr, r[6], r[7], r[8], r[9], r[10]), r[11])
		elseif k == "R" then -- cx cz rin rout y0 y1 lab, 입구 사각형들
			local cx, cz, y0, y1 = r[6], r[7], r[10], r[11]
			local cut = {cylP("c", col, 0, cx, cz, r[8], y0 - 1, y1 + 1)}
			for j = 13, #r, 4 do
				table.insert(cut, boxP("c", col, 0, r[j], r[j + 1], y0 - 1, y1 + 1, r[j + 2], r[j + 3]))
			end
			put(g, csg(cylP(n, col, tr, cx, cz, r[9], y0, y1), cut, n, col, tr), r[12])
		elseif k == "D" or k == "Z" then -- 점선(긴 축 따라) / 횡단보도(줄 반복 축)
			local x0, x1, y0, y1, z0, z1, ax = r[6], r[7], r[8], r[9], r[10], r[11], r[12]
			local f = Instance.new("Folder"); f.Name = n
			local dash, gap = r[13] or 2, r[14] or 2
			local a0, a1 = (ax == "x") and x0 or z0, (ax == "x") and x1 or z1
			local t = a0
			while t < a1 - 0.5 do
				local e = math.min(t + dash, a1)
				local p = (ax == "x") and boxP(n, col, tr, t, e, y0, y1, z0, z1) or boxP(n, col, tr, x0, x1, y0, y1, t, e)
				p.Parent = f
				t = e + gap
			end
			put(g, f)
		elseif k == "Q" then -- cx cz 반지름 개수 길이 폭 y0 y1
			local f = Instance.new("Folder"); f.Name = n
			for j = 0, r[9] - 1 do
				local a = j / r[9] * math.pi * 2
				local pos = Vector3.new(r[6] + math.cos(a) * r[8], (r[12] + r[13]) / 2, r[7] + math.sin(a) * r[8])
				local p = mk("Part", n, col, tr)
				p.Size = Vector3.new(r[11], r[13] - r[12], r[10])
				p.CFrame = CFrame.lookAt(pos, pos + Vector3.new(-math.sin(a), 0, math.cos(a)))
				p.Parent = f
			end
			put(g, f)
		end
	end)
	if not ok then table.insert(fails, i .. ":" .. tostring(err)) end
end
tmp:Destroy()
root.Parent = workspace
for n, f in groups do f.Parent = root; task.wait() end

-- 검사: 맵 범위, 기존 맵과 겹침, 지형
local zmax, zmin, xmin, xmax, np = -1e9, 1e9, 1e9, -1e9, 0
for _, p in root:GetDescendants() do
	if p:IsA("BasePart") then
		np += 1
		local cf, s = p.CFrame, p.Size
		local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2
		local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2
		zmax = math.max(zmax, cf.Z + hz); zmin = math.min(zmin, cf.Z - hz)
		xmin = math.min(xmin, cf.X - hx); xmax = math.max(xmax, cf.X + hx)
	end
end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = {root}
local others = workspace:GetPartBoundsInBox(CFrame.new(0, 100, -1480), Vector3.new(1840, 400, 1420), op)
local trp = RaycastParams.new(); trp.FilterType = Enum.RaycastFilterType.Include; trp.FilterDescendantsInstances = {workspace.Terrain}
local terr = 0
for x = -900, 900, 40 do for z = -780, -2180, -40 do
	if workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -500, 0), trp) then terr += 1 end
end end
local cs = {}
for n, c in counts do table.insert(cs, n .. " " .. c) end
-- 로터리 둘레 보도 이어짐: 반지름 114 원 위 72 점 중 보도/연석 높이(0.9 이상) 또는 차도 입구
local chk = RaycastParams.new(); chk.FilterType = Enum.RaycastFilterType.Include; chk.FilterDescendantsInstances = {root}
local walk, road, hole = 0, 0, 0
for j = 0, 71 do
	local a = j / 72 * math.pi * 2
	local h = workspace:Raycast(Vector3.new(math.cos(a) * 114, 50, -1160 + math.sin(a) * 114), Vector3.new(0, -60, 0), chk)
	if not h then hole += 1 elseif h.Position.Y > 0.9 then walk += 1 else road += 1 end
end
return string.format("줄 %d, 파트 %d, CSG %d, 실패 %d %s\n%s\n범위 x %.0f..%.0f z %.0f..%.0f\n다른 파트 겹침 %d, 지형 %d\n로터리 r114: 보도 %d 차도 %d 빈칸 %d",
	#D, np, ncsg, #fails, table.concat(fails, " | "), table.concat(cs, ", "), xmin, xmax, zmin, zmax, #others, terr, walk, road, hole)
