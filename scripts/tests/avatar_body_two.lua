-- 네모 몸(Services.AvatarBody)이 상대 화면에도 똑같이 보이는지 두 명으로 재는 시험 (2026-12-26).
-- 마을 place, Studio 편집 모드에서 execute_luau 로 실행 (timeout 300, 약 90초. 둘째 창이 부드러워질 때까지 기다림). 임시 스크립트는 끝나면 지운다.
-- 두 사람에게 실제 유저의 모습(장식 많은 사람, 입체 머리카락)을 입혀 태어나게 하고, 경우마다 두 화면에서 두 사람을 다 본다:
--   태어남 / 방어구 입음(가방 신호로 진짜 장착) / 죽고 되살아남(입은 채) / 벗음 / 상대가 걷고 달릴 때 발 묻힘
-- 정상: 모든 줄이 "네모 O 옷 O", 방어구 어긋남 0.00, 발 묻힘 0.05 아래
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")

local remote = Instance.new("RemoteEvent")
remote.Name = "TmpBodyProbe"
remote.Parent = RS

local server = Instance.new("Script")
server.Name = "TmpBodyServer"
server.Source = [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpBodyProbe")
local log, t0 = {}, os.clock()
local function add(s) table.insert(log, s) end
local smooth, answers = {}, 0
remote.OnServerEvent:Connect(function(p, text)
	if text == "smooth" then smooth[p] = true return end
	answers += 1
	add("[" .. p.Name .. " 화면] " .. tostring(text))
end)
local function waitFor(seconds, check) -- 될 때까지 (시간이 다 되면 적어 둠)
	local t = os.clock()
	while not check() do
		if os.clock() - t > seconds then add("※ 시간 초과") return end
		task.wait(.1)
	end
end
local function watch(p)
	p.CharacterAdded:Connect(function(c)
		add(("%.1f초 %s 태어남 윗몸 %s"):format(os.clock() - t0, p.Name, tostring(c:FindFirstChild("UpperTorso") and c.UpperTorso.Size)))
	end)
end
Players.PlayerAdded:Connect(watch)
for _, p in Players:GetPlayers() do watch(p) end
local function ready(p)
	local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
	return h and h.Health > 0 and p.Character:FindFirstChild("HumanoidRootPart") ~= nil
end
task.spawn(function()
	local ok, err = pcall(function()
		repeat task.wait(0.25) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 90
		local list = Players:GetPlayers()
		if #list < 2 then add("플레이어 부족") return end
		waitFor(60, function() return smooth[list[1]] and smooth[list[2]] end) -- 두 창이 다 불러와 부드러워질 때까지
		add(("%.1f초 준비됨"):format(os.clock() - t0))
		local S = game.ServerScriptService.Services
		local Body, Inventory, Logic, Holder = require(S.AvatarBody), require(S.Inventory), require(S.Inventory.InventoryLogic), require(S.Combat.WeaponHolder)
		local def = require(RS.Shared.Data.ItemDatabase).get("frostwing_rapier")
		local floor = Instance.new("Part")
		floor.Anchored, floor.Size, floor.CFrame = true, Vector3.new(400, 4, 1200), CFrame.new(3000, 1498, 3000)
		floor.Name, floor.Parent = "TmpFootFloor", workspace
		local function place()
			for i, p in list do p.Character:PivotTo(CFrame.new(3000 + i * 6, 1503.3, 3000)) end
		end
		local function look(label)
			place() task.wait(1.5)
			add("== " .. label)
			local want = answers + 4
			for _, p in list do remote:FireClient(p, "look") end
			waitFor(8, function() return answers >= want end)
		end
		for i, id in { 2032622, 4000000000 } do
			Body.spawn(list[i], Players:GetHumanoidDescriptionFromUserIdAsync(id))
		end
		look("실제 유저 모습으로 태어남")
		local made = {}
		for i, p in list do
			local state = Inventory.getState(p)
			local armor = Logic.newWeapon(({ "scrap_plate_vest", "riot_vest" })[i])
			armor.level = 1
			made[p] = armor.uid
			local worn = state.equipment.Armor
			if worn and not state.weapons[worn] then state.equipment.Armor = nil end
			add("가방에 넣기 " .. tostring(Logic.addWeapon(state, armor, true)))
			for slot, stack in state.bag do if stack.uid == armor.uid then remote:FireClient(p, "equip", slot) end end
		end
		waitFor(8, function() return Inventory.getState(list[1]).equipment.Armor == made[list[1]] and Inventory.getState(list[2]).equipment.Armor == made[list[2]] end)
		look("방어구 입음")
		for _, p in list do p.Character.Humanoid.Health = 0 end
		task.wait(5)
		look("죽고 되살아남 (입은 채)")
		for _, p in list do remote:FireClient(p, "unequip") end
		waitFor(8, function() return not Inventory.getState(list[1]).equipment.Armor and not Inventory.getState(list[2]).equipment.Armor end)
		look("벗음")
		for p, uid in made do
			local state = Inventory.getState(p)
			for slot, stack in state.bag do if stack.uid == uid then state.bag[slot] = nil end end
			state.weapons[uid] = nil
		end
		local a, b = list[1], list[2]
		Holder.attach(a.Character, { id = "frostwing_rapier", weaponType = def.weaponType, impactType = "Blade", modelName = def.modelName }, "Legendary")
		for _, mode in { "서기", "걷기", "달리기" } do
			place() task.wait(1)
			remote:FireClient(a, "move", mode)
			task.wait(1.2)
			local want = answers + 1
			remote:FireClient(b, "feet", mode, a)
			waitFor(8, function() return answers >= want end)
		end
		remote:FireClient(a, "move", "서기")
	end)
	if not ok then add("오류 " .. tostring(err)) end
	for _, e in game:GetService("LogService"):GetLogHistory() do if e.message:find("%[AvatarBody%]") or e.message:find("로드 실패") then add(e.message) end end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS

local client = Instance.new("LocalScript")
client.Name = "TmpBodyClient"
client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpBodyProbe", 60)
local me, dir = Players.LocalPlayer, Vector3.zero
RunService:BindToRenderStep("TmpMove", Enum.RenderPriority.Input.Value + 5, function()
	local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	if h and dir.Magnitude > 0 then h:Move(dir) end
end)
local function describe(p)
	local c = p.Character
	if not c then return p.Name .. ": 몸 없음" end
	local square = (c.UpperTorso.Size - Vector3.new(1.943, 1.698, 1.004)).Magnitude < .02 and math.abs(c.LeftUpperLeg.Size.Y - 1.363) < .01 and math.abs(c.LeftFoot.Size.Y - .312) < .01
	local shirt, pants, n = c:FindFirstChildOfClass("Shirt"), c:FindFirstChildOfClass("Pants"), 0
	for _, x in c:GetChildren() do if x:IsA("Clothing") or x:IsA("ShirtGraphic") then n += 1 end end
	local dressed = n == 2 and shirt and pants and shirt.ShirtTemplate:find("133026332792587") and pants.PantsTemplate:find("134545761029324")
	local CP = game:GetService("ContentProvider")
	local acc = {}
	for _, x in c:GetChildren() do if x:IsA("Accessory") then table.insert(acc, x.AccessoryType.Name) end end
	table.sort(acc)
	local armor, off, count = c:FindFirstChild("ArmorVisual"), 0, 0
	if armor then for _, x in armor:GetChildren() do
		local w = x:FindFirstChildOfClass("Weld")
		if w and w.Part0 and w.Part0:IsDescendantOf(c) then count += 1 off = math.max(off, ((w.Part0.CFrame * w.C0).Position - x.Position).Magnitude) end
	end end
	return ("%s: 네모 %s 옷 %s (그림 받기 %s/%s) 머리 %s 장식 [%s] 방어구 %s"):format(p.Name, square and "O" or "X " .. tostring(c.UpperTorso.Size), dressed and "O" or "X",
		shirt and CP:GetAssetFetchStatus(shirt.ShirtTemplate).Name or "-", pants and CP:GetAssetFetchStatus(pants.PantsTemplate).Name or "-",
		c.Head.MeshId:match("%d+") or "-", table.concat(acc, ","), armor and ("%d조각 어긋남 %.2f"):format(count, off) or "없음")
end
task.spawn(function() -- 1초에 25장 넘게 그리는 상태가 3초 이어지면 준비됨
	local good, t0 = 0, os.clock()
	while good < 3 and os.clock() - t0 < 60 do
		local n, t = 0, os.clock()
		repeat RunService.Heartbeat:Wait() n += 1 until os.clock() - t > 1
		good = if n > 25 then good + 1 else 0
	end
	remote:FireServer("smooth")
end)
remote.OnClientEvent:Connect(function(what, x, target)
	if what == "look" then
		for _, p in Players:GetPlayers() do
			local ok, text = pcall(describe, p)
			remote:FireServer(text)
		end
	elseif what == "equip" then RS.Remotes.InventoryAction:FireServer("equip", { slot = x, equipSlot = "Armor" })
	elseif what == "unequip" then RS.Remotes.InventoryAction:FireServer("unequip", { equipSlot = "Armor" })
	elseif what == "move" then
		dir = if x == "서기" then Vector3.zero else Vector3.new(0, 0, -1)
		RS.Remotes.MovementAction:FireServer("Sprint", x == "달리기")
	elseif what == "feet" then
		local c, low, n, from = target.Character, math.huge, 0, target.Character.HumanoidRootPart.Position
		local t0 = os.clock()
		repeat
			RunService.Heartbeat:Wait()
			n += 1
			for _, name in { "LeftFoot", "RightFoot" } do
				local f = c[name]
				for i = 0, 7 do
					local s = Vector3.new(i % 2 * 2 - 1, i // 2 % 2 * 2 - 1, i // 4 * 2 - 1)
					low = math.min(low, (f.CFrame * (f.Size / 2 * s)).Y - 1500)
				end
			end
		until os.clock() - t0 > 2
		remote:FireServer(("상대 %s: 발 묻힘 최대 %.2f (움직인 거리 %.1f, 표본 %d)"):format(x, math.max(0, -low), (c.HumanoidRootPart.Position - from).Magnitude, n))
	end
end)
]==]
client.Parent = SPS

local ok, result = pcall(function() return STS:ExecuteMultiplayerTestAsync(2, "TmpBody") end)
for _, x in { remote, server, client } do x:Destroy() end
return tostring(ok) .. "\n" .. tostring(result)
