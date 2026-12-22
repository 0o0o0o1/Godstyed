# Town2 폐차 다시 놓기 · 가로등 · 트럭 도착 장면 · 깜빡임 (2026-12-22, 끝 — place 저장 버전 588, 게시는 사용자가)

## 1. 폐차: 추돌 더미 32곳
- 줄지어 놓여 있던 폐차 312대 → **287대** (더미 차 + 듬성듬성 남긴 차 약 70). 삼각형 239만 → 214만. 로터리·언덕길·고가·윗길까지 다 있음.
- 새 모델 = **찌그러진 차 16종** (Sedan·Hatch·Pickup·Van × Front·Rear·Side·Roof), `ServerStorage.Assets.Wrecks`. 만든 곳 `scripts/wreck_smash_build.py`, 떨어진 문·보닛·바퀴·범퍼·타이어 자국 `scripts/wreck_bits_build.py`. ID 는 `exports/texture_ids.json` `_models` 의 `Wreck_*`.
- 자리는 Blender 물리로 실제로 부딪히게 해서 얻음 (`scripts/town2_pileups/`):
  `clusters.py`(더미 자리표) → `run_all.sh`(물리, 시드 여러 개 중 가장 좋은 것) → `make_place.py`(→ `place.lua`) → 올려서 Studio 에서 실행.
- **Studio 에서 다시 놓는 순서**: 유리 되돌리기(`town2_merge_sets.lua` CarGlass stage 0) → `place.lua`(`_G.PL={stage="cars"}`) → `lamps.lua` → `after.lua`(박힌 차·깔린 길가 물건·뜬 조각 정리) → CarGlass 다시 합치기(scan → make → 목록 갱신 → stage 1) → 미리 받기 목록(3절).
- **되돌리기**: CarGlass stage 0 → `_G.PL={stage="remove"}` 로 `place.lua` (원래 차 = `ServerStorage.Town2_WrecksBefore`). 치운 길가 물건 12개 = `ServerStorage.Town2_FurnitureHit`.
- 찌그러진 차에는 유리가 없음 (깨져 나간 것). 차 이름 `P_<더미>_<번호>_<모델>`, 조각·자국은 `Town2_Props.WreckBits`.

## 2. 가로등
- `Town2_Props.StreetLamps2` 79개: 로터리 10, 언덕길 30, 고가, 주차장 길. 일부는 기울거나 쓰러짐. 지우기 `_G.LP={remove=true}` 로 `lamps.lua`.

## 3. 트럭 도착 장면 (`ReplicatedFirst.Town2Arrival`, 원본 `scripts/town2_arrival/`)
- 길: 큰길 서쪽(−780, −1139) → W1 추돌 더미 옆 빈 차로 → 로터리를 북쪽으로 돌아 (67, −1142) 정지. 19.4초, 카메라 4컷. SKIP 버튼 있음.
- 장면 동안 중요한 것부터 받음: 장면에 보이는 것 682개 → 스폰 둘레 667개 → 나머지 580개. 가림 화면은 최대 6초, 끝나고 스폰 둘레가 덜 왔으면 트럭 앞에서 최대 5초 더 기다림.
- **맵에 새 메시를 많이 넣었으면** `scripts/town2_preload_list.lua` 를 Edit 에서 다시 실행 (`ReplicatedStorage.Town2Preload`).
- 고칠 때: `Path.lua` 고침 → `python scripts/town2_arrival/make_install.py <임시.lua>` → Studio 에서 에셋 91624788322654 실행. 끄기 = 스크립트 속성 `Off`.
- 함정: 통신이 느리면 트럭 모델 조각이 덜 와서 앞머리·바퀴 없는 트럭이 나왔음 → 조각 수(속성 `TruckParts`)가 맞을 때까지 기다리게 고침. **ReplicatedFirst 에서 ReplicatedStorage 모델을 복제할 때는 늘 이렇게.**
- 레이드로 등록할 때: RaidConfig 에 `arrivalCinematic` 필요, `Workspace/RaidArrival` 폴더는 만들지 말 것 (장면이 두 번 겹침).
- 임시 스폰 `workspace.Town2_Spawn` = (46, 1.2, −1132), 원래 자리는 속성 `OldPosition`.

## 4. 겹침·깜빡임
- 찾는 법: `scripts/map_geo_dump.lua`(Studio) → `python scripts/map_geo_load.py` → `python scripts/map_zfight.py` → `python scripts/map_zfix_make.py` → `town2_zfix.lua` 실행. 되돌리기 `_G.ZF="undo"`.
- 불투명한 면끼리 같은 평면이던 곳 246면(파트 131개: 보도와 로터리 고리, 보도와 연석, 언덕길 벽 이음매 등)을 0.012~0.024 물림.
- 통째로 겹친 물건은 없음 (처음 본 119쌍은 각도가 다른 것). 바닥 얼룩끼리 겹친 것은 투명이라 안 깜빡임.
- 확인: 카메라를 0.03 만 옮긴 두 장을 겹쳐 비교, 14자리에서 깜빡이는 면 없음. 사무실·경찰서 등 건물 안은 두 자리만 봄 (사용자가 나중에 새로 만듦).

## 5. 폰 흉내 시험 (iPhone 7·13 화면 + 4G 지연·손실)
- 장면·HUD 잘림 없음, 받기 실패 0. 군 대피소는 PC 화면에서 정문 → 천막 → 헬기 → 동쪽 틈까지 캐릭터로 걸어 통과.
- 무게: 스폰 237만~257만 삼각형·드로우콜 1,800~2,100, 장면 중 최대 313만·2,270 (그림자 포함). 폰에는 무거운 편. **실제 폰 GPU 속도는 Studio 로 못 잼 → 게시 뒤 진짜 폰으로 볼 것.**
