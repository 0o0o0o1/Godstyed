--!strict
-- 이번 레이드에서 번 골드 (2026-12-24 사용자: 레이드에서 죽으면 번 골드를 확정으로 빼앗긴다. 부활해도 못 지킴. 마을에 모아 둔 돈은 그대로)
-- 자리: ServerScriptService.Services.Raid.RaidGold. 다른 서비스를 부르지 않고 Raid.init 이 지갑을 넘긴다
-- 도착 때 지갑과 비교하지 않고 들어온 것을 센다: 결제·의뢰·출석·퀘스트로 받은 골드까지 빼앗지 않게 SKUS 만 센다
-- 번 골드는 지갑에 바로 보이지만 탈출해야 확보된다. 저장할 때는 atRisk 만큼 빼고 적는다 (Currency.setWithheld)
--   → 레이드 중에 끄거나 서버가 꺼져도 번 골드는 남지 않고, 빼앗긴 쪽만 저장이 안 돼 골드가 두 배가 되는 일도 없다
--   RaidGold.record(플레이어, 재화, 실제 들어간 양, reason)  Currency.onAdded 가 부른다
--   RaidGold.take(플레이어) → 지갑에서 뺀 양. 한 죽음에 두 번 불려도 두 번째는 0. yield 없음
--   RaidGold.keep(플레이어)  탈출했다: 번 골드는 자기 것. 떠나는 동안 들어온 것도 세지 않는다
--   RaidGold.resume(플레이어)  이동이 실패해 레이드가 이어진다: 다시 센다
--   RaidGold.forget(플레이어)  서버를 나가 마지막 저장까지 끝난 뒤 (그 전에 지우면 안 된다)

-- remove 는 실제로 뺀 양을 돌려준다. 둘 다 yield 하면 안 된다
export type Wallet = { get: (Player) -> number, remove: (Player, number) -> number }

local SKUS: { [string]: boolean } = { EnemyDrop = true, BuildingLoot = true, DeathLoot = true } -- 바닥에 떨어진 것, 건물 상자, 사망 상자

local RaidGold = {}
RaidGold.LOOT_REASON = table.freeze({ type = "Gameplay", sku = "DeathLoot" }) -- 사망 상자에서 꺼낸 골드
RaidGold.LOSS_REASON = table.freeze({ type = "Gameplay", sku = "DeathLoss" }) -- 죽어서 잃은 골드

local wallet: Wallet? = nil
local earned: { [Player]: number } = {}
local kept: { [Player]: boolean } = {}

function RaidGold.init(use: Wallet)
	wallet = use
end

function RaidGold.record(player: Player, currency: string, gained: number, reason: any)
	if currency ~= "gold" or gained <= 0 or kept[player] or type(reason) ~= "table" or not SKUS[reason.sku] then
		return
	end
	earned[player] = (earned[player] or 0) + gained
end

-- 지금 죽으면 잃을 양 (레이드 중에 써 버린 만큼은 뺄 것이 없다)
function RaidGold.atRisk(player: Player): number
	local amount = earned[player] or 0
	return if wallet and amount > 0 then math.min(amount, wallet.get(player)) else 0
end

function RaidGold.take(player: Player): number
	local amount = RaidGold.atRisk(player)
	earned[player] = nil -- 빼기 전에 비운다 (두 번 빼지 않게)
	return if wallet and amount > 0 then wallet.remove(player, amount) else 0
end

function RaidGold.keep(player: Player)
	earned[player] = nil
	kept[player] = true
end

function RaidGold.resume(player: Player)
	kept[player] = nil
end

function RaidGold.forget(player: Player)
	earned[player] = nil
	kept[player] = nil
end

return RaidGold
