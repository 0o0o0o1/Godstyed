--!strict
-- 은신 연출 (Skills.vanish, kind "stealth", vfx = "Vanish"). 단검 색 = 보라 + 검은 연기.
-- 원본: 저장소 scripts/packages/Controllers/Vfx_Vanish.lua (Controllers 패키지 SkillController.Vfx.Vanish)
--   시전 (phase 없음)  내 캐릭터는 이동 방향(서 있으면 바라보는 쪽)으로 살짝 대시 (SKILL.dashSpeed × dashTime, 벽에서 멈춤) — 분신은 누른 자리에 남음
--                      castDelay 뒤 몸을 숨김 — 남: 완전히 안 보임(이름표·무기 포함) / 파티원: 아주 흐린 윤곽 / 나: 반투명 + 검은 보라 실루엣
--                      나만: 발밑 검은 연기 + 화면이 살짝 어두워짐 + 작은 소리 (남에게는 이펙트·소리 없음, 분신만 보임 — 분신은 서버가 만듦)
--   분신 사라짐 "decoy"  분신 자리에 검은 연기 (모두에게 보임. 2026-12-23 사용자: 사라질 때는 남들한테도 효과가 보이게)
--   시전 때 남 화면에는 어떤 연기·빛·소리도 없음 (스킬을 쓴지도 모르게): 연출이 오는 즉시(분신과 같은 순간) 내 몸만 숨김
--   끝 "end"           몸이 다시 보임 + 나타난 자리에 같은 검은 연기 (모두에게 보임. 2026-12-23 사용자), 내 화면 효과 거둠. 소리는 나만
-- 숨김은 화면마다 LocalTransparencyModifier (매 프레임 다시 적용: 카메라 스크립트가 내 몸 값을 바꾸는 것을 덮음)

local GameClock = require(game:GetService("ReplicatedStorage").Shared.Util.GameClock) -- 게임 일시정지(보스 등장 연출) 동안 멈추는 시간 (은신 화면·지속도 멈춤)
local os, task = GameClock.os, GameClock.task
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = GameClock.RunService
local TweenService = GameClock.TweenService

local Skills = require(ReplicatedStorage.Shared.Data.Skills)
local PartyUtil = require(ReplicatedStorage.Shared.Util.PartyUtil)
local Kit = require(script.Parent.Parent.VfxKit)

local SKILL = Skills.vanish
local seq = Kit.seq
local player = Players.LocalPlayer

local SMOKE = Color3.fromRGB(16, 10, 24)
local VEIL_FILL = Color3.fromRGB(40, 12, 75)
local VEIL_EDGE = Color3.fromRGB(170, 110, 255)
local INK = "rbxassetid://108787658210747" -- 그림자 연쇄 잉크 연기 8x8 (scripts/vfx_shadow_chain_tex.py)

-- 보이는 정도 (LocalTransparencyModifier)
local HIDE_MINE, HIDE_ALLY, HIDE_OTHER = 0.55, 0.9, 1
local DIM = { Brightness = -0.08, Saturation = -0.3, Contrast = 0.05, TintColor = Color3.fromRGB(232, 224, 255) }

local SOUNDS = {
	vanish = { id = "rbxassetid://125132253621935", volume = 0.3, speed = 1.1 }, -- 그림자 연쇄 사라짐과 같은 소리, 나한테만 작게
	reveal = { id = "rbxassetid://125132253621935", volume = 0.22, speed = 1.5 },
}
Kit.preloadSounds(SOUNDS)

type Veil = {
	token: {},
	character: Model,
	value: number,
	parts: { [Instance]: boolean },
	guis: { [Instance]: boolean }, -- 남 화면에서 꺼 두는 것 (이름표·입자·광선·빛·하이라이트). true = 켜진 것을 끔 → 끝나면 다시 켬
	conns: { RBXScriptConnection },
	highlight: Highlight?,
	dim: ColorCorrectionEffect?,
}
local veils: { [Model]: Veil } = {}

local Vanish = {}

local function ownerOf(character: Model): Player?
	return Players:GetPlayerFromCharacter(character)
end

-- 켜져 있으면 끈다. remember 면 끝날 때 다시 켜도록 적어 둔다
local function hush(v: Veil, d: Instance, remember: boolean)
	if (d :: any).Enabled then
		if remember then
			v.guis[d] = true
		end
		(d :: any).Enabled = false
		if d:IsA("ParticleEmitter") then
			d:Clear()
		end
	end
end

local function track(v: Veil, d: Instance)
	if d:IsA("BasePart") or d:IsA("Decal") then
		v.parts[d] = true
	elseif v.value >= 1 and (d:IsA("BillboardGui") or d:IsA("SurfaceGui") or d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam")
		or d:IsA("Light") or d:IsA("Fire") or d:IsA("Smoke") or d:IsA("Sparkles") or d:IsA("Highlight")) then
		-- 남에게는 캐릭터 안의 표시와 무기 빛·입자·광선도 숨김 (투명도로는 안 숨겨짐).
		-- 지금 꺼져 있는 것도 지켜본다: 은신 중에 다른 코드가 켜는 것이 있음 (무기 테두리는 0.5초마다 다시 고르고, 창을 닫으면 테두리가 되돌아옴).
		-- 머리 위 이름·체력바는 PlayerGui 에 있어서 여기가 아니라 MonsterBarController.StealthAnchor 가 맡음
		v.guis[d] = false
		hush(v, d, not d:GetAttribute("SwingTrail")) -- 검흔(SwingTrails)은 잠깐 켜졌다 꺼지는 것: 다시 켜면 켜진 채 남는다
	end
end

local function smoke(ctx: Kit.Ctx, at: Vector3, count: number, size: number)
	local holder = Kit.holder(ctx, CFrame.new(at), "VanishInk")
	holder.Size = Vector3.new(size * 0.5, size * 0.3, size * 0.5)
	local e = Kit.emitter(ctx, holder, {
		Texture = INK,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Color = ColorSequence.new(SMOKE),
		LightEmission = 0,
		LightInfluence = 0.25,
		Size = seq({ { 0, size * 0.6 }, { 1, size * 1.3 } }),
		Transparency = seq({ { 0, 0.1 }, { 0.6, 0.3 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.5, 0.75),
		Speed = NumberRange.new(1.5, 3.5),
		Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-40, 40),
		Drag = 3,
		Acceleration = Vector3.new(0, 2, 0),
	})
	pcall(function()
		(e :: any).FlipbookStartRandom = false
	end)
	e:Emit(count)
	-- 가장자리 옅은 보라 기운
	local glow = Kit.emitter(ctx, holder, {
		Texture = INK,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Color = ColorSequence.new(VEIL_EDGE),
		LightEmission = 0.6,
		LightInfluence = 0,
		Brightness = 0.6,
		Size = seq({ { 0, size * 0.5 }, { 1, size * 1.1 } }),
		Transparency = seq({ { 0, 0.7 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.4, 0.6),
		Speed = NumberRange.new(1, 2.5),
		Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Rotation = NumberRange.new(0, 360),
		Drag = 3,
	})
	pcall(function()
		(glow :: any).FlipbookStartRandom = false
	end)
	glow:Emit(math.ceil(count * 0.5))
end

-- 사라지거나 다시 나타나는 자리의 연기 (모두에게 보임): 몸 높이의 잉크 연기 + 바닥에 퍼지는 고리
local function puff(name: string, at: Vector3, ignore: { Instance })
	local ctx = Kit.begin(name, 1.2)
	table.insert(ignore, ctx.folder)
	smoke(ctx, at, 10, 5)
	Kit.smokeRing(ctx, Kit.ground(at, ignore), 2.6, { duration = 0.6, count = 6, color = SMOKE, light = 0.6 })
end

local function reveal(character: Model, token: {}?)
	local v = veils[character]
	if not v or (token and v.token ~= token) then
		return
	end
	veils[character] = nil
	for _, c in v.conns do
		c:Disconnect()
	end
	for part in v.parts do
		if part.Parent then
			(part :: any).LocalTransparencyModifier = 0
		end
	end
	for gui, wasOn in v.guis do
		-- OutlineWanted = false: 숨어 있는 동안 꺼지기로 바뀐 테두리 (악명, HighlightHideController 와 같은 약속)
		if wasOn and gui.Parent and gui:GetAttribute("OutlineWanted") ~= false then
			(gui :: any).Enabled = true
		end
	end
	if v.highlight then
		v.highlight:Destroy()
	end
	local dim = v.dim
	if dim then
		local tw = TweenService:Create(dim, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { Brightness = 0, Saturation = 0, Contrast = 0, TintColor = Color3.new(1, 1, 1) })
		tw.Completed:Once(function()
			dim:Destroy()
		end)
		tw:Play()
	end
end

local function veil(character: Model, life: number)
	reveal(character, nil)
	local owner = ownerOf(character)
	local mine = owner == player
	local ally = not mine and owner ~= nil and PartyUtil.areAllies(player, owner)
	local value = if mine then HIDE_MINE elseif ally then HIDE_ALLY else HIDE_OTHER
	local token = {}
	local v: Veil = { token = token, character = character, value = value, parts = {}, guis = {}, conns = {} }
	veils[character] = v
	for _, d in character:GetDescendants() do
		track(v, d)
	end
	table.insert(v.conns, character.DescendantAdded:Connect(function(d)
		track(v, d)
	end))
	table.insert(v.conns, RunService.RenderStepped:Connect(function()
		for part in v.parts do
			if part.Parent then
				(part :: any).LocalTransparencyModifier = value
			else
				v.parts[part] = nil
			end
		end
		-- 다른 컨트롤러가 다시 켜도 꺼 둠 (무기 빛 등)
		for gui in v.guis do
			if gui.Parent then
				hush(v, gui, gui:IsA("Highlight")) -- 은신 중에 켜진 것은 테두리만 되돌린다 (나머지는 잠깐 켜지는 연출)
			end
		end
	end))
	if mine or ally then
		local h = Instance.new("Highlight")
		h.Name = "VanishVeil"
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.FillColor = VEIL_FILL
		h.OutlineColor = VEIL_EDGE
		h.FillTransparency = if mine then 0.45 else 1
		h.OutlineTransparency = if mine then 0.35 else 0.8
		h.Adornee = character
		h.Parent = character
		v.highlight = h
	end
	if mine then
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "VanishDim"
		cc.Parent = Lighting
		TweenService:Create(cc, TweenInfo.new(0.25, Enum.EasingStyle.Quad), DIM):Play()
		v.dim = cc
	end
	-- 끝 신호를 못 받아도 몸이 다시 보이게
	task.delay(life, function()
		reveal(character, token)
	end)
end

-- 살짝 대시: 기본 대시(MovementController)와 같은 방식 — 수평 LinearVelocity, 벽에 막히면 바로 멈춤
local DASH_BLOCK_GRACE, DASH_BLOCKED_RATIO = 0.05, 0.5
local function dash(character: Model)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local speed, time = SKILL.dashSpeed or 0, SKILL.dashTime or 0
	if not (humanoid and root) or speed <= 0 or time <= 0 or character:GetAttribute("Rooted") then
		return
	end
	local flat = Vector3.new(1, 0, 1)
	local dir = humanoid.MoveDirection * flat
	if dir.Magnitude < 0.1 then
		dir = root.CFrame.LookVector * flat
	end
	if dir.Magnitude < 1e-3 then
		return
	end
	dir = dir.Unit
	root.CFrame = CFrame.lookAt(root.Position, root.Position + dir)
	local attachment = Instance.new("Attachment")
	attachment.Name = "VanishDash"
	local velocity = Instance.new("LinearVelocity")
	velocity.Attachment0 = attachment
	velocity.RelativeTo = Enum.ActuatorRelativeTo.World
	velocity.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	velocity.MaxAxesForce = Vector3.new(1e5, 0, 1e5) -- 세로는 중력에 맡김
	velocity.VectorVelocity = dir * speed
	velocity.Parent = attachment
	attachment.Parent = root
	local started = os.clock()
	local watch: RBXScriptConnection
	watch = RunService.Heartbeat:Connect(function()
		local t = os.clock() - started
		if not attachment.Parent or t >= time then
			attachment:Destroy()
			watch:Disconnect()
			return
		end
		if t >= DASH_BLOCK_GRACE and root.AssemblyLinearVelocity:Dot(dir) < speed * DASH_BLOCKED_RATIO then
			attachment:Destroy() -- 벽에 막힘
			watch:Disconnect()
		end
	end)
end

local function onCast(payload: any, character: Model)
	local owner = ownerOf(character)
	local mine = owner == player
	local scale = if type(payload.timeScale) == "number" and payload.timeScale > 0 then payload.timeScale else 1
	local delay = (SKILL.castDelay or 0) / scale
	local duration = (if type(payload.duration) == "number" then payload.duration else SKILL.duration or 4) / scale
	if mine then
		local ctx = Kit.begin("Vanish", 1.2, payload.timeScale)
		local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local at = if root then root.Position else payload.origin.Position
		smoke(ctx, Kit.ground(at, { character, ctx.folder }) + Vector3.new(0, 1.2, 0), 9, 4.5)
		Kit.sound(SOUNDS.vanish)
		if payload.timeScale == nil then
			dash(character)
		end
	end
	if delay <= 0 then
		veil(character, duration + 1) -- 같은 프레임에 (남 화면에 대시·빈 틈이 보이지 않게)
	else
		task.delay(delay, function()
			if character.Parent then
				veil(character, duration + 1)
			end
		end)
	end
end

function Vanish.play(payload: any, character: Model)
	local phase = payload.phase
	if phase == nil then
		onCast(payload, character)
	elseif phase == "decoy" then
		-- 분신이 연기로 사라짐 (은신이 끝나거나 분신이 맞았을 때, 모두에게 보임)
		puff("VanishDecoy", payload.origin.Position, {})
	elseif phase == "end" then
		reveal(character, nil)
		-- 다시 나타나는 연기: 내 화면에 보이는 몸 자리에서 (서버 자리는 움직이는 중이면 조금 어긋남).
		-- 은신을 이어 쓰거나(refresh) 캐릭터가 이미 치워졌으면 나타나는 것이 아니므로 없음
		local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and character:IsDescendantOf(workspace) and payload.reason ~= "refresh" then
			puff("VanishReveal", root.Position, { character })
		end
		if ownerOf(character) == player then
			Kit.sound(SOUNDS.reveal)
		end
	end
end

return Vanish
