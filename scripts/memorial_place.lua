-- 추모 쉼터 메시 배치 (2026-12-09, 인수인계 0-16). Studio(마을 place) execute_luau 로 실행.
-- 전제: insert_asset 으로 그룹 에셋(Memorial_Shell)을 Workspace 에 넣어 둠 (이름 SRC). 다시 실행하면 Workspace.Memorial 을 지우고 다시 만듦
--       (그때는 SRC 대신 이전 Memorial 안 메시를 씀).
-- 원점 (−190, 0.5, −151), MeshPart CFrame = 원점CF * CFrame.new(가운데) — 가운데 = exports/Memorial_centers.json.
-- 메시: 충돌·쿼리·터치 끔. Memorial.Collision = 블록아웃 파트 복제(투명, 그림자 없음). 블록아웃은 ServerStorage 로.
-- 나무: 서쪽 잔디 2 = Chapel_Site.Dressing.TreeB 복제, 화단 마른 나무 = ServerStorage.ForestKit.Tree_DeadB_Node 복제 (충돌 끔, 블록아웃 줄기가 충돌).
local SRC = "Memorial_Shell"
local ORIGIN = CFrame.new(-190, 0.5, -151)
local C = {
	Memorial_ash = Vector3.new(83.4821, 1.875, 23.5021),
	Memorial_cap = Vector3.new(30.0049, 4.0, 20.4395),
	Memorial_cloth = Vector3.new(29.7174, 4.4768, 2.86),
	Memorial_flower = Vector3.new(29.2242, 0.6046, 7.1244),
	Memorial_frame = Vector3.new(30.9956, 1.7225, 3.8494),
	Memorial_glass = Vector3.new(30.2779, 1.0185, 5.5895),
	Memorial_iron = Vector3.new(20.96, 1.66, 19.0),
	Memorial_mortar = Vector3.new(30.0, 3.85, 20.75),
	Memorial_paper = Vector3.new(30.4464, 3.3541, 19.735),
	Memorial_pave = Vector3.new(43.0, 0.1, 21.45),
	Memorial_photo = Vector3.new(29.8956, 3.8035, 19.735),
	Memorial_pin = Vector3.new(43.377, 4.1969, 36.397),
	Memorial_plush = Vector3.new(30.7012, 1.21, 5.4517),
	Memorial_plush2 = Vector3.new(28.6319, 1.21, 5.228),
	Memorial_rust = Vector3.new(83.5, 2.1, 23.5),
	Memorial_soil = Vector3.new(30.0, 0.9, 21.0),
	Memorial_stem = Vector3.new(27.6964, 0.3487, 6.8961),
	Memorial_stone = Vector3.new(30.0, 3.8375, 20.75),
	Memorial_string = Vector3.new(29.9309, 2.9641, 19.7137),
	Memorial_tarp = Vector3.new(74.8944, 8.5168, 16.0143),
	Memorial_wax = Vector3.new(29.9124, 0.9948, 5.5092),
	Memorial_wood = Vector3.new(34.8, 5.1342, 21.3),
	Memorial_wrap = Vector3.new(28.5188, 0.6036, 7.1287),
}
-- 임시 색 (Blender RGB 와 같음, 텍스처 단계에서 SA 로 바꿈)
local RGB = {
	stone = {0.6, 0.58, 0.54}, mortar = {0.42, 0.41, 0.38}, cap = {0.66, 0.64, 0.6}, pave = {0.5, 0.49, 0.46},
	soil = {0.24, 0.19, 0.14}, wood = {0.45, 0.34, 0.24}, iron = {0.2, 0.2, 0.21}, rust = {0.42, 0.26, 0.16},
	ash = {0.14, 0.13, 0.12}, tarp = {0.2, 0.33, 0.45}, photo = {0.55, 0.5, 0.45}, paper = {0.86, 0.84, 0.78},
	cloth = {0.7, 0.3, 0.3}, wax = {0.9, 0.87, 0.78}, glass = {0.7, 0.8, 0.8}, wrap = {0.78, 0.74, 0.68},
	flower = {0.38, 0.16, 0.16}, stem = {0.3, 0.27, 0.17}, plush = {0.55, 0.4, 0.28}, plush2 = {0.85, 0.8, 0.76},
	string = {0.6, 0.1, 0.1}, pin = {0.75, 0.2, 0.2}, frame = {0.22, 0.17, 0.13},
}
local MAT = {stone = "Slate", mortar = "Concrete", cap = "Slate", pave = "Concrete", soil = "Ground", wood = "Wood",
	iron = "Metal", rust = "CorrodedMetal", tarp = "Fabric", cloth = "Fabric", plush = "Fabric", plush2 = "Fabric",
	glass = "Glass", frame = "Wood"}

local SS = game:GetService("ServerStorage")
local meshes = {}
local src = workspace:FindFirstChild(SRC)
local old = workspace:FindFirstChild("Memorial")
for _, root in ipairs({src, old}) do
	if root then
		for _, d in ipairs(root:GetDescendants()) do
			if d:IsA("MeshPart") and C[d.Name] and not meshes[d.Name] then meshes[d.Name] = d end
		end
	end
end
local model = Instance.new("Model")
model.Name = "Memorial"
local missing = {}
for name in pairs(C) do
	if not meshes[name] then table.insert(missing, name) end
end
if #missing > 0 then
	return "missing meshes: " .. table.concat(missing, ", ")
end
for name, c in pairs(C) do
	local m = meshes[name]
	do
		m.Parent = model
		m.Anchored = true
		m.CanCollide = false; m.CanQuery = false; m.CanTouch = false
		m.CFrame = ORIGIN * CFrame.new(c)
		local key = (name:gsub("^Memorial_", ""))
		if not RGB[key] then key = (key:gsub("2$", "")) end -- 둘로 나뉜 재질 (stone2 등)
		local col = RGB[key]
		if col then m.Color = Color3.new(col[1], col[2], col[3]) end
		local mt = MAT[key]
		if mt then m.Material = Enum.Material[mt] end
		if key == "glass" then m.Transparency = 0.6 end
		m.CastShadow = not (key == "glass" or key == "string" or key == "pin" or key == "paper" or key == "photo")
	end
end
if src then src:Destroy() end
if old then old:Destroy() end

-- 충돌 = 블록아웃 복제
local bo = workspace:FindFirstChild("Memorial_Blockout") or SS:FindFirstChild("Memorial_Blockout")
local colF = bo:Clone()
colF.Name = "Collision"
local nCol = 0
for _, d in ipairs(colF:GetDescendants()) do
	if d:IsA("BasePart") then
		d.Transparency = 1; d.CastShadow = false; d.CanCollide = true; d.CanQuery = true; d.Anchored = true
		nCol += 1
	end
end
colF.Parent = model

-- 나무 (맵 것 복제)
local dress = Instance.new("Folder")
dress.Name = "Dressing"
dress.Parent = model
local function plant(tpl, name, x, z, groundY, height, yaw, sink)
	local t = tpl:Clone()
	t.Name = name
	for _, d in ipairs(t:GetDescendants()) do
		if d:IsA("BasePart") then d.Anchored = true; d.CanCollide = false; d.CanTouch = false end
	end
	local _, size = t:GetBoundingBox()
	t:ScaleTo(t:GetScale() * height / size.Y)
	t:PivotTo(CFrame.new(t:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw), 0))
	local cf, sz = t:GetBoundingBox()
	-- 바운딩 가운데로 맞춤 (ForestKit Node 는 피벗이 메시에서 멀리 떨어져 있음)
	t:PivotTo(t:GetPivot() + Vector3.new(x - cf.X, groundY - sink - (cf.Y - sz.Y / 2), z - cf.Z))
	t.Parent = dress
end
local treeB = workspace.Chapel_Site.Dressing.TreeB
local dead = SS.ForestKit.Tree_DeadB_Node
plant(treeB, "TreeB_W1", -209.5, -136.5, 0.5, 14, 40, 0.1)
plant(treeB, "TreeB_W2", -199.5, -120.5, 0.5, 12, 200, 0.1)
plant(dead, "DeadTree", -160, -130, 1.4, 11.4, 25, 0.15)

model.Parent = workspace
if bo.Parent == workspace then bo.Parent = SS end
return string.format("meshes %d, collision %d, blockout -> %s", #model:GetChildren() - 2, nCol, bo:GetFullName())
