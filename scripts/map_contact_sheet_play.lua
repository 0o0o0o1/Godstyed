-- 게임 조명으로 맵 훑기 (2026-12-22): 플레이 중 Client 에 이 글을 그대로 붙여 실행 (Client 는 loadstring 이 안 됨) → screen_capture(Client).
-- 인트로 흐림·창 어둡게·화면 UI 를 끄고 16자리를 찍어 한 화면에 붙임. 끝나면 플레이를 끔 (게임 파일은 안 바뀜). 자리는 shots 표만 고침.
local V = Vector3.new
local shots = {
	{ "이름", V(-711, 76, -1805), V(-760, 66, -1850) }, -- { 이름, 카메라, 보는 곳 }
}
local COLS, ROWS = 4, 4
local lp = game.Players.LocalPlayer
local pg = lp:WaitForChild("PlayerGui")
task.wait(12)
local cam, target, show = workspace.CurrentCamera, CFrame.new(), nil
game:GetService("RunService"):BindToRenderStep("SheetCam", 9999, function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = target
	cam.FieldOfView = 70
	for _, g in pg:GetChildren() do if g:IsA("ScreenGui") then g.Enabled = g == show end end
	for _, e in cam:GetChildren() do if e:IsA("BlurEffect") then e.Size = 0 end end
	local wd = game.Lighting:FindFirstChild("WindowDim")
	if wd then wd.Enabled = false end
end)
local CS, ids = game:GetService("CaptureService"), {}
local hrp = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
for i, s in shots do
	target = CFrame.lookAt(s[2], s[3])
	if hrp then
		hrp.Anchored = true
		hrp.CFrame = CFrame.new(s[2] + V(0, 30, 0) - (s[3] - s[2]).Unit * 20) -- 스트리밍이 그 자리를 불러오게
	end
	pcall(function() lp:RequestStreamAroundAsync(s[2], 6) end)
	task.wait(i == 1 and 10 or 6)
	local got
	CS:CaptureScreenshot(function(id) got = id end)
	local t = os.clock()
	while not got and os.clock() - t < 6 do task.wait(0.05) end
	ids[i] = got
end
local gui = Instance.new("ScreenGui")
gui.IgnoreGuiInset = true
gui.DisplayOrder = 100000
local bg = Instance.new("Frame")
bg.Size = UDim2.fromScale(1, 1)
bg.BackgroundColor3 = Color3.new()
bg.Parent = gui
for i, s in shots do
	local im = Instance.new("ImageLabel")
	im.Position = UDim2.fromScale((i - 1) % COLS / COLS, (i - 1) // COLS / ROWS)
	im.Size = UDim2.new(1 / COLS, -2, 1 / ROWS, -2)
	im.ScaleType = Enum.ScaleType.Crop
	im.Image = ids[i] or ""
	im.Parent = bg
	local tx = Instance.new("TextLabel")
	tx.Size = UDim2.new(1, 0, 0, 16)
	tx.BackgroundTransparency = 0.4
	tx.BackgroundColor3 = Color3.new()
	tx.TextColor3 = Color3.new(1, 1, 0.4)
	tx.TextSize = 14
	tx.Text = i .. " " .. s[1]
	tx.Parent = im
end
show = gui
gui.Parent = pg
task.wait(3)
return "완료"
