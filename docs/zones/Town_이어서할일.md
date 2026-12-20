# 마을(야외) — 이어서 할 일 (인수인계)

> **지금 상태 (2026-12-21)**: **⑦-24 물류 창고 이끼·덩굴(⑤)까지 끝**. 그 앞: **⑦-21 동쪽 램프 입구, ⑦-22 언덕길 ↔ L1 서끝 굽이 펴기 끝** (`town2_ramp_entry.lua`·`town2_hill_curve.lua`), 그 전 ⑦-20 도로 손보기 ①~④ 모두 끝. **place 저장 전 (사용자가 저장)**: `Workspace.Town2_L1East` · `Town2_RoadBlocks` · `Town2_RampEntry` 가 없으면 에셋 123494315607462 (`_G.LE_STAGE=1`) → 114498752222129 (`_G.RB_STAGE=1`) → 115849198904349 (`_G.RN_STAGE=1`) → 129332798002939 (`_G.HC_STAGE=1`, `Workspace.Town2_HillCurve`) → 94243052307562 (`_G.HT_STAGE=1`, `Workspace.Town2_HillTop`) → 128651843173067 (`_G.RG_STAGE=1`, `ServerStorage.Town2_RoadGrassStash`) → 71762226237052 (`_G.HL_STAGE=1`, `Workspace.Town2_HillLines`) → 117677616521652 (`_G.WH_STAGE=1`) → 83278247665564 (메시 배치, `Workspace.Town2_Warehouse`) → 108891945100749 (이끼·덩굴, `.Ivy`) 순서로 다시 세운다.
> **다음 (새 세션)**: **물류 창고 ⑦-24 — ⑤ 이끼·덩굴 끝 (2026-12-21) → 폐차·소품부터**. 그다음 건물 2채 (빌라 2동+놀이터 · 무선 철탑, 아래 "남은 일" 2). 새 건물 텍스처 규칙 = blender-to-roblox `pbr_pipeline.md` 5.6.
> 공통 규칙·검사 도구(식생 규칙, `overlap_check`, 자리 예약 장부 `place_ledger`)는 **0-3 절**, 새 건물 이끼·덩굴 통일 규칙은 **0-6 절**.
> **끝난 절은 `Town_기록.md` 로 옮김** (같은 제목·번호 그대로: 0-17, 0-13, 0-12, 0-16, 0-15, 0-14, 0-11, 0-9, 0-8, 0-7, 0-5, 0-4, 0-2, 0. 진행 중: 병원 앞 구급차, 0. (제거됨, 기록) 컨테이너). 스크립트 주석의 "Town_이어서할일.md 0-xx" 가 여기 없으면 기록 문서에서 찾는다.
> 끝난 절은 앞으로도 기록 문서로 옮긴다.

> **기록으로 옮김 (2026-12-19)**: 0-19 의 ①~⑦-18b 전부와 ⑦-19 메시·텍스처·도로 내력, 0-20, 0-18 (카메라·버스 차고지), 0-10, 0-6 병원 내력, 1~4장.
> `Town_기록.md` 는 크니 통째로 읽지 말고 `grep -n '⑦-11' docs/zones/Town_기록.md` 처럼 찾아 그 줄만 읽는다.

## 남은 일 (2026-12-19 정리)
1. (끝) ⑦-19 주차 빌딩.
2. **남은 건물 3채** (새 세션에서 한 채씩). 지금은 `Workspace.Town2_Blockout.건물` 의 상자. 자리 원본은 `scripts/town2_layout.py` `bld(...)`.

| 건물 | 단 | 중심 (x, z) | 크기 (x × z × 높이) | 메모 |
|---|---|---|---|---|
| 물류 창고 | L1 (땅 24.5) | −603, −1819 | 160 × 86 × 38 | **이끼·덩굴 끝, 다음 폐차·소품 → ⑦-24** (`town2_layout.py` 자리는 옛것) |
| 빌라 2동 + 놀이터 | L2 (땅 104.5) | −170, −2000 | 220 × 60 × 30 | 동쪽은 전망대 (폭 80) 와 안 겹치게 |
| 무선 중계 철탑 | L2 (땅 104.5) | 520, −1990 | 120 × 50 × 60 | |

   순서: 사용자에게 고르게 함 → 상자 모형 (나중에 충돌) → 모양 확인 → Blender → 텍스처 (반복 티 규칙 `pbr_pipeline.md` 5.6) → 배치.
   본보기: `parking_layout.py`·`parking_build.py`·`parking_textures.py`·`parking_place.py`.
3. **건물을 다 지은 뒤**: 콘크리트·미장 더미 (⑦-9 보류분), ⑦ 구조물 붕괴 → 분위기 (누런 먼지 낮) — 아래 ⑦ 기획 줄.
4. **사용자가 할 일**: place 저장 (마을 82342558870429, 상가), 카메라 천장 문제의 **Controllers 패키지 게시** (0-18, 기록 문서) — 이미 했으면 이 줄을 지울 것.

**녹 파트 규칙**: 마을 place 는 CorrodedMetal 을 `Town_RustDark` 로 덮어씀. 새 녹 파트는 Color 의 가장 밝은 채널을 252 로 올리고 원래 색을 속성 `OrigColor` 에 둔다.
다른 place 로 옮길 땐 `OrigColor` 로 되돌림 (자세히: 기록 문서 "녹 덮어쓰기").

## 0-19. 새 마을 맵 Town2 — 3단 언덕 도시 (2026-12-09, **블록아웃 + 고가 3개 + 결정 반영 — place 저장(버전 219). ④ 지형 지음(2026-12-10) — place 저장(버전 221). ⑤ 건물 복제(2026-12-10) — place 저장(버전 222). 다음: 잔해·폐차 (도로·보도는 맨 마지막)**)

### 큰 틀 (안 바뀌는 수치)
- 큰 틀: 영역 x −900..900, z −780..−2180 (기존과 402 띄움).
  - L0 시내 y 0.5 (z −780..−1468) → 옹벽 24 (−1468..−1500) → L1 테라스 y 24.5 (−1500..−1880) → 절벽 80 (−1880..−1940) → L2 언덕 위 y 104.5 (−1940..−2180). 동·서·북 바깥은 지형 산으로 막음(배경).
  - x 0 축 비움: 남쪽 입구 검문소 → 로터리 (0, −1160, 반지름 104) → 중앙 대계단 → 테라스 광장(오벨리스크) → 절벽 지그재그 계단 → 전망대 (0, −1925). 축 x −44..44 에 높은 건물 금지.
  - 길: 큰길 동서 z −1160 (차도 56 + 보도 20), 대로 x 0 (48+20), 서·동 길 x ±440, 옹벽 밑 북쪽 길 z −1436, L1 앞길 z −1536, L2 길 z −2080 (32+16). **보도와 건물 사이 잔해 띠 20**.
  - 고가도로 x 800..880: 남쪽 끝(z −790..−880) 끊김(기존 맵 쪽), 높이 40.5 로 z −1160 까지 → 8% 로 올라 z −1960 에서 L2 (104.5). 큰길로 내려오는 램프 반쯤 무너짐.
  - 오르내림: 중앙 대계단, 동쪽 도로 램프(북쪽 길 x 472→800), 서쪽 PG 비탈, 절벽 계단, 서쪽 언덕길(27%), 고가.
  - **묶음째 옮기는 것**: PG + 버스 차고지 + 철골 + 급수탑 = 기존 좌표 + (dx −864, dz −1210) (비탈 24 단차 그대로). 묘지 + 성당 + 추모 쉼터는 L2 (−420, −2050). 병원 본관은 옹벽·마당 없이 HospitalMain 만 L1.
    - ⚠ 마을 place = **82342558870429** (133122559439695 는 실내 로비, Town2·Wrecks 없음).

### ⑦ 남은 기획 (구조물 붕괴 · 분위기)
  - 더 넣을 것(사용자 고름, 전부): **자연이 덮음**(도로 틈 어린 나무·풀 무더기, 낙엽 더미, 고인 물웅덩이, 쓰러진 나무·가지) · **생존자 흔적**(모래주머니·드럼통·철조망 바리케이드, 판자로 막은 창, 꺼진 모닥불, 경고 낙서, 버려진 가방·쇼핑카트·유모차) · **구조물 붕괴**(기운·끊어진 전신주와 늘어진 전선, 떨어진 간판, 무너진 담장, 쓰러진 가로등·신호등)
    · **공기·분위기**.
  - 분위기: **Town2 구역에만** (사용자: "마을 맵에서만, 다른 건 건들면 안 돼") → 마을 place 의 클라이언트 스크립트(코드 패키지 밖)가 플레이어 위치로 Town2 범위(x −900..900, z −2180..−780 + 산)에 들어오면 Atmosphere·ColorCorrection 등을 바꾸고 나가면 원래 값으로.
    공용 패키지·다른 place·기존 마을 구역 조명은 건드리지 않음. 톤 = **누런 먼지 낮** (바랜 황갈 먼지 안개, 뿌연 해, 먼 산 흐림) + 먼지 입자·날리는 종이.
  - 다음에 물을 것(⑦ 시작할 때 하나씩): 손상 키트 첫 묶음 범위(도로부터?), 시설물은 기존 맵 것 재사용 vs 새로, 분위기 시험 값(안개 거리·색) 비교 캡처.
  - **2026-12-13 사용자 결정**: 콘크리트·미장 더미는 **모든 건물(기획 5채 포함)을 다 지은 뒤 다시** 함 → 지금은 보류.

### 폐차 키트 ( 만든 내력은 기록 문서 0-19 ⑥-2)
- 모델 이름 = `ServerStorage.Assets.Wrecks` 의 `Wreck_<Sedan|Hatch|Pickup|Van>_<Rust|Crash>_<색>`, `Wreck_<종>_Burnt_V`. `parking_layout.py` `CARS` 의 sedan·hatch·pickup·van 과 짝.
- 경찰차는 일부러 `Assets.PoliceCars` 에 따로 둠 (무작위 배치에 섞이지 않게). 배치 스크립트 본보기: `scripts/town2_police_cars.lua`·`scripts/town2_overpass_wrecks.lua`.
    - 세단 삼각형: Rust 7.4k · Crash 7.6k · Burnt 6.7k. 크기 26.8×7.7×12.9 (거울 포함 폭 12.9 → 고가 12 폭 자리는 거울이 0.45 넘침, 배치 때 확인).
    - Studio: `ServerStorage.Assets.Wrecks` 에 원본 3 + **`scripts/town2_wrecks_setup.lua`** (execute_luau 에 그대로) 로 만든 변형 7: Wreck_Sedan_Rust_White/Red/Blue, Crash_White/Red/Blue,
      Burnt_V (재질·색, Body SA, 충돌 상자 2 `_Collider`·`_Collider2`, 피벗 바닥 가운데, 속성 WreckType/State/Paint). **앞 = 모델 −X.** 새 차종은 TEX 표에 ID 만 더하면 됨.
      - PAINTS Hatch: Green·Yellow·White. 삼각형 Rust 7.2k · Crash 7.4k · Burnt 6.5k, 크기 23.4×7.7×12.6. 겹침: 타이어·바퀴 ↔ 몸통·범퍼 0, coplanar SAME 4/2/0.
    - PAINTS Pickup: Blue·Gray·Red. 삼각형 Rust 7.7k · Crash 7.9k · Burnt 7.1k, 크기 27.8×9.1×13.4. 겹침: 타이어·바퀴 ↔ 몸통 0 (세 상태), coplanar SAME 4/3/0, HIDDEN 0. 텍스처 10장 `exports/textures/wreck/WreckPickup*.png`,
      FBX `exports/wreck/Wreck_Pickup_<상태>.fbx` 있음 (이 PC).
    - PAINTS Van: White·Beige·Sky. 삼각형 Rust 8.2k · Crash 8.5k · Burnt 7.5k, 크기 28.0×10.3×13.2. 겹침: 타이어·바퀴 ↔ 몸통·Trim 0 (세 상태), coplanar SAME 3/3/1, HIDDEN 0.
    - Studio (마을 82342558870429): `town2_wrecks_setup.lua` TEX·MODELS 에 Van → 변형 **28** (세단·해치백·픽업·승합 7씩, 승합 Rust/Crash_White·Beige·Sky, Burnt_V), 실패 0, 앞 = −X, 텍스처 10장 EditableImage 로 다 열림.
      **승합 충돌 상자 3** (기본 객실 상자는 길이 42% 라 모자람): 아래 몸통 z 1.9~5.8 전체 길이 · 객실 x −13.3~4.8 z 5.8~10.3 · 앞유리 밑 x 4.8~7.4 z 5.8~8.0 (높이 기준 Body 가운데 = Blender z 6.155). `box()` 는 높이 기준 zc 를 인자로 받게 바꿈 (픽업 5.775). place 저장 안 함.
  - **40대 배치 끝 (2026-12-11)**: **`scripts/town2_wrecks_place.lua`** (execute_luau 에 그대로, 시드 20261211 — 다시 돌려도 같음). 마을 place 82342558870429 `Workspace.Town2_Props.Wrecks` 에 40대 (이름 `<번호>_<변형>`, 속성 Slot). 시험 3대는 이 배치로 대체됨.
    - 각도 넓힘: 원래 길 자리 ±18° + 넷 중 하나 30~65°, 고가 ±5°, 주차 ±7°. 변형 풀 = 종마다 녹 12·찌 6·불 2 → 녹 48·찌 24·불 8, 4종 20씩.

### ⑦-24 물류 창고 (상자 모형·메시·텍스처·배치·이끼·덩굴 끝 2026-12-21, 다음 = 폐차·소품)
- 사용자 결정: 떨어진 서쪽 고가가 **동쪽 끝을 덮쳐** 벽·지붕이 찢김 (기존 고가 잔해는 그대로) · 안은 **높은 선반 + 2층 통로** · 겉은 **골판 철판 + 박공지붕** (아래 콘크리트 벽, 채광창, 하역문 여러 개).
- 수치 한 곳 `scripts/warehouse_layout.py` (→ `exports/town2_warehouse.lua`, 블록 400), 틀 `scripts/town2_warehouse.lua`. 에셋 **117677616521652** (`_G.WH_STAGE` 0 되돌리기 / 1 세우기 / 2 검사). 출력 `Workspace.Town2_Warehouse.Collision`.
- 자리: 본 창고 x −682..−564, z −1776..−1862, 바닥 28.5 (하역장 높이 4), 처마 52.5, 용마루 62.5 (z −1819). **서쪽은 −682 가 한계** (언덕길 흙이 x −688 에서 이미 30~45 높이). 동쪽 달개 x −564..−522, z −1793..−1862.
- 깔린 동쪽: 교각 C (z −1783) ↔ 절벽 쪽 외팔 칸 (z −1857) 사이 빠져 있던 고가 칸을 **새 조각 F3** 로 만듦 (상판 폭 40, 19.1° 기울어 서쪽 끝이 2층 통로 높이 39.5 로 벽을 뚫음 → 밟고 올라 북쪽 통로로). 기존 `Town2_OverpassWest` 는 안 건드림.
- 안: 서쪽 2층 사무실 (x −681..−660, z −1861..−1826) + 데크, 계단 2 (서·동), 북쪽 통로, 가운데 다리 (x −592 에서 끊김), 선반 A·B·C (서쪽 x −648·−602·−583, z −1844..−1806), 가운데 싸움터 38×38 + 남쪽 하역 띠 폭 20.
- 문: 하역문 4 (x −632.8 열림 · −613.2 닫힘 · −593.5 반 열림 · −573.8 트레일러), 지게차 경사로 문 x −656..−645.5, 사람 문 x −675..−669, 북문 x −636..−630, 동쪽 찢긴 구멍 z −1821..−1805.
- 검사: 바깥 겹침 0, 솟은 지형 0, 길찾기 14/14 (구간마다 그 시설을 지나는지 포함, **사람 크기** 반지름 1.5·키 5 — 보통 몬스터 약 4×6 기준). 골목 폭 11~12·통로 밑 높이 약 10·하역문 10×11 이라 큰 보스 (AshenColossus 9.9×13.6 등) 는 문·통로 밑을 못 지남, 쓰려면 가운데 싸움터에 바로 세울 것. Town2 에 어떤 몬스터가 나올지는 아직 안 정함.
- **② 메시 끝**: `scripts/warehouse_build.py` (실행법은 파일 첫머리, `-- check export prev <폴더>` 전부 약 20초). 메시 81 · 삼각형 11.7만 (가장 큰 것 9천), `exports/Warehouse.fbx` · `Warehouse_centers.json` (저장소에 안 올라감 → 다른 PC 는 `-- export` 로 다시 만듦). 원점 (−603, 24.5, −1819), 회전 없음.
  - 시작할 때 상자 400줄이 `exports/town2_warehouse.lua` (Studio 충돌) 와 같은지 대조하고 다르면 멈춤. 없으면 먼저 `python scripts/warehouse_layout.py`. 선반 짐은 전역 random 이라 `Y.build()` 를 두 번 부르면 달라짐 → `ROWS` 만 쓸 것.
  - 검사: 남은 겹침 23쌍 = 떨어진 상판 깨진 면에 박힌 철근 22 (일부러) + 바닥·벽에 얹힌 찢긴 곳 잔해 더미 1. 같은 면 1곳 (남쪽 벽 물끊기, 넓이 0.07) 은 코드 수치로는 틈 0.12 라 검사 반올림 탓으로 봄 — 배치 뒤 깜빡이면 x −658, y 35 를 볼 것.
    밟는 면 1,830점 중 27곳만 0.3 넘게 다름: 바닥에 떨어진 골판·잔해 위 4, 달개 바닥 23 (기운 고가 조각·잔해·골판이 덮은 자리). 계단·통로·상판·비탈·선반은 0.
  - 선반 판은 빠짐없이 채움 (충돌이 통판이라 빼면 투명한 바닥을 밟게 됨). 지붕의 빠진 채광판·골판 구멍은 충돌이 막음 (보통 못 올라가는 자리).
  - 충돌 없는 장식: 물받이·선홈통, 매달린 등·가새, 계단 손잡이, 사람 문·북문·사무실 문짝, 바닥 상자·판자·골판.
  - 미리보기로 모양 확인함 (Workbench 색, 텍스처 없음). 미리보기 한 장을 사용자에게 보냄 (2026-12-21, 의견 아직 없음).
- **③ 텍스처 끝 (2026-12-21)**: `scripts/warehouse_textures.py` → `exports/textures/warehouse` 65장 (1024²), 그룹 업로드·전부 Approved, Studio 에서 65장 다 열림. ID = `texture_ids.json` **"Warehouse"**.
  - **어느 재질이 어느 그림을 쓰는지 = `scripts/warehouse_mats.py`** (④ 배치 스크립트가 이 표를 읽어 만들 것): `SA` (Color·Normal·Roughness·Metalness 열쇠 + `SurfaceAppearance.Color` 톤), `ALPHA` (sky·glass·paint·wear* → AlphaMode Transparency + MeshPart.Transparency .02, 그림자 끔), `PLAIN` (road = Asphalt 62,62,64 로 기존 고가와 같게 · dark·rubber·lamp = 텍스처 없이 색만).
    나눠 쓰는 것: 칠한 쇠 = `chip` (넓은 판 door·truck·trucki 는 `chipb`), sheetb ← sheet, roofb ← roof, roofr ← sheetr, rubble·step ← conc, rebar ← steel, trim ← metal 의 Normal·Roughness (알고 둔 것: roofr·sky·board·num 은 빌린 요철이 제 그림과 자리가 안 맞음, 배치 뒤 가까이서 거슬리면 roofr 만 `_p("roofr", 1, …)` 로 제 것을 만들어 올림). wearf·wearg·wearw = "Parking" ID 그대로. 주차 빌딩 `hazard` 는 때 띠가 4 마다 되풀이돼 안 씀.
  - 반복 점수 (`tile_tools.py ... --u sheet,sheetb,sheetr,roof,roofb,roofr,sky --skip sign,num,hazard,paint`) 모두 2.0 이하 (가장 높은 것 floor 1.84), 유리·채광판은 비침(알파)도 0.8~1.5.
  - 입힌 미리보기: `scripts/warehouse_texprev.py` (EEVEE, 장면 하나 30초~1분, `VIEW=` 로 골라 찍기) → `exports/Warehouse_textured_preview.png` (이 PC 에만). 간판 글자 NORTHGATE LOGISTICS (영어), 글자·번호 안 뒤집힘 확인.
  - 색을 고치면: 그 이름만 다시 만들고 → 올리고 → 결과 GET 뒤 `python scripts/record_uploads.py Warehouse` 가 대화 기록에서 ID 를 뽑아 적음 (손으로 안 옮김).
- **칠한 재질·UV 기준** (메시 이름 = `Warehouse<묶음>_<재질>`, 묶음 FrameW/E·SkinN/S/E/W·RoofN/S·Steel·Inside·Detail·Rack·Load·Truck·Ruin·Wear):
  - 골판 벽 `sheet` (바랜 청회색) · `sheetb` (더 바랜 교체 장) · `sheetr` (녹 심함), 지붕 `roof`·`roofb`·`roofr` (같은 식, 적갈색), 채광판 `sky` (반투명).
    UV: u = 12 스터드 한 타일 (장마다 엇갈림·뒤집힘), v = 벽은 (높이 − 34.5) / 18 → 밑 0·처마 1 (동·서 벽은 / 28), 지붕은 용마루 0 → 처마 1. 그래서 **세로로 이어지는 녹물·밑단 녹을 타일에 그려도 됨** (가로로만 반복). 골은 메시에 있으니 그리지 말 것.
  - 타일 크기 (스터드, `UVSC`): floor·road 16, core·lino 12, conc·rubble 9, deck·step·truck·trucki 8, rebar 7, steel·metal·trim·door 6, 나머지 4 (rack 파랑, shelf 주황, rail 노랑, board·wood·box·wrap·drum·fork·dark·rubber·hazard·lamp·glass).
  - `sign` = 큰 간판 한 장 (17 × 4.4, UV 0..1) · `num` = 하역문 번호 1~4 (가로 4등분) · `paint` = 바닥 노란 선.
  - 낡음 조각 `wearf`·`wearg`·`wearw` 는 주차 빌딩과 같은 4×4 칸 → **주차 빌딩 아틀라스 그대로 재사용 가능**.
- **④ 배치 끝 (2026-12-21)**: 그룹 모델 **Warehouse 98249902429006** (`_models`), 배치 코드 **WarehousePlace 83278247665564** (`_luau`). 틀 `scripts/warehouse_place.lua`, 채우는 것 `scripts/warehouse_place.py` (재질 표·ID 가 빠지면 멈춤) → `exports/warehouse_place.lua`.
  - 출력 `Workspace.Town2_Warehouse.Mesh` 81/81 (SurfaceAppearance 75 · 색만 6), 원본 `ServerStorage.Assets.Warehouse`. `Collision` 400 은 투명 + `Hidden` (`WH_STAGE=1` 을 다시 하면 배치 코드도 다시). 메시 전체 범위가 충돌 상자와 0.5 안으로 같음. 다른 곳에 남은 창고 블록아웃 없음.
  - 화면 확인: 텍스처 74장 (주차 빌딩 낡음 조각 9 포함) 다 열림, 채광판·유리·바닥 선·낡음 조각 알파 정상, x −658, y 35 깜빡임 안 보임 (정지 화면 두 거리), 빌린 요철 (roofr·sky·num 은 가까이서, board 는 안쪽 전경으로만 봄) 거슬리지 않음 → 새로 안 만듦. 하역문·사람 문의 누런색은 원래 정한 칠 색 (146,122,74).
  - 텍스처 열림 검사는 `PreloadAsync` 에 ID 글자를 바로 넣으면 **모두 Failure 로 나옴** → `ImageLabel` 을 만들어 `Image` 에 넣고 검사. 화면 확인 카메라는 `Focus` 도 같이 지정할 것 (CFrame 만 바꾸면 반대쪽을 본 적 있음).
- **⑤ 이끼·덩굴 끝 (2026-12-21)**: 그룹 모델 **Warehouse_IvyCH 117283398890420** (`_models`), 배치 코드 **WarehouseIvyPlace 108891945100749** (`_luau`). 출력 `Workspace.Town2_Warehouse.Ivy` 11개 (잎 5 · 줄기 5 · 이끼 1, 충돌·쿼리·터치 끔), 원본 `ServerStorage.Assets.Warehouse_IvyCH`. `Mesh` 와 따로라 메시 배치를 다시 해도 남음. 재질은 경찰서 것을 Clone (`Town2_Police` 가 있어야 함).
  - 다시 만들기: `scripts/warehouse_ivy.py` (실행법은 파일 첫머리, 약 10초) → FBX 올리기 → `python scripts/warehouse_ivy_place.py [모델 ID]` → `exports/warehouse_ivy_place.lua`. 주변 고가 조각은 장애물로만 씀 (`scripts/data/warehouse_near.json`).
  - 자리: 북쪽(절벽 쪽)·서쪽 벽에 무성, 처마를 넘어 지붕 끝까지. 남쪽은 양 모서리와 하역문 사이 밑동·차양 위만, 동쪽은 찢긴 구멍 남쪽 벽과 달개 벽. 비운 곳(NOGO) = 사람 문·북문 + 계단, 지게차 경사로, 하역문 4·번호, 간판, 트레일러, 동쪽 구멍 비탈, 상판 위 길, 건물 안. 이끼는 지붕·차양·상판·달개 바닥·찢긴 쪽 안 바닥·콘크리트 벽 밑 (골판 골을 따라 휘는 격자).
  - 검사: 잎 14,236 (잎 5.7만 + 줄기 1.4만 + 이끼 1.9만 삼각형), 건물 관통 0 · 안쪽 잎 0 · 막는 자리 0 · 뜬 잎 0. 줄기는 1.4 안에 잎 6장 이상인 토막만 남김. Studio 화면으로 남·북서·동·지붕·안쪽 확인; 줄기를 마지막으로 더 줄인 뒤의 뒤쪽 골목은 Blender 그림으로만 봄 (사용자가 화면을 움직이는 중이었음).
  - **볼 것**: 지붕 채광판(`WarehouseRoofN_sky`·`RoofS_sky`)이 위에서 찍은 화면 여러 장에서 안 보이고 뚫린 것처럼 나옴 (동쪽에서 안을 본 화면에는 보임). 덩굴을 숨겨도 같았고, 속성·그림 알파(174~255)·면 방향(위아래 두 겹)은 정상이라 원인 모름 → 다음 세션에서 가까이 확인. 이끼는 채광판 위에 안 올림.
- 다음 순서: ①~⑤ (끝) → 폐차·소품.
- 로컬 `ROBLOX_API_KEY` 401 (만료) → `upload_luau.py ... --file` 로 rbxmx 만들고 MCP `open_cloud_invoke` (새 버전 = PATCH `/assets/v1/assets/<ID>?updateMask=displayName`).

### ⑦-21 동쪽 램프 입구 (끝 2026-12-20, 사용자 "길이 너무 좁고 차선이 뚝 끊겨 있어")
- `scripts/town2_ramp_entry.lua` = 에셋 **115849198904349** (`_G.RN_STAGE` 0 되돌리기 / 1 / 2 검사). 새 조각 `Workspace.Town2_RampEntry`, 원래 자리 `ServerStorage.Town2_RampEntryStash`.
- 램프 시작 x 472 → **520.65** (그 서쪽은 y 0.6 평지, 기울기 8.3 → 10%, 꼭대기 x 760 그대로). 램프 면 = `0.6 + (x − 520.65) × 0.10027`. 입구 폭 22 → **37**, 벽 모서리와 보도 끝은 곡선, 노란·흰 선은 곡선으로 북쪽 길까지 이음, 횡단보도 x 477 → 517.
- 중앙선 = 바깥 연석과 보도 코의 가운데 (끝 x 490.5, 반지름 22 원 호 + 곧은 끝). 처음 타원은 사용자가 "약간 기울어졌다" 고 해서 바꿈. 정지선은 사용자가 지운 것으로 보여 넣지 않음.
- 폐차 O65·O70·113 은 오르는 차로로 비켜 세움 (113 은 램프 위에 0.4~2.1 떠 있던 것).
- 검사: 차 11.6×27 올라가는 최대 반지름 22 → 40, 폐차 있어도 내려오는 차로 통과, 길찾기 3/3, 선·손상 뜸 0, 0→1→0 같은 결과. 남은 겹침은 벽 밑단이 보도에 묻힌 것(정한 것)과 O67×O72.
- **`town2_east_ramp`·`town2_retaining_walls`·`town2_road_corners`·`town2_overpass_wrecks`/`place` 를 다시 돌리려면 먼저 RN 0, 끝나고 RN 1.**
- 남은 것 (이번 일 아님): 램프 꼭대기 참의 폐차 O72·O68 이 약 1.1~1.3 떠 있고 O72 는 승합 O67 과 앞이 겹침 (전부터).

### ⑦-22 언덕길 ↔ L1 서끝 굽이 펴기 (끝 2026-12-20, 사용자 "차선뿐만 아니라 차도도")
- `scripts/town2_hill_curve.lua` = 에셋 **129332798002939** (`_G.HC_STAGE` 0 / 1 / 2). HJ(`town2_hill_join.lua`) 는 안 고치고 위에 얹음. 새 조각 `Workspace.Town2_HillCurve`, 보관 `ServerStorage.Town2_HillCurveStash` (Objects · 지형 TB).
- 남쪽 연석 S자 반지름 52.2 → **107.3** (x −522..−423.4), 남는 옛 차도는 보도로 덮음. 북쪽 안쪽 모서리 R 16 → **R 110 으로 벌어진 뒤 R 10** (계단 기둥 자리 그대로).
- 흰 선: 양쪽 연석 1.5 안쪽을 따라 이음 (옛 직선 토막 x −470..−422 치움). **노란 실선 두 줄** (±0.7, 폭 0.84 — 사용자 "점선이 아니라 실선"): 분리대 끝 (−446,−1536) → 굽이에서는 두 연석에서 같은 거리를 재서 한가운데 → 언덕길 전체 (`town2_hill_road.lua` PATH 와 같은 점) → L2 두 줄 시작 (−40,−2080). 길 밑 지형 잔디 → 흙 (잎이 차도를 뚫고 나왔음).
- 차선 닳게 (사용자 "약간 지워지게"): 흰 선 = Mid·End 조각 섞어 투명도 0.2~0.5 (9토막마다 0.72), 노란 선 = 노란 Mid·End 조각 0.15~0.42 (13토막마다 0.65). 원래 단색 점선 78개는 보관. 굽은 비탈은 차도 삼각판이 물결져 선이 묻힘 → 토막 안을 촘촘히 재서 올림. 토막을 아예 빼면 "끊겨" 보이니 빼지 말 것.
- **`town2_hill_join`·`town2_hill_road`·`town2_road_corners` 를 다시 돌리려면 먼저 HC 0, 끝나고 HC 1.** HJ 2 검사는 옛 모양 기준이라 HC 2 로 검사.

### ⑦-23 언덕길 위쪽 고가 입구 + 길 뚫은 잔디 (끝 2026-12-21, 사용자 사진)
- `scripts/town2_hill_top.lua` = 에셋 **94243052307562** (`_G.HT_STAGE` 0 / 1 / 2). 새 조각 `Workspace.Town2_HillTop`, 보관 `ServerStorage.Town2_HillTopStash` (Objects · 지형 TB · GrassCells).
- 서쪽 고가 외팔 칸 입구 (x −558..−522, z −1905.5): 언덕길을 다시 만들 때 되살아난 연석 치움 (양 끝은 방호벽까지 남김), 첫 칸을 덮은 흙 걷음, 길 104.6 → 고가 바닥 104.18 이음판.
- 언덕길·고가 밑 지형 잔디 606칸 → 흙 (잎이 차도를 뚫음). 다른 길 전부 (1,932칸, 사용자 "모두 없애기") = `scripts/town2_road_grass.lua` (에셋 **128651843173067**, `_G.RG_STAGE` 0 / 1 / 2 남은 것 세기): 길 판이 드러난 칸만, 흙더미에 덮인 63칸·길옆 풀밭·Kit10 풀 파트·건물 둘레 자갈 터의 풀은 그대로. **새 길을 만들거나 지형을 고치면 RG 2 로 세고 0 이 아니면 RG 1.**
- **`town2_hill_road`·`town2_overpass_west` 를 다시 돌리려면 먼저 HT 0, 끝나고 HT 1** (안 하면 입구 연석이 또 생김).
- **흰 선·고가 차선 (2026-12-21, 사용자 "차선 그려줘")**: `scripts/town2_hill_lines.lua` = 에셋 **71762226237052** (`_G.HL_STAGE` 0 지우기 / 1 / 2 검사, HT 1 뒤에). 언덕길 양쪽 흰 가장자리 선 (1.5 안쪽, 굽이 ~ L2 x −40, 고가 입구는 비움) 502 + 외팔 칸 24 (L1 고가와 같은 배치: 가운데 x −540 에서 노랑 ±1.5 · 흰 점선 ±9.2 · 흰 실선 ±17.3). 떨어진 고가 조각들에는 다른 무너진 고가와 같이 차선 없음.

### ⑦-20 도로 손보기 (끝 2026-12-20 — 내력은 기록 문서 ⑦-20)
- 되돌리기 순서 (위에 얹힌 것부터): **HL 0 → RG 0 → HT 0 → HC 0 → RN 0 → RB 0 → LE 0 → HJ 0 → RC 0 → PR → RE**. 아래 것을 다시 돌릴 때도 위 것을 먼저 0, 끝나면 거꾸로 1.
  - RB `town2_road_blocks.lua` 114498752222129 · LE `town2_l1_east.lua` 123494315607462 · HJ `town2_hill_join.lua` 80459514042838 · RC `town2_road_corners.lua` 135838677301757 · PR `town2_parking_road.lua` 103316953249553 · RE `town2_road_ends.lua` (한 번만) · 남쪽 `town2_south_block.lua` 도 RB 0 먼저.
  - 언덕길 바닥: HJ 0 → `RW_STAGE=0` (76619158334283) → `HR_STAGE=1` (107024733979492) → `RW_STAGE=1` → `HR_STAGE=2` → HJ 1.
- 함정: ① 지형을 고친 직후의 레이는 옛 높이 → 검사는 따로 한 번 더. ② **`screen_capture` 에 camera_position 을 주면 거친 지형이 찍힘** → `CurrentCamera.CFrame`·`Focus` 를 세워 두고 6~20초 뒤 좌표 없이 찍기. ③ 지형 높이 = 칸 가운데 + 4×점유 (ReadVoxels 로 바로 읽고 쓸 수 있음).
- **사용자 결정 대기 (급하지 않음)**: 언덕길 폭 20 이 좁음 (넓히면 옹벽 늘어남) · 램프 → L1 먼 차로로 꺾는 긴 차는 앞이 연석 위로 약 7 나감 (고치려면 보도를 깎음) · 길을 트려고 옮긴 폐차가 싫으면 되돌리기: HJ 의 `192_Wreck_Van_Burnt_V`·`133_Wreck_Pickup_Crash_Gray`·방호벽 1, RB 의 `067_…`·`228_…`·`208_…`·`233_…`.

### ⑦-19 주차 빌딩 (끝, 2026-12-19)
- 원본 수치 `scripts/parking_layout.py` (→ `exports/town2_parking.lua`·`exports/parking_cars.lua`, 검사 문제 0). 자리 x 448..668, z −1766..−1870, 층 바닥 25·37·49·61·73·85. `Workspace.Town2_Parking` = `Collision`(투명) · `Mesh` 60 · `Cars` 22.
- 에셋 (`LoadAsset` + `loadstring`): 충돌·검사 Town2Parking **119087129774718** (`_G.PK_STAGE=2` 검사만, 1 은 Collision 을 새로 만드니 하면 ParkingPlace 도 다시), ParkingPlace 104567144614499, 폐차 ParkingCars **107273682890476**.
- **⑤ 폐차 22대**: `CARS` 표에 변형까지 적음 (녹 11·찌그러짐 6·불탐 5), 각도 ±5~17°·앞뒤 섞음. 코드 `scripts/parking_cars.lua` (다시 실행하면 새로 만듦, 검사 포함: 바닥 5점·건물 메시 정밀 복사본·충돌 상자·차끼리).
  결과 문제 0, STAGE 2 겹침 0·길찾기 66/66·차 상자 283곳 막힘 0. 빨간 상자는 `ServerStorage.Town2_ParkingCarSlots` (필요 없으면 지워도 됨). 찌그러진 승합은 지붕 10.43 > 보 밑면 10.4 라 안 씀.
- 낡음 조각 메시 `ParkingWear_*` 는 바닥에서 0.02~0.08 떠 있음 — 바닥 높이 잴 때 빼야 함.
- 불탄 폐차 휠 빨강 고침 (2026-12-19): `*_Wheel_Hub` Color 252,157,100 → **105,88,78** (CorrodedMetal, override `Town_RustDark`). Assets.Wrecks 4 · Town2_Props.Wrecks 24 · Town2_Parking.Cars 5 = 33개. 하부 `Metal` 252,192,149 는 그대로. place 저장은 사용자.

### 함정 (건물 만들 때)
    - 주의: 편집 모드 `ContentProvider:PreloadAsync` 는 잘 보이는 기존 텍스처도 Failure 를 줌 → 텍스처 확인은 `AssetService:CreateEditableImageAsync` (열리면 정상).
  - 함정: ① `hospital_ivy_ch` 잎은 앞면이 벽 쪽으로 뒤집혀 나오는 일이 있음 → `observatory_ivy.py` 처럼 바깥으로 뒤집고, 잘리고 남은 외톨이 잎(8장 미만)은 지움. ② **Studio 창이 최소화돼 있으면 `screen_capture` 가 빈 회색만 찍힘** (맵은 멀쩡함) → 창을 펴야 함.

## 0-6. 빈자리 다시 채우기 기획 (2026-12-08, **배치 확정** — 다음: 병원 본관부터 하나씩 결정 → 블록아웃 → Blender)
- 필수 메인 건물 4채 = 이미 디자인한 몬스터의 집. **안에서 싸우므로 크게** (층 높이 16): 병원↔병동 환자(WardPatient), 카페↔화상 입은 바리스타(ScaldedBarista), 마트↔창고 거한(StockroomBrute), 사무실↔야근 망자(OvertimeHusk — 모델 `Assets.Enemies.OfficeHusk`).
- **보스 자리 = PG_Building (사용자 결정)**. **옥상 데크에서 싸움 (사용자 확인 2026-12-08)** — x 120..300, z −265..−155, 바닥 y 36.5, 약 180×110. PG 데크 층: y 12·24(언덕 쪽 바닥)·36(옥상).
- 작업 방식(사용자 2026-12-08): **선택사항·질문이 있으면 계속 물어볼 것.**
- **이끼·덩굴 통일 (사용자 2026-12-08)**: 새 건물 전부 맵 기존 건물과 같은 것만 — 조사 결과 시청·PG·PS·CC·소방서·성당·영묘·버스 등 전부 같은 세트: 잎 `*_IvyLeaves` TextureID 77669247244330 (Plastic), 이끼 `*_Moss` SA 88648852029370,
  줄기 `*_IvyStems` Wood + MV Tree_Bark (149,140,130). → Blender `scripts/map_overgrowth.py` 의 `Grower` 로만 만든다 (`OvergrowthTool`·`ShopRoadKit` 숲 소품 쓰지 않음).
- 작업 방식 추가(사용자 2026-12-08): **추천이 확실하면 추천대로 만들고 보고, 애매한 것만 질문.**
> **이 맵은 몬스터 잡는 레이드 맵 (사용자 2026-11-27) → NPC 없음.** 3장 구상안의 "게임 역할"(상인·의뢰판 등)은 무시하고, 건물은 버려진 장소·전투 공간으로 만든다.
> 작업 방식(사용자): "순서대로 차근차근 물어보면서 하나씩".

## 0-3. 나무·덩굴 맵 것으로 교체 + 겹침 전수 수정 (2026-11-27, 버전 91)

사용자: "이 맵에 있는 나무하고 맞춰줘, 너가 만든 나무는 상가에 있는 나무야. 메시가 겹쳐있는 거 다 확인해서 싹 고쳐."

**이 맵 식생 규칙 (조사 결과)**
- 맵 자체 것: `ServerStorage.PlazaProps` 의 **TreeA / TreeB / WeedBush / GrassTuft / GrassStrip** (EBlockLandscape·PlazaPathGreen·PlazaDressing 이 씀), 건물에 붙은 **메시 덩굴·이끼**(HP_/영묘 등: `*_IvyLeaves`·`*_IvyStems`·`*_Moss`).
- `ShopRoadKit` 의 Tree_Leafy/Tree_Dying/Bush/Foliage_Ivy*/MossStrip 과 `ServerStorage.OvergrowthTool` 은 **상가(상점 지구) 것** → 이 맵 새 건물에 쓰지 말 것. (LotDressing 에 남은 Bush·Tree_* 는 도시 복사 때 남은 것)
- 덩굴 잎: 육각 카드(약 1.4 스터드), TextureID **77669247244330**(잎 4장 2×2 아틀라스), Plastic, DoubleSided. 줄기: Wood + MV `Tree_Bark`, 149,140,130. 이끼: 윗면 원판, `HP_Moss` 의 SurfaceAppearance(88648852029370), UV 중심 0.5, CastShadow 끔.
**한 것**
- `scripts/map_overgrowth.py` (Blender, `Grower(에셋접두사, 컬렉션, seed)` → `ivy_walls` / `ivy_hang` / `moss_tops` → `finish()`): 위 규칙대로 덩굴·이끼 메시를 만들어 모델에 포함(`<접두사>_IvyLeaves/_IvyStems/_Moss`).
  잎 0.3·줄기 0.15·이끼 0.04 띄우고 BVH 거리로 표면 관통 금지. ⚠ BVH 는 `FromPolygons` 로 (bmesh 로 만든 뒤 free 하면 Blender 가 죽음 — 두 번 겪음).
- **겹침 검사** `scripts/overlap_check.py` (`check_overlaps([컬렉션...])`): 꼭짓점 합친 뒤 떨어진 덩어리마다 0.03 안으로 줄인 BVH 끼리 검사(닿는 면은 제외, 파고든 것만). 잎·이끼 오브젝트는 제외.
- **자리 예약 장부** `scripts/place_ledger.py` (2026-12-09, "처음부터 안 겹치게"):
  `shopstrip_build.py` 를 exec 하는 빌드에 `LEDGER` 가 생기고 `obox`·`prism`·`cyl`·`lathe`·`gshell`/`shell`·`tube_path`·`hsweep`·`corrugated` 가 놓일 때 자리를 적음 (모델 `Acc` 마다 따로, 볼록 다면체 SAT). **기본 꺼짐** — 모양·속도 그대로. 새 빌드:
  빌드 앞 `LEDGER.reset("report")` → 끝에 `print(LEDGER.summary())` (겹친 조각을 함수 이름·깊이로, 덩어리 합침 때문에 BVH 검사가 못 보는 0.06 미만도). `reset("fix")` = 놓기 전에 고침,
  `with LEDGER.opts(policy="shrink"|"push"|"skip"|"keep"):` (자기 면 축으로만, 오목·회전체·관은 감싼 상자라 기록만). 표시: `LEDGER.group()` 한 소품 상자끼리 면제, `touch=True` 0.05 까지 맞닿기, `base=True`+`bury=True` 일부러 묻힘, `tag="column"` 이음 이름표(꺼짐이어도 기록).
  이음: `a, b = LEDGER.trim_seg(A, a, b, gap=0.07)` 보 끝을 기둥 바깥 면(플랜지 사이면 웨브 면)+gap 에서, `LEDGER.clear_cut(A, 판 상자, gcut)` 판에서 기둥 자리 비움, `LEDGER.slab_box(A, mats, 판 상자)` obox 판을 기둥 자리 빼고.
  - 검증 (Blender 백그라운드, 내보내기 안 함): 추모 쉼터·철골을 꺼짐/기록/고침으로 다시 빌드 → 기록 모드는 면 지문 **차이 0** (16,098 / 48,190 면). 고침 모드: 추모 쉼터 차이 0, 철골은 보 끝판 7개가 줄어 면 70개 바뀜 → 그래서 기본 꺼짐.
    두 모드 다 `check_overlaps`·`check_coplanar` 결과는 꺼짐과 같음 (SAME 0). 이음 도우미 = 철골 손 수치와 같음 (기둥이 판을 지나는 55곳 H 구멍·보 226개 끝; 다른 곳은 손 수치가 기둥 없는 자리까지 자른 경우·빌드에서 빠지는 보뿐).
  - 장부가 찾은 작은 실제 겹침 (BVH 검사 문턱 0.06 아래, 그대로 둠): 철골 z −232 줄 2층 보 끝판 밑이 기초 윗면(10.95) 속 0.03 (7곳), 추모 쉼터 낮은 담 모서리에서 한 담의 돌 블록이 옆 담 속 최대 0.06 (41곳). 나머지 기록은 회전체·관을 감싼 상자라 생긴 거짓 경보.
  - 속도: 기록 모드 추모 쉼터 약 20초 (꺼짐 3.5초), 철골 5초. 스킬 `blender-to-roblox` 에 넣을 사용법 단락은 이 세션이 `.claude/` 를 못 고쳐 아직 안 넣음.
