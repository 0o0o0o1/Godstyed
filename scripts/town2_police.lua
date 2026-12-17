-- 경찰서 (Town2, 인수인계 ⑦-18) 상자 모형·검사. 자료는 scripts/police_layout.py 가 채움.
--   python scripts/police_layout.py && python scripts/upload_luau.py Town2Police exports/town2_police.lua
-- _G.PO_STAGE = 0 되돌리기 / 1 상자 모형 세우기 / 2 검사 (겹침·길찾기)
-- 출력 Workspace.Town2_Police.Collision. 블록아웃 상자 '경찰서' 와 '경찰서 잔해 띠' → ServerStorage.Town2_BuildingsReplaced (속성 OrigParent).
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local DATA = {
--@DATA@
}
local STAGE = _G.PO_STAGE or 2
local C, S_, K = Enum.Material.Concrete, Enum.Material.SmoothPlastic, Enum.Material.CorrodedMetal
local COL = {
	ext = { C, 186, 182, 172 }, ext1 = { C, 150, 148, 142 }, plas = { S_, 196, 200, 188 }, plasB = { S_, 190, 178, 150 }, wallb = { C, 150, 148, 142 },
	floor1 = { C, 140, 136, 126 }, floor2 = { C, 146, 138, 122 }, roof = { C, 92, 92, 90 }, para = { C, 176, 172, 162 }, garage = { C, 112, 110, 106 },
	yard = { C, 132, 130, 124 }, asph = { Enum.Material.Asphalt, 66, 66, 68 }, walk = { C, 150, 148, 142 }, step = { C, 128, 126, 120 }, cano = { S_, 40, 62, 112 },
	conc = { C, 120, 118, 112 }, rail = { K, 74, 57, 47 }, steel = { K, 84, 80, 76 }, glass = { Enum.Material.Glass, 150, 180, 190 }, wood = { Enum.Material.WoodPlanks, 120, 94, 66 },
	shut = { Enum.Material.Metal, 130, 132, 134 }, prop = { S_, 72, 96, 130 }, cyl = { Enum.Material.Metal, 150, 150, 150 }, wedge = { Enum.Material.Pebble, 128, 122, 112 },
}
local function bin()
	local b = SS:FindFirstChild("Town2_BuildingsReplaced")
	if not b then b = Instance.new("Folder"); b.Name = "Town2_BuildingsReplaced"; b.Parent = SS end
	return b
end
local OLD = { { "건물", "경찰서" }, { "잔해띠", "경찰서 잔해 띠" } }

if STAGE == 0 then
	local f = workspace:FindFirstChild("Town2_Police")
	if f then f:Destroy() end
	for _, o in OLD do
		local box = bin():FindFirstChild(o[2])
		if box then box.Parent = workspace.Town2_Blockout[o[1]] end
	end
	return "되돌림"
end

if STAGE == 1 then
	local f = workspace:FindFirstChild("Town2_Police")
	if not f then f = Instance.new("Folder"); f.Name = "Town2_Police"; f.Parent = workspace end
	local old = f:FindFirstChild("Collision")
	local hidden = old and old:GetAttribute("Hidden")
	if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = "Collision"
	for _, r in DATA do
		local p = Instance.new(r[2] == "wedge" and "WedgePart" or "Part")
		if r[2] == "cyl" then p.Shape = Enum.PartType.Cylinder end
		local c = COL[r[2]]
		p.Name = r[1]; p.Material = c[1]; p.Color = Color3.fromRGB(c[2], c[3], c[4])
		if r[2] == "glass" then p.Transparency = .55 end
		p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p.Size = V(r[6], r[7], r[8])
		p.CFrame = CFrame.new(r[3], r[4], r[5]) * CFrame.fromEulerAnglesYXZ(math.rad(r[9]), math.rad(r[10]), math.rad(r[11]))
		if hidden then p.Transparency = 1; p.CastShadow = false end
		p.Parent = m
	end
	if hidden then m:SetAttribute("Hidden", true) end
	m.Parent = f
	for _, o in OLD do
		local box = workspace.Town2_Blockout[o[1]]:FindFirstChild(o[2])
		if box then box:SetAttribute("OrigParent", box.Parent:GetFullName()); box.Parent = bin() end
	end
	game:GetService("ChangeHistoryService"):SetWaypoint("경찰서 상자 모형")
	return "상자 " .. #DATA
end

-- 2) 검사
local out = {}
local F = workspace.Town2_Police
local changed = {}
for _, n in { "Town2_Props", "Town2_SouthBlock" } do
	for _, p in workspace[n]:GetDescendants() do
		if p:IsA("BasePart") and not p.CanQuery and p.Position.X < -440 and p.Position.X > -830 and p.Position.Z < -800 and p.Position.Z > -965 then p.CanQuery = true; table.insert(changed, p) end
	end
end
task.wait()
local op = OverlapParams.new(); op.FilterDescendantsInstances = { F }; op.MaxParts = 400
local hits = {}
for _, p in F.Collision:GetChildren() do
	for _, q in workspace:GetPartsInPart(p, op) do
		if not q:IsA("Terrain") then hits[p.Name .. " x " .. q:GetFullName():sub(1, 80)] = true end
	end
end
local n = 0
for k in hits do n += 1; if n <= 25 then table.insert(out, "겹침 " .. k) end end
table.insert(out, "겹침(밖) " .. n)
for _, p in changed do p.CanQuery = false end
-- 문짝 충돌(속성 Leaf, police_place.lua 가 넣음)끼리 · 다른 충돌 상자와 겹침
local opC = OverlapParams.new(); opC.FilterType = Enum.RaycastFilterType.Include; opC.FilterDescendantsInstances = { F.Collision }
local nlv, nll, nlb = 0, 0, 0
for _, p in F.Collision:GetChildren() do
	if p:GetAttribute("Leaf") then
		nlv += 1
		for _, q in workspace:GetPartsInPart(p, opC) do
			if q:GetAttribute("Leaf") then nll += 1 else nlb += 1; table.insert(out, "문짝x상자 " .. p.Name .. " ~ " .. q.Name) end
		end
	end
end
table.insert(out, ("문짝 충돌 %d, 문짝끼리 %d쌍, 문짝x상자 %d"):format(nlv, nll / 2, nlb))
local PS = game:GetService("PathfindingService")
local a, b, c, r, o = 4.6, 20.6, 36.6, 52.6, 3.4
local lobby, road = V(-588, a, -870), V(-464, 3, -870)
local goals = {
	{ "둘레 서쪽 길→건물 서쪽", V(-464, 3, -860), V(-835, 3, -870) },
	{ "둘레 서쪽 길→북쪽 공터", V(-464, 3, -960), V(-690, 3, -960) },
	{ "둘레 상가 뒤→남쪽 공터", V(-690, 3, -1012), V(-690, 3, -805) },
	{ "둘레 남서→북서", V(-860, 3, -800), V(-860, 3, -960) },
	{ "길→로비", road, lobby },
	{ "로비→관찰실", lobby, V(-617, a, -878) }, { "로비→통로", lobby, V(-609, a, -886) }, { "로비→조사실", lobby, V(-622, a, -890) }, { "로비→증거실", lobby, V(-642.5, a, -890) },
	{ "로비→순찰실", lobby, V(-618, a, -853) }, { "로비→탈의실", lobby, V(-647, a, -850) }, { "로비→무기고", lobby, V(-660, a, -854) },
	{ "로비→유치장", lobby, V(-684, a, -870) }, { "유치장→감방", V(-684, a, -870), V(-681, a, -888) }, { "로비→안내대 안", lobby, V(-598.4, a, -852) },
	{ "로비→2층 회랑", lobby, V(-600, b, -870) }, { "2층→상황실", V(-600, b, -870), V(-611, b, -886) }, { "2층→휴게실", V(-600, b, -870), V(-640, b, -880) },
	{ "2층→브리핑실", V(-600, b, -870), V(-674, b, -886) }, { "2층→형사과", V(-600, b, -870), V(-618.5, b, -848) }, { "2층→서장실", V(-600, b, -870), V(-651, b, -856) },
	{ "2층→남쪽 회랑", V(-600, b, -870), V(-580, b, -848) },
	{ "2층→기록실", V(-600, b, -870), V(-684, b, -858) },
	{ "뒤 계단→3층", V(-640, a, -870), V(-640, c, -870) }, { "3층→교육실", V(-640, c, -870), V(-674, c, -886) }, { "3층→교통과", V(-640, c, -870), V(-592, c, -887) },
	{ "3층→생활안전과", V(-640, c, -870), V(-628, c, -858) }, { "3층→전산실", V(-640, c, -870), V(-590, c, -860) }, { "3층→무너진 방", V(-640, c, -870), V(-690, c, -850) },
	{ "뒤 계단→옥상", V(-640, a, -870), V(-640, r, -870) }, { "무너진 지붕판→옥상", V(-660, c, -870), V(-699, r, -856) }, { "옥상 서쪽→동쪽", V(-699, r, -856), V(-580, r, -870) },
	{ "옥상→북쪽 옥상", V(-640, r, -870), V(-620, r, -935) },
	{ "로비→북관 복도", lobby, V(-640, a, -919.5) }, { "길→북쪽 현관", V(-464, 3, -920), V(-590, a, -919.5) }, { "북관→사격장", V(-640, a, -919.5), V(-680, a, -933) },
	{ "북관→민원실", V(-640, a, -919.5), V(-575, a, -930) }, { "북관→기록실", V(-640, a, -919.5), V(-627, a, -906) }, { "북관→당직실", V(-640, a, -919.5), V(-590, a, -910) },
	{ "북서문→밖", V(-690, a, -919.5), V(-712, 3, -919.5) }, { "북문→밖", V(-642, a, -937), V(-642, 3, -950) },
	{ "2층→북관 교통과", V(-600, b, -870), V(-680, b, -927) }, { "2층→북관 전산실", V(-600, b, -870), V(-676, b, -910) },
	{ "3층→강당", V(-640, c, -870), V(-660, c, -929) }, { "3층→북관 샤워실", V(-640, c, -870), V(-588, c, -910) },
	{ "서문→마당", V(-695, a, -870), V(-712, o, -870) }, { "마당→차고", V(-712, o, -870), V(-760, o, -878) }, { "차고→견사", V(-760, o, -878), V(-764, o, -846) },
	{ "앞마당→마당(남쪽 길)", V(-520, o, -850), V(-714, o, -850) }, { "탈의실→남쪽 길", V(-640, a, -847), V(-643, o, -832) }, { "탈의실→남쪽 길 2", V(-647, a, -850), V(-700, o, -834) },
	-- ④ (2026-12-18) 감방 4칸 — 51길로는 못 잡던 막힘 (벤치·창살문 70°·문짝 14)
	{ "유치장→북쪽 감방 동", V(-684, a, -870), V(-670.5, a, -891) }, { "유치장→북쪽 감방 서", V(-684, a, -870), V(-693, a, -888) },
	{ "유치장→남쪽 감방 동", V(-684, a, -870), V(-669, a, -852) }, { "유치장→남쪽 감방 가운데", V(-684, a, -870), V(-681, a, -852) },
}
local bad = 0
for _, g in goals do
	for pass = 1, 2 do
		local p0, p1 = g[pass + 1], g[4 - pass]
		local path = PS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
		local ok, e = pcall(function() path:ComputeAsync(p0, p1) end)
		local w, L = path:GetWaypoints(), 0
		for i = 2, #w do L += (w[i].Position - w[i - 1].Position).Magnitude end
		local s = ok and path.Status.Name or tostring(e)
		if s ~= "Success" then bad += 1 end
		if pass == 1 or s ~= "Success" then table.insert(out, string.format("%s%s: %s %.0f", g[1], pass == 2 and " (거꾸로)" or "", s, L)) end
	end
end
table.insert(out, "길 실패 " .. bad .. " / " .. #goals * 2)
return table.concat(out, "\n")
