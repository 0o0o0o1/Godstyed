-- 빈 맵에서 플레이를 켠 뒤 클라이언트에 한 번. 그다음:  return _G.shots({ {0,"game","Deicide"}, {14,"game","Uncommon"}, {0,"side","Deicide"} })
--   { 시각(0 밤, 14 낮), 카메라(game = 견본의 게임 시점, side = 옆), 등급 } — 하나에 약 3.6초. 앞뒤로 video_capture 를 켜고 꺼서 cut_video.py 로 자름.
--   카메라는 execute_luau 가 끝나면 원래대로 돌아가므로 shots 안에서 매번 잡음
local P = game.Players.LocalPlayer
local ch = P.Character or P.CharacterAdded:Wait()
local root = ch:WaitForChild("HumanoidRootPart") task.wait(1)
root.CFrame = CFrame.lookAt(Vector3.new(30, 3.2, 20), Vector3.new(30, 3.2, -20)) task.wait(0.5)
local hand = ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")
local m = Instance.new("Model") m.Name = "HeldWeapon" -- 칼 대신 막대
local p = Instance.new("Part") p.Size, p.Color, p.Material, p.CanCollide, p.Massless = Vector3.new(0.12, 0.12, 4.6), Color3.fromRGB(200, 215, 230), Enum.Material.Metal, false, true p.Parent = m
local w = Instance.new("Weld") w.Part0, w.Part1, w.C0 = hand, p, CFrame.new(0, -0.2, -1.9) w.Parent = p
m.Parent = ch
local mod = P.PlayerScripts.SkillController.Vfx.FrostBurst
_G.FB, _G.PV = require(mod), require(mod.Preview)
_G.FB.prepare("Uncommon") _G.FB.prepare("Deicide")
function _G.cam(view)
	local f, c = root.Position - Vector3.new(0, 3, 0), workspace.CurrentCamera
	c.CameraType = Enum.CameraType.Scriptable
	if view == "game" then
		local t, a, b = f + Vector3.new(0, 4.6, -0.3), math.rad(27), math.rad(11)
		c.FieldOfView = 70 c.CFrame = CFrame.lookAt(t + 14 * Vector3.new(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)), t)
	else
		local t = f + Vector3.new(0, 4.3, -7)
		c.FieldOfView = 25.5 c.CFrame = CFrame.lookAt(t + Vector3.new(33.5, 3.2, 3.5), t)
	end
end
function _G.shots(list)
	local out = {}
	for _, s in list do
		game.Lighting.ClockTime = s[1] _G.cam(s[2]) task.wait(0.5)
		local n, worst = 0, 0
		local c = game:GetService("RunService").RenderStepped:Connect(function(dt) n += 1 worst = math.max(worst, dt) end)
		_G.PV.show(_G.FB, s[3]) task.wait(3.1) c:Disconnect()
		local q = _G.PF
		table.insert(out, string.format("%d시 %s %s: 초당 %d장, 가장 긴 한 장 %dms, 계산 평균 %.2fms 최대 %.2fms", s[1], s[2], s[3], n / 3.1, worst * 1000, q.sum / q.n, q.max))
	end
	return table.concat(out, "\n")
end
task.wait(2)
return "준비됨"
