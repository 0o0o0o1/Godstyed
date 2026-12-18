-- 도로 꺾이는 곳 곡선 (Town2 ⑦-20 ③, 마을 place 82342558870429)
-- 사용자 2026-12-19: "모든 도로의 꺾이는 부분을 곡선으로, 주차장 길 만들 때처럼 문제되는 것 모두"
--  · Town2_Blockout.길 의 네거리·T자·진입로 모서리 19곳: 연석 호 + 차도 부채꼴(모서리 점 쪽) + 보도 부채꼴(호 가운데 쪽), 반지름 R
--  · 보도·연석 Part 는 모서리 네모를 뺀 조각으로 나눔 (원래 파트는 첫 조각으로 바꾸고 원래 CFrame/Size 를 속성으로 남김),
--    Union 은 SubtractAsync 로 네모를 빼고 원본은 ServerStorage 보관
--  · 큰길 동서 차도 북쪽 끝(z −1134) 과 연석 면(−1132) 사이 2 칸 흙 틈을 메움 (차도 z 끝 −1132)
--  · 동쪽 길 x 440 북쪽 토막(z −1468..−1452, 옹벽에 막힌 막다른 16 칸)을 보도로 메움
--  · 꾸밈(Town2_Props): 바닥이 바뀐 만큼 올리고/내림, 차도가 된 자리의 길거리 시설은 보도 쪽으로 밀고, 잘린 연석 위 연석 깨짐은 보관
-- _G.RC_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.RC_STAGE or 1
local SS = game:GetService("ServerStorage")
local PFS = game:GetService("PathfindingService")
local WS = workspace
local ROAD = WS.Town2_Blockout["길"]
local PROPS = WS.Town2_Props
local OUT_NAME, STASH_NAME = "Town2_RoadCorners", "Town2_RoadCornersStash"
local OUT = {}
local function log(s) table.insert(OUT, s) end

local R = 12
-- {이름, 모서리 점 x, z (두 연석 면이 만나는 점), 보도 쪽 방향 sx, sz, 바닥 y}
local CORNERS = {
	{"큰길×서쪽 길 A1", -456, -1132, -1, 1, 0.5}, {"큰길×서쪽 길 A2", -424, -1132, 1, 1, 0.5},
	{"큰길×서쪽 길 A3", -456, -1188, -1, -1, 0.5}, {"큰길×서쪽 길 A4", -424, -1188, 1, -1, 0.5},
	{"큰길×동쪽 길 B1", 424, -1132, -1, 1, 0.5}, {"큰길×동쪽 길 B2", 456, -1132, 1, 1, 0.5},
	{"큰길×동쪽 길 B3", 424, -1188, -1, -1, 0.5}, {"큰길×동쪽 길 B4", 456, -1188, 1, -1, 0.5},
	{"북쪽 길×대로 D1", -24, -1420, -1, 1, 0.5}, {"북쪽 길×대로 D2", 24, -1420, 1, 1, 0.5},
	{"대계단 앞 D3", -24, -1452, -1, -1, 0.5}, {"대계단 앞 D4", 24, -1452, 1, -1, 0.5},
	{"북쪽 길×동쪽 길 E1", 424, -1420, -1, 1, 0.5}, {"북쪽 길×동쪽 길 E2", 456, -1420, 1, 1, 0.5},
	{"램프 입구 F1", 472, -1452, -1, -1, 0.5}, {"램프 입구 F2", 512, -1452, 1, -1, 0.5},
	{"램프 출구×L1 G1", 760, -1520, -1, 1, 24.5},
	{"L2×고가 접속로 H1", 821, -2064, -1, 1, 104.5}, {"L2×고가 접속로 H2", 859, -2064, 1, 1, 104.5},
}
local NOCAR = {["대계단 앞 D3"] = true, ["대계단 앞 D4"] = true}
local function tops(base) return base + 0.1, base + 0.6, base + 0.7 end   -- 차도·보도·연석 윗면

local function sq(c)   -- 모서리 네모 (x0,x1,z0,z1)
	local px, pz, sx, sz = c[2], c[3], c[4], c[5]
	return math.min(px, px + sx * R), math.max(px, px + sx * R), math.min(pz, pz + sz * R), math.max(pz, pz + sz * R)
end
local function center(c) return Vector2.new(c[2] + c[4] * R, c[3] + c[5] * R) end
local function angles(c)   -- 호 각 (도): 가운데→(−sx,0) 에서 가운데→(0,−sz) 까지
	local a0 = c[4] < 0 and 0 or 180
	local a1 = c[5] < 0 and 90 or -90
	if a0 == 180 and a1 == -90 then a1 = 270 end
	return a0, a1
end

-- ── 보관 ─────────────────────────────────────────────
local function stash()
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then s = Instance.new("Folder"); s.Name = STASH_NAME; s.Parent = SS end
	return s
end
local function sub(name)
	local s = stash()
	local f = s:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = s end
	return f
end
local function stashObj(o)
	if not o or o:IsDescendantOf(SS) then return end
	local v = Instance.new("ObjectValue")
	v.Name = "obj"
	v.Value = o
	v:SetAttribute("OrigParentPath", o.Parent:GetFullName())
	v.Parent = sub("Objects")
	o.Parent = v
end
local function findPath(path)
	local par = game
	for seg in string.gmatch(path, "[^%.]+") do
		if par == game and seg == "Workspace" then par = WS else par = par and par:FindFirstChild(seg) end
	end
	return par
end
local function keepOrig(p)
	if p:GetAttribute("RC_OrigCF") == nil then
		p:SetAttribute("RC_OrigCF", p.CFrame)
		p:SetAttribute("RC_OrigSize", p.Size)
	end
end

local function undo()
	local f = WS:FindFirstChild(OUT_NAME)
	if f then f:Destroy() end
	local n, m = 0, 0
	for _, p in ROAD:GetChildren() do
		if p:GetAttribute("RC_New") then p:Destroy(); m += 1
		elseif p:GetAttribute("RC_OrigCF") ~= nil then
			p.Size = p:GetAttribute("RC_OrigSize"); p.CFrame = p:GetAttribute("RC_OrigCF")
			p:SetAttribute("RC_OrigCF", nil); p:SetAttribute("RC_OrigSize", nil); n += 1
		end
	end
	local s = SS:FindFirstChild(STASH_NAME)
	local k, q = 0, 0
	if s then
		local mv = s:FindFirstChild("Moved")
		if mv then
			for _, v in mv:GetChildren() do
				if v.Value then v.Value:PivotTo(v:GetAttribute("OrigPivot")); q += 1 end
			end
		end
		local ob = s:FindFirstChild("Objects")
		if ob then
			for _, v in ob:GetChildren() do
				local o, par = v.Value, findPath(v:GetAttribute("OrigParentPath"))
				if o and par then o.Parent = par; k += 1 end
			end
		end
		s:Destroy()
	end
	log(string.format("되돌림: 원래 크기로 %d, 새 조각 지움 %d, 보관에서 꺼냄 %d, 꾸밈 제자리 %d", n, m, k, q))
end

-- ── 도형 도우미 (town2_parking_road.lua 와 같음, 높이만 인자로) ─────────────
local function aabb(p)
	local cf, s = p.CFrame, p.Size / 2
	local ex = Vector3.new(
		math.abs(cf.XVector.X) * s.X + math.abs(cf.YVector.X) * s.Y + math.abs(cf.ZVector.X) * s.Z,
		math.abs(cf.XVector.Y) * s.X + math.abs(cf.YVector.Y) * s.Y + math.abs(cf.ZVector.Y) * s.Z,
		math.abs(cf.XVector.Z) * s.X + math.abs(cf.YVector.Z) * s.Y + math.abs(cf.ZVector.Z) * s.Z)
	return cf.Position - ex, cf.Position + ex
end
local function copyLook(dst, tmpl)
	dst.Anchored = true
	dst.Material = tmpl.Material
	dst.MaterialVariant = tmpl.MaterialVariant
	dst.Color = tmpl.Color
	dst.Reflectance = tmpl.Reflectance
	dst.CanCollide = tmpl.CanCollide
	dst.CastShadow = tmpl.CastShadow
	dst.TopSurface = Enum.SurfaceType.Smooth; dst.BottomSurface = Enum.SurfaceType.Smooth
end
local function box(tmpl, name, x0, x1, y0, y1, z0, z1, parent)
	if x1 - x0 < 0.01 or z1 - z0 < 0.01 then return end
	local p = Instance.new("Part")
	copyLook(p, tmpl)
	p.Name = name
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Parent = parent
	return p
end
local function tri(tmpl, name, a2, b2, c2, y0, y1, parent)
	local ym, th = (y0 + y1) / 2, y1 - y0
	local a, b, c = Vector3.new(a2.X, ym, a2.Y), Vector3.new(b2.X, ym, b2.Y), Vector3.new(c2.X, ym, c2.Y)
	local ab, ac, bc = b - a, c - a, c - b
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then c, a = a, c
	elseif acd > bcd and acd > abd then a, b = b, a end
	ab, ac, bc = b - a, c - a, c - b
	if ac:Cross(ab).Magnitude < 1e-4 then return end
	local right = ac:Cross(ab).Unit
	local up = bc:Cross(right).Unit
	local back = bc.Unit
	local h = math.abs(ab:Dot(up))
	local l1, l2 = math.abs(ab:Dot(back)), math.abs(ac:Dot(back))
	for _, e in {{l1, (a + b) / 2, right, back}, {l2, (a + c) / 2, -right, -back}} do
		if e[1] > 0.01 then
			local w = Instance.new("WedgePart")
			copyLook(w, tmpl)
			w.Name = name
			w.Size = Vector3.new(th, h, e[1])
			w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4])
			w.Parent = parent
		end
	end
end
local function arcPts(c, r, a0, a1, n)
	local t = {}
	for i = 0, n do
		local a = math.rad(a0 + (a1 - a0) * i / n)
		table.insert(t, Vector2.new(c.X + r * math.cos(a), c.Y + r * math.sin(a)))
	end
	return t
end
local function fan(tmpl, name, apex, pts, y0, y1, parent)
	for i = 1, #pts - 1 do tri(tmpl, name, apex, pts[i], pts[i + 1], y0, y1, parent) end
end
local function curbArc(tmpl, name, c, rIn, rOut, a0, a1, n, y0, y1, parent)
	local d = math.rad((a1 - a0) / n)
	for i = 0, n - 1 do
		local m = math.rad(a0) + d * (i + 0.5)
		local rm = (rIn + rOut) / 2
		local pos = Vector3.new(c.X + rm * math.cos(m), (y0 + y1) / 2, c.Y + rm * math.sin(m))
		local p = Instance.new("Part")
		copyLook(p, tmpl)
		p.Name = name
		p.Size = Vector3.new(rOut - rIn, y1 - y0, 2 * rOut * math.sin(math.abs(d) / 2) + 0.04)
		p.CFrame = CFrame.new(pos) * CFrame.Angles(0, math.atan2(-math.sin(m), math.cos(m)), 0)
		p.Parent = parent
	end
end

-- 상자 − 네모 → 조각들 (x0,x1,z0,z1)
local function boxMinus(b, q)
	if b[2] <= q[1] + 0.01 or b[1] >= q[2] - 0.01 or b[4] <= q[3] + 0.01 or b[3] >= q[4] - 0.01 then return {b} end
	local t = {}
	if b[1] < q[1] - 0.01 then table.insert(t, {b[1], q[1], b[3], b[4]}) end
	if b[2] > q[2] + 0.01 then table.insert(t, {q[2], b[2], b[3], b[4]}) end
	local mx0, mx1 = math.max(b[1], q[1]), math.min(b[2], q[2])
	if b[3] < q[3] - 0.01 then table.insert(t, {mx0, mx1, b[3], q[3]}) end
	if b[4] > q[4] + 0.01 then table.insert(t, {mx0, mx1, q[4], b[4]}) end
	return t
end

-- ── 꾸밈 모음 ─────────────────────────────────────────────
local function units()
	local t = {}
	local function add(u, folder)
		if u:IsA("Folder") then for _, v in u:GetChildren() do add(v, folder) end
		elseif u:IsA("Model") or u:IsA("BasePart") then table.insert(t, {u, folder}) end
	end
	for _, f in PROPS:GetChildren() do
		if f:IsA("Folder") then for _, u in f:GetChildren() do add(u, f.Name) end else add(f, "") end
	end
	return t
end
local function unitInfo(u)   -- 가운데 x,z, 밑면 y, 피벗
	if u:IsA("Model") then
		local cf, s = u:GetBoundingBox()
		return cf.X, cf.Z, cf.Y - s.Y / 2, u:GetPivot()
	end
	local a = aabb(u)
	return u.Position.X, u.Position.Z, a.Y, u.CFrame
end
local function inSquare(x, z, c, pad)
	local x0, x1, z0, z1 = sq(c)
	return x > x0 - pad and x < x1 + pad and z > z0 - pad and z < z1 + pad
end
local function nearUnits()
	local t = {}
	for _, e in units() do
		local u = e[1]
		local pv = u:GetPivot().Position
		for _, c in CORNERS do
			if inSquare(pv.X, pv.Z, c, 16) and pv.Y > c[6] - 3 and pv.Y < c[6] + 12 then
				local x, z, bot, piv = unitInfo(u)
				if (inSquare(x, z, c, 3) or inSquare(pv.X, pv.Z, c, 3)) and bot < c[6] + 3 then table.insert(t, {u = u, folder = e[2], x = x, z = z, bot = bot, piv = piv, c = c}) end
				break
			end
		end
	end
	return t
end

local function surf(x, z, base, inc)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = inc
	local r = WS:Raycast(Vector3.new(x, base + 6, z), Vector3.new(0, -8, 0), rp)
	return r and r.Position.Y, r and r.Instance
end

-- ── 세우기 ─────────────────────────────────────────────
local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME
	local fR = Instance.new("Folder"); fR.Name = "Road"; fR.Parent = root
	-- 본보기
	local tpl = {}
	for _, p in ROAD:GetChildren() do
		if p:IsA("Part") then
			local lv = math.floor(p.Position.Y / 10)
			local k = p.Name:find("보도") and "walk" or p.Name:find("연석") and "curb" or p.Name:find("차도") and "road"
			if k then tpl[k .. lv] = tpl[k .. lv] or p end
		end
	end
	local function T(k, base) return tpl[k .. math.floor((base + 0.3) / 10)] or tpl[k .. "0"] end
	log(string.format("본보기 보도 %s (자식 %d) · 연석 %s · 차도 %s", tpl.walk0.Name, #tpl.walk0:GetChildren(), tpl.curb0.Name, tpl.road0.Name))

	-- 꾸밈: 바꾸기 전 바닥 높이
	local nu = nearUnits()
	for _, e in nu do
		e.pre, e.preInst = surf(e.x, e.z, e.c[6], {ROAD})
		local pv = e.piv.Position
		e.preP = surf(pv.X, pv.Z, e.c[6], {ROAD})
	end

	-- (가) 큰길 흙 틈 메움
	local big = ROAD:FindFirstChild("큰길 동서 차도_0")
	if big then
		local a, b = aabb(big)
		if math.abs(b.Z - -1134) < 0.05 then
			keepOrig(big)
			big.Size = Vector3.new(big.Size.X, big.Size.Y, big.Size.Z + 2)
			big.CFrame = big.CFrame + Vector3.new(0, 0, 1)
			log("큰길 차도 북쪽 끝 −1134 → −1132 (흙 틈 메움)")
		end
	end
	-- (나) 동쪽 길 북쪽 토막 → 보도
	local east = ROAD:FindFirstChild("동쪽 길 x 440 차도_0")
	if east then
		local a, b = aabb(east)
		if math.abs(a.Z - -1468) < 0.05 then
			keepOrig(east)
			east.Size = Vector3.new(east.Size.X, east.Size.Y, b.Z - -1452)
			east.CFrame = CFrame.new(east.Position.X, east.Position.Y, (b.Z + -1452) / 2)
			for _, p in ROAD:GetChildren() do
				if p:IsA("Part") and p.Name:find("연석") then
					local pa, pb = aabb(p)
					if pa.Y < 1 and pa.Z > -1468.1 and pb.Z < -1452.9 and ((math.abs(pa.X - 423) < 0.1 and math.abs(pb.X - 424) < 0.1) or (math.abs(pa.X - 456) < 0.1 and math.abs(pb.X - 457) < 0.1)) then
						stashObj(p)
					end
				end
			end
			box(tpl.walk0, "북쪽 길 보도 (막힌 토막 메움)", 424, 456, 0.5, 1.1, -1468, -1453, fR)
			box(tpl.curb0, "북쪽 길 연석 (막힌 토막 메움)", 424, 456, 0.5, 1.2, -1453, -1452, fR)
			-- 토막 위에 떨어져 있던 옹벽 잔해는 메운 보도 위로 (+0.5)
			local deb = WS:FindFirstChild("Town2_RetainingWalls") and WS.Town2_RetainingWalls:FindFirstChild("잔해")
			local nd = 0
			if deb then
				for _, d in deb:GetChildren() do
					local pv = d:GetPivot().Position
					if pv.X > 424 and pv.X < 456 and pv.Z > -1468 and pv.Z < -1453 and pv.Y < 1.5 then
						local m = Instance.new("ObjectValue"); m.Name = "m"; m.Value = d
						m:SetAttribute("OrigPivot", d:GetPivot())
						m.Parent = sub("Moved")
						d:PivotTo(d:GetPivot() + Vector3.new(0, 0.5, 0))
						nd += 1
					end
				end
			end
			log("동쪽 길 북쪽 토막 z −1468..−1452 → 보도 (잔해 올림 " .. nd .. ")")
		end
	end
	-- (다) 램프 출구 서쪽 보도 끝 연석 잇기 (호 끝 −1508 ~ 옹벽 −1504)
	box(tpl.curb0, "L1 앞길 연석 (램프 출구 쪽)", 759, 760, 24.5, 25.2, -1508, -1504, fR)

	-- (라) 보도·연석을 모서리 네모만큼 빼기
	local cut, uni = 0, 0
	for _, p in ROAD:GetChildren() do
		if (p:IsA("BasePart")) and (p.Name:find("보도") or p.Name:find("연석")) and not p:GetAttribute("RC_New") then
			local a, b = aabb(p)
			local qs = {}
			for _, c in CORNERS do
				local x0, x1, z0, z1 = sq(c)
				if a.Y < c[6] + 0.8 and b.Y > c[6] + 0.05 and b.X > x0 + 0.01 and a.X < x1 - 0.01 and b.Z > z0 + 0.01 and a.Z < z1 - 0.01 then
					table.insert(qs, {x0, x1, z0, z1})
				end
			end
			if #qs > 0 then
				if p:IsA("UnionOperation") then
					local cutters = {}
					for _, q in qs do
						local k = Instance.new("Part")
						k.Size = Vector3.new(q[2] - q[1], b.Y - a.Y + 2, q[4] - q[3])
						k.CFrame = CFrame.new((q[1] + q[2]) / 2, (a.Y + b.Y) / 2, (q[3] + q[4]) / 2)
						table.insert(cutters, k)
					end
					local ok, nu2 = pcall(function() return p:SubtractAsync(cutters) end)
					for _, k in cutters do k:Destroy() end
					if ok and nu2 then
						nu2.Name = p.Name
						nu2.Anchored = true
						nu2.UsePartColor = p.UsePartColor
						nu2.CollisionFidelity = p.CollisionFidelity
						nu2.CanCollide = p.CanCollide
						nu2.CastShadow = p.CastShadow
						nu2:SetAttribute("RC_New", true)
						nu2.Parent = ROAD
						stashObj(p)
						uni += 1
					else
						log("!! Union 자르기 실패 " .. p.Name .. " " .. tostring(nu2))
					end
				else
					local pieces = {{a.X, b.X, a.Z, b.Z}}
					for _, q in qs do
						local nx = {}
						for _, pc in pieces do for _, r in boxMinus(pc, q) do table.insert(nx, r) end end
						pieces = nx
					end
					if #pieces == 0 then stashObj(p)
					else
						keepOrig(p)
						local yc, sy = p.Position.Y, p.Size.Y
						for i, pc in pieces do
							local tgt = p
							if i > 1 then tgt = p:Clone(); tgt:SetAttribute("RC_OrigCF", nil); tgt:SetAttribute("RC_OrigSize", nil); tgt:SetAttribute("RC_New", true) end
							tgt.Size = Vector3.new(pc[2] - pc[1], sy, pc[4] - pc[3])
							tgt.CFrame = CFrame.new((pc[1] + pc[2]) / 2, yc, (pc[3] + pc[4]) / 2)
							if i > 1 then tgt.Parent = ROAD end
						end
					end
					cut += 1
				end
			end
		end
	end
	log(string.format("자른 파트 %d · Union %d", cut, uni))

	-- (마) 곡선: 차도 부채꼴(모서리 점) · 연석 호 · 보도 부채꼴(호 가운데)
	for _, c in CORNERS do
		local base = c[6]
		local yR, yW, yC = tops(base)
		-- 차도 윗면은 붙은 차도와 맞춤
		local rt = surf(c[2] - c[4] * 1, c[3] - c[5] * 1, base, {ROAD})
		if rt and rt < base + 0.2 and rt > base then yR = rt end
		local C = center(c)
		local a0, a1 = angles(c)
		fan(T("road", base), c[1] .. " 차도", Vector2.new(c[2], c[3]), arcPts(C, R, a0, a1, 10), base, yR, fR)
		curbArc(T("curb", base), c[1] .. " 연석", C, R - 1, R, a0, a1, 10, base, yC, fR)
		fan(T("walk", base), c[1] .. " 보도", C, arcPts(C, R - 0.94, a0, a1, 10), base, yW, fR)   -- 연석 호와 실틈 없게 0.06 겹침
	end
	root.Parent = WS

	-- (바) 꾸밈 다시 놓기
	local inc = {ROAD, root}
	local moved, stashed, pushed = 0, 0, 0
	local mv = sub("Moved")
	local pr = sub("Props")
	for _, e in nu do
		local u = e.u
		local rec = Instance.new("ObjectValue"); rec.Name = "p"; rec.Value = u
		rec:SetAttribute("PreGap", e.pre and (e.bot - e.pre) or 99)
		rec:SetAttribute("X", e.x); rec:SetAttribute("Z", e.z); rec:SetAttribute("Base", e.c[6])
		rec.Parent = pr
		local post, postInst = surf(e.x, e.z, e.c[6], inc)
		local isCurbDmg = e.folder:find("CurbDamage") ~= nil
		local isWalkDeco = e.folder:find("^Sidewalk") ~= nil
		local dC = (Vector2.new(e.x, e.z) - center(e.c)).Magnitude
		if isCurbDmg and (inSquare(e.x, e.z, e.c, 1) or (e.preInst and e.preInst.Name:find("연석") and not (postInst and postInst.Name:find("연석")))) then
			-- 모서리 연석은 전부 새 호 → 그 자리 연석 깨짐 장식은 치움
			stashObj(u); stashed += 1
		elseif isWalkDeco and inSquare(e.x, e.z, e.c, 0) and dC > R - 1.3 then
			-- 차도·연석이 된 자리의 보도 깨짐·잡초
			stashObj(u); stashed += 1
		else
			local piv = e.piv
			local dy = (post and e.pre) and (post - e.pre) or 0
			if e.folder == "StreetFurniture" then
				-- 기둥(피벗)이 차도가 된 자리면 보도 쪽으로 밀기
				local C = center(e.c)
				local pv = piv.Position
				local v = Vector2.new(pv.X, pv.Z) - C
				if inSquare(pv.X, pv.Z, e.c, 0) and v.Magnitude > R - 1.6 then
					local tgt = C + v.Unit * (R - 3)
					local nP = surf(tgt.X, tgt.Y, e.c[6], inc)
					dy = (nP and e.preP) and (nP - e.preP) or 0
					piv = piv + Vector3.new(tgt.X - pv.X, 0, tgt.Y - pv.Z)
					pushed += 1
				else
					local pp = surf(pv.X, pv.Z, e.c[6], inc)
					dy = (pp and e.preP) and (pp - e.preP) or 0
				end
			end
			if math.abs(dy) > 0.02 or piv ~= e.piv then
				local m = Instance.new("ObjectValue"); m.Name = "m"; m.Value = u
				m:SetAttribute("OrigPivot", e.piv)
				m.Parent = mv
				u:PivotTo(piv + Vector3.new(0, dy, 0))
				moved += 1
			end
		end
	end
	log(string.format("꾸밈 %d 곳: 높이 맞춤 %d (그중 보도 쪽으로 민 시설 %d), 보관(잘린 연석 깨짐·차도가 된 보도 장식) %d", #nu, moved, pushed, stashed))
end

-- ── 검사 ─────────────────────────────────────────────
local function check()
	local root = WS:FindFirstChild(OUT_NAME)
	assert(root, "곡선 없음 — RC_STAGE 1 먼저")
	local mine = {}
	for _, p in root:GetDescendants() do if p:IsA("BasePart") then table.insert(mine, p) end end
	-- (가) 겹침: 새로 만든 곡선 파트 × 길 밖 것 (자른 긴 보도·연석의 원래 겹침은 뺌)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {root, ROAD, WS.Terrain}
	local hits = {}
	for _, p in mine do
		for _, q in WS:GetPartsInPart(p, op) do
			local top = q
			while top.Parent and top.Parent ~= WS and top.Parent.Parent ~= WS and top.Parent.Parent.Parent ~= WS do top = top.Parent end
			local k = top:GetFullName():gsub("^Workspace%.", "")
			hits[k] = (hits[k] or 0) + 1
		end
	end
	local hl = {}
	for k, v in hits do table.insert(hl, k .. " ×" .. v) end
	table.sort(hl)
	log("겹침 " .. #hl .. (#hl > 0 and ("\n  " .. table.concat(hl, "\n  ")) or ""))

	-- (나) 구멍·높이 / (다) 지형 솟음
	local inc = {ROAD, root}
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = {WS.Terrain}
	local holes, odd, terr, npt = {}, {}, {}, 0
	for _, c in CORNERS do
		local x0, x1, z0, z1 = sq(c)
		local base = c[6]
		local hs = {}
		for x = x0 - 2 + 0.25, x1 + 2, 0.5 do
			for z = z0 - 2 + 0.25, z1 + 2, 0.5 do
				npt += 1
				local y = surf(x, z, base, inc)
				if not y then holes[c[1]] = (holes[c[1]] or 0) + 1
				else
					if y < base + 0.05 or y > base + 0.75 then odd[c[1]] = (odd[c[1]] or 0) + 1 end
					hs[string.format("%.2f", y)] = true
					local tr = WS:Raycast(Vector3.new(x, base + 6, z), Vector3.new(0, -8, 0), rpT)
					if tr and tr.Position.Y > y + 0.02 then terr[c[1]] = (terr[c[1]] or 0) + 1 end
				end
			end
		end
	end
	local function fmt(t) local l = {} for k, v in t do table.insert(l, k .. " " .. v) end table.sort(l) return #l == 0 and "0" or table.concat(l, ", ") end
	log(string.format("바닥 %d 점: 구멍 %s / 높이 벗어남 %s / 지형 솟음 %s", npt, fmt(holes), fmt(odd), fmt(terr)))

	-- (라) 뜬 꾸밈
	local pr = SS:FindFirstChild(STASH_NAME) and SS[STASH_NAME]:FindFirstChild("Props")
	local fl = {}
	if pr then
		for _, v in pr:GetChildren() do
			local u = v.Value
			if u and u:IsDescendantOf(PROPS) then
				local _, _, bot = unitInfo(u)
				local y = surf(v:GetAttribute("X"), v:GetAttribute("Z"), v:GetAttribute("Base"), inc)
				local pre = v:GetAttribute("PreGap")
				if y and pre < 50 and math.abs((bot - y) - pre) > 0.1 then
					table.insert(fl, string.format("%s %.2f→%.2f", u:GetFullName():gsub("^Workspace%.Town2_Props%.", ""), pre, bot - y))
				end
			end
		end
	end
	log("뜬/묻힌 꾸밈 " .. #fl .. (#fl > 0 and ("\n  " .. table.concat(fl, "\n  ")) or ""))

	-- (마) 차 상자: 연석 쪽 차로에서 모서리 돌기 (뒷바퀴 축 반지름 R + 7.5, 차 가운데 = 축 + 앞으로 9)
	local probe = Instance.new("Part")
	probe.Anchored = true; probe.CanCollide = false; probe.Transparency = 1; probe.Name = "_RC_CarProbe"
	probe.Size = Vector3.new(13.3, 3, 26.9)
	probe.Parent = WS
	local opC = OverlapParams.new()
	opC.FilterType = Enum.RaycastFilterType.Include
	opC.FilterDescendantsInstances = {ROAD, root, PROPS:FindFirstChild("StreetFurniture")}
	local blocked, nb = {}, 0
	for _, c in CORNERS do
		if not NOCAR[c[1]] then
			local C = center(c)
			local a0, a1 = angles(c)
			local sg = a1 > a0 and 1 or -1
			for i = 0, 6 do
				local th = math.rad(a0 + (a1 - a0) * i / 6)
				local ax = C + Vector2.new(math.cos(th), math.sin(th)) * (R + 7.5)
				local t = Vector2.new(-math.sin(th), math.cos(th)) * sg
				local cp = ax + t * 9
				local pos = Vector3.new(cp.X, c[6] + 0.66 + 1.5, cp.Y)
				probe.CFrame = CFrame.lookAt(pos, pos + Vector3.new(t.X, 0, t.Y))
				nb += 1
				local got = {}
				for _, q in WS:GetPartsInPart(probe, opC) do got[q.Name] = true end
				local l = {}
				for k in got do table.insert(l, k) end
				if #l > 0 then table.insert(blocked, string.format("%s %d°: %s", c[1], math.floor(math.deg(th) + 0.5), table.concat(l, ", "))) end
			end
		end
	end
	probe:Destroy()
	log(string.format("차 상자 막힘 %d / %d", #blocked, nb) .. (#blocked > 0 and ("\n  " .. table.concat(blocked, "\n  ")) or ""))

	-- (바) 길찾기: 모서리 두 보도 사이
	local okN, fails = 0, {}
	for _, c in CORNERS do
		local px, pz, sx, sz, base = c[2], c[3], c[4], c[5], c[6]
		local yW = base + 0.6 + 2.5
		local A = Vector3.new(px + sx * (R + 4), yW, pz + sz * 3.5)
		local B = Vector3.new(px + sx * 3.5, yW, pz + sz * (R + 4))
		local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5})
		local ok = pcall(function() path:ComputeAsync(A, B) end)
		if ok and path.Status == Enum.PathStatus.Success then okN += 1 else table.insert(fails, c[1] .. " " .. tostring(path.Status)) end
	end
	log(string.format("길찾기 %d/%d", okN, #CORNERS) .. (#fails > 0 and (" 실패: " .. table.concat(fails, ", ")) or ""))
end

if STAGE == 0 then undo()
elseif STAGE == 1 then undo(); build()
elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
