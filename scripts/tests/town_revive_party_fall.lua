-- 부활·파티·떨어짐 시험 (마을 place 편집 모드에서 execute_luau 로 실행, timeout 600). 가짜 플레이어 2명, 줄마다 "통과/실패".
-- Raid 는 마을에서 안 돌므로 TmpRaid 복사본(이 맵을 레이드로 치고, 결제·장소 이동만 뺌)을 넣어 진짜 흐름(죽음 → 부활 버튼 → 도착)을 돌린다.
-- 진행 막대: 먼저 python scripts/progress.py studio "부활 시험" --total 42
-- 임시 물건은 모두 이름이 Tmp 로 시작하거나 끝에서 지운다. 진짜 레이드 맵 안의 확인은 게시한 뒤 따로 할 것.
-- 일부만: _G.TmpOnly = "부활" (포탈·파티 알림·쓰러짐·표시만, 1분쯤). 비우면 전부 (4분쯤)
local ONLY = _G.TmpOnly or "" _G.TmpOnly = nil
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
	temp(arena, workspace) temp(spawns, workspace)

	local server = Instance.new("Script") server.Name = "TmpServer"
	server.Source = `local SHORT = {ONLY == "부활"}\n` .. [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local Sv = game.ServerScriptService.Services
local remote = RS:WaitForChild("TmpProbe")
local O = Vector3.new(6000, 400, 6000)
local log, errs, seen, replies = {}, {}, {}, {}
local function add(s) table.insert(log, s) end
local done = 0
local function check(name, ok, info) done += 1 print(`PGT|부활 시험|{done}|42|{name}`) add((ok and "통과 " or "실패 ") .. name .. (info ~= nil and " — " .. tostring(info) or "")) end
local function err(side, m) if not (m:find("TexturePack") or m:find("MaterialService") or m:find("does not have permission") or m:find("RESOURCE_EXHAUSTED")) and #errs < 25 then table.insert(errs, side .. m:sub(1, 260)) end end
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then err("S ", m) end end)
remote.OnServerEvent:Connect(function(p, kind, v) if kind == "err" then err("C ", tostring(v)) elseif kind == "seen" then seen[p] = seen[p] or {} table.insert(seen[p], { t = os.clock(), v = v }) else replies[p] = { v } end end)
local function sawSince(p, t0, pattern) for _, s in seen[p] or {} do if s.t >= t0 and type(s.v) == "string" and s.v:find(pattern) then return s.v end end return nil end
-- 안내는 한 줄씩 차례로 떠서(Banner) 앞 안내가 있으면 몇 초 밀린다 → 뜰 때까지 기다린다
local function waitSaw(p, t0, pattern) local s = os.clock() repeat local v = sawSince(p, t0, pattern) if v then return v .. (" (%.1f초 뒤)"):format(os.clock() - t0) end task.wait(0.1) until os.clock() - s > 14 return nil end
local function fxSince(p, t0) for _, s in seen[p] or {} do if s.t >= t0 and type(s.v) == "table" then return s.v end end return nil end
local function ask(p, ...) replies[p] = nil remote:FireClient(p, ...) local s = os.clock() repeat task.wait(0.05) until replies[p] or os.clock() - s > 14 return replies[p] and replies[p][1] end
local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
task.spawn(function()
	local ok, e = pcall(function()
		local t0 = os.clock()
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 100
		local p, q = Players:GetPlayers()[1], Players:GetPlayers()[2]
		local Party, TmpParty, Fall, Dealer, Inventory = require(Sv.Party), require(Sv.TmpParty), require(Sv.FallRescue), require(Sv.Combat.DamageDealer), require(Sv.Inventory)
		local itemId for k, v in require(RS.Shared.Data.Items.Materials) do if type(v) == "table" then itemId = type(v.id) == "string" and v.id or k break end end
		local minLevel = require(RS.Shared.Config.CombatConfig).PVP_MIN_LEVEL
		task.wait(12)
		add("시작 전 오류 " .. #errs)
		local function channel(id) local f = game:GetService("TextChatService"):FindFirstChild("TextChannels") return id ~= nil and f ~= nil and f:FindFirstChild("Party_" .. id) ~= nil end
		local function use(owner, who) _G.TmpSent = {} _G.TmpPortalUse["TownPortal_" .. owner.Name](who) task.wait(0.1) return (_G.TmpSent[who] or 0) > 0 end
		local function makeParty() task.wait(3.2) ask(p, "party", "invite", { userId = q.UserId }) task.wait(0.4) ask(q, "party", "accept") task.wait(0.6) return p:GetAttribute("PartyId") ~= nil and p:GetAttribute("PartyId") == q:GetAttribute("PartyId") end
		local function at(who) return who.Character.HumanoidRootPart.Position end

		-- 1. 도착 포탈: 본인과 파티원만
		local tw = os.clock()
		check("도착 포탈이 처음 도착 때 생김", _G.TmpPortalUse and _G.TmpPortalUse["TownPortal_" .. p.Name] ~= nil and _G.TmpPortalUse["TownPortal_" .. q.Name] ~= nil)
		check("포탈: 본인은 됨", use(p, p))
		check("포탈: 남은 안 됨", not use(p, q))
		local told = waitSaw(q, tw, "포탈입니다")
		check("포탈: 남에게 안내가 한국어로 뜸", told ~= nil, told)

		-- 2. 파티: 혼자 남으면 사라짐
		check("파티 맺기", makeParty() and p:GetAttribute("PartySize") == 2)
		local id = p:GetAttribute("PartyId")
		check("파티 채팅 채널 있음", channel(id))
		check("포탈: 파티원은 됨", use(p, q))
		tw = os.clock()
		ask(q, "party", "leave") task.wait(1)
		check("한 명이 나가면 둘 다 파티 없음", p:GetAttribute("PartyId") == nil and q:GetAttribute("PartyId") == nil and p:GetAttribute("PartySize") == nil and Party.get(p) == nil and Party.get(q) == nil)
		check("남은 사람 화면 상태도 파티 없음", ask(p, "state") == "없음")
		check("파티 채팅 채널 사라짐", not channel(id))
		told = waitSaw(p, tw, "파티를 나갔습니다")
		check("남은 사람 안내", told ~= nil and sawSince(p, tw, "파티장입니다") == nil, told)
		task.wait(11) -- 한 번 쓴 포탈은 10초 안에 다시 쓰면 무시됨 (Raid 의 LEAVE_RETRY)
		check("포탈: 파티가 없어져도 본인은 됨, 나간 사람은 안 됨", use(p, p) and not use(p, q))
		if not SHORT then
		check("다시 초대해 파티 맺기", makeParty())
		tw = os.clock()
		ask(p, "party", "leave") task.wait(1)
		check("파티장이 나가도 둘 다 파티 없음", p:GetAttribute("PartyId") == nil and q:GetAttribute("PartyId") == nil)
		-- 접속이 끊겼다 같은 파티 키로 돌아오면 다시 맺음 (복사본으로)
		TmpParty.restore(p, "k1", p.UserId) TmpParty.restore(q, "k1", p.UserId)
		local made = TmpParty.get(p) ~= nil
		TmpParty._removing(q) local gone = TmpParty.get(p) == nil
		TmpParty.restore(q, "k1", p.UserId) local again = TmpParty.get(p)
		check("접속이 끊기면 사라지고, 돌아오면 다시 맺음", made and gone and again ~= nil and #again == 2)
		TmpParty._removing(q) for _, x in { p, q } do x:SetAttribute("PartyId", nil) x:SetAttribute("PartySize", nil) x:SetAttribute("FormerPartyId", nil) end
		end
		-- 파티가 끊긴 직후에는 서로 공격할 수 없다(PartyUtil) → 남은 보호 시간을 적고 풀어 둔다
		add(("   파티 끊긴 뒤 공격 보호 %.0f초 남음 → 풀고 시험"):format((p:GetAttribute("FormerPartyUntil") or 0) - workspace:GetServerTimeNow()))
		for _, x in { p, q } do x:SetAttribute("FormerPartyId", nil) end

		-- 3. 부활
		local function die(victim, killer)
			local c = victim.Character
			for _, x in c:GetChildren() do if x:IsA("ForceField") then x:Destroy() end end -- 도착 보호 + 스폰 보호
			if killer then p:SetAttribute("Level", minLevel) q:SetAttribute("Level", minLevel) task.wait(0.4) Dealer.deal(killer, c.Humanoid, 1e8) else c.Humanoid.Health = 0 end
			task.wait(1)
			return c.Humanoid.Health <= 0
		end
		local function revive(victim)
			local old = victim.Character
			local said = ask(victim, "revive")
			local s = os.clock() repeat task.wait(0.1) until (victim.Character ~= old and ready(victim)) or os.clock() - s > 10
			task.wait(2.5)
			return said
		end
		local function portals() local n = 0 for _, x in workspace:GetChildren() do if x.Name:find("^TownPortal_") then n += 1 end end return n end
		do local s = os.clock() repeat task.wait(0.5) until portals() == 0 or os.clock() - s > 40 end
		check("첫 도착 포탈이 시간이 지나 없어짐", portals() == 0)
		for _, case in { "전리품 있음", "전리품 없음" } do
			ask(q, "place", O + Vector3.new(500, 3, 20)) ask(p, "place", O + Vector3.new(500, 3, -20))
			if case == "전리품 있음" then Inventory.setUnsecuredLocked(p, false) local st = Inventory.getState(p) local used = 0 for _ in st and st.bag or {} do used += 1 end add(`   가방 {used}/{st and st.bagSlots}칸 (꽉 차 있으면 전리품이 안 들어가 칸을 늘림)`) Inventory.setBagSlots(p, 999) local n, left = Inventory.addUnsecured(p, itemId, 1), #Inventory.getUnsecured(p) add(`   넣은 전리품 {itemId}: {n}개 들어감, 전리품 {left}칸`) end
			local spot = at(p)
			check("다른 플레이어에게 쓰러짐 (" .. case .. ")", die(p, q))
			local chests = workspace:FindFirstChild("DeathChests") and #workspace.DeathChests:GetChildren() or 0
			add("   사망 상자 " .. chests .. "개, 전리품 " .. #Inventory.getUnsecured(p) .. "칸")
			tw = os.clock()
			local said = revive(p)
			local d = (at(p) - at(q)).Magnitude
			check("부활 됨, 사람과 떨어진 자리", said == true and d >= 300, ("거리 %.0f"):format(d))
			check("부활 포탈 없음", portals() == 0)
			for _, w in { { "쓰러뜨린 사람", q }, { "본인", p } } do
				local fx = fxSince(w[2], tw)
				add(("   %s 화면: 빛줄기 %s"):format(w[1], fx and ("%s, 소리 %s, 자리 차이 %.1f, 이름표 '%s'"):format(fx.show, fx.sounds, (fx.at - spot).Magnitude, tostring(fx.tag)) or "없음"))
				if w[2] == q then check("쓰러진 자리에 표시", fx ~= nil and fx.ok and (fx.at - spot).Magnitude < 6 and fx.tag == p.DisplayName .. " 부활") end
			end
			local told = waitSaw(q, tw, "쓰러뜨린")
			check("쓰러뜨린 사람에게 알림", told ~= nil, told)
			check("본인에게는 그 알림 없음", sawSince(p, tw, "쓰러뜨린") == nil)
			local left = 0 for _, x in workspace.DeathChests:GetChildren() do left += 1 end
			check("사망 상자 사라짐, 전리품 그대로", left == 0 and (case == "전리품 없음" or (chests == 1 and #Inventory.getUnsecured(p) > 0)), ("상자 %d → %d개, 전리품 %d칸"):format(chests, left, #Inventory.getUnsecured(p)))
			Inventory.takeUnsecured(p)
		end
		-- 혼자 죽음: 예전에 쓰러뜨린 사람에게 알림이 가면 안 됨
		tw = os.clock() die(p) revive(p)
		check("혼자 죽었다 부활하면 알림 없음 (표시는 나옴)", sawSince(q, tw, "쓰러뜨린") == nil and fxSince(q, tw) ~= nil)
		if SHORT then return end
		-- 파티원 옆으로 부활하지 않음
		check("파티 맺기 (부활 자리용)", makeParty())
		local near, dists = 0, {}
		for _ = 1, 7 do
			ask(q, "place", at(p) + Vector3.new(6, 1, 0))
			die(p) revive(p)
			local d = (at(p) - at(q)).Magnitude
			table.insert(dists, ("%.0f"):format(d)) if d < 300 then near += 1 end
		end
		check("파티원과도 떨어져 부활 (7번)", near == 0, table.concat(dists, " "))
		check("부활 여러 번에도 포탈 없음", portals() == 0)
		-- 맵 밖으로 떨어져 죽었으면 마지막 땅에 표시
		ask(p, "place", O + Vector3.new(0, 3, 500)) task.wait(1)
		local safe = Fall.get(p)
		p.Character:PivotTo(CFrame.new(O + Vector3.new(-200, -75, 500))) p.Character.Humanoid.Health = 0
		task.wait(1) tw = os.clock() revive(p)
		local fx = fxSince(q, tw) or fxSince(p, tw)
		check("떨어져 죽었으면 마지막 땅에 표시", safe ~= nil and fx ~= nil and (fx.at - safe).Magnitude < 6, safe and fx and ("%.1f칸"):format((fx.at - safe).Magnitude))

		-- 4. 떨어짐 되돌리기 (진짜 FallRescue)
		for _, how in { "걸어서", "빠르게 밀려" } do
			ask(p, "place", O + Vector3.new(-20, 3, 500)) p.Character.Humanoid.Health = 60 task.wait(0.8)
			local r = ask(p, "fall", how, Vector3.new(-1, 0, 0))
			check(how .. " 떨어짐: 돌아옴, 체력 그대로", r and r.back and r.alive and r.lost < 0.01, r and ("최저 %.0f칸, %.1f초, 깎인 체력 %.1f, 돌아온 자리 가장자리에서 %.1f칸"):format(r.minY, r.back or -1, r.lost, r.x + 30) or "응답 없음")
		end
		ask(p, "place", O + Vector3.new(20, 3, 500)) task.wait(0.8)
		local r = ask(p, "fall", "걸어서", Vector3.new(1, 0, 0))
		check("아래에 땅이 있으면 그대로 내려감", r and not r.back and r.alive and math.abs(r.y + 97) < 4, r and ("높이 %.0f"):format(r.y))
		-- 탑 이동처럼 서버가 땅 바로 위로 옮김
		for _, to in { Vector3.new(1000, 3, 0), Vector3.new(45, -97, 500) } do
			p.Character:PivotTo(CFrame.new(O + to)) task.wait(0.8)
			local s2 = Fall.get(p) task.wait(2)
			check("층 이동 뒤 새 자리를 기억, 끌려가지 않음", s2 and (s2 - O - to).Magnitude < 8 and (at(p) - O - to).Magnitude < 8, s2 and ("%.1f / %.1f"):format((s2 - O - to).Magnitude, (at(p) - O - to).Magnitude))
		end

		-- 5. 접속 종료로 파티가 사라짐 (진짜 나가기)
		check("나가기 전 파티", Party.get(p) ~= nil)
		tw = os.clock() q:Kick("시험") task.wait(3)
		check("파티원이 서버를 떠나면 파티 없음", p:GetAttribute("PartyId") == nil and Party.get(p) == nil, sawSince(p, tw, "서버를 떠났습니다"))
	end)
	if not ok then add("시험 스크립트 오류 " .. tostring(e)) end
	add("--- 오류 " .. #errs) for _, x in errs do add(x) end
	print("PGT|부활 시험|end")
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
	temp(server, SSS)
	local client = Instance.new("LocalScript") client.Name = "TmpClient"
	client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpProbe", 60)
local me = Players.LocalPlayer
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then remote:FireServer("err", m:sub(1, 260)) end end)
task.spawn(function() local L = require(me.PlayerScripts:WaitForChild("Controllers"):WaitForChild("LanguageController")) while true do L.setLanguage("ko") task.wait(0.3) end end)
-- 화면에 뜬 글 중 이번에 바뀐 것만 서버에 알린다
local function look(x)
	if not x:IsA("TextLabel") then return end
	local last
	local function report() local t = x.Text if t ~= last then last = t if t:find("부활") or t:find("포탈입니다") or t:find("파티를 나") or t:find("서버를 떠") or t:find("파티장입니다") then remote:FireServer("seen", t) end end end
	x:GetPropertyChangedSignal("Text"):Connect(report) report()
end
local gui = me:WaitForChild("PlayerGui")
gui.DescendantAdded:Connect(look) for _, x in gui:GetDescendants() do look(x) end
workspace.ChildAdded:Connect(function(f)
	if f.Name ~= "ReviveFx" then return end
	task.wait(1) -- 기둥이 다 솟고 하늘까지 이어진 때
	local tag, at = nil, f:FindFirstChild("ReviveBeam") and f.ReviveBeam.Position or Vector3.zero
	local column, sky = 0, 0
	for _, x in f:GetDescendants() do if x:IsA("ImageLabel") then if x.Visible and x:FindFirstAncestor("ReviveColumn") then column += 1 end if x.Visible and x:FindFirstAncestor("ReviveSky") then sky += 1 end end end
	local show = `기둥 {column}장, 하늘 가닥 {sky}장`
	for _, t in gui:GetDescendants() do if t.Name == "ReviveTag" then tag = t.Title.Text end end
	local sounds = {} for _, s in workspace:GetChildren() do if s.Name == "SkillSound" then for _, x in s:GetChildren() do if x:IsA("Sound") then table.insert(sounds, (x.IsLoaded and "됨" or "안 됨") .. ("%.1f"):format(x.TimeLength)) end end end end
	remote:FireServer("seen", { ok = column > 0 and sky > 0, show = show, tag = tag, at = at, sounds = table.concat(sounds, "/") })
end)
local move = Vector3.zero
RunService:BindToRenderStep("TmpMove", 9999, function() local c = me.Character local h = c and c:FindFirstChildOfClass("Humanoid") if h and move ~= Vector3.zero then h:Move(move, false) end end)
remote.OnClientEvent:Connect(function(mode, a, b)
	local c = me.Character
	if mode == "place" then
		local root = c:WaitForChild("HumanoidRootPart")
		for _ = 1, 15 do root.CFrame = CFrame.new(a) root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
		task.wait(0.3) remote:FireServer("ok", true)
	elseif mode == "party" then
		RS.Remotes.PartyAction:FireServer(a, b) remote:FireServer("ok", true)
	elseif mode == "state" then
		local s = RS.Remotes.PartyRequest:InvokeServer() remote:FireServer("ok", s.party and "있음" or "없음")
	elseif mode == "revive" then
		local r = RS.Remotes.RaidDeathChoice:InvokeServer("revive") remote:FireServer("ok", r)
	elseif mode == "fall" then
		local O = Vector3.new(6000, 400, 6000)
		local root, h = c.HumanoidRootPart, c.Humanoid
		local hp0, lost, minY, back = h.Health, 0, 1e9, nil
		if a == "걸어서" then move = b else local s = os.clock() while os.clock() - s < 0.35 do root.AssemblyLinearVelocity = b * 150 + Vector3.new(0, 20, 0) RunService.Heartbeat:Wait() end end
		local t0 = os.clock()
		while os.clock() - t0 < 7 and root.Parent do
			local y = root.Position.Y - O.Y
			minY = math.min(minY, y) lost = math.max(lost, hp0 - h.Health)
			if y < -5 then move = Vector3.zero end
			if minY < -50 and y > -5 and not back then back = os.clock() - t0 end
			if back and os.clock() - t0 > back + 2 then break end
			RunService.Heartbeat:Wait()
		end
		move = Vector3.zero
		remote:FireServer("ok", { minY = minY, back = back, lost = lost, alive = h.Health > 0, y = root.Position.Y - O.Y, x = root.Position.X - O.X })
	end
end)
]==]
	temp(client, SPS)
	return STS:ExecuteMultiplayerTestAsync(2, "revive")
end)
for _, x in temps do x:Destroy() end
return (ok and "끝\n" or "실패\n") .. tostring(result)
