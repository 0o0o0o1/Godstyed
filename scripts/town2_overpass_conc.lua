-- 고가도로 콘크리트를 새 재질 하나로 (2026-12-22). 멀쩡한 고가(Town2_Blockout.고가도로) + 무너진 고가(Town2_OverpassWest) + 끊어진 경사로(Town2_OverpassRamps).
--   텍스처 = scripts/overpass_textures.py (base) → MaterialVariant Town2_Overpass_Conc (26 스터드, Organic — 14 는 멀리서 얼룩이 잘게 되풀이돼 보임)
-- _G.OC_STAGE = 1 바꾸기 / 0 되돌리기. 원래 값은 파트 속성 OvConc_Mat · OvConc_Var · OvConc_Color.
local STAGE = _G.OC_STAGE or 1
local MS = game:GetService("MaterialService")
local CHS = game:GetService("ChangeHistoryService")
local NAME = "Town2_Overpass_Conc"
local IDS = { "75456957920360", "120237450005761", "114501523998660" }
local H = Color3.fromHex
-- 부재마다 아주 조금 다른 톤 (한 덩어리로 안 보이게). 전체 평균은 예전 멀쩡한 고가의 화면 톤과 같음
local TINT = { { "방호벽", "e2dcd0" }, { "분리대", "dfd9cd" }, { "거더", "d0cabb" }, { "윗판", "cdc6b8" }, { "발치", "bab3a4" },
	{ "잔해", "d6cfc1" }, { "교대", "d6cfc2" }, { "날개벽", "d6cfc2" }, { "", "dbd4c6" } }
local ROOTS = { workspace.Town2_Blockout["고가도로"], workspace.Town2_OverpassWest, workspace.Town2_OverpassRamps }
CHS:SetWaypoint("Overpass concrete before")
local n, back = 0, 0
if STAGE == 1 then
	local mv = MS:FindFirstChild(NAME) or Instance.new("MaterialVariant")
	mv.Name = NAME
	mv.BaseMaterial = Enum.Material.Concrete
	mv.ColorMap = "rbxassetid://" .. IDS[1]
	mv.NormalMap = "rbxassetid://" .. IDS[2]
	mv.RoughnessMap = "rbxassetid://" .. IDS[3]
	mv.StudsPerTile = 26
	mv.MaterialPattern = Enum.MaterialPattern.Organic
	mv.Parent = MS
end
local list = {}
for _, root in ROOTS do
	for _, p in root:GetDescendants() do table.insert(list, p) end
end
for _, p in workspace.Town2_Blockout["길"]:GetDescendants() do -- 기둥 받침이 올라앉은 길 가운데 분리대 3개
	if p.Name == "분리대" then table.insert(list, p) end
end
do
	for _, p in list do
		if p:IsA("BasePart") then
			local m = p:GetAttribute("OvConc_Mat")
			if STAGE == 0 and m then
				p.Material = Enum.Material[m]
				p.MaterialVariant = p:GetAttribute("OvConc_Var")
				p.Color = p:GetAttribute("OvConc_Color")
				for _, a in { "OvConc_Mat", "OvConc_Var", "OvConc_Color" } do p:SetAttribute(a, nil) end
				back += 1
			elseif STAGE == 1 and p.Material == Enum.Material.Concrete then
				if not m then
					p:SetAttribute("OvConc_Mat", p.Material.Name)
					p:SetAttribute("OvConc_Var", p.MaterialVariant)
					p:SetAttribute("OvConc_Color", p.Color)
				end
				p.MaterialVariant = NAME
				for _, t in TINT do
					if string.find(p.Name, t[1], 1, true) then p.Color = H(t[2]) break end
				end
				n += 1
			end
		end
	end
end
CHS:SetWaypoint("Overpass concrete after")
return ("바꾼 파트 %d, 되돌린 파트 %d"):format(n, back)
