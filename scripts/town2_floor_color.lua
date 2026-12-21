-- Town2 바닥 통일 1단계: 색 맞추기 (2026-12-21)
-- 대상: Workspace.Town2_Blockout 의 Asphalt·Pavement·Pebble·Grass·Concrete 파트 + 지형 재질 색 (Asphalt·Concrete·Pavement).
--   Neon·Metal·DiamondPlate·SmoothPlastic 과 다른 메시·건물은 건드리지 않음. 지형 Ground·Grass·LeafyGrass·Mud·Rock·Slate 는 그대로 (팔레트 기준).
-- 색은 "칠할 색" 이 아니라 재질 텍스처에 곱해지는 틴트. 바꾸기 전 캡처에서 바닥 종류별로 화면 색을 재서
--   차도가 공터보다 푸른 만큼(B/R 1.41 vs 1.07), 보도(1.18), 로터리 섬 풀(초록 과함)을 공터 톤 쪽으로 채널별로 나눠 정함.
--   콘크리트는 건물 텍스처 평균(창고 conc 888377 · 사무실 외벽 8a857b)에 맞춤.
-- _G.FC_STAGE = 0 (되돌리기) / 1 (바꾸기). 원래 색은 파트마다 속성 Floor_OrigColor 에 남김 (place 를 저장하면 같이 남음).
local STAGE = _G.FC_STAGE or 1
local CHS = game:GetService("ChangeHistoryService")
local T = workspace.Terrain
local B = workspace.Town2_Blockout
local M = Enum.Material
local H = Color3.fromHex

-- 재질 | 원래 색 → 새 색
local MAP = {
	Asphalt = { ["3e3e40"] = "4a4238" }, -- 차도·고가 윗판: 푸른기 빼고 따뜻한 회색
	Pavement = { ["eee8dc"] = "e2cebe" }, -- 보도(Town2_Sidewalk 변형 틴트): 조금 어둡게, 푸른기 빼기
	Pebble = { ["806448"] = "74685a" }, -- 건물 잔해 띠: 지형 Ground 706658 쪽
	Grass = { ["62804c"] = "5c5e38" }, -- 로터리 섬: 지형 풀 톤
	Concrete = {
		["96938c"] = "948e83", ["a09d96"] = "948e83", ["b2afa6"] = "948e83", -- 고가 거더·교각·방호벽
		["bebcb4"] = "948e83", ["8c867c"] = "948e83", ["969086"] = "948e83", -- 연석·램프 밑·고가 잔해
		["625d55"] = "6f695f", -- 옹벽 (어두운 쪽)
	},
}
local TERRAIN = { -- 재질 = {원래, 새}
	Asphalt = { "3c3c3e", "463f35" },
	Concrete = { "807e7a", "8a8478" },
	Pavement = { "8a867e", "8a8272" },
}

local changed, restored, skipped = 0, 0, 0
CHS:SetWaypoint("Town2 바닥 색 전")
if STAGE == 1 then
	for _, p in B:GetDescendants() do
		if p:IsA("BasePart") then
			local m = MAP[p.Material.Name]
			if m then
				local orig = p:GetAttribute("Floor_OrigColor") or p.Color
				local new = m[orig:ToHex()]
				if new then
					p:SetAttribute("Floor_OrigColor", orig)
					p.Color = H(new)
					changed += 1
				else
					skipped += 1
				end
			end
		end
	end
	for name, c in TERRAIN do T:SetMaterialColor(M[name], H(c[2])) end
elseif STAGE == 0 then
	for _, p in B:GetDescendants() do
		if p:IsA("BasePart") then
			local orig = p:GetAttribute("Floor_OrigColor")
			if orig then
				p.Color = orig
				p:SetAttribute("Floor_OrigColor", nil)
				restored += 1
			end
		end
	end
	for name, c in TERRAIN do T:SetMaterialColor(M[name], H(c[1])) end
end
CHS:SetWaypoint("Town2 바닥 색 후")
return string.format("STAGE %d: 바꿈 %d, 되돌림 %d, 표에 없는 색 %d", STAGE, changed, restored, skipped)
