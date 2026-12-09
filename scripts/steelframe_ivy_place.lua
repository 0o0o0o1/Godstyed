-- 공사 중 철골 건물 덩굴 배치 (2026-12-09, 인수인계 0-17). 마을 place execute_luau 로 실행, 다시 실행 가능.
-- 전제: insert_asset 으로 그룹 에셋 106686948883199 (SteelFrame_IvyCH) 를 Workspace 에 이름 SRC 로 넣어 둠.
-- 재질 = ShopStrip 서쪽 덩굴(카페 I1 결) Clone + ApplyMesh + Size = MeshSize + 잎 TextureID 다시.
-- CFrame = SFB 원점 (74, 0.5, −207) * 가운데(exports/SteelFrame_IvyCH_centers.json), 회전 없음. 충돌·쿼리·터치 끔.
local SRC = "SteelFrame_IvySrc"
local ORIGIN = CFrame.new(74, 0.5, -207)
local C = {
	SteelFrame_CH_I1_IvyLeaves = Vector3.new(-2.3217, 13.1288, -3.0),
	SteelFrame_CH_I1_IvyStems = Vector3.new(-1.4046, 12.9383, -2.9921),
}
local TMPL = {
	SteelFrame_CH_I1_IvyLeaves = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyLeaves", true),
	SteelFrame_CH_I1_IvyStems = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyStems", true),
}
local sf = workspace.SteelFrame
local src = workspace:FindFirstChild(SRC)
local out = {}
for name, center in pairs(C) do
	local m = src and src:FindFirstChild(name, true)
	if not m then
		table.insert(out, "missing " .. name)
		continue
	end
	local old = sf:FindFirstChild(name)
	if old then old:Destroy() end
	local p = TMPL[name]:Clone()
	p:ApplyMesh(m)
	p.Size = m.MeshSize
	if name:find("Leaves") then p.TextureID = "rbxassetid://77669247244330" end
	p.Name = name
	p.Anchored = true
	p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CFrame = ORIGIN * CFrame.new(center)
	p.Parent = sf
	table.insert(out, string.format("%s size %.1f,%.1f,%.1f", name, p.Size.X, p.Size.Y, p.Size.Z))
end
if src then src:Destroy() end
game:GetService("ChangeHistoryService"):SetWaypoint("SteelFrame ivy")
return table.concat(out, " | ")
