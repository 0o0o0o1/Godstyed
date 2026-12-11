-- ⑦-3a Town2 보도 바닥: 실사 스캔 블록 MaterialVariant (execute_luau 에 그대로)
-- 텍스처는 sidewalk_mv_build.py → 그룹 597081155 업로드 (texture_ids.json "Sidewalk").
-- SetBaseMaterialOverride 는 쓰지 않음 (옛 마을 Pavement 까지 바뀜) → Town2_Blockout 의 Pavement 파트에만 MaterialVariant.
-- 원래 색은 속성 OrigColor 에 남김 (되돌리기: MaterialVariant="" , Color=OrigColor).
local MS = game:GetService("MaterialService")
local mv = MS:FindFirstChild("Town2_Sidewalk") or Instance.new("MaterialVariant")
mv.Name = "Town2_Sidewalk"
mv.BaseMaterial = Enum.Material.Pavement
mv.ColorMap = "rbxassetid://83301550109701"
mv.NormalMap = "rbxassetid://84413188642333"
mv.RoughnessMap = "rbxassetid://98018428585212"
mv.StudsPerTile = 10                         -- 한 장 5×5 판 → 판 하나 약 2 스터드
mv.MaterialPattern = Enum.MaterialPattern.Regular -- Organic 은 장을 돌리고 밀어 판 격자가 깨짐
mv.Parent = MS

local n = 0
for _, d in workspace.Town2_Blockout:GetDescendants() do
	if d:IsA("BasePart") and d.Material == Enum.Material.Pavement then
		if d:GetAttribute("OrigColor") == nil then d:SetAttribute("OrigColor", d.Color) end
		d.MaterialVariant = "Town2_Sidewalk"
		d.Color = Color3.fromRGB(238, 232, 220) -- ColorMap 에 곱해짐 (흰색에 가깝게, 장면 푸른 기 살짝 상쇄)
		n += 1
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 보도 MaterialVariant")
return n -- 38
