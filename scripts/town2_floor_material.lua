-- Town2 바닥 통일 2단계: 재질 (2026-12-21). 1단계 색(town2_floor_color.lua) 뒤에 실행.
-- 대상: Workspace.Town2_Blockout 의 Asphalt·Pebble·Concrete 파트만. 보도(Pavement + Town2_Sidewalk)·로터리 섬 Grass 는 그대로.
--   차도 Asphalt  → MV Road_AsphaltOld1 (맵의 모든 길·균열·포트홀이 쓰는 것, spt 10 그대로 — 공용이라 안 바꿈)
--   잔해 띠 Pebble → 재질 Concrete + MV Debris_ConcreteRubble (맵 잔해 재질, spt 10 그대로).
--                   시험해서 뺀 것: Mud + Road_MudDark (흰 틴트로도 화면 밝기 44·B/R 1.29, 너무 어둡고 푸름),
--                   Ground + Road_LeafLitter (붉은 보랏빛 낙엽 얼룩으로 튐)
--   콘크리트      → 새 MV Town2_Floor_Conc (BaseMaterial Concrete) = 물류 창고 conc 텍스처 그대로 (texture_ids.json Warehouse.conc),
--                   spt 9 = 창고 UVSC conc 9 스터드/타일, Organic (긴 거더·옹벽에서 반복 안 보이게)
-- 색(틴트)은 새 텍스처에 곱해짐 → 기준 카메라 화면에서 종류별 색을 재서(town2_floor_measure.lua) 같은 거리 띠의 지형 Ground 톤으로 맞춘 값.
-- _G.FM2_STAGE = 1 바꾸기 / 0 되돌리기. 원래 값은 파트 속성 Floor2_OrigMaterial·Floor2_OrigVariant·Floor2_PrevColor (1단계 Floor_OrigColor 는 안 건드림).
-- 주의: 2단계 뒤에 1단계 STAGE 1 을 다시 돌리면 2단계 틴트를 1단계 색으로 덮음 (되돌릴 때는 2단계 STAGE 0 → 1단계 STAGE 0 순서).
local STAGE = _G.FM2_STAGE or 1
local CHS = game:GetService("ChangeHistoryService")
local MS = game:GetService("MaterialService")
local B = workspace.Town2_Blockout
local H = Color3.fromHex
local CONC = "Town2_Floor_Conc"

-- 재질 | 1단계 색 → {새 재질, 새 MV, 새 틴트}
local MAP = _G.FM2_MAP or {
	Asphalt = { ["4a4238"] = { "Asphalt", "Road_AsphaltOld1", "ccc2a2" } },
	Pebble = { ["74685a"] = { "Concrete", "Debris_ConcreteRubble", "bfb09b" } },
	Concrete = {
		["948e83"] = { "Concrete", CONC, "f4f0e9" },
		["6f695f"] = { "Concrete", CONC, "b6b2ac" }, -- 옹벽 (어두운 쪽, 1단계 비율 0.75)
	},
}

local changed, restored, skipped = 0, 0, 0
CHS:SetWaypoint("Town2 바닥 재질 전")
if STAGE == 1 then
	local mv = MS:FindFirstChild(CONC)
	if not mv then
		mv = Instance.new("MaterialVariant")
		mv.Name = CONC
		mv.BaseMaterial = Enum.Material.Concrete
		mv.ColorMap = "rbxassetid://110660484820550"
		mv.NormalMap = "rbxassetid://121367589787937"
		mv.RoughnessMap = "rbxassetid://131723071888762"
		mv.StudsPerTile = 9
		mv.MaterialPattern = Enum.MaterialPattern.Organic
		mv.Parent = MS
	end
	for _, p in B:GetDescendants() do
		if p:IsA("BasePart") then
			local origMat = p:GetAttribute("Floor2_OrigMaterial") or p.Material.Name
			local m = MAP[origMat]
			if m then
				local prev = p:GetAttribute("Floor2_PrevColor") or p.Color
				local new = m[prev:ToHex()]
				if new then
					if not p:GetAttribute("Floor2_OrigMaterial") then
						p:SetAttribute("Floor2_OrigMaterial", p.Material.Name)
						p:SetAttribute("Floor2_OrigVariant", p.MaterialVariant)
						p:SetAttribute("Floor2_PrevColor", p.Color)
					end
					p.Material = Enum.Material[new[1]]
					p.MaterialVariant = new[2]
					p.Color = H(new[3])
					changed += 1
				else
					skipped += 1
				end
			end
		end
	end
elseif STAGE == 0 then
	for _, p in B:GetDescendants() do
		if p:IsA("BasePart") and p:GetAttribute("Floor2_OrigMaterial") then
			p.Material = Enum.Material[p:GetAttribute("Floor2_OrigMaterial")]
			p.MaterialVariant = p:GetAttribute("Floor2_OrigVariant") or ""
			p.Color = p:GetAttribute("Floor2_PrevColor")
			p:SetAttribute("Floor2_OrigMaterial", nil)
			p:SetAttribute("Floor2_OrigVariant", nil)
			p:SetAttribute("Floor2_PrevColor", nil)
			restored += 1
		end
	end
	local mv = MS:FindFirstChild(CONC)
	if mv then mv:Destroy() end
end
CHS:SetWaypoint("Town2 바닥 재질 후")
return string.format("STAGE %d: 바꿈 %d, 되돌림 %d, 표에 없는 색 %d", STAGE, changed, restored, skipped)
