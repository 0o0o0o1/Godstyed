--!nonstrict
-- Town2 미리 받기: 도착 장면 동안 메시·텍스처를 화면에 크게 보이는 순서로 받음.
-- 맵 물건은 스트리밍 때문에 아직 클라이언트에 없을 수 있어서, 목록(ReplicatedStorage.Town2Preload.List)에 적힌 ID 와 자리로 순서를 정함.
--   목록은 scripts/town2_preload_list.lua 로 Edit 에서 다시 만듦 (맵에 새 메시를 많이 넣었을 때).
-- 겉모습(SurfaceAppearance)·재질(MaterialVariant)은 PreloadAsync 가 받지 않아서 (2026-12-22 시험: 결과 0개), 아주 작은 견본(Looks)을 가려진 화면의 카메라 앞에
--   중요한 순서로 세워 엔진이 받게 함. 장면이 시작되면 땅속으로 옮기고, 끝나면 지움.
-- 순서: 1 트럭과 도착 장면에 보이는 것 → 2 스폰 둘레 → 3 나머지(크게 보이는 것부터, 게임 중 천천히).
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")

local Preload = { done = {}, count = {}, took = {}, failed = 0 }

local UNIT = 20 -- 목록의 자리 단위(스터드)
local SCENE_SIZE, NEAR_SIZE = 0.3, 0.08 -- 장면에 크게 보이는 것(크기/거리)만 먼저, 작게 보이는 것은 장면이 도는 동안
local PHONE_REST = 420 -- 터치 기기는 스폰에서 이 거리 안의 것만 마저 받음 (메모리 아끼기)
local PHONE_MEMORY = 1500 -- 터치 기기에서 메모리(MB)가 이보다 크면 나머지는 그만 받음

local function makeInstance(kind: string, id: string): Instance?
	if kind == "M" then
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.FileMesh
		m.MeshId = "rbxassetid://" .. id
		return m
	elseif kind == "T" then
		local d = Instance.new("Decal")
		d.Texture = "rbxassetid://" .. id
		return d
	end
	return nil
end

-- 견본 세우기: 카메라 앞 5스터드에 촘촘한 격자로 (가림 화면 뒤라 안 보임)
local rack
local function showLooks(items, looks: Instance)
	rack = Instance.new("Folder")
	rack.Name = "Town2PreloadLooks"
	rack.Parent = workspace
	task.spawn(function()
		for i, item in items do
			local src = looks:FindFirstChild(item.id)
			if src and rack.Parent then
				local c = src:Clone()
				local cf = rack:GetAttribute("At") or workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -5)
				c.CFrame = cf * CFrame.new((i - 1) % 20 * 0.2 - 1.9, (i - 1) // 20 * 0.2 - 1, 0)
				c.Parent = rack
			end
			if i % 12 == 0 then
				task.wait()
			end
		end
	end)
end
function Preload.hideLooks(at: Vector3)
	if rack then
		rack:SetAttribute("At", CFrame.new(at))
		for i, c in rack:GetChildren() do
			c.CFrame = CFrame.new(at) * CFrame.new((i - 1) % 20 * 0.2, (i - 1) // 20 * 0.2, 0)
		end
	end
end
function Preload.clearLooks()
	if rack then
		rack:Destroy()
	end
end

-- 나란히 받기: 순서대로 작은 묶음을 나눠 가짐
local function run(name: string, list: { Instance }, workers: number, batch: number, keepGoing: (() -> boolean)?)
	local started, nextAt, alive = os.clock(), 1, workers
	Preload.count[name] = #list
	script.Parent:SetAttribute(name .. "Count", #list) -- 확인용
	for _ = 1, workers do
		task.spawn(function()
			while nextAt <= #list and (not keepGoing or keepGoing()) do
				local part = table.move(list, nextAt, math.min(#list, nextAt + batch - 1), 1, {})
				nextAt += batch
				pcall(ContentProvider.PreloadAsync, ContentProvider, part, function(_, status)
					if status ~= Enum.AssetFetchStatus.Success then
						Preload.failed += 1
					end
				end)
			end
			alive -= 1
			if alive == 0 then
				Preload.took[name] = os.clock() - started
				script.Parent:SetAttribute(name .. "Seconds", Preload.took[name])
				script.Parent:SetAttribute("Failed", Preload.failed)
				Preload.done[name] = true
			end
		end)
	end
end

-- first: 맨 먼저 받을 인스턴스(트럭), focus: { {x, z} } 장면에서 보는 자리, spawnAt: 캐릭터 자리
function Preload.start(first: { Instance }, focus: { { number } }, spawnAt: Vector3)
	local folder = ReplicatedStorage:WaitForChild("Town2Preload", 10)
	if not folder then
		Preload.done.scene, Preload.done.spawn, Preload.done.rest = true, true, true
		return
	end
	local list = require(folder:WaitForChild("List"))
	local looks = folder:WaitForChild("Looks")
	local scene, near, rest = {}, {}, {}
	for line in string.gmatch(list, "[^\n]+") do
		local kind, id, places = string.match(line, "^(%u)|([^|]+)|(.*)$")
		if kind then
			local seen, spawnSize, spawnDist, uses = 0, 0, math.huge, 0
			for size, x, z in string.gmatch(places, "(%d+),(-?%d+),(-?%d+)") do
				local px, pz = tonumber(x) * UNIT, tonumber(z) * UNIT
				local s = tonumber(size)
				uses += 1
				for _, f in focus do
					seen = math.max(seen, s / math.max(math.sqrt((px - f[1]) ^ 2 + (pz - f[2]) ^ 2), s * 0.6, 14))
				end
				local d = math.sqrt((px - spawnAt.X) ^ 2 + (pz - spawnAt.Z) ^ 2)
				spawnSize = math.max(spawnSize, s / math.max(d, s * 0.6, 14))
				spawnDist = math.min(spawnDist, d)
			end
			local item = { kind = kind, id = id, dist = spawnDist }
			local common = 1 + math.log(uses + 1) * 0.12 -- 여러 곳에 쓰이는 것을 조금 먼저
			if kind == "V" or seen > SCENE_SIZE then
				item.score = if kind == "V" then 99 else seen * common
				table.insert(scene, item)
			elseif math.max(seen, spawnSize) > NEAR_SIZE then
				item.score = math.max(seen, spawnSize) * common
				table.insert(near, item)
			else
				item.score = math.max(seen, spawnSize) * common
				table.insert(rest, item)
			end
		end
	end
	local phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	local function build(items, filter)
		table.sort(items, function(a, b)
			return a.score > b.score
		end)
		local out = {}
		for _, item in items do
			if not filter or filter(item) then
				local inst = makeInstance(item.kind, item.id)
				if inst then
					table.insert(out, inst)
				end
			end
		end
		return out
	end
	-- 견본은 장면·스폰 둘레 것만, 크게 보이는 순서로
	local shown = {}
	for _, group in { scene, near } do
		local mine = {}
		for _, item in group do
			if item.kind == "L" or item.kind == "V" then
				table.insert(mine, item)
			end
		end
		table.sort(mine, function(x, y)
			return x.score > y.score
		end)
		table.move(mine, 1, #mine, #shown + 1, shown)
	end
	script.Parent:SetAttribute("LooksCount", #shown)
	showLooks(shown, looks)
	local a, b = build(scene), build(near)
	for i, inst in first do
		table.insert(a, i, inst)
	end
	run("scene", a, 6, 6)
	task.spawn(function()
		while not Preload.done.scene do
			task.wait(0.05)
		end
		run("spawn", b, 6, 6)
		while not Preload.done.spawn do
			task.wait(0.1)
		end
		run("rest", build(rest, phone and function(item)
			return item.dist < PHONE_REST
		end or nil), 2, 4, function()
			task.wait(0.03) -- 게임 중에는 천천히
			return not phone or Stats:GetTotalMemoryUsageMb() < PHONE_MEMORY
		end)
	end)
end

return Preload
