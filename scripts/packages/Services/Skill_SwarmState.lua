--!strict
-- 서리 나비 상태 (서리날개 레이피어 무기 스킬 Frostwing Swarm, kind "swarm", 2026-12-24)
--   begin     켜짐: duration 동안 기본 공격을 burstHits 대 맞힐 때마다 그 적에게서 나비가 터짐. 시간이 끝날 때까지 되풀이
--   basicHit  Combat.onBasicHit 에서 부름. 한 번에 여럿 맞혀도 1대, 빗나가거나 막히면 세지 않음 (사용자 확정)
--   stop      시간 끝·죽음·무기 바꿈·나감: 세던 것을 버리고 끔 (이미 터진 것은 끝까지)
-- 터짐: phase "burst" 를 모두에게 보내고 FUSE 뒤에 피해: 터진 적 = 무기 피해(켤 때) × damage, 반경 radius 안의 다른 적 = 그 × splash
-- 미리 받기: 그림을 받는 데 3~4초 걸려서, 스킬이 열린 레이피어를 드는 순간 그 서버의 모두에게 phase "prepare" (나중에 들어온 사람에게도)
-- 캐릭터 속성 SwarmHits = 지금까지 맞힌 수 (0 ~ burstHits - 1). 없으면 꺼짐 → 칼 둘레 나비 연출이 읽을 자리
-- 켜기·쿨다운은 Skill 본체가 한다. 여기 신호는 모두 followup = true (없으면 클라이언트가 쿨다운을 다시 시작함)
-- 원본: 저장소 scripts/packages/Services/Skill_SwarmState.lua

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간
local task = GameClock.task
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatService = require(script.Parent.Parent.Combat)
local DamageDealer = require(script.Parent.Parent.Combat.DamageDealer)
local Breakables = require(script.Parent.Parent.Combat.Breakables) -- 유리 깨기
local EnemyService = require(script.Parent.Parent.Enemy)
local InventoryService = require(script.Parent.Parent.Inventory)
local SkillUtil = require(script.Parent.SkillUtil)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local Enhance = require(ReplicatedStorage.Shared.Util.Enhance)
local WeaponSkill = require(ReplicatedStorage.Shared.Util.WeaponSkill)
local fxRemote = ReplicatedStorage.Remotes.SkillFx :: RemoteEvent

local KIND = "swarm"
local COUNT = "SwarmHits"
local FUSE = 0 -- 마지막 찌르기가 닿고 터지기까지. 연출에도 lead 로 같이 보내므로 번쩍임과 피해가 늘 같은 때 (0.15 는 찌르고 한 박자 늦어 보인다고 해서 0, 2026-12-24)

type State = {
	skill: any,
	character: Model,
	weaponUid: any,
	weaponDamage: number,
	grade: string,
	count: number,
	died: RBXScriptConnection,
}

local states: { [Player]: State } = {}
local holders: { [Player]: { skillId: string, grade: string } } = {} -- 스킬이 열린 레이피어를 든 사람 (미리 받기를 보낸 것)

local SwarmState = {}

local function heldWeapon(player: Player): (any, any)
	local state = InventoryService.getState(player)
	local uid = state and state.equipment[CombatConfig.HELD_SLOT]
	return uid and state.weapons[uid], uid
end

local function rootOf(model: Instance?): BasePart?
	local root = model and model:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

function SwarmState.stop(player: Player)
	local state = states[player]
	if not state then
		return
	end
	states[player] = nil
	state.died:Disconnect()
	state.character:SetAttribute(COUNT, nil)
end

function SwarmState.begin(player: Player, character: Model, skill: any, weaponDamage: number)
	SwarmState.stop(player)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local weapon, uid = heldWeapon(player)
	if not humanoid or humanoid.Health <= 0 or not weapon then
		return
	end
	local state: State = {
		skill = skill,
		character = character,
		weaponUid = uid,
		weaponDamage = weaponDamage,
		grade = Enhance.grade(weapon).name,
		count = 0,
		died = humanoid.Died:Once(function()
			SwarmState.stop(player)
		end),
	}
	states[player] = state
	character:SetAttribute(COUNT, 0)
	task.delay(skill.duration, function()
		if states[player] == state then -- 그사이 다시 켰으면 새 것은 그대로
			SwarmState.stop(player)
		end
	end)
end

local function burst(player: Player, state: State, from: CFrame, at: Vector3, victim: Model?)
	local skill, character = state.skill, state.character
	fxRemote:FireAllClients(skill.id, character, {
		origin = from,
		phase = "burst",
		followup = true,
		target = at,
		victim = victim,
		grade = state.grade,
		lead = FUSE,
	})
	task.delay(FUSE, function()
		if not (player.Parent and character.Parent) then
			return
		end
		Breakables.sphere(player, at, skill.radius)
		local damage = state.weaponDamage * skill.damage
		for _, target in EnemyService.humanoidsInRadius(at, skill.radius, true) do
			local model = target.Parent :: Model
			local targetRoot = rootOf(model)
			if not targetRoot or model == character or SkillUtil.isProtectedPlayer(target, character) then
				continue
			end
			if model ~= victim and SkillUtil.wallBetween(at, targetRoot.Position, model) then
				continue -- 벽 너머
			end
			local amount = if model == victim then damage else damage * skill.splash
			local crit = math.random() < CombatConfig.CRIT.CHANCE
			local dealt = DamageDealer.deal(player, target, if crit then amount * CombatConfig.CRIT.MULTIPLIER else amount, true, crit)
			if dealt > 0 then
				DamageDealer.push(target, skill.flinch or 0, Vector3.zero)
			end
		end
	end)
end

-- 기본 공격이 맞음 (Combat.onBasicHit). info.hits = 피해가 들어간 대상 { { target = Humanoid } }
function SwarmState.basicHit(player: Player, info: any)
	local state = states[player]
	local root = state and state.character == player.Character and rootOf(state.character)
	if not state or not root or #info.hits == 0 then
		return
	end
	state.count += 1
	if state.count < state.skill.burstHits then
		state.character:SetAttribute(COUNT, state.count)
		return
	end
	state.count = 0
	state.character:SetAttribute(COUNT, 0)
	-- 가장 가까운 적에게서 터진다 (이번 타격에 죽었어도). 몸이 벌써 없으면 찌른 앞자리
	local at = root.Position + info.facing * info.spec.range * 0.5
	local victim: Model? = nil
	local nearest = math.huge
	for _, hit in info.hits do
		local model = hit.target.Parent
		local targetRoot = rootOf(model)
		local distance = if targetRoot then (targetRoot.Position - root.Position).Magnitude else math.huge
		if targetRoot and distance < nearest then
			nearest, at, victim = distance, targetRoot.Position, model
		end
	end
	burst(player, state, root.CFrame, at, victim)
end

local function preparePayload(grade: string): any
	return { origin = CFrame.new(), phase = "prepare", followup = true, grade = grade }
end

-- 든 무기가 바뀜: 스킬을 켠 무기가 아니면 끄고, 스킬이 열린 레이피어를 새로 들었으면 모두에게 미리 받게 한다
local function onEquipment(player: Player)
	local weapon, uid = heldWeapon(player)
	local state = states[player]
	if state and state.weaponUid ~= uid then
		SwarmState.stop(player)
	end
	local skill, unlocked = WeaponSkill.of(weapon)
	if not (skill and unlocked and skill.kind == KIND) then
		holders[player] = nil
		return
	end
	local grade = Enhance.grade(weapon).name
	local before = holders[player]
	if before and before.skillId == skill.id and before.grade == grade then
		return -- 방어구만 바뀜
	end
	holders[player] = { skillId = skill.id, grade = grade }
	fxRemote:FireAllClients(skill.id, player.Character, preparePayload(grade))
end

local function onPlayer(player: Player)
	player.CharacterRemoving:Connect(function()
		SwarmState.stop(player)
	end)
	for holder, held in holders do -- 이미 레이피어를 든 사람이 있는 서버에 들어옴
		if holder ~= player then
			fxRemote:FireClient(player, held.skillId, holder.Character, preparePayload(held.grade))
		end
	end
end

CombatService.onBasicHit(SwarmState.basicHit)
InventoryService.onEquipmentChanged(onEquipment)
Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end
Players.PlayerRemoving:Connect(function(player)
	SwarmState.stop(player)
	holders[player] = nil
end)

return SwarmState
