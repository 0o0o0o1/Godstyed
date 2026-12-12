-- 동쪽 고가 마지막 칸(윗판 z −1920, 접속로 앞) 고침 (2026-12-12, 한 번만 — 다시 돌려도 안전)
-- 방호벽 밑 쐐기 2개가 폭 0.8 대신 76.36 으로 만들어져 도로 80 과 양옆을 하얗게 덮고 있었음 → 옆 칸 치수로. 빠졌던 차선은 같은 크기 옆 칸(z −1768)에서 복사.
local D, N
for _, f in workspace.Town2_Blockout["고가도로"]:GetChildren() do
	local t = f:FindFirstChild("윗판")
	if t and t.Position.X == 840 then
		if math.abs(t.Position.Z + 1920) < 1 then D = f elseif math.abs(t.Position.Z + 1768) < 1 then N = f end
	end
end
local dt, nt = D["윗판"], N["윗판"]
local fixed, n = 0, 0
for _, q in D:GetChildren() do
	if q.Name == "방호벽 밑" and q.Size.Z > 4 then
		local rel = dt.CFrame:ToObjectSpace(q.CFrame)
		q:SetAttribute("OrigSize", q.Size); q:SetAttribute("OrigCFrame", q.CFrame)
		q.Size = Vector3.new(76.36, 1.2, 0.8)
		q.CFrame = dt.CFrame * CFrame.new(rel.X > 0 and 18.4 or -18.4, 1.35, 2) * rel.Rotation
		fixed += 1
	end
end
local RP = workspace.Town2_Props.RoadPaint
for _, q in RP:GetDescendants() do if q:GetAttribute("EndCap") then q:Destroy() end end
for _, q in RP:GetDescendants() do
	if q:IsA("BasePart") then
		local l = nt.CFrame:ToObjectSpace(q.CFrame)
		if math.abs(l.X) < 20 and math.abs(l.Z) < nt.Size.Z / 2 and math.abs(l.Y - 0.75) < 0.3 then
			local c = q:Clone(); c:SetAttribute("EndCap", true); c.CFrame = dt.CFrame * l; c.Parent = q.Parent; n += 1
		end
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Overpass endcap fix")
return ("쐐기 %d 고침, 차선 %d 복사"):format(fixed, n)
