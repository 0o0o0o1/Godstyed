-- 버스 차고지 메시 배치 (2026-12-09, 인수인계 0-18). Studio(마을 place) execute_luau 로 실행.
-- 전제: insert_asset 으로 그룹 에셋 BusDepot_Shell (101049670055383) 을 Workspace 에 넣어 둠. 다시 실행하면 Workspace.BusDepot 을 지우고 다시 만듦
--       (그때는 SRC 대신 이전 BusDepot 안 메시를 씀).
-- 원점 (220, 24.5, −306), MeshPart CFrame = 원점CF * CFrame.new(가운데) — 가운데 = exports/BusDepot_centers.json.
-- 메시: 충돌·쿼리·터치 끔. BusDepot.Collision = 블록아웃 파트 복제(투명, 그림자 없음). 블록아웃은 ServerStorage 로.
-- 임시 색·재질 (텍스처 단계에서 맵 SA Clone: 철·버스 = 가로등 철 SA 80247272746742, 콘크리트 = 125301297105006).
local SRC = "BusDepot_Shell"
local ORIG = CFrame.new(220, 24.5, -306)
local C = {
	BD_block = Vector3.new(-0.5, 3.65, 0.75),
	BD_box = Vector3.new(3.8173, 11.948, 1.0242),
	BD_busburnt = Vector3.new(0.9284, 6.05, -10.4359),
	BD_busrust = Vector3.new(-20.3127, 5.9806, -2.073),
	BD_busrust2 = Vector3.new(60.0, 6.45, -3.0),
	BD_cap = Vector3.new(-0.55, 4.1, 0.75),
	BD_char = Vector3.new(0.9284, 5.6, -10.4199),
	BD_conc = Vector3.new(19.65, 9.1, 8.8),
	BD_dark = Vector3.new(3.5, 9.2983, -7.2723),
	BD_drum = Vector3.new(95.0, 1.7, 20.1),
	BD_glass = Vector3.new(52.7612, 12.44, -4.0),
	BD_lamp = Vector3.new(9.8429, 3.3081, -2.0678),
	BD_metal = Vector3.new(17.155, 11.61, -4.9671),
	BD_ofloor = Vector3.new(131.0, 14.25, -4.0),
	BD_oroof = Vector3.new(131.0, 27.0, -4.5),
	BD_owall = Vector3.new(131.0, 14.9, -4.0),
	BD_paint = Vector3.new(9.844, 5.5345, -2.073),
	BD_roof = Vector3.new(57.675, 8.5218, -2.7),
	BD_roof2 = Vector3.new(-52.675, 7.6568, -2.7),
	BD_rubber = Vector3.new(-10.0463, 2.13, -9.1872),
	BD_seat = Vector3.new(9.9058, 3.9733, -1.8672),
	BD_steel = Vector3.new(23.6, 9.134, 6.3499),
	BD_wood = Vector3.new(20.95, 9.15, 1.75),
}
local RGB = {steel = {110, 98, 84}, roof = {128, 124, 116}, conc = {150, 146, 138}, block = {168, 160, 144}, cap = {140, 136, 128}, owall = {176, 168, 150}, oroof = {90, 90, 92}, ofloor = {120, 116, 108}, metal = {120, 122, 124}, busburnt = {70, 60, 54}, busrust = {120, 100, 70}, busrust2 = {96, 112, 96}, char = {30, 28, 26}, dark = {26, 26, 27}, glass = {150, 170, 175}, seat = {60, 70, 96}, rubber = {20, 20, 20}, lamp = {200, 190, 150}, wood = {120, 92, 62}, drum = {92, 70, 56}, box = {150, 125, 90}, paint = {200, 200, 196}}
local MAT = {steel = "Metal", roof = "Metal", conc = "Concrete", block = "Concrete", cap = "Concrete", owall = "Concrete", oroof = "Concrete", ofloor = "Concrete", metal = "Metal", busburnt = "Metal", busrust = "Metal", busrust2 = "Metal", char = "SmoothPlastic", dark = "SmoothPlastic", glass = "Glass", seat = "Fabric", rubber = "SmoothPlastic", lamp = "SmoothPlastic", wood = "Wood", drum = "Metal", box = "Cardboard", paint = "SmoothPlastic"}

local SS = game:GetService("ServerStorage")
local meshes = {}
local src = workspace:FindFirstChild(SRC)
local old = workspace:FindFirstChild("BusDepot")
for _, root in ipairs({src, old}) do
	if root then
		for _, d in ipairs(root:GetDescendants()) do
			if d:IsA("MeshPart") and C[d.Name] and not meshes[d.Name] then meshes[d.Name] = d end
		end
	end
end
local missing = {}
for name in pairs(C) do
	if not meshes[name] then table.insert(missing, name) end
end
if #missing > 0 then
	return "missing meshes: " .. table.concat(missing, ", ")
end
local model = Instance.new("Model")
model.Name = "BusDepot"
for name, c in pairs(C) do
	local m = meshes[name]
	m.Parent = model
	m.Anchored = true
	m.CanCollide = false; m.CanQuery = false; m.CanTouch = false
	m.CFrame = ORIG * CFrame.new(c)
	local key = name:sub(4)
	if not RGB[key] then key = (key:gsub("%d+$", "")) end -- 나뉜 재질 (roof2)
	local col = RGB[key]
	if col then m.Color = Color3.fromRGB(col[1], col[2], col[3]) end
	local mt = MAT[key]
	if mt then m.Material = Enum.Material[mt] end
	if key == "glass" then m.Transparency = 0.6 end
	m.CastShadow = key ~= "glass"
end
if src then src:Destroy() end
if old then old:Destroy() end

-- 충돌 = 블록아웃 복제
local bo = workspace:FindFirstChild("BusDepot_Blockout") or SS:FindFirstChild("BusDepot_Blockout")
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
model.Parent = workspace
if bo.Parent == workspace then bo.Parent = SS end
return string.format("meshes %d, collision %d, blockout -> %s", #model:GetChildren() - 1, nCol, bo:GetFullName())
