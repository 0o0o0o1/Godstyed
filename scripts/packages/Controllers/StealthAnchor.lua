--!strict
-- 은신(Skill.StealthState 의 Stealthed) 중인 남의 머리 위 표시를 어디에 붙일지 정한다 (2026-12-23).
-- 머리 위 표시(이름·체력바, 상태 아이콘)는 PlayerGui 에 있어서 캐릭터 안만 숨기는 은신 연출(Vfx.Vanish)이 못 숨긴다
-- → 투명한 몸 위에 이름이 떠다녔다. 은신 중에는 분신 머리로 옮겨 달아 스킬을 쓴지도 모르게 한다. 분신이 없으면(맞아 사라짐) 숨긴다.
-- 나와 파티원에게는 원래 머리 그대로.
-- 쓰는 곳: MonsterBarController, StatusIconController. 원본: 저장소 scripts/packages/Controllers/StealthAnchor.lua

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PartyUtil = require(ReplicatedStorage.Shared.Util.PartyUtil)

local DECOY_FOLDER = "StealthDecoys" -- 서버 StealthState 가 분신(<캐릭터 이름>_Decoy)을 넣는 폴더

local StealthAnchor = {}

local function decoyHead(model: Model): BasePart?
	local folder = workspace:FindFirstChild(DECOY_FOLDER)
	local decoy = folder and folder:FindFirstChild(model.Name .. "_Decoy")
	local head = decoy and decoy:FindFirstChild("Head")
	return if head and head:IsA("BasePart") then head else nil
end

-- apply(붙일 머리): 바뀔 때마다 부른다. nil 이면 숨긴다. 돌려주는 함수를 부르면 그만 본다
function StealthAnchor.watch(model: Model, head: BasePart, apply: (anchor: BasePart?) -> ()): () -> ()
	local owner = Players:GetPlayerFromCharacter(model)
	if not owner or owner == Players.LocalPlayer then
		return function() end
	end
	local last: BasePart? = head
	local stepConn: RBXScriptConnection? = nil
	local function stop()
		if stepConn then
			stepConn:Disconnect()
			stepConn = nil
		end
	end
	local function update()
		local hidden = model:GetAttribute("Stealthed") == true and not PartyUtil.areAllies(Players.LocalPlayer, owner)
		if not hidden then
			stop()
		elseif not stepConn then
			-- 은신하는 몇 초 동안만 매 프레임: 분신 부품이 늦게 오거나 맞아 사라지는 것을 바로 따라간다
			stepConn = RunService.RenderStepped:Connect(update)
		end
		local anchor = if hidden then decoyHead(model) else head
		if anchor ~= last then
			last = anchor
			apply(anchor)
		end
	end
	local attrConn = model:GetAttributeChangedSignal("Stealthed"):Connect(update)
	update()
	return function()
		attrConn:Disconnect()
		stop()
	end
end

-- 분신 위의 로블록스 기본 이름표를 끈다 (서버가 복제한 Humanoid 는 기본값이라 우리 체력바와 다른 흰 이름표가 떠서 분신인 게 보였다)
function StealthAnchor.hideDecoyNames()
	task.spawn(function()
		local folder = workspace:WaitForChild(DECOY_FOLDER, math.huge) :: Instance -- 첫 은신 때 서버가 만든다
		local function quiet(decoy: Instance)
			local humanoid = decoy:WaitForChild("Humanoid", 5)
			if humanoid and humanoid:IsA("Humanoid") then
				humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			end
		end
		folder.ChildAdded:Connect(quiet)
		for _, decoy in folder:GetChildren() do
			task.spawn(quiet, decoy)
		end
	end)
end

return StealthAnchor

