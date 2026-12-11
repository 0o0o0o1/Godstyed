-- Town2 ⑦-3b 3번 경계석 파손 (Kit8: 이 빠짐·기욺·부스러짐·빠짐 4종씩 16) 깔기. 마을 place 82342558870429.
-- 키트: scripts/curb_damage_blender.py → exports/curb/CurbDamage_Kit8.fbx → 모델 121957615977085 → ServerStorage.Assets.CurbDamage8
--   (텍스처 없음: 겉면 Concrete 190,188,180 · _Break Concrete 148,145,137 · _Dirt Ground 88,74,58).
--   마디마다 3개 같은 원점: <이름>, <이름>_Break, (기욺·빠짐) <이름>_Dirt. 지역 −Z = 차도 쪽, 지역 Y 0 = 연석 밑면, X = 연석 길이 방향.
-- 하는 일:
--   ① 보도 줄이기 (한 번만): 손상을 놓을 연석 밑까지 깔린 보도 Part 를 연석 쪽으로 폭(1)만큼 줄임.
--      보도 무늬 원점 = 파트 +X·+Z 모서리 → 연석이 보도의 +X/+Z 쪽이면 무늬가 −1 밀리므로 그 보도 위 Kit5(SidewalkDamage5)·Kit7(SidewalkWeeds7)
--      도 같이 −1 옮김 (속성 CurbShiftX/Z), 반대 끝을 넘는 것은 ServerStorage.Town2_CurbShiftRemoved 로.
--      보도 속성: SWOrigSize·SWOrigPos (원래), CurbShrink = 줄인 변 목록 ("-Z,+X"). 이미 줄인 변은 다시 안 줄임.
--      그 변 전체가 연석(아무 연석 Part/Union)으로 덮여 있어야 줄임 (안 덮이면 그 연석에 손상 안 놓음).
--   ② 배치 (다시 돌려도 됨): 원래 연석 → ServerStorage.Town2_CurbReplaced (자식 ObjectValue OrigParent), 자른 조각 = 원래 부모에 같은 이름 + 속성 CurbCut.
--      손상 마디 → Workspace.Town2_Props.CurbDamage8 (속성 Curb8 = 종류, CurbVar = 변형).
--      간격 흩음 (짧은 간격 / 긴 멀쩡한 구간 섞음), 같은 변형 NEAR 안 금지, 연석 끝 END 안 금지,
--      폐차·배수구·도로 손상 1묶음·잔해·소품 자리 피함, 그 자리 연석 띠 안에 Kit5 판이 있으면 피함 (Kit7 잡초는 치움 → Town2_CurbShiftRemoved).
-- 대상: Town2_Blockout.길 안 Concrete 높이 0.7 회전 0 Part, 길이 MIN_LEN 이상, 밑에 보도 Part(MaterialVariant Town2_Sidewalk)가 있는 것.
--   Union 연석 9 · Union 보도 위 연석 4 · 짧은 끝 연석은 뺌.
-- 시험: _G.CB8 = { CLIP = {x0=-900, x1=-456, z0=-1200, z1=-1120} } (큰길 서쪽 연석 2줄), 전체 _G.CB8 = nil, 되돌리기 _G.CB8 = { UNDO = true }
--   (UNDO 는 연석·마디만 되돌림. 보도 줄임까지 되돌리려면 { UNDO = true, UNDO_SW = true }).
local SEED = 20261219
local C = {
	MIN_LEN = 25,   -- 이보다 짧은 연석(모퉁이 끝 연석)은 뺌
	END = 3,        -- 연석 끝에서 띄울 거리 (모퉁이 연석끼리 겹침)
	NEAR = 30,      -- 같은 변형끼리 최소 거리
	GAP_S = { 10, 38 },   -- 짧은 간격
	GAP_L = { 55, 140 },  -- 긴 멀쩡한 구간
	P_LONG = 0.3,   -- 다음 간격이 긴 구간일 확률
	ROAD_PAD = 2.0, -- 장애물 검사 상자: 차도 쪽으로 이만큼 (부스러짐 덩이 −1.6 까지)
}
local CLIP, UNDO, UNDO_SW = nil, false, false
if _G.CB8 then
	CLIP = _G.CB8.CLIP; UNDO = _G.CB8.UNDO; UNDO_SW = _G.CB8.UNDO_SW
	for k, v in _G.CB8 do if C[k] ~= nil then C[k] = v end end
end

local OFF = {
	Curb_Chip_A = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Chip_A_Break = Vector3.new(-0.1054, 0.3900, -0.5491),
	Curb_Chip_B = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Chip_B_Break = Vector3.new(-0.0619, 0.3900, -0.5601),
	Curb_Chip_C = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Chip_C_Break = Vector3.new(0.1501, 0.3900, -0.5957),
	Curb_Chip_D = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Chip_D_Break = Vector3.new(0.0479, 0.3900, -0.5947),
	Curb_Tilt_A = Vector3.new(-0.0003, 0.3621, -0.0645),
	Curb_Tilt_A_Break = Vector3.new(-0.0025, 0.5439, -0.4898),
	Curb_Tilt_A_Dirt = Vector3.new(-0.0000, 0.4574, 0.5611),
	Curb_Tilt_B = Vector3.new(-0.0009, 0.3751, -0.0660),
	Curb_Tilt_B_Break = Vector3.new(-0.0076, 0.3783, -0.5914),
	Curb_Tilt_B_Dirt = Vector3.new(-0.0000, 0.4577, 0.5625),
	Curb_Tilt_C = Vector3.new(0.0003, 0.3705, -0.0643),
	Curb_Tilt_C_Break = Vector3.new(0.0029, 0.5335, -0.4921),
	Curb_Tilt_C_Dirt = Vector3.new(-0.0000, 0.4488, 0.5610),
	Curb_Tilt_D = Vector3.new(-0.0007, 0.3640, -0.0696),
	Curb_Tilt_D_Break = Vector3.new(-0.0054, 0.3658, -0.7486),
	Curb_Tilt_D_Dirt = Vector3.new(-0.0000, 0.4462, 0.5656),
	Curb_Crumb_A = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Crumb_A_Break = Vector3.new(0.5342, 0.3900, -0.6837),
	Curb_Crumb_B = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Crumb_B_Break = Vector3.new(0.6687, 0.3900, -0.7939),
	Curb_Crumb_C = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Crumb_C_Break = Vector3.new(-0.3185, 0.3900, -0.7142),
	Curb_Crumb_D = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Crumb_D_Break = Vector3.new(0.0702, 0.3900, -0.8627),
	Curb_Gap_A = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Gap_A_Break = Vector3.new(0.0193, 0.3500, -0.4443),
	Curb_Gap_A_Dirt = Vector3.new(-0.0263, 0.2751, -0.0300),
	Curb_Gap_B = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Gap_B_Break = Vector3.new(-0.0546, 0.3500, -0.2674),
	Curb_Gap_B_Dirt = Vector3.new(-0.1075, 0.2758, -0.0300),
	Curb_Gap_C = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Gap_C_Break = Vector3.new(0.1413, 0.3500, -0.4569),
	Curb_Gap_C_Dirt = Vector3.new(0.1151, 0.2698, -0.0300),
	Curb_Gap_D = Vector3.new(-0.0000, 0.3500, 0.0000),
	Curb_Gap_D_Break = Vector3.new(0.0356, 0.3500, -0.3835),
	Curb_Gap_D_Dirt = Vector3.new(0.0234, 0.2641, -0.0300),
}
local LEN = { Curb_Chip_A = 2, Curb_Chip_B = 2.5, Curb_Chip_C = 3, Curb_Chip_D = 2, Curb_Tilt_A = 3, Curb_Tilt_B = 4,
	Curb_Tilt_C = 2.5, Curb_Tilt_D = 3.5, Curb_Crumb_A = 3, Curb_Crumb_B = 4, Curb_Crumb_C = 3.5, Curb_Crumb_D = 2.5,
	Curb_Gap_A = 3.5, Curb_Gap_B = 4.5, Curb_Gap_C = 3, Curb_Gap_D = 5 }
-- 종류 가중치
local KIND = { { "Chip", 0.32 }, { "Tilt", 0.24 }, { "Crumb", 0.26 }, { "Gap", 0.18 } }

local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local kit = SS.Assets.CurbDamage8
local props = workspace.Town2_Props
local roadRoot = workspace.Town2_Blockout["길"]
local function folder(parent, name)
	local f = parent:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = parent end
	return f
end
local replaced = folder(SS, "Town2_CurbReplaced")
local removed = folder(SS, "Town2_CurbShiftRemoved")
local function stash(inst, dst)
	local ov = Instance.new("ObjectValue"); ov.Name = "OrigParent"; ov.Value = inst.Parent; ov.Parent = inst
	inst.Parent = dst
end
local function unstash(inst)
	local ov = inst:FindFirstChild("OrigParent")
	if ov and ov.Value then inst.Parent = ov.Value; ov:Destroy(); return true end
	return false
end

-- ── 되돌리기: 마디 지우기, 자른 조각 지우기, 원래 연석 제자리
do local o = props:FindFirstChild("CurbDamage8"); if o then o:Destroy() end end
local nCut = 0
for _, d in roadRoot:GetDescendants() do
	if d:IsA("BasePart") and d:GetAttribute("CurbCut") then d:Destroy(); nCut += 1 end
end
local nRest = 0
for _, c in replaced:GetChildren() do if unstash(c) then nRest += 1 end end
-- 배치 때 치운 잡초(CurbGapWeed) 제자리
for _, w in removed:GetChildren() do
	if w:GetAttribute("CurbGapWeed") then w:SetAttribute("CurbGapWeed", nil); unstash(w) end
end

local d5 = props:FindFirstChild("SidewalkDamage5")
local w7 = props:FindFirstChild("SidewalkWeeds7")
local function items()
	local t = {}
	if d5 then for _, p in d5:GetChildren() do table.insert(t, p) end end
	if w7 then for _, p in w7:GetChildren() do table.insert(t, p) end end
	return t
end

-- ── 보도 줄임 되돌리기 (UNDO_SW)
local function swUndo()
	local n = 0
	for _, s in workspace.Town2_Blockout:GetDescendants() do
		if s:IsA("BasePart") and s:GetAttribute("SWOrigSize") then
			s.Size = s:GetAttribute("SWOrigSize"); s.Position = s:GetAttribute("SWOrigPos")
			s:SetAttribute("SWOrigSize", nil); s:SetAttribute("SWOrigPos", nil); s:SetAttribute("CurbShrink", nil); n += 1
		end
	end
	for _, p in items() do
		local dx, dz = p:GetAttribute("CurbShiftX") or 0, p:GetAttribute("CurbShiftZ") or 0
		if dx ~= 0 or dz ~= 0 then
			p.CFrame = p.CFrame - Vector3.new(dx, 0, dz)
			p:SetAttribute("CurbShiftX", nil); p:SetAttribute("CurbShiftZ", nil)
		end
	end
	for _, w in removed:GetChildren() do
		local dx, dz = w:GetAttribute("CurbShiftX") or 0, w:GetAttribute("CurbShiftZ") or 0
		w.CFrame = w.CFrame - Vector3.new(dx, 0, dz)
		w:SetAttribute("CurbShiftX", nil); w:SetAttribute("CurbShiftZ", nil)
		unstash(w)
	end
	return n
end
if UNDO then
	local nsw = UNDO_SW and swUndo() or 0
	CHS:SetWaypoint("CurbDamage8 undo")
	return string.format("되돌림: 조각 지움 %d, 연석 제자리 %d, 보도 되돌림 %d", nCut, nRest, nsw)
end

-- ── 연석·보도 모으기
local function bb(p)
	local h, c = p.Size / 2, p.Position
	return c.X - h.X, c.X + h.X, c.Z - h.Z, c.Z + h.Z, c.Y + h.Y
end
local function bbo(s) -- 보도 원래(줄이기 전) 범위
	local os, op = s:GetAttribute("SWOrigSize"), s:GetAttribute("SWOrigPos")
	if not os then return bb(s) end
	return op.X - os.X / 2, op.X + os.X / 2, op.Z - os.Z / 2, op.Z + os.Z / 2, op.Y + os.Y / 2
end
local curbsAll, curbs, sws = {}, {}, {}
for _, d in roadRoot:GetDescendants() do
	if d:IsA("BasePart") and d.Material == Enum.Material.Concrete and math.abs(d.Size.Y - 0.7) < 0.01 then
		table.insert(curbsAll, d)
		if d:IsA("Part") and d.Orientation.Magnitude < 0.5 and math.min(d.Size.X, d.Size.Z) < 1.05
			and math.max(d.Size.X, d.Size.Z) >= C.MIN_LEN then
			table.insert(curbs, d)
		end
	end
end
for _, d in workspace.Town2_Blockout:GetDescendants() do
	if d:IsA("BasePart") and d.MaterialVariant == "Town2_Sidewalk" then table.insert(sws, d) end
end

-- 연석 → { c, ax ("X"/"Z" = 길이 방향), sw, side (보도에서 본 연석 변: "-Z"/"+Z"/"-X"/"+X"), roadDir, a0, a1 (손상 놓을 구간) }
local jobs, skipped = {}, {}
for _, c in curbs do
	local x0, x1, z0, z1, top = bb(c)
	local ax = (x1 - x0) > (z1 - z0) and "X" or "Z"
	local inClip = true
	if CLIP then
		inClip = not (x1 < CLIP.x0 or x0 > CLIP.x1 or z1 < CLIP.z0 or z0 > CLIP.z1)
	end
	if inClip then
		local host, hostU
		for _, s in sws do
			local a0, a1, b0, b1, st = bbo(s)
			if math.abs(st - (top - 0.1)) < 0.05 then
				local ox = math.min(x1, a1) - math.max(x0, a0)
				local oz = math.min(z1, b1) - math.max(z0, b0)
				local cross, along = (ax == "X") and oz or ox, (ax == "X") and ox or oz
				if cross > 0.5 and along > 1 then
					if s:IsA("Part") then host = s else hostU = s end
				end
			end
		end
		if not host then
			table.insert(skipped, c.Name .. (hostU and "(Union보도)" or "(보도없음)"))
		else
			local a0, a1, b0, b1 = bbo(host)
			local side, roadDir
			if ax == "X" then
				if (b0 + b1) / 2 > (z0 + z1) / 2 then side = "-Z"; roadDir = Vector3.new(0, 0, -1) else side = "+Z"; roadDir = Vector3.new(0, 0, 1) end
			else
				if (a0 + a1) / 2 > (x0 + x1) / 2 then side = "-X"; roadDir = Vector3.new(-1, 0, 0) else side = "+X"; roadDir = Vector3.new(1, 0, 0) end
			end
			local lo = (ax == "X") and math.max(x0, a0) or math.max(z0, b0)
			local hi = (ax == "X") and math.min(x1, a1) or math.min(z1, b1)
			table.insert(jobs, { c = c, ax = ax, sw = host, side = side, roadDir = roadDir,
				lo = lo + C.END, hi = hi - C.END, cmin = (ax == "X") and x0 or z0, cmax = (ax == "X") and x1 or z1 })
		end
	end
end

-- ── ① 보도 줄이기 (변마다 한 번)
local nShrink, nShift, nShiftDel, uncovered = 0, 0, 0, {}
local allItems = items()
local function covered(s, side)
	-- 보도 그 변의 띠(폭 1)가 연석들로 다 덮였는지 (원래 크기 기준)
	local os, op = s:GetAttribute("SWOrigSize") or s.Size, s:GetAttribute("SWOrigPos") or s.Position
	local a0, a1, b0, b1 = op.X - os.X / 2, op.X + os.X / 2, op.Z - os.Z / 2, op.Z + os.Z / 2
	local along = (side == "-Z" or side == "+Z")
	local e = (side == "-Z") and b0 or (side == "+Z") and b1 or (side == "-X") and a0 or a1
	local lo, hi = along and a0 or b0, along and a1 or b1
	local segs = {}
	for _, c in curbsAll do
		local x0, x1, z0, z1, top = bb(c)
		if math.abs(top - (op.Y + os.Y / 2 + 0.1)) < 0.05 then
			local q0, q1 = along and z0 or x0, along and z1 or x1
			if q0 < e + 0.5 and q1 > e - 0.5 then
				table.insert(segs, { along and x0 or z0, along and x1 or z1 })
			end
		end
	end
	table.sort(segs, function(p, q) return p[1] < q[1] end)
	local cur = lo
	for _, sg in segs do
		if sg[1] > cur + 0.1 then break end
		cur = math.max(cur, sg[2])
	end
	return cur >= hi - 0.1
end
local okSide = {}
for _, j in jobs do
	local s, side = j.sw, j.side
	local key = s:GetDebugId() .. side
	if okSide[key] == nil then
		local done = string.find(s:GetAttribute("CurbShrink") or "", side, 1, true) ~= nil
		if done then
			okSide[key] = true
		elseif not covered(s, side) then
			okSide[key] = false; table.insert(uncovered, s.Name .. side)
		else
			okSide[key] = true
			if not s:GetAttribute("SWOrigSize") then s:SetAttribute("SWOrigSize", s.Size); s:SetAttribute("SWOrigPos", s.Position) end
			local a0, a1, b0, b1, st = bb(s)
			-- 이 보도 위 Kit5/Kit7 (줄이기 전 범위)
			local host = {}
			for _, p in allItems do
				if p.Parent then
					local q = p.Position
					if q.X > a0 and q.X < a1 and q.Z > b0 and q.Z < b1 and math.abs(q.Y - st) < 1 then table.insert(host, p) end
				end
			end
			local W = 1.0
			if side == "-Z" then s.Size -= Vector3.new(0, 0, W); s.Position += Vector3.new(0, 0, W / 2)
			elseif side == "-X" then s.Size -= Vector3.new(W, 0, 0); s.Position += Vector3.new(W / 2, 0, 0)
			else
				-- +X/+Z: 무늬 원점이 −W 밀림 → 위 손상·잡초도 −W
				local dv = (side == "+Z") and Vector3.new(0, 0, -W) or Vector3.new(-W, 0, 0)
				s.Size -= Vector3.new(math.abs(dv.X), 0, math.abs(dv.Z)); s.Position += dv / 2
				local att = (side == "+Z") and "CurbShiftZ" or "CurbShiftX"
				local na0, _, nb0 = bb(s)
				for _, p in host do
					p.CFrame = p.CFrame + dv
					p:SetAttribute(att, (p:GetAttribute(att) or 0) - W)
					nShift += 1
					local q, hs = p.Position, p.Size / 2
					local isWeed = p.Parent == w7
					local lim = isWeed and 0.3 or 0.05
					local out = (side == "+Z") and ((isWeed and q.Z or q.Z - math.min(hs.X, hs.Z)) < nb0 + lim)
						or ((isWeed and q.X or q.X - math.min(hs.X, hs.Z)) < na0 + lim)
					if out then stash(p, removed); nShiftDel += 1 end
				end
			end
			s:SetAttribute("CurbShrink", (((s:GetAttribute("CurbShrink") or "") .. "," .. side):gsub("^,", "")))
			nShrink += 1
		end
	end
	j.ok = okSide[key]
	task.wait()
end

-- ── ② 배치
local rng = Random.new(SEED)
local out = Instance.new("Folder"); out.Name = "CurbDamage8"
local function pickW(list)
	local tot = 0; for _, e in list do tot += e[2] end
	local r = rng:NextNumber() * tot
	for _, e in list do r -= e[2]; if r <= 0 then return e[1] end end
	return list[#list][1]
end
local obst = {}
for _, n in { "Wrecks", "RoadDamage", "RoadDamage2", "Debris", "Props" } do
	local f = props:FindFirstChild(n); if f then table.insert(obst, f) end
end
local opObst = OverlapParams.new(); opObst.FilterType = Enum.RaycastFilterType.Include; opObst.FilterDescendantsInstances = obst
local opItem = OverlapParams.new(); opItem.FilterType = Enum.RaycastFilterType.Include
opItem.FilterDescendantsInstances = { d5, w7 }
local placed = {} -- { var, pos }
local stat = { place = 0, Chip = 0, Tilt = 0, Crumb = 0, Gap = 0, block = 0, near = 0, kit5 = 0, weedMoved = 0, tris = 0, flip = 0 }
local TRI = {}
for _, p in kit:GetChildren() do TRI[p.Name] = 0 end

for _, j in jobs do
	if j.ok and j.hi - j.lo > 3 then
		local c, ax = j.c, j.ax
		local y0 = c.Position.Y - c.Size.Y / 2
		local cross = (ax == "X") and c.Position.Z or c.Position.X
		local rot = math.atan2(-j.roadDir.X, -j.roadDir.Z) -- 지역 −Z → roadDir
		local gaps = {}
		local t = j.lo + rng:NextNumber(0, C.GAP_S[2])
		while true do
			local kind = pickW(KIND)
			local vars = {}
			for _, L in { "A", "B", "C", "D" } do
				local v = "Curb_" .. kind .. "_" .. L
				local bad = false
				local sAt = t + LEN[v] / 2
				local wp = (ax == "X") and Vector3.new(sAt, 0, cross) or Vector3.new(cross, 0, sAt)
				for _, q in placed do
					if q.var == v and (q.pos - wp).Magnitude < C.NEAR then bad = true; break end
				end
				if not bad then table.insert(vars, v) end
			end
			local v = #vars > 0 and vars[rng:NextInteger(1, #vars)] or nil
			if not v then stat.near += 1; t += 6
			else
				local L = LEN[v]
				if t + L > j.hi then break end
				local mid = t + L / 2
				local wp = (ax == "X") and Vector3.new(mid, y0, cross) or Vector3.new(cross, y0, mid)
				-- 장애물: 연석 마디 + 차도 쪽 ROAD_PAD
				local boxC = wp + Vector3.new(0, 0.6, 0) + j.roadDir * (C.ROAD_PAD / 2)
				local boxS = (ax == "X") and Vector3.new(L + 1, 1.6, 1 + C.ROAD_PAD) or Vector3.new(1 + C.ROAD_PAD, 1.6, L + 1)
				local hits = workspace:GetPartBoundsInBox(CFrame.new(boxC), boxS, opObst)
				local blocked = false
				for _, h in hits do
					local rd2 = h:GetAttribute("Road2")
					if h:IsDescendantOf(props.RoadDamage2) then
						if rd2 == "Drain" then blocked = true; break end
					else blocked = true; break end
				end
				-- 연석 띠 안 Kit5 판 / Kit7 잡초
				local stripS = (ax == "X") and Vector3.new(L + 0.4, 2, 0.9) or Vector3.new(0.9, 2, L + 0.4)
				local inStrip = blocked and {} or workspace:GetPartBoundsInBox(CFrame.new(wp + Vector3.new(0, 0.6, 0)), stripS, opItem)
				local weeds = {}
				for _, h in inStrip do
					local q = h.Position
					local dc = (ax == "X") and math.abs(q.Z - cross) or math.abs(q.X - cross)
					if h.Parent == d5 then
						blocked = true; stat.kit5 += 1; break
					elseif dc < 0.55 then table.insert(weeds, h) end
				end
				if blocked then
					stat.block += 1; t += rng:NextNumber(3, 8)
				else
					for _, w in weeds do w:SetAttribute("CurbGapWeed", true); stash(w, removed); stat.weedMoved += 1 end
					table.insert(gaps, { t, t + L })
					local cf = CFrame.new(wp) * CFrame.Angles(0, rot, 0)
					for _, suf in { "", "_Break", "_Dirt" } do
						local src = kit:FindFirstChild(v .. suf)
						if src then
							local m = src:Clone()
							-- Studio 에 들어온 메시는 지역 Z 가 kit8_mesh.json 과 반대 (2026-12-12 확인: 깨진 면이 보도 쪽으로 보였음)
							-- → Y 축 180° 돌리고 위치는 X 만 뒤집음 = 길이 방향 거울상, 깨진 면·덩이는 차도 쪽
							local o = OFF[v .. suf]
							m.CFrame = cf * CFrame.new(-o.X, o.Y, o.Z) * CFrame.Angles(0, math.pi, 0)
							m:SetAttribute("Curb8", (suf == "" and "Face") or suf:sub(2))
							m:SetAttribute("CurbVar", v)
							m.Name = string.format("%04d_%s%s", stat.place + 1, v:sub(6), suf)
							m.Parent = out
							-- 방향 확인: Break 는 차도 쪽, 기욺 Dirt 는 보도 쪽
							local dd = (m.Position - wp):Dot(j.roadDir)
							if (suf == "_Break" and dd <= 0) or (suf == "_Dirt" and v:find("Tilt") and dd >= 0) then stat.flip += 1 end
						end
					end
					table.insert(placed, { var = v, pos = Vector3.new(wp.X, 0, wp.Z) })
					stat.place += 1; stat[v:match("Curb_(%a+)_")] += 1
					t = t + L + ((rng:NextNumber() < C.P_LONG) and rng:NextNumber(C.GAP_L[1], C.GAP_L[2]) or rng:NextNumber(C.GAP_S[1], C.GAP_S[2]))
				end
			end
			if t >= j.hi then break end
		end
		-- 연석 자르기
		if #gaps > 0 then
			local segs, prev = {}, j.cmin
			for _, g in gaps do table.insert(segs, { prev, g[1] }); prev = g[2] end
			table.insert(segs, { prev, j.cmax })
			for i, sg in segs do
				local len = sg[2] - sg[1]
				if len > 0.05 then
					local piece = c:Clone()
					for _, ch in piece:GetChildren() do if ch.Name == "OrigParent" then ch:Destroy() end end
					local m = (sg[1] + sg[2]) / 2
					if ax == "X" then piece.Size = Vector3.new(len, c.Size.Y, c.Size.Z); piece.Position = Vector3.new(m, c.Position.Y, c.Position.Z)
					else piece.Size = Vector3.new(c.Size.X, c.Size.Y, len); piece.Position = Vector3.new(c.Position.X, c.Position.Y, m) end
					piece:SetAttribute("CurbCut", i)
					piece.Parent = c.Parent
				end
			end
			stash(c, replaced)
		end
	end
	task.wait()
end
out.Parent = props
CHS:SetWaypoint("CurbDamage8 place")
return string.format("연석 %d (대상 %d, 뺌 %s) | 보도 줄임 %d (덮이지 않아 못 줄임 %s), 옮긴 Kit5·7 %d, 넘쳐 치움 %d | 놓음 %d (이 빠짐 %d, 기욺 %d, 부스러짐 %d, 빠짐 %d) | 막힘 %d (Kit5 %d), 가까움 %d, 치운 잡초 %d | 방향 틀림 %d | 되돌림(전 실행) 조각 %d 연석 %d",
	#curbs, #jobs, table.concat(skipped, " "), nShrink, table.concat(uncovered, " "), nShift, nShiftDel,
	stat.place, stat.Chip, stat.Tilt, stat.Crumb, stat.Gap, stat.block, stat.kit5, stat.near, stat.weedMoved, stat.flip, nCut, nRest)
