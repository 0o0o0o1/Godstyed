-- 고가도로 물때·흙때 조각 (2026-12-22). town2_overpass_conc.lua 다음에. 텍스처 = scripts/overpass_textures.py (stain).
--   기둥 위 = 머리보 밑에서 흘러내린 긴 물때 (한두 쪽만) · 기둥 밑 = 흙때 (한 바퀴) · 방호벽 바깥/안쪽·머리보·교대 = 짧은 물때
--   조각마다 길이·자리·좌우 뒤집기·진하기가 다르고, 양 끝은 꼭짓점 알파로 사라짐. 구역(500 스터드)별로 한 메시.
-- _G.OS_STAGE = "make" 메시 만들어 그룹 에셋으로 올림 → 끝에 IDS 줄 출력 / 1 놓기 (IDS 로) / 0 지우기 / "count" 수만
local STAGE = _G.OS_STAGE or 1
local IDS = _G.OS_IDS or { ["-1_-4"] = 108637607561288, ["-2_-4"] = 118103380014606, ["0_-3"] = 120666457092994, ["0_-4"] = 113833306570842, ["1_-2"] = 98169907334130, ["1_-3"] = 121744005789105, ["1_-4"] = 126190172807279 }
local MAP = { Color = "rbxassetid://76808832946327", Roughness = "rbxassetid://98162131617233", Normal = "rbxassetid://96606488960030" }
local AS = game:GetService("AssetService")
local CHS = game:GetService("ChangeHistoryService")
local NAME = "Town2_Overpass_Stain"
local CELL, OFF, TILE = 500, 0.05, 24
local OV, WEST, RAMP = workspace.Town2_Blockout["고가도로"], workspace.Town2_OverpassWest, workspace.Town2_OverpassRamps
local rng = Random.new(2212)
local R = function(a, b) return rng:NextNumber(a, b) end

if STAGE == 0 then
	local f = workspace:FindFirstChild(NAME)
	if f then f:Destroy() end
	CHS:SetWaypoint("Overpass stain removed")
	return "지움"
end

-- 띠: v 시작, 높이(스터드)
local SHORT, LONG, DIRT = { 0, 5 }, { 5.5, 12 }, { 18, 5.5 }
local cells, stat = {}, {}
local function cellOf(p)
	local k = ("%d_%d"):format(math.floor(p.X / CELL), math.floor(p.Z / CELL))
	cells[k] = cells[k] or {}
	return cells[k]
end
-- 한 조각: at(x, y) = 자리 (x 가로 스터드, y 위에서 아래로), 법선 nor(x). cols = 가로 나눔 수
local function strip(kind, band, L, H, vs, str, at, nor, cols)
	local fade = math.min(L * 0.3, R(1.2, 2.6))
	local xs = { 0, fade, L - fade, L }
	if cols > 1 then -- 둥근 면은 고르게 잘게 (흐려지는 끝까지 — 한 칸이 넓으면 기둥 속으로 파묻힘)
		xs = {}
		for i = 0, cols do xs[i + 1] = L * i / cols end
	end
	local function al(x) return str * math.clamp(math.min(x, L - x) / fade, 0, 1) end
	local u0, dir = R(0, 1), rng:NextInteger(0, 1) * 2 - 1
	local list = cellOf(at(L / 2, 0))
	local dirt = band == DIRT
	local v0, v1 = band[1], band[1] + math.min(band[2], H / vs)
	if dirt then v0, v1 = band[1] + band[2] - math.min(band[2], H / vs), band[1] + band[2] end
	for i = 1, #xs - 1 do
		local a, b = xs[i], xs[i + 1]
		local aa, ab = al(a), al(b)
		table.insert(list, {
			p = { at(a, 0), at(b, 0), at(b, H), at(a, H) }, n = { nor(a), nor(b), nor(b), nor(a) }, a = { aa, ab, ab, aa },
			uv = { Vector2.new(u0 + dir * a / TILE, v0 / TILE), Vector2.new(u0 + dir * b / TILE, v0 / TILE), Vector2.new(u0 + dir * b / TILE, v1 / TILE), Vector2.new(u0 + dir * a / TILE, v1 / TILE) },
		})
	end
	stat[kind] = (stat[kind] or 0) + 1
end
-- 평평한 면 위 끝을 따라 여러 조각: c = 면 위 끝 가운데, along·down·n = 방향, w × h
local function face(kind, band, c, along, down, n, w, h, cover, s0, s1, lmin, lmax)
	local x = -w / 2 + R(0, 3)
	while x < w / 2 - 2 do
		local L = math.min(R(lmin, lmax), w / 2 - x)
		if L >= 2 and rng:NextNumber() < cover then
			local o = c + along * x + n * OFF
			strip(kind, band, L, h, R(0.85, 1.3), R(s0, s1), function(a, y) return o + along * a + down * y end, function() return n end, 1)
		end
		x += L * R(0.7, 1.15)
	end
end

-- 1) 기둥
local function pillars(root)
	for _, p in root:GetDescendants() do
		if p:IsA("Part") and p.Shape == Enum.PartType.Cylinder and p.Name == "기둥" and p.Material == Enum.Material.Concrete and math.abs(p.CFrame.RightVector.Y) > 0.98 then
			local r, top, bot = p.Size.Y / 2 + 0.06, p.Position.Y + p.Size.X / 2, p.Position.Y - p.Size.X / 2
			local cap, base
			for _, q in p.Parent:GetChildren() do
				if q:IsA("BasePart") and (Vector2.new(q.Position.X, q.Position.Z) - Vector2.new(p.Position.X, p.Position.Z)).Magnitude < 6 then
					if q.Name == "머리보" and math.abs(q.Position.Y - top) < 8 then cap = q.Position.Y - q.Size.Y / 2
					elseif q.Name == "기둥 밑" then base = q.Position.Y + (q:IsA("Part") and q.Size.X or q.Size.Y) / 2 end
				end
			end
			top = cap or top
			bot = base or bot
			local ctr = Vector3.new(p.Position.X, 0, p.Position.Z)
			local h = top - bot
			local function arc(kind, band, th0, span, y0, H, vs, str)
				local L = span * r
				local f = function(x) local t = th0 + x / r return Vector3.new(math.cos(t), 0, -math.sin(t)) end
				strip(kind, band, L, H, vs, str, function(x, y) return ctr + f(x) * r + Vector3.new(0, y0 - y, 0) end, f, math.max(4, math.ceil(span / 0.24)))
			end
			local t = R(0, 6.28)
			for _ = 1, (rng:NextNumber() < 0.7 and 2 or 1) do
				local vs = R(0.8, 1.45)
				arc("기둥 위", LONG, t, R(1.7, 3.4), top, math.min(12 * vs, h * 0.75), vs, R(0.8, 1))
				t += R(2.4, 3.8)
			end
			t = R(0, 6.28)
			for _ = 1, 2 do
				local vs = R(0.75, 1.25)
				arc("기둥 밑", DIRT, t, 4.3, bot + math.min(5.5 * vs, h * 0.4), math.min(5.5 * vs, h * 0.4), vs, R(0.8, 1))
				t += 3.14
			end
		end
	end
end
pillars(OV)
pillars(WEST)

-- 2) 방호벽·머리보·교대
for _, root in { OV, WEST, RAMP } do
	local deck = {}
	for _, p in root:GetDescendants() do
		if p:IsA("BasePart") and (p.Name == "거더" or p.Name == "윗판") then table.insert(deck, p) end
	end
	for _, p in root:GetDescendants() do
		if p:IsA("Part") and p.Material == Enum.Material.Concrete then
			local cf, s = p.CFrame, p.Size
			local X, Y, Z = cf.RightVector, cf.UpVector, -cf.LookVector
			local topc = cf.Position + Y * s.Y / 2
			if p.Name == "방호벽" and math.max(s.X, s.Z) >= 4 then
				local thin, long, w, d = X, Z, s.Z, s.X
				if s.X > s.Z then thin, long, w, d = Z, X, s.X, s.Z end
				local best, bd = nil, 1e9                                   -- 바깥 = 가장 가까운 상판 가운데의 반대쪽
				for _, q in deck do
					local rel = q.CFrame:PointToObjectSpace(p.Position)
					local e = Vector3.new(math.max(math.abs(rel.X) - q.Size.X / 2, 0), math.max(math.abs(rel.Y) - q.Size.Y / 2, 0), math.max(math.abs(rel.Z) - q.Size.Z / 2, 0)).Magnitude + 0.01 * rel.Magnitude
					if e < bd then best, bd = q, e end
				end
				local out = thin * ((best and thin:Dot(p.Position - best.Position) < 0) and -1 or 1)
				face("방호벽 바깥", SHORT, topc + out * d / 2, long, -Y, out, w, s.Y, 0.72, 0.55, 1, 6, 20)
				face("방호벽 안", SHORT, topc - out * d / 2, long, -Y, -out, w, s.Y, 0.4, 0.4, 0.8, 5, 15)
			elseif p.Name == "머리보" then
				for _, k in { 1, -1 } do face("머리보", SHORT, topc + Z * k * s.Z / 2, X, -Y, Z * k, s.X, s.Y, 0.85, 0.6, 1, 6, 13) end
			elseif p.Name == "머리보 끝" then
				for _, k in { 1, -1 } do
					face("머리보", SHORT, topc + Z * k * s.Z / 2, X, -Y, Z * k, s.X, s.Y, 0.6, 0.5, 0.9, 4, 9)
					face("머리보", SHORT, topc + X * k * s.X / 2, Z, -Y, X * k, s.Z, s.Y, 0.8, 0.6, 1, 4, 7)
				end
			elseif p.Name == "교대 몸체" then
				for _, k in { 1, -1 } do for _ = 1, 2 do face("교대", LONG, topc + Z * k * s.Z / 2, X, -Y, Z * k, s.X, 15, 0.8, 0.6, 1, 8, 20) end end
			elseif p.Name == "날개벽" then
				for _, k in { 1, -1 } do face("교대", LONG, topc + X * k * s.X / 2, Z, -Y, X * k, s.Z, 15, 0.8, 0.6, 1, 7, 16) end
			end
		end
	end
end

local names, tri = {}, 0
for k, l in cells do table.insert(names, k) tri += #l * 2 end
table.sort(names)
local out = {}
for k, n in stat do table.insert(out, k .. " " .. n) end
local info = ("조각 %s / 삼각형 %d / 메시 %d"):format(table.concat(out, " · "), tri, #names)
if STAGE == "count" then return info end

local function box(l)
	local a, b = Vector3.one * 1e9, Vector3.one * -1e9
	for _, q in l do for _, p in q.p do a = a:Min(p) b = b:Max(p) end end
	return a, b
end
if STAGE == "make" then
	local res = {}
	for _, k in names do
		local l = cells[k]
		local a, b = box(l)
		local mid = (a + b) / 2
		local em = AS:CreateEditableMesh()
		local cmap = {}
		for i, q in l do
			local v, n, u, c = {}, {}, {}, {}
			for j = 1, 4 do
				v[j] = em:AddVertex(q.p[j] - mid)
				n[j] = em:AddNormal(q.n[j])
				u[j] = em:AddUV(q.uv[j])
				local ak = math.floor(q.a[j] * 50 + 0.5)
				cmap[ak] = cmap[ak] or em:AddColor(Color3.new(1, 1, 1), ak / 50)
				c[j] = cmap[ak]
			end
			-- 겉면이 법선 쪽을 보도록
			local flip = (q.p[2] - q.p[1]):Cross(q.p[3] - q.p[1]):Dot(q.n[1]) < 0
			for _, t in { { 1, 2, 3 }, { 1, 3, 4 } } do
				if flip then t = { t[1], t[3], t[2] } end
				local f = em:AddTriangle(v[t[1]], v[t[2]], v[t[3]])
				em:SetFaceNormals(f, { n[t[1]], n[t[2]], n[t[3]] })
				em:SetFaceUVs(f, { u[t[1]], u[t[2]], u[t[3]] })
				em:SetFaceColors(f, { c[t[1]], c[t[2]], c[t[3]] })
			end
			if i % 300 == 0 then task.wait() end
		end
		em:RemoveUnused()
		local ok, r, id
		for _ = 1, 3 do
			ok, r, id = pcall(function()
				return AS:CreateAssetAsync(em, Enum.AssetType.Mesh, { Name = NAME .. "_" .. k, Description = "Town2 overpass stain", CreatorId = 597081155, CreatorType = Enum.AssetCreatorType.Group })
			end)
			if ok and r == Enum.CreateAssetResult.Success then break end
			task.wait(3)
		end
		em:Destroy()
		table.insert(res, (ok and id) and ('["%s"]=%s'):format(k, tostring(id)) or ("실패 " .. k .. " " .. tostring(r)))
	end
	return info .. "\n{" .. table.concat(res, ",") .. "}"
end

local old = workspace:FindFirstChild(NAME)
if old then old:Destroy() end
local f = Instance.new("Folder")
f.Name = NAME
local fail = {}
-- 새로 만든 SurfaceAppearance 는 Studio 에서 그림을 안 받음 → 맵에 있는 바닥 얼룩 것을 복사해 그림만 바꿈
local SA0
for _, d in workspace:GetDescendants() do
	if d:IsA("SurfaceAppearance") and d.AlphaMode == Enum.AlphaMode.Transparency and d.NormalMap ~= "" and d.Parent:IsA("MeshPart") then SA0 = d break end
end
for _, k in names do
	local a, b = box(cells[k])
	local ok, mp = pcall(function()
		return AS:CreateMeshPartAsync(Content.fromAssetId(IDS[k]), { CollisionFidelity = Enum.CollisionFidelity.Box })
	end)
	if ok then
		mp.Name = "Stain_" .. k
		mp.Size = b - a
		mp.CFrame = CFrame.new((a + b) / 2)
		mp.Anchored, mp.CastShadow = true, false
		mp.CanCollide, mp.CanQuery, mp.CanTouch = false, false, false
		mp.Material = Enum.Material.Concrete
		mp.Transparency = 0.02
		local sa = SA0:Clone()
		sa.Name = "OverpassStainSA"
		sa.Color = Color3.new(1, 1, 1)
		sa.NormalMap = MAP.Normal
		sa.MetalnessMap = ""
		sa.AlphaMode = Enum.AlphaMode.Transparency
		sa.ColorMap = MAP.Color
		sa.RoughnessMap = MAP.Roughness
		sa.Parent = mp
		mp.Parent = f
	else
		table.insert(fail, k .. " " .. tostring(mp))
	end
end
f.Parent = workspace
CHS:SetWaypoint("Overpass stain placed")
return info .. " / 놓음 " .. #f:GetChildren() .. " / 실패 " .. table.concat(fail, "; ")
