--!strict
-- 서리 나비 폭발 눌러 보기 (Studio 플레이에서만, 내 화면에만 보임). 2026-12-24
--   숫자 7 = 언커먼, 8 = 데이사이드(큰 나비), 9 = 레어, 0 = 에픽, - (0 오른쪽) = 레전더리
--   내 앞 9칸에 회색 허수아비가 서고, 손에 든 무기 둘레에 나비가 모였다가 허수아비에게서 터짐. 허수아비는 4초 뒤 사라짐.
--   스킬이 실제로 붙으면(피해·맞힌 횟수) 이 모듈은 지워도 됨. FrostBurst 가 Studio 일 때만 불러옴.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local KEYS = { [Enum.KeyCode.Seven] = "Uncommon", [Enum.KeyCode.Eight] = "Deicide", [Enum.KeyCode.Nine] = "Rare", [Enum.KeyCode.Zero] = "Epic", [Enum.KeyCode.Minus] = "Legendary" }
local AHEAD = 9

local Preview = {}
local dummy: Model? = nil
local shown = 0

local function stand(at: CFrame): Model
	local m = Instance.new("Model")
	m.Name = "FrostBurstPreviewDummy"
	for _, d in { -- 크기, 자리 (발바닥 0, 키 5.3)
		{ Vector3.new(0.95, 2, 0.95), Vector3.new(-0.5, 1, 0) },
		{ Vector3.new(0.95, 2, 0.95), Vector3.new(0.5, 1, 0) },
		{ Vector3.new(2, 2, 1), Vector3.new(0, 3, 0) },
		{ Vector3.new(0.95, 2, 0.95), Vector3.new(-1.5, 3, 0) },
		{ Vector3.new(0.95, 2, 0.95), Vector3.new(1.5, 3, 0) },
		{ Vector3.new(1.2, 1.2, 1.2), Vector3.new(0, 4.65, 0) },
	} do
		local p = Instance.new("Part")
		p.Size = d[1]
		p.CFrame = at * CFrame.new(d[2])
		p.Color = Color3.fromRGB(74, 70, 66)
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = true
		p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
		p.Parent = m
	end
	return m
end

function Preview.show(FrostBurst: any, grade: string, timeScale: number?): boolean
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not character or not root or not root:IsA("BasePart") then
		return false
	end
	local look = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z).Unit
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { character }
	local ahead = root.Position + look * AHEAD
	local hit = workspace:Raycast(ahead + Vector3.new(0, 4, 0), Vector3.new(0, -14, 0), params)
	local feet = if hit then hit.Position else ahead - Vector3.new(0, 3, 0)
	if dummy then
		dummy:Destroy()
	end
	local d = stand(CFrame.lookAt(feet, feet - look))
	d.Parent = workspace
	dummy = d
	shown += 1
	local n = shown
	FrostBurst.play({
		phase = "burst",
		origin = root.CFrame,
		target = feet + Vector3.new(0, 3.1, 0),
		victim = d,
		grade = grade,
		gather = 0.75,
		timeScale = timeScale,
	}, character)
	task.delay(4, function()
		if shown == n and dummy then
			dummy:Destroy()
			dummy = nil
		end
	end)
	return true
end

function Preview.start(FrostBurst: any)
	FrostBurst.prepare("Uncommon") -- 실제 게임에서는 레이피어를 드는 순간 부를 것
	FrostBurst.prepare("Deicide")
	UserInputService.InputBegan:Connect(function(input, typing)
		local grade = KEYS[input.KeyCode]
		if grade and not typing then
			Preview.show(FrostBurst, grade)
		end
	end)
	print("[서리 나비 폭발] 숫자 7 = 언커먼, 8 = 데이사이드, 9 = 레어, 0 = 에픽, - = 레전더리 (Studio 시험용)")
end

return Preview
