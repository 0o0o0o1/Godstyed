-- 대장간 안내(ForgeGuide) 시험 (마을 place 편집 모드에서 execute_luau, timeout 300). 가짜 플레이어 1명.
-- 서버가 이야기 단계를 흉내 내 보내고(StoryUpdate), 클라이언트가 대장간 창을 연 채 탭을 바꿔 가며 안내 글자를 읽는다.
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local remote = Instance.new("RemoteEvent") remote.Name = "TmpGuideProbe" remote.Parent = RS
local server = Instance.new("Script") server.Name = "TmpGuideServer"
server.Source = [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local Sv = game.ServerScriptService.Services
local Inv, Level = require(Sv.Inventory), require(Sv.Level)
local Logic = require(Sv.Inventory.InventoryLogic)
local remote = RS:WaitForChild("TmpGuideProbe")
local log, errs, reply = {}, {}, nil
local function add(s) table.insert(log, s) end
local function err(side, m) if not (m:find("TexturePack") or m:find("MaterialService") or m:find("permission")) and #errs < 20 then table.insert(errs, side .. m:sub(1, 260)) end end
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then err("S ", m) end end)
local diag = {} remote.OnServerEvent:Connect(function(_, k, v, dg) if k == "err" then err("C ", v) else diag = dg or {} reply = v end end)
task.spawn(function()
	local ok, e = pcall(function()
		local t0 = os.clock() local p
		repeat task.wait(0.5) p = Players:GetPlayers()[1] until (p and p.Character and p.Character:FindFirstChild("HumanoidRootPart") and Inv.getState(p)) or os.clock() - t0 > 90
		task.wait(14)
		Level.setLevel(p, 5)
		local st = Inv.getState(p)
		local zone = game:GetService("CollectionService"):GetTagged(require(RS.Shared.Config.EnhanceConfig).ZONE_TAG)[1]
		local update = RS:FindFirstChild(require(RS.Shared.Config.StoryQuestConfig).UPDATE_REMOTE, true)
		local craft = require(RS.Shared.Config.CraftConfig)
		local function weapon(uid, id, level, trait) local w = Logic.newWeapon(id) w.uid = uid w.level = level if trait then w.traits = { { id = trait, value = 1 } } end return w end
		local function setup(equipLevel, list, items)
			for k in st.weapons do st.weapons[k] = nil end for k in st.bag do st.bag[k] = nil end for k in st.equipment do st.equipment[k] = nil end
			Logic.addWeapon(st, weapon("eq", "rusty_greatsword", equipLevel), true)
			local slot for s, x in st.bag do if x.uid == "eq" then slot = s end end
			local r = Logic.equipWeapon(st, slot, "Primary", 5)
			for _, w in list do Logic.addWeapon(st, w, true) end
			for _, i in items or {} do Logic.addItemForced(st, i[1], i[2]) end
			Inv.notify(p, nil)
			return r and (r.ok and "장착됨" or tostring(r.reason))
		end
		local function run(name, step, phase, ops, want)
			local on = true
			task.spawn(function() while on do update:FireClient(p, { chapter = 1, started = true, done = false, index = 4, total = 6, step = step, ready = false, phase = phase, unlocked = true }) task.wait(0.4) end end)
			task.wait(0.6) reply = nil remote:FireClient(p, zone.Position, ops)
			local s = os.clock() repeat task.wait(0.1) until reply or os.clock() - s > 15 on = false
			local got = table.concat(reply or { "응답 없음" }, " → ")
			add((got == want and "통과 " or "실패 ") .. name .. ": " .. got .. (got ~= want and "   (기대 " .. want .. ") " .. table.concat(diag, " ") or ""))
		end
		local mats, recipe = {}, craft.get("novice's_sword")
		for _, m in recipe and recipe.materials or {} do table.insert(mats, { m.id, m.amount }) end table.insert(mats, { craft.PEARLS[1], 1 })
		add(tostring(setup(1, { weapon("w4", "novice's_sword", 4), weapon("w5", "novice's_sword", 5) })))
		run("흡수: 4레벨 검을 가리킴 (5레벨 여분이 있어도)", "absorb", nil, { "tab:Absorb", "read", "slot:target=eq", "read", "where:w4" }, "CLICK YOUR WEAPON → NOW THE LEVEL 4 SWORD → 맞음")
		setup(5, { weapon("w4", "novice's_sword", 4) })
		run("흡수: 먹일 수 없으면 안내로 막지 않음", "absorb", nil, { "tab:Absorb", "read" }, "없음") -- 다른 탭에서는 진짜 서버가 몇 초마다 ready 로 바꿔 줘 안내가 사라진다 (여기 가짜 서버는 안 바꿈)
		setup(1, {})
		run("제작: 재료가 없으면 다른 탭 자유", "craft", nil, { "tab:Enhance", "read" }, "없음")
		setup(1, {}, mats)
		run("제작: 재료가 있으면 제작 탭 안내", "craft", nil, { "tab:Enhance", "read" }, "CRAFT TAB")
		setup(1, {})
		run("이식: 만든 검을 잃으면 막지 않음", "craft", "transplant", { "tab:Craft", "read" }, "없음")
		setup(1, { weapon("nw", "novice's_sword", 1, "fleet") })
		run("이식: 검이 있으면 이식 탭 안내", "craft", "transplant", { "tab:Craft", "read" }, "TRANSPLANT TAB")
	end)
	if not ok then add("시험 스크립트 오류 " .. tostring(e)) end
	add("--- 오류 " .. #errs) for _, x in errs do add(x) end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS
local client = Instance.new("LocalScript") client.Name = "TmpGuideClient"
client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local player = Players.LocalPlayer
local remote = RS:WaitForChild("TmpGuideProbe", 60)
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then remote:FireServer("err", m:sub(1, 260)) end end)
-- 시험 플레이어는 시작 화면을 못 넘겨서 시작 화면(IntroController)이 안내 화면을 꺼 둔다 → Enabled 는 보지 않고 Target 이 보이는지만 본다
local function guide() local g = player.PlayerGui:FindFirstChild("StoryWindowGuide") local box = g and g:FindFirstChild("Target") if not (g and box and box.Visible) then return "없음", nil end for _, d in g:GetDescendants() do if d:IsA("TextLabel") and d.Text ~= "" then return d:GetAttribute("LangSource") or d.Text, box end end return "글자 없음", box end
remote.OnClientEvent:Connect(function(pos, ops)
	local B = require(player.PlayerScripts.Controllers.BlacksmithController)
	local root = player.Character.HumanoidRootPart
	local out, diag = {}, {}
	local t0 = os.clock()
	repeat root.CFrame = CFrame.new(pos + Vector3.new(0, 3, 0)) root.AssemblyLinearVelocity = Vector3.zero task.wait(0.2) until B.openMode() or os.clock() - t0 > 6
	task.wait(1)
	if not B.openMode() then table.insert(out, "대장간 창이 안 열림") end
	for _, op in ops do
		local k, v = op:match("^(%w+):?(.*)$")
		if k == "tab" then B.view(B.openMode() or "Craft").callbacks.onTab(v) task.wait(1.6)
		elseif k == "slot" then local s, uid = v:match("(%w+)=(.+)") local view = B.view(B.openMode()) view.state.slots[s] = uid if view.render then view:render(view.inventory) end task.wait(1)
		elseif k == "read" then
			local got = guide() table.insert(out, got)
			if got == "없음" then
				local S = require(player.PlayerScripts.Controllers.StoryQuestController) local d = S.chapter(1) or {}
				local view = B.view(B.openMode() or "Craft") local win = view and view.gui and view.gui:FindFirstChild("Window") local tabs = win and win:FindFirstChild("Tabs")
				local frames = 0 local c = RunService.RenderStepped:Connect(function() frames += 1 end) task.wait(0.5) c:Disconnect()
				local g0 = player.PlayerGui:FindFirstChild("StoryWindowGuide") local kids = {} for _, d in g0 and g0:GetChildren() or {} do if d:IsA("GuiObject") then table.insert(kids, d.Name .. "/" .. tostring(d.Visible) .. "/" .. tostring(d.AbsoluteSize)) end end
				local L = require(player.PlayerScripts.Controllers.LevelController) local inv = B.inventory() local ws = {} for _, w in inv and inv.weapons or {} do table.insert(ws, tostring(w.uid) .. " Lv" .. tostring(w.level) .. " 특성" .. tostring(w.traits and #w.traits)) end local bg = {} for _, s in inv and inv.bag or {} do table.insert(bg, tostring(s.id) .. "x" .. tostring(s.amount)) end
				table.insert(diag, "안내틀 켜짐=" .. tostring(g0 and g0.Enabled) .. " {" .. table.concat(kids, ", ") .. "} 내 레벨=" .. tostring(L.getLevel()) .. " 무기{" .. table.concat(ws, ", ") .. "} 가방{" .. table.concat(bg, ", ") .. "}")
				local n = 0 for _ in (view and view.byUid) or {} do n += 1 end
				table.insert(diag, ("[%s 단계=%s phase=%s ready=%s done=%s 창=%s 켜짐=%s 크기=%s 탭=%s 무기=%d 프레임=%d 안내틀=%s 이야기코드=%s]"):format(op, tostring(d.step), tostring(d.phase), tostring(d.ready), tostring(d.done), tostring(B.openMode()), tostring(view and view.gui and view.gui.Enabled), tostring(view and view.gui and view.gui.AbsoluteSize), tostring(tabs and #tabs:GetChildren()), n, frames, tostring(player.PlayerGui:FindFirstChild("StoryWindowGuide") ~= nil), tostring(d.index)))
			end
		elseif k == "where" then
			local _, box = guide() local ok = false local view = B.view(B.openMode())
			local order = require(player.PlayerScripts.Controllers.BlacksmithController.WeaponList).build(view.inventory, true)
			local cell = view.grid:FindFirstChild("Weapon" .. tostring(table.find(order, v)))
			ok = box ~= nil and cell ~= nil and (cell.AbsolutePosition + cell.AbsoluteSize / 2 - box.AbsolutePosition - box.AbsoluteSize / 2).Magnitude < 40
			table.insert(out, ok and "맞음" or "다른 칸")
		end
	end
	remote:FireServer("ok", out, diag)
end)
]==]
client.Parent = SPS
local ok, result = pcall(function() return STS:ExecuteMultiplayerTestAsync(1, "guide") end)
server:Destroy() client:Destroy() remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
