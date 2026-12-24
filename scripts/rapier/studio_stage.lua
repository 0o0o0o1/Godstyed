-- 레이피어 자세를 Studio 허공에 세워 찍는 무대 (Edit 에서 execute_luau 로 실행). 원본 AnimRig 와 무기 모델은 복제만 하고 안 건드린다.
-- 쓰는 법: 이 파일 내용에서 맨 끝 `return function(TEXT)` 줄과 마지막 `end` 를 빼고 `local TEXT = [[…]]` 를 앞에 붙여 실행. … = `python scripts/rapier/pose.py text` 가 찍은 줄(이름:숫자…).
--   그다음 CurrentCamera.FieldOfView 를 맞추고 screen_capture (그림 파일은 이 세션의 tool-results 폴더에 남음 → exports/anim_ref/rapier/cap/ 로 복사 → sheet.py)
--   옆 FOV 20 (side): (537.5, 1494, 3516.5) → (600, 1494, 3516.5) 여섯 자세 / 3타찌름 (side3): (537.5, 1470.5, 3503) → (600, 1470.5, 3503)
--   앞 비스듬 FOV 20 (diag1·2·3): (810, 1500, 3557) → z 3500 / y 1489.5 / 3타찌름은 (797, 1470, 3557)
--   게임 시점 FOV 40 (game0~6): (1100+90i, 1504.7, 3512.07) → (1100+90i, 1501.5, 3500) = 거리 12.5, 15도 아래로 (게임은 FOV 70, 같은 자리에서 확대한 것)
--   끝나면 workspace.RapierPose_Test 를 지우고 FieldOfView 를 70 으로 되돌린다.
local ORG, NAMES = Vector3.new(600, 1500, 3500), {"준비", "1타당김", "1타찌름", "2타당김", "2타찌름", "3타당김", "3타찌름"}
local ORDER = {"Root","Waist","Neck","RightShoulder","RightElbow","RightWrist","LeftShoulder","LeftElbow","LeftWrist","RightHip","RightKnee","RightAnkle","LeftHip","LeftKnee","LeftAnkle"}
local COL = {Head="e0b594",RightHand="e0b594",LeftHand="e0b594",UpperTorso="3d4a63",LowerTorso="2c3547",RightUpperArm="3d4a63",LeftUpperArm="3d4a63",RightLowerArm="e0b594",LeftLowerArm="e0b594",
	RightUpperLeg="6b5a4a",RightLowerLeg="6b5a4a",LeftUpperLeg="8f7a64",LeftLowerLeg="8f7a64",RightFoot="26262b",LeftFoot="3a3a42"} -- 왼다리를 밝게 해서 앞뒤 발을 구별
local GROUND = -3.1924
local F = workspace:FindFirstChild("RapierPose_Test") or Instance.new("Folder")
F.Name = "RapierPose_Test" F:ClearAllChildren()

local function build(line, at, grade)
	local name, nums = line:match("^(.-):(.*)$")
	local n = {} for x in nums:gmatch("[^,]+") do table.insert(n, tonumber(x)) end
	local rig, m, cf, j = workspace.AnimRig, Instance.new("Model"), {HumanoidRootPart = at}, {}
	m.Name = name
	for _, d in rig:GetDescendants() do if d:IsA("AnimationConstraint") then j[d.Name] = d end end
	for i, jn in ORDER do
		local c, k = j[jn], 3 + (i - 1) * 3
		local T = CFrame.Angles(math.rad(n[k + 1]), math.rad(n[k + 2]), math.rad(n[k + 3]))
		if jn == "Root" then T = CFrame.new(n[1], n[2], n[3]) * T end
		local p0, p1 = c.Attachment0.Parent.Name, c.Attachment1.Parent.Name
		cf[p1] = cf[p0] * c.Attachment0.CFrame * T * c.Attachment1.CFrame:Inverse()
		local p = rig[p1]:Clone()
		for _, d in p:GetChildren() do if not d:IsA("Attachment") and not d:IsA("FaceControls") then d:Destroy() end end
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Color = Color3.fromHex(COL[p1]) p.CFrame = cf[p1] p.Parent = m
	end
	-- 게임의 ServerScriptService.Services.Combat.WeaponHolder.attach 와 같은 식으로 쥔다
	local w = game.ReplicatedStorage.Assets.Weapons["frostwing_rapier_" .. (grade or "legendary")]:Clone()
	local h = w.Handle
	local gripY = -h.Size.Y / 2 + w:GetAttribute("GripFromBottom")
	local target = cf.RightHand * rig.RightHand.RightGripAttachment.CFrame * (CFrame.new(0, gripY, 0) * CFrame.Angles(0, math.rad(w:GetAttribute("GripRotation") or 0), 0)):Inverse()
	w:PivotTo(target * h.CFrame:ToObjectSpace(w:GetPivot()))
	for _, d in w:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true d.CanCollide = false d.CanQuery = false d.CanTouch = false
		elseif d:IsA("WeldConstraint") or d:IsA("JointInstance") then d:Destroy()
		elseif d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam") then d.Enabled = false end
	end
	w.Parent = m m.Parent = F
end
local function slab(size, col, cf, shape)
	local x = Instance.new("Part") x.Anchored = true x.CanCollide = false x.CanQuery = false x.CastShadow = false x.Material = Enum.Material.SmoothPlastic
	if shape then x.Shape = shape end
	x.Color = Color3.fromRGB(col, col, col) x.Size = size x.CFrame = cf x.Parent = F
end

return function(TEXT)
	local L = {} for l in TEXT:gmatch("[^\n]+") do L[l:match("^(.-):")] = l end
	for i, k in NAMES do
		local c, r = (i - 1) % 3, (i - 1) // 3
		local side = CFrame.new(ORG + Vector3.new(0, -r * 12 - (r == 2 and 6 or 0), c * 13.5 + 7))
		build(L[k], side) slab(Vector3.new(7, .1, 13.4), 150, side * CFrame.new(0, GROUND - .05, -3.6))
		local diag = CFrame.new(ORG + Vector3.new(200 + c * 11, -r * 12 - (r == 2 and 6 or 0), 0)) * CFrame.Angles(math.rad(14), 0, 0) * CFrame.Angles(0, math.rad(132), 0)
		build(L[k], diag) slab(Vector3.new(.1, 9, 9), 150, diag * CFrame.new(0, GROUND - .05, -.4) * CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
		local g = CFrame.new(ORG + Vector3.new(500 + (i - 1) * 90, 0, 0))
		build(L[k], g) slab(Vector3.new(80, .1, 80), 150, g * CFrame.new(0, GROUND - .05, -20)) slab(Vector3.new(80, 60, .2), 205, g * CFrame.new(0, 20, -45))
		task.wait()
	end
	slab(Vector3.new(.2, 120, 160), 215, CFrame.new(ORG + Vector3.new(60, -5, 20)))
	slab(Vector3.new(140, 100, .2), 215, CFrame.new(ORG + Vector3.new(211, -5, -40)))
end
