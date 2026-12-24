--!strict
-- 스킬 판정: 한손 무기 (OneHanded)
-- kinds[kind](player, character, root, facing, skill, isRecast, isEcho, aim, claimedOrigin) -> payload, 판정 함수(weaponDamage)
-- Skill 본체의 plan이 kind로 찾아 부른다. 공용 도구는 Skill/SkillUtil
--   projectile: 투사체가 맞을 지점을 계산해 도착 시각에 폭발 범위 피해
--   swarm:      켜 두고 기본 공격을 정한 횟수만큼 맞히면 나비가 터짐 (횟수·터짐은 SwarmState)
--               켜져 있는 동안 다시 누르면 빠르게 세 번 + 강하게 한 번 찌르기 (Epic부터, SwarmState.flurry)

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간: os.clock·task.wait/delay 를 가린다
local os, task = GameClock.os, GameClock.task
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EnemyService = require(script.Parent.Parent.Parent.Enemy)
local DamageDealer = require(script.Parent.Parent.Parent.Combat.DamageDealer)
local Skills = require(ReplicatedStorage.Shared.Data.Skills)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)

local SkillUtil = require(script.Parent.Parent.SkillUtil)
local SwarmState = require(script.Parent.Parent.SwarmState)
local Breakables = require(script.Parent.Parent.Parent.Combat.Breakables) -- 유리 깨기
local CAST_FORWARD = SkillUtil.CAST_FORWARD
local CAST_UP = SkillUtil.CAST_UP
local isProtectedPlayer = SkillUtil.isProtectedPlayer

-- 투사체 경로: 출발점에서 바라보는 방향으로, 벽이나 길 위의 첫 적에서 멈춘다 (최대 maxDistance)
-- 반환: 출발점 CFrame, 맞는 지점, 거리
local function castPath(character: Model, root: BasePart, facing: Vector3, skill: Skills.SkillDef): (CFrame, Vector3, number)
	local start = root.Position + facing * CAST_FORWARD + Vector3.new(0, CAST_UP, 0)
	local dist = skill.maxDistance :: number
	local pathRadius = skill.pathRadius :: number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	local hit = workspace:Raycast(root.Position, (start - root.Position) + facing * dist, params)
	if hit then
		-- 몸에서 출발점 사이가 막혔으면(벽에 붙어 있을 때) 거의 바로 터진다
		dist = math.max((hit.Position - start):Dot(facing), 0)
	end
	for _, humanoid in EnemyService.humanoidsInRadius(start + facing * dist / 2, dist / 2 + pathRadius + 2, true) do
		local model = humanoid.Parent :: Model
		local targetRoot = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if targetRoot and humanoid.Health > 0 and model ~= character and not isProtectedPlayer(humanoid, character) then
			local offset = targetRoot.Position - start
			local along = offset:Dot(facing)
			if along > 0 and along < dist and (offset - facing * along).Magnitude <= pathRadius + 1.5 then
				dist = along
			end
		end
	end
	dist = math.max(dist, 0.5)
	return CFrame.lookAt(start, start + facing), start + facing * dist, dist
end

local function blast(player: Player, character: Model, center: Vector3, skill: Skills.SkillDef, weaponDamage: number)
	local damage = weaponDamage * skill.damage
	Breakables.sphere(player, center, skill.blastRadius :: number)
	for _, target in EnemyService.humanoidsInRadius(center, skill.blastRadius :: number, true) do
		if target.Parent == character or isProtectedPlayer(target, character) then
			continue
		end
		local crit = math.random() < CombatConfig.CRIT.CHANCE
		DamageDealer.deal(player, target, if crit then damage * CombatConfig.CRIT.MULTIPLIER else damage, true, crit)
	end
end

local kinds = {}

kinds.projectile = function(player: Player, character: Model, root: BasePart, facing: Vector3, skill: Skills.SkillDef, isRecast: boolean?, isEcho: boolean?, aim: any?, claimedOrigin: any?): (any, (number) -> ())
	local origin, impact, dist = castPath(character, root, facing, skill)
	local travel = dist / (skill.speed :: number)
	return { origin = origin, impact = impact, travel = travel }, function(weaponDamage)
		-- 시전 당시 계산한 지점에서 도착 시각에 터진다 (연출과 같은 위치·시각)
		task.delay(skill.castDelay + travel, function()
			if player.Parent and character.Parent then
				blast(player, character, impact, skill, weaponDamage)
			end
		end)
	end
end

kinds.swarm = function(player: Player, character: Model, root: BasePart, facing: Vector3, skill: Skills.SkillDef, isRecast: boolean?, isEcho: boolean?, aim: any?, claimedOrigin: any?): (any, (number) -> ())
	local origin = CFrame.lookAt(root.Position, root.Position + facing)
	if isRecast and not isEcho then -- 켜져 있는 동안 다시 누름: 2번 찌르기 (연출은 SwarmState 가 frostwing_flurry 로 따로 보냄)
		return { origin = origin, phase = "flurry" }, function(weaponDamage)
			SwarmState.flurry(player, character, weaponDamage)
		end
	end
	return { origin = origin, phase = "begin", duration = skill.duration }, function(weaponDamage)
		if not isEcho then -- 분신이 따라 해도 내 상태를 다시 켜지 않음
			SwarmState.begin(player, character, skill, weaponDamage)
		end
	end
end

return {
	kinds = kinds,
}
