-- Town2 중앙 대계단 L0(0.6) → L1(24.6) (2026-12-16, ⑦-14)
-- 블록아웃 `Town2_Blockout.오르내림` 의 `대계단 1·2`·`대계단 참 1·2`·`대계단 밑` (x −44..44, z −1468..−1532)
-- → 진짜 계단 `Workspace.Town2_GrandStairs`. 블록아웃 파트는 지우지 않고 ServerStorage.Town2_GrandStairs_Bin 으로
--   (속성 From + ObjectValue GS_Parent). 그 위에 놓인 Town2_Props 소품도 같이. 다시 돌리면 Bin 을 제자리로 돌린 뒤 새로 만듦.
-- s = 남쪽 끝(z −1468)에서 북쪽으로 거리, z = −1468 − s.
--   줄1: 단 1..14 (디딤 1.2) → 가운데 참 (단 15, s 16.8..30, 높이 12.6) → 줄2: 단 16..29 → 위 참 (단 30, s 46.8..52, 24.6)
--   → 차도 메움 (s 52..64 = z −1520..−1532, Asphalt 24.5..24.6: 차도_0·_1 은 z −1520 부터, 차도_2 는 −1532 부터라 비어 있던 자리).
--   단 높이 0.8 ×30 (0.6 → 24.6). 디딤판 0.3 (앞코 0.2), 밑은 콘크리트 몸체.
-- 양옆: 절벽(옹벽24) 을 파고 낸 자리 → 옆벽 x ±40.5..44, 높이 0 → 25.2 + 갓돌(25.2..25.6) + 녹슨 난간 (L1 보도에서 떨어지지 않게).
--   옆벽 색 = 옹벽24 색 (140,134,124). 가운데 손잡이 2줄 x ±14.4 (줄1·줄2).
-- 낡음: 줄1 동쪽 칸 한 구덩이(몸체 꺼짐·철근·잔해), 디딤판 갈라짐·앞코 깨짐·얼룩, 갓돌 빠진 토막(하나는 계단 위로 떨어짐),
--       난간 기둥 빠짐·휨·끊김, 옆벽 줄눈 판 + 빗물 자국 텍스처 (⑦-16), 참 위 벽 밑 잔해, 가운데 참 화단(흙만, 테두리 깨짐), 꺼진 가로등 2 (맵 StreetLamp 복제).
-- 다 만든 뒤 위 참 둘레(다른 스크립트 잔해·Town2_Props)에서 밑 0.45 안에 받침이 없는 조각은 같은 Bin 으로 (속성 From).
-- _G.GS_STAGE = 1 (만들기) / 2 (겹침·뜬 것·지형 덮음·단 높이·길찾기 검사)
-- 레이캐스트: Exclude {Town2_Props} 금지(Studio 멈춤).
local STAGE = _G.GS_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local BOALL = workspace.Town2_Blockout
local OR = BOALL["오르내림"]
local E = 0.01
local SIGNS = { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }
local function corners(p, cf, size)
	cf = cf or p.CFrame; size = size or p.Size
	local t, h = {}, size / 2
	for _, s in ipairs(SIGNS) do table.insert(t, cf:PointToWorldSpace(h * s)) end
	return t
end
local function zOf(s) return -1468 - s end
local XW = 40.5 -- 옆벽 안쪽 면 (지형 부푼 면 40.7 을 덮게)
local BLOCK_NAMES = { ["대계단 밑"] = true, ["대계단 1"] = true, ["대계단 2"] = true, ["대계단 참 1"] = true, ["대계단 참 2"] = true }

local C_WALL = Color3.fromRGB(140, 134, 124) -- 옹벽24
local C_BODY = Color3.fromRGB(126, 121, 112)
local C_TREAD = Color3.fromRGB(138, 135, 128)
local C_CURB = Color3.fromRGB(178, 175, 166)
local C_RUST = Color3.fromRGB(74, 57, 47)
local C_ASPH = Color3.fromRGB(62, 62, 64)
local C_SOIL = Color3.fromRGB(86, 72, 56)

-- 디딤 목록 {i, s0, s1, h}
local function treads()
	local t = {}
	for i = 1, 30 do
		local h = 0.6 + 0.8 * i
		local s0, s1
		if i <= 14 then s0 = 1.2 * (i - 1); s1 = s0 + 1.2
		elseif i == 15 then s0 = 16.8; s1 = 30
		elseif i <= 29 then s0 = 30 + 1.2 * (i - 16); s1 = s0 + 1.2
		else s0 = 46.8; s1 = 52 end
		table.insert(t, { i = i, s0 = s0, s1 = s1, h = h })
	end
	return t
end
local function surfAt(TR, s)
	if s < 0 then return 0.6 end
	for _, it in ipairs(TR) do if s >= it.s0 and s < it.s1 then return it.h end end
	return 24.6
end

if STAGE == 1 then
	local old = workspace:FindFirstChild("Town2_GrandStairs"); if old then old:Destroy() end
	local function pathOf(o) local t = {}; while o and o ~= game do table.insert(t, 1, o.Name); o = o.Parent end; return table.concat(t, "/") end
	local function resolve(p) local o = game; for s in string.gmatch(p, "[^/]+") do o = o and o:FindFirstChild(s) end; return o end
	local bin = SS:FindFirstChild("Town2_GrandStairs_Bin")
	if bin then
		local tb = bin:FindFirstChild("TB_Corridor")
		if tb then T:PasteRegion(tb, Vector3int16.new(-12, 0, -383), true); tb:Destroy() end
		for _, c in ipairs(bin:GetChildren()) do
			local ov = c:FindFirstChild("GS_Parent"); local p = ov and ov.Value or resolve(c:GetAttribute("From") or "")
			if ov then ov:Destroy() end
			if p then c.Parent = p end
		end
	else bin = Instance.new("Folder"); bin.Name = "Town2_GrandStairs_Bin"; bin.Parent = SS end
	local binned, binnedProps, binnedFloat = 0, 0, {}
	local function toBin(o)
		o:SetAttribute("From", pathOf(o.Parent))
		local ov = Instance.new("ObjectValue"); ov.Name = "GS_Parent"; ov.Value = o.Parent; ov.Parent = o
		o.Parent = bin; binned += 1
	end
	local blocks = {}
	for _, c in ipairs(OR:GetChildren()) do if BLOCK_NAMES[c.Name] then table.insert(blocks, c) end end
	assert(#blocks == 5, "블록아웃 대계단 수 " .. #blocks)
	local props = workspace:FindFirstChild("Town2_Props")
	local function topOf(p) local o = p; while o.Parent and o.Parent ~= props and o.Parent.Parent ~= props do o = o.Parent end; return o end
	if props then
		local rpS = RaycastParams.new(); rpS.FilterType = Enum.RaycastFilterType.Include; rpS.FilterDescendantsInstances = blocks
		local onB = {}
		for _, p in ipairs(props:GetDescendants()) do
			if p:IsA("BasePart") then
				local q = p.Position
				if q.X > -46 and q.X < 46 and q.Z > -1534 and q.Z < -1466 and q.Y > -2 and q.Y < 30 then
					if workspace:Raycast(q + V(0, 0.3, 0), V(0, -3, 0), rpS) then onB[topOf(p)] = true end
				end
			end
		end
		for o in pairs(onB) do if o.Parent then toBin(o); binnedProps += 1 end end
	end
	for _, c in ipairs(blocks) do toBin(c) end
	-- 지형: 계단 칸(x −44..44, y 0..28, z −1532..−1468) 안에 절벽 지형이 옆벽 안쪽으로 삐져나와 있음 → 비움 (몸체·옆벽이 다 덮음)
	-- 지형 표면은 꽉 찬 칸(x ±44..48)에서 빈 칸 쪽으로 x ±40.7 까지 부풀어 나옴 → 옆벽 안쪽 면을 x ±40.5 로 (벽 두께 3.5) 해 덮음.
	--   벽 뒤 칸까지 비우면 L1 땅(z −1500..−1504)에 구멍이 나서 안 함.
	local reg = Region3int16.new(Vector3int16.new(-12, 0, -383), Vector3int16.new(11, 6, -368))
	local tr = T:CopyRegion(reg); tr.Name = "TB_Corridor"; tr:SetAttribute("Corner", "-12,0,-383"); tr.Parent = bin
	T:FillRegion(Region3.new(V(-44, 0, -1532), V(44, 28, -1468)), 4, Enum.Material.Air)

	local F = Instance.new("Folder"); F.Name = "Town2_GrandStairs"; F.Parent = workspace
	local rng = Random.new(51216)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local function mk(par, name, size, cf, mat, col)
		local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
		p.Material = mat or Enum.Material.Concrete; p.Color = col or C_WALL
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end
	-- 좌표 상자 (x, y, s 범위)
	local function box(par, name, x0, x1, y0, y1, s0, s1, mat, col)
		if x0 > x1 then x0, x1 = x1, x0 end
		local z0, z1 = zOf(s1), zOf(s0)
		x0 += E; x1 -= E; y0 += E; y1 -= E; z0 += E; z1 -= E
		if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05 then return nil end
		return mk(par, name, V(x1 - x0, y1 - y0, z1 - z0), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, col)
	end
	local function shade(c, a) return c:Lerp(Color3.fromRGB(92, 88, 82), a) end

	local S = Instance.new("Model"); S.Name = "구조"; S.Parent = F
	local W = Instance.new("Model"); W.Name = "옆벽"; W.Parent = F
	local Rl = Instance.new("Model"); Rl.Name = "난간"; Rl.Parent = F
	local D = Instance.new("Model"); D.Name = "잔해"; D.Parent = F
	local DECO = Instance.new("Model"); DECO.Name = "꾸밈"; DECO.Parent = F

	local opP = OverlapParams.new(); opP.FilterType = Enum.RaycastFilterType.Exclude
	local SUP = { T, S, D, DECO }
	local function place(par, name, sizeFn, xr, sr, tilt, mat, col, tries)
		for _ = 1, tries or 40 do
			local size = sizeFn()
			local x, z = R(xr[1], xr[2]), zOf(R(sr[1], sr[2]))
			local rot = CFrame.Angles(0, R(0, math.pi * 2), 0) * CFrame.Angles(R(-tilt, tilt), 0, R(-tilt, tilt))
			local cs = corners(nil, rot, size)
			local low = cs[1]; for _, c in ipairs(cs) do if c.Y < low.Y then low = c end end
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = SUP
			local hit = workspace:Raycast(V(x + low.X, 40, z + low.Z), V(0, -45, 0), rp)
			if hit then
				local cf = CFrame.new(x, hit.Position.Y - low.Y + 0.02, z) * rot
				local p = mk(par, name, size, cf, mat, col)
				opP.FilterDescendantsInstances = { T, p }
				local bad = #workspace:GetPartsInPart(p, opP) > 0
				if not bad then
					for _, c in ipairs(corners(p)) do
						local h2 = workspace:Raycast(V(c.X, 40, c.Z), V(0, -45, 0), rp)
						if h2 and h2.Instance ~= p and h2.Position.Y > c.Y + 0.05 then bad = true; break end
					end
				end
				if not bad then return p end
				p:Destroy()
			end
		end
		return nil
	end

	local TR = treads()
	-- 구덩이 (줄1 동쪽 칸)
	local pitX = { R(19, 23), 0 }; pitX[2] = pitX[1] + R(8, 10.5)
	local pi0 = rng:NextInteger(4, 6); local pitI = { pi0, pi0 + rng:NextInteger(3, 4) }
	local pitFloor = {}
	-- 디딤판 가로 나눔 (4칸 + 위 참·차도 메움은 x ±44)
	local SEG = { -XW, -21.2, 0, 21.2, XW }
	local nCrack, nChip = 0, 0
	local log = {}
	for _, it in ipairs(TR) do
		local i, s0, s1, h = it.i, it.s0, it.s1, it.h
		local xa, xb = -XW, XW
		if i == 30 then xa, xb = -44, 44 end
		local inPit = i >= pitI[1] and i <= pitI[2]
		-- 몸체
		if inPit then
			local fl = math.max(0.9, h - 0.3 - R(1.5, 2.3)); pitFloor[i] = fl
			box(S, "단 몸체", xa, pitX[1], 0, h - 0.3, s0, s1, Enum.Material.Concrete, C_BODY)
			box(S, "구덩이 바닥", pitX[1], pitX[2], 0, fl, s0, s1, Enum.Material.Concrete, shade(C_BODY, 0.35))
			box(S, "단 몸체", pitX[2], xb, 0, h - 0.3, s0, s1, Enum.Material.Concrete, C_BODY)
		else
			box(S, "단 몸체", xa, xb, 0, h - 0.3, s0, s1, Enum.Material.Concrete, C_BODY)
		end
		-- 디딤판 칸들
		local segs = {}
		local sx = (i == 30) and { -44, -XW, -21.2, 0, 21.2, XW, 44 } or SEG
		for k = 1, #sx - 1 do
			local a, b = sx[k], sx[k + 1]
			if inPit and b > pitX[1] and a < pitX[2] then
				if a < pitX[1] then table.insert(segs, { a, pitX[1] }) end
				if b > pitX[2] then table.insert(segs, { pitX[2], b }) end
			else table.insert(segs, { a, b }) end
		end
		local nose = (i > 1) and 0.2 or 0
		for _, sg in ipairs(segs) do
			local a, b = sg[1], sg[2]
			local nose = (math.abs(a) >= XW - 0.01 and math.abs(b) >= XW - 0.01) and 0 or nose
			local col = shade(C_TREAD, rng:NextNumber() < 0.2 and R(0.3, 0.55) or R(0, 0.2))
			local r = rng:NextNumber()
			if i > 1 and r < 0.13 and b - a > 4 then
				-- 앞코 일부 깨짐
				nChip += 1
				local xc = R(a + 1.5, b - 1.5); local cw = R(1, 3)
				local chip = R(0.3, 0.55)
				box(S, "디딤판", a, xc, h - 0.3, h, s0 - nose, s1, Enum.Material.Concrete, col)
				box(S, "디딤판 깨짐", xc, math.min(b, xc + cw), h - 0.3, h, s0 + chip, s1, Enum.Material.Concrete, col)
				if xc + cw < b then box(S, "디딤판", xc + cw, b, h - 0.3, h, s0 - nose, s1, Enum.Material.Concrete, col) end
			elseif r < 0.27 and b - a > 6 then
				-- 갈라진 판: x 로 금 0.12, 한쪽 0.06 내려앉음
				nCrack += 1
				local xc = R(a + 3, b - 3)
				box(S, "디딤판", a, xc - 0.06, h - 0.3, h, s0 - nose, s1, Enum.Material.Concrete, col)
				box(S, "디딤판 금", xc + 0.06, b, h - 0.3, h - 0.06, s0 - nose, s1, Enum.Material.Concrete, shade(col, 0.15))
			else
				box(S, "디딤판", a, b, h - 0.3, h, s0 - nose, s1, Enum.Material.Concrete, col)
			end
		end
		-- 구덩이 가장자리 철근 (깨진 판 끝에서 구덩이 쪽으로)
		if inPit then
			for _, edge in ipairs({ { pitX[1], 1 }, { pitX[2], -1 } }) do
				for _ = 1, rng:NextInteger(0, 2) do
					local a = V(edge[1] + edge[2] * 0.3, R(pitFloor[i] + 0.4, h - 0.5), zOf(R(s0 + 0.2, s1 - 0.2)))
					local d = V(edge[2], R(-0.7, 0.1), R(-0.4, 0.4)).Unit
					local L = R(0.8, 1.8)
					local b = a + d * L
					mk(D, "철근", V(0.12, 0.12, L + 0.3), CFrame.lookAt((a + b) / 2 - d * 0.15, b), Enum.Material.CorrodedMetal, C_RUST)
				end
			end
		end
	end
	-- 구덩이 앞뒤(남·북) 면 철근
	for _, ii in ipairs({ pitI[2] + 1 }) do
		local it = TR[ii]
		for _ = 1, 2 do
			local a = V(R(pitX[1] + 0.5, pitX[2] - 0.5), R(pitFloor[pitI[2]] + 0.4, it.h - 0.6), zOf(it.s0) + 0.3)
			local d = V(R(-0.4, 0.4), R(-0.6, 0.1), 1).Unit
			local L = R(0.8, 1.5)
			local b = a + d * L
			mk(D, "철근", V(0.12, 0.12, L + 0.3), CFrame.lookAt((a + b) / 2 - d * 0.15, b), Enum.Material.CorrodedMetal, C_RUST)
		end
	end
	-- 차도 메움 (s 52..64)
	box(S, "차도 메움 몸체", -44, 44, 0, 24.5, 52, 64, Enum.Material.Concrete, C_BODY)
	box(S, "차도 메움", -44, 44, 24.5, 24.6, 52, 64, Enum.Material.Asphalt, C_ASPH)
	task.wait()

	-- 옆벽 + 갓돌 (갓돌은 토막, 몇 토막 빠짐)
	local capGone = {}
	for _, side in ipairs({ -1, 1 }) do
		local x0, x1 = side * XW, side * 44
		box(W, "옆벽", x0, x1, 0, 25.2, 0, 46.8, Enum.Material.Concrete, C_WALL)
		local s = 0
		while s < 46.8 - 0.1 do
			local L = math.min(R(4.5, 7), 46.8 - s)
			if rng:NextNumber() < 0.1 and s > 4 then
				table.insert(capGone, { side = side, s0 = s, s1 = s + L })
				-- 빠진 자리: 벽 윗면 깨진 덩이 조금
				box(W, "옆벽 깨진 위", x0 + side * 0.3, x1 - side * 0.2, 25.2, 25.2 + R(0.1, 0.25), s + R(0.5, 1.5), s + L - R(0.5, 1.5), Enum.Material.Concrete, shade(C_WALL, 0.3))
			else
				box(W, "갓돌", x0 - side * 0.0, x1, 25.2, 25.6, s, s + L - 0.04, Enum.Material.Concrete, shade(C_CURB, R(0, 0.3)))
			end
			s += L
		end
	end
	-- 옛 네모 판 얼룩: 난수 순서·잔해 자리를 지키려고 만들어 두고, 끝에서 지운 뒤 줄눈 판 + 텍스처로 바꿈 (⑦-16)
	local nSt = 0
	for _, side in ipairs({ -1, 1 }) do
		local used = {}
		for _ = 1, 30 do
			local w = R(0.5, 2.2)
			local s0 = R(0.5, 46.3 - w)
			local clash = false
			for _, u in ipairs(used) do if s0 < u[2] + 0.1 and s0 + w > u[1] - 0.1 then clash = true end end
			if clash then continue end
			table.insert(used, { s0, s0 + w })
			local bot = -1e9
			for ss = s0 - 0.5, s0 + w + 0.5, 0.2 do bot = math.max(bot, surfAt(TR, ss) + 0.3) end
			local top = 25.2 - R(0.1, 0.5)
			local len = math.min(R(3, 16), top - bot)
			if len > 1.2 then
				local dark = rng:NextNumber() < 0.3
				local xf = side * (XW - 0.07)
				box(W, "벽 얼룩", xf, side * (XW - 0.0), top - len, top, s0, s0 + w, Enum.Material.Concrete,
					dark and Color3.fromRGB(88, 85, 76) or shade(C_WALL, R(0.3, 0.6)))
				nSt += 1
			end
		end
	end
	task.wait()

	-- 난간 (갓돌 위 x ±43.2, 가운데 손잡이 x ±14.4)
	local function rail(a, b, nm)
		local L = (b - a).Magnitude
		mk(Rl, nm, V(0.22, 0.22, L), CFrame.lookAt((a + b) / 2, b), Enum.Material.CorrodedMetal, C_RUST)
	end
	local function postLine(list, dirS)
		local tops, mids = {}, {}
		for i, p in ipairs(list) do
			local r = rng:NextNumber()
			if r < 0.1 then
				p.gone = true
				mk(Rl, "난간 밑동", V(0.3, R(0.3, 0.7), 0.3), CFrame.new(p.base + V(0, 0.2, 0)), Enum.Material.CorrodedMetal, C_RUST)
			elseif r < 0.2 then
				p.bent = true
				local cf = CFrame.new(p.base) * CFrame.Angles(R(-0.6, 0.6), 0, R(-0.5, 0.5)) * CFrame.new(0, 1.5, 0)
				mk(Rl, "난간 기둥 휨", V(0.3, 3, 0.3), cf, Enum.Material.CorrodedMetal, C_RUST)
			else
				mk(Rl, "난간 기둥", V(0.3, 3, 0.3), CFrame.new(p.base + V(0, 1.5, 0)), Enum.Material.CorrodedMetal, C_RUST)
				tops[i] = p.base + V(0, 2.9, 0); mids[i] = p.base + V(0, 1.4, 0)
			end
		end
		for i = 1, #list - 1 do
			local j = i + 1
			if tops[i] and tops[j] and list[j].s - list[i].s < 4.6 then
				if rng:NextNumber() > 0.12 then rail(tops[i], tops[j], "난간 손잡이") end
				if rng:NextNumber() > 0.2 then rail(mids[i], mids[j], "난간 중간대") end
			elseif tops[i] and (list[j].gone or list[j].bent) and rng:NextNumber() < 0.5 then
				local d = V(R(-0.3, 0.3), -0.55, -0.8).Unit
				rail(tops[i], tops[i] + d * R(1.2, 2.2), "난간 손잡이 끊김")
			end
		end
	end
	for _, side in ipairs({ -1, 1 }) do
		local list, s = {}, 0.6
		while s <= 46.2 do
			local onCap = true
			for _, g in ipairs(capGone) do if g.side == side and s > g.s0 - 0.3 and s < g.s1 + 0.3 then onCap = false end end
			if onCap then table.insert(list, { s = s, base = V(side * 42.25, 25.6, zOf(s)) }); s += 3.4 else s += 0.4 end
		end
		postLine(list)
	end
	for _, xr in ipairs({ -14.4, 14.4 }) do
		for _, fl in ipairs({ { 1, 14 }, { 16, 29 } }) do
			local list = {}
			for i = fl[1], fl[2], 2 do
				local it = TR[i]
				local sc = (it.s0 + it.s1) / 2
				table.insert(list, { s = sc, base = V(xr, it.h, zOf(sc)) })
			end
			postLine(list)
		end
	end
	task.wait()

	-- 가운데 참 화단 (x −7..7, s 20.5..26.3), 흙만, 테두리 한쪽 깨짐
	local hL = 12.6
	local pa, pb = 20.5, 26.3
	box(DECO, "화단 테두리", -7, 7, hL, hL + 0.9, pa, pa + 0.5, Enum.Material.Concrete, C_CURB)
	box(DECO, "화단 테두리", -7, 7, hL, hL + 0.9, pb - 0.5, pb, Enum.Material.Concrete, shade(C_CURB, 0.15))
	box(DECO, "화단 테두리", -7, -6.5, hL, hL + 0.9, pa + 0.5, pb - 0.5, Enum.Material.Concrete, C_CURB)
	local brk = R(pa + 1.2, pb - 2.2)
	box(DECO, "화단 테두리", 6.5, 7, hL, hL + 0.9, pa + 0.5, brk, Enum.Material.Concrete, C_CURB)
	box(DECO, "화단 테두리 깨짐", 6.5, 7, hL, hL + R(0.2, 0.4), brk + 0.05, brk + 1.2, Enum.Material.Concrete, shade(C_CURB, 0.3))
	box(DECO, "화단 테두리", 6.5, 7, hL, hL + 0.9, brk + 1.25, pb - 0.5, Enum.Material.Concrete, C_CURB)
	box(DECO, "화단 흙", -6.5, 6.5, hL, hL + 0.6, pa + 0.5, pb - 0.5, Enum.Material.Ground, C_SOIL)
	-- 흙이 깨진 테두리 밖으로 조금 흘러나옴
	box(DECO, "흘러나온 흙", 7, 7 + R(0.6, 1.2), hL, hL + 0.12, brk + 0.1, brk + 1.1, Enum.Material.Ground, C_SOIL)

	-- 꺼진 가로등 2 (맵 Town2_Props.StreetFurniture.StreetLamp 복제, x 65 근처 것)
	local nLamp = 0
	local sf = props and props:FindFirstChild("StreetFurniture")
	local src
	if sf then
		local best = 1e9
		for _, c in ipairs(sf:GetChildren()) do
			if c.Name == "StreetLamp" and (c:IsA("Model") or c:IsA("BasePart")) then
				local pv = c:GetPivot().Position
				local d = (V(pv.X, 0, pv.Z) - V(65, 0, -1520)).Magnitude
				if d < best then best = d; src = c end
			end
		end
	end
	if src then
		for _, sp in ipairs({ { -36.5, 23.5, 0, 0.0 }, { 36.5, 24, math.pi, 0.035 } }) do
			local c = src:Clone()
			local cf0 = c:IsA("Model") and c:GetBoundingBox() or c.CFrame
			local sz = c:IsA("Model") and select(2, c:GetBoundingBox()) or c.Size
			local pv = c:GetPivot()
			-- 피벗을 바닥 가운데로 옮기는 상대 위치
			local bottom = cf0.Position - V(0, sz.Y / 2, 0)
			local rel = pv.Position - bottom
			local target = CFrame.new(sp[1], hL + 0.02 + sp[4] * 3, zOf(sp[2])) * CFrame.Angles(0, sp[3], 0) * CFrame.Angles(sp[4], 0, 0)
			c:PivotTo(target * CFrame.new(rel) * (pv - pv.Position))
			c.Parent = DECO
			for _, d in ipairs(c:GetDescendants()) do
				if d:IsA("Light") then d.Enabled = false end
				if d:IsA("BasePart") then d.Anchored = true end
			end
			nLamp += 1
		end
	end
	task.wait()

	-- 느슨한 조각들
	local nRub, nPit, nCap = 0, 0, 0
	-- 구덩이 안 잔해
	for _ = 1, 9 do
		if place(D, "구덩이 잔해", function() return V(R(0.8, 2.4), R(0.4, 1.1), R(0.7, 1.8)) end,
			{ pitX[1] + 0.8, pitX[2] - 0.8 }, { TR[pitI[1]].s0 + 0.4, TR[pitI[2]].s1 - 0.4 }, 0.5, Enum.Material.Concrete, shade(C_TREAD, R(0, 0.35)), 20) then nPit += 1 end
	end
	-- 떨어진 갓돌 토막 (빠진 자리 밑 계단 위)
	for _, g in ipairs(capGone) do
		local xr = g.side == 1 and { 34, 38.6 } or { -38.6, -34 }
		if place(D, "떨어진 갓돌", function() return V(R(0.9, 1.5), 0.4, R(2.5, 4)) end, xr, { g.s0 - 1, g.s1 + 1 }, 0.35, Enum.Material.Concrete, shade(C_CURB, 0.2), 40) then nCap += 1 end
	end
	-- 참 위 벽 밑 잔해 (가운데 참·위 참)
	for _, zone in ipairs({ { 17.4, 29.4 }, { 47.4, 51.4 } }) do
		for _, side in ipairs({ -1, 1 }) do
			for _ = 1, rng:NextInteger(2, 4) do
				local xr = side == 1 and { 36.6, 39.7 } or { -39.7, -36.6 }
				if place(D, "잔해", function() return V(R(0.4, 1.2), R(0.25, 0.6), R(0.4, 1.1)) end, xr, zone, 0.25, Enum.Material.Concrete, shade(C_WALL, R(0, 0.4)), 12) then nRub += 1 end
			end
		end
	end
	-- 계단 위 흩어진 작은 조각 (줄 위)
	for _ = 1, 10 do
		if place(D, "잔해", function() return V(R(0.3, 0.8), R(0.2, 0.45), R(0.3, 0.8)) end, { -38.5, 38.5 }, { 1, 45 }, 0.3, Enum.Material.Concrete, shade(C_TREAD, R(0, 0.4)), 12) then nRub += 1 end
	end
	task.wait()

	-- 다른 것이 위 참 둘레에서 떠 있게 됐는지 (블록아웃 치운 뒤): 다른 스크립트 잔해·Town2_Props
	local opB = OverlapParams.new(); opB.FilterType = Enum.RaycastFilterType.Exclude; opB.FilterDescendantsInstances = { F, T }
	local cand = workspace:GetPartBoundsInBox(CFrame.new(0, 26, -1500), V(100, 12, 72), opB)
	local seen = {}
	for _, p in ipairs(cand) do
		local nm = p:GetFullName()
		local loose = string.find(nm, "Town2_OverpassRamps.잔해", 1, true) or string.find(nm, "내려앉은 칸 잔해", 1, true) or (props and p:IsDescendantOf(props))
		if loose and p.Name ~= "철근" then
			local low
			for _, c in ipairs(corners(p)) do if not low or c.Y < low.Y then low = c end end
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { p }
			-- 가장 낮은 꼭짓점 둘레 4점 중 하나라도 받침이 있으면 됨
			local ok = false
			local ctr = p.Position
			for _, f in ipairs({ 0, 0.25, 0.5 }) do
				local q = low:Lerp(V(ctr.X, low.Y, ctr.Z), f)
				-- 위에서 쏨 (묻힌 조각은 꼭짓점이 받침 안에 있어 밑으로 쏘면 안 맞음)
				local r = workspace:Raycast(q + V(0, 2, 0), V(0, -2.65, 0), rp)
				if r then ok = true; break end
			end
			if not ok then
				local o = (props and p:IsDescendantOf(props)) and topOf(p) or p
				if not seen[o] then seen[o] = true; table.insert(binnedFloat, o) end
			end
		end
	end
	for _, o in ipairs(binnedFloat) do toBin(o) end

	-- 빗물 얼룩 텍스처 (⑦-16, 동쪽 램프와 같은 WallStain). 난수는 따로(rt) — 계단·난간·잔해 난수 순서는 그대로
	local RUN = { "98280302343983", "111635284427537", "103664532531623" }
	local DAMP = { "107870287296763", "88747542207064", "124765539005528" }
	local RUST = { "86340396766385", "130029161708107", "119495795130445", "125908196976796" }
	local rt = Random.new(61617)
	local function RT(a, b) return a + (b - a) * rt:NextNumber() end
	local STN = Instance.new("Model"); STN.Name = "얼룩"; STN.Parent = F
	local C_JOINT = Color3.fromRGB(98, 93, 85)
	local nTex = 0
	local function tex(p, face, id, tu, tv, u0, v0, tr)
		local t = Instance.new("Texture"); t.Name = "얼룩"; t.Texture = "rbxassetid://" .. id; t.Face = face
		t.StudsPerTileU = tu; t.StudsPerTileV = tv; t.OffsetStudsU = u0; t.OffsetStudsV = v0; t.Transparency = tr; t.Parent = p; nTex += 1
	end
	local function film(p)
		p.Transparency = 1; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Material = Enum.Material.SmoothPlastic
		return p
	end
	for _, p in ipairs(W:GetChildren()) do if p.Name == "벽 얼룩" or p.Name == "옆벽" then p:Destroy() end end
	local rise, run2 = 0.8, 1.2
	local TS = math.atan(rise / run2)
	for _, side in ipairs({ -1, 1 }) do
		local xi, xb = side * XW, side * (XW + 0.4)
		box(W, "옆벽", xb, side * 44, 0, 25.2, 0.4, 46.8, Enum.Material.Concrete, C_JOINT)
		local face = side == 1 and Enum.NormalId.Left or Enum.NormalId.Right
		local function uOf(s) return side == 1 and 48 - s or s end -- 그림의 오른쪽 = +1 쪽은 +z, −1 쪽은 −z
		-- 안쪽 면 판 (8 간격, 가로 줄눈 13)
		for i = 0, 5 do
			local a, b = math.max(8 * i, 0.4), math.min(8 * (i + 1), 46.8)
			local sa, sb = a + (i > 0 and 0.07 or 0), b - (i < 5 and 0.07 or 0)
			local col = shade(C_WALL, rt:NextNumber() < 0.2 and RT(0.2, 0.35) or RT(0, 0.14))
			for _, yr in ipairs({ { 0, 12.93 }, { 13.07, 25.2 } }) do
				local p = box(W, "옆벽 판", xi, xb, yr[1], yr[2], sa, sb, Enum.Material.Concrete, shade(col, RT(0, 0.06)))
				local uL = side == 1 and uOf(sb) or uOf(sa)
				tex(p, face, RUN[math.floor(uOf((a + b) / 2) / 24) % 3 + 1], 24, 25.3, uL % 24, 25.2 - yr[2], 0.05)
			end
		end
		-- 남쪽 끝면 판
		for _, yr in ipairs({ { 0, 12.93 }, { 13.07, 25.2 } }) do
			local p = box(W, "옆벽 판", xi, side * 44, yr[1], yr[2], 0, 0.4, Enum.Material.Concrete, shade(C_WALL, RT(0, 0.1)))
			local xL = math.min(xi, side * 44)
			tex(p, Enum.NormalId.Back, RUN[math.floor((xL + 1 - 44) / 24) % 3 + 1], 24, 25.3, (xL - 44) % 24, 25.2 - yr[2], 0.05)
		end
		-- 계단을 따라가는 바닥 때: 디딤판 뒤 모서리를 잇는 빗변에 눕힌 얇은 막 (디딤판 속은 가려짐)
		local function damp(s0, y0, s1, y1)
			local a, b = V(xi - side * 0.02, y0, zOf(s0)), V(xi - side * 0.02, y1, zOf(s1))
			local L, n = (b - a).Magnitude, nil
			n = math.ceil(L / 24)
			for q = 1, n do
				local c0, c1 = a:Lerp(b, (q - 1) / n), a:Lerp(b, q / n)
				local rot = CFrame.lookAt(c0, c1) -- −Z = 북쪽(오르는 쪽), Right = +x
				local p = film(mk(STN, "바닥 때", V(0.03, 3.6, L / n), rot.Rotation * CFrame.new(0, 1.8, 0) + (c0 + c1) / 2))
				tex(p, face, DAMP[rt:NextInteger(1, 3)], 24, 3.6, RT(0, math.max(0.1, 24 - L / n)), 0, 0.1)
			end
		end
		damp(0, 0.6, 16.8, 11.8); damp(16.8, 12.6, 30, 12.6); damp(30, 12.6, 46.8, 23.8)
	end
	-- 난간 기둥 밑 녹물
	for _, p in ipairs(Rl:GetChildren()) do
		local q = p.Position
		if math.abs(q.X) > 40 and (p.Name == "난간 기둥" or p.Name == "난간 밑동") and rt:NextNumber() < 0.3 then
			local side = q.X > 0 and 1 or -1
			local sc = RT(0.6, 1.1)
			local h = math.min(6 * sc, 25.18 - surfAt(TR, -1468 - q.Z) - 0.9)
			if h > 0.5 then
				local f2 = film(mk(STN, "녹물", V(0.02, h, 2 * sc), CFrame.new(side * (XW - 0.05), 25.18 - h / 2, q.Z)))
				tex(f2, side == 1 and Enum.NormalId.Left or Enum.NormalId.Right, RUST[rt:NextInteger(1, 4)], 2 * sc, 6 * sc, 0, 0, RT(0.2, 0.5))
			end
		end
	end

	F:SetAttribute("PitX", string.format("%.1f..%.1f", pitX[1], pitX[2]))
	F:SetAttribute("PitI", pitI[1] .. ".." .. pitI[2])
	table.insert(log, string.format("Bin: 블록아웃 %d, 위 소품 %d, 뜬 다른 조각 %d / 파트 %d", #blocks, binnedProps, #binnedFloat, #F:GetDescendants()))
	table.insert(log, string.format("구덩이 x %.1f..%.1f 단 %d..%d, 앞코 깨짐 %d, 금 %d, 얼룩 %d, 갓돌 빠짐 %d(떨어진 %d), 구덩이 잔해 %d, 잔해 %d, 가로등 %d",
		pitX[1], pitX[2], pitI[1], pitI[2], nChip, nCrack, nTex, #capGone, nCap, nPit, nRub, nLamp))
	local fl = {}
	for _, o in ipairs(binnedFloat) do table.insert(fl, o:GetAttribute("From") .. "/" .. o.Name) end
	if #fl > 0 then table.insert(log, "뜬 것 → Bin: " .. table.concat(fl, "; ")) end
	return table.concat(log, "\n")
end

if STAGE == 2 then
	local F = workspace.Town2_GrandStairs
	local out = {}
	local TR = treads()
	-- 1) 겹침(밖): 지형·자기·잔해띠 제외. 위 참·차도 메움에 원래 묻혀 있던 다른 스크립트 조각(밑면 22.5 이상)은 "기존 묻힘" 으로 따로
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits, embed = {}, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Parent.Name ~= "얼룩" then
			for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
				if h.Parent.Name ~= "잔해띠" then
					local low = 1e9
					for _, c in ipairs(corners(h)) do low = math.min(low, c.Y) end
					local nm = h:GetFullName()
					local ext = string.find(nm, "Town2_OverpassRamps", 1, true) or string.find(nm, "내려앉은 칸 잔해", 1, true)
					local key = nm .. " ← " .. p.Parent.Name .. "/" .. p.Name
					if ext and low >= 22.5 and p.Position.Z < -1513 then embed[key] = string.format("밑 %.2f", low)
					else hits[key] = (hits[key] or 0) + 1 end
				end
			end
		end
	end
	local nh, ne = 0, 0
	for k, v in pairs(hits) do nh += 1; if nh <= 30 then table.insert(out, "겹침 " .. k .. " ×" .. v) end end
	for _ in pairs(embed) do ne += 1 end
	table.insert(out, "겹침(밖) " .. nh .. ", 기존 묻힘(위 참, 다른 스크립트 조각) " .. ne)
	-- 2) 겹침(안): 난간·철근·가로등 제외
	local opS = OverlapParams.new(); opS.FilterType = Enum.RaycastFilterType.Include; opS.FilterDescendantsInstances = { F }
	local function skip(p) return p.Name == "철근" or p.Parent.Name == "얼룩" or p.Parent.Name == "난간" or (p:FindFirstAncestor("꾸밈") and p:FindFirstAncestorWhichIsA("Model") ~= F["꾸밈"]) end
	local selfN, selfEx = 0, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and not skip(p) then
			for _, h in ipairs(workspace:GetPartsInPart(p, opS)) do
				if not skip(h) then selfN += 1; if #selfEx < 8 then table.insert(selfEx, p:GetFullName() .. " ↔ " .. h:GetFullName()) end end
			end
		end
	end
	-- 가로등 vs 자기 밖 구조
	local lampHit = 0
	for _, m in ipairs(F["꾸밈"]:GetChildren()) do
		if m:IsA("Model") then
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("BasePart") and p.CanCollide then
					local o2 = OverlapParams.new(); o2.FilterType = Enum.RaycastFilterType.Exclude; o2.FilterDescendantsInstances = { m, T }
					for _, h in ipairs(workspace:GetPartsInPart(p, o2)) do lampHit += 1; table.insert(out, "  가로등 겹침 " .. p.Name .. " ↔ " .. h:GetFullName()) end
				end
			end
		end
	end
	table.insert(out, "겹침(안) " .. selfN .. " " .. table.concat(selfEx, " | ") .. " / 가로등 겹침 " .. lampHit)
	-- 3) 뜬 조각: 자기 잔해 + 위 참 둘레 다른 잔해·소품
	local nf, fEx = 0, {}
	local function floatCheck(p)
		local low
		for _, c in ipairs(corners(p)) do if not low or c.Y < low.Y then low = c end end
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { p }
		local ctr = p.Position
		for _, f in ipairs({ 0, 0.25, 0.5 }) do
			local q = low:Lerp(V(ctr.X, low.Y, ctr.Z), f)
			if workspace:Raycast(q + V(0, 2, 0), V(0, -2.65, 0), rp) then return true end
		end
		return false
	end
	for _, p in ipairs(F["잔해"]:GetChildren()) do
		if p:IsA("BasePart") and p.Name ~= "철근" and not floatCheck(p) then nf += 1; if #fEx < 6 then table.insert(fEx, p.Name) end end
	end
	local nf2, f2Ex = 0, {}
	local opB = OverlapParams.new(); opB.FilterType = Enum.RaycastFilterType.Exclude; opB.FilterDescendantsInstances = { F, T }
	for _, p in ipairs(workspace:GetPartBoundsInBox(CFrame.new(0, 26, -1500), V(100, 12, 72), opB)) do
		local nm = p:GetFullName()
		if (string.find(nm, "Town2_OverpassRamps.잔해", 1, true) or string.find(nm, "내려앉은 칸 잔해", 1, true) or string.find(nm, "Town2_Props", 1, true)) and p.Name ~= "철근" then
			if not floatCheck(p) then nf2 += 1; if #f2Ex < 6 then table.insert(f2Ex, nm) end end
		end
	end
	table.insert(out, "뜬 조각(자기) " .. nf .. " " .. table.concat(fEx, ",") .. " / 뜬 조각(둘레 다른 것) " .. nf2 .. " " .. table.concat(f2Ex, " | "))
	-- 4) 디딤판 위 지형 (머리 7 안) + 옆벽 안쪽 공간 지형 (가로 레이)
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = { T }
	local nt = 0
	for _, p in ipairs(F["구조"]:GetChildren()) do
		if string.sub(p.Name, 1, #"디딤판") == "디딤판" or p.Name == "차도 메움" then
			for _, dx in ipairs({ -0.45, 0, 0.45 }) do for _, dz in ipairs({ -0.45, 0, 0.45 }) do
				local q = p.Position + V(dx * p.Size.X, p.Size.Y / 2 + 0.05, dz * p.Size.Z)
				if workspace:Raycast(q, V(0, 7, 0), rpT) then nt += 1; if nt <= 8 then table.insert(out, string.format("  지형 덮음 %s (%.1f,%.1f,%.1f)", p.Name, q.X, q.Y, q.Z)) end end
			end end
		end
	end
	local nside = 0
	for s = 0.5, 46.5, 2 do
		for _, dy in ipairs({ 0.5, 2.5, 5 }) do
			local y = surfAt(TR, s) + dy
			for _, sd in ipairs({ -1, 1 }) do
				if workspace:Raycast(V(0, y, zOf(s)), V(sd * (XW - 0.05), 0, 0), rpT) then nside += 1 end
			end
		end
	end
	table.insert(out, "디딤판 위 지형 " .. nt .. ", 옆벽 안 지형 " .. nside)
	-- 5) 단 높이: 세 줄 (x −28.1 / 6.3 / 구덩이 밖 동쪽 36.9) 0.05 간격 윗면 레이 (구조만)
	local rpC = RaycastParams.new(); rpC.FilterType = Enum.RaycastFilterType.Include; rpC.FilterDescendantsInstances = { F["구조"] }
	for _, x in ipairs({ -28.1, 6.3, 36.9 }) do
		local mx, prev, last, miss = 0, nil, nil, 0
		for si = -20, 1300 do
			local s = si / 20 + 0.013
			local r = workspace:Raycast(V(x, 40, zOf(s)), V(0, -45, 0), rpC)
			if r then
				local y = r.Position.Y
				if last and math.abs(y - last) < 0.02 then
					if prev then mx = math.max(mx, math.abs(y - prev)) end
					prev = y
				end
				last = y
			else miss += 1 end
		end
		table.insert(out, string.format("x %.1f 최대 단차 %.2f, 빈칸 %d", x, mx, miss))
	end
	-- 6) 길찾기 (반지름 1.5, 점프 없음)
	local PS = game:GetService("PathfindingService")
	local function test(a, b, label)
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok = pcall(function() p:ComputeAsync(a, b) end)
		local s = label .. ": " .. (ok and p.Status.Name or "오류")
		if ok and p.Status == Enum.PathStatus.Success then
			local wps, len, outN, jumps = p:GetWaypoints(), 0, 0, 0
			for i, w in ipairs(wps) do
				if i > 1 then len += (w.Position - wps[i - 1].Position).Magnitude end
				local q = w.Position
				if q.X < -66 or q.X > 66 or q.Z > -1450 or q.Z < -1560 then outN += 1 end
				if w.Action == Enum.PathWaypointAction.Jump then jumps += 1 end
			end
			s ..= string.format(" 길이 %.0f, 점 %d, 바깥 점 %d, 점프 %d", len, #wps, outN, jumps)
		end
		table.insert(out, s)
	end
	local A = V(0, 3, -1458)
	local TOPP = V(8, 27.6, -1524)
	test(A, TOPP, "L0 → 위 참(차도 메움)")
	test(TOPP, A, "위 참 → L0")
	test(A, V(-60, 27.6, -1512), "L0 → 서쪽 L1 보도")
	test(A, V(60, 27.6, -1512), "L0 → 동쪽 L1 보도")
	test(V(60, 27.6, -1512), V(-20, 15.6, -1490), "동쪽 보도 → 가운데 참")
	return table.concat(out, "\n")
end
