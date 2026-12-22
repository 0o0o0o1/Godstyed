-- place.lua(폐차) + lamps.lua(가로등) 다음에 한 번 (2026-12-22): 건물·옹벽에 박힌 차 빼기, 차에 깔린 길가 물건 보관함으로, 트럭 길 안 조각 치우기.
-- 되돌리기: ServerStorage.Town2_FurnitureHit 안의 것을 Town2_Props.StreetFurniture 로 옮김.
local T = workspace.Town2_Props
local out = {}
local DROP = { "P_R1_14_", "P_N2_06_", "197_Wreck_Pickup_Rust_Gray" }
local dropped = 0
for _, m in T.Wrecks:GetChildren() do
	for _, n in DROP do
		if m.Name:sub(1, #n) == n then m:Destroy() dropped += 1 break end
	end
end
-- 더미에서 튕겨 나간 차 (가운데에서 90 넘게 떨어짐)
local groups = {}
for _, f in { T.Wrecks, T:FindFirstChild("WrecksOverpass") } do
	for _, m in f:GetChildren() do
		local g = m.Name:match("^P_(%w+)_")
		if g then groups[g] = groups[g] or {} table.insert(groups[g], m) end
	end
end
for g, l in groups do
	local xs, zs = {}, {}
	for _, m in l do local p = m:GetBoundingBox().Position table.insert(xs, p.X) table.insert(zs, p.Z) end
	table.sort(xs) table.sort(zs)
	local mx, mz = xs[(#xs + 1) // 2], zs[(#zs + 1) // 2]
	for _, m in l do
		local p = m:GetBoundingBox().Position
		local d = math.sqrt((p.X - mx) ^ 2 + (p.Z - mz) ^ 2)
		if d > 105 then table.insert(out, ("%s far %.0f"):format(m.Name, d)) m:Destroy() dropped += 1 end
	end
end
local box = game.ServerStorage:FindFirstChild("Town2_FurnitureHit") or Instance.new("Folder")
box.Name = "Town2_FurnitureHit" box.Parent = game.ServerStorage
for _, m in box:GetChildren() do m.Parent = T.StreetFurniture end
local op = OverlapParams.new()
op.FilterType = Enum.RaycastFilterType.Include
op.FilterDescendantsInstances = { T.StreetFurniture, T:FindFirstChild("StreetLamps2") }
local moved, i = 0, 0
for _, f in { T.Wrecks, T:FindFirstChild("WrecksOverpass") } do
	for _, m in f:GetChildren() do
		for _, b in m:GetDescendants() do
			if b:IsA("BasePart") and b.Transparency < 1 and b.Size.Magnitude > 6 then
				for _, p in workspace:GetPartsInPart(b, op) do
					local x = p
					while x.Parent and x.Parent ~= T.StreetFurniture and x.Parent.Name ~= "StreetLamps2" do x = x.Parent end
					if x.Parent == T.StreetFurniture then x.Parent = box moved += 1 elseif x.Parent then x:Destroy() moved += 1 end
				end
			end
		end
		i += 1
		if i % 40 == 0 then task.wait() end
	end
end
-- 트럭 길 안 조각·자국 아닌 것
local Path = loadstring(game.ReplicatedFirst.Town2Arrival:FindFirstChild("Path", true).Source)()
local gone = 0
for _, m in T.WreckBits:GetChildren() do
	if m:IsA("Model") then
		local p = m:GetBoundingBox().Position
		for t = 0, Path.STOP_AT, 0.15 do
			local l = Path.truck(t):PointToObjectSpace(p)
			if math.abs(l.X) < 8.5 and math.abs(l.Z) < 19 then m:Destroy() gone += 1 break end
		end
	end
end
-- 조각이 뜨거나 묻혔는지
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.FilterDescendantsInstances = { T.Wrecks, T.WrecksOverpass, T.WreckBits, T.Nature10 }
local fixed, bad = 0, 0
for _, m in T.WreckBits:GetChildren() do
	if m:IsA("Model") then
		local c, s = m:GetBoundingBox()
		local h = math.abs(c.RightVector.Y) * s.X / 2 + math.abs(c.UpVector.Y) * s.Y / 2 + math.abs(c.LookVector.Y) * s.Z / 2
		local r = workspace:Raycast(c.Position + Vector3.new(0, 4, 0), Vector3.new(0, -40, 0), rp)
		if r then
			local gap = c.Y - h - r.Position.Y
			if gap > 0.35 and gap < 3 or gap < -0.5 then m:PivotTo(m:GetPivot() - Vector3.new(0, gap + 0.04, 0)) fixed += 1 end
			if gap > 3 then bad += 1 m:Destroy() end
		else m:Destroy() bad += 1 end
	end
end
return ("뺀 차 %d, 치운 길가 물건 %d, 길 안 조각 %d, 높이 맞춘 조각 %d, 지운 조각 %d\n"):format(dropped, moved, gone, fixed, bad) .. table.concat(out, "\n")
