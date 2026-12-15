-- ⑦-10c 꺼진 모닥불·야영 (Kit15) 시험 배치: 바리케이드 D(x -42..-53) 뒤 서쪽 평지 흙 (y 104.5).
-- 배치안 = campfire_build.py 의 CAMP (Blender 좌표, 겹침 0 검사함). 야영 +y(방수포) → 서쪽(-X), 마을 쪽(+X)은 열어 둠.
-- 결과 Workspace.Town2_Props.Camp15 (Model 14), 겹친 것 목록 반환.
local Kit = game:GetService("ServerStorage").Assets.Kit15
local DRUM = game:GetService("ServerStorage").Assets.Kit13.DR_Burnt
local P = workspace.Town2_Props
local CX, CZ = -74, -2082
local L = { -- { 모듈, Blender x, y, yaw(라디안) }
	{ "CF_FireStone", 0, 0, 0 }, { "ST_Log", 0.3, -4.0, 0.1 }, { "ST_Crate", 3.8, -2.6, 0.5 },
	{ "ST_Chair", -3.6, -2.2, 2.11 }, { "ST_ChairFallen", 4.6, 2.4, -0.6 }, { "SL_Tarp", -1, 8.0, 0 },
	{ "SL_Bedroll", -0.9, 7.5, 0.04 }, { "SL_Mattress", 8.5, 4.5, 0.3 }, { "DRUM", -7, -1, 0.8 },
	{ "CK_StoveTop", -7, -1, 0.8 }, { "CK_Cans", -5.2, 1.6, 0.3 }, { "CF_FireBrick", 9, -5, -0.4 },
	{ "ST_Pack", -5.9, 4.5, 0.7 }, { "ST_Wood", 5.3, 8.9, 0.2 },
}
local old = P:FindFirstChild("Camp15"); if old then old:Destroy() end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { workspace.Terrain }
local base = CFrame.new(CX, 0, CZ) * CFrame.Angles(0, math.pi / 2, 0)
local F = Instance.new("Folder"); F.Name = "Camp15"
local placed, bad, ys = {}, {}, {}
for i, e in ipairs(L) do
	local c = base * CFrame.new(e[2], 0, -e[3]) * CFrame.Angles(0, e[4], 0)
	local r = workspace:Raycast(Vector3.new(c.X, 130, c.Z), Vector3.new(0, -40, 0), rp)
	if not r then table.insert(bad, e[1] .. " 땅 없음") end
	local y = r and r.Position.Y or 104.5
	ys[#ys + 1] = string.format("%.2f", y)
	local m = (e[1] == "DRUM" and DRUM or Kit[e[1]]):Clone()
	if e[1] == "DRUM" then c = c * CFrame.Angles(0, math.pi, 0) end -- Kit13 틀은 Kit15 와 Y 180° 다름
	m:PivotTo(c + Vector3.new(0, y, 0))
	m.Name = string.format("%02d_%s", i, m.Name); m.Parent = F
	placed[#placed + 1] = m
end
F.Parent = P
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Exclude; op.FilterDescendantsInstances = { F }
for _, m in ipairs(placed) do -- 이미 있던 것과 (야영 안끼리는 Blender BVH 로 검사함)
	local cf, s = m:GetBoundingBox()
	for _, h in ipairs(workspace:GetPartBoundsInBox(cf, s, op)) do
		if not h:IsA("Terrain") then bad[#bad + 1] = m.Name .. "×" .. h:GetFullName():sub(11, 80) end
	end
end
return #placed .. " 놓음, 땅 " .. table.concat(ys, " ") .. ", 겹침 " .. #bad .. "\n" .. table.concat(bad, "\n")
