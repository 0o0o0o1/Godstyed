-- Town2 조각 합치기 도구 (Town2 최적화 4단계부터, 스킬 roblox-map-optimize)
-- 속성이 모두 같은 MeshPart 를 구역(칸)별로 한 메시로 합침. UV·법선·꼭짓점 색·투명도까지 그대로 옮김.
-- 쓰는 법 (Edit): loadstring(소스)() → _G.MT 가 생김
--   MT.scan(set)            묶음 나누기만 (수 확인)
--   MT.make(set, 동시수)     메시 만들어 그룹(597081155) 에셋으로 올림 → set.ids[이름] = 메시ID
--   set.maxTri = 12 이면 삼각형 12 이하 메시만, set.cell = 1e5 이면 구역 나누지 않음
--   set.min = 2 이면 조각 하나뿐인 묶음은 원래 조각 그대로
--   MT.data(set)            배치 스크립트에 넣을 줄 "이름=메시ID#조각수"
--   MT.place(set, DATA)     합친 것 놓고 원래 조각은 ServerStorage 로 옮김 / MT.restore(set) 되돌리기
-- set = { name, cell, roots = {"Town2_Props/RoadPaint", ...}, pick = function(part) → bool }
--   합친 것  workspace.Town2_<name>_Merged · 원래 조각 ServerStorage.Town2_<name>_Original/<원래 부모마다 폴더 + ObjectValue OrigParent>
-- 놓는 자리 = 조각들 Position±Size 상자의 가운데 (메시를 만들 때 기준점과 같음)
local AS = game:GetService("AssetService")
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local GROUP = 597081155
local MAXT = 18000 -- 메시 하나 삼각형 한도 20,000 아래로
local MAXN = 55000 -- 꼭짓점·법선·UV 수 한도 60,000 아래로

local MT = { src = {} }
_G.MT = MT

MT.ALPHA_T = 0.02
local SA_MAPS = { "ColorMapContent", "NormalMapContent", "RoughnessMapContent", "MetalnessMapContent" }

local function find(path)
	local at = workspace
	for name in path:gmatch("[^/]+") do
		at = at and at:FindFirstChild(name)
	end
	return at
end

-- 합쳐도 되는 것끼리만 같은 키가 됨 (비슷한 값으로 맞추지 않음)
-- tint = set.tint 로 색조를 묶을 때 쓰는 대표 색
local function propKey(p, tint, alpha)
	local k = {
		p.Material.Name, p.MaterialVariant, p.Color:ToHex(), alpha and "alpha" or ("%.3f"):format(p.Transparency), ("%.3f"):format(p.Reflectance),
		tostring(p.CastShadow), tostring(p.DoubleSided), p.TextureID,
	}
	local sa = p:FindFirstChildOfClass("SurfaceAppearance")
	if sa then
		for _, m in SA_MAPS do
			table.insert(k, tostring(sa[m].Uri))
		end
		table.insert(k, sa.AlphaMode.Name)
		local c = tint or sa.Color
		table.insert(k, ("%.4f,%.4f,%.4f"):format(c.R, c.G, c.B))
	end
	return table.concat(k, "|")
end

-- set.tint = 4 면 SA 색조 차이가 4/255 이하인 것끼리 한 색으로 봄 (같은 그림 안에서만, 바닥 얼룩용)
local function tints(set, list)
	if not set.tint then
		return {}
	end
	local cols, order = {}, {}
	for _, p in list do
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			local k = tostring(sa.ColorMapContent.Uri) .. "|" .. sa.Color:ToHex()
			if not cols[k] then
				cols[k] = { tex = tostring(sa.ColorMapContent.Uri), c = sa.Color, k = k, parts = {} }
				table.insert(order, cols[k])
			end
			table.insert(cols[k].parts, p)
		end
	end
	table.sort(order, function(a, b)
		local x, y = a.c.R + a.c.G + a.c.B, b.c.R + b.c.G + b.c.B
		if math.abs(x - y) > 1e-5 then
			return x < y
		end
		return a.k < b.k
	end)
	local reps, out = {}, {}
	for _, v in order do
		local hit
		for _, r in reps do
			if r.tex == v.tex and math.max(math.abs(r.c.R - v.c.R), math.abs(r.c.G - v.c.G), math.abs(r.c.B - v.c.B)) * 255 <= set.tint + 0.01 then
				hit = r
				break
			end
		end
		if not hit then
			hit = v
			table.insert(reps, v)
		end
		for _, p in v.parts do
			out[p] = hit.c
		end
	end
	return out
end

function MT.pieces(set)
	local list = {}
	for _, path in set.roots do
		local root = find(path)
		if not root then
			error("없음 " .. path)
		end
		for i, d in root:GetDescendants() do
			if d:IsA("MeshPart") and d.Transparency < 0.99 and set.pick(d) then
				table.insert(list, d)
			end
			if i % 5000 == 0 then
				task.wait()
			end
		end
	end
	return list
end

-- 원래 메시 읽기 (동시 10개)
function MT.read(list)
	local need, q = {}, {}
	for _, p in list do
		if not MT.src[p.MeshId] and not need[p.MeshId] then
			need[p.MeshId] = true
			table.insert(q, p.MeshId)
		end
	end
	local i, run, bad = 0, 0, {}
	while i < #q or run > 0 do
		while run < 10 and i < #q do
			i += 1
			run += 1
			local id = q[i]
			task.spawn(function()
				local ok, em = pcall(function()
					return AS:CreateEditableMeshAsync(Content.fromUri(id))
				end)
				if ok and em then
					-- 표 대신 배열·버퍼로 작게 (면마다 표를 만들면 큰 건물에서 메모리 4GB 를 넘음, 2026-12-22)
					local s = { v = {}, n = {}, uv = {}, c = {} }
					local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
					local vi, ni, ui, ci = {}, {}, {}, {}
					for i, v in em:GetVertices() do
						local a = em:GetPosition(v)
						s.v[i], vi[v] = a, i
						lo = lo:Min(a)
						hi = hi:Max(a)
					end
					for i, n in em:GetNormals() do
						s.n[i], ni[n] = em:GetNormal(n), i
					end
					for i, u in em:GetUVs() do
						s.uv[i], ui[u] = em:GetUV(u), i
					end
					for i, c in em:GetColors() do
						s.c[i], ci[c] = { em:GetColor(c), em:GetColorAlpha(c) }, i
					end
					local faces = em:GetFaces()
					local F = buffer.create(#faces * 48)
					for i, f in faces do
						local at = (i - 1) * 48
						for q, pair in { { em:GetFaceVertices(f), vi }, { em:GetFaceNormals(f), ni }, { em:GetFaceUVs(f), ui }, { em:GetFaceColors(f), ci } } do
							for j = 1, 3 do
								buffer.writeu32(F, at + (q - 1) * 12 + (j - 1) * 4, pair[1] and pair[1][j] and pair[2][pair[1][j]] or 0)
							end
						end
					end
					s.F, s.mid, s.size, s.tri = F, (lo + hi) / 2, hi - lo, #faces
					em:Destroy()
					MT.src[id] = s
				else
					table.insert(bad, id .. " " .. tostring(em):sub(1, 60))
				end
				run -= 1
			end)
		end
		task.wait(0.05)
	end
	return #q, bad
end

local function box(parts)
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	for _, p in parts do
		lo = lo:Min(p.Position - p.Size)
		hi = hi:Max(p.Position + p.Size)
	end
	return (lo + hi) / 2
end

-- 묶음 나누기: 속성 × 칸. 삼각형 한도를 넘는 칸은 반으로 계속 나눔. 이름은 언제 돌려도 같음.
function MT.scan(set, list)
	list = list or MT.pieces(set)
	local _, bad = MT.read(list)
	if #bad > 0 then
		return nil, "읽기 실패 " .. table.concat(bad, "; ")
	end
	if set.maxTri then -- 납작한 조각만 (삼각형 많은 것은 먼 거리 간략화를 잃으니 뺌)
		local l2 = {}
		for _, p in list do
			if MT.src[p.MeshId].tri <= set.maxTri then
				table.insert(l2, p)
			end
		end
		list = l2
	end
	local byProp, props = {}, {}
	set.tintOf = tints(set, list)
	for _, p in list do
		local k = propKey(p, set.tintOf[p], set.alpha)
		if not byProp[k] then
			byProp[k] = {}
			table.insert(props, k)
		end
		table.insert(byProp[k], p)
	end
	table.sort(props)
	local groups = {}
	-- 칸으로 나누고, 한 칸이 삼각형 한도를 넘으면 칸을 반으로(4번까지) → 그래도 넘으면 높이 순서로 잘라 담음.
	-- (층층이 같은 X·Z 에 쌓인 건물 조각은 칸을 아무리 줄여도 안 나뉘어 끝없이 돌았음 → Studio 가 튕김, 2026-12-22)
	-- set.min = 2 이면 조각 하나뿐인 묶음은 만들지 않고 원래 조각을 그대로 둠 (먼 거리 간략화를 지킴)
	local function put(name, parts, tri)
		if #parts >= (set.min or 1) then
			groups[name] = { parts = parts, tri = tri, alpha = set.alpha }
		end
	end
	local function nrm(p)
		local m = MT.src[p.MeshId]
		return math.max(#m.v, #m.n, #m.uv)
	end
	local function split(name, parts, cell, depth)
		local cells, order = {}, {}
		for _, p in parts do
			local k = math.floor(p.Position.X / cell) .. "_" .. math.floor(p.Position.Z / cell)
			if not cells[k] then
				cells[k] = {}
				table.insert(order, k)
			end
			table.insert(cells[k], p)
		end
		table.sort(order)
		for _, k in order do
			local tri, nn = 0, 0
			for _, p in cells[k] do
				tri += MT.src[p.MeshId].tri
				nn += nrm(p)
			end
			local nm = name .. "_" .. k
			if (tri <= MAXT and nn <= MAXN) or #cells[k] == 1 then
				put(nm, cells[k], tri)
			elseif depth < 4 and cell < 1e4 then
				split(nm .. "h", cells[k], cell / 2, depth + 1)
			else
				local l = table.clone(cells[k])
				table.sort(l, function(a, b)
					if a.Position.Y ~= b.Position.Y then
						return a.Position.Y < b.Position.Y
					end
					if a.Position.X ~= b.Position.X then
						return a.Position.X < b.Position.X
					end
					if a.Position.Z ~= b.Position.Z then
						return a.Position.Z < b.Position.Z
					end
					return a.MeshId < b.MeshId
				end)
				local n, cur, ct, cn = 0, {}, 0, 0
				for _, p in l do
					local t, m = MT.src[p.MeshId].tri, nrm(p)
					if (ct + t > MAXT or cn + m > MAXN) and #cur > 0 then
						n += 1
						put(nm .. "s" .. n, cur, ct)
						cur, ct, cn = {}, 0, 0
					end
					table.insert(cur, p)
					ct += t
					cn += m
				end
				put(nm .. "s" .. (n + 1), cur, ct)
			end
		end
	end
	for i, k in props do
		split(("%s_p%d"):format(set.name, i), byProp[k], set.cell, 0)
	end
	set.groups = groups
	local n, t = 0, 0
	for _, g in groups do
		n += 1
		t += g.tri
	end
	local np = 0
	for _, g in groups do
		np += #g.parts
	end
	return { pieces = np, props = #props, groups = n, tri = t }
end

-- 한 묶음 → EditableMesh. 메시 안 순서: 아래에 깔린 조각 먼저 (겹친 투명 조각이 위가 나중에 그려지게)
function MT.build(g)
	local parts = table.clone(g.parts)
	local idx = {}
	for i, p in parts do
		idx[p] = i
	end
	table.sort(parts, function(a, b)
		if math.abs(a.Position.Y - b.Position.Y) > 0.0005 then
			return a.Position.Y < b.Position.Y
		end
		return idx[a] < idx[b]
	end)
	local mid = box(g.parts)
	local em = AS:CreateEditableMesh()
	local cmap, added = {}, 0
	for i, p in parts do
		local s = MT.src[p.MeshId]
		local rel = CFrame.new(-mid) * p.CFrame
		local sc = Vector3.new(
			s.size.X > 1e-6 and p.Size.X / s.size.X or 1,
			s.size.Y > 1e-6 and p.Size.Y / s.size.Y or 1,
			s.size.Z > 1e-6 and p.Size.Z / s.size.Z or 1
		)
		local rot = rel.Rotation
		local vm, nm, um = {}, {}, {}
		-- set.alpha: 조각마다 다른 투명도를 꼭짓점 알파로 옮김 (파트 투명도는 0.02 로 둠 → 0 이면 알파가 잘려 가장자리가 딱딱해짐)
		local am = g.alpha and math.min(1, (1 - p.Transparency) / (1 - MT.ALPHA_T)) or 1
		-- 처음 쓰일 때 만듦 (그래야 중간에 RemoveUnused 로 엔진이 만든 임시 법선을 지울 수 있음)
		setmetatable(vm, { __index = function(t, id)
			local x = em:AddVertex(rel * ((s.v[id] - s.mid) * sc))
			rawset(t, id, x)
			return x
		end })
		setmetatable(nm, { __index = function(t, id)
			local x = em:AddNormal((rot * (s.n[id] / sc)).Unit)
			rawset(t, id, x)
			return x
		end })
		setmetatable(um, { __index = function(t, id)
			local x = em:AddUV(s.uv[id])
			rawset(t, id, x)
			return x
		end })
		local F = s.F
		for fi = 0, s.tri - 1 do
			local at = fi * 48
			local function g3(q)
				return buffer.readu32(F, at + q * 12), buffer.readu32(F, at + q * 12 + 4), buffer.readu32(F, at + q * 12 + 8)
			end
			local a, b, c = g3(0)
			local nf = em:AddTriangle(vm[a], vm[b], vm[c])
			a, b, c = g3(1)
			if a > 0 and b > 0 and c > 0 then
				em:SetFaceNormals(nf, { nm[a], nm[b], nm[c] })
			end
			a, b, c = g3(2)
			if a > 0 and b > 0 and c > 0 then
				em:SetFaceUVs(nf, { um[a], um[b], um[c] })
			end
			a, b, c = g3(3)
			if g.alpha and not (a > 0 and b > 0 and c > 0) then
				local ck = ("w%.4f"):format(am)
				cmap[ck] = cmap[ck] or em:AddColor(Color3.new(1, 1, 1), am)
				em:SetFaceColors(nf, { cmap[ck], cmap[ck], cmap[ck] })
			end
			if a > 0 and b > 0 and c > 0 then
				local ids = {}
				for j, k in { a, b, c } do
					local col = s.c[k]
					local ck = col[1]:ToHex() .. ("%.4f"):format(col[2] * am)
					if not cmap[ck] then
						cmap[ck] = em:AddColor(col[1], col[2] * am)
					end
					ids[j] = cmap[ck]
				end
				em:SetFaceColors(nf, ids)
			end
			added += 1
			if added >= 1500 then -- AddTriangle 이 만든 임시 법선 (한도 60,000) 지우기
				em:RemoveUnused()
				added = 0
			end
		end
		if i % 60 == 0 then
			task.wait()
		end
	end
	em:RemoveUnused()
	return em
end

function MT.make(set, par, limit)
	set.ids = set.ids or {}
	local q, fail, t0 = {}, {}, os.clock()
	for name in set.groups do
		if not set.ids[name] then
			table.insert(q, name)
		end
	end
	table.sort(q)
	local i, run = 0, 0
	while (i < #q or run > 0) and os.clock() - t0 < (limit or 800) do
		while run < (par or 5) and i < #q do
			i += 1
			run += 1
			local name = q[i]
			task.spawn(function()
				for _ = 1, 3 do
					local ok, em = pcall(MT.build, set.groups[name])
					if not ok then
						fail[name] = "만들기 " .. tostring(em):sub(1, 120)
						break
					end
					local ok2, res, id = pcall(function()
						return AS:CreateAssetAsync(em, Enum.AssetType.Mesh, {
							Name = "Town2_" .. name, Description = "Town2 merged",
							CreatorId = GROUP, CreatorType = Enum.AssetCreatorType.Group,
						})
					end)
					em:Destroy()
					if ok2 and res == Enum.CreateAssetResult.Success then
						set.ids[name] = id
						fail[name] = nil
						break
					end
					fail[name] = "올리기 " .. tostring(res):sub(1, 120)
					task.wait(3)
				end
				run -= 1
			end)
		end
		task.wait(0.1)
	end
	local f = {}
	for k, v in fail do
		table.insert(f, k .. "=" .. v)
	end
	return ("할 것 %d, 시작 %d, 실패 %d, %.0f초 %s"):format(#q, i, #f, os.clock() - t0, table.concat(f, " | "):sub(1, 600))
end

-- 다 쓴 원래 메시·묶음 비우기 (한 set 끝날 때마다)
function MT.free(set)
	MT.src = {}
	if set then
		set.groups = nil
	end
end

function MT.data(set)
	local l = {}
	for name, id in set.ids do
		if not set.groups[name] then
			continue
		end
		table.insert(l, ("%s=%d#%d"):format(name, id, #set.groups[name].parts))
	end
	table.sort(l)
	return table.concat(l, "\n")
end

function MT.place(set, DATA, par)
	local mname, oname = "Town2_" .. set.name .. "_Merged", "Town2_" .. set.name .. "_Original"
	if workspace:FindFirstChild(mname) then
		return "이미 있음 (먼저 되돌리기)"
	end
	local ok, err = MT.scan(set)
	if not ok then
		return err
	end
	local ids, nd = {}, 0
	for name, id, n in DATA:gmatch("(%S+)=(%d+)#(%d+)") do
		local g = set.groups[name]
		if not g or #g.parts ~= tonumber(n) then
			return ("조각이 달라짐 %s: 지금 %s, 메시 %s (조각이 옮겨졌으면 메시를 다시 만들어야 함)"):format(name, g and #g.parts or "없음", n)
		end
		ids[name] = tonumber(id)
		nd += 1
	end
	if nd ~= ok.groups then
		return ("묶음 수 다름 %d ≠ %d"):format(ok.groups, nd)
	end
	local folder = Instance.new("Folder")
	folder.Name = mname
	local names, fails, i, run = {}, {}, 0, 0
	for name in ids do
		table.insert(names, name)
	end
	table.sort(names)
	while i < #names or run > 0 do
		while run < (par or 6) and i < #names do
			i += 1
			run += 1
			local name = names[i]
			task.spawn(function()
				local good, mp
				for _ = 1, 3 do
					good, mp = pcall(function()
						return AS:CreateMeshPartAsync(Content.fromAssetId(ids[name]), {
							-- 실내 빛은 그림자 있는 메시의 충돌 모양을 보고 계산됨: Box 로 두면 건물 안팎 색이 바뀜 (2026-12-22 확인)
							CollisionFidelity = set.groups[name].parts[1].CastShadow and set.groups[name].parts[1].CollisionFidelity or Enum.CollisionFidelity.Box,
							RenderFidelity = Enum.RenderFidelity.Automatic,
						})
					end)
					if good then
						break
					end
					task.wait(2)
				end
				if good then
					local parts = set.groups[name].parts
					local p0 = parts[1]
					mp.Name = name
					mp.Anchored = true
					mp.CFrame = CFrame.new(box(parts))
					for _, q in { "Material", "MaterialVariant", "Color", "Transparency", "Reflectance", "CastShadow", "DoubleSided" } do
						mp[q] = p0[q]
					end
					if set.alpha then
						mp.Transparency = MT.ALPHA_T
					end
					if set.glass then
						-- SA 가 있으면 모양은 그대로이고, 유리는 연기·불꽃보다 먼저 그려져 합쳐도 이펙트를 뚫고 비치지 않음 (2026-12-22 확인)
						mp.Material = Enum.Material.Glass
					end
					if p0.TextureID ~= "" then
						mp.TextureID = p0.TextureID
					end
					local sa = p0:FindFirstChildOfClass("SurfaceAppearance")
					if sa then
						local sc = sa:Clone()
						sc.Color = set.tintOf and set.tintOf[p0] or sc.Color
						sc.Parent = mp
					end
					mp.CanCollide, mp.CanQuery, mp.CanTouch = false, false, false
					mp:SetAttribute("Pieces", #parts)
					mp.Parent = folder
				else
					table.insert(fails, name)
				end
				run -= 1
			end)
		end
		task.wait(0.05)
	end
	if #fails > 0 then
		folder:Destroy()
		return "메시 만들기 실패: " .. table.concat(fails, ",")
	end
	folder.Parent = workspace
	local store = SS:FindFirstChild(oname) or Instance.new("Folder")
	store.Name = oname
	store.Parent = SS
	local homes, moved, nh = {}, 0, 0
	for _, g in set.groups do
		for _, p in g.parts do
			local home = homes[p.Parent]
			if not home then
				nh += 1
				home = Instance.new("Folder")
				home.Name = p.Parent.Name
				local ov = Instance.new("ObjectValue")
				ov.Name = "OrigParent"
				ov.Value = p.Parent
				ov.Parent = home
				home.Parent = store
				homes[p.Parent] = home
			end
			p.Parent = home
			moved += 1
			if moved % 1500 == 0 then
				task.wait()
			end
		end
	end
	CHS:SetWaypoint("Town2 " .. set.name .. " merged")
	return ("합친 것 %d, 옮긴 조각 %d, 원래 부모 %d"):format(#names, moved, nh)
end

function MT.restore(set)
	local store = SS:FindFirstChild("Town2_" .. set.name .. "_Original")
	local back, left = 0, 0
	if store then
		for _, home in store:GetChildren() do
			local ov = home:FindFirstChild("OrigParent")
			if ov and ov.Value then
				for _, p in home:GetChildren() do
					if p ~= ov then
						p.Parent = ov.Value
						back += 1
					end
				end
				home:Destroy()
			else
				left += 1
			end
		end
		if left == 0 then
			store:Destroy()
		end
	end
	local m = workspace:FindFirstChild("Town2_" .. set.name .. "_Merged")
	if m and left == 0 then
		m:Destroy()
	end
	CHS:SetWaypoint("Town2 " .. set.name .. " unmerged")
	return ("되돌림 %d, 못 되돌린 폴더 %d"):format(back, left)
end

return "MT 준비"
