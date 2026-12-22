# Town2 빈 땅 채우기 — 만드는 법과 구역 기록 (2026-12-23~)

## 만드는 법 (구역마다 같음)
1. 구역 파일 `scripts/zones/z_<이름>.py` 하나 = 모양·자리·충돌·재고 전부 (자리는 Studio 월드 좌표). 도구는 `zkit.py` (`Zone`: slab 깨진 콘크리트, rock 바위, tree 마른 나무, paving 깨진 바닥, rubble, candles, bouquet, sign, stock 재고 …).
2. `bash scripts/zones/build.sh <이름>` → Blender 로 짓고 겹침·깜빡임 검사 → 성공하면 모델 + 놓기 코드 업로드 (15초쯤). 미리보기: `z_<이름>.py -- prev a b` → `exports/zones/prev_*.png`.
3. Studio Edit: `_G.ZN = "place"` 하고 놓기 코드 실행 (다시 놓기도 같음), `"remove"` = 지우고 원래 물건·땅까지 되돌림 (추모 앞마당에서 놓기→지우기→놓기 시험함: 풀 칸 수·임시 기념비까지 전과 같음).
   `local m = game:GetService("InsertService"):LoadAsset(<번호>); return loadstring(m:FindFirstChildWhichIsA("StringValue", true).Value)()`
4. 확인: 무게 `measure.lua`(에셋 76441862539849, `_G.ZM = {"구역"}`, `_G.ZM_HIDE = "Town2_Z_…"`), 길 찾기(PathfindingService, Edit 에서 됨), 사진 모음판(에셋 101986398481133).
- 원래 있던 것 목록 `scan.lua`(에셋 133600619558968) → `scan_read.py` → `exports/zones/scan.json`; 땅 높이 `exports/zones/grid.json` (`grid_read.py`). 둘 다 다섯 구역 것이 이미 있음 (exports 는 저장소에 안 올라감 → 다른 PC 면 다시 돌림).
- 재질은 있던 그림만 씀 + 새 간판 한 장 `ZoneSign`(90513880171575, `signs.py`). 구역 하나 = 재질별 메시라 가벼움. 보관함 `ServerStorage.Town2_ZoneBackup` 은 지우지 말 것 (되돌리기용).
- 원칙: 삼각형 +15만·드로우콜 +60 아래.

## 처음 무게 (채우기 전, Edit, 삼각형 천 개/드로우콜)
memorial 892/824 · 2901/1480 · 2848/1430 | dept 818/670 · 2051/1393 · 2460/1473 | gas 2664/1671 · 1724/1056 · 2172/1248 | clock 2721/1450 · 3105/1562 · 2799/1713 | alley 1502/1049 · 2263/1210 · 2155/1298

## 1. 추모 앞마당 — 끝
- `Workspace.Town2_Z_Memorial`, 놓기 코드 90273875593739, 모델 71520455027516. 이야기: 촛불 추모식("WE REMEMBER") 도중 습격 → 의자가 넘어지고 짐이 남음.
- 큰길 x −80~−44 (절벽 계단 입구 x −62 로 곧장), 무대·제단 (20, −1813), 의자 7줄, 실종자 벽 4장 + 넘어진 1장 (x 84~89, z −1716~−1797), 떨어진 바위 (58~92, −1822~−1869), 꽃수레 (54, −1684), 화단·마른 나무 11, 서쪽 울타리 x −126. 임시 상자였던 기념비(0, −1611)를 부서진 진짜 기념비로 바꿈 (원래 것은 보관함).
- 무게: 자리마다 +13.3만/+60, +7.7만/+37, 셋째 자리는 벽이 뒤를 가려 오히려 −49만/−275. 길 찾기 8가지 모두 됨 (계단 꼭대기까지). 플레이로 걷기는 아직.
