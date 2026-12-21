-- Town2 바닥 통일 3단계: 경계 합치기·섞기 (2026-12-21). 1단계(색)·2단계(재질) 뒤에 실행.
-- 사용자 선택 "경계 합치기": 없어도 되는 경계는 한 바닥으로, 길을 읽게 하는 경계(차도·보도·연석)는 남기고 가장자리만 섞음.
--   1) 잔해 띠 16장 (Town2_Blockout.잔해띠, 지형 흙 위 0.8 스터드 판): 판은 Transparency 1 (충돌은 그대로 —
--      위에 차·건물 조각 555개가 판 윗면에 얹혀 있음), 그 자리 지형을 판 윗면 높이까지 흙으로 채움.
--      재질 = 지형 Ground 위주 + Rock·Mud 조각 (noise), 가장자리는 네모가 아니라 noise 로 6~18 스터드 번짐.
--   2) 보도·연석 바깥: 맞닿은 지형 Grass/LeafyGrass 를 noise 폭 2~9 스터드만 Ground 로 (풀이 길 가장자리에서 밀려난 흙·먼지 띠).
--   3) 보도 틴트 e2cebe → e8cdb5 (2단계에서 남긴 "조금 푸름" 데우기).
-- 지형 SetMaterialColor 는 안 건드림 (place 전체에 걸림). 지형 Asphalt·Concrete·Pavement·Rock·Slate 칸은 안 바꿈.
-- _G.FB3_STAGE = 1 바꾸기 / 0 되돌리기.
--   되돌리기용: 바꾸기 전 지형을 ServerStorage.Town2_Floor3_Backup 에 TerrainRegion 으로 (순서대로, 되돌릴 때 거꾸로 붙임),
--   파트 속성 Floor3_OrigTransparency (잔해 띠) · Floor3_PrevColor (보도). 1·2단계 속성은 안 건드림.
local STAGE = _G.FB3_STAGE or 1
local CHS = game:GetService("ChangeHistoryService")
local SS = game:GetService("ServerStorage")
local T = workspace.Terrain
local B = workspace.Town2_Blockout
local M = Enum.Material
local R = 4
local SIDEWALK_FROM, SIDEWALK_TO = Color3.fromHex("e2cebe"), Color3.fromHex("e8cdb5")
local RAISE_H = 0.8 -- 잔해 띠 윗면 - 지형 윗면
local REPL = { [M.Ground] = true, [M.Grass] = true, [M.LeafyGrass] = true, [M.Mud] = true }
local GRASSY = { [M.Grass] = true, [M.LeafyGrass] = true }

local function n2(x, z, s, seed) return math.noise(x / s, z / s, seed) end

-- 파트 로컬 XZ 직사각형 밖까지 거리 (안이면 음수 아님 → 0 과 inside=true)
local function rectDist(cf, size, x, z)
	local lp = cf:PointToObjectSpace(Vector3.new(x, cf.Position.Y, z))
	local dx = math.abs(lp.X) - size.X / 2
	local dz = math.abs(lp.Z) - size.Z / 2
	local inside = dx <= 0 and dz <= 0
	local d = math.sqrt(math.max(dx, 0) ^ 2 + math.max(dz, 0) ^ 2)
	return d, inside
end

local backup
local function snap(v, f) return f(v / R) * R end

-- 영역 하나 편집: 바꾸기 전 지형을 백업하고, 칸마다 fn(x, z, topMat) -> (mat, raise) 를 적용
local function editArea(minV, maxV, fn)
	local lo = Vector3.new(snap(minV.X, math.floor), snap(minV.Y, math.floor), snap(minV.Z, math.floor))
	local hi = Vector3.new(snap(maxV.X, math.ceil), snap(maxV.Y, math.ceil), snap(maxV.Z, math.ceil))
	local reg = Region3.new(lo, hi)
	local tr = T:CopyRegion(Region3int16.new(
		Vector3int16.new(lo.X / R, lo.Y / R, lo.Z / R),
		Vector3int16.new(hi.X / R - 1, hi.Y / R - 1, hi.Z / R - 1)))
	tr.Name = string.format("%03d", #backup:GetChildren() + 1)
	tr:SetAttribute("Corner", Vector3.new(lo.X / R, lo.Y / R, lo.Z / R))
	tr.Parent = backup
	local mats, occs = T:ReadVoxels(reg, R)
	local sx, sy, sz = mats.Size.X, mats.Size.Y, mats.Size.Z
	local n = 0
	for ix = 1, sx do
		for iz = 1, sz do
			local top
			for iy = sy, 1, -1 do
				if occs[ix][iy][iz] >= 0.5 then top = iy break end
			end
			if top and REPL[mats[ix][top][iz]] then
				local x = lo.X + (ix - 0.5) * R
				local z = lo.Z + (iz - 0.5) * R
				local topY = lo.Y + top * R -- 맨 위 꽉 찬 칸의 윗면
				local mat, targetY = fn(x, z, mats[ix][top][iz], topY)
				if mat then
					mats[ix][top][iz] = mat
					if top < sy and occs[ix][top + 1][iz] > 0 then
						mats[ix][top + 1][iz] = mat
					end
					if targetY then
						-- 잰 값 (2026-12-21): 아래 칸 꽉 참·위 칸 빔일 때 면 높이 = 칸 중심 + 4 × occ (occ 0.5~1)
						local kb = math.floor((targetY - 2) / R) * R
						local iy = (kb - lo.Y) / R + 1
						local v = (targetY - (kb + R / 2)) / R
						if iy > 1 and iy < sy and occs[ix][iy - 1][iz] >= 0.9 and occs[ix][iy + 1][iz] < 0.05 then
							occs[ix][iy][iz] = math.max(occs[ix][iy][iz], v)
							mats[ix][iy][iz] = mat
							mats[ix][iy - 1][iz] = mat
						end
					end
					n += 1
				end
			end
		end
	end
	T:WriteVoxels(reg, R, mats, occs)
	return n
end

-- 잔해 띠 재질: 흙 위주 + 돌 조각 + 진흙 조각
local function rubbleMat(x, z)
	local a = n2(x, z, 23, 3.1) + 0.35 * n2(x, z, 7, 5.7)
	local b = n2(x, z, 31, 9.3) + 0.3 * n2(x, z, 9, 1.9)
	if a > 0.42 then return M.Rock end
	if b < -0.45 then return M.Mud end
	return M.Ground
end

local out = {}
CHS:SetWaypoint("Town2 바닥 경계 전")
if STAGE == 1 then
	if SS:FindFirstChild("Town2_Floor3_Backup") then
		return "이미 적용됨 — STAGE 0 먼저"
	end
	backup = Instance.new("Folder")
	backup.Name = "Town2_Floor3_Backup"
	backup.Parent = SS
	-- 1) 잔해 띠
	local bands, cells = 0, 0
	for _, p in B["잔해띠"]:GetChildren() do
		if p:IsA("BasePart") then
			local cf, s = p.CFrame, p.Size
			local top = p.Position.Y + s.Y / 2
			local base = top - RAISE_H
			local target = top - 0.05 -- 원래 지형은 띠 윗면보다 0.25~0.3 낮음 → 띠 윗면 바로 밑까지 채움
			local m = 20
			local half = Vector3.new(s.X / 2 + m, 0, s.Z / 2 + m)
			local ext = Vector3.new(
				math.abs(cf.RightVector.X) * half.X + math.abs(cf.LookVector.X) * half.Z, 0,
				math.abs(cf.RightVector.Z) * half.X + math.abs(cf.LookVector.Z) * half.Z)
			cells += editArea(
				Vector3.new(p.Position.X - ext.X, base - 8, p.Position.Z - ext.Z),
				Vector3.new(p.Position.X + ext.X, base + 8, p.Position.Z + ext.Z),
				function(x, z, _, topY)
					local d, inside = rectDist(cf, s, x, z)
					if inside then
						return rubbleMat(x, z), (math.abs(topY - base) < 2.5) and target or nil
					end
					local bleed = 12 + 6 * n2(x, z, 29, 4.4) + 3 * n2(x, z, 9, 7.7)
					if d < bleed then
						-- 번진 곳은 돌 없이 흙·진흙만
						local mm = rubbleMat(x, z)
						return (mm == M.Rock) and M.Ground or mm, nil
					end
					return nil
				end)
			if p:GetAttribute("Floor3_OrigTransparency") == nil then
				p:SetAttribute("Floor3_OrigTransparency", p.Transparency)
			end
			p.Transparency = 1
			bands += 1
		end
	end
	table.insert(out, string.format("잔해 띠 %d장, 지형 칸 %d", bands, cells))
	task.wait()
	-- 2) 보도·연석 바깥 흙 띠  3) 보도 틴트
	local edges, ecells, tinted = 0, 0, 0
	for i, p in B["길"]:GetDescendants() do
		if p:IsA("BasePart") and (p.Name:match("보도$") or p.Name:match("연석$")) then
			local cf, s = p.CFrame, p.Size
			local m = 12
			local half = Vector3.new(s.X / 2 + m, 0, s.Z / 2 + m)
			local ext = Vector3.new(
				math.abs(cf.RightVector.X) * half.X + math.abs(cf.LookVector.X) * half.Z, 0,
				math.abs(cf.RightVector.Z) * half.X + math.abs(cf.LookVector.Z) * half.Z)
			local bottom = p.Position.Y - s.Y / 2
			ecells += editArea(
				Vector3.new(p.Position.X - ext.X, bottom - 8, p.Position.Z - ext.Z),
				Vector3.new(p.Position.X + ext.X, bottom + 4, p.Position.Z + ext.Z),
				function(x, z, mat)
					if not GRASSY[mat] then return nil end
					local d, inside = rectDist(cf, s, x, z)
					if inside then return nil end
					local w = 5.5 + 3.5 * n2(x, z, 17, 2.2)
					if d < w then return M.Ground, nil end
					return nil
				end)
			edges += 1
			if p.Material == M.Pavement and p.Color:ToHex() == SIDEWALK_FROM:ToHex() then
				if p:GetAttribute("Floor3_PrevColor") == nil then p:SetAttribute("Floor3_PrevColor", p.Color) end
				p.Color = SIDEWALK_TO
				tinted += 1
			end
			if i % 40 == 0 then task.wait() end
		end
	end
	table.insert(out, string.format("보도·연석 %d개 바깥 칸 %d, 보도 틴트 %d", edges, ecells, tinted))
elseif STAGE == 0 then
	local bk = SS:FindFirstChild("Town2_Floor3_Backup")
	local regs = 0
	if bk then
		local list = bk:GetChildren()
		table.sort(list, function(a, b) return a.Name > b.Name end) -- 거꾸로
		for _, tr in list do
			local c = tr:GetAttribute("Corner")
			T:PasteRegion(tr, Vector3int16.new(c.X, c.Y, c.Z), true)
			regs += 1
		end
		bk:Destroy()
	end
	local np = 0
	for _, p in B:GetDescendants() do
		if p:IsA("BasePart") then
			local t = p:GetAttribute("Floor3_OrigTransparency")
			if t ~= nil then p.Transparency = t; p:SetAttribute("Floor3_OrigTransparency", nil); np += 1 end
			local c = p:GetAttribute("Floor3_PrevColor")
			if c ~= nil then p.Color = c; p:SetAttribute("Floor3_PrevColor", nil); np += 1 end
		end
	end
	table.insert(out, string.format("지형 영역 %d개 되돌림, 파트 %d", regs, np))
end
CHS:SetWaypoint("Town2 바닥 경계 후")
return "STAGE " .. STAGE .. ": " .. table.concat(out, " / ")
