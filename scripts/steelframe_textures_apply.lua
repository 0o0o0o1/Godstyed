-- 0-17 공사 중 철골 건물 텍스처 붙이기 (마을 place, execute_luau 로 그대로 실행, 다시 실행 가능)
-- 새 PBR 없음 — 전부 맵 것 재사용:
--   금속 = 가로등 StreetLamp_metal SA (80247272746742, UV 7) Clone + SA.Color 로 색만
--   conc = 백화점 계단 DS_stairs SA (125301297105006, UV 9)
--   plank·wood = 벤치 Bench_wood SA (74531779407728, UV 4)
--   asphalt = 도로 RampRoad 결 (Asphalt + MV Road_AsphaltOld1, UV 16)
--   net = Fabric 어두운 초록 반투명, bag = Fabric 색, glass·dark·plastic 은 배치 때 색 그대로
local M = workspace.SteelFrame
local SRC = {
	metal = workspace:FindFirstChild("StreetLamp_metal", true):FindFirstChildOfClass("SurfaceAppearance"),
	conc = workspace.DeptStore.DS_stairs:FindFirstChildOfClass("SurfaceAppearance"),
	wood = workspace:FindFirstChild("Bench_wood", true):FindFirstChildOfClass("SurfaceAppearance"),
}
-- SA.Color 곱 (텍스처 색에 곱함)
local TINT = {
	steel = {0.86, 0.72, 0.58},  -- 녹 슨 철골
	deck = {0.82, 0.82, 0.84},   -- 골 데크 철판
	rebar = {0.78, 0.52, 0.40},  -- 철근
	pipe = {0.95, 0.95, 0.92},   -- 비계 관
	fence = {0.86, 0.92, 0.86},  -- 가설 울타리 판
	office = {0.95, 0.95, 0.90}, -- 현장 사무실
	drum = {0.72, 0.52, 0.42},   -- 드럼통
	crane = {1.00, 0.80, 0.36},  -- 바랜 노랑 크레인
	cab = {1.00, 0.92, 0.70},    -- 운전실
	conc = {1, 1, 1},
	plank = {1, 1, 1},
	wood = {0.80, 0.74, 0.66},
}
local KIND = {steel = "metal", deck = "metal", rebar = "metal", pipe = "metal", fence = "metal", office = "metal",
	drum = "metal", crane = "metal", cab = "metal", conc = "conc", plank = "wood", wood = "wood"}

local road = workspace.CityRoadNetwork.MainRoads.RampRoad
local n, skipped = 0, {}
for _, m in M:GetChildren() do
	if m:IsA("MeshPart") then
		local key = m.Name:sub(5)
		key = TINT[key] and key or (key:gsub("%d+$", ""))
		for _, s in m:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		local kind = KIND[key]
		if kind then
			local sa = SRC[kind]:Clone()
			local t = TINT[key]
			sa.Color = Color3.new(t[1], t[2], t[3])
			sa.Parent = m
			m.Material = Enum.Material.Plastic; m.MaterialVariant = ""; m.Color = Color3.new(1, 1, 1)
			n += 1
		elseif key == "asphalt" then
			m.Material = road.Material; m.MaterialVariant = road.MaterialVariant; m.Color = road.Color
			n += 1
		elseif key == "net" then
			m.Material = Enum.Material.Fabric; m.MaterialVariant = ""; m.Color = Color3.fromRGB(38, 60, 40); m.Transparency = 0.3; m.CastShadow = false -- 밝은 판처럼 보여 어둡게·반투명
			n += 1
		else
			table.insert(skipped, m.Name)
		end
	end
end
return string.format("textured %d, as-is: %s", n, table.concat(skipped, ", "))
