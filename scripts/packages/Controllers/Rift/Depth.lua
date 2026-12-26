--!nonstrict
-- 보스 등장 "차원 균열"의 깊이 (2026-12-26). 틈 속이 그림 한 장이라 평평해 보이던 것을 고침.
--   틈 판(RiftSheet) 위에 겹을 쌓되, 겹마다 "판 뒤 몇 스터드에 있다"고 치고 카메라 눈에서 본 자리로 줄이고 밀어 그림 → 카메라가 움직이면 서로 어긋남(시차)
--   판을 뚫지 않는 까닭: 틈 속은 불투명해야 판 뒤의 보스가 가려지고, 진짜 뒤에 판을 세우면 옆에서 볼 때 틈 밖으로 삐져나옴
--   아래부터: 검은 바탕(원래 시트를 어둡게) < Far 불빛 < Wall3 < Wall2 < Wall1 찢긴 벽 < 가장자리(RiftRim, 틈 속이 투명)
--   빨려 드는 불씨 = 같은 방식의 작은 그림(깊이에 따라 앞 벽에 가려짐), 쇳조각 = 진짜 메시를 판 바로 앞에 놓고 깊이만큼 줄임
-- 그림: 저장소 scripts/vfx_boss_rift_depth.py, vfx_boss_rift.py(mode="rim"). 그룹 소유, exports/texture_ids.json BossRiftDepth. 깊이 값은 스크립트의 WALLS 와 같아야 함
-- 그림이 하나라도 덜 왔으면 예전 한 장으로 열리고, 다 오면 0.5초에 걸쳐 깊은 모습으로 스며듦 (mix)

local RunService = game:GetService("RunService")

local Depth = {}
Depth.__index = Depth

local PW, PH = 27.6, 31.8 -- 시트를 그린 판 크기 (스터드, RIFT_SIZE 23x30 기준)
local RIM_OPEN = "rbxassetid://74012320111629"
local RIM_LOOP = "rbxassetid://107745274487193"
local LAYERS = {
	{ name = "Far", image = "rbxassetid://94219560508738", depth = 30, z = 3, phase = 0.4 },
	{ name = "Wall3", image = "rbxassetid://118627578525944", depth = 16, z = 5, phase = 2.1 },
	{ name = "Wall2", image = "rbxassetid://86930487167098", depth = 8, z = 7, phase = 3.3 },
	{ name = "Wall1", image = "rbxassetid://83057949974661", depth = 3, z = 9, phase = 1.2 },
}
Depth.IMAGES = { RIM_OPEN, RIM_LOOP, LAYERS[1].image, LAYERS[2].image, LAYERS[3].image, LAYERS[4].image }
local CELL = 512 -- 2x2 칸, 반복 4칸
local LOOP = 5.2 -- 한 바퀴 (초)
local CLAMP_X, CLAMP_Y = 7.5, 11 -- 눈이 옆·위로 벗어난 정도의 한계: 더 어긋나면 안쪽 겹이 틈 밖으로 새 나감
local BASE = Color3.fromRGB(30, 22, 24) -- 바탕으로 깔 원래 시트 색
local WHITE = Color3.new(1, 1, 1)

-- 틈 윤곽: 가운데 (0.2, -3) 에서 32방향 반지름 (스터드, 오른쪽부터 반시계)
local MID = Vector2.new(0.2, -3)
local OUTLINE = { 6.5, 7.5, 7.4, 6.8, 6.9, 8.9, 11.6, 12.9, 13.8, 13.4, 11.8, 11.4, 9.8, 6.7, 6.0, 5.5, 5.9, 7.1, 8.2, 8.0, 7.5, 11.5, 11.5, 13.1, 12.9, 13.2, 12.9, 7.4, 6.6, 6.3, 6.1, 6.7 }

local EMBERS = 52
local SHARDS = 14
local SHARD_NAMES = { "Scrap1", "Scrap2", "Scrap3", "Bolt" }

local serial = 0

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end

local function smooth(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end

local function outline(a: number): number
	local f = (a / (2 * math.pi) % 1) * #OUTLINE
	local i = math.floor(f)
	local p, q = OUTLINE[i % #OUTLINE + 1], OUTLINE[(i + 1) % #OUTLINE + 1]
	return p + (q - p) * (f - i)
end

local function label(gui: Instance, name: string, image: string, z: number, cell: number)
	local l = Instance.new("ImageLabel")
	l.Name = name
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(0.5, 0.5)
	l.Size = UDim2.fromScale(1, 1)
	l.Image = image
	l.ImageRectSize = Vector2.new(cell, cell)
	l.ImageTransparency = 0.99 -- 거의 투명하게 그려 두어 그림을 붙들어 둠
	l.ZIndex = z
	l.Parent = gui
	return l
end

-- r = buildRift 의 표, gui = RiftSheet, spark = 불티 시트(4x4, 칸마다 다른 모양), shard(name, scale) = 쇳조각 하나 만들기 (없으면 nil)
function Depth.new(r, gui: SurfaceGui, spark: string, shard)
	local self = setmetatable({ r = r, on = false, mix = 0, alpha = 0, layers = {}, embers = {}, shards = {}, makeShard = shard, s = r.W / 23, last = os.clock() }, Depth)
	self.rimOpen = label(gui, "RimOpen", RIM_OPEN, 11, 256)
	self.rimA = label(gui, "RimA", RIM_LOOP, 11, 256)
	self.rimB = label(gui, "RimB", RIM_LOOP, 12, 256)
	for _, info in LAYERS do
		table.insert(self.layers, { info = info, a = label(gui, info.name .. "A", info.image, info.z, CELL), b = label(gui, info.name .. "B", info.image, info.z, CELL) })
	end
	for i = 1, EMBERS do
		local l = label(gui, "Ember", spark, 10, 256)
		l.ImageRectOffset = Vector2.new((i % 4) * 256, (i // 4 % 4) * 256)
		l.ImageTransparency = 1
		self.embers[i] = { label = l, wait = i / EMBERS * 1.6 }
	end
	serial += 1
	local bind = "BossEventRiftDepth" .. serial
	-- 카메라가 정해진 뒤 같은 프레임에 맞춤 (앞에서 하면 흔들릴 때 한 프레임씩 떨림)
	RunService:BindToRenderStep(bind, Enum.RenderPriority.Last.Value + 1, function()
		local ok, err = pcall(self.step, self)
		if not ok then
			warn("[BossEvent.Rift] Depth: " .. tostring(err))
			RunService:UnbindFromRenderStep(bind)
			self:off()
		end
	end)
	r.root.Destroying:Once(function()
		RunService:UnbindFromRenderStep(bind)
	end)
	return self
end

function Depth:ready(): boolean
	if not (self.rimOpen.IsLoaded and self.rimA.IsLoaded and self.rimB.IsLoaded) then
		return false
	end
	for _, l in self.layers do
		if not (l.a.IsLoaded and l.b.IsLoaded) then
			return false
		end
	end
	return true
end

-- 오류가 나면 예전 한 장으로
function Depth:off()
	self.on = false
	local r = self.r
	r.fbOpen.ImageColor3, r.fbA.ImageColor3, r.fbB.ImageColor3 = WHITE, WHITE, WHITE
	for _, l in { self.rimOpen, self.rimA, self.rimB } do
		l.ImageTransparency = 1
	end
	for _, l in self.layers do
		l.a.ImageTransparency, l.b.ImageTransparency = 1, 1
	end
	for _, e in self.embers do
		e.label.ImageTransparency = 1
	end
	self:clearShards()
end

function Depth:clearShards()
	for _, s in self.shards do
		s.part:Destroy()
	end
	table.clear(self.shards)
end

-- 틈 판 위 스터드 좌표 (오른쪽 u, 위 v) 와 깊이 d → 판 위 자리와 줄어든 비율
function Depth:project(u: number, v: number, d: number): (number, number, number)
	local k = self.eyeZ / (self.eyeZ + d)
	return self.eyeX + (u - self.eyeX) * k, self.eyeY + (v - self.eyeY) * k, k
end

local function place(l: ImageLabel, x: number, y: number, w: number, h: number)
	l.Position = UDim2.fromScale(0.5 + x / PW, 0.5 - y / PH)
	l.Size = UDim2.fromScale(w / PW, h / PH)
end

function Depth:stepEmbers(dt: number, power: number)
	for _, e in self.embers do
		if e.t == nil then
			e.label.ImageTransparency = 1
			e.wait -= dt
			if e.wait <= 0 and power > 0.5 then
				e.t = 0
				e.life = 1.2 + math.random() * 1.3
				e.a = math.random() * 2 * math.pi
				e.turn = 0.35 + math.random() * 0.75
				e.from = 1.12 + math.random() * 0.3
				e.to = 0.08 + math.random() * 0.4
				e.deep = 20 + math.random() * 10
				e.size = 2.6 + math.random() * 2.8
			end
			continue
		end
		e.t += dt / e.life
		if e.t >= 1 then
			e.t, e.wait, e.px = nil, math.random() * 0.35, nil
			e.label.ImageTransparency = 1
			continue
		end
		local t = e.t
		local a = e.a + e.turn * t * t
		local rad = outline(a) * (e.from + (e.to - e.from) * t ^ 1.15)
		local d = -0.8 + (e.deep + 0.8) * t ^ 2.2
		local x, y, k = self:project(MID.X + math.cos(a) * rad, MID.Y + math.sin(a) * rad, d)
		local l = e.label
		if e.px then
			-- 줄기 머리(그림 위쪽)가 가는 쪽
			l.Rotation = math.deg(math.atan2(x - e.px, y - e.py))
		end
		local long = e.size * k * (0.7 + 0.8 * t)
		place(l, x, y, long, long)
		l.ZIndex = if d > 16 then 4 elseif d > 8 then 6 elseif d > 3 then 8 else 13
		l.ImageColor3 = WHITE:Lerp(Color3.fromRGB(255, 96, 60), t)
		l.ImageTransparency = if e.px then 1 - power * smooth(t / 0.18) * smooth((1 - t) / 0.3) else 1
		e.px, e.py = x, y
	end
end

function Depth:addShard()
	local size = (0.6 + math.random() * 0.8) * self.s
	local part = self.makeShard(SHARD_NAMES[math.random(#SHARD_NAMES)], size)
	if not part then
		self.makeShard = nil
		return
	end
	part.CastShadow = false
	part.Transparency = 1
	table.insert(self.shards, {
		part = part, size = part.Size, color = part.Color, t = 0,
		life = 1.1 + math.random() * 0.7,
		a = math.random() * 2 * math.pi, turn = (math.random() - 0.3) * 0.9,
		from = 1.35 + math.random() * 0.7, to = 0.05 + math.random() * 0.2,
		front = 4 + math.random() * 8,
		spin = CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6),
		rate = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 9,
	})
end

function Depth:stepShards(dt: number, power: number)
	-- 터진 뒤부터 보스가 나오기 전까지만 (보스 몸을 뚫고 지나가지 않게). 이미 날던 것은 끝까지 감
	self.shardWait = (self.shardWait or 0) - dt
	if self.pull and self.makeShard and power > 0.5 and self.shardWait <= 0 and #self.shards < SHARDS then
		self.shardWait = 0.05 + math.random() * 0.06
		self:addShard()
	end
	local cf, s = self.r.cf, self.s
	for i = #self.shards, 1, -1 do
		local h = self.shards[i]
		h.t += dt / h.life
		if h.t >= 1 or power <= 0 then
			h.part:Destroy()
			table.remove(self.shards, i)
			continue
		end
		local t = h.t
		local a = h.a + h.turn * t * t
		local rad = outline(a) * (h.from + (h.to - h.from) * smooth(t / 0.62) ^ 0.8)
		local d = -h.front + (h.front + 26) * t ^ 1.9
		local u, v, k = MID.X + math.cos(a) * rad, math.max(MID.Y + math.sin(a) * rad, -PH / 2 + 1.5), 1
		local z = -d
		if d > -0.4 then
			u, v, k = self:project(u, v, d + 0.4)
			z = 0.4 -- 판 바로 앞에 두고 깊이만큼 줄임
		end
		h.spin *= CFrame.Angles(h.rate.X * dt, h.rate.Y * dt, h.rate.Z * dt)
		h.part.Size = h.size * math.max(k * smooth(t / 0.2), 0.02)
		h.part.CFrame = cf * CFrame.new(-u * s, v * s, -z * s) * h.spin
		h.part.Color = h.color:Lerp(Color3.fromRGB(26, 7, 6), smooth(d / 14))
		h.part.Transparency = 1 - smooth(t / 0.15) * smooth((1 - t) / 0.22) * power
	end
end

function Depth:step()
	local r = self.r
	local now = os.clock()
	local dt = math.clamp(now - self.last, 0, 0.1)
	self.last = now
	local mode = r.fb.mode
	if mode == "hidden" then
		return
	end
	if not self.on then
		if mode == "close" or not self:ready() then
			return
		end
		self.on = true
		self.mix = if mode == "seam" then 1 else 0
	end
	self.mix = math.min(1, self.mix + dt / 0.5)
	local mix = smooth(self.mix)

	-- 바탕은 어둡게, 가장자리는 바탕 시트와 같은 칸
	for _, p in { { r.fbOpen, self.rimOpen }, { r.fbA, self.rimA }, { r.fbB, self.rimB } } do
		p[1].ImageColor3 = WHITE:Lerp(BASE, mix)
		p[2].ImageRectOffset = p[1].ImageRectOffset
		p[2].ImageTransparency = 1 - (1 - p[1].ImageTransparency) * mix
	end

	-- 열릴 때는 틈이 거의 벌어진 뒤 안쪽이 드러나고, 닫힐 때는 틈이 좁아지기 전에 잠김
	local t = now - r.fb.t0
	local wide = 1
	if mode == "open" then
		self.alpha = smooth((t - 0.2) / 0.32)
		wide = 1 - (1 - clamp01(t / 0.5)) ^ 3
	elseif mode == "loop" then
		self.alpha = math.min(1, self.alpha + dt / 0.2)
	elseif mode == "close" then
		self.closeFrom = self.closeFrom or self.alpha
		self.alpha = self.closeFrom * (1 - smooth(t / ((r.fb.dur or 1.2) * 0.28)))
	else
		self.alpha = 0
	end

	local power = self.alpha * mix

	local eye = r.cf:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position) / self.s
	self.eyeX = CLAMP_X * math.tanh(-eye.X / CLAMP_X) -- 판 앞면은 보는 사람의 오른쪽이 -X
	self.eyeY = CLAMP_Y * math.tanh(eye.Y / CLAMP_Y)
	self.eyeZ = math.max(-eye.Z, 6)
	for _, l in self.layers do
		local x, y, k = self:project(0, 0, l.info.depth)
		place(l.a, x, y, PW * k * wide, PH * k)
		place(l.b, x, y, PW * k * wide, PH * k)
		local f = (now / LOOP * 4 + l.info.phase) % 4
		local i = math.floor(f)
		local j = (i + 1) % 4
		l.a.ImageRectOffset = Vector2.new(i % 2 * CELL, i // 2 * CELL)
		l.b.ImageRectOffset = Vector2.new(j % 2 * CELL, j // 2 * CELL)
		l.a.ImageTransparency = math.min(1 - power, 0.99)
		l.b.ImageTransparency = math.min(1 - power * smooth(f - i), 0.99)
	end
	self:stepEmbers(dt, power)
	self:stepShards(dt, power)
end

return Depth
