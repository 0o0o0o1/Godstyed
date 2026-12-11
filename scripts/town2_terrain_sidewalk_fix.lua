-- Town2 보도 밑 지형 풀 없애기 (2026-12-12)
-- 지형 장식 풀(Terrain Decoration)이 Grass 재질에서 자라 보도(MaterialVariant Town2_Sidewalk 38개)를 뚫고 솟아
-- 보도 손상 Kit5 를 가림. 사용자 결정: 지형 모양은 그대로 두고 보도 바로 밑 Grass 만 Ground 로 바꿈.
-- 지형 칸이 4 스터드라 영역은 바깥쪽 4 격자로 넓힘 (PAD 2 + 격자 → 보도 가장자리 바깥 2~6 스터드까지 Ground 가 됨).
-- town2_terrain.lua 를 다시 돌리면 이것도 다시 돌릴 것. Studio execute_luau 에 붙여 실행.
local T = workspace.Terrain
local CHS = game:GetService("ChangeHistoryService")
local PAD = 2 -- 처음 PAD 0 으로 돌리니 가장자리 표본 줄에 바깥 칸 풀이 남음 (14032 → 9830) → 2 로 넓힘
local n = 0
for _, p in workspace.Town2_Blockout:GetDescendants() do
	if p:IsA("BasePart") and p.MaterialVariant == "Town2_Sidewalk" then
		local cf, sz = p.CFrame, p.Size
		local mn, mx = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
		for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz2 in { -1, 1 } do
			local w = cf:PointToWorldSpace(Vector3.new(sx * sz.X / 2, sy * sz.Y / 2, sz2 * sz.Z / 2))
			mn = mn:Min(w); mx = mx:Max(w)
		end end end
		local top = mx.Y
		local r = Region3.new(Vector3.new(mn.X - PAD, top - 8, mn.Z - PAD), Vector3.new(mx.X + PAD, top + 4, mx.Z + PAD)):ExpandToGrid(4)
		T:ReplaceMaterial(r, 4, Enum.Material.Grass, Enum.Material.Ground)
		n += 1
	end
end
CHS:SetWaypoint("Town2 보도 밑 지형 풀 없앰")
return "보도 " .. n .. "개 밑 Grass → Ground"
