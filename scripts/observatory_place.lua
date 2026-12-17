-- 전망대 메시 배치 (Town2, 2026-12-17, 인수인계 ⑦-17). 마을 place execute_luau 로 실행, 다시 실행 가능.
-- 먼저 scripts/town2_observatory.lua 의 OB_STAGE=1 로 Collision 을 세워 둠 → 이 스크립트가 투명하게 바꿈 (속성 Hidden).
-- 메시 = 그룹 모델 91901413567636 (Observatory), 107413434898708 (Observatory_IvyCH). CFrame = 원점 * 가운데 (가운데 = exports/Observatory*_centers.json, 배치할 때 DATA 자리에 채움).
-- 재질 = 맵 것 Clone + ApplyMesh + Size = MeshSize. 메시는 충돌·쿼리·터치 끔.
-- 지형: 발자국 밑 Grass → Ground (풀이 바닥판을 뚫고 나와서). 원본 = ServerStorage.Town2_ObservatoryTerrain (TerrainRegion, 속성 Min). 되돌리기 _G.OP_UNDO_TERRAIN = true.
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB = Vector3.new, Color3.fromRGB
local ORIGIN = CFrame.new(0, 104.5, -1972)
local G, P, R = 104.5, 104.95, 117.95
local T = workspace.Terrain
local RMIN = Vector3int16.new(-18, 23, -513) -- 칸(4) 단위
local RMAX = Vector3int16.new(17, 28, -485)
if _G.OP_UNDO_TERRAIN then
	_G.OP_UNDO_TERRAIN = nil
	local b = SS:FindFirstChild("Town2_ObservatoryTerrain")
	if b then T:PasteRegion(b, RMIN, true); b:Destroy(); return "지형 되돌림" end
	return "백업 없음"
end
local CEN = {
	--@CENTERS@
}
local B2 = workspace.Town2_Buildings
local SF = B2["공사 중 철골"].SteelFrame
local SHOP = B2["작은 상가 줄 ShopStrip"].ShopStrip
local MEM = B2["묘지 + 성당 + 추모 쉼터"].Memorial
local C3 = Color3.new
local function E(n) return SHOP.East:FindFirstChild("ShopE_" .. n, true) end
local steel, mw = SF.SFB_steel2, SHOP.West
local M = { -- 재질: {원본, SA 색} 또는 {Material, Color, 투명}
	conc = { Enum.Material.Concrete, RGB(120, 115, 107) }, cap = { E("trim") }, roof = { E("roof") }, ceil = { E("ceil") }, wall = { E("ext") }, floor = { E("floor") },
	pave = { MEM.Memorial_pave }, steel = { steel, C3(.74, .68, .6) }, shade = { steel, C3(.8, .62, .48) }, sign = { steel, C3(.5, .68, .74) },
	vend = { steel, C3(.86, .4, .34) }, viewer = { steel, C3(.42, .62, .74) }, rebar = { steel, C3(.7, .46, .36) }, metal = { E("metal") },
	shutter = { E("shutter") }, wood = { MEM.Memorial_wood }, box = { E("box") }, paper = { MEM.Memorial_paper }, photo = { MEM.Memorial_photo },
	rail = { Enum.Material.CorrodedMetal, RGB(74, 57, 47) }, soil = { Enum.Material.Ground, RGB(61, 48, 35) }, glass = { Enum.Material.Glass, RGB(178, 204, 204), .6 },
	dark = { Enum.Material.SmoothPlastic, RGB(26, 26, 27) }, lamp = { Enum.Material.SmoothPlastic, RGB(206, 206, 196) }, canvas = { Enum.Material.Fabric, RGB(112, 98, 78) },
	brass = { Enum.Material.Metal, RGB(122, 102, 61) }, lockA = { Enum.Material.Metal, RGB(140, 52, 46) }, lockB = { Enum.Material.Metal, RGB(150, 146, 136) },
	IvyLeaves = { mw:FindFirstChild("ShopW_CH_I1_IvyLeaves", true) }, IvyStems = { mw:FindFirstChild("ShopW_CH_I1_IvyStems", true) },
}
for _, d in workspace:GetDescendants() do -- 투명 이끼 (2×2 아틀라스 89838256211209, 테두리가 자연스러움)
	local sa = d:IsA("MeshPart") and d.Name:find("_Moss") and d:FindFirstChildOfClass("SurfaceAppearance")
	if sa and sa.ColorMap:find("89838256211209") then M.Moss = { d }; break end
end
local NOSHADOW = { paper = true, photo = true, glass = true, lockA = true, lockB = true, brass = true, Moss = true, lamp = true }
local F = workspace.Town2_Observatory
local out = {}
local src = {}
for _, id in { 91901413567636, 107413434898708 } do
	local m = IS:LoadAsset(id)
	for _, d in m:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end
end
local old = F:FindFirstChild("Mesh"); if old then old:Destroy() end
old = F:FindFirstChild("Dressing"); if old then old:Destroy() end
local mesh = Instance.new("Model"); mesh.Name = "Mesh"
local n = 0
for name, c in CEN do
	local s = src[name]
	local key = name:match("_([%a]+)$")
	local spec = M[key]
	if not s or not spec or not spec[1] then table.insert(out, "없음 " .. name); continue end
	local p
	if typeof(spec[1]) == "Instance" then
		p = spec[1]:Clone()
		local tex = p.TextureID
		p:ApplyMesh(s)
		if tex ~= "" then p.TextureID = tex end
		for _, d in p:GetChildren() do if not d:IsA("SurfaceAppearance") then d:Destroy() end end
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa and spec[2] then sa.Color = spec[2] end
	else
		p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""
		p.Material = spec[1]; p.Color = spec[2]; p.Transparency = spec[3] or 0
	end
	p.Name = name; p.Size = s.MeshSize; p.CFrame = ORIGIN * CFrame.new(c)
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CastShadow = not NOSHADOW[key]; p.Parent = mesh; n += 1
end
mesh.Parent = F
for _, p in F.Collision:GetChildren() do p.Transparency = 1; p.CastShadow = false end
F.Collision:SetAttribute("Hidden", true)

-- 지형 풀
if not SS:FindFirstChild("Town2_ObservatoryTerrain") then
	local b = T:CopyRegion(Region3int16.new(RMIN, RMAX)); b.Name = "Town2_ObservatoryTerrain"; b.Parent = SS
end
local reg = Region3.new(V(RMIN.X, RMIN.Y, RMIN.Z) * 4, (V(RMAX.X, RMAX.Y, RMAX.Z) + V(1, 1, 1)) * 4)
local mt, oc = T:ReadVoxels(reg, 4)
local S, ng = mt.Size, 0
local function under(x, z)
	return (x > -42 and x < 42 and z > -1996 and z < -1948) or (x > -58 and x < 68 and z > -1951 and z < -1940) or (x > -9 and x < 9 and z > -2050 and z < -1992)
end
for i = 1, S.X do for j = 1, S.Y do for k = 1, S.Z do
	if mt[i][j][k] == Enum.Material.Grass and under((RMIN.X + i - .5) * 4, (RMIN.Z + k - .5) * 4) then mt[i][j][k] = Enum.Material.Ground; ng += 1 end
end end end
T:WriteVoxels(reg, 4, mt, oc)
task.wait(); task.wait()

-- 식생 (맵 것 복제)
local dress = Instance.new("Model"); dress.Name = "Dressing"
local rng = Random.new(1972)
local PP = SS.PlazaProps
local function plant(tpl, x, z, y, scale, sink)
	local t = PP[tpl]:Clone()
	for _, d in t:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true; d.CanCollide = false; d.CanTouch = false; d.CanQuery = false; if d.Name:find("_Col$") then d:Destroy() end end
	end
	t:ScaleTo(t:GetScale() * scale)
	t:PivotTo(t:GetPivot() * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0))
	local lo, cx, cz, big = math.huge, 0, 0, nil -- 가장 낮은 곳 = 파트 상자 밑
	local cf, sz = t:GetBoundingBox()
	lo = cf.Y - sz.Y / 2
	t:PivotTo(t:GetPivot() + V(x - cf.X, y - sink - lo, z - cf.Z))
	t.Name = tpl; t.Parent = dress
end
local SOIL = P + 1.28
for _, b in { { -36.2, -31.8, -1989, -1967.5, 8 }, { -18.8, -12.2, -1992.2, -1990.8, 3 }, { 12.2, 22.8, -1992.2, -1990.8, 4 } } do
	for i = 1, b[5] do
		local f = (i - .5) / b[5]
		local x = b[2] - b[1] > 5 and b[1] + f * (b[2] - b[1]) or rng:NextNumber(b[1], b[2])
		local z = b[2] - b[1] > 5 and rng:NextNumber(b[3], b[4]) or b[3] + f * (b[4] - b[3])
		if i % 3 == 0 then plant("WeedBush", x, z, SOIL, rng:NextNumber(.26, .34), .12) else plant("GrassTuft", x, z, SOIL, rng:NextNumber(.45, .62), .12) end
	end
end
-- 바닥판 둘레 흙에서 자란 풀·덤불
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
local nEdge = 0
local function edge(x, z)
	local h = workspace:Raycast(V(x, 112, z), V(0, -14, 0), rp)
	if h and h.Position.Y > 103.6 and h.Position.Y < 105.2 then
		if rng:NextNumber() < .3 then plant("WeedBush", x, z, h.Position.Y, rng:NextNumber(.3, .45), .2) else plant("GrassTuft", x, z, h.Position.Y, rng:NextNumber(.5, .8), .2) end
		nEdge += 1
	end
end
for x = -38, 38, 7 do if math.abs(x) > 9 then edge(x + rng:NextNumber(-2, 2), -1995.6 - rng:NextNumber(0, 1)) end end
for z = -1992, -1953, 7 do edge(41.8 + rng:NextNumber(0, 1), z + rng:NextNumber(-2, 2)) end
for z = -2044, -2000, 8 do for _, s in { -1, 1 } do edge(s * (8.8 + rng:NextNumber(0, .8)), z + rng:NextNumber(-3, 3)) end end
dress.Parent = F

-- 빗물·녹 얼룩 (옹벽·절벽 계단과 같은 텍스처, 투명 얇은 판)
local st = F:FindFirstChild("얼룩"); if st then st:Destroy() end
st = Instance.new("Model"); st.Name = "얼룩"
local RUN = { "98280302343983", "111635284427537", "103664532531623" }
local RUST = { "86340396766385", "130029161708107", "119495795130445", "125908196976796" }
local N_ = Enum.NormalId
local function film(x0, x1, y0, y1, z0, z1, faces, tu, tv, tr, ids)
	local p = Instance.new("Part"); p.Name = "얼룩판"; p.Anchored = true; p.Size = V(x1 - x0, y1 - y0, z1 - z0); p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Transparency = 1; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Material = Enum.Material.SmoothPlastic
	for _, f in faces do
		local t = Instance.new("Texture"); t.Name = "얼룩"; t.Texture = "rbxassetid://" .. ids[rng:NextInteger(1, #ids)]; t.Face = f
		t.StudsPerTileU = tu; t.StudsPerTileV = tv; t.OffsetStudsU = rng:NextNumber(0, tu); t.Transparency = tr; t.Parent = p
	end
	p.Parent = st
	return p
end
local e = .04
film(-28, 38, R - 2.1, R + .55, -1988 - e, -1988 - e + .02, { N_.Front }, 22, 2.7, .1, RUN)
film(10.3, 28, R - 2.1, R + .55, -1958 + e - .02, -1958 + e, { N_.Back }, 18, 2.7, .1, RUN)
film(28 + e - .02, 28 + e, R - 2.1, R + .55, -1980, -1958, { N_.Right }, 22, 2.7, .1, RUN)
for _, c in { { -25.5, -1985.5 }, { -12, -1985.5 }, { -12, -1973 }, { -12, -1960.5 }, { 12, -1960.5 }, { 25.5, -1960.5 } } do
	film(c[1] - .84, c[1] + .84, P + 1.1, R - 2.6, c[2] - .84, c[2] + .84, { N_.Front, N_.Back, N_.Left, N_.Right }, 7, 9.4, .15, RUN)
end
film(-.4 - e, -.4 - e + .02, P + .6, R - 1.5, -1976.2, -1973.9, { N_.Left }, 9, 10.9, .2, RUN)
film(1, 24.6, P + .6, P + 3.3, -1972.6 + e - .02, -1972.6 + e, { N_.Back }, 14, 2.7, .25, RUN)
for i = 0, 13 do -- 반원 발코니 앞면
	local a = math.pi * (i + .5) / 14
	local w = 2 * 10.06 * math.tan(math.pi / 28)
	local p = film(-w / 2, w / 2, R - 2.1, R + .55, -.01, .01, { N_.Back }, 7, 2.7, .1, { RUN[i % 3 + 1] })
	p.CFrame = CFrame.new(0, R - .775, -1958) * CFrame.Angles(0, a - math.pi / 2, 0) * CFrame.new(0, 0, 10.06)
end
film(36.16, 37.84, P + .1, R - 1.6, -1986.34, -1984.66, { N_.Front, N_.Back, N_.Left, N_.Right }, 7, 11.4, .1, RUN) -- 윗참 기둥
do -- 참 받침 (계단 가운데 벽)
	local b = F.Collision["참 받침"]; local c, z = b.Position, b.Size
	film(c.X - z.X / 2 - .04, c.X + z.X / 2 + .04, P + .05, c.Y + z.Y / 2 - .05, c.Z - z.Z / 2 - .04, c.Z + z.Z / 2 + .04, { N_.Left, N_.Right, N_.Front, N_.Back }, 10, z.Y, .1, RUN)
end
for i = 1, 9 do -- 난간 밑 녹물
	local x = -24 + i * 6 + rng:NextNumber(-1.5, 1.5); local sc = rng:NextNumber(.5, .9)
	film(x - sc, x + sc, R - 1.9, R + .5, -1988.08, -1988.06, { N_.Front }, 2 * sc, 2.4, rng:NextNumber(.1, .35), RUST)
end
st.Parent = F
for _, d in F:GetDescendants() do if d:IsA("PackageLink") or d:IsA("LuaSourceContainer") then d:Destroy() end end
game:GetService("ChangeHistoryService"):SetWaypoint("전망대 배치")
table.insert(out, ("메시 %d, 풀→흙 %d칸, 식생 %d (둘레 %d), 얼룩판 %d"):format(n, ng, #dress:GetChildren(), nEdge, #st:GetChildren()))
return table.concat(out, "\n")
