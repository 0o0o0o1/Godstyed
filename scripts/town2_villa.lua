-- 빌라 2동 + 놀이터 (Town2 L2, 인수인계 ⑦-25) 상자 모형·검사. 자료는 scripts/villa_layout.py 가 채움.
--   python scripts/villa_layout.py && python scripts/upload_luau.py Town2Villa exports/town2_villa.lua --file
-- _G.VL_STAGE = 0 되돌리기 / 1 상자 모형 세우기 / 2 검사 (바깥 겹침·지형·길찾기)
-- 출력 Workspace.Town2_Villa.Collision. 블록아웃 상자·잔해 띠 → ServerStorage.Town2_BuildingsReplaced
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local DATA = {
--@DATA@
}
local STAGE = _G.VL_STAGE or 2
local E = Enum.Material
local C, S_ = E.Concrete, E.SmoothPlastic
local COL = {
	brick = { E.Brick, 142, 72, 56 }, plaster = { C, 206, 198, 180 }, slab = { C, 158, 154, 146 }, step = { C, 130, 127, 120 }, glass = { E.Glass, 190, 205, 200 },
	rail = { S_, 176, 172, 160 }, steel = { S_, 92, 84, 78 }, tank = { S_, 214, 178, 60 }, roof = { S_, 92, 108, 98 }, furn = { S_, 132, 96, 66 },
	rubble = { E.Pebble, 136, 112, 100 }, pave = { C, 138, 136, 130 }, sand = { E.Sand, 196, 176, 136 },
	play1 = { S_, 196, 62, 52 }, play2 = { S_, 62, 112, 168 }, play3 = { S_, 222, 178, 58 },
}
local NAME = "빌라 2동 + 놀이터"
local OLD = { { "건물", NAME }, { "잔해띠", NAME .. " 잔해 띠" } }
local function bin()
	local b = SS:FindFirstChild("Town2_BuildingsReplaced")
	if not b then b = Instance.new("Folder"); b.Name = "Town2_BuildingsReplaced"; b.Parent = SS end
	return b
end
-- 포장·건물 바닥 밑 지형 잔디 → 흙 (잎이 바닥을 뚫음). 바꾼 칸은 ServerStorage.Town2_VillaGrass 에 적어 STAGE 0 에서 되돌림
local function grass(on)
	local T, G, M = workspace.Terrain, SS:FindFirstChild("Town2_VillaGrass"), E
	local x0, y0, z0 = -296, 96, -2060
	local reg = Region3.new(V(x0, y0, z0), V(-68, 112, -1944))
	local mat, occ = T:ReadVoxels(reg, 4)
	local n, list = 0, {}
	if on then
		if G then return 0 end
		local BOX = { { -294, -69, -2059, -1998 }, { -289, -211, -1998, -1968 }, { -167, -75, -1998, -1962 }, { -202, -182, -1980, -1956 } }
		for i = 1, #mat do for j = 1, #mat[1] do for k = 1, #mat[1][1] do
			if mat[i][j][k] == M.Grass then
				local x, z = x0 + i * 4 - 2, z0 + k * 4 - 2
				for _, b in BOX do
					if x > b[1] - 2 and x < b[2] + 2 and z > b[3] - 2 and z < b[4] + 2 then
						mat[i][j][k] = M.Ground; n += 1; table.insert(list, i .. "," .. j .. "," .. k); break
					end
				end
			end
		end end end
		G = Instance.new("StringValue"); G.Name = "Town2_VillaGrass"; G.Value = table.concat(list, ";"); G.Parent = SS
	elseif G then
		for i, j, k in G.Value:gmatch("(%d+),(%d+),(%d+)") do
			i, j, k = tonumber(i), tonumber(j), tonumber(k)
			if mat[i][j][k] == M.Ground then mat[i][j][k] = M.Grass; n += 1 end
		end
		G:Destroy()
	end
	if n > 0 then T:WriteVoxels(reg, 4, mat, occ) end
	return n
end
if STAGE == 0 then
	local gr = grass(false)
	local f = workspace:FindFirstChild("Town2_Villa"); if f then f:Destroy() end
	for _, o in OLD do local x = bin():FindFirstChild(o[2]); if x then x.Parent = workspace.Town2_Blockout[o[1]] end end
	return "되돌림, 풀 " .. gr
end
if STAGE == 1 then
	local f = workspace:FindFirstChild("Town2_Villa")
	if not f then f = Instance.new("Folder"); f.Name = "Town2_Villa"; f.Parent = workspace end
	local old = f:FindFirstChild("Collision"); local hidden = old and old:GetAttribute("Hidden")
	if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = "Collision"
	for _, r in DATA do
		local w = r[2]:sub(1, 2) == "w:"
		local c = COL[w and r[2]:sub(3) or r[2]]
		local p = Instance.new(w and "WedgePart" or "Part")
		p.Name = r[1]; p.Material = c[1]; p.Color = Color3.fromRGB(c[2], c[3], c[4]); p.Anchored = true
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Transparency = r[2] == "glass" and .5 or 0
		p.Size = V(r[6], r[7], r[8])
		p.CFrame = CFrame.new(r[3], r[4], r[5]) * CFrame.fromEulerAnglesYXZ(math.rad(r[9]), math.rad(r[10]), math.rad(r[11]))
		if hidden then p.Transparency = 1; p.CastShadow = false end
		p.Parent = m
	end
	if hidden then m:SetAttribute("Hidden", true) end
	m.Parent = f
	local n = 0
	for _, o in OLD do
		local x = workspace.Town2_Blockout[o[1]]:FindFirstChild(o[2])
		if x then x:SetAttribute("OrigParent", x.Parent:GetFullName()); x.Parent = bin(); n += 1 end
	end
	local gr = grass(true)
	game:GetService("ChangeHistoryService"):SetWaypoint("빌라 상자 모형")
	return "상자 " .. #DATA .. ", 블록아웃 옮김 " .. n .. ", 풀→흙 " .. gr
end
-- 2) 검사
local out, changed = {}, {}
local FO = workspace.Town2_Villa
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and not p:IsDescendantOf(FO) and p.Position.X > -325 and p.Position.X < -30 and p.Position.Z < -1920 and p.Position.Z > -2090 then p.CanQuery = true; table.insert(changed, p) end
end
task.wait()
local op = OverlapParams.new(); op.FilterDescendantsInstances = { FO }; op.MaxParts = 400
local hits, n = {}, 0
for _, p in FO.Collision:GetChildren() do
	for _, q in workspace:GetPartsInPart(p, op) do if not q:IsA("Terrain") then hits[p.Name .. " x " .. q:GetFullName()] = true end end
end
for k in hits do n += 1; if n <= 30 then table.insert(out, "겹침 " .. k) end end
table.insert(out, "겹침(밖) " .. n)
for _, p in changed do p.CanQuery = false end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { workspace.Terrain }
local tr, low = 0, 0
for x = -293, -70, 4 do for z = -2058, -1948, 4 do
	local r = workspace:Raycast(V(x, 200, z), V(0, -190, 0), rp)
	if not r or r.Position.Y < 104.3 then low += 1 elseif r.Position.Y > 104.65 then tr += 1 end
end end
table.insert(out, "솟은 지형 점 " .. tr .. ", 꺼진 지형 점 " .. low)
local PS = game:GetService("PathfindingService")
-- 동 안쪽 좌표 → 월드
local function W(u, y, v) return V(-288 + u, y, -2036 + v) end
local function Ea(u, y, v) return V(-152 + u, y, -2030 + v) end
local g, f1, f2, f3, rf = 106, 108, 122, 136, 150
local road, stair = V(-180, g, -2078), V(-62, g, -1944)
local GOALS = {
	{ "길→대문→놀이터", road, V(-186, g, -2000), { -191, -171, -2062, -2055, 103, 110 } },
	{ "절벽 계단→길 (동쪽 담 밖)", stair, V(-62, g, -2058), { -69, -55, -2010, -1980, 103, 110 } },
	{ "절벽 계단→남쪽 마당→서쪽 끝", stair, V(-290, g, -1952), { -240, -200, -1974, -1947, 103, 110 } },
	{ "전망대 샛길→동쪽 동 옆", V(-62, g, -1996), V(-73, g, -2010), { -71, -68, -2004, -1988, 103, 110 } },
	{ "북쪽 담 틈→서쪽 동 현관", V(-256, g, -2066), W(42, g, 4), { -262, -250, -2061, -2054, 103, 110 } },
	{ "남쪽 마당→정자 마루", V(-180, g, -1960), V(-192, 108, -1968) },
	{ "놀이대 계단→미끄럼 단", V(-198, g, -1996), V(-180, 113, -2011), { -195, -184, -2014, -2008, 109, 116 } },
	{ "잔해 비탈→동쪽 동 2층", V(-176, g, -1986), Ea(26, f2, 44), { -150, -134, -1995, -1977, 108, 122 } },
	{ "동쪽 동 1층 무너진 거실", V(-160, g, -2004), Ea(30, f1, 44) },
}
for _, b in { { "서쪽 동", W }, { "동쪽 동", Ea } } do
	local nm, P = b[1], b[2]
	local ent = P(41.5, g, -8)
	for k, y in { f1, f2, f3 } do
		for _, s in { { "서쪽 집", 12, 27 }, { "동쪽 집", 64, 49 } } do
			table.insert(GOALS, { nm .. " 현관→" .. k .. "층 " .. s[1] .. " 거실", ent, P(nm == "동쪽 동" and s[2] == 12 and (k == 3 and 28 or 25) or s[2], y, k == 3 and nm == "동쪽 동" and s[2] == 12 and 26 or 31) })
			table.insert(GOALS, { nm .. " " .. k .. "층 " .. s[1] .. " 방", ent, P(s[2] == 12 and 15 or 61, y, 8) })
			table.insert(GOALS, { nm .. " " .. k .. "층 " .. s[1] .. " 욕실", P(s[2] == 12 and 20 or 56, y, 22), P(s[2] == 12 and 5.5 or 70.5, y, 20) })
			if not (nm == "동쪽 동" and s[2] == 12) and not (nm == "서쪽 동" and s[2] == 12 and k == 3) then
				table.insert(GOALS, { nm .. " " .. k .. "층 " .. s[1] .. " 베란다", P(s[2], y, 50), P(s[2] == 12 and 28 or 48, y, 58.5) })
			end
		end
		if k > 1 then table.insert(GOALS, { nm .. " " .. k .. "층 집 사이 구멍", P(30, y, 33.5), P(46, y, 33.5), nil, 40 }) end
	end
	table.insert(GOALS, { nm .. " 현관→옥상", ent, P(54, rf, 40) })
end
table.insert(GOALS, { "서쪽 동 옥탑방", W(54, rf, 40), W(62, rf, 15) })
table.insert(GOALS, { "서쪽 동 남쪽 마당→1층 동쪽 집", V(-230, g, -1960), W(64, f1, 45), { -230, -215, -1981, -1970, 103, 111 } })
local bad = 0
for _, q in GOALS do
	local path = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
	local ok, e = pcall(function() path:ComputeAsync(q[2], q[3]) end)
	local s = ok and path.Status.Name or tostring(e)
	local via, good = "", s == "Success"
	if good and q[4] then
		local b, hit = q[4], false
		for _, wp in path:GetWaypoints() do local P = wp.Position; if P.X > b[1] and P.X < b[2] and P.Z > b[3] and P.Z < b[4] and P.Y > b[5] and P.Y < b[6] + 3 then hit = true; break end end
		if not hit then good = false; via = " (안 지남!)" end
	elseif good and q[5] then
		local L, w = 0, path:GetWaypoints()
		for i = 2, #w do L += (w[i].Position - w[i - 1].Position).Magnitude end
		if L > q[5] then good = false; via = string.format(" (돌아감 %.0f)", L) end
	end
	if not good then bad += 1; table.insert(out, q[1] .. ": " .. s .. via) end
end
table.insert(out, "길 실패 " .. bad .. " / " .. #GOALS)
return table.concat(out, "\n")
