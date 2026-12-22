-- Town2 굽은 보도(모퉁이·커브) 블록 줄눈 잇기 (2026-12-23, 사용자 "보도블럭 수정해줘")
-- 원래: 가는 쐐기(WedgePart)를 부채처럼 돌려 붙여 조각마다 블록 무늬 방향이 달라 줄눈이 깨짐.
-- 바꿈: 같은 자리에 납작한 메시 한 장(윗면 + 바깥 옆면). 방향·무늬 칸은 맞닿은 옆 보도에 맞춤. 쐐기는 투명 충돌로 남김.
-- _G.SC = {stage = "preview"} 올리지 않고 보기 / "make" 그룹 에셋으로 올려 놓기 / "place" DATA 로 놓기 / "undo" 되돌리기.  only = "이름 일부"
assert(game.PlaceId == 82342558870429)
local AS = game:GetService("AssetService")
local OPT = _G.SC or { stage = "place" }
local TILE = 10 -- 재질 Town2_Sidewalk 의 StudsPerTile
local OUT = "Town2_SidewalkCurves"
local DATA = [[
Town2_RoadCorners|대계단 앞 D4 보도=138041561386028
Town2_RoadCorners|큰길×동쪽 길 B2 보도=135286015575092
Town2_RoadCorners|큰길×동쪽 길 B4 보도=132524348974817
Town2_RampEntry|램프 코 보도=106296363539180
Town2_RampEntry|벽 모서리 보도=129016505856498
Town2_RoadCorners|큰길×서쪽 길 A2 보도=122186820375392
Town2_RoadCorners|램프 입구 F1 보도=73146106472800
Town2_ParkingRoad|앞마당 북동 모서리 보도=120724481522937
Town2_RoadCorners|북쪽 길×동쪽 길 E2 보도=130703730277968
Town2_RoadCorners|북쪽 길×동쪽 길 E1 보도=75663506687632
Town2_RoadCorners|북쪽 길×대로 D2 보도=82062513039371
Town2_RoadCorners|대계단 앞 D3 보도=92334618075742
Town2_ParkingRoad|앞마당 들어옴 넓힘 보도=97371231111260
Town2_ParkingRoad|교차로 모서리 보도=139899857383008
Town2_RoadCorners|램프 출구×L1 G1 보도=134827546312012
Town2_RoadCorners|큰길×서쪽 길 A4 보도=126749823937697
Town2_RoadCorners|큰길×서쪽 길 A1 보도=135353944490258
Town2_RoadCorners|L2×고가 접속로 H1 보도=127162274436788
Town2_ParkingRoad|앞마당 남서 모서리 보도=118612701129608
Town2_RoadCorners|큰길×동쪽 길 B1 보도=127124855009996
Town2_RoadCorners|큰길×서쪽 길 A3 보도=126195727193640
Town2_RoadCorners|L2×고가 접속로 H2 보도=106785514056492
Town2_RoadCorners|큰길×동쪽 길 B3 보도=129095569294683
Town2_L1East|L1 동끝 보도=123297520417090
Town2_RoadCorners|북쪽 길×대로 D1 보도=127867219103487
Town2_SRoad|북쪽 보도=107487556818233
Town2_SRoad|S자 남쪽 보도=112233604126872
]]
local V = Vector3.new
local SKIP = { ["보도 턱 낮춤"] = true } -- 비스듬한 턱은 그대로

local function isWalk(p) return p:IsA("BasePart") and p.MaterialVariant == "Town2_Sidewalk" end
local function key(p) local q = p while q.Parent ~= workspace do q = q.Parent end return q.Name .. "|" .. p.Name end
-- only 를 주면 그 묶음만 되돌림 (나머지 메시는 그대로)
local function undo(only)
	local n = 0
	for _, p in workspace:GetDescendants() do
		if p:IsA("BasePart") and p:GetAttribute("SwCurve") ~= nil and (not only or key(p):find(only, 1, true)) then p.Transparency = 0 p.CastShadow = true p:SetAttribute("SwCurve", nil) n += 1 end
	end
	local f = workspace:FindFirstChild(OUT)
	if f and only then for _, m in f:GetChildren() do if m.Name:find(only, 1, true) then m:Destroy() end end elseif f then f:Destroy() end
	return n
end
if OPT.stage == "undo" then return "되돌림 " .. undo(OPT.only) end
undo(OPT.only)

-- 묶음
local G, walks = {}, {}
for _, p in workspace:GetDescendants() do
	if isWalk(p) then
		if p:IsA("WedgePart") and not SKIP[p.Name] and math.abs(p.CFrame.RightVector.Y) > .99 then
			local k = key(p)
			if not OPT.only or k:find(OPT.only, 1, true) then G[k] = G[k] or {} table.insert(G[k], p) end
		elseif not p:IsA("WedgePart") then table.insert(walks, p) end
	end
end
-- 같은 이름의 네모 조각(굽은 길을 채운 가는 띠)도 같은 묶음으로
for i = #walks, 1, -1 do
	local p = walks[i] local l = p:IsA("Part") and G[key(p)]
	if l and p.CFrame.UpVector.Y > .999 then table.insert(l, p) table.remove(walks, i) end
end

-- 쐐기 윗면 세모 (월드)
local function topTris(p)
	local s = p.Size / 2
	if p:IsA("Part") then
		local a, b, c, d = p.CFrame * V(-s.X, s.Y, -s.Z), p.CFrame * V(s.X, s.Y, -s.Z), p.CFrame * V(s.X, s.Y, s.Z), p.CFrame * V(-s.X, s.Y, s.Z)
		return { { a, b, c }, { a, c, d } }
	end
	local x = p.CFrame.RightVector.Y > 0 and s.X or -s.X
	return { { p.CFrame * V(x, -s.Y, -s.Z), p.CFrame * V(x, -s.Y, s.Z), p.CFrame * V(x, s.Y, s.Z) } }
end
local function cross2(a, b, c) return (b.X - a.X) * (c.Z - a.Z) - (b.Z - a.Z) * (c.X - a.X) end

-- 가장 많이 맞닿은 옆 보도 = 무늬 기준
local function neighbour(pts, y)
	local op = OverlapParams.new() op.FilterType = Enum.RaycastFilterType.Include op.FilterDescendantsInstances = walks
	local hit = {}
	for _, p in pts do
		for _, q in workspace:GetPartBoundsInRadius(V(p.X, y - .2, p.Z), .6, op) do
			if math.abs(q.CFrame.UpVector.Y) > .99 then hit[q] = (hit[q] or 0) + 1 end
		end
	end
	local best, bn = nil, 0
	for q, n in hit do local w = n + math.min(q.Size.X, q.Size.Z) * .01 if w > bn then best, bn = q, w end end
	return best
end

local function build(list)
	local tris, pts, y, thick = {}, {}, nil, 0
	for _, p in list do
		for _, t in topTris(p) do
		local a, b, c = t[1], t[2], t[3]
		if cross2(a, b, c) > 0 then b, c = c, b end -- 위에서 봐서 시계 반대 = 법선 위
		table.insert(tris, { a, b, c }) table.insert(pts, a) table.insert(pts, b) table.insert(pts, c)
		y = y or a.Y
		assert(math.abs(a.Y - y) < .02, "높이가 다른 조각 " .. p.Name)
		end
		thick = math.max(thick, p:IsA("Part") and p.Size.Y or p.Size.X)
	end
	local nb = neighbour(pts, y)
	local rot = nb and CFrame.fromMatrix(V(), nb.CFrame.RightVector, V(0, 1, 0)) or CFrame.new()
	local o = nb and nb.Position or V()
	-- 기준 축에서의 상자
	local mn, mx = V(1, 1, 1) * 1e6, V(1, 1, 1) * -1e6
	for _, p in pts do local l = rot:PointToObjectSpace(p - o) mn = mn:Min(l) mx = mx:Max(l) end
	local mid = (mn + mx) / 2
	-- 가운데를 옆 보도 가운데에서 무늬 칸의 정수배만큼 떨어지게 (무늬가 이어짐)
	local cx, cz = math.round(mid.X / TILE) * TILE, math.round(mid.Z / TILE) * TILE
	local hx, hz = math.max(mx.X - cx, cx - mn.X), math.max(mx.Z - cz, cz - mn.Z)
	local cf = rot + o + rot:VectorToWorldSpace(V(cx, 0, cz)) cf = cf - V(0, cf.Position.Y, 0) + V(0, y - thick / 2, 0)

	local em = AS:CreateEditableMesh()
	local vid, up = {}, em:AddNormal(V(0, 1, 0))
	local function vert(l) -- 같은 점은 하나로 (틈 0.03)
		for _, e in vid do if (e.p - l).Magnitude < .03 then return e.i, e.p end end
		local i = em:AddVertex(l) table.insert(vid, { p = l, i = i }) return i, l
	end
	local edge, npos = {}, {}
	for _, t in tris do
		local id = {}
		for k = 1, 3 do local l = cf:PointToObjectSpace(t[k]) local i, q = vert(V(l.X, thick / 2, l.Z)) id[k] = i npos[i] = q end
		if id[1] ~= id[2] and id[2] ~= id[3] and id[1] ~= id[3] then
			local f = em:AddTriangle(id[1], id[2], id[3]) em:SetFaceNormals(f, { up, up, up })
			for k = 1, 3 do local a, b = id[k], id[k % 3 + 1] local key = math.min(a, b) .. "_" .. math.max(a, b) edge[key] = edge[key] and false or (edge[key] == nil and { a, b } or false) end
		end
	end
	for _, e in edge do -- 바깥 옆면
		if e then
			local a, b = npos[e[1]], npos[e[2]] local d = b - a
			local n = em:AddNormal(d:Cross(V(0, 1, 0)).Unit)
			local v1, v2, v3, v4 = em:AddVertex(a), em:AddVertex(b), em:AddVertex(b - V(0, thick, 0)), em:AddVertex(a - V(0, thick, 0))
			local f1, f2 = em:AddTriangle(v2, v1, v4), em:AddTriangle(v2, v4, v3)
			em:SetFaceNormals(f1, { n, n, n }) em:SetFaceNormals(f2, { n, n, n })
		end
	end
	-- 상자를 가운데 기준으로 맞추는 아주 작은 세모 둘 (바닥 밑에 숨음)
	for _, s in { 1, -1 } do
		local p = V(s * hx, -thick / 2, s * hz)
		local f = em:AddTriangle(em:AddVertex(p), em:AddVertex(p - V(0, 0, s * .02)), em:AddVertex(p - V(s * .02, 0, 0))) em:SetFaceNormals(f, { up, up, up })
	end
	em:RemoveUnused()
	return em, cf, V(hx * 2, thick, hz * 2), nb
end

local ids = {}
for k, i in DATA:gmatch("([^\n=]+)=(%d+)") do ids[k] = tonumber(i) end
local folder = workspace:FindFirstChild(OUT) or Instance.new("Folder") folder.Name = OUT folder.Parent = workspace
local out, new, n, t0 = {}, {}, 0, os.clock()
local run = 0
for k, list in G do
	while run >= 6 do task.wait(.1) end
	run += 1
	task.spawn(function()
	local ok, err = pcall(function()
		local em, cf, size, nb = build(list)
		local id = OPT.stage == "place" and ids[k]
		if OPT.stage == "make" then
			for _ = 1, 3 do
				local r, i = AS:CreateAssetAsync(em, Enum.AssetType.Mesh, { Name = "Town2_SidewalkCurve", Description = "Town2", CreatorId = 597081155, CreatorType = Enum.AssetCreatorType.Group })
				if r == Enum.CreateAssetResult.Success then id = i break end task.wait(3)
			end
			assert(id, "올리기 실패") table.insert(new, k .. "=" .. id)
		end
		assert(id or OPT.stage == "preview", "에셋 없음")
		local mp = AS:CreateMeshPartAsync(id and Content.fromAssetId(id) or Content.fromObject(em), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
		local w = list[1]
		mp.Name = k mp.Anchored = true mp.CanCollide = false mp.CanQuery = false mp.CanTouch = false
		mp.Material = w.Material mp.MaterialVariant = w.MaterialVariant mp.Color = w.Color mp.CastShadow = false mp.CFrame = cf
		local ds = (mp.Size - size).Magnitude mp.Parent = folder
		for _, p in list do p.Transparency = 1 p.CastShadow = false p:SetAttribute("SwCurve", true) end
		n += #list
		out[#out + 1] = ("%s 조각 %d 기준 %s 크기차 %.3f"):format(k, #list, nb and nb.Name or "없음", ds)
	end)
	if not ok then out[#out + 1] = "실패 " .. k .. " " .. tostring(err):sub(1, 140) end
	run -= 1
	end)
end
while run > 0 do task.wait(.1) end
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 sidewalk curves")
_G.SC_NEW = table.concat(new, "\n")
return ("메시 %d, 숨긴 조각 %d, %.0f초\n"):format(#folder:GetChildren(), n, os.clock() - t0) .. table.concat(out, "\n") .. "\nDATA\n" .. _G.SC_NEW
