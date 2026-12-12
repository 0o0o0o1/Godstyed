-- Town2 ⑦-7 F: 남쪽 3길(서 x -440 · 중앙 x 0 · 동 x 440, 끝 z -780) 막기 + 맵 남쪽 가장자리(z -700) 막기 (2026-12-12)
-- 사용자 결정: 옛 맵과 잇지 않고 막음 (안 b).
-- 모양: 길 끝 = 흙더미(지형)로 차도·보도 끝 모서리를 덮고, 그 앞 방호벽 줄(몇 개 기울고 밀림) + 잔해 + 표지판.
--       맵 끝 z -700 = 땅이 무너진 흙·바위 둔덕(지형) + 밑 바위 절벽 + 보이지 않는 벽 (x -1220..1220).
-- 새 모델·파트: workspace.Town2_SouthBlock. 치운 소품: ServerStorage.Town2_SouthBlock_Removed (속성 SB_From).
-- 지형 원본: ServerStorage.Town2_SouthBlock_Removed.TerrainBefore (TerrainRegion)
--   되돌리기: workspace.Terrain:PasteRegion(tr, Vector3int16.new(-306,-12,-198), true) 후 Town2_SouthBlock 지우고 소품 SB_From 으로 되돌림.
-- _G.SB_STAGE = 1 (만들기, 한 번만) / 2 (겹침 검사, 숫자만)
local STAGE = _G.SB_STAGE or 1
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local T = workspace.Terrain
local A = SS.Assets
local P = workspace.Town2_Props

local ROADS = {      -- 차도 x 범위, 보도 포함 바깥 x 범위
	{ name = "W", r0 = -456, r1 = -424, s0 = -472, s1 = -408 },
	{ name = "C", r0 = -24, r1 = 24, s0 = -44, s1 = 44 },
	{ name = "E", r0 = 424, r1 = 456, s0 = 408, s1 = 472 },
}
local END_Z = -780
local ROAD_TOP, WALK_TOP = 0.65, 1.1
local EDGE_Z = -700
local X0, X1 = -1220, 1220

if STAGE == 1 then
	assert(not workspace:FindFirstChild("Town2_SouthBlock"), "이미 있음 — 한 번만 돌릴 것")
	CHS:SetWaypoint("SB 전")
	local rng = Random.new(20261212)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local BIN = SS:FindFirstChild("Town2_SouthBlock_Removed") or Instance.new("Folder")
	BIN.Name = "Town2_SouthBlock_Removed"; BIN.Parent = SS
	local NEW = Instance.new("Folder"); NEW.Name = "Town2_SouthBlock"
	local log = {}

	-- 0) 지형 원본 보관
	local reg = Region3int16.new(Vector3int16.new(-306, -12, -198), Vector3int16.new(305, 5, -172))
	local tr = T:CopyRegion(reg); tr.Name = "TerrainBefore"; tr.Parent = BIN

	-- 1) 흙더미에 묻힐 소품 치우기 (길 끝 x 범위 ±3, z > -788)
	--    (돌린 뒤 추가: 흙더미가 ±13 까지 퍼져 그 안에 묻힌 소품 2 (Nature10 RG_Patch_A, SidewalkWeeds7 0675) 도 옮김)
	local moved = 0
	for _, f in P:GetChildren() do
		for _, m in f:GetChildren() do
			local ok, cf = pcall(function() return m:GetPivot() end)
			if ok and cf then
				local p = cf.Position
				for _, rd in ROADS do
					if p.Z > -788 and p.Z < -700 and p.X > rd.s0 - 3 and p.X < rd.s1 + 3 then
						m:SetAttribute("SB_From", f:GetFullName()); m.Parent = BIN; moved += 1; break
					end
				end
			end
		end
	end
	table.insert(log, "치운 소품 " .. moved)

	-- 2) 지형: 길 끝 흙더미 (차도·보도 끝 모서리 덮기)
	for _, rd in ROADS do
		local x = rd.s0 - 4
		while x <= rd.s1 + 4 do
			T:FillBall(Vector3.new(x + R(-1, 1), R(-1.5, 0), END_Z + 1 + R(-1.5, 1.5)), R(5.5, 7.5), Enum.Material.Ground)
			T:FillBall(Vector3.new(x + R(-2, 2), R(-3, -1), END_Z + 9 + R(-2, 2)), R(6, 9), Enum.Material.Ground)
			if rng:NextNumber() < 0.45 then
				T:FillBall(Vector3.new(x + R(-2, 2), R(1, 3), END_Z + R(0, 5)), R(1.6, 2.8), Enum.Material.Rock)
			end
			x += 5
		end
	end

	-- 3) 지형: 맵 끝 무너진 둔덕 + 밑 바위 절벽
	T:FillBlock(CFrame.new(0, -24, EDGE_Z + 4), Vector3.new(X1 - X0, 44, 14), Enum.Material.Rock)
	local x = X0
	while x <= X1 do
		local rock = rng:NextNumber() < 0.4
		T:FillBall(Vector3.new(x + R(-2, 2), R(-2, 2), EDGE_Z - 6 + R(-4, 3)), R(6, 11), rock and Enum.Material.Rock or Enum.Material.Ground)
		T:FillBall(Vector3.new(x + R(-3, 3), R(-1, 3), EDGE_Z + 2 + R(-2, 2)), R(5, 8), Enum.Material.Rock)
		if rng:NextNumber() < 0.3 then   -- 앞쪽 흘러내린 흙
			T:FillBall(Vector3.new(x + R(-3, 3), R(-3, -1.5), EDGE_Z - 17 + R(-2, 2)), R(4, 6), Enum.Material.Ground)
		end
		x += 9
	end

	-- 4) 보이지 않는 벽
	local wall = Instance.new("Part")
	wall.Name = "SouthEdgeWall"; wall.Anchored = true; wall.CanCollide = true; wall.CanQuery = false; wall.CanTouch = false
	wall.Transparency = 1; wall.CastShadow = false
	-- 파트 최대 2048 → 둘로 나눔 (x -1235..5 / -5..1235)
	wall.Name = "SouthEdgeWall_W"; wall.Size = Vector3.new(1240, 260, 2)
	wall.CFrame = CFrame.new(-615, 120, EDGE_Z - 1)
	wall.Parent = NEW
	local wall2 = wall:Clone(); wall2.Name = "SouthEdgeWall_E"; wall2.CFrame = CFrame.new(615, 120, EDGE_Z - 1); wall2.Parent = NEW

	-- 5) 길마다 방호벽 줄 · 잔해 · 표지판
	local function put(tpl, cf, name)
		local m = tpl:Clone(); m.Name = name; m:PivotTo(cf); m.Parent = NEW; return m
	end
	local JB = A.City.Props.JerseyBarrier
	local D = A.City.Debris
	local K9 = A.Kit9
	local nB = 0
	for _, rd in ROADS do
		local w = rd.r1 - rd.r0
		local n = math.floor(w / 10.5)
		local start = (rd.r0 + rd.r1) / 2 - (n - 1) * 10.5 / 2
		local knock = rng:NextInteger(1, n)        -- 밀린 것
		local tilt = (knock % n) + 1               -- 기운 것
		for i = 1, n do
			local bx = start + (i - 1) * 10.5
			local bz = -792 + R(-0.6, 0.6)
			local yaw = math.rad(90 + R(-4, 4))
			local cf = CFrame.new(bx, ROAD_TOP + 0.6, bz) * CFrame.Angles(0, yaw, 0)
			if i == knock then
				cf = CFrame.new(bx + R(-1.5, 1.5), ROAD_TOP + 0.6, bz - R(3, 5)) * CFrame.Angles(0, yaw + math.rad(R(18, 30) * (rng:NextNumber() < 0.5 and -1 or 1)), 0)
			elseif i == tilt then
				cf = CFrame.new(bx, ROAD_TOP + 0.3, bz + 1) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(0, 0, math.rad(R(10, 16)))
			end
			put(JB, cf, "JerseyBarrier_" .. rd.name .. i); nB += 1
		end
		-- 밀린 방호벽 하나: 차도 가장자리 틈 (실제로는 중앙만 남김 — W·E 는 이웃 방호벽과 겹쳐 지움, 아래 6)
		put(JB, CFrame.new(rd.r1 - 3.5, ROAD_TOP + 0.6, -796) * CFrame.Angles(0, math.rad(R(30, 50)), 0), "JerseyBarrier_" .. rd.name .. "x"); nB += 1
		local cx = (rd.r0 + rd.r1) / 2
		-- 잔해: 흙더미 위 작은 더미, 깨진 판 비스듬히, 맵 끝 둔덕 앞 큰 더미
		put(D.RubblePile_S, CFrame.new(cx + R(6, 10), 0.2, END_Z + 3) * CFrame.Angles(0, math.rad(R(0, 360)), 0), "Rubble_" .. rd.name)
		put(D.BrokenSlab, CFrame.new(cx - R(5, 9), 1.2, END_Z + 5) * CFrame.Angles(0, math.rad(R(0, 360)), 0) * CFrame.Angles(math.rad(R(14, 22)), 0, 0), "Slab_" .. rd.name)
		put(D.RubblePile_L, CFrame.new(cx + R(-15, 15), -0.5, EDGE_Z - 19) * CFrame.Angles(0, math.rad(R(0, 360)), 0), "RubbleEdge_" .. rd.name)
		put(D.BrokenSlab, CFrame.new(cx + R(18, 26), 0.8, EDGE_Z - 15) * CFrame.Angles(0, math.rad(R(0, 360)), 0) * CFrame.Angles(math.rad(R(-25, -15)), 0, 0), "SlabEdge_" .. rd.name)
		-- 표지판: 서쪽 보도에 서 있는 정지, 차도에 넘어진 일방통행
		put(K9.Sign_Stop, CFrame.new((rd.s0 + rd.r0) / 2, WALK_TOP + 0.4, -790) * CFrame.Angles(0, math.rad(180 + R(-8, 8)), 0) * CFrame.Angles(0, 0, math.rad(R(-6, 6))), "Sign_Stop_" .. rd.name)
		put(K9.Sign_OneWay_Fallen, CFrame.new(cx + R(-6, 6), ROAD_TOP + 0.5, -801) * CFrame.Angles(0, math.rad(R(0, 360)), 0), "Sign_Fallen_" .. rd.name)
	end
	table.insert(log, "방호벽 " .. nB)
	NEW.Parent = workspace

	-- 6) 겹침 검사 후 고친 것 (2026-12-12 실제로 돌린 값)
	NEW.JerseyBarrier_Wx:Destroy(); NEW.JerseyBarrier_Ex:Destroy()          -- 이웃 방호벽과 겹침
	local c2 = NEW.JerseyBarrier_C2                                          -- 폐차 056 과 겹침 → 줄로 되돌리고 14° 틀기
	local p2 = c2:GetPivot().Position
	c2:PivotTo(CFrame.new(p2.X, p2.Y, -792.5) * CFrame.Angles(0, math.rad(90 - 14), 0))
	local sf = NEW.Sign_Fallen_C                                             -- 폐차·방호벽과 겹침 → 옮김
	sf:PivotTo(CFrame.new(9, sf:GetPivot().Y, -800) * CFrame.Angles(0, math.rad(4), 0))
	-- 잔해를 흙더미·둔덕 표면에 얹기 (발자국 3×3 레이캐스트 평균 높이 + 피벗 높이 − 0.8 묻힘)
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
	local OFF = { RubblePile_S = 1.42, RubblePile_L = 1.37, BrokenSlab = 1.44 }
	for _, m in NEW:GetChildren() do
		if m:IsA("Model") and (m.Name:find("Rubble") or m.Name:find("Slab")) then
			local pv = m:GetPivot()
			local hmax, hmin = -1e9, 1e9
			for dx = -4, 4, 4 do for dz = -4, 4, 4 do
				local r = workspace:Raycast(Vector3.new(pv.X + dx, 60, pv.Z + dz), Vector3.new(0, -120, 0), rp)
				if r then hmax = math.max(hmax, r.Position.Y); hmin = math.min(hmin, r.Position.Y) end
			end end
			local base = m.Name:find("Slab") and "BrokenSlab" or (m.Name:find("Edge") and "RubblePile_L" or "RubblePile_S")
			m:PivotTo(pv + Vector3.new(0, (hmin + hmax) / 2 + OFF[base] - 0.8 - pv.Y, 0))
		end
	end
	CHS:SetWaypoint("SB 후")
	return table.concat(log, " / ")
end

if STAGE == 2 then
	-- 새 모델(벽 빼고)과 기존 Town2_Props 겹침, 새 것끼리 겹침
	local NEW = workspace.Town2_SouthBlock
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include; op.FilterDescendantsInstances = { P }
	local opN = OverlapParams.new(); opN.FilterType = Enum.RaycastFilterType.Include
	local hits, self = {}, 0
	for _, m in NEW:GetChildren() do
		if m:IsA("Model") then
			local cf, sz = m:GetBoundingBox()
			local shrink = sz - Vector3.new(0.6, 0.6, 0.6)
			for _, p in workspace:GetPartBoundsInBox(cf, shrink, op) do
				local top = p
				while top.Parent and top.Parent.Parent ~= P do top = top.Parent end
				local key = m.Name .. "→" .. top.Parent.Name .. "/" .. top.Name
				hits[key] = true
			end
			local others = {}
			for _, o in NEW:GetChildren() do if o ~= m and o:IsA("Model") then table.insert(others, o) end end
			opN.FilterDescendantsInstances = others
			if #workspace:GetPartBoundsInBox(cf, shrink, opN) > 0 then self += 1 end
		end
	end
	local list = {}
	for k in hits do table.insert(list, k) end
	table.sort(list)
	return "기존 소품 겹침 " .. #list .. " / 새 것끼리 " .. self .. "\n" .. table.concat(list, "\n")
end
