-- Town2 ⑦-7 남은 끊긴 길 끝 A·B·C·E·G 고치기 (2026-12-16)
--  A 동쪽 x 800 묶음 (큰길·북쪽 길 y 0.5 / 램프 출구·L1 앞길 y 24.5): 차도·보도·연석 x 816 까지 늘림 → x 806 방호벽 줄(하나 밀림·하나 기욺)
--    + 그 뒤 산에서 흘러내린 흙·바위 더미(지형)가 끝 모서리를 덮음. 분리대는 x 800 에서 그대로 끝.
--  B 큰길 서쪽: x -912 까지 늘림(지형이 x -910 에서 이미 y 3.3) → 흙·바위 더미 + 작은 잔해 2 + 반쯤 묻힌 폐차 1.
--  C L1 앞길 서쪽 (무너진 L1 고가 끝 밑): x -482 까지 늘림 → 무너진 상판 조각 3장을 잔해 더미·쓰러진 기둥에 비스듬히 걸쳐 길 폭 전체를 막음 (Office x -495 앞까지만).
--  E L2 동쪽: x 908 까지 늘림 → 흙더미 (지형이 x 905 에서 이미 +1.3).
--  G 북쪽 길 북쪽 보도 서쪽 끝 (x -472): 언덕이 보도보다 12~22 높음 → 낮은 옹벽(문서 1.5) 대신 언덕 높이만큼 계단식 옹벽 (z -1470..-1404).
-- 새 모델·파트: workspace.Town2_RoadEnds. 치운 소품·지형 원본: ServerStorage.Town2_RoadEnds_Removed
--   늘린 길 파트는 속성 RE_Size·RE_CF (원래 값). 지형 원본 TerrainRegion 이름 TB_<끝>, 속성 Corner (Vector3, 셀 좌표) → PasteRegion.
-- _G.RE_STAGE = 1 (만들기, 한 번만) / 2 (겹침 검사)
-- 레이캐스트: 걸러(Exclude Town2_Props) 쓰지 말 것 (Studio 멈춤) → ground() 다시 쏘기.
local STAGE = _G.RE_STAGE or 1
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local T = workspace.Terrain
local A = SS.Assets
local P = workspace.Town2_Props
local G = workspace.Town2_Blockout["길"]
local V = Vector3.new

local function ground(x, z, top)
	local o = V(x, top or 140, z)
	for _ = 1, 10 do
		local r = workspace:Raycast(o, V(0, -(o.Y + 20), 0))
		if not r then return nil end
		local i = r.Instance
		if i == T or not (i:IsDescendantOf(P) or (workspace:FindFirstChild("Town2_RoadEnds") and i:IsDescendantOf(workspace.Town2_RoadEnds))) then
			if i == T or i:IsDescendantOf(G) then return r.Position.Y, i end
		end
		o = r.Position - V(0, 0.01, 0)
	end
end

-- 끝마다: 길 파트 고르는 조건과 새 끝
local ENDS = {
	{ id = "A0", side = 1, edge = 800, tol = 3.6, new = 816, z0 = -1470, z1 = -1100, y0 = -1, y1 = 3 },
	{ id = "A1", side = 1, edge = 800, tol = 1, new = 816, z0 = -1570, z1 = -1498, y0 = 23, y1 = 27 },
	{ id = "B", side = -1, edge = -898.5, tol = 2, new = -912, z0 = -1210, z1 = -1110, y0 = -1, y1 = 3 },
	{ id = "C", side = -1, edge = -470, tol = 1, new = -482, z0 = -1570, z1 = -1500, y0 = 23, y1 = 27 },
	{ id = "E", side = 1, edge = 900, tol = 1, new = 908, z0 = -2115, z1 = -2045, y0 = 103, y1 = 107 },
}

if STAGE == 1 then
	assert(not workspace:FindFirstChild("Town2_RoadEnds"), "이미 있음 — 한 번만 돌릴 것")
	CHS:SetWaypoint("RE 전")
	local rng = Random.new(20261216)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local BIN = SS:FindFirstChild("Town2_RoadEnds_Removed") or Instance.new("Folder")
	BIN.Name = "Town2_RoadEnds_Removed"; BIN.Parent = SS
	local NEW = Instance.new("Folder"); NEW.Name = "Town2_RoadEnds"
	local log = {}

	-- 0) 지형 원본 (셀 = 4 스터드)
	local REG = {
		A = { V(200, -3, -393), V(218, 9, -275) },
		B = { V(-235, -3, -303), V(-224, 5, -276) },
		C = { V(-124, 5, -393), V(-114, 9, -374) },
		E = { V(224, 25, -530), V(236, 31, -510) },
	}
	for k, c in REG do
		local a, b = c[1], c[2]
		local tr = T:CopyRegion(Region3int16.new(Vector3int16.new(a.X, a.Y, a.Z), Vector3int16.new(b.X, b.Y, b.Z)))
		tr.Name = "TB_" .. k; tr:SetAttribute("Corner", a); tr.Parent = BIN
	end

	-- 1) 길 파트 늘리기 (현재 경계 기준, 분리대는 그대로)
	local nExt = 0
	for _, e in ENDS do
		for _, p in G:GetDescendants() do
			if p:IsA("BasePart") and not p.Name:find("분리대") and math.abs(p.CFrame.RightVector.X) > 0.999 and math.abs(p.CFrame.UpVector.Y) > 0.999 then
				local c, s = p.Position, p.Size
				local x0, x1 = c.X - s.X / 2, c.X + s.X / 2
				local cur = e.side == 1 and x1 or x0
				if math.abs(cur - e.edge) <= e.tol and c.Z > e.z0 and c.Z < e.z1 and c.Y > e.y0 and c.Y < e.y1 then
					p:SetAttribute("RE_Size", s); p:SetAttribute("RE_CF", p.CFrame)
					if e.side == 1 then x1 = e.new else x0 = e.new end
					local nx = x1 - x0
					assert(nx <= 2048, p:GetFullName() .. " 2048 넘음")
					local rot = p.CFrame - p.CFrame.Position
					p.Size = V(nx, s.Y, s.Z)
					p.CFrame = CFrame.new((x0 + x1) / 2, c.Y, c.Z) * rot
					nExt += 1
				end
			end
		end
	end
	table.insert(log, "늘린 길 파트 " .. nExt)

	-- 2) 더미·잔해 자리 소품 치우기 (피벗 기준)
	local ZONES = {
		{ 803, 860, -1215, -1105, -2, 6 }, { 803, 860, -1474, -1398, -2, 6 }, { 803, 860, -1572, -1496, 22, 32 },
		{ -935, -897, -1212, -1108, -2, 12 },
		{ -495, -458, -1572, -1500, 22, 34 },
		{ 897, 930, -2116, -2044, 102, 115 },
	}
	local moved = 0
	for _, f in P:GetChildren() do
		for _, m in f:GetChildren() do
			local ok, cf = pcall(function() return m:GetPivot() end)
			if ok and cf then
				local p = cf.Position
				for _, zn in ZONES do
					if p.X > zn[1] and p.X < zn[2] and p.Z > zn[3] and p.Z < zn[4] and p.Y > zn[5] and p.Y < zn[6] then
						m:SetAttribute("RE_From", f:GetFullName()); m.Parent = BIN; moved += 1; break
					end
				end
			end
		end
	end
	table.insert(log, "치운 소품 " .. moved)
	task.wait()

	-- 모델 놓기: 월드 AABB 바닥을 y 에 맞춤 (sink 만큼 묻음)
	local function put(tpl, name, x, z, y, rot, sink)
		local m = tpl:Clone(); m.Name = name
		m:PivotTo(CFrame.new(x, y, z) * rot)
		local minY = 1e9
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				local h = d.Size / 2
				for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
					minY = math.min(minY, (d.CFrame * V(sx * h.X, sy * h.Y, sz * h.Z)).Y)
				end end end
			end
		end
		m:PivotTo(m:GetPivot() + V(0, y - (sink or 0) - minY, 0))
		m.Parent = NEW
		return m
	end
	local JB, D = A.City.Props.JerseyBarrier, A.City.Debris
	local Y0 = CFrame.Angles

	-- 3) A: 방호벽 줄 x 806 + 흙더미
	local ABANDS = {   -- 차도 z 범위, 보도 포함 z 범위, 바닥 y
		{ "큰길", -1190, -1134, -1208, -1112, 0.5 },
		{ "북쪽", -1452, -1420, -1468, -1404, 0.5 },
		{ "L1", -1552, -1500, -1568, -1500, 24.5 },
	}
	local nB = 0
	for _, b in ABANDS do
		local w = b[3] - b[2]
		local n = math.floor(w / 10.5)
		local st = (b[2] + b[3]) / 2 - (n - 1) * 10.5 / 2
		local knock = rng:NextInteger(1, n)
		local tilt = (knock % n) + 1
		for i = 1, n do
			local bz = st + (i - 1) * 10.5
			local rot = Y0(0, math.rad(R(-4, 4)), 0)
			local bx = 806 + R(-0.5, 0.5)
			if i == knock then
				bx -= R(2.5, 4); rot = Y0(0, math.rad(R(18, 28) * (rng:NextNumber() < 0.5 and -1 or 1)), 0)
			elseif i == tilt then
				bx += 0.8; rot = rot * Y0(0, 0, math.rad(-R(10, 15)))   -- 흙 쪽(+x)으로 기욺
			end
			put(JB, "JB_A_" .. b[1] .. i, bx, bz, b[6] + 0.1, rot, 0); nB += 1
		end
		-- 흙더미: x 809 부터 솟아 x 820 근처 꼭대기, x 850 까지 낮아짐
		local z = b[4] - 3
		while z <= b[5] + 3 do
			local g = b[6]
			T:FillBall(V(810 + R(-1, 1), g - 2.2, z + R(-1, 1)), R(4, 5), Enum.Material.Ground)
			T:FillBall(V(818 + R(-1.5, 1.5), g - 1, z + R(-1.5, 1.5)), R(6, 7.5), Enum.Material.Ground)
			T:FillBall(V(828 + R(-2, 2), g - 2.5, z + R(-2, 2)), R(6, 8), rng:NextNumber() < 0.35 and Enum.Material.Rock or Enum.Material.Ground)
			T:FillBall(V(840 + R(-2, 2), g - 3.5, z + R(-2, 2)), R(5, 7), Enum.Material.Ground)
			if rng:NextNumber() < 0.5 then
				T:FillBall(V(812 + R(-1, 3), g + R(1, 3), z + R(-2, 2)), R(1.4, 2.6), Enum.Material.Rock)
			end
			z += 5
		end
		task.wait()
	end
	table.insert(log, "A 방호벽 " .. nB)

	-- 4) B: 흙·바위 더미 + 잔해 + 반쯤 묻힌 폐차
	do
		local z = -1212
		while z <= -1108 do
			T:FillBall(V(-905 + R(-1, 1), -1.8, z + R(-1, 1)), R(4, 5), Enum.Material.Ground)
			T:FillBall(V(-913 + R(-1.5, 1.5), 0.5, z + R(-1.5, 1.5)), R(6, 7.5), Enum.Material.Ground)
			T:FillBall(V(-924 + R(-2, 2), 4, z + R(-2, 2)), R(7, 9), rng:NextNumber() < 0.45 and Enum.Material.Rock or Enum.Material.Ground)
			if rng:NextNumber() < 0.5 then
				T:FillBall(V(-907 + R(-3, 1), R(1, 2.5), z + R(-2, 2)), R(1.4, 2.6), Enum.Material.Rock)
			end
			z += 5
		end
		task.wait()
		local y = ground(-904, -1175) or 1
		put(D.RubblePile_S, "Rubble_B1", -904, -1175, y, Y0(0, math.rad(R(0, 360)), 0), 1.2)
		y = ground(-905, -1122) or 1
		put(D.RubblePile_S, "Rubble_B2", -905, -1122, y, Y0(0, math.rad(R(0, 360)), 0), 1.2)
		local wr = A.Wrecks:FindFirstChild("Wreck_Sedan_Rust") or A.Wrecks:GetChildren()[1]
		y = ground(-906, -1148) or 1
		put(wr, "Wreck_B_Buried", -906, -1148, y, Y0(0, math.rad(80), 0) * Y0(0, 0, math.rad(-9)), 1.6)
	end
	table.insert(log, "B 끝")

	-- 5) C: 무너진 상판 조각 3장을 잔해 더미에 걸침 (모두 x > -493)
	do
		local g = 24.5
		put(D.RubblePile_L, "Rubble_C1", -478, -1548, g, Y0(0, math.rad(R(0, 360)), 0), 1)
		put(D.RubblePile_L, "Rubble_C2", -479, -1518, g, Y0(0, math.rad(R(0, 360)), 0), 1)
		put(D.RubblePile_S, "Rubble_C3", -469, -1533, g, Y0(0, math.rad(R(0, 360)), 0), 0.8)   -- 돌린 뒤 지움: 기존 L1 고가 잔해(-467,-1537)와 겹침 (아래 8)
		put(D.FallenColumn, "Column_C", -473, -1534, g, Y0(0, math.rad(78), 0) * Y0(math.rad(6), 0, 0), 0.6)
		-- 동쪽(고가 쪽)이 높게 기운 판: Z축 회전 + 로 동쪽 올라감
		put(D.BrokenSlab, "Slab_C1", -477, -1556, g, Y0(0, math.rad(8), 0) * Y0(0, 0, math.rad(28)), 0.6)
		put(D.BrokenSlab, "Slab_C2", -475, -1536, g, Y0(0, math.rad(-6), 0) * Y0(0, 0, math.rad(36)), 0.6)
		put(D.BrokenSlab, "Slab_C3", -478, -1512, g, Y0(0, math.rad(14), 0) * Y0(0, 0, math.rad(22)), 0.6)
		-- 뒤쪽 흙 (Office 앞까지)
		local z = -1570
		while z <= -1500 do
			T:FillBall(V(-487 + R(-1, 1), g - 1.5, z + R(-1, 1)), R(3.5, 4.5), Enum.Material.Ground)
			z += 5
		end
	end
	table.insert(log, "C 끝")
	task.wait()

	-- 6) E: 흙더미
	do
		local z = -2116
		while z <= -2044 do
			T:FillBall(V(903 + R(-1, 1), 102.6, z + R(-1, 1)), R(3.5, 4.5), Enum.Material.Ground)
			T:FillBall(V(911 + R(-1.5, 1.5), 104, z + R(-1.5, 1.5)), R(5.5, 7), rng:NextNumber() < 0.3 and Enum.Material.Rock or Enum.Material.Ground)
			if rng:NextNumber() < 0.4 then
				T:FillBall(V(905 + R(-1, 2), 106 + R(0, 1), z + R(-2, 2)), R(1.3, 2.2), Enum.Material.Rock)
			end
			z += 5
		end
	end
	table.insert(log, "E 끝")

	-- 7) G: 계단식 옹벽 (x -475..-472, 16 칸마다 언덕 최고 높이 + 0.5)
	do
		local ref = workspace.Town2_Blockout:FindFirstChild("옹벽24_2", true)
		local hs = {}
		local zs = -1470
		while zs < -1404 do
			local ze = math.min(zs + 16, -1404)
			local h = 2
			for z = zs, ze, 2 do
				local y = ground(-474.5, z, 60)
				if y then h = math.max(h, y + 0.5) end
			end
			h = math.ceil(h)
			local w = Instance.new("Part")
			w.Name = "옹벽_G"; w.Anchored = true
			w.Material = ref and ref.Material or Enum.Material.Concrete
			w.Color = ref and ref.Color or Color3.fromRGB(150, 145, 135)
			w.Size = V(3, h - 0.5, ze - zs)
			w.CFrame = CFrame.new(-473.5, 0.5 + (h - 0.5) / 2, (zs + ze) / 2)
			w.Parent = NEW
			table.insert(hs, h)
			zs = ze
		end
		table.insert(log, "G 옹벽 높이 " .. table.concat(hs, ","))
	end

	NEW.Parent = workspace
	-- 8) 겹침 검사 후 고친 것 (2026-12-16 실제로 돌린 값)
	NEW.Rubble_C3:Destroy()
	CHS:SetWaypoint("RE 후")
	return table.concat(log, " / ")
end

if STAGE == 2 then
	-- 새 것 ↔ Town2_Props·Blockout(길 제외)·Buildings 겹침, 새 것끼리 (잔해끼리는 일부러 겹침 → 방호벽만 셈)
	local NEW = workspace.Town2_RoadEnds
	local scope = { P, workspace.Town2_Blockout, workspace.Town2_Buildings }
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include; op.FilterDescendantsInstances = scope
	local hits = {}
	for _, m in NEW:GetChildren() do
		local cf, sz
		if m:IsA("Model") then cf, sz = m:GetBoundingBox() else cf, sz = m.CFrame, m.Size end
		local shrink = sz - V(0.6, 0.6, 0.6)
		for _, p in workspace:GetPartBoundsInBox(cf, shrink, op) do
			local skip = p:IsDescendantOf(G) and (p.Name:find("차도") or p.Name:find("보도") or p.Name:find("연석") or p.Name:find("분리대"))
			if not skip and p:IsA("BasePart") and p.CanCollide ~= nil then
				-- 상자 근사 → 실제 파트 겹침으로 다시 확인
				local real = false
				for _, q in (m:IsA("Model") and m:GetDescendants() or { m }) do
					if q:IsA("BasePart") then
						local o2 = OverlapParams.new(); o2.FilterType = Enum.RaycastFilterType.Include; o2.FilterDescendantsInstances = { p }
						if #workspace:GetPartsInPart(q, o2) > 0 then real = true; break end
					end
				end
				if real then
					local top = p
					while top.Parent and top.Parent ~= P and top.Parent ~= workspace.Town2_Blockout and top.Parent ~= workspace.Town2_Buildings and top.Parent.Parent ~= P do top = top.Parent end
					hits[m.Name .. " → " .. top:GetFullName():gsub("Workspace.", "")] = true
				end
			end
		end
	end
	local list = {}
	for k in hits do table.insert(list, k) end
	table.sort(list)
	return "겹침 " .. #list .. "\n" .. table.concat(list, "\n")
end
