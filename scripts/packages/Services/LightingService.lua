--!nonstrict
-- 조명 프리셋 적용 서비스.
-- 게임 시작 시 LightingConfig.RuntimePreset을 적용한다.
-- 스튜디오 명령줄(Command Bar)에서 직접 바꿀 수도 있다:
--   require(game.ServerScriptService.Services.LightingService).toggle()
--   require(game.ServerScriptService.Services.LightingService).apply("dev")

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BossEventConfig = require(ReplicatedStorage.Shared.Config.BossEventConfig)
local Config = require(ReplicatedStorage.Shared.Config.LightingConfig)
local PlaceConfig = require(ReplicatedStorage.Shared.Config.PlaceConfig)

local BOSS_CLOCK = 21 -- 낮에 보스가 나오면 옮겨 갈 밤 시각
local BOSS_JUMP_BEFORE_CUT = 0.3 -- 등장 연출의 CUT(암전 끝) 이만큼 전에 시각을 옮김 (화면이 암전된 0.35초 사이 → 해가 튀는 것이 안 보임). 상가 1.3초, 공장 0.9초
local BOSS_RETURN = 5 -- 보스를 잡은 뒤 하루(24시간)를 이 초에 도는 빠르기로 아침까지 흘러감

local LightingService = {}

-- 이 플레이스의 조정 배율(Config.PlaceScale)과 고정값(Config.PlaceOverride). 없으면 nil
local placeScale = nil
local placeOverride = nil
for key, id in PlaceConfig do
	if id == game.PlaceId then
		placeScale = Config.PlaceScale and Config.PlaceScale[key]
		placeOverride = Config.PlaceOverride and Config.PlaceOverride[key]
		break
	end
end

-- 고정값이 있으면 그 값, 아니면 숫자 값에 배율을 곱한다
local function scaledValue(target, prop, value)
	local fixed = placeOverride and placeOverride[target] and placeOverride[target][prop]
	if fixed ~= nil then
		return fixed
	end
	return Config.placeValue(target, prop, value)
end

-- 키 이름 → 대상 인스턴스 (Lighting, Lighting 안 이펙트, Terrain 안 Clouds)
local function findTarget(name)
	if name == "Lighting" then
		return Lighting
	end
	return Lighting:FindFirstChild(name) or workspace.Terrain:FindFirstChild(name)
end

function LightingService.apply(name: string)
	local preset = Config.Presets[name]
	if not preset then
		warn(("[LightingService] 없는 프리셋: %s"):format(tostring(name)))
		return
	end

	for target, props in preset do
		local inst = findTarget(target)
		if not inst then
			warn(("[LightingService] Lighting/Terrain 안에 %s 이(가) 없음"):format(target))
			continue
		end
		for prop, value in props do
			local ok, err = pcall(function()
				inst[prop] = if name == "dev" then value else scaledValue(target, prop, value) -- dev는 작업용 그대로
			end)
			if not ok then
				warn(("[LightingService] %s.%s 설정 실패: %s"):format(target, prop, err))
			end
		end
	end

	-- 프리셋에 없는 고정값 속성도 적용 (dev 프리셋은 작업용이라 제외)
	if placeOverride and name ~= "dev" then
		for target, props in placeOverride do
			local inst = findTarget(target)
			if inst then
				for prop, value in props do
					pcall(function()
						inst[prop] = value
					end)
				end
			end
		end
	end

	Lighting:SetAttribute("LightingPreset", name)
	print(("[LightingService] 조명 프리셋 적용: %s"):format(name))
end

-- dev <-> test 전환
function LightingService.toggle()
	LightingService.apply(if Lighting:GetAttribute("LightingPreset") == "dev" then "test" else "dev")
end

-- 시각 t가 아침 구간(DayStart ~ NightStart)이면 true (자정을 넘는 설정도 처리)
local function isDay(cfg, t)
	local s, e = cfg.DayStart or 6, cfg.NightStart or 18
	if s <= e then
		return t >= s and t < e
	end
	return t >= s or t < e
end

-- 낮/밤 주기: 서버는 ClockTime을 돌리고 Lighting 속성 DayPhase("Day"/"Night")만 정한다 (둘 다 자동 복제).
-- 아침/밤 조명 값은 클라이언트 LightingController가 DayPhase가 바뀔 때 Tween으로 한 번에 부드럽게 바꾼다.
-- (서버가 값을 조금씩 바꾸면 복제 간격 때문에 끊겨 보인다)
local function runDayNight()
	local cfg = Config.DayNight
	if not (cfg and cfg.Enabled and cfg.CycleMinutes > 0) then
		return
	end
	local hoursPerSecond = 24 / (cfg.CycleMinutes * 60)
	-- 보스는 늘 밤에 나옴 (2026-12-26 사용자): 보스 이벤트가 시작되면 밤, 보스를 잡으면 아침(게임 시작 시각)으로 가서 다시 흐름.
	--   이미 밤이면 그대로 흐르다 동트기 직전에 머문다
	local morning = Lighting.ClockTime -- 프리셋의 시작 시각
	local held = false -- 보스가 나와 있거나, 잡은 뒤 아침으로 가는 중
	local function bossOut(): boolean
		return workspace:GetAttribute(BossEventConfig.ATTR.STATE) ~= nil
	end
	-- 해·달 자리가 튀는 순간이 등장 연출의 암전 뒤에 숨게
	local function hiddenNow(): boolean
		local start = workspace:GetAttribute(BossEventConfig.ATTR.START)
		local cut = BossEventConfig.profileFor(workspace:GetAttribute(BossEventConfig.ATTR.ID)).T.CUT -- 보스마다 다름
		return type(start) ~= "number" or workspace:GetServerTimeNow() >= start + cut - BOSS_JUMP_BEFORE_CUT
	end
	local function updatePhase()
		Lighting:SetAttribute("DayPhase", if not bossOut() and isDay(cfg, Lighting.ClockTime) then "Day" else "Night")
	end
	updatePhase()

	task.spawn(function()
		local last = os.clock()
		while true do
			if held and not bossOut() then
				task.wait() -- 돌아오는 동안은 해가 부드럽게 움직이게 촘촘히
			else
				task.wait(cfg.UpdateInterval)
			end
			local now = os.clock()
			local dt = now - last
			last = now
			if Lighting:GetAttribute("LightingPreset") ~= "dev" then
				local step = if Lighting:GetAttribute("DayNightPaused") then 0 else dt * hoursPerSecond -- 개발 명령 /time ... stop 으로 멈춘 동안은 시간이 흐르지 않음
				local shown = Lighting.ClockTime
				if bossOut() then
					held = true
					if not isDay(cfg, shown) then
						if not isDay(cfg, (shown + 0.5) % 24) then
							Lighting.ClockTime = (shown + step) % 24
						end
					elseif hiddenNow() then
						Lighting.ClockTime = BOSS_CLOCK
					end
				elseif held then
					-- 보스를 잡음: 밤에서 아침까지 몇 초 만에 앞으로 흘러감
					local gap = (morning - shown) % 24
					local move = dt * 24 / BOSS_RETURN
					if gap <= move then
						Lighting.ClockTime = morning
						held = false
					else
						Lighting.ClockTime = (shown + move) % 24
					end
				else
					Lighting.ClockTime = (shown + step) % 24
				end
			end
			updatePhase() -- 값이 같으면 복제·이벤트가 일어나지 않는다 (/time으로 옮겨도 여기서 반영)
		end
	end)
end

function LightingService.init()
	if game.PlaceId == PlaceConfig.DUNGEON then
		return -- 갓운드는 자체 조명을 쓴다 (마을·다른 레이드 맵은 같은 조명)
	end
	LightingService.apply(Config.RuntimePreset)
	runDayNight()
end

return LightingService
