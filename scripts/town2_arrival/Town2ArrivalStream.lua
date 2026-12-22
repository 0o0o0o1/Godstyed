-- Town2 트럭 장면 동안만 첫 컷 자리도 불러오게 함 (서버, 2026-12-23). 불러오는 거리가 512 라 내릴 자리(51,-1120)에서 611 떨어진 첫 컷이 비던 것.
-- 장면이 끝나면 클라이언트가 Town2ArrivalDone 을 보내고, 안 보내도 MAX 초 뒤 풀림. 받는 값은 없음 (자기 것만 풀 수 있음).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MAX = 150

local part = Instance.new("Part")
part.Name = "Town2ArrivalFocus"
part.Size = Vector3.one
part.Position = Vector3.new(-480, 5, -1145)
part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
part.Transparency = 1
part.Parent = workspace

local done = Instance.new("RemoteEvent")
done.Name = "Town2ArrivalDone"
local arrival = game:GetService("ReplicatedFirst"):FindFirstChild("Town2Arrival")
if arrival then
	local Path = require(arrival.Path)
	done:SetAttribute("Need", Path.countNear(Path.STREAM[1]))
end
done.Parent = ReplicatedStorage

local active: { [Player]: boolean } = {}
local function release(player: Player)
	if active[player] then
		active[player] = nil
		player:RemoveReplicationFocus(part)
	end
end
local function add(player: Player)
	if active[player] then
		return
	end
	active[player] = true
	player:AddReplicationFocus(part)
	task.delay(MAX, function()
		if player.Parent then
			release(player)
		end
	end)
end
done.OnServerEvent:Connect(release)
Players.PlayerRemoving:Connect(function(player)
	active[player] = nil
end)
Players.PlayerAdded:Connect(add)
for _, player in Players:GetPlayers() do
	add(player)
end
