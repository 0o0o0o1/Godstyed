-- 맵 격자 재기 (2026-12-22): 위에서 8스터드마다 쏘아 "맨 위에 뭐가 있나"·높이를 재고, 소품 수도 칸마다 셈.
-- 결과는 Studio 기록 파일(%LOCALAPPDATA%/Roblox/logs/*Studio*last.log)에 "TWMAP|..." 줄로 찍힘 (한 줄 1,000자 한계라 900자씩) → scripts/map_grid_view.py 가 그림·숫자로.
-- 게임 파일은 아무것도 안 바꿈.
local X0, X1, Z0, Z1, STEP = -900, 900, -2180, -780, 8
local tag = "TWMAP|" .. tostring(os.time()) .. "|"
local function emit(kind, s)
	local n = 0
	for i = 1, #s, 900 do
		n += 1
		print(tag .. kind .. "|" .. n .. "|" .. s:sub(i, i + 899))
	end
	return n
end
local skip = { workspace.CurrentCamera }
for _, c in workspace:GetChildren() do
	if string.find(c.Name, "_Merged", 1, true) or c.Name == "Town2_Overpass_Stain" or c.Name == "RaidSpawns" or c.Name == "Town2_Spawn" then table.insert(skip, c) end
end
local TOP = { Town2_Shelter = "p", Town2_Buildings = "B", Town2_Police = "B", Town2_Villa = "B", Town2_Warehouse = "B", Town2_Parking = "B", Town2_Observatory = "B",
	Town2_OverpassWest = "O", Town2_OverpassRamps = "O", Town2_RetainingWalls = "W", Town2_CliffStairs = "S", Town2_GrandStairs = "S", Town2_PoliceCars = "p", Town2_Props = "p" }
local function classify(hit)
	local p = hit.Instance
	if p:IsA("Terrain") then
		local m = hit.Material
		if m == Enum.Material.Grass or m == Enum.Material.LeafyGrass then return "g" end
		if m == Enum.Material.Water then return "~" end
		return "t"
	end
	local top = p
	while top.Parent ~= workspace do top = top.Parent end
	local c = TOP[top.Name]
	local full = p:GetFullName()
	if string.find(full, "고가", 1, true) then return "O" end
	if c == "p" then
		if p.Size.Y < 0.6 then return "r" end
		return "p"
	end
	if c then return c end
	if string.find(full, "건물", 1, true) and top.Name == "Town2_Blockout" then return "x" end -- 상자 모형 건물
	if string.find(full, "보도", 1, true) then return "s" end
	if p.Material == Enum.Material.Asphalt or string.find(p.MaterialVariant, "Asphalt", 1, true) or string.find(p.MaterialVariant, "Road", 1, true) then return "r" end
	if p.Material == Enum.Material.Grass or p.Material == Enum.Material.LeafyGrass or p.Material == Enum.Material.Ground then return "g" end
	return "f" -- 그 밖 바닥 (포장·콘크리트)
end
local A = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = skip
local cls, hei, names = {}, {}, {}
local k = 0
for z = Z0 + STEP / 2, Z1, STEP do
	for x = X0 + STEP / 2, X1, STEP do
		k += 1
		if k % 1500 == 0 then task.wait() end
		local from = Vector3.new(x, 320, z)
		local hit, inside
		local ex = {}
		params.FilterDescendantsInstances = skip
		for _ = 1, 14 do -- 투명 파트는 빼고 다시 쏨 (조금 내려 다시 쏘면 얇은 투명판 밑 지형을 놓침)
			hit = workspace:Raycast(from, Vector3.new(0, -500, 0), params)
			if not hit or hit.Instance:IsA("Terrain") or hit.Instance.Transparency < 0.9 then break end
			local full = hit.Instance:GetFullName()
			if string.find(full, "Collision", 1, true) or string.find(full, "Town2_Buildings", 1, true) or string.find(full, "Town2_Police", 1, true) then inside = inside or hit.Position.Y end -- 보이는 메시는 CanQuery 꺼짐, 충돌 상자로 건물을 앎
			table.insert(ex, hit.Instance)
			local all = table.clone(skip)
			for _, e in ex do table.insert(all, e) end
			params.FilterDescendantsInstances = all
		end
		local c, h = ".", 0
		if hit then
			c, h = classify(hit), math.clamp(math.floor((hit.Position.Y + 10) * 4), 0, 4095)
			if c == "f" or c == "x" then
				local p = hit.Instance
				local key = c .. ":" .. p.Parent.Name .. "/" .. p.Name:gsub("[%d%.]+", "#") .. ":" .. p.Material.Name .. ":" .. p.MaterialVariant
				names[key] = (names[key] or 0) + 1
			end
		end
		if inside and (c == "g" or c == "t" or c == "f" or c == "s" or c == "r") and inside - hit.Position.Y > 5 then c = "B" h = math.clamp(math.floor((inside + 10) * 4), 0, 4095) end
		cls[k] = c
		hei[k] = A:sub(h // 64 + 1, h // 64 + 1) .. A:sub(h % 64 + 1, h % 64 + 1)
	end
end
emit("cls", table.concat(cls))
emit("hei", table.concat(hei))
-- 소품 종류별 자리 (Town2_Props 아래 묶음 이름 = 종류). 모델은 하나로 셈.
local list, kinds = {}, {}
local function kindOf(name) local r = name:gsub("^%d+_?", ""):gsub("[_%-]?%d+$", "") return r end
local n = 0
local groups = workspace.Town2_Props:GetChildren()
for _, zn in { "Town2_Shelter" } do -- 새로 채운 구역 (구역을 더 만들면 이름을 여기 넣기): 물건 하나씩 세되 풀·바닥 깔판은 뺌
	local z = workspace:FindFirstChild(zn)
	if z then
		local t = {}
		for _, m in z:GetDescendants() do if m:IsA("Model") and m:GetAttribute("Src") and not m.Name:find("Duck") then table.insert(t, m) end end
		table.insert(groups, { Name = "Zones", kids = t })
	end
end
for _, g in groups do
	local kids = type(g) == "table" and g.kids or g:IsA("BasePart") and { g } or g:GetChildren()
	for _, m in kids do
		n += 1
		if n % 3000 == 0 then task.wait() end
		local pos, vis
		if m:IsA("BasePart") then pos = m.Position vis = m.Transparency < 0.9
		elseif m:IsA("Model") or m:IsA("Folder") then
			local bp = m:FindFirstChildWhichIsA("BasePart", true)
			if bp then pos = m:IsA("Model") and m:GetPivot().Position or bp.Position vis = true end
		end
		if pos and vis then
			local kd = g.Name
			kinds[kd] = kinds[kd] or {}
			table.insert(kinds[kd], ("%d,%d"):format(pos.X, pos.Z))
		end
	end
end
local sum = {}
for kd, t in kinds do
	table.insert(sum, kd .. "=" .. #t)
	emit("prop:" .. kd, table.concat(t, ";"))
end
table.sort(sum)
local nm = {}
for key, c in names do table.insert(nm, { c, key }) end
table.sort(nm, function(a, b) return a[1] > b[1] end)
local out = { "격자 " .. k .. "칸, 묶음 " .. #sum, table.concat(sum, ", ") }
for i = 1, math.min(#nm, 25) do table.insert(out, nm[i][1] .. " " .. nm[i][2]) end
return table.concat(out, "\n")
