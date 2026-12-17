--!nonstrict
-- 스탯 거미줄 창 (2026-12-17 프로토타입, 같은 날 사용자: 전체화면 + 가방 UI 디자인 + 노드 정보는 마우스 올림).
-- HudMenu STATS 칸이나 K 키로 열고 닫는다. 판정·저장은 서버(Services.StatTree), 규칙은 Shared.Config.StatTreeConfig.
-- 배치: 화면 전체를 덮는 패널(가방 패널과 같은 색·글꼴). 위 제목줄(제목·레벨 / 남은 포인트·초기화·닫기),
--   가운데 거미줄(가운데 노드 + 대각선 4갈래), 왼쪽 아래 합계 카드, 오른쪽 아래 확대·축소·가운데로 버튼.
--   거미줄은 화면에 맞추지 않고 크게 그린다 (같은 날 사용자): 빈 곳을 끌면 이동, 마우스 휠·두 손가락으로 확대·축소.
--   DRAG_SLOP 넘게 움직이면 끌기로 보고 노드 클릭은 무시. 이동 범위는 거미줄 끝이 화면 가운데까지.
-- 노드: 마우스를 올리면 툴팁(가방 툴팁 모양), 클릭 +1, Shift+클릭 +5, Ctrl+클릭 최대.
--   자리·크기는 노드의 at·size(없으면 tier), 선은 requires 마다 하나 (서로 이어진 쌍은 한 번, 가는 선). 갈래 이름은 label 노드 바깥.
--   터치: 처음 누르면 툴팁, 같은 노드를 한 번 더 누르면 +1.
-- 초기화(Reset)는 두 번 눌러야 한다 (프로토타입은 무료). 남은 포인트가 있으면 메뉴 STATS 칸에 숫자 + 빨간 점.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config.StatTreeConfig)
local HudMenu = require(ReplicatedStorage.Shared.UI.HudMenu)
local WindowFocus = require(ReplicatedStorage.Shared.UI.WindowFocus)
local UISound = require(ReplicatedStorage.Shared.UI.UISound)
local ScreenFit = require(ReplicatedStorage.Shared.UI.ScreenFit)

local player = Players.LocalPlayer

local WINDOW_NAME = "StatTree"
local TOUCH = ScreenFit.TOUCH
local TEXT_SCALE = if TOUCH then 1.15 else 1.18 -- 가방 창과 같은 글자 배율
local HEAD_H = 56 -- 제목줄 높이 (가방과 같다)
local WEB_W, WEB_H = 1400, 1400 -- 거미줄 설계 크기 (가운데 = 시작 노드)
local ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX = 1.7, 0.7, 2.6
local ZOOM_STEP = 1.15 -- 휠 한 칸 / 버튼 한 번의 배율
local DRAG_SLOP = 6 -- 이만큼(픽셀) 움직이면 클릭이 아니라 끌기
local TIER_DIST = { 112, 212, 312 } -- 가운데에서 노드까지 거리
local TIER_SIZE = { 58, 66, 90 } -- 노드 지름 (바깥 노드가 가장 크다)
local CENTER_SIZE = 84
local TIP_W = 300
local RESET_CONFIRM = 3 -- 초기화 두 번째 누르기를 기다리는 시간(초)

-- 색: 가방 창(InventoryView)과 같은 어두운 중립 톤 + 뚼색 글자
local C = {
	panel = Color3.fromRGB(20, 21, 23),
	stroke = Color3.fromRGB(52, 50, 46),
	divider = Color3.fromRGB(38, 39, 42),
	text = Color3.fromRGB(233, 227, 212),
	soft = Color3.fromRGB(189, 182, 166),
	label = Color3.fromRGB(141, 135, 122),
	dim = Color3.fromRGB(111, 106, 96),
	slot = Color3.fromRGB(22, 23, 26),
	empty = Color3.fromRGB(16, 17, 19),
	emptyStroke = Color3.fromRGB(36, 37, 40),
	tip = Color3.fromRGB(13, 14, 16),
	tipStroke = Color3.fromRGB(58, 56, 51),
	card = Color3.fromRGB(24, 25, 28),
	gold = Color3.fromRGB(226, 194, 111),
	up = Color3.fromRGB(143, 209, 154),
	down = Color3.fromRGB(240, 163, 94),
}
local BUILDER = "rbxasset://fonts/families/BuilderSans.json"
local FONT = Font.new(BUILDER, Enum.FontWeight.Medium)
local FONT_BOLD = Font.new(BUILDER, Enum.FontWeight.Bold)
local FONT_NUM = Font.new(Font.fromEnum(Enum.Font.Oswald).Family, Enum.FontWeight.SemiBold)

local data = { alloc = {}, level = 1, available = 0 }
local gui, window, webScale
local nodeViews = {} -- [nodeId] = { button, fill, stroke, label }
local lineViews = {} -- { frame, nodeId }
local branchLabels = {} -- [branchId] = 점수 글자
local ui = {}
local hovered = nil -- 툴팁을 띄운 노드 id
local isOpen = false
local resetArmedUntil = 0
local busy = false
local toastToken = 0
local zoom = ZOOM_DEFAULT
local pan = Vector2.zero -- 거미줄 가운데가 본문 가운데에서 벗어난 정도(화면 픽셀)
local drag = nil -- { start = Vector2, pan = Vector2, input = InputObject }
local dragMoved = false -- 마지막 누름이 끌기였는가 (그럼 노드 클릭 무시)
local pinchStart = nil

local StatTreeController = {}

-- 작은 부품 ---------------------------------------------------------------

local function create(className, props)
	local inst = Instance.new(className)
	local parent = props.Parent
	props.Parent = nil
	for k, v in props do
		inst[k] = v
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end

local function text(props)
	local p = {
		BackgroundTransparency = 1,
		FontFace = FONT,
		TextColor3 = C.text,
		TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Center,
		Text = "",
	}
	for k, v in props do
		p[k] = v
	end
	p.TextSize = math.floor(p.TextSize * TEXT_SCALE + 0.5)
	return create("TextLabel", p)
end

local function corner(parent, radius)
	return create("UICorner", { CornerRadius = if radius then UDim.new(0, radius) else UDim.new(1, 0), Parent = parent })
end

local function stroke(parent, color, thickness, transparency)
	return create("UIStroke", {
		Color = color,
		Thickness = thickness or 1,
		Transparency = transparency or 0,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Parent = parent,
	})
end

local function listLayout(parent, padding, props)
	local p = { FillDirection = Enum.FillDirection.Vertical, Padding = UDim.new(0, padding or 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = parent }
	for k, v in props or {} do
		p[k] = v
	end
	return create("UIListLayout", p)
end

local function pad(parent, top, right, bottom, left)
	return create("UIPadding", {
		PaddingTop = UDim.new(0, top),
		PaddingRight = UDim.new(0, right or top),
		PaddingBottom = UDim.new(0, bottom or top),
		PaddingLeft = UDim.new(0, left or right or top),
		Parent = parent,
	})
end

-- 가방 창 닫기 버튼과 같은 X
local function closeGlyph(parent, color)
	for _, rotation in { 45, -45 } do
		create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(16, 2),
			Rotation = rotation,
			BackgroundColor3 = color,
			BorderSizePixel = 0,
			Parent = parent,
		})
	end
end

-- 테두리 버튼 (가방 창 버튼처럼 마우스를 올리면 테두리가 밝아짐)
local function outlineButton(label, props)
	local b = create("TextButton", {
		AutoButtonColor = false,
		BackgroundColor3 = C.card,
		BorderSizePixel = 0,
		FontFace = FONT_BOLD,
		TextSize = math.floor(14 * TEXT_SCALE + 0.5),
		TextColor3 = C.soft,
		Text = label,
	})
	for k, v in props do
		b[k] = v
	end
	corner(b, 6)
	local line = stroke(b, C.stroke)
	b.MouseEnter:Connect(function()
		line.Color = C.soft
	end)
	b.MouseLeave:Connect(function()
		line.Color = C.stroke
	end)
	return b
end

local function mix(a: Color3, b: Color3, t: number): Color3
	return a:Lerp(b, t)
end

local function nodePosition(node)
	local branch = Config.branch(node.branch)
	if node.pos then
		-- 갈래 방향(y)과 그 오른쪽(x) 기준 자리
		local f = math.rad(branch.angle)
		local r = math.rad(branch.angle + 90)
		return Vector2.new(WEB_W / 2, WEB_H / 2)
			+ Vector2.new(math.cos(f), math.sin(f)) * node.pos.y
			+ Vector2.new(math.cos(r), math.sin(r)) * node.pos.x
	end
	local a = math.rad(branch.angle + (if node.at then node.at.a else 0))
	local d = if node.at then node.at.d else TIER_DIST[node.tier]
	return Vector2.new(WEB_W / 2 + math.cos(a) * d, WEB_H / 2 + math.sin(a) * d)
end

local function nodeSize(node): number
	return node.size or TIER_SIZE[node.tier] or 54
end

local function linked(a, b): boolean
	return a.requires ~= nil and table.find(a.requires, b.id) ~= nil
end

local function titleCase(s: string): string
	return (string.lower(s):gsub("^%l", string.upper))
end

-- 서버 ---------------------------------------------------------------------

-- 반환: 성공, 문장 (view 는 받을 때마다 갱신)
local function request(action, nodeId, amount)
	local remote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("StatTreeRequest", 5)
	if not remote then
		return false, "Stats are not available."
	end
	local ok, success, msg, view = pcall(remote.InvokeServer, remote, action, nodeId, amount)
	if not ok then
		return false, "Could not reach the server."
	end
	if type(view) == "table" then
		data = view
	end
	return success == true, msg
end

-- 그리기 -------------------------------------------------------------------

local function refreshBadge()
	local item = HudMenu.item("stats")
	item.badge.Text = if data.available > 0 then tostring(data.available) else ""
	item.setAlert(data.available > 0)
end

local function toast(message)
	if not ui.toast or not message or message == "" then
		return
	end
	toastToken += 1
	local token = toastToken
	ui.toast.Text = message
	ui.toast.TextTransparency = 0
	ui.toast.Visible = true
	task.delay(2, function()
		if token == toastToken then
			TweenService:Create(ui.toast, TweenInfo.new(0.3), { TextTransparency = 1 }):Play()
		end
	end)
end

-- 툴팁 (가방 툴팁과 같은 카드) -------------------------------------------------

local function tipRow(parent, order, left, right, rightColor)
	if #right > 22 then
		-- 긴 효과 글: 이름 위, 값 아래 (한 줄에 두면 겹침)
		local box = create("Frame", { LayoutOrder = order, Size = UDim2.new(1, 0, 0, math.floor(38 * TEXT_SCALE)), BackgroundTransparency = 1, Parent = parent })
		text({ Size = UDim2.new(1, 0, 0, math.floor(17 * TEXT_SCALE)), Text = left, TextSize = 12, TextColor3 = C.label, Parent = box })
		text({ Position = UDim2.fromOffset(0, math.floor(17 * TEXT_SCALE)), Size = UDim2.new(1, 0, 0, math.floor(20 * TEXT_SCALE)), Text = right, TextSize = 14, FontFace = FONT_BOLD, TextColor3 = rightColor or C.text, TextTruncate = Enum.TextTruncate.AtEnd, Parent = box })
		return box
	end
	local row = create("Frame", { LayoutOrder = order, Size = UDim2.new(1, 0, 0, math.floor(20 * TEXT_SCALE)), BackgroundTransparency = 1, Parent = parent })
	text({ Size = UDim2.fromScale(0.45, 1), Text = left, TextSize = 13, TextColor3 = C.label, Parent = row })
	text({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromScale(0.75, 1), Text = right, TextSize = 14, FontFace = FONT_BOLD, TextColor3 = rightColor or C.text, TextXAlignment = Enum.TextXAlignment.Right, Parent = row })
	return row
end

local function fillTip(node)
	local tip = ui.tip
	for _, child in tip:GetChildren() do
		if not child:IsA("UIListLayout") and not child:IsA("UIPadding") and not child:IsA("UICorner") and not child:IsA("UIStroke") then
			child:Destroy()
		end
	end
	local branch = Config.branch(node.branch)
	local alloc = data.alloc
	local n = alloc[node.id] or 0
	local open = Config.unlocked(alloc, node)
	local full = n >= node.max

	-- 머리: 이름 + 투자량, 아래 갈래·노드 번호
	local head = create("Frame", { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, math.floor(44 * TEXT_SCALE)), BackgroundTransparency = 1, Parent = tip })
	text({ Size = UDim2.new(1, -70, 0, math.floor(24 * TEXT_SCALE)), Text = node.name, FontFace = FONT_BOLD, TextSize = 18, Parent = head })
	text({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 70, 0, math.floor(24 * TEXT_SCALE)), Text = ("%d / %d"):format(n, node.max), FontFace = FONT_NUM, TextSize = 18, TextColor3 = if full then C.gold else branch.color, TextXAlignment = Enum.TextXAlignment.Right, Parent = head })
	text({ Position = UDim2.fromOffset(0, math.floor(25 * TEXT_SCALE)), Size = UDim2.new(1, 0, 0, math.floor(17 * TEXT_SCALE)), Text = if node.key then ("%s  ·  Key Node"):format(titleCase(branch.name)) else titleCase(branch.name), TextSize = 12, TextColor3 = branch.color, Parent = head })
	-- 진행 막대
	local track = create("Frame", { LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 5), BackgroundColor3 = Color3.fromRGB(30, 31, 34), BorderSizePixel = 0, Parent = tip })
	corner(track, 3)
	local fill = create("Frame", { Size = UDim2.fromScale(n / node.max, 1), BackgroundColor3 = if full then C.gold else branch.color, BorderSizePixel = 0, Parent = track })
	corner(fill, 3)

	-- 효과 줄
	local order = 3
	for _, e in node.effects do
		tipRow(tip, order, "Now", Config.describe(e.stat, e.per * n), if n > 0 then C.text else C.dim)
		tipRow(tip, order + 1, "Per point", Config.describe(e.stat, e.per), C.soft)
		order += 2
	end

	-- 완성 효과 카드 (켜지면 금색 테두리)
	if node.keystone then
		local card = create("Frame", { LayoutOrder = order, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = C.card, BorderSizePixel = 0, Parent = tip })
		corner(card, 6)
		stroke(card, if full then C.gold else C.stroke)
		pad(card, 8, 10)
		listLayout(card, 2)
		text({ LayoutOrder = 1, Size = UDim2.new(1, 0, 0, math.floor(17 * TEXT_SCALE)), Text = if full then "Full Bonus  ·  Active" else ("Full Bonus  ·  at %d / %d"):format(node.max, node.max), FontFace = FONT_BOLD, TextSize = 12, TextColor3 = if full then C.gold else C.label, Parent = card })
		text({ LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true, Text = Config.describe(node.keystone.stat, node.keystone.value), TextSize = 14, TextColor3 = if full then C.text else C.soft, Parent = card })
		order += 1
	end

	-- 해금 조건
	if node.requires and not open then
		text({ LayoutOrder = order, Size = UDim2.new(1, 0, 0, math.floor(18 * TEXT_SCALE)), Text = if #node.requires > 1 then "Fill one to unlock:" else "Fill to unlock:", TextSize = 13, TextColor3 = C.down, Parent = tip })
		order += 1
		for _, id in node.requires do
			local req = Config.node(id)
			if req then
				text({ LayoutOrder = order, Size = UDim2.new(1, 0, 0, math.floor(18 * TEXT_SCALE)), Text = ("%s  (%d / %d)"):format(req.name, alloc[id] or 0, Config.need(req)), TextSize = 13, TextColor3 = C.soft, Parent = tip })
				order += 1
			end
		end
	end

	-- 맨 아래 조작 안내 (가방 툴팁 FOOT 와 같은 자리)
	local foot
	if full then
		foot = "This node is full"
	elseif not open then
		foot = "Locked"
	elseif data.available <= 0 then
		foot = "No points left"
	elseif TOUCH then
		foot = "Tap again to add 1 point"
	else
		foot = "Click +1  ·  Shift+Click +5  ·  Ctrl+Click Max"
	end
	create("Frame", { LayoutOrder = order, Size = UDim2.new(1, 0, 0, 1), BackgroundColor3 = C.divider, BorderSizePixel = 0, Parent = tip })
	text({ LayoutOrder = order + 1, Size = UDim2.new(1, 0, 0, math.floor(18 * TEXT_SCALE)), Text = foot, TextSize = 12, TextColor3 = C.dim, Parent = tip })
end

-- 노드 옆에 툴팁 (오른쪽, 넘치면 왼쪽. 위아래는 화면 안으로)
local function placeTip(nodeId)
	local v = nodeViews[nodeId]
	if not v or not ui.tip.Visible then
		return
	end
	local b = v.button
	local pos, size = b.AbsolutePosition, b.AbsoluteSize
	local screen = gui.AbsoluteSize
	local tipSize = ui.tip.AbsoluteSize
	local x = pos.X + size.X + 14
	if x + tipSize.X > screen.X - 12 then
		x = pos.X - 14 - tipSize.X
	end
	local y = math.clamp(pos.Y + size.Y / 2 - tipSize.Y / 2, 12, math.max(12, screen.Y - tipSize.Y - 12))
	ui.tip.Position = UDim2.fromOffset(x, y)
end

local function showTip(nodeId)
	hovered = nodeId
	fillTip(Config.node(nodeId))
	ui.tip.Visible = true
	placeTip(nodeId)
	task.defer(placeTip, nodeId) -- 크기(AutomaticSize)가 다음 프레임에 정해진다
end

local function hideTip(nodeId)
	if nodeId == nil or hovered == nodeId then
		hovered = nil
		if ui.tip then
			ui.tip.Visible = false
		end
	end
end

local function render()
	refreshBadge()
	if not gui then
		return
	end
	local alloc = data.alloc
	ui.level.Text = ("Level %d"):format(data.level)
	ui.points.Text = tostring(math.max(0, data.available))
	ui.points.TextColor3 = if data.available > 0 then C.gold else C.dim
	ui.centerLevel.Text = tostring(data.level)
	ui.centerPoints.Text = if data.available > 0 then ("%d pts"):format(data.available) else "Lv"

	local branchTotal = {}
	for _, node in Config.NODES do
		local v = nodeViews[node.id]
		local color = Config.branch(node.branch).color
		local n = alloc[node.id] or 0
		branchTotal[node.branch] = (branchTotal[node.branch] or 0) + n
		local open = Config.unlocked(alloc, node)
		local full = n >= node.max
		v.label.Text = ("%d/%d"):format(n, node.max)
		if not open then
			v.button.BackgroundColor3 = C.empty
			v.fill.Visible = false
			v.stroke.Color = C.emptyStroke
			v.stroke.Thickness = 1.5
			v.label.TextColor3 = C.dim
		else
			v.button.BackgroundColor3 = C.slot
			v.fill.Visible = n > 0
			v.fill.BackgroundColor3 = color
			v.fillGrad.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, if full then 0.35 else 0.6),
				NumberSequenceKeypoint.new(1, 1),
			})
			v.stroke.Color = if full then C.gold elseif n > 0 then color else mix(color, C.slot, 0.55)
			v.stroke.Thickness = if full then 2.5 else 2
			v.label.TextColor3 = if n > 0 then C.text else C.soft
		end
	end
	for _, line in lineViews do
		local node = Config.node(line.nodeId)
		local from = line.fromId and Config.node(line.fromId)
		local color = Config.branch(node.branch).color
		local lit = (alloc[node.id] or 0) > 0 and (from == nil or (alloc[from.id] or 0) > 0)
		local open = Config.unlocked(alloc, node) or (from ~= nil and line.mutual and Config.unlocked(alloc, from))
		line.frame.BackgroundColor3 = if lit then color elseif open then mix(color, C.slot, 0.6) else C.divider
	end
	for id, label in branchLabels do
		label.Text = ("%d pts"):format(branchTotal[id] or 0)
	end

	-- 합계 카드
	local totals = Config.totals(alloc)
	local order = {}
	for stat in totals do
		table.insert(order, stat)
	end
	table.sort(order)
	for _, child in ui.totalsList:GetChildren() do
		if child:IsA("TextLabel") then
			child:Destroy()
		end
	end
	for i, stat in order do
		text({ LayoutOrder = i, Size = UDim2.new(1, 0, 0, math.floor(19 * TEXT_SCALE)), Text = Config.describe(stat, totals[stat]), TextSize = 13, TextColor3 = C.soft, Parent = ui.totalsList })
	end
	if #order == 0 then
		text({ LayoutOrder = 1, Size = UDim2.new(1, 0, 0, math.floor(19 * TEXT_SCALE)), Text = "No points spent yet", TextSize = 13, TextColor3 = C.dim, Parent = ui.totalsList })
	end
	ui.reset.Text = if os.clock() < resetArmedUntil then "Confirm Reset?" else "Reset"
	ui.reset.TextColor3 = if os.clock() < resetArmedUntil then C.down else C.soft

	if hovered and ui.tip.Visible then
		fillTip(Config.node(hovered))
		task.defer(placeTip, hovered)
	end
end

local function bump(nodeId)
	local v = nodeViews[nodeId]
	local scale = v and v.button:FindFirstChildOfClass("UIScale")
	if scale then
		scale.Scale = 1.12
		TweenService:Create(scale, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
end

local function addPoints(nodeId, amount)
	if busy then
		return
	end
	busy = true
	local ok, msg = request("add", nodeId, amount)
	busy = false
	if ok then
		UISound.play("Drop")
		bump(nodeId)
	else
		toast(msg)
	end
	render()
end

-- 만들기 -------------------------------------------------------------------

-- 본문(제목줄 아래) 가운데, 화면 좌표 (IgnoreGuiInset)
local function bodyCenter(): Vector2
	local size = gui.AbsoluteSize
	local top = (ui.inset or 0) + HEAD_H
	return Vector2.new(size.X / 2, top + (size.Y - top) / 2)
end

local function layout()
	if not gui then
		return
	end
	-- 가장 먼 노드가 화면 가운데까지만 오게
	local lim = (ui.extent or Vector2.new(WEB_W / 2, WEB_H / 2)) * zoom
	pan = Vector2.new(math.clamp(pan.X, -lim.X, lim.X), math.clamp(pan.Y, -lim.Y, lim.Y))
	local c = bodyCenter() + pan
	ui.webHolder.Position = UDim2.fromOffset(c.X, c.Y)
	webScale.Scale = zoom
	if hovered then
		placeTip(hovered)
	end
end

-- focus(화면 좌표) 아래 점이 그대로 있도록 확대·축소
local function setZoom(newZoom: number, focus: Vector2?)
	if not gui then
		return
	end
	newZoom = math.clamp(newZoom, ZOOM_MIN, ZOOM_MAX)
	if math.abs(newZoom - zoom) < 1e-4 then
		return
	end
	local f = focus or bodyCenter()
	local c = bodyCenter() + pan
	local p = (f - c) / zoom
	zoom = newZoom
	pan = f - p * zoom - bodyCenter()
	layout()
end

local function recenter()
	pan = Vector2.zero
	zoom = ZOOM_DEFAULT
	layout()
end

-- 누른 곳이 끌기를 시작하면 안 되는 곳인가 (제목줄·합계 카드·확대 버튼)
local function blockedAt(p: Vector2): boolean
	if p.Y < (ui.inset or 0) + HEAD_H then
		return true
	end
	for _, g in { ui.totals, ui.controls } do
		if g then
			local a, s = g.AbsolutePosition, g.AbsoluteSize
			if p.X >= a.X and p.X <= a.X + s.X and p.Y >= a.Y and p.Y <= a.Y + s.Y then
				return true
			end
		end
	end
	return false
end

local function screenPos(input: InputObject): Vector2
	return Vector2.new(input.Position.X, input.Position.Y) + (ui.insetVec or Vector2.zero)
end

-- 끌기·휠·핀치 (창이 열려 있을 때만)
local function bindNavigation()
	UserInputService.InputBegan:Connect(function(input)
		if not isOpen then
			return
		end
		local t = input.UserInputType
		if t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch then
			return
		end
		dragMoved = false
		if drag or pinchStart then
			return
		end
		local p = screenPos(input)
		if blockedAt(p) then
			return
		end
		drag = { start = p, pan = pan, input = input }
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not isOpen then
			return
		end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseWheel then
			-- 마우스가 가리키는 곳을 기준으로 (GetMouseLocation 은 메뉴 줄을 포함한 화면 좌표 = 이 ScreenGui 좌표)
			setZoom(zoom * (if input.Position.Z > 0 then ZOOM_STEP else 1 / ZOOM_STEP), UserInputService:GetMouseLocation())
			return
		end
		if not drag or pinchStart then
			return
		end
		local same = if t == Enum.UserInputType.Touch then input == drag.input else t == Enum.UserInputType.MouseMovement
		if not same then
			return
		end
		local delta = screenPos(input) - drag.start
		if not dragMoved and delta.Magnitude < DRAG_SLOP then
			return
		end
		if not dragMoved then
			dragMoved = true
			hovered = nil
			ui.tip.Visible = false
		end
		pan = drag.pan + delta
		layout()
	end)
	UserInputService.InputEnded:Connect(function(input)
		if drag and (input == drag.input or input.UserInputType == Enum.UserInputType.MouseButton1) then
			drag = nil
		end
	end)
	UserInputService.TouchPinch:Connect(function(positions, scale, _velocity, state)
		if not isOpen then
			return
		end
		if state == Enum.UserInputState.Begin then
			pinchStart = zoom
			drag = nil
			dragMoved = true
		elseif state == Enum.UserInputState.Change and pinchStart then
			local focus = nil
			if #positions >= 2 then
				focus = (Vector2.new(positions[1].X, positions[1].Y) + Vector2.new(positions[2].X, positions[2].Y)) / 2 + (ui.insetVec or Vector2.zero)
			end
			setZoom(pinchStart * scale, focus)
		else
			pinchStart = nil
		end
	end)
end

local function build()
	gui = create("ScreenGui", {
		Name = "StatTreeGui",
		ResetOnSpawn = false,
		IgnoreGuiInset = true,
		DisplayOrder = 5, -- 가방 창과 같은 층
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		Enabled = false,
	})
	local insetTopLeft = game:GetService("GuiService"):GetGuiInset()
	ui.inset = insetTopLeft.Y
	ui.insetVec = insetTopLeft

	-- 화면 전체 패널 (가방 패널 색, 살짝 비쳐서 흐린 뒷배경이 보인다)
	window = create("Frame", {
		Name = "Window",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = C.panel,
		BackgroundTransparency = 0.06,
		BorderSizePixel = 0,
		Active = true,
		Parent = gui,
	})
	window:SetAttribute("OwnWindowFx", true) -- 열기 연출은 여기서 (HudSlide WindowFx 건너뜀)
	-- 가운데가 조금 밝은 은은한 빛 (거미줄에 시선이 모이게)
	local glow = create("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(40, 38, 34), BorderSizePixel = 0, Parent = window })
	local g = create("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(0.7, 1), NumberSequenceKeypoint.new(1, 1) }), Parent = glow })
	pcall(function()
		g.Type = Enum.GradientType.Elliptical
	end)

	-- 제목줄 (메뉴 줄 아래). 두 줄: 제목 / 레벨 (가방 제목줄과 같은 모양)
	-- 제목줄과 그 위(메뉴 줄 자리)는 불투명: 끌어 올린 거미줄이 아래로 지나간다
	create("Frame", { Name = "TopCover", Size = UDim2.new(1, 0, 0, ui.inset), BackgroundColor3 = C.panel, BorderSizePixel = 0, ZIndex = 5, Parent = window })
	local head = create("Frame", { Name = "Head", Position = UDim2.fromOffset(0, ui.inset), Size = UDim2.new(1, 0, 0, HEAD_H), BackgroundColor3 = C.panel, BorderSizePixel = 0, ZIndex = 5, Parent = window })
	create("Frame", { Position = UDim2.new(0, 0, 1, 0), Size = UDim2.new(1, 0, 0, 1), BackgroundColor3 = C.divider, BorderSizePixel = 0, Parent = head })
	text({ Position = UDim2.fromOffset(24, 5), Size = UDim2.fromOffset(300, 26), Text = "Attributes", FontFace = FONT_BOLD, TextSize = 19, Parent = head })
	ui.level = text({ Position = UDim2.fromOffset(24, 31), Size = UDim2.fromOffset(300, 20), Text = "Level 1", FontFace = FONT_NUM, TextSize = 15, TextColor3 = C.soft, Parent = head })

	-- 오른쪽: 남은 포인트 / 초기화 / 닫기(K)
	local right = create("Frame", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 0), Size = UDim2.new(0, 460, 1, 0), BackgroundTransparency = 1, Parent = head })
	listLayout(right, 14, { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right, VerticalAlignment = Enum.VerticalAlignment.Center })
	local pointsBox = create("Frame", { LayoutOrder = 1, Size = UDim2.fromOffset(150, 36), BackgroundTransparency = 1, Parent = right })
	text({ Size = UDim2.new(1, -58, 1, 0), Text = "Points", TextSize = 14, TextColor3 = C.label, TextXAlignment = Enum.TextXAlignment.Right, Parent = pointsBox })
	ui.points = text({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 50, 1, 0), Text = "0", FontFace = FONT_NUM, TextSize = 24, TextColor3 = C.gold, TextXAlignment = Enum.TextXAlignment.Left, Parent = pointsBox })
	ui.reset = outlineButton("Reset", { Name = "Reset", LayoutOrder = 2, Size = UDim2.fromOffset(140, 36) })
	ui.reset.Parent = right
	ui.reset.Activated:Connect(function()
		if busy then
			return
		end
		if os.clock() >= resetArmedUntil then
			resetArmedUntil = os.clock() + RESET_CONFIRM
			render()
			task.delay(RESET_CONFIRM + 0.05, render)
			return
		end
		resetArmedUntil = 0
		busy = true
		local ok, msg = request("reset")
		busy = false
		if ok then
			UISound.play("Drop")
		else
			toast(msg)
		end
		render()
	end)
	local close = create("TextButton", { Name = "Close", LayoutOrder = 3, Size = UDim2.fromOffset(36, 36), Text = "", AutoButtonColor = false, BackgroundTransparency = 1, Parent = right })
	corner(close, 4)
	local closeLine = stroke(close, C.stroke)
	closeGlyph(close, C.soft)
	local keyLine
	if not TOUCH then
		local key = text({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 1, 0), Size = UDim2.fromOffset(20, 15), FontFace = FONT_NUM, Text = "K", TextSize = 11, TextColor3 = C.soft, TextXAlignment = Enum.TextXAlignment.Center, BackgroundColor3 = C.panel, BackgroundTransparency = 0, ZIndex = 2, Parent = close })
		corner(key, 3)
		keyLine = stroke(key, C.stroke)
	end
	close.MouseEnter:Connect(function()
		closeLine.Color = C.soft
		if keyLine then
			keyLine.Color = C.soft
		end
	end)
	close.MouseLeave:Connect(function()
		closeLine.Color = C.stroke
		if keyLine then
			keyLine.Color = C.stroke
		end
	end)
	close.Activated:Connect(function()
		StatTreeController.close()
	end)

	-- 거미줄 (설계 크기, 화면에 맞춰 UIScale)
	local holder = create("Frame", { Name = "Web", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(WEB_W, WEB_H), BackgroundTransparency = 1, Parent = window })
	ui.webHolder = holder
	webScale = create("UIScale", { Parent = holder })
	local center = Vector2.new(WEB_W / 2, WEB_H / 2)
	local function line(a: Vector2, b: Vector2, nodeId, fromId, mutual)
		local d = b - a
		local mid = (a + b) / 2
		local frame = create("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(mid.X, mid.Y),
			Size = UDim2.fromOffset(d.Magnitude, if mutual then 2 else 3), -- 옆 길로 건너는 실은 가늘게
			Rotation = math.deg(math.atan2(d.Y, d.X)),
			BackgroundColor3 = C.divider,
			BorderSizePixel = 0,
			ZIndex = 1,
			Parent = holder,
		})
		corner(frame, 2)
		table.insert(lineViews, { frame = frame, nodeId = nodeId, fromId = fromId, mutual = mutual })
	end
	-- 이동 범위: 가운데에서 가장 먼 노드까지 (축별)
	local ex, ey = 0, 0
	for _, node in Config.NODES do
		local d = nodePosition(node) - center
		ex = math.max(ex, math.abs(d.X) + 80)
		ey = math.max(ey, math.abs(d.Y) + 80)
	end
	ui.extent = Vector2.new(ex, ey)
	local drawn = {}
	for _, node in Config.NODES do
		if not node.requires then
			line(center, nodePosition(node), node.id)
			continue
		end
		for _, id in node.requires do
			local from = Config.node(id)
			local pair = if node.id < id then node.id .. "|" .. id else id .. "|" .. node.id
			if from and not drawn[pair] then
				drawn[pair] = true
				line(nodePosition(from), nodePosition(node), node.id, id, linked(from, node))
			end
		end
	end

	-- 가운데 노드: 레벨 + 남은 포인트
	local hub = create("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(center.X, center.Y), Size = UDim2.fromOffset(CENTER_SIZE, CENTER_SIZE), BackgroundColor3 = C.card, BorderSizePixel = 0, ZIndex = 2, Parent = holder })
	corner(hub)
	stroke(hub, C.gold, 2)
	ui.centerLevel = text({ Position = UDim2.fromOffset(0, 12), Size = UDim2.new(1, 0, 0, 36), Text = "1", FontFace = FONT_NUM, TextSize = 28, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3, Parent = hub })
	ui.centerPoints = text({ Position = UDim2.fromOffset(0, 48), Size = UDim2.new(1, 0, 0, 18), Text = "Lv", TextSize = 12, TextColor3 = C.gold, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3, Parent = hub })

	for _, node in Config.NODES do
		local pos = nodePosition(node)
		local size = nodeSize(node)
		local b = create("TextButton", {
			Name = node.id,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(pos.X, pos.Y),
			Size = UDim2.fromOffset(size, size),
			AutoButtonColor = false,
			BackgroundColor3 = C.slot,
			BorderSizePixel = 0,
			Text = "",
			ZIndex = 2,
			Parent = holder,
		})
		corner(b)
		create("UIScale", { Parent = b })
		local nodeStroke = stroke(b, C.emptyStroke, 2)
		-- 투자하면 갈래 색 빛이 안쪽에서 번진다 (가방 칸 등급 빛과 같은 방식)
		local fill = create("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, Visible = false, ZIndex = 2, Parent = b })
		corner(fill)
		local fillGrad = create("UIGradient", { Parent = fill })
		pcall(function()
			fillGrad.Type = Enum.GradientType.Elliptical
		end)
		local label = text({ Size = UDim2.fromScale(1, 1), Text = "0/0", FontFace = FONT_NUM, TextSize = if size >= 60 then 17 else 14, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3, Parent = b })
		nodeViews[node.id] = { button = b, fill = fill, fillGrad = fillGrad, stroke = nodeStroke, label = label }

		b.MouseEnter:Connect(function()
			nodeStroke.Transparency = 0
			showTip(node.id)
		end)
		b.MouseLeave:Connect(function()
			hideTip(node.id)
		end)
		b.Activated:Connect(function(input)
			if dragMoved then
				return -- 끌기가 끝난 것이지 클릭이 아님
			end
			local touch = input and input.UserInputType == Enum.UserInputType.Touch
			if touch and hovered ~= node.id then
				showTip(node.id) -- 터치: 처음 누르면 정보만
				return
			end
			local amount = 1
			if UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) or UserInputService:IsKeyDown(Enum.KeyCode.RightControl) then
				amount = node.max
			elseif UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsKeyDown(Enum.KeyCode.RightShift) then
				amount = 5
			end
			task.spawn(addPoints, node.id, amount)
		end)

		-- 갈래 이름 + 갈래 점수: label 노드에서 가운데 반대쪽으로
		if node.label then
			local branch = Config.branch(node.branch)
			local dir = (pos - center).Unit
			local at = pos + dir * (size / 2 + 34)
			local box = create("Frame", {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromOffset(at.X, at.Y),
				Size = UDim2.fromOffset(140, 40),
				BackgroundTransparency = 1,
				ZIndex = 3,
				Parent = holder,
			})
			text({ Size = UDim2.new(1, 0, 0, 22), Text = titleCase(branch.name), FontFace = FONT_BOLD, TextSize = 16, TextYAlignment = Enum.TextYAlignment.Bottom, TextColor3 = branch.color, TextXAlignment = Enum.TextXAlignment.Center, Parent = box })
			branchLabels[branch.id] = text({ Position = UDim2.fromOffset(0, 22), Size = UDim2.new(1, 0, 0, 16), Text = "0 pts", FontFace = FONT_NUM, TextSize = 12, TextColor3 = C.label, TextXAlignment = Enum.TextXAlignment.Center, Parent = box })
		end
	end

	-- 왼쪽 아래: 합계 카드
	-- 오른쪽 아래: 조작 안내 + 축소·확대·가운데로
	local controls = create("Frame", { Name = "ViewControls", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -24, 1, -24), Size = UDim2.fromOffset(340, 64), BackgroundTransparency = 1, ZIndex = 4, Parent = window })
	ui.controls = controls
	text({ Size = UDim2.new(1, 0, 0, 20), Text = if TOUCH then "Drag to move  ·  Pinch to zoom" else "Drag to move  ·  Scroll to zoom", TextSize = 12, TextColor3 = C.dim, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 4, Parent = controls })
	local row = create("Frame", { Position = UDim2.fromOffset(0, 26), Size = UDim2.new(1, 0, 0, 36), BackgroundTransparency = 1, Parent = controls })
	listLayout(row, 8, { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right })
	local zoomOut = outlineButton("−", { Name = "ZoomOut", LayoutOrder = 1, Size = UDim2.fromOffset(40, 36), TextSize = 20, ZIndex = 4 })
	zoomOut.Parent = row
	zoomOut.Activated:Connect(function()
		setZoom(zoom / ZOOM_STEP)
	end)
	local zoomIn = outlineButton("+", { Name = "ZoomIn", LayoutOrder = 2, Size = UDim2.fromOffset(40, 36), TextSize = 20, ZIndex = 4 })
	zoomIn.Parent = row
	zoomIn.Activated:Connect(function()
		setZoom(zoom * ZOOM_STEP)
	end)
	local recenterButton = outlineButton("Center", { Name = "Recenter", LayoutOrder = 3, Size = UDim2.fromOffset(110, 36), ZIndex = 4 })
	recenterButton.Parent = row
	recenterButton.Activated:Connect(recenter)

	local totals = create("Frame", { Name = "Totals", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -24), Size = UDim2.fromOffset(280, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = C.tip, BackgroundTransparency = 0.03, BorderSizePixel = 0, ZIndex = 4, Parent = window })
	corner(totals, 6)
	stroke(totals, C.tipStroke)
	pad(totals, 12, 14)
	listLayout(totals, 6)
	text({ LayoutOrder = 1, Size = UDim2.new(1, 0, 0, math.floor(22 * TEXT_SCALE)), Text = "Total Bonuses", FontFace = FONT_BOLD, TextSize = 15, Parent = totals })
	create("Frame", { LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 1), BackgroundColor3 = C.divider, BorderSizePixel = 0, Parent = totals })
	ui.totals = totals
	ui.totalsList = create("Frame", { LayoutOrder = 3, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, Parent = totals })
	listLayout(ui.totalsList, 0)

	-- 아래 가운데: 짧은 안내 (포인트 부족 등)
	ui.toast = text({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -28), Size = UDim2.fromOffset(600, 24), Text = "", TextSize = 15, TextColor3 = C.down, TextXAlignment = Enum.TextXAlignment.Center, Visible = false, ZIndex = 6, Parent = window })

	-- 툴팁 카드 (가방 툴팁과 같은 모양, 가장 위)
	ui.tip = create("Frame", { Name = "Tooltip", Size = UDim2.fromOffset(TIP_W, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = C.tip, BackgroundTransparency = 0.03, BorderSizePixel = 0, Visible = false, Interactable = false, ZIndex = 40, Parent = window })
	corner(ui.tip, 6)
	stroke(ui.tip, C.tipStroke)
	pad(ui.tip, 12, 14)
	listLayout(ui.tip, 6)

	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	bindNavigation()
	gui.Parent = player:WaitForChild("PlayerGui")
	layout()
end

-- 열기·닫기 -----------------------------------------------------------------

function StatTreeController.close()
	if not isOpen then
		return
	end
	isOpen = false
	hideTip()
	WindowFocus.closed(WINDOW_NAME)
	gui.Enabled = false
end

function StatTreeController.open()
	if isOpen then
		return
	end
	if not gui then
		build()
	end
	isOpen = true
	WindowFocus.opened(WINDOW_NAME, StatTreeController.close)
	gui.Enabled = true
	layout()
	render()
	-- 열기 연출: 패널이 짙어지고 거미줄이 살짝 커지며 자리 잡는다
	local target = webScale.Scale
	webScale.Scale = target * 0.94
	window.BackgroundTransparency = 0.5
	TweenService:Create(webScale, TweenInfo.new(0.25, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Scale = target }):Play()
	TweenService:Create(window, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 0.06 }):Play()
	task.spawn(function()
		request("get")
		render()
	end)
end

function StatTreeController.toggle()
	if isOpen then
		StatTreeController.close()
	else
		StatTreeController.open()
	end
end

function StatTreeController.init()
	HudMenu.bind("stats", StatTreeController.toggle)
	-- 레벨이 오르면 남은 포인트를 바로 다시 계산 (서버도 StatTreeUpdate 를 보냄)
	player:GetAttributeChangedSignal("Level"):Connect(function()
		local level = player:GetAttribute("Level")
		if type(level) == "number" then
			data.level = level
			data.available = Config.budget(level) - Config.spent(data.alloc)
			render()
		end
	end)
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("Remotes")
		local update = remotes:WaitForChild("StatTreeUpdate", 30)
		if update then
			update.OnClientEvent:Connect(function(view)
				if type(view) == "table" then
					data = view
					render()
				end
			end)
		end
		for _ = 1, 10 do
			if request("get") then
				break
			end
			task.wait(2)
		end
		render()
	end)
end

return StatTreeController
