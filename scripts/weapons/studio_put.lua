-- studio_table.py 의 표 T + studio_build.lua 뒤에 붙여 한 번에 올림(upload_luau.py) → 표에 있는 자루를 모두 조립해 ReplicatedStorage.Assets.Weapons 에 넣고(같은 이름은 바꿈) 결과 줄을 돌려줌
--   데이사이드 = 레전더리와 똑같은 모델 + 파티클 (사용자 결정 2026-12-23)
local W = game:GetService("ReplicatedStorage").Assets.Weapons
local out = {}
local function put(name, w, fx)
	local ok, m = pcall(build, name, w, fx)
	if not ok then table.insert(out, "실패 " .. name .. " " .. tostring(m)) return end
	local old = W:FindFirstChild(name) if old then old:Destroy() end
	m.Parent = W
	table.insert(out, ("%s 파트 %d 높이 %.2f"):format(name, #m:GetDescendants(), m.Body.Size.Y))
end
for name, w in T do
	put(name, w, false)
	if name:match("_legendary$") then put(name:gsub("_legendary$", "_deicide"), w, true) end
end
table.sort(out)
return table.concat(out, "\n")
