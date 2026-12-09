-- 공사 중 철골 건물 블록아웃 (2026-12-09). Studio execute_luau 로 그대로 실행 → 지우고 다시 만듦.
-- 자리: PG 건물 서쪽 북쪽 비탈 (보조 자리 [공사 중 철골 건물]). 좌표 전부 월드.
-- 땅: 보도 윗면 0.5 (z −95..−190), 그 북쪽은 비탈 (z −260 에서 약 18~20, x 동쪽으로 갈수록 조금 높음).
-- 결정(사용자): 한 모서리(남동) 위층 무너짐 · 타워 크레인 (팔은 서쪽, 보스 옥상 x 118~ 피함) · 2층까지만 올라감.
-- 기둥 격자 x 54/64/74/84/94, z −166/−182.5/−199/−215.5/−232/−248.5. 층 윗면 0.7(1층)·12.7·24.7·36.7·48.7·지붕 보 60.7.
local old = workspace:FindFirstChild("SteelFrame_Blockout")
if old then old:Destroy() end
local root = Instance.new("Model")
root.Name = "SteelFrame_Blockout"

local folders = {}
local function F(name)
	if not folders[name] then
		local f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		folders[name] = f
	end
	return folders[name]
end

local count = 0
local function setup(p, folder, name, color)
	p.Name = name
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Color = color or Color3.fromRGB(163, 162, 165)
	p.Parent = F(folder)
	count += 1
	return p
end
local function P(folder, name, x0, x1, y0, y1, z0, z1, color)
	local p = Instance.new("Part")
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	return setup(p, folder, name, color)
end
-- 회전된 상자 / 쐐기
local function R(folder, name, cf, size, color, wedge)
	local p = Instance.new(wedge and "WedgePart" or "Part")
	p.Size = size
	p.CFrame = cf
	return setup(p, folder, name, color)
end
-- 두 점 사이 막대 (보·파이프)
local function Bar(folder, name, a, b, w, h, color)
	local d = (b - a).Magnitude
	return R(folder, name, CFrame.lookAt((a + b) / 2, b) , Vector3.new(w, h or w, d), color)
end

-- 땅 높이 (블록아웃·자리 표시 빼고 맨 위 면)
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
local function grade(x, z)
	local ex = {root}
	local mk = workspace:FindFirstChild("BuildingPlanMarkers")
	if mk then table.insert(ex, mk) end
	rp.FilterDescendantsInstances = ex
	local r = workspace:Raycast(Vector3.new(x, 200, z), Vector3.new(0, -300, 0), rp)
	return r and r.Position.Y or 0.5
end

local STEEL = Color3.fromRGB(96, 88, 82)
local CONC = Color3.fromRGB(150, 146, 138)
local FENCE = Color3.fromRGB(120, 125, 118)
local NET = Color3.fromRGB(70, 110, 72)
local PLANK = Color3.fromRGB(120, 95, 65)
local CRANE = Color3.fromRGB(175, 150, 70)
local MISC = Color3.fromRGB(110, 110, 112)

local XS = {54, 64, 74, 84, 94}
local ZS = {-166, -182.5, -199, -215.5, -232, -248.5}
local LV = {0.7, 12.7, 24.7, 36.7, 48.7, 60.7} -- 1층 바닥, 2~5층 바닥, 지붕 보 윗면
local X0, X1, Z0, Z1 = XS[1], XS[#XS], ZS[#ZS], ZS[1] -- x 54..94, z −248.5..−166

-- 무너진 남동 칸: x 84..94, z −182.5..−166. 기둥 (94, −166) 은 3층 바닥(24.7) 위에서 끊김.
local function inCollapse(x, z) return x >= 84 and z >= -182.5 end

------------------------------------------------------------ 기둥 (기초 받침 + H 기둥)
for _, x in ipairs(XS) do
	for _, z in ipairs(ZS) do
		local g = grade(x, z)
		if z > -190 then
			g = 0.1 -- 1층 바닥판 위: 받침 없이 바닥(0.7)에서 시작
		else
			P("Columns", ("Footing_%d_%d"):format(x, -z), x - 1.5, x + 1.5, g - 0.5, g + 0.6, z - 1.5, z + 1.5, CONC)
		end
		local top = LV[6]
		if x == 94 and z == -166 then top = 27.5 end -- 끊긴 기둥
		if x == 84 and z == -166 then top = 52 end -- 휜 쪽, 끝이 들쭉날쭉
		P("Columns", ("Col_%d_%d"):format(x, -z), x - 0.6, x + 0.6, g + 0.6, top, z - 0.6, z + 0.6, STEEL)
	end
end

------------------------------------------------------------ 보 (2층~지붕, 격자선 따라). 보 높이 1.2, 바닥판 밑에 붙음
for li = 2, 6 do
	local y1 = (li == 6) and LV[6] or (LV[li] - 0.5)
	local y0 = y1 - 1.2
	-- x 방향 보 (z 줄마다)
	for _, z in ipairs(ZS) do
		for i = 1, #XS - 1 do
			local xa, xb = XS[i], XS[i + 1]
			local skip = (li >= 4 and xa == 84 and z >= -182.5) or (li == 6 and xa == 74 and z == -166)
			if li == 6 and ((i + #ZS) % 3 == 0) and z < -200 then skip = true end -- 지붕 보 군데군데 빠짐
			if not skip then
				P("Beams", ("BX_L%d_%d_%d"):format(li, xa, -z), xa + 0.6, xb - 0.6, y0, y1, z - 0.4, z + 0.4, STEEL)
			end
		end
	end
	-- z 방향 보 (x 줄마다)
	for _, x in ipairs(XS) do
		for j = 1, #ZS - 1 do
			local za, zb = ZS[j], ZS[j + 1] -- za > zb
			local skip = (li >= 4 and x == 94 and za == -166)
			if li == 6 and x == 84 and za == -166 then skip = true end
			if not skip then
				P("Beams", ("BZ_L%d_%d_%d"):format(li, x, -za), x - 0.4, x + 0.4, y0, y1, zb + 0.6, za - 0.6, STEEL)
			end
		end
	end
end

------------------------------------------------------------ 바닥판
-- 1층: 보도 높이 부분만 (z −190 까지). 그 북쪽은 비탈이 그대로 드러남.
P("Slabs", "F1", X0 - 0.6, X1 + 0.6, 0.45, 0.7, -190, Z1 + 0.6, CONC)
-- 2층: 전부 (z −232 까지 → 북쪽 끝에서 언덕과 만남). 가설 계단 구멍 x 56..61, z −188..−168.
local F2y0, F2y1 = LV[2] - 0.5, LV[2]
P("Slabs", "F2_W", X0 - 0.6, 56, F2y0, F2y1, -232, Z1 + 0.6, CONC)
P("Slabs", "F2_E", 61, X1 + 0.6, F2y0, F2y1, -232, Z1 + 0.6, CONC)
P("Slabs", "F2_StairN", 56, 61, F2y0, F2y1, -232, -188, CONC)
P("Slabs", "F2_StairS", 56, 61, F2y0, F2y1, -168, Z1 + 0.6, CONC)
-- 3층: 칸마다 일부만 부음 (x 칸 i, z 칸 j)
local F3 = { -- {i, j} 부은 칸
	{1, 1}, {2, 1}, {3, 1}, {1, 2}, {2, 2}, {3, 2}, {4, 2}, {1, 3}, {2, 3}, {4, 3}, {1, 4}, {3, 4}, {2, 5},
}
for _, c in ipairs(F3) do
	local i, j = c[1], c[2]
	P("Slabs", ("F3_%d_%d"):format(i, j), XS[i], XS[i + 1], LV[3] - 0.5, LV[3], ZS[j + 1], ZS[j], CONC)
end
-- 4층: 철판(데크)만 몇 칸
for _, c in ipairs({{1, 1}, {2, 2}, {1, 3}, {3, 3}, {2, 4}}) do
	local i, j = c[1], c[2]
	P("Slabs", ("F4_Deck_%d_%d"):format(i, j), XS[i], XS[i + 1], LV[4] - 0.7, LV[4] - 0.5, ZS[j + 1], ZS[j], STEEL)
end
-- 2층 난간 (계단 구멍 둘레, 가장자리 줄)
P("Rails", "StairHole_E", 61, 61.3, LV[2], LV[2] + 3.5, -188, -168, MISC)
P("Rails", "StairHole_S", 56, 61, LV[2], LV[2] + 3.5, -168, -167.7, MISC)

------------------------------------------------------------ 가설 계단 1층 → 2층 (x 56..61, 아래 z −168 → 위 z −188)
-- 쐐기: 높은 쪽이 북쪽(−z). 기본 WedgePart 는 −Z 쪽이 낮아서 Y 180° 돌림 (Studio 에서 확인).
R("Stair", "Stair1", CFrame.new(58.65, (0.7 + 12.7) / 2, -178) * CFrame.Angles(0, math.pi, 0), Vector3.new(4.7, 12, 20), PLANK, true)
P("Stair", "StairRail_W", 56, 56.3, 0.7, 16, -188, -168, MISC)

------------------------------------------------------------ 무너진 남동 모서리 (x 84..94, z −182.5..−166)
local COL = F("Collapse")
-- 4층·5층 바닥 보가 휘어 3층 쪽으로 처짐 (서쪽 끝은 기둥 84 에 걸리고 동쪽 끝은 아래로)
Bar("Collapse", "SagBeam_L4_S", Vector3.new(84.5, 35.5, -166.4), Vector3.new(93.5, 26, -167.5), 0.8, 1.2, STEEL)
Bar("Collapse", "SagBeam_L4_N", Vector3.new(84.5, 35.5, -182), Vector3.new(93.5, 25.5, -180), 0.8, 1.2, STEEL)
Bar("Collapse", "SagBeam_L5_S", Vector3.new(84.5, 47.5, -166.4), Vector3.new(92, 33, -170), 0.8, 1.2, STEEL)
R("Collapse", "SagDeck_L4", CFrame.new(89, 30.8, -174) * CFrame.Angles(0, 0, math.rad(-46)), Vector3.new(13.5, 0.3, 14), STEEL)
-- 3층 바닥판 남동 칸은 금 가서 기욺
R("Collapse", "CrackedSlab_L3", CFrame.new(89, 23.6, -174.3) * CFrame.Angles(math.rad(4), 0, math.rad(-8)), Vector3.new(9.6, 0.5, 15.6), CONC)
-- 떨어진 보 2개 (마당·동쪽 통로)
Bar("Collapse", "FallenBeam1", Vector3.new(89, 2.2, -163.8), Vector3.new(92.8, 16, -167.2), 0.8, 1.2, STEEL)
Bar("Collapse", "FallenBeam2", Vector3.new(87.5, 0.9, -163), Vector3.new(80, 0.9, -164.5), 0.8, 1.2, STEEL)
P("Collapse", "RubblePile", 88, 96, 0.5, 2.2, -165, -162.5, CONC)
-- 끊긴 기둥 끝에 매달린 쇠줄 자리
P("Collapse", "DanglingCable", 93.8, 94.2, 14, 27.5, -166.2, -165.8, MISC)

------------------------------------------------------------ 비계 (서쪽 면, x 48.5..51.5) + 초록 그물
for _, z in ipairs({-166, -174.25, -182.5, -190.75, -199, -207.25, -215.5, -223.75, -232}) do
	for _, x in ipairs({48.5, 51.5}) do
		local g = grade(x, z)
		P("Scaffold", ("Pole_%s_%d"):format(x, -z), x - 0.2, x + 0.2, g, 50, z - 0.2, z + 0.2, MISC)
	end
end
for _, y in ipairs({LV[2], LV[3], LV[4]}) do
	-- 비계 발판은 땅 위에 있는 칸만
	P("Scaffold", "Plank_" .. y, 48.3, 51.7, y - 0.3, y, -232, -166, PLANK)
end
-- 그물: 위쪽 (y 26..50) 대부분, 남쪽 끝은 찢어져 늘어짐
P("Scaffold", "Net_Upper", 47.95, 48.15, 26, 50, -232, -176, NET).Transparency = 0.35
R("Scaffold", "Net_Torn", CFrame.new(48.05, 33, -170.5) * CFrame.Angles(math.rad(12), 0, 0), Vector3.new(0.2, 18, 9), NET).Transparency = 0.35

------------------------------------------------------------ 가설 울타리 (높이 8, 비탈은 계단식 판)
local function fenceRun(name, xa, za, xb, zb, gaps)
	local len = math.max(math.abs(xb - xa), math.abs(zb - za))
	local n = math.ceil(len / 8)
	for k = 0, n - 1 do
		local t0, t1 = k / n, (k + 1) / n
		local x0, z0 = xa + (xb - xa) * t0, za + (zb - za) * t0
		local x1, z1 = xa + (xb - xa) * t1, za + (zb - za) * t1
		local mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
		local skip = false
		for _, gp in ipairs(gaps or {}) do
			if mx >= gp[1] and mx <= gp[2] and mz >= gp[3] and mz <= gp[4] then skip = true end
		end
		if not skip then
			local g = math.min(grade(x0, z0), grade(x1, z1), grade(mx, mz))
			local h = 8 + (math.max(grade(x0, z0), grade(x1, z1)) - g)
			if xa == xb then
				P("Fence", ("%s_%d"):format(name, k), xa - 0.2, xa + 0.2, g - 0.3, g + h, math.min(z0, z1), math.max(z0, z1), FENCE)
			else
				P("Fence", ("%s_%d"):format(name, k), math.min(x0, x1), math.max(x0, x1), g - 0.3, g + h, za - 0.2, za + 0.2, FENCE)
			end
		end
	end
end
-- 남쪽 z −152: 트럭 문 x 66..82 열림 (한 짝은 넘어짐)
fenceRun("South", 47.7, -152, 97.5, -152, {{66, 82, -200, 0}})
fenceRun("West", 47.7, -152, 47.7, -268, {{47, 48.5, -268, -259}}) -- z −260..−268 칸은 쓰러진 크레인에 깔림 (아래 Crane)
fenceRun("East", 97.5, -152, 97.5, -268)
-- 북쪽 z −268 (언덕 위): 들어오는 틈 x 78..90
fenceRun("North", 47.7, -268, 97.5, -268, {{78, 90, -300, 0}})
R("Fence", "GateLeaf_Fallen", CFrame.new(70, 0.75, -147.5) * CFrame.Angles(0, math.rad(8), 0), Vector3.new(8, 0.4, 7.5), FENCE)
P("Fence", "GateLeaf_Open", 82, 82.3, 0.5, 8.5, -152, -144, FENCE)

------------------------------------------------------------ 마당 (보도 z −152..−165) 소품
P("Yard", "SiteOffice", 83, 96, 0.5, 8.5, -161.5, -153.5, MISC) -- 현장 사무실 (조립식 함, 문은 서쪽)
P("Yard", "SiteOffice_Steps", 82, 83, 0.5, 1.5, -159, -156, CONC)
P("Yard", "Toilet1", 49, 52, 0.5, 7.5, -158, -155, Color3.fromRGB(70, 90, 110))
P("Yard", "Toilet2", 52.5, 55.5, 0.5, 7.5, -158, -155, Color3.fromRGB(70, 90, 110))
P("Yard", "BeamStack", 57, 72, 0.5, 2.6, -164.5, -160.5, STEEL) -- H 빔 더미 (보도 위)
P("Yard", "RebarBundle", 58, 70, 0.5, 1.4, -159.5, -157.5, Color3.fromRGB(110, 70, 50))
P("Yard", "Pallets_Cement", 50, 54, 0.5, 3.2, -164, -161, Color3.fromRGB(170, 165, 150))
-- 1층 안: 거푸집 판 더미, 드럼통, 콘크리트 통
P("Ground", "FormworkStack", 66, 72, 0.7, 2.2, -186, -180, PLANK)
P("Ground", "Drums", 86, 89, 0.7, 4, -188, -185, Color3.fromRGB(90, 70, 55))
P("Ground", "MixerBin", 74, 78, 0.7, 3.5, -176, -172, MISC)
-- 2층: 버려진 작업대·자재 (언덕에서 들어오는 쪽)
P("Floor2", "Workbench", 68, 74, LV[2], LV[2] + 3, -214, -211, PLANK)
P("Floor2", "BlockStack", 80, 86, LV[2], LV[2] + 3, -224, -219, CONC)
P("Floor2", "Wheelbarrow", 63, 65.5, LV[2], LV[2] + 2.2, -205, -201, MISC)
-- 언덕 → 2층 이음 발판 (서쪽 절반은 땅이 2층보다 낮아서 판 하나 걸침)
P("Floor2", "HillPlank", 64, 68, LV[2] - 0.3, LV[2], -239.5, -232, PLANK) -- 2층 북쪽 끝 ↔ 언덕 사이 도랑 위 판

------------------------------------------------------------ 타워 크레인 — 부러져 도로 쪽(서쪽)으로 쓰러짐 (2026-12-09 사용자 결정)
-- 마스트 (66, −262) 가 y 50 에서 꺾임 → 위 토막이 서쪽으로 기울어 머리(회전부·운전실)가 도로 동쪽 끝(x ≈ 34)에 처박힘 — 연석 옆 쓰러진 가로등 `StreetLampFallen` (x 40..42.5, z −270..−250) 위를 넘어감,
-- 팔은 오르막 도로 위에 세 토막으로 누움 (끝 x ≈ −20 → 도로 서쪽 x −39..−22 은 지나갈 수 있음). 뒤팔·균형추는 동쪽 비탈로 떨어짐.
local cx, cz = 66, -262
local cg = grade(cx, cz)
local YB = 50 -- 꺾인 높이
local function gp(x, z, off) return Vector3.new(x, grade(x, z) + off, z) end
P("Crane", "Base", cx - 4, cx + 4, cg - 0.5, cg + 1.5, cz - 4, cz + 4, CONC)
P("Crane", "Mast", cx - 2, cx + 2, cg + 1.5, YB, cz - 2, cz + 2, CRANE).Transparency = 0.3
R("Crane", "MastKink", CFrame.new(cx - 1, YB + 1, cz) * CFrame.Angles(0, 0, math.rad(30)), Vector3.new(4, 2.5, 4), CRANE)
-- 위 토막 (길이 43): 꺾인 곳 → 머리
local A = Vector3.new(cx - 2.5, YB + 1.5, cz)
local L = 43 -- 원래 마스트 50→92 와 같은 길이
local hx = cx - 3
local H
for i = 0, 400 do
	hx = cx - 3 - i * 0.1
	H = gp(hx, cz, 3.2)
	if (H - A).Magnitude >= L then break end
end
Bar("Crane", "MastUpper", A, H, 4, 4, CRANE).Transparency = 0.3
-- 머리 더미: 회전부·운전실(옆으로 누움)·꼭대기(부러져 누움)
R("Crane", "Slewing", CFrame.new(gp(hx, cz, 2.2)) * CFrame.Angles(0, 0, math.rad(-40)), Vector3.new(5, 2, 5), CRANE)
R("Crane", "Cab", CFrame.new(gp(hx + 1.5, cz + 4.8, 1.9)) * CFrame.Angles(math.rad(80), math.rad(15), 0), Vector3.new(3.5, 5, 3.6), Color3.fromRGB(190, 175, 120))
Bar("Crane", "Apex", gp(hx - 2, cz - 4, 1.1), gp(hx - 11, cz - 8, 1.1), 2, 2, CRANE)
-- 깔린 울타리 칸: 서쪽으로 넘어가 쓰러진 가로등 위에 걸침 (밑동 x 47.7 → 위 끝 x 42.6, y 22.6)
do
	local a, b = gp(47.7, -264.1, 0.2), Vector3.new(42.6, 22.8, -264.1)
	local ang = math.atan2(b.Y - a.Y, a.X - b.X)
	R("Fence", "West_Crushed", CFrame.new((a + b) / 2) * CFrame.Angles(0, 0, -ang), Vector3.new((b - a).Magnitude, 0.4, 7.6), FENCE)
end
-- 팔 (도로 위 세 토막, 꺾이며 남쪽으로 조금 휨)
Bar("Crane", "Jib1", gp(hx - 2.5, cz, 1.6), gp(hx - 22, cz + 1.5, 1.6), 3, 3, CRANE).Transparency = 0.3
Bar("Crane", "Jib2", gp(hx - 23, cz + 2, 1.6), gp(hx - 41, cz + 6, 1.6), 3, 3, CRANE).Transparency = 0.3
Bar("Crane", "Jib3", gp(hx - 43, cz + 5, 1.6), gp(hx - 54, cz + 1, 1.6), 3, 3, CRANE).Transparency = 0.3
-- 팔 위에 걸린 트롤리, 끊긴 당김 줄
R("Crane", "Trolley", CFrame.new(gp(hx - 12, cz + 0.8, 3.95)) * CFrame.Angles(math.rad(12), 0, 0), Vector3.new(3, 1.5, 2.6), MISC)
Bar("Crane", "TieFront", gp(hx + 1, cz - 2, 0.2), gp(hx - 32, cz - 2.5, 0.2), 0.3, 0.3, MISC)
Bar("Crane", "TieBack", Vector3.new(cx - 1, YB, cz + 2.2), gp(cx - 5, cz + 6, 0.2), 0.3, 0.3, MISC)
-- 매달렸던 H 빔 묶음: 도로 위로 흩어짐
Bar("Crane", "HookCable", gp(hx - 12, cz + 1.5, 3.2), gp(hx - 16, cz + 7, 0.2), 0.4, 0.4, MISC)
R("Crane", "Load1", CFrame.new(gp(hx - 18, cz + 9, 0.65)) * CFrame.Angles(0, math.rad(35), 0), Vector3.new(12, 1.2, 1.2), STEEL)
R("Crane", "Load2", CFrame.new(gp(hx - 15, cz + 13, 0.65)) * CFrame.Angles(0, math.rad(-20), 0), Vector3.new(12, 1.2, 1.2), STEEL)
R("Crane", "Load3", CFrame.new(gp(hx - 24, cz + 11, 0.65)) * CFrame.Angles(0, math.rad(75), 0), Vector3.new(12, 1.2, 1.2), STEEL)
-- 떨어진 곳 깨진 아스팔트 조각
R("Crane", "Chunk1", CFrame.new(gp(hx - 22, cz - 3, 0.35)) * CFrame.Angles(0, math.rad(20), math.rad(12)), Vector3.new(3, 0.6, 2.2), Color3.fromRGB(70, 70, 72))
R("Crane", "Chunk2", CFrame.new(gp(hx - 30, cz + 9.5, 0.35)) * CFrame.Angles(math.rad(10), math.rad(-30), 0), Vector3.new(2.4, 0.6, 2), Color3.fromRGB(70, 70, 72))
R("Crane", "Chunk3", CFrame.new(gp(hx - 44, cz - 1.5, 0.35)) * CFrame.Angles(0, math.rad(50), math.rad(-10)), Vector3.new(2.6, 0.6, 1.8), Color3.fromRGB(70, 70, 72))
-- 뒤팔·균형추: 뒤(동쪽) 비탈로 떨어짐
Bar("Crane", "CounterJib", gp(cx + 5, cz + 3, 1.1), gp(cx + 19, cz + 6, 1.1), 3, 2, CRANE)
R("Crane", "CounterWeight1", CFrame.new(gp(cx + 17, cz + 1, 1.3)) * CFrame.Angles(0, math.rad(25), math.rad(8)), Vector3.new(5, 2.5, 3), CONC)
R("Crane", "CounterWeight2", CFrame.new(gp(cx + 22, cz + 5, 1.3)) * CFrame.Angles(0, math.rad(-15), 0), Vector3.new(5, 2.5, 3), CONC)
R("Crane", "CounterWeight3", CFrame.new(gp(cx + 13, cz - 2.5, 1.3)) * CFrame.Angles(math.rad(70), math.rad(40), 0), Vector3.new(5, 2.5, 3), CONC)

root.Parent = workspace
-- 자리 표시 숨김
local mk = workspace:FindFirstChild("BuildingPlanMarkers")
local m = mk and mk:FindFirstChild("[보조] 공사 중 철골 건물")
if m then
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then d.Transparency = 1 end
		if d:IsA("BillboardGui") then d.Enabled = false end
	end
end
return "parts " .. count
