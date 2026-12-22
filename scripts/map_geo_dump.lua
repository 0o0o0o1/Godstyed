-- 맵의 보이는 파트 전부(자리·각도·크기·모양·재질)와 합친 납작 메시의 삼각형을 Studio 기록 파일에 "TWGEO|" 줄로 찍음 (2026-12-22)
-- → python scripts/map_zfight.py 가 읽어 거의 같은 평면에 겹친 면(화면 돌릴 때 깜빡임)을 찾음. 맵은 안 바꿈. Edit 에서 실행.
local tag = "TWGEO|" .. tostring(os.time()) .. "|"
local buf, blen, line, kind = {}, 0, 0, nil
local function flush() if blen > 0 then line += 1; print(tag .. kind .. "|" .. line .. "|" .. table.concat(buf, ";")); buf, blen = {}, 0; if line % 60 == 0 then task.wait() end end end
local function put(k, s) if k ~= kind then flush(); kind = k end; if blen + #s > 860 then flush() end; table.insert(buf, s); blen += #s + 1 end
local names, nn = {}, 0
local function nameId(p)
	local t = p; local path = p.Name
	while t.Parent and t.Parent ~= workspace do t = t.Parent; if t.Parent == workspace or t == p.Parent then path = t.Name .. "/" .. path end end
	if not names[path] then nn += 1; names[path] = nn; put("N", nn .. "=" .. path:gsub("[;|=]", "_"):sub(1, 90)) end
	return names[path]
end
local looks, ln = {}, 0
local function lookId(p)
	local sa = p:FindFirstChildWhichIsA("SurfaceAppearance"); local k = p.Material.Name .. "/" .. p.MaterialVariant .. "/" .. p.Color:ToHex() .. (sa and ("/" .. sa.ColorMap) or "") .. (p:IsA("MeshPart") and p.TextureID or "")
	if not looks[k] then ln += 1; looks[k] = ln; put("L", ln .. "=" .. k:gsub("[;|=]", "_"):gsub("rbxassetid://", ""):sub(1, 120)) end
	return looks[k]
end
local n, boxes, merged = 0, 0, {}
for _, p in workspace:GetDescendants() do
	n += 1; if n % 8000 == 0 then task.wait() end
	if p:IsA("BasePart") and not p:IsA("Terrain") and p.Transparency < .98 then
		local top = p; while top.Parent ~= workspace do top = top.Parent end
		if p:IsA("MeshPart") and (top.Name:find("_Merged") or top.Name:find("_Stain")) then table.insert(merged, p); continue end
		local ax, ang = p.CFrame:ToAxisAngle(); local h = math.sin(ang / 2); local c, s = p.Position, p.Size
		local sh = p:IsA("MeshPart") and "M" or p:IsA("WedgePart") and "W" or p:IsA("Part") and ({ Block = "B", Cylinder = "C", Ball = "S", Wedge = "W", CornerWedge = "K" })[p.Shape.Name] or "U"
		put("P", ("%s,%d,%d,%.3f,%.3f,%.3f,%.5f,%.5f,%.5f,%.5f,%.3f,%.3f,%.3f,%.2f"):format(sh, nameId(p), lookId(p), c.X, c.Y, c.Z, ax.X * h, ax.Y * h, ax.Z * h, math.cos(ang / 2), s.X, s.Y, s.Z, p.Transparency)); boxes += 1
	end
end
flush()
local AS, tri = game:GetService("AssetService"), 0
for _, p in merged do
	local ok, e = pcall(function() return AS:CreateEditableMeshAsync(p.MeshContent) end)
	if ok then
		local id, lk = nameId(p), lookId(p); local sc = p.Size / p.MeshSize
		for _, f in e:GetFaces() do
			local v = e:GetFaceVertices(f); local s = {}
			for i = 1, 3 do local w = p.CFrame * (e:GetPosition(v[i]) * sc); s[i] = ("%.2f,%.3f,%.2f"):format(w.X, w.Y, w.Z) end
			put("T", id .. "," .. lk .. "," .. table.concat(s, ",")); tri += 1
		end
		e:Destroy(); task.wait()
	else put("E", p:GetFullName()) end
end
flush(); print(tag .. "END|1|" .. boxes .. "," .. tri)
return ("파트 %d, 합친 메시 %d개 삼각형 %d, 줄 %d"):format(boxes, #merged, tri, line)
