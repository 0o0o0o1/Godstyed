-- 공사 중 철골 건물 + 쓰러진 크레인 메시 배치 (2026-12-09, 인수인계 0-17). Studio(마을 place) execute_luau 로 실행.
-- 전제: insert_asset 으로 그룹 에셋(SteelFrame_Shell)을 Workspace 에 넣어 둠 (이름 SRC). 다시 실행하면 Workspace.SteelFrame 을 지우고 다시 만듦
--       (그때는 SRC 대신 이전 SteelFrame 안 메시를 씀).
-- 원점 SFB (74, 0.5, −207) · SFC (34, 17, −262), MeshPart CFrame = 원점CF * CFrame.new(가운데) — 가운데 = exports/SteelFrame_centers.json.
-- 메시: 충돌·쿼리·터치 끔. SteelFrame.Collision = 블록아웃 파트 복제(투명, 그림자 없음). 블록아웃은 ServerStorage 로.
-- 임시 색·재질 (텍스처 단계에서 맵 SA Clone: 철 = 가로등 철 SA 80247272746742, 콘크리트 = 125301297105006).
local SRC = "SteelFrame_Shell"
local ORIG = {SFB = CFrame.new(74, 0.5, -207), SFC = CFrame.new(34, 17, -262)}
local C = {
	SFB_bag = Vector3.new(-22.01, 1.58, 44.5),
	SFB_conc = Vector3.new(-0.0, 12.0929, 0.5201),
	SFB_dark = Vector3.new(-1.3947, 14.8261, 23.8),
	SFB_deck = Vector3.new(0.0869, 31.3484, 8.0),
	SFB_drum = Vector3.new(13.52, 1.65, 20.67),
	SFB_fence = Vector3.new(-3.8954, 14.712, 1.2314),
	SFB_glass = Vector3.new(14.65, 4.6, 53.6),
	SFB_net = Vector3.new(-26.6044, 37.5, 7.5884),
	SFB_office = Vector3.new(15.5, 4.0, 49.5),
	SFB_pipe = Vector3.new(-1.4, 24.6, 1.4383),
	SFB_plank = Vector3.new(-12.69, 18.29, 4.3338),
	SFB_plastic = Vector3.new(-21.75, 3.5, 50.5),
	SFB_rebar = Vector3.new(0.2273, 12.1444, 2.9774),
	SFB_steel = Vector3.new(10.76, 30.1, 6.55),
	SFB_steel2 = Vector3.new(-12.665, 30.1, 6.55),
	SFB_wood = Vector3.new(-6.1, 7.5, 16.35),
	SFC_asphalt = Vector3.new(-32.8194, -0.4998, 3.1396),
	SFC_cab = Vector3.new(1.5, 1.0596, 5.4168),
	SFC_conc = Vector3.new(42.4017, 4.5051, 1.2558),
	SFC_crane = Vector3.new(31.8725, 18.34, 2.626),
	SFC_crane2 = Vector3.new(-19.974, 9.7735, -0.752),
	SFC_dark = Vector3.new(-0.4592, 15.5983, 2.247),
	SFC_glass = Vector3.new(1.3705, 0.8553, 5.7004),
	SFC_steel = Vector3.new(14.74, 0.8504, 7.3883),
}
local RGB = {
	steel = {119, 109, 84}, conc = {150, 146, 138}, deck = {107, 109, 112}, rebar = {110, 72, 52}, pipe = {140, 140, 135},
	plank = {140, 110, 76}, net = {70, 110, 72}, fence = {120, 125, 118}, crane = {176, 150, 70}, cab = {190, 176, 122},
	glass = {150, 170, 175}, dark = {26, 26, 27}, asphalt = {70, 70, 72}, plastic = {70, 92, 112}, drum = {92, 70, 56},
	bag = {172, 165, 150}, office = {160, 160, 152}, wood = {120, 92, 62},
}
local MAT = {steel = "Metal", conc = "Concrete", deck = "Metal", rebar = "Metal", pipe = "Metal", plank = "WoodPlanks",
	net = "Fabric", fence = "Metal", crane = "Metal", cab = "Metal", glass = "Glass", dark = "SmoothPlastic", asphalt = "Asphalt",
	plastic = "SmoothPlastic", drum = "Metal", bag = "Fabric", office = "Metal", wood = "Wood"}

local SS = game:GetService("ServerStorage")
local meshes = {}
local src = workspace:FindFirstChild(SRC)
local old = workspace:FindFirstChild("SteelFrame")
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
model.Name = "SteelFrame"
for name, c in pairs(C) do
	local m = meshes[name]
	m.Parent = model
	m.Anchored = true
	m.CanCollide = false; m.CanQuery = false; m.CanTouch = false
	m.CFrame = ORIG[name:sub(1, 3)] * CFrame.new(c)
	local key = name:sub(5)
	if not RGB[key] then key = (key:gsub("%d+$", "")) end -- 나뉜 재질 (steel2 등)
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
local bo = workspace:FindFirstChild("SteelFrame_Blockout") or SS:FindFirstChild("SteelFrame_Blockout")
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
