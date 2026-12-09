-- Town2 ⑤ 건물 복제 (2026-12-10) — Town_이어서할일.md 0-19 '⑤ 건물'
-- 기존 맵 건물은 그대로 두고 복제해서 Workspace.Town2_Buildings 에 놓는다. 다시 실행하면 폴더를 지우고 새로 만듦.
-- 자리 = scripts/town2_layout.py 건물 목록 중심 (원본 축정렬 경계 상자 중심 → 목표 중심), 높이는 단 차이만 더함 (L0 0, L1 +24, L2 +104).
-- PG 묶음(PG·버스 차고지·철골·언덕 모퉁이)은 그대로 dx −864 dz −1210. 마트+주차장은 한 묶음으로 180° 돌림 (마트 북쪽 끝 = −1087).
-- 묘지 묶음(묘지+성당+추모 쉼터)은 원래 언덕 비탈 위라 L2 지형을 원래 땅 높이(레이캐스트) + 104 로 올려 줌.
-- 블록아웃 건물 상자(있음·있음(묶음))는 ServerStorage.Town2_BuildingsReplaced 로 뺌 (OrigParent 속성).
local WS = workspace
local PD = WS.PlazaDressing
local PB, PB2 = WS.PlazaBuildings, WS.PlazaBuildings2

local function pre(folder, prefixes) -- 느슨한 메시 묶음에서 접두사로 고름
	local t = {}
	for _, c in ipairs(folder:GetChildren()) do
		for _, p in ipairs(prefixes) do
			if c.Name:sub(1, #p + 1) == p .. "_" then table.insert(t, c) break end
		end
	end
	return t
end

-- {이름, 원본 목록, 목표 x, 목표 z, dy, 회전(도), 기준(중심 잡을 원본, 없으면 전체), 고정 오프셋}
local E = {
	{"백화점 DeptStore", {WS.DeptStore}, -320, -900, 0},
	{"HT 탑", pre(PB, {"HT"}), -146, -1010, 0},
	{"PS 건물", pre(PB2, {"PS"}), 160, -915, 0},
	{"검문소 Checkpoint", {PD.Checkpoint}, 0, -870, 0},
	{"구호 캠프 Camp", {PD.Camp}, 300, -1040, 0},
	{"작은 상가 줄 ShopStrip", {WS.ShopStrip}, -680, -1054, 0},
	{"대형 마트 + 주차장", {WS.Mart, WS.MartParking}, 636, nil, 0, 180},
	{"BK 건물", pre(PB, {"BK"}), -270, -1300, 0},
	{"BT 건물", pre(PB, {"BT"}), -620, -1280, 0},
	{"상가 4채 S1~S4", pre(PB, {"S1", "S2", "S3", "S4"}), 226, -1300, 0},
	{"소방서", {WS.FireStationNE}, 580, -1310, 0},
	{"길모퉁이 카페", {WS.Cafe}, 730, -1310, 0, 0, {WS.Cafe.Cafe_ext}},
	{"PG 건물 (보스 옥상)", pre(PB2, {"PG"}), nil, nil, 0, 0, nil, Vector3.new(-864, 0, -1210)},
	{"버스 차고지", {WS.BusDepot}, nil, nil, 0, 0, nil, Vector3.new(-864, 0, -1210)},
	{"공사 중 철골", {WS.SteelFrame}, nil, nil, 0, 0, nil, Vector3.new(-864, 0, -1210)},
	{"언덕 모퉁이 (급수탑)", {PD.HillCorner}, nil, nil, 0, 0, nil, Vector3.new(-864, 0, -1210)},
	{"시청 CityHall", {WS.CityHall}, 230, -1670, 24},
	{"병원 본관", {WS.HospitalMain}, -310, -1680, 24},
	{"사무실 빌딩", {WS.Office}, 560, -1665, 24},
	{"CC 건물", pre(PB2, {"CC"}), -770, -1660, 24},
	{"묘지 + 성당 + 추모 쉼터", {PD.Cemetery, WS.Chapel_Site, WS.Memorial}, -420, -2050, 104},
}
local MART_N = -1087 -- 돌린 마트 북쪽 끝
local CEM = "묘지 + 성당 + 추모 쉼터"

local function bounds(list)
	local mn, mx = Vector3.new(1e9, 1e9, 1e9), Vector3.new(-1e9, -1e9, -1e9)
	local function add(p) local h = p.Size / 2 mn = mn:Min(p.Position - h) mx = mx:Max(p.Position + h) end
	for _, i in ipairs(list) do
		if i:IsA("BasePart") then add(i) end
		for _, d in ipairs(i:GetDescendants()) do if d:IsA("BasePart") then add(d) end end
	end
	return mn, mx
end

local old = WS:FindFirstChild("Town2_Buildings"); if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "Town2_Buildings"; root.Parent = WS
local res, fail = {}, {}
local cemShift
for _, e in ipairs(E) do
	local name, src, tx, tz, dy, rot, ref, fixed = e[1], e[2], e[3], e[4], e[5], e[6] or 0, e[7], e[8]
	local ok, err = pcall(function()
		assert(#src > 0, "원본 없음")
		local mn, mx = bounds(ref or src)
		local c = (mn + mx) / 2
		local m = Instance.new("Model"); m.Name = name
		for _, s in ipairs(src) do s:Clone().Parent = m end
		local pivot = CFrame.new(c.X, 0, c.Z)
		m.WorldPivot = pivot
		local target
		if fixed then
			target = pivot + fixed
		else
			if tz == nil then tz = MART_N + (mx.Z - mn.Z) / 2 end -- 180° 돌리면 원본 남쪽 끝이 북쪽으로
			target = CFrame.new(tx, dy, tz) * CFrame.Angles(0, math.rad(rot), 0)
		end
		m:PivotTo(target)
		local off = target.Position - pivot.Position
		m:SetAttribute("OrigName", table.concat((function() local t = {} for _, s in ipairs(src) do t[#t + 1] = s.Name end return t end)(), ","):sub(1, 200))
		m:SetAttribute("Offset", off)
		m:SetAttribute("RotY", rot)
		m.Parent = root
		if name == CEM then cemShift = {mn = mn, mx = mx, off = off} end
		local a, b = bounds({m})
		res[#res + 1] = string.format("%s x%.0f..%.0f y%.1f..%.0f z%.0f..%.0f", name, a.X, b.X, a.Y, b.Y, a.Z, b.Z)
	end)
	if not ok then fail[#fail + 1] = name .. ": " .. tostring(err) end
	task.wait()
end

-- 묘지 언덕: 원본 땅 높이(묘지·성당·쉼터·나무·꾸밈 빼고) + 104 로 지형을 올림. 묶음 상자 밖 20 동안 0 으로 줄어듦.
local terrainCells = 0
if cemShift then
	local T = WS.Terrain
	local ex = RaycastParams.new(); ex.FilterType = Enum.RaycastFilterType.Exclude
	ex.FilterDescendantsInstances = {PD, WS.Chapel_Site, WS.Memorial, WS.LotDressing, PB, PB2, WS.SteelFrame, WS.BusDepot, WS.PlazaGrassCover, root, WS.Town2_Blockout, T}
	local mn, mx, off = cemShift.mn, cemShift.mx, cemShift.off
	local PAD, S = 20, 4
	for x = mn.X - PAD, mx.X + PAD, S do
		for z = mn.Z - 44, mx.Z + PAD, S do -- 북쪽(−z)은 L2 북쪽 끝(산)까지 줄이지 않고 이어감, 남쪽만 PAD 동안 줄임
			local r = WS:Raycast(Vector3.new(x, 200, z), Vector3.new(0, -260, 0), ex)
			local h = r and math.clamp(r.Position.Y - 0.5, 0, 30) or 0
			local dx = math.max(mn.X - x, x - mx.X, 0)
			local dz = math.max(z - mx.Z, 0)
			local w = math.clamp(1 - math.max(dx, dz) / PAD, 0, 1)
			h = h * w
			if h > 0.3 then
				local tx, tz = x + off.X, z + off.Z
				if tz > -2180 and tz < -1944 then
					local top = 104.5 + h
					T:FillBlock(CFrame.new(tx, (100 + top) / 2, tz), Vector3.new(S, top - 100, S), Enum.Material.Grass)
					terrainCells += 1
				end
			end
		end
		task.wait()
	end
end

-- 블록아웃 상자 빼기
local SS = game:GetService("ServerStorage")
local rep = SS:FindFirstChild("Town2_BuildingsReplaced") or Instance.new("Folder")
rep.Name = "Town2_BuildingsReplaced"; rep.Parent = SS
local moved = 0
local bf = WS.Town2_Blockout:FindFirstChild("건물")
local KEEP = {["경찰서"] = 1, ["주차 빌딩"] = 1, ["물류 창고"] = 1, ["빌라 2동 + 놀이터"] = 1, ["무선 중계 철탑"] = 1, ["전망대"] = 1}
if bf then
	for _, b in ipairs(bf:GetChildren()) do
		if not KEEP[b.Name] then b:SetAttribute("OrigParent", "Town2_Blockout/건물"); b.Parent = rep; moved += 1 end
	end
end
return string.format("건물 %d, 실패 %d, 묘지 언덕 칸 %d, 뺀 상자 %d\n%s\n%s", #res, #fail, terrainCells, moved, table.concat(fail, "\n"), table.concat(res, "\n"))
