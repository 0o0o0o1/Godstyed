-- 동쪽 램프 입구 넓히기 + 차선 잇기 (Town2 ⑦-21, 마을 place 82342558870429)
-- 사용자 2026-12-20: "차가 문제가 아니라 길이 너무 좁고 차선이 뚝 끊겨 있어"
--  · 전: 램프가 x 472 벽 앞에서 시작, 입구는 x 472..494 (22) 뿐 → 벽 앞에서 90° 꺾임. 노란 선이 벽에 부딪혀 끝남
--  · 뒤: 램프 시작을 x 520.65 로 물림 (그 서쪽은 y 0.6 평지, 기울기 8.3% → 10%, 꼭대기 x 760 · y 24.6 그대로)
--        입구 = 벽 ~ 새 보도 코 (x 509) 37 · 북쪽 길 쪽 끝 49, 바깥 벽 모서리는 큰 곡선 보도, 노란·흰 선이 곡선으로 이어짐
--  · 램프 위의 것(방호벽·난간·손상·풀·차선·폐차)은 새 기울기에 맞춰 내리고 눕힘. 방호벽 첫 토막은 4.5 동쪽으로 (첫 뚫린 곳 x 499..510 은 길이 되어 없어짐)
--  · 횡단보도(x 477) 는 입구를 가로막아 동쪽으로 40 옮김 (x 517, 새 보도 코 앞)
--  · 폐차 113·O65·O70 은 오르는 차로로 비켜 세움 → 내려오는 차로로 차가 지나감
-- 건드린 것은 모두 ServerStorage.Town2_RampEntryStash 에 기록. 새 조각은 Workspace.Town2_RampEntry.
-- _G.RN_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사 (0 상태에서 불러도 됨 → 전/후 비교)
-- 순서: town2_east_ramp · town2_retaining_walls · town2_road_corners · town2_overpass_wrecks/place 를 다시 돌리려면 먼저 RN 0, 끝나고 RN 1.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.RN_STAGE or 1
local SS, WS = game:GetService("ServerStorage"), workspace
local V2, V3 = Vector2.new, Vector3.new
local ROAD, OR = WS.Town2_Blockout["길"], WS.Town2_Blockout["오르내림"]
local PROPS, ER = WS.Town2_Props, WS.Town2_EastRamp
local OP7 = PROPS.Overpass7
local RC = WS.Town2_RoadCorners.Road
local OUT_NAME, STASH_NAME = "Town2_RampEntry", "Town2_RampEntryStash"
local OUT = {}
local function log(s) table.insert(OUT, s) end
local function clean(s)
	while true do
		local n, p = utf8.len(s)
		if n then return s end
		s = s:sub(1, p - 1) .. "?" .. s:sub(p + 1)
	end
end

local X0, X1, ZN, ZS = 472, 760, -1497.3, -1468
local XK = 520.65                       -- 새 램프 시작 (차선 이음매)
local G0 = 0.6
local S1 = 24 / (X1 - XK)
local T0, T1 = math.atan(1 / 12), math.atan(S1)
local DT = T1 - T0
local function oy(x) return G0 + (math.clamp(x, X0, X1) - X0) / 12 end
local function ny(x) return G0 + (math.clamp(x, XK, X1) - XK) * S1 end
local YW, YC = 1.1, 1.2                 -- 보도·연석 윗면
local BSH = 4.5                         -- 방호벽 첫 토막을 동쪽으로

-- ── 보관 ──
local function sub(name)
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then s = Instance.new("Folder"); s.Name = STASH_NAME; s.Parent = SS end
	local f = s:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = s end
	return f
end
local done = {}
local function rec(o)                   -- 자리·크기 기록
	if done[o] then return end
	done[o] = true
	local v = Instance.new("ObjectValue"); v.Name = "m"; v.Value = o
	if o:IsA("BasePart") then v:SetAttribute("CF", o.CFrame); v:SetAttribute("Size", o.Size) else v:SetAttribute("Pivot", o:GetPivot()) end
	v.Parent = sub("Moved")
end
local nStash = 0
local function stash(o)
	local v = Instance.new("ObjectValue"); v.Name = "o"; v.Value = o.Parent
	v.Parent = sub("Objects"); o.Parent = v; nStash += 1
end
local function undo()
	local f = WS:FindFirstChild(OUT_NAME); if f then f:Destroy() end
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then return end
	local a, b = 0, 0
	if s:FindFirstChild("Objects") then
		for _, v in s.Objects:GetChildren() do
			for _, o in v:GetChildren() do if v.Value then o.Parent = v.Value; a += 1 end end
		end
	end
	if s:FindFirstChild("Moved") then
		for _, v in s.Moved:GetChildren() do
			local o = v.Value
			if o then
				if o:IsA("BasePart") then o.Size = v:GetAttribute("Size"); o.CFrame = v:GetAttribute("CF") else o:PivotTo(v:GetAttribute("Pivot")) end
				b += 1
			end
		end
	end
	s:Destroy()
	log(string.format("되돌림: 꺼냄 %d, 제자리 %d", a, b))
end

-- ── 도형 (town2_road_corners.lua 와 같음) ──
local function copyLook(d, t)
	d.Anchored = true; d.Material = t.Material; d.MaterialVariant = t.MaterialVariant; d.Color = t.Color
	d.CanCollide = true; d.CastShadow = t.CastShadow
	d.TopSurface = Enum.SurfaceType.Smooth; d.BottomSurface = Enum.SurfaceType.Smooth
end
local function box(t, name, x0, x1, y0, y1, z0, z1, par)
	local p = Instance.new("Part"); copyLook(p, t); p.Name = name
	p.Size = V3(x1 - x0, y1 - y0, z1 - z0); p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); p.Parent = par
	return p
end
local function tri(t, name, a2, b2, c2, y0, y1, par)
	local ym, th = (y0 + y1) / 2, y1 - y0
	local a, b, c = V3(a2.X, ym, a2.Y), V3(b2.X, ym, b2.Y), V3(c2.X, ym, c2.Y)
	local ab, ac, bc = b - a, c - a, c - b
	if ac:Cross(ab).Magnitude < 0.02 then return end
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then c, a = a, c elseif acd > bcd and acd > abd then a, b = b, a end
	ab, ac, bc = b - a, c - a, c - b
	local right = ac:Cross(ab).Unit; local up = bc:Cross(right).Unit; local back = bc.Unit
	local h = math.abs(ab:Dot(up))
	for _, e in { { math.abs(ab:Dot(back)), (a + b) / 2, right, back }, { math.abs(ac:Dot(back)), (a + c) / 2, -right, -back } } do
		if e[1] > 0.01 then
			local w = Instance.new("WedgePart"); copyLook(w, t); w.Name = name
			w.Size = V3(th, h, e[1]); w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4]); w.Parent = par
		end
	end
end
local function strip(t, name, P, Q, y0, y1, par)
	for i = 1, #P - 1 do
		tri(t, name, P[i], P[i + 1], Q[i + 1], y0, y1, par)
		tri(t, name, P[i], Q[i + 1], Q[i], y0, y1, par)
	end
end

-- ── 곡선 ──
local function ell(cx, cz, a, b, t0, t1, n)     -- 각 (도) t: (cx + a cos, cz + b sin)
	local t = {}
	for i = 0, n do local q = math.rad(t0 + (t1 - t0) * i / n); table.insert(t, V2(cx + a * math.cos(q), cz + b * math.sin(q))) end
	return t
end
-- 바깥(벽 모서리) 연석의 길 쪽 면: (472,−1464) → (508,−1497.3)
local OUTC = { 508, -1464 }
local FACE = ell(OUTC[1], OUTC[2], 36, 33.3, 180, 270, 16)
-- 새 보도 코: (521,−1468.9) → 끝 x 509 → (521,−1452)
local NC = V2(521, -1460.45)
local NOSE = ell(NC.X, NC.Y, 12, 8.45, 270, 90, 16)

local function partsOf(u)
	if u:IsA("BasePart") then return { u } end
	local t = {}; for _, p in u:GetDescendants() do if p:IsA("BasePart") then table.insert(t, p) end end
	return t
end
local function halfX(p)
	local c, s = p.CFrame, p.Size / 2
	return math.abs(c.XVector.X) * s.X + math.abs(c.YVector.X) * s.Y + math.abs(c.ZVector.X) * s.Z
end
-- 옛 기울기 위의 것을 새 길 면으로 (gx = 기준 x, sx = x 로 더 옮길 값)
local function shear(u, gx, sx)
	rec(u)
	local pv = u:GetPivot()
	gx = gx or pv.X
	local nx = gx + (sx or 0)
	local d = nx < XK and -T0 or DT
	local base, to = V3(gx, oy(gx), 0), V3(nx, ny(nx), 0)
	u:PivotTo(CFrame.new(to) * CFrame.Angles(0, 0, d) * CFrame.new(-base) * pv)
end

local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local fR, fP, fW = Instance.new("Folder"), Instance.new("Folder"), Instance.new("Folder")
	fR.Name, fP.Name, fW.Name = "Road", "RoadPaint", "Wall"
	fR.Parent, fP.Parent, fW.Parent = root, root, root
	root.Parent = WS
	local PAVE, APRON = OR["동쪽 램프 포장"], ROAD["램프 입구 차도"]
	local walk, curb = ROAD["북쪽 길 보도"], ROAD["북쪽 길 연석"]

	-- (가) 노면: 평지 + 새 기울기 포장 + 몸체
	rec(PAVE)
	local L = (X1 - XK) / math.cos(T1)
	PAVE.Size = V3(L, 0.6, ZS - ZN)
	PAVE.CFrame = CFrame.new((XK + X1) / 2, (G0 + 24.6) / 2, (ZN + ZS) / 2) * CFrame.Angles(0, 0, T1) * CFrame.new(0, -0.3, 0)
	box(APRON, "램프 앞 평지", X0, XK + 1, 0.5, G0 - 0.002, ZN, ZS, fR)
	rec(APRON)
	APRON.Size = V3(54, 0.1, 16); APRON.CFrame = CFrame.new(X0 + 27, 0.55, -1460)
	local body = ER["구조"]["램프 몸체"]
	rec(body)
	local bx = XK + 0.53 / S1
	local bh = (X1 - bx) * S1
	body.Size = V3(ZS - 0.4 - ZN - 0.02, bh, X1 - bx - 0.02)
	body.CFrame = CFrame.fromMatrix(V3((bx + X1) / 2, 0.51 + bh / 2 - 0.02, (ZS - 0.4 + ZN) / 2), V3(0, 0, -1), V3(0, 1, 0), V3(1, 0, 0))
	for _, p in ER["구조"]:GetChildren() do if p.Name == "입구 이음" or p.Name == "입구 마감벽" then stash(p) end end

	-- (나) 보도: 옛 모서리 F2 치우고 새 코, 바깥 벽 모서리 곡선 보도
	for _, p in RC:GetChildren() do if p.Name:find("램프 입구 F2", 1, true) then stash(p) end end
	for _, p in ROAD:GetChildren() do
		if p.Name == "북쪽 길 보도" and math.abs(p.Position.X - 518) < 0.2 and math.abs(p.Position.Z + 1466) < 0.2 then stash(p) end
	end
	local function inner(t, c, w)        -- 가운데 쪽으로 w 들인 점
		local o = {}
		for i, p in t do
			local a, b = t[math.max(1, i - 1)], t[math.min(#t, i + 1)]
			local tg = (b - a).Unit; local n = V2(-tg.Y, tg.X)
			if n:Dot(c - p) < 0 then n = -n end
			o[i] = p + n * w
		end
		return o
	end
	local nIn = inner(NOSE, V2(530, NC.Y), 1)
	nIn[1], nIn[#nIn] = V2(521, -1467.9), V2(521, -1453)
	strip(curb, "램프 코 연석", NOSE, nIn, 0.5, YC, fR)
	for i = 1, #nIn - 1 do tri(walk, "램프 코 보도", NC, nIn[i], nIn[i + 1], 0.5, YW, fR) end
	box(walk, "램프 코 보도", 521, 524, 0.5, YW, -1467.9, -1453, fR)
	box(curb, "램프 코 연석", 521, 524, 0.5, YC, -1453, -1452, fR)
	box(curb, "램프 코 연석", 521, 522.4, 0.5, YC, -1468.9, -1467.9, fR)
	local CN = V2(X0, ZN)
	local fo = inner(FACE, V2(OUTC[1], OUTC[2]), -1)
	for i, p in fo do fo[i] = V2(math.max(X0, p.X), math.max(ZN, p.Y)) end
	strip(curb, "벽 모서리 연석", FACE, fo, 0.5, YC, fR)
	for i = 1, #fo - 1 do tri(walk, "벽 모서리 보도", CN, fo[i], fo[i + 1], 0.5, YW, fR) end

	-- (다) 남쪽 방호벽·난간·보·잔해
	local nSh = 0
	local function erMove(p)
		local x, z, h = p.Position.X, p.Position.Z, p.Position.Y - oy(p.Position.X)
		if x > X1 - 0.5 then return end
		if x < 517.5 then stash(p); return end
		if x < 527 and z < -1466 and h > -2 then shear(p, x, BSH) else shear(p) end
		nSh += 1
	end
	for _, p in ER["방호벽"]:GetChildren() do erMove(p) end
	for _, p in ER["난간"]:GetChildren() do if p.Position.Z > -1470 then erMove(p) end end
	for _, p in ER["남쪽 옹벽"]:GetChildren() do
		local x = p.Position.X
		if p.Name == "보 깨짐" and x < X1 - 0.5 then if x < 530.6 then stash(p) else shear(p); nSh += 1 end
		elseif p.Name == "가장자리 보" and x < X1 - 0.5 then
			if x < 510 then stash(p)
			elseif x < 530 then                    -- 첫 토막: 방호벽 밑 x 522.4..530.6
				shear(p, x)
				p.Size = V3((530.6 - 522.4) / math.cos(T1), p.Size.Y, p.Size.Z)
				local xm = (522.4 + 530.6) / 2
				p.CFrame = CFrame.new(xm, ny(xm), p.Position.Z) * CFrame.Angles(0, 0, T1) * CFrame.new(0, -0.75, 0)
			else shear(p); nSh += 1 end
		end
	end
	for _, p in ER["잔해"]:GetChildren() do
		local x, z = p.Position.X, p.Position.Z
		if x < X1 - 0.5 then
			local h = p.Position.Y - oy(x)
			if p.Name == "철근" then
				if z > -1470 and h > 0.1 then erMove(p)                                   -- 뚫린 곳
				elseif z > -1470 and (x < 526 or (x > 550 and x < 558)) then stash(p) end   -- 메우는 판의 철근
			elseif z < -1467.6 and h > -1 then
				if z > -1474 and x < 522 then stash(p)
				else
					shear(p); nSh += 1
					local e = x < OUTC[1] + 3 and math.sqrt((math.min(0, x - OUTC[1]) / 36) ^ 2 + ((z - OUTC[2]) / 33.3) ^ 2) or 0
					if e > 1.06 then p.CFrame += V3(0, YW - G0, 0) elseif e > (p.Size.X > 1.8 and 0.9 or 0.96) then stash(p) end
				end
			elseif z >= -1467.6 and x < 524 then stash(p) end                              -- 없어진 뚫린 곳 밑 토막
		end
	end

	-- (라) 남쪽 옹벽 판: 윗면을 새 길에 맞춰 낮춤. 북쪽 옹벽: 드러난 밑단 판 채움
	local nPan = 0
	local function retop(p, top)
		local y1 = p.Position.Y + p.Size.Y / 2
		if y1 <= top + 0.005 then return end
		local y0 = p.Position.Y - p.Size.Y / 2
		if top - y0 < 0.3 then stash(p); return end
		rec(p); p.Size = V3(p.Size.X, top - y0, p.Size.Z); p.CFrame = CFrame.new(p.Position.X, (top + y0) / 2, p.Position.Z); nPan += 1
	end
	local function ptop(x) local k = math.floor((x - 494) / 8); return ny(494 + 8 * k) - 0.72 end
	local fill
	for _, p in ER["남쪽 옹벽"]:GetChildren() do
		local x = p.Position.X
		if x < X1 - 0.5 then
			if p.Name == "판 깨짐" and x > 550 and x < 558 then stash(p)
			elseif p.Name == "판" or p.Name == "판 깨짐" then
				if p.Name == "판" and x > 550 and x < 558 then
					if fill then stash(p); continue end
					fill = true
					rec(p); p.Size = V3(7.84, p.Size.Y, p.Size.Z); p.CFrame = CFrame.new(554, p.Position.Y, p.Position.Z)
				end
				retop(p, ptop(x))
			elseif p.Name == "물구멍" then
				if p.Position.Y > ny(x) - 1.9 then stash(p) end
			end
		end
	end
	local src, nLow = nil, 0
	for _, p in ER["북쪽 옹벽"]:GetChildren() do if p.Name == "판" and p.Size.X > 7.5 and p.Position.Y < 8 and p.Position.X > 560 then src = src or p end end
	for k = 0, 35 do
		local a, b = X0 + 8 * k, X0 + 8 * k + 8
		if oy(a) - 0.6 >= 12.93 and ny(a) - 0.6 < 13.07 then
			local q = src:Clone(); local y0 = ny(a) - 1.2
			q.Size = V3(7.84, 13.07 - 0.07 - y0, src.Size.Z); q.CFrame = CFrame.new((a + b) / 2, (13.0 + y0) / 2, src.Position.Z); q.Parent = fW; nLow += 1
		end
	end

	-- (마) 얼룩
	local ST = ER["얼룩"]
	for _, p in ST:GetChildren() do
		local x, z = p.Position.X, p.Position.Z
		if x < X1 - 0.5 then
			if p.Name == "바닥 때" and z < -1490 then
				shear(p)
				if x < 507 then p.CFrame += V3(0, YW - G0, 0) end
			elseif p.Name == "바닥 때" then
				local yb = p.Position.Y - p.Size.Y / 2
				local h = math.min(p.Size.Y, ny(x - 1) - 1.55 - yb)
				if x < 530 or h < 0.4 then stash(p)
				elseif h < p.Size.Y - 0.01 then
					local q = p:Clone(); q.Size = V3(p.Size.X, h, p.Size.Z); q.CFrame = CFrame.new(x, yb + h / 2, z)
					local t = q:FindFirstChildWhichIsA("Texture"); if t then t.OffsetStudsV += p.Size.Y - h end
					q.Parent = fW; stash(p)
				end
			elseif z > -1470 and (p.Position.Y + p.Size.Y / 2 > ny(x) - 1.6 or (x > 549.5 and x < 558.5)) then stash(p) end
		end
	end

	-- (바) 램프 위 꾸밈 (Overpass7) · 풀
	local nDec = 0
	local function deco(u, flatOnly)
		local ps = partsOf(u); if #ps == 0 then return end
		local a, b, z, y = 1e9, -1e9, 0, 0
		for _, p in ps do a = math.min(a, p.Position.X - halfX(p)); b = math.max(b, p.Position.X + halfX(p)); z += p.Position.Z / #ps; y += p.Position.Y / #ps end
		local x = (a + b) / 2
		if x < X0 - 1 or x > X1 + 0.5 or z < -1499 or z > -1466 or math.abs(y - oy(x)) > 2 then return end
		local sx = 0                               -- 꺾이는 줄에 걸치면 한쪽으로
		if a < XK and b > XK then sx = x < XK and XK - b - 0.05 or XK - a + 0.05 end
		shear(u, x, sx); nDec += 1
		-- 벽 모서리 새 보도 위면 올리고, 연석에 걸치면 치움
		local e = math.sqrt(((x + sx - OUTC[1]) / 36) ^ 2 + ((z - OUTC[2]) / 33.3) ^ 2)
		if x + sx < OUTC[1] and z < OUTC[2] then
			local em = e                          -- 손상 자국: 새 연석·보도에 조금이라도 걸치면 치움
			if u.Name:find("RD_") then
				for _, p in partsOf(u) do for _, c in { -0.5, 0.5 } do for _, d in { -0.5, 0.5 } do
					local w = p.CFrame * V3(p.Size.X * c, 0, p.Size.Z * d)
					if w.X < OUTC[1] and w.Z < OUTC[2] then em = math.max(em, math.sqrt(((w.X - OUTC[1]) / 36) ^ 2 + ((w.Z - OUTC[2]) / 33.3) ^ 2)) end
				end end end
			end
			if u.Name:find("RD_") then if em > 0.99 then stash(u) end
			elseif e > 1.07 then u:PivotTo(u:GetPivot() + V3(0, YW - G0, 0)) elseif e > 0.96 then stash(u) end
		end
	end
	for _, f in OP7:GetChildren() do if f.Name ~= "RoadPaint" then for _, u in f:GetChildren() do deco(u) end end end
	for _, f in ER["풀·차선"]:GetChildren() do
		if f.Name:find("RG_Tuft") then
			local x, z = f:GetPivot().X, f:GetPivot().Z
			if x < 530 and z > -1474 then stash(f) else deco(f) end
		end
	end

	-- (사) 차선
	local tw, ty = {}, {}
	for _, p in OP7.RoadPaint:GetChildren() do
		if p:IsA("BasePart") and p.Position.X > 470 and p.Position.X < X1 and p.Position.Z < ZS and p.Position.Z > -1500 then
			local yel = math.abs(p.Position.Z + 1483) < 1
			if p.Name:find("Mid") and p.Position.X > 560 then table.insert(yel and ty or tw, p:Clone()) end
			if p.Position.X < XK then stash(p) else shear(p) end
		end
	end
	local nL = 0
	local function line(t, a, b)
		nL += 1
		local q = t[(nL * 5) % #t + 1]:Clone(); local m = (a + b) / 2
		q.Size = V3(q.Size.X, q.Size.Y, (b - a).Magnitude + 0.06)
		q.CFrame = CFrame.lookAt(V3(m.X, G0 + 0.01 + (nL % 2) * 0.002, m.Y), V3(b.X, G0 + 0.01 + (nL % 2) * 0.002, b.Y)); q.Parent = fP
	end
	local function poly(t, P, seg)               -- 길이 seg 씩 다시 나눔
		local len, acc = 0, { 0 }
		for i = 2, #P do len += (P[i] - P[i - 1]).Magnitude; acc[i] = len end
		local function at(s)
			for i = 2, #P do if s <= acc[i] + 1e-6 then return P[i - 1]:Lerp(P[i], (s - acc[i - 1]) / (acc[i] - acc[i - 1])) end end
			return P[#P]
		end
		local n = math.max(1, math.round(len / seg))
		for i = 1, n do line(t, at(len * (i - 1) / n), at(len * i / n)) end
	end
	-- 노란 중앙선: 바깥 연석과 보도 코의 가운데 (x 490.5). 곧은 선 → 원 호 (반지름 22) → 북쪽 길에 직각인 곧은 선
	local CR, CX = 22, 490.5
	for _, o in { -0.35, 0.35 } do
		local c, r = V2(CX + CR, -1483 + CR), CR + o
		line(ty, V2(XK, -1483 - o), V2(c.X, -1483 - o))
		poly(ty, ell(c.X, c.Y, r, r, 270, 180, 60), 2.2)
		line(ty, V2(c.X - r, c.Y), V2(c.X - r, -1453))
	end
	local ow = inner(FACE, V2(OUTC[1], OUTC[2]), 1.1)
	table.insert(ow, V2(XK, -1496.5)); ow[#ow - 1] = V2(508, -1496.5)
	table.remove(ow, 1); table.insert(ow, 1, V2(473.2, -1462))
	poly(tw, ow, 3)                                                                                             -- 바깥 흰 선
	poly(tw, ell(521, -1460, 13.6, 9.5, 270, 90, 48), 2.4)                                                      -- 안쪽 흰 선 (램프 ↔ 북쪽 길)
	-- 정지선은 사용자가 지움 (2026-12-20) → 넣지 않음
	-- 북쪽 길: 입구를 가로막던 흰 선 치움 (x 466..514), 남는 [514..526] 은 521 부터
	-- 노란 선은 입구 앞 (x 478..502) 만 트고, 횡단보도는 새 코 앞으로
	local nCr = 0
	for _, p in PROPS.RoadPaint:GetDescendants() do
		if p:IsA("BasePart") then
			local x, z = p.Position.X, p.Position.Z
			if p.Name:find("RP_Cross") and math.abs(x - 477) < 1 and z > -1453 and z < -1419 then rec(p); p.CFrame += V3(40, 0, 0); nCr += 1
			elseif math.abs(z + 1450.5) < 0.3 and x > 464 and x < 514 then stash(p)
			elseif math.abs(z + 1450.5) < 0.3 and x > 514 and x < 526 then
				local e = x + p.Size.Z / 2
				rec(p); p.Size = V3(p.Size.X, p.Size.Y, e - 521); p.CFrame = p.CFrame.Rotation + V3((e + 521) / 2, p.Position.Y, z)
			elseif math.abs(z + 1436) < 1 and x > 478 and x < 502 then stash(p) end
		end
	end

	-- (아) 새 코 자리 보도 풀
	for _, u in PROPS.SidewalkWeeds7:GetChildren() do
		local pv = u:GetPivot().Position
		if pv.X > 508 and pv.X < 524 and pv.Z < -1452 and pv.Z > -1468 and pv.Y < 3 and ((pv.X - NC.X) / 11) ^ 2 + ((pv.Z - NC.Y) / 7.4) ^ 2 > 1 and pv.X < 521 then stash(u) end
	end

	-- (자) 폐차
	local W, WO = PROPS.Wrecks, PROPS.WrecksOverpass
	for _, m in WO:GetChildren() do
		local pv = m:GetPivot()
		if pv.X > XK and pv.X < X1 and pv.Z < ZS and pv.Z > -1500 and math.abs(pv.Y - oy(pv.X)) < 0.6 and not m.Name:find("^O70") then shear(m) end
	end
	local function seat(m, x, z, yaw)            -- yaw: 앞(−X) 이 동쪽에서 왼쪽(북)으로 돈 각
		rec(m)
		local y = ny(x)
		m:PivotTo(CFrame.new(x, y, z) * CFrame.Angles(0, 0, x > XK and T1 or 0) * CFrame.Angles(0, math.rad(180 + yaw), 0))
	end
	seat(WO["O65_Wreck_Pickup_Burnt_V"], 529, -1476, 3)
	seat(WO["O70_Wreck_Hatch_Rust_Green"], 559, -1476.4, 185)
	seat(W["113_Wreck_Pickup_Crash_Gray"], 501.4, -1452, 84)

	log(string.format("세움: 새 파트 %d, 보관 %d, 새 기울기로 옮긴 램프 조각 %d · 꾸밈 %d, 낮춘 판 %d, 북쪽 밑단 판 %d, 횡단보도 %d줄, 곡선 선 %d",
		#root:GetDescendants() - 3, nStash, nSh, nDec, nPan, nLow, nCr, nL))
end

-- ── 검사 ──
local function check()
	local built = WS:FindFirstChild(OUT_NAME)
	local y = built and ny or oy
	local tilt = built and function(x) return x > XK and T1 or 0 end or function(x) return (x > X0) and T0 or 0 end
	-- 1) 차 상자 11.6×27 이 최소 회전 반지름 R 로 두 쪽 다 돌 수 있나 (고정 구조물만)
	local cars = {}
	for _, f in { PROPS.Wrecks, PROPS.WrecksOverpass } do for _, m in f:GetChildren() do local p = m:GetPivot().Position; if p.X > 420 and p.X < 660 and p.Z < -1400 and p.Z > -1500 then table.insert(cars, m) end end end
	local function solids(withCars)
		local t = {}
		for _, p in WS:GetPartBoundsInBox(CFrame.new(540, 8, -1450), V3(260, 40, 110)) do
			local n = p.Name
			if p.CanCollide and p ~= WS.Terrain and not p:IsDescendantOf(PROPS) and not n:find("차도") and not n:find("포장") and not n:find("몸체") and n ~= "동쪽 램프 밑"
				and n ~= "램프 앞 평지" and n ~= "입구 이음" and p.Parent.Name ~= "잔해" and n ~= "철근" then table.insert(t, p) end
		end
		if withCars then for _, m in cars do table.insert(t, m) end end
		return t
	end
	-- 램프에서 서쪽으로 → 왼쪽 호(각 phi) → 곧게 → 오른쪽 호 → 북쪽 길 서쪽으로. 올라가는 차는 같은 길을 거꾸로.
	local function poses(x0, z0, z2, R, phi, half)
		local D = z2 - z0
		local Ls = half and D - R or (D - 2 * R * (1 - math.cos(phi))) / math.sin(phi)
		if Ls < 0 then return end
		local t, x, z, a = {}, 575, z0, math.pi
		local function go(len, k) local n = math.max(1, math.ceil(len / 3)); local st = len / n
			for _ = 1, n do local m = a + k * st / 2; x += st * math.cos(m); z += st * math.sin(m); a += k * st; table.insert(t, { x, z, a }) end end
		go(575 - x0, 0); go(R * phi, -1 / R); go(Ls, 0)
		if not half then go(R * phi, 1 / R); if x < 432 then return end; go(x - 431, 0) end
		return t
	end
	local function maxR(z0s, z2s, withCars, half)
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include; op.FilterDescendantsInstances = solids(withCars)
		local n = 0
		for R = 40, 12, -2 do
			for _, ph in half and { 90 } or { 90, 75, 60, 45 } do for _, z0 in z0s do for _, z2 in z2s do for x0 = 540, 490, -2 do
				local P = poses(x0, z0, z2, R, math.rad(ph), half)
				if P then
					local ok = true
					for i = #P, 1, -1 do
						local x, z, t = P[i][1], P[i][2], P[i][3]
						local onR = z < -1468
						local cf = CFrame.new(x, onR and y(x) or G0, z) * CFrame.Angles(0, 0, onR and tilt(x) or 0) * CFrame.new(0, 3.2, 0) * CFrame.Angles(0, -t, 0)
						if #WS:GetPartBoundsInBox(cf, V3(27, 6, 11.6), op) > 0 then ok = false break end
					end
					if ok then return R end
					n += 1; if n % 300 == 0 then task.wait() end
				end
			end end end end
		end
		return 0
	end
	log(string.format("차 (11.6×27) 가 돌 수 있는 최대 반지름 (폐차 빼고): 올라감 %d / 내려옴 %d", maxR({ -1477, -1475.5 }, { -1433, -1429, -1426 }), maxR({ -1490, -1488 }, { -1445, -1442, -1439 })))
	log("폐차 있을 때 내려와 북쪽 길까지: " .. maxR({ -1490.5, -1489.5, -1488.5 }, { -1446 }, true, true))
	-- 2) 길찾기
	local PFS = game:GetService("PathfindingService")
	local function path(a, b) local p = PFS:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false }); p:ComputeAsync(a, b); return p.Status.Name, #p:GetWaypoints() end
	local up = V3(700, y(700) + 1, -1490)
	log("길찾기 북쪽 길→램프 " .. table.concat({ path(V3(470, 2, -1430), up) }, " ") .. " / 램프→북쪽 길 " .. table.concat({ path(up, V3(600, 2, -1436)) }, " ") .. " / 벽 모서리 보도 " .. table.concat({ path(V3(466, 2, -1458), V3(477, 2, -1492)) }, " "))
	if not built then return end
	-- 3) 겹침·뜸 (꾸밈 CanQuery 잠깐 켬)
	local tmp = {}
	for _, p in PROPS:GetDescendants() do if p:IsA("BasePart") and not p.CanQuery and p.Position.X > 460 and p.Position.X < 770 and p.Position.Z < -1415 and p.Position.Z > -1505 then p.CanQuery = true; table.insert(tmp, p) end end
	local ok, err = pcall(function()
		local mv = {}
		for _, v in SS[STASH_NAME].Moved:GetChildren() do if v.Value and v.Value:IsDescendantOf(WS) then for _, p in partsOf(v.Value) do mv[p] = true end end end
		for _, p in built:GetDescendants() do if p:IsA("BasePart") then mv[p] = true end end
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
		local surf = { OR["동쪽 램프 포장"], OR["동쪽 램프 밑"], ER["구조"]["램프 몸체"], ER["얼룩"], WS.Terrain }
		local cnt, n = {}, 0
		local function soft(p) return p:FindFirstAncestor("RoadPaint") or p:FindFirstAncestor("Nature10") or p.Name:find("^RG_") or p.Name == "바닥 때" or p.Name == "녹물" or p.Name == "철근" or (p.Parent.Parent and p.Parent.Parent.Name:find("RoadDamage")) or p.Parent.Name:find("RoadDamage") or p:FindFirstAncestor("Puddles11") end
		for p in mv do
			if not soft(p) and not table.find(surf, p) then
				op.FilterDescendantsInstances = table.move(surf, 1, #surf, 2, { p })
				for _, h in WS:GetPartsInPart(p, op) do
					if not soft(h) and not (h.Parent == p.Parent) and not (h:IsDescendantOf(ER) and p:IsDescendantOf(ER)) and not (h:FindFirstAncestorWhichIsA("Model") and h:FindFirstAncestorWhichIsA("Model") == p:FindFirstAncestorWhichIsA("Model")) then
						n += 1; local k = p.Name .. "×" .. h.Name .. string.format("@%d", math.round(p.Position.X / 10) * 10); cnt[k] = (cnt[k] or 0) + 1
					end
				end
			end
		end
		local l = {}; for k, c in cnt do table.insert(l, k .. " " .. c) end; table.sort(l)
		log("겹침 " .. n .. ": " .. table.concat(l, ", ", 1, math.min(#l, 40)))
		-- 뜸: 선·손상·풀·폐차 밑 ↔ 길 면
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { OR["동쪽 램프 포장"], built.Road, ROAD }
		local bad, worst = {}, 0
		for p in mv do
			local paint = p:FindFirstAncestor("RoadPaint")
			if paint or p:FindFirstAncestor("RoadDamage") or p:FindFirstAncestor("RoadDamage2") or p:FindFirstAncestor("RoadDamage4") then
				for _, s in { -0.48, 0, 0.48 } do
					local w = p.CFrame * V3(0, 0, p.Size.Z * s)
					local h = WS:Raycast(w + V3(0, 3, 0), V3(0, -8, 0), rp)
					local g = h and w.Y - h.Position.Y or 99
					if g > 0.15 or g < -0.04 then table.insert(bad, string.format("%s(%.0f,%.0f) %.2f", p.Name, w.X, w.Z, g)) end
				end
			end
		end
		log("선·손상 뜸/묻힘 " .. #bad .. ": " .. table.concat(bad, ", ", 1, math.min(#bad, 12)))
		local cs = {}
		for _, m in cars do
			local pv = m:GetPivot()
			if pv.X > 470 and pv.Z < -1440 then
				local lo, hi = 1e9, -1e9
				for _, x in { -8, 8 } do for _, z in { -4.5, 4.5 } do local w = (pv * CFrame.new(x, 0, z)).Position; local h = WS:Raycast(w + V3(0, 4, 0), V3(0, -12, 0), rp); local g = h and w.Y - h.Position.Y or 99; lo = math.min(lo, g); hi = math.max(hi, g) end end
				table.insert(cs, string.format("%s %.2f..%.2f", m.Name:sub(1, 3), lo, hi))
			end
		end
		log("폐차 바퀴 밑 틈: " .. table.concat(cs, ", "))
	end)
	for _, p in tmp do p.CanQuery = false end
	if not ok then log("!! " .. tostring(err)) end
end

if STAGE == 0 then undo()
elseif STAGE == 1 then undo(); build(); game:GetService("ChangeHistoryService"):SetWaypoint("Town2 ramp entry")
else check() end
return clean(table.concat(OUT, "\n"))
