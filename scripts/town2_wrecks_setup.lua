-- Town2 폐차 키트 Studio 후처리 (2026-12-10). execute_luau 에 그대로.
-- ServerStorage.Assets.Wrecks 의 Wreck_<종>_<상태> (FBX 모델, MeshPart 이름 = Blender 오브젝트 이름 끝 = 부품 키)를
--   재질·색·충돌 설정 + Body 에 SurfaceAppearance → 페인트 색 변형 복제 (Rust/Crash × 색, Burnt 1).
-- 결과 모델: Wreck_<종>_<상태>_<색> (Burnt 는 Wreck_<종>_Burnt_V). 속성 WreckType/WreckState/WreckPaint. 피벗 = 바닥 가운데.
--   앞(전조등) 방향은 마지막 줄 출력 FrontX 로 확인 (blender-to-roblox 보정: Blender +X → Roblox -X).
local TEX = {   -- exports/texture_ids.json "WreckSedan"
	Sedan = {
		Rust = {N = 128085727078348, R = 76387474236362, M = 92454453511756,
			Color = {White = 132375608344996, Red = 133004877736990, Blue = 104485970524562}},
		Burnt = {N = 111110036986067, R = 107409740231838, M = 84882375756791, C = 120504974446988},
	},
	Hatch = {   -- "WreckHatch"
		Rust = {N = 124279492116959, R = 126119302274406, M = 82428752278648,
			Color = {Green = 125213999898895, Yellow = 123332454243265, White = 106631608204471}},
		Burnt = {N = 126535644813006, R = 76916152685413, M = 116595468633044, C = 128186809225925},
	},
	Pickup = {   -- "WreckPickup"
		Rust = {N = 78915591719626, R = 125138193955742, M = 135663289668928,
			Color = {Blue = 112640843786325, Gray = 98687479856112, Red = 72808626580476}},
		Burnt = {N = 81507204366942, R = 127736090750911, M = 120651348638146, C = 116525564771420},
	},
}
local PART = {  -- 키 = {재질, 색, 투명도}  (불탄 차는 _B 가 있으면 그것)
	Glass = {Enum.Material.Glass, Color3.fromRGB(60, 70, 76), 0.35},
	GlassCrack = {Enum.Material.Glass, Color3.fromRGB(165, 170, 165), 0.25},
	Interior = {Enum.Material.Fabric, Color3.fromRGB(42, 39, 35), 0},
	Interior_B = {Enum.Material.CorrodedMetal, Color3.fromRGB(26, 24, 22), 0},
	Trim = {Enum.Material.Plastic, Color3.fromRGB(36, 36, 37), 0},
	Trim_B = {Enum.Material.CorrodedMetal, Color3.fromRGB(30, 28, 26), 0},
	Light = {Enum.Material.Glass, Color3.fromRGB(205, 200, 180), 0.2},
	TailLight = {Enum.Material.Glass, Color3.fromRGB(130, 32, 26), 0.15},
	Tire = {Enum.Material.Rubber, Color3.fromRGB(34, 33, 32), 0},
	Hub = {Enum.Material.CorrodedMetal, Color3.fromRGB(96, 74, 54), 0},
	Hub_B = {Enum.Material.CorrodedMetal, Color3.fromRGB(80, 50, 32), 0},
	Metal = {Enum.Material.CorrodedMetal, Color3.fromRGB(76, 58, 45), 0},
}
local MV = game:GetService("MaterialService"):FindFirstChild("Car_TireOld", true)

local W = game:GetService("ServerStorage").Assets.Wrecks
local made, fails = {}, {}

local function setup(src, typ, state, paint, name)
	local m = src:Clone()
	m.Name = name
	m:SetAttribute("WreckType", typ); m:SetAttribute("WreckState", state); m:SetAttribute("WreckPaint", paint or "")
	for _, c in ipairs(m:GetChildren()) do
		if c:IsA("BasePart") and c.Name:sub(-9) == "_Collider" then c:Destroy() end
	end
	local body
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("MeshPart") then
			local key = p.Name:match("_([%a]+)$")
			p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false
			for _, sa in ipairs(p:GetChildren()) do if sa:IsA("SurfaceAppearance") then sa:Destroy() end end
			if key == "Body" then
				body = p
				p.Material = Enum.Material.Plastic; p.Color = Color3.new(1, 1, 1); p.TextureID = ""
				local t = TEX[typ][state == "Burnt" and "Burnt" or "Rust"]
				local sa = Instance.new("SurfaceAppearance")
				sa.ColorMap = "rbxassetid://" .. (state == "Burnt" and t.C or t.Color[paint])
				sa.NormalMap = "rbxassetid://" .. t.N; sa.RoughnessMap = "rbxassetid://" .. t.R; sa.MetalnessMap = "rbxassetid://" .. t.M
				sa.Parent = p
			else
				local d = (state == "Burnt" and PART[key .. "_B"]) or PART[key]
				if d then
					p.Material = d[1]; p.Color = d[2]; p.Transparency = d[3]
					if key == "Tire" and MV then p.MaterialVariant = MV.Name end
					p.CastShadow = d[3] == 0
				else
					table.insert(fails, m.Name .. ":" .. p.Name)
				end
			end
		end
	end
	-- 충돌: 아래 몸통 상자 + 객실 상자 (Body 경계 기준)
	local cf, sz = body.CFrame, body.Size
	local bot = cf.Position.Y - sz.Y / 2
	local lowH = sz.Y * 0.5
	local c1 = Instance.new("Part")
	c1.Name = m.Name .. "_Collider"; c1.Anchored = true; c1.Transparency = 1; c1.CanCollide = true; c1.CanTouch = false; c1.CanQuery = true
	c1.Size = Vector3.new(sz.X, lowH, sz.Z - 0.4)
	c1.CFrame = CFrame.new(cf.Position.X, bot + lowH / 2, cf.Position.Z); c1.Parent = m
	local c2 = c1:Clone(); c2.Name = m.Name .. "_Collider2"
	c2.Size = Vector3.new(sz.X * 0.42, sz.Y - lowH, sz.Z - 2.0)
	c2.CFrame = CFrame.new(cf.Position.X,bot + lowH + (sz.Y - lowH) / 2, cf.Position.Z); c2.Parent = m
	local bcf, bsz = m:GetBoundingBox()
	m.WorldPivot = CFrame.new(bcf.Position.X, bcf.Position.Y - bsz.Y / 2, bcf.Position.Z)
	m.Parent = W
	table.insert(made, m.Name)
end

for typ, t in pairs(TEX) do
	for _, state in ipairs({"Rust", "Crash", "Burnt"}) do
		local src = W:FindFirstChild("Wreck_" .. typ .. "_" .. state)
		if not src then
			table.insert(fails, "없음 Wreck_" .. typ .. "_" .. state)
		elseif state == "Burnt" then
			local old = W:FindFirstChild(src.Name .. "_V"); if old then old:Destroy() end
			setup(src, typ, state, nil, src.Name .. "_V")
		else
			for paint in pairs(t.Rust.Color) do
				local old = W:FindFirstChild(src.Name .. "_" .. paint); if old then old:Destroy() end
				setup(src, typ, state, paint, src.Name .. "_" .. paint)
			end
		end
	end
end
local r = W:FindFirstChild("Wreck_Sedan_Rust")
local fx = r and (r:FindFirstChild("Wreck_Sedan_Rust_Light", true).Position.X - r:FindFirstChild("Wreck_Sedan_Rust_TailLight", true).Position.X) or 0
return "FrontX 부호 " .. (fx > 0 and "+X" or "-X") .. " / " .. #made .. " 만듦: " .. table.concat(made, ", ") .. (#fails > 0 and ("\n실패: " .. table.concat(fails, ", ")) or "")
