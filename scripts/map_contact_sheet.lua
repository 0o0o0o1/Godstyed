-- 맵을 빠르게 훑는 사진 모음판 (2026-12-22): 카메라를 여러 자리로 옮겨 가며 찍고, 한 화면에 격자로 붙임 → screen_capture 한 번으로 12~16자리를 봄.
-- 쓰는 법 (Edit): _G.CS_SHOTS = { { "이름", 카메라 Vector3, 보는 곳 Vector3 }, ... }  _G.CS_COLS = 4  → 이 파일 실행 → screen_capture → _G.CS_SHOTS = "clear" 로 다시 실행해 지움.
--   _G.CS_WAIT = 자리마다 기다리는 초 (기본 4, 먼 자리로 뛰면 거친 그림이 잠깐 찍힘)
local CoreGui = game:GetService("StarterGui") -- Edit 화면에는 StarterGui 의 것만 보임 (CoreGui 는 screen_capture 에 안 찍힘). Archivable=false 라 저장 안 됨
local CS = game:GetService("CaptureService")
local old = CoreGui:FindFirstChild("MapContactSheet")
if old then old:Destroy() end
local cam = workspace.CurrentCamera
if _G.CS_SHOTS == "clear" then
	cam.CameraType = Enum.CameraType.Custom
	return "지움"
end
local shots, cols = _G.CS_SHOTS, _G.CS_COLS or 4
local wait = _G.CS_WAIT or 4
local ids = {}
cam.CameraType = Enum.CameraType.Scriptable
for i, s in shots do
	cam.CFrame = CFrame.lookAt(s[2], s[3])
	task.wait(i == 1 and wait + 3 or wait)
	local got
	CS:CaptureScreenshot(function(id) got = id end)
	local t = os.clock()
	while not got and os.clock() - t < 6 do task.wait(0.05) end
	ids[i] = got
end
local gui = Instance.new("ScreenGui")
gui.Name = "MapContactSheet"
gui.IgnoreGuiInset = true
gui.DisplayOrder = 1000
gui.Archivable = false
local bg = Instance.new("Frame")
bg.Size = UDim2.fromScale(1, 1)
bg.BackgroundColor3 = Color3.new(0, 0, 0)
bg.BorderSizePixel = 0
bg.Parent = gui
local rows = math.ceil(#shots / cols)
for i, s in shots do
	local c, r = (i - 1) % cols, (i - 1) // cols
	local im = Instance.new("ImageLabel")
	im.Position = UDim2.new(c / cols, 1, r / rows, 1)
	im.Size = UDim2.new(1 / cols, -2, 1 / rows, -2)
	im.BackgroundTransparency = 1
	im.ScaleType = Enum.ScaleType.Crop
	im.Image = ids[i] or ""
	im.Parent = bg
	local tx = Instance.new("TextLabel")
	tx.Size = UDim2.new(1, 0, 0, 16)
	tx.BackgroundColor3 = Color3.new(0, 0, 0)
	tx.BackgroundTransparency = 0.4
	tx.TextColor3 = Color3.new(1, 1, 0.4)
	tx.TextSize = 14
	tx.Font = Enum.Font.SourceSansBold
	tx.TextXAlignment = Enum.TextXAlignment.Left
	tx.Text = " " .. i .. " " .. s[1]
	tx.Parent = im
end
gui.Parent = CoreGui
task.wait(1.5)
local miss = 0
for i = 1, #shots do if not ids[i] then miss += 1 end end
return ("사진 %d장, 실패 %d"):format(#shots, miss)
