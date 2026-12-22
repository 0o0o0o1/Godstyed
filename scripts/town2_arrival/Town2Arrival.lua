--!nonstrict
-- Town2(마을 야외 맵) 트럭 도착 장면 + 그동안 미리 받기. 이 place 의 ReplicatedFirst 에만 두는 스크립트 (패키지 아님).
-- 로딩 화면이 닫힌 뒤에도 장면에 보일 것을 다 받을 때까지(최대 COVER_MAX 초) 같은 모양의 화면으로 가려 두고, 받으면 트럭 장면을 틀어 줌.
-- 장면이 끝나도 스폰 둘레를 다 못 받았으면 멈춘 트럭 화면으로 더 기다림(최대 EXTRA_MAX 초). 트럭은 내 화면에만 있음.
-- 끄기: 이 스크립트 속성 Off = true. 원본: 저장소 scripts/town2_arrival/.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

if script:GetAttribute("Off") then
	return
end
local COVER_MAX, EXTRA_MAX = 6, 5
local LOADING_NAME = "LoadingScreen" -- LoadingView.NAME 과 같아야 함
local RENDER_NAME = "Town2ArrivalCamera"
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local Path = require(script:WaitForChild("Path"))
local Preload = require(script:WaitForChild("Preload"))
local startedAt = os.clock()

-- 바로 가리기: 맵이 비어 있는 모습이 보이지 않게
local cover = Instance.new("ScreenGui")
cover.Name = "Town2Cover"
cover.IgnoreGuiInset = true
cover.ScreenInsets = Enum.ScreenInsets.None
cover.DisplayOrder = 990
cover.ResetOnSpawn = false
local black = Instance.new("Frame")
black.Size = UDim2.fromScale(1, 1)
black.BackgroundColor3 = Color3.fromRGB(11, 10, 9)
black.BorderSizePixel = 0
black.Parent = cover
cover.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()

-- Studio 에서는 로비용 첫 입장 연출(IntroController)이 이 맵에서도 돌기 때문에, 로딩 화면 이름표를 두어 건너뛰게 함
local tag
if RunService:IsStudio() then
	tag = Instance.new("ScreenGui")
	tag.Name = LOADING_NAME
	tag.Enabled = false
	tag.Parent = playerGui
	playerGui.ChildRemoved:Connect(function(child)
		if tag and child.Name == LOADING_NAME and not playerGui:FindFirstChild(LOADING_NAME) then
			tag = Instance.new("ScreenGui")
			tag.Name = LOADING_NAME
			tag.Enabled = false
			task.defer(function()
				tag.Parent = playerGui
			end)
		end
	end)
end

local function removeCover(fade: number)
	if not cover.Parent then
		return
	end
	for _, d in cover:GetDescendants() do
		if d:IsA("Frame") then
			TweenService:Create(d, TweenInfo.new(fade), { BackgroundTransparency = 1 }):Play()
		elseif d:IsA("TextLabel") then
			TweenService:Create(d, TweenInfo.new(fade), { TextTransparency = 1 }):Play()
		elseif d:IsA("UIStroke") then
			TweenService:Create(d, TweenInfo.new(fade), { Transparency = 1 }):Play()
		end
	end
	task.delay(fade, cover.Destroy, cover)
end

local function setControls(enabled: boolean)
	local module = player:FindFirstChild("PlayerScripts") and player.PlayerScripts:FindFirstChild("PlayerModule")
	local ok, controls = pcall(function()
		return require(module):GetControls()
	end)
	if ok and controls then
		if enabled then
			controls:Enable()
		else
			controls:Disable()
		end
	end
end

local function tween(obj, time, props, style, dir)
	local tw = TweenService:Create(obj, TweenInfo.new(time, style or Enum.EasingStyle.Sine, dir or Enum.EasingDirection.InOut), props)
	tw:Play()
	return tw
end

local function buildOverlay()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Town2Arrival"
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.DisplayOrder = 50
	gui.ResetOnSpawn = false
	local full = Instance.new("ScreenGui") -- 검은 띠·암전은 노치까지 화면 전체
	full.Name = "Town2Arrival"
	full.ScreenInsets = Enum.ScreenInsets.None
	full.ClipToDeviceSafeArea = false
	full.DisplayOrder = 49
	full.ResetOnSpawn = false
	local function frame(props)
		local f = Instance.new("Frame")
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		for k, v in props do
			f[k] = v
		end
		f.Parent = full
		return f
	end
	local top = frame({ Size = UDim2.fromScale(1, 0.11) })
	local bottom = frame({ AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0.11) })
	local fade = frame({ Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	local function text(y, h, font, color, value)
		local l = Instance.new("TextLabel")
		l.AnchorPoint = Vector2.new(0, 1)
		l.Position = UDim2.fromScale(0.035, y)
		l.Size = UDim2.fromScale(0.55, h)
		l.BackgroundTransparency = 1
		l.Font = font
		l.TextScaled = true
		l.TextXAlignment = Enum.TextXAlignment.Left
		l.TextColor3 = color
		l.TextTransparency = 1
		l.Text = value
		l.Parent = gui
		return l
	end
	local title = text(0.982, 0.046, Enum.Font.Michroma, Color3.fromRGB(235, 200, 140), "ARRIVING  —  THE TOWN")
	local sub = text(0.93, 0.026, Enum.Font.Code, Color3.fromRGB(170, 160, 140), "CONVOY 1  //  OLD TOWN ROUNDABOUT  //  DROP-OFF")
	gui.Parent = playerGui
	full.Parent = playerGui
	return { gui = gui, full = full, top = top, bottom = bottom, fade = fade, title = title, sub = sub }
end

local function buildTruck()
	local template = ReplicatedStorage:WaitForChild("Assets", 15):WaitForChild("Vehicles", 5):WaitForChild("RaidVehicle", 5)
	-- 통신이 느리면(폰) 트럭 조각이 아직 다 안 와 있음 → 조각 수가 맞거나 게임이 다 불러와질 때까지 기다림 (2026-12-22, 폰 흉내에서 앞머리·바퀴 빠진 트럭이 나옴)
	local need, from = script:GetAttribute("TruckParts") or math.huge, os.clock()
	while #template:GetDescendants() < need and not game:IsLoaded() and os.clock() - from < 20 do
		task.wait(0.05)
	end
	script:SetAttribute("TruckWait", os.clock() - from)
	script:SetAttribute("TruckGot", #template:GetDescendants())
	local truck = template:Clone()
	truck.Name = "Town2ArrivalTruck"
	local base = truck:GetPivot()
	local parts, cframes, rel, spin = {}, {}, {}, {}
	local wheels = truck:FindFirstChild("Wheels")
	for _, d in truck:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			table.insert(parts, d)
			local r = base:ToObjectSpace(d.CFrame)
			local wheel = wheels and d:IsDescendantOf(wheels) and d:FindFirstAncestorWhichIsA("Model")
			if wheel then
				-- 바퀴 가운데를 축으로 굴림
				local center = base:ToObjectSpace(CFrame.new(wheel:GetBoundingBox().Position))
				spin[#parts] = ({ center = CFrame.new(center.Position), rest = CFrame.new(center.Position):Inverse() * r })
			else
				spin[#parts] = false
			end
			rel[#parts] = r
		end
	end
	-- 앞은 +Z (ForwardLocal), 길 자세는 −Z 가 앞이라 반 바퀴 돌림
	local lift = CFrame.new(0, truck:GetAttribute("GroundOffset") or 8.6, 0) * CFrame.Angles(0, math.pi, 0)
	local dust = {}
	for _, x in { -4.6, 4.6 } do
		local at = Instance.new("Part")
		at.Name = "DustAt"
		at.Size = Vector3.new(1.5, 0.4, 1.5)
		at.Transparency = 1
		at.Anchored, at.CanCollide, at.CanQuery, at.CanTouch = true, false, false, false
		local e = Instance.new("ParticleEmitter")
		e.Texture = "rbxasset://textures/particles/smoke_main.dds"
		e.Color = ColorSequence.new(Color3.fromRGB(150, 134, 110), Color3.fromRGB(120, 110, 96))
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2.2), NumberSequenceKeypoint.new(1, 11) })
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.86), NumberSequenceKeypoint.new(0.2, 0.74), NumberSequenceKeypoint.new(1, 1) })
		e.Lifetime = NumberRange.new(1.3, 2.4)
		e.Speed = NumberRange.new(2, 6)
		e.SpreadAngle = Vector2.new(35, 35)
		e.Acceleration = Vector3.new(0.6, 1.2, 0)
		e.Rotation = NumberRange.new(0, 360)
		e.RotSpeed = NumberRange.new(-25, 25)
		e.LightInfluence = 1
		e.Rate = 0
		e.Parent = at
		at.Parent = truck
		table.insert(dust, { part = at, emitter = e, rel = CFrame.new(x, 0.8, 11) })
	end
	local roll, lastS = 0, nil
	local function place(cf: CFrame, s: number, v: number)
		local pivot = cf * lift
		roll += (s - (lastS or s)) / Path.WHEEL_RADIUS
		lastS = s
		for i in parts do
			local w = spin[i]
			cframes[i] = if w then pivot * w.center * CFrame.Angles(roll, 0, 0) * w.rest else pivot * rel[i]
		end
		workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
		for _, d in dust do
			d.part.CFrame = cf * d.rel
			d.emitter.Rate = 16 * math.clamp(v / 40, 0, 1)
		end
	end
	return truck, place
end

-- 첫 컷 자리를 이제 안 불러와도 된다고 서버에 알림
local function releaseStream()
	local done = ReplicatedStorage:FindFirstChild("Town2ArrivalDone")
	if done then
		done:FireServer()
	end
end

local function play()
	local camera = workspace.CurrentCamera
	local truck, place = buildTruck()
	local t = 0
	local cf, s, v = Path.truck(0)
	place(cf, s, v)
	truck.Parent = workspace
	RunService:BindToRenderStep(RENDER_NAME, Enum.RenderPriority.Camera.Value + 1, function()
		camera.CameraType = Enum.CameraType.Scriptable
		local c, fov = Path.camera(t, cf)
		camera.CFrame = c
		camera.FieldOfView = fov
	end)

	-- 캐릭터가 서는 자리를 알면 그 둘레 순서까지 정할 수 있음
	local character = player.Character or player.CharacterAdded:Wait()
	local root = character:WaitForChild("HumanoidRootPart", 10)
	Preload.start({ truck }, Path.FOCUS, root and root.Position or Path.STREAM[4])
	-- 첫 컷은 내릴 자리에서 멀어(약 600) 서버가 장면 동안만 그쪽도 불러옴 (ServerScriptService.Town2ArrivalStream).
	-- 서버가 센 길 위 물건 수(속성 Need)만큼 들어올 때까지 화면을 가림. 가림이 걷히면(covered = false) 세기도 멈춤
	local streamed, covered = false, true
	for _, p in Path.STREAM do
		task.spawn(pcall, player.RequestStreamAroundAsync, player, p, 6)
	end
	task.spawn(function()
		while covered and not streamed do
			local signal = ReplicatedStorage:FindFirstChild("Town2ArrivalDone")
			local need = signal and signal:GetAttribute("Need")
			if need then
				local n = Path.countNear(Path.STREAM[1])
				script:SetAttribute("StreamCount", n .. "/" .. need)
				streamed = n >= need * 0.98
			end
			task.wait(0.25)
		end
	end)

	-- 같은 모양의 로딩 화면으로 바꿔 두고 (받는 동안 빙글빙글 도는 표시), 장면에 보일 것을 다 받으면 엶
	local Shared = ReplicatedStorage:WaitForChild("Shared")
	local okView, LoadingView = pcall(function()
		return require(player:WaitForChild("PlayerScripts"):WaitForChild("Controllers", 10).LoadingScreenController.LoadingView)
	end)
	if okView then
		local ok, view = pcall(LoadingView.build, game.PlaceId)
		if ok and pcall(function()
			view.Name = "Town2Cover"
			view.DisplayOrder = 990
			view.Parent = playerGui
			LoadingView.run(view, game.PlaceId)
		end) then
			cover:Destroy()
			cover = view
		end
	end
	local HudHide = require(Shared.UI.HudHide)
	local SkipPrompt = require(Shared.UI.SkipPrompt)
	local SOUND = require(Shared.Config.SoundConfig).DEPARTURE
	local keep = { Town2Arrival = true, Town2Cover = true, SkipPrompt = true, [LOADING_NAME] = true }
	HudHide.hide(keep)
	setControls(false)
	local function loadingUp()
		for _, g in playerGui:GetChildren() do
			if g.Name == LOADING_NAME and g:IsA("ScreenGui") and g.Enabled then
				return true
			end
		end
		return false
	end
	local waitFrom = os.clock()
	while (loadingUp() or not Preload.done.scene or not streamed) and os.clock() - waitFrom < COVER_MAX do
		task.wait(0.05)
	end
	covered = false
	script:SetAttribute("StreamReady", streamed)
	script:SetAttribute("SceneReady", Preload.done.scene == true)
	script:SetAttribute("CoverSeconds", os.clock() - startedAt)

	-- 장면
	local ui = buildOverlay()
	HudHide.hide(keep)
	setControls(false)
	Preload.hideLooks(Path.STREAM[4] - Vector3.new(0, 30, 0)) -- 견본은 스폰 땅속으로
	removeCover(0.7)
	local skip = false
	local prompt = SkipPrompt.show(function()
		skip = true
	end)
	task.delay(0.8, function()
		tween(ui.title, 0.6, { TextTransparency = 0 })
		tween(ui.sub, 0.6, { TextTransparency = 0.2 })
	end)
	local audio = Instance.new("Folder")
	audio.Name = "Town2ArrivalAudio"
	audio.Parent = SoundService
	local function sound(def, looped)
		local snd = Instance.new("Sound")
		snd.SoundId = def.id
		snd.Volume = def.volume
		snd.PlaybackSpeed = def.speed or 1
		snd.Looped = looped == true
		snd.Parent = audio
		snd:Play()
		return snd
	end
	local engine = sound(SOUND.engine, true)
	engine.Volume = 0
	local t0, stopped, outro = os.clock(), false, 1
	-- 장면 동안 캐릭터는 안 보이게 (카메라 앞을 가림)
	local function showCharacters(modifier)
		for _, plr in Players:GetPlayers() do
			for _, d in (plr.Character and plr.Character:GetDescendants() or {}) do
				if d:IsA("BasePart") or d:IsA("Decal") then
					d.LocalTransparencyModifier = modifier
				end
			end
		end
	end
	local conn = RunService.PreRender:Connect(function()
		showCharacters(1)
		t = os.clock() - t0
		cf, s, v = Path.truck(t)
		place(cf, s, v)
		if t >= Path.STOP_AT and not stopped then
			stopped = true
			sound(SOUND.cut)
		end
		local dist = (camera.CFrame.Position - cf.Position).Magnitude
		engine.Volume = SOUND.engine.volume * SOUND.engineNear / (SOUND.engineNear + dist) * math.clamp(t / 0.6, 0, 1) * outro * (if stopped then 0.5 else 1)
		engine.PlaybackSpeed = SOUND.engine.minSpeed + (SOUND.engine.maxSpeed - SOUND.engine.minSpeed) * math.clamp(v / Path.CRUISE, 0, 1)
	end)
	while not skip and (t < Path.TOTAL or (not Preload.done.spawn and t < Path.TOTAL + EXTRA_MAX)) do
		task.wait()
	end
	script:SetAttribute("SceneSeconds", t)
	prompt.hide()
	tween(ui.title, 0.3, { TextTransparency = 1 })
	tween(ui.sub, 0.3, { TextTransparency = 1 })
	if not skip then
		sound(SOUND.finale)
	end
	outro = 0.3
	tween(ui.fade, if skip then 0.3 else 0.6, { BackgroundTransparency = 0 }).Completed:Wait()

	releaseStream()

	-- 내 캐릭터로
	conn:Disconnect()
	showCharacters(0)
	RunService:UnbindFromRenderStep(RENDER_NAME)
	truck:Destroy()
	Preload.clearLooks()
	engine:Stop()
	camera.CameraType = Enum.CameraType.Custom
	camera.FieldOfView = 70
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		camera.CameraSubject = humanoid
	end
	setControls(true)
	HudHide.show()
	task.wait(0.25)
	tween(ui.fade, 0.8, { BackgroundTransparency = 1 })
	tween(ui.top, 0.8, { Size = UDim2.fromScale(1, 0) })
	tween(ui.bottom, 0.8, { Size = UDim2.fromScale(1, 0) })
	task.wait(1)
	ui.gui:Destroy()
	ui.full:Destroy()
	task.delay(3, audio.Destroy, audio)
	script:SetAttribute("Finished", true)
end

local ok, err = pcall(play)
if not ok then
	warn("[Town2Arrival] " .. tostring(err))
	releaseStream()
	RunService:UnbindFromRenderStep(RENDER_NAME)
	local left = workspace:FindFirstChild("Town2ArrivalTruck")
	if left then
		left:Destroy()
	end
	for _, name in { "Town2Arrival", "Town2Arrival", "SkipPrompt" } do
		local g = playerGui:FindFirstChild(name)
		if g then
			g:Destroy()
		end
	end
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	Preload.clearLooks()
	setControls(true)
	pcall(function()
		require(ReplicatedStorage.Shared.UI.HudHide).show()
	end)
end
removeCover(0.4)
if tag then
	local last = tag
	tag = nil
	last:Destroy()
end
