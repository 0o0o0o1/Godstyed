-- 레이피어 1번 스킬 시험 준비 (마을 플레이. 플레이를 끄면 다 사라짐)
--   python scripts/upload_luau.py FrostTest scripts/rapier_fx/studio/swarm_setup.lua 로 올려 둠 (번호는 레이피어_스킬.md)
--   순서: 플레이 → 8초 → F 키(시작 화면 나감) → 5초 → Server 로 [받기] → Client 로 [받기] (timeout 30). 플레이 중에는 loadstring 이 안 돼 ModuleScript 로 부름
--     [받기 Server] local b = game:GetService("InsertService"):LoadAsset(<번호>) local m = Instance.new("ModuleScript") m.Source = "return function()\n" .. b:FindFirstChildWhichIsA("StringValue", true).Value .. "\nend" b:Destroy() return tostring(require(m)())
--     [받기 Client] local m = Instance.new("ModuleScript") m.Source = "return function()\n" .. game.ReplicatedStorage:WaitForChild("FrostTest", 5).Value .. "\nend" return tostring(require(m)())
--   녹화는 켜고 1.7초쯤 뒤부터 찍히니 2.5초 기다린 뒤 누를 것
--   큰길로 옮기면 땅을 받느라 멈추므로 로비 훈련 허수아비 앞에서 함. 때리기는 user_mouse_input 으로 진짜 클릭 (550,300), 스킬은 R
--   _G.report() 싱크 기록, _G.read() 나비 수 기록, _G.View = "game" | "near" | "side" 녹화 카메라 (화면 글씨도 끔)
--   FrostBurst 를 require 하지 않음 (따로 불린 사본이 나비를 두 벌 만듦)
local CLIENT = [====[
local P, RS, RUN = game.Players.LocalPlayer, game:GetService("ReplicatedStorage"), game:GetService("RunService")
local ch = P.Character
local combo = {}
for _, id in require(RS.Shared.Config.CombatConfig).ANIMATIONS.R15.combo.frostwing_rapier do combo[id] = true end
_G.Sync = {}
local cur = {}
ch.Humanoid.Animator.AnimationPlayed:Connect(function(track)
	if track.Animation and combo[track.Animation.AnimationId] then
		cur = { start = os.clock(), n = ch:GetAttribute("SwarmHits") }
		table.insert(_G.Sync, cur)
	end
end)
workspace.DescendantAdded:Connect(function(d)
	if d:IsA("Sound") and d.SoundId == "rbxassetid://123753569648351" and not cur.sound then cur.sound = os.clock() end
end)
RS.Remotes.SkillFx.OnClientEvent:Connect(function(_, _, p)
	if type(p) == "table" and p.phase == "burst" then cur.signal = os.clock() end
end)
RUN:BindToRenderStep("SyncProbe", Enum.RenderPriority.Last.Value + 90, function()
	if not cur.signal or cur.flash then return end
	for _, f in workspace:GetChildren() do
		if f.Name == "FrostBurstRig" then
			for _, b in f.Air:GetChildren() do
				if b:IsA("Beam") and b.Enabled and b.Brightness == 3 and b.Width0 > 3 then cur.flash = os.clock() return end
			end
		end
	end
end)
_G.report = function()
	local out, n, a, b = {}, 0, 0, 0
	for _, s in _G.Sync do
		if s.signal then
			local snd = s.sound or 0 / 0
			table.insert(out, string.format("동작→타격음 %.3f | 타격음→신호 %.3f | 신호→번쩍임 %.3f | 타격음→번쩍임 %.3f", snd - s.start, s.signal - snd, (s.flash or 0 / 0) - s.signal, (s.flash or 0 / 0) - snd))
			if s.sound and s.flash then n += 1 a += s.flash - s.sound b += s.flash - s.signal end
		end
	end
	table.insert(out, string.format("평균 (%d번) 타격음→번쩍임 %.3f, 신호→번쩍임 %.3f, 공격 %d번", n, a / n, b / n, #_G.Sync))
	return table.concat(out, "\n")
end
-- 녹화용 카메라: 게임 시점을 조금 당김. _G.View = "game" | "side" | "near"
_G.View = "game"
RUN:BindToRenderStep("SwarmShot", Enum.RenderPriority.Last.Value + 50, function()
	local r = P.Character and P.Character:FindFirstChild("HumanoidRootPart")
	if not r or not _G.View then return end
	local cam, feet = workspace.CurrentCamera, r.Position - Vector3.new(0, 3, 0)
	local base = CFrame.lookAt(feet, feet + Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z))
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = 70
	if _G.View == "side" then
		cam.CFrame = CFrame.lookAt(base * Vector3.new(11, 5.5, -1), base * Vector3.new(0, 3.6, -3.2))
	else
		local a, b, t, d = math.rad(22), math.rad(if _G.View == "near" then 30 else 14), Vector3.new(0, 4.2, -2), if _G.View == "near" then 9 else 13
		cam.CFrame = CFrame.lookAt(base * (t + d * Vector3.new(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a))), base * t)
	end
	for _, g in P.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then g.Enabled = false end end
end)
-- 나비 수 기록: _G.Log = 0.1초마다 { 때, SwarmHits, 보이는 칼 나비 수, 켜진 빛줄기 수 } 가 바뀔 때만
_G.count = function()
	local n, tails, rate = 0, 0, 0
	for _, f in workspace:GetChildren() do
		if f.Name == "FrostSwarm" then
			for _, b in f:GetDescendants() do
				if b:IsA("Beam") and b.Enabled and b.LightEmission < 0.9 then n += 1 elseif b:IsA("Trail") and b.Enabled then tails += 1 elseif b:IsA("ParticleEmitter") then rate += b.Rate end
			end
		end
	end
	return n, tails, rate
end
_G.Log, _G.T0 = {}, os.clock()
-- _G.nth(3, "stop") = 지금부터 세 번째 찌르기를 0.2초(날아드는 중)에 끊음, "nil" 이면 그때 시간 끝 흉내
_G.nth = function(k, what) _G.hits, _G.want, _G.what = 0, k, what end
_G.nth(0, "")
P.Character.Humanoid.Animator.AnimationPlayed:Connect(function(track)
	if track.Animation and combo[track.Animation.AnimationId] then
		_G.hits += 1
		table.insert(_G.Log, string.format("%.2f 찌르기 %d", os.clock() - _G.T0, _G.hits))
		if _G.hits == _G.want then
			task.wait(0.2)
			table.insert(_G.Log, string.format("%.2f 끊음 %s", os.clock() - _G.T0, _G.what))
			if _G.what == "stop" then track:Stop(0.05) elseif _G.what == "nil" then P.Character:SetAttribute("SwarmHits", nil) end
		end
	end
end)
task.spawn(function()
	local before = ""
	while true do
		local n, tails, rate = _G.count()
		local line = string.format("n=%s 날개 %d 줄기 %d 가루 %d", tostring(P.Character and P.Character:GetAttribute("SwarmHits")), n, tails, math.min(rate, 1))
		if line ~= before then before = line table.insert(_G.Log, string.format("%.2f %s", os.clock() - _G.T0, line)) end
		task.wait(0.1)
	end
end)
_G.read = function()
	local s = table.concat(_G.Log, "\n")
	table.clear(_G.Log)
	_G.T0 = os.clock()
	for _, l in game:GetService("LogService"):GetLogHistory() do if l.message:find("Swarm") or l.message:find("FrostBurst") or l.message:find("연출 오류") then s = s .. "\n" .. l.message end end
	return s
end
return tostring(ch:GetAttribute("HeldGrade")) .. " | 나비 벌 " .. #workspace.FrostSwarm:GetDescendants() .. " | " .. tostring(ch:GetPivot().Position)
]====]
local holder = Instance.new("StringValue")
holder.Name, holder.Value = "FrostTest", CLIENT
holder.Parent = game.ReplicatedStorage

-- 로비 허수아비 앞에 나를 세움 (플레이를 끄면 사라짐)
local P = game.Players:GetPlayers()[1]
local c = P.Character
local AT = Vector3.new(2535.8, 193, -2604.9)
c:PivotTo(CFrame.lookAt(AT, AT + Vector3.new(1, 0, 0)))
local list = workspace.Lobby.TrainingDummies:GetChildren()
table.sort(list, function(a, b) return (a:GetPivot().Position - AT).Magnitude < (b:GetPivot().Position - AT).Magnitude end)
local m = list[1]
m:PivotTo(CFrame.lookAt(AT + Vector3.new(6.5, 0, 0), AT))
c:SetAttribute("SkillCooldownMult", 0.03)
return c:GetPivot().Position, m:GetPivot().Position, c:GetAttribute("HeldGrade")
