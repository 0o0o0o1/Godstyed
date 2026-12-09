-- 버스 차고지 덩굴 배치 (2026-12-09, 인수인계 0-18). 마을 place execute_luau 로 실행, 다시 실행 가능.
-- 전제: insert_asset 으로 그룹 에셋 101394661638422 (BusDepot_IvyCH) 를 Workspace 에 이름 SRC 로 넣어 둠.
-- 재질 = ShopStrip 서쪽 덩굴(시청 결) Clone + ApplyMesh, 이끼 = HospitalMain_A_Moss 의 SA 복사.
-- CFrame = BD 원점 (220, 24.5, −306) * 가운데(exports/BusDepot_IvyCH_centers.json), 회전 없음. 충돌·쿼리·터치 끔.
local SRC = "BusDepot_IvySrc"
local ORIGIN = CFrame.new(220, 24.5, -306)
local C = {
	BusDepotGar_I1_IvyLeaves = Vector3.new(1.1953, 8.3153, -0.0124),
	BusDepotGar_I1_IvyStems = Vector3.new(-0.9266, 7.8019, -0.1224),
	BusDepotGar_G_Moss = Vector3.new(-52.7454, -0.01, 17.6317),
	BusDepotOff_I1_IvyLeaves = Vector3.new(127.4017, 14.1038, -5.2878),
	BusDepotOff_I1_IvyStems = Vector3.new(130.3015, 13.6098, -4.1503),
	BusDepotOff_G_Moss = Vector3.new(141.9795, -0.01, 2.2072),
}
local LEAF = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyLeaves", true)
local STEM = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyStems", true)
local MOSS = workspace:FindFirstChild("HospitalMain_A_Moss", true)
local bd = workspace.BusDepot
local folder = bd:FindFirstChild("Ivy") or Instance.new("Folder")
folder.Name = "Ivy"; folder.Parent = bd
local src = workspace:FindFirstChild(SRC)
local out = {}
for name, center in pairs(C) do
	local m = src and src:FindFirstChild(name, true)
	if not m then
		table.insert(out, "missing " .. name)
		continue
	end
	local old = folder:FindFirstChild(name)
	if old then old:Destroy() end
	local p
	if name:find("Moss") then
		p = m:Clone()
		local sa = MOSS and MOSS:FindFirstChildOfClass("SurfaceAppearance")
		if sa then sa:Clone().Parent = p end
		p.Material = MOSS and MOSS.Material or Enum.Material.Grass
		p.Color = MOSS and MOSS.Color or Color3.new(1, 1, 1)
		p.CastShadow = false
	else
		p = (name:find("Leaves") and LEAF or STEM):Clone()
		p:ApplyMesh(m)
		p.Size = m.MeshSize
		if name:find("Leaves") then p.TextureID = "rbxassetid://77669247244330" end
	end
	for _, c in ipairs(p:GetChildren()) do
		if c:IsA("PackageLink") then c:Destroy() end
	end
	p.Name = name
	p.Anchored = true
	p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CFrame = ORIGIN * CFrame.new(center)
	p.Parent = folder
	table.insert(out, string.format("%s %.1f,%.1f,%.1f", name, p.Size.X, p.Size.Y, p.Size.Z))
end
if src then src:Destroy() end
game:GetService("ChangeHistoryService"):SetWaypoint("BusDepot ivy")
return table.concat(out, " | ")
