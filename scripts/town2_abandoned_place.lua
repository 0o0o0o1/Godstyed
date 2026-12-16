-- ⑦-10d 버려진 물건 (Kit16) 시험 배치 → Workspace.Town2_Props.Abandoned16 (먼저 town2_abandoned_setup.lua).
-- 자리 1: 바리케이드 D(Kit13, x −42..−53) 앞 마을 쪽(+X) 길 — 피난하다 막혀 짐을 버리고 간 줄.
--   차도 z −2095.5..−2064 (y 104.6), 남쪽 보도 z −2112..−2097 (y 105.1~105.2), 북쪽 보도 z −2062.5..−2047.5.
--   차도 북쪽은 폐차(픽업 154 c(−24,−2081), 승합 215 c(−29,−2062)) → 짐은 남쪽 차선 z −2095..−2089 와 보도에.
-- 자리 2: ShopStrip 보도 (벽 z −1048.6 앞, 바닥 y 0.75, Kit14 판자 x −622..−548·−784..−814 를 피해 x −680..−650).
-- 모듈 앞 = 지역 +Z, yaw(도) = Y 회전. 땅 높이는 레이캐스트(Town2_Props 와 이 폴더 빼고).
-- 검사(렌더 정점, EditableMesh): ① 정점이 그 자리 땅보다 0.08 넘게 아래 ② 기존 파트 상자 안 ③ 이 배치끼리 메시 상자 안.
local Kit = game:GetService("ServerStorage").Assets.Kit16
local AS = game:GetService("AssetService")
local P = workspace.Town2_Props
local V = Vector3.new
local L = { -- { 모듈, x, z, yaw }
	{ "AB_Case", -37.2, -2094, -70 }, { "AB_Cart", -35.5, -2090.8, -90 }, { "AB_StrollerFallen", -30.5, -2091.6, 10 },
	{ "AB_CaseOpen", -25, -2092.3, 160 }, { "AB_Clothes", -16, -2092, 20 }, { "AB_Duffel", -33, -2101, 30 },
	{ "AB_CartFallen", -12, -2104, 0 }, { "AB_Stroller", -7, -2055.5, 200 },
	{ "AB_Cart", -672, -1040, 35 }, { "AB_Clothes", -677, -1036.5, -10 }, { "AB_Duffel", -664, -1044.2, 80 },
	{ "AB_StrollerFallen", -655, -1039, -30 },
}
local old = P:FindFirstChild("Abandoned16"); if old then old:Destroy() end
local F = Instance.new("Folder"); F.Name = "Abandoned16"; F.Parent = P
-- (Exclude 에 Town2_Props 를 넣으면 너무 느려 Studio 가 멈춤 → 걸러 없이 쏘고 Town2_Props 에 맞으면 그 아래부터 다시)
local function ground(x, z)
	local o = V(x, 140, z)
	for _ = 1, 8 do
		local r = workspace:Raycast(o, V(0, -(o.Y + 20), 0))
		if not r then return nil end
		if not r.Instance:IsDescendantOf(P) then return r.Position.Y, r.Instance end
		o = r.Position - V(0, 0.01, 0)
	end
end
local placed, bad, ys, floor = {}, {}, {}, {}
for i, e in ipairs(L) do
	local y, inst = ground(e[2], e[3])
	if not y then bad[#bad + 1] = e[1] .. " 땅 없음"; y = 0 end
	if inst then floor[inst] = true end
	ys[#ys + 1] = string.format("%.2f", y)
	local m = Kit[e[1]]:Clone()
	m:PivotTo(CFrame.new(e[2], y, e[3]) * CFrame.Angles(0, math.rad(e[4]), 0))
	m.Name = string.format("%02d_%s", i, e[1]); m.Parent = F
	placed[#placed + 1] = m
end
-- 렌더 정점 (월드)
local cache = {}
local function verts(p)
	local uri = p.MeshContent.Uri
	local loc = cache[uri]
	if not loc then
		local em = AS:CreateEditableMeshAsync(Content.fromUri(uri))
		loc = {}
		for _, v in ipairs(em:GetVertices()) do loc[#loc + 1] = em:GetPosition(v) end
		em:Destroy(); cache[uri] = loc
	end
	local k = p.Size / p.MeshSize
	local w = table.create(#loc)
	for j, q in ipairs(loc) do w[j] = p.CFrame:PointToWorldSpace(q * k) end
	return w
end
local function inBox(cf, size, pts, shrink)
	local h, n = size / 2 - V(shrink, shrink, shrink), 0
	for _, q in ipairs(pts) do
		local l = cf:PointToObjectSpace(q)
		if math.abs(l.X) < h.X and math.abs(l.Y) < h.Y and math.abs(l.Z) < h.Z then n += 1 end
	end
	return n
end
local W = {} -- 모델별 { 메시파트, 정점 }
for _, m in ipairs(placed) do
	local list = {}
	for _, p in ipairs(m:GetChildren()) do if p:IsA("MeshPart") then list[#list + 1] = { p, verts(p) } end end
	W[m] = list
	-- ① 땅 아래: 바닥에서 0.3 안 정점만 그 자리 땅과 비교
	local under = 0
	for _, it in ipairs(list) do
		for _, q in ipairs(it[2]) do
			if q.Y < m:GetPivot().Y + 0.3 then
				local gy = ground(q.X, q.Z)
				if gy and q.Y < gy - 0.08 then under += 1 end
			end
		end
	end
	if under > 0 then bad[#bad + 1] = m.Name .. " 땅 아래 정점 " .. under end
end
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F }
for _, m in ipairs(placed) do
	local cf, s = m:GetBoundingBox()
	for _, h in ipairs(workspace:GetPartBoundsInBox(cf, s, op)) do -- ② 기존 파트
		if not h:IsA("Terrain") and not floor[h] then
			local n = 0
			for _, it in ipairs(W[m]) do n += inBox(h.CFrame, h.Size, it[2], 0.02) end
			if n > 0 then bad[#bad + 1] = string.format("%s×%s 정점 %d", m.Name, h:GetFullName():sub(11, 70), n) end
		end
	end
	for _, o in ipairs(placed) do -- ③ 이 배치끼리
		if o ~= m then
			for _, it in ipairs(W[o]) do
				local n = 0
				for _, my in ipairs(W[m]) do n += inBox(it[1].CFrame, it[1].Size, my[2], 0.02) end
				if n > 0 then bad[#bad + 1] = string.format("%s→%s.%s 정점 %d", m.Name, o.Name, it[1].Name, n) end
			end
		end
	end
end
return #placed .. " 놓음, 땅 " .. table.concat(ys, " ") .. ", 겹침 " .. #bad .. "\n" .. table.concat(bad, "\n")
