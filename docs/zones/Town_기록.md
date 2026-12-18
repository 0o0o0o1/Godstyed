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
