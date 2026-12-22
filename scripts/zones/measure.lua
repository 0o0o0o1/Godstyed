-- 구역마다 눈높이 자리 3곳에서 삼각형·드로우콜 (Edit 화면). _G.ZM = {"memorial", ...} 없으면 전부. _G.ZM_HIDE = "Town2_Z_Memorial" 을 주면 그것을 뺀 값도 잼.
local C = {
	memorial = { { 0, 31, -1660, 0, 30, -1860 }, { -62, 31, -1868, 20, 28, -1700 }, { 90, 31, -1850, -80, 28, -1720 } },
	dept = { { -60, 6, -1100, -250, 8, -880 }, { -390, 6, -800, -150, 6, -1000 }, { -60, 6, -800, -230, 8, -980 } },
	gas = { { 0, 6, -1210, -95, 8, -1310 }, { -60, 6, -1412, -100, 8, -1290 }, { -30, 6, -1310, -130, 8, -1320 } },
	clock = { { 0, 6, -1050, 0, 20, -1160 }, { 130, 6, -1160, 0, 20, -1160 }, { -130, 6, -1160, 0, 20, -1160 } },
	alley = { { 72, 6, -1385, 400, 8, -1385 }, { 402, 6, -1385, 75, 8, -1385 }, { 235, 6, -1398, 180, 8, -1370 } },
}
local cam, St = workspace.CurrentCamera, game:GetService("Stats")
cam.CameraType = Enum.CameraType.Scriptable
local function m(c)
	cam.CFrame = CFrame.lookAt(Vector3.new(c[1], c[2], c[3]), Vector3.new(c[4], c[5], c[6]))
	local last, same, t0 = -1, 0, os.clock()
	repeat task.wait(.5); local v = St.SceneTriangleCount; if math.abs(v - last) < 2000 then same += 1 else same = 0 end; last = v until same >= 4 or os.clock() - t0 > 12
	return St.SceneTriangleCount, St.SceneDrawcallCount
end
local hide = _G.ZM_HIDE and workspace:FindFirstChild(_G.ZM_HIDE)
local out = {}
for _, z in _G.ZM or { "memorial", "dept", "gas", "clock", "alley" } do
	for i, c in C[z] do
		local t, d = m(c); if t == 0 then return "화면이 안 그려짐 (Studio 창 최소화?)" end
		local s = ("%s%d %.0fk/%d"):format(z, i, t / 1000, d)
		if hide then
			hide.Parent = nil; local t2, d2 = m(c); hide.Parent = workspace
			s ..= (" 뺌 %.0fk/%d → 더한 값 +%.0fk/+%d"):format(t2 / 1000, d2, (t - t2) / 1000, d - d2)
		end
		table.insert(out, s)
	end
end
return table.concat(out, "\n")
