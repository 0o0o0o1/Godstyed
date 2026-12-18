-- 주차 빌딩 메시 배치 (Town2, 2026-12-18, 인수인계 ⑦-19). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/parking_place.py && python scripts/upload_luau.py ParkingPlace exports/parking_place.lua
--   Studio: loadstring(InsertService:LoadAsset(<ParkingPlace ID>) 안 StringValue)()
-- 먼저 scripts/town2_parking.lua 의 PK_STAGE=1 로 Collision 을 세워 둠 → 이 스크립트가 투명하게 바꿈 (속성 Hidden).
--   (PK_STAGE=1 을 다시 하면 Collision 이 새로 생겨 문짝 상자가 없어지므로 이 스크립트도 다시 실행)
-- 메시 = 그룹 모델 86267868527617 (Parking, 56). 받은 모델은 ServerStorage.Assets.Parking 에 둠 (있으면 바꿈).
-- CFrame = 원점 (558, 24.5, −1818) * 가운데 (exports/Parking_centers.json → CEN). 메시는 충돌·쿼리·터치 끔.
-- 재질 = 맵 것 Clone (conc·step·cap·metal 등, UV 크기 같음) + 전용 텍스처 18 (PK 표: 바닥·경사로·옥상·주차 칸·천장·코어 벽·노란 띠·차단기·층 표시·P 간판).
-- 충돌 더함: 코어 문짝 17 + 입구 섬 위에 떨어진 차단기 팔 1 = 18 (exports/Parking_leaves.json → LEAVES, 속성 Leaf, 투명).
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB = Vector3.new, Color3.fromRGB
local ORIGIN = CFrame.new(558, 24.5, -1818)
local MODEL_ID = 86267868527617
local CEN = {
	--@CENTERS@
}
local LEAVES = { -- {y0, y1, x0,z0, x1,z1, x2,z2, x3,z3}
	--@LEAVES@
}
local F = workspace.Town2_Parking
local cache = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("MeshPart") and not cache[d.Name] and not d:IsDescendantOf(F) then cache[d.Name] = d end
end
local function S(n) return cache[n] or error("재질 원본 없음 " .. n) end
local SM, PL = Enum.Material.SmoothPlastic, Enum.Material.Plastic
local M = { -- {원본} 또는 {원본, SA 색} 또는 {Material, Color, 투명}
	conc = { S("Observatory_conc") }, step = { S("Observatory_conc") }, cap = { S("Observatory_cap") },
	deck = { S("Office_F1_conc") }, ramp = { S("Office_F1_conc") }, stall = { S("Office_F1_conc") }, rstall = { S("Office_F1_conc") },
	roof = { S("Observatory_roof") }, ceil = { S("Observatory_ceil") }, core = { S("Observatory_wall") }, booth = { S("Observatory_wall") },
	metal = { S("Observatory_metal") }, lift = { S("ShopE_metal") }, door = { S("ShopE_metal") }, pipe = { S("Observatory_steel") },
	rebar = { S("Observatory_rebar") }, lamp = { S("StreetLamp_metal") }, jersey = { S("JerseyBarrier_conc") }, sand = { S("SandbagWall_canvas") },
	rail = { Enum.Material.CorrodedMetal, RGB(74, 57, 47) }, glass = { Enum.Material.Glass, RGB(178, 204, 204), .6 },
	dark = { SM, RGB(26, 26, 27) },
}
for _, k in { "hazard", "stripe", "psign", "signa", "signb", "signc", "signd", "signe", "signf" } do M[k] = { S("Observatory_conc") } end -- PK 로 SA 바꿈
for _, k in { "wearf", "wearw", "wearg" } do M[k] = { S("Observatory_conc") } end -- 낡음 조각 (알파 아틀라스, 2026-12-18 반복 티 없앰) → SA AlphaMode Transparency
M.pipe = { S("Observatory_steel"), RGB(150, 52, 44) } -- 스프링클러 관 빨강
M.paint = { S("RP_Cross_B") } -- 지상 바닥 화살표·EXIT 글자 = 도로 칠 (Town2 RoadPaint 낡은 흰 칠 SA, 2026-12-18 입구·출구 나눔)
-- 주차 빌딩 전용 텍스처 (scripts/parking_textures.py, 2026-12-18 낡은 결, 그룹 업로드 = texture_ids.json "Parking"): {Color, Normal, Roughness, Metalness}
-- M 의 원본(MeshPart)을 Clone 한 뒤 SA 를 이것으로 바꿈 → PK 키는 M 에서 꼭 Instance 원본이어야 함. 나머지(conc·step·cap 등)는 맵 것 그대로 (UV 크기 같음).
local PK = {
	ceil = { 110443515097801, 108247184580736, 120422675214470, nil },
	core = { 114162975812776, 129229114257393, 106535372353885, nil },
	deck = { 87528673036911, 78171709007539, 124982343815028, nil },
	hazard = { 72945355906152, 87699059493608, 125509623954722, nil },
	psign = { 102649337047113, 134271564935893, 111635615389833, 94441230799274 },
	ramp = { 131496522641519, 100723405288118, 121558695798883, nil },
	roof = { 131524055172045, 77706184076542, 106407189196277, nil },
	rstall = { 132887431279183, 131702836246802, 105838059239441, nil },
	signa = { 140072452617257, 74714245543545, 127662452249121, 74519748295098 },
	signb = { 85892520212987, 72119163618367, 123614500397243, 90206701531616 },
	signc = { 130661655220005, 137890873362348, 126601532571645, 108495815049469 },
	signd = { 83778756769075, 94206073987413, 137316166626877, 101997411667248 },
	signe = { 91062347460605, 131871146497902, 99937377921920, 96858771968289 },
	signf = { 100637896448498, 71983100738925, 108865744306657, 107305244411916 },
	stall = { 120888605077936, 139765346820018, 88021274042790, nil },
	stripe = { 92975002229330, 76611357529251, 136623984258813, 104981483903859 },
	wearf = { 123335874256624, 115809919445062, 104224641226662, nil },
	wearg = { 102121780650576, 109073072816262, 76060867367095, nil },
	wearw = { 73534530657443, 109569308942604, 109522777854859, nil },
}
local NOSHADOW = { glass = true, paint = true, wearf = true, wearw = true, wearg = true }
local out = {}

-- 모델 받기 → ServerStorage.Assets.Parking
local A = SS:FindFirstChild("Assets") or Instance.new("Folder", SS); A.Name = "Assets"
local oldA = A:FindFirstChild("Parking"); if oldA then oldA:Destroy() end
local lm = IS:LoadAsset(MODEL_ID)
local asset = lm:FindFirstChildWhichIsA("Model") or lm
asset.Name = "Parking"; asset.Parent = A
local src = {}
for _, d in asset:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end

local old = F:FindFirstChild("Mesh"); if old then old:Destroy() end
local hold = SS:FindFirstChild("Town2_ParkingMeshHold"); if hold then hold:Destroy() end -- 입구·출구 나눔 때 잠깐 빼 둔 옛 메시
local mesh = Instance.new("Model"); mesh.Name = "Mesh"
local n = 0
for name, c in CEN do
	local s = src[name]
	local key = name:match("_([%a]+)$")
	local spec = M[key]
	if not s or not spec then table.insert(out, "없음 " .. name); continue end
	local p
	if typeof(spec[1]) == "Instance" then
		p = spec[1]:Clone()
		local tex = p.TextureID
		p:ApplyMesh(s)
		if tex ~= "" then p.TextureID = tex end
		for _, d in p:GetChildren() do if not d:IsA("SurfaceAppearance") then d:Destroy() end end
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if spec[2] then if sa then sa.Color = spec[2] else p.Color = spec[2] end end
		local pt = PK[key]
		if pt then
			if sa then sa:Destroy() end
			sa = Instance.new("SurfaceAppearance"); sa.Name = "ParkingSA"
			local U = function(i) return pt[i] and ("rbxassetid://" .. pt[i]) or "" end
			sa.ColorMap = U(1); sa.NormalMap = U(2); sa.RoughnessMap = U(3); sa.MetalnessMap = U(4)
			if key:match("^wear") then sa.AlphaMode = Enum.AlphaMode.Transparency; p.Transparency = .02 end -- .02 = 알파를 부드럽게 섞음 (0 이면 0.5 에서 딱딱하게 잘림)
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

-- 충돌: 투명 + 문짝·차단기 팔 상자
local COL = F.Collision
for _, p in COL:GetChildren() do if p:GetAttribute("Leaf") then p:Destroy() end end
local nl = 0
for i, L in LEAVES do
	local y0, y1 = L[1], L[2]
	local x0, z0, x1, z1, x2, z2 = L[3], L[4], L[5], L[6], L[7], L[8]
	local cx, cz = (L[3] + L[5] + L[7] + L[9]) / 4, (L[4] + L[6] + L[8] + L[10]) / 4
	local a = V(x1 - x0, 0, z1 - z0)
	local b = V(x2 - x1, 0, z2 - z1)
	local p = Instance.new("Part"); p.Name = "문짝 충돌 " .. i
	p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = V(math.max(a.Magnitude, .3), math.max(y1 - y0, .3), math.max(b.Magnitude, .3))
	p.CFrame = CFrame.new(cx, (y0 + y1) / 2, cz) * CFrame.Angles(0, math.atan2(-a.Z, a.X), 0)
	p:SetAttribute("Leaf", true); p.Parent = COL; nl += 1
end
for _, p in COL:GetChildren() do p.Transparency = 1; p.CastShadow = false end
COL:SetAttribute("Hidden", true)

for _, d in F:GetDescendants() do if d:IsA("PackageLink") or d:IsA("LuaSourceContainer") then d:Destroy() end end
game:GetService("ChangeHistoryService"):SetWaypoint("주차 빌딩 배치")
table.insert(out, ("메시 %d / %d, 문짝·팔 충돌 %d, Assets.Parking %d"):format(n, #mesh:GetChildren(), nl, #asset:GetChildren()))
return table.concat(out, "\n")
