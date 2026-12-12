-- Town2 ⑦-9 건물 주변 흔적 1묶음: 떨어진 벽돌·벽 조각(Kit12) 배치 → Workspace.Town2_Props.WallRubble12
--   _G.WR12 = nil            시험 건물만 (TEST)
--   _G.WR12 = { ALL = true } 전체 건물   /   _G.WR12 = { UNDO = true } 되돌리기
-- 원리: 건물 둘레를 걸으며 바깥→벽으로 레이를 쏴, 조각 폭만큼 벽이 이어진 자리(문·창 아닌 곳)만 고름.
--   바로 위 2층 벽의 텍스처를 보고 색을 고름(빨간 벽돌 / 회백색 벽돌 / 크림 미장) → 위에서 떨어진 것처럼 보임.
-- 조각 축: 지역 +Z = 벽 쪽, −Z = 바깥. 원점 = 벽 면·바닥 (off 는 INFO, Blender 에서 잰 것).
local cfg = _G.WR12 or {}
local WS, SS = workspace, game:GetService("ServerStorage")
local PROPS = WS.Town2_Props
local old = PROPS:FindFirstChild("WallRubble12"); if old then old:Destroy() end
if cfg.UNDO then return "지움" end
local KIT = SS.Assets.Kit12
local INFO = game:GetService("HttpService"):JSONDecode(KIT:GetAttribute("Info"))
local ROOT = Instance.new("Folder"); ROOT.Name = "WallRubble12"; ROOT.Parent = PROPS
local RNG = Random.new(cfg.SEED or 20261213)

-- 건물: 묶음 이름 → 걸을 변 { 시작, 끝, 바깥 방향 }, 레이 시작 거리, 2층 높이
local B = WS.Town2_Buildings
local V = Vector3.new
local SITES = {
	{ key = "상가 4채 S1~S4", test = true, y = 0.75, up = 26,
		sides = { { V(101, 0, -1250), V(351, 0, -1250), V(0, 0, 1) }, { V(366, 0, -1268), V(366, 0, -1324), V(1, 0, 0) }, { V(86, 0, -1268), V(86, 0, -1324), V(-1, 0, 0) } } },
	{ key = "길모퉁이 카페", test = true, y = 0.75, up = 22, plaster = true,
		sides = { { V(686, 0, -1244), V(776, 0, -1244), V(0, 0, 1) }, { V(668, 0, -1268), V(668, 0, -1352), V(-1, 0, 0) } } },
}
local COLOR = { ["80424110625872"] = "Red", ["114822083170396"] = "White" }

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

local stat = {}
local function add(k) stat[k] = (stat[k] or 0) + 1 end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
local gp = RaycastParams.new(); gp.FilterType = Enum.RaycastFilterType.Exclude; gp.FilterDescendantsInstances = { ROOT }

-- 무게 (많이 나올수록 여러 번)
local HEAP = { Red = { "WR_Heap_L", "WR_Heap_L", "WR_Heap_M", "WR_Heap_M", "WR_Heap_M", "WR_Heap_S", "WR_Heap_S", "WR_Slab", "WR_Slab" },
	Plas = { "WR_Plas_L", "WR_Plas_L", "WR_Plas_M", "WR_Plas_M", "WR_Plas_S" } }
local SCAT = { Red = { "WR_Scat_A", "WR_Scat_B", "WR_Scat_B" }, Plas = { "WR_Plas_S" } }
HEAP.White, SCAT.White = HEAP.Red, SCAT.Red

local rects = {} -- 놓은 조각의 바닥 네모 (x0, x1, z0, z1)
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
op.FilterDescendantsInstances = { ROOT, WS.Terrain, WS.Town2_Blockout }
local function put(name, color, pos, out, yaw, k)
	local base = CFrame.lookAt(pos, pos + out) * CFrame.Angles(0, yaw or 0, 0)
	local made = {}
	for _, suf in ipairs({ "", "_Dust" }) do
		local src = KIT:FindFirstChild(name .. (suf == "" and ("_" .. color) or suf))
		local i = INFO[name .. suf]
		local m = src:Clone(); m.Size = src.Size * k
		m.CFrame = base * CFrame.new(i.off[1] * k, i.off[2] * k + (suf == "" and 0 or .03 + #rects % 7 * .002), i.off[3] * k) * CFrame.Angles(0, math.pi, 0); m.Parent = ROOT -- 메시 자체는 벽 쪽이 지역 −Z 로 들어옴 (EditableMesh 로 확인)
		table.insert(made, m)
	end
	local c, z, p = made[1].CFrame, made[1].Size, made[1].Position
	local ex = (math.abs(c.RightVector.X) * z.X + math.abs(c.LookVector.X) * z.Z) / 2 - .15
	local ez = (math.abs(c.RightVector.Z) * z.X + math.abs(c.LookVector.Z) * z.Z) / 2 - .15
	local R = { p.X - ex, p.X + ex, p.Z - ez, p.Z + ez }
	local why
	for _, q in ipairs(rects) do if R[1] < q[2] and R[2] > q[1] and R[3] < q[4] and R[4] > q[3] then why = "서로" end end
	if not why then
		made[1].CanQuery = true
		for _, q in ipairs(WS:GetPartsInPart(made[1], op)) do if q.Transparency < 1 or q.CanCollide then why = q.Name; break end end
		made[1].CanQuery = false
	end
	if not why then
		for _, g in ipairs({ { -.4, -.1 }, { .4, -.1 }, { -.4, -.45 }, { .4, -.45 }, { 0, -.45 } }) do -- 바닥이 평평한지
			local w = (c * CFrame.new(g[1] * z.X, 0, -g[2] * z.Z)).Position
			local r = WS:Raycast(V(w.X, pos.Y + 6, w.Z), V(0, -12, 0), gp)
			if not r then why = "바닥 없음" elseif math.abs(r.Position.Y - .03 - pos.Y) > .1 then why = "높이 다름 " .. r.Instance.Name end
		end
	end
	if why then
		for _, m in ipairs(made) do m:Destroy() end
		add("버림 " .. why); return false
	end
	table.insert(rects, R); add(name .. "_" .. color); return true
end

for _, s in ipairs(SITES) do
	if s.test or cfg.ALL then
		local b = B[s.key]; rp.FilterDescendantsInstances = { b }
		for _, sd in ipairs(s.sides) do
			local dir = (sd[2] - sd[1]).Unit; local len = (sd[2] - sd[1]).Magnitude; local out = sd[3]
			queryOn((sd[1] + sd[2]) / 2, len / 2 + 25)
			local sx = CFrame.lookAt(V(0, 0, 0), out).RightVector:Dot(dir) -- 조각 지역 X 가 걷는 방향과 같은지(+1/−1)
			local function wall(t, y)
				local r = WS:Raycast(sd[1] + dir * t + V(0, y, 0), -out * 30, rp); return r and r.Distance, r and r.Instance
			end
			local function near(t) -- 바닥 가까이 가장 튀어나온 면 (걸레받이·벽 밑단)
				local m
				for _, h in ipairs({ .15, .5, 1, 1.8 }) do local d = wall(t, s.y + h); if not d then return nil end; m = math.min(m or d, d) end
				return m
			end
			local function colorAt(t)
				if s.plaster then return "Plas" end
				for _, dy in ipairs({ 0, 3, -3, 8 }) do -- 창문·띠에 맞으면 옆·위를 다시
					for _, dt in ipairs({ 0, 4, -4, 8 }) do
						local _, p = wall(t + dt, s.up + dy); local sa = p and p:FindFirstChildWhichIsA("SurfaceAppearance")
						local c = sa and COLOR[sa.ColorMap:match("%d+")]; if c then return c end
					end
				end
				return "Red"
			end
			-- 무너진 구간(더미가 이어짐)과 멀쩡한 구간을 번갈아
			local t = RNG:NextNumber(1, 10)
			while t < len - 4 do
				local stop = t + RNG:NextNumber(10, 34)
				while t < math.min(stop, len - 4) do
					local c, done = colorAt(t + 4), false
					for _ = 1, 5 do
						local name = HEAP[c][RNG:NextInteger(1, #HEAP[c])]
						local k = RNG:NextNumber(1.12, 1.3)
						local i = INFO[name]
						local a0, a1 = sx * i.off[1] * k - i.size[1] * k / 2, sx * i.off[1] * k + i.size[1] * k / 2
						local mid = t - a0 -- 조각 왼 끝이 t 에 오게
						local lo, hi = 1e9, -1e9
						for q = 0, 8 do local d = near(mid + a0 * .8 + (a1 - a0) * .8 * q / 8); if d then lo = math.min(lo, d); hi = math.max(hi, d) else hi = 1e9 end end
						if hi < 1e8 and hi - lo < .35 then
							local p = sd[1] + dir * mid - out * (lo - .08); p = V(p.X, s.y - .03, p.Z)
							if put(name, c, p, out, 0, k) then
								done = true; t = mid + a1 + RNG:NextNumber(-.2, .8)
								for _ = 1, RNG:NextInteger(0, 2) do -- 바깥으로 굴러간 조각
									local n2 = SCAT[c][RNG:NextInteger(1, #SCAT[c])]
									put(n2, c, p + dir * RNG:NextNumber(-5, 5) + out * RNG:NextNumber(i.size[3] * k, i.size[3] * k + 4), out, RNG:NextNumber(-.6, .6), RNG:NextNumber(1.05, 1.25))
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
	end
end
for _, p in ipairs(turned) do p.CanQuery = false end
local o = {}
for k, v in pairs(stat) do table.insert(o, k .. " " .. v) end
table.sort(o)
return "더미 " .. #rects .. " | " .. table.concat(o, ", ")
