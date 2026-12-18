-- 주차 빌딩 폐차 22대 (Town2, ⑦-19 ⑤). 자리·변형 원본은 scripts/parking_layout.py CARS.
--   python scripts/parking_layout.py → exports/parking_cars.lua → upload_luau.py ParkingCars → Studio LoadAsset+loadstring. 다시 실행하면 Cars 를 새로 만듦 (겹쳐 생기지 않음).
-- 결과 Workspace.Town2_Parking.Cars. 빨간 자리 상자 CarSlots → ServerStorage.Town2_ParkingCarSlots.
-- yaw 0 = 앞이 남쪽(+z), 90 = 동쪽. 폐차 모델 앞 = −X, 피벗 = 바닥 가운데 → 모델 각도 = yaw + 90.
local SS = game:GetService("ServerStorage")
local V = Vector3.new
local CARS = { -- 층, x, z, yaw, 모델
--@CARS@
}
local Y = { 25, 37, 49, 61, 73, 85 }
local F, LIB = workspace.Town2_Parking, SS.Assets.Wrecks
for _, c in CARS do assert(LIB:FindFirstChild(c[5]), "모델 없음 " .. c[5]) end

local new = Instance.new("Model"); new.Name = "Cars"
for i, c in CARS do
	local m = LIB[c[5]]:Clone()
	m.Name = ("%02d_%s"):format(i, c[5])
	m:PivotTo(CFrame.new(c[2], Y[c[1] + 1], c[3]) * CFrame.Angles(0, math.rad(c[4] + 90), 0))
	m:SetAttribute("Box", (select(2, LIB[c[5]]:GetBoundingBox()))) -- 돌리기 전 크기 (길이 x · 높이 · 폭 z)
	m:SetAttribute("Floor", c[1]); m.Parent = new
end
for _, o in F:GetChildren() do if o.Name == "Cars" then o:Destroy() end end
new.Parent = F
local slots = F:FindFirstChild("CarSlots")
if slots then
	local old = SS:FindFirstChild("Town2_ParkingCarSlots"); if old then old:Destroy() end
	slots.Name = "Town2_ParkingCarSlots"; slots.Parent = SS
end
task.wait()

-- 검사 1: 바퀴 밑 바닥 (충돌 상자에 레이), 보이는 메시 가장 낮은 점과 바닥 차이
local out, bad = {}, 0
local function fail(s) bad += 1; table.insert(out, s) end
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { F.Collision }
for _, m in new:GetChildren() do
	local pv, bs = m:GetPivot(), m:GetAttribute("Box")
	for _, u in { { 0, 0 }, { .33, .4 }, { -.33, .4 }, { .33, -.4 }, { -.33, -.4 } } do
		local p = (pv * CFrame.new(bs.X * u[1], 3, bs.Z * u[2])).Position
		local r = workspace:Raycast(p, V(0, -8, 0), rp)
		if not r or math.abs(r.Position.Y - pv.Y) > .02 then fail(("바닥 어긋남 %s %s"):format(m.Name, r and ("%.2f"):format(r.Position.Y - pv.Y) or "없음")) end
	end
	local low = 1e9 -- 차는 좌우로만 돌려서 (기울임 없음) 부품 아래 면 = 가운데 − 높이/2
	for _, p in m:GetDescendants() do if p:IsA("MeshPart") then low = math.min(low, p.Position.Y - p.Size.Y / 2 - pv.Y) end end
	if math.abs(low) > .05 then fail(("뜸/박힘 %s %.2f"):format(m.Name, low)) end
end
-- 검사 2: 겹침 — 차 전체 크기 상자 (거울 포함) 로 충돌 상자·다른 차 상자·건물 메시(정밀 복사본, 바닥에 붙은 낡음 조각 뺌)
local tmp = Instance.new("Folder"); tmp.Name = "_폐차검사"; tmp.Parent = workspace
local AS, nMesh = game:GetService("AssetService"), 0
for _, p in F.Mesh:GetDescendants() do
	if p:IsA("MeshPart") and not p.Name:find("Wear") then
		local ok, q = pcall(function() return AS:CreateMeshPartAsync(p.MeshContent, { CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition }) end)
		if ok then
			q.Name = p.Name; q.Size = p.Size; q.CFrame = p.CFrame; q.Anchored = true; q.Transparency = 1; q.CanCollide = false; q.Parent = tmp; nMesh += 1
		else fail("정밀 복사 실패 " .. p.Name) end
	end
end
local boxes = {}
for _, m in new:GetChildren() do
	local bs = m:GetAttribute("Box")
	local b = Instance.new("Part"); b.Name = "차 " .. m.Name; b.Anchored = true; b.CanCollide = false; b.Transparency = 1
	b.Size = bs - V(0, .2, 0); b.CFrame = m:GetPivot() * CFrame.new(0, bs.Y / 2 + .1, 0); b.Parent = tmp; table.insert(boxes, b)
end
task.wait()
local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include; op.FilterDescendantsInstances = { F.Collision, tmp }; op.MaxParts = 100
for _, b in boxes do
	local seen = {}
	for _, q in workspace:GetPartsInPart(b, op) do
		local k = q.Parent.Name .. "/" .. q.Name
		if not seen[k] then seen[k] = true; fail(b.Name .. " x " .. k) end
	end
end
tmp:Destroy()
game:GetService("ChangeHistoryService"):SetWaypoint("주차 빌딩 폐차 배치")
return ("폐차 %d, 자리 상자 남음 %s, 정밀 메시 %d, 문제 %d\n"):format(#new:GetChildren(), tostring(F:FindFirstChild("CarSlots") ~= nil), nMesh, bad) .. table.concat(out, "\n", 1, math.min(#out, 40))
