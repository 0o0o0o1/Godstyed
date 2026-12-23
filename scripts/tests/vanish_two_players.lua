-- 은신이 남에게 보이는지 두 명으로 재는 시험 (마을 place, Studio 편집 모드에서 execute_luau 로 실행, timeout 300).
-- StudioTestService 로 진짜 서버 1 + 클라이언트 2 를 띄운다. 임시 스크립트는 끝나면 지운다.
-- 보는 쪽(두 번째 플레이어) 화면에서 숨은 플레이어의 몸·이펙트·머리 위 표시·소리가 남아 있는지 글로 돌려준다.
-- 경우 다섯: timeout(시간 끝) / attack(공격으로 끊음) / pop(분신이 맞아 사라짐) / party(파티원) / death(죽음)
-- 정상: 은신 중 보이는 파트 0, 켜진 이펙트 없음, MonsterBar·StatusIcons@분신 켜짐(pop 뒤에는 @본인 꺼짐), 기본이름표=None. 파티원만 흐린 몸 + MonsterBar@본인.
-- "연기"는 보는 쪽 화면에서 경우마다 두 번: VanishDecoy(분신이 사라진 자리) + VanishReveal(다시 나타난 몸 자리, 거리 약 0).
-- 시전 때 나는 연기(폴더 이름 "Vanish")는 쓴 사람 화면에만 있어야 한다
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")

local remote = Instance.new("RemoteEvent")
remote.Name = "TmpVanishProbe"
remote.Parent = RS

local server = Instance.new("Script")
server.Name = "TmpVanishServer"
server.Source = [==[
local STS = game:GetService("StudioTestService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("TmpVanishProbe")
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
		add(("플레이어 %d명, %.0f초"):format(#list, os.clock() - t0))
		if #list < 2 then return end
		task.wait(12) -- 컨트롤러가 다 붙을 때까지
		local a, b = list[1], list[2]
		local Skill = require(game.ServerScriptService.Services.Skill)
		local Stealth = require(game.ServerScriptService.Services.Skill.StealthState)
		local def = require(RS.Shared.Data.Skills).vanish
		for _, mode in { "timeout", "attack", "pop", "party", "death" } do
			if not (ready(a) and ready(b)) then add("준비 안 됨 " .. mode) break end
			local ar, br = a.Character.HumanoidRootPart, b.Character.HumanoidRootPart
			b.Character:PivotTo(ar.CFrame * CFrame.new(0, 0, 14))
			task.wait(1.5)
			add("== " .. mode .. " (파티 " .. tostring(a:GetAttribute("PartyId")) .. "/" .. tostring(b:GetAttribute("PartyId")) .. ")")
			local party = if mode == "party" then "시험" else nil
			a:SetAttribute("PartyId", party) b:SetAttribute("PartyId", party)
			task.wait(0.2)
			game:GetService("CollectionService"):AddTag(a.Character, "StatusTarget") -- 상태 아이콘 판도 만들어 같이 잰다 (StatusIcons)
			task.wait(0.3)
			remote:FireClient(b, a, "before")
			task.wait(0.5)
			local payload = Skill.fxPayload(a, "vanish")
			-- Skill.onCast 의 은신 순서 그대로: 분신·속성 먼저, 연출은 다음
			Stealth.begin(a, a.Character, def, ar.CFrame)
			RS.Remotes.SkillFx:FireAllClients("vanish", a.Character, payload)
			a.Character:PivotTo(ar.CFrame * CFrame.new(10, 0, 0)) -- 분신에서 떨어지게
			remote:FireClient(b, a, "start")
			task.wait(0.4)
			remote:FireClient(b, a, "hidden")
			task.wait(1.2)
			if mode == "timeout" then
				remote:FireClient(b, a, "hidden2")
				task.wait(3.2)
			elseif mode == "pop" then
				Stealth.popDecoy(a) -- 분신이 맞아 사라짐, 은신은 계속
				task.wait(0.4)
				remote:FireClient(b, a, "분신 사라진 뒤")
				task.wait(2.8)
			elseif mode == "party" then
				task.wait(3.2)
				a:SetAttribute("PartyId", nil) b:SetAttribute("PartyId", nil)
			elseif mode == "attack" then
				Stealth.finish(a, "attack")
				task.wait(0.6)
			else
				a.Character.Humanoid.Health = 0
				task.wait(0.5)
			end
			remote:FireClient(b, a, "after")
			task.wait(1)
		end
	end)
	if not ok then add("오류 " .. tostring(err)) end
	task.wait(0.5)
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS

local client = Instance.new("LocalScript")
client.Name = "TmpVanishClient"
client.Source = [==[
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local remote = RS:WaitForChild("TmpVanishProbe", 60)
local FX = { "ParticleEmitter", "Trail", "Beam", "Light", "Fire", "Smoke", "Sparkles", "Highlight", "BillboardGui", "SurfaceGui" }
-- 이 화면에 생긴 은신 연기: 어느 것인지(폴더 이름), 숨은 사람 몸·분신 자리에서 얼마나 떨어졌는지, 그때 몸이 보이는지
local watching, decoyAt = nil, nil
RunService.Heartbeat:Connect(function()
	local folder = workspace:FindFirstChild("StealthDecoys")
	local m = folder and folder:FindFirstChildOfClass("Model")
	if m then decoyAt = m:GetPivot().Position end
end)
workspace.DescendantAdded:Connect(function(d)
	if d.Name ~= "VanishInk" then return end
	local kind = d.Parent and d.Parent.Name
	RunService.PreRender:Wait()
	RunService.Heartbeat:Wait()
	local n = 0
	for _, e in d:GetDescendants() do
		if e:IsA("ParticleEmitter") then n += 1 end
	end
	local c = watching and watching.Character
	local root = c and c:FindFirstChild("HumanoidRootPart")
	local torso = c and (c:FindFirstChild("UpperTorso") or c:FindFirstChild("Torso"))
	remote:FireServer(("  연기 %s: 이미터 %d개, 몸에서 %.1f, 분신 자리에서 %.1f, 몸 숨김값 %.2f"):format(tostring(kind), n,
		root and (root.Position - d.Position).Magnitude or -1, decoyAt and (decoyAt - d.Position).Magnitude or -1, torso and torso.LocalTransparencyModifier or -1))
end)
local function look(target, tag)
	local c = target.Character
	if not c then remote:FireServer(tag .. ": 캐릭터 없음") return end
	local seen, total, fx, snd = 0, 0, {}, {}
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			total += 1
			if d.LocalTransparencyModifier < 1 then seen += 1 end
		elseif d:IsA("Sound") then
			if d.IsPlaying and d.Volume > 0 then table.insert(snd, d.Name) end
		else
			for _, k in FX do
				if d:IsA(k) then
					if d.Enabled then table.insert(fx, d.ClassName .. ":" .. d.Name) end
					break
				end
			end
		end
	end
	local boards = {}
	for _, g in Players.LocalPlayer.PlayerGui:GetDescendants() do
		if g:IsA("BillboardGui") and g.Adornee then
			local on = g.Adornee:IsDescendantOf(c) and "본인" or (workspace:FindFirstChild("StealthDecoys") and g.Adornee:IsDescendantOf(workspace.StealthDecoys) and "분신") or nil
			if on then table.insert(boards, g.Name .. "@" .. on .. (g.Enabled and " 켜짐" or " 꺼짐")) end
		end
	end
	local folder = workspace:FindFirstChild("StealthDecoys")
	local decoy = folder and folder:FindFirstChildOfClass("Model")
	local dh = decoy and decoy:FindFirstChildOfClass("Humanoid")
	local root = c:FindFirstChild("HumanoidRootPart")
	local gap = decoy and root and (decoy:GetPivot().Position - root.Position).Magnitude or -1
	remote:FireServer(("%s: 은신=%s 보이는 파트 %d/%d | 켜진 이펙트 [%s] | 머리 위 [%s] | 소리 [%s] | 분신 %s 거리 %.1f 기본이름표=%s 표시이름=%s"):format(
		tag, tostring(c:GetAttribute("Stealthed")), seen, total, table.concat(fx, ","), table.concat(boards, ","), table.concat(snd, ","),
		decoy and decoy.Name or "없음", gap, dh and dh.DisplayDistanceType.Name or "-", dh and dh.DisplayName or "-"))
end
remote.OnClientEvent:Connect(function(target, tag)
	watching = target
	if tag == "start" then
		-- 처음 몇 프레임에 새는지: 그리기 직전 값
		for i = 1, 4 do
			RunService.PreRender:Wait()
			task.defer(look, target, "프레임" .. i)
		end
	else
		-- 은신 중에 켜지는 테두리 흉내 (무기 빛은 0.5초마다 다시 켜짐)
		local c = target.Character
		local glow = c and c:FindFirstChild("TmpGlow")
		if c and not glow then
			glow = Instance.new("Highlight")
			glow.Name = "TmpGlow"
			glow.Enabled = false
			glow.FillTransparency = 1
			glow.Parent = c
		end
		-- 휘두르던 검흔 흉내: 은신 직전·도중에 켜졌다가 끝나면 꺼져 있어야 한다 ("after" 에 TmpSwing 이 나오면 안 됨)
		local swing = c and c:FindFirstChild("TmpSwing")
		if c and not swing then
			swing = Instance.new("Trail")
			swing.Name = "TmpSwing"
			swing:SetAttribute("SwingTrail", true)
			swing.Parent = c
		end
		if swing and (tag == "before" or tag == "hidden") then swing.Enabled = true end
		if tag == "before" and glow then glow.Enabled = false elseif tag == "hidden" and glow then glow.Enabled = true end
		RunService.PreRender:Wait()
		RunService.Heartbeat:Wait()
		look(target, tag)
	end
end)
]==]
client.Parent = SPS

local ok, result = pcall(function()
	return STS:ExecuteMultiplayerTestAsync(2, "vanish")
end)
server:Destroy()
client:Destroy()
remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)
