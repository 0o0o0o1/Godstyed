-- 마을 플레이 클라이언트에 한 번 (내 화면에서만, 플레이를 끄면 사라짐). 그다음 video_capture 를 켜고 숫자 7·8 을 4초 간격으로 누르면 장면이 차례로 바뀜
--   낮 8 · 낮 7 · 밤 8 · 밤 7 · 낮 옆 8 · 밤 옆 8 → compare_sheet.py 로 견본과 나란히
--   주의: FrostBurst 를 require 하지 않음 (따로 불린 사본이 그림을 또 받아 상태를 흔듦)
local P, RS = game.Players.LocalPlayer, game:GetService("RunService")
local TO = Vector3.new(-804.9, 173.4, 4931) -- 상가 바깥 넓은 길
local ch = P.Character or P.CharacterAdded:Wait()
ch:WaitForChild("HumanoidRootPart")
task.wait(3)
P:RequestStreamAroundAsync(TO, 8)
ch:PivotTo(CFrame.lookAt(TO + Vector3.new(0, 3.2, 0), TO + Vector3.new(1, 3.2, 0)))
local plan, i = { { 13, "game" }, { 13, "game" }, { 0, "game" }, { 0, "game" }, { 13, "side" }, { 0, "side" } }, 1
RS:BindToRenderStep("FrostShot", Enum.RenderPriority.Last.Value + 50, function()
	local r = P.Character and P.Character:FindFirstChild("HumanoidRootPart")
	if not r then return end
	local c, feet = workspace.CurrentCamera, r.Position - Vector3.new(0, 3, 0)
	local base = CFrame.lookAt(feet, feet + Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z))
	c.CameraType = Enum.CameraType.Scriptable
	if plan[i][2] == "game" then
		local a, b, t = math.rad(27), math.rad(11), Vector3.new(0, 4.6, -0.3)
		c.FieldOfView = 70
		c.CFrame = CFrame.lookAt(base * (t + 14 * Vector3.new(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a))), base * t)
	else
		local t = Vector3.new(0, 4.3, -7)
		c.FieldOfView = 25.5
		c.CFrame = CFrame.lookAt(base * (t + Vector3.new(33.5, 3.2, 3.5)), base * t)
	end
	game.Lighting.ClockTime = plan[i][1]
	for _, g in P.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then g.Enabled = false end end
end)
game:GetService("UserInputService").InputBegan:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.Seven or input.KeyCode == Enum.KeyCode.Eight then
		task.delay(3.3, function() i = i % #plan + 1 end)
	end
end)
-- 녹화 없이 잰 초당 장수와 벌 만드는 순간 (_G.Seg)
_G.Seg = {}
local cur = { k = "쉼", n = 0, w = 0, t = os.clock() }
local function busy()
	for _, f in workspace:GetChildren() do
		local air = f.Name == "FrostBurstRig" and f:FindFirstChild("Air")
		if air then for _, b in air:GetChildren() do if b:IsA("Beam") and b.Enabled then return "폭발" end end end
	end
	return "쉼"
end
RS.RenderStepped:Connect(function(dt) cur.n += 1 cur.w = math.max(cur.w, dt) end)
workspace.ChildAdded:Connect(function(x) if x.Name == "FrostBurstRig" then table.insert(_G.Seg, "벌 새로 넣음") end end)
task.spawn(function()
	while true do
		local k = busy()
		if k ~= cur.k then
			local s = os.clock() - cur.t
			table.insert(_G.Seg, string.format("%s %.1f초 %.0f장 최대%.0fms", cur.k, s, cur.n / s, cur.w * 1000))
			cur = { k = k, n = 0, w = 0, t = os.clock() }
		end
		task.wait(0.05)
	end
end)
local ok, t0 = 0, os.clock() -- 그림이 다 받아질 때까지 (최대 30초)
while os.clock() - t0 < 30 do
	ok = 0
	local h = workspace:FindFirstChild("FrostBurstImages")
	if h then for _, d in h:GetDescendants() do
		local x = (d:IsA("Beam") or d:IsA("ParticleEmitter")) and d.Texture or d:IsA("ImageLabel") and d.Image
		if x and game:GetService("ContentProvider"):GetAssetFetchStatus(x) == Enum.AssetFetchStatus.Success then ok += 1 end
	end end
	if ok >= 16 then break end
	task.wait(0.2)
end
task.wait(4) -- 태어날 때의 파란 보호막이 사라질 때까지
return "그림 " .. ok .. "/16, 게임 시각 " .. string.format("%.1f", workspace.DistributedGameTime)
