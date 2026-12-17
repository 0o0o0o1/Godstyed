-- Town2 동쪽 도로 램프 L0(0.6) → L1(24.6) (2026-12-17, ⑦-15)
-- 블록아웃 `오르내림.동쪽 도로 램프 L0→L1`(쐐기)·`동쪽 램프 참` → 진짜 찻길 경사로 `Workspace.Town2_EastRamp`.
--   그 둘은 ServerStorage.Town2_EastRamp_Bin 으로 (속성 From + ObjectValue ER_Parent).
--   `동쪽 램프 포장` 은 그 자리에 두고 북쪽만 2.7 줄임 (속성 OrigSize·OrigCFrame) — 다른 스크립트가 이름으로 찾고 소품이 그 위에 있음.
--   `동쪽 램프 밑` 은 기초로 그대로 씀.
-- 찻길 윗면 y = 0.6 + (x−472)/12 (x 472..760), 그 뒤 참 24.6 (760..800). z −1497.3..−1468.
-- 북쪽 옹벽 z −1500..−1497.3 (지형 둥근 면 −1498 을 덮음, 흰 선 −1497.0 은 안 가림), 윗면 25.2 + 갓돌 + 난간.
-- 남쪽 옹벽 판 z −1468.4..−1468, 가장자리 보 −1468..−1467.85, 방호벽 −1468.95..−1467.85 (고가 방호벽 색) + 녹슨 난간.
-- 입구: x 472..494 는 트고, `램프 입구 차도` 에서 비스듬히 올라오는 아스팔트 이음 (12°) + 콘크리트 마감벽 x 494.
-- 방호벽 뚫린 곳 = 폐차가 들이받은 자리 (O65 x 504 · O70 x 531 · O67 x 597). 폐차는 안 움직임. 북쪽 길에 떠 있던 O66·O71·O69 는 앉힘 (속성 ER_OrigCF).
-- 소품: 벽에 묻히는 손상 조각은 z 로만 조금 밀음 (속성 ER_OrigCF).
-- _G.ER_STAGE = 0 (되돌리기) / 1 (만들기) / 2 (겹침·뜬 것·지형·길찾기 검사)
-- Town2_Props 는 CanQuery 가 꺼진 조각이 많음 → 겹침을 볼 때 잠깐 켰다가 되돌림 (withQuery).
local STAGE = _G.ER_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local BOALL = workspace.Town2_Blockout
local OR = BOALL["오르내림"]
local PROPS = workspace.Town2_Props
local OP7 = PROPS.Overpass7
local PAVE = OR["동쪽 램프 포장"]
local CON, ASP, RUS = Enum.Material.Concrete, Enum.Material.Asphalt, Enum.Material.CorrodedMetal
local E = 0.01
local TH = math.atan(1 / 12)
local COS = math.cos(TH)
local ZN, ZS = -1497.3, -1468 -- 찻길 북쪽·남쪽 끝
local X0, XF, X1, XE = 472, 494, 760, 800 -- 램프 시작 · 방호벽 시작 · 램프 끝 · 참 끝
local PZ0, PZ1 = -1468.95, -1467.85 -- 방호벽
local TOPW = 25.2
local BREACH = { { 499, 510 }, { 524.5, 538 }, { 589, 604 } }
local function sy(x) return 0.6 + (math.clamp(x, X0, X1) - X0) / 12 end
local SIGNS = { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }
local function corners(cf, size)
	local t, h = {}, size / 2
	for _, s in ipairs(SIGNS) do table.insert(t, cf:PointToWorldSpace(h * s)) end
	return t
end
local function ext(p)
	local a, b = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
	for _, c in ipairs(corners(p.CFrame, p.Size)) do a = a:Min(c); b = b:Max(c) end
	return a, b
end
local function withQuery(fn)
	local tmp = {}
	for _, p in ipairs(PROPS:GetDescendants()) do
		if p:IsA("BasePart") and not p.CanQuery then
			local q = p.Position
			if q.X > 455 and q.X < 825 and q.Z > -1510 and q.Z < -1385 then p.CanQuery = true; table.insert(tmp, p) end
		end
	end
	local ok, r = pcall(fn)
	for _, p in ipairs(tmp) do p.CanQuery = false end
	if not ok then error(r) end
	return r
end

local function undo()
	local old = workspace:FindFirstChild("Town2_EastRamp"); if old then old:Destroy() end
	local bin = SS:FindFirstChild("Town2_EastRamp_Bin")
	if bin then
		local tb = bin:FindFirstChild("TB_Ramp")
		if tb then T:PasteRegion(tb, Vector3int16.new(112, -1, -376), true); tb:Destroy() end
		for _, c in ipairs(bin:GetChildren()) do
			local ov = c:FindFirstChild("ER_Parent")
			if ov then local p = ov.Value or OR; ov:Destroy(); c.Parent = p end
		end
		bin:Destroy()
	end
	if PAVE:GetAttribute("OrigSize") then
		PAVE.Size = PAVE:GetAttribute("OrigSize"); PAVE.CFrame = PAVE:GetAttribute("OrigCFrame")
		PAVE:SetAttribute("OrigSize", nil); PAVE:SetAttribute("OrigCFrame", nil)
	end
	for _, p in ipairs(PROPS:GetDescendants()) do
		local o = p:IsA("PVInstance") and p:GetAttribute("ER_OrigCF")
		if o then p:PivotTo(o); p:SetAttribute("ER_OrigCF", nil) end
	end
end

if STAGE == 0 then undo(); return "되돌림" end

if STAGE == 1 then
	undo()
	local bin = Instance.new("Folder"); bin.Name = "Town2_EastRamp_Bin"; bin.Parent = SS
	for _, n in ipairs({ "동쪽 도로 램프 L0→L1", "동쪽 램프 참" }) do
		local o = OR[n]
		o:SetAttribute("From", "Workspace/Town2_Blockout/오르내림")
		local ov = Instance.new("ObjectValue"); ov.Name = "ER_Parent"; ov.Value = o.Parent; ov.Parent = o
		o.Parent = bin
	end
	-- 포장: 북쪽 끝을 옹벽 앞면까지
	PAVE:SetAttribute("OrigSize", PAVE.Size); PAVE:SetAttribute("OrigCFrame", PAVE.CFrame)
	PAVE.Size = V(PAVE.Size.X, PAVE.Size.Y, ZS - ZN)
	PAVE.CFrame = PAVE.CFrame + V(0, 0, (ZS + ZN) / 2 - PAVE.Position.Z)
	-- 지형: 보이는 절벽 면은 레이캐스트보다 더 (3~4) 부풀어 벽 앞으로 나옴 → 벽 바로 뒤 한 칸(z −1504..−1500)과
	--   옆 옹벽24_1 속(x 464..468, 입구 쪽 남쪽 두 칸)을 비우고, 벽 뒤 빈 칸은 ③ 에서 `뒤채움`·`보도 이음` 으로 메움.
	local rg = Region3int16.new(Vector3int16.new(112, -1, -376), Vector3int16.new(189, 5, -368))
	local tr = T:CopyRegion(rg); tr.Name = "TB_Ramp"; tr.Parent = bin
	local function clearT(x0, x1, z0, z1)
		local r3 = Region3.new(V(x0, -4, z0), V(x1, 28, z1))
		local m, o = T:ReadVoxels(r3, 4)
		for i = 1, o.Size.X do for j = 1, o.Size.Y do for k = 1, o.Size.Z do
			if j == 1 then o[i][j][k] = math.min(o[i][j][k], 0.6) else o[i][j][k] = 0; m[i][j][k] = Enum.Material.Air end
		end end end
		T:WriteVoxels(r3, 4, m, o)
	end
	clearT(464, 760, -1504, -1500); clearT(464, 468, -1500, -1468); clearT(448, 468, -1476, -1468)

	local F = Instance.new("Folder"); F.Name = "Town2_EastRamp"; F.Parent = workspace
	local function model(n) local x = Instance.new("Model"); x.Name = n; x.Parent = F; return x end
	local S, WN, WS, B, Rl, D, ST, G = model("구조"), model("북쪽 옹벽"), model("남쪽 옹벽"), model("방호벽"), model("난간"), model("잔해"), model("얼룩"), model("풀·차선")
	local rng = Random.new(71217)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local C_WALL = Color3.fromRGB(140, 134, 124) -- 옹벽24
	local C_BODY = Color3.fromRGB(126, 121, 112)
	local C_CORE = Color3.fromRGB(98, 93, 85)
	local C_CURB = Color3.fromRGB(178, 175, 166) -- 고가 방호벽
	local C_RUST = Color3.fromRGB(74, 57, 47)
	local C_ASPH = Color3.fromRGB(62, 62, 64)
	local function shade(c, a) return c:Lerp(Color3.fromRGB(92, 88, 82), a) end
	local function mk(par, name, size, cf, mat, col, cls)
		local p = Instance.new(cls or "Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
		p.Material = mat or CON; p.Color = col or C_WALL
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end
	local function box(par, name, x0, x1, y0, y1, z0, z1, mat, col)
		if x1 - x0 < 0.06 or y1 - y0 < 0.06 or z1 - z0 < 0.03 then return nil end
		local e = math.min(E, (z1 - z0) / 8)
		return mk(par, name, V(x1 - x0 - 2 * E, y1 - y0 - 2 * E, z1 - z0 - 2 * e), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, col)
	end
	-- 찻길 면을 따라 눕는 상자: x0..x1, 면 위 h0..h1, z0..z1 (참 구간은 평평)
	local function sbox(par, name, x0, x1, h0, h1, z0, z1, mat, col)
		if x1 - x0 < 0.06 or h1 - h0 < 0.06 then return nil end
		local xm = (x0 + x1) / 2
		if x0 >= X1 - 0.001 then return box(par, name, x0, x1, 24.6 + h0, 24.6 + h1, z0, z1, mat, col) end
		return mk(par, name, V((x1 - x0) / COS - 2 * E, h1 - h0 - 2 * E, z1 - z0 - 2 * E),
			CFrame.new(xm, sy(xm), (z0 + z1) / 2) * CFrame.Angles(0, 0, TH) * CFrame.new(0, (h0 + h1) / 2, 0), mat, col)
	end
	local function bar(par, name, a, b, w, mat, col)
		return mk(par, name, V(w, w, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), mat or RUS, col or C_RUST)
	end
	local log = {}

	-- ① 몸체
	local bx = X0 + 6.4 -- 쐐기 앞끝 (기초 윗면 0.5 와 만나는 곳)
	local bh = (X1 - bx) / 12
	mk(S, "램프 몸체", V(ZS - 0.4 - ZN - 2 * E, bh, X1 - bx - 2 * E), CFrame.fromMatrix(V((bx + X1) / 2, 0.51 + bh / 2, (ZS - 0.4 + ZN) / 2), V(0, 0, -1), V(0, 1, 0), V(1, 0, 0)), CON, C_BODY, "WedgePart")
	box(S, "참 몸체", X1, XE, 0.5, 24, -1500, ZS - 0.4, CON, C_BODY)
	mk(S, "참 포장", V(XE - X1 - 0.3, 0.6, 32), CFrame.new((X1 + XE) / 2 + 0.15, 24.3, -1484), ASP, C_ASPH)

	-- ② 구멍 난 판: 안쪽(코어)이 드러나고 철근. face = 앞면 z, dir = 바깥 방향(+1 = 남쪽)
	local nHole = 0
	local function panel(par, x0, x1, y0, y1, z0, z1, col, hole, rubZ)
		if not hole then box(par, "판", x0, x1, y0, y1, z0, z1, CON, col); return end
		nHole += 1
		local n = rng:NextInteger(4, 6)
		local hx0, hx1, hy0, hy1 = hole[1], hole[2], hole[3], hole[4]
		box(par, "판", x0, hx0, y0, y1, z0, z1, CON, col)
		box(par, "판", hx1, x1, y0, y1, z0, z1, CON, col)
		local w = (hx1 - hx0) / n
		for i = 1, n do
			local u = math.abs((i - 0.5) / n - 0.5) * 2 -- 가장자리일수록 좁게
			local mid, hh = (hy0 + hy1) / 2, (hy1 - hy0) / 2 * (1 - u * u * 0.75)
			local lo, hi = mid - hh * R(0.75, 1.1), mid + hh * R(0.75, 1.1)
			local a, b = hx0 + w * (i - 1), hx0 + w * i
			box(par, "판 깨짐", a, b, y0, math.max(y0, lo), z0, z1, CON, shade(col, R(0.05, 0.2)))
			box(par, "판 깨짐", a, b, math.min(y1, hi), y1, z0, z1, CON, shade(col, R(0.05, 0.2)))
			-- 세로 철근
			local xx = (a + b) / 2 + R(-0.15, 0.15)
			if rng:NextNumber() < 0.8 and hi - lo > 0.8 then
				bar(D, "철근", V(xx, math.max(lo, y0) + 0.02, (z0 + z1) / 2), V(xx + R(-0.12, 0.12), math.min(hi, y1) - 0.02, (z0 + z1) / 2 + R(-0.1, 0.1)), 0.13)
			end
		end
	end

	-- ③ 북쪽 옹벽 (뒤 몸 + 앞판 8 간격, 가로 줄눈 13)
	box(WN, "옹벽 몸", X0, X1, 0.5, TOPW, -1500, ZN - 0.5, CON, C_CORE)
	box(WN, "뒤채움", 464, X1, 0.5, 24.5, -1504, -1500, CON, C_BODY)
	local walk = BOALL["길"]["L1 앞길 보도"]
	box(WN, "보도 이음", 464, X1, 24.5, 25.1, -1504, -1500, walk.Material, walk.Color).MaterialVariant = walk.MaterialVariant
	local holeN = { [6] = true, [14] = true, [22] = true, [27] = true }
	local rubble = {} -- {x0,x1,z0,z1,수, 쪽}
	for i = 1, 36 do
		local a, b = X0 + 8 * (i - 1), X0 + 8 * i
		local pa, pb = a + (i > 1 and 0.07 or 0), b - (i < 36 and 0.07 or 0)
		for _, yr in ipairs({ { 0.5, 12.93 }, { 13.07, TOPW } }) do
			if yr[2] > sy(a) - 0.6 then
				local hole
				local base = math.max(yr[1], sy(b) + 0.1)
				if holeN[i] and ((i <= 14 and yr[1] < 1) or (i > 14 and yr[1] > 1)) and yr[2] - base > 2.5 then
					local w, hh = R(3.2, 5.2), math.min(R(2.6, 4.5), yr[2] - base - 0.5)
					local hx = R(pa + 0.5, pb - 0.5 - w)
					local hy = R(base + 0.2, math.min(yr[2] - 0.3 - hh, base + 3))
					hole = { hx, hx + w, hy, hy + hh }
					table.insert(rubble, { hx - 0.6, hx + w + 0.6, ZN + 0.15, ZN + 2.6, 7, C_WALL })
				end
				panel(WN, pa, pb, yr[1], yr[2], ZN - 0.5, ZN, shade(C_WALL, rng:NextNumber() < 0.2 and R(0.2, 0.35) or R(0, 0.14)), hole)
			end
		end
	end
	-- 갓돌
	local capGone, x = {}, X0
	while x < X1 - 0.1 do
		local L = math.min(R(5, 8), X1 - x); if X1 - x - L < 2 then L = X1 - x end
		if rng:NextNumber() < 0.09 and x > 480 and x < 745 then
			table.insert(capGone, { x, x + L })
			box(WN, "옹벽 깨진 위", x + R(0.3, 1), x + L - R(0.3, 1.2), TOPW, TOPW + R(0.1, 0.22), -1499.7, -1497.8, CON, shade(C_WALL, 0.3))
		else box(WN, "갓돌", x, x + L - 0.04, TOPW, TOPW + 0.4, -1500, ZN + 0.15, CON, shade(C_CURB, R(0, 0.3))) end
		x += L
	end
	task.wait()

	-- ④ 남쪽 옹벽 판 + 가장자리 보
	local holeS = { [8] = true, [17] = true, [25] = true, [32] = true }
	for i = 1, 39 do
		local a, b = XF + 8 * (i - 1), math.min(XF + 8 * i, XE)
		if b - a > 0.5 then
			local top = math.min(sy(a), 24.6) - 0.72
			local hole
			if holeS[i] then
				local w, hh = R(3, 4.8), math.min(R(2.2, 4), top - 3.2)
				if hh > 1.2 then
					local hx = R(a + 0.6, b - 0.6 - w); local hy = R(1.5, math.min(4, top - 0.9 - hh))
					hole = { hx, hx + w, hy, hy + hh }
					table.insert(rubble, { hx - 0.6, hx + w + 0.6, ZS + 0.5, ZS + 3.2, 7, C_WALL })
				end
			end
			panel(WS, a + (i > 1 and 0.07 or 0), b - (b < XE and 0.07 or 0), 0.5, top, ZS - 0.4, ZS, shade(C_WALL, rng:NextNumber() < 0.2 and R(0.2, 0.35) or R(0, 0.14)), hole)
		end
	end
	local function inBreach(a, b) for k, q in ipairs(BREACH) do if a < q[2] and b > q[1] then return k end end end
	-- 보: 뚫린 곳은 들쭉날쭉 깨짐
	local function fascia(a, b)
		local e = a
		while e < b - 0.05 do
			local n = math.min(e + 16, b); if b - n < 3 then n = b end
			sbox(WS, "가장자리 보", e, n - 0.05, -1.5, 0, ZS, PZ1, CON, shade(C_CURB, R(0.08, 0.28)))
			e = n
		end
	end
	local cur = XF + 0.6
	for k, q in ipairs(BREACH) do
		fascia(cur, q[1] + 1.5)
		local u = q[1] + 1.5
		while u < q[2] - 1.5 do
			local w = math.min(R(0.8, 1.8), q[2] - 1.5 - u)
			sbox(WS, "보 깨짐", u, u + w, -1.5, -R(0.15, 0.95), ZS, PZ1, CON, shade(C_CURB, R(0.25, 0.45)))
			u += w
		end
		cur = q[2] - 1.5
	end
	fascia(cur, X1 - 0.16)
	for i = 0, 1 do box(WS, "가장자리 보", X1 + 20 * i, X1 + 20 * (i + 1) - 0.04, 24.6 - 1.5, 24.6, ZS, PZ1, CON, shade(C_CURB, R(0.08, 0.28))) end
	-- 물 빠지는 구멍 (판 앞면에 얇은 원)
	local weeps = {}
	for xx = 520, 796, 16 do
		local y = math.min(2.6, sy(xx) - 2.4)
		table.insert(weeps, { xx, y })
		mk(WS, "물구멍", V(0.1, 0.5, 0.5), CFrame.new(xx + 3.2, y, ZS + 0.06) * CFrame.Angles(0, math.pi / 2, 0), RUS, Color3.fromRGB(48, 40, 35)).Shape = Enum.PartType.Cylinder
	end
	task.wait()

	-- ⑤ 입구 이음: 비스듬한 아스팔트 (세모) + 마감벽
	local function tri(par, name, a, b, c, t, mat, col)
		local ab, ac, bc = b - a, c - a, c - b
		local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
		if abd > acd and abd > bcd then c, a = a, c elseif acd > bcd and acd > abd then a, b = b, a end
		ab, ac, bc = b - a, c - a, c - b
		local right = ac:Cross(ab).Unit; local up = bc:Cross(right).Unit; local back = bc.Unit
		local h = math.abs(ab:Dot(up))
		local off = (right.Y > 0 and -right or right) * (t / 2)
		mk(par, name, V(t, h, math.abs(ab:Dot(back))), CFrame.fromMatrix((a + b) / 2 + off, right, up, back), mat, col, "WedgePart")
		mk(par, name, V(t, h, math.abs(ac:Dot(back))), CFrame.fromMatrix((a + c) / 2 + off, -right, up, -back), mat, col, "WedgePart")
	end
	local ZB = -1459.4
	tri(S, "입구 이음", V(X0 + 0.02, 0.605, ZS + 0.02), V(XF, sy(XF), ZS + 0.02), V(XF, 0.605, ZB), 0.15, ASP, C_ASPH)
	local cheekH = sy(XF) - 0.6 + 0.55
	mk(S, "입구 마감벽", V(0.52, cheekH, ZB + 0.9 - ZS - 0.02), CFrame.new(XF + 0.32, 0.6 + cheekH / 2 + 0.01, (ZS + 0.02 + ZB + 0.9) / 2) * CFrame.Angles(0, math.pi, 0), CON, shade(C_CURB, 0.15), "WedgePart")

	-- ⑥ 방호벽 (아래 넓고 위 좁게) + 난간. 폐차와 닿는 조각은 안 놓음
	local opP = OverlapParams.new(); opP.FilterType = Enum.RaycastFilterType.Include; opP.FilterDescendantsInstances = { PROPS }
	local function hitsProp(p)
		for _, h in ipairs(workspace:GetPartsInPart(p, opP)) do if h.Parent.Name ~= "RoadPaint" then return h end end
	end
	local nDrop, nBent, posts = 0, 0, {}
	-- 램프 몫 폐차 O66·O71·O69 는 북쪽 길에 램프 기울기 그대로 떠 있었음 (0.4~2.1, O66 은 몸체에도 박힘)
	--   → 네 바퀴 밑 땅이 같은 높이인 가장 가까운 자리에 평평하게 앉힘 (되도록 조금만 돌리고 옮김, 램프 벽은 안 넘게)
	local moved = {}
	withQuery(function()
		local rpG = RaycastParams.new(); rpG.FilterType = Enum.RaycastFilterType.Include; rpG.FilterDescendantsInstances = { BOALL["길"], T }
		local cand = {}
		for ya = -40, 40, 4 do for dx = -8, 10, 1 do for dz = -4, 4, 0.5 do table.insert(cand, { ya, dx, dz, math.abs(ya) / 4 + math.abs(dx) + math.abs(dz) }) end end end
		table.sort(cand, function(a, b) return a[4] < b[4] end)
		for _, n in ipairs({ "O66_Wreck_Pickup_Rust_Gray", "O71_Wreck_Hatch_Rust_Yellow", "O69_Wreck_Pickup_Rust_Blue" }) do
			local car = PROPS.WrecksOverpass[n]
			local p0 = car:GetPivot(); local _, yaw = p0:ToOrientation()
			local tire
			for _, p in ipairs(car:GetChildren()) do if string.find(p.Name, "Tire") then tire = p end end
			local rel = p0:ToObjectSpace(tire.CFrame)
			local opO = OverlapParams.new(); opO.FilterType = Enum.RaycastFilterType.Exclude
			local ex = { car, T, BOALL["길"] }
			for _, k in ipairs({ "SidewalkDamage5", "SidewalkWeeds7", "RoadPaint", "Nature10", "RoadDamage", "RoadDamage2", "RoadDamage4", "Puddles11" }) do table.insert(ex, PROPS:FindFirstChild(k)) end
			opO.FilterDescendantsInstances = ex
			local done
			for _, c in ipairs(cand) do
				local flat = CFrame.new(p0.X + c[2], 0, p0.Z + c[3]) * CFrame.Angles(0, yaw + math.rad(c[1]), 0)
				local tcf = flat * rel
				local lo, hi = 1e9, -1e9
				for _, sx in ipairs({ -1, 1 }) do for _, f in ipairs({ 0.82, 0.96 }) do for _, sz in ipairs({ -1, 1 }) do
					local w = tcf * V(sx * tire.Size.X / 2 * f, 0, sz * tire.Size.Z / 2 * 0.94)
					local h = workspace:Raycast(V(w.X, 4, w.Z), V(0, -8, 0), rpG)
					local y = h and h.Position.Y or -99
					lo = math.min(lo, y); hi = math.max(hi, y)
				end end end
				if hi - lo < 0.04 then
					local drop = (tcf * V(0, -tire.Size.Y / 2, 0)).Y
					car:PivotTo(flat + V(0, hi - drop, 0))
					local ok = true
					for _, p in ipairs(car:GetChildren()) do
						if p:IsA("BasePart") then local a = ext(p); if a.Z < ZS + 0.15 or #workspace:GetPartsInPart(p, opO) > 0 then ok = false break end end
					end
					if ok then done = string.format("%s 돌림 %d° 옮김 %.1f/%.1f", string.sub(n, 1, 3), c[1], c[2], c[3]); break end
				end
			end
			if done then car:SetAttribute("ER_OrigCF", p0) else car:PivotTo(p0); done = string.sub(n, 1, 3) .. " 자리 못 찾음" end
			table.insert(moved, done)
		end
	end)
	local function keep(p) if p and hitsProp(p) then p:Destroy(); nDrop += 1; return nil end return p end
	local function barrier(a, b, col)
		local e = 0.02
		keep(sbox(B, "방호벽 밑단", a, b, e, 0.85, PZ0, PZ1, CON, col))
		keep(sbox(B, "방호벽", a, b, 0.85, 2.5, PZ0 + 0.38, PZ1, CON, col))
		local xm = (a + b) / 2
		local L = (b - a) / (a >= X1 - 0.001 and 1 or COS) - 2 * E
		local rot = a >= X1 - 0.001 and CFrame.identity or CFrame.Angles(0, 0, TH)
		-- 안쪽 빗면: 높은 쪽(수직면)이 남쪽(+z)
		keep(mk(B, "방호벽 빗면", V(L, 0.55, 0.36), CFrame.new(xm, sy(xm), PZ0 + 0.19) * rot * CFrame.new(0, 0.85 + 0.275, 0), CON, col, "WedgePart"))
	end
	local function barrierRun(a, b)
		local e = a
		while e < b - 0.1 do
			local n = math.min(e + 8, b); if b - n < 2.5 then n = b end
			if e < X1 and n > X1 then n = X1 end
			local col = shade(C_CURB, rng:NextNumber() < 0.15 and R(0.25, 0.4) or R(0, 0.16))
			local r = rng:NextNumber()
			if r < 0.12 and n - e > 6 then -- 위가 깨진 토막
				local c0 = R(e + 1.2, n - 3.6); local c1 = c0 + R(1.4, 2.6)
				barrier(e, c0, col); barrier(c1, n - 0.08, col)
				sbox(B, "방호벽 깨짐", c0, (c0 + c1) / 2, 0.02, R(0.7, 1.3), PZ0 + 0.1, PZ1, CON, shade(col, 0.25))
				sbox(B, "방호벽 깨짐", (c0 + c1) / 2, c1, 0.02, R(0.4, 0.9), PZ0 + 0.1, PZ1, CON, shade(col, 0.25))
				for _ = 1, 3 do
					local xx = R(c0 + 0.2, c1 - 0.2)
					bar(D, "철근", V(xx, sy(xx) + 0.4, PZ0 + R(0.5, 0.9)), V(xx + R(-0.3, 0.3), sy(xx) + R(1.7, 2.6), PZ0 + R(0.4, 1)), 0.12)
				end
				table.insert(posts, { e + 0.8 })
				table.insert(posts, { n - 0.8 })
			else
				barrier(e, n - 0.08, col)
				table.insert(posts, { e + 0.8 }); table.insert(posts, { (e + n) / 2 }); if n - e > 6 then table.insert(posts, { n - 0.8 }) end
			end
			e = n
		end
		table.insert(posts, "끝")
	end
	withQuery(function()
		local c = XF + 0.72
		for k, q in ipairs(BREACH) do
			barrierRun(c, q[1])
			-- 부서진 끝: 낮아지는 밑동 + 철근
			for _, s in ipairs({ { q[1], 1 }, { q[2], -1 } }) do
				local u, hs = s[1], { R(1.4, 2), R(0.8, 1.2), R(0.35, 0.6) }
				for _, h in ipairs(hs) do
					local w = R(0.5, 1)
					local a, b = math.min(u, u + s[2] * w), math.max(u, u + s[2] * w)
					keep(sbox(B, "방호벽 깨짐", a, b, 0.02, h, PZ0 + R(0.05, 0.2), PZ1, CON, shade(C_CURB, R(0.2, 0.4))))
					u += s[2] * w
				end
				for _ = 1, 4 do
					local y, z = sy(s[1]) + R(0.5, 1.9), PZ0 + R(0.45, 0.95)
					keep(bar(D, "철근", V(s[1] - s[2] * 0.3, y, z), V(s[1] + s[2] * R(1.2, 2.8), math.max(y + R(-0.9, 0.3), sy(s[1]) + 0.45), z + R(-0.3, 0.5)), 0.12))
				end
			end
			c = q[2]
		end
		barrierRun(c, X1); posts[#posts] = nil
		barrierRun(X1, XE - 0.02)
		-- 난간: 방호벽 위 기둥 1.3 + 파이프
		local zr = PZ0 + 0.74
		local prev
		local function railLine(list, hgt, w)
			local pt
			for _, p in ipairs(list) do
				if p == "끝" then pt = nil
				else
					local base = p
					local r = rng:NextNumber()
					if r < 0.1 then
						mk(Rl, "난간 밑동", V(w, R(0.25, 0.5), w), CFrame.new(base + V(0, 0.13, 0)), RUS, C_RUST); pt = nil
					elseif r < 0.17 then
						nBent += 1
						keep(mk(Rl, "난간 기둥 휨", V(w, hgt, w), CFrame.new(base) * CFrame.Angles(R(0.1, 0.5), 0, R(-0.4, 0.4)) * CFrame.new(0, hgt / 2, 0), RUS, C_RUST)); pt = nil
					else
						local pp = keep(mk(Rl, "난간 기둥", V(w, hgt, w), CFrame.new(base + V(0, hgt / 2, 0)), RUS, C_RUST))
						if pp then
							local t = base + V(0, hgt - 0.12, 0)
							if pt and (t - pt).Magnitude < 5 then
								if rng:NextNumber() > 0.1 then keep(bar(Rl, "난간 손잡이", pt, t, 0.24)) end
								if hgt > 2 and rng:NextNumber() > 0.18 then keep(bar(Rl, "난간 중간대", pt - V(0, hgt / 2, 0), t - V(0, hgt / 2, 0), 0.2)) end
							elseif pt and rng:NextNumber() < 0.5 then keep(bar(Rl, "난간 손잡이 끊김", pt, pt + V(0.8, -0.5, R(-0.1, 0.3)).Unit * R(1.2, 2), 0.24)) end
							pt = t
						else pt = nil end
					end
				end
			end
		end
		local ls = {}
		for _, p in ipairs(posts) do if p == "끝" then table.insert(ls, p) else table.insert(ls, V(p[1] - (p[1] < X1 and 2.5 * math.sin(TH) or 0), sy(p[1]) + 2.5 * (p[1] < X1 and COS or 1), zr)) end end
		railLine(ls, 1.3, 0.28)
		-- 북쪽 옹벽 위 난간
		local ln, xx = {}, X0 + 0.8
		while xx < X1 - 0.4 do
			local ok = true
			for _, g in ipairs(capGone) do if xx > g[1] - 0.3 and xx < g[2] + 0.3 then ok = false end end
			if ok then table.insert(ln, V(xx, TOPW + 0.4, -1498.6)); xx += 3.6 else xx += 0.4 end
		end
		railLine(ln, 3, 0.3)
		-- 참 동쪽 끝 막는 방호벽 (x 798.8..800)
		for _, zr2 in ipairs({ { -1500, -1492.1 }, { -1492, -1484.1 }, { -1484, -1476.6 }, { -1474.4, -1469 } }) do
			local col = shade(C_CURB, R(0, 0.25))
			keep(box(B, "끝 방호벽 밑단", XE - 1.2, XE, 24.62, 25.45, zr2[1], zr2[2], CON, col))
			keep(box(B, "끝 방호벽", XE - 0.95, XE - 0.2, 25.45, 27.1, zr2[1], zr2[2], CON, col))
		end
		box(B, "방호벽 깨짐", XE - 1.1, XE - 0.1, 24.62, 25.1, -1476.5, -1475.4, CON, shade(C_CURB, 0.35))
	end)
	task.wait()

	-- ⑦ 빗물 얼룩: 텍스처 (scripts/wall_stain_textures.py, exports/texture_ids.json "WallStain")
	--   run 72×24 세 장이 이어짐 → 판에 바로 입히고(구멍 모양대로 잘림) 벽 위 끝 기준으로 맞춤.
	--   damp(바닥 때 72×4)·rust(녹물 2×6)는 투명한 얇은 판에. OffsetStuds 는 + 가 그림의 오른쪽·아래쪽에서 시작.
	local RUN = { "98280302343983", "111635284427537", "103664532531623" }
	local DAMP = { "107870287296763", "88747542207064", "124765539005528" }
	local RUST = { "86340396766385", "130029161708107", "119495795130445", "125908196976796" }
	local rt = Random.new(5150)
	local function RT(a, b) return a + (b - a) * rt:NextNumber() end
	local nSt = 0
	local function tex(p, face, id, tu, tv, u0, v0, tr)
		local t = Instance.new("Texture"); t.Name = "얼룩"; t.Texture = "rbxassetid://" .. id; t.Face = face
		t.StudsPerTileU = tu; t.StudsPerTileV = tv; t.OffsetStudsU = u0; t.OffsetStudsV = v0; t.Transparency = tr; t.Parent = p; nSt += 1
	end
	local function film(p)
		if p then p.Transparency = 1; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Material = Enum.Material.SmoothPlastic end
		return p
	end
	local BK, FR = Enum.NormalId.Back, Enum.NormalId.Front
	local low = {} -- 구멍 밑 깨진 조각 (녹물 시작)
	for _, w in ipairs({ { WN, X0 }, { WS, XF } }) do
		for _, p in ipairs(w[1]:GetChildren()) do
			if p.Name == "판" or p.Name == "판 깨짐" then
				local x0, y1 = p.Position.X - p.Size.X / 2, p.Position.Y + p.Size.Y / 2
				local d = p.Position.X - w[2]
				local k = math.floor(d / 8)
				local ref = w[1] == WN and TOPW or sy(w[2] + 8 * (k + 1)) - 1.5
				tex(p, BK, RUN[math.floor(d / 24) % 3 + 1], 24, 24, (x0 - w[2]) % 24, ref - y1, w[1] == WN and 0.05 or 0.12)
				if p.Name == "판 깨짐" then
					local y0 = p.Position.Y - p.Size.Y / 2
					if (math.abs(y0 - 0.5) < 0.1 or math.abs(y0 - 13.07) < 0.1) and p.Size.Y > 0.5 then table.insert(low, { p.Position.X, y1, w[1] == WN and ZN or ZS }) end
				end
			end
		end
	end
	-- 방호벽·가장자리 보
	for _, par in ipairs({ B, WS }) do
		for _, p in ipairs(par:GetChildren()) do
			local v0 = ({ ["방호벽"] = 0, ["방호벽 밑단"] = 1.65, ["가장자리 보"] = 2.5, ["보 깨짐"] = 2.8 })[p.Name]
			if v0 and p.ClassName == "Part" then
				tex(p, BK, RUN[rt:NextInteger(1, 3)], 24, 7, RT(0, math.max(0.1, 24 - p.Size.X)), v0, RT(0.15, 0.4))
				if p.Name == "방호벽" then tex(p, FR, RUN[rt:NextInteger(1, 3)], 24, 6, RT(0, math.max(0.1, 24 - p.Size.X)), 0, RT(0.2, 0.45)) end
			elseif p.Name == "끝 방호벽" then
				tex(p, Enum.NormalId.Left, RUN[rt:NextInteger(1, 3)], 24, 6, RT(0, 14), 0, RT(0.2, 0.4))
			end
		end
	end
	-- 바닥 때 (구멍 자리는 건너뜀)
	local function holeHit(par, a, b)
		for _, p in ipairs(par:GetChildren()) do
			if p.Name == "판 깨짐" and a < p.Position.X + p.Size.X / 2 and b > p.Position.X - p.Size.X / 2 then return true end
		end
	end
	local function dampRun(par, org, n, fn)
		for i = 0, n - 1 do
			for q = 0, 3 do -- 2 스터드씩 (구멍만 피하게)
				local a = org + 8 * i + 2 * q
				if not holeHit(par, a, a + 2) then
					local p, h = fn(a, a + 2)
					if p then film(p); tex(p, BK, DAMP[math.floor((a - org) / 24) % 3 + 1], 24, 4, (a - org) % 24, 4 - h, 0.1) end
				end
			end
		end
	end
	dampRun(WN, X0, 36, function(a, b)
		local h = math.min(4, TOPW - sy(b) - 0.05); if h < 0.3 then return end
		local xm = (a + b) / 2
		return mk(ST, "바닥 때", V((b - a) / COS, h, 0.03), CFrame.new(xm, sy(xm), ZN + 0.03) * CFrame.Angles(0, 0, TH) * CFrame.new(0, h / 2 + 0.01, 0)), h
	end)
	dampRun(WS, XF + 2, 38, function(a, b)
		local yb = a >= 512 and 1.1 or 0.6
		local h = math.min(4, sy(a) - 1.55 - yb); if h < 0.4 or b > XE then return end
		return mk(ST, "바닥 때", V(b - a, h, 0.03), CFrame.new((a + b) / 2, yb + h / 2 + 0.01, ZS + 0.03)), h
	end)
	-- 녹물: 드러난 철근 밑 · 물구멍 밑 · 북쪽 난간 기둥 밑
	local function rustAt(x, y, z, sc, tr)
		local yb = z == ZN and sy(x + 1) + 0.02 or (x >= 511 and 1.12 or 0.62)
		local h = math.min(6 * sc, y - yb); if h < 0.4 then return end
		local p = film(mk(ST, "녹물", V(2 * sc, h, 0.02), CFrame.new(x, y - h / 2, z + 0.065)))
		tex(p, BK, RUST[rt:NextInteger(1, 4)], 2 * sc, 6 * sc, 0, 0, tr)
	end
	for _, q in ipairs(low) do if rt:NextNumber() < 0.75 then rustAt(q[1], q[2] - 0.02, q[3], RT(0.45, 0.85), RT(0.05, 0.3)) end end
	for _, w in ipairs(weeps) do if not holeHit(WS, w[1] + 2.4, w[1] + 4) then rustAt(w[1] + 3.2, w[2] - 0.24, ZS, RT(0.5, 0.9), RT(0, 0.3)) end end
	for _, p in ipairs(Rl:GetChildren()) do
		if p.Position.Z < -1498 and (p.Name == "난간 기둥" or p.Name == "난간 밑동") and rt:NextNumber() < 0.28 then rustAt(p.Position.X, TOPW - 0.02, ZN, RT(0.6, 1.1), RT(0.2, 0.5)) end
	end

	-- ⑧ 벽에 묻히는 손상·풀 조각은 z 로만 밀기
	local nMv = 0
	for _, k in ipairs(OP7:GetChildren()) do
		if k.Name ~= "RoadPaint" then
			for _, o2 in ipairs(k:GetChildren()) do
				local ps = o2:IsA("BasePart") and { o2 } or o2:GetDescendants()
				local a, b = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
				for _, p in ipairs(ps) do if p:IsA("BasePart") then local c, d = ext(p); a = a:Min(c); b = b:Max(d) end end
				if a.X > 470 and b.X < 762 and a.Z > -1501 and b.Z < -1466 and a.Y < 26 then
					local dz = 0
					if a.Z < ZN + 0.1 then dz = ZN + 0.1 - a.Z elseif b.Z > PZ0 - 0.06 and b.X > XF then dz = PZ0 - 0.06 - b.Z end
					if dz ~= 0 then
						o2:SetAttribute("ER_OrigCF", o2:GetPivot()); o2:PivotTo(o2:GetPivot() + V(0, 0, dz)); nMv += 1
					end
				end
			end
		end
	end

	-- ⑨ 잔해 (받침 = 찻길·보도·참·자기 잔해), 풀, 참 흰 선
	local SUP = { PAVE, S, D, BOALL["길"] }
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
	local opA = OverlapParams.new(); opA.FilterType = Enum.RaycastFilterType.Exclude
	local function place(name, sizeFn, xr, zr, tilt, col, tries, yawFix)
		for _ = 1, tries or 25 do
			local size = sizeFn(); local xx, zz = R(xr[1], xr[2]), R(zr[1], zr[2])
			rp.FilterDescendantsInstances = SUP
			local h0 = workspace:Raycast(V(xx, 31, zz), V(0, -40, 0), rp)
			if h0 then
				local n = h0.Normal
				local up = CFrame.lookAlong(V(), n:Cross(V(0, 0, 1)).Magnitude > 0.1 and n:Cross(V(0, 0, 1)) or V(1, 0, 0), n)
				local rot = up.Rotation * CFrame.Angles(0, yawFix and R(-yawFix, yawFix) or R(0, math.pi * 2), 0) * CFrame.Angles(R(-tilt, tilt), 0, R(-tilt, tilt))
				-- 꼭짓점마다 받침까지 거리를 재서 가장 먼저 닿는 높이에
				local drop, okc = -1e9, true
				for _, c in ipairs(corners(rot, size)) do
					local h = workspace:Raycast(V(xx + c.X, 31, zz + c.Z), V(0, -40, 0), rp)
					if not h or math.abs(h.Position.Y - h0.Position.Y) > 1.2 then okc = false break end
					drop = math.max(drop, h.Position.Y - c.Y)
				end
				if okc then
					local p = mk(D, name, size, CFrame.new(xx, drop + 0.02, zz) * rot, CON, col)
					opA.FilterDescendantsInstances = { p, T }
					local bad = false
					for _, h in ipairs(workspace:GetPartsInPart(p, opA)) do if h.Parent.Name ~= "RoadPaint" then bad = true break end end
					if not bad then return p end
					p:Destroy()
				end
			end
		end
	end
	local nRub, nBig, nTuft = 0, 0, 0
	withQuery(function()
		for _, z in ipairs(rubble) do
			for _ = 1, z[5] do
				if place("잔해", function() return V(R(0.4, 1.5), R(0.25, 0.7), R(0.35, 1.1)) end, { z[1], z[2] }, { z[3] + 0.3, z[4] }, 0.2, shade(z[6], R(0, 0.35))) then nRub += 1 end
			end
		end
		for _, q in ipairs(BREACH) do
			-- 밑 보도·입구 차도로 떨어진 토막 + 찻길 위 부스러기
			for _ = 1, 2 do if place("떨어진 방호벽", function() return V(R(2.4, 4.2), 0.72, R(1.3, 1.7)) end, { q[1] - 2, q[2] + 2 }, { ZS + 1.4, ZS + 5.5 }, 0.05, shade(C_CURB, R(0.1, 0.3)), 60) then nBig += 1 end end
			for _ = 1, 12 do if place("잔해", function() return V(R(0.4, 1.5), R(0.25, 0.8), R(0.4, 1.2)) end, { q[1] - 1, q[2] + 1 }, { ZS + 0.7, ZS + 5 }, 0.25, shade(C_CURB, R(0.05, 0.4))) then nRub += 1 end end
			for _ = 1, 6 do if place("잔해", function() return V(R(0.3, 0.9), R(0.2, 0.5), R(0.3, 0.8)) end, { q[1] - 1, q[2] + 1 }, { PZ0 - 3, PZ0 - 0.5 }, 0.25, shade(C_CURB, R(0.05, 0.4))) then nRub += 1 end end
		end
		for _, g in ipairs(capGone) do
			if place("떨어진 갓돌", function() return V(R(2, 3.5), 0.4, R(0.9, 1.5)) end, { g[1], g[2] }, { ZN + 1, ZN + 3 }, 0.06, shade(C_CURB, 0.2), 60) then nBig += 1 end
		end
		for _ = 1, 26 do if place("잔해", function() return V(R(0.3, 1), R(0.2, 0.5), R(0.3, 0.8)) end, { X0 + 4, X1 - 2 }, { ZN + 0.5, ZN + 1.6 }, 0.25, shade(C_WALL, R(0, 0.4))) then nRub += 1 end end
		-- 풀 (Overpass7/Nature10 램프 위 포기 복제): 북쪽 벽 밑·방호벽 밑
		local src = {}
		for _, o2 in ipairs(OP7.Nature10:GetChildren()) do
			local q = o2:GetPivot().Position
			if string.sub(o2.Name, 1, 7) == "RG_Tuft" and q.X > 480 and q.X < 750 and q.Z < -1466 and q.Z > -1499 and q.Y < 26 then table.insert(src, o2) end
		end
		for _ = 1, 400 do
			if nTuft >= 26 or #src == 0 then break end
			local o2 = src[rng:NextInteger(1, #src)]
			local p0 = o2:GetPivot()
			local c = o2:Clone(); c:SetAttribute("ER_OrigCF", nil)
			local nx = R(486, 752)
			local ca, cb = ext(c:IsA("BasePart") and c or c:FindFirstChildWhichIsA("BasePart", true))
			local nz = rng:NextNumber() < 0.65 and ZN + 0.1 - ca.Z or PZ0 - 0.06 - cb.Z
			c:PivotTo(p0 + V(nx - p0.X, sy(nx) - sy(p0.X), nz))
			c.Parent = G
			local bad = false
			for _, p in ipairs(c:IsA("BasePart") and { c } or c:GetDescendants()) do
				if p:IsA("BasePart") then
					opA.FilterDescendantsInstances = { c, T, PAVE, S, OP7.RoadPaint }
					if #workspace:GetPartBoundsInBox(p.CFrame, p.Size, opA) > 0 then bad = true end
				end
			end
			if bad or (inBreach(nx - 1, nx + 1) and nz > 0) then c:Destroy() else nTuft += 1 end
		end
		for _, p in ipairs(G:GetDescendants()) do if p:IsA("BasePart") then p.CanQuery = false end end
	end)
	-- 참 흰 선 (램프 남쪽 선을 그대로 이어)
	local ln = {}
	for _, p in ipairs(OP7.RoadPaint:GetChildren()) do
		if p:IsA("BasePart") and math.abs(p.Position.Z + 1469.5) < 0.1 and p.Position.X > 600 and p.Position.X < 755 then table.insert(ln, p) end
	end
	table.sort(ln, function(a, b) return a.Position.X < b.Position.X end)
	for i, xx in ipairs({ 766.2, 778.2, 790.2 }) do
		local p = ln[i * 3]
		if p then
			local c = p:Clone(); c.CFrame = CFrame.new(xx, 24.612, -1469.5) * (CFrame.Angles(0, 0, TH):Inverse() * p.CFrame.Rotation); c.Parent = G
		end
	end
	local np = 0; for _, p in ipairs(F:GetDescendants()) do if p:IsA("BasePart") then np += 1 end end
	return string.format("파트 %d | 판 구멍 %d, 갓돌 빠짐 %d, 얼룩 %d, 폐차에 닿아 뺀 조각 %d, 큰 토막 %d, 잔해 %d, 풀 %d, 민 조각 %d, 선 %d | %s", np, nHole, #capGone, nSt, nDrop, nBig, nRub, nTuft, nMv, #ln, table.concat(moved, ", "))
end

if STAGE == 2 then
	local F = workspace.Town2_EastRamp
	local out = {}
	local function full(p) return (p:GetFullName():gsub("^Workspace%.", "")) end
	-- 1) 겹침 (CanQuery 켜고). 정한 묻힘 = 입구 이음이 땅에 박히는 것
	withQuery(function()
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
		local hits, n, seam = {}, 0, 0
		for _, p in ipairs(F:GetDescendants()) do
			if p:IsA("BasePart") and not p:IsDescendantOf(F["풀·차선"]) and p.Parent.Name ~= "얼룩" then -- 얼룩 = 투명한 얇은 막
				for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
					if p.Name == "입구 이음" and (h.Name == "램프 입구 차도" or h == PAVE or h.Name == "동쪽 램프 밑") then seam += 1
					elseif h.Parent.Name ~= "RoadPaint" then
						local k = p.Parent.Name .. "/" .. p.Name .. " ↔ " .. full(h); if not hits[k] then n += 1; hits[k] = p.Position end
					end
				end
			end
		end
		local c = 0
		for k, q in pairs(hits) do c += 1; if c <= 25 then table.insert(out, string.format("  겹침 %s (%.1f,%.1f,%.1f)", k, q.X, q.Y, q.Z)) end end
		table.insert(out, "겹침(밖) " .. n .. " / 입구 이음이 땅에 박힘(정한 것) " .. seam)
	end)
	local op2 = OverlapParams.new(); op2.FilterType = Enum.RaycastFilterType.Include; op2.FilterDescendantsInstances = { F }
	local function skip(p) return p.Parent.Name == "얼룩" or p.Name == "철근" or p.Parent.Name == "난간" or p:IsDescendantOf(F["풀·차선"]) end
	local nin, ex = 0, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and not skip(p) then
			for _, h in ipairs(workspace:GetPartsInPart(p, op2)) do
				if not skip(h) then nin += 1; if #ex < 12 then table.insert(ex, string.format("%s↔%s x%.1f y%.1f", p.Name, h.Name, p.Position.X, p.Position.Y)) end end
			end
		end
	end
	table.insert(out, "겹침(안) " .. nin .. " " .. table.concat(ex, " | "))
	-- 2) 뜬 조각: 어느 꼭짓점이든 밑 0.3 안에 받침
	local nf, fx = 0, {}
	for _, p in ipairs(F["잔해"]:GetChildren()) do
		if p.Name ~= "철근" then
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { p }
			local best = 1e9
			for _, c in ipairs(corners(p.CFrame, p.Size)) do
				local r = workspace:Raycast(c + V(0, 0.05, 0), V(0, -6, 0), rp); if r then best = math.min(best, c.Y - r.Position.Y) end
			end
			if best > 0.15 then nf += 1; table.insert(fx, string.format("%s x%.1f z%.1f 틈 %.2f", p.Name, p.Position.X, p.Position.Z, best)) end
		end
	end
	-- 철근·방호벽: 다른 조각에 닿아 있는지
	local nr = 0
	for _, par in ipairs({ "잔해", "방호벽", "난간", "북쪽 옹벽", "남쪽 옹벽" }) do
		for _, p in ipairs(F[par]:GetChildren()) do
			if par ~= "잔해" or p.Name == "철근" then
				local o3 = OverlapParams.new(); o3.FilterType = Enum.RaycastFilterType.Exclude; o3.FilterDescendantsInstances = { p, T, PROPS }
				if #workspace:GetPartBoundsInBox(p.CFrame, p.Size + V(0.12, 0.12, 0.12), o3) == 0 then nr += 1; table.insert(fx, string.format("%s/%s x%.1f y%.1f", par, p.Name, p.Position.X, p.Position.Y)) end
			end
		end
	end
	table.insert(out, "뜬 조각 " .. nf .. ", 안 붙은 조각 " .. nr .. " " .. table.concat(fx, " | ", 1, math.min(#fx, 12)))
	-- 폐차 바퀴 밑 틈
	local rpW = RaycastParams.new(); rpW.FilterType = Enum.RaycastFilterType.Include; rpW.FilterDescendantsInstances = { BOALL["길"], T }
	for _, c in ipairs(PROPS.WrecksOverpass:GetChildren()) do
		local id = string.sub(c.Name, 1, 3)
		if id == "O66" or id == "O69" or id == "O71" then
			local s = id .. " 바퀴 밑 틈"
			for _, p in ipairs(c:GetChildren()) do
				if string.find(p.Name, "Tire") then
					for _, sx in ipairs({ -1, 1 }) do for _, sz in ipairs({ -1, 1 }) do
						local w = p.CFrame * V(sx * p.Size.X / 2 * 0.85, -p.Size.Y / 2, sz * p.Size.Z / 2 * 0.94)
						local h = workspace:Raycast(w + V(0, 3, 0), V(0, -10, 0), rpW); s ..= h and string.format(" %.2f", w.Y - h.Position.Y) or " 없음"
					end end
				end
			end
			table.insert(out, s)
		end
	end
	-- 3) 지형: 찻길·참·출구 위, 옹벽 앞면으로 나온 것
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = { T }
	local nt, ne, nw, ext2 = 0, 0, 0, {}
	for x = 472.25, 799.5, 0.75 do for z = ZN + 0.1, ZS - 0.1, 0.8 do
		local y = sy(x); local r = workspace:Raycast(V(x, y + 14, z), V(0, -14, 0), rpT)
		if r then nt += 1; if #ext2 < 5 then table.insert(ext2, string.format("%.1f/%.1f +%.2f", x, z, r.Position.Y - y)) end end
	end end
	for x = 761, 799, 2 do for z = -1519, -1500.5, 1.5 do if workspace:Raycast(V(x, 36, z), V(0, -11.38, 0), rpT) then ne += 1 end end end
	for x = 473, 759, 2 do for y = sy(x) + 0.2, 25, 0.8 do if workspace:Raycast(V(x, y, -1480), V(0, 0, ZN + 1480), rpT) then nw += 1 end end end
	table.insert(out, string.format("지형: 찻길 위 %d %s, 출구 %d, 옹벽 앞 %d", nt, table.concat(ext2, " "), ne, nw))
	-- 4) 길찾기
	local PS = game:GetService("PathfindingService")
	local function test(a, b, label)
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok = pcall(function() p:ComputeAsync(a, b) end)
		local s = label .. ": " .. (ok and p.Status.Name or "오류")
		if ok and p.Status == Enum.PathStatus.Success then
			local w, len, off, jump, up, bad = p:GetWaypoints(), 0, 0, 0, 0, ""
			for i, q in ipairs(w) do
				if i > 1 then len += (q.Position - w[i - 1].Position).Magnitude end
				if q.Action == Enum.PathWaypointAction.Jump then jump += 1 end
				local P = q.Position
				if P.X > 500 and P.X < 755 then if P.Z < ZS and math.abs(P.Y - sy(P.X)) < 1.5 then up += 1 else off += 1; if off <= 4 then bad ..= string.format(" (%.0f,%.1f,%.0f)", P.X, P.Y, P.Z) end end end
			end
			s ..= string.format(" 길이 %.0f, 점 %d, 램프 위 %d·벗어남 %d%s, 점프 %d", len, #w, up, off, bad, jump)
		end
		table.insert(out, s)
	end
	local A, C, M = V(462, 2, -1436), V(785, 26, -1512), V(700, 26, -1536)
	test(A, C, "L0 북쪽 길 → 참 출구"); test(C, A, "참 출구 → L0")
	test(A, M, "L0 → L1 앞길"); test(M, A, "L1 앞길 → L0")
	return table.concat(out, "\n")
end
