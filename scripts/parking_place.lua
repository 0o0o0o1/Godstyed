-- 주차 빌딩 메시 배치 (Town2, 2026-12-18, 인수인계 ⑦-19). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/parking_place.py && python scripts/upload_luau.py ParkingPlace exports/parking_place.lua
--   Studio: loadstring(InsertService:LoadAsset(<ParkingPlace ID>) 안 StringValue)()
-- 먼저 scripts/town2_parking.lua 의 PK_STAGE=1 로 Collision 을 세워 둠 → 이 스크립트가 투명하게 바꿈 (속성 Hidden).
--   (PK_STAGE=1 을 다시 하면 Collision 이 새로 생겨 문짝 상자가 없어지므로 이 스크립트도 다시 실행)
-- 메시 = 그룹 모델 86267868527617 (Parking, 56). 받은 모델은 ServerStorage.Assets.Parking 에 둠 (있으면 바꿈).
-- CFrame = 원점 (558, 24.5, −1818) * 가운데 (exports/Parking_centers.json → CEN). 메시는 충돌·쿼리·터치 끔.
-- 재질 = 지금은 맵 것 Clone / 기본 재질 임시 (다음 세션 ④ 에서 재질 키 31 전용 텍스처로 바꿈 — PK 표 자리).
-- 충돌 더함: 코어 문짝 + 떨어진 차단기 팔 18 (exports/Parking_leaves.json → LEAVES, 속성 Leaf, 투명).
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
local M = { -- {원본} 또는 {원본, SA 색} 또는 {Material, Color, 투명}  (임시)
	conc = { S("Observatory_conc") }, step = { S("Observatory_conc") }, cap = { S("Observatory_cap") },
	deck = { S("Office_F1_conc") }, ramp = { S("Office_F1_conc") }, stall = { S("Office_F1_conc") }, rstall = { S("Office_F1_conc") },
	roof = { S("Observatory_roof") }, ceil = { S("Observatory_ceil") }, core = { S("Observatory_wall") }, booth = { S("Observatory_wall") },
	metal = { S("Observatory_metal") }, lift = { S("ShopE_metal") }, door = { S("ShopE_metal") }, pipe = { S("Observatory_steel") },
	rebar = { S("Observatory_rebar") }, lamp = { S("StreetLamp_metal") }, jersey = { S("JerseyBarrier_conc") }, sand = { S("SandbagWall_canvas") },
	rail = { Enum.Material.CorrodedMetal, RGB(74, 57, 47) }, glass = { Enum.Material.Glass, RGB(178, 204, 204), .6 },
	dark = { SM, RGB(26, 26, 27) }, hazard = { PL, RGB(196, 160, 48) }, stripe = { PL, RGB(170, 52, 44) },
	psign = { PL, RGB(40, 72, 140) },
	signa = { PL, RGB(150, 146, 136) }, signb = { PL, RGB(150, 146, 136) }, signc = { PL, RGB(150, 146, 136) },
	signd = { PL, RGB(150, 146, 136) }, signe = { PL, RGB(150, 146, 136) }, signf = { PL, RGB(150, 146, 136) },
}
-- 주차 빌딩 전용 텍스처 (다음 세션): 키 → {Color, Normal, Roughness, Metalness}. 있으면 SA 를 이것으로 바꿈.
local PK = {
}
local NOSHADOW = { glass = true }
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
