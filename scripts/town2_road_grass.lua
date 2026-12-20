-- 길을 뚫고 나온 지형 잔디 없애기 — 마을 모든 길 (마을 place 82342558870429, 2026-12-21, 사용자 "모두 없애기")
-- 길·보도 판 바로 밑 지형 칸의 잔디 재질만 흙(Ground)으로. 길 위에 쌓인 흙더미(막힌 길 끝)의 풀과 길옆 풀밭, Kit10 풀(파트)은 그대로.
-- _G.RG_STAGE : 0 되돌리기 / 1 바꾸기 (먼저 되돌림) / 2 남은 것 세기.  언덕길은 town2_hill_top.lua 가 함.
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.RG_STAGE or 1
local SS, WS = game:GetService("ServerStorage"), workspace
local T, V3 = WS.Terrain, Vector3.new
local STASH = "Town2_RoadGrassStash"
local GR = { [Enum.Material.Grass] = "G", [Enum.Material.LeafyGrass] = "L" }
local OUT = {}
local function log(s) table.insert(OUT, s) end

local function undo()
	local s = SS:FindFirstChild(STASH); if not s then return end
	local n = 0
	for _, v in s:GetChildren() do
		for x, y, z, m in v.Value:gmatch("(%-?%d+),(%-?%d+),(%-?%d+),(%a)") do
			local p = V3(tonumber(x), tonumber(y), tonumber(z)); local r = Region3.new(p, p + V3(4, 4, 4))
			local mt, oc = T:ReadVoxels(r, 4)
			if oc[1][1][1] > 0 then mt[1][1][1] = m == "G" and Enum.Material.Grass or Enum.Material.LeafyGrass; T:WriteVoxels(r, 4, mt, oc); n += 1 end
		end
		task.wait()
	end
	s:Destroy(); log("되돌림: 잔디 칸 " .. n)
end

local function parts()
	local t = {}
	for _, f in WS:GetChildren() do
		if f.Name:find("^Town2_") and f.Name ~= "Town2_Props" and f.Name ~= "Town2_Buildings" then
			for _, p in f:GetDescendants() do
				if p:IsA("BasePart") and p.CanCollide and p.Transparency < 0.5 and (p.Name:find("차도") or p.Name:find("보도") or p.Name:find("윗판") or p.Name:find("포장") or p.Name:find("이음판")) then table.insert(t, p) end
			end
		end
	end
	return t
end

local function run(write)
	local list, seen, by, kept = {}, {}, {}, 0
	local rp, rt = RaycastParams.new(), RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include; rt.FilterType = Enum.RaycastFilterType.Include; rt.FilterDescendantsInstances = { T }
	local ps = parts(); local work = 0
	for _, q in ps do
		local c, s = q.CFrame, q.Size / 2
		local function ext(a) return math.abs(c.XVector[a]) * s.X + math.abs(c.YVector[a]) * s.Y + math.abs(c.ZVector[a]) * s.Z end
		local e = V3(ext("X"), ext("Y"), ext("Z")); local a, b = q.Position - e, q.Position + e
		local function fl(v) return math.floor(v / 4) * 4 end
		rp.FilterDescendantsInstances = { q }
		local y0, y1 = fl(a.Y - 4), fl(b.Y + 1) + 4
		for X = fl(a.X), fl(b.X), 128 do for Z = fl(a.Z), fl(b.Z), 128 do
			local lo = V3(X, y0, Z); local hi = V3(math.min(X + 128, fl(b.X) + 4), y1, math.min(Z + 128, fl(b.Z) + 4))
			local r = Region3.new(lo, hi); local m, o = T:ReadVoxels(r, 4); local ch = false
			for ix = 1, o.Size.X do for iz = 1, o.Size.Z do
				local any = false
				for iy = 1, o.Size.Y do if GR[m[ix][iy][iz]] and o[ix][iy][iz] > 0 then any = true end end
				if any then
					local x, z = lo.X + (ix - 1) * 4, lo.Z + (iz - 1) * 4
					local open, buried, top = 0, 0, -1e9
					for _, dx in { 0.2, 1.4, 2.6, 3.8 } do for _, dz in { 0.2, 1.4, 2.6, 3.8 } do
						local h = WS:Raycast(V3(x + dx, b.Y + 3, z + dz), V3(0, -(e.Y * 2 + 6), 0), rp)
						if h then
							top = math.max(top, h.Position.Y)
							local g = WS:Raycast(h.Position + V3(0, 8, 0), V3(0, -7.98, 0), rt)
							if g then buried += 1 else open += 1 end
						end
					end end
					if open > 0 and buried == 0 then
						for iy = 1, o.Size.Y do
							local g, cy = GR[m[ix][iy][iz]], lo.Y + (iy - 1) * 4
							if g and o[ix][iy][iz] > 0 and cy + 4 > top - 5 and cy < top + 0.1 then
								local key = string.format("%d,%d,%d", x, cy, z)
								if not seen[key] then
									seen[key] = true; table.insert(list, key .. "," .. g)
									local k = q.Name:gsub("_?%d+$", ""); by[k] = (by[k] or 0) + 1
								end
								m[ix][iy][iz] = Enum.Material.Ground; ch = true
							end
						end
					elseif buried > 0 then kept += 1 end
				end
			end end
			if ch and write then T:WriteVoxels(r, 4, m, o) end
			work += 1; if work % 60 == 0 then task.wait() end
		end end
	end
	local l = {}; for k, v in by do table.insert(l, k .. " " .. v) end; table.sort(l)
	log(string.format("%s: 길 판 %d, 잔디 칸 %d (흙더미에 덮여 그대로 둔 칸 %d) — %s", write and "흙으로 바꿈" or "남은 것", #ps, #list, kept, table.concat(l, ", ")))
	if write then
		local f = Instance.new("Folder"); f.Name = STASH
		for i = 1, #list, 500 do local v = Instance.new("StringValue"); v.Name = "g" .. i; v.Value = table.concat(list, ";", i, math.min(#list, i + 499)); v.Parent = f end
		f.Parent = SS
	end
end

if STAGE == 0 then undo() elseif STAGE == 1 then undo(); run(true) elseif STAGE == 2 then run(false) end
return table.concat(OUT, "\n")
