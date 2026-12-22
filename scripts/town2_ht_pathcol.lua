-- HT 탑 1층 벽(HT_gwall) 모서리 네 곳의 길찾기 구멍 막기 (2026-12-23)
-- 원인: HT_gwall 은 실제로는 막혀 있는데(PreciseConvexDecomposition) 길찾기 지도에서는 모서리 네 곳이 뚫린 것으로 나옴
--       → 길이 벽을 통과하게 나와 캐릭터·몬스터가 벽에 걸림.
-- 고침: 벽 두께 안쪽(0.1 들어간 자리)에 투명 충돌 상자 8개. HT_gwall 은 안 건드림.
-- 실행(Edit): _G.HTP = "place" 놓기 / "undo" 지우기 / "test" 검사만. place·undo 뒤에도 검사 결과를 돌려준다.
--   검사 = 벽 안팎을 잇는 짧은 길 50개 × 몸 반지름 2·2.5·3 중 벽을 뚫고 지나가는 길 수 (고치기 전 27/50, 고친 뒤 0).
local V = Vector3.new
local NAME = "Town2_HT_PathCol"
local mode = _G.HTP or "test"
local g = workspace.Town2_Buildings["HT 탑"].HT_gwall
if mode == "place" or mode == "undo" then
	local old = workspace:FindFirstChild(NAME)
	if old then old:Destroy() end
end
if mode == "place" then
	local f = Instance.new("Folder")
	f.Name = NAME
	f:SetAttribute("Why", "HT_gwall corner pathfinding leak fix, delete this folder to undo")
	local X0, X1, Z0, Z1 = -179.32, -75.32, -1048.16, -984.16 -- 벽 바깥 면 (두께 2)
	local function box(name, xa, xb, za, zb)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored, p.CanCollide, p.CanTouch, p.CastShadow, p.Transparency = true, true, false, false, 1
		p.Size = V(math.abs(xb - xa), 19.5, math.abs(zb - za))
		p.CFrame = CFrame.new((xa + xb) / 2, 10.25, (za + zb) / 2)
		p.Parent = f
	end
	for _, c in { { "SW", X0, Z0, 1, 1 }, { "NW", X0, Z1, 1, -1 }, { "SE", X1, Z0, -1, 1 }, { "NE", X1, Z1, -1, -1 } } do
		local n, x, z, sx, sz = c[1], c[2], c[3], c[4], c[5]
		box("Col_" .. n .. "_X", x + sx * 0.1, x + sx * 1.9, z + sz * 0.1, z + sz * 8.1) -- 동·서 벽 쪽
		box("Col_" .. n .. "_Z", x + sx * 0.1, x + sx * 8.1, z + sz * 0.1, z + sz * 1.9) -- 남·북 벽 쪽
	end
	f.Parent = workspace
end
if mode ~= "test" then
	game:GetService("ChangeHistoryService"):SetWaypoint("HT path col " .. mode)
	task.wait(6) -- 길찾기 지도가 다시 만들어질 때까지
end
local PS = game:GetService("PathfindingService")
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { g }
rp.RespectCanCollide = true
local pairs_ = {}
for x = -172, -82, 6 do table.insert(pairs_, { V(x, 2, -991), V(x, 2, -978) }); table.insert(pairs_, { V(x, 2, -1041), V(x, 2, -1055) }) end
for z = -1042, -990, 6 do table.insert(pairs_, { V(-172, 2, z), V(-186, 2, z) }); table.insert(pairs_, { V(-82, 2, z), V(-69, 2, z) }) end
local out = { mode .. " 상자 " .. (workspace:FindFirstChild(NAME) and #workspace[NAME]:GetChildren() or 0) }
for _, rad in { 2, 2.5, 3 } do
	local leak, none, first = 0, 0, ""
	for _, q in pairs_ do
		local p = PS:CreatePath({ AgentRadius = rad, AgentHeight = 5, AgentCanJump = true })
		p:ComputeAsync(q[1], q[2])
		if p.Status ~= Enum.PathStatus.Success then none += 1 end
		local w = p:GetWaypoints()
		for i = 2, #w do
			local a, b = w[i - 1].Position + V(0, 2.5, 0), w[i].Position + V(0, 2.5, 0)
			local hit = workspace:Raycast(a, b - a, rp)
			if hit then leak += 1; first ..= (" (%.0f,%.0f)"):format(hit.Position.X, hit.Position.Z); break end
		end
	end
	table.insert(out, ("반지름 %.1f: 벽 통과 %d / %d, 길 없음 %d%s"):format(rad, leak, #pairs_, none, first:sub(1, 160)))
end
return table.concat(out, "\n")
