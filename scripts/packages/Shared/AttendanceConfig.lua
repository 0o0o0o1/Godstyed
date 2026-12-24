--!strict
-- 출석 보상 설정 (서버 Services.Attendance, 클라이언트 Controllers.AttendanceController 공용, 2026-12-24).
-- 규칙 (사용자 결정): 하루에 한 칸, 7칸을 다 받으면 다음 날 1칸부터 다시. 빠진 날이 있어도 잃지 않고 다음 칸부터 이어 받는다.
--   보상을 바꾸거나 칸 수를 늘릴 때는 REWARDS 만 고친다 (칸 수 = REWARDS 길이).
--
-- 보상 한 칸 = { gold = 골드, crystal = 크리스탈, items = { { id = 아이템 id, amount = 개수 } }, special = "good" | "best" }
--   gold·crystal·items 는 있는 것만 적는다. 여러 개를 같이 줘도 된다. items 는 겹쳐 쌓이는 아이템만 (무기·방어구는 안 됨).
--   special 은 칸 모양만 바꾼다 (2026-12-24 사용자: 2·5일차는 좋은 것, 7일차는 제일 좋은 것이라 눈에 띄게). "best" 는 마지막 칸에 쓴다.

export type RewardItem = { id: string, amount: number }
export type Reward = { gold: number?, crystal: number?, items: { RewardItem }?, special: ("good" | "best")? }

local DAY_SECONDS = 86400
local DAY_SHIFT = 4 * 3600 -- 하루가 바뀌는 시각: UTC 20시 = 한국 새벽 5시

local REWARDS: { Reward } = {
	{ gold = 100 },
	{ gold = 100, special = "good" },
	{ gold = 100 },
	{ gold = 100 },
	{ gold = 100, special = "good" },
	{ gold = 100 },
	{ gold = 100, special = "best" },
}

local AttendanceConfig = {
	REMOTE = "AttendanceRequest", -- RemoteFunction (서버가 만든다): "get" | "seen" | "claim"
	SECTION = "attendance", -- 저장 섹션 { day, step, total, seen }
	REWARDS = REWARDS,
}

-- 하루 번호. now = 서버 UTC 초 (os.time())
function AttendanceConfig.dayOf(now: number): number
	return (now + DAY_SHIFT) // DAY_SECONDS
end

-- 다음 날까지 남은 초
function AttendanceConfig.resetIn(now: number): number
	return DAY_SECONDS - (now + DAY_SHIFT) % DAY_SECONDS
end

return table.freeze(AttendanceConfig)
