-- Town2 무너진 서쪽 고가 (2026-12-16) — 기존 L1 고가 끊긴 서쪽 끝(x −446, 데크 위 68.55, z −1536)의 이어짐.
-- 원래 줄: 서쪽 → 곡선 r94 (중심 −446,−1630) → x −540 줄 북쪽 → L2 절벽 위 z −1906 에서 언덕길 L2 구간과 T 자 (윗면 104.6, 경사 8.5%).
-- 남은 것: L2 교대 + 외팔 한 칸(끊긴 면 철근), 서 있는 교각 A·B, 부러진 교각 C(밑동 + 쓰러진 윗부분),
--          떨어진 상판 F0(곡선 칸, 약국 동쪽)·F1(A–B 사이 바닥)·F2(B–C 사이, C 밑동에 걸쳐 내려앉음), 잔해.
-- 곡선 칸 중 차고지·L1 앞길 위 부분은 기존 RoadEnds C 잔해·판이 그 칸으로 봄 (차고지 지붕엔 안 떨어뜨림).
-- 출력: Workspace.Town2_OverpassWest (다시 돌리면 지우고 새로). Town2_Blockout 은 복제만 함.
-- T 자 입구의 언덕길 연석 2개 → ServerStorage.Town2_OverpassWest_Bin (속성 OW_From, 다시 돌리면 먼저 제자리로).
-- _G.OW_STAGE = 1 (만들기) / 2 (겹침·길찾기 검사)
-- 레이캐스트: Exclude {Town2_Props} 금지(Studio 멈춤). 지형만 볼 때는 Include {Terrain}.
local STAGE = _G.OW_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain

local X0 = -540
local SLOPE = 0.0851
local function topAt(z) return 68.55 + SLOPE * (147.65 + (-1630 - z)) end -- 곧은 구간 데크 윗면

if STAGE == 1 then
	local BO = workspace.Town2_Blockout["고가도로"]
	local old = workspace:FindFirstChild("Town2_OverpassWest"); if old then old:Destroy() end
	local function pathOf(o) local t = {}; while o and o ~= game do table.insert(t, 1, o.Name); o = o.Parent end; return table.concat(t, "/") end
	local function resolve(p) local o = game; for s in string.gmatch(p, "[^/]+") do o = o and o:FindFirstChild(s) end; return o end
	local bin = SS:FindFirstChild("Town2_OverpassWest_Bin")
	if bin then for _, c in ipairs(bin:GetChildren()) do local p = resolve(c:GetAttribute("OW_From") or ""); if p then c.Parent = p end end
	else bin = Instance.new("Folder"); bin.Name = "Town2_OverpassWest_Bin"; bin.Parent = SS end

	local F = Instance.new("Folder"); F.Name = "Town2_OverpassWest"
	local function model(n) local m = Instance.new("Model"); m.Name = n; m.Parent = F; return m end
	local rng = Random.new(7311)

	-- 원본
	local deckSrc, pierSrc, rebarSrc, rubSrc = {}, {}, {}, {}
	for _, p in ipairs(BO:GetDescendants()) do
		if p:IsA("BasePart") then
			local q, n = p.Position, p.Parent.Name
			if n == "L1 고가 데크" and math.abs(q.X + 408) < 0.5 and q.Z > -1560 and q.Z < -1512 then table.insert(deckSrc, p)
			elseif n == "L1 고가 교각" and math.abs(q.X + 440) < 6 and q.Z > -1560 and q.Z < -1512 then table.insert(pierSrc, p)
			elseif n == "L1 고가 끊긴 면 철근" then table.insert(rebarSrc, p)
			elseif n == "L1 고가 잔해" then table.insert(rubSrc, p) end
		end
	end
	assert(#deckSrc == 10 and #pierSrc == 9 and #rebarSrc > 0 and #rubSrc > 0, "원본 수 " .. #deckSrc .. "/" .. #pierSrc .. "/" .. #rebarSrc .. "/" .. #rubSrc)

	local function frame(p, dir) dir = dir.Unit; local up = (V(0, 1, 0) - dir * dir.Y).Unit; return CFrame.fromMatrix(p, dir, up) end

	-- 데크 한 칸: cf = 윗면 가운데, X = 진행 방향
	local SRC_D = CFrame.new(-408, 68.55, -1536)
	local CONC_TOP = Color3.fromRGB(150, 147, 140)
	local function deck(par, cf, L, fallen)
		for _, s in ipairs(deckSrc) do
			local c = s:Clone(); local rel = SRC_D:ToObjectSpace(s.CFrame); local sz, k = s.Size, s.CFrame
			if math.abs(k.RightVector.X) > 0.9 then sz = V(L, sz.Y, sz.Z)
			elseif math.abs(k.UpVector.X) > 0.9 then sz = V(sz.X, L, sz.Z)
			else sz = V(sz.X, sz.Y, L) end
			c.Size = sz; c.CFrame = cf * rel; c.Anchored = true
			if s.Name == "윗판" then
				if fallen then c.Material = Enum.Material.Concrete; c.Color = CONC_TOP
				else c.Material = Enum.Material.Asphalt; c.Color = Color3.fromRGB(62, 62, 64) end
			end
			c.Parent = par
		end
	end

	-- 끊긴 면 철근: cf = 면 가운데(데크 윗면 높이), X = 바깥, Y = 위, Z = 가로
	local function rebar(par, cf, zone)
		for _, zn in ipairs(zone) do -- {반폭, y0, y1, 개수}
			for i = 1, zn[4] do
				local s = rebarSrc[rng:NextInteger(1, #rebarSrc)]
				local c = s:Clone(); local len = rng:NextNumber(1.8, 7)
				c.Size = V(len, 0.2, 0.2)
				local o = V(0, rng:NextNumber(zn[2], zn[3]), rng:NextNumber(-zn[1], zn[1]))
				local bend = CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.6, 0.15))
				c.CFrame = cf * CFrame.new(o) * bend * CFrame.new(len / 2 - 0.3, 0, 0)
				c.Anchored = true; c.Parent = par
			end
		end
	end
	local DECK_RB = { { 19, -1.4, -0.2, 9 }, { 11.5, -6.2, -1.8, 7 } }

	-- 바닥으로 내려앉히기 (모델 아래가 ground 보다 sink 만큼 묻힘)
	local function settle(m, ground, sink) -- GetBoundingBox 는 피벗 방향 기준이라 기운 조각엔 안 맞음 → 꼭짓점으로 직접
		local minY = math.huge
		for _, p in ipairs(m:GetDescendants()) do
			if p:IsA("BasePart") and p.Name ~= "철근" then
				local h = p.Size / 2
				for _, s in ipairs({ V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }) do
					minY = math.min(minY, p.CFrame:PointToWorldSpace(h * s).Y)
				end
			end
		end
		for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CFrame += V(0, ground - sink - minY, 0) end end
	end
	local function groundY(x, z)
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
		local r = workspace:Raycast(V(x, 200, z), V(0, -300, 0), rp); return r and r.Position.Y or 24.5
	end
	local function rubble(par, cx, cz, rx, rz, n)
		for i = 1, n do
			-- 다른 것(상판·교각·건물·소품)과 겹치면 자리 다시 뽑기 (최대 10번). 땅 자갈판 잔해띠는 무시. F 가 workspace 에 있어야 함.
			local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { T, par }
			for try = 1, 10 do
				local s = rubSrc[rng:NextInteger(1, #rubSrc)]
				local c = s:Clone(); local k = rng:NextNumber(0.5, 1.15); c.Size = s.Size * k
				local x, z = cx + rng:NextNumber(-rx, rx), cz + rng:NextNumber(-rz, rz)
				c.CFrame = CFrame.new(x, groundY(x, z) + c.Size.Y * 0.25, z) * CFrame.Angles(rng:NextNumber(-0.4, 0.4), rng:NextNumber(-3.1, 3.1), rng:NextNumber(-0.4, 0.4))
				local bad = false
				for _, h in ipairs(workspace:GetPartBoundsInBox(c.CFrame, c.Size - V(0.3, 0.3, 0.3), op)) do
					if h.Parent.Name ~= "잔해띠" then bad = true; break end
				end
				if not bad then c.Anchored = true; c.Parent = par; break end
				c:Destroy()
			end
		end
	end

	-- 교각 (원본은 데크 X 방향, yaw90 이면 데크 −Z 방향)
	local SRC_P = CFrame.new(-440, 68.55, -1536)
	local function pier(par, x, z, top, yaw)
		local dst = CFrame.new(x, top, z) * CFrame.Angles(0, math.rad(yaw), 0)
		local dh = top - 68.55
		for _, s in ipairs(pierSrc) do
			local rel = SRC_P:ToObjectSpace(s.CFrame); local c = s:Clone()
			if s.Name == "기둥" then c.Size = V(s.Size.X + dh, s.Size.Y, s.Size.Z); rel = CFrame.new(0, -dh / 2, 0) * rel
			elseif s.Name == "기둥 밑" then rel = CFrame.new(0, -dh, 0) * rel end
			c.CFrame = dst * rel; c.Anchored = true; c.Parent = par
		end
	end

	---------------------------------------------------------------- L2 교대 + 외팔 칸
	local ab = model("교대")
	local function blk(par, name, size, pos, col)
		local p = Instance.new("Part"); p.Name = name; p.Size = size; p.CFrame = CFrame.new(pos); p.Anchored = true
		p.Material = Enum.Material.Concrete; p.Color = col or Color3.fromRGB(160, 157, 150); p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end
	local seatY = topAt(-1888) - 6.55 - 0.1
	blk(ab, "교대 몸체", V(40, seatY - 46, 18), V(X0, (seatY + 46) / 2, -1897))
	blk(ab, "교대 발판", V(46, 3, 24), V(X0, 45.5, -1896))
	for _, sx in ipairs({ -1, 1 }) do
		blk(ab, "날개벽", V(2, 104.4 - 46, 20), V(X0 + sx * 21.5, (104.4 + 46) / 2, -1896))
	end
	for _, bx in ipairs({ -8, 8 }) do -- 받침
		local p = blk(ab, "받침", V(3, 0.4, 3), V(X0 + bx, seatY - 0.2, -1891), Color3.fromRGB(58, 58, 60)); p.Material = Enum.Material.DiamondPlate
	end

	local dirS = V(0, -SLOPE, 1) -- 남쪽(끊긴 끝) 방향
	local cant = model("외팔 칸")
	local zN, zS = -1905, -1852
	deck(cant, frame(V(X0, topAt((zN + zS) / 2), (zN + zS) / 2), dirS), zS - zN, false)
	local rb = model("철근")
	rebar(rb, frame(V(X0, topAt(zS), zS), dirS), DECK_RB)

	---------------------------------------------------------------- 교각 A·B (서 있음)
	pier(model("교각 A"), X0, -1655, topAt(-1655), 90)
	pier(model("교각 B"), X0, -1725, topAt(-1725), 90)

	---------------------------------------------------------------- 부러진 교각 C
	local zC, cutY = -1783, 47.5
	local tmp = Instance.new("Model"); pier(tmp, X0, zC, topAt(zC), 0)
	local stump, upper = model("부러진 교각 C"), model("부러진 교각 C 윗부분")
	for _, c in ipairs(tmp:GetChildren()) do
		if c.Name == "기둥" then
			local yb = c.Position.Y - c.Size.X / 2; local yt = c.Position.Y + c.Size.X / 2
			local lo = c:Clone(); lo.Size = V(cutY - yb, c.Size.Y, c.Size.Z); lo.CFrame = CFrame.new(X0, (yb + cutY) / 2, zC) * c.CFrame.Rotation; lo.Parent = stump
			local up = c:Clone(); local y0 = cutY + 4; up.Size = V(yt - y0, c.Size.Y, c.Size.Z); up.CFrame = CFrame.new(X0, (y0 + yt) / 2, zC) * c.CFrame.Rotation; up.Parent = upper
			c:Destroy()
		elseif c.Name == "기둥 밑" then c.Parent = stump
		else c.Parent = upper end
	end
	tmp:Destroy()
	local P0 = CFrame.new(X0, cutY + 4, zC)
	local LAND = CFrame.new(X0 + 6, 27, zC + 1) * CFrame.Angles(0, math.rad(-7), 0) * CFrame.Angles(0, 0, -math.rad(88))
	for _, c in ipairs(upper:GetChildren()) do c.CFrame = LAND * P0:ToObjectSpace(c.CFrame) end
	-- 쓰러진 윗부분 끊긴 끝 철근 (기둥 단면 5×5, 끝면 바깥 = 서 있을 때 아래) — settle 과 같이 움직이게 upper 안에
	rebar(upper, LAND * CFrame.fromMatrix(V(), V(0, -1, 0), V(1, 0, 0)), { { 2, -2, 2, 6 } })
	settle(upper, 24.5, 0.25)

	---------------------------------------------------------------- 떨어진 상판
	local function fallenCF(cx, cz, yaw, roll, pitch)
		return CFrame.new(cx, 40, cz) * CFrame.Angles(0, math.rad(yaw), 0) * CFrame.Angles(math.rad(roll), 0, 0) * CFrame.Angles(0, 0, math.rad(pitch))
	end
	local function fallen(name, cx, cz, yaw, roll, pitch, L, rbEnds)
		local m = model(name); local cf = fallenCF(cx, cz, yaw, roll, pitch)
		deck(m, cf, L, true)
		local r = Instance.new("Model"); r.Name = "철근"; r.Parent = m
		if rbEnds >= 1 then rebar(r, cf * CFrame.new(L / 2, 0, 0), DECK_RB) end
		if rbEnds >= 2 then rebar(r, cf * CFrame.new(-L / 2, 0, 0) * CFrame.Angles(0, math.pi, 0), DECK_RB) end
		settle(m, 24.5, 0.35)
		return m
	end
	fallen("떨어진 칸 F0", -510, -1606, 115, 6, -5, 34, 2)   -- 곡선 칸 (약국 동쪽, 병원 서쪽)
	fallen("떨어진 칸 F1", -528, -1690, 98, -4, 3, 44, 2)    -- A–B 사이
	-- F2: 남쪽 끝은 땅, 북쪽 끝은 C 밑동 위
	do
		local A, B = V(X0, 24.6, -1734), V(X0, 48.8, zC - 2)
		local dir = (B - A).Unit; local up = (V(0, 1, 0) - dir * dir.Y).Unit
		local L = (B - A).Magnitude + 2
		local m = model("떨어진 칸 F2"); local cf = frame((A + B) / 2 + up * 6.55, dir)
		deck(m, cf, L, true)
		local r = Instance.new("Model"); r.Name = "철근"; r.Parent = m
		rebar(r, cf * CFrame.new(L / 2, 0, 0), DECK_RB)
	end

	---------------------------------------------------------------- 잔해
	F.Parent = workspace -- 잔해 겹침 검사 때문에 먼저
	local rub = model("잔해")
	rubble(rub, -510, -1606, 28, 22, 16)   -- F0
	rubble(rub, -528, -1690, 24, 26, 14)   -- F1
	rubble(rub, -530, -1742, 26, 8, 10)   -- F2 밑
	rubble(rub, -525, -1783, 22, 8, 12)    -- C
	rubble(rub, -540, -1869, 18, 5, 12)    -- 외팔 칸 밑 (창고 자리 북쪽 띠)


	-- T 자 입구: 언덕길 남쪽 연석 중 데크 폭 안 → Bin
	local moved = 0
	local HR = workspace:FindFirstChild("Town2_HillRoad")
	if HR and HR:FindFirstChild("가장자리") then
		for _, c in ipairs(HR["가장자리"]:GetChildren()) do
			if c:IsA("BasePart") and math.abs(c.Position.Z + 1905.5) < 1 and c.Position.X > -552 and c.Position.X < -520 then
				c:SetAttribute("OW_From", pathOf(c.Parent)); c.Parent = bin; moved += 1
			end
		end
	end
	local n = 0; for _, d in ipairs(F:GetDescendants()) do if d:IsA("BasePart") then n += 1 end end
	return string.format("파트 %d, 연석 옮김 %d, 원본 데크 %d 교각 %d 철근 %d 잔해 %d", n, moved, #deckSrc, #pierSrc, #rebarSrc, #rubSrc)
end

if STAGE == 2 then
	local F = workspace.Town2_OverpassWest
	local out = {}
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") then
			for _, h in ipairs(workspace:GetPartBoundsInBox(p.CFrame, p.Size - V(0.3, 0.3, 0.3), op)) do
				if h.Parent.Name == "잔해띠" then continue end -- 땅 위 얇은 자갈판(0.2)은 겹침 아님
				local a = h; while a.Parent ~= workspace and a.Parent.Parent ~= workspace do a = a.Parent end
				local k = h:GetFullName() .. " ← " .. p.Parent.Name .. "/" .. p.Name
				hits[k] = (hits[k] or 0) + 1
			end
		end
	end
	for k, v in pairs(hits) do table.insert(out, "겹침 " .. k .. " ×" .. v) end
	table.insert(out, "겹침 종류 " .. #out)
	local PS = game:GetService("PathfindingService")
	local function test(a, b, label)
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		p:ComputeAsync(a, b); table.insert(out, label .. ": " .. p.Status.Name)
	end
	test(V(-420, 26, -1560), V(-500, 106, -1916), "L1 앞길 → 언덕길 → L2 위")
	test(V(-500, 106, -1916), V(-150, 106, -2080), "L2 위 → 야영지 앞")
	test(V(-500, 106, -1916), V(X0, topAt(-1870) + 2, -1870), "L2 위 → 외팔 칸 위")
	test(V(-420, 26, -1560), V(-600, 26, -1650), "L1 앞길 → 약국·의료텐트 사이")
	test(V(-420, 26, -1560), V(-495, 26, -1745), "L1 앞길 → 복도 (F1·F2 옆)")
	return table.concat(out, "\n")
end
