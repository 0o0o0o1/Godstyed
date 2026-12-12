-- Town2 ⑦-9 건물 주변 흔적 1묶음: 떨어진 벽돌·벽 조각(Kit12) 배치 → Workspace.Town2_Props.WallRubble12
--   _G.WR12 = nil            아직 더미가 없는 건물만 더 놓음 (이미 놓인 건물은 그대로 둠 — 속성 Site 로 구분)
--   _G.WR12 = { REDO = "시청 CityHall" } (또는 이름 목록) 그 건물만 지우고 다시   /   { UNDO = true } 모두 지우기
--   난수는 건물마다 따로 (이름으로 씨앗) → 건물을 더해도 다른 건물 자리는 안 바뀜. 시험 2곳(test)은 확인받은 옛 순서 그대로 같은 난수를 이어 씀.
-- 원리: 건물 둘레를 걸으며 바깥→벽으로 레이를 쏴, 조각 폭만큼 벽이 이어진 자리(문·창 아닌 곳)만 고름.
--   바로 위 2층 벽의 텍스처를 보고 색을 고름(빨간 벽돌 / 회백색 벽돌 / 크림 미장) → 위에서 떨어진 것처럼 보임.
-- 조각 축: 지역 +Z = 벽 쪽, −Z = 바깥. 원점 = 벽 면·바닥 (off 는 INFO, Blender 에서 잰 것).
local cfg = _G.WR12 or {}
local WS, SS = workspace, game:GetService("ServerStorage")
local PROPS = WS.Town2_Props
local ROOT = PROPS:FindFirstChild("WallRubble12")
if cfg.UNDO then if ROOT then ROOT:Destroy() end return "지움" end
local KIT = SS.Assets.Kit12
local INFO = game:GetService("HttpService"):JSONDecode(KIT:GetAttribute("Info"))
if not ROOT then ROOT = Instance.new("Folder"); ROOT.Name = "WallRubble12"; ROOT.Parent = PROPS end
local TESTRNG = Random.new(20261213)
local RNG = TESTRNG

-- 건물: 묶음 이름 → 걸을 변 { 시작, 끝, 바깥 방향 }, 레이 시작 거리, 2층 높이
local B = WS.Town2_Buildings
local V = Vector3.new
local SITES = {
	{ key = "상가 4채 S1~S4", test = true, y = 0.75, up = 26,
		sides = { { V(101, 0, -1250), V(351, 0, -1250), V(0, 0, 1) }, { V(366, 0, -1268), V(366, 0, -1324), V(1, 0, 0) }, { V(86, 0, -1268), V(86, 0, -1324), V(-1, 0, 0) } } },
	{ key = "길모퉁이 카페", test = true, y = 0.75, up = 22, plaster = true,
		sides = { { V(686, 0, -1244), V(776, 0, -1244), V(0, 0, 1) }, { V(668, 0, -1268), V(668, 0, -1352), V(-1, 0, 0) } } },
	-- 벽돌 벽인 나머지 건물. walls = 벽으로 볼 메시 이름(문·셔터·기둥은 빼야 열린 자리가 구멍으로 잡힘), 변마다 4번째 값 = 바닥 높이(기단 위), 5번째 = 색 볼 높이
	{ key = "BK 건물", y = 0.75, up = 24, walls = { "gwall", "uwall" }, tint = 0.82,
		sides = { { V(-344, 0, -1246), V(-190, 0, -1246), V(0, 0, 1) }, { V(-344, 0, -1360), V(-190, 0, -1360), V(0, 0, -1) }, { V(-182, 0, -1344), V(-182, 0, -1254), V(1, 0, 0) }, { V(-352, 0, -1344), V(-352, 0, -1254), V(-1, 0, 0) },
			{ V(-336, 0, -1254), V(-198, 0, -1254), V(0, 0, 1), 4.45 }, { V(-336, 0, -1342), V(-198, 0, -1342), V(0, 0, -1), 4.45 }, { V(-190, 0, -1332), V(-190, 0, -1262), V(1, 0, 0), 4.45 }, { V(-344, 0, -1332), V(-344, 0, -1262), V(-1, 0, 0), 4.45 } } },
	{ key = "PS 건물", y = 0.75, up = 24, walls = { "gwall", "uwall" },
		sides = { { V(78, 0, -866), V(236, 0, -866), V(0, 0, 1) }, { V(78, 0, -956), V(236, 0, -956), V(0, 0, -1) }, { V(243, 0, -949), V(243, 0, -873), V(1, 0, 0) }, { V(71, 0, -949), V(71, 0, -873), V(-1, 0, 0) } } },
	{ key = "CC 건물", y = 24.75, up = 36, walls = { "stone" }, tint = 0.82,
		sides = { { V(-813, 0, -1626), V(-723, 0, -1626), V(0, 0, 1) }, { V(-813, 0, -1726), V(-723, 0, -1726), V(0, 0, -1) }, { V(-716, 0, -1719), V(-716, 0, -1633), V(1, 0, 0) }, { V(-820, 0, -1719), V(-820, 0, -1633), V(-1, 0, 0) },
			{ V(-736, 0, -1712), V(-736, 0, -1648), V(1, 0, 0), 44.65, 58 }, { V(-800, 0, -1712), V(-800, 0, -1648), V(-1, 0, 0), 44.65, 58 }, { V(-796, 0, -1644), V(-742, 0, -1644), V(0, 0, 1), 44.65, 58 } } },
	{ key = "시청 CityHall", y = 24.75, up = 40, walls = { "POD", "GF" }, tint = 0.82,
		sides = { { V(134, 0, -1602), V(316, 0, -1602), V(0, 0, 1) }, { V(134, 0, -1736), V(316, 0, -1736), V(0, 0, -1) }, { V(323, 0, -1728), V(323, 0, -1609), V(1, 0, 0) }, { V(127, 0, -1728), V(127, 0, -1609), V(-1, 0, 0) },
			{ V(142, 0, -1609), V(308, 0, -1609), V(0, 0, 1), 30.45 }, { V(142, 0, -1720), V(308, 0, -1720), V(0, 0, -1), 30.45 }, { V(316, 0, -1711), V(316, 0, -1617), V(1, 0, 0), 30.45 }, { V(134, 0, -1711), V(134, 0, -1617), V(-1, 0, 0), 30.45 } } },
	{ key = "소방서", y = 0.75, up = 30, walls = { "gwall", "uwall", "twall" }, proxy = true, hs = { .9, 1.5, 2.4 }, -- 메시 충돌이 전부 상자라 정밀 사본을 잠깐 만들어 잼
		sides = { { V(530, 0, -1253), V(632, 0, -1253), V(0, 0, 1) }, { V(530, 0, -1361), V(632, 0, -1361), V(0, 0, -1) }, { V(639, 0, -1354), V(639, 0, -1260), V(1, 0, 0) }, { V(523, 0, -1354), V(523, 0, -1260), V(-1, 0, 0) } } },
	-- 안 놓은 건물(콘크리트·미장·패널): HT·BT·백화점·병원·사무실·마트·ShopStrip·PG·차고지·묘지
}
local COLOR = { ["80424110625872"] = "Red", ["114822083170396"] = "White", ["95776726891400"] = "White", City_RedBricks = "Red" }

-- 검사 동안만 CanQuery 를 켜는 소품 (끝나면 되돌림)
local turned = {}
local function queryOn(center, r)
	for _, f in ipairs(PROPS:GetChildren()) do
		if f ~= ROOT then
			for _, p in ipairs(f:GetDescendants()) do
				if p:IsA("BasePart") and not p.CanQuery and (p.Position - center).Magnitude < r then p.CanQuery = true; table.insert(turned, p) end
			end
		end
	end
end

local stat, report = {}, {}
local function add(k) stat[k] = (stat[k] or 0) + 1 end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
local gp = RaycastParams.new(); gp.FilterType = Enum.RaycastFilterType.Exclude; gp.FilterDescendantsInstances = { ROOT }

-- 무게 (많이 나올수록 여러 번)
local HEAP = { Red = { "WR_Heap_L", "WR_Heap_L", "WR_Heap_M", "WR_Heap_M", "WR_Heap_M", "WR_Heap_S", "WR_Heap_S", "WR_Slab", "WR_Slab" },
	Plas = { "WR_Plas_L", "WR_Plas_L", "WR_Plas_M", "WR_Plas_M", "WR_Plas_S" } }
local SCAT = { Red = { "WR_Scat_A", "WR_Scat_B", "WR_Scat_B" }, Plas = { "WR_Plas_S" } }
HEAP.White, SCAT.White = HEAP.Red, SCAT.Red

local rects = {} -- 놓은 조각의 바닥 네모 (x0, x1, z0, z1, 높이)
local cur -- 지금 놓는 건물
local function rectOf(m)
	local c, z, p = m.CFrame, m.Size, m.Position
	local k = m:GetAttribute("Site"); local e = (k == "길모퉁이 카페" or k == "상가 4채 S1~S4") and .15 or -.05 -- 새 건물은 서로 안 닿게
	local ex = (math.abs(c.RightVector.X) * z.X + math.abs(c.LookVector.X) * z.Z) / 2 - e
	local ez = (math.abs(c.RightVector.Z) * z.X + math.abs(c.LookVector.Z) * z.Z) / 2 - e
	return { p.X - ex, p.X + ex, p.Z - ez, p.Z + ez, p.Y }
end
local done0 = {} -- 이미 놓인 건물
for _, m in ipairs(ROOT:GetChildren()) do
	local k = m:GetAttribute("Site")
	if not k then k = m.Position.X > 500 and "길모퉁이 카페" or "상가 4채 S1~S4"; m:SetAttribute("Site", k) end -- 시험 때 것
	if k == cfg.REDO or type(cfg.REDO) == "table" and table.find(cfg.REDO, k) then m:Destroy() else
		done0[k] = true
		if not m.Name:find("_Dust") then table.insert(rects, rectOf(m)) end
	end
end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
op.FilterDescendantsInstances = { ROOT, WS.Terrain, WS.Town2_Blockout }
local function put(name, color, pos, out, yaw, k)
	local base = CFrame.lookAt(pos, pos + out) * CFrame.Angles(0, yaw or 0, 0)
	local made = {}
	for _, suf in ipairs({ "", "_Dust" }) do
		local src = KIT:FindFirstChild(name .. (suf == "" and ("_" .. color) or suf))
		local i = INFO[name .. suf]
		local m = src:Clone(); m.Size = src.Size * k
		m.CFrame = base * CFrame.new(i.off[1] * k, i.off[2] * k + (suf == "" and 0 or .03 + #rects % 7 * .002), i.off[3] * k) * CFrame.Angles(0, math.pi, 0)
		m:SetAttribute("Site", cur.key)
		local sa = cur.tint and m:FindFirstChildWhichIsA("SurfaceAppearance"); if sa then local q = sa.Color; sa.Color = Color3.new(q.R * cur.tint, q.G * cur.tint, q.B * cur.tint) end
		m.Parent = ROOT -- 메시 자체는 벽 쪽이 지역 −Z 로 들어옴 (EditableMesh 로 확인)
		table.insert(made, m)
	end
	local c, z = made[1].CFrame, made[1].Size
	local R = rectOf(made[1])
	local why
	for _, q in ipairs(rects) do if R[1] < q[2] and R[2] > q[1] and R[3] < q[4] and R[4] > q[3] and math.abs(R[5] - q[5]) < 4 then why = "서로" end end
	if not why then
		made[1].CanQuery = true
		local keep = made[1].CFrame; if not cur.test then made[1].CFrame = keep + V(0, .32, 0) end -- 밟고 선 바닥(기단 윗면)은 겹침으로 안 침
		for _, q in ipairs(WS:GetPartsInPart(made[1], op)) do if q.Transparency < 1 or q.CanCollide then why = q.Name; break end end
		made[1].CFrame = keep; made[1].CanQuery = false
	end
	if not why then
		for _, g in ipairs({ { -.4, -.1 }, { .4, -.1 }, { -.4, -.45 }, { .4, -.45 }, { 0, -.45 } }) do -- 바닥이 평평한지
			local w = (c * CFrame.new(g[1] * z.X, 0, -g[2] * z.Z)).Position
			local r = WS:Raycast(V(w.X, pos.Y + 6, w.Z), V(0, -12, 0), gp)
			if not r then why = "바닥 없음" elseif math.abs(r.Position.Y - .03 - pos.Y) > .1 then why = "높이 다름 " .. r.Instance.Name end
		end
	end
	if not why and not cur.test then -- 지형 잔디(파트 아님, 바닥판 위로 자람) 자리는 건너뜀
		local tp = RaycastParams.new(); tp.FilterType = Enum.RaycastFilterType.Include; tp.FilterDescendantsInstances = { WS.Terrain }
		for gx = -.6, .6, .3 do for gz = -.6, .6, .3 do
			local w = (c * CFrame.new(gx * z.X, 0, gz * z.Z)).Position
			local r = WS:Raycast(V(w.X, pos.Y + 1, w.Z), V(0, -2.5, 0), tp)
			if r and (r.Material == Enum.Material.Grass or r.Material == Enum.Material.LeafyGrass) then why = "지형 풀" end
		end end
	end
	if why then
		for _, m in ipairs(made) do m:Destroy() end
		add("버림 " .. why); return false
	end
	table.insert(rects, R); add(name .. "_" .. color); return true
end

for _, s in ipairs(SITES) do
	if not done0[s.key] then
		cur = s; stat = {}; local n0 = #rects
		RNG = s.test and TESTRNG or nil
		if not RNG then local h = 20261213; for _, ch in ipairs({ s.key:byte(1, -1) }) do h = (h * 31 + ch) % 2147483647 end RNG = Random.new(h) end
		local b = B[s.key]; rp.FilterDescendantsInstances = { b }
		local tmp
		if s.walls then
			local inc = {}
			if s.proxy then tmp = Instance.new("Folder"); tmp.Name = "WR12_tmp"; tmp.Parent = WS end
			for _, p in ipairs(b:GetDescendants()) do
				if p:IsA("MeshPart") and p.Transparency < 1 then
					local q = p
					if tmp and not (p.Name:find("Ivy") or p.Name:find("Moss") or p.Name:find("roof")) then
						q = game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(p.MeshId), { CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition })
						q.Name, q.Size, q.CFrame, q.Anchored, q.Transparency, q.MaterialVariant, q.CanCollide = p.Name, p.Size, p.CFrame, true, .9, p.MaterialVariant, false
						q.Parent = tmp
					end
					for _, w in ipairs(s.walls) do if p.Name:find("_" .. w, 1, true) then table.insert(inc, q) end end
				end
			end
			rp.FilterDescendantsInstances = inc
		end
		for _, sd in ipairs(s.sides) do
			local Y = sd[4] or s.y
			local dir = (sd[2] - sd[1]).Unit; local len = (sd[2] - sd[1]).Magnitude; local out = sd[3]
			queryOn((sd[1] + sd[2]) / 2, len / 2 + 25)
			local sx = CFrame.lookAt(V(0, 0, 0), out).RightVector:Dot(dir) -- 조각 지역 X 가 걷는 방향과 같은지(+1/−1)
			local function wall(t, y)
				local r = WS:Raycast(sd[1] + dir * t + V(0, y, 0), -out * 30, rp); return r and r.Distance, r and r.Instance
			end
			local function near(t) -- 바닥 가까이 가장 튀어나온 면 (걸레받이·벽 밑단)
				local m
				for _, h in ipairs(s.hs or { .15, .5, 1, 1.8 }) do local d = wall(t, Y + h); if not d then return nil end; m = math.min(m or d, d) end
				return m
			end
			local function colorAt(t)
				if s.plaster then return "Plas" end
				for _, dy in ipairs({ 0, 3, -3, 8 }) do -- 창문·띠에 맞으면 옆·위를 다시
					for _, dt in ipairs({ 0, 4, -4, 8 }) do
						local _, p = wall(t + dt, (sd[5] or s.up) + dy); local sa = p and p:FindFirstChildWhichIsA("SurfaceAppearance")
						local c = p and COLOR[sa and sa.ColorMap:match("%d+") or p.MaterialVariant]; if c then return c end
					end
				end
				return s.test and "Red" or nil -- 새 건물은 벽돌이 아니면 안 놓음
			end
			-- 무너진 구간(더미가 이어짐)과 멀쩡한 구간을 번갈아
			local t = RNG:NextNumber(1, 10)
			while t < len - 4 do
				local stop = t + RNG:NextNumber(10, 34)
				while t < math.min(stop, len - 4) do
					local c, done = colorAt(t + 4), false
					if not c then add("벽돌 벽 아님") end
					for _ = 1, c and 5 or 0 do
						local name = HEAP[c][RNG:NextInteger(1, #HEAP[c])]
						local k = RNG:NextNumber(1.12, 1.3)
						local i = INFO[name]
						local a0, a1 = sx * i.off[1] * k - i.size[1] * k / 2, sx * i.off[1] * k + i.size[1] * k / 2
						local mid = t - a0 -- 조각 왼 끝이 t 에 오게
						local lo, hi = 1e9, -1e9
						local w = s.test and .8 or 1.1 -- 새 건물은 문 옆을 조금 더 띄움
						local from = s.test and mid + a0 * w or mid + (a0 + a1) / 2 - (a1 - a0) * w / 2
						for q = 0, 8 do local d = near(from + (a1 - a0) * w * q / 8); if d then lo = math.min(lo, d); hi = math.max(hi, d) else hi = 1e9 end end
						if hi < 1e8 and hi - lo < .35 then
							local p = sd[1] + dir * mid - out * (lo - .08); p = V(p.X, Y - .03, p.Z)
							if put(name, c, p, out, 0, k) then
								done = true; t = mid + a1 + RNG:NextNumber(-.2, .8)
								for _ = 1, RNG:NextInteger(0, 2) do -- 바깥으로 굴러간 조각
									local n2 = SCAT[c][RNG:NextInteger(1, #SCAT[c])]
									local along, far, yaw, k2 = RNG:NextNumber(-5, 5), RNG:NextNumber(i.size[3] * k, i.size[3] * k + 4), RNG:NextNumber(-.6, .6), RNG:NextNumber(1.05, 1.25)
									local ok = true
									if not s.test then for _, g in ipairs({ -3, 0, 3 }) do local d = near(mid + along + g); if not d or math.abs(d - lo) > 1.5 then ok = false end end end -- 문 앞은 비움
									if ok then put(n2, c, p + dir * along + out * far, out, yaw, k2) end
								end
								break
							end
						else add("벽 안 이어짐") end
					end
					if not done then t += 2 end
				end
				t += RNG:NextNumber(5, 18)
			end
			task.wait()
		end
		if tmp then tmp:Destroy() end
		local o = {}
		for k, v in pairs(stat) do table.insert(o, k .. " " .. v) end
		table.sort(o); table.insert(report, s.key .. " → " .. (#rects - n0) .. " | " .. table.concat(o, ", "))
	end
end
for _, p in ipairs(turned) do p.CanQuery = false end
return "더미 " .. #rects .. "\n" .. table.concat(report, "\n")
