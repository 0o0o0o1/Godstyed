-- Town2 미리 받기 목록 만들기 (Edit, 2026-12-22): 맵의 보이는 메시·텍스처·겉모습(SurfaceAppearance)·재질을 자리와 함께 모아 ReplicatedStorage.Town2Preload 에 넣음.
-- 맵에 새 메시를 많이 넣었으면 다시 실행. 쓰는 곳: ReplicatedFirst.Town2Arrival.Preload. 줄 모양: 종류|ID|크기,x/20,z/20;...
local RS = game:GetService("ReplicatedStorage")
local MS = game:GetService("MaterialService")
local UNIT, CELL = 20, 100
local items, order, looks, lookN = {}, {}, {}, 0
local folder = Instance.new("Folder")
folder.Name = "Town2Preload"
local lookFolder = Instance.new("Folder")
lookFolder.Name = "Looks"
lookFolder.Parent = folder
-- 겉모습은 MeshPart 에만 붙으므로 삼각형이 가장 적은 메시를 견본 받침으로 씀 (PreloadAsync 는 겉모습·재질을 받지 않아서, 실제로 세워 두어 받게 함)
local base, baseTris = nil, math.huge
local AS, tried = game:GetService("AssetService"), 0
for _, p in workspace.Town2_Props:GetDescendants() do
	if p:IsA("MeshPart") and p.Size.Magnitude < 2 and p.Transparency == 0 and tried < 40 then
		tried += 1
		local ok, e = pcall(function() return AS:CreateEditableMeshAsync(p.MeshContent) end)
		if ok then
			local f = #e:GetFaces()
			if f > 3 and f < baseTris then base, baseTris = p, f end
			e:Destroy()
		end
	end
end
local function sample(name)
	local m = base:Clone()
	m:ClearAllChildren()
	m.Name, m.Size, m.Anchored, m.CanCollide, m.CanQuery, m.CanTouch, m.CastShadow = name, Vector3.one * 0.12, true, false, false, false, false
	for a in m:GetAttributes() do m:SetAttribute(a, nil) end
	for _, t in m:GetTags() do m:RemoveTag(t) end
	m.Parent = lookFolder
	return m
end
local function add(kind, id, p)
	local key = kind .. "|" .. id
	local it = items[key]
	if not it then
		it = { cells = {} }
		items[key] = it
		table.insert(order, key)
	end
	local c = p.Position
	local size = math.max(p.Size.X, p.Size.Y, p.Size.Z)
	local ck = (c.X // CELL) .. "," .. (c.Z // CELL)
	local old = it.cells[ck]
	if not old or old[1] < size then
		it.cells[ck] = { size, c.X, c.Z }
	end
end
local function num(id)
	return string.match(id, "(%d+)%D*$")
end
local n = 0
for _, p in workspace:GetDescendants() do
	n += 1
	if n % 8000 == 0 then task.wait() end
	if p:IsA("BasePart") and not p:IsA("Terrain") and p.Transparency < 1 then
		if p:IsA("MeshPart") then
			if num(p.MeshId) then add("M", num(p.MeshId), p) end
			if num(p.TextureID) then add("T", num(p.TextureID), p) end
		end
		if p.MaterialVariant ~= "" and MS:FindFirstChild(p.MaterialVariant, true) then
			if not items["V|" .. p.MaterialVariant] then
				local v = Instance.new("Part")
				v.Name, v.Size, v.Anchored, v.CanCollide, v.CanQuery, v.CanTouch, v.CastShadow = p.MaterialVariant, Vector3.one * 0.12, true, false, false, false, false
				v.Material = p.Material
				v.MaterialVariant = p.MaterialVariant
				v.Parent = lookFolder
			end
			add("V", p.MaterialVariant, p)
		end
		for _, d in p:GetChildren() do
			if d:IsA("SurfaceAppearance") then
				local k = d.ColorMap .. d.NormalMap .. d.RoughnessMap .. d.MetalnessMap
				if not looks[k] then
					lookN += 1
					looks[k] = tostring(lookN)
					local c = d:Clone()
					c.Name = "Look"
					for a in c:GetAttributes() do c:SetAttribute(a, nil) end
					c.Parent = sample(looks[k])
				end
				add("L", looks[k], p)
			elseif d:IsA("Decal") and num(d.Texture) then
				add("T", num(d.Texture), p)
			end
		end
	end
end
local lines, count = {}, {}
for _, key in order do
	local s = {}
	for _, c in items[key].cells do
		table.insert(s, ("%d,%d,%d"):format(math.max(1, math.round(c[1])), math.round(c[2] / UNIT), math.round(c[3] / UNIT)))
	end
	table.insert(lines, key .. "|" .. table.concat(s, ";"))
	local k = key:sub(1, 1)
	count[k] = (count[k] or 0) + 1
end
local list = Instance.new("ModuleScript")
list.Name = "List"
list.Source = "-- scripts/town2_preload_list.lua 가 만든 목록 (손으로 고치지 말 것)\nreturn [[\n" .. table.concat(lines, "\n") .. "\n]]\n"
list.Parent = folder
local old = RS:FindFirstChild("Town2Preload")
if old then old:Destroy() end
folder.Parent = RS
game:GetService("ChangeHistoryService"):SetWaypoint("Town2Preload")
return ("메시 %d, 그림 %d, 겉모습 %d, 재질 %d, 글자 %d, 받침 삼각형 %d"):format(count.M or 0, count.T or 0, count.L or 0, count.V or 0, #list.Source, baseTris)
