--!nonstrict
-- 출석 보상 화면 (마을에서만, 2026-12-24). 판정·지급은 서버 Services.Attendance, 보상 표는 Shared.Config.AttendanceConfig.
--   메뉴 칸 DAILY (HudMenu "attendance"): 튜토리얼을 끝낸 뒤에만 보인다. 받을 것이 있으면 빨간 표시. 단축키 없음.
--   창: 일차 칸 줄 + 아래 [받기]. 오늘 칸을 눌러도 받는다. 받으면 칸에 도장 + 보상 카드(RewardCard). 창은 저절로 닫지 않는다 (내일 것이 보이게).
--     칸 모양은 색만으로 나누지 않는다: 받음 = 어둡게 + 도장 / 오늘 = 굵은 금색 테두리 + 빛 + 금색 딱지 "Today" / 앞으로 = 보통.
--     좋은 칸(special = "good", 2·5일차): 조금 크게 + 따뜻한 바탕 + 금빛 테두리 + 위쪽 장식 + 큰 아이콘.
--     제일 좋은 칸("best", 7일차): 네모 칸이 아니라 따로 그린 깃발 (핏빛 천 + 금테 + 칼날 관, 아래가 뾰족함) + 도는 빛살 + 떠오르는 불씨
--       (2026-12-24 사용자: "2·5일차랑 똑같아 크기만 다르고 제대로 만들어줘")
--   하루에 한 번 저절로 열린다: 마을에 들어왔을 때, 튜토리얼이 막 끝났을 때. 다른 화면이 없는 상태가 AUTO_CLEAR 초 이어진 뒤.
--     게임하는 중에 날이 바뀌면 열지 않고 빨간 표시만 켠다.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local PlaceConfig = require(ReplicatedStorage.Shared.Config.PlaceConfig)
local Config = require(ReplicatedStorage.Shared.Config.AttendanceConfig)
local CurrencyConfig = require(ReplicatedStorage.Shared.Config.CurrencyConfig)
local Theme = require(ReplicatedStorage.Shared.Config.UITheme)
local ItemDatabase = require(ReplicatedStorage.Shared.Data.ItemDatabase)
local HudMenu = require(ReplicatedStorage.Shared.UI.HudMenu)
local HudHide = require(ReplicatedStorage.Shared.UI.HudHide)
local WindowFocus = require(ReplicatedStorage.Shared.UI.WindowFocus)
local UISound = require(ReplicatedStorage.Shared.UI.UISound)
local Banner = require(ReplicatedStorage.Shared.UI.Banner)
local UI = require(script.Parent.BlacksmithController.ForgeUI)
local RewardCard = require(script.Parent.StoryQuestController.RewardCard)
local Dialog = require(script.Parent.StoryQuestController.Dialog)
local RaidReportController = require(script.Parent.RaidReportController)
local C = UI.C
local px, text, create = UI.px, UI.text, UI.create

local player = Players.LocalPlayer

local STAMP = "rbxassetid://81671878487342" -- 받은 칸 도장 (그림 셋 모두 scripts/ui/attendance_stamps.py)
local CREST = "rbxassetid://109713803396940" -- 특별한 칸 위쪽 장식
local CREST_RATIO = 160 / 512
-- 제일 좋은 칸 그림 (scripts/ui/attendance_best.py). 그림은 칸 둘레로 BANNER_MARGIN 만큼 더 크다
local BANNER = "rbxassetid://119957099384879"
local RAYS = "rbxassetid://111453727162353"
local BANNER_MARGIN = Vector2.new(16, 28)

-- 치수 (원본 1배)
local WIN_W, WIN_H = 820, 380
local PAD, GAP = 20, 11
local CELL_Y, CELL_H = 84, 204
local BUTTON_Y, BUTTON_W, BUTTON_H = 308, 240, 58
local CENTER = Enum.TextXAlignment.Center

local CREST_COLOR = Color3.fromRGB(226, 190, 118)

-- 칸 모양. weight = 폭의 비율 (줄을 나눠 갖는다. width 가 있으면 그 폭 그대로), top·height = 칸 자리, icon·amount·name·row = 보상 크기,
-- iconY·amountY·nameY = 칸 가운데에서 떨어진 거리, dayY = "Day n" 자리, tagY = 아래 끝에서 "Today" 딱지까지, crest = 위쪽 장식, banner = 깃발 그림 칸
local STYLES = {
	normal = {
		weight = 1, top = CELL_Y, height = CELL_H,
		icon = 50, iconY = -26, amount = 19, amountY = 10, name = 14, nameY = 37, row = 36,
		dayY = 10, daySize = 14, tagY = 34, stamp = 78,
		back = C.card, line = C.stroke, day = C.soft, value = C.text, glow = 0,
	},
	good = {
		weight = 1.14, top = CELL_Y - 10, height = CELL_H + 20,
		icon = 68, iconY = -24, amount = 23, amountY = 18, name = 14, nameY = 47, row = 40,
		dayY = 20, daySize = 15, tagY = 36, stamp = 86, crest = true,
		back = Color3.fromRGB(50, 40, 25), line = Color3.fromRGB(166, 134, 74), day = CREST_COLOR, value = C.text, glow = 0.2,
	},
	best = {
		weight = 0, width = 150, top = CELL_Y, height = 264, -- 그림과 같은 크기 (바꾸면 그림도 다시)
		icon = 84, iconY = -28, amount = 30, amountY = 13, name = 15, nameY = 47, row = 46,
		dayY = 35, daySize = 18, tagY = 58, stamp = 112, banner = true,
		day = Color3.fromRGB(255, 214, 132), value = Color3.fromRGB(255, 236, 184), glow = 0,
	},
}
local RAY_COLOR = Color3.fromRGB(255, 176, 92)
local EMBER_COLOR = Color3.fromRGB(255, 170, 84)
local CLAIMED_TINT = Color3.fromRGB(74, 70, 66) -- 받은 깃발·아이콘에 곱하는 색

local AUTO_CLEAR = 1 -- 초. 다른 화면이 없는 상태가 이만큼 이어져야 저절로 연다
local TUTORIAL_DELAY = 3 -- 초. 튜토리얼이 끝난 뒤 완료 연출·보상 카드가 뜨기를 기다림 (그 뒤는 blocked 가 봄)
local BLOCKING_GUIS = { "Intro", "LoadingScreen", "RaidReport", "RaidDeparture", "CraftFxGui" }

local AttendanceController = {}

local remote
local gui, window, veil
local cellFolder, claimButton, timeLabel
local menuItem
local view = nil -- 서버 화면 데이터 { unlocked, step, claimable, autoOpen, resetIn, rewards }
local deadline = 0 -- os.clock() 기준 다음 날이 되는 때
local serial = 0 -- 늦게 온 예전 답이 새 답을 덮지 않게
local claiming = false
local watching = false

-- 보상 한 칸 → { { icon, amount, name } }
local function entriesOf(reward)
	local list = {}
	for _, id in { "gold", "crystal" } do
		if reward[id] then
			table.insert(list, { icon = Theme.PixelUI.CurrencyIcons[id], amount = "+" .. UI.comma(reward[id]), name = CurrencyConfig.CURRENCIES[id].name })
		end
	end
	for _, item in reward.items or {} do
		local def = ItemDatabase.get(item.id)
		if def then
			table.insert(list, { icon = def.icon or "", amount = "x" .. item.amount, name = def.name })
		end
	end
	return list
end

-- 칸 안의 보상: 하나면 크게 가운데, 여럿이면 작은 줄로 (셋까지 넉넉히 들어감)
local function drawReward(cell, reward, style, width)
	local list = entriesOf(reward)
	local mid = style.height / 2
	if #list == 1 then
		local entry = list[1]
		create("ImageLabel", { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, mid + style.iconY), Size = px(style.icon, style.icon), BackgroundTransparency = 1, Image = entry.icon, ScaleType = Enum.ScaleType.Fit, Parent = cell })
		local amount = text({ Name = "Amount", Position = px(0, mid + style.amountY), Size = px(width, style.nameY - style.amountY), Text = entry.amount, FontFace = UI.FONT_NUM, TextSize = style.amount, TextColor3 = style.value, TextXAlignment = CENTER, Parent = cell })
		amount:SetAttribute("NoTranslate", true)
		text({ Name = "RewardName", Position = px(4, mid + style.nameY), Size = px(width - 8, 20), Text = entry.name, TextSize = style.name, TextColor3 = C.soft, TextXAlignment = CENTER, TextTruncate = Enum.TextTruncate.AtEnd, Parent = cell })
		return
	end
	local rowH = style.row
	local iconSize = rowH - 5
	local left = (width - iconSize - 6 - rowH * 1.25) / 2 -- 아이콘 + 글자를 한 덩어리로 가운데에
	local top = mid - 2 - #list * rowH / 2
	for i, entry in list do
		local y = top + (i - 1) * rowH
		create("ImageLabel", { Name = "Icon", Position = px(left, y + 2), Size = px(iconSize, iconSize), BackgroundTransparency = 1, Image = entry.icon, ScaleType = Enum.ScaleType.Fit, Parent = cell })
		local amount = text({ Name = "Amount", Position = px(left + iconSize + 6, y), Size = px(width - left - iconSize - 6, rowH), Text = entry.amount, FontFace = UI.FONT_NUM, TextSize = math.floor(rowH * 0.42), TextColor3 = style.value, Parent = cell })
		amount:SetAttribute("NoTranslate", true)
	end
end

local LOOP = -1

-- 제일 좋은 칸: 깃발 그림. 아직 안 받았으면 둘레 빛이 일렁이고, 빛살이 천천히 돌고, 불씨가 떠오른다
local function drawBanner(cell, style, claimed)
	local width, height = style.width, style.height
	if not claimed then
		local aura = create("Frame", { Name = "Aura", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = px(width + 70, height + 90), BackgroundTransparency = 1, Interactable = false, Parent = cell })
		local glow = UI.glow(aura, Color3.fromRGB(255, 120, 50), 0.4, Vector2.zero)
		TweenService:Create(glow, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, LOOP, true), { BackgroundTransparency = 0.6 }):Play()
	end
	create("ImageLabel", { Name = "Banner", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = px(width + BANNER_MARGIN.X * 2, height + BANNER_MARGIN.Y * 2), BackgroundTransparency = 1, Image = BANNER, Parent = cell })
	if claimed then
		return
	end
	local rays = create("ImageLabel", { Name = "Rays", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, height / 2 + style.iconY), Size = px(132, 132), BackgroundTransparency = 1, Image = RAYS, ImageColor3 = RAY_COLOR, ImageTransparency = 0.45, Parent = cell })
	TweenService:Create(rays, TweenInfo.new(36, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, LOOP), { Rotation = 360 }):Play()
	local random = Random.new()
	for _ = 1, 9 do
		local size = random:NextInteger(3, 5)
		local x = random:NextNumber(24, width - 24)
		local ember = create("Frame", { Name = "Ember", AnchorPoint = Vector2.new(0.5, 0.5), Position = px(x, random:NextNumber(168, 212)), Size = px(size, size), Rotation = 45, BackgroundColor3 = EMBER_COLOR, BorderSizePixel = 0, Interactable = false, Parent = cell })
		TweenService:Create(ember, TweenInfo.new(random:NextNumber(2.4, 4.4), Enum.EasingStyle.Sine, Enum.EasingDirection.Out, LOOP, false, random:NextNumber(0, 1.2)), {
			Position = px(x + random:NextNumber(-14, 14), random:NextNumber(48, 92)),
			BackgroundTransparency = 1,
		}):Play()
	end
end

local claim

-- index 번째 칸. state: "claimed" | "today" | "later"
local function drawCell(index, reward, style, x, width, state)
	local today, claimed = state == "today", state == "claimed"
	local cell = create("TextButton", {
		Name = "Day" .. index,
		Position = px(x, style.top),
		Size = px(width, style.height),
		Text = "",
		AutoButtonColor = false,
		BackgroundTransparency = if style.banner then 1 else 0,
		BackgroundColor3 = style.back,
		BorderSizePixel = 0,
		Interactable = today,
		Parent = cellFolder,
	})
	if style.banner then
		drawBanner(cell, style, claimed)
	else
		UI.corner(cell, 6)
		local line = UI.stroke(cell, if today then C.gold else style.line, if today then 2 else 1)
		local glowAlpha = math.max(style.glow, if today then 0.28 else 0)
		if glowAlpha > 0 then
			UI.glow(cell, C.gold, glowAlpha, Vector2.new(0, -0.08))
		end
		if today then
			UI.hoverLine(cell, line, C.gold, C.text)
		end
	end
	if style.crest then
		-- 장식은 칸 밖으로 나와 있어 받은 칸을 덮는 어두운 막(ZIndex 4)이 반만 가린다: 막 위에 두고 색을 직접 어둡게
		create("ImageLabel", { Name = "Crest", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 1), Size = px(width, width * CREST_RATIO), BackgroundTransparency = 1, Image = CREST, ImageColor3 = if claimed then CREST_COLOR:Lerp(C.panel, 0.7) else CREST_COLOR, ZIndex = 5, Parent = cell })
	end
	text({ Name = "Day", Position = px(0, style.dayY), Size = px(width, 24), Text = ("Day %d"):format(index), FontFace = if today or reward.special then UI.FONT_BOLD else UI.FONT, TextSize = style.daySize, TextColor3 = if today and not style.banner then C.gold else style.day, TextXAlignment = CENTER, Parent = cell })
	drawReward(cell, reward, style, width)
	if today then
		local tag = text({ Name = "Today", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, -style.tagY), Size = px(64, 24), Text = "Today", FontFace = UI.FONT_BOLD, TextColor3 = C.tip, TextXAlignment = CENTER, BackgroundColor3 = C.gold, BackgroundTransparency = 0, Parent = cell })
		UI.corner(tag, 4)
		cell.Activated:Connect(function()
			claim()
		end)
	elseif claimed then
		if style.banner then
			-- 네모가 아니라 막을 덮을 수 없다: 그림과 글자를 직접 어둡게
			for _, part in cell:GetChildren() do
				if part:IsA("ImageLabel") then
					part.ImageColor3 = CLAIMED_TINT
				elseif part:IsA("TextLabel") then
					part.TextTransparency = 0.6
				end
			end
		else
			local dim = create("Frame", { Name = "Dim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = C.panel, BackgroundTransparency = 0.3, BorderSizePixel = 0, ZIndex = 4, Interactable = false, Parent = cell })
			UI.corner(dim, 6)
		end
		create("ImageLabel", { Name = "Stamp", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = px(style.stamp, style.stamp), Rotation = -6, BackgroundTransparency = 1, Image = STAMP, ImageColor3 = C.text, ZIndex = 6, Parent = cell })
	end
end

local function renderTime()
	local minutes = math.max(1, math.ceil((deadline - os.clock()) / 60))
	local hours = minutes // 60
	timeLabel.Text = if hours > 0 then ("Next reward in %dh %dm"):format(hours, minutes % 60) else ("Next reward in %dm"):format(minutes)
end

local function render()
	UI.clear(cellFolder)
	local count = #view.rewards
	local styles, total, fixed = {}, 0, 0
	for i, reward in view.rewards do
		-- 창 아래까지 내려오는 큰 칸은 마지막 자리에만 (가운데면 [받기] 버튼과 겹친다)
		styles[i] = if reward.special == "best" and i == count then STYLES.best elseif reward.special then STYLES.good else STYLES.normal
		total += styles[i].weight
		fixed += styles[i].width or 0
	end
	local unit = (WIN_W - PAD * 2 - GAP * (count - 1) - fixed) / math.max(total, 1)
	local x = PAD
	for i, reward in view.rewards do
		local width = styles[i].width or unit * styles[i].weight
		drawCell(i, reward, styles[i], x, width, if i <= view.step then "claimed" elseif i == view.step + 1 and view.claimable then "today" else "later")
		x += width + GAP
	end
	-- 버튼·남은 시간은 큰 칸을 뺀 자리의 가운데
	local right = WIN_W - PAD - (if styles[count] == STYLES.best then STYLES.best.width + GAP else 0)
	local middle = UDim2.fromOffset((PAD + right) / 2, BUTTON_Y)
	claimButton.button.Position = middle
	timeLabel.Position = middle
	claimButton.button.Visible = view.claimable
	timeLabel.Visible = not view.claimable
	renderTime()
end

-- 서버에 물어보고 화면 데이터를 받는다. 반환: 성공, 문장, 받은 보상
local function request(action)
	serial += 1
	local mine = serial
	local sent, ok, message, data, reward = pcall(remote.InvokeServer, remote, action)
	if not sent then
		return false, "Could not reach the server."
	end
	if type(data) == "table" and mine == serial then
		view = data
		deadline = os.clock() + data.resetIn
		menuItem.setVisible(data.unlocked)
		menuItem.setAlert(data.claimable)
		render()
	end
	return ok, message, reward
end

local function close()
	WindowFocus.closed("Attendance")
	gui.Enabled = false
end

local function open()
	if not view or not view.unlocked then
		return
	end
	WindowFocus.opened("Attendance", close)
	view.autoOpen = false
	gui.Enabled = true
	task.spawn(request, "seen") -- 오늘은 다시 저절로 열지 않게 + 남은 시간 새로 받기
end

-- 도장이 위에서 찍히는 연출. 찍히는 순간까지 기다린다
local function playStamp(index)
	local cell = cellFolder:FindFirstChild("Day" .. index)
	local stamp = cell and cell:FindFirstChild("Stamp")
	if not stamp then
		return
	end
	local size = stamp.Size
	local dim = cell:FindFirstChild("Dim") -- 깃발 칸에는 없다
	local shade = dim and dim.BackgroundTransparency
	stamp.Size = px(size.X.Offset * 2.3, size.Y.Offset * 2.3)
	stamp.ImageTransparency = 1
	if dim then
		dim.BackgroundTransparency = 1
	end
	TweenService:Create(stamp, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = size, ImageTransparency = 0 }):Play()
	task.wait(0.16)
	UISound.play("StampHit")
	if dim then
		TweenService:Create(dim, TweenInfo.new(0.25), { BackgroundTransparency = shade }):Play()
	end
	-- 찍힌 힘으로 칸이 눌렸다 돌아온다
	local rest = cell.Position
	cell.Position = rest + px(0, 5)
	TweenService:Create(cell, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
end

-- 보상 카드가 나오는 중 (다른 보상 카드 포함)
local function cardPlaying(): boolean
	local card = player.PlayerGui:FindFirstChild("StoryRewardCard")
	return card ~= nil and card:FindFirstChild("Inner", true) ~= nil
end

-- 카드는 창 위쪽에 겹쳐 뜬다. 떠 있는 동안 창을 어둡게 눌러 글자가 섞이지 않게 한다
local function showCard(reward)
	UISound.play("ContractClaim")
	RewardCard.show("Daily reward claimed!", reward)
	TweenService:Create(veil, TweenInfo.new(0.15), { BackgroundTransparency = 0.15 }):Play()
	repeat
		task.wait(0.1)
	until not cardPlaying()
	TweenService:Create(veil, TweenInfo.new(0.25), { BackgroundTransparency = 1 }):Play()
end

function claim()
	if claiming or not view or not view.claimable then
		return
	end
	claiming = true
	local ok, message, reward = request("claim")
	if ok and reward then
		playStamp(view.step)
		task.wait(0.25)
		showCard(reward)
	else
		UISound.play("Denied")
		Banner.show(message or "Something went wrong. Please try again.", nil, "warn")
	end
	claiming = false
end

local function blocked(): boolean
	if HudHide.isActive() or WindowFocus.isAnyOpen() or Dialog.isOpen() or RaidReportController.isBusy() then
		return true
	end
	local playerGui = player.PlayerGui
	for _, name in BLOCKING_GUIS do
		local other = playerGui:FindFirstChild(name)
		if other and (not other:IsA("ScreenGui") or other.Enabled) then
			return true
		end
	end
	return cardPlaying()
end

-- 오늘 처음이면 화면이 비기를 기다렸다가 연다
local function openWhenClear()
	if watching then
		return
	end
	watching = true
	local clear = 0
	while view and view.autoOpen do
		clear = if blocked() then 0 else clear + 0.25
		if clear >= AUTO_CLEAR then
			open()
			break
		end
		task.wait(0.25)
	end
	watching = false
end

local function build(playerGui)
	local subtitle
	gui, window, subtitle = UI.centerWindow(playerGui, { name = "AttendanceGui", title = "Daily Rewards", width = WIN_W, height = WIN_H, onClose = close })
	subtitle.Size = px(WIN_W - 100, 20)
	subtitle.FontFace = UI.FONT
	subtitle.TextSize = 17
	subtitle.Text = "One a day. Miss a day and you pick up where you left off."
	-- 버튼으로 만들어 창 안 빈 곳을 누른 것을 여기서 삼킨다 (Frame 이면 뒤 막까지 지나가서 창이 닫힌다)
	cellFolder = create("TextButton", { Name = "Days", Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, BackgroundTransparency = 1, Parent = window })
	window.Close.ZIndex = 2
	claimButton = UI.button({ Name = "Claim", AnchorPoint = Vector2.new(0.5, 0), Size = px(BUTTON_W, BUTTON_H), Visible = false, Parent = window }, "Claim", "gold", 18)
	claimButton.button.Activated:Connect(claim)
	timeLabel = text({ Name = "NextIn", AnchorPoint = Vector2.new(0.5, 0), Size = px(500, BUTTON_H), TextSize = 16, TextColor3 = C.soft, TextXAlignment = CENTER, Visible = false, Parent = window })
	veil = create("Frame", { Name = "Veil", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 1, BorderSizePixel = 0, Interactable = false, ZIndex = 5, Parent = gui })
end

function AttendanceController.init()
	if game.PlaceId ~= PlaceConfig.TOWN then
		return
	end
	remote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild(Config.REMOTE)
	menuItem = HudMenu.item("attendance")
	build(player:WaitForChild("PlayerGui"))
	HudMenu.bind("attendance", function()
		if gui.Enabled then
			UISound.play("Close")
			close()
		else
			open()
		end
	end)

	-- 창이 처음 열릴 때 깃발·도장이 늦게 뜨지 않게 미리 받는다 (주소 글자로 넘기면 실패한다: ImageLabel 로)
	task.spawn(function()
		local images = {}
		for i, image in { BANNER, RAYS, CREST, STAMP } do
			images[i] = create("ImageLabel", { Image = image })
		end
		ContentProvider:PreloadAsync(images)
	end)

	task.spawn(function()
		local tries = 0
		repeat -- 서버가 저장값을 불러오는 중이면 다시 묻는다
			request("get")
			if not view then
				tries += 1
				task.wait(if tries < 30 then 1 else 10)
			end
		until view
		openWhenClear()

		-- 날이 바뀌면 빨간 표시만 켠다. 창이 열려 있으면 남은 시간도 고친다
		while true do
			task.wait(1)
			if os.clock() >= deadline then
				deadline = os.clock() + 5 -- 답을 못 받으면 5초 뒤 다시
				request("get")
			elseif gui.Enabled then
				renderTime()
			end
		end
	end)
	player:GetAttributeChangedSignal("TutorialStep"):Connect(function()
		if view and not view.unlocked and player:GetAttribute("TutorialStep") == "done" then
			request("get")
			task.wait(TUTORIAL_DELAY)
			openWhenClear()
		end
	end)
end

return AttendanceController
