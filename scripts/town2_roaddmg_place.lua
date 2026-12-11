-- Town2 ⑦ 도로 손상 1묶음 (포트홀 5 + 맨홀 4) 깔기. execute_luau 에 그대로 (마을 place 82342558870429).
-- 키트: scripts/road_damage_build.py → 모델 RoadDamage_Kit1 85575469019598, 텍스처 texture_ids.json "RoadDmg".
-- 결과: Workspace.Town2_Props.RoadDamage (다시 돌리면 지우고 같은 시드로 새로). 원본은 ServerStorage.Assets.RoadDamage.
-- 규칙: 폐차·분리대·교각·소품과 안 겹침, 횡단보도·정지선·차선 위에는 구멍 가운데가 안 걸림, 일정 간격 금지(무리 + 빈 구간),
--       같은 변형 30 안 이웃 금지, 충돌·그림자 끔 (CanQuery 끔 → 폐차 배치 레이캐스트에 영향 없음).
local ONLY = nil               -- 이 길만 (예 { "큰길" }, nil 이면 전부)
local CLIP = nil               -- 축 방향 좌표 범위 (시험 때 { x0 = -700, x1 = -200 }), nil 이면 길 전체
local SEED = 20261212
local PASSES = 2 -- 길마다 걷는 횟수 (폭 넓은 길 차로 여러 개 채움)

local MODEL_ID = 85575469019598
local TEX = { Color = 74119151268226, Normal = 120771528652551, Rough = 106601761171090, Metal = 101650638414601 }
local Z0 = 0.004 -- 메시 바닥이 도로 윗면 위로 뜬 높이

local SS = game:GetService("ServerStorage")
local assets = SS:FindFirstChild("Assets") or Instance.new("Folder", SS)
assets.Name = "Assets"
local kit = assets:FindFirstChild("RoadDamage")
if not kit then
	kit = Instance.new("Folder"); kit.Name = "RoadDamage"
	local m = game:GetService("InsertService"):LoadAsset(MODEL_ID)
	for _, d in m:GetDescendants() do
		if d:IsA("MeshPart") then d.Parent = kit end
	end
	m:Destroy()
	kit.Parent = assets
end
local function tid(n) return "rbxassetid://" .. n end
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
	end
end
local POT, MAN = {}, {}
for _, p in kit:GetChildren() do
	if p.Name:find("Pothole") then table.insert(POT, p) elseif p.Name:find("Manhole") then table.insert(MAN, p) end
end
table.sort(POT, function(a, b) return a.Name < b.Name end)
table.sort(MAN, function(a, b) return a.Name < b.Name end)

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
local old = props:FindFirstChild("RoadDamage")
if old then old:Destroy() end
local out = Instance.new("Folder"); out.Name = "RoadDamage"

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
	local parts = workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.1, 0), Vector3.new(sx, 2.3, sz), ovP) -- 바닥 = 도로 윗면 −0.05 (차선 표시 잡힘)
	for _, q in parts do
		if q:IsDescendantOf(markFolder) then
			if core then
				local n = q.Name
				-- 구멍 가운데는 표시 위 금지, 바깥 띠는 표시와 겹쳐도 됨 (표시가 위로 그려짐)
				return true, "mark"
			end
		else
			return true, q:GetFullName()
		end
	end
	return false
end

-- 차선 표시 중 CanQuery 꺼진 것(점선 등)이 있어 검사 동안만 켬
local markQ = {}
for _, q in markFolder:GetDescendants() do
	if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(markQ, q) end
end
-- 소품(풀 덤불·잔해·폐차 메시)도 CanQuery 꺼진 것이 있어 검사 동안만 켬
for _, f in props:GetChildren() do
	if f ~= out and f.Name ~= "RoadDamage" then
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(markQ, q) end
		end
	end
end
local rng = Random.new(SEED)
local placed = {}
local stat = { pot = 0, man = 0, rej_road = 0, rej_hit = 0, rej_mark = 0, rej_near = 0 }
local wreckHits = 0
local function tooNear(p, r, name)
	for _, q in placed do
		local d = (Vector3.new(p.X, 0, p.Z) - Vector3.new(q.p.X, 0, q.p.Z)).Magnitude
		if d < r + q.r + 0.6 then return true end
		if q.name == name and d < 30 then return true end
	end
	return false
end

local function try(src, x, z, y, yaw, scale)
	local p = Vector3.new(x, y, z)
	if avoid(p) then return false end
	local sx, sz = src.Size.X * scale, src.Size.Z * scale
	local rad = math.max(sx, sz) * 0.5
	if tooNear(p, rad * 0.8, src.Name) then stat.rej_near += 1; return false end
	local cf0 = CFrame.new(x, 0, z) * CFrame.Angles(0, yaw, 0)
	-- 네 귀퉁이 + 가운데가 모두 같은 높이의 아스팔트
	local top = roadTop(x, z, y)
	if not top then stat.rej_road += 1; return false end
	for _, o in { { 0.5, 0.5 }, { -0.5, 0.5 }, { 0.5, -0.5 }, { -0.5, -0.5 } } do
		local w = cf0 * Vector3.new(o[1] * sx * 0.9, 0, o[2] * sz * 0.9)
		local t = roadTop(w.X, w.Z, y)
		if not t or math.abs(t - top) > 0.06 then stat.rej_road += 1; return false end
	end
	local cf = CFrame.new(x, top, z) * CFrame.Angles(0, yaw, 0)
	local hit, why = blocked(cf, sx * 0.95, sz * 0.95, false)
	if hit then stat.rej_hit += 1; return false end
	if blocked(cf, sx * 0.55, sz * 0.55, true) then stat.rej_mark += 1; return false end
	local c = src:Clone()
	c.Size = src.Size * scale
	c.CFrame = cf * CFrame.new(0, Z0 * scale + c.Size.Y / 2, 0)
	c.Name = string.format("%03d_%s", #placed + 1, src.Name)
	c:SetAttribute("Road", "")
	c.Parent = out
	table.insert(placed, { p = p, r = rad, name = src.Name })
	return true
end

-- 길을 따라 걷기: 빈 구간(멀쩡함) ↔ 손상 무리 를 섞음. 무리 안 간격도 들쭉날쭉.
for _, r in ROADS do
	local rname, ax, cx, cz, y, len, wd = table.unpack(r)
	local ok = ONLY == nil
	if ONLY then for _, n in ONLY do if n == rname then ok = true end end end
	if ok then
		local along = (ax == "x") and Vector3.xAxis or Vector3.zAxis
		local side = Vector3.yAxis:Cross(along)
		local c0 = Vector3.new(cx, y, cz)
		for pass = 1, PASSES do
		local u = -len / 2 + rng:NextNumber(4, 20)
		while u < len / 2 - 4 do
			local pos = c0 + along * u
			local axv = (ax == "x") and pos.X or pos.Z
			local inClip = (CLIP == nil) or (axv >= CLIP.x0 and axv <= CLIP.x1)
			local roll = rng:NextNumber()
			if roll < 0.2 then
				u += rng:NextNumber(25, 55) -- 멀쩡한 구간
			else
				local n = roll < 0.45 and rng:NextInteger(1, 2) or roll < 0.8 and rng:NextInteger(2, 4) or rng:NextInteger(4, 7)
				for k = 1, n do
					if inClip then
						local isMan = rng:NextNumber() < 0.14
						local src
						if isMan then src = MAN[rng:NextInteger(1, #MAN)] else src = POT[rng:NextInteger(1, #POT)] end
						-- 옆자리: 포트홀은 바퀴 자국(차로 가운데 ±3)에 몰리고 가끔 아무 데나, 맨홀은 차로 가운데 근처
						local lanes = math.max(2, math.floor(wd / 12))
						local lw = wd / lanes
						local li = rng:NextInteger(1, lanes)
						local lc = -wd / 2 + lw * (li - 0.5)
						local v
						if isMan then v = lc + rng:NextNumber(-1.5, 1.5)
						elseif rng:NextNumber() < 0.7 then v = lc + (rng:NextNumber() < 0.5 and -1 or 1) * rng:NextNumber(2.2, 3.6)
						else v = rng:NextNumber(-wd / 2 + 2, wd / 2 - 2) end
						local q = pos + along * rng:NextNumber(-3, 3) + side * v
						local scale = isMan and rng:NextNumber(0.95, 1.05) or rng:NextNumber(0.75, 1.3)
						local yaw = rng:NextNumber(0, math.pi * 2)
						if try(src, q.X, q.Z, y, yaw, scale) then
							if isMan then stat.man += 1 else stat.pot += 1 end
						end
					end
					u += rng:NextNumber(2, 9)
					pos = c0 + along * u
				end
				u += rng:NextNumber(4, 20)
			end
		end
		end
	end
end
for _, q in markQ do q.CanQuery = false end
out.Parent = props

-- 검사: 폐차와 겹침 (폐차 충돌 상자·메시 상자로)
local ovW = OverlapParams.new()
ovW.FilterType = Enum.RaycastFilterType.Include
ovW.FilterDescendantsInstances = { props.Wrecks }
for _, c in out:GetChildren() do
	local hits = workspace:GetPartBoundsInBox(c.CFrame, Vector3.new(c.Size.X * 0.9, c.Size.Y + 2, c.Size.Z * 0.9), ovW)
	if #hits > 0 then wreckHits += 1 end
end
local area = 0
for _, c in out:GetChildren() do area += c.Size.X * c.Size.Z * 0.6 end
return string.format("놓음 %d (포트홀 %d, 맨홀 %d) | 버림 길밖 %d, 막힘 %d, 표시 %d, 가까움 %d | 폐차 겹침 %d | 덮은 면적 약 %.0f",
	#out:GetChildren(), stat.pot, stat.man, stat.rej_road, stat.rej_hit, stat.rej_mark, stat.rej_near, wreckHits, area)
