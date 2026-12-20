-- 물류 창고 메시 배치 (Town2, 2026-12-21, 인수인계 ⑦-24). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/warehouse_place.py → exports/warehouse_place.lua 를 execute_luau 로 실행 (표는 파이썬이 채움, 이 파일은 틀)
-- 먼저 scripts/town2_warehouse.lua 의 WH_STAGE=1 로 Collision 을 세워 둠 → 이 스크립트가 투명하게 바꿈 (속성 Hidden). WH_STAGE=1 을 다시 하면 이것도 다시 실행.
-- 받은 모델은 ServerStorage.Assets.Warehouse 에 둠 (있으면 바꿈). CFrame = ORIGIN * 가운데 (exports/Warehouse_centers.json).
-- 재질은 모두 창고 전용 = scripts/warehouse_mats.py (SA·ALPHA·PLAIN). 메시는 충돌·쿼리·터치 끔.
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB = Vector3.new, Color3.fromRGB
local ORIGIN = CFrame.new(-603, 24.5, -1819)
local MODEL_ID = --@MODEL@
local SA = { -- {Color, Normal, Roughness, Metalness, 톤}
	--@SA@
}
local ALPHA = { --@ALPHA@ }
local PLAIN = { -- {Material, Color, 투명}
	--@PLAIN@
}
local CEN = {
	--@CENTERS@
}
local F = workspace.Town2_Warehouse
local COL = F.Collision
local out = {}

local A = SS:FindFirstChild("Assets") or Instance.new("Folder", SS); A.Name = "Assets"
local lm = IS:LoadAsset(MODEL_ID)
local asset = lm:FindFirstChildWhichIsA("Model") or lm
local oldA = A:FindFirstChild("Warehouse"); if oldA then oldA:Destroy() end
asset.Name = "Warehouse"; asset.Parent = A
for _, d in asset:GetDescendants() do if d:IsA("PackageLink") or d:IsA("LuaSourceContainer") then d:Destroy() end end
local src, ns = {}, 0
for _, d in asset:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d; ns += 1 end end

local mesh = Instance.new("Model"); mesh.Name = "Mesh"
local n = 0
for name, c in CEN do
	local s, key = src[name], name:match("_(%a+)$")
	local t, pl = SA[key], PLAIN[key]
	if not s or not (t or pl) then table.insert(out, "없음 " .. name); continue end
	local p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""
	if t then
		local U = function(i) return t[i] and ("rbxassetid://" .. t[i]) or "" end
		local sa = Instance.new("SurfaceAppearance"); sa.Name = "WarehouseSA"
		sa.ColorMap = U(1); sa.NormalMap = U(2); sa.RoughnessMap = U(3); sa.MetalnessMap = U(4); sa.Color = t[5]
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1)
		if ALPHA[key] then sa.AlphaMode = Enum.AlphaMode.Transparency; p.Transparency = .02 else p.Transparency = 0 end -- .02 = 알파를 부드럽게 섞음
		sa.Parent = p
	else
		p.Material = pl[1]; p.Color = pl[2]; p.Transparency = pl[3]
	end
	p.Name = name; p.Size = s.MeshSize; p.CFrame = ORIGIN * CFrame.new(c)
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CastShadow = not ALPHA[key]; p.Parent = mesh; n += 1
end
local old = F:FindFirstChild("Mesh"); if old then old:Destroy() end
mesh.Parent = F

for _, p in COL:GetDescendants() do if p:IsA("BasePart") then p.Transparency = 1; p.CastShadow = false end end
COL:SetAttribute("Hidden", true)
game:GetService("ChangeHistoryService"):SetWaypoint("물류 창고 배치")
table.insert(out, ("메시 %d / 81, Assets.Warehouse %d, 충돌 %d"):format(n, ns, #COL:GetChildren()))
return table.concat(out, "\n")
