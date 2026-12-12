-- ⑦-10a 바리케이드 D 자리 (L2 서쪽 끊긴 끝, 차도 x -40 에서 끝, z -2096..-2064, 보도 -2112..-2097 / -2063..-2048).
-- 기존 폐차 2대(154 픽업 -23.7,-2081 / 215 승합 -29.1,-2061.5)가 길 끝을 비스듬히 막고, 그 뒤(서쪽 흙, y 104.5)에 엇갈린 줄.
-- 앞(공격 쪽) = +X (마을 쪽). Kit13 모델 지역 앞 = -Z → yaw -90°.  결과 Workspace.Town2_Props.Barricade13, 겹친 것 목록 반환.
local Kit = game:GetService("ServerStorage").Assets.Kit13
local JB = workspace.Town2_Buildings["검문소 Checkpoint"].Checkpoint.JerseyBarrier
local P = workspace.Town2_Props
local old = P:FindFirstChild("Barricade13"); if old then old:Destroy() end
local F = Instance.new("Folder"); F.Name = "Barricade13"
-- { 조각, x, z, yaw(도, 앞=+X 기준 더할 값) }
local L = {
	{ "SB_Wall_S", -46, -2106, 6 },
	{ "BW_Coil_S", -42.6, -2106.5, -4 },
	{ "DR_Red", -45.8, -2100.6, 0 },
	{ "DR_Fallen", -42.2, -2101.5, 35 },
	{ "JB", -44.5, -2093, 4 },
	{ "SB_Wall_L", -47.6, -2080.5, -3 },
	{ "BW_Coil_L", -43.2, -2081, 2 },
	{ "DR_Burnt", -51, -2086, 0 },
	{ "JB", -44.5, -2068, -6 },
	{ "DR_OD", -49.6, -2064, 0 },
	{ "DR_BurntFallen", -52.5, -2073, 70 },
	{ "SB_Wall_Burst", -47.2, -2056, 5 },
	{ "DR_Blue", -50.5, -2052, 0 },
	{ "SB_Loose", -53, -2095, 25 },
}
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { P }
local placed = {}
for i, e in ipairs(L) do
	local r = workspace:Raycast(Vector3.new(e[2], 130, e[3]), Vector3.new(0, -40, 0), rp)
	local y = r and r.Position.Y or 104.5
	local m
	if e[1] == "JB" then
		m = JB:Clone()
		m:PivotTo(CFrame.new(e[2], y, e[3]) * CFrame.Angles(0, math.rad(90 + e[4]), 0))
		local cf, s = m:GetBoundingBox()
		m:PivotTo(m:GetPivot() + Vector3.new(e[2] - cf.X, y - (cf.Y - s.Y / 2), e[3] - cf.Z))
		m.Name = "JerseyBarrier"
	else
		m = Kit[e[1]]:Clone()
		m:PivotTo(CFrame.new(e[2], y, e[3]) * CFrame.Angles(0, math.rad(-90 + e[4]), 0))
	end
	m.Name = string.format("%02d_%s", i, m.Name)
	m.Parent = F
	placed[#placed + 1] = m
end
F.Parent = P
-- 겹침 검사: 각 모델의 충돌 상자(없으면 메시)를 0.1 줄여 다른 것과
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude
local bad = {}
for _, m in ipairs(placed) do
	op.FilterDescendantsInstances = { m }
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "Dust" and (p.Name == "Col" or not m:FindFirstChild("Col") or m.Name:find("Jersey")) then
			local s = p.Size - Vector3.new(.2, .2, .2)
			for _, h in ipairs(workspace:GetPartBoundsInBox(p.CFrame, s:Max(Vector3.new(.05, .05, .05)), op)) do
				if not h:IsA("Terrain") and h.Name ~= "Dust" then
					bad[#bad + 1] = m.Name .. "×" .. h:GetFullName():sub(11, 70)
				end
			end
		end
	end
end
return #placed .. " 놓음, 겹침 " .. #bad .. "\n" .. table.concat(bad, "\n")
