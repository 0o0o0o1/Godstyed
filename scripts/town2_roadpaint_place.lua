-- Town2 ⑦-4 닳은 차선·횡단보도 (Kit6) — 원래 페인트 파트를 실사 기반 닳은 페인트 판(MeshPart + SA Transparency)으로 바꿈. 마을 place 82342558870429.
-- 키트: scripts/road_paint_build.py (아틀라스) + road_paint_blender.py (판 42개) → 모델 MODEL_ID, 텍스처 texture_ids.json "RoadPaint6".
-- 결과: Workspace.Town2_Props.RoadPaint (판마다 속성 RoadPaint = 종류, SrcName = 원래 이름).
-- 원래 페인트: ServerStorage.Town2_PaintReplaced 로 옮김 (자식 ObjectValue OrigParent = 원래 부모 — 같은 이름 폴더가 많아 경로 대신). 지우지 않음.
-- 다시 돌리면: 옮겨 둔 원래 페인트를 제자리로 돌려놓고, 판을 지운 뒤 같은 시드로 새로.
-- 시험: _G.RP6 = { CLIP = {x0=-700, x1=-200, z0=-1220, z1=-1100} } 후 실행 (그 상자 안 페인트만), 전체는 _G.RP6 = nil.
-- 되돌리기만: _G.RP6 = { UNDO = true }.
local MODEL_ID = 83315803494801
local TEX = { Color = 126065911713552, Normal = 107115698106393, Rough = 111293103250909 }
local SEED = 20261216
local LIFT = 0.010              -- 길 윗면 위 높이 (Kit4 균열 +0.0044 보다 위, 배수구 +0.022 보다 아래)
local TINT_W = Color3.fromRGB(236, 229, 210)   -- 약간 누런 흰색 (원래 232,232,226)
local TINT_Y = Color3.fromRGB(212, 166, 56)    -- 바랜 노랑 (원래 222,178,44)
local TILE = 12                  -- 긴 선 한 칸 길이 (늘였다 줄였다 해서 딱 맞춤)
local CFG = _G.RP6 or {}
local CLIP = CFG.CLIP

local SS = game:GetService("ServerStorage")
local bl = workspace.Town2_Blockout
local props = workspace.Town2_Props

-- ---------- 되돌리기 ----------
local store = SS:FindFirstChild("Town2_PaintReplaced")
if not store then store = Instance.new("Folder"); store.Name = "Town2_PaintReplaced"; store.Parent = SS end
local back = 0
for _, p in store:GetChildren() do
	local ov = p:FindFirstChild("OrigParent")
	if ov and ov.Value then p.Parent = ov.Value; ov:Destroy(); back += 1 end
end
local old = props:FindFirstChild("RoadPaint")
if old then old:Destroy() end
if CFG.UNDO then return "되돌림 " .. back end

-- ---------- 키트 ----------
local kit = SS.Assets:FindFirstChild("RoadPaint6")
if not kit then
	kit = Instance.new("Folder"); kit.Name = "RoadPaint6"
	local m = game:GetService("InsertService"):LoadAsset(MODEL_ID)
	for _, d in m:GetDescendants() do if d:IsA("MeshPart") then d.Parent = kit end end
	m:Destroy()
	for _, p in kit:GetChildren() do
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = "rbxassetid://" .. TEX.Color; sa.NormalMap = "rbxassetid://" .. TEX.Normal
		sa.RoughnessMap = "rbxassetid://" .. TEX.Rough
		sa.AlphaMode = Enum.AlphaMode.Transparency; sa.Parent = p
		p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
		p.Material = Enum.Material.SmoothPlastic; p.DoubleSided = false
	end
	kit.Parent = SS.Assets
end
local K = { Mid = {}, EndS = {}, EndE = {}, Cross = {}, Ring = {}, Dash10 = {}, Dash5 = {} }
for _, p in kit:GetChildren() do
	local n = p.Name
	local k = n:match("^RP_(%a+%d*)_")
	if K[k] then table.insert(K[k], p) end
end
for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end
-- 칸 크기 (스터드) · 페인트 폭 (road_paint_build.py 와 같음)
local CELL = { Mid = {1, 12}, EndS = {1, 12}, EndE = {1, 12}, Cross = {2.5, 9.2}, Ring = {1, 5}, Dash10 = {1, 11}, Dash5 = {1, 6} }
local PW = { Mid = 0.5947, EndS = 0.5947, EndE = 0.5947, Cross = 2.0, Ring = 0.4956, Dash10 = 0.5947, Dash5 = 0.5947 }
local PL = { Mid = 12, EndS = 12, EndE = 12, Cross = 8, Ring = 5, Dash10 = 10, Dash5 = 5 }

-- ---------- 원래 페인트 모으기 ----------
local srcs = {}
local function inClip(p)
	if not CLIP then return true end
	local q = p.Position
	return q.X >= CLIP.x0 and q.X <= CLIP.x1 and q.Z >= CLIP.z0 and q.Z <= CLIP.z1
end
for _, d in bl["길표시"]:GetDescendants() do
	if d:IsA("BasePart") and inClip(d) then table.insert(srcs, d) end
end
for _, d in bl["고가도로"]:GetDescendants() do
	if d:IsA("BasePart") and (d.Name == "가장자리 선" or d.Name == "노란 선" or d.Name == "차선 점선") and inClip(d) then table.insert(srcs, d) end
end

-- 길 윗면 레이: 페인트·소품·건물 빼고
local excl = { bl["길표시"], props, workspace:FindFirstChild("Town2_Buildings") }
for _, d in bl["고가도로"]:GetDescendants() do
	if d:IsA("BasePart") and (d.Name == "가장자리 선" or d.Name == "노란 선" or d.Name == "차선 점선") then table.insert(excl, d) end
end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = excl

local rng = Random.new(SEED)
local out = Instance.new("Folder"); out.Name = "RoadPaint"; out.Parent = props   -- 먼저 넣고 300개씩 채움 (큰 묶음 한 번에 넣으면 Studio 멈춤)
local chunk = Instance.new("Folder"); chunk.Name = "c"
local made, nChunk = 0, 0
local stat = { buried = 0, noroad = 0, lines = 0, cross = 0, dash = 0, ring = 0, tiles = 0 }
local last = {}

local function pick(kind)
	local t = K[kind]
	local p
	for _ = 1, 4 do
		p = t[rng:NextInteger(1, #t)]
		if p ~= last[kind] then break end
	end
	last[kind] = p
	return p
end

local function flush(force)
	if made - nChunk >= 300 or (force and made > nChunk) then
		chunk.Parent = out; nChunk = made
		chunk = Instance.new("Folder"); chunk.Name = "c"
		task.wait()
	end
end

-- 판 하나: 가운데 pos(원래 페인트 윗면 높이), 길 방향 단위 d(지역 +Z), 위 up, 폭(페인트) wid, 길이(칸 전체 Z) zlen
local function tile(proto, kind, pos, d, up, wid, zlen, tint, srcName)
	-- 길 윗면 찾기
	local o = pos + up * 1.5
	local r = workspace:Raycast(o, -up * 3, rp)
	local y
	if r then
		local gap = (r.Position - pos):Dot(up)
		if gap > 0.05 then stat.buried += 1; return end          -- 원래 페인트가 길 밑에 묻혀 안 보이던 자리
		y = r.Position
	else
		stat.noroad += 1; y = pos
	end
	local p = proto:Clone()
	local c = CELL[kind]
	p.Size = Vector3.new(c[1] * wid / PW[kind], 0.001, zlen)
	local vZ = d
	local vX = up:Cross(vZ)
	p.CFrame = CFrame.fromMatrix(y + up * LIFT, vX, up, vZ)
	p:FindFirstChildOfClass("SurfaceAppearance").Color = tint
	p:SetAttribute("RoadPaint", kind); p:SetAttribute("SrcName", srcName)
	p.Parent = chunk
	made += 1; stat.tiles += 1
	flush(false)
end

local function axes(part)
	local cf = part.CFrame
	local sz = part.Size
	local long, lv, wid, wv
	if sz.Z >= sz.X then long, lv, wid, wv = sz.Z, cf.ZVector, sz.X, cf.XVector else long, lv, wid, wv = sz.X, cf.XVector, sz.Z, cf.ZVector end
	local up = cf.YVector
	if up.Y < 0 then up = -up end
	local top = cf.Position + up * (sz.Y / 2)
	return long, lv, wid, wv, up, top
end

local function tintOf(part)
	return (part.Color.B < 0.5) and TINT_Y or TINT_W
end

-- 횡단보도 바퀴 자리: 한 횡단보도(부모 폴더) 안 줄들의 가로 위치로 차로를 나눠 차로 가운데 ±2..3.8 에 있는 줄은 많이 닳은 칸
local crossInfo = {}
for _, s in srcs do
	if s.Name == "횡단보도" then
		local f = s.Parent
		crossInfo[f] = crossInfo[f] or {}
		table.insert(crossInfo[f], s)
	end
end
local crossHeavy = {}
for f, list in crossInfo do
	local _, _, _, wv = axes(list[1])
	local us = {}
	for _, s in list do table.insert(us, s.Position:Dot(wv)) end
	local lo, hi = math.huge, -math.huge
	for _, u in us do lo = math.min(lo, u); hi = math.max(hi, u) end
	local Wr = hi - lo + 4
	local nl = math.max(2, math.floor(Wr / 12 + 0.5))
	local LW = Wr / nl
	for i, s in list do
		local u = us[i] - (lo - 2)
		local inLane = (u % LW) - LW / 2
		local a = math.abs(inLane)
		crossHeavy[s] = (a > 1.9 and a < 3.9) and 2 or ((a < 1.2) and 0 or 1)
	end
end

for _, s in srcs do
	local long, lv, wid, wv, up, top = axes(s)
	local tint = tintOf(s)
	local nm = s.Name
	if nm == "횡단보도" then
		local h = crossHeavy[s] or 1
		local list = h == 2 and { "RP_Cross_G", "RP_Cross_H", "RP_Cross_F" } or (h == 1 and { "RP_Cross_C", "RP_Cross_D", "RP_Cross_E", "RP_Cross_B" } or { "RP_Cross_A", "RP_Cross_B", "RP_Cross_C" })
		local proto = kit[list[rng:NextInteger(1, #list)]]
		local d = rng:NextNumber() < 0.5 and lv or -lv
		tile(proto, "Cross", top, d, up, wid, CELL.Cross[2] * long / PL.Cross, tint, nm)
		stat.cross += 1
	elseif nm == "정지선" then
		for i = 0, 1 do
			local c = top + lv * (long / 4) * (i == 0 and -1 or 1)
			tile(pick("Cross"), "Cross", c, lv, up, wid, CELL.Cross[2] * (long / 2) / PL.Cross, tint, nm)
		end
	elseif nm == "로터리 안쪽 선" then
		-- 고리를 한 방향(반시계)으로 돌게 맞춤 → 이음 무늬가 이어짐
		local rad = (top - Vector3.new(0, top.Y, -1160))
		local d = lv
		if rad:Cross(d).Y < 0 then d = -d end
		tile(pick("Ring"), "Ring", top, d, up, wid, CELL.Ring[2] * long / PL.Ring, tint, nm)
		stat.ring += 1
	elseif nm == "차선 점선" or nm == "로터리 차선 점선" or long < 14 then
		local kind = long >= 7.5 and "Dash10" or "Dash5"
		local d = rng:NextNumber() < 0.5 and lv or -lv
		tile(pick(kind), kind, top, d, up, wid, CELL[kind][2] * long / PL[kind], tint, nm)
		stat.dash += 1
	else
		-- 긴 실선: 시작 끝 칸 + 가운데 칸들 + 마지막 끝 칸, 모두 지역 +Z = 선 시작 쪽 (이음 무늬 방향 맞춤)
		local n = math.max(2, math.floor(long / TILE + 0.5))
		local seg = long / n
		local A = top - lv * (long / 2)
		for i = 0, n - 1 do
			local kind = (i == 0) and "EndS" or ((i == n - 1) and "EndE" or "Mid")
			local c = A + lv * ((i + 0.5) * seg)
			tile(pick(kind), kind, c, -lv, up, wid, CELL[kind][2] * seg / PL[kind], tint, nm)
		end
		stat.lines += 1
	end
end
flush(true)

-- 원래 페인트 옮기기
for _, s in srcs do
	local ov = Instance.new("ObjectValue"); ov.Name = "OrigParent"; ov.Value = s.Parent; ov.Parent = s
	s.Parent = store
end
return string.format("원래 %d (되돌림 %d) → 판 %d | 실선 %d 횡단 %d 점선 %d 고리 %d | 묻힘 버림 %d, 길 못 찾음 %d",
	#srcs, back, stat.tiles, stat.lines, stat.cross, stat.dash, stat.ring, stat.buried, stat.noroad)
