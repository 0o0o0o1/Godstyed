-- 무기를 들고 서기·걷기·달리기·걷기·점프·걷기·서기를 두 명으로 재는 시험 (마을 place, Studio 편집 모드에서 execute_luau 로 실행, timeout 300).
-- 걷는 사람 화면과 보는 사람 화면에서 각각: 무기 축이 위(세움)에서 몇 도 기울었는지, 몸 기준 방향, 재생 중인 동작(ID 끝 4자리·우선순위·무게)을 글로 돌려준다.
-- 정상: 같은 단계에서 두 화면의 무기 방향 차이가 5도 안쪽 (2026-12-24 사용자: "상대가 걸을 때 배틀액스를 세워서 들고 다니는 것처럼 보여, 나는 괜찮은데")
-- WEAPONS 를 바꾸면 다른 무기도 잰다. 가방은 건드리지 않음 (WeaponHolder.attach 로 손에만 붙임)
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local remote = Instance.new("RemoteEvent") remote.Name = "TmpWalkProbe" remote.Parent = RS

local server = Instance.new("Script") server.Name = "TmpWalkServer"
server.Source = [==[
local WEAPONS = { { "battle_axe", "Rare" }, { "nail_bat", "Common" }, { "cinderbrand", "Common" }, { "karambit", "Common" }, { "stone_spear", "Common" }, { "battle_axe", "Legendary" } }
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpWalkProbe")
local log = {}
local function add(s) table.insert(log, s) end
local role = {}
local got = {}
remote.OnServerEvent:Connect(function(p, label, dir, text) got[role[p] or p.Name] = { dir = dir, text = text } end)
local function ready(p) local c = p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return c and h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") ~= nil end
task.spawn(function()
	local ok, err = pcall(function()
		local t0 = os.clock()
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 90
		local list = Players:GetPlayers() add(("플레이어 %d명, %.0f초"):format(#list, os.clock() - t0))
		if #list < 2 then return end
		task.wait(10)
		local a, b = list[1], list[2] role[a] = "본인" role[b] = "상대"
		local WH = require(game.ServerScriptService.Services.Combat.WeaponHolder)
		local defs = {} for _, d in require(RS.Shared.Data.Weapons.MeleeWeapons) do if type(d) == "table" and d.id then defs[d.id] = d end end
		-- 넓고 빈 바닥 (하늘 위 판)
		local pad = Instance.new("Part") pad.Anchored = true pad.Size = Vector3.new(400, 2, 400) pad.CFrame = CFrame.new(2460, 1200, -2532) pad.Parent = workspace
		task.wait(1)
		for _, w in WEAPONS do
			local def = defs[w[1]]
			if not def then add("무기 없음 " .. w[1]) continue end
			a.Character:PivotTo(CFrame.new(2460, 1205, -2532)) b.Character:PivotTo(CFrame.new(2475, 1205, -2532))
			WH.attach(a.Character, def, w[2])
			add("== " .. w[1] .. " " .. w[2] .. " (" .. tostring(def.weaponType) .. ")")
			task.wait(2.5)
			for _, s in { { "서기", 0, 1 }, { "걷기", 1, 1.6 }, { "달리기", 1, 1.6, "sprint" }, { "달린 뒤 걷기", -1, 1.6, "stop" }, { "점프", -1, 0.25, "jump" }, { "착지 뒤 걷기", -1, 1.6 }, { "다시 서기", 0, 1.2 } } do
				remote:FireClient(a, "move", Vector3.new(0, 0, s[2]), s[4])
				task.wait(s[3])
				got = {}
				remote:FireAllClients("probe", a, s[1], if s[4] == "jump" then 6 else 20)
				task.wait(0.8)
				local x, y = got["본인"], got["상대"]
				if x and y and x.dir and y.dir then
					local diff = math.deg(x.dir.Unit:Angle(y.dir.Unit))
					add(("%s %s: 차이 %.0f도 (본인 기울기 %.0f, 상대 %.0f)\n    본인 %s\n    상대 %s"):format(diff <= 5 and "O" or "X", s[1], diff, math.deg(x.dir.Unit:Angle(Vector3.yAxis)), math.deg(y.dir.Unit:Angle(Vector3.yAxis)), x.text, y.text))
				else add("X " .. s[1] .. " 못 잼 " .. tostring(x and x.text) .. " / " .. tostring(y and y.text)) end
			end
			remote:FireClient(a, "move", Vector3.zero)
		end
	end)
	if not ok then add("오류 " .. tostring(err)) end
	task.wait(1)
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS

local client = Instance.new("LocalScript") client.Name = "TmpWalkClient"
client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpWalkProbe")
local move = Vector3.zero
RunService:BindToRenderStep("TmpMove", 9999, function() local c = Players.LocalPlayer.Character local h = c and c:FindFirstChildOfClass("Humanoid") if h and move ~= Vector3.zero then h:Move(move, false) end end)
remote.OnClientEvent:Connect(function(kind, x, label, frames)
	if kind == "move" then
		move = x
		if label == "sprint" then RS.Remotes.MovementAction:FireServer("Sprint", true) elseif label == "stop" then RS.Remotes.MovementAction:FireServer("Sprint", false)
		elseif label == "jump" then Players.LocalPlayer.Character.Humanoid.Jump = true end
		return
	end
	local c = x.Character local hold = c and c:FindFirstChild("HeldWeapon") local handle = hold and hold:FindFirstChild("Handle")
	if not handle then remote:FireServer(label, nil, "무기 안 보임") return end
	local root, sum, n = c.HumanoidRootPart, Vector3.zero, 0
	for _ = 1, frames do
		local d = root.CFrame:VectorToObjectSpace(handle.CFrame.UpVector) sum += d n += 1
		task.wait()
	end
	local L = {}
	for _, t in c.Humanoid.Animator:GetPlayingAnimationTracks() do
		local id = t.Animation and t.Animation.AnimationId:match("(%d+)$") or "?"
		table.insert(L, ("%s:%s %.2f"):format(id:sub(-4), t.Priority.Name, t.WeightCurrent))
	end
	table.sort(L)
	remote:FireServer(label, sum / n, ("속도 %.0f | %s"):format(root.AssemblyLinearVelocity.Magnitude, table.concat(L, " / ")))
end)
]==]
client.Parent = SPS

local ok, result = pcall(function() return STS:ExecuteMultiplayerTestAsync(2, "heavywalk") end)
server:Destroy() client:Destroy() remote:Destroy()
return tostring(ok) .. "\n" .. tostring(result)
