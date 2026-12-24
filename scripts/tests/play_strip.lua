-- 플레이 중 내 캐릭터의 움직임을 한 화면에 여러 장으로 펼쳐 보기 (실제 아바타·실제로 섞인 동작 그대로. 2026-12-24 레이피어 확인 때 만듦)
-- 쓰는 법 (마을 플레이를 켠 뒤 execute_luau, datamodel_type "Client". 클라이언트에는 loadstring 이 없어 ModuleScript 로 넣는다):
--   1) local ms = Instance.new("ModuleScript") ms.Name = "TmpStrip" ms.Source = [=[이 파일]=] ms.Parent = game.ReplicatedStorage
--   2) local M = require(game.ReplicatedStorage.TmpStrip)
--      M.run({0, .1, .2, ...}, "side", 6, "attack", 바닥높이)   → 다음 공격이 시작되면 그 시각마다 한 칸 (공격은 user_mouse_input 으로 누름). "now" = 바로 시작
--      보는 곳 "side" 옆(칸 너비 12스터드) / "game" 등 뒤(시야각 70). 다 찍히면 저절로 보임 → screen_capture (Client) → M.clear()
--   칸 위 글씨 = 시각 + 재생 중인 동작 ID 끝 네 자리와 무게(%). 기본 걷기 같은 Core 동작은 안 적음
--   빈 바닥이 필요하면 서버에서 하늘에 판을 놓고 옮길 것. 플레이를 끄면 모두 사라진다
local P, RS, M = game.Players.LocalPlayer, game:GetService("RunService"), {}

function M.clear()
	local g = P.PlayerGui:FindFirstChild("TmpStrip")
	if g then g:Destroy() end
end

local function snap(c, parent) -- 지금 모습을 원점에, -Z 를 보게 복제
	local root = c.HumanoidRootPart
	local look, m = root.CFrame.LookVector, Instance.new("Model")
	local inv = CFrame.lookAt(root.Position, root.Position + Vector3.new(look.X, 0, look.Z)):Inverse()
	for _, p in c:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local q = p:Clone()
			for _, d in q:GetDescendants() do if not (d:IsA("SpecialMesh") or d:IsA("SurfaceAppearance") or d:IsA("Decal") or d:IsA("Texture")) then d:Destroy() end end
			q.Anchored = true q.CFrame = inv * p.CFrame q.Parent = m
		end
	end
	for _, n in { "Shirt", "Pants", "BodyColors" } do local x = c:FindFirstChildOfClass(n) if x then x:Clone().Parent = m end end
	local h = Instance.new("Humanoid") h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None h.EvaluateStateMachine = false h.Parent = m
	m.Parent = parent
	return root.Position.Y
end

function M.run(times, view, cols, start, floorY)
	M.clear()
	local g = Instance.new("ScreenGui") g.Name = "TmpStrip" g.IgnoreGuiInset = true g.DisplayOrder = 99999 g.ResetOnSpawn = false g.Enabled = false g.Parent = P.PlayerGui
	local vp, c, side = workspace.CurrentCamera.ViewportSize, P.Character, view == "side"
	local w, h = math.floor(vp.X / cols), math.floor(vp.Y / math.ceil(#times / cols))
	task.spawn(function()
		if start == "attack" then
			local hit = false
			local cn = c.Humanoid.Animator.AnimationPlayed:Connect(function(t) if t.Priority == Enum.AnimationPriority.Action2 then hit = true end end)
			repeat RS.PreRender:Wait() until hit
			cn:Disconnect()
		end
		local t0 = os.clock()
		for i, t in times do
			while os.clock() - t0 < t do RS.PreRender:Wait() end
			local cell = Instance.new("Frame") cell.ClipsDescendants = true cell.Size = UDim2.fromOffset(w, h) cell.Position = UDim2.fromOffset(((i - 1) % cols) * w, ((i - 1) // cols) * h) cell.Parent = g
			local v = Instance.new("ViewportFrame") v.Size = UDim2.fromOffset(vp.X, vp.Y) v.AnchorPoint = Vector2.new(.5, .5) v.Position = UDim2.fromScale(.5, .5) v.BackgroundColor3 = Color3.fromRGB(176, 182, 188)
			v.Ambient = Color3.fromRGB(160, 160, 165) v.LightColor = Color3.fromRGB(200, 198, 190) v.LightDirection = Vector3.new(.6, -1, -.3) v.Parent = cell
			local k = Instance.new("Camera") k.Parent = v v.CurrentCamera = k
			if side then k.FieldOfView = 4 k.CFrame = CFrame.lookAt(Vector3.new(-(12 * vp.Y / w / 2 / math.tan(math.rad(2))), -.4, -1.6), Vector3.new(0, -.4, -1.6))
			else k.FieldOfView = 70 k.CFrame = CFrame.lookAt(Vector3.new(0, 4.735, 12.07), Vector3.new(0, 1.5, 0)) end
			local ground = floorY - snap(c, v)
			local f = Instance.new("Part") f.Anchored = true f.Color = Color3.fromRGB(110, 112, 116) f.Size = side and Vector3.new(4, 6, 60) or Vector3.new(60, .1, 60) f.CFrame = CFrame.new(side and 3 or 0, ground - (side and 3 or .05), 0) f.Parent = v
			local ids = {}
			for _, tr in c.Humanoid.Animator:GetPlayingAnimationTracks() do
				if tr.Animation and tr.WeightCurrent > .1 and tr.Priority ~= Enum.AnimationPriority.Core then table.insert(ids, ("%s(%.0f)"):format((tr.Animation.AnimationId:match("(%d+)$") or ""):sub(-4), tr.WeightCurrent * 100)) end
			end
			local l = Instance.new("TextLabel") l.BackgroundTransparency = 1 l.TextSize = 13 l.TextXAlignment = Enum.TextXAlignment.Left l.Size = UDim2.fromOffset(w, 18) l.TextColor3 = Color3.new(0, 0, 0) l.Text = ("%.2f %s"):format(os.clock() - t0, table.concat(ids, " ")) l.Parent = cell
		end
		g.Enabled = true
	end)
end

return M
