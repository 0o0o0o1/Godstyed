-- Town2 블록아웃 빌더 (템플릿). 자료 줄은 scripts/town2_blockout.py 가 아래 DATA 자리에 넣는다.
-- 줄 종류: B 상자(+로터리 원 자르기) / W 쐐기 / T 기울인 판 / C 원기둥 / R 고리(입구 잘림) / D 점선 / Z 횡단보도 / Q 원 점선
--         고가: G 데크 한 칸 / P T자 교각 / LP 가로등 / S 표지판 문 / RB 끊긴 면 철근 / RU 잔해 더미 / L 기울인 원기둥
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
	BARRIER = {Color3.fromRGB(178, 175, 166), M.Concrete}, JOINT = {Color3.fromRGB(58, 58, 60), M.DiamondPlate},
	LAMP = {Color3.fromRGB(84, 88, 92), M.Metal}, LIGHT = {Color3.fromRGB(255, 226, 170), M.Neon},
	SIGN = {Color3.fromRGB(34, 96, 62), M.Metal}, REBAR = {Color3.fromRGB(112, 70, 46), M.CorrodedMetal},
	RUBBLE = {Color3.fromRGB(150, 144, 134), M.Concrete},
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
local function sgn(v) return v >= 0 and 1 or -1 end
-- cf 기준(가운데, 데크 방향 = LookVector) 으로 붙는 조각. ox 오른쪽, oy 위, oz 뒤(+Z). w 가로, h 높이, len 길이
local function along(f, cf, n, col, tr, ox, oy, oz, w, h, len)
	local p = mk("Part", n, col, tr); p.Size = Vector3.new(w, h, len)
	p.CFrame = cf * CFrame.new(ox, oy, oz); p.Parent = f; return p
end
-- 단면 쐐기: tall = 키 큰 쪽 (+1 오른쪽, -1 왼쪽), down = 평평한 면이 위
local function alongW(f, cf, n, col, tr, ox, oy, oz, w, h, len, tall, down)
	local p = mk("WedgePart", n, col, tr); p.Size = Vector3.new(len, h, w)
	local Rv, Uv = cf.RightVector, cf.UpVector
	local tdir = tall > 0 and Rv or -Rv
	local Zw = tallBack and tdir or -tdir
	local Yw = down and -Uv or Uv
	local Xw = Yw:Cross(Zw)
	local pos = (cf * CFrame.new(ox, oy, oz)).Position
	p.CFrame = CFrame.fromMatrix(pos, Xw, Yw, Zw); p.Parent = f; return p
end
local function rod(f, n, col, tr, a, b, r)
	local p = mk("Part", n, col, tr); p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new((b - a).Magnitude, r * 2, r * 2)
	p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0); p.Parent = f; return p
end
local function dashes(f, cf, n, col, ox, oy, w, h, len, dash, gap)
	local t = -len / 2 + gap / 2
	while t < len / 2 - 0.5 do
		local e = math.min(t + dash, len / 2)
		along(f, cf, n, col, 0, ox, oy, -(t + e) / 2, w, h, e - t)
		t = e + gap
	end
end
-- 데크 단면: 윗판 40×1.5, 거더 가운데 상자 24×5 + 양옆 쐐기 8×5 (사다리꼴), 방호벽 3.5 (밑 넓음), 분리대 1.3
local function deck(f, a, b, fl, col, tr)
	local len = (b - a).Magnitude
	local cf = CFrame.lookAt((a + b) / 2, b)
	along(f, cf, "윗판", col, tr, 0, -0.75, 0, 40, 1.5, len)
	along(f, cf, "거더", col, tr, 0, -4, 0, 24, 5, len)
	for _, sd in {1, -1} do
		alongW(f, cf, "거더 옆", col, tr, sd * 16, -4, 0, 8, 5, len, -sd, true)
		local open = (sd < 0 and string.find(fl, "l")) or (sd > 0 and string.find(fl, "r"))
		if not open then
			along(f, cf, "방호벽", "BARRIER", tr, sd * 19.4, 1.75, 0, 1.2, 3.5, len)
			alongW(f, cf, "방호벽 밑", "BARRIER", tr, sd * 18.4, 0.6, 0, 0.8, 1.2, len, sd, false)
		end
		along(f, cf, "가장자리 선", "LINE", 0, sd * 17.3, 0.02, 0, 0.5, 0.04, len)
		dashes(f, cf, "차선 점선", "LINE", sd * 9.2, 0.02, 0.5, 0.04, len, 10, 10)
	end
	if string.find(fl, "M") then
		along(f, cf, "분리대", "BARRIER", tr, 0, 0.65, 0, 0.6, 1.3, len)
		along(f, cf, "분리대 밑", "BARRIER", tr, 0, 0.2, 0, 1.8, 0.4, len)
		for _, sd in {1, -1} do along(f, cf, "노란 선", "YLINE", 0, sd * 1.5, 0.02, 0, 0.4, 0.04, len) end
	end
	if string.find(fl, "J") then
		along(f, cf, "신축이음", "JOINT", 0, 0, 0.04, len / 2 - 0.6, 37.5, 0.08, 1.2)
	end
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
		elseif k == "G" then
			local f = Instance.new("Folder"); f.Name = n
			deck(f, Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11]), r[12], col, tr)
			put(g, f, nil)
			if r[13] ~= "" then label(f:FindFirstChild("윗판"), r[13]) end
		elseif k == "P" then -- x z y0 top fx fz r : 기둥 + 해머헤드 머리보(폭 32, 높이 6, 끝 2.5) + 받침
			local x, z, y0, top, r0 = r[6], r[7], r[8], r[9], r[12]
			local f = Instance.new("Folder"); f.Name = n
			local base = Vector3.new(x, top, z)
			local cf = CFrame.lookAt(base, base + Vector3.new(r[10], 0, r[11]))
			cylP("기둥", col, tr, x, z, r0, y0, top - 5.5).Parent = f
			cylP("기둥 밑", col, tr, x, z, r0 + 1.2, y0, y0 + 1.2).Parent = f
			along(f, cf, "머리보", col, tr, 0, -3, 0, 14, 6, 7)
			for _, sd in {1, -1} do
				along(f, cf, "머리보 끝", col, tr, sd * 11.5, -1.25, 0, 9, 2.5, 7)
				alongW(f, cf, "머리보 쐐기", col, tr, sd * 11.5, -4.25, 0, 9, 3.5, 7, -sd, true)
				along(f, cf, "받침", "JOINT", 0, sd * 8, 0.25, 0, 3, 0.5, 3)
			end
			put(g, f, nil)
		elseif k == "LP" then -- 받침 위치(방호벽 위) + 팔 방향
			local f = Instance.new("Folder"); f.Name = n
			local b0 = Vector3.new(r[6], r[7], r[8]); local d = Vector3.new(r[9], 0, r[10])
			rod(f, "기둥", col, tr, b0, b0 + Vector3.new(0, 10, 0), 0.25)
			local tip = b0 + Vector3.new(0, 10.4, 0) + d * 4.5
			rod(f, "팔", col, tr, b0 + Vector3.new(0, 9.6, 0), tip, 0.15)
			local hd = mk("Part", "등", "LIGHT", 0); hd.Size = Vector3.new(0.9, 0.35, 2)
			hd.CFrame = CFrame.lookAt(tip - Vector3.new(0, 0.3, 0), tip - Vector3.new(0, 0.3, 0) + d) ; hd.Parent = f
			put(g, f, nil)
		elseif k == "S" then -- 가운데 윗면 + 진행 방향 + 글 2개
			local f = Instance.new("Folder"); f.Name = n
			local c = Vector3.new(r[6], r[7], r[8])
			local cf = CFrame.lookAt(c, c + Vector3.new(r[9], 0, r[10]))
			for _, sd in {1, -1} do
				along(f, cf, "기둥", col, tr, sd * 19.4, 8.5, 0, 0.9, 10, 0.9)
				local bd = along(f, cf, "표지판", "SIGN", 0, sd * 9.5, 11.6, 0.9, 15, 4.6, 0.3)
				local sgui = Instance.new("SurfaceGui"); sgui.Face = Enum.NormalId.Back; sgui.PixelsPerStud = 20
				local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1
				t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.new(1, 1, 1)
				t.Text = sd < 0 and r[11] or r[12]; t.Parent = sgui; sgui.Parent = bd
			end
			along(f, cf, "보 위", col, tr, 0, 14, 0, 40, 0.8, 0.8)
			along(f, cf, "보 아래", col, tr, 0, 9.0, 0, 40, 0.5, 0.5)
			put(g, f, nil)
		elseif k == "RB" then -- 끊긴 면 철근: x y z(윗면 가운데) 바깥 ox oz 개수 씨앗 폭
			local f = Instance.new("Folder"); f.Name = n
			local rnd = Random.new(r[12])
			local o = Vector3.new(r[9], 0, r[10]); local lat = Vector3.new(-r[10], 0, r[9])
			local c = Vector3.new(r[6], r[7], r[8])
			for j = 1, r[11] do
				local u = rnd:NextNumber(-r[13] / 2 + 1, r[13] / 2 - 1)
				local dy = (math.abs(u) < 11 and rnd:NextNumber() < 0.5) and -rnd:NextNumber(2, 6) or -rnd:NextNumber(0.3, 1.2)
				local p0 = c + lat * u + Vector3.new(0, dy, 0) - o * 0.5
				local L = rnd:NextNumber(2, 7)
				local p1 = p0 + o * L + lat * rnd:NextNumber(-1, 1) + Vector3.new(0, -rnd:NextNumber(0.3, L * 0.6), 0)
				rod(f, "철근", col, tr, p0, p1, 0.12)
			end
			put(g, f, nil)
		elseif k == "RU" then -- 잔해 더미: x y(땅) z 반지름 개수 최소 최대 씨앗
			local f = Instance.new("Folder"); f.Name = n
			local rnd = Random.new(r[13])
			for j = 1, r[10] do
				local a, d = rnd:NextNumber(0, math.pi * 2), r[9] * math.sqrt(rnd:NextNumber())
				local sz = Vector3.new(rnd:NextNumber(r[11], r[12]), rnd:NextNumber(r[11], r[12]) * 0.6, rnd:NextNumber(r[11], r[12]))
				local p = mk("Part", "잔해", col, tr); p.Size = sz
				p.CFrame = CFrame.new(r[6] + math.cos(a) * d, r[7] + sz.Y * 0.25, r[8] + math.sin(a) * d)
					* CFrame.Angles(rnd:NextNumber(-0.5, 0.5), rnd:NextNumber(0, 6.28), rnd:NextNumber(-0.5, 0.5))
				p.Parent = f
			end
			put(g, f, nil)
		elseif k == "L" then
			put(g, rod(Instance.new("Folder"), n, col, tr, Vector3.new(r[6], r[7], r[8]), Vector3.new(r[9], r[10], r[11]), r[12]), r[13])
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
-- 고가 윗면 높이 확인 + 대계단 위 지나갈 수 있는지
local hwc = {}
for _, c in (--@@CHECK@@) do
	local h = workspace:Raycast(Vector3.new(c[2], 300, c[3]), Vector3.new(0, -400, 0), chk)
	table.insert(hwc, string.format("%s %.1f/%.1f", c[1], h and h.Position.Y or -1, c[4]))
end
local function clear(x, z, y0)
	local up = workspace:Raycast(Vector3.new(x, y0 + 0.5, z), Vector3.new(0, 200, 0), chk)
	return up and (up.Position.Y - y0) or 999
end
local stairs = string.format("대계단 위 머리 공간 x0 z-1526 %.1f, x0 z-1536 %.1f, x-30 z-1536 %.1f", clear(0, -1526, 24.5), clear(0, -1536, 24.5), clear(-30, -1536, 24.5))
local fallenOk = workspace:Raycast(Vector3.new(0, 30, -1526), Vector3.new(0, -60, 0), chk)
stairs ..= string.format(", 계단 끝 바닥 %.1f", fallenOk and fallenOk.Position.Y or -1)
return string.format("고가: %s\n%s\n", table.concat(hwc, ", "), stairs) .. string.format("줄 %d, 파트 %d, CSG %d, 실패 %d %s\n%s\n범위 x %.0f..%.0f z %.0f..%.0f\n다른 파트 겹침 %d, 지형 %d\n로터리 r114: 보도 %d 차도 %d 빈칸 %d",
	#D, np, ncsg, #fails, table.concat(fails, " | "), table.concat(cs, ", "), xmin, xmax, zmin, zmax, #others, terr, walk, road, hole)
