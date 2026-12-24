-- 보기: 쓰러짐 → 사망 상자 → 부활을 진짜 흐름으로 되풀이해 보여 준다 (마을 place 편집 모드에서 execute_luau, timeout 600, 약 3분).
-- 가짜 플레이어 창 두 개가 뜬다: Player2 = 쓰러뜨리고 옆에서 보는 화면, Player1 = 쓰러지는 화면(사망 화면·부활 단추).
-- 준비는 town_revive_party_fall.lua 와 같다 (Raid 복사본에서 결제·장소 이동만 뺌). 임시 물건은 끝나면 지운다. 창을 닫으면 바로 끝남.
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS, SS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local temps = {}
local function temp(x, parent) x.Parent = parent table.insert(temps, x) return x end
local function patch(m, list)
	local s = m.Source
	for _, e in list do
		local a, b = s:find(e[1], 1, true)
		assert(a and not s:find(e[1], b + 1, true), m.Name .. " 에서 한 번만 나와야 함: " .. e[1])
		s = s:sub(1, a - 1) .. e[2] .. s:sub(b + 1)
	end
	m.Source = s
end
local ok, result = pcall(function()
	local raid = SSS.Services.Raid:Clone() raid.Name = "TmpRaid"
	patch(raid, {
		{ "local map = RaidConfig.MAPS[game.PlaceId]", 'local map = { name = "Test", lifetime = 1200, entryClosesAt = 1, maxPlayers = 99, entryMap = "TmpNone" }' },
		{ "portal.Gate.ReturnPrompt.Triggered:Connect(function(player)", "_G.TmpPortalUse = _G.TmpPortalUse or {} _G.TmpPortalUse[name] = (function(player)" },
		{ "PlacePortal.send(player, PlaceConfig.TOWN)", "_G.TmpSent = _G.TmpSent or {} _G.TmpSent[player] = (_G.TmpSent[player] or 0) + 1" },
	})
	patch(raid.Revive, { { "local product = Config.PRODUCTS[used + 1] or 0", "local product = 0" }, { "if used >= Config.MAX then", "if used >= 99 then" } })
	temp(raid, SSS.Services)
	local party = SSS.Services.Party:Clone() party.Name = "TmpParty"
	patch(party, { { "\nreturn Party\n", "\nParty.init, Party._removing = nil, onPlayerRemoving\nreturn Party\n" } })
	temp(party, SSS.Services)
	local chest = SPS.Controllers.DeathChestController:Clone() chest.Name = "TmpDeathChestController"
	patch(chest, { { "local IN_RAID = (RaidConfig.MAPS :: any)[game.PlaceId] ~= nil", "local IN_RAID = true" } })
	temp(chest, SPS.Controllers)
	local portal = Instance.new("Model") portal.Name = "TownPortalTemplate"
	do local g = Instance.new("Part") g.Name = "Gate" g.Anchored = true g.CanCollide = false g.Parent = portal portal.PrimaryPart = g local pr = Instance.new("ProximityPrompt") pr.Name = "ReturnPrompt" pr.Parent = g end
	temp(portal, SS)
	local remote = Instance.new("RemoteEvent") remote.Name = "TmpProbe" temp(remote, RS)

	-- 시험장: 하늘에 뜬 판 넷 (500칸 간격, 도착 자리) + 떨어짐용 판 + 그 100칸 아래 판
	local O = Vector3.new(6000, 400, 6000)
	local arena = Instance.new("Model") arena.Name = "TmpArena" arena.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local function plate(at, size) local p = Instance.new("Part") p.Anchored = true p.Size = Vector3.new(size, 4, size) p.Position = O + at - Vector3.new(0, 2, 0) p.Parent = arena end
	local spawns = Instance.new("Folder") spawns.Name = "RaidSpawns"
	for i = 0, 3 do
		plate(Vector3.new(i * 500, 0, 0), 80)
		local s = Instance.new("Part") s.Anchored = true s.Size = Vector3.new(4, 4, 4) s.Position = O + Vector3.new(i * 500, 2, 0) s.Parent = spawns
	end
	plate(Vector3.new(0, 0, 500), 60)
	plate(Vector3.new(45, -100, 500), 60)
	-- 보기용으로 쓰러질 판만 꾸밈: 콘크리트 바닥과 뒷벽
	for _, x in arena:GetChildren() do x.Material = Enum.Material.Concrete x.Color = Color3.fromRGB(104, 99, 91) end
	do local w = Instance.new("Part") w.Anchored = true w.Size = Vector3.new(80, 22, 4) w.Position = O + Vector3.new(500, 11, 38) w.Material = Enum.Material.Brick w.Color = Color3.fromRGB(96, 78, 66) w.Parent = arena end
	-- 밤에도 쓰러지는 모습과 상자가 보이게 등 세 개
	for i = -1, 1 do local l = Instance.new("Part") l.Anchored = true l.CanCollide = false l.Size = Vector3.new(3, 0.6, 1) l.Position = O + Vector3.new(500 + i * 18, 17, 34) l.Material = Enum.Material.Neon l.Color = Color3.fromRGB(255, 226, 180) l.Parent = arena local s = Instance.new("SpotLight") s.Face = Enum.NormalId.Front s.Angle = 120 s.Range = 60 s.Brightness = 4 s.Color = l.Color l.CFrame = CFrame.lookAt(l.Position, O + Vector3.new(500 + i * 8, 0, 0)) s.Parent = l end
	temp(arena, workspace) temp(spawns, workspace)

	local server = Instance.new("Script") server.Name = "TmpServer"
	server.Source = [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local Sv = game.ServerScriptService.Services
local remote = RS:WaitForChild("TmpProbe")
local O = Vector3.new(6000, 400, 6000)
local log, replies = {}, {}
local function add(x) if #log < 60 and not (x:find("TexturePack") or x:find("MaterialService") or x:find("permission")) then table.insert(log, x) end end
-- 두 화면이 제목 화면·튜토리얼을 끌 때까지 클라이언트 Main 을 붙잡아 둔다 (Main 은 CodeReady 를 최대 25초 기다림)
local gate, skipped = true, 0
local function hold() if gate and RS:GetAttribute("CodeReady") == true then RS:SetAttribute("CodeReady", false) end end
RS:GetAttributeChangedSignal("CodeReady"):Connect(hold) hold()
local function open() if gate then gate = false RS:SetAttribute("CodeReady", true) end end
task.delay(100, open)
remote.OnServerEvent:Connect(function(p, kind, v) if kind == "err" then add("C " .. tostring(v)) elseif kind == "skip" then skipped += 1 add("제목 화면 끔 " .. p.Name .. " " .. tostring(v)) if skipped >= 2 then open() end else replies[p] = { v } end end)
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then add("S " .. m:sub(1, 200)) end end)
local function ask(p, ...) replies[p] = nil remote:FireClient(p, ...) local s = os.clock() repeat task.wait(0.05) until replies[p] or os.clock() - s > 14 return replies[p] and replies[p][1] end
local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
task.spawn(function()
	local ok, e = pcall(function()
		local t0 = os.clock()
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 100
		local list = Players:GetPlayers() table.sort(list, function(a, b) return a.Name < b.Name end)
		local p, q = list[1], list[2]
		local Dealer, Inventory = require(Sv.Combat.DamageDealer), require(Sv.Inventory)
		local minLevel = require(RS.Shared.Config.CombatConfig).PVP_MIN_LEVEL
		local items = {} for k, v in require(RS.Shared.Data.Items.Materials) do if type(v) == "table" and #items < 3 then table.insert(items, type(v.id) == "string" and v.id or k) end end
		task.wait(6)
		game.Lighting.ClockTime = 3.5 -- 처음은 밤, 1분쯤 뒤 아침이 된다
		local spot, stand = O + Vector3.new(500, 3, 6), O + Vector3.new(500, 3, -6)
		local function say(killer, victim) remote:FireClient(q, "say", "죽인 사람 화면", killer) remote:FireClient(p, "say", "쓰러졌다 부활하는 사람 화면", victim) end
		local function bare(who) for _, x in who.Character:GetChildren() do if x:IsA("ForceField") then x:Destroy() end end end
		remote:FireClient(q, "watch", O + Vector3.new(513, 7, -17), O + Vector3.new(499, 8, 7))
		say("창을 좌우로 놓는 동안 잠깐 기다립니다", "창을 좌우로 놓는 동안 잠깐 기다립니다")
		ask(q, "place", CFrame.lookAt(stand, spot)) ask(p, "place", CFrame.lookAt(spot, stand)) task.wait(25)
		for round = 1, 8 do
			if not (p.Parent and q.Parent) then break end
			ask(q, "place", CFrame.lookAt(stand, spot)) ask(p, "place", CFrame.lookAt(spot, stand))
			p:SetAttribute("Level", minLevel) q:SetAttribute("Level", minLevel)
			Inventory.setUnsecuredLocked(p, false) Inventory.setBagSlots(p, 999)
			if #Inventory.getUnsecured(p) == 0 then for _, id in items do Inventory.addUnsecured(p, id, 3) end end
			say("1. 곧 Player1을 쓰러뜨립니다", "1. 곧 쓰러집니다") task.wait(3)
			local h = p.Character.Humanoid
			for _ = 1, 2 do bare(p) Dealer.deal(q, h, h.MaxHealth * 0.25) task.wait(0.6) end
			bare(p) Dealer.deal(q, h, 1e8)
			say("2. 쓰러짐 → 사망 상자 (고르는 동안 숫자가 줄어듦)", "2. 쓰러짐 → 부활할지 고르는 중") task.wait(8)
			add(("%d번째: 쓰러짐 %s, 상자 %d개"):format(round, tostring(h.Health <= 0), workspace:FindFirstChild("DeathChests") and #workspace.DeathChests:GetChildren() or 0))
			say("3. 부활! 쓰러진 자리에 빛기둥, 내게는 알림", "3. 부활! 멀리 떨어진 자리에서 다시 시작")
			local old = p.Character
			add("   부활 " .. tostring(ask(p, "revive")))
			local s = os.clock() repeat task.wait(0.1) until (p.Character ~= old and ready(p)) or os.clock() - s > 10
			task.wait(8) add("   떨어진 거리 " .. math.floor((p.Character.HumanoidRootPart.Position - q.Character.HumanoidRootPart.Position).Magnitude))
		end
	end)
	if not ok then add("오류 " .. tostring(e)) end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
	temp(server, SSS)
	local client = Instance.new("LocalScript") client.Name = "TmpClient"
	client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local me = Players.LocalPlayer
local Controllers = me:WaitForChild("PlayerScripts"):WaitForChild("Controllers")
-- 시작 화면은 넘긴다 (시험 플레이어는 아무 키도 못 누름)
local okIntro, Intro = pcall(function() return require(Controllers:WaitForChild("IntroController")) end)
if okIntro then Intro.init = function() end end
local okTuto, Tuto = pcall(function() return require(Controllers:WaitForChild("TutorialController")) end) -- 튜토리얼 창·바닥 화살표가 가리지 않게
if okTuto then Tuto.init = function() end end
local gui = me:WaitForChild("PlayerGui")
gui.ChildAdded:Connect(function(g)
	if g.Name ~= "Intro" then return end
	task.wait(0.5) RunService:UnbindFromRenderStep("IntroCamera") g:Destroy()
	local b = workspace.CurrentCamera:FindFirstChild("IntroBlur") if b then b:Destroy() end
	for _, n in { "NoticeBanner", "ReviveFxTags" } do local x = gui:FindFirstChild(n) if x then x.Enabled = true end end
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end)
local remote = RS:WaitForChild("TmpProbe", 60)
remote:FireServer("skip", tostring(okIntro) .. " " .. tostring(okTuto))
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then remote:FireServer("err", m:sub(1, 200)) end end)
task.spawn(function() local L = require(Controllers:WaitForChild("LanguageController")) while true do L.setLanguage("ko") task.wait(0.3) end end)
local sg = Instance.new("ScreenGui") sg.Name = "TmpCaption" sg.ResetOnSpawn = false sg.DisplayOrder = 100
local label = Instance.new("TextLabel") label.AnchorPoint = Vector2.new(0.5, 0) label.Position = UDim2.fromScale(0.5, 0.03) label.AutomaticSize = Enum.AutomaticSize.XY label.BackgroundColor3 = Color3.new() label.BackgroundTransparency = 0.4 label.BorderSizePixel = 0 label.TextColor3 = Color3.new(1, 1, 1) label.FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold) label.RichText = true task.spawn(function() while true do label.TextSize = math.clamp(workspace.CurrentCamera.ViewportSize.X * 0.024, 14, 34) task.wait(0.5) end end) label.Visible = false label.Parent = sg
local pad = Instance.new("UIPadding") pad.PaddingTop = UDim.new(0, 6) pad.PaddingBottom = UDim.new(0, 6) pad.PaddingLeft = UDim.new(0, 14) pad.PaddingRight = UDim.new(0, 14) pad.Parent = label
sg.Parent = gui
remote.OnClientEvent:Connect(function(mode, a, b)
	if mode == "say" then label.Text = ("<font color=\"#ffd27a\"><b>%s</b></font>\n%s"):format(a, b) label.Visible = true
	elseif mode == "watch" then
		-- 보는 쪽은 안내·상자 이름표·부활 이름표만 남기고 HUD 를 끈다
		pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
		task.spawn(function() while true do for _, g in gui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and not (g.Name:find("DeathChest") or g.Name:find("ReviveFx") or g.Name == "NoticeBanner" or g.Name == "TmpCaption") then g.Enabled = false end end task.wait(0.2) end end)
		RunService:BindToRenderStep("TmpWatch", Enum.RenderPriority.Last.Value, function() local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.CFrame = CFrame.lookAt(a, b) end)
	elseif mode == "place" then
		local root = me.Character:WaitForChild("HumanoidRootPart")
		for _ = 1, 15 do root.CFrame = a root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
		task.wait(0.3) remote:FireServer("ok", true)
	elseif mode == "revive" then remote:FireServer("ok", (RS.Remotes.RaidDeathChoice:InvokeServer("revive")))
	end
end)
]==]
	temp(client, SPS)
	return STS:ExecuteMultiplayerTestAsync(2, "revive_show")
end)
for _, x in temps do x:Destroy() end
return (ok and "끝\n" or "실패\n") .. tostring(result)
