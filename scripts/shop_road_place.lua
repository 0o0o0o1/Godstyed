-- 상가맵(상점 지구 place 76856589378956) 도로에 Town2 도로 키트 깔기 — 0-20 절.
-- 원본: town2_roaddmg_place(Kit1) · town2_roaddmg2_place(Kit2) · town2_roaddmg4_place(Kit4) · town2_roadpaint_place(Kit6)
--       · town2_nature_place(Kit10) · town2_puddle_place(Kit11). 놓는 규칙은 그대로, 길 찾기만 상가 구조로 바꿈.
-- 상가 도로: Workspace.Map.road 의 모델(Road_4Lane·Road_4Lane2·Intersection_*·Road_2Lane_Curve15) — 차도 = Asphalt 파트 "Road"
--   (윗면 191.5, 일부 15° 돌아감), 연석 "Curb" (윗면 192.5), 페인트 = SurfaceWear.CenterDash/SideLineWorn, StopLine(Texture),
--   커브 Dressing.CenterDash. 가장자리 선(SideLine, 투명 1)은 안 보여서 안 건드림. Map.Boundary.Avenues(벽 밖 길)는 대상 아님.
-- 실행 (Studio 상가 place, execute_luau):
--   (폐차 키트는 먼저 scripts/shop_wrecks_setup.lua) _G.SR = { KITS = { "WR", "RD1", "RD2", "RD4", "RP6", "NP10", "PD11" }, CLIP = { x0 = 5040, x1 = 5096, z0 = 262, z1 = 751 } }
--   KITS 순서대로 돎 (뒤 키트가 앞 키트 결과를 피함). CLIP nil = 전체. UNDO = true 면 KITS 의 결과만 지우고(페인트는 되돌림) 끝.
-- 결과: Workspace.ShopRoadProps.<RoadDamage|RoadDamage2|RoadDamage4|RoadPaint|Nature10|Puddles11>. 원래 페인트는
--   ServerStorage.Shop_PaintReplaced (자식 ObjectValue OrigParent). 키트 원본은 ServerStorage.Assets.<RoadDamage…|Kit10|Kit11>.
assert(game.PlaceId == 76856589378956, "상가맵(상점 지구) place 가 아님 — 중단")
local CFG = _G.SR or {}
local CLIP = CFG.CLIP
local KITS = CFG.KITS or { "WR", "RD1", "RD2", "RD4", "RP6", "NP10", "PD11" }

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local IS = game:GetService("InsertService")
local Y = Vector3.yAxis
local assets = SS:FindFirstChild("Assets") or Instance.new("Folder", SS)
assets.Name = "Assets"
local props = workspace:FindFirstChild("ShopRoadProps")
if not props then props = Instance.new("Folder"); props.Name = "ShopRoadProps"; props.Parent = workspace end
local MAP = workspace.Map
local MAPROAD, MAPWALK = MAP.road, MAP.walk
local function tid(n) return "rbxassetid://" .. n end

-- ───────── 키트 준비 (마을 place ServerStorage.Assets 설정과 같게) ─────────
local function loadKit(name, id, tex, extra)
	local kit = assets:FindFirstChild(name)
	if kit then return kit end
	kit = Instance.new("Folder"); kit.Name = name; kit:SetAttribute("AssetId", id)
	local m = IS:LoadAsset(id)
	for _, d in m:GetDescendants() do if d:IsA("MeshPart") then d.Parent = kit end end
	m:Destroy()
	for _, p in kit:GetChildren() do
		for _, c in p:GetChildren() do c:Destroy() end
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = tid(tex[1]); sa.NormalMap = tid(tex[2]); sa.RoughnessMap = tid(tex[3])
		if tex[4] then sa.MetalnessMap = tid(tex[4]) end
		sa.AlphaMode = Enum.AlphaMode.Transparency; sa.Parent = p
		p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1); p.DoubleSided = false
	end
	if extra then extra(kit) end
	kit.Parent = assets
	return kit
end
local KIT10_PIV = { -- 마을 Assets.Kit10: 모델 피벗(뿌리)의 파트 기준 위치, 파트 크기
	RG_Tuft_A = { Vector3.new(0.0118, -0.7472, -0.1494), Vector3.new(2.0127, 1.6211, 1.9564) },
	RG_Tuft_B = { Vector3.new(-0.0388, -0.4354, 0.1697), Vector3.new(1.5094, 0.9842, 2.3492) },
	RG_Tuft_C = { Vector3.new(0.1377, -0.8436, 0.0377), Vector3.new(2.1007, 1.8197, 1.7237) },
	RG_Dand_A = { Vector3.new(0.0892, -0.2411, -0.1147), Vector3.new(2.0464, 0.6239, 2.0987) },
	RG_Line_A = { Vector3.new(-0.0676, -0.4711, -0.0097), Vector3.new(3.9970, 1.0560, 1.6212) },
	RG_Line_B = { Vector3.new(0.0793, -0.3918, -0.1614), Vector3.new(2.4543, 0.8965, 1.0009) },
	RG_Patch_A = { Vector3.new(0.0876, -0.5827, 0.0565), Vector3.new(2.5330, 1.3152, 2.0493) },
}
local KIT11_SIZE = {
	PD_Gutter_A = Vector3.new(12.6, 0.001, 2.3636), PD_Gutter_B = Vector3.new(16.6, 0.001, 2.669),
	PD_Large_A = Vector3.new(11.4, 0.001, 6.8378), PD_Mid_A = Vector3.new(8.1, 0.001, 5.5643),
	PD_Mid_B = Vector3.new(8.6065, 0.001, 6.3), PD_Rut_A = Vector3.new(11.1, 0.001, 7.1529),
	PD_Small_A = Vector3.new(5.7, 0.001, 4.2), PD_Small_B = Vector3.new(5.5643, 0.001, 4.0158),
}
-- 상가 아스팔트(짙은 푸른 회색)에 맞춘 SA 색 — 마을 그대로(흰색)면 포트홀·배수구 테두리가 밝은 갈색 띠로 튐 (2026-12-15 화면 확인)
local SHOP_TINT = Color3.new(0.74, 0.76, 0.86)
local function tintKit(kit) for _, d in kit:GetDescendants() do if d:IsA("SurfaceAppearance") then d.Color = SHOP_TINT end end end
local function kitRD1() return loadKit("RoadDamage", 85575469019598, { 74119151268226, 120771528652551, 106601761171090, 101650638414601 }, tintKit) end
local function kitRD2() return loadKit("RoadDamage2", 87334523264473, { 108134236156555, 73673434524916, 137803541186487, 77051305453442 }, tintKit) end
local function kitRD4() return loadKit("RoadDamage4", 103708291094251, { 97322611692383, 101785958713683, 138534933151695 }) end
local function kitRP6() return loadKit("RoadPaint6", 83315803494801, { 126065911713552, 107115698106393, 111293103250909 }) end
local function kitK10()
	return loadKit("Kit10", 136972920828735, { 100445979784531, 129247714631631, 107682140192189 }, function(kit)
		kit:SetAttribute("LeanLocal", "-X")
		for _, p in kit:GetChildren() do
			local t = KIT10_PIV[p.Name]
			if not t then p:Destroy() -- 어린 나무 Sap_* 등 (사용자: 안 씀)
			else
				p.Size = t[2]
				local m = Instance.new("Model"); m.Name = p.Name
				p.CFrame = CFrame.new(); p.Parent = m
				m.WorldPivot = p.CFrame * CFrame.new(t[1])
				m.Parent = kit
			end
		end
	end)
end
local function kitK11()
	-- 2026-12-22 흙탕물: 옛 Color 115647557685650 · Roughness 90816191697624 → puddle_mud_tweak.py
	return loadKit("Kit11", 123400600240010, { 71669208262912, 109106665423712, 99380984032213 }, function(kit)
		for _, p in kit:GetChildren() do
			if KIT11_SIZE[p.Name] then
				p.Size = KIT11_SIZE[p.Name]; p.Material = Enum.Material.Plastic; p.Color = Color3.fromRGB(163, 162, 165)
			else p:Destroy() end
		end
	end)
end

-- ───────── 상가 도로 모으기 ─────────
local roadParts, nonMark = {}, {}
local markSet = {}
local function isPaintSrc(d)
	if not d:IsA("BasePart") then return false end
	local pn = d.Parent and d.Parent.Name
	if pn == "SurfaceWear" then return true end
	if d.Name == "StopLine" then return true end
	if pn == "Dressing" and d.Name == "CenterDash" then return true end
	if d.Name == "SideLine" and d:IsA("MeshPart") then return true end -- 커브 가장자리 선 (보임, 바꾸지는 않음)
	return false
end
for _, d in MAPROAD:GetDescendants() do
	if d:IsA("BasePart") then
		if isPaintSrc(d) then markSet[d] = true
		else
			if d.Transparency < 0.99 then table.insert(nonMark, d) end -- 투명 SideLine(0.05 위) 이 레이를 막지 않게
			if d.Name == "Road" and d.Material == Enum.Material.Asphalt then table.insert(roadParts, d) end
		end
	end
end
for _, d in MAPWALK:GetDescendants() do if d:IsA("BasePart") then table.insert(nonMark, d) end end
local function isMark(q)
	if markSet[q] then return true end
	local rp = props:FindFirstChild("RoadPaint")
	return rp ~= nil and q:IsDescendantOf(rp)
end
-- 길 하나 = {이름, 가운데 c0(y=윗면), 길 방향 along, 옆 side, 길이 len, 폭 wd(연석 안쪽), 윗면 y}
local ROADS = {}
for _, m in MAPROAD:GetChildren() do
	local parts = {}
	for _, d in m:GetChildren() do if d:IsA("BasePart") and d.Name == "Road" and d.Material == Enum.Material.Asphalt then table.insert(parts, d) end end
	if #parts > 0 then
		local big = parts[1]
		for _, d in parts do if d.Size.X * d.Size.Z > big.Size.X * big.Size.Z then big = d end end
		local cf = big.CFrame
		local along = (big.Size.Z >= big.Size.X) and cf.LookVector or cf.RightVector
		along = Vector3.new(along.X, 0, along.Z).Unit
		local side = Y:Cross(along)
		local u0, u1, v0, v1, top = math.huge, -math.huge, math.huge, -math.huge, -math.huge
		for _, d in parts do
			top = math.max(top, d.Position.Y + d.Size.Y / 2)
			for _, sx in { -0.5, 0.5 } do for _, sz in { -0.5, 0.5 } do
				local w = d.CFrame * Vector3.new(sx * d.Size.X, 0, sz * d.Size.Z) - cf.Position
				local u, v = w:Dot(along), w:Dot(side)
				u0 = math.min(u0, u); u1 = math.max(u1, u); v0 = math.min(v0, v); v1 = math.max(v1, v)
			end end
		end
		local c0 = Vector3.new(cf.X, top, cf.Z) + along * ((u0 + u1) / 2) + side * ((v0 + v1) / 2)
		table.insert(ROADS, { model = m, name = m.Name, c0 = c0, along = along, side = side, len = u1 - u0, wd = v1 - v0, y = top, inter = m.Name:find("Intersection") ~= nil })
	end
end
local function inClip(p)
	return not CLIP or (p.X >= CLIP.x0 and p.X <= CLIP.x1 and p.Z >= CLIP.z0 and p.Z <= CLIP.z1)
end
local rpRoad = RaycastParams.new(); rpRoad.FilterType = Enum.RaycastFilterType.Include; rpRoad.FilterDescendantsInstances = roadParts
local function roadTop(x, z, y)
	local r = workspace:Raycast(Vector3.new(x, y + 20, z), Vector3.new(0, -40, 0), rpRoad)
	return r and r.Position.Y or nil
end
-- 차도·연석·보도·지형 (페인트 빼고): 위에서 쏴 처음 맞는 것
local gAll = table.clone(nonMark); table.insert(gAll, workspace.Terrain)
local rpAll = RaycastParams.new(); rpAll.FilterType = Enum.RaycastFilterType.Include; rpAll.FilterDescendantsInstances = gAll
local roadSet = {}; for _, d in roadParts do roadSet[d] = true end
local function curbFace(base, inward, top)
	local start = base + inward * 4
	for i = 0, 40 do
		local q = start - inward * (i * 0.25)
		local r = workspace:Raycast(Vector3.new(q.X, top + 6, q.Z), Vector3.new(0, -10, 0), rpAll)
		if r and r.Position.Y > top + 0.25 then return q + inward * 0.125 end
	end
	return nil
end
-- 겹침 검사에서 빼는 것 (표시용·투명 트리거)
local SKIP = { workspace.Terrain, workspace:FindFirstChild("RaidSpawns"), workspace:FindFirstChild("RaidExits"), MAP.Boundary:FindFirstChild("Blockers") }
local function ignorable(q) return q.Transparency >= 0.99 and not isMark(q) end
local function aabb(d, pad)
	local cf, s = d.CFrame, d.Size
	local hx = math.abs(cf.RightVector.X) * s.X / 2 + math.abs(cf.UpVector.X) * s.Y / 2 + math.abs(cf.LookVector.X) * s.Z / 2 + pad
	local hz = math.abs(cf.RightVector.Z) * s.X / 2 + math.abs(cf.UpVector.Z) * s.Y / 2 + math.abs(cf.LookVector.Z) * s.Z / 2 + pad
	local hy = math.abs(cf.RightVector.Y) * s.X / 2 + math.abs(cf.UpVector.Y) * s.Y / 2 + math.abs(cf.LookVector.Y) * s.Z / 2
	return { x0 = cf.X - hx, x1 = cf.X + hx, z0 = cf.Z - hz, z1 = cf.Z + hz, y1 = cf.Y + hy }
end
local function newOut(name)
	local o = props:FindFirstChild(name); if o then o:Destroy() end
	local f = Instance.new("Folder"); f.Name = name
	return f
end
local function ovExclude(list)
	local p = OverlapParams.new(); p.FilterType = Enum.RaycastFilterType.Exclude
	local t = {}
	for _, x in SKIP do if x then table.insert(t, x) end end
	for _, x in list do if x then table.insert(t, x) end end
	p.FilterDescendantsInstances = t
	return p
end
local function walkRoads(fn) for _, r in ROADS do fn(r) end end

-- ───────── Kit1 포트홀·맨홀 (town2_roaddmg_place) ─────────
local function runRD1()
	local kit = kitRD1()
	local Z0 = 0.004
	local POT, MAN = {}, {}
	for _, p in kit:GetChildren() do
		if p.Name:find("Pothole") then table.insert(POT, p) elseif p.Name:find("Manhole") then table.insert(MAN, p) end
	end
	table.sort(POT, function(a, b) return a.Name < b.Name end); table.sort(MAN, function(a, b) return a.Name < b.Name end)
	local out = newOut("RoadDamage")
	local ovP = ovExclude({ out, table.unpack(roadParts) })
	local function blocked(cf, sx, sz, core)
		for _, q in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.1, 0), Vector3.new(sx, 2.3, sz), ovP) do
			if isMark(q) then if core then return true end
			elseif not ignorable(q) then return true end
		end
		return false
	end
	local rng = Random.new(20261212)
	local placed = {}
	local st = { pot = 0, man = 0, road = 0, hit = 0, mark = 0, near = 0 }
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
		local sx, sz = src.Size.X * scale, src.Size.Z * scale
		local rad = math.max(sx, sz) * 0.5
		if tooNear(p, rad * 0.8, src.Name) then st.near += 1; return false end
		local cf0 = CFrame.new(x, 0, z) * CFrame.Angles(0, yaw, 0)
		local top = roadTop(x, z, y)
		if not top then st.road += 1; return false end
		for _, o in { { 0.5, 0.5 }, { -0.5, 0.5 }, { 0.5, -0.5 }, { -0.5, -0.5 } } do
			local w = cf0 * Vector3.new(o[1] * sx * 0.9, 0, o[2] * sz * 0.9)
			local t = roadTop(w.X, w.Z, y)
			if not t or math.abs(t - top) > 0.06 then st.road += 1; return false end
		end
		local cf = CFrame.new(x, top, z) * CFrame.Angles(0, yaw, 0)
		if blocked(cf, sx * 0.95, sz * 0.95, false) then st.hit += 1; return false end
		if blocked(cf, sx * 0.55, sz * 0.55, true) then st.mark += 1; return false end
		local c = src:Clone()
		c.Size = src.Size * scale
		c.CFrame = cf * CFrame.new(0, Z0 * scale + c.Size.Y / 2, 0)
		c.Name = string.format("%03d_%s", #placed + 1, src.Name)
		c:SetAttribute("Road", "")
		c.Parent = out
		table.insert(placed, { p = p, r = rad, name = src.Name })
		return true
	end
	walkRoads(function(r)
		local along, side, c0, len, wd, y = r.along, r.side, r.c0, r.len, r.wd, r.y
		for pass = 1, 2 do
			local u = -len / 2 + rng:NextNumber(4, 20)
			while u < len / 2 - 4 do
				local pos = c0 + along * u
				local roll = rng:NextNumber()
				if roll < 0.2 then u += rng:NextNumber(25, 55)
				else
					local n = roll < 0.45 and rng:NextInteger(1, 2) or roll < 0.8 and rng:NextInteger(2, 4) or rng:NextInteger(4, 7)
					for k = 1, n do
						if inClip(pos) then
							local isMan = rng:NextNumber() < 0.14
							local src = isMan and MAN[rng:NextInteger(1, #MAN)] or POT[rng:NextInteger(1, #POT)]
							local lanes = math.max(2, math.floor(wd / 12))
							local lw = wd / lanes
							local lc = -wd / 2 + lw * (rng:NextInteger(1, lanes) - 0.5)
							local v
							if isMan then v = lc + rng:NextNumber(-1.5, 1.5)
							elseif rng:NextNumber() < 0.7 then v = lc + (rng:NextNumber() < 0.5 and -1 or 1) * rng:NextNumber(2.2, 3.6)
							else v = rng:NextNumber(-wd / 2 + 2, wd / 2 - 2) end
							local q = pos + along * rng:NextNumber(-3, 3) + side * v
							local scale = isMan and rng:NextNumber(0.95, 1.05) or rng:NextNumber(0.75, 1.3)
							if try(src, q.X, q.Z, y, rng:NextNumber(0, math.pi * 2), scale) then
								if isMan then st.man += 1 else st.pot += 1 end
							end
						end
						u += rng:NextNumber(2, 9)
						pos = c0 + along * u
					end
					u += rng:NextNumber(4, 20)
				end
			end
		end
	end)
	out.Parent = props
	return string.format("RD1 %d (포트홀 %d 맨홀 %d) 버림 길밖%d 막힘%d 표시%d 가까움%d", #out:GetChildren(), st.pot, st.man, st.road, st.hit, st.mark, st.near)
end

-- ───────── Kit2 배수구·자갈·파편 (town2_roaddmg2_place, 금은 사용자 결정으로 안 씀) ─────────
local function runRD2()
	local kit = kitRD2()
	local DRAIN_CURB, DRAIN_LIFT, GRATE_D, Z0 = 1, 0.03, 0.6, 0.004
	local DRAIN_YMAX = { RD_Drain_A = 1.33, RD_Drain_B = 1.31, RD_Drain_C = 1.24, RD_Drain_D = 1.15 }
	local K = { Drain = {}, Gravel = {}, Debris = {} }
	for _, p in kit:GetChildren() do
		local n = p.Name
		if n:find("Drain") then table.insert(K.Drain, p) elseif n:find("Gravel") then table.insert(K.Gravel, p) elseif n:find("Debris") then table.insert(K.Debris, p) end
	end
	for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end
	local out = newOut("RoadDamage2")
	local ovP = ovExclude({ out, table.unpack(roadParts) })
	local function blocked(cf, sx, sz, core)
		for _, q in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.1, 0), Vector3.new(sx, 2.3, sz), ovP) do
			if isMark(q) then if core then return true end
			elseif not ignorable(q) then return true end
		end
		return false
	end
	local rng = Random.new(20261213)
	local placed = {}
	local st = { Drain = 0, Gravel = 0, Debris = 0, road = 0, hit = 0, mark = 0, near = 0, nocurb = 0 }
	local function tooNear(p, r, name, sameR)
		for _, q in placed do
			local d = (Vector3.new(p.X, 0, p.Z) - Vector3.new(q.p.X, 0, q.p.Z)).Magnitude
			if d < r + q.r then return true end
			if q.name == name and d < sameR then return true end
		end
		return false
	end
	local function try(src, cf0, y, scale, kind, drainIn)
		local p = cf0.Position
		local sx, sz = src.Size.X * scale, src.Size.Z * scale
		local rad = math.max(sx, sz) * 0.5
		if tooNear(p, rad * 0.6, src.Name, kind == "Drain" and 45 or 30) then st.near += 1; return false end
		local top = roadTop(p.X, p.Z, y)
		if not top then st.road += 1; return false end
		for _, o in { { 0.5, 0.5 }, { -0.5, 0.5 }, { 0.5, -0.5 }, { -0.5, -0.5 } } do
			local w = cf0 * Vector3.new(o[1] * sx * 0.9, 0, o[2] * sz * 0.9)
			if not (drainIn and (w - p):Dot(drainIn) < 0) then
				local t = roadTop(w.X, w.Z, y)
				if not t or math.abs(t - top) > 0.06 then st.road += 1; return false end
			end
		end
		local cf = cf0.Rotation + Vector3.new(p.X, top, p.Z)
		local bcf, bsz = cf, sz * 0.95
		if drainIn then bcf = cf + drainIn * 0.4; bsz = sz - 0.8 end
		if blocked(bcf, sx * 0.95, bsz, false) then st.hit += 1; return false end
		-- 상가 가장자리 선은 연석에 붙어 있어(0.2) 배수구 쇠살이 늘 선 위 → 배수구는 표시 검사 안 함 (표시보다 위에 그려짐)
		if not drainIn and blocked(cf, sx * 0.35, sz * 0.35, true) then st.mark += 1; return false end
		local c = src:Clone()
		c.Size = src.Size * scale
		c.CFrame = cf * CFrame.new(0, Z0 * scale + (kind == "Drain" and DRAIN_LIFT or 0) + c.Size.Y / 2, 0)
		c.Name = string.format("%03d_%s", #placed + 1, src.Name)
		c:SetAttribute("Road2", kind)
		c.Parent = out
		table.insert(placed, { p = p, r = rad * 0.6, name = src.Name })
		st[kind] += 1
		return true
	end
	local function pick(t) return t[rng:NextInteger(1, #t)] end
	local function yawCF(pos, along, jitter)
		return CFrame.new(pos) * CFrame.Angles(0, math.atan2(-along.Z, along.X) + rng:NextNumber(-jitter, jitter), 0)
	end
	walkRoads(function(r)
		local along, side, c0, len, wd, y = r.along, r.side, r.c0, r.len, r.wd, r.y
		for _, sg in { -1, 1 } do
			local u = -len / 2 + rng:NextNumber(6, 50)
			while u < len / 2 - 6 do
				local src = pick(K.Drain)
				local sc = rng:NextNumber(0.95, 1.05)
				local outward = side * sg
				local depth = src.Size.Z * sc
				local pos = c0 + along * u + outward * (wd / 2 - GRATE_D + DRAIN_YMAX[src.Name] * sc - depth / 2)
				if inClip(pos) and rng:NextNumber() > 0.3 then
					-- 연석이 있는 가장자리만 (교차로 입구 등 연석 없는 변 버림)
					local face = curbFace(c0 + along * u + outward * (wd / 2), -outward, y)
					if face and math.abs((face - (c0 + along * u)):Dot(outward) - wd / 2) < 0.6 then
						local vX = along
						if vX:Cross(Y):Dot(outward) * DRAIN_CURB < 0 then vX = -along end
						try(src, CFrame.fromMatrix(pos, vX, Y), y, sc, "Drain", -outward)
					else st.nocurb += 1 end
				end
				u += rng:NextNumber(40, 110)
			end
		end
		for pass = 1, 3 do
			local u = -len / 2 + rng:NextNumber(4, 25)
			while u < len / 2 - 4 do
				local roll = rng:NextNumber()
				if roll < 0.25 then u += rng:NextNumber(25, 60)
				else
					local n = roll < 0.55 and 1 or roll < 0.85 and rng:NextInteger(2, 3) or rng:NextInteger(3, 5)
					for k = 1, n do
						local pos = c0 + along * (u + rng:NextNumber(-4, 4))
						if inClip(pos) then
							local t = rng:NextNumber()
							local edgeV = (rng:NextNumber() < 0.5 and -1 or 1) * (wd / 2 - rng:NextNumber(1.5, 4))
							local anyV = rng:NextNumber(-wd / 2 + 2.5, wd / 2 - 2.5)
							if t < 0.65 then -- 금 자리 (안 씀, 원본과 같은 흐름)
							elseif t < 0.84 then
								try(pick(K.Gravel), yawCF(pos + side * (rng:NextNumber() < 0.7 and edgeV or anyV), along, math.pi), y, rng:NextNumber(0.7, 1.3), "Gravel")
							else
								try(pick(K.Debris), yawCF(pos + side * (rng:NextNumber() < 0.7 and edgeV or anyV), along, math.pi), y, rng:NextNumber(0.8, 1.2), "Debris")
							end
						end
						u += rng:NextNumber(3, 12)
					end
					u += rng:NextNumber(5, 25)
				end
			end
		end
	end)
	out.Parent = props
	return string.format("RD2 %d (배수구 %d 자갈 %d 파편 %d) 버림 길밖%d 막힘%d 표시%d 가까움%d 연석없음%d", #out:GetChildren(), st.Drain, st.Gravel, st.Debris, st.road, st.hit, st.mark, st.near, st.nocurb)
end

-- ───────── Kit4 실사 거북등 균열 (town2_roaddmg4_place, 긴 금은 사용자 결정으로 안 씀) ─────────
local FOOT4 = {
	RD_ScanG_A = { {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25} },
	RD_ScanG_B = { {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-0.75}, {3.75,0.75} },
	RD_ScanG_C = { {-3.75,-0.75}, {-3.75,0.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,0.75} },
	RD_ScanG_D = { {-5.25,-0.75}, {-5.25,0.75}, {-3.75,-3.75}, {-3.75,-2.25}, {-3.75,-0.75}, {-3.75,0.75}, {-3.75,2.25}, {-2.25,-3.75}, {-2.25,-2.25}, {-2.25,-0.75}, {-2.25,0.75}, {-2.25,2.25}, {-2.25,3.75}, {-0.75,-3.75}, {-0.75,-2.25}, {-0.75,-0.75}, {-0.75,0.75}, {-0.75,2.25}, {-0.75,3.75}, {0.75,-3.75}, {0.75,-2.25}, {0.75,-0.75}, {0.75,0.75}, {0.75,2.25}, {0.75,3.75}, {2.25,-3.75}, {2.25,-2.25}, {2.25,-0.75}, {2.25,0.75}, {2.25,2.25}, {3.75,-3.75}, {3.75,-2.25}, {3.75,-0.75}, {3.75,0.75}, {3.75,2.25}, {5.25,-2.25}, {5.25,-0.75}, {5.25,0.75}, {5.25,2.25} },
}
local function runRD4()
	local kit = kitRD4()
	local GAP, ATT, NEAR, G, Z0 = { 5, 12 }, 12, 30, 1.5, 0.004
	local Gator = {}
	for _, p in kit:GetChildren() do if p.Name:find("ScanG") then table.insert(Gator, p) end end
	table.sort(Gator, function(a, b) return a.Name < b.Name end)
	local out = newOut("RoadDamage4")
	local ovP = ovExclude({ out, table.unpack(roadParts) })
	local rng = Random.new(20261215)
	local placed, occ = {}, {}
	local st = { n = 0, road = 0, hit = 0, occ = 0, near = 0 }
	local function key(x, z) return math.floor(x / G) .. "," .. math.floor(z / G) end
	local function try(src, cf0, y, sc)
		local p = cf0.Position
		for _, q in placed do
			if q.name == src.Name and (Vector3.new(p.X, 0, p.Z) - q.p).Magnitude < NEAR then st.near += 1; return false end
		end
		local top = roadTop(p.X, p.Z, y)
		if not top then st.road += 1; return false end
		local cells = {}
		for _, c in FOOT4[src.Name] do
			local w = cf0 * Vector3.new(c[1] * sc, 0, c[2] * sc)
			local t = roadTop(w.X, w.Z, y)
			if not t or math.abs(t - top) > 0.08 then st.road += 1; return false end
			local k = key(w.X, w.Z)
			if occ[k] then st.occ += 1; return false end
			for _, q in workspace:GetPartBoundsInBox(cf0.Rotation + Vector3.new(w.X, top + 1.1, w.Z), Vector3.new(G * sc, 2.3, G * sc), ovP) do
				if not isMark(q) and not ignorable(q) then st.hit += 1; return false end
			end
			table.insert(cells, k)
		end
		for _, k in cells do occ[k] = true end
		local c = src:Clone()
		c.Size = src.Size * sc
		c.CFrame = (cf0.Rotation + Vector3.new(p.X, top, p.Z)) * CFrame.new(0, Z0 * sc + c.Size.Y / 2, 0)
		c.Name = string.format("%03d_%s", #placed + 1, src.Name)
		c:SetAttribute("Road4", "Gator")
		c.Parent = out
		table.insert(placed, { p = Vector3.new(p.X, 0, p.Z), name = src.Name })
		st.n += 1
		return true
	end
	local function yawCF(pos, along, jitter)
		local a = math.atan2(-along.Z, along.X) + rng:NextNumber(-jitter, jitter) + (rng:NextNumber() < 0.5 and math.pi or 0)
		return CFrame.new(pos) * CFrame.Angles(0, a, 0)
	end
	walkRoads(function(r)
		local along, side, c0, len, wd, y = r.along, r.side, r.c0, r.len, r.wd, r.y
		local u = -len / 2 + rng:NextNumber(5, 40)
		while u < len / 2 - 8 do
			local pos = c0 + along * u
			if inClip(pos) then
				for attempt = 1, ATT do
					local src = Gator[rng:NextInteger(1, #Gator)]
					local q = pos + along * rng:NextNumber(-6, 6) + side * rng:NextNumber(-wd / 2 + 4, wd / 2 - 4)
					if try(src, yawCF(q, along, 0.25), y, rng:NextNumber(0.9, 1.1)) then break end
				end
			end
			u += rng:NextNumber(GAP[1], GAP[2])
		end
	end)
	out.Parent = props
	return string.format("RD4 %d (거북등) 버림 길밖%d 막힘%d 겹칸%d 같은변형%d", st.n, st.road, st.hit, st.occ, st.near)
end

-- ───────── Kit6 닳은 차선 (town2_roadpaint_place) — 원래 페인트를 판으로 바꿈 ─────────
local PAINT_STORE = "Shop_PaintReplaced"
local function undoRP6()
	local store = SS:FindFirstChild(PAINT_STORE)
	local back = 0
	if store then
		for _, p in store:GetChildren() do
			local ov = p:FindFirstChild("OrigParent")
			if ov and ov.Value then p.Parent = ov.Value; ov:Destroy(); back += 1 end
		end
	end
	local o = props:FindFirstChild("RoadPaint"); if o then o:Destroy() end
	return back
end
local function runRP6()
	local kit = kitRP6()
	local back = undoRP6()
	-- 되돌린 원래 페인트는 스크립트 시작 때 ServerStorage 에 있어 markSet 에 없음 → 다시 모음
	for _, d in MAPROAD:GetDescendants() do if isPaintSrc(d) then markSet[d] = true end end
	local LIFT, TILE = 0.010, 12
	local TINT = Color3.fromRGB(205, 200, 186) -- 상가 원래 페인트 색 (맵 결)
	local K = { Mid = {}, EndS = {}, EndE = {}, Cross = {}, Dash10 = {}, Dash5 = {} }
	for _, p in kit:GetChildren() do
		local k = p.Name:match("^RP_(%a+%d*)_")
		if K[k] then table.insert(K[k], p) end
	end
	for _, t in K do table.sort(t, function(a, b) return a.Name < b.Name end) end
	local CELL = { Mid = { 1, 12 }, EndS = { 1, 12 }, EndE = { 1, 12 }, Cross = { 2.5, 9.2 }, Dash10 = { 1, 11 }, Dash5 = { 1, 6 } }
	local PW = { Mid = 0.5947, EndS = 0.5947, EndE = 0.5947, Cross = 2.0, Dash10 = 0.5947, Dash5 = 0.5947 }
	local PL = { Mid = 12, EndS = 12, EndE = 12, Cross = 8, Dash10 = 10, Dash5 = 5 }
	-- 2026-12-15 사용자 "지워진 듯한 차선 어디 갔어": 조각난 SideLineWorn 마다 닳은 판을 씌우니 이중으로 닳아 거의 안 보임
	--   → SideLineWorn 조각은 판 없이 치우고, 같은 모델의 길이 전체 SideLine(투명 Part) 자리에 이어진 닳은 선을 깖 (마을 Kit6 와 같은 모양).
	local srcs, hide = {}, {}
	for d in markSet do
		if not (d.Name == "SideLine" and d:IsA("MeshPart")) and d.Parent and d:IsDescendantOf(MAPROAD) and inClip(d.Position) then
			local cdash = d.Name == "CenterDash" and d.Parent.Name == "SurfaceWear"
			table.insert((d.Name == "SideLineWorn" or cdash) and hide or srcs, d)
		end
	end
	local lineSrc = {}
	for _, m in MAPROAD:GetChildren() do
		if m:FindFirstChild("SurfaceWear") then
			for _, d in m:GetChildren() do
				if d.Name == "SideLine" and d.ClassName == "Part" and inClip(d.Position) then table.insert(lineSrc, d) end
			end
		end
	end
	table.sort(srcs, function(a, b) return a:GetFullName() .. a.Position.Z < b:GetFullName() .. b.Position.Z end)
	table.sort(lineSrc, function(a, b) return a.Position.X + a.Position.Z * 1e-4 < b.Position.X + b.Position.Z * 1e-4 end)
	local store = SS:FindFirstChild(PAINT_STORE) or Instance.new("Folder", SS); store.Name = PAINT_STORE
	local rng = Random.new(20261216)
	local out = Instance.new("Folder"); out.Name = "RoadPaint"; out.Parent = props
	local chunk = Instance.new("Folder"); chunk.Name = "c"
	local made, nChunk = 0, 0
	local st = { buried = 0, noroad = 0, lines = 0, stop = 0, dash = 0 }
	local last = {}
	local function pick(kind)
		local t, p = K[kind], nil
		for _ = 1, 4 do p = t[rng:NextInteger(1, #t)]; if p ~= last[kind] then break end end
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
	local function tile(proto, kind, pos, d, up, wid, zlen, src, tint)
		local r = workspace:Raycast(pos + up * 1.5, -up * 3, rpRoad)
		local y
		if r then
			if (r.Position - pos):Dot(up) > 0.05 then st.buried += 1; return end
			y = r.Position
		else st.noroad += 1; y = pos end
		local p = proto:Clone()
		local c = CELL[kind]
		p.Size = Vector3.new(c[1] * wid / PW[kind], 0.001, zlen)
		p.CFrame = CFrame.fromMatrix(y + up * LIFT, up:Cross(d), up, d)
		p:FindFirstChildOfClass("SurfaceAppearance").Color = tint or TINT
		p.Transparency = 0 -- 판 자체가 닳은 무늬 (원래 조각 투명까지 받으면 너무 흐림)
		p:SetAttribute("RoadPaint", kind); p:SetAttribute("SrcName", src.Name)
		p.Parent = chunk
		made += 1
		flush(false)
	end
	local function axes(part)
		local cf, sz = part.CFrame, part.Size
		local long, lv, wid
		if sz.Z >= sz.X then long, lv, wid = sz.Z, cf.ZVector, sz.X else long, lv, wid = sz.X, cf.XVector, sz.Z end
		local up = cf.YVector; if up.Y < 0 then up = -up end
		return long, lv, wid, up, cf.Position + up * (sz.Y / 2)
	end
	for _, s in srcs do
		local long, lv, wid, up, top = axes(s)
		if s.Name == "StopLine" then
			s = s -- 투명 파트 + Texture(0.51) → 판은 불투명으로
			for i = 0, 1 do
				local c = top + lv * (long / 4) * (i == 0 and -1 or 1)
				tile(pick("Cross"), "Cross", c, lv, up, wid, CELL.Cross[2] * (long / 2) / PL.Cross, { Name = "StopLine", Transparency = 0 })
			end
			st.stop += 1
		elseif s.Name == "CenterDash" or long < 14 then
			local kind = long >= 7.5 and "Dash10" or "Dash5"
			tile(pick(kind), kind, top, rng:NextNumber() < 0.5 and lv or -lv, up, wid, CELL[kind][2] * long / PL[kind], s)
			st.dash += 1
		else
			local n = math.max(2, math.floor(long / TILE + 0.5))
			local seg = long / n
			local A = top - lv * (long / 2)
			for i = 0, n - 1 do
				local kind = (i == 0) and "EndS" or ((i == n - 1) and "EndE" or "Mid")
				tile(pick(kind), kind, A + lv * ((i + 0.5) * seg), -lv, up, wid, CELL[kind][2] * seg / PL[kind], s)
			end
			st.lines += 1
		end
	end
	-- 2026-12-15 사용자 "차선 너무 짧게 끊어져" → "중앙에 흰 선 빼고 노란 실선으로": SurfaceWear 가운데 점선(5~7, 군데군데 빠짐)은
	--   판 없이 치우고, 같은 줄(조각 3개 이상)에 길 전체 길이 노란 실선 (닳은 실선 판 EndS/Mid/EndE, 바랜 노랑 = 마을 Kit6 TINT_Y).
	local TINT_Y = Color3.fromRGB(212, 166, 56)
	for _, r in ROADS do
		local sw = r.model:FindFirstChild("SurfaceWear")
		if sw then
			local lines = {}
			for _, d in sw:GetChildren() do
				if d.Name == "CenterDash" then
					local v = (d.Position - r.c0):Dot(r.side)
					local k = math.floor(v / 2 + 0.5)
					lines[k] = lines[k] or { v = 0, n = 0, wid = math.min(d.Size.X, d.Size.Z) }
					lines[k].v += v; lines[k].n += 1
				end
			end
			for _, L in lines do
				if L.n >= 3 then
					local v = L.v / L.n
					local long = r.len - 1
					local n = math.max(2, math.floor(long / TILE + 0.5))
					local seg = long / n
					local A = r.c0 + r.side * v - r.along * (long / 2) + Y * 0.05
					for i = 0, n - 1 do
						local kind = (i == 0) and "EndS" or ((i == n - 1) and "EndE" or "Mid")
						local c = A + r.along * ((i + 0.5) * seg)
						if inClip(c) then
							tile(pick(kind), kind, c, -r.along, Y, 0.5, CELL[kind][2] * seg / PL[kind], { Name = "CenterYellow", Transparency = 0 }, TINT_Y)
						end
					end
					st.dash += 1
				end
			end
		end
	end
	-- 이어진 가장자리 선 (폭 = 원래 SideLineWorn 0.5)
	for _, s in lineSrc do
		local long, lv, _, up, top = axes(s)
		local n = math.max(2, math.floor(long / TILE + 0.5))
		local seg = long / n
		local A = top - lv * (long / 2)
		for i = 0, n - 1 do
			local kind = (i == 0) and "EndS" or ((i == n - 1) and "EndE" or "Mid")
			tile(pick(kind), kind, A + lv * ((i + 0.5) * seg), -lv, up, 0.5, CELL[kind][2] * seg / PL[kind], s)
		end
		st.lines += 1
	end
	flush(true)
	for _, s in hide do table.insert(srcs, s) end
	for _, s in srcs do
		local ov = Instance.new("ObjectValue"); ov.Name = "OrigParent"; ov.Value = s.Parent; ov.Parent = s
		s.Parent = store
	end
	return string.format("RP6 원래 %d (되돌림 %d) → 판 %d | 흰 실선 %d 노란 실선 %d 정지선 %d | 묻힘 %d 길없음 %d", #srcs, back, made, st.lines, st.dash, st.stop, st.buried, st.noroad)
end

-- ───────── Kit10 도로 틈 풀 (town2_nature_place) ─────────
local function runNP10()
	local kit = kitK10()
	local k4 = kitRD4()
	-- 전체 깔기 (2026-12-15): 상가는 균열 628 이라 400 을 균열이 다 씀 → 균열 몫 CRACK_MAX, 전체 MAX_GRASS 600
	local C = { MAX_GRASS = 600, CRACK_MAX = 330, CRACK_N = { { 0, 0.15 }, { 1, 0.35 }, { 2, 0.32 }, { 3, 0.18 } }, GUT_GAP = { 9, 30 }, P_GUT = 0.7, P_CLUMP = 0.3, END_KEEP = 6, SEP_CRACK = 1.3, SEP = 1.6 }
	local HALF = { RG_Tuft_A = 1.0, RG_Tuft_B = 1.1, RG_Tuft_C = 0.85, RG_Line_A = 0.8, RG_Line_B = 0.5, RG_Dand_A = 1.0, RG_Patch_A = 1.0 }
	local W_CRACK = { { "RG_Tuft_A", 0.24 }, { "RG_Tuft_B", 0.2 }, { "RG_Tuft_C", 0.14 }, { "RG_Patch_A", 0.2 }, { "RG_Dand_A", 0.1 }, { "RG_Line_B", 0.12 } }
	local W_GUT = { { "RG_Line_A", 0.28 }, { "RG_Line_B", 0.24 }, { "RG_Tuft_A", 0.15 }, { "RG_Tuft_B", 0.15 }, { "RG_Dand_A", 0.1 }, { "RG_Tuft_C", 0.08 } }
	local out = newOut("Nature10"); out.Parent = props
	local rng = Random.new(20261212)
	local function R(a, b) return rng:NextNumber(a, b) end
	local function pickW(list, avoid)
		for _ = 1, 8 do
			local tot = 0; for _, e in list do tot += e[2] end
			local r = rng:NextNumber() * tot
			local got = list[#list][1]
			for _, e in list do r -= e[2]; if r <= 0 then got = e[1]; break end end
			if got ~= avoid then return got end
		end
		return list[1][1] ~= avoid and list[1][1] or list[2][1]
	end
	local function rotY(v, deg) return CFrame.Angles(0, math.rad(deg), 0):VectorToWorldSpace(v) end
	local gl = table.clone(roadParts); table.insert(gl, workspace.Terrain)
	local rpRD = RaycastParams.new(); rpRD.FilterType = Enum.RaycastFilterType.Include; rpRD.FilterDescendantsInstances = gl
	local function groundY(p, yHint)
		local r = workspace:Raycast(Vector3.new(p.X, yHint + 0.3, p.Z), Vector3.new(0, -3, 0), rpRD)
		return r and r.Position.Y or nil
	end
	local excl = { MAPROAD, MAPWALK, out, props:FindFirstChild("RoadDamage4"), props:FindFirstChild("RoadPaint") }
	local opO = ovExclude(excl)
	local boxes, cross = {}, {}
	for _, n in { "RoadDamage", "RoadDamage2", "Wrecks" } do
		local f = props:FindFirstChild(n)
		if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") then table.insert(boxes, aabb(d, 0)) end end end
	end
	if props:FindFirstChild("RoadPaint") then
		for _, d in props.RoadPaint:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("RoadPaint") == "Cross" then table.insert(cross, aabb(d, 0.6)) end
		end
	end
	local st = { crack = 0, gutter = 0, blocked = 0, near = 0, cross = 0, box = 0, noGround = 0, gutCand = 0, noCurb = 0 }
	local placed = {}
	local function farFrom(p, sep)
		for _, q in placed do if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < sep then return false end end
		return true
	end
	local function placeGrass(var, p, yHint, right, tag, sep)
		if not inClip(p) then return false end
		if not farFrom(p, sep) then st.near += 1; return false end
		local gy = groundY(p, yHint); if not gy then st.noGround += 1; return false end
		local h = HALF[var]
		local fx0, fx1, fz0, fz1 = p.X - h, p.X + h, p.Z - h, p.Z + h
		for _, b in cross do if b.x0 < fx1 and b.x1 > fx0 and b.z0 < fz1 and b.z1 > fz0 then st.cross += 1; return false end end
		for _, b in boxes do if b.x0 < fx1 and b.x1 > fx0 and b.z0 < fz1 and b.z1 > fz0 and b.y1 > gy + 0.15 then st.box += 1; return false end end
		local m = kit[var]:Clone()
		m:SetAttribute("Nature10", tag)
		local lean = CFrame.fromAxisAngle(rotY(Vector3.xAxis, R(0, 360)), math.rad(R(0, 4)))
		m:PivotTo(CFrame.new(p.X, gy, p.Z) * lean * CFrame.fromMatrix(Vector3.zero, right.Unit, Y))
		m.Parent = out
		for _, part in m:GetDescendants() do
			if part:IsA("BasePart") then
				for _, hit in workspace:GetPartsInPart(part, opO) do
					if not ignorable(hit) and aabb(hit, 0).y1 > gy + 0.15 then m:Destroy(); st.blocked += 1; return false end
				end
			end
		end
		table.insert(placed, Vector3.new(p.X, 0, p.Z))
		st[tag:lower()] += 1
		return true
	end
	-- 1) 균열 위
	local nCrack = 0
	local rd4 = props:FindFirstChild("RoadDamage4")
	local rd4list = rd4 and rd4:GetChildren() or {}
	for i = #rd4list, 2, -1 do local j = rng:NextInteger(1, i); rd4list[i], rd4list[j] = rd4list[j], rd4list[i] end -- 상한에 걸려도 길마다 고르게
	for i, c in rd4list do
		local name = c.Name:match("RD_Scan%u_%u")
		local cells = name and FOOT4[name]
		if cells and inClip(c.Position) and k4:FindFirstChild(name) then
			local sc = c.Size.X / k4[name].Size.X
			local tot = 0; for _, e in C.CRACK_N do tot += e[2] end
			local r = rng:NextNumber() * tot; local n = 0
			for _, e in C.CRACK_N do r -= e[2]; if r <= 0 then n = e[1]; break end end
			local last, got = nil, 0
			for _ = 1, n * 4 do
				if got >= n or nCrack >= C.CRACK_MAX then break end
				local cell = cells[rng:NextInteger(1, #cells)]
				local w = c.CFrame * Vector3.new((cell[1] + R(-0.5, 0.5)) * sc, 0, (cell[2] + R(-0.5, 0.5)) * sc)
				local var = pickW(W_CRACK, last)
				if placeGrass(var, w, c.Position.Y, rotY(Vector3.xAxis, R(0, 360)), "Crack", C.SEP_CRACK) then got += 1; nCrack += 1; last = var end
			end
		end
		if i % 20 == 0 then task.wait() end
	end
	-- 2) 연석 밑 가장자리 후보 (길마다 양쪽)
	local cand = {}
	walkRoads(function(r)
		for _, sg in { -1, 1 } do
			local p0 = r.c0 + r.side * sg * (r.wd / 2)
			local t = -r.len / 2 + C.END_KEEP + R(0, C.GUT_GAP[2])
			while t < r.len / 2 - C.END_KEEP do
				if rng:NextNumber() < C.P_GUT then
					local k = rng:NextNumber() < C.P_CLUMP and rng:NextInteger(2, 3) or 1
					local tt = t
					for _ = 1, k do
						table.insert(cand, { base = p0 + r.along * tt, A = r.along, inward = -r.side * sg, y = r.y })
						tt += R(1.6, 3.2)
					end
				end
				t += R(C.GUT_GAP[1], C.GUT_GAP[2])
			end
		end
	end)
	local inC = {}
	for _, q in cand do if inClip(q.base) then table.insert(inC, q) end end
	st.gutCand = #inC
	local budget = C.MAX_GRASS - nCrack
	local keepP = (#inC > 0) and math.min(1, budget * 1.15 / #inC) or 0
	local nGut, last = 0, nil
	for i, q in inC do
		if nGut >= budget then break end
		if rng:NextNumber() < keepP then
			local var = pickW(W_GUT, last)
			local face = curbFace(q.base, q.inward, q.y)
			if not face then st.noCurb += 1; continue end
			local p = face + q.inward * (HALF[var] * 0.75 + R(0, 0.4))
			local right = var:find("Line") and q.A * (rng:NextNumber() < 0.5 and 1 or -1) or rotY(Vector3.xAxis, R(0, 360))
			if var:find("Line") then right = rotY(right, R(-6, 6)) end
			if placeGrass(var, p, q.y, right, "Gutter", C.SEP) then nGut += 1; last = var end
		end
		if i % 40 == 0 then task.wait() end
	end
	return string.format("NP10 풀 %d (균열 %d 가장자리 %d) 막힘%d 가까움%d 횡단%d 상자%d 땅없음%d 후보%d 연석없음%d", #out:GetChildren(), nCrack, nGut, st.blocked, st.near, st.cross, st.box, st.noGround, st.gutCand, st.noCurb)
end

-- ───────── Kit11 물웅덩이 (town2_puddle_place) ─────────
local function runPD11()
	local kit = kitK11()
	-- 2026-12-15 사용자 "물 고인 건 3배 크게, 그만큼 개수는 줄여" → S = 3 (가로·세로), 개수 1/3 쯤 (큰 웅덩이가 더 많이 막혀 확률은 1/3 보다 덜 줄임; 마을 원래 MAX 110·MAX_GUT 75·P_GUT 0.6·0.9·LANE 1.3)
	local S = 3
	local C = { MAX = 37, MAX_GUT = 25, LIFT = 0.016, GUT_GAP = { 20, 50 }, P_GUT = 0.5, P_GUT_DRAIN = 0.7, DRAIN_R = 14, END_KEEP = 5, LANE_PER_1000 = 1.3, EDGE = 2.5, SEP = 9, SEP_GRASS = 1.2, GUT_TRY = 4 }
	local W_LANE = { { "PD_Small_A", 0.2 }, { "PD_Small_B", 0.2 }, { "PD_Mid_A", 0.17 }, { "PD_Mid_B", 0.15 }, { "PD_Large_A", 0.1 }, { "PD_Rut_A", 0.18 } }
	local W_GUT = { { "PD_Gutter_A", 0.45 }, { "PD_Gutter_B", 0.35 }, { "PD_Small_B", 0.1 }, { "PD_Mid_A", 0.1 } }
	local out = newOut("Puddles11"); out.Parent = props
	local rng = Random.new(20261214)
	local function R(a, b) return rng:NextNumber(a, b) end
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
	local function roadY(p, yHint)
		local r = workspace:Raycast(Vector3.new(p.X, yHint + 4, p.Z), Vector3.new(0, -8, 0), rpAll)
		if r and roadSet[r.Instance] then return r.Position.Y end
		return nil
	end
	local excl = { MAPROAD, MAPWALK, out }
	for _, n in { "RoadDamage4", "RoadPaint", "Nature10" } do table.insert(excl, props:FindFirstChild(n)) end
	local opO = ovExclude(excl)
	local boxes, cross, drains, grass = {}, {}, {}, {}
	for _, n in { "RoadDamage", "RoadDamage2", "Wrecks" } do
		local f = props:FindFirstChild(n)
		if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") then table.insert(boxes, aabb(d, 0.3)) end end end
	end
	if props:FindFirstChild("RoadDamage2") then
		for _, d in props.RoadDamage2:GetChildren() do
			if d:IsA("BasePart") and d.Name:find("RD_Drain") then table.insert(drains, Vector3.new(d.Position.X, 0, d.Position.Z)) end
		end
	end
	if props:FindFirstChild("RoadPaint") then
		for _, d in props.RoadPaint:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("RoadPaint") == "Cross" then table.insert(cross, aabb(d, 0.8)) end
		end
	end
	if props:FindFirstChild("Nature10") then
		for _, m in props.Nature10:GetChildren() do local p = m:GetPivot().Position; table.insert(grass, Vector3.new(p.X, 0, p.Z)) end
	end
	local st = { gutter = 0, lane = 0, blocked = 0, near = 0, cross = 0, box = 0, notFlat = 0, grass = 0, noCurb = 0, gutCand = 0, laneTry = 0 }
	local placed = {}
	local function near2(p, list, sep)
		for _, q in list do if (Vector3.new(p.X, 0, p.Z) - q).Magnitude < sep then return true end end
		return false
	end
	local function placeOne(var, cf0, yHint, tag)
		local p = cf0.Position
		if not inClip(p) then return false end
		local proto = kit[var]
		local sx, sz = proto.Size.X * S, proto.Size.Z * S
		if near2(p, placed, C.SEP + math.max(sx, sz) / 2 * 0.6) then st.near += 1; return false end
		if near2(p, grass, C.SEP_GRASS + math.min(sx, sz) * 0.4) then st.grass += 1; return false end
		local gy = roadY(p, yHint); if not gy then st.notFlat += 1; return false end
		for _, u in { -0.4, 0, 0.4 } do
			for _, w in { -0.4, 0, 0.4 } do
				local q = cf0 * Vector3.new(u * sx, 0, w * sz)
				local y = roadY(q, yHint)
				if not y or math.abs(y - gy) > 0.03 then st.notFlat += 1; return false end
			end
		end
		local cf = CFrame.new(p.X, gy + C.LIFT, p.Z) * cf0.Rotation
		local core = aabb({ CFrame = cf, Size = Vector3.new(sx * 0.75, 0.001, sz * 0.75) }, 0)
		for _, b in cross do if b.x0 < core.x1 and b.x1 > core.x0 and b.z0 < core.z1 and b.z1 > core.z0 then st.cross += 1; return false end end
		for _, b in boxes do if b.x0 < core.x1 and b.x1 > core.x0 and b.z0 < core.z1 and b.z1 > core.z0 then st.box += 1; return false end end
		local probe = Instance.new("Part")
		probe.Size = Vector3.new(sx * 0.75, 0.6, sz * 0.75); probe.CFrame = cf * CFrame.new(0, 0.35, 0)
		probe.Anchored = true; probe.CanCollide = false
		local hits = workspace:GetPartsInPart(probe, opO)
		probe:Destroy()
		for _, hit in hits do
			if not ignorable(hit) and aabb(hit, 0).y1 > gy + 0.12 then st.blocked += 1; return false end
		end
		local m = proto:Clone()
		m.Size = Vector3.new(sx, proto.Size.Y, sz)
		m.CFrame = cf
		m:SetAttribute("Puddle11", tag)
		m.Parent = out
		table.insert(placed, Vector3.new(p.X, 0, p.Z))
		st[tag:lower()] += 1
		return true
	end
	local function flatCF(right, look) return CFrame.fromMatrix(Vector3.zero, right.Unit, Y, look.Unit) end
	-- 1) 도랑 (연석 옆)
	local cand = {}
	walkRoads(function(r)
		for _, sg in { -1, 1 } do
			local p0 = r.c0 + r.side * sg * (r.wd / 2)
			local t = -r.len / 2 + C.END_KEEP + R(0, C.GUT_GAP[1])
			while t < r.len / 2 - C.END_KEEP do
				local base = p0 + r.along * t
				local pr = near2(base, drains, C.DRAIN_R) and C.P_GUT_DRAIN or C.P_GUT
				if inClip(base) then
					st.gutCand += 1
					if rng:NextNumber() < pr then table.insert(cand, { base = base, A = r.along, inward = -r.side * sg, y = r.y }) end
				end
				t += R(C.GUT_GAP[1], C.GUT_GAP[2])
			end
		end
	end)
	for i = #cand, 2, -1 do local j = rng:NextInteger(1, i); cand[i], cand[j] = cand[j], cand[i] end
	local nAll, last = 0, nil
	for i, q in cand do
		if nAll >= C.MAX_GUT then break end
		for k = 1, C.GUT_TRY do
			local base = q.base + q.A * ((k - 1) * R(3, 6) * (k % 2 == 0 and 1 or -1))
			local face = curbFace(base, q.inward, q.y)
			if not face then st.noCurb += 1; continue end
			local var = pickW(W_GUT, last)
			local sz = kit[var].Size.Z * S
			local cf0
			if var:find("Gutter") then
				local look = -q.inward
				cf0 = CFrame.new(face + q.inward * (sz / 2 + 0.05)) * flatCF(Y:Cross(look), look)
			else
				local right = CFrame.Angles(0, math.rad(R(-15, 15)), 0):VectorToWorldSpace(q.A)
				cf0 = CFrame.new(face + q.inward * (sz / 2 + R(0.2, 0.8))) * flatCF(right, right:Cross(Y))
			end
			if placeOne(var, cf0, q.y, "Gutter") then nAll += 1; last = var; break end
		end
		if i % 30 == 0 then task.wait() end
	end
	-- 2) 차도 위
	local tries = {}
	walkRoads(function(r)
		if math.min(r.len, r.wd) > 10 then
			local n = math.floor(r.len * r.wd / 1000 * C.LANE_PER_1000 + rng:NextNumber())
			for _ = 1, n do
				local p = r.c0 + r.along * R(-r.len / 2 + C.EDGE + 9, r.len / 2 - C.EDGE - 9) + r.side * R(-r.wd / 2 + C.EDGE + 6, r.wd / 2 - C.EDGE - 6)
				if inClip(p) then table.insert(tries, { p = p, along = r.along, y = r.y }) end
			end
		end
	end)
	st.laneTry = #tries
	for i = #tries, 2, -1 do local j = rng:NextInteger(1, i); tries[i], tries[j] = tries[j], tries[i] end
	for i, q in tries do
		if nAll >= C.MAX then break end
		local var = pickW(W_LANE, last)
		local spread = var == "PD_Rut_A" and 4 or 12
		local right = CFrame.Angles(0, math.rad(R(-spread, spread) + (rng:NextNumber() < 0.5 and 0 or 180)), 0):VectorToWorldSpace(q.along)
		if placeOne(var, CFrame.new(q.p) * flatCF(right, right:Cross(Y)), q.y, "Lane") then nAll += 1; last = var end
		if i % 30 == 0 then task.wait() end
	end
	return string.format("PD11 웅덩이 %d (도랑 %d 차도 %d) 막힘%d 가까움%d 횡단%d 상자%d 평평X%d 풀%d 연석없음%d 도랑후보%d 차도시도%d", #out:GetChildren(), st.gutter, st.lane, st.blocked, st.near, st.cross, st.box, st.notFlat, st.grass, st.noCurb, st.gutCand, st.laneTry)
end


-- ───────── 폐차 (town2_wrecks_place 의 길 위 무리 방식) ─────────
-- 키트: ServerStorage.Assets.Wrecks (scripts/shop_wrecks_setup.lua 로 먼저 만듦). 앞 = 모델 −X, 피벗 바닥 가운데.
-- 무리: jam(한 차선 줄 3~7) · crash(뭉치 2~4) · curb(가장자리 비뚤게 2~5) · single. 상태 비율 녹 6·찌 3·불 1.
-- 다른 키트보다 먼저 돌림 (도로 손상·풀·웅덩이가 폐차를 피함).
local function runWR()
	local LIB = assets:FindFirstChild("Wrecks")
	assert(LIB, "ServerStorage.Assets.Wrecks 없음 — scripts/shop_wrecks_setup.lua 먼저")
	local byState = { Rust = {}, Crash = {}, Burnt = {} }
	for _, m in LIB:GetChildren() do
		local st0, pt = m:GetAttribute("WreckState"), m:GetAttribute("WreckPaint")
		if st0 and pt ~= nil and byState[st0] then table.insert(byState[st0], m) end
	end
	for _, t in byState do table.sort(t, function(a, b) return a.Name < b.Name end) end
	local out = newOut("Wrecks"); out.Parent = props
	local rng = Random.new(20261211)
	local KEEP = CFG.WR_KEEP or 1.0 -- 마을 밀도(길 30 마다 1대 쯤)에 가깝게
	local placed = {}
	local st = { n = 0, hit = 0, near = 0, road = 0 }
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
	local excl = { workspace.Terrain, MAPWALK }
	for _, x in SKIP do if x then table.insert(excl, x) end end
	for _, d in roadParts do table.insert(excl, d) end
	for d in markSet do table.insert(excl, d) end
	for _, n in { "RoadDamage", "RoadDamage2", "RoadDamage4", "RoadPaint", "Nature10", "Puddles11" } do local f = props:FindFirstChild(n); if f then table.insert(excl, f) end end
	local function pickVar(p)
		local roll = rng:NextNumber()
		local list = roll < 0.6 and byState.Rust or roll < 0.9 and byState.Crash or byState.Burnt
		local best
		for _ = 1, 8 do
			local m = list[rng:NextInteger(1, #list)]
			local ok = true
			for _, q in placed do
				local d = (q.p - p).Magnitude
				if (q.name == m.Name and d < 60) or (q.typ == m:GetAttribute("WreckType") and d < 25) then ok = false; break end
			end
			best = m
			if ok then break end
		end
		return best
	end
	local function hits(m)
		op.FilterDescendantsInstances = { m, out, table.unpack(excl) }
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				for _, h in workspace:GetPartsInPart(p, op) do
					if not ignorable(h) then return true end
				end
			end
		end
		-- 이미 놓은 폐차 (CanQuery 꺼진 메시) 는 상자로
		local cf, sz = m:GetBoundingBox()
		for _, q in placed do
			local a, b = cf:PointToObjectSpace(q.p), q.r
			if math.abs(a.X) < sz.X / 2 + b * 0.6 and math.abs(a.Z) < sz.Z / 2 + b * 0.6 then return true end
		end
		return false
	end
	local function place(src, p, yaw, r)
		local top = roadTop(p.X, p.Z, r.y)
		if not top then st.road += 1; return false end
		local m = src:Clone()
		local _, size = m:GetBoundingBox()
		local fwd = CFrame.fromAxisAngle(Y, yaw) * r.along
		local side = Y:Cross(fwd)
		for _, off in { 0, 0.75, -0.75, 1.5, -1.5, 2.25, -2.25, 3, -3 } do
			local c = Vector3.new(p.X, top, p.Z) + side * off
			m:PivotTo(CFrame.fromMatrix(c, -fwd, Y))
			if not hits(m) then
				m.Name = string.format("%03d_%s", #placed + 1, src.Name)
				m:SetAttribute("Slot", r.name)
				m.Parent = out
				table.insert(placed, { p = Vector3.new(c.X, 0, c.Z), r = math.max(size.X, size.Z) / 2, name = src.Name, typ = src:GetAttribute("WreckType") })
				st.n += 1
				return true
			end
		end
		m:Destroy(); st.hit += 1
		return false
	end
	walkRoads(function(r)
		local along, side, c0, len, wd = r.along, r.side, r.c0, r.len, r.wd
		local u = -len / 2 + rng:NextNumber(10, 40)
		while u < len / 2 - 15 do
			local roll = rng:NextNumber()
			local kind = roll < 0.35 and "jam" or roll < 0.55 and "crash" or roll < 0.8 and "curb" or "single"
			if r.inter and (kind == "jam" or kind == "curb") then kind = "single" end
			local n = kind == "jam" and rng:NextInteger(3, 7) or kind == "crash" and rng:NextInteger(2, 4) or kind == "curb" and rng:NextInteger(2, 5) or 1
			local lat = kind == "curb" and (rng:NextNumber() < 0.5 and -1 or 1) * (wd / 2 - 7) or rng:NextNumber(-(wd / 2 - 8), wd / 2 - 8)
			local dirBase = rng:NextNumber() < 0.5 and 0 or math.pi
			local cc = c0 + along * u + side * lat
			for k = 1, n do
				local p, spread, base = nil, 180, dirBase
				if kind == "jam" then
					p = cc + along * (k - 1) * rng:NextNumber(26, 34) + side * rng:NextNumber(-5, 5); spread = 25
					if rng:NextNumber() < 0.15 then base = dirBase + math.pi end
				elseif kind == "crash" then
					local a = (k - 1) / n * math.pi * 2 + rng:NextNumber(-0.5, 0.5)
					p = cc + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(11, 15)
				elseif kind == "curb" then
					p = cc + along * (k - 1) * rng:NextNumber(27, 36) + side * rng:NextNumber(-3, 3); spread = 20
				else p = cc end
				local wig = math.rad(rng:NextNumber(-spread, spread))
				if spread < 90 and rng:NextNumber() < 0.3 then wig = math.rad(rng:NextNumber(30, 70) * (rng:NextNumber() < 0.5 and -1 or 1)) end
				local keep = rng:NextNumber() < KEEP
				if keep and inClip(p) and math.abs((p - c0):Dot(along)) < len / 2 - 10 then
					local pf = Vector3.new(p.X, 0, p.Z)
					local near = false
					for _, q in placed do if (q.p - pf).Magnitude < 14 then near = true; break end end
					if near then st.near += 1 else place(pickVar(pf), p, base + wig, r) end
				end
			end
			u += ((kind == "jam" or kind == "curb") and n * 31 or 30) + rng:NextNumber(10, 50)
		end
		task.wait()
	end)
	local cnt = {}
	for _, m in out:GetChildren() do local k = m:GetAttribute("WreckState") or "?"; cnt[k] = (cnt[k] or 0) + 1 end
	return string.format("WR 폐차 %d (녹 %d 찌 %d 불 %d) 막힘%d 가까움%d 길없음%d", st.n, cnt.Rust or 0, cnt.Crash or 0, cnt.Burnt or 0, st.hit, st.near, st.road)
end


-- ───────── 막 놓은 폐차 WX (2026-12-16 사용자 "20대쯤 늘리고 완전 랜덤, 길에도 좀 침범하고 정신없게") ─────────
-- WR 결과(Wrecks 폴더)에 더함 (속성 Chaos = true, 다시 돌리면 그것만 지우고 새로). 자리 = 길(교차로 포함) 아무 데나,
-- 방향 0~360° 아무렇게나, 35% 는 가장자리 밖으로 밀어 연석·보도에 걸치게 (네 점 높이로 기울임). 연석·보도·차도·페인트·바닥 키트와는
-- 겹쳐도 되고 건물·소품·다른 폐차와는 안 겹침. 차 밑에 깔린 풀(Nature10)은 지움 (몸통을 뚫고 나와서).
local function runWX()
	local LIB = assets:FindFirstChild("Wrecks")
	assert(LIB, "ServerStorage.Assets.Wrecks 없음 — scripts/shop_wrecks_setup.lua 먼저")
	local out = props:FindFirstChild("Wrecks")
	if not out then out = Instance.new("Folder"); out.Name = "Wrecks"; out.Parent = props end
	for _, m in out:GetChildren() do if m:GetAttribute("Chaos") then m:Destroy() end end
	local vars = {}
	for _, m in LIB:GetChildren() do
		local st0 = m:GetAttribute("WreckState")
		if st0 and m:GetAttribute("WreckPaint") ~= nil then
			for _ = 1, (st0 == "Rust" and 6 or st0 == "Crash" and 3 or 1) do table.insert(vars, m) end
		end
	end
	table.sort(vars, function(a, b) return a.Name < b.Name end)
	local rng = Random.new(CFG.WX_SEED or 20261216)
	local WANT = CFG.WX_N or 20
	local placed = {}
	for _, m in out:GetChildren() do
		local cf, sz = m:GetBoundingBox()
		table.insert(placed, { p = Vector3.new(cf.X, 0, cf.Z), name = m.Name:gsub("^%d+_", ""), typ = m:GetAttribute("WreckType") })
	end
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
	local excl = { MAPROAD, MAPWALK }
	for _, x in SKIP do if x then table.insert(excl, x) end end
	for _, n in { "RoadDamage", "RoadDamage2", "RoadDamage4", "RoadPaint", "Nature10", "Puddles11" } do local f = props:FindFirstChild(n); if f then table.insert(excl, f) end end
	local function hits(m)
		op.FilterDescendantsInstances = { m, table.unpack(excl) }
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				for _, h in workspace:GetPartsInPart(p, op) do
					if not ignorable(h) then return true end
				end
			end
		end
		return false
	end
	local function gy(p, y0)
		local r = workspace:Raycast(Vector3.new(p.X, y0 + 6, p.Z), Vector3.new(0, -12, 0), rpAll)
		return r and r.Position.Y or nil
	end
	local total = 0
	for _, r in ROADS do total += r.len * r.wd end
	local st = { n = 0, curb = 0, hit = 0, ground = 0, tries = 0 }
	local new = {}
	-- 2026-12-16 사용자 "고르게, 어딘가 빈 느낌 안 들게": 길 가운데 줄을 10 마다 표본으로 두고, 매번 **가장 가까운 차가 제일 먼
	--   표본**(가장 빈 곳) 근처에 놓음 (어긋남 ±8, 가로는 그대로 아무렇게나·연석 걸침). 빈 곳이 GAP 안으로 다 메워지고 WANT 대 이상이면 끝,
	--   WX_MAX 상한. 한 표본에서 6번 실패하면 그 표본은 버림 (건물·소품으로 막힌 곳).
	-- 2026-12-16 사용자 "한쪽 차선에만 몰려 있고 비어 보임" → 표본을 가운데 줄 하나가 아니라 **양쪽 차선 줄(±폭/4)** 에 따로 두고,
	--   그 차선 줄 ±6 안에 놓음 (연석 걸침은 그 쪽 연석으로). 빈 거리 기준은 차선마다.
	local GAP, MAXN = CFG.WX_GAP or 28, CFG.WX_MAX or 220
	local samples = {}
	for _, r in ROADS do
		for _, sv in { -r.wd / 4, r.wd / 4 } do
			for u = -r.len / 2 + 8, r.len / 2 - 8, 10 do
				local c = r.c0 + r.along * u + r.side * sv
				if inClip(c) then table.insert(samples, { r = r, u = u, v = sv, c = Vector3.new(c.X, 0, c.Z), fail = 0 }) end
			end
		end
	end
	local function farthest()
		local best, bd = nil, -1
		for _, sm in samples do
			if sm.fail < 6 then
				local d = math.huge
				for _, q in placed do d = math.min(d, (q.p - sm.c).Magnitude); if d <= bd then break end end
				if d > bd then best, bd = sm, d end
			end
		end
		return best, bd
	end
	st.gap = 0
	while st.n < MAXN and st.tries < 900 do
		local sm, gd = farthest()
		if not sm or (gd < GAP and st.n >= WANT) then st.gap = gd or 0; break end
		st.tries += 1
		local r = sm.r
		local onCurb = rng:NextNumber() < 0.3
		local v
		if onCurb then v = math.sign(sm.v) * (r.wd / 2 + rng:NextNumber(-1.5, 3.5))
		else v = math.clamp(sm.v + rng:NextNumber(-6, 6), -r.wd / 2 + 4, r.wd / 2 - 4) end
		local p = r.c0 + r.along * math.clamp(sm.u + rng:NextNumber(-8, 8), -r.len / 2 + 6, r.len / 2 - 6) + r.side * v
		local n0 = st.n
		if inClip(p) then
			local pf = Vector3.new(p.X, 0, p.Z)
			local near = false
			for _, q in placed do if (q.p - pf).Magnitude < 13 then near = true; break end end
			if not near then
				local src
				for _ = 1, 8 do
					src = vars[rng:NextInteger(1, #vars)]
					local ok = true
					for _, q in placed do
						local d = (q.p - pf).Magnitude
						if (q.name == src.Name and d < 60) or (q.typ == src:GetAttribute("WreckType") and d < 20) then ok = false; break end
					end
					if ok then break end
				end
				local m = src:Clone()
				local _, size = m:GetBoundingBox()
				local L, W = size.X, size.Z
				-- 연석 걸침은 길 방향 ±15° (한쪽 바퀴만 연석·보도 위 → 옆으로 기욺), 나머지는 0~360° 아무렇게나
				local yaw
				if onCurb then
					yaw = math.atan2(-r.along.Z, r.along.X) + math.rad(rng:NextNumber(-15, 15)) + (rng:NextNumber() < 0.5 and math.pi or 0)
					p = p - r.side * (v - math.sign(v) * (r.wd / 2 + rng:NextNumber(-1.5, 1.5))) -- 가운데를 연석 면 ±1.5 에
				else
					yaw = rng:NextNumber(0, math.pi * 2)
				end
				local f = CFrame.fromAxisAngle(Y, yaw) * Vector3.xAxis
				local sd = Y:Cross(f)
				local hc = gy(p, r.y)
				-- 네 바퀴 자리 (길이 ±0.33, 폭 ±0.36) 높이로 평면 맞춤. 계단(연석)을 비스듬히 밟아 평면이 안 되면 버림
				local c = { p + f * L * 0.33 + sd * W * 0.36, p + f * L * 0.33 - sd * W * 0.36, p - f * L * 0.33 + sd * W * 0.36, p - f * L * 0.33 - sd * W * 0.36 }
				local h = {}
				local okG = hc ~= nil
				for k, q in c do h[k] = gy(q, r.y); if not h[k] then okG = false end end
				if not okG then st.ground += 1; m:Destroy()
				elseif math.abs(h[1] + h[4] - h[2] - h[3]) > 0.3 then st.ground += 1; m:Destroy()
				else
					local P = {}
					for k = 1, 4 do P[k] = Vector3.new(c[k].X, h[k], c[k].Z) end
					local up = (P[2] - P[3]):Cross(P[1] - P[4]); up = up.Unit; if up.Y < 0 then up = -up end
					if up.Y < 0.95 then up = Y end
					local fo = (f - up * f:Dot(up)).Unit
					local y = (h[1] + h[2] + h[3] + h[4]) / 4
					m:PivotTo(CFrame.fromMatrix(Vector3.new(p.X, y, p.Z), -fo, up))
					if hits(m) then st.hit += 1; m:Destroy()
					else
						m.Name = string.format("X%02d_%s", st.n + 1, src.Name)
						m:SetAttribute("Chaos", true); m:SetAttribute("Slot", r.name)
						m.Parent = out
						table.insert(placed, { p = pf, name = src.Name, typ = src:GetAttribute("WreckType") })
						table.insert(new, m)
						st.n += 1
						if up.Y < 0.9995 then st.curb += 1 end
					end
				end
			end
		end
		if st.n == n0 then sm.fail += 1 end
		if st.tries % 40 == 0 then task.wait() end
	end
	-- 차 밑 풀 지우기
	local cut = 0
	local nat = props:FindFirstChild("Nature10")
	if nat then
		for _, m in new do
			local cf, sz = m:GetBoundingBox()
			for _, g in nat:GetChildren() do
				local lp = cf:PointToObjectSpace(g:GetPivot().Position)
				if math.abs(lp.X) < sz.X / 2 + 0.5 and math.abs(lp.Z) < sz.Z / 2 + 0.5 then g:Destroy(); cut += 1 end
			end
		end
	end
	local _, left = farthest()
	return string.format("WX 막 놓은 폐차 %d (연석·보도 걸침 %d) 막힘%d 땅없음%d 시도%d 남은 최대 빈 거리 %.0f | 차 밑 풀 지움 %d", st.n, st.curb, st.hit, st.ground, st.tries, left or 0, cut)
end

-- ───────── 실행 ─────────
local OUTN = { WX = "Wrecks", WR = "Wrecks", RD1 = "RoadDamage", RD2 = "RoadDamage2", RD4 = "RoadDamage4", RP6 = "RoadPaint", NP10 = "Nature10", PD11 = "Puddles11" }
if CFG.UNDO then
	local msg = {}
	for _, k in KITS do
		if k == "RP6" then table.insert(msg, "RP6 되돌림 " .. undoRP6())
		elseif k == "WX" then
			local o, n = props:FindFirstChild("Wrecks"), 0
			if o then for _, m in o:GetChildren() do if m:GetAttribute("Chaos") then m:Destroy(); n += 1 end end end
			table.insert(msg, "WX 지움 " .. n)
		else local o = props:FindFirstChild(OUTN[k]); if o then o:Destroy(); table.insert(msg, k .. " 지움") end end
	end
	CHS:SetWaypoint("ShopRoad undo")
	return table.concat(msg, " | ")
end
local RUN = { WX = runWX, WR = runWR, RD1 = runRD1, RD2 = runRD2, RD4 = runRD4, RP6 = runRP6, NP10 = runNP10, PD11 = runPD11 }
-- 겹침 검사 동안만 CanQuery 꺼진 파트를 켬 (끝나면 꼭 되돌림)
local tmpQ = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("BasePart") and not d.CanQuery then d.CanQuery = true; table.insert(tmpQ, d) end
end
local res = { string.format("길 %d개", #ROADS) }
local ok, err = pcall(function()
	for _, k in KITS do
		table.insert(res, RUN[k]())
		-- 새로 놓은 것(CanQuery 꺼짐)도 다음 키트 검사에 잡히게 켬
		local o = props:FindFirstChild(OUTN[k])
		if o then for _, d in o:GetDescendants() do if d:IsA("BasePart") and not d.CanQuery then d.CanQuery = true; table.insert(tmpQ, d) end end end
		task.wait()
	end
end)
for _, d in tmpQ do if d.Parent then d.CanQuery = false end end
local left = 0
for _, d in tmpQ do if d.Parent and d.CanQuery then left += 1 end end
table.insert(res, "CanQuery 되돌림 " .. #tmpQ .. " (남음 " .. left .. ")")
if not ok then table.insert(res, "오류: " .. tostring(err)) end
CHS:SetWaypoint("ShopRoad " .. table.concat(KITS, ","))
return table.concat(res, "\n")
