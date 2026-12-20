-- 물류 창고 폐차·소품 배치 + 검사 (Town2, 2026-12-21, 인수인계 ⑦-24 ⑥). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/warehouse_props_place.py → exports/warehouse_props_place.lua (재질·가운데·충돌 상자·자리 표를 채움, 이 파일은 틀)
-- _G.WP_STAGE = 0 지우기 / 1 배치 / 2 검사 (기본 = 1 다음 2).  출력 Workspace.Town2_Warehouse.Props, 묶음 ServerStorage.Assets.Kit17.
-- 새 소품 = WP 묶음 (warehouse_props_build.py), 나머지 = Assets.Wrecks·Kit13·Kit15·Kit16. 다른 폴더는 건드리지 않음.
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local V, RGB = Vector3.new, Color3.fromRGB
local STAGE = _G.WP_STAGE
local MODEL_ID = --@MODEL@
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
local ITEMS = { -- 묶음, 이름, x, z, 각도(yaw), 레이를 쏘기 시작할 높이
	--@ITEMS@
}
local F = workspace.Town2_Warehouse
local A = SS.Assets
local out = {}
local function say(s) table.insert(out, s) end
if STAGE == 0 then local o = F:FindFirstChild("Props"); if o then o:Destroy() end return "지움" end

local function kit()
	local lm = IS:LoadAsset(MODEL_ID)
	local src = {}
	for _, d in lm:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end
	local K = Instance.new("Folder"); K.Name = "Kit17"
	for name, cols in COLS do
		local m = Instance.new("Model"); m.Name = "WP_" .. name; m.WorldPivot = CFrame.new()
		for mesh, c in CEN do
			local base, key = mesh:match("^WP(%a+)_(%a+)$")
			if base ~= name then continue end
			local s, t, pl = src[mesh], SA[key], PLAIN[key]
			if not s or not (t or pl) then say("없음 " .. mesh); continue end
			local p = s:Clone(); p:ClearAllChildren(); p.TextureID = ""
			if t then
				local U = function(i) return t[i] and ("rbxassetid://" .. t[i]) or "" end
				local sa = Instance.new("SurfaceAppearance"); sa.Name = "WarehouseSA"
				sa.ColorMap = U(1); sa.NormalMap = U(2); sa.RoughnessMap = U(3); sa.MetalnessMap = U(4); sa.Color = t[5]
				p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.new(1, 1, 1); sa.Parent = p
			else p.Material = pl[1]; p.Color = pl[2] end
			p.Name = key; p.Size = s.MeshSize; p.CFrame = CFrame.new(c); p.Transparency = 0
			p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.Parent = m
		end
		for _, b in cols do
			local p = Instance.new("Part"); p.Name = "Col"; p.Anchored = true; p.Transparency = 1; p.CastShadow = false; p.CanTouch = false
			p.Size = V(b[2] - b[1], b[4] - b[3], b[6] - b[5]); p.CFrame = CFrame.new((b[1] + b[2]) / 2, (b[3] + b[4]) / 2, (b[5] + b[6]) / 2); p.Parent = m
		end
		m.Parent = K
	end
	local old = A:FindFirstChild("Kit17"); if old then old:Destroy() end
	K.Parent = A; lm:Destroy()
	return K
end

-- 놓는 바닥: 지형 + 창고 충돌 + 떨어진 고가 (소품·덩굴은 안 맞음)
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { workspace.Terrain, F.Collision, workspace.Town2_OverpassWest }
local function ground(x, z, y) local r = workspace:Raycast(V(x, y, z), V(0, -14, 0), rp); return r and r.Position.Y, r and r.Instance end
local function foot(m) -- 바닥에 닿는 넓이 (피벗 기준 반폭), 충돌 상자가 없으면 작은 값
	local a, b, pv = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9), m:GetPivot()
	for _, p in m:GetDescendants() do if p:IsA("BasePart") then
		local o = pv:ToObjectSpace(p.CFrame)
		for _, s in { V(1, 1, 1), V(1, 1, -1), V(-1, 1, 1), V(-1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, -1, 1), V(-1, -1, -1) } do
			local q = o * (p.Size / 2 * s); a = a:Min(q); b = b:Max(q)
		end
	end end
	return a, b
end

if STAGE ~= 2 then
	kit()
	local new = Instance.new("Model"); new.Name = "Props"
	for i, r in ITEMS do
		local src = A[r[1]]:FindFirstChild(r[2])
		if not src then say("없음 " .. r[2]); continue end
		local m = src:Clone(); local a, b = foot(src)
		local base = CFrame.new(r[3], 0, r[4]) * CFrame.Angles(0, math.rad(r[5]), 0)
		local k = r[1] == "Wrecks" and .72 or .9                           -- 차는 바퀴 자리쯤
		local ax, bx, az, bz = a.X * k, b.X * k, a.Z * k, b.Z * k
		local h = {}
		for _, u in { { ax, az }, { bx, az }, { bx, bz }, { ax, bz } } do
			local p = base * V(u[1], 0, u[2]); local y = ground(p.X, p.Z, r[6]); if not y then say("바닥 없음 " .. r[2]); y = 0 end
			table.insert(h, V(p.X, y, p.Z))
		end
		local n = (h[3] - h[1]):Cross(h[2] - h[4]).Unit; if n.Y < 0 then n = -n end
		local lim = r[1] == "Wrecks" and 12 or 7                              -- 작은 물건은 울퉁불퉁한 땅에서 너무 눕지 않게
		local tilt = math.deg(math.acos(math.min(1, n.Y))); if tilt > lim then n = Vector3.yAxis:Lerp(n, lim / tilt).Unit; say(("기울기 줄임 %s %.0f도"):format(r[2], tilt)) end
		local c = base * V((ax + bx) / 2, 0, (az + bz) / 2); local y = (h[1].Y + h[2].Y + h[3].Y + h[4].Y) / 4
		local fwd = base.LookVector; local rt = fwd:Cross(n).Unit
		local py = y - ((r[3] - c.X) * n.X + (r[4] - c.Z) * n.Z) / n.Y       -- 피벗 자리에서 평면 높이
		m:PivotTo(CFrame.fromMatrix(V(r[3], py - .02, r[4]), rt, n))
		m.Name = ("%02d_%s"):format(i, r[2]); m:SetAttribute("Src", r[1]); m.Parent = new
	end
	local old = F:FindFirstChild("Props"); if old then old:Destroy() end
	new.Parent = F
	game:GetService("ChangeHistoryService"):SetWaypoint("물류 창고 폐차·소품")
	say(("놓음 %d / %d"):format(#new:GetChildren(), #ITEMS))
	if STAGE == 1 then return table.concat(out, "\n") end
	task.wait()
end

-- 검사 -------------------------------------------------------------------
local bad = 0
local function fail(s) bad += 1; say(s) end
local P = F.Props
for _, m in P:GetChildren() do -- 1) 바닥 틈: 밑면 네 모서리 안쪽 + 가운데
	local a, b = foot(m); local pv, worst, low = m:GetPivot(), 0, 0
	local top = m.Name:find("CK_StoveTop") and 3.5 or 0                    -- 드럼통 위에 얹는 것
	if math.abs(a.Y - top) > .12 then fail(("밑면이 원점과 다름 %s %.2f"):format(m.Name, a.Y)) end
	local k = m:GetAttribute("Src") == "Wrecks" and .72 or .9
	for _, u in { { a.X * k, a.Z * k }, { b.X * k, a.Z * k }, { b.X * k, b.Z * k }, { a.X * k, b.Z * k } } do
		local q = pv * V(u[1], 0, u[2]); local y = ground(q.X, q.Z, q.Y + 3)
		local d = y and q.Y - y or 99; worst = math.max(worst, d); low = math.min(low, d)
	end
	if worst > .25 or low < -.35 or pv.UpVector.Y < .97 then fail(("바닥 %s 뜸 %.2f 박힘 %.2f 기울기 %.1f도"):format(m.Name, worst, -low, math.deg(math.acos(math.min(1, pv.UpVector.Y))))) end
end
-- 2) 겹침: 모든 메시를 정밀 복사본으로, 둘레의 쿼리 꺼진 것은 잠깐 켜고 봄
local tmp = Instance.new("Folder"); tmp.Name = "_소품검사"; tmp.Parent = workspace
local AS, nm = game:GetService("AssetService"), 0
local function precise(p, par, name)
	local ok, q = pcall(function() return AS:CreateMeshPartAsync(p.MeshContent, { CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition }) end)
	if not ok then if p.Size.Magnitude > 2 then fail("정밀 복사 실패 " .. p:GetFullName()) end; return end
	q.Name = name; q.Size = p.Size; q.CFrame = p.CFrame; q.Anchored = true; q.CanCollide = false; q.Transparency = 1; q.Parent = par; nm += 1
end
local mine, env = {}, Instance.new("Folder"); env.Name = "둘레"; env.Parent = tmp
for _, m in P:GetChildren() do
	local f = Instance.new("Folder"); f.Name = m.Name; f.Parent = tmp; mine[m] = f
	for _, p in m:GetDescendants() do if p:IsA("MeshPart") and p.Size.Y > .05 then precise(p, f, p.Name) end end
	for _, q in f:GetChildren() do q.CFrame += V(0, .08, 0) end           -- 바닥에 닿은 면은 겹침으로 안 봄
end
for _, g in { F.Mesh, F.Ivy } do for _, p in g:GetDescendants() do if p:IsA("MeshPart") and not p.Name:find("wear") and not p.Name:find("Moss") and not p.Name:find("paint") then precise(p, env, p.Name) end end end
local changed = {}
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and not p:IsDescendantOf(F) and not p:IsDescendantOf(tmp) and p.Position.X > -720 and p.Position.X < -470 and p.Position.Z < -1690 and p.Position.Z > -1900 then p.CanQuery = true; table.insert(changed, p) end
end
task.wait(.5)
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.MaxParts = 200
local seen = {}
for m, f in mine do
	op.FilterDescendantsInstances = { f, F, workspace.Terrain }
	for _, p in f:GetChildren() do
		for _, q in workspace:GetPartsInPart(p, op) do
			local o = q:IsDescendantOf(tmp) and (q.Parent.Name .. "/" .. q.Name) or q:GetFullName()
			local k = m.Name .. " x " .. o
			if not seen[k] and not (k:find("CK_StoveTop") and k:find("DR_Burnt")) then seen[k] = true; fail("겹침 " .. k:sub(1, 150) .. " (" .. p.Name .. ")") end
		end
	end
end
for _, p in changed do p.CanQuery = false end
tmp:Destroy()
-- 3) 비워 둘 자리: 충돌 상자가 들어오면 안 되는 곳 {이름, x0, x1, z0, z1, y0, y1}
local NOGO = {
	{ "하역문 1", -638.8, -626.8, -1776, -1762, 25, 34 }, { "하역문 2", -619.2, -607.2, -1776, -1762, 25, 34 }, { "하역문 3", -599.5, -587.5, -1776, -1762, 25, 34 },
	{ "하역문 1 안", -638.3, -627.3, -1782, -1777, 29, 38 }, { "하역문 2 안", -618.7, -607.7, -1782, -1777, 29, 38 }, { "하역문 3 안", -588.5 - 10.5, -588, -1782, -1777, 29, 38 }, { "하역문 4 안", -579.3, -568.3, -1782, -1777, 29, 38 }, { "지게차 경사로", -656.2, -645, -1786, -1757, 25, 38 }, { "사람 문", -676, -668, -1786, -1765, 25, 38 },
	{ "북문", -638, -628, -1874, -1855, 25, 37 }, { "동쪽 구멍", -575, -551, -1821, -1805, 25, 38 }, { "달개 남쪽 길", -563.5, -560.5, -1800, -1745, 25, 34 },
	{ "상판 길", -572, -512, -1857, -1823, 25, 48 }, { "상판 끝 길", -533, -500, -1845, -1832, 25, 34 }, { "싸움터", -640, -602, -1844, -1806, 29, 40 },
	{ "천막 앞", -632, -567, -1746, -1738, 25, 34 }, { "계단 서", -681, -653, -1797, -1790, 29, 48 }, { "계단 동", -598, -576, -1853, -1847, 29, 48 },
}
local oi = OverlapParams.new(); oi.FilterType = Enum.RaycastFilterType.Include; oi.FilterDescendantsInstances = { P }
for _, g in NOGO do
	for _, q in workspace:GetPartBoundsInBox(CFrame.new((g[2] + g[3]) / 2, (g[6] + g[7]) / 2, (g[4] + g[5]) / 2), V(g[3] - g[2], g[7] - g[6], g[5] - g[4]), oi) do fail("막음 " .. g[1] .. " x " .. q.Parent.Name) end
end
-- 4) 길찾기 (town2_warehouse.lua 의 14개는 WH_STAGE=2 로 따로)
local PS = game:GetService("PathfindingService")
local G = { { "언덕길→하역문 1 앞", V(-662, 26, -1740), V(-632.8, 25.5, -1766) }, { "언덕길→하역문 3 앞", V(-662, 26, -1740), V(-593.5, 25.5, -1766) }, { "천막 앞→하역문 2 앞", V(-590, 25.5, -1742), V(-613, 25.5, -1766) },
	{ "앞마당→동쪽 달개", V(-640, 25.5, -1752), V(-558, 26, -1791) }, { "동쪽 들→상판 끝", V(-492, 25.5, -1870), V(-528, 25.5, -1839) }, { "동쪽 들 남북", V(-487, 25.5, -1868), V(-490, 25.5, -1796) },
	{ "뒷골목 서→동", V(-674, 25.5, -1869), V(-570, 25.5, -1869) }, { "2층 사무실 남문→동문", V(-670.5, 40.5, -1822), V(-657, 40.5, -1856) }, { "사람 문→1층 사무실", V(-672, 29.5, -1783), V(-670.5, 29.5, -1835) } }
for _, g in G do
	for _, r in { 1.5, 3 } do
		if r == 3 and (g[1]:find("사무실") or g[1]:find("뒷골목")) then continue end
		local path = PS:CreatePath({ AgentRadius = r, AgentHeight = 6, AgentCanJump = false })
		local ok, e = pcall(function() path:ComputeAsync(g[2], g[3]) end)
		local s = ok and path.Status.Name or tostring(e)
		if s ~= "Success" then fail("길 " .. g[1] .. " 반지름 " .. r .. " " .. s) end
	end
end
say(("소품 %d, 정밀 복사 %d, 문제 %d"):format(#P:GetChildren(), nm, bad))
return table.concat(out, "\n"):sub(1, 9000)
