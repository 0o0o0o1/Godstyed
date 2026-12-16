-- Town2 무너진 서쪽 고가 (2026-12-16, 같은 날 "너무 일직선" → 조각 나눠 흩음) — 기존 L1 고가 끊긴 서쪽 끝(x −446, 데크 위 68.55, z −1536)의 이어짐.
-- 원래 줄: 서쪽 → 곡선 r94 (중심 −446,−1630) → x −540 줄 북쪽 → L2 절벽 위 z −1905 에서 언덕길 L2 구간과 T 자 (윗면 104.5, 경사 8.5%).
-- 남은 것: L2 교대 + 외팔 칸(끝이 들쭉날쭉, 매달린 조각, 철근), 교각 A(위에 걸친 상판 토막), 교각 B(동쪽으로 기울고 머리보 한쪽 떨어짐),
--          부러진 교각 C(밑동 + 쓰러진 윗부분), 떨어진 상판 조각들(가로로 갈라진 띠 단위, 방향·기울기 제각각, 하나는 뒤집힘), 잔해.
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
local SIGNS = { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }

if STAGE == 1 then
	local BO = workspace.Town2_Blockout["고가도로"]
	local old = workspace:FindFirstChild("Town2_OverpassWest"); if old then old:Destroy() end
	local function pathOf(o) local t = {}; while o and o ~= game do table.insert(t, 1, o.Name); o = o.Parent end; return table.concat(t, "/") end
	local function resolve(p) local o = game; for s in string.gmatch(p, "[^/]+") do o = o and o:FindFirstChild(s) end; return o end
	local bin = SS:FindFirstChild("Town2_OverpassWest_Bin")
	if bin then for _, c in ipairs(bin:GetChildren()) do local p = resolve(c:GetAttribute("OW_From") or ""); if p then c.Parent = p end end
	else bin = Instance.new("Folder"); bin.Name = "Town2_OverpassWest_Bin"; bin.Parent = SS end

	local F = Instance.new("Folder"); F.Name = "Town2_OverpassWest"; F.Parent = workspace -- 겹침 검사(GetPartsInPart) 때문에 먼저 넣음
	local function model(n, par) local m = Instance.new("Model"); m.Name = n; m.Parent = par or F; return m end
	local rng = Random.new(7311)
	local log = {}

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
	local function corners(p) local t, h = {}, p.Size / 2; for _, s in ipairs(SIGNS) do table.insert(t, p.CFrame:PointToWorldSpace(h * s)) end; return t end

	-- 데크 띠 조각: cf = 원점(데크 윗면 가운데 선), X = 진행, Y = 위, Z = 가로(−20..20).
	-- strips = {{z0, z1, x0, x1}, ...}: 가로 z0..z1, 길이 x0..x1. 가로 자름은 |z| ≤ 12 (거더 안) 에서만 → 쐐기·방호벽은 안 잘림.
	local SRC_D = CFrame.new(-408, 68.55, -1536)
	local CONC_TOP = Color3.fromRGB(150, 147, 140)
	local function frag(par, cf, strips, fallen)
		for _, st in ipairs(strips) do
			local z0, z1, x0, x1 = st[1], st[2], st[3], st[4]
			for _, s in ipairs(deckSrc) do
				local rel = SRC_D:ToObjectSpace(s.CFrame); local k = s.CFrame
				local ax = { k.RightVector, k.UpVector, k.LookVector }; local d = { s.Size.X, s.Size.Y, s.Size.Z }
				local iL, iW
				for i = 1, 3 do if math.abs(ax[i].X) > 0.9 then iL = i elseif math.abs(ax[i].Z) > 0.9 then iW = i end end
				local zc = rel.Position.Z; local a, b = math.max(zc - d[iW] / 2, z0), math.min(zc + d[iW] / 2, z1)
				if b - a > 0.05 then
					d[iL] = x1 - x0; d[iW] = b - a
					local c = s:Clone(); c.Size = V(d[1], d[2], d[3])
					c.CFrame = cf * (CFrame.new((x0 + x1) / 2, rel.Position.Y, (a + b) / 2) * rel.Rotation); c.Anchored = true
					if s.Name == "윗판" then
						if fallen then c.Material = Enum.Material.Concrete; c.Color = CONC_TOP
						else c.Material = Enum.Material.Asphalt; c.Color = Color3.fromRGB(62, 62, 64) end
					end
					c.Parent = par
				end
			end
		end
	end

	-- 철근: cf = 면 가운데(데크 윗면 높이), X = 바깥, Y = 위, Z = 가로. zones = {{za, zb, y0, y1, 개수}}
	local function rebar(par, cf, zones)
		for _, zn in ipairs(zones) do
			if zn[2] > zn[1] then
				for i = 1, zn[5] do
					local s = rebarSrc[rng:NextInteger(1, #rebarSrc)]
					local c = s:Clone(); local len = rng:NextNumber(1.8, 7)
					c.Size = V(len, 0.2, 0.2)
					local o = V(0, rng:NextNumber(zn[3], zn[4]), rng:NextNumber(zn[1], zn[2]))
					local bend = CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.7, 0.15))
					c.CFrame = cf * CFrame.new(o) * bend * CFrame.new(len / 2 - 0.3, 0, 0)
					c.Name = "철근"; c.Anchored = true; c.Parent = par
				end
			end
		end
	end
	-- 띠 끝 철근 (ends: "+" = x1 끝, "-" = x0 끝)
	local function stripRebar(par, cf, st, ends)
		local z0, z1 = st[1], st[2]
		local function zones(a, b)
			local w = b - a
			return { { a + 0.4, b - 0.4, -1.4, -0.2, math.max(2, math.floor(w / 4)) }, { math.max(a, -11.5), math.min(b, 11.5), -6.2, -1.8, math.max(1, math.floor(w / 5)) } }
		end
		if string.find(ends, "+") then rebar(par, cf * CFrame.new(st[4], 0, 0), zones(z0, z1)) end
		if string.find(ends, "-") then rebar(par, cf * CFrame.new(st[3], 0, 0) * CFrame.Angles(0, math.pi, 0), zones(-z1, -z0)) end
	end

	local function minYOf(m)
		local y = math.huge
		for _, p in ipairs(m:GetDescendants()) do
			if p:IsA("BasePart") and p.Name ~= "철근" then for _, w in ipairs(corners(p)) do y = math.min(y, w.Y) end end
		end
		return y
	end
	local function settle(m, ground, sink) -- GetBoundingBox 는 피벗 방향 기준이라 기운 조각엔 안 맞음 → 꼭짓점으로 직접
		local dy = ground - sink - minYOf(m)
		for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CFrame += V(0, dy, 0) end end
		return dy
	end
	local function groundY(x, z)
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
		local r = workspace:Raycast(V(x, 200, z), V(0, -300, 0), rp); return r and r.Position.Y or 24.5
	end
	-- 다른 것과 겹치나 (지형·땅 자갈판 잔해띠·철근·자기 자신 제외, 실제 모양 기준)
	local function hitsOther(m)
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { T, m }
		for _, p in ipairs(m:GetDescendants()) do
			if p:IsA("BasePart") and p.Name ~= "철근" then
				for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
					if h.Parent.Name ~= "잔해띠" and h.Name ~= "철근" then return h end
				end
			end
		end
		return nil
	end

	-- 떨어진 조각 하나를 구역 안 빈자리에 (자리·방향 다시 뽑기 최대 200번)
	local fallenList = {}
	local function placeFrag(name, zone, strips, yawR, rollR, pitchR, flip, ends)
		for try = 1, 200 do
			local m = model(name)
			local cx, cz = rng:NextNumber(zone[1], zone[2]), rng:NextNumber(zone[3], zone[4])
			local cf = CFrame.new(cx, 40, cz) * CFrame.Angles(0, math.rad(rng:NextNumber(yawR[1], yawR[2])), 0)
				* CFrame.Angles(math.rad(rng:NextNumber(rollR[1], rollR[2])), 0, 0) * CFrame.Angles(0, 0, math.rad(rng:NextNumber(pitchR[1], pitchR[2])))
			if flip then cf = cf * CFrame.Angles(math.pi, 0, 0) end
			frag(m, cf, strips, true)
			for _, st in ipairs(strips) do stripRebar(m, cf, st, ends or "+-") end
			local dy = settle(m, 24.5, 0.35)
			local inside = true
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("BasePart") and p.Name ~= "철근" then
					for _, w in ipairs(corners(p)) do if w.X < zone[5] or w.X > zone[6] or w.Z < zone[7] or w.Z > zone[8] then inside = false end end
				end
			end
			if inside and not hitsOther(m) then table.insert(fallenList, { m = m, cf = cf + V(0, dy, 0), strips = strips }); return m end
			m:Destroy()
		end
		table.insert(log, "못 놓음 " .. name)
	end

	-- 들린 끝 밑을 잔해로 받침 (조각 띠 네 귀 중 땅에서 1.2 넘게 뜬 곳)
	local rubM = model("잔해")
	local function chunk(par, pos, size, tilt)
		local s = rubSrc[rng:NextInteger(1, #rubSrc)]
		local c = s:Clone(); c.Size = size
		c.CFrame = CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-tilt, tilt), rng:NextNumber(-3.1, 3.1), rng:NextNumber(-tilt, tilt))
		c.Anchored = true; c.Parent = par; return c
	end
	local function propUp(e)
		for _, st in ipairs(e.strips) do
			local zm = (st[1] + st[2]) / 2
			local yl = (math.abs(zm) < 12) and -6.55 or -1.5
			for _, xl in ipairs({ st[3] + 2, st[4] - 2 }) do
				local wp = (e.cf * CFrame.new(xl, yl, zm)).Position
				local g = groundY(wp.X, wp.Z); local gap = wp.Y - g
				if gap > 1.2 and gap < 12 then
					local sx = rng:NextNumber(3, 5.5)
					chunk(rubM, V(wp.X, g + gap / 2 - 0.2, wp.Z), V(sx, gap + 0.4, rng:NextNumber(3, 5.5)), 0.12)
				end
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
	local function blk(par, name, size, cf, col)
		local p = Instance.new("Part"); p.Name = name; p.Size = size; p.CFrame = typeof(cf) == "Vector3" and CFrame.new(cf) or cf; p.Anchored = true
		p.Material = Enum.Material.Concrete; p.Color = col or Color3.fromRGB(160, 157, 150); p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end

	---------------------------------------------------------------- L2 교대
	local ab = model("교대")
	local seatY = topAt(-1888) - 6.55 - 0.1
	blk(ab, "교대 몸체", V(40, seatY - 46, 18), V(X0, (seatY + 46) / 2, -1897))
	blk(ab, "교대 발판", V(46, 3, 24), V(X0, 45.5, -1896))
	for _, sx in ipairs({ -1, 1 }) do blk(ab, "날개벽", V(2, 104.4 - 46, 20), V(X0 + sx * 21.5, (104.4 + 46) / 2, -1896)) end
	for _, bx in ipairs({ -8, 8 }) do
		local p = blk(ab, "받침", V(3, 0.4, 3), V(X0 + bx, seatY - 0.2, -1891), Color3.fromRGB(58, 58, 60)); p.Material = Enum.Material.DiamondPlate
	end

	---------------------------------------------------------------- 외팔 칸: 끝이 들쭉날쭉 + 매달린 조각
	local dirS = V(0, -SLOPE, 1) -- 남쪽(끊긴 끝) 방향, 로컬 Z = 동쪽→? (X×Y)
	local cant = model("외팔 칸")
	local cfC = frame(V(X0, topAt(-1905), -1905), dirS)
	local CS = { { -20, -3.2, 0, 52 }, { -2.6, 5.4, 0, 43.5 }, { 6.0, 20, 0, 47.5 } }
	frag(cant, cfC, CS, false)
	for _, st in ipairs(CS) do stripRebar(cant, cfC, st, "+") end
	-- 가장 긴 띠 끝에서 꺾여 매달린 조각 (철근에 걸림)
	local hang = model("외팔 칸 매달린 조각")
	local cfH = cfC * CFrame.new(52.3, -0.4, 0) * CFrame.Angles(0, 0, -math.rad(68))
	local HS = { { -20, -4.4, 0.6, 13.5 } }
	frag(hang, cfH, HS, false)
	stripRebar(hang, cfH, HS[1], "+")
	rebar(hang, cfC * CFrame.new(52, 0, 0), { { -19, -5, -1.4, -0.3, 6 } })

	---------------------------------------------------------------- 교각 A + 걸친 상판 토막
	pier(model("교각 A"), X0, -1655, topAt(-1655), 90)
	do
		local m = model("교각 A 위 토막")
		local cf = frame(V(X0, topAt(-1655) + 0.05, -1655), V(0, 0, -1)) * CFrame.Angles(math.rad(4), 0, 0) * CFrame.Angles(0, 0, math.rad(-3))
		local S = { { -20, -1.5, -9, 6.5 }, { -0.9, 8.5, -5.5, 10.5 } }
		frag(m, cf, S, true)
		for _, st in ipairs(S) do stripRebar(m, cf, st, "+-") end
		for _, p in ipairs(m:GetChildren()) do if p.Name == "윗판" then p.Material = Enum.Material.Asphalt; p.Color = Color3.fromRGB(62, 62, 64) end end
	end

	---------------------------------------------------------------- 교각 B: 동쪽으로 5° 기움, 서쪽 머리보 끝 떨어짐
	do
		local m = model("교각 B"); pier(m, X0, -1725, topAt(-1725), 90)
		local cap = {}
		for _, p in ipairs(m:GetChildren()) do
			if (p.Name == "머리보 끝" or p.Name == "머리보 쐐기") and p.Position.X < X0 then table.insert(cap, p) end
		end
		local base = CFrame.new(X0, 24.5, -1725)
		local tilt = base * CFrame.Angles(0, 0, -math.rad(5)) * base:Inverse()
		for _, p in ipairs(m:GetChildren()) do if p.Name ~= "기둥 밑" then p.CFrame = tilt * p.CFrame end end
		-- 떨어진 머리보 끝: 기둥 서쪽 땅에 누움
		local fm = model("교각 B 떨어진 머리보", F)
		local P = CFrame.new(X0 - 11.5, 70, -1725)
		local LANDc = CFrame.new(X0 - 18, 30, -1716) * CFrame.Angles(math.rad(14), math.rad(35), math.rad(-80))
		for _, p in ipairs(cap) do p.CFrame = LANDc * P:ToObjectSpace(p.CFrame); p.Parent = fm end
		settle(fm, 24.5, 0.3)
		rebar(m, (tilt * CFrame.new(X0 - 7, topAt(-1725) - 9.5, -1725)) * CFrame.Angles(0, math.pi, 0), { { -3, 3, -2.5, 2.5, 5 } })
	end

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
	local LAND = CFrame.new(X0 + 6, 27, zC + 1) * CFrame.Angles(0, math.rad(-16), 0) * CFrame.Angles(math.rad(9), 0, -math.rad(87))
	for _, c in ipairs(upper:GetChildren()) do c.CFrame = LAND * P0:ToObjectSpace(c.CFrame) end
	rebar(upper, LAND * CFrame.fromMatrix(V(), V(0, -1, 0), V(1, 0, 0)), { { -2, 2, -2, 2, 6 } })
	settle(upper, 24.5, 0.3)

	---------------------------------------------------------------- F2: 남쪽 끝 땅, 북쪽 끝 C 밑동 위 — 세로로 갈라져 두 띠, 끝 들쭉날쭉
	do
		local A, B = V(X0 + 1.5, 24.6, -1735), V(X0, 48.8, zC - 2)
		local dir = (B - A).Unit; local up = (V(0, 1, 0) - dir * dir.Y).Unit
		local L = (B - A).Magnitude
		local m = model("떨어진 칸 F2"); local cf = frame((A + B) / 2 + up * 6.55, dir) * CFrame.Angles(math.rad(3), 0, 0)
		local S = { { -20, -1.2, -L / 2 + 2.5, L / 2 + 1 }, { -0.4, 20, -L / 2 - 1, L / 2 - 3 } }
		frag(m, cf, S, true)
		for _, st in ipairs(S) do stripRebar(m, cf, st, "+-") end
	end

	---------------------------------------------------------------- 떨어진 상판 조각 (구역 안 빈자리에, 제각각)
	-- 구역: {가운데 x 최소, 최대, z 최소, 최대,  조각 전체가 들어갈 x 최소, 최대, z 최소, 최대}
	local Z0 = { -524, -500, -1616, -1596, -538, -482, -1632, -1579 }  -- 곡선 칸 (약국 동쪽·병원 서쪽·언덕길 북쪽)
	local Z1 = { -540, -518, -1704, -1674, -560, -500, -1722, -1658 }  -- A–B 사이
	local Z2 = { -514, -504, -1758, -1740, -530, -488, -1774, -1726 }  -- B–C 사이 동쪽
	local Z3 = { -552, -530, -1648, -1638, -563, -515, -1657, -1629 }  -- 약국 북쪽·교각 A 남쪽
	placeFrag("떨어진 칸 F0a", Z0, { { -20, 2.5, -13, 12 } }, { 100, 135 }, { 3, 9 }, { -4, 4 })
	placeFrag("떨어진 칸 F0b", Z0, { { 3.2, 20, -8, 10.5 } }, { 55, 95 }, { -6, 4 }, { 7, 13 })
	placeFrag("떨어진 칸 F0c (뒤집힘)", Z2, { { -6, 7, -4.5, 4.5 } }, { 0, 360 }, { -8, 8 }, { -8, 8 }, true)
	placeFrag("떨어진 칸 F1a", Z1, { { -20, -0.8, -12, 11 }, { -0.2, 9, -10, 13 } }, { 78, 98 }, { -5, 2 }, { 4, 8 })
	placeFrag("떨어진 칸 F1b", Z1, { { 9.6, 20, -9, 9 } }, { 100, 125 }, { 10, 22 }, { -6, 6 })
	placeFrag("떨어진 칸 F1c", Z3, { { -9, 6, -6, 5 } }, { 0, 360 }, { -14, 14 }, { -10, 10 })
	placeFrag("떨어진 칸 F2c", Z2, { { 8, 20, -6, 6 } }, { 0, 360 }, { 15, 28 }, { -6, 6 })
	for _, e in ipairs(fallenList) do propUp(e) end

	---------------------------------------------------------------- 잔해 (겹치면 다시 뽑음)
	local function rubble(cx, cz, rx, rz, n, kmax)
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { T, rubM }
		for i = 1, n do
			for try = 1, 10 do
				local s = rubSrc[rng:NextInteger(1, #rubSrc)]
				local c = s:Clone(); c.Size = s.Size * rng:NextNumber(0.35, kmax or 1.3)
				local x, z = cx + rng:NextNumber(-rx, rx), cz + rng:NextNumber(-rz, rz)
				c.CFrame = CFrame.new(x, groundY(x, z) + c.Size.Y * 0.25, z) * CFrame.Angles(rng:NextNumber(-0.5, 0.5), rng:NextNumber(-3.1, 3.1), rng:NextNumber(-0.5, 0.5))
				local bad = false
				for _, h in ipairs(workspace:GetPartBoundsInBox(c.CFrame, c.Size - V(0.3, 0.3, 0.3), op)) do
					if h.Parent.Name ~= "잔해띠" then bad = true; break end
				end
				if not bad then c.Anchored = true; c.Parent = rubM; break end
				c:Destroy()
			end
		end
	end
	rubble(-512, -1606, 26, 22, 26)   -- 곡선 칸
	rubble(-528, -1690, 26, 28, 24)   -- A–B
	rubble(-528, -1745, 28, 12, 16)   -- F2 밑
	rubble(-524, -1783, 24, 9, 18)    -- C
	rubble(-540, -1869, 18, 5, 14, 1.0) -- 외팔 칸 밑 (창고 자리 북쪽 띠)
	rubble(-556, -1716, 6, 6, 6)      -- B 떨어진 머리보 둘레
	-- 땅에 흩어진 철근 토막
	for i = 1, 14 do
		local s = rebarSrc[rng:NextInteger(1, #rebarSrc)]; local c = s:Clone(); local len = rng:NextNumber(2, 8)
		local x, z = rng:NextNumber(-556, -496), rng:NextNumber(-1790, -1590)
		c.Size = V(len, 0.2, 0.2); c.CFrame = CFrame.new(x, groundY(x, z) + 0.12, z) * CFrame.Angles(0, rng:NextNumber(-3.1, 3.1), rng:NextNumber(-0.1, 0.1))
		c.Name = "철근"; c.Anchored = true; c.Parent = rubM
	end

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
	return string.format("파트 %d, 떨어진 조각 %d, 잔해 %d, 연석 옮김 %d %s", n, #fallenList, #rubM:GetChildren(), moved, table.concat(log, " "))
end

if STAGE == 2 then
	local F = workspace.Town2_OverpassWest
	local out = {}
	-- 다른 것과 겹침 (실제 모양 기준, 지형·땅 자갈판·철근 제외)
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "철근" then
			for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
				if h.Parent.Name ~= "잔해띠" then
					local k = h:GetFullName() .. " ← " .. p.Parent.Name .. "/" .. p.Name
					hits[k] = (hits[k] or 0) + 1
				end
			end
		end
	end
	for k, v in pairs(hits) do table.insert(out, "겹침 " .. k .. " ×" .. v) end
	table.insert(out, "겹침 종류 " .. #out)
	-- 자기들끼리 (조각 vs 조각, 잔해·철근 제외)
	local opS = OverlapParams.new(); opS.FilterType = Enum.RaycastFilterType.Include; opS.FilterDescendantsInstances = { F }
	local selfHits = {}
	for _, c in ipairs(F:GetChildren()) do
		if c.Name ~= "잔해" then
			for _, p in ipairs(c:GetDescendants()) do
				if p:IsA("BasePart") and p.Name ~= "철근" then
					for _, h in ipairs(workspace:GetPartsInPart(p, opS)) do
						local a = h; while a.Parent ~= F do a = a.Parent end
						if a ~= c and a.Name ~= "잔해" and h.Name ~= "철근" then selfHits[c.Name .. " ↔ " .. a.Name] = true end
					end
				end
			end
		end
	end
	for k in pairs(selfHits) do table.insert(out, "자기 " .. k) end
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
