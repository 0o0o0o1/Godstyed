-- Kit13(바리케이드: 모래주머니 벽·드럼통·철조망) 을 ServerStorage.Assets.Kit13 로 준비 (한 번만).
-- 조각마다 Model: 메시 "Mesh" (+ 가루 판 "Dust") (+ 상자 충돌 "Col"). WorldPivot = 원점(바닥·벽 면), 지역 앞 = -Z.
-- 주의: FBX 를 LoadAsset 하면 메시 위치가 json off 의 (-x,-z) 이고 메시 앞(모래 더미)이 지역 +Z → json off 위치에 Y 180° 돌려 넣음.
local INFO = game:GetService("HttpService"):JSONDecode([[{"BW_Coil_L":{"off":[0.0682,1.3478,0.0187],"size":[9.1548,3.2956,2.8088]},"BW_Coil_S":{"off":[0.018,1.347,0.0271],"size":[5.7558,3.2939,2.8167]},"DR_Blue":{"off":[0,1.75,0],"size":[2.35,3.5,2.3371]},"DR_Burnt":{"off":[0,1.7615,-0.004],"size":[2.3655,3.5229,2.3559]},"DR_BurntFallen":{"off":[-0.007,1.1178,0.0093],"size":[3.6938,2.2356,2.5689]},"DR_Fallen":{"off":[0,1.175,-0.0027],"size":[3.603,2.35,2.4551]},"DR_OD":{"off":[0,1.75,0],"size":[2.35,3.5,2.3371]},"DR_Red":{"off":[0,1.75,0],"size":[2.35,3.5,2.3371]},"SB_Loose":{"off":[-0.923,0.6904,0.5688],"size":[7.7539,1.4808,5.6374]},"SB_Loose_Dust":{"off":[-3.4,0.012,2.3],"size":[3.6,0,3.6]},"SB_Wall_Burst":{"off":[0.0466,0.9699,-0.993],"size":[9.5275,2.0398,4.3797]},"SB_Wall_Burst_Dust":{"off":[2.6,0.012,-1.9],"size":[4.5,0,4.5]},"SB_Wall_L":{"off":[0.0126,1.3408,0.1698],"size":[12.9763,2.6737,2.1452]},"SB_Wall_S":{"off":[-0.0674,0.9714,0.1482],"size":[6.8648,1.9348,2.1184]}}]])
local T = "rbxassetid://"
local TEX = {
	Bag = { 80327346230532, 140081502855026, 119000028473467 },
	Drum = { 118881432303389, 80213656312421, 94778936986199, 87968837611654 },
	Dust = { 133031950002382, 99443472645308 },
}
-- 상자 충돌 (모델 좌표: 가운데, 크기). 없는 것(철조망·흩어진 주머니)은 충돌 없음.
local COL = {
	SB_Wall_L = { Vector3.new(0, 1.3, 0.17), Vector3.new(12.6, 2.6, 1.8) },
	SB_Wall_S = { Vector3.new(-0.07, 0.95, 0.15), Vector3.new(6.5, 1.9, 1.8) },
	SB_Wall_Burst = { Vector3.new(0.05, 0.9, 0.2), Vector3.new(9.1, 1.8, 1.8) },
	DR_Blue = { Vector3.new(0, 1.75, 0), Vector3.new(2.2, 3.5, 2.2) },
	DR_Red = { Vector3.new(0, 1.75, 0), Vector3.new(2.2, 3.5, 2.2) },
	DR_OD = { Vector3.new(0, 1.75, 0), Vector3.new(2.2, 3.5, 2.2) },
	DR_Burnt = { Vector3.new(0, 1.75, 0), Vector3.new(2.2, 3.5, 2.2) },
	DR_Fallen = { Vector3.new(0, 1.1, 0), Vector3.new(3.4, 2.2, 2.2) },
	DR_BurntFallen = { Vector3.new(0, 1.05, 0), Vector3.new(3.4, 2.1, 2.2) },
}
local A = game:GetService("ServerStorage").Assets
local old = A:FindFirstChild("Kit13"); if old then old:Destroy() end
local K = Instance.new("Folder"); K.Name = "Kit13"
local m = game:GetService("InsertService"):LoadAsset(117588336028802)
local parts, out = {}, {}
for _, p in ipairs(m:GetDescendants()) do if p:IsA("MeshPart") then parts[p.Name] = p end end
local function sa(p, key)
	local t = TEX[key]
	local s = Instance.new("SurfaceAppearance")
	s.ColorMap = T .. t[1]; s.NormalMap = T .. t[2]
	if t[3] then s.RoughnessMap = T .. t[3] end
	if t[4] then s.MetalnessMap = T .. t[4] end
	if key == "Dust" then s.AlphaMode = Enum.AlphaMode.Transparency end
	s.Parent = p
end
local function prep(p, name, off)
	for _, c in ipairs(p:GetChildren()) do c:Destroy() end
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false
	p.Color = Color3.new(1, 1, 1)
	p.CFrame = CFrame.new(off[1], off[2], off[3]) * CFrame.Angles(0, math.pi, 0)
end
for name, i in pairs(INFO) do
	if not name:find("_Dust") then
		local p = parts[name]
		if not p then table.insert(out, "없음 " .. name) continue end
		if math.abs(p.Size.X - i.size[1]) > .02 or math.abs(p.Size.Z - i.size[3]) > .02 then table.insert(out, "크기 다름 " .. name) end
		local M = Instance.new("Model"); M.Name = name
		prep(p, "Mesh", i.off); p.Parent = M
		if name:sub(1, 2) == "BW" then
			p.Material = Enum.Material.CorrodedMetal; p.Color = Color3.fromRGB(105, 60, 40)
		elseif name:sub(1, 2) == "DR" then
			p.Material = Enum.Material.Metal; sa(p, "Drum")
		else
			p.Material = Enum.Material.Fabric; sa(p, "Bag")
		end
		local d = INFO[name .. "_Dust"] and parts[name .. "_Dust"]
		if d then
			prep(d, "Dust", INFO[name .. "_Dust"].off); d.CastShadow = false; d.Material = Enum.Material.Sand; sa(d, "Dust"); d.Parent = M
		end
		local c = COL[name]
		if c then
			local b = Instance.new("Part"); b.Name = "Col"; b.Size = c[2]; b.CFrame = CFrame.new(c[1])
			b.Anchored = true; b.Transparency = 1; b.CanCollide = true; b.CanTouch = false; b.CanQuery = true; b.CastShadow = false
			b.Parent = M
		end
		M.WorldPivot = CFrame.new()
		M.Parent = K
	end
end
m:Destroy(); K.Parent = A
return #K:GetChildren() .. " 개 " .. table.concat(out, "; ")
