-- 출석 보상 서버 시험 (2026-12-24). 마을 place 를 Studio 에서 플레이한 뒤, Server 쪽 execute_luau 로 이 글을 Script 로 만들어 돌린다
--   (execute_luau 의 require 는 따로 불러온 사본이고 플레이 중에는 loadstring 이 없어서):
--   python scripts/upload_luau.py AttendanceTest scripts/tests/attendance_server_test.lua  → 나온 ID 로
--   local s = Instance.new("Script"); s.Source = InsertService:LoadAsset(ID):FindFirstChildWhichIsA("StringValue", true).Value; s.Parent = ServerScriptService
--   결과는 workspace 속성 AttendanceTest (통과 수, 실패 목록).
-- 원래 출석 기록·골드·크리스탈·가방을 적어 두고 끝나면 되돌린다.
-- 저장·다시 접속은 여기서 못 본다 (받고 → 플레이를 끄고 → 다시 켜서 AttendanceDebug "get" 으로 볼 것).
local Players = game:GetService("Players")
local debugFn = game:GetService("ServerStorage").AttendanceDebug
local player = Players:GetPlayers()[1]

local DAY = 86400
local fails, passed = {}, 0
local function check(name, ok, got)
	if ok then
		passed += 1
	else
		table.insert(fails, name .. " → " .. tostring(got))
	end
end
local function get()
	return debugFn:Invoke("get", player)
end
local function set(values)
	debugFn:Invoke("set", player, values)
end
local function ask(action)
	return table.unpack(debugFn:Invoke("request", player, action), 1, 4)
end
-- 서버 시각이 정확히 unix 초가 되도록 옮긴다
local function clock(unix)
	debugFn:Invoke("shift", player, unix - os.time())
end

local Services = game:GetService("ServerScriptService").Services
local Inventory = require(Services.Inventory)
local Currency = require(Services.Currency)
local saved
-- 반환: 붕대 수, 초과 칸 수
local function bag(action)
	local state = Inventory.getState(player)
	if action == "save" then
		saved = table.clone(state.bag)
		for slot, item in saved do
			saved[slot] = table.clone(item)
		end
	elseif action == "fill" then -- 붕대를 빼고 모든 칸을 다른 물건으로 채움
		for slot = 1, state.bagSlots do
			local item = state.bag[slot]
			if not item or item.id == "bandage" then
				state.bag[slot] = { id = "painkillers", amount = 1 }
			end
		end
	elseif action == "restore" then
		table.clear(state.bag)
		for slot, item in saved do
			state.bag[slot] = table.clone(item)
		end
		Inventory.notify(player, nil)
	end
	local count, over = 0, 0
	for slot, item in state.bag do
		if item.id == "bandage" then
			count += item.amount
		end
		if slot > state.bagSlots then
			over += 1
		end
	end
	return count, over
end

bag("save")
local origin = get()
local gold0, crystal0 = origin.gold, origin.crystal

-- 기준: 한국 2027-03-10 정오 (UTC 03시)
local NOON = os.time({ year = 2027, month = 3, day = 10, hour = 3 })
local function fresh()
	set({ day = 0, step = 0, total = 0, seen = 0 })
	clock(NOON)
end

-- 1. 처음 받기, 같은 날 또 받기
fresh()
local ok, message, view, reward = ask("get")
check("처음: 받을 수 있음", ok and view.claimable and view.step == 0 and view.autoOpen, view.step)
ok, message, view, reward = ask("claim")
check("처음 받기", ok and reward.gold == 100 and view.step == 1 and not view.claimable, message)
check("골드 100 늘어남", get().gold == gold0 + 100, get().gold - gold0)
ok, message, view, reward = ask("claim")
check("같은 날 또 받기 거절", not ok and message == "Already claimed." and reward == nil and get().gold == gold0 + 100, message)

-- 2. 한꺼번에 여러 번 (버튼 연타)
fresh()
local before, wins = get().gold, 0
local left = 10
for _ = 1, 10 do
	task.spawn(function()
		if ask("claim") then
			wins += 1
		end
		left -= 1
	end)
end
while left > 0 do
	task.wait()
end
check("동시에 열 번: 한 번만", wins == 1 and get().gold == before + 100, wins .. "번, +" .. get().gold - before)

-- 3. 다음 날, 나흘 빠짐
clock(NOON + DAY)
ok, message, view = ask("claim")
check("다음 날 2칸", ok and view.step == 2, view.step)
clock(NOON + DAY * 6)
ok, message, view = ask("get")
check("나흘 빠져도 2칸까지 그대로", view.step == 2 and view.claimable, view.step)
ok, message, view = ask("claim")
check("나흘 뒤 3칸", ok and view.step == 3, view.step)
ok, message, view = ask("claim")
check("밀린 날 몰아 받기 안 됨", not ok, message)

-- 4. 7칸 다 받고 다시 1칸
for i = 4, 7 do
	clock(NOON + DAY * (3 + i))
	ok, message, view = ask("claim")
	check(i .. "칸 받기", ok and view.step == i, view.step)
end
check("7칸 받은 날은 다 찍힌 채", not view.claimable and view.step == 7, view.step)
clock(NOON + DAY * 11)
ok, message, view = ask("get")
check("다음 날 새 바퀴", view.step == 0 and view.claimable, view.step)
ok, message, view = ask("claim")
check("새 바퀴 1칸", ok and view.step == 1 and get().state.total == 8, get().state.total)

-- 5. 날이 바뀌는 시각: UTC 20:00 = 한국 새벽 5시
fresh()
local EDGE = os.time({ year = 2027, month = 3, day = 10, hour = 20 })
clock(EDGE - 60)
ok, message, view = ask("claim")
check("바뀌기 1분 전 받기", ok and view.resetIn <= 60 and view.resetIn >= 58, view.resetIn)
clock(EDGE - 5)
check("5초 전: 아직 같은 날", not ask("claim"), "받아짐")
clock(EDGE)
ok, message, view = ask("get")
check("UTC 20:00:00 새 날", view.claimable and view.resetIn >= DAY - 2, view.resetIn)
check("새 날 받기", (ask("claim")), "안 됨")

-- 6. 서버 시각이 뒤로 가도 또 받지 못함
clock(NOON - DAY * 3)
ok, message, view = ask("claim")
check("시계가 뒤로 가면 거절", not ok and message == "Already claimed." and not view.claimable, message)

-- 7. 저절로 열기: 본 날은 다시 안 열림, 다음 날은 열림
fresh()
ask("seen")
ok, message, view = ask("get")
check("본 뒤에는 저절로 안 열림", view.claimable and not view.autoOpen, view.autoOpen)
clock(NOON + DAY)
ok, message, view = ask("get")
check("다음 날은 다시 열림", view.autoOpen, view.autoOpen)

-- 8. 튜토리얼 전, 이상한 요청
fresh()
local step0 = player:GetAttribute("TutorialStep")
player:SetAttribute("TutorialStep", "buy")
ok, message, view = ask("claim")
check("튜토리얼 전 거절", not ok and message == "Finish the tutorial first." and not view.unlocked and not view.autoOpen, message)
player:SetAttribute("TutorialStep", step0)
for _, bad in { "x", 5, {}, true } do
	ok, message = ask(bad)
	check("이상한 요청 거절", not ok and message == "Invalid request.", message)
end

-- 9. 보상 표를 바꿔도 되는지: 아이템·크리스탈·여러 개 (시험용 표)
debugFn:Invoke("rewards", player, { { gold = 5, crystal = 3, items = { { id = "bandage", amount = 2 } } }, { gold = 7 } })
fresh()
local at, bandage, over = get(), bag("count")
ok, message, view, reward = ask("claim")
local after = get()
check("골드+크리스탈+아이템", ok and after.gold == at.gold + 5 and after.crystal == at.crystal + 3 and #view.rewards == 2, message)
check("붕대 2개 늘어남", (bag("count")) == bandage + 2, bag("count"))
fresh()
bag("fill")
ok, message, view = ask("claim")
local got, overNow = bag("count")
check("가방이 가득 차면 초과 칸으로", ok and got == 2 and overNow == 1, ("붕대 %d, 초과 %d"):format(got, overNow))
bag("restore")
check("가방 되돌림", (bag("count")) == bandage, bag("count"))
fresh()
ask("claim")
clock(NOON + DAY)
ask("claim")
clock(NOON + DAY * 2)
ok, message, view = ask("get")
check("표가 2칸이면 2칸마다 돌아감", view.step == 0 and view.claimable, view.step)

-- 10. 최대치: 받지 못하고 아무것도 바뀌지 않음
debugFn:Invoke("rewards", player, { { gold = 1e9, crystal = 1 } })
fresh()
at = get()
ok, message, view = ask("claim")
after = get()
check("골드 최대치 거절", not ok and message == "You can't carry any more gold." and view.claimable, message)
check("거절되면 그대로", after.gold == at.gold and after.crystal == at.crystal and after.state.step == 0, after.state.step)

-- 되돌리기
bag("restore")
debugFn:Invoke("rewards", player, nil)
debugFn:Invoke("shift", player, 0)
set(origin.state)
for id, was in { gold = gold0, crystal = crystal0 } do
	local extra = Currency.get(player, id) - was
	if extra > 0 then
		Currency.spend(player, id, extra)
	end
end
check("골드·크리스탈 되돌림", get().gold == gold0 and get().crystal == crystal0, get().gold - gold0)
workspace:SetAttribute("AttendanceTest", ("통과 %d, 실패 %d\n%s"):format(passed, #fails, table.concat(fails, "\n")))
