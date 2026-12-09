-- 0-18 버스 차고지 텍스처 붙이기 (마을 place, execute_luau 로 그대로 실행, 다시 실행 가능)
-- 새 PBR 없음 — 전부 맵 것 Clone (원본 파트의 Material·Color 도 같이 복사):
--   금속(steel·roof·metal·drum·버스) = 가로등 StreetLamp_metal SA (80247272746742, UV 7) + SA.Color 로 색만
--   conc·cap = 백화점 계단 DS_stairs SA (125301297105006, UV 9)
--   block(허리벽) = 백화점 아랫벽 DS_gwall SA (115364150156490) — 사용자 선택
--   owall(사무동 벽) = 사무실 빌딩 바깥벽 Office_F1_ext SA (98214285071476) — 사용자 선택
--   oroof = 약국·상가·병원 지붕 SA (97917848968463), ofloor = 백화점·시청·소방서 바닥 SA (110934929333158)
--   wood = 벤치 Bench_wood SA (74531779407728, UV 4)
--   glass·dark·char·seat·rubber·lamp·paint·box 는 배치 색 그대로
local M = workspace.BusDepot
local function src(name, root)
	local p = (root or workspace):FindFirstChild(name, true)
	assert(p, "원본 없음: " .. name)
	return p
end
local SRC = {
	metal = src("StreetLamp_metal"),
	conc = workspace.DeptStore.DS_stairs,
	block = src("DS_gwall", workspace.DeptStore),
	owall = src("Office_F1_ext"),
	oroof = src("Pharmacy_roof"),
	ofloor = src("DS_floor", workspace.DeptStore),
	wood = src("Bench_wood"),
}
-- SA.Color 곱 (nil = 원본 SA 색 그대로)
local TINT = {
	steel = {0.86, 0.72, 0.58},    -- 녹 슨 철골 (철골 건물과 같음)
	roof = {0.78, 0.78, 0.80},     -- 회색 골판
	roof2 = {0.70, 0.68, 0.66},    -- 조금 더 바랜 골판
	metal = {0.82, 0.82, 0.84},
	drum = {0.72, 0.52, 0.42},
	busburnt = {0.55, 0.50, 0.46}, -- 불탄 버스, 어둡게
	busrust = {0.86, 0.66, 0.52},  -- 녹 버스
	busrust2 = {0.72, 0.80, 0.66}, -- 녹 버스 2 (초록 끼)
}
local KIND = {steel = "metal", roof = "metal", roof2 = "metal", metal = "metal", drum = "metal",
	busburnt = "metal", busrust = "metal", busrust2 = "metal",
	conc = "conc", cap = "conc", block = "block", owall = "owall", oroof = "oroof", ofloor = "ofloor", wood = "wood"}

local n, skipped = 0, {}
for _, m in M:GetChildren() do
	if m:IsA("MeshPart") then
		local key = m.Name:sub(4) -- "BD_" 떼기
		local kind = KIND[key]
		if kind then
			for _, s in m:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
			local from = SRC[kind]
			local sa = from:FindFirstChildOfClass("SurfaceAppearance"):Clone()
			local t = TINT[key]
			if t then sa.Color = Color3.new(t[1], t[2], t[3]) end
			sa.Parent = m
			if kind == "metal" then
				m.Material = Enum.Material.Plastic; m.MaterialVariant = ""; m.Color = Color3.new(1, 1, 1)
			else
				m.Material = from.Material; m.MaterialVariant = from.MaterialVariant; m.Color = from.Color
			end
			n += 1
		else
			table.insert(skipped, m.Name)
		end
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("BusDepot textures")
return string.format("textured %d, as-is: %s", n, table.concat(skipped, ", "))
