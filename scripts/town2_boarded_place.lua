-- Kit14 판자 창·문 시험 배치: ShopStrip 앞면 → Workspace.Town2_Props.Boarded14 (먼저 town2_boarded_setup.lua).
-- 모듈 원점 = 구멍 가운데 x · 지면 · 벽 접촉면 z −1048.6, 바깥(길) = +Z 라 회전 없음.
-- 겹침은 렌더 정점(EditableMesh)으로 확인: 유리 ShopW/E_glass 겹침은 충돌 껍데기(Hull)만이라 가짜.
--   Win75: 창 앞 진열대(ShopE_wood, x −628.3..−624.3 · y ≤3.5 · z −1048.13..−1046.13) 에 판자 왼끝이 박혀 +1.15 옮김
--          (합판은 진열대 뒤 z ≤ −1048.38 이라 안 닿음, 창 왼쪽에 0.7 틈).
--   Lean: 벽 면이 위로 갈수록 앞으로 나옴 (y6 −1048.95, y10.2 −1048.64) → 판자 −0.17, 합판 −0.28 뒤로 붙임.
local K = game:GetService("ServerStorage").Assets.Kit14
local P = workspace.Town2_Props
local F = P:FindFirstChild("Boarded14"); if F then F:Destroy() end
F = Instance.new("Folder"); F.Name = "Boarded14"; F.Parent = P
local Z = -1048.6
local function groundY(x, z)
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Exclude; rp.FilterDescendantsInstances = { F }
	local r = workspace:Raycast(Vector3.new(x, 12, z), Vector3.new(0, -30, 0), rp)
	return r and r.Position.Y or 0.6
end
-- { 모듈, x, 벽에서 앞으로, 바닥 레이캐스트, yaw }
local LIST = {
	{ "BD_Door35", -814.25, 0 }, { "BD_Door25", -568.75, 0 }, { "BD_Win75", -622.6, 0 },
	{ "BD_Win80", -598, 0 }, { "BD_Win30", -548, 0 }, { "BD_Bay15", -803, 0 }, { "BD_Bay11", -611, 0 },
	{ "BD_Lean", -784, 0, true }, { "BD_Fallen", -814.25, 2.3, true, 0.35 },
}
for _, L in ipairs(LIST) do
	local M = K[L[1]]:Clone()
	local y = L[4] and groundY(L[2], Z + L[3] + 1) or 0.6
	M:PivotTo(CFrame.new(L[2], y, Z + L[3]) * CFrame.Angles(0, L[5] or 0, 0))
	M.Parent = F
end
F.BD_Lean.Mesh.CFrame += Vector3.new(0, 0, -0.17)
F.BD_Lean.Ply.CFrame += Vector3.new(0, 0, -0.28)
return #F:GetChildren()
