--!nonstrict
-- 출석 보상 서비스 (마을에서만 시작: PlaceConfig.SERVICE_PLACE, 2026-12-24). 보상 표와 날짜 계산은 Shared.Config.AttendanceConfig.
-- 하루에 한 칸. 받은 횟수만큼 앞으로 가고(빠진 날이 있어도 이어서), 마지막 칸을 받으면 다음 날 1칸부터 다시.
-- 날짜는 서버 시각만 본다. 클라이언트는 "받기"만 보내고 날짜·칸 번호는 보내지 않는다.
-- 저장 섹션 attendance = { day = 마지막으로 받은 하루 번호, step = 이번 바퀴에서 받은 칸 수, total = 지금까지 받은 횟수, seen = 창을 마지막으로 본 하루 번호 }
--   골드·가방과 같은 저장 묶음이라, 저장이 안 되고 서버가 꺼지면 함께 받기 전으로 돌아간다 (두 번 받거나 못 받는 일이 없음).
-- 리모트 AttendanceRequest: ("get") / ("seen") / ("claim") -> (성공, 문장, 화면 데이터, 받은 보상)
--   화면 데이터 = { unlocked, step, claimable, autoOpen, resetIn, rewards }

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local DataService = require(script.Parent.Data)
local CurrencyService = require(script.Parent.Currency)
local InventoryService = require(script.Parent.Inventory)
local InventoryLogic = require(script.Parent.Inventory.InventoryLogic)
local Config = require(ReplicatedStorage.Shared.Config.AttendanceConfig)
local ItemDatabase = require(ReplicatedStorage.Shared.Data.ItemDatabase)

-- 골드 약탈(Raid.RaidGold)이 세는 이름(EnemyDrop 등)과 달라서, 출석으로 받은 골드는 레이드에서 죽어도 빼앗기지 않는다
local REASON = { type = "TimedReward", sku = "Attendance" }
-- 크리스탈은 더하는 순간 바로 저장되므로 맨 뒤에 준다 (저장에 다른 보상이 빠지지 않게)
local CURRENCIES = { "gold", "crystal" }
local FULL_MESSAGE = {
	gold = "You can't carry any more gold.",
	crystal = "You can't carry any more crystals.",
}

local states = {} -- [Player] = { day, step, total, seen }
local rewards = Config.REWARDS
local clockShift = 0 -- 시험용 날짜 넘기기 (Studio 의 AttendanceDebug 만 바꾼다)

local Attendance = {}

local function now(): number
	return os.time() + clockShift
end

-- 튜토리얼을 끝낸 뒤부터 (속성은 서버 Tutorial 이 단다)
local function isUnlocked(player: Player): boolean
	return player:GetAttribute("TutorialStep") == "done"
end

-- 오늘 기준으로 이번 바퀴에서 받은 칸 수. 마지막 칸까지 받고 날이 바뀌면 0 (새 바퀴)
local function stepToday(state, today: number): number
	return if state.step >= #rewards and today > state.day then 0 else math.min(state.step, #rewards)
end

local function view(player: Player, state)
	local t = now()
	local today = Config.dayOf(t)
	local unlocked = isUnlocked(player)
	local claimable = unlocked and today > state.day
	return {
		unlocked = unlocked,
		step = stepToday(state, today),
		claimable = claimable,
		autoOpen = claimable and today > state.seen,
		resetIn = Config.resetIn(t),
		rewards = rewards,
	}
end

-- 초과 칸(가방 칸 수를 넘은 자리)에 든 묶음 수
local function overfillCount(bag): number
	local n = 0
	for slot in bag.bag do
		if slot > bag.bagSlots then
			n += 1
		end
	end
	return n
end

-- 확인부터 지급까지 기다리는 호출이 없다 (버튼을 연달아 눌러도 두 번째는 "이미 받음")
local function claim(player: Player, state)
	if not isUnlocked(player) then
		return false, "Finish the tutorial first."
	end
	local today = Config.dayOf(now())
	if today <= state.day then
		return false, "Already claimed."
	end
	local step = stepToday(state, today) + 1
	local reward = rewards[step]

	-- 다 줄 수 있는지 먼저 확인: 하나라도 안 되면 아무것도 바꾸지 않는다 (나중에 다시 받을 수 있게)
	local bag = InventoryService.getState(player)
	if reward.items and not bag then
		return false, "Your bag is still loading."
	end
	for _, id in CURRENCIES do
		local amount = reward[id]
		if amount then
			local room = CurrencyService.room(player, id)
			if not room then
				return false, "Currency data is still loading."
			elseif room < amount then
				return false, FULL_MESSAGE[id]
			end
		end
	end

	state.day = today
	state.step = step
	state.total += 1
	if reward.items then
		local before = overfillCount(bag)
		for _, item in reward.items do
			InventoryLogic.addItemForced(bag, item.id, item.amount)
		end
		InventoryService.notify(player, (if overfillCount(bag) > before then "Your bag is full. Placed in an extra slot." else nil) :: any)
	end
	for _, id in CURRENCIES do
		if reward[id] then
			CurrencyService.add(player, id, reward[id], REASON)
		end
	end
	-- 저장은 뒤에서 한다 (기다리면 화면의 보상 소리·카드가 늦게 나옴, 의뢰와 같은 방식)
	task.spawn(DataService.saveNow, player)
	return true, nil, reward
end

local function onRequest(player: Player, action: any)
	local state = states[player]
	if not state then
		return false, "Daily rewards are still loading.", nil
	end
	if action == "get" then
		return true, nil, view(player, state)
	elseif action == "seen" then
		state.seen = math.max(state.seen, Config.dayOf(now()))
		return true, nil, view(player, state)
	elseif action == "claim" then
		local ok, message, reward = claim(player, state)
		return ok, message, view(player, state), reward
	end
	return false, "Invalid request.", view(player, state)
end

local function whole(value: any): number
	return if type(value) == "number" and value == value then math.max(0, math.floor(value)) else 0
end

local function onPlayerAdded(player: Player)
	local ready, saved = DataService.waitForSection(player, Config.SECTION)
	if not ready or states[player] then
		return
	end
	saved = if type(saved) == "table" then saved else {}
	states[player] = { day = whole(saved.day), step = whole(saved.step), total = whole(saved.total), seen = whole(saved.seen) }
end

-- 보상 표에 줄 수 없는 것이 적혀 있으면 서버가 켜질 때 알린다
local function checkRewards()
	for i, reward in rewards do
		for _, id in CURRENCIES do
			local amount = reward[id]
			if amount ~= nil and (type(amount) ~= "number" or amount < 1 or amount % 1 ~= 0) then
				warn(("[Attendance] %d일차 %s 값이 잘못됨: %s"):format(i, id, tostring(amount)))
			end
		end
		for _, item in reward.items or {} do
			local def = ItemDatabase.get(item.id)
			if not def or ItemDatabase.isInstanced(def) then
				warn(("[Attendance] %d일차 아이템을 줄 수 없음: %s"):format(i, tostring(item.id)))
			end
		end
	end
end

function Attendance.init()
	checkRewards()
	DataService.registerSection(Config.SECTION, function(player: Player)
		local state = states[player]
		return if state then table.clone(state) else nil
	end)
	DataService.onRelease(function(player: Player)
		states[player] = nil
	end)

	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	local remote = remotes:FindFirstChild(Config.REMOTE)
	if not remote then
		remote = Instance.new("RemoteFunction")
		remote.Name = Config.REMOTE
		remote.Parent = remotes
	end
	remote.OnServerInvoke = function(player, action)
		local ok, success, message, data, reward = pcall(onRequest, player, action)
		if not ok then
			warn(("[Attendance] 요청 처리 중 오류: %s"):format(tostring(success)))
			return false, "Something went wrong. Please try again.", nil
		end
		return success, message, data, reward
	end

	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end

	-- Studio 시험용: ServerStorage.AttendanceDebug:Invoke(동작, player, 값)
	--   "get" / "shift"(초: 서버 시각을 이만큼 옮김) / "set"({ day, step, total, seen } 중 바꿀 것) / "rewards"(임시 보상 표, nil 이면 원래대로)
	--   "request"("get" | "seen" | "claim": 그 플레이어가 리모트를 부른 것처럼) -> { 성공, 문장, 화면 데이터, 받은 보상 }
	if RunService:IsStudio() then
		local debug = ServerStorage:FindFirstChild("AttendanceDebug") or Instance.new("BindableFunction")
		debug.Name = "AttendanceDebug"
		debug.Parent = ServerStorage
		debug.OnInvoke = function(action, player, arg)
			local state = states[player]
			if not state then
				return nil
			end
			if action == "request" then
				return table.pack(onRequest(player, arg))
			elseif action == "shift" then
				clockShift = arg
			elseif action == "set" then
				for key, value in arg do
					state[key] = value
				end
			elseif action == "rewards" then
				rewards = arg or Config.REWARDS
			end
			return { state = table.clone(state), view = view(player, state), now = now(), gold = CurrencyService.get(player, "gold"), crystal = CurrencyService.get(player, "crystal") }
		end
	end
end

return Attendance
