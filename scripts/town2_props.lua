-- Town2 ⑥ 잔해·소품 (docs/zones/Town_이어서할일.md 0-19). execute_luau 에 그대로.
-- 다시 실행하면 Workspace.Town2_Props 를 지우고 새로 만든다. 결과는 숫자·실패만 돌려줌.
-- 폴더: Props(오벨리스크·약국·텐트·구급차·쉼터·주차장) / WreckSlots(폐차 자리 상자, Blender 폐차로 바꿀 것) / Debris(잔해 띠)
local WS, SS = workspace, game:GetService("ServerStorage")
local RNG = Random.new(6206)
local old = WS:FindFirstChild("Town2_Props"); if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "Town2_Props"; root.Parent = WS
local function folder(n) local f = Instance.new("Folder"); f.Name = n; f.Parent = root; return f end
local FP, FW, FD = folder("Props"), folder("WreckSlots"), folder("Debris")
local BAND = WS.Town2_Blockout["잔해띠"]
local cnt, fails = {}, {}
local function add(k) cnt[k] = (cnt[k] or 0) + 1 end

local function find(parent, name) -- 이름으로 첫 모델
	for _, d in ipairs(parent:GetDescendants()) do if d.Name == name and d:IsA("Model") then return d end end
end
local function ray(x, z, top, excl)
	local p = RaycastParams.new(); p.FilterType = Enum.RaycastFilterType.Exclude
	p.FilterDescendantsInstances = excl or { root }
	local r = WS:Raycast(Vector3.new(x, top, z), Vector3.new(0, -80, 0), p)
	return r and r.Position.Y
end
local function bottomY(m)
	local mn = 1e9
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local c, s = p.CFrame, p.Size
			local hh = 0.5 * (math.abs(c.RightVector.Y) * s.X + math.abs(c.UpVector.Y) * s.Y + math.abs(c.LookVector.Y) * s.Z)
			mn = math.min(mn, c.Y - hh)
		end
	end
	return mn
end
-- 모델을 y축으로 ry 도 더 돌리고, 가로 중심 (x, z), 밑면 = gy - sink
local function place(m, x, z, ry, gy, sink)
	if ry ~= 0 then m:PivotTo(CFrame.Angles(0, math.rad(ry), 0) * m:GetPivot()) end
	local cf = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + Vector3.new(x - cf.X, gy - (sink or 0) - bottomY(m), z - cf.Z))
end
local function cloneTo(src, parent, name)
	if not src then table.insert(fails, "원본 없음 " .. tostring(name)); return end
	local c = src:Clone(); if name then c.Name = name end
	c:SetAttribute("OrigName", src:GetFullName()); c.Parent = parent; return c
end

-- 1) 오벨리스크 → 테라스 광장 가운데 (0, −1611). 받침·기둥·쓰러진 꼭대기 상대 위치 그대로
do
	local R = WS.CityRoadNetwork.Roundabout
	local m = Instance.new("Model"); m.Name = "Obelisk"
	for _, n in ipairs({ "MonumentBase", "Obelisk", "ObeliskTop" }) do
		local p = R:FindFirstChild(n)
		if p then p:Clone().Parent = m else table.insert(fails, "오벨리스크 " .. n) end
	end
	local base = m:FindFirstChild("MonumentBase")
	local gy = ray(0, -1611, 60)
	if base and gy then
		local b = base.Position.Y - base.Size.Y / 2
		m:PivotTo(m:GetPivot() + Vector3.new(0, gy - b, -1611))
		m.Parent = FP; add("오벨리스크")
	end
end

-- 2) 약국·의료 텐트 → 병원 서쪽 L1 빈 땅 (CC 띠와 병원 띠 사이), 구급차 2 → 병원 정문(남쪽) 앞 띠
local function prop(src, x, z, ry, sink, name)
	local c = cloneTo(src, FP, name); if not c then return end
	local gy = ray(x, z, 60)
	if not gy then table.insert(fails, "땅 없음 " .. c.Name); c:Destroy(); return end
	place(c, x, z, ry, gy, sink); add(c.Name)
end
prop(WS.Pharmacy, -560, -1605, 0, 0)
prop(WS.MedTent, -600, -1708, 0, 0)
prop(WS.HospitalFront:FindFirstChild("Ambulance2_Open"), -250, -1583, 0, 0)
prop(WS.HospitalFront:FindFirstChild("Ambulance2_Crashed"), -385, -1584, 0, 0)

-- 3) 버스 쉼터 2 → 큰길 보도 (남쪽 보도는 길이 −z 쪽 = 원본 ry 0, 북쪽 보도는 ry 180 원본). 버스 정류장은 ShopStrip 복제에 이미 있음
do
	local sh = {}
	for _, m in ipairs(WS.PlazaDressing.Street:GetChildren()) do if m.Name == "BusShelter" then table.insert(sh, m) end end
	table.sort(sh, function(a, b) return a:GetPivot().Z > b:GetPivot().Z end) -- [1] = ry 0 (z +46), [2] = ry 180
	if sh[1] then prop(sh[1], -230, -1122, 0, 0, "BusShelter_S") end
	if sh[2] then prop(sh[2], -150, -1198, 0, 0, "BusShelter_N") end
end

-- 4) 주차장 꾸밈 2 → L2 길 북쪽 (z −2120..−2175). 원본 바닥 판(CityRoadNetwork.Lots.Lot_xxx)도 같이 옮김
--    상가 키트 풀(Foliage_GrassClump·Bush) → 맵 것(GrassTuft·WeedBush) (0-3 규칙). 차는 Blender 폐차로 바꿀 것 → WreckSwap 속성
do
	local PP = SS:FindFirstChild("PlazaProps")
	local swap = { Foliage_GrassClump = "GrassTuft", Bush = "WeedBush" }
	for _, L in ipairs({ { "Lot_087", 70 }, { "Lot_037", 420 } }) do
		local src = WS.LotDressing:FindFirstChild(L[1])
		local lot = cloneTo(src, FP, "Lot_" .. L[1]:sub(5))
		if lot then
			local mn, mx = Vector3.new(1e9, 1e9, 1e9), Vector3.new(-1e9, -1e9, -1e9)
			for _, d in ipairs(src:GetDescendants()) do if d:IsA("BasePart") then mn = mn:Min(d.Position); mx = mx:Max(d.Position) end end
			local off = Vector3.new(L[2] - mn.X, 104.6 - 0.5, -2120 - mx.Z)
			local m = Instance.new("Model"); m.Name = lot.Name
			for _, c in ipairs(lot:GetChildren()) do c.Parent = m end
			lot:Destroy(); m.Parent = FP; m:SetAttribute("OrigName", src:GetFullName())
			local pad = WS.CityRoadNetwork:FindFirstChild("Lots") and WS.CityRoadNetwork.Lots:FindFirstChild(L[1])
			if pad then pad:Clone().Parent = m else table.insert(fails, "주차장 바닥 " .. L[1]) end
			for _, d in ipairs(m:GetDescendants()) do
				if d:IsA("BasePart") and d.Parent == m then d.CFrame = d.CFrame + off end
				if d:IsA("Model") and d.Parent == m then d:PivotTo(d:GetPivot() + off) end
			end
			for _, c in ipairs(m:GetChildren()) do
				local to = swap[c.Name]
				if to and PP and PP:FindFirstChild(to) then
					local n = PP[to]:Clone(); local pv = c:GetPivot()
					n:PivotTo(CFrame.new(pv.Position) * CFrame.Angles(0, RNG:NextNumber(0, 2 * math.pi), 0))
					local by = bottomY(n); n:PivotTo(n:GetPivot() + Vector3.new(0, 104.6 - 0.1 - by, 0))
					n.Parent = m; c:Destroy(); add("풀 바꿈")
				elseif c.Name:match("^Car_") then c:SetAttribute("WreckSwap", true); add("주차장 차")
				end
			end
			add("주차장")
		end
	end
end
task.wait()

-- 5) 폐차 자리 상자 (34 중 셋째마다 비움 → 중간 밀도 23). Blender 폐차 키트가 오면 이 상자 자리에 바꿔 놓음
local SLOTS = {
	{-830,-802,-1146,-1160,"큰길"},{-600,-572,-1132,-1146,"큰길"},{-370,-342,-1160,-1174,"큰길"},{320,348,-1174,-1188,"큰길"},{550,578,-1146,-1160,"큰길"},
	{-402,-374,-1421,-1435,"북쪽 길"},{-172,-144,-1437,-1451,"북쪽 길"},{58,86,-1421,-1435,"북쪽 길"},{288,316,-1437,-1451,"북쪽 길"},{518,546,-1421,-1435,"북쪽 길"},{748,776,-1437,-1451,"북쪽 길"},
	{-1,13,-910,-938,"대로"},{-439,-425,-1306,-1334,"서쪽 길"},{-455,-441,-846,-874,"서쪽 길"},{441,455,-910,-938,"동쪽 길"},
	{-400,-372,-1521,-1535,"L1 앞길"},{-170,-142,-1537,-1551,"L1 앞길"},{60,88,-1521,-1535,"L1 앞길"},{290,318,-1537,-1551,"L1 앞길"},{520,548,-1521,-1535,"L1 앞길"},{750,778,-1537,-1551,"L1 앞길"},
	{30,58,-2065,-2079,"L2 길"},{260,288,-2081,-2095,"L2 길"},{490,518,-2065,-2079,"L2 길"},{720,748,-2081,-2095,"L2 길"},
	{842.5,856.5,-1998,-2026,"고가 접속로"},{847.5,859.5,-1301,-1329,"동쪽 고가"},{828.5,840.5,-1591,-1619,"동쪽 고가"},{847.5,859.5,-1881,-1909,"동쪽 고가"},
	{396,424,-1140.5,-1152.5,"큰길 고가"},{686,714,-1516.5,-1528.5,"L1 고가"},{396,424,-1535.5,-1547.5,"L1 고가"},{106,134,-1516.5,-1528.5,"L1 고가"},{-184,-156,-1535.5,-1547.5,"L1 고가"},
}
local LV = { ["큰길"]=0.5, ["북쪽 길"]=0.5, ["대로"]=0.5, ["서쪽 길"]=0.5, ["동쪽 길"]=0.5, ["L1 앞길"]=24.5, ["L2 길"]=104.5, ["고가 접속로"]=104.5 }
for i, s in ipairs(SLOTS) do
	if i % 3 ~= 0 then
		local x, z = (s[1] + s[2]) / 2, (s[3] + s[4]) / 2
		local top = (LV[s[5]] or 110) + 25
		local gy = ray(x, z, top)
		if gy then
			local p = Instance.new("Part"); p.Name = "폐차자리_" .. i; p.Anchored = true
			p.Size = Vector3.new(math.abs(s[2] - s[1]), 7, math.abs(s[4] - s[3]))
			p.CFrame = CFrame.new(x, gy + 3.5, z); p.Color = Color3.fromRGB(150, 80, 45); p.Transparency = 0.45
			p.Material = Enum.Material.SmoothPlastic; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
			p:SetAttribute("WreckSlot", s[5]); p.Parent = FW; add("폐차 자리")
		else table.insert(fails, "폐차 자리 땅 없음 " .. i) end
	end
end
task.wait()

-- 6) 잔해 띠: 맵 것(잔해 더미·쓰레기 더미·잡초 덤불)을 띠 가장자리 따라 무리로. 기획 건물 띠는 건물 지을 때까지 비움
local SKIP = { "경찰서", "주차 빌딩", "물류 창고", "빌라", "철탑" }
local SRC = {
	{ find(WS.CityHall, "Debris_RubblePile"), 0.42, 0.35, "잔해" },
	{ find(WS.CityRoadNetwork, "Debris_TrashPile"), 0.25, 0.2, "쓰레기" },
	{ SS.PlazaProps:FindFirstChild("WeedBush"), 0.33, 0.15, "덤불" },
}
for _, s in ipairs(SRC) do if not s[1] then table.insert(fails, "잔해 원본 없음 " .. s[4]) end end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
op.FilterDescendantsInstances = { FD, BAND, WS.Terrain, FW }
local function pick() local r = RNG:NextNumber(); for _, s in ipairs(SRC) do if r < s[2] then return s end; r -= s[2] end; return SRC[1] end
local placed = {}
local function freeSpot(x, z) for _, q in ipairs(placed) do if (q.X - x) ^ 2 + (q.Y - z) ^ 2 < 25 then return false end end; return true end
for _, b in ipairs(BAND:GetChildren()) do
	local skip = false
	for _, k in ipairs(SKIP) do if b.Name:find(k, 1, true) then skip = true end end
	if b:IsA("BasePart") and not skip then
		local bf = Instance.new("Folder"); bf.Name = b.Name; bf.Parent = FD
		local c, sz = b.Position, b.Size
		local x0, x1, z0, z1 = c.X - sz.X / 2, c.X + sz.X / 2, c.Z - sz.Z / 2, c.Z + sz.Z / 2
		local top = c.Y + sz.Y / 2
		-- 둘레를 10 걸음씩: (변 위 점, 안쪽 방향)
		local edges = { { x0, z0, 1, 0, 0, 1, x1 - x0 }, { x1, z0, 0, 1, -1, 0, z1 - z0 }, { x1, z1, -1, 0, 0, -1, x1 - x0 }, { x0, z1, 0, -1, 1, 0, z1 - z0 } }
		local n = 0
		for _, e in ipairs(edges) do
			for t = 6, e[7] - 6, 10 do
				if RNG:NextNumber() < 0.24 then
					for _ = 1, RNG:NextInteger(1, 3) do
						local s = pick(); if not s[1] then continue end
						local inset = RNG:NextNumber(3, 17)
						local x = e[1] + e[3] * (t + RNG:NextNumber(-4, 4)) + e[5] * inset
						local z = e[2] + e[4] * (t + RNG:NextNumber(-4, 4)) + e[6] * inset
						if freeSpot(x, z) then
							local m = s[1]:Clone(); m.Name = s[1].Name
							m:ScaleTo(m:GetScale() * RNG:NextNumber(0.75, 1.35))
							place(m, x, z, RNG:NextNumber(0, 360), top, s[3])
							local cf, bs = m:GetBoundingBox()
							local q = WS:GetPartBoundsInBox(cf + Vector3.new(0, 0.4, 0), bs * Vector3.new(0.85, 0.7, 0.85), op)
							if #q == 0 then
								if s[4] == "덤불" then for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CanCollide = false end end end
								m.Parent = bf; table.insert(placed, Vector2.new(x, z)); n += 1; add(s[4])
							else m:Destroy(); add("겹쳐서 버림") end
						end
					end
				end
			end
		end
		bf:SetAttribute("Count", n)
		task.wait()
	end
end

local o = {}
for k, v in pairs(cnt) do table.insert(o, k .. " " .. v) end
table.sort(o)
return table.concat(o, ", ") .. " | 실패 " .. #fails .. (#fails > 0 and (": " .. table.concat(fails, "; ")) or "")
