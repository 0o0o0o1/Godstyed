--!strict
-- 서리 나비 상태 (서리날개 레이피어 무기 스킬 Frostwing Swarm, kind "swarm", 2026-12-24)
--   begin     켜짐: duration 동안 기본 공격을 burstHits 대 맞힐 때마다 그 적에게서 나비가 터짐. 시간이 끝날 때까지 되풀이
--   basicHit  Combat.onBasicHit 에서 부름. 한 번에 여럿 맞혀도 1대, 빗나가거나 막히면 세지 않음 (사용자 확정)
--   flurry    켜져 있는 동안 스킬 키를 다시 누름 (Epic부터, 켤 때마다 한 번): 빠르게 세 번 + 강하게 한 번 찌르기. 앞의 세 번은 횟수에 안 들어가고,
--             마지막이 맞으면 나비가 꼭 터지고 횟수는 0부터. 빗나가면 안 터지고 횟수도 그대로. 기절·죽음·무기 바꿈이면 그 자리에서 멈춤 (phase "cancel")
--             이미 시작한 찌르기는 도중에 켜진 시간이 끝나도 끝까지 나감. 다시 누르기는 SkillUtil.recasts (붉은 수확과 같은 방식)
--   stop      시간 끝·죽음·무기 바꿈·나감: 세던 것을 버리고 끔 (이미 터진 것은 끝까지)
-- 터짐: phase "burst" 를 모두에게 보내고 FUSE 뒤에 피해: 터진 적 = 무기 피해(켤 때) × damage, 반경 radius 안의 다른 적 = 그 × splash
-- 미리 받기: 그림을 받는 데 3~4초 걸려서, 스킬이 열린 레이피어를 드는 순간 그 서버의 모두에게 phase "prepare" (나중에 들어온 사람에게도)
-- 캐릭터 속성 SwarmHits = 지금까지 맞힌 수 (0 ~ burstHits - 1). 없으면 꺼짐 → 칼 둘레 나비 연출이 읽을 자리
-- 켜기·쿨다운은 Skill 본체가 한다. 여기 신호는 모두 followup = true (없으면 클라이언트가 쿨다운을 다시 시작함)
-- 원본: 저장소 scripts/packages/Services/Skill_SwarmState.lua

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간
local os, task = GameClock.os, GameClock.task
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatService = require(script.Parent.Parent.Combat)
local CombatLogic = require(script.Parent.Parent.Combat.CombatLogic)
local DamageDealer = require(script.Parent.Parent.Combat.DamageDealer)
local Breakables = require(script.Parent.Parent.Combat.Breakables) -- 유리 깨기
local EnemyService = require(script.Parent.Parent.Enemy)
local InventoryService = require(script.Parent.Parent.Inventory)
local SkillUtil = require(script.Parent.SkillUtil)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local ItemDatabase = require(ReplicatedStorage.Shared.Data.ItemDatabase)
local FLURRY = (require(ReplicatedStorage.Shared.Data.Skills) :: any).frostwing_flurry -- 2번의 시각·연출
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

type Flurry = { state: State, weaponDamage: number, spec: any, conns: { RBXScriptConnection } }

local states: { [Player]: State } = {}
local flurries: { [Player]: Flurry } = {} -- 지금 찌르는 중인 2번
local holders: { [Player]: { skillId: string, grade: string, flurry: boolean } } = {} -- 스킬이 열린 레이피어를 든 사람 (미리 받기를 보낸 것)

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
	local recast = SkillUtil.recasts[player]
	if recast and recast.skillId == state.skill.id then -- 2번을 안 쓰고 끝남: 다시 누르기를 닫고 원래 쿨다운으로
		SkillUtil.recasts[player] = nil
		if player.Parent then
			fxRemote:FireClient(player, state.skill.id, state.character, { origin = CFrame.new(), phase = "recastEnd", followup = true, recastDone = true })
		end
	end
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
	if skill.flurryHeavy then -- 2번이 있는 등급: 켜져 있는 동안 한 번 더 누를 수 있음
		SkillUtil.recasts[player] = { skillId = skill.id, untilTime = os.clock() + skill.duration }
		fxRemote:FireClient(player, skill.id, character, { origin = CFrame.new(), phase = "recast", followup = true, window = skill.duration })
	end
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

-- 터질 자리: 맞은 것 가운데 가장 가까운 적 (이번 타격에 죽었어도). 몸이 벌써 없으면 찌른 앞자리(ahead)
local function nearestHit(root: BasePart, hits: { any }, ahead: Vector3): (Vector3, Model?)
	local at, victim, nearest = root.Position + ahead, nil :: Model?, math.huge
	for _, hit in hits do
		local model = hit.target.Parent
		local targetRoot = rootOf(model)
		local distance = if targetRoot then (targetRoot.Position - root.Position).Magnitude else math.huge
		if targetRoot and distance < nearest then
			nearest, at, victim = distance, targetRoot.Position, model
		end
	end
	return at, victim
end

-- 기본 공격이 맞음 (Combat.onBasicHit). info.hits = 피해가 들어간 대상 { { target = Humanoid } }
function SwarmState.basicHit(player: Player, info: any)
	local state = states[player]
	local root = state and state.character == player.Character and rootOf(state.character)
	if not state or not root or #info.hits == 0 or flurries[player] then -- 2번을 찌르는 동안 섞인 기본 공격은 세지 않음
		return
	end
	state.count += 1
	if state.count < state.skill.burstHits then
		state.character:SetAttribute(COUNT, state.count)
		return
	end
	state.count = 0
	state.character:SetAttribute(COUNT, 0)
	local at, victim = nearestHit(root, info.hits, info.facing * info.spec.range * 0.5)
	burst(player, state, root.CFrame, at, victim)
end

---------------------------------------------------------------- 2번: 빠르게 세 번 + 강하게 한 번

local function endFlurry(player: Player): Flurry?
	local run = flurries[player]
	if run then
		flurries[player] = nil
		for _, c in run.conns do
			c:Disconnect()
		end
	end
	return run
end

local function cancelFlurry(player: Player)
	local run = endFlurry(player)
	local character = run and run.state.character
	if character and character.Parent then
		local root = rootOf(character)
		fxRemote:FireAllClients(FLURRY.id, character, { origin = if root then root.CFrame else CFrame.new(), phase = "cancel", followup = true })
	end
end

-- 찌르기 한 번. index 1~3 = 빠른 찌르기, 4 = 마지막
local function thrust(player: Player, run: Flurry, index: number)
	local state = run.state
	local skill, character = state.skill, state.character
	local root = rootOf(character)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not (root and humanoid) or humanoid.Health <= 0 or player.Character ~= character or character:GetAttribute("Stunned") then
		cancelFlurry(player)
		return
	end
	local heavy = index > #FLURRY.quickAt
	local look = root.CFrame.LookVector
	local facing = Vector3.new(look.X, 0, look.Z)
	facing = if facing.Magnitude > 1e-3 then facing.Unit else Vector3.new(0, 0, -1)
	local spec = run.spec
	if heavy then
		spec = table.clone(spec)
		spec.range = skill.flurryReach
	end
	local from = root.Position
	local list = {}
	for _, target in CombatLogic.findTargets(character, root, spec, facing, from) do
		local model = target.Parent :: Model
		local targetRoot = rootOf(model)
		if targetRoot and not SkillUtil.isProtectedPlayer(target, character) and not SkillUtil.wallBetween(from, targetRoot.Position, model) then
			table.insert(list, { target = target, far = (targetRoot.Position - from):Dot(facing) })
		end
	end
	table.sort(list, function(a, b)
		return a.far < b.far
	end)
	Breakables.swing(player, from, facing, spec)
	local damage = run.weaponDamage * (if heavy then skill.flurryHeavy else skill.flurryQuick)
	local hits, models = {}, {}
	for _, e in list do
		local crit = math.random() < CombatConfig.CRIT.CHANCE
		local dealt = DamageDealer.deal(player, e.target, if crit then damage * CombatConfig.CRIT.MULTIPLIER else damage, heavy, crit)
		if dealt > 0 then
			table.insert(hits, e)
			table.insert(models, e.target.Parent)
			DamageDealer.push(e.target, if heavy then skill.flinch or 0 else FLURRY.quickFlinch, Vector3.zero)
		end
		if heavy and not skill.flurryPierce then
			break -- 꿰뚫지 못하는 등급: 처음 닿은 적에서 멈춤
		end
	end
	if heavy then
		endFlurry(player)
	end
	if #hits == 0 then
		return -- 빗나감: 마지막이어도 안 터지고 횟수도 그대로
	end
	fxRemote:FireAllClients(FLURRY.id, character, { origin = CFrame.lookAt(from, from + facing), phase = "hit", followup = true, index = index, targets = models })
	if heavy then
		if states[player] == state then
			state.count = 0
			character:SetAttribute(COUNT, 0)
		end
		local at, victim = nearestHit(root, hits, facing * spec.range * 0.5)
		burst(player, state, root.CFrame, at, victim)
	end
end

function SwarmState.flurry(player: Player, character: Model, weaponDamage: number)
	local state = states[player]
	local root = rootOf(character)
	local weapon = heldWeapon(player)
	local def = weapon and ItemDatabase.get(weapon.id)
	if not state or state.character ~= character or not state.skill.flurryHeavy or not root or not def or flurries[player] then
		return
	end
	local run: Flurry = { state = state, weaponDamage = weaponDamage, spec = CombatLogic.getAttackSpec(def), conns = {} }
	flurries[player] = run
	table.insert(run.conns, character:GetAttributeChangedSignal("Stunned"):Connect(function()
		if character:GetAttribute("Stunned") then
			cancelFlurry(player)
		end
	end))
	table.insert(run.conns, (character:FindFirstChildOfClass("Humanoid") :: Humanoid).Died:Once(function()
		cancelFlurry(player)
	end))
	fxRemote:FireAllClients(FLURRY.id, character, {
		origin = root.CFrame,
		phase = "flurry",
		followup = true,
		grade = state.grade,
		range = run.spec.range,
		reach = state.skill.flurryReach,
	})
	local times = table.clone(FLURRY.quickAt)
	table.insert(times, FLURRY.heavyAt)
	for i, at in times do
		task.delay(at, function()
			if flurries[player] == run then
				thrust(player, run, i)
			end
		end)
	end
end

local function preparePayload(grade: string): any
	return { origin = CFrame.new(), phase = "prepare", followup = true, grade = grade }
end

-- 든 무기가 바뀜: 스킬을 켠 무기가 아니면 끄고, 스킬이 열린 레이피어를 새로 들었으면 모두에게 미리 받게 한다
local function onEquipment(player: Player)
	local weapon, uid = heldWeapon(player)
	local state = states[player]
	local run = flurries[player]
	if run and run.state.weaponUid ~= uid then
		cancelFlurry(player)
	end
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
	local flurry = skill.flurryHeavy ~= nil
	holders[player] = { skillId = skill.id, grade = grade, flurry = flurry }
	fxRemote:FireAllClients(skill.id, player.Character, preparePayload(grade))
	if flurry then
		fxRemote:FireAllClients(FLURRY.id, player.Character, preparePayload(grade))
	end
end

local function onPlayer(player: Player)
	player.CharacterRemoving:Connect(function()
		cancelFlurry(player)
		SwarmState.stop(player)
	end)
	for holder, held in holders do -- 이미 레이피어를 든 사람이 있는 서버에 들어옴
		if holder ~= player then
			fxRemote:FireClient(player, held.skillId, holder.Character, preparePayload(held.grade))
			if held.flurry then
				fxRemote:FireClient(player, FLURRY.id, holder.Character, preparePayload(held.grade))
			end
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
	endFlurry(player)
	SwarmState.stop(player)
	holders[player] = nil
end)

return SwarmState
