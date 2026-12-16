-- Kit16(버려진 물건) 를 ServerStorage.Assets.Kit16 으로 준비 (한 번만).
-- 모듈마다 Model: 아틀라스별 메시 "Metal"/"Soft" (+ 투명 충돌 상자 "Col").
-- 좌표 = LoadAsset 그대로 (Kit14·15 와 같음): 원점 = 바닥 가운데, 지역 X = Blender x, 지역 Z = -Blender y → 앞(-y) = 지역 +Z.
--   (kit16_mesh.json "_좌표" 설명의 X=−x·Z=+y 는 Studio 와 반대 — LoadAsset 위치 = json off 의 X·Z 부호 바꾼 것,
--    선 카트 손잡이(뒤) 정점이 지역 Z −1.6 쪽인 것을 EditableMesh 로 확인, 2026-12-16)
-- 충돌 상자: 카트·유모차·캐리어(선 것)만. 열린 캐리어·더플·옷·봉투는 충돌 없음 (발에 안 걸리게).
local MODEL = 133464137230293
local T = "rbxassetid://"
local TEX = {
	Metal = { Color = 74242748839138, Metalness = 71997304784414, Normal = 118350808802991, Roughness = 94873892490670 },
	Soft = { Color = 140539487001053, Normal = 99069064969710, Roughness = 134824843874202 },
}
local MATERIAL = { Metal = Enum.Material.Metal, Soft = Enum.Material.Fabric }
local V = Vector3.new
local COL = { -- { 가운데, 크기 }
	AB_Cart = { { V(0, 1.45, -0.05), V(1.9, 2.9, 3.2) } },
	AB_CartFallen = { { V(-0.14, 0.95, -0.28), V(3.4, 1.9, 3.4) } },
	AB_Stroller = { { V(0, 1.5, -0.19), V(1.8, 3.0, 3.0) } },
	AB_StrollerFallen = { { V(0.08, 0.9, -0.48), V(3.9, 1.8, 2.4) } },
	AB_Case = { { V(0, 1.1, 0), V(1.5, 2.2, 0.84) } },
}
local A = game:GetService("ServerStorage").Assets
local m = game:GetService("InsertService"):LoadAsset(MODEL)
local K = Instance.new("Folder"); K.Name = "Kit16"
local out, n = {}, 0
for _, p in ipairs(m:GetDescendants()) do
	if p:IsA("MeshPart") then
		local mod, atlas = p.Name:match("^(.*)_(%a+)$")
		local t = TEX[atlas]
		if not t then table.insert(out, "이름 모름 " .. p.Name) continue end
		local M = K:FindFirstChild(mod)
		if not M then M = Instance.new("Model"); M.Name = mod; M.Parent = K end
		local cf = p.CFrame
		for _, c in ipairs(p:GetChildren()) do c:Destroy() end
		p.Name = atlas; p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false
		p.Color = Color3.new(1, 1, 1); p.Material = MATERIAL[atlas]; p.CastShadow = true
		p.Parent = M; p.CFrame = cf; n += 1
		local s = Instance.new("SurfaceAppearance")
		s.ColorMap = T .. t.Color; s.NormalMap = T .. t.Normal; s.RoughnessMap = T .. t.Roughness
		if t.Metalness then s.MetalnessMap = T .. t.Metalness end
		s.Parent = p
	end
end
for mod, list in pairs(COL) do
	local M = K:FindFirstChild(mod)
	if not M then table.insert(out, "없음 " .. mod) continue end
	for _, c in ipairs(list) do
		local b = Instance.new("Part"); b.Name = "Col"; b.Size = c[2]; b.CFrame = CFrame.new(c[1])
		b.Anchored = true; b.Transparency = 1; b.CanCollide = true; b.CanTouch = false; b.CanQuery = true; b.CastShadow = false
		b.Parent = M
	end
end
for _, M in ipairs(K:GetChildren()) do M.WorldPivot = CFrame.new() end
local old = A:FindFirstChild("Kit16"); if old then old:Destroy() end
m:Destroy(); K.Parent = A
-- Kit13·15 처럼 처음에 하얗게 보이는 것 막기: 넣은 뒤 SurfaceAppearance 를 Clone 해 다시 붙임
for _, s in ipairs(K:GetDescendants()) do
	if s:IsA("SurfaceAppearance") then local p = s.Parent; local c = s:Clone(); s:Destroy(); c.Parent = p end
end
return #K:GetChildren() .. " 모듈, 메시 " .. n .. (#out > 0 and ("\n" .. table.concat(out, "\n")) or "")
