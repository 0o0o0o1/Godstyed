-- Town2 서쪽 언덕길 (2026-12-16) — L1 앞길 C 잔해 뒤 → 서쪽 복도(x −660) → 언덕 지그재그 4단 → L2 위 → 묘지·빌라 사이 → L2 길 서쪽 끝(x −40, 바리케이드 D 뒤 야영지)
-- 출력: Workspace.Town2_HillRoad (이 스크립트만 지우고 다시 만듦). Town2_Blockout 은 안 건드림.
-- 지형 원본: ServerStorage.Town2_HillRoad_Bin.TB_Hill (속성 Corner = 셀 좌표) — 다시 돌리면 먼저 이것으로 되돌린 뒤 새로 깎음.
-- 길 위 소품(Camp15·Barricade13 제외)은 ServerStorage.Town2_HillRoad_Bin 으로 (속성 HR_From).
-- _G.HR_STAGE = 1 (만들기) / 2 (겹침·길찾기·지형 검사)
-- 레이캐스트: Exclude {Town2_Props} 금지(Studio 멈춤). 지형만 볼 때는 Include {Terrain}.
local STAGE = _G.HR_STAGE or 1
local V = Vector3.new
local T = workspace.Terrain
local SS = game:GetService("ServerStorage")

local W = 20            -- 차도 폭
local Y1, Y2 = 24.6, 104.6  -- L1·L2 차도 윗면 (L1 앞길·L2 길 차도와 같음)
local TH = 1.2          -- 판 두께
local ASPH = Color3.fromRGB(62, 62, 64)

-- ---------- 중심선 ----------
-- {"L", x, z} 직선 끝 / {"A", cx, cz, x, z} 원호(중심, 끝)
local PATH = {
	start = V(-490, 0, -1566),  -- C 잔해 뒤 흙더미(x −480..−494) 속에서 시작 → 판 끝 모서리 묻힘
	{ "L", -640, -1566 },
	{ "A", -640, -1586, -660, -1586 },
	{ "L", -660, -1736 },
	{ "A", -680, -1736, -680, -1756 },
	{ "CLIMB" },                         -- 여기부터 오르막
	{ "L", -860, -1756 },                -- 1단 (서쪽으로)
	{ "A", -860, -1776, -860, -1796 },   -- 서쪽 머리핀
	{ "L", -740, -1796 },                -- 2단
	{ "A", -740, -1816, -740, -1836 },   -- 동쪽 머리핀
	{ "L", -860, -1836 },                -- 3단
	{ "A", -860, -1856, -860, -1876 },   -- 서쪽 머리핀
	{ "L", -740, -1876 },                -- 4단
	{ "A", -740, -1896, -720, -1896 },   -- 북쪽으로
	{ "A", -700, -1896, -700, -1916 },   -- 동쪽으로 (L2)
	{ "TOP" },                           -- 여기까지 오르막
	{ "L", -334, -1916 },                -- L2 동쪽 (묘지 북쪽)
	{ "A", -334, -1936, -314, -1936 },
	{ "L", -314, -2060 },                -- 묘지(x −339)·빌라 잔해 띠(x −300) 사이 남쪽
	{ "A", -294, -2060, -294, -2080 },
	{ "L", -40, -2080 },                 -- L2 길 차도 서쪽 끝에 붙음 (폭 32 로 넓힘)
}

-- 점 목록 {p (y=0), s, climb 구간 표시}
local function sample(step)
	local pts = { { p = PATH.start, s = 0 } }
	local cur, s = PATH.start, 0
	local sA, sB
	for _, e in ipairs(PATH) do
		if e[1] == "CLIMB" then sA = s
		elseif e[1] == "TOP" then sB = s
		elseif e[1] == "L" then
			local b = V(e[2], 0, e[3]); local L = (b - cur).Magnitude
			local n = math.max(1, math.ceil(L / step))
			for i = 1, n do local q = cur:Lerp(b, i / n); table.insert(pts, { p = q, s = s + L * i / n }) end
			s += L; cur = b
		else
			local c, b = V(e[2], 0, e[3]), V(e[4], 0, e[5])
			local r = (cur - c).Magnitude
			local a0 = math.atan2(cur.Z - c.Z, cur.X - c.X); local a1 = math.atan2(b.Z - c.Z, b.X - c.X)
			local d = a1 - a0
			if e.ccw == nil then -- 짧은 쪽, 단 머리핀(180°)은 진행 방향으로 결정
				if math.abs(math.abs(d) - math.pi) < 1e-3 then
					local prev = pts[#pts - 1] and pts[#pts - 1].p or cur
					local dir = (cur - prev).Unit
					local tan = V(-math.sin(a0), 0, math.cos(a0)) -- d>0 방향 접선
					d = (tan:Dot(dir) > 0) and math.pi or -math.pi
				else
					while d > math.pi do d -= 2 * math.pi end
					while d < -math.pi do d += 2 * math.pi end
				end
			end
			local L = math.abs(d) * r
			local n = math.max(2, math.ceil(L / math.min(step, 4)))
			for i = 1, n do local a = a0 + d * i / n; table.insert(pts, { p = c + V(math.cos(a) * r, 0, math.sin(a) * r), s = s + L * i / n }) end
			s += L; cur = b
		end
	end
	for _, q in ipairs(pts) do
		local y = q.s <= sA and Y1 or (q.s >= sB and Y2 or Y1 + (Y2 - Y1) * (q.s - sA) / (sB - sA))
		q.p = V(q.p.X, y, q.p.Z)
		q.w = W
		if math.abs(q.p.Z + 2080) < 0.5 and q.p.X > -160 then q.w = W + 12 * math.clamp((q.p.X + 160) / 60, 0, 1) end
	end
	return pts, sA, sB
end

local function terrainY(x, z, top)
	local p = RaycastParams.new(); p.FilterType = Enum.RaycastFilterType.Include; p.FilterDescendantsInstances = { T }
	local r = workspace:Raycast(V(x, top or 200, z), V(0, -((top or 200) + 20), 0), p)
	return r and r.Position.Y
end

if STAGE == 1 then
	local old = workspace:FindFirstChild("Town2_HillRoad"); if old then old:Destroy() end
	local BIN = SS:FindFirstChild("Town2_HillRoad_Bin")
	if not BIN then BIN = Instance.new("Folder"); BIN.Name = "Town2_HillRoad_Bin"; BIN.Parent = SS end

	-- 0) 지형: 원본 되돌리기 / 저장
	local CA, CB = Vector3int16.new(-227, 4, -483), Vector3int16.new(-172, 35, -433) -- 셀 (x −908..−688, y 16..140, z −1932..−1732)
	local CA2, CB2 = Vector3int16.new(-180, 25, -525), Vector3int16.new(-10, 29, -475) -- L2 구간 (x −720..−40, y 100..120, z −2100..−1900)
	local bk2 = BIN:FindFirstChild("TB_L2")
	if bk2 then T:PasteRegion(bk2, Vector3int16.new(CA2.X, CA2.Y, CA2.Z), true)
	else bk2 = T:CopyRegion(Region3int16.new(CA2, CB2)); bk2.Name = "TB_L2"; bk2:SetAttribute("Corner", V(CA2.X, CA2.Y, CA2.Z)); bk2.Parent = BIN end
	local bk = BIN:FindFirstChild("TB_Hill")
	if bk then T:PasteRegion(bk, Vector3int16.new(bk:GetAttribute("Corner").X, bk:GetAttribute("Corner").Y, bk:GetAttribute("Corner").Z), true)
	else
		bk = T:CopyRegion(Region3int16.new(CA, CB)); bk.Name = "TB_Hill"; bk:SetAttribute("Corner", V(CA.X, CA.Y, CA.Z)); bk.Parent = BIN
	end
	task.wait()

	local pts, sA, sB = sample(20)
	local fine = sample(2)

	-- 1) 지형 깎고 채우기 (오르막 구역만)
	local x0, y0, z0 = -908, 16, -1932
	local NX, NY, NZ = 55, 31, 50
	local reg = Region3.new(V(x0, y0, z0), V(x0 + NX * 4, y0 + NY * 4, z0 + NZ * 4))
	local mats, occs = T:ReadVoxels(reg, 4)
	local near = {}
	for _, q in ipairs(fine) do
		if q.p.X > x0 - 40 and q.p.X < x0 + NX * 4 + 40 and q.p.Z > z0 - 40 and q.p.Z < z0 + NZ * 4 + 40 then table.insert(near, q) end
	end
	local SL = 1.5 -- 길 가장자리 밖 기울기 한계 (높이/거리)
	local nCol = 0
	for ix = 1, NX do
		for iz = 1, NZ do
			local cx, cz = x0 + ix * 4 - 2, z0 + iz * 4 - 2
			-- 원래 높이
			local ho
			for iy = NY, 1, -1 do
				if mats[ix][iy][iz] ~= Enum.Material.Air and occs[ix][iy][iz] > 0 then ho = y0 + (iy - 1) * 4 + 2 + 4 * occs[ix][iy][iz]; break end
			end
			ho = ho or y0
			local lo, hi, dmin, ymin = -math.huge, math.huge, math.huge, nil
			for _, q in ipairs(near) do
				local d = math.sqrt((q.p.X - cx) ^ 2 + (q.p.Z - cz) ^ 2)
				local e = d - q.w / 2 - 1
				if e < 22 then
					local base = q.p.Y - TH
					local m = math.max(e, 0) * SL
					hi = math.min(hi, base + m); lo = math.max(lo, base - m)
					if d < dmin then dmin = d; ymin = q end
				end
			end
			if ymin then
				local h = math.clamp(ho, -math.huge, hi); h = math.max(h, lo) -- 받침(lo)이 이김
				if math.abs(h - ho) > 0.3 then
					nCol += 1
					local onRoad = dmin <= ymin.w / 2 + 1
					local steep = math.abs(h - ho) > 5 and not onRoad
					local mat = onRoad and Enum.Material.Ground or (steep and Enum.Material.Rock or Enum.Material.Ground)
					for iy = 1, NY do
						local cb = y0 + (iy - 1) * 4
						local o = math.clamp((h - 2 - cb) / 4, 0, 1)
						if h - 2 - cb >= 4 then o = 1 end
						if cb > h - 2 then o = 0 end
						if o > 0 then
							if mats[ix][iy][iz] == Enum.Material.Air or cb + 4 > h - 8 then mats[ix][iy][iz] = mat end
							occs[ix][iy][iz] = o
						else
							mats[ix][iy][iz] = Enum.Material.Air; occs[ix][iy][iz] = 0
						end
					end
				end
			end
		end
	end
	T:WriteVoxels(reg, 4, mats, occs)
	task.wait()
	-- L2 구간: 길 윗면 위로 솟은 지형(묘지 쪽 둔덕 0.1~0.5) 걷어냄
	for i = 1, #pts - 1 do
		local a, b = pts[i].p, pts[i + 1].p
		if a.Y >= Y2 - 0.01 and b.Y >= Y2 - 0.01 and a.X > -720 then
			local L = (b - a).Magnitude
			T:FillBlock(CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, 3, 0), V(pts[i].w + 2, 6, L + 1), Enum.Material.Air)
		end
	end

	-- 2) 길 위 소품 치우기
	local fold = Instance.new("Folder"); fold.Name = "Town2_HillRoad"
	local function onRoad(pos, pad)
		for _, q in ipairs(fine) do
			if math.abs(q.p.X - pos.X) < 30 and math.abs(q.p.Z - pos.Z) < 30 and math.abs(q.p.Y - pos.Y) < 14 then
				if (V(q.p.X, 0, q.p.Z) - V(pos.X, 0, pos.Z)).Magnitude < q.w / 2 + (pad or 2) then return true end
			end
		end
	end
	local moved = {}
	for _, f in ipairs(workspace.Town2_Props:GetChildren()) do
		if f.Name ~= "Camp15" and f.Name ~= "Barricade13" then
			for _, c in ipairs(f:GetChildren()) do
				local ok, pv = pcall(function() return c:GetPivot().Position end)
				if ok and pv.X < -42 and pv.X > -920 and pv.Z < -1550 and pv.Z > -2120 and onRoad(pv, 3) then
					c:SetAttribute("HR_From", c:GetFullName()); c.Parent = BIN; table.insert(moved, f.Name .. "/" .. c.Name)
				end
			end
		end
	end

	-- 3) 판·연석·벽·방호벽·차선
	local CONC = Color3.fromRGB(128, 126, 122)
	local function part(name, size, cf, mat, col, parent, collide)
		local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
		p.Material = mat; p.Color = col; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		if collide == false then p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false end
		p.Parent = parent; return p
	end
	local road = Instance.new("Folder"); road.Name = "차도"; road.Parent = fold
	local edge = Instance.new("Folder"); edge.Name = "가장자리"; edge.Parent = fold
	local paint = Instance.new("Folder"); paint.Name = "차선"; paint.Parent = fold
	local nWall, nBar, nCurb = 0, 0, 0
	local function terrainNear(a, b, side, w)
		-- 가장자리 밖 3·6 두 점 지형 높이 평균(최대)
		local m = (a + b) / 2; local dir = (b - a); dir = V(dir.X, 0, dir.Z).Unit
		local n = V(-dir.Z, 0, dir.X) * side
		local h = -math.huge
		for _, off in ipairs({ 3, 6 }) do
			for _, t in ipairs({ 0.2, 0.5, 0.8 }) do
				local q = a:Lerp(b, t) + n * (w / 2 + off)
				local y = terrainY(q.X, q.Z, 220); if y then h = math.max(h, y) end
			end
		end
		return h, n, dir
	end
	for i = 1, #pts - 1 do
		local a, b = pts[i].p, pts[i + 1].p
		local w = (pts[i].w + pts[i + 1].w) / 2
		local L = (b - a).Magnitude
		local cf = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -TH / 2, 0)
		local ov = (i < #pts - 1) and math.min(2.5, L * 0.3) or 0
		local seg = part("차도_" .. i, V(w, TH, L + ov), cf * CFrame.new(0, 0, -ov / 2), Enum.Material.Asphalt, ASPH, road)
		-- 가운데 노란 점선 (L2 길과 만나는 넓힌 구간 빼고)
		if w < 21 then
			local nd = math.floor(L / 10)
			for k = 0, nd - 1 do
				local t = (k * 10 + 2) / L
				if t * L + 4 <= L then
					local c = a:Lerp(b, t + 2 / L)
					part("점선", V(0.5, 0.05, 3.6), CFrame.lookAt(c, c + (b - a)) * CFrame.new(0, 0.03, 0), Enum.Material.SmoothPlastic, Color3.fromRGB(196, 164, 62), paint, false).Transparency = 0.35
				end
			end
		end
		-- 양옆
		local skipEdge = ((a + b) / 2).X > -66 or i == 1 -- 바리케이드 D 자리(L2 길 끝과 이어지는 넓힌 칸) · 첫 칸(C 흙더미 속)
		for _, side in ipairs(skipEdge and {} or { -1, 1 }) do
			local th, n, dir = terrainNear(a, b, side, w)
			local top = math.min(a.Y, b.Y)

			local mid = (a + b) / 2 + n * (w / 2 + 0.6)
			local yaw = CFrame.lookAt(mid, mid + dir)
			if th > math.max(a.Y, b.Y) + 1.5 then
				-- 깎은 쪽: 옹벽 (수직, 길 밑에서 지형 위까지)
				local bot = top - TH - 0.5; local tp = th + 0.4
				part("옹벽", V(1.2, tp - bot, L + 0.6), yaw + V(0, (bot + tp) / 2 - mid.Y, 0), Enum.Material.Concrete, CONC, edge)
				nWall += 1
			elseif th < top - 1.5 then
				-- 떨어지는 쪽: 방호벽 (길 기울기 따라)
				local c2 = CFrame.lookAt(a + n * (w / 2 + 0.6), b + n * (w / 2 + 0.6))
				part("방호벽", V(1.2, 3, L + 0.6), c2 * CFrame.new(0, 1.5, 0), Enum.Material.Concrete, CONC, edge)
				-- 밑 옹벽(채운 흙이 무너지지 않게 보이는 면)
				local bot = math.max(th - 1, top - 40)
				if top - TH - bot > 1 then part("받침벽", V(1.2, top - bot, L + 0.6), yaw + V(0, (bot + top) / 2 - mid.Y, 0), Enum.Material.Concrete, Color3.fromRGB(116, 113, 108), edge) end
				nBar += 1
			else
				local c2 = CFrame.lookAt(a + n * (w / 2 + 0.5), b + n * (w / 2 + 0.5))
				part("연석", V(1, 0.7, L + 0.4), c2 * CFrame.new(0, 0.35, 0), Enum.Material.Concrete, CONC, edge)
				nCurb += 1
			end
		end
		if i % 20 == 0 then task.wait() end
	end
	fold.Parent = workspace
	return string.format("지형 칸 %d 바뀜 | 판 %d 옹벽 %d 방호벽 %d 연석 %d | 오르막 길이 %.0f 경사 %.1f%% | 치운 소품 %d: %s",
		nCol, #road:GetChildren(), nWall, nBar, nCurb, sB - sA, (Y2 - Y1) / (sB - sA) * 100, #moved, table.concat(moved, ", "))
end

if STAGE == 2 then
	local F = workspace.Town2_HillRoad
	local out = {}
	-- 겹침: 판·벽 vs 다른 것 (지형·자기 폴더·차선 제외)
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.CanCollide and p.Parent.Name ~= "차선" then
			for _, h in ipairs(workspace:GetPartBoundsInBox(p.CFrame, p.Size - V(0.3, 0.3, 0.3), op)) do
				local a = h; while a.Parent ~= workspace and a.Parent.Parent ~= workspace do a = a.Parent end
				local k = a:GetFullName() .. " ← " .. p.Name
				hits[k] = (hits[k] or 0) + 1
			end
		end
	end
	for k, v in pairs(hits) do table.insert(out, "겹침 " .. k .. " ×" .. v) end
	-- 지형이 길 위로 올라옴 / 길 밑이 뜸
	local pts = sample(4)
	local over, gap = 0, 0
	for _, q in ipairs(pts) do
		local y = terrainY(q.p.X, q.p.Z, q.p.Y + 30)
		if y and y > q.p.Y + 0.05 then over += 1 end
		if not y or y < q.p.Y - TH - 2 then gap += 1 end
	end
	table.insert(out, string.format("중심선 %d점: 지형이 덮음 %d, 밑 빔 %d", #pts, over, gap))
	-- 길찾기
	local PS = game:GetService("PathfindingService")
	local function test(a, b, label)
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		p:ComputeAsync(a, b); table.insert(out, label .. ": " .. p.Status.Name)
	end
	test(V(-420, 26, -1560), V(-760, Y1 + 30, -1796), "L1 앞길 → 2단")
	test(V(-420, 26, -1560), V(-500, 106, -1916), "L1 앞길 → L2 위")
	test(V(-500, 106, -1916), V(-150, 106, -2080), "L2 위 → 야영지 앞")
	test(V(-150, 106, -2080), V(200, 106, -2080), "야영지 앞 → L2 길(바리케이드 너머)")
	return table.concat(out, "\n")
end
