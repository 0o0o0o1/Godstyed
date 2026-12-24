-- 시간 끝 복귀(S/Raid/TimeUp) 논리 시험. 가짜 사람·가방·시계로 돌려 맵과 저장을 건드리지 않는다. 1초 안에 끝남.
-- Studio: 편집 모드 execute_luau 에 그대로. Studio 없이: Luau 실행기에서 전역 LoadTimeUp(새 모듈을 돌려주는 함수)을 넣고 실행
-- Raid 쪽 함수(secureAndLeave·resolveDeath·Died)는 2026-12-24 Raid 코드를 본뜬 것 → 진짜 Raid 확인은 두 명 시험으로 따로
local load = LoadTimeUp or function()
	return require(game:GetService("ServerScriptService").Services.Raid.TimeUp:Clone())
end
local out, failed = {}, 0
local function check(name, ok, info)
	if not ok then failed += 1 end
	table.insert(out, (ok and "통과 " or "실패 ") .. name .. (info and " — " .. tostring(info) or ""))
end

local LEAVE_RETRY, RETRY = 5, 5
local function world()
	local W = { clock = 0, threads = {}, errors = {}, players = {}, leaving = {}, pendingDeath = {}, TimeUp = load(), slow = {}, failSecure = {}, failReport = {}, failSend = {} }
	local function resume(co, ...)
		local ok, t = coroutine.resume(co, ...)
		if not ok then table.insert(W.errors, tostring(t)) elseif coroutine.status(co) ~= "dead" then table.insert(W.threads, { co = co, at = W.clock + t }) end
	end
	function W.spawn(fn, ...) resume(coroutine.create(fn), ...) end
	function W.wait(t) coroutine.yield(t) end
	function W.delay(t, fn) W.spawn(function() W.wait(t) fn() end) end
	function W.run(seconds)
		local stop = W.clock + seconds
		while true do
			local best
			for i, th in W.threads do if th.at <= stop and (not best or th.at < W.threads[best].at) then best = i end end
			if not best then break end
			local th = table.remove(W.threads, best)
			W.clock = math.max(W.clock, th.at)
			resume(th.co)
		end
		W.clock = stop
	end
	-- 가짜 사람: loot 전리품 칸, bag 확보한 것, reports 결과 기록, sends 이동 시도
	function W.join(name, loot)
		local p = { Name = name, Parent = "Players", health = 100, loot = loot or 0, bag = 0, dropped = 0, locked = false, reports = {}, sends = 0, notes = 0, safe = false }
		table.insert(W.players, p)
		return p
	end
	function W.pickup(p) if not p.locked and p.Parent then p.loot += 1 return true end return false end
	function W.secure(p)
		if (W.failSecure[p] or 0) > 0 then W.failSecure[p] -= 1 error("저장 오류") end
		p.bag += p.loot p.loot = 0
		if W.slow[p] then W.wait(W.slow[p]) end
	end
	function W.report(p, what) if W.failReport[p] then error("기록 오류") end table.insert(p.reports, what) end
	function W.send(p)
		p.sends += 1
		if (W.failSend[p] or 0) > 0 then W.failSend[p] -= 1 return end
		W.wait(1) W.quit(p)
	end
	function W.quit(p) p.Parent = nil W.leaving[p] = nil local i = table.find(W.players, p) if i then table.remove(W.players, i) end end
	function W.resolveDeath(p, outcome)
		if not W.pendingDeath[p] then return false end
		W.pendingDeath[p] = nil p.locked = false
		if outcome == "revive" then p.reports = {} W.delay(1, function() p.health = 100 end) return true end
		W.report(p, "killed") p.dropped += p.loot p.loot = 0
		return true
	end
	-- 마을로 / 카운트다운 끝 (Revive.leave → sendDeadToTown)
	function W.leave(p) if W.resolveDeath(p, "drop") then W.spawn(function() while p.Parent do W.send(p) W.wait(RETRY) end end) end end
	function W.die(p, delayed)
		p.health = 0
		local function died() if W.leaving[p] then return end W.pendingDeath[p] = {} p.locked = true end
		if delayed then W.delay(delayed, died) else died() end
	end
	function W.secureAndLeave(p)
		if W.pendingDeath[p] or W.TimeUp.isOver() then return end
		W.leaving[p] = true p.locked = true
		W.delay(LEAVE_RETRY, function() if not W.pendingDeath[p] and not W.TimeUp.isOver() then p.locked = false end end)
		W.report(p, "escaped") W.secure(p) W.spawn(W.send, p)
	end
	function W.timeUp()
		W.spawn(W.TimeUp.run, {
			players = function() return table.clone(W.players) end, leaving = W.leaving,
			isDown = function(p) return W.pendingDeath[p] ~= nil or p.health <= 0 end,
			lock = function(p) p.locked = true end, protect = function(p) p.safe = true end,
			report = function(p) W.report(p, "escaped") end, secure = W.secure, notify = function(p) p.notes += 1 end,
			send = W.send, spawn = W.spawn, wait = W.wait, retry = RETRY,
		})
	end
	return W
end
local function show(p) return ("확보 %d, 남음 %d, 잃음 %d, 결과 [%s], 이동 %d번"):format(p.bag, p.loot, p.dropped, table.concat(p.reports, ","), p.sends) end
local function won(p, n) return p.bag == n and p.loot == 0 and p.dropped == 0 and table.concat(p.reports, ",") == "escaped" and p.Parent == nil end
local function lost(p, n) return p.bag == 0 and p.loot == 0 and p.dropped == n and table.concat(p.reports, ",") == "killed" and p.Parent == nil end

do -- 한 서버에 여러 상태가 섞임
	local W = world()
	local alive, down, late0, gone = W.join("살아 있음", 3), W.join("고르는 중", 4), W.join("Died 전", 2), W.join("막 탈출함", 5)
	W.die(down) W.die(late0, 0.1) W.secureAndLeave(gone)
	W.timeUp()
	W.secureAndLeave(alive) -- 같은 순간 탈출구에서 세기가 끝남
	check("시간이 끝나면 바로 줍기 잠금·보호", not W.pickup(alive) and alive.safe)
	W.run(20)
	check("살아 있는 사람 성공 복귀", won(alive, 3) and alive.notes == 1, show(alive))
	check("고르는 중이면 20초가 지나도 그대로 기다림", down.Parent ~= nil and down.loot == 4 and #down.reports == 0 and down.sends == 0 and W.pendingDeath[down] ~= nil, show(down))
	check("체력 0 인데 Died 가 늦게 불려도 기다림", late0.Parent ~= nil and late0.loot == 2 and W.pendingDeath[late0] ~= nil, show(late0))
	W.resolveDeath(down, "revive") W.leave(late0) W.run(20)
	check("기다렸다 부활하면 전리품 들고 복귀", won(down, 4) and down.notes == 1, show(down))
	check("기다렸다 마을로 를 고르면 전리품을 잃고 복귀, 안내 없음", lost(late0, 2) and late0.notes == 0, show(late0))
	check("막 탈출한 사람 두 번 처리 안 됨", won(gone, 5), show(gone))
	check("오류 없음", #W.errors == 0, W.errors[1])
end
do -- 방금 부활을 골라 새 캐릭터를 기다리는 중
	local W = world() local p = W.join("부활 중", 3)
	W.die(p) W.resolveDeath(p, "revive") W.timeUp() W.run(20)
	check("부활을 고른 직후면 전리품 들고 복귀", won(p, 3), show(p))
end
do -- 고르는 중에 게임을 끔
	local W = world() local p = W.join("고르다 나감", 3)
	W.die(p) W.timeUp() W.run(3) W.resolveDeath(p, "drop") W.quit(p) W.run(20)
	check("고르다 게임을 끄면 죽음으로 끝, 더 안 보냄", p.dropped == 3 and p.bag == 0 and table.concat(p.reports, ",") == "killed" and p.sends == 0 and #W.errors == 0, show(p))
end
do -- 이동 실패가 이어짐 + 그 전 탈출 시도의 잠금 풀기가 나중에 돎
	local W = world() local p, q = W.join("이동 실패", 3), W.join("탈출 이동 실패", 2)
	W.failSend[p], W.failSend[q] = 3, 4
	W.secureAndLeave(q) W.run(1) W.timeUp()
	local picked = 0
	for _ = 1, 12 do W.run(1) for _, x in { p, q } do if x.Parent and W.pickup(x) then picked += 1 end end end
	W.die(p) W.run(30)
	check("이동 실패가 이어져도 확보·기록 한 번, 이동만 다시", won(p, 3) and p.sends == 4 and won(q, 2), show(p) .. " / " .. show(q))
	check("기다리는 동안 못 주움, 죽어도 안 잃음", picked == 0 and p.dropped == 0, picked .. "개 주움")
end
do -- 저장·기록 오류, 느린 저장
	local W = world() local a, b, c = W.join("저장 오류", 3), W.join("기록 오류", 2), W.join("느린 저장", 4)
	W.failSecure[a], W.failReport[b], W.slow[c] = 1, true, 8
	local d = W.join("보통", 1)
	W.timeUp() W.run(2)
	check("한 사람 저장이 느려도 다른 사람은 바로 떠남", won(d, 1) and c.Parent ~= nil and c.sends == 0, show(d))
	W.run(30)
	check("저장이 한 번 실패하면 다시 확보", won(a, 3), show(a))
	check("결과 기록이 실패해도 아이템은 확보", b.bag == 2 and b.Parent == nil, show(b))
	check("느린 저장은 끝난 뒤 이동", won(c, 4) and c.sends == 1, show(c))
end
do -- 끝난 뒤 들어온 사람, 두 번 부르기, 도중에 나감
	local W = world() local p, r = W.join("먼저", 1), W.join("도중에 나감", 2)
	W.failSend[r] = 99
	W.timeUp() W.timeUp() W.run(0.5) W.quit(r)
	local q = W.join("늦게 들어옴")
	W.run(20)
	check("두 번 불러도 한 번만", won(p, 1) and p.sends == 1, show(p))
	check("늦게 들어온 사람은 성공으로 안 적고 돌려보냄", #q.reports == 0 and q.Parent == nil, show(q))
	check("도중에 나가도 확보됨, 더 안 보냄", r.bag == 2 and r.sends == 1 and #W.errors == 0, show(r))
end
table.insert(out, 1, failed == 0 and ("모두 통과 (%d)"):format(#out) or ("실패 %d / %d"):format(failed, #out))
return table.concat(out, "\n")
