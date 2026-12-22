-- Town2 재기 도구 (스킬 roblox-map-optimize). 플레이 중에 씀.
--   플레이 중에는 loadstring 이 안 됨 → Edit 에서 이 소스를 ReplicatedStorage.MeasureTool (ModuleScript) 로 넣고 플레이,
--   Server 에서 require 한 번 → Client 에서 local MZ = require(...). 다 쓰면 Edit 에서 MeasureTool 을 지울 것
--   MZ.go(i) 자리로 이동 · MZ.read() → 삼각형, 드로우콜 (그림자 뺌), 그림자 삼각형, 그림자 드로우콜 · MZ.stable(초) 값이 멈출 때까지 기다렸다 읽기
--   MZ.set(true/false) 합친 맵 / 원래 맵 (Server 에서 원래 조각을 workspace 로 옮김 — 플레이를 끄면 사라짐)
--   MZ.compare(번) 자리 5곳에서 원래→합친 것을 번갈아 재기
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
if RunService:IsServer() then
	local SS = game:GetService("ServerStorage")
	local sets = {}
	for _, st in SS:GetChildren() do
		local n = st.Name:match("^Town2_(.+)_Original$")
		local m = n and workspace:FindFirstChild("Town2_" .. n .. "_Merged")
		if m then
			sets[n] = { store = st, homes = st:GetChildren(), merged = m }
		end
	end
	local rf = RS:FindFirstChild("MeasureRF") or Instance.new("RemoteFunction")
	rf.Name = "MeasureRF"
	rf.Parent = RS
	local fp = Instance.new("Part")
	fp.Anchored, fp.Transparency, fp.CanCollide, fp.CanQuery = true, 1, false, false
	fp.Size, fp.Name, fp.Parent = Vector3.one, "MeasureFocus", workspace
	rf.OnServerInvoke = function(pl, cmd, a, b)
		if cmd == "set" then
			for n, s in sets do
				if not b or b == n then
					s.merged.Parent = a and workspace or SS
					for i, h in s.homes do
						h.Parent = a and s.store or workspace
						if i % 40 == 0 then
							task.wait()
						end
					end
				end
			end
		elseif cmd == "focus" then
			fp.Position = a
			pl.ReplicationFocus = fp
			local ch = pl.Character
			if ch and ch.PrimaryPart then
				ch.PrimaryPart.Anchored = true
				ch:PivotTo(CFrame.new(a + Vector3.new(-14, 3, 0)))
			end
		end
		return true
	end
	local l = {}
	for n, s in sets do
		table.insert(l, n .. " " .. #s.merged:GetChildren())
	end
	return "서버 준비: " .. table.concat(l, ", ")
end

local MZ = {}
_G.MZ = MZ
local rf = RS:WaitForChild("MeasureRF", 10)
local SAS = game:GetService("SceneAnalysisService")
local pl = game:GetService("Players").LocalPlayer
MZ.spots = { { -690, 2, -1198 }, { -440, 0, -1393 }, { 42, 24, -1585 }, { -337, 0, -1483 }, { 440, 2, -1460 } }
pcall(function()
	pl.PlayerGui.Intro.Enabled = false
end)
for _, w in { workspace.CurrentCamera, game:GetService("Lighting") } do
	local b = w:FindFirstChild("IntroBlur")
	if b then
		b.Enabled = false
	end
end
pcall(function()
	RunService:UnbindFromRenderStep("MeasureCam")
end)
RunService:BindToRenderStep("MeasureCam", Enum.RenderPriority.Last.Value + 50, function()
	if MZ.cf then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
		workspace.CurrentCamera.CFrame = MZ.cf
	end
	if MZ.clock then
		game:GetService("Lighting").ClockTime = MZ.clock
	end
end)
function MZ.read()
	local t, d, st, sd = 0, 0, 0, 0
	for _, c in SAS:GetTriangleCompositionAsync().Children do
		t += c.Sizes.Triangles
		d += c.Sizes.Drawcalls
		for _, x in if c.Name == "Shadows" then { c } else (c.Children or {}) do
			if x.Name == "Shadows" then
				t -= x.Sizes.Triangles
				d -= x.Sizes.Drawcalls
				st += x.Sizes.Triangles
				sd += x.Sizes.Drawcalls
			end
		end
	end
	return t, d, st, sd
end
function MZ.stable(max)
	local a, b = MZ.read()
	local t0, ok = os.clock(), 0
	while os.clock() - t0 < (max or 24) do
		task.wait(3)
		local c, d = MZ.read()
		ok = (math.abs(c - a) < a * 0.004 and math.abs(d - b) <= math.max(3, b * 0.004)) and ok + 1 or 0
		a, b = c, d
		if ok >= 2 then
			break
		end
	end
	return a, b
end
function MZ.look(pos, cf)
	rf:InvokeServer("focus", pos)
	MZ.cf = cf
	pcall(function()
		pl:RequestStreamAroundAsync(pos, 8)
	end)
end
function MZ.go(i)
	local x, y, z = table.unpack(MZ.spots[i])
	MZ.look(Vector3.new(x, y, z), CFrame.lookAt(Vector3.new(x - 10, y + 8.5, z), Vector3.new(x + 50, y + 5.5, z)))
end
function MZ.set(on, name)
	rf:InvokeServer("set", on, name)
end
-- 렌더 시간: 몇 초 동안의 가운데 값 (밀리초)
function MZ.times(sec)
	local S = game:GetService("Stats")
	local c, g, f = {}, {}, {}
	local t0 = os.clock()
	while os.clock() - t0 < (sec or 5) do
		table.insert(f, RunService.RenderStepped:Wait() * 1000)
		table.insert(c, S.RenderCPUFrameTime * 1000)
		table.insert(g, S.RenderGPUFrameTime * 1000)
	end
	for _, l in { c, g, f } do
		table.sort(l)
	end
	return c[#c // 2 + 1], g[#g // 2 + 1], f[#f // 2 + 1]
end
-- 전후 사진 자리: { 이름, 스트리밍 자리, 카메라 } · MZ.shot(i) 로 맞추고 screen_capture (UI·캐릭터 숨김, 해 고정)
MZ.photo = {
	{ "서쪽 길", Vector3.new(-690, 2, -1198), CFrame.lookAt(Vector3.new(-700, 10.5, -1198), Vector3.new(-640, 7.5, -1198)) },
	{ "사무실 쪽 도로", Vector3.new(42, 24, -1585), CFrame.lookAt(Vector3.new(32, 32.5, -1585), Vector3.new(92, 29.5, -1585)) },
	{ "사무실 가까이", Vector3.new(400, 26, -1560), CFrame.lookAt(Vector3.new(400, 45, -1540), Vector3.new(560, 60, -1660)) },
	{ "언덕에서 본 마을", Vector3.new(-576, 105, -1917), CFrame.lookAt(Vector3.new(-560, 125, -1890), Vector3.new(100, 0, -1480)) },
	{ "스폰 근처", Vector3.new(440, 2, -1460), CFrame.lookAt(Vector3.new(430, 10.5, -1460), Vector3.new(490, 7.5, -1460)) },
	{ "사무실 멀리서", Vector3.new(240, 26, -1560), CFrame.lookAt(Vector3.new(240, 95, -1560), Vector3.new(560, 60, -1665)) },
	{ "병원 멀리서", Vector3.new(-60, 2, -1480), CFrame.lookAt(Vector3.new(-60, 120, -1480), Vector3.new(-310, 55, -1680)) },
}
-- 사진용 낮 고정: 낮/밤 전환·구름에 상관없이 같은 빛으로 (LightingConfig.Day 값을 매 프레임 다시 씀)
local dayOn
function MZ.day()
	if dayOn then
		return
	end
	local cfg = require(game:GetService("ReplicatedStorage").Shared.Config.LightingConfig)
	local L = game:GetService("Lighting")
	dayOn = game:GetService("RunService").RenderStepped:Connect(function()
		for target, props in cfg.Day do
			local inst = target == "Lighting" and L or L:FindFirstChild(target)
			if inst then
				for k, v in props do
					inst[k] = v
				end
			end
		end
		local cl = workspace.Terrain:FindFirstChildOfClass("Clouds")
		if cl then
			cl.Enabled = false
		end
	end)
end
function MZ.shot(i)
	MZ.clock = 13
	MZ.day()
	MZ.look(MZ.photo[i][2], MZ.photo[i][3])
	for _, g in pl.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") then
			g.Enabled = false
		end
	end
	pcall(function()
		game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
	end)
	if pl.Character then
		for _, d in pl.Character:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				d.LocalTransparencyModifier = 1
			end
		end
	end
end
-- 사진 자리에서 삼각형/드로우콜 CPU/GPU ms
function MZ.stat(i)
	MZ.shot(i)
	task.wait(12)
	local t, d = MZ.stable(24)
	local c, g = MZ.times(5)
	local n = 0
	for _, f in workspace:GetChildren() do
		if f.Name:find("Town2") then
			for _, p in f:GetDescendants() do
				if p:IsA("BasePart") then
					n += 1
				end
			end
		end
	end
	return string.format("%s %.1f만/%d %.2f/%.2f 들어온 파트 %d", MZ.photo[i][1], t / 1e4, d, c, g, n)
end
return MZ
