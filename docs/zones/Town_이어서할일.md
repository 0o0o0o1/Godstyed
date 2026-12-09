# 마을(야외) — 이어서 할 일 (인수인계)

> **지금 상태 (2026-12-09)**: **0-19 새 마을 맵(Town2) 배치안 승인, 건물은 복제** (다음: 회색 파트 블록아웃, `scripts/town2_layout.py` 자료로). 그 전: 0-18 버스 차고지 메시·텍스처·덩굴 끝 (`Workspace.BusDepot`, place 저장 안 함). 0-6 남은 자리(철탑·남쪽 띠 4채)는 Town2 배치안에 포함.
> 공통 규칙·검사 도구(식생 규칙, `overlap_check`, 자리 예약 장부 `place_ledger`)는 **0-3 절**, 새 건물 이끼·덩굴 통일 규칙은 **0-6 절**.
> **끝난 절은 `Town_기록.md` 로 옮김** (같은 제목·번호 그대로: 0-17, 0-13, 0-12, 0-16, 0-15, 0-14, 0-11, 0-9, 0-8, 0-7, 0-5, 0-4, 0-2, 0. 진행 중: 병원 앞 구급차, 0. (제거됨, 기록) 컨테이너). 스크립트 주석의 "Town_이어서할일.md 0-xx" 가 여기 없으면 기록 문서에서 찾는다. 끝난 절은 앞으로도 기록 문서로 옮긴다.

## 0-19. 새 마을 맵 Town2 — 3단 언덕 도시 (2026-12-09, **배치안 승인 — 다음: 블록아웃**)
- 사용자 요청: 지금 맵이 너무 평평하고 도로·인도 경계가 이상하고 웅장하지 않음 → **기존 맵 옆에 새 맵**을 만들어 before/after 비교. 순서 = **바닥(지형) → 도로·보도 → 건물 → 잔해·폐차**. 건물은 보도에 꽉 채우지 말고 잔해 둘 자리를 남길 것. 고가도로·절벽 전망대로 높낮이.
- 사용자 결정: 위치 **북쪽** · 건물 **기존 전부 + 기획 건물** · 지형 **계단식 언덕 도시** · 땅 **Roblox 지형(절벽·비탈) + 메시 옹벽**, 바닥 판은 파트/메시.
- 조사: 기존 맵 북쪽 끝 z −378, 그 북쪽엔 지형·파트 없음(지형은 남쪽 운하 물만). 안개·Atmosphere 없음. **StreamingEnabled, 반지름 1024** → 새 맵 북쪽(L2)에서는 기존 맵이 스트리밍으로 안 보일 수 있음(플레이 때만, Studio 편집은 상관없음).
- 배치 자료·검사·그림: **`scripts/town2_layout.py`** (실행 → 겹침 검사, `docs/zones/images/town2_plan.svg`·`town2_section.svg`, `exports/town2_layout.json`). 현재 건물 29, 문제 0. 페이지: https://claude.ai/artifact/RswzaP5BccCSBnViNqH7xr
- 큰 틀: 영역 x −900..900, z −780..−2180 (기존과 402 띄움).
  - L0 시내 y 0.5 (z −780..−1468) → 옹벽 24 (−1468..−1500) → L1 테라스 y 24.5 (−1500..−1880) → 절벽 80 (−1880..−1940) → L2 언덕 위 y 104.5 (−1940..−2180). 동·서·북 바깥은 지형 산으로 막음(배경).
  - x 0 축 비움: 남쪽 입구 검문소 → 로터리 (0, −1160, 반지름 104) → 중앙 대계단 → 테라스 광장(오벨리스크) → 절벽 지그재그 계단 → 전망대 (0, −1925). 축 x −44..44 에 높은 건물 금지.
  - 길: 큰길 동서 z −1160 (차도 56 + 보도 20), 대로 x 0 (48+20), 서·동 길 x ±440, 옹벽 밑 북쪽 길 z −1436, L1 앞길 z −1536, L2 길 z −2080 (32+16). **보도와 건물 사이 잔해 띠 20**.
  - 고가도로 x 800..880: 남쪽 끝(z −790..−880) 끊김(기존 맵 쪽), 높이 40.5 로 z −1160 까지 → 8% 로 올라 z −1960 에서 L2 (104.5). 큰길로 내려오는 램프 반쯤 무너짐.
  - 오르내림: 중앙 대계단, 동쪽 도로 램프(북쪽 길 x 472→800), 서쪽 PG 비탈, 절벽 계단, 서쪽 언덕길(27%), 고가.
  - **묶음째 옮기는 것**: PG + 버스 차고지 + 철골 + 급수탑 = 기존 좌표 + (dx −864, dz −1210) (비탈 24 단차 그대로). 묘지 + 성당 + 추모 쉼터는 L2 (−420, −2050). 병원 본관은 옹벽·마당 없이 HospitalMain 만 L1.
- 사용자 결정 (2026-12-09): **배치안 이대로 블록아웃** · 건물은 **복제** (기존 맵 그대로 둠, 나중에 기존 맵 지우면 가벼워짐).
- 다음 할 일 (순서): ③ 새 세션에서 회색 파트 블록아웃 (`Workspace.Town2_Blockout`, 판·옹벽·절벽 덩어리·고가·길 띠·건물 상자) ④ 블록아웃 확인 후 지형(절벽·비탈) ⑤ 도로·보도 ⑥ 건물 ⑦ 잔해.

## 0-18. 카메라가 천장 뚫는 문제 (2026-12-09, **패키지에 넣음 — 사용자 게시 대기**)
- 증상: 건물 1층에서 마우스휠로 멀어지면 카메라가 천장을 뚫고 2층 바닥 윗면이 보임 (사무실·병원·카페·마트·소방서 등 대부분).
- 원인: 건물 메시 CanCollide 꺼짐 + 걷는 충돌은 투명 상자(`<건물>.Collision` / `Colliders` 폴더, 13개·4472개, 그룹 Default). 기본 카메라는 "충돌 켜짐 + 투명도 < 0.25" 만 벽으로 봐서 둘 다 무시. 이 게임은 PlayerModule 이 없음(엔진 카메라).
- 수정: Controllers 패키지에 `CameraOcclusionController` 추가 (원본 `scripts/packages/Controllers/CameraOcclusionController.lua`, 모든 place). Camera+2 순서에서 초점→카메라 사이를 Collision/Colliders 폴더만 대상으로 구 캐스트(반지름 0.4), 걸리면 카메라를 당기고 2 스터드 안이면 내 캐릭터를 흐리게.
- 시험: 마을 place 플레이, 사무실 1층 (-497, 4, 165)(천장 상자 아래면 16) — 고치기 전 카메라 높이 31 → 고친 뒤 15.6, 흔들림 없음, 화면 확인함. (시험은 클라이언트에 코드 직접 실행으로, 패키지 게시본 아님)
- 남은 일: 사용자가 신이 머물렀다 place 에서 **Controllers 패키지 게시**. 게시 후 다른 건물(병원 계단·좁은 복도)에서 카메라가 너무 자주 당겨지지 않는지 한 번 볼 것. 새 건물도 투명 충돌은 `Collision` 폴더에 넣으면 자동 적용.

## 0-18. 버스 차고지 (2026-12-09, **메시·텍스처·덩굴 끝 — 사용자 확인 후 place 저장**)
- 자리 조사: PG 건물 북쪽 빈 보도 x ~42..460, z −334..−278 (윗면 24.5, 평평). 북 = 연석 z −336 + 도로 z −362..−337 (x 336..364 교차로), 그 북쪽 보도 z −376..−364 다음 맵 끝(z −378). 남 = 테라스 z −278..−268 (24.5) → PG 북쪽 난간 z −267..−266 (윗면 37.7) → PG 옥상 36.5 (보스 자리). 서 = 철골 건물 울타리 x ≤ 98.
- 결정(사용자): **트인 철지붕 차고** (허리벽, 북쪽 = 버스 출입구 트임) + 동쪽 끝 2층 사무동 · **지붕 한 칸 주저앉음** (버스 한 대 깔림, 무너진 지붕판 = 땅→지붕 경사로) · **차고 지붕 ↔ PG 보스 옥상을 무너진 다리로 이음**.
- **블록아웃** `Workspace.BusDepot_Blockout` (Part 181, 충돌 있음, 폴더 Floor·Columns·Girders·Roof·RoofProps·Collapse·Buses·Walls·Shop·Office·OfficeProps·OutStair·Bridge). 원본 `scripts/busdepot_blockout.lua` (그대로 execute_luau → 지우고 다시 만듦). 좌표 전부 월드.
  - 차고 x 110..331, z −330..−282. 기둥 x 110,130,…,330 (칸 폭 20, 11칸) × z −330·−282 (가운데 기둥 없음 — 버스 지나감, 큰 보 z 방향 깊이 2, 밑면 36). 지붕판 38..**39.5**, 끝 턱 1.5 (다리 자리 x 268..280 비움). 채광창 구멍 칸 150·270·310 (x +8..−8, z −314..−298). 바닥 판 24.5..24.8.
  - 무너진 칸 x 210..230: 북쪽 기둥 둘 끊김(30.5·28), 큰 보 둘 기움, 남쪽 띠 z −286..−281 만 지붕 남음. 지붕판 경사로 = 땅 z −338 (낮은 끝 땅 속) → 39.5 z −286, 밑에 납작한 버스 `Bus_Crushed` (높이 6.2).
  - 버스 상자 10×11×37 (코 북쪽): x 140·180·280 칸 + 칸 300 에서 도로 쪽으로 반쯤 나온 것(6° 비뚤). 빈 칸 = 싸움 자리.
  - 벽: 서쪽·남쪽 허리벽 (윗면 31.5), 남쪽 뒷문 x 158..164·262..268 (→ 테라스). 정비 구역: 작업대 3·사물함·타이어·드럼·리프트 기둥 2 (칸 240).
  - 사무동 x 331..371, z −330..−290: 1층 24.8..38 (서 문 z −312..−306 → 차고, 북 문 x 345..351 → 보도), 2층 바닥 윗면 39.5 (= 차고 지붕), 2층 지붕 51. 안 계단(경사판, x 362..370, 1층 남 → 2층 북 z −318). 2층 서 문 → 차고 지붕, 동 문 z −328..−322 → **바깥 철계단** (x 371..378, 땅 z −284 → 꼭대기 발판 z −331..−319).
  - 다리 x 270..278: 차고 지붕 남쪽 끝 (z −281, 39.5) → 처진 판 (z −273, 37.4) → PG 난간 위 (37.7) → 잔해 경사 → PG 옥상 36.5 (z −260). 테라스에서 비계 기둥 2 + 가새로 받침.
  - 지붕 엄폐물: 환기 장치 3, 물탱크(받침 틀), 판넬 더미.
- 치운 것: 자리 안 `LotDressing` 21개 + `CityRoadNetwork.RoadDressing` 풀 2 → `ServerStorage.BusDepot_RemovedDressing` (각 OrigParent 속성에 원래 부모). 자리 표시 `[보조] 버스 차고지` 숨김.
- 검사: 블록아웃 ↔ 맵 겹침 — 보도·연석·도로·테라스 빼고 남은 것은 다리 끝이 PG 난간·옥상 위에 얹힌 것 2개뿐 (일부러). 길 찾기 `scripts/busdepot_pathtest.lua` (반지름 1.5, 높이 5, 점프 없음) **10/10**: 도로→차고 안, 도로→무너진 지붕판→지붕, 지붕→다리→PG 옥상, PG 옥상→다리→지붕, 보도→바깥 철계단→사무동 2층, 사무동 1층→안 계단→2층, 사무동 2층→지붕, 차고 안→남쪽 뒷문→테라스, 차고 안 서→동, 테라스 서→동(다리 밑). (경사판 끝은 바닥에 묻어 턱 없앰 — 처음엔 1~1.8 턱 때문에 NoPath.)
- **블록아웃 수정 (2026-12-09, 메시 세션)**: 예전 `Bus_Crushed`(상자 높이 6.2)가 무너진 지붕판 경사로 위로 최대 3.4 튀어나와 경사로 한가운데가 벽이었음 (길 찾기는 옆 띠로 지나가서 통과했었음). → `Bus_Crushed_Low`(24.8..27.15) + `Bus_Crushed_Wedge`(WedgePart, 높은 끝 남쪽, 윗면 = 지붕판 밑면 − 0.05, z −324.5..−287.5, x 215..225). Studio 블록아웃에도 바꿔 넣음. 길 찾기에 "무너진 지붕판 가운데 (x 220)" 추가(경사로 구간 길점 x 220 확인) → **11/11**.
- **Blender 메시 (2026-12-09)**: `scripts/busdepot_build.py` — `steelframe_build.py` exec(→ memorial → shopstrip 도우미), `build_busdepot(seed=18)` → `export_busdepot()` = `exports/BusDepot.fbx` + `BusDepot_centers.json`. 모델 1개 원점 **(220, 24.5, −306)**, Blender = (−lx, lz, ly). 검사 러너는 스크래치(아래 순서대로 다시 만들 것): CULL=False·SPLIT=False 로 빌드 → 메시 전부 join → `check_overlaps` / CULL=True 로 다시 빌드 → `check_coplanar` / SPLIT=True 로 빌드 → export.
  - 함수: `grid`(칸 격자: 바닥판·받침·허리벽+갓돌(깨진 곳 5)·사무동 벽/바닥/지붕/문/창 구멍, 기둥 H·강판 자리를 벽에서 뺌) · `windows`(창턱 + 유리 60% 깨짐) · `columns_bd`(강판+볼트+H 기둥, 끊긴 기둥 2) · `truss_girder`(위·아래 현+끝 기둥+세로재+사재, 큰 보 깊이 2, 폭 1.24) · `fallen_end`(무너진 칸 큰 보 2개는 끊긴 기둥 꼭대기에 얹힘 — 블록아웃 `GZ_*_Fallen` 은 땅까지라 다름, 충돌은 블록아웃 그대로) · `girders`(테두리 H 보) · `purlins`(ㄷ 도리 z −330..−282 4 간격, 보 위 0.06) · `roof`(골판 `corrugated` P 1.0 d 0.14, 꼭대기 = 39.5, 띠 4개 + 채광창 테두리 + 턱 + 무너진 칸 가장자리에 매달린 찢긴 판 4) · `collapse_bd`(경사로 골판 5 조각 + 같이 떨어진 도리 + 잔해 4 + 휜 도리) · `buses`(shopstrip `bus()` 를 `BusXf` 로 점·법선 변환: 로컬 앞 −x → 북, 문 → 동, yaw, 재질 바꿈) · `shop`(작업대 3·사물함(한 칸 열림)·타이어·드럼·리프트) · `office_in`(안 계단 디딤판 22 + 옆판 + 난간, 접수대·열쇠판·책상·선반) · `out_stair` · `bridge`(철판 2 + 밑 ㄷ 보 + 콘크리트 잔해 + 난간 + 비계 받침 2 + 가새) · `roof_props`(환기 3·물탱크·골판 더미). 지붕 위 물건 밑면 `RTP` = 39.56 (골판 꼭대기와 같은 면 겹침 피함).
  - 버스 5 (BurntBus 결 = 가로등 철 SA, 사용자 결정 "같은 결로 새로"): 140 불탐+바퀴 빠져 림으로 내려앉음(y −0.8) · 180 녹 · 280 녹2(초록 끼) · 300 불탐(반쯤 나옴, 6°) · 깔린 버스 (220, −306, yaw 0): `crush_fn` = z 에 대해 1차(코 0.20 → 꽁무니 1.0, 꺾이면 큰 면/작은 면이 어긋나 겹침 생김), 지붕판 밑면 − 0.08 아래. 유리는 녹 버스 둘만.
  - 결과: 45.5k 삼각형, 메시 23 (`BD_<재질>`, roof 는 roof·roof2 로 나뉨). 겹침 **0**, SAME **0**, HIDDEN 443 (버스 안 맞닿은 면·창턱 등 안 보이는 접촉, shopstrip 버스와 같은 성격).
  - 업로드: 그룹 597081155, 에셋 **101049670055383** (`BusDepot_Shell`). FBX 업로드는 스크래치 스크립트(`upload_images._req` + assetType Model).
  - **Studio 배치 끝**: `insert_asset` → `scripts/busdepot_place.lua` (가운데 표 C 포함, 임시 색·재질, 다시 실행 가능) → `Workspace.BusDepot` = 메시 23 (충돌·쿼리·터치 끔, 크기 Blender 와 같음 확인) + `Collision` (블록아웃 복제 182, 투명). 블록아웃은 `ServerStorage.BusDepot_Blockout`. 길 찾기 `busdepot_pathtest.lua` **11/11** (경사로 가운데 길점 x 220).
  - 맵 겹침 (EditableMesh 꼭짓점 4개마다 2.3만 점, 반지름 0.08, 보도·연석·도로 빼고): PG 만 — 다리 철판 끝이 PG 난간 윗면(37.7)에 얹힘(z −266.5..−266.2), 콘크리트 잔해 판이 PG 옥상에 최대 0.48 묻힘(z −265.8..−260.4). 일부러 그런 것, 그대로 둠.
- **텍스처 끝 (2026-12-09)**: `scripts/busdepot_textures_apply.lua` (execute_luau 그대로, 다시 실행 가능, SetWaypoint 포함) — 메시 15개에 맵 SA Clone, 새 PBR 없음. 금속 steel·roof·roof2·metal·drum·busburnt·busrust·busrust2 = `StreetLamp_metal` SA 80247272746742 + 파트 Plastic 흰색 + SA.Color (steel 0.86,0.72,0.58 · roof 0.78,0.78,0.80 · roof2 0.70,0.68,0.66 · metal 0.82,0.82,0.84 · drum 0.72,0.52,0.42 · busburnt 0.55,0.50,0.46 · busrust 0.86,0.66,0.52 · busrust2 0.72,0.80,0.66). conc·cap = `DS_stairs` SA 125301297105006. **block(허리벽) = 백화점 아랫벽 `DS_gwall` SA 115364150156490, owall = 사무실 빌딩 `Office_F1_ext` SA 98214285071476 (둘 다 사용자 선택)**. oroof = `Pharmacy_roof` SA 97917848968463, ofloor = `DS_floor` SA 110934929333158, wood = `Bench_wood` SA 74531779407728 (원본 파트 Material·Color 도 복사). 배치 색 그대로: dark·glass·char·lamp·paint·seat·rubber·box.
  - 확인 캡처 2장: 철 녹·골판·트러스·바닥 텍스처 로드됨. 사무동 벽은 가까이서 꽤 밋밋한 흰색(사무실 빌딩 결 그대로) — 사용자가 어둡게/결 바꾸길 원하면 owall SA.Color 만 낮추면 됨.
  - ✅ 자홍색 확인 (덩굴 세션): 텍스처 문제 아님 — `BuildingPlanMarkers.[보스] PG 옥상` 자리 표시 Part (보라 0.67,0.24,0.90, 투명 0.75, 180×1×110, y 37.05) 가 PG 옥상 위에 깔린 것. `PG_deck` SA 는 DS_stairs·BD_conc 와 맵 ID 똑같음. 그대로 둠 (보스 자리 정할 때 지우면 됨). 차고지 위 흰 선은 `[보조] 버스 차고지` 자리 표시의 SelectionBox (Part 는 투명 1) — 끝난 건물처럼 지울지 사용자에게 물을 것.
- **덩굴 (2026-12-09)** — 시청 결. 러너 `scripts/busdepot_ivy_ch.py` (`D:lender.exe -b --factory-startup --python scripts/busdepot_ivy_ch.py`, 약 1분, `--noexport` 로 검사만): busdepot_build(SPLIT False) → map_overgrowth → hospital_ivy_ch exec, `configure(...)`→`grow_site_ch(H, bands, seed)` 를 두 번 — 차고 `BusDepotGar` (W 221 D 48, cx 110 cz 24, H 15, 띠 [7.0] 허리벽 갓, seed 1801) · 사무동 `BusDepotOff` (W 40 D 40, cx −111 cz 16, H 26.5, 띠 [15.0], seed 1802). LPS_SCALE 0.7, door_tol·wall_tol 1.6 (트인 차고 — 기둥 사이·허리벽 위로 들어간 점 버림 → 기둥·허리벽·보 끝·사무동 벽에만).
  - NOGO (월드 상자, `nogo()` 를 덮어씀): 차고 안·사무동 안·둘 사이 틈, 무너진 지붕판 경사로 앞, 칸 300 반쯤 나온 버스, 남쪽 뒷문 2, 사무동 북문, 바깥 철계단+2층 동문, 다리·비계, 연석 너머(z < −335.3) 땅.
  - 정리: cut_nogo → cut_overlaps (잎 −503) → 땅 밑 (−38) → prune_bare_stems → 겹침 **0**.
  - 결과: 잎 **약 2천** (차고 1009 · 사무동 959, 잎 변 1.30·|Ny| 0.50·칸당 평균 12.5/14.8), 줄기 삼각형 3.8천, 땅 이끼 2. 메시 6 (`BusDepotGar/Off_I1_IvyLeaves/_IvyStems`, `_G_Moss`). 그룹 에셋 **101394661638422** (`exports/BusDepot_IvyCH.fbx`·`_centers.json`, 업로드 = 스크래치 `up_fbx.py` 방식: `upload_images._req` + assetType Model).
  - Studio: `scripts/busdepot_ivy_place.lua` (insert_asset 으로 `BusDepot_IvySrc` 넣은 뒤 그대로 execute_luau, 다시 실행 가능) → `Workspace.BusDepot.Ivy` 폴더 6개. 잎·줄기 = `ShopW_CH_I1_IvyLeaves/_IvyStems` Clone + ApplyMesh (잎 TextureID 77669247244330), 이끼 = `HospitalMain_A_Moss` SA. CFrame = (220, 24.5, −306) * 가운데. 충돌·쿼리·터치 끔.
  - 이끼 검사 (꼭짓점 아래로 레이): 뜬 점 0, 바닥판(24.8) 밑에 0.31 묻힌 점 31 (안 보임).
  - 확인 캡처 2장: 사무동 북·서 벽 오름·창 주변, 차고 북쪽 기둥·보 끝 감김 보임. 양은 철골 건물(911)보다 많고 카페(5.8천)보다 적음 — 더/덜 원하면 `SITES` 의 f(지금 자동 0.152·0.08) 를 바꿔 다시 굽고 같은 흐름 (업로드 → insert → place.lua 의 C 표 고쳐 실행).
- **다음 할 일**: 사용자 확인 (덩굴 양, `[보조] 버스 차고지` 자리 표시 지울지) → place 저장. 그다음 0-6 남은 자리 (무선 중계 철탑 → 남쪽 띠 4채).

## 0-10. 길모퉁이 카페 (2026-12-09, **Blender 완성·Studio 배치 — place 저장 안 함**)
- 순서(사용자): 병원 앞 보조 3개 끝 → **카페** 다음.
- 조사: 옛 주유소 자리 빈 보도 x 553..661 × z −177..−52 (윗면 0.5, 평평, 위에 아무것도 없음). 남 = 큰길(연석 z −40, 보도 z −52..−40), 동 = 보도 x 661..673 + 남북 교차로 x 674..726, 북 = 언덕 Terrace 벽 z ≈ −177 + Slope, 서 = 보도 x 540..552 + 고가도로(x 508..532). 자리 표시 120×80 (630, −105) 은 동쪽 길을 16 침범 → 안 씀(투명으로 숨김).
- 결정(사용자): **빈 땅 거의 다 씀** · **불탄 흔적** (1층 주방·바에서 불, 그을린 벽·탄 가구, 연기 자국, 건물은 서 있음) · **오래된 베이지 미장 카페** (맵 `Town_Plaster`, 아치 창, 아늑한 느낌) · **안 계단 + 바깥 철계단**으로 옥상 테라스.
- **블록아웃** `Workspace.Cafe_Blockout` (회색 Part 205, 충돌 있음, **place 저장 안 함**). 몸통 x 558..656, z −160..−58 (98×102), 바닥 윗면 0.8, 2층 바닥 16..16.8, 지붕 32..32.8, 난간벽 36. 바깥벽 두께 1.
  - 1층: 남쪽 창 5 (창턱 3.3, 위 12.8) + 정문 x 636..646 (높이 10), 동쪽 창 2 + 주방 뒷문 z −150..−144, 서쪽 창 2, 북쪽 뒷문 x 600..606 (창고 → 뒷마당) + 주방 작은 창. 홀(남쪽 반) — 창가 탁자·서쪽 부스·동쪽 탁자, 가운데 비움. 바 = 앞 z −112..−109 x 596..626 + 서쪽 꺾임, 뒤 선반(주방 벽). 주방 x 621..655, z −159..−121 (남벽 문 x 628..638 + 배식 창, 서벽 문). 창고 x 591..620, z −159..−131 (남·서 문).
  - **주방 위 2층 바닥이 불에 타 뚫림** x 630..648, z −152..−134 → 주방에서 **잔해 경사로** (x 635..643, z −128 → −152, 높이 0.8 → 16.8) 로 2층 로스터리에 올라감 (돌아 도는 동선).
  - 안 계단 서쪽: 1→2층 x 559..568 (z −150 → −122), 2층→옥상 x 568..576 (z −122 → −150), 옥상 계단실 x 566..578, z −152..−120 (북쪽 문).
  - 2층: 남쪽 라운지(소파 벽쪽, 가운데 비움), 북쪽 줄 벽 z −121 (문 3: 사무실 x 586..594, 로스터리 x 610..618, 불탄 구멍 x 632..642). 사무실 x 580..600 (서·동 문), 로스터리 x 601..655 (로스터 기계·자루 더미, 뚫린 바닥). 북벽 문 x 640..646 → 바깥 계단 참.
  - 옥상: 탁자·화분(남쪽 난간)·퍼걸러(x 585..645, z −92..−66)·물탱크·실외기, 북쪽 난간 틈 x 606..614 (바깥 계단 끝).
  - 바깥 철계단 (뒷마당 z −172..−160): 1단 z −172..−166 x 612 → 638 (0.5 → 16.8), 2층 참 x 638..648, 2단 z −166..−160 x 638 → 612 (16.8 → 32.8), 옥상 참 x 606..612.
  - 앞: 남쪽 창 위 천 차양 4 (y 12.8), 간판 띠 남·동 (y 13.8..15.8).
  - 검사: 다른 모델과 겹침 = 보도 윗면 맞닿음만. 길 찾기(반지름 1.5, 점프 없음) 전부 성공: 보도 → 홀, 홀 → 바 뒤·주방·창고, 주방 → 동쪽 문 밖, 창고 → 뒷마당, 홀 → 2층(안 계단) → 옥상, 주방 → 잔해 경사로 → 로스터리, 2층 → 사무실, 뒷마당 → 바깥 계단 → 2층·옥상 (바깥 계단 지나는 것 확인).
- **Blender** `scripts/cafe_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build 순서로 exec → `build_cafe(31)` → `grow_cafe(57, 10)` → `export_cafe()` (`exports/Cafe.fbx`·`_centers.json`·`_cols.txt`·`_ramps.txt`). **`blender -b --factory-startup --python <러너>` + timeout 으로** (러너는 위 exec 후 build·grow·export). 약 3.2만 삼각형 / 메시 34 (가장 큰 Cafe_wood 약 7.9k) + 덩굴 잎 579. 텍스처 `python scripts/cafe_textures.py [sign blade soot menu]` → `exports/textures/cafe/` (sign "COFFEE" 간판 띠, blade 둥근 컵 간판, menu 칠판, soot 2×2 그을음 아틀라스 RGBA).
  - 껍데기 = 약국과 같은 칸 격자. 아치 창 = 네모 구멍 + 따로 만든 스팬드럴·곡선 테. 주방 위 2층 바닥 구멍 B (판·장선 잔해 + 숯 경사판), 안 계단 2단, 옥상 계단실, 바깥 철계단 2단+참 2, 옥상 데크·퍼걸러, 차양 4 (멀쩡·찢김·멀쩡·탐), 덧창, 깨진 유리, 바·부스·소파·로스터·자루 등 소품(일부 탄 것). 블록아웃과 바뀐 자리 없음.
  - 검사: `check_coplanar(["Cafe"])` 남은 것은 그을음(벽에서 0.04)·작은 나무/숯 면(0.014~0.05)·아치 시작점 테뿐. BVH 겹침은 의도한 묻힘(소품 바닥 0.03, 유리 틀 0.1, 천장등)만. 덩굴은 바닥 아래에서 자라 주방 안에 생기던 것 → `z_start=(0.5,1.1)` + 건물 안 중심 면 지움.
- **Studio** `Workspace.Cafe` (그룹 에셋 **127316135997827**, PackageLink 지움). 메시 CFrame = 원점 (607, 0.5, −109) + `Cafe_centers.json`, 회전 없음, 메시 충돌 끔. 재질(맵 것만): ext Concrete + MV `Town_Plaster` (205,188,158), trim `Shop_trim`, plaster/ceil/rubble `Town_Plaster` (크림·밝은 색), roof `Town_RoofConc`, tile CeramicTiles + `Shop_WallTile_Weathered`, floor/stair WoodPlanks + `Shop_Wood_Boards`, kfloor `OfficeF_FloorTile`, wood/fascia `OfficeF_Wood`, steel `OfficeF_Stainless`, metal CorrodedMetal, char Wood (35,30,28), canvas Fabric 양면, glass 투명 0.55, sign/blade/menu TextureID (`exports/texture_ids.json` "Cafe"), 덩굴 잎 77669247244330 / 줄기 Wood + Tree_Bark. 충돌 `Cafe.Collision` = 상자 387 + 경사로 5 (주방 잔해, 안 계단 2, 바깥 계단 2 — 윗면 중심선에서 두께 1 아래로).
  - ⚠ **그을음**: MeshPart TextureID 는 알파를 투명으로 안 써서 짙은 사각형, SurfaceAppearance AlphaMode=Transparency 는 알파 0.5 에서 잘려 딱딱함 → `Cafe_soot` 메시는 Transparency 1 로 숨기고, EditableMesh 로 판 28장을 읽어 **판마다 투명 Part + `Texture`** (StudsPerTile/Offset 로 아틀라스 칸 고름, `Cafe.Soot`). 텍스처는 가장자리 번짐·최대 진하기 0.7 로 다시 구움 (2차 87567800192121).
  - 자리 표시 `[메인] 길모퉁이 카페` 지움 (SelectionBox 노란 선이 건물을 지나가 보였음). 블록아웃은 `ServerStorage.Blockouts` 로 옮김.
  - 길 찾기(반지름 2, 점프 가능) 8개 성공: 남쪽 길 → 홀·바 뒤, 홀 → 주방, 홀 → 2층(안 계단) → 옥상, 북쪽 길 → 바깥 계단 → 옥상, 주방 → 잔해 경사로 → 2층, 동쪽 길 → 홀.
  - 확인 캡처: 남쪽 정면(아치 창·차양·간판 "COFFEE"·돌출 간판·덧창, 문 위로 번지는 그을음), 주방(그을린 천장, 뚫린 바닥, 경사판) 좋음. 타일 MV 는 금 간 벽돌처럼 보임 — 맵 상가 것 그대로.
- **덩굴 많이 (2026-12-09, 사용자 "덩쿨 많이 추가" → "더 추가")**: 잎 579 → **약 2.4만 장** (메시 5개, 잎 메시당 삼각형 2만 한도 = 잎 약 4.9천 → `ivy_clumps(..., cap=4800)`), 줄기, 이끼 50.
  - 재현: build_cafe(31) → `grow_cafe4(58)` (= `grow_cafe2` 기본 줄 34·난간 28·띠 12·계단실 8·이끼 36+14 → `grow_cafe3` 덩어리 B·C (벽 아래쪽) → D (2층까지 큰 덩어리)·E (난간에서 늘어짐)). 덩어리 = 벽 한 점 둘레 ±4~5 안에서 줄 6~10개 (`ivy_clumps`). 각 단계에서 다른 메시와 겹치거나 건물 안에 든 면 지움.
  - 내보내기 `export_cafe_ivy(path, centers, prefixes)` — 덩굴 메시만. 그룹 에셋: A·B·C + 이끼 **70942049609711** (`Cafe_Ivy2.fbx` 2차), D·E **139819976077927** (`Cafe_Ivy4.fbx`). (A 만 있던 86588693351033 은 안 씀.) Studio 에서 같은 이름은 바꾸고 새 것은 추가, 재질은 `Cafe_IvyLeaves`(TextureID 77669247244330)·`Cafe_IvyStems` 에서 복사, 이끼는 `HospitalMain_A_Moss` 의 SA 복사 (CastShadow·CanQuery 끔). 위치 = 원점 + `*_centers.json`.
  - 확인 캡처: 남동·남서에서 1층 덩어리·2층까지 오른 줄·난간에서 늘어진 덩굴 무성함. 무게: 카페 덩굴만 삼각형 약 15만 (잎 약 9.6만 + 줄기 약 5.9만) — 느리면 E·D 부터 빼면 됨.
- **덩굴 4차 + 벽 살짝 어둡게 (2026-12-09, 사용자 "살짝 어둡게, 덩쿨 일직선 말고 수 조금 줄여 가로로 더 퍼지게")** — ⚠ 위 3차를 **대체**:
  - 벽: `Cafe_ext` (205,188,158) → **(178,162,136)**, `Cafe_trim` (196,186,166) → (170,160,142). 옛 색은 속성 `OldColor`.
  - 덩굴: `grow_cafe5(61)` — 전부 `climb_wide` (줄기가 S 자로 좌우 약 ±3 흔들리며 오르고, 걸음마다 14% 확률로 거의 가로인 옆 가지 2~7 스터드, 잎 걸음당 3장) + `wide_clumps`. A = 낱줄 (벽 24·난간 16·띠 6·계단실 5) + 이끼 50, B = 아래 덩어리 14, C = 2층까지 덩어리 13, D = 난간에서 늘어지는 덩어리 20. 잎 **약 1.38만** (3차 2.4만의 약 58%), 메시 9개 (`Cafe_IvyLeaves/Stems/Moss`, `Cafe_B/C/D_IvyLeaves/Stems`). 3차의 `Cafe_E_*` 는 없앰.
  - 그룹 에셋 **98871156560882** (`exports/Cafe_Ivy5.fbx`, `Cafe_Ivy5_centers.json`). Studio 에서 옛 덩굴 11개 지우고 9개 넣음 (재질은 옛 A 것 복사).
  - 확인 캡처: 남동 — 가지 친 덩굴이 옆으로 퍼짐, 벽 톤 살짝 내려감.
- **덩굴 5차 — 소방서(FireStationNE) 결 (2026-12-09, 사용자 "firestationNE 같은 느낌으로 다시" → "너무 촘촘, 밀도 줄이고 건물 전체에 퍼지게")** — ⚠ 4차를 **대체**:
  - 소방서 `FS_IvyLeaves0~3` 메시 분석: 같은 육각 잎·아틀라스·재질인데 잎이 약 1.35배 큼(삼각형 가운데 변 1.04 vs 4차 0.77), 벽에서 들려 기울어짐(|노멀 y| 평균 0.26 vs 0.08), 줄기 마디 길고 적음(1.54) — 모양은 거의 세로 줄 + 처마에서 늘어지는 커튼. 출처 스크립트는 저장소에 없음.
  - `scripts/cafe_build.py` 끝의 `leaf_fs`·`climb_fs`(곧은 세로 줄, 잎 1.15~1.75 기울기 ±1.0·벽에서 0.5~1.0, 줄기는 5 걸음마다 한 마디, 창 구멍은 9 걸음까지 건너뜀, 0.9 스터드 이하 띠는 넘고 차양은 못 넘음)·`fs_even`(네 벽을 따라 일정 간격으로 시작점) → **`grow_cafe7(81)`**: A 바닥에서 오르는 줄 29 + 이끼 50, B 처마 커튼 42, C 2층 띠 29(바로 밑이 차양으로 막힌 자리는 건너뜀)·계단실 4, D 2층까지 큰 줄 12. 잎은 걸음당 1~2장(`FS_LEAF` side 1.6, lift 0.25, extra 0.5). 잎 **약 4.6천** (4차 1.38만), 줄기 삼각형 약 7.2천. (`grow_cafe6` 은 중간판 — 촘촘해서 안 씀.)
  - 재현: 러너에서 build_cafe(31) → grow_cafe7(81) → `export_cafe_ivy(r"D:\god\exports\Cafe_Ivy7.fbx", r"D:\god\exports\Cafe_Ivy7_centers.json")`. 그룹 에셋 **134916520899800** (중간판 112238303924019·106237891451796·76799850331286 은 안 씀). 메시 이름은 4차와 같은 9개.
  - Studio: 4차 덩굴 9개는 **`ServerStorage.Cafe_Ivy5_Old`** 로 옮겨 둠(되돌리기용, 재질 원본). 새 것은 가져온 모델에서 **Clone** 해서 넣음 (⚠ 한 번은 꺼내 옮긴 메시가 나중에 통째로 사라졌음 — 원인 모름, Clone + PackageLink 지우고 SetWaypoint 하니 남음). 재질은 Old 의 잎(TextureID 77669247244330)·줄기·이끼 SA 복사, 위치 = 원점 + `Cafe_Ivy7_centers.json`.
  - 확인 캡처: 남동·북서 — 네 면 모두 처마에서 늘어진 줄·바닥에서 오른 줄이 고르게, 잎 사이 벽이 보임. **place 저장 안 함.**
  - **무작위 세로 늘어짐 추가 (사용자 "군데군데 랜덤으로 수직으로 자유롭게 내려가는 덩굴 조금 더")**: grow_cafe7(81) 뒤 **`grow_cafe7e(91)`** → `Cafe_E_IvyLeaves/Stems` 만 더함 (기존 9개는 같은 seed 로 똑같이 나옴 확인). 시작점 무작위(`fs_strands`): 처마 18 (길이 6~28), 2층 띠 8 (4~13), 2층 벽 중간 8 (3~10, 바로 밑 막힌 자리 건너뜀). 잎 약 1천 장(+22%). 내보내기 `export_cafe_ivy(r"D:\god\exports\Cafe_Ivy7E.fbx", r"D:\god\exports\Cafe_Ivy7E_centers.json", prefixes=["Cafe_E"])`, 그룹 에셋 **115247815011555**, 위치 = 원점 + 중심 (잎 0.1229, 20.3955, −0.2537 / 줄기 0.1157, 20.4314, −0.2688). 카페 덩굴 메시 11개. **place 저장 안 함.**
  - **같은 양 한 번 더 (사용자 "랜덤으로 방금만큼 더")**: `grow_cafe7e(97, "Cafe_F")` (E 다음에 부름, 함수에 prefix 인자 추가) → `Cafe_F_IvyLeaves/Stems`, 줄 34·잎 약 1.06천. `Cafe_Ivy7F.fbx`, 그룹 에셋 **139408106206170**, 중심 잎 (0.0512, 20.5221, 0.1269) / 줄기 (−0.0901, 20.6383, 0.2133). 카페 덩굴 메시 13개, 잎 합계 약 6.7천. **place 저장 안 함.**
- **덩굴 6차 — 병원과 같은 시청 결 (2026-12-09, 사용자 "cafe, FireStationNE, DeptStore, BK 방금 덩굴 모양대로")** — ⚠ 위 5차(소방서 결, I·B·C·D·E·F)를 **대체** (옥상 `Cafe_Moss` 는 그대로):
  - `scripts/hospital_ivy_ch.py` 를 건물 공통으로 바꿈: `configure(col, pfx, W, D, cx, cz, gy, nogo, canopy_floor, ray_out, door_check)` (설계 좌표 lx 0..W 동, lz 0..D 북·남쪽 면 0, ly 땅 0, Blender = (cx−lx, cz−lz, gy+ly)) → `grow_site_ch(H, bands, seed)` (병원 구성을 바깥벽 넓이 비율 f 로 줄임, 문·트인 곳 앞엔 덤불·늘어짐 안 둠) → `ivy_stats()` → `export_hospital_ivy(path, centers)`. 병원 `grow_hospital_ch` 는 그대로(재현 같음).
  - 카페: 러너에서 build_cafe(31) 뒤 map_overgrowth·hospital_ivy_ch exec → `configure("Cafe","Cafe",98,102,49,51,0,NG,None,8,True)` (NG = 남쪽 차양 4개 y 10.6~14 바깥 4.8, 정문·동문·북문·2층 북문 앞) → `grow_site_ch(35.5, [16.6], 311)`. 잎 **약 5.8천** (f 0.268), 잎 변 1.31·|Ny| 0.54·칸당 21.4·15·52·땅 13% (시청 20.3·10·49·14%). 삼각형 잎 2.3만 + 줄기 0.9만.
  - 그룹 에셋 **94672009066960** (`exports/Cafe_IvyCH.fbx`) → `Cafe_I1·I2_IvyLeaves/Stems` + `Cafe_G_Moss`(땅 이끼, 병원 G_Moss 의 SA). 재질은 병원 I1 것 복사. 5차 덩굴 12개는 **`ServerStorage.Cafe_Ivy7_Old`**. **place 저장 안 함.**
- **카페 덩굴 6차 2판 (2026-12-09, 사용자 "카페 덩굴은 다른 거 같아, 제대로")** — 원인: 카페는 낮아서(높이 35.5) 자동 비율 f 가 0.268 → 큰 덩어리 2개뿐, 가는 줄만 보임. 잎 면 방향은 다른 건물과 같음(EditableMesh 로 확인), 잎이 어두워 보인 건 해 반대쪽(그늘) 면이라서 — 소방서도 같은 방향에선 똑같이 어두움.
  - `scripts/cafe_ivy_ch.py` = 1판 러너에 `LPS_SCALE = 0.55` + `grow_site_ch(35.5, [16.6], 313, f=0.46)` (백화점과 같은 식). 잎 **약 7.7천** (1판 5.8천), 칸당 23.2/14/56, 땅 19%. 메시 I1·I2 + G_Moss (I3 없음).
  - 그룹 에셋 **74362141314957** (`exports/Cafe_IvyCH2.fbx`) → `Workspace.Cafe` 의 `Cafe_I1/I2_IvyLeaves/Stems`·`Cafe_G_Moss` 에 `ApplyMesh` + Size 맞춤 + 잎 TextureID 다시, 위치 = 원점 (607, 0.5, −109) + `Cafe_IvyCH2_centers.json`. 1판은 **`ServerStorage.Cafe_IvyCH1_Old`**. 사용자 "저장해줘" → **place 저장 버전 167**.
- **덩굴 6차 이어서 — FireStationNE·DeptStore·BK 도 같은 시청 결 (2026-12-09)** — 카페 다음 나머지 셋 끝:
  - 맵 건물이라 Blender 원본이 없음 → Studio 에서 메시를 EditableMesh 로 읽어 월드 좌표 OBJ 로 받음 (`exports/geo/FS·DS·BK.obj`, 받는 법은 `scripts/map_bldg_geo.py` 머리말 — Studio HTTP 는 막혀 있고, 오른쪽 클릭 메뉴는 캡처에 안 잡혀 "선택 항목 내보내기" 못 씀, `.obj로 내보내기` 는 place 전체라 안 씀).
  - `hospital_ivy_ch.py` `configure` 에 `door_tol`·`wall_tol`(면 선보다 깊은 벽 점 버림)·`tmp_ground`(받침 위 건물은 False) 추가 — 기본값은 예전과 같음(카페·병원 재현 그대로). `ivy_stats` 땅 비율은 GY 기준으로.
  - 러너 `scripts/map_bldg_ivy_ch.py` (설정 표 SITES): FS W104 D96 (북쪽 계단탑 포함, 본벽은 26 안쪽) ray_out·wall_tol·door_tol 30, H 53, 띠 22.5·36, seed 411 / DS W70 D125 H 84, 띠 19.9·39.9·59.9, wall_tol 16, **f 0.45 + LPS_SCALE 0.55** (높고 좁아 칸당 잎이 37 로 몰려서), seed 511 / BK 받침 위 GY 4.45, W140 D72 H 52, 띠 24, tmp_ground False, seed 611.
  - 결과(잎·칸당 평균/가운데/상위10%·땅): FS 7.5천 21.0/13/56/12%, DS 12.4천 23.5/16/58/9%, BK 11.5천 21.6/14/53 (시청 20.3/10/49/14%, 카페 21.4/15/52/13%). 잎 변 1.31·|Ny| 0.54~0.55.
  - 그룹 에셋 FS **123992985603080** · DS **77695721993646** · BK **102273585176790** → 각 건물 모델(`FireStationNE`, `DeptStore`, `PlazaBuildings`) 안에 `<키>_CH_I*_IvyLeaves/Stems` + `<키>_CH_G_Moss`. 위치 = centers 그대로(월드), 회전 없음. 재질은 카페 I1 잎·줄기·G_Moss 를 Clone + `ApplyMesh` (⚠ ApplyMesh 는 Size 를 안 바꿈 → Size = MeshSize 로 다시 맞춤, 잎 TextureID 다시 넣음). 옛 덩굴(잎·줄기)은 **`ServerStorage.FS_Ivy_Old`·`DS_Ivy_Old`·`BK_Ivy_Old`**, 옥상 `*_Moss` 는 그대로.
  - 확인 캡처: 세 건물 모두 벽에 붙음, 소방서 차고 앞·BK 받침 위 이끼 정상. 사용자 "저장해줘" → **place 저장 버전 166** (그동안 저장 안 했던 카페 6차 덩굴·약국 벽·마트 주차장 등도 함께 저장됨).
- **약국 바깥벽 밝게 (2026-12-09, 사용자 "조금 밝게")**: 공용 콘크리트 SA(125301297105006)는 텍스처 자체가 어두워 색으로 못 밝힘 → `Pharmacy_ext` 의 SA 빼고 Concrete + MV `Town_Plaster` + 색 (150,145,136) (병원 미장과 같은 맵 재질). 옛 SA ID 는 속성 `OldExtSA` 에 남김. 확인 캡처: 검정 → 중간 회색. **place 저장 안 함.**

## 0-6. 빈자리 다시 채우기 기획 (2026-12-08, **배치 확정** — 다음: 병원 본관부터 하나씩 결정 → 블록아웃 → Blender)
- **사용자가 일부러 지운 것 (2026-12-08 확인)**: 병원 본관(옹벽·계단·YardGround 만 남음), 아파트 ApartmentsW, E블록, 주유소, 병원 차양·구급차 2대, 상가 줄 ShopRow 모델. 아래 1장 표·칸 지도는 지우기 전 기록 — **새 기획은 지금 맵을 다시 조사해서** 할 것. 남은 것: 성당, 소방서, 고가도로(x 500..540, z −369..−39), 시청·백화점·광장 건물·PG/PS/CC, 남쪽 띠 차·나무.
- 필수 메인 건물 4채 = 이미 디자인한 몬스터의 집. **안에서 싸우므로 크게** (층 높이 16): 병원↔병동 환자(WardPatient), 카페↔화상 입은 바리스타(ScaldedBarista), 마트↔창고 거한(StockroomBrute), 사무실↔야근 망자(OvertimeHusk — 모델 `Assets.Enemies.OfficeHusk`).
- **보스 자리 = PG_Building (사용자 결정)**. **옥상 데크에서 싸움 (사용자 확인 2026-12-08)** — x 120..300, z −265..−155, 바닥 y 36.5, 약 180×110. PG 데크 층: y 12·24(언덕 쪽 바닥)·36(옥상).
- 작업 방식(사용자 2026-12-08): **선택사항·질문이 있으면 계속 물어볼 것.**
- **이끼·덩굴 통일 (사용자 2026-12-08)**: 새 건물 전부 맵 기존 건물과 같은 것만 — 조사 결과 시청·PG·PS·CC·소방서·성당·영묘·버스 등 전부 같은 세트: 잎 `*_IvyLeaves` TextureID 77669247244330 (Plastic), 이끼 `*_Moss` SA 88648852029370, 줄기 `*_IvyStems` Wood + MV Tree_Bark (149,140,130). → Blender `scripts/map_overgrowth.py` 의 `Grower` 로만 만든다 (`OvergrowthTool`·`ShopRoadKit` 숲 소품 쓰지 않음).
- 작업 방식 추가(사용자 2026-12-08): **추천이 확실하면 추천대로 만들고 보고, 애매한 것만 질문.**
- 병원 본관 결정: **일부만 무너짐** — **남동 모서리(로터리 쪽) 3~4층 + 지붕**이 무너지고 잔해 경사로가 바깥 → 2층.
- **병원 본관 블록아웃** `Workspace.HospitalMain_Blockout` (부품 약 1,000, 회색 Part, 충돌 있음, place 저장 안 함). 로컬 원점 = 월드 (−666, 0.5, −110), lx 동쪽 +, lz 북쪽(월드 −z) +. 260×130, 층 높이 16 × 4층, 지붕 y 64(+난간 3).
  - 평면(층마다 같음): 앞 방 lz 0..40 (폭 20, 창 쪽) · 앞 복도 lz 40..54 · 가운데 덩어리 lz 54..86 (서쪽 계단실 lx 14..40, 동쪽 계단실 lx 220..246, 가로 통로 lx 54..68·192..206, 간호사실 트임 lx 120..140, 고장 난 엘리베이터 통 lx 140..152) · 뒤 복도 lz 86..100 · 뒤 방 lz 100..130. 복도 두 줄이 양 끝(lx 0..14, 246..260)과 가로 통로로 이어져 **돌아 도는 동선**.
  - 1층: 앞쪽 lx 80..260 트임 = 로비(정문 lx 120..140) + 응급실(구급차 입구 lx 200..220), 뒷문 lx 120..140. 3층 뒤 방은 40 폭(수술실).
  - 계단: 한 층에 한 번 꺾지 않고 오르는 긴 경사(lz 56↔84, 층마다 방향 바뀜). 서쪽은 옥상까지, 동쪽은 4층까지.
  - 무너짐: lx 200..260, lz 0..50 의 3·4층 바닥·지붕·바깥벽 없음, 3층 높이에 들쭉날쭉한 벽 남김 + 2층 위 잔해 10. 동쪽 2층 벽 lz 0..40 깨짐 → **잔해 경사로**(폭 30, 월드 x −370 → −406, z −135, 땅 → 2층). 경사로 끝을 병원 부지 동쪽 옹벽(x −365)에 안 닿게 줄임.
  - 겹침: 월드 구조물과 없음. 위치 표시 `[메인] 병원 본관` 은 투명으로 숨김.
- **병원 본관 Blender 완성 → Studio 배치 (2026-12-08)** `Workspace.HospitalMain` (그룹 에셋 **131732159853104**, 블록아웃은 지움, **place 저장 안 함 — 사용자 확인 후 저장**).
  - 사용자 지시: "메시가 겹치거나 딱 붙어 어색하게 보이지 않게 Blender 에서부터 확인". → **칸(격자) 방식**으로 새로 만듦: 상자 더하기/빼기 → 칸 채움 배열 → 찬 칸과 빈 칸 경계면만 면으로 냄 ⇒ 안쪽 면·같은 평면에 붙은 면이 구조상 생길 수 없음. 같은 방향 면은 길게 합치고, T자 이음은 점을 넣어 메움(틈 없음).
  - 생성: `scripts/hospital_main_build.py` (`build_hospital(seed=11)`, 껍데기 27 객체 약 29.1k 삼각형, `colliders()`), `scripts/hospital_main_detail.py` (`build_detail(seed=5)` 잔해·떨어진 3층 슬래브 경사로·철근). 덩굴은 `map_overgrowth.Grower` 두 번(A seed 41 이끼 있음, B seed 77 이끼 없음 — 이끼 두 겹 겹침 방지).
  - 검사: `scripts/coplanar_check.py` `check_coplanar(["HospitalMain"])` → SAME(깜빡임) 0 / HIDDEN(붙은 면) 0. 땅 위 열린 모서리 0(물샐틈없음). 잔해·철근은 비스듬히 박힘만 있음(깜빡임 없음). `overlap_check.py` 는 열린 격자면에서 거짓 경보가 나니 이 모델엔 안 씀. 이 PC Blender 는 look·Workbench 가 빈 그림 → `scripts/hm_shot.py` (Cycles CPU)로 확인.
  - 바뀐 점(추천대로 정함): 복도 폭 14 → **16**. 침대·커튼·책상 등 안 소품과 유리 조각은 **다음 단계**.
  - 좌표: 모델 원점 월드 (−536, 0.5, −175), 회전 없음. Roblox 로컬 = (lx−130, ly, 65−lz), Blender = (−x, z, y).
  - 재질(맵 것만): `_ext`·`_roof`·`Rubble` = 시청 CH_Dome SA, `_trim` = CH_Trim SA, `_floor` = PS_floor SA, `_plaster` = Concrete + MV Town_Plaster (196,190,176), `_metal` Metal (70,72,74), `_sign` 빨간 십자 SmoothPlastic (140,44,38), `Rebar` 녹 Metal. 덩굴·이끼·줄기는 CityHall/성당 것과 같은 설정.
  - 충돌: 메시는 전부 CanCollide 꺼짐. `HospitalMain.Collision` 투명 Part 759 (상자 750 + 계단 경사 7 + 바깥 잔해 경사로·슬래브 경사로 2). 자료 `exports/HospitalMain_cols.txt` (Blender `colliders()` 로 다시 만들 수 있음).
  - Studio 확인 화면: 깜빡임·틈 안 보임. **플레이 테스트 통과 (2026-12-08)**: 바깥 잔해 경사로 → 2층, 떨어진 슬래브 → 3층, 서쪽 계단 1층 → 옥상, 동쪽 계단 1층 → 4층 모두 자동 이동으로 올라감.
  - **덩굴 추가 (사용자 "적당한 선에서 늘려줘")**: `Grower("HospitalMain_C", col, 123)` — 이끼 겹침 막으려고 A_Moss 원판(11점씩 중심+테)을 `g.mosses` 에 먼저 넣음. ivy_walls(16,(10,30)) · ivy_walls(10,(4,12),z_start=(32.5,33.5)) · ivy_hang(10,(63.5,65.5),(4,12)) · ivy_hang(8,(31.5,32.5),(2,6)) · moss_tops(40). 잎 2,262 추가(전체 5,340 → 7,602, 약 +40%). 따로 올린 그룹 에셋 **122023879357785** (`HospitalMain_Ivy2`) → 3개 MeshPart 를 `HospitalMain` 안으로 옮김. 위치 = 원점 + Blender 경계 중심 (−bx, bz, by) (B 잎으로 맞는지 확인함), 재질은 A 것 복사.
  - **덩굴 시청 결로 다시 (2026-12-09, 사용자 "city hall 덩굴을 분석해서 그런 분위기가 100% 일치하도록")** — ⚠ 위 A·B·C 덩굴(잎·줄기 6개)을 **대체** (옥상 이끼 A_Moss·C_Moss 는 그대로):
    - 시청 `CH_IvyLeaves0~5`(메시 크기 0.0901 배 보정) 분석: 같은 육각 잎·아틀라스, 잎 변 1.32, |노멀 y| 0.53, 줄기 마디 1.55, 잎 약 2.4만 / 168×96 높이 72, 6 스터드 칸당 평균 20.3·가운데 10·상위10% 49, 땅 2.5 아래 14%, 넓은 덩어리 + 층 띠 따라 가로로 걸친 줄 + 기둥 감기 + 벽 밑 덤불 + 땅 이끼.
    - `scripts/hospital_ivy_ch.py` `grow_hospital_ch(201)` → `ivy_stats()` → `export_hospital_ivy()` (`exports/HospitalMain_IvyCH.fbx`·`_centers.json`). 재현: hospital_main_build exec → build_hospital(11) → hospital_main_detail exec → build_detail(5) → map_overgrowth exec → 이 파일 exec. 구성: 큰 덩어리 9 · 모서리 4 · 필라스터 감기 · 층 띠/처마 가로 줄(늘어짐 35%) · 무작위 늘어짐 75 · 낱줄 75 · 벽 밑 덤불 105 · 땅 이끼 70 (임시 땅 판, 병원 이끼 아틀라스 UV). 줄은 S 자로 흔들리며 7% 확률로 옆 가지. 차양 판·기둥·문 앞(`NOGO`)엔 잎·줄기 없음, 차양 밑 땅엔 덤불·이끼 없음.
    - 결과 수치 (시청 대비): 잎 **약 2.78만**, 잎 변 1.31 (1.32), |Ny| 0.55 (0.53), 칸당 19.6·11·50 (20.3·10·49), 땅 가까이 11% (14%). 삼각형 잎 11.1만 + 줄기 4.3만 (무거움 — 느리면 `LPS_SCALE`·`branch_p` 를 줄일 것).
    - 중간판: 처음엔 곧은 세로 줄만이라 기둥처럼 보임 → 흔들림·옆 가지·가로 줄 늘림. 1판 에셋 112623080179594 은 안 씀.
    - Studio: 그룹 에셋 **104839549508872** → `HospitalMain_I1~I7_IvyLeaves/_IvyStems` + `HospitalMain_G_Moss` (15 메시, 위치 = 원점 (−536, 0.5, −175) + 중심). 옛 A·B·C 잎·줄기 6개는 **`ServerStorage.HospitalIvy_Old`** (재질 원본: 잎 TextureID 77669247244330, 줄기 Wood + Tree_Bark, 줄기 CastShadow 켬 — 시청과 같게). 땅 이끼는 `HospitalMain_A_Moss` 의 SA(이끼 아틀라스, Transparency) 복사.
    - 확인 캡처: 서쪽 모서리·정면 — 넓게 번진 덩어리, 띠 따라 걸친 줄, 벽 밑 덤불. **place 저장 안 함.**
  - **병원 전용 텍스처 + 안 소품 (2026-12-08, 사용자 "소품 다 만들고 병원 전용 텍스처도 만들어서 퀄리티를 높여줘, 너무 단순해")**
    - 텍스처: `scripts/hospital_textures.py` (명령줄 python, `python scripts/hospital_textures.py [wall ceil floor ext roof]` → `exports/textures/hospital/*_{Color,Normal,Roughness}.png`, 1024, 이음매 없음). 벽 = 걸레받이(높이 1~1.5)·청록 아래 페인트(~5.2)·띠·크림 위, 물 흐른 자국·벗겨짐·곰팡이·금. 천장 = 2×4 텍스 + T바, 얼룩, 빠진 칸 2·깨진 칸 2. 바닥 = 2×2 비닐 타일(크림 + 초록 섞임), 깨진 모서리·때. 바깥 = 20×16 (창 한 칸) 흰 미장, 창 밑 빗물 자국·줄눈·떨어진 곳. 지붕 = 방수 시트 이음·덧댐·물웅덩이 자국. 그룹 소유 업로드, ID 는 `exports/texture_ids.json` "HospitalMain".
    - **옥상 이끼 원판 → 자연스러운 덩어리 완료 (2026-12-08)**: `scripts/hospital_moss_uv.py` (Blender 에서 `exports/HospitalMain.fbx`·`HospitalMain_Ivy2.fbx` 를 불러 Moss 객체만 UV 바꿈 → `exports/HospitalMain_Moss2.fbx`, 그룹 에셋 **127493153208441**). 크기가 같아 Studio 두 Moss MeshPart 에 `ApplyMesh` 만 함(위치 그대로), SA = 이끼 아틀라스 3장(`texture_ids.json` moss_*), AlphaMode **Transparency**. 확인 캡처: 원 테두리 안 보이고 덩어리 모양. **place 저장 안 함.** 아래는 당시 기록.
    - (기록) 옥상 이끼 원판(동그라미) 자연스럽게 — 원인: `moss_tops` 가 10각 원판 + 공용 이끼 SA(88648852029370, 알파 없음, AlphaMode Overlay)라 원 테두리가 그대로 보임. 새 `hospital_textures.py moss()` → `exports/textures/hospital/moss_*.png` (2×2 아틀라스, 들쭉날쭉한 덩어리 + 알파, 원판 UV 반지름 = 칸의 0.44 → 칸 가운데 (0.25/0.75) 기준 반지름 0.22 안에 들어감). **남은 일**: Blender 에서 `HospitalMain_A_Moss`(원판 60)·`HospitalMain_C_Moss`(40) UV 를 원판(연결 덩어리)마다 uv' = 칸중심 + 회전(θ)·뒤집기·(uv−0.5)×0.5 로 바꿔 내보내기 → 텍스처 3장 그룹 업로드 → Studio 두 Moss MeshPart 교체, SA AlphaMode=**Transparency**, 화면 확인. 원판 모양(위치·높이 +0.04)은 그대로라 겹침 검사 결과 같음.
    - **지붕 반복 고침** (사용자 "옥상 텍스처 반복이 티 남, 바닥은 반복돼도 티 안 남"): 지붕 타일 16 → **32×32 스터드** (Roblox 는 1024 넘는 이미지를 줄이므로 한 장 크게는 안 함). 바닥처럼 규칙 구조로 다시 그림 — 4 스터드 폭 방수 시트 띠(띠마다 톤 조금씩, 끝 겹침 자리 엇갈림), 큰 웅덩이·눈에 띄는 덧댐은 빼고 작은 젖은 자국·옅은 덧댐 3개만. `hospital_main_build.py` UVS `HM_roof` (32, 32) → 지붕 메시만 다시 내보냄 `exports/HospitalMain_Roof3.fbx` (그룹 에셋 **139719978097663**, 중심 그대로 (0, 65, 0)) → Studio `HospitalMain_F5_roof` 교체. 확인 캡처: 반복 안 보임. (옥상 이끼 원판은 위 항목에서 이끼 아틀라스로 고침.)
    - 벽은 Studio 에서 보니 위쪽 회색 벗겨짐이 스티커처럼 보여서 위쪽(크림) 벗겨짐 줄이고 미장색을 크림 쪽으로, 금 색 연하게 → 다시 올림(`wall` 2판).
    - 껍데기 다시 굽기: `hospital_main_build.py` 에 `HM_ceil`(천장 = 아래 보는 미장 면) 재질 추가, UV 크기 재질별 (su, sv) (바깥 20×16, 나머지 16). 벽 UV v = 높이/16 을 층마다 맞춤 → 걸레받이가 늘 바닥에. `build_hospital` 은 `HospitalMain_F*` 만 지움(덩굴·잔해 유지). 31 객체 29.1k 삼각형. 그룹 에셋 **102160224704083** (Shell2).
    - 소품: `scripts/hospital_props.py` `build_props(seed=7)` → 컬렉션 `HospitalProps` (층×재질 47 객체, 소품 533개, 80.9k 삼각형). 병실(침대·협탁·링거대·커튼), 진료실·사무실(책상·의자·모니터·서류장), 수술실·창고·검사실(수술대·선반·카트·상자), 간호사실·기록실·린넨실, 로비(대기 의자 줄·접수대·휠체어·응급 칸 들것+커튼), 복도(휠체어·들것·카트), 바닥 종이·깨진 타일·유리 조각. 문 앞·복도 가운데는 비움(발자국 겹침 검사). 그룹 에셋 **111646710181561**.
    - 소품 재질은 Roblox 기본 재질 + 색 (metal/paint Metal, fabric/sheet/curtain Fabric, wood, dark/seat/paper SmoothPlastic, glass 0.35 투명, box Cardboard, tile Concrete). curtain·sheet·paper 양면, paper·tile·glass 는 CanQuery·그림자 끔. 따로 텍스처 안 만듦(작은 물체라 기본 재질이 충분, 텍스처 수 절약).
    - 겹침: `check_coplanar(["HospitalMain","HospitalProps"])` → HIDDEN 0, 껍데기와 맞닿은 면 0 (소품은 바닥에 0.03 박음). 남은 SAME 은 같은 색 천 매트리스 옆면끼리라 보이지 않음.
    - 충돌: 소품마다 AABB(높이 0.92배) 투명 Part `PropBox` 478개를 `HospitalMain.Collision` 에 (`exports/HospitalProps_cols.txt`). 종이·유리 조각은 충돌 없음.
    - Studio: `HospitalMain` 안 옛 `HospitalMain_F*` 지우고 Shell2 로 교체 + `HospitalMain.Props` 모델. 확인 캡처(병실·로비·바깥): 텍스처 방향 맞음(걸레받이 아래, 빗물 자국 창 밑으로), 깜빡임 없음. **플레이 이동 확인**: 로비 → 1층 병실·뒤쪽 사무실·동쪽 응급실, 계단 → 2층 병실 모두 도착. 전리품은 레이드 서비스가 뿌리므로 따로 안 놓음. **place 저장 안 함.**
  - **작은 방 합치기 + 방마다 다른 소품 (2026-12-08, 사용자 "작은 방 2~3개를 합쳐 크게, 방마다 똑같은 느낌 안 들게, 소품이 전투에 방해 안 되게")**
    - 껍데기: `hospital_main_build.py` `FRONT_WALLS`·`BACK_WALLS` 고정 표로 칸막이 40개 뺌 (rng 순서 그대로 → 바깥벽·창·무너짐·계단 부재가 예전과 완전히 같은 것 확인). 2층 이상 앞쪽 x ≥ 180(무너진 쪽·경사로 입구)은 그대로. 방문은 예전 것 전부 유지 + 3층 뒤 동쪽 끝 방 문 하나 추가(예전엔 문 없던 칸). 덩굴이 빠진 벽에 붙은 곳 없음 확인.
    - 바뀐 메시 13개만 다시 올림(층별 floor·ceil·plaster + F3_trim): 그룹 에셋 **91514694835325** (Shell3), 중심 `exports/HospitalMain_v3_centers.json`.
    - 방 테마 (앞 = 창 남쪽, 뒤 = 북쪽): 1층 앞 사무실·영상의학실(CT) / 뒤 약제실·영안실·물품 하역실(뒷문 통로 비움)·창고·검사실·직원 휴게실 · 2층 앞 다인 병실·물리치료실·직원 휴게실·창가 칸막이 병실 / 뒤 진료실·약제실·창고·뒤쪽 병실·검사실 · 3층 앞 중환자실·격리 병실·다인 병실·사무실 / 뒤 수술실·큰 수술실(수술대 2)·수술 준비실·수술실·뒤쪽 병실 · 4층 앞 회의실·원장실·생존자 은신처·창가 칸막이 병실 / 뒤 창고·사무실·직원 휴게실·린넨실·진료실·창고. 같은 테마도 좌우 뒤집기·rng 로 배치가 다름.
    - 소품: `hospital_props.py` — 새 소품 탁자·자판기·CT·영안실 냉장 칸·바닥 매트·평행봉·병풍·세면대·소파·린넨 선반·게시판/화이트보드. 테마별 함수 `r_*` + 남은 벽에 테마 소품 무리 `dress()`. 642개, 80.2k 삼각형(가장 큰 객체 10.2k), 그룹 에셋 **89177755036847** (Props 2판).
    - **전투 규칙**: 단단한 소품은 벽에 붙임, 방 가운데(앞 방 v 5~31 / 뒤 방 v 5~16.5)와 문 앞(문 폭+2 × 양쪽 6)은 충돌 있는 소품 금지, 키 큰 선반·사물함은 벽에만, 링거대·커튼·병풍·매트·게시판·책상 의자는 충돌 없음. 결과: 모든 방 빈 바닥 76% 이상, 가장 큰 빈 칸 16×32 이상(대부분 30×18 이상). `build_props()` 가 방마다 출력.
    - 겹침: `check_coplanar` HIDDEN 0. 재질이 다른 근접 면은 바닥 종이·유리 조각끼리 닿는 0.15 이하 조각만 남음.
    - Studio: 충돌 `Box` 41개 빼고 2개 더함(711), `PropBox` 513개로 교체, 계단·잔해 `Ramp` 9 그대로. 확인 캡처(물리치료실·영안실·중환자실·은신처) + 플레이 자동 이동: 로비 → 1층 사무실 구석, 영안실, 2층 물리치료실, 3층 큰 수술실, 4층 은신처 모두 도착. **place 저장 안 함.**
    - 남은 개선 후보: 생존자 은신처가 좀 휑함(매트가 납작해 잘 안 보임).
  - **바깥벽 금 없앰 + 방문 하나씩/큰 구멍 (2026-12-08, 사용자 "외관 벽 텍스처 균열 없애고, 한 방에 문 3개를 큰 구멍이나 하나만 뚫어서 변화, 하나는 어디는 오른쪽 어디는 왼쪽")**
    - 텍스처: `hospital_textures.py ext()` 금 그리기 지움(`cracks()` 호출은 rng 순서 때문에 남김) → `ext3` 3장 다시 올림(`texture_ids.json` ext3_*), Studio 바깥 메시 5개 SA 교체. 실내 바닥도 금 없앰(사용자 요청, `floor()` 같은 방식) → `floor2` 3장(`texture_ids.json` floor2_*), 층별 `HospitalMain_F*_floor` 5개 SA 교체, 되돌림 지점 "병원 바닥 균열 제거". 실내 벽도 금 없앰 → `wall3` 3장(`texture_ids.json` wall3_*), `HospitalMain_F*_plaster` 5개 SA 교체, 되돌림 지점 "병원 실내 벽 균열 제거". 이제 실내 텍스처엔 금 없음(지붕 `roof` 만 남음).
  - **벽 페인트 벗겨짐 반복 없앰 (2026-12-08, 사용자 "벽 페인트 벗겨진 게 너무 반복적" → 추천안 "그렇게 진행해")**
    - 원인: 벽 텍스처 한 장(16 스터드)에 큰 벗겨짐이 그려져 긴 복도에서 같은 덩어리가 줄지어 보였음.
    - 벽 텍스처 `wall` 4판: 큰 벗겨짐 뺌(물 자국·때·곰팡이·긁힘만, rng 순서 유지). `texture_ids.json` wall4_*.
    - 벽 평면별 UV 엇갈림: `hospital_main_build.py plaster_shift(ax, plane, sign)` — 세로 실내벽 평면마다 가로 시작 위치 0..1·좌우 뒤집기(같은 평면은 이어짐). 빌드 UV 루프에 들어가 있어 `build_hospital` 다시 돌려도 같음. 지금 씬은 `hospital_peel.py reuv_plaster()` 로 같은 규칙 적용.
    - 벗겨짐 조각: `hospital_textures.py peel()` 4×4 알파 아틀라스(칸 0~7 아래 청록 띠용 어두운 미장, 8~15 위 크림용 밝은 미장, 옛 페인트 층 띠 + 옅은 둘레 그늘). `scripts/hospital_peel.py build_peel(seed=2026)`: 벽 평면마다 상태 배수 m(0.3~2.0) → 아래 띠 L/45·m 개(사용자 "아래 초록 띠는 지금의 1/5 정도만" → 1747 → 361개, 30% 확률로 옆에 작은 조각), 위 L/13·m 개. 벽에서 0.04 띄움, 문·창 피함(면 안 검사), 조각끼리 안 겹침, 벽 앞 1.2 안에 소품 있으면 뺌(광선). 361 + 1322 = 1683 조각, 3.4k 삼각형, `check_coplanar` 결과 벽 면과의 의도된 0.04 외엔 없음.
    - 내보내기 `exports/HospitalMain_Peel.fbx` (plaster 5 + Peel) → 그룹 에셋 **98341083726576** (Peel5). Studio: `HospitalMain_F*_plaster` 5개 `ApplyMesh` + SA wall4, `HospitalMain.HospitalMain_Peel` MeshPart(충돌·쿼리·그림자 끔, SA AlphaMode Transparency, peel_*) 위치 = 원점 + (−0.0103, 32.8328, −0.0003). 되돌림 지점 "병원 벽 아래 띠 벗겨짐 1/5". 확인 캡처: 벽마다 무늬 다르고 반복 안 보임. **place 저장 안 함.**
    - 문: `hospital_main_build.py` `door_plan(k, side)` — 방(남은 칸막이 사이)마다 rng(7000+층*10+앞0/뒤1)로 L(왼쪽 끝)·R(오른쪽 끝)·M(가운데) 폭 10 문 하나, 또는 W 큰 구멍(14/18/22, 방 폭−8 까지). 같은 종류 연달아 안 나옴. 1층 뒤 하역실(126~134)은 뒷문 통로라 고정 R. 2~4층 앞 x ≥ 180(무너진 쪽)은 예전 문 그대로.
      | 층 | 앞 | 뒤 |
      |---|---|---|
      | 1 | M, W | L, W, R(고정), M, L, W |
      | 2 | L, W, L, W | M, L, W, R, L |
      | 3 | L, R, L, M | W, M, L, W, M |
      | 4 | R, M, L, R | M, L, R, M, W, M |
    - 문 아닌 연산은 HEAD 와 같음 확인(바깥·덩굴·잔해 그대로). 껍데기 그룹 에셋 **127777750654155** (Shell4, 23 메시, 중심 `exports/HospitalMain_v4_centers.json`). 소품은 새 문 위치로 다시 배치: 638개 79.3k 삼각형, 모든 방 빈 바닥 76% 이상, HIDDEN 0 — 그룹 에셋 **130208407512771** (Props3).
    - Studio: 충돌 `Box` 89개 빼고 새로 넣어 674, `PropBox` 519개로 교체(`exports/HospitalProps_cols.txt`), `Ramp` 9 그대로. 되돌림 지점 "병원 문 배치·외벽 균열 제거". 복도 확인 캡처 + 플레이 자동 이동: 1층 앞 방, 1층 뒤 방, 3층 뒤 방, 4층 앞 방 도착. **place 저장 안 함.**
- 위치 표시: Studio `Workspace.BuildingPlanMarkers` (반투명 블록 + 이름표, 충돌 없음, **다 만들면 폴더째 지움**, place 저장 안 함). 표시 모두 건물과 안 겹침(차·나무·잔해 소품만 걸침 → 지을 때 치움).

| 구분 | 건물 | 중심 (x, z) | 크기 | 높이·층 |
|---|---|---|---|---|
| 메인 | 병원 본관 | (−536, −175) 옛 병원 부지 | 260×130 | 4층 |
| 메인 | 사무실 빌딩 | (−536, 165) 옛 아파트 자리 | 220×130 | 5층 |
| 메인 | 대형 마트 | (518, 268) 옛 E블록 남쪽 | 230×120 | 매장 천장 20 + 뒤 창고 |
| 메인 | 길모퉁이 카페 | (630, −105) 옛 주유소, 고가 동쪽 | 120×80 | 2층 + 옥상 테라스 |
| 보스 | PG 건물 옥상 | (210, −210) | 180×110 | y 36.5 |
| 보조 | 마트 주차장 | (518, 118) | 230×130 | 바닥 |
| 보조 | 응급 차양 + 구급차 / 응급 의료 천막 / 약국 | (−519,−72) / (−655,−72) / (−414,−72) | 150×45 / 110×45 / 56×40 | 1층 |
| 보조 | 작은 상가 줄 + 버스 정류장 | (−540, 312) | 300×40 | 1층 + 지붕 |
| 보조 | ~~작은 가게 줄~~ (취소, 성당 앞이라 어색) | (−229, −122) | 190×24 | 1층 |
| 보조 | 공사 중 철골 건물 (0-17 블록아웃) | (66, −210) 북쪽 비탈 | 56×100 | 골조 |
| 보조 | 버스 차고지 | (250, −322) 언덕 위 | 300×50 | 지붕 승강장 |
| 보조 | 무선 중계 철탑 | (630, −318) 언덕 위 | 120×50 | 60 |
| 보조 | 주차 빌딩 / 경찰서 / 빌라 2동+놀이터 / 물류 창고 | 남쪽 띠 z 410: x −500 / −185 / 190 / 515 | 약 200~240×60 | 2~3층 |

> 마지막 작업: 2026-11-27 · **아파트 남쪽 1층 상가 줄 + 버스 정류장 공터 (Studio 저장 버전 93)** — 다음 자리 사용자 결정 대기
> 그 전: 장미창 뒤집힌 면 수정(92), 나무·덩굴 맵 것으로 교체 + 겹침 수정(91), 성당(89), 구급차(88), 차양(87)
> 그 전: **컨테이너 시장 골목 전부 제거 (Studio 저장 버전 86)** — 사용자: "이 맵 분위기하고 전혀 어울리지 않아". 맵(Workspace)·블록아웃 백업·`ServerStorage.Assets.MarketAlley` 템플릿 삭제, 옮겼던 길 소품 4개 원래 폴더로 되돌림. 병원 앞마당은 다시 빈 자리. 아래 0장은 기록으로만 남김(되살리려면 place 버전 85). 다음 자리·건물은 사용자 결정 대기
> 그 전: 시장 골목 노점 컨테이너 5종 제작·배치(버전 85) · 그 전: 블록아웃(버전 84), 배치 조사 + 구상안
> **이 맵은 몬스터 잡는 레이드 맵 (사용자 2026-11-27) → NPC 없음.** 3장 구상안의 "게임 역할"(상인·의뢰판 등)은 무시하고, 건물은 버려진 장소·전투 공간으로 만든다.
> 작업 방식(사용자): "순서대로 차근차근 물어보면서 하나씩".

## 0-3. 나무·덩굴 맵 것으로 교체 + 겹침 전수 수정 (2026-11-27, 버전 91)

사용자: "이 맵에 있는 나무하고 맞춰줘, 너가 만든 나무는 상가에 있는 나무야. 메시가 겹쳐있는 거 다 확인해서 싹 고쳐."

**이 맵 식생 규칙 (조사 결과)**
- 맵 자체 것: `ServerStorage.PlazaProps` 의 **TreeA / TreeB / WeedBush / GrassTuft / GrassStrip** (EBlockLandscape·PlazaPathGreen·PlazaDressing 이 씀), 건물에 붙은 **메시 덩굴·이끼**(HP_/영묘 등: `*_IvyLeaves`·`*_IvyStems`·`*_Moss`).
- `ShopRoadKit` 의 Tree_Leafy/Tree_Dying/Bush/Foliage_Ivy*/MossStrip 과 `ServerStorage.OvergrowthTool` 은 **상가(상점 지구) 것** → 이 맵 새 건물에 쓰지 말 것. (LotDressing 에 남은 Bush·Tree_* 는 도시 복사 때 남은 것)
- 덩굴 잎: 육각 카드(약 1.4 스터드), TextureID **77669247244330**(잎 4장 2×2 아틀라스), Plastic, DoubleSided. 줄기: Wood + MV `Tree_Bark`, 149,140,130. 이끼: 윗면 원판, `HP_Moss` 의 SurfaceAppearance(88648852029370), UV 중심 0.5, CastShadow 끔.

**한 것**
- `scripts/map_overgrowth.py` (Blender, `Grower(에셋접두사, 컬렉션, seed)` → `ivy_walls` / `ivy_hang` / `moss_tops` → `finish()`): 위 규칙대로 덩굴·이끼 메시를 만들어 모델에 포함(`<접두사>_IvyLeaves/_IvyStems/_Moss`). 잎 0.3·줄기 0.15·이끼 0.04 띄우고 BVH 거리로 표면 관통 금지. ⚠ BVH 는 `FromPolygons` 로 (bmesh 로 만든 뒤 free 하면 Blender 가 죽음 — 두 번 겪음).
  - 차양: 기둥 타고 오르는 덩굴 5, 앞 보에서 늘어진 덩굴 14, 지붕 이끼 10 (잎 1,036). 성당: 벽 덩굴 18, 처마 늘어짐 6, 지붕·벽 위 이끼 16 (잎 1,255). 구급차: 덩굴 2·지붕 이끼 3씩.
- Studio: 상가 키트 `Overgrowth` 폴더 4개 삭제, `Greenery`·`Dressing` 의 Bush → WeedBush, Foliage_GrassClump → GrassTuft (TreeA/TreeB 는 원래 맵 것).
- **겹침 검사** `scripts/overlap_check.py` (`check_overlaps([컬렉션...])`): 꼭짓점 합친 뒤 떨어진 덩어리마다 0.03 안으로 줄인 BVH 끼리 검사(닿는 면은 제외, 파고든 것만). 잎·이끼 오브젝트는 제외.
- **자리 예약 장부** `scripts/place_ledger.py` (2026-12-09, "처음부터 안 겹치게"): `shopstrip_build.py` 를 exec 하는 빌드에 `LEDGER` 가 생기고 `obox`·`prism`·`cyl`·`lathe`·`gshell`/`shell`·`tube_path`·`hsweep`·`corrugated` 가 놓일 때 자리를 적음 (모델 `Acc` 마다 따로, 볼록 다면체 SAT). **기본 꺼짐** — 모양·속도 그대로. 새 빌드: 빌드 앞 `LEDGER.reset("report")` → 끝에 `print(LEDGER.summary())` (겹친 조각을 함수 이름·깊이로, 덩어리 합침 때문에 BVH 검사가 못 보는 0.06 미만도). `reset("fix")` = 놓기 전에 고침, `with LEDGER.opts(policy="shrink"|"push"|"skip"|"keep"):` (자기 면 축으로만, 오목·회전체·관은 감싼 상자라 기록만). 표시: `LEDGER.group()` 한 소품 상자끼리 면제, `touch=True` 0.05 까지 맞닿기, `base=True`+`bury=True` 일부러 묻힘, `tag="column"` 이음 이름표(꺼짐이어도 기록). 이음: `a, b = LEDGER.trim_seg(A, a, b, gap=0.07)` 보 끝을 기둥 바깥 면(플랜지 사이면 웨브 면)+gap 에서, `LEDGER.clear_cut(A, 판 상자, gcut)` 판에서 기둥 자리 비움, `LEDGER.slab_box(A, mats, 판 상자)` obox 판을 기둥 자리 빼고.
  - 검증 (Blender 백그라운드, 내보내기 안 함): 추모 쉼터·철골을 꺼짐/기록/고침으로 다시 빌드 → 기록 모드는 면 지문 **차이 0** (16,098 / 48,190 면). 고침 모드: 추모 쉼터 차이 0, 철골은 보 끝판 7개가 줄어 면 70개 바뀜 → 그래서 기본 꺼짐. 두 모드 다 `check_overlaps`·`check_coplanar` 결과는 꺼짐과 같음 (SAME 0). 이음 도우미 = 철골 손 수치와 같음 (기둥이 판을 지나는 55곳 H 구멍·보 226개 끝; 다른 곳은 손 수치가 기둥 없는 자리까지 자른 경우·빌드에서 빠지는 보뿐).
  - 장부가 찾은 작은 실제 겹침 (BVH 검사 문턱 0.06 아래, 그대로 둠): 철골 z −232 줄 2층 보 끝판 밑이 기초 윗면(10.95) 속 0.03 (7곳), 추모 쉼터 낮은 담 모서리에서 한 담의 돌 블록이 옆 담 속 최대 0.06 (41곳). 나머지 기록은 회전체·관을 감싼 상자라 생긴 거짓 경보.
  - 속도: 기록 모드 추모 쉼터 약 20초 (꺼짐 3.5초), 철골 5초. 스킬 `blender-to-roblox` 에 넣을 사용법 단락은 이 세션이 `.claude/` 를 못 고쳐 아직 안 넣음.
  - 고친 것 — 차양: 철근이 콘크리트를 뚫던 것(시작점을 깨진 면 바깥으로), 떨어진 조각이 기둥을 뚫던 것(화단 위로 옮기고 흙 윗면에 얹음). 구급차: 앞 범퍼·그릴·전조등이 운전석에 박힌 것(앞면 수직), 문 틈 막대가 앞바퀴를 뚫던 것, 닫힌 뒷문과 미등, 찌그러짐 변형을 아핀으로(붙은 부품끼리 안 파고듦). 성당: 문틀↔계단, 장미창 십자 막대끼리·고리, 처마 띠↔지붕판, 지붕판 끝이 종탑 벽을 뚫던 것(끝면 수직), 용마루를 V홈에 맞는 모양으로, 마룻대·서까래↔지붕판, 떨어진 지붕판·넘어진 의자가 바닥을 뚫던 것(의자는 서 있게만 틀고 하나 뺌), 열린 문짝↔의자, 쓰러진 문짝↔계단.
  - 결과: 차양 35·구급차 62/59·성당 117 덩어리 모두 **겹침 0**.
- 모델 다시 올림: HospitalCanopy 117226911825500, Ambulance_Open 90583407712484, Ambulance_Crashed 87721781865141, Chapel 98366810292930 (같은 자리·같은 재질로 교체, 성당 충돌 92 + 사다리 Truss 2).
- 배치 겹침(Studio): 성당이 묘지 철책 한 칸을 파고들어 성당 자리 전체를 **남쪽으로 2.5** 옮김(원점 월드 (−71, 0.5, −127.5)). 처박힌 구급차는 앞바퀴가 연석을 파고들어 **뒤로 3.5** 뺌. 구조물·연석과 닿던 소품(풀 7·잡초 덤불 3·잔해 3·균열 2)은 지움. 화단 나무 2그루와 성당 안 나무(TreeB 0.22배, 로컬 (−3, −13), 벽·지붕·의자에 안 닿는 자리로 자동 탐색)는 다시 심음.
  - 남은 것: 상자 충돌판 근사로만 닿는 것(처박힌 구급차의 아래 충돌 상자 ↔ 연석, 풀 1~2) — 실제 메시끼리는 안 닿음(GetPartsInPart 확인).

## 1. 현재 배치 (2026-11-27 조사)

도시(76001235376585) 복사본 계열의 폐허 도시. 땅은 대부분 파트(높이 0), 북쪽 가장자리만 y 24 언덕 단(z < −290)이고 z −180 까지 비탈.
`Zones`·`RaidSpawns`·`RaidExits`·`LayoutBlockout`·`OuterBuildings`·`NewBuildings` 폴더는 비어 있고 SpawnLocation 도 없음 → 게임 기능은 아직 없음.

| 건물/구역 | 중심 (x, z) | 크기 (x×z, 높이) | 비고 |
|---|---|---|---|
| 로터리 + 오벨리스크 기념비 | (0, 0) | 지름 207 | 맵 한가운데, 섬 잔디·MonumentBase·Obelisk |
| 시청 CityHall | (161, 130) | 237×159, 101 | 로터리 남동, 돔·열주·담쟁이 |
| 백화점 DeptStore | (−90, 237) | 131×168, 105 | 로터리 남서 |
| 광장 건물 BK | (−224, 95) | 195×117 | 서쪽 |
| 광장 건물 BT | (−216, −73) | 200×79 | 서북 |
| 광장 건물 HT (탑) | (−267, 238) | 153×86, 150 | 남서, 가장 높은 건물 |
| 상가 줄 S1~S4 | (144~336, −88) | 70×72 씩 | 로터리 동북 길가 4채 |
| CC 건물 | (−252, −217) | 120×127, 118 | 북서 |
| PG 건물 | (203, −207) | 205×130 | 북쪽 |
| PS 건물 | (149, 262) | 175×118 | 남쪽(시청 남) |
| 병원 HospitalNW + 부지 | (−527, −182) | 316×234, 144 | 북서 끝, 옹벽·계단 단지, 헬리패드 |
| 아파트 ApartmentsW | (−522, 156) | 269×246, 110 | 서쪽 끝 |
| E 블록 EBlock + 조경 | (518, 192) | 271×292, 145 | 동쪽 끝 |
| 소방서 FireStationNE | (432, −107) | 129×110 | 동북 |
| 주유소 GasStationNE | (607, −100) | 126×111 | 동북 끝, 고가도로 동쪽 |
| 고가도로 Overpass | (520, −204) | 40×330 | 남북 방향 |
| 묘지 Cemetery | (−113, −192) | 149×176 | 묘비 155·영묘 2·철책 |
| 언덕 모퉁이 HillCorner | (349, −216) | 85×143 | 급수탑·광고판 |
| 검문소 Checkpoint | (7, 197) | 96×132 | 불탄 버스·군용 트럭·초소·바리케이드 |
| 구호 캠프 Camp | (53, 244) | 24×90 | 구호 천막 3·모래주머니·보급 상자 |
| 남쪽 주차장·녹지 띠 | z 372~444 | 전체 폭 | Lot_037·087 주차장(차 17대), Lot_053·069 녹지 |
| 운하 + 운하 창고 존 | z 460~600 | 1464×128 | `ZoneContent.Zone_CanalWarehouse` (보류 존) |

도로: 동서 큰길 z −36~36 / z 348, 남북 큰길 x −60~−12(로터리 관통) / x ±690 가장자리, 골목은 아파트 동쪽 하나.
`LotDressing` 63개 중 대부분은 빈 폴더(소품이 지워짐). 남은 것은 남쪽 주차장·녹지 4곳과 북쪽 단 위 쓰레기·잔해(Lot_063·083) 정도.

### 칸 지도 (한 칸 24 스터드, 위 = 북쪽 z−)
대문자·숫자 = 건물, `=` 도로, `@` 로터리, `O` 고가, `-` 인도·빈 바닥, `g` 잔디, `o` 필지 소품, `+` 묘지, `^` 언덕 모퉁이, `y` 마당 소품, `!` 검문소, `k` 캠프, `w` 병원 부지
```
      -732 -612 -492 -372 -252 -132 -12  108  228  348  468  588  708
 -324 :==wwwwwwwwwwww===---------oo====o--ooo-ooooo----oooOO-------
 -300  ==wwwwwwwwwwwww=------------====o--oooooooo---ooo--OO-----==
 -276  ==wHHHHHHHHHHHH=--cccc++++++====---------o-^^^o-o--OO-----==
 -252 :==wHHHHHHHHHHHH=--cccc++++++====---pppppppp-^^-----OO-----==
 -228  =HHHHHHHHHHHHHH=-ccccc++++++====---pppppppp^^^-----OO-----==
 -204  =HHHHHHHHHHHHHH=-ccccc++++++====---pppppppp--------OO-----==
 -180  ==wHHHHHHHHHHHH=-ccccc++++++====---pppppppp^^^-----OO-------
 -156 -==wHHHHHHHHHHHH=----cc++++++====--ppppppppp^^FFFFFFOO-------
 -132 :==wHHHHHHHHHHHH=----------++====-------22----FFFFFFOOGGGGG--
 -108 -==wHHHHHHHHHHHH=-----TT---@@====@@11122233344FFFFFFOOGGGGG--
  -84 -==-HH------HH-:=-TTTTTTTT@@@@@@@@@@1122233344FFFFFFOOGGGGG--
  -60 :==-------------=-TTTTTTTT@@@@@@@@@@1122233344FFFFFFOOGGGGG--
  -36 :=================TTTTTTTT=@@@@@@@@==========================-
  -12 -==========================@@@@@@@@==========================
   12 -==========================@@@@@@@@==========================
   36 -===AAAAAAAAAAA===K=KKKKK==@@@@@@@@==========================-
   60 :==-AAAAAAAAAAA:=gKKKKKKKg@@@@@@@@CCCCCCCCCgg=:EEEEEEEEEEEg==:
  108 -==-AAAAAAAAAAA-=gKKKKKKKgg@@====@CCCCCCCgggg=gEEEEEEEEEEEg==-
  156 -==-AAAAAAAAAAA-=ggyyyygggggD====!CCCCCCCgggg=gEEEEEEEEEEEg==-
  204 -==-AAAAAAAAAAA-=ghhhhhgDDDDD====Csggyyyyyyy-=gEEEEEEEEEEEg==-
  252 :==-AAAAAAAAAAA:=hhhhhhggDDDD====ksssssssgggg=:EEEEEEEEEEEg==:
  300 -==-------------=ggggggggDDDDD=== sssssssgggg=gEEEEEEEEEEE-==-
  324 :==------------:=gggggggggggg====  gggggggggg=:EEEEEEEEEEE ==:
  348 -============================================================-
  396 :==  o oo  o  oo  ooooooooooo====oooooooooooo=:  oo   oooo ==:
  444 -==oooooooooooooo-oooooo---oo====oo-oooo---o-=oooooooooooo-==-
```
(H 병원, A 아파트, C 시청, D 백화점, E E블록, F 소방서, G 주유소, K BK, T BT, h HT, 1~4 상가, c CC, p PG, s PS)

## 2. 빈 자리 (건물·큰 소품 없음, 레이캐스트로 높이 확인)

| # | 자리 | 범위 (x, z) | 크기 | 땅 |
|---|---|---|---|---|
| ① | 고가도로 동쪽 북쪽 언덕 | x 540~720, z −350~−160 | 위 평지 180×50 + 비탈 | 위 y 24 평지, z −290→−180 에서 24→0 비탈 |
| ② | 병원 남쪽 띠 | x −720~−380, z −95~−45 | 340×50 | 평지 y 0, 큰길 바로 북쪽 |
| ③ | 묘지 동쪽 Lot_050 | x −100~−40, z −185~−110 | 60×75 | 평지 y 0, 로터리 북쪽 입구 |
| ④ | 북쪽 비탈 띠 (PG 서쪽) | x 30~110, z −290~−130 | 80×160 | 24→0 비탈 |
| ⑤ | 아파트 남쪽 띠 | x −720~−380, z 290~335 | 340×45 | 평지 y 0 |
| ⑥ | BT 동쪽 좁은 띠 | x −360~−120, z −135~−100 | 240×35 | 평지 y 0 |
| ⑦ | 북쪽 언덕 단 전체 가장자리 | x 40~470, z −350~−290 | 430×60 | y 24 평지, 잔해 소품만 |
| ⑧ | 로터리 중앙 섬 | (0, 0) | 섬 지름 약 60 | 오벨리스크 있음 — 손질 후보 |

## 3. 구상안 (컨셉: 시청 광장을 중심으로 생존자들이 폐허 도시를 되살리는 정착촌)

이미 있는 구호 캠프·검문소·묘지와 이어지게, 로비 홀 기능(상인·대장간·보관함·의뢰판·성유물 제단·파티·출격)을 바깥 정착촌으로 옮겨 올 수 있는 건물 위주로 구상.

| 우선 | 자리 | 후보 | 분위기·모양 | 대략 크기 (스터드) | 게임 역할 |
|---|---|---|---|---|---|
| **1** | ② 병원 남쪽 띠 | **컨테이너 시장 골목** | 개조 컨테이너 노점 6~8칸이 큰길을 따라 늘어섬, 방수포 지붕·줄 전구·손글씨 간판, 가운데 대장간 화덕 칸 | 300×40, 컨테이너 1칸 = 트럭 길이(28)×12 | 상인·대장장이·강화 NPC 자리 |
| **1** | ① 동쪽 언덕 위 | **무선 중계소 + 철탑** (랜드마크) | 40~60 높이 격자 철탑, 위성 접시·안테나, 태양광 판, 발전기 컨테이너, 비탈엔 케이블과 계단 | 위 평지 120×45, 탑 높이 50 | 의뢰판(무전으로 의뢰 받음), 마을 어디서나 보이는 실루엣 |
| **1** | ③ 묘지 동쪽 | **작은 예배당 · '신이 머물렀던 자리' 제단** | 반쯤 무너진 석조 예배당, 깨진 스테인드글라스, 촛불·헌화, 묘지 철책과 이어짐 | 40×55, 높이 30 | 성유물 제단 NPC, 게임 제목과 연결되는 이야기 장소 |
| 2 | ⑥ BT 동쪽 띠 | **차량 정비소 · 출격 차고** | 지붕 천막 정비 칸 2~3개, 레이드 트럭(28×11×12) 세워 둠, 연료 드럼·타이어 더미 | 120×35 | 레이드 출발 장소(트럭 출발 연출과 연결) |
| 2 | ⑤ 아파트 남쪽 | **공동 취사장 · 배급소** | 긴 탁자·드럼통 화덕·솥, 배급 줄 바리케이드, 빨랫줄 | 150×40 | 파티 모임 장소, 생활감 |
| 2 | ⑧ 로터리 중앙 | **기념비 손질** | 오벨리스크에 생존자 천·명판·촛불·꽃, 밤에 불빛 | 섬 안 | 광장 중심 조형물(새 건물 아님) |
| 3 | ④ 북쪽 비탈 | **계단식 텃밭 + 빗물 저수조** | 비탈을 3~4단 밭으로, 물탱크·허수아비·호스 | 80×160 | 분위기(정착촌이 먹고 사는 모습) |
| 3 | ⑦ 북쪽 언덕 가장자리 | **방벽 · 감시 초소 2~3개** | 컨테이너·철판 방벽, 나무 망루, 탐조등 | 초소 12×12×20 | 맵 경계 막기, 분위기 |

## 4. 다음에 정할 것 (사용자)
- 어느 후보부터 만들지 (추천: 1순위 3개 중 하나 — 컨테이너 시장 골목).
- 이 야외 마을이 나중에 로비 홀을 대신할지(NPC·기능을 옮길지), 아니면 모습만 만들지.
- 컨셉(생존자 정착촌) 이대로 갈지.
- 만들 때는 Blender 메시(blender-to-roblox 규칙) 로 할지.
