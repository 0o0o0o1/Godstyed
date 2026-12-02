--!nonstrict
-- 게임 시계 (2026-12-02): 보스 등장 연출 같은 "게임 전체 일시정지" 동안 흐르지 않는 시간.
-- 서버가 GameClock.pause(이유) / resume(이유) 를 부르고, 상태는 Workspace 속성으로 클라이언트에 간다:
--   GamePausedAt    멈춘 순간의 서버 시각 (workspace:GetServerTimeNow). 없으면 흐르는 중
--   GamePausedTotal 지금까지 멈춘 시간 합 (초, 서버 시각 기준)
-- 쓰는 법: 전투에 영향을 주는 모듈 맨 위에서 아래 대체물로 전역 이름을 가린다 (본문은 그대로).
--   local GameClock = require(ReplicatedStorage.Shared.Util.GameClock)
--   local os, task = GameClock.os, GameClock.task
--   local RunService = GameClock.RunService   (game:GetService("RunService") 대신)
--   local TweenService = GameClock.TweenService
--   os.clock()      일시정지 중 멈추는 시계 (나머지 os.* 는 그대로)
--   task.wait/delay 게임 시간 기준 (멈춘 동안은 안 줌, 끝나면 남은 만큼만). delay 는 진짜 스레드를 돌려줘 task.cancel 그대로
--   task.spawn/defer/cancel 은 그대로
--   RunService.Heartbeat/RenderStepped/Stepped... :Connect 콜백은 멈춘 동안 불리지 않음. BindToRenderStep 도
--   TweenService:Create 로 만든 Tween 은 멈출 때 Pause, 끝나면 Play (이어서)
--   Debris:AddItem(x, t) 는 게임 시간 t초 뒤에 지움
--   GameClock.serverNow()  workspace:GetServerTimeNow() 에서 멈춘 시간을 뺀 값. 서버·클라이언트가 같은 기준
--                          (속성으로 주고받는 시각은 양쪽 모두 이것으로: 레이드 남은 시간, 탈출 등)
-- 주의: 가린 모듈의 os.clock 값을 안 가린 모듈과 주고받으면 멈춘 시간만큼 어긋난다 → 같이 쓰는 모듈은 함께 가린다.
-- 연출 자체(BossEvent·BossEventController)·UI·음악은 가리지 않는다 (진짜 시간).
-- 세상을 멈추는 일(적·캐릭터 고정, 애니메이션·파티클·소리 멈춤)은 Services.GamePause · Controllers.GamePauseController.

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local ATTR_AT = "GamePausedAt"
local ATTR_TOTAL = "GamePausedTotal"
local IS_SERVER = RunService:IsServer()

local GameClock = {}
GameClock.ATTR_AT = ATTR_AT
GameClock.ATTR_TOTAL = ATTR_TOTAL

local paused = false
local pausedAtClock = 0 -- 멈춘 순간의 os.clock (이 기계)
local pausedTotal = 0 -- 지금까지 멈춘 시간 합 (이 기계 os.clock 기준)
local reasons: { [string]: boolean } = {}
local pausedEvent = Instance.new("BindableEvent")
local resumedEvent = Instance.new("BindableEvent")
GameClock.Paused = pausedEvent.Event -- ()
GameClock.Resumed = resumedEvent.Event -- (멈춘 시간)

---------------------------------------------------------------- 시계

function GameClock.isPaused(): boolean
	return paused
end

function GameClock.now(): number
	if paused then
		return pausedAtClock - pausedTotal
	end
	return os.clock() - pausedTotal
end

function GameClock.serverNow(): number
	local at = workspace:GetAttribute(ATTR_AT)
	local total = workspace:GetAttribute(ATTR_TOTAL) or 0
	return (if type(at) == "number" then at else workspace:GetServerTimeNow()) - total
end

-- 멈췄 있으면 풀릴 때까지 기다린다
local function waitWhilePaused()
	while paused do
		resumedEvent.Event:Wait()
	end
end
GameClock.waitWhilePaused = waitWhilePaused

-- 게임 시간으로 t초 기다린다 (인수가 없거나 0이면 한 프레임). 게임 시간으로 지난 시간을 돌려준다
function GameClock.wait(t: number?): number
	local start = GameClock.now()
	t = tonumber(t) or 0
	if t <= 0 then
		waitWhilePaused()
		task.wait()
		waitWhilePaused()
		return GameClock.now() - start
	end
	local target = start + t
	while true do
		if paused then
			waitWhilePaused()
		else
			local left = target - GameClock.now()
			if left <= 0.001 then
				break
			end
			task.wait(left)
		end
	end
	return GameClock.now() - start
end

-- 게임 시간으로 t초 뒤에 fn(...) (fn 은 함수나 스레드). 진짜 스레드를 돌려줘 task.cancel 로 취소할 수 있다
function GameClock.delay(t: number?, fn: any, ...): thread
	local args = table.pack(...)
	local d = math.max(tonumber(t) or 0, 0)
	local target = GameClock.now() + d
	return task.delay(d, function()
		while true do
			if paused then
				waitWhilePaused()
			else
				local left = target - GameClock.now()
				if left <= 0.001 then
					break
				end
				task.wait(left)
			end
		end
		if type(fn) == "thread" then
			task.spawn(fn, table.unpack(args, 1, args.n))
		else
			fn(table.unpack(args, 1, args.n))
		end
	end)
end

-- 전역 이름을 가릴 대체물
GameClock.task = setmetatable({ wait = GameClock.wait, delay = GameClock.delay }, { __index = task })
GameClock.os = setmetatable({ clock = GameClock.now }, { __index = os })

---------------------------------------------------------------- RunService 대체 (멈춘 동안 콜백을 부르지 않음)

local SIGNALS = {
	Heartbeat = true,
	RenderStepped = true,
	Stepped = true,
	PreSimulation = true,
	PostSimulation = true,
	PreRender = true,
	PreAnimation = true,
}

local function wrapSignal(signal: RBXScriptSignal)
	local w = {}
	function w:Connect(callback)
		return signal:Connect(function(...)
			if not paused then
				callback(...)
			end
		end)
	end
	function w:Once(callback)
		local conn
		conn = signal:Connect(function(...)
			if not paused then
				conn:Disconnect()
				callback(...)
			end
		end)
		return conn
	end
	function w:Wait()
		while true do
			local r = table.pack(signal:Wait())
			if not paused then
				return table.unpack(r, 1, r.n)
			end
		end
	end
	return w
end

local wrapped = {}
GameClock.RunService = setmetatable({}, {
	__index = function(_, key)
		if SIGNALS[key] then
			local w = wrapped[key]
			if not w then
				w = wrapSignal((RunService :: any)[key])
				wrapped[key] = w
			end
			return w
		end
		if key == "BindToRenderStep" then
			return function(_, name, priority, fn)
				RunService:BindToRenderStep(name, priority, function(...)
					if not paused then
						fn(...)
					end
				end)
			end
		end
		local v = (RunService :: any)[key]
		if type(v) == "function" then
			return function(_, ...)
				return v(RunService, ...)
			end
		end
		return v
	end,
})

---------------------------------------------------------------- TweenService 대체 (만든 Tween 을 멈추고 이어서 틀기)

local tweens: { [Tween]: boolean } = {}
local held: { Tween } = {}

GameClock.TweenService = setmetatable({
	Create = function(_, instance, info, goals)
		local tw = TweenService:Create(instance, info, goals)
		tweens[tw] = true
		tw.Completed:Once(function()
			tweens[tw] = nil
		end)
		return tw
	end,
}, {
	__index = function(_, key)
		local v = (TweenService :: any)[key]
		if type(v) == "function" then
			return function(_, ...)
				return v(TweenService, ...)
			end
		end
		return v
	end,
})

local function holdTweens()
	for tw in tweens do
		local state = tw.PlaybackState
		if state == Enum.PlaybackState.Playing or state == Enum.PlaybackState.Delayed then
			tw:Pause()
			table.insert(held, tw)
		elseif state == Enum.PlaybackState.Completed or state == Enum.PlaybackState.Cancelled then
			tweens[tw] = nil
		end
	end
end

local function releaseTweens()
	local list = held
	held = {}
	for _, tw in list do
		if tw.PlaybackState == Enum.PlaybackState.Paused then
			tw:Play()
		end
	end
end

---------------------------------------------------------------- Debris 대체

GameClock.Debris = {
	AddItem = function(_, item: Instance, lifetime: number?)
		GameClock.delay(if lifetime == nil then 10 else lifetime, function()
			item:Destroy()
		end)
	end,
}

---------------------------------------------------------------- 멈춤 / 풀림

local function localPause()
	if paused then
		return
	end
	pausedAtClock = os.clock()
	paused = true
	holdTweens()
	pausedEvent:Fire()
end

local function localResume()
	if not paused then
		return
	end
	local duration = os.clock() - pausedAtClock
	pausedTotal += duration
	paused = false
	releaseTweens()
	resumedEvent:Fire(duration)
end

-- 서버 전용. 이유별로 걸고 푼다 (모든 이유가 풀려야 흐름)
function GameClock.pause(reason: string)
	assert(IS_SERVER, "GameClock.pause 는 서버에서만")
	reasons[reason] = true
	if not paused then
		workspace:SetAttribute(ATTR_AT, workspace:GetServerTimeNow())
		localPause()
	end
end

function GameClock.resume(reason: string)
	assert(IS_SERVER, "GameClock.resume 은 서버에서만")
	reasons[reason] = nil
	if paused and next(reasons) == nil then
		local at = workspace:GetAttribute(ATTR_AT)
		local total = workspace:GetAttribute(ATTR_TOTAL) or 0
		if type(at) == "number" then
			workspace:SetAttribute(ATTR_TOTAL, total + math.max(0, workspace:GetServerTimeNow() - at))
		end
		workspace:SetAttribute(ATTR_AT, nil)
		localResume()
	end
end

if IS_SERVER then
	-- 서버가 다시 시작했는데 속성이 남아 있을 일은 없지만(새 서버 = 새 workspace), Studio 에서 모듈을 다시 불렀을 때를 대비
	if workspace:GetAttribute(ATTR_AT) ~= nil then
		workspace:SetAttribute(ATTR_AT, nil)
	end
else
	local function sync()
		if workspace:GetAttribute(ATTR_AT) ~= nil then
			localPause()
		else
			localResume()
		end
	end
	workspace:GetAttributeChangedSignal(ATTR_AT):Connect(sync)
	sync()
end

return GameClock
