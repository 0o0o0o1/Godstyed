-- 올린 애니메이션(ID)을 studio_motion.lua 무대에 그대로 세워 본다. 만드는 법·쓰는 법 = docs/handoff/레이피어_애니메이션.md "올린 동작 보기". @@STAGE@@ 자리에 studio_motion.lua 를 넣어 올린 것이 Luau 에셋 RapierStage 86115969031336
local ID, MODE, FRAMES, COLS, NOTEXT, SPEED = ...
local STAGE = loadstring([=====[@@STAGE@@]=====])
if MODE == "clean" then return STAGE(nil, "clean") end
local ORDER = {"LowerTorso","UpperTorso","Head","RightUpperArm","RightLowerArm","RightHand","LeftUpperArm","LeftLowerArm","LeftHand","RightUpperLeg","RightLowerLeg","RightFoot","LeftUpperLeg","LeftLowerLeg","LeftFoot"}
local seq, lines, info = game:GetService("AnimationClipProvider"):GetAnimationClipAsync("rbxassetid://" .. ID), {}, {}
local ks = seq:GetKeyframes() table.sort(ks, function(a, b) return a.Time < b.Time end)
for _, k in ks do
	local P = {} for _, p in k:GetDescendants() do if p:IsA("Pose") then P[p.Name] = p end end
	local r = P.LowerTorso.CFrame.Position
	local n = {("%.0f"):format(r.X * 1000), ("%.0f"):format(r.Y * 1000), ("%.0f"):format(r.Z * 1000)}
	for _, part in ORDER do local x, y, z = (if P[part] then P[part].CFrame else CFrame.identity):ToEulerAnglesXYZ() for _, a in {x, y, z} do table.insert(n, ("%.0f"):format(math.deg(a) * 10)) end end
	table.insert(lines, math.floor(k.Time * 60 + .5) .. ":" .. table.concat(n, ","))
	for _, m in k:GetMarkers() do table.insert(info, m.Name .. "@" .. ("%.3f"):format(k.Time)) end
	if k == ks[1] then local z = {} for name, p in P do if p.Weight ~= 1 then table.insert(z, name .. "=" .. p.Weight) end end table.insert(info, "무게 1 아닌 부위 " .. table.concat(z, " ")) end
end
return ("키 %d, 되풀이 %s, 끝 %.3f초, %s | "):format(#ks, tostring(seq.Loop), ks[#ks].Time, table.concat(info, ", ")) .. tostring(STAGE(table.concat(lines, "\n"), MODE, FRAMES, COLS, NOTEXT, SPEED))
