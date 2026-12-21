-- 빌라 폐차·소품 배치 + 검사 (Town2, 2026-12-21, 인수인계 ⑦-25 ⑤). 마을 place 에서 실행, 다시 실행 가능. 자리 표 ITEMS 는 여기가 원본.
--   python scripts/upload_luau.py VillaPropsPlace scripts/villa_props_place.lua → Studio LoadAsset + loadstring
-- _G.VP_STAGE = 0 지우기 / 1 배치 / 2 검사 (기본 = 1 다음 2).  출력 Workspace.Town2_Villa.Props.
-- 새로 만든 것 없음: 맵 것 ServerStorage.Assets.Wrecks·Kit12(벽 잔해)·Kit13(드럼·모래주머니)·Kit15(야영)·Kit16(버려진 짐)·Kit17(창고 소품). 다른 폴더는 건드리지 않음.
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local STAGE = _G.VP_STAGE
local Y_, R_ = 112, 153                   -- 레이 시작 높이: 마당·담 밖(땅 104.5, 포장 104.75) / 서·동 옥상(148.5)
local W, K12, K13, K15, K16, K17 = "Wrecks", "Kit12", "Kit13", "Kit15", "Kit16", "Kit17"
local ITEMS = { -- 묶음, 이름, x, z, 각도(yaw), 레이를 쏘기 시작할 높이
	-- 폐차 3 = 북쪽 마당 주차 (앞 = 모델 −X). 대문 x −191..−171·담 틈 x −262..−250 → 현관 길은 비움
	{ W, "Wreck_Hatch_Rust_White", -276, -2044.4, 3, Y_ }, { W, "Wreck_Sedan_Rust_Red", -221, -2050.5, 0, Y_ }, { W, "Wreck_Pickup_Rust_Blue", -87, -2045, 184, Y_ },
	-- 북쪽 마당 (분리수거장 옆 · 서쪽 동 현관 옆 피난 짐 · 자전거 거치대 옆 · 낮은 담 밑 · 동쪽 동 현관 옆)
	{ K17, "WP_BoxSpill", -271, -2054.5, 20, Y_ }, { K16, "AB_CaseOpen", -237.5, -2050.5, 40, Y_ }, { K16, "AB_Clothes", -235, -2041.8, 110, Y_ },
	{ K13, "DR_Red", -238.6, -2038.2, 0, Y_ }, { K17, "WP_Tires", -140, -2053, 15, Y_ }, { K13, "DR_Fallen", -116, -2054.5, 80, Y_ },
	{ K16, "AB_Duffel", -100.5, -2034.2, 30, Y_ }, { K16, "AB_CartFallen", -150, -2043, 30, Y_ },
	-- 놀이터 옆 (긴 의자 남쪽 끝)
	{ K16, "AB_StrollerFallen", -207.5, -1995.5, 100, Y_ },
	-- 남쪽 마당 (무너진 모서리 옆 벽돌 잔해 · 떨어진 베란다 아래 흩어진 짐)
	{ K12, "WR_Heap_M_Red", -121, -1958.5, 5, Y_ }, { K12, "WR_Scat_B_Red", -107, -1956, 20, Y_ }, { K12, "WR_Slab_Red", -170, -1954.5, 30, Y_ },
	{ K12, "WR_Scat_A_Red", -238, -1962, 0, Y_ }, { K16, "AB_Clothes", -268, -1957, 10, Y_ }, { K15, "ST_ChairFallen", -283, -1964.5, 40, Y_ },
	{ K13, "DR_BurntFallen", -230, -1953, 120, Y_ },
	-- 서쪽 담 밖 골목 (x −304 연석 ~ −294 담, 가운데 길은 비움)
	{ K12, "WR_Plas_S_Plas", -297, -2040, 90, Y_ }, { K13, "DR_Red", -296.2, -2010, 0, Y_ }, { K16, "AB_Case", -297, -1985, 0, Y_ }, { K16, "AB_CartFallen", -297, -1968, 95, Y_ },
	-- 북쪽 담 밖 보도 (담 틈·대문 앞 비움)
	{ K13, "DR_OD", -276, -2063.5, 0, Y_ }, { K12, "WR_Scat_A_Red", -243, -2063.5, 0, Y_ }, { K17, "WP_ConeFallen", -158, -2062, 70, Y_ },
	-- 서쪽 동 옥상 = 생존자가 머문 자리 (북서 구석, 계단 문 x −253..−247 · 옥탑방 문 · 평상 길은 비움) + 남쪽 난간벽 망보는 모래주머니
	{ K15, "SL_Mattress", -282, -2027.5, 90, R_ }, { K15, "SL_Bedroll", -281.5, -2018.5, 85, R_ }, { K13, "DR_Burnt", -274.5, -2023, 200, R_ }, { K15, "CK_StoveTop", -274.5, -2023, 20, R_ },
	{ K15, "CK_Cans", -271.5, -2018.5, 60, R_ }, { K15, "ST_Crate", -284, -2012, 10, R_ }, { K15, "ST_Chair", -270, -2028, 130, R_ }, { K15, "ST_Pack", -277, -2030.2, 80, R_ },
	{ K13, "SB_Wall_S", -236, -1984, 0, R_ }, { K13, "DR_Blue", -219, -1990, 0, R_ },
	-- 동쪽 동 옥상 (텃밭 상자 옆 빗물 통, 넘어진 의자)
	{ K13, "DR_Blue", -84, -1987.5, 0, R_ }, { K15, "ST_ChairFallen", -100, -1990, 50, R_ },
}
local F = workspace.Town2_Villa
local A = SS.Assets
local out = {}
local function say(s) table.insert(out, s) end
if STAGE == 0 then local o = F:FindFirstChild("Props"); if o then o:Destroy() end return "지움" end

-- 놓는 바닥: 지형 + 빌라 충돌 (소품·덩굴은 안 맞음)
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { workspace.Terrain, F.Collision }
local function ground(x, z, y) local r = workspace:Raycast(V(x, y, z), V(0, -14, 0), rp); return r and r.Position.Y, r and r.Instance end
local function foot(m) -- 피벗 기준 범위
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
	local new = Instance.new("Model"); new.Name = "Props"
	for i, r in ITEMS do
		local src = A[r[1]]:FindFirstChild(r[2])
		if not src then say("없음 " .. r[2]); continue end
		if src:IsA("BasePart") then                                         -- Kit12 벽 잔해 = 메시 하나 (원점 = 가운데) → 밑면 피벗 모델로 감쌈
			local w = Instance.new("Model"); w.Name = src.Name; local q = src:Clone(); q.CFrame = CFrame.new(0, src.Size.Y / 2, 0); q.Parent = w; w.WorldPivot = CFrame.new(); src = w
		end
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
		local lim = r[1] == "Wrecks" and 12 or 7
		local tilt = math.deg(math.acos(math.min(1, n.Y))); if tilt > lim then n = Vector3.yAxis:Lerp(n, lim / tilt).Unit; say(("기울기 줄임 %s %.0f도"):format(r[2], tilt)) end
		local c = base * V((ax + bx) / 2, 0, (az + bz) / 2); local y = (h[1].Y + h[2].Y + h[3].Y + h[4].Y) / 4
		local fwd = base.LookVector; local rt = fwd:Cross(n).Unit
		local py = y - ((r[3] - c.X) * n.X + (r[4] - c.Z) * n.Z) / n.Y
		m:PivotTo(CFrame.fromMatrix(V(r[3], py - .02, r[4]), rt, n))
		m.Name = ("%02d_%s"):format(i, r[2]); m:SetAttribute("Src", r[1]); m.Parent = new
	end
	local old = F:FindFirstChild("Props"); if old then old:Destroy() end
	new.Parent = F
	game:GetService("ChangeHistoryService"):SetWaypoint("빌라 폐차·소품")
	say(("놓음 %d / %d"):format(#new:GetChildren(), #ITEMS))
	if STAGE == 1 then return table.concat(out, "\n") end
	task.wait()
end

-- 검사 -------------------------------------------------------------------
local bad = 0
local function fail(s) bad += 1; say(s) end
local P = F.Props
for _, m in P:GetChildren() do -- 1) 바닥 틈: 밑면 네 모서리 안쪽
	local a, b = foot(m); local pv, worst, low = m:GetPivot(), 0, 0
	local top = m.Name:find("CK_StoveTop") and 3.5 or 0
	if math.abs(a.Y - top) > .12 then fail(("밑면이 원점과 다름 %s %.2f"):format(m.Name, a.Y)) end
	local k = m:GetAttribute("Src") == "Wrecks" and .72 or .9
	for _, u in { { a.X * k, a.Z * k }, { b.X * k, a.Z * k }, { b.X * k, b.Z * k }, { a.X * k, b.Z * k } } do
		local q = pv * V(u[1], 0, u[2]); local y = ground(q.X, q.Z, q.Y + 3)
		local d = y and q.Y - y or 99; worst = math.max(worst, d); low = math.min(low, d)
	end
	if worst > .25 or low < -.35 or pv.UpVector.Y < .97 then fail(("바닥 %s 뜸 %.2f 박힘 %.2f 기울기 %.1f도"):format(m.Name, worst, -low, math.deg(math.acos(math.min(1, pv.UpVector.Y))))) end
end
-- 2) 겹침: 소품·빌라 메시·덩굴은 정밀 복사본, 둘레의 쿼리 꺼진 것은 잠깐 켜고 봄. 빌라 충돌 상자도 봄 (바닥 닿은 면은 +0.08 올려 뺌)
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
	for _, p in m:GetDescendants() do
		if p:IsA("MeshPart") and p.Size.Y > .05 then precise(p, f, p.Name)
		elseif p:IsA("BasePart") and not p:IsA("MeshPart") and p.Transparency < 1 then local q = p:Clone(); q:ClearAllChildren(); q.CanQuery = true; q.Transparency = 1; q.Parent = f end
	end
	for _, q in f:GetChildren() do q.CFrame += V(0, .2, 0) end           -- 바닥에 닿은 면은 겹침으로 안 봄 (정밀 복사본 판정 여유 ≈ 0.15)
	if #f:GetChildren() == 0 then fail("복사본 없음 " .. m.Name) end
	task.wait()
end
for _, g in { F.Mesh, F.Ivy } do for _, p in g:GetDescendants() do if p:IsA("MeshPart") and not p.Name:find("wear") and not p.Name:find("Moss") then precise(p, env, p.Name) end end end
for _, p in F.Collision:GetDescendants() do if p:IsA("BasePart") then local q = p:Clone(); q:ClearAllChildren(); q.Name = "충돌 " .. p.Name; q.CanQuery = true; q.Transparency = 1; q.Parent = env end end
local changed = {}
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and not p:IsDescendantOf(F) and not p:IsDescendantOf(tmp) and p.Position.X > -330 and p.Position.X < -40 and p.Position.Z < -1930 and p.Position.Z > -2090 then p.CanQuery = true; table.insert(changed, p) end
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
-- 3) 비워 둘 자리: 소품이 들어오면 안 되는 곳 {이름, x0, x1, z0, z1, y0, y1}
local NOGO = {
	{ "대문 길", -192, -170, -2070, -2040, 104.6, 113 }, { "북쪽 담 틈 → 서쪽 동 현관", -263, -249, -2070, -2041, 104.6, 113 },
	{ "서쪽 동 현관", -252, -240, -2047, -2036, 104.6, 113 }, { "동쪽 동 현관", -116, -104, -2041, -2030, 104.6, 113 },
	{ "놀이터", -207, -165, -2044, -1999, 104.6, 120 }, { "정자", -203, -181, -1978, -1958, 104.6, 118 },
	{ "잔해 비탈 윗면", -166, -132, -1994, -1978, 104.6, 125 }, { "전망대 샛길", -76, -60, -2004, -1988, 104.6, 113 },
	{ "동쪽 담 바깥 (절벽 계단 길)", -69, -55, -2062, -1944, 104.6, 113 },
	{ "서쪽 동 베란다 계단 서", -280, -271, -1970, -1962, 104.6, 112 }, { "서쪽 동 베란다 계단 동", -229, -220, -1970, -1962, 104.6, 112 }, { "동쪽 동 베란다 계단", -93, -84, -1968, -1962, 104.6, 112 },
	{ "서쪽 골목 가운데", -302, -299.5, -2070, -1946, 104.6, 112 },
	{ "서쪽 동 옥상 계단 문", -254, -246, -2010, -2002, 148.6, 157 }, { "서쪽 동 옥탑방 문", -234, -226, -2011, -2005, 148.6, 157 }, { "서쪽 동 평상", -281, -269, -2003, -1993, 148.6, 155 },
	{ "동쪽 동 옥상 계단 문", -118, -110, -2003, -1997, 148.6, 157 },
}
local oi = OverlapParams.new(); oi.FilterType = Enum.RaycastFilterType.Include; oi.FilterDescendantsInstances = { P }
local cq = {}
for _, p in P:GetDescendants() do if p:IsA("BasePart") and not p.CanQuery then p.CanQuery = true; table.insert(cq, p) end end
for _, g in NOGO do
	for _, q in workspace:GetPartBoundsInBox(CFrame.new((g[2] + g[3]) / 2, (g[6] + g[7]) / 2, (g[4] + g[5]) / 2), V(g[3] - g[2], g[7] - g[6], g[5] - g[4]), oi) do
		local mm = q; while mm.Parent ~= P do mm = mm.Parent end
		fail("막음 " .. g[1] .. " x " .. mm.Name)
	end
end
for _, p in cq do p.CanQuery = false end
-- 4) 길찾기 (town2_villa.lua 의 61개는 VL_STAGE=2 로 따로)
local PS = game:GetService("PathfindingService")
local g = 106
local G = { { "서쪽 골목 남북", V(-299, g, -2066), V(-299, g, -1950) }, { "북쪽 보도 동서", V(-290, g, -2064), V(-80, g, -2062) },
	{ "대문→동쪽 동 현관", V(-181, g, -2060), V(-110, g, -2038) }, { "대문→서쪽 동 현관", V(-181, g, -2060), V(-246, g, -2044) },
	{ "서쪽 동 현관→분리수거장", V(-246, g, -2044), V(-265, g, -2054) }, { "남쪽 마당 서→동", V(-285, g, -1952), V(-120, g, -1952) },
	{ "서쪽 동 옥상 계단 문→평상", V(-250, 150, -2006), V(-275, 150, -1990) }, { "서쪽 동 옥상 계단 문→야영 자리", V(-250, 150, -2006), V(-277, 150, -2024) } }
for _, q in G do
	for _, r in { 1.5, 3 } do
		if r == 3 and q[1]:find("골목") then continue end
		local path = PS:CreatePath({ AgentRadius = r, AgentHeight = 6, AgentCanJump = false })
		local ok, e = pcall(function() path:ComputeAsync(q[2], q[3]) end)
		local s = ok and path.Status.Name or tostring(e)
		if s ~= "Success" then fail("길 " .. q[1] .. " 반지름 " .. r .. " " .. s) end
	end
end
say(("소품 %d, 정밀 복사 %d, 문제 %d"):format(#P:GetChildren(), nm, bad))
return table.concat(out, "\n"):sub(1, 9000)
