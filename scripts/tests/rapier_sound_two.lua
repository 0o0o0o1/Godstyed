-- 레이피어 1번 스킬 소리가 남의 화면에서도 나는지 두 명으로 재는 시험 (마을 place, Studio 편집 모드에서 execute_luau, timeout 300). 2026-12-24
-- 플레이어 1 = 레이피어를 든 사람, 플레이어 2 = 14 떨어져서 보는 사람. 임시 스크립트는 끝나면 지운다.
-- 서버가 진짜 SwarmState 로 켜고(begin) 맞힌 것으로 침(basicHit). 보는 쪽에서 난 소리마다 자리·거리·들렸는지를 글로 돌려준다.
-- 정상: 보는 쪽 소리가 모두 "3D" 이고 몸에서 가까움, 맞힘 횟수마다 한 번, 은신하면 폭발 말고는 소리 없음, 스킬이 꺼진 뒤에는 떨림이 남지 않음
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
		for _, grade in { "Uncommon", "Deicide" } do
			weapon.grade = grade
			Inventory.notifyEquipmentChanged(a)
			task.wait(4)
			local c = a.Character
			local root = c.HumanoidRootPart
			b.Character:PivotTo(root.CFrame * CFrame.new(0, 0, 14))
			task.wait(1)
			local skill = WeaponSkill.atGrade(def, grade)
			add(("== %s 든 것 %s/%s, 필요한 횟수 %d"):format(grade, tostring(c:GetAttribute("HeldWeaponId")), tostring(c:GetAttribute("HeldGrade")), skill.burstHits))
			remote:FireClient(b, a, "start")
			remote:FireClient(a, a, "start")
			RS.Remotes.SkillFx:FireAllClients(skill.id, c, { origin = root.CFrame, phase = "begin", duration = skill.duration, grade = grade })
			Swarm.begin(a, c, skill, 10)
			task.wait(3.5)
			local target = b.Character:FindFirstChildOfClass("Humanoid")
			local info = { hits = { { target = target } }, facing = root.CFrame.LookVector, spec = { range = 8 } }
			for _ = 1, skill.burstHits - 1 do
				Swarm.basicHit(a, info)
				task.wait(0.7)
			end
			task.wait(0.8)
			Swarm.basicHit(a, info)
			task.wait(1.5)
			if grade == "Deicide" then -- 은신한 채로는 맞힘·떨림 소리가 새면 안 됨
				remote:FireClient(b, a, "== 은신한 채로")
				c:SetAttribute("Stealthed", true)
				task.wait(0.2)
				for _ = 1, skill.burstHits - 1 do Swarm.basicHit(a, info) task.wait(0.7) end
				c:SetAttribute("Stealthed", nil)
				remote:FireClient(b, a, "== 은신 풀림")
				task.wait(1.5)
			end
			Swarm.stop(a)
			task.wait(0.4)
			remote:FireClient(b, a, "end")
			remote:FireClient(a, a, "end")
			task.wait(1.5)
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
}
local T0, target, log, live = 0, nil, {}, {}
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
			l.e.playing = l.s.IsPlaying
		end
	end
end)
RS.Remotes.SkillFx.OnClientEvent:Connect(function(_, _, p) if target and type(p) == "table" and p.phase == "burst" then note("신호 burst") end end)
-- 시작 화면이 카메라를 멀리 잡고 있어 3D 소리가 안 들리므로, 두 번째 등급부터는 보는 사람 뒤로 시점을 옮김 (첫 등급은 그대로 재서 견줌)
local starts = 0
RUN:BindToRenderStep("TmpEar", Enum.RenderPriority.Last.Value + 99, function()
	local me = game.Players.LocalPlayer.Character
	local r = me and me:FindFirstChild("HumanoidRootPart")
	if starts >= 2 and r and target then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
		workspace.CurrentCamera.CFrame = r.CFrame * CFrame.new(0, 3, 10)
	end
end)
local hooked = {}
remote.OnClientEvent:Connect(function(who, tag)
	if tag == "start" then
		T0, target = os.clock(), who
		starts += 1
		table.clear(log) table.clear(live)
		local c = who.Character
		if not hooked[c] then
			hooked[c] = true
			c:GetAttributeChangedSignal("SwarmHits"):Connect(function() note("횟수=" .. tostring(c:GetAttribute("SwarmHits"))) end)
		end
	elseif tag == "end" then
		local out, left = {}, 0
		for _, l in live do if l.s.Parent and l.s.IsPlaying and l.e.kind == "떨림" then left += 1 end end
		for _, e in log do
			table.insert(out, ("%.2f %s"):format(e.t, e.kind) .. (if e.snd then (" [%s, %s, 볼륨 %.2f, %s]"):format(e.where or "?", e.ear or "?", e.vol or 0, if e.heard then ("들림 +%.3f"):format(e.heard - e.t) else "안 들림") else ""))
		end
		remote:FireServer((if who == game.Players.LocalPlayer then "본인 화면" else "보는 화면") .. (" / 남은 떨림 %d\n"):format(left) .. table.concat(out, "\n"))
		target = nil
	else
		note(tag)
	end
end)
]==]
client.Parent = SPS

local ok, result = pcall(function()
	return STS:ExecuteMultiplayerTestAsync(2, "rapier_sound")
end)
server:Destroy()
client:Destroy()
remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
