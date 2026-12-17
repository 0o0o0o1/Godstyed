-- 경찰서 앞 경찰차 2종 (2026-12-18). execute_luau 에 그대로 — 다시 돌리면 폴더를 지우고 새로 놓음. _G.PCAR_STAGE = 0 이면 치우기만.
-- 원본: scripts/police_car_build.py → 그룹 모델 4 (Patrol 순찰 세단 · PVan 경찰 승합 × Rust·Crash). 앞 = 모델 −X, 피벗 바닥 가운데.
-- 보관 ServerStorage.Assets.PoliceCars (폐차 무작위 배치가 읽는 Assets.Wrecks 와 일부러 나눔), 배치 Workspace.Town2_PoliceCars (Town2_Police 밖 → PolicePlace 다시 돌려도 남음).
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local old = workspace:FindFirstChild("Town2_PoliceCars"); if old then old:Destroy() end
if _G.PCAR_STAGE == 0 then _G.PCAR_STAGE = nil; return "치움" end
local MODELS = {Patrol_Rust = 91521195267439, Patrol_Crash = 78990209414066, PVan_Rust = 100714318397570, PVan_Crash = 88961391455708}
local TEX = {   -- exports/texture_ids.json "WreckPolice" (승합 N·R·M 은 "WreckVan" 것을 같이 씀)
	Patrol = {C = 137400435765601, N = 135073325359686, R = 81461222196190, M = 119538944029276},
	PVan = {C = 76475061355253, N = 111294875268947, R = 94211833030135, M = 121987498427472},
}
local E = Enum.Material
local PART = {
	Glass = {E.Glass, Color3.fromRGB(60, 70, 76), 0.35}, GlassCrack = {E.Glass, Color3.fromRGB(165, 170, 165), 0.25},
	Interior = {E.Fabric, Color3.fromRGB(42, 39, 35), 0}, Trim = {E.Plastic, Color3.fromRGB(36, 36, 37), 0},
	Light = {E.Glass, Color3.fromRGB(205, 200, 180), 0.2}, TailLight = {E.Glass, Color3.fromRGB(130, 32, 26), 0.15},
	Tire = {E.Rubber, Color3.fromRGB(34, 33, 32), 0}, Hub = {E.CorrodedMetal, Color3.fromRGB(96, 74, 54), 0}, Metal = {E.Metal, Color3.fromRGB(58, 48, 42), 0},
	LampRed = {E.SmoothPlastic, Color3.fromRGB(128, 12, 10), 0}, LampBlue = {E.SmoothPlastic, Color3.fromRGB(16, 44, 130), 0}, LampClear = {E.Glass, Color3.fromRGB(205, 205, 195), 0.15},
	PushBar = {E.Metal, Color3.fromRGB(40, 40, 42), 0}, Grille = {E.Metal, Color3.fromRGB(44, 41, 39), 0},
}
local MV = game:GetService("MaterialService"):FindFirstChild("Car_TireOld", true)
local lib = SS.Assets:FindFirstChild("PoliceCars") or Instance.new("Folder"); lib.Name = "PoliceCars"; lib.Parent = SS.Assets; lib:ClearAllChildren()
local fails = {}
for nm, id in MODELS do
	local typ = nm:match("^%a+")
	local ok, box = pcall(IS.LoadAsset, IS, id)
	local src = ok and box:FindFirstChildWhichIsA("Model")
	if not src then table.insert(fails, "받기 " .. nm); continue end
	local m = Instance.new("Model"); m.Name = "PoliceCar_" .. nm
	m:SetAttribute("PoliceCarType", typ); m:SetAttribute("State", nm:match("_(%a+)$"))
	local body, bar
	for _, p in src:GetDescendants() do
		if p:IsA("MeshPart") then
			local key = p.Name:match("_([%a]+)$")
			p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false
			for _, c in p:GetChildren() do if c:IsA("SurfaceAppearance") then c:Destroy() end end
			if key == "Body" then
				body = p; p.Material = E.Plastic; p.Color = Color3.new(1, 1, 1); p.TextureID = ""
				local t = TEX[typ]; local sa = Instance.new("SurfaceAppearance")
				sa.ColorMap = "rbxassetid://" .. t.C; sa.NormalMap = "rbxassetid://" .. t.N
				sa.RoughnessMap = "rbxassetid://" .. t.R; sa.MetalnessMap = "rbxassetid://" .. t.M; sa.Parent = p
			elseif PART[key] then
				local d = PART[key]; p.Material, p.Color, p.Transparency = d[1], d[2], d[3]; p.CastShadow = d[3] == 0
				if key == "Tire" and MV then p.MaterialVariant = MV.Name end
				if key == "PushBar" then bar = p end
			else table.insert(fails, "부품 " .. p.Name) end
			p.Parent = m
		end
	end
	box:Destroy()
	-- 충돌 상자 (Blender 좌표: x 앞+, z 위; 높이 기준 zc = Body 가운데). 앞 상자는 범퍼 가드까지.
	local c, s = body.Position, body.Size
	local front = c.X - (bar.Position.X - bar.Size.X / 2)
	local n = 0
	local function cb(x0, x1, hy, y0, y1)
		n += 1
		local p = Instance.new("Part"); p.Name = m.Name .. "_Collider" .. n; p.Anchored = true; p.Transparency = 1; p.CanTouch = false
		p.Size = Vector3.new(x1 - x0, y1 - y0, hy * 2); p.CFrame = CFrame.new(c.X - (x0 + x1) / 2, (y0 + y1) / 2, c.Z); p.Parent = m
	end
	local b = c.Y - s.Y / 2
	if typ == "PVan" then
		cb(-s.X / 2, front, 5.4, b, c.Y - 0.35); cb(-13.3, 4.8, 4.9, c.Y - 0.35, c.Y + 4.15); cb(4.8, 7.4, 4.9, c.Y - 0.35, c.Y + 1.85)
	else
		cb(-s.X / 2, front, s.Z / 2 - 0.2, b, c.Y); cb(-s.X * 0.21, s.X * 0.21, s.Z / 2 - 1.0, c.Y, b + s.Y)
	end
	-- 피벗: 바퀴 밑 (안테나가 위로 길어 모델 상자 대신 가장 낮은 부품 바닥)
	local lo = math.huge
	for _, p in m:GetChildren() do lo = math.min(lo, p.Position.Y - p.Size.Y / 2) end
	m.WorldPivot = CFrame.new(c.X, lo, c.Z); m.Parent = lib
end
-- 자리: {변형, x, z, 앞이 향하는 각도(0 = 서쪽·건물 쪽, + 는 남쪽으로 틂)}
local SLOTS = {
	{"PVan_Rust", -527, -833, 2}, {"Patrol_Rust", -529, -849, -4},          -- 현관 남쪽 주차 줄
	{"Patrol_Rust", -535, -889.5, 24},                                       -- 현관 앞에 급히 비스듬히 선 차
	{"Patrol_Crash", -500.8, -905.5, 3},                                     -- 방호벽을 들이받은 차
	{"PVan_Crash", -531, -930, -14},                                         -- 북쪽에 비뚤게 선 승합
}
local out = Instance.new("Folder"); out.Name = "Town2_PoliceCars"; out.Parent = workspace
local rp = RaycastParams.new(); rp.FilterDescendantsInstances = {out}
local rep = {}
for i, q in SLOTS do
	local src = lib:FindFirstChild("PoliceCar_" .. q[1]); if not src then continue end
	local m = src:Clone(); m.Name = i .. "_" .. src.Name
	local rot = CFrame.Angles(0, math.rad(q[4]), 0); local ys = {}
	for _, o in {{0, 0}, {8, 4.3}, {8, -4.3}, {-8, 4.3}, {-8, -4.3}} do
		local w = CFrame.new(q[2], 0, q[3]) * rot * Vector3.new(o[1], 0, o[2])
		local h = workspace:Raycast(Vector3.new(w.X, 30, w.Z), Vector3.new(0, -60, 0), rp)
		table.insert(ys, h and h.Position.Y or -99)
	end
	m:PivotTo(CFrame.new(q[2], ys[1], q[3]) * rot); m.Parent = out
	table.insert(rep, ("%s 땅 %.2f~%.2f"):format(m.Name, math.min(table.unpack(ys)), math.max(table.unpack(ys))))
end
-- 겹침: 실제 메시·충돌 상자마다 (지형·자기 자신 빼고)
local hits = {}
for _, m in out:GetChildren() do
	local op = OverlapParams.new(); op.FilterDescendantsInstances = {m}
	for _, p in m:GetChildren() do
		for _, h in workspace:GetPartsInPart(p, op) do
			if not h:IsA("Terrain") then hits[m.Name .. " / " .. p.Name:match("_(%a+%d*)$") .. " x " .. h:GetFullName():sub(-60)] = true end
		end
	end
end
local hl = {}; for k in hits do table.insert(hl, k) end; table.sort(hl)
return table.concat(rep, "\n") .. "\n겹침 " .. #hl .. "\n" .. table.concat(hl, "\n", 1, math.min(#hl, 40)) .. "\n실패 " .. table.concat(fails, ", ")
