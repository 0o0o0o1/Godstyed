-- 추모 쉼터 덩굴 배치 (2026-12-09, 인수인계 0-16). 마을 place execute_luau 로 실행, 다시 실행 가능.
-- 전제: insert_asset 으로 그룹 에셋 116846178760844 (Memorial_IvyCH) 를 Workspace 에 이름 SRC 로 넣어 둠.
-- 재질 = ShopStrip 서쪽 덩굴(카페 I1 결) Clone + ApplyMesh + Size = MeshSize + 잎 TextureID 다시.
-- CFrame = 원점 (−190, 0.5, −151) * 가운데(exports/Memorial_IvyCH_centers.json), 회전 없음. 충돌·쿼리·터치 끔.
local SRC = "Memorial_IvySrc"
local ORIGIN = CFrame.new(-190, 0.5, -151)
local C = {
	Memorial_CH_I1_IvyLeaves = Vector3.new(29.6247, 3.3823, 19.6148),
	Memorial_CH_I1_IvyStems = Vector3.new(29.8982, 3.3665, 20.3897),
}
local TMPL = {
	Memorial_CH_I1_IvyLeaves = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyLeaves", true),
	Memorial_CH_I1_IvyStems = workspace.ShopStrip.West:FindFirstChild("ShopW_CH_I1_IvyStems", true),
}
local mem = workspace.Memorial
local src = workspace:FindFirstChild(SRC)
local out = {}
for name, center in pairs(C) do
	local m = src and src:FindFirstChild(name, true)
	if not m then
		table.insert(out, "missing " .. name)
		continue
	end
	local old = mem:FindFirstChild(name)
	if old then old:Destroy() end
	local p = TMPL[name]:Clone()
	p:ApplyMesh(m)
	p.Size = m.MeshSize
	if name:find("Leaves") then p.TextureID = "rbxassetid://77669247244330" end
	p.Name = name
	p.Anchored = true
	p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CFrame = ORIGIN * CFrame.new(center)
	p.Parent = mem
	table.insert(out, string.format("%s size %.1f,%.1f,%.1f", name, p.Size.X, p.Size.Y, p.Size.Z))
end
if src then src:Destroy() end
game:GetService("ChangeHistoryService"):SetWaypoint("Memorial ivy")
return table.concat(out, " | ")
