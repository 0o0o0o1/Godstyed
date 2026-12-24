-- 레이피어 1타 움직임을 Studio 에서 펼쳐 보는 무대 (Edit 에서 execute_luau). 원본 AnimRig·무기 모델은 복제만 하고 안 건드린다.
-- 쓰는 법: 처음 한 번 → local C = [==[이 파일]==]  local r = loadstring(C)([[`python scripts/rapier/motion.py text` 가 찍은 줄]], "side", {0,4,8}, 5)
--              local v = Instance.new("StringValue") v.Name = "Code" v.Value = C v.Parent = workspace.RapierPose_Test  return r
--          다음부터 → return loadstring(workspace.RapierPose_Test.Code.Value)(nil, "game", {0,4,8}, 6)      (키를 고쳤으면 nil 자리에 새 줄)
--   MODE "side" 옆모습(원근 거의 없음) / "diag" 왼쪽 앞 비스듬 / "game" 게임 시점(등 뒤, 시야각 70, 화면 그대로의 크기). 프레임마다 화면 위 작은 창(ViewportFrame)에 따로 그려 COLS 칸씩 펼침 → 1초 뒤 screen_capture (좌표 없이)
--        FRAMES 는 60분의 1초 단위이고 소수도 됨. NOTEXT = true 면 시각 글자를 안 씀 (움직이는 그림용)
--   MODE "clean" 다 지우기 (끝나면 꼭). 작업 화면 카메라는 안 건드린다.
--   SPEED = 걷기·달리기를 볼 때 앞으로 가는 빠르기(스터드/초). 주면 바닥 눈금이 그만큼 뒤로 흘러 발이 미끄러지는지 보임 (없으면 멈춘 바닥)
local KEYS, MODE, FRAMES, COLS, NOTEXT, SPEED = ...

local ORDER = {"Root","Waist","Neck","RightShoulder","RightElbow","RightWrist","LeftShoulder","LeftElbow","LeftWrist","RightHip","RightKnee","RightAnkle","LeftHip","LeftKnee","LeftAnkle"}
local COL = {Head="e0b594",RightHand="e0b594",LeftHand="e0b594",UpperTorso="3d4a63",LowerTorso="2c3547",RightUpperArm="3d4a63",LeftUpperArm="3d4a63",RightLowerArm="e0b594",LeftLowerArm="e0b594",
	RightUpperLeg="6b5a4a",RightLowerLeg="6b5a4a",LeftUpperLeg="8f7a64",LeftLowerLeg="8f7a64",RightFoot="26262b",LeftFoot="3a3a42"}
local GROUND = -3.1924
local cam = workspace.CurrentCamera
local gui = game.StarterGui:FindFirstChild("RapierPose_TestGui") if gui then gui:Destroy() end
local F = workspace:FindFirstChild("RapierPose_Test") or Instance.new("Folder")
F.Name = "RapierPose_Test" F.Parent = workspace
if MODE == "clean" then F:Destroy() return "clean" end
if KEYS then local v = F:FindFirstChild("Keys") or Instance.new("StringValue") v.Name = "Keys" v.Value = KEYS v.Parent = F end

local K = {}
for l in F.Keys.Value:gmatch("[^\n]+") do
	local f, nums = l:match("^(%d+):(.*)$")
	local n = {} for x in nums:gmatch("[^,]+") do table.insert(n, tonumber(x)) end
	local T = {} for i, jn in ORDER do local k = i * 3
		T[jn] = CFrame.Angles(math.rad(n[k + 1] / 10), math.rad(n[k + 2] / 10), math.rad(n[k + 3] / 10)) end
	T.Root = CFrame.new(n[1] / 1000, n[2] / 1000, n[3] / 1000) * T.Root
	table.insert(K, {f = tonumber(f), T = T})
end
local function at(frame) -- 게임처럼 키 사이를 곧게 이음
	for i = #K, 1, -1 do if K[i].f <= frame then
		local a, b = K[i], K[i + 1] if not b then return a.T end
		local s, T = (frame - a.f) / (b.f - a.f), {} for j, c in a.T do T[j] = c:Lerp(b.T[j], s) end return T
	end end
	return K[1].T
end
local rig, joints = workspace.AnimRig, {}
for _, d in rig:GetDescendants() do if d:IsA("AnimationConstraint") then joints[d.Name] = d end end
local function build(frame, where, parent)
	local m, cf, T = Instance.new("Model"), {HumanoidRootPart = where}, at(frame)
	m.Name = "f" .. frame
	for _, jn in ORDER do
		local c = joints[jn] local p0, p1 = c.Attachment0.Parent.Name, c.Attachment1.Parent.Name
		cf[p1] = cf[p0] * c.Attachment0.CFrame * T[jn] * c.Attachment1.CFrame:Inverse()
		local p = rig[p1]:Clone()
		for _, d in p:GetChildren() do if not d:IsA("Attachment") and not d:IsA("FaceControls") then d:Destroy() end end
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Color = Color3.fromHex(COL[p1]) p.CFrame = cf[p1] p.Parent = m
	end
	local w = game.ReplicatedStorage.Assets.Weapons.frostwing_rapier_legendary:Clone() local h = w.Handle -- WeaponHolder.attach 와 같은 식
	local grip = CFrame.new(0, -h.Size.Y / 2 + w:GetAttribute("GripFromBottom"), 0) * CFrame.Angles(0, math.rad(w:GetAttribute("GripRotation") or 0), 0)
	w:PivotTo(cf.RightHand * rig.RightHand.RightGripAttachment.CFrame * grip:Inverse() * h.CFrame:ToObjectSpace(w:GetPivot()))
	for _, d in w:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true d.CanCollide = false d.CanQuery = false d.CanTouch = false
		elseif d:IsA("WeldConstraint") or d:IsA("JointInstance") then d:Destroy()
		elseif d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam") then d.Enabled = false end
	end
	w.Parent = m m.Parent = parent
	return m
end
local function slab(size, col, cf, parent)
	local x = Instance.new("Part") x.Anchored = true x.CanCollide = false x.CanQuery = false x.CastShadow = false x.Material = Enum.Material.SmoothPlastic
	x.Color = Color3.fromRGB(col, col, col) x.Size = size x.CFrame = cf x.Parent = parent return x
end

local g = Instance.new("ScreenGui") g.Name = "RapierPose_TestGui" g.IgnoreGuiInset = true g.DisplayOrder = 9999 g.Parent = game.StarterGui
local vp, side = cam.ViewportSize, MODE == "side"
local w, h = math.floor(vp.X / COLS), math.floor(vp.Y / math.ceil(#FRAMES / COLS))
for i, f in FRAMES do
	local cell = Instance.new("Frame") cell.ClipsDescendants = true cell.BorderSizePixel = 0 cell.Size = UDim2.fromOffset(w, h) cell.Position = UDim2.fromOffset(((i - 1) % COLS) * w, ((i - 1) // COLS) * h) cell.Parent = g
	local v = Instance.new("ViewportFrame") v.Size = UDim2.fromOffset(vp.X, vp.Y) v.AnchorPoint = Vector2.new(.5, .5) v.Position = UDim2.new(.5, 0, .5, side and 0 or -h * .02) v.BackgroundColor3 = Color3.fromRGB(176, 182, 188)
	v.Ambient = Color3.fromRGB(150, 150, 155) v.LightColor = Color3.fromRGB(200, 198, 190) v.LightDirection = side and Vector3.new(.7, -1, .5) or Vector3.new(.5, -1, -.6) v.Parent = cell
	local c = Instance.new("Camera")
	if side then -- 한 칸 너비 = 12 스터드
		local mid = Vector3.new(0, -.7, -3.9) c.FieldOfView = 4 c.CFrame = CFrame.lookAt(mid - Vector3.new(12 * vp.Y / w / 2 / math.tan(math.rad(2)), 0, 0), mid)
	elseif MODE == "diag" then c.FieldOfView = 60 c.CFrame = CFrame.lookAt(Vector3.new(-11, 2.6, -12), Vector3.new(.5, -.7, -.7))
	else c.FieldOfView = 70 c.CFrame = CFrame.lookAt(Vector3.new(0, 4.735, 12.07), Vector3.new(0, 1.5, 0)) end
	c.Parent = v v.CurrentCamera = c
	build(f, CFrame.identity, v)
	local run = f / 60 * (SPEED or 0) % 2 -- 눈금 무늬는 2 스터드마다 같음
	if side then slab(Vector3.new(4, 6, 60), 105, CFrame.new(0, GROUND - 3, 0), v)
		for k = -14, 6 do slab(Vector3.new(.1, k % 2 == 0 and .4 or .2, .05), 40, CFrame.new(-2.1, GROUND - (k % 2 == 0 and .2 or .1), k + run), v) end -- 1 스터드 눈금
	else slab(Vector3.new(60, .1, 60), 120, CFrame.new(0, GROUND - .05, -10), v)
		for k = -6, 6 do slab(Vector3.new(.05, .02, 60), 95, CFrame.new(k * 2, GROUND + .01, -10), v) slab(Vector3.new(40, .02, .05), 95, CFrame.new(0, GROUND + .01, k * 2 + run), v) end
	end
	if not NOTEXT then local t = Instance.new("TextLabel") t.BackgroundTransparency = 1 t.Text = string.format("%.3f", f / 60) t.TextSize = 16 t.Size = UDim2.fromOffset(60, 20) t.TextColor3 = Color3.new(1, 1, 1) t.Parent = cell end
	if i % 4 == 0 then task.wait() end
end
return MODE .. " " .. #FRAMES .. " vp " .. tostring(vp) .. " cell " .. w .. "x" .. h
