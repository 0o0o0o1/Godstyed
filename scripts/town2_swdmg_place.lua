-- Town2 ⑦-3b 판 맞춤 보도 손상 (Kit5: 균열 C·빠진 판 M·들림 L·깨짐 B, 종류마다 4 변형) 깔기. 마을 place 82342558870429.
-- 키트: scripts/sidewalk_damage_build.py + sidewalk_damage_blender.py → 모델 120431250364588, 원본 ServerStorage.Assets.SidewalkDamage5 (SA 붙임).
-- 결과: Workspace.Town2_Props.SidewalkDamage5 (다시 돌리면 지우고 같은 시드로 새로). 시험 조각 SWDmg_Test 는 지움.
-- 대상: Town2_Blockout 의 MaterialVariant "Town2_Sidewalk" **Part** (회전 0) 만. Union 9개는 판 격자가 어긋나 뺌.
-- 판 격자 (파트마다): u = xmax − x, v = zmax − z, 10 마다 되풀이, 판 (i,j) = U[i]..U[i+1] × V[j]..V[j+1].
--   판 (i,j) 가운데 x = xmax − uc − 10k, z = zmax − vc − 10m. 조각마다 판 (i,j) 하나에 묶임 (그 판 사진 그대로) → 그 자리에만, 회전 없이.
--   MeshPart CFrame = CFrame.new(가운데 + off) (off = exports/sidewalk/dmg/kit5_mesh.json), 같은 이름 _Skirt 도 같이.
-- 고르기: 파트 긴 쪽을 따라 손상 구간 / 멀쩡한 구간을 번갈아 (길이 무작위), 손상 구간 안 판마다 확률 P × 종류 가중치.
--   손상 판끼리 붙음 규칙(아래), , 같은 변형끼리 NEAR 안 금지, 건물·소품·폐차·잔해·연석 겹침 = 판보다 조금 큰 상자 GetPartBoundsInBox.
-- 시험: _G.SWD = { ONLY = {"큰길 동서 보도"}, CLIP = {x0=-900, x1=-456} } 후 실행, 전체는 _G.SWD = nil.
local ONLY, CLIP = nil, nil
local SEED = 20261217
local P = 0.8                   -- 손상 구간 안 판 하나가 손상될 확률 (종류 가중치 곱함). 2026-12-12 사용자 "확률 5배" (처음 0.16)
local W = { C = 1.0, B = 0.75, L = 0.6, M = 0.45 }
local SEG_BAD = { 12, 40 }      -- 손상 구간 길이 (긴 쪽)
local SEG_OK = { 8, 36 }        -- 멀쩡한 구간 길이
local NEAR = 11                 -- 같은 변형끼리 최소 거리 (타일 10 마다 같은 판 자리 → 바로 옆 타일 같은 변형만 막음, 대각 타일 14.1 은 됨). 처음 16
local EDGE = 0.3                -- 파트 가장자리에서 띄울 거리 (_Skirt·빠진 판 데칼이 판보다 0.2~0.35 넓음)
local PADB = 0.25               -- 겹침 검사 상자 = 판 + 둘레 이만큼
if _G.SWD then ONLY = _G.SWD.ONLY; CLIP = _G.SWD.CLIP; if _G.SWD.P then P = _G.SWD.P end; if _G.SWD.NEAR then NEAR = _G.SWD.NEAR end end

local U = { -0.03, 1.815, 3.85, 5.89, 7.94, 9.97 }
local V = { -0.02, 1.97, 3.975, 5.975, 7.97, 9.98 }
-- 조각: 이름, 종류, 판 i, j (0 부터), off(x,y,z), skirt off (없으면 nil)
local PIECES = {
	{ "SW_Crack_A", "C", 1, 0, { 0.0019, 0.004, -0.0011 } },
	{ "SW_Crack_B", "C", 3, 1, { -0.0004, 0.004, 0.0015 } },
	{ "SW_Crack_C", "C", 0, 2, { -0.0004, 0.004, -0.001 } },
	{ "SW_Crack_D", "C", 4, 3, { -0.0006, 0.004, 0.0014 } },
	{ "SW_Miss_A", "M", 2, 1, { 0.0021, 0.004, -0.0007 } },
	{ "SW_Miss_B", "M", 4, 0, { 0.002, 0.004, 0.0015 } },
	{ "SW_Miss_C", "M", 1, 3, { -0.0004, 0.004, -0.0009 } },
	{ "SW_Miss_D", "M", 3, 4, { 0.0022, 0.004, 0.0018 } },
	{ "SW_Lift_A", "L", 0, 0, { -0.0119, -0.0045, 0.0027 }, { -0.001, 0.002, -0.0018 } },
	{ "SW_Lift_B", "L", 2, 2, { 0.0019, -0.056, 0.0088 }, { -0.0012, 0.002, -0.0016 } },
	{ "SW_Lift_C", "L", 3, 2, { -0.1433, -0.0899, 0.0571 }, { -0.0011, 0.002, -0.0016 } },
	{ "SW_Lift_D", "L", 0, 1, { 0.0469, -0.0599, -0.1634 }, { -0.001, 0.002, 0.0009 } },
	{ "SW_Break_A", "B", 1, 1, { -0.0046, -0.0927, -0.0021 }, { 0.0012, 0.002, 0.0009 } },
	{ "SW_Break_B", "B", 4, 4, { -0.0015, -0.1039, 0.0045 }, { -0.0013, 0.002, -0.0015 } },
	{ "SW_Break_C", "B", 2, 3, { 0.0004, -0.098, 0.0084 }, { -0.0012, 0.002, 0.0007 } },
	{ "SW_Break_D", "B", 1, 4, { -0.0019, -0.0982, 0.004 }, { 0.0012, 0.002, -0.0015 } },
}
local BYIJ = {}
for _, pc in PIECES do BYIJ[pc[3] .. "," .. pc[4]] = pc end

local kit = game:GetService("ServerStorage").Assets.SidewalkDamage5
local props = workspace.Town2_Props
for _, n in { "SidewalkDamage5", "SWDmg_Test" } do
	local o = props:FindFirstChild(n); if o then o:Destroy() end
end
local out = Instance.new("Folder"); out.Name = "SidewalkDamage5"

-- 대상 파트
local parts, allSW = {}, {}
for _, d in workspace.Town2_Blockout:GetDescendants() do
	if d:IsA("BasePart") and d.MaterialVariant == "Town2_Sidewalk" then
		table.insert(allSW, d)
		if d:IsA("Part") and d.CFrame.Rotation:FuzzyEq(CFrame.identity, 1e-4) then
			local ok = ONLY == nil
			if ONLY then for _, n in ONLY do if n == d.Name then ok = true end end end
			if ok then table.insert(parts, d) end
		end
	end
end
table.sort(parts, function(a, b)
	if a.Position.X ~= b.Position.X then return a.Position.X < b.Position.X end
	return a.Position.Z < b.Position.Z
end)

-- 겹침 검사: 보도·지형·길표시 빼고 전부 (길 아스팔트는 보도 윗면보다 낮아 상자에 안 걸림, 연석은 +0.1 높아 걸림)
local ovP = OverlapParams.new()
ovP.FilterType = Enum.RaycastFilterType.Exclude
ovP.FilterDescendantsInstances = { workspace.Terrain, workspace.Town2_Blockout["길표시"], table.unpack(allSW) }
local tmpQ = {}
for i, q in workspace:GetDescendants() do
	if q:IsA("BasePart") and not q.CanQuery and not q:IsA("Terrain") then q.CanQuery = true; table.insert(tmpQ, q) end
	if i % 20000 == 0 then task.wait() end
end

local rng = Random.new(SEED)
local placed = {}
local stat = { C = 0, M = 0, L = 0, B = 0, rej_hit = 0, rej_near = 0, rej_adj = 0, slabs = 0 }

local function place(pc, cx, top, cz)
	local src = kit[pc[1]]
	local c = src:Clone()
	c.CFrame = CFrame.new(cx + pc[5][1], top + pc[5][2], cz + pc[5][3])
	c.Name = string.format("%04d_%s", #placed + 1, pc[1])
	c:SetAttribute("SWDmg", pc[2])
	c.Parent = out
	if pc[6] then
		local s = kit[pc[1] .. "_Skirt"]:Clone()
		s.CFrame = CFrame.new(cx + pc[6][1], top + pc[6][2], cz + pc[6][3])
		s.Name = c.Name .. "_Skirt"
		s:SetAttribute("SWDmg", pc[2])
		s.Parent = out
	end
end

for pi, part in parts do
	local sz, pos = part.Size, part.Position
	local xmin, xmax = pos.X - sz.X / 2, pos.X + sz.X / 2
	local zmin, zmax = pos.Z - sz.Z / 2, pos.Z + sz.Z / 2
	local top = pos.Y + sz.Y / 2
	local longX = sz.X >= sz.Z
	-- 긴 쪽을 따라 손상 구간 표 (시작은 무작위 위상)
	local L0, L1 = longX and xmin or zmin, longX and xmax or zmax
	local segs, t, bad = {}, L0 - rng:NextNumber(0, 30), rng:NextNumber() < 0.5
	while t < L1 do
		local len = bad and rng:NextNumber(SEG_BAD[1], SEG_BAD[2]) or rng:NextNumber(SEG_OK[1], SEG_OK[2])
		if bad then table.insert(segs, { t, t + len }) end
		t += len; bad = not bad
	end
	local function inBad(a) for _, s in segs do if a >= s[1] and a <= s[2] then return true end end return false end
	local taken = {}           -- 판 번호 (열, 행) → true
	local nk, nm = math.ceil(sz.X / 10) + 1, math.ceil(sz.Z / 10) + 1
	for k = 0, nk do
		for i = 0, 4 do
			local x0, x1 = xmax - U[i + 2] - 10 * k, xmax - U[i + 1] - 10 * k
			if x0 >= xmin + EDGE and x1 <= xmax - EDGE then
				for m = 0, nm do
					for j = 0, 4 do
						local z0, z1 = zmax - V[j + 2] - 10 * m, zmax - V[j + 1] - 10 * m
						if z0 >= zmin + EDGE and z1 <= zmax - EDGE then
							local cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
							local inClip = CLIP == nil or (cx >= CLIP.x0 and cx <= CLIP.x1)
							local pc = BYIJ[i .. "," .. j]
							if inClip and pc and inBad(longX and cx or cz) then
								stat.slabs += 1
								if rng:NextNumber() < P * W[pc[2]] then
									local col, row = 5 * k + i, 5 * m + j
									-- 붙음 규칙 (2026-12-12 사용자 "더 빽빽하게"): 균열끼리는 붙어도 됨, 그 밖엔 상하좌우 막고 대각선은 허용 (빠진 판끼리만 막음 — 넓은 데칼 모서리 겹침)
									local adj = false
									local kd = pc[2]
									for dc = -1, 1 do for dr = -1, 1 do
										local o = taken[(col + dc) .. "," .. (row + dr)]
										if o and not (o == "C" and kd == "C") then
											if dc == 0 or dr == 0 then adj = true
											elseif o == "M" and kd == "M" then adj = true end
										end
									end end
									local near = false
									if not adj then
										for _, q in placed do
											if q.name == pc[1] and (q.p - Vector3.new(cx, 0, cz)).Magnitude < NEAR then near = true; break end
										end
									end
									if adj then stat.rej_adj += 1
									elseif near then stat.rej_near += 1
									else
										local hits = workspace:GetPartBoundsInBox(CFrame.new(cx, top + 1.53, cz),
											Vector3.new(x1 - x0 + 2 * PADB, 3, z1 - z0 + 2 * PADB), ovP)
										if #hits > 0 then stat.rej_hit += 1
										else
											place(pc, cx, top, cz)
											taken[col .. "," .. row] = pc[2]
											table.insert(placed, { p = Vector3.new(cx, 0, cz), name = pc[1] })
											stat[pc[2]] += 1
										end
									end
								end
							end
						end
					end
				end
			end
		end
	end
	if pi % 4 == 0 then task.wait() end
end
for _, q in tmpQ do q.CanQuery = false end
out.Parent = props
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 SidewalkDamage5")
return string.format("파트 %d | 놓음 %d (균열 %d, 빠짐 %d, 들림 %d, 깨짐 %d) | 후보 판 %d | 버림 막힘 %d, 붙음 %d, 같은 변형 가까움 %d | CanQuery 되돌림 %d",
	#parts, #placed, stat.C, stat.M, stat.L, stat.B, stat.slabs, stat.rej_hit, stat.rej_adj, stat.rej_near, #tmpQ)
