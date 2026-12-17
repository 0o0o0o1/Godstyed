--!strict
-- 스탯 거미줄 (2026-12-17 프로토타입). 서버(Services.StatTree)·클라이언트(Controllers.StatTreeController) 공용 규칙.
-- 레벨 1당 POINTS_PER_LEVEL 포인트. 남은 포인트는 저장하지 않고 레벨 × POINTS_PER_LEVEL - 쓴 포인트로 매번 계산한다.
-- 모양: 가운데(시작, 공짜) + 갈래 4개. requires = 이어진 노드 목록: 그중 하나에 min(REQUIRE_POINTS, 그 노드 max) 이상 넣으면 열린다.
--   힘 갈래 (2026-12-17 거미줄 개편, 같은 날 일반 노드 최대 3으로 나눔): 줄기 완력 Ⅰ~Ⅲ → 세 길(처형·피해·분쇄).
--   길마다 마름모: 입구 → 두 줄(각 2노드) → 합류 노드(두 줄 중 하나만 채워도 열림) → 핵심. 길 사이 이음 노드 2개(양쪽 requires).
--   일반 23개 × 3 + 핵심 3개 × 1 = 72포인트 (최대 레벨 150포인트로 2갈래를 다 찍음). 나머지 3갈래는 아직 옛 구조(3칸).
--   pos = { x = 갈래 방향의 오른쪽(+)/왼쪽(-), y = 가운데에서 바깥쪽 } (거미줄 설계 픽셀). at 보다 우선.
-- 노드: max = 최대 투자, effects = 포인트 1당 효과 { stat, per }, keystone = 다 채우면 켜지는 효과 { stat, value }
--   key = 핵심 노드(1포인트), at = { d = 가운데에서 거리, a = 갈래 각도에 더할 각도 } (없으면 tier로), size = 지름, label = 갈래 이름을 이 노드 바깥에
-- stat 이름과 적용 위치 (Services.StatTree.apply):
--   DamageMult     플레이어 속성 StatDamageMult (Combat.DamageDealer)          FinisherMult  StatFinisherMult (DamageDealer, 콤보 마지막 타)
--   CritChance     StatCritBonus (Combat 기본 공격 치명타 확률에 더함)            GroggyMult    StatGroggyMult (Enemy.Groggy.power)
--   MaxHealth      Stats.setTreeBonus 체력 +                                     MaxHealthPct  Stats.setTreeBonus 체력 ×
--   HealthRegen    StatRegenMult (Stats 자연 회복)                                LowHpGuard    캐릭터 속성 StatLowHpDamageMult (Util.DamageTaken)
--   MaxStamina     StatStaminaBonus (Movement)                                    StaminaRegen  StatStaminaRegenMult (Movement)
--   MoveSpeed      캐릭터 속성 StatSpeedMult (Movement, 클라 AttackSlow)          DashCost      StatDashCostMult (Movement, 클라 MovementController)
--   MaxSanity      Stats.setTreeBonus 정신력 +                                    SkillCooldown 캐릭터 속성 StatSkillCooldownMult (Skill, 클라 SkillController)
--   LootTime       StatCrateHoldMult (Util.CrateHold: 상자 누르는 시간)
--   CritDamage     StatCritDamage (DamageDealer, 치명타 배율에 더함)           ExecuteDamage StatExecuteMult (DamageDealer, 체력 EXECUTE_THRESHOLD 이하 대상)
--   GroggyTargetDamage StatGroggyTargetMult (DamageDealer, GroggyActive 대상)  KillFrenzy  StatKillFrenzy (DamageDealer, 처치 뒤 FRENZY_TIME초)
--   GroggyCrit     StatGroggyCrit (DamageDealer, 그로기 한 번에 대상별 첫 타격 치명타)

local POINTS_PER_LEVEL = 3
local REQUIRE_POINTS = 10
local LOW_HP_THRESHOLD = 0.3 -- LowHpGuard: 체력이 이 비율 아래일 때
local EXECUTE_THRESHOLD = 0.25 -- ExecuteDamage: 대상 체력이 이 비율 이하일 때
local FRENZY_TIME = 5 -- KillFrenzy: 처치 뒤 지속(초)

export type Effect = { stat: string, per: number }
export type Keystone = { stat: string, value: number }
export type Node = {
	id: string,
	branch: string,
	tier: number,
	name: string,
	max: number,
	requires: { string }?,
	effects: { Effect },
	keystone: Keystone?,
	key: boolean?,
	at: { d: number, a: number }?,
	pos: { x: number, y: number }?,
	size: number?,
	label: boolean?,
}
export type Branch = { id: string, name: string, angle: number, color: Color3 }

-- angle: 화면 각도(도). 0 = 오른쪽, 90 = 아래 (그림처럼 대각선 4갈래)
local BRANCHES: { Branch } = {
	{ id = "str", name = "STRENGTH", angle = -135, color = Color3.fromRGB(205, 80, 64) },
	{ id = "agi", name = "AGILITY", angle = -45, color = Color3.fromRGB(110, 190, 120) },
	{ id = "mnd", name = "MIND", angle = 45, color = Color3.fromRGB(120, 150, 225) },
	{ id = "vit", name = "VITALITY", angle = 135, color = Color3.fromRGB(220, 170, 80) },
}

-- 힘 갈래 일반 노드 (최대 3)
local function str(id: string, name: string, requires: { string }?, x: number, y: number, stat: string, per: number, size: number?): Node
	return { id = id, branch = "str", tier = 1, name = name, max = 3, requires = requires, pos = { x = x, y = y }, size = size or 46, effects = { { stat = stat, per = per } } }
end

local NODES: { Node } = {
	-- 힘 (거미줄, 일반 최대 3): 줄기 → 처형(왼쪽)·피해(가운데)·분쇄(오른쪽)
	str("s_t1", "Brute Force I", nil, 0, 72, "DamageMult", 0.01, 50),
	str("s_t2", "Brute Force II", { "s_t1" }, 0, 138, "DamageMult", 0.01, 50),
	str("s_t3", "Brute Force III", { "s_t2" }, 0, 204, "DamageMult", 0.01, 50),
	-- 처형: 마무리 일격 Ⅰ(입구) → 바깥 줄 마무리 Ⅱ·Ⅲ / 안쪽 줄 급소 Ⅰ·Ⅱ → 급소 Ⅲ(합류) → 처형자
	str("s_fin1", "Finishing Blow I", { "s_t3" }, -180, 276, "FinisherMult", 0.02),
	str("s_fin2", "Finishing Blow II", { "s_fin1" }, -276, 354, "FinisherMult", 0.02),
	str("s_fin3", "Finishing Blow III", { "s_fin2" }, -294, 432, "FinisherMult", 0.02),
	str("s_weak1", "Weak Spot I", { "s_fin1", "s_link1" }, -150, 354, "CritChance", 0.01),
	str("s_weak2", "Weak Spot II", { "s_weak1" }, -156, 432, "CritChance", 0.01),
	str("s_weak3", "Weak Spot III", { "s_fin3", "s_weak2" }, -228, 510, "CritChance", 0.01),
	{ id = "s_exec", branch = "str", tier = 4, name = "Executioner", max = 1, key = true, requires = { "s_weak3" }, pos = { x = -228, y = 600 }, size = 62,
		effects = {}, keystone = { stat = "ExecuteDamage", value = 0.3 } },
	-- 피해: 근력 단련 Ⅰ → 왼쪽 줄 근력 Ⅱ·Ⅲ / 오른쪽 줄 무거운 손 Ⅰ·Ⅱ → 무거운 손 Ⅲ(합류) → 학살자
	str("s_con1", "Conditioning I", { "s_t3" }, 0, 276, "DamageMult", 0.01),
	str("s_con2", "Conditioning II", { "s_con1", "s_link1" }, -60, 354, "DamageMult", 0.01),
	str("s_con3", "Conditioning III", { "s_con2" }, -60, 432, "DamageMult", 0.01),
	str("s_hand1", "Heavy Hand I", { "s_con1", "s_link2" }, 60, 354, "CritDamage", 0.03),
	str("s_hand2", "Heavy Hand II", { "s_hand1" }, 60, 432, "CritDamage", 0.03),
	str("s_hand3", "Heavy Hand III", { "s_con3", "s_hand2" }, 0, 510, "CritDamage", 0.03),
	{ id = "s_slay", branch = "str", tier = 4, name = "Slayer", max = 1, key = true, requires = { "s_hand3" }, pos = { x = 0, y = 600 }, size = 62, label = true,
		effects = {}, keystone = { stat = "KillFrenzy", value = 0.1 } },
	-- 분쇄: 뼈 부수기 Ⅰ → 바깥 줄 뼈 Ⅱ·Ⅲ / 안쪽 줄 틈 Ⅰ·Ⅱ → 틈 Ⅲ(합류) → 파쇄자
	str("s_bone1", "Bone Breaker I", { "s_t3" }, 180, 276, "GroggyMult", 0.03),
	str("s_bone2", "Bone Breaker II", { "s_bone1" }, 276, 354, "GroggyMult", 0.03),
	str("s_bone3", "Bone Breaker III", { "s_bone2" }, 294, 432, "GroggyMult", 0.03),
	str("s_expl1", "Exploit I", { "s_bone1", "s_link2" }, 150, 354, "GroggyTargetDamage", 0.03),
	str("s_expl2", "Exploit II", { "s_expl1" }, 156, 432, "GroggyTargetDamage", 0.03),
	str("s_expl3", "Exploit III", { "s_bone3", "s_expl2" }, 228, 510, "GroggyTargetDamage", 0.03),
	{ id = "s_crush", branch = "str", tier = 4, name = "Crusher", max = 1, key = true, requires = { "s_expl3" }, pos = { x = 228, y = 600 }, size = 62,
		effects = {}, keystone = { stat = "GroggyCrit", value = 1 } },
	-- 이음: 처형 급소 Ⅰ ↔ 피해 근력 Ⅱ, 피해 무거운 손 Ⅰ ↔ 분쇄 틈 Ⅰ
	str("s_link1", "Iron Grip", { "s_weak1", "s_con2" }, -105, 394, "DamageMult", 0.01, 42),
	str("s_link2", "Full Weight", { "s_hand1", "s_expl1" }, 105, 394, "DamageMult", 0.01, 42),
	-- 민첩: 스태미나·이동
	{ id = "agi1", branch = "agi", tier = 1, name = "Deep Lungs", max = 20, effects = { { stat = "MaxStamina", per = 2 } } },
	{ id = "agi2", branch = "agi", tier = 2, name = "Second Wind", max = 20, requires = { "agi1" }, effects = { { stat = "StaminaRegen", per = 0.025 } } },
	{ id = "agi3", branch = "agi", tier = 3, name = "Fleetfoot", max = 10, requires = { "agi2" }, label = true,
		effects = { { stat = "MoveSpeed", per = 0.005 } }, keystone = { stat = "DashCost", value = 0.3 } },
	-- 정신: 정신력·스킬·파밍
	{ id = "mnd1", branch = "mnd", tier = 1, name = "Iron Mind", max = 20, effects = { { stat = "MaxSanity", per = 2 } } },
	{ id = "mnd2", branch = "mnd", tier = 2, name = "Focus", max = 20, requires = { "mnd1" }, effects = { { stat = "SkillCooldown", per = 0.01 } } },
	{ id = "mnd3", branch = "mnd", tier = 3, name = "Keen Eye", max = 10, requires = { "mnd2" }, label = true,
		effects = { { stat = "LootTime", per = 0.02 } }, keystone = { stat = "LootTime", value = 0.1 } },
	-- 체력: 생존
	{ id = "vit1", branch = "vit", tier = 1, name = "Thick Hide", max = 20, effects = { { stat = "MaxHealth", per = 2 } } },
	{ id = "vit2", branch = "vit", tier = 2, name = "Mending", max = 20, requires = { "vit1" }, effects = { { stat = "HealthRegen", per = 0.03 } } },
	{ id = "vit3", branch = "vit", tier = 3, name = "Last Breath", max = 10, requires = { "vit2" }, label = true,
		effects = { { stat = "MaxHealthPct", per = 0.01 } }, keystone = { stat = "LowHpGuard", value = 0.2 } },
}

-- 화면 설명. {v} = 값 (퍼센트 stat은 × 100)
local STAT_TEXT: { [string]: { text: string, pct: boolean } } = {
	DamageMult = { text = "Damage +{v}%", pct = true },
	FinisherMult = { text = "Combo finisher damage +{v}%", pct = true },
	CritChance = { text = "Critical chance +{v}%", pct = true },
	GroggyMult = { text = "Stagger power +{v}%", pct = true },
	MaxHealth = { text = "Max health +{v}", pct = false },
	MaxHealthPct = { text = "Max health +{v}%", pct = true },
	HealthRegen = { text = "Health regen +{v}%", pct = true },
	LowHpGuard = { text = "Below 30% health: damage taken -{v}%", pct = true },
	MaxStamina = { text = "Max stamina +{v}", pct = false },
	StaminaRegen = { text = "Stamina regen +{v}%", pct = true },
	MoveSpeed = { text = "Move speed +{v}%", pct = true },
	DashCost = { text = "Dash stamina cost -{v}%", pct = true },
	MaxSanity = { text = "Max sanity +{v}", pct = false },
	SkillCooldown = { text = "Skill cooldown -{v}%", pct = true },
	LootTime = { text = "Search time -{v}%", pct = true },
	CritDamage = { text = "Critical damage +{v}%", pct = true },
	ExecuteDamage = { text = "Damage to enemies below 25% health +{v}%", pct = true },
	GroggyTargetDamage = { text = "Damage to staggered enemies +{v}%", pct = true },
	KillFrenzy = { text = "On kill: damage +{v}% for 5s", pct = true },
	GroggyCrit = { text = "First hit on a staggered enemy is always critical", pct = false },
}

local byId: { [string]: Node } = {}
for _, node in NODES do
	byId[node.id] = node
end

export type Alloc = { [string]: number }

local StatTreeConfig = {
	POINTS_PER_LEVEL = POINTS_PER_LEVEL,
	REQUIRE_POINTS = REQUIRE_POINTS,
	LOW_HP_THRESHOLD = LOW_HP_THRESHOLD,
	EXECUTE_THRESHOLD = EXECUTE_THRESHOLD,
	FRENZY_TIME = FRENZY_TIME,
	BRANCHES = BRANCHES,
	NODES = NODES,
	STAT_TEXT = STAT_TEXT,
}

function StatTreeConfig.node(id: any): Node?
	return if type(id) == "string" then byId[id] else nil
end

function StatTreeConfig.branch(id: string): Branch?
	for _, b in BRANCHES do
		if b.id == id then
			return b
		end
	end
	return nil
end

function StatTreeConfig.budget(level: number): number
	return math.max(0, math.floor(level)) * POINTS_PER_LEVEL
end

function StatTreeConfig.spent(alloc: Alloc): number
	local total = 0
	for _, n in alloc do
		total += n
	end
	return total
end

-- 이어진 노드가 이 노드를 여는 데 필요한 투자량
function StatTreeConfig.need(fromNode: Node): number
	return math.min(REQUIRE_POINTS, fromNode.max)
end

-- 이 노드가 열려 있는가 (이어진 노드 중 하나에 need 이상)
function StatTreeConfig.unlocked(alloc: Alloc, node: Node): boolean
	if node.requires == nil then
		return true
	end
	for _, id in node.requires do
		local from = byId[id]
		if from and (alloc[id] or 0) >= StatTreeConfig.need(from) then
			return true
		end
	end
	return false
end

-- amount 포인트를 넣을 수 있으면 실제로 넣을 양(남은 포인트·최대치로 줄임), 아니면 0과 이유
function StatTreeConfig.addable(alloc: Alloc, nodeId: any, amount: any, available: number): (number, string?)
	local node = StatTreeConfig.node(nodeId)
	if not node or type(amount) ~= "number" or amount ~= amount or amount < 1 then
		return 0, "Invalid request."
	end
	if not StatTreeConfig.unlocked(alloc, node) then
		return 0, "Fill a connected node first."
	end
	local room = node.max - (alloc[node.id] or 0)
	if room <= 0 then
		return 0, "This node is full."
	end
	if available <= 0 then
		return 0, "No points left."
	end
	return math.min(math.floor(amount), room, available), nil
end

-- 저장된 값 정리: 모르는 노드(옛 힘 노드 str1~3 등)·범위 밖 값은 버리고, 열리지 않는 노드의 포인트도 버린다
-- (버린 포인트는 남은 포인트로 돌아감). 서로 이어진 노드가 있어 더 열리는 게 없을 때까지 되풀이한다.
function StatTreeConfig.sanitize(saved: any): Alloc
	local alloc: Alloc = {}
	if type(saved) ~= "table" then
		return alloc
	end
	local changed = true
	while changed do
		changed = false
		for _, node in NODES do
			local n = saved[node.id]
			if alloc[node.id] == nil and type(n) == "number" and n == n and n >= 1 and StatTreeConfig.unlocked(alloc, node) then
				alloc[node.id] = math.clamp(math.floor(n), 1, node.max)
				changed = true
			end
		end
	end
	return alloc
end

-- 투자한 포인트로 stat 합계 { [stat] = 값 }
function StatTreeConfig.totals(alloc: Alloc): { [string]: number }
	local t: { [string]: number } = {}
	for _, node in NODES do
		local n = alloc[node.id] or 0
		if n <= 0 then
			continue
		end
		for _, e in node.effects do
			t[e.stat] = (t[e.stat] or 0) + e.per * n
		end
		if node.keystone and n >= node.max then
			t[node.keystone.stat] = (t[node.keystone.stat] or 0) + node.keystone.value
		end
	end
	return t
end

-- 화면 글: stat과 값 -> "Damage +12%"
function StatTreeConfig.describe(stat: string, value: number): string
	local info = STAT_TEXT[stat]
	if not info then
		return stat
	end
	local v = if info.pct then value * 100 else value
	local text = if math.abs(v - math.round(v)) < 1e-6 then tostring(math.round(v)) else ("%.1f"):format(v)
	return (info.text:gsub("{v}", text))
end

return table.freeze(StatTreeConfig)
