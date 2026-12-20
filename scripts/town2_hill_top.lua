-- 언덕길 위쪽: 서쪽 고가 입구 열기 + 길을 뚫고 나온 지형 잔디 없애기 (마을 place 82342558870429, 2026-12-21)
-- 사용자 사진: 고가 입구를 연석이 막음 (town2_hill_road 를 다시 만들 때 되살아남), 고가 첫 칸이 흙에 덮임, 풀이 차도를 뚫음
-- _G.HT_STAGE : 0 되돌리기 / 1 세우기 (먼저 되돌림) / 2 검사.  HC·HR 보다 먼저 0.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.HT_STAGE or 1
local SS, PFS, WS = game:GetService("ServerStorage"), game:GetService("PathfindingService"), workspace
local T, HILL, OW = WS.Terrain, WS.Town2_HillRoad, WS.Town2_OverpassWest
local OUT_NAME, STASH_NAME = "Town2_HillTop", "Town2_HillTopStash"
local V3 = Vector3.new
local OUT = {}
local function log(s) table.insert(OUT, s) end
local XA, XB = -558, -522            -- 고가 방호벽 밑 안쪽
local C0, C1 = Vector3int16.new(-142, 24, -478), Vector3int16.new(-129, 28, -473)   -- 지형 보관 칸

-- ── 보관 ─────────────────────────────────────────────
local function stash()
	local s = SS:FindFirstChild(STASH_NAME)
	if not s then s = Instance.new("Folder"); s.Name = STASH_NAME; s.Parent = SS end
	return s
end
local function sub(name)
	local s = stash()
	local f = s:FindFirstChild(name)
	if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = s end
	return f
end
local function stashObj(o)
	if not o or o:IsDescendantOf(SS) then return end
	local v = Instance.new("ObjectValue")
	v.Name = "obj"; v.Value = o
	v:SetAttribute("OrigParentPath", o.Parent:GetFullName())
	v.Parent = sub("Objects")
	o.Parent = v
end
local function findPath(path)
	local par = game
	for seg in string.gmatch(path, "[^%.]+") do
		if par == game and seg == "Workspace" then par = WS else par = par and par:FindFirstChild(seg) end
	end
	return par
end
local function copyLook(dst, tmpl)
	dst.Anchored = true
	dst.Material = tmpl.Material
	dst.MaterialVariant = tmpl.MaterialVariant
	dst.Color = tmpl.Color
	dst.Reflectance = tmpl.Reflectance
	dst.CanCollide = tmpl.CanCollide
	dst.CastShadow = tmpl.CastShadow
	dst.TopSurface = Enum.SurfaceType.Smooth; dst.BottomSurface = Enum.SurfaceType.Smooth
end
local function box(tmpl, name, x0, x1, y0, y1, z0, z1, parent)
	if x1 - x0 < 0.01 or z1 - z0 < 0.01 then return end
	local p = Instance.new("Part")
	copyLook(p, tmpl)
	p.Name = name
	p.Size = V3(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Parent = parent
	return p
end

local GR = { [Enum.Material.Grass] = "G", [Enum.Material.LeafyGrass] = "L" }
local function undo()
	local f = WS:FindFirstChild(OUT_NAME); if f then f:Destroy() end
	local s = SS:FindFirstChild(STASH_NAME); local k, g = 0, 0
	if s then
		local gl = s:FindFirstChild("GrassCells")
		if gl then for _, v in gl:GetChildren() do
			for x, y, z, m in v.Value:gmatch("(%-?%d+),(%-?%d+),(%-?%d+),(%a)") do
				local p = V3(tonumber(x), tonumber(y), tonumber(z)); local r = Region3.new(p, p + V3(4, 4, 4))
				local mt, oc = T:ReadVoxels(r, 4)
				if oc[1][1][1] > 0 then mt[1][1][1] = m == "G" and Enum.Material.Grass or Enum.Material.LeafyGrass; T:WriteVoxels(r, 4, mt, oc); g += 1 end
			end
		end end
		local tb = s:FindFirstChild("TB"); if tb then T:PasteRegion(tb, C0, true) end
		local ob = s:FindFirstChild("Objects")
		if ob then for _, v in ob:GetChildren() do
			local o, par = v.Value, findPath(v:GetAttribute("OrigParentPath")); if o and par then o.Parent = par; k += 1 end
		end end
		s:Destroy()
	end
	log(string.format("되돌림: 꺼냄 %d, 잔디 칸 %d", k, g))
end

local function build()
	local root = Instance.new("Folder"); root.Name = OUT_NAME; root.Parent = WS
	-- (가) 입구 연석: 입구 안은 치우고 양 끝은 방호벽까지만 남김
	local nc = 0
	for _, p in HILL["가장자리"]:GetChildren() do
		local q = p.Position
		if p.Name == "연석" and math.abs(q.Z + 1905.5) < 0.3 and q.Y > 100 then
			local x0, x1 = q.X - p.Size.Z / 2, q.X + p.Size.Z / 2
			if x1 > XA and x0 < XB then
				for _, e in { { x0, math.min(x1, XA) }, { math.max(x0, XB), x1 } } do
					if e[2] - e[1] > 0.2 then box(p, "연석", e[1], e[2], q.Y - p.Size.Y / 2, q.Y + p.Size.Y / 2, -1906, -1905, root) end
				end
				stashObj(p); nc += 1
			end
		end
	end
	-- (나) 고가 바닥을 덮은 흙 걷기
	local tb = T:CopyRegion(Region3int16.new(C0, C1)); tb.Name = "TB"; tb.Parent = stash()
	T:FillBlock(CFrame.new(-540, 106, -1902), V3(40, 12, 12), Enum.Material.Air)
	-- (다) 길 끝 ↔ 고가 바닥 이음판: 길 높이 104.6 에서 바닥 기울기 그대로
	local ray = RaycastParams.new(); ray.FilterType = Enum.RaycastFilterType.Include; ray.FilterDescendantsInstances = { OW["외팔 칸"] }
	local za, zb = -1906.05, -1901.5
	local h = WS:Raycast(V3(-530, 110, zb), V3(0, -12, 0), ray); assert(h, "고가 바닥 못 찾음")
	local A, B = V3((XA + XB) / 2, 104.6, za), V3((XA + XB) / 2, h.Position.Y + 0.015, zb)
	local p = Instance.new("Part"); copyLook(p, HILL["차도"]["차도_284"]); p.Name = "고가 이음판"
	p.Size = V3(XB - XA, 0.6, (B - A).Magnitude); p.CFrame = CFrame.lookAt((A + B) / 2, B) * CFrame.new(0, -0.3, 0); p.Parent = root
	-- (라) 길 밑 잔디 → 흙
	local list, seen, n = {}, {}, 0
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
	local ps = {}
	for _, q in HILL["차도"]:GetChildren() do table.insert(ps, q) end
	for _, q in OW["외팔 칸"]:GetChildren() do if q.Name == "윗판" then table.insert(ps, q) end end
	for i, q in ps do
		local c, s = q.CFrame, q.Size / 2
		local function ext(a) return math.abs(c.XVector[a]) * s.X + math.abs(c.YVector[a]) * s.Y + math.abs(c.ZVector[a]) * s.Z end
		local e = V3(ext("X"), ext("Y"), ext("Z")); local a, b = q.Position - e, q.Position + e
		local function fl(v) return math.floor(v / 4) * 4 end
		local lo = V3(fl(a.X), fl(a.Y - 5), fl(a.Z)); local hi = V3(fl(b.X) + 4, fl(b.Y + 1) + 4, fl(b.Z) + 4)
		local r = Region3.new(lo, hi); local m, o = T:ReadVoxels(r, 4); local ch = false
		rp.FilterDescendantsInstances = { q }
		for ix = 1, o.Size.X do for iz = 1, o.Size.Z do
			local any = false
			for iy = 1, o.Size.Y do if GR[m[ix][iy][iz]] and o[ix][iy][iz] > 0 then any = true end end
			if any then
				local x, z = lo.X + (ix - 1) * 4, lo.Z + (iz - 1) * 4; local hit
				for _, dx in { 0.2, 1.4, 2.6, 3.8 } do for _, dz in { 0.2, 1.4, 2.6, 3.8 } do
					hit = hit or WS:Raycast(V3(x + dx, b.Y + 3, z + dz), V3(0, -(e.Y * 2 + 6), 0), rp)
				end end
				if hit then for iy = 1, o.Size.Y do
					local g = GR[m[ix][iy][iz]]
					if g and o[ix][iy][iz] > 0 then
						local key = string.format("%d,%d,%d", x, lo.Y + (iy - 1) * 4, z)
						if not seen[key] then seen[key] = true; table.insert(list, key .. "," .. g); n += 1 end
						m[ix][iy][iz] = Enum.Material.Ground; ch = true
					end
				end end
			end
		end end
		if ch then T:WriteVoxels(r, 4, m, o) end
		if i % 80 == 0 then task.wait() end
	end
	local gf = sub("GrassCells")
	for i = 1, #list, 500 do local v = Instance.new("StringValue"); v.Name = "g" .. i; v.Value = table.concat(list, ";", i, math.min(#list, i + 499)); v.Parent = gf end
	log(string.format("세움: 입구 연석 %d 치움, 이음판 %.2f → %.2f, 잔디 칸 %d → 흙", nc, A.Y, B.Y, n))
end

local function check()
	local root = WS:FindFirstChild(OUT_NAME); if not root then log("세운 것 없음"); return end
	-- 입구 단면: 흙·구멍·턱
	local soil, hole, step, n, ex = 0, 0, 0, 0, {}
	for x = XA + 0.4, XB - 0.3, 0.7 do
		if x < -541.1 or x > -538.9 then
			local last
			for z = -1909.9, -1870, 0.35 do
				n += 1
				local r = WS:Raycast(V3(x, 112, z), V3(0, -12, 0))
				if not r then hole += 1; last = nil
				else
					if r.Instance == T then soil += 1 end
					if last and math.abs(r.Position.Y - last) > 0.12 then step += 1; if #ex < 6 then table.insert(ex, string.format("(%.1f,%.1f %.2f→%.2f %s)", x, z, last, r.Position.Y, r.Instance.Name)) end end
					last = r.Position.Y
				end
			end
		end
	end
	log(string.format("입구 %d점: 흙 %d, 구멍 %d (원래 갈라진 틈 포함), 턱 %d %s", n, soil, hole, step, table.concat(ex, " ")))
	-- 남은 잔디: 언덕길 위 지형 레이
	local g = 0
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
	for _, q in HILL["차도"]:GetChildren() do
		local c = q.Position; local h = WS:Raycast(V3(c.X, c.Y + 1.5, c.Z), V3(0, -5, 0), rp)
		if h and GR[h.Material] then g += 1 end
	end
	log("길 가운데 밑 잔디 " .. g)
	for _, e in { { V3(-540, 107, -1916), V3(-530, 106, -1880) }, { V3(-552, 106, -1880), V3(-600, 107, -1916) } } do
		local a = PFS:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false }); a:ComputeAsync(e[1], e[2]); log("길찾기 " .. a.Status.Name)
	end
end

if STAGE == 0 then undo() elseif STAGE == 1 then undo(); build() elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")
