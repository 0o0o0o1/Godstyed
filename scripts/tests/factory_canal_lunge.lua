-- 공장맵 운하 시험 (공장 place 편집 모드에서 execute_luau 로 실행, timeout 400).
-- 가짜 플레이어 1명으로 진짜 서버+클라이언트를 띄워, 운하 끝·모서리·벽에 창 돌진(piercing_lunge)을 쓰고 헤엄쳐 나와 본다.
-- old = 2026-12-24 에 고치기 전 모양(HoleFix 파트 없음, 경계벽 3칸 바깥), new = 지금 모양.
-- 정상: new 는 모두 최저 Y 가 -15 보다 위, 물 밖 나오기(exit)는 끝 Y 가 2 이상.
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local remote = Instance.new("RemoteEvent")
remote.Name = "TmpCanalProbe"
remote.Parent = RS
local server = Instance.new("Script")
server.Name = "TmpCanalServer"
server.Source = [==[
local STS = game:GetService("StudioTestService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpCanalProbe")
local log = {}
local function add(s) table.insert(log, s) end
local done
remote.OnServerEvent:Connect(function(p, kind, text)
	if kind == "cast" then
		local Skill = require(game.ServerScriptService.Services.Skill)
		local payload = Skill.fxPayload(p, "piercing_lunge")
		add(("   서버가 계산한 거리 %.1f"):format(payload and payload.distance or -1))
		RS.Remotes.SkillFx:FireAllClients("piercing_lunge", p.Character, payload)
	else
		add(tostring(text)) done = true
	end
end)
local TESTS = {
	{ "서쪽 끝 돌진", Vector3.new(-1215, -2, 520), Vector3.new(-1, 0, 0), "lunge" },
	{ "북쪽 끝 돌진", Vector3.new(-520, -2, 1215), Vector3.new(0, 0, 1), "lunge" },
	{ "동쪽 끝 돌진(다리 밑)", Vector3.new(20, -6, 500), Vector3.new(1, 0, 0), "lunge" },
	{ "갈림목 모서리 돌진", Vector3.new(-560, -2, 560), Vector3.new(-1, 0, 1).Unit, "lunge" },
	{ "옆벽 돌진", Vector3.new(-900, -2, 480), Vector3.new(0, 0, -1), "lunge" },
	{ "서쪽 물 밖 나오기", Vector3.new(-900, -2, 466), Vector3.new(0, 0, -1), "exit" },
	{ "북쪽 물 밖 나오기", Vector3.new(-572, -2, 1150), Vector3.new(-1, 0, 0), "exit" },
	{ "얕은 구역 물 밖 나오기", Vector3.new(-300, -2, 466), Vector3.new(0, 0, -1), "exit" },
	{ "다리 밑 깊은 곳에서 얕은 곳으로", Vector3.new(-700, -8, 490), Vector3.new(-1, 0, 0), "walk" },
}
task.spawn(function()
	local ok, err = pcall(function()
		local t0 = os.clock()
		local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
		repeat task.wait(0.5) until ready(Players:GetPlayers()[1]) or os.clock() - t0 > 90
		local p = Players:GetPlayers()[1]
		task.wait(12)
		local enemies = workspace:FindFirstChild("Enemies")
		for _, mode in { "new", "old" } do
			add("=== " .. mode)
			if mode == "old" then
				for _, d in workspace:GetDescendants() do if d:GetAttribute("HoleFix") == true then d:Destroy() end end
				local b = workspace.MapBoundary
				b.West.Position = Vector3.new(-1255, 130, 956.5) b.North.Position = Vector3.new(-262, 130, 1255) b.East.Position = Vector3.new(55, 130, 787.5)
			end
			for _, t in TESTS do
				if not ready(p) then
					p:LoadCharacterAsync() task.wait(4)
				end
				local h = p.Character.Humanoid
				h.MaxHealth = 1e6 h.Health = 1e6
				p.Character:SetAttribute("Stunned", nil)
				p:RequestStreamAroundAsync(t[2], 10)
				done = false
				remote:FireClient(p, t[1], t[2], t[3], t[4])
				local s = os.clock()
				repeat task.wait(0.1) until done or os.clock() - s > 15
				if not done then add(t[1] .. ": 응답 없음") end
			end
		end
	end)
	if not ok then add("오류 " .. tostring(err)) end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS
local client = Instance.new("LocalScript")
client.Name = "TmpCanalClient"
client.Source = [==[
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local remote = RS:WaitForChild("TmpCanalProbe", 60)
-- 게임 조작 모듈이 매 프레임 Move/Jump 를 덮어쓰므로 그 뒤(9999)에 넣는다
local move, jump = Vector3.zero, false
RunService:BindToRenderStep("TmpCanal", 9999, function()
	local c = Players.LocalPlayer.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	if h then h:Move(move, false) if jump then h.Jump = true end end
end)
remote.OnClientEvent:Connect(function(name, pos, dir, kind)
	move, jump = Vector3.zero, false
	local c = Players.LocalPlayer.Character
	local root, h = c:WaitForChild("HumanoidRootPart"), c:WaitForChild("Humanoid")
	local cf = CFrame.lookAt(pos, pos + dir)
	for _ = 1, 20 do root.CFrame = cf root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
	task.wait(1.2)
	root.CFrame = CFrame.lookAt(root.Position, root.Position + dir)
	task.wait(0.3)
	local from, minY, state = root.Position, root.Position.Y, h:GetState().Name
	local t0 = os.clock()
	local limit = 2.5
	if kind == "lunge" then remote:FireServer("cast") else limit = 7 end
	local firstOut
	while os.clock() - t0 < limit and root.Parent do
		if kind ~= "lunge" then
			move, jump = dir, kind == "exit"
		end
		minY = math.min(minY, root.Position.Y)
		if not firstOut and root.Position.Y > 2.5 and kind == "exit" and h.FloorMaterial ~= Enum.Material.Air then firstOut = os.clock() - t0 break end
		RunService.PreSimulation:Wait()
	end
	move, jump = Vector3.zero, false
	local e = root.Parent and root.Position or Vector3.zero
	remote:FireServer("end", ("%s: (%.0f,%.1f,%.0f) %s → (%.0f,%.1f,%.0f) 간 거리 %.1f 최저Y %.1f%s"):format(name, from.X, from.Y, from.Z, state, e.X, e.Y, e.Z, ((e - from) * Vector3.new(1, 0, 1)).Magnitude, minY, kind == "exit" and (firstOut and (" 나옴 %.1f초"):format(firstOut) or " 못 나옴") or ""))
end)
]==]
client.Parent = SPS
local ok, result = pcall(function()
	return STS:ExecuteMultiplayerTestAsync(1, "canal")
end)
server:Destroy()
client:Destroy()
remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
