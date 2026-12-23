-- 그림 묶음(TexturePack)이 빠진 SurfaceAppearance 찾아 채우기. Studio Edit 에서 실행 (Assets 게시 전에 한 번).
-- 같은 그림·값을 쓰는 부품에 묶음이 있으면 그걸 복제하고, 없으면 자기 자신을 복제해 갈아 끼워 Studio 가 다시 올리게 한다.
-- 한 번에 다 못 하면(시간·429) 다시 실행하면 남은 것부터 이어 한다.
local S = game:GetService("SerializationService")
local ROOT = game.ReplicatedStorage.Assets
local function pack(sa)
	local t = buffer.tostring(S:SerializeInstancesAsync({ sa }))
	local i = t:find("TexturePackContent")
	return i and t:sub(i):match("rbxassetid://(%d+)")
end
local function id(x) return tostring(x):match("%d+") or "-" end
local function key(sa)
	local e = "-"
	pcall(function() e = id(sa.EmissiveMaskContent.Uri) end)
	return table.concat({ id(sa.ColorMap), id(sa.NormalMap), id(sa.RoughnessMap), id(sa.MetalnessMap), e, tostring(sa.Color), sa.AlphaMode.Name, tostring(sa.EmissiveStrength), tostring(sa.EmissiveTint) }, "|")
end
local function put(from, old)
	local c = from:Clone()
	c.Name = old.Name
	local p = old.Parent
	old.Parent = nil
	c.Parent = p
	return c
end
local have, miss, out = {}, {}, {}
for _, sa in ROOT:GetDescendants() do
	if sa:IsA("SurfaceAppearance") then
		if pack(sa) then have[key(sa)] = sa else table.insert(miss, sa) end
	end
end
table.insert(out, "빠짐 " .. #miss)
local t0, fail = os.clock(), 0
for _, sa in miss do
	if os.clock() - t0 > 220 or fail >= 2 then break end
	local k, n = key(sa), sa.Parent.Parent.Name .. "." .. sa.Parent.Name
	if have[k] then
		table.insert(out, "복사 " .. n .. " " .. tostring(pack(put(have[k], sa))))
	else
		local c, got = put(sa, sa), nil
		for _ = 1, 10 do
			task.wait(2)
			got = pack(c)
			if got then break end
		end
		if got then have[k] = c else fail += 1 end
		table.insert(out, (got and "올림 " or "실패 ") .. n .. " " .. tostring(got))
		task.wait(4)
	end
end
return table.concat(out, "\n")
