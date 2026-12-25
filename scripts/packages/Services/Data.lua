--!nonstrict
-- 데이터 저장 서비스: 접속 시 불러오기, 주기 자동 저장, 퇴장/서버 종료 시 저장을 담당한다.
-- DataStore 접근(재시도, 세션 잠금)은 SessionStore, 저장 형식과 버전 변환은 Schema에 있다.
--
-- 다른 서비스는 자기 데이터를 '섹션'으로 등록해서 사용한다:
--   Data.registerSection("inventory", function(player) return 저장할테이블 end) -- nil을 돌려주면 이전 값 유지
--   local ready, saved = Data.waitForSection(player, "inventory") -- saved가 nil이면 처음 접속
--   Data.onRelease(function(player) ... end) -- 마지막 저장이 끝난 뒤 메모리 정리용
--
-- 캐릭터 슬롯: 접속할 때 계정 기록(Account)의 activeSlot을 읽어 그 슬롯을 불러온다.
-- activeSlot을 고르는 화면은 아직 없어서 모두 1번 슬롯(기존 저장 키)을 쓴다. 퇴장 저장 뒤에는 계정 기록의 그 슬롯 요약(레벨·플레이 시간)을 고친다.
-- 계정 단위 값 (슬롯과 상관없이 따라다니는 것, 예: 악명 2026-12-06):
--   Data.waitForAccount(player) -> (준비됨, 계정 기록 테이블)   접속할 때 읽은 계정 기록 (읽기만)
--   Data.setAccountValue(player, "infamy", 값, 지금저장?)       자동 저장·퇴장 때 계정 기록에 쓴다. 지금저장이면 바로

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Config = require(script.DataConfig)
local Schema = require(script.Schema)
local SessionStore = require(script.SessionStore)
local Account = require(script.Account)

-- 불러오기 실패 시 킥 메시지
local KICK_MESSAGES = {
	locked = "Your data is being saved on another server. Please rejoin in a moment.",
	newer = "The game has been updated. Please rejoin.",
	error = "Failed to load your data. Please rejoin in a moment.",
	noAccess = "Cannot access the data store.",
}

-- profile = { data, slot, saving(저장 중), releasing(퇴장 처리 중), lost(다른 서버가 잠금을 가져감), offline(저장 안 함), tick(플레이 시간 잰 기준),
--   account(접속 때 읽은 계정 기록), accountKeys(이 서버가 고친 계정 값 이름 집합), accountDirty(아직 안 쓴 계정 값 있음),
--   wiped(Data.wipe로 초기화함: 그 뒤로는 서비스 상태를 모으지 않고 빈 데이터만 저장) }
local profiles = {} -- [Player] = profile
local loadState = {} -- [Player] = "loading" | "ready" | "failed"
local sectionSavers = {} -- [섹션 이름] = function(player) -> table?
local releaseCallbacks = {}

local Data = {}

-- 각 서비스의 현재 상태를 모아 profile.data에 담는다
local function collect(player, profile)
	if profile.wiped then
		return -- 초기화한 뒤: 메모리에 남은 예전 상태로 덮어쓰지 않는다
	end
	local now = os.clock()
	profile.data.meta.playtime = (tonumber(profile.data.meta.playtime) or 0) + (now - profile.tick)
	profile.tick = now
	for name, saver in sectionSavers do
		local ok, value = pcall(saver, player)
		if not ok then
			warn(("[Data] %s 섹션 수집 실패: %s"):format(name, tostring(value)))
		elseif value ~= nil then
			profile.data.sections[name] = value
		end
	end
end

local function write(player, profile, release)
	if profile.offline then
		return true
	end
	if profile.lost then
		return false
	end
	local meta = profile.data.meta
	meta.lastSaved = os.time()
	meta.saveCount += 1
	local status, err = SessionStore.save(player.UserId, profile.slot, profile.data, release)
	if status == "lost" then
		warn(("[Data] %s: 다른 서버가 데이터를 가져가서 저장을 중단합니다."):format(player.Name))
		profile.lost = true
		if player.Parent then
			player:Kick("Your account's data was opened on another server. Please rejoin.")
		end
	elseif status ~= "ok" then
		warn(("[Data] %s 저장 실패: %s"):format(player.Name, tostring(err)))
	end
	return status == "ok"
end

-- 진행 중인 저장이 끝나기를 기다렸다가 저장한다 (저장이 겹치면 순서가 꼬일 수 있어서)
local function saveProfile(player, profile, release)
	while profile.saving do
		task.wait()
	end
	profile.saving = true
	local ok = write(player, profile, release)
	profile.saving = false
	return ok
end

-- 이 서버가 고친 계정 값(setAccountValue)을 계정 기록에 덮는다
local function applyAccountValues(profile, account)
	for name in profile.accountKeys do
		account[name] = profile.account[name]
	end
	profile.accountDirty = false
end

-- 퇴장 저장 뒤 메인 메뉴에 보일 슬롯 요약을 고친다 (실패해도 데이터는 안전하다. 요약만 예전 값)
local function writeSummary(player, profile)
	local key = tostring(profile.slot)
	local status, err = SessionStore.updateAccount(player.UserId, function(old)
		local account = Account.normalize(old)
		account.slots[key] = Account.summarize(profile.data, account.slots[key])
		applyAccountValues(profile, account)
		return account
	end)
	if status ~= "ok" then
		warn(("[Data] %s 슬롯 요약 저장 실패: %s"):format(player.Name, tostring(err)))
	end
end

-- 계정 값만 쓴다 (자동 저장, setAccountValue의 지금저장). 슬롯 요약은 건드리지 않는다
local function writeAccountValues(player, profile)
	if profile.offline or profile.lost or not profile.accountDirty then
		return
	end
	local status, err = SessionStore.updateAccount(player.UserId, function(old)
		local account = Account.normalize(old)
		applyAccountValues(profile, account)
		return account
	end)
	if status ~= "ok" then
		profile.accountDirty = true -- 다음 자동 저장·퇴장 때 다시
		warn(("[Data] %s 계정 값 저장 실패: %s"):format(player.Name, tostring(err)))
	end
end

local function runReleaseCallbacks(player)
	for _, callback in releaseCallbacks do
		task.spawn(callback, player)
	end
end

-- 마지막으로 저장하고 잠금을 푼 뒤 메모리에서 정리한다
local function releaseProfile(player)
	local profile = profiles[player]
	if not profile then
		return
	end
	if profile.releasing then
		-- 이미 다른 곳(퇴장/서버 종료)에서 처리 중이면 끝날 때까지 기다린다
		while profiles[player] == profile do
			task.wait()
		end
		return
	end
	profile.releasing = true
	if not profile.lost then
		-- 캐릭터 등이 사라지기 전에 먼저 상태를 모아 둔다
		collect(player, profile)
		if saveProfile(player, profile, true) and not profile.offline then
			writeSummary(player, profile)
		end
	end
	profiles[player] = nil
	loadState[player] = nil
	runReleaseCallbacks(player)
end

local function onPlayerAdded(player)
	if loadState[player] then
		return
	end
	loadState[player] = "loading"

	-- 메인 메뉴에서 고른 슬롯 (기록이 없으면 1번)
	local slot = 1
	local account = Account.normalize(nil)
	local status, result = SessionStore.readAccount(player.UserId)
	if status == "ok" then
		account = Account.normalize(result)
		slot = Account.activeSlot(account)
		status, result = SessionStore.load(player.UserId, slot)
	end
	if status == "ok" then
		profiles[player] = { data = result, slot = slot, tick = os.clock(), saving = false, releasing = false, lost = false, offline = false, account = account, accountKeys = {}, accountDirty = false }
		player:SetAttribute("SaveSlot", slot)
		if not player.Parent then
			-- 불러오는 동안 나갔으면 잡아 둔 잠금을 바로 푼다
			releaseProfile(player)
			return
		end
		loadState[player] = "ready"
		print(("[Data] %s 데이터 불러옴 (슬롯 %d, 저장 %d회)"):format(player.Name, slot, result.meta.saveCount))
	elseif status == "noAccess" and RunService:IsStudio() then
		warn(
			"[Data] 스튜디오의 API 접근이 꺼져 있어 저장 없이 진행합니다. "
				.. "(홈 > 게임 설정 > 보안 > 'Studio의 API 서비스 접근 활성화')"
		)
		profiles[player] = { data = Schema.template(), slot = slot, tick = os.clock(), saving = false, releasing = false, lost = false, offline = true, account = account, accountKeys = {}, accountDirty = false }
		loadState[player] = "ready"
	else
		loadState[player] = "failed"
		warn(("[Data] %s 불러오기 실패: %s %s"):format(player.Name, tostring(status), tostring(result)))
		if player.Parent then
			player:Kick(KICK_MESSAGES[status] or KICK_MESSAGES.error)
		else
			loadState[player] = nil
			runReleaseCallbacks(player)
		end
	end
end

local function onPlayerRemoving(player)
	local state = loadState[player]
	if state == "ready" then
		releaseProfile(player)
	elseif state == "failed" then
		loadState[player] = nil
		runReleaseCallbacks(player)
	end
	-- "loading"이면 불러오기가 끝난 뒤 onPlayerAdded에서 정리한다
end

local function startAutosave()
	task.spawn(function()
		while true do
			task.wait(Config.AUTOSAVE_INTERVAL)
			for player, profile in profiles do
				if not profile.releasing and not profile.lost and not profile.saving and not profile.offline then
					task.spawn(function()
						collect(player, profile)
						saveProfile(player, profile, false)
						writeAccountValues(player, profile)
					end)
				end
			end
		end
	end)
end

-- 다른 서비스가 사용하는 공개 함수 ----------------------------------------------

-- 섹션 등록. saver는 저장할 테이블을 돌려준다 (배열은 빈칸 없이, 키는 문자열 또는 연속 숫자만).
function Data.registerSection(name: string, saver)
	assert(sectionSavers[name] == nil, "이미 등록된 섹션: " .. name)
	sectionSavers[name] = saver
end

-- 데이터가 준비될 때까지 기다렸다가 저장된 섹션을 돌려준다.
-- 반환: (준비됨, 저장된 값). 준비됨이 false면 불러오기 실패/퇴장이므로 상태를 만들지 않는다.
function Data.waitForSection(player: Player, name: string)
	local deadline = os.clock() + Config.LOAD_TIMEOUT
	while player.Parent and os.clock() < deadline do
		local state = loadState[player]
		if state == "ready" or state == "failed" then
			break
		end
		task.wait(0.1)
	end
	local profile = profiles[player]
	if loadState[player] ~= "ready" or not profile or not player.Parent then
		return false, nil
	end
	return true, profile.data.sections[name]
end

-- 접속할 때 읽은 계정 기록 (Account 형식). 준비됨이 false면 불러오기 실패/퇴장. 돌려받은 테이블은 읽기만 한다
function Data.waitForAccount(player: Player)
	local ready = Data.waitForSection(player, "__account")
	local profile = profiles[player]
	if not ready or not profile then
		return false, nil
	end
	return true, profile.account
end

-- 계정 단위 값 고치기. 자동 저장·퇴장 때 계정 기록에 쓴다. saveNow면 바로 쓴다 (기다리지 않음)
function Data.setAccountValue(player: Player, name: string, value: any, saveNow: boolean?)
	local profile = profiles[player]
	if not profile or profile.releasing or profile.lost then
		return
	end
	profile.account[name] = value
	profile.accountKeys[name] = true
	profile.accountDirty = true
	if saveNow then
		task.spawn(writeAccountValues, player, profile)
	end
end

-- 로벅스 결제 기록을 계정 기록의 purchases에 덧붙인다 (tools/db-viewer의 로벅스 순위가 읽는다). 저장이 끝날 때까지 기다린다
-- 저장소의 목록에 바로 덧붙이므로 setAccountValue처럼 접속 때 읽은 값으로 덮지 않는다. 같은 영수증은 한 번만 남는다
function Data.addPurchase(userId: number, purchaseId: string, productId: number, robux: number)
	local now = os.time()
	local status, err = SessionStore.updateAccount(userId, function(old)
		local account = Account.normalize(old)
		if type(account.purchases) ~= "table" then
			account.purchases = {}
		end
		for _, purchase in account.purchases do
			if purchase.id == purchaseId then
				return nil -- 이미 기록했다: 쓰지 않는다
			end
		end
		table.insert(account.purchases, { id = purchaseId, product = productId, robux = robux, time = now })
		return account
	end)
	if status ~= "ok" then
		warn(("[Data] 유저 %d 결제 기록 저장 실패 (상품 %d, %d R$): %s"):format(userId, productId, robux, tostring(err)))
	end
end

-- 플레이어의 마지막 저장이 끝난 뒤 호출된다 (불러오기에 실패한 경우에도 호출)
function Data.onRelease(callback)
	table.insert(releaseCallbacks, callback)
end

function Data.isReady(player: Player): boolean
	return loadState[player] == "ready"
end

-- 지금 불러온 캐릭터 슬롯 번호 (아직 안 불러왔으면 nil)
function Data.getSlot(player: Player): number?
	local profile = profiles[player]
	return profile and profile.slot
end

-- 거래, 결제처럼 중요한 일 직후에 바로 저장한다
function Data.saveNow(player: Player): boolean
	local profile = profiles[player]
	if not profile or profile.releasing or profile.lost then
		return false
	end
	collect(player, profile)
	return saveProfile(player, profile, false)
end

-- 지금 캐릭터 슬롯의 데이터를 모두 지우고(처음 접속한 상태) 바로 저장한다. 되돌릴 수 없다.
-- 다른 서비스는 메모리에 예전 상태를 들고 있으므로, 부른 쪽에서 플레이어를 내보내야 한다 (다시 들어오면 새 캐릭터).
-- 그때까지 자동 저장·saveNow·퇴장 저장은 빈 데이터를 그대로 저장한다. (DevCommands /reset)
function Data.wipe(player: Player): boolean
	local profile = profiles[player]
	if not profile or profile.releasing or profile.lost then
		return false
	end
	local fresh = Schema.template()
	fresh.meta.saveCount = profile.data.meta.saveCount -- 저장 횟수는 이어서 샌다 (기록용)
	local old, oldTick = profile.data, profile.tick
	profile.wiped = true
	profile.data = fresh
	profile.tick = os.clock()
	if saveProfile(player, profile, false) then
		return true
	end
	-- 저장 실패: 저장소는 그대로이므로 메모리도 되돌린다 (다른 서버가 잠금을 가져간 경우는 어차피 저장하지 않는다)
	profile.wiped = false
	profile.data = old
	profile.tick = oldTick
	return false
end

function Data.init()
	-- 제일 먼저: 다른 서비스가 캐릭터에 무언가 붙이기 전에 네모 몸으로 바꿔 부른다 (Data 가 첫 서비스라 여기)
	require(script.Parent.AvatarBody).init()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end

	-- 서버 종료 시 남은 플레이어를 모두 저장한다 (최대 30초까지 기다려 줌)
	game:BindToClose(function()
		local pending = 0
		for player in profiles do
			pending += 1
			task.spawn(function()
				releaseProfile(player)
				pending -= 1
			end)
		end
		local deadline = os.clock() + 25
		while pending > 0 and os.clock() < deadline do
			task.wait()
		end
	end)

	startAutosave()
end

return Data
