-- 죽으면 골드 약탈 · 시간 끝 성공 복귀 두 명 시험 (마을 place 편집 모드에서 execute_luau 로 실행, timeout 600). 줄마다 "통과/실패".
-- 돌리는 법: python scripts/upload_luau.py raid_gold_time_two scripts/tests/raid_gold_time_two.lua
--   → _G.TmpCase = "골드" | "시간부활" | "시간마을" 을 넣고 LoadAsset + loadstring. 시간 끝은 서버마다 한 번뿐이라 셋으로 나눔
-- 진행 막대: 먼저 python scripts/progress.py studio "골드 시험" --total 43   (시간부활 20, 시간마을 10. 이름은 그대로)
-- 화면 보기: TmpCase = "화면" → 혼자 플레이 → 서버에서 require(Services.TmpRaid.DeathChest) 등으로 상황을 만듦 → 멈추고 TmpCase = "정리"
-- 방식은 town_revive_party_fall.lua 와 같음: 진짜 Raid·RaidReport 의 복사본(TmpRaid·TmpRaidReport)이 이 맵을 레이드로 친다.
--   바꾼 것: 맵 정보, 결제 없음, 장소 이동은 세기만, 상자 먼저 여는 시간 60 → 12초. 저장·지갑·가방·전투는 진짜
-- 시험 계정은 UserId 가 음수인 Player1·Player2 (저장 기록도 그 계정 것). 임시 물건은 끝에서 지운다.
local CASE = _G.TmpCase or "골드" _G.TmpCase = nil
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
-- "화면": 임시 물건만 넣고 끝냄 → 혼자 플레이로 죽음 화면·상자 창을 눈으로 봄. "정리": 그것을 지움
if CASE == "정리" then
	local n = 0
	for _, root in { SSS.Services, SPS.Controllers, SS, RS, workspace } do for _, x in root:GetChildren() do if x:GetAttribute("TmpTest") then x:Destroy() n += 1 end end end
	return "지움 " .. n
end
local ok, result = pcall(function()
	local report = SSS.Services.RaidReport:Clone() report.Name = "TmpRaidReport"
	patch(report, {
		{ "local map = RaidConfig.MAPS[game.PlaceId]", 'local map = { name = "Test" }' },
		{ "DataService.registerSection(SECTION, save)", "_G.TmpReportSave = save" }, -- 같은 이름 섹션은 두 번 등록 못 함
	})
	temp(report, SSS.Services)
	local raid = SSS.Services.Raid:Clone() raid.Name = "TmpRaid"
	patch(raid, {
		{ "local map = RaidConfig.MAPS[game.PlaceId]", 'local map = { name = "Test", lifetime = 1200, entryClosesAt = 1, maxPlayers = 99, entryMap = "TmpNone" }' },
		{ "portal.Gate.ReturnPrompt.Triggered:Connect(function(player)", "_G.TmpPortalUse = _G.TmpPortalUse or {} _G.TmpPortalUse[name] = (function(player)" },
		{ "PlacePortal.send(player, PlaceConfig.TOWN)", "_G.TmpSent = _G.TmpSent or {} _G.TmpSent[player] = (_G.TmpSent[player] or 0) + 1" },
		{ "require(script.Parent.RaidReport)", "require(script.Parent.TmpRaidReport)" },
	})
	patch(raid.Revive, {
		{ "local product = Config.PRODUCTS[used + 1] or 0", "local product = 0" }, { "if used >= Config.MAX then", "if used >= 99 then" },
		{ "require(script.Parent.Parent.RaidReport)", "require(script.Parent.Parent.TmpRaidReport)" },
	})
	patch(raid.DeathChest, {
		{ "chest.ownerUntil = now() + Config.OWNER_TIME", "chest.ownerUntil = now() + 12" }, { "task.delay(Config.OWNER_TIME, function()", "task.delay(12, function()" },
		{ "chests[nextId] = chest\n", "chests[nextId] = chest _G.TmpChest = chest\n" },
		{ "\nreturn DeathChest\n", "\n_G.TmpOpen = onPrompt\nreturn DeathChest\n" },
	})
	temp(raid, SSS.Services)
	for _, name in { "DeathChestController", "DeathFxController" } do
		local c = SPS.Controllers[name]:Clone() c.Name = "Tmp" .. name
		patch(c, { { "local IN_RAID = (RaidConfig.MAPS :: any)[game.PlaceId] ~= nil", "local IN_RAID = true" } })
		if name == "DeathFxController" then patch(c, { { '"DeathFxCamera"', '"TmpDeathFxCamera"' } }) end -- 진짜 것도 같이 돌아 이름이 겹치지 않게
		temp(c, SPS.Controllers)
	end
	local portal = Instance.new("Model") portal.Name = "TownPortalTemplate"
	do local g = Instance.new("Part") g.Name = "Gate" g.Anchored = true g.CanCollide = false g.Parent = portal portal.PrimaryPart = g local pr = Instance.new("ProximityPrompt") pr.Name = "ReturnPrompt" pr.Parent = g end
	temp(portal, SS)
	local remote = Instance.new("RemoteEvent") remote.Name = "TmpProbe" temp(remote, RS)

	-- 시험장: 하늘에 뜬 판 넷 (500칸 간격, 도착 자리) + 싸우는 판 + 탈출구 판
	local O = Vector3.new(6000, 400, 6000)
	local arena = Instance.new("Model") arena.Name = "TmpArena" arena.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local function plate(at, size) local p = Instance.new("Part") p.Anchored = true p.Size = Vector3.new(size, 4, size) p.Position = O + at - Vector3.new(0, 2, 0) p.Parent = arena end
	local function mark(folder, name, at) local s = Instance.new("Part") s.Name = name s.Anchored = true s.Size = Vector3.new(4, 4, 4) s.Position = O + at + Vector3.new(0, 2, 0) s.Parent = folder end
	local spawns, exits = Instance.new("Folder"), Instance.new("Folder") spawns.Name = "RaidSpawns" exits.Name = "RaidExits"
	for i = 0, 3 do plate(Vector3.new(i * 500, 0, 0), 80) mark(spawns, "Spawn" .. i, Vector3.new(i * 500, 0, 0)) end
	plate(Vector3.new(0, 0, 500), 100)
	plate(Vector3.new(0, 0, 1000), 140) mark(exits, "Exit1", Vector3.new(0, 0, 1000))
	temp(arena, workspace) temp(spawns, workspace) temp(exits, workspace)

	if CASE == "화면" then
		for _, x in temps do x:SetAttribute("TmpTest", true) end
		local n = #temps temps = {}
		return "화면 준비 " .. n
	end

	local server = Instance.new("Script") server.Name = "TmpServer"
	server.Source = `local CASE = "{CASE}"\n` .. [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local Sv = game.ServerScriptService.Services
local remote = RS:WaitForChild("TmpProbe")
local O = Vector3.new(6000, 400, 6000)
local FIGHT, EXIT = O + Vector3.new(0, 3, 500), O + Vector3.new(0, 8, 1000)
local TOTAL = ({ ["골드"] = 43, ["시간부활"] = 20, ["시간마을"] = 10 })[CASE]
local log, errs, seen, replies = {}, {}, {}, {}
local function add(s) table.insert(log, s) end
local done = 0
local function check(name, ok, info) done += 1 print(`PGT|골드 시험|{done}|{TOTAL}|{name}`) add((ok and "통과 " or "실패 ") .. name .. (info ~= nil and " — " .. tostring(info) or "")) end
local function err(side, m) if not (m:find("TexturePack") or m:find("MaterialService") or m:find("does not have permission") or m:find("RESOURCE_EXHAUSTED")) and #errs < 25 then table.insert(errs, side .. m:sub(1, 260)) end end
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError or (t == Enum.MessageType.MessageWarning and (m:find("%[Raid") or m:find("DeathChest"))) then err("S ", m) end end)
remote.OnServerEvent:Connect(function(p, kind, v) if kind == "err" then err("C ", tostring(v)) elseif kind == "seen" then seen[p] = seen[p] or {} table.insert(seen[p], { t = os.clock(), v = v }) else replies[p] = { v } end end)
local function sawSince(p, t0, pattern) for _, s in seen[p] or {} do if s.t >= t0 and s.v:find(pattern) then return s.v end end return nil end
local function waitSaw(p, t0, pattern, limit) local s = os.clock() repeat local v = sawSince(p, t0, pattern) if v then return v .. (" (%.1f초 뒤)"):format(os.clock() - t0) end task.wait(0.1) until os.clock() - s > (limit or 14) return nil end
local function ask(p, ...) replies[p] = nil remote:FireClient(p, ...) local s = os.clock() repeat task.wait(0.05) until replies[p] or os.clock() - s > 14 return replies[p] and replies[p][1] end
local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
local function hold(fn, limit) local s = os.clock() repeat if fn() then return true end task.wait(0.05) until os.clock() - s > limit return false end
task.spawn(function()
	local ok, e = pcall(function()
		hold(function() local l = Players:GetPlayers() return #l >= 2 and ready(l[1]) and ready(l[2]) end, 100)
		local p, q = Players:GetPlayers()[1], Players:GetPlayers()[2]
		if p.Name > q.Name then p, q = q, p end
		assert(p.UserId < 0 and q.UserId < 0, "시험 계정이 아님")
		local Dealer, Inventory, Currency, Data, Store = require(Sv.Combat.DamageDealer), require(Sv.Inventory), require(Sv.Currency), require(Sv.Data), require(Sv.Data.SessionStore)
		local RaidGold, TimeUp, Report = require(Sv.TmpRaid.RaidGold), require(Sv.TmpRaid.TimeUp), require(Sv.TmpRaidReport)
		local GameClock = require(RS.Shared.Util.GameClock)
		local itemId for k, v in require(RS.Shared.Data.Items.Materials) do if type(v) == "table" then itemId = type(v.id) == "string" and v.id or k break end end
		local minLevel = require(RS.Shared.Config.CombatConfig).PVP_MIN_LEVEL
		task.wait(12)
		hold(function() return Data.isReady(p) and Data.isReady(q) and Currency.canAfford(p, {}) and Currency.canAfford(q, {}) end, 20)
		local slot = { [p] = p:GetAttribute("SaveSlot"), [q] = q:GetAttribute("SaveSlot") }
		local id = { [p] = p.UserId, [q] = q.UserId }
		_G.TmpSent = _G.TmpSent or {}
		local finished = { [p] = {}, [q] = {} }
		Report.onFinished(function(who, r) table.insert(finished[who], r) end)
		add("시작 전 오류 " .. #errs .. ", 저장 칸 " .. tostring(slot[p]) .. "/" .. tostring(slot[q]))

		-- 도구 ------------------------------------------------------------
		local function gold(who) return Currency.get(who, "gold") end
		local function drop(who, n, sku) return Currency.add(who, "gold", n, { type = "Gameplay", sku = sku or "EnemyDrop", batch = true }) end
		local function loot(who) Inventory.setBagSlots(who, 999) return Inventory.addUnsecured(who, itemId, 1) end
		local function bag(who) local n, st = 0, Inventory.getState(who) for _, x in st and st.bag or {} do if x.id == itemId then n += x.amount or 1 end end return n end
		local function chests() local f = workspace:FindFirstChild("DeathChests") return f and #f:GetChildren() or 0 end
		local function chest() return _G.TmpChest end
		local function tag(c) return ("%s, 아이템 %s, 골드 %s"):format(tostring(c.model:GetAttribute("State")), tostring(c.model:GetAttribute("Count")), tostring(c.model:GetAttribute("Gold"))) end
		local function place(who, at) return ask(who, "place", at) end
		local function nearChest(who, c) return place(who, c.anchor.Position + Vector3.new(4, 3, 0)) end
		-- 진짜 저장소에 적힌 골드 (읽기만. 같은 칸을 바로 다시 읽으면 옛 값이 올 수 있어 맞을 때까지 다시 봄)
		local function saved(who, want)
			local value
			hold(function()
				local st, rec = Store.peekSlot(id[who], slot[who])
				if st ~= "ok" then value = st return true end
				local s = rec and rec.data and rec.data.sections
				value = s and s.currency and s.currency.gold
				if value == want then return true end
				task.wait(2) return false
			end, 20)
			return value
		end
		local function die(victim, killer)
			local c = victim.Character
			for _, x in c:GetChildren() do if x:IsA("ForceField") then x:Destroy() end end
			if killer then p:SetAttribute("Level", minLevel) q:SetAttribute("Level", minLevel) task.wait(0.4) Dealer.deal(killer, c.Humanoid, 1e8) else c.Humanoid.Health = 0 end
			task.wait(0.5)
			return c.Humanoid.Health <= 0
		end
		local function fight() place(q, FIGHT + Vector3.new(12, 0, 0)) place(p, FIGHT) end
		local function back(who, old) hold(function() return who.Character ~= old and ready(who) end, 12) task.wait(1.5) end
		local function revive(who) local old = who.Character local said = ask(who, "revive") back(who, old) return said end
		local function reload(who) local old = who.Character Report.reopen(who) who:LoadCharacter() back(who, old) end
		local function open(who, c) local r = ask(who, "open", c.id) if r and not r.opened then _G.TmpOpen(c, who) task.wait(0.6) local r2 = ask(who, "window") r2.by = "서버로 대신 엶" return r2 end return r end
		local function show(r) return r and ("%s, 창 '%s', 골드 칸 %s"):format(r.by or "?", tostring(r.count), tostring(r.gold)) or "응답 없음" end

		if CASE == "골드" then
			-- 1. 무엇을 번 골드로 세나, 저장할 때 빼고 적나
			Inventory.takeUnsecured(p) Inventory.takeUnsecured(q)
			Currency.add(p, "gold", 1000)
			drop(p, 50, "ContractReward")
			check("의뢰·지급 골드는 번 골드로 안 셈", RaidGold.atRisk(p) == 0, RaidGold.atRisk(p))
			local base = gold(p)
			drop(p, 200) drop(p, 100, "BuildingLoot")
			check("몬스터·건물 골드는 셈, 지갑에도 바로 보임", RaidGold.atRisk(p) == 300 and gold(p) == base + 300, ("%d, 지갑 +%d"):format(RaidGold.atRisk(p), gold(p) - base))
			Data.saveNow(p)
			local s = saved(p, base)
			check("레이드 중 저장에는 번 골드를 빼고 적음", s == base, ("저장 %s, 들어올 때 %d"):format(tostring(s), base))

			-- 2. 골드만 있는 채 PvP 죽음 → 부활
			fight()
			local sum = gold(p) + gold(q)
			local tw = os.clock()
			check("다른 플레이어에게 쓰러짐 (골드만)", die(p, q))
			local c = chest()
			check("죽는 순간 번 골드가 빠짐", gold(p) == base and p.Character:GetAttribute("GoldLost") == 300, ("지갑 %+d, 속성 %s"):format(gold(p) - base, tostring(p.Character:GetAttribute("GoldLost"))))
			check("전리품이 없어도 잠긴 상자가 생김", chests() == 1 and c and c.state == "sealed", c and tag(c))
			nearChest(q, c) _G.TmpOpen(c, q)
			check("고르는 동안 죽인 사람도 못 엶", next(c.viewers) == nil, waitSaw(q, tw, "아직 결정 중", 3))
			local line = ask(p, "goldline")
			check("죽음 화면에 잃은 골드 줄", type(line) == "string" and line:find("300") ~= nil and line:find("잃은 골드") ~= nil, line)
			tw = os.clock()
			check("부활 됨", revive(p) == true)
			check("부활해도 골드는 안 돌아옴", gold(p) == base, ("지갑 %+d"):format(gold(p) - base))
			check("상자는 남고 골드만 들어 있음", chests() == 1 and c.state == "owned" and c.gold == 300 and #c.entries == 0, tag(c))
			local told = waitSaw(q, tw, "골드는 가방에")
			check("죽인 사람에게 알림", told ~= nil, told)
			tw = os.clock() nearChest(p, c) _G.TmpOpen(c, p)
			told = waitSaw(p, tw, "파티만", 6)
			check("먼저 여는 시간에는 본인이 못 엶", c.viewers[p] == nil and told ~= nil, told)
			place(p, FIGHT + Vector3.new(-40, 0, 0))

			-- 3. 두 번째: 바로 꺼내기 (먼저 여는 시간 안에) + 골드 획득 특성 안 곱함 + 빠르게 여러 번
			q:SetAttribute("StatGoldMult", 1.5)
			if c.state == "gone" or not c.model.Parent then add("   상자가 먼저 사라짐") end
			local before = gold(q)
			local r = open(q, c)
			check("죽인 사람은 창을 엶, 골드 칸 보임", r and r.opened and r.gold, show(r))
			ask(q, "take", c.id, 0, 4) task.wait(0.6)
			check("빠르게 네 번 눌러도 한 번만, 특성 1.5배 안 곱함", gold(q) == before + 300, ("%+d"):format(gold(q) - before))
			check("다 꺼내면 상자가 사라짐", chests() == 0)
			check("두 사람 골드 합계 그대로", gold(p) + gold(q) == sum, ("%+d"):format(gold(p) + gold(q) - sum))
			check("꺼낸 골드도 꺼낸 사람이 죽으면 잃을 골드", RaidGold.atRisk(q) == 300, RaidGold.atRisk(q))
			q:SetAttribute("StatGoldMult", nil)

			-- 4. 부활 뒤 또 죽으면 더 안 빠짐 / 누구나 여는 때 본인은 거절 / 지갑이 거의 찼을 때
			fight() die(p, q)
			check("부활 뒤 바로 다시 죽으면 더 안 빠지고 상자 없음", gold(p) == base and chests() == 0, ("지갑 %+d, 상자 %d"):format(gold(p) - base, chests()))
			revive(p)
			drop(p, 120) fight() die(p, q) revive(p)
			c = chest()
			hold(function() return c.state == "public" end, 16)
			check("먼저 여는 시간이 지나면 누구나", c.state == "public" and c.gold == 120, tag(c))
			tw = os.clock() nearChest(p, c) r = open(p, c)
			ask(p, "take", c.id, 0, 1)
			told = waitSaw(p, tw, "되찾을 수 없")
			check("본인은 자기 골드를 못 꺼냄", r and r.opened and gold(p) == base and c.gold == 120 and told ~= nil, told)
			place(p, FIGHT + Vector3.new(-40, 0, 0))
			local extra = 999999999 - gold(q) - 50
			Currency.add(q, "gold", extra)
			nearChest(q, c) r = open(q, c) before = gold(q) tw = os.clock()
			ask(q, "take", c.id, 0, 1) task.wait(0.4)
			check("지갑이 거의 찼으면 들어간 만큼만", gold(q) == before + 50 and c.gold == 70 and chests() == 1, ("%+d, 상자에 %d"):format(gold(q) - before, c.gold))
			ask(q, "take", c.id, 0, 1)
			told = waitSaw(q, tw, "더 들 수 없")
			check("지갑이 꽉 차면 안내", told ~= nil and c.gold == 70, told)
			Currency.spend(q, "gold", extra) before = gold(q)
			ask(q, "take", c.id, 0, 1) task.wait(0.4)
			check("자리가 나면 나머지를 꺼냄", gold(q) == before + 70 and chests() == 0, ("%+d"):format(gold(q) - before))

			-- 5. 아이템 + 골드로 죽고 마을로
			drop(p, 100) loot(p) fight()
			tw = os.clock() _G.TmpSent[p] = nil
			local bagBefore = bag(p)
			die(p, q) c = chest()
			ask(p, "leave") task.wait(0.4)
			check("마을로: 상자에 아이템과 골드", c.state == "owned" and c.gold == 100 and #c.entries == 1, tag(c))
			check("마을로: 전리품 비고 가방 그대로, 마을로 보냄", #Inventory.getUnsecured(p) == 0 and bag(p) == bagBefore and _G.TmpSent[p] == 1, ("보냄 %s"):format(tostring(_G.TmpSent[p])))
			local rec = _G.TmpReportSave(p)
			check("결과 기록: 사망, 잃은 골드 520 (300+120+100)", rec.result == "killed" and rec.goldLost == 520 and rec.killer == q.DisplayName and #rec.items == 1, ("%s, 잃은 %s, 가진 %s, %s, 아이템 %d"):format(rec.result, tostring(rec.goldLost), tostring(rec.gold), tostring(rec.killer), #rec.items))
			nearChest(q, c) r = open(q, c) before = gold(q)
			local had = #Inventory.getUnsecured(q) Inventory.setBagSlots(q, 999)
			local key = c.entries[1] and c.entries[1].key
			ask(q, "take", c.id, 0, 1) task.wait(0.3) ask(q, "take", c.id, key, 1) task.wait(0.4)
			check("골드 먼저, 아이템 나중에 꺼냄 → 상자 사라짐", gold(q) == before + 100 and #Inventory.getUnsecured(q) == had + 1 and chests() == 0, show(r))
			reload(p)

			-- 6. 죽인 사람이 없으면 골드는 사라짐 (예전에 죽인 사람이 있어도)
			drop(p, 200) fight() die(p)
			check("혼자 죽음(골드만): 상자 없음, 골드 사라짐", chests() == 0 and gold(p) == base, ("상자 %d, 지갑 %+d"):format(chests(), gold(p) - base))
			revive(p)
			drop(p, 60) loot(p) fight() before = gold(q)
			die(p) c = chest() ask(p, "leave") task.wait(0.4)
			check("혼자 죽음(아이템+골드): 상자에는 아이템만", c.state == "public" and c.gold == 0 and #c.entries == 1 and gold(p) == base and gold(q) == before, tag(c))
			c.model:Destroy() reload(p)

			-- 7. 탈출구로 나감 (진짜 구역 10초) → 이동이 늦어 10초가 지남
			drop(p, 150) loot(p) bagBefore = bag(p) finished[p] = {} _G.TmpSent[p] = nil
			place(p, EXIT)
			local counted = hold(function() return p:GetAttribute("ExtractEndsAt") ~= nil end, 4)
			local out = hold(function() return (_G.TmpSent[p] or 0) > 0 end, 14)
			local left = os.clock()
			check("탈출구에서 10초 뒤 탈출", counted and out)
			rec = _G.TmpReportSave(p)
			check("탈출: 기록 성공 한 번, 아이템 가방으로", rec.result == "escaped" and rec.reason == nil and #finished[p] == 1 and bag(p) == bagBefore + 1 and #Inventory.getUnsecured(p) == 0, ("%s %s, %d번, 가방 %+d"):format(rec.result, tostring(rec.reason), #finished[p], bag(p) - bagBefore))
			s = saved(p, base + 150)
			check("탈출하면 번 골드까지 저장", s == base + 150, ("저장 %s, 기대 %d"):format(tostring(s), base + 150))
			place(p, FIGHT)
			-- 떠나는 중(10초)에는 다시 눌러도 무시, 지나면 다시 됨
			local use = _G.TmpPortalUse["TownPortal_" .. p.Name]
			local early = os.clock() - left
			if early < 9 then _G.TmpSent[p] = nil use(p) check("떠나는 중에는 포탈을 다시 눌러도 무시", _G.TmpSent[p] == nil, ("%.1f초"):format(early)) else check("떠나는 중에는 포탈을 다시 눌러도 무시", loot(p) == 0, "늦어서 줍기 잠금으로 봄") end
			hold(function() return os.clock() - left > 10.6 end, 14)
			check("10초 지나면 줍기 풀림", loot(p) == 1)
			drop(p, 40)
			fight() die(p, q)
			check("이동이 늦어 이어서 하다 죽으면 그 뒤에 번 것만 잃음", gold(p) == base + 150 and p.Character:GetAttribute("GoldLost") == 40, ("지갑 %+d, 잃은 %s"):format(gold(p) - base, tostring(p.Character:GetAttribute("GoldLost"))))
			revive(p) Inventory.takeUnsecured(p)
			c = chest() if chests() > 0 then nearChest(q, c) open(q, c) ask(q, "take", c.id, 0, 1) task.wait(0.3) end
			task.wait(3.5) -- 방금 때렸으면 포탈을 못 쓴다
			p:SetAttribute("X", nil) _G.TmpSent[p] = nil use(p)
			check("다시 포탈로 나갈 수 있음", (_G.TmpSent[p] or 0) == 1)
			hold(function() return os.clock() - left > 1e9 end, 10.8)

			-- 8. 고르는 중에 접속 끊김
			local qSafe = gold(q) - RaidGold.atRisk(q)
			local qRisk = RaidGold.atRisk(q)
			Inventory.takeUnsecured(q) loot(q) drop(q, 80) fight() die(q, p) c = chest()
			check("반대로 죽여도 같음 (꺼낸 골드까지 잃음)", gold(q) == qSafe and c.state == "sealed", ("잃은 %s = %d + 80"):format(tostring(q.Character:GetAttribute("GoldLost")), qRisk))
			local wasQ = q
			q:Kick("시험") hold(function() return c.state == "owned" end, 8)
			check("고르는 중 끊기면 상자가 열림 (아이템+골드)", c.state == "owned" and c.gold == qRisk + 80 and #c.entries == 1, tag(c))
			s = saved(wasQ, qSafe)
			check("끊긴 사람 저장 골드 = 빼앗긴 뒤 값", s == qSafe, ("저장 %s, 기대 %d"):format(tostring(s), qSafe))
			local pSafe = gold(p)
			nearChest(p, c) open(p, c) ask(p, "take", c.id, 0, 1) task.wait(0.4)
			drop(p, 90)
			check("꺼낸 골드 + 새로 번 골드", gold(p) == pSafe + qRisk + 80 + 90 and RaidGold.atRisk(p) == qRisk + 170, RaidGold.atRisk(p))

			-- 9. 살아 있는데 게임을 끔
			reload(p) -- 결과 기록을 비워 끊김으로 적히게
			rec = _G.TmpReportSave(p)
			check("끄면 남을 기록: 실종, 골드 잃음", rec.result == "mia" and rec.goldLost ~= nil and rec.goldLost >= qRisk + 170, ("%s, 잃은 %s"):format(rec.result, tostring(rec.goldLost)))
			p:Kick("시험")
			s = saved(p, pSafe)
			check("레이드 중 끄면 저장 골드 = 안 번 값", s == pSafe, ("저장 %s, 기대 %d (번 %d)"):format(tostring(s), pSafe, qRisk + 170))
			return
		end

		-- 시간 끝 --------------------------------------------------------------
		local function endIn(sec) workspace:SetAttribute("DungeonCloseAt", GameClock.serverNow() + sec) end
		local start, startQ = gold(p), gold(q)
		Inventory.takeUnsecured(p) Inventory.takeUnsecured(q)
		drop(p, 150) loot(p) drop(q, 70) loot(q)
		local bagP, bagQ = bag(p), bag(q)

		if CASE == "시간부활" then
			GameClock.pause("TmpTest") endIn(1.5) task.wait(4)
			check("보스 연출로 멈춘 동안에는 안 끝남", not TimeUp.isOver())
			endIn(600) GameClock.resume("TmpTest") task.wait(1)
			check("풀린 뒤에도 남은 시간이 있으면 안 끝남", not TimeUp.isOver())
			fight() die(q, p)
			local c = chest()
			check("고르는 중 준비: 골드 빠지고 전리품은 아직", gold(q) == startQ and #Inventory.getUnsecured(q) == 1 and c.state == "sealed")
			ask(p, "place", EXIT)
			local counting = hold(function() return p:GetAttribute("ExtractEndsAt") ~= nil end, 4)
			_G.TmpSent = {}
			local tw = os.clock() endIn(1.5)
			check("시간이 끝남", hold(TimeUp.isOver, 8), ("탈출구에서 세는 중 %s"):format(tostring(counting)))
			task.wait(2)
			local rec = _G.TmpReportSave(p)
			check("산 사람: 성공 기록 한 번 (시간 끝)", rec.result == "escaped" and rec.reason == "timeout" and #finished[p] == 1, ("%s/%s, %d번, 골드 %s, 잃은 %s"):format(rec.result, tostring(rec.reason), #finished[p], tostring(rec.gold), tostring(rec.goldLost)))
			check("산 사람: 전리품이 가방으로, 골드 그대로", bag(p) == bagP + 1 and #Inventory.getUnsecured(p) == 0 and gold(p) == start + 150, ("가방 %+d, 지갑 %+d"):format(bag(p) - bagP, gold(p) - start))
			check("산 사람: 마을로 보냄, 탈출구 숫자 사라짐", (_G.TmpSent[p] or 0) >= 1 and p:GetAttribute("ExtractEndsAt") == nil, _G.TmpSent[p])
			check("고르던 사람: 아직 아무 일도 없음", #finished[q] == 0 and #Inventory.getUnsecured(q) == 1 and _G.TmpSent[q] == nil and c.state == "sealed")
			check("끝난 뒤 줍기 안 됨", Inventory.addUnsecured(p, itemId, 1) == 0)
			local h = p.Character.Humanoid local hp = h.Health
			Dealer.deal(q, h, 1e8) h:TakeDamage(1e8) task.wait(0.3)
			check("끝난 뒤 다치지 않음", h.Health >= hp and h.Health > 0, ("체력 %.0f → %.0f"):format(hp, h.Health))
			check("부활 됨", revive(q) == true)
			hold(function() return #finished[q] > 0 end, 6) task.wait(1)
			rec = _G.TmpReportSave(q)
			check("부활한 사람: 성공 기록 한 번, 잃은 골드 70", rec.result == "escaped" and rec.reason == "timeout" and #finished[q] == 1 and rec.goldLost == 70, ("%s/%s, %d번, 잃은 %s"):format(rec.result, tostring(rec.reason), #finished[q], tostring(rec.goldLost)))
			check("부활한 사람: 전리품이 가방으로, 골드는 안 돌아옴", bag(q) == bagQ + 1 and gold(q) == startQ, ("가방 %+d, 지갑 %+d"):format(bag(q) - bagQ, gold(q) - startQ))
			check("부활한 사람: 마을로 보냄", (_G.TmpSent[q] or 0) >= 1, _G.TmpSent[q])
			-- 남은 골드 상자: 아무도 못 연다
			nearChest(p, c) _G.TmpOpen(c, p) task.wait(0.3)
			check("끝난 뒤 상자는 아무도 못 엶", next(c.viewers) == nil and gold(p) == start + 150, tag(c))
			local told = waitSaw(p, tw, "시간이 다 됐습니다", 25)
			check("안내가 한국어로 뜸 (산 사람)", told ~= nil, told)
			told = waitSaw(q, tw, "시간이 다 됐습니다", 20)
			check("안내가 한국어로 뜸 (부활한 사람)", told ~= nil, told)
			check("기록은 끝까지 한 번씩, 이동은 되풀이", #finished[p] == 1 and #finished[q] == 1 and _G.TmpSent[p] >= 2, ("이동 %d/%d"):format(_G.TmpSent[p], _G.TmpSent[q]))
			local s, s2 = saved(p, start + 150), saved(q, startQ)
			check("저장된 골드 (산 사람 +150)", s == start + 150, ("저장 %s, 기대 %d"):format(tostring(s), start + 150))
			check("저장된 골드 (부활한 사람 그대로)", s2 == startQ, ("저장 %s, 기대 %d"):format(tostring(s2), startQ))
		else
			fight() die(q, p)
			local died = os.clock()
			local c = chest()
			_G.TmpSent = {}
			ask(p, "place", EXIT)
			check("시간이 끝나기 직전에 탈출구로 나감", hold(function() return (_G.TmpSent[p] or 0) > 0 end, 14), ("죽은 뒤 %.1f초"):format(os.clock() - died))
			local left = os.clock() endIn(0.5)
			check("시간이 끝남 (떠나는 중)", hold(TimeUp.isOver, 5))
			check("고르던 사람: 아직 아무 일도 없음", #finished[q] == 0 and #Inventory.getUnsecured(q) == 1 and _G.TmpSent[q] == nil)
			-- 아무것도 안 고름 → 카운트다운 끝 → 원래대로 전리품을 잃음
			hold(function() return #finished[q] > 0 end, 20) task.wait(1)
			local rec = _G.TmpReportSave(q)
			check("카운트다운 끝: 사망 기록 한 번", rec.result == "killed" and #finished[q] == 1 and rec.goldLost == 70 and #rec.items == 1, ("%s, 죽은 뒤 %.1f초, 잃은 %s"):format(rec.result, os.clock() - died, tostring(rec.goldLost)))
			check("카운트다운 끝: 전리품·골드 잃음, 마을로 보냄", #Inventory.getUnsecured(q) == 0 and bag(q) == bagQ and gold(q) == startQ and (_G.TmpSent[q] or 0) >= 1, ("가방 %+d, 지갑 %+d, 보냄 %s"):format(bag(q) - bagQ, gold(q) - startQ, tostring(_G.TmpSent[q])))
			hold(function() return os.clock() - left > 12 end, 14)
			rec = _G.TmpReportSave(p)
			check("먼저 나간 사람: 기록은 그대로 한 번 (시간 끝 아님)", rec.result == "escaped" and rec.reason == nil and #finished[p] == 1, ("%s/%s, %d번"):format(rec.result, tostring(rec.reason), #finished[p]))
			check("먼저 나간 사람: 전리품·골드 그대로", bag(p) == bagP + 1 and gold(p) == start + 150, ("가방 %+d, 지갑 %+d"):format(bag(p) - bagP, gold(p) - start))
			check("10초가 지나도 줍기는 잠긴 채, 이동은 되풀이", Inventory.addUnsecured(p, itemId, 1) == 0 and _G.TmpSent[p] >= 2, _G.TmpSent[p])
			nearChest(p, c) _G.TmpOpen(c, p) task.wait(0.3)
			check("끝난 뒤 열린 상자도 아무도 못 엶", next(c.viewers) == nil, tag(c))
			local s, s2 = saved(p, start + 150), saved(q, startQ)
			check("저장된 골드 (나간 사람 +150)", s == start + 150, ("저장 %s, 기대 %d"):format(tostring(s), start + 150))
			add(("   쓰러진 사람 저장 골드 %s (들어올 때 %d)"):format(tostring(s2), startQ))
		end
	end)
	if not ok then add("시험 스크립트 오류 " .. tostring(e)) end
	add("확인한 줄 " .. done .. "/" .. TOTAL)
	add("--- 오류 " .. #errs) for _, x in errs do add(x) end
	print("PGT|골드 시험|end")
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
local WANT = { "아직 결정 중", "골드는 가방에", "파티만", "되찾을 수 없", "더 들 수 없", "시간이 다 됐" }
local function look(x)
	if not x:IsA("TextLabel") then return end
	local last
	local function report() local t = x.Text if t ~= last then last = t for _, w in WANT do if t:find(w, 1, true) then remote:FireServer("seen", t) break end end end end
	x:GetPropertyChangedSignal("Text"):Connect(report) report()
end
local gui = me:WaitForChild("PlayerGui")
gui.DescendantAdded:Connect(look) for _, x in gui:GetDescendants() do look(x) end
local function window()
	local v = gui:FindFirstChild("DeathChestView")
	local count = v and v:FindFirstChild("Count", true)
	return { opened = v ~= nil, count = count and count.Text, gold = v ~= nil and v:FindFirstChild("Gold", true) ~= nil }
end
remote.OnClientEvent:Connect(function(mode, a, b, n)
	local c = me.Character
	if mode == "place" then
		local root = c:WaitForChild("HumanoidRootPart")
		for _ = 1, 15 do root.CFrame = CFrame.new(a) root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
		task.wait(0.3) remote:FireServer("ok", true)
	elseif mode == "revive" or mode == "leave" then
		local r = RS.Remotes.RaidDeathChoice:InvokeServer(mode) remote:FireServer("ok", r)
	elseif mode == "goldline" then -- 죽음 화면의 잃은 골드 줄 (버튼과 함께 5.5초 뒤에 뜬다)
		local t0, line = os.clock(), nil
		repeat task.wait(0.1) line = gui:FindFirstChild("GoldLost", true) until line or os.clock() - t0 > 9
		task.wait(0.6) remote:FireServer("ok", line and line.Text or false)
	elseif mode == "open" then -- 진짜 E 키 프롬프트를 누른다
		local model, prompt local t0 = os.clock()
		repeat
			for _, m in workspace:FindFirstChild("DeathChests") and workspace.DeathChests:GetChildren() or {} do if m:GetAttribute("ChestId") == a then model = m end end
			prompt = model and model:FindFirstChild("OpenPrompt", true)
			task.wait(0.1)
		until (prompt and prompt.Enabled) or os.clock() - t0 > 4
		if prompt then prompt:InputHoldBegin() task.wait(0.2) prompt:InputHoldEnd() end
		t0 = os.clock() repeat task.wait(0.1) until window().opened or os.clock() - t0 > 2
		local r = window() r.by = "E 키" remote:FireServer("ok", r)
	elseif mode == "window" then
		remote:FireServer("ok", window())
	elseif mode == "take" then
		for _ = 1, n or 1 do RS.Remotes.DeathChest:FireServer("take", a, b) end
		remote:FireServer("ok", true)
	end
end)
]==]
	temp(client, SPS)
	return STS:ExecuteMultiplayerTestAsync(2, "raidgold")
end)
for _, x in temps do x:Destroy() end
return (ok and "끝\n" or "실패\n") .. tostring(result)
