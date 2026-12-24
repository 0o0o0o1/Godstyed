--!nonstrict
-- 글자 크기 고정 컨트롤러: 로블록스 설정의 "텍스트 크기"(GuiService.PreferredTextSize)가 게임 UI 를 키우지 못하게 막는다.
-- 그 설정은 게임에서 끌 수 없다(읽기 전용, 켜고 끄는 속성 없음). 켜면 글자마다 화면 픽셀로 똑같이 더해진다
--   (2026-12-24 잰 값: 한 칸 +4, 최대 +14. 작은 글자일수록 크게 변해 칸을 넘치고 겹침).
-- 막는 방법: 글자마다 UITextSizeConstraint 를 달아 최대 크기를 "원래 나와야 할 크기"로 묶는다.
--   원래 크기 = 내림(TextSize × 자기와 조상 UIScale 곱). 제약의 MaxTextSize 는 UIScale 을 무시하는 화면 픽셀이라 직접 곱한다.
-- 설정이 기본(Medium)이면 아무것도 안 한다 (제약도 연결도 없음). 플레이 중에 설정을 바꾸면 바로 켜지고 꺼진다.
-- TextScaled 글자는 원래 이 설정을 안 받으므로 건드리지 않는다. 이미 다른 UITextSizeConstraint 가 달린 글자도 그대로 둔다.
-- 주의: RichText 의 <font size="..."> 로 TextSize 보다 크게 쓴 글자는 설정을 켠 사람에게 TextSize 까지 줄어 보인다 (지금은 쓰는 곳 없음).
-- 로블록스 자체 메뉴·채팅(CoreGui)은 게임이 못 건드리니 그대로 커진다.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")

local LOCK_NAME = "TextSizeLock"
local TEXT_CLASSES = { TextLabel = true, TextButton = true, TextBox = true }
local EPSILON = 0.001 -- UIScale.Scale 은 32비트라 10 × 0.7 이 6.9999 로 나오는 것 막기
local SCAN_CHUNK = 4000

local TextSizeLockController = {}

local started = false
local active = false
local generation = 0 -- 껐다 켜면 올라감: 나눠 훑던 옛 작업을 멈춘다
local rootConnections: { RBXScriptConnection } = {}
local labels = {} -- [글자] = { cap = 제약 또는 nil, connections = {...} }
local scales = {} -- [UIScale] = { parent = 달린 곳, connection = ... }

local dirtyLabels = {} -- 다시 계산할 글자
local dirtyRoots = {} -- 이 아래 글자를 모두 다시 계산 (UIScale 이 바뀐 곳)
local flushQueued = false

---------------------------------------------------------------- 계산

-- node 에 걸리는 UIScale 곱 (자기 것부터 ScreenGui·BillboardGui·SurfaceGui 까지). cache 는 한 번 계산하는 동안만 쓴다
local function scaleAt(node: Instance?, cache): number
	if not node or node == workspace or node:IsA("BasePlayerGui") then
		return 1
	end
	local known = cache[node]
	if known then
		return known
	end
	local own = node:FindFirstChildOfClass("UIScale")
	local value = if own then own.Scale else 1
	if not node:IsA("LayerCollector") then
		value *= scaleAt(node.Parent, cache)
	end
	cache[node] = value
	return value
end

local function hasOtherConstraint(label: Instance, cap: Instance?): boolean
	for _, child in label:GetChildren() do
		if child ~= cap and child:IsA("UITextSizeConstraint") then
			return true
		end
	end
	return false
end

local function update(label, entry, cache)
	local cap = entry.cap
	if label.TextScaled or hasOtherConstraint(label, cap) then
		if cap then
			entry.cap = nil
			cap:Destroy()
		end
		return
	end
	local size = math.max(1, math.floor(label.TextSize * scaleAt(label, cache) + EPSILON))
	if cap and cap.Parent == label then
		if cap.MaxTextSize ~= size then
			cap.MaxTextSize = size
		end
		return
	end
	cap = Instance.new("UITextSizeConstraint")
	cap.Name = LOCK_NAME
	cap.Archivable = false -- 글자를 Clone 할 때 옛 크기가 따라가지 않게
	cap.MaxTextSize = size
	cap.Parent = label
	entry.cap = cap
end

local function flush()
	flushQueued = false
	local roots, singles = dirtyRoots, dirtyLabels
	dirtyRoots, dirtyLabels = {}, {}
	if not active then
		return
	end
	for root in roots do
		if labels[root] then
			singles[root] = true
		end
		for _, inst in root:GetDescendants() do
			if labels[inst] then
				singles[inst] = true
			end
		end
	end
	local cache = {}
	for label in singles do
		local entry = labels[label]
		if entry then
			update(label, entry, cache)
		end
	end
end

-- 같은 순간에 여러 번 바뀌어도 한 번만 계산한다 (화면에 그려지기 전에 돈다)
local function queueFlush()
	if not flushQueued then
		flushQueued = true
		task.defer(flush)
	end
end

local function markLabel(label)
	dirtyLabels[label] = true
	queueFlush()
end

local function markRoot(root)
	if root then
		dirtyRoots[root] = true
		queueFlush()
	end
end

---------------------------------------------------------------- 지켜보기

local function watchLabel(label)
	if labels[label] then
		return
	end
	local function changed()
		markLabel(label)
	end
	labels[label] = {
		cap = nil,
		connections = {
			label:GetPropertyChangedSignal("TextSize"):Connect(changed),
			label:GetPropertyChangedSignal("TextScaled"):Connect(changed),
			label.AncestryChanged:Connect(changed), -- 다른 UIScale 밑으로 옮겨질 때
		},
	}
	markLabel(label)
end

local function unwatchLabel(label)
	local entry = labels[label]
	if not entry then
		return
	end
	labels[label] = nil
	dirtyLabels[label] = nil
	for _, connection in entry.connections do
		connection:Disconnect()
	end
	if entry.cap then
		entry.cap:Destroy()
	end
end

local function watchScale(scale)
	if scales[scale] then
		return
	end
	local parent = scale.Parent
	scales[scale] = {
		parent = parent,
		connection = scale:GetPropertyChangedSignal("Scale"):Connect(function()
			markRoot(scale.Parent)
		end),
	}
	markRoot(parent)
end

local function unwatchScale(scale)
	local entry = scales[scale]
	if not entry then
		return
	end
	scales[scale] = nil
	entry.connection:Disconnect()
	markRoot(entry.parent)
end

local function onAdded(inst: Instance)
	local class = inst.ClassName
	if TEXT_CLASSES[class] then
		watchLabel(inst)
	elseif class == "UIScale" then
		watchScale(inst)
	elseif class == "UITextSizeConstraint" and inst.Name ~= LOCK_NAME and labels[inst.Parent] then
		markLabel(inst.Parent)
	end
end

local function onRemoving(inst: Instance)
	if labels[inst] then
		unwatchLabel(inst)
	elseif scales[inst] then
		unwatchScale(inst)
	end
end

-- 큰 맵에서도 멈추지 않게 나눠서 훑는다
local function scan(root: Instance, myGeneration: number)
	for i, inst in root:GetDescendants() do
		if inst:IsDescendantOf(root) then
			onAdded(inst)
		end
		if i % SCAN_CHUNK == 0 then
			task.wait()
			if generation ~= myGeneration then
				return
			end
		end
	end
end

---------------------------------------------------------------- 켜고 끄기

local function turnOn()
	active = true
	generation += 1
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, root in { playerGui, workspace } do
		table.insert(rootConnections, root.DescendantAdded:Connect(onAdded))
		table.insert(rootConnections, root.DescendantRemoving:Connect(onRemoving))
		task.spawn(scan, root, generation)
	end
end

local function turnOff()
	active = false
	generation += 1
	for _, connection in rootConnections do
		connection:Disconnect()
	end
	table.clear(rootConnections)
	for label in table.clone(labels) do
		unwatchLabel(label)
	end
	for scale, entry in scales do
		entry.connection:Disconnect()
	end
	table.clear(scales)
	table.clear(dirtyLabels)
	table.clear(dirtyRoots)
end

local function refresh()
	local wanted = GuiService.PreferredTextSize ~= Enum.PreferredTextSize.Medium
	if wanted == active then
		return
	end
	if wanted then
		turnOn()
	else
		turnOff()
	end
end

function TextSizeLockController.init()
	if started then
		return
	end
	started = true
	GuiService:GetPropertyChangedSignal("PreferredTextSize"):Connect(refresh)
	refresh()
end

return TextSizeLockController
