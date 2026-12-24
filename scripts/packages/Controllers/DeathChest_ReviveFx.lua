--!nonstrict
-- 부활 표시 (레이드, 2026-12-24 사용자: 주변 사람이 "저 사람이 부활을 썼다"를 알 수 있게)
-- 쓰러졌던 자리로 땅의 빛이 빨려 들었다가 터지며, 빛 가닥 수천 줄이 꼬이면서 하늘로 솟고 밑동이 땅을 떠나 사라진다.
-- 빛이 걷힐 때 그 자리에 "○○ revived"(한국어 "○○ 부활")가 TEXT_TIME 동안 떠 있다.
-- 어디로 살아났는지는 알리지 않는다 (바로 쫓아가 또 잡지 못하게) — 서버도 쓰러진 자리만 보낸다.
-- 부르는 곳: DeathChestController (리모트 DeathChest "revived"). 화면 검수는 play(위치, 이름, timeScale)
-- 그림: 저장소 scripts/vfx_revive.py (빛 가닥 흐름 시뮬레이션). 시각 식(columnFrame·groundFrame)과 크기는 그 파일과 같아야 한다

local Players = game:GetService("Players")

local VfxKit = require(script.Parent.Parent.SkillController.VfxKit)
local UI = require(script.Parent.Parent.BlacksmithController.ForgeUI)

local IMG = {
	column = { -- ReviveColumn1..8: 1024x1024 한 장에 256x1024 네 칸, 모두 32칸
		"rbxassetid://82349708818299",
		"rbxassetid://107470231113050",
		"rbxassetid://128981751431930",
		"rbxassetid://100429713435730",
		"rbxassetid://104349563797698",
		"rbxassetid://116114532698883",
		"rbxassetid://76507416443016",
		"rbxassetid://116398681689157",
	},
	ground = "rbxassetid://85989865728619", -- ReviveGround 4x4 (칸 256): 위에서 본 땅 빛
	sky = "rbxassetid://81550561384318", -- ReviveSky 256x1024: 기둥 위로 이어지는 가닥 (위아래가 이어짐)
	ember = "rbxassetid://135073716157347", -- LevelUpEmber 4x4 (LevelUpFxController 와 같은 그림)
}
local GOLD = Color3.fromRGB(255, 190, 92)

local FRAMES, PER_SHEET = 32, 4
local WIDE, TALL = 24, 96 -- 기둥 그림이 덮는 크기 (스터드). 아래 끝에서 0.28 위가 땅
local BURST = 0.24 -- 터지는 시각
local COLUMN_FROM, COLUMN_TIME = 0.17, 1.55
local GROUND_FROM, GROUND_TIME = 0.05, 0.81
local SKY_FROM, SKY_TOP, SKY_WIDE = 58, 330, 14 -- 기둥 그림이 옅어지는 높이부터 하늘까지, 판 너비
local SKY_STEPS = { 1, 0.85, 0.7, 0.55, 0.42, 0.3, 0.22, 0.16, 0.11, 0.07, 0.03, 0 } -- 하늘 가닥의 투명도를 정하는 높이들
local LIGHT_END = 1.75
local FAR = 150 -- 이보다 멀면 가늘어 안 보이므로 거리에 맞춰 굵힌다 (최대 3배)
local TEXT_AT, TEXT_TIME = 0.95, 4 -- 빛이 걷힐 때 이름이 뜬다 (금빛 위에서는 글자가 안 읽힘)
local TEXT_DISTANCE = 300 -- 이름이 보이는 거리 (사망 상자 이름표는 140)
local SCREEN_REF = 760 -- 이 화면 높이에서 이름표 원래 크기. 화면 높이에 비례해 커지고 작아진다

local SOUNDS = {
	rise = { id = "rbxassetid://9114159112", volume = 0.8, speed = 0.75, fadeAfter = 1.2, range = 260 }, -- 빨려 들었다 솟는 바람 소리
	bell = { id = "rbxassetid://9113804189", volume = 1, speed = 0.8, fadeAfter = 3, range = 420 }, -- 교회 종 (심판의 후광과 같은 소리, 낮고 길게)
}

local ReviveFx = {}
local layer: ScreenGui? = nil

local function getLayer(): ScreenGui
	if not layer or not layer.Parent then
		layer = UI.create("ScreenGui", { Name = "ReviveFxTags", ResetOnSpawn = false, Parent = Players.LocalPlayer:WaitForChild("PlayerGui") })
	end
	return layer :: ScreenGui
end

-- 레이드에 들어오면 부른다. 그림은 처음 그릴 때 내려받느라 몇 초 비어 보이므로, 화면 구석에 거의 안 보이는 1픽셀로 늘 띄워 둔다
function ReviveFx.preload()
	VfxKit.preloadSounds(SOUNDS)
	local gui = getLayer()
	for _, id in { IMG.ground, IMG.sky, table.unpack(IMG.column) } do
		UI.create("ImageLabel", { Name = "Warm", BackgroundTransparency = 1, Size = UDim2.fromOffset(1, 1), Image = id, ImageTransparency = 0.98, Parent = gui })
	end
end

-- 멀리서도 들리게: VfxKit.sound 는 12스터드부터 작아져 100스터드만 돼도 거의 안 들린다
local function farSound(def, at: Vector3)
	local s = VfxKit.sound(def, at)
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 50
end

local function nameTag(ctx, holder: BasePart, name: string)
	local k = math.max(workspace.CurrentCamera.ViewportSize.Y / SCREEN_REF, 0.7)
	local gui = UI.create("BillboardGui", {
		Name = "ReviveTag",
		Adornee = holder,
		Size = UDim2.fromOffset(360 * k, 40 * k),
		StudsOffsetWorldSpace = Vector3.new(0, 4, 0),
		AlwaysOnTop = true,
		MaxDistance = TEXT_DISTANCE,
		LightInfluence = 0,
		Parent = getLayer(),
	})
	local title = UI.text({
		Name = "Title",
		Size = UDim2.fromScale(1, 1),
		FontFace = UI.FONT_BOLD,
		TextSize = 21 * k,
		TextColor3 = Color3.new(1, 1, 1),
		TextXAlignment = Enum.TextXAlignment.Center,
		TextTransparency = 1,
		TextStrokeColor3 = Color3.fromRGB(34, 16, 4),
		TextStrokeTransparency = 1,
		Text = ("%s revived"):format(name),
		Parent = gui,
	})
	UI.create("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(255, 240, 205), Color3.fromRGB(240, 176, 84)), Parent = title })
	ctx:at(TEXT_AT, function()
		ctx:tween(title, 0.35, { TextTransparency = 0, TextStrokeTransparency = 0.25 })
		ctx:tween(gui, TEXT_TIME, { StudsOffsetWorldSpace = Vector3.new(0, 6.5, 0) }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out) -- 천천히 떠오름
	end)
	ctx:at(TEXT_AT + TEXT_TIME - 0.6, function()
		ctx:tween(title, 0.6, { TextTransparency = 1, TextStrokeTransparency = 1 })
	end)
	ctx:at(TEXT_AT + TEXT_TIME, function()
		gui:Destroy()
	end)
end

-- 장면 그림을 붙일 얇은 판. canvas = 한 칸의 픽셀 크기 (판 크기를 바꾸면 그림도 같이 늘어난다)
local function panel(ctx, name: string, cf: CFrame, size: Vector3, face: Enum.NormalId, canvas: Vector2, brightness: number): (BasePart, SurfaceGui)
	local part = VfxKit.holder(ctx, cf, name)
	part.Size = size
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	gui.CanvasSize = canvas
	gui.LightInfluence = 0
	gui.Brightness = brightness
	gui.ClipsDescendants = true
	gui.Parent = part
	return part, gui
end

-- 칸 사이를 겹쳐 넘기는 재생기. sheets = 그림 목록, show(소수 칸 번호): 앞 칸은 사라지고 다음 칸이 나타난다
local function player(gui: SurfaceGui, sheets: { string }, frames: number, perSheet: number, cell: Vector2, columns: number)
	local sets = {}
	for layerIndex = 1, 2 do
		sets[layerIndex] = {}
		for i, id in sheets do
			local label = Instance.new("ImageLabel")
			label.BackgroundTransparency = 1
			label.Size = UDim2.fromScale(1, 1)
			label.Image = id
			label.ImageRectSize = cell
			label.Visible = false
			label.ZIndex = layerIndex
			label.Parent = gui
			sets[layerIndex][i] = label
		end
	end
	local function set(layerIndex: number, frame: number, alpha: number)
		local sheet = frame // perSheet + 1
		for i, label in sets[layerIndex] do
			label.Visible = i == sheet and frame < frames and alpha > 0.01
			if label.Visible then
				local index = frame % perSheet
				label.ImageRectOffset = Vector2.new(index % columns * cell.X, index // columns * cell.Y)
				label.ImageTransparency = 1 - alpha
			end
		end
	end
	return function(at: number?)
		if not at or at < 0 or at > frames then
			set(1, frames, 0)
			set(2, frames, 0)
			return
		end
		local frame = math.floor(at)
		-- 짝수 칸은 1번, 홀수 칸은 2번 장에 두어 넘어갈 때 장이 바뀌지 않게 한다
		local mix = at - frame
		local first = frame % 2 + 1
		set(first, frame, (1 - mix) ^ 0.8) -- 반반일 때 어두워지지 않게 조금 진하게
		set(3 - first, frame + 1, mix ^ 0.8)
	end
end

-- ground: 쓰러졌던 자리의 땅 (서버가 구해 보낸다. 먼 곳은 내 화면에 땅이 아직 없을 수 있음)
function ReviveFx.play(ground: Vector3, name: string, timeScale: number?)
	local ctx = VfxKit.begin("ReviveFx", TEXT_AT + TEXT_TIME + 0.2, timeScale)
	local holder = VfxKit.holder(ctx, CFrame.new(ground), "ReviveBeam")
	farSound(SOUNDS.rise, ground)
	ctx:at(BURST - 0.06, function()
		farSound(SOUNDS.bell, ground)
	end)
	nameTag(ctx, holder, name)

	-- 땅: 빛이 가운데로 빨려 들었다가 사방으로 튄다. 비탈이면 기울기에 맞춘다
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore: { Instance } = {}
	for _, folderName in { "Enemies", "Drops", "DeathChests" } do
		table.insert(ignore, workspace:FindFirstChild(folderName) :: any)
	end
	for _, someone in Players:GetPlayers() do
		table.insert(ignore, someone.Character :: any)
	end
	params.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(ground + Vector3.new(0, 1.5, 0), Vector3.new(0, -4, 0), params)
	local normal = if hit and hit.Normal.Y > 0.6 then hit.Normal else Vector3.yAxis
	local side = normal:Cross(Vector3.zAxis).Unit
	local floorCf = CFrame.fromMatrix(ground + normal * 0.12, side, normal)
	local _, floorGui = panel(ctx, "ReviveGround", floorCf, Vector3.new(WIDE, 0.05, WIDE), Enum.NormalId.Top, Vector2.new(256, 256), 3)
	floorGui.ZOffset = 1
	local showGround = player(floorGui, { IMG.ground }, 16, 16, Vector2.new(256, 256), 4)

	-- 기둥: 늘 카메라를 보는 세로 판
	local middle = ground + Vector3.new(0, TALL / 2 - 0.28, 0)
	local column, columnGui = panel(ctx, "ReviveColumn", CFrame.new(middle), Vector3.new(WIDE, TALL, 0.05), Enum.NormalId.Front, Vector2.new(256, 1024), 3)
	local showColumn = player(columnGui, IMG.column, FRAMES, PER_SHEET, Vector2.new(256, 1024), 4)

	-- 기둥 위로 하늘까지 이어지는 가닥. Beam 은 그림을 다 받기 전에 흰 띠로 보여 기둥과 같은 판으로 만든다
	local skyHeight = SKY_TOP - SKY_FROM
	local skyMiddle = ground + Vector3.new(0, SKY_FROM + skyHeight / 2, 0)
	local sky, skyGui = panel(ctx, "ReviveSky", CFrame.new(skyMiddle), Vector3.new(SKY_WIDE, skyHeight, 0.05), Enum.NormalId.Front, Vector2.new(256, 1024 * skyHeight / TALL), 1.7)
	local strands = Instance.new("ImageLabel")
	strands.BackgroundTransparency = 1
	strands.Image = IMG.sky
	strands.ImageColor3 = Color3.fromRGB(255, 212, 122) -- 기둥 윗부분과 이어지는 금빛 (붉으면 파란 하늘 앞에서 분홍으로 보임)
	strands.ScaleType = Enum.ScaleType.Tile
	strands.TileSize = UDim2.new(1, 0, 0, 1024)
	strands.Size = UDim2.new(1, 0, 1, 1024)
	strands.Visible = false
	strands.Parent = skyGui
	local skyFade = Instance.new("UIGradient")
	skyFade.Rotation = 90
	skyFade.Parent = strands

	ctx:step(LIGHT_END + 0.05, function(t)
		local eye = workspace.CurrentCamera.CFrame.Position
		local flat = Vector3.new(eye.X - middle.X, 0, eye.Z - middle.Z)
		local thick = math.clamp((eye - ground).Magnitude / FAR, 1, 3)
		column.Size = Vector3.new(WIDE * thick, TALL, 0.05)
		-- 낮에는 먼 곳이 안개에 허옇게 묻혀, 멀수록 더 밝게 한다
		columnGui.Brightness, skyGui.Brightness = 3 * thick, 1.7 * thick
		if flat.Magnitude > 0.1 then
			column.CFrame = CFrame.lookAt(middle, middle + flat)
			sky.CFrame = CFrame.lookAt(skyMiddle, skyMiddle + flat)
		end
		local g = (t - GROUND_FROM) / GROUND_TIME
		showGround(if g >= 0 and g <= 1 then g * 15 else nil)
		local c = (t - COLUMN_FROM) / COLUMN_TIME
		showColumn(if c >= 0 and c <= 1 then (FRAMES - 1) * c ^ (1 / 1.15) else nil)
		-- 하늘 가닥은 기둥 끝이 닿을 때 뻗어 나가고, 기둥이 걷힐 때 밑에서부터 사라진다
		local grow, leave = math.clamp((t - 0.66) / 0.3, 0, 1), math.clamp((t - 1.3) / 0.45, 0, 1)
		strands.Visible = grow > 0 and leave < 1
		if strands.Visible then
			sky.Size = Vector3.new(SKY_WIDE * thick, skyHeight, 0.05)
			local slide = t * 2.2 % 1 -- 위로 흐른다 (그림 한 장 = 1024픽셀)
			strands.Position = UDim2.fromOffset(0, -1024 * slide)
			-- u: 판 아래 0 → 위 1. 아래는 기둥과 겹쳐 스며들고, 위로 갈수록 옅어진다
			local canvas = 1024 * skyHeight / TALL
			local points = { NumberSequenceKeypoint.new(0, 1) }
			for _, u in SKY_STEPS do
				local at = ((1 - u) * canvas + 1024 * slide) / (canvas + 1024)
				local bottom = math.clamp(u / (0.16 + leave * 0.55), 0, 1)
				local top = math.clamp((grow * 1.25 - u) / 0.25, 0, 1)
				local alpha = 0.95 * (1 - leave) * bottom * bottom * top * (1 - u)
				table.insert(points, NumberSequenceKeypoint.new(math.clamp(at, #points * 0.001, 0.999), 1 - alpha))
			end
			table.insert(points, NumberSequenceKeypoint.new(1, 1))
			skyFade.Transparency = NumberSequence.new(points)
		end
	end)

	-- 터지는 순간의 불빛, 다 걷힌 뒤에도 떠오르다 스러지는 불씨
	local near = VfxKit.holder(ctx, CFrame.new(ground + Vector3.new(0, 0.6, 0)), "ReviveNear")
	near.Size = Vector3.new(5, 0.4, 5)
	local embers = VfxKit.emitter(ctx, near, {
		Texture = IMG.ember,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.Loop,
		FlipbookFramerate = NumberRange.new(14, 22),
		Color = ColorSequence.new(Color3.fromRGB(255, 232, 170), GOLD),
		LightEmission = 1,
		EmissionDirection = Enum.NormalId.Top,
		Size = VfxKit.seq({ { 0, 0.3 }, { 0.7, 0.2 }, { 1, 0 } }),
		Transparency = VfxKit.seq({ { 0, 0 }, { 0.75, 0.25 }, { 1, 1 } }),
		Lifetime = NumberRange.new(1.4, 3),
		Speed = NumberRange.new(3, 11),
		Drag = 1.4,
		Acceleration = Vector3.new(0, 4, 0),
		SpreadAngle = Vector2.new(34, 34),
		RotSpeed = NumberRange.new(-90, 90),
	})
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = GOLD, 28, 0, false
	light.Parent = near
	ctx:tween(light, BURST, { Brightness = 0.5 })
	ctx:at(BURST, function()
		embers:Emit(14)
		embers.Rate = 22
		light.Brightness = 2
		ctx:tween(light, LIGHT_END - BURST, { Brightness = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end)
	ctx:at(1.3, function()
		embers.Enabled = false
	end)
end

return ReviveFx
