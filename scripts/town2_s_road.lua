-- 언덕길 윗끝 ↔ L1 앞길 S자 길을 매끈한 S 로 (Town2 place 82342558870429, 2026-12-23, 사용자 "자연스러운 s자로 만들어줘")
-- 까닭: 남쪽 연석은 완만한 S(R 107)인데 북쪽은 R 10 모퉁이로 꺾여 차도가 가운데서 확 넓어지고, 차선은 짧은 직선 토막이라 각졌음.
-- 바꿈 (HJ·HC 위에 얹은 층. HJ·HC 는 안 돌림):
--  · 북쪽 연석 = z −1556 → −1520, x −521..−428 에서 5차 곡선(양 끝에서 휘는 정도 0). 폭이 20 → 32 로 천천히 넓어짐
--  · 남쪽 연석(HC) 은 그대로, 뒤 보도는 연석과 나란히 (폭 6 → 15)
--  · 차도 = 메시 한 장 (x −522..−413), 북쪽·남쪽 보도 = 쐐기(충돌) → town2_sidewalk_curves.lua 가 메시로 덮음
--  · 흰 선·노란 두 줄 = 휘어진 띠 메시 (합친 차선 메시에서 이 구간 조각만 뺌)
-- _G.SR = {stage = "make"} 새로 올려 놓기 / "place" DATA 로 놓기 / "undo" 되돌리기 / "check" 검사
-- 순서: 먼저 _G.SC={stage="undo",only="Town2_Hill"} → SR make/place → _G.SC={stage="make",only="Town2_SRoad"}
-- 되돌리기: SC undo only="Town2_SRoad" → SR undo → SC make only="Town2_Hill". HC·HJ 를 되돌리려면 SR undo 가 먼저.
assert(game.PlaceId == 82342558870429)
local OPT = _G.SR or { stage = "check" }
local AS, SS, WS = game:GetService("AssetService"), game:GetService("ServerStorage"), workspace
local OUT, STASH = "Town2_SRoad", "Town2_SRoad_Stash"
local DATA = [[
road=76878563818080
HillPaint_p1_-1_-3=126153873931400
HillPaint_p2_-1_-3=91040178647772
RoadPaint_p2_-2_-4=90023315199526
white=126000407684132
yellow=124610972888519
]]
local V2, V3 = Vector2.new, Vector3.new
local ids, log = {}, {}
for k, i in DATA:gmatch("([^\n=]+)=(%d+)") do ids[k] = tonumber(i) end
local function put(...) log[#log + 1] = string.format(...) end

-- ── 선 ─────────────────────────────────────────────
local YR, YW = 24.6, 25.1
local XS, XE = -522, -423.4 -- 남쪽(HC 와 같음)
local RS = (((XE - XS) / 2) ^ 2 + 144) / 24
local N0, N1 = -521, -428
local function q5(t) t = math.clamp(t, 0, 1) return t ^ 3 * (10 - 15 * t + 6 * t * t) end
local function q3(t) t = math.clamp(t, 0, 1) return t * t * (3 - 2 * t) end
local function S(x)
	if x <= XS then return -1576 elseif x >= XE then return -1552 end
	local m = (XS + XE) / 2
	if x < m then return -1576 + RS - math.sqrt(RS * RS - (x - XS) ^ 2) end
	return -1552 - RS + math.sqrt(RS * RS - (XE - x) ^ 2)
end
local function N(x) return -1556 + 36 * q5((x - N0) / (N1 - N0)) end
local NOSE = V2(-446, -1536) -- 분리대 끝
local e0 = NOSE.Y - (S(NOSE.X) + N(NOSE.X)) / 2
local function C(x) return (S(x) + N(x)) / 2 + e0 * q3((x + 486) / 40) end
local function grad(f, x) return (f(x + .05) - f(x - .05)) / .1 end
local function offP(f, x, o) local g = grad(f, x) local n = math.sqrt(1 + g * g) return V2(x - o * g / n, f(x) + o / n) end
local function offZ(f, o, x) local q = x for _ = 1, 20 do local g = grad(f, q) q = x + o * g / math.sqrt(1 + g * g) end return offP(f, q, o).Y end
local function walkW(x) return 6 + 9 * q3((x + 492) / 62) end
local function walkBack(x) -- 남쪽 보도 뒷선
	local q = x for _ = 1, 20 do local g = grad(S, q) q = x - (1 + walkW(q)) * g / math.sqrt(1 + g * g) end
	return offP(S, q, -1 - walkW(q)).Y
end

-- ── 보관 ───────────────────────────────────────────
local function stashF() local s = SS:FindFirstChild(STASH) or Instance.new("Folder") s.Name = STASH s.Parent = SS return s end
local function find(path) local at = game for n in path:gmatch("[^|]+") do at = at and at:FindFirstChild(n) end return at end
local function pathOf(o) local t = {} while o ~= game do table.insert(t, 1, o.Name) o = o.Parent end return table.concat(t, "|") end
local function stash(o)
	local v = Instance.new("ObjectValue") v.Name = "obj" v.Value = o v:SetAttribute("OrigParentPath", pathOf(o.Parent)) v.Parent = stashF() o.Parent = v
end
local function undo()
	local n, miss = 0, 0
	for _, p in WS:GetDescendants() do
		if p:GetAttribute("SrNew") then p:Destroy()
		elseif p:IsA("BasePart") then
			local c, s = p:GetAttribute("SrCF"), p:GetAttribute("SrSize")
			if s then p.Size = s p:SetAttribute("SrSize", nil) end
			if c then p.CFrame = c p:SetAttribute("SrCF", nil) n += 1 end
			if p:GetAttribute("SrHide") then p.Transparency = 0 p.CastShadow = true p:SetAttribute("SrHide", nil) n += 1 end
		end
	end
	local f = WS:FindFirstChild(OUT) if f then f:Destroy() end
	local s = SS:FindFirstChild(STASH)
	if s then
		for _, v in s:GetChildren() do
			local par = find(v:GetAttribute("OrigParentPath"))
			if par and v.Value then v.Value.Parent = par n += 1 v:Destroy() else miss += 1 end
		end
		if miss == 0 then s:Destroy() end
	end
	return n, miss
end
local function moveTo(p, cf, size)
	p:SetAttribute("SrCF", p.CFrame) p:SetAttribute("SrSize", p.Size)
	p.Size = size or p.Size p.CFrame = cf
end

-- ── 메시 ───────────────────────────────────────────
local new = {}
local function asset(em, name)
	if OPT.stage == "place" then return assert(ids[name], "DATA 에 없음 " .. name) end
	for _ = 1, 4 do
		local r, i = AS:CreateAssetAsync(em, Enum.AssetType.Mesh, { Name = "Town2_SRoad", Description = "Town2", CreatorId = 597081155, CreatorType = Enum.AssetCreatorType.Group })
		if r == Enum.CreateAssetResult.Success then new[#new + 1] = name .. "=" .. i return i end
		task.wait(3)
	end
	error("올리기 실패 " .. name)
end
local function meshPart(id) return AS:CreateMeshPartAsync(Content.fromAssetId(id), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise }) end
local function face(em, a, b, c, pa, pb, pc) -- 위를 보게
	if (pb - pa):Cross(pc - pa).Y < 0 then return em:AddTriangle(a, c, b), true end
	return em:AddTriangle(a, b, c), false
end
local function roadMesh()
	local em = AS:CreateEditableMesh() local up = em:AddNormal(V3(0, 1, 0))
	local c, half = V3(-468.5, YR - .3, -1546), V3(55.5, .3, 32)
	local prev
	for i = 0, 72 do
		local x = -522 + 109 * i / 72
		local a, b = V3(x, YR, S(x) - .45) - c, V3(x, YR, N(x) + .45) - c
		local m = (a + b) / 2 -- 가운데 줄 하나 더 (세모가 너무 길쭉하지 않게)
		local t = { { em:AddVertex(a), a }, { em:AddVertex(m), m }, { em:AddVertex(b), b } }
		if prev then for k = 1, 2 do
			local p, q, r, s = prev[k], t[k], t[k + 1], prev[k + 1]
			em:SetFaceNormals(face(em, p[1], q[1], r[1], p[2], q[2], r[2]), { up, up, up })
			em:SetFaceNormals(face(em, p[1], r[1], s[1], p[2], r[2], s[2]), { up, up, up })
		end end
		prev = t
	end
	for _, s in { 1, -1 } do -- 상자를 가운데에 맞추는 아주 작은 세모 (바닥 밑)
		local p = V3(s * half.X, -half.Y, s * half.Z)
		em:SetFaceNormals(em:AddTriangle(em:AddVertex(p), em:AddVertex(p - V3(0, 0, s * .02)), em:AddVertex(p - V3(s * .02, 0, 0))), { up, up, up })
	end
	return em, CFrame.new(c), half * 2
end
-- 차선 띠: paths = { {pts, 폭, fade} }, 그림 한 조각 12 길이를 1.5 마다 나눠 휨
local STRIP = { { .344, .383 }, { .043, .082 }, { .387, .426 }, { .215, .254 }, { .172, .211 }, { .430, .469 }, { 0, .039 }, { .129, .168 }, { .516, .555 }, { .301, .340 }, { .258, .297 }, { .086, .125 }, { .559, .598 }, { .473, .512 } }
local function ribbon(paths, seed, lo, hi)
	local em = AS:CreateEditableMesh() local up = em:AddNormal(V3(0, 1, 0)) local rng = Random.new(seed)
	local mn, mx = V3(1, 1, 1) * 1e6, V3(1, 1, 1) * -1e6
	for _, p in paths do for _, v in p.pts do mn = mn:Min(V3(v.X, 0, v.Y)) mx = mx:Max(V3(v.X, 0, v.Y)) end end
	local c = (mn + mx) / 2 c = V3(c.X, YR + .014, c.Z)
	for _, p in paths do
		local P, acc = p.pts, { 0 }
		for i = 2, #P do acc[i] = acc[i - 1] + (P[i] - P[i - 1]).Magnitude end
		local L, k = acc[#P], 1
		local function at(v)
			v = math.clamp(v, 0, L)
			while k > 1 and acc[k] > v do k -= 1 end
			while k < #P - 1 and acc[k + 1] < v do k += 1 end
			return P[k]:Lerp(P[k + 1], (v - acc[k]) / (acc[k + 1] - acc[k]))
		end
		local n = math.max(1, math.round(L / 11.8))
		for i = 1, n do
			local st, flip, side = STRIP[rng:NextInteger(1, #STRIP)], rng:NextInteger(0, 1) == 1, rng:NextInteger(0, 1) == 1
			local T = i % 9 == 4 and .62 or rng:NextNumber(lo, hi)
			local prev
			for j = 0, 8 do
				local v = L * (i - 1 + j / 8) / n
				local m, d = at(v), (at(v + .4) - at(v - .4)).Unit
				local nr = V2(-d.Y, d.X) * p.w / 2
				local a, b = m - nr, m + nr
				local fade = p.fade and math.clamp((L - v) / p.fade, .12, 1) or 1
				local al = em:AddColor(Color3.new(1, 1, 1), math.clamp((1 - T) / .98 * fade, 0, 1))
				local vv = .469 * (flip and j / 8 or 1 - j / 8)
				local pa, pb = V3(a.X, YR + .014, a.Y) - c, V3(b.X, YR + .014, b.Y) - c
				local t = { { em:AddVertex(pa), em:AddUV(V2(side and st[1] or st[2], vv)), al, pa }, { em:AddVertex(pb), em:AddUV(V2(side and st[2] or st[1], vv)), al, pb } }
				if prev then
					for _, tr in { { prev[1], t[1], t[2] }, { prev[1], t[2], prev[2] } } do
						local A, B, D = tr[1], tr[2], tr[3]
						local f, sw = face(em, A[1], B[1], D[1], A[4], B[4], D[4])
						if sw then B, D = D, B end
						em:SetFaceNormals(f, { up, up, up }) em:SetFaceUVs(f, { A[2], B[2], D[2] }) em:SetFaceColors(f, { A[3], B[3], D[3] })
					end
				end
				prev = t
			end
		end
	end
	return em, CFrame.new(c)
end
local function curve(f, o, x0, x1, tail) -- 가로 0.5 마다 점. o = 숫자 또는 x→숫자
	local t = {}
	for i = 0, math.ceil((x1 - x0) * 2) do local x = math.min(x1, x0 + i / 2) local p = offP(f, x, type(o) == "number" and o or o(x)) if #t == 0 or p.X > t[#t].X + .05 then t[#t + 1] = p end end
	return t
end

-- 쐐기 (town2_hill_curve.lua 의 tri 와 같음)
local function look(p, t) p.Anchored = true p.Material = t.Material p.MaterialVariant = t.MaterialVariant p.Color = t.Color p.CastShadow = t.CastShadow p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth end
local function tri(tmpl, name, a2, b2, c2, y0, y1, parent)
	local ym, th = (y0 + y1) / 2, y1 - y0
	local a, b, c = V3(a2.X, ym, a2.Y), V3(b2.X, ym, b2.Y), V3(c2.X, ym, c2.Y)
	local ab, ac, bc = b - a, c - a, c - b
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then c, a = a, c elseif acd > bcd and acd > abd then a, b = b, a end
	ab, ac, bc = b - a, c - a, c - b
	if ac:Cross(ab).Magnitude < 1e-3 then return end
	local right = ac:Cross(ab).Unit local up = bc:Cross(right).Unit local back = bc.Unit
	local h = math.abs(ab:Dot(up))
	for _, e in { { math.abs(ab:Dot(back)), (a + b) / 2, right, back }, { math.abs(ac:Dot(back)), (a + c) / 2, -right, -back } } do
		if e[1] > .01 and h > .01 then
			local w = Instance.new("WedgePart") look(w, tmpl) w.Name = name w.Size = V3(th, h, e[1]) w.CFrame = CFrame.fromMatrix(e[2], e[3], up, e[4]) w.Parent = parent
		end
	end
end
local function strip(tmpl, name, front, back, x0, x1, step, parent)
	local n = math.ceil((x1 - x0) / step)
	for i = 1, n do
		local a, b = x0 + (x1 - x0) * (i - 1) / n, x0 + (x1 - x0) * i / n
		local p, q, r, s = V2(a, front(a)), V2(b, front(b)), V2(b, back(b)), V2(a, back(a))
		tri(tmpl, name, p, q, r, 23.95, YW, parent) tri(tmpl, name, p, r, s, 23.95, YW, parent)
	end
end

-- 합친 메시에서 원래 조각 자리의 세모만 뺀 새 메시로 바꿈
local function patch(setName, meshName, pieces)
	local mp = WS["Town2_" .. setName .. "_Merged"]:FindFirstChild(meshName) if not mp then return end
	local cen = {}
	for _, p in pieces do local s = p.Size / 2 for _, k in { -1, 1 } do cen[#cen + 1] = p.CFrame * V3(k * s.X / 3, 0, -k * s.Z / 3) cen[#cen + 1] = p.CFrame * V3(k * s.X / 3, 0, k * s.Z / 3) end end
	local em = AS:CreateEditableMeshAsync(mp.MeshContent) local sc = mp.Size / mp.MeshSize
	local rm, left = {}, 0
	for _, f in em:GetFaces() do
		local v = em:GetFaceVertices(f) local w = mp.CFrame * ((em:GetPosition(v[1]) + em:GetPosition(v[2]) + em:GetPosition(v[3])) / 3 * sc) local hit
		if w.X > -545 and w.X < -418 and w.Y < 26 then for _, q in cen do if (q - w).Magnitude < .08 then hit = true break end end end
		if hit then rm[#rm + 1] = f else left += 1 end
	end
	if #rm == 0 then em:Destroy() return 0 end
	local par = mp.Parent
	if left > 0 then
		-- 상자 크기가 그대로이게 양 끝에 안 보이는 아주 작은 세모를 둠
		local mn, mx = V3(1, 1, 1) * 1e6, V3(1, 1, 1) * -1e6
		for _, v in em:GetVertices() do local q = em:GetPosition(v) mn = mn:Min(q) mx = mx:Max(q) end
		for _, f in rm do em:RemoveFace(f) end
		local up, no, uv = em:AddNormal(V3(0, 1, 0)), em:AddColor(Color3.new(1, 1, 1), 0), em:AddUV(V2(.999, .999))
		for _, a in { { mn, .02 }, { mx, -.02 } } do
			local f = em:AddTriangle(em:AddVertex(a[1]), em:AddVertex(a[1] + V3(0, 0, a[2])), em:AddVertex(a[1] + V3(a[2], 0, 0)))
			em:SetFaceNormals(f, { up, up, up }) em:SetFaceColors(f, { no, no, no }) em:SetFaceUVs(f, { uv, uv, uv })
		end
		em:RemoveUnused()
		local np = meshPart(asset(em, meshName))
		for _, k in { "Name", "Anchored", "CanCollide", "CanQuery", "CanTouch", "Material", "MaterialVariant", "Color", "Transparency", "Reflectance", "CastShadow", "DoubleSided", "CFrame" } do np[k] = mp[k] end
		for _, c in mp:GetChildren() do c:Clone().Parent = np end
		for k, v in mp:GetAttributes() do np:SetAttribute(k, v) end
		put("%s: 세모 %d 뺌, 남음 %d, 상자 차 %.3f", meshName, #rm, left, (np.Size - mp.Size).Magnitude)
		np:SetAttribute("SrNew", true) np.Parent = par
	else put("%s: 모두 뺌 (%d)", meshName, #rm) end
	stash(mp) em:Destroy()
	return #rm
end

local HC, HJ, HILL, ROAD = WS.Town2_HillCurve, WS.Town2_HillJoin, WS.Town2_HillRoad, WS.Town2_Blockout["길"]

local function build()
	undo()
	local root = Instance.new("Folder") root.Name = OUT root.Parent = WS
	local function fold(n) local f = Instance.new("Folder") f.Name = n f.Parent = root return f end
	local fR, fC, fW, fP = fold("Road"), fold("Curb"), fold("Walk"), fold("Paint")
	local r0, walk, curbW, curbE
	for _, p in ROAD:GetChildren() do
		if p.Name == "L1 앞길 차도_0" then r0 = p elseif p.Name == "L1 앞길 보도" and p.Position.X < -200 and p.Position.Z < -1540 then walk = p
		elseif p.Name == "L1 앞길 연석" and p.Position.Z > -1530 then if math.abs(p.Position.X + 463.94) < 1 then curbW = p elseif math.abs(p.Position.X + 434.72) < 1 then curbE = p end end
	end
	assert(r0 and walk and curbW and curbE, "길 파트 못 찾음")
	-- 보도 (쐐기: 충돌 + 메시의 바탕)
	local nf = function(x) return offZ(N, 1, x) end
	strip(walk, "북쪽 보도", nf, function() return -1540 end, -532.6, -486, 2.4, fW)
	strip(walk, "북쪽 보도", nf, function() return -1519 end, -486, -428.6, 2.4, fW)
	strip(walk, "S자 남쪽 보도", function(x) return offZ(S, -1, x) end, walkBack, -512, -423.4, 2.4, fW)
	-- 북쪽 연석: 언덕길(25.3, c0bbb6) → L1(25.2, e0d9ce)
	local P = curve(N, .5, -529, -428) local acc = { 0 } for i = 2, #P do acc[i] = acc[i - 1] + (P[i] - P[i - 1]).Magnitude end
	local n, k = math.round(acc[#P] / 2.4), 1
	local function at(v) while k < #P - 1 and acc[k + 1] < v do k += 1 end return P[k]:Lerp(P[k + 1], (v - acc[k]) / (acc[k + 1] - acc[k])) end
	local ca, cb, prev = Color3.fromHex("c0bbb6"), Color3.fromHex("e0d9ce"), P[1]
	for i = 1, n do
		local b = at(acc[#P] * i / n) local u = (i - .5) / n local top = 25.3 - .1 * u
		local p = Instance.new("Part") look(p, curbE) p.Name = "북쪽 연석" p.Color = ca:Lerp(cb, u) p.Size = V3(1, top - 23.9, (b - prev).Magnitude + .03)
		p.CFrame = CFrame.lookAt(V3((prev.X + b.X) / 2, (top + 23.9) / 2, (prev.Y + b.Y) / 2), V3(b.X, (top + 23.9) / 2, b.Y)) p.Parent = fC prev = b
	end
	-- 옛 조각 치우기
	local ns = 0
	local function away(o) stash(o) ns += 1 end
	for _, p in HC.Curb:GetChildren() do if p.Name == "모서리 연석" or p.Name == "북쪽 연석" then away(p) end end
	for _, p in HC.Road:GetChildren() do away(p) end
	for _, p in HC.Walk:GetChildren() do away(p) end
	for _, p in HJ.Road:GetChildren() do away(p) end
	for _, p in HJ.Walk:GetChildren() do if p.Name == "S자 남쪽 보도" or p.Name == "L1 북서 모서리 보도" then away(p) end end
	for _, p in HJ.Curb:GetChildren() do if p.Name == "L1 북서 모서리 연석" or p.Name == "L1 서쪽 연석" then away(p) end end
	away(curbW)
	for _, p in WS.Town2_Props:GetDescendants() do if p:IsA("BasePart") and p.Name:find("^0072_Tilt_C") and (p.Position - V3(-453.6, 25, -1519.6)).Magnitude < 3 then away(p) end end
	moveTo(curbE, CFrame.new((-428 - 417.07) / 2, curbE.Position.Y, curbE.Position.Z), V3(428 - 417.07, curbE.Size.Y, 1))
	-- 차도: L1 차도는 서쪽 끝을 60(무늬 칸 10 의 정수배) 줄이고, 그 자리는 새 메시 + 투명 바닥
	moveTo(r0, r0.CFrame + V3(30, 0, 0), r0.Size - V3(60, 0, 0))
	for i = 1, 4 do local p = HILL["차도"]["차도_" .. i] p.Transparency = 1 p.CastShadow = false p:SetAttribute("SrHide", true) end
	for _, b in { { -490, -470, -1577, -1519 }, { -470, -413, -1569, -1519 }, { -522, -490, -1556, -1548 } } do
		local p = Instance.new("Part") look(p, r0) p.Name = "차도 바닥 (투명)" p.Transparency = 1 p.CastShadow = false
		p.Size = V3(b[2] - b[1], .6, b[4] - b[3]) p.CFrame = CFrame.new((b[1] + b[2]) / 2, YR - .3, (b[3] + b[4]) / 2) p.Parent = fR
	end
	local em, cf, size = roadMesh()
	local m = meshPart(asset(em, "road")) look(m, r0) m.Name = "S자 차도" m.CanCollide = false m.CanQuery = false m.CanTouch = false m.CastShadow = false m.CFrame = cf m.Parent = fR
	put("차도 메시 상자 차 %.3f", (m.Size - size).Magnitude)
	-- 잔해: 새 보도 위에서 깜빡이지 않게 바닥 판만 살짝 올림
	local base = WS.Town2_RoadEnds.Rubble_C2.Base moveTo(base, base.CFrame + V3(0, .1, 0))
	-- 차선
	local old = { Paint = {}, RP = {} }
	for _, p in SS.Town2_HillPaint_Original.Paint:GetChildren() do
		if p:IsA("BasePart") and p.Position.Y < 26 and p.Position.X < -418 and p.Position.Z > -1580 and p.Position.Z < -1515 and (p.Position.X > -533.8 or p.Name == "흰 선 끝" and p.Position.X > -540) then table.insert(old.Paint, p) end
	end
	for _, p in SS.Town2_RoadPaint_Original:GetDescendants() do
		if p:IsA("BasePart") and p.Position.Y < 26 and math.abs(p.Position.Z + 1521.5) < .2 and p.Position.X > -470 and p.Position.X < -425 then table.insert(old.RP, p) end
	end
	local sa = { W = WS.Town2_HillPaint_Merged["HillPaint_p2_-1_-3"], Y = WS.Town2_HillPaint_Merged["HillPaint_p1_-1_-3"] }
	local cut = 0
	for _, k in { "HillPaint_p1_-1_-3", "HillPaint_p2_-1_-3", "HillPaint_p2_-1_-2" } do cut += patch("HillPaint", k, old.Paint) or 0 end
	put("언덕길 차선 조각 %d (세모 %d) 뺌", #old.Paint, cut)
	for _, k in WS.Town2_RoadPaint_Merged:GetChildren() do if k.Name == "RoadPaint_p2_-2_-4" then put("L1 흰 선 조각 %d (세모 %d) 뺌", #old.RP, patch("RoadPaint", k.Name, old.RP) or 0) break end end
	for _, l in old do for _, p in l do away(p) end end
	local splay = function(x) return .7 + 2.95 * q3((x + 466) / 19) end
	for _, d in {
		{ "W", "white", { { pts = curve(S, 1.5, -533.95, -422.1), w = 1 }, { pts = curve(N, -1.5, -541.05, -422.66), w = 1 } }, 7, .2, .48 },
		{ "Y", "yellow", { { pts = curve(C, splay, -533.8, -436), w = .84, fade = 9 }, { pts = curve(C, function(x) return -splay(x) end, -533.8, -436), w = .84, fade = 9 } }, 5, .15, .4 },
	} do
		local e2, c2 = ribbon(d[3], d[4], d[5], d[6])
		local p, src = meshPart(asset(e2, d[2])), sa[d[1]]
		for _, kk in { "Material", "MaterialVariant", "Color", "Transparency", "Reflectance", "CastShadow", "DoubleSided", "CanCollide", "CanQuery", "CanTouch" } do p[kk] = src[kk] end
		src:FindFirstChildOfClass("SurfaceAppearance"):Clone().Parent = p
		p.Name = d[2] == "white" and "흰 선" or "노란 선" p.Anchored = true p.CFrame = c2 p.Parent = fP
	end
	put("옛 조각 보관 %d, 북쪽 연석 %d, 보도 쐐기 %d", ns, #fC:GetChildren(), #fW:GetChildren())
	game:GetService("ChangeHistoryService"):SetWaypoint("Town2 S road")
end

local function check()
	local root = WS:FindFirstChild(OUT) assert(root, "세운 것 없음")
	local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Include rp.RespectCanCollide = true
	rp.FilterDescendantsInstances = { root, HC.Curb, HJ, HILL, ROAD, WS.Terrain }
	local n, bad = 0, {}
	for x = -531, -416, .75 do for z = -1584, -1512, .75 do
		local s, nn = S(x), N(x) local want
		if z > s + .15 and z < nn - .15 then want = 24.6
		elseif z > nn + 1.3 and z < (x < -486.2 and x > -532 and -1540.2 or x > -485.8 and -1512 or -1e9) then want = 25.1
		elseif x > -511.5 and z < offZ(S, -1.2, x) and z > walkBack(x) + .3 then want = 25.1 end
		if want and not (x > -447 and math.abs(z + 1536) < 3.4) then
			n += 1 local h = WS:Raycast(V3(x, 33, z), V3(0, -14, 0), rp)
			if not h or math.abs(h.Position.Y - want) > .06 then bad[#bad + 1] = ("(%.1f,%.1f) %s"):format(x, z, h and ("%.2f " .. h.Instance.Name):format(h.Position.Y) or "구멍") end
		end
	end end
	put("바닥 %d점 가운데 어긋남 %d %s", n, #bad, table.concat(bad, " ", 1, math.min(10, #bad)))
	-- 연석·새 보도에 박힌 것
	local op = OverlapParams.new() op.FilterType = Enum.RaycastFilterType.Exclude op.FilterDescendantsInstances = { WS.Terrain, root, HC, HJ, HILL, ROAD, WS:FindFirstChild("Town2_SidewalkCurves") }
	local set = {}
	for _, f in { root.Curb, root.Walk } do for _, p in f:GetChildren() do for _, q in WS:GetPartsInPart(p, op) do local k = p.Name .. "×" .. q.Parent.Name .. "." .. q.Name set[k] = (set[k] or 0) + 1 end end end
	local l = {} for k in set do l[#l + 1] = k end table.sort(l) put("닿은 것: %s", table.concat(l, ", "))
	-- 폭 (가운데 선에 수직)
	local w = {} for x = -520, -430, 10 do local g = grad(C, x) w[#w + 1] = ("%.1f"):format((N(x) - S(x)) / math.sqrt(1 + g * g)) end put("폭 %s", table.concat(w, " "))
	-- 차 (11.6×27): 언덕길 → L1 남쪽 차로
	local pr = Instance.new("Part") pr.Anchored = true pr.CanCollide = false pr.Transparency = 1 pr.Size = V3(11.6, 3, 27) pr.Parent = WS
	local oc = OverlapParams.new() oc.FilterType = Enum.RaycastFilterType.Exclude oc.RespectCanCollide = true oc.FilterDescendantsInstances = { WS.Terrain, pr }
	local hits = {}
	local function lane(x) local a = q3((x + 505) / 60) return (S(x) + N(x)) / 2 * (1 - a) + (S(x) + 6.6) * a end
	for x = -552, -420, 2 do local g = grad(lane, x) pr.CFrame = CFrame.lookAt(V3(x, 26.9, lane(x)), V3(x + 1, 26.9, lane(x) + g)) for _, q in WS:GetPartsInPart(pr, oc) do hits[q.Name] = (hits[q.Name] or 0) + 1 end end
	pr:Destroy() l = {} for k, v in hits do l[#l + 1] = k .. " " .. v end put("차 지나가기 걸림: %s", #l == 0 and "없음" or table.concat(l, ", "))
	local PFS = game:GetService("PathfindingService")
	for _, p in { { V3(-560, 26, -1570), V3(-400, 26, -1546), "언덕→L1 차도" }, { V3(-516, 27, -1545), V3(-400, 27, -1560), "사무실 문→남쪽 보도" }, { V3(-489.5, 27, -1536), V3(-520, 27, -1548), "계단 밑→마당" } } do
		local a = PFS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false }) a:ComputeAsync(p[1], p[2]) put("길찾기 %s: %s", p[3], a.Status.Name)
	end
end

if OPT.stage == "undo" then local n, m = undo() put("되돌림 %d, 못 찾음 %d", n, m)
elseif OPT.stage == "check" then check()
else build() check() end
return table.concat(log, "\n") .. (#new > 0 and "\nDATA\n" .. table.concat(new, "\n") or "")
