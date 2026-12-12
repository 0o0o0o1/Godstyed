-- 고가 교각 받침을 분리대 안으로 (2026-12-12, 다시 돌려도 안전: 새 받침을 지우고 다시 만듦)
-- 큰길 고가 교각 7 + L1 고가 교각 16 의 둥근 `기둥 밑`(지름 7.4)이 분리대(폭 6) 밖 차도를 양쪽 0.7 덮고 있었음.
-- → 길 방향으로 긴 여덟모 콘크리트 보호 받침 (폭 5.6, 길이 9, 분리대 위 0.7, 윗 모서리 경사. 밑 0.12 는 분리대에 묻힘).
--   분리대 끝에서 4 떨어진 교각 (큰길 x 240·392·488) 은 끝에서 0.3 안쪽까지만 = 길이 7.4.
--   폐차 바퀴가 받침 끝에 닿는 교각 (SHORT: 큰길 760, L1 −376·360) 도 길이 7.4.
-- 원래 파트: ServerStorage.Town2_PierFootingReplaced (속성 OrigParent, ObjectValue OrigModel, CFrame 그대로). 동쪽 고가 교각 14 는 흙 위라 그대로.
-- 빌더(town2_blockout_builder.lua P 줄)에도 같은 모양이 있음 — 치수를 바꾸면 둘 다.
local W, LEN, UP, SUNK, GAP = 5.6, 9, 0.7, 0.12, 0.3
local SHORT = {["큰길 고가 교각760"] = true, ["L1 고가 교각-376"] = true, ["L1 고가 교각360"] = true}
local TB = workspace.Town2_Blockout
local SS = game:GetService("ServerStorage")
local keep = SS:FindFirstChild("Town2_PierFootingReplaced")
if not keep then keep = Instance.new("Folder"); keep.Name = "Town2_PierFootingReplaced"; keep.Parent = SS end

-- 여덟모 받침 하나 (원점 = 윗면 가운데, 길 방향 = X)
local function footing(half)
	local tmp = Instance.new("Folder"); tmp.Name = "Town2_tmpFooting"; tmp.Parent = workspace
	local at = Vector3.new(0, 3000, 0)
	local b = Instance.new("Part"); b.Anchored = true
	b.Size = Vector3.new(half * 2, UP + SUNK, W); b.CFrame = CFrame.new(at - Vector3.new(0, (UP + SUNK) / 2, 0)); b.Parent = tmp
	local cut = {}
	local function plane(pt, n) -- pt 를 지나는 면 바깥(n 쪽)을 잘라 냄
		n = n.Unit
		local c = Instance.new("Part"); c.Anchored = true; c.Size = Vector3.new(30, 30, 10)
		c.CFrame = CFrame.lookAt(at + pt + n * 5, at + pt + n * 10, math.abs(n.Y) > 0.9 and Vector3.xAxis or Vector3.yAxis)
		c.Parent = tmp; table.insert(cut, c)
	end
	local CX, CZ, RISE = 2.0, 1.7, 0.3 -- 귀퉁이 자름(길 방향·폭 방향), 경사 높이
	local function slope(pt, n, inset) plane(pt - Vector3.new(0, RISE, 0), n.Unit * RISE + Vector3.new(0, inset, 0)) end
	for _, s in {1, -1} do
		slope(Vector3.new(0, 0, s * W / 2), Vector3.new(0, 0, s), 0.2)
		slope(Vector3.new(s * half, 0, 0), Vector3.new(s, 0, 0), 0.55)
		for _, t in {1, -1} do
			local pt, n = Vector3.new(s * half, 0, t * (W / 2 - CZ)), Vector3.new(s * CZ, 0, t * CX)
			plane(pt, n); slope(pt, n, 0.4)
		end
	end
	local u = b:SubtractAsync(cut, Enum.CollisionFidelity.Hull)
	u.Anchored = true; u.UsePartColor = true; u.Name = "기둥 밑"
	local off = u.CFrame - at
	u.Parent = nil; tmp:Destroy()
	return u, off
end

local medians = {}
for _, p in TB["길"]:GetChildren() do if p.Name == "분리대" then table.insert(medians, p) end end
local made, out = {}, {}
for _, m in TB["고가도로"]:GetChildren() do
	if m.Name == "큰길 고가 교각" or m.Name == "L1 고가 교각" then
		local col = m["기둥"]
		local c = col.Position
		local md
		for _, q in medians do
			if math.abs(q.Position.Z - c.Z) < 0.5 and math.abs(q.Position.X - c.X) < q.Size.X / 2 and math.abs(q.Position.Y - (c.Y - col.Size.X / 2)) < 2 then md = q end
		end
		if not md then table.insert(out, ("분리대 없음 %s x%.0f"):format(m.Name, c.X)); continue end
		local half = math.min((SHORT[m.Name .. math.round(c.X)] and 7.4 or LEN) / 2, md.Size.X / 2 - math.abs(md.Position.X - c.X) - GAP)
		half = math.round(half * 100) / 100
		if not made[half] then local u, off = footing(half); made[half] = {u, off, 0} end
		for _, o in m:GetChildren() do
			if o.Name == "기둥 밑" then
				if o:GetAttribute("PierFooting") then o:Destroy()
				else
					o:SetAttribute("OrigParent", m:GetFullName())
					local ov = Instance.new("ObjectValue"); ov.Name = "OrigModel"; ov.Value = m; ov.Parent = o
					o.Parent = keep
				end
			end
		end
		local n = made[half][1]:Clone()
		n.Color, n.Material, n.MaterialVariant = col.Color, col.Material, col.MaterialVariant
		n.CFrame = made[half][2] + Vector3.new(c.X, md.Position.Y + md.Size.Y / 2 + UP, c.Z)
		n:SetAttribute("PierFooting", true)
		n.Parent = m
		made[half][3] += 1
	end
end
for h, v in made do table.insert(out, ("길이 %.1f: %d개, 크기 %s"):format(h * 2, v[3], tostring(v[1].Size))) end
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 pier footing")
return table.concat(out, "\n") .. "\n보관 " .. #keep:GetChildren()
