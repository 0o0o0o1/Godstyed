-- Town2 ⑦-2c 실사 스캔 균열 (Kit4: 긴 금 7 + 거북등 4, ambientCG Asphalt026C 에서 오림) 깔기. 마을 place 82342558870429.
-- 키트: scripts/road_damage_scan_build.py + road_damage_scan_blender.py → 모델 RoadDamage_Kit4 103708291094251, 텍스처 texture_ids.json "RoadDmg4" (Metalness 없음).
-- 결과: Workspace.Town2_Props.RoadDamage4 (다시 돌리면 지우고 같은 시드로 새로). 원본 ServerStorage.Assets.RoadDamage4.
-- 배치 방식은 town2_roaddmg3_place.lua 그대로 (FOOT 칸마다 겹침 검사, FOOT = exports/roaddmg/scan/kit4_foot.lua).
-- 시험: _G.RD4 = { ONLY = {"큰길"}, CLIP = {x0=-700,x1=-200} } 후 실행, 전체는 _G.RD4 = nil.
local ONLY, CLIP = nil, nil
local SEED = 20261215
local GAP = { 5, 12 }           -- 시도 간격 (길 방향). 2026-12-12 사용자 "균열 4배" → 14..40 에서 줄임 (큰길 시험 12 → 49)
local ATT = 12                  -- 한 자리에서 위치·변형 바꿔 시도하는 횟수 (기존 손상·폐차에 많이 막힘)
local P_TRY = 1.0               -- 시도할 확률 (처음 0.75)
local NEAR = 30                 -- 같은 변형끼리 최소 거리 (처음 60)
local P_LONG = 0                -- 긴 금 / 거북등 (2026-12-12 사용자 "1자형 균열 없애줘" → 0.7 → 0, 긴 금 279개는 ServerStorage.Town2_RoadDamage4_ScanL_Removed 로 뺌)
if _G.RD4 then ONLY = _G.RD4.ONLY; CLIP = _G.RD4.CLIP; if _G.RD4.GAP then GAP = _G.RD4.GAP end; if _G.RD4.NEAR then NEAR = _G.RD4.NEAR end end
local MODEL_ID = 103708291094251
local TEX = { Color = 97322611692383, Normal = 101785958713683, Rough = 138534933151695 }  -- 처음 올린 112193761130963 등은 Studio 렌더에서 회색(실패 캐시) → 다시 올림
local Z0 = 0.004
local G = 1.5
local FOOT = {
	RD_ScanL_A = { {-11.25,-0.75}, {-11.25,0.75}, {-9.75,-0.75}, {-9.75,0.75}, {-8.25,-0.75}, {-8.25,0.75}, {-6.75,0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,-0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,-0.75}, {5.25,0.75}, {6.75,-0.75}, {8.25,-0.75}, {8.25,0.75}, {9.75,-0.75}, {9.75,0.75}, {11.25,-0.75}, {11.25,0.75} },
	RD_ScanL_B = { {-11.25,-0.75}, {-11.25,0.75}, {-9.75,-0.75}, {-9.75,0.75}, {-8.25,-0.75}, {-8.25,0.75}, {-6.75,-0.75}, {-6.75,0.75}, {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,-0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,-0.75}, {5.25,0.75}, {6.75,-0.75}, {6.75,0.75}, {8.25,0.75}, {9.75,-0.75}, {9.75,0.75}, {11.25,-0.75} },
	RD_ScanL_C = { {-6.75,0.75}, {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,-0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,-0.75}, {5.25,0.75}, {6.75,-0.75}, {6.75,0.75} },
	RD_ScanL_D = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,-0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,-0.75}, {5.25,0.75} },
	RD_ScanG_A = { {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25} },
	RD_ScanG_B = { {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-0.75}, {3.75,0.75} },
	RD_ScanG_C = { {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,0.75} },
	RD_ScanG_D = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-3.75}, {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-3.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-3.75}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25}, {5.25,-2.25}, {5.25,-0.75}, {5.25,0.75}, {5.25,2.25} },
	RD_ScanL_E = { {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,0.75} },
	RD_ScanL_F = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,-0.75}, {5.25,0.75} },
	RD_ScanL_G = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-0.75}, {-2.25,0.75}, {-0.75,-0.75}, {-0.75,0.75}, {0.75,-0.75}, {0.75,0.75}, {2.25,-0.75}, {2.25,0.75}, {3.75,-0.75}, {3.75,0.75}, {5.25,0.75} },
}

local SS = game:GetService("ServerStorage")
local assets = SS.Assets
local kit = assets:FindFirstChild("RoadDamage4")
if not kit then
	kit = Instance.new("Folder"); kit.Name = "RoadDamage4"
	local m = game:GetService("InsertService"):LoadAsset(MODEL_ID)
	for _, d in m:GetDescendants() do if d:IsA("MeshPart") then d.Parent = kit end end
	m:Destroy()
	for _, p in kit:GetChildren() do
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = "rbxassetid://" .. TEX.Color; sa.NormalMap = "rbxassetid://" .. TEX.Normal
		sa.RoughnessMap = "rbxassetid://" .. TEX.Rough
		sa.AlphaMode = Enum.AlphaMode.Transparency; sa.Parent = p
		p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
	end
	kit.Parent = assets
end
local K = { Long = {}, Gator = {} }
for _, p in kit:GetChildren() do
	if p:IsA("MeshPart") then
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1); p.DoubleSided = false
		table.insert(p.Name:find("ScanG") and K.Gator or K.Long, p)
	end
end
for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end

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

local props = workspace.Town2_Props
local old = props:FindFirstChild("RoadDamage4")
if old then old:Destroy() end
local out = Instance.new("Folder"); out.Name = "RoadDamage4"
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
ovP.FilterDescendantsInstances = { roadFolder, workspace.Terrain, markFolder }
local tmpQ = {}
for _, f in props:GetChildren() do
	for _, q in f:GetDescendants() do
		if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmpQ, q) end
	end
end

local rng = Random.new(SEED)
local placed, occ = {}, {}
local stat = { Long = 0, Gator = 0, rej_road = 0, rej_hit = 0, rej_occ = 0, rej_near = 0 }
local function key(x, z) return math.floor(x / G) .. "," .. math.floor(z / G) end

local function try(src, cf0, y, sc, kind)
	local p = cf0.Position
	if avoid(p) then return false end
	for _, q in placed do
		if q.name == src.Name and (Vector3.new(p.X, 0, p.Z) - q.p).Magnitude < NEAR then stat.rej_near += 1; return false end
	end
	local top = roadTop(p.X, p.Z, y)
	if not top then stat.rej_road += 1; return false end
	local cells = {}
	for _, c in FOOT[src.Name] do
		local w = cf0 * Vector3.new(c[1] * sc, 0, c[2] * sc)
		local t = roadTop(w.X, w.Z, y)
		if not t or math.abs(t - top) > 0.08 then stat.rej_road += 1; return false end
		local k = key(w.X, w.Z)
		if occ[k] then stat.rej_occ += 1; return false end
		local hits = workspace:GetPartBoundsInBox(cf0.Rotation + Vector3.new(w.X, top + 1.1, w.Z), Vector3.new(G * sc, 2.3, G * sc), ovP)
		if #hits > 0 then stat.rej_hit += 1; return false end
		table.insert(cells, k)
	end
	for _, k in cells do occ[k] = true end
	local c = src:Clone()
	c.Size = src.Size * sc
	c.CFrame = (cf0.Rotation + Vector3.new(p.X, top, p.Z)) * CFrame.new(0, Z0 * sc + c.Size.Y / 2, 0)
	c.Name = string.format("%03d_%s", #placed + 1, src.Name)
	c:SetAttribute("Road4", kind)
	c.Parent = out
	table.insert(placed, { p = Vector3.new(p.X, 0, p.Z), name = src.Name })
	stat[kind] += 1
	return true
end
local function yawCF(pos, along, jitter)
	local a = math.atan2(-along.Z, along.X) + rng:NextNumber(-jitter, jitter) + (rng:NextNumber() < 0.5 and math.pi or 0)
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
		local u = -len / 2 + rng:NextNumber(5, 40)
		while u < len / 2 - 8 do
			local pos = c0 + along * u
			local v = (ax == "x") and pos.X or pos.Z
			if (CLIP == nil or (v >= CLIP.x0 and v <= CLIP.x1)) and rng:NextNumber() < P_TRY then
				local long = rng:NextNumber() < P_LONG
				for attempt = 1, ATT do
					local src = long and K.Long[rng:NextInteger(1, #K.Long)] or K.Gator[rng:NextInteger(1, #K.Gator)]
					local q = pos + along * rng:NextNumber(-6, 6) + side * rng:NextNumber(-wd / 2 + 4, wd / 2 - 4)
					if try(src, yawCF(q, along, long and 0.35 or 0.25), y, rng:NextNumber(0.9, 1.1), long and "Long" or "Gator") then break end
				end
			end
			u += rng:NextNumber(GAP[1], GAP[2])
		end
	end
end
local restored = 0
for _, q in tmpQ do q.CanQuery = false; restored += 1 end
out.Parent = props
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 RoadDamage4")
return string.format("놓음 %d (긴 금 %d, 거북등 %d) | 버림 길밖 %d, 막힘 %d, Kit4끼리 %d, 같은 변형 가까움 %d | CanQuery 되돌림 %d",
	#out:GetChildren(), stat.Long, stat.Gator, stat.rej_road, stat.rej_hit, stat.rej_occ, stat.rej_near, restored)
