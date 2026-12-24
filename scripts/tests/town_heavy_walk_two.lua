-- 무기를 들고 서기·걷기·달리기·걷기·점프·걷기·서기를 두 명으로 재는 시험 (마을 place, Studio 편집 모드에서 execute_luau 로 실행, timeout 900, 6분쯤. 한두 개만 볼 때는 맨 위 ONLY 에 무기 ID 를 적으면 짧아짐).
-- 걷는 사람(본인) 화면과 보는 사람(상대) 화면에서 무기 축·왼다리 방향을 1.6초 동안 모아 비교한다. 상대 화면은 조금 늦게 보이므로 늦은 만큼 당겨 맞춘 뒤의 평균 차이를 본다.
-- O = 맞춘 뒤 무기 차이 5도 안쪽. "평균 차이"는 당기기 전 평균 방향끼리의 차이(참고).
-- "발" = 본인 화면에서 들기 동작과 기본 걷기 동작의 박자 차이(한 주기 = 100%), 발소리 맞춤(StepSync)이 둘을 같이 끄는지 본다.
-- "대조" 단계 = 고치기 전처럼 Animate 걷기에 들기와 같은 ID 를 넣은 것. X 가 나와야 시험이 문제를 잡아낼 수 있다는 뜻.
-- (2026-12-24 사용자: "상대가 걸을 때 배틀액스를 세워서 들고 다니는 것처럼 보여, 나는 괜찮은데")
-- 3연타 단계 = 공격을 1.5초 누르고 있는 것. "공격" 뒤는 그 화면에서 보인 공격 동작 ID 끝 네 자리 (본인과 상대가 같아야 함). 휘두르는 중이라 각도 차이는 참고만.
-- 시험 창을 누르면 공격이 나가 섞임 → 공격 동작이 보이면 그 단계를 다시 잰다. 가방은 건드리지 않음 (WeaponHolder.attach 로 손에만 붙임)
local ONLY = "" -- 예: "frostwing_rapier cinderbrand" (비우면 전부)
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local remote = Instance.new("RemoteEvent") remote.Name = "TmpWalkProbe" remote.Parent = RS

local server = Instance.new("Script") server.Name = "TmpWalkServer"
server.Source = ("local ONLY = %q\n"):format(ONLY) .. [==[
-- { 무기, 등급, 대조 단계를 할지, 3연타 단계를 할지 }
local WEAPONS = { { "battle_axe", "Rare", true }, { "battle_axe", "Legendary" }, { "nail_bat", "Common" }, { "cinderbrand", "Common", false, true }, { "frostwing_rapier", "Legendary", false, true }, { "cinderbrand", "Legendary" }, { "karambit", "Common", false, true }, { "stone_spear", "Common" } }
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpWalkProbe")
local log = {}
local function add(s) table.insert(log, s) end
local role, got, ticket = {}, {}, 0
remote.OnServerEvent:Connect(function(p, id, r) if id == ticket then got[role[p] or p.Name] = r end end)
local function ready(p) local c = p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return c and h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") ~= nil end
local function deg(a, b) return math.deg(a:Angle(b)) end
-- 다리가 앞뒤로 움직인 폭(도)
local function sweep(list) local lo, hi = math.huge, -math.huge for _, v in list do local d = math.deg(math.atan2(-v.Z, -v.Y)) lo, hi = math.min(lo, d), math.max(hi, d) end return hi - lo end
local function mean(list) local s = Vector3.zero for _, v in list do s += v end return s.Unit end
-- 상대 표본을 lag 초 당겨 본인 표본과 견준 평균 각도 (lag 는 무기와 다리 차이의 합이 가장 작은 것)
local function gap(x, y, key, lag)
	local sum, n, j = 0, 0, 1
	for i, t in x.t do
		while j < #y.t and y.t[j + 1] <= t + lag do j += 1 end
		if y.t[j] <= t + lag and y.t[j + 1] then
			local k = math.clamp((t + lag - y.t[j]) / math.max(y.t[j + 1] - y.t[j], 1e-4), 0, 1)
			local v = y[key][j]:Lerp(y[key][j + 1], k)
			sum += deg(x[key][i], v) n += 1
		end
	end
	return if n >= 4 then sum / n else math.huge
end
local function measure(a, label, seconds, combo)
	for try = 1, 3 do
		ticket += 1 got = {}
		remote:FireAllClients("probe", a, ticket, seconds)
		if combo then remote:FireClient(a, "combo") end
		local t0 = os.clock()
		repeat task.wait(0.05) until (got["본인"] and got["상대"]) or os.clock() - t0 > seconds + 4
		local x, y = got["본인"], got["상대"]
		if not (x and y and x.t and y.t and #x.t > 5 and #y.t > 5) then
			if try == 3 then add(("X %s: 못 잼 (본인 %s, 상대 %s)"):format(label, x and (x.err or #x.t) or "답 없음", y and (y.err or #y.t) or "답 없음")) end
			task.wait(0.5) continue
		end
		if (x.attack or y.attack) and not combo and try < 3 then task.wait(1.5) continue end
		local best, lag = math.huge, 0
		for l = -0.1, 0.4, 0.02 do local g = gap(x, y, "w", l) + gap(x, y, "leg", l) if g < best then best, lag = g, l end end
		best = gap(x, y, "w", lag)
		add(("%s %s: 무기 %.0f도 · 왼다리 %.0f도 (%.2f초 늦음, 평균 차이 %.0f) 기울기 본인 %.0f 상대 %.0f · 다리 폭 본인 %.0f 상대 %.0f%s%s\n    본인 %s\n    상대 %s"):format(
			combo and (x.seen == y.seen and "O" or "X") or best <= 5 and "O" or "X", label, best, gap(x, y, "leg", lag), lag, deg(mean(x.w), mean(y.w)), deg(mean(x.w), Vector3.yAxis), deg(mean(y.w), Vector3.yAxis), sweep(x.leg), sweep(y.leg),
			x.phase and (" · 발 %.0f%%"):format(x.phase * 100) or "", combo and (" · 공격 본인 [%s] 상대 [%s]"):format(x.seen, y.seen) or (x.attack or y.attack) and " · 공격 섞임" or "", x.text, y.text))
		return
	end
end
task.spawn(function()
	local ok, err = pcall(function()
		local t0 = os.clock()
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 90
		local list = Players:GetPlayers() add(("플레이어 %d명, %.0f초"):format(#list, os.clock() - t0))
		if #list < 2 then return end
		task.wait(12)
		local a, b = list[1], list[2] role[a] = "본인" role[b] = "상대"
		local WH = require(game.ServerScriptService.Services.Combat.WeaponHolder)
		local defs = {} for _, d in require(RS.Shared.Data.Weapons.MeleeWeapons) do if type(d) == "table" and d.id then defs[d.id] = d end end
		-- 넓고 빈 바닥 (하늘 위 판)
		local pad = Instance.new("Part") pad.Anchored = true pad.Size = Vector3.new(600, 2, 600) pad.CFrame = CFrame.new(2460, 1200, -2532) pad.Parent = workspace
		task.wait(1)
		for i, w in WEAPONS do
			if ONLY ~= "" and not ONLY:find(w[1], 1, true) then continue end
			local def = defs[w[1]]
			if not def then add("무기 없음 " .. w[1]) continue end
			a.Character:PivotTo(CFrame.new(2460, 1205, -2532)) b.Character:PivotTo(CFrame.new(2475, 1205, -2532))
			WH.attach(a.Character, def, w[2])
			add("== " .. w[1] .. " " .. w[2] .. " (" .. tostring(def.weaponType) .. ")")
			task.wait(if i == 1 then 6 else 2.5)
			local steps = { { "서기", 0, 1, nil, 0.8 }, { "걷기", 1, 1.6 }, { "달리기", 1, 1.6, "sprint" }, { "달린 뒤 걷기", -1, 1.6, "stop" }, { "점프", -1, 0.2, "jump", 0.45 }, { "착지 뒤 걷기", -1, 1.6 }, { "다시 서기", 0, 1.2, nil, 0.8 } }
			if w[3] then table.insert(steps, { "대조(고치기 전 방식) 걷기", 1, 1.6, "old" }) end
			if w[4] then table.insert(steps, { "제자리 3연타", 0, 0.3, nil, 2.2, true }) table.insert(steps, { "걷는 중 3연타", -1, 1.2, nil, 2.2, true }) table.insert(steps, { "공격 뒤 걷기", -1, 0.6 }) end
			for _, s in steps do
				remote:FireClient(a, "move", Vector3.new(0, 0, s[2]), s[4])
				task.wait(s[3])
				measure(a, s[1], s[5] or 1.6, s[6])
			end
			remote:FireClient(a, "move", Vector3.zero, if w[3] then "restore" else nil)
		end
	end)
	if not ok then add("오류 " .. tostring(err)) end
	task.wait(1)
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS

local client = Instance.new("LocalScript") client.Name = "TmpWalkClient"
client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpWalkProbe")
local HOLD = require(RS.Shared.Config.CombatConfig).ANIMATIONS.R15.holdByType
local PHASES = require(RS.Shared.Config.MovementConfig).STEP_PHASES
local move, kept = Vector3.zero, {}
RunService:BindToRenderStep("TmpMove", 9999, function() local c = Players.LocalPlayer.Character local h = c and c:FindFirstChildOfClass("Humanoid") if h and move ~= Vector3.zero then h:Move(move, false) end end)
local function numeric(track) return track.Animation and track.Animation.AnimationId:match("(%d+)$") or "?" end
remote.OnClientEvent:Connect(function(kind, x, id, seconds)
	if kind == "combo" then
		local cc = require(Players.LocalPlayer.PlayerScripts.Controllers.CombatController) local t = os.clock()
		while os.clock() - t < 1.5 do cc.attack() task.wait(0.05) end
		return
	end
	if kind == "move" then
		move = x
		local c = Players.LocalPlayer.Character
		if id == "sprint" then RS.Remotes.MovementAction:FireServer("Sprint", true) elseif id == "stop" then RS.Remotes.MovementAction:FireServer("Sprint", false)
		elseif id == "jump" then c.Humanoid.Jump = true
		elseif id == "old" then for _, n in { "walk", "run" } do for _, an in c.Animate[n]:GetChildren() do if an:IsA("Animation") then kept[an] = an.AnimationId an.AnimationId = HOLD[c:GetAttribute("HeldWeaponType")] end end end
		elseif id == "restore" then for an, old in kept do an.AnimationId = old end kept = {} end
		return
	end
	local c = x.Character local hold = c and c:FindFirstChild("HeldWeapon") local handle = hold and hold:FindFirstChild("Handle")
	if not handle then remote:FireServer(id, { err = "무기 안 보임" }) return end
	local root, hum = c.HumanoidRootPart, c.Humanoid
	local r = { t = {}, w = {}, leg = {}, attack = false }
	local t0, worst, seen, order = os.clock(), nil, {}, {}
	repeat
		RunService.PreRender:Wait()
		table.insert(r.t, workspace:GetServerTimeNow())
		table.insert(r.w, root.CFrame:VectorToObjectSpace(handle.CFrame.UpVector).Unit)
		table.insert(r.leg, root.CFrame:VectorToObjectSpace(c.LeftFoot.Position - c.LeftUpperLeg.Position).Unit)
		local first
		for _, t in hum.Animator:GetPlayingAnimationTracks() do
			if t.Priority.Value >= Enum.AnimationPriority.Action2.Value and t.Priority ~= Enum.AnimationPriority.Core and t.WeightCurrent > 0.05 then r.attack = true local n = numeric(t):sub(-4) if t.WeightCurrent > 0.5 and not seen[n] then seen[n] = true table.insert(order, n) end end
			local ph = PHASES["rbxassetid://" .. numeric(t)]
			if ph and t.Length > 0 and t.WeightCurrent > 0.1 then
				local p = t.TimePosition / t.Length - ph
				if first then worst = math.max(worst or 0, math.abs((p - first + 0.5) % 1 - 0.5)) else first = p end
			end
		end
	until os.clock() - t0 >= seconds
	r.phase = worst r.seen = table.concat(order, " ")
	local L = {}
	for _, t in hum.Animator:GetPlayingAnimationTracks() do table.insert(L, ("%s:%s %.2f x%.2f"):format(numeric(t):sub(-4), t.Priority.Name, t.WeightCurrent, t.Speed)) end
	table.sort(L)
	r.text = ("속도 %.0f, %d장 | %s"):format(root.AssemblyLinearVelocity.Magnitude, #r.t, table.concat(L, " / "))
	remote:FireServer(id, r)
end)
]==]
client.Parent = SPS

local ok, result = pcall(function() return STS:ExecuteMultiplayerTestAsync(2, "heavywalk") end)
server:Destroy() client:Destroy() remote:Destroy()
return tostring(ok) .. "\n" .. tostring(result)
