-- Town2 플레이 중 재기. Edit 에서 이 코드를 돌려 넣기: _G.RUN(에셋) → ReplicatedStorage.TMP_Measure (ModuleScript) 를 만듦 (재고 나면 지울 것: TMP_Measure:Destroy()).
-- 플레이 Client: settings().Rendering.QualityLevel = Enum.QualityLevel.Level05; return require(game.ReplicatedStorage.TMP_Measure)({ 자리 이름들 } 또는 nil)
-- 결과: 자리마다 삼각형/드로우콜 (그림자 포함), 들어온 파트 수
local SRC = [==[
local M = {}
local P, RS, St = game.Players.LocalPlayer, game:GetService("RunService"), game:GetService("Stats")
local cam = workspace.CurrentCamera
for _, n in { "Intro" } do local x = P.PlayerGui:FindFirstChild(n) if x then x.Enabled = false end end
local bl = cam:FindFirstChild("IntroBlur") if bl then bl.Enabled = false end
local V = Vector3.new
local SPOT = {
	{ "로터리 동쪽", V(130, 6, -1160), V(0, 20, -1160) }, { "로터리 남쪽", V(0, 6, -1050), V(0, 20, -1160) }, { "로터리 서쪽", V(-130, 6, -1160), V(0, 20, -1160) },
	{ "서쪽 큰길", V(-690, 7, -1198), V(-400, 8, -1170) }, { "북쪽 길", V(-440, 6, -1393), V(-100, 8, -1400) }, { "추모 앞", V(-62, 31, -1868), V(20, 28, -1700) },
	{ "백화점", V(-60, 6, -800), V(-230, 8, -980) }, { "동쪽 길", V(440, 7, -1460), V(300, 8, -1420) },
}
M.SPOT = SPOT
function M.hold(cf) M.cf = cf pcall(function() RS:UnbindFromRenderStep("MeasureCam") end) RS:BindToRenderStep("MeasureCam", Enum.RenderPriority.Last.Value + 50, function() cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = M.cf cam.FieldOfView = 70 end) end
function M.run(only)
M.hold(CFrame.lookAt(SPOT[1][2], SPOT[1][3]))
local out = {}
for _, s in SPOT do
	if only and not table.find(only, s[1]) then continue end
	M.cf = CFrame.lookAt(s[2], s[3])
	pcall(function() P:RequestStreamAroundAsync(s[2], 5) end)
	local last, same, t0 = -1, 0, os.clock()
	repeat task.wait(.5) local v = St.SceneTriangleCount if math.abs(v - last) < 15000 then same += 1 else same = 0 end last = v until same >= 5 or os.clock() - t0 > 12
	local t, d = 0, 0
	for _ = 1, 8 do t = math.max(t, St.SceneTriangleCount) d = math.max(d, St.SceneDrawcallCount) task.wait(.1) end
	table.insert(out, ("%s %.0fk/%d"):format(s[1], t / 1000, d))
end
local n = 0 for _, d in workspace:GetDescendants() do if d:IsA("BasePart") then n += 1 end end
return "파트 " .. n .. "\n" .. table.concat(out, "\n")
end
-- 캐릭터도 같이 옮기며 재기 (스트리밍은 캐릭터 기준). M.walk() → 자리마다 삼각형/드로우콜/들어온 파트
M.VIEW = {
	{ "로터리", V(130, 6, -1160), V(0, 20, -1160), V(130, 4, -1148) }, { "서쪽 큰길", V(-690, 7, -1198), V(-400, 8, -1170), V(-700, 4, -1198) },
	{ "언덕 학교", V(-330, 130, -2020), V(0, 10, -1200), V(-330, 112, -1995) }, { "전망대", V(0, 122, -1935), V(-60, 0, -1160), V(0, 116, -1955) },
	{ "고가 밑 큰길", V(420, 38, -1525), V(-300, 10, -1300), V(430, 34, -1525) }, { "북쪽 길", V(-440, 6, -1393), V(-100, 8, -1400), V(-448, 4, -1393) },
	{ "백화점", V(-60, 6, -800), V(-230, 8, -980), V(-52, 4, -800) },
}
function M.go(i, wait)
	local s = M.VIEW[i]
	P.Character:PivotTo(CFrame.new(s[4] + V(0, 2, 0)))
	M.hold(CFrame.lookAt(s[2], s[3]))
	for _, g in P.PlayerGui:GetChildren() do if g:IsA("ScreenGui") then g.Enabled = false end end
	pcall(function() P:RequestStreamAroundAsync(s[2], 5) end)
	task.wait(wait or 9)
	return s[1]
end
function M.walk(a, b)
	local r = {}
	for i = a or 1, b or #M.VIEW do
		local nm = M.go(i)
		local t, d, n = 0, 0, 0
		for _ = 1, 6 do t = math.max(t, St.SceneTriangleCount) d = math.max(d, St.SceneDrawcallCount) task.wait(.1) end
		for _, x in workspace:GetDescendants() do if x:IsA("BasePart") then n += 1 end end
		r[#r + 1] = ("%s %.0fk/%d 파트 %d"):format(nm, t / 1000, d, n)
	end
	return table.concat(r, "\n") .. "\n메모리 " .. math.floor(St:GetTotalMemoryUsageMb()) .. "MB 텍스처 " .. math.floor(St:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture)) .. " 메시 " .. math.floor(St:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsMeshParts))
end
return M
]==]
local o = game.ReplicatedStorage:FindFirstChild("TMP_Measure") if o then o:Destroy() end
local m = Instance.new("ModuleScript") m.Name = "TMP_Measure" m.Source = SRC m.Parent = game.ReplicatedStorage
return "넣음 " .. #SRC
