# 마을(야외) — 이어서 할 일 (인수인계)

**제한시간·죽으면 골드·출석보상 (12-24): 셋 다 끝, 17:25 게시본에 들어감. 출석 7일차 새 모양도 게시됨(12-24 밤). 기록 `docs/handoff/제한시간_출석_골드_이어서.md`. 친구가 같은 place 에서 작업 중 → 맵에 이미지·시험용 물건 올리지 말 것. 모바일 화면은 사용자가 나중에 한꺼번에.**

> **지금 상태 (2026-12-23)**: **Town2 빈 땅 다섯 곳 채움 + 폰 렉 줄이기 끝.** 빈 땅(추모 앞마당·백화점 주차장·주유소·로터리 시계탑·상가 뒷골목) = `docs/handoff/Town2_빈땅채우기.md` (구역마다 따로 되돌리기), 폰 렉 = `docs/handoff/Town2_최적화.md` 10절 (삼각형 −35~−48%, 사용자 "이대로 좋아" 확정). 폐차·트럭 장면 = `Town2_폐차_트럭장면.md`, 군 대피소 = `군_대피소.md`, 스킬·성유물 아이콘 = `아이콘_룬.md` (Shared·Controllers 게시만 남음). place 저장됨(버전 622), **게시는 사용자가**. ※ 폐차·가로등 등은 지금 `Town2_Props.LodCells` 칸 안에 있음 → 그 폴더를 다루는 스크립트를 돌리기 전 `scripts/town2_lod_groups.lua` stage 0. 옛 배치 순서는 `Town_기록.md` "2026-12-21 상태 줄".
> **진행 막대 2.0 (2026-12-24)**: 끝난 시험이 "멈춤"으로 뜨던 것 등 고침, 팔 수 있게 묶음까지 만듦 = `docs/setup/스킬_설치내력.md`. 남은 것 = 판매자 이름 채우기, 이용약관 확인.
> **썸네일 (2026-12-24)**: **A안 그림 확정** = `docs/썸네일_A안.png`, 기록·다시 렌더 명령 = `docs/썸네일_기획서.md` 6절. 다음 = 아이콘. 맞춤 썸네일을 올려야 홈 추천에 뜸. **로딩 그림 상가·공장·도시 게임에 넣음, 게시됨(12-24 밤)** = `docs/handoff/로딩그림_도시.md`.
> **출석 보상 (2026-12-24)**: 만듦 (7일차 새 모양만 게시 전). 1~7일차 골드 100, 2·5일차 좋은 칸, 7일차 깃발. 보상을 바꾸려면 `Shared.Config.AttendanceConfig` 의 REWARDS.
> **버그 찾기 (2026-12-24)**: 코드 게시됨, 공장·상가 맵 게시 확인 필요 = `docs/handoff/2026-12-24_버그찾기.md` · 부활·파티·떨어짐 바꾸기 끝, 코드 패키지 셋 게시됨 = `docs/handoff/부활_파티_떨어짐_바꾸기.md`
> **새 무기 세 종(배틀엑스·레이피어·불타는 재): 마을 맵에 넣음, 12-24 12:43 게시본에 들어감 → 얻는 방법 정하기 대기**. 상대 화면에서 배틀엑스가 세워져 보이던 문제는 두 명 시험 합격·게시됨, 같은 까닭의 창·카람빗 고침도 **게시됨** (Studio 에 플레이어 목록·이름 없는 맹세 작업이 섞여 있어 Shared → Services → Controllers 차례로 함께). 불타는 재는 걸을 때 다리가 안 움직임(나중에) = `docs/handoff/무기_게임적용.md`
> **레이피어: 동작·판정 게시됨. 1→2→3타 이어 치기 고침도 게시됨(12-24 밤)** = `docs/handoff/레이피어_애니메이션.md`
> **레이피어 스킬(서리 나비): 1·2번 스킬·소리 끝, 셋 다 게시됨(12-24 23:37 게시본 = 마을 확인). 2번 전용 소리 게시됨(12-25), 끊긴 뒤 번쩍임 고친 것은 Controllers 게시 대기** = `docs/handoff/레이피어_소리.md`
> **상가 보스 등장 연출 다듬기 (2026-12-26)**: 문제 10가지를 손봐 합침(상가 파란 하늘만 일부 개선), 마을에서 두 보스 확인. 게시함, 상가에서 저절로 나오는 것까지 녹화 확인함. 밤에 틈 색이 바래던 것도 고침(게시됨). 포효 먼지·셔터 불꽃과 연기 전용 그림 넣고 게시함(9절). **틈 깊이감 + 보스는 밤에만(잡으면 아침 8시부터) 넣음 → Controllers·Services 게시 필요, 게시 뒤 상가에서 첫 출현 볼 것(10절).** **공장 보스 새 등장(고철이 모여 조립) 끝, 마을 확인함 → Controllers·Shared·Services 셋 다 함께 게시 필요, 게시 뒤 공장 마당에서 볼 것(8절).** 자세히 = `docs/보스등장연출_개선_계획서.md` 7·9·10절 **멀리서 보면 보스 몸이 까맣던 것 고침 → Controllers 게시 필요 (계획서 맨 끝 절).**
> **아바타 체형 (2026-12-26)**: 네모 몸 + 자기 얼굴·머리 + 게임 작업복, **끝, 게시됨(12-26)** = `docs/handoff/아바타_체형.md`
> **초보자의 검 전용 성유물 "생존자의 리듬": 기획안, 사용자 확인 대기** (게임 적용 안 함) = `docs/초보자의검_전용성유물_기획서.md`
> **바닥 통일 (끝, 2026-12-22)**: 색·재질·경계·낡음 조각·합치기까지 끝. 값·되돌리는 법 = `docs/handoff/바닥_통일_계획.md`, 옛 상태 줄은 `Town_기록.md` 맨 끝.
> **Town2 최적화 (끝, 2026-12-22)**: `docs/handoff/Town2_최적화.md` 8절 + 스킬 `roblox-map-optimize`. 작은 조각 10,398 → 147 합침, 드로우콜 자리마다 −24~−45%, 모양 그대로. **유리·칠·바닥 금·얼룩·언덕 차선 조각을 옮기거나 지울 때는** 합친 메시(`workspace.Town2_<이름>_Merged`)라 하나씩 못 고침 → `scripts/town2_merge_sets.lua` stage 0 으로 되돌려 고친 뒤 메시를 다시 만들 것. 스폰 `workspace.Town2_Spawn`. **먼 건물 가볍게(SLIM) 21개 확정** (삼각형 −22~24%, 백업 저장본 547, 되돌리기 `scripts/town2_slim.lua` stage 0 → 9절).
> **다음 (새 세션)**: 사용자가 새 구역을 보고 고칠 곳을 말하면 그곳부터. 그 뒤 `docs/zones/Town2_외관기획.md` 5절의 남은 것(7번~, 12번 무선 철탑). 게시 뒤 진짜 폰으로 속도 확인. 새 구역은 `scripts/zones/` 방식(zkit.py + z_이름.py + build.sh)을 본뜸. 건물 안·탈출구·스폰은 사용자가 나중에. 빌라는 눈 확인 전(⑦-25). 새 건물 텍스처 규칙 = blender-to-roblox `pbr_pipeline.md` 5.6.
> 공통 규칙·검사 도구(식생 규칙, `overlap_check`, 자리 예약 장부 `place_ledger`)는 **0-3 절**, 새 건물 이끼·덩굴 통일 규칙은 **0-6 절**.
> **끝난 절은 `Town_기록.md` 로 옮김** (같은 제목·번호 그대로: 0-17, 0-13, 0-12, 0-16, 0-15, 0-14, 0-11, 0-9, 0-8, 0-7, 0-5, 0-4, 0-2, 0. 진행 중: 병원 앞 구급차, 0. (제거됨, 기록) 컨테이너). 스크립트 주석의 "Town_이어서할일.md 0-xx" 가 여기 없으면 기록 문서에서 찾는다.

> **기록으로 옮김 (2026-12-19)**: 0-19 의 ①~⑦-18b 전부와 ⑦-19 메시·텍스처·도로 내력, 0-20, 0-18 (카메라·버스 차고지), 0-10, 0-6 병원 내력, 1~4장.
> `Town_기록.md` 는 크니 통째로 읽지 말고 `grep -n '⑦-11' docs/zones/Town_기록.md` 처럼 찾아 그 줄만 읽는다.

## 남은 일 (2026-12-19 정리)
1. (끝) ⑦-19 주차 빌딩.
2. **남은 건물**: 빌라 = 메시·텍스처·배치·덩굴·소품까지 모두 끝 (⑦-25), 무선 철탑 = 아직 `Workspace.Town2_Blockout.건물` 의 상자. 자리 원본은 `scripts/town2_layout.py` `bld(...)`.

| 건물 | 단 | 중심 (x, z) | 크기 (x × z × 높이) | 메모 |
|---|---|---|---|---|
| 무선 중계 철탑 | L2 (땅 104.5) | 520, −1990 | 120 × 50 × 60 | |

   순서: 사용자에게 고르게 함 → 상자 모형 (나중에 충돌) → 모양 확인 → Blender → 텍스처 (반복 티 규칙 `pbr_pipeline.md` 5.6) → 배치.
   본보기: `parking_layout.py`·`parking_build.py`·`parking_textures.py`·`parking_place.py`.
3. **건물을 다 지은 뒤**: 콘크리트·미장 더미 (⑦-9 보류분), ⑦ 구조물 붕괴 → 분위기 (누런 먼지 낮) — 아래 ⑦ 기획 줄.
4. **사용자가 할 일**: place 저장 (마을 82342558870429, 상가 = 가로등 134개 넣고 저장됨(버전 458, 2026-12-24) → **게시만**, `Town_기록.md` 0-20), 카메라 천장 문제의 **Controllers 패키지 게시** (0-18, 기록 문서) — 이미 했으면 이 줄을 지울 것.
   텍스트 크기 설정이 UI 를 못 키우게 막음 (2026-12-24): **게시됨(12-24 밤)** — `docs/handoff/텍스트크기_고정.md`.
   Ctrl 달리기 + 은신 이름표 숨김·연기 (2026-12-23): Controllers 게시됨. 튜토리얼 안내 글에 Ctrl 추가 → **게시됨(12-24 밤)** — `Town_기록.md` "Ctrl 달리기 · 은신".
   도감 등급 칩·상가 등급 모습 (2026-12-21): **게시됨(12-24 밤)** — `docs/handoff/도감_등급칩.md`.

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

### ⑦-25 빌라 2동 + 놀이터 (상자 모형 끝·모양 확정, ① 메시·② 텍스처·③ 배치·④ 이끼·덩굴·⑤ 폐차·소품 끝 2026-12-21)
- **사용자 결정**: 붉은 벽돌 옛 빌라 / 동쪽 동의 놀이터 쪽(남서) 모서리 붕괴, 잔해 비탈로 2층 / 두 동 전 층 + 옥상 들어감 / 상자 모형 "이대로 좋아요".
- 수치 원본 `scripts/villa_layout.py` (→ `exports/town2_villa.lua`), 틀 `scripts/town2_villa.lua` = 에셋 **88894582482689** (`_G.VL_STAGE` 0 되돌리기 / 1 세우기 / 2 검사). 출력 `Workspace.Town2_Villa.Collision` 789. 옛 상자·잔해 띠는 `ServerStorage.Town2_BuildingsReplaced`.
- 자리: 담 x −294..−69 · z −2058.5..−1947 (북쪽 = 길·대문 x −191..−171, 남쪽 = 절벽 난간). 절벽 계단 끝(x −68..−56)과 전망대 산책로(x −55.6~) 사이 길은 비워 둠. 동쪽 담 틈 z −2004..−1988 = 전망대 샛길, 북쪽 담 틈 x −262..−250.
- 동 = 76 × 56 (베란다 6), 북서 모서리 서쪽 (−288, −2036) · 동쪽 (−152, −2030). 바닥 윗면 106.5 · 120.5 · 134.5 · 옥상 148.5 (층 14, 슬래브 1), 옥탑 꼭대기 159.4, 물탱크 166.9. 문 높이 8, 폭 5 이상.
- 동 안쪽 좌표 u(동쪽+) v(남쪽+): 계단실 u 30..46 · v 0..27, 층마다 두 집 (방 + 욕실 + 부엌 + 큰 거실), 2·3층은 집 사이 벽 구멍 (v 30..37). 서쪽 동: 3층 동쪽 집 바닥 구멍, 3층 서쪽 베란다 떨어짐, 옥탑방. 동쪽 동: 없어진 바닥 = `GONE`, 비탈 = `RAMP`.
- 놀이터 x −206..−166 · z −2043..−2000: 조합 놀이대·그네·시소·정글짐, 정자 (−192, −1968).
- 검사: 안쪽 겹침 0, 바깥 겹침 0, 솟은·꺼진 지형 0, 길찾기 61/61, 1→0→1 같은 결과. 바닥을 뚫던 지형 잔디 302칸 → 흙 (`ServerStorage.Town2_VillaGrass`, STAGE 0 에서 되돌림).
- **① 메시 끝**: `scripts/villa_build.py` (`D:/blender.exe -b --factory-startup --python-exit-code 1 --python scripts/villa_build.py -- check|export|prev <폴더>`, 진행 막대는 `progress.py run ... --match "^(STEP \S+|BUILD)"`). 원점 **ORG (−182, 104.5, −2003)**, 회전 없음, MeshPart CFrame = 원점CF * CFrame.new(`exports/Villa_centers.json`). 출력 `exports/Villa.fbx` = 메시 63, 삼각형 48,204 (2만 넘는 것 없음).
  - 메시 이름 `Villa<묶음>_<재질>`: 묶음 = FrameW/FrameE (칸 격자, x < −182 가 W) · Window · Detail(창턱·방범창) · Rail · Furn · Wood · Play · Ruin. 재질 키 = brick plaster cap floor ceil conc tile step roof pave sand frame door glass rail steel rebar wood furn cloth metal tank sheet rubble soil onggi giwa playred playblue playyellow dark white.
  - 짓는 법: 돌리지 않은 벽돌·미장·바닥·계단·포장·모래 상자 = 칸 격자 (창틀·문틀도 칸, 구멍 안쪽 0.3·벽 가운데 깊이). 벽돌 옆면이 건물 속(외벽 1 안쪽, 옥탑 속)을 보면 미장 (`Inside`). 벽돌 UV 줄은 월드 높이 맞춤, 가로만 평면마다 밀기. 바닥 윗면: 집 = floor(장판), 욕실 = tile, 계단실 참 = step, 옥상 = roof(녹색 방수), 베란다·현관 = tile.
  - 무너진 곳: GONE 바닥 끝·서쪽 3층 구멍 = 들쭉날쭉 홈 + 철근 (격자·상자에 안 박히게 `blocked` 로 거름), 무너진 벽 구멍 = 0.8 줄마다 벽돌 이빨. 잔해 비탈 = 쐐기(높은 쪽 u 20) 따라 높이장 + 판 조각 + 벽돌 조각.
  - 1층 유리창 = 방범창, 바깥 창턱 (앞에 가스통 벽장 등 물건 있으면 뺌). 정자 = 우진각 기와 지붕. 그네 하나는 줄 끊겨 자리가 모래에 떨어짐.
  - 검사 (check): 겹침 60쌍 = 잔해 더미 속에 반쯤 묻힌 벽돌 조각 56 (일부러) + 떨어진 판 모서리·미끄럼틀 끝이 땅·모래에 박힘 2 + 철근 2 (끝 0.04 띄워 고친 뒤 미확인, 아주 작음). 같은 면 SAME 0. 밟는 면 3,523점 중 어긋남 5 (잔해 비탈 위 조각 0.43).
  - 미리보기 `VIEW=1_n,2_sw,3_play,5_roof ... -- prev exports/_villa_prev` (4_room 은 카메라가 벽 속이라 쓸모없음). 가로 점선은 Workbench 그림자 잡티.
- **② 텍스처 끝**: 사용자 결정 = 맵에 없는 것만 새로. `scripts/villa_textures.py` (→ `exports/textures/villa`, 검사 `tile_tools.py` 전부 2.0 이하, 벽돌 1.93) → 업로드 `texture_ids.json` **"Villa"** 34장, Studio 에서 다시 쓰는 것까지 70장 불러오기 확인 (그룹 소유). **재질 → 그림 표 = `scripts/villa_mats.py`** (warehouse_mats 형식, "묶음:키" = 다른 묶음).
  - 새로: brick (8 타일 = 36단 × 12장 반장 엇갈림, 층 14 = 63단), plaster 10, ceil 14 (도배지 폭 2.8), floor 12 (누런 장판, 6 이음), sand 10, soil 6, cloth 4, onggi 4, giwa 8. 색만 = door rail tank sheet playred playblue playyellow (노멀·거칠기 = 창고 chip/chipb).
  - 맵 것: conc·cap·step·rubble = 창고 conc (톤만), pave = 창고 floor, tile = 경찰서 tile, roof = 경찰서 roof (녹색 방수), frame·metal = 창고 metal, steel·rebar·wood·furn·glass = 창고, 낡음 조각 wearf·wearg·wearw = 주차 빌딩. dark·white = PLAIN. 천장·실내 미장은 맵 것이 사무실 텍스·층 띠 무늬라 새로 구움.
  - **UVSC 바꿈**: tile 6 → 8 (밀기 1/8), roof 16 → 32 → `Villa.fbx`·`Villa_centers.json` 다시 내보냄 (모양은 그대로라 check 는 안 다시 함).
- **③ 배치 끝**: `villa_build.py` 에 `wear()` 추가 (창고 방식, export·prev 때 붙음, `NOWEAR=1` 로 뺌): 바닥 = 상자 줄 윗면마다 (돌린 판 포함, `lpt`), 벽 = `WREC` 면마다 (바깥 벽돌은 밑때 1층만·물때는 위가 사라지는 것·창 밑만 윗변 딱) + 기록 밖 벽돌 상자(담·난간벽 = 윗변 딱 물때), 천장 얼룩·샌 물. 조각 6,297 → `Villa.fbx` 메시 66 (VillaWear_wearf/g/w), 삼각형 60,798.
  - 모델 **140223817842054** (`_models.Villa`, 그룹). 배치 `python scripts/villa_place.py` → `exports/villa_place.lua` (틀 `scripts/villa_place.lua`) 를 execute_luau → `Town2_Villa.Mesh` 66, `Assets.Villa`, Collision 투명(Hidden). **VL 1 을 다시 하면 이것도 다시.**
  - 검사: 메시 66/66, 메시 범위 = 충돌 범위 (x −294..−69, z −2060.5..−1947, 축 맞음, 물탱크·장독대 자리 같음), 텍스처 70/70 열림, VL 2 = 겹침 0·지형 0·길 61/61.
  - 미리보기 그림 폴더는 **절대 경로** (`prev D:/god/exports/_villa_prev`) — 상대 경로면 안 찍히고 옛 그림이 남음.
- **잔해 비탈 옆면 끝 (2026-12-21, 사용자 "직삼각형이 왜 있나")**: `villa_build.py` `ramp_h(x, z)` 하나로 윗면 = 충돌 쐐기 그대로(밟는 면 어긋남 5 = 전과 같음), 옆 = 바깥으로 흘러내린 더미 (기울기 30~40° 잡음, 퍼짐 0.85~1.15 들쭉날쭉) + 벽돌·바닥판 조각 (`ramp_mesh`, 난수 `Random(707)` 따로). 충돌은 안 바꿈 → 옆 더미는 보이기만 함.
  - 퍼짐 한도: 북쪽 건물 밖(x < −152) ≤ 8.5 · 북쪽 건물 안 ≤ 3 (2층 바닥 끝 z −1997, 그 밑 1층 방은 비움) · 남쪽 = 무너진 남쪽 벽(z −1975)을 넘어 **z −1961** 까지 (`RAMP_ZS`, 절벽 난간까지 14 남김) · 동쪽 끝(x > −132)은 남쪽 벽 바깥만 원뿔로 · 2층 바닥 밑은 119.3 아래. `blocked()` 도 같은 함수로 거름. 벽돌 더미(x −148..−134) 조각 중 옆 더미에 묻히는 것은 뺌.
  - 검사: check 겹침 58 → 87쌍 — 늘어난 것은 옆 더미에 반쯤 묻힌 벽돌 조각(잔해끼리) + 잔해 면이 무너진 벽 토막(서쪽 벽 x −152, 남쪽 벽 z −1975)을 덮는 1쌍, 모두 일부러. SAME 0. 미리보기 `VIEW=2_sw,6_ramp_s,7_ramp_w,8_ramp_nw` (6~8 새 시점).
  - export 메시 66, 삼각형 63,065 → 모델 140223817842054 새 버전 (로컬 키로 올라감) → villa_place 66/66 → VL 2 겹침 0·지형 0·길 61/61. 길점 위 메시 높이도 잼: 남쪽 마당 길(z −1959..−1964) 발치 최대 0.47, 비탈 길은 윗면 그대로.
- **④ 이끼·덩굴 끝 (2026-12-21)**: `scripts/villa_ivy.py` (창고 방식, `timeout 900 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/villa_ivy.py -- prev D:/god/exports/_villa_ivy_prev`, 약 1분) → `upload_models.py exports/Villa_IvyCH.fbx` = 그룹 모델 **Villa_IvyCH 79987745328510** → `python scripts/villa_ivy_place.py` → `upload_luau.py VillaIvyPlace` = **118950168193482** → Studio LoadAsset+loadstring. 출력 `Workspace.Town2_Villa.Ivy` 11 (잎 5·줄기 5·이끼 1, 충돌·쿼리·터치 끔, 재질 = 경찰서 것 Clone). **VL 1 은 `Town2_Villa` 를 통째로 지우니 villa_place 뒤에 이것도 다시.** villa_place 만 다시 하면 남음.
  - ⚠ villa_build 의 `W`(76)·`D`·`G`·`ORG` 와 겹치지 않게 변환은 `Wv`/`Wvi`, NOGO·옥탑 표는 도우미 exec 전에 만들고 assert.
  - NOGO: `openings()` 의 창·깨진 창·문 99곳 (벽에서 ±2.5, 무너진 구멍 rag 은 허용) + 현관·차양, 베란다 바닥 위 7·마당 계단, 대문, 북쪽 담 틈, 전망대 샛길, 동쪽 담 바깥 (절벽 계단 길), 놀이터, 정자, 잔해 비탈 윗면 위 7 (`ramp_h`), 옥상 가운데 (가장자리 7 안쪽), 건물·옥탑·옥탑방 속.
  - 자리: 서쪽 동 서벽(그늘 골목)·동쪽 동 동벽이 가장 무성하고 옥상 모서리로 넘어감, 남쪽(절벽) 모서리·집 사이 기둥 + 베란다 난간에서 늘어짐, 북쪽 정면·놀이터 쪽은 모서리 조금, 동쪽 동 서벽 북쪽(무너진 모서리 위). 담 안팎 (동쪽 바깥 빼고) 오르기·늘어짐·꼭대기 무더기, 땅 덤불, 잔해 옆 더미 덤불. 이끼 = 옥상 난간벽 밑 띠에 몰고 가운데 조금, 옥탑 지붕, 현관 차양, 베란다 끝, 담 꼭대기, 잔해 더미, 벽 밑.
  - 검사 (Blender): 잎 13,520 (잎 5.4만 + 줄기 1.4만 + 이끼 2.3만 삼각형), 관통 0 · 안쪽 잎 0 · 막는 자리 0 · 빈 줄기 최대 1.20 · 잎 없는 메시 0. 미리보기 `i1_sw … i8_fence` (줄기 빨강) 로 창·문 비어 있음·드러난 줄기 없음 확인. Studio: 11/11, 범위 x −297..−68 · y 104.45..159.6 · z −2062..−1961, VL 2 = 겹침 0·지형 0·길 61/61 (덩굴은 충돌 꺼짐이라 VL 2 와 무관, 실제 검사는 Blender 줄). 담 밖 땅 높이 104.5 (Studio 로 잼).
- **⑤ 폐차·소품 끝 (2026-12-21)**: **새로 만든 것 없음** — 맵 것 `ServerStorage.Assets` 의 Wrecks·Kit12(벽 잔해 `WR_*`, 메시 하나·원점 가운데라 코드가 밑면 피벗 모델로 감쌈)·Kit13·Kit15·Kit16·Kit17. 코드 원본 `scripts/villa_props_place.lua` (자리 표 `ITEMS` 도 여기) → `upload_luau.py VillaPropsPlace` = **122181075185958** → Studio LoadAsset+loadstring (`_G.VP_STAGE` 0 지우기 / 1 배치 / 2 검사 / 없으면 배치+검사). 출력 `Workspace.Town2_Villa.Props` 38. **VL 1 뒤에는 villa_place → 덩굴 → 이것 순서로 다시.**
  - 자리: 폐차 3 = 북쪽 마당 주차 (해치 (−276, −2044.4)·세단 (−221, −2050.5)·픽업 (−87, −2045), 차가 커서(해치 23×13) 더 안 들어감). 북쪽 마당 = 분리수거장 옆 쏟아진 상자, 서쪽 동 현관 옆 피난 짐(가방·옷·드럼), 자전거 거치대 옆 타이어, 낮은 담 밑 드럼, 동쪽 동 현관 옆 더플백, 넘어진 수레. 놀이터 = 넘어진 유모차(긴 의자 남쪽). 남쪽 마당 = 무너진 모서리 동쪽 벽돌 더미·흩어짐, 정자 동쪽 판, 떨어진 베란다 둘레 옷·넘어진 의자·탄 드럼. 서쪽 담 밖 골목(x −304 연석 ~ −294 담, 가운데 비움) = 회벽 잔해·드럼·가방·수레. 북쪽 담 밖 보도 = 드럼·벽돌 흩어짐·고깔. 서쪽 동 옥상 북서 구석 = 생존자 야영(매트리스·침낭·드럼 난로+`CK_StoveTop` 같은 자리·깡통·궤짝·의자·배낭), 남쪽 난간벽 모래주머니, 옥탑방 옆 빗물 통. 동쪽 동 옥상 = 텃밭 옆 빗물 통·넘어진 의자.
  - 검사 (VP 2): 뜬 것 0 · 겹침 0 (소품·메시·덩굴 정밀 복사본 + 빌라 충돌 상자 + 둘레 쿼리 꺼진 것 켜서) · 비울 자리 17곳 막힘 0 (대문 길·담 틈→현관·두 현관·놀이터·정자·비탈 윗면·전망대 샛길·동쪽 담 바깥·베란다 계단 3·골목 가운데·옥상 계단 문 2·옥탑방 문·평상) · 새 길 8구간 (반지름 1.5, 골목 빼고 3 도) 통과. VL 2 = 겹침(밖) 0·지형 0·길 61/61.
  - 함정: 정밀 복사본끼리 겹침은 판정 여유가 약 0.15 라 옥상(메시 윗면 = 충돌 148.5)에 놓인 것이 다 겹침으로 나옴 → 검사 때 소품 복사본을 0.2 올림. `WR_*_Dust` 는 두께 0 (먼지 판) 이라 쓰지 말 것.
- **다음**: 빌라 끝. 사용자가 비탈·덩굴·소품을 보고 다른 말을 하면 `ramp_h` 한도, `villa_ivy.py` 의 climb/drape 줄, `villa_props_place.lua` 의 `ITEMS` 줄만 손봄. 다음 건물 = 무선 철탑.

### ⑦-24 물류 창고 (모두 끝 2026-12-21 — 내력은 기록 문서 ⑦-24)
- 출력 `Workspace.Town2_Warehouse` = Collision 400 · Mesh 81 · Ivy 11 · Props 50. 세우는 순서는 맨 위 "지금 상태". 다음 건물의 본보기: `warehouse_layout.py`·`_build.py`·`_textures.py`·`_mats.py`·`_place.*`·`_ivy*.py`·`_props_build.py`·`_props_place.*`.
- **새로 쓸 수 있는 소품**: `ServerStorage.Assets.Kit17` (`WP_*` 14가지: 팔레트·짐·손수레·철망 수레·철제 쓰레기 상자·전선 감개·고깔·타이어).
- 소품 함정: Kit15 `CK_StoveTop` 은 `DR_Burnt` (yaw + 180) 위에 얹는 것 (혼자 놓으면 3.5 뜸). `Town2_Props` 폐차·손상은 CanQuery 꺼짐 → 검사 때 잠깐 켤 것 (`warehouse_props_place.lua` 참고).
- `ROBLOX_API_KEY` 는 **2026-12-26 새로 넣어 다시 됨** (그룹 에셋 읽기·쓰기, 만료 날짜 없음. 60일 안 쓰면 꺼짐 → 열쇠 목록에서 스위치를 껐다 켜기). 또 401 이 나면 → `upload_luau.py ... --file` 로 rbxmx 만들고 MCP `open_cloud_invoke` (contentType `model/x-rbxm`, 새 버전 = PATCH `/assets/v1/assets/<ID>?updateMask=displayName`).

### ⑦-21 동쪽 램프 입구 (끝 2026-12-20, 사용자 "길이 너무 좁고 차선이 뚝 끊겨 있어")
- `scripts/town2_ramp_entry.lua` = 에셋 **115849198904349** (`_G.RN_STAGE` 0 되돌리기 / 1 / 2 검사). 새 조각 `Workspace.Town2_RampEntry`, 원래 자리 `ServerStorage.Town2_RampEntryStash`.
- 램프 시작 x 472 → **520.65** (그 서쪽은 y 0.6 평지, 기울기 8.3 → 10%, 꼭대기 x 760 그대로). 램프 면 = `0.6 + (x − 520.65) × 0.10027`. 입구 폭 22 → **37**, 벽 모서리와 보도 끝은 곡선, 노란·흰 선은 곡선으로 북쪽 길까지 이음, 횡단보도 x 477 → 517.
- 중앙선 = 바깥 연석과 보도 코의 가운데 (끝 x 490.5, 반지름 22 원 호 + 곧은 끝). 처음 타원은 사용자가 "약간 기울어졌다" 고 해서 바꿈. 정지선은 사용자가 지운 것으로 보여 넣지 않음.
- 폐차 O65·O70·113 은 오르는 차로로 비켜 세움 (113 은 램프 위에 0.4~2.1 떠 있던 것).
- 검사: 차 11.6×27 올라가는 최대 반지름 22 → 40, 폐차 있어도 내려오는 차로 통과, 길찾기 3/3, 선·손상 뜸 0, 0→1→0 같은 결과. 남은 겹침은 벽 밑단이 보도에 묻힌 것(정한 것)과 O67×O72.
- **`town2_east_ramp`·`town2_retaining_walls`·`town2_road_corners`·`town2_overpass_wrecks`/`place` 를 다시 돌리려면 먼저 RN 0, 끝나고 RN 1.**
- 남은 것 (이번 일 아님): 램프 꼭대기 참의 폐차 O72·O68 이 약 1.1~1.3 떠 있고 O72 는 승합 O67 과 앞이 겹침 (전부터).

### ⑦-22 언덕길 ↔ L1 서끝 굽이 펴기 (끝 2026-12-20, 사용자 "차선뿐만 아니라 차도도")
- **2026-12-23: 이 구간은 `town2_s_road.lua`(S자, 저장 622)로 다시 만듦 → 바닥_통일_계획.md 끝. HC·HJ 보다 SR 되돌리기가 먼저.** `scripts/town2_hill_curve.lua` = 에셋 **129332798002939** (`_G.HC_STAGE` 0 / 1 / 2). HJ(`town2_hill_join.lua`) 는 안 고치고 위에 얹음. 새 조각 `Workspace.Town2_HillCurve`, 보관 `ServerStorage.Town2_HillCurveStash` (Objects · 지형 TB).
- 남쪽 연석 S자 반지름 52.2 → **107.3** (x −522..−423.4), 남는 옛 차도는 보도로 덮음. 북쪽 안쪽 모서리 R 16 → **R 110 으로 벌어진 뒤 R 10** (계단 기둥 자리 그대로).
- 흰 선: 양쪽 연석 1.5 안쪽을 따라 이음 (옛 직선 토막 x −470..−422 치움). **노란 실선 두 줄** (±0.7, 폭 0.84 — 사용자 "점선이 아니라 실선"): 분리대 끝 (−446,−1536) → 굽이에서는 두 연석에서 같은 거리를 재서 한가운데 → 언덕길 전체 (`town2_hill_road.lua` PATH 와 같은 점) → L2 두 줄 시작 (−40,−2080). 길 밑 지형 잔디 → 흙 (잎이 차도를 뚫고 나왔음).
- 차선 닳게 (사용자 "약간 지워지게"): 흰 선 = Mid·End 조각 섞어 투명도 0.2~0.5 (9토막마다 0.72), 노란 선 = 노란 Mid·End 조각 0.15~0.42 (13토막마다 0.65). 원래 단색 점선 78개는 보관. 굽은 비탈은 차도 삼각판이 물결져 선이 묻힘 → 토막 안을 촘촘히 재서 올림. 토막을 아예 빼면 "끊겨" 보이니 빼지 말 것.
- **`town2_hill_join`·`town2_hill_road`·`town2_road_corners` 를 다시 돌리려면 먼저 HC 0, 끝나고 HC 1.** HJ 2 검사는 옛 모양 기준이라 HC 2 로 검사.

### ⑦-23 언덕길 위쪽 고가 입구 + 길 뚫은 잔디 (끝 2026-12-21 — 내력은 기록 문서 ⑦-23)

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
