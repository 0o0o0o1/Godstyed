-- Town2 차도 아스팔트 통일 + 고가 가로등 불 끄기 (2026-12-22, Town2_외관기획 3절).
-- 매끈한 회색 Asphalt(3e3e40) 차도 조각 → 큰길과 같은 재질 Road_AsphaltOld1 (색 ccc2a2). 대낮에 켜진 고가 가로등 불빛 59개(Neon "등") → 꺼진 유리색.
-- 원래 값은 파트 속성 AsUni_Mat / AsUni_Var / AsUni_Color 에 둠.  _G.AU_STAGE = 1 바꾸기 / 0 되돌리기
local STAGE = _G.AU_STAGE
local on, off, lamp = 0, 0, 0
local CH = game:GetService("ChangeHistoryService")
local function keep(p)
	if p:GetAttribute("AsUni_Mat") == nil then
		p:SetAttribute("AsUni_Mat", p.Material.Name)
		p:SetAttribute("AsUni_Var", p.MaterialVariant)
		p:SetAttribute("AsUni_Color", p.Color)
	end
end
local i = 0
for _, top in workspace:GetChildren() do
	if string.sub(top.Name, 1, 6) ~= "Town2_" then continue end
	for _, p in top:GetDescendants() do
		i += 1
		if i % 8000 == 0 then task.wait() end
		if not p:IsA("BasePart") then continue end
		if STAGE == 0 then
			local m = p:GetAttribute("AsUni_Mat")
			if m then
				p.Material = Enum.Material[m]
				p.MaterialVariant = p:GetAttribute("AsUni_Var")
				p.Color = p:GetAttribute("AsUni_Color")
				p:SetAttribute("AsUni_Mat", nil)
				p:SetAttribute("AsUni_Var", nil)
				p:SetAttribute("AsUni_Color", nil)
				off += 1
			end
		elseif p.Material == Enum.Material.Asphalt and p.MaterialVariant == "" and p.Transparency < 0.9 and p.Color:ToHex() == "3e3e40" then
			keep(p)
			p.MaterialVariant = "Road_AsphaltOld1"
			p.Color = Color3.fromHex("ccc2a2")
			on += 1
		elseif p.Name == "등" and p.Material == Enum.Material.Neon then
			keep(p)
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.fromHex("8d897c")
			lamp += 1
		end
	end
end
CH:SetWaypoint("Town2 아스팔트 통일")
return ("차도 %d, 가로등 %d, 되돌림 %d"):format(on, lamp, off)
