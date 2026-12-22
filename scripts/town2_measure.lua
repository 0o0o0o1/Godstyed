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
return MZ
