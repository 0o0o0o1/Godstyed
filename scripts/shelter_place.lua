-- 군 대피소 (Town2 1구역, 2026-12-22). 틀 — python scripts/shelter_place.py 가 표를 채워 exports/shelter_place.lua 로 씀. 마을 place Edit 에서 실행.
-- _G.SH_STAGE = "kit" 소품·헬기 묶음 만들기 (ServerStorage.Assets.Kit18, CrashedHeli) / "terrain" 땅 고치기 (처음 것은 ServerStorage.Shelter_TerrainBackup 에) / "place" 배치 / "remove" 전부 지우고 땅 되돌리기
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB = Vector3.new, Color3.fromRGB
local STAGE = _G.SH_STAGE
local KIT_ID, HELI_ID = --@KIT@, --@HELI@
local SA = { -- {Color, Normal, Roughness, Metalness, 톤}
	--@SA@
}
local PLAIN = {
	--@PLAIN@
}
local CEN = {
	--@CENTERS@
}
local COLS = {
	--@COLS@
}
local HCOLS = {
	--@HCOLS@
}
local ITEMS = { -- 구역 모델, 재고, 이름, x, z, yaw, 띄움, 눕힘
	--@ITEMS@
}
local TUFT = {
	--@TUFT@
}
local HX, HZ, HYAW = --@HPOS@
local T, out = workspace.Terrain, {}
local function say(s) table.insert(out, s) end
local CH = game:GetService("ChangeHistoryService")

local function skin(s, key, c)
	local t, pl = SA[key], PLAIN[key]
	if key == "Metal" or key == "Dark" then t, pl = SA[key], PLAIN[key] end
	if not (t or pl) then say("재질 없음 " .. s.Name) return nil end
	local p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""
	if t then
		local U = function(i) return t[i] and ("rbxassetid://" .. string.format("%d", t[i])) or "" end
		local sa = Instance.new("SurfaceAppearance"); sa.Name = "ShelterSA"
		sa.ColorMap = U(1); sa.NormalMap = U(2); sa.RoughnessMap = U(3); sa.MetalnessMap = U(4); sa.Color = t[5]
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1); sa.Parent = p
	else
		p.Material = pl[1]; p.Color = pl[2]
	end
	p.Name = key; p.Size = s.MeshSize; p.CFrame = CFrame.new(c); p.Transparency = (key == "Glass" and .35) or (key == "GlassCrack" and .3) or 0
	if key == "Tent" or key == "Hesco" or key == "Net" or key == "Netb" or key == "Inner" then p.DoubleSided = true end
	if key == "Rope" or key == "Glass" or key == "GlassCrack" or key == "Lens" then p.CastShadow = false end
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	pcall(function() p.CollisionFidelity = Enum.CollisionFidelity.Box end)
	return p
end
local function col(m, cf, size, name)
	local p = Instance.new("Part"); p.Name = name or "Col"; p.Anchored = true; p.Transparency = 1; p.CastShadow = false; p.CanTouch = false; p.Size = size; p.CFrame = cf; p.Parent = m
end
local function load(id) local lm, src = IS:LoadAsset(id), {}; for _, d in lm:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end return lm, src end

if STAGE == "kit" then
	local lm, src = load(KIT_ID)
	local K = Instance.new("Folder"); K.Name = "Kit18"
	for base, cols in COLS do
		local m = Instance.new("Model"); m.Name = base:sub(3); m.WorldPivot = CFrame.new()
		for mesh, c in CEN do
			local b, key = mesh:match("^(SH%a+)_(%a+)$")
			if b == base then local s = src[mesh]; if s then local p = skin(s, key, c); if p then p.Parent = m end else say("메시 없음 " .. mesh) end end
		end
		for _, b in cols do col(m, CFrame.new(b[1], b[2], b[3]), V(b[4], b[5], b[6])) end
		m.Parent = K
	end
	lm:Destroy()
	local old = SS.Assets:FindFirstChild("Kit18"); if old then old:Destroy() end
	K.Parent = SS.Assets
	lm, src = load(HELI_ID)
	local m = Instance.new("Model"); m.Name = "CrashedHeli"; m.WorldPivot = CFrame.new()
	for mesh, c in CEN do
		local key = mesh:match("^Heli_(%a+)$")
		if key then local s = src[mesh]; if s then local p = skin(s, key, c); if p then p.Parent = m end else say("메시 없음 " .. mesh) end end
	end
	for _, b in HCOLS do col(m, b[2], b[3], "Col_" .. b[1]) end
	lm:Destroy()
	old = SS.Assets:FindFirstChild("CrashedHeli"); if old then old:Destroy() end
	m.Parent = SS.Assets
	CH:SetWaypoint("군 대피소 소품 묶음")
	return ("Kit18 %d, 헬기 메시 %d\n"):format(#K:GetChildren(), #m:GetChildren() - #HCOLS) .. table.concat(out, "\n")
end

local LO, HI = V(140, -8, -1100), V(404, 8, -796)                          -- 땅을 고치는 범위
local function restore()
	local b = SS:FindFirstChild("Shelter_TerrainBackup")
	if b then T:PasteRegion(b, Vector3int16.new(LO.X / 4, LO.Y / 4, LO.Z / 4), true) end
	return b
end
local function campTone(on)                                                -- 먼저 있던 구호 캠프 천막 3·모래주머니 2 의 튀는 노란 톤을 새 천막에 맞춤 (원래 색은 속성 ShelterTone_Old)
	local n = 0
	for _, d in workspace.Town2_Buildings["구호 캠프 Camp"]:GetDescendants() do
		if d.Name == "ReliefTent_canvas" or d.Name == "SandbagWall_canvas" then
			local sa = d:FindFirstChildWhichIsA("SurfaceAppearance"); local old = d:GetAttribute("ShelterTone_Old"); n += 1
			if on then if not old then d:SetAttribute("ShelterTone_Old", sa.Color) end sa.Color = d.Name == "ReliefTent_canvas" and RGB(118 + n * 4, 128, 116) or RGB(160, 156, 140)
			elseif old then sa.Color = old; d:SetAttribute("ShelterTone_Old", nil) end
		end
	end
	return n
end
if STAGE == "remove" then
	campTone(false)
	local o = workspace:FindFirstChild("Town2_Shelter"); if o then o:Destroy() end
	local b = restore(); if b then b:Destroy() end
	CH:SetWaypoint("군 대피소 지움")
	return "지움, 땅 되돌림 " .. tostring(b ~= nil)
end

if STAGE == "terrain" then
	if not restore() then
		local b = T:CopyRegion(Region3int16.new(Vector3int16.new(LO.X / 4, LO.Y / 4, LO.Z / 4), Vector3int16.new(HI.X / 4 - 1, HI.Y / 4 - 1, HI.Z / 4 - 1)))
		b.Name = "Shelter_TerrainBackup"; b.Parent = SS
	end
	local reg = Region3.new(LO, HI); local mat, occ = T:ReadVoxels(reg, 4)
	local cy, sy = math.cos(math.rad(HYAW)), math.sin(math.rad(HYAW))
	local path = { { V(232, 0, -1100), V(231, 0, -1058), 7 }, { V(231, 0, -1058), V(234, 0, -1006), 7 }, { V(234, 0, -1006), V(268, 0, -984), 6.5 }, { V(268, 0, -984), V(292, 0, -962), 7 }, { V(268, 0, -984), V(322, 0, -986), 5 }, { V(322, 0, -986), V(356, 0, -1040), 5 },
		{ V(292, 0, -962), V(300, 0, -925), 5 }, { V(300, 0, -925), V(326, 0, -880), 5.5 }, { V(326, 0, -880), V(340, 0, -838), 7 }, { V(340, 0, -838), V(296, 0, -796), 6 },
		{ V(229, 0, -1012), V(196, 0, -985), 5 }, { V(196, 0, -985), V(158, 0, -955), 5.5 } }
	local n1, n2 = 0, 0
	for ix = 1, mat.Size.X do for iz = 1, mat.Size.Z do
		local x, z = LO.X + ix * 4 - 2, LO.Z + iz * 4 - 2
		local iy
		for y = mat.Size.Y, 1, -1 do if mat[ix][y][iz] ~= Enum.Material.Air and occ[ix][y][iz] > .02 then iy = y break end end
		if not iy then continue end
		local h = LO.Y + (iy - 1 + occ[ix][iy][iz]) * 4
		-- 헬기가 미끄러진 고랑: 헬기 로컬 (lx = 뒤가 +, lz = 옆)
		local dx, dz = x - HX, z - HZ; local lx, lz = dx * cy - dz * sy, dx * sy + dz * cy
		local nz = math.noise(x / 9, z / 9, 3.3)
		local d, m = 0, nil
		if lx > -22 and lx < 80 then
			local w = 7.5 + nz * 2.4; local along = math.clamp((lx + 22) / 8, 0, 1) * math.clamp((80 - lx) / 14, 0, 1); local a = math.abs(lz)
			if a < w then d = -(lx < 16 and .9 or 1.5) * along * (1 - (a / w) ^ 4); m = Enum.Material.Mud
			elseif a < w + 8 then d = (1.7 + nz * 1.4) * along * math.sin((a - w) / 8 * math.pi) * (lx > 12 and lx < 34 and lz > 0 and .35 or 1); if d > .5 then m = Enum.Material.Ground end end
		end
		if lx > -36 and lx <= -20 and math.abs(lz) < 13 then d = math.max(d, (2.6 + nz * 1.5) * math.sin((lx + 36) / 16 * math.pi) * (1 - (lz / 13) ^ 2)); m = m or Enum.Material.Ground end
		if math.abs(d) > .08 then
			local top = h + d; n1 += 1
			for y = 1, mat.Size.Y do
				local lo = LO.Y + (y - 1) * 4; local o = math.clamp((top - lo) / 4, 0, 1)
				if o <= .01 then mat[ix][y][iz] = Enum.Material.Air; occ[ix][y][iz] = 0
				else if mat[ix][y][iz] == Enum.Material.Air then mat[ix][y][iz] = m or Enum.Material.Ground end; occ[ix][y][iz] = o end
			end
			for y = mat.Size.Y, 1, -1 do if occ[ix][y][iz] > 0 then iy = y break end end
		end
		if not m then                                                          -- 밟혀 다져진 진흙길 (가장자리는 들쭉날쭉)
			for _, s in path do
				local a, b = s[1], s[2]; local t = math.clamp((V(x, 0, z) - a):Dot(b - a) / (b - a):Dot(b - a), 0, 1); local q = (V(x, 0, z) - a:Lerp(b, t)).Magnitude
				if q < s[3] + math.noise(x / 6, z / 6, 9.1) * 5 then m = Enum.Material.Mud n2 += 1 break end
			end
		end
		if m then mat[ix][iy][iz] = m; if iy > 1 and occ[ix][iy][iz] < .5 then mat[ix][iy - 1][iz] = m end end
	end end
	T:WriteVoxels(reg, 4, mat, occ)
	CH:SetWaypoint("군 대피소 땅")
	return ("고랑·둔덕 %d칸, 진흙길 %d칸"):format(n1, n2)
end

if STAGE == "place" then
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { T }
	local ground = function(x, z) local r = workspace:Raycast(V(x, 30, z), V(0, -60, 0), rp); return r and r.Position.Y or .5 end
	local new = Instance.new("Folder"); new.Name = "Town2_Shelter"; local zones, HF = {}, nil
	local function zone(n) local z = zones[n]; if not z then z = Instance.new("Model"); z.Name = n; zones[n] = z end return z end
	for i, r in ITEMS do
		local src = r[2] == "Heli" and SS.Assets.CrashedHeli or (r[2] == "Plaza" and SS.PlazaProps:FindFirstChild(r[3])) or SS.Assets[r[2] == "Plaza" and "City" or r[2]]:FindFirstChild(r[3])
		if not src then say("없음 " .. r[2] .. "/" .. r[3]) continue end
		local m = src:Clone(); local y
		local base = CFrame.new(r[4], 0, r[5]) * CFrame.Angles(0, math.rad(r[6]), 0)
		if r[3] == "Heli" then y = .55
		else                                                                  -- 발자국 네 점 가운데 낮은 쪽에 맞춤 (뜨지 않게)
			local s = src:IsA("Model") and src:GetExtentsSize() or src.Size; local hx, hz = math.min(s.X, 14) * .33, math.min(s.Z, 14) * .33; local a, b = 1e9, 0
			for _, q in { V(hx, 0, hz), V(-hx, 0, hz), V(hx, 0, -hz), V(-hx, 0, -hz) } do local w = base * q; local g = ground(w.X, w.Z); a = math.min(a, g); b += g / 4 end
			y = a * .6 + b * .4 - .06
		end
		if r[7] == 99 then                                                     -- 헬기 바닥 위에 기울기대로
			local f = HF.CFrame * CFrame.new(0, HF.Size.Y / 2, 0); local up = f.UpVector; local p0 = V(r[4], 0, r[5]); local yy = (f.Position - p0):Dot(up) / up.Y
			m:PivotTo(CFrame.fromMatrix(V(r[4], yy, r[5]), base.LookVector:Cross(up).Unit, up)) else
		m:PivotTo(CFrame.new(0, y + r[7], 0) * base * CFrame.Angles(math.rad(r[8]), 0, 0)) end
		if r[3] == "Heli" then HF = m.Col_Floor end
		if r[3]:sub(1, 5) == "Hesco" then m.Hesco:FindFirstChildWhichIsA("SurfaceAppearance").Color = ({ RGB(255, 252, 244), RGB(226, 222, 204), RGB(240, 226, 200) })[({ HescoA = 1, HescoB = 2, HescoC = 3 })[r[3]]] end   -- 바랜 정도를 종류마다 다르게 (같은 종류끼리는 묶여 그려지게 한 색)
		if r[3] == "ReliefTent" then m.ReliefTent_canvas:FindFirstChildWhichIsA("SurfaceAppearance").Color = ({ RGB(112, 124, 118), RGB(126, 130, 116) })[i % 2 + 1] end
		m.Name = ("%03d_%s"):format(i, r[3]); m:SetAttribute("Src", r[2]); m.Parent = zone(r[1])
		if i % 40 == 0 then task.wait() end
	end
	for i, t in TUFT do
		local src = SS.PlazaProps:FindFirstChild(t[1]); if not src then continue end
		local m = src:Clone(); if m:IsA("Model") then m:ScaleTo(m:GetScale() * t[5]) end
		m:PivotTo(CFrame.new(t[2], ground(t[2], t[3]) - .1, t[3]) * CFrame.Angles(0, math.rad(t[4]), 0)); m.Name = "Grass"; m.Parent = zone("Plants")
	end
	campTone(true)
	local old = workspace:FindFirstChild("Town2_Shelter"); if old then old:Destroy() end
	new.Parent = workspace
	for n, z in zones do                                                      -- 작은 것은 그림자 끔, 멀리서는 한 덩어리(SLIM)
		for _, d in z:GetDescendants() do
			if d:IsA("BasePart") then
				local a = d; while a.Parent ~= z do a = a.Parent end
				if a.Name == "Grass" or a.Name:find("_AB_") or a.Name:find("Duck") or a.Name:find("BarbedWire") or a.Name:find("BW_Coil") or a.Name:find("Cans") or a.Name:find("ST_") or a.Name:find("SL_") or a.Name:find("CF_") then d.CastShadow = false end
			end
		end
		z.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
		z.Parent = new; task.wait()
	end
	CH:SetWaypoint("군 대피소 배치")
	local n = 0; for _, d in new:GetDescendants() do if d:IsA("BasePart") then n += 1 end end
	return ("놓음 %d / %d, 풀 %d, 파트 %d\n"):format(#ITEMS - #out, #ITEMS, #TUFT, n) .. table.concat(out, "\n")
end
return "STAGE?"
