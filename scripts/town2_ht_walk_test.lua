-- HT 탑 둘레 걷기 시험 (플레이 중 Client 에서 이 글을 execute_luau 에 붙여 실행, 40초쯤 기다린 뒤). 길찾기로 길을 얻고 캐릭터가 실제로 걸어 도착하는지 본다.
-- _G.HTW = {speed=30, only="이름 일부"} 는 없어도 됨. 결과 한 줄 = 길 하나.
local V = Vector3.new
local P = game.Players.LocalPlayer
local ch = P.Character or P.CharacterAdded:Wait()
local h, r = ch:WaitForChild("Humanoid"), ch:WaitForChild("HumanoidRootPart")
local PS = game:GetService("PathfindingService")
local opt = _G.HTW or {}
local R = {
	{ "1 주차장(처음 걸린 길)", V(-60, 4, -1085), V(-230, 4, -930) },
	{ "2 주차장 거꾸로", V(-230, 4, -930), V(-60, 4, -1085) },
	{ "3 탑 안 -> 주차장", V(-150, 4, -1020), V(-230, 4, -930) },
	{ "4 주차장 -> 탑 안", V(-230, 4, -930), V(-150, 4, -1020) },
	{ "5 북문 -> 탑 안", V(-127, 4, -960), V(-150, 4, -1020) },
	{ "6 탑 안 -> 남쪽 길", V(-150, 4, -1020), V(-120, 4, -1085) },
	{ "7 탑 안 북동 -> 바깥 동", V(-84, 4, -1020), V(-60, 4, -990) },
	{ "7b 탑 안 북동 -> 남쪽 길", V(-84, 4, -1020), V(-90, 4, -1085) },
	{ "8 바깥 동 -> 북", V(-60, 4, -1070), V(-90, 4, -960) },
	{ "9 서쪽 더미 -> 남", V(-215, 4, -985), V(-190, 4, -1075) },
	{ "10 세일 천막", V(-60, 4, -930), V(-150, 4, -900) },
	{ "11 탑 안 가로질러", V(-165, 4, -1035), V(-100, 4, -1035) },
}
local ws0 = h.WalkSpeed
local out = { "속도 " .. (opt.speed or 30) .. " 원래 " .. ws0 }
for _, q in R do
	if not opt.only or q[1]:find(opt.only, 1, true) then
		pcall(function() P:RequestStreamAroundAsync(q[2], 4) end)
		ch:PivotTo(CFrame.new(q[2]))
		task.wait(1)
		h.WalkSpeed = opt.speed or 30
		local p = PS:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = true })
		p:ComputeAsync(r.Position, q[3])
		local t0, stuck = os.clock(), nil
		if p.Status == Enum.PathStatus.Success then
			for _, w in p:GetWaypoints() do
				if w.Action == Enum.PathWaypointAction.Jump then h.Jump = true end
				h:MoveTo(w.Position)
				local t1 = os.clock()
				local function flat() return (V(r.Position.X, 0, r.Position.Z) - V(w.Position.X, 0, w.Position.Z)).Magnitude end
				repeat task.wait() until flat() < 2.2 or os.clock() - t1 > 2.5
				if flat() >= 2.2 then stuck = w.Position; break end
			end
		end
		local d = (V(r.Position.X, 0, r.Position.Z) - V(q[3].X, 0, q[3].Z)).Magnitude
		local s = ("%s: %s 남은거리 %.0f %.0f초"):format(q[1], p.Status ~= Enum.PathStatus.Success and p.Status.Name or (d < 6 and "Reached" or "못 감"), d, os.clock() - t0)
		if stuck then
			s ..= (" 걸린 곳 %.0f,%.1f,%.0f 다음점 %.0f,%.1f,%.0f"):format(r.Position.X, r.Position.Y, r.Position.Z, stuck.X, stuck.Y, stuck.Z)
			local rp = RaycastParams.new(); rp.FilterDescendantsInstances = { ch }; rp.RespectCanCollide = true
			local dir = V(stuck.X - r.Position.X, 0, stuck.Z - r.Position.Z).Unit
			for _, y in { -2.4, -1, 1 } do
				local hit = workspace:Raycast(r.Position + V(0, y, 0), dir * 6, rp)
				if hit then s ..= (" [%+.1f %s %.1f]"):format(y, hit.Instance.Name, hit.Distance) end
			end
		end
		table.insert(out, s)
	end
end
-- 벽 모서리로 곧장 밀기 (길찾기 없이 3초, 걷기 + 점프)
if not opt.only then
	for _, q in { { "NW안", V(-172, 4, -991), V(-190, 4, -973) }, { "NW밖", V(-190, 4, -973), V(-172, 4, -991) }, { "NW북", V(-175, 4, -976), V(-175, 4, -1000) },
		{ "NW북안", V(-175, 4, -992), V(-175, 4, -970) }, { "NE안", V(-82, 4, -991), V(-64, 4, -973) }, { "NE밖", V(-66, 4, -975), V(-84, 4, -993) },
		{ "SE안", V(-82, 4, -1041), V(-64, 4, -1059) }, { "SE밖", V(-66, 4, -1057), V(-84, 4, -1039) }, { "SW안", V(-172, 4, -1041), V(-190, 4, -1059) }, { "SW밖", V(-187, 4, -1057), V(-169, 4, -1039) } } do
		ch:PivotTo(CFrame.new(q[2])); task.wait(.6); h.WalkSpeed = 30
		local function inside() local p = r.Position; return p.X > -178.3 and p.X < -76.3 and p.Z > -1047.2 and p.Z < -985.2 end
		local a, t1 = inside(), os.clock()
		while os.clock() - t1 < 3 do h:MoveTo(q[3]); if os.clock() - t1 > 1.2 then h.Jump = true end; task.wait(.1) end
		table.insert(out, ("밀기 %s %s (%.1f,%.1f,%.1f)"):format(q[1], a == inside() and "막힘" or "뚫림!", r.Position.X, r.Position.Y, r.Position.Z))
	end
end
h.WalkSpeed = ws0
return table.concat(out, "\n")
