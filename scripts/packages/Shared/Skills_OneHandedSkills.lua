--!strict
-- 스킬 정의: 한손 무기 (OneHanded). 성유물은 Data/Relics/OneHandedRelics
-- 필드 설명·kind·타입(SkillDef)은 부모 Data/Skills. cooldown 은 쓰지 않는다 (Data/Skills 가 성유물 정의에서 채움)
return {
	holy_sunfire = {
		id = "holy_sunfire",
		kind = "projectile",
		name = "Sunfire Orb",
		icon = "rbxassetid://109078783429136",
		description = "Opens a sacred circle and hurls an orb of holy fire that bursts on impact.",
		cooldown = 5,
		damage = 1.05, -- 3 → 1.05 (2026-12-24 스킬 피해 기준)
		castDelay = 0.4,
		speed = 300,
		maxDistance = 100,
		pathRadius = 5,
		blastRadius = 18,
		vfx = "SunfireOrb",
	},
	-- 서리날개 레이피어의 무기 스킬 (무기 정의의 skill 로 연결, 2026-12-24). 무기 스킬은 WeaponSkills 에 두는 것이 맞지만
	-- 그 파일을 다른 사람(붉은 수확)이 고치는 중이라 여기에 둠 → 끝나면 이 칸을 그대로 WeaponSkills 로 옮길 것
	frostwing_swarm = {
		id = "frostwing_swarm",
		kind = "swarm", -- 서버 Skill.SwarmState
		name = "Frostwing Swarm", -- 임시 이름
		description = "Wake the frost sleeping in the hilt. For {duration} seconds, every {burstHits} strikes you land, a swarm of frost butterflies bursts from your foe, dealing {%damage}% of weapon damage, and {%damage*splash}% to everything else within {radius} studs.",
		cooldown = 30, -- 쓴 순간부터 (사용자 확정)
		damage = 1.9, -- 나비가 한 번 터질 때, 터진 적이 받는 피해
		splash = 0.5, -- 주변 적은 그 절반 (2026-12-24 사용자)
		gradeDamage = { Uncommon = 1.9, Rare = 1.9, Epic = 1.9, Legendary = 1.9, Deicide = 1.9 }, -- 모든 등급 같게 (2026-12-24 사용자). 지우면 Util/WeaponSkill 이 아래 등급 값도 안 넣음
		castDelay = 0,
		duration = 15,
		gradeDuration = { Uncommon = 13, Rare = 15, Epic = 15, Legendary = 15, Deicide = 15 },
		burstHits = 3, -- 이만큼 맞힐 때마다 터짐
		radius = 10, -- 나비가 퍼지는 만큼 (연출: 작은 폭발 5.8, 큰 폭발 9.7)
		gradeStats = {
			burstHits = { Uncommon = 6, Rare = 5, Epic = 5, Legendary = 4, Deicide = 3 },
			radius = { Uncommon = 6, Rare = 7, Epic = 8, Legendary = 9, Deicide = 10 },
			-- 2번 (켜져 있는 동안 스킬 키를 다시 누름, 아래 frostwing_flurry): 적은 등급부터 열림. 피해는 무기 피해의 배율 (2026-12-24 사용자)
			flurryQuick = { Epic = 0.4, Legendary = 0.4, Deicide = 0.4 }, -- 빠른 찌르기 한 번
			flurryHeavy = { Epic = 0.8, Legendary = 1.2, Deicide = 1.6 }, -- 마지막 찌르기. 맞으면 나비가 꼭 터지고(위 damage) 세던 횟수는 0부터
			flurryReach = { Epic = 11, Legendary = 14, Deicide = 18 }, -- 마지막 찌르기가 닿는 거리 (기본 공격 9)
			flurryPierce = { Deicide = 1 }, -- 있으면 길 위의 적을 모두 꿰뚫음. 없으면 처음 닿은 적만
		},
		flinch = 0.4,
		vfx = "FrostBurst",
	},
	-- 서리날개 2번: 빠르게 세 번 + 강하게 한 번 찌르기. 직접 쓰는 스킬이 아니라 Skill.SwarmState 가 연출을 보낼 때 쓰는 칸 (피해·거리는 위 frostwing_swarm 의 flurry 값)
	frostwing_flurry = {
		id = "frostwing_flurry",
		kind = "swarm",
		name = "Frostwing Flurry", -- 화면에 안 나옴
		description = "",
		cooldown = 30,
		damage = 0,
		castDelay = 0,
		quickAt = { 8 / 60, 14 / 60, 20 / 60 }, -- 빠른 찌르기가 닿는 때 (초). 동작 scripts/rapier/flurry.py 의 HITS 와 같게
		heavyAt = 35 / 60, -- 마지막 찌르기가 닿는 때
		quickFlinch = 0.3, -- 다음 찌르기까지 못 벗어나게
		vfx = "FrostFlurry",
	},
}
