-- Kit14(판자로 막은 창·문) 를 ServerStorage.Assets.Kit14 로 준비 (한 번만).
-- 모듈마다 Model: 판자 메시 "Mesh" (+ 합판 메시 "Ply") (+ 구멍 막는 투명 상자 "Col").
-- 모델 좌표 = LoadAsset 한 그대로: 원점 = 구멍 가운데 x · 지면 · 벽 접촉면, **바깥(길) = 지역 +Z**.
--   (json off 는 지역 −Z = 바깥 틀이고, LoadAsset 메시는 그걸 Y 180° 돌린 (−x, y, −z) 자리에 회전 0 으로 들어옴
--    — EditableMesh 로 BD_Lean 발이 +Z 쪽인 것 확인. 그래서 돌리지 않고 그대로 씀.)
-- 놓기: M:PivotTo(CFrame.new(구멍x, 0.6, -1048.6)) — ShopStrip 앞면은 바깥 = 세계 +Z 라 회전 없음.
-- 문·창 구멍은 사용자 "진짜로 막기" (2026-12-13) → Col 상자(CanCollide·CanQuery, 길찾기도 막힘).
local MODEL = 100514838752375
local T = "rbxassetid://"
local TEX = {
	Board = { 93683238731126, 111382118756601, 101156373565305 },
	Ply = { 70490562941677, 83262031580744, 123009903967066 },
}
-- hole = 폭, 높이, 구멍 밑 (지면 기준). 막는 상자는 구멍 + 양쪽 0.2, 앞 0..0.4 (Win75 앞 진열대 뒷면 0.47 에 안 닿게).
local HOLE = {
	BD_Door35 = { 3.5, 7.4, 0.2 }, BD_Door25 = { 2.5, 7.4, 0.2 },
	BD_Win75 = { 7.5, 5.6, 0.6 }, BD_Win80 = { 8.0, 2.4, 3.8 }, BD_Win30 = { 3.0, 4.6, 3.0 },
}
local MODS = { "BD_Door35", "BD_Door25", "BD_Win75", "BD_Win80", "BD_Win30", "BD_Bay11", "BD_Bay15", "BD_Lean", "BD_Fallen" }

local A = game:GetService("ServerStorage").Assets
local old = A:FindFirstChild("Kit14"); if old then old:Destroy() end
local K = Instance.new("Folder"); K.Name = "Kit14"
local m = game:GetService("InsertService"):LoadAsset(MODEL)
local parts, out = {}, {}
for _, p in ipairs(m:GetDescendants()) do if p:IsA("MeshPart") then parts[p.Name] = p end end
local function sa(p, key)
	local t = TEX[key]
	local s = Instance.new("SurfaceAppearance")
	s.ColorMap = T .. t[1]; s.NormalMap = T .. t[2]; s.RoughnessMap = T .. t[3]
	s.Parent = p
end
local function prep(p, name, key)
	local cf = p.CFrame
	for _, c in ipairs(p:GetChildren()) do c:Destroy() end
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false
	p.Color = Color3.new(1, 1, 1); p.Material = Enum.Material.Wood
	p.CFrame = cf
	sa(p, key)
end
for _, name in ipairs(MODS) do
	local p = parts[name]
	if not p then table.insert(out, "없음 " .. name) continue end
	local M = Instance.new("Model"); M.Name = name
	prep(p, "Mesh", "Board"); p.Parent = M
	local q = parts[name .. "_Ply"]
	if q then prep(q, "Ply", "Ply"); q.Parent = M end
	local h = HOLE[name]
	if h then
		local b = Instance.new("Part"); b.Name = "Col"
		b.Size = Vector3.new(h[1] + 0.4, h[2], 0.4)
		b.CFrame = CFrame.new(0, h[3] + h[2] / 2, 0.2)
		b.Anchored = true; b.Transparency = 1; b.CanCollide = true; b.CanTouch = false; b.CanQuery = true; b.CastShadow = false
		b.Parent = M
	end
	M.WorldPivot = CFrame.new()
	M.Parent = K
end
m:Destroy(); K.Parent = A
return #K:GetChildren() .. " 개 " .. table.concat(out, "; ")
