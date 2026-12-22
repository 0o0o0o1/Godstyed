-- 구역 하나 놓기 (틀 — python scripts/zones/make_place.py <이름> 이 채움). Edit 에서 실행.
-- _G.ZN = "place" 놓기(다시 놓기도 이것) / "remove" 지우고 바꿨던 것 되돌리기 / "count" 수만
local SS, IS, CH = game:GetService("ServerStorage"), game:GetService("InsertService"), game:GetService("ChangeHistoryService")
local V, RGB = Vector3.new, Color3.fromRGB
local NAME, MODEL_ID = --@NAME@
local SKIN = { -- {Color, Normal, Roughness, Metalness, 톤}
	--@SKIN@
}
local MAT = {
	--@MAT@
}
local MESH = { -- 이름, 덩어리, 재질, 가운데, 그림자
	--@MESH@
}
local COLS = { -- 덩어리, CFrame 12개, 크기
	--@COLS@
}
local ITEMS = { -- 덩어리, 재고, 이름, x, y, z, yaw, 눕힘, 배율
	--@ITEMS@
}
local REPL = { --@REPL@ }
local UNDER = { --@UNDER@ } -- 새 바닥 밑: 지형 풀이 뚫고 올라오지 않게 풀 → 흙
local STAGE = _G.ZN
local T = workspace.Terrain
local function under(back)
	if #UNDER == 0 then return 0 end
	local a, b = V(1e9, 0, 1e9), V(-1e9, 0, -1e9)
	for _, u in UNDER do a = a:Min(V(u[1], 0, u[3])); b = b:Max(V(u[2], 0, u[4])) end
	local g = workspace:Raycast(V((UNDER[1][1] + UNDER[1][2]) / 2, 60, (UNDER[1][3] + UNDER[1][4]) / 2), V(0, -120, 0), (function() local r = RaycastParams.new(); r.FilterType = Enum.RaycastFilterType.Include; r.FilterDescendantsInstances = { T }; return r end)())
	local y = g and g.Position.Y or 0; local LO, HI = V(math.floor(a.X / 4) * 4, math.floor(y / 4) * 4 - 8, math.floor(a.Z / 4) * 4), V(math.ceil(b.X / 4) * 4, math.floor(y / 4) * 4 + 8, math.ceil(b.Z / 4) * 4)
	local bk = SS:FindFirstChild("Town2_ZoneBackup"):FindFirstChild(NAME .. "_Terrain")
	if back then if bk then T:PasteRegion(bk, bk:GetAttribute("Lo") and Vector3int16.new(bk:GetAttribute("Lo").X / 4, bk:GetAttribute("Lo").Y / 4, bk:GetAttribute("Lo").Z / 4), true); bk:Destroy(); return 1 end return 0 end
	if not bk then bk = T:CopyRegion(Region3int16.new(Vector3int16.new(LO.X / 4, LO.Y / 4, LO.Z / 4), Vector3int16.new(HI.X / 4 - 1, HI.Y / 4 - 1, HI.Z / 4 - 1))); bk.Name = NAME .. "_Terrain"; bk:SetAttribute("Lo", LO); bk.Parent = SS.Town2_ZoneBackup end
	local reg = Region3.new(LO, HI); local mat, occ = T:ReadVoxels(reg, 4); local n = 0; local G = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }
	for _, u in UNDER do
		for ix = math.max(1, math.floor((u[1] - 1 - LO.X) / 4) + 1), math.min(mat.Size.X, math.ceil((u[2] + 1 - LO.X) / 4)) do for iz = math.max(1, math.floor((u[3] - 1 - LO.Z) / 4) + 1), math.min(mat.Size.Z, math.ceil((u[4] + 1 - LO.Z) / 4)) do for iy = 1, mat.Size.Y do
			if G[mat[ix][iy][iz]] then mat[ix][iy][iz] = Enum.Material.Ground; n += 1 end
		end end end
	end
	T:WriteVoxels(reg, 4, mat, occ); return n
end
local function find(path) local o = workspace; for n in path:gmatch("[^/]+") do o = o and o:FindFirstChild(n) end return o end
local BK = SS:FindFirstChild("Town2_ZoneBackup") or Instance.new("Folder"); BK.Name = "Town2_ZoneBackup"; BK.Parent = SS
local old = workspace:FindFirstChild(NAME)
if STAGE == "count" then return old and #old:GetDescendants() or "없음" end
if STAGE == "remove" then
	if old then old:Destroy() end
	local n = 0
	for _, b in BK:GetChildren() do                                             -- 바꿨던 원래 물건을 제자리로
		if b:IsA("Folder") and b:GetAttribute("Zone") == NAME then
			local par = find(b:GetAttribute("From")); local o = b:GetChildren()[1]
			if par and o then o.Parent = par; b:Destroy(); n += 1 end
		end
	end
	local tb = under(true)
	CH:SetWaypoint(NAME .. " 지움"); return "지움, 되돌린 원래 물건 " .. n .. ", 땅 " .. tb
end
if STAGE ~= "place" then return "STAGE?" end

local out = {}
local function say(s) table.insert(out, s) end
local lm, src = IS:LoadAsset(MODEL_ID), {}
for _, d in lm:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end
local new = Instance.new("Folder"); new.Name = NAME
local zones = {}
local function zone(n) local z = zones[n]; if not z then z = Instance.new("Model"); z.Name = "Part_" .. n; zones[n] = z end return z end
for _, r in MESH do
	local s = src[r[1]]; if not s then say("메시 없음 " .. r[1]) continue end
	local p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""; p.Name = r[3]
	local t, m = SKIN[r[3]], MAT[r[3]]
	if t then
		local U = function(i) return t[i] and ("rbxassetid://" .. string.format("%d", t[i])) or "" end
		local sa = Instance.new("SurfaceAppearance"); sa.Name = "ZoneSA"; sa.ColorMap = U(1); sa.NormalMap = U(2); sa.RoughnessMap = U(3); sa.MetalnessMap = U(4); sa.Color = t[5]
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1); sa.Parent = p
	else p.Material = m[1]; p.MaterialVariant = m[2]; p.Color = m[3]; if r[3] == "Glass" then p.Transparency = .35 end end
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = r[5]
	pcall(function() p.CollisionFidelity = Enum.CollisionFidelity.Box end)
	p.Size = s.MeshSize; p.CFrame = CFrame.new(r[4]); p.Parent = zone(r[2])
end
lm:Destroy()
for _, c in COLS do
	local p = Instance.new("Part"); p.Name = "Col"; p.Anchored = true; p.Transparency = 1; p.CastShadow = false; p.CanTouch = false; p.Size = c[3]; p.CFrame = CFrame.new(table.unpack(c[2])); p.Parent = zone(c[1])
end
for i, r in ITEMS do
	local s = r[2] == "Plaza" and SS.PlazaProps:FindFirstChild(r[3]) or (SS.Assets:FindFirstChild(r[2]) and SS.Assets[r[2]]:FindFirstChild(r[3]))
	if not s then say("재고 없음 " .. r[2] .. "/" .. r[3]) continue end
	local m = s:Clone()
	if r[9] ~= 1 then if m:IsA("Model") then m:ScaleTo(m:GetScale() * r[9]) elseif m:IsA("BasePart") then m.Size *= r[9] end end
	-- 재고마다 기준점이 달라서: 눕히지 않은 것은 바닥이 y 에 오게 맞춤
	local cf = CFrame.new(r[4], r[5], r[6]) * CFrame.Angles(0, math.rad(r[7]), 0) * CFrame.Angles(math.rad(r[8]), 0, 0)
	m:PivotTo(cf); m.Name = ("%03d_%s"):format(i, r[3]); m:SetAttribute("Src", r[2])
	local small = r[2] == "Kit10" or r[2] == "Kit16" or r[2] == "SidewalkWeeds7" or r[3] == "WeedBush" or r[3] == "GrassStrip"
	for _, d in m:GetDescendants() do if d:IsA("BasePart") and small then d.CastShadow = false end end
	if m:IsA("BasePart") and small then m.CastShadow = false end
	m.Parent = zone(r[1]); if i % 60 == 0 then task.wait() end
end
if old then old:Destroy() end
for _, path in REPL do                                                          -- 대신하는 임시 물건은 보관
	local o = find(path)
	if o then
		local b = Instance.new("Folder"); b.Name = NAME .. "_" .. o.Name; b:SetAttribute("Zone", NAME); b:SetAttribute("From", path:match("^(.*)/[^/]+$")); o.Parent = b; b.Parent = BK
	end
end
local un = under(false)
new.Parent = workspace
for _, z in zones do z.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM; z.Parent = new; task.wait() end
CH:SetWaypoint(NAME .. " 배치")
return ("%s: 메시 %d, 충돌 %d, 재고 %d, 덩어리 %d, 흙으로 바꾼 칸 %d\n"):format(NAME, #MESH, #COLS, #ITEMS, #new:GetChildren(), un) .. table.concat(out, "\n")
