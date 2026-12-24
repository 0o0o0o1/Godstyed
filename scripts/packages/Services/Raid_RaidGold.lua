--!strict
-- 이번 레이드에서 번 골드 (2026-12-24 사용자: 죽거나 게임을 끄면 이번 레이드에서 번 골드를 전부 잃는다. 마을에 모아 둔 돈은 그대로)
-- 자리: ServerScriptService.Services.Raid.RaidGold
-- 도착 때 지갑과 비교하지 않고 들어온 것을 센다. 비교로 하면 레이드 중에 결제·출석 보상으로 받은 골드까지 빼앗긴다.
--   RaidGold.init(지갑)  Raid.init 에서 한 번. 안 부르면(레이드가 아닌 맵) 아무것도 세지 않는다
--   RaidGold.record(플레이어, 재화, 실제 들어간 양, info)  Currency 의 add 끝에서 부른다
--   RaidGold.take(플레이어) → 지갑에서 뺀 양. 한 죽음에 두 번 불려도 두 번째는 0. yield 없음
--   RaidGold.forget(플레이어)  서버를 나갈 때

-- remove 는 실제로 뺀 양을 돌려준다. 둘 다 yield 하면 안 된다
export type Wallet = { get: (Player) -> number, remove: (Player, number) -> number }

local RaidGold = {}

local wallet: Wallet? = nil
local earned: { [Player]: number } = {}

function RaidGold.init(use: Wallet)
	wallet = use
end

function RaidGold.record(player: Player, currency: string, gained: number, info: any)
	if wallet and currency == "gold" and gained > 0 and type(info) == "table" and info.type == "Gameplay" then
		earned[player] = (earned[player] or 0) + gained
	end
end

function RaidGold.take(player: Player): number
	local amount = earned[player] or 0
	earned[player] = nil -- 빼기 전에 비운다 (두 번 빼지 않게)
	if not wallet or amount <= 0 then
		return 0
	end
	amount = math.min(amount, wallet.get(player)) -- 레이드 중에 써 버린 만큼은 뺄 것이 없다
	return if amount > 0 then wallet.remove(player, amount) else 0
end

function RaidGold.forget(player: Player)
	earned[player] = nil
end

return RaidGold
