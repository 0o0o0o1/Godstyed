-- Town2 바닥 화면 색 재기 (2026-12-21, 바닥 통일 2단계에서 만듦)
-- 기준 카메라 (150,140,−860) → (150,0,−1250) 에 세우고 WAIT 초 뒤 CaptureService 로 찍어 EditableImage 로 읽음.
-- 화면을 STEP 픽셀 격자로 레이를 쏴서 맞은 것을 종류별로 나눔: Town2_Blockout 파트 = 재질 이름, 지형 = "T_"..재질, 그 밖 = "기타".
-- 맵에 이미 깔린 Road_AsphaltOld1·Road_MudDark 조각 = "맵_<이름>". 키 뒤 @n = 카메라 거리 200 스터드 띠.
-- 종류별 평균 화면 색, B/R, G/R, 밝기, 점 수를 돌려줌. 사용: _G.FM_WAIT = 12 (기본 12초).
local CS = game:GetService("CaptureService")
local AS = game:GetService("AssetService")
local cam = workspace.CurrentCamera
local WAIT = _G.FM_WAIT or 12
local STEP = 5
cam.CFrame = CFrame.lookAt(Vector3.new(150, 140, -860), Vector3.new(150, 0, -1250))
task.wait(WAIT)
local id
CS:CaptureScreenshot(function(x) id = x end)
local t = 0
while not id and t < 10 do t += task.wait(0.2) end
assert(id, "캡처 실패")
local img = AS:CreateEditableImageAsync(Content.fromUri(id))
local W, H = img.Size.X, img.Size.Y
local buf = img:ReadPixelsBuffer(Vector2.zero, img.Size)
local vp = cam.ViewportSize
local B = workspace.Town2_Blockout
local acc = {}
for py = 0, H - 1, STEP do
	for px = 0, W - 1, STEP do
		local ray = cam:ViewportPointToRay(px * vp.X / W, py * vp.Y / H)
		local rp = RaycastParams.new()
		local ex = {}
		local hit
		for _ = 1, 6 do
			rp.FilterDescendantsInstances = ex
			hit = workspace:Raycast(ray.Origin, ray.Direction * 4000, rp)
			if hit and hit.Instance:IsA("BasePart") and hit.Instance.Transparency > 0.5 then
				table.insert(ex, hit.Instance)
			else
				break
			end
		end
		if hit then
			local k
			if hit.Instance == workspace.Terrain then
				k = "T_" .. hit.Material.Name
			elseif hit.Instance:IsDescendantOf(B) then
				k = hit.Instance.Material.Name
			elseif hit.Instance.MaterialVariant == "Road_AsphaltOld1" or hit.Instance.MaterialVariant == "Road_MudDark" then
				k = "맵_" .. hit.Instance.MaterialVariant
			else
				k = "기타"
			end
			k = k .. "@" .. math.floor(hit.Distance / 200) -- 거리 띠 (안개 차이 비교용)
			local i = (py * W + px) * 4
			local a = acc[k] or { 0, 0, 0, 0 }
			a[1] += buffer.readu8(buf, i); a[2] += buffer.readu8(buf, i + 1); a[3] += buffer.readu8(buf, i + 2); a[4] += 1
			acc[k] = a
		end
	end
end
img:Destroy()
local out = {}
for k, a in acc do
	if a[4] >= 40 then
		local r, g, b = a[1] / a[4], a[2] / a[4], a[3] / a[4]
		table.insert(out, string.format("%s %02x%02x%02x B/R %.2f G/R %.2f 밝기 %.0f n%d", k, r, g, b, b / r, g / r, (r + g + b) / 3, a[4]))
	end
end
table.sort(out)
return table.concat(out, "\n")
