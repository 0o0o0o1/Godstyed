-- 미리 해 보기: 새 Source 를 _G.RevivePatch 에만 둔다. 맵은 고치지 않는다
local S, C, R = game.ServerScriptService.Services, game.StarterPlayer.StarterPlayerScripts.Controllers, game.ReplicatedStorage.Shared
local fails, plan = {}, {}
local function edit(m, list)
	local s = m.Source
	for i, e in list do
		local a, b = s:find(e[1], 1, true)
		if e.to and a then local c, d = s:find(e.to, b + 1, true) b = if c then c - 1 else nil end
		if not a or not b or s:find(e[1], (e.to and a + 1 or b + 1), true) then table.insert(fails, m.Name .. " #" .. i) continue end
		s = s:sub(1, a - 1) .. e[2] .. s:sub(b + 1)
	end
	table.insert(plan, { m = m, old = m.Source, new = s })
end
edit(S.Raid, {
	{ "-- 전리품 칸(Unsecured)은 Inventory 서비스.", "-- 부활 (2026-12-24 사용자): 파티원까지 모든 사람과 먼 자리로, 마을 포탈 없음. 쓰러진 자리에 표시가 뜬다 (DeathChest.revived)\n-- 도착 포탈은 처음 도착할 때만 생기고 본인과 파티원만 쓴다. 탈출구는 누구나\n-- 맵 밖으로 떨어지면 되돌리는 것은 FallRescue (모든 맵 공통)\n-- 전리품 칸(Unsecured)은 Inventory 서비스." },
	{ "local Analytics = require(script.Parent.Analytics)\n", "local Analytics = require(script.Parent.Analytics)\nlocal FallRescue = require(script.Parent.FallRescue)\n" },
	{ "(지금 캐릭터가 서버에 처음 도착한 것. 도착 연출만큼 보호·포탈을 늘린다)", "(지금 캐릭터가 서버에 처음 도착한 것. 이때만 마을 포탈을 두고, 도착 연출만큼 보호를 늘린다)" },
	{ "local pendingDeath = {} -- [Player] = { chest } 죽고 부활/마을을 고르는 중 (chest는 전리품이 없으면 nil)", "local pendingDeath = {} -- [Player] = { chest, position } 죽고 부활/마을을 고르는 중 (chest는 전리품이 없으면 nil, position은 쓰러진 자리)" },
	{ "-- 맵 밖 추락 구조:", "-- 지금 같은 파티인가. 전투(PartyUtil)와 같은 기준이라 파티를 나가면 바로 남이다\nlocal function isAlly(a: Player, b: Player): boolean\n\tlocal members = PartyService.get(a)\n\treturn members ~= nil and table.find(members, b) ~= nil\nend\n\n", to = "local function sendToTown(player: Player)" },
	{ "\tif outcome == \"revive\" then\n\t\tDeathChest.discard(pending.chest, player)", "\tif outcome == \"revive\" then\n\t\tDeathChest.revived(pending.chest, player, pending.position)" },
	{ "\t\t\tlocal safe = lastSafe[player]\n\t\t\tif safe and (not root or position.Y < safe.Y - FALL_DEPTH) then", "\t\t\tlocal safe = FallRescue.get(player)\n\t\t\tif safe and (not root or position.Y < safe.Y - FallRescue.DEPTH) then" },
	{ "pendingDeath[player] = { chest = chest }", "pendingDeath[player] = { chest = chest, position = position }" },
	{ "-- 최근에 때렸으면 못 간다 (맞기만 한 것은 괜찮다)\nlocal function newPortal(groundAt: Vector3, lookAt: Vector3, name: string): Model?", "-- 최근에 때렸으면 못 간다 (맞기만 한 것은 괜찮다)\n-- owner를 주면(도착 포탈) 그 사람과 지금 파티원만 쓴다. 파티가 없어져도 본인은 늘 된다\nlocal function newPortal(groundAt: Vector3, lookAt: Vector3, name: string, owner: Player?): Model?" },
	{ "\t\tif CombatState.attackedRecently(player) then\n\t\t\tInventoryService.warn(player, \"You can't escape right after attacking.\")", "\t\tif owner and player ~= owner and not isAlly(owner, player) then\n\t\t\tInventoryService.warn(player, (\"Only %s's party can use this portal.\"):format(owner.DisplayName))\n\t\telseif CombatState.attackedRecently(player) then\n\t\t\tInventoryService.warn(player, \"You can't escape right after attacking.\")" },
	{ "-- 같은 편인가 (파티가 다시 맺어졌거나,", "", to = "-- 대상 플레이어에게 적이 있는 위치들:" },
	{ "-- 대상 플레이어에게 적이 있는 위치들: 다른 플레이어 캐릭터 + 방금 다른 사람에게 골라 준 자리\nlocal function enemyPositions(arriving: Player): { Vector3 }\n\tlocal positions = {}\n", "-- 도착할 때 피할 사람들의 위치: 다른 플레이어 캐릭터 + 방금 다른 사람에게 골라 준 자리.\n-- 처음 도착할 때는 파티원을 빼고, 부활할 때는 파티원도 피한다 (2026-12-24 사용자: 사람이 없는 자리에서 부활)\nlocal function peopleToAvoid(arriving: Player): { Vector3 }\n\tlocal positions = {}\n\tlocal reviving = arrived[arriving]\n\tlocal function ignored(other: Player): boolean\n\t\treturn other == arriving or (not reviving and isAlly(arriving, other))\n\tend\n" },
	{ "\t\tif player == arriving or isAlly(arriving, player) then", "\t\tif ignored(player) then" },
	{ "\t\t\tif reservation.player ~= arriving and not isAlly(arriving, reservation.player) then", "\t\t\tif not ignored(reservation.player) then" },
	{ "\treservations = kept\n\treturn positions\nend\n", "\treservations = kept\n\treturn positions\nend\nRaid.peopleToAvoid = peopleToAvoid -- 도착 자리를 직접 고르는 맵 서비스용 (Godwound)\n" },
	{ "\tlocal enemies = enemyPositions(arriving)", "\tlocal people = peopleToAvoid(arriving)" },
	{ "\t\tfor _, position in enemies do", "\t\tfor _, position in people do" },
	{ "\tlocal spot = pool[rng:NextInteger(1, #pool)]\n\ttable.insert(reservations, { player = arriving, position = spot, at = os.clock() })\n\treturn spot", "\treturn pool[rng:NextInteger(1, #pool)]" },
	{ "\t\t\tlocal spot = groundBelow(anchor + offset)\n\t\t\ttable.insert(reservations, { player = arriving, position = spot, at = os.clock() })\n\t\t\treturn spot", "\t\t\treturn groundBelow(anchor + offset)" },
	{ "-- 도착한 자리 앞에 마을행 포탈을 둔다. 플레이어마다 하나, 들어오자마자 돌아갈 수 있도록 잠깐만 둔다", "-- 처음 도착한 자리 앞에 마을행 포탈을 둔다. 들어오자마자 돌아갈 수 있도록 잠깐만, 본인과 파티원만 쓴다" },
	{ "spot, \"TownPortal_\" .. player.Name)", "spot, \"TownPortal_\" .. player.Name, player)" },
	{ "RaidConfig.ARRIVAL_PORTAL_LIFETIME + (if firstArrival[player] then map.arrivalCinematic or 0 else 0)", "RaidConfig.ARRIVAL_PORTAL_LIFETIME + (map.arrivalCinematic or 0)" },
	{ "-- 캐릭터가 생길 때마다 도착 자리로 옮기고 포탈과 보호를 붙인다", "-- 캐릭터가 생길 때마다 도착 자리로 옮기고 보호를 붙인다. 마을 포탈은 처음 도착할 때만" },
	{ "local function placeOnArrival(player: Player, character: Model)\n\tlastSafe[player], safeCandidate[player] = nil, nil\n", "local function placeOnArrival(player: Player, character: Model)\n" },
	{ "\tlocal spot = (arrivalFinder or defaultArrival)(player)\n", "\tlocal spot = (arrivalFinder or defaultArrival)(player)\n\tif spot then\n\t\ttable.insert(reservations, { player = player, position = spot, at = os.clock() })\n\tend\n" },
	{ "\tlastSafe[player] = spot\n\tplaceArrivalPortal(player, spot)\n", "\tFallRescue.set(player, spot)\n\tif firstArrival[player] then\n\t\tplaceArrivalPortal(player, spot)\n\tend\n" },
	{ "\t\tlastSafe[player], safeCandidate[player] = spot, nil\n", "\t\tFallRescue.set(player, spot)\n" },
	{ "\t\tlastSafe[player], safeCandidate[player] = nil, nil\n", "" },
	{ "\t\t\t-- 한쪽에서 오류가 나도 다른 쪽(탈출 판정)은 계속 돌게\n\t\t\tfor _, step in { updateExtraction, updateFallRescue } do\n\t\t\t\tlocal ok, err = pcall(step)\n\t\t\t\tif not ok then\n\t\t\t\t\twarn(\"[Raid] \" .. tostring(err))\n\t\t\t\tend\n\t\t\tend\n", "\t\t\tlocal ok, err = pcall(updateExtraction) -- 오류가 나도 탈출 판정은 계속 돌게\n\t\t\tif not ok then\n\t\t\t\twarn(\"[Raid] \" .. tostring(err))\n\t\t\tend\n" },
})
edit(S.Raid.DeathChest, {
	{ "-- 단계 전환은 Raid가 부른다: seal(죽은 사람, 위치) → discard(chest)(부활) 또는", "-- 단계 전환은 Raid가 부른다: seal(죽은 사람, 위치) → revived(chest, 죽은 사람, 위치)(부활) 또는" },
	{ "--   서버 → 클라이언트: (\"open\", id, view) / (\"update\", id, view) / (\"close\", id)\n", "--   서버 → 클라이언트: (\"open\", id, view) / (\"update\", id, view) / (\"close\", id)\n--     (\"revived\", 쓰러졌던 자리의 땅, 이름) 모두에게. 어디로 살아났는지는 보내지 않는다 (표시는 DeathChestController.ReviveFx)\n" },
	{ "-- 부활했다 (또는 담을 것 없이 끝났다): 상자를 지운다. 킬러 보상 없음", "-- 상자를 지운다 (부활했거나 담을 것 없이 끝났다). 킬러 보상 없음" },
	{ "-- 마을로 갔다: 전리품 칸에서 꺼낸 아이템을 담고 연다.", "-- 부활했다: 상자를 지우고 쓰러졌던 자리에 표시를 남긴다 (모두의 화면). 쓰러뜨린 사람에게는 따로 알린다. yield 없음\nfunction DeathChest.revived(chest, victim: Player, position: Vector3)\n\tlocal killer = (chest and chest.killerOverride) or killerOf[victim]\n\tif killer and killer ~= victim and killer.Parent then\n\t\tInventoryService.warn(killer, (\"%s, who you took down, has revived.\"):format(victim.DisplayName))\n\tend\n\t(remote :: RemoteEvent):FireAllClients(\"revived\", groundBelow(position), victim.DisplayName)\n\tDeathChest.discard(chest, victim)\nend\n\n-- 마을로 갔다: 전리품 칸에서 꺼낸 아이템을 담고 연다." },
})
edit(S.Godwound, {
	{ "local GodwoundConfig = require(ReplicatedStorage.Shared.Config.GodwoundConfig)\n", "local GodwoundConfig = require(ReplicatedStorage.Shared.Config.GodwoundConfig)\nlocal RaidConfig = require(ReplicatedStorage.Shared.Config.RaidConfig)\n" },
	{ "local function findArrivalSpot(): Vector3?\n\tlocal half = Gen.SIZE / 2\n", "-- people: 피할 사람들의 위치 (Raid.peopleToAvoid). 모두와 SAFE_DISTANCE 이상 떨어진 자리, 없으면 찾은 것 중 가장 먼 자리\nlocal function findArrivalSpot(people: { Vector3 }): Vector3?\n\tlocal half = Gen.SIZE / 2\n\tlocal best, bestDistance = nil, -1\n" },
	{ "\t\t\treturn candidate -- 폐허 벽 안이나 사람 위에 내리지 않게 주변이 비어 있는 곳만\n\t\tend\n\tend\n\treturn nil -- 못 찾으면 스폰 자리에 그대로 둔다", "\t\t\t-- 여기까지 온 자리는 주변이 비어 있다 (폐허 벽 안에 내리지 않게)\n\t\t\tlocal nearest = math.huge\n\t\t\tfor _, position in people do\n\t\t\t\tnearest = math.min(nearest, (position - candidate).Magnitude)\n\t\t\tend\n\t\t\tif nearest >= RaidConfig.SPAWN.SAFE_DISTANCE then\n\t\t\t\treturn candidate\n\t\t\tend\n\t\t\tif nearest > bestDistance then\n\t\t\t\tbest, bestDistance = candidate, nearest\n\t\t\tend\n\t\tend\n\tend\n\treturn best -- 못 찾으면 nil: 스폰 자리에 그대로 둔다" },
	{ "\tRaid.setArrivalFinder(function()\n", "\tRaid.setArrivalFinder(function(player)\n" },
	{ "\t\treturn findArrivalSpot()\n", "\t\treturn findArrivalSpot(Raid.peopleToAvoid(player))\n" },
})
edit(S.Party.PartyLogic, {
	{ "-- 파티에서 뺀다. 파티장이 빠지면 남은 사람이 파티장, 아무도 없으면 파티가 없어진다.\n", "-- 파티에서 뺀다. 파티장이 빠지면 남은 사람이 파티장, 한 명만 남으면 파티가 없어진다 (2026-12-24 사용자).\n-- 그때도 party.members에는 남은 사람이 들어 있다 (부르는 쪽이 알림을 보낸다)\n" },
	{ "\t\tparty.leader = party.members[1]\n\tend\n\treturn dropInvite(state, state.outgoing[member])\nend\n\n-- 파티장만. 파티원 목록과", "\t\tparty.leader = party.members[1]\n\tend\n\tif #party.members == 1 then\n\t\tstate.byMember[party.members[1]] = nil\n\tend\n\treturn dropInvite(state, state.outgoing[member])\nend\n\n-- 파티장만. 파티원 목록과" },
})
edit(S.Party, {
	{ "\tif #party.members == 0 or not next(party.members) then", "\tif #party.members <= 1 then -- 한 명만 남으면 파티가 없어진다" },
	{ "(\"%s left the party. You are now the leader.\")", "(\"%s left the party.\")" },
	{ "local function onPlayerRemoving(player)\n", "local restoring = {} -- [파티 키] = { leaderUserId, waiting = { Player }, party } 레이드 서버에서 다시 맺는 파티 (Party.restore)\n\nlocal function onPlayerRemoving(player)\n" },
	{ "\t\tremoveFromChannel(party, player.UserId)\n\t\tfor _, member in party.members do\n\t\t\tInventoryService.notify(member, (\"%s left the server. You are now the leader.\")", "\t\tremoveFromChannel(party, player.UserId)\n\t\t-- 접속이 끊긴 사람이 같은 파티 키로 돌아오면 다시 맺을 수 있게, 남은 사람을 기다리는 쪽으로 돌려 둔다\n\t\tfor _, entry in restoring do\n\t\t\tif entry.party == party then\n\t\t\t\tentry.party, entry.waiting = nil, table.clone(party.members)\n\t\t\tend\n\t\tend\n\t\tfor _, member in party.members do\n\t\t\tInventoryService.notify(member, (\"%s left the server.\")" },
	{ "local restoring = {} -- [파티 키] = { leaderUserId, waiting = { Player }, party }\nfunction Party.restore", "function Party.restore" },
})
edit(C.DeathChestController, {
	{ "-- 상자 모델 속성(서버가 넣음):", "--   부활 표시: 서버가 \"revived\"를 보내면 쓰러졌던 자리에 빛줄기·소리·이름 (자식 모듈 ReviveFx)\n-- 상자 모델 속성(서버가 넣음):" },
	{ "local Report = require(script.Parent.RaidReportController)\n", "local Report = require(script.Parent.RaidReportController)\nlocal ReviveFx = require(script.ReviveFx)\n" },
	{ "local function onRemote(action, id, data)\n\tif action == \"open\" and", "local function onRemote(action, id, data)\n\tif action == \"revived\" then\n\t\tif typeof(id) == \"Vector3\" and type(data) == \"string\" then\n\t\t\tReviveFx.play(id, data) -- id = 쓰러졌던 자리의 땅, data = 이름\n\t\tend\n\telseif action == \"open\" and" },
	{ "\tremote.OnClientEvent:Connect(onRemote)\n", "\tremote.OnClientEvent:Connect(onRemote)\n\tReviveFx.preload()\n" },
})
edit(R.Config.RaidConfig, {
	{ "도착 자리(다른 플레이어와 먼 곳)에서 도착 보호를 받고 다시 시작", "도착 자리(파티원까지 모든 사람과 먼 곳)에서 도착 보호를 받고 다시 시작. 마을 포탈은 없다" },
	{ "-- 다른 플레이어(파티원 제외)와 SAFE_DISTANCE", "-- 다른 플레이어(처음 도착할 때는 파티원 제외, 부활할 때는 포함)와 SAFE_DISTANCE" },
	{ "-- 도착한 사람 앞 마을행 포탈이 남아 있는 시간(초)", "-- 처음 도착한 사람 앞 마을행 포탈이 남아 있는 시간(초). 본인과 파티원만 쓴다" },
})
edit(R.Data.LanguageData, {
	{ "- | %s's loot | %s의 전리품\n", "- | %s's loot | %s의 전리품\n- | %s revived | %s 부활\n- | %s, who you took down, has revived. | 쓰러뜨린 %s 님이 부활했습니다.\n" },
	{ "- | %s left the party. You are now the leader. | %s 님이 파티를 나갔습니다. 이제 당신이 파티장입니다.", "- | %s left the party. | %s 님이 파티를 나갔습니다." },
	{ "- | %s left the server. You are now the leader. | %s 님이 서버를 떠났습니다. 이제 당신이 파티장입니다.", "- | %s left the server. | %s 님이 서버를 떠났습니다." },
	{ "- | You can't escape right after attacking. | 공격한 직후에는 탈출할 수 없습니다.\n", "- | You can't escape right after attacking. | 공격한 직후에는 탈출할 수 없습니다.\n- | Only %s's party can use this portal. | %s 님과 파티원만 쓸 수 있는 포탈입니다.\n" },
})
_G.RevivePatch = plan
local out = { #fails == 0 and "모두 한 번씩 맞음" or "안 맞는 곳: " .. table.concat(fails, ", ") }
for _, p in plan do
	local ok, fn, err = pcall(loadstring, p.new)
	table.insert(out, ("%s %d → %d자, 문법 %s"):format(p.m.Name, #p.old, #p.new, if not ok then "확인 못 함 " .. tostring(fn) elseif fn then "맞음" else tostring(err)))
	for _, w in { "lastSafe", "safeCandidate", "FALL_DEPTH", "SAFE_RAY", "enemyPositions", "updateFallRescue" } do if p.m.Name == "Raid" and p.new:find(w, 1, true) then table.insert(out, "Raid 에 남은 이름: " .. w) end end
end
for i, l in S.Inventory.Source:split("\n") do if l:find("^function Inventory%.warn") or l:find("^function Inventory%.notify") then table.insert(out, i .. " " .. l) end end
for _, d in { S, C } do for _, m in d:GetDescendants() do if m:IsA("LuaSourceContainer") then for i, l in m.Source:split("\n") do if l:find("You are now the leader", 1, true) or l:find("Raid.arrival", 1, true) or l:find("DeathChest.discard", 1, true) then table.insert(out, m.Name .. ":" .. i .. " " .. l) end end end end end
return table.concat(out, "\n")