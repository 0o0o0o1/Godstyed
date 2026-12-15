-- Kit15(꺼진 모닥불·야영) 를 ServerStorage.Assets.Kit15 로 준비 (한 번만).
-- 모듈마다 Model: 아틀라스별 메시 "Fire"/"Soft"/"Metal" (+ 그을음 판 "Soot") (+ 투명 충돌 상자 "Col").
-- 좌표 = LoadAsset 그대로 (Kit14 와 같음): 원점 = 바닥 가운데, 지역 X = Blender x, 지역 Z = -Blender y → 앞(-y) = 지역 +Z, Blender yaw = Y 회전 그대로.
-- 주의: Kit13 DR_Burnt 는 이 틀에서 Y 180° 돈 틀 → CK_StoveTop 과 맞추려면 드럼을 yaw + 180° 로 놓음.
local MODEL = 132351580632933
local T = "rbxassetid://"
local TEX = {
	Fire = { Color = 70556033863237, Normal = 76278037207165, Roughness = 95289515134654 },
	Soft = { Color = 77464141507104, Normal = 102084271630733, Roughness = 129673528304177 },
	Metal = { Color = 75564168982077, Metalness = 91108917416250, Normal = 132127187869560, Roughness = 84551531197273 },
	Soot = { Color = 114315711898478, Normal = 73303622213562 },
}
local MATERIAL = { Fire = Enum.Material.Rock, Soft = Enum.Material.Fabric, Metal = Enum.Material.Metal, Soot = Enum.Material.Sand }
-- 새하얀 것은 Studio 하늘빛에서 너무 튀어 때 탄 톤으로 곱함 (SurfaceAppearance.Color).
local TINT = {
	ST_Chair = Color3.fromRGB(186, 180, 164), ST_ChairFallen = Color3.fromRGB(186, 180, 164),
	SL_Mattress = Color3.fromRGB(196, 188, 170), ST_Crate = Color3.fromRGB(205, 198, 184),
}
-- 충돌 상자 { 가운데, 크기, X축 기울기(라디안) }. 깡통·배낭·침낭·석쇠는 충돌 없음 (발에 안 걸리게).
local V = Vector3.new
local COL = {
	CF_FireStone = { { V(0, 0.22, 0), V(3.0, 0.44, 3.0) } },
	CF_FireBrick = { { V(0, 0.4, 0.2), V(2.5, 0.8, 2.3) } },
	SL_Mattress = { { V(0, 0.35, 0), V(3.2, 0.7, 6.5) } },
	ST_Log = { { V(0, 0.62, 0), V(4.5, 1.24, 1.1) } },
	ST_Crate = { { V(0, 0.7, 0), V(2, 1.4, 1.4) } },
	ST_Chair = { { V(0, 0.8, 0), V(1.7, 1.6, 1.7) } },
	ST_ChairFallen = { { V(-0.56, 0.7, -1.15), V(1.7, 1.4, 2.4) } },
	ST_Wood = { { V(0, 0.5, 0), V(2.3, 1.0, 2.3) } },
	SL_Tarp = {
		{ V(-3.5, 2, 0), V(0.3, 4, 0.3) }, { V(3.5, 2, 0), V(0.3, 4, 0.3) },
		-- 방수포 비탈: 능선 (y 3.86, z 0) → 땅 (y 0.1, z -3.5)
		{ V(0, 1.95, -1.75), V(7.6, 0.2, 5.1), -math.atan2(3.75, 3.5) },
	},
}
local A = game:GetService("ServerStorage").Assets
local m = game:GetService("InsertService"):LoadAsset(MODEL)
local K = Instance.new("Folder"); K.Name = "Kit15"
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
		p.Color = Color3.new(1, 1, 1); p.Material = MATERIAL[atlas]; p.CastShadow = atlas ~= "Soot"
		p.Parent = M; p.CFrame = cf; n += 1
		local s = Instance.new("SurfaceAppearance")
		s.ColorMap = T .. t.Color; s.NormalMap = T .. t.Normal
		if t.Roughness then s.RoughnessMap = T .. t.Roughness end
		if t.Metalness then s.MetalnessMap = T .. t.Metalness end
		if atlas == "Soot" then s.AlphaMode = Enum.AlphaMode.Transparency end
		if TINT[mod] then s.Color = TINT[mod] end
		s.Parent = p
	end
end
for mod, list in pairs(COL) do
	local M = K:FindFirstChild(mod)
	if not M then table.insert(out, "없음 " .. mod) continue end
	for _, c in ipairs(list) do
		local b = Instance.new("Part"); b.Name = "Col"; b.Size = c[2]
		b.CFrame = CFrame.new(c[1]) * CFrame.Angles(c[3] or 0, 0, 0)
		b.Anchored = true; b.Transparency = 1; b.CanCollide = true; b.CanTouch = false; b.CanQuery = true; b.CastShadow = false
		b.Parent = M
	end
end
for _, M in ipairs(K:GetChildren()) do
	M.WorldPivot = CFrame.new()
	for _, p in ipairs(M:GetChildren()) do
		if p:IsA("MeshPart") then table.insert(out, string.format("%s.%s 자리 %.2f,%.2f,%.2f 크기 %.2f,%.2f,%.2f", M.Name, p.Name, p.Position.X, p.Position.Y, p.Position.Z, p.Size.X, p.Size.Y, p.Size.Z)) end
	end
end
local old = A:FindFirstChild("Kit15"); if old then old:Destroy() end
m:Destroy(); K.Parent = A
return #K:GetChildren() .. " 모듈, 메시 " .. n .. "\n" .. table.concat(out, "\n")
