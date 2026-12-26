# 마을(야외) — 끝난 작업 기록

> `Town_이어서할일.md` 에서 옮긴 끝난 절 (2026-12-09). 내용은 그대로, 제목·번호도 그대로.

## 0-19 ⑦-5. Town2 시설물 Kit9 + 기존 가로등·벤치·방호벽 (2026-12-12, **끝 — 373개, place 저장함**)

- **⑦-5 시설물 (2026-12-12 — 전체 배치 끝, place 저장 대기)**
  - **사용자 결정: "섞어서"** — 가로등·벤치·콘크리트 방호벽은 **맵에 있는 것 재사용**(맵 결 맞춤, 가로등은 꺼진 상태), 맵에 **없는 표지판·소화전·신호등만 Blender 로 새로**.
  - 기존 것 (Studio 조사, 원본 = 마을 place `Workspace.PlazaDressing...`, 파트 2~4 짜리 모델):
    - `StreetLamp` 5.7×19.3×1.2 (`PlazaDressing.Street.StreetLamp`, 맵 전체 43, Town2 안 6) · `StreetLampFallen` 19.2×5.3×2.7 (`PlazaDressing.Checkpoint`, 맵 14, Town2 2) · `Bench` 6.0×3.5×2.1 (`PlazaDressing.Street`, 3, Town2 0) · `JerseyBarrier` 10×3×2.2 (`PlazaDressing.Checkpoint`, 15, Town2 7). Town2 안 것은 `Town2_Buildings` 밑에 있음.
    - 가로등에 불빛(Light) 이 있으면 끄기, 가로등은 보도 바깥 경계석 쪽 간격 40~70 + 일부 기욺(3~12°)·쓰러짐, 같은 간격 반복 금지 (⑦ 배치 원칙).
  - **Kit9 Blender (2026-12-12)** — `timeout 590 D:/blender.exe -b --factory-startup --python scripts/street_furniture_blender.py -- all` (약 25초; `tex`·`export`·`prev` 따로도 됨).
    - `tex` = 소화전 페인트 타일 512 굽기 (`tex_kit.rust_mat` 빨강, 벗겨짐 경계 0.64→**0.71/0.75**·Bump 0.35 로 녹 줄임) → `exports/textures/furniture/Hydrant_*.png` → `python -E scripts/street_furniture_atlas.py` 자동 실행.
    - **`scripts/street_furniture_atlas.py`** → `exports/furniture/Kit9_{Color,Normal(GL),Roughness,Metalness}.png` 1024 + `kit9_atlas.json` (칸 px) + `prev9_atlas.jpg`. 칸: hydrant (0,0,512²) · 글자면 100 px/스터드 stop 260² · speed 200×260 · bus 200×280 · nopark 200×260 · oneway 360×120 · blade_oak/main 400×80 · back(뒷면 알루미늄 "PUBLIC WORKS") · lens_r/y/g/b(깨짐) 112² · visor. 글자 = PIL ARIALNB/bahnschrift 4배로 그려 줄임. 손상: 알루미늄은 녹 안 슮 → 시트 바램(빨강→분홍), 가장자리 몇 군데·볼트 둘레 들뜸(맨 알루미늄), 녹물은 볼트에서 아래로만, 총알 자국(움푹+맨 금속 고리+갈라짐), 스티커 잔해(글자 없는 띠), 때는 아래쪽.
    - 변형 12 (원점 = 기둥 밑 가운데, 땅 z 0, 기둥은 −0.5 까지 묻힘): **Sign_Stop** (정지 + OAK ST/MAIN ST 이름판, 높이 12.6) · **Sign_Speed_Bent** (1.6 위에서 뒤로 24° 휨) · **Sign_NoPark_Hang** (아래 볼트 빠져 위 볼트 하나로 33° 돌아감, 아래 말림) · **Sign_Bus** (왼쪽 아래 모서리 접힘) · **Sign_OneWay_Fallen** (밑동 0.55 남고 기둥 누움, 판이 기둥에 걸쳐 휨) · **Hydrant** (높이 2.58) · **Hydrant_CapOff** (캡 둘 땅에, 주둥이 열림) · **Hydrant_Broken** (밑동만, 몸통 옆으로 누움, 볼트 둘 끊김) · **Signal** (기둥 18, 팔 15 +x, 상자 2 at x 8.5·13.6) · **Signal_Droop** (팔 6.5 에서 26° 처짐, 바깥 상자 전선에 매달림) · **Signal_Smashed** (렌즈 깨짐·차양 휨, 바깥 상자 없음) · **Signal_Fallen** (밑동 1.1, 기둥 +y 로 누움, 상자 위 보고 누움). 기욺은 배치 때 회전으로.
    - 물체 = 변형마다 `<변형>_Metal` (맵 가로등 철 SA **80247272746742** 쓸 것 + SA.Color: 표지판 기둥 회색, 신호등 어두운 올리브/검정 — 미리보기의 철은 비슷한 절차 재질일 뿐) + `<변형>_Kit` (Kit9 아틀라스). 소화전은 _Kit 만. 철 UV = 스터드/7 (busdepot 과 같음).
    - 크기: 표지판판 밑면 ≥ 7.9, 기둥 r 0.14, 신호등 상자 1.15×3.3×0.85 + 뒤판 2.1×4.2, 렌즈 r 0.40.
    - 앞(글자·렌즈) = Blender **−y**, 신호등 팔 = **+x**. FBX 는 돌리지 않음 (Kit8 처럼 180° 안 돌림). **Roblox 쪽 축은 업로드 뒤 Studio 에서 비대칭 조각(Signal 팔 방향·글자면 방향)으로 먼저 확인할 것 — Kit8 은 json 과 지역 Z 가 반대였음.**
    - 결과: `exports/furniture/StreetFurniture_Kit9.fbx` (물체 23), `kit9_mesh.json` (물체마다 bl_center·bl_size·tris + 겹침 쌍). 삼각형 합 13.9k (변형당 644~1634). 겹침 검사 = 남은 쌍은 모두 붙는 이음(볼트↔판, 받침↔판, 주둥이↔몸통, 클램프↔팔, 문↔차양, 닻 볼트↔밑판). 고친 것: 10각 기둥과 띠 각 어긋남(띠 안지름 = 외접 + 0.004), 이름판끼리, 위 플랜지 볼트, 차양 휨 방향.
    - 미리보기 `exports/furniture/prev9_{signs,hydrants,signals,eye,close_stop,close_hydrant,close_signal,close_fallen}.png` (가로등 19.3 대용·5 스터드 사람·연석·보도).
  - **다음 할 일 (이 순서)**:
    1. ~~사용자 모양 승인~~ — 2026-12-12 "좋음, 업로드".
    2. ~~업로드~~ — **끝 (2026-12-12)**:
       - 아틀라스 (그룹 597081155, 모두 Approved, `texture_ids.json` "Kit9"→"Kit9"): Color **109687548940082** · Normal **139804851421213** · Roughness **96747054887278** · Metalness **126568464333033**. (에셋 표시 이름이 `Kit9_Kit9_*` 로 접두어가 두 번 붙음 — 이름뿐, 상관없음.)
       - 모델 `StreetFurniture_Kit9` **132523727210389** (Approved, `texture_ids.json` "_models", `python scripts/upload_models.py <fbx>` — 다시 올리면 같은 ID 새 버전).
       - Studio 마을 place: **`ServerStorage.Assets.Kit9`** (Folder) → 변형마다 **Model 12** (`Sign_Stop`·`Sign_Speed_Bent`·`Sign_NoPark_Hang`·`Sign_Bus`·`Sign_OneWay_Fallen`·`Hydrant`·`Hydrant_CapOff`·`Hydrant_Broken`·`Signal`·`Signal_Droop`·`Signal_Smashed`·`Signal_Fallen`), 안에 MeshPart `<변형>_Kit`/`_Metal` (Hydrant 만 _Kit 하나). PackageLink 지움.
       - **원점**: 모델 WorldPivot = 원점 단위 CFrame = 기둥 밑 가운데, 땅 높이 Y 0 (Blender 원점과 같음). 배치는 `m:PivotTo(CFrame.new(땅점) * CFrame.Angles(0, yaw, 0) * 기욺)`.
       - **축 (Signal·Sign_Stop·Signal_Fallen 으로 잼)**: Roblox 지역 = (−bl.x, bl.z, bl.y). 즉 **앞(글자·렌즈) = 지역 −Z (= 피벗 LookVector)**, **신호등 팔 = 지역 −X**, Signal_Fallen 기둥은 지역 +Z 로 누움. (Kit8 처럼 json 과 반대인 것은 X·Z 가 둘 다 뒤집힌 것 = Y 180° — 거울 아님, 글자 안 뒤집힘.) 폴더 속성 `FrontLocal="-Z"`·`SignalArmLocal="-X"` 로도 적어 둠.
       - 크기 = `kit9_mesh.json` bl_size 와 모두 같음 (Roblox Size = (bl.x, bl.z, bl.y)). 예: Signal_Metal 16.22×18.26×1.70, Sign_Stop_Kit 4.0×4.7×4.0, Hydrant_Kit 1.76×2.58×1.58.
       - SA: `_Kit` = 새 SurfaceAppearance (위 4장). `_Metal` = 맵 가로등 `PlazaDressing.Street.StreetLamp.StreetLamp_metal.SurfaceAppearance` (Color 80247272746742 / Normal 140329234504607) Clone + SA.Color: 표지판 기둥 (150,150,146) · 신호등 (62,66,48) 어두운 올리브 · 소화전 철 (96,92,86). 색이 맞는지는 배치 시험 때 눈으로 보고 조정.
       - 파트: Anchored, **CanCollide 꺼 둠** (CanTouch 끔) — 배치 때 서 있는 표지판 기둥·신호등 기둥·소화전은 충돌 켤지 정할 것 (충돌 Box/Hull). 텍스처 로드는 아직 화면으로 안 봄 (Edit 에서 PreloadAsync 는 원래 되는 가로등 텍스처도 Failure 라 판단 못 함) → 배치 시험 때 한 번 볼 것.
       - place 저장 안 함 (사용자).
    3. **배치 `scripts/town2_furniture_place.lua` (2026-12-12 전체 배치 끝 — 사용자 시험 확인 "좋음, 전체 배치")** (시드 20261220, 머리말에 규칙 전부).
       - 실행: 스크립트를 그룹 모델 에셋 **FP9_Place 88598792739895** 로 올려 둠 (`python scripts/upload_luau.py FP9_Place scripts/town2_furniture_place.lua` — 고치면 다시 올리면 같은 ID 새 버전). Studio:
         `local m = game:GetService("InsertService"):LoadAsset(88598792739895); local s = m:FindFirstChildWhichIsA("StringValue", true).Value; m:Destroy(); _G.FP9 = nil; return loadstring(s)()`
         시험 = `_G.FP9 = { CLIP = {x0=-700, x1=-380, z0=-1215, z1=-1105} }` (큰길 서쪽 + x −440 교차로), 전체 = `_G.FP9 = nil`, 되돌리기 = `{ UNDO = true }`. 다시 돌리면 먼저 지우고 새로 깜.
       - 출력 `Workspace.Town2_Props.StreetFurniture` (모델 속성 `Furn9` = 종류 Lamp/LampFallen/Bench/Barrier/Sign/SignFallen/Signal/SignalFallen/Hydrant, `FurnVar` = 변형 또는 `Tilt<도>`). 치운 잡초 → `ServerStorage.Town2_FurnWeedRemoved` (OrigParent).
       - 맵 가로등은 MeshPart + SA 뿐 (Light 없음) → 원래 꺼진 상태, 따로 끌 것 없음. 가로등 축: 기둥 = 피벗 지역 +2.4 X, 팔 = 지역 −X → 기둥 점 먼저 정하고 `CFrame.new(기둥 밑) * 기욺 * fromMatrix(0, −roadDir, Y) * CFrame.new(−2.4,0,0)`. 벤치 앞 = 지역 −Z (등받이 +Z).
       - 방향 규칙: roadDir = 보도→차도, d = roadDir × Y (우측 통행 옆 차로 진행 방향). 길 가운데 표지판 앞 = −d 에서 차도 쪽 5~15°. 신호등 = 팔 −X → 차도이므로 렌즈 = d 고정 → **끝 방향 = d 인 보도 끝만** (렌즈가 교차로 쪽). 정지 표지판도 같은 끝, 앞 = −끝 방향. 4거리(자기 길이 계속) = 신호등, T자(자기 길 끝남) = 정지. 로터리 모퉁이 없음, 25% 비움. (참고: Kit9 신호등은 렌즈를 마주 보면 팔이 오른쪽 — 우측 통행 '오른쪽 기둥·왼쪽 팔'과 반대라 팔이 맞은편 차로 위에 걸림. 거울은 Roblox 에서 못 하니 그대로.)
       - 충돌: Kit9 메시는 끔 그대로, 서 있는 표지판(지름 0.45·높이 9)·신호등(0.9·17)·소화전(1.3·2.4)만 투명 원기둥 `Collision` (CanQuery·CanTouch 끔). 쓰러진 것·부러진 소화전은 충돌 없음. 가로등·벤치·방호벽은 원본 메시 충돌 그대로.
       - 겹침: 복제 파트마다 GetPartsInPart (길·지형·RoadDamage4·SidewalkDamage5·RoadPaint·SidewalkWeeds7·길표시 빼고, 윗면 ≤ 땅+0.15 받침 무시) + **CanQuery 꺼진 파트 (RoadDamage·RoadDamage2 전부, Wrecks 3300 중 2520, Debris 일부)는 AABB 로 따로** (서 있는 것은 기둥 밑 1.6~1.8 상자만, 나머지는 모델 상자). 바닥 = 보도 Part 만 / 차도 Part 만 레이.
       - 차도 찾기: 보도 긴 변 밖 **5** (큰길 북쪽 보도는 연석+틈 3 이라 2.5 로는 못 찾았음).
       - 시험 결과 (2026-12-12): 모델 25 = 가로등 9·기욺 1 (첫 실행 땐 기욺 2·쓰러짐 2 — 확률), 소화전 4·캡 빠짐 1, 표지판 주차금지 3·속도 1·버스 1, 신호등 부서짐 1 (x −440 교차로), 벤치 2, 방호벽 2 (무리 1), 막힘 3 (폐차), 실패 0. 같은 표지판 변형·쓰러진 가로등 연달아 금지 넣음 (첫 실행에 쓰러진 일방통행 3개 연달아 나와서).
       - 화면 확인: Kit9 텍스처 로드 OK (주차금지 글자·신호등 깨진 렌즈 보임), 표지판 기둥 SA 색 (150,150,146) 녹 낀 회갈색 OK, 신호등 (62,66,48) 은 거의 검정으로 보임 — 실제 신호등 색 같아 그대로.
       - **전체 결과 (2026-12-12, `_G.FP9 = nil`)**: 모델 **373** = 가로등 106·기욺 49·쓰러짐 17 (건너뜀 14) · 소화전 45·캡 빠짐 17·부러짐 7 · 표지판 속도 25·버스 19·주차금지 16·쓰러진 일방통행 8 · 신호등 10 (Signal 4·Droop 4·Smashed 2, 정지 표지판 0 — T자 교차로 못 찾음) · 벤치 39 · 방호벽 15 (무리 10) · 잡초 치움 27 · SA 514 · 실패 0. 층별: L0 247 · L1 67 · L2 59.
         - 막힘 340 (놓으려다 건너뛴 시도 수): 상자(AABB, CanQuery 꺼진 폐차·잔해·RoadDamage) 230 · Wrecks 103 · 건물·블록아웃 3 · 시설물끼리 4. 모델 수가 충분해 그대로 둠.
         - 점검 (숫자): 위가 막힌(고가 밑) 31개 모두 머리 닿음 0, 가로등 뺀 것 뜸·묻힘 0. 신호등 10 자리 모두 두 방향 차도가 만나는 진짜 교차로 (주변 30 안 차도 이름으로 확인).
       - **전체 때 고친 것 (스크립트 + FP9_Place 새 버전)**: ① 잡초 파트가 CanQuery 꺼짐이라 `GetPartBoundsInBox` 로 못 찾아 치움 0 이었음 → `SidewalkWeeds7` 자식 위치 목록으로 직접 (기둥 ±0.9, 높이 ±2). ② 보도 끝 너머 차도 찾기를 8 한 번 → **8·14·20·26** 차례로 (모퉁이 보도가 붙어 8 로는 못 닿던 끝이 많았음; 교차 끝 19→35). ③ 보도와 나란히 긴 차도 조각(램프 입구·출구 등 같은 길 다음 조각, 긴 변이 짧은 변 1.5배 넘게 보도 방향)은 교차로 아님 (`endParallel`) — 처음엔 (516,−1454)·(756,25,−1518) 에 가짜 교차로가 나왔음. ④ 결과 줄에 막힘 원인 `by_<폴더>`·끝 판정 `endCrossD/Opp/None/Round/Parallel` 집계 추가.
       - 시험 자리 변형은 난수 순서가 바뀌어 시험 때와 조금 다름 (예: −420,−1189 는 Signal_Droop). 규칙은 그대로.
       - **다음**: place 저장(사용자). 그다음 ⑦ 남은 것 → 사용자에게 묻기 (새 세션).

## 0-17. 공사 중 철골 건물 (2026-12-09, **완료 — 사용자 확인 후 place 저장 버전 205**)
- 확인 (이 세션 시작 때): 0-12 마트 주차장(`Workspace.MartParking`)·0-10 카페(`Workspace.Cafe`)는 Studio 에 그대로 있음 → 그 뒤 place 저장(183·190·197)에 들어감. **0-13 몬스터**: `ServerStorage.Assets.Enemies` 에 **`OfficeHusk`** 모델이 이미 있음 — 야근 망자(OvertimeHusk)인지 다음에 확인할 것 (맞으면 0-13 끝).
- 결정(사용자): 0-6 남은 보조 자리 중 **공사 중 철골 건물** · **한 모서리(남동) 위층 무너짐** · **타워 크레인 세움, 팔은 서쪽 (PG 보스 옥상 x 118~, y 36.5 위로 안 지나감)** · **플레이어는 2층까지만** (1층은 보도에서, 2층은 가설 계단 또는 뒤 언덕에서).
- 조사: 자리 표시 `[보조] 공사 중 철골 건물` (66, −210) 56×100. 땅 = 남쪽 보도 `Sidewalks.Sidewalk` 윗면 0.5 (z −95..−190) + 북쪽 비탈 (`Sidewalks.Slope` 여러 개, 땅 높이 ≈ 0.275·(−z−198) + 0.055·(x−40), z −280 부터 언덕 위 보도 y 24). 서쪽 = 오르막 도로 `RampRoad` x −39..39 + 연석 x 40, **가로등 `StreetLamp` (x 41..47, z −180·−140)** → 울타리를 x 47.7 로 물림. 동쪽 = 테라스 x 100..112, PG 벽 x 118~, PG 나무 줄기 x 107..139 z −163.
- **블록아웃** `Workspace.SteelFrame_Blockout` (Part 409, 충돌 있음). 원본 `scripts/steelframe_blockout.lua` (그대로 execute_luau → 지우고 다시 만듦, 땅 높이는 레이캐스트로 맞춤). 좌표 전부 월드.
  - 기둥 격자 x **54/64/74/84/94**, z **−166/−182.5/−199/−215.5/−232/−248.5** (H 기둥 1.2, 비탈 위 기둥은 콘크리트 받침 3×3). 층 윗면 1층 0.7 · 2층 12.7 · 3층 24.7 · 4층 36.7 · 5층 48.7 · 지붕 보 60.7 (층 높이 12, 보 높이 1.2 는 바닥판 밑).
  - 바닥판: 1층 z −190 까지만 (북쪽은 비탈이 드러남), **2층 전부 z −165.4..−232** (북쪽 끝 땅 높이 10.0~12.1 → 동쪽 절반은 언덕에서 거의 평지로 들어옴, x 64..68 에 도랑 위 판 `HillPlank`), 3층 13칸만 부음, 4층 철판 5칸, 5층·지붕은 보만 (지붕 보 군데군데 빠짐).
  - 가설 계단 1층 → 2층: x 56.3..61, 아래 z −168 → 위 z −188 (WedgePart, **Y 180° 돌려야 북쪽이 높음**), 2층 구멍 x 56..61 z −188..−168 + 난간.
  - **무너진 남동 칸** x 84..94, z −182.5..−166: 기둥 (94, −166) 27.5 에서 끊김, (84, −166) 52 까지, 4·5층·지붕 보 빠지고 처진 보 3 + 기운 철판 + 금 간 3층 판, 떨어진 보 2, 잔해 더미 (x 88..96, z −165..−162.5), 늘어진 쇠줄.
  - 비계: 서쪽 면 x 48.5·51.5 기둥 (z −166..−232), 발판 y 12.7·24.7·36.7, 초록 그물 y 26..50 (남쪽 끝 찢어져 늘어짐).
  - 가설 울타리 높이 8 (비탈은 계단식 판): 남 z −152 (트럭 문 x 66..82, 한 짝 넘어짐·한 짝 열림), 서 x 47.7, 동 x 97.5, 북 z −268 (언덕에서 들어오는 틈 x 78..90).
  - 마당 (z −152..−165): 현장 사무실 x 83..96 z −161.5..−153.5 (문 서쪽), 간이 화장실 2, H 빔 더미, 철근 묶음, 시멘트 팔레트. 1층 안: 거푸집 판, 드럼통, 콘크리트 통. 2층: 작업대·블록 더미·외바퀴 수레.
  - ~~타워 크레인 서 있음~~ → **사용자 수정 (2026-12-09): 타워 크레인이 도로 쪽으로 부러져 쓰러짐.** 마스트 (66, −262) 땅 18.9 → **y 50 에서 꺾임** (`MastKink`), 위 토막 길이 43 (`MastUpper`, 원래 50→92 길이) 이 서쪽으로 기울어 **머리(회전부·옆으로 누운 운전실·부러진 꼭대기)가 오르막 도로 동쪽 끝 x ≈ 34, 땅 17.6 에 처박힘** — 연석 옆 맵의 쓰러진 가로등 `PlazaDressing.Street.StreetLampFallen` (x 40..42.5, z −270..−250, y 17..22.3) 위를 넘어감. **팔은 도로 위에 세 토막** (`Jib1..3`, z −262 → −256 으로 조금 휨, 끝 x −20) → 도로 서쪽 x −39..−22 는 지나감. 팔 위 트롤리, 끊긴 당김 줄 2 (도로 위 하나, 꺾인 곳에서 늘어진 하나), 매달렸던 H 빔 3 개 도로에 흩어짐, 깨진 아스팔트 조각 3. 뒤팔·균형추 3 은 동쪽 비탈 (x 71..88) 로 떨어짐. 서쪽 울타리 `West_14` (z −268..−260) 는 빼고 `West_Crushed` 판이 서쪽으로 넘어가 쓰러진 가로등 위에 걸침 (밑동 x 47.7 → 위 끝 x 42.6, y 22.8). 팔 아랫면은 땅 + 0.1 (`gp(x, z, off)` = 레이캐스트 땅 + off).
- 검사: 블록아웃 ↔ 맵 겹침 **0** (땅·보도·연석·도로 빼고, 쓰러진 크레인 고친 뒤 다시 함 — 처음엔 머리가 쓰러진 가로등과 겹쳐 x 34 로 옮김). 안끼리는 기둥이 바닥판·발판을 뚫는 것만 (철골이라 정상, 메시 때 나눔). 길 찾기 `scripts/steelframe_pathtest.lua` (반지름 1.5, 높이 5, 점프 없음) ~~7/7~~ **9/9**: 보도→1층(트럭 문), 보도→2층, 언덕 위→2층(북쪽 틈), 언덕 위→크레인 밑, 서쪽 보도→언덕(울타리 밖), 동쪽 보도→언덕(울타리 밖), 1층→언덕(건물 통과). + **크레인 쓰러뜨린 뒤 2 개 추가: 도로 서쪽 차선 남→북, 도로 동쪽 차선 남→북 (팔 끝 돌아감) → 9/9**. 가설 계단만 따로: 아래→위 성공 (경로가 계단 위를 지남).
- 자리 표시 `[보조] 공사 중 철골 건물` 은 투명으로 숨김. **place 저장 안 함 — 사용자 확인 후 저장.**
- **메시 완료 (2026-12-09)**: Blender `scripts/steelframe_build.py` (`memorial_build.py` → `shopstrip_build.py` 도우미 exec, 블록아웃 수치 그대로 + 크레인·울타리 파트는 Studio 덤프 `scripts/data/steelframe_blockout_dump.txt`). `build_steelframe(seed=17)` → `export_steelframe()` = `exports/SteelFrame.fbx` + `SteelFrame_centers.json`. 실행: `blender -b --factory-startup --python <스크립트>` (build 후 export).
  - 함수: `slabs`(gshell, 기둥 H 구멍)·`columns`(H 단면 3 obox, 끊긴 기둥 끝 들쭉날쭉+말린 플랜지)·`beams`(볼트 판은 2·3층 보만)·`decks`(`corrugated` 골)·`rebar_edges`(안 부은 칸 가장자리 철근)·`collapse`(`sag` 처진 보 3 + 찢긴 판, 기운 철판, 금 간 판 3조각+철근, 떨어진 보 2, 잔해)·`stair`·`scaffold`(관·발판·가새)·`net`(찢긴 구멍·늘어진 자락)·`fences`(맵 결 판, `West_Crushed`)·`yard`(사무실·화장실·자재)·`crane`(`truss`+`Path`: 꺾인 마스트 찢긴 현재·말린 끝, 휜 위 토막, 회전부 링, 찌그러진 운전실, 팔 3 토막 찢긴 이음, 트롤리, 끊긴 줄, 도로 위 H 빔, 아스팔트 조각, 뒤팔, 균형추).
  - 84,779 삼각형, 메시 24 (재질별, 한 메시 15k 넘으면 `steel2`·`crane2` 로 나눔). 모델 두 개 원점: **SFB (74, 0.5, −207)** = 건물·마당, **SFC (34, 17, −262)** = 크레인. Blender = (−lx, lz, ly).
  - 검사 (Blender): 겹침 **0**, 같은 면(SAME) **0**.
  - 업로드: 그룹 597081155, 에셋 **97652556595415** (v1 109276642636938 은 안 씀). Studio `Workspace.SteelFrame` = 메시 24 (충돌·쿼리·터치 끔, 임시 색) + `Collision` 폴더 (블록아웃 복제 420, 투명, 충돌 있음). 원본 블록아웃은 `ServerStorage.SteelFrame_Blockout`. 배치 스크립트 `scripts/steelframe_place.lua` (가운데 좌표 표 C 포함, SRC 모델에서 메시 꺼내 씀).
  - 맵 겹침 (메시 꼭짓점 검사): 가로등·소품·나무와 **0**. 땅 파트에만 일부러 묻힘 (울타리·기둥 밑, 받침, 비탈 속 북쪽 기둥·보). 크레인: 위 마스트 끝 현재 최대 0.67 (처박힌 느낌), 운전실 모서리 0.58 (눌린 쪽), 받침·균형추 비탈 속, 아스팔트 조각 0.31 — 그대로 둠.
  - 길 찾기 `scripts/steelframe_pathtest.lua` **9/9** (메시 넣은 뒤 다시 함).
  - 알아 둘 것 (블록아웃 그대로 둠): 보 `BX_L2_54_182` (z −182.5, 밑면 y 11) 가 가설 계단 위라 머리 위 여유 ≈ 1.6 — 길 찾기는 통과, 플레이어가 부딪히면 보를 빼거나 계단을 옮길 것.
- **텍스처 완료 (2026-12-09)** — 새 PBR 없음, 전부 맵 것. 붙이는 코드 `scripts/steelframe_textures_apply.lua` (execute_luau 그대로, 다시 실행 가능; 배치 `steelframe_place.lua` 를 다시 돌리면 임시 색으로 돌아가니 이것도 다시 실행).
  - 금속 9종 (steel·steel2·deck·rebar·pipe·fence·office·drum·crane·crane2·cab) = 가로등 `StreetLamp_metal` SA (80247272746742) Clone, 파트 Plastic·흰색, **SA.Color 로 색만**: steel (0.86,0.72,0.58) 녹 슨 철골, deck (0.82,0.82,0.84), rebar (0.78,0.52,0.40), pipe (0.95,0.95,0.92), fence (0.86,0.92,0.86), office (0.95,0.95,0.90), drum (0.72,0.52,0.42), crane (1,0.80,0.36) 바랜 노랑, cab (1,0.92,0.70).
  - conc = 백화점 계단 `DS_stairs` SA (125301297105006). plank·wood = 벤치 `Bench_wood` SA (74531779407728, wood 만 0.80/0.74/0.66). asphalt = `RampRoad` 와 같게 Asphalt + MV `Road_AsphaltOld1` + 도로 색. net = Fabric (38,60,40) 투명 0.3 그림자 끔 (처음 (58,96,62) 은 밝은 판처럼 보였음). bag·glass·dark·plastic 은 배치 때 색 그대로.
  - 확인 캡처 2장 (남서 (20,30,−130)→건물, 도로 위 (10,35,−225)→크레인): 철골 녹 갈색, 크레인 노랑 트러스, 울타리·도로 결 맵과 맞음.
- **덩굴 완료 (2026-12-09)** — 시청 결 조금. 러너 `scripts/steelframe_ivy_ch.py` (`D:lender.exe -b --factory-startup --python scripts/steelframe_ivy_ch.py`, 약 15초): steelframe_build → map_overgrowth → hospital_ivy_ch exec, `strand`·`leaf_ch`·`Pool` 그대로 (LPS_SCALE 0.6, `DENS` 1.5, seed 1717). **크레인 SFC 메시는 지우고 SFB 에만** (두 원점이 Blender 같은 자리에 겹침). 좌표 월드, Blender = (−(x−74), z+207, y−0.5).
  - 땅: 북쪽이 비탈이라 `scripts/data/steelframe_ground.txt` (Studio 레이캐스트 격자 x 40..104 · z −148..−272, 4 간격) 를 `ground(x,z)` 로 보간 → 오름 시작·덤불 높이·임시 땅 판(격자 그대로) 에 씀.
  - 자리 `PLAN` (면 `FACE`: 울타리 S/W/E/N 바깥·안, 1층 기둥 면 `C54S_S`·`C54S_W`·`C64S_S`·`C54_182_W`·`C94_199_E`·`C94_215_E`·`C54_232_W`, 2층 판 남쪽 끝 `SLAB2_S`): 남쪽 울타리 바깥 서쪽 모서리·동쪽 끝, 안쪽 서쪽 모서리, 서쪽 바깥 가로등 사이(z −160)·비탈(z −205, −238), 동쪽 바깥 z −174·−226, 동쪽 안 비탈 z −255, 북쪽 바깥 x 56·95 + 안 x 74, 1층 기둥 밑 7곳 (높이 3.5~6.5), 2층 판 남쪽 끝 늘어짐 x 64.5·79.
  - NOGO: 트럭 문·문짝·마당 트럭 길 (x 62..86 z −166..−138), 가설 계단, 현장 사무실, 가로등 2, 깔린 울타리·쓰러진 가로등 쪽, 크레인 마스트 밑, 북쪽 틈, 무너진 칸 잔해 더미.
  - 정리 순서: `cut_nogo` → `cut_overlaps` (−243 잎) → `cut_below_ground` (격자 땅보다 0.15 넘게 밑, −73) → `prune_bare_stems` → 겹침 다시 **0**.
  - 결과: 잎 **911** (삼각형 3.6천) + 줄기 1.2천, 메시 2개 (`SteelFrame_CH_I1_IvyLeaves/_IvyStems`). 그룹 에셋 **106686948883199** (`exports/SteelFrame_IvyCH.fbx`, centers.json). FBX 업로드는 스크래치 스크립트로 `upload_images._req` + assetType Model (그룹 597081155).
  - Studio: `scripts/steelframe_ivy_place.lua` (insert_asset 으로 `SteelFrame_IvySrc` 넣은 뒤 그대로 execute_luau) → `Workspace.SteelFrame` 안 두 메시, 재질 = `ShopStrip.West` 의 `ShopW_CH_I1_IvyLeaves/_IvyStems` Clone + 잎 TextureID 77669247244330, CFrame = (74, 0.5, −207) * 가운데, 충돌·쿼리·터치 끔.
  - Studio 쪽 검사 (EditableMesh 꼭짓점 4.8천, 3개마다): 맵 파트(SteelFrame·보도·비탈 빼고) 안에 든 점 **0**, 보도·비탈 밑으로 묻힌 점 **0**. 잎 범위 x 43.0..100.3 (서쪽 덤불이 울타리 밖 4.7 까지, 연석 x 40 안 넘음).
  - 확인 캡처 1장 (카메라 (36, 9, −138) → (60, 3, −170)): 남서 모서리 덤불·울타리 오름·2층 판 늘어짐 보임, 줄기만 남은 선 없음.
- **끝 (2026-12-09)**: 사용자 확인 → place 저장 버전 **205**. 덩굴 고칠 때: 의견(양·자리) 받으면 `PLAN`/`DENS` 만 고쳐 다시 굽고 같은 흐름 (업로드 → insert → `steelframe_ivy_place.lua` 의 C 표 고쳐 실행). 그다음 0-13 `OfficeHusk` 확인 또는 0-6 남은 자리.
- (기록용) 텍스처 전 계획: 새 녹슨 PBR 금지, 맵 것 재사용: steel·crane·cab·rebar·pipe·deck·fence·office·drum → 가로등 금속 SA **80247272746742** (UV 7, 색만 바꿈), conc → SA **125301297105006** (UV 9), plank·wood UV 4, asphalt UV 16, net UV 4 (필요하면 구워서 `upload_images.py` 로). 지금 색·재질은 `steelframe_place.lua` 의 RGB/MAT (임시). 그 뒤 시청 결 덩굴 (`map_overgrowth.Grower`, 아래층·울타리에 조금, 잎 없는 줄기 금지) → 사용자 확인 → place 저장.

## 0-16. 성당 앞 추모 쉼터 (2026-12-09, **메시 + 텍스처 + 덩굴 완료 — place 버전 197**)
- 0-15 취소한 자리에 사용자 결정: **추모 쉼터** · 크기 **동쪽 절반만** (서쪽 비탈은 잔디·나무로 둠) · 중심 = **추모 벽** (사진·쪽지·천이 붙은 낮은 돌벽 + 촛불·꽃·인형).
- 조사: 성당 `Chapel_Site.Chapel` x −93..−57 z −150..−97 (피벗 (−71, 0.5, −127.5), 입구 남쪽 큰길 쪽). 묘지 철책 `PlazaDressing.Cemetery.IronFence` z −156 (x −182..−86 이어짐, 문 없음). 땅 = 풀 테라스·`Lots.Lot_050` 윗면 0.5, x −215 부터 서쪽·z −145 북쪽은 비탈로 오름. 보도 쪽 나무 `BT_Tree6` 줄기 z −102 남쪽이라 안 겹침.
- **블록아웃** `Workspace.Memorial_Blockout` (Part 46, 충돌 있음). 원본 `scripts/memorial_blockout.lua` (그대로 execute_luau → 지우고 다시 만듦). 좌표 전부 월드, 포장 윗면 0.7.
  - 포장: 광장 x −190..−130 z −150..−111, 입구 길 x −166..−154 z −111..−109.1(연석까지), 동쪽 이음 길 x −130..−126 z −136..−128, 정자 바닥 x −126..−104 z −146..−124.
  - 낮은 담 높이 0.5..2.3 두께 1: 남(입구 x −166..−154 열림, 입구 기둥 2개 높이 4.5) · 서 x −191..−190 · 북 z −151..−150 · 동(정자 길 z −136..−128 열림).
  - **추모 벽**: x −178..−142, z −149.6..−148.2, 높이 0.7..7.2 + 갓돌 7.7, 양 끝 기둥 2×2.4 높이 8.5. 앞 촛불 단 z −148.2..−146.4 높이 1.7, 디딤 1.0. 봉헌물 더미 자리 2곳 (x −172..−164 · −158..−150, z −145 앞).
  - 가운데 화단 x −166..−154 z −134..−126 높이 1.9 + 마른 나무. 벤치 4 (서쪽 2 등받이 서쪽, 동쪽 2 등받이 동쪽, 앉는 높이 1.9) + 넘어진 벤치 1. 쪽지 게시판 입구 안 동쪽 x −151..−143 z −114 (북쪽을 봄).
  - **쉼터 정자** (성당 쪽): 기둥 4 (x −125·−106, z −145·−126), 방수포 지붕 22×22.4 북 10 → 남 9 로 기움, 탁자 + 긴 의자 2, 드럼통.
  - 서쪽 잔디 (담 밖): 나무 2 + 넘어진 벤치.
- 검사: 블록아웃 ↔ 다른 것 겹침 0 (땅·보도·연석 빼고), 안끼리 겹침 0. 길 찾기 `scripts/memorial_pathtest.lua` (반지름 1.5, 높이 5, 점프 없음) **7/7**: 보도→추모 벽 앞, 보도→정자, 광장 서→동, 보도→서쪽 잔디, 정자→성당 옆, 화단 뒤→게시판, 서쪽 잔디→정자. (시작점을 정자 의자 사이에 두면 NoPath — 점 잘못.)
- **메시 완료 (2026-12-09, place 버전 194)**: `scripts/memorial_build.py` (`build_memorial()` → `export_memorial()`, 백그라운드 `blender -b` 약 8초). 도우미는 `shopstrip_build.py` 를 exec 해서 씀 (Acc·obox·prism·cyl·_runs·fix_tj·cull_hidden) — 그 파일을 고치면 이것도 확인.
  - 모델 1개 `Memorial`, 원점 (−190, 0.5, −151), 로컬 = 월드 − 원점, Blender = (−lx, lz, ly). `exports/Memorial_centers.json` → MeshPart CFrame = 원점CF * CFrame.new(가운데).
  - 돌담 = 조각마다 따로 칸 격자(`gadd`/`gcut`/`gshell`): **모르타르 심 = 블록아웃 상자 그대로** + 겉면 돌 블록(`face_blocks`, 0.06~0.09 튀어나옴, 줄눈 0.05, 줄 높이 ~0.62, 엇갈림) + 갓돌(2.05..2.3, 넘침 0.14, 2~3 마다 이음 홈 0.04). 광장 쪽 면은 블록이 0.7(포장 위)부터. 갓돌 깨짐 4곳 (남서 x −184.2..−182, 서 z −125..−122.6, 북 x −161..−158.4, 동남 z −120.5..−118.3) + 떨어진 갓돌 조각 담 바깥 땅에 2개씩. 담 모서리 갓돌 넘침은 `oh_skip` 으로 잘라 겹침 없앰.
  - 추모 벽: 앞면 블록 고르게 0.07 (z −148.13), 갓돌 앞 모서리 깨짐 2곳, 양 끝 기둥(블록 + 갓돌 8.2..8.5), 촛불 단 갓돌(1.5..1.7) + 디딤. 입구 기둥 2 (블록 + 갓돌 4.2..4.5). 화단(블록 + 갓돌 테 1.7..1.9, 흙 1.4).
  - **판 (사진·쪽지·천)**: 벽 앞 블록 면에서 0.06, 겹치면 층마다 **0.06** (검사 gap 0.05 라서 — 인수인계에 적었던 0.02 는 SAME 걸림). 벽에 판 약 100장(가운데·눈높이 2.3..5.8 이 빽빽), 갓돌에 묶어 늘어뜨린 천 띠 9 (두께 0.06). 게시판(북쪽 면 z −114.4)에 판 ~30 + 핀(덮인 판엔 안 꽂음) + 빨간 실 4 (핀 머리보다 0.03 앞).
  - 아틀라스 UV (텍스처용): `photo` 4×4, `paper` 4×4, `cloth` 4×2 칸 — 칸마다 다른 사진·쪽지·천 색.
  - 봉헌물 (`Placer` = 겹치지 않는 사각 자리): 촛불 단 위 사진 액자(뒤로 8~14° 기움)·곰인형·유리 촛대·초, 디딤 위 초·유리 촛대, 바닥 더미 2곳에 시든 꽃다발(포장지 원뿔 + 꽃 덩이 + 줄기, 한 회전체)·곰인형·유리 촛대·카드(두께 0.06)·초. 곰인형 = 접한 구(겹침 없음).
  - 벤치 4 (철 다리 + 나무 판, 판 한 장씩 빠짐), 뒤집힌 벤치 2 (광장 + 서쪽 잔디). 정자: 기둥 윗면이 들보 밑 경사(9.9→8.9)에 맞게 잘림, 들보 2 + 도리 6 + **찢어진 방수포(두께 0.07, 너덜 가장자리 + 남쪽 V 찢김 + 북동 모서리 없음)** + 찢김에 늘어진 조각, 탁자·긴 의자 2, 녹슨 드럼통(위 열림, 안에 재). 포장 내려앉은 판 8장 (0.08).
  - 검사 (러너는 스크래치패드였음 — 다시 하려면 `CULL=False` 로 빌드 → 컬렉션 메시를 하나로 join → `check_overlaps(["Memorial"])`, `CULL=True` 로 빌드 → `check_coplanar(["Memorial"])`): **겹침 0, SAME 0**, HIDDEN 135 (작은 접촉, 0-14 와 같은 종류).
  - 결과 23 메시, **3.59만 삼각형** (최대 stone 1.03만). 재질: stone mortar cap pave soil wood iron rust ash tarp photo paper cloth wax glass wrap flower stem plush plush2 string pin frame. UV 스케일 stone·mortar 8 (= CH_stone), cap 10 (= CH_trim), pave 16, wood·iron·rust 4, tarp 8, frame 2.
  - 그룹 에셋 **129723563546196** (Memorial_Shell).
  - Studio: `scripts/memorial_place.lua` (insert_asset 으로 Memorial_Shell 넣은 뒤 그대로 execute_luau, 다시 실행 가능) → `Workspace.Memorial` (메시 충돌·쿼리·터치 끔, 임시 색·재질: stone/cap Slate, mortar/pave Concrete, 유리 0.6 투명, 판·실·핀 그림자 끔). `Memorial.Collision` = 블록아웃 46 파트 복제(투명). **`Memorial_Blockout` 은 ServerStorage 로.**
  - 나무 (맵 것 복제, `Memorial.Dressing`, 충돌 끔 — 블록아웃 줄기가 충돌): 서쪽 잔디 `TreeB_W1` (−209.5, −136.5, 높이 14) · `TreeB_W2` (−199.5, −120.5, 12) = `Chapel_Site.Dressing.TreeB`, 화단 `DeadTree` (−160, −130, 높이 11.4, 흙 1.4) = `ServerStorage.ForestKit.Tree_DeadB_Node` (⚠ 이 Node 는 피벗이 메시에서 30 스터드 떨어져 있음 → 바운딩 가운데로 맞춤).
  - 길 찾기 `scripts/memorial_pathtest.lua` → **7/7** (블록아웃 뺀 상태).
  - 화면 확인은 아직 안 함 (보고용 캡처 안 찍음) — 텍스처 세션에서 한 번 확인 캡처.
- **텍스처 완료 (2026-12-09, place 버전 196)**: 붙이는 코드 `scripts/memorial_textures_apply.lua` (execute_luau 그대로, 다시 실행 가능).
  - 맵 것: stone·mortar = `CH_stone` SA Clone (mortar SA.Color 0.7), cap = `CH_trim` SA Clone, **pave = Concrete + MV `Sidewalk_Worn`** (맵 포장은 SA 가 아니라 보도 MV 였음, 색 = 보도 색), wood = WoodPlanks + MV `Shop_Wood_Boards` (CH_wood 색), iron·rust = Metal (rust = CH_metal 색, iron 0.2/0.19/0.18), soil Ground, frame Wood, ash Slate, stem Grass, wax SmoothPlastic, glass·string·pin 색 그대로.
  - 새로 구움: `scripts/memorial_textures.py` → `exports/textures/memorial/` (Color·Normal·Roughness): photo 4×4 (흰 테두리, 풍경·뒷모습 실루엣, 얼굴 없음, 30% 흑백), paper 4×4 (줄 공책·색 종이, 안 읽히는 손글씨 줄, 젖은 번짐·접힌 자국), cloth 4×2 (**열마다 색 계열 노랑·하양·검정·노랑** — 갓돌 띠가 planar UV 로 칸을 넘어도 색 안 바뀜), tarp (바랜 파랑, 물 얼룩·곰팡이 점), plush·plush2 (털 결), wrap (구긴 비닐 + 옅은 물방울 무늬, 분홍/크림 1 스터드 칸), flower (시든 꽃잎, 검붉은·갈색). 그룹 업로드 24장 전부 **Approved**, `exports/texture_ids.json` "Memorial".
  - 화단 `DeadTree` (ForestKit Tree_DeadB) 가 텍스처 없이 하얗게 보였음 → Wood + MV `Tree_Bark`, 색 (110, 98, 86).
  - 확인 캡처 1장 (카메라 (−150, 7, −128) → (−162, 3.5, −148)): 추모 벽 판·띠·봉헌물·포장·담 정상. 나무 고친 뒤는 캡처 안 함.
- **덩굴 완료 (2026-12-09, place 버전 197)** — 시청 결 덩굴 조금 (땅·옥상 이끼 없음). 러너 `scripts/memorial_ivy_ch.py` (`D:lender.exe -b --factory-startup --python scripts/memorial_ivy_ch.py`, 약 10초): memorial_build → map_overgrowth → hospital_ivy_ch 를 exec 해서 `strand`·`leaf_ch`·`Pool` 을 그대로 씀 (LPS_SCALE 0.6, CH_LEAF 같음). 쉼터는 건물 상자가 아니라서 `grow_site_ch` 대신 면(`FACE`: 담 안/밖 8면 + 추모 벽 뒷면 `MW_back` + 끝 기둥 `PW_out`·`PW_front`·`PE_out` + 입구 서쪽 기둥 보도 면 `GW_walk`)마다 손으로 정한 자리 `PLAN` (climb 오름 / drape 갓돌 밑 늘어짐 / creep 갓돌 윗면 기는 줄 / tuft 담 밑 덤불), 줄 수 배율 `DENS` 1.7, seed 1616. 좌표는 월드, Blender = (−(x+190), z+151, y−0.5).
  - 자리: 북서 모서리 감기(묘지 쪽), 서·북·동 바깥 곳곳 작은 덩어리 + 덤불, 남쪽 바깥(보도)은 덤불 없이 오름·늘어짐만, 추모 벽은 **뒷면 갓돌에서 늘어짐 3곳**(담 너머로 보임) + 서쪽 끝 기둥 바깥·앞(판 없는 기둥 면)만, 동쪽 끝 기둥은 아래만. 광장 안쪽은 아주 조금 (서·남·동·북 안 한두 곳).
  - NOGO (`NOGO_W`, 잎 가운데 기준): 추모 벽 앞 x −178.2..−141.8 z > −148.35 (판·천 띠·촛불 단·봉헌물), 벤치 4, 게시판 앞, 입구, 보도 z > −109.3, 정자 길. 그 뒤 `cut_front` = 추모 벽 앞 상자에 **꼭짓점 하나라도** 든 잎·줄기 면 지움 (−16/−30).
  - 정리 순서: `cut_nogo` → `cut_overlaps` (쉼터 메시와 BVH 교차하는 잎·줄기 면 지움, 잎 −137) → `cut_front` → **`prune_bare_stems`** (잎 가운데에서 1.3 넘게 떨어진 줄기 면 지움 = 잎 없는 줄기 0) → 겹침 다시 검사 **0**. 임시 땅 판 0.5 (맵 Terrace·보도 높이).
  - 결과: 잎 **579** (삼각형 2.3천) + 줄기 0.9천, 메시 2개 (`Memorial_CH_I1_IvyLeaves/_IvyStems`). 그룹 에셋 **116846178760844** (`exports/Memorial_IvyCH.fbx`, `Memorial_IvyCH_centers.json`).
  - Studio: `scripts/memorial_ivy_place.lua` (insert_asset 으로 `Memorial_IvySrc` 넣은 뒤 그대로 execute_luau) → `Workspace.Memorial` 안 두 메시. 재질 = `ShopStrip.West` 의 `ShopW_CH_I1_IvyLeaves/_IvyStems` Clone + ApplyMesh + Size = MeshSize + 잎 TextureID 77669247244330, CFrame = 원점 * 가운데, 충돌·쿼리·터치 끔.
  - Studio 쪽 검사: 쉼터 둘레 파트(보도·연석·Terrace 비탈·묘지 철책 5칸·나무) 상자 ↔ 잎·줄기 점 표본 715 → 철책·나무·보도 안에 든 점 없음, 덤불 바깥 잎 끝 18점(2.5%)이 땅 0.5 밑으로 살짝 묻힘 (0-14 와 같은 종류).
  - 확인 캡처 1장 (카메라 (−184, 7, −127) → (−176, 3, −149)): 추모 벽 사진·쪽지 판 안 가려짐, 서쪽 끝 기둥 밑·안쪽 담·추모 벽 뒤 갓돌 위 덩굴 보임, 줄기만 남은 선 없음.
- **다음 할 일**: 0-16 은 끝. 사용자 의견(덩굴 양·자리) 받으면 `PLAN`/`DENS` 만 고쳐 다시 굽고 같은 에셋 흐름으로 바꾸면 됨.
- (기록용) 덩굴 전 계획: 시청 결 덩굴 (담·추모 벽에 조금, `office_shop_ivy_ch.py` 방식 — 잎 없는 줄기 금지). (아래는 텍스처 단계 계획, 기록용) ① 맵 SA Clone: stone·mortar = 묘지 영묘 돌 SA (117495829238370, UV 8 — 성당 CH_stone 과 같음, mortar 는 Color 를 어둡게 ×0.7), cap = 영묘 테두리 SA (124399009663796, UV 10), pave = 맵 포장 것 (광장·보도 SA 찾아서), wood = `WoodPlanks` + MV `Shop_Wood_Boards` (성당 CH_wood 와 같게), iron·rust = 성당 CH_metal 결. ② 새로 구울 것 (`scripts/shopstrip_textures.py` 방식, `exports/textures/memorial/`, 그룹 업로드 → `exports/texture_ids.json` "Memorial"): **photo 아틀라스 4×4** (바랜 인물·가족 사진, 얼굴 없이 실루엣·풍경 위주, 흰 테두리), **paper 아틀라스 4×4** (손글씨 줄 느낌만, 글자 안 읽히게, 젖고 바랜 종이), **cloth 아틀라스 4×2** (노랑·하양·검정 리본, 바랜 천), tarp (바랜 파란 방수포, 얼룩), plush·plush2 (털 천), wrap (바랜 비닐 포장지), flower (시든 꽃 갈색·검붉은). wax·glass·string·pin·ash·soil·stem 은 색만. ③ 확인 캡처 1장. 그다음 시청 결 덩굴 (담·추모 벽에 조금, `office_shop_ivy_ch.py` 방식).

## 0-15. (취소됨, 기록) 작은 가게 줄 (2026-12-09)
- **사용자 취소 (2026-12-09)**: "성당 바로 앞에 작은 가게들이 있는 게 이상하고 어색하다" → Studio 에서 `SmallShops_Blockout` 과 자리 표시 `[보조] 작은 가게 줄` 을 지움, **place 버전 192** 저장. Blender 메시는 시작 전이라 만든 것 없음. 그 자리(x −324..−134, z −134..−110 풀밭)는 다시 빈 자리 → **0-16 추모 쉼터로 결정**.
- 되살리려면 place 버전 191 또는 `scripts/smallshops_blockout.lua` 를 다시 실행. 아래는 당시 기록.
- 조사: 자리 = 시청 광장 건물 `PlazaBuildings`(BT, x −312..−120 z −93..−40, 남쪽 큰길 쪽) **북쪽** 보도(`Sidewalks.Sidewalk` z −108..−95, 윗면 0.5) + 연석(z −109.1..−108.1, 윗면 0.5) 건너편 **풀밭 테라스**(`Sidewalks.Terrace`, LeafyGrass 윗면 0.5). 그 북쪽은 풀 비탈(`Sidewalks.Slope`)이 CC 빌딩·묘지 쪽으로 오름. 비탈 경계가 비스듬해서 **자리 북서 모서리만 땅이 올라옴** (x −324 z −134 에서 2.8, x −284 z −134 1.5, x −254 부터 0.5). 서쪽 끝 너머 x −364..−336 = 옆길 `SideStreets` (남→북 오르막 RampRoad). 앞 보도 위 나무 `BT_Tree6` (줄기 충돌 x −201..−198 z −102..−99, 잎 y 27 이상) — 겹치지 않음. 자리 표시 `[보조] 작은 가게 줄` 은 투명·충돌 끔 (SelectionBox 는 사용자 것이라 그대로).
- 결정(사용자): **5칸** · **동네 가게 묶음**(꽃집·휴대폰 가게·치킨집·문구점·정육점) · **한 칸 불탄 가게**(치킨집: 안 그을림, 지붕 구멍, 앞 다 뚫림). 추천대로 정한 것: 정면 = 남쪽(보도·BT 쪽), 1층 + 올라갈 수 있는 평지붕, 비탈은 **서쪽 두 칸 바닥을 올림**(지붕·난간 높이는 줄 전체 같음), 바닥판을 연석까지 뻗어 풀 틈 없앰, 뒤 철계단으로 지붕.
- **블록아웃** `Workspace.SmallShops_Blockout` (Part 90, 충돌 있음, 폴더 Shell·S1_Flower·S2_Phone·S3_Chicken·S4_Stationery·S5_Butcher·RearStair). 원본 = `scripts/smallshops_blockout.lua` (그대로 execute_luau → 지우고 다시 만듦). 좌표 전부 월드.
  - 공통: x −324..−134, 깊이 z −134(뒤벽 바깥)..−110(앞벽 바깥), 벽 두께 1. 바닥판 y 0.3..0.8, z −134..−109.1(연석). 벽 0.8..14, 지붕판 14..14.8, 난간벽 14.8..17.8. 칸막이벽 x −282·−246·−208·−174. 앞면 = 칸마다 기둥 2 + 간판 띠 y 10..14 + 간판판(앞으로 0.4). 뒷문 폭 4, 머리 = 바닥+7.2.
  - **1 꽃집** −324..−282: 앞 띠 z −111..−114 은 0.8, **입구 경사판** z −114(0.8)→−118.2(3.1) 칸 전체 폭, 그 뒤 **바닥 3.1**. 유리는 서쪽 조각 −322..−316 만. 꽃 냉장고 서쪽 벽, 작업대 가운데(−310..−298 z −128..−125), 선반 동쪽 벽, 보도에 꽃 양동이 단 + 넘어진 단. 뒷문 −300..−296 (문턱 3.1, 바깥 비탈에 묻힌 디딤 경사 z −137(2.6)→−134).
  - **2 휴대폰 가게** −282..−246: 셔터 비틀려 y 7..10 (밑으로 들어감, 유리 다 깨짐). 앞 바닥 0.8, 경사 z −120→−122 로 **뒤 단 1.8**. 뒤 단 위 계산대, 앞 진열대 2, 동쪽 벽 진열장. 뒷문 −252..−248 (바깥 디딤 경사 z −137.5(0.5)→−134(1.8)).
  - **3 치킨집 (불탄 칸)** −246..−208: 간판판 없음·간판 띠 그을림, 앞 다 뚫림. **지붕 구멍 x −236..−220 z −128..−116**, 아래 잔해 + 떨어진 지붕 조각(기울어짐). 튀김 조리대 뒤벽, 넘어진 탁자 2 + 탁자 1. 뒷문 −220..−216.
  - **4 문구점** −208..−174: 유리 −206..−198·−184..−176 남음. 진열대 2줄, 동쪽 벽 선반, 계산대, 보도에 뽑기 기계 2. 뒷문 −206..−202.
  - **5 정육점** −174..−134: 유리 −172..−160·−150..−136 (가운데 문 자리 열림), 냉장 진열대 −171..−153, **냉동 창고** 서쪽 뒤 x −173.5..−160 z −133..−124 (문 x −168..−164), 고기 걸이 레일 y 9..9.5, 작업대. 뒷문 −150..−146.
  - **뒤 철계단**: 문구점 뒤 바깥 z −138.5..−134.5, x −200(0.5) → −174(14.8) 경사 한 장(29°), 꼭대기 발판 x −174..−168, 뒤 난간 틈 x −174..−169.
- 검사: 블록아웃 ↔ 다른 것 겹침 **0** (보도·연석·풀 테라스·비탈 땅은 뺌 — 바닥판이 비탈에 일부러 묻힘). 바닥 ↔ 땅 높이 (2 스터드 격자 레이캐스트): 가게 안 전부 바닥이 땅보다 위 (꽃집 뒤쪽 최소 여유 0.44). 뒤벽 아래 줄만 비탈에 묻힘(바깥이라 괜찮음). 길 찾기 `scripts/smallshops_pathtest.lua` (반지름 1.5, 높이 5, 점프 없음) **15/15**: 보도→꽃집(입구 경사로 올라감 확인), 꽃집→뒷문→비탈, 비탈→휴대폰 뒤 단, 보도→휴대폰(반 셔터 밑), 휴대폰 앞→뒤 단, 보도→치킨집, 치킨집→뒤, 보도→문구점, 문구점→뒤, 보도→정육점, 정육점→냉동 창고, 정육점→뒤, 뒤→철계단→지붕, 지붕 서→동(구멍 돌아감), 보도 서→동.
- **다음 할 일 (새 세션)**: 0-14 처럼 Blender `scripts/smallshops_build.py` (shopstrip_build.py 를 본떠 블록아웃 수치 그대로, 칸 격자 껍데기 + 규칙 장식 + 소품, `blender -b`) → overlap/coplanar 검사 → 그룹 업로드 → Studio `Workspace.SmallShops` (메시 충돌 끔 + `Collision` = 블록아웃 복제 투명) → 블록아웃은 ServerStorage → 길 찾기 다시. 그다음 텍스처(약국 SA Clone + ShopStrip 텍스처 재사용, 불탄 칸은 그을음 텍스처 새로) → 시청 결 덩굴(`office_shop_ivy_ch.py` 방식).
  - 모델 원점 후보: 줄 하나 (−324, 0.5, −134) — 로컬 = 월드 − 원점. 서쪽 두 칸 높은 바닥·경사판, 휴대폰 셔터 7, 불탄 칸 지붕 구멍 수치는 위 그대로.

## 0-14. 작은 상가 줄 + 버스 정류장 (2026-12-09, **메시 + 텍스처 + 덩굴 완료 — place 버전 190**)
- 조사: 자리 = 사무실 빌딩 남쪽(사무실 뒤벽 z 230) ~ 남쪽 큰길 연석 z 335..336. 보도 두 판 윗면 0.5 (서 x −673..−530.59 / 동 −516.59..−365), 사이 골목 `Alley` x −529.59..−517.59 윗면 0 + 연석. 남쪽 큰길 `SideStreets.Road` z 336..364 윗면 0 (길 위 트럭 −584..−557 z 353..363, 세단 −472..−451 z 337..347, 잔해 더미 −641..−629 z 347..356, 웅덩이 −597..−586 z 342..351, 풀 무더기 여럿 — 버스 자리 잡을 때 피함). 예전 상가·정류장·불탄 버스(0-5)는 사용자가 지운 상태, `ShopRow_Site.Dressing` 에 가로등 2 (−668,331)(−560,331)·나무·풀만 남음 → 가게 1 안 풀 1개(−666,316.8)만 지움. 자리 표시는 투명·충돌 끔.
- 결정(사용자): **골목 양쪽 6칸** · **한국식 정류장 새로 만들기**(유리 지붕·노선판·꺼진 전광판·긴 의자 + 버려진 시내버스) · **한 칸만 내려앉음**(분식집 지붕이 기울어 안으로 비스듬히 오를 수 있음). 추천대로 정한 것: 1층 + 올라갈 수 있는 평지붕, 정면 = 남쪽 큰길, 뒤뜰 z 230..290 은 비워 사무실 뒷문(하역장 셔터 x −496..−482, 뒷문 −450..−442, 서쪽 뒷문 −616..−608)이 열려 있게.
- **블록아웃** `Workspace.ShopStrip_Blockout` (Part 128, 충돌 있음, 폴더 West·East·BusStop). 원본 = `scripts/shopstrip_blockout.lua` (Studio execute_luau 로 그대로 실행하면 지우고 다시 만듦). 좌표 전부 월드.
  - 공통: 가게 깊이 z 290(뒤벽 바깥)..322(앞벽 바깥), 벽 두께 1. 바닥 윗면 0.8 (보도 0.5 위 0.3), 벽 0.8..14, 지붕판 14..14.8, 난간벽 14.8..17.8. 앞면 = 양쪽 기둥 2 + 간판 띠 y 10..14 (간판판 앞으로 0.4) + 가게 입구 y 0.8..10. 뒷문 폭 4, 높이 0.8..8.
  - **서쪽 블록 x −668..−536**, 칸막이벽 x −616·−576.
    1. **편의점** −668..−616: 유리 −666..−656·−632..−618 남고 가운데 깨져 열림. 뒤 창고 z 291..299 (벽 x −629, 문 x −660..−656), 진열대 3 + 넘어진 1, 냉장고 동쪽 벽, 계산대. 뒷문 x −624..−620.
    2. **분식집** −616..−576 (**내려앉은 칸**): 지붕은 뒤 z 290..296 만 남고, 지붕판(36×0.8)이 z 296 윗면 14.8 에서 꺾여 앞 z 320 윗면 1.6 까지 기울어짐(28.8°) → 보도에서 지붕판 타고 지붕으로 오름. 앞 간판·앞 난간 없음, 오른쪽 기둥 y 9 에서 부러짐, 떨어진 간판 보도에 누움(z 323..326), 잔해 1. 안: 조리대 서쪽 벽, 식탁 4 (지붕판 밑, 뒷문 x −590..−586 으로 들어감).
    3. **세탁소** −576..−536: 셔터 다 내려옴 → 뒷문 x −545..−541 로만. 계산대, 옷걸이 줄, 세탁기, 선반.
  - **동쪽 블록 x −512..−372**, 칸막이벽 x −472·−424.
    4. **미용실** −512..−472: 유리 거의 멀쩡(−510..−494, −489..−474), 문만 열림. 서쪽 벽 거울 + 의자 4, 뒤 세면대, 대기 소파. 뒷문 −480..−476.
    5. **철물점** −472..−424: 셔터 반 (y 6.5..10, 밑으로 걸어 들어감). 양쪽 벽 선반, 가운데 진열대, 계산대, 보도에 진열 상자 2. 뒷문 −432..−428.
    6. **부동산** −424..−372: 가운데 유리 깨짐(−410..−386), 책상 2, 소파, 동쪽 벽 매물판. 뒷문 −416..−412.
    - **뒤 철계단**: 뒤벽 바깥 z 285.5..289.5, x −404(보도 0.5) → −378(14.8) 경사 한 장(29°), 꼭대기 발판 x −378..−372, 뒤 난간벽 틈 x −378..−373.
  - **버스 정류장** (편의점·분식집 앞 보도, 연석 쪽): x −609..−587, z 327.5..335. 기둥 4 (y 0.5..10.8), 유리 지붕 y 10.8..11.2 (**9 로 하면 길 찾기가 지붕 밑을 막힌 곳으로 봄** — 실제 정류장 약 2.7m 와도 맞음), 뒤 유리 2장(가운데 깨짐) z 328.3..328.6, 서쪽 광고판, 긴 의자 x −604..−592 z 328.7..330.1, 전광판 y 9.3..10.3, 동쪽 노선판, 서쪽 정류장 표지 기둥(−611, 333.7).
  - **버려진 시내버스**: 정류장 조금 지나 세탁소 앞 도로, 중심 (−548, 345.5), 3° 틀어짐, 36×9×10.5 (바퀴 4). 정류장 바로 앞은 웅덩이·풀·잔해와 겹쳐서 옮김.
- 검사: 블록아웃 ↔ 다른 것 겹침 0 (보도·골목·도로 바닥 빼고). 길 찾기 (반지름 1.5, 높이 5, 점프 없음) 16개 전부 성공: 보도→편의점, 편의점→창고, 보도→분식집 안(골목·뒤뜰·뒷문 돌아감), **보도→내려앉은 지붕→편의점 지붕**, 뒤뜰→세탁소(뒷문), 세탁소→보도, 보도→미용실, 보도→철물점(반 셔터 밑), **뒤뜰→철계단→동쪽 지붕**, 부동산→뒤뜰, 서쪽 지붕 끝→분식집 뒤 지붕, 사무실 하역장 앞→상가 앞 보도, 골목→정류장 의자 앞, 정류장→버스 옆 도로. (시험점이 의자 안·의자 1.5 안이면 NoPath — 점 잘못.)
- **메시 완료 (2026-12-09, place 버전 186)**: `scripts/shopstrip_build.py` (`build_shopstrip()` → `export_shopstrip()`, 백그라운드 `blender -b` 1.6초). 블록아웃 수치 그대로 (Lua 를 파이썬으로 옮김).
  - **모델 4 · 원점**: ShopW (−668, 0.5, 290) · ShopE (−512, 0.5, 290) · BusStop (−609, 0.5, 327.5) · Bus (−548, 0, 345.5) × Y 3° (버스 로컬: 앞 −x, 문 −z = 보도 쪽). 로컬 = 월드 − 원점, Blender = (−lx, lz, ly). `exports/ShopStrip_centers.json` → MeshPart CFrame = 원점CF * CFrame.new(가운데).
  - 껍데기 = 약국·사무실과 같은 칸 격자 (블록마다). 규칙으로 더한 것: 난간 갓돌, 뒤·끝벽 굽돌, 앞 처마띠, 뒷문 바깥 문틀 + 활짝 열린 철문, 간판(테두리 + 글자 없는 판 sign1..6), 빗물 홈통 3개씩, 천장 등(30% 한쪽 빠져 매달림).
  - 가게 앞: 유리 남은 구간 = 알루미늄 문턱틀·세로틀(약 5 칸)·가로틀(8) + 유리 (12% 칸 깨짐), **깨진 구간 = 틀·문턱 없이 머리틀에 매달린 조각만** (충돌이 없어 걸어 들어가는 자리), 안·밖 바닥 유리 조각. 셔터 = 골판 단면 + 레일 + 셔터 통 + 밑 막대 (세탁소 끝까지, 철물점 6.5 까지).
  - 분식집 지붕판 = 기울어진 판 (위 끝이 남은 지붕 z 296 끝면에, 아래 끝이 바닥 0.8 에 딱 닿게 잘림), 판 위 방수층 조각 6. 뒤 철계단 = 옆판 2 + 디딤판 12 (윗면 가운데가 블록아웃 경사면) + 바깥 난간 + 꼭대기 발판·받침 기둥·난간.
  - 소품 (블록아웃 상자 안): 양면 진열대(상품 상자), 넘어진 진열대 + 쏟아진 상품, 유리문 냉장고(문 2 깨짐), 계산대, 창고·세탁소·철물점 앵글 선반, 분식집 스테인리스 조리대 + 철판, 식탁 4, 떨어진 간판(sign2, 블록아웃보다 0.1 남쪽 — 보도판 가장자리와 안 겹치게), 콘크리트 잔해 4, 옷걸이 줄 + 옷(비닐·천), 세탁기 2, 미용실 거울 4·의자 4·세면대·소파, 철물점 아일랜드·진열 나무상자 2, 부동산 책상 2(모니터)·소파·매물판(종이 카드).
  - 정류장: 기둥 4, 유리 지붕(둘레보·가로보·살대 3, 가운데 칸 유리 빠짐), 뒤 유리 2 + 가운데 깨짐, 광고판(sign1), 철 의자, 꺼진 전광판(가운데 살대에 매달림), 노선판(sign3), 표지(sign4).
  - 버스: 아래 띠(흰 bus2, 바퀴 구멍 아치) · 창 띠(검은 기둥 + 유리 40% 깨짐) · 위 띠(초록 bus) · 지붕 + 냉방기, 앞유리(오른쪽 깨짐)·꺼진 행선지판·범퍼·등·사이드 미러, 앞문 열림(접힌 문짝)·가운데 문 닫힘, 문 계단, 바닥·바퀴집, 좌석 12 + 운전석·계기판, 손잡이 기둥, 바퀴 4 (r 1.7).
  - 재질 = 약국 키 + UV 스케일 (ext 9, trim 10, floor·plaster·ceil 16, roof 32, metal·shutter 6, bus 12) → 맵 SA 를 그대로 Clone 할 수 있게. 소품·버스 재질: paint wood dark box fabric plastic mirror paper lamp bus bus2 seat rubber.
  - 검사: `overlap_check` (모델마다 메시를 하나로 합쳐 월드 자리로 옮긴 뒤 — 재질별로 나눈 열린 조각은 거짓 경보) **0**, `coplanar_check` **SAME 0**. 맞붙은 안 보이는 면은 `cull_hidden()` 이 지움 (마주 보며 한 면에 다 덮인 축 정렬 면, 덮는 면이 유리면 안 지움) 1,386개 → 남은 HIDDEN 120 (여러 면에 걸친 작은 접촉). 검사 러너는 스크래치패드였음 — 다시 하려면 `build_shopstrip()` 를 CULL=False 로 한 번 → 합쳐서 `check_overlaps`, CULL=True 로 → `check_coplanar`.
  - 결과 54 메시, 1.39만 삼각형 (최대 1.7k). 그룹 에셋 **82659292520643** (ShopStrip_Shell).
  - Studio: `Workspace.ShopStrip` 안 West·East·BusStop·Bus 모델 (CanCollide·CanQuery 끔, 유리 Glass 0.6, 거울 Reflectance 0.4, 임시 색 = 재질별 RGB). `ShopStrip.Collision` = 블록아웃 128 파트 복제 (투명). **`ShopStrip_Blockout` 은 ServerStorage 로 옮김.**
  - 길 찾기 `scripts/shopstrip_pathtest.lua` (16개, 그대로 execute_luau) → **16/16 성공** (블록아웃 뺀 상태). 처음 "보도→분식집 안" 시작점이 정류장 의자 위라 −580 으로 옮김.
  - 확인 캡처 1장: 배치·방향 정상. (화면 위쪽에 큰 흰 사각 테두리 선이 보였음 — 이번 메시가 아님, 자리 표시/다른 것으로 보임. 텍스처 세션에서 확인)
- **텍스처 완료 (2026-12-09, place 버전 188)**:
  - 맵 SA 그대로: trim·floor·plaster·ceil·roof = `Workspace.Pharmacy` 의 같은 이름 MeshPart SA 를 **Clone** (= 병원 본관 ID, trim SA Color 0.95 그대로), Material·Color 도 약국 것 복사 (Concrete, 흰색).
  - ⚠ **ext 는 SA 없음**: 약국·카페·마트 바깥벽은 원래 SA 없이 `Concrete` + MaterialVariant `Town_Plaster` + 색 (0.588,0.569,0.533) → ShopStrip ext 도 똑같이 맞춤 (인수인계에 "약국 SA" 라 적은 건 틀렸음).
  - 새로 구움 `scripts/shopstrip_textures.py` (명령줄 `python scripts/shopstrip_textures.py [이름…]`, office_textures 도구 import, 출력 `exports/textures/shopstrip/`): shutter(도금 골판 + 작은 녹 점) · metal(산화 알루미늄, **메탈니스 0.45** — 0.85 면 화면에서 하늘색으로 하얗게 뜸) · sign1..6 Color + sign Normal·Roughness 공유 (글자 없는 바랜 칠, 4 스터드 반복이라 잔결만) · paint(흰 칠 금속: 냉장고·세탁기·버스 안쪽) · plastic · bus(초록) · bus2(흰, 바퀴 쪽 길 때 = 높이 1.2~3.2) · seat(파란 버스 좌석). 평균 색은 이웃(약국 셔터 0.55·금속 0.43)에 맞춤.
  - 그룹 업로드 ID = `exports/texture_ids.json` **"ShopStrip"** (Office 키와 따로). metal 은 2판 (1판 Roughness 받기 실패 + 너무 반사) — 2판 Metalness·Roughness 는 올릴 때 Reviewing 이었지만 Studio 에서 받기 Success 확인.
  - 사무실 소품 SA 재사용 (Office.Props 의 SA Clone): wood·box·paper·dark, rubber = p_dark × 0.6, fabric = p_fabric × (0.97,0.82,0.71) 따뜻한 회색.
  - SA 없음 (의도): glass·lamp·mirror·ext. shutter·metal MeshPart Material = Metal (소리용).
  - 확인 캡처: 흰색 없음 (새 SA 붙인 직후 몇 초는 흰색 → 다시 찍으면 정상), 버스·정류장·셔터·간판 정상.
  - **흰 사각 테두리 선 정체** = `Workspace.BuildingPlanMarkers` 안 건물 계획 표시마다 있는 **SelectionBox** (사용자 것, 안 지움). 그 중 "[메인] 사무실 빌딩" 은 Studio 에서 선택돼 있었음.
- **덩굴 완료 (2026-12-09, place 버전 190)** — 사용자 "사무실하고 상가에 이끼가 없어, 저번 분석 패턴대로" → 범위를 물으니 **"덩쿨만 해줘"** → 카페·소방서·백화점·BK 와 같은 **시청 결 덩굴만** (땅 이끼 G_Moss·옥상 이끼 없음).
  - 러너 `scripts/office_shop_ivy_ch.py` (`D:lender.exe -b --factory-startup --python scripts/office_shop_ivy_ch.py -- Office ShopW ShopE`): office_build / shopstrip_build 로 빌드 → map_overgrowth·hospital_ivy_ch exec → `ground_moss`·`_moss_atlas` 를 빈 함수로 바꿈 → `configure` → `grow_site_ch(H, bands, seed, f)` → `ivy_stats` → `export_hospital_ivy` (`exports/<키>_IvyCH.fbx`·`_centers.json`, centers = 모델 로컬). 상가는 Blender 에서 두 블록이 같은 자리에 겹쳐 만들어지므로 블록마다 따로 컬렉션에 넣고 나머지를 지움.
  - 상가 설정: 설계 lx = 로컬 x, lz = 32 − 로컬 z (앞 = lz 0), W 132(서)·140(동), D 32, H 17.3, 띠 [13.6], wall_tol 3, LPS 0.55, f 서 0.27·동 0.32, seed 811·821. NOGO: 가게 입구(편의점·미용실·부동산 높이 10.5, 철물점 반 셔터 7.8, 분식집 앞 19), 뒷문 6곳, 동쪽 뒤 철계단, **분식집 안 기울어진 지붕판**(잎이 흩어져 떠 보였음), **버스 정류장·표지 기둥 자리**(벽 밑 덤불이 정류장으로 들어갔음). 세탁소 내린 셔터에는 덩굴 허용.
  - 결과: 서 잎 2.3천 (칸당 19.9/16/43, 땅 22%), 동 2.2천 (20.8/17/46, 20%). 그룹 에셋 서 **78700214671155** · 동 **112036430351728** (서 1판 127094403729070·2판 133320366397358 은 안 씀).
  - Studio: `ShopStrip.West/East` 안 `ShopW_CH_I1_IvyLeaves/_IvyStems`·`ShopE_CH_I1_…` — 카페 I1 잎·줄기 Clone + `ApplyMesh` + Size = MeshSize + 잎 TextureID 77669247244330, CFrame = 모델 원점 + centers (회전 없음), 충돌·쿼리·터치 끔. 버스·정류장에는 덩굴 없음.
  - 검사: Studio 에서 잎·줄기 점 표본(6개마다) 반지름 0.15 안 다른 물체 → 보도 윗면(벽 밑 덤불이 임시 땅 판 0.45 기준이라 보도 0.5 에 살짝 묻힘)·풀 무더기뿐. 확인 캡처: 벽·셔터에 붙음, 정류장 안 잎 없음.

## 0-13. 사무실 빌딩 (2026-12-09, **완료 — 메시·소품·텍스처·덩굴 place 버전 190, 몬스터 확인**)
- **몬스터 확인 끝 (2026-12-09)**: `ServerStorage.Assets.Enemies.OfficeHusk` (MeshPart 44, 정장·흰 셔츠·넥타이·바지·화면 머리, 기어 3, 속성 GearPitch 1) = 야근 망자. 데이터 `ReplicatedStorage.Shared.Data.Enemies.Tower` 의 `id = "office_husk"`, `name = "Overtime Husk"`(언어 `Enemies.OvertimeHusk` = 야근 망자), `model = "OfficeHusk"`, scale 1.5, 레벨 2, 체력 100 으로 이미 이어져 있음. 새로 만들 것 없음.
- **덩굴 완료 (2026-12-09, place 버전 190)** — 시청 결 덩굴만 (땅·옥상 이끼 없음, 사용자 "덩쿨만"). 러너 `scripts/office_shop_ivy_ch.py -- Office` (0-14 덩굴 항목 참고): 설계 lx = 로컬 x, lz = 130 − 로컬 z (남쪽 뒤벽 = lz 0), W 220 D 130 H 83.5, 띠 [19.3, 35.3, 51.3, 67.3], wall_tol 16, **f 1.1 · LPS 0.6**, seed 711. NOGO = `WINDOWS` 중 창이 아닌 것(문·셔터·통로·로비 유리벽) 앞 + 북쪽 정문 경사판·차양.
  - 결과 잎 **1.91만** (칸당 20.8/14/49, 땅 11% — 시청 20.3/10/49/14%), 잎 삼각형 7.6만 + 줄기 3.4만. 메시 I1~I5 (잎 4,400 한도). (f 0.8 은 1.48만·17.9/13/40 으로 다른 건물보다 성겨서 올림.)
  - 그룹 에셋 **131920068946629** → `Workspace.Office` 안 `Office_CH_I1~I5_IvyLeaves/_IvyStems` (10 메시, 원점 (−646.59, 0.5, 100) + centers).
- **다시 만든 메시 (2026-12-09)**: `scripts/office_build.py` 를 새로 씀 (다른 build 스크립트 exec 안 함, 병원 칸 격자 방식 복사).
  - 원본 = `scripts/data/office_blockout.txt` (Studio `ServerStorage.Office_Blockout` 1,609 파트 내보낸 것. 형식: `이름|층|B/W|투명도|A|x0|x1|y0|y1|z0|z1` 또는 `…|R|cx|cy|cz|sx|sy|sz|회전 9개`, lx/ly/lz).
  - 좌표 하나: 모델 로컬 = lx/ly/lz, 원점 월드 (−646.59, 0.5, 100), Blender = (−lx, lz, ly). `exports/Office_centers.json` = 메시마다 꼭짓점 범위 가운데(로컬) → MeshPart CFrame = 원점 + 가운데 (회전 없음). 확인: 옥상 레이 80.8, 서쪽 띠 −647.09 (= 외벽 + 0.5).
  - 블록아웃 → 격자: Ext·Parapet·StairHouse·MachineRoom=EXT, Slab·지붕=SLAB, Wall·CoreWall·StairWall·PassageWall·StairDivider=INT, Column, Canopy·StorefrontPost=TRIM, ElevDoor·ElevCar=METAL. 행 전부 격자에 들어감 확인(빈 칸 0).
  - 규칙으로 더한 것: 층 사이 노출 골재 띠(바깥 0.5, 24 스터드마다 이음 홈) + 굽돌 + 갓돌, 창 141곳 분류(창·로비 유리벽·문·셔터·통로) → 창틀·멀리언·트랜섬·창턱·물끊기, 유리(50% 멀쩡/35% 깨진 조각/15% 없음), 로비 유리벽(문 칸 lx 75.5..88), 바깥문 틀·비막이, 하역장 셔터(7.8 까지 내려옴), 실내 문틀 67, 계단 16단 × 9, 회의실 유리벽 64(틀·멀리언), 아트리움 유리 난간, 계단 난간, 옥상 계단실·기계실 갓돌, 출입 경사판 4.
  - 면 재질 12: ext·band·trim·plaster·ceil·roof·carpet·stone(로비·엘리베이터 홀)·tile(1층 나머지·화장실)·conc(계단·하역장·설비실·통로)·server(5층 서버실)·metal + glass. UV: ext 32 (벽면마다 오프셋), band 16×8 (홈으로 나뉜 판마다 오프셋·뒤집기), plaster 16 (v = 층 바닥에서 높이, 평면마다 오프셋), 바닥·천장 월드 좌표.
  - 결과: 층 × 재질 63 메시, 9.1만 삼각형 (최대 8.6k/메시). 그룹 에셋 **70499262321904** (Office_Shell2).
  - Studio: `Workspace.Office` 안 옛 메시 6개 지우고 새 63개 (CanCollide·CanQuery 끔, 유리 Glass 0.6). `Office.Collision` = 블록아웃 파트 그대로 복제 1,596 Box + 13 Ramp(계단 9·경사판 4, 쐐기) + 바깥 띠·멀쩡한 창 145 Box. **`Office_Blockout` 은 ServerStorage 로 옮김** (길 찾기가 블록아웃에 기대지 않게).
  - 길 찾기 (반지름 1.5, 점프 없음, 블록아웃 뺀 상태) 18개 전부 성공: 보도→로비, 로비→2층, 2층→5층 임원실, 5층→옥상, 4층→식당, 식당→통로·주방·하역장, 동쪽 밖→식당, 통로 북→남, 통로→로비, 하역장→남쪽 밖, 서쪽 밖→복도, 로비→경비실, 복도→우편실, 5층→서버실, 2층 북→남, 3층→엘리베이터 칸. (시험점이 안내 데스크·식탁 안이면 NoPath — 점 잘못.)
  - **소품** `scripts/office_props.py` (`make_props()` → `export_props()`, office_build 다음 같은 blend 에서): 블록아웃 소품 행마다 그 상자 안에 모양 — 책상 223(서랍·가림판·모니터 75%(일부 엎어짐)·키보드·서류, 앞 빈 쪽에 의자 85%(12% 넘어짐), 칸막이 안 의자 자리 2.3 이라 검사 1.9), 칸막이 366(천 + 알루미늄 테두리), 쓰러진 칸막이 27(바닥에 누움, 0.03 묻힘), 식당 탁자 15 + 스툴, 회의 탁자 9 + 의자(벽 겹침 검사), 소파 4, 화분 2(마른 덤불), 안내 데스크(앞 = 정문 쪽), 배식대 3, 창고 선반 6(상자), 사물함, 팔레트 2, 서버 랙 8줄(뜯긴 서버), 실외기 8(팬), FRP 물탱크 + 다리 4, 임원 책상. 개수 블록아웃과 전부 같음. 48 메시, 10.5만 삼각형 (최대 15.2k). 그룹 에셋 **106912253707671** → `Workspace.Office.Props` (충돌 없음, 재질은 Roblox 기본 재질 + 색 — 텍스처 단계에서 다시 볼 것).
  - **바탕 텍스처 완료 (2026-12-09)**: `scripts/office_textures.py` (명령줄 `python scripts/office_textures.py [이름 …]` → `exports/textures/office/<이름>_{Color,Normal,Roughness[,Metalness]}.png`, 1024, 이음매 없음) 12종 39장 → 그룹 Image 업로드 전부 Approved, ID 는 `exports/texture_ids.json` "Office". Studio `Workspace.Office` MeshPart 이름 끝(`_ext`·`_band`… ) 으로 SA 57개 + 경사판(ramp)은 conc SA 복사, 유리는 SA 없음. 색 흰색·SmoothPlastic.
    - 1차 확인 캡처 뒤 고침: 띠 골재가 너무 크고 밝아 자갈처럼 보임 → 알갱이 작게·톤 낮춤·Normal 세기 4, 외벽 덜 밝게 (158,153,144), 화강석 거칠기 올림(너무 반짝), 카펫 짙은 청색 → 회청색. 2차 ID 로 바꿈.
    - ⚠ 이미 있는 SA 의 맵 ID 만 바꾸면 편집 화면에 흰색으로 나옴 → **SA 를 Clone 해서 새로 붙이면** 바로 보임.
  - (place 저장함, 버전 178)
  - **데칼 완료 (2026-12-09, place 버전 179)**: 아래 계획대로 만듦.
    - 이미지 `scripts/office_decal_tex.py` 15종 (rain splash ceil_hole debris ceil_stain troffer wall_stain carpet_stain carpet_gone dust oil server_gone roof_bare roof_puddle rust) → 그룹 업로드, ID `exports/texture_ids.json` "Office" 의 `decal_<종류>.Id`. troffer 는 변형 0 이 글자처럼 보여 다시 올림(76644331037374, 올릴 때 Reviewing — 흰/빈 칸으로 보이면 승인 대기).
    - 자리 `scripts/office_decals.py` (seed 23) → `exports/Office_decals.json` 292개 (rain 48 · splash 10 · ceil_hole 30 · debris 19 · ceil_stain 30 · troffer 20 · wall_stain 25 · dust 30 · carpet_stain 32 · carpet_gone 20 · oil 6 · server_gone 3 · roof 6/5/8). 검사 = 데칼 3×3 점이 같은 평면·허용 재질 면 위(가장자리 여유 0.04 — 창턱 밑 띠 윗변 y0−0.1 이라 위 = y0−0.2).
    - Studio `Workspace.Office.Decals` = Part(투명, 0.02) + Texture(Front), `CFrame.fromMatrix(원점+p, u×(−n), u, −n)`, StudsPerTile = 폭·높이 ×2, Offset = (c%2)·w, ⌊c/2⌋·h. **캡처로 확인**: 빗물 줄 창턱 밑에서 아래로 바름, 조명 커버가 천장 조명 칸에 정확히 맞음(미러 아님), 카펫 빠진 칸 격자 맞음. 다시 놓으려면 json 을 Luau 문자열로 바꿔 같은 방식(이번 세션 코드: 한 줄 = 종류번호 칸 p n u w h a).
    - 아쉬운 점: 바닥 데칼 일부가 칸막이·책상 밑에 가려짐(소품 자리 안 피함). 빗물 줄은 사용자 요청으로 진하게 고침(알파 최대 0.95·색 더 어둡게, Texture 투명도 ≤0.08, 새 ID 139436341527149, place 버전 180).
  - **소품 텍스처 완료 (2026-12-09, place 버전 181)**: `scripts/office_prop_textures.py` (명령줄 `python scripts/office_prop_textures.py [재질 …]`, office_textures.py 도구 import) → `exports/textures/office/p_<재질>_{Color,Normal,Roughness[,Metalness]}.png` 15종 48장 (metal·paint·steel 금속 맵). 4 스터드 타일이라 잔결(나뭇결·천 평직·기공·오렌지 필)과 약한 먼지만, 평균 색은 `P_RGB` 에 맞춤 (`fin()` 에서 채널 평균 보정). 그룹 업로드 ID = `exports/texture_ids.json` "Office" 의 `p_<재질>` (p_soil Normal·p_steel Metalness 는 올릴 때 Reviewing). Studio `Workspace.Office.Props` MeshPart 48개 전부 이름 끝 재질로 SA `SA_<재질>` 새로 만들어 Clone 해 붙임, 색 흰색 (Material 은 그대로 — 소리용). 확인 캡처(2층 칸막이 가까이·중간): 흰색·깜빡임 없음, 천 짜임 보임.
  - **전체 확인 캡처 + 고침 완료 (2026-12-09, place 버전 183)**: 멀리·중간·가까이 13곳 (바깥 정면·동쪽, 로비, 3층, 서버실, 임원실, 옥상, 하역장). 흰색·깜빡임·UV 방향 문제 없음. 사용자가 고르게 한 4가지 고침:
    - **바닥이 화면에서 크게 파래짐** (조명 탓, 위를 향한 면만): 카펫 원본 (67,71,76) → 화면 (25,37,65) 짙은 남색. 그래서 카펫 원본을 따뜻하게 `base (112,98,82)` → 화면 (55,59,71) 청회색. 결 방향 톤 차 0.98·칸 랜덤 0.98~1.02·파일 결 색 0.94+0.1 로 줄여 체크무늬 약하게. (다른 바닥 재질도 같은 이유로 파랗게 보임 — 화강석 등은 그대로 둠.)
    - 실내 벽 plaster: 화면에서 거의 새하얘서 `paint (181,168,144)` + 넓은 때(grime 0.22)·걸레받이 먼지·천장 쪽 회색 진하게 → 3층 화면 (139,139,132). 로비는 누런 기운이 조금 강함(필요하면 grime 더 약하게).
    - 바깥 ext (창 위 보 띠 아래 0.7 스터드 등): 톤 띠에 맞춰 `(143,138,129)`, 기포 구멍 작게·옅게 (spots 1400, 0.5~1.3px). ⚠ 새 텍스처 붙인 직후 캡처는 아직 옛 것/흰색이 보일 수 있음 — 조금 뒤 다시 찍으면 바뀜.
    - 소품 (`office_props.py`): 화분 = 말라 죽은 관엽수 (줄기 3 → 가지 → 잔가지 끝 처진 마른 잎 + 흙·바닥 낙엽, 잎은 얇은 상자라 양면 보임, `_leaf()`). **옛 덤불이 쓰던 rng 72개를 그대로 소비**하고 나무는 자리 씨앗 `random.Random` 따로 → 다른 소품 배치 안 바뀜 (centers json 비교: plant·F5_wood 만 바뀜, F1_steel·F2_dark 크기·자리 차 0). 임원 책상 = `desk(..., top="wood", body="wood")`. 가죽 `P_RGB (0.32,0.24,0.19)` + 잔주름 진하게·닳은 곳 0.15 (0.3 이상이면 4 스터드마다 얼룩 반복·붉게 보임).
    - 적용: 새 소품 FBX 그룹 에셋 **132060114331616** 에서 바뀐 4개(F1_plant, F5_wood·laminate·metal)만 갈아 끼움 (옛 SA Clone, 설정 복사). 텍스처 새 ID 는 `exports/texture_ids.json` "Office" 의 ext·plaster.Color·carpet.Color·p_leather.
  - 몬스터: 위 확인대로 `OfficeHusk` 가 야근 망자.
  - **데칼 계획 (2026-12-09 정함, 아직 안 만듦)**
    - 이미지: `scripts/office_decal_tex.py` (새로 만들 것, 명령줄 python) → `exports/textures/office/decal_<종류>.png`. 종류마다 1024 RGBA 한 장 = **2×2 변형 4개** (칸 512, 가장자리 16px 투명 — 옆 칸 번짐 막기). **균열은 넣지 않음** (사용자: AI 티).
    - 종류 14 (대략 개수, 크기 스터드):
      | 종류 | 자리 | 개수 | 크기 |
      |---|---|---|---|
      | rain 빗물 줄 | 창의 30%, 창턱 밑 바깥 띠 면(z −0.5 / D+0.5 / x −0.5 / W+0.5), 위 = 창 y0−0.12, 띠 아래(16k−3)까지 | ~35 | 폭 창폭×0.3~0.8, 높이 2.5~6 |
      | rain(갓돌 밑) | 꼭대기 띠 77~83.5, 갓돌 밑에서 아래로 | ~12 | 1~3 × 3~6 |
      | splash 흙 튐 | 1층 바깥벽 굽돌(0~1) 위 y 1~3, 끊어서 | ~10 줄 | 6~14 × 1.5~2.5 |
      | ceil_hole 빠진 천장 텍스 | ceil 면, **2×2 격자(짝수 lx·lz)에 맞춤**, 1.9×1.9, 조명·디퓨저 칸 피함 | 층당 6 | 1.9 |
      | debris 떨어진 부스러기 | ceil_hole 밑 바닥 70% | ~20 | 2~3 |
      | ceil_stain 물 얼룩 | ceil 면 | 층당 6 | 3~7 |
      | troffer 깨진 조명 커버 | 조명 자리 (텍스처 기준 lx mod16 2..6 & lz mod16 12..14, lx mod16 10..14 & lz mod16 4..6 — **미러 가능성, 캡처로 확인**) | 층당 4 | 3.9×1.9 |
      | wall_stain 벽 물 얼룩 | 실내 plaster 면, 천장 밑에서 아래로 | 층당 5 | 2~5 × 3~8 |
      | carpet_stain | carpet 면 | 층당 8 | 1.5~4 |
      | carpet_gone 빠진 카펫 칸 | carpet, 2×2 격자 맞춤 (가끔 2칸 붙여) | 층당 5 | 2 |
      | dust 먼지·낙엽 | 바깥벽 3 스터드 안쪽 바닥 (모든 바닥 재질) | 층당 6 | 3~8 × 2~4 |
      | oil 기름 | 1층 conc (하역장 lx>131, lz>88) | 6 | 2~5 |
      | server_gone 들린 판 | server (5층 lx<58, lz>96), 2×2 격자 | 3 | 2 |
      | roof_bare / roof_puddle / rust | 옥상 roof 면 / 실외기(ACUnit lx 130~194, lz 20~28·36~44) 옆 | 6 / 5 / 8 | 3~8 / 3~6 / 1.5~3 |
    - 자리 계산: `scripts/office_decals.py` (새로 만들 것). `office_build.py` 를 **bpy·bmesh·mathutils 가짜 모듈**(sys.modules)로 막고 보통 python 으로 exec → `design()` → `_grid()` → `faces_from_grid()` 의 면(pts, 법선, 재질, 층)을 평면별로 모음 → 종류마다 무작위 자리 뽑고 **네 모서리+가운데가 같은 평면·허용 재질 면 위**일 때만, 같은 종류 최소 간격, 크기·회전·뒤집기 랜덤. 창은 `WINDOWS`(면, 층, u0, u1, y0, y1, 종류) 사용. 결과 `exports/Office_decals.json` (종류, 변형 칸, 로컬 위치, 법선, 위쪽, 폭, 높이). 월드 = (−646.59+lx, 0.5+ly, 100+lz).
    - Studio: `Workspace.Office.Decals` 폴더, 데칼마다 **투명 Part(Transparency 1, 두께 0.02, 면에서 0.02 띄워 앞면이 +0.03) + `Texture`(Face Front)** — 카페 그을음에서 확인한 방식 (MeshPart TextureID 는 알파 안 됨, SA 알파는 0.5 에서 잘림). 칸 고르기: StudsPerTileU = 폭×2, V = 높이×2, OffsetStudsU/V = 칸×폭/높이 (부호는 첫 캡처로 확인). Part CFrame = lookAt(위치, 위치+법선, 위쪽). Anchored, CanCollide·CanQuery·CanTouch·CastShadow 끔. Texture.Transparency 0~0.25 랜덤.
    - 업로드는 `scripts/upload_images.py` 로 한 번에 (CLAUDE.md "크레딧 절약").
- **텍스처 재기획 (2026-12-09, 사용자: "병원이랑 바닥이 똑같다, 줄무늬 AI 티, 제대로")**
  - 원인: 메시 6개가 전부 8 스터드 반복 평면 UV + 약국 텍스처(빗물 줄 포함) 재사용 → 폭 220 외벽에 같은 얼룩이 27번 격자 반복 = 줄무늬.
  - 원칙 4가지:
    1. **바탕 타일엔 미세 결만** (기공·골재·옅은 색 얼룩). 균열·빗물 줄·큰 얼룩은 바탕에 넣지 않음. `tex_kit.py` 4D 노이즈로 이음매 없이, 타일 크기 키움 (외벽 32×32 스터드).
    2. **칸마다 UV 무작위 이동·뒤집기**: 건물 모듈(기둥 24 × 층 16) 칸마다 UV 오프셋 랜덤 → 같은 타일이어도 이웃 칸과 안 이어져 반복이 안 보임.
    3. **높이 맞춘 한 장**: 실내 벽 v = 층 바닥에서 높이(0..16) → 걸레받이·허리 높이 긁힘·위로 갈수록 깨끗. 외벽 창 아래·위 띠도 띠 높이에 맞춤 → 빗물 번짐이 창턱 밑에서 시작.
    4. **띄엄띄엄 데칼 메시**: 알파 아틀라스 1024 한 장(4×4 칸, 크기 S/M/L) → `Office_decal` MeshPart 하나. 규칙 배치만 (창턱 밑 빗물 = 창의 30% 정도, 슬래브·창 모서리 금, 깨진 창 위 그을음, 바닥 흙 튐 띠(끊김), 실외기·배관 밑 녹물, 천장 물 얼룩, 바닥 창가 바램). 최소 간격 + 크기·회전·뒤집기 랜덤 + 밀도 상한, 면에서 0.03 띄움.
  - **사무실다운 재질** (병원·약국과 다르게): 외벽 기둥·보 = 매끈한 프리캐스트 콘크리트(따뜻한 회색) / 띠창 사이 띠 = 노출 골재 콘크리트 → `ext_col`·`ext_band` 로 나눔. 창틀 = 짙은 브론즈 알루미늄(모서리 산화, 실링 터짐). 바닥 = 2~5층 **카펫 타일**(짙은 청회색, 칸마다 결 90° 번갈아) / 1층 로비 **큰 화강석 타일** / 서버실 **이중 바닥 금속 패널** / 주방·화장실·하역장 타일·에폭시 → floor 4개로 나눔. 천장 = 600×1200 흡음 텍스 + T바. 실내 벽 = 미색 페인트 석고보드 + 검은 고무 걸레받이. 옥상 = 아스팔트 방수 시트(겹침 이음) + 고인 물 자국.
  - 밀도: 1024 (Color·Normal·Roughness, 금속 맵은 창틀·서버실만), 외벽 32 px/스터드 이상, 실내 64.
  - 확인: Blender 정면 직교 렌더(전체 폭)로 반복 격자 없는지 본 뒤 업로드, Studio 가까이(5)·중간(30)·멀리(150) 확인 캡처.
  - 순서: ① `office_build.py` 재질 나누기 + 칸별 UV 랜덤 ② `scripts/office_textures.py` 바탕 굽기 ③ 데칼 아틀라스 + 배치 ④ 그룹 업로드 + SA ⑤ 확인.
- 몬스터 = 야근 망자(OvertimeHusk, 모델 `Assets.Enemies.OfficeHusk`). 메인 건물 4채 중 마지막.
- 조사: 블록 = 보도 두 판 x −673..−530.59 / −516.59..−365 × z 40..335 (윗면 0.5) 사이에 **골목** `Alley` x −529.59..−517.59 (윗면 0) + 연석 2 (x −530.59..−529.59, −517.59..−516.59, 윗면 0.56), z 39..336. 북 = 큰길(z < 40, 건너편 병원 앞), 남쪽 z 292..332 = 자리 표시 `[보조] 작은 상가 줄 + 버스 정류장`. 건물 자리 안에 소품 없음 (치운 것 없음). `ShopRow_Site` 에 풀·나무·가로등만 남아 있음 (남쪽 끝).
- 결정(사용자): **골목 위에 걸쳐** (1층을 골목이 뚫고 지나가는 필로티 통로) · **정전된 채 버려짐** (구조 멀쩡, 유리 깨짐, 칸막이 쓰러짐) · **콘크리트 + 띠창** · 실내 **칸막이 사무실+회의실, 로비+엘리베이터 홀, 서버실+임원실, 옥상(실외기·물탱크)** 전부.
- **블록아웃** `Workspace.Office_Blockout` (Part 1,609, 충돌 있음, 폴더 F1~F5·Roof). 자리 표시 `[메인] 사무실 빌딩` 투명으로 숨김.
  - 로컬 좌표: 월드 x = **−646.59** + lx, z = 100 + lz (lz 0 = 북쪽 정면). 220×130. 바닥 윗면 F1 0.8 · F2 16.8 · F3 32.8 · F4 48.8 · F5 64.8 · 옥상 80.8 (슬래브 0.8), 난간벽 84. 바깥벽 두께 1.
  - **띠창**: 층마다 바닥+3..+11, 22 폭 창 + 2 기둥 (24 간격). 
  - **필로티 통로** lx 116..130 (연석+골목, 골목 높이 그대로), 천장 = 2층 슬래브 밑 16. 통로 벽 lx 115..116 (문: 로비 lz 20..30, 남쪽 복도 lz 88..96), lx 130..131 (문: 식당 lz 16..26, 하역장 lz 104..112). 문마다 통로 쪽 경사판 (골목 0 → 0.8, 폭 4).
  - 계단 2 (병원식 한 줄 긴 경사, 26 run / 16 rise, 두 줄 번갈아): 서쪽 방 lx 9..31 (줄 A 10..19.5, B 20.5..30, 가운데 벽 19.5..20.5), lz 46..88 (경사 lz 54..80, 참 47..54·80..87), 문 lx 15..25 북·남 (lz 46·87), **옥상까지** (옥상 계단실 y 91 지붕, 남쪽 문). 동쪽 방 lx 189..211 (문 lx 195..205), **5층까지**. 홀수 층 출발 = 줄 A 북→남, 짝수 = 줄 B 남→북. 도착 줄 낮은 끝에 난간 3.5, 맨 위 층은 가운데 벽이 난간.
  - 엘리베이터 4칸 lx 60..106, lz 64..78 (칸 61..71.25 / 72.25..82.5 / 83.5..93.75 / 94.75..105), 앞벽 문 6×9 (닫힌 문 판). **3층 3번 칸 문 비틀려 열림 + 칸이 바닥 +1 에 걸림** (칸 바닥이 통을 막아 떨어지지 않음). 옥상 기계실 lx 58..108, lz 62..80, 높이 9.
  - 1층 서쪽: 로비 lx 31..115, lz 1..64 (정면 유리 lx 36..114, 높이 13, 기둥 5, 정문 차양 lx 62..98 y 13.5), **2층까지 트인 아트리움** (2층 바닥 구멍 lx 40..110, lz 6..44 + 난간 3.5), 안내 데스크·소파·화분. 경비실 lx 1..32, lz 1..40 (문 동쪽). 화장실 lx 31..58, lz 64..88. 설비실 lx 59..115, lz 78..88. 남쪽 복도 lz 88..96 (서쪽 바깥문 lz 88..96 ↔ 통로 문). 우편·창고 lx 1..50, 경비 대기실 lx 51..115 (lz 97..129), 뒷문 남쪽 lx 30..38.
  - 1층 동쪽: 구내식당 lx 131..219, lz 1..46 (동쪽 바깥문 lz 16..24, 탁자 15), 주방 lx 131..189, lz 47..88 (배식 문 lx 150..160 + 배식창, 남쪽 문 lx 140..148), 하역장 lz 88..129 (남쪽 셔터 lx 150..164 높이 12, 뒷문 lx 196..204, 팔레트·선반). 동계단 옆 lx 211..219 틈은 식당↔하역장 샛길.
  - 2~5층 공통: 북쪽 사무실 lz 1..46 · 가운데 띠 lz 46..88 (서계단 / 유리 회의실 lx 40..58, lz 50..84 / 엘리베이터 홀 / 화장실 lx 114..146 (남녀 둘) / 유리 회의실 lx 154..180 / 동계단) · 남쪽 사무실 lz 88..129. 띠 사이 틈 8 이상 (lx 1..9, 31..40, 106..114, 146..154, 180..189, 211..219). 기둥 2×2 lx 36·84·132·180 × lz 23·108.
  - **칸막이**: 창가 두 줄만 (북 lz 5..17, 남 lz 113..125, 16×12 묶음, 높이 5.5, 책상 4, 30% 한쪽 벽 쓰러짐), 남쪽 통로 lz 92..110 에 쓰러진 칸막이 2 — **가운데는 싸움 자리로 비움**. 2층은 아트리움 자리 북쪽 묶음 뺌.
  - 5층: **임원실** lx 119..219, lz 1..45 (서쪽 문 lz 30..38, 남쪽 문 lx 195..205 = 동계단 북문과 바로 이어짐, 칸 lx 160 문 lz 20..28 → 비서실 / 임원실 책상·소파), 동쪽 회의실 = 대회의실. **서버실** lx 1..58, lz 96..129 (문 북 lx 40..48, 동 lz 104..112, 랙 8줄).
  - 옥상: 난간벽 3.2, 서계단 계단실, 기계실, 실외기 8 (lx 130..202, lz 20..44), 물탱크 (lx 149..166, lz 94..111, 다리 높이 6).
  - 검사: 다른 모델과 겹침 = 보도·연석 맞닿음(슬래브 바닥, 통로 경사판)만. 길 찾기(반지름 1.5, 점프 없음) 전부 성공: 보도 → 로비, 로비 → 서계단 → 2층, 2층 → 5층 임원실, 5층 → 옥상, 4층 → 동계단 → 식당, 식당 → 통로·주방·하역장, 동쪽 밖 → 식당, 통로 북 → 남, 통로 → 로비, 하역장 → 남쪽 밖, 서쪽 밖 → 복도, 경비실, 우편실, 5층 → 서버실, 3층 → 걸린 엘리베이터 칸, 2층 북 → 남 사무실.

## 0-12. 마트 주차장 (2026-12-09, **완성·Studio 배치 — place 저장 안 함**)
- 조사: 마트 앞 x 365..673 × z 40..200 = 빈 보도 (윗면 0.5) + 가장자리 풀뿐. 자리 표시 `[보조] 마트 주차장` 230×130 (518, 118). 맵 길가 차 = `CityRoadNetwork.RoadDressing.StreetProps` 의 Car_Sedan(26.7×8.3×11.4)·Car_Hatch(21.7×8.4×11)·Car_Truck(27.5×10.6×11.6) — 길이 = 피벗 X 축, 피벗 = 바닥, Paint 만 충돌.
- 결정(사용자): **버려진 차 많이** · 기둥 간판 · 카트 보관소·가로등 · 풀·금 간 바닥.
- **블록아웃** `Workspace.MartParking_Blockout`: 아스팔트 x 403..633, z 48..190 (윗면 0.7), 북쪽 입구 2 (x 440..470, 568..598). 주차칸 14×30 — 행 A z 48..78, 통로 78..102, 행 B 102..131, 섬 131..135 (가로등 4), 행 C 135..164, 통로 164..188, 앞 보도 188..200. 북쪽 가장자리 가로등 3, 기둥 간판 (412, 46) 높이 36, 카트 보관소 3. 맵 차 복제 21대 (칸에 45%, 통로에 비뚤게 2, 뒤집힌 해치백 1). 길 찾기: 큰길 → 서·동 출입문, 큰길 → 매장 통로 성공.
- **바닥·가로등·차 = 맵 것** (Blender 아님, 맵 결 맞추기): `Workspace.MartParking`
  - Ground: 아스팔트 Part (Asphalt + `Road_AsphaltOld1`, 도로 색) x 403..633, z 48..186 윗면 0.7 + 북쪽 입구 2. 앞 보도(z 186..200)는 원래 보도 (마트 바깥 카트가 묻히지 않게).
  - Lines: 맵 `LineWorn` 복제 129 (주차칸 선, 끊기고 바램, 투명 0.35~0.65, 바닥 0.7 + 0.025).
  - Dressing: 맵 `Road_CrackLarge` 20·`Road_Pothole` 7·`Road_HeavedSlab_A/B/C` 각 2 (B 는 원본 피벗이 위에 있어 따로 내림)·`Road_GutterDebris` 5·`AsphaltPatch` 9·`Foliage_GrassClump` 108 (섬 흙·금 옆·가장자리). 맵 조각은 도로 윗면 0 기준 → +0.7. 차·충돌·가로등 자리 피함.
  - Lamps: 맵 `StreetLamp` 6 (섬 위 3 + 북쪽 보도 3, 하나 7° 기욺) + `StreetLampFallen` 1 (섬 셋째 자리).
  - Cars: 블록아웃 차 21대 그대로 옮김. 탄 차 3 (유리·등 지움, Paint = Metal + `Car_PaintWeathered` 짙은 색, 안·테 검게). 뒤집힌 해치백 바닥 0.69 확인.
- **Blender** `scripts/martlot_build.py` (맵에 없는 것만): 기둥 간판 (판 16×8, y 24..32, 두 면 `pylon` 텍스처 "SUPER MARKET / PARKING OPEN 24H", H형 기둥 2·콘크리트 받침·볼트·사다리·발판), 연석 섬 2 (z 131..135 월드, 가운데 틈 x 511..525, 흙 윗면 1.1), 차 멈춤턱 (칸마다, 15% 없음·15% 비뚤·10% 두 동강, 쇠말뚝 머리), 카트 보관소 3 (철 파이프 6×20 + 빨간 판 + 마트 카트 3~5 겹쳐 꽂힘). 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build·mart_build·martlot_build exec → `build_lot(81)` → `export_lot()` (`exports/MartLot.fbx`·`_centers.json`·`_cols.txt`). 약 5.9천 삼각형 / 메시 7. 겹침 검사: 카트 속 작은 면(0.06 이하)만. 텍스처 `python scripts/mart_textures.py pylon`.
  - Studio `MartParking.Props` (그룹 에셋 **134275331543258**), 원점 (518, 0.5, 119) + centers. 재질: conc Concrete (맵 연석 색), dirt Mud + `Road_MudDark`, steel Metal + `OfficeF_Stainless`, pylon TextureID (`texture_ids.json` Mart.pylon). 충돌 `MartParking.Collision` 8 (간판 기둥 2·판, 섬 2, 보관소 3).
- 블록아웃은 `ServerStorage.Blockouts`, 자리 표시 `[보조] 마트 주차장` 숨김.
- 길 찾기(반지름 2, 점프 가능) 성공: 큰길 서·동 입구 → 마트 서·동 문, 큰길 → 매장 통로, 서쪽 보도 → 섬 틈 → 앞 보도, 앞 보도 동 → 주차장 서쪽, 통로 → 카트 보관소. 입구는 맵 연석(윗면 1.0) 을 넘어감 (점프 가능이라 통과).
- 확인 캡처 (큰길에서): 기둥 간판 글자 바르게 읽힘, 떠 있던 들뜬 판 2 고침.
- 다음: 사용자 확인 → place 저장.

## 0-11. 대형 마트 (2026-12-09, **완성 — place 저장 버전 156**)
- 순서(사용자): 약국 끝 → 카페는 다른 세션이 만듦 → **마트** 시작. 몬스터 = 창고 거한(StockroomBrute, 모델 약 3.9×5.5×1.4).
- 조사: 블록 = 보도 한 판 x 365..673 × z 40..335 (윗면 0.5, 평평). 북 = 큰길 (z 3..39, 중앙분리대 z −3..3), 남 = 옆길 z 336..364, 동 = 남북 큰길 x 674..726, 서 = 옆길 x 336..364. 위에 있던 것 = 풀 6 + 가로등 (391, 327) 뿐 → 건물 자리 풀 2개 (419,252)·(420,209) 치움 (Parent=nil). 자리 표시 `[메인] 대형 마트` 230×120 (518, 268) 그대로 맞음 → 투명·선 숨김.
- 결정(사용자): **남쪽에 건물 + 북쪽 주차장** (정문 북쪽, 하역장 남쪽 옆길) · **약탈 + 지붕 일부 무너짐** (창고 랙 쓰러져 미로처럼) · **1층 매장 + 뒤 창고 + 2층 사무실**.
- **블록아웃** `Workspace.Mart_Blockout` (회색 Part 117, 충돌 있음). 몸통 x 403..633, z 200..320, 바닥 윗면 0.8, 천장(지붕 밑) 20, 지붕 1 + 난간 3. 벽 두께 1.
  - 북 정면: 출입문 2 (x 430..444, 592..606, 높이 10) + 진열창 3 (x 407..427, 447..589, 609..629, 창턱 3·위 12), 문 위 차양 2 (y 12..13, 기둥) + 간판 띠 (x 470..566, 난간 위 y 24..29). 서쪽 옆문 z 248..256 + 창 2, 동쪽 창 1. 남쪽 하역 셔터문 3 (x 500..512, 522..534, 544..556, 높이 12) + 뒷문 x 420..426 (사무실 아래 창고) + 바깥 하역 앞판 x 494..562, z 320..332 + 볼라드 2.
  - 매장 z 201..280: 진열대 7줄 (x 476..560, 14 간격, z 236..272, 높이 7) + 넘어진 진열대 1, 계산대 7 (z 212..222), 고객센터 (서쪽 입구 옆), 정육·냉장 케이스 동쪽 벽·뒷벽 동쪽, 카트 더미 안·밖.
  - **무너진 지붕** x 412..462, z 228..262 (하늘 보임) — 잔해 더미 2단 + 떨어진 지붕판 2 (기울어짐) + 찌그러진 진열대 3.
  - 칸막이 z 280..281: 창고 문 2 (x 500..510, 545..555), 냉동실 문 x 598..606, 사무실에서 매장 내려다보는 창 x 410..466 (y 13..17).
  - 창고 z 281..319: 랙 높이 14 (z 287..290 두 줄, z 298..301 동쪽, z 309..312 두 줄) + 쓰러져 기댄 랙 1 (x 487..537, z ≈300), 팔레트 더미. 냉동실 x 584..632 (창고 쪽 문 z 300..306, 지붕 y 12).
  - 2층 사무실 x 404..470, z 281..319, 바닥 10..10.8, 가운데 벽 x 437 (문 z 296..302), 아래는 기둥 3 으로 트인 창고. 계단 x 472..478, z 287 (y 0.8) → 313.5 (y 10.8), 계단참 z 313.5..319, 사무실 문 z 314..318.5 (동쪽 벽).
  - 검사: 다른 모델과 겹침 = 보도 맞닿음(기울어진 판·랙·계단 끝이 바닥 밑으로 조금)만. 길 찾기(반지름 1.5, 점프 없음) 전부 성공: 주차장 → 매장, 진열대 사이, 정육 코너, 매장 → 창고, 창고 → 냉동실, 매장 → 냉동실 문, 창고 → 하역장 밖, 창고 → 계단 → 사무실, 사무실 방 → 방, 서쪽 옆문 → 매장, 뒷문 → 사무실 아래.
- **Blender** `scripts/mart_build.py` (텍스처 `scripts/mart_textures.py` → `exports/textures/mart/` sign "SUPERMARKET"·aisle 통로 번호판 1~8·prod 식료품 상자 아틀라스, 한글 없음). 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build·mart_build 순서로 exec → `build_mart(41)` → `grow_mart(63)` → `export_mart()` (`exports/Mart.fbx`·`_centers.json`·`_cols.txt`·`_ramps.txt`·`_tilts.txt`). **`blender -b --factory-startup --python <러너> < /dev/null` + timeout** (stdin 을 막지 않으면 명령이 백그라운드로 넘어감).
  - 약 5.1만 삼각형 + 덩굴 3묶음(잎 약 1.2만) / 메시 45, 18k 넘는 것 없음 (진열대 MartGW_/MartGE_, 창고 MartR_ 로 나눔). 블록아웃과 같은 배치.
  - 검사: `check_coplanar(["Mart"])` 901 → 319 (카트 겹쳐 꽂기 0.07씩 비킴, 셔터 판 앞뒤 0.08, 레일, 냉장고 끝판·뒤판, 랙 보, 하역 앞판 0.08 낮춤). 남은 것은 공용 가구(책상·상자 더미)와 작은 면(0.1 스터드² 안팎)뿐.
  - 고친 것: 넘어진 랙이 남쪽 발을 축으로 돌아 북쪽 발이 바닥 아래 2.25 → 북쪽 발(z 38.1)이 바닥에 닿게 평행 이동(충돌 Tilt 도 같이). 옆으로 누운 카트가 바닥 밑에 묻힘 → `M @ T(0,0,0.92) @ RotX(tip)`. 쏟아진 상자 눕힐 때 높이.
- **Studio** `Workspace.Mart` (그룹 에셋 **112191582378515**, PackageLink 지움). 메시 CFrame = 원점 (518, 0.5, 260) + `Mart_centers.json`, 회전 없음, 메시 충돌 끔. 재질: 카페 같은 이름 메시에서 복사(+ 덩굴 잎 TextureID·이끼 SA) 후 ext Concrete+`Town_Plaster` (0.63,0.61,0.57 회색 쪽), floor Plastic+`OfficeF_FloorTile`, ofloor 같은 MV 어둡게, stair/rubble/ceil `Town_Plaster`, rack 주황 Metal, wrap 반투명, sign/aisle/prod TextureID (`texture_ids.json` Mart).
  - 충돌 `Mart.Collision`: Col 210 + 계단 Ramp 1 + Tilt 3 (넘어진 랙·떨어진 지붕판 2). 블록아웃은 `ServerStorage.Blockouts` 로 옮김. 자리 표시는 숨긴 그대로.
  - 길 찾기(반지름 2, 점프 가능) 성공: 주차장 → 매장 통로(서·동), 매장 → 진열 통로·동쪽 청과·창고, 창고 → 냉동실·하역장 밖·뒷문 밖, 계단 밑 → 계단참 → 사무실, 매장 → 사무실, 사무실 방 → 방, 매장 → 서쪽 문 밖, 주차장 → 창고. (시험점이 진열대 안·넘어진 랙 밑이면 NoPath — 점 잘못.)
  - 확인 캡처: 북쪽 정면 간판 "SUPERMARKET" 바르게 읽힘. 안쪽 바닥이 어둡고 푸르게 보임, 벽 덩굴은 잎이 적어 줄기가 금처럼 보일 수 있음 — 사용자 의견 받아 조정.
  - 사용자 "좋아" → place 저장 (버전 156).
  - **덩굴 줄기 지움** (2026-12-09 사용자 "외관에 AI 티 나는 균열 없애줘"): 정면 검은 갈래 선 = 잎이 잘려 나가고 남은 `Mart_*IvyStems` → Studio 에서 3개 지움, `grow_mart` 도 줄기를 지우게 고침 (잎·이끼는 그대로). 다음: 마트 북쪽 주차장(보조).

## 0-9. 약국 (2026-12-09, **완성 — place 저장 버전 149** (간판·약 상자 한글 뺀 상태))
- **Blender** `scripts/pharmacy_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build 순서로 exec → `build_pharmacy(21)` → `grow_pharmacy(91, 6)` → `export_pharmacy()` (`exports/Pharmacy.fbx`·`_centers.json`·`_cols.txt`). 약 9.4k 삼각형 + 덩굴 잎 197. 텍스처 `scripts/pharmacy_textures.py` → `exports/textures/pharmacy/` (sign 간판 띠 — 2차 한글 없이 십자 + "PHARMACY" (사용자 지시), blade 돌출 간판 십자, products 약 상자 8×8 아틀라스 (2차: 이름 영어, 한글 없음 — 사용자 지시) — 전부 TextureID 용).
  - 껍데기 = 병원과 같은 칸 격자 (add/cut). 남동 깎은 벽(출입문)만 돌린 상자 (`chamfer()`), 양끝은 남·동 벽 속, 위는 지붕 속.
  - 블록아웃과 바뀐 점 없음 (계산대·창고·진열대·셔터·간판 자리 그대로). 출입문 = 유리문 2짝 (왼쪽 유리 없이 바깥으로 70° 열림), 뒷문 철문 창고 안으로 100° 열림, 늘어진 천장등 1, 남쪽 두 창·동쪽 큰 창 깨짐(틀에 조각), 동쪽 작은 창 온전(충돌 있음).
  - 검사: `check_coplanar(["Pharmacy"])` HIDDEN 0, SAME 은 소품 속 작은 면(≤0.09, 대부분 금속 선반 다리·서랍 레일). 바닥 어지름은 `blocked()` 로 진열대 밑·벽 가까이·깎은 벽 바깥 피함.
  - ⚠ 첫 판은 창고 북쪽 선반 2개가 yaw −90 이라 남북으로 놓여 북쪽 벽을 0.35 뚫음 → yaw 0 으로 고쳐 다시 빌드·내보내기·올림 (2차). 백그라운드 Blender 로 검사: 소품 중 북쪽 벽 안쪽 면(로컬 z −19.5)을 넘는 점 0.
  - ⚠ **화면 Blender 가 MCP 작업 중 자꾸 멈춤** (CPU·GPU 0% 로 굳음, 2026-12-08 22:42·12-09 00:17 등 Windows 응답 없음 기록). 같은 코드를 `blender -b` 로 돌리면 즉시 끝남 → 작업 문제 아님, 2023년판 Intel 그래픽 드라이버 의심. **빌드·검사·내보내기는 `D:lender.exe -b --factory-startup --python <스크립트>` + timeout 으로** (스크립트 안에서 위 4개 exec → build·grow·export).
- **Studio** `Workspace.Pharmacy` (그룹 에셋 2차 **76805008648155** — 1차 73023145413904 은 안 씀, 메시 24개를 같은 이름 메시의 재질·SA·TextureID 그대로 옮겨 바꿈, PackageLink 없음). 충돌은 63개 그대로 + 창고 북쪽 선반 2개 크기 (5, 8.28, 2) 로 고침. CFrame = 원점 (−402, 0.45, −80) + `Pharmacy_centers.json`. 재질: ext = 병원 `HospitalMain_Rubble` SA(시청 돔 콘크리트, 맵 상가와 같은 것) 복사, trim = `HospitalMain_F5_trim` SA, plaster/floor/ceil/roof = 병원 F1/F5 SA, sign/blade/prod = TextureID 111303457580673 (2차, 한글 뺌) / 95742971076450 / 103101156001680 (2차, 약 상자 이름 영어), 나머지 기본 재질+색. 충돌 `Pharmacy.Collision` 63 (격자 상자 + 깎은 벽 3 (Y 45°) + 소품 + 온전한 창). 블록아웃은 `ServerStorage.Blockouts` 로 옮김.
  - 길 찾기: 보도 → 진열대 사이·계산대 뒤·남쪽 통로, 안 → 창고 → 뒷문 → 진입로, 보도 → 병원 경사로, 천막 → 경사로 성공. "보도 → 창고 (−410, −92)" 는 목표점이 상자 더미 충돌 속이라 실패(경로 문제 아님).
  - 확인 캡처: 바깥(간판 "약국" 보임, 셔터·깨진 창), 안(진열대·약장·계산대·바닥 약 상자·천장 텍스) 좋음. 바깥벽 SA 가 어둡게 보임 — 사용자 의견 받을 것.
- 조사: 자리 표시 `[보조] 약국` (−414, −72) 56×40 은 진입로 동쪽 팔 ArmE (x −438..−424) 를 침범. 빈 보도 = ArmE 동쪽 x −424 ~ 옆길 연석 x −365, 병원 정면 z −110 ~ 큰길 연석 z −40 (윗면 ≈0.45). 병원 바깥 잔해 경사로 = 중심 (−388.7, 8.7, −135), 폭 24 (z −147..−123), 땅 쪽 끝 x ≈ −370 → **동쪽 x −383..−365 띠를 경사로 가는 길로 비움.**
- 결정(사용자): **1층 길모퉁이 약국** · **약탈당함** (건물은 서 있음, 진열창 깨짐, 셔터 반쯤 내려와 찌그러짐, 진열대 넘어짐, 약 상자 흩어짐, 약장 문 열림).
- **블록아웃** `Workspace.Pharmacy_Blockout` (회색 Part 49, 충돌 있음, place 저장 안 함). 자리 표시는 투명으로 숨김.
  - 바닥 x −421..−383, z −100..−60, 윗면 0.75 (보도보다 0.3 높음), 천장(지붕 밑) 16.75, 지붕 1 + 난간 2.
  - 남동 모서리 45° 깎음 (−391,−60)→(−383,−68), 가운데 출입문 폭 7·높이 9.25. 남쪽 진열창 x −418..−411, −408..−396 / 동쪽 창 z −96..−88, −84..−72 (창턱 3, 위 11). 북쪽 벽 막힘(병원 정면과 10 떨어짐). 서쪽 벽 뒷문 z −95..−91 (진입로 쪽).
  - 안: 창고 x −420..−404, z −99..−84 (문 동쪽 벽 z −95..−91, 뒷문과 이어짐). 계산대 L자 (z −84..−82, x −402..−390 + x −392..−390 z −90..−84), 뒤 약장 선반 북쪽·동쪽 벽. 판매대 진열대 2줄(높이 6, 통로 7) + 넘어진 진열대 1 + 서쪽 벽 선반 + 상자 더미 2. 간판 띠 남·동 (y 12..15, 초록), 모서리 십자 돌출 간판, 남쪽 큰 창 반쯤 내려온 셔터(y 6..11).
  - 검사: 다른 모델과 겹침 0 (보도 맞닿음만). 길 찾기(반지름 1.5, 점프 없음) 성공: 보도 → 진열대 사이, 보도 → 계산대 뒤, 안 → 창고 → 뒷문 → 진입로, 보도 → 창고, 보도 → 병원 경사로 아래, 천막 → 경사로.

## 0-8. 응급 의료 천막 (2026-12-08, **완성 — place 저장 버전 135**)
- **Studio** `Workspace.MedTent` (그룹 에셋 **123154617035593**, PackageLink 지움). 메시마다 CFrame = 원점 (−637, 0.45, −72.5) + `exports/MedTent_centers.json`, 회전 없음, 메시 충돌 전부 끔.
  - 재질: 천 A·B·통로·모래주머니 = 광장 `ReliefTent_canvas` SA 복사 (직접 만든 canvas 텍스처는 올렸지만 Studio 에서 4 스터드마다 얼룩 반복이 보여 안 씀), 뼈대 = `ReliefTent_metal` SA 복사, 십자 = MeshPart **TextureID** 92543989473872 + 색 (205,200,186) (SurfaceAppearance 로는 안 보였음), 소품 = 병원 Props 와 같은 기본 재질+색 (olive Metal, cot Fabric, tank/red SmoothPlastic, Rope Fabric 추가), 덩굴 잎 TextureID 77669247244330 / 줄기 Wood + Tree_Bark.
  - 충돌 `MedTent.Collision`: 소품 상자 `PropBox` 28 (`MedTent_cols.txt`) + 블록아웃의 천·옆벽·끝벽·무너진 천·통로 지붕·기둥 Part 88 복사(`Shell_*`, 투명). 뼈대는 충돌 없음.
  - 블록아웃은 `ServerStorage.Blockouts.MedTent_Blockout` 으로 옮김. 자리 표시 `[보조] 응급 의료 천막` 지움.
  - 길 찾기(반지름 1.5, 점프 없음) 7개 성공: 남쪽 보도 → A 북쪽 끝(A 안 곧게), A → 통로 → B (z −80..−77, 통로로 지남), 본관 앞 → A·B 북문, B → 남쪽 보도, 남쪽 보도 → 진입로 옆, A 안 남→북. **플레이 테스트 안 함.**
  - 확인 캡처: 바깥·A 안 — 침대·칸막이·등 보임, 십자 보임. 남은 것: B 찢어진 자리 젖혀진 천 조각이 하늘색으로 밝게 보임(작음, 다음에 볼 것).
  - Blender 검사: 천 ↔ 뼈대·소품 BVH 겹침 0. `check_coplanar(["MedTent"])` SAME 은 소품 안 작은 면(넓이 ≤0.06, 같은 재질 metal/olive), HIDDEN 은 줄 1 (0.06).
- **Blender** `scripts/medtent_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·medtent_build 순서로 exec → `build_medtent(12)` → `grow_medtent2(81, 9)` → `export_medtent()` (`exports/MedTent.fbx`·`_centers.json`·`_cols.txt`). 45.6k 삼각형(천 A 14.9k, B 13.5k, 뼈대 9.1k, 소품), 덩굴 잎 474. 소품 충돌 상자 28 (천막 껍데기 충돌은 블록아웃 Part 를 씀). 텍스처 `scripts/medtent_textures.py` (canvas 올리브 천 8×8 스터드, cross 빨간 십자 알파) → `exports/textures/medtent/`. **아직 Studio 에 안 넣음.**
- **블록아웃** `Workspace.MedTent_Blockout` (회색 Part 302, 충돌 있음, **place 저장 안 함**). 바닥 y 0.45(보도 윗면). 아치 = 옆벽 높이 3 + 반지름 12 반원(8 조각, 꼭대기 y 15.45), 뼈대 5.5 간격. 자리 표시 `[보조] 응급 의료 천막` 은 투명으로 숨김.
  - `TentA_Standing` cx −656 (x −668..−644), z −100..−45. 북쪽 끝 문 8×8, 남쪽 끝 입구 10×8, 동쪽 통로 문 z −80..−66 (옆벽 + 아래 아치 2조각 뺌, 높이 약 11).
  - `TentB_Collapsed` cx −618 (x −630..−606). z −100..−66 서 있음(북쪽 문 8×8, 서쪽 통로 문 z −80..−66), z −66..−47 무너짐 = 꼭대기에서 땅까지 처진 천 판 + 양옆 흘러내린 천 + 꺾인 뼈대 6.
  - `Passage` x −644..−630, z −80..−66, 덮개 y ≈10 + 기둥 4.
  - `Props`: 간이침대 A 13 / B 5 (벽쪽 2.6×6.5), 칸막이 천 2(A, 충돌 없앨 것), 선반 2(북쪽 끝 구석), 상자, 수술대(B 동쪽 벽, 가운데 비움), 바깥 발전기·물탱크(통로 북쪽), 모래주머니 3(남쪽 보도·진입로 옆), 들것 더미(통로 남쪽).
  - 검사: 다른 모델과 겹침 = 보도 윗면 맞닿음만. 길 찾기(반지름 1.5, 점프 없음) 성공: 남쪽 보도 → A 북쪽 끝, A → 통로 → B, 본관 앞 → A·B 북문, B → 무너진 천 가장자리, B → 남쪽 보도, 남쪽 보도 → 진입로 서팔 옆. (가운데 수술대가 B 안을 막아서 벽쪽으로 옮김.)
- 조사: 자리 표시 `[보조] 응급 의료 천막` (−655, −72) 110×45 는 서쪽 큰길(Road x −726..−674)을 37 침범. 실제 빈 보도 = 서쪽 연석 x −673.5 ~ 진입로 서쪽 팔 ArmW (x −600..−586), 본관 정면 z −110 ~ 큰길 연석 z −39.5 → 약 70×68. 보도 윗면 ≈0.45. 큰길 위 세단(−646, −33)은 길 위라 안 걸림.
- 결정(사용자): **보도 안에 맞춤** (x −672..−602, z −108..−42, 길은 그대로) · **아치형 야전병원 천막 2동** (각 약 24×55, 나란히 + 사이 덮개 통로, 안에 들어가 싸울 수 있게, 간이침대·칸막이·약 상자) · **한 동은 서 있지만 찢어지고 처짐, 다른 동은 뼈대 일부가 꺾여 천이 땅까지 내려앉음 (들어갈 수 있는 곳은 남김)**.
- 재질: 광장 구호 캠프 `PlazaDressing.Camp.ReliefTent` 와 같은 SA — 천 138422372252634, 금속 80247272746742 (맵 결 맞추기). 모래주머니도 같은 천 SA. 덩굴은 `map_overgrowth.Grower` 만.
- 규칙: 정문(lx 122..138 → 월드 x −544..−528)과는 멀어서 상관없음. ArmW 진입로·연석 안 막기, 메시 겹침 `check_coplanar` 0, 소품 전투 규칙(병원 본관과 같음).

## 0-7. 병원 앞 응급 차양 + 구급차 2대 (2026-12-08, 완성 — **place 저장 버전 132**)
- **place 저장 버전 122** = 병원 본관 완성 상태 (아래 0-6 의 "place 저장 안 함" 들은 이 저장으로 해결됨).
- 순서 결정(사용자): 병원 앞 보조 건물 3개 중 **응급 차양 + 구급차** 먼저 → 다음 응급 의료 천막, 약국.
- 차양 상태(사용자): **멀쩡함 + 낡음** (뼈대 온전, 녹·물 자국·떨어진 천장판, 지붕 위로는 못 올라감).
- 차양 동쪽(사용자): **응급실까지 덮고 위에 떨어진 덩어리** — 정문(lx 122..138, 월드 x −544..−528)~응급실(lx 204..216, 월드 x −462..−450)을 한 차양으로, 동쪽 끝 지붕 위에 무너진 3·4층(COLL lx 196..260)에서 떨어진 콘크리트 덩어리·철근, 천장판 한두 장 빠짐.
- 구급차(사용자): **2대** — 1대는 응급실 입구 앞에 뒷문 열린 채(들것 반쯤 나옴), 1대는 차양 기둥에 들이받고 기울어짐. 맵 차 키트 재질(`Car_PaintDusty` MV, Rubber + `Car_TireOld`), 예전 11부품·1.3k 삼각형보다 훨씬 자세히, 비율 27×11.6×9.6.
- 조사(2026-12-08): 본관 정면 = 월드 z −110 (월드 x = lx−666, z = −110−디자인z, y = 디자인y+0.5). 정문 위 작은 차양 lx 112..148, 바깥 10, y 13..15 + 기둥 2. 층 띠 y 15.4..16.6, 2층 창 아래 띠 y 20.4. 빨간 십자는 4층(y 50~62) → 안 가림. 앞마당은 보도 한 판(윗면 ≈0.45, 연석 z −40) — 옛 진입로·화단 없음 → 진입로(연석 끊김)도 이번에 만듦. `HospitalFront` 에 남은 옛 조각(ApronE, 떠 있는 GrassTuft, 포트홀) 정리 필요.
- 규칙: 덩굴은 `map_overgrowth.Grower` 만, `check_coplanar(["HospitalMain", 차양])` 로 벽 이음 확인, 정문·응급실 문 앞(문 폭+2 × 6) 비움.
- **만듦 (2026-12-08, place 저장 안 함 — 사용자 확인 후 저장)** `Workspace.HospitalFront` 안:
  - `HospitalCanopy2` — Blender `scripts/hospital_canopy2_build.py` (`build_canopy2()` 다음 `grow_canopy2()`; 먼저 hospital_main_build·hospital_main_detail·map_overgrowth exec). 본관처럼 칸 격자. lx 100..226 × lz 0..−36 (월드 x −566..−440, z −110..−74), 판 y 12.9..15.2(밑 높이 월드 13.4), 앞·옆 보 y 12.2..16.4 + 머리띠·물끊기 띠, 위로 솟은 보 3, 기둥 5 (lx 101.5/132.5/163/194/224.5, lz −34.4) + 받침·머리, 홈통 2, 꺼진 매립등 2줄. 정문 위 옛 작은 차양은 판 속에 묻힘. 응급실 쪽 앞 보에 바탕판 + 빨간 십자 + 빨간 띠, 동쪽 옆 보에도 십자. 천장 텍스(HM_ceil) 는 16 칸마다 4 스터드 단위 UV 엇갈림(반복 안 보임). 동쪽 끝 지붕 위 떨어진 덩어리 16 + 벽에 기댄 바닥판 조각 + 철근, 매달린 천장판 2·땅에 떨어진 것 4. 덩굴·이끼(병원 옥상 이끼 아틀라스 UV) — 덩굴·이끼 메시만 2차 수정본(아래). 그룹 에셋 **86384797145995** (첫 판 72075583023129 은 안 씀). 재질은 HospitalMain 메시에서 복사(ext←F1_ext, trim←F1_trim, roof←F5_roof, ceil·Panel←F1_ceil, metal←F1_metal, sign←F4_sign, Rubble/Rebar←HospitalMain_Rubble/Rebar, 덩굴·이끼←HospitalMain_C_*), 등 SmoothPlastic (196,192,176). 위치 = 원점(−536, 0.5, −175) + `exports/HospitalCanopy2_centers.json`. RenderFidelity 는 Automatic (잠깐 Precise 로 했다가 되돌림).
  - `Ambulance2_Open` (그룹 에셋 **100346780210040**) 피벗 (−483, 0.55, −92) 회전 없음(앞 = 서쪽), 차선 위 정문~응급실 사이, 뒷문 두 짝·오른쪽(병원 쪽) 옆문 열림, 뒤 동쪽 땅에 들것 넘어짐(응급실 문 앞 비움). 안에 수납장·벤치·천장등.
  - `Ambulance2_Crashed` (그룹 에셋 **85552028500796**, 첫 판 78233017688090 은 안 씀) 기둥 lx 163 (월드 −503, −75.6) 을 오른쪽 앞으로 들이받음 (앞 0.6~0.7 이 기둥에 박힘). 앞 찌그러짐·보닛 들림·오른쪽 범퍼 늘어짐·앞유리 깨짐(투명 0.5)·왼쪽 앞바퀴 펑크 0.3 + 대각선 오른쪽 뒷바퀴 0.25 처짐(한 바퀴만 펑크면 강체라 네 바퀴가 다 안 닿음) → 네 바퀴 땅과 차이 ≤0.02. 피벗(WorldPivot) = `hospital_canopy2_build.py` 의 `CRASHED_PIVOT` (= CFrame(−504.2, 0.45, −75.6)·Y 205°·(11.3, 0, 1.2)·(0, 0.079, 0)·X 1.8°·Z 1.0°). Blender 에서 `place_crashed()` 로 같은 자리에 놓음.
  - 구급차 = `scripts/ambulance2_build.py` (`build_ambulances2()`, 먼저 hospital_main_build exec). 환자칸·문은 칸 격자(띠·십자·문 홈·오목한 창이 벽 면 자체), 운전석 = 옆 윤곽 몸통 + 위가 좁아지는 유리 상자, 바퀴(트레드·휠·허브·너트 6, 뒤 겹바퀴), 경광등 바 6칸, 거울·계단·흙받이. 5.1k / 4.7k 삼각형. 재질 이름별: Paint·Stripe SmoothPlastic + MV **Car_PaintDusty2** (맵 차 72개와 같음 — Car_PaintDusty 는 금속처럼 은색으로 보여서 안 씀), Paint (214,210,200), Stripe (150,40,34), Trim (38,38,40), Glass 투명 0.2, 등류 Glass, Tire Rubber + Car_TireOld, Hub/Metal Metal, Interior Fabric, Floor SmoothPlastic.
  - 진입로 `HospitalFront.Driveway`: 아스팔트(MV Road_AsphaltOld1, 큰길 색) 윗면 0.55 — 차선 x −600..−424 × z −99..−79, 서쪽 팔 x −600..−586, 동쪽 팔 x −438..−424 (z −79..−40.5), 연석 끊은 자리 쐐기 2. 큰길 연석(x −673..−365, z −40) 을 3 조각으로 나눔. 끊은 자리 길 소품(풀·배수구 쓰레기) 7개 지움. 옛 `HospitalFront` 조각(ApronE·떠 있던 풀 18·포트홀) 지움.
  - 충돌 `HospitalFront.Collision` 21: 기둥 5 + 받침 5, 차양 통 상자, 열린 구급차 9(운전석·바닥·지붕·양옆 벽(옆문 자리 비움)·칸막이·수납장·벤치 → 안에 들어갈 수 있음), 찌그러진 차 1.
  - 검사: `check_coplanar(["HospitalMain","HospitalCanopy2"])` 차양 관련 0, 구급차 각각 SAME 0 / HIDDEN 0. BVH 로 차양 ↔ 구급차 겹침: 열린 차 0, 찌그러진 차는 기둥 충돌 부분만(의도). 본관 앞벽 덩굴 A·B 가 차양 판을 뚫던 것 → `cut_hospital_ivy()` 로 차양 판·보·기둥과 겹치거나 속에 든 면 지움(잎 −76/−85, 줄기 −60/−50).
  - **덩굴 겹침 2차 수정 (2026-12-08)**: 재현 순서 = Blender 에서 `build_hospital(11)`·`build_detail(5)` → (hospital_main_build exec 후) ambulance2_build `build("Ambulance2_Crashed","crashed")` → hospital_main_build·detail·map_overgrowth·canopy2 다시 exec → `build_canopy2(31)` → `place_crashed()` → `grow_canopy2(57)` (찌그러진 차를 표면에 넣어 키우고, 본관 메시·차와 겹치거나 속에 든 잎·줄기·이끼 원판 지움: 잎 −2, 줄기 −5, 이끼 1판) → `cut_hospital_ivy()`. ⚠ 스크립트마다 `UVS`·`Kit` 등 같은 이름을 다시 정의하므로 **빌드 바로 앞에 그 스크립트를 exec** (ambulance2 는 hospital_main_build 의 `_runs` 를 씀). 덩굴·이끼 7 메시(차양 3 + 본관 A·B 4)만 그룹 에셋 **70999709148443** (`exports/HospitalIvyFix.fbx`) 으로 올려 `ApplyMesh` 로 교체(재질 그대로, 차양 것은 원점+새 중심, 본관 것은 크기·중심 그대로). 열린 구급차와도 BVH 겹침 0. 차양 덩굴·이끼 새 중심(원점 기준): IvyLeaves (32.9779, 7.9162, 92.8035), IvyStems (32.9526, 7.8835, 95.5105), Moss (33.7159, 15.24, 82.0448). 본관 A·B 덩굴 중 차양 판 속에 중심이 든 면 0 확인. ⚠ `ApplyMesh` 는 잎의 **TextureID 를 지움** → 77669247244330 다시 넣음 (이끼 SurfaceAppearance·재질·DoubleSided 는 그대로). PackageLink 없음.
  - Blender 가 한 번 멈춰 꺼짐(180초 응답 없음) → 다시 켬. 장면은 위 순서로 다시 만들 수 있음.
  - ⚠ `insert_asset` 은 모델을 카메라 쪽으로 돌려서 넣음(이번엔 Y −19°) → 메시마다 **CFrame 통째로** 다시 넣을 것 (Position 만 바꾸면 돌아간 채로 남음 — 차양이 뒤집혀 보였던 원인).
  - 확인 캡처: 앞·옆·충돌 자리 — 깜빡임 없음, 십자·띠 보임. 위치 표시 `[보조] 응급 차양 + 구급차` 지움. **플레이 테스트 안 함.**
  - 다음: 응급 의료 천막 (−655, −72), 약국 (−414, −72).

## 0-5. 아파트 남쪽 1층 상가 줄 + 버스 정류장 (2026-11-27, 버전 93)
결정(사용자): **동쪽에 상가 줄, 서쪽은 버스 정류장·공터**, **1층 + 올라갈 수 있는 평지붕**, 가게 **섞임**(2칸 열림·2칸 셔터).
- 자리: 아파트(남쪽 면 z≈262)와 큰길(z≈337) 사이 띠, 가운데 남북 골목 x≈−540. 동쪽 덩어리에 상가, 서쪽 덩어리(x −688..−546)는 공터.
- Blender `scripts/shoprow_build.py` → `build_shoprow()` (컬렉션 `ShopRow`, 삼각형 1,744 + 덩굴), 충돌 `colstr()`. 원점 월드 **(−451, 0.5, 302)** 회전 없음, +Z = 큰길 쪽 정면. 모델 assetId 128653219011997, `Workspace.ShopRow_Site.ShopRow`.
  - 144×40, 1층 높이 16, 지붕판 16..16.8, 난간벽 18.6. 가게 4칸(폭 36, 칸막이 벽): ① 열림(깨진 유리 조각·문 없음·계산대·선반 2·상자, 간판 빨강) ② 셔터(간판 파랑) ③ 열림(계산대 살짝 틀어짐·선반·**찢긴 천 차양 3조각** + 받침 팔, 간판 크림) ④ 셔터(간판이 떨어져 셔터에 기댐). 뒷벽에 닫힌 철문 2(①·③ 뒤).
  - 지붕: 실외기 2·환기구, 이끼. 뒤(북쪽) 동쪽 끝 바깥 **철제 계단**(21단, 0.8×1.15, 옆판·난간) → 꼭대기 발판 → 뒤 난간벽 틈(x 42..46)으로 지붕. 계단 충돌은 매끈한 경사판 1장(`ColRamp`).
  - 재질 = 맵 S1~S4 건물 것 복사: SR_gwall←S1_gwall, SR_trim←S1_trim, SR_floor←S1_floor, SR_roof←S1_roof(UV 9~10), SR_metal←구호텐트 철물 SA, SR_canvas←구호텐트 천 SA, 유리 Glass 0.35, 나무 WoodPlanks, 간판 SmoothPlastic + MV Car_PaintDusty(바랜 빨강/파랑/크림).
  - 덩굴·이끼: `map_overgrowth.Grower("SR", ..., 41)` 벽 덩굴 14·늘어진 5·지붕 이끼 14. 부품 겹침 검사 **0**.
- 서쪽 공터 `ShopRow_Site.Dressing` (모두 PlazaProps): 버스 정류장(−600, 326)·벤치, 가로등 2, **불탄 버스**(−640, 300, 8°, 원래 3.4 묻혀 있던 피벗을 바닥에 맞춤), 저지 장벽 2, TreeA(−676, 280)·TreeB(−560, 291.5 — 아파트 충돌과 닿아 남쪽으로 13.5 옮김), 잡초 덤불·풀, 상가 앞뒤 풀.
- 겹침: 상가 충돌 상자 ↔ 월드 없음(풀 1개만 지움). 소품끼리·구조물: 버스 밑 풀 4, 겹친 풀 1·덤불 1 지움. **플레이 테스트 안 함**(계단으로 지붕 오르기 확인 필요).

## 0-4. 뒤집힌 면 수정 (2026-11-27, 버전 92)
- 사용자: 성당 장미창이 "메시가 겹쳐서 반짝거려". 원인: `chapel_build.py` 의 `poly()` 가 면마다 꼭짓점을 따로 만들어 `recalc_face_normals` 가 면 방향을 못 잡음 → 일부 면이 안쪽을 보고, 벽과 맞닿은 뒷면이 보여 벽면과 깜빡임.
- 고침: `solid()` 에서 Newell 법선으로 다각형 방향을 구해 윗면·밑면·옆면을 직접 바깥으로 감음(Blender 좌표 거울 변환 뒤 기준), 피라미드 지붕은 중심 기준으로 뒤집기, `finish()` 의 recalc 삭제. `map_overgrowth.py` 의 줄기 관·이끼 원판도 recalc 하지 않음(만들 때 바깥/위로 감음).
- 확인용 캡처: 장미창 깨끗함. 모델 assetId: Chapel 104233567256000, HospitalCanopy 96309918402689, Ambulance_Open 77828910470914, Ambulance_Crashed 122036211212338 (자리·충돌 그대로 교체).
- ⚠ 다음부터 Blender 메시를 면마다 따로 만들 때는 recalc 대신 감는 방향으로 노멀을 정할 것.

## 0-2. 묘지 옆 무너진 성당 (2026-11-27, Studio 저장 버전 89)

결정(사용자): 자리 = 묘지 남쪽 울타리(z −156)와 로터리 사이 빈 필지(Lot_050 근처), **본당 + 종탑**, **지붕 절반 무너짐**, **돌블록 벽 + 슬레이트 지붕**, **안에 들어감 + 종탑 오름**.

- Blender `scripts/chapel_build.py` → `build_chapel()` (컬렉션 `Chapel`, 5 오브젝트, 삼각형 2,430), 충돌 상자 목록은 `colstr()` (회전 상자는 CFrame 행렬 문자열, 94개).
  - 좌표 = Roblox 모델 로컬, 원점 월드 **(−71, 0.5, −130)** 회전 없음. +Z 남(입구·로터리 쪽), −Z 북(제단·묘지 쪽), −X 서(종탑).
  - 본당 24×40 (x ±12, z −22..18), 벽 두께 1.6·높이 14, 박공 꼭대기 24. 양 옆벽 뾰족 아치 창(폭 3, 창턱 4.5~11.5+아치 1), 버팀벽, 처마 띠. 남쪽 입구(폭 6, 높이 9 + 아치) + 문틀 + 장미창 장식(구멍 없음) + 계단판. 북쪽 박공은 위가 부서짐.
  - 지붕: 경사 약 40°, **남쪽 절반만 남음**(북쪽 끝이 들쭉날쭉), 무너진 쪽에 서까래 2쌍·마룻대 일부, 떨어진 지붕판 1장(안쪽 경사), 용마루 테두리.
  - 실내: 돌 바닥, 제단 단 + 제단, 긴 의자 8개 서 있음 + 3개 넘어짐/틀어짐, 문짝 하나 안으로 열림·하나 계단 위에 쓰러짐.
  - 종탑 x −21..−12, z 9..18, 높이 36 + 피라미드 지붕(꼭대기 45), 종 칸 4면 아치 구멍(y 30~35), 나무 종 들보 + 종. 본당 서쪽 벽 문(z 12..15, 높이 7)으로 들어감 → 나무 사다리(보이는 것) + **투명 TrussPart** 로 1층 → 층계참(y 15, 뚜껑 구멍) → 종 칸 바닥(y 30, 뚜껑 구멍).
- Studio `Workspace.Chapel_Site.Chapel` (처음 assetId 128914915498517 → 0-3 에서 교체):
  - 재질: CH_stone = 묘지 영묘 돌 SA(117495829238370, UV 8), CH_trim = 영묘 테두리 SA(124399009663796, UV 10), CH_roof = Slate + MV `Town_Slate`(120,122,126), CH_wood = WoodPlanks + MV `Shop_Wood_Boards`, CH_metal = Metal 녹 갈색.
  - 충돌: `Chapel.Collision` (상자 94 + 사다리 Truss 2). 메쉬는 충돌 없음.
  - 덩굴: `OvergrowthTool.run(성당, 29, 1.0)` → 벽 덩굴 3·늘어진 덩굴 1·풀 4·덤불 2·마른 나무 1.
  - `Chapel_Site.Dressing`: 지붕 구멍으로 자란 나무(TreeB 0.5배, 로컬 (3.5, −11.5)), 잔해 더미 3, 실내 풀·덤불 14, 입구 앞 풀 6.
  - 자리에 있던 소품(풀 5, 묘지 나무 TreeA 1)은 `ServerStorage.Chapel_RemovedDressing` 으로 옮김(속성 OriginalParent). 묘지 철책은 그대로.
- 확인용 캡처 1장(로터리 쪽 위에서) — 주변 돌 건물·묘지와 결 맞음. **플레이 테스트 안 함** (종탑 사다리로 실제 올라가지는지 확인 필요). 넘어진 의자 2개는 일부가 바닥 아래로 묻혀 있음.

## 0. 진행 중: 병원 앞 구급차 진입 차양 (2026-11-27~)

결정(사용자): 앞마당 = **구급차 진입 차양**, 상태 **멀쩡한 차양 + 잔해**, 구급차 **2대**(아직 안 만듦), **U자 진입로 + 화단**.

맵의 결(조사 결과): 건물은 회색 콘크리트 메쉬 + 공용 SurfaceAppearance(병원 `HP_part` 콘크리트 SA 125301297105006, `HP_trim` 테두리 SA 115364150156490, 이끼 SA 88648852029370, UV ≈ 16 스터드/1), 벽은 MaterialVariant `Town_Plaster`, 덩굴·이끼·나무는 `ServerStorage.OvergrowthTool` + `ShopRoadKit` 숲 소품, 광장 소품은 `ServerStorage.PlazaProps`. 차량 키트(`ShopRoadKit.Car_*`)는 텍스처 없는 단순 색(SmoothPlastic 등). 길은 Asphalt + `Road_AsphaltOld*`.
**주의**: `PlazaProps` 모델은 원래 배율이 1 이 아님 → `ScaleTo(m:GetScale() * s)` 로 상대 배율. (그냥 `ScaleTo(1.2)` 하면 풀이 수백 배로 커짐 — 실제로 겪음)

- 병원 기존 포치(입구 지붕): x −551..−487, 아래 18.5 / 위 20, 앞 z −98. 그 위 간판 MainSign(y 21.5–26.5, z −99).
- **차양** `Workspace.HospitalFront.HospitalCanopy` (Blender `scripts/hospital_canopy_build.py` → `build_canopy()`, 모델 assetId 114534610722944, 삼각형 528):
  - 원점 월드 (−519, 0.5, −82), 회전 없음 (스크립트 좌표 = Roblox 로컬 그대로, Blender 로 B() 변환).
  - 지붕판 64×32 (z −98..−66, 아래 18.5·위 20 — 포치와 이어짐), 테두리 보(높이 16.5–20.4) 서·앞·동, 앞 기둥 3개(x −548.5 / −519 / −489.5, z −69, 높이 16.5, 받침·기둥머리), 앞 받침 보, 천장 매립등 6(꺼짐).
  - 잔해: 동쪽 앞 모서리 지붕판이 깨져 나가고 앞·옆 테두리 보 끝이 부서짐 + 철근, 떨어진 지붕 조각·테두리 조각 2개(화단 위) + 잔해 더미.
  - 재질: AC_part·AC_chunkA = HP_part SA 복제, AC_trim·AC_chunkB = HP_trim SA 복제, 철근 Metal 녹색, 매립등 SmoothPlastic.
  - 충돌: `HospitalCanopy.Collision` 투명 상자(지붕판 3, 테두리 3, 기둥·받침 6, 조각 2). 메쉬는 충돌 없음.
  - 덩굴·이끼: `OvergrowthTool.run(차양, 17, 0.9)` → 늘어진 덩굴 4, 이끼 띠 7, 풀 9, 덤불 2, 벽 덩굴 1 (`HospitalCanopy.Overgrowth`).
- **진입로** `HospitalFront.Driveway`: 아스팔트(Road_AsphaltOld1) x −592..−448, z −96..−48, 윗면 0.7 + 큰길 쪽 진입부 2곳(서 x −592..−578, 동 −462..−448, z −48..−41.5). 차양 밑 차로 z −96..−78, 양쪽 팔 폭 14.
  - 화단 섬 x −578..−462, z −78..−48 (북쪽 모서리 반지름 6), 흙·잔디(Grass, 96,104,62) 윗면 1.3, 연석(Concrete 150,149,145, 높이 0.9) 둘레. 앞 기둥 3개가 화단 안에 섬.
- **화단·길 꾸미기** `HospitalFront.Greenery`: TreeA(−567,−57, 0.62배)·TreeB(−472,−57, 0.58배) — 차양 바깥 x 에 둬서 지붕과 안 겹침, 덤불 6·잡초 덤불 6·풀 28, 아스팔트 균열 2·포트홀·들뜬 판·틈새 풀 8, 잔해 더미 1.
- 확인: 확인용 캡처 1장(큰길 쪽에서) — 병원·광장과 결이 맞음. 큰길 높이에서 보면 차양 앞 보가 병원 간판(CITY GENERAL HOSPITAL) 아래쪽을 조금 가림. **플레이 테스트 안 함**.
- **구급차 2대** (2026-11-27, 버전 88) — 결정(사용자): 상자형, 2번째는 화단 연석에 처박힘, 덩굴 조금.
  - Blender `scripts/ambulance_build.py` → `build_ambulances()` (컬렉션 `Ambulance_Open`, `Ambulance_Crashed`, 각 11 부품·1,296 삼각형). 앞 = Blender +X → Roblox 로컬 −X, 크기 약 27×11.6×9.6. 운전석(바퀴 아치 깎은 옆모양), 속 빈 환자칸(바닥 매트·수납장·들것), 빨간 띠, 지붕 경광등 바(빨강/파랑), 상자 모서리 등, 뒷문 2짝·오른쪽 옆문(창·띠·손잡이), 거울·범퍼·그릴·전조등, 바퀴 4.
  - 맵 차량 키트(`ShopRoadKit.Car_Truck`)처럼 텍스처 없이 이름으로 색·재질: Paint SmoothPlastic 192,189,181 + MV `Car_PaintDusty`, Stripe 140,44,38 + `Car_PaintDusty1`, Trim 38,38,40, Glass(투명 0.2), Tire Rubber + `Car_TireOld`, Hub Metal, Interior Fabric, 경광등 Glass.
  - 모델 assetId: Ambulance_Open 136254551437819, Ambulance_Crashed 84965475226119.
  - `HospitalFront.Ambulance_Open`: 차양 밑 (−515, 0.7, −87.5), 회전 없음(앞 = 서쪽), 옆문(북쪽, 병원 입구 쪽)·뒷문 열림. 충돌은 벽마다 상자라 **환자칸 안에 들어갈 수 있음**.
  - `HospitalFront.Ambulance_Crashed`: 서쪽 진입로에서 화단 서쪽 연석에 처박힘 — 피벗 (−585.8, 0.7, −54.3), Y −120° + 앞으로 숙임 1.5°·옆 기울기 2°, 앞 범퍼 ≈ (−579, −66). 앞이 찌그러지고(오른쪽 더 많이) 앞유리 깨짐(투명 0.45), 왼쪽 앞바퀴 펑크. 충돌 = 통 상자.
  - 덩굴: `OvergrowthTool.run(차, seed, 1.6)` (작은 물체는 density 를 높여야 뭔가 생김) 후 지붕 위 나무는 지움 → 늘어진 덩굴 2·이끼 띠 1~2·벽 덩굴 1.
  - 확인용 캡처 1장(서쪽 큰길에서) — 결 맞음. 플레이 테스트 안 함.
- 남은 것(필요하면): 바닥 표시(구급차 전용 글씨), 들것·의료 소품, 병원 간판이 차양 앞 보에 조금 가리는 것.

## 0. (제거됨, 기록) 컨테이너 시장 골목 (병원 앞마당)

> **교훈 (2026-11-27)**: 새 녹슨 PBR 컨테이너가 이 맵의 결(담쟁이 덮인 단순한 건물·평평한 색, 도시 폐허)과 안 맞았음. 다음 건물은 만들기 전에 주변 기존 건물(HospitalNW·PlazaBuildings 등)의 재질·디테일 수준을 먼저 보고, 사용자에게 분위기 방향을 확인할 것.

결정 (사용자, 2026-11-27):
- 배치: 병원 입구 길(x −568~−512) 비우고 **양옆 두 덩어리**, 노점 **8칸**, 앞마당 나무 2그루는 골목 한가운데 그대로.
- 노점 종류: 대장간·수리점 / 무기·탄약상 / 고철·잡동사니 교환소 / 식료품·약·술집.
- 상태: **버려진 지 오래** (도시와 같은 결: 녹·담쟁이·잡초·찢긴 방수포). NPC 없음.
- 내부: **대부분 들어감** (8칸 중 5칸 열림, 3칸 셔터 닫힘).
- 높이: **일부 2단 + 지붕 길** (사다리·철판 다리).
- 전리품 상자: 나중에 맵 전체 배치 때 따로.
- 모양: **노점용 새 컨테이너**(긴 옆면을 잘라 위로 열어 차양) Blender 새로 제작, 색은 기존 Container_40ft 와 맞춤.
- 순서: **블록아웃 먼저** → 확인 → Blender.

블록아웃 `Workspace.MarketAlley_Blockout` (바닥 y 0.5, 앞마당 인도 위). 북쪽 줄 z −108~−96(남쪽으로 열림), 남쪽 줄 z −78~−66(북쪽으로 열림), 골목 z −96~−78 (폭 18, 파란 반투명 표시).

| 칸 | 종류 | x 범위 | 줄 | 크기 | 상태 |
|---|---|---|---|---|---|
| W1 | 대장간 | −680~−632 | 북 | 40ft | 열림, 위 서쪽 반에 20ft 2단(W1_Up) |
| W2 | 고철 교환소 | −596~−572 | 북 | 20ft | 닫힘 |
| W3 | 식료품·약 | −680~−632 | 남 | 40ft | 열림 |
| W4 | 무기·탄약 | −596~−572 | 남 | 20ft | 열림 |
| E1 | 술집 | −490~−442 | 북 | 40ft | 열림, 위 서쪽 반에 20ft 2단(E1_Up) |
| E2 | 무기·탄약 | −404~−380 | 북 | 20ft | 닫힘 |
| E3 | 고철·잡동사니 | −490~−442 | 남 | 40ft | 열림 |
| E4 | 수리점 | −404~−380 | 남 | 20ft | 닫힘 |

- 나무: 서쪽 HP_Tree3 (−614, −90), 동쪽 HP_Tree4 (−424, −92) → 각 줄의 40ft 와 20ft 사이 빈 틈(약 36)에 들어감.
- 지붕 길: 남쪽 칸 뒤(인도 쪽) 사다리(TrussPart) → 남쪽 칸 지붕(y 12.5) → 골목 위 철판 다리(6×18) → 북쪽 40ft 지붕 동쪽 반 → 짧은 사다리 → 2단 지붕(y 24.5). 서쪽은 x −640/−644/−655, 동쪽은 x −452/−456/−465.
- 겹침 검사: 기존 길 소품(쓰레기 더미 1, 풀 2)만 W1·W3 자리와 겹침 → 실제 에셋 넣을 때 지움.

### 노점 컨테이너 1차 완성 (2026-11-27, Studio 저장 버전 85)
결정(사용자): 열림 방식 **섞음**(철판 차양 / 찢긴 방수포), 색 **4색 섞기**, 표면 **새 PBR 타일 텍스처**, 닫힌 칸 **말림 셔터**(한 칸은 아래가 찌그러져 틈).

- Blender: `scripts/market_stall_build.py` (`build_all()`), 텍스처 `scripts/market_stall_tex.py` (`tex_kit.py` 먼저 exec, `build_mats()` → `bake_jobs`). 작업 파일 `exports/MarketStalls.blend`(저장소 밖).
  - 실행: `exec(open(r"D:\god\scripts\market_stall_build.py", encoding="utf-8").read()); build_all()`
  - 원점 바닥 중앙, 긴 쪽 X, 문 끝 +X, 열린 옆면 −Y → Studio 모델 로컬에서 열린 옆면 **−Z**, 문 끝 −X.
  - 구성: 모서리 주물·기둥·레일(Frame), 골판 벽(두께 있는 사다리꼴 골, 가장자리 0 인 찌그러짐), 문 끝 잠금 막대 4개·받침·손잡이, 판자 바닥(윗면 y 1.15), 얕은 골 지붕(윗면 ≈ 11.8).
  - 5종 (Studio `ServerStorage.Assets.MarketAlley`, 모델 assetId 는 `texture_ids.json` → `StallSteel.Models`):
    | 에셋 | 크기 | 열린 면 | 삼각형 |
    |---|---|---|---|
    | Stall40F | 48×12×12 | 옆판(36 길이)을 위로 들어 −110° 차양 + 받침대 2, 아래 카운터 벽(한쪽 8 비워 출입) | 5,776 |
    | Stall40C | 48×12×12 | 옆판 없음, 찢긴 방수포 차양(구멍·찢긴 끝) + 기둥 2 (골목 쪽 5.6) | 5,008 |
    | Stall20F | 24×12×12 | 철판 차양(16), 카운터 벽(한쪽 6 출입) | 3,568 |
    | Stall20S | 24×12×12 | 말림 셔터 닫힘 + 자물쇠 | 3,368 |
    | Stall20B | 24×12×12 | 말림 셔터, 왼쪽 아래가 안으로 찌그러져 틈(들어갈 수 없음) | 5,540 |
  - 삼각형이 규칙의 컨테이너 목표(2,500)보다 많음 — 골판을 안팎 두 면으로 만든 탓(칸 안에서 안쪽 벽이 보임). 8칸뿐이라 그대로 둠.
  - 겹침 검사: 오브젝트를 0.025 안으로 줄여 BVH 검사 → 0 (닿는 면만 있음).
- 텍스처 **StallSteel** (1024, 그룹 이미지, `texture_ids.json` → `StallSteel`): U = 길이 24 스터드 반복, V = 높이 12 (아래 때·물튀김, 위 녹 번짐, 세로 녹물 줄, 녹 얼룩, 페인트 벗겨짐). 색 4종 RustRed/FadedBlue/Olive/DirtyWhite + Normal/Roughness/Metalness 공유. 셔터는 창고 `WhSiding` ShutterOrange 재사용(u = 높이/9.6).
- 후처리: 이름 규칙대로 색·재질(Metal — CorrodedMetal 은 이 게임에서 분홍), 충돌은 메쉬마다 투명 상자(`<이름>_Collider`), `__NoCollide`(프레임·차양·방수포·철물)는 충돌 없음.
- 배치 `Workspace.MarketAlley` (블록아웃은 `ServerStorage.MarketAlley_Blockout_Backup` 으로 옮김):
  | 칸 | 에셋 | 색 | 중심 (x, z) | 방향 |
  |---|---|---|---|---|
  | W1_Forge 대장간·수리점 | Stall40F | RustRed | (−656, −102) | 북 줄, 180° |
  | W2_Scrap 고철 교환소(닫힘) | Stall20S | Olive | (−584, −102) | 북 |
  | W3_Grocer 식료품·약 | Stall40C | FadedBlue | (−656, −72) | 남 줄, 0° |
  | W4_Arms 무기·탄약 | Stall20F | DirtyWhite | (−584, −72) | 남 |
  | E1_Bar 술집 | Stall40C | Olive | (−466, −102) | 북 |
  | E2_Arms 무기·탄약(찌그러진 셔터) | Stall20B | RustRed | (−392, −102) | 북 |
  | E3_Junk 고철·잡동사니 | Stall40F | DirtyWhite | (−466, −72) | 남 |
  | E4_Repair 수리점(닫힘) | Stall20S | FadedBlue | (−392, −72) | 남 |
  - 2단: 기존 `Container_20ft` 를 W1 서쪽 반 위(−668, y 12.5, FadedBlue)·E1 서쪽 반 위(−478, RustRed).
  - 지붕 길 `MarketAlley.RoofPath`: 차양과 안 겹치게 다리를 칸 끝 벽 쪽으로 옮김 → 서쪽 x −635, 동쪽 x −445 (남쪽 칸 뒤 사다리 → 남쪽 지붕 → 철판 다리 5×18.4 + 난간 → 북쪽 지붕 → 짧은 사다리 x −655 / −465 → 2단 지붕). 다리·난간은 아직 Part(DiamondPlate), 사다리는 TrussPart.
  - 겹치던 길 소품 4개(쓰레기 더미·풀·갈라진 판 등)는 `ServerStorage.MarketAlley_RemovedDressing` 으로 옮김.
  - 확인: 8칸 모두 열린 면이 골목 쪽, 골목 가운데(z −87) 바닥~높이 8.5 사이 막힘 없음, 텍스처 로드 확인(확인용 캡처 1장). **플레이 테스트 안 함**.
> 대상: Studio place **"마을" (placeId 82342558870429, universe 10768843846)**. 이 place 는 코드 설정(`Shared.PlaceConfig`)에 없음 — 지금 게임에서 마을로 쓰는 곳은 실내 로비 홀인 "신이 머물렀다"(133122559439695, `PlaceConfig.TOWN`).
> 사용자가 2026-11-27 에 "②(야외 마을 place)"를 고름. 로비 홀은 이번 범위 밖.


## 0-19 ⑦-6a Kit10 도로 틈 풀·어린 나무 — 키트 제작·업로드 기록 (2026-12-12, 인수인계에서 옮김)
  - **⑦-6a Kit10 도로 틈 풀·어린 나무 — Blender·업로드·Studio 정리 끝, 다음 = 배치**
    - `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/nature_kit10_blender.py -- all` (약 1분; `export`·`prev` 따로도 됨). 재료는 새로 안 받음 (맵 결): 풀 = **Kit7 잡초 아틀라스** (Roblox SA = texture_ids "Weeds7": Color 100445979784531 · Normal 129247714631631 · Roughness 107682140192189), `card()` 는 `sidewalk_weeds_blender.py` 를 exec 해 그대로 씀. 나무 잎 = **맵 잎 육각 카드 + 77669247244330** (map_overgrowth.py 의 LEAF_HEX/LEAF_POS, 사분면 무작위). 줄기 = 덩굴 줄기와 같은 Wood + MV `Tree_Bark`, 색 149,140,130.
    - 물체 21 (원점 = 뿌리, 아스팔트 윗면 z 0, 밑동 −0.05 묻힘), 삼각형 합 12.6k:
      - 풀 7: `RG_Tuft_A` 무릎 아래 포기 (높이 1.6, 카드 20) · `RG_Tuft_B` 마른 풀 처짐 (1.0) · `RG_Tuft_C` 큰 포기+마른 잎 (1.8) · `RG_Line_A` 금 따라 3.9 길이 물결 (카드 34, 가운데 우거짐) · `RG_Line_B` 2.4 · `RG_Dand_A` 큰 민들레+꽃 2 · `RG_Patch_A` 깨진 자리 넓은 무더기 2.5×2.0. 각 104~372 삼각형. Line 은 지역 x(Blender) = 금 방향.
      - 어린 나무 4 (각 `_Bark`·`_Leaves`·`_Grass`(밑동 둘레 풀, Kit7 재질), B·D 는 `_Chunks` 들린 아스팔트 조각 추가): **Sap_A** 외줄기 4.9 (잎 110) · **Sap_B** 세 갈래 어린 나무 7.0, 수관 5.9 (잎 628) · **Sap_C** 밑에서 다섯 줄기 덤불 3.4 (잎 361) · **Sap_D** 길 쪽(Blender **+x**)으로 기울었다 위로 5.3 (잎 313). 잎 크기 0.42~0.74, 가지 끝은 잎 뭉치 안에서 끝남 (끝 잎을 끝보다 0.06 바깥에), 가지 반지름 ≥ 0.035.
      - `_Chunks`: 줄기에서 0.084(B)/0.087(D) 떨어짐 (kit10_mesh.json `chunk_clear`), 안쪽 들림 0.12~0.22, 두께 0.1 → Studio 에서 그 자리 도로 파트 Material·Color·MaterialVariant 복사.
      - 가지 이음은 부모 속에서 시작 (일부러 겹침 — 떨어져 보이지 않게). 그 밖 물체끼리 겹침 없음.
    - 결과 `exports/nature/`: `Nature_Kit10.fbx`, `kit10_mesh.json` (objects: bl_center·bl_size·tris, chunk_clear, leaf_cards), 미리보기 `prev10_eye.png`·`prev10_eye2.png`(길 눈높이, 5 스터드 사람 기둥)·`prev10_saps.png`(나무 가까이)·`prev10_grass.png`(금 따라 풀)·`prev10_top.png`. 미리보기 길 = Kit4 균열 데칼 + 아스팔트, 보도 턱 0.6.
    - 고친 것: 첫 굽기 잎 0.6~1.15 → 큰 육각 판이 보여 0.42~0.74 로 줄이고 장 수 ×1.9; 끝가지 맨 끝이 수관 밖으로 튀어나와 끝 잎을 끝 너머로·끝 뿔 길이 2r→0.8r·잎 시작 0.3→0.15.
    - **다음 할 일 (이 순서)**:
      1. ~~사용자 모양 승인~~ — 2026-12-12 "좋음, 업로드".
      2. ~~업로드·Studio 정리~~ — **끝 (2026-12-12)**:
         - 모델 `Nature_Kit10` **136972920828735** (그룹 597081155, Approved, `texture_ids.json` "_models").
         - Studio 마을 place **`ServerStorage.Assets.Kit10`** (Folder, 속성 `LeanLocal="-X"`·`Axis`·`AssetId`) → Model 11: 풀 `RG_Tuft_A/B/C`·`RG_Line_A/B`·`RG_Dand_A`·`RG_Patch_A` (MeshPart 하나, 이름 = 모델 이름) · 나무 `Sap_A`·`Sap_C` (`_Bark`·`_Leaves`·`_Grass`), `Sap_B`·`Sap_D` (+ `_Chunks`). PackageLink 지움.
         - **원점**: 모델 WorldPivot = 단위 CFrame = 뿌리, 아스팔트 윗면 Y 0. 배치 `m:PivotTo(CFrame.new(땅점) * CFrame.Angles(0, yaw, 0))`.
         - **축 (Kit9 와 같음)**: Roblox 지역 = (−bl.x, bl.z, bl.y), Size = (bl.x, bl.z, bl.y) — 21개 모두 json 과 같음. **Sap_D 기욺 = 지역 −X** (화면으로 확인) → 길 가운데 쪽을 −X 로. **RG_Line 금 방향 = 지역 X**.
         - 재질: 풀·`_Grass` = Kit7 잡초 파트 설정 그대로 (SmoothPlastic, 흰, CastShadow 끔) + `Assets.SidewalkWeeds7` 파트 SA Clone. `_Bark` = Wood + MV `Tree_Bark` + (149,140,130), 그림자 켬. `_Leaves` = **맵 TreeA PS_Tree1_Leaves 와 똑같이** (Plastic, TextureID 77669247244330, Color (163,162,165) — 흰 아님, DoubleSided, 그림자 켬). `_Chunks` = 임시 Asphalt (70,70,72) → 배치 때 그 자리 도로 파트 Material·Color·MaterialVariant 복사.
         - 모든 파트 Anchored, CanCollide·CanTouch 끔, 풀·잎 CanQuery 끔 (줄기·조각은 CanQuery 켬 — 겹침 검사에 잡힘). 나무 줄기 충돌은 배치 때 정할 것.
         - 잎 색: 하늘 시험대에서 TreeA 옆에 놓고 봄 — 같은 결, 텍스처 로드 됨. 확인 물체 지움.
      3. 배치 `scripts/town2_nature_place.lua` (새로): 풀 = **RoadDamage4 113 균열** 위 (데칼 판 안 금 줄 위 — kit4 조각 크기 w×h 와 `Road4` 종류로 긴 금은 RG_Line 을 금 방향으로 이어 붙이고, 거북등은 Tuft·Patch) + 도로 가장자리(연석 밑 0.5~1.5) 띄엄띄엄. 어린 나무 = 연석 밑·보도 빠진 판(Kit5 M)·중앙분리대 틈·폐차 옆 등 드물게 (길 하나 2~5그루, 교차로·횡단보도 안 됨), Sap_D 는 길 가운데 쪽으로 기울게. 겹침: ⑦-5 처럼 GetPartsInPart + **CanQuery 꺼진 것(RoadDamage·RoadDamage2·Wrecks 대부분·SidewalkWeeds7·Kit10 자신)은 AABB 목록** · StreetFurniture·CurbDamage8·RoadPaint 피하기 · 머리 위 고가 밑은 나무 금지 (위로 레이캐스트 8). 같은 변형 연달아·일정 간격 금지. 시험 = 큰길 서쪽 `CLIP {x0=-700,x1=-380,z0=-1215,z1=-1105}` → 사용자 확인 → 전체. 삼각형 예산: 풀 400개 이하·나무 60그루 이하 (합 15만 이하).

## ⑦-10c Kit15 설계 (2026-12-13, 끝)
    - **Kit15 설계 (다음 세션이 바로 짤 것, `scripts/campfire_build.py`, Kit13 `barricade_build.py` 구조 그대로: build/bake/prev/export, 좌표 앞 = −y·바닥 z 0·원점 바닥 가운데, 내보낼 때 Z 180°, json off·size·tris·atlas)**:
      - 크기 기준 (스크립트 머리에 적기): 캐릭터 5 · Kit13 드럼 Ø2.25×3.5 (맵 소품은 실제보다 큼 — 드럼이 캐릭터의 0.7배, 실제 0.5배) → **1 m ≈ 3.6 스터드**로 통일. 예: 매트리스 3.2×6.6×0.7 (운하 `Camp_Bed` 4.4×6.6 참고), 모닥불 돌 둘레 바깥 Ø3.4·안 Ø2.2, 장작 Ø0.3~0.4×2.4, 통나무 의자 Ø1.1×4.6, 나무 상자 2.0×1.4×1.4, 플라스틱 의자 앉는 높이 1.6·전체 2.9, 냄비 Ø0.9, 깡통 Ø0.35×0.45, 방수포 지붕 6×8 높이 3.8 (캐릭터가 기어 들어갈 높이).
      - 모듈 계획: `CF_FireStone`(돌 둘레 + 타다 남은 장작·숯·재 더미 + 그을음 `_Soot` 판) · `CF_FireBrick`(벽돌 둘레 + 석쇠 걸침 + 냄비) · `CK_StoveTop`(드럼 위 석쇠 + 찌그러진 냄비 — **드럼통 난로는 Kit13 `DR_Burnt` 재사용**(그을린 속·재·숨구멍 이미 있음), 새로 만들지 않음) · `CK_Cans`(빈 깡통·뚜껑 따진 것·숟가락 흩어짐) · `SL_Mattress`(찢어진 매트리스 + 던져 놓은 담요) · `SL_Bedroll`(박스 깔개 + 반쯤 열린 침낭) · `SL_Tarp`(기둥 2 + 밧줄 + 땅까지 내려온 방수포, 끝을 벽돌로 누름) · `ST_Log`(통나무 의자) · `ST_Crate`(나무 상자) · `ST_Chair`(플라스틱 의자, 하나는 넘어짐 `ST_ChairFallen`) · `ST_Pack`(버린 배낭 + 물통) · `ST_Wood`(땔감 더미).
      - 아틀라스 3장 (2048): **Fire** (돌·벽돌·숯 장작·생나무·재·상자 나무) · **Soft** (매트리스 천·담요·침낭·방수포·박스 종이·배낭) · **Metal** (석쇠·냄비·깡통·플라스틱 의자·물통) + 그을음·재 가루 판 `_Soot` (RGBA 1024, Kit13 `_Dust` 방식, 땅에서 0.012 위).
      - **지킬 것**: ① Roblox 는 뒷면을 안 그림 → 방수포·담요·침낭·박스는 두께(solidify)나 닫힌 껍데기, 한 면 판은 위에서만 보이는 `_Soot` 만. ② 겹침 금지 — 쌓는 것(냄비↔석쇠, 담요↔매트리스, 장작↔돌 둘레)은 `settle()` 광선 맞춤, 모듈마다 조각 사이 BVH 겹침 0 CHK (Kit14 처럼). ③ 며칠 전 떠남 = 재는 검고 숯 빛 없음, 불빛·연기 없음. ④ 미리보기에 캐릭터 5·`DR_Burnt` 기준물 + D 뒤 평지 모형(난로·불자리·잠자리 배치). ⑤ `build export` 먼저(짧음) → `bake prev` 는 `run_in_background` (CPU, 20분 넘을 수 있음).
      - 자리 범위 (배치 세션용): 평지 y 104.5, x −56..−104 · z −2110..−2060 안 (z −2050 쪽 `빌라` 피하기), 바리케이드 줄(x −42..−53) 뒤.
    - **다음(새 세션)**: 위 설계대로 `scripts/campfire_build.py` → 미리보기 → 사용자 모양 확인.

## ⑦-10a·b Kit13·14 (2026-12-13, 끝 — 인수인계에서 옮김 2026-12-16)
  - ⑦-10a 바리케이드 자리 후보: ⑦-7 "D L2 서쪽" 끊긴 길 끝(x −40 앞, 폐차 2 비스듬히 + JerseyBarrier 2 + 모래주머니 + 철망, 끝 2~4 스터드 흙), 검문소(PlazaDressing.Checkpoint 복제본 x −48..48 z −933..−807) 둘레, 고가 끊긴 끝. 기존 맵에 모래주머니 없음 → 새로 만듦. 드럼통·철조망은 기존 맵 것 먼저 찾아보고(퀄리티 낮으면 새로) 사용자에게 물을 것. 첫 세션 시작 때 구성(모래주머니 쌓기 모양, 드럼통 녹·불탄 정도)·자리를 먼저 정하기.
  - **⑦-10a 결정 (2026-12-13, 사용자)**: 기존 부품 조사 — 검문소(`PlazaDressing.Checkpoint`, Town2 복제 `Town2_Buildings["검문소 Checkpoint"].Checkpoint`)에 `SandbagWall`(매끈한 덩어리 13×2.5×2.3)·`BarbedWire`(가시 없는 고리 10×2.6)·`HescoWall`·`JerseyBarrier`, 드럼통은 `ServerStorage.BunkerPropKit.Prop_OilDrum_Node`(2.25×3.5, 민무늬)·`Prop_BarrelStove_Node`·차고지 `BD_drum`, 운하 창고 `Yard_Sandbag`·`Bar_Barrel`(합쳐진 메시). 셋 다 단순 → **셋 다 새로 만듦, 검문소 것은 그대로 둠**.
    - 모래주머니: **벽돌식으로 반 칸씩 엇갈린 낮은 벽** (허리 높이 3~4단, 일부 터져 모래 흘러나옴).
    - 드럼통: **녹슨 것 + 불탄 것 섞기** (빛바랜 파랑·빨강·국방색 녹슨 통, 속이 그을리고 찌그러진 통, 넘어진 통).
    - 철조망: 새로 (가시 달린 코일).
    - 자리: **L2 서쪽 끊긴 길 끝 D 만** (x −40 앞, 폐차 2 비스듬히 + JerseyBarrier 2 + 모래주머니 + 철조망, 끝 2~4 스터드 흙). 검문소 둘레·고가 끊긴 끝은 안 고름.
    - **다음(새 세션)**: `scripts/barricade_build.py` (Kit12 `wall_rubble_build.py` 구조 참고, `blender -b --factory-startup --python ... -- build export bake prev`, 백그라운드) → 미리보기로 사용자 모양 확인 → 그룹 업로드 → `ServerStorage.Assets.Kit13` → D 자리 시험 배치. 크기는 아직 안 정함 — 캐릭터 키(약 5 스터드)·기존 `Prop_OilDrum`(2.25×3.5)·JerseyBarrier(높이 3)에 맞춰 첫 단계에서 정할 것 (55갤런 통 비율 지름:높이 ≈ 0.66, 모래주머니 길이:폭:두께 ≈ 1.8:1:0.4).
  - **Kit13 완성 (2026-12-13, 사용자 "좋음, 확정")** `scripts/barricade_build.py` (`cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/barricade_build.py -- build export bake prev`, 약 15분 → 꼭 백그라운드, CPU 굽기). 결과 `exports/barricade/` (올리지 않음 — 다른 PC 면 다시 실행).
    - 크기: 모래주머니 3.2×1.8×0.78, 드럼통 Ø2.25×3.5 (`Prop_OilDrum` 과 같음), 철조망 코일 Ø2.5. 미리보기에 캐릭터 5·Jersey 3 기준물 넣어 확인.
    - 원리: 부품(주머니 8·터진 주머니 2·모래 더미 3 / 드럼 6)만 UV·굽기, 벽은 부품 복제해 엇갈려 쌓고 윗단 밑면을 아랫단 표면에 광선으로 맞춤(틈으로 처짐, 파고듦 없음). 부드러운 음영.
    - 부품·삼각형: `SB_Wall_L` 4단 길이 13 높이 2.7 (6888) · `SB_Wall_S` 3단 길이 6.8 (2460) · `SB_Wall_Burst` 맨 위 터진 주머니 + 앞 모래 더미 (4564, `_Dust` 판) · `SB_Loose` 흩어진 주머니 + 터진 것 (2618, `_Dust` 판) · `DR_Blue`/`DR_Red`/`DR_OD` 선 녹슨 통 (2284) · `DR_Fallen` 녹 심한 파랑 누움 (2284) · `DR_Burnt` 불탄 통 선 것 (3076, 뚜껑 없음·속 그을음·재·숨구멍) · `DR_BurntFallen` 찌그러져 누움 (3072) · `BW_Coil_L` 길이 9 + 쇠말뚝 2 (6524) · `BW_Coil_S` 5.5 한쪽 주저앉음 (3868).
    - 텍스처 (2048): Bag 아틀라스 `BC_Bag_Color/Normal/Roughness` (모래주머니·모래), Drum 아틀라스 `BC_Drum_Color/Normal/Roughness/Metalness`, 가루 판 `BC_Dust_Color(RGBA)/Normal`. 철조망은 텍스처 없음 → 색 Rust(105,60,40) + CorrodedMetal, 충돌 없음.
    - FBX `Barricade_Kit13.fbx` (재질 이름 `Kit13Bag`·`Kit13Drum`·`Kit13Wire`·`Kit13Dust`), `kit13_mesh.json` (off·size·tris·atlas). Kit12 처럼 Z 180° → Roblox 지역 벽 앞 = −Z.
    - 남은 아쉬움 (사용자 확정함, 필요하면 나중에): 주머니 윗면 바랜 얼룩 테두리 조금 딱딱, 국방색 통에 옅은 각진 무늬, 철조망·큰 벽은 삼각형 많음(D 한 곳이라 그대로).
    - **다음(새 세션)**: ① `python scripts/upload_images.py Barricade exports/barricade/BC_*.png --prefix ...` 로 그룹 업로드(Kit12 처럼 Approved 확인 후 붙이기) ② FBX 가져와 `ServerStorage.Assets.Kit13` (SurfaceAppearance 아틀라스별, 철조망 CorrodedMetal·NoCollide, 벽·드럼은 상자 충돌 프록시) ③ D 자리(⑦-7 "D L2 서쪽", x −40 앞) 시험 배치 → 사용자 눈높이 확인.
  - **Kit13 업로드·D 배치 (2026-12-13)**: 로컬 `ROBLOX_API_KEY` 여전히 401 → MCP `open_cloud_invoke` 로 그룹 597081155 업로드, 전부 Approved·CreateEditableImageAsync 1024² 성공. 모델 **117588336028802**, 텍스처 texture_ids.json "Barricade" (Bag 3·Drum 4·Dust 2).
    - `scripts/town2_barricade_setup.lua` → `ServerStorage.Assets.Kit13` (Model 12개: `Mesh` + 있으면 `Dust` 판 + 있으면 `Col` 투명 상자 충돌, WorldPivot = 원점(바닥·벽 면), **지역 앞 = −Z**). 주의: LoadAsset 한 메시는 json off 의 (−x,−z) 자리이고 메시 정점의 앞(모래 더미)이 +Z → json off 위치에 Y 180° 돌려 넣음 (EditableMesh 정점으로 확인). 철조망 Rust(105,60,40)+CorrodedMetal 충돌 없음, SB_Loose 충돌 없음, 벽·드럼 `Col`.
    - SurfaceAppearance 가 처음엔 하얗게 보임 → SA 를 Clone 해 다시 붙이니 정상 (재업로드 필요 없었음).
    - `scripts/town2_barricade_place.lua` → `Workspace.Town2_Props.Barricade13` 14개: 기존 폐차 2대(154 픽업·215 승합, 길 끝 비스듬히)는 그대로 두고 그 뒤 흙(y 104.5, x −42..−53)에 남→북 엇갈린 줄: SB_Wall_S + BW_Coil_S(남쪽 보도 끝) · DR_Red · DR_Fallen · JerseyBarrier(검문소 것 복제) z −2093 · SB_Wall_L z −2080.5 (한 칸 뒤로) + 앞 BW_Coil_L · JerseyBarrier z −2068 · SB_Wall_Burst z −2056 (북쪽 보도 끝) · 뒤쪽 DR_Burnt·DR_OD·DR_BurntFallen·DR_Blue·SB_Loose. 앞 = +X(마을 쪽, yaw −90°). 겹침 0 (충돌 상자·메시 vs 폐차·가로시설·모든 파트).
    - 길 끝 흙 덮기(끝 모서리 2~4 스터드)는 안 함 — 줄이 끝 바로 뒤라 보도 끝 단차는 그대로 보임, 필요하면 사용자에게 물을 것.
    - **사용자 "좋음, 확정" (2026-12-13)** — 그대로. place 저장(사용자) 대기. **다음(새 세션)**: ⑦-10b 판자로 막은 창·문 (Kit14, Kit13 처럼 `scripts/<이름>_build.py` → 모양 확인 → 업로드 → 시험 배치). 첫 세션에서 구성·자리부터 사용자에게 묻기.
  - **⑦-10b 판자로 막은 창·문 결정 (2026-12-13, 사용자)**: 기존 부품 조사 — `ServerStorage.MapKits.ShopModules.Prop_WindowBoards`(8.4×8.8×0.25 납작 판 한 장, WoodPlanks 재질, 텍스처 없음, 맵에 안 쓰임)·운하 창고 `QShack_Planks`·`Canal_Plank` 뿐 → **새로 만듦 (Kit14, `scripts/boarded_build.py`)**.
    - 모양: **크기별로 섞기** — 작은 창 = 가로 판자 4~6장 살짝 기울여 엇갈려 박음(틈으로 안쪽 어둠), 문 = 가로 판자 + X자/사선 버팀, 상가 큰 유리 = 합판 몇 장 + 판자 덧댐.
    - 낡은 정도: **오래 + 일부 뜯김** — 회색으로 바랜 판자, 녹슨 못·녹물 줄, 몇 장은 한쪽 못 빠져 늘어지거나 바닥에 떨어짐, 끝 쪼개진 판.
    - 막을 곳: **창 + 문 둘 다**. 시험 자리: **작은 상가 줄 ShopStrip** (`Town2_Buildings["작은 상가 줄 ShopStrip"]`, ShopW x −828..−697 · ShopE x −672..−532, 사이 x −691..−676 은 건물 사이 골목).
    - **방향 주의**: Collision 파트 LookVector 는 −Z 지만 **앞 유리면의 바깥(길) = +Z 쪽**, **뒷벽 바깥(골목) = −Z 쪽** (바닥 레이캐스트로 확인: 바깥은 잔해 띠 y 0.75, 안쪽은 Roof 아래).
    - 잰 값 (Collision 은 안 보이는 대리 파트라 참고만, **보이는 메시로 다시 잼** — 보이는 메시는 CanQuery 꺼져 있어 잴 때만 켰다 끔):
      - 앞면: 보이는 틀·판 `ShopW/ShopE_metal·trim` 바깥 면 z −1048.7..−1049.3, 유리 `_glass` −1049.6. → 판자 뒷면은 **z −1048.6 보다 바깥(+Z)**. 바닥 y 0.6, 간판 띠(SignBand) 밑 y ≈ 10.0. 덩굴 잎 `*_CH_I1_IvyLeaves` 가 벽에서 −1044..−1048 까지 나와 있음 (x −830..−827, −734..−692, −675..−671, −633..−631, −586..−583, −534..−529) → 그 자리는 피하거나 겹침 검사.
      - 앞면에 실제로 뚫린 구멍(보이는 메시 없음, x 범위·높이): **x −816..−812.5 (폭 3.5, y 0.8..8.2 = 출입문)**, **x −570..−567.5 (폭 2.5, y 0.8..8.2 = 문)**, x −627.5..−620 (폭 7.5, y 1.2..6.8), x −602..−594 (폭 8, y 4.4..6.8 깨진 창), x −549.5..−546.5 (폭 3, y 3.6..8.2). 나머지 앞면(예: x −811..−779, −654..−638, −619..−603, −567..−550)은 `trim` 판·`metal` 틀로 이미 막힌 면.
      - 뒷면: 벽 바깥 면 z −1081.1 (두께 1), 뒷문은 보이는 문짝(`metal`·`trim`·`dark`, z −1081.3..−1081.7)이 이미 있음 — x ≈ −786..−766, −752..−742, −709..−697, −643..−632, −593..−584, −581..−568. 뒷문 구멍(Collision `BackDoorHead` 기준) 약 4×7.5 (y 0.5..8.0). 뒷골목에 플레이어가 갈 수 있는지는 아직 안 봄.
      - `BackGlass`(x −752·−764, z −1042.7)는 벽이 아니라 **버스 정류장 유리**(BusStop_glass) → 막을 대상 아님.
    - 크기 기준 (스크립트 머리에 적을 것): 캐릭터 5, 앞 구멍 폭 2.5~8 · 높이 ~7.4, 막힌 앞 칸 폭 10~16 × 9.2, 문 4×7.5. 판자는 구멍 + 양쪽 0.4~0.8 걸침, 못은 틀에 박히는 끝 쪽. 미리보기에 ShopStrip 실제 치수 모형 구멍을 넣을 것.
    - 막힌(trim 판) 앞 칸: 사용자 **"몇 칸만 덧댐"** (2026-12-13) → 덧댄 칸 모듈 2개(폭 11·15).
    - **Kit14 완성 (2026-12-13, 사용자 모양 "좋음, 확정")** — `scripts/boarded_build.py` (`cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/boarded_build.py -- build export` 는 1분, `bake prev` 는 CPU 로 약 20분 — 이 PC 는 GPU 안 잡힘). 결과 `exports/boarded/` (git 안 올림): `Boarded_Kit14.fbx`, `kit14_mesh.json`, 아틀라스 2장 `BD_Board_{Color,Normal,Roughness}.png`·`BD_Ply_*.png` (2048, 금속도 없음), `prev_*.png`.
      - 부품(L_, 굽기만): 판자 S 4.4 ×5·M 6.2 ×5·L 9.4 ×3, 사선 버팀 3(최종 각도로 구움 → 녹물이 세계 아래로), X 반쪽 2, 부러진 조각 1, 합판 3 (3.6×7.2·3.6×6.2 모서리 깨짐·3.6×7.2 물먹어 벗겨짐). 못 머리는 판자 안에, 빠진 못은 구멍 + 녹 테만.
      - 모듈 (이름 = 구멍, `hole` = 폭·높이·구멍 밑 z) — 판자 메시 `BD_x` + 합판 메시 `BD_x_Ply`(아틀라스가 달라 따로, **원점 같음**):
        `BD_Door35` (문 3.5×7.4, 밑 z 0.2: 가로 4 + 사선 + 매달린 판자) · `BD_Door25` (문 2.5×7.4: 가로 3 + X) · `BD_Win75`+`_Ply` (창 7.5×5.6, 밑 0.6: 왼쪽 합판 + 오른쪽 가로 4) · `BD_Win80` (깨진 창 8×2.4, 밑 3.8: 긴 판자 2 + 처진 1) · `BD_Win30` (창 3×4.6, 밑 3.0: 엇갈린 가로 4 + 매달린 1) · `BD_Bay11`+`_Ply` (막힌 칸 폭 11: 합판 3 + 판자 2) · `BD_Bay15`+`_Ply` (폭 15: 합판 3 + 빈 자리 가로 4 + 긴 판자) · `BD_Lean`+`_Ply` (벽에 기댄 합판·긴 판자) · `BD_Fallen` (엎어져 못이 위로 선 판자 + 부러진 조각, 바닥용). 삼각형 모듈당 0.8k~4.8k.
      - 검사 (빌드 출력 CHK): 모듈마다 조각 사이 BVH 겹침 0, 벽 쪽 y ≤ 0, 지면 z ≥ 0, 가로 판자 걸침 ≥ 0.4·못이 틀 위 — 전부 PASS.
      - **놓는 법 (다음 세션)**: 원점 = 구멍(칸) 가운데 x · 지면(Roblox y 0.6) · 벽 접촉면(Roblox z −1048.6). `CFrame.new(구멍x, 0.6, −1048.6) * CFrame.Angles(0, π, 0) * CFrame.new(off)` (json `off`, 지역 −Z = 바깥 → 세계 +Z 길 쪽). 구멍 → 모듈: x −816..−812.5 `Door35`, −570..−567.5 `Door25`, −627.5..−620 `Win75`, −602..−594 `Win80`, −549.5..−546.5 `Win30`. 덧댄 칸은 막힌 칸 2곳 고르기 (예: x −811..−779 쪽 `Bay15`, −654..−638 쪽 `Bay11` — 덩굴 잎 자리 −734..−692 등 피하고 겹침 검사). `BD_Fallen`·`BD_Lean` 은 바닥(잔해 띠 y≈0.75) 레이캐스트로 문·창 앞에.
      - 주의: 틀 바깥 면이 z −1048.7..−1049.3 로 고르지 않아 판자 뒤에 틈이 조금 보일 수 있음 (판자를 벽에 붙이지 말고 −1048.6 유지, 겹침 금지). **문을 판자로 막으면 출입 못 함** → 충돌(CanCollide)·길찾기는 다음 세션에서 사용자에게 한 번 묻기 (보기만 막고 지나가게 할지).
    - **다음(새 세션)**: 아틀라스 6장 그룹 업로드 (`python scripts/upload_images.py Kit14 exports/boarded/BD_*.png --prefix BD_ --lua`) + FBX 를 Studio 로 가져와 `ServerStorage.Assets.Kit14` (모듈별 MeshPart, SurfaceAppearance, 재질 Wood) → ShopStrip 시험 배치 → 사용자 확인.
  - **Kit14 업로드·ShopStrip 시험 배치 (2026-12-13)**: 로컬 `ROBLOX_API_KEY` 여전히 401 → MCP `open_cloud_invoke` 로 그룹 597081155 업로드 (텍스처 Reviewing 상태여도 CreateEditableImageAsync 1024² 성공). 모델 **100514838752375**, 텍스처 texture_ids.json "Kit14" (Board Color 93683238731126·Normal 111382118756601·Rough 101156373565305, Ply Color 70490562941677·Normal 83262031580744·Rough 123009903967066).
    - 사용자 결정: 판자로 막은 문은 **진짜로 막기** (못 지나감·길찾기도 막힘) → 문 2·창 3 모듈에 투명 `Col` 상자 (구멍 + 양쪽 0.2, 벽에서 앞 0..0.4, CanCollide·CanQuery). 메시는 충돌·쿼리 없음, 덧댄 칸·Lean·Fallen 은 Col 없음.
    - `scripts/town2_boarded_setup.lua` → `ServerStorage.Assets.Kit14` (Model 9개: 판자 `Mesh` + 있으면 합판 `Ply` + 있으면 `Col`, 재질 Wood, SurfaceAppearance Board/Ply). **좌표 = LoadAsset 그대로 (회전 0), 원점 = 구멍 가운데·지면·벽 면, 바깥 = 지역 +Z** (json off 의 (−x, y, −z) 자리 — EditableMesh 로 Lean 발이 +Z 인 것 확인). 놓기 `M:PivotTo(CFrame.new(구멍x, 0.6, −1048.6))`, ShopStrip 앞면은 회전 없음.
    - `scripts/town2_boarded_place.lua` → `Workspace.Town2_Props.Boarded14` 9개: Door35 x −814.25 · Door25 −568.75 · Win75 **−622.6** (+1.15 옮김) · Win80 −598 · Win30 −548 · Bay15 −803 · Bay11 −611 · Lean −784 (바닥 0.75, 판자 −0.17·합판 −0.28 벽에 붙임 — 벽 면이 y6 −1048.95 → y10.2 −1048.64 로 앞으로 나옴) · Fallen −814.25 앞 2.3 (yaw 0.35, 바닥 0.75).
    - 겹침: **렌더 정점(EditableMesh 정점 × Size/MeshSize → CFrame) 기준 0**. GetPartsInPart 는 건물 메시 충돌 껍데기 때문에 가짜 겹침이 나옴 (ShopW/E_glass·ShopW_metal) — 판단은 렌더 정점으로. Win75 창 앞 진열대(`ShopE_wood` + 투명 `Collision.S5_Display`, x −628.3..−624.3 · y ≤3.5 · z −1048.13..−1046.13) 에 판자 왼끝이 박혀 모듈을 +1.15 옮김 → 합판은 진열대 뒤(z ≤ −1048.38)로 지나가 안 닿음, 창 왼쪽에 0.7 틈. 모듈끼리 겹침 0. 텍스처 화면 확인 정상.
    - **사용자 "좋음, 확정" (2026-12-13)** — 그대로. place 저장은 사용자. **다음(새 세션)**: ⑦-10c 모닥불·야영 (Kit15, Kit13·14 처럼 `scripts/<이름>_build.py` → 모양 확인 → 업로드 → 시험 배치, 첫 세션에서 구성·자리부터 묻기). 그 전에 Kit14 를 다른 건물 창·문으로 넓힐지 한 번 묻기 (넓히면 건물마다 구멍 x·벽 면 z·방향을 다시 재야 함 — ShopStrip 은 바깥 = +Z).

## 지금 상태 옛 줄 (2026-12-18 옮김)

> **지금 상태 (2026-12-18)**: **⑦-19 주차 빌딩 입구·출구 나눔 ③ 도로 끝 — `town2_parking_road.lua` (103316953249553 새 버전): 앞마당 북쪽 z −1870 까지, 새 두 섬 자리만 비움(둘레 0.1), 옛 섬 구멍 메움, 가운데 연석 화단 섬 (x 668..710 · z −1844..−1792, 흙 + Kit10 풀 303), 북쪽 틈 문턱 경사·배수구, 남쪽 배수구 한 줄로, 노란 겹선을 앞마당 −1790 까지 = 들어옴/나감 가름 선, 요금소 정지선 2 · 화살표 6, 옛 `RP_입구선`·`RP_앞마당선` 없앰. 검사: 차 상자 13.4×27 188곳 막힘 0, 메시 밖 겹침 0, 높이 어긋남 0, 뜬 꾸밈 0, 지형 솟음 0, 풀밭 0, 길찾기 9/9 · PK STAGE 2 길찾기 66/66 · 차 상자 283곳 막힘 0 · 겹침(밖) 0. 화면 확인함. place 저장은 사용자. 다음(새 세션): ⑤ 폐차 배치.** 그 전: **⑦-19 주차 빌딩 입구·출구 나눔 ② 메시 끝 — `parking_build.py` 부스·섬·차단기 두 벌 (layout `ISL`·`ISL_IN`·`BOOTH`·`BOOTH_IN`·`BAR_OUT`·`BAR_IN`), 출구 팔 위로 들림, 입구 팔 부러져 섬 위, 지상 바닥 화살표 8 + EXIT. Parking 86267868527617 새 버전, ParkingPlace 104567144614499 다시 실행 (메시 57/57, 문짝·팔 충돌 18, 옛 MeshHold 지움, Collision 다시 숨김). 검사: 길찾기 66/66, 차 상자 283곳 막힘 0, 화면 확인함. place 저장은 사용자. 다음(새 세션): ③ 도로 (⑦-19 "입구·출구 나눔" ③).** 그 전: **⑦-19 주차 빌딩 입구·출구 나눔 ① 레이아웃·충돌 끝 — 북쪽 틈 = 입구, 남쪽 틈 = 출구, 섬 x 674..692 두 개 (차로 17.4 / 15.4, 건물 면 틈 21 / 19), 차 상자 283곳 막힘 0, 길찾기 66/66, 화면 확인함. 지금 Mesh 는 `ServerStorage.Town2_ParkingMeshHold` 에 잠깐 빼 두고 Collision 이 색 상자로 보임 (사용자 상자 모형 "좋음", place 저장은 사용자). 다음(새 세션): ② 메시 (⑦-19 "입구·출구 나눔").** 그 전: **⑦-19 주차 빌딩 입구 문턱 끝 — 사용자 "건물 들어가는 차도도 건물 옆에서 뚝 끊겨 있어": 앞마당 차도 24.6 ↔ 지상층 바닥 25.0 의 0.4 턱 + 건물 면에서 아스팔트가 뚝 끝남 → 콘크리트 문턱 경사·트렌치 배수구·들어옴/나감 가름 선 건물 안까지 (`town2_parking_road.lua` 6b, ⑦-19 진입로 2판 "입구 문턱"). 검사 입구 턱 최대 0.033/0.25 간격, 차 상자 138곳 막힘 0, 화면 확인함. place 저장은 사용자. 다음(새 세션): 요금소 차로 넓히기 여부 결정 → ⑤ 폐차 배치.** 그 전: **⑦-19 주차 빌딩 진입로 2판 끝 (2차선 + L1 T자 교차로) — 사용자 "도로가 뚝 끊기고 1차선이면 차가 못 다님, 최소 2차선, 현실성 있게". `scripts/town2_parking_road.lua` (에셋 **103316953249553**, `_G.PR_STAGE` 0/1/2) → `Workspace.Town2_ParkingRoad` (Road 165 · Paint 72 · Dress 34, 보관 86). 진입로 x 703..733 (차선 13×2), 앞마당 x 668..733. 검사: 차 상자 120곳 막힘 0, 높이 이어짐 어긋남 0, 뜬 꾸밈 0, 지형 솟음 0, 길찾기 7/7. 화면 확인함. place 저장은 사용자. **남은 문제: 요금소 차로가 차보다 좁음** (⑦-19 진입로 2판). 다음(새 세션): 요금소 차로 넓히기 여부 결정 → ⑤ 폐차 배치.** 그 전: **⑦-19 주차 빌딩 ④ 텍스처 끝 — `scripts/parking_textures.py` 전용 16종 (deck·roof·stall·rstall·ramp·ceil·core·hazard·stripe·signa..f·psign, 낡은 결), 간판 글자는 영어 (사용자 "한글 말고 영어로": 1F..5F·RF + LEVEL 1..5·ROOF, P 간판 세로 PARKING·24H). 그룹 업로드 texture_ids.json "Parking" 56장 → `parking_place.lua` `PK` 표 → ParkingPlace 104567144614499 새 버전 다시 실행: 메시 56/56, ParkingSA 32, 지도 56 PreloadAsync 실패 0. 층 판 글자 방향·천장 화면 확인함. 건물 밑 지형 풀 275칸 → 흙 (지상층 바닥을 뚫고 풀이 보였음). place 저장은 사용자. 다음(새 세션): **진입 도로·주변 길 잇기** (사용자 "도로 없이 뜬금없이 있어 이상해") → ⑤ 폐차 배치 (⑦-19 "다음").** 그 전: **⑦-19 주차 빌딩 업로드·배치 끝 — 충돌 다시 세움 (상자 606, 겹침 0, 길찾기 56/56), 모델 Parking **86267868527617** (그룹, 메시 56 → `ServerStorage.Assets.Parking`), `scripts/parking_place.py`+`parking_place.lua` → 에셋 ParkingPlace **104567144614499** 실행: `Workspace.Town2_Parking.Mesh` 56/56, Collision 투명 + 문짝·차단기 팔 충돌 18. 검사: 메시 밖 겹침 0, 길찾기 56/56, 밟는 면 메시↔충돌 12057점 중 어긋남 1 (충돌 없는 차단기 함, 일부러). 재질은 맵 것 임시. place 저장은 사용자. 다음(새 세션): ④ 텍스처 (재질 키 31) → ⑤ 폐차 배치 (⑦-19 "배치 끝").** 그 전: **⑦-19 주차 빌딩 Blender 메시 끝 — `scripts/parking_build.py` → `exports/Parking.fbx` + `Parking_centers.json` + `Parking_leaves.json` (메시 56, 삼각형 29.6k, 가장 큰 것 FrameW_conc 3.8k). 검사: SAME 0 · HIDDEN 0, 겹침 = 일부러 박은 철근 141 + 가짜 13 (한 상자를 재질로 나눔·열린 면이 판에 놓임). 미리보기 14장 직접 봄. 아직 업로드·배치·텍스처 안 함. 레이아웃 바꿈 (옥상 가로등 하나 구멍 위 → 북쪽 통로, 모래주머니 높이 2.4→1.9, 떨어진 서쪽 난간벽 충돌 0.75 더 열림) → Studio 충돌 다시 세울 것. 다음(새 세션): 업로드 → 배치 → 텍스처 (⑦-19 "Blender 메시").** 그 전: **⑦-19 주차 빌딩 상자 모형 세움 — 사용자: 주차 빌딩 먼저, 주변에 맞춰 크게(220×104), 지상+4층+옥상(층 12, 옥상 바닥 85), 동쪽 끝 직선 경사로, 서쪽 한 칸 무너짐 + 폐차. `Workspace.Town2_Parking.Collision` 606 + `CarSlots` 22 (Luau 에셋 119087129774718, `_G.PK_STAGE`). 겹침(밖) 0, 지형 솟음 0, 길찾기 56/56 (경사로 5칸·코어 2개·무너진 판 실제로 지남). 사용자 모양 확인 "좋음". place 저장은 사용자. 다음(새 세션): Blender `parking_build.py` (⑦-19 절).** 그 전: **⑦-18b 경찰서 앞 경찰차 2종 놓음 — 순찰 세단(흑백 27) 3 · 경찰 승합(흰+파란 띠 04) 2 = 5대 (`Workspace.Town2_PoliceCars`, 겹침 0, 길찾기 통과, 화면 확인함). place 저장은 사용자. 다음(새 세션): 남은 기획 건물 4채(주차 빌딩·물류 창고·빌라 2동+놀이터·무선 철탑) 중 사용자가 고름 — 크기는 처음부터 주변에 맞춰 크게 할지 같이 묻기 (⑦-18b 절).** 그 전: **⑦-18 경찰서 뜬 소품 고침 끝 — 벽걸이 11 (게시판·지도·TV·상황실 화면, `police_props.py` `WALL_HUNG` 0.15 벽 쪽), 세면대 거울 4 (`mb` 0.20/0.40, 몸체·충돌 그대로), 창 판자 (틀 앞 0.03, 양 끝 틀 세로대 위). 뜬 섬 148 → 9 (남은 건 경계값 문짝 0.09·셔터 0.10), Blender 46/0/1014 그대로, Police 129330033927235 새 버전·PolicePlace 다시 실행 (메시 62/62), 화면 확인함. 경찰서 남은 것 없음 (전등은 사용자). place 저장은 사용자 (⑦-18 "뜬 소품 고침").** 그 전: **⑦-18 경찰서 텍스처 낡은 결로 다시 끝 — 사용자 "너무 깨끗해": `police_textures.py` 11종에 빗물 줄·그을음·이끼·녹물·빠진 장 / 먼지·물 샌 얼룩·곰팡이·벗겨짐·흙 층 (`POLICE_WEAR`), 다시 업로드·POL 갱신·Studio 적용 (⑦-18 "낡은 결로 다시"). 현관 지붕 청록 고침 (roof 바탕 올리브 회색, Color 116938526176795)·로비 다시 봄·천장 깔끔하게·형광등 뺌 (`CEIL_CLEAN`·`CEIL_LIGHTS`, 전등은 사용자가 직접). 남은 것: ④ 뜬 소품. place 저장은 사용자.** 그 전: **⑦-18 경찰서 ④ 검사 끝 (2026-12-18) — 문짝 14~52 겹침(같은 자리 아님, 감방문 안쪽으로)·감방 3칸 막힘(벤치 옮김 −676.5,−881 길이 5, 창살문 85°)·뜬 난간 고침. Studio 겹침 0, 길찾기 51길 102/102 + 감방 4길 8/8, Blender 46/0/1014, 메시↔충돌 상자 같음·밟는 면 어긋남 0. 남은 것: 벽걸이 소품 0.18·창 나무판 0.1~0.25·진열장 0.23~0.43 뜸 (⑦-18 "④ 검사 끝"). place 저장은 사용자. 다음(새 세션): 남은 뜬 소품 고치기 → 화면 확인.** 그 전: **⑦-18 경찰서 전용 재질 끝 (2026-12-18) — 사용자 "안팎 전부": `scripts/police_textures.py` 11종 (ext band trim sign lobby stone tile plaster floor ceil roof) → 그룹 업로드 35장 (texture_ids.json `Police`), `police_place.lua` POL 표로 SurfaceAppearance 교체, Studio 다시 실행 (전용 SA 17 메시, 텍스처 35/35 불러옴). FBX·UVSC 안 바꿈. place 저장은 사용자. 다음(새 세션): ④ 충돌 비교·뜬 조각·길찾기.** 그 전: **⑦-18 경찰서 ③ 업로드·배치 끝 (2026-12-18) — 모델 Police 129330033927235 · Police_IvyCH 129025065648318 (그룹), `scripts/police_place.py`+`police_place.lua` → `exports/police_place.lua` (에셋 PolicePlace 138265315480405) 실행: `Workspace.Town2_Police.Mesh` 62, Collision 투명 + 문짝 충돌 56 + 유치장 벤치 상자 맞춤, 풀→흙 257칸 (백업 `ServerStorage.Town2_PoliceTerrain`). place 저장은 사용자. 다음(새 세션): ④ 충돌 비교·뜬 조각·길찾기 (⑦-18 절 "배치 끝").** 그 전: **⑦-18 경찰서 덩굴·이끼 끝 (2026-12-18) — `scripts/police_ivy.py` → `exports/Police_IvyCH.fbx` (잎 9736, 메시 7, 가장 큰 것 13.6k, 건물과 겹침 0, 건물 검사 46 / 0 / 1013 그대로). 다음(새 세션): ③ 업로드·배치 Lua (`police_place.lua`, ⑦-18 절 "다음"). 업로드·배치 안 함.** 그 전: **⑦-18 경찰서 소품 끝 — `scripts/police_props.py` (PROPS 286·43종 모양 + 현관 지붕·동쪽 층 띠 파란 띠 + 흰 입체 글자 POLICE + 깃대 2 + 간판), `exports/Police.fbx` 다시 내보냄 (메시 55, 삼각형 96.1k, 가장 큰 것 PoliceProps_metal 14.7k). 검사 기준값 그대로 겹침 46 · SAME 0 · HIDDEN 1013. 다음(새 세션): ② 덩굴·이끼 (⑦-18 절 "다음"). 업로드·배치 안 함.** 그 전: **⑦-18 경찰서 키운 건물 메시 다시 구움 — `police_build.py` 를 3층 + 북관에 맞춤, `exports/Police.fbx` (메시 31, 삼각형 32.0k, 가장 큰 것 5.9k) + `Police_leaves.json` 56. 겹침 46 = 철근 42 + 가짜 4, SAME 0, HIDDEN 1013 (전부 0.2 이하). 다음(새 세션): ① 소품 (⑦-18 절 "다음"). 업로드·배치 안 함.** 그 전: 키운 상자 모형 (3층 옥상 50.1 + 북관 z −942, 상자 1015, 길찾기 102/102) — 사용자 "좋음". place 저장 안 함. 그 전: 옛 2층 건물 메시 `exports/Police.fbx` 는 버림.** 그 전: **⑦-17 전망대 지음 (`Workspace.Town2_Observatory`, 겹침 0, 뜬 조각 0, 길찾기 통과) — place 저장(사용자) 대기. 남은 블록아웃: 기획 건물 5채 (주차 빌딩·경찰서·물류 창고·빌라 2동+놀이터·무선 철탑).** 그 전: **⑦-16 옹벽 전부 + 계단 벽을 램프처럼 바꿈 (`scripts/town2_retaining_walls.lua` → `Workspace.Town2_RetainingWalls` 약 2400파트, 겹침 0, 뜬 조각 0, 길찾기 15곳 통과) — place 저장(사용자) 대기.** 그 전: **⑦-15 동쪽 도로 램프 L0→L1 지음 (`scripts/town2_east_ramp.lua` → `Workspace.Town2_EastRamp` 1315파트, 겹침 0, 뜬 조각 0, 길찾기 양방향 점프 없이 통과) — 사용자 눈높이 확인·place 저장(사용자) 대기 (⑦-15 절). 남은 블록아웃: 기획 건물 6채.** 그 전: **⑦-14 중앙 대계단 L0→L1 지음 (`scripts/town2_grand_stairs.lua` → `Workspace.Town2_GrandStairs` 430파트, 겹침 0, 뜬 조각 0, 단 높이 ≤0.86, 길찾기 L0→L1 차도·양쪽 보도 점프 없이 통과) — 사용자 눈높이 확인·place 저장(사용자) 대기 (⑦-14 절). 그때 남은 블록아웃: 동쪽 도로 램프(⑦-15 로 끝남), 기획 건물 6채(주차 빌딩·경찰서·물류 창고·전망대·빌라+놀이터·무선 철탑).** 그 전: **⑦-13 절벽 지그재그 계단 L1→L2 지음 (`scripts/town2_cliff_stairs.lua` → `Workspace.Town2_CliffStairs` 739파트, 겹침 0, 뜬 조각 0, 단 높이 ≤0.86, 길찾기 L1→L2 전망대 앞 점프 없이 504) — 사용자 눈높이 확인·place 저장(사용자) 대기 (⑦-13 절).** 그 전: **⑦-12 고가 끊긴 끝 무너뜨림 + 걸어 올라가는 경사로 3곳 (`scripts/town2_overpass_ramps.lua` → `Workspace.Town2_OverpassRamps` 455파트, 겹침 0, 뜬 차선 0, 길찾기 경사로 6띠 양방향·기존 길 통과) — 사용자 눈높이 확인·place 저장(사용자) 대기 (⑦-12 절).** 그 전: **⑦-11 ② 무너진 서쪽 고가 지음 (`scripts/town2_overpass_west.lua` → `Workspace.Town2_OverpassWest` 425파트, 사용자 "너무 일직선" → 조각 나눠 흩음, 겹침 0, 길찾기 5개 통과) — 사용자 눈높이 확인·place 저장(사용자) 대기. ⑦-11 끝 (⑦-11 절).** 그 전: **⑦-11 서쪽 언덕길 지음 (`scripts/town2_hill_road.lua` → `Workspace.Town2_HillRoad`, 겹침 0, 길찾기 L1→L2→야영지 통과) — 사용자 눈높이 확인·place 저장(사용자) 대기. 다음(새 세션): 무너진 L1 고가 이어짐 (⑦-11 절 "다음: 무너진 고가").** 그 전: **⑦-7 남은 끊긴 끝 A·B·C·E·G 고침 끝 (`scripts/town2_road_ends.lua` → `Workspace.Town2_RoadEnds` 26, 길 파트 29 늘림, 겹침 0) — 끊긴 끝 24곳 전부 처리. 사용자 눈높이 확인·place 저장(사용자) 대기 (⑦-7 절 "A·B·C·E·G — 고침 끝").** 그 전: **⑦-10d 버려진 물건 Kit16 업로드·시험 배치 끝 (`Town2_Props.Abandoned16` 12개 — D 앞 길 8 + ShopStrip 보도 4, 렌더 정점 겹침 0) — 사용자 눈높이 확인·place 저장(사용자) 대기. ⑦-10 생존자 흔적 4종 끝. 남은 결정: Kit14 판자 창·문을 다른 건물로 넓힐지 (⑦-10 절 "Kit16 업로드").** 그 전: **⑦-10d 버려진 물건 Kit16 Blender 굽기·미리보기 끝, 아쉬움 3가지 고침 (`scripts/abandoned_build.py`, 모듈 8, 겹침 0) — 사용자 모양 "확정". 다음(새 세션): 업로드·시험 배치 (⑦-10 절 "Kit16 Blender").** 그 전: **⑦-10c 모닥불·야영 Kit15 업로드·시험 배치 끝 (`Town2_Props.Camp15` 14개, 겹침 0) — place 저장(사용자) 대기. 다음(새 세션): ⑦-10d 버려진 물건 Kit16 (⑦-10 절 "Kit15 업로드").** 그 전: **⑦-10c 모닥불·야영 구성·자리 정함 (4가지 전부, 며칠 전 떠남, 바리케이드 D 뒤 평지; Kit14 확대는 지금은 안 함). 다음: `scripts/campfire_build.py` Kit15 (⑦-10 절 "⑦-10c").** 그 전: **⑦-10b Kit14 업로드·ShopStrip 시험 배치 끝 (`Town2_Props.Boarded14` 9개, 문·창 5곳은 사용자 "진짜로 막기" → 투명 Col 상자, 겹침 0) — 사용자 "좋음, 확정". place 저장(사용자) 대기. 다음(새 세션): ⑦-10c 모닥불·야영 (첫 세션에서 구성·자리부터 묻기, Kit14 를 다른 건물로 넓힐지도 한 번 묻기 — ⑦-10 절 "Kit14 업로드").** 그 전: **⑦-10b 판자 창·문 Kit14 Blender 완성 — 사용자 모양 "좋음, 확정" (`scripts/boarded_build.py`, 모듈 9 + 합판 짝 3). 다음(새 세션): 그룹 업로드 → `ServerStorage.Assets.Kit14` → ShopStrip 시험 배치 (⑦-10 절 "⑦-10b" 의 "Kit14 완성").** 그 전: **⑦-10b 구성·자리 정함 (크기별 섞기, 오래+일부 뜯김, 창+문, 시험 = ShopStrip).** 그 전: **⑦-10a Kit13 업로드·D 자리 시험 배치 끝 (`Town2_Props.Barricade13` 14개, 겹침 0) — 사용자 "좋음, 확정". place 저장(사용자) 대기. 다음(새 세션): ⑦-10b 판자로 막은 창·문 (⑦-10 절).** 그 전: **⑦-10a 바리케이드 Kit13 Blender 완성 — 사용자 모양 "좋음, 확정" (`scripts/barricade_build.py`, 모래주머니 벽 4·드럼통 6·철조망 2). 다음(새 세션): 그룹 업로드 → `ServerStorage.Assets.Kit13` → D 자리 시험 배치 (⑦-10 절 "Kit13").** 그 전: **⑦-10a 바리케이드 구성·자리 정함 (셋 다 새로, 엇갈린 낮은 모래주머니 벽, 녹슨+불탄 드럼통, 자리 D 만) — 다음(새 세션): `scripts/barricade_build.py` Blender 키트 Kit13 (⑦-10 절).** 그 전: **⑦-10 생존자 흔적 고름 — 4개 전부 (바리케이드 → 판자 창·문 → 모닥불·야영 → 버려진 물건), 키트 하나씩 새 세션. 다음(새 세션): ⑦-10a 바리케이드 (아래 ⑦-10 절). 콘크리트·미장 더미는 모든 건물 지은 뒤로 보류.** 그 전: **⑦-9 떨어진 벽돌·벽 조각 Kit12 — 벽돌 건물 전체 배치 끝: 시험 35더미(사용자 "좋음", 그대로) + BK·PS·CC·시청·소방서 178더미 = 213 (`Town2_Props.WallRubble12`, 겹침 0). place 저장(사용자) 대기. 남은 결정: 콘크리트·미장 건물 10곳에 콘크리트 토막 더미를 새로 만들지 (⑦-9 절). 다음(새 세션): ⑦ 생존자 흔적.** 그 전: **⑦-8 고가도로 전체 배치 + 폐차 72대 끝 (`Town2_Props.Overpass7`·`WrecksOverpass`, 겹침 0, 길찾기 통과) — 사용자 "좋음", place 저장(사용자) 대기. 다음(새 세션): ⑦ 건물 주변 흔적 (무엇을 넣을지 먼저 묻기).** 그 전: **⑦-7 F 남쪽 3길 막음 끝 (`scripts/town2_south_block.lua` → `Workspace.Town2_SouthBlock`, 흙더미·방호벽·맵 끝 둔덕·보이지 않는 벽, 겹침 0) — place 저장(사용자) 대기.** 그 전: **⑦-8 고가도로 위 ⑦ 깔기 조사 끝 (아래 ⑦-8 절) — 데크 윗판이 Concrete 라 손상·풀·물 0, 차선 1216·폐차 5 는 있음. 사용자 결정 대기: A 아스팔트로 다시 포장(추천) / B 콘크리트 색 키트. 다음(새 세션): 고가용 스크립트 시험.** 그 전: **⑦-7 끊긴 끝 다시 전수 조사 끝 (아래 ⑦-7 "다시 전수 조사" 표). ㄱ자 연결 오타(북쪽 길 차도 x −352..1696) 고침 → x −456..800, place 저장(사용자) 대기. 남쪽 3길(F)은 사용자 "막기" → 세션 진행 중, 고가도로 손상·소품 적용도 세션 진행 중. 남은 끝 A~E·G 는 아래 "구체적 고칠 방법".** 그 전: **⑦-7 서쪽 길 북쪽 끝 ㄱ자 연결 끝 (`scripts/town2_junction_wn.lua`, 아래 ⑦-7 절) — 겹침 0, place 저장(사용자) 대기. 다음(새 세션): 다른 끊긴 끝(남쪽 3길 등) 방향 결정 또는 ⑦ 건물 주변 흔적.** 그 전: **⑦-6c 고인 물웅덩이 Kit11 전체 배치 끝 — 110개 (`Workspace.Town2_Props.Puddles11`, 도랑 75·차도 35, `scripts/town2_puddle_place.lua`). ⑦-6d 쓰러진 나무는 사용자 "건너뛰기". place 저장(사용자) 대기. 다음(새 세션): ⑦ 건물 주변 흔적 (아래 ⑦-6 절 끝).** 그 전: **⑦-6a 도로 틈 풀 배치 끝 — `Town2_Props.Nature10` 317포기 (`scripts/town2_nature_place.lua`), 어린 나무는 사용자가 싫다 해 지움(안 만듦), Town2 WeedBush 168·TrashPile 89·Litter 5 → `ServerStorage.Town2_BushTrashRemoved`. place 저장(사용자) 대기. 다음(새 세션): ⑦-6c 고인 물웅덩이 (⑦-6b 낙엽은 사용자 "스킵").** 그 전: ⑦-6a Kit10 업로드·Studio 정리 끝 (사용자 모양 "좋음, 업로드") — 모델 136972920828735, `ServerStorage.Assets.Kit10` 변형 11. place 저장 안 함 (사용자). 다음(새 세션): 배치 `scripts/town2_nature_place.lua` (아래 ⑦-6 절 3번).** 그 전: Kit10 Blender 완성 (`scripts/nature_kit10_blender.py`). 그 전: ⑦-5 시설물 373 끝 — place 저장함 (사용자). 시험 25개 (사용자 "좋음, 전체 배치"). 그 전: Kit9 업로드·Studio 정리 (`ServerStorage.Assets.Kit9`). 그 전: Kit9 Blender 완성 (사용자 모양 "좋음, 업로드"). 그 전: ⑦-5 시설물 방식 결정 — 사용자 "섞어서". 그 전: **경계석 파손 Kit8 방향 고침 — 사용자 "차도 쪽이 깨져야 하는데 인도 쪽이 깨짐" → Studio 메시는 지역 Z 가 json 과 반대였음. 228마디·551파트를 Y 180° + X 거울 위치로 돌림 (속성 `CurbFlip`), 화면으로 확인 (이 빠짐·기욺 차도 쪽). `town2_curb_place.lua`·`CB8_PlaceSrc` 도 고침. place 저장(사용자) 대기.** 그 전: **⑦-4 닳은 차선·횡단보도 Kit6 전체 배치 끝 — 원래 페인트 1037 → 판 3560 (`Workspace.Town2_Props.RoadPaint`, 실선 241·횡단 217·점선 518·고리 60), 묻힌 칸 310 버림(분리대·고가 방호벽 밑·무너진 고가 잔해 밑이라 원래도 안 보이던 자리), 길 못 찾음 0. place 저장(사용자) 대기. 다음(새 세션): ⑦ 시설물 (기울거나 녹슨 표지판·소화전·꺼진 가로등 — 먼저 기존 맵 것 재사용 vs 새로 묻기).** 그 전: **⑦-3b 3번 경계석 파손 Kit8 전체 배치 끝 — 228개 (`Workspace.Town2_Props.CurbDamage8`, MeshPart 551, `scripts/town2_curb_place.lua`), 보도 26변 줄임, Kit5·7 5114개 옮김. place 저장(사용자) 대기. 다음(새 세션): ⑦ 남은 것 — ⑦-4 차선 Kit6 전체 또는 시설물 (아래 ⑦ 절).** 그 전: Kit8 큰길 시험 17개 (사용자 "좋음, 전체"). 그 전: **⑦-3b 2번 틈 잡초 Kit7 전체 배치 끝 — 4361개·삼각형 27.2만 (`Workspace.Town2_Props.SidewalkWeeds7`, `scripts/town2_weeds_place.lua`, 기본 확률). place 저장(사용자) 대기. 다음(새 세션): ⑦-3b 3번 경계석 파손 (아래 ⑦-3b 절).** 그 전: 틈 잡초 큰길 시험 358개 (사용자 "전체"). 그 전: Kit7 아틀라스·무더기 10종 (사용자 모양 "좋음"). 그 전: Kit4 1자형 긴 금 279개 치움, 보도 밑 지형 풀 없앰 (`town2_terrain_sidewalk_fix.lua`). **0-19 ⑦-4 닳은 차선·횡단보도 Kit6 큰길 시험 놓음 (`Workspace.Town2_Props.RoadPaint`, 원래 페인트 70 → ServerStorage.Town2_PaintReplaced) — 사용자 눈높이 확인 대기, place 저장 안 함. 다음: 의견 반영 → 전체 `_G.RP6 = nil` (아래 ⑦-4 절).** 그 전: **0-19 ⑦-3b 판 맞춤 보도 손상 Kit5 전체 배치 끝 — 3820개 (`Workspace.Town2_Props.SidewalkDamage5`, 옆면 띠 어둡게 다시 구움). place 저장(사용자) 대기. 다음(새 세션): ⑦-3b 2번 틈 잡초 또는 3번 경계석 파손 (아래 ⑦-3b 절).** 그 전: Kit5 업로드·방향 검증. 그 전: Kit5 아틀라스·FBX·미리보기 (사용자 "좋음"). 그 전: **0-19 ⑦-3a 보도 바닥 = 실사 스캔 블록 MaterialVariant `Town2_Sidewalk` (Town2 보도 38개만) — 사용자 확인·place 저장 대기. 다음(새 세션): ⑦-3b 판 격자에 맞춘 보도 손상 키트 (아래 ⑦-3 절 순서대로).** 그 전: Kit4 균열 400개 전체 배치. **0-19 ⑦-2c Kit4 실사 스캔 균열 업로드·큰길 시험 12개 놓음 (`Workspace.Town2_Props.RoadDamage4`, 긴 금 7·거북등 5) — 사용자 눈높이 확인 대기, place 저장 안 함. 다음: 사용자 의견 → 전체 배치(`_G.RD4 = nil`).** 그 전: 0-19 ⑦-2c Kit4 아틀라스·FBX·미리보기 끝 (사용자 "좋음, 업로드"). 그 전: **0-19 ⑦-2c 균열 다시: 사용자 "균열 너무 별로, 텍스처 같은 다른 방식" → Kit3 시험 12개·Kit2 금 156개 치움 (배수구 68·자갈 23·파편 21 남음). 다음(새 세션): 실사 스캔 CC0 텍스처(ambientCG·Poly Haven)에서 균열을 오려 데칼로.** 배수구는 차선 위로 올림(물 가려짐 고침). 그 전: **0-19 ⑦-2 도로 손상 2묶음(배수구·자갈·콘크리트 파편·금, Kit2 18종) — 큰길 시험 사용자 "좋은데 균열 더" → 금 늘려 길 8개 전체 268개 (금 156·배수구 68·자갈 23·파편 21), 겹침 0. 사용자 전체 확인·place 저장 대기. 다음: ⑦-3 인도 손상 (새 세션).** 그 전: **0-19 ⑦-1 도로 손상 키트 1묶음(포트홀 5·맨홀 4) — 큰길 시험 32개 사용자 "좋음" → 길 8개 전체에 245개 (포트홀 203·맨홀 42), 폐차 겹침 0, 높이 어긋남 0. place 저장은 사용자. 다음: ⑦-2 배수구·자갈·콘크리트 파편·금 (새 세션).** 그 전 (2026-12-11): **0-19 ⑥-2 폐차 240대로 늘림 (40 + 길 위 200, 각도 흐트림, 겹침 0) — 사용자 "좋음", 치운 자리 폴더 지움 (좌표는 스크립트 표로), place 저장은 사용자 (`scripts/town2_wrecks_place.lua` → `Workspace.Town2_Props.Wrecks`, 겹침 0) — 자리 상자·원래 주차 차 17은 `ServerStorage.Town2_WreckReplaced` 로 옮겨 둠, 사용자 확인 뒤 지우기·place 저장 (사용자). 다음: ⑦ 도로·보도·방치 디테일 (새 세션).** 그 전: **0-19 ⑥-2 폐차 키트: 세단·해치백 3상태 완성·업로드, Studio 변형 14 (세단 7·해치백 7), 큰길 세단 시험 3대 — 사용자 확인 대기 (place 저장 안 함). 픽업·승합 3상태 완성·업로드 → 4종 끝, Studio 변형 28 (종마다 7, place 저장 안 함). 다음: 40대 배치 `town2_wrecks_place.lua` (새 세션).** 그 전: **0-19 Town2 ⑥ 잔해·소품 놓음 (`scripts/town2_props.lua` → `Workspace.Town2_Props`, 실패 0) — 사용자 확인 "좋음" → place 저장 (버전 223). 다음: Blender 폐차 키트(새 세션) → 폐차 자리 상자 23개를 바꿔 놓기.** 그 전: **0-19 Town2 ⑤ 건물 복제 끝 (기존 24채 → 21묶음, 기획 5채는 상자 유지) — 사용자 확인 "좋음" → place 저장 (버전 222). 다음: ⑥ 잔해·폐차.** 그 전: **0-19 Town2 ④ 지형 지음** (산·바닥·층진 절벽, `scripts/town2_terrain.lua` → 에셋 103952119788242, 바닥 파트는 ServerStorage.Town2_TerrainReplaced 로 뺌) — 사용자 확인 "좋음" → **place 저장 (버전 221)**. 다음: **건물** (2026-12-10 사용자: "도로·보도는 마지막에" → 순서 건물 → 잔해 → 도로·보도). 그 전: 0-18 버스 차고지 메시·텍스처·덩굴 끝 (`Workspace.BusDepot`, place 저장 안 함). 0-6 남은 자리(철탑·남쪽 띠 4채)는 Town2 배치안에 포함.

---

# 2026-12-19 에 옮긴 것 (제목·번호·글 그대로, 일부 줄은 인수인계에 남음 = "(인수인계에 남음)")

## 맨 위 줄 (2026-12-19 옮김)
> **새 일 (2026-12-15)**: **상가맵 도로에 Town2 도로 키트 전부 + 폐차 + 노란 가운데 실선 — 0-20 절. 전체 깔기 끝, 상가 place 저장은 사용자.** ⑦-10c 도 끝 (아래).

> **녹 덮어쓰기 (2026-12-18)**: 사용자 "난간 기둥 녹이 너무 연함" → `scripts/rust_dark_texture.py` (`exports/textures/rustdark/RustDark_*`, 1024, 타일 6 스터드, ID 는 `exports/texture_ids.json` `RustDark`). 마을 place `MaterialService.Town_RustDark` (CorrodedMetal) 를 `SetBaseMaterialOverride(CorrodedMetal)` 로 걸어 **변형·SurfaceAppearance 없이 CorrodedMetal 만 쓴 파트·메시 전부**가 이 녹을 씀 (변형 있는 TLOU_Hosp_rust_metal·Shop_* 등은 그대로). 색 맵은 파트 Color 와 곱해져 최종색이 Color 를 못 넘음 → 1판 "검정 같음", 2판 "갈색 나무 울타리 같음" → **3판(지금)**: Workspace 의 그런 파트 중 갈색 계열 3074 개 Color 를 가장 밝은 채널 252 로 올림 (원래 색 = 속성 `OrigColor`, 회색·검정 65 개는 그대로) + 맵을 알갱이 녹·남은 검은 페인트·비늘·패임으로 새로 구움 (곱한 평균 91,43,21). 화면 확인함. 이어서 ServerStorage·ReplicatedStorage 갈색 241 개도 같은 방법(÷최대 채널 ×252/255, OrigColor)으로 밝힘 (패키지 아님 — Wrecks·City·CanalWarehouse·PoliceCars·NOS_WeaponConcepts·백업 등) → 남은 갈색 0. **이 파트들을 덮어쓰기 없는 다른 place 로 옮기면 기본 녹 × 밝은 색이라 밝은 주황으로 보임** (OrigColor 로 되돌릴 것). 새로 만드는 녹 파트도 같은 방법으로 밝힐 것. 되돌리기 = 덮어쓰기 해제 + OrigColor 복원. place 저장은 사용자.

## 0-19. 새 마을 맵 Town2 — 3단 언덕 도시 (2026-12-09, **블록아웃 + 고가 3개 + 결정 반영 — place 저장(버전 219). ④ 지형 지음(2026-12-10) — place 저장(버전 221). ⑤ 건물 복제(2026-12-10) — place 저장(버전 222). 다음: 잔해·폐차 (도로·보도는 맨 마지막)**)
- 사용자 요청: 지금 맵이 너무 평평하고 도로·인도 경계가 이상하고 웅장하지 않음 → **기존 맵 옆에 새 맵**을 만들어 before/after 비교. 순서 = **바닥(지형) → 도로·보도 → 건물 → 잔해·폐차**. 건물은 보도에 꽉 채우지 말고 잔해 둘 자리를 남길 것. 고가도로·절벽 전망대로 높낮이.
- 사용자 결정: 위치 **북쪽** · 건물 **기존 전부 + 기획 건물** · 지형 **계단식 언덕 도시** · 땅 **Roblox 지형(절벽·비탈) + 메시 옹벽**, 바닥 판은 파트/메시.
- 조사: 기존 맵 북쪽 끝 z −378, 그 북쪽엔 지형·파트 없음(지형은 남쪽 운하 물만). 안개·Atmosphere 없음. **StreamingEnabled, 반지름 1024** → 새 맵 북쪽(L2)에서는 기존 맵이 스트리밍으로 안 보일 수 있음(플레이 때만, Studio 편집은 상관없음).
- 배치 자료·검사·그림: **`scripts/town2_layout.py`** (실행 → 겹침 검사, `docs/zones/images/town2_plan.svg`·`town2_section.svg`, `exports/town2_layout.json`). 현재 건물 29, 문제 0. 페이지: https://claude.ai/artifact/RswzaP5BccCSBnViNqH7xr
- 사용자 결정 (2026-12-09): **배치안 이대로 블록아웃** · 건물은 **복제** (기존 맵 그대로 둠, 나중에 기존 맵 지우면 가벼워짐).
- **③ 블록아웃 (2026-12-09 완료, place 저장 안 함)**: `Workspace.Town2_Blockout` 171 파트, 실패 0. 폴더 바닥 8 · 옹벽절벽 8 · 길 47 · 오르내림 18 · 고가도로 41 · 건물 29(반투명 0.5, 이름표 BillboardGui) · 잔해띠 20.
  - 만드는 법: `python scripts/town2_blockout.py` → `exports/town2_blockout.lua` (빌더 템플릿 `scripts/town2_blockout_builder.lua` + 자료) 를 execute_luau 에 그대로. 다시 실행하면 폴더를 지우고 새로 만듦. 배치를 바꾸면 `town2_layout.py` 를 고치고 다시 생성.
  - 높이: 땅 덩어리 바닥 −1.5. 차도 윗면 +0.1(동서)/+0.15(남북), 보도 +0.6(턱 0.5), 로터리 +0.2, 섬 +1.5, 잔해 띠 +0.25. 쐐기 = 키 큰 쪽 로컬 +Z (빌더가 확인함).
  - 블록아웃에서 정한 것: 서쪽 비탈은 기존 맵 레이캐스트대로 **z −1360..−1468** (배치표 −1390..−1500 대신; 버스 차고지가 L1 평지에 앉도록), 그 북쪽 x −900..−472 z −1468..−1500 은 L1 평지. 서쪽 언덕길 쐐기 x −900..−700 z −1730..−1940 (24.5→104.5, 38% — 실제 길은 구불구불하게). 절벽 계단 = 15 깊이 띠 4개 지그재그(20 씩, 끝 참 12). 대계단 = 비탈 2 + 참 2. 고가: 데크 폭 40 (x 820..860), 절벽·L2 에 홈 x 800..880 z −1880..−1960 (바닥 24.5), 기둥 80 간격 2줄, 끊긴 남쪽 끝은 기울어진 판(빨강), 큰길 내리막 램프 x 800→560 + 무너진 반(빨강). 묶음 건물 바닥: PG 0.5, 버스 차고지 24, 철골 0.7, 급수탑 0.5.
  - 검사: Town2 범위 x −900..900 z −2180..−780 (기존 맵 북쪽 끝 −378 과 402 틈), 영역 안 다른 파트 0, 지형 0. 대계단 1.7→11.3, 고가 z −1560 높이 72.5 (계획대로).
  - **길 다듬기 (2026-12-09, 사용자: "인도·차도가 로터리에서 끊기고 퀄리티 낮다")**: 로터리 = 도로 원판 r104 + 보도 고리 r105..124 + 연석 고리 r104..105 (CSG, 들어오는 차도 폭만큼 잘림), 섬 r36 연석 + r34 풀. 로터리 근처 보도·연석·잔해 띠는 r124 원으로 CSG 자름 (모두 20개). 교차로 모서리 보도 겹침 없앰(남북 보도가 동서 복도를 뺌). 연석 폭 1 높이 +0.7, 차선(노란 겹선, 넓은 길 흰 점선 10/10, 가장자리 흰 선), 교차로·로터리 입구 횡단보도, 로터리 안 흰 점선 r70·r39, 고가 차선. 재질: 차도 Asphalt, 보도 Pavement, 연석·옹벽·고가 Concrete, 절벽 Rock, 비탈 Grass, 바닥 Ground, 잔해 Pebble. 결과 파트 744 (줄 315), 실패 0, r114 원 72점 중 보도 52·차도 입구 20·빈칸 0. 빌더 줄 종류 B(+원 자르기)/W/T/C/R/D/Z/Q.
  - 사용자에게 볼 것으로 남긴 점: ① 전망대 상자(z −1900..−1950)가 절벽 계단 마지막 띠 위에 걸쳐 머리 높이가 낮음 → 계단 출구를 서쪽 끝으로 빼거나 전망대를 북쪽으로. ② 테라스 광장(−1550..−1670)이 L1 앞길 남쪽 보도와 18 겹침. ③ 동쪽 램프 구간(x 472..800)은 북쪽 길 북쪽 반이 램프라 차도가 반폭.
- **고가도로 추가·고급화 (2026-12-09 완료, place 저장 안 함)**: 사용자 "고가가 더 있었으면, 퀄리티 있는 고가" → 고가 3개(동쪽·큰길·L1)를 실제 도시 고가 모양으로. 결과 **파트 2382, 줄 429, 실패 0**, 고가도로 폴더 163 묶음. 끊긴 끝·교각 확인 캡처 정상.
  - 자료: `town2_layout.py` 의 **`HIGHWAYS`** (역 목록 `stations`, 높이 `profile`, `nopier`, 갈림목 `junctions`, 내려앉은 칸 `gaps`, 끊긴 면 `broken`, 떨어진 칸 `fallen`, 표지판 `gantry`/`sign`) + **`MEDIANS`** (고가 밑 길 분리대). 검사 `check_piers()`: 교각 vs 횡단보도·교차로(+10)·건물(띠 포함)·오르내림·로터리 r124, 길 위 교각은 분리대 안, 분리대 vs 횡단보도. blockout.py 도 실제 Z 줄과 교각이 겹치면 생성 중단. 평면도 SVG 에 데크·내려앉은 칸(빨강)·교각 점·분리대.
  - **동쪽 고가 높이 바꿈**: 평평 40.5 를 z −1200 까지(큰길 갈림목 −1140..−1180 이 평평 안), 오르막 9.2%, **z −1504..−1568 층계참 68.5**(L1 갈림목), z −1960 에서 104.6 → L2. 역 −905(끊긴 면)·−920·−1000·−1080·−1140·−1200·−1280·−1360·−1440·−1504·−1568·−1648·−1728·−1808·−1880·−1960·−2000. 남쪽 끝은 −905 에서 끊김 + 떨어진 칸 (840,36,−903)→(843,7,−830) = 올라가는 비탈(위 끝에서 4.5 점프).
  - **큰길 고가**: z −1160, 데크 40.5, x 820→228. 교각 760·680·600·488·392·312·240 (동쪽 길 교차로·횡단보도 x 399..481 피함). 끊긴 면 x 228, 떨어진 칸 (226,36)→(150,7,−1166) 로터리 쪽 차도(r124 밖). 큰길 분리대 x 236..396, 484..800 (폭 6, 높이 0.9).
  - **L1 고가**: z −1536, 데크 **68.5**(L1 땅 위 44), x 820→−446. 교각 760..120 (80 간격), 56, −56, −136..−440. **x 56..−56 칸이 내려앉음**: 동쪽 교각에 걸린 채 (54,67) → (−47.8,31,−1533) — x 0 에서 머리 공간 16.4 (밑으로 지나감), x −30 은 5.9. 끊긴 면 x −56(동쪽 보는 면), −446(버스 차고지 앞). L1 길 분리대 x −446..−50, 50..800 (가운데 축 비움). 전망대→로터리 시선은 L1 고가 밑(데크 밑 62 > 시선 55)으로 지나감.
  - 빌더 줄 종류 추가: **G** 데크 한 칸(윗판 40×1.5, 거더 상자 24×5 + 양옆 쐐기 8 → 사다리꼴, 저지 방호벽 3.5 + 밑 쐐기, 분리대 1.3, 차선, 깃발 J 신축이음 M 분리대 l/r 방호벽 열림), **P** T자 교각(원기둥 r2.5~3.5 + 밑 받침 + 해머헤드 머리보 폭 32·높이 6·끝 2.5 + 받침 2), **LP** 가로등(40 간격 양쪽 번갈아, 높이 10, 팔 4.5, Neon 등), **S** 표지판 문(기둥 2 + 보 2 + 초록 판 2, SurfaceGui 글), **RB** 끊긴 면 철근 16개(씨앗), **RU** 잔해 더미(씨앗), **L** 기울인 원기둥. 큰길 내리막 램프는 없앰.
  - 남은 생각거리(사용자 확인 때): 갈림목은 평면 T 자(실제는 합류 램프 곡선) · 동쪽 고가 남쪽 비탈 위 끝 4.5 단차 · L1 내려앉은 칸이 대계단 끝 서쪽을 반쯤 막음(x −30 머리 공간 5.9).
- **도로 아포칼립스 꾸밈 (2026-12-09 완료, place 저장 안 함)**: 사용자 "도로를 포스트 아포칼립스 느낌으로 + 퀄리티". 원칙 = 검은 지그재그 금 대신 **색으로 낡음**(메운 땜질·색 얼룩·흙먼지·연석 밑 모래 쌓임·이음새 풀·포트홀), 금은 짙은 회색 반투명 짧게. 결과 **파트 10203 (꾸밈 약 8300: 보도 2404·차선 1578·차도 2156·로터리 334·고가 데크 586·연석 1234), 실패 0**, 꾸밈 파트는 전부 CanCollide/CanTouch/CanQuery/CastShadow 끔(검사 레이캐스트 안 흔들리게).
  - **실행 방법이 바뀜 (중요, 크레딧 절약)**: Studio HttpService 는 localhost·github 가 막혀 있고 명령 줄은 8만 자 붙여 넣기가 안 됨 → **`sh scripts/town2_build.sh`** (배치 → 블록아웃 생성 → 주석 뺀 `exports/town2_blockout_min.lua` → **`scripts/upload_luau.py`** 가 그룹 소유 모델 에셋 **Town2Builder 138792132994713** (StringValue 하나)에 새 버전으로 올림). Studio 에서 execute_luau: `local m=game:GetService("InsertService"):LoadAsset(138792132994713); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()`. 짓는 데 30초 넘으면 MCP 가 시간 초과를 내지만 계속 지어짐 → 몇 초 뒤 파트 수로 확인. 에셋 ID 는 `exports/texture_ids.json` 의 `_luau`.
  - 새 줄 종류(빌더 `scripts/town2_blockout_builder.lua`): **K** 꾸밈 빼는 사각형(폐차 자리 33·교차로·횡단보도), **KC** 로터리 원(직선 길 꾸밈은 r124 안 안 함), **XA** 차도(색 얼룩, 흙먼지, 땜질·배관 공사 자국, 메운 금 가로/세로, 바퀴 자리 포트홀+물웅덩이, 차로 가운데 맨홀(15% 뚜껑 없음), 빗물받이, 연석 밑 흙 쌓임 쐐기+풀, 기름 얼룩), **XW** 보도(5 격자: 빠진 판 흙, 들린 판, 색 다른 판, 판 금, 이음새 풀, 연석 아닌 변 흙 쌓임), **CB** 연석(18~36 마디마다 색, 4.5% 빠짐·5% 차도 쪽 기욺·5.5% 윗모서리 깨짐+부스러기; 교차로 모퉁이 돌아가는 연석 포함), **FL** 닳은 실선, D/Z/Q 에 씨앗 → 닳은 점선·횡단보도, **XR** 로터리(도로 고리+보도 고리, 입구 열린 곳 빼고), **G** 끝 씨앗 → 데크 꾸밈(방호벽 밑 흙·풀, 땜질, 메운 금, 평평한 칸만 포트홀), 깃발 **E** = 끝 4 에서 방호벽·분리대 경사로 낮춤(동쪽 고가 → 땅 위 "고가 접속로" x 840 z −1960..−2096). 높이 표 DK: 닳음 .03 / 구멍 .04 / 땜질 .055 / 금 .07 / 맨홀 .09 + 깜빡임 막는 흔들기. 모르는 줄 종류는 이제 실패로 잡힘.
  - 밀도 조절: XA 마지막 인자(1.0), XW 마지막 인자(1.0) = Python `town2_blockout.py` 의 XA/XW 줄. 처음 12400 → 줄여서 8300.
  - 확인 캡처(큰길 x −330 z −1215 눈높이): 땜질·흙먼지·닳은 차선·맨홀 보임. 맨홀 CorrodedMetal 은 분홍으로 떠서 Metal 로, 물웅덩이 반사는 하늘색으로 떠서 0.08 로 낮춤.
  - 한계: 블록아웃 단계라 흙먼지·얼룩이 네모 모서리. ⑤ 도로·보도 본 작업 때 텍스처(데칼)·메시로 바꿀 것.
- **사용자 결정 반영 (2026-12-09, 다시 지음: 줄 549, 파트 2407, CSG 28, 실패 0, place 저장 안 함)**:
  - **길 꾸밈 끔** ("나중에 할게"): `town2_blockout.py` 맨 위 `DECOR = False`. 끄면 XA/XW/XR 안 만듦, CB→보통 연석 B, FL→보통 실선 B, D/Z/Q/G 씨앗 nil(닳음 없음). 나중에 ⑤ 때 `True` 로 켜면 0-19 꾸밈 그대로 돌아옴.
  - ① **전망대 북쪽**: (0, −1972) 80×44 (z −1950..−1994). 절벽 계단 출구(−1940, x −68..−56) 앞마당 10. 폭 80 = 빌라 띠와 안 겹치는 최대. 시선(−1950 → 로터리)은 L1 고가 밑 52 로 지나감.
  - ② **광장 보도 합침**: 광장 z −1552..−1670 (남쪽 끝 = L1 앞길 연석). L1 앞길 북쪽 보도를 x −80..80 에서 빼고 광장 포장(WALK, 보도 높이) + 연석. (예전 문서의 "남쪽 보도"는 북쪽 보도가 맞음 — L1 앞길 남쪽 보도는 −1504..−1520.)
  - ③ **램프 전폭**: 램프를 옹벽 자리 z −1468..−1500 로 옮김 (쐐기 x 472..760 8.3% + 참 760..800 + 밑 상자). 북쪽 길은 전폭. 입구 = 북쪽 길 북쪽 보도 x 472..512 끊고 차도, 출구 = L1 앞길 남쪽 보도 x 760..800 끊고 차도. LINKS 도 고침.
  - **고가 갈림목 곡선**: 평면 T 대신 모서리 곡선 판 (`town2_layout.py` `FLARE_R = 24`, `flares()`): 동쪽 고가 서쪽 변(x 820) 각 갈림목 남·북 모서리에 x 796..820 사각형 − 원(중심 (796, 가장자리±24)) CSG 판(두께 5) + 1/4 원 방호벽(R 줄, 여는 사각형 4개). 그래서 갈림목 = (−1116,−1204)·(−1492,−1580), 동쪽 고가 profile 평평 −1204 까지, 층계참 −1492..−1580 (오르막 9.7%·9.5%). 갈래 고가 둘 다 역 796 추가(교각 없음), `open=[(820,796)]` 칸은 방호벽 양쪽 없음(깃발 lr), 가로등 피함.
  - **남쪽 비탈 단차**: 떨어진 칸 윗끝 (840, 40.3, −904) → 데크와 0.2 차이로 걸어 올라감(24°). 끊긴 면 철근은 CanCollide 끔(빌더 RB).
  - **L1 내려앉은 칸 → V 자**: `gap_v=True` — 가운데가 부러져 두 조각(각 53)이 x 56·−56 교각에 걸리고 끝이 x ±15 L1 땅에. 가운데 x −15..15 하늘 열림, x −30 머리 공간 11.5 (전 5.9). 끊긴 면 (−56) 철근 없앰. 잔해는 조각 밑(반지름 6)만.
  - 검사 숫자 '고가 z−1160 41.8/40.5' 처럼 +1.3 은 레이캐스트가 데크 가운데 분리대에 맞은 것(정상).
- **2026-12-10 사용자 확인 "좋음" → place 저장 (버전 219, 파트 2407).**
- **④ 지형 계획 — 사용자 결정 (2026-12-10, 전부 추천안)**:
  - 배경 산: **높은 산** — 동·서·북 바깥에 L2(104.5)보다 150~250 높게, 영역 밖 약 300 (x −1200..1200, z 북쪽 −2480 까지). 남쪽(기존 맵 쪽)은 열어 둠.
  - 바닥: **지형으로 채움** — L0·L1·L2 바닥 파트 판(바닥 폴더 8)을 Roblox 지형 흙·풀로 바꾸고, 길·보도·광장 파트만 위에 남김. 지형 윗면 = 지금 판 윗면 높이(0.5 / 24.5 / 104.5), 파트 길과 틈·튀어나옴 없게. 서쪽 PG 비탈·서쪽 언덕길·오르내림 비탈도 지형으로.
  - 절벽(L1→L2 80): **층진 바위 + 무너짐** — 층층 바위 띠로 울퉁불퉁(노이즈), 밑에 무너진 바위 더미·흙 비탈. 절벽 지그재그 계단·고가 홈(x 800..880 z −1880..−1960)·전망대 자리는 비워 둠. 옹벽 24(L0→L1)는 이전 결정대로 **메시 옹벽**(지형 아님, ⑤ 이후 Blender).
  - 지형 색: **기존 마을 결에 맞춤** (바랜 회갈 흙·누런 마른 풀·회색 바위). MaterialColors 는 place 전체라 운하 물가 지형도 바뀜 — 바꾸기 전 지금 값 기록해 둘 것. 기존 맵 파트 재질 색(흙·풀)을 먼저 조사해서 맞춤.
  - 만드는 법(제안): `scripts/town2_terrain.py` 로 높이·마스크 자료 → Luau 빌더(Terrain:FillBlock/FillWedge + WriteVoxels 덩어리, 지역마다 task.wait) → 큰 것은 `upload_luau.py` 로 올려 LoadAsset. 블록아웃 바닥 파트는 지형 짓고 나서 지우거나 숨김. 끝나면 레이캐스트로 길 윗면과 지형 높이 차 검사.
- **④ 지형 짓기 (2026-12-10 완료, 사용자 확인 "좋음" → place 저장 버전 221)** — 덩어리 266, 실패 0, 산 최고 354.5.
  - 바꾸기 전 지형 MaterialColors (place 전체, 되돌릴 때 이 값): Grass 104,100,70 · Ground 104,94,82 · Mud 78,68,58 · Rock 96,90,86 · Slate 104,102,100 · Sand 140,128,106 · LeafyGrass 88,94,62 · Basalt 40,36,40 · Asphalt 60,60,62 · Concrete 128,126,122 · Limestone 255,243,192 · Sandstone 148,124,95. 기존 맵 파트 색(많은 순): Grass 96,104,62 (1054개) · Ground 130,118,104 (478) · Mud 150,145,140 (184) · LeafyGrass 87,104,61 (173). **바꾼 값(조금만)**: Grass 100,101,66 · Ground 112,102,88 · Rock 98,93,88 (나머지 그대로).
  - 빌더 **`scripts/town2_terrain.lua`** (자료 없이 math.noise 로 높이·재질 계산). 올리기 `python scripts/upload_luau.py Town2Terrain scripts/town2_terrain.lua` → 에셋 **103952119788242**. Studio: `local m=game:GetService("InsertService"):LoadAsset(103952119788242); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()` (전체 몇 초). 옵션 `_G.T2T_ONLY={x0,x1,zS,zN}`(겹치는 덩어리만), `_G.T2T_COLORS=true`(색만). 덩어리마다 FillRegion Air(−64..400) 뒤 WriteVoxels → 다시 실행해도 안전, Terrain:Clear 안 씀(운하 물). 범위 x −1200..1200, z −2480..−700.
  - **높이 맞추기(재 봄)**: 지형 겉면 = 맨 위 칸 가운데 + 4×채움 → 채움 = (h − 2 − 칸 밑)/4. 그래서 평지 윗면 정확히 0.5/24.5/104.5, 차도와 틈 0.1.
  - 모양: 놀이 영역은 평지(흙 + 풀 얼룩, 진흙은 검은 점 같아 뺌). 서쪽 PG 비탈 x < −476 (보도 −472 옆 한 칸 띄움) z −1360..−1468. 옹벽 자리 z −1472..−1500 에서 L1 시작(옹벽 파트 안 한 칸), 대계단 x −44..44 z > −1528 · 램프 쐐기 x 468..760 은 L0 (계단·램프 파트가 채움). 서쪽 언덕길 x −900..−700 z −1730..−1940 풀 비탈(동쪽 변은 x −712..−700 에서 내려옴, 물류 창고 안 덮게). 절벽: 바위 층 3단(높이 28±6 / 56±6 / 80, 각 5 동안 오르고 3 턱, 전면 ±2.5 들쭉날쭉) + Rock/Slate 띠, 밑 무너진 더미 14 깊이(Rock·Slate·흙, 계단 틈 |x|<84·고가 홈 784..896 둘레 비움). 절벽 계단 틈 x −68..68 = L1(계단 파트), 틈 가장자리 68..72 = 계단참 높이 턱(+쪽 44.5/84.5, −쪽 64.5/104.5), 틈 북쪽 z −1940..−1944 = 계단 3 경사 높이. 고가 홈 x 800..880 z −1880..−1956 = L1. 산: 경계 밖 거리 10..240 에서 L2+150..250 까지 오름 + 능선 노이즈, 남쪽은 z −960 → −700 에서 낮아짐(열림).
  - 블록아웃에서 뺀 파트 8묶음(바닥 폴더, 서쪽 비탈, 언덕길 밑, 절벽80_0..2, 고가 절벽 홈 바닥, 서쪽 언덕길) → `ServerStorage.Town2_TerrainReplaced` (OrigParent 속성). `town2_blockout.py` 맨 위 **`TERRAIN_FLOOR = True`** → 다시 지어도 안 만듦(줄 549 → 534). Town2Builder 에셋은 아직 예전 버전 — 다시 지을 일 있으면 `sh scripts/town2_build.sh` 가 새로 올림(빌더 끝 '지형 N' 숫자는 이제 커짐, 정상).
  - 검사(레이캐스트): 길 파트 5684 점 중 지형이 윗면 덮음 0, 길 밑 지형 꺼짐 0(L1 앞길 대계단 끝 1.15 → 고침). 건물 블록아웃 밑면: PG 묶음은 비탈에 걸쳐 있음(예전 쐐기와 같음), 버스 차고지 0.5 묻힘(예전과 같음), 물류 창고 서쪽 가장자리 0.76 덮음. 전망대 자리 지형 104.50 고름. 산 표본 348: 99..354 (평균 288). 계단참 x ±66 위는 계단 파트.
  - **남은 것(메시 옹벽 때)**: 동쪽 램프 북쪽 변(z −1500)에서 L1 지형 벽 둥근 면이 램프 위로 약 2 넘어옴(x 486 에서 높이 16 까지) — 램프 북쪽 옹벽 메시로 덮을 것 (✔ ⑦-15). 고가 홈 벽도 둥근 면이 홈 안으로 약 2(데크 밑이라 안 보임). 바닥 풀 얼룩은 4 칸 계단 모서리(⑤ 때 길 사이 땅 꾸밈으로 덮을 것).
- **⑤ 건물 복제 (2026-12-10 완료, 사용자 확인 "좋음" → place 저장 버전 222)**:
  - 사용자 결정: 기획 5채(경찰서·주차 빌딩·물류 창고·빌라 2동+놀이터·무선 중계 철탑)는 **블록아웃 상자 유지** → 나중에 한 채씩 새 세션에서 Blender. 마트+주차장은 **한 묶음으로 180° 돌림** (마트가 남쪽 주차장을 정면으로, 큰길엔 등).
  - 스크립트 **`scripts/town2_buildings.lua`** (6.8천 자, execute_luau 에 그대로). 다시 실행하면 `Workspace.Town2_Buildings` 지우고 새로. 원본 축정렬 경계 상자 중심 → 배치표 중심, 높이는 단 차이(L0 0, L1 +24, L2 +104; 병원 F1 바닥 1.5·CC 비탈 위 −2 등 원본 땅 0.5 기준 확인). PG 묶음 4개는 고정 dx −864 dz −1210. 카페는 `Cafe_ext` 상자로 중심(덩굴 빼고). 각 모델 속성 OrigName·Offset·RotY. 원본에 스크립트·프롬프트·패키지·게임 태그 없음 확인(Assistant 태그만).
  - 결과: 21 묶음, 실패 0. 묶음 = DeptStore · HT(PlazaBuildings HT_*) · PS(PlazaBuildings2 PS_*) · PlazaDressing.Checkpoint · PlazaDressing.Camp · ShopStrip · Mart+MartParking · BK(BK_CH_* 포함) · BT · S1~S4 · FireStationNE · Cafe · PG(PB2 PG_*) · BusDepot · SteelFrame · PlazaDressing.HillCorner · CityHall · HospitalMain(옹벽·앞마당·구급차 없이) · Office · CC(PB2 CC_*) · 묘지(PlazaDressing.Cemetery + Chapel_Site + Memorial).
  - **묘지 언덕**: 원본 묘지는 비탈 위(묘비 y 0→23, 북쪽으로 오름) → 원본 땅을 레이캐스트(묘지·건물·꾸밈 빼고)해 L2 지형을 104.5+높이(최대 +23, 북쪽 끝 127.4)로 Grass FillBlock 1880 칸. 남·동·서 20 동안 0 으로 줄고 북쪽은 L2 끝(−2180, 산)까지 이어짐. 지형 되돌리려면 `scripts/town2_terrain.lua` 를 `_G.T2T_ONLY={-560,-280,-1944,-2180}` 로.
  - 블록아웃 상자 22개(있음·있음(묶음)) → `ServerStorage.Town2_BuildingsReplaced` (OrigParent 속성). 남은 상자 6 = 기획 5 + 전망대. 잔해 띠 20 은 그대로. `town2_blockout.py` 맨 위 **`BUILDINGS_CLONED = True`** → 다시 지어도 상자 안 만듦 (줄 512). `town2_layout.py` 실제 크기로: 카페 98×102, 묘지 174×180, 마트 중심 −1009.5, 주차장 −863 깊이 136 → 검사 문제 0.
  - 검사: 실제 복제본 vs 길·오르내림·고가·옹벽 파트 — 정밀(GetPartsInPart) 겹침 0 (로터리 고리 경계 상자 걸림은 가짜), 검문소만 대로 위(계획대로). 건물 발밑 지형: L0 0.5 / L1 24.5 그대로, 건물 밑면이 전부 그 아래(묻힘) → 바닥 뚫는 지형 없음. PG 묶음은 예전 비탈 그대로.
  - 실제 범위(복제본): DeptStore x−386..−254 z−985..−815 · HT −223..−69 / −1053..−967 · PS 73..247 / −974..−856 · 검문소 −48..48 / −933..−807 · 캠프 287..313 / −1083..−997 · ShopStrip −832..−528 / −1088..−1020 · 마트+주차장 515..757 / −1087..−795 · BK −367..−173 / −1357..−1243 · BT −720..−520 / −1319..−1241 · S1~S4 95..357 / −1343..−1257 · 소방서 513..647 / −1372..−1248 · 카페 668..796 / −1385..−1246 · 시청 112..348 / −1750..−1590 · 병원 −466..−154 / −1762..−1598 · 사무실 441..679 / −1738..−1592 · CC −830..−710 / −1723..−1597 · 묘지 −507..−333 / −2140..−1960.
  - 안 옮긴 것(⑥ 잔해 때 볼 것): LotDressing·MedTent·Pharmacy·버스 정류장·HospitalFront·HospitalNW_Site 옹벽, 테라스 광장 오벨리스크(이름으로 못 찾음 — 원본 위치 사용자에게 물을 것).
- **⑥ 잔해·소품 (2026-12-10, 사용자 확인 "좋음" → place 저장 버전 223)**:
  - 사용자 결정: 폐차는 **퀄리티 높게 → Blender 새 폐차 키트**(기존 맵 승용차·트럭 89대는 텍스처 없는 단색 메시라 안 씀, 텍스처 있는 건 BurntBus·MilitaryTruck 뿐) — 이번엔 자리 상자만. 큰 소품 **약국·의료 텐트·버스 쉼터·구급차 2·주차장 꾸밈** 옮김. 밀도 **중간**. 오벨리스크 **테라스 광장**.
  - 스크립트 **`scripts/town2_props.lua`** (11천 자, execute_luau 에 그대로, 씨앗 6206). 다시 실행하면 `Workspace.Town2_Props` 지우고 새로. 폴더 Props / WreckSlots / Debris.
  - **오벨리스크**: 원본 = `CityRoadNetwork.Roundabout` 의 MonumentBase·Obelisk·ObeliskTop(쓰러진 꼭대기) 3 파트 (기존 로터리 섬 (0,0)). 상대 위치 그대로 (0, −1611) 광장 포장(25.1) 위. 쓰러진 꼭대기가 포장에 조금 박힘 = 원본과 같음.
  - **약국** (−560, −1605) · **의료 텐트** (−600, −1708): 병원 서쪽 L1 빈 땅(CC 띠 x −690 과 병원 띠 x −486 사이, 버스 차고지 −1552 북쪽, 물류 창고 띠 −1780 남쪽). 원본 회전 그대로. **구급차** 열린 것 (−250, −1583)·부서진 것 (−385, −1584) = 병원 정문(남쪽) 앞 띠 (병원 남쪽 끝 −1598, 보도 −1568).
  - **버스 쉼터** 2: 큰길 남쪽 보도 (−230, −1122, 길 쪽 −z) · 북쪽 보도 (−150, −1198, 180°). 버스 정류장(BusStop)·버스는 ShopStrip 복제에 이미 있음.
  - **주차장** Lot_087 → x 70..336, Lot_037 → x 420..732, 둘 다 L2 길 북쪽 z −2120..−2177 (바닥 판 `CityRoadNetwork.Lots.Lot_xxx` 같이 옮김, 윗면 104.6, 북쪽 끝 판 4 정도가 산 지형 밑으로 들어감). 상가 키트 풀 Foliage_GrassClump 26 → `PlazaProps.GrassTuft` (0-3 규칙). 주차된 차 17 은 원본 단색 차 그대로 + 속성 **WreckSwap** (폐차 키트로 바꿀 것).
  - **폐차 자리 상자 23** (`town2_layout.py` `wreck_slots()` 34 중 셋째마다 비움): 반투명 주황 상자 높이 7, CanCollide/Query 끔, 속성 WreckSlot = 길 이름. 레이캐스트로 길·고가 데크 위.
  - **잔해 띠** 15 (기획 5채 띠는 건물 지을 때까지 비움): 맵 것 Debris_RubblePile(시청 Rubble 것) 42%·Debris_TrashPile 25%·WeedBush(PlazaProps, 충돌 끔) 33%, 크기 0.75~1.35배, 아무 방향. 띠 둘레 10 걸음마다 24% 로 1~3개 무리, 바깥 가장자리에서 3~17 안쪽, 서로 5 이상. 놓을 때 GetPartBoundsInBox 로 건물·보도 겹침 버림(12). 결과 잔해 188·쓰레기 90·덤불 139 → 정밀 검사에서 로터리 보도 고리 파고든 2개 지움 = **415**.
  - 검사 (GetPartsInPart, 지형·띠 제외): 약국·텐트·구급차·쉼터·주차장 겹침 0, 잔해 겹침 0 (2개 지운 뒤).
  - **⑥-2 폐차 키트 결정 (2026-12-10 사용자)**: 차종 **4종** 세단·해치백·픽업트럭·승합(밴) × 상태 **3** 녹슨 방치(바퀴 빠짐·유리 깨짐) / 사고 찌그러짐(앞 구겨짐·보닛 들림) / 불탄 차(그을림·타이어 없음) = 12 모델. 비율 **녹 6 · 찌 3 · 불 1** (40대 → 녹 24·찌 12·불 4). 질감 **PBR 텍스처** (1024 SurfaceAppearance, 녹·불탄 상태 각각 굽고 페인트 색은 Color 맵만 색마다).
  - **⑥-2 진행 (2026-12-10)**: 스크립트 **`scripts/wreck_kit_build.py`** + 실행기 **`scripts/wreck_kit_run.py`** (스크래치 폴더에서 `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/wreck_kit_run.py -- <차종> <단계>`; 단계 build·rebody·bake·prev·export·check·all, 몸통 메시가 없으면 새로 만듦). ⚠ 텍스처는 그 차종 몸통 UV 에 묶임 → SPECS·`stations`·`lower_ring` 을 바꾸면 `rebody` + 10장 다시 굽기·올리기 (새 ID → `town2_wrecks_setup.lua` TEX 표 고침). `make_field`·바퀴·부품만 바꾸면 `build export` + `upload_models.py` (같은 ID 새 버전). 작업 파일 `exports/wreck/wreck_kit.blend`, 텍스처 `exports/textures/wreck/Wreck<종><Rust|Burnt><색>_<채널>.png`, FBX `exports/wreck/Wreck_<종>_<상태>.fbx`.
    - 구조: 몸통 = 단면 고리 로프트 (SPECS 표: W 폭·F 바닥·T 윗면·R 지붕 곡선, G 유리방 xa/xA/xC/xc·기둥, WH 바퀴 r·w·track·ax, 이음새 x). Body UV 는 차종마다 한 번(`bake_body_mesh`, 밑면·바퀴집 UV 0.25배) → 세 상태가 같은 UV. 상태 변형은 `make_field` (위치만의 매끈한 함수 — 부품이 같이 움직임; 높이 기준을 x 마다 바꾸면 부품이 따로 놀아 그릴이 묻힘) + `plane_matrix` 기울기 + 바퀴를 땅에 다시 놓음.
    - 상태: Rust = 앞왼쪽 바퀴 빠짐(브레이크 드럼이 땅에), 펑크 2, 옆창 2장 없음, 앞유리 금(GlassCrack). Crash = 앞 4.6 눌림(오른쪽 더, 맨 앞 0.5 는 통째로), 보닛 ∧ 들림·접힘, 오른쪽 범퍼 늘어짐·전조등 없음, 오른쪽 앞 펑크. Burnt = 유리·타이어·앞범퍼 없음, 림으로 내려앉음, 지붕 처짐.
    - 텍스처: 녹(Rust·Crash 공용) Normal/Roughness/Metalness + 페인트 Color 3 (세단 White·Red·Blue), 불탐 4장. 1장 ~13초 (CPU 16 샘플).
    - **세단 업로드 끝 (그룹 소유)**: 모델 Wreck_Sedan_Rust **109410179859144** · Crash **71064773788192** · Burnt **75475812387175** (`python scripts/upload_models.py <fbx...>` — 새 스크립트, ID 는 `exports/texture_ids.json` "_models"). 텍스처 10장 = texture_ids.json "WreckSedan" (전부 Approved).
    - **시험 배치 (사용자 확인 대기)**: `Workspace.Town2_Props.Wrecks` 에 3대 — 폐차자리_1 (−816, −1153) Rust_White, 폐차자리_2 (−586, −1139) Crash_Red, 폐차자리_4 (334, −1181) Burnt_V (뒤로 돌림). 땅 높이 = 레이캐스트 (큰길 차도 윗면 0.6). 겹침(GetPartsInPart, 지형·자리 상자 제외): 0 / 차선 표시 1 / 차선 표시 1 (바퀴가 얇은 차선 판에 닿음 — 도로 ⑦ 때 다시 깔리니 둠).
    - 겹침 검사 (`check` = overlap_check + coplanar_check): 타이어·바퀴 ↔ 몸통 0 (처음엔 사고 차 앞바퀴가 찌그러진 펜더를 뚫음 → 눌림 구역을 앞바퀴 아치 앞에서 시작하게 고침). 남은 쌍은 모두 일부러 묻은 이음(유리방 밑동·좌석·계기판·범퍼·거울대·너트). coplanar SAME 4/2/1 (작은 면), HIDDEN 0.
    - **해치백 끝 (2026-12-10)**: SPECS "Hatch" — 길이 22.6 (xf 11.3), 바퀴 r 1.75·w 1.4·track 4.2·ax (7.3, −8.4) (처음 −7.2 는 뒤 오버행이 길어 왜건처럼 보여 옮김), 유리방 xa 3.6·xA −0.2·xC −9.1·xc −10.75 (거의 선 뒷유리), C 기둥 두껍게 side_x0 −6.7, 이음 [3.1, −2.3, −6.4], hood_x 3.8, trunk_x −10.55. 끝단 F·T 높이·폭은 세단과 같게 둠 (`build_trim`·`pre`·텍스처 셰이더가 z 1.75~2.9 범퍼·3.05~3.95 그릴 등 고정 높이를 씀 — 픽업·승합도 끝단은 이 높이 근처로). 새 SPEC 키 **`bwrap`** (범퍼가 옆으로 감싸는 길이, 기본 2.3 = 세단) — 해치백 1.12 (2.3 이면 뒤 범퍼가 뒷타이어에 박힘). 크래시 가드: `Lp = xf − (ax0 + r + 0.57)` ≥ ~1.5 (해치백 1.68), `xf − 4.6` 이 xa 보다 1 이상 앞.
      - 업로드 (그룹, 전부 Approved): 모델 Wreck_Hatch_Rust **71339217245314** · Crash **125419882679892** · Burnt **122984268003296**, 텍스처 10장 = texture_ids.json "WreckHatch". `town2_wrecks_setup.lua` TEX 에 Hatch 추가 → Studio 실행: 변형 14 만듦 (세단 7 다시 + 해치백 7), 실패 0, 앞 = −X.
      - 고친 것: `preview_tex` 페인트 기본값 = PAINTS[차종] 순서, 미리보기에서 다른 차종 숨김 (세단이 같은 자리에 겹쳐 찍혔음).
    - **다음 (새 세션)**: ⓪ 시험 3대 사용자 의견은 아직 없음 (오면 먼저 반영). ① 픽업 → 승합을 같은 방식으로 (SPECS 에 차종 추가: 픽업은 짐칸(몸통 뒤를 열린 상자로), 승합은 큰 유리방·짧은 보닛; PAINTS 에 색 3씩 — 차종마다 다른 색 추천: 해치백 초록·노랑·흰, 픽업 파랑·회색·빨강, 승합 흰·베이지·하늘). ② 4종 다 되면 40대 배치 스크립트 `scripts/town2_wrecks_place.lua` (자리 23 + 주차장 WreckSwap 17, 비율 녹24·찌12·불4, **방향 = 자리 상자의 긴 축** (Size.X 가 길면 yaw 0°, Size.Z 가 길면 90° — 폐차자리_13·14·26·28·29 는 Z 가 긺, 모두 ry0) + 앞뒤 무작위 180°, 땅 위 길 자리만 ±8° 흔들기, 고가(12 폭) 는 흔들지 않음. 차 앞 = 모델 −X. 주차장은 원래 차 긴 축 따라감, 레이캐스트 높이, GetPartsInPart 검사) → 자리 상자·원래 단색 차 지움.
  - **픽업트럭 (2026-12-11, 빌드·굽기·내보내기 끝 — 업로드·Studio 남음)**: 설계안 `docs/handoff/픽업트럭_설계안.md` 그대로 SPECS "Pickup" + 새 키 `lift`(0.75)·`bed`(짐칸 고리 7점, 닫힌 고리도 윗점 7)·`handles`([-1.5])·`seats.rear=None`·**`rust_dz`**({(1,1): 0.05} — 앞왼쪽이 1.05 내려가 뒷왼쪽 바퀴집이 타이어에 닿아서 뒷왼쪽만 올림). Interior 판정은 `ls >= 12` 로 고정(세단·해치백 값 같음), 옆창이 한 장인 차종은 Rust 깨진 창 3→2·5→4 로 바꿈. 세단·해치백 결과는 안 바뀜 (새 키 없으면 기존 계산).
    - **업로드 끝 (그룹, MCP open_cloud_invoke — `ROBLOX_API_KEY` 는 401 만료, 사용자가 새로 넣어야 함)**: 모델 Wreck_Pickup_Rust **125868479998444** · Crash **95537369323420** · Burnt **102937668498280**, 텍스처 10장 = texture_ids.json "WreckPickup" (불탐 Normal·Roughness 는 올린 직후 Reviewing, 나머지 Approved). `town2_wrecks_setup.lua` TEX 에 Pickup 넣음.
    - **Studio 끝 (2026-12-11, 마을 place 82342558870429)**: `town2_wrecks_setup.lua` 실행 → 변형 **21** (세단 7·해치백 7·픽업 7: Rust/Crash_Blue·Gray·Red, Burnt_V), 실패 0, 앞 = −X, 텍스처 10장 EditableImage 로 다 열림. 스크립트가 원본이 없으면 `MODELS` 표(지금 픽업)로 `InsertService:LoadAsset` 해 넣음. **픽업 충돌 상자 6개** (짐칸이 열려 있어 바닥·앞·캡·짐칸 옆벽 2·테일게이트, 높이 기준 = Body 가운데 = Blender z 5.775) — 세단·해치백은 기존 2개. place 저장 안 함 (사용자가 함).
  - **승합(밴) 끝 (2026-12-11)**: 설계안 `docs/handoff/승합_설계안.md`. SPECS "Van" — 새 키 없음(`lift` 0.5·`bwrap` 1.9·`handles` [2.5, −4.3] 만). xf/xr ±13.6, W 5.45, T ≈ 5.85, R ≈ 10.4, 유리방 xa 7.9·xA 4.6·xC −13.0·xc −13.35, 기둥 B 1.6·C −4.6·D −9.6 (반폭 0.3), side_x0 −12.2, inset 0.45·roof_in 0.8, 바퀴 r 1.95·w 1.5·track 4.4·ax (9.0, −8.3), 이음 [7.4, 1.9, −4.9], hood_x 8.15, trunk_x −13.15, 좌석 front 2.6·rear −4.0. `rust_dz` 필요 없었음. 세단·해치백·픽업 코드 경로 그대로.
    - 업로드 (그룹, MCP open_cloud_invoke, 전부 Approved): 모델 Wreck_Van_Rust **73413618689078** · Crash **114096581247339** · Burnt **133980073401868**, 텍스처 10장 = texture_ids.json "WreckVan".
    - 자리: 폐차자리 23 (Size 긴 축 = 차 긴 축) + 주차 WreckSwap 17 (원래 차 긴 축 = Z, yaw ±1.5°). 주차장에서 12 간격으로 붙은 자리(Lot_037 510·522·534, Lot_087 76·88·196·208)는 **13.6 간격으로 벌림** (폐차 폭 12.6~13.4).
    - 변형: 종마다 녹 6(색마다 2)·찌 3(색마다 1)·불 1 → 녹 24·찌 12·불 4, 4종 10씩. 같은 변형 150 안·같은 종 30 안 이웃 0.
    - 방향: 앞뒤 무작위 180°, 땅 위 길만 ±8°, 이름에 "고가" 들어간 자리(고가 3·동쪽 고가 2·고가 접속로 1)는 안 흔듦. 높이·기울기 = 레이캐스트 5점 (방호벽·분리대·기둥·풀은 건너뜀; 기울기 큰 곳 없음).
    - 겹침 (GetPartsInPart, 지형·자리 상자·풀 제외): **0**. 처음엔 L1 앞길 16·17·20 이 분리대(16 은 기둥 밑도), 고가 29·31 이 방호벽에 닿음 → 겹치면 옆으로 0.75 씩 밀기 재시도 → 다섯 자리 모두 0.75 밀어 해결. 풀 덤불(GrassTuft)에 닿는 주차 5대는 둠.
    - **치운 것 (지우지 않음)**: `ServerStorage.Town2_WreckReplaced` 에 `WreckSlots` (자리 상자 23) · `ParkedCars` (원래 단색 차 17, 속성 OrigLot = 원래 Lot 이름). 스크립트는 다시 돌릴 때 여기서 자리를 읽음. **사용자 확인 뒤** 이 폴더 지우기 (지우면 스크립트 재실행 불가 — 자리 좌표가 필요하면 먼저 표로 옮길 것). place 저장은 사용자.
  - **80대로 늘림 (2026-12-11, 사용자: "좋은데 차가 너무 적어" + "너무 가지런해")**: 같은 스크립트에 `EXTRA` 표 (길 위 무리 16개 → 후보 44 중 40): jam(한 차선 줄, 같은 방향, 간격 27~33, ±15° + 20% 는 25~50°), crash(교차로 2~3대 뭉치, 반지름 11~14, 각도 아무렇게나), curb(가장자리 비뚤게, 간격 28~36, ±12°). 추가 자리는 원래 자리와 24·서로 14 이상 떨어짐. 중앙북 줄은 검문소(z −900~−932) 앞 z −1000 에 줄 섬.
    - 결과: 놓음 80/80, 같은 변형 이웃 0, 20° 이상 틀어진 차 12, **겹침 0** (풀 닿음 5), 옆으로 민 것 10.
  - **240대로 늘림 (2026-12-11, 사용자: "더 흩트르고 차량 3배 많이")**: 손으로 정한 `EXTRA` 표 → **`ROADS` 8개 길을 따라 무리를 무작위로 뿌리는 생성기** (큰길·중앙대로·서쪽길·동쪽길·북쪽길·L1앞길 서/동·L2길; 로터리 반지름 118·검문소 상자는 피함). 무리 = jam 35%(3~7, 간격 26~34, 15% 반대 방향) · crash 20%(2~4, 반지름 11~15, 아무 각도) · curb 25%(2~5, 간격 27~36) · single 20%. 최대 3바퀴 돌아 후보 ≥ 240 → 섞어 200 쓰고 나머지는 예비 (겹침이 안 풀리면 예비 자리로 바꿈, 최대 6번).
    - 각도 더 넓힘: 원래 길 자리 ±25° + 35% 는 30~80°, 고가 ±8°, 주차 ±10°, jam ±25°·curb ±20° (+ 30% 는 30~70°). 변형 풀 = 종마다 녹 36·찌 18·불 6 → 녹 144·찌 72·불 24. 이웃 규칙: 같은 변형 60 안·같은 종 25 안.
    - 결과: **놓음 240/240, 겹침 0** (풀 닿음 5), 예비로 바꿈 43 (예비 다 씀 — 더 늘리면 후보부터 늘릴 것), 20° 이상 틀어짐 99, 같은 변형 이웃 0. 보도·횡단보도에 걸친 차 몇 대 있음 (의도). 파트 약 3,400 (폐차 1대 = 메시 11 + 충돌 상자 2~3).
    - 업로드 키(`ROBLOX_API_KEY`) 만료 → `upload_luau.py` 401. 스크립트는 execute_luau 에 통째로 붙여 실행함.
  - **사용자 확인 "좋음" (2026-12-11)** → `ServerStorage.Town2_WreckReplaced` (자리 상자 23·원래 주차 차 17) **지움**. 지우기 전 자리 좌표를 스크립트 안 `SLOT_DATA`·`PARK_DATA` 표로 옮기고, 표로 다시 돌려 240대가 위치·방향 모두 이전과 같음(240/240, 최대 거리 0) 확인. 이제 스크립트는 Studio 의 자리 상자·원래 차 없이 돌아감.
  - **다음**: place 저장 (사용자). 그다음 ⑦ 도로·보도 + 방치 디테일 (새 세션).
  - 남은 것: ① **Blender 폐차 키트** (세단·해치백·트럭·승합 등, 녹·불탐·찌그러짐 텍스처, 그룹 소유 업로드) → 폐차 자리 상자 23 + 주차장 WreckSwap 17 을 바꿔 놓기 (새 세션). ② ✔ place 저장 (버전 223).
- 다음 할 일 (순서, 2026-12-10 사용자 "도로·보도는 마지막에 할게"): ④ 지형 ✔ → ⑤ 건물 ✔ (버전 222) → ⑥ 잔해·소품 ✔ (버전 223) → **⑥-2 Blender 폐차 키트 → 자리 상자 바꾸기** → ⑦ 도로·보도 + 방치 디테일(아래) (맨 마지막). 기획 건물 5채는 따로 한 채씩 (새 세션).
- **⑦ 방치 디테일 기획 (2026-12-11 사용자 지시·결정)** — 기존 도시 구조·도로 형태는 그대로, 오래 방치된 흔적을 세밀하게.
  - 지시 항목: ① 도로: 맨홀 둘레 아스팔트 파손·침하, 배수구 둘레 흙·낙엽, 크기·깊이 다른 작은 포트홀, 흩어진 자갈·콘크리트 파편. ② 인도: 블록 균열·파손, 들리거나 어긋난 블록, 경계석 파손, 블록 틈 잡초. ③ 시설물: 기울거나 녹슨 표지판, 페인트 벗겨진 소화전, 꺼진 가로등, 부서지거나 더러운 도로 시설물. ④ 건물 주변: 외벽 밑 먼지·습기 얼룩, 덩굴·이끼(0-6 규칙, 잎 없는 줄기 금지), 깨진 유리·작은 건축 잔해, 바랜 포스터·간판. ⑤ 배치 원칙: 일정 간격 금지, 같은 파손 모양·텍스처 반복 금지, 멀쩡한 곳과 섞기, 작은 디테일로 자연스럽게.
  - 결정: **시기 = 폐차 키트 끝낸 뒤 ⑦ 때** (차 자리 피해서 깖) · **만드는 법 = Blender 손상 키트** (포트홀·침하 맨홀·깨진 블록·경계석·파편을 메시+PBR 로 모양마다 4~6 변형, 무작위 회전·크기; DECOR 네모 파트 대신) · **밀도 중간** (길 표면 약 25~30%) · 글자(낙서·경고문·포스터) **영어**.
- **⑦-1 도로 손상 키트 1묶음 (2026-12-12, 사용자: 첫 묶음 = "도로 손상부터", place 는 폐차 240대 뒤 저장함)**
  - 방식 (CSG·지형 파기 안 함): 도로 판(두께 0.1, 윗면 0.6/0.65)은 그대로, 그 위에 **덧씌우는 껍데기 메시**. 블록아웃을 다시 지어도 안 사라지고, 폐차 레이캐스트도 안 바뀜.
    - 메시 바닥 = 도로 윗면 + 0.004. 구멍 바닥 0.02~0.06, 깨진 턱 H 0.09~0.14, 턱 바깥 0.5 안에 높이 0 → 그 바깥에서 Color 알파가 0 으로 빠짐 (SurfaceAppearance **AlphaMode Transparency**, 알파 경계는 노이즈로 흐트림). 깊이감은 턱 + 어두운 흙·자갈 바닥 + 물웅덩이(거칠기 0.06) + 구운 노멀.
  - 스크립트 **`scripts/road_damage_build.py`** (Blender 백그라운드: 스크래치에서 `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build.py -- build bake prev export`). 작업 파일 `exports/roaddmg/road_damage_kit.blend`, 텍스처 `exports/roaddmg/RoadDmg_{Color(RGBA),Normal,Roughness,Metalness}.png` (2048, 9개 공유 아틀라스 84 px/스터드), FBX `exports/roaddmg/RoadDamage_Kit1.fbx`, 미리보기 `prev_top/eye.png`.
    - KIT 표: RD_Pothole_A~E (작음·물·큰 물·길쭉(바퀴 자국)·턱 높고 부스러기 많음, 삼각형 880~950), RD_Manhole_A~D (sunk 내려앉음+물 / tilt 뚜껑 한쪽 들림 / patch 네모 땜질판 / dirt 흙·낙엽·물, 1000~1400). 모양 = 극좌표 고리 + 깨진 조각(다각 기둥). 꼭짓점 색 M(바닥·턱·알파·물)·N(뚜껑·틀·땜질·조각) 으로 셰이더가 구역을 나눔.
    - 색: `COLOR_GAIN` 1.25 (Roblox Asphalt 가 Color #3E3E40 보다 밝게 렌더됨 — 0.78 은 "검은 얼룩"처럼 보였음, 1.25 에서 가장자리가 도로와 이어짐 확인).
  - 업로드 (그룹, MCP open_cloud_invoke — `ROBLOX_API_KEY` 만료): 모델 RoadDamage_Kit1 **85575469019598** (MeshPart 9), 텍스처 = texture_ids.json "RoadDmg": Color **74119151268226** (v2), Normal 120771528652551, Roughness 106601761171090, Metalness 101650638414601.
  - 배치 **`scripts/town2_roaddmg_place.lua`** (execute_luau 에 그대로, 시드 20261212): 키트를 `ServerStorage.Assets.RoadDamage` 로 넣고 SA 붙임 → `Workspace.Town2_Props.RoadDamage` (다시 돌리면 지우고 새로). 길 `ROADS` 8개(폐차 스크립트와 같은 표)를 PASSES 2번 걸으며 무리(1~2 / 2~4 / 4~7, 간격 2~9)와 멀쩡한 구간(20%, 25~55)을 섞음. 포트홀 70% 는 차로 가운데 ±2.2~3.6(바퀴 자국), 맨홀 14% 는 차로 가운데. 크기 0.75~1.3배(맨홀 0.95~1.05), 아무 방향. 버리는 조건: 다섯 점이 같은 높이 아스팔트가 아님 · 둘레 상자에 길 판·지형 말고 뭐든(폐차·분리대·교각·소품) · 가운데 55% 가 차선·횡단보도 표시 위 · 같은 변형 30 안 · 로터리 r122 · 검문소. **CanQuery 꺼진 차선 점선·소품·폐차 메시는 검사 동안만 켰다가 돌려놓음** (2848개). 손상 메시는 충돌·Touch·Query·그림자 모두 끔.
    - 시험 (ONLY {"큰길"}, CLIP x −700..−200): **32개 (포트홀 25·맨홀 7), 폐차 겹침 0**, 덮은 면적 약 770 (구간 28000 의 ~3%). 눈높이 확인: 가장자리 이음새 안 보임, 맨홀 내려앉은 고리·물 반사 보임.
  - **사용자 확인 "좋음, 전체에 깔기" (2026-12-12)** → `ONLY = nil`, `CLIP = nil` 로 길 8개 전체: **245개 (포트홀 203·맨홀 42)**, 길마다 큰길 60·중앙대로 18·서쪽길 23·동쪽길 23·북쪽길 50·L1앞길서 11·L1앞길동 31·L2길 29. 버림: 길밖 120·막힘 440·표시 28·가까움 202. **폐차 겹침 0**, 바닥 높이 = 도로 윗면 +0.004 (245개 레이캐스트, 최대 어긋남 0.0012), 검사 때 켠 CanQuery 2848개 모두 원래대로. 덮은 면적 약 5300. place 저장은 사용자.
- **⑦-2 도로 손상 키트 2묶음 (2026-12-12 끝, place 는 ⑦-1 245개 뒤 저장함 — 사용자 확인. ⑦-2 뒤 저장은 사용자)**
  - 키트 = 배수구 4 (RD_Drain_A~D: 녹슨 쇠살+틀, 연석 쪽 흙·낙엽 띠, B 막힘+물, C 내려앉음+깨진 턱, D 물) · 자갈 4 (RD_Gravel_A~D, 2D 알갱이 + 3D 돌 12~26) · 콘크리트 파편 4 (RD_Debris_A~D, 큰 판·작은 조각·철근·벽돌, 먼지) · 금 6 (RD_Crack_A 긴 금 / B 가로 / C 별 / D 거북등 / E 잡초 / F 타르로 메운 금).
  - 사용자 (2026-12-12): **"AI 티 나는 균열이면 하지 마 / 티 안 나면 만들어도 돼"** → 첫 시도(매끈한 곡선·고른 폭·밝은 테두리·반듯한 다각형)는 버림. 지금: 짧게 곧다가 꺾이는 선(`walk`), 폭 크게 변함, 가장자리 골재 떨어짐, 아스팔트 테두리 알파 0(금 줄만 보임), 거북등 칸 일그러뜨림, 타르 메운 금.
  - 스크립트 **`scripts/road_damage_build2.py`** (Kit1 의 도우미를 import, 따로 아틀라스): `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build2.py -- all` (약 3.5분). 결과 `exports/roaddmg/road_damage_kit2.blend`, `RoadDmg2_{Color,Normal,Roughness,Metalness}.png` (2048, 85 px/스터드), `RoadDamage_Kit2.fbx`, 미리보기 `prev2_topA/B/C, eyeL/R.png`.
    - 꼭짓점 속성 이름은 `kM kN kQ kD kW` — **"N" 은 Cycles 가 노멀로 읽어서 전부 돌 색으로 구워졌음** (Kit1 도 `N` 을 씀 → Kit1 의 뚜껑·땜질 구역이 노멀 z 로 섞였을 수 있음, 사용자는 Kit1 '좋음' 했으니 그대로 둠).
    - 보로노이 Distance 는 칸 단위(0..1). 조각·자갈·철근·벽돌은 공유 칸(cell 1~4, UV 기준 노이즈), 금은 길이 방향 UV 섬.
  - 업로드 (그룹 597081155, MCP open_cloud_invoke, 전부 Approved): 모델 RoadDamage_Kit2 **87334523264473** (MeshPart 18), 텍스처 texture_ids.json "RoadDmg2" **v2**: Color 108134236156555, Normal 73673434524916, Roughness 137803541186487, Metalness 77051305453442. (v1 은 올린 직후 SA 에 붙였더니 Studio 가 실패를 기억해 흰색 → 다시 올림. **새 이미지는 `AssetService:CreateEditableImageAsync` 성공 + 1분 뒤에 붙일 것.**)
  - 배치 **`scripts/town2_roaddmg2_place.lua`** (시드 20261213) → `Workspace.Town2_Props.RoadDamage2`, 원본 `ServerStorage.Assets.RoadDamage2`. Studio 에 소스를 `ServerStorage.RD2_PlaceSrc` (StringValue) 로 넣어 둠 → 다시 돌릴 때 `_G.RD2 = { ONLY = {"큰길"}, CLIP = {x0=-700,x1=-200} }` (전체는 `_G.RD2 = nil`) 후 `return loadstring(game.ServerStorage.RD2_PlaceSrc.Value)()`.
    - 배수구 방향: **Blender +y(연석 쪽) → Roblox 지역 +Z** (`DRAIN_CURB = 1`, Studio 에서 확인). 큰길 가장자리 흰 선이 연석에서 1.2~1.8 (폭 0.6) → 쇠살(폭 1.2)을 연석~흰 선 사이 홈에 (쇠살 가운데 연석에서 0.6, `DRAIN_YMAX` 표 = Blender y 최대), 연석 쪽 껍데기는 연석 밑으로. 간격 40~110, 30% 건너뜀, 같은 변형 45 안 금지.
    - 금 65% / 자갈 19% / 파편 16%, PASSES 3 (사용자 "균열이 더 많았으면" → 처음 50%·2번에서 올림, 금은 같은 모양 16 안 금지·가까움 0.35). 자갈·파편 70% 는 가장자리 1.5~4. 긴 금은 길 방향 ±0.35, 가로 금은 직각. 금은 차선 표시 아래로 지나가도 됨.
    - 시험 (큰길 x −700..−200): **23개 (배수구 7, 금 10, 자갈 4, 파편 2), 폐차·⑦-1 겹침 0, CanQuery 3093 되돌림.**
    - 눈높이 확인 (v2 텍스처): 배수구 쇠살이 연석~흰 선 사이, 길 쪽 흙 껍데기가 흰 선을 살짝 덮음(흙이 페인트 덮은 모양), 꺾인 가는 금 자연스러움, 타르 금은 검은 띠. 길 가장자리 지형 풀이 파편 일부를 가림. 사용자: "좋은데 균열이 더 많았으면".
    - **배수구 높이 고침 (2026-12-12, 사용자 "하수구 물이 차선에 가려져")**: 차선 표시 윗면이 길 +0.02~0.03 인데 배수구 바닥이 +0.004 라 물·흙이 표시 밑에 깔렸음 → Studio 의 배수구 68개를 근처 표시 윗면 +0.002 이상으로 올림(속성 `Lifted`), 배치 스크립트·`RD2_PlaceSrc` 에 `DRAIN_LIFT = 0.03` (배수구만). 큰길 눈높이 확인: 물·흙이 흰 선 위로 보임. place 저장은 사용자.
    - **전체 (길 8개, `_G.RD2 = nil`): 268개 (배수구 68, 금 156, 자갈 23, 파편 21)**, 버림 길밖 247·막힘 484·표시 8·가까움 61. **폐차 겹침 0, ⑦-1 겹침 0**, 바닥 높이 어긋남 0, CanQuery 3093 되돌림. place 저장은 사용자.
- **⑦-2b 긴 금 Kit3 (2026-12-12, 큰길 시험 12개 — 사용자 확인 대기, place 저장 안 함)** — 사용자 "균열이 더 많았으면, 크게" → Studio 배율로 키우면 텍스처가 흐려지므로 Blender 에서 긴 금을 새로.
  - 키트 6 = 긴 금 4 (RD_CrackL_A 22스터드 갈래5·잔금 / B 엇갈린 두 줄+사선 / C 25스터드 잡초 몇 군데 / D 18스터드 타르 메움+끝에서 다시 갈라짐) · 거북등 2 (RD_Gator_A 넓은 판 7×5 + 가로지르는 금 / B 바퀴 자국 길쭉 8.6×3.4 + 양 끝 긴 금).
  - 스크립트 **`scripts/road_damage_build3.py`** (build2 를 import: strip 에 길이 방향 폭 곡선 `wfn` — 가운데 굵고 끝 가늚(`W_MID`), 갈래는 붙은 쪽 굵음(`W_TIP`), 군데군데 거의 끊길 만큼 가늚. `walk3` = walk + 처음 방향으로 조금씩 돌아옴(긴 금이 비스듬히 휘어 나가지 않게)). `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build3.py -- all` (약 3분, 단계 build·bake·prev·export·foot). 결과 `road_damage_kit3.blend`, `RoadDmg3_*.png` (아틀라스 25.5 스터드 → 80 px/스터드), `RoadDamage_Kit3.fbx`, 미리보기 `prev3_topL/topG/zoom/eye.png`, 칸 표 `kit3_foot.lua` (금이 지나가는 1.5 스터드 칸 — 배치 스크립트 FOOT 에 붙여 넣음, Blender +y = Roblox 지역 +Z).
  - 업로드 (그룹 597081155, MCP open_cloud_invoke, 전부 Approved): 모델 RoadDamage_Kit3 **76918119655489** (MeshPart 6), 텍스처 texture_ids.json "RoadDmg3": Color 89371330617810, Normal 70485942710022, Roughness 129987579397602, Metalness 109770480437113. CreateEditableImageAsync 4장 성공 뒤 붙임 → 정상.
  - 배치 **`scripts/town2_roaddmg3_place.lua`** (시드 20261214) → `Workspace.Town2_Props.RoadDamage3`, 원본 `ServerStorage.Assets.RoadDamage3`. 소스는 Studio `ServerStorage.RD3_PlaceSrc` → `_G.RD3 = { ONLY = {"큰길"}, CLIP = {x0=-700,x1=-200} }` (전체 `_G.RD3 = nil`) 후 `return loadstring(game.ServerStorage.RD3_PlaceSrc.Value)()`.
    - 겹침 검사는 상자 하나가 아니라 **FOOT 칸마다** (길 위·높이 같음, 폐차·⑦-1·⑦-2·소품 안 겹침, 차선 표시 밑은 됨), Kit3 끼리 칸 격자, 같은 변형 60 안 금지. 간격 14~40 마다 75% 시도, 한 자리 8번 시도, 긴 금 70% (길 방향 ±0.35, 반대 방향 50%) / 거북등 30% (±0.25), 배율 0.9~1.1.
    - 큰길 시험: **12개 (긴 금 10, 거북등 2)**, 버림 막힘 38·같은 변형 21·길밖 1, CanQuery 3231 되돌림. 눈높이 확인: 가는 긴 금 자연스러움, 타르 긴 금(D)은 중앙선 옆 검은 띠로 눈에 띔.
  - **사용자 (2026-12-12): "균열 너무 별로야, 다른 방식(텍스처 등)"** → 실사 스캔 텍스처로 다시 하기로 (사용자 선택). Workspace 의 RoadDamage3 시험 12개와 RoadDamage2 의 금 156개를 지움. `town2_roaddmg2_place.lua`·`RD2_PlaceSrc` 에 `NO_CRACK = true` (금 자리 rng 는 그대로 소비 → 나머지 자리 같음). Kit3 원본은 ServerStorage.Assets.RoadDamage3 에 남겨 둠(안 씀).
- **⑦-2c 실사 스캔 균열 Kit4 (2026-12-12, 전체 배치 400개 끝 — place 저장(사용자) 대기)**
  - 받은 자료 (사용자 허락, ambientCG CC0, `exports/roaddmg/scan_dl/<이름>/`): **Asphalt026C_4K-JPG (씀: 갈래·거북등 균열망)**, AsphaltDamageSet001_4K-PNG (투명 오린 땜질·벗겨짐 세트, 아직 안 씀), Road012C_4K-JPG (격자 모양 잔금이라 안 씀). 다른 PC 에선 `https://ambientcg.com/get?file=Asphalt026C_4K-JPG.zip` 다시 받기.
  - 파이썬: `python -m pip install pillow opencv-python-headless scikit-image` (사용자 site 에 깔림 → `-I` 대신 **`python -E -P`** 로 실행).
  - **`scripts/road_damage_scan_build.py`** (`python -E -P D:/god/scripts/road_damage_scan_build.py`, 약 20초): 홈 = Displacement·AO 고역 통과(흐림 12px − 원본) → 이력 임계(78/96 백분위) 균열망. 스캔 한 장 = **14 스터드**(원본 292 px/스터드 → 160 작업 → 80 최종, 늘림 없음). 한 장이 14 스터드마다 되풀이되므로 **atan(1/2)·atan(1/3) 방향으로 기울여 뽑음**(되풀이 31~44 스터드, 노멀도 같이 돌림 `rot_normal`). 긴 금 = 홈 따라 최소 비용 경로(`route_through_array`) + 붙은 갈래(0.35 스터드 넘으면 흐려짐), 끝으로 갈수록 문턱 올려 가늘게. 거북등 = 균열망 × 들쭉날쭉한 타원. 색 = 사진 밝기 비(Lrel) × Town2 아스팔트 sRGB (60,60,62), 홈 ×(1−0.7A), 금 둘레 때 0.3. 균열 밖 알파 0, 노멀 평평.
    - 조각 11 (아틀라스 25.6 스터드): 긴 금 RD_ScanL_A·B 22×3, C 14×3, D 11×3, E·F·G 12×3 / 거북등 RD_ScanG_A·B·C 8×7, D 12×9. 결과 `exports/roaddmg/scan/`: `RoadDmg4_{Color(RGBA),Normal,Roughness}.png` 2048, `kit4_pieces.json`, **`kit4_foot.lua`** (FOOT 칸, 조각 가운데 원점, 이미지 위 = Blender +y = Roblox 지역 +Z), `prev4_top.jpg`.
  - **`scripts/road_damage_scan_blender.py`** (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_scan_blender.py -- all`): 판 11개(원점 가운데, 높이 0, Kit3 와 같은 FBX 설정) → `RoadDamage_Kit4.fbx`, 눈높이 렌더 `prev4_eye.png`·`prev4_eye2.png`, 비교 `compare_kit3_vs_scan.jpg` (예전 Kit3 vs 새 스캔).
  - Metalness 맵 없음 (SA 기본 0). 
  - 업로드 (2026-12-12, 그룹 597081155, MCP open_cloud_invoke — 로컬 `ROBLOX_API_KEY` 가 401 Invalid API Key 라 스크립트 업로드 안 됨, 사용자가 키 새로 넣어야 함): 모델 RoadDamage_Kit4 **103708291094251** (MeshPart 11, 판 하나 = 꼭짓점 4), 텍스처 texture_ids.json "RoadDmg4": **Color 97322611692383, Normal 101785958713683, Roughness 138534933151695**.
    - **주의 (겪은 문제)**: 처음 올린 ID(112193761130963·127947676749695·131760118851635)는 Normal 이 아직 Reviewing 이고 Color 첫 로드가 실패한 상태에서 배치 스크립트가 SA 를 붙여 → Studio 렌더가 실패를 캐시해 **판이 밝은 회색 네모로만 보임** (EditableImage 로는 읽힘, SA 다시 만들어도·기다려도 안 고쳐짐). 같은 PNG 를 새 에셋으로 다시 올려 **승인 + CreateEditableImageAsync 성공 + 60초 기다린 뒤** SA 를 붙이니 정상. → 새 텍스처는 반드시 이 순서, 배치 스크립트를 업로드 직후 바로 돌리지 말 것.
  - 배치 **`scripts/town2_roaddmg4_place.lua`** (roaddmg3_place 복사, 시드 20261215, FOOT = kit4_foot.lua, 속성 `Road4`) → `Workspace.Town2_Props.RoadDamage4`, 원본 `ServerStorage.Assets.RoadDamage4` (SA 붙임). Studio 에 소스 StringValue 없음 (이번엔 execute_luau 에 붙여 실행; rbxmx 업로드 `RD4_PlaceSrc` 는 처리 중에 멈춰 안 씀) → 다시 돌릴 땐 파일을 붙여 넣거나 키 고친 뒤 `python scripts/upload_luau.py RD4_PlaceSrc scripts/town2_roaddmg4_place.lua`. 맨 위에 `_G.RD4 = { ONLY = {"큰길"}, CLIP = {x0=-700,x1=-200} }` (전체는 `_G.RD4 = nil`).
    - 큰길 시험: **12개 (긴 금 7, 거북등 5)**, 버림 막힘 27·같은 변형 가까움 8·길밖 0, CanQuery 3075 되돌림. 자리: x −673·−612·−583·−559·−523·−497·−460·−403·−375·−338·−300·−244 (z −1180..−1139).
    - 눈높이 확인: 위에서 보면 거북등은 사진 같은 잔금 무리, 긴 금은 가는 꺾인 선. 눈높이(5.5)에선 아스팔트에 묻혀 **은은하게** 보임 (안 보일 정도는 아님). 더 진하게 원하면 build.py 의 홈 어둡기(×(1−0.7A))·문턱을 올려 다시 굽기.
  - **전체 배치 (2026-12-12)**: 사용자 "좋아요, 균열 수 4배" → 배치 수치 GAP 14..40 → **5..12**, P_TRY 0.75 → **1.0**, ATT 8 → **12**, 같은 변형 최소 거리 60 → **NEAR 30** (`_G.RD4.NEAR` 로 바꿀 수 있음). 큰길 시험 12 → 49. **전체 `_G.RD4 = nil`: 400개 (긴 금 287, 거북등 113)** — 큰길 135, 북쪽길 63, L1 57, L2 44, 동 39, 서 31, 중앙 31. 버림 길밖 456·막힘 4063·Kit4끼리 455·같은 변형 가까움 847. 눈높이 (−480,6,−1150) 확인: 텍스처 로드됨(회색 네모 아님).
    - Studio 에 소스 **`ServerStorage.RD4_PlaceSrc`** (StringValue, GAP 5..12 판) 넣어 둠 → 다시 돌릴 땐 `_G.RD4 = nil; return loadstring(game.ServerStorage.RD4_PlaceSrc.Value)()` (파일 고치면 StringValue 도 다시 넣을 것).
    - **긴 금 치움 (2026-12-12, 사용자 "037_RD_ScanL_D 같은 1자형 균열만 없애줘")**: `RD_ScanL_A..G` 279개 → `ServerStorage.Town2_RoadDamage4_ScanL_Removed` 로 옮김 (지우지 않음, 실행 취소 지점 있음). 거북등(ScanG) 113개만 남음. 파일 `town2_roaddmg4_place.lua` 의 `P_LONG` 0.7 → **0** (Studio `RD4_PlaceSrc` StringValue 는 아직 옛 0.7 — 다시 돌리기 전에 파일로 바꿔 넣을 것). 사용자 확인 뒤 빼 둔 폴더는 지워도 됨.
  - **다음**: place 저장(사용자). 그다음 ⑦-3 인도 손상.
- **⑦-3 인도 손상 (2026-12-12 시작)** — 사용자 결정: **방식 = 스캔 블록 바닥 + 손상** (① 실사 보도블록 텍스처로 Town2 보도에 블록 무늬 ② 그 판 격자에 맞춘 손상: 실사 균열·틈 잡초는 Kit4 같은 판 데칼, 들림·어긋남·빠진 블록은 Blender 3D 블록 메시, 경계석은 깨진 연석 조각) · **자료 = ambientCG CC0 받아도 됨** (받기 전 이름·크기 알림) · 블록 = **PavingStones112** (낡은 회색 네모 판, 5×5).
  - **⑦-3a 보도 바닥 (끝, place 저장(사용자) 대기)**: 받은 자료 `exports/roaddmg/scan_dl/PavingStones112_2K-JPG/` (2K-JPG zip 34MB, 다른 PC 는 `https://ambientcg.com/get?file=PavingStones112_2K-JPG.zip`).
    - **`scripts/sidewalk_mv_build.py`** (`python -E -P`): 1024 로 줄임, Color × AO^0.8 (MaterialVariant 에 AO 칸 없음), Normal = **GL** (Roblox 는 OpenGL 형식 — 문서 확인), Roughness. → `exports/sidewalk/SW_*.png`. 업로드 texture_ids.json "Sidewalk": Color 83301550109701, Normal 84413188642333, Roughness 98018428585212 (승인 + CreateEditableImageAsync 성공 + 60초 뒤 붙임 → 정상).
    - **`scripts/town2_sidewalk_mv.lua`**: MaterialService 에 **MaterialVariant `Town2_Sidewalk`** (BaseMaterial Pavement, **StudsPerTile 10 → 판 하나 약 2 스터드**, **MaterialPattern Regular** — Organic 은 격자를 깨뜨림). **SetBaseMaterialOverride 안 씀**(옛 마을 Pavement 까지 바뀜) → `Town2_Blockout` 의 Pavement 파트 38개(Part 29 + Union 9: 중앙대로 4·큰길 4·로터리 고리 1)에만 `MaterialVariant`, Color = (238,232,220) (ColorMap 에 곱해짐), 원래 색은 속성 `OrigColor`.
    - **판 격자 규칙 (Part, 회전 0, 시험 판 3+1개로 확인)**: 텍스처가 **파트마다** 붙음 (월드 기준 아님) — 원점 = 파트의 **+X·+Z 모서리**, `u = xmax − x`, `v = zmax − z` (10 마다 되풀이; 위에서 볼 때 텍스처가 180° 돌아 있음 → 데칼 조각도 180° 돌려 놓을 것). 줄눈 위치(스캔 판이 조금 고르지 않음): **u ∈ {0, 1.82, 3.86, 5.89, 7.93}**, **v ∈ {0, 1.95, 3.96, 5.96, 7.96}** (mod 10). 판 (i,j) = u[i]..u[i+1], v[j]..v[j+1] → 월드 x = xmax−u[i+1]..xmax−u[i], z = zmax−v[j+1]..zmax−v[j]. 줄눈 폭 약 0.08.
    - **Union 은 다름**: 큰길 북쪽 보도 Union (x −424..−113.34, z −1208..−1188) 에서 z 는 규칙대로 맞고 **x 는 약 +0.75 어긋남** (CSG 전 원래 파트 크기를 쓰는 듯). → ⑦-3b 배치 전에 Union 9개는 하나씩 위에서 캡처해 x·z 오프셋을 재서 표로 (빨간 막대를 예상 줄눈에 놓고 보면 됨), 아니면 Union 위엔 판 맞춤 손상을 안 놓기.
    - 길이 이어지는 이음매(교차로·횡단보도에서 파트가 바뀌는 곳)에서 격자가 튐 — 대부분 횡단보도·교차로 틈이라 눈에 덜 띔. 위에서 보면 10 스터드 되풀이(왼쪽 줄 얼룩)가 보임 → 손상 덧씌움으로 흐트러뜨릴 것.
  - **⑦-3b 다음 할 일 (새 세션, 이 순서)**:
    1. **판 맞춤 손상 Kit5 (2026-12-12, 사용자 모양 "좋음" → 업로드·방향 검증 끝)**.
       - **업로드 (그룹 597081155, MCP open_cloud_invoke, 전부 Approved)**: 텍스처 texture_ids.json "SWDmg": Color **134579646627050**, Normal **140551079335029**, Roughness **116848820524562** (CreateEditableImageAsync 3장 성공, 1024² 로 읽힘 — 2048 아틀라스가 1024 로 줄어 판 해상도가 보도 MaterialVariant 의 절반, 눈높이에선 차이 안 보임). 모델 **SidewalkDamage_Kit5_v2 = 120431250364588** (첫 업로드 83232559465218 은 축이 180° 틀려 안 씀).
       - Studio 원본 **`ServerStorage.Assets.SidewalkDamage5`** (Model, MeshPart 24, SA 붙임: O 8 = AlphaMode Overlay·그림자 켬, T 16 = Transparency·그림자 끔, 모두 Anchored·CanCollide/CanQuery/CanTouch 끔, 속성 `SA`).
       - **축 검증 결과 (중요)**: FBX(-Z forward·Y up) → Roblox 지역 **X = −Blender x, Z = +Blender y** (처음 가정 "X = x, Z = −y" 와 180° 반대). EditableMesh 로 첫 업로드를 읽으니 u·v 둘 다 뒤집혀 있었음. 고침: `sidewalk_damage_blender.py` 의 `do_export` 에서 메시를 **Z 축 180° 돌려** 내보냄 (`to_b` 는 그대로 — lift() 의 회전축이 고정이라 to_b 만 바꾸면 들림 방향이 틀어짐), `mesh_info` 의 off = (−cx, cz, cy). 그래서 kit5_mesh.json off 값은 전과 같음. → **다른 키트도 방향이 중요하면 이 규칙**.
       - **검증 (시험 조각, 지워도 됨)**: `Workspace.Town2_Props.SWDmg_Test` = SW_Lift_A + _Skirt, 보도 Part `서쪽 길 x -440 보도` (x −424..−408, z −1404..−1208, 윗면 1.10) 판 (0,0), k=1·m=5 → 가운데 (−418.8925, 1.10, −1258.975), CFrame 회전 없음, 위치 = 가운데 + off. EditableMesh 윗면 꼭짓점 4개의 위치→(u,v) 와 UV→(u,v) 차이 최대 **0.02** (들린 판 기울기 만큼). 캡처: 윗면 사진·줄눈이 둘레 격자와 이어지고 색 같음. **남은 흠: 들린 쪽 옆면 띠(아틀라스 y 960..1088)가 밝은 회색으로 깨끗해 튐** → 배치 전에 `sidewalk_damage_build.py` 옆면 띠를 더 어둡고 때 묻게 (흙·그늘 그러데이션) 다시 굽고 Color 만 다시 올릴지 사용자에게 물을 것.
       - 배치 스크립트 위치 식: 판 (i,j) 가운데 x = xmax − uc − 10k, z = zmax − vc − 10m, MeshPart CFrame = CFrame.new(가운데 + off) (회전 없음), 판 조각과 같은 이름의 `_Skirt` 도 같이. 사용자 결정: 4종 전부, 종류마다 4 변형 · 빠진 판 흙 = ambientCG **Ground091_2K-JPG** (39MB, 받음 `exports/roaddmg/scan_dl/Ground091_2K-JPG/`, zip 도 남아 있음 — 지워도 됨).
       - **`scripts/sidewalk_damage_build.py`** (`python -E -P`, 약 10초) → `exports/sidewalk/dmg/SWDmg_{Color(RGBA),Normal,Roughness}.png` 2048 (102.4 px/스터드 = 보도와 같음), `kit5_pieces.json`, `prev5_top.jpg`.
         - 아틀라스: 왼쪽 위 1088² = **보도 타일 그대로** (`exports/sidewalk/SW_*.png` 복사, 둘레 32px 되풀이 여백, **Color 에 보도 파트 색 (238,232,220) 곱해 구움** — SA 는 파트 색이 안 곱해지므로) · 오른쪽 기둥·아래 = 데칼 칸 320px · y 960..1088 = 판 옆면 띠 2줄.
         - 줄눈 (SW_Color 에서 잼): U = {−0.03, 1.815, 3.85, 5.89, 7.94, 9.97}, V = {−0.02, 1.97, 3.975, 5.975, 7.97, 9.98}. 판 (i,j) = U[i]..U[i+1] × V[j]..V[j+1].
         - **조각마다 판 (i,j) 하나에 묶임** (그 판 사진을 그대로 쓰므로 둘레와 같음): 균열 C_A(1,0) B(3,1) C(0,2) D(4,3) · 빠진 판 M_A(2,1) B(4,0) C(1,3) D(3,4) · 들림 L_A(0,0 기움 0.26) B(2,2 기움 0.16) C(3,2 어긋남) D(0,1 어긋남) · 깨짐 B_A(1,1 3조각) B(4,4 4) C(2,3 5, 하나 빠짐) D(1,4 4). 사진에 원래 금 간 판 (0,3)·(2,4) 은 안 씀.
         - 균열 = 줄눈→줄눈 중간점 흔들기 선 1~2줄(둘째는 T 자), 폭은 Asphalt026C 홈 결로, 판 밖 알파 0 · 빠진 판 = Ground091 흙 + 벽 그늘 + 이웃 판 각진 모서리 깨짐 3~6 · 들림·깨짐 밑 = 흙 데칼(_Skirt, 판 전부 덮음 — 쐐기 틈으로 밑 보도 무늬가 안 보이게) · 깨진 판 조각선 = 흔들린 금을 raster 로 갈라 윤곽선(approxPolyDP) 다각형.
       - **`scripts/sidewalk_damage_blender.py`** (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/sidewalk_damage_blender.py -- all`) → `SidewalkDamage_Kit5.fbx` (메시 24 = 데칼 8 + 상자/조각 8 + _Skirt 8, 삼각형 627), **`kit5_mesh.json`** (메시마다 Roblox 지역 bbox 가운데 off·size·sa: "O" = 불투명(SA AlphaMode Overlay), "T" = 데칼(Transparency)), 미리보기 `prev5_eye.png`·`prev5_eye2.png`·`prev5_topview.png`.
         - 메시 원점 = 판 가운데·보도 윗면 높이 0. 데칼 +0.004, _Skirt +0.002, 상자 두께 0.30 (보도 속에 묻힘), 윗면 최저점 ≥ 0.006.
         - **방향 (검증 필요)**: 타일 (du,dv) → Blender (x,y) = (−du, +dv) 로 만듦 → FBX(-Z forward, Y up) 이면 Roblox 지역 (X,Z) = (−du, −dv) = 보도 규칙 (x = xmax − u, z = zmax − v) 과 같음 → **회전 없이** 놓으면 맞아야 함. Kit4 메모의 "Blender +y = Roblox +Z" 는 검증된 적 없음 (Kit4 는 무작위 회전이라 상관없었음). **임의 Y 회전 금지** (사진이 어긋남).
       - (끝남 — 위 업로드·검증) 옛 계획: ① 사용자 모양 확인 (미리보기 3장) ② 업로드: 텍스처 3장 (texture_ids.json "SWDmg") + FBX 모델 (그룹 597081155, MCP open_cloud_invoke) — 승인 + CreateEditableImageAsync 성공 + 60초 뒤 SA 붙임 ③ **조각 하나로 검증**: Town2 보도 Part(Union 말고, 회전 0) 위 판 (i,j) 자리 (월드 x = xmax − uc − 10k, z = zmax − vc − 10m, uc = (U[i]+U[i+1])/2) 에 SW_Lift_A 를 정방향으로 놓고 `AssetService:CreateEditableMeshAsync` 로 꼭짓점·UV 를 읽어 방향 확인 + 확인용 캡처 1장 (색·줄눈 맞는지). 어긋나면 `to_b` 만 바꿔 FBX 다시. MeshPart 위치 = 판 가운데 + off (bbox 가운데로 들어옴) ④ 배치 (아래 4번).
       - (보류, 원하면) 빠진 판 안에 판 부스러기 3D 조각 2~4개.
       - **옆면 띠 다시 굽기 (2026-12-12, 사용자 "다시 굽기")**: `sidewalk_damage_build.py` 2) 옆면 띠 — 콘크리트 ×0.62·채도 낮춤, 세로 물때 줄, 아래로 그늘(−45%), 위 가장자리만 살짝 밝게, 들쭉날쭉한 높이(위에서 35~75%)부터 흙(Ground091)이 덮음. 따로 씨앗 `default_rng(5150+k)` (전역 rng 를 쓰면 뒤 조각 모양이 바뀜 → kit5_pieces.json 같음 확인, 메시 다시 안 올림). 띠 평균 밝기 117 → 61. Color 만 다시 올림: **116344908892288** (MCP, 승인 + CreateEditableImageAsync 1024² + 60초 뒤 SA 24개 ColorMap 바꿈). texture_ids.json "SWDmg_Color" 갱신 (옛 값 `SWDmg_Color_v1_old`), `_model_SidewalkDamage_Kit5` = 120431250364588 로 고침. 로컬 `ROBLOX_API_KEY` 는 아직 401.
       - **배치 끝 (2026-12-12)**: **`scripts/town2_swdmg_place.lua`** (시드 20261217) → `Workspace.Town2_Props.SidewalkDamage5` (조각 3820 + _Skirt = MeshPart 5601, 속성 `SWDmg` = C/M/L/B). 시험 조각 SWDmg_Test 지움. Studio 소스 **`ServerStorage.SWD_PlaceSrc`** (StringValue) → 다시 돌릴 땐 `_G.SWD = nil; return loadstring(game.ServerStorage.SWD_PlaceSrc.Value)()` (파일 고치면 StringValue 도 같이).
         - 대상: MaterialVariant `Town2_Sidewalk` Part 29 (회전 0), Union 9 뺌. 파트마다 긴 쪽을 따라 손상 구간(12~40) / 멀쩡한 구간(8~36) 번갈아, 손상 구간 판마다 P × 가중치 (C 1.0 · B 0.75 · L 0.6 · M 0.45). 파트 가장자리 0.3 띄움, 겹침 = 판 + 0.25 상자 (윗면 위 3, 보도·지형·길표시 빼고 전부, CanQuery 꺼진 것 잠깐 켬 8253).
         - 사용자 결정: 시험 P 0.16 → 91개 → "확률 5배" (P **0.8**) → 250 → "더 빽빽하게" → 붙음 규칙 완화(**균열끼리는 붙어도 됨, 그 밖엔 상하좌우 막고 대각선 허용, 빠진 판끼리는 대각선도 막음**), 같은 변형 NEAR 16 → **11** → 큰길 시험 336 → "이대로 전체".
         - 전체: **3820 (균열 1293, 빠짐 746, 들림 857, 깨짐 924)**, 후보 판 13376, 버림 막힘 199·붙음 2126·같은 변형 1355. 눈높이 확인: 텍스처 로드됨, 들린 판 옆면이 그늘진 틈처럼 보임 (밝게 안 튐).
         - 흠/나중: 깨진 판 삼각형이 많아(조각당 120~166) 전체 약 13만 삼각형 — 휴대폰이 무거우면 깨짐 비율(W.B)을 줄일 것. 큰길 서쪽 보도 등에서 **지형 풀(Terrain 장식)이 보도 위로 솟아** 손상을 가림 (이번 일 밖 — 보도 밑 지형 높이 확인 필요).
         - **고침 (2026-12-12)**: 잼 — 보도 38개 밑 표본 57616 곳 중 지형이 윗면을 뚫은 곳 0, 전부 윗면 2 이내(보도 두께 0.6 바로 밑), 그중 Grass 14032 → 장식 풀이 보도를 뚫음. 사용자 결정 "밑 재질만 바꿈" (지형 모양 그대로, 4 스터드 칸이라 낮추면 가장자리 틈 생김). **`scripts/town2_terrain_sidewalk_fix.lua`**: 보도 bbox + PAD 2 → ExpandToGrid(4), 윗면 −8..+4 에서 `ReplaceMaterial(Grass → Ground)` + SetWaypoint. PAD 0 으론 가장자리 줄에 9830 남음 → PAD 2 로 0 (가장자리 0.25 까지 106383 표본 전부 Ground). 보도 바깥 2~6 스터드도 Ground 가 됨. `town2_terrain.lua` 를 다시 돌리면 이것도 다시 돌릴 것. 눈높이 확인: 보도 위 풀 없음. **남은 것: 차도(아스팔트) 밑 Grass 풀이 차도 위로 솟음** (서쪽 길 폐차 옆 등) — 원하면 같은 스크립트를 차도 파트에 돌리기.
    2. **틈 잡초**: 실사 잎 자료가 없음 → CC0 풀·잡초 알파(사진) 자료를 사용자에게 이름·크기 묻고 받기. **잎 없는 줄기 금지**. 줄눈(u·v 표)을 따라 짧은 풀 무더기.
       - **자료 받음 (2026-12-12, 사용자 "민들레+풀 3가지")** → `exports/roaddmg/scan_dl/weeds/` (gitignore, 다른 PC 는 다시 받기):
         - Poly Haven **dandelion_01** (CC0, 사진 Rob Tuytel) 1K: `dandelion_01_diff_1k.png` (**16비트 RGBA**, 알파 있음)·`_nor_gl_1k.jpg`·`_arm_1k.jpg`·gltf/bin. 주소: `https://api.polyhaven.com/files/dandelion_01` 의 gltf 1k + png diff 1k.
         - Poly Haven **grass_medium_02** (CC0, Rico Cilliers) 1K: 같은 구성 (diff png 16비트 RGBA).
         - ambientCG **Foliage004** (CC0) 2K-JPG zip 9.8MB: `Foliage004_2K-JPG_{Color,Opacity,NormalGL,Roughness}.jpg` (`https://ambientcg.com/get?file=Foliage004_2K-JPG.zip`).
         - 원본 메시는 안 씀 (삼각형 1만~100만+). 사진 잎만 오려 가벼운 판(카드) 무더기로 다시 만듦.
       - **아틀라스·Blender 끝 (2026-12-12, 사용자 모양 "좋음" — 그대로 업로드)**:
         - Studio 에서 잰 색: 지형 Grass (100,101,66) · LeafyGrass (88,94,62) · 덩굴 잎 텍스처 77669247244330 평균 (39,64,19) · 이끼 88648852029370 (87,87,29) · 89838256211209 (70,81,38).
         - **`scripts/sidewalk_weeds_build.py`** (`python -E -P`, 몇 초) → `exports/sidewalk/weeds/Weeds_{Color(RGBA 8비트),Normal(GL),Roughness}.png` 1024, `weeds_pieces.json`, `prev_weeds_atlas.jpg`. 조각 13: 민들레 잎 A~D·꽃 1 + 풀잎 Bundle·Blade1~5·Dry1~2 (원본 자르기 칸·돌리기는 스크립트 PIECES 표). **Foliage004 는 안 씀** (전부 맨 씨앗 줄기). 맨 줄기·꽃잎 띠·UV 찌꺼기는 자르기 칸 + 알파 0.5 로 가장 큰 덩어리만 남겨 뺌. 색: 녹색 잎 평균을 (64,80,34) 로 (Lab 색상 100%·밝기 60%), 마른 잎 (120,102,70), 꽃 채도 −25%. 알파 0 자리는 정규화 흐림으로 잎 색 채움 (평균 98,103,56). 민들레는 nor_gl 을 안 받아 밝기로 약한 노멀, 풀은 받은 nor_gl (돌린 조각은 벡터도 돌림). 같은 시트 안 같은 배율, 스카이라인 배치 (배율 0.917). 칸에서 밑동 = 아래.
         - **`scripts/sidewalk_weeds_blender.py`** (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/sidewalk_weeds_blender.py -- all|export|prev`) → `SidewalkWeeds_Kit7.fbx` (메시 10, 삼각형 합 636, 무더기당 48~72), `kit7_mesh.json` (off·size·tris, Kit5 와 같은 식), 미리보기 `prev7_eye.png`·`prev7_close.png`·`prev7_top.png`·`prev7_lineup.png`.
           - 무더기 10: `Weed_Dand_A/B/C` (로제트 잎 6/5/4), `Weed_Dand_F` (로제트 5 + 꽃 — 꽃대 없이 잎 사이에서 고개만), `Weed_Grass_A/B/C` (한 뿌리 부채꼴 9/7/8, C 는 마른 잎 많고 눕힘), `Weed_Line_A/B` (줄눈 따라 길이 1.3/0.8, **지역 x 축 = 줄눈 방향**), `Weed_Mix_A` (작은 로제트 + 풀 3).
           - 카드: 잎 한 장 = 마디 3 (민들레) / 2 (풀) 띠, 앞면 + 거꾸로 돈 뒷면 (진짜 양면), 노멀은 앞·뒤 모두 위로 기울임 (UP_BLEND 0.9). 너비는 조각 윤곽(profile)으로 빈 곳 줄임. 밑동 z = −0.05 (보도 속), 첫 마디는 가파르게 (안 그러면 잎이 보도 속으로 들어감 — 처음 미리보기에서 그랬음), 끝 z ≥ 0.012.
           - 원점 = 뿌리·보도 윗면 0. 내보낼 때 Kit5 처럼 Z 180° 돌림 (Roblox X = −x, Z = +y). 배치는 Y 회전 아무렇게나 (Line 만 줄눈 방향으로 0°/90°/180°/270°).
           - 흠: 풀 무더기가 민들레보다 작고 가늘어 눈높이에서 덜 보임 — 사용자가 원하면 `CLUMPS` 의 scale·n 을 키움.
       - **업로드 끝 (2026-12-12, 그룹 597081155, MCP open_cloud_invoke, 전부 Approved, CreateEditableImageAsync 1024² 3장 성공)**: texture_ids.json "Weeds7": Color **100445979784531**, Normal **129247714631631**, Roughness **107682140192189**, 모델 **SidewalkWeeds_Kit7 = 94962769676816** (MeshPart 10, 크기 kit7_mesh.json 과 같음).
         - Studio 원본 **`ServerStorage.Assets.SidewalkWeeds7`**: SA AlphaMode Transparency, CastShadow 끔, Anchored, CanCollide/CanQuery/CanTouch 끔, DoubleSided 끔 (메시에 진짜 뒷면 있음), 속성 SA = "T".
       - **배치 스크립트 `scripts/town2_weeds_place.lua`** (시드 20261218) → `Workspace.Town2_Props.SidewalkWeeds7` (속성 `Weed` = X 교차점 / G 줄눈 한가운데 / M 빠진 판 흙 안 / E 들린·깨진 판 가장자리 틈 (변 바깥 0.12) / K 연석 쪽 가장자리). Studio 소스 **`ServerStorage.WD7_PlaceSrc`** (StringValue, 주석 뺀 같은 코드) → `_G.WD7 = {...}; return loadstring(game.ServerStorage.WD7_PlaceSrc.Value)()`. `_G.WD7` 에 `PX`·`PX_DMG`·`PG`·`PG_DMG`·`PM`·`PK`·`CLEAN_MUL`·`NEAR`·`MIN_GAP`·`EDGE` 아무거나 넣어 바꿈.
         - 규칙: Part 29 (회전 0) 만, Union 9 뺌. 줄눈 표 U·V (Kit5 와 같음). Kit5 `SidewalkDamage5` 의 M/L/B 조각 위치 → 파트마다 판 번호 → 이웃 판이 손상이면 교차점 확률 PX_DMG. 긴 쪽 따라 잡초 구간(10~36)/깨끗한 구간(8~30, 확률 ×0.15). Y 회전 자유, Weed_Line 만 줄눈 방향 (±4°). 크기 0.8~1.2 (손상 옆·빠진 판 ×1.1). 뿌리 = 보도 윗면, CFrame = 뿌리 × 회전Y × off·s. 가까움: 아무 잡초 0.55, 같은 변형 4. 겹침 = 윗면 +0.15 위 상자 (보도·지형·길표시·Kit5 뺌).
         - 큰길 시험 1 (PX 0.05, PX_DMG 0.45, PG 0.035, PG_DMG 0.30, PM 0.75, PK 0.06): 801개, 삼각형 5만 → 전체면 약 9천개라 너무 무거워 낮춤. 확인 캡처 (−460,1.25,−1202 근처): 텍스처 로드됨, 뿌리가 줄눈에 맞음, 잎 테두리 없음.
         - **큰길 시험 2 (지금 놓인 것, 기본값 PX 0.03, PX_DMG 0.16, PG 0.02, PG_DMG 0.10, PM 0.45, PK 0.04)**: `_G.WD7 = { ONLY = {"큰길 동서 보도"}, CLIP = {x0=-900, x1=-456} }` → **358개 (교차 173, 줄눈 65, 빠진 판 36, 손상 가장자리 67, 연석 17), 삼각형 22168**, 막힘 4, 가까움 18. Kit5 비율(큰길 336 → 전체 3820)로 보면 전체 약 4000개·삼각형 약 25만 예상 → 무거우면 `PX_DMG`·`PX` 를 더 낮출 것. place 저장 안 함.
       - **전체 배치 끝 (2026-12-12, 사용자 큰길 시험 보고 "전체", 확률 기본값 그대로)**: `_G.WD7 = nil; return loadstring(game.ServerStorage.WD7_PlaceSrc.Value)()` 한 번 (끊김 없음) → 파트 29, **4361개 (교차 2051, 줄눈 1012, 빠진 판 404, 손상 가장자리 677, 연석 217), 삼각형 271608**, 후보 4693, 버림 막힘 73·가까움 259, Kit5 손상 2527 참고, CanQuery 잠깐 켠 것 13831 되돌림.
         - 종류별: Dand_A 349 · Dand_B 352 · Dand_C 460 · Dand_F 199 · Grass_A 391 · Grass_B 708 · Grass_C 261 · Line_A 586 · Line_B 757 · Mix_A 298.
         - 확인 캡처 안 함 (시험과 같은 코드·정렬 확인됨). place 저장은 사용자.
         - 흠/나중: 삼각형 27만 (Kit5 손상 13만과 합치면 보도만 40만) — 휴대폰이 무거우면 `_G.WD7 = { PX = 0.02, PX_DMG = 0.1 }` 처럼 낮춰 다시 돌림 (스크립트가 폴더를 지우고 새로 깜). 풀 무더기가 작아 덜 보이면 `sidewalk_weeds_blender.py` CLUMPS scale.
       - **다음 할 일**: place 저장(사용자) → ⑦-3b 3번 경계석 파손 (새 세션). (흠: 풀 무더기가 민들레보다 작아 덜 보임 — 원하면 `sidewalk_weeds_blender.py` 의 CLUMPS scale.)
    3. **경계석 파손**: 덧씌우기로는 깎을 수 없음 → 연석 파트를 손상 자리에서 둘로 자르고(길이 조정) 그 틈에 깨진 연석 마디 메시(이 빠짐·기욺·부스러기)를 끼움. 연석 = Concrete, 폭 1, 보도보다 +0.1.
       - **Kit8 메시 (2026-12-12, 사용자 모양 승인)**: `scripts/curb_damage_blender.py` (`timeout 590 D:/blender.exe -b --factory-startup --python ... -- all|export|prev`) → `exports/curb/CurbDamage_Kit8.fbx`, `kit8_mesh.json` (물체마다 Roblox 지역 off·size·tris·L), 미리보기 `prev8_<종류>.png`·`prev8_eye_<종류>.png`(눈높이)·`prev8_close_crumb/gap.png`.
         - 16종 (이름, 마디 길이 L): 이 빠짐 Chip_A 2·B 2.5·C 3·D 2 / 기욺 Tilt_A 3·B 4·C 2.5·D 3.5 (차도 쪽으로 5~11° 넘어지고 0.05~0.12 가라앉음, 보도 쪽 틈 흙) / 부스러짐 Crumb_A 3·B 4·C 3.5·D 2.5 (윗모서리 길게 깨짐 + 차도에 덩이 3~8) / 빠짐 Gap_A 3.5·B 4.5·C 3·D 5 (가운데 연석 없음, 흙 + 덩이). 삼각형 합 2654 (마디당 68~290).
         - 물체마다 3개 같은 원점: `<이름>` 겉면(연석 Concrete 색 190,188,180 그대로) · `_Break` 깨진 면 + 덩이(더 어둡게) · `_Dirt` 흙. 축 = Kit5 규칙 (내보낼 때 Z 180°) → **Roblox 지역 −Z = 차도 쪽**, 지역 Y 0 = 연석 밑면.
         - 고친 것: `hull_bm` 중복 꼭짓점 오류, `edge_cutter` = 정거장 5~6개 sin 깊이(양 끝 0) → 모서리를 길게 떼어냄 (예전 = 점 하나로 모인 피라미드 구멍 = AI 티), 덩이 `rock_pts` = 흔든 상자 모서리 (뾰족한 조각 금지).
       - **Studio 조사 (Town2 연석, 숫자)**: 연석 60개 전부 Concrete, 색 (190,188,180), 높이 0.7, 밑 0.5·위 1.2. 차도 윗면 0.6 (= 연석 밑 +0.1, 스크립트 ROAD_Z 와 맞음), 보도 윗면 1.1 (SIDE_Z 0.6 맞음). Union 9 (로터리 고리·섬 등) — 자를 수 없으니 뺌, 나머지 51 은 회전 0/90 직선.
         - **⚠ 보도 파트가 연석 밑까지 깔려 있음** (예: 북쪽 길 보도 z −1420..−1404, 연석 z −1420..−1419, 보도 0.5..1.1). → 연석을 깎아도 그 자리를 보도 파트가 채워 0.6 아래로 깎인 곳이 평평한 보도판으로 보임 (이 빠짐·부스러짐 바닥, 빠짐의 흙, 기욺 뒤 틈 흙 다 가려짐).
         - **배치 때 먼저 정할 것**: 손상 마디가 놓이는 보도 파트만 연석 쪽으로 폭 1 줄이기. 보도 텍스처 원점 = 파트 +X·+Z 모서리 → 연석이 **−X/−Z 쪽**이면 줄여도 판 격자 그대로, **+X/+Z 쪽**이면 격자가 1 밀림 → 그 보도 위 Kit5 손상·Kit7 잡초도 같은 만큼 옮기거나, 그 보도에는 얕은 것(기욺만)만 놓기. 연석이 어느 쪽인지 파트별 표를 먼저 뽑을 것.
       - **업로드·Studio (2026-12-12)**: 사용자 모양 승인. 모델 **121957615977085** (그룹 597081155, MCP open_cloud_invoke — 로컬 `ROBLOX_API_KEY` 401), texture_ids.json `_models.CurbDamage_Kit8`. → `ServerStorage.Assets.CurbDamage8` (MeshPart 40, PackageLink 지움): 겉면 Concrete 190,188,180 · `_Break` Concrete 148,145,137 · `_Dirt` Ground 88,74,58 (CanCollide 끔), 충돌 Box.
       - **연석·보도 표 (숫자)**: 연석 Part 50 + Union 9 (땅 0.5..1.2 에 36 Part, L1 앞길·광장 y24.5, L2·고가 접속로 y104.5 에 14). 밑은 전부 지형 Ground (연석 밑면 높이) → 잘라도 구멍 아님.
         - 보도가 연석의 +X/+Z 쪽 = 보도 −변을 줄임 → 무늬 그대로: **21** (땅 15, 높은 곳 6). 보도가 −X/−Z 쪽 = 보도 +변을 줄임 → 무늬 1 밀림: **25** (땅 17, L1 앞길 남쪽 2, L2 남쪽 1, 고가 접속로 서쪽 2, 광장 3). Union 보도 위 짧은 연석 4 (x ±423..424, z −1131..−1112 / −1208..−1189) 는 뺌.
         - **사용자 결정: 전부 줄이기** — 무늬가 밀리는 보도는 그 위 Kit5·Kit7 도 같이 −1 옮김.
       - **`scripts/town2_curb_place.lua`** (시드 20261219, Studio 소스 `ServerStorage.CB8_PlaceSrc` — 머리 주석만 뺀 같은 내용, 파일 고치면 같이):
         - ① 보도 줄이기 (변마다 한 번, 다시 돌려도 안 겹침): 보도 Part 속성 `SWOrigSize`·`SWOrigPos`·`CurbShrink`("-Z,+X"). 그 변 전체가 연석들로 덮였을 때만. +변이면 그 보도 위 Kit5·Kit7 을 −1 (속성 `CurbShiftX/Z`), 반대 끝 넘는 것 → `ServerStorage.Town2_CurbShiftRemoved`.
         - ② 배치: 길이 25 미만 연석(모퉁이 끝) 뺌, 끝에서 3 띄움. 간격 = 70% 10~38 / 30% 55~140 (멀쩡한 구간), 같은 변형 30 안 금지, 종류 가중치 이 빠짐 .32·기욺 .24·부스러짐 .26·빠짐 .18. 장애물 상자(마디 + 차도 쪽 2) = Wrecks·RoadDamage·RoadDamage2(배수구만)·Debris·Props. 연석 띠 안 Kit5 판 있으면 피함, Kit7 잡초는 치움(`CurbGapWeed`, 다시 돌리면 제자리).
           원래 연석 → `ServerStorage.Town2_CurbReplaced` (자식 ObjectValue `OrigParent`), 자른 조각 = 원래 부모·같은 이름·속성 `CurbCut`. 마디 = `Town2_Props.CurbDamage8` (속성 `Curb8` Face/Break/Dirt, `CurbVar`). 방향 검사: Break 는 차도 쪽, 기욺 Dirt 는 보도 쪽 → 틀림 0.
         - 실행: `_G.CB8 = {...}; return loadstring(game.ServerStorage.CB8_PlaceSrc.Value)()`. 시험 `{ CLIP = {x0=-900, x1=-456, z0=-1200, z1=-1120} }`, 전체 `_G.CB8 = nil`, 되돌리기 `{ UNDO = true }` (+ `UNDO_SW = true` 면 보도 줄임·Kit5/7 옮김까지).
         - **방향 고침 (2026-12-12)**: Studio 에 들어온 Kit8 메시는 지역 Z 가 `kit8_mesh.json` 과 반대 (깨진 면이 보도 쪽에 보임 — 예전 "방향 틀림 0" 검사는 OFF 위치만 봐서 못 잡음). 스크립트는 이제 `cf * CFrame.new(-o.X, o.Y, o.Z) * CFrame.Angles(0, π, 0)` (길이 방향 거울상). 놓인 228개도 같은 식으로 돌림 (속성 `CurbFlip`).
         - 시험 결과: 연석 2 (z −1188.5 / −1131.5, 각 444 길이) → **놓음 17** (이 빠짐 3·기욺 2·부스러짐 8·빠짐 4), 막힘 3, 보도 줄임 2 (`큰길 동서 보도` 둘), Kit5·7 옮김 463 (넘쳐 치움 6). 확인 캡처: 보도 무늬와 옮긴 잡초·손상 판 맞음, 빠짐 마디 흙 보임.
       - **전체 배치 끝 (2026-12-12, 사용자 "좋음, 전체 배치")**: `_G.CB8 = nil` → 길이 25 이상 연석 31 → **놓음 228** (이 빠짐 60·기욺 47·부스러짐 73·빠짐 48, MeshPart 551), 막힘 61, 방향 틀림 0. 보도 줄임 26변, Kit5·7 옮김 5114 (넘쳐 치움 60 → `ServerStorage.Town2_CurbShiftRemoved`), 잘린 원래 연석 → `ServerStorage.Town2_CurbReplaced`.
         - 못 줄인 변 1: `북쪽 길 보도` (x −472..−24, z −1419..−1404) 의 +Z 변 — 연석이 x −456..−424 만 덮어 그 연석(32 길이)엔 손상 없음. 안 잘린 긴 연석 3 = 그 연석 + L2 x859..900 · 광장 x44..80 (짧아서 자리 안 남).
         - **다음**: place 저장(사용자). 밀도 바꾸려면 `C.GAP_S`·`P_LONG` 고치고 다시 실행 (같은 시드, 보도는 다시 안 줄임). 흠 가능성: 무늬 밀린 보도에서 Kit5 가 건물 쪽 끝으로 1 옮겨져 벽에 닿는 것 — 검사 안 함, 보이면 알려 달라고 할 것.
    4. (끝남 — 위 '배치 끝') 배치 스크립트 `town2_swdmg_place.lua` — Kit4 (`town2_roaddmg4_place.lua`) 의 칸(FOOT) 겹침 검사 방식, 판 격자 규칙 위 표로 판 가운데에 맞춤, 건물·소품·폐차·잔해 띠 겹침 금지, 같은 변형 가까이 금지, 멀쩡한 구간 섞기. 큰길 시험 → 사용자 확인 → 전체.
- **⑦-4 닳은 차선·횡단보도 페인트 Kit6 (2026-12-12, 전체 배치 3560 끝 — place 저장(사용자) 대기)** — 사용자: "횡단보도·차선이 너무 새것 → 군데군데 지워진 느낌".
  - 조사 (전): 페인트는 전부 SmoothPlastic Part. 땅 `Town2_Blockout.길표시` 529 = 실선 `차선` 77 (흰 39 폭 0.6 · 노랑 38 폭 0.5, 길이 6~1270), `차선 점선` 130 (0.6×2~10, 이미 색·투명 흩음), `횡단보도` 217 (2×8, 폴더 = 횡단보도 하나), `로터리 안쪽 선` 60 (0.6×3.6 고리 현) + `로터리 차선 점선` 44, `정지선` 1. 고가 `고가도로` 안 `가장자리 선` 98·`노란 선` 94·`차선 점선` 316 (두께 0.04, 146개 기울어짐). 땅 선 길이 합 26248, 고가 15046. 땅 페인트 밑면 = 길 윗면.
  - 자료: ambientCG **RoadLines001~005** (2K-JPG, CC0, **사진 기반 PBRApproximated** — 다른 RoadLines 0xxA/B/C 는 Substance 절차 생성이라 안 씀) → `exports/roadpaint/src_dl/` (.blend 지움). 001 = 깨끗한 블록 3 (Opacity 없음 → 밝기로 알파), 002 = 균열 정도 다른 블록 5, 003 = 긴 선 (세로 이음 없음), 004 = 많이 닳은 긴 선. 닳는 순서는 Kit4 의 Asphalt026C Displacement (골재 높은 곳부터 페인트 빠짐).
  - **`scripts/road_paint_build.py`** (`python -E -P`, 25초) → `exports/roadpaint/RoadPaint_{Color(RGBA),Normal(GL),Roughness}.png` 1024 (40 px/스터드, 아틀라스 25.6 스터드), `kit6_pieces.json`, 미리보기 `prev6_atlas.jpg`·`prev6_line.jpg`.
    - 칸 42: **Mid** 8 (긴 선 가운데 12 스터드), **EndS** 3 (선 시작: 위 = 선 끝) / **EndE** 3 (선 마지막: 아래 = 선 끝), **Cross** 8 (2×8, 002·001 블록을 늘림, A~C 약 / D~F 중 / G~H 바퀴 자리), **Ring** 6 (5, 고리), **Dash10** 10, **Dash5** 4. 칸 폭 1.0 에 페인트 0.595 (Cross 2.5 에 2.0).
    - **이음매**: Mid·End 의 이어지는 끝 1.6 스터드는 모두 같은 '기준 칸'(닳음 0.2, 밀기 0) 값으로 섞음 → 아무 칸끼리 붙여도 이어짐 (003 선 6 주기, 아스팔트·저주파 12 주기 샘플). 그래서 **긴 선 칸은 돌리지 않음** (모두 지역 +Z = 선 시작 쪽).
    - 닳음 W = `patchy()` (0.45×칸 닳음 + 저주파 덩어리 — 고른 점무늬 금지, 사용자 '필터 같음' 피함) + 끝·모서리 더(End 끝 2.5, Dash 끝 1.5, Cross 끝 1.4·모서리). 엷어짐(반투명) 최대 38%. 색 = 사진 페인트 밝기 × (1, .975, .92) × 때(저주파 + 벗겨진 둘레).
  - **`scripts/road_paint_blender.py`** (`timeout 590 D:/blender.exe -b --factory-startup --python ...`) → `RoadPaint_Kit6.fbx` (판 42, 원점 칸 가운데, Blender +y = 아틀라스 위 = Roblox 지역 +Z).
  - 업로드 (그룹 597081155, MCP open_cloud_invoke, 전부 Approved, CreateEditableImageAsync 1024² 성공 → 60초 뒤 붙임): 모델 **83315803494801**, texture_ids.json "RoadPaint6": Color **126065911713552**, Normal **107115698106393**, Roughness **111293103250909**.
  - **`scripts/town2_roadpaint_place.lua`** (시드 20261216): 키트 → `ServerStorage.Assets.RoadPaint6` (SA AlphaMode Transparency), 판 → `Workspace.Town2_Props.RoadPaint` (속성 `RoadPaint` = 종류, `SrcName`). 높이 = 길 윗면 레이(페인트·소품·건물 뺌) **+0.010** (Kit4 균열 +0.0044 위, 배수구 +0.022 아래 — 균열은 투명 정렬로 페인트 위에 보임, 눈높이 확인 OK). 색은 **SA.Color** 로 (흰 236,229,210 / 노랑 212,166,56). 긴 선: n = round(L/12) (≥2) 칸 EndS + Mid… + EndE, 14 미만·점선 → Dash10(≥7.5)/Dash5. 횡단보도: 폴더 줄들 가로 위치 → 차로 수 round(폭/12) → 차로 가운데 ±1.9~3.9 줄은 G·H·F (바퀴 자리), ±1.2 안은 약한 칸. 로터리 안쪽 선은 반시계로 방향 맞춤. 묻힌 원래 페인트(길 윗면이 0.05 넘게 위)는 버림.
    - **원래 페인트는 `ServerStorage.Town2_PaintReplaced` 로 옮김** (자식 ObjectValue `OrigParent` = 원래 부모; 같은 이름 폴더가 많아 경로 대신). 다시 돌리면 먼저 제자리로 돌려놓고 새로 깜. `_G.RP6 = { UNDO = true }` = 되돌리기만.
    - 시험: `_G.RP6 = { CLIP = {x0=-700, x1=-200, z0=-1200, z1=-1120} }` → **원래 70 → 판 298** (실선 8 — 맵을 가로지르는 긴 선이라 전체 길이 다 바뀜, 횡단 28, 점선 34), 묻힘 0, 길 못 찾음 0. 확인 캡처 (−392,6,−1168): 텍스처 로드됨, 노란 겹선 끝 닳음·횡단보도 닳음·균열 보임.
  - **전체 (2026-12-12, 사용자 "전체")**: `_G.RP6 = nil` (스크립트를 execute_luau 에 붙여 실행, 몇 초) → **원래 1037 (시험 70 되돌림) → 판 3560** | 실선 241 횡단 217 점선 518 고리 60 | 묻힘 버림 310, 길 못 찾음 0. Studio 자손 7132 (판 + SA). 묻힘 검사(원래 선 가운데 레이): 길/분리대 6·동쪽 고가 데크/방호벽 밑 12·큰길 고가 떨어진 칸 잔해 1 — 원래 페인트도 가려져 안 보이던 자리라 버림이 맞음.
  - **다음**: place 저장(사용자). 그다음 ⑦ 시설물 (새 세션) — 0-19 ⑦ 기획 ③: 기울거나 녹슨 표지판, 페인트 벗겨진 소화전, 꺼진 가로등, 부서지거나 더러운 도로 시설물. 시작할 때 "기존 맵 것 재사용 vs 새로" 먼저 묻기.
  - **주의 (다른 배치 스크립트)**: Kit1·Kit2·Kit4 배치(`town2_roaddmg*_place.lua`)와 배수구 올림은 `Town2_Blockout.길표시` 의 페인트를 피하거나 그 위로 올림. 전체를 바꾼 뒤 그 스크립트를 다시 돌리면 피할 페인트가 없어 조용히 겹침 → 다시 돌릴 땐 `Town2_Props.RoadPaint` 판(속성 `RoadPaint`)을 대신 보도록 고칠 것.
- **⑦-5 시설물 — 끝 (place 저장함, 사용자 2026-12-12). 절 전체는 `Town_기록.md` "0-19 ⑦-5" 로 옮김** (`Workspace.Town2_Props.StreetFurniture` 373, 배치 `scripts/town2_furniture_place.lua` / FP9_Place 88598792739895, Kit9 = `ServerStorage.Assets.Kit9`).
- **⑦-6 자연이 덮음 (2026-12-12 시작)** — 사용자 고름: ⑦ 기획 "더 넣을 것" 중 **자연이 덮음** 먼저. 키트가 4개라 한 세션에 하나씩: ⑦-6a 도로 틈 풀 (끝, 나무 뺌) → ~~⑦-6b 낙엽 더미~~ (2026-12-12 사용자 "스킵") → **⑦-6c 고인 물웅덩이 (다음)** → 낙엽 더미 → ⑦-6c 고인 물웅덩이 → ⑦-6d 쓰러진 나무·가지. 그 뒤 ⑦ 남은 것: 건물 주변 흔적, 생존자 흔적, 구조물 붕괴, 분위기(누런 먼지 낮).
  - 맵 조사 (2026-12-12): 맵 식생 `ServerStorage.PlazaProps` TreeA 31×50×31 (PS_Tree1_Trunk Wood + _Leaves Plastic TextureID **77669247244330**) · TreeB 42×53×49 · WeedBush 8×5×8 · GrassTuft 5×3.4×4.7 (Material Grass) · GrassStrip. **잎 아틀라스 77669247244330 = 512², 2×2 사분면 모두 불투명 초록** (평균 Q0 왼위 24,47,14 · Q1 오른위 54,77,24 · Q2 왼아래 31,58,17 · Q3 오른아래 44,74,22) → 잎 모양은 육각 카드 윤곽이 냄. 이미지는 그룹 비공개라 Open Cloud(asset-delivery 권한 없음)·썸네일로 못 받음 → 미리보기는 대용 `exports/nature/leaf_standin.png` (위 평균색 + 잡음 + 가운데 잎맥, Blender 밖 PIL 로 만듦 — 다른 PC 는 인수인계의 평균색으로 다시 만들기; Blender 안 `im.pixels` 로 쓰면 검게 저장됨). 도로 위 물은 포트홀·맨홀·배수구 안에만 있음 (블록아웃 물웅덩이 없음 — ⑦-6c 는 새로).
  - 셈 (Town2_Props 파트 수): Wrecks 3300 · SidewalkDamage5 5601 · SidewalkWeeds7 4268 · RoadPaint 3560 · StreetFurniture 646 · CurbDamage8 551 · RoadDamage 245 · RoadDamage2 112 · **RoadDamage4 113 (실사 균열, 속성 `Road4` = Long/Gator)** · Debris 227 · Props 345.
  - **⑦-6a Kit10 도로 틈 풀 — 끝 (2026-12-12)**. 키트 제작·업로드 기록은 `Town_기록.md` "⑦-6a Kit10" 절.
    - 사용자: 어린 나무(Sap_A~D) "맘에 안 들어 안 만들 거야" → Studio `Assets.Kit10` 에서 지움 (풀 7종만 남음, 모델 136972920828735 안에는 그대로 있음). **나무는 다시 만들지 않음.**
    - 배치 `scripts/town2_nature_place.lua` (Studio 사본 `ServerStorage.NP10_PlaceSrc`, 실행 `_G.NP10=nil; loadstring(game.ServerStorage.NP10_PlaceSrc.Source)()`, 시험 `_G.NP10={CLIP={...}}`, 되돌리기 `_G.NP10={UNDO=true}`) → **`Workspace.Town2_Props.Nature10` 317포기** (균열 위 163 · 연석 밑 146 · 지상 분리대 밑 8; 속성 `Nature10` = Crack/Gutter/Median). 예산 400 — 균열 먼저, 연석 밑 후보 656 은 남은 몫으로 솎음.
      - 균열 = RoadDamage4 거북등 113 의 FOOT 칸(금 있는 칸) 위 0~3포기. 연석 밑 = 차도 안쪽에서 보도 쪽으로 레이캐스트해 **연석 면**을 찾고 거기서 반폭×0.75 (큰길 북쪽은 차도 끝과 연석 사이 2 스터드가 지형, 남쪽은 차도가 보도 밑까지 들어감 → 차도 끝 좌표 쓰면 안 됨). RG_Line 은 연석 방향.
      - 막힘 대부분 폐차 AABB (box 161), 횡단보도(RoadPaint=Cross) 피함, CurbDamage8 겹치면 버림.
    - 같이 치움 (사용자 "weed_bush·Debris_TrashPile 같은 수풀·쓰레기 지워줘"): Town2_Props·Town2_Buildings 의 **WeedBush 168 · Debris_TrashPile 89 · Road_GutterDebris_Litter 5** → `ServerStorage.Town2_BushTrashRemoved` (각각 `OrigParent` ObjectValue, 되돌리기 가능). 옛 맵(PlazaDressing·CityRoadNetwork·LotDressing 등, Town2 범위 밖)은 그대로 — PlazaDressing 은 시설물 복제 원본이라 지우면 안 됨.
    - place 저장은 사용자.
  - ~~⑦-6b 낙엽 더미~~ — 2026-12-12 사용자 "낙엽 스킵".
- **⑦-7 도로 끊긴 끝 고치기 (2026-12-12 조사만, 사용자 "말도 안 되게 끊긴 부분" 사진 3장)** — `Town2_Blockout.길` 차도 판 끝 24곳을 레이캐스트로 확인. 도로가 판 모서리째 직각으로 풀밭·흙·언덕에 끊기는 곳:
  - 남쪽 끝 3곳: 서쪽 길(−440,−780) · 중앙 대로(0,−780) · 동쪽 길(440,−780) → 풀밭(사진 3). 남쪽 옛 맵(CityRoadNetwork)은 z −455 부터, 높이 y 23 (Town2 는 y 0.5) → 사이 325 스터드 풀밭.
  - L1 앞길 서쪽 끝(−470,−1536, y 24.5) → 무너진 L1 고가 끊긴 끝(x −452) 바로 밑에서 흙으로 끊김(사진 2).
  - 큰길 서쪽 끝(−897,−1162) 풀밭 · 북쪽 길 서쪽 끝(−472,−1436) 언덕 둔덕(y 17) · 북쪽 길 동쪽 끝(800,−1436) 흙 · 램프 출구 동쪽(800,−1510) 흙 · L2 길 서쪽(−40,−2080)·동쪽(900,−2080) 언덕.
  - 정상(다른 길·계단·고가로 이어짐): 중앙 대로 북끝(대계단), 서쪽 길 북끝(북쪽 길), 동쪽 길 북끝(옹벽 앞 T자), 고가 접속로 양끝, L1 차도_2, 램프 입구.
  - **사진 1 = 서쪽 길 북쪽 끝 (사용자 확인)**: 차도_0 이 z −1404 에서 멈추고, 그 앞에 가로 연석 `북쪽 길 연석 (−440,−1404) 32` + 북쪽 길 남쪽 보도(z −1404..−1420, x −472..−24 한 판) + 연석(z −1420)이 길을 가로막음 → 북쪽 길 차도(z −1420..−1452)와 안 이어짐. 북쪽 길 차도는 서쪽 끝이 x −472 라 서쪽 길(x −456..−424)보다 16 더 나가 언덕에 박힘. 주변 Props: Wrecks 10 · CurbDamage8 10 · StreetFurniture 3.
    - 고칠 안(제안): **ㄱ자 굽은 길**로 이음 — 서쪽 길 차도를 −1420 까지 늘림(16), 보도 판을 x −424 부터로 자르고 가로 연석·−1420 연석 서쪽 조각 지움 → 안쪽 모퉁이(−424,−1420) 둥근 연석(반지름 약 8, 짧은 연석 토막 여러 개를 돌려 붙임, 로터리 고리처럼) · 바깥 모퉁이(−456,−1452)는 서쪽 길 서쪽 보도를 −1468 까지 늘려 북쪽 길 북쪽 보도와 잇고 둥근 연석(반지름 약 20) + 북쪽 길 차도 x −472..−456 토막은 보도로 덮음. 차선: 서쪽 길 노란 중앙선·흰 가장자리 선을 곡선으로 북쪽 길 선에 이음(RoadPaint 판 다시 깔기), 늘린 구간에 손상·폐차·연석 파손은 기존 스크립트 범위 지정으로.
    - **한 일 (2026-12-12, `scripts/town2_junction_wn.lua` 단계 1·2·3, 지운 것·원본 사본은 `ServerStorage.Town2_JunctionWN_Removed` — 속성 `WN_From`·`WN_Backup`)**:
      - 차도: 서쪽 길 차도_0 z −1404 → −1420 (크기 Z 640), 북쪽 길 차도_0 서쪽 토막 잘라 x −456 부터 (크기 X 1256). 남쪽 보도 판 x −416..−24 로 자름.
      - 새 파트는 `Town2_Blockout.길.JunctionWN` (32): 서쪽 보도 늘림 x −472..−457 z −1453..−1404, 안쪽 모퉁이 위 조각 x −423..−416 z −1412..−1404, 안쪽 1/4 원판(교차 CSG, 반지름 7), 바깥 채움(21×21 − 반지름 21 원, 빼기 CSG), 곧은 연석 2 (x −423.5 z −1412..−1404 / x −456.5 z −1432..−1404), 둥근 연석 토막 안쪽 8개(중심 −416,−1412 반지름 7.5) · 바깥 18개(중심 −436,−1432 반지름 20.5).
      - 연석: 가로 연석 (−440,−1404.5)·−1419.5 줄 서쪽 조각·−1452.5 줄 x −436 서쪽 조각 2개 지움, 남은 두 조각은 x −416 / −436 부터로 자름.
      - 차선: 판 25 지움 → 새 판 57 (`Town2_Props.RoadPaint.c_WN`, 속성 `JunctionWN`, 곡선 = Ring 판 짧은 현 ≤2.3). 선마다 가까운 연석에 맞춘 중심: 바깥 흰 선 (−436,−1432) r 18.5 · 노란 겹선 (−426,−1422) r 14.7/13.3 · 안쪽 흰 선 (−416,−1412) r 9.5. 색은 같은 선 옛 판 SA.Color.
      - 소품: CurbDamage8 0169·0030·0031 (8파트), 새 보도 밑에 깔린 길 소품 3 (포트홀 150·배수구 128·물웅덩이 Gutter), 새 차도 위에 뜬 보도 손상 11·틈 잡초 12 지움. 가로등 (−453.7,−1420.1) → 바깥 모퉁이 가운데 (−450.1,−1446.1) 길 쪽으로 돌림. 폐차 129_Hatch (보도에 걸침) → 늘린 서쪽 길 (−445.5,−1410) 각 75°.
      - 검사: 새 연석·보도와 소품 겹침 0 (남은 5개는 원래부터 보도에 묻힌 소화전·넘어진 표지판·가로등 받침·밴 바퀴), 새 차도 밑 지형 윗면 0.50 (차도 밑). 위에서 확인 캡처 OK.
      - 안 한 것: 늘린 차도(16×32)·새 보도 조각에 손상 추가 배치 안 함 (가까이 기존 포트홀·보도 손상 있음).
      - **주의**: `town2_roadpaint_place.lua`·도로/보도 손상 배치 스크립트를 전체로 다시 돌리면 이 모퉁이에 옛 차선·손상이 되살아남 → 다시 돌릴 땐 이 구역(x −476..−404, z −1470..−1400) 빼기.
  - **다시 전수 조사 (2026-12-12 두 번째, 조사만, 고치지 않음)** — 차도 판 끝 + 보도·분리대 끝 레이캐스트, 차도 양옆 4 스터드마다 연석 유무, 길 안을 가로막는 연석·보도, 높이 차.
    - **✅ (고침 2026-12-12) ㄱ자 연결이 다시 끊겼던 것 (위 "한 일" 의 오타)** — Studio 에서 북쪽 길 차도_0 을 Size X 1256 / Position X 172 (x −456..800) 로 되돌리고 스크립트 56줄 1800→800. 레이 확인: x −450·−400·−360·790 과 모퉁이 3점 = 차도, x 850·900 = 지형. 원래 기록: `town2_junction_wn.lua` 56줄 `setBox(nr, -456, 1800, …)` — 800 이어야 함. 2256 이 Roblox 최대 2048 로 잘려 **북쪽 길 차도_0 = 크기 X 2048, 위치 X 672 → x −352..1696**. 그래서 ① 모퉁이 x −456..−352 (96 스터드) 가 흙으로 비고 (서쪽 길 북끝·안쪽 원판·바깥 채움 앞이 흙), ② 동쪽으로 x 800 → 1696 까지 늘어나 동쪽 고가 밑·흙을 지나 x 940 부터 산 속에 묻힘. 위 "크기 X 1256" 기록은 틀림. **고칠 것: Size X 1256, Position X 172 (x −456..800)** + 스크립트 56줄 1800→800. 그 구간엔 Puddles·Nature 등이 놓인 적 없음(배치가 연결보다 먼저) → 소품 영향 없음.
    - 끝마다 추천 (지형 높이는 레이캐스트 잰 값):

      | # | 끝 (차도 끝 좌표, 윗면 y) | 그 앞 | 추천 | 영향 (반경 45 소품) |
      |---|---|---|---|---|
      | A | **동쪽 x 800 묶음**: 큰길 (803,−1162, 0.6) · 북쪽 길 (800,−1436, 0.6, 위 수리 후) · 램프 출구 (800,−1510, 24.6) · L1 앞길 차도_1 (800,−1536, 24.6) + 분리대·보도 끝 | x 815~870 동쪽 고가(윗판 y 40~72, 방호벽) 밑 → x 890~920 흙(L0 y 0 / L1 y 24) → **x 950 부터 산(바위)** | ①+산사태: 고가 밑을 지나 x ~930 산기슭까지 늘리고, 끝 30~40 은 무너진 흙·바위 더미가 덮음 ("산 넘어가는 길이 산사태로 묻힘"). 고가 기둥 자리 먼저 확인. 대안 ②: 고가 밑 x ~815 에서 방호벽으로 막음(쉬움) | 끝마다 폐차 1~2·보도 손상 7~33·틈 잡초 5~26·연석 파손 3~4·가로시설 1~2 — 늘린 구간에만 손상·차선 추가 |
      | B | **서쪽 큰길** (−897,−1162, 0.6) + 보도 2 | x −920 흙(y 5) → **x −950 부터 산** | ① A 와 같은 결: 산기슭까지 늘리고 산사태 흙더미가 덮음 | 폐차 3·연석 파손 7·보도 손상 29 |
      | C | **L1 앞길 서쪽** (−470,−1536, 24.6) + 보도 2·분리대 | 바로 위 무너진 L1 고가 끊긴 끝(x −452, 잔해 파트 y 26 있음) → x −485 흙 → **x −500 부터 Office 건물** | ② 무너진 L1 고가 상판·콘크리트 덩이·철근이 길을 덮어 막음. 차도를 x −485 까지 늘려 잔해 밑으로 들어가게 | 폐차 1·보도 손상 49·틈 잡초 31·웅덩이 1 |
      | D | **L2 서쪽** (−40,−2080, 104.6) + 보도 2 | x −40..−160 평평한 흙·풀(y 104), 남쪽 보도 끝 = 빌라 2동·놀이터 잔해 띠 | ② 생존자 바리케이드(폐차 2대 + 모래주머니 + 철망) — 빌라 단지 입구를 막은 자리. 대안 ①: 포장이 끝나고 흙길로 이어짐 | 폐차 2·가로시설 2·보도 손상 23 |
      | E | **L2 동쪽** (900,−2080, 104.6) + 보도 2 | 지형이 벌써 +0.7 (x 920 y 108 → 950 118 → 980 산) | ① A 와 같은 산사태 — 끝 20~30 흙이 덮음 (늘릴 필요 거의 없음) | 폐차 2·보도 손상 43·틈 잡초 29 |
      | F | **남쪽 3길** 서 (−440,−780) · 중앙 (0,−780) · 동 (440,−780), y 0.6 + 보도 6 | 풀 ~90 뒤 **z −690 부터 지형 없음(빈 공간)** ~310 → 옛 맵 끝 z −378 (y 24). 옛 맵 같은 x 에 길이 있음: x 0 교차로 (0,−360) · x 440 도로 · x −440 테라스·연석. (앞 기록 "사이 325 풀밭" 은 틀림) | **✅ 막음 (안 b, 아래 "F 남쪽 3길 — 막음 끝")** — 물었던 안: (a) 빈 공간을 지형으로 채우고 비탈(23.5 / ~400 ≈ 6%)로 세 길을 옛 맵 길에 이음 — 큰 일 (b) 맵 끝으로 막음 — 무너진 다리·꺼진 땅(싱크홀) 또는 방호벽 + 바리케이드 (c) 중앙 대로만 이음, 서·동은 막음 | 끝마다 폐차 1~2·균열 1~3·보도 손상 ~40 |
      | G | 북쪽 길 북쪽 보도 서쪽 끝 (−472,−1460) | 언덕 둔덕(y 17)에 박힘 | 작게: 끝에 낮은 옹벽 한 줄 (또는 그대로) | — |
    - **구체적 고칠 방법 (2026-12-12 사용자 "다른거 어떻게 고칠지 생각해", 주변 구조물·에셋 조사 후)** — 쓸 수 있는 에셋: `ServerStorage.Assets.City.Props.JerseyBarrier` · `City.Debris` (RubblePile_S/L, BrokenSlab, FallenColumn, FacadeChunk) · `Assets.Wrecks` 40 · Kit9 표지판(Sign_OneWay_Fallen 등). 흙더미는 메시가 아니라 **지형 `FillBall`/`FillWedge` (Ground + Rock 섞음)** 로 길 끝을 덮음 → 차도·보도·연석은 지형 속으로 몇 스터드 더 늘려 덮인 밑에서 끝나게 (판 끝 모서리가 안 보이게).
      - **A 동쪽 x 800 — 추천 바꿈: 산사태 대신 "고가 밑 통제 + 흙더미"**. 조사: 동쪽 고가(데크 x 820..860, 높이 z −1116 에서 39 → −1580 에서 68) 교각이 **x 840, z ≈ −1136·−1209·−1281·−1354·−1427·−1499·−1572** 에 있음 → 북쪽 길(z −1452..−1420)은 교각 −1427 에, 큰길 남쪽 보도는 −1136 교각에 정면으로 막힘. x 800..900 z −1500..−1468 은 옹벽24_2 (L0↔L1 높이 차). 그래서 길을 산까지 늘리면 교각을 뚫음. 방법: 차도·보도·연석을 x ~814 (데크 서쪽 끝 바로 밑)까지 12~14 늘림 → 끝에 JerseyBarrier 한 줄(몇 개는 기울거나 밀림) + 그 뒤 교각 사이로 산에서 흘러내린 흙·바위 더미(지형, x 815..900, 높이 3~8)가 방호벽 위로 넘쳐 걸침. 큰길은 이미 위에 큰길 고가 데크(x 788..828)가 있어 같은 모양으로. L1 묶음(램프 출구·L1 차도_1, y 24.6)도 x ~814 에서 같은 방호벽 + 흙더미.
      - **B 큰길 서쪽** (주변 구조물 없음, x −920 흙 → −950 산): 차도·보도·연석을 x −935 까지 38 늘림 → x −915..−960 에 지형 흙·바위 더미(높이 6~15, 산과 이어지게)로 끝 20 을 덮음. 더미 앞 가장자리에 RubblePile_S 2~3, 반쯤 묻힌 폐차 1 (Wrecks). 늘린 38 에 차선(RoadPaint 범위 지정)·균열 다시 돌림.
      - **C L1 앞길 서쪽**: 이미 끊긴 L1 고가 끝(x −452..−445, y 61~68, 철근 16)과 땅 위 잔해 12(x −470..−445, y 24~27, 낮음)가 있음. 교각 하나가 분리대 위(x −440, z −1536)에 섬. 방법: 차도·보도를 x −485 까지 15 늘림 → BrokenSlab(무너진 상판 조각) 1~2 장을 끊긴 데크 끝에서 땅으로 비스듬히 걸쳐 길 전체 폭(z −1560..−1512)을 막고, 그 밑과 앞에 RubblePile_L/S·FallenColumn 으로 쌓음. 뒤(x −500 부터 Office)는 안 보이게 잔해가 가림.
      - **D L2 서쪽** (x −40..−160 평평, 구조물 없음): 길 끝 x −40 바로 앞에 생존자 바리케이드 — 폐차 2 대 비스듬히 + JerseyBarrier 2 + 모래주머니(없음 → 새로 만들거나 Kit 에서 찾기) + 철망. 차도는 그대로, 끝 모서리 앞 2~4 스터드만 흙으로 덮음. 생존자 흔적 단계(⑦ 남은 일)와 같이 하면 좋음.
      - **E L2 동쪽**: 지형이 x 900 에서 +0.7 로 이미 덮기 시작 → 차도·보도를 x ~915 까지 늘리고 x 895..940 에 지형 흙더미(산과 이어짐)로 덮음. A 와 같은 결이지만 방호벽 없이 흙만.
      - **F 남쪽 3길 — 막음 끝 (2026-12-12, 사용자 결정 안 b "잇지 말고 막기", `scripts/town2_south_block.lua`)**. place 저장(사용자) 대기.
        - 새 것: `Workspace.Town2_SouthBlock` (30) — 방호벽 11 (z ≈ −792 차도 가로줄: 서 3·중앙 4+밀린 1·동 3, 길마다 하나 밀리고(18~30° 틀어 3~5 뒤) 하나 기욺(10~16°)) · 잔해 12 (길마다 흙더미 위 RubblePile_S·BrokenSlab, 맵 끝 둔덕 앞 RubblePile_L·BrokenSlab, 지형 표면에 얹음) · 표지 6 (서쪽 보도 Sign_Stop z −790, 차도에 Sign_OneWay_Fallen) · **보이지 않는 벽 `SouthEdgeWall_W`·`_E`** (파트 최대 2048 이라 둘: x −1235..5 / −5..1235, z −701, y −10..250, CanQuery 끔. 벽 자리에 다른 파트 0).
        - 지형: 길 끝 흙더미 (Ground FillBall 5 간격, 중심 z −779·−771, 보도 포함 폭 ±4, 작은 Rock 섞음) → 차도·보도 끝 모서리 덮임, 흙 윗면 y 7.2~8.2. 맵 끝 무너진 둔덕 x −1220..1220: Ground/Rock FillBall 9 간격 (z −706 반지름 6~11 + z −698 바위 5~8 + 앞으로 흘러내린 흙 z −717) + 밑 바위 절벽 FillBlock (z −703 두께 14, y −46..−2).
        - 치운 것: 흙더미 자리(길 x 범위 ±3, z −788..−700) 소품 18 + 흙더미 가장자리에 묻힌 2 (풀 RG_Patch_A·틈 잡초 0675) → `ServerStorage.Town2_SouthBlock_Removed` (속성 `SB_From`). 지형 원본 = 같은 폴더 `TerrainBefore` (TerrainRegion, 셀 (−306,−12,−198)..(305,5,−172)) — 되돌리기: `Terrain:PasteRegion(tr, Vector3int16.new(-306,-12,-198), true)`. 둔덕 공 몇 개가 x ±1224..1233 로 조금 나가 그 띠는 되돌리기에서 빠짐.
        - 검사: 방호벽·표지 ↔ 기존 소품·서로 겹침 0 (W·E 밀린 방호벽은 이웃과 겹쳐 지움, 중앙 2번·넘어진 표지 옮김), 잔해 ↔ 기존 소품 0 (잔해끼리는 일부러 겹쳐 쌓음). 확인 캡처 1장 (중앙 대로 북쪽 눈높이) — 흙더미·둔덕 보임.
        - 안 한 것: 옛 맵(z −378)이 빈 공간 너머로 떠 보임 — 둔덕(높이 4~13)이 아래만 가림. 거슬리면 둔덕을 높이거나 옛 맵 쪽에도 가장자리 처리. 맵 동·서 끝(x ±1220 너머)은 이 작업 범위 밖.
      - **G**: 북쪽 길 북쪽 보도 서쪽 끝에 낮은 옹벽(높이 ~1.5, 길이 15) 한 줄.
      - **A·B·C·E·G — 고침 끝 (2026-12-16, `scripts/town2_road_ends.lua` `_G.RE_STAGE` 1 만들기 / 2 겹침 검사)**. place 저장(사용자) 대기.
        - 길 파트 늘림 29 (현재 경계 기준, 분리대는 그대로, 원래 값 속성 `RE_Size`·`RE_CF`): A0 (큰길·북쪽 길 y 0.5) 10 · A1 (램프 출구·L1 앞길 y 24.5) 4 → x 816 / B → x −912 (지형이 −910 에서 이미 y 3.3 이라 문서의 38 대신 15) / C → x −482 / E → x 908 (지형 +1.3, 문서보다 짧게). 늘린 구간은 흙·잔해 밑이라 차선·손상 다시 안 돌림.
        - 새 것 `Workspace.Town2_RoadEnds` (26): **A** 방호벽 12 (x 806 줄, 큰길 5·북쪽 3·L1+램프 4, 띠마다 하나 밀림 18~28°·하나 흙 쪽으로 10~15° 기욺) + 지형 흙더미 (x 809 부터 솟아 ~820 꼭대기 y +6.5, x ~848 까지, Rock 섞음). 교각은 그 자리에 없음(레이·겹침으로 확인). **B** 흙·바위 더미 (x −901..−933, 산으로 이어짐) + RubblePile_S 2 + 반쯤 묻힌 폐차 `Wreck_B_Buried` (Wreck_Sedan_Rust, 1.6 묻힘). **C** RubblePile_L 2 + FallenColumn 1 + BrokenSlab 3 (동쪽=고가 쪽이 높게 22~36° 기욺, 길 폭 z −1560..−1504 전체) + 뒤 흙 x −487 (Office x −495 앞까지). 문서의 "끊긴 데크에서 땅까지 걸친 판"은 높이 차 37 이라 안 맞아 이렇게 바꿈. **E** 흙더미 x 899..918. **G** 언덕이 보도보다 12~24 높아 문서의 1.5 옹벽 대신 계단식 옹벽 `옹벽_G` 5칸 (x −475..−472, z −1470..−1404, 높이 25·17·14·10·6, 옹벽24_2 재질·색).
        - 끝 덮임 확인 (새 끝에서 레이): A 흙 y 6.6~7.3 / 30.6~31.0, B 8.3~8.8, C 잔해·흙 25.7~28.9, E 109.7~111.3 → 판 끝 모서리 안 보임.
        - 치운 소품 36 (흙더미·잔해 자리 피벗) → `ServerStorage.Town2_RoadEnds_Removed` (속성 `RE_From`). 지형 원본 같은 폴더 `TB_A`·`TB_B`·`TB_C`·`TB_E` (속성 `Corner` = 셀 좌표 → `Terrain:PasteRegion(tr, Vector3int16.new(Corner), true)`).
        - 검사: 새 것 ↔ Town2_Props·Blockout(밑 차도·보도·연석·분리대 빼고)·Buildings 실제 파트 겹침 **0**, 방호벽끼리 0. (돌린 직후 1 = Rubble_C3 ↔ 기존 L1 고가 잔해 → 지움.) 화면 캡처는 안 함 — 사용자 눈으로 확인.
      - 순서 제안 (끝 묶음마다 새 세션): ㄱ자 오타 → A → B·E (흙더미 같은 방법) → C → D (생존자 흔적과 같이) → F (결정 후). 매번 늘린 구간만 RoadPaint·손상 배치 범위 지정.
    - 덜 급한 것: 큰길 북쪽은 차도 끝(z −1134)과 연석 사이 2 스터드 흙 띠가 거의 전 길이(x −897..803)로 이어짐 (알던 것) — 원하면 차도 북쪽 가장자리 2 늘림. 차도 옆 연석 빈칸 92 중 88 은 CurbDamage8 파손 자리(정상), 4 칸만 그냥 빔. 높이 어긋난 끝 없음(±0.2 안, L2 동 +0.7 만).
    - 정상 (고칠 것 없음): 중앙 대로 북끝 대계단 · 동쪽 길 북끝 옹벽 T · 고가 접속로 북끝 방호벽 막음 / 남끝 L2 T자 · L1 차도_2 · 램프 입구 · 로터리(연석 고리는 가운데라 길 안 연석으로 잡히는 게 정상).
    - 늘리거나 막으면 RoadPaint·손상·폐차 배치 스크립트는 늘린 구간만 범위 지정으로 다시 돌림 (전체로 돌리면 ㄱ자 모퉁이 옛 차선 되살아남, 위 주의).
  - **⑦-6c 고인 물웅덩이 Kit11 — 끝 (2026-12-12, 사용자 모양 "좋음, 업로드" → 시험 9개 "좋음, 전체 배치")**
    - Blender `scripts/puddle_build.py` (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/puddle_build.py -- all`, 스크래치에서). 납작 격자 메시(간격 0.3) + 꼭짓점 M.r = 부호 거리장 d (0.5 + d/4). 물(d>0) 불투명·거칠기 0.03·흙탕 어두운 회갈 / 물가 마른 흙 띠(알파 0.4) / 젖은 띠 RIM 0.9 (어두운 색 알파 0.12~0.42 → 0, 아스팔트·보도 어디든 어둡게만). 첫 판은 물이 아스팔트보다 밝고 테두리가 그린 선처럼 보여 물 색 ×0.6, 띠 넓힘.
    - 8종: PD_Small_A/B, PD_Mid_A/B(섬), PD_Large_A(섬 3), PD_Gutter_A(12.6×2.4)/B(16.6×2.7, 곧은 변 = 연석), PD_Rut_A(바퀴 자국 두 줄). 삼각형 400~1400, 아틀라스 2048 (88 px/스터드). 결과 `exports/puddle/` (FBX·png·prev_top/eye).
    - 업로드 (그룹, `upload_images.py Puddle` · `upload_models.py`): 모델 Puddle_Kit11 **123400600240010**, Color(RGBA) **115647557685650** · Normal 109106665423712 · Roughness 90816191697624 (metal 없음). Studio **`ServerStorage.Assets.Kit11`** (MeshPart 8, SA AlphaMode Transparency, 충돌·쿼리·터치·그림자 끔). Roblox 메시는 상자 가운데로 다시 잡힘, 두께 0.001. **도랑의 곧은 변 = 지역 +Z** (EditableMesh 꼭짓점으로 확인).
    - 높이: 차도 윗면 **+0.016** (잰 값: 차선 페인트 윗면 +0.0105, Kit4 균열 +0.0055 → 그 위).
    - 배치 `scripts/town2_puddle_place.lua` (Luau 에셋 PD11_Place **111740282833076**, `upload_luau.py` 로 갱신 → Studio `InsertService:LoadAsset` + loadstring). 도랑 = 보도 띠 차도 쪽 연석 면(레이캐스트), 배수구 14 안이면 확률 0.9, 후보마다 연석 따라 4번 시도; 차도 = 차도 파트 안 무작위, 길 방향 ±12°(바퀴 자국 ±4°). 9점 같은 높이 차도·횡단보도·RoadDamage/2·Wrecks·Debris AABB·Nature10 풀·서로 거리·몸통 상자 GetPartsInPart 로 버림. 몫 MAX_GUT 75 / MAX 110, 후보 섞음.
    - **전체: 110개 (도랑 75, 차도 35)** — Gutter_A 28·B 27·Mid_A 16·Mid_B 7·Small_A 9·Small_B 18·Large_A 3·Rut_A 2. 높이 어긋남 0. place 저장은 사용자. 되돌리기 `_G.PD11 = { UNDO = true }`.
    - 흠: Studio 뷰포트 캡처가 빈 화면이라(창이 뒤) 화면 확인은 사용자 눈으로만 함. 보도 위 웅덩이는 안 놓음.
  - ~~⑦-6d 쓰러진 나무·가지~~ — 2026-12-12 사용자 "건너뛰기".
- **⑦-8 고가도로 위에도 ⑦ 깔기 (2026-12-12 조사 끝 + 아스팔트 포장 끝 — place 저장(사용자) 대기. 다음(새 세션): 고가용 배치 스크립트 시험)** — 사용자 "도로에 균열·이것저것 넣었는데 고가도로는 적용이 안 됐어, 모든 도로에 적용해줘".
  - 고가 데크 = `Town2_Blockout.고가도로` 의 `동쪽 고가 데크`×19 · `큰길 고가 데크`×9 · `L1 고가 데크`×17 폴더 (각각 윗판·방호벽 1~2·방호벽 밑·분리대·분리대 밑·신축이음·거더·거더 옆) + `갈림목 곡선 판` Union×4 (윗면 40.5). 윗판 49개, 폭 = 지역 X 40, 두께 1.5. 동쪽 고가는 회전 0(길이 = z), 큰길·L1 은 Y 90°. 기운 윗판 = 동쪽 고가 z −1204..−1472 (5.6°) · −1580..−1960 (5.4°), 나머지 평평 (40.55 / 68.55). 내려앉은·떨어진 칸(L1 2, 동쪽 1, 큰길 1)은 잔해라 뺌.
  - **이미 있는 것**: 차선 RoadPaint **1216장** (L1 516·동쪽 438·큰길 262, 기운 데크 262 포함, 각도 어긋남 0, 높이 윗판 +0.010) → **`town2_roadpaint_place.lua` 다시 돌리지 말 것** (고가 원래 페인트는 이미 `ServerStorage.Town2_PaintReplaced` 로 옮겨졌고, 전체로 돌리면 ㄱ자 모퉁이가 되살아남). 폐차 5대 (L1 3·동쪽 2).
  - **없는 것 (0)**: RoadDamage(포트홀·맨홀)·RoadDamage2(자갈·파편)·RoadDamage4(거북등)·Nature10(틈 풀)·Puddles11(물웅덩이)·Debris.
  - 원인: 손상 스크립트 `roadTop()` 이 `길` 폴더만 레이캐스트하고 **Material == Asphalt** 만 받음 → 데크 윗판은 **Concrete, 색 (150,147,140)** 이라 전부 빠짐. 게다가 키트 텍스처는 아스팔트(#3E3E40, Kit1 `COLOR_GAIN`, Kit4 (60,60,62))에 맞춰 구워져 밝은 콘크리트 위에선 가장자리가 검은 얼룩으로 보일 것.
  - 땅 위 길 중 덜 된 곳 (같이 할 것): `길/고가 접속로 차도_0` (840,104.6,−2028, Asphalt 38×136) = 페인트 43·RD1 1·RD2 1·물 4·폐차 2 있음, **RD4·Nature10 0**. `오르내림/동쪽 도로 램프 L0→L1` WedgePart (Concrete, 616,12.5,−1484, 32×24×288, 기욺) + `길/램프 입구 차도`·`램프 출구 차도` = **페인트까지 전부 0**.
  - **사용자에게 물을 것 (갈림)**: A 데크 윗판·곡선 판·램프 면을 땅 도로와 같은 **Asphalt #3E3E40 으로 다시 포장** → 기존 키트 그대로 (추천: 실제 고가도 아스팔트 포장, 땅 길과 결이 같음. 흠: 윗판 옆면 1.5 도 아스팔트 색) / B 콘크리트 그대로 두고 **콘크리트 색 키트를 새로 굽기** (Kit4 는 `road_damage_scan_build.py` 색만 바꿔 20초 + 업로드, Kit1·11 은 Blender 다시).
  - **결정·한 일 (2026-12-12, 사용자 "아스팔트로 포장")**: 데크 윗판 45 + `갈림목 곡선 판` 4 = 49개를 땅 차도(`큰길 동서 차도_0`)와 같은 **Asphalt, 색 (62,62,64)** 로 바꿈 (원래 값은 속성 `OrigMaterial`·`OrigColor`, 되돌리기 = 그 속성으로). 내려앉은·떨어진 칸 윗판은 콘크리트 그대로. 동쪽 램프 WedgePart 는 옆면(높이 24)까지 검어지므로 재질은 두고, 경사면 위에 **`오르내림/동쪽 램프 포장`** 판 (차도_0 복제, Asphalt, 289×0.1×32, x 472..760 z −1500..−1468, 기울기 0.0833) 을 덧댐 → 9점 레이 모두 판에 맞고 경사면 +0.100. 이제 데크·램프 모두 `Material == Asphalt` 라 레이로 찾을 수 있음 (단 손상 스크립트의 레이는 `길` 폴더만 포함 → 고가용 스크립트는 `고가도로`·`오르내림/동쪽 램프 포장` 을 포함시킬 것). 램프 판은 페인트도 없음 → 고가용 스크립트에서 차선(가운데 노란 선·가장자리 흰 선)도 넣을 것.
  - **고가용 배치 스크립트 규칙 (새로 `scripts/town2_overpass_place.lua`)**: 땅 스크립트 안 고침·안 돌림. 출력은 따로 `Town2_Props.Overpass7/<키트>` (땅 스크립트는 시작할 때 자기 폴더를 통째로 지우므로 섞지 말 것). 자리 = 윗판 지역 좌표 `top.CFrame * CFrame.new(lx, Size.Y/2 + 0.004, lz) * CFrame.Angles(0, θ, 0)` (페인트 +0.010 보다 밑). 조각 모서리(Kit4 는 FOOT 칸마다)가 모두 **같은 윗판** 위·같은 지역 높이여야 함 (기울기 바뀌는 이음매에 뜨거나 묻힘 방지). 분리대·분리대 밑·방호벽 밑·폐차 겹침 금지, 신축이음 바로 옆엔 일부러 손상 몇 개. 곡선 판 Union 은 레이캐스트로만. 넣을 것 = 포트홀·맨홀 일부(Kit1)·자갈·파편(Kit2)·거북등(Kit4)·방호벽 밑 틈 풀(Nature10)·물웅덩이(Kit11, 낮은 쪽·방호벽 밑). 안 넣을 것 = 보도·연석·시설물·배수구. 순서: 시험(L1 데크 x 160..480 한 구간) → 사용자 확인 → 전체.
  - **시험 결과 (2026-12-12)**: 3구간 = L1 데크 x 160..480 · 동쪽 기운 데크 z −1440..−1360 · 동쪽 램프 x 560..680. 차선 40(램프)·포트홀 17·맨홀 3·자갈 9·파편 3·거북등 40·풀 125·웅덩이 16, 겹침 0, 높이 어긋남 0, 화면 확인함. 사용자 확인 대기.
  - **전체 배치 끝 (2026-12-12, 사용자 "전체배치하는데 차들도 다른 도로처럼 놔줘")** — 순서: ① `scripts/town2_overpass_fix_endcap.lua` (한 번만, 이미 함) ② 폐차 `scripts/town2_overpass_wrecks.lua` (에셋 137726795333178) ③ 손상·풀·물 `scripts/town2_overpass_place.lua` (에셋 112459295898392). 폐차를 다시 놓으면 ③도 다시 돌릴 것.
    - 폐차 72대 `Town2_Props.WrecksOverpass` (동쪽 고가 22·큰길 13·L1 29·램프 8, 땅과 같은 35 스터드에 1대, 평균 13.6° 틀어짐) + 원래 5대. 겹침 0, 어느 단면이든 틈 3.5 이상. 길찾기(반지름 1.5): L1·큰길·동쪽·램프·도로→램프→L1 앞길 모두 통과. 땅 스크립트(`Wrecks`)와 폴더가 달라 서로 안 지움.
    - 손상: 포트홀 62·맨홀 8·자갈 21·파편 6·거북등 170·풀 577·웅덩이 63·램프 차선 96, 51면 전부, 겹침 0.
    - **동쪽 고가 끝 칸(윗판 z −1920) 고침**: `방호벽 밑` 쐐기 2개의 폭이 0.8 대신 76.36 이라 도로 80 을 하얗게 덮고 있었음 (원래 값 속성 `OrigSize`·`OrigCFrame`) → 옆 칸 치수로, 빠진 차선 36장은 z −1768 칸에서 복사 (속성 `EndCap`).
    - **전체 실행** (에셋 112459295898392 = 저장소 스크립트와 같음): `_G.OP7=nil; local m=game:GetService("InsertService"):LoadAsset(112459295898392); return loadstring(m:FindFirstChildWhichIsA("StringValue",true).Value)()`. 되돌리기 `_G.OP7={UNDO=true}` 후 같은 줄. 전체 뒤 곡선 판 4곳·접속로·램프 꼭대기(x 720..760)를 화면으로 볼 것.
    - 고친 것: `동쪽 램프 포장` CFrame 이 **거울상(왼손 좌표)** 이라 면이 안팎으로 뒤집혀 새까맣고 밑 쐐기(분홍)가 비쳤음 → 바른 회전 + 두께 0.6(윗면 그대로), 쐐기 0.3 내림 (맵 전체 4.2만 파트 검사, 거울상은 이것뿐). `CFrame.fromMatrix` 에 축 3개를 줄 때 X×Y=Z 인지 확인할 것.
    - 램프 위가 전부 "막힘" → `GetPartBoundsInBox` 가 쐐기를 네모 상자로 봄 → 쐐기를 겹침에서 뺌. 램프 북쪽은 절벽 지형이 2 들어와 있어 차선을 남쪽으로 1 옮김 (흰 선 z −1496.5·−1469.5, 노란 선 −1483).
  - **업로드 키 (2026-12-12)**: `ROBLOX_API_KEY` 가 "Invalid API Key" 로 거절됨 (사용자가 새로 넣어야 함). 그동안은 `python scripts/upload_luau.py <이름> <lua> --file` → MCP `open_cloud_invoke` 로 `/assets/v1/assets` 에 올림 (files contentType `model/x-rbxm`, 갱신은 PATCH `/assets/v1/assets/<ID>?updateMask=displayName`).
  - **다음 (새 세션): ⑦ 건물 주변 흔적** (0-19 ⑦ 기획 "더 넣을 것" 남은 순서: 건물 주변 흔적 → 생존자 흔적 → 구조물 붕괴 → 분위기(누런 먼지 낮)). 시작할 때 무엇을 넣을지(예: 깨진 유리·떨어진 벽돌·문 앞 쓰레기·벽 얼룩) 사용자에게 먼저 묻기.
- **(옛 계획) ⑦-2c 실사 스캔 균열**: 무료 CC0 실사 스캔(ambientCG "Asphalt…"·"Road…" 균열 많은 것, Poly Haven asphalt 류)에서 **균열 부분만 오려** 알파 데칼로. 그린 선이 아니라 사진이라 AI 티가 안 남. 순서: ① 받을 자료 고르고 다운로드 확인(사용자에게 파일 이름·크기 묻기) ② Blender 또는 Python 으로 균열 마스크(어두운 홈 + 노멀) 뽑아 아틀라스 굽기, 색은 Town2 아스팔트(COLOR_GAIN 1.25 기준)에 맞춤 ③ 얇은 판 메시(⑦-2 금처럼 길 +0.004)로 업로드(그룹 597081155) ④ 큰길 시험 → 사용자 확인 → 전체. 배치는 `town2_roaddmg3_place.lua` 의 칸(FOOT) 겹침 검사 방식을 그대로 쓸 것.
  - (옛) 다음: 사용자 확인 → 전체 (`_G.RD3 = nil`) → ⑦-2 금 일부를 Kit3 로 바꿀지 사용자에게 묻기 → 인수인계·커밋 → place 저장(사용자).
  - **다음 (새 세션)**: 사용자가 전체 268개를 보고 확인 → place 저장(사용자). 그다음 ⑦-3 인도 손상(블록 균열·들림·경계석 파손·틈 잡초) → 시설물 → 분위기 (0-19 ⑦ 기획 순서). 금 모양 규칙(AI 티 금지)은 인도 금에도 그대로.
- **고가 교각 받침을 분리대 안으로 (2026-12-12 끝, place 저장(사용자) 대기)**: 큰길 7 + L1 16 의 둥근 `기둥 밑`(지름 7.4)이 차도를 양쪽 0.7 덮던 것 → 길 방향 여덟모 보호 받침(폭 5.6, 길이 9, 분리대 위 0.7, 윗 모서리 경사; 분리대 끝 옆 큰길 x 240·392·488 과 폐차 바퀴 옆 큰길 760·L1 −376·360 은 길이 7.4). 23/23 분리대 안, 소품·차도 겹침 0 (폐차 011 만 z+0.1 옮김). 스크립트 `scripts/town2_pier_footing.lua`, 원래 파트 `ServerStorage.Town2_PierFootingReplaced`. 빌더 `pierFooting` + `town2_blockout.py` P 줄 뒤 값 2개(분리대 윗면 y, 길이 절반)도 같은 모양 (함수만 시험, 전체 빌드는 안 돌림). 동쪽 고가 교각 14 는 그대로. 분리대에 바퀴가 묻혀 있던 폐차 2대도 차도로 뺌 (사용자 결정): 228 은 z−2 → (759.4, 0.6, −1173.6), 045 는 (−4, −5.25) 옮기고 44° 돌림 → (342.0, 24.6, −1545.4). 분리대·교각·소품 겹침 0, 045 바퀴는 차선 페인트 위. 원래 자리는 모델 속성 `MovedFrom`.
- **⑦-9 건물 주변 흔적 (2026-12-13 시작)** — 사용자 고름: **떨어진 벽돌·벽 조각** 하나만 (깨진 유리·벽 얼룩·벽 밑 흙은 안 고름 → 다시 권하지 말 것. 쓰레기·낙엽은 전에 치우라 함).
  - 조사로 알게 된 것: **⑥ 때 놓았다던 `Debris_RubblePile` 잔해 188개는 처음부터 빈 모델** (원본 `Workspace.CityHall` 의 것이 자식 0, `town2_props.lua` bottomY 가 1e9 라 y −1e9 에 놓임). `Town2_Buildings` 안에도 빈 것 20. 그래서 건물 앞이 비어 보였음. 빈 모델은 안 지움 (해 없음, 지울지는 사용자에게).
  - **키트 Kit12** `scripts/wall_rubble_build.py` (`blender -b --factory-startup --python ... -- build export bake prev`, 스크래치에서 약 9분 → 꼭 백그라운드로, CPU 굽기). 부품 45개(벽돌·부러진 벽돌·줄눈 붙은 벽 덩이·미장 조각·콘크리트 토막·부스러기)만 텍스처를 굽고, 더미는 **강체 시뮬레이션으로 벽에서 떨어뜨려** 쌓음. 벽돌 1.36×0.46×0.64 = 맵 벽 무늬에서 잰 크기. 더미 9종: WR_Heap_L/M/S·WR_Slab·WR_Scat_A/B (색 Red·White), WR_Plas_L/M/S (크림 미장 + 빨간 벽돌). 삼각형 410~2460. 더미마다 `_Dust` (바닥 가루, 알파) 따로.
    - 지킨 것: 미장에 다각형 금 안 넣음(AI 티), 세로로 곧게 선 벽돌 뺌.
  - 업로드 (그룹): 모델 **85979824630420**, 텍스처 6장 = texture_ids.json "WallRubble" (처음 올린 6장은 Studio 가 첫 로드 실패를 캐시해 하얗게 보여 버림 → 같은 PNG 를 새로 올려 70초 기다린 뒤 붙이니 정상). Studio `ServerStorage.Assets.Kit12` (24개, `scripts/town2_wallrubble_setup.lua`, 에셋 104023157465805).
  - **축 주의**: 이 FBX 는 벽 쪽이 메시 지역 **−Z** 로 들어옴 (Kit8 식과 180° 다름, EditableMesh 로 확인) → 배치 스크립트가 180° 돌림.
  - **배치** `scripts/town2_wallrubble_place.lua` (에셋 **138461587144378**): 건물 변(SITES)을 걸으며 벽으로 레이 → 폭만큼 벽이 이어진 자리만(문·창 제외), 바로 위 2층 벽 텍스처로 색 결정, 무너진 구간 10~34 / 멀쩡한 구간 5~18 번갈아, 바깥에 굴러간 조각 0~2. 크기 1.05~1.3배. 충돌·쿼리 끔(전부 무릎 높이 아래~허리, 길 안 막음). 실행: `_G.WR12=nil; local m=game:GetService("InsertService"):LoadAsset(138461587144378); return loadstring(m:FindFirstChildWhichIsA("StringValue",true).Value)()`, 되돌리기 `_G.WR12={UNDO=true}`.
  - **시험 결과**: 35더미 (상가 4채 앞·동·서 21, 카페 앞·서 14). 겹침: 건물 벽·소품·도로 0, 더미끼리 0. 벽을 타고 내려온 덩굴 잎·이끼와는 닿음(잎이 더미 위로 늘어짐, 일부러 둠). 화면 확인함.
  - **전체 배치 (2026-12-13, 시험은 사용자 "좋음")**: 벽돌 벽인 5채만 더함 — BK 52(기단 위 포함)·PS 25·CC 28(테라스 포함)·시청 66(기단 위 포함)·소방서 7 = 178더미. 시험 35더미는 위치·크기 그대로(비교해 변화 0). 겹침: 건물·소품 0, 더미끼리 0, 밑면 −0.16..−0.03(바닥에 살짝 묻힘), 충돌·쿼리·터치 끔. 화면으로 5채 색·방향 확인.
    - 스크립트 바뀐 점: 이미 놓인 건물은 건너뜀(파트 속성 `Site`), 난수는 건물마다 따로. 한 건물만 다시 = `_G.WR12={REDO="시청 CityHall"}` (이름 목록도 됨). `ALL` 옵션은 없앰(nil 이 전체). **시험 2곳(상가 4채·카페)은 REDO 하지 말 것** — 확인받은 자리가 바뀔 수 있음. 벽은 `walls` 에 적은 메시로만 잼(문·셔터·기둥 제외 → 열린 자리가 구멍으로 잡힘). 벽돌 텍스처가 아니면 안 놓음.
    - 회색 벽돌(BK·CC·시청)은 White 더미에 SA 색 0.82 배 (`tint`). 소방서는 메시 충돌이 전부 Box 라 정밀 사본을 잠깐 만들어 재고 지움(`proxy`); 원래 있던 `FS_rubble` 은 피함.
    - **지형 잔디**(Terrain Decoration, 파트 아님)가 두께 0.25 바닥판(잔해 띠) 위로 자람 → 지형이 Grass 인 자리는 건너뜀. Studio 캡처는 카메라를 옮긴 직후엔 잔디가 안 그려지니 8초쯤 기다렸다 찍을 것.
  - **안 놓은 건물 (사용자 결정 대기)**: 벽돌이 아니라 벽돌 더미가 안 어울림 — 콘크리트 BT·백화점·사무실·PG, 미장·패널 HT(청록 미장)·병원·마트·ShopStrip·차고지, 돌 성당. 방법: 콘크리트 토막·미장 조각 더미를 Kit12 부품(콘크리트 토막·부스러기 이미 있음)으로 새로 만들기 / 그대로 두기. 마트 바깥벽과 ShopStrip 일부는 카페와 같은 `Town_Plaster` 라 지금 있는 미장 더미(WR_Plas)를 색만 맞춰 쓸 수도 있음(시험 안 함).
  - **다음**: ⑦ 남은 것: 생존자 흔적(⑦-10) → 구조물 붕괴 → 분위기.
- **⑦-10 생존자 흔적 (2026-12-13 고름, 아직 안 만듦)** — 사용자 고름 **4개 전부**: ⑦-10a 바리케이드(모래주머니·드럼통·철조망) → ⑦-10b 판자로 막은 창·문 → ⑦-10c 꺼진 모닥불·야영 자리 → ⑦-10d 버려진 물건(가방·쇼핑카트·유모차). 경고 낙서는 이번에 안 물음(넣을지 나중에 한 번만 물어도 됨).
  - 진행: **키트 하나씩 새 세션** (Kit12 처럼 `scripts/<이름>_build.py` Blender 백그라운드 → 사용자 모양 확인 → 그룹 업로드 → `ServerStorage.Assets.Kit13..` → 시험 배치 → 전체).
  - **⑦-10a 바리케이드 Kit13 · ⑦-10b 판자 창·문 Kit14 — 끝 (2026-12-13, 사용자 "좋음, 확정")**: `Town2_Props.Barricade13` 14개(D 자리) · `Boarded14` 9개(ShopStrip, 문·창 5곳 투명 Col 로 진짜 막음). 스크립트 `barricade_build.py`·`boarded_build.py`, Studio `town2_barricade_setup/place.lua`·`town2_boarded_setup/place.lua`. 자세한 기록(크기·좌표·방향 함정·SurfaceAppearance 하얗게 보이면 Clone 해 다시 붙이기)은 `Town_기록.md` "⑦-10a·b Kit13·14".
  - **⑦-10c 모닥불·야영 결정 (2026-12-13, 사용자)**: Kit14 를 다른 건물로 넓히는 것은 **지금은 그대로** (생존자 흔적 4종 끝난 뒤 다시 정함).
    - 기존 부품 조사: 운하 창고 `ServerStorage.Assets.CanalWarehouse.Survivor_Camp`(재질별로 합친 메시 `Camp_Fire/Tent/Bed/Pot..`, 색만, 15×11×40), 구호 캠프 `Town2_Buildings["구호 캠프 Camp"]`(x 299 z −1038, `ReliefTent` 16×7×10·`SandbagWall`·`SupplyCrates`), `PlazaDressing.Camp`(ReliefTent 7), `BunkerPropKit.Prop_BarrelStove`(2.4×3.4 민무늬), 추모 쉼터 `Memorial_ash`(Slate 판 2.7)·`Memorial_tarp`. 전부 단순 → **새로 만듦 (Kit15)**.
    - 구성: **4가지 전부** — ① 꺼진 모닥불 (돌·벽돌 둘레, 타다 남은 장작·숯·재, 그을린 땅) ② 드럼통 난로·조리 (불 피운 드럼통 + 석쇠·찌그러진 냄비·빈 깡통) ③ 잠자리 (찢어진 매트리스·담요·침낭, 박스 깔개, 기울인 방수포 지붕) ④ 앉을 것·짐 (통나무·나무 상자·플라스틱 의자, 버린 배낭·물통·땔감 더미).
    - 낡은 정도: **며칠 전 떠남** — 재는 아직 검고 냄비·담요 그대로, 급히 떠난 느낌, 불은 꺼짐 (불빛·연기 없음).
    - 시험 자리: **바리케이드 D 뒤** — Kit13 줄(x −42..−53, z −2106..−2052) 서쪽 평지 흙(지형 Ground, y 104.5, x −56..−104 · z −2110..−2060 평평, z −2050 쪽에 `빌라` 건물). 바리케이드 지키던 사람들의 불자리.
    - Kit15 설계 원문은 `Town_기록.md` 끝 "⑦-10c Kit15 설계".
  - **Kit15 Blender (2026-12-16, 끝)** — `scripts/campfire_build.py` (`cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/campfire_build.py -- build export` 약 1분 → `-- bake prev` 는 CPU 로 오래, 꼭 백그라운드). 결과 `exports/campfire/` (git 안 올림): `Campfire_Kit15.fbx`, `kit15_mesh.json`, 아틀라스 `K15_{Fire,Soft,Metal}_{Color,Normal,Roughness}.png` (2048) + `K15_Metal_Metalness.png` + 그을음 판 `K15_Soot_{Color(RGBA),Normal}.png` (1024), `prev_*.png`, 회색 모형 `clay_*.png`.
    - 설계에서 바뀐 것: **모듈을 아틀라스별로 나눔** → 내보내는 물체 이름 `<모듈>_Fire` / `_Soft` / `_Metal` / `_Soot` (같은 모듈은 원점 같음, json `mod`·`atlas` 필드). 냄비는 부품 하나(`L_pot`)를 화덕·드럼 둘 다 씀. `CF_FireBrick` 은 석쇠가 장작에 안 닿게 벽돌 3단(높이 0.73). 깡통은 `CK_Cans` 하나에 5개 + 숟가락.
    - 모듈 (삼각형, 범위 x·y·z — Blender 좌표, 앞 = −y): `CF_FireStone` 돌 9 둘레 + 재 + 숯 장작 5 + 숯 덩이 (Fire 2918, 4.0×4.6×0.84, 그을음 판 5.4) · `CF_FireBrick` 벽돌 3단 U자(앞 −y 열림) + 재·장작 + 석쇠·냄비 (Fire 3946 + Metal 1374, 2.6×2.9×1.49, 그을음 판 3.9) · `CK_StoveTop` 석쇠 + 냄비 (Metal 1374, z 3.49..4.27 — **원점 = DR_Burnt 원점, 같은 CFrame 으로 놓음**, 드럼 테 꼭대기 3.523, 석쇠 바닥 3.492 = 드럼 안으로 처짐, 겹침 0) · `CK_Cans` (Metal 3152, 2.6×1.3) · `SL_Mattress` 매트리스 + 담요 (Soft 3096, 4.9×6.8×0.79) · `SL_Bedroll` 박스 2 + 침낭(발쪽 반 덮개) (Soft 2888, 3.3×7.2×0.87) · `SL_Tarp` 기둥 2·말뚝 2·벽돌 3 (Fire 936) + 방수포·밧줄 (Soft 4364), 10.1×6.9×4.15, 능선 y 0 높이 3.95, 열린 쪽 −y, 기둥·말뚝은 땅 속 0.25~0.4 · `ST_Log` (Fire 584, 4.7×1.4×1.32) · `ST_Crate` (Fire 1968, 2.0×1.4×1.41) · `ST_Chair` (Metal 1304, 앉는 높이 1.6·전체 2.91, 앞 −y) · `ST_ChairFallen` (뒤로 넘어짐, Metal 1304) · `ST_Pack` 배낭 + 눕힌 물통 + 물병 (Soft 606 + Metal 720, 5.1×3.5) · `ST_Wood` 장작 8 쌓음 (Fire 976).
    - 검사 (빌드 출력 CHK): 13 모듈 전부 조각 사이 BVH 겹침 0 PASS. 쌓기 = `drop_()` 광선 맞춤 + `clear_up()` (아직 겹치면 0.01 씩 올림), 담요·박스·침낭은 `resolve()` (겹친 면 둘레만 올림) + `cull_bottom()` (땅·아래에 붙은 밑면 지움 — Soft 아틀라스 90 → 102 px/스터드). 아틀라스 밀도 Fire 172 · Soft 102 · Metal 223 px/스터드 (2048 기준).
    - 그을음 판 `_Soot` 은 땅 0.012 위 한 장 — 돌·벽돌 밑(0.006)보다 높아 겹침 검사에서 뺌 (Kit13 `_Dust` 와 같음, 안 보임).
  - **Kit15 업로드·시험 배치 끝 (2026-12-16, 사용자 "너가 해 그냥" → 모양·자리 Claude 판단)** — `Workspace.Town2_Props.Camp15` 14개. **place 저장(사용자) 대기.** Town2 는 Studio 창 "마을" (placeId 82342558870429).
    - 업로드 전에 고친 색: 재(하얀 원판 → 검은 재), 통나무 껍질(거북등 금 무늬 → 결 따라 긴 골), 벽돌(채도 낮춤), 침낭·담요 얼룩(흰 곰팡이 같던 것 → 흙색). 일부 아틀라스만 다시 굽기 = 환경 변수 `K15_ONLY=Fire,Soft` (약 8분).
    - 업로드 (그룹, **`ROBLOX_API_KEY` 다시 됨** → `upload_models.py`·`upload_images.py` 사용): 모델 **132351580632933**, 텍스처 12장 = texture_ids.json "Kit15" (K15_Fire·Soft·Metal·Soot). 처음에 하얗게 보여 SurfaceAppearance 를 Clone 해 다시 붙이니 정상 (Kit13 과 같은 현상).
    - `scripts/town2_campfire_setup.lua` → `ServerStorage.Assets.Kit15` (Model 13, 메시 이름 = 아틀라스). 좌표 = LoadAsset 그대로, 앞(Blender −y) = 지역 +Z. Kit13 드럼은 Y 180° 다른 틀. 충돌 상자: 돌 둘레·벽돌 화덕·매트리스·통나무·상자·의자 2·땔감·방수포(기둥 2 + 비탈), 나머지(깡통·배낭·침낭·석쇠)는 충돌 없음. 의자·매트리스·상자는 `TINT` 로 때 탄 톤.
    - `scripts/town2_campfire_place.lua`: 가운데 (−74, 104.5, −2082), 방수포가 서쪽 · 마을 쪽(+X) 열림. 배치안 = `campfire_build.py` `CAMP` (침낭이 방수포·배낭과 겹치던 것 고침 → 머리 쪽만 방수포 아래, 발은 불 쪽). 겹침: 야영 안 0 (Blender BVH), 기존 파트와 0, 땅 높이 전부 104.50.
    - 안 한 것: 플레이로 걸어 보기(충돌 느낌) 는 확인 안 함.
    - **다음(새 세션)**: ⑦-10d 버려진 물건 (가방·쇼핑카트·유모차, Kit16) — Kit15 처럼 `scripts/<이름>_build.py` → 검사 → 업로드 → 시험 배치. 구성·자리는 추천안으로 정하고 애매한 것만 묻기. 끝나면 Kit14 를 다른 건물로 넓힐지 묻기.
  - **⑦-10d 버려진 물건 결정 (2026-12-16, Claude 추천대로 — 사용자 "구성·자리는 추천안으로")**
    - 기존 부품 조사 (ServerStorage·Workspace, cart/stroller/suitcase/luggage/duffel/bag): 쇼핑카트·유모차·캐리어 **없음**. 있는 것은 운하 창고 `Camp_Bag`(합친 메시 색만), 쓰레기 봉투 `Debris_TrashPile_TrashBag`(×106), `BunkerPropKit.Prop_StorageCart`(공장 수레 6.4×5.5×4.4, SA 있음 — 쇼핑카트 아님), 마트 블록아웃 `CartPile`·`CartCorral` 자리 상자(마트 지을 때 Kit16 카트를 쓸 수 있음). → **새로 만듦 (Kit16, `scripts/abandoned_build.py`, `exports/abandoned/`, 접두 `K16_`)**.
    - 이야기: 피난 때 버리고 간 짐 — **오래됨**(몇 달, 천 바램·녹·먼지·빗물 얼룩), Kit15 배낭(`ST_Pack`)은 다시 쓰지 않음.
    - 구성 (모듈): 녹슨 쇼핑카트 선 것(안에 봉투·더플) · 옆으로 넘어진 카트 + 쏟아진 짐 · 유모차 선 것(덮개 찢어짐·바램) · 넘어진 유모차 · 바퀴 캐리어 선 것(손잡이 뺀) · 열려 옷 쏟아진 캐리어 · 더플백 · 비닐봉투 묶음·흩어진 옷.
    - 아틀라스 2장: Metal(카트 철망·바퀴·유모차 틀·캐리어 껍데기·손잡이) / Soft(가방·옷·유모차 천·봉투).
    - 시험 자리 (다음 배치 세션에서 잼): 바리케이드 D 앞 길(마을 쪽, 피난하다 막힌 사람들) + ShopStrip 보도.
  - **Kit16 Blender (2026-12-16, 굽기·미리보기 끝 — 사용자 모양 확인 대기)** — `scripts/abandoned_build.py` (도구 함수는 `campfire_build.py` 를 exec 로 불러 씀). `cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/abandoned_build.py -- build export` 약 1분, `bake prev` CPU 약 20분(백그라운드), 회색 모형만 = 환경 변수 `K16_CLAY=1` 로 `build prev` → `clay_*.png`, 일부 아틀라스만 다시 굽기 `K16_ONLY=Metal`. 결과 `exports/abandoned/` (git 안 올림): `Abandoned_Kit16.fbx`, `kit16_mesh.json`, `K16_{Metal,Soft}_{Color,Normal,Roughness}.png` + `K16_Metal_Metalness.png` (2048), `prev_*.png`.
    - 크기: 카트 손잡이 3.15·바구니 위 테 2.85·길이 2.85·폭 1.84 / 유모차 손잡이 3.25 / 캐리어 1.5×0.84×2.2(늘인 손잡이 3.12) / 더플 2.1 Ø0.9 (Kit15 의 1 m = 3.6 보다 작게, 손잡이가 캐릭터 허리쯤).
    - 모듈 (메시 = `<모듈>_Metal` / `_Soft`, 원점 같음, 삼각형): `AB_Cart` 선 카트 + 안에 더플·흰 봉투 (3676 + 1104) · `AB_CartFallen` 옆으로 넘어짐(입구 +x) + 옷 2·봉투 2 (3676 + 3796) · `AB_Stroller` 덮개 찢어진 유모차 + 체크 담요 (2728 + 3858) · `AB_StrollerFallen` (2728 + 4750) · `AB_Case` 선 청록 캐리어 (2924) · `AB_CaseOpen` 열린 자주 캐리어 + 옷 3 + 검은 봉투 (2888 + 5340) · `AB_Duffel` 국방 더플 + 봉투 2 (1732) · `AB_Clothes` 옷 3 + 누운 봉투 (4650). 검사 CHK 8모듈 전부 겹침 0 PASS. 아틀라스 밀도 Metal 132·Soft 205 px/스터드.
    - 미리보기 아쉬움 3가지 고침 (2026-12-16, 사용자 "3가지 고치기"): 캐리어 흰 점 → 일부 자리만 가로 긴 긁힘, 카트 철망 아연 밝게·금속도 .85→.5·거칠기 .55, 봉투 목을 덜 세우고 매듭 납작. 다시 빌드·굽기(전체, 봉투 모양이 바뀌어 UV 도 바뀜), 겹침 0 그대로.
    - **사용자 모양 "확정" (2026-12-16).** **다음(새 세션)**: 그룹 업로드(`upload_models.py`·`upload_images.py Kit16 exports/abandoned/K16_*.png`) → `ServerStorage.Assets.Kit16` (`town2_abandoned_setup.lua`, Kit15 setup 참고, SurfaceAppearance 하얗게 보이면 Clone 해 다시 붙이기) → 시험 배치 → 끝나면 Kit14 다른 건물로 넓힐지 묻기.
  - **Kit16 업로드·시험 배치 끝 (2026-12-16)** — `Workspace.Town2_Props.Abandoned16` 12개. **사용자 눈높이 확인·place 저장(사용자) 대기.**
    - 업로드 (그룹): 모델 **133464137230293** (texture_ids.json `_models` "Abandoned_Kit16"), 텍스처 7장 = texture_ids.json "Kit16" (K16_Metal 4장 승인, K16_Soft 3장은 올릴 때 "Reviewing" — ID 는 나옴, 하얗게 보이면 검토가 안 끝난 것).
    - `scripts/town2_abandoned_setup.lua` → `ServerStorage.Assets.Kit16` (Model 8, 메시 13 = "Metal"/"Soft", 재질 Metal/Fabric). **좌표 = LoadAsset 그대로, 앞(Blender −y) = 지역 +Z (Kit14·15 와 같음)** — `kit16_mesh.json` "_좌표" 의 "X=−x, Z=+y, 앞 = −Z" 는 Studio 와 반대 (LoadAsset 위치 = json off 의 X·Z 부호 바꾼 것, 선 카트 손잡이 정점이 지역 Z −1.6 쪽 = 뒤, EditableMesh 로 확인). SurfaceAppearance 는 넣은 뒤 Clone 해 다시 붙임(하얀 현상 예방). 충돌 상자 5 = AB_Cart·CartFallen·Stroller·StrollerFallen·Case, 열린 캐리어·더플·옷·봉투는 없음. TINT 없음.
    - `scripts/town2_abandoned_place.lua`: D 앞 차도 남쪽 차선 z −2095..−2089 (북쪽은 폐차 픽업 154·승합 215) 에 캐리어·카트(바리케이드 쪽 향함)·넘어진 유모차·열린 캐리어·옷, 남쪽 보도에 더플·넘어진 카트, 북쪽 보도 x −7 에 유모차 / ShopStrip 보도 x −677..−655 (Kit14 판자 피함) 에 카트·옷·더플·넘어진 유모차. 땅 = 레이캐스트 (104.60 / 105.10 / 0.75). 검사 = 렌더 정점(EditableMesh): 땅 아래 0, 기존 파트 상자 안 0, 배치끼리 0.
    - 주의: 레이캐스트 걸러(Exclude)에 `Town2_Props` 를 넣으면 Studio 가 시간 초과 → 걸러 없이 쏘고 Town2_Props 에 맞으면 그 아래부터 다시 쏨 (스크립트 `ground`).
    - 안 한 것: 화면 확인(보고용 스크린샷 안 찍음), 플레이로 걸어 보기.
  - 그 밖에 본 것: `Workspace` 바로 밑에 떨어져 나온 균열 조각 `036_RD_ScanG_B` (−527, 0.6, −1170) 하나 있음 (원래 `Town2_Props.RoadDamage4` 것, 안 건드림).

- **⑦-19 주차 빌딩** (자리·층·칸·입구 수치는 인수인계에 남음)
  - 요금소: 섬 x 671..689, z −1779.6..−1775.6, 부스 677..683, 나가는 쪽 차단기 내려감. 옥상: 방호벽 2·모래주머니 2 (경사로 올라오는 북동 모서리), 가로등 4.
  - **상자 모형 세움 (2026-12-18)**: STAGE 1 → "상자 606, 블록아웃 옮김 2". 자리 안에 다른 물건 없었음. STAGE 2: 겹침(밖) 0, 바닥 위로 솟은 지형 0, 길찾기 56/56 Success — 경사로는 한 칸씩(아래 남쪽 평지 → 위층 북쪽 평지, 오르내림 84) 재야 함 (입구→위층 전체로 재면 계단이 더 짧아 경사로를 안 지남 → 그렇게 고쳐 올림). 코어 서·동 계단 층마다 지남, 무너진 판 5층→옥상 81 지남. place 저장은 사용자.
  - **모양 확인 (2026-12-18)**: 사용자 "좋음, 새 세션에서 메시" — 무너진 판 구멍 북쪽 가장자리(낭떠러지 약 11)는 따로 말이 없어 그대로 둠 (메시 때 부서진 가장자리·철근으로 표현).
  - **Blender 메시 (2026-12-18 끝)** — `scripts/parking_build.py` (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/parking_build.py -- check|export|prev <폴더>`, check 약 1분, 환경 `NOSHADOW=1` 그림자 없이 · `VIEW=8_aisle,2_nw` 몇 장만 · `OVL=100000` 겹침 전부). 수치는 `import parking_layout as Y` 로만, `Y.build()` 상자를 kind 로 나눔. **FBX 는 저장소에 없음 (exports/ 무시) — 다른 PC 면 `export` 다시.**
    - 원점 ORG **(558, 24.5, −1818)**, 회전 없음. Acc 5개: `ParkingFrameW_*`·`ParkingFrameE_*` (칸 격자, x 558 로 나눔) · `ParkingRamp_*` · `ParkingRuin_*` (무너진 판·부스러기·부러진 기둥 머리·난간벽 깨진 끝·철근) · `ParkingDetail_*` (문·승강기·손잡이·옥상 난간·가로등·방호벽·모래주머니·차단기·부스 유리·P 간판·천장 관). 메시 56, 삼각형 29.6k, 가장 큰 것 FrameW_conc 3836.
    - 뼈대 = 칸 격자 (police 의 `pshell` 그대로): ground/deck/roof 바닥, para 난간벽(윗면 `cap`), col 기둥(밑 1.2 옆면 `hazard` 노란 띠), wall 경사로 벽, core 코어 벽(`core`), step 계단·참, curb 요금소 섬(옆면 hazard), booth 부스(벽 0.25·창 띠·동쪽 문·처마 0.4). 더한 것: **보** 층 슬래브 밑 깊이 0.6 × 폭 1, z 기둥 줄마다 x 를 따라 (코어 안·무너진 구멍 위 빼고 — 밴 10.3 < 보 밑 10.4). **주차선 = 칸 재질** `stall`(바닥)·`rstall`(옥상) (지상 코어 안 바닥은 `step` 으로 덮음), 자리 x 475..643 · z −1848..−1788, **UV 한 칸 = 주차 한 칸 14 × 30** (u = (x−475)/14, v = (z+1788)/30 → 텍스처는 u 0 에 세로 흰 선, v 0·1 에 머리 선). **층 표시** = 코어 남쪽 벽 바깥 면 판 x ca+16..ca+23, 층 바닥 +2.5..+7.5, 재질 `signa`(지상)..`signf`(옥상) 한 장씩 UV 0..1. 승강기 문 홈 0.25 (x ca+16..ca+21.5, 높이 8) + 벌어진 틈 `dark`.
    - 경사로: 층마다 남 RS(낮음) → 북 RN(높음) 윗면 `ramp`, 밑면 `ceil`, 세로 두께 TH 라 끝면이 바닥 모서리와 딱 맞음 → 끝면·옆면 없음. 1층은 꽉 찬 쐐기 (북쪽 면은 2층 슬래브 밑 36 까지).
    - 무너진 옥상판: police `ramp()` 를 z 방향으로 — 3조각 (금 s 20 · 39.5, 들쭉날쭉), 경첩 쪽도 금 (밑 모서리가 남은 지붕 안으로 안 들어가게 s ≥ TH·tanA + 0.06), 마지막 조각 0.04 띄움, x 449.15..501.85 (충돌 449..502). 금 사이 철근 9×2 · 경첩 철근 14. 끝 부스러기 비탈 (높이판, 끝줄 0.04 띄움) + 5층 북쪽 통로 덩어리 22. 구멍 가장자리 = 칸 격자 홈 깊이 0.2..0.5 (북 z −1848 · 동 x 502, 위만 깨진 것 / 통째 — 충돌 끝과 0.5 안 차이) + 철근 (북 26 처짐 · 동은 판과 안 닿게 z < −1793). **북쪽 가장자리 난간 없음.** 떨어진 서쪽 난간벽 남은 두 끝 `Y.PBRK` 1.5 = 들쭉날쭉 내려가는 깨진 덩어리 (`parapet_ends`, 앞 반 높이 2.4..3.4 = 충돌 있음, 뒤 반 0.2..2.2 = 충돌 열림) + 철근. 부러진 기둥 2 = 격자 토막 75.4 까지 + 깨진 머리 (서쪽 면은 난간벽에 붙어 없음) + 철근 5.
    - 코어: 남쪽 문틀 (바깥 면 0.1 붙임), 문짝 서쪽 = 안으로 90° (75%), 동쪽 = 밖으로 젖혀 벽에 붙음(55%) / 밑은 바닥·위는 벽에 기댐(25%) / 없음. 승강기 문 2짝 (홈 안, 틈 0.35) + 문틀 + 호출 버튼. 계단 손잡이 = 가운데 벽 양쪽 관 + 받침 (받침은 벽 있는 높이에만). 옥상 계단 구멍 난간 2줄 (`prail`, 상자 모형 '옥상 계단 난간' 자리, 둘째 줄은 가운데 벽 윗면 84 에서).
    - 소품: 옥상 방호벽 2 (단면 prism), 모래주머니 2 (자루 3단 8개, 납작 팔각·가운데 부풂), 가로등 4 (판·기둥·팔·등갓, 하나는 등갓 없이 전선), 천장 스프링클러 관 `pipe` 층마다 남(z −1777)·북(−1859) + 매달개 6 마다. 요금소: 부스 남은 유리 한 장·계산대. **차단기: 상자 모형의 팔(x 669.5..670.5, z −1775.6..−1767)과 '차단기 기둥'(x 671.4..672.4, z −1779.4..−1778.4)이 떨어져 있음** → 메시는 섬 남쪽 끝 함(671.1..672.1, z −1776.8..−1775.8, 충돌 없음) + 축으로 팔을 잇고 끝 받침, '차단기 기둥' 자리는 들어오는 쪽 함 + 부러진 팔 토막 + 길에 떨어진 팔 (674.5, −1784). P 간판 = 경사로 바깥벽(x 668) z −1795, y 40..58, 판 3 × 18 `psign` UV 0..1 + 받침 팔 2.
    - **재질 키 31 (배치 Lua 표에 넣을 것, 글자만)**: conc(UV 9) deck(16) stall·rstall(한 칸) roof(16) ceil(16) cap(10) hazard(4) core(12) step(8) ramp(8) signa..signf(한 장) dark metal(6) lift(6) door(6) rail(4) rebar(7) glass booth(6) stripe(2, 빨강·흰 차단기) jersey(9) sand(4) lamp pipe(4) psign(한 장). 텍스처는 맵 것 Clone 우선 (콘크리트 = 경찰서·전망대 conc/ceil, 철 = 가로등 철 SA), 새로 만들 것 = stall·rstall·sign a..f·psign·hazard·stripe.
    - 검사: OVER 159 = 철근 144 (일부러) + 가짜 15 — 판 조각·등갓·차단기 팔을 재질로 나눠 생긴 것 (Xplate conc×roof 3, lamp×metal 4, metal×stripe 2), 열린 면이 판·벽 면에 놓여 0.03 줄임에 걸린 것 (난간벽 깨진 끝 2, 옥상 계단 난간 기둥이 가운데 벽 윗면 4) — 지금 OVER 154 = 철근 141 + 가짜 13. COPL faces 11918, **SAME 0, HIDDEN 0**.
    - 미리보기 14장 (스크래치, 저장소에 없음, `VIEWS`): 1_se 입구·요금소, 2_nw 무너진 모서리, 3_hole 옥상에서 구멍, 4_under 5층 판 밑, 5_ramp, 6_door 코어 문, 7_lift, 8_aisle, 9_roof, 10_stub, 11_south, 12_booth, 13_stair, 14_lamp — 다 봄. 가로 점선 줄은 Workbench 렌더 탓 (메시 문제 아님).
    - **레이아웃 바꾼 것 (메시와 충돌 맞춤)**: `LAMPS[0]` (470,−1818) 은 무너진 구멍 위 허공이었음 → **(470,−1868)**. `SANDBAG` 높이 2.4 → **1.9** (메시 윗면 1.84). `PBRK` 1.5 새로 — 옥상 서쪽 난간벽 구멍 `wops` 를 양 끝 **0.75 더 열음**. **Studio 충돌은 아직 옛 것** → 다음 세션 맨 처음: `python scripts/parking_layout.py` (exports 는 저장소에 없으니 PC 마다 다시, 문제 0 확인) → `python scripts/upload_luau.py Town2Parking exports/town2_parking.lua` (에셋 119087129774718 새 버전) → `_G.PK_STAGE=1` 다시 → STAGE 2 검사 (길찾기 56/56).
    - 재질은 **임시** (`parking_place.lua` 의 `M` 표): conc·step = Observatory_conc, cap = Observatory_cap, deck·ramp·stall·rstall = Office_F1_conc, roof/ceil/core·booth = Observatory_roof/ceil/wall, metal/pipe/rebar = Observatory_metal/steel/rebar, lift·door = ShopE_metal, lamp = StreetLamp_metal, jersey = JerseyBarrier_conc, sand = SandbagWall_canvas, 나머지(hazard 노랑·stripe 빨강·psign 파랑·signa..f 회색·dark·rail·glass)는 기본 재질. **④ 텍스처는 `PK` 표에 키 → {Color, Normal, Roughness, Metalness} 를 채우면 SA 가 바뀜** (police `POL` 과 같은 방식, UV 는 위 "재질 키 31" 의 UV 크기).
  - **④ 텍스처 끝 (2026-12-18)** — `python scripts/parking_textures.py [이름...]` → `exports/textures/parking/<키>_<채널>.png` (police_textures 도구 재사용, `K.OUT` 을 parking 으로 되돌림). 바탕 콘크리트 `conc_base(T)` 를 deck·stall (roof·rstall) 이 같이 씀 — stall 은 30 스터드 틀(2048 px)에서 14×30 을 잘라 1024² 로 늘려 deck 과 결·톤이 같음. 주차선 0.4 (칸 가장자리에 반씩), 바퀴 자리 고무 자국·엔진 밑 기름. ramp = 가로 홈 0.5 간격, ceil = 노출 콘크리트 (합판 4×8 자국·폼타이·물 샌 얼룩·백화 — 처음 빌린 Observatory_ceil 은 텍스 격자라 주차장에 안 맞음), core = 도장 블록 2×1 + 아래 청회색 띠 (층 바닥 +0.5..+4, 노란 줄) + 걸레받이, hazard = 노랑·검정 45° 빗금 주기 1, stripe = 빨강·흰 45° 빗금 주기 2 (윗면·옆면 둘 다 맞음), 층 판·P 간판은 PIL 로 그린 뒤 낡은 결 (나사 녹물·바램·까짐). 뺀 것: 구불한 잔금 선 (AI 티), 옥상 지의류 점 (물방울무늬로 보임). 업로드 `python scripts/upload_images.py Parking exports/textures/parking` (그룹, 56장) → `parking_place.lua` `PK` 표 (16 키; PK 키는 `M` 에서 꼭 MeshPart 원본이어야 SA 가 바뀜 → hazard·stripe·psign·signa..f 는 `S("Observatory_conc")`), pipe 는 Observatory_steel 빨강 틴트. 나머지 conc·step·cap·metal·lift·door·rebar·lamp·jersey·sand·booth 는 맵 것 Clone 그대로 (UV 크기 같음: Observatory conc 9·cap 10), rail·glass·dark 는 기본 재질. **(2026-12-18 반복 티 고침: 얼룩은 wearf·wearw 조각으로 옮김, ramp 타일 8→16)**
  - **진입로 2판 (2026-12-18 끝)** — 1판(폭 19.5, 보도 턱 위로만 이음, 흰 선이 U자로 막힘, L1 분리대 통짜)을 갈아엎음. 사용자 "뚝 끊겨 있고 1차선이면 차가 못 다님, 최소 2차선, 현실성 있게".
    - 실행: `python scripts/upload_luau.py Town2ParkingRoad scripts/town2_parking_road.lua` → Studio `InsertService:LoadAsset(103316953249553)` 의 StringValue 를 `loadstring`, `_G.PR_STAGE=1` 세우기(되돌린 뒤 다시) / 2 검사 / 0 되돌리기. 치운 원본은 `ServerStorage.Town2_ParkingRoadStash` (ObjectValue, STAGE 0 이 돌려놓음). 지형은 길 밑 풀→흙만 바꿈 (안 되돌림).
    - 치수: 진입로 차도 x **703..733** (폭 30 = 차선 13×2 + 가장자리 2, L1 과 같은 차선 폭; 폐차 폭 10.8), 서 보도 696..702 · 연석 702..703, 동 연석 733..734 · 보도 734..740 (앞마당 북쪽 끝 −1799 까지). 앞마당 x 668..733, z −1798..−1758.5 (요금소 섬 피해 4 조각), 서북 모서리 반지름 6 (중심 697,−1752.5). 북동 모서리는 직각.
    - **L1 T자 교차로**: L1 북쪽 보도(통짜 x 80..816)·북쪽 연석 3 토막(690.65..717.95, 722.45..741.35, 743.3..761.1)을 보관하고 다시 만듦 — 보도 x ..690.65 / 745.35.., 연석 745.35..761.1. 차도는 L1 차도 끝 z −1552 까지 이어짐 (턱 없음). 모서리 연석 반지름 12.35 (중심 서 690.65 / 동 745.35, z −1564.35), 연석은 호 10 조각, 차도·보도 채움은 삼각형(웨지 2개) 부채꼴. L1 가장자리 선(z −1550.5)은 입구에서 끊음 (밖으로 남는 판은 잘라 다시 2).
    - **입구**: 횡단보도 RP_Cross 7줄 (x 706..730, z −1566..−1575.2), 양쪽 보도 턱 낮춤 폭 3 (연석 윗면 24.65) + 노란 점자 블록, 나가는 차로(서쪽) 정지선 z −1577 폭 1.6. 가운데 노란 겹선 x 717.3/718.7, 흰 가장자리 선 x 705/731 (z −1577.8..−1752). 앞마당은 요금소 섬 끝에서 들어옴/나감 가르는 흰 선. 칠은 RoadPaint 판 복제, **노랑/흰색은 판 이름이 아니라 SurfaceAppearance.Color** (노랑 0.83,0.65,0.22 / 흰 0.93,0.90,0.82).
    - **L1 중앙분리대 틈** x 698..738 (교각 680·760 사이), 끝은 둥근 원통 머리 → 동쪽으로 가는 남쪽 차로에서 좌회전으로 들어옴 (우측통행: 들어오는 차 = 진입로 동쪽 차로, 앞마당 북쪽 차로 / 나가는 차 = 서쪽 차로, 앞마당 남쪽(차단기 내려간) 차로).
    - 옮김 (원본 보관, 복제 PR_*): L1 가로등 x 741.2 → 755, 주차금지 표지 735.9 → 766 (동쪽 모서리에 걸림), 폐차 `047_Wreck_Pickup_Rust_Red` (남쪽 차로로 튀어나와 직진·좌회전을 막음) → (722, −1511.5) 남쪽 보도 위 차선과 나란히 177°. 입구 띠의 보도 금·잡초·연석 파손·풀 72 보관 (뜬 꾸밈 방지). 꾸밈 다시: 포트홀·거북등·물웅덩이·배수구·풀·보도 금, 가로등 3 (서 −1630·−1720, 동 −1675).
    - 검사 (STAGE 2): 겹침 = 앞마당 차도 × 넘어진 차단기 팔 0.1 (1판과 같음) 뿐 (L1 보도 × 소화전 등·분리대 × 교각/폐차는 원래 있던 것). **차 상자 11×4×26** 을 두 차선 가운데로 z −1548..−1745 (4 간격) + 앞마당 가로 14 + 분리대 틈 6 = 120곳 막힘 0 (CanQuery 꺼진 소품까지 회전 AABB). 높이 이어짐 (x 703..733, z −1525..−1600, 1 간격) 2280점 전부 24.60. 뜬 꾸밈 0, 지형 솟음 0 / 3051. 길찾기 7/7 (L1 남쪽 차로→분리대 틈→주차 지상, 2층, 앞마당, 입구 안 들어옴·나감, 보도→횡단보도→보도, 경사로 1층). 화면 확인함 (위에서 전체·교차로·앞마당).
    - **입구 문턱 (2026-12-18, 사용자 "건물 들어가는 차도도 건물 옆에서 뚝 끊겨 있어")** — 원인: 앞마당 차도 윗면 24.6, 건물 안 바닥(충돌 `바닥 1층`) 25.0 → 0.4 턱, 파란 아스팔트가 건물 면 x 668 에서 회색 바닥으로 직선으로 끊김. 고침 (`build()` 6b, 건물 메시 안 바꿈): `입구 문턱 경사` WedgePart x 668..671 (24.6→25.0), z −1788..−1766, Concrete 색 (104,101,95) (연석 색은 너무 밝아 떠 보였음) · 트렌치 배수구 x 671.15..672.05 (검은 홈 + 녹슨 테·쇠살 0.42 간격, 요금소 섬 z 자리는 건너뜀, CanCollide 꺼짐, Dress 45 파트) · `RP_입구선` 흰 선을 섬 서쪽 끝 → 경사 위(기울임) → 건물 안 x 652 (y 25.005). 상수 `Y_FLOOR`·`TX1`·`TZ0/TZ1`.
      - 검사 더함 (STAGE 2): **입구 턱** z 5줄 × x 680→648 (0.25 간격, 차도+`바닥*`·`경사로 1층` 충돌만) 최대 단차 0.033 (경사), 앞마당 24.60 → 안 25.00. **입구 차 상자** z −1782.5/−1778/−1774.5 × x 640..655 막힘 0 (전체 138곳 0). x 655 보다 동쪽은 요금소 — 나감 차로 `차단기 (내려감)` (x 669.5..670.5, y 27.5) 와 들어옴 차로 `문짝 충돌 18` 넘어진 팔 (x 673.6..675.4, 높이 0.3) 이 건물 설계대로 막고 있음 (그대로 둠). 높이 이어짐 0/2280, 뜬 꾸밈 0, 지형 솟음 0, 길찾기 7/7. 화면 확인함 (입구 가까이·낮은 시점).
    - **남은 문제 (건물 메시, 이번에 안 고침)**: 요금소 차로 폭 — 들어옴(북) z −1788..−1779.6 = **8.4**, 나감(남) −1775.6..−1766 = **9.6**, 건물 면 기둥(x 665..667, z −1769..−1767) 자리에선 6.6 → 폐차 폭 10.8 보다 좁아 차가 못 지나감. 고치려면 Blender `parking_build.py`·`parking_layout.py` 의 섬·부스·차단기 자리를 옮겨 다시 굽고 올려야 함.
    - **지금 Studio 상태 (검토용, place 저장 안 함)**: `Town2_Parking.Mesh` 를 **`ServerStorage.Town2_ParkingMeshHold`** 로 잠깐 옮김 (옛 부스·섬이 박혀 있어 새 상자와 안 맞음), `Collision` 의 `Hidden` 속성 지워서 색 상자로 보임. **`문짝 충돌 1..18` 은 STAGE 1 이 지움** → ② 메시 단계의 `parking_place.lua` 가 다시 만듦 (18 = 넘어진 차단기 팔, 옛 자리 x 673.6..675.4 z −1786.9..−1781.1 은 새 출구 섬과 겹치니 새 자리로). 되돌리려면: Mesh 를 다시 `Town2_Parking` 아래로, `Collision:SetAttribute("Hidden", true)` 후 STAGE 1.
    - **② 메시 (계획 — 아래 "② 메시 끝" 으로 함)**: `parking_build.py` 의 `barriers()` (옛 좌표 하드코딩: 669.6..672.4, −1776.8.. 등) 와 `booth_bits()` (`677,683`, `Y.ISL`) 를 layout 의 `ISL`/`ISL_IN`/`BOOTH`/`BOOTH_IN`/`BAR_OUT`/`BAR_IN` 으로 바꿔 부스·섬 두 벌, 출구 팔 들림, 입구 팔 부러져 섬 위. 지상 바닥 방향 화살표 (북쪽 통로 서쪽으로 → 서쪽 통로 남쪽으로 → 남쪽 통로 동쪽으로, 경사로 밑 '출구' 동쪽). `psign` P 간판 (x 668, z −1795) 그대로 둬도 됨. 그 뒤 `blender -b` 굽기 → `upload_models.py` → `parking_place.py`/`.lua` (104567144614499) → Mesh 를 MeshHold 에서 지우고 새로, Collision 다시 숨김.
    - **② 메시 끝 (2026-12-18)** — `parking_build.py`: `barriers()` 는 layout 수치만 씀 — 출구 = 함 (`BAR_OUT`, z ISL[3]−1.2..−0.2, 높이 G+4) + 축 머리 + **위로 선 팔** (충돌 '출구 차단기 (들림)' 자리, G+4.45..19.15 + 고무 마개 19.4). 입구 = 함 (`BAR_IN`, z ISL_IN[2]+0.2..+1.2) + 축 + 섬 쪽(남)으로 꺾인 토막 1.3 + **섬 위에 떨어진 팔** 길이 5.6 (Fr (679.6, G+0.8, −1849.3) yaw 96, x 676.8..682.4 · z −1849.8..−1848.8, 차로 밖) = `Parking_leaves.json` 18번. 부스 두 벌은 `grid()` 가 booth 행 둘을 그대로 만들고, `booth_bits()` 는 부스마다 계산대를 차로 쪽(출구 +z · 입구 −z), 남은 유리를 반대쪽 창에.
      - **바닥 화살표** `ARROWS` 표 (x, z, yaw) + `arrows()`: 북쪽 통로 z −1857.5 서쪽으로 3 · 서쪽 통로 x 462.5 남쪽으로 2 · 남쪽 통로 z −1777.5 동쪽으로 3 · 경사로 밑 (659, −1777.5) 동쪽 + **EXIT** 글자 (Arial Black, 가운데 652.5, 운전 방향으로 2배 늘림, 글자 x → +z · y → +x — Studio 에서 읽힘 확인). 바닥 위 0.02 (`PAINT_Y`) 얇은 면, 재질 키 **`paint`** → `parking_place.lua` `M.paint = S("RP_Cross_B")` (Town2 RoadPaint 낡은 흰 칠 SA, 그림자 끔). **UV 는 RoadPaint 아틀라스 안 RP_Cross_B 가운데 u 0.726..0.782 · Roblox v 0.09..0.31 (알파 81..100%)** 로 모양마다 맞춤 (`_pface`, Blender v = 1 − Roblox v). 처음 쓴 RP_Cross_F 자리는 알파 31% 라 거의 안 보였음.
      - 검사 (Blender check): 메시 57, 삼각형 30.0k, OVER 154 (철근 141 + 가짜 13 그대로 — 차단기 dark×stripe 2 는 한 상자를 재질로 나눈 것), SAME 50 = 전부 화살표 칠 × 바닥 (0.02 일부러 띄움), HIDDEN 0. 미리보기 12_booth·15_inbooth·16_arrows 봄.
      - Studio 검사: PK_STAGE 2 (`town2_parking.lua` 차 상자 훑기가 이제 `Town2_Parking.Mesh` 를 뺌 — 전엔 메시 경계 상자가 차로를 덮어 "막힘 281" 가짜였음; 119087129774718 새 버전, 메시 둔 채로 통과) → 겹침(밖) 1 (출구 섬 × 앞마당 차도, ③), 지형 솟음 0, 길찾기 66/66, 차 상자 283곳 막힘 0. 메시 밖 겹침 (정밀 복사본) 9 = 전부 `Town2_ParkingRoad` (앞마당 차도·연석·입구 문턱 경사·RP_입구선 — 새 섬 밑 0.1 박힘·옛 입구 선, ③ 에서 고침). 밟는 면 (층 바닥 +9.7 에서 아래로, 기둥 안 시작점 뺌) 16636점: 충돌만 0, 메시만 0, 높이 어긋남 38 = 출구 부스 처마 0.4 (충돌 없음, 일부러) 2 · 무너진 판 서쪽 끝 2 (예전 그대로) · 옥상 북쪽 가장자리·모래주머니·방호벽 34 (이번에 안 건드린 곳 — 정밀 볼록 조각이 오목 모서리를 메우는 것으로 **추정**, 확인 안 함).
      - 화면 확인 (Studio): 출구 부스·선 팔, 입구 부스·떨어진 팔, 북·서·남 통로 화살표, 경사로 밑 화살표 + EXIT. 입구 섬 앞은 아직 풀밭 + 옛 `RP_입구선` 이 건물 안 x 652 까지 남음 → ③.
    - **③ 도로 끝 (2026-12-18)** — `scripts/town2_parking_road.lua` (에셋 103316953249553 새 버전, `python scripts/upload_luau.py Town2ParkingRoad scripts/town2_parking_road.lua` → Studio LoadAsset + loadstring, `_G.PR_STAGE` 0/1/2. STAGE 1 은 undo 부터 하니 다시 돌려도 됨).
      - 상수: `FZN −1870` (앞마당 북쪽 끝 = 건물 북쪽 면 줄, 옛 `FZ0 −1798` 없앰), `ISL`/`ISL_IN` (layout 과 같은 수치), `PL` 화단 x 668.05..710 · z −1844..−1792 · 모서리 반지름 3 (동쪽 둘만 둥긂, 서쪽은 경사로 바깥벽에 붙음), `LANE_IN −1859.3` / `LANE_OUT −1775.7`, 북쪽 문턱 `TNZ0..TNZ1 −1867..−1848`.
      - 차도: 앞마당 x 668.02..733 · z −1870..−1758.5 를 줄로 나눠 섬 둘 (둘레 **0.1** 띄움 — 노란 띠가 두께 없는 판이라 정밀 충돌이 부풀어 0.05 는 겹침으로 잡혔음)·화단 자리만 비움, 건물 면은 0.02 띄움. 화단 동쪽 둥근 모서리 밖은 부채꼴로 채움. 옛 섬 구멍은 없어짐.
      - 연석: 북쪽 x 668..733 · z −1871..−1870, 동쪽 연석·보도 −1871 까지. 옛 앞마당 남쪽(−1799) 연석 없앰.
      - 화단 (`Town2_ParkingRoad.Planter`): 테두리 = 길 연석 결 (동쪽 z −1816.2..−1814.4 한 토막 빠짐 + 떨어진 토막 2 + 흘러나온 흙), 흙 = GrandStairs `화단 흙` 결 윗면 25.02, 풀 = `ServerStorage.Assets.Kit10` 무더기 303 (Tuft·Patch·Dand·Line, 0.85~1.45배, 잡음으로 듬성듬성, 벽 메시에 걸치는 것 버림). 어린 나무 없음.
      - 문턱: 경사 웨지 두 곳 (남 −1788..−1766 그대로, 북 −1867..−1848) x 668.02→671. 배수구 x 671.15..672.05 — 섬이 x 674 부터라 안 겹쳐 **두 곳 다 끊김 없이 한 줄** (섬과 겹치면 자동으로 끊는 코드는 남김).
      - 칠: 노란 겹선 x 717.3/718.7 을 앞마당 z −1790 까지 = 들어옴(동)/나감(서) 가름 선 (나가는 차는 x 718 앞에서 서쪽 차로로 꺾고, 들어오는 차는 화단 동쪽으로 내려가 북쪽 틈으로 → 안 엇갈림). 동쪽 가장자리 선 −1862 까지. 요금소 정지선: 입구 x 677.2 (차로 −1866.6..−1852.1), 출구 x 688.6 (−1783.9..−1767.4). 화살표 6 (진입로 들어옴·나감, 앞마당 들어옴, 입구 차로 서쪽, 출구 차로 동쪽, 나와서 서쪽 차로) = 몸통 8.4 + 머리 획 3.5 × 2, 폭 0.9. **화살표·요금소 정지선은 `RP_Cross_B` 판만** (다른 횡단 판은 닳아 끊기거나 짧게 보였음). 옛 `RP_입구선`·`RP_앞마당선` 없앰 (건물 안은 메시 화살표·EXIT).
      - 꾸밈: 포트홀 C 를 화단 자리(700, −1791) → (722, −1800). 북쪽 연석 가 풀 4.
      - 지형: 풀 → 흙 구역 x 660.. · z −1878.. 로 넓힘. 앞마당 북쪽 끝 칸 (z −1872..−1868, y 20..24) 채움 0.62 → 0.59 (절벽 쪽으로 올라가 차도 밑 24.5 위로 0.05 솟던 것, 약 0.07 내림). 바꾸기 전 지형은 `ServerStorage.Town2_ParkingRoadTerrain` (CopyRegion, 속성 Corner) → STAGE 0 이 되돌림.
      - STAGE 2 검사 고침: 둘레 파트는 경계 상자가 닿으면 넣음 (가운데 기준이면 긴 난간벽이 빠짐), `Town2_Parking.Mesh` 뺌. 차 상자 13.4×4×27, 회전 상자 (화단 북동 모서리 돌기 반지름 15, 나와서 돌기 = 뒷바퀴 축 반지름 12 + 앞으로 9), 풀(RG_/Weed/PD_, 충돌 없음)은 안 셈, 메시 파트는 경계 상자에 걸리면 실제 모양으로 다시 봄 (가로등 팔). 높이 이어짐은 앞마당 전체 (섬·화단·문턱 자리 뺌). 입구 턱 8줄 (남 4 · 북 4). **(아) 메시 밖 겹침** = `Town2_Parking.Mesh` 를 `CreateMeshPartAsync` 정밀 복사본으로 만들어 진입로 전체와 GetPartsInPart (CanQuery 잠깐 켬).
      - 결과: 차 상자 188곳 막힘 0, 메시 밖 겹침 0 (메시 19개), 높이 어긋남 0 / 7070, 입구 턱 최대 0.034 (8줄), 뜬 꾸밈 0 · 화단 풀 뜬 것 0, 지형 솟음 0, 앞마당 밑 풀 0, 길찾기 9/9 (북쪽 틈 들어옴, 남쪽 틈 나감, 건물 안 → 진입로 서쪽 차로 등). "겹침 21" 은 이번 일과 상관없음: L1 보도 위 소화전·표지판·가로등 밑동과 분리대 × 고가 교각 (원래 맵 파트를 복제한 것, 전부터 있던 것).
      - 화면 확인: 위에서 앞마당 전체 (두 틈·섬·화단·화살표·겹선 끝), 북쪽 틈 운전석 높이 (섬·부스·정지선·문턱), 남쪽 틈 안에서 밖 (배수구·들린 팔·화단). place 저장은 사용자.
- **⑦-18b 경찰서 앞 경찰차 2종 (2026-12-18 끝, place 저장(사용자) 대기)** — 사용자: "경찰서 앞에 경찰차 넣어줘 2종류로".
  - 종류: **Patrol** = 세단 몸통 + 흑백 도색·POLICE·방패·27, 경광등·앞 범퍼 가드·탐조등·안테나·안쪽 칸막이 / **PVan** = 승합 몸통 + 흰 바탕 파란 띠·POLICE·04, 경광등·범퍼 가드·옆창 철창·지붕 환풍기. 상태 Rust·Crash (불탄 것 없음).
  - 만들기: `scripts/police_car_build.py` (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_car_build.py -- <미리보기 폴더 C:/...> build bake prev check export v=sL v=front ...`; `scan` = 녹 자리 고르기). 도색 그림 = `scripts/police_car_livery.py` (PIL). `wreck_kit.blend` 는 읽기만, 저장은 `exports/wreck/police_cars.blend`. `wreck_kit_build.py` 에 끼울 자리만 더함 (`EXTRA_PARTS`·`BLEACH`·`DUST`·`NOISE_W`·함수 페인트 — 없으면 예전과 같음).
  - 에셋 (그룹, Approved): 모델 Patrol_Rust 91521195267439 · Patrol_Crash 78990209414066 · PVan_Rust 100714318397570 · PVan_Crash 88961391455708, 텍스처 = texture_ids.json "WreckPolice" (세단 4장, 승합은 Color 만 — N·R·M 은 "WreckVan" 같이 씀). 삼각형 8.7k / 11.2k.
  - 배치: `scripts/town2_police_cars.lua` (에셋 **97024300162436**, `python scripts/upload_luau.py Town2PoliceCars scripts/town2_police_cars.lua` → Studio 에서 LoadAsset + loadstring; `_G.PCAR_STAGE=0` 치우기). 자리 = `SLOTS` 표 (남쪽 주차 줄 2 · 현관 앞 비스듬히 1 · 방호벽 들이받음 1 · 북쪽 승합 1). 보관 `ServerStorage.Assets.PoliceCars` (`Assets.Wrecks` 와 나눔 → 폐차 무작위 배치에 안 섞임). `Town2_Police` 밖이라 PolicePlace 를 다시 돌려도 남음.
  - 검사: 겹침 0, 땅 높이 5점 전부 0.90, 길찾기 길↔현관 왕복 전부 통과. 경광등은 유리 재질이면 분홍으로 떠서 SmoothPlastic. 같은 차종은 번호가 같음 (세단 전부 27). 플레이로 걸어 보지는 않음.
- **⑦-18 경찰서 (2026-12-17 만드는 중)** — 사용자: 남은 5채 중 경찰서, "전부 들어감", 상자 모형 모양 "좋음, 만들기", 간판 글자 "POLICE". 수치 `scripts/police_layout.py` (벽·슬래브·계단·소품 목록 = 충돌과 메시 공용) → `scripts/town2_police.lua` (`_G.PO_STAGE` 0/1/2, 에셋 **101122794971888**). 다음: `scripts/police_build.py` (Blender) → 덩굴 → 배치.
  - **지금 맵 상태**: `Workspace.Town2_Police.Collision` 572개 (색 있는 상자 모형) 가 서 있음. 블록아웃 상자 `경찰서` 와 `경찰서 잔해 띠` 는 `ServerStorage.Town2_BuildingsReplaced` 로 옮김 (되돌리기 `PO_STAGE=0`). place 저장 안 함.
  - **Blender 건물 메시 다시 (2026-12-17, 키운 배치 기준)** — `scripts/police_build.py` (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_build.py -- check|export|prev <폴더>`, check 약 1분) → `exports/Police.fbx` + `Police_centers.json` (메시 31, 삼각형 32.0k, 가장 큰 것 Garage_steel 5.9k · Main_steel 4.4k) + `Police_leaves.json` (문짝 49 + 열린 창살문 5 + 견사 문 2 = 56). **아직 업로드·배치 안 함, 소품 없음, 사용자에게 화면 안 보여 줌.** 옛 2층 FBX 는 덮어씀.
    - 고친 것: 북쪽 바깥면 ZN (`_home` 가운데 z = (ZN+Z1)/2). `lobby_split()` — 로비 회반죽은 x > −606 **그리고 남쪽 동(z > Z0) 그리고 1~2층(y < F3)** 만, 북관·3층·ZN 벽 안쪽은 plaster. `북관 경계벽 1~3` (Z0 줄, 두께 T) = 북쪽 반 plaster, 남쪽 반은 로비 쪽만 lobby. 층 사이 trim 띠 F2 와 **F3** 둘 다. 난간턱 갓 넘침 판정 Z0 → ZN. 바닥 tile 더함: 1층 북관 화장실 (x −666..−642, z NCS..Z0) · 2층 북관 화장실 (x −630..−606, z IZN..NCN) · 3층 북관 샤워실 (x −606..IX1, z NCS..Z0). 무너진 지붕판·부스러기 비탈은 F3 기준 (마지막 조각 dt +0.06: 아래 끝이 3층 바닥과 딱 맞닿아 겹침으로 잡히던 것 → 0.026 띄움, 부스러기가 가림). 유치장 창살 밑 가로대 밑면 뺌 (바닥에 붙은 0.81 HIDDEN 4 없앰). 3층 슬래브·북관 벽·문·창·북쪽 현관·북서문 디딤은 `police_layout` 에서 그대로 따라옴 (코드 안 고침).
    - 검사: 겹침 46 = 철근 42 + 가짜 4 (지붕판 조각 재질 나눔 3, 밑면 없는 휠체어 경사로 1). SAME 0. HIDDEN 1013, 가장 큰 것 0.200 (울타리·창살 끝 맞닿음). 창 97 · 문 55 · 문짝 49/49 (경첩 자리 못 찾은 것 0) · 셔터 3.
    - 미리보기 16장 (스크래치 폴더, 저장소에 안 넣음): `11_north` 북쪽 면(3층·띠 2줄·북문 디딤), `12_annex1` 북관 1층 복도(서쪽 끝 비상문), `13_corr3` 3층 복도, `14_porch` 북쪽 현관 유리문 2짝 + 디딤 2단, `16_nw` 북서문 + 디딤, `8_ramp`·`10_hole` 3층 무너진 지붕판(세 조각·금 사이 철근·구멍 가장자리 철근) — 다 확인함, 이상 없음.
    - 원점 ORG `(-636, 2.1, -870)` (y = 1층 바닥 → 벽 v 가 층 바닥에서 시작), 회전 없음. Acc 3개: `PoliceMain_*` (본관), `PoliceGarage_*` (차고·울타리·견사, x < −736.5), `PoliceGround_*` (마당·진입로·보도·휠체어 경사로).
    - 도우미는 `observatory_build.py` 를 `if __name__` 앞까지만 exec (그대로 exec 하면 전망대를 다시 굽고 FBX 를 덮어씀). 수치는 `import police_layout as Y` 로만 (`from … import *` 금지 — P·A·R·build 가 겹침).
    - 뼈대 = 칸 격자 한 덩어리 (`pshell`, 재질 코드 표 크기 자동). 바깥벽은 두께 반씩: 바깥 `ext`(2층·머리집)/`band`(1층·차고) + 안 `plaster`(로비 x > −606 은 `lobby`, 차고 안은 `conc`), 층 사이 띠 y F2−1.4..F2+0.2 = `trim`, 난간턱 = ext + 위 0.3 `trim` 갓. 바닥 윗면: 로비·2층 회랑 `stone`, 유치장·탈의실 `tile`, 서장실 `carpet`, 나머지 `floor`, 밑면 `ceil`. 옥상 `roof`. 밖 바닥 `yard`·`asph`·`walk`, 계단·참 `stone`, 바깥 디딤 `conc`.
    - **재질 키 (배치 Lua M 표에 넣을 것, 글자만)**: ext(UV 20×16) band(16×8) trim(10) plaster(16, 평면마다 가로 시작·뒤집기) lobby(16) floor(16) stone(16) tile(8) carpet(16) ceil(16) roof(32) conc(9) yard asph walk(16) / rebar steel metal glass wood shutter rail. 원본 후보는 위 "재질 후보" 줄 그대로 (HospitalMain `_ext`·`_trim`·`_plaster`·`_floor`·`_roof`·`_ceil`, Office `_band`·`_plaster`(lobby)·`_stone`·`_tile`·`_carpet`). yard·asph·walk 는 맵 마당·아스팔트·Town2 보도 MV 중 고르기.
    - 들어간 것: 창 54 (g 유리 / b 깨진 조각(가운데 살 없음 — 충돌이 없어 넘어 다님) / p 판자(벽 두께 안) / h 높은 창 + 바깥 창살 / 관찰실 유리), 문 20 (틀 + 문짝 18: 거의 열린 채 벽에 기댐 — 경첩 끝·쪽을 소품·벽과 안 겹치게 자동으로 고름, `DOOR_LEAVES` 에 자리), 차고 셔터 3 (닫힘·열림=통만·찢김 휜 것), 무너진 지붕판 3조각 + 금 사이 철근 + 아래 부스러기 더미 + 구멍 가장자리 철근, 유치장 창살 2줄 (열린 창살문 5·닫힌 1), 로비 회랑 난간·중앙 계단 손잡이·참 난간·뒤 계단 난간·옥상 계단 난간, 마당 철 울타리(세로살) + 열린 미닫이문, 견사 3칸 (칸막이·앞 창살·열린 문 2·골판 지붕).
    - 검사: 겹침 45 = 일부러 박은 철근 41 + 가짜 4 (지붕판 조각을 재질로 나눠 생김 3, 밑면 없는 휠체어 경사로 1). 같은 평면 SAME 0. HIDDEN 1005 = 전부 넓이 0.2 이하 작은 맞닿음 (울타리·창살 가로대 끝이 기둥에 닿은 면 등, 안 보임) — 창틀·문틀·셔터 레일이 벽 구멍 면에 붙은 면(1.17 짜리 600여 개)은 `nof()` 로 안 만들게 고침. 검사 모드는 창·문(`PoliceXops`)·창살·난간·울타리·경사로를 따로 묶어 목록에 이름이 남음 (`OVL=100000` 이면 전부 출력).
    - 미리보기 10장 (`8_ramp`·`10_hole` = 무너진 지붕판, 확인함: 세 조각·금 사이 철근·구멍 가장자리 철근). 지붕·벽의 가는 줄무늬는 Workbench 그림자 탓 (`NOSHADOW=1` 이면 없어짐) — 메시 문제 아님.
    - **문짝·열린 창살문·견사 문은 충돌이 아직 없음** → 자리는 `exports/Police_leaves.json` (y, 월드 사각형 4점). 배치(③)때 투명 충돌 상자로 넣고 길찾기 다시 (전망대도 나중에 넣었음). 정문 유리문 2짝 포함.
    - UV 확인할 것: HospitalMain `_ext` 는 병원 창 칸 20 에 맞춘 텍스처(창 가운데 u 0). 경찰서 창 칸은 12 → 텍스처에 칸마다 무늬가 있으면 어긋남. 업로드 전에 텍스처를 보고, 어긋나면 `UVSC["ext"]` 를 바꾸거나 Office `_ext`(32) 로.
  - **키우기 결정 (2026-12-17, 소품 시작 전에 멈춤)** — 사용자: "주변 빈 공간에 비해서 경찰서가 너무 작다". 블록 `L0 남서 바깥` = x −880..−472, z 약 −1020(ShopStrip 남쪽 끝)..−800 인데 본관은 132×56×36 이라 옆 백화점(131×170×105)·마트(238×155)보다 작아 보임. 둘레 빈 땅(북쪽 상가 뒤 공터 약 400×100, 서쪽 x −880..−790 약 90×220)은 계획이 없었음. 물은 안: 단지로 넓히기(본관 그대로) / 본관 키우기 / 그대로 → **본관 키우기**, 방식: 층만 / 땅만 / 둘 다 → **"층·땅 둘 다"** (3층 올려 높이 36 → 약 52, 깊이 56 → 약 100 을 북쪽 공터 쪽으로).
    - 그래서 **지금 건물 메시(`police_build.py`, `exports/Police.fbx`)와 Studio 상자 모형(`Town2_Police.Collision` 572)은 다시 만들 것**. 순서: `police_layout.py` 수치 고침(층 3, Z0 북쪽으로, 방 다시 나눔 — 남쪽 지금 방 배치는 살릴 수 있으면 살림) → 상자 모형 `PO_STAGE` 다시·사용자 모양 확인 → Blender 건물 → 소품.
    - 소품 준비로 알아 둔 것 (다시 짤 때 그대로 씀): 기준 검사값 = (옛 2층) 겹침 45 · SAME 0 · HIDDEN 1005 → (키운 뒤) 겹침 46 · SAME 0 · HIDDEN 1013 (check 약 1분). 소품은 `police_props.py` 를 `police_build.py` 에서 exec, `build()` 맨 끝에 **따로 `random.Random(seed+100)`** (openings·ramp·leaf 난수 순서 안 바꾸게). 모양 = `Fr((x, f, z), yaw)` 안에서 u −w/2..w/2, v −d/2..d/2(+v = 앞), 높이 0..h (`size()` 상자 밖으로 안 나가게 — 충돌·`AVOID` 가 size 기준). 바닥에 놓인 것 `"-y": None`, 벽에 붙은 뒷면도 뺌 (다른 Acc 라 cull 안 됨). 부품끼리는 닿기만 (shrink 0.03 이라 0.03 묻힘은 경계). Acc 는 같은 `Police` 컬렉션, 검사 모드면 `PoliceXp<종류>`. 파란 띠 = 칸 코드 옆면 `sign` (현관 지붕 `cano` 코드 + 동쪽 층 띠) 로 바꾸면 면이 안 늘어남. POLICE 글자 = 겹치지 않는 사각형 조각, 흰색, 뒷면 없음. 새 재질 키는 RGB·UVSC 에 다 넣기 (office/hospital 이름: laminate seat dark paper screen fabric leather paint box).
  - **키운 상자 모형 (2026-12-17 끝, 사용자 "좋음")** — `police_layout.py` 를 남쪽 동(처음 본관)은 그대로 두고 북관을 붙이는 식으로 고침. `Workspace.Town2_Police.Collision` 1015 상자 (PO_STAGE=1 로 다시 세움, 에셋 101122794971888 그대로 덮어씀).
    - 상수: `F3 = 34.1`, `R = 50.1` (층 3). **`Z0 = −898` 은 이제 옛 북쪽 바깥면 = 남쪽 동과 북관 사이 안벽 줄** (`북관 경계벽 1~3`, 두께 T, 통로 자리만 뚫음). 새 북쪽 바깥면 `ZN = −942` (`IZN`). 북관 복도 벽 `NCN −925` / `NCS −914`. 남쪽 동 → 북관 통로 `HW0..HW1 = −611.6..−606.4` (x −612 벽과 −606 벽 사이, 층마다 복도 북벽에 gap).
    - `iw()` 천장 = `f + FH − TH` (층마다). 뒤 계단 F1·F2·F3 → 옥상. 중앙 계단은 1→2층만. 무너진 지붕판은 한 층 올라가 **옥상 → 3층** (남서쪽 방, `남벽 3 밑동`, 3층 복도 남벽 hole·gap). 2층 그 자리는 온전한 기록실(선반 3, 문 −684..−679).
    - 방: 남쪽 동 1층 그대로(관찰실·조사실은 통로 때문에 x −612 까지로 좁힘, 관찰실 문 −620..−615), 2층 그대로(상황실 좁힘) + 기록실, 3층 교육실·(계단)·감찰실·회의실·(통로)·교통과 / 무너진 방·숙직실·생활안전과·전산실. 북관 1층 사격장·장비실(북문)·체력단련실·민원실 / 압수품 창고·화장실·기록실·(통로)·당직실, 동쪽 북쪽 현관(유리문 z −923..−917, 디딤 2단), 서쪽 비상문(z −922..−917, 디딤 2단). 북관 2층 교통과·회의실·화장실·여성청소년과 / 전산실·탕비실·수사지원팀·문서고. 북관 3층 강당(의자 11줄)·방송실·체력단련실 / 장비 창고·기록보관실·샤워실. 옥상 소품 3 더함.
    - 바깥: 앞마당·앞 보도 북쪽 끝 −912 → −950, 북쪽 띠 = 차고·마당 북쪽(옛 줄) + 북관 북쪽(ZN−4). 차고·마당·울타리·견사 그대로.
    - 검사 (PO_STAGE=2): 겹침(밖) 0, 길찾기 51길 왕복 102 전부 Success (전에 실패하던 "로비→조사실 거꾸로" 도 이제 Success). 둘레 408/227/315/173. 새 목표: 3층 방 6·옥상 북쪽·북관 1~3층 방·북쪽 현관·북서문·북문.
    - `police_build.py` 는 위 "Blender 건물 메시 다시" 로 고침 (끝).
  - **소품 끝 (2026-12-17)** — `scripts/police_props.py` 를 `police_build.py` 의 `build()` 끝에서 exec → `props(AS, seed, cull)` (난수 따로 `random.Random(seed+100)`, 건물 난수 순서 그대로). 실행은 그대로 `-- check|export|prev`. **아직 업로드·배치 안 함, 사용자에게 화면 안 보여 줌.**
    - 만든 것: `PROPS` 286개 43종 전부 (`KINDS` = `k_<종류>` 함수, 없는 종류는 `k_default` 상자). 랙은 자리로 나눔: 전산실 2곳 = 서버 함, 차고 = 상자·타이어, 나머지 = 서류철·상자. `tbench` 는 차고 = 작업대, 건물 안 = 벤치+바벨 받침. 게시판은 교탁(podium) 14 안이면 화이트보드, 아니면 코르크. 책상·콘솔은 가까운 의자 쪽에 모니터·서랍 (`_pp_side`; 서장 책상은 의자가 −v). 
    - 그 밖에 (`police_build.py`): 현관 지붕 칸 코드 `CANOC` (옆면 `sign`), 동벽 층 띠 F2·F3 `SIGNBC` (옆면 `sign`) — 면 수 그대로. 흰 POLICE 입체 글자 = 현관 지붕 동쪽 면 (높이 1.2) + 간판(`sign` 소품, x −478.6) 앞뒤 (높이 2.4). 5×7 칸 격자, 바깥 면만 + 뒷면은 면에서 0.005 띄워 닫음. 깃대 2 (낡은 천 조각), 간판 = 콘크리트 받침 + 파란 판 + 흰 줄.
    - 메시: 소품은 Acc 하나 `PoliceProps_<재질>` (23개, 소품 삼각형 64.1k, 가장 큰 `PoliceProps_metal` 14.7k < 2만). 전체 메시 55, 삼각형 96.1k. 검사 모드는 종류마다 `PoliceXp<종류>`.
    - **새 재질 키 (배치 Lua M 표에 넣을 것)**: laminate seat paper screen fabric leather paint box china rubber cloth soil vend white dark (+ 건물 것 sign glass metal steel wood conc tile rebar). RGB·UVSC 는 `police_props.py` 맨 위 `PP_RGB`·`PP_UVSC` (glass·dark·white 는 건물도 쓰는 키라 UVSC 를 안 건드림 — exec 순서로 건물 UV 가 바뀌지 않게).
    - 검사 (소품 Acc 하나로 합친 뒤 다시): 겹침 46 · SAME 0 · HIDDEN 1013 (기준값 그대로), PK 경고 0, 바닥 넘침 0. 열린 문은 size 상자를 넘어서 안 만듦: 사물함 털린 칸 = 문짝 떨어져 나간 칸(어두운 안쪽 판), 냉장고 반쯤 열린 문도 상자를 넘으면 닫힌 채로. 위로 넘침은 허용 (`UP_OK`: 책상·콘솔 모니터, 벽걸이 게시판·지도·TV·화면(높이 2.2~7), 세면대 거울 등 — 바닥 자리는 size 안, 충돌 없음).
    - 미리보기 (스크래치, 저장소에 안 넣음): `17_letters` 현관 글자, `25_front` 정면(띠 2줄·깃대·화분), `18_sign` 간판, `6_lobby`, `19_detect2` 형사과, `20_evidence` 증거물실, `9_cells` 유치장, `24_garage` 차고 — 확인함, 이상 없음.
    - **면 규칙 (다음에 소품 고칠 때)**: `PK.b()` 상자끼리는 "작은 면이 큰 면 안에 다 들어가게" 닿게만 → 작은 면 자동으로 뺌, 반쯤 닿으면 `PPWARN 반쯤 닿음`. 바닥에 닿는 밑면 자동으로 뺌. 겉 판 두께 0.06 이상 (SAME 0.05). 상자 하나에 면마다 다른 재질 금지 (재질별로 갈라져 겹침으로 잡힘) → 따로 0.06 판. **겹침 검사는 섬마다 법선을 다시 계산해서 뒷면 없는 납작한 판(면 하나, 테두리 끼운 판, 뒷면 뺀 글자)은 뒤집혀 커짐 → 겹침으로 잡힘** → 벽에 거는 판·글자는 닫힌 상자로 (벽과 0.03 떨어져 HIDDEN 안 됨).
    - **넘어진 의자**는 누우면 길이 3.5 라 size 1.8 을 넘음 → 네 방향·세 자리 중 AVOID·DOOR_LEAVES 와 안 겹치는 곳에 눕히고, 없으면 선 채로.
    - **배치 때 볼 것**: 유치장 벤치 (`benchL` −681, −878.6) 는 북쪽 가운데 칸 창살문(70° 열림, 복도 쪽 z −877.9 까지)과 부딪혀 메시를 서쪽 반쯤으로 줄였음 → 충돌 상자(size 7 길이)는 그대로라 열린 창살문 자리와 겹침. 배치 Lua 에서 이 상자를 메시에 맞게 줄이거나(x −684.5..−681.2) `police_layout.py` 에서 벤치를 옮길 것.
  - **덩굴·이끼 끝 (2026-12-18)** — `scripts/police_ivy.py` (`timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_ivy.py [-- prev <폴더>]`, 약 3분) → `exports/Police_IvyCH.fbx` + `Police_IvyCH_centers.json` (MeshPart CFrame = `CFrame.new(-636, 2.1, -870) * CFrame.new(가운데)`, 원점 = 건물 ORG). **아직 업로드·배치 안 함, 사용자에게 화면 안 보여 줌.** `police_build.py`·`police_props.py` 는 안 고침.
    - 방식: `observatory_ivy.py` 그대로 (시청 결 `hospital_ivy_ch` 의 `strand`·`leaf_ch`·`Pool`, `map_overgrowth` 의 `Grower.moss_tops`). 앞에서 `police_build.py` exec → `build()` (소품 포함) 뒤 두 파일 exec, 그다음 `W`·`Wi`·`L`·`nogo`·`PFX="Police_CH"`·`COL="Police"`·`GY` 를 경찰서 좌표로 다시 정함 (hospital 것이 남으면 엉뚱한 곳이 잘림).
    - 배치: 북쪽(뒤 공터) 가장 무성 — 땅에서 오르는 덩어리 4 (x −691·−657·−603·NE 모서리 −573.5) + 난간턱(갓 윗면 R+3.3)에서 늘어짐 4. 서쪽 오름 4 + 늘어짐 3. 남쪽 모서리 오름 + 무너진 `남벽 3 밑동`(x −695.5..−668.5, F3+2.6)에서 늘어짐 + 난간턱 2. 정면(동쪽)은 모서리 둘·늘어짐 하나만 (파란 띠·POLICE 보이게). 차고 북·서 벽 오름 + 지붕 끝 늘어짐. 땅 덤불 16 (메시 바닥 위만: 북쪽 띠 0.8 · 마당 0.95 · 진입로 0.9 · 앞 보도 1.1 — 북관 서쪽 z −942..−898 은 메시 바닥이 없어 덤불 안 둠). 이끼 = 옥상·차고 지붕·현관 지붕·머리집 지붕·바깥 바닥 높이에만 (소품 윗면 X).
    - NOGO 는 `police_layout` 에서 자동: 바깥 문·차고 셔터 (`WALLS` ops door/bay, 폭 ±1.2, 깊이 ±6), 디딤·현관 단 (`SLABS` 이름에 "디딤"), 휠체어 경사로, 현관(기둥·지붕 옆 글자), 깃대 2, 간판, 화분, 발전기, 무너진 지붕판 윗면 위 6.
    - 처리 순서: NOGO → CUT(건물과 겹친 면) → BURIED(위로 쏴 첫 면이 위를 보면 = 판 속) → LOW(땅 G−0.05 아래) → FLIP(잎 앞면 바깥으로, 거의 전부 뒤집힘) → LONE(8장 미만 무리) → PRUNE(잎 1.2 안에 없는 줄기 = 맨 줄기 금지).
    - 결과: 잎 9736 (lps 2.3, 처음 3.2 는 1.47만·칸당 평균 42 라 줄임), 잎 변 1.30 · |Ny| 0.48, 칸(6) 328 · 평균 29.7 · 가운데 18 · p90 77, 땅 가까운 잎 5%. 이끼 44 판 (656 삼각형). 메시 7: `Police_CH_I1~I3_IvyLeaves/_IvyStems` + `Police_CH_G_Moss`, 가장 큰 것 I2_IvyLeaves 13.6k (< 2만), 덩굴 전체 삼각형 약 5.5만. **건물과 겹침 0**. 건물 검사 다시 (`police_build.py -- check`): 겹침 46 · SAME 0 · HIDDEN 1013 (기준값 그대로).
    - 미리보기 9장 (스크래치, 저장소에 안 넣음): `i1_north`·`i2_nw`·`i3_west`·`i4_sw`·`i5_south`·`i6_front`·`i7_ne`·`i8_roof`·`i9_garage` — 확인함: 잎이 벽에 붙어 바깥을 봄, 문·디딤·현관 글자·깃대 비어 있음, 맨 줄기 안 보임. 첫판에서 차고 북서 모서리가 덤불 덩어리처럼 두꺼워 그쪽 오름 수를 줄이고 모서리에서 조금 옮김.
    - 배치(③) 때: 재질은 전망대처럼 맵 것 Clone (덩굴 잎·줄기 = `exports/observatory_place.lua` 처럼 맵의 `ShopW_CH_I1_IvyLeaves/Stems` 것, 이끼 = 투명 이끼 SA **89838256211209** 를 가진 `_Moss` 것). 덩굴은 충돌 없음(CanCollide·CanQuery·CanTouch false). `upload_models.py exports/Police.fbx exports/Police_IvyCH.fbx`.
  - **③ 업로드·배치 끝 (2026-12-18)** — `python scripts/upload_models.py exports/Police.fbx exports/Police_IvyCH.fbx` → 그룹 모델 **Police 129330033927235**, **Police_IvyCH 129025065648318** (texture_ids.json `_models`). `scripts/police_place.py` 가 `scripts/police_place.lua` 에 가운데(CEN 62)·문짝 자리(LEAVES 56)를 채워 `exports/police_place.lua` → `upload_luau.py PolicePlace` (**138265315480405**) → Studio `LoadAsset`+`loadstring` 실행. 결과: 메시 62/62 (없음 0), 문짝 충돌 56, 벤치 맞춤, 풀→흙 257칸. **place 저장 안 함 (사용자).**
    - 출력: `Workspace.Town2_Police.Mesh` (MeshPart 62, 충돌·쿼리·터치 끔, 덩굴 포함). 다시 돌리면 Mesh 를 지우고 새로, 문짝 충돌(속성 `Leaf`)도 지우고 새로.
    - 재질 M (맵 것 Clone, 맵에서 이름으로 찾음 — Town2_Police 안 것은 제외): ext=HospitalMain_F2_ext, band=Office_F1_band, trim=HospitalMain_F2_trim, plaster=HospitalMain_F2_plaster, lobby=Office_F1_plaster, floor=HospitalMain_F2_floor, stone=Office_F1_stone, tile=Office_F1_tile, carpet=Office_F2_carpet, ceil=HospitalMain_F2_ceil, roof=HospitalMain_F5_roof, conc=Office_F1_conc, yard·walk=Memorial_pave (MV Sidewalk_Worn, yard 색 190,186,176), asph=SFC_asphalt (MV Road_AsphaltOld1), steel·rebar·vend=SFB_steel2 SA 색, metal·shutter=ShopE_, wood=Memorial_wood, sign=Bus_seat SA, laminate·seat·paper·leather·paint·box=OfficeProps_F1_, screen=OfficeProps_F2_, fabric=OfficeProps_F3_, rubber=Bus_rubber, cloth=Memorial_cloth, rail·glass·dark·white·china·soil = 기본 재질. 덩굴 = ShopW_CH_I1_IvyLeaves/Stems, 이끼 = SA 89838256211209 `_Moss`.
    - 충돌: Collision 전부 Transparency 1·그림자 끔·속성 Hidden. **`PO_STAGE=1` 로 Collision 을 다시 세우면 문짝 충돌·벤치 맞춤이 없어짐 → `police_place.lua` 다시 실행.** 문짝 충돌 = 사각형 그대로(두께 0.3~0.4) 높이 7.5 (y+0.1 부터). (④ 에서 고침: 문짝끼리 겹침 0, 벤치는 창살 앞 −676.5, −881.0 길이 5 — 아래 "④ 검사 끝".)
    - 지형: 칸 x −200..−116, y −2..1, z −240..−205 (×4) 를 `ServerStorage.Town2_PoliceTerrain` 에 백업 → Collision 을 위에서 쏴(5점) 맞는 칸의 Grass 만 Ground. 되돌리기 `_G.PP_UNDO_TERRAIN = true` 후 다시 실행.
    - (④ 끝 — 아래 "④ 검사 끝")
  - **④ 검사 끝 (2026-12-18)** — 충돌·길찾기·메시↔충돌·뜬 조각. Studio 다시 실행 (PO_STAGE=1 → `police_place.lua` → PO_STAGE=2). **place 저장 안 함 (사용자).**
    - **찾은 문제와 고친 것** (`police_layout.py`·`police_build.py`·`police_place.lua`, 모델 Police 129330033927235 새 버전, Town2Police 101122794971888·PolicePlace 138265315480405 다시 올림):
      ① 문짝 충돌 14 ~ 52 겹침은 **같은 자리 두 번이 아님** — 유치장 동벽 문짝(14, 경첩 −666.7,−873.4 에서 벽 따라 z −879.8 까지)과 북쪽 동쪽 감방 창살문(52)이 열린 자리가 겹친 것 (메시도 겹침). → `cell_bars()`: 창살문이 앞 문짝(DOOR_LEAVES)과 겹치면 **감방 안쪽으로** 열림 (52 만 해당). 안쪽으로 연 문은 감방 쪽에 가로대가 없어 0.1 떠서, 경첩 옆 짧은 가로대 토막 3개(d1..d1+0.5)를 더함.
      ② 51길에는 없던 **감방 4칸 길**을 넣어 보니 막힌 곳 3: 북쪽 가운데 감방 (옛 벤치 −681,−878.6 이 문 앞을 막음), 남쪽 가운데 감방 (창살문 70° 열림 → 문틈 2.8, 반지름 1.5 길찾기 못 지나감), 북쪽 동쪽 감방 (벤치 동쪽 끝 ~ 문짝 14 틈 3.9). → 창살문 **85°** 로 (틈 약 4.0), 가로대 오프셋이 경첩 반대쪽 면으로 (`k12`, 85° 에서 남쪽 문 가로대가 옆 창살에 닿던 것), 벤치 `P("benchL", a, −676.5, −881.0, 0, w=5.0)` (창살 앞, `size()` 에 benchL w 추가), `police_place.lua` 벤치 상자도 그 자리·길이 5 로.
      ③ 뜬 난간: 뒤 계단 "계단 가운데 난간" (x −660, 층마다) 이 참과 0.16 떠 있음 → 가운데 z −886.0 길이 12.8 (참 위까지). 옥상 "계단 윗난간" x −660 토막(0.3×0.9) 은 계단 구멍 위에 0.21 떠 있어 **뺌** (가운데 틈 0.6 이라 막을 필요 없음). 상자 1015 → **1014**.
    - **검사 수치 (새 기준값)**: Blender `police_build.py -- check` = 겹침 **46** · SAME **0** · HIDDEN **1014** (조각 7539; 가로대 토막·난간 바뀜 때문 — 퇴보 아님). Studio PO_STAGE=2 = 겹침(밖) **0**, 문짝 충돌 56 · 문짝끼리 **0** · 문짝×상자 **0**, 길찾기 **51길 102/102 + 감방 4길 8/8** (`town2_police.lua` 목표에 감방 4길·문짝 겹침 세기 넣음 → 다음부터 PO_STAGE=2 로 같이 나옴). 안 붙은 충돌 상자 5 = 문짝 충돌 4·6·55·56 (설계대로 y+0.1) + 마당 밀문 (밑 0.30, 설계대로).
    - **메시↔충돌** (`scripts/police_check.py`, 새로 만듦): `timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_check.py [-- noflo]` (약 3분, noflo = 뜬 조각 빼고 약 1분). 전체 상자 메시(소품 빼고)·충돌 **똑같음** x −790.6..−472.5 · y −0.1..62.1 · z −950.0..−824.0. 격자 1.5 (18705 기둥) 위에서 쏴 "밟을 수 있는 윗면"(위가 천장이거나 비고, 충돌 상자 속이 아님) 비교, 허용 0.3: **충돌만 있음 3칸** (중앙 계단 사선 난간 z −888.7 — 돌린 상자 윗면, 문제 아님), **메시만 있음 28칸** (문짝 위 끝 y 11.2/27.2/43.2 = 문짝 메시 9.1 높이 vs 충돌 7.5, 창살문 위 11.0, 현관 문틀 12.2/3.2 등 — 폭 0.2 이하 테두리, 못 올라섬). 휠체어 경사로·부스러기 비탈은 쐐기로 계산 (상자로 보면 0.4 어긋나 보임).
    - **뜬 조각** (섬 8403, 땅 닿는 섬 558, 0.09 안으로 안 이어진 섬 **148**) — a)~c) 는 아래 "뜬 소품 고침" 에서 고침:
      a) 벽걸이 소품 **0.18 떠 있음** (약 20 무리 / 섬 120쯤): 게시판·지도·화이트보드 (x −700.6 서벽 1~3층 z −937..−929·−883.7..−876.7, z −864 복도 남벽 −660..−652·−621..−612, −641.4 x 벽 z −858..−848, −605..−601 z −843.5), 상황실 화면 6장 (z −896.5, x −627..−615, y 21~25), 형사과 화면 (−629.3, z −882..−878). 원인 추정: `police_props.py` 의 board/map/screens/tv size d 0.3 안에서 판이 벽에서 0.15+0.03 앞에 놓임 → 판 뒤쪽을 벽 면까지 (0.03 띄우는 규칙은 HIDDEN 때문이니 0.03 은 유지) 붙이면 됨.
      b) 유리 진열장·액자류 (PoliceProps_glass+metal) **0.23 / 0.43**: (−653.3, y 6.5..9.5, z −851.9..−844.5), (−648.3..−640.9, z −896.6, y 22.5..25.5), (−651.7..−644.3, z −913.1, y 6.5..9.5), (−614.7..−607.3, z −925.9, y 22.5..25.5).
      c) 창을 막은 나무판 `PoliceMain_wood` 21장, 벽에서 **0.10~0.25** (바깥 벽 z −941.9·−842.2, x −570.2·−701.9, 1~3층) — 판이 창 둘레 테두리보다 앞에 뜸. `police_build.py` 창 판자 깊이 오프셋을 줄여 테두리에 닿게.
      d) 경계값 (그대로 둬도 됨): 서쪽 바깥문 2 (−703, z −926..−922·−878..−873) · 동쪽 북문 (−569.5, z −925..−923) 문짝 0.09, 차고 셔터 말린 판 (y 9.1..9.3) 0.10.
    - `exports/Police_leaves.json` (저장소 밖) 은 `police_build.py -- export` 가 다시 씀 — 이번에 52 만 바뀜 (감방 안쪽), 나머지 55 그대로.
  - **전용 재질 끝 (2026-12-18)** — 사용자 "경찰서 전용 재질", 범위 물음에 **"안팎 전부"**. 메시·UV 그대로 (FBX 다시 안 구움, 검사값 46/0/1013 그대로, 모델 ID 그대로).
    - `scripts/police_textures.py` (numpy+Pillow, `office_textures` 도구 import, 1024px, `python scripts/police_textures.py [이름...]` 전부 약 2분) → `exports/textures/police/<키>_Color/Normal/Roughness(/Metalness).png`. 바탕은 잔결만 (큰 얼룩·빗물 줄·금 없음). ext 는 가로 주기 20 이 창 칸 12 와 안 맞아 **창 기준 무늬를 아예 안 넣음** (높이·잔결만) → UVSC 안 바꿈.
    - 재료 (UV = UVSC): ext 20×16 연회색 자기질 외장 타일 1×0.5 반장 엇갈림 · band 16×8 버너구이 화강석 판 4×2 · trim 10 흰 도장 콘크리트(잘게 벗겨짐) · sign 7 경찰 파랑 도장 금속(바램·까진 자리 프라이머·녹, Metalness) · lobby 16 베이지 대리석 판 4×2 · stone 16 테라조 + 4 스터드 황동 줄눈(Metalness) · tile 8 회녹색 논슬립 1 스터드 · plaster 16 걸레받이(..0.5)+회청색 유성(..3.4)+남색 줄+미색 · floor 16 마블 데코타일 2 스터드(결 90° 번갈아) · ceil 16 1×2 석고 텍스 V홈 + 4×1 매입 형광등 2 · roof 32 녹색 우레탄 방수.
    - 업로드: `python scripts/upload_images.py Police exports/textures/police --prefix Police_ --lua` → 35장 그룹 597081155, 전부 Approved, ID 는 `exports/texture_ids.json` "Police" (예: ext Color 118984408482404, sign Color 101985086787260).
    - 배치: `police_place.lua` 에 `POL` 표 (키 → {Color, Normal, Roughness, Metalness}) — M 의 원본 Clone 뒤 원래 SA 를 지우고 `PoliceSA` 새로 (MeshPart 색 흰색). 나머지 키(conc·yard·asph·walk·carpet·소품·덩굴)는 그대로 맵 것 Clone. `python scripts/police_place.py && python scripts/upload_luau.py PolicePlace exports/police_place.lua` → Studio 실행: 메시 62/62, 문짝 충돌 56, 전용 SA 17 메시 (11 키 전부), PreloadAsync 35/35 성공. 풀→흙 0칸 (이미 흙). **place 저장 안 함 (사용자). 화면으로는 아직 안 봄** — 색이 화면에서 너무 밝거나 파래 보이면 `police_textures.py` 의 fill 색만 고쳐 다시 올림 (사무실 때처럼).
  - **낡은 결로 다시 (2026-12-18)** — 사용자 "너무 깨끗해, 포스트 아포칼립스 컨셉에 맞게". `police_textures.py` 함수마다 바탕(원래 rng)은 그대로 두고 따로 rng(1201..1211)로 '낡은 결' 층을 얹음 (세기 = 환경 변수 `POLICE_WEAR`, 기본 1 — 더/덜 더럽게는 이 값만). 키·UVSC·FBX 안 바꿈. 긴 금 선은 안 넣음 (병원 때 사용자 "외관 균열 없애줘").
    - 바깥: ext = 층 띠(z 2.1+16k) 밑에서 시작하는 빗물 줄(줄마다 길이 다름)·그을음·장마다 때·띠 위 물때·줄눈 이끼·앵커 녹물·빠진 장 3·귀 깨진 장 5, fill (170,168,162)→**(160,155,146)** (화면에서 희고 파래 보여). band = 빗물 줄·그을음·줄눈 밑 백화·줄눈 이끼·깨진 모서리·녹물. trim = 누렇게·더 벗겨짐·검은 빗물 줄·이끼·녹물. sign = fill (32,60,112)→**(34,54,92)**, 더 바램·까짐·녹물 흘러내림(`drag_down`)·먼지. roof = 마른 물웅덩이·이끼·지의류·들뜬 도막·흙·부스러기, fill →(90,104,84), 거칠기 +0.15.
    - 안: lobby = 위에서 샌 물(테두리)·아래 때·곰팡이·그을음·떨어진 판 1 + 깨진 귀 1 (몰탈 덩이; 깨진 귀 3장은 같은 삼각형 반복이 티 나서 1로). stone = 흙먼지·들어온 흙·마른 물 자국·부스러기, 황동 광택 죽임. tile = 줄눈 검게·곰팡이·물 얼룩·녹 자국·깨진 장 3·빠진 장 1. plaster = 샌 물·아래 때·곰팡이·잘게 벗겨짐·그을음. floor = 먼지·흙·빠진 장 3(접착제 빗살)·들뜬 장 4·물 자국. ceil = 물 샌 고리 12퍼센트·처진 장 6·빠진 장 3(검은 구멍)·곰팡이·형광등 커버 하나 깨짐.
    - 미리보기: 키마다 3×2 이어 붙인 시트로 반복 확인 (스크래치, 저장소 밖). 물 얼룩 고리가 만화처럼 동그래 `stains()` 를 찌그러뜨리고 테두리를 약하게 함.
    - 업로드 다시 (그룹 597081155, 전부 Approved — 갓 올린 것은 몇 장 Reviewing 이었다가 1~2분 뒤 Approved): texture_ids.json `Police` 덮어씀. 새 Color 예: ext 134717009285326 · sign 118170739213553 · roof 78455242326232 · lobby 136532689927684. `police_place.lua` POL 표 갱신 → PolicePlace 138265315480405 다시 올려 Studio 실행: 메시 62/62, 문짝 충돌 56, 전용 SA 17 메시 (색 지도 11종).
    - 주의: 갓 올린 ID 를 Studio 가 처음에 못 불러오면 `PreloadAsync` 가 계속 Failure 를 돌려줌 (그 세션 캐시) — 화면에는 새 텍스처가 잘 나옴. 확인은 스크린샷으로.
    - 화면 확인함 (동쪽 정면·로비 안).
    - **현관 지붕 청록 고침 (2026-12-18)**: 윗면은 `police_build.py` `CANOC = _c("cano", "roof", "sign", "ceil")` 이라 roof 가 맞음 (Studio 레이캐스트 y 15.2 = `PoliceMain_roof`, 전용 SA). 원인 = 옥상 방수 페인트 초록 바탕 (90,104,84) 이 Studio 의 푸른 하늘빛에 청록으로 보임 → `roof()` fill **(102,102,80)**·바램 색 (140,138,118) 로 올리브 회색 쪽 (평균 91,102,83 → 101,100,80). Color 만 다시 올림 **116938526176795** (Normal·Roughness 그대로), POL roof 줄 갱신 → PolicePlace 다시 실행 (메시 62/62). 화면: 회녹색 낡은 도막으로 보임.
    - 로비 다시 봄 (−585,9,−880 → −640,5,−885): 벽 물 자국·곰팡이, 천장 고리·빠진 장·깨진 커버, 바닥 흙먼지 잘 나옴. 벽 밑 떨어진 판이 반복마다 하나씩 보이지만 간격이 달라 그대로 둠.
    - **천장 깔끔하게 (2026-12-18)**: 사용자 "천장은 그냥 깔끔하게" → `police_textures.py` `CEIL_CLEAN = True` 면 `ceil()` 은 낡은 결 층(물 샌 고리·처진 장·빠진 장·곰팡이·깨진 커버)을 안 얹고 바탕(마이톤·형광등·옅은 먼지)만. 3장 다시 올림 Color **133244614221887** · Normal 124730298387665 · Roughness 95157856595015, POL ceil 줄 갱신 → PolicePlace 다시 실행 (메시 62/62, 새 천장 SA 2). 화면 확인함.
    - **천장 형광등 뺌 (2026-12-18)**: 사용자 "전등 느낌은 빼줘, 전등은 직접 넣을 것" → `CEIL_LIGHTS = False` 면 `ceil()` 에 매입 형광등을 안 그림 (천장판만). 3장 다시 올림 Color **115629040297181** · Normal 103394374289665 · Roughness 138186081120126, POL ceil 줄 갱신 → PolicePlace 다시 실행. 화면 확인함. 전등은 사용자가 직접 넣음.
    - **남은 것 없음** (경찰서 텍스처). 이전 ④ 의 뜬 소품 (벽걸이 0.18·창 나무판 0.1~0.25·진열장 0.23~0.43) 은 아래 "뜬 소품 고침" 에서 고침. **place 저장 안 함 (사용자).**
  - **뜬 소품 고침 (2026-12-18)** — ④ 의 a)~c). 갈아엎지 않고 자리·길이만.
    - a) 벽걸이 (board·map·tv·screens 11개, `NOCOL` 이라 메시만): 자리표 (x,z) 는 판 두께 0.3 가운데라 뒤가 벽에서 0.18. `police_props.py` `props()` 에서 `WALL_HUNG` 종류는 틀 원점을 앞 반대로 `WALL_HUNG_IN` 0.15 → 벽 면 0.03 앞 (HIDDEN 규칙 그대로). `police_layout.py` 좌표는 안 바꿈.
    - b) "진열장" = **세면대 위 거울** (sinkunit 4): 몸체는 충돌 상자 자리 그대로 두고 거울 뒤판·유리만 `mb` 만큼 뒤로. `police_layout.py` P 옵션 `mb=0.20` (−652.2,−848.2 · −644.6,−895.4), `mb=0.40` (−648,−912 · −611,−927); `k_sinkunit` 이 씀, 넘침 검사는 `d/2 + mb` 까지 허용. `blocks()` 안 바뀜 (1014) → Town2Police 다시 안 올림.
    - c) 창 판자 (`police_build.py` `window()` st "p"): 깊이 `dd = -sd*(d1+.03+.06)` (틀 앞면 0.15 에서 0.03), 길이 `L = (u1-u0-.18)/2/cos − hb·|tan|` + 가운데 흔들림 ±0.03 → 양 끝 모서리가 틀 세로대 (u0..u0+.18) 위에 얹힘. rng 호출 순서 그대로.
    - 검사: `police_build.py -- check` 겹침 **46** · SAME **0** · HIDDEN **1014**, 넘침 0. `police_check.py` 뜬 섬 **148 → 9** (남은 9 = ④ d) 경계값: 서쪽 바깥문 2·동쪽 북문 0.09, 차고 셔터 0.10 — 그대로 둠), 메시↔충돌 BOX 같음, MISS_COL 28 · MISS_MESH 3 (전과 같음).
    - 업로드·배치: `upload_models.py exports/Police.fbx` → Police **129330033927235** 새 버전 (ID 그대로), `police_place.py` → PolicePlace 138265315480405 → Studio 실행: 메시 62/62, 문짝 충돌 56, 벤치 맞춤. 화면 확인 (서벽 게시판·세면대 거울·남벽 판자 창 −588) — 벽·틀에 붙음.
    - **경찰서 남은 것 없음** (전등은 사용자가 직접). **place 저장 안 함 (사용자).**
  - **다음 (키운 뒤, 순서대로)**: ⓪ 끝 (모양 확인 · 메시 다시). ① 소품 끝 (위 "소품 끝"). 기준 검사값 = 겹침 46 · SAME 0 · HIDDEN 1013 (소품 들어간 뒤도 같음).
    ① (끝) 소품 (`PROPS` 286개 (키운 뒤) — `police_layout.size()` 크기 그대로, 종류 약 40: desk·file·counter·lockers·bunk·toilet·rack·gunrack·console·screens 등. `hospital_props`·`office_props` 모양 참고, 같은 파일에 함수 추가하거나 `police_props.py`) + 현관 지붕·벽 파란 띠 + 흰 입체 글자 POLICE, 깃대 2, 간판. ② (끝) 덩굴·이끼 (위 "덩굴·이끼 끝", `police_ivy.py`) ③ (끝) 업로드·배치 (위 "③ 업로드·배치 끝") ④ 충돌 비교·뜬 조각·길찾기 다시 (특히 "로비→조사실 거꾸로" NoPath).
  - 모양: 본관 x −702..−570, z −898..−842, 2층(바닥 2.1 / 18.1, 옥상 34.1, 층 16) + 옥상. 정면 동쪽(현관 지붕·기둥 4). 1층 로비(2층까지 뚫림, 중앙 계단)·관찰실·조사실·증거실·순찰실·탈의실·무기고·유치장 6칸, 2층 회랑·상황실·휴게실·브리핑실·형사과·서장실, 남서쪽 지붕판이 무너져 2층→옥상 경사로(32.4°). 뒤 계단은 옥상까지. 서쪽 차고(셔터 3: 닫힘·열림·찢김)·마당·울타리·견사, 동쪽 앞마당, 남쪽 진입로.
  - 실행: `python scripts/police_layout.py && python scripts/upload_luau.py Town2Police exports/town2_police.lua` → Studio: `local m=game:GetService("InsertService"):LoadAsset(101122794971888); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.PO_STAGE=2; return loadstring(s)()`.
  - 검사 (상자 모형): 겹침(밖) 0, 소품 자리 겹침 0, 길찾기 60개 중 59 Success. 실패 1 = "로비→조사실 (거꾸로)" NoPath — 조사실→관찰실, 관찰실→문, 문→복도로 나눠 재면 전부 Success, 원인 모름 (메시 뒤 다시 볼 것).
  - 짓기 전 둘레 기준값 (상자 있을 때, 정방향/역방향): 서쪽 길→건물 서쪽 391/391, 서쪽 길→북쪽 공터 227/228, 상가 뒤→남쪽 공터 335/331, 남서→북서 173/172. 서쪽 길 (−464, −800)→남쪽 공터 (−690, −805) 는 **짓기 전부터 NoPath**. 모형 세운 뒤 408 / 227 / 274 / 173 전부 Success.
  - **메시 계획**: `observatory_build.py` 를 exec 해 `Acc`·`oshell`·`Fr`·`rail`·`rack`·`chunk` 등을 쓰고, `police_layout` 의 `WALLS`·`SLABS`·`STAIRS`·`PROPS`·`BARS`·`RAILS`·`FENCE` 를 그대로 돌며 만듦. 메시는 구역별 `Acc` 로 나눔 (재질 하나가 2만 삼각형 못 넘게). `hospital_props`·`office_props` 는 `Acc`·좌표가 달라 exec 하지 말고 모양만 옮겨 씀.
  - 재질 후보 (맵 것 Clone, **UV 크기는 원본 빌드 값으로**): 위층 벽 = HospitalMain `_ext` (20×16), 1층 벽·기둥 = Office `_band` (16×8), 갓·띠 = HospitalMain `_trim` (10×10), 안벽 = HospitalMain `_plaster` (16×16, v = 층 바닥에서 높이)·로비 Office `_plaster` (16×16), 바닥 = HospitalMain `_floor` (16)·로비 Office `_stone` (16)·유치장·탈의실 Office `_tile` (8)·서장실 Office `_carpet` (16), 천장 `_ceil` (16), 옥상 HospitalMain `_roof` (32), 파란 띠·간판 = ShopStrip `Bus_seat` SA. 흰 입체 글자 POLICE = 현관 지붕과 벽 파란 띠.
  - 배치 때 더할 것: 폐차 키트(`ServerStorage.Assets.Wrecks`) 순찰차, Kit13 모래주머니, Kit12 벽 잔해(무너진 남쪽 벽 밖), 발자국 밑 지형 Grass→Ground (전망대 ④ 처럼 백업).
- **⑦-17 전망대 (2026-12-17 끝, place 저장(사용자) 대기)** — 사용자: 기획 건물 6채 중 전망대 먼저, "전부 들어감", 상자 모형 모양 승인. 출력 `Workspace.Town2_Observatory` (`Mesh` 33 · `Collision` 119 투명 · `Dressing` 42 · `얼룩` 36).
  - 모양: 포장 테라스 80×44 + 절벽 난간 옆 산책로(흙 꺼짐 103.3 을 덮음) + 기둥 쉼터·매점(안까지 들어감, 자판기 2) + 옥상 전망 데크(바닥 +13, 가운데 축에 반원 발코니, 망원경 4, 방향판, 자물쇠 난간, 그늘막) + 동쪽 계단 16단 + 서쪽 무너진 슬래브 경사로(26.9°) + 북쪽 진입로.
  - **파일 순서 (다시 만들 때)**: ① 수치 `scripts/observatory_layout.py` 한 곳 → 충돌 `scripts/town2_observatory.lua` (`_G.OB_STAGE` 0 되돌리기 / 1 세우기 / 2 검사, 에셋 **89454028773280**, `python scripts/observatory_layout.py && python scripts/upload_luau.py Town2Observatory exports/town2_observatory.lua`). ② 메시 `scripts/observatory_build.py -- check export` (`D:/blender.exe -b --factory-startup --python ...`), 덩굴·이끼 `scripts/observatory_ivy.py`, 뜬 조각 `scripts/observatory_float_check.py`. 충돌만 고쳤으면 ① 만 다시 (속성 `Hidden` 으로 투명 유지). ③ `python scripts/upload_models.py exports/Observatory.fbx exports/Observatory_IvyCH.fbx` (그룹 모델 **91901413567636**·**107413434898708**). ④ `python scripts/observatory_place.py && python scripts/upload_luau.py ObservatoryPlace exports/observatory_place.lua` (에셋 **71294466664271**) → Studio: `local m=game:GetService("InsertService"):LoadAsset(71294466664271); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()`.
  - 되돌리기: `_G.OP_UNDO_TERRAIN=true` 로 ④ 를 한 번 (발자국 밑 지형 Grass→Ground 83칸을 `ServerStorage.Town2_ObservatoryTerrain` 에서 되돌림) → `OB_STAGE=0` (블록아웃 상자 `전망대` 가 `ServerStorage.Town2_BuildingsReplaced` 에서 돌아옴).
  - 재질은 맵 것 Clone + `ApplyMesh` (새로 굽지 않음). 콘크리트는 `Concrete` 120,115,107 — 철골 SA(125301297105006)는 옆 절벽 계단보다 너무 어두워 안 씀. 이끼는 투명 이끼 SA **89838256211209** (88648852029370 은 동그란 테두리가 보임). 얼룩 = `WallStain` 텍스처 얇은 판.
  - 검사: 겹침(밖) 0, 식생 겹침 0, 뜬 조각 0 (검사는 16 을 찍는데, 12 는 벽에 완전히 가려진 기둥 홈 안쪽 면, 4 는 게시판에서 0.12 앞에 뜬 덧붙인 쪽지 — 그대로 둠), 메시 안 겹침은 콘크리트에 박힌 철근 55 뿐, 같은 평면 0. 길찾기 8길 왕복 16개 점프 없이 Success (절벽 밑 → 옥상 598). 지형 되돌리기 → 다시 배치 왕복 확인 (83칸). 메시와 충돌 윗면 비교 `scripts/observatory_collision_check.py` — 통과되던 문짝·쓰레기통·상자에 충돌 넣음, 떨어진 망원경·작은 잔해·판매대 앞턱 0.5 는 충돌 없음, 난간 빠진 자리는 보이지 않게 막혀 있음. 절벽 계단 검사(CS_STAGE 2)는 전과 같음. 화면 확인함 (네 방향·옥상·매점 안·아래 광장). 플레이로 걸어 보지는 않음.
  - **다음 (새 세션에서 한 채씩)**: 남은 블록아웃 5채 = 주차 빌딩 · 경찰서 · 물류 창고 · 빌라 2동+놀이터 · 무선 철탑 (`Workspace.Town2_Blockout.건물`). 순서는 전망대와 같게: 사용자에게 고르게 함 → 상자 모형(나중에 충돌) → 모양 확인 → Blender → 배치.
- **⑦-16 옹벽 전부 + 계단 벽을 램프처럼 (2026-12-17 끝, place 저장(사용자) 대기)** — 사용자 "계단도 바꾸면서 옹벽들 모두 방금 만든 램프처럼 해줘".
  - **계단**: `town2_grand_stairs.lua` (옆벽 8 간격 판 + 남쪽 끝면 + 텍스처)·`town2_cliff_stairs.lua` (남쪽 벽면 텍스처 + 줄눈) 의 네모 판 얼룩을 `WallStain` 텍스처로. 디딤판·난간·잔해 자리는 그대로 (옛 얼룩도 만들었다 지워 난수 순서 유지). 에셋 ID 는 ⑦-14·⑦-13 과 같음.
  - **옹벽** 스크립트 `scripts/town2_retaining_walls.lua` (`_G.RW_STAGE` 0 되돌리기 / 1 만들기 / 2 검사). 에셋 **76619158334283** (`python scripts/upload_luau.py town2_retaining_walls scripts/town2_retaining_walls.lua` 로 같은 ID 갱신) → Studio: `local m=game:GetService("InsertService"):LoadAsset(76619158334283); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.RW_STAGE=1; return loadstring(s)()`.
  - 방식: 원래 파트는 두고 앞면만 0.5 (언덕길 0.4) 물려 그 자리에 판을 끼움 → 벽 앞면 위치 그대로. 원래 값 = 속성 `RW_Size`·`RW_CF`·`RW_Color`, 직접 붙인 텍스처 이름 `RW얼룩`, 지형 원본 = `ServerStorage.Town2_RetainingWalls_Bin` (TB_0..2 큰 벽, TB_G, TB_E 24_2 앞, TB_H1.. 언덕길, 속성 Corner).
  - 큰 옹벽 `옹벽24_0/_1/_2`: 8 간격 판 2단 (가로 줄눈 13), 벽 머리 25.2 + 갓돌 25.6 + 녹슨 난간, 구멍 난 판 13 (철근·잔해), 빠진 갓돌 10, 물구멍·녹물. 윗면 32 폭은 **벽 뒤 8 폭 콘크리트 길 (z −1478..−1470.7, 24.7) + 그 뒤는 흙·풀**로 정함 (24_1·24_2 몸을 23.5 로 낮춤). 24_1 동쪽 끝면 (x 472) 도 같은 판. 난간은 대계단·램프 난간과 이어짐.
  - 작은 벽: `RoadEnds.옹벽_G` 5 (윗면은 **Workspace 바로 밑 쐐기 `Part` 3개를 따라 비스듬히** — 우리 스크립트 것이 아니라 사용자가 둔 것으로 보임, 지우지 말 것), `HillRoad.가장자리` 옹벽 35 (판·갓돌·물구멍) · 받침벽 124 · 방호벽 124 (텍스처).
  - 지형: 큰 벽 앞 두 칸, 옹벽_G 자리 칸, **24_2 앞 흙더미 (x 804..844, 높이 8) 는 벽 쪽만 비스듬히 깎음** (남쪽은 둑으로 남음, 벽을 따라 동쪽 빈 땅으로 걸어 들어갈 수 있음. 전에도 넘을 수 있었음), **언덕길 벽 앞으로 흘러나와 길을 덮던 흙 29곳** 깎음 (최대 4.1 → 0.1 이하). 언덕길 벽 뒤는 최대 7 쯤 낮아져 풀 비탈로 보임 (흙색 파트로 메워 보니 상자처럼 어색해 안 메움).
  - 벽에 박혀 있던 폐차 9대를 가까운 빈 자리로 (속성 `RW_OrigCF`): 224·169·081·129·237·113·172 는 0.5~4, 204 는 13, 151 은 19 스터드.
  - 뺀 것: `Town2_OverpassWest.교대` 날개벽 (고가의 일부).
  - 검사: 겹침(밖) 0, 겹침(안) 0, 뜬 조각 0, 길찾기 15곳 점프 없이 Success. 언덕길 폴더 안 35 는 원래 벽과 연석·차도가 닿던 자리. 언덕길1 길이 501 → 625 (흙을 타고 넘던 지름길이 없어짐). 되돌리기 → 다시 만들기 두 번 같은 결과. 화면 확인: 북쪽 길, 서쪽 모서리, 24_2, 대계단, 램프 입구, 절벽 계단, 언덕길.
  - GS 검사의 겹침(밖) 8, ER 검사의 겹침(밖) 2 는 옹벽 난간을 계단·램프 난간 기둥에 이은 자리 (정한 것). 그 밖에는 GS·CS·ER 검사 모두 전과 같음.
  - **다시 돌릴 때**: 램프(ER) 를 되돌리거나 다시 지으면 x 448..472 지형이 덮이니 그 뒤 RW 1 도 다시. 대계단(GS)·언덕길을 다시 지으면 RW 도 다시 (언덕길 벽 속성이 사라짐 → 그 전에 RW 0 먼저).
  - 함정: 지형을 쓴 뒤 레이는 다음 프레임부터 바뀜 (`task.wait`). 화면 확인은 `screen_capture` 의 `camera_position`·`look_at_position` 으로 (카메라 CFrame 만 바꾸면 각도가 어긋남).
- **⑦-15 동쪽 도로 램프 L0→L1 (2026-12-17 끝, place 저장(사용자) 대기)** — 블록아웃 쐐기 `오르내림.동쪽 도로 램프 L0→L1`·`동쪽 램프 참` 을 진짜 찻길 경사로로.
  - 스크립트 `scripts/town2_east_ramp.lua` (`_G.ER_STAGE` 0 되돌리기 / 1 만들기 / 2 검사). 에셋 **131854261923677** (`python scripts/upload_luau.py Town2EastRamp scripts/town2_east_ramp.lua` 로 같은 ID 갱신, 업로드 키 잘 됨) → Studio: `local m=game:GetService("InsertService"):LoadAsset(131854261923677); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.ER_STAGE=1; return loadstring(s)()`. Town2_Blockout 빌더는 안 고침.
  - 치움: 쐐기·참 → `ServerStorage.Town2_EastRamp_Bin` (ObjectValue `ER_Parent`), 지형 원본 `TB_Ramp` (코너 112,−1,−376). `동쪽 램프 포장` 은 제자리에 두고 폭만 32 → 29.3 (북쪽, 속성 `OrigSize`·`OrigCFrame`), 윗면 높이 그대로. `동쪽 램프 밑` 은 기초로 그대로. 벽에 묻히던 손상·풀 조각 9개는 z 로만 밀음 (속성 `ER_OrigCF`). 되돌리기(0) 로 쐐기·참·포장 폭·지형·O66 이 돌아오는 것 확인함.
  - **`town2_overpass_wrecks.lua`·`town2_overpass_place.lua` 를 다시 돌리려면 먼저 `ER_STAGE=0`** (쐐기를 이름으로 찾음), 끝나고 1 로 다시 지을 것.
  - 모양: 찻길 y = 0.6 + (x−472)/12, z −1497.3..−1468 → 참 x 760..800 (Asphalt 24.6). 북쪽 옹벽 z −1500..−1497.3 (8 간격 판, 가로 줄눈 13, 윗면 25.2 + 갓돌 + 난간), 남쪽 옹벽 판 + 가장자리 보 + 방호벽 2.5 (고가 방호벽 색 178,175,166) + 녹슨 난간, 참 동쪽 끝 방호벽, 참에 흰 선 3장. 입구 x 472..494 는 트고 `램프 입구 차도` 에서 비스듬한 아스팔트 이음 (12°) + 마감벽.
  - 낡음: 방호벽 뚫린 곳 3 (x 499..510 · 524.5..538 · 589..604 = 폐차 O65·O70·O67 이 들이받은 자리, 철근·떨어진 토막), 판 깨져 철근 드러난 곳 8, 갓돌 빠짐 3, 잔해 136, 풀 26.
  - **지형 함정**: 화면에 그려지는 절벽 면은 레이캐스트 면보다 3~4 더 부풀어 벽 앞으로 나옴 (레이 검사 0 인데 화면엔 바위가 보였음) → 벽 바로 뒤 한 칸(z −1504..−1500)과 옹벽24_1 속(x 464..468, 입구 쪽 x 448..468 z −1476..−1468)을 비우고, 빈 칸은 `뒤채움`·`보도 이음` (L1 보도와 같은 무늬, MaterialVariant 복사) 으로 메움. 지형은 꼭 화면으로도 볼 것.
  - **겹침 검사 함정**: Town2_Props 의 손상·풀·폐차 몸은 CanQuery 가 꺼져 `GetPartsInPart` 에 안 잡힘 → 스크립트의 `withQuery` 가 잠깐 켜고 봄.
  - 검사: 겹침(밖) 0 (차선 페인트·지형 제외, 입구 이음이 땅에 얇게 박히는 5 는 정한 것), 겹침(안) 0, 뜬 조각 0, 찻길 위 지형 0. 길찾기 (반지름 1.5, 점프 없음) L0 (462,−1436) ↔ 참 출구 (785,−1512) 359·358, ↔ L1 앞길 (700,−1536) 391·429 모두 Success, 램프로 지나감 ("벗어남" 은 점 높이 허용 1.5 를 조금 넘은 램프 위 점이거나 L1 앞길 점). 화면 확인함 (입구·북쪽 길·램프 위·참·L1 보도).
  - **얼룩 = 텍스처 (2026-12-17, 사용자 "얼룩 퀄리티를 높여줘")**: 네모 판 얼룩을 버리고 `scripts/wall_stain_textures.py` 로 물줄기를 계산해 만든 PNG 10장 (그룹 소유, 전부 승인, `exports/texture_ids.json` `WallStain`). `run_1..3` 흘러내린 자국 (72×24 스터드가 이어짐) 은 벽 판·방호벽·가장자리 보에 `Texture` 로 바로 입힘 (구멍 모양대로 잘림), `damp_1..3` 바닥 때·`rust_1..4` 녹물 (드러난 철근·물구멍·난간 기둥 밑) 은 투명한 얇은 판 (모델 `얼룩`, 충돌·쿼리 끔). `OffsetStudsU/V` 는 + 가 그림의 오른쪽·아래쪽에서 시작.
    - ~~대계단·절벽 계단은 아직 옛 네모 판 얼룩~~ → ⑦-16 에서 같은 텍스처로 바꿈.
  - **램프 몫 폐차 8대 중 3대 (O66·O71·O69)** 는 북쪽 길 보도에 램프 기울기 그대로 떠 있었음 (누가 옮겼는지 모름) → 사용자 "바닥에 앉혀" → 스크립트가 네 바퀴 밑 땅이 같은 높이인 가장 가까운 자리에 평평하게 앉힘 (O66 36° 3/3 · O71 4° 0/2 · O69 8° 3/3, 바퀴 밑 틈 0.00, 속성 `ER_OrigCF`).
- **⑦-14 중앙 대계단 L0→L1 (2026-12-16 끝, place 저장(사용자) 대기)** — 사용자 고름 (후보: 대계단 / 동쪽 도로 램프 / 기획 건물 / 새 길에 ⑦ 키트). 블록아웃 `오르내림.대계단 1·2`·`대계단 참 1·2`·`대계단 밑` (x −44..44, z −1468..−1532) 을 진짜 계단으로.
  - 스크립트 `scripts/town2_grand_stairs.lua` (`_G.GS_STAGE` 1 만들기 / 2 검사). 에셋 **124216173122573** (`python scripts/upload_luau.py Town2GrandStairs scripts/town2_grand_stairs.lua` 로 같은 ID 갱신) → Studio: `local m=game:GetService("InsertService"):LoadAsset(124216173122573); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.GS_STAGE=1; return loadstring(s)()`. Town2_Blockout 은 안 고침.
  - 블록아웃 5파트 → `ServerStorage.Town2_GrandStairs_Bin` (속성 From + ObjectValue `GS_Parent`), 위 소품 0. 지형 원본 `TB_Corridor` (셀 코너 −12,0,−383 → `PasteRegion`). 다시 돌리면 Bin·지형 되돌린 뒤 새로.
  - 모양: s = z −1468 에서 북쪽 거리. 줄1 단 1..14 (디딤 1.2) → 가운데 참 s 16.8..30 (12.6) → 줄2 단 16..29 → 위 참 s 46.8..52 (24.6) → **차도 메움** s 52..64 (z −1520..−1532, Asphalt 62,62,64, 24.5..24.6 — 차도_0·_1 은 −1520, 차도_2 는 −1532 부터라 비어 있던 자리). 단 높이 0.8 ×30 (0.6 → 24.6, 약 34°). 디딤판 0.3 (앞코 0.2), 밑 콘크리트 몸체 (126,121,112), 디딤판 138,135,128.
  - 옆벽 x ±40.5..44 (두께 3.5, 옹벽24 색 140,134,124), 높이 0→25.2 + 갓돌 25.2..25.6 (토막, 1토막 빠져 계단 위에 떨어짐) + 녹슨 난간 (x ±42.25, 3.4 간격). 가운데 손잡이 2줄 x ±14.4 (줄마다 한 단 건너 기둥). 가운데 참 화단 (x −7..7, 흙만, 동쪽 테두리 깨짐·흙 흘러나옴), 꺼진 가로등 2 (`Town2_Props.StreetFurniture.StreetLamp` x 65 것 복제, x ±36.5, 동쪽 것 살짝 기욺, Light 끔).
  - 낡음: 줄1 동쪽 칸 구덩이 (x 20.8..30.2, 단 6..9, 몸체 1.5~2.3 꺼짐, 철근·잔해 8), 앞코 깨짐 16, 갈라진 판 18, 빗물 얼룩 28 (서로 안 겹치게), 벽 밑·계단 위 잔해 21.
  - **지형 함정**: 블록아웃 칸 안에 절벽 지형이 있었고, 비워도 꽉 찬 옆 칸(x ±44..48) 표면이 빈 칸 쪽으로 x ±40.7 까지 부풀어 나옴 → 계단 칸 (x −44..44, y 0..28, z −1532..−1468) 만 비우고 **옆벽 안쪽 면을 ±40.5 로** 해서 덮음. 벽 뒤 칸까지 비우면 L1 땅 (z −1500..−1504 옆) 에 구멍이 나서 안 함.
  - 검사 (GS_STAGE 2): **겹침(밖) 0** (지형·잔해띠 제외), 기존 묻힘 9 (위 참·차도 메움에 원래 0.1~1 묻혀 있던 OverpassRamps 잔해·매달린 칸 철근·내려앉은 칸 잔해 — 블록아웃 때도 같음), 겹침(안) 0, 가로등 겹침 0, **뜬 조각 0** (자기 + 위 참 둘레 다른 잔해·소품 — 위에서 쏘는 레이로 판정. 밑에서 쏘면 묻힌 조각을 뜬 것으로 잘못 봄), 디딤판 위 지형 0, 옆벽 안 지형 0, **단 높이 최대 0.86** (금 내려앉음 포함, x −28.1/6.3/36.9). 길찾기 (반지름 1.5, 점프 없음) L0 (0,3,−1458) ↔ 위 참 길이 72, → 서쪽·동쪽 L1 보도 99·104, 동쪽 보도 → 가운데 참 93, **모두 Success, 바깥(램프·비탈로 돌아감) 점 0**.
  - 화면 확인함 (L0 남쪽 큰길에서).
  - 아직 안 한 것: ⑦ 풀·이끼 키트 안 깔림. 남은 블록아웃: ~~동쪽 도로 램프 L0→L1~~ (⑦-15 로 끝남. 차선·손상 키트는 ⑦-8 때 이미 있었음), 기획 건물 6채 (반투명 상자).
- **⑦-13 절벽 지그재그 계단 L1→L2 (2026-12-16 끝, place 저장(사용자) 대기)** — 사용자 "아직 안 만든 계단" 중 절벽 지그재그 계단 고름. 블록아웃 덩어리(`오르내림.절벽계단 0..3`·`높은참0..3`·`밑1..3`)를 진짜 계단으로.
  - 스크립트 `scripts/town2_cliff_stairs.lua` (`_G.CS_STAGE` 1 만들기 / 2 검사). 에셋 **72244487856962** (`python scripts/upload_luau.py Town2CliffStairs scripts/town2_cliff_stairs.lua` 로 같은 ID 갱신) → Studio: `local m=game:GetService("InsertService"):LoadAsset(72244487856962); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.CS_STAGE=1; return loadstring(s)()`. Town2_Blockout 은 안 고침.
  - 블록아웃 11파트 → `ServerStorage.Town2_CliffStairs_Bin` (속성 From + ObjectValue `CS_Parent`), 그 위 Town2_Props 소품도 같이 옮기게 짰음(실제 0). 다시 돌리면 Bin 을 제자리로 돌린 뒤 새로.
  - 자리: 띠 k = z [zA−15, zA], zA = −1880−15k, 띠마다 20 오름. k 짝수 동쪽으로 오름(낮은 참 x −68..−56, 높은 참 56..68), 홀수 서쪽으로. 지형은 x −68..68 z −1880..−1940 이 24.5 까지 비어 있고 양옆·북쪽이 절벽 (ReadVoxels 확인) → 지형 안 건드림.
  - 한 줄(x −56..56, 112): 처음 평지 6 → [5단(디딤 2.8) → 참 11]×4 → 5단 → 끝 평지 6. 25단, 단 높이 0.8 (띠0 은 입구 포장 0.3 위에서 시작해 0.788). 띠 1~3 밑은 콘크리트 몸체(24.5→h0−0.3, 절벽 파낸 옹벽), 디딤판 0.3 (앞코 0.2), 남쪽 가장자리 연석 0.6 (맵 난간 색 178,175,166) + 녹슨 난간(CorrodedMetal 74,57,47, 기둥 3.4 간격·손잡이·중간대). 꺾음 참은 열어 둠. 출구 = 띠3 높은 참 (−68..−56, 104.5) → 북쪽 지형 → 전망대. L2 절벽 위 가장자리(z −1941, x −55..67)에 연석+난간.
  - 낡음: 띠마다 남쪽 가장자리 한 구간(14~20) 무너짐 — 폭 3.5~5.5 빠짐, 연석·난간 없음, 무너진 면 철근, 떨어진 덩어리 5 (띠0 은 L1 땅, 그 밖은 파인 자리). 난간 기둥 빠짐(밑동만)·바깥으로 휨·손잡이 끊겨 처짐, 디딤판 갈라짐(금 0.12, 한쪽 0.06 내려앉음)·앞코 깨짐·색 얼룩, 높은 참 절벽 쪽 구석에 바위(Rock) 2~3, 북쪽 벽 밑 잔해, 남쪽 벽면 세로 빗물 얼룩. 걷는 폭은 늘 9.5 이상. 색: 벽 112,108,100 / 디딤판 138,135,128 (Concrete).
  - 검사 (CS_STAGE 2): **겹침(밖) 0** (지형·잔해띠 제외), 겹침(안) 0 (난간·철근 제외), **뜬 조각 0** (가장 낮은 꼭짓점 밑 0.25), **단 높이 최대 0.86** (금 내려앉음 포함), 디딤판 위 지형 1점 (띠1 꺾음 참 동쪽 끝 x 67.4 z −1909 위 1.5 에 절벽 지형 혹 — 벽 0.6 안쪽이라 그대로 둠). 길찾기(반지름 1.5, 점프 없음) L1 (−62,27,−1870) → 띠0·1·2 높은 참 → **L2 전망대 앞 (−62,107,−1947) Success 길이 504, 점 전부 x ±74·z −1866..−1952 안 (언덕길로 안 돌아감), 내려가기도 Success 501**.
  - 화면 확인함 (L1 남서쪽에서 전체, 띠1 위).
  - 아직 안 한 것: 계단 위 가로등·표지 없음. ⑦ 풀·이끼 키트 안 깔림. 원하면 무너진 구간 수·폭 조절은 스크립트 `zone`·`cut`.
- **⑦-12 고가 끊긴 끝 무너뜨림 + 경사로 (2026-12-16 끝, place 저장(사용자) 대기)** — 사용자 "다른 고가 지금 그냥 직선으로 뚝 끊겨있어, 고가 걸어서 올라갈 수 있게 무너뜨려줘".
  - 스크립트 `scripts/town2_overpass_ramps.lua` (`_G.ORP_STAGE` 1 만들기 / 2 겹침·길찾기 검사). 에셋 **133451012756514** (`python scripts/upload_luau.py Town2OverpassRamps scripts/town2_overpass_ramps.lua` 로 같은 ID 갱신) → Studio: `local m=game:GetService("InsertService"):LoadAsset(133451012756514); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); _G.ORP_STAGE=1; return loadstring(s)()`. Town2_Blockout 은 안 고침.
  - 출력 `Workspace.Town2_OverpassRamps`. 원래 `큰길 고가 떨어진 칸`·`동쪽 고가 떨어진 칸`·`L1 고가 내려앉은 칸`×2 와, 새 조각에 겹친 블록아웃 잔해·끊긴 면 철근 파트(합 68) → `ServerStorage.Town2_OverpassRamps_Bin` (속성 From + ObjectValue `ORP_Parent`). 다시 돌리면 Bin 을 제자리로 돌린 뒤 새로 만듦.
  - 바꾼 끝 5곳 (윗면 끝은 띠마다 길이 다른 연장 띠 + 철근, 거더 밑 모서리를 축으로 꺾인 매달린 조각):
    | 끝 | 경사로 | 나머지 |
    |---|---|---|
    | 큰길 고가 서쪽 끝 x 228 (40.5) | **남쪽 반** 2띠 z −1161..−1169.4 (경첩 x 228) · −1169.7..−1180 (경첩 x 225.4), 28°, 발치 x ≈ 151 (큰길 차도 0.6) | 북쪽 반 연장 3띠 + 매달림 2, 떨어진 조각 1 |
    | 동쪽 고가 북쪽 끝 z −905 (40.5) | **동쪽 반** 2띠 x 841.2..849.4 (경첩 z −903.2) · 849.7..860 (경첩 −905), 28°, 발치 z ≈ −826 (지형 0.5) | 서쪽 반 연장 3띠 + 매달림 2, 떨어진 조각 2 |
    | L1 내려앉은 칸 동쪽 면 x 56 (68.5) | **북쪽 반** 2띠 z −1537.2..−1545.4 (28°) · −1545.7..−1551.8 (26.5°), 발치 x ≈ −27/−31 (L1 앞길 24.6). 방호벽 띠(−1552..−1556)는 광장 연석(z −1552.5) 때문에 따로 매달림 | 남쪽 반 연장 3띠 + 매달림 2 |
    | L1 내려앉은 칸 서쪽 면 x −56 | — | 남쪽 반 긴 칸이 땅까지 매달림(66°, 발치 x ≈ −33), 북쪽 반 짧게 매달림 2 (경사로 발치 앞 비움) |
    | L1 고가 서쪽 끝 x −446 | — | 연장 5띠 + 매달림 3 |
  - 경사로 만듦: 경첩에서 윗면 틈 0.8 (단차 0), 거더는 위쪽(데크·머리보 밖)·아래쪽(땅 위)에서 끊김, 윗판 끝 앞에 **발치 쐐기**(18°, 방호벽 쪽 1.9 뺌). 윗판 Asphalt (62,62,64), 떨어진 조각 Concrete.
  - 검사: 겹침 0 (건물·소품·길·언덕길·OverpassWest·RoadEnds 포함, 자기들끼리 0). 길찾기(반지름 1.5, 점프 없음) 경사로 6띠 땅→데크·데크→땅 Success (경로 길이 109~121 = 경사로로 감), L1 앞길→언덕길→L2 Success, 큰길 고가 밑 동서 Success, 대계단 위→L1 고가 밑 북쪽 Success. 윗면 레이 단면: 판 28°, 쐐기 18°, 끊김 없음.
  - 화면 확인함 (큰길 경사로 옆, L1 가운데).
  - **고침 (같은 날, 사용자 "왜 차선이 공중에 떠있어")**: Bin 으로 옮긴 원래 떨어진·내려앉은 칸 윗면에 붙어 있던 차선 `Town2_Props.RoadPaint` 88장이 공중에 남아 있었음 → 스크립트가 칸을 옮기기 전에 그 윗면에 놓인 소품(밑으로 레이가 칸에 맞는 것)도 같은 Bin 으로 옮김. 검사 2단계에 "뜬 차선·바닥 소품"(RoadPaint·Overpass7·Puddles11·RoadDamage4, 끝 5곳 둘레) 추가 → 0. Bin = RoadPaint 88 + 블록아웃 68. 새 경사로 위엔 차선 없음.
- **⑦-11 서쪽 언덕길 + 무너진 고가 (2026-12-16 시작)** — 사용자: "안 만들어진 도로들, 무너진 고가도로부터" → 조사: 계획(`town2_layout.py` LINKS "서쪽 언덕길 L1→L2")만 있고 풀 비탈뿐이던 서쪽 언덕(x −900..−700, z −1730..−1895, y 24→104) + L1·L2 연결이 없던 길. 사용자 고름 **"서쪽 언덕길 + 무너진 고가"**. 한 세션에 하나: ① 언덕길 (끝) → ② 무너진 고가 (끝).
  - **① 언덕길 — 끝 (2026-12-16)**: `scripts/town2_hill_road.lua` (`_G.HR_STAGE` 1 만들기 / 2 겹침·지형·길찾기 검사). 올린 에셋 **107024733979492** (`python scripts/upload_luau.py Town2HillRoad scripts/town2_hill_road.lua` 로 같은 ID 갱신) → Studio: `_G.HR_STAGE=1; local m=game:GetService("InsertService"):LoadAsset(107024733979492); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()`. 다시 돌리면 자기 폴더 지우고 지형 원본을 먼저 되돌린 뒤 새로 깎음. Town2_Blockout 은 안 건드림.
    - 경로 (중심선, 폭 20, Asphalt 62,62,64, 두께 1.2, 가운데 노란 점선): **시작** (−490,−1566) = L1 앞길 서쪽 끝 C 잔해 뒤 흙더미(x −480..−494, 꼭대기 27.9) 속 → 판 끝 묻힘, 걸어서 흙더미 넘어 들어감(C 막음은 그대로) → 서쪽 (−640,−1566) (버스 차고지 북쪽 z −1552 와 4 띄움) → 북쪽 x −660 (CC 건물 x −710·MedTent x −635 사이) → (−680,−1756) 에서 **오르막 시작** → 1단 z −1756 서쪽 x −860 → 서쪽 머리핀(중심 −860,−1776 r20) → 2단 z −1796 동쪽 x −740 → 동쪽 머리핀(−740,−1816) → 3단 z −1836 → 서쪽 머리핀(−860,−1856) → 4단 z −1876 → 북쪽·동쪽 꺾음(−740,−1896 / −700,−1896 r20) → (−700,−1916) **오르막 끝 y 104.6** (오르막 791, 경사 10.1%) → L2 동쪽 z −1916 (묘지 북쪽) x −334 → 남쪽 x −314 (묘지 x −339·빌라 잔해 띠 x −300 사이) → 동쪽 z −2080 → L2 길 차도 서쪽 끝 x −40 에 붙음 (x −160..−100 에서 폭 20→32 넓힘, 야영지 Camp15·바리케이드 D 가 넓힌 칸 위에 그대로 — 판 윗면 104.6 = L2 길 차도).
    - 가장자리: 지형이 길보다 1.5 넘게 높으면 수직 **옹벽** 35 (최대 14, 동쪽 머리핀·단 사이), 낮으면 **방호벽**(높이 3) 124 + 밑 **받침벽**(최대 6), 나머지 **연석** 193. x > −66 (바리케이드 자리)·첫 칸은 가장자리 없음.
    - 지형: 언덕 구역 셀 x −908..−688 z −1932..−1732 y 16..140 에서 길 밑을 판 밑면에 맞추고, 길 밖은 기울기 1.5 한계로 깎고 채움 (1730 기둥 바뀜, 가파르게 바뀐 곳 Rock, 나머지 Ground). L2 구간은 길 윗면 위 둔덕(묘지 쪽 0.1~0.5)만 걷어냄. 원본: `ServerStorage.Town2_HillRoad_Bin.TB_Hill`·`TB_L2` (속성 Corner = 셀 좌표 → `Terrain:PasteRegion(tr, Vector3int16.new(Corner), true)`).
    - 치운 소품 0 (처음 실행 때 Abandoned16 3개를 잘못 치웠다가 제자리로 돌림, 필터 x < −42 로 고침).
    - 검사 (HR_STAGE 2): **겹침 0** (판·벽 vs 다른 것), 판 위를 지형이 덮음 0, 판 밑 빔 0. 길찾기(반지름 1.5, 점프 없음) L1 앞길→2단, L1 앞길→L2 위, L2 위→야영지 앞, 야영지 앞→L2 길(바리케이드 너머) **모두 통과**.
    - 아직 안 한 것: ⑦ 손상·풀·폐차·차선 키트는 이 길에 안 깔림 (땅 스크립트들은 `Town2_Blockout.길` 만 봄). 가로등 없음. 원하면 나중에 범위 지정해 돌리기.
  - **② 무너진 고가 — 끝 (2026-12-16)**: `scripts/town2_overpass_west.lua` (`_G.OW_STAGE` 1 만들기 / 2 겹침·길찾기 검사). 올린 에셋 **126956385271704** (`python scripts/upload_luau.py Town2OverpassWest scripts/town2_overpass_west.lua` 로 같은 ID 갱신) → Studio: `_G.OW_STAGE=1; local m=game:GetService("InsertService"):LoadAsset(126956385271704); local s=m:FindFirstChildWhichIsA("StringValue",true).Value; m:Destroy(); return loadstring(s)()`. 다시 돌리면 자기 폴더 지우고 Bin 의 연석을 제자리로 돌린 뒤 새로 만듦. Town2_Blockout 은 복제만 (L1 데크 x −408 칸 10파트·교각 x −440 9파트·끊긴 면 철근·잔해).
    - 원래 줄: L1 끊긴 끝 (−446, 68.55, −1536) → 곡선 r94 (중심 −446,−1630) → x −540 줄 북쪽 → z −1905 에서 언덕길 L2 구간과 T 자 (윗면 104.5). 데크 윗면 `topAt(z) = 68.55 + 0.0851·(147.65 + (−1630 − z))` (경사 8.5%).
    - 남은 것 (`Town2_OverpassWest` 모델, 2026-12-16 사용자 "너무 일직선으로 무너져 있다" → 다시 짬): **교대** (몸체 40×~50×18 z −1906..−1888, 날개벽 2, 받침 2) · **외팔 칸** z −1905.. (서 있음, Asphalt) — 가로 3띠로 갈라 끝 길이 다름 (52 / 43.5 / 47.5) + 띠마다 끝 철근 + **매달린 조각** (가장 긴 띠 끝에서 68° 꺾여 철근에 걸림) · **교각 A** z −1655 + 위에 **걸친 상판 토막** (두 띠, 기울어 얹힘, Asphalt) · **교각 B** z −1725 동쪽으로 5° 기움, 서쪽 머리보 끝·쐐기가 떨어져 서쪽 땅에 (`교각 B 떨어진 머리보`) · **부러진 교각 C** z −1783 밑동 + 윗부분 동쪽으로 쓰러짐 (yaw −16°) · **F2** B–C 사이 C 밑동에 걸친 칸, 세로로 갈라진 두 띠·끝 들쭉날쭉 · **떨어진 조각 7** — `frag()` 가 데크를 가로 띠(|z|≤12 에서만 자름 → 쐐기·방호벽 안 잘림)로 잘라 만들고, `placeFrag()` 가 구역 안에서 자리·방향·기울기를 뽑아 실제 모양 겹침(GetPartsInPart) 없을 때까지 최대 200번 다시 뽑음: F0a·F0b (구역 Z0 약국 동쪽 x −538..−482 z −1632..−1579), F1a·F1b (Z1 A–B 사이 x −560..−500), F1c (Z3 약국 북쪽), F2c·F0c 뒤집힘 (Z2 B–C 동쪽). 들린 끝 밑은 `propUp()` 받침 잔해 · **잔해 129** (겹치면 다시 뽑음) + 땅에 흩어진 철근 토막 14.
    - 곡선 칸 중 차고지·L1 앞길 위 부분: 기존 RoadEnds C 판·잔해가 그 칸으로 보고 **차고지 지붕엔 안 떨어뜨림** (데크가 지붕과 겹치는 곳이 x −486..−510 쪽 작은 귀퉁이뿐이라). 원하면 나중에 추가.
    - T 자 입구: 언덕길 남쪽 **연석 2개 (x −545.9·−526.6, z −1905.5) → `ServerStorage.Town2_OverpassWest_Bin`** (속성 OW_From). ⚠ 언덕길 스크립트를 다시 돌리면 연석이 다시 생기니 이 스크립트도 다시 돌릴 것. 외팔 칸 끝은 막지 않음 (걸어가면 ~70 아래로 떨어짐).
    - 검사 (OW_STAGE 2): **겹침 0** (지형·땅 자갈판 `잔해띠` 0.2 제외 — 위에 놓인 것은 겹침 아님). 자기들끼리는 얹힌 것만 닿음 (F2↔C 밑동, 매달린 조각↔외팔 칸, 걸친 토막↔교각 A — 의도). 화면 확인함 (서쪽 위·외팔 칸 끝). 길찾기 (반지름 1.5, 점프 없음) L1 앞길→언덕길→L2 위, L2 위→야영지 앞, L2 위→외팔 칸 위, L1 앞길→약국·의료텐트 사이, L1 앞길→복도(F1·F2 옆) **모두 통과**.
    - 함정: Instance.new 로 만든 Model 의 `GetBoundingBox` 는 피벗(첫 파트) 방향 기준이라 기운 조각 높이가 틀림 → 꼭짓점으로 직접 잼 (`settle`).
    - 아직 안 한 것: ⑦ 손상·풀·차선 키트·폐차는 이 고가에 안 깔림. 외팔 칸 위 가로등 없음.


## 0-20. 상가맵(상점 지구 place) 도로에 Town2 도로 키트 깔기 (2026-12-15, **전체 깔기 끝 — place 저장은 사용자**)
- 사용자 요청: "상가맵에도 TOWN 에 추가한 것과 똑같이 도로에 메시 추가". 범위 = **도로 키트 전부** (Kit1 포트홀·맨홀 · Kit2 배수구·자갈·파편 · Kit4 실사 거북등 균열 · Kit6 닳은 차선 · Kit10 틈 풀 · Kit11 물웅덩이). 보도 키트(Kit5·7·8)·폐차는 요청 밖 — 하려면 따로 묻기.
- 상가 place = Studio 이름 "상점 지구" **placeId 76856589378956** (마을 82342558870429·신이 머물렀다 133122559439695 와 같은 universe, Studio 3개가 같이 열려 있었음 → studio_id 꼭 확인).
- 상가 도로 구조 (조사): `Workspace.Map.road` 모델 32 (Road_4Lane·Road_4Lane2·Intersection_4Lane_T/Corner·Road_2Lane_Curve15, 일부 15° 돌아감). 차도 = Asphalt 파트 `Road` (MV `Road_AsphaltOld1` 150,150,154, 윗면 **191.5**), 연석 `Curb` (Concrete, 윗면 192.5, 안쪽 면 = 차도 폭 54 의 ±27), 보도 `Map.walk` (PavingStones083, 192.5). 페인트 = 모델마다 `SurfaceWear.CenterDash`·`SideLineWorn` (205,200,186, 투명 0.07~0.4, 이미 조각남), 교차로 `StopLine` (투명 Part + Texture 0.51), 커브 `Dressing.CenterDash`·`SideLine` MeshPart. 긴 `SideLine` Part 는 투명 1 + Texture 투명 1 = 안 보임 → 안 건드림. 가장자리 선이 연석에서 0.2 (마을은 1.2~1.8) → 배수구는 선 위에 얹힘 (표시 검사 안 함). 길 위 소품·폐차 없음 (CanQuery 켜고 확인). `Map.Boundary.Avenues` (벽 밖 길)는 자체 포트홀·균열·낙엽이 이미 있음 → 대상 아님. 상가 고유 키트 `ShopRoadKit` 손 안 댐.
- **스크립트 `scripts/shop_road_place.lua`** (6 키트 한 파일, 마을 스크립트 규칙 그대로·길 찾기만 상가용: 길 = 모델의 Road 파트들로 방향·길이·폭 계산, CLIP = 월드 상자). 맨 위 `assert(game.PlaceId == 76856589378956)`. 키트는 없으면 `InsertService:LoadAsset` 으로 `ServerStorage.Assets.RoadDamage/RoadDamage2/RoadDamage4/RoadPaint6/Kit10/Kit11` 에 만듦 (Kit10 피벗·크기, Kit11 크기·재질은 마을 Assets 에서 읽어 표로 넣음, Sap_* 지움). 실행 중 CanQuery 꺼진 파트(약 7천)를 켰다가 pcall 뒤 꼭 되돌림 (결과에 "남음 0" 확인).
  - 실행: `python scripts/upload_luau.py ShopRoadPlace scripts/shop_road_place.lua` (에셋 **116871470839142**) → execute_luau:
    `_G.SR = { KITS = {"RD1","RD2","RD4","RP6","NP10","PD11"}, CLIP = {x0=..,x1=..,z0=..,z1=..} }` + `LoadAsset(116871470839142)` 의 StringValue 를 `loadstring`. CLIP nil = 전체. `UNDO = true` = KITS 결과 지우고 페인트 되돌림. 순서는 꼭 RD1→RD2→RD4→RP6→NP10→PD11 (뒤가 앞 결과를 피함).
  - 결과 `Workspace.ShopRoadProps.<RoadDamage|RoadDamage2|RoadDamage4|RoadPaint|Nature10|Puddles11>`, 원래 페인트 `ServerStorage.Shop_PaintReplaced` (ObjectValue OrigParent).
  - 맵 결: 마을 색 그대로면 포트홀·배수구 테두리가 밝은 갈색 띠로 튐 → 상가 사본 Kit1·Kit2 SA.Color **(0.74, 0.76, 0.86)** (`SHOP_TINT`, 화면 확인함). 차선 판 색 = 상가 원래 페인트 205,200,186, 판 투명 = 원래 조각 투명 × 0.5 (최대 0.3). 균열·풀·웅덩이는 그대로 잘 어울림.
- **시험 배치 (2026-12-15)**: 길 `Road_4Lane` 가운데 (5068, 506), 길이 489, CLIP `{x0=5040,x1=5096,z0=262,z1=751}`. 포트홀 28·맨홀 9 · 배수구 10·자갈 5·파편 6 · 거북등 51 · 차선 원래 71 → 판 104 · 풀 122 (균열 77, 연석 밑 45) · 웅덩이 37 (도랑 18, 차도 19). 처음엔 도랑 웅덩이 0 — 투명 SideLine(윗면 +0.05)이 레이를 먼저 맞아서 → 레이 대상에서 투명 파트 뺌.
- **사용자 수정 1 (2026-12-15)**: ① "물 고인 건 3배 크게, 그만큼 개수 줄여" → PD11 `S = 3` (가로·세로 3배, 예 Gutter_B 49.8×8), MAX 37·MAX_GUT 25·P_GUT 0.35·P_GUT_DRAIN 0.5·LANE_PER_1000 0.8 (큰 웅덩이가 더 막혀 확률은 덜 줄임) → 시험 길 37 → **10** (도랑 7, 차도 3). ② "지워진 듯한 차선 어디 갔어" → 원인: 상가 `SideLineWorn` 이 이미 조각나 있는데 조각마다 닳은 판을 씌우고 투명까지 이어받아 가장자리 선이 거의 안 보였음. → RP6: SideLineWorn 은 판 없이 `Shop_PaintReplaced` 로 치우고, 같은 모델의 길이 전체 `SideLine`(투명 Part, 가운데 ±26.55) 자리에 **이어진 닳은 선** (폭 0.5, 마을 Kit6 와 같은 모양), 판 투명 0. 시험 길: 원래 71 → 판 107 (점선 25 + 가장자리 선 2줄). 화면 확인: 양쪽 가장자리 선 보임. 버그 고침: 되돌린 원래 페인트를 다시 모으도록 (안 그러면 두 번째 실행에 판 0).
  - "차": 상가 안쪽 길(`Map.road`)엔 처음부터 차가 없었음 (차는 벽 밖 Avenues·검문소에만, 그대로). 마을의 폐차(Wrecks)는 이번 범위 밖 → 넣을지 사용자에게 물음.
- **사용자 수정 2 (2026-12-15)**: ① "차선 너무 짧게 끊어져" → 상가 가운데 점선(SurfaceWear.CenterDash 5~7, 군데군데 빠짐)도 판 없이 `Shop_PaintReplaced` 로 치우고, 같은 줄(모델 축 기준 옆 위치로 묶음, 조각 3개 이상인 줄)에 **길이 10 점선을 22 간격**으로 길 전체에 고르게 (Kit6 Dash10). 마을은 5.9 / 17.9. 시험 길 점선 22개. ② "폐차 넣어" → 마을 폐차 키트를 상가로: **`scripts/shop_wrecks_setup.lua`** (town2_wrecks_setup 복사 + 세단·해치백 원본도 LoadAsset, 에셋 89444876728018 로 올려 loadstring) → `ServerStorage.Assets.Wrecks` 원본 12 + 변형 28. 배치는 `shop_road_place.lua` 의 **`WR`** (town2_wrecks_place 의 길 위 무리 방식: jam·crash·curb·single, 녹 6·찌 3·불 1, 같은 변형 60·같은 차종 25 안 이웃 피함, 겹치면 옆으로 0.75 씩 ±3, 교차로는 single 만, `CFG.WR_KEEP` 기본 1.0). **KITS 맨 앞에 WR** (뒤 키트가 폐차를 피함; NP10·PD11 상자 목록에 Wrecks 추가). 시험 길: 폐차 9 (녹 4·찌 4·불 1), 포트홀 21·맨홀 7, 배수구 9·자갈 4·파편 1, 거북등 35, 차선 판 104, 풀 110, 웅덩이 6 (폐차가 자리를 차지해 PD11 확률 P_GUT 0.5·0.7·LANE 1.3 으로 올림). 화면 확인함.
- **사용자 수정 3 (2026-12-15)**: "중앙에 흰 선 빼고 노란 실선으로" → 위 ① 의 길이 10 흰 점선 대신, 같은 줄에 길 전체 길이(모델 길이 − 1) **노란 실선** (닳은 실선 판 EndS/Mid/EndE, 폭 0.5, 바랜 노랑 212,166,56 = 마을 Kit6 TINT_Y, `tile(..., tint)` 인자 추가, SrcName `CenterYellow`). 가장자리 선은 흰색 그대로. 시험 길 판 123 (흰 가장자리 82 + 노란 가운데 41). 화면 확인함.
- **전체 깔기 (2026-12-15, 사용자 "전체 깔기")**: 시험 결과 UNDO 후 CLIP nil 로 3번 나눠 실행 (WR → RD1·RD2·RD4 → RP6·NP10·PD11). 결과: 폐차 **143** (녹 84·찌 44·불 15) · 포트홀 450·맨홀 84 · 배수구 80·자갈 65·파편 54 · 거북등 628 · 원래 페인트 909 → 판 1515 (흰 가장자리 실선 38줄, 노란 가운데 실선 21줄, 정지선 17) · 풀 **525** (균열 330, 연석 밑 195) · 웅덩이 **37** (도랑 25, 차도 12, MAX 37 상한). CanQuery 되돌림 남음 0.
  - 고친 것: 풀 상한 400 을 균열(628)이 다 써 연석 밑 0 → `CRACK_MAX 330` + `MAX_GRASS 600`, 균열 순서 섞음 (길마다 고르게).
  - 본 것 (안 건드림): 교차로 (5068, 207) 등에 원래 지형 Grass 가 도로 위로 키 큰 누런 풀로 솟아 있음 (Terrain 장식) — 폐차가 그 풀 속에 서 있음. 지우려면 따로 묻기.
- **사용자 수정 4 (2026-12-16)**: "자동차 20대 늘리고 완전 랜덤, 길에도 좀 침범하고 정신없게" → 새 키트 **WX** (`runWX`, `_G.SR = { KITS = {"WX"} }`). WR 결과(Wrecks 폴더)에 **20대 더함** (속성 `Chaos`=true, 이름 `X01_…`; 다시 돌리면 Chaos 만 지우고 새로, UNDO 도 Chaos 만). 길 면적 비례로 아무 길·교차로에, 방향 0~360° 아무렇게나. 35% 는 연석 걸침: 길 방향 ±15°, 차 가운데를 연석 면 ±1.5 에 → 한쪽 바퀴만 보도 위, 네 바퀴 자리 높이로 평면 맞춰 옆으로 기욺 (비스듬히 계단 밟아 평면 안 되면 버림). 건물·소품·다른 차와는 안 겹침, 같은 변형 60·같은 종류 20 안 띄움, 차 간 13. 차 밑 풀 지움. 옵션 `WX_N`(기본 20)·`WX_SEED`. 결과: 20대 (연석 걸침 5), 바퀴 자리 바닥-땅 차이 0. 화면 확인함. 폐차 합계 163.
- **사용자 수정 5 (2026-12-16)**: "고르게 분포, 어딘가 빈 느낌 안 들게" → WX 자리 고르기를 **가장 빈 곳부터**로 바꿈: 길 가운데 줄 10 마다 표본, 매번 가장 가까운 차가 제일 먼 표본 근처(±8)에 놓음 (가로·방향·연석 걸침은 그대로 랜덤). 빈 거리 `WX_GAP`(기본 38) 안으로 다 메우고 `WX_N`(20) 대 이상이면 끝, 상한 `WX_MAX` 60, 한 표본 6번 실패면 버림. 재기 전: WR 무리 사이 빈 표본 105/730 (가장 빈 길 = 시험 길 Road_4Lane 5068,506 의 26/47). 결과: WX **59대** (연석 걸침 6), 폐차 합계 **202**, 남은 최대 빈 거리 약 45. 마지막 실행은 `WX_GAP = 45`. 화면 확인함.
- **사용자 수정 6 (2026-12-16)**: "한쪽 차선에만 몰려 있고 비어 보임, 차 추가" → WX 표본을 **양쪽 차선 줄(±폭/4)** 에 따로 두고, 차는 그 차선 줄 ±6 안 (연석 걸침 30% 는 그 쪽 연석). 기본값 `WX_GAP 28`, `WX_MAX 220`. 결과: WX **215대** (연석 걸침 39), 폐차 합계 **358대** (파트 5008), 차선 줄마다 남은 최대 빈 거리 28. 화면 확인함 (양쪽 차선 다 참). 너무 많으면 `WX_GAP` 을 올려 다시 돌리면 됨 (36 → 122대, 45 → 59대).
- **가로등 (2026-12-24, 사용자 "상가맵 가로등 없으면 도시맵 보고 가져와서")**: 상가 바깥 거리에 가로등 0개 확인 (가게 안 전등만) → 도시 place **city 76001235376585** 의 `PlazaDressing.Street` `StreetLamp`(메시 125610860536366, 5.72×19.35×1.2)·`StreetLampFallen`(126216109264023, 19.16×5.29×2.66) 을 같은 메시·같은 철 SA (Color 80247272746742 · Normal 140329234504607 · Roughness 132457993464336, Metalness 없음, Overlay) 로 `ServerStorage.Assets.StreetLamps` 에 만듦 (`CreateMeshPartAsync`). 도시처럼 빛 없음(꺼진 가로등).
  - 스크립트 `scripts/shop_lamp_place.lua` (에셋 **89571996809765**, LoadAsset + loadstring, 약 2초). `_G.SL = nil` 전체 · `{CLIP=…}` 일부 · `{UNDO=true}` 지움. 결과 `Workspace.ShopRoadProps.StreetLamps` 모델 **134** = 선 것 89 · 3~12° 기운 것 42 · 쓰러진 것 3 (속성 `LampKind`).
  - 규칙: `Map.road` 의 Road_4Lane 연석마다, 바깥이 보도인 쪽만 (맵 벽 쪽·교차로·커브 없음). 기둥 = 연석 바깥 1.7~2.1, 팔 = 차도 쪽 (**도시 원본은 팔이 보도 쪽** — Town2 처럼 차도 쪽으로 바꿈). 간격 40~70, 최소 38. 탈출구 판·스폰·가게 문 앞·나무 줄기·덤불·폐차·건물 피함, 나뭇잎에 묻히는 자리 안 씀. CanQuery 꺼진 파트는 속성을 안 건드리고 상자로 검사.
  - 확인: 겹침 0 (맵 벽·검문소 `Map.Boundary` 도 따로 검사해 0), 땅에서 뜬 것 0, 팔이 차도 밖인 것 0, 가장 가까운 간격 38.6, 탈출구까지 가장 가까운 것 100. 쓰러진 3개는 들어가는 가게 입구를 안 막음 ((5101,489) 만 배경 건물 Filler5_D 셔터 앞). 화면 확인함. 플레이 시험은 안 함. **place 저장됨 (버전 458, 팀 작업 자동 저장), 게시는 사용자가**. 폐차·나무를 옮기면 이 스크립트를 다시 돌리면 됨.
- **다음 할 일**: 사용자가 상가 place 저장·게시. 양 조절은 `_G.SR` 로 키트별 다시 실행 (WR_KEEP, PD11 MAX 등) — 뒤 키트가 앞 키트 결과를 보므로 WR·RD 를 다시 돌리면 그 뒤 키트도 다시.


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


## 0-3. 나무·덩굴 맵 것으로 교체 + 겹침 전수 수정 (2026-11-27, 버전 91)

  - 차양: 기둥 타고 오르는 덩굴 5, 앞 보에서 늘어진 덩굴 14, 지붕 이끼 10 (잎 1,036). 성당: 벽 덩굴 18, 처마 늘어짐 6, 지붕·벽 위 이끼 16 (잎 1,255). 구급차: 덩굴 2·지붕 이끼 3씩.
- Studio: 상가 키트 `Overgrowth` 폴더 4개 삭제, `Greenery`·`Dressing` 의 Bush → WeedBush, Foliage_GrassClump → GrassTuft (TreeA/TreeB 는 원래 맵 것).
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


## ⑦-19 주차 빌딩 내력 (2026-12-19 옮김)

> **지금 상태 (2026-12-18)**: **⑦-19 주차 빌딩 텍스처 반복 티 없앰** (사용자 "텍스처가 반복적인 원인 고치기, 다른 건물도 지을 때 적용") — 원인 = 16 스터드 타일에 큰 얼룩을 그려 넣음. 타일은 잔결만 (deck·roof·stall·rstall·ramp 16·ceil·core 다시 구움), 면마다 UV 엇갈림,
> 낡음 조각. 이어서 사용자 "너무 깔끔해, 규칙적이지 않게 지저분하게" (2026-12-19) → 조각 4,854개 (`ParkingWear_wearf`·`wearw`·`wearg` 찌든 때 새로), 벽 밑·기둥·난간·외벽·천장·무너진 판·계단탑 지붕까지. 공용 도구 `scripts/tile_tools.py`(검사)·`tile_uv.py`(Blender), **규칙 = blender-to-roblox 스킬 `pbr_pipeline.md` 5.6 — 새 건물은 이대로**.
> Parking 86267868527617·ParkingPlace 104567144614499 새 버전, 메시 60/60, 문짝 충돌 18, 화면 확인함. place 저장은 사용자. 이미 지은 경찰서·사무실도 검사 점수가 높은 키가 있음 (경찰서 stone 7.2·tile 5.8·floor 5.5·roof 4.4) — 사용자가 원하면 같은 방법.
> **다음 (새 세션)**: ⑤ 폐차 배치 (⑦-19 "다음"). 앞 단계(① 레이아웃 ~ ③ 도로·④ 텍스처) 내력은 `Town_기록.md` "지금 상태 옛 줄 (2026-12-18 옮김)" 과 아래 ⑦-19 절.

- **⑦-19 주차 빌딩 (2026-12-18 시작, 상자 모형 + Blender 메시까지)** — 사용자 결정: 남은 4채(주차 빌딩·물류 창고·빌라 2동+놀이터·무선 철탑) 중 **주차 빌딩**, 크기 **주변에 맞춰 크게**, **지상+4층+옥상**, **동쪽 끝 직선 경사로**, **서쪽 한 칸 무너짐 + 폐차** (요금소·계단 코어 2·옥상 바리케이드 포함).
  - 수치 한 곳 `scripts/parking_layout.py` (`python scripts/parking_layout.py` → `exports/town2_parking.lua` + 차·소품 자리 검사, 지금 블록 606 · 차 22 · 문제 0). 충돌 Lua 틀 `scripts/town2_parking.lua` (`_G.PK_STAGE` 0 되돌리기 / 1 세우기 / 2 검사).
    올리기 `python scripts/upload_luau.py Town2Parking exports/town2_parking.lua` → 에셋 **119087129774718** (같은 이름이면 새 버전). Studio:
    `_G.PK_STAGE=1; local m=game:GetService("InsertService"):LoadAsset(119087129774718); return loadstring(m:FindFirstChildWhichIsA("StringValue",true).Value)()`.
  - 자리: 바깥 x **448..668**, z **−1766(남)..−1870(북)** (L1 땅 24.5, 사무실 빌딩 북쪽 면 −1737.5 과 사이 28, 절벽 −1880 과 10).
    블록아웃 `주차 빌딩`(560,−1830, 220×60×36) 와 `주차 빌딩 잔해 띠` 는 STAGE 1 때 `ServerStorage.Town2_BuildingsReplaced` 로 옮김 (이름이 다르면 못 옮김 — 결과 "블록아웃 옮김 n" 확인).
  - 층: 바닥 윗면 `Y` = 25 · 37 · 49 · 61 · 73 · 옥상 85 (층 12, 슬래브 1, 지상 바닥 0.5). 바깥 난간벽 3.4 (지상은 사람 틈 남쪽 x 507..515·591..599, 서쪽 z −1840..−1826, 입구 동쪽 z −1788..−1767 전부 열림).
  - 경사로 칸: 가르는 벽 x 643..644, 차로 x 644..667, 바깥벽 667..668 (둘 다 지상→옥상 난간 높이 통째). 층마다 z **−1788(남, 낮음) → −1848(북, 높음)** 12 오름 11.3°, 1층 것은 WedgePart. 남·북 끝 22 는 평지(통로와 이어짐). 옥상은 경사로 칸 가운데가 구멍 (남쪽 끝 난간벽).
  - 기둥 2×2: x 450·475·503·531·559·587·615 (+경사로 칸 643.5·666 은 남북 끝 줄만), z −1768·−1788·−1818·−1848·−1868. 주차 칸 = 가운데 두 줄 (남 z −1788..−1818, 북 −1818..−1848), 칸 28 에 두 대(14),
    통로 = 남(−1766..−1788)·북(−1848..−1870)·서(x 449..475).
  - 계단·승강기 코어 2: 안쪽 x **505..529**(서)·**589..613**(동), z −1806..−1830, 벽 1. 남쪽 벽에 문 10×8 (x ca+0.5..+10.5) 층마다. 층참 z −1806..−1811.5, 오름 1 (x ca..ca+6, 북쪽으로 0.75×7단) → 반층참 (z −1821.3..−1830)
    → 오름 2 (x ca+6.4..ca+12.5, 남쪽으로), 가운데 벽 0.4. 승강기 통 x ca+13.5..ca+24, z −1830..−1812.5 (닫힘). 옥상 계단탑 높이 10.
  - 무너진 옥상판: x 449..502, 경첩 z −1789 (옥상 85) → 북쪽 끝 z −1846.96 이 5층 바닥(73)에 내려앉음, 10.8°, 끝에 부스러기 비탈 2.2. 옥상 구멍 x 448..502, z −1848..−1789 (서쪽 난간벽도 같이 떨어짐). 5층 기둥 (450/475, −1818/−1848) 없음, 2개는 부러진 토막.
    구멍 북쪽 가장자리(z −1848)는 난간 없이 약 11 낭떠러지 — 사용자 모양 확인 때 같이 물을 것.
  - 폐차 자리 22 (`CARS`, 층·x·z·yaw·종류, 크기는 폐차 키트 실제값) 는 `Workspace.Town2_Parking.CarSlots` 에 반투명 빨간 상자로만 (충돌 `Collision` 과 따로 — 폐차 배치 때 실제 차로 바꾸고 지움).
  - 검사(STAGE 2): 둘레 x 420..710, z −1740..−1890 의 CanQuery 꺼진 파트를 잠깐 켜고 겹침, 지형이 지상 바닥 위로 솟은 점, 길찾기 (L1 앞길→입구, 둘레, 층마다 경사로 끝·북→남 통로, 코어 서·동 1층→층마다, 무너진 판 5층→옥상, 옥상). **시설을 정말 지나는지**(경사로 칸·코어 계단·무너진 판 상자 안 웨이포인트) 도 봄 —
    "(안 지남!)" 은 실패로 셈.
    - **충돌 없는 메시 자리** `exports/Parking_leaves.json` (18: 코어 문짝 + 떨어진 차단기 팔, `y0`·`y1`·월드 `quad` 4점) → 배치 때 투명 충돌 상자로 넣고 길찾기 다시 (경찰서 `Police_leaves.json` 과 같은 방식).
  - **업로드·배치 끝 (2026-12-18)** — ① `parking_layout.py` (문제 0) → `upload_luau.py Town2Parking` (119087129774718 새 버전) → STAGE 1 "상자 606, 블록아웃 옮김 0" (이미 옮겨 둠) → STAGE 2 겹침(밖) 0, 솟은 지형 0, 길찾기 56/56 (경사로·코어·무너진 판 지남).
    ② `python scripts/upload_models.py exports/Parking.fbx` → 그룹 모델 **Parking 86267868527617** (texture_ids.json `_models`, FBX 는 09:33 export 그대로 = 레이아웃 바꾼 뒤 것).
    ③ `python scripts/parking_place.py && python scripts/upload_luau.py ParkingPlace exports/parking_place.lua` → **104567144614499** → Studio `LoadAsset`+`loadstring`:
    모델을 `ServerStorage.Assets.Parking` 에 넣고 (다시 실행하면 바꿈) `Workspace.Town2_Parking.Mesh` 56/56 (CFrame = (558, 24.5, −1818) * centers, CanCollide·CanQuery·CanTouch 끔),
    Collision 투명 (속성 Hidden) + `Parking_leaves.json` 18 상자 (속성 Leaf, y0..y1 그대로, 이름 '문짝 충돌 n'). **STAGE 1 을 다시 하면 Collision 이 새로 생겨 Leaf 상자가 없어지니 ParkingPlace 도 다시 실행.** `CarSlots` 22 빨간 상자는 그대로 (폐차 배치 때 지움).
    - 검사: 메시 밖 겹침 0 (둘레 CanQuery 꺼진 것 잠깐 켬), 메시 bb x 448..689 · y 24.5..98.3 · z −1870..−1766 = 충돌 bb 와 같음, STAGE 2 다시 길찾기 56/56.
      **밟는 면 비교는 메시를 `AssetService:CreateMeshPartAsync(MeshContent, {CollisionFidelity=PreciseConvexDecomposition})` 로 만든 임시 복사본에 레이를 쏴야 함** (배치된 메시는 Default 충돌이라 큰 판이 볼록 껍질로 비탈져 보여 2319 어긋남처럼 나옴 — 가짜).
      정밀 복사본으로 3 간격 6높이 12057점: 어긋남 1 (요금소 차단기 함 28.1, 충돌 없게 둔 것), 충돌만 0, 메시만 2 (코어 벽 윗면). place 저장은 사용자.
  - **입구·출구 나눔 (2026-12-18, 사용자 승인 추천안 "북쪽 입구·남쪽 출구") — ① 레이아웃·충돌 · ② 메시 · ③ 도로 끝, 상자 모형 사용자 "좋음" (2026-12-18). 다음 ⑤ 폐차 배치.** 요금소 차로 8.4/9.6 < 차 폭 13 을 고침.
    - `parking_layout.py`: 출구 = 남쪽 틈 `ENT` (z −1788..−1767, 그대로), **입구 = 북쪽 틈 `ENT_IN`** (지상 동쪽 난간벽 z −1867..−1848 틔움, 끝 기둥 앞 −1869..−1867 만 남김). 섬 둘 다 x **674..692** (건물 면 668·문턱 경사 668..671·배수구 671..672 에서 뗌):
      **출구 섬 `ISL` z −1788..−1784.4** (나감 차로 −1784.4..−1767 = 17.4, 운전석 쪽 북), 정산 부스 `BOOTH` x 677..683, 차단기 함 `BAR_OUT` x 690.4..691.4 (섬 동쪽 끝 남쪽 가장자리) + **팔은 위로 들린 채 멈춤** (`출구 차단기 (들림)`, 높이 16, 차로 안 막음).
      **입구 섬 `ISL_IN` z −1851.6..−1848** (들어옴 차로 −1867..−1851.6 = 15.4, 건물 면 틈 19), 발권 부스 `BOOTH_IN` x 683..689, 차단기 함 `BAR_IN` x 674.6..675.6 (섬 서쪽 끝 북쪽 가장자리) — 팔은 부러져 섬 위에 떨어진 걸로 (메시 때, 차로에 두지 말 것).
      블록 이름 `출구/입구 요금소 섬`·`출구/입구 요금소`·`출구/입구 차단기 기둥`·`출구 차단기 (들림)`.
    - 남쪽 통로 벽에 붙여 버린 세단 (0, 548, −1777.5) → **(0, 540, −1833, 174)** 북쪽 줄 칸에 비뚤게 (남쪽 통로가 이제 차 도는 길).
    - 건물 안 흐름: 입구 틈 → 북쪽 통로 (z −1859) → 서쪽 통로 (x 462) → 남쪽 통로 (z −1777.5) → 경사로 밑 (x 655.5) 오름. 내려온 차는 경사로 밑에서 동쪽 출구로. `FLOW` 표 + `flow_check()` (차 상자 13.4×27, 바닥 위 0.15..4.15, 경사로 판 ramp0 은 뺌) — Python 557곳 막힘 0.
      모퉁이 상자는 가장 넓게 비는 자리(여유 약 2)를 찾아 둠: 북서 (464,−1851,−30°), 남서 (464,−1786,30°), 경사로 밑 (659,−1784,30°). 건물 면 틈 가장 좁은 곳 출구 21.0 · 입구 19.0 (x 667.5).
    - `town2_parking.lua` STAGE 2 더함:
      길찾기 5구간 (앞마당 북쪽→입구 틈→북쪽 통로 (틈 지남 확인), 북→서, 서→남, 남쪽 통로→경사로 밑, 경사로 밑→출구 틈→앞마당 (지남)) + **차 상자 훑기** (`--@FLOW@` 를 layout 이 채움, 2 간격, `GetPartBoundsInBox`, 맵 전체 파트·CanQuery 꺼진 것 잠깐 켬, `경사로 1층` 만 뺌).
    - Studio 결과 (에셋 119087129774718 새 버전, STAGE 1 "상자 609"): 겹침(밖) 1 = `출구 요금소 섬 × Town2_ParkingRoad 앞마당 차도` (③ 도로에서 고칠 것), 지형 솟음 0, **길찾기 66/66**, **차 상자 283곳 막힘 0**. 화면 확인함 (북쪽 틈 열림, 두 섬·부스).
      - PK STAGE 2 (119087129774718): 겹침(밖) 0 (출구 섬 × 앞마당 차도 없어짐), 지형 솟음 0, 길찾기 66/66, 차 상자 283곳 막힘 0. STAGE 1 은 안 돌림.
  - **다음(새 세션)**: ⑤ 폐차 배치 (`CarSlots` 22 자리 → 실제 폐차, 빨간 상자 지움). 차 다니는 길 (앞마당 동쪽 x 714.8..728.2 → 북쪽 틈 z −1866..−1852.6, 남쪽 틈 z −1782.4..−1769 → 진입로 서쪽 차로) 에는 두지 말 것 — 두면 PR STAGE 2 차 상자가 잡음.

## ⑦-20 도로 손보기 내력 (2026-12-20 옮김)

### ⑦-20 도로 손보기 (2026-12-19 시작, 사용자: "모든 도로의 꺾이는 부분을 곡선으로, 주차장 길 만들 때처럼 문제되는 것 모두, 차도_72 쪽 바닥이 깔끔하게 안 이어짐, 주차 앞마당 차도가 입구랑 크기가 안 맞음")
- **① 언덕길 바닥 (끝)** — `scripts/town2_hill_road.lua` (에셋 107024733979492). 원인: 길이 20 상자를 2.5 겹쳐 놓아 굽은 곳 바깥에 삼각 틈·경사 턱, 가장자리 벽도 톱니. 고침: 중심선 2 간격 표본(곧은 구간은 8 까지 솎음)의 단면 점을 이어 **곧은 칸 = 판 하나, 굽은 칸 = 삼각형 2개(WedgePart 2개씩)** → 윗면 끊김 없음. 가장자리(연석·방호벽·받침벽·옹벽)는 같은 단면 점을 따라가고 종류가 6 미만 길이로 번갈지 않게 다듬음. 채운 지형은 Ground (Rock 은 깎은 칸만).
  - **다시 돌리는 순서 (꼭)**: `RW_STAGE=0` (옹벽 76619158334283) → `HR_STAGE=1` → `RW_STAGE=1` → `HR_STAGE=2`. 옹벽 스크립트 `roadSide` 는 이제 레이로 길 쪽을 찾음 (쐐기 바닥이라 크기로 못 찾음), 곧은 벽 기준 `s.Z > 5`.
  - 검사 (HR 2): 폭 전체 17676점 구멍 0·높이 어긋남 0 (최대 0.056), 지형 덮음 38 = 전부 시작점 C 흙더미 속 (일부러 — **이제 낡은 값**: ④-1 에서 C 흙더미를 걷음), 벽 밑 뜸 0, 차선 상자 720곳 막힘 12 = 끝 야영지 Camp15 (일부러), 겹침 38 = `RetainingWalls.언덕길 옹벽` 이 차도와 닿는 자리 (전에도 35, 같은 종류), 길찾기 4/4. 판 650 (곧은 176 + 삼각 474×2 쐐기). 화면 확인함.
  - 남은 것 (안 고침, 사용자 결정): 길 폭 W=20 = 차선 10 × 2 — 주차 진입로(차선 13) 보다 좁고 폐차 폭 10.8 보다 좁음. 넓히면 지그재그 단 사이(40) 가 좁아져 옹벽이 많아짐.
- **② 주차 앞마당 (끝)** — `scripts/town2_parking_road.lua` (에셋 103316953249553, `PR_STAGE` 1/2). 차로 = 건물 틈: 들어옴 z −1867..−1848 (요금소 섬 구간 x ..692), 그 동쪽은 S자(반지름 8 두 호, `SC1`·`SC2`·`northEdge(x)`) 로 −1870 까지 넓힘 (안 넓히면 13.4×27 차 상자가 화단 모서리를 돌다 연석에 걸림). 나감 z −1788..−1767. 화단 `PL` x 668.15..710 · z −1847.9..−1788.1 (막힌 벽 앞 전부). 남서 모서리 `CS` (697,−1761) r 6 (보도 쪽 볼록), 북동 `CNE` (725,−1862) r 8. 건물 남쪽 면 앞 x 668..703 z −1766..−1757.5 = 보도 (옛 차도). 출구 문턱 `TZ1` −1767.
  - 검사 (PR 2): 차 상자 186곳 막힘 0 (나와서 돌기 = 모서리와 같은 가운데 반지름 13.5), 높이 어긋남 0/6376, 뜬 꾸밈 0, 지형 솟음 0, 메시 밖 겹침 0, 길찾기 9/9. 겹침 21 = L1 보도 × 소화전 등·분리대 × 교각/폐차 (원래 있던 것). 화면 확인함.
- **③ 꺾이는 곳 곡선 (끝)** — `scripts/town2_road_corners.lua` (에셋 **135838677301757**, `_G.RC_STAGE` 0 되돌리기 / 1 세우기(먼저 되돌림) / 2 검사). 모서리 19곳 (표 `CORNERS`: 이름·연석 면이 만나는 점·보도 쪽 sx,sz·바닥 y), 반지름 R 12. 결과물 `Workspace.Town2_RoadCorners.Road` (차도 부채꼴·연석 호 10조각·보도 부채꼴 반지름 R−0.94), 보관 `ServerStorage.Town2_RoadCornersStash` (Objects·Moved·Props).
  - 자른 보도·연석 Part 는 제자리에서 첫 조각으로 줄이고 속성 `RC_OrigCF/RC_OrigSize`, 나머지 조각·잘라 낸 Union 은 `길` 안에 `RC_New` 속성. Union 8개 (큰길 x ±113..±424 보도·연석) 는 `SubtractAsync`.
  - 같이 고침: 큰길 차도 북쪽 끝 z −1134 → −1132 (연석 앞 2칸 흙 틈), 동쪽 길 x 440 북쪽 토막 (z −1468..−1452, 옹벽에 막힘) → 보도+연석으로 메움 (위 옹벽 잔해 14개 +0.5), 램프 출구 서쪽 보도 끝 연석 x 759..760 z −1508..−1504.
  - 꾸밈: 바닥 바뀐 만큼 높이 맞춤 8, 신호등 6개는 기둥(피벗=Collision)을 가운데 쪽 R−3 으로 밂, 모서리 안 연석 깨짐·차도가 된 자리 보도 깨짐/잡초 20개 보관.
  - 검사 (RC 2): 바닥 19456점 구멍 0 (D1 2점 = 원래 있던 연석 깨진 틈, 네모 밖) · 높이 벗어남 0 · 지형 솟음 0 · 뜬 꾸밈 0 · 길찾기 19/19 · 차 상자 119 중 막힘 4 = 원래 길 위 JerseyBarrier (B3·B4·F2, 일부러) · 겹침 = 보도에 선 신호등 기둥·소화전 (원래 그렇게 박혀 있음). 화면 확인함 (A, E·F).
  - 함정: **execute_luau 결과에 한글 이름을 `string.sub` 로 자른 글자가 들어가면 응답이 깨져 "Request timeout"** 이 남 (Studio 는 멀쩡). 이름은 자르지 말 것.
- **④ 뚝 끊긴 차도 끝 (끝 2026-12-20, 사용자 승인 안 2026-12-19)** — 이어 붙일 길이 없는 끝은 "왜 끝나는지 보이게":
  - 조사 (**사용자 추가 (2026-12-19): "차도_1처럼 이어질 길이 없는데 뚝 끊긴 곳 모두 찾아 해결"**). 차도 끝 조사 (끝 너머 2·12 스터드 레이): L1 차도_1 동끝 x 816 + 램프 출구 동끝 (흙둔덕 +6.5, 동쪽 고가 밑) · 큰길 동끝 x 816 (+7) · 북쪽 길 동끝 x 816 (+7) · L2 동끝 x 908 (+7, 오르막) · 큰길 서끝 x −912 (산 +9..+13) · 서쪽/대로/동쪽 길 남끝 z −780 (+7, `Town2_SouthBlock` 잔해·판 있음 — 이미 무너진 길 연출인지 확인 필요) · 동쪽 길 북쪽 토막 x 424..456 z −1468..−1452 (옹벽 +23 에 막힘) · L1 서끝 x −482 (+1.8, RoadEnds 잔해). 대로 북끝 = 대계단 (정상). x 816 너머 840..880 은 평지(높이 0/24), 900 부터 산.
  - 맵 밖으로 나가는 끝 = **막힌 길 연출**: 차도·연석·보도를 둔덕 속으로 40~60 늘리고 산사태 흙·무너진 판·콘크리트 바리케이드로 막음 (맵에 있는 `Town2_RoadEnds`·`Town2_SouthBlock` 잔해 키트 그대로), 바리케이드 앞에 돌아 나갈 자리 + 분리대 있는 큰길은 분리대 끊어 유턴 틈. 대상: 큰길 동끝 x 816·서끝 x −912, 북쪽 길 동끝 x 816, L2 동끝 x 908 (둘레 지형 높이는 위 조사 참고).
  - 남쪽 세 길 끝 z −780: `Town2_SouthBlock` 잔해 있음 → 화면 확인만, 모자란 곳만 보강. L1 서끝 x −482: 언덕길 붙는 자리, 화면 보고 결정.
  - L1 차도_1 동끝 + 램프 출구: **끝 (2026-12-20)** — 아래 ④-2a.
  - **④-1 언덕길 윗끝 ↔ L1 서끝 잇기 (끝, 2026-12-19, 사용자 A 안 "이어서 진짜 길로")** — `scripts/town2_hill_join.lua` (에셋 **80459514042838**, `_G.HJ_STAGE` 0 되돌리기 / 1 세우기(먼저 되돌림) / 2 검사) → `Workspace.Town2_HillJoin` (Road 123 · Curb 61 · Walk 113), 보관 `ServerStorage.Town2_HillJoinStash` (Objects·Moved·Props·TB 지형).
    - 모양: 언덕길 남쪽 연석 z −1576 (x −490) → L1 남쪽 연석 −1552 (x **−423.4**) 반지름 **52.2** 두 호 S자 (C1 (−490,−1523.8) / C2 (−423.4,−1604.2)). 처음 40 이었는데 27 길이 차가 언덕→L1 로 가면 앞이 분리대 끝·교각 받침(x −446)에 닿아 늘림. 끝 −423.4 = 원래 남쪽 연석 깨진 틈 서쪽 끝 (틈·장식 그대로).
    - L1 서쪽 면 **x −485** (문서 안의 −490 은 버스 차고지 바깥 계단 기둥 Post_330·319 (x −487..−486) 이 차도에 들어가 안 됨). 안쪽 모서리 (−485,−1556) **R 16** (가운데 −501,−1540; 연석 폭 0.85 = 기둥 안 닿게), 북서 모서리 (−485,−1520) R 12 (가운데 −473,−1532). L1 차도_0·북쪽 연석 서끝 −482→−473, 남쪽 보도 서끝 → −423.4, 남쪽 연석 x −482..−423.4 두 개 보관.
    - 보도: 북쪽 보도 x −493 까지, 서쪽 보도 x −493..−486 (계단 기둥이 보도에 섬), 차고지 사무실 남쪽 문 앞 x −532.6..−501 z −1555..−1540, 남쪽 보도는 S자 연석 뒤 ~ −1568 (x −469 쯤부터 뾰족). 연석 높이·색은 언덕길 25.3/(128,126,122) → L1 25.2/(190,188,180) 로 호 따라 서서히. 새 조각 밑면 23.9, 차도는 연석 밑으로 0.1 (실틈 없게).
    - 지형: C 흙더미 x −508..−428 · z −1580..−1500 · y 24 위 Air + 밑 칸(y 20..24) 점유 0.62 로 (주변 평지 값, 윗면 24.5). 원본 `TB` (속성 Corner = 셀 좌표 Vector3, 이제 y 20..40). 밑 칸의 진짜 원래 값(흙더미 밑동, 0.64~1.0)은 시험 돌리는 사이 이미 사라짐 — 안 보이는 곳이라 상관없음.
    - 잔해: RoadEnds Slab_C1·Rubble_C1(×0.72)·Slab_C2·Column_C → 북쪽 차로·보도 더미 (z −1532 북쪽, x −482..−442), Rubble_C2 +0.05 (밑판이 보도 윗면 25.1 과 같아 깜빡임), `L1 고가 잔해` 조각 9개 북쪽으로 (가운데 1개 +15, 분리대 끝 서쪽 8개는 남쪽 끝 −1531 로). 길 위 보도·연석 장식 10 보관 (**벌 단위**: 이름에서 `_Break`·`_Dirt` 뗀 묶음 중 하나라도 바닥이 바뀌면 다 보관).
    - L1 입구를 막던 것 옮김 (원래 자리 `Moved`): 불탄 승합 `Wrecks.192_Wreck_Van_Burnt_V` (x −449..−421 남쪽 차로 꽉 막음) → 길 밖 병원 앞 흙바닥 (−455,−1581) · 방호벽 `StreetFurniture.JerseyBarrier` (−410,−1545 차로 한가운데) → 막힌 북쪽 차로 (−437,−1523) · 픽업 `133_Wreck_Pickup_Crash_Gray` 북쪽으로 3.05 (분리대 위, 차로 가장자리 −1540 에 걸려 있었음). 사용자가 싫다 하면 되돌릴 것.
    - 노란 가운데 점선: 언덕길 점선 (0.5×0.05×3.6, 10 간격, `HillRoad.차선`) 을 S자 (x −516 → 분리대 끝 (−446,−1536), 반지름 48.3) 따라 7개 — 언덕길 것 2개(x −503.8·−493.8)는 옮기고 5개 새로 (`Town2_HillJoin.Paint`).
    - 검사 (HJ 2): 바닥 22420점 구멍 0 · 높이 벗어남 0 · 지형 솟음 0 · 차도 안 턱 0 · 뜬 꾸밈 0 · 길찾기 4/4 · 차 상자 (11.6×27, 뒷바퀴 축이 길 위·차 가운데 = 축+9, 언덕길 차로 3개×여러 S자 중 가장 나은 것, **폐차·시설 포함**, 언덕길 x −548 → L1 x −397) 양방향 130곳 막힘 0 · 구역 장식 41 제 바닥 위 · 옮긴 폐차·방호벽 겹침 0. 겹침 = 보도에 선 계단 기둥 2·잔해 밑면이 묻힌 것 (일부러). L1 더 동쪽(x −400 너머)은 원래 폐차 240대로 막힌 길 그대로. 화면 확인함 (서쪽·동쪽 눈높이, L1 에서 본 입구).
    - 되돌리기 순서: **HJ 0 먼저** → 그다음 RC 0 / RE (HJ 가 RC·RE 가 바꾼 파트 위에 올라감). `town2_hill_road.lua` 다시 돌릴 때도 HJ 0 → HR → HJ 1.
  - **④-2a L1 동끝 ↔ 램프 출구 큰 곡선 (끝, 2026-12-20)** — `scripts/town2_l1_east.lua` (에셋 **123494315607462**, `_G.LE_STAGE` 0 되돌리기 / 1 세우기(먼저 되돌림) / 2 검사) → `Workspace.Town2_L1East` (Road 87 · Paint 11 · Decor 17 · Barrier 2), 보관 `ServerStorage.Town2_L1EastStash`.
    - 모양: 연석 z −1552 → 호 반지름 24 (가운데 776,−1528) → **x 800** → z −1500. 문서의 816 대신 800 = 램프 꼭대기 참 (x 760..800) 과 같은 폭. 바깥 보도 x 801..808, 흙더미는 808 부터 (지형 x 800..808 걷음, 밑 칸 Grass → Ground). 방호벽 L11..14 를 보도 위로, 남쪽에 L15·16 추가.
    - 분리대 동끝 800 → **769** (반원): 안 줄이면 램프에서 나온 차가 막힘. 교각 받침 (x ..764.5) 때문에 더는 못 줄임. **한계**: 램프 → 먼 차로(z −1545.5)로 꺾는 길이 27 차는 앞이 연석 위로 약 7 나감 (계산값, 반지름·바깥 끝을 바꿔도 같음 — 차로 폭 13 탓). 안 나가게 하려면 먼 차로 보도를 깎아 넓혀야 함 (안 함).
    - 검사 (LE 2): 바닥 11884점 구멍 0 · 높이 벗어남 0 · 흙 솟음 0 (방호벽 뒤 보도 끝은 흙이 일부러 덮음) · 뜬 꾸밈 0 · 겹침 0 · 차 상자 (가까운 차로 → 램프) 10곳 막힘 0 · 길찾기 4/4 · 되돌리기 시험함. 화면 확인함.
    - 되돌리기 순서: **LE 0 먼저** → (HJ 0) → RC 0 → PR → RE. 그 스크립트를 다시 돌릴 때도 LE 0 → … → LE 1.
    - 함정: ① 지형을 고친 바로 뒤의 레이는 옛 높이를 줌 → 검사는 **따로 한 번 더** 돌릴 것. ② 검사점이 쐐기 이음선(45도 등) 위에 딱 걸리면 레이가 빠져 가짜 구멍이 나옴 → 검사점을 비껴 놓을 것. ③ `Town2_Props.RoadPaint` 안에 `c` 폴더가 여러 개 → `GetDescendants` 로 찾을 것.
  - **④-2b 맵 밖 끝 4곳 + 남쪽 세 길 끝 막힌 길 보강 (끝, 2026-12-20)** — `scripts/town2_road_blocks.lua` (에셋 **114498752222129**, `_G.RB_STAGE` 0 되돌리기 / 1 세우기(먼저 되돌림) / 2 검사) → `Workspace.Town2_RoadBlocks` (Ext 31 · Plates 18 · Heaps 7 · Barrier 6 · Median), 보관 `ServerStorage.Town2_RoadBlocksStash`. 둔덕(RE·SouthBlock)은 그대로, 끝마다 표 `E` 한 줄 (u = 바깥쪽, w = 옆).
    - 더한 것: 들쭉날쭉한 흙 혀 (지형 칸에 직접 씀: 높이 = 칸 가운데 + 4×점유) · 차선 조각이 붙은 들뜬 아스팔트 판 · 바위 · RubblePile_S · 차도·연석·보도를 흙 속으로 7~18 늘린 새 파트 (원래 파트 안 건드림).
    - 옮긴 것 (원래 자리 `Moved`): 흙에 묻혀 있던 방호벽 JB_A_큰길1~5·북쪽1~3 을 차도 위로. 비탈에 떠 있던 잔해 (SouthBlock RubbleEdge·SlabEdge·Rubble 각 3, RE Rubble_B1·B2) 를 비탈에 맞춰 앉힘. B 에 방호벽 5, E 에 1 새로.
    - **큰길 동끝 유턴 틈**: 분리대 끝 800 → 769 (반원, 교각 받침 ..763.7). 틈과 나가는 차로를 막던 픽업 `067_…` → 북쪽 보도, 승합 `228_…` → 남쪽 보도 흙더미로. **L2 동끝 돌릴 자리**: 길을 막던 픽업 `208_…` → 북쪽 보도 흙, 불탄 세단 `233_…` → 북쪽 연석 옆 나란히 (폐차 슬롯이 흩뿌린 것, 일부러 만든 정체 아님). 사용자가 싫다 하면 되돌릴 것. 서끝은 분리대가 없어 그냥 돌 수 있음.
    - 검사 (RB 2): 구멍 0 · 높이 벗어남 0 · 흙 솟음 1점 (+0.06, 동남 혀 가장자리) · 늘린 끝 드러남 0 · 뜬 것 0 · 유턴 차 상자 (11.6×27) 시설만 막힘 0 (동·서), 폐차 포함 서 0 / 동 2 (원래 정체 폐차 `142_…`·쓰러진 표지) · 길찾기 21/21 · 겹침 6 = 잔해끼리 기댄 것 (일부러). 되돌리기 시험함 (원래 자리 값 대조). 화면 확인함. 가로로 돌릴 자리: 북쪽 길 17곳 · L2 동 끝 앞 4곳 (중앙 남은 폐차로 막힌 2026-12-12 설계 그대로).
    - 되돌리기 순서: **RB 0 먼저** → LE 0 → (HJ 0) → RC 0 → PR → RE. 그 스크립트·`town2_south_block.lua` 를 다시 돌릴 때도 RB 0 → … → RB 1.
    - 함정: **`screen_capture` 에 camera_position 을 주면 먼 거리용 거친 지형이 찍혀** 흙이 실제보다 두껍고 풀이 안 보임 → `workspace.CurrentCamera.CFrame`·`Focus` 를 그 자리에 두고 6~20초 (먼 곳일수록 오래) 기다린 뒤 좌표 없이 찍을 것.

### ⑦-24 물류 창고 (상자 모형·메시·텍스처·배치·이끼·덩굴·폐차·소품 모두 끝 2026-12-21)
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
- **⑥ 폐차·소품 끝 (2026-12-21)**: 새 소품 묶음 그룹 모델 **Warehouse_Kit17 78095337865680** (`_models`), 배치 코드 **WarehousePropsPlace 77998393922760** (`_luau`, `_G.WP_STAGE` 0 지우기 / 1 배치 / 2 검사 / 없으면 배치+검사). 출력 `Workspace.Town2_Warehouse.Props` 50개, 묶음 `ServerStorage.Assets.Kit17`.
  - 새 소품 14가지 (메시 41 · 삼각형 6,360, **새 텍스처 없음** = `warehouse_mats.py` 표): 팔레트 더미·낮은 더미·기댄 팔레트, 상자·궤짝·비닐 짐, 쏟아진 상자, 손수레(핸드 파레트), 철망 수레, 철제 쓰레기 상자, 전선 감개 2, 고깔 2, 타이어. 이름 `WP_<소품>`, 충돌 상자 `Col`.
  - 다시 만들기: `scripts/warehouse_props_build.py` (`-- check export prev <폴더>`, 약 10초) → FBX 올리기 → `python scripts/warehouse_props_place.py` (자리 표 `ITEMS` 원본) → `exports/warehouse_props_place.lua`.
  - 자리: 폐차 3 = 앞마당 승합 (−606, −1754), 동쪽 들 픽업 (−500, −1812)·탄 세단 (−497.5, −1858). 앞마당이 좁아(하역문 앞 14 비움 + 천막 앞 8 비움) 더 안 넣음. 소품 = 하역문 사이 벽 밑·트레일러 옆, 뒷골목, 동쪽 들, 안은 벽 쪽만, 2층 사무실은 생존자가 머문 자리 (드럼통 난로·이부자리).
  - 검사: 겹침 0 (메시·덩굴은 정밀 복사본, 쿼리 꺼진 것 포함) · 뜬 것 0 · 비울 자리 15곳 막힘 0 · 길찾기 새 9구간 (넓은 곳은 반지름 3 도) + 기존 14/14. 텍스처 28장 다 열림. 화면 확인함.
  - 함정: Kit15 `CK_StoveTop` 은 원점이 바닥이 아니라 드럼통 위(+3.5) → `DR_Burnt` (yaw + 180) 와 같은 자리에 놓을 것. 뒷골목 땅은 울퉁불퉁해 작은 소품 기울기를 7° 로 줄임.
  - **채광판**: 가까이(약 20)·100·210 거리에서 위로 봐서 모두 정상으로 보임 → 앞 세션 증상은 다시 안 나타남 (원인은 모름), 고친 것 없음. 뚫려 보이는 톱니 모양은 일부러 빠뜨린 장.
- 로컬 `ROBLOX_API_KEY` 401 (만료) → `upload_luau.py ... --file` 로 rbxmx 만들고 MCP `open_cloud_invoke` (새 버전 = PATCH `/assets/v1/assets/<ID>?updateMask=displayName`).

## 2026-12-21 상태 줄 (인수인계에서 옮김, 2026-12-22)
> **지금 상태 (2026-12-21)**: **⑦-25 빌라 ⑤ 폐차·소품 끝 (`Town2_Villa.Props` 38, 빌라 모두 끝)**. 그 앞: ⑦-24 물류 창고 모두 끝. **place 저장 전 (사용자가 저장)**: `Workspace.Town2_L1East` · `Town2_RoadBlocks` · `Town2_RampEntry` 가 없으면 에셋 123494315607462 (`_G.LE_STAGE=1`) → 114498752222129 (`_G.RB_STAGE=1`) → 115849198904349 (`_G.RN_STAGE=1`) → 129332798002939 (`_G.HC_STAGE=1`, `Workspace.Town2_HillCurve`) → 94243052307562 (`_G.HT_STAGE=1`, `Workspace.Town2_HillTop`) → 128651843173067 (`_G.RG_STAGE=1`, `ServerStorage.Town2_RoadGrassStash`) → 71762226237052 (`_G.HL_STAGE=1`, `Workspace.Town2_HillLines`) → 117677616521652 (`_G.WH_STAGE=1`) → 83278247665564 (메시 배치, `Workspace.Town2_Warehouse`) → 108891945100749 (이끼·덩굴, `.Ivy`) → 77998393922760 (폐차·소품, `.Props`) → 88894582482689 (`_G.VL_STAGE=1`, `Workspace.Town2_Villa`) → `exports/villa_place.lua` 실행 (`.Mesh`) → 118950168193482 (덩굴, `.Ivy`) → 122181075185958 (폐차·소품, `.Props`) 순서로 다시 세운다.

## Ctrl 달리기 · 은신이 남에게 보이던 것 (2026-12-23, Controllers 게시 대기)
- **Ctrl 달리기**: Ctrl 은 스탯 창의 Ctrl+클릭 말고는 비어 있었음. `MovementController` 에 왼쪽·오른쪽 Ctrl 추가 (W 두 번·L3 은 그대로). 움직이며 누르거나 누른 채 움직이면 켜지고, 손을 떼도 계속 달리고, 멈추면 0.3초 뒤 꺼짐. 글자 입력 중에는 무시. 키 목록은 Shared 가 아니라 `MovementController` 의 `SPRINT_HOLD_KEYS` (Shared 에 다른 작업의 미게시 수정이 있어 Controllers 만 게시하면 되게). 튜토리얼 글은 아직 "W 두 번"만 안내.
- **은신 원인**: 몸·무기는 남 화면에서 잘 숨겨졌지만, 머리 위 이름·체력바(`MonsterBarController`)와 상태 아이콘(`StatusIconController`)은 PlayerGui 에 있어 은신 연출이 못 숨김 → 투명한 몸 위에 이름이 떠다님. 분신에는 로블록스 기본 흰 이름표가 떠서 분신인 것도 티가 남. 게시본도 같은 코드였음.
- **고침**: 새 `MonsterBarController.StealthAnchor` (저장소 `scripts/packages/Controllers/StealthAnchor.lua`) = 은신 중인 남의 표시를 분신 머리로 옮기고, 분신이 없으면 숨김, 분신 기본 이름표 끔. `Vfx.Vanish` = 은신 중에 새로 켜지는 테두리·입자도 끔. `AttackAssist` = 공격 자석이 은신한 사람 쪽으로 끌리지 않음. 파티원에게 흐린 윤곽 + 이름이 보이는 것은 원래 정한 대로.
- **시험**: `scripts/tests/vanish_two_players.lua` — 두 명을 띄워 시간 끝·공격·분신 파괴·파티원·죽음 다섯 경우 통과. 그림자도 안 남음(화면 확인). Ctrl 은 플레이로 W→Ctrl, Ctrl→W, 뒤로 걷기+오른쪽 Ctrl 확인. 글자 입력 중 무시와 공격 자석은 코드만 고치고 따로 시험하지 않음.
- **연기를 남에게도 (2026-12-23 사용자)**: 분신이 사라지는 자리와 쓴 사람이 다시 나타나는 자리에 같은 검은 연기(잉크 연기 + 바닥 고리)가 **모두에게** 보임. `Vfx.Vanish` 의 `puff` — 폴더 이름 `VanishDecoy`·`VanishReveal`. 시전 때 연기·소리와 끝 소리는 전처럼 쓴 사람만. 은신을 이어 쓰면(refresh) 나타나는 연기는 없음. 서버 코드는 그대로.
- **검흔**: 은신 직전에 켜져 있던 휘두르기 궤적(`SwingTrail`)은 은신이 끝나도 다시 켜지 않음 (켜진 채 남을 수 있었음).
- **다시 시험**: 두 명 시험에 연기·상태 아이콘·검흔 확인을 넣어 다시 돌림 — 다섯 경우 모두 보는 쪽 화면에 연기 두 번(분신 자리·몸 자리에서 거리 0). "timeout" 경우의 숨김 확인은 보는 쪽 창이 늦게 떠서 못 잼(앞선 실행에서 통과, 끝나는 방식이 같은 "party" 는 통과). 연기 모양은 혼자 플레이로 화면 확인. 연기를 사진으로 찍을 때는 반복 간격을 0.7초로 두지 말 것(찍는 간격과 같아 늘 빈 순간만 찍힘).
- **튜토리얼 안내 글에 Ctrl (2026-12-23)**: `Shared.Config.TutorialConfig` move 단계 + `Shared.Data.LanguageData` 의 `Tutorial.Move.Text` = "W를 빠르게 두 번 누르거나 Ctrl을 누르면 달립니다. …". 저장소 `ko.tsv`·`LanguageData.lua` 의 같은 줄도 고침 (저장소 번역은 여전히 Studio 의 절반 크기 — 다시 빌드해 Studio 에 넣지 말 것). ⚠ Studio `LanguageData` 는 20만 바이트가 넘어 `.Source =` 로 못 씀 → `multi_edit` 이나 `ScriptEditorService:UpdateSourceAsync`.

### ⑦-23 언덕길 위쪽 고가 입구 + 길 뚫은 잔디 (끝 2026-12-21, 사용자 사진)
- `scripts/town2_hill_top.lua` = 에셋 **94243052307562** (`_G.HT_STAGE` 0 / 1 / 2). 새 조각 `Workspace.Town2_HillTop`, 보관 `ServerStorage.Town2_HillTopStash` (Objects · 지형 TB · GrassCells).
- 서쪽 고가 외팔 칸 입구 (x −558..−522, z −1905.5): 언덕길을 다시 만들 때 되살아난 연석 치움 (양 끝은 방호벽까지 남김), 첫 칸을 덮은 흙 걷음, 길 104.6 → 고가 바닥 104.18 이음판.
- 언덕길·고가 밑 지형 잔디 606칸 → 흙 (잎이 차도를 뚫음). 다른 길 전부 (1,932칸, 사용자 "모두 없애기") = `scripts/town2_road_grass.lua` (에셋 **128651843173067**, `_G.RG_STAGE` 0 / 1 / 2 남은 것 세기): 길 판이 드러난 칸만, 흙더미에 덮인 63칸·길옆 풀밭·Kit10 풀 파트·건물 둘레 자갈 터의 풀은 그대로. **새 길을 만들거나 지형을 고치면 RG 2 로 세고 0 이 아니면 RG 1.**
- **`town2_hill_road`·`town2_overpass_west` 를 다시 돌리려면 먼저 HT 0, 끝나고 HT 1** (안 하면 입구 연석이 또 생김).
- **흰 선·고가 차선 (2026-12-21, 사용자 "차선 그려줘")**: `scripts/town2_hill_lines.lua` = 에셋 **71762226237052** (`_G.HL_STAGE` 0 지우기 / 1 / 2 검사, HT 1 뒤에). 언덕길 양쪽 흰 가장자리 선 (1.5 안쪽, 굽이 ~ L2 x −40, 고가 입구는 비움) 502 + 외팔 칸 24 (L1 고가와 같은 배치: 가운데 x −540 에서 노랑 ±1.5 · 흰 점선 ±9.2 · 흰 실선 ±17.3). 떨어진 고가 조각들에는 다른 무너진 고가와 같이 차선 없음.

## 이어서 할 일에서 옮김 (2026-12-24)
**도로 구조물 콘크리트 통일 (끝, 2026-12-22)**: `docs/handoff/고가_콘크리트.md`. 고가·옹벽·연석·계단·언덕길 6,190개 = 재질 `Town2_Overpass_Conc` (새 도로·벽도 이것), 물때 메시 `Town2_Overpass_Stain`.

## 바닥 통일 상태 줄 (2026-12-24 인수인계에서 옮김, 끝)

> **바닥 통일 (따로 진행)**: 조각 합치기 끝(5,160 → 메시 102, 2026-12-22). 1단계 색·2단계 재질·3단계 경계 합치기·4단계 바닥 낡음 조각 5,160개 끝 (2026-12-22, `scripts/town2_floor_color.lua`·`town2_floor_material.lua`·`town2_floor_blend.lua`·`town2_floor_wear.lua`, place 저장 전이면 1 → 2 → 3 → 4단계 STAGE 1 순서로 다시 실행). 타르 푸른기 다듬기 끝(2026-12-22, B/R 1.273 → 1.139). 새파란 웅덩이(= 물웅덩이 소품 Kit11 거울 반사) 흙탕물로 끝(2026-12-22). 보도 길쭉한 얼룩(8c, 조각 602) 넣고 다시 합침 끝(2026-12-22, 메시 102·조각 5,762, 보도 89 ±25.5 → 86 ±25.8). **원본 조각 ServerStorage 보관본은 없어짐 — 데이터는 exports/floor_wear_pieces_5160.bak**. 값·되돌리는 법은 `docs/handoff/바닥_통일_계획.md`.

## 인수인계 머리말에서 옮긴 끝난 줄 (2026-12-26)
- **아바타 체형 (2026-12-26)**: 네모 몸 + 자기 얼굴·머리 + 게임 작업복, **끝, 게시됨(12-26)** = `docs/handoff/아바타_체형.md`
- **바닥 통일 (끝, 2026-12-22)**: 색·재질·경계·낡음 조각·합치기까지 끝. 값·되돌리는 법 = `docs/handoff/바닥_통일_계획.md`, 옛 상태 줄은 `Town_기록.md` 맨 끝.

### ⑦-25 빌라 ④ 이끼·덩굴 (인수인계에서 옮김 2026-12-26)
- **④ 이끼·덩굴 끝 (2026-12-21)**: `scripts/villa_ivy.py` (창고 방식, `timeout 900 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/villa_ivy.py -- prev D:/god/exports/_villa_ivy_prev`, 약 1분) → `upload_models.py exports/Villa_IvyCH.fbx` = 그룹 모델 **Villa_IvyCH 79987745328510** → `python scripts/villa_ivy_place.py` → `upload_luau.py VillaIvyPlace` = **118950168193482** → Studio LoadAsset+loadstring. 출력 `Workspace.Town2_Villa.Ivy` 11 (잎 5·줄기 5·이끼 1, 충돌·쿼리·터치 끔, 재질 = 경찰서 것 Clone). **VL 1 은 `Town2_Villa` 를 통째로 지우니 villa_place 뒤에 이것도 다시.** villa_place 만 다시 하면 남음.
  - ⚠ villa_build 의 `W`(76)·`D`·`G`·`ORG` 와 겹치지 않게 변환은 `Wv`/`Wvi`, NOGO·옥탑 표는 도우미 exec 전에 만들고 assert.
  - NOGO: `openings()` 의 창·깨진 창·문 99곳 (벽에서 ±2.5, 무너진 구멍 rag 은 허용) + 현관·차양, 베란다 바닥 위 7·마당 계단, 대문, 북쪽 담 틈, 전망대 샛길, 동쪽 담 바깥 (절벽 계단 길), 놀이터, 정자, 잔해 비탈 윗면 위 7 (`ramp_h`), 옥상 가운데 (가장자리 7 안쪽), 건물·옥탑·옥탑방 속.
  - 자리: 서쪽 동 서벽(그늘 골목)·동쪽 동 동벽이 가장 무성하고 옥상 모서리로 넘어감, 남쪽(절벽) 모서리·집 사이 기둥 + 베란다 난간에서 늘어짐, 북쪽 정면·놀이터 쪽은 모서리 조금, 동쪽 동 서벽 북쪽(무너진 모서리 위). 담 안팎 (동쪽 바깥 빼고) 오르기·늘어짐·꼭대기 무더기, 땅 덤불, 잔해 옆 더미 덤불. 이끼 = 옥상 난간벽 밑 띠에 몰고 가운데 조금, 옥탑 지붕, 현관 차양, 베란다 끝, 담 꼭대기, 잔해 더미, 벽 밑.
  - 검사 (Blender): 잎 13,520 (잎 5.4만 + 줄기 1.4만 + 이끼 2.3만 삼각형), 관통 0 · 안쪽 잎 0 · 막는 자리 0 · 빈 줄기 최대 1.20 · 잎 없는 메시 0. 미리보기 `i1_sw … i8_fence` (줄기 빨강) 로 창·문 비어 있음·드러난 줄기 없음 확인. Studio: 11/11, 범위 x −297..−68 · y 104.45..159.6 · z −2062..−1961, VL 2 = 겹침 0·지형 0·길 61/61 (덩굴은 충돌 꺼짐이라 VL 2 와 무관, 실제 검사는 Blender 줄). 담 밖 땅 높이 104.5 (Studio 로 잼).
