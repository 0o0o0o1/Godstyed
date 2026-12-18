-- Town2 옹벽 전부를 동쪽 램프(⑦-15) 옹벽처럼 (2026-12-17, ⑦-16) → `Workspace.Town2_RetainingWalls`
-- 방식: 블록아웃 몸은 제자리에 두고 앞면만 0.5 (작은 벽 0.4) 물린 뒤, 비운 자리에 8 간격 판을 끼움 → 벽 앞면 위치는 그대로라 보도 소품과 안 겹침.
--   고친 파트는 속성 RW_Size·RW_CF·RW_Color 에 원래 값. 직접 붙인 텍스처 이름 = "RW얼룩".
-- ① 큰 옹벽 옹벽24_0/_1/_2 (앞면 z −1468): 몸 윗면 23.5 로 통일 (24_1 은 24.7, 24_2 는 24.5 로 지형 24.5 를 덮어 빈 콘크리트였음 → 24_0 처럼 흙·풀이 드러남)
--     판 2단 (가로 줄눈 13) → 벽 머리 25.2 + 갓돌 25.6 + 녹슨 난간 (램프 북벽·대계단 옆벽과 같은 높이), 뒤에 콘크리트 길 z −1478..−1470.7 (24.7).
--     24_1 동쪽 끝면 (x 472, 램프 입구) 도 판·갓돌·난간.
--     지형: 앞 두 칸 (z −1476..−1468) 을 비움 — 화면에서 절벽 면이 벽 앞으로 부풀어 나오던 것. 원본 = Bin 의 TB_0..2 (속성 Corner).
-- ② RoadEnds.옹벽_G 5 (앞면 x −472): 판 + 갓돌 + 난간 + 얼룩. 계단진 윗면은 사용자가 Workspace 바로 밑에 둔 쐐기 `Part` 3 개 (z −1454..−1406) 를 따라 비스듬히.
--     그 쐐기는 지우지 않고 앞면만 0.5 물림 (속성 RW_*). 없으면 같은 모양을 직접 채움.
-- ⑤ 벽에 박혀 있던 폐차는 가장 가까운 빈 자리로 밀어 냄 (속성 RW_OrigCF, 0 으로 되돌리면 제자리).
-- ③ HillRoad.가장자리: 옹벽 35 = 판 + 갓돌 + 얼룩, 받침벽·방호벽 = 얼룩 텍스처 (받침벽은 줄눈도).
-- 지형은 앞으로 나온 흙도 깎음: 옹벽_G 자리 칸 (TB_G), 언덕길 벽 앞 (③b, TB_H*). 지형 레이는 쓴 다음 프레임부터 바뀜.
-- 화면 확인은 screen_capture 의 camera_position/look_at_position 으로 (카메라 CFrame 만 바꾸면 각도가 어긋남).
-- _G.RW_STAGE = 0 (되돌리기) / 1 (만들기) / 2 (겹침·뜬 것·지형·길찾기 검사)
-- 동쪽 램프(ER) 를 되돌리거나 다시 지으면 x 448..472 지형이 ER 사본으로 덮임 → 그 뒤 이것도 1 로 다시.
local STAGE = _G.RW_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local BOALL = workspace.Town2_Blockout
local CLF = BOALL["옹벽절벽"]
local PROPS = workspace.Town2_Props
local RE = workspace.Town2_RoadEnds
local HE = workspace.Town2_HillRoad["가장자리"]
local CON, RUS = Enum.Material.Concrete, Enum.Material.CorrodedMetal
local E = 0.01
local ZF, TOPW = -1468, 25.2
local BIG = { { n = "옹벽24_0", x0 = -472, x1 = -44, dir = -1 }, { n = "옹벽24_1", x0 = 44, x1 = 472, dir = 1, east = true }, { n = "옹벽24_2", x0 = 800, x1 = 900, dir = 1 } }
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
-- Town2_Props 의 풀·손상·폐차 몸은 CanQuery 가 꺼져 겹침 검사에 안 잡힘 → 잠깐 켬
local function withQuery(fn)
	local tmp = {}
	for _, p in ipairs(PROPS:GetDescendants()) do
		if p:IsA("BasePart") and not p.CanQuery then
			local q = p.Position
			if (q.X > -500 and q.X < 920 and q.Z > -1520 and q.Z < -1370) or (q.X > -920 and q.X < -290 and q.Z < -1700 and q.Z > -2110) then p.CanQuery = true; table.insert(tmp, p) end
		end
	end
	local ok, r = pcall(fn)
	for _, p in ipairs(tmp) do p.CanQuery = false end
	if not ok then error(r) end
	return r
end
local function userWedges()
	local t = {}
	for _, p in ipairs(workspace:GetChildren()) do
		if p:IsA("Part") and p.Shape == Enum.PartType.Wedge and p.Position.X > -476 and p.Position.X < -471 and p.Position.Z > -1456 and p.Position.Z < -1404 then table.insert(t, p) end
	end
	return t
end
local function bodies()
	local t = userWedges()
	for _, w in ipairs(BIG) do table.insert(t, CLF[w.n]) end
	for _, p in ipairs(RE:GetChildren()) do if p.Name == "옹벽_G" then table.insert(t, p) end end
	for _, p in ipairs(HE:GetChildren()) do table.insert(t, p) end
	return t
end

local function undo()
	local old = workspace:FindFirstChild("Town2_RetainingWalls"); if old then old:Destroy() end
	for _, p in ipairs(bodies()) do
		if p:GetAttribute("RW_Size") then
			p.Size = p:GetAttribute("RW_Size"); p.CFrame = p:GetAttribute("RW_CF"); p.Color = p:GetAttribute("RW_Color")
			p:SetAttribute("RW_Size", nil); p:SetAttribute("RW_CF", nil); p:SetAttribute("RW_Color", nil)
		end
		for _, t in ipairs(p:GetChildren()) do if t.Name == "RW얼룩" then t:Destroy() end end
	end
	for _, m in ipairs(PROPS:GetDescendants()) do
		local o = m:IsA("PVInstance") and m:GetAttribute("RW_OrigCF")
		if o then m:PivotTo(o); m:SetAttribute("RW_OrigCF", nil) end
	end
	local bin = SS:FindFirstChild("Town2_RetainingWalls_Bin")
	if bin then
		for _, tb in ipairs(bin:GetChildren()) do
			if tb:IsA("TerrainRegion") then local c = tb:GetAttribute("Corner"); T:PasteRegion(tb, Vector3int16.new(c.X, c.Y, c.Z), true) end
		end
		bin:Destroy()
	end
end

if STAGE == 0 then undo(); return "되돌림" end

if STAGE == 1 then
	undo()
	local bin = Instance.new("Folder"); bin.Name = "Town2_RetainingWalls_Bin"; bin.Parent = SS
	-- 지형: 앞 두 칸 비움 (맨 밑 칸은 보도 밑 땅으로 남김)
	local trG = T:CopyRegion(Region3int16.new(Vector3int16.new(-120, -2, -371), Vector3int16.new(-116, 7, -344)))
	trG.Name = "TB_G"; trG:SetAttribute("Corner", V(-120, -2, -371)); trG.Parent = bin
	local trE = T:CopyRegion(Region3int16.new(Vector3int16.new(198, -2, -369), Vector3int16.new(226, 7, -360)))
	trE.Name = "TB_E"; trE:SetAttribute("Corner", V(198, -2, -369)); trE.Parent = bin
	for i, w in ipairs(BIG) do
		local c0 = Vector3int16.new(w.x0 / 4 - 1, -1, -370)
		local tr = T:CopyRegion(Region3int16.new(c0, Vector3int16.new(w.x1 / 4 + 1, 7, -366)))
		tr.Name = "TB_" .. (i - 1); tr:SetAttribute("Corner", V(c0.X, c0.Y, c0.Z)); tr.Parent = bin
		local r3 = Region3.new(V(w.x0, -4, -1476), V(w.x1, 28, -1468))
		local m, o = T:ReadVoxels(r3, 4)
		for a = 1, o.Size.X do for b = 1, o.Size.Y do for c = 1, o.Size.Z do
			if b == 1 then o[a][b][c] = math.min(o[a][b][c], 0.6) else o[a][b][c] = 0; m[a][b][c] = Enum.Material.Air end
		end end end
		T:WriteVoxels(r3, 4, m, o)
	end
	do -- 옹벽_G: 벽 자리 칸 (x −476..−472) 과 앞 칸을 비움. 벽 밑·모서리로 흙이 비어져 나오던 것
		local r3 = Region3.new(V(-476, -4, -1476), V(-468, 28, -1380))
		local m, o = T:ReadVoxels(r3, 4)
		for a = 1, o.Size.X do for b = 1, o.Size.Y do for c = 1, o.Size.Z do
			if a == 2 and b == 1 then o[a][b][c] = math.min(o[a][b][c], 0.5) else o[a][b][c] = 0; m[a][b][c] = Enum.Material.Air end
		end end end
		T:WriteVoxels(r3, 4, m, o)
	end
	do -- 옹벽24_2 앞 흙더미 (x 804..844, 높이 8 까지): 벽 밑은 바닥까지, 남쪽으로 갈수록 덜 깎아 비스듬히
		local r3 = Region3.new(V(800, -4, -1468), V(900, 28, -1448))
		local m, o = T:ReadVoxels(r3, 4)
		local TOP = { 5.2, 3.5, 1.4, 0, 0 } -- z 칸마다 윗면 한도 (−1466 이 1 번째 = 벽 쪽)
		for a = 1, o.Size.X do for b = 1, o.Size.Y do for c = 1, o.Size.Z do
			local lim = b == 1 and (c <= 2 and 0.6 or 1) or math.clamp((TOP[6 - c] - (b - 2) * 4) / 4, 0, 1)
			if o[a][b][c] > lim then o[a][b][c] = lim; if lim <= 0 then m[a][b][c] = Enum.Material.Air end end
		end end end
		T:WriteVoxels(r3, 4, m, o)
	end
	task.wait(0.4) -- 지형 레이는 쓴 다음 프레임부터 바뀜

	local F = Instance.new("Folder"); F.Name = "Town2_RetainingWalls"; F.Parent = workspace
	local function model(n) local x = Instance.new("Model"); x.Name = n; x.Parent = F; return x end
	local rng = Random.new(71618)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local C_WALL = Color3.fromRGB(140, 134, 124)
	local C_CORE = Color3.fromRGB(98, 93, 85)
	local C_PATH = Color3.fromRGB(138, 135, 128) -- 대계단 디딤판
	local C_CURB = Color3.fromRGB(178, 175, 166)
	local C_RUST = Color3.fromRGB(74, 57, 47)
	local C_HILL = Color3.fromRGB(128, 126, 122)
	local C_HOLE = Color3.fromRGB(48, 40, 35)
	local function shade(c, a) return c:Lerp(Color3.fromRGB(92, 88, 82), a) end
	local function wcol(c) return shade(c, rng:NextNumber() < 0.2 and R(0.2, 0.35) or R(0, 0.14)) end
	local function mk(par, name, size, cf, mat, col)
		local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
		p.Material = mat or CON; p.Color = col or C_WALL
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end
	local function box(par, name, x0, x1, y0, y1, z0, z1, col)
		if x1 - x0 < 0.06 or y1 - y0 < 0.06 or z1 - z0 < 0.03 then return nil end
		return mk(par, name, V(x1 - x0 - 2 * E, y1 - y0 - 2 * E, z1 - z0 - 2 * E), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), CON, col)
	end
	local function bar(par, name, a, b, w)
		return mk(par, name, V(w, w, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), RUS, C_RUST)
	end
	local function setBody(p, size, cf, col)
		p:SetAttribute("RW_Size", p.Size); p:SetAttribute("RW_CF", p.CFrame); p:SetAttribute("RW_Color", p.Color)
		p.Size = size; p.CFrame = cf; p.Color = col
	end

	-- 얼룩 텍스처 (exports/texture_ids.json "WallStain"). OffsetStuds 는 + 가 그림의 오른쪽·아래쪽에서 시작
	local RUN = { "98280302343983", "111635284427537", "103664532531623" }
	local DAMP = { "107870287296763", "88747542207064", "124765539005528" }
	local RUST = { "86340396766385", "130029161708107", "119495795130445", "125908196976796" }
	local FA = Enum.NormalId
	local nTex = 0
	local function tex(p, face, id, tu, tv, u0, v0, tr, nm)
		local t = Instance.new("Texture"); t.Name = nm or "얼룩"; t.Texture = "rbxassetid://" .. id; t.Face = face
		t.StudsPerTileU = tu; t.StudsPerTileV = tv; t.OffsetStudsU = u0; t.OffsetStudsV = v0; t.Transparency = tr; t.Parent = p; nTex += 1
	end
	local function film(p)
		p.Transparency = 1; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Material = Enum.Material.SmoothPlastic
		return p
	end
	local function runOf(u) return RUN[math.floor(u / 24) % 3 + 1] end
	local function dampOf(u) return DAMP[math.floor(u / 24) % 3 + 1] end
	local function rustId() return RUST[rng:NextInteger(1, 4)] end

	local rubble, capGone, low, weeps, joints, railBits = {}, {}, {}, {}, {}, {}
	local nHole, nBent = 0, 0
	local D, ST, G = model("잔해"), model("얼룩"), model("풀")

	-- 난간 (램프와 같은 것): list = 갓돌 윗면 점들
	local function railLine(par, list, hgt, w)
		local pt, first, last
		for _, base in ipairs(list) do
			local r = rng:NextNumber()
			if r < 0.1 then mk(par, "난간 밑동", V(w, R(0.25, 0.5), w), CFrame.new(base + V(0, 0.13, 0)), RUS, C_RUST); pt = nil
			elseif r < 0.17 then
				nBent += 1
				mk(par, "난간 기둥 휨", V(w, hgt, w), CFrame.new(base) * CFrame.Angles(R(0.1, 0.5) * (rng:NextNumber() < 0.7 and 1 or -1), 0, R(-0.4, 0.4)) * CFrame.new(0, hgt / 2, 0), RUS, C_RUST); pt = nil
			else
				mk(par, "난간 기둥", V(w, hgt, w), CFrame.new(base + V(0, hgt / 2, 0)), RUS, C_RUST)
				local t = base + V(0, hgt - 0.12, 0)
				first = first or t; last = t
				if pt and (t - pt).Magnitude < 5.2 then
					if rng:NextNumber() > 0.1 then bar(par, "난간 손잡이", pt, t, 0.24) end
					if rng:NextNumber() > 0.18 then bar(par, "난간 중간대", pt - V(0, hgt / 2, 0), t - V(0, hgt / 2, 0), 0.2) end
				elseif pt and rng:NextNumber() < 0.5 then
					bar(par, "난간 손잡이 끊김", pt, pt + ((t - pt).Unit * 0.8 + V(0, -0.5, 0)).Unit * R(1.2, 2), 0.24)
				end
				pt = t
			end
		end
		return first, last
	end

	-- ① 큰 옹벽 --------------------------------------------------------------
	-- 구멍 난 판 (램프와 같음): 안쪽 몸이 드러나고 철근
	local function panel(par, x0, x1, y0, y1, col, hole)
		local z0, z1 = ZF - 0.5, ZF
		if not hole then box(par, "판", x0, x1, y0, y1, z0, z1, col); return end
		nHole += 1
		local n = rng:NextInteger(4, 6)
		local hx0, hx1, hy0, hy1 = hole[1], hole[2], hole[3], hole[4]
		box(par, "판", x0, hx0, y0, y1, z0, z1, col)
		box(par, "판", hx1, x1, y0, y1, z0, z1, col)
		local w = (hx1 - hx0) / n
		for i = 1, n do
			local u = math.abs((i - 0.5) / n - 0.5) * 2
			local mid, hh = (hy0 + hy1) / 2, (hy1 - hy0) / 2 * (1 - u * u * 0.75)
			local lo, hi = mid - hh * R(0.75, 1.1), mid + hh * R(0.75, 1.1)
			local a, b = hx0 + w * (i - 1), hx0 + w * i
			box(par, "판 깨짐", a, b, y0, math.max(y0, lo), z0, z1, shade(col, R(0.05, 0.2)))
			box(par, "판 깨짐", a, b, math.min(y1, hi), y1, z0, z1, shade(col, R(0.05, 0.2)))
			table.insert(low, { (a + b) / 2, math.max(y0, lo) })
			local xx = (a + b) / 2 + R(-0.15, 0.15)
			if rng:NextNumber() < 0.8 and hi - lo > 0.8 then
				bar(D, "철근", V(xx, math.max(lo, y0) + 0.02, (z0 + z1) / 2), V(xx + R(-0.12, 0.12), math.min(hi, y1) - 0.02, (z0 + z1) / 2 + R(-0.1, 0.1)), 0.13)
			end
		end
	end
	local HOLES = { -- 판 번호 (24_0 은 대계단 쪽부터, 나머지는 서쪽부터) → 단 (1 아래, 2 위)
		["옹벽24_0"] = { [5] = 1, [13] = 2, [20] = 1, [31] = 1, [38] = 2, [47] = 1 },
		["옹벽24_1"] = { [8] = 1, [16] = 2, [24] = 1, [33] = 2, [41] = 1, [51] = 2 },
		["옹벽24_2"] = { [6] = 2 },
	}
	local rpY = RaycastParams.new(); rpY.FilterType = Enum.RaycastFilterType.Include; rpY.FilterDescendantsInstances = { BOALL["길"], T }
	local function footY(x, z) local h = workspace:Raycast(V(x, 5, z), V(0, -8, 0), rpY); return h and h.Position.Y or 0.5 end
	for _, w in ipairs(BIG) do
		local M, RL = model(w.n), model(w.n .. " 난간")
		local body = CLF[w.n]
		local bot = body.Position.Y - body.Size.Y / 2
		local bx1 = w.east and w.x1 - 0.5 or w.x1
		setBody(body, V(bx1 - w.x0, 23.5 - bot, 31.5), CFrame.new((w.x0 + bx1) / 2, (23.5 + bot) / 2, ZF - 0.5 - 15.75), C_CORE)
		local x0, x1 = w.x0 + (w.n == "옹벽24_2" and 0.02 or 0), w.x1
		local hx1 = w.east and x1 - 2.7 or x1
		local org = w.dir == 1 and w.x0 or w.x1
		local n = math.ceil((w.x1 - w.x0) / 8 - 0.01)
		local function span(i)
			if w.dir == 1 then return math.max(org + 8 * (i - 1), x0), math.min(org + 8 * i, w.x1) end
			return math.max(org - 8 * i, w.x0), org - 8 * (i - 1)
		end
		-- 판 2단
		for i = 1, n do
			local a, b = span(i)
			local pa, pb = a + (a > w.x0 + 0.1 and 0.07 or 0), b - (b < w.x1 - 0.1 and 0.07 or 0)
			local pc = wcol(C_WALL)
			for row, yr in ipairs({ { 0.5, 12.93 }, { 13.07, TOPW } }) do
				local hole
				if HOLES[w.n][i] == row then
					local wd, hh = R(3.2, 5.2), R(2.6, 4.5)
					local hx = R(pa + 0.5, pb - 0.5 - wd)
					local hy = row == 1 and R(1.9, 4.2) or R(14.5, 19.5)
					hole = { hx, hx + wd, hy, hy + hh }
					table.insert(rubble, { hx - 0.8, hx + wd + 0.8, ZF + 0.15, ZF + 3, 8, C_WALL })
				end
				panel(M, pa, pb, yr[1], yr[2], row == 1 and pc or shade(pc, R(0, 0.06)), hole)
			end
		end
		-- 벽 머리
		local xx = x0
		while xx < x1 - 0.1 do
			local b = math.min(xx + 16, x1)
			box(M, "벽 머리", xx, math.min(b, bx1), 23.5, TOPW, ZF - 2.7, ZF - 0.5, shade(C_WALL, R(0.05, 0.2)))
			xx = b
		end
		-- 뒤 콘크리트 길 (판마다 줄눈, 몇 장은 갈라져 한쪽이 내려앉음)
		local function slab(a, b, z0, z1)
			local col = shade(C_PATH, rng:NextNumber() < 0.2 and R(0.3, 0.5) or R(0, 0.22))
			if rng:NextNumber() < 0.16 and b - a > 5 then
				local c = R(a + 2, b - 2)
				box(M, "길 판", a + 0.05, c - 0.06, 23.5, 24.7, z0, z1, col)
				box(M, "길 판 금", c + 0.06, b - 0.05, 23.5, 24.7 - R(0.06, 0.14), z0, z1, shade(col, 0.15))
			else box(M, "길 판", a + 0.05, b - 0.05, 23.5, 24.7, z0, z1, col) end
			table.insert(joints, { b, z0, z1 })
		end
		for i = 1, n do
			local a, b = span(i); b = math.min(b, hx1)
			if b - a > 0.5 then slab(a, b, ZF - 10, ZF - 2.7) end
		end
		-- 갓돌 (토막, 몇 토막 빠짐)
		local gone = {}
		local function caps(a0, a1, fn)
			local q = a0
			while q < a1 - 0.1 do
				local L = math.min(R(5, 8), a1 - q); if a1 - q - L < 2 then L = a1 - q end
				fn(q, q + L, rng:NextNumber() < 0.07 and q > a0 + 12 and q + L < a1 - 12)
				q += L
			end
		end
		caps(x0, x1, function(a, b, skipIt)
			if skipIt then
				table.insert(gone, { a, b }); table.insert(capGone, { a, b })
				box(M, "깨진 위", a + R(0.3, 1), b - R(0.3, 1.2), TOPW, TOPW + R(0.1, 0.22), ZF - 2.4, ZF - 0.7, shade(C_WALL, 0.3))
			else
				local be = b < x1 - 0.1 and b - 0.04 or (w.east and b + 0.15 or b)
				box(M, "갓돌", a, be, TOPW, TOPW + 0.4, ZF - 2.7, ZF + 0.15, shade(C_CURB, R(0, 0.3)))
			end
		end)
		local pts, px = {}, x0 + 1.2
		while px < x1 - 0.9 do
			local ok = true
			for _, g in ipairs(gone) do if px > g[1] - 0.3 and px < g[2] + 0.3 then ok = false end end
			if ok then table.insert(pts, V(px, TOPW + 0.4, ZF - 1.3)); px += 3.6 else px += 0.4 end
		end
		if w.east then
			-- 동쪽 끝면: 판 4 × 2단, 벽 머리, 갓돌, 길, 바닥 때 (Right 면: 그림 오른쪽 = −z)
			local z0, z1 = ZF - 29.3, ZF - 0.5 -- 램프 북벽 앞면 −1497.3 까지
			for i = 0, 3 do
				local a, b = z1 - (z1 - z0) * (i + 1) / 4, z1 - (z1 - z0) * i / 4
				local pa, pb = a + (i < 3 and 0.07 or 0), b - (i > 0 and 0.07 or 0)
				local pc = wcol(C_WALL)
				for _, yr in ipairs({ { 0.5, 12.93 }, { 13.07, TOPW } }) do
					local p = box(M, "끝판", x1 - 0.5, x1, yr[1], yr[2], pa, pb, shade(pc, R(0, 0.05)))
					local u = ZF - pb
					tex(p, FA.Right, runOf(u + (b - a) / 2 + 24), 24, 24, u % 24, TOPW - yr[2], 0.05)
				end
				local f2 = film(mk(ST, "바닥 때", V(0.03, 4, b - a), CFrame.new(x1 + 0.03, 2.62, (a + b) / 2)))
				tex(f2, FA.Right, dampOf(ZF - (a + b) / 2), 24, 4, (ZF - b) % 24, 0, 0.1)
			end
			box(M, "끝판", x1 - 0.5, x1, 0.5, TOPW, -1500, z0 - 0.07, C_WALL)
			box(M, "벽 머리", x1 - 2.7, x1 - 0.5, 23.5, TOPW, -1500, ZF - 2.7, shade(C_WALL, 0.1))
			caps(-1497.1, ZF - 2.7, function(a, b) box(M, "갓돌", x1 - 2.7, x1 + 0.15, TOPW, TOPW + 0.4, a, b - 0.04, shade(C_CURB, R(0, 0.3))) end)
			box(M, "갓돌", x1 - 2.7, x1 - 0.02, TOPW, TOPW + 0.4, -1500, -1497.14, shade(C_CURB, 0.15))
			for i = 0, 2 do
				local b = ZF - 10 - 22 / 3 * i
				slab(x1 - 10.6, x1 - 2.7, b - 22 / 3 + 0.05, b - 0.05)
			end
			-- 난간: 남쪽 줄 끝에서 꺾어 북쪽으로
			while #pts > 0 and pts[#pts].X > x1 - 2.4 do table.remove(pts) end
			local pz = ZF - 1.3
			while pz > -1497 do table.insert(pts, V(x1 - 1.3, TOPW + 0.4, pz)); pz -= 3.6 end
			table.insert(pts, V(x1 - 1.3, TOPW + 0.4, -1498.6))
		elseif x1 - 0.9 - pts[#pts].X > 1 then table.insert(pts, V(x1 - 0.9, TOPW + 0.4, ZF - 1.3)) end
		local f1, f2 = railLine(RL, pts, 3, 0.3)
		table.insert(railBits, { w, f1, f2, RL })
		-- 물구멍
		for q = 12, (w.x1 - w.x0) - 4, 16 do
			local wx = w.dir == 1 and org + q or org - q
			local hit = false
			for _, hq in ipairs(rubble) do if wx > hq[1] - 0.5 and wx < hq[2] + 0.5 then hit = true end end
			if not hit then
				local y = footY(wx, ZF + 0.4) + 1.9
				table.insert(weeps, { wx, y })
				mk(M, "물구멍", V(0.1, 0.5, 0.5), CFrame.new(wx, y, ZF + 0.05) * CFrame.Angles(0, math.pi / 2, 0), RUS, C_HOLE).Shape = Enum.PartType.Cylinder
			end
		end
		-- 흐른 자국: 판에 바로 (구멍 모양대로 잘림)
		local broken = {}
		for _, p in ipairs(M:GetChildren()) do
			if p.Name == "판" or p.Name == "판 깨짐" then
				tex(p, FA.Back, runOf(p.Position.X - 44), 24, 24, (p.Position.X - p.Size.X / 2 - 44) % 24, TOPW - (p.Position.Y + p.Size.Y / 2), 0.05)
				if p.Name == "판 깨짐" and p.Position.Y - p.Size.Y / 2 < 0.6 then table.insert(broken, { p.Position.X - p.Size.X / 2, p.Position.X + p.Size.X / 2, p.Position.Y + p.Size.Y / 2 }) end
			end
		end
		-- 바닥 때 (구멍 있는 판은 1 스터드씩, 구멍 밑까지만)
		for i = 1, n do
			local a, b = span(i)
			local step = 8
			for _, q in ipairs(broken) do if a < q[2] and b > q[1] then step = 1 end end
			local q = a
			while q < b - 0.05 do
				local r = math.min(q + step, b)
				local yb = math.min(footY(q + 0.1, ZF + 0.3), footY(r - 0.1, ZF + 0.3))
				local top = yb + 4
				for _, k in ipairs(broken) do if q < k[2] and r > k[1] then top = math.min(top, k[3]) end end
				local h = top - yb
				if h > 0.3 then tex(film(mk(ST, "바닥 때", V(r - q, h, 0.03), CFrame.new((q + r) / 2, yb + h / 2 + 0.01, ZF + 0.03))), FA.Back, dampOf((q + r) / 2 - 44), 24, 4, (q - 44) % 24, 4 - h, 0.1) end
				q = r
			end
		end
		task.wait()
	end
	-- 녹물: 드러난 철근 밑 · 물구멍 밑 · 난간 기둥 밑
	local function rustAt(x, y, yb, sc, tr)
		local h = math.min(6 * sc, y - yb); if h < 0.4 then return end
		tex(film(mk(ST, "녹물", V(2 * sc, h, 0.02), CFrame.new(x, y - h / 2, ZF + 0.065))), FA.Back, rustId(), 2 * sc, 6 * sc, 0, 0, tr)
	end
	for _, q in ipairs(low) do if rng:NextNumber() < 0.75 then rustAt(q[1], q[2] - 0.02, footY(q[1], ZF + 0.3), R(0.45, 0.85), R(0.05, 0.3)) end end
	for _, w in ipairs(weeps) do rustAt(w[1], w[2] - 0.24, footY(w[1], ZF + 0.3), R(0.5, 0.9), R(0, 0.3)) end
	for _, rb in ipairs(railBits) do
		for _, p in ipairs(rb[4]:GetChildren()) do
			if (p.Name == "난간 기둥" or p.Name == "난간 밑동") and rng:NextNumber() < 0.28 then
				local sc, tr = R(0.6, 1.1), R(0.2, 0.5)
				if math.abs(p.Position.Z - (ZF - 1.3)) < 0.05 then rustAt(p.Position.X, TOPW - 0.02, 13.1, sc, tr)
				elseif p.Position.Z > -1496 then tex(film(mk(ST, "녹물", V(0.02, 6 * sc, 2 * sc), CFrame.new(472.065, TOPW - 0.02 - 3 * sc, p.Position.Z))), FA.Right, rustId(), 2 * sc, 6 * sc, 0, 0, tr) end
			end
		end
	end
	-- 난간 이음: 대계단 첫 기둥, 램프 북벽 첫 기둥
	local nLink = 0
	local function link(t, folder, par)
		local best, bd = nil, 5.2
		for _, p in ipairs(folder:GetChildren()) do
			if p.Name == "난간 기둥" then
				local q = p.Position + V(0, p.Size.Y / 2 - 0.12, 0)
				if math.abs(q.Y - t.Y) < 0.6 and (q - t).Magnitude < bd then best, bd = q, (q - t).Magnitude end
			end
		end
		if best then
			nLink += 1
			bar(par, "난간 손잡이", t, best, 0.24); bar(par, "난간 중간대", t - V(0, 1.5, 0), best - V(0, 1.5, 0), 0.2)
		end
	end
	local GSR, ERR = workspace.Town2_GrandStairs["난간"], workspace.Town2_EastRamp["난간"]
	for _, rb in ipairs(railBits) do
		if rb[1].n == "옹벽24_0" then link(rb[3], GSR, rb[4])
		elseif rb[1].n == "옹벽24_1" then link(rb[2], GSR, rb[4]); link(rb[3], ERR, rb[4]) end
	end
	task.wait()

	-- ② 옹벽_G (앞면 x −472, 길은 동쪽) ---------------------------------------
	local MG, RG = model("옹벽_G"), model("옹벽_G 난간")
	local gs = {}
	for _, p in ipairs(RE:GetChildren()) do if p.Name == "옹벽_G" then table.insert(gs, p) end end
	table.sort(gs, function(a, b) return a.Position.Z < b.Position.Z end)
	-- 윗면 선: −1454 까지 23.5, −1406 까지 비스듬히, 그 뒤 10.62
	local GT, GB = 23.5, gs[#gs].Position.Y + gs[#gs].Size.Y / 2
	local GA, GZ = -1454, -1406
	local SK = (GT - GB) / (GZ - GA)
	local ANG = math.atan(SK)
	local function topY(z) return z <= GA and GT or z >= GZ and GB or GT - (z - GA) * SK end
	local wedges = userWedges()
	local gEnd
	for i, p in ipairs(gs) do
		local a, b = ext(p) -- a = 최소, b = 최대
		gEnd = b.Z
		local endP = i == #gs
		local zE = b.Z - (endP and 0.3 or 0)
		setBody(p, V(2.5, b.Y - a.Y, zE - a.Z), CFrame.new(a.X + 1.25, (a.Y + b.Y) / 2, (a.Z + zE) / 2), C_CORE)
		if endP then
			local q = box(MG, "끝판", a.X, b.X - 0.5, 0.5, b.Y, zE, b.Z, shade(C_WALL, 0.1))
			if q then tex(q, FA.Back, RUN[rng:NextInteger(1, 3)], 24, math.clamp(q.Size.Y * 2, 8, 24), R(0, 20), 0, 0.1) end
		end
		local yh0, yl0 = topY(a.Z), topY(b.Z)
		if yh0 - yl0 > 0.1 then
			local uw
			for _, w in ipairs(wedges) do if math.abs(w.Position.Z - p.Position.Z) < 1 then uw = w end end
			if uw then setBody(uw, V(2.5, uw.Size.Y, uw.Size.Z), uw.CFrame + V(-0.25, 0, 0), C_CORE)
			else mk(MG, "윗면 채움", V(2.5, yh0 - yl0, b.Z - a.Z), CFrame.new(a.X + 1.25, (yh0 + yl0) / 2, p.Position.Z) * CFrame.Angles(0, math.pi, 0), CON, C_CORE).Shape = Enum.PartType.Wedge end
		end
		local n = math.floor((b.Z - a.Z) / 8 + 0.5)
		for k = 0, n - 1 do
			local za, zb = a.Z + 8 * k, a.Z + 8 * (k + 1)
			local pa, pb = za + ((k > 0 or i > 1) and 0.07 or 0), zb - ((k < n - 1 or i < #gs) and 0.07 or 0)
			local pc = wcol(C_WALL)
			local yh, yl = topY(pa), topY(pb)
			local tv = math.clamp((yh - 0.5) * 1.6, 12, 24)
			local u = -1382 - pb
			for _, yr in ipairs(yl > 14.5 and { { 0.5, 12.93 }, { 13.07, yl } } or { { 0.5, yl } }) do
				tex(box(MG, "판", b.X - 0.5, b.X, yr[1], yr[2], pa, pb, pc), FA.Right, runOf(u + 4), 24, tv, u % 24, yh - yr[2], 0.05)
			end
			if yh - yl > 0.1 then
				-- 쐐기 판 (높은 쪽 북쪽). 돌려 놓아 동쪽 면 = Left
				local q = mk(MG, "판 빗면", V(0.5 - 2 * E, yh - yl, pb - pa - 2 * E), CFrame.new(b.X - 0.25, (yh + yl) / 2 - E, (pa + pb) / 2) * CFrame.Angles(0, math.pi, 0), CON, pc)
				q.Shape = Enum.PartType.Wedge
				tex(q, FA.Left, runOf(u + 4), 24, tv, u % 24, 0, 0.05)
			end
			if i > 1 or k > 0 then
				local yb = math.min(footY(b.X + 0.3, za + 0.2), footY(b.X + 0.3, zb - 0.2))
				tex(film(mk(ST, "바닥 때", V(0.03, 3.6, 8), CFrame.new(b.X + 0.03, yb + 1.8, (za + zb) / 2))), FA.Right, dampOf(-1382 - (za + zb) / 2), 24, 3.6, (-1382 - zb) % 24, 0, 0.1)
			end
		end
	end
	-- 갓돌: 윗면 선을 따라 (첫 조각은 큰 옹벽 앞면 z −1468 앞까지는 안 내밈)
	box(MG, "갓돌", -475.1, -472.02, GT, GT + 0.4, -1470, ZF + 0.2, shade(C_CURB, 0.2))
	for _, sg in ipairs({ { ZF + 0.2, GA, 0 }, { GA, GZ - 0.06, ANG }, { GZ + 0.06, gEnd, 0 } }) do
		local q = sg[1]
		while q < sg[2] - 0.1 do
			local L = math.min(R(5, 8), sg[2] - q); if sg[2] - q - L < 2 then L = sg[2] - q end
			local zm, cs = q + L / 2, math.cos(sg[3])
			mk(MG, "갓돌", V(3.23, 0.38, L / cs - 0.1), CFrame.new(-473.475, topY(zm), zm) * CFrame.Angles(sg[3], 0, 0) * CFrame.new(0, 0.2, 0), CON, shade(C_CURB, R(0, 0.3)))
			q += L
		end
	end
	-- 벽 뒤 빈틈 막이: 언덕 흙과 벽 사이 (윗면은 갓돌보다 낮게)
	local C_SOIL = Color3.fromRGB(92, 84, 70)
	for _, sg in ipairs({ { -1470, GA, 0 }, { GA, GZ, ANG }, { GZ, gEnd, 0 } }) do
		local zm, cs = (sg[1] + sg[2]) / 2, math.cos(sg[3])
		mk(MG, "뒤채움", V(2.4, 4, (sg[2] - sg[1]) / cs), CFrame.new(-476.32, topY(zm) - 1.5, zm) * CFrame.Angles(sg[3], 0, 0) * CFrame.new(0, -2, 0), Enum.Material.Ground, C_SOIL)
	end
	box(MG, "모서리 받침", -476.6, -472, 0.5, 23.5, -1478, -1470, C_CORE)
	box(MG, "모서리 길 판", -476.6, -472, 23.5, 24.7, -1478, -1470, shade(C_PATH, 0.15))
	local pts, pz = {}, ZF + 1
	while pz < gEnd - 0.4 do
		table.insert(pts, V(-473.3, topY(pz) + 0.39 / ((pz > GA and pz < GZ) and math.cos(ANG) or 1), pz)); pz += 3.6
	end
	railLine(RG, pts, 3, 0.3)
	for _, p in ipairs(RG:GetChildren()) do
		if p.Name == "난간 기둥" and rng:NextNumber() < 0.3 then
			local sc = R(0.5, 0.9)
			local yt = p.Position.Y - p.Size.Y / 2 - 0.55
			local h = math.min(6 * sc, yt - 1.2)
			tex(film(mk(ST, "녹물", V(0.02, h, 2 * sc), CFrame.new(-471.935, yt - h / 2, p.Position.Z))), FA.Right, rustId(), 2 * sc, 6 * sc, 0, 0, R(0.2, 0.5))
		end
	end
	task.wait()

	-- ③ 언덕길 ---------------------------------------------------------------
	local MH = model("언덕길 옹벽")
	local RD = workspace.Town2_HillRoad["차도"]
	local roads = RD:GetChildren()
	local rpR = RaycastParams.new(); rpR.FilterType = Enum.RaycastFilterType.Include; rpR.FilterDescendantsInstances = { RD }
	-- 길이 있는 쪽 (+1 = 파트의 오른쪽)
	local function roadSide(p, yRoad)
		-- (2026-12-19) 언덕길 바닥이 삼각형 띠(WedgePart)로 바뀌어 크기로 못 찾음 → 양옆 1.5~3 에 레이
		local hit = { [1] = 0, [-1] = 0 }
		for _, sd in ipairs({ 1, -1 }) do
			for _, z in ipairs({ -0.3, 0, 0.3 }) do
				for _, off in ipairs({ 1.5, 3 }) do
					local o = (p.CFrame * CFrame.new(sd * (p.Size.X / 2 + off), 0, z * p.Size.Z)).Position
					local r = workspace:Raycast(V(o.X, yRoad + 3, o.Z), V(0, -6, 0), rpR)
					if r then hit[sd] += 1 end
				end
			end
		end
		if hit[1] == 0 and hit[-1] == 0 then return nil end
		return hit[1] >= hit[-1] and 1 or -1
	end
	local nW, nSup, nBar, bad, uAcc = 0, 0, 0, 0, 0
	local hw = {}
	for _, p in ipairs(HE:GetChildren()) do
		local s, cf = p.Size, p.CFrame
		if p.Name == "옹벽" then
			local side = roadSide(p, p.Position.Y - s.Y / 2 + 1.1)
			if not side then bad += 1 else
				nW += 1
				local straight = s.Z > 5 -- (2026-12-19) 언덕길 곧은 칸이 8 길이로 바뀜
				local H, L = s.Y, s.Z - 0.6
				local yRoad = 1.7 -- 벽 밑에서 길 윗면까지 (낮은 쪽)
				setBody(p, V(0.8, H, straight and L or s.Z), cf * CFrame.new(-side * 0.2, 0, 0), C_CORE)
				local n = math.max(1, math.floor(L / 7 + 0.5))
				local w = L / n
				local face = side == 1 and FA.Right or FA.Left
				local tv = math.clamp((H - yRoad) * 1.8, 9, 24)
				for k = 0, n - 1 do
					local zc = -L / 2 + w * (k + 0.5)
					local q = mk(MH, "판", V(0.4 - E, H - 0.02, w - 0.14), cf * CFrame.new(side * (0.4 + E / 2), 0, zc), CON, wcol(C_HILL))
					-- Right 면은 왼쪽 끝이 +z, Left 면은 −z
					local u = uAcc + (side == 1 and (L / 2 - (zc + w / 2)) or (zc - w / 2 + L / 2))
					tex(q, face, runOf(u + w / 2), 24, tv, u % 24, 0, 0.05)
				end
				uAcc += L
				mk(MH, "갓돌", V(1.5, 0.35, L - 0.05), cf * CFrame.new(side * 0.1, H / 2 + 0.185, 0), CON, shade(C_CURB, R(0, 0.3)))
				-- 바닥 때: 길 기울기대로 (앞뒤 끝 길 높이를 레이로)
				local function ry(z)
					local o = (cf * CFrame.new(side * 1.2, 0, z)).Position
					local h = workspace:Raycast(V(o.X, p.Position.Y + s.Y / 2, o.Z), V(0, -s.Y - 4, 0), rpR); return h and h.Position.Y
				end
				local ya, yb = ry(-L / 2 + 0.3), ry(L / 2 - 0.3)
				if ya and yb then table.insert(hw, { cf = cf, s = s, side = side, ya = ya, yb = yb }) end
				if ya and yb and math.abs(ya - yb) < 4 then
					local A = (cf * CFrame.new(side * 0.63, 0, -L / 2)).Position; local B = (cf * CFrame.new(side * 0.63, 0, L / 2)).Position
					A = V(A.X, ya, A.Z); B = V(B.X, yb, B.Z)
					local hh = math.min(3, p.Position.Y + H / 2 - math.max(ya, yb) - 0.1)
					if hh > 0.6 then
						local f2 = film(mk(ST, "바닥 때", V(0.03, hh, (A - B).Magnitude), CFrame.lookAt((A + B) / 2, A) * CFrame.new(0, hh / 2, 0)))
						tex(f2, face, DAMP[rng:NextInteger(1, 3)], 24, 3, R(0, math.max(0.1, 24 - L)), 3 - hh, 0.1)
					end
					-- 물구멍 + 녹물 (긴 벽만)
					if straight and H > 7 then
						for k = 1, n - 1, 2 do
							local zc = -L / 2 + w * k + 1.2
							local y = ya + (yb - ya) * (zc / L + 0.5) + 1.9 - p.Position.Y
							mk(MH, "물구멍", V(0.1, 0.45, 0.45), cf * CFrame.new(side * 0.65, y, zc), RUS, C_HOLE).Shape = Enum.PartType.Cylinder
							local sc = R(0.35, 0.5)
							tex(film(mk(ST, "녹물", V(0.02, 1.7, 2 * sc), cf * CFrame.new(side * 0.665, y - 1.05, zc))), face, rustId(), 2 * sc, 2, 0, 0, R(0, 0.3))
						end
					end
				end
			end
		elseif p.Name == "받침벽" or p.Name == "방호벽" then
			local isB = p.Name == "방호벽"
			local side = roadSide(p, p.Position.Y + (isB and -2 or s.Y / 2 - 0.5)) or 1
			local outF, inF = side == 1 and FA.Left or FA.Right, side == 1 and FA.Right or FA.Left
			local u = R(0, math.max(0.1, 24 - s.Z))
			if isB then
				nBar += 1
				tex(p, outF, RUN[rng:NextInteger(1, 3)], 24, 8, u, 0, R(0.1, 0.35), "RW얼룩")
				tex(p, inF, RUN[rng:NextInteger(1, 3)], 24, 7, u, 0, R(0.15, 0.4), "RW얼룩")
			else
				nSup += 1
				tex(p, outF, RUN[rng:NextInteger(1, 3)], 24, math.clamp(s.Y * 2.2, 8, 24), u, 0, 0.05, "RW얼룩")
				if s.Z > 10 then
					for k = -1, 1 do
						local j = mk(MH, "줄눈", V(0.05, s.Y, 0.12), cf * CFrame.new(-side * 0.625, 0, k * (s.Z - 0.6) / 4), CON, Color3.fromRGB(70, 67, 61))
						j.CanCollide = false; j.CanQuery = false; j.CanTouch = false; j.CastShadow = false
					end
				end
			end
		end
	end
	task.wait()

	-- ③b 언덕길 벽 앞으로 흘러나와 길을 덮던 지형 깎기 (원본 TB_H*). 벽 앞 칸부터, 모자라면 벽 뒤 칸까지 한 단계씩
	local cutInfo
	do
		local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = { T }
		local rpB = RaycastParams.new(); rpB.FilterType = Enum.RaycastFilterType.Include; rpB.FilterDescendantsInstances = { T, RD }
		local function roadY(w, z) return w.ya + (w.yb - w.ya) * math.clamp(z / (w.s.Z - 1.2) + 0.5, -0.1, 1.1) end
		local function over(w)
			local n, hi = 0, 0
			for z = -w.s.Z / 2, w.s.Z / 2 + 0.01, math.min(2, w.s.Z / 3) do for _, lat in ipairs({ 0.15, 0.6, 1.2, 2, 3, 4.5, 6 }) do
				local q, yr = w.cf:PointToWorldSpace(V(w.side * (0.6 + lat), 0, z)), roadY(w, z)
				local h = workspace:Raycast(V(q.X, yr + 5, q.Z), V(0, -5.2, 0), rpT)
				if h then n += 1; hi = math.max(hi, h.Position.Y - yr) end
			end end
			return n, hi
		end
		-- 벽 뒤 땅 높이 (벽 윗면에서 얼마나 아래인지)
		local function back(w)
			local m, k = 0, 0
			for z = -w.s.Z / 2 + 0.5, w.s.Z / 2 - 0.5, 2 do for _, lat in ipairs({ -1.8, -3 }) do
				local q = w.cf:PointToWorldSpace(V(w.side * (0.6 + lat), 0, z))
				local h = workspace:Raycast(V(q.X, w.cf.Y + w.s.Y / 2 + 6, q.Z), V(0, -30, 0), rpT)
				k += 1; m += (h and w.cf.Y + w.s.Y / 2 - h.Position.Y or 30)
			end end
			return m / math.max(k, 1)
		end
		task.wait(0.3)
		local todo = {}
		for _, w in ipairs(hw) do
			w.n0, w.h0 = over(w)
			if w.n0 > 0 then
				table.insert(todo, w); w.b0 = back(w)
			end
		end
		-- 소품(풀 따위) 밑 땅 높이를 미리 재 둠
		local items = {}
		for _, o in ipairs(PROPS:GetDescendants()) do
			if o:IsA("BasePart") and o.Size.Magnitude < 14 then
				local q = o.Position
				if q.X > -920 and q.X < -290 and q.Z < -1700 and q.Z > -2110 then
					for _, w in ipairs(todo) do
						local l = w.cf:PointToObjectSpace(q); local lat = l.X * w.side - 0.6
						if lat > -5 and lat < 11 and math.abs(l.Z) < w.s.Z / 2 + 5 and math.abs(l.Y) < 14 then
							local h = workspace:Raycast(V(q.X, q.Y + 3, q.Z), V(0, -12, 0), rpB)
							local a = ext(o)
							if h and math.abs(a.Y - h.Position.Y) < 1.6 then table.insert(items, { o, h.Position.Y }) end
							break
						end
					end
				end
			end
		end
		for i, w in ipairs(todo) do
			local a, b = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
			for _, x in ipairs({ -4.5, 9 }) do for _, z in ipairs({ -w.s.Z / 2 - 3, w.s.Z / 2 + 3 }) do
				local q = w.cf:PointToWorldSpace(V(w.side * (0.6 + x), 0, z)); a = a:Min(q); b = b:Max(q)
			end end
			local y0, y1 = math.min(w.ya, w.yb) - 4, math.max(w.ya, w.yb) + 14
			w.c0 = Vector3int16.new(math.floor(a.X / 4), math.floor(y0 / 4), math.floor(a.Z / 4))
			w.c1 = Vector3int16.new(math.ceil(b.X / 4), math.ceil(y1 / 4), math.ceil(b.Z / 4))
			local tr = T:CopyRegion(Region3int16.new(w.c0, w.c1))
			tr.Name = "TB_H" .. i; tr:SetAttribute("Corner", V(w.c0.X, w.c0.Y, w.c0.Z)); tr.Parent = bin
		end
		local log = {}
		for _, w in ipairs(todo) do
			local r3 = Region3.new(V(w.c0.X, w.c0.Y, w.c0.Z) * 4, V(w.c1.X, w.c1.Y, w.c1.Z) * 4)
			local tUsed, n, hi = 9, w.n0, w.h0
			-- 길 판이 벽 앞면까지 닿아 있어 그 밑은 깊이 파도 안 보임 → 앞 칸은 깊게 파고,
			-- 그래도 벽 앞에 남으면 벽 뒤 칸까지 팜 (벽 뒤는 풀 비탈로 낮아짐. 흙색 파트로 메워 보니 상자처럼 보여 어색 → 그대로 둠)
			for _, st in ipairs({ { 0.5, 0.8, 1 }, { -0.5, 1, 1 }, { -0.5, 2.5, 1 }, { -1.2, 3, 1 }, { -2, 3, 1 }, { -2.8, 3, 1 }, { -3.6, 3, 1 }, { -4.5, 3, 1 } }) do
				local t = st[1]
				local m, o = T:ReadVoxels(r3, 4)
				for x = 1, o.Size.X do for y = 1, o.Size.Y do for z = 1, o.Size.Z do
					if o[x][y][z] > 0 then
						local c = V(w.c0.X + x - 0.5, w.c0.Y + y - 0.5, w.c0.Z + z - 0.5) * 4
						local l = w.cf:PointToObjectSpace(c); local lat = l.X * w.side - 0.6
						if lat > -4.6 and lat < 9 and math.abs(l.Z) < w.s.Z / 2 + 2 then
							local lim = math.clamp((roadY(w, l.Z) - st[2] - (c.Y - 2)) / 4, 0, 1)
							if lat <= t then lim = math.max(lim, st[3]) end
							if lim < o[x][y][z] then o[x][y][z] = lim; if lim <= 0 then m[x][y][z] = Enum.Material.Air end end
						end
					end
				end end end
				T:WriteVoxels(r3, 4, m, o)
				task.wait(0.15) -- 지형 레이는 쓴 다음 프레임부터 바뀜
				tUsed = t .. "/" .. st[2]; n, hi = over(w)
				if n == 0 then break end
			end
			table.insert(log, string.format("(%.0f,%.0f L%.0f) %d/%.1f→%d/%.1f %s 뒤 %.1f→%.1f", w.cf.X, w.cf.Z, w.s.Z, w.n0, w.h0, n, hi, tUsed, w.b0, back(w)))
		end
		local nIt = 0
		for _, it in ipairs(items) do
			local q = it[1].Position
			local h = workspace:Raycast(V(q.X, it[2] + 1, q.Z), V(0, -14, 0), rpB)
			if h and it[2] - h.Position.Y > 0.05 then
				it[1]:SetAttribute("RW_OrigCF", it[1].CFrame); it[1].CFrame += V(0, h.Position.Y - it[2], 0); nIt += 1
			end
		end
		cutInfo = string.format("\n언덕길 벽 앞 지형 깎음 %d 벽, 내린 소품 %d\n%s", #todo, nIt, table.concat(log, "\n"))
	end

	-- ⑤ 벽에 박힌 폐차 밀어 내기: 벽과 안 겹치고, 다른 것과 새로 안 겹치고, 바퀴 네 곳 땅 높이가 고른 가장 가까운 자리
	local moved = {}
	withQuery(function()
		local rpW = RaycastParams.new(); rpW.FilterType = Enum.RaycastFilterType.Include
		rpW.FilterDescendantsInstances = { BOALL["길"], BOALL["오르내림"], workspace.Town2_EastRamp, T }
		local opF = OverlapParams.new(); opF.FilterType = Enum.RaycastFilterType.Include; opF.FilterDescendantsInstances = { F }
		local opO = OverlapParams.new(); opO.FilterType = Enum.RaycastFilterType.Exclude
		local function inWall(p)
			for _, h in ipairs(workspace:GetPartsInPart(p, opF)) do if h.Parent ~= ST and h.Parent ~= G then return true end end
			return false
		end
		for _, car in ipairs(PROPS.Wrecks:GetChildren()) do
			local p0 = car:GetPivot()
			local near = p0.Z > -1500 and p0.Z < -1445 and p0.X > -480 and p0.X < 920 or p0.X > -495 and p0.X < -455 and p0.Z > -1480 and p0.Z < -1365
			if near then
				local ps, tire, hit = {}, nil, false
				for _, p in ipairs(car:GetDescendants()) do
					if p:IsA("BasePart") then
						table.insert(ps, p); if string.find(p.Name, "Wheel_Tire") then tire = p end
						if not hit and inWall(p) then hit = true end
					end
				end
				if hit then
					local id = string.sub(car.Name, 1, 3)
					opO.FilterDescendantsInstances = { car, F, T, BOALL["길"] }
					local was = {}
					for _, p in ipairs(ps) do for _, h in ipairs(workspace:GetPartsInPart(p, opO)) do was[h] = true end end
					local src = tire or ps[1]
					local rel = p0:ToObjectSpace(src.CFrame)
					local hx, hz = src.Size.X / 2 - 1.8, src.Size.Z / 2 - 0.4
					local function grounds(pv)
						local t, cf = {}, pv * rel
						for _, sx in ipairs({ -1, 1 }) do for _, sz in ipairs({ -1, 1 }) do
							local c = cf * V(sx * hx, 0, sz * hz)
							local h = workspace:Raycast(V(c.X, src.Position.Y + 2.5, c.Z), V(0, -9, 0), rpW)
							table.insert(t, h and h.Position.Y or -99)
						end end
						return t
					end
					local g0 = grounds(p0)
					local grass = string.sub(car.Name, -2) == "_V" -- 풀밭에 선 차: 땅이 고르지 않음
					local tol = grass and 0.45 or 0.06
					local function free()
						for _, p in ipairs(ps) do
							if inWall(p) then return false end
							for _, h in ipairs(workspace:GetPartsInPart(p, opO)) do
								if not was[h] and not h:FindFirstAncestor("RoadPaint") and not h:FindFirstAncestor("SidewalkWeeds7") then return false end
							end
						end
						return true
					end
					local done
					-- 1 차: 기울기 그대로 가까이. 2 차: 멀리·크게 돌려서, 평평한 곳에 바로 앉힘
					for pass = 1, 2 do
						if done then break end
						local cand = {}
						local yaws = pass == 1 and { 0, 5, -5, 10, -10, 16, -16, 24, -24 } or { 0, 8, -8, 16, -16, 24, -24, 32, -32, 40, -40, 55, -55, 70, -70, 90, -90 }
						local r, st = pass == 1 and 9 or 45, pass == 1 and 0.5 or 1
						for _, yaw in ipairs(yaws) do
							for dx = -r, r, st do for dz = -r, r, st do
								local c = math.sqrt(dx * dx + dz * dz) + math.abs(yaw) * 0.12
								if c > 0 and c < r then table.insert(cand, { c, yaw, dx, dz }) end
							end end
						end
						table.sort(cand, function(a, b) return a[1] < b[1] end)
						local look = p0.LookVector
						local up = CFrame.Angles(0, math.atan2(-look.X, -look.Z), 0)
						for k, c in ipairs(cand) do
							local pv = CFrame.new(p0.Position + V(c[3], 0, c[4])) * CFrame.Angles(0, math.rad(c[2]), 0) * (pass == 1 and p0.Rotation or up)
							local g1, lo, hi = grounds(pv), 1e9, -1e9
							for i = 1, 4 do local d = g1[i] - (pass == 1 and g0[i] or 0); lo = math.min(lo, d); hi = math.max(hi, d) end
							if hi - lo < tol and lo > -50 then
								local dy = grass and (lo + hi) / 2 or hi
								if pass == 2 then
									local tc = pv * rel
									dy = hi - (tc.Position.Y - src.Size.Y / 2)
								end
								if math.abs(dy) < 3 then
									car:PivotTo(pv + V(0, dy, 0))
									if free() then done = string.format("%s(%.1f,%.1f,%d°)", id, c[3], c[4], c[2]); break end
								end
							end
							if k % 1500 == 0 then task.wait() end
						end
					end
					if done then car:SetAttribute("RW_OrigCF", p0) else car:PivotTo(p0); done = id .. " 자리 못 찾음" end
					table.insert(moved, done)
				end
			end
		end
	end)

	-- ④ 잔해 (램프와 같은 놓기) + 길 판 줄눈의 풀 -----------------------------------
	local nRub, nBig, nTuft = 0, 0, 0
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { BOALL["길"], T, D }
	local opA = OverlapParams.new(); opA.FilterType = Enum.RaycastFilterType.Exclude
	local function place(name, sizeFn, xr, zr, tilt, col, tries)
		for _ = 1, tries or 25 do
			local size = sizeFn(); local xx, zz = R(xr[1], xr[2]), R(zr[1], zr[2])
			local h0 = workspace:Raycast(V(xx, 12, zz), V(0, -16, 0), rp)
			if h0 and h0.Position.Y < 3 then
				local rot = CFrame.Angles(0, R(0, math.pi * 2), 0) * CFrame.Angles(R(-tilt, tilt), 0, R(-tilt, tilt))
				local drop, okc = -1e9, true
				for _, c in ipairs(corners(rot, size)) do
					local h = workspace:Raycast(V(xx + c.X, 12, zz + c.Z), V(0, -16, 0), rp)
					if not h or math.abs(h.Position.Y - h0.Position.Y) > 0.9 then okc = false break end
					drop = math.max(drop, h.Position.Y - c.Y)
				end
				if okc then
					local p = mk(D, name, size, CFrame.new(xx, drop + 0.02, zz) * rot, CON, col)
					opA.FilterDescendantsInstances = { p, T }
					local isBad = false
					for _, h in ipairs(workspace:GetPartsInPart(p, opA)) do if h.Parent.Name ~= "RoadPaint" then isBad = true break end end
					if not isBad then return p end
					p:Destroy()
				end
			end
		end
	end
	withQuery(function()
		for _, z in ipairs(rubble) do
			for _ = 1, z[5] do
				if place("잔해", function() return V(R(0.4, 1.5), R(0.25, 0.7), R(0.35, 1.1)) end, { z[1], z[2] }, { z[3] + 0.4, z[4] }, 0.2, shade(z[6], R(0, 0.35))) then nRub += 1 end
			end
		end
		for _, g in ipairs(capGone) do
			if place("떨어진 갓돌", function() return V(R(2, 3.5), 0.4, R(0.9, 1.5)) end, { g[1], g[2] }, { ZF + 1.2, ZF + 4 }, 0.06, shade(C_CURB, 0.2), 60) then nBig += 1 end
			for _ = 1, 4 do if place("잔해", function() return V(R(0.3, 1), R(0.2, 0.5), R(0.3, 0.8)) end, { g[1], g[2] }, { ZF + 0.5, ZF + 3 }, 0.25, shade(C_CURB, R(0.1, 0.4))) then nRub += 1 end end
		end
		for _ = 1, 45 do
			local w = BIG[rng:NextInteger(1, 2)]
			if place("잔해", function() return V(R(0.3, 1), R(0.2, 0.5), R(0.3, 0.8)) end, { w.x0 + 3, w.x1 - 3 }, { ZF + 0.5, ZF + 1.7 }, 0.25, shade(C_WALL, R(0, 0.4))) then nRub += 1 end
		end
	end)
	-- 풀: 북쪽 길 보도 풀 (SidewalkWeeds7) 을 길 판 줄눈에 복제
	local src = {}
	for _, o in ipairs(PROPS.SidewalkWeeds7:GetChildren()) do
		if o:IsA("BasePart") and (string.find(o.Name, "Weed_Line") or string.find(o.Name, "Weed_Grass") or string.find(o.Name, "Weed_Mix")) then
			local q = o.Position
			if q.Z > -1470 and q.Z < -1400 and q.X > -470 and q.X < 470 and q.Y < 1.6 then table.insert(src, o) end
		end
	end
	if #src > 0 then
		for _, j in ipairs(joints) do
			if rng:NextNumber() < 0.6 then
				local o = src[rng:NextInteger(1, #src)]
				local c = o:Clone()
				local zz = rng:NextNumber() < 0.5 and j[2] + R(0.5, 1) or R(j[2] + 1, j[3] - 0.8)
				c.CFrame = CFrame.new(j[1] + R(-0.2, 0.2), 24.68 + (o.Position.Y - 1.1), zz) * CFrame.Angles(0, R(0, 6.28), 0) * o.CFrame.Rotation
				c.CanCollide = false; c.CanQuery = false; c.Parent = G; nTuft += 1
			end
		end
	end
	local np = 0; for _, p in ipairs(F:GetDescendants()) do if p:IsA("BasePart") then np += 1 end end
	return string.format("파트 %d, 텍스처 %d | 판 구멍 %d, 갓돌 빠짐 %d(떨어진 %d), 잔해 %d, 풀 %d, 난간 휨 %d, 난간 이음 %d | 언덕길 옹벽 %d 받침벽 %d 방호벽 %d, 길 쪽 못 찾음 %d | 폐차 %s",
		np, nTex, nHole, #capGone, nBig, nRub, nTuft, nBent, nLink, nW, nSup, nBar, bad, table.concat(moved, " ")) .. cutInfo
end

if STAGE == 2 then
	local F = workspace.Town2_RetainingWalls
	local out = {}
	local function full(p) return (p:GetFullName():gsub("^Workspace%.", "")) end
	local function flat(p) local n = p.Parent.Name; return n == "얼룩" or n == "풀" or p.Name == "줄눈" end
	-- 1) 겹침(밖). 언덕길 폴더 안 (원래 벽 앞면 자리에 끼운 것) 은 따로 셈
	withQuery(function()
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
		local hits, n, hill, hillEx = {}, 0, 0, {}
		for _, p in ipairs(F:GetDescendants()) do
			if p:IsA("BasePart") and not flat(p) then
				for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
					if h:IsDescendantOf(workspace.Town2_HillRoad) then
						local k = p.Name .. "↔" .. string.gsub(h.Name, "[%d_]", ""); hill += 1; hillEx[k] = (hillEx[k] or 0) + 1
					elseif not h:FindFirstAncestor("RoadPaint") and not (string.sub(h.Name, 1, 6) == "난간" and string.sub(p.Name, 1, 6) == "난간") then
						local k = p.Parent.Name .. "/" .. p.Name .. " ↔ " .. full(h); if not hits[k] then n += 1; hits[k] = p.Position end
					end
				end
			end
		end
		local c = 0
		for k, q in pairs(hits) do c += 1; if c <= 20 then table.insert(out, string.format("  겹침 %s (%.1f,%.1f,%.1f)", k, q.X, q.Y, q.Z)) end end
		local s = {}; for k, v in pairs(hillEx) do table.insert(s, k .. " " .. v) end
		table.insert(out, "겹침(밖) " .. n .. " / 언덕길 폴더 안 " .. hill .. " " .. table.concat(s, ", "))
	end)
	-- 2) 겹침(안)
	local op2 = OverlapParams.new(); op2.FilterType = Enum.RaycastFilterType.Include; op2.FilterDescendantsInstances = { F }
	local function skip(p) return flat(p) or p.Name == "철근" or p.Name == "뒤채움" or string.sub(p.Name, 1, 6) == "난간" end
	local nin, nh, ex = 0, 0, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and not skip(p) then
			for _, h in ipairs(workspace:GetPartsInPart(p, op2)) do
				if not skip(h) then
					if p.Parent.Name == "언덕길 옹벽" then nh += 1 else nin += 1; if #ex < 10 then table.insert(ex, string.format("%s↔%s (%.1f,%.1f,%.1f)", p.Name, h.Name, p.Position.X, p.Position.Y, p.Position.Z)) end end
				end
			end
		end
	end
	table.insert(out, "겹침(안) " .. nin .. " (언덕길 굽은 곳 이음 " .. nh .. ") " .. table.concat(ex, " | "))
	-- 3) 뜬 조각
	local nf, nr, fx = 0, 0, {}
	for _, p in ipairs(F["잔해"]:GetChildren()) do
		if p.Name ~= "철근" then
			local r3 = RaycastParams.new(); r3.FilterType = Enum.RaycastFilterType.Exclude; r3.FilterDescendantsInstances = { p }
			local best = 1e9
			for _, c in ipairs(corners(p.CFrame, p.Size)) do local r = workspace:Raycast(c + V(0, 0.05, 0), V(0, -6, 0), r3); if r then best = math.min(best, c.Y - r.Position.Y) end end
			if best > 0.15 then nf += 1; table.insert(fx, string.format("%s x%.1f 틈 %.2f", p.Name, p.Position.X, best)) end
		end
	end
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and not flat(p) and not (p.Parent.Name == "잔해" and p.Name ~= "철근") then
			local o3 = OverlapParams.new(); o3.FilterType = Enum.RaycastFilterType.Exclude; o3.FilterDescendantsInstances = { p, T, PROPS }
			if #workspace:GetPartBoundsInBox(p.CFrame, p.Size + V(0.12, 0.12, 0.12), o3) == 0 then nr += 1; table.insert(fx, string.format("%s/%s (%.1f,%.1f,%.1f)", p.Parent.Name, p.Name, p.Position.X, p.Position.Y, p.Position.Z)) end
		end
	end
	table.insert(out, "뜬 조각 " .. nf .. ", 안 붙은 조각 " .. nr .. " " .. table.concat(fx, " | ", 1, math.min(#fx, 10)))
	-- 4) 벽 앞으로 나온 지형 (앞에서 벽으로 쏨). 화면에서는 더 부푸니 화면으로도 볼 것
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = { T }
	local nt, ng, ntop, te = 0, 0, 0, {}
	for _, w in ipairs(BIG) do
		for x = w.x0 + 1, w.x1 - 1, 2 do
			for _, dz in ipairs({ 0.4, 1.5, 3 }) do local h = workspace:Raycast(V(x, 24, ZF + dz), V(0, -22.4, 0), rpT); if h then nt += 1; if #te < 5 then table.insert(te, string.format("%d/%.1f", x, h.Position.Y)) end end end
			for z = -1477.5, -1468.5, 1.5 do if workspace:Raycast(V(x, 30, z), V(0, -5.2, 0), rpT) then ntop += 1 end end
		end
	end
	for z = -1466, -1384, 2 do for y = 2, 23 do if workspace:Raycast(V(-468, y, z), V(-4, 0, 0), rpT) then ng += 1 end end end
	table.insert(out, string.format("지형: 큰 벽 앞 %d %s, G 앞 %d, 콘크리트 길 위 %d", nt, table.concat(te, " "), ng, ntop))
	-- 5) 길찾기
	local PS = game:GetService("PathfindingService")
	local L = { { V(-420, 2, -1436), V(-60, 2, -1436), "북쪽길 서" }, { V(60, 2, -1436), V(440, 2, -1436), "북쪽길 동" }, { V(-200, 2, -1462), V(-120, 2, -1462), "북쪽길 보도 서" }, { V(180, 2, -1462), V(380, 2, -1462), "북쪽길 보도 동" },
		{ V(-440, 27, -1512), V(-60, 27, -1512), "L1보도 서" }, { V(60, 27, -1512), V(460, 27, -1512), "L1보도 동" }, { V(0, 3, -1458), V(0, 27, -1526), "대계단" }, { V(0, 27, -1526), V(60, 27, -1512), "위참→동보도" },
		{ V(-62, 27, -1870), V(-62, 107, -1947), "절벽계단" }, { V(462, 2, -1436), V(785, 26, -1512), "램프" }, { V(785, 26, -1512), V(462, 2, -1436), "램프 내림" },
		{ V(-420, 26, -1560), V(-760, 54, -1796), "언덕길1" }, { V(-760, 56, -1796), V(-500, 106, -1916), "언덕길2" }, { V(-500, 106, -1916), V(-150, 106, -2080), "L2" }, { V(200, 26, -1512), V(200, 26, -1474), "L1보도→벽 뒤 길" } }
	for _, q in ipairs(L) do
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false }); p:ComputeAsync(q[1], q[2])
		local len, wp = 0, p:GetWaypoints(); for i = 2, #wp do len += (wp[i].Position - wp[i - 1].Position).Magnitude end
		table.insert(out, string.format("%s: %s %.0f", q[3], p.Status.Name, len))
	end
	return table.concat(out, "\n")
end
