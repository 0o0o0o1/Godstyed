-- Town2 절벽 지그재그 계단 L1(24.5) → L2(104.5) (2026-12-16, ⑦-13)
-- 블록아웃 `Town2_Blockout.오르내림` 의 `절벽계단 0..3`·`높은참0..3`·`밑1..3` (띠 4개, z −1880 에서 북쪽으로 15 씩, 띠마다 20 오름)
-- → 진짜 계단 `Workspace.Town2_CliffStairs` 로 바꿈. 블록아웃 파트는 지우지 않고 ServerStorage.Town2_CliffStairs_Bin 으로
--   (속성 From + ObjectValue CS_Parent). 그 위에 놓인 Town2_Props 소품도 같이. 다시 돌리면 Bin 을 제자리로 돌린 뒤 새로 만듦.
-- 띠 k: z [zA−15, zA], zA = −1880 − 15k. k 짝수 = 동쪽으로 오름(낮은 참 x −68..−56, 높은 참 56..68), 홀수 = 서쪽으로.
-- 계단 한 줄(x −56..56, 112): 처음 평지 6 → [오름 5단(디딤 2.8) → 참 11] ×4 → 오름 5단 → 끝 평지 6. 25단, 단 높이 0.8 (띠0 은 0.788).
-- 띠 k≥1 밑은 콘크리트 몸체(24.5 → h0−0.3)로 채움 = 절벽을 파고 만든 옹벽 계단. 디딤판 0.3 (앞코 0.2 내밈), 남쪽 가장자리 연석 + 녹슨 난간.
-- 낡음: 띠마다 바깥(남쪽) 가장자리 한 구간 무너짐(폭 3.5~5.5, 연석·난간 없음, 철근·떨어진 덩어리), 난간 기둥 빠짐·휨·손잡이 끊김,
--       벽 줄눈 + 빗물 자국 텍스처 (⑦-16), 갈라진 디딤판·앞코 깨짐, 참에 절벽에서 떨어진 바위, 벽 밑 잔해. 걷는 폭은 늘 9.5 이상.
-- _G.CS_STAGE = 1 (만들기) / 2 (겹침·뜬 것·지형 덮음·단 높이·길찾기 검사)
-- 레이캐스트: Exclude {Town2_Props} 금지(Studio 멈춤).
local STAGE = _G.CS_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local BOALL = workspace.Town2_Blockout
local OR = BOALL["오르내림"]
local L1 = 24.5
local E = 0.01 -- 붙는 면마다 0.01 띄움 (GetPartsInPart 면 닿음 방지)
local SIGNS = { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }
local function corners(p, cf, size)
	cf = cf or p.CFrame; size = size or p.Size
	local t, h = {}, size / 2
	for _, s in ipairs(SIGNS) do table.insert(t, cf:PointToWorldSpace(h * s)) end
	return t
end

local C_WALL = Color3.fromRGB(112, 108, 100)
local C_TREAD = Color3.fromRGB(138, 135, 128)
local C_CURB = Color3.fromRGB(178, 175, 166) -- 맵 난간 색
local C_RUST = Color3.fromRGB(74, 57, 47)
local C_ROCK = Color3.fromRGB(104, 99, 90)

local function stripInfo(k)
	local zA = -1880 - 15 * k
	local dir = (k % 2 == 0) and 1 or -1
	local h0 = L1 + 20 * k
	return { k = k, zA = zA, zB = zA - 15, dir = dir, h0 = h0, he = h0 + 20, hs = (k == 0) and (L1 + 0.3) or h0, base = (k == 0) and L1 or (h0 - 0.3) }
end
local function xOf(st, s) return st.dir == 1 and (-56 + s) or (56 - s) end

-- 계단 한 줄 단면: {s1, s2, h} (s = 낮은 끝에서 거리 0..112)
local function profile(st)
	local risers, pos = {}, 6
	for _ = 0, 4 do
		for i = 0, 4 do table.insert(risers, pos + i * 2.8) end
		pos += 11.2 + 11
	end
	local r = (st.he - st.hs) / #risers
	local iv, prev = {}, 0
	for i, s in ipairs(risers) do
		table.insert(iv, { prev, s, st.hs + (i - 1) * r })
		prev = s
	end
	table.insert(iv, { prev, 112, st.he })
	return iv, r
end

if STAGE == 1 then
	local old = workspace:FindFirstChild("Town2_CliffStairs"); if old then old:Destroy() end
	local function pathOf(o) local t = {}; while o and o ~= game do table.insert(t, 1, o.Name); o = o.Parent end; return table.concat(t, "/") end
	local function resolve(p) local o = game; for s in string.gmatch(p, "[^/]+") do o = o and o:FindFirstChild(s) end; return o end
	local bin = SS:FindFirstChild("Town2_CliffStairs_Bin")
	if bin then
		for _, c in ipairs(bin:GetChildren()) do
			local ov = c:FindFirstChild("CS_Parent"); local p = ov and ov.Value or resolve(c:GetAttribute("From") or "")
			if ov then ov:Destroy() end
			if p then c.Parent = p end
		end
	else bin = Instance.new("Folder"); bin.Name = "Town2_CliffStairs_Bin"; bin.Parent = SS end
	local binned, binnedProps = 0, 0
	local function toBin(o)
		o:SetAttribute("From", pathOf(o.Parent))
		local ov = Instance.new("ObjectValue"); ov.Name = "CS_Parent"; ov.Value = o.Parent; ov.Parent = o
		o.Parent = bin; binned += 1
	end
	local blocks = {}
	for _, c in ipairs(OR:GetChildren()) do if string.sub(c.Name, 1, #"절벽계단") == "절벽계단" then table.insert(blocks, c) end end
	assert(#blocks == 11, "블록아웃 절벽계단 수 " .. #blocks)
	-- 그 위에 놓인 소품 (밑으로 레이가 블록아웃 덩어리에 맞는 것) 도 같이
	local props = workspace:FindFirstChild("Town2_Props")
	if props then
		local rpS = RaycastParams.new(); rpS.FilterType = Enum.RaycastFilterType.Include; rpS.FilterDescendantsInstances = blocks
		local onB = {}
		for _, p in ipairs(props:GetDescendants()) do
			if p:IsA("BasePart") then
				local q = p.Position
				if q.X > -72 and q.X < 72 and q.Z > -1944 and q.Z < -1876 and q.Y > 20 and q.Y < 112 then
					if workspace:Raycast(q + V(0, 0.3, 0), V(0, -3, 0), rpS) then
						local o = p; while o.Parent and o.Parent ~= props and o.Parent.Parent ~= props do o = o.Parent end
						onB[o] = true
					end
				end
			end
		end
		for o in pairs(onB) do if o.Parent then toBin(o); binnedProps += 1 end end
	end
	for _, c in ipairs(blocks) do toBin(c) end

	local F = Instance.new("Folder"); F.Name = "Town2_CliffStairs"; F.Parent = workspace
	local rng = Random.new(51213)
	local function R(a, b) return a + (b - a) * rng:NextNumber() end
	local function mk(par, name, size, cf, mat, col)
		local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
		p.Material = mat or Enum.Material.Concrete; p.Color = col or C_WALL
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = par; return p
	end
	local function box(par, name, x0, x1, y0, y1, z0, z1, mat, col)
		if x0 > x1 then x0, x1 = x1, x0 end
		if z0 > z1 then z0, z1 = z1, z0 end
		x0 += E; x1 -= E; y0 += E; y1 -= E; z0 += E; z1 -= E
		if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05 then return nil end
		return mk(par, name, V(x1 - x0, y1 - y0, z1 - z0), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, col)
	end
	local function shade(c, a) return c:Lerp(Color3.fromRGB(92, 88, 82), a) end

	-- 빗물 얼룩 텍스처 (⑦-16, 동쪽 램프와 같은 WallStain). 난수는 따로(rt) — 계단·난간·잔해 난수 순서는 그대로
	local RUN = { "98280302343983", "111635284427537", "103664532531623" }
	local DAMP = { "107870287296763", "88747542207064", "124765539005528" }
	local RUST = { "86340396766385", "130029161708107", "119495795130445", "125908196976796" }
	local rt = Random.new(61618)
	local function RT(a, b) return a + (b - a) * rt:NextNumber() end
	local STN = Instance.new("Model"); STN.Name = "얼룩"; STN.Parent = F
	local C_JOINT = Color3.fromRGB(66, 63, 58)
	local nTex = 0
	local function tex(p, face, id, tu, tv, u0, v0, tr)
		local t = Instance.new("Texture"); t.Name = "얼룩"; t.Texture = "rbxassetid://" .. id; t.Face = face
		t.StudsPerTileU = tu; t.StudsPerTileV = tv; t.OffsetStudsU = u0; t.OffsetStudsV = v0; t.Transparency = tr; t.Parent = p; nTex += 1
	end
	local function film(p)
		p.Transparency = 1; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Material = Enum.Material.SmoothPlastic
		return p
	end
	local BK = Enum.NormalId.Back
	local function uOf(x) return x + 72 end
	local function runId(x) return RUN[math.floor(uOf(x) / 24) % 3 + 1] end

	-- 느슨한 조각 놓기: 방향 정하고 밑 지지면에 가장 낮은 꼭짓점이 닿게, 겹치면 다시 뽑음
	local opP = OverlapParams.new(); opP.FilterType = Enum.RaycastFilterType.Exclude
	local SUP = { T } -- 받침으로 볼 것: 지형 + 띠마다 구조·잔해 (난간은 빼서 난간 위에 얹히지 않게)
	local function place(par, name, sizeFn, xr, zr, tilt, mat, col, tries)
		for _ = 1, tries or 40 do
			local size = sizeFn()
			local x, z = R(xr[1], xr[2]), R(zr[1], zr[2])
			local rot = CFrame.Angles(0, R(0, math.pi * 2), 0) * CFrame.Angles(R(-tilt, tilt), 0, R(-tilt, tilt))
			local cs = corners(nil, rot, size)
			local low = cs[1]; for _, c in ipairs(cs) do if c.Y < low.Y then low = c end end
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = SUP
			local hit = workspace:Raycast(V(x + low.X, 112, z + low.Z), V(0, -100, 0), rp)
			if hit then
				local cf = CFrame.new(x, hit.Position.Y - low.Y + 0.02, z) * rot
				local p = mk(par, name, size, cf, mat, col)
				opP.FilterDescendantsInstances = { T, p }
				local bad = #workspace:GetPartsInPart(p, opP) > 0
				if not bad then
					-- 다른 꼭짓점이 땅 밑으로 들어가면 안 됨 (지형 포함)
					for _, c in ipairs(corners(p)) do
						local h2 = workspace:Raycast(V(c.X, 112, c.Z), V(0, -100, 0), rp)
						if h2 and h2.Instance ~= p and h2.Position.Y > c.Y + 0.05 then bad = true; break end
					end
				end
				if not bad then return p end
				p:Destroy()
			end
		end
		return nil
	end

	local log = {}
	local loose = 0
	local pf = {}
	for k = 0, 3 do
		local st = stripInfo(k)
		local M = Instance.new("Model"); M.Name = "띠" .. k
		local S = Instance.new("Model"); S.Name = "구조"; S.Parent = M
		local Rl = Instance.new("Model"); Rl.Name = "난간"; Rl.Parent = M
		local D = Instance.new("Model"); D.Name = "잔해"; D.Parent = M
		table.insert(SUP, S); table.insert(SUP, D)
		local zA, zB, dir = st.zA, st.zB, st.dir
		local iv = profile(st)
		-- 몸체 (띠 1~3): 절벽 파낸 자리를 채운 옹벽 덩어리
		if k >= 1 then box(S, "몸체", -68, 68, L1, st.base, zB, zA, Enum.Material.Concrete, C_WALL) end
		-- 낮은 참 (띠 0 = 입구 포장, 그 밖 = 앞 띠 높은 참과 이어진 꺾음 참)
		local lowX0, lowX1 = (dir == 1) and -68 or 56, (dir == 1) and -56 or 68
		local hiX0, hiX1 = (dir == 1) and 56 or -68, (dir == 1) and 68 or -56
		box(S, "디딤판 참", lowX0, lowX1, st.hs - 0.3, st.hs, zB, zA, Enum.Material.Concrete, shade(C_TREAD, R(0, 0.25)))
		-- 높은 참
		box(S, "참 몸체", hiX0, hiX1, st.base, st.he - 0.3, zB, zA, Enum.Material.Concrete, C_WALL)
		box(S, "디딤판 참", hiX0, hiX1, st.he - 0.3, st.he, zB, zA, Enum.Material.Concrete, shade(C_TREAD, R(0, 0.25)))

		-- 무너진 구간 (바깥 남쪽 가장자리)
		local za = R(38, 78); local zone = { za, za + R(14, 20) }
		local cuts = {}
		for i, it in ipairs(iv) do
			local sm = (it[1] + it[2]) / 2
			local inZone = sm > zone[1] and sm < zone[2]
			local cut = inZone and R(3.5, 5.5) or 0
			cuts[i] = cut
			local xa, xb = xOf(st, it[1]), xOf(st, it[2])
			local h = it[3]
			local zMain = zA - cut
			box(S, "단 몸체", xa, xb, st.base, h - 0.3, zB, zMain, Enum.Material.Concrete, C_WALL)
			-- 디딤판 (앞코 0.2 내밈 = 낮은 쪽으로). 갈라짐·앞코 깨짐·색 얼룩
			local nose = (i > 1) and 0.2 or 0
			local front = it[1] - nose
			local chip = (i > 1 and rng:NextNumber() < 0.12) and R(0.3, 0.6) or 0
			local col = shade(C_TREAD, rng:NextNumber() < 0.2 and R(0.3, 0.55) or R(0, 0.2))
			if i > 1 and chip > 0 then
				-- 앞코 일부만 깨짐: z 로 나눠 한쪽만 짧게
				local zc = R(zB + 3, zMain - 3)
				box(S, "디딤판", xOf(st, front), xb, h - 0.3, h, zB, zc, Enum.Material.Concrete, col)
				box(S, "디딤판 깨짐", xOf(st, it[1] + chip), xb, h - 0.3, h, zc, zMain, Enum.Material.Concrete, col)
			elseif rng:NextNumber() < 0.14 and it[2] - it[1] > 2 then
				-- 갈라진 판: z 방향 금 0.12, 한쪽 0.06 내려앉음
				local zc = R(zB + 4, zMain - 4)
				box(S, "디딤판", xOf(st, front), xb, h - 0.3, h, zB, zc - 0.06, Enum.Material.Concrete, col)
				box(S, "디딤판 금", xOf(st, front), xb, h - 0.3, h - 0.06, zc + 0.06, zMain, Enum.Material.Concrete, shade(col, 0.15))
			else
				box(S, "디딤판", xOf(st, front), xb, h - 0.3, h, zB, zMain, Enum.Material.Concrete, col)
			end
			if cut == 0 then
				-- 연석 (남쪽 가장자리, 디딤판 위 0.6). 띠 1~3 의 낮은 끝 평지는 꺾음 참 쪽이라 그대로 둠(난간은 계단 쪽만)
				if rng:NextNumber() > 0.06 then
					-- 다음 단 디딤판 앞코(0.2)와 안 겹치게 끝을 0.2 당김 (마지막 칸 다음은 앞코 없는 높은 참)
					local cEnd = (i < #iv) and xOf(st, it[2] - 0.2) or xb
					box(S, "연석", xOf(st, front), cEnd, h, h + 0.6, zA - 0.6, zA, Enum.Material.Concrete, shade(C_CURB, R(0, 0.3)))
				end
			else
				-- 무너진 면 철근
				local yLo = math.max(st.base, (k >= 1) and st.base or L1) + 0.4
				if h - 0.7 > yLo and rng:NextNumber() < 0.7 then
					for _ = 1, rng:NextInteger(1, 3) do
						local a = V(R(math.min(xa, xb) + 0.2, math.max(xa, xb) - 0.2), R(yLo, h - 0.5), zMain - 0.3)
						local d = V(R(-0.4, 0.4), R(-0.7, 0.1), 1).Unit
						local L = R(0.8, 1.8)
						local b = a + d * L
						mk(D, "철근", V(0.12, 0.12, L + 0.3), CFrame.lookAt((a + b) / 2 - d * 0.15, b), Enum.Material.CorrodedMetal, C_RUST)
					end
				end
			end
		end
		-- 높은 참 연석
		box(S, "연석", hiX0, hiX1, st.he, st.he + 0.6, zA - 0.6, zA, Enum.Material.Concrete, shade(C_CURB, R(0, 0.3)))

		-- 난간 기둥 자리: 계단 쪽 s (무너진 구간·연석 없는 곳 빼고) + 높은 참
		local posts = {}
		local function surfAt(s)
			for _, it in ipairs(iv) do if s >= it[1] and s < it[2] then return it[3] end end
			return st.he
		end
		local function curbAt(s)
			for i, it in ipairs(iv) do
				if s >= it[1] + 0.25 and s <= it[2] - 0.25 then return cuts[i] == 0 end
			end
			return s > 112
		end
		local s = 0.6
		while s <= 123.4 do
			local ok = curbAt(s)
			if ok then
				local h = surfAt(s)
				table.insert(posts, { s = s, h = h })
				s += 3.4
			else s += 0.4 end
		end
		local tops, mids = {}, {}
		for i, p in ipairs(posts) do
			local r = rng:NextNumber()
			local base = V(xOf(st, p.s), p.h + 0.6, zA - 0.3)
			if r < 0.12 then
				posts[i].gone = true -- 빠진 기둥 (밑동만)
				mk(Rl, "난간 밑동", V(0.3, R(0.3, 0.8), 0.3), CFrame.new(base + V(0, 0.2, 0)), Enum.Material.CorrodedMetal, C_RUST)
			elseif r < 0.25 and p.s > 20 then
				posts[i].bent = true
				local ang = R(0.35, 0.7)
				local cf = CFrame.new(base) * CFrame.Angles(ang, 0, R(-0.15, 0.15)) * CFrame.new(0, 1.5, 0)
				mk(Rl, "난간 기둥 휨", V(0.3, 3, 0.3), cf, Enum.Material.CorrodedMetal, C_RUST)
			else
				mk(Rl, "난간 기둥", V(0.3, 3, 0.3), CFrame.new(base + V(0, 1.5, 0)), Enum.Material.CorrodedMetal, C_RUST)
				tops[i] = base + V(0, 2.9, 0); mids[i] = base + V(0, 1.4, 0)
			end
		end
		local function rail(a, b, nm)
			local L = (b - a).Magnitude
			mk(Rl, nm, V(0.22, 0.22, L), CFrame.lookAt((a + b) / 2, b), Enum.Material.CorrodedMetal, C_RUST)
		end
		for i = 1, #posts - 1 do
			local j = i + 1
			if tops[i] and tops[j] and posts[j].s - posts[i].s < 4.6 then
				if rng:NextNumber() > 0.14 then rail(tops[i], tops[j], "난간 손잡이") end
				if rng:NextNumber() > 0.22 then rail(mids[i], mids[j], "난간 중간대") end
			elseif tops[i] and (posts[j].gone or posts[j].bent) and rng:NextNumber() < 0.5 then
				-- 끊긴 손잡이가 처져 매달림
				local d = V(dir * 0.8, -0.55, 0.25).Unit
				rail(tops[i], tops[i] + d * R(1.2, 2.2), "난간 손잡이 끊김")
			end
		end

		-- 옛 네모 판 얼룩 (난수 순서·잔해 자리를 지키려고 만들어 두고 끝에서 지움): 이 띠 남쪽 벽면(띠0 = L1 에서 보이는 앞면, 그 밖 = 아래 띠 위로 드러난 옹벽)에 위에서 흘러내린 세로 줄
		local function surfX(stt, ivv, x)
			local lowA, lowB = (stt.dir == 1) and -68 or 56, (stt.dir == 1) and -56 or 68
			if x >= lowA and x <= lowB then return stt.hs end
			local hA, hB = (stt.dir == 1) and 56 or -68, (stt.dir == 1) and 68 or -56
			if x >= hA and x <= hB then return stt.he end
			local sv = (stt.dir == 1) and (x + 56) or (56 - x)
			for _, it in ipairs(ivv) do if sv >= it[1] - 0.2 and sv <= it[2] then return it[3] end end
			return stt.he
		end
		local stP, ivP
		if k >= 1 then stP = stripInfo(k - 1); ivP = profile(stP) end
		local nSt = 0
		for _ = 1, 26 do
			local w = R(0.5, 2.4)
			local x0 = R(-67.5, 67.5 - w)
			local topY, botY = 1e9, -1e9
			for xx = x0, x0 + w, 0.25 do
				topY = math.min(topY, surfX(st, iv, xx) - 0.45)
				botY = math.max(botY, (k >= 1) and (surfX(stP, ivP, xx) + 0.9) or (L1 + 0.15))
			end
			-- 무너진 구간 위는 빼고
			local s0 = (dir == 1) and (x0 + 56) or (56 - x0 - w)
			if not (s0 + w > zone[1] - 1 and s0 < zone[2] + 1) then
				local len = math.min(R(3, 14), topY - botY)
				if len > 1.2 then
					local dark = rng:NextNumber() < 0.3
					box(S, "벽 얼룩", x0, x0 + w, topY - len, topY, zA + 0.005, zA + 0.05, Enum.Material.Concrete,
						dark and Color3.fromRGB(78, 76, 66) or shade(C_WALL, R(0.35, 0.7)))
					nSt += 1
				end
			end
		end

		-- 빗물 자국 텍스처 + 줄눈 (⑦-16). 단 몸체·참 몸체 = 앞면에 바로, 밑 몸체 = 얇은 막으로 이어 흘러내림
		for _, p in ipairs(S:GetChildren()) do
			if p.Name == "단 몸체" or p.Name == "참 몸체" then
				-- 24 칸 경계를 넘는 조각은 가운데 기준 그림을 이어 붙임 (되풀이 폭 24)
				tex(p, BK, runId(p.Position.X), 24, 24, uOf(p.Position.X - p.Size.X / 2) % 24, 0, 0.05)
			end
		end
		local function floorAt(x) return (k >= 1) and surfX(stP, ivP, x) or L1 end
		local function wallFilm(name, x0, x1, y0, y1, dz)
			return film(mk(STN, name, V(x1 - x0, y1 - y0, 0.02), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, zA + dz)))
		end
		if k >= 1 then
			local segs = { { lowX0, lowX1, st.hs }, { hiX0, hiX1, st.he } }
			for _, it in ipairs(iv) do local a, b2 = xOf(st, it[1]), xOf(st, it[2]); table.insert(segs, { math.min(a, b2), math.max(a, b2), it[3] }) end
			for _, g in ipairs(segs) do
				local off = math.max(0, g[3] - 0.3 - st.base)
				local y0 = math.max(st.base - (24 - off), math.min(floorAt(g[1] + 0.05), floorAt(g[2] - 0.05)))
				if st.base - y0 > 0.4 then
					tex(wallFilm("흐른 자국", g[1], g[2], y0, st.base, 0.02), BK, runId((g[1] + g[2]) / 2), 24, 24, uOf(g[1]) % 24, off, 0.05)
				end
			end
			-- 바닥 때: 아래 띠 디딤판마다
			local psegs = { { stP.dir == 1 and -68 or 56, stP.dir == 1 and -56 or 68, stP.hs }, { stP.dir == 1 and 56 or -68, stP.dir == 1 and 68 or -56, stP.he } }
			for _, it in ipairs(ivP) do local a, b2 = xOf(stP, it[1]), xOf(stP, it[2]); table.insert(psegs, { math.min(a, b2), math.max(a, b2), it[3] }) end
			for _, g in ipairs(psegs) do
				local top = math.min(surfX(st, iv, g[1] + 0.05), surfX(st, iv, g[2] - 0.05)) - 0.35
				local h = math.min(3.4, top - g[3])
				if h > 0.5 then tex(wallFilm("바닥 때", g[1], g[2], g[3] + 0.01, g[3] + h, 0.04), BK, DAMP[math.floor(uOf((g[1] + g[2]) / 2) / 24) % 3 + 1], 24, 3.4, uOf(g[1]) % 24, 3.4 - h, 0.1) end
			end
		else
			for _, g in ipairs({ { -56, -48 }, { -48, -24 }, { -24, 0 }, { 0, 24 }, { 24, 48 }, { 48, 68 } }) do
				-- 무너진 구간(앞면이 파임)은 비우고 2 스터드씩
				for xx = g[1], g[2] - 2, 2 do
					local s0 = xx + 56
					if not (s0 + 2 > zone[1] - 3 and s0 < zone[2] + 3) then
						local h = math.min(3.4, surfX(st, iv, xx + 0.05) - 0.35 - L1)
						if h > 0.5 then tex(wallFilm("바닥 때", xx, xx + 2, L1 + 0.01, L1 + h, 0.04), BK, DAMP[math.floor(uOf(xx + 1) / 24) % 3 + 1], 24, 3.4, uOf(xx) % 24, 3.4 - h, 0.1) end
					end
				end
			end
		end
		-- 줄눈: 세로 8 간격 + 몸체 윗선
		local function joint(x0, x1, y0, y1)
			if x1 - x0 < 0.05 or y1 - y0 < 0.3 then return end
			local p = mk(STN, "줄눈", V(x1 - x0, y1 - y0, 0.06), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, zA + 0.03), Enum.Material.Concrete, C_JOINT)
			p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		end
		for xx = -64, 64, 8 do
			local s0 = (dir == 1) and (xx + 56) or (56 - xx)
			local top = math.min(surfX(st, iv, xx - 0.1), surfX(st, iv, xx + 0.1)) - 0.32
			if s0 > zone[1] - 3 and s0 < zone[2] + 3 then top = math.min(top, st.base) end
			joint(xx - 0.06, xx + 0.06, math.max(floorAt(xx - 0.1), floorAt(xx + 0.1)) + 0.01, top)
		end
		if k >= 1 then
			-- 몸체 윗선이 보이는 곳 (아래 띠 면보다 위)
			for xx = -68, 60, 8 do
				if st.base > math.max(floorAt(xx + 0.1), floorAt(xx + 7.9)) + 0.5 then
					local p = mk(STN, "줄눈", V(8, 0.12, 0.06), CFrame.new(xx + 4, st.base, zA + 0.031), Enum.Material.Concrete, C_JOINT)
					p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
				end
			end
		end
		-- 녹물: 난간 기둥 밑
		for i, p in ipairs(posts) do
			if p.s <= 112 and rt:NextNumber() < 0.25 then
				local sc, xx = RT(0.6, 1.1), xOf(st, p.s)
				local h = math.min(6 * sc, p.h - floorAt(xx) - 0.4)
				if h > 0.8 then tex(wallFilm("녹물", xx - sc, xx + sc, p.h - 0.02 - h, p.h - 0.02, 0.06), BK, RUST[rt:NextInteger(1, 4)], 2 * sc, 6 * sc, 0, 0, RT(0.2, 0.5)) end
			end
		end
		-- 녹물: 무너진 면 철근 밑
		for _, p in ipairs(D:GetChildren()) do
			if p.Name == "철근" and rt:NextNumber() < 0.8 then
				local q = p.CFrame * V(0, 0, p.Size.Z / 2) -- 벽에 박힌 쪽 끝
				local sv = (dir == 1) and (q.X + 56) or (56 - q.X)
				for i, it in ipairs(iv) do
					if sv >= it[1] and sv < it[2] and cuts[i] > 0 then
						local sc = math.min(RT(0.4, 0.8), (it[2] - it[1]) / 2)
						local h = math.min(6 * sc, q.Y - st.base - 0.05)
						local xx = math.clamp(q.X, math.min(xOf(st, it[1]), xOf(st, it[2])) + sc, math.max(xOf(st, it[1]), xOf(st, it[2])) - sc)
						if h > 0.5 then
							local f2 = film(mk(STN, "녹물", V(2 * sc, h, 0.02), CFrame.new(xx, q.Y - h / 2, zA - cuts[i] + 0.03)))
							tex(f2, BK, RUST[rt:NextInteger(1, 4)], 2 * sc, 6 * sc, 0, 0, RT(0.05, 0.3))
						end
					end
				end
			end
		end

		-- 무너진 구간 밑 떨어진 덩어리
		local zx0, zx1 = xOf(st, zone[1]), xOf(st, zone[2])
		if zx0 > zx1 then zx0, zx1 = zx1, zx0 end
		M.Parent = F
		local nCh = 0
		for _ = 1, 5 do
			local zr = (k == 0) and { zA - 3, zA + 6 } or { zA - 3.2, zA - 0.4 }
			if place(D, "떨어진 덩어리", function() return V(R(1, 2.6), R(0.5, 1.3), R(0.9, 2.2)) end, { zx0 + 1, zx1 - 1 }, zr, 0.45, Enum.Material.Concrete, shade(C_WALL, R(0, 0.3))) then nCh += 1 end
		end
		-- 꺾음 참 구석 바위 (절벽에서 떨어짐): 높은 참 바깥 벽 쪽 2~3
		local nRock = 0
		local wallX = (dir == 1) and 68 or -68
		for _ = 1, rng:NextInteger(2, 3) do
			local xr = (dir == 1) and { 64.5, 67 } or { -67, -64.5 }
			if place(D, "바위", function() local a = R(1.4, 3.2); return V(a, R(1, 2.4), R(1.2, 3)) end, xr, { zB + 1.5, zB + 6 }, 0.7, Enum.Material.Rock, shade(C_ROCK, R(0, 0.25))) then nRock += 1 end
		end
		-- 벽 밑 잔해 (북쪽 벽 따라 긴 참 위)
		local nRub = 0
		for _, it in ipairs(iv) do
			if it[2] - it[1] > 6 then
				for _ = 1, rng:NextInteger(1, 3) do
					local xa, xb = xOf(st, it[1] + 0.5), xOf(st, it[2] - 0.5)
					if xa > xb then xa, xb = xb, xa end
					if place(D, "잔해", function() return V(R(0.4, 1.1), R(0.25, 0.6), R(0.4, 1)) end, { xa, xb }, { zB + 0.5, zB + 2.4 }, 0.25, Enum.Material.Concrete, shade(C_WALL, R(0, 0.4)), 12) then nRub += 1 end
				end
			end
		end
		loose += nCh + nRock + nRub
		table.insert(log, string.format("띠%d 무너짐 s %.0f..%.0f, 기둥 %d, 덩어리 %d, 바위 %d, 잔해 %d", k, zone[1], zone[2], #posts, nCh, nRock, nRub))
		task.wait()
	end

	-- L2 절벽 위 가장자리 (전망대 앞): 출구(x −68..−56) 뺀 북쪽 가장자리에 연석 + 난간
	local TOP = Instance.new("Model"); TOP.Name = "위 가장자리"; TOP.Parent = F
	box(TOP, "연석", -55.4, 67.5, 102.6, 105.1, -1941.4, -1940.2, Enum.Material.Concrete, C_CURB)
	local prevTop
	local x = -54.8
	while x <= 67 do
		local b = V(x, 105.1, -1940.8)
		if rng:NextNumber() < 0.1 then
			prevTop = nil
		else
			mk(TOP, "난간 기둥", V(0.3, 3, 0.3), CFrame.new(b + V(0, 1.5, 0)), Enum.Material.CorrodedMetal, C_RUST)
			local t = b + V(0, 2.9, 0)
			if prevTop and rng:NextNumber() > 0.12 then
				mk(TOP, "난간 손잡이", V(0.22, 0.22, (t - prevTop).Magnitude), CFrame.lookAt((t + prevTop) / 2, t), Enum.Material.CorrodedMetal, C_RUST)
				local m1, m2 = prevTop - V(0, 1.5, 0), t - V(0, 1.5, 0)
				mk(TOP, "난간 중간대", V(0.22, 0.22, (m2 - m1).Magnitude), CFrame.lookAt((m1 + m2) / 2, m2), Enum.Material.CorrodedMetal, C_RUST)
			end
			prevTop = t
		end
		x += 3.6
	end

	for _, p in ipairs(F:GetDescendants()) do if p.Name == "벽 얼룩" then p:Destroy() end end
	table.insert(log, "얼룩 텍스처 " .. nTex)
	F:SetAttribute("PF_Start", "-62,27,-1870")
	F:SetAttribute("PF_End", "-62,107,-1947")
	table.insert(log, 1, string.format("Bin: 블록아웃 %d, 소품 %d / 파트 %d, 느슨한 조각 %d", binned - binnedProps, binnedProps, #F:GetDescendants(), loose))
	return table.concat(log, "\n")
end

if STAGE == 2 then
	local F = workspace.Town2_CliffStairs
	local out = {}
	-- 1) 겹침 (밖): 지형·자기·땅 자갈판 잔해띠 제외
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Parent.Name ~= "얼룩" then
			for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
				if h.Parent.Name ~= "잔해띠" then
					local key = h:GetFullName() .. " ← " .. p.Parent.Name .. "/" .. p.Name
					hits[key] = (hits[key] or 0) + 1
				end
			end
		end
	end
	local nh = 0
	for k, v in pairs(hits) do nh += 1; if nh <= 30 then table.insert(out, "겹침 " .. k .. " ×" .. v) end end
	table.insert(out, "겹침(밖) " .. nh)
	-- 2) 겹침 (안): 구조끼리, 느슨한 조각 vs 전부 (철근·난간끼리 제외)
	local opS = OverlapParams.new(); opS.FilterType = Enum.RaycastFilterType.Include; opS.FilterDescendantsInstances = { F }
	local selfN, selfEx = 0, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "철근" and p.Parent.Name ~= "난간" and p.Parent.Name ~= "위 가장자리" and p.Parent.Name ~= "얼룩" then
			for _, h in ipairs(workspace:GetPartsInPart(p, opS)) do
				if h.Name ~= "철근" and h.Parent.Name ~= "난간" and h.Parent.Name ~= "위 가장자리" and h.Parent.Name ~= "얼룩" then
					selfN += 1; if #selfEx < 8 then table.insert(selfEx, p:GetFullName() .. " ↔ " .. h:GetFullName()) end
				end
			end
		end
	end
	table.insert(out, "겹침(안) " .. selfN .. " " .. table.concat(selfEx, " | "))
	-- 3) 뜬 조각: 느슨한 조각(잔해 모델 안, 철근 제외)의 가장 낮은 꼭짓점 밑 0.25 안에 무엇이 있어야 함
	local nf, fEx = 0, {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Parent.Name == "잔해" and p.Name ~= "철근" then
			local low = nil
			for _, c in ipairs(corners(p)) do if not low or c.Y < low.Y then low = c end end
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { p }
			local r = workspace:Raycast(low + V(0, 0.2, 0), V(0, -0.45, 0), rp)
			if not r then nf += 1; if #fEx < 6 then table.insert(fEx, p:GetFullName()) end end
		end
	end
	table.insert(out, "뜬 조각 " .. nf .. " " .. table.concat(fEx, " | "))
	-- 4) 디딤판 위 지형 (머리 7 안)
	local rpT = RaycastParams.new(); rpT.FilterType = Enum.RaycastFilterType.Include; rpT.FilterDescendantsInstances = { T }
	local nt = 0
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and string.sub(p.Name, 1, #"디딤판") == "디딤판" then
			for _, dx in ipairs({ -0.45, 0, 0.45 }) do for _, dz in ipairs({ -0.45, 0, 0.45 }) do
				local q = p.Position + V(dx * p.Size.X, p.Size.Y / 2 + 0.05, dz * p.Size.Z)
				if workspace:Raycast(q, V(0, 7, 0), rpT) then nt += 1; table.insert(out, string.format("  지형 덮음 %s (%.1f,%.1f,%.1f)", p:GetFullName(), q.X, q.Y, q.Z)) end
			end end
		end
	end
	table.insert(out, "디딤판 위 지형 " .. nt)
	-- 5) 단 높이: 띠마다 걷는 줄(z = 가운데−2) 0.1 간격 윗면 레이 (구조만)
	local structs = {}
	for k = 0, 3 do table.insert(structs, F["띠" .. k]["구조"]) end
	local rpC = RaycastParams.new(); rpC.FilterType = Enum.RaycastFilterType.Include; rpC.FilterDescendantsInstances = structs
	for k = 0, 3 do
		local st = stripInfo(k)
		local mx, prev, miss, last = 0, nil, 0, nil
		for xi = -679, 679 do
			local x = xi / 10 + 0.037 -- 파트 사이 0.02 틈에 레이가 빠지지 않게
			-- 두 줄(z 가운데−2, −0.6) 중 높은 쪽 (금이 한 줄을 따라가도 걷는 면은 옆에 있음)
			local r = workspace:Raycast(V(x, 112, st.zA - 9.5), V(0, -100, 0), rpC)
			local r2 = workspace:Raycast(V(x, 112, st.zA - 6.9), V(0, -100, 0), rpC)
			if r2 and (not r or r2.Position.Y > r.Position.Y) then r = r2 end
			-- 0.2 이상 이어지는 높이만 셈 (판 사이 금 0.12 틈에 빠지는 것은 걷는 단이 아님)
			if r then
				local y = r.Position.Y
				if last and math.abs(y - last) < 0.02 then
					if prev then mx = math.max(mx, math.abs(y - prev)) end
					prev = y
				end
				last = y
			else miss += 1 end
		end
		table.insert(out, string.format("띠%d 최대 단차 %.2f, 빈칸 %d", k, mx, miss))
	end
	-- 6) 길찾기 (반지름 1.5, 점프 없음). 다른 길(언덕길)로 돌아가지 않았는지 점·길이 확인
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
				if q.X < -74 or q.X > 74 or q.Z > -1866 or q.Z < -1952 then outN += 1 end
				if w.Action == Enum.PathWaypointAction.Jump then jumps += 1 end
			end
			s ..= string.format(" 길이 %.0f, 점 %d, 바깥 점 %d, 점프 %d", len, #wps, outN, jumps)
		end
		table.insert(out, s)
	end
	local A, B = V(-62, 27, -1870), V(-62, 107, -1947)
	test(A, V(62, 46.5, -1888), "L1 → 띠0 높은 참")
	test(A, V(-62, 66.5, -1903), "L1 → 띠1 높은 참")
	test(A, V(62, 86.5, -1918), "L1 → 띠2 높은 참")
	test(A, B, "L1 계단 밑 → L2 전망대 앞")
	test(B, A, "L2 → L1 (내려감)")
	return table.concat(out, "\n")
end
