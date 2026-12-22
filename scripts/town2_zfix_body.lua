-- 겹쳐서 깜빡이는 면 고치기 (2026-12-22, 목록은 scripts/map_zfix_make.py 가 앞에 붙임).
-- _G.ZF = "undo" 로 실행하면 되돌림 (파트 속성 ZF0·ZS0 = 원래 자리·크기, 통째 중복은 ServerStorage.Town2_Duplicates).
local SS = game:GetService("ServerStorage")
local mode = _G.ZF
_G.ZF = nil
local n = 0
if mode == "undo" then
	for i, p in workspace:GetDescendants() do
		local c = p:GetAttribute("ZF0")
		if c then
			p.Size = p:GetAttribute("ZS0")
			p.CFrame = c
			p:SetAttribute("ZF0", nil)
			p:SetAttribute("ZS0", nil)
			n += 1
		end
		if i % 8000 == 0 then
			task.wait()
		end
	end
	local box, m = SS:FindFirstChild("Town2_Duplicates"), 0
	if box then
		for _, o in box:GetChildren() do
			local p = o:FindFirstChildWhichIsA("BasePart")
			if p then
				p.Parent = o.Value or workspace
				m += 1
			end
		end
		box:Destroy()
	end
	return ("되돌림 %d, 중복 %d"):format(n, m)
end
local function key(x, y, z)
	return ("%d,%d,%d"):format(x, y, z)
end
local function r2(t)
	return math.round(t * 2)
end
local map = {}
local skip = { Wrecks = true, WrecksOverpass = true, WreckBits = true }
local function walk(root)
	for i, p in root:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 0.98 then
			local k = key(r2(p.Position.X), r2(p.Position.Y), r2(p.Position.Z))
			map[k] = map[k] or {}
			table.insert(map[k], p)
		end
		if i % 8000 == 0 then
			task.wait()
		end
	end
end
for _, c in workspace:GetChildren() do
	if c.Name == "Town2_Props" then
		for _, d in c:GetChildren() do
			if not skip[d.Name] then
				walk(d)
			end
		end
	elseif c.Name:find("^Town2_") and not c.Name:find("_Merged") then
		walk(c)
	end
end
local function near(pos)
	local l = {}
	for dx = -1, 1 do
		for dy = -1, 1 do
			for dz = -1, 1 do
				for _, p in map[key(r2(pos.X) + dx, r2(pos.Y) + dy, r2(pos.Z) + dz)] or {} do
					table.insert(l, p)
				end
			end
		end
	end
	return l
end

-- 1) 통째 중복: 같은 자리·크기·각도·모양·재질 → 하나를 보관함으로
local box = SS:FindFirstChild("Town2_Duplicates") or Instance.new("Folder")
box.Name = "Town2_Duplicates"
box.Parent = SS
local function look(p)
	local sa = p:FindFirstChildWhichIsA("SurfaceAppearance")
	local shape = if p:IsA("MeshPart") then p.MeshId .. p.TextureID elseif p:IsA("Part") then p.Shape.Name else ""
	return p.ClassName .. shape .. p.Material.Name .. p.MaterialVariant .. p.Color:ToHex() .. (sa and sa.ColorMap or "")
end
local gone, dups, difflook, names = {}, 0, 0, {}
local function clean(s)
	return (s:gsub("[\128-\255]+", "?"))
end
for _, l in map do
	for i = 1, #l do
		for j = i + 1, #l do
			local a, b = l[i], l[j]
			if gone[a] or gone[b] or a:IsA("UnionOperation") or a.Size.Magnitude < 0.5 then
				continue
			end
			if (a.Position - b.Position).Magnitude < 0.02 and (a.Size - b.Size).Magnitude < 0.02 and a.CFrame.LookVector:Dot(b.CFrame.LookVector) > 0.99999 and a.CFrame.UpVector:Dot(b.CFrame.UpVector) > 0.99999 then
				if look(a) == look(b) and #b:GetChildren() <= 1 and not b.Parent:IsA("BasePart") then
					local o = Instance.new("ObjectValue")
					o.Name = b.Name
					o.Value = b.Parent
					o.Parent = box
					a.CanCollide = a.CanCollide or b.CanCollide
					b.Parent = o
					gone[b] = true
					dups += 1
				else
					difflook += 1
					if #names < 14 then
						table.insert(names, clean(a.Parent.Name .. "/" .. a.Name .. " x " .. b.Parent.Name .. "/" .. b.Name) .. " " .. tostring(a.Position))
					end
				end
			end
		end
	end
end

-- 2) 면 물리기
local miss, STEP = 0, 0.012
local function V(s)
	local x, y, z = s:match("([^,]+),([^,]+),([^,]+)")
	return Vector3.new(tonumber(x), tonumber(y), tonumber(z))
end
local orig, moved = {}, 0
for line in DATA:gmatch("[^\n]+") do
	local a, b, c, d = line:match("([^;]+);([^;]+);([^;]+);(%d+)")
	local pos, size, nrm, e = V(a), V(b), V(c).Unit, tonumber(d) * STEP
	local hit
	for _, p in near(pos) do
		local o = orig[p]
		local p0, s0 = if o then o[1].Position else p.Position, if o then o[2] else p.Size
		if not gone[p] and (p0 - pos).Magnitude < 0.02 and (s0 - size).Magnitude < 0.02 then
			hit = p
			break
		end
	end
	if not hit then
		miss += 1
		continue
	end
	if not orig[hit] then
		orig[hit] = { hit.CFrame, hit.Size }
		moved += 1
		if not hit:GetAttribute("ZF0") then
			hit:SetAttribute("ZF0", hit.CFrame)
			hit:SetAttribute("ZS0", hit.Size)
		end
	end
	local l = hit.CFrame:VectorToObjectSpace(nrm)
	local ax = Vector3.new(math.round(math.abs(l.X)), math.round(math.abs(l.Y)), math.round(math.abs(l.Z)))
	if hit:IsA("Part") and hit.Shape == Enum.PartType.Block and math.abs(l.X) + math.abs(l.Y) + math.abs(l.Z) < 1.01 and hit.Size:Dot(ax) > 0.2 then
		local cf = hit.CFrame - nrm * e / 2
		hit.Size -= ax * e
		hit.CFrame = cf
	else
		hit.CFrame -= nrm * e
	end
	n += 1
end
return ("통째 중복 %d (모양 다른 중복 %d), 물린 면 %d (파트 %d), 못 찾음 %d\n"):format(dups, difflook, n, moved, miss) .. table.concat(names, "\n")
