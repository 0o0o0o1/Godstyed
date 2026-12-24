-- 골드 약탈 패치 초안 — 미리 해 보기만 한다. 새 Source 는 _G.GoldPatch 에만 두고 맵은 고치지 않는다 (아직 적용 안 됨)
-- 옛 글은 저장소 기록(2026-12-24_버그수정.patch + 부활_파티_떨어짐_패치.lua)에서 되살린 것이다. 돌려서 실패로 나오는 줄은 지금 코드를 보고 맞출 것.
-- **이것만 넣으면 안 된다**: 상자에 골드가 들어가도 꺼낼 수 없다. 아래 REMAINING 을 모두 만든 뒤 한꺼번에 넣는다.
local S, C, R = game.ServerScriptService.Services, game.StarterPlayer.StarterPlayerScripts.Controllers, game.ReplicatedStorage.Shared
local REMAINING = { -- 원문이 저장소에 없어 못 만든 것 (설계 = 골드_약탈.md ①③⑤)
	"새 스크립트 S.Raid.RaidGold (원본 scripts/packages/Services/Raid_RaidGold.lua)",
	"S.Raid Raid.init: RaidGold.init({ get, remove }) — remove 는 실제로 뺀 양을 돌려줄 것",
	"S.Currency add 끝: RaidGold.record(player, 재화, 실제 들어간 양, info)",
	"S.Raid.DeathChest: open 이 아이템 0개를 견디기, view 에 gold, 골드 꺼내기(본인 거절), 비었다고 지우는 조건에 gold 0",
	"S.Raid PlayerRemoving 이 S.Data 저장보다 먼저인지",
	"S.Raid.RaidReport + C.RaidReportController: Lost Gold",
	"C.DeathFxController(GoldLost 속성), C.DeathChestController(골드 칸)",
}
local fails, plan = {}, {}
local function edit(m, list)
	local s = m.Source
	for i, e in list do
		local a, b = s:find(e[1], 1, true)
		if not a or s:find(e[1], b + 1, true) then table.insert(fails, m.Name .. " #" .. i .. (if a then " 여러 번" else " 없음")) continue end
		s = s:sub(1, a - 1) .. e[2] .. s:sub(b + 1)
	end
	table.insert(plan, { m = m, old = m.Source, new = s })
end
edit(S.Raid, {
	{ "local FallRescue = require(script.Parent.FallRescue)\n", "local FallRescue = require(script.Parent.FallRescue)\nlocal RaidGold = require(script.RaidGold)\n" },
	{ "local pendingDeath = {} -- [Player] = { chest, position } 죽고 부활/마을을 고르는 중 (chest는 전리품이 없으면 nil, position은 쓰러진 자리)", "local pendingDeath = {} -- [Player] = { chest, position } 죽고 부활/마을을 고르는 중 (chest는 담을 전리품도 골드도 없으면 nil, position은 쓰러진 자리)" },
	{ "\t\t\tlocal chest = if #InventoryService.getUnsecured(player) > 0 then DeathChest.seal(player, position) else nil\n", "\t\t\t-- 이번 레이드에서 번 골드는 쓰러진 순간 잃는다 (부활해도 안 돌아온다). 죽인 사람이 있으면 상자에 넣고, 없으면 사라진다\n\t\t\tlocal goldLost = RaidGold.take(player)\n\t\t\tlocal chestGold = if DeathChest.killer(player) then goldLost else 0\n\t\t\tcharacter:SetAttribute(\"GoldLost\", goldLost)\n\t\t\tlocal chest = if chestGold > 0 or #InventoryService.getUnsecured(player) > 0 then DeathChest.seal(player, position) else nil\n\t\t\tif chest then\n\t\t\t\tDeathChest.setGold(chest, chestGold)\n\t\t\tend\n" },
	{ "\t\tfirstArrival[player] = nil\n\t\textracting[player] = nil\n\t\tleaving[player] = nil\n", "\t\tif not leaving[player] then\n\t\t\tRaidGold.take(player) -- 레이드 중에 껐다: 죽은 것과 똑같이 잃는다 (고르는 중이었으면 이미 뺐으니 0)\n\t\tend\n\t\tRaidGold.forget(player)\n\t\tfirstArrival[player] = nil\n\t\textracting[player] = nil\n\t\tleaving[player] = nil\n" },
})
edit(S.Raid.DeathChest, {
	{ "-- 상자를 지운다 (부활했거나 담을 것 없이 끝났다). 킬러 보상 없음", "-- 쓰러뜨린 사람 (없거나 서버를 나갔으면 nil). discard 가 기록을 지우기 전에 읽을 것\nfunction DeathChest.killer(victim: Player): Player?\n\tlocal killer = killerOf[victim]\n\treturn if killer and killer ~= victim and killer.Parent then killer else nil\nend\n\n-- 빼앗긴 골드. 아이템 줄이 아니라 따로 둔다 (칸 번호가 밀리지 않게)\nfunction DeathChest.setGold(chest, amount: number)\n\tchest.gold = amount\nend\n\n-- 상자를 지운다 (부활했거나 담을 것 없이 끝났다). 킬러 보상 없음" },
	{ "-- 부활했다: 상자를 지우고 쓰러졌던 자리에 표시를 남긴다 (모두의 화면).", "-- 부활했다: 상자를 지우고 (골드가 있으면 골드만 든 상자를 연다) 쓰러졌던 자리에 표시를 남긴다 (모두의 화면)." },
	{ "function DeathChest.revived(chest, victim: Player, position: Vector3)\n", "function DeathChest.revived(chest, victim: Player, position: Vector3)\n\tlocal goldLeft = chest ~= nil and (chest.gold or 0) > 0\n" },
	{ "InventoryService.warn(killer, (\"%s, who you took down, has revived.\"):format(victim.DisplayName))", "InventoryService.warn(killer, (if goldLeft then \"%s has revived. Their gold is still in the bag.\" else \"%s, who you took down, has revived.\"):format(victim.DisplayName))" },
	{ "victim.DisplayName)\n\tDeathChest.discard(chest, victim)\nend\n", "victim.DisplayName)\n\tif goldLeft then\n\t\tDeathChest.open(chest, {}) -- 아이템은 본인이 그대로 갖고, 골드만 남는다\n\telse\n\t\tDeathChest.discard(chest, victim)\n\tend\nend\n" },
})
edit(R.Data.LanguageData, {
	{ "- | Die and you lose the loot from this raid. | 죽으면 이번 레이드에서 주운 전리품을 잃습니다.\n", "- | Die and you lose the loot and gold from this raid. | 죽으면 이번 레이드에서 얻은 전리품과 골드를 잃습니다.\n" },
	{ "- | Lost Loot | 잃은 전리품\n", "- | Lost Loot | 잃은 전리품\n- | Lost Gold | 잃은 골드\n- | Gold lost: %d. Reviving won't bring it back. | 잃은 골드 %d · 부활해도 돌아오지 않습니다\n" },
	{ "- | %s, who you took down, has revived. | 쓰러뜨린 %s 님이 부활했습니다.\n", "- | %s, who you took down, has revived. | 쓰러뜨린 %s 님이 부활했습니다.\n- | %s has revived. Their gold is still in the bag. | %s 님이 부활했습니다. 골드는 가방에 남아 있습니다.\n- | You can't take back your own gold. | 빼앗긴 골드는 되찾을 수 없습니다.\n" },
	{ "- | Quit mid-raid and you lose everything you've collected. | 레이드에서 게임을 종료시 획득한 아이템을 모두 잃어버립니다.\n", "- | Quit mid-raid and you lose everything you've collected. | 레이드 중에 게임을 끄면 얻은 아이템과 골드를 모두 잃습니다.\n- | Die in a raid and you lose the gold you earned there, even if you revive. | 레이드에서 죽으면 그 판에서 번 골드를 잃습니다. 부활해도 돌아오지 않습니다.\n" },
})
edit(R.Config.LoadingConfig, {
	{ "\t\t\"Die in a raid and your raid loot drops where you fall.\",\n", "\t\t\"Die in a raid and your raid loot drops where you fall.\",\n\t\t\"Die in a raid and you lose the gold you earned there, even if you revive.\",\n" },
})
-- 출발 창 글: 어느 화면 코드에 있는지 기록에 없어 찾아서 바꾼다
local OLD, NEW = "Die and you lose the loot from this raid.", "Die and you lose the loot and gold from this raid."
local found = 0
for _, m in C:GetDescendants() do
	if m:IsA("LuaSourceContainer") and m.Source:find(OLD, 1, true) then found += 1 edit(m, { { OLD, NEW } }) end
end
if found == 0 then table.insert(fails, "출발 창 글을 Controllers 에서 못 찾음") end
_G.GoldPatch = plan
local syntax = {}
for _, p in plan do
	local ok, fn, err = pcall(loadstring, p.new)
	table.insert(syntax, p.m.Name .. " 문법 " .. (if not ok then "확인 못 함" elseif fn then "맞음" else tostring(err)))
end
return ("고칠 스크립트 %d개, 실패 %d: %s\n%s\n남은 것 %d:\n- %s"):format(#plan, #fails, table.concat(fails, ", "), table.concat(syntax, " / "), #REMAINING, table.concat(REMAINING, "\n- "))
