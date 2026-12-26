-- 공장 보스 v3 교체 (마을 place 편집 모드 execute_luau). 지금 Foreman 의 리그·소리·ForemanFX 는 그대로, "__" 메쉬만 새것으로.
-- 그림 ID = exports/texture_ids.json "Foreman3", 메쉬 모델 = _models.Foreman3 (77250386369920)
local TEX = {
	Boom = { 116594089204601, 132756020757358, 118510157389296, 92451907165089 }, Cab = { 112252491880541, 93018912194115, 138700918321370, 103011158938021 },
	Chassis = { 88827338544867, 96620387621854, 105234886759146, 106758958324232 }, Legs = { 110493274000681, 134072470204272, 98445544452534, 126116783177158 },
	Man = { 114012747143240, 100704087885905, 70410784013402, 91699198509063 },
}
-- 떨어진 조각은 텍스처가 빠지므로(BossBrain.breakPart) 바탕색도 비슷하게
local LOOK = { Paint = { 128, 92, 44, "CorrodedMetal" }, Rust = { 84, 54, 38, "CorrodedMetal" }, Steel = { 62, 60, 58, "Metal" }, Hook = { 105, 103, 100, "Metal" }, Mega = { 118, 40, 30, "Metal" },
	Dark = { 20, 19, 18, "SmoothPlastic" }, Cloth = { 52, 56, 60, "Fabric" }, Vest = { 140, 70, 30, "Fabric" }, Strip = { 140, 138, 128, "Fabric" }, Skin = { 112, 88, 76, "SmoothPlastic" },
	Helmet = { 200, 194, 180, "SmoothPlastic" }, Glass = { 92, 100, 98, "Glass" }, Glow = { 255, 112, 26, "Neon" } }
local MAN = { Head = true, LeftUpperArm = true, LeftLowerArm = true, LeftHand = true }
local function atlas(part, key)
	if key == "Glass" or key == "Glow" then return nil end
	if MAN[part] or (part == "UpperTorso" and (key == "Cloth" or key == "Vest" or key == "Strip" or key == "Skin")) then return "Man" end
	if part == "UpperTorso" and key == "Paint" then return "Cab" end
	if part == "UpperTorso" or part == "LowerTorso" then return "Chassis" end
	return if part == "RightUpperArm" or part == "RightLowerArm" or part == "RightHand" then "Boom" else "Legs"
end
local E = game.ServerStorage.Assets.Enemies
local old = E.Foreman
assert((old:GetAttribute("Version") or 0) < 3, "이미 v3")
local src = game:GetService("InsertService"):LoadAsset(77250386369920)
local bk = old:Clone(); bk.Name = "Foreman_v2_20261226"
bk.Parent = game.ServerStorage.Backup
local m = old:Clone()
-- 1) 리그 부품을 관절 값대로 제자리에 (팔이 x ±5.15 로 저장돼 있던 것)
local root = m.HumanoidRootPart
local cf, js = { [root] = CFrame.identity }, {}
for _, d in m:GetDescendants() do if d:IsA("AnimationConstraint") then table.insert(js, d) end end
for _ = 1, 8 do for _, j in js do
	local a, b = j.Attachment0, j.Attachment1
	if cf[a.Parent] and not cf[b.Parent] then cf[b.Parent] = cf[a.Parent] * a.CFrame * b.CFrame:Inverse()
	elseif cf[b.Parent] and not cf[a.Parent] then cf[a.Parent] = cf[b.Parent] * b.CFrame * a.CFrame:Inverse() end
end end
-- 2) 옛 메쉬에서 옮길 것 챙기고 지움
local keep = {}
for _, n in { "UpperTorso__Paint", "LeftHand__Mega", "RightHand__Hook", "RightHand__Rust" } do
	for _, c in m[n]:GetChildren() do if not c:IsA("Weld") and not c:IsA("SurfaceAppearance") then keep[c] = n; c.Parent = nil end end
end
local proto = m.UpperTorso__Paint:Clone(); proto:ClearAllChildren()
for _, p in m:GetChildren() do if p:IsA("BasePart") and p.Name:find("__") then p:Destroy() end end
local base = root.CFrame
for p, c in cf do p.CFrame = base * c end
-- 3) 새 메쉬
local hook = src:FindFirstChild("RightHand__Hook", true)
local org = hook.Position - Vector3.new(1.4756, -2.5177, -0.4612)
local n = 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local part, key = p.Name:match("^(.-)__(.+)$")
		local q = p:Clone(); q:ClearAllChildren()
		q.Size = q.MeshSize; q.TextureID = ""
		for _, k in { "CanCollide", "CanQuery", "CanTouch", "Massless", "CastShadow", "CollisionGroup" } do q[k] = proto[k] end
		q.Anchored = false
		local L = LOOK[key]; q.Color = Color3.fromRGB(L[1], L[2], L[3]); q.Material = Enum.Material[L[4]]
		if key == "Glass" then q.Transparency = 0.45 elseif key == "Glow" then q.CastShadow = false end
		q.CFrame = base * CFrame.new(p.Position - org)
		local a = atlas(part, key)
		if a then
			local s, t = Instance.new("SurfaceAppearance"), TEX[a]
			s.ColorMap = "rbxassetid://" .. t[1]; s.NormalMap = "rbxassetid://" .. t[2]; s.RoughnessMap = "rbxassetid://" .. t[3]; s.MetalnessMap = "rbxassetid://" .. t[4]
			s.Parent = q
		end
		local rig = m[part]
		local w = Instance.new("Weld"); w.Name = "Attach"; w.Part0 = rig; w.Part1 = q; w.C0 = rig.CFrame:ToObjectSpace(q.CFrame); w.Parent = q
		q.Parent = m; n += 1
	end
end
for c, name in keep do c.Parent = m[name] end
m.RightHand__Hook.HookTip.Position = Vector3.new(0, -m.RightHand__Hook.Size.Y * 0.45, 0)
m.LeftHand__Mega.MegaMouth.Position = Vector3.new(0, 0, -m.LeftHand__Mega.Size.Z * 0.48)
m:SetAttribute("Version", 3); m:SetAttribute("HookLifted", nil)
m:FindFirstChildOfClass("Humanoid").AutomaticScalingEnabled = false
old.Parent = nil
m.Parent = E
game:GetService("ChangeHistoryService"):SetWaypoint("Foreman v3")
src:Destroy()
local g = m.UpperTorso__Glass
return ("메쉬 %d, 크기 %s, 유리 자리 %s, 관절 %d, 자식 %d, 백업 %s"):format(n, tostring(m:GetExtentsSize()), tostring(base:PointToObjectSpace(g.Position)), #js, #m:GetChildren(), bk:GetFullName())
