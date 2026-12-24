-- 레이피어 2번 스킬(빠르게 3번 + 강하게 1번) 소리가 남의 화면에서도 나는지 두 명으로 재는 시험 (마을 place, Studio 편집 모드에서 execute_luau, timeout 300). 2026-12-25
-- rapier_sound_two.lua(1번 스킬)를 고쳐 만듦. 플레이어 1 = 찌르는 사람(앞에 허수아비), 플레이어 2 = 14 떨어져서 보는 사람. 임시 스크립트는 끝나면 지운다.
-- 서버가 진짜 SwarmState.flurry 로 찌르게 함: 보통 → 은신한 채로 → 0.2초에 기절
-- 정상: 보는 쪽 찌르기 셋·깨짐이 "3D" 이고 깨짐 번쩍임과 때가 맞음 / 은신 = 깨짐·폭발만 / 기절 = 깨짐 없음, 남은 소리 0. 타격음은 때린 사람에게만
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")

local remote = Instance.new("RemoteEvent")
remote.Name = "TmpSoundProbe"
remote.Parent = RS

local server = Instance.new("Script")
server.Name = "TmpSoundServer"
server.Source = [==[
local STS = game:GetService("StudioTestService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpSoundProbe")
local log = {}
local function add(s) table.insert(log, s) end
remote.OnServerEvent:Connect(function(p, text) add("[" .. p.Name .. "] " .. tostring(text)) end)
local function ready(p)
	local c = p.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	return c and h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") ~= nil
end
task.spawn(function()
	local ok, err = pcall(function()
		local t0 = os.clock()
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 90
		local list = Players:GetPlayers()
		if #list < 2 then add("두 명이 안 들어옴") return end
		task.wait(12)
		local a, b = list[1], list[2]
		local Sv = game.ServerScriptService.Services
		local Inventory, Swarm = require(Sv.Inventory), require(Sv.Skill.SwarmState)
		local WeaponSkill = require(RS.Shared.Util.WeaponSkill)
		local def = require(RS.Shared.Data.Skills).frostwing_swarm
		local state = Inventory.getState(a)
		local weapon = state and state.equipment.Primary and state.weapons[state.equipment.Primary]
		if not weapon then add("든 무기 없음") return end
		weapon.id = "frostwing_rapier"
		local dummy = workspace.Lobby.TrainingDummies:GetChildren()[1]
		for _, grade in { "Epic", "Deicide" } do
			weapon.grade = grade
			Inventory.notifyEquipmentChanged(a)
			task.wait(4)
			local c = a.Character
			local root = c.HumanoidRootPart
			b.Character:PivotTo(root.CFrame * CFrame.new(0, 0, 14))
			dummy:PivotTo(root.CFrame * CFrame.new(0, 0, -6))
			task.wait(1)
			local skill = WeaponSkill.atGrade(def, grade)
			add(("== %s 든 것 %s/%s"):format(grade, tostring(c:GetAttribute("HeldWeaponId")), tostring(c:GetAttribute("HeldGrade"))))
			RS.Remotes.SkillFx:FireAllClients(skill.id, c, { origin = root.CFrame, phase = "begin", duration = skill.duration, grade = grade })
			Swarm.begin(a, c, skill, 10)
			task.wait(3.4)
			for _, how in { "보통", "은신", "기절" } do
				if how == "은신" then c:SetAttribute("Stealthed", true) task.wait(0.2) end
				remote:FireClient(b, a, "start") remote:FireClient(a, a, "start")
				task.wait(0.1)
				Swarm.flurry(a, c, 10)
				if how == "기절" then task.delay(0.2, function() c:SetAttribute("Stunned", true) task.wait(0.5) c:SetAttribute("Stunned", nil) end) end
				task.wait(2.6)
				c:SetAttribute("Stealthed", nil)
				add("-- " .. how)
				remote:FireClient(b, a, "end") remote:FireClient(a, a, "end")
				task.wait(0.5)
			end
			Swarm.stop(a)
			task.wait(0.5)
		end
	end)
	if not ok then add("오류 " .. tostring(err)) end
	task.wait(0.5)
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS

local client = Instance.new("LocalScript")
client.Name = "TmpSoundClient"
client.Source = [==[
local RS, RUN = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpSoundProbe", 60)
local NAME = {
	["109058297417387"] = "날갯짓", ["101718479740246"] = "스밈", ["87563177648988"] = "다 스밈", ["70776261994777"] = "맞힘", ["96995870777088"] = "떨림",
	["122896349011128"] = "폭발(작은)", ["102868160063796"] = "폭발(큰)", ["101256898705044"] = "두 번째", ["123753569648351"] = "타격음",
	["116369366960420"] = "찌르기1", ["117094829115512"] = "찌르기2", ["111451430107983"] = "찌르기3", ["126489550012061"] = "깨짐", ["73384262854033"] = "깨짐(큰)",
}
local T0, target, log, live, lit = 0, nil, {}, {}, {}
local function note(kind) local e = { kind = kind, t = os.clock() - T0 } table.insert(log, e) return e end
local function seen(d)
	if not target or not d:IsA("Sound") then return end
	local n = NAME[d.SoundId:match("%d+") or ""]
	if not n or d.Parent and d.Parent.Name == "SkillSounds" then return end
	local e = note(n)
	e.snd = true
	table.insert(live, { s = d, e = e })
	task.defer(function()
		local p = d.Parent
		local root = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
		e.where = if p and p:IsA("BasePart") and root then ("3D 몸에서 %.1f"):format((p.Position - root.Position).Magnitude) else "평평"
		e.vol = d.Volume
		e.ear = root and ("시점까지 %.0f/%.0f"):format((workspace.CurrentCamera.CFrame.Position - root.Position).Magnitude, d.RollOffMaxDistance) or "?"
	end)
end
workspace.DescendantAdded:Connect(seen)
game:GetService("SoundService").DescendantAdded:Connect(seen)
RUN.Heartbeat:Connect(function()
	for i = #live, 1, -1 do
		local l = live[i]
		if not l.s.Parent then table.remove(live, i) else
			local k = l.s.PlaybackLoudness
			if k > 0 and not l.e.heard then l.e.heard = os.clock() - T0 end
		end
	end
	for _, f in workspace:GetChildren() do -- 깨질 때 번쩍임 (네 번째 번쩍임 Beam)
		if f.Name == "FrostFlurryRig" and f:FindFirstChild("Air") then
			local k = 0
			for _, b in f.Air:GetChildren() do
				if b:IsA("Beam") and b.Texture:find("108287489283271", 1, true) then
					k += 1
					if k ~= 5 and k ~= 6 then
						if b.Enabled and not lit[b] and target then note("  번쩍임 " .. (if k == 4 then "깨짐" else k)) end
						lit[b] = b.Enabled
					end
				end
			end
		end
	end
end)
RS.Remotes.SkillFx.OnClientEvent:Connect(function(_, _, p) if target and type(p) == "table" and (p.phase == "burst" or p.phase == "flurry" or p.phase == "cancel") then note("신호 " .. p.phase) end end)
-- 시작 화면이 카메라를 멀리 잡고 있어 3D 소리가 안 들리므로 보는 사람 뒤로 시점을 옮김
local starts = 0
RUN:BindToRenderStep("TmpEar", Enum.RenderPriority.Last.Value + 99, function()
	local me = game.Players.LocalPlayer.Character
	local r = me and me:FindFirstChild("HumanoidRootPart")
	if r and target then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
		workspace.CurrentCamera.CFrame = r.CFrame * CFrame.new(0, 3, 10)
	end
end)
remote.OnClientEvent:Connect(function(who, tag)
	if tag == "start" then
		T0, target = os.clock(), who
		starts += 1
		table.clear(log) table.clear(live)
	elseif tag == "end" then
		local out, left = {}, 0
		for _, l in live do if l.s.Parent and l.s.IsPlaying and (l.e.kind:find("찌르기") or l.e.kind:find("깨짐")) then left += 1 end end
		for _, e in log do
			table.insert(out, ("%.2f %s"):format(e.t, e.kind) .. (if e.snd then (" [%s, %s, 볼륨 %.2f, %s]"):format(e.where or "?", e.ear or "?", e.vol or 0, if e.heard then ("들림 +%.3f"):format(e.heard - e.t) else "안 들림") else ""))
		end
		remote:FireServer((if who == game.Players.LocalPlayer then "본인 화면" else "보는 화면") .. (" / 남은 2번 소리 %d\n"):format(left) .. table.concat(out, "\n"))
		target = nil
	else
		note(tag)
	end
end)
]==]
client.Parent = SPS

local ok, result = pcall(function()
	return STS:ExecuteMultiplayerTestAsync(2, "flurry_sound")
end)
server:Destroy()
client:Destroy()
remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
