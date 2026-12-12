-- Kit12(떨어진 벽돌·벽 조각) 을 ServerStorage.Assets.Kit12 로 준비 (한 번만). 색은 SurfaceAppearance 만 바꿔 Red/White/Plas 세 벌.
-- INFO = Blender 에서 잰 조각 가운데 위치·크기 (원점 = 벽 면·바닥, 지역 +Z = 벽 쪽).
local INFO = [[{"WR_Heap_L":{"off":[-0.2139,1.7165,-2.7371],"size":[10.4239,3.633,5.4741],"tris":2130},"WR_Heap_L_Dust":{"off":[-0.0,0.012,-3.21],"size":[10.0,0.0,6.38],"tris":1},"WR_Heap_M":{"off":[-0.4575,0.908,-2.2385],"size":[9.3563,2.016,4.477],"tris":1534},"WR_Heap_M_Dust":{"off":[-0.0,0.012,-2.506],"size":[7.8,0.0,4.972],"tris":1},"WR_Heap_S":{"off":[0.2512,0.3926,-2.0434],"size":[6.4914,0.9851,4.0868],"tris":684},"WR_Heap_S_Dust":{"off":[-0.0,0.012,-1.77],"size":[5.5,0.0,3.5],"tris":1},"WR_Slab":{"off":[0.003,0.9337,-2.1453],"size":[7.0501,2.0674,4.2906],"tris":1414},"WR_Slab_Dust":{"off":[-0.0,0.012,-2.122],"size":[6.6,0.0,4.204],"tris":1},"WR_Scat_A":{"off":[-0.259,0.5048,-2.3206],"size":[8.1914,1.0017,4.6326],"tris":680},"WR_Scat_A_Dust":{"off":[-0.0,0.012,-2.57],"size":[8.0,0.0,5.1],"tris":1},"WR_Scat_B":{"off":[0.4494,0.3335,-2.0802],"size":[5.9159,0.6591,4.1525],"tris":414},"WR_Scat_B_Dust":{"off":[-0.0,0.012,-1.866],"size":[5.8,0.0,3.692],"tris":1},"WR_Plas_L":{"off":[-0.0328,0.9882,-2.5586],"size":[8.8112,2.1764,5.1172],"tris":2460},"WR_Plas_L_Dust":{"off":[-0.0,0.012,-2.826],"size":[8.8,0.0,5.612],"tris":1},"WR_Plas_M":{"off":[0.1176,0.6726,-2.0877],"size":[7.7498,1.5453,4.1754],"tris":1598},"WR_Plas_M_Dust":{"off":[-0.0,0.012,-2.186],"size":[6.8,0.0,4.332],"tris":1},"WR_Plas_S":{"off":[-0.1153,0.4488,-2.2298],"size":[6.9601,0.8897,4.4517],"tris":938},"WR_Plas_S_Dust":{"off":[-0.0,0.012,-1.994],"size":[6.2,0.0,3.948],"tris":1}}]]
local A = game:GetService("ServerStorage").Assets
local old = A:FindFirstChild("Kit12"); if old then old:Destroy() end
local K = Instance.new("Folder"); K.Name = "Kit12"; K:SetAttribute("Info", INFO)
local T = "rbxassetid://"
local info = game:GetService("HttpService"):JSONDecode(INFO)
local m = game:GetService("InsertService"):LoadAsset(85979824630420)
local out = {}
local function sa(p, c, n, r, a)
	local s = Instance.new("SurfaceAppearance"); s.ColorMap = T .. c; s.NormalMap = T .. n; if r then s.RoughnessMap = T .. r end
	if a then s.AlphaMode = Enum.AlphaMode.Transparency end
	if a then s.Color = Color3.fromRGB(218, 198, 182) elseif p.Name:find("_White") then s.Color = Color3.fromRGB(225, 222, 220) end -- 바닥·벽 색에 맞춤
	s.Parent = p
end
for _, p in ipairs(m:GetDescendants()) do
	if p:IsA("MeshPart") then
		for _, c in ipairs(p:GetChildren()) do c:Destroy() end
		local i = info[p.Name]
		local e = i and math.max(math.abs(p.Size.X - i.size[1]), math.abs(p.Size.Z - i.size[3])) or 99
		if e > .02 then table.insert(out, "크기 다름 " .. p.Name .. " " .. tostring(p.Size)) end
		p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.Material = Enum.Material.Concrete; p.Color = Color3.new(1, 1, 1)
		if p.Name:find("_Dust") then
			p.CastShadow = false; sa(p, 139557887497981, 132382679289017, nil, true); p.Parent = K
		else
			for v, c in pairs(p.Name:find("Plas") and { Plas = 96849823365336 } or { Red = 96849823365336, White = 92728494487543 }) do
				local q = p:Clone(); q.Name = p.Name .. "_" .. v; sa(q, c, 79763964620171, 99682026274786); q.Parent = K
			end
		end
	end
end
m:Destroy(); K.Parent = A
return #K:GetChildren() .. " 개 " .. table.concat(out, "; ")
