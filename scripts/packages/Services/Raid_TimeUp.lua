--!nonstrict
-- 제한시간이 끝나면 살아 있는 사람은 모두 탈출 성공: 주운 전리품을 확보한 채 마을로 간다 (2026-12-24 사용자)
-- 위치: ServerScriptService.Services.Raid.TimeUp. Raid 가 시간이 끝난 순간 TimeUp.run(deps) 을 한 번 부른다
--   사람마다: 확보 → 마을로 이동. 이동이 실패하면 떠날 때까지 이동만 다시 한다 (결과 기록·확보는 한 번만)
--   공격 직후 탈출 금지, 닫힌 탈출구, 탈출구에서 세는 중인지는 보지 않는다
--   leaving(이미 탈출 처리됨)이면 결과를 다시 적지 않는다. 쓰러진 사람은 deps.lose (죽음으로 끝냄)
-- 끝난 뒤에는 줍기 잠금과 leaving 을 풀지 않는다. 확보 뒤에 주운 것은 저장되지 않아 사라지기 때문
--   → Raid 의 탈출 판정·포탈·잠금 풀기는 TimeUp.isOver() 를 먼저 본다
-- 게임 서비스를 직접 부르지 않고 deps 로 받는다 → Studio 없이 scripts/tests/raid_time_up_logic.lua 로 시험

local TimeUp = {}

local DOWN_WAIT = 0.2 -- 쓰러졌는데 Died 가 아직 안 불렸을 때 다시 보는 간격
local DOWN_TRIES = 10
local SECURE_TRIES = 3

local over = false

function TimeUp.isOver(): boolean
	return over
end

local function try(what: string, fn, ...): (boolean, any)
	local ok, result = pcall(fn, ...)
	if not ok then
		warn(("[Raid] 시간 끝, %s: %s"):format(what, tostring(result)))
	end
	return ok, result
end

-- deps:
--   players() → { Player }          leaving [Player] = true (Raid 의 표 그대로)
--   isDown(player) → boolean        쓰러짐 (고르는 중이거나 체력 0)
--   lose(player) → boolean          죽음으로 끝낸다. 아직 끝낼 죽음이 없으면 false. yield 없음
--   lock(player)                    줍기 잠금          protect(player) 떠날 때까지 다치지 않게
--   report(player)                  결과 "escaped" 기록 (확보보다 먼저여야 같은 저장에 들어간다)
--   secure(player)                  전리품 확보·저장   notify(player) 안내
--   send(player)                    마을로 (이동 중이면 무시됨)
--   spawn, wait                     task.spawn, task.wait   retry 다시 보내는 간격(초)
function TimeUp.run(deps)
	if over then
		return
	end
	over = true

	local function hold(player)
		deps.leaving[player] = true
		try("줍기 잠금", deps.lock, player)
		try("보호", deps.protect, player)
	end

	local function secure(player)
		for _ = 1, SECURE_TRIES do
			if try("전리품 확보", deps.secure, player) or not player.Parent then
				return
			end
			deps.wait(DOWN_WAIT)
		end
	end

	-- 죽음으로 끝났으면 true. 방금 부활을 골라 새 캐릭터를 기다리는 사람도 잠깐 체력 0 이라, 살아나면 false
	local function lostToDeath(player): boolean
		for _ = 1, DOWN_TRIES do
			if not deps.isDown(player) then
				return false
			end
			local ok, ended = try("쓰러진 사람", deps.lose, player)
			if ok and ended then
				return true
			end
			deps.wait(DOWN_WAIT)
		end
		return false
	end

	local function returnToTown(player, late: boolean)
		if late then
			hold(player) -- 시간이 끝난 뒤에 들어온 사람: 성공으로 적지 않고 돌려보내기만
		elseif deps.leaving[player] then
			hold(player)
			secure(player) -- 이미 탈출 처리됨. 이동이 늦어 그사이 주운 것이 있으면 그것까지
		elseif lostToDeath(player) then
			hold(player)
		else
			hold(player)
			try("결과 기록", deps.report, player)
			secure(player)
			try("안내", deps.notify, player)
		end
		while player.Parent do
			deps.spawn(deps.send, player)
			deps.wait(deps.retry)
		end
	end

	-- 사람마다 따로 돌려, 한 사람의 저장이 늦거나 오류가 나도 다른 사람이 기다리지 않게
	local started = {}
	local late = false
	while true do
		for _, player in deps.players() do
			if not started[player] then
				started[player] = true
				deps.spawn(returnToTown, player, late)
			end
		end
		late = true
		deps.wait(1)
	end
end

return TimeUp
