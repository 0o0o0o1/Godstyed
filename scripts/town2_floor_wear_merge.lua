-- Town2 바닥 낡음 조각 합치기 (바닥 통일 4단계 다듬기 2, 2026-12-22)
-- 투명 MeshPart 5,160개(workspace.Town2_FloorWear) + 다듬기 4 보도 긴 얼룩 602개(Town2_FloorWear_8c) → 합친 메시 102개(workspace.Town2_FloorWear_Merged), Pieces 합 5,762.
-- 메시: scripts/floor_wear_merge.py (blender -b) → 모델 에셋 MODEL. 묶음 = 아틀라스 × SA 색 × 구역 3×3, 가운데 좌표·색은 아래 DATA.
-- 약 2~3분 (메시마다 CreateMeshPartAsync 1초 남짓). 실행: _G.FWM_STAGE = 1 (합친 것 놓기, 원래 조각은 ServerStorage.Town2_FloorWear_Original 으로 옮김) / 0 (되돌리기: 합친 것 지우고 원래 조각 되돌림)
-- SA 는 Instance.new 로 만들면 그림을 안 받으니 틀(ServerStorage.Town2_FloorWear_Quads)의 SA 를 복제해 색만 바꿈.
local MODEL = 89974445016453
local IS = game:GetService("InsertService")
local AS = game:GetService("AssetService")
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local STAGE = _G.FWM_STAGE or 1

local DATA = {
	FWM_tarc_b0_00 = { atlas = "tarc", c = { -425.796, 24.552, -1832.450 }, col = { 0.5212, 0.5151, 0.4997 }, n = 2 },
	FWM_tarc_b0_01 = { atlas = "tarc", c = { -420.755, 12.742, -1416.906 }, col = { 0.5161, 0.5056, 0.4971 }, n = 7 },
	FWM_tarc_b0_02 = { atlas = "tarc", c = { -539.187, 0.902, -1027.020 }, col = { 0.5189, 0.5093, 0.5015 }, n = 24 },
	FWM_tarc_b0_10 = { atlas = "tarc", c = { 64.674, 64.602, -1964.554 }, col = { 0.5241, 0.5168, 0.5156 }, n = 3 },
	FWM_tarc_b0_11 = { atlas = "tarc", c = { 8.894, 12.892, -1462.050 }, col = { 0.5233, 0.5151, 0.5064 }, n = 19 },
	FWM_tarc_b0_12 = { atlas = "tarc", c = { 9.912, 0.852, -1022.551 }, col = { 0.5248, 0.5162, 0.5044 }, n = 29 },
	FWM_tarc_b0_20 = { atlas = "tarc", c = { 596.030, 64.852, -1906.472 }, col = { 0.5195, 0.5108, 0.5042 }, n = 10 },
	FWM_tarc_b0_21 = { atlas = "tarc", c = { 607.176, 12.650, -1506.914 }, col = { 0.5214, 0.5111, 0.5061 }, n = 20 },
	FWM_tarc_b0_22 = { atlas = "tarc", c = { 608.909, 0.673, -1054.454 }, col = { 0.5236, 0.5156, 0.5026 }, n = 14 },
	FWM_tarc_b1_00 = { atlas = "tarc", c = { -464.885, 64.536, -1928.450 }, col = { 0.6030, 0.5934, 0.5700 }, n = 2 },
	FWM_tarc_b1_01 = { atlas = "tarc", c = { -412.221, 12.712, -1414.787 }, col = { 0.5823, 0.5746, 0.5641 }, n = 9 },
	FWM_tarc_b1_02 = { atlas = "tarc", c = { -584.408, 0.719, -998.445 }, col = { 0.5783, 0.5693, 0.5575 }, n = 26 },
	FWM_tarc_b1_10 = { atlas = "tarc", c = { 24.278, 64.844, -1940.097 }, col = { 0.5725, 0.5618, 0.5506 }, n = 13 },
	FWM_tarc_b1_11 = { atlas = "tarc", c = { 36.905, 12.852, -1469.690 }, col = { 0.5829, 0.5745, 0.5641 }, n = 35 },
	FWM_tarc_b1_12 = { atlas = "tarc", c = { -26.395, 0.665, -1014.373 }, col = { 0.5776, 0.5672, 0.5573 }, n = 28 },
	FWM_tarc_b1_20 = { atlas = "tarc", c = { 610.670, 64.657, -1903.188 }, col = { 0.5699, 0.5618, 0.5527 }, n = 15 },
	FWM_tarc_b1_21 = { atlas = "tarc", c = { 591.716, 12.678, -1489.649 }, col = { 0.5794, 0.5710, 0.5623 }, n = 25 },
	FWM_tarc_b1_22 = { atlas = "tarc", c = { 602.475, 0.852, -1023.970 }, col = { 0.5760, 0.5687, 0.5576 }, n = 20 },
	FWM_tarc_b2_00 = { atlas = "tarc", c = { -400.318, 64.552, -1875.837 }, col = { 0.6506, 0.6428, 0.6317 }, n = 4 },
	FWM_tarc_b2_01 = { atlas = "tarc", c = { -444.572, 12.652, -1427.586 }, col = { 0.6362, 0.6291, 0.6142 }, n = 5 },
	FWM_tarc_b2_02 = { atlas = "tarc", c = { -582.205, 0.708, -1037.454 }, col = { 0.6363, 0.6277, 0.6103 }, n = 33 },
	FWM_tarc_b2_10 = { atlas = "tarc", c = { -10.883, 64.602, -1932.089 }, col = { 0.6347, 0.6245, 0.6177 }, n = 11 },
	FWM_tarc_b2_11 = { atlas = "tarc", c = { 6.831, 12.852, -1481.850 }, col = { 0.6344, 0.6239, 0.6107 }, n = 33 },
	FWM_tarc_b2_12 = { atlas = "tarc", c = { 10.913, 0.851, -1021.976 }, col = { 0.6357, 0.6269, 0.6129 }, n = 25 },
	FWM_tarc_b2_20 = { atlas = "tarc", c = { 579.798, 64.681, -1967.315 }, col = { 0.6376, 0.6298, 0.6148 }, n = 17 },
	FWM_tarc_b2_21 = { atlas = "tarc", c = { 561.048, 12.654, -1511.820 }, col = { 0.6459, 0.6356, 0.6272 }, n = 19 },
	FWM_tarc_b2_22 = { atlas = "tarc", c = { 547.563, 0.648, -1009.917 }, col = { 0.6398, 0.6282, 0.6190 }, n = 20 },
	FWM_tarc_b3_01 = { atlas = "tarc", c = { -398.683, 12.664, -1407.860 }, col = { 0.7009, 0.6916, 0.6753 }, n = 19 },
	FWM_tarc_b3_02 = { atlas = "tarc", c = { -578.442, 0.762, -1065.769 }, col = { 0.7002, 0.6899, 0.6776 }, n = 30 },
	FWM_tarc_b3_10 = { atlas = "tarc", c = { 39.843, 64.602, -1908.874 }, col = { 0.6948, 0.6857, 0.6649 }, n = 13 },
	FWM_tarc_b3_11 = { atlas = "tarc", c = { 1.404, 12.684, -1416.562 }, col = { 0.6946, 0.6839, 0.6703 }, n = 43 },
	FWM_tarc_b3_12 = { atlas = "tarc", c = { -0.702, 0.653, -1027.111 }, col = { 0.6948, 0.6837, 0.6751 }, n = 35 },
	FWM_tarc_b3_20 = { atlas = "tarc", c = { 602.198, 64.867, -1960.526 }, col = { 0.6953, 0.6841, 0.6737 }, n = 21 },
	FWM_tarc_b3_21 = { atlas = "tarc", c = { 575.720, 12.589, -1410.428 }, col = { 0.6978, 0.6870, 0.6719 }, n = 22 },
	FWM_tarc_b3_22 = { atlas = "tarc", c = { 571.211, 0.833, -1024.796 }, col = { 0.6976, 0.6860, 0.6709 }, n = 31 },
	FWM_tarc_b4_00 = { atlas = "tarc", c = { -510.358, 64.654, -1929.432 }, col = { 0.7417, 0.7342, 0.7227 }, n = 2 },
	FWM_tarc_b4_01 = { atlas = "tarc", c = { -424.695, 12.652, -1403.481 }, col = { 0.7523, 0.7373, 0.7233 }, n = 8 },
	FWM_tarc_b4_02 = { atlas = "tarc", c = { -558.832, 0.852, -1014.947 }, col = { 0.7565, 0.7439, 0.7347 }, n = 33 },
	FWM_tarc_b4_10 = { atlas = "tarc", c = { 7.791, 64.852, -1924.998 }, col = { 0.7584, 0.7458, 0.7315 }, n = 17 },
	FWM_tarc_b4_11 = { atlas = "tarc", c = { 14.919, 12.852, -1467.347 }, col = { 0.7561, 0.7438, 0.7271 }, n = 46 },
	FWM_tarc_b4_12 = { atlas = "tarc", c = { 11.135, 0.681, -1012.657 }, col = { 0.7472, 0.7353, 0.7234 }, n = 39 },
	FWM_tarc_b4_20 = { atlas = "tarc", c = { 584.186, 64.653, -1905.948 }, col = { 0.7567, 0.7466, 0.7344 }, n = 29 },
	FWM_tarc_b4_21 = { atlas = "tarc", c = { 547.390, 12.649, -1436.199 }, col = { 0.7583, 0.7471, 0.7310 }, n = 52 },
	FWM_tarc_b4_22 = { atlas = "tarc", c = { 560.385, 0.876, -1007.379 }, col = { 0.7554, 0.7463, 0.7254 }, n = 22 },
	FWM_tarc_b5_01 = { atlas = "tarc", c = { -374.270, 0.677, -1424.274 }, col = { 0.8037, 0.7889, 0.7759 }, n = 6 },
	FWM_tarc_b5_02 = { atlas = "tarc", c = { -522.063, 0.635, -1033.821 }, col = { 0.8131, 0.8007, 0.7853 }, n = 23 },
	FWM_tarc_b5_10 = { atlas = "tarc", c = { 72.559, 64.602, -1955.069 }, col = { 0.8072, 0.7942, 0.7786 }, n = 17 },
	FWM_tarc_b5_11 = { atlas = "tarc", c = { 56.922, 12.852, -1471.549 }, col = { 0.8071, 0.7946, 0.7778 }, n = 27 },
	FWM_tarc_b5_12 = { atlas = "tarc", c = { -42.458, 0.841, -991.498 }, col = { 0.8054, 0.7946, 0.7771 }, n = 25 },
	FWM_tarc_b5_20 = { atlas = "tarc", c = { 633.183, 64.677, -1926.350 }, col = { 0.8120, 0.7985, 0.7874 }, n = 15 },
	FWM_tarc_b5_21 = { atlas = "tarc", c = { 553.847, 12.704, -1487.815 }, col = { 0.8111, 0.7982, 0.7759 }, n = 32 },
	FWM_tarc_b5_22 = { atlas = "tarc", c = { 606.680, 0.627, -1010.464 }, col = { 0.7990, 0.7857, 0.7797 }, n = 17 },
	FWM_tarc_b6_01 = { atlas = "tarc", c = { -374.152, 12.652, -1383.673 }, col = { 0.8718, 0.8551, 0.8414 }, n = 7 },
	FWM_tarc_b6_02 = { atlas = "tarc", c = { -402.290, 0.677, -988.571 }, col = { 0.8721, 0.8614, 0.8266 }, n = 7 },
	FWM_tarc_b6_10 = { atlas = "tarc", c = { 115.823, 104.652, -2080.000 }, col = { 0.8757, 0.8656, 0.8538 }, n = 5 },
	FWM_tarc_b6_11 = { atlas = "tarc", c = { 31.381, 12.652, -1418.486 }, col = { 0.8692, 0.8558, 0.8358 }, n = 17 },
	FWM_tarc_b6_12 = { atlas = "tarc", c = { -152.901, 0.699, -993.173 }, col = { 0.8774, 0.8627, 0.8509 }, n = 5 },
	FWM_tarc_b6_20 = { atlas = "tarc", c = { 605.976, 104.677, -2069.669 }, col = { 0.8819, 0.8718, 0.8500 }, n = 9 },
	FWM_tarc_b6_21 = { atlas = "tarc", c = { 550.722, 12.652, -1486.000 }, col = { 0.8705, 0.8593, 0.8364 }, n = 14 },
	FWM_tarc_b6_22 = { atlas = "tarc", c = { 564.473, 0.677, -1021.367 }, col = { 0.8735, 0.8619, 0.8364 }, n = 12 },
	FWM_tarc_b7_01 = { atlas = "tarc", c = { -383.283, 12.652, -1430.713 }, col = { 0.9299, 0.9231, 0.8778 }, n = 5 },
	FWM_tarc_b7_02 = { atlas = "tarc", c = { -482.281, 0.677, -1022.082 }, col = { 0.9183, 0.9029, 0.8818 }, n = 8 },
	FWM_tarc_b7_10 = { atlas = "tarc", c = { 151.839, 104.652, -2080.000 }, col = { 0.9125, 0.9022, 0.8711 }, n = 4 },
	FWM_tarc_b7_11 = { atlas = "tarc", c = { 4.918, 12.652, -1411.600 }, col = { 0.9220, 0.9072, 0.8895 }, n = 24 },
	FWM_tarc_b7_12 = { atlas = "tarc", c = { -42.476, 0.677, -979.302 }, col = { 0.9256, 0.9118, 0.8899 }, n = 12 },
	FWM_tarc_b7_20 = { atlas = "tarc", c = { 625.621, 104.677, -2080.000 }, col = { 0.9313, 0.9163, 0.9074 }, n = 5 },
	FWM_tarc_b7_21 = { atlas = "tarc", c = { 560.303, 12.652, -1413.396 }, col = { 0.9232, 0.9098, 0.8925 }, n = 16 },
	FWM_tarc_b7_22 = { atlas = "tarc", c = { 501.814, 0.677, -1008.077 }, col = { 0.9192, 0.9069, 0.8780 }, n = 4 },
	FWM_tarc_patch_01 = { atlas = "tarc", c = { -429.472, 0.714, -1316.836 }, col = { 1.0000, 0.9200, 0.8000 }, n = 2 },
	FWM_tarc_patch_02 = { atlas = "tarc", c = { -446.490, 0.695, -1046.298 }, col = { 1.0000, 0.9200, 0.8000 }, n = 25 },
	FWM_tarc_patch_10 = { atlas = "tarc", c = { 107.283, 104.664, -2087.152 }, col = { 1.0000, 0.9200, 0.8000 }, n = 2 },
	FWM_tarc_patch_11 = { atlas = "tarc", c = { 30.848, 12.664, -1400.435 }, col = { 1.0000, 0.9200, 0.8000 }, n = 25 },
	FWM_tarc_patch_12 = { atlas = "tarc", c = { 25.127, 0.714, -1015.827 }, col = { 1.0000, 0.9200, 0.8000 }, n = 47 },
	FWM_tarc_patch_20 = { atlas = "tarc", c = { 736.800, 104.689, -2037.398 }, col = { 1.0000, 0.9200, 0.8000 }, n = 8 },
	FWM_tarc_patch_21 = { atlas = "tarc", c = { 562.413, 12.664, -1430.662 }, col = { 1.0000, 0.9200, 0.8000 }, n = 17 },
	FWM_tarc_patch_22 = { atlas = "tarc", c = { 556.456, 0.689, -1065.139 }, col = { 1.0000, 0.9200, 0.8000 }, n = 17 },
	FWM_tarc_tar_01 = { atlas = "tarc", c = { -379.471, 12.676, -1403.230 }, col = { 1.0000, 0.8800, 0.7200 }, n = 21 },
	FWM_tarc_tar_02 = { atlas = "tarc", c = { -474.458, 0.696, -1053.066 }, col = { 1.0000, 0.8800, 0.7200 }, n = 65 },
	FWM_tarc_tar_10 = { atlas = "tarc", c = { 140.358, 104.676, -2079.879 }, col = { 1.0000, 0.8800, 0.7200 }, n = 20 },
	FWM_tarc_tar_11 = { atlas = "tarc", c = { 12.347, 12.676, -1397.749 }, col = { 1.0000, 0.8800, 0.7200 }, n = 71 },
	FWM_tarc_tar_12 = { atlas = "tarc", c = { 15.134, 0.721, -1021.370 }, col = { 1.0000, 0.8800, 0.7200 }, n = 108 },
	FWM_tarc_tar_20 = { atlas = "tarc", c = { 593.904, 104.709, -2029.057 }, col = { 1.0000, 0.8800, 0.7200 }, n = 39 },
	FWM_tarc_tar_21 = { atlas = "tarc", c = { 553.906, 12.676, -1412.217 }, col = { 1.0000, 0.8800, 0.7200 }, n = 72 },
	FWM_tarc_tar_22 = { atlas = "tarc", c = { 549.323, 0.703, -1012.539 }, col = { 1.0000, 0.8800, 0.7200 }, n = 82 },
	FWM_wearf_w_00 = { atlas = "wearf", c = { -434.506, 64.557, -1938.253 }, col = { 1.0000, 1.0000, 1.0000 }, n = 23 },
	FWM_wearf_w_01 = { atlas = "wearf", c = { -440.571, 13.018, -1466.229 }, col = { 1.0000, 1.0000, 1.0000 }, n = 115 },
	FWM_wearf_w_02 = { atlas = "wearf", c = { -583.625, 0.901, -1019.380 }, col = { 1.0000, 1.0000, 1.0000 }, n = 228 },
	FWM_wearf_w_10 = { atlas = "wearf", c = { 22.300, 64.855, -1937.822 }, col = { 1.0000, 1.0000, 1.0000 }, n = 113 },
	FWM_wearf_w_11 = { atlas = "wearf", c = { 10.252, 12.900, -1478.724 }, col = { 1.0000, 1.0000, 1.0000 }, n = 315 },
	FWM_wearf_w_12 = { atlas = "wearf", c = { 12.161, 0.921, -1015.113 }, col = { 1.0000, 1.0000, 1.0000 }, n = 314 },
	FWM_wearf_w_20 = { atlas = "wearf", c = { 602.606, 65.209, -1942.997 }, col = { 1.0000, 1.0000, 1.0000 }, n = 198 },
	FWM_wearf_w_21 = { atlas = "wearf", c = { 597.794, 12.883, -1481.462 }, col = { 1.0000, 1.0000, 1.0000 }, n = 227 },
	FWM_wearf_w_22 = { atlas = "wearf", c = { 603.630, 1.015, -1015.539 }, col = { 1.0000, 1.0000, 1.0000 }, n = 278 },
	FWM_wearg_w_00 = { atlas = "wearg", c = { -447.904, 75.702, -1971.412 }, col = { 1.0000, 1.0000, 1.0000 }, n = 45 },
	FWM_wearg_w_01 = { atlas = "wearg", c = { -427.365, 12.880, -1450.128 }, col = { 1.0000, 1.0000, 1.0000 }, n = 128 },
	FWM_wearg_w_02 = { atlas = "wearg", c = { -558.456, 0.871, -1024.738 }, col = { 1.0000, 1.0000, 1.0000 }, n = 199 },
	FWM_wearg_w_10 = { atlas = "wearg", c = { 18.945, 64.828, -1944.966 }, col = { 1.0000, 1.0000, 1.0000 }, n = 194 },
	FWM_wearg_w_11 = { atlas = "wearg", c = { 7.534, 12.863, -1482.352 }, col = { 1.0000, 1.0000, 1.0000 }, n = 397 },
	FWM_wearg_w_12 = { atlas = "wearg", c = { 5.943, 1.298, -1019.995 }, col = { 1.0000, 1.0000, 1.0000 }, n = 297 },
	FWM_wearg_w_20 = { atlas = "wearg", c = { 608.504, 64.885, -1938.845 }, col = { 1.0000, 1.0000, 1.0000 }, n = 275 },
	FWM_wearg_w_21 = { atlas = "wearg", c = { 594.680, 12.864, -1475.149 }, col = { 1.0000, 1.0000, 1.0000 }, n = 275 },
	FWM_wearg_w_22 = { atlas = "wearg", c = { 601.064, 1.005, -1015.454 }, col = { 1.0000, 1.0000, 1.0000 }, n = 274 },
}

CHS:SetWaypoint("Town2 바닥 조각 합치기 전")
local W = workspace:FindFirstChild("Town2_FloorWear")
local O = SS:FindFirstChild("Town2_FloorWear_Original")
local old = workspace:FindFirstChild("Town2_FloorWear_Merged")
if old then old:Destroy() end
if STAGE == 0 then
	if O and not W then O.Name = "Town2_FloorWear"; O.Parent = workspace end
	CHS:SetWaypoint("Town2 바닥 조각 합치기 되돌림")
	return "되돌림"
end

local Q = SS:FindFirstChild("Town2_FloorWear_Quads")
assert(Q, "틀 ServerStorage.Town2_FloorWear_Quads 없음 (town2_floor_wear.lua STAGE 1 을 먼저)")
local src = IS:LoadAsset(MODEL)
local F = Instance.new("Folder"); F.Name = "Town2_FloorWear_Merged"
F.Parent = workspace -- 하나씩 넣음 (한 번에 넣으면 오래 멈춤)
local n, miss, tris = 0, {}, 0
_G.FWM_PROGRESS = 0
for name, d in DATA do
	local s0 = src:FindFirstChild(name, true)
	local t = Q:FindFirstChild("FW_" .. d.atlas .. "_0")
	if not s0 or not t then table.insert(miss, name) continue end
	-- 받은 MeshPart 를 그대로 workspace 에 넣으면 충돌 Default(볼록 분해)를 600 스터드 메시로 계산하다 Studio 가 멈춤 (2026-12-22),
	-- CollisionFidelity 는 스크립트로 못 바꿈 → CreateMeshPartAsync 로 Box·Precise(멀리서 판이 줄어 깨지지 않게) 를 정해 새로 만듦.
	local p = AS:CreateMeshPartAsync(Content.fromUri(s0.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
	p.Name = name; p.Size = s0.Size
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = t.Transparency; p.Material = t.Material; p.Color = t.Color
	p.CFrame = CFrame.new(d.c[1], d.c[2], d.c[3])
	for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
	local sa = t:FindFirstChildOfClass("SurfaceAppearance"):Clone()
	sa.Color = Color3.new(d.col[1], d.col[2], d.col[3])
	sa.Parent = p
	p:SetAttribute("Pieces", d.n) -- 속성 이름에 한글 금지 (오류 글 한글이 잘려 MCP 가 시간 초과, 2026-12-22)
	p.Parent = F
	n += 1; tris += d.n * 2
	_G.FWM_PROGRESS = n
	if n % 10 == 0 then task.wait() end
end
src:Destroy()
if W and O then O:Destroy() end
if W then W.Name = "Town2_FloorWear_Original"; W.Parent = SS end
CHS:SetWaypoint("Town2 바닥 조각 합치기 후")
return ("합친 메시 %d개 (삼각형 %d), 빠진 것 %d %s"):format(n, tris, #miss, table.concat(miss, " "))
