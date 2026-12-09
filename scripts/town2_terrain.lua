-- Town2 지형 빌더 (인수인계 0-19 ④). 높이·재질을 math.noise 로 계산해 덩어리(32×32 칸)마다 WriteVoxels.
-- 실행: python scripts/upload_luau.py Town2Terrain scripts/town2_terrain.lua → Studio execute_luau:
--   local m=game:GetService("InsertService"):LoadAsset(<ID>); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()
-- 옵션(_G): T2T_ONLY={x0,x1,zS,zN} 이 사각형과 겹치는 덩어리만 / T2T_OFF 평지 높이 보정 / T2T_COLORS=true 지형 색만 바꿈
-- 진행: workspace.Terrain 속성 T2T_done / T2T_total / T2T_fail / T2T_err. Terrain:Clear() 쓰지 않음(운하 물).
local T = workspace.Terrain
local VS = 4
local X0, X1, ZN, ZS = -1200, 1200, -2480, -700   -- 전체 범위 (ZN 북쪽 끝, ZS 남쪽 끝)
local L0, L1, L2 = 0.5, 24.5, 104.5
local CH = 32
local ONLY = _G.T2T_ONLY
local OFF = _G.T2T_OFF or 0
local SEED = 17.37

local M = Enum.Material
if _G.T2T_COLORS then
	T:SetMaterialColor(M.Grass, Color3.fromRGB(100, 101, 66))
	T:SetMaterialColor(M.Ground, Color3.fromRGB(112, 102, 88))
	T:SetMaterialColor(M.Rock, Color3.fromRGB(98, 93, 88))
	return "colors"
end

local function n2(x, z, s, o) return math.noise(x / s + SEED + o * 0.713, z / s + SEED * 1.37 + o * 0.291) end
local function fbm(x, z, s, oct)
	local a, t, f = 1, 0, 1
	for i = 1, oct do t += a * n2(x * f, z * f, s, i * 3.1); a *= 0.5; f *= 2 end
	return t
end
local function sm(e0, e1, v)
	local t = math.clamp((v - e0) / (e1 - e0), 0, 1)
	return t * t * (3 - 2 * t)
end
local function lerp(a, b, t) return a + (b - a) * t end

-- 놀이 영역 높이 (x −900..900, z −780..−2180). 돌려줌: 높이, 종류
-- 종류: F 평지(흙), S 비탈(풀), C 절벽, R 무너진 더미, G 고가 홈/계단 틈(밑)
local function play(x, z)
	-- L0 띠
	if z > -1468 then
		if x < -476 and z < -1360 then return L0 + 24 * (-1360 - z) / 108, "S" end  -- −472 보도 옆 한 칸 띄움(둥근 모서리)
		return L0 - OFF, "F"
	end
	-- 옹벽 자리 (−1468..−1500): 옹벽 파트 안으로 한 칸 들여서 L1 시작 (둥근 모서리가 파트 안에 숨게)
	if z > -1500 then
		if x < -472 then return L1, "S" end              -- 서쪽 비탈 위 평지
		if z > -1472 then return L0 - OFF, "F" end        -- 옹벽 밑 한 칸
		if x >= -44 and x < 44 then return L0 - OFF, "G" end  -- 대계단
		if x >= 468 and x < 760 then return L0 - OFF, "G" end -- 동쪽 램프 쐐기 (옹벽 파트 안으로 4, 참 760..800 은 L1)
		return L1, "F"
	end
	-- 서쪽 언덕길 쐐기 x −900..−700, z −1730..−1940 (+ 동쪽으로 12 내려오는 비탈)
	local function hill() return L1 + 80 * (-1730 - z) / 210 end
	if x < -700 and z < -1730 and z > -1880 then  -- 동쪽 변은 쐐기 안쪽 12 에서 내려옴 (물류 창고 x −700 안 덮게)
		local h = hill()
		if x >= -712 then h = lerp(h, L1, sm(-712, -700, x)) end
		if h > L1 + 0.5 then return h, "S" end
	end
	-- L1 띠
	if z > -1880 then
		if x >= -44 and x < 44 and z > -1528 then return L0 - OFF, "G" end  -- 대계단 윗부분 (계단 파트가 채움, 참 2 안으로 한 칸 들임)
		-- 절벽 밑 무너진 더미 (u −14..0), 계단 틈·고가 홈 둘레 비움
		local u = -1880 - z
		if u > -14 and math.abs(x) > 84 and not (x > 784 and x < 896) and x > -700 then
			local p = math.max(0, fbm(x, 0, 90, 2) + 0.15) * 15 + math.max(0, fbm(x, z, 14, 2)) * 3
			local h = L1 + p * sm(-14, 0, u) ^ 1.4
			if h > L1 + 0.3 then return h, "R" end
		end
		return L1 - OFF, "F"
	end
	-- 고가 홈
	if x >= 800 and x < 880 and z > -1956 then return L1, "G" end  -- 북쪽 끝 한 칸 덜 (접속로 난간 밑 꺼짐 막기)
	-- 절벽 띠
	if z > -1940 then
		if x >= -68 and x < 68 then return L1, "G" end  -- 절벽 계단 틈 (계단 파트가 채움)
		if x >= -72 and x < 72 then  -- 틈 가장자리 한 칸 = 계단참 높이 턱 (절벽 둥근 면이 계단참 위로 안 넘어오게)
			if x > 0 then return (z > -1910) and 44.5 or 84.5, "C" end
			return (z > -1924) and 64.5 or 104.5, "C"
		end
		local u = (-1880 - z) + 2.5 + 2.5 * fbm(x, 0, 60, 2)
		local a1 = 28 + 6 * n2(x, 0, 70, 5)
		local a2 = 56 + 6 * n2(x, 0, 70, 9)
		local p
		if u < 0 then p = 0
		elseif u < 5 then p = a1 * sm(0, 5, u) ^ 0.7
		elseif u < 8 then p = a1 + 2 * (u - 5) / 3
		elseif u < 13 then p = lerp(a1 + 2, a2, sm(8, 13, u) ^ 0.7)
		elseif u < 16 then p = a2 + 2 * (u - 13) / 3
		elseif u < 21 then p = lerp(a2 + 2, 80, sm(16, 21, u) ^ 0.7)
		else p = 80 end
		if p > 0 and p < 80 then p = math.clamp(p + 1.5 * n2(x, z, 9, 7), 0, 80) end
		if x < -700 then
			local hh = hill()
			if x < -712 or hh > L1 + p then return math.max(hh, L1 + p), "S" end
		end
		return L1 + p, "C"
	end
	if x >= -68 and x < 68 and z > -1944 then  -- 절벽 계단 마지막 줄 뒤 한 칸 = 계단 3 경사 높이 (L2 벽이 계단 위로 안 넘어오게)
		return math.clamp(94.5 - 20 * x / 112, 84.5, 104.5) - 0.1, "G"
	end
	return L2 - OFF, "F"
end

local function height(x, z)
	if x >= -900 and x < 900 and z <= -780 and z > -2180 then return play(x, z) end
	-- 바깥 산 (동·서·북). 남쪽(z > −780)은 끝을 낮춰 열어 둠
	local cx, cz = math.clamp(x, -898, 898), math.clamp(z, -2178, -782)
	local base = play(cx, cz)
	base += OFF
	local dx = math.max(-900 - x, x - 900, 0)
	local dz = math.max(-2180 - z, 0)
	local d = math.sqrt(dx * dx + dz * dz)
	local P = math.clamp(254.5 + 100 * (0.5 + 0.6 * fbm(x, z, 320, 2)), 254.5, 354.5)
	local r = sm(10, 240, d + 25 * n2(x, z, 120, 11))
	local ridge = 1 - math.abs(fbm(x, z, 90, 3))
	local h = base + 3 * sm(0, 10, d) + (P - base) * r ^ 1.15 + 28 * (ridge - 0.5) * r
	h = math.clamp(h, base, 354.5)
	local s = sm(-700, -960, z)
	return base + (h - base) * s, "M"
end

local function band(x, y, z)
	local b = math.floor((y + 5 * n2(x, z, 50, 13)) / 9) % 3
	return b == 2 and M.Slate or M.Rock
end

local function surf(kind, x, z, h, slope)
	local n = fbm(x, z, 40, 2)
	if kind == "F" or kind == "G" then
		if n > 0.25 then return M.Grass end  -- 진흙(Mud) 얼룩은 검은 점처럼 보여 뺌
		return M.Ground
	elseif kind == "S" then
		if slope > 1.2 then return nil end
		return n < -0.3 and M.Ground or M.Grass
	elseif kind == "R" then
		local m = fbm(x, z, 11, 2)
		if m > 0.15 then return M.Rock elseif m < -0.35 then return M.Slate end
		return M.Ground
	elseif kind == "C" then
		if slope > 0.9 then return nil end
		return n > 0 and M.Grass or M.Ground
	else -- 산
		if h > 300 and slope > 0.5 then return nil end
		if slope > 1.25 then return nil end
		if slope > 0.7 then return n > 0.1 and M.Rock or M.Ground end
		if n > -0.2 then return M.Grass end
		return M.Ground
	end
end

local cols = {}
for cxs = X0, X1 - 1, CH * VS do
	for czs = ZN, ZS - 1, CH * VS do
		local cx1, cz1 = math.min(cxs + CH * VS, X1), math.min(czs + CH * VS, ZS)
		if not ONLY or (cx1 > ONLY[1] and cxs < ONLY[2] and czs < ONLY[3] and cz1 > ONLY[4]) then
			table.insert(cols, { cxs, cx1, czs, cz1 })
		end
	end
end
T:SetAttribute("T2T_total", #cols)
T:SetAttribute("T2T_done", 0)
T:SetAttribute("T2T_fail", 0)
T:SetAttribute("T2T_err", "")

local done, fail = 0, 0
local maxH = -1e9
for _, c in ipairs(cols) do
	local ok, err = pcall(function()
		local x0, x1, z0, z1 = c[1], c[2], c[3], c[4]
		local nx, nz = (x1 - x0) / VS, (z1 - z0) / VS
		local H, K = {}, {}
		local lo, hi = 1e9, -1e9
		for i = 0, nx + 1 do
			H[i], K[i] = {}, {}
			for k = 0, nz + 1 do
				local h, kind = height(x0 + (i - 1) * VS + 2, z0 + (k - 1) * VS + 2)
				H[i][k], K[i][k] = h, kind
				if i >= 1 and i <= nx and k >= 1 and k <= nz then lo = math.min(lo, h); hi = math.max(hi, h) end
			end
		end
		maxH = math.max(maxH, hi)
		T:FillRegion(Region3.new(Vector3.new(x0, -64, z0), Vector3.new(x1, 400, z1)), VS, M.Air)
		local yb = math.floor((lo - 12) / VS) * VS
		local yt = math.ceil(hi / VS) * VS
		local ny = (yt - yb) / VS
		local mat, occ = {}, {}
		for i = 1, nx do
			mat[i], occ[i] = {}, {}
			local x = x0 + (i - 1) * VS + 2
			for j = 1, ny do mat[i][j], occ[i][j] = {}, {} end
			for k = 1, nz do
				local z = z0 + (k - 1) * VS + 2
				local h, kind = H[i][k], K[i][k]
				local slope = math.max(math.abs(H[i + 1][k] - H[i - 1][k]), math.abs(H[i][k + 1] - H[i][k - 1])) / (2 * VS)
				local sm_ = surf(kind, x, z, h, slope)
				local rocky = (kind == "C" or kind == "M" or kind == "R")
				for j = 1, ny do
					local y0 = yb + (j - 1) * VS
					local o = math.clamp((h - 2 - y0) / VS, 0, 1)  -- 재 봄: 겉면 = 맨 위 칸 가운데 + 4·채움 → 2 내려 맞춤
					occ[i][j][k] = o
					if o <= 0 then
						mat[i][j][k] = M.Air
					else
						local depth = h - (y0 + 2)
						if sm_ and depth < 6 then mat[i][j][k] = sm_
						elseif rocky then mat[i][j][k] = band(x, y0, z)
						elseif kind == "S" and not sm_ then mat[i][j][k] = M.Ground
						else mat[i][j][k] = depth < 10 and M.Ground or M.Rock end
					end
				end
			end
		end
		T:WriteVoxels(Region3.new(Vector3.new(x0, yb, z0), Vector3.new(x1, yt, z1)), VS, mat, occ)
	end)
	if ok then done += 1 else fail += 1; T:SetAttribute("T2T_err", tostring(err)) end
	T:SetAttribute("T2T_done", done)
	T:SetAttribute("T2T_fail", fail)
	task.wait()
end
T:SetAttribute("T2T_maxH", maxH)
return string.format("chunks %d ok %d fail %d maxH %.1f", #cols, done, fail, maxH)
