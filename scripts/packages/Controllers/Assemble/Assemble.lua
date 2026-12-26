--!nonstrict
-- 공장 보스(The Foreman) 등장: "고철이 모여 조립" (2026-12-26 사용자 선택). BossEventConfig.PROFILES[id].style == "assemble" 일 때 BossEventController 가 부른다.
--   ① 0 ~ CUT      내 시점: 땅이 떨림 → 암전
--   ② CUT ~ 5.0    마당의 쓰러진 크레인·고철이 덜덜 떨리고(안에서 누가 두드림) 끌려와 발·다리·골반이 붙음
--   ③ 5.0 ~ 9.0    운전실이 솟구쳐 떨어져 박힘 → 붐과 갈고리가 비틀려 붙음 → 사람 팔이 옆창을 뚫고 나와 확성기가 손에 녹아 붙음
--   ④ 9.0 ~ HERO   정적. 막힌 앞창을 안에서 두드리다 철판이 뜯겨 나가고, 안전모와 주황 눈빛의 얼굴이 밀고 나옴
--   ⑤ HERO ~ BACK  진짜 보스로 컷, 확성기 사이렌 + 이름 카드 / BACK ~ DONE 암전하고 내 시점으로
-- 자식: Body(몸·고철 움직임) Fx(불꽃·먼지·소리) Stage(카메라·이름 카드) Scrap(고철 메쉬 12개, 저장소 scripts/crane_scrap.py)
-- 보스 메쉬는 서버가 BEAM 에 땅속에 만든 보스에서 복제한다. 진짜 보스는 HERO 까지 내 화면에서 숨김. 정리는 cleanup 하나.

local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config.BossEventConfig)
local LightingConfig = require(ReplicatedStorage.Shared.Config.LightingConfig)
local Body = require(script.Body)
local Fx = require(script.Fx)
local Stage = require(script.Stage)

local ATTR = Config.ATTR
local BIND = "BossEventAssembleCamera"
local COVER_IN, COVER_AT = 0.5, 0.35 -- CUT 이 시간 전부터 암전 / 다 어두워져 카메라를 마당으로
local BACK_FADE, BACK_HOLD = 0.15, 0.5
local AMBIENT = Color3.fromRGB(222, 211, 194) -- 밤에도 고철 재질이 읽히는 바탕 밝기 (낮에는 원래 값이 더 밝으면 그대로)
local OUTDOOR = Color3.fromRGB(255, 243, 224)
local MIN_MESHES = 40 -- 보스 메쉬가 이만큼 와야 복제 (48개)
local LATE = 2.4 -- 보스가 늦게 오면 여기까지 암전한 채 기다림

local player = Players.LocalPlayer
local Assemble = {}

local function create(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		(inst :: any)[k] = v
	end
	inst.Parent = parent
	return inst
end
local function tween(inst: Instance, time: number, props, style: Enum.EasingStyle?)
	local tw = TweenService:Create(inst, TweenInfo.new(time, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end
local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function preload(list)
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, list)
	end)
end
-- 고철과 보스 그림을 미리 받아 둠. Skin = 보스 메쉬 사본(그림 받기용, 화면에 안 나옴) — 보스는 출현 때에야 클라이언트로 오므로
local function preloadAll()
	local list = {}
	for _, n in { "Scrap", "Skin" } do
		table.insert(list, script:FindFirstChild(n))
	end
	preload(list)
end
if Config.enabledHere() or RunService:IsStudio() then
	preloadAll()
end

-- api: BossEventController 가 넘겨 주는 것 { eventTime, letterbox, hideHud, holdCharacter, bossModel }
function Assemble.run(api, pos: Vector3, profile)
	local T = profile.T
	local camera = workspace.CurrentCamera
	local savedCf, savedFov = camera.CFrame, camera.FieldOfView
	local U = Vector3.yAxis
	local face = workspace:GetAttribute(ATTR.FACE)
	if typeof(face) ~= "Vector3" or face.Magnitude < 0.1 then
		local d = Vector3.new(savedCf.Position.X - pos.X, 0, savedCf.Position.Z - pos.Z)
		face = if d.Magnitude > 1 then d.Unit else Vector3.new(0, 0, -1)
	end
	local L = Vector3.new(face.X, 0, face.Z).Unit
	local R = L:Cross(U).Unit
	local F = pos

	preloadAll() -- 이미 받았으면 바로 끝남
	local st = { cancelled = false, trauma = 0, punch = 0 }
	local root = create("Folder", { Name = "BossEventFx" }, camera) -- GamePauseController 가 이 폴더는 멈추지 않음
	local temp = create("Folder", { Name = "Temp" }, root)
	local lb = api.letterbox()
	local hidden, release = {}, nil
	local model, body, fx, stage, realRoot = nil, nil, nil, nil, nil
	local muted, realParts = {}, {}
	local roarTrack = nil
	local headLight = nil

	-- 가림·땅 재기 (연출 효과·캐릭터·적 제외)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = { root }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(ignore, p.Character)
		end
	end
	local enemies = workspace:FindFirstChild("Enemies")
	if enemies then
		table.insert(ignore, enemies)
	end
	params.FilterDescendantsInstances = ignore
	local groundParams = RaycastParams.new()
	groundParams.FilterType = Enum.RaycastFilterType.Exclude
	groundParams.FilterDescendantsInstances = ignore
	groundParams.RespectCanCollide = true
	local function groundAt(at: Vector3): number
		-- 보스 바닥에서 위아래 6 안의 땅만 (지붕·구덩이는 무시)
		local hit = workspace:Raycast(Vector3.new(at.X, F.Y + 6, at.Z), Vector3.new(0, -12, 0), groundParams)
		return if hit then hit.Position.Y else F.Y
	end

	-- 소리·음악
	local sounds = {}
	for _, info in profile.sounds do
		table.insert(sounds, { info = info, sound = create("Sound", { SoundId = info.id, Volume = info.volume, PlaybackSpeed = info.speed or 1, Looped = info.loop == true }, lb.gui) })
	end
	local music = profile.music
	local musicSound = create("Sound", { Name = "BossEventMusic", SoundId = music.id, Volume = 0 }, SoundService)
	musicSound.Ended:Once(function()
		musicSound:Destroy()
	end)
	task.delay(40, function()
		if musicSound.Parent then
			musicSound:Destroy()
		end
	end)
	local musicStarted = false

	local title = Stage.title(lb.gui, string.upper(workspace:GetAttribute(ATTR.NAME) or "BOSS"), profile.kicker or "BOSS", profile.tagline or "")
	tween(lb.top, 0.6, { Size = UDim2.fromScale(1, 0.1) }, Enum.EasingStyle.Quart)
	tween(lb.bottom, 0.6, { Size = UDim2.fromScale(1, 0.1) }, Enum.EasingStyle.Quart)

	-- 밝기 (중립색). 카메라가 멀리 건너뛰면 2~3초 동안 새 자리의 조명이 안 먹으므로(2026-12-26 녹화) 바탕은 Ambient 로 올리고,
	--   앞·뒤 보조 조명은 팔 샷으로 바뀌는 컷에서 켠다 (한 샷 안에서 갑자기 밝아지지 않게)
	local savedAmbient = { Ambient = Lighting.Ambient, OutdoorAmbient = Lighting.OutdoorAmbient }
	-- 되돌릴 값: 보스가 나오면 밤으로 바뀌는 중(LightingController Tween)일 수 있어, 시작 때 값이 아니라 지금 낮밤의 값
	local function usual(k: string): Color3
		local mood = LightingConfig[Lighting:GetAttribute("DayPhase") or ""]
		local v = mood and mood.Lighting and mood.Lighting[k]
		return if v then LightingConfig.placeValue("Lighting", k, v) else savedAmbient[k]
	end
	local bright, lighting = false, Lighting :: any
	local function setBright(on: boolean)
		if on or bright then
			for k in savedAmbient do
				local v = usual(k)
				local want = if k == "Ambient" then AMBIENT else OUTDOOR
				lighting[k] = if on then Color3.new(math.max(v.R, want.R), math.max(v.G, want.G), math.max(v.B, want.B)) else v
			end
		end
		bright = on
	end
	local keys = {}
	local function spot(from: Vector3, to: Vector3, color: Color3, angle: number, range: number, power: number)
		local p = create("Part", { Name = "Key", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.new(0.2, 0.2, 0.2), CFrame = CFrame.lookAt(from, to) }, temp)
		table.insert(keys, { light = create("SpotLight", { Color = color, Face = Enum.NormalId.Front, Angle = angle, Range = range, Brightness = 0.02, Shadows = false }, p), power = power })
	end
	spot(F + L * 24 - R * 13 + U * 21, F + U * 7, Color3.fromRGB(255, 238, 216), 95, 60, 0.45)
	spot(F - L * 22 + R * 12 + U * 23, F + U * 9, Color3.fromRGB(190, 212, 245), 95, 60, 1.3)

	local function shake(x: number)
		st.trauma = math.max(st.trauma, math.clamp(x, 0, 1))
	end

	local function setReal(hide: boolean)
		for _, p in realParts do
			if p.Parent then
				p.LocalTransparencyModifier = if hide then 1 else 0
			end
		end
	end

	-- 보스가 오면 복제해 마당에 흩어 둠
	local function build()
		local m = api.bossModel()
		local depth = workspace:GetAttribute(ATTR.DEPTH) or 0
		local hrp = m and m:FindFirstChild("HumanoidRootPart")
		if not hrp or depth <= 0 then
			return
		end
		local count = 0
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") and p.Name:find("__", 1, true) then
				count += 1
			end
		end
		if count < MIN_MESHES then
			return
		end
		if count ~= st.count then
			st.count, st.countAt = count, os.clock() -- 아직 들어오는 중일 수 있음
			return
		end
		if os.clock() - st.countAt < 0.12 then
			return
		end
		local under = hrp.Position.Y < F.Y - depth * 0.3
		local final = if under then hrp.CFrame + Vector3.new(0, depth, 0) else hrp.CFrame
		model, realRoot = m, hrp
		m:SetAttribute("FxHidden", true)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(realParts, d)
			elseif d:IsA("Sound") then
				table.insert(muted, { sound = d, volume = d.Volume }) -- 몸이 다 붙기 전에 으르렁거리지 않게 (ForemanFX)
				d.Volume = 0
			end
		end
		setReal(true)
		body = Body.new({ model = m, hrp = final, F = F, L = L, R = R, parent = temp, groundAt = groundAt, scrap = script:FindFirstChild("Scrap"), cut = T.CUT })
		fx = Fx.new({ parent = temp, gui = lb.gui, F = F, L = L, R = R, model = m })
		st.final = final
		local head = body.limbs0.Head
		stage = Stage.new({ F = F, L = L, R = R, camera = camera, params = params, T = T, body = body, scale = body.s, headY = head.Position.Y - F.Y - 0.35 * body.s })
		body.o.plateSide = 1
		body:update(math.min(api.eventTime(), T.CUT))
		preload({ temp })
		-- 사이렌 동작 (진짜 보스)
		local animator = m:FindFirstChildWhichIsA("Animator", true)
		if animator and profile.roarAnim then
			roarTrack = animator:LoadAnimation(create("Animation", { AnimationId = profile.roarAnim }))
			roarTrack.Priority = Enum.AnimationPriority.Action2
			roarTrack:GetMarkerReachedSignal(profile.roarMarker or "Roar"):Connect(function()
				if st.cancelled then
					return
				end
				shake(1)
				st.punch, st.roarUntil = -8, api.eventTime() + 1.0
				local mega = m:FindFirstChild("LeftHand__Mega")
				local mouth = mega and mega:FindFirstChild("MegaMouth")
				for name, n in { SoundWave = 6, WaveDust = 26 } do
					local e = mouth and mouth:FindFirstChild(name)
					if e and e:IsA("ParticleEmitter") then
						e:Emit(n)
					end
				end
			end)
		end
	end

	local function cleanup()
		pcall(RunService.UnbindFromRenderStep, RunService, BIND)
		if roarTrack then
			roarTrack:Stop(0.3)
		end
		if model and model.Parent then
			model:SetAttribute("FxHidden", nil)
			setReal(false)
		end
		for _, m in muted do
			if m.sound.Parent then
				m.sound.Volume = m.volume
			end
		end
		setBright(false)
		camera.CameraType = Enum.CameraType.Custom
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if hum then
			camera.CameraSubject = hum
		end
		camera.FieldOfView = savedFov
		if release then
			release()
		end
		for _, g in hidden do
			if g.Parent then
				g.Enabled = true
			end
		end
		if headLight then
			headLight:Destroy()
		end
		root:Destroy()
		lb.gui:Destroy()
	end

	local phase = {}
	local function once(name: string, t: number, now: number, fn)
		if not phase[name] and now >= t then
			phase[name] = true
			fn()
		end
	end

	-- 조각이 부딪히고 박히는 순간들
	local function events(now: number)
		local center = F + U * 9
		for _, u in body.units do
			local d = u.d
			if now >= u.t0 and now < u.t1 + 0.3 and u.cf then
				local x = (now - u.t0) / (u.t1 - u.t0)
				if d.w >= 0.7 then
					local g = u.cf.Position
					local away = Vector3.new(u.rest.X - F.X, 0, u.rest.Z - F.Z)
					fx:drag(d.id, Vector3.new(g.X, groundAt(g) + 0.3, g.Z), if away.Magnitude > 0.1 then away.Unit else L, x > 0.05 and x < 0.46, d.w)
				end
			end
			once("go" .. d.id, u.t0, now, function()
				if d.w >= 0.9 then
					fx:play(if d.chain then "ChainRattle" else "HitClang", 0.5, 0.45 + 0.1 * math.random(), 0, 0.9)
				end
			end)
			once("hit" .. d.id, u.t1, now, function()
				local from = u.rest.Position - u.cf.Position
				local flat = Vector3.new(from.X, 0, from.Z)
				local dir = if d.drop then U else (if flat.Magnitude > 0.1 then flat.Unit else U)
				local at = u.cf.Position + (if d.drop then -U * u.main.size.Y * 0.4 else dir * 0.8) + L * 1.2
				fx:hit(now, at, dir + L * 0.5, d.w, d.foot)
				shake(0.28 + 0.36 * d.w)
				st.punch = math.max(st.punch, 1.5 * d.w)
				if d.cab then
					shake(1)
					st.punch = 7
					local c = camera.CFrame.Position - F
					fx:wall(now, Vector3.new(c.X, 0, c.Z).Unit)
					fx:play("Smash", 1.4, 0.55)
					fx:play("GlassBreak", 0.6, 0.7)
				elseif d.chain then
					fx:play("HookHit", 1.1, 0.7)
					fx:play("ChainRattle", 1, 0.7, 0, 1.2)
				elseif d.arm then
					fx:play("Static", 0.9, 0.8, 0, 0.7)
				end
			end)
			once("weld" .. d.id, u.t1 + Body.WRENCH * 0.8, now, function()
				local out = u.cf.Position - Vector3.new(F.X, u.cf.Position.Y, F.Z)
				local dir = (L + (if out.Magnitude > 0.5 then out.Unit * 0.7 else Vector3.zero)).Unit
				local at = (if body.limbs[d.limb] then body.limbs[d.limb].Position:Lerp(u.cf.Position, 0.4) else u.cf.Position) + dir * math.min(u.main.size.X, u.main.size.Z) * 0.45
				if d.cab then
					at = F + U * (3.19 - 0.6) * body.s + L * 1.6 * body.s * 0.6
				end
				fx:weldAt(now, at, dir, d.w, 0.35 + 0.3 * d.w)
				shake(0.2 + 0.2 * d.w)
			end)
		end
		for i, e in body.extras do
			if e.hit then
				once("ex" .. i, e.t1, now, function()
					fx:hit(now, e.at.Position + L * 0.5, e.at.Position - center, 0.35)
					shake(0.22)
				end)
				once("fall" .. i, e.t1 + e.fall, now, function()
					fx:play("HitClang", 0.3, 0.9 + math.random() * 0.4)
				end)
			end
		end
		for i, t in Body.BANGS do
			once("bang" .. i, t, now, function()
				fx:play("Smash", if i <= 3 then 0.5 + 0.1 * i else 0.9, 0.9 + 0.05 * i, 0, 0.5)
				shake(if i <= 3 then 0.2 else 0.42)
				local at = if i <= 3 then body.by.Cab.cf.Position else (body.plateCf and body.plateCf.Position or center)
				local s = fx.spots[fx.next]
				s.part.CFrame = CFrame.lookAt(at, at + L)
				s.dust:Emit(if i <= 3 then 2 else 1)
				if i > 3 then
					fx:burst(at - U * 1.5, L - U * 0.5, 6, 22, 0.8)
				end
			end)
		end
		once("armOut", Body.ARM_OUT, now, function()
			local at = F - R * 1.25 * body.s + U * 4 * body.s
			fx:hit(now, at, -R, 0.8)
			fx:play("GlassBreak", 1, 1)
			fx:play("Growl1", 0.9, 0.85)
			shake(0.45)
		end)
		once("tear", Body.PLATE_OFF, now, function()
			local at = body.plateCf and body.plateCf.Position or center
			fx:hit(now, at, L, 1.2, false, true)
			fx:burst(at + U * 2, R - U * 0.2, 10, 30, 0.6)
			fx:play("Smash", 1.3, 0.8)
			fx:play("Growl2", 1.2, 0.62)
			shake(0.85)
			st.punch = 6
		end)
		once("eyes", Body.EYES, now, function()
			fx:play("Static", 0.6, 0.7, 0, 0.8)
		end)
		-- 눈빛: 깜빡이다 켜져 얼굴을 비춤
		if now >= Body.EYES and not body.gone then
			local u = now - Body.EYES
			local k = if u < 0.34 then (if math.noise(u * 47, 3) > -0.05 then 0.65 else 0.05) * smooth(u / 0.1) else 1 + 0.12 * math.noise(now * 7, 4)
			body:setEyes(k)
			if not headLight then
				local p = create("Part", { Name = "EyeLight", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.new(0.2, 0.2, 0.2) }, temp)
				st.eyeLight = create("PointLight", { Color = Color3.fromRGB(255, 132, 48), Range = 9, Brightness = 0, Shadows = false }, p)
				headLight = p
			end
			if body.headCf then
				headLight.CFrame = body.headCf * CFrame.new(-0.14 * body.s, -0.45 * body.s, -1.95 * body.s)
			end
			st.eyeLight.Brightness = 1.6 * k
		end
		-- 다 붙은 몸에서 떨어지는 불씨
		fx.drip = if now > 3.9 and now < T.HERO + 1.6 then 5 else 0
		-- 떨리는 마당의 쇳가루
		fx.grit.Rate = if now > T.CUT - 0.3 and now < 4.6 then 130 * (0.35 + 0.65 * smooth((now - T.CUT) / 1.2)) * (1 - smooth((now - 3.83) / 0.75)) else 0
	end

	-- 진짜 보스로 바꾸기: HERO 컷과 같은 프레임. 서버가 제자리로 옮긴 것이 늦으면 내 화면에서 옮김
	local function swap(now: number)
		if (realRoot.Position - st.final.Position).Magnitude > 1.5 then
			model:PivotTo(st.final * realRoot.CFrame:ToObjectSpace(model:GetPivot()))
		end
		body:dropBoss()
		setReal(false)
		st.shown = true
		if headLight then
			headLight.Parent = nil
			headLight = nil
		end
	end

	local lastNow = api.eventTime()
	local function step()
		local now = api.eventTime()
		if st.cancelled then
			return
		end
		local dt = math.clamp(now - lastNow, 0, 0.1)
		lastNow = now

		if not body and now < T.HERO then
			build()
		end
		if model and not st.shown then
			setReal(true)
		end
		if phase.hold and now >= (st.nextHide or 0) then
			st.nextHide = now + 0.1
			for _, g in api.hideHud() do
				table.insert(hidden, g)
			end
		end

		-- 소리·음악 (얼굴이 나오기 전엔 숨을 죽임)
		if not musicStarted and now >= music.at then
			musicStarted = true
			musicSound.TimePosition = music.start + math.max(0, now - music.at)
			musicSound:Play()
		end
		if musicStarted and musicSound.Parent then
			local duck = smooth((now - 5.62) / 0.25) * (1 - smooth((now - Body.PLATE_OFF + 0.03) / 0.12))
			musicSound.Volume = music.volume * smooth((now - music.at) / music.fadeIn) * (1 - 0.72 * duck)
		end
		for _, s in sounds do
			if not s.played and now >= s.info.at and now < s.info.at + 1 then
				s.played = true
				s.sound.TimePosition = s.info.start or 0
				s.sound:Play()
			end
			if s.info.stop and not s.stopped and now >= s.info.stop then
				s.stopped = true
				tween(s.sound, 0.6, { Volume = 0 })
			end
		end

		once("hold", 0, now, function()
			hidden = api.hideHud()
			release = api.holdCharacter()
			camera.CameraType = Enum.CameraType.Scriptable
		end)
		local coverAt, backAt = T.CUT - COVER_AT, T.BACK + BACK_FADE
		-- 완전히 어두운 동안 켜고 끔
		if now >= coverAt and now < backAt then
			setBright(true)
		elseif bright then
			setBright(false)
		end
		once("coverIn", T.CUT - COVER_IN, now, function()
			tween(lb.fade, COVER_IN - COVER_AT, { BackgroundTransparency = 0 }, Enum.EasingStyle.Linear)
		end)
		-- 밝아지기: 보스 조각이 마당에 놓인 뒤에만
		if not phase.cut and now >= T.CUT then
			if body or now >= LATE then
				phase.cut = true
				tween(lb.fade, 0.16, { BackgroundTransparency = 1 }, Enum.EasingStyle.Linear)
			end
		end

		once("armShot", stage and stage.armAt or math.huge, now, function()
			fx:clearWalls() -- 옆에서 보면 먼지 벽이 화면을 가림 (컷과 같은 프레임)
		end)
		-- 창판 클로즈업 컷과 같은 프레임. 엔진은 카메라가 멀리 옮겨 간 자리의 조명을 3~5초 늦게 그려서, 더 일찍 켜면 컷 중간에 번쩍 켜진다
		once("keys", if stage then 5.7 else math.huge, now, function()
			for _, k in keys do
				k.light.Brightness = k.power
			end
		end)
		if body and now < backAt then
			body:update(math.max(now, T.CUT - 0.4))
			if now >= T.CUT - 0.3 then
				events(now)
			end
			fx:step(now, dt)
		end
		-- 사이렌은 컷 조금 전에 숨은 채 시작해 컷에서 이미 움직이고 있음
		once("roar", T.HERO - 0.12, now, function()
			if roarTrack then
				roarTrack:Play(0, 1, 1)
			end
		end)
		if body and not st.shown and now >= T.HERO then
			swap(now)
		end
		if st.roarUntil and now < st.roarUntil then
			shake(0.55)
		end
		once("titleBar", T.HERO, now, function()
			setReal(false)
			tween(lb.bottom, 0.35, { Size = UDim2.fromScale(1, Stage.TITLE_BAR) }, Enum.EasingStyle.Quart)
		end)
		once("title", T.TITLE, now, title.show)
		once("back", T.BACK, now, function()
			title.hide(BACK_FADE)
			tween(lb.fade, BACK_FADE, { BackgroundTransparency = 0 }, Enum.EasingStyle.Linear)
		end)
		once("backCut", backAt, now, function()
			lb.fade.BackgroundTransparency = 0
			lb.top.Size, lb.bottom.Size = UDim2.fromScale(1, 0), UDim2.fromScale(1, 0)
			st.trauma, st.punch = 0, 0
			temp:ClearAllChildren() -- 남은 고철은 암전 뒤에서 치움
		end)
		once("backShow", T.BACK + BACK_HOLD, now, function()
			tween(lb.fade, math.max(0.1, T.DONE - T.BACK - BACK_HOLD - 0.04), { BackgroundTransparency = 1 }, Enum.EasingStyle.Sine)
		end)

		---------------- 카메라
		if not phase.hold then
			if fx then
				fx:warm(camera.CFrame)
			end
			return
		end
		st.trauma = math.max(0, st.trauma - dt * 1.5)
		st.punch *= math.exp(-dt * 7)
		local eye, look, fov, roll
		if now < coverAt or now >= backAt or not (stage or st.eye) then
			-- 내 시점. 처음엔 땅 울림이 점점 커짐
			local k = if now < coverAt then math.clamp(now / coverAt, 0, 1) else 0
			eye = savedCf.Position
			look = eye + savedCf.LookVector * 50
			fov, roll = savedFov - 5 * smooth(k), 0
			if now < coverAt then
				st.trauma = math.max(st.trauma, 0.15 + 0.5 * k)
			end
		else
			eye, look, fov, roll = stage:camera(now, dt)
		end
		if fx then
			fx:warm(if now < T.CUT then CFrame.lookAt(eye, look) else nil)
		end
		local s = st.trauma * st.trauma
		local n1, n2, n3 = math.noise(now * 22, 1), math.noise(now * 22, 2), math.noise(now * 22, 3)
		-- 손으로 든 듯한 아주 작은 흔들림 + 충격
		local h1, h2 = math.noise(now * 0.9, 11) * 0.006, math.noise(now * 0.8, 17) * 0.006
		local cf = CFrame.lookAt(eye + Vector3.new(n1, n2, n3) * 0.7 * s, look, U)
		cf *= CFrame.Angles(n1 * 0.045 * s + (if now >= coverAt and now < backAt then h1 else 0), n2 * 0.045 * s + (if now >= coverAt and now < backAt then h2 else 0), roll + n3 * 0.05 * s)
		camera.CFrame = cf
		camera.FieldOfView = math.clamp(fov + st.punch, 20, 100)
	end

	local ok, err = pcall(function()
		RunService:BindToRenderStep(BIND, Enum.RenderPriority.Last.Value, function()
			local fine, e = pcall(step)
			if not fine then
				warn("[BossEvent.Assemble] " .. tostring(e))
				st.cancelled = true
			end
		end)
		while not st.cancelled and api.eventTime() < T.DONE do
			task.wait()
		end
	end)
	st.cancelled = true
	cleanup()
	if not ok then
		error(err, 0)
	end
end

return Assemble
