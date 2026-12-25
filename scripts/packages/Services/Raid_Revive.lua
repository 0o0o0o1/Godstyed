--!nonstrict
-- 레이드 사망 후 선택: 로벅스 부활(REVIVE) 또는 마을로(RETURN TO LOBBY). 버튼은 클라이언트 DeathFxController.ReviveButtons
-- 서버가 판정한다: 횟수(RaidConfig.REVIVE.MAX), 결제 창은 서버가 띄운다 (클라이언트가 상품 id를 바꾸지 못하게)
-- 부활 = AvatarBody.spawn (네모 몸). 새 캐릭터는 Raid의 placeOnArrival이 도착 자리로 옮기고 보호한다.
-- 전리품 칸은 고를 때까지 그대로다 (2026-12-07): 부활하면 그대로 갖고, 마을로 가면 사망 상자에 담긴다.
-- 어느 쪽이든 Raid의 resolve(player, "revive" | "drop")를 거친다 (한 죽음에 한 번만 통과: 부활과 드롭이 둘 다 일어나지 않게)
-- 남은 시간은 보지 않는다 (2026-12-24 사용자): 제한시간이 끝난 뒤에 골라도 부활하면 전리품을 들고 마을로 간다 (Raid.TimeUp)
-- 플레이어 속성 RaidRevives: 이번 레이드에서 부활한 횟수 (버튼 표시용)
-- ※ MarketplaceService.ProcessReceipt는 게임에 하나만 둘 수 있다. 다른 상품이 생기면 공용 결제 서비스로 옮길 것

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간: os.clock·task.wait/delay 를 가린다
local os, task = GameClock.os, GameClock.task
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local AvatarBody = require(script.Parent.Parent.AvatarBody)
local DataService = require(script.Parent.Parent.Data)
local RaidReport = require(script.Parent.Parent.RaidReport)
local RaidConfig = require(ReplicatedStorage.Shared.Config.RaidConfig)
local DeathFxConfig = require(ReplicatedStorage.Shared.Config.DeathFxConfig)

local Config = RaidConfig.REVIVE
local choiceRemote = ReplicatedStorage.Remotes.RaidDeathChoice :: RemoteFunction

local Revive = {}

local waiting = {} -- [Player] = { deadline, maxDeadline, product, onDeadline } 죽고 선택을 기다리는 중
local counts = {} -- [Player] = 부활한 횟수
local granted = {} -- [PurchaseId] = true (같은 영수증이 다시 와도 한 번만)
local leave: (Player) -> () = function() end
local resolve: (Player, string) -> boolean = function()
	return false
end

-- 부활시킨다. 이미 다른 쪽(마을·시간 종료)으로 끝났으면 false
local function revive(player: Player): boolean
	waiting[player] = nil
	if not resolve(player, "revive") then
		return false
	end
	counts[player] = (counts[player] or 0) + 1
	player:SetAttribute("RaidRevives", counts[player])
	RaidReport.reopen(player)
	AvatarBody.spawn(player)
	return true
end

-- 마감이 바뀌면 사망 상자 카운트다운도 맞춘다
local function announce(entry)
	if entry.onDeadline then
		entry.onDeadline(entry.deadline - os.clock())
	end
end

-- 죽었다 (Raid가 사망 상자를 잠근 뒤). 아무것도 안 고르면 시간이 지나 마을로 보낸다
-- onDeadline(남은 초): 마감이 정해지거나 바뀔 때 (사망 상자 "결정 중" 카운트다운). 이 함수는 고를 때까지 기다린다
function Revive.onDeath(player: Player, onDeadline: ((number) -> ())?)
	local deadline = os.clock() + DeathFxConfig.START_DELAY + Config.BUTTONS_AT + Config.COUNTDOWN + 2
	-- 결제 창 대기로 늘어나는 것은 한 번치(PROMPT_GRACE)까지만: 창을 계속 다시 띄워 드롭을 무한히 미루지 못하게
	local entry = { deadline = deadline, maxDeadline = deadline + Config.PROMPT_GRACE, product = nil, onDeadline = onDeadline }
	waiting[player] = entry
	announce(entry)
	while waiting[player] == entry and player.Parent and os.clock() < entry.deadline do
		task.wait(0.25)
	end
	if waiting[player] == entry and player.Parent then
		waiting[player] = nil
		leave(player)
	end
end

local function onChoice(player: Player, choice: unknown): (boolean, string?)
	local entry = waiting[player]
	if not entry then
		return false, nil
	end
	if choice == "leave" then
		waiting[player] = nil
		leave(player)
		return true, nil
	elseif choice ~= "revive" then
		return false, nil
	end
	local used = counts[player] or 0
	if used >= Config.MAX then
		return false, "No revives left."
	end
	local product = Config.PRODUCTS[used + 1] or 0
	if product == 0 then
		if RunService:IsStudio() then
			revive(player) -- 테스트: 상품을 아직 안 만들었으면 결제 없이
			return true, nil
		end
		return false, "Revive is unavailable."
	end
	-- 결제 창이 떠 있는 동안 마을로 보내지 않는다 (돈만 내고 못 살아나는 일 방지)
	entry.product = product
	entry.deadline = math.min(entry.maxDeadline, math.max(entry.deadline, os.clock() + Config.PROMPT_GRACE))
	announce(entry)
	MarketplaceService:PromptProductPurchase(player, product)
	return true, nil
end

local function processReceipt(info)
	if granted[info.PurchaseId] then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	local player = Players:GetPlayerByUserId(info.PlayerId)
	local entry = player and waiting[player]
	-- 이 서버에서 띄운 부활 결제만 처리한다. 아니면 다음에 다시 온다
	if not (entry and entry.product == info.ProductId) then
		warn(("[Revive] 처리하지 못한 결제: 유저 %d, 상품 %d"):format(info.PlayerId, info.ProductId))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	if not revive(player :: Player) then
		-- 그사이 마을로 가는 쪽으로 끝났다: 결제를 처리하지 않는다 (Roblox가 나중에 돌려준다)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	granted[info.PurchaseId] = true
	-- 로벅스 사용 기록 (지급과 따로: 저장이 늦거나 실패해도 부활은 그대로)
	task.spawn(DataService.addPurchase, info.PlayerId, info.PurchaseId, info.ProductId, info.CurrencySpent)
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

-- 선택을 더 기다리지 않는다 (Raid가 다른 이유로 죽음을 끝냈을 때: 레이드 종료 등). 이후 오는 부활 결제는 처리하지 않는다
function Revive.cancel(player: Player)
	waiting[player] = nil
end

-- Raid.init에서 레이드 맵일 때만 부른다. sendToTown: 마을로 보내는 함수 (그 전에 전리품을 상자에 담는다)
-- resolveDeath(player, "revive" | "drop"): 죽음을 끝낸다. 이미 끝났으면 false
function Revive.init(sendToTown: (Player) -> (), resolveDeath: (Player, string) -> boolean)
	resolve = resolveDeath
	leave = function(player: Player)
		resolve(player, "drop")
		sendToTown(player)
	end
	Players.RespawnTime = 1e6 -- 자동으로 되살아나지 않는다 (AvatarBody 가 이 값을 봄. 부활은 revive)
	choiceRemote.OnServerInvoke = onChoice
	MarketplaceService.ProcessReceipt = processReceipt
	Players.PlayerRemoving:Connect(function(player)
		waiting[player] = nil
		counts[player] = nil
	end)
end

return Revive
