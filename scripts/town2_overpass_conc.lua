-- 고가도로 콘크리트를 새 재질 하나로 (2026-12-22). 멀쩡한 고가(Town2_Blockout.고가도로) + 무너진 고가(Town2_OverpassWest) + 끊어진 경사로(Town2_OverpassRamps).
--   텍스처 = scripts/overpass_textures.py (base) → MaterialVariant Town2_Overpass_Conc (26 스터드, Organic — 14 는 멀리서 얼룩이 잘게 되풀이돼 보임)
-- 2차 (사용자 "모두 바꿔줘"): 바깥 도로·구조물 콘크리트 전부 — 연석·옹벽·언덕길·램프·계단·길막이. 건물·주차 빌딩·천문대는 빼고, 금·줄눈도 뺌.
--   2차는 파트마다 원래 밝기 차이를 살려 새 색을 계산 (밝은 연석은 더 눌러 차분하게). 붙어 있던 물때 그림(Texture)은 그대로 위에 남음.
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
-- 2차 묶음
local CIVIL = { "Town2_Blockout", "Town2_RetainingWalls", "Town2_HillRoad", "Town2_EastRamp", "Town2_CliffStairs", "Town2_GrandStairs", "Town2_RoadBlocks",
	"Town2_RoadCorners", "Town2_RampEntry", "Town2_SouthBlock", "Town2_ParkingRoad", "Town2_RoadEnds", "Town2_HillCurve", "Town2_L1East", "Town2_HillJoin", "Town2_HillTop" }
local BASE = { 151, 147, 138 } -- 새 바탕 그림 평균색
local function tintOf(c, fromOld) -- c = 원래 색. fromOld = 옛 얼룩 재질(그림 평균 146,140,129)이 곱해져 있던 파트
	local v = { c.R * 255, c.G * 255, c.B * 255 }
	if fromOld then v = { v[1] * 146 / 255, v[2] * 140 / 255, v[3] * 129 / 255 } end
	local lum = (v[1] + v[2] + v[3]) / 3
	local f = fromOld and 0.95 or math.clamp(0.95 - (lum - 105) / 83 * 0.25, 0.68, 0.95)
	local warm = fromOld and { 1, 1, 1 } or { 1, 0.965, 0.91 }
	local t = {}
	for i = 1, 3 do t[i] = v[i] * f * warm[i] / BASE[i] end
	local top = math.max(t[1], t[2], t[3])
	local k = top > 0.93 and 0.93 / top or 1
	return Color3.new(t[1] * k, t[2] * k, t[3] * k)
end
local first = {}
local list = {}
for _, root in ROOTS do
	for _, p in root:GetDescendants() do table.insert(list, p) end
end
for _, p in workspace.Town2_Blockout["길"]:GetDescendants() do -- 기둥 받침이 올라앉은 길 가운데 분리대 3개
	if p.Name == "분리대" then table.insert(list, p) end
end
for _, p in list do first[p] = true end
for _, nm in CIVIL do
	local root = workspace:FindFirstChild(nm)
	for _, p in root and root:GetDescendants() or {} do
		if p:IsA("BasePart") and not first[p] and p.Transparency < 0.9 and not p:FindFirstChildOfClass("SurfaceAppearance")
			and not string.find(p.Name, "줄눈", 1, true) and not string.find(p.Name, " 금", 1, true)
			and (p:GetAttribute("OvConc_Mat") or p.MaterialVariant == "" or p.MaterialVariant == "Town2_Floor_Conc") then
			table.insert(list, p)
		end
	end
end
for _, p in workspace.Town2_Props:GetDescendants() do -- 연석·길 깨진 부스러기 (작은 조각)
	if p:IsA("MeshPart") and p.Material == Enum.Material.Concrete and (string.match(p.Name, "_Crumb_") or string.match(p.Name, "_Chip_") or string.match(p.Name, "_Gap_") or string.match(p.Name, "_Tilt_")) and not p:FindFirstChildOfClass("SurfaceAppearance") and p.TextureID == "" then
		table.insert(list, p)
	end
end
do
	for i, p in list do
		if i % 1500 == 0 then task.wait() end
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
				if not first[p] then p.Color = tintOf(p:GetAttribute("OvConc_Color"), p:GetAttribute("OvConc_Var") == "Town2_Floor_Conc") end
				if string.find(p.Name, "옹벽24_", 1, true) then p.Color = H("88837a") end -- 판 뒤 몸통 = 줄눈으로 보이는 곳이라 어둡게
				for _, t in first[p] and TINT or {} do
					if string.find(p.Name, t[1], 1, true) then p.Color = H(t[2]) break end
				end
				n += 1
			end
		end
	end
end
CHS:SetWaypoint("Overpass concrete after")
return ("바꾼 파트 %d, 되돌린 파트 %d"):format(n, back)
