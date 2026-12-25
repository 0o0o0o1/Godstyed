-- 레이피어로 서기·걷기·달리기 할 때 발이 바닥에 얼마나 묻히고 미끄러지는지 재는 시험 (2026-12-26, 네모 몸으로 바꾸기 전·후 비교용)
-- 쓰는 법: 마을 플레이를 켠 뒤 같은 글을 execute_luau 로 두 번 (약 15초). 플레이를 끄면 모두 사라짐
--   1) datamodel_type "Server": 하늘에 빈 바닥을 놓고 캐릭터를 옮긴 뒤 레전더리 레이피어를 쥐여 줌 (가방은 안 건드림)
--   2) datamodel_type "Client": 재고 글로 돌려줌
-- 묻힘 = 발 상자(부위 크기)의 가장 낮은 모서리가 바닥 아래로 들어간 깊이(스터드)
-- 디딘 발 = 몸보다 뒤로 가고 있는 발 (이동 빠르기의 0.4배 넘게). 미끄러짐 = 디딘 발이 바닥 위에서 움직이는 빠르기(스터드/초, 0 이 이상적)
local Players, RunService, RS = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local FLOOR_Y = 1500

if RunService:IsServer() then
	local p = Players:GetPlayers()[1]
	local floor = workspace:FindFirstChild("TmpFootFloor") or Instance.new("Part")
	floor.Name, floor.Anchored, floor.Size = "TmpFootFloor", true, Vector3.new(400, 4, 1200)
	floor.CFrame, floor.Material, floor.Color = CFrame.new(3000, FLOOR_Y - 2, 3000), Enum.Material.Concrete, Color3.fromRGB(120, 118, 112)
	floor.Parent = workspace
	p:RequestStreamAroundAsync(floor.Position, 5)
	p.Character:PivotTo(CFrame.new(3000, FLOOR_Y + 4, 3000))
	local def = require(RS.Shared.Data.ItemDatabase).get("frostwing_rapier")
	require(game:GetService("ServerScriptService").Services.Combat.WeaponHolder).attach(p.Character, { id = "frostwing_rapier", weaponType = def.weaponType, impactType = "Blade", modelName = def.modelName }, "Legendary")
	return "준비됨: " .. tostring(p.Character:GetAttribute("HeldWeaponId"))
end

local me = Players.LocalPlayer
local dir = Vector3.zero
task.wait(1.5)
RunService:BindToRenderStep("TmpFootMove", Enum.RenderPriority.Input.Value + 5, function()
	local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	if h then h:Move(dir) end
end)
local action = RS.Remotes.MovementAction
local function lowest(p)
	local lo = math.huge
	for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do
		lo = math.min(lo, (p.CFrame * (p.Size / 2 * Vector3.new(x, y, z))).Y)
	end end end
	return lo - FLOOR_Y
end
local function pick(t, q) return t[math.clamp(math.round(#t * q), 1, math.max(1, #t))] or 0 end
local function run(label, move, sprint, seconds)
	local c = me.Character
	local root = c.HumanoidRootPart
	dir = move
	action:FireServer("Sprint", sprint)
	task.wait(1.4)
	local all, slide, stance, speed, n, prev = {}, {}, {}, 0, 0, nil
	local t0 = os.clock()
	repeat
		local dt = RunService.Heartbeat:Wait()
		local v = (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
		local now, low = { root = root.Position }, math.huge
		for _, name in { "LeftFoot", "RightFoot" } do
			local y = lowest(c[name])
			low = math.min(low, y)
			now[name] = c[name].Position
			if prev then
				if move.Magnitude == 0 then
					table.insert(stance, y)
				else
					local world = (now[name] - prev[name]):Dot(move) / dt
					local rel = world - (now.root - prev.root):Dot(move) / dt
					if rel < -v * .4 then table.insert(slide, world) table.insert(stance, y) end
				end
			end
		end
		table.insert(all, low)
		speed += v n += 1 prev = now
	until os.clock() - t0 > seconds
	table.sort(all) table.sort(slide) table.sort(stance)
	return ("%s: 묻힘 최대 %.2f | 디딘 발 높이 10%%~90%% %.2f ~ %.2f | 디딘 발 미끄러짐 가운데값 %.1f / 이동 %.1f"):format(label, math.max(0, -all[1]), pick(stance, .1), pick(stance, .9), pick(slide, .5), speed / n)
end
local c = me.Character
local out = { ("허벅지 %.3f 정강이 %.3f 엉덩이높이 %.3f"):format(c.LeftUpperLeg.Size.Y, c.LeftLowerLeg.Size.Y, c.Humanoid.HipHeight) }
table.insert(out, run("서기", Vector3.zero, false, 1.2))
table.insert(out, run("걷기", Vector3.new(0, 0, -1), false, 2.6))
table.insert(out, run("달리기", Vector3.new(0, 0, 1), true, 2.6))
action:FireServer("Sprint", false)
RunService:UnbindFromRenderStep("TmpFootMove")
return table.concat(out, "\n")
