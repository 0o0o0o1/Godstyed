-- Town2 먼 풍경 가볍게 2차 (2026-12-23): 큰 건물 다섯과, 가까운 것끼리 묶은 길 위 물건(폐차·벽 잔해·가로등·벤치…)에 SLIM 을 켬. 모양·자리는 안 건드림.
-- 쓰는 법 (Edit): _G.LG = { stage = 1 }  → 전부 켜기 (먼저 스스로 되돌린 뒤 다시 묶음 → 여러 번 돌려도 같은 결과)
--                 _G.LG = { stage = 0 }  → 전부 되돌리기 (칸 상자를 풀어 자식을 원래 폴더로, LevelOfDetail 은 LodBefore 로)
--                 고르기: cell = 240 (칸 크기), names = { "Wrecks", ... } (묶을 폴더), bld = false (건물은 안 켬)
-- 칸 = Town2_Props.LodCells.Cell_x_z (Model), 자식마다 속성 LodHome = 원래 폴더 이름.
-- ※ Town2_Props.Wrecks 같은 폴더를 다루는 다른 스크립트(shop_road_place, town2_hill_join …)를 다시 돌리기 전에는 stage 0 으로 풀 것.
-- ※ 켠 뒤 place 를 저장해야 클라우드가 가벼운 모양을 만든다 (저장 안 하면 여러 번 플레이해도 그대로). 저장 → 플레이 3분 → 다시 플레이.
local CHS = game:GetService("ChangeHistoryService")
local cfg = _G.LG or { stage = 1 }
local CELL = cfg.cell or 240
local SLIM = Enum.ModelLevelOfDetail.SLIM
local props = workspace.Town2_Props
local BLD = { Town2_Warehouse = { "Mesh", "Props", "Ivy" }, Town2_Police = { "Mesh" }, Town2_Villa = { "Mesh", "Props", "Ivy" }, Town2_Observatory = { "Mesh", "Dressing" }, Town2_Parking = { "Mesh", "Cars" } }
local GROUP = cfg.names or { "Wrecks", "WrecksOverpass", "WallRubble12", "WreckBits", "StreetFurniture", "StreetLamps2", "CurbDamage8" }
local function usable(m)
	if m:IsA("BasePart") and not m.Anchored then return false end
	for _, d in m:GetDescendants() do
		if d:IsA("Humanoid") or d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Light") or d:IsA("ParticleEmitter") or d:IsA("Constraint") or (d:IsA("BasePart") and not d.Anchored) then return false end
	end
	return m:IsA("Model") or m:IsA("BasePart")
end
-- 되돌리기 (켜기 전에도 먼저 돌림)
local lost = 0
local root = props:FindFirstChild("LodCells")
if root then
	for _, c in root:GetChildren() do
		for _, m in c:GetChildren() do
			local h = props:FindFirstChild(m:GetAttribute("LodHome") or "")
			if h then m:SetAttribute("LodHome", nil) m.Parent = h else lost += 1 end
		end
		if #c:GetChildren() == 0 then c:Destroy() end
	end
	if #root:GetChildren() == 0 then root:Destroy() end
end
for _, f in props:GetChildren() do -- 첫 판(폴더 안 Cell_…) 풀기
	for _, c in f:GetChildren() do
		if c:GetAttribute("LodCell") and f.Name ~= "LodCells" then
			for _, m in c:GetChildren() do m.Parent = f end
			c:Destroy()
		end
	end
end
for b, list in BLD do
	for _, n in list do
		local m = workspace:FindFirstChild(b) and workspace[b]:FindFirstChild(n)
		if m and m:GetAttribute("LodBefore") then m.LevelOfDetail = Enum.ModelLevelOfDetail[m:GetAttribute("LodBefore")] m:SetAttribute("LodBefore", nil) end
	end
end
local function counts() local s = {} for _, n in GROUP do table.insert(s, n .. " " .. #props[n]:GetChildren()) end return table.concat(s, ", ") end
if cfg.stage == 0 then
	CHS:SetWaypoint("Town2 LOD groups off")
	return "되돌림 (못 찾은 집 " .. lost .. "): " .. counts()
end
local before = counts()
local nb = 0
if cfg.bld ~= false then
	for b, list in BLD do
		for _, n in list do
			local m = workspace:FindFirstChild(b) and workspace[b]:FindFirstChild(n)
			if m and m:IsA("Model") and usable(m) then m:SetAttribute("LodBefore", m.LevelOfDetail.Name) m.LevelOfDetail = SLIM nb += 1 end
		end
	end
end
root = Instance.new("Folder") root.Name = "LodCells"
local cells, k, n, skip = {}, 0, 0, 0
for _, fn in GROUP do
	for _, m in props[fn]:GetChildren() do
		if usable(m) then
			local p = m:GetPivot().Position
			local key = ("Cell_%d_%d"):format(math.floor(p.X / CELL), math.floor(p.Z / CELL))
			local c = cells[key]
			if not c then
				c = Instance.new("Model") c.Name = key c:SetAttribute("LodCell", true) c.LevelOfDetail = SLIM c.Parent = root
				cells[key] = c k += 1
			end
			m:SetAttribute("LodHome", fn)
			m.Parent = c
			n += 1
		else
			skip += 1
		end
	end
	task.wait()
end
root.Parent = props
CHS:SetWaypoint("Town2 LOD groups on")
return ("건물 모델 %d, 물건 %d개 → 칸 %d (크기 %d), 뺀 것 %d. 묶기 전: %s"):format(nb, n, k, CELL, skip, before)
