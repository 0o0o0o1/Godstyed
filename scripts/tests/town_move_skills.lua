-- 이동 스킬 시험 (마을 place 편집 모드에서 execute_luau 로 실행, timeout 600).
-- 가짜 플레이어 1명으로 진짜 서버+클라이언트를 띄우고, 하늘에 시험장(물길·계단·경사·벽·턱·낭떠러지)을 임시로 만들어
-- 돌진 스킬 셋과 Q 대시를 써 본다. 정상: "남은 힘" 이 모두 없음, 물길 열린 끝·맵 밖 끝에서 안 떨어짐, 벽을 안 뚫음.
-- 마지막에 Raid 서비스의 추락 구조 코드(updateFallRescue)를 떼어 와 같은 플레이어로 떨어뜨려 본다 (마을에서는 Raid 가 안 돌아서).
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local raid = SSS.Services.Raid.Source
local a = raid:find("local FALL_DEPTH = 60", 1, true)
local b = raid:find("\nlocal function sendToTown", 1, true)
local rescue = raid:sub(a, b)
local remote = Instance.new("RemoteEvent")
remote.Name = "TmpMoveProbe"
remote.Parent = RS
local server = Instance.new("Script")
server.Name = "TmpMoveServer"
server.Source = [==[
local STS = game:GetService("StudioTestService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local GameClock = require(RS.Shared.Util.GameClock)
local pendingDeath, leaving, ARRIVAL_HEIGHT = {}, {}, 5
]==] .. rescue .. [==[
local remote = RS:WaitForChild("TmpMoveProbe")
local log = {}
local function add(s) table.insert(log, s) end
local errs = {}
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError and #errs < 15 and not (m:find("TexturePack") or m:find("MaterialService") or m:find("permission")) then table.insert(errs, "S " .. m:sub(1, 200)) end end)
local O = Vector3.new(6000, 400, 6000)
local arena = Instance.new("Model") arena.Name = "TmpArena" arena.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local function part(x0, x1, y0, y1, z0, z1, cls)
	local p = Instance.new(cls or "Part") p.Anchored = true p.TopSurface = Enum.SurfaceType.Smooth
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0) p.Position = O + Vector3.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) p.Parent = arena return p
end
part(-150, 150, -24, -20, -34, 34) part(-150, 150, -24, 2, 30, 34) part(-150, 150, -24, 2, -34, -30) part(-154, -150, -24, 2, -34, 34)
part(-150, 0, -4, 0, 170, 230) for i = 1, 10 do part((i - 1) * 2.5, 25, (i - 1) * 1.5, i * 1.5, 170, 230) end part(25, 60, 11, 15, 170, 230) part(60, 62, 11, 40, 170, 230)
part(-150, 80, -4, 0, 270, 330) do local w = part(0, 40, 0, 23, 270, 330, "WedgePart") w.Size = Vector3.new(60, 23, 40) w.CFrame = CFrame.new(O + Vector3.new(20, 11.5, 300)) * CFrame.Angles(0, math.rad(90), 0) end
part(-150, 0, -4, 0, 370, 430) part(0, 150, -19, -15, 370, 430)
part(-150, 0, -4, 0, 470, 530)
part(-150, 0, -4, 0, 570, 630) part(0, 1, -4, 20, 570, 630)
arena.Parent = workspace
workspace.Terrain:FillBlock(CFrame.new(O + Vector3.new(0, -10, 0)), Vector3.new(300, 20, 60), Enum.Material.Water)
local MODS = {}
for _, m in game.ServerScriptService.Services.Skill.Weapons:GetChildren() do local ok, r = pcall(require, m) if ok and type(r) == "table" and r.kinds then table.insert(MODS, r) end end
local Skills = require(RS.Shared.Data.Skills)
local done, result
remote.OnServerEvent:Connect(function(p, kind, v)
	if kind == "cast" then
		local sk = Skills[v]
		local root = p.Character.HumanoidRootPart
		local look = root.CFrame.LookVector
		for _, m in MODS do if m.kinds[sk.kind] then
			local ok, payload, apply = pcall(m.kinds[sk.kind], p, p.Character, root, Vector3.new(look.X, 0, look.Z).Unit, sk)
			if not ok then add("   서버 오류 " .. tostring(payload)) return end
			add(("   %s 서버 거리 %.1f"):format(v, payload.distance or -1))
			RS.Remotes.SkillFx:FireAllClients(v, p.Character, payload)
			task.spawn(function() local ok2, e2 = pcall(apply, 10) if not ok2 then add("   판정 오류 " .. tostring(e2)) end end)
			return
		end end
	elseif kind == "err" then if #errs < 15 then table.insert(errs, "C " .. tostring(v)) end
	else result = v done = true end
end)
local X = Vector3.new(1, 0, 0)
local TESTS = {
	{ "물길 가운데", Vector3.new(-60, -2, 0), X }, { "물길 막힌 끝", Vector3.new(-135, -2, 0), -X }, { "물길 열린 끝", Vector3.new(125, -2, 0), X }, { "물길 옆벽에 붙어", Vector3.new(-60, -2, 28.4), Vector3.zAxis },
	{ "평지", Vector3.new(-100, 3, 200), X }, { "계단 오르기", Vector3.new(-8, 3, 200), X }, { "경사 오르기", Vector3.new(-8, 3, 300), X },
	{ "턱 아래로", Vector3.new(-10, 3, 400), X }, { "맵 밖 끝", Vector3.new(-15, 3, 500), X }, { "벽 10칸 앞", Vector3.new(-10, 3, 600), X }, { "벽에 붙어", Vector3.new(-1.1, 3, 600), X },
}
task.spawn(function()
	local ok, err = pcall(function()
		local t0 = os.clock()
		local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
		repeat task.wait(0.5) until ready(Players:GetPlayers()[1]) or os.clock() - t0 > 90
		local p = Players:GetPlayers()[1]
		task.wait(14)
		add("부팅 뒤 오류 " .. #errs)
		for _, skill in { "piercing_lunge", "flash_slash", "shoulder_charge", "Q" } do
			add("=== " .. skill)
			for _, t in TESTS do
				if not ready(p) then add("   (죽어서 다시 부름)") p:LoadCharacterAsync() task.wait(4) end
				local h = p.Character.Humanoid h.MaxHealth = 1e6 h.Health = 1e6
				p:RequestStreamAroundAsync(O + t[2], 5)
				done = false
				remote:FireClient(p, "move", t[1], O, O + t[2], t[3], skill)
				local s = os.clock() repeat task.wait(0.05) until done or os.clock() - s > 12
				add(done and result or (t[1] .. ": 응답 없음"))
			end
		end
		add("=== 추락 구조")
		local run = true
		task.spawn(function() while run do task.wait(0.2) local o, e = pcall(updateFallRescue) if not o then add("구조 오류 " .. tostring(e)) run = false end end end)
		for _, how in { "걸어서", "빠르게 밀려" } do
			if not ready(p) then p:LoadCharacterAsync() task.wait(4) end
			done = false
			remote:FireClient(p, "fall", how, O, O + Vector3.new(-20, 3, 500), X, how)
			local s = os.clock() repeat task.wait(0.05) until done or os.clock() - s > 15
			add(done and result or (how .. ": 응답 없음")) 
		end
		run = false
	end)
	if not ok then add("오류 " .. tostring(err)) end
	add("--- 오류 기록 " .. #errs) for _, e in errs do add(e) end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS
local client = Instance.new("LocalScript")
client.Name = "TmpMoveClient"
client.Source = [==[
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local remote = RS:WaitForChild("TmpMoveProbe", 60)
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then remote:FireServer("err", m:sub(1, 220)) end end)
local move = Vector3.zero
RunService:BindToRenderStep("TmpMove", 9999, function() local c = Players.LocalPlayer.Character local h = c and c:FindFirstChildOfClass("Humanoid") if h and move then h:Move(move, false) end end)
remote.OnClientEvent:Connect(function(mode, name, O, pos, dir, skill)
	local c = Players.LocalPlayer.Character
	local root, h = c:WaitForChild("HumanoidRootPart"), c:WaitForChild("Humanoid")
	move = Vector3.zero
	local cf = CFrame.lookAt(pos, pos + dir)
	for _ = 1, 20 do root.CFrame = cf root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
	task.wait(0.7)
	root.CFrame = CFrame.lookAt(root.Position, root.Position + dir)
	task.wait(0.25)
	local from, minY, maxY, maxD = root.Position, 1e9, -1e9, 0
	if mode == "fall" then
		if skill == "걸어서" then move = dir else move = Vector3.zero local s = os.clock() while os.clock() - s < 0.35 do root.AssemblyLinearVelocity = dir * 150 + Vector3.new(0, 20, 0) RunService.Heartbeat:Wait() end end -- 땅 마찰에 멈추지 않게 0.35초 동안 계속 민다
		local t0, back = os.clock(), nil
		while os.clock() - t0 < 9 and root.Parent do
			minY = math.min(minY, root.Position.Y - O.Y)
			if root.Position.X - O.X > 1 and move ~= Vector3.zero then move = Vector3.zero end
			if minY < -50 and root.Position.Y - O.Y > -5 and not back then back = os.clock() - t0 end
			if back and os.clock() - t0 > back + 2 then break end
			RunService.Heartbeat:Wait()
		end
		remote:FireServer("end", ("%s 떨어짐: 최저 %.0f, 돌아온 때 %s, 지금 (%.0f,%.1f) 살아 있음 %s 속도 %.0f"):format(name, minY, back and ("%.1f초"):format(back) or "안 돌아옴", root.Position.X - O.X, root.Position.Y - O.Y, tostring(h.Health > 0), root.AssemblyLinearVelocity.Magnitude))
		return
	end
	if skill == "Q" then
		task.wait(1)
		require(Players.LocalPlayer.PlayerScripts.Controllers.MovementController).dash()
	else
		remote:FireServer("cast", skill)
	end
	local t0 = os.clock()
	while os.clock() - t0 < 1.8 and root.Parent do
		minY, maxY = math.min(minY, root.Position.Y - O.Y), math.max(maxY, root.Position.Y - O.Y)
		maxD = math.max(maxD, (root.Position - from):Dot(dir))
		RunService.Heartbeat:Wait()
	end
	local left = {}
	for _, d in root.Parent and root:GetDescendants() or {} do if d:IsA("LinearVelocity") then table.insert(left, d.Parent.Name) end end
	local e = root.Parent and root.Position or Vector3.zero
	remote:FireServer("end", ("%s: 앞으로 %.1f (최대 %.1f) 높이 %.1f→%.1f [%.1f~%.1f] 남은 힘 %s"):format(name, (e - from):Dot(dir), maxD, from.Y - O.Y, e.Y - O.Y, minY, maxY, #left > 0 and table.concat(left, ",") or "없음"))
end)
]==]
client.Parent = SPS
local ok, result = pcall(function()
	return STS:ExecuteMultiplayerTestAsync(1, "move")
end)
server:Destroy()
client:Destroy()
remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
