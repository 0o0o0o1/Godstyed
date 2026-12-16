-- Town2 고가 끊긴 끝 무너뜨리기 + 걸어 올라가는 경사로 (2026-12-16)
-- 사용자: "다른 고가 지금 그냥 직선으로 뚝 끊겨있어, 고가 걸어서 올라갈 수 있게 무너뜨려줘"
-- 끊긴 끝 5곳 (Town2_Blockout.고가도로 는 안 고침, 그 밖에 덧붙임):
--   KG  큰길 고가 서쪽 끝 x 228 (윗면 40.5)        : 남쪽 반 = 경사로 2띠 (땅 큰길 차도 0.6), 북쪽 반 = 들쭉날쭉 + 매달린 조각
--   DG  동쪽 고가 북쪽 끝 z −905 (윗면 40.5)       : 동쪽 반 = 경사로 2띠 (땅 지형 0.5), 서쪽 반 = 들쭉날쭉 + 매달린 조각
--   L1E L1 내려앉은 칸 동쪽 면 x 56 (윗면 68.5)    : 북쪽 반 = 경사로 2띠 (땅 L1 앞길 24.6, 각도 28°/26.5°), 남쪽 반 = 들쭉날쭉 + 매달림
--   L1W L1 내려앉은 칸 서쪽 면 x −56               : 남쪽 반 긴 조각이 땅까지 매달림, 북쪽 반 짧게 매달림 (경사로 발치 앞은 비움)
--   L1X L1 고가 서쪽 끝 x −446                     : 들쭉날쭉 5띠 + 매달린 조각 2
-- 원래 떨어진 칸(큰길·동쪽)·내려앉은 칸(L1 2)은 ServerStorage.Town2_OverpassRamps_Bin 으로 (속성 From = 원래 부모 경로 + ObjectValue ORP_Parent).
-- 새 조각과 겹치는 블록아웃 잔해·끊긴 면 철근 파트도 같은 Bin 으로. 다시 돌리면 Bin 을 먼저 제자리로 되돌린 뒤 새로 만듦.
-- 출력: Workspace.Town2_OverpassRamps. 경사로 길찾기 시작·끝 점은 F 의 속성 PF_<끝>_<띠> = "x,y,z;x,y,z".
-- _G.ORP_STAGE = 1 (만들기) / 2 (겹침·길찾기 검사)
-- 레이캐스트: Exclude {Town2_Props} 금지(Studio 멈춤). 땅은 Include {Terrain, 길, 오르내림}.
local STAGE = _G.ORP_STAGE or 1
local V = Vector3.new
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local BOALL = workspace.Town2_Blockout
local BO = BOALL["고가도로"]
local SIGNS = { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) }
local function corners(p) local t, h = {}, p.Size / 2; for _, s in ipairs(SIGNS) do table.insert(t, p.CFrame:PointToWorldSpace(h * s)) end; return t end
local function frame(p, dir) dir = dir.Unit; local up = (V(0, 1, 0) - dir * dir.Y).Unit; return CFrame.fromMatrix(p, dir, up) end
local function groundList()
	local t = { T }
	for _, n in ipairs({ "길", "오르내림", "옹벽절벽" }) do if BOALL:FindFirstChild(n) then table.insert(t, BOALL[n]) end end
	return t
end
local GL = groundList()
local function groundY(x, z)
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = GL
	local r = workspace:Raycast(V(x, 130, z), V(0, -200, 0), rp); return r and r.Position.Y or 0.5
end

if STAGE == 1 then
	local old = workspace:FindFirstChild("Town2_OverpassRamps"); if old then old:Destroy() end
	local function pathOf(o) local t = {}; while o and o ~= game do table.insert(t, 1, o.Name); o = o.Parent end; return table.concat(t, "/") end
	local function resolve(p) local o = game; for s in string.gmatch(p, "[^/]+") do o = o and o:FindFirstChild(s) end; return o end
	local bin = SS:FindFirstChild("Town2_OverpassRamps_Bin")
	if bin then
		for _, c in ipairs(bin:GetChildren()) do
			local ov = c:FindFirstChild("ORP_Parent"); local p = ov and ov.Value or resolve(c:GetAttribute("From") or "")
			if ov then ov:Destroy() end
			if p then c.Parent = p end
		end
	else bin = Instance.new("Folder"); bin.Name = "Town2_OverpassRamps_Bin"; bin.Parent = SS end
	local binned = 0
	local function toBin(o)
		o:SetAttribute("From", pathOf(o.Parent))
		local ov = Instance.new("ObjectValue"); ov.Name = "ORP_Parent"; ov.Value = o.Parent; ov.Parent = o
		o.Parent = bin; binned += 1
	end

	-- 원본 (Bin 으로 옮기기 전에 모음 — Clone 원본으로만 씀)
	local deckSrc, rebarSrc, rubSrc = {}, {}, {}
	for _, p in ipairs(BO:GetDescendants()) do
		if p:IsA("BasePart") then
			local q, n = p.Position, p.Parent.Name
			if n == "L1 고가 데크" and math.abs(q.X + 408) < 0.5 and q.Z > -1560 and q.Z < -1512 then table.insert(deckSrc, p)
			elseif n == "L1 고가 끊긴 면 철근" then table.insert(rebarSrc, p)
			elseif n == "L1 고가 잔해" then table.insert(rubSrc, p) end
		end
	end
	assert(#deckSrc == 10 and #rebarSrc > 0 and #rubSrc > 0, "원본 수 " .. #deckSrc .. "/" .. #rebarSrc .. "/" .. #rubSrc)

	-- 원래 떨어진·내려앉은 칸 → Bin. 그 위에 놓인 소품(차선 RoadPaint 등)도 같이 (안 옮기면 공중에 뜸)
	local spans = {}
	for _, c in ipairs(BO:GetChildren()) do
		if c.Name == "큰길 고가 떨어진 칸" or c.Name == "동쪽 고가 떨어진 칸" or c.Name == "L1 고가 내려앉은 칸" then table.insert(spans, c) end
	end
	local props = workspace:FindFirstChild("Town2_Props")
	if props then
		local mn, mx = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
		for _, c in ipairs(spans) do
			for _, p in ipairs(c:GetDescendants()) do if p:IsA("BasePart") then for _, w in ipairs(corners(p)) do mn = mn:Min(w); mx = mx:Max(w) end end end
		end
		local rpS = RaycastParams.new(); rpS.FilterType = Enum.RaycastFilterType.Include; rpS.FilterDescendantsInstances = spans
		local onSpan = {}
		for _, p in ipairs(props:GetDescendants()) do
			if p:IsA("BasePart") then
				local q = p.Position
				if q.X > mn.X - 2 and q.X < mx.X + 2 and q.Z > mn.Z - 2 and q.Z < mx.Z + 2 and q.Y > mn.Y - 2 and q.Y < mx.Y + 4 then
					local r = workspace:Raycast(q + V(0, 0.3, 0), V(0, -2, 0), rpS)
					if r then onSpan[(p.Parent:IsA("Model") and p.Parent) or p] = true end
				end
			end
		end
		for o in pairs(onSpan) do if o.Parent then toBin(o) end end
	end
	for _, c in ipairs(spans) do toBin(c) end

	local F = Instance.new("Folder"); F.Name = "Town2_OverpassRamps"; F.Parent = workspace
	local function model(n, par) local m = Instance.new("Model"); m.Name = n; m.Parent = par or F; return m end
	local rng = Random.new(91217)
	local log = {}

	-- 데크 띠 조각 (town2_overpass_west.lua 와 같음 + 띠마다 부품별 길이 제한 st[5] = {이름 = {x0, x1}})
	local SRC_D = CFrame.new(-408, 68.55, -1536)
	local CONC_TOP = Color3.fromRGB(150, 147, 140)
	local function frag(par, cf, strips, fallen)
		for _, st in ipairs(strips) do
			local z0, z1 = st[1], st[2]
			for _, s in ipairs(deckSrc) do
				local x0, x1 = st[3], st[4]
				local cl = st[5] and st[5][s.Name]
				if cl then x0 = math.max(x0, cl[1]); x1 = math.min(x1, cl[2]) end
				local rel = SRC_D:ToObjectSpace(s.CFrame); local k = s.CFrame
				local ax = { k.RightVector, k.UpVector, k.LookVector }; local d = { s.Size.X, s.Size.Y, s.Size.Z }
				local iL, iW
				for i = 1, 3 do if math.abs(ax[i].X) > 0.9 then iL = i elseif math.abs(ax[i].Z) > 0.9 then iW = i end end
				local zc = rel.Position.Z; local a, b = math.max(zc - d[iW] / 2, z0), math.min(zc + d[iW] / 2, z1)
				if b - a > 0.05 and x1 - x0 > 0.1 then
					d[iL] = x1 - x0; d[iW] = b - a
					local c = s:Clone(); c.Size = V(d[1], d[2], d[3])
					c.CFrame = cf * (CFrame.new((x0 + x1) / 2, rel.Position.Y, (a + b) / 2) * rel.Rotation); c.Anchored = true
					if s.Name == "윗판" then
						if fallen then c.Material = Enum.Material.Concrete; c.Color = CONC_TOP
						else c.Material = Enum.Material.Asphalt; c.Color = Color3.fromRGB(62, 62, 64) end
					end
					c.Parent = par
				end
			end
		end
	end
	-- 철근: cf = 면 가운데(윗면 높이), X = 바깥, Y = 위, Z = 가로. zones = {{za, zb, y0, y1, 개수}}
	local function rebar(par, cf, zones)
		for _, zn in ipairs(zones) do
			if zn[2] > zn[1] then
				for i = 1, zn[5] do
					local s = rebarSrc[rng:NextInteger(1, #rebarSrc)]
					local c = s:Clone(); local len = rng:NextNumber(1.8, 7)
					c.Size = V(len, 0.2, 0.2)
					local o = V(0, rng:NextNumber(zn[3], zn[4]), rng:NextNumber(zn[1], zn[2]))
					local bend = CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.7, 0.15))
					c.CFrame = cf * CFrame.new(o) * bend * CFrame.new(len / 2 - 0.3, 0, 0)
					c.Name = "철근"; c.Anchored = true; c.Parent = par
				end
			end
		end
	end
	local function stripRebar(par, cf, st, ends)
		local z0, z1 = st[1], st[2]
		local function zones(a, b)
			local w = b - a
			return { { a + 0.4, b - 0.4, -1.4, -0.2, math.max(2, math.floor(w / 4)) }, { math.max(a, -11.5), math.min(b, 11.5), -6.2, -1.8, math.max(1, math.floor(w / 5)) } }
		end
		if string.find(ends, "+") then rebar(par, cf * CFrame.new(st[4], 0, 0), zones(z0, z1)) end
		if string.find(ends, "-") then rebar(par, cf * CFrame.new(st[3], 0, 0) * CFrame.Angles(0, math.pi, 0), zones(-z1, -z0)) end
	end
	local function minYOf(m)
		local y, at = math.huge, nil
		for _, p in ipairs(m:GetDescendants()) do
			if p:IsA("BasePart") and p.Name ~= "철근" then for _, w in ipairs(corners(p)) do if w.Y < y then y = w.Y; at = w end end end
		end
		return y, at
	end
	local function settle(m, ground, sink)
		local dy = ground - sink - minYOf(m)
		for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CFrame += V(0, dy, 0) end end
		return dy
	end
	local function hitsOther(m)
		local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { T, m }
		for _, p in ipairs(m:GetDescendants()) do
			if p:IsA("BasePart") and p.Name ~= "철근" then
				for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
					if h.Parent.Name ~= "잔해띠" and h.Name ~= "철근" then return h end
				end
			end
		end
		return nil
	end

	---------------------------------------------------------------- 경사로
	local GAP = 0.8 -- 이음 틈 (윗면에서): 경사로 윗판 밑 모서리가 데크 안으로 안 들어가게
	local function lift(cf, lz) return cf * CFrame.new(0, 0, lz) end
	-- E = 끊긴 면 (윗면 + 0.05, X 바깥). st = {z0, z1, hinge x, 각도°, capOut(교각 머리보가 면 밖으로 나온 길이, 없으면 0)}
	local function ramp(par, key, E, st)
		local z0, z1, hx, deg, capOut = st[1], st[2], st[3], st[4], st[5] or 0
		local th = math.rad(deg); local sn, cs = math.sin(th), math.cos(th)
		if hx > 0 then frag(par, E, { { z0, z1, 0.02, hx } }, false) end
		local R = E * CFrame.new(hx + GAP, 0, 0) * CFrame.Angles(0, 0, -th)
		local function gMax(L)
			local g = -1e9
			for _, zz in ipairs({ z0 + 0.5, (z0 + z1) / 2, z1 - 0.5 }) do
				for _, xx in ipairs({ L - 1, L + 2, L + 6 }) do
					local w = (R * CFrame.new(xx, -1.55, zz)).Position; g = math.max(g, groundY(w.X, w.Z))
				end
			end
			return g
		end
		local L, gy = 60, 0
		for i = 1, 5 do
			gy = gMax(L)
			local yb = (R * CFrame.new(L, -1.55, 0)).Position.Y
			L = L + (yb - (gy + 0.05)) / sn
		end
		-- 거더: 위쪽은 데크(와 머리보) 밖에서, 아래쪽은 땅 위에서 끝남 (부서져 없어짐)
		local gH = math.max(6.55 * sn + 0.3, capOut + 0.4 - (hx + GAP) + 6.55 * sn) / cs
		local xe = L - (5.0 * cs + 0.4) / sn
		local G = { { gH, xe } }
		frag(par, R, { { z0, z1, 0, L, { ["거더"] = G[1], ["거더 옆"] = G[1] } } }, false)
		rebar(par, R * CFrame.new(gH, 0, 0) * CFrame.Angles(0, math.pi, 0), { { -z1 + 1, -z0 - 1, -6, -2.2, 5 } })
		rebar(par, R * CFrame.new(xe, 0, 0), { { math.max(z0, -11.5) + 0.5, math.min(z1, 11.5) - 0.5, -6, -2.2, 4 } })
		-- 발치 쐐기 (방호벽 쪽 1.9 는 빼고): 높이 = 윗판 끝 위 모서리, 기울기 18°
		local ga, gb = math.max(z0, -17.9), math.min(z1, 17.9)
		local zc = (ga + gb) / 2
		local tc = (R * CFrame.new(L, -0.05, zc)).Position
		local d = R.RightVector; d = V(d.X, 0, d.Z).Unit
		local h = tc.Y - (gy + 0.03)
		local len = h / math.tan(math.rad(18))
		local w = Instance.new("WedgePart"); w.Name = "발치 쐐기"; w.Anchored = true
		w.Material = Enum.Material.Concrete; w.Color = Color3.fromRGB(128, 124, 116)
		w.TopSurface = Enum.SurfaceType.Smooth; w.BottomSurface = Enum.SurfaceType.Smooth
		w.Size = V(gb - ga, h, len)
		local across = E.ZVector
		local c0 = V(tc.X, gy + 0.03 + h / 2, tc.Z) + d * (len / 2 + 0.02)
		w.CFrame = CFrame.fromMatrix(c0, across, V(0, 1, 0)) -- Z = across × up
		w.Parent = par
		-- 높은 쪽이 경사로(−d) 쪽인지 레이로 확인, 아니면 180°
		local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { w }
		local function hAt(p) local r = workspace:Raycast(p + V(0, 50, 0), V(0, -100, 0), rp); return r and r.Position.Y or -1e9 end
		if hAt(c0 - d * len * 0.4) < hAt(c0 + d * len * 0.4) then w.CFrame = w.CFrame * CFrame.Angles(0, math.pi, 0) end
		-- 길찾기 점: 발치 앞 땅 → 데크 위 (면에서 안쪽 14)
		local s = V(tc.X, gy + 2.5, tc.Z) + d * (len + 7)
		local e = (lift(E, zc) * CFrame.new(-14, 2.5, 0)).Position
		F:SetAttribute("PF_" .. key, string.format("%.2f,%.2f,%.2f;%.2f,%.2f,%.2f", s.X, s.Y, s.Z, e.X, e.Y, e.Z))
		return L
	end

	---------------------------------------------------------------- 매달린 조각 (거더 밑 모서리를 축으로 바깥으로 꺾임)
	-- piv = 면 기준 축 (x, y), a = 꺾인 각도°, strips (x 0..길이), rest = true 면 끝 모서리가 땅에 닿게 길이를 맞춤
	local function hang(name, E, piv, a, strips, rest)
		local m = model(name)
		local P = E * CFrame.new(piv[1], piv[2], 0) * CFrame.Angles(0, 0, -math.rad(a)) * CFrame.new(0, 6.55, 0)
		local sa = math.sin(math.rad(a))
		for it = 1, 5 do
			m:ClearAllChildren()
			frag(m, P, strips, false)
			local y, at = minYOf(m)
			local g = groundY(at.X, at.Z)
			local want
			if y < g + 0.05 then want = g + 0.06 elseif rest and y > g + 0.3 then want = g + 0.1 end
			if not want then break end
			local dl = (y - want) / sa
			for _, st in ipairs(strips) do st[4] = st[4] + dl end
		end
		for _, st in ipairs(strips) do stripRebar(m, P, st, "+") end
		return m
	end

	-- 들쭉날쭉 연장 띠 (면에 붙음, 서 있는 데크)
	local function ext(name, E, strips)
		local m = model(name)
		for _, st in ipairs(strips) do st[3] = 0.02 end
		frag(m, E, strips, false)
		for _, st in ipairs(strips) do stripRebar(m, E, st, "+") end
		return m
	end

	---------------------------------------------------------------- 끝마다
	-- KG 큰길 서쪽 끝: 로컬 z = −(월드 z + 1160) → z+ = 남쪽
	local E_KG = frame(V(228, 40.55, -1160), V(-1, 0, 0))
	do
		local m = model("큰길 끝 경사로")
		ramp(m, "KG_A", E_KG, { 1.2, 9.4, 0, 28 })
		ramp(m, "KG_B", E_KG, { 9.7, 20, 2.6, 28 })
		ext("큰길 끝 들쭉날쭉", E_KG, { { -20, -11.6, 0, 6.2 }, { -11.3, -4.2, 0, 2.0 }, { -3.9, 1.0, 0, 4.6 } })
		hang("큰길 끝 매달린 조각 1", E_KG, { 2.3, -6.55 }, 72, { { -11.0, -7.6, 0, 17.5 }, { -7.3, -4.5, 0, 13.5 } })
		hang("큰길 끝 매달린 조각 2", E_KG, { 6.5, -6.55 }, 46, { { -20, -12.0, 0, 8.5 } })
	end
	-- DG 동쪽 고가 북쪽 끝: 로컬 z = 840 − 월드 x → z− = 동쪽
	local E_DG = frame(V(840, 40.55, -905), V(0, 0, 1))
	do
		local m = model("동쪽 끝 경사로")
		ramp(m, "DG_A", E_DG, { -9.4, -1.2, 1.8, 28 })
		ramp(m, "DG_B", E_DG, { -20, -9.7, 0, 28 })
		ext("동쪽 끝 들쭉날쭉", E_DG, { { -1.0, 3.9, 0, 3.4 }, { 4.2, 12.6, 0, 7.8 }, { 12.9, 20, 0, 1.6 } })
		hang("동쪽 끝 매달린 조각 1", E_DG, { 1.9, -6.55 }, 64, { { 12.9, 20, 0, 13 } })
		hang("동쪽 끝 매달린 조각 2", E_DG, { 3.7, -6.55 }, 78, { { -0.7, 3.6, 0, 9 } })
	end
	-- L1E 내려앉은 칸 동쪽 면 x 56: 로컬 z = −(월드 z + 1536) → z+ = 북쪽. 머리보가 면 밖 3.5
	local E_L1E = frame(V(56, 68.55, -1536), V(-1, 0, 0))
	do
		local m = model("L1 가운데 경사로")
		ramp(m, "L1_A", E_L1E, { 1.2, 9.4, 0, 28, 3.5 })
		ramp(m, "L1_B", E_L1E, { 9.7, 15.8, 0, 26.5, 3.5 }) -- 발치가 광장 연석(z −1552..−1553) 에 안 닿게, 방호벽 띠는 따로 매달림
		hang("L1 가운데 동쪽 매달린 조각 3", E_L1E, { 3.9, -7.05 }, 60, { { 16.1, 20, 0, 10 } })
		ext("L1 가운데 동쪽 면 들쭉날쭉", E_L1E, { { -20, -13.2, 0, 3.1 }, { -12.9, -6.0, 0, 7.4 }, { -5.7, 1.0, 0, 1.2 } })
		hang("L1 가운데 동쪽 매달린 조각 1", E_L1E, { 7.7, -6.55 }, 68, { { -12.6, -6.3, 0, 20 } })
		hang("L1 가운데 동쪽 매달린 조각 2", E_L1E, { 3.9, -7.05 }, 55, { { -20, -13.5, 0, 12 } })
	end
	-- L1W 서쪽 면 x −56: 로컬 z = 월드 z + 1536 → z+ = 남쪽 (경사로는 북쪽 = z−)
	local E_L1W = frame(V(-56, 68.55, -1536), V(1, 0, 0))
	do
		ext("L1 가운데 서쪽 면 들쭉날쭉", E_L1W, { { -20, -9.0, 0, 1.4 }, { -8.7, 1.1, 0, 4.2 } })
		hang("L1 가운데 서쪽 매달린 칸 (땅까지)", E_L1W, { 3.9, -7.05 }, 66, { { 1.4, 9.6, 0, 40 }, { 9.9, 20, 0, 36 } }, true)
		hang("L1 가운데 서쪽 매달린 조각", E_L1W, { 4.5, -6.55 }, 78, { { -8.4, 0.8, 0, 13 } })
		hang("L1 가운데 서쪽 매달린 조각 2", E_L1W, { 3.9, -7.05 }, 70, { { -19.5, -9.3, 0, 8 } })
	end
	-- L1X 서쪽 끝 x −446: 로컬 z = −(월드 z + 1536)
	local E_L1X = frame(V(-446, 68.55, -1536), V(-1, 0, 0))
	do
		ext("L1 서쪽 끝 들쭉날쭉", E_L1X, { { -20, -14.4, 0, 4.4 }, { -14.1, -5.3, 0, 9.2 }, { -5.0, 3.6, 0, 2.2 }, { 3.9, 11.8, 0, 6.0 }, { 12.1, 20, 0, 1.4 } })
		hang("L1 서쪽 끝 매달린 조각 1", E_L1X, { 9.5, -6.55 }, 63, { { -13.8, -9.6, 0, 15 }, { -9.3, -5.6, 0, 12 } })
		hang("L1 서쪽 끝 매달린 조각 2", E_L1X, { 6.3, -6.55 }, 80, { { 4.2, 11.5, 0, 9 } })
		hang("L1 서쪽 끝 매달린 조각 3", E_L1X, { 1.7, -6.55 }, 52, { { 12.4, 20, 0, 6.5 } })
	end

	---------------------------------------------------------------- 새 조각과 겹치는 블록아웃 잔해·철근 → Bin
	local soft = {}
	for _, c in ipairs(BO:GetChildren()) do if string.find(c.Name, "잔해") or string.find(c.Name, "철근") then table.insert(soft, c) end end
	local opS = OverlapParams.new(); opS.FilterType = Enum.RaycastFilterType.Include; opS.FilterDescendantsInstances = soft
	local hitSoft = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "철근" then for _, h in ipairs(workspace:GetPartsInPart(p, opS)) do hitSoft[h] = true end end
	end
	for h in pairs(hitSoft) do toBin(h) end

	---------------------------------------------------------------- 떨어진 작은 조각 (구역 안 빈자리)
	local fallenList = {}
	local function placeFrag(name, zone, strips, yawR, rollR, pitchR, flip)
		for try = 1, 200 do
			local m = model(name)
			local cx, cz = rng:NextNumber(zone[1], zone[2]), rng:NextNumber(zone[3], zone[4])
			local cf = CFrame.new(cx, 40, cz) * CFrame.Angles(0, math.rad(rng:NextNumber(yawR[1], yawR[2])), 0)
				* CFrame.Angles(math.rad(rng:NextNumber(rollR[1], rollR[2])), 0, 0) * CFrame.Angles(0, 0, math.rad(rng:NextNumber(pitchR[1], pitchR[2])))
			if flip then cf = cf * CFrame.Angles(math.pi, 0, 0) end
			frag(m, cf, strips, true)
			for _, st in ipairs(strips) do stripRebar(m, cf, st, "+-") end
			local g = -1e9
			for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then for _, w in ipairs(corners(p)) do g = math.max(g, groundY(w.X, w.Z)) end end end
			settle(m, g, 0.0)
			for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CFrame += V(0, 0.04, 0) end end
			local inside = true
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("BasePart") and p.Name ~= "철근" then
					for _, w in ipairs(corners(p)) do if w.X < zone[5] or w.X > zone[6] or w.Z < zone[7] or w.Z > zone[8] then inside = false end end
				end
			end
			if inside and not hitsOther(m) then table.insert(fallenList, m); return m end
			m:Destroy()
		end
		table.insert(log, "못 놓음 " .. name)
	end
	placeFrag("큰길 끝 떨어진 조각", { 178, 212, -1153, -1146, 168, 225, -1159, -1136 }, { { -6, 5.5, -5, 4.5 } }, { 0, 360 }, { -6, 6 }, { -5, 5 })
	placeFrag("동쪽 끝 떨어진 조각", { 826, 834, -890, -862, 816, 839.5, -903, -845 }, { { 4, 20, -6.5, 6 } }, { 0, 360 }, { -8, 8 }, { -6, 6 })
	placeFrag("동쪽 끝 떨어진 조각 (뒤집힘)", { 826, 834, -880, -850, 816, 839.5, -903, -840 }, { { -7, 3, -4, 4 } }, { 0, 360 }, { -6, 6 }, { -6, 6 }, true)

	---------------------------------------------------------------- 잔해 (경사로 발치 앞은 비움, 실제 모양으로 겹침 검사)
	local rubM = model("잔해")
	local clear = {} -- 경사로 발치 앞 + 경사로 밑 걷는 곳
	for _, k in ipairs({ "KG_A", "KG_B", "DG_A", "DG_B", "L1_A", "L1_B" }) do
		local s = F:GetAttribute("PF_" .. k)
		if s then
			local a = string.split(string.split(s, ";")[1], ",")
			table.insert(clear, V(tonumber(a[1]), 0, tonumber(a[3])))
		end
	end
	local function isClear(x, z) for _, c in ipairs(clear) do if (V(x, 0, z) - c).Magnitude < 13 then return false end end; return true end
	local opR = OverlapParams.new(); opR.FilterType = Enum.RaycastFilterType.Exclude; opR.FilterDescendantsInstances = { T, rubM }
	local function rubble(cx, cz, rx, rz, n, kmax)
		local put = 0
		for i = 1, n do
			for try = 1, 12 do
				local x, z = cx + rng:NextNumber(-rx, rx), cz + rng:NextNumber(-rz, rz)
				if isClear(x, z) then
					local s = rubSrc[rng:NextInteger(1, #rubSrc)]
					local c = s:Clone(); c.Size = s.Size * rng:NextNumber(0.35, kmax or 1.2)
					c.CFrame = CFrame.new(x, 50, z) * CFrame.Angles(rng:NextNumber(-0.25, 0.25), rng:NextNumber(-3.1, 3.1), rng:NextNumber(-0.25, 0.25))
					local g = -1e9; local lo = math.huge
					for _, w in ipairs(corners(c)) do g = math.max(g, groundY(w.X, w.Z)); lo = math.min(lo, w.Y) end
					c.CFrame += V(0, g + 0.03 - lo, 0)
					c.Anchored = true; c.Parent = rubM
					local bad = false
					for _, h in ipairs(workspace:GetPartsInPart(c, opR)) do if h.Parent.Name ~= "잔해띠" then bad = true; break end end
					if not bad then put += 1; break end
					c:Destroy()
				end
			end
		end
		return put
	end
	local nr = 0
	nr += rubble(196, -1150, 26, 8, 22)        -- 큰길 끝 북쪽 반 밑
	nr += rubble(176, -1170, 14, 9, 10, 0.9)   -- 큰길 경사로 옆·밑
	nr += rubble(830, -870, 8, 30, 22)         -- 동쪽 끝 서쪽 반 밑
	nr += rubble(850, -880, 9, 20, 10, 0.9)    -- 동쪽 경사로 밑
	nr += rubble(-38, -1526, 9, 9, 14)         -- L1 서쪽 면 매달린 칸 발치
	nr += rubble(30, -1525, 12, 8, 12)         -- L1 동쪽 면 남쪽 반 밑
	nr += rubble(10, -1548, 20, 7, 10, 0.9)    -- L1 경사로 밑
	nr += rubble(-455, -1528, 6, 7, 8, 0.9)    -- L1 서쪽 끝 밑
	for i = 1, 18 do -- 땅에 흩어진 철근
		local pts = { { 196, -1150, 26, 9 }, { 830, -870, 9, 30 }, { 0, -1526, 40, 9 } }
		local q = pts[(i % 3) + 1]
		local x, z = q[1] + rng:NextNumber(-q[3], q[3]), q[2] + rng:NextNumber(-q[4], q[4])
		if isClear(x, z) then
			local s = rebarSrc[rng:NextInteger(1, #rebarSrc)]; local c = s:Clone(); local len = rng:NextNumber(2, 8)
			c.Size = V(len, 0.2, 0.2); c.CFrame = CFrame.new(x, groundY(x, z) + 0.12, z) * CFrame.Angles(0, rng:NextNumber(-3.1, 3.1), rng:NextNumber(-0.05, 0.05))
			c.Name = "철근"; c.Anchored = true; c.Parent = rubM
		end
	end

	local n = 0; for _, d in ipairs(F:GetDescendants()) do if d:IsA("BasePart") then n += 1 end end
	return string.format("파트 %d, 떨어진 조각 %d, 잔해 %d, Bin %d %s", n, #fallenList, nr, binned, table.concat(log, " "))
end

if STAGE == 2 then
	local F = workspace.Town2_OverpassRamps
	local out = {}
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F, T }
	local hits = {}
	for _, p in ipairs(F:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "철근" then
			for _, h in ipairs(workspace:GetPartsInPart(p, op)) do
				if h.Parent.Name ~= "잔해띠" and h.Name ~= "철근" then
					local k = h:GetFullName() .. " ← " .. p.Parent.Name .. "/" .. p.Name
					hits[k] = (hits[k] or 0) + 1
				end
			end
		end
	end
	local nh = 0
	for k, v in pairs(hits) do nh += 1; if nh <= 40 then table.insert(out, "겹침 " .. k .. " ×" .. v) end end
	table.insert(out, "겹침 종류 " .. nh)
	-- 자기들끼리 (모델 vs 모델, 잔해·철근 제외)
	local opS = OverlapParams.new(); opS.FilterType = Enum.RaycastFilterType.Include; opS.FilterDescendantsInstances = { F }
	local selfHits = {}
	for _, c in ipairs(F:GetChildren()) do
		if c.Name ~= "잔해" then
			for _, p in ipairs(c:GetDescendants()) do
				if p:IsA("BasePart") and p.Name ~= "철근" then
					for _, h in ipairs(workspace:GetPartsInPart(p, opS)) do
						local a = h; while a.Parent ~= F do a = a.Parent end
						if a ~= c and a.Name ~= "잔해" and h.Name ~= "철근" then selfHits[c.Name .. " ↔ " .. a.Name] = true end
					end
				end
			end
		end
	end
	for k in pairs(selfHits) do table.insert(out, "자기 " .. k) end
	-- 공중에 뜬 차선·고가 소품 (밑 1.5 안에 아무것도 없음, 끝 5곳 둘레)
	local boxes = { { 140, 232, -1190, -1130 }, { 815, 865, -910, -810 }, { -62, 62, -1560, -1510 }, { -470, -440, -1560, -1510 } }
	local P = workspace.Town2_Props
	local rpF = RaycastParams.new(); rpF.FilterType = Enum.RaycastFilterType.Exclude; rpF.FilterDescendantsInstances = { P }
	local nf = 0
	for _, kit in ipairs({ "RoadPaint", "Overpass7", "Puddles11", "RoadDamage4" }) do
		local k = P:FindFirstChild(kit)
		if k then
			for _, p in ipairs(k:GetDescendants()) do
				if p:IsA("BasePart") then
					local q = p.Position
					for _, b in ipairs(boxes) do
						if q.X > b[1] and q.X < b[2] and q.Z > b[3] and q.Z < b[4] and not workspace:Raycast(q + V(0, 0.3, 0), V(0, -1.5, 0), rpF) then nf += 1 end
					end
				end
			end
		end
	end
	table.insert(out, "뜬 차선·바닥 소품 " .. nf)
	local PS = game:GetService("PathfindingService")
	local function test(a, b, label)
		local p = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok = pcall(function() p:ComputeAsync(a, b) end)
		table.insert(out, label .. ": " .. (ok and p.Status.Name or "오류"))
	end
	for _, k in ipairs({ "KG_A", "KG_B", "DG_A", "DG_B", "L1_A", "L1_B" }) do
		local s = F:GetAttribute("PF_" .. k)
		if s then
			local ab = string.split(s, ";"); local a, b = string.split(ab[1], ","), string.split(ab[2], ",")
			local A, B = V(tonumber(a[1]), tonumber(a[2]), tonumber(a[3])), V(tonumber(b[1]), tonumber(b[2]), tonumber(b[3]))
			test(A, B, "경사로 " .. k .. " 땅→데크")
			test(B, A, "경사로 " .. k .. " 데크→땅")
		end
	end
	test(V(-420, 26, -1560), V(-500, 106, -1916), "L1 앞길 → 언덕길 → L2 위")
	test(V(120, 3, -1168), V(260, 3, -1168), "큰길 고가 밑 동서")
	test(V(0, 27, -1500), V(0, 27, -1580), "대계단 위 → L1 고가 밑 북쪽")
	return table.concat(out, "\n")
end
