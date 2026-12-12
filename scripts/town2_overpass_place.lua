-- Town2 ⑦-8 고가도로 위 ⑦ 깔기 (포트홀·맨홀 Kit1, 자갈·파편 Kit2, 거북등 Kit4, 틈 풀 Kit10, 물웅덩이 Kit11, 램프 차선 RoadPaint6).
-- 마을 place 82342558870429. execute_luau 에 그대로 (또는 upload_luau → loadstring).
-- 땅 스크립트(town2_roaddmg*_place·nature·puddle·roadpaint)는 고치지도 다시 돌리지도 않음 — 이 스크립트 출력은 따로:
--   Workspace.Town2_Props.Overpass7/{RoadPaint, RoadDamage, RoadDamage2, RoadDamage4, Nature10, Puddles11} (다시 돌리면 Overpass7 통째로 지우고 같은 시드로 새로).
-- 대상 면 (모두 Asphalt, 2026-12-12 포장):
--   deck  = 고가도로/{동쪽|큰길|L1} 고가 데크/윗판 (폭 지역 X 40, 길이 지역 Z, 기운 것 동쪽 5.4~5.6°)
--   curve = 고가도로/갈림목 곡선 판 Union ×4 (레이캐스트로만)
--   ramp  = 오르내림/동쪽 램프 포장 (길이 지역 X 289, 폭 지역 Z 32, 4.76° 기욺) — 차선도 여기서 그림
--   link  = 길/고가 접속로 차도_0 → Kit4 거북등 + 틈 풀만
-- 놓는 법: 면 위 자리 = 그 면 레이 맞은 점, 축 = 그 면 법선 (기운 데크도 면에 붙음). 조각 모서리(Kit4 는 FOOT 칸마다)가
--   모두 같은 면 · 같은 평면(±0.02) 위여야 함 → 이음매에 뜨거나 묻힘 없음. 겹침 = 방향 맞춘 상자 GetPartBoundsInBox
--   (면·지형·페인트·Kit4 빼고) → 분리대·방호벽(밑)·신축이음·폐차·표지판·가로등·서로 겹침 금지. 신축이음 바로 옆엔 일부러 몇 개.
-- 높이: Kit1·2·4 = 면 + 0.004×배율, 차선 = +0.010, 웅덩이 = +0.016 (땅과 같음). 물웅덩이는 평평한 면만.
-- 시험: _G.OP7 = { CLIPS = { {x0=160,x1=480,z0=-1560,z1=-1512} } } 후 실행. 전체 _G.OP7 = nil. 되돌리기 _G.OP7 = { UNDO = true }.
-- 끝에 검사 숫자 (겹침·높이 어긋남·각도 어긋남) 를 돌려줌.
local SEED = 20261218
local C = {
	-- Kit1 포트홀·맨홀 (땅 town2_roaddmg_place 와 같은 무리 걷기)
	PASSES1 = 2, P_MAN = 0.08,
	-- Kit2 자갈·파편
	PASSES2 = 3, P_DEBRIS = 0.45,
	-- Kit4 거북등 (땅 GAP 5..12, ATT 12)
	GAP4 = { 5, 12 }, ATT4 = 12, NEAR4 = 30,
	-- 신축이음 옆
	P_JOINT = 0.55,
	-- 풀
	MAX_GRASS = 600, MAX_CRACK = 340, CRACK_N = { { 0, 0.15 }, { 1, 0.35 }, { 2, 0.32 }, { 3, 0.18 } },
	GUT_GAP = { 9, 30 }, P_GUT = 0.7, P_MED = 0.3, P_CLUMP = 0.3, END_KEEP = 6, SEP_CRACK = 1.3, SEP = 1.6,
	-- 웅덩이
	MAX_PUD = 90, MAX_PUD_GUT = 55, PUD_GAP = { 20, 50 }, P_PUD_GUT = 0.6, LANE_PER_1000 = 1.3, SEP_PUD = 9, SEP_PUD_GRASS = 1.2,
}
local CFG = _G.OP7 or {}
for k, v in CFG do if C[k] ~= nil then C[k] = v end end
local CLIPS = CFG.CLIPS

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local A = SS.Assets
local props = workspace.Town2_Props
local BL = workspace.Town2_Blockout
local OV = BL["고가도로"]
local Y = Vector3.yAxis
local Z0, LIFT_P, LIFT_W = 0.004, 0.010, 0.016

do local o = props:FindFirstChild("Overpass7"); if o then o:Destroy() end end
if CFG.UNDO then CHS:SetWaypoint("Overpass7 undo"); return "되돌림: Overpass7 지움" end

local out = Instance.new("Folder"); out.Name = "Overpass7"
local F = {}
for _, n in { "RoadPaint", "RoadDamage", "RoadDamage2", "RoadDamage4", "Nature10", "Puddles11" } do
	F[n] = Instance.new("Folder"); F[n].Name = n; F[n].Parent = out
end
out.Parent = props

local rng = Random.new(SEED)
local function R(a, b) return rng:NextNumber(a, b) end
local function pick(t) return t[rng:NextInteger(1, #t)] end
local function inClip(p)
	if not CLIPS then return true end
	for _, b in CLIPS do
		if p.X >= b.x0 and p.X <= b.x1 and p.Z >= b.z0 and p.Z <= b.z1 then return true end
	end
	return false
end
local function horiz(v) local h = Vector3.new(v.X, 0, v.Z); return h.Magnitude > 1e-6 and h.Unit or Vector3.xAxis end
local function rotY(v, rad) return CFrame.Angles(0, rad, 0):VectorToWorldSpace(v) end

-- ───────── 키트
local K1 = { Pot = {}, Man = {} }
for _, p in A.RoadDamage:GetChildren() do
	if p.Name:find("Pothole") then table.insert(K1.Pot, p) elseif p.Name:find("Manhole") then table.insert(K1.Man, p) end
end
local K2 = { Gravel = {}, Debris = {} }
for _, p in A.RoadDamage2:GetChildren() do
	if p.Name:find("Gravel") then table.insert(K2.Gravel, p) elseif p.Name:find("Debris") then table.insert(K2.Debris, p) end
end
local K4 = {}
for _, p in A.RoadDamage4:GetChildren() do if p.Name:find("ScanG") then table.insert(K4, p) end end
for _, t in { K1.Pot, K1.Man, K2.Gravel, K2.Debris, K4 } do table.sort(t, function(a, b) return a.Name < b.Name end) end
local KIT10, KIT11, RP6 = A.Kit10, A.Kit11, A.RoadPaint6

local G = 1.5
local FOOT = { -- town2_roaddmg4_place.lua 와 같음 (거북등만)
	RD_ScanG_A = { {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25} },
	RD_ScanG_B = { {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-0.75}, {3.75,0.75} },
	RD_ScanG_C = { {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,0.75} },
	RD_ScanG_D = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-3.75}, {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-3.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-3.75}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25}, {5.25,-2.25}, {5.25,-0.75}, {5.25,0.75}, {5.25,2.25} },
}
local HALF = { RG_Tuft_A = 1.0, RG_Tuft_B = 1.1, RG_Tuft_C = 0.85, RG_Line_A = 0.8, RG_Line_B = 0.5, RG_Dand_A = 1.0, RG_Patch_A = 1.0 }
local W_CRACK = { { "RG_Tuft_A", 0.24 }, { "RG_Tuft_B", 0.2 }, { "RG_Tuft_C", 0.14 }, { "RG_Patch_A", 0.2 }, { "RG_Dand_A", 0.1 }, { "RG_Line_B", 0.12 } }
local W_GUT = { { "RG_Line_A", 0.28 }, { "RG_Line_B", 0.24 }, { "RG_Tuft_A", 0.15 }, { "RG_Tuft_B", 0.15 }, { "RG_Dand_A", 0.1 }, { "RG_Tuft_C", 0.08 } }
local W_LANE = { { "PD_Small_A", 0.2 }, { "PD_Small_B", 0.2 }, { "PD_Mid_A", 0.17 }, { "PD_Mid_B", 0.15 }, { "PD_Large_A", 0.1 }, { "PD_Rut_A", 0.18 } }
local W_PGUT = { { "PD_Gutter_A", 0.45 }, { "PD_Gutter_B", 0.35 }, { "PD_Small_B", 0.1 }, { "PD_Mid_A", 0.1 } }
local function pickW(list, avoid)
	for _ = 1, 8 do
		local tot = 0; for _, e in list do tot += e[2] end
		local r = rng:NextNumber() * tot
		local got = list[#list][1]
		for _, e in list do r -= e[2]; if r <= 0 then got = e[1]; break end end
		if got ~= avoid then return got end
	end
	return list[1][1]
end

-- ───────── 면 모으기
-- surf = { part, kind, at(v,u) → 월드 점(윗면), along, across (월드 단위, 면 안), L, W, lanes = {{a,b}}, edges = {{v, inward, tag, u0, u1}}, joints = {u} }
local surfs, surfParts = {}, {}
local soft = {} -- 풀이 닿아도 되는 것 (방호벽 밑·분리대 밑·접속로 연석)
local function aabbHits(part)
	local cf, s = part.CFrame, part.Size
	local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2
	local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2
	if not CLIPS then return true end
	for _, b in CLIPS do
		if cf.X + hx >= b.x0 and cf.X - hx <= b.x1 and cf.Z + hz >= b.z0 and cf.Z - hz <= b.z1 then return true end
	end
	return false
end
local function across(q, top, rightV)
	-- q 의 꼭짓점 8개를 top 가운데 기준 rightV 로 투영 → [최소, 최대]
	local lo, hi = math.huge, -math.huge
	for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
		local w = q.CFrame * Vector3.new(sx * q.Size.X / 2, sy * q.Size.Y / 2, sz * q.Size.Z / 2)
		local v = (w - top.Position):Dot(rightV)
		lo = math.min(lo, v); hi = math.max(hi, v)
	end end end
	return lo, hi
end
local function freeIntervals(W, blocks, minW)
	table.sort(blocks, function(a, b) return a[1] < b[1] end)
	local res, cur = {}, -W / 2
	for _, b in blocks do
		if b[1] > cur and b[1] - cur >= minW then table.insert(res, { cur, b[1] }) end
		cur = math.max(cur, b[2])
	end
	if W / 2 - cur >= minW then table.insert(res, { cur, W / 2 }) end
	return res
end
local function addSurf(s)
	table.insert(surfs, s); table.insert(surfParts, s.part)
end
for _, f in OV:GetChildren() do
	if f:IsA("Folder") and f.Name:match("고가 데크$") then
		local top = f:FindFirstChild("윗판")
		if top and top.Material == Enum.Material.Asphalt then
			local cf, sz = top.CFrame, top.Size
			local s = { part = top, kind = "deck", L = sz.Z, W = sz.X, along = cf.LookVector, across = cf.RightVector, lanes = {}, edges = {}, joints = {},
				at = function(v, u) return cf * Vector3.new(v, sz.Y / 2, u) end, use = aabbHits(top) }
			local blocks = {}
			for _, q in f:GetChildren() do
				if q:IsA("BasePart") and q ~= top then
					if q.Name == "방호벽 밑" or q.Name == "분리대 밑" or q.Name == "방호벽" or q.Name == "분리대" then
						local lo, hi = across(q, top, cf.RightVector)
						table.insert(blocks, { lo, hi })
						if q.Name == "방호벽 밑" then
							soft[q] = true
							if hi <= 0.5 then table.insert(s.edges, { v = hi, inward = 1, tag = "Barrier" })
							elseif lo >= -0.5 then table.insert(s.edges, { v = lo, inward = -1, tag = "Barrier" }) end
						elseif q.Name == "분리대 밑" then
							soft[q] = true
							table.insert(s.edges, { v = lo, inward = -1, tag = "Median" })
							table.insert(s.edges, { v = hi, inward = 1, tag = "Median" })
						end
					elseif q.Name == "신축이음" then
						table.insert(s.joints, (q.Position - top.Position):Dot(cf.LookVector))
					end
				end
			end
			s.lanes = freeIntervals(sz.X, blocks, 3)
			addSurf(s)
		end
	end
end
for _, u in OV:GetChildren() do
	if u.Name == "갈림목 곡선 판" and u:IsA("BasePart") and u.Material == Enum.Material.Asphalt then
		local cf, sz = u.CFrame, u.Size
		addSurf({ part = u, kind = "curve", L = sz.Z, W = sz.X, along = cf.LookVector, across = cf.RightVector,
			lanes = { { -sz.X / 2, sz.X / 2 } }, edges = {}, joints = {}, at = function(v, w) return cf * Vector3.new(v, sz.Y / 2, w) end, use = aabbHits(u) })
	end
end
local RAMP = BL["오르내림"]:FindFirstChild("동쪽 램프 포장")
local under = {} -- 겹침에서 뺄 램프 밑 쐐기 (GetPartBoundsInBox 는 쐐기도 네모 상자로 봐서 램프 위를 전부 막음)
for _, n in { "동쪽 도로 램프 L0→L1", "동쪽 램프 밑", "동쪽 램프 참" } do local q = BL["오르내림"]:FindFirstChild(n); if q then table.insert(under, q) end end
local CLIFF = 2.6 -- 램프 북쪽(−Z) 가장자리로 절벽 지형이 2 쯤 들어와 있음 → 그만큼 비움
if RAMP then
	-- 판 CFrame 이 거울상(왼손 좌표)이면 면이 안팎으로 뒤집혀 그려짐(쐐기가 비치고 새까매짐) → 바른 회전으로
	do local c = RAMP.CFrame; if c.RightVector:Cross(c.UpVector):Dot(-c.LookVector) < 0 then RAMP.CFrame = CFrame.fromMatrix(c.Position, c.RightVector, c.UpVector) end end
	-- 포장 판이 쐐기보다 0.1 만 높으면 멀리서 쐐기(분홍)가 비침 → 윗면 그대로 두께 0.6, 쐐기는 0.3 내림 (한 번만)
	if not RAMP:GetAttribute("Thick") then
		local upS = RAMP.CFrame.UpVector.Y > 0 and 1 or -1
		local t0 = RAMP.Size.Y
		RAMP.Size = Vector3.new(RAMP.Size.X, 0.6, RAMP.Size.Z)
		RAMP.CFrame = RAMP.CFrame * CFrame.new(0, -upS * (0.6 - t0) / 2, 0)
		RAMP:SetAttribute("Thick", true)
		local w = BL["오르내림"]:FindFirstChild("동쪽 도로 램프 L0→L1")
		if w then w.CFrame = w.CFrame - Vector3.new(0, 0.3, 0); w:SetAttribute("Lowered", 0.3) end
	end
	local cf, sz = RAMP.CFrame, RAMP.Size
	local up = cf.UpVector.Y > 0 and 1 or -1
	local zs = cf.ZVector.Z > 0 and 1 or -1 -- v 가 +Z 쪽이면 1
	local la, lb = -sz.Z / 2 + CLIFF, sz.Z / 2 - 0.6
	if zs < 0 then la, lb = -lb, -la end
	addSurf({ part = RAMP, kind = "ramp", L = sz.X, W = sz.Z, along = cf.RightVector, across = cf.ZVector,
		zs = zs, lanes = { { la, lb } }, edges = {}, joints = {}, at = function(v, u) return cf * Vector3.new(u, up * sz.Y / 2, v) end, use = aabbHits(RAMP) })
end
local LINK = BL["길"]:FindFirstChild("고가 접속로 차도_0")
local curbs = {}
for _, d in BL["길"]:GetChildren() do if d.Name == "고가 접속로 연석" then table.insert(curbs, d); soft[d] = true end end
if LINK then
	local cf, sz = LINK.CFrame, LINK.Size
	addSurf({ part = LINK, kind = "link", L = sz.Z, W = sz.X, along = cf.LookVector, across = cf.RightVector,
		lanes = { { -sz.X / 2, sz.X / 2 } }, edges = { { v = -sz.X / 2, inward = 1, tag = "Curb" }, { v = sz.X / 2, inward = -1, tag = "Curb" } }, joints = {},
		at = function(v, u) return cf * Vector3.new(v, sz.Y / 2, u) end, use = aabbHits(LINK) })
end

for _, s in surfs do if #s.lanes == 0 then s.use = false end end

-- ───────── 레이·겹침 준비
local rpS = RaycastParams.new(); rpS.FilterType = Enum.RaycastFilterType.Include; rpS.FilterDescendantsInstances = surfParts
local function hitOn(p, part)
	local r = workspace:Raycast(Vector3.new(p.X, p.Y + 4, p.Z), Vector3.new(0, -8, 0), rpS)
	if r and (part == nil or r.Instance == part) then return r.Position, r.Normal, r.Instance end
	return nil
end
local function frameAt(pos, n, xdir)
	local vx = xdir - n * xdir:Dot(n)
	return CFrame.fromMatrix(pos, vx.Unit, n)
end
local function onPlane(fr, part, pts)
	for _, o in pts do
		local w = fr * Vector3.new(o[1], 0, o[2])
		local q = hitOn(w, part)
		if not q or math.abs((q - fr.Position):Dot(fr.UpVector)) > 0.02 then return false end
	end
	return true
end

-- CanQuery 꺼진 소품(폐차·땅 손상·풀 등)은 검사 동안만 켬. 페인트는 끈 채 두고 표시 검사 때만 따로.
local tmpQ = {}
for _, f in props:GetChildren() do
	if f ~= out and f.Name ~= "RoadPaint" then
		for _, q in f:GetDescendants() do
			if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(tmpQ, q) end
		end
	end
end
local paintQ = {}
for _, q in props.RoadPaint:GetDescendants() do
	if q:IsA("BasePart") and not q.CanQuery then q.CanQuery = true; table.insert(paintQ, q) end
end
local flat = { workspace.Terrain, props.RoadPaint, F.RoadPaint, F.RoadDamage4, F.Nature10 }
for _, n in { "RoadDamage4", "SidewalkDamage5", "SidewalkWeeds7" } do local f = props:FindFirstChild(n); if f then table.insert(flat, f) end end
if BL:FindFirstChild("길표시") then table.insert(flat, BL["길표시"]) end
local exDmg = table.clone(flat); for _, p in surfParts do table.insert(exDmg, p) end
for _, p in under do table.insert(exDmg, p) end
local opDmg = OverlapParams.new(); opDmg.FilterType = Enum.RaycastFilterType.Exclude; opDmg.FilterDescendantsInstances = exDmg
-- Kit4: 땅 RoadDamage4 는 막는 것으로 (접속로에서 땅 거북등과 겹침 방지), 자기 것은 칸(occ)으로
local op4ex = { workspace.Terrain, props.RoadPaint, F.RoadPaint, F.RoadDamage4, F.Nature10, F.Puddles11 }
for _, n in { "SidewalkDamage5", "SidewalkWeeds7" } do local f = props:FindFirstChild(n); if f then table.insert(op4ex, f) end end
if BL:FindFirstChild("길표시") then table.insert(op4ex, BL["길표시"]) end
for _, p in surfParts do table.insert(op4ex, p) end
for _, p in under do table.insert(op4ex, p) end
local op4 = OverlapParams.new(); op4.FilterType = Enum.RaycastFilterType.Exclude; op4.FilterDescendantsInstances = op4ex
local opMark = OverlapParams.new(); opMark.FilterType = Enum.RaycastFilterType.Include; opMark.FilterDescendantsInstances = { props.RoadPaint, F.RoadPaint }
local exGrass = table.clone(exDmg); table.insert(exGrass, F.Puddles11); for q in soft do table.insert(exGrass, q) end
local opGrass = OverlapParams.new(); opGrass.FilterType = Enum.RaycastFilterType.Exclude; opGrass.FilterDescendantsInstances = exGrass
local exPud = table.clone(exDmg); table.insert(exPud, F.Puddles11)
local opPud = OverlapParams.new(); opPud.FilterType = Enum.RaycastFilterType.Exclude; opPud.FilterDescendantsInstances = exPud
local function boxHit(fr, lx, lz, sx, sz, op)
	return #workspace:GetPartBoundsInBox(fr * CFrame.new(lx, 1.1, lz), Vector3.new(sx, 2.3, sz), op) > 0
end

local stat = { pot = 0, man = 0, gravel = 0, debris = 0, gator = 0, joint = 0, paint = 0, grassCrack = 0, grassEdge = 0, pudGut = 0, pudLane = 0,
	rej_plane = 0, rej_hit = 0, rej_mark = 0, rej_near = 0, rej_occ = 0, rej_grass = 0, rej_pud = 0 }
local placed = {} -- Kit1·2 {p, r, name}
local function tooNear(p, r, name, sameR)
	for _, q in placed do
		local d = (Vector3.new(p.X, 0, p.Z) - q.p).Magnitude
		if d < r + q.r then return true end
		if q.name == name and d < sameR then return true end
	end
	return false
end
local function finish(c, folder, off, tagK, tagV)
	c:SetAttribute("Off", off); c:SetAttribute(tagK, tagV)
	c.Parent = folder
end

-- ───────── 0) 램프 차선 (가장자리 흰 선 · 가운데 노란 겹선) — 땅 town2_roadpaint_place.lua 의 긴 실선 방식
do
	local CELLZ, PW, PL, TILE = 12, 0.5947, 12, 12
	local TINT_W, TINT_Y = Color3.fromRGB(236, 229, 210), Color3.fromRGB(212, 166, 56)
	local K = { Mid = {}, EndS = {}, EndE = {} }
	for _, p in RP6:GetChildren() do local k = p.Name:match("^RP_(%a+)_"); if K[k] then table.insert(K[k], p) end end
	for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end
	local last = {}
	for _, s in surfs do
		if s.kind == "ramp" then
			local up = s.part.CFrame.UpVector; if up.Y < 0 then up = -up end
			local lv = s.along
			local lines = { { s.zs * (s.W / 2 - 1.5), TINT_W }, { -s.zs * (s.W / 2 - 3.5), TINT_W }, { s.zs + 0.35, TINT_Y }, { s.zs - 0.35, TINT_Y } } -- 절벽 쪽 2 비우고 가운데 1 옮김
			for _, ln in lines do
				local len = s.L - 2
				local n = math.max(2, math.floor(len / TILE + 0.5))
				local seg = len / n
				for i = 0, n - 1 do
					local kind = (i == 0) and "EndS" or ((i == n - 1) and "EndE" or "Mid")
					local u = -len / 2 + (i + 0.5) * seg
					local c = s.at(ln[1], u)
					if inClip(c) then
						local proto
						for _ = 1, 4 do proto = pick(K[kind]); if proto ~= last[kind] then break end end
						last[kind] = proto
						local t = proto:Clone()
						t.Size = Vector3.new(1 * 0.6 / PW, 0.001, CELLZ * seg / PL)
						local vZ = -lv
						t.CFrame = CFrame.fromMatrix(c + up * LIFT_P, up:Cross(vZ), up, vZ)
						t:FindFirstChildOfClass("SurfaceAppearance").Color = ln[2]
						t:SetAttribute("RoadPaint", kind); t:SetAttribute("SrcName", ln[2] == TINT_Y and "램프 노란 선" or "램프 가장자리 선")
						t.CanQuery = true; table.insert(paintQ, t) -- 표시 검사에 잡히게 (끝에 끔)
						finish(t, F.RoadPaint, LIFT_P, "Overpass7", "Paint")
						stat.paint += 1
					end
				end
			end
		end
	end
end

-- ───────── Kit1·Kit2 놓기 (면 위 한 자리)
local function tryDecal(src, s, p, xdir, sc, kind)
	if not inClip(p) then return false end
	local sx, sz = src.Size.X * sc, src.Size.Z * sc
	local rad = math.max(sx, sz) * 0.5
	local nearR = (kind == "Man" or kind == "Pot") and rad * 0.8 + 0.6 or rad * 0.6
	if tooNear(p, nearR, src.Name, 30) then stat.rej_near += 1; return false end
	local pos, n = hitOn(p, s.part)
	if not pos then stat.rej_plane += 1; return false end
	local fr = frameAt(pos, n, xdir)
	if not onPlane(fr, s.part, { { sx * 0.45, sz * 0.45 }, { -sx * 0.45, sz * 0.45 }, { sx * 0.45, -sz * 0.45 }, { -sx * 0.45, -sz * 0.45 } }) then stat.rej_plane += 1; return false end
	if boxHit(fr, 0, 0, sx * 0.95, sz * 0.95, opDmg) then stat.rej_hit += 1; return false end
	local core = (kind == "Man" or kind == "Pot") and 0.55 or 0.35
	if boxHit(fr, 0, 0, sx * core, sz * core, opMark) then stat.rej_mark += 1; return false end
	local c = src:Clone()
	c.Size = src.Size * sc
	c.CFrame = fr * CFrame.new(0, Z0 * sc + c.Size.Y / 2, 0)
	c.Name = string.format("%03d_%s", #placed + 1, src.Name)
	c.CanQuery = true -- 다음 것들이 피하게 (끝에 끔)
	local folder = (kind == "Man" or kind == "Pot") and F.RoadDamage or F.RoadDamage2
	finish(c, folder, Z0 * sc, "Overpass7", kind)
	table.insert(placed, { p = Vector3.new(p.X, 0, p.Z), r = rad * (folder == F.RoadDamage and 0.8 or 0.6), name = src.Name })
	stat[kind:lower()] += 1
	return true
end
local function laneV(s, mode)
	-- 차로 구간 하나 고르고 v. mode: "wheel"(바퀴 자국), "man"(차로 가운데), "edge"(방호벽 쪽 1.5..4), "any"
	local tot = 0; for _, l in s.lanes do tot += l[2] - l[1] end
	local r = rng:NextNumber() * tot
	local lane = s.lanes[1]
	for _, l in s.lanes do r -= l[2] - l[1]; if r <= 0 then lane = l; break end end
	local a, b = lane[1], lane[2]
	local w = b - a
	if mode == "edge" then
		local fromA = rng:NextNumber() < 0.5
		return fromA and a + R(1.5, 4) or b - R(1.5, 4)
	elseif mode == "any" or w < 6 then
		return R(a + 2, b - 2)
	end
	local nl = math.max(1, math.floor(w / 8))
	local lw = w / nl
	local lc = a + lw * (rng:NextInteger(1, nl) - 0.5)
	if mode == "man" then return lc + R(-1.5, 1.5) end
	return lc + (rng:NextNumber() < 0.5 and -1 or 1) * R(2.2, 3.6)
end

-- ───────── Kit4 놓기
local occ, placed4, k4list = {}, {}, {}
local function key(x, z) return math.floor(x / G) .. "," .. math.floor(z / G) end
local function tryGator(src, s, p, xdir, sc)
	if not inClip(p) then return false end
	for _, q in placed4 do
		if q.name == src.Name and (Vector3.new(p.X, 0, p.Z) - q.p).Magnitude < C.NEAR4 then stat.rej_near += 1; return false end
	end
	local pos, n = hitOn(p, s.part)
	if not pos then stat.rej_plane += 1; return false end
	local fr = frameAt(pos, n, xdir)
	local cells = {}
	for _, c in FOOT[src.Name] do
		local lx, lz = c[1] * sc, c[2] * sc
		if not onPlane(fr, s.part, { { lx, lz } }) then stat.rej_plane += 1; return false end
		local w = fr * Vector3.new(lx, 0, lz)
		local k = key(w.X, w.Z)
		if occ[k] then stat.rej_occ += 1; return false end
		if boxHit(fr, lx, lz, G * sc, G * sc, op4) then stat.rej_hit += 1; return false end
		table.insert(cells, k)
	end
	for _, k in cells do occ[k] = true end
	local c = src:Clone()
	c.Size = src.Size * sc
	c.CFrame = fr * CFrame.new(0, Z0 * sc + c.Size.Y / 2, 0)
	c.Name = string.format("%03d_%s", #placed4 + 1, src.Name)
	finish(c, F.RoadDamage4, Z0 * sc, "Overpass7", "Gator")
	table.insert(placed4, { p = Vector3.new(p.X, 0, p.Z), name = src.Name })
	table.insert(k4list, { part = c, surf = s, name = src.Name, sc = sc })
	stat.gator += 1
	return true
end
local function alongX(s, jitter, flip)
	local a = horiz(s.along)
	return rotY(a, R(-jitter, jitter) + (flip and (rng:NextNumber() < 0.5 and math.pi or 0) or 0))
end

-- ───────── 1) Kit1 · 2) Kit2 · 3) Kit4 (면마다 걷기)
for si, s in surfs do
	if s.use and s.kind ~= "link" then
		-- Kit1: 무리 + 멀쩡한 구간
		for _ = 1, C.PASSES1 do
			local u = -s.L / 2 + R(2, 14)
			while u < s.L / 2 - 2 do
				local roll = rng:NextNumber()
				if roll < 0.2 then u += R(25, 55)
				else
					local n = roll < 0.45 and rng:NextInteger(1, 2) or roll < 0.8 and rng:NextInteger(2, 4) or rng:NextInteger(4, 7)
					for _ = 1, n do
						if u < s.L / 2 - 1 then
							local isMan = rng:NextNumber() < C.P_MAN
							local src = isMan and pick(K1.Man) or pick(K1.Pot)
							local v = laneV(s, isMan and "man" or (rng:NextNumber() < 0.7 and "wheel" or "any"))
							local p = s.at(v, u + R(-3, 3))
							tryDecal(src, s, p, rotY(Vector3.xAxis, R(0, math.pi * 2)), isMan and R(0.95, 1.05) or R(0.75, 1.3), isMan and "Man" or "Pot")
						end
						u += R(2, 9)
					end
					u += R(4, 20)
				end
			end
		end
		-- Kit2: 자갈·파편 (70% 방호벽 쪽)
		for _ = 1, C.PASSES2 do
			local u = -s.L / 2 + R(2, 16)
			while u < s.L / 2 - 2 do
				local roll = rng:NextNumber()
				if roll < 0.25 then u += R(25, 60)
				else
					local n = roll < 0.55 and 1 or roll < 0.85 and rng:NextInteger(2, 3) or rng:NextInteger(3, 5)
					for _ = 1, n do
						if rng:NextNumber() < 0.35 then -- 땅: 금 65% 는 뺐으므로 자갈·파편 몫만
							local isDeb = rng:NextNumber() < C.P_DEBRIS
							local v = laneV(s, rng:NextNumber() < 0.7 and "edge" or "any")
							local p = s.at(v, u + R(-4, 4))
							if isDeb then tryDecal(pick(K2.Debris), s, p, rotY(Vector3.xAxis, R(0, math.pi * 2)), R(0.8, 1.2), "Debris")
							else tryDecal(pick(K2.Gravel), s, p, rotY(Vector3.xAxis, R(0, math.pi * 2)), R(0.7, 1.3), "Gravel") end
						end
						u += R(3, 12)
					end
					u += R(5, 25)
				end
			end
		end
	end
	if si % 8 == 0 then task.wait() end
end
-- 신축이음 바로 옆 (양쪽 면에서, 이음 쪽으로 붙여)
for _, s in surfs do
	if s.use and s.kind == "deck" then
		for _, uj in s.joints do
			local sg = uj > 0 and 1 or -1
			for side = 1, 2 do
				if rng:NextNumber() < C.P_JOINT then
					local r = rng:NextNumber()
					local v = laneV(s, "wheel")
					-- side 1 = 이 데크 쪽, side 2 = 건너편 (그 자리의 면을 레이로 찾음)
					local function at(off)
						local base = s.at(v, uj)
						return base + horiz(s.along) * sg * (side == 1 and -off or off)
					end
					local ok
					if r < 0.45 then
						local src = pick(K1.Pot); local sc = R(0.75, 1.1)
						local p = at(0.6 + math.max(src.Size.X, src.Size.Z) * sc * 0.5 + R(0.05, 0.4))
						local _, _, inst = hitOn(p, nil)
						local ts = nil; for _, t in surfs do if t.part == inst then ts = t end end
						if ts then ok = tryDecal(src, ts, p, rotY(Vector3.xAxis, R(0, math.pi * 2)), sc, "Pot") end
					elseif r < 0.75 then
						local src = pick(K2.Gravel); local sc = R(0.7, 1.1)
						local p = at(0.6 + math.max(src.Size.X, src.Size.Z) * sc * 0.5 + R(0.05, 0.3))
						local _, _, inst = hitOn(p, nil)
						local ts = nil; for _, t in surfs do if t.part == inst then ts = t end end
						if ts then ok = tryDecal(src, ts, p, rotY(Vector3.xAxis, R(0, math.pi * 2)), sc, "Gravel") end
					else
						local src = pick(K4); local sc = R(0.9, 1.0)
						local p = at(0.6 + 4.6 * sc)
						local _, _, inst = hitOn(p, nil)
						local ts = nil; for _, t in surfs do if t.part == inst then ts = t end end
						if ts then ok = tryGator(src, ts, p, alongX(s, 0.2, true), sc) end
					end
					if ok then stat.joint += 1 end
				end
			end
		end
	end
end
-- Kit4 걷기 (접속로 포함)
for si, s in surfs do
	if s.use then
		local u = -s.L / 2 + R(3, 20)
		while u < s.L / 2 - 3 do
			for _ = 1, C.ATT4 do
				local p = s.at(laneV(s, "any"), u + R(-6, 6))
				if tryGator(pick(K4), s, p, alongX(s, 0.25, true), R(0.9, 1.1)) then break end
			end
			u += R(C.GAP4[1], C.GAP4[2])
		end
	end
	if si % 8 == 0 then task.wait() end
end

-- ───────── 4) 틈 풀 (균열 위 + 방호벽 밑·분리대 밑·접속로 연석 밑)
local gPlaced = {}
local function farFrom(p, list, sep)
	for _, q in list do if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < sep then return false end end
	return true
end
local function placeGrass(var, s, p, right, tag, sep)
	if not inClip(p) then return false end
	if not farFrom(p, gPlaced, sep) then stat.rej_near += 1; return false end
	local pos, n = hitOn(p, s.part)
	if not pos then stat.rej_plane += 1; return false end
	local h = HALF[var]
	local fr = frameAt(pos, n, right)
	if not onPlane(fr, s.part, { { h * 0.7, 0 }, { -h * 0.7, 0 }, { 0, h * 0.7 }, { 0, -h * 0.7 } }) then stat.rej_plane += 1; return false end
	local m = KIT10[var]:Clone()
	local lean = CFrame.fromAxisAngle(rotY(Vector3.xAxis, R(0, math.pi * 2)), math.rad(R(0, 4)))
	m:PivotTo(CFrame.new(pos) * lean * fr.Rotation)
	m:SetAttribute("Overpass7", tag)
	m.Parent = F.Nature10
	for _, part in m:GetDescendants() do
		if part:IsA("BasePart") and #workspace:GetPartsInPart(part, opGrass) > 0 then
			m:Destroy(); stat.rej_grass += 1; return false
		end
	end
	table.insert(gPlaced, Vector3.new(p.X, 0, p.Z))
	return true
end
local nGrass = 0
for i = #k4list, 2, -1 do local j = rng:NextInteger(1, i); k4list[i], k4list[j] = k4list[j], k4list[i] end -- 섞기: 상한에 걸려도 고르게
for i, k in k4list do
	local cells = FOOT[k.name]
	local tot = 0; for _, e in C.CRACK_N do tot += e[2] end
	local r = rng:NextNumber() * tot; local n = 0
	for _, e in C.CRACK_N do r -= e[2]; if r <= 0 then n = e[1]; break end end
	local got, last = 0, nil
	for _ = 1, n * 4 do
		if got >= n or nGrass >= C.MAX_CRACK then break end
		local cell = cells[rng:NextInteger(1, #cells)]
		local w = k.part.CFrame * Vector3.new((cell[1] + R(-0.5, 0.5)) * k.sc, 0, (cell[2] + R(-0.5, 0.5)) * k.sc)
		local var = pickW(W_CRACK, last)
		if placeGrass(var, k.surf, w, rotY(Vector3.xAxis, R(0, math.pi * 2)), "Crack", C.SEP_CRACK) then
			got += 1; nGrass += 1; last = var; stat.grassCrack += 1
		end
	end
	if i % 20 == 0 then task.wait() end
end
local rpCurb = RaycastParams.new(); rpCurb.FilterType = Enum.RaycastFilterType.Include; rpCurb.FilterDescendantsInstances = curbs
local cand = {}
for _, s in surfs do
	if s.use then
		for _, e in s.edges do
			local pr = e.tag == "Median" and C.P_MED or C.P_GUT
			local u = -s.L / 2 + C.END_KEEP + R(0, C.GUT_GAP[2])
			while u < s.L / 2 - C.END_KEEP do
				if rng:NextNumber() < pr then
					local k = rng:NextNumber() < C.P_CLUMP and rng:NextInteger(2, 3) or 1
					local uu = u
					for _ = 1, k do table.insert(cand, { s = s, e = e, u = uu }); uu += R(1.6, 3.2) end
				end
				u += R(C.GUT_GAP[1], C.GUT_GAP[2])
			end
		end
	end
end
for i = #cand, 2, -1 do local j = rng:NextInteger(1, i); cand[i], cand[j] = cand[j], cand[i] end
do
	local last
	for i, q in cand do
		if nGrass >= C.MAX_GRASS then break end
		local s, e = q.s, q.e
		local ok = true
		if e.tag == "Curb" then -- 연석이 있는 자리만
			local face = s.at(e.v, q.u) - s.across * e.inward * 0.5
			ok = workspace:Raycast(face + Y * 3, -Y * 6, rpCurb) ~= nil
		end
		if ok then
			local var = pickW(W_GUT, last)
			local off = HALF[var] * 0.75 + R(0, 0.4)
			local p = s.at(e.v + e.inward * off, q.u)
			local right = var:find("Line") and rotY(horiz(s.along) * (rng:NextNumber() < 0.5 and 1 or -1), math.rad(R(-6, 6))) or rotY(Vector3.xAxis, R(0, math.pi * 2))
			if placeGrass(var, s, p, right, e.tag, C.SEP) then nGrass += 1; last = var; stat.grassEdge += 1 end
		end
		if i % 40 == 0 then task.wait() end
	end
end

-- ───────── 5) 물웅덩이 (평평한 면만: 방호벽 밑 도랑 + 차로)
local pPlaced = {}
local function placePud(var, s, p, right, tag)
	if not inClip(p) then return false end
	local proto = KIT11[var]
	local sx, sz = proto.Size.X, proto.Size.Z
	if not farFrom(p, pPlaced, C.SEP_PUD + math.max(sx, sz) / 2 * 0.6) then stat.rej_near += 1; return false end
	if not farFrom(p, gPlaced, C.SEP_PUD_GRASS + math.min(sx, sz) * 0.4) then stat.rej_pud += 1; return false end
	local pos, n = hitOn(p, s.part)
	if not pos or n.Y < 0.9995 then stat.rej_plane += 1; return false end
	local fr = frameAt(pos, n, right)
	local pts = {}
	for _, a in { -0.4, 0, 0.4 } do for _, b in { -0.4, 0, 0.4 } do table.insert(pts, { a * sx, b * sz }) end end
	if not onPlane(fr, s.part, pts) then stat.rej_plane += 1; return false end
	if #workspace:GetPartBoundsInBox(fr * CFrame.new(0, 0.32, 0), Vector3.new(sx * 0.87, 0.8, sz * 0.87), opPud) > 0 then stat.rej_hit += 1; return false end
	local m = proto:Clone()
	m.CFrame = fr * CFrame.new(0, LIFT_W, 0)
	finish(m, F.Puddles11, LIFT_W, "Overpass7", tag)
	table.insert(pPlaced, Vector3.new(p.X, 0, p.Z))
	return true
end
local nPud, nGut = 0, 0
do
	local pc = {}
	for _, s in surfs do
		if s.use and s.kind ~= "link" then
			for _, e in s.edges do
				if e.tag == "Barrier" then
					local u = -s.L / 2 + 5 + R(0, C.PUD_GAP[1])
					while u < s.L / 2 - 5 do
						if rng:NextNumber() < C.P_PUD_GUT then table.insert(pc, { s = s, e = e, u = u }) end
						u += R(C.PUD_GAP[1], C.PUD_GAP[2])
					end
				end
			end
		end
	end
	for i = #pc, 2, -1 do local j = rng:NextInteger(1, i); pc[i], pc[j] = pc[j], pc[i] end
	local last
	for _, q in pc do
		if nGut >= C.MAX_PUD_GUT then break end
		local s, e = q.s, q.e
		local inward = s.across * e.inward
		for k = 1, 3 do
			local u = q.u + (k - 1) * R(3, 6) * (k % 2 == 0 and 1 or -1)
			local var = pickW(W_PGUT, last)
			local sz = KIT11[var].Size.Z
			local look = -horiz(inward) -- 지역 +Z = 방호벽 쪽 (곧은 변)
			local p, right
			if var:find("Gutter") then
				p = s.at(e.v, u) + horiz(inward) * (sz / 2 + 0.05); right = Y:Cross(look)
			else
				p = s.at(e.v, u) + horiz(inward) * (sz / 2 + R(0.2, 0.8)); right = rotY(horiz(s.along), math.rad(R(-15, 15)))
			end
			if placePud(var, s, p, right, "Gutter") then nGut += 1; nPud += 1; last = var; stat.pudGut += 1; break end
		end
	end
	local tries = {}
	for _, s in surfs do
		if s.use and s.kind ~= "link" then
			for _, l in s.lanes do
				local w = l[2] - l[1]
				if w > 8 then
					local n = math.floor(w * s.L / 1000 * C.LANE_PER_1000 + rng:NextNumber())
					for _ = 1, n do table.insert(tries, { s = s, p = s.at(R(l[1] + 3, l[2] - 3), R(-s.L / 2 + 4, s.L / 2 - 4)) }) end
				end
			end
		end
	end
	for i = #tries, 2, -1 do local j = rng:NextInteger(1, i); tries[i], tries[j] = tries[j], tries[i] end
	for _, q in tries do
		if nPud >= C.MAX_PUD then break end
		local var = pickW(W_LANE, last)
		local spread = var == "PD_Rut_A" and 4 or 12
		local right = rotY(horiz(q.s.along), math.rad(R(-spread, spread) + (rng:NextNumber() < 0.5 and 0 or 180)))
		if placePud(var, q.s, q.p, right, "Lane") then nPud += 1; last = var; stat.pudLane += 1 end
	end
end

-- ───────── 검사
-- (a) 겹침: Kit1·2·웅덩이 몸통(0.85배, 높이 +0.6)이 면·페인트·Kit4·풀 말고 다른 것에 닿는가 / 풀 파트가 허용 안 된 것에 닿는가
local ov, ovNames = 0, {}
local opChk = OverlapParams.new(); opChk.FilterType = Enum.RaycastFilterType.Exclude
for _, fo in { F.RoadDamage, F.RoadDamage2, F.Puddles11 } do
	for _, c in fo:GetChildren() do
		opChk.FilterDescendantsInstances = { table.unpack(exDmg) }
		opChk:AddToFilter(c)
		-- 바닥 −0.05 (신축이음 윗면 잡힘) ~ 위 +0.6
		local hits = workspace:GetPartBoundsInBox(c.CFrame * CFrame.new(0, 0.3, 0), Vector3.new(c.Size.X * 0.85, c.Size.Y + 0.7, c.Size.Z * 0.85), opChk)
		if #hits > 0 then ov += 1; if #ovNames < 10 then table.insert(ovNames, c.Name .. " ↔ " .. hits[1]:GetFullName()) end end
	end
end
local ovG = 0
for _, m in F.Nature10:GetChildren() do
	for _, part in m:GetDescendants() do
		if part:IsA("BasePart") and #workspace:GetPartsInPart(part, opGrass) > 0 then ovG += 1; break end
	end
end
-- (b) 높이·각도: 바닥 가운데를 면에 레이 → (바닥 − 면)·법선 − Off, 윗축 ↔ 법선 각도
local maxDH, maxAng, nTilt, nChk, noSurf = 0, 0, 0, 0, 0
for _, fo in { F.RoadPaint, F.RoadDamage, F.RoadDamage2, F.RoadDamage4, F.Puddles11 } do
	for _, c in fo:GetChildren() do
		local bottom = c.CFrame * Vector3.new(0, -c.Size.Y / 2, 0)
		if fo == F.Puddles11 or fo == F.RoadPaint then bottom = c.Position end
		local pos, n = hitOn(bottom, nil)
		if pos then
			nChk += 1
			local d = (bottom - pos):Dot(n) - (c:GetAttribute("Off") or 0)
			maxDH = math.max(maxDH, math.abs(d))
			local ang = math.deg(math.acos(math.clamp(c.CFrame.UpVector:Dot(n), -1, 1)))
			maxAng = math.max(maxAng, ang)
			if n.Y < 0.999 then nTilt += 1 end
		else noSurf += 1 end
	end
end

for _, q in tmpQ do q.CanQuery = false end
for _, q in paintQ do q.CanQuery = false end
for _, fo in { F.RoadDamage, F.RoadDamage2 } do for _, c in fo:GetChildren() do c.CanQuery = false end end
CHS:SetWaypoint("Town2 Overpass7")
local nUse = 0; for _, s in surfs do if s.use then nUse += 1 end end
return string.format(
	"면 %d/%d | 차선 %d · 포트홀 %d · 맨홀 %d · 자갈 %d · 파편 %d · 거북등 %d (이음 옆 %d) · 풀 %d (균열 %d, 가장자리 %d) · 웅덩이 %d (도랑 %d, 차로 %d)\n" ..
	"검사: 겹침 Kit1·2·물 %d, 풀 %d | 높이 어긋남 최대 %.4f, 각도 어긋남 최대 %.2f° (기운 면 위 %d개, 검사 %d, 면 못 찾음 %d)\n" ..
	"버림: 면밖·평면 %d, 막힘 %d, 표시 %d, 가까움 %d, Kit4 칸 %d, 풀 막힘 %d, 웅덩이-풀 %d",
	nUse, #surfs, stat.paint, stat.pot, stat.man, stat.gravel, stat.debris, stat.gator, stat.joint, #F.Nature10:GetChildren(), stat.grassCrack, stat.grassEdge,
	#F.Puddles11:GetChildren(), stat.pudGut, stat.pudLane,
	ov, ovG, maxDH, maxAng, nTilt, nChk, noSurf,
	stat.rej_plane, stat.rej_hit, stat.rej_mark, stat.rej_near, stat.rej_occ, stat.rej_grass, stat.rej_pud) .. "\n" .. table.concat(ovNames, "\n")
