-- Town2 ⑦-2 도로 손상 2묶음 (배수구 4·자갈 4·콘크리트 파편 4·금 6) 깔기. execute_luau 에 그대로 (마을 place 82342558870429).
-- 키트: scripts/road_damage_build2.py → 모델 RoadDamage_Kit2 87334523264473, 텍스처 texture_ids.json "RoadDmg2".
-- 결과: Workspace.Town2_Props.RoadDamage2 (다시 돌리면 지우고 같은 시드로 새로). 원본은 ServerStorage.Assets.RoadDamage2.
-- 규칙 (⑦-1 과 같음): 폐차·⑦-1 손상·분리대·교각·소품과 안 겹침, 일정 간격 금지(무리 + 빈 구간), 같은 변형 근처 금지,
--   충돌·그림자·Query 끔. 금은 차선 표시 아래로 지나가도 됨(표시가 위에 그려짐), 나머지는 가운데가 표시 위 금지.
--   배수구: 길 가장자리(연석)에 붙임, 긴 쪽이 길 방향, 연석 쪽 껍데기는 가장자리 밖으로 조금 넘어가도 됨(연석 밑에 가려짐).
--   자갈·파편: 70% 는 가장자리 4 안(차에 밀려남), 나머지는 아무 데나. 긴 금(A·E·F)은 길 방향 ±0.35, 가로 금(B)은 길에 직각 ±0.35.
local ONLY = nil               -- 이 길만 (예 { "큰길" }), nil 이면 전부
local CLIP = nil               -- 축 방향 좌표 범위 (시험 { x0 = -700, x1 = -200 }), nil 이면 길 전체
local SEED = 20261213
local DRAIN_CURB = 1           -- 배수구 메시에서 연석 쪽 = 지역 Z 부호 (Blender +y → Roblox +Z, Studio 에서 확인)
-- 배수구: 쇠살 가운데에서 연석 쪽 껍데기 끝까지 (Blender y 최대, build 출력 RES). 쇠살 폭 0.96+틀 0.24 = 연석~가장자리 흰 선(1.2~1.8) 사이 홈에 맞춤
local DRAIN_LIFT = 0.03       -- 배수구 바닥을 길 +0.034 로 (차선 표시 윗면 +0.02~0.03 보다 위)
local DRAIN_YMAX ={ RD_Drain_A = 1.33, RD_Drain_B = 1.31, RD_Drain_C = 1.24, RD_Drain_D = 1.15 }
local GRATE_D = 0.6            -- 쇠살 가운데의 연석에서 거리
local NO_CRACK = true          -- 2026-12-12 사용자 "균열 너무 별로" → 금은 실사 스캔 텍스처로 새로 (rng 는 그대로 써서 나머지 자리 같음)
local PASSES = 3                -- 2026-12-12 사용자 "균열이 더 많았으면" → 2→3, 금 50→65%
if _G.RD2 then ONLY = _G.RD2.ONLY; CLIP = _G.RD2.CLIP end   -- 시험: _G.RD2 = { ONLY = {"큰길"}, CLIP = {x0=-700,x1=-200} }

local MODEL_ID = 87334523264473
local TEX = { Color = 108134236156555, Normal = 73673434524916, Rough = 137803541186487, Metal = 77051305453442 } -- v2 (v1 은 Studio 가 실패를 기억해 안 보였음)
local Z0 = 0.004

local SS = game:GetService("ServerStorage")
local assets = SS:FindFirstChild("Assets") or Instance.new("Folder", SS)
assets.Name = "Assets"
local kit = assets:FindFirstChild("RoadDamage2")
if not kit then
	kit = Instance.new("Folder"); kit.Name = "RoadDamage2"
	local m = game:GetService("InsertService"):LoadAsset(MODEL_ID)
	for _, d in m:GetDescendants() do
		if d:IsA("MeshPart") then d.Parent = kit end
	end
	m:Destroy()
	kit.Parent = assets
end
local function tid(n) return "rbxassetid://" .. n end
local K = { Drain = {}, Gravel = {}, Debris = {}, CrackLong = {}, CrackTrans = {}, CrackAny = {} }
for _, p in kit:GetChildren() do
	if p:IsA("MeshPart") then
		for _, c in p:GetChildren() do c:Destroy() end
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = tid(TEX.Color); sa.NormalMap = tid(TEX.Normal)
		sa.RoughnessMap = tid(TEX.Rough); sa.MetalnessMap = tid(TEX.Metal)
		sa.AlphaMode = Enum.AlphaMode.Transparency
		sa.Parent = p
		p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1)
		p.DoubleSided = false
		local n = p.Name
		if n:find("Drain") then table.insert(K.Drain, p)
		elseif n:find("Gravel") then table.insert(K.Gravel, p)
		elseif n:find("Debris") then table.insert(K.Debris, p)
		elseif n:find("Crack_[AEF]") then table.insert(K.CrackLong, p)
		elseif n:find("Crack_B") then table.insert(K.CrackTrans, p)
		else table.insert(K.CrackAny, p) end
	end
end
for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end

-- {이름, 축, 중심 x, 중심 z, 높이 y, 길이, 폭} — town2_wrecks_place.lua ROADS 와 같음
local ROADS = {
	{ "큰길", "x", -50, -1160, 0, 1700, 56 },
	{ "중앙대로", "z", 0, -1124, 0, 688, 48 },
	{ "서쪽길", "z", -440, -1092, 0, 624, 32 },
	{ "동쪽길", "z", 440, -1124, 0, 688, 32 },
	{ "북쪽길", "x", 164, -1436, 0, 1272, 32 },
	{ "L1앞길서", "x", -257, -1536, 24, 426, 32 },
	{ "L1앞길동", "x", 422, -1536, 24, 756, 32 },
	{ "L2길", "x", 430, -2080, 104, 940, 32 },
}
local function avoid(p)
	if (Vector3.new(p.X, 0, p.Z) - Vector3.new(0, 0, -1160)).Magnitude < 122 then return true end
	if p.X > -42 and p.X < 37 and p.Z > -952 and p.Z < -888 then return true end
	return false
end

local props = workspace:FindFirstChild("Town2_Props")
local old = props:FindFirstChild("RoadDamage2")
if old then old:Destroy() end
local out = Instance.new("Folder"); out.Name = "RoadDamage2"

local bl = workspace.Town2_Blockout
local roadFolder, markFolder = bl["길"], bl["길표시"]
local rayP = RaycastParams.new()
rayP.FilterType = Enum.RaycastFilterType.Include
rayP.FilterDescendantsInstances = { roadFolder }
local function roadTop(x, z, y)
	local r = workspace:Raycast(Vector3.new(x, y + 20, z), Vector3.new(0, -40, 0), rayP)
	if r and r.Material == Enum.Material.Asphalt then return r.Position.Y end
	return nil
end
local ovP = OverlapParams.new()
ovP.FilterType = Enum.RaycastFilterType.Exclude
ovP.FilterDescendantsInstances = { roadFolder, workspace.Terrain, out }
local function blocked(cf, sx, sz, core)
	local parts = workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.1, 0), Vector3.new(sx, 2.3, sz), ovP)
	for _, q in parts do
		if q:IsDescendantOf(markFolder) then
			if core then return true end
		else
			return true
		end
	end
	return false
end

-- CanQuery 꺼진 차선 표시·소품·폐차 메시·⑦-1 손상은 검사 동안만 켬
local tmpQ = {}
for _, q in markFolder:GetDescendants() do
	if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmpQ, q) end
end
for _, f in props:GetChildren() do
	if f ~= out then
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmpQ, q) end
		end
	end
end
local rng = Random.new(SEED)
local placed = {}
local stat = { Drain = 0, Gravel = 0, Debris = 0, Crack = 0, rej_road = 0, rej_hit = 0, rej_mark = 0, rej_near = 0 }
local function tooNear(p, r, name, sameR)
	for _, q in placed do
		local d = (Vector3.new(p.X, 0, p.Z) - Vector3.new(q.p.X, 0, q.p.Z)).Magnitude
		if d < r + q.r then return true end
		if q.name == name and d < sameR then return true end
	end
	return false
end

-- cf0: 바닥 가운데 (y 무시), drainIn: 배수구면 길 안쪽 방향 벡터 (연석 쪽 귀퉁이는 높이 검사 안 함)
local function try(src, cf0, y, scale, kind, drainIn)
	local p = cf0.Position
	if avoid(p) then return false end
	local sx, sz = src.Size.X * scale, src.Size.Z * scale
	local rad = math.max(sx, sz) * 0.5
	local nearR = (kind == "Crack") and rad * 0.35 or rad * 0.6
	if tooNear(p, nearR, src.Name, kind == "Drain" and 45 or (kind == "Crack" and 16 or 30)) then stat.rej_near += 1; return false end
	local top = roadTop(p.X, p.Z, y)
	if not top then stat.rej_road += 1; return false end
	for _, o in { { 0.5, 0.5 }, { -0.5, 0.5 }, { 0.5, -0.5 }, { -0.5, -0.5 } } do
		local lv = Vector3.new(o[1] * sx * 0.9, 0, o[2] * sz * 0.9)
		local w = cf0 * lv
		local skip = drainIn and (w - p):Dot(drainIn) < 0
		if not skip then
			local t = roadTop(w.X, w.Z, y)
			if not t or math.abs(t - top) > 0.06 then stat.rej_road += 1; return false end
		end
	end
	local cf = cf0.Rotation + Vector3.new(p.X, top, p.Z)
	local bcf, bsz = cf, sz * 0.95
	if drainIn then   -- 연석 쪽 0.8 은 검사 상자에서 뺌 (연석·인도 판에 안 걸리게)
		bcf = cf + drainIn * 0.4; bsz = sz - 0.8
	end
	if blocked(bcf, sx * 0.95, bsz, false) then stat.rej_hit += 1; return false end
	if drainIn then   -- 쇠살 자리만 표시 검사
		local gcf = cf + (-drainIn) * (math.max(0, sz / 2 - DRAIN_YMAX[src.Name] * scale))
		if blocked(gcf, sx * 0.35, 0.9 * scale, true) then stat.rej_mark += 1; return false end
	elseif kind ~= "Crack" and blocked(cf, sx * 0.35, sz * 0.35, true) then stat.rej_mark += 1; return false end
	local c = src:Clone()
	c.Size = src.Size * scale
	-- 배수구는 차선 표시(길 +0.02) 위로: 물·흙이 표시에 가려지지 않게 (2026-12-12 사용자 "물이 차선에 가려져")
	c.CFrame = cf * CFrame.new(0, Z0 * scale + (kind == "Drain" and DRAIN_LIFT or 0) + c.Size.Y / 2, 0)
	c.Name = string.format("%03d_%s", #placed + 1, src.Name)
	c:SetAttribute("Road2", kind)
	c.Parent = out
	table.insert(placed, { p = p, r = rad * 0.6, name = src.Name })
	stat[kind] += 1
	return true
end
local function pick(t) return t[rng:NextInteger(1, #t)] end
local function yawCF(pos, along, jitter)
	local a = math.atan2(-along.Z, along.X) + rng:NextNumber(-jitter, jitter)
	return CFrame.new(pos) * CFrame.Angles(0, a, 0)
end

for _, r in ROADS do
	local rname, ax, cx, cz, y, len, wd = table.unpack(r)
	local ok = ONLY == nil
	if ONLY then for _, n in ONLY do if n == rname then ok = true end end end
	if ok then
		local along = (ax == "x") and Vector3.xAxis or Vector3.zAxis
		local side = Vector3.yAxis:Cross(along)
		local c0 = Vector3.new(cx, y, cz)
		local function inClip(pos)
			if CLIP == nil then return true end
			local v = (ax == "x") and pos.X or pos.Z
			return v >= CLIP.x0 and v <= CLIP.x1
		end
		-- 1) 배수구: 양쪽 가장자리, 간격 40~110 들쭉날쭉, 30% 는 건너뜀
		for _, sg in { -1, 1 } do
			local u = -len / 2 + rng:NextNumber(6, 50)
			while u < len / 2 - 6 do
				local src = pick(K.Drain)
				local sc = rng:NextNumber(0.95, 1.05)
				local outward = side * sg
				local depth = src.Size.Z * sc
				local pos = c0 + along * u + outward * (wd / 2 - GRATE_D + DRAIN_YMAX[src.Name] * sc - depth / 2)
				if inClip(pos) and rng:NextNumber() > 0.3 then
					local vX = along
					if vX:Cross(Vector3.yAxis):Dot(outward) * DRAIN_CURB < 0 then vX = -along end
					-- fromMatrix: 지역 Z = vX × Y
					local cf0 = CFrame.fromMatrix(pos, vX, Vector3.yAxis)
					try(src, cf0, y, sc, "Drain", -outward)
				end
				u += rng:NextNumber(40, 110)
			end
		end
		-- 2) 금·자갈·파편: 무리 + 멀쩡한 구간 (PASSES 번 걸음)
		for pass = 1, PASSES do
		local u = -len / 2 + rng:NextNumber(4, 25)
		while u < len / 2 - 4 do
			local roll = rng:NextNumber()
			if roll < 0.25 then
				u += rng:NextNumber(25, 60)
			else
				local n = roll < 0.55 and 1 or roll < 0.85 and rng:NextInteger(2, 3) or rng:NextInteger(3, 5)
				for k = 1, n do
					local pos = c0 + along * (u + rng:NextNumber(-4, 4))
					if inClip(pos) then
						local t = rng:NextNumber()
						local edgeV = (rng:NextNumber() < 0.5 and -1 or 1) * (wd / 2 - rng:NextNumber(1.5, 4))
						local anyV = rng:NextNumber(-wd / 2 + 2.5, wd / 2 - 2.5)
						if t < 0.65 then         -- 금
							local q = pos + side * anyV
							local ct = rng:NextNumber()
							local src, cf0
							if ct < 0.55 then src = pick(K.CrackLong); cf0 = yawCF(q, along, 0.35)
							elseif ct < 0.75 then src = pick(K.CrackTrans); cf0 = yawCF(q, side, 0.35)
							else src = pick(K.CrackAny); cf0 = yawCF(q, along, math.pi) end
							local scc = rng:NextNumber(0.8, 1.3); if not NO_CRACK then try(src, cf0, y, scc, "Crack") end
						elseif t < 0.84 then     -- 자갈
							local q = pos + side * (rng:NextNumber() < 0.7 and edgeV or anyV)
							try(pick(K.Gravel), yawCF(q, along, math.pi), y, rng:NextNumber(0.7, 1.3), "Gravel")
						else                     -- 콘크리트 파편
							local q = pos + side * (rng:NextNumber() < 0.7 and edgeV or anyV)
							try(pick(K.Debris), yawCF(q, along, math.pi), y, rng:NextNumber(0.8, 1.2), "Debris")
						end
					end
					u += rng:NextNumber(3, 12)
				end
				u += rng:NextNumber(5, 25)
			end
		end
		end
	end
end
for _, q in tmpQ do q.CanQuery = false end
out.Parent = props

-- 검사: 폐차·⑦-1 손상과 겹침
local function overlapCount(folder)
	if not folder then return -1 end
	local ov = OverlapParams.new()
	ov.FilterType = Enum.RaycastFilterType.Include
	ov.FilterDescendantsInstances = { folder }
	local qs = {}
	for _, q in folder:GetDescendants() do
		if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(qs, q) end
	end
	local n = 0
	for _, c in out:GetChildren() do
		local hits = workspace:GetPartBoundsInBox(c.CFrame, Vector3.new(c.Size.X * 0.85, c.Size.Y + 2, c.Size.Z * 0.85), ov)
		if #hits > 0 then n += 1 end
	end
	for _, q in qs do q.CanQuery = false end
	return n
end
local restored = 0
for _, q in tmpQ do if not q.CanQuery then restored += 1 end end
return string.format("놓음 %d (배수구 %d, 금 %d, 자갈 %d, 파편 %d) | 버림 길밖 %d, 막힘 %d, 표시 %d, 가까움 %d | 폐차 겹침 %d, ⑦-1 겹침 %d | CanQuery 되돌림 %d/%d",
	#out:GetChildren(), stat.Drain, stat.Crack, stat.Gravel, stat.Debris, stat.rej_road, stat.rej_hit, stat.rej_mark, stat.rej_near,
	overlapCount(props:FindFirstChild("Wrecks")), overlapCount(props:FindFirstChild("RoadDamage")), restored, #tmpQ)
