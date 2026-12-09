-- 0-16 추모 쉼터 텍스처 붙이기 (마을 place, execute_luau 로 그대로 실행, 다시 실행 가능)
-- 새로 구운 것 = exports/texture_ids.json "Memorial" (scripts/memorial_textures.py), 나머지 = 맵 것.
local M = workspace.Memorial
local CH = workspace.Chapel_Site.Chapel
local function clear(p) for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end end
local function plain(p) p.Material = Enum.Material.Plastic; p.MaterialVariant = ""; p.Color = Color3.new(1, 1, 1) end

-- 맵 SA Clone: stone·mortar = CH_stone (= 묘지 영묘 돌, UV 8), cap = CH_trim (영묘 테두리, UV 10)
for name, src in { stone = CH.CH_stone, mortar = CH.CH_stone, cap = CH.CH_trim } do
	local p = M["Memorial_" .. name]; clear(p)
	local c = src:FindFirstChildOfClass("SurfaceAppearance"):Clone()
	if name == "mortar" then c.Color = Color3.new(0.7, 0.7, 0.7) end
	c.Parent = p; plain(p)
end
-- 맵 재질
local pv = M.Memorial_pave; pv.Material = Enum.Material.Concrete; pv.MaterialVariant = "Sidewalk_Worn"
pv.Color = workspace.CityRoadNetwork.Sidewalks.Sidewalk.Color
local w = M.Memorial_wood; w.Material = Enum.Material.WoodPlanks; w.MaterialVariant = "Shop_Wood_Boards"; w.Color = CH.CH_wood.Color
local r = M.Memorial_rust; r.Material = Enum.Material.Metal; r.MaterialVariant = ""; r.Color = CH.CH_metal.Color
local i = M.Memorial_iron; i.Material = Enum.Material.Metal; i.MaterialVariant = ""; i.Color = Color3.new(0.2, 0.19, 0.18)
M.Memorial_soil.Material = Enum.Material.Ground
M.Memorial_frame.Material = Enum.Material.Wood
M.Memorial_ash.Material = Enum.Material.Slate
M.Memorial_stem.Material = Enum.Material.Grass
M.Memorial_wax.Material = Enum.Material.SmoothPlastic
-- 화단 마른 나무 (ForestKit Tree_DeadB 는 텍스처 없음 → 나무껍질 MV)
local dt = M.Dressing.DeadTree.Tree_DeadB
dt.Material = Enum.Material.Wood; dt.MaterialVariant = "Tree_Bark"; dt.Color = Color3.fromRGB(110, 98, 86)

-- 새로 구운 SA
local T = {
	cloth = { "135591533602890", "106114826951966", "71597909246670" },
	flower = { "124932907662174", "101852220073751", "103703087786070" },
	paper = { "110517576207238", "76124902800888", "115096510086637" },
	photo = { "133926408151222", "78594654636635", "87046705917384" },
	plush = { "106431538815830", "80872219580703", "115966889815684" },
	plush2 = { "108821753229317", "79677984161479", "120013311757471" },
	tarp = { "91383988837049", "136983598887675", "136218504959213" },
	wrap = { "129872097157646", "135320565552972", "72703019952864" },
}
for name, t in T do
	local p = M["Memorial_" .. name]; clear(p)
	local sa = Instance.new("SurfaceAppearance")
	sa.ColorMap = "rbxassetid://" .. t[1]; sa.NormalMap = "rbxassetid://" .. t[2]; sa.RoughnessMap = "rbxassetid://" .. t[3]
	sa.Parent = p; plain(p)
end
return "ok"
