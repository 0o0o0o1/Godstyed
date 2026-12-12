-- Town2 ⑦-7: 서쪽 길(x -440) 북쪽 끝을 북쪽 길에 ㄱ자 굽은 길로 잇기 (2026-12-12)
-- 단계: _G.WN_STAGE = 1 (차도·보도·연석·소품) → 2 (차선) → 3 (검사). 한 번만 돌릴 것 (1·2 는 다시 돌리면 두 번 늘어남).
-- 지운 것은 ServerStorage.Town2_JunctionWN_Removed 로 옮김 (원래 부모 경로 = 속성 WN_From).
-- 모퉁이: 안쪽 중심 (-416,-1412) 연석 반지름 7..8 / 바깥 중심 (-436,-1432) 연석 반지름 20..21.
local STAGE = _G.WN_STAGE or 1
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local G = workspace.Town2_Blockout["길"]
local P = workspace.Town2_Props
local BIN = SS:FindFirstChild("Town2_JunctionWN_Removed") or Instance.new("Folder")
BIN.Name = "Town2_JunctionWN_Removed"; BIN.Parent = SS
local NEW = G:FindFirstChild("JunctionWN") or Instance.new("Folder")
NEW.Name = "JunctionWN"; NEW.Parent = G
local log = {}
local function L(s) table.insert(log, s) end

local function remove(inst)
	inst:SetAttribute("WN_From", inst.Parent:GetFullName())
	inst.Parent = BIN
end
local function backup(orig)       -- 크기만 바꾸는 파트: 원래 모양 사본을 보관
	local c = orig:Clone()
	c:SetAttribute("WN_From", orig.Parent:GetFullName()); c:SetAttribute("WN_Backup", true)
	c.Parent = BIN
end
local function findPart(parent, name, x, z)
	for _, p in parent:GetChildren() do
		if p:IsA("BasePart") and p.Name == name and math.abs(p.Position.X - x) < 0.1 and math.abs(p.Position.Z - z) < 0.1 then return p end
	end
	error("못 찾음 " .. name .. " " .. x .. "," .. z)
end
local function setBox(p, x0, x1, z0, z1)
	p.Size = Vector3.new(x1 - x0, p.Size.Y, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, p.Position.Y, (z0 + z1) / 2)
end
local function arcCurb(tpl, cx, cz, rm, n)
	local d = math.rad(90 / n)
	for i = 0, n - 1 do
		local th = math.rad(180) + (i + 0.5) * d
		local pos = Vector3.new(cx + rm * math.cos(th), tpl.Position.Y, cz + rm * math.sin(th))
		local t = Vector3.new(-math.sin(th), 0, math.cos(th))
		local c = tpl:Clone()
		c.Size = Vector3.new(2 * (rm + 0.5) * math.tan(d / 2) + 0.03, tpl.Size.Y, 1)
		c.CFrame = CFrame.fromMatrix(pos, t, Vector3.yAxis)
		c.Parent = NEW
	end
end

if STAGE == 1 then
	CHS:SetWaypoint("WN 전")
	local keep = {}
	-- 1) 차도
	local wr = findPart(G, "서쪽 길 x -440 차도_0", -440, -1092)
	backup(wr); wr.Size += Vector3.new(0, 0, 16); wr.Position += Vector3.new(0, 0, -8)      -- -1404 → -1420
	local nr = findPart(G, "북쪽 길 차도_0", 164, -1436)
	backup(nr); setBox(nr, -456, 1800, -1452, -1420)                                     -- 서쪽 토막 x -472..-456 잘라냄
	-- 2) 보도
	local ss = findPart(G, "북쪽 길 보도", -248, -1411.5)
	local spTpl = ss:Clone()
	backup(ss); setBox(ss, -416, -24, -1419, -1404)
	local a = spTpl:Clone(); a.Name = "북쪽 길 보도"; setBox(a, -472, -457, -1453, -1404); a.Parent = NEW   -- 서쪽 보도 북쪽으로 늘림
	local b = spTpl:Clone(); setBox(b, -423, -416, -1412, -1404); b.Parent = NEW                             -- 안쪽 모퉁이 위 조각
	-- 안쪽 1/4 원판 (반지름 7)
	local box = spTpl:Clone(); setBox(box, -423, -416, -1419, -1412)
	local cyl = Instance.new("Part"); cyl.Shape = Enum.PartType.Cylinder; cyl.Anchored = true
	cyl.Size = Vector3.new(4, 14, 14); cyl.CFrame = CFrame.new(-416, box.Position.Y, -1412) * CFrame.Angles(0, 0, math.pi / 2)
	box.Parent = workspace; cyl.Parent = workspace
	local inner = box:IntersectAsync({ cyl }, Enum.CollisionFidelity.PreciseConvexDecomposition, Enum.RenderFidelity.Precise)
	-- 바깥 모퉁이 채움 (21×21 − 반지름 21 원)
	local box2 = spTpl:Clone(); setBox(box2, -457, -436, -1453, -1432)
	local cyl2 = cyl:Clone(); cyl2.Size = Vector3.new(4, 42, 42); cyl2.CFrame = CFrame.new(-436, box2.Position.Y, -1432) * CFrame.Angles(0, 0, math.pi / 2)
	box2.Parent = workspace; cyl2.Parent = workspace
	local outer = box2:SubtractAsync({ cyl2 }, Enum.CollisionFidelity.PreciseConvexDecomposition, Enum.RenderFidelity.Precise)
	for _, u in { inner, outer } do
		u.UsePartColor = true; u.Color = spTpl.Color; u.Material = spTpl.Material; u.MaterialVariant = spTpl.MaterialVariant
		u.Anchored = true; u.Name = "북쪽 길 보도"; u.Parent = NEW
	end
	box:Destroy(); cyl:Destroy(); box2:Destroy(); cyl2:Destroy()
	-- 3) 연석
	for _, q in { { "북쪽 길 연석", -440, -1404.5 }, { "북쪽 길 연석", -460.59, -1419.5 }, { "북쪽 길 연석", -467, -1452.5 }, { "북쪽 길 연석", -451.16, -1452.5 } } do
		remove(findPart(G, q[1], q[2], q[3]))
	end
	local c1 = findPart(G, "북쪽 길 연석", -376.25, -1419.5); backup(c1)
	setBox(c1, -416, c1.Position.X + c1.Size.X / 2, -1420, -1419)
	local c2 = findPart(G, "북쪽 길 연석", -420.97, -1452.5); backup(c2)
	setBox(c2, -436, c2.Position.X + c2.Size.X / 2, -1453, -1452)
	local cw = findPart(G, "서쪽 길 x -440 연석", -423.5, -1401.13)
	local e1 = cw:Clone(); setBox(e1, -424, -423, -1412, -1404); e1.Parent = NEW
	local e2 = cw:Clone(); setBox(e2, -457, -456, -1432, -1404); e2.Parent = NEW
	arcCurb(cw, -416, -1412, 7.5, 8)
	arcCurb(cw, -436, -1432, 20.5, 18)
	-- 4) 소품: 이름으로 지울 것
	local cd = P.CurbDamage8
	for _, m in cd:GetChildren() do
		if m.Name:match("^0169_") or m.Name:match("^0030_") or m.Name:match("^0031_") then remove(m) end
	end
	-- 표면 검사로 지울 것 (새 모양 기준: 길 소품이 보도·연석 위/밑, 보도 소품이 차도 위)
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { G }
	local function topAt(x, z)
		local r = workspace:Raycast(Vector3.new(x, 6, z), Vector3.new(0, -12, 0), rp)
		return r and r.Position.Y or -99
	end
	local ROADF = { RoadDamage = true, RoadDamage2 = true, RoadDamage4 = true, Puddles11 = true, Debris = true }
	local SIDEF = { SidewalkDamage5 = true, SidewalkWeeds7 = true }
	local nRm = {}
	for fname in pairs(ROADF) do nRm[fname] = 0 end
	for fname in pairs(SIDEF) do nRm[fname] = 0 end
	for fname in pairs(nRm) do
		local f = P:FindFirstChild(fname)
		if not f then continue end
		for _, m in f:GetChildren() do
			local cf, sz
			if m:IsA("Model") then cf, sz = m:GetBoundingBox() elseif m:IsA("BasePart") then cf, sz = m.CFrame, m.Size else continue end
			local c = cf.Position
			if c.X < -476 or c.X > -404 or c.Z < -1470 or c.Z > -1400 then continue end
			local bad = false
			for _, o in { { 0, 0 }, { 0.45, 0.45 }, { -0.45, 0.45 }, { 0.45, -0.45 }, { -0.45, -0.45 } } do
				local w = cf * Vector3.new(sz.X * o[1], 0, sz.Z * o[2])
				local y = topAt(w.X, w.Z)
				if ROADF[fname] and y > 0.8 then bad = true end
				if SIDEF[fname] and y < 0.8 then bad = true end
			end
			if bad then remove(m); nRm[fname] += 1 end
		end
	end
	for k, v in nRm do L(k .. " 지움 " .. v) end
	-- 5) 가로등 (-453.7,-1420.1) → 바깥 모퉁이 가운데 (225°) 보도로
	for _, m in P.StreetFurniture:GetChildren() do
		local cf = m:IsA("Model") and m:GetBoundingBox()
		if cf and math.abs(cf.Position.X + 453.7) < 0.3 and math.abs(cf.Position.Z + 1420.1) < 0.3 then
			local pv = m:GetPivot()
			local o = pv.Position.Z + 1419.5                      -- 연석 가운데에서 바깥(+z) 거리
			local th = math.rad(225)
			local r = 20.5 + o
			local np = Vector3.new(-436 + r * math.cos(th), pv.Position.Y, -1432 + r * math.sin(th))
			local rot = CFrame.Angles(0, math.rad(-45), 0)         -- 길 쪽 방향 (0,-1) → (+.707,+.707): y축 -45° 회전... 아래에서 검증
			local nd = (rot * pv.Rotation)
			-- 검증: 옛 길쪽(0,0,-1)을 rot 하면 안쪽(중심 방향)이어야 함
			local v = rot:VectorToWorldSpace(Vector3.new(0, 0, -1))
			local want = Vector3.new(0.7071, 0, 0.7071)
			if v:Dot(want) < 0.99 then rot = CFrame.Angles(0, math.rad(-135), 0); nd = rot * pv.Rotation; v = rot:VectorToWorldSpace(Vector3.new(0, 0, -1)) end
			if v:Dot(want) < 0.99 then rot = CFrame.Angles(0, math.rad(135), 0); nd = rot * pv.Rotation end
			m:PivotTo(CFrame.new(np) * nd)
			L(string.format("가로등 옮김 → %.1f,%.1f", np.X, np.Z))
		end
	end
	-- 6) 폐차 129_Hatch → 늘린 서쪽 길 위로
	local hatch = P.Wrecks:FindFirstChild("129_Wreck_Hatch_Crash_Green")
	if hatch then
		local ocf, osz = hatch:GetBoundingBox()
		local opv = hatch:GetPivot()
		local rel = ocf:ToObjectSpace(opv)
		local _, oy = ocf:ToOrientation()
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include
		op.FilterDescendantsInstances = { P.Wrecks, P.StreetFurniture, P.CurbDamage8 }
		local done
		for _, z in { -1410, -1406, -1414, -1402, -1398 } do
			for _, x in { -447, -448.5, -445.5 } do
				for _, yaw in { 75, 105, 65, 115 } do
					local ncf = CFrame.new(x, ocf.Position.Y, z) * CFrame.Angles(0, math.rad(yaw) - oy, 0) * ocf.Rotation
					local ok = true
					for _, hit in workspace:GetPartBoundsInBox(ncf, osz * 0.97, op) do
						if not hit:IsDescendantOf(hatch) then ok = false; break end
					end
					if ok then
						for _, o in { { 0.5, 0.5 }, { -0.5, 0.5 }, { 0.5, -0.5 }, { -0.5, -0.5 } } do
							local w = ncf * Vector3.new(osz.X * o[1], 0, osz.Z * o[2])
							if topAt(w.X, w.Z) > 0.8 then ok = false end
						end
					end
					if ok then hatch:PivotTo(ncf * rel); done = string.format("%.1f,%.1f yaw %d", x, z, yaw); break end
				end
				if done then break end
			end
			if done then break end
		end
		L("폐차 Hatch 옮김 " .. tostring(done))
	end
	CHS:SetWaypoint("WN 1단계")
	return table.concat(log, "\n")
end

if STAGE == 2 then
	CHS:SetWaypoint("WN 차선 전")
	local RPF = P.RoadPaint
	local kit = SS.Assets.RoadPaint6
	local K = { Mid = {}, Ring = {} }
	for _, p in kit:GetChildren() do
		local k = p.Name:match("^RP_(%a+%d*)_")
		if K[k] then table.insert(K[k], p) end
	end
	local rng = Random.new(20261212)
	local PW = { Mid = 0.5947, Ring = 0.4956 }
	-- 지울 판: 북쪽 길 선 중 각 곡선 끝 서쪽 / 서쪽 길 EndS
	local lines = {
		{ X = -454.5, Z = -1450.5, cx = -436, cz = -1432, r = 18.5, E = -412.8, wid = 0.5947 },
		{ X = -440.7, Z = -1436.7, cx = -426, cz = -1422, r = 14.7, E = -412.8, wid = 0.4758 },
		{ X = -439.3, Z = -1435.3, cx = -426, cz = -1422, r = 13.3, E = -412.8, wid = 0.4758 },
		{ X = -425.5, Z = -1421.5, cx = -416, cz = -1412, r = 9.5, E = -401.0, wid = 0.5947 },
	}
	local nDel = 0
	for _, p in RPF:GetDescendants() do
		if not p:IsA("BasePart") then continue end
		local c = p.Position
		for _, ln in lines do
			if math.abs(c.Z - ln.Z) < 0.05 and c.X < ln.E and c.X > -480 then
				ln.tint = ln.tint or p:FindFirstChildOfClass("SurfaceAppearance").Color; ln.vn = ln.vn or p.CFrame.LookVector
				remove(p); nDel += 1; break
			elseif math.abs(c.X - ln.X) < 0.05 and c.Z < -1391.9 and c.Z > -1410 then
				ln.tint = p:FindFirstChildOfClass("SurfaceAppearance").Color; ln.vw = p.CFrame.LookVector
				remove(p); nDel += 1; break
			end
		end
	end
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { G }
	local out = Instance.new("Folder"); out.Name = "c_WN"
	local made, last = 0, {}
	local function pick(kind)
		local t, p = K[kind], nil
		for _ = 1, 4 do p = t[rng:NextInteger(1, #t)]; if p ~= last[kind] then break end end
		last[kind] = p; return p
	end
	local function tile(kind, a, b, ln, dirSign)
		local mid = (a + b) / 2
		local len = (b - a).Magnitude
		local r = workspace:Raycast(Vector3.new(mid.X, 5, mid.Z), Vector3.new(0, -10, 0), rp)
		local y = r and r.Position.Y or 0.6
		local d = (b - a).Unit * dirSign
		local p = pick(kind):Clone()
		p.Size = Vector3.new(ln.wid / PW[kind], 0.001, len)
		p.CFrame = CFrame.fromMatrix(Vector3.new(mid.X, y + 0.010, mid.Z), Vector3.yAxis:Cross(d), Vector3.yAxis, d)
		p:FindFirstChildOfClass("SurfaceAppearance").Color = ln.tint
		p:SetAttribute("RoadPaint", kind); p:SetAttribute("SrcName", "차선"); p:SetAttribute("JunctionWN", true)
		p.Parent = out; made += 1
	end
	local function straight(a, b, ln, s)
		local Lx = (b - a).Magnitude
		local n = math.max(1, math.floor(Lx / 12 + 0.5))
		for i = 0, n - 1 do tile("Mid", a:Lerp(b, i / n), a:Lerp(b, (i + 1) / n), ln, s) end
	end
	for _, ln in lines do
		-- 진행 방향 = 북쪽(-z) 다음 동쪽(+x). 옛 판 LookVector 가 반대면 s = -1
		local s = (ln.vw and ln.vw.Z > 0) and -1 or 1
		straight(Vector3.new(ln.X, 0, -1391.85), Vector3.new(ln.X, 0, ln.cz), ln, s)
		local arc = ln.r * math.pi / 2
		local n = math.max(4, math.ceil(arc / 2.3))
		for i = 0, n - 1 do
			local t0, t1 = math.rad(180 + 90 * i / n), math.rad(180 + 90 * (i + 1) / n)
			local a = Vector3.new(ln.cx + ln.r * math.cos(t0), 0, ln.cz + ln.r * math.sin(t0))
			local b = Vector3.new(ln.cx + ln.r * math.cos(t1), 0, ln.cz + ln.r * math.sin(t1))
			local ex = (b - a).Unit * 0.06
			tile("Ring", a - ex, b + ex, ln, s)
		end
		straight(Vector3.new(ln.cx, 0, ln.Z), Vector3.new(ln.E, 0, ln.Z), ln, s)
	end
	out.Parent = RPF
	CHS:SetWaypoint("WN 차선")
	return string.format("차선 판 지움 %d, 새 판 %d", nDel, made)
end

if STAGE == 3 then
	-- 검사: 소품(폐차·시설물·연석 파손) 파트가 새 연석·보도와 겹치는지, 새 차도 밑 지형 높이
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { NEW, G }
	local hits = {}
	for _, fname in { "Wrecks", "StreetFurniture", "CurbDamage8" } do
		for _, m in P[fname]:GetChildren() do
			local cf = m:IsA("Model") and m:GetBoundingBox() or (m:IsA("BasePart") and m.CFrame)
			if not cf then continue end
			local c = cf.Position
			if c.X < -480 or c.X > -395 or c.Z < -1475 or c.Z > -1380 then continue end
			local list = m:IsA("Model") and m:GetDescendants() or { m }
			for _, bp in list do
				if bp:IsA("BasePart") and bp.Transparency < 1 then
					for _, h in workspace:GetPartsInPart(bp, op) do
						if h.Position.Y > 0.7 and (h.Parent == NEW or h.Name:find("연석") or h.Name:find("보도")) then
							hits[fname .. "/" .. m.Name .. " ↔ " .. h.Name] = true
						end
					end
				end
			end
		end
	end
	local hl = {}
	for k in hits do table.insert(hl, k) end
	local tp = RaycastParams.new(); tp.FilterType = Enum.RaycastFilterType.Include; tp.FilterDescendantsInstances = { workspace.Terrain }
	local terr = {}
	for _, q in { { -440, -1412 }, { -448, -1418 }, { -445, -1440 }, { -430, -1445 }, { -425, -1418 } } do
		local r = workspace:Raycast(Vector3.new(q[1], 5, q[2]), Vector3.new(0, -20, 0), tp)
		if r and r.Position.Y > 0.495 then table.insert(terr, string.format("%d,%d y%.2f", q[1], q[2], r.Position.Y)) end
	end
	return "겹침 " .. #hl .. "\n" .. table.concat(hl, "\n") .. "\n지형 튀어나옴 " .. #terr .. " " .. table.concat(terr, "; ")
end
