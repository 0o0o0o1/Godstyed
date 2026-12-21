-- Town2 타르 금 화면 색 재기 (2026-12-22, 바닥 낡음 조각 다듬기에서 만듦)
-- 타르 조각이 가장 많이 모인 곳을 땅 가까이(높이 9, 22 스터드 떨어져)에서 보고 찍음 → 화면에 보이는 타르 조각 가운데 3×3 픽셀 평균.
-- 같은 자리를 타르 조각을 숨기고 한 번 더 찍어 밑 아스팔트와 비교. 카메라는 _G.TM_CAM 에 남겨 다음 재기도 같은 자리.
-- 돌려줌: 타르 평균 RGB·B/R·밝기, 밑 아스팔트 같은 값, 점 수.
local CS = game:GetService("CaptureService")
local AS = game:GetService("AssetService")
local cam = workspace.CurrentCamera
local WAIT = _G.TM_WAIT or 8
local tars = {}
-- 2026-12-22 합치기 뒤: 조각이 workspace 에 없으면 ServerStorage 원본 자리만 쓰고, 숨기기는 합친 타르 메시(FWM_tarc_tar_*)로.
local live = workspace:FindFirstChild("Town2_FloorWear")
local srcF = live or game.ServerStorage:FindFirstChild("Town2_FloorWear_Original")
for _, p in srcF:GetDescendants() do
	if p:IsA("MeshPart") and p.Name == "tar" then table.insert(tars, p) end
end
local hide = tars
if not live then
	hide = {}
	for _, p in workspace.Town2_FloorWear_Merged:GetChildren() do
		if p.Name:find("^FWM_tarc_tar_") then table.insert(hide, p) end
	end
end
-- 기준 카메라 (2026-12-22 잼): (-39.45, 9.78, -1156.19) → (-61.45, 0.78, -1162.19). _G.TM_CAM 이 없으면 이 자리.
_G.TM_CAM = _G.TM_CAM or CFrame.lookAt(Vector3.new(-39.45, 9.78, -1156.19), Vector3.new(-61.45, 0.78, -1162.19))
if not _G.TM_CAM then
	local best, bn = nil, -1
	for i = 1, #tars, 7 do
		local c = tars[i].Position; local n = 0
		for _, q in tars do if (q.Position - c).Magnitude < 30 then n += 1 end end
		if n > bn then best, bn = c, n end
	end
	_G.TM_CAM = CFrame.lookAt(best + Vector3.new(22, 9, 6), best)
end
cam.CameraType = Enum.CameraType.Scriptable -- Custom 이면 Studio 편집 카메라가 되돌려 엉뚱한 화면이 찍힘
cam.CFrame = _G.TM_CAM; cam.Focus = CFrame.new(_G.TM_CAM.Position + _G.TM_CAM.LookVector * 23)
local function shot()
	task.wait(WAIT)
	local id
	CS:CaptureScreenshot(function(x) id = x end)
	local t = 0
	while not id and t < 10 do t += task.wait(0.2) end
	assert(id, "캡처 실패")
	local img = AS:CreateEditableImageAsync(Content.fromUri(id))
	return img, img:ReadPixelsBuffer(Vector2.zero, img.Size)
end
local vp = cam.ViewportSize
local pts = {}
for _, p in tars do
	local v, on = cam:WorldToViewportPoint(p.Position)
	if on and v.Z < 70 then table.insert(pts, Vector2.new(v.X, v.Y)) end
end
local function avg(img, buf)
	local W, H = img.Size.X, img.Size.Y
	local r, g, b, n = 0, 0, 0, 0
	for _, s in pts do
		local cx, cy = math.floor(s.X * W / vp.X), math.floor(s.Y * H / vp.Y)
		for dy = -1, 1 do for dx = -1, 1 do
			local x, y = cx + dx, cy + dy
			if x >= 0 and y >= 0 and x < W and y < H then
				local o = (y * W + x) * 4
				r += buffer.readu8(buf, o); g += buffer.readu8(buf, o + 1); b += buffer.readu8(buf, o + 2); n += 1
			end
		end end
	end
	r, g, b = r / n, g / n, b / n
	return ("RGB %.1f,%.1f,%.1f B/R %.3f 밝기 %.1f"):format(r, g, b, b / r, (r + g + b) / 3)
end
local i1, b1 = shot()
local seen = avg(i1, b1)
for _, p in hide do p.Transparency = 1 end
local i2, b2 = shot()
local under = avg(i2, b2)
for _, p in hide do p.Transparency = 0.02 end
cam.CameraType = Enum.CameraType.Custom -- 편집 카메라 되돌림 (Fixed 로 두면 뷰포트가 멈춤)
return ("타르 %s | 밑 %s | 점 %d"):format(seen, under, #pts)
