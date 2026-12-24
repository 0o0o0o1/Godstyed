-- 시간이 끝나면 전리품 들고 성공 복귀: 마을 place 편집 모드에서 execute_luau 로 실행. 설명 = docs/handoff/시간끝_복귀.md
-- 아직 Studio 에서 한 번도 안 돌림 (2026-12-24, 클라우드 세션에서 저장소에 남은 코드 조각만 보고 씀)
-- 먼저 scripts/packages/Services/Raid_TimeUp.lua 를 ServerScriptService.Services.Raid 아래 ModuleScript "TimeUp" 으로 넣을 것
-- STAGE 0 = 볼 곳만 뽑기 (고치지 않음) / 1 = 맞는지·문법 검사 (고치지 않음) / 2 = 적용 + 게시 표시
local STAGE = 0
-- 시간이 끝나는 자리: 0단계 결과를 보고 { "옛 글(한 번만 나오는 글)", "새 글" } 로 채운다. 새 글은 task.spawn(onTimeUp) 을 한 번 부르고,
-- 예전 실패 처리(안내·resolveDeath "lost"·결과 기록·전리품 비우기·보내기)는 모두 뺀다. 비어 있으면 1·2단계가 멈춘다
local TIME_UP_SITE = nil

local S, C, R = game.ServerScriptService.Services, game.StarterPlayer.StarterPlayerScripts.Controllers, game.ReplicatedStorage.Shared
local TEXTS = { -- 옛 영어, 새 영어, 새 한국어. 영어 글이 찾는 열쇠라 코드와 LanguageData 를 같이 바꾼다
	{ "Time's up. You failed to escape.", "Time's up. Returning to town with your loot.", "시간이 다 됐습니다. 전리품을 챙겨 마을로 돌아갑니다." },
	{ "When the timer runs out, you fail to extract.", "When the timer runs out, you return to town with your loot.", "시간이 다 되면 전리품을 들고 마을로 돌아갑니다." },
	{ "%s closes in %d min. Get to an exit!", "%s closes in %d min. You'll return to town with your loot.", "%s이(가) %d분 뒤 닫힙니다. 전리품을 들고 마을로 돌아갑니다." },
	{ "Grab loot, then stand in an exit before time runs out. If you die, you lose what you found here.", "Grab loot, then stand in an exit to leave. If time runs out, you still return with your loot. If you die, you lose what you found here.", "전리품을 챙긴 뒤 출구에 서면 탈출합니다. 시간이 다 돼도 전리품을 들고 돌아갑니다. 죽으면 여기서 얻은 것을 잃습니다." },
}
local out = {}
local function add(...) table.insert(out, string.format(...)) end
local function scripts() local t = {} for _, d in { S, C, R } do for _, m in d:GetDescendants() do if m:IsA("LuaSourceContainer") then table.insert(t, m) end end end return t end

if STAGE == 0 then
	local function look(m, words, around)
		if not m then return add("== 없음") end
		add("== %s", m:GetFullName())
		local lines, keep = m.Source:split("\n"), {}
		for i, l in lines do for _, w in words do if l:find(w, 1, true) then for k = math.max(1, i - around), math.min(#lines, i + around) do keep[k] = true end break end end end
		for i, l in lines do if keep[i] then add("%d %s", i, l) end end
	end
	look(S.Raid, { "Time's up", "lifetime", "leaving[", "extracting[", "closes in", "secureAndLeave(", "\"lost\"", "RaidReport.", "function updateExtraction", "function protectArrival", "GameClock" }, 2)
	look(S.Raid:FindFirstChild("RaidReport"), { "function RaidReport.finish", "\"escaped\"", "\"killed\"", "timeout", "Analytics", "Contract", "Tutorial" }, 3)
	look(S.Raid:FindFirstChild("Revive"), { "function Revive.cancel", "ProcessReceipt", "Prompt" }, 6)
	look(S.Inventory, { "function Inventory.secureUnsecured", "function Inventory.setUnsecuredLocked", "function Inventory.notify" }, 14)
	-- 시간 끝·탈출 성공을 따로 다루는 다른 곳
	for _, m in scripts() do
		if m ~= S.Raid and m.Name ~= "LanguageData" then
			for i, l in m.Source:split("\n") do
				for _, w in { "Time's up", "Time ran out", "timer runs out", "closes in %d min", "before time runs out", "\"escaped\"", "resolveDeath", "RaidEndsAt" } do
					if l:find(w, 1, true) then add("%s:%d %s", m:GetFullName():gsub("^.-%.", ""), i, l:sub(1, 200)) break end
				end
			end
		end
	end
	return table.concat(out, "\n")
end

local fails, new = {}, {}
local function edit(m, list)
	local s = new[m] or m.Source
	for i, e in list do
		local a, b = s:find(e[1], 1, true)
		if not a or s:find(e[1], b + 1, true) then table.insert(fails, m.Name .. " #" .. i) continue end
		s = s:sub(1, a - 1) .. e[2] .. s:sub(b + 1)
	end
	new[m] = s
end
assert(TIME_UP_SITE, "TIME_UP_SITE 를 먼저 채울 것 (0단계 결과 보고)")
assert(S.Raid:FindFirstChild("TimeUp"), "S/Raid/TimeUp 모듈을 먼저 넣을 것")
edit(S.Raid, {
	{ "local FallRescue = require(script.Parent.FallRescue)\n", "local FallRescue = require(script.Parent.FallRescue)\nlocal TimeUp = require(script.TimeUp)\n" },
	{ "\tif pendingDeath[player] then\n\t\treturn -- 죽어서 고르는 중", "\tif pendingDeath[player] or TimeUp.isOver() then\n\t\treturn -- 시간이 끝나 모두 돌아가는 중이거나, 죽어서 고르는 중" },
	{ "\t\tif not pendingDeath[player] then\n\t\t\tInventoryService.setUnsecuredLocked(player, false)", "\t\tif not pendingDeath[player] and not TimeUp.isOver() then\n\t\t\tInventoryService.setUnsecuredLocked(player, false)" },
	{ "\t\t\tlocal ok, err = pcall(updateExtraction)", "\t\t\tif TimeUp.isOver() then\n\t\t\t\tbreak -- 시간이 끝나 모두 돌아간다 (TimeUp)\n\t\t\tend\n\t\t\tlocal ok, err = pcall(updateExtraction)" },
	{ "local function watchDeaths(player: Player)\n", [==[
-- 제한시간이 끝났다: 살아 있는 사람은 모두 탈출 성공으로 전리품을 들고 마을로 (2026-12-24 사용자).
-- 죽어서 부활/마을을 고르는 중이던 사람은 죽음으로 끝나 전리품을 잃는다
local function onTimeUp()
	TimeUp.run({
		players = function()
			return Players:GetPlayers()
		end,
		leaving = leaving,
		isDown = function(player)
			local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			return pendingDeath[player] ~= nil or (humanoid ~= nil and humanoid.Health <= 0)
		end,
		lose = function(player)
			return resolveDeath(player, "lost")
		end,
		lock = function(player)
			InventoryService.setUnsecuredLocked(player, true)
		end,
		protect = function(player)
			if player.Character then
				local field = Instance.new("ForceField")
				field.Visible = false
				field.Parent = player.Character
			end
		end,
		report = function(player)
			RaidReport.finish(player, "escaped")
		end,
		secure = InventoryService.secureUnsecured,
		notify = function(player)
			InventoryService.notify(player, "Time's up. Returning to town with your loot.")
		end,
		send = sendToTown,
		spawn = task.spawn,
		wait = task.wait,
		retry = CLOSE_RETRY,
	})
end

local function watchDeaths(player: Player)
]==] },
	TIME_UP_SITE,
})
local language = R.Data.LanguageData
for i, t in TEXTS do
	local used = 0
	for _, m in scripts() do
		local s = new[m] or m.Source
		if m ~= language and s:find(t[1], 1, true) then
			local a, b = s:find(t[1], 1, true)
			while a do used += 1 s = s:sub(1, a - 1) .. t[2] .. s:sub(b + 1) a, b = s:find(t[1], a + #t[2], true) end
			new[m] = s
		end
	end
	add("글 %d: 코드에서 %d곳", i, used)
	-- LanguageData 는 "열쇠 | 영어 | 한국어" 한 줄
	local lines, hit = (new[language] or language.Source):split("\n"), 0
	for k, l in lines do
		local a = l:find(" | " .. t[1] .. " | ", 1, true)
		if a then hit += 1 lines[k] = l:sub(1, a - 1) .. " | " .. t[2] .. " | " .. t[3] end
	end
	if hit ~= 1 then table.insert(fails, "LanguageData 글 " .. i .. " (" .. hit .. "줄)") end
	new[language] = table.concat(lines, "\n")
end
for m, s in new do
	local ok, fn, err = pcall(loadstring, s)
	if not ok or not fn then table.insert(fails, m.Name .. " 문법 " .. tostring(ok and err or fn)) end
	add("%s %d → %d자", m:GetFullName(), #m.Source, #s)
end
if #fails > 0 then return "안 맞는 곳: " .. table.concat(fails, ", ") .. "\n" .. table.concat(out, "\n") end
if STAGE == 2 then
	for m, s in new do m.Source = s .. "\n" end
	game:GetService("ChangeHistoryService"):SetWaypoint("시간 끝 성공 복귀")
end
return (STAGE == 2 and "적용함\n" or "모두 맞음, 아직 안 고침\n") .. table.concat(out, "\n")
