-- 경찰서 메시 배치 (Town2, 2026-12-18, 인수인계 ⑦-18 ③). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/police_place.py && python scripts/upload_luau.py PolicePlace exports/police_place.lua
--   Studio: loadstring(InsertService:LoadAsset(<PolicePlace ID>) 안 Source)()
-- 먼저 scripts/town2_police.lua 의 PO_STAGE=1 로 Collision 을 세워 둠 → 이 스크립트가 투명하게 바꿈 (속성 Hidden).
-- 메시 = 그룹 모델 129330033927235 (Police), 129025065648318 (Police_IvyCH). CFrame = 원점 * 가운데 (exports/Police*_centers.json 을 CEN 에 채움).
-- 재질 = 맵 것 Clone + ApplyMesh + Size = MeshSize. 메시는 충돌·쿼리·터치 끔 (덩굴 포함).
-- 충돌 더함: 문짝·열린 창살문·견사 문 56 (exports/Police_leaves.json → LEAVES, 속성 Leaf, 투명) + 유치장 벤치 상자를 메시에 맞춤.
-- 지형: 발자국(Collision 위에서 아래로 쏴 맞는 칸) 밑 Grass → Ground. 원본 = ServerStorage.Town2_PoliceTerrain (TerrainRegion). 되돌리기 _G.PP_UNDO_TERRAIN = true.
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB, C3 = Vector3.new, Color3.fromRGB, Color3.new
local ORIGIN = CFrame.new(-636, 2.1, -870)
local T = workspace.Terrain
local RMIN = Vector3int16.new(-200, -2, -240) -- 칸(4) 단위: x −800..−460, y −8..8, z −960..−816
local RMAX = Vector3int16.new(-116, 1, -205)
if _G.PP_UNDO_TERRAIN then
	_G.PP_UNDO_TERRAIN = nil
	local b = SS:FindFirstChild("Town2_PoliceTerrain")
	if b then T:PasteRegion(b, RMIN, true); b:Destroy(); return "지형 되돌림" end
	return "백업 없음"
end
local CEN = {
	--@CENTERS@
}
local LEAVES = { -- {y, x0,z0, x1,z1, x2,z2, x3,z3}
	--@LEAVES@
}
local F = workspace.Town2_Police
local cache = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("MeshPart") and not cache[d.Name] and not d:IsDescendantOf(F) then cache[d.Name] = d end
end
local function S(n) return cache[n] or error("재질 원본 없음 " .. n) end
local steel = S("SFB_steel2")
local M = { -- {원본, 색(SA 색 또는 MV 파트 색)} 또는 {Material, Color, 투명}
	-- 건물 (UV 는 원본 빌드 값으로 구움: 인수인계 "재질 후보")
	ext = { S("HospitalMain_F2_ext") }, band = { S("Office_F1_band") }, trim = { S("HospitalMain_F2_trim") }, plaster = { S("HospitalMain_F2_plaster") },
	lobby = { S("Office_F1_plaster") }, floor = { S("HospitalMain_F2_floor") }, stone = { S("Office_F1_stone") }, tile = { S("Office_F1_tile") },
	carpet = { S("Office_F2_carpet") }, ceil = { S("HospitalMain_F2_ceil") }, roof = { S("HospitalMain_F5_roof") }, conc = { S("Office_F1_conc") },
	yard = { S("Memorial_pave"), RGB(190, 186, 176) }, walk = { S("Memorial_pave") }, asph = { S("SFC_asphalt") },
	rebar = { steel, C3(.7, .46, .36) }, steel = { steel, C3(.74, .68, .6) }, metal = { S("ShopE_metal") }, shutter = { S("ShopE_shutter") },
	wood = { S("Memorial_wood") }, rail = { Enum.Material.CorrodedMetal, RGB(74, 57, 47) }, glass = { Enum.Material.Glass, RGB(178, 204, 204), .6 },
	sign = { S("Bus_seat") }, dark = { Enum.Material.SmoothPlastic, RGB(26, 26, 27) }, white = { Enum.Material.SmoothPlastic, RGB(232, 232, 226) },
	-- 소품
	laminate = { S("OfficeProps_F1_laminate") }, seat = { S("OfficeProps_F1_seat") }, paper = { S("OfficeProps_F1_paper") }, screen = { S("OfficeProps_F2_screen") },
	fabric = { S("OfficeProps_F3_fabric") }, leather = { S("OfficeProps_F1_leather") }, paint = { S("OfficeProps_F1_paint") }, box = { S("OfficeProps_F1_box") },
	china = { Enum.Material.SmoothPlastic, RGB(219, 219, 211) }, rubber = { S("Bus_rubber") }, cloth = { S("Memorial_cloth") },
	soil = { Enum.Material.Ground, RGB(61, 48, 35) }, vend = { steel, C3(.86, .4, .34) },
	-- 덩굴 (상가 서쪽 것)
	IvyLeaves = { S("ShopW_CH_I1_IvyLeaves") }, IvyStems = { S("ShopW_CH_I1_IvyStems") },
}
for _, d in workspace:GetDescendants() do -- 투명 이끼 (2×2 아틀라스 89838256211209)
	local sa = d:IsA("MeshPart") and d.Name:find("_Moss") and not d:IsDescendantOf(F) and d:FindFirstChildOfClass("SurfaceAppearance")
	if sa and sa.ColorMap:find("89838256211209") then M.Moss = { d }; break end
end
-- 경찰서 전용 텍스처 (scripts/police_textures.py, 2026-12-18 낡은 결로 다시, 그룹 업로드 = texture_ids.json "Police"): {Color, Normal, Roughness, Metalness}
-- M 의 원본을 Clone 한 뒤 SurfaceAppearance 지도만 이것으로 바꿈 (UV 크기는 원본 빌드 UVSC 그대로, 색 = 흰색)
local POL = {
	ext = { 134717009285326, 124416639570558, 110207541518902, nil },
	band = { 135620047526829, 105414072591279, 98741280369645, nil },
	trim = { 92741117267909, 81537468694962, 111943126549214, nil },
	sign = { 118170739213553, 100490417766287, 123031092345395, 137686361840613 },
	lobby = { 136532689927684, 99598978240888, 124853782751765, nil },
	stone = { 128033566683452, 103784543825316, 71714350302102, 136365360766731 },
	tile = { 116018624696638, 117733151883343, 92884008317531, nil },
	plaster = { 98759193105789, 120061866579565, 90462351440141, nil },
	floor = { 109419573279291, 103713297577644, 126825661471501, nil },
	ceil = { 115629040297181, 103394374289665, 138186081120126, nil },
	roof = { 116938526176795, 70924764393911, 130349701223753, nil },
}
local NOSHADOW = { paper = true, glass = true, Moss = true, screen = true, cloth = true }
local out = {}
local src = {}
for _, id in { 129330033927235, 129025065648318 } do
	local m = IS:LoadAsset(id)
	for _, d in m:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end
end
local old = F:FindFirstChild("Mesh"); if old then old:Destroy() end
local mesh = Instance.new("Model"); mesh.Name = "Mesh"
local n = 0
for name, c in CEN do
	local s = src[name]
	local key = name:match("_([%a]+)$")
	local spec = M[key]
	if not s or not spec or not spec[1] then table.insert(out, "없음 " .. name); continue end
	local p
	if typeof(spec[1]) == "Instance" then
		p = spec[1]:Clone()
		local tex = p.TextureID
		p:ApplyMesh(s)
		if tex ~= "" then p.TextureID = tex end
		for _, d in p:GetChildren() do if not d:IsA("SurfaceAppearance") then d:Destroy() end end
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if spec[2] then if sa then sa.Color = spec[2] else p.Color = spec[2] end end
		local pt = POL[key]
		if pt then
			if sa then sa:Destroy() end
			sa = Instance.new("SurfaceAppearance"); sa.Name = "PoliceSA"
			local A = function(i) return pt[i] and ("rbxassetid://" .. pt[i]) or "" end
			sa.ColorMap = A(1); sa.NormalMap = A(2); sa.RoughnessMap = A(3); sa.MetalnessMap = A(4)
			sa.Parent = p; p.Color = Color3.new(1, 1, 1)
		end
	else
		p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""
		p.Material = spec[1]; p.Color = spec[2]; p.Transparency = spec[3] or 0
	end
	p.Name = name; p.Size = s.MeshSize; p.CFrame = ORIGIN * CFrame.new(c)
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CastShadow = not NOSHADOW[key]; p.Parent = mesh; n += 1
end
mesh.Parent = F

-- 충돌: 투명 + 문짝 상자 + 벤치
local COL = F.Collision
for _, p in COL:GetChildren() do if p:GetAttribute("Leaf") then p:Destroy() end end
local nl = 0
for i, L in LEAVES do
	local x0, z0, x1, z1, x2, z2 = L[2], L[3], L[4], L[5], L[6], L[7]
	local cx, cz = (L[2] + L[4] + L[6] + L[8]) / 4, (L[3] + L[5] + L[7] + L[9]) / 4
	local a = V(x1 - x0, 0, z1 - z0)
	local b = V(x2 - x1, 0, z2 - z1)
	local p = Instance.new("Part"); p.Name = "문짝 충돌 " .. i
	p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = V(a.Magnitude, 7.5, math.max(b.Magnitude, .3))
	p.CFrame = CFrame.new(cx, L[1] + .1 + 3.75, cz) * CFrame.Angles(0, math.atan2(-a.Z, a.X), 0)
	p:SetAttribute("Leaf", true); p.Parent = COL; nl += 1
end
local bench -- 유치장 북쪽 벤치: 창살 앞 (감방 문 사이) 으로 옮김 (④, police_layout −676.5, −881.0, 길이 5)
for _, p in COL:GetChildren() do
	if p.Name == "benchL" and math.abs(p.Position.Y - 2.9) < .5 and p.Position.X > -686 and p.Position.X < -671 and p.Position.Z < -876 and p.Position.Z > -883 then bench = p end
end
if bench then
	bench.Size = V(5, bench.Size.Y, bench.Size.Z); bench.Position = V(-676.5, bench.Position.Y, -881.0)
else table.insert(out, "벤치 상자 못 찾음") end
for _, p in COL:GetChildren() do p.Transparency = 1; p.CastShadow = false end
COL:SetAttribute("Hidden", true)

-- 지형 풀 → 흙 (Collision 발자국 밑)
if not SS:FindFirstChild("Town2_PoliceTerrain") then
	local b = T:CopyRegion(Region3int16.new(RMIN, RMAX)); b.Name = "Town2_PoliceTerrain"; b.Parent = SS
end
local reg = Region3.new(V(RMIN.X, RMIN.Y, RMIN.Z) * 4, (V(RMAX.X, RMAX.Y, RMAX.Z) + V(1, 1, 1)) * 4)
local mt, oc = T:ReadVoxels(reg, 4)
local SZ, ng = mt.Size, 0
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { COL }
local function under(x, z)
	for _, o in { { 0, 0 }, { -1.6, -1.6 }, { 1.6, -1.6 }, { -1.6, 1.6 }, { 1.6, 1.6 } } do
		local h = workspace:Raycast(V(x + o[1], 80, z + o[2]), V(0, -84, 0), rp)
		if h and h.Position.Y > -1 then return true end
	end
	return false
end
for i = 1, SZ.X do for k = 1, SZ.Z do
	local col
	for j = 1, SZ.Y do
		if mt[i][j][k] == Enum.Material.Grass then
			if col == nil then col = under((RMIN.X + i - .5) * 4, (RMIN.Z + k - .5) * 4) end
			if col then mt[i][j][k] = Enum.Material.Ground; ng += 1 end
		end
	end
end end
T:WriteVoxels(reg, 4, mt, oc)

for _, d in F:GetDescendants() do if d:IsA("PackageLink") or d:IsA("LuaSourceContainer") then d:Destroy() end end
game:GetService("ChangeHistoryService"):SetWaypoint("경찰서 배치")
table.insert(out, ("메시 %d / %d, 문짝 충돌 %d, 벤치 %s, 풀→흙 %d칸"):format(n, #mesh:GetChildren(), nl, bench and "맞춤" or "-", ng))
return table.concat(out, "\n")
