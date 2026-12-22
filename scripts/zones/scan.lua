-- 구역에 이미 있는 것 전부 기록 (2026-12-23). CanQuery 가 꺼진 메시도 잡으려고 전체를 훑음. 결과는 Studio 기록 파일에 "ZSCAN|..." → scripts/zones/scan_read.py
local Z = { -- 이름, x0, x1, z0, z1
	{ "memorial", -160, 130, -1900, -1530 }, { "dept", -420, -40, -1110, -780 }, { "gas", -150, 10, -1425, -1200 }, { "clock", -80, 80, -1240, -1080 }, { "alley", 50, 420, -1425, -1340 },
}
local tag = "ZSCAN|" .. os.time() .. "|"
local got, n, k = {}, 0, 0
for _, top in workspace:GetChildren() do
	if top:IsA("Terrain") or top:IsA("Camera") or top.Name:find("_Merged", 1, true) then continue end
	local list = top:GetDescendants(); table.insert(list, top)
	for _, p in list do
		if not p:IsA("BasePart") then continue end
		k += 1; if k % 20000 == 0 then task.wait() end
		local c, s = p.CFrame, p.Size
		local ex = math.abs(c.RightVector.X) * s.X / 2 + math.abs(c.UpVector.X) * s.Y / 2 + math.abs(c.LookVector.X) * s.Z / 2
		local ey = math.abs(c.RightVector.Y) * s.X / 2 + math.abs(c.UpVector.Y) * s.Y / 2 + math.abs(c.LookVector.Y) * s.Z / 2
		local ez = math.abs(c.RightVector.Z) * s.X / 2 + math.abs(c.UpVector.Z) * s.Y / 2 + math.abs(c.LookVector.Z) * s.Z / 2
		local x, y, z = c.X, c.Y, c.Z
		for _, q in Z do
			if x + ex > q[2] and x - ex < q[3] and z + ez > q[4] and z - ez < q[5] then
				local a = p; while a.Parent and a.Parent ~= top and a ~= top and not (a.Parent:IsA("Folder")) do a = a.Parent end
				local key = q[1] .. "|" .. top.Name .. "/" .. (a.Parent and a.Parent ~= workspace and a.Parent ~= top and a.Parent.Name .. "/" or "") .. a.Name
				-- 큰 것(건물·길)은 파트마다, 작은 것은 묶음마다
				local id = (s.X > 60 or s.Z > 60 or top.Name == "Town2_Blockout") and p or a
				local e = got[id]; if not e then e = { key = key, n = 0, vis = 0, lo = Vector3.one * 1e9, hi = -Vector3.one * 1e9 }; got[id] = e; n += 1 end
				e.n += 1; if p.Transparency < .95 then e.vis += 1 end
				e.lo = e.lo:Min(Vector3.new(x - ex, y - ey, z - ez)); e.hi = e.hi:Max(Vector3.new(x + ex, y + ey, z + ez)); e.col = e.col or p.CanCollide
			end
		end
	end
end
local buf, len = {}, 0
local function flush() if #buf > 0 then print(tag .. table.concat(buf, ";")); buf = {}; len = 0 end end
for _, e in got do
	local r = ("%s,%d,%d,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%s"):format((e.key:gsub("[,;]", " ")), e.n, e.vis, e.lo.X, e.lo.Y, e.lo.Z, e.hi.X, e.hi.Y, e.hi.Z, e.col and "1" or "0")
	if len + #r > 800 then flush() end
	table.insert(buf, r); len += #r + 1
end
flush(); print(tag .. "END," .. n)
return "묶음 " .. n
