-- studio_table.py 의 표 T + studio_build.lua 뒤에 붙여 한 번에 올림(upload_luau.py) → 표에 있는 자루를 모두 조립해 ReplicatedStorage.Assets.Weapons 에 넣고(같은 이름은 바꿈) 결과 줄을 돌려줌
--   데이사이드 = 레전더리와 똑같은 모델 + 파티클 (사용자 결정 2026-12-23)
local W = game:GetService("ReplicatedStorage").Assets.Weapons
local out = {}
-- 옛 모델에 다른 작업이 더해 둔 것(BladeGlow 빛, FxRest 같은 스크립트, WeaponOutline·RestFar 같은 속성, 태그)을 새 모델로 옮김. 자루가 길어져 머리가 손에서 멀어진 만큼(TrailBase 차이) 어태치먼트도 올림
--   2026-12-24: 이게 없어서 레전더리·데이사이드의 빛과 스크립트를 지운 적 있음 → 게시본(InsertService:LoadAsset)에서 되살림
local function carry(old, new)
	local n, dy = 0, new.Handle.TrailBase.Position - old.Handle.TrailBase.Position
	local function mark(a, b) for k, v in a:GetAttributes() do if b:GetAttribute(k) == nil then b:SetAttribute(k, v) n += 1 end end for _, t in a:GetTags() do b:AddTag(t) end end
	local function walk(a, b)
		mark(a, b)
		for _, c in a:GetChildren() do
			local d = b:FindFirstChild(c.Name)
			if d and d.ClassName == c.ClassName then walk(c, d)
			else local x = c:Clone() if x:IsA("Attachment") and a == old.Handle then x.Position += dy end x.Parent = b n += 1 end
		end
	end
	walk(old, new)
	for _, x in new:GetDescendants() do if x:IsA("Beam") or x:IsA("Trail") then for _, p in { "Attachment0", "Attachment1" } do local a = (x :: any)[p] if a and not a:IsDescendantOf(new) then (x :: any)[p] = new:FindFirstChild(a.Name, true) end end end end
	return n
end
local function put(name, w, fx)
	local ok, m = pcall(build, name, w, fx)
	if not ok then table.insert(out, "실패 " .. name .. " " .. tostring(m)) return end
	local old, kept = W:FindFirstChild(name), 0 if old then kept = carry(old, m) old:Destroy() end
	m.Parent = W
	table.insert(out, ("%s 파트 %d 높이 %.2f 옮긴 것 %d"):format(name, #m:GetDescendants(), m.Body.Size.Y, kept))
end
for name, w in T do
	put(name, w, false)
	if name:match("_legendary$") then put(name:gsub("_legendary$", "_deicide"), w, true) end
end
table.sort(out)
return table.concat(out, "\n")
