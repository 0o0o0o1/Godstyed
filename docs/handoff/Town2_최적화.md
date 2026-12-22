# Town2 최적화 — 인수인계

> **지금 상태 (2026-12-22)**: 폐차 반투명 1,120조각을 모두 합침 — 1단계 전조등·후미등(560 → 88), 3단계 유리·금 간 앞유리(560 → 87). 가장 무거운 자리 드로우콜 1단계 −162, 3단계 −346. 2단계 차체 줄이기는 **만들었지만 되돌림** (6절: 새 메시에 먼 거리 간략화가 안 생겨 오히려 무거움). 스폰 고침(0절). **place 저장 전 (사용자가 저장)**. 사용자 지시: 화질은 그대로, 효과 큰 순서대로 진행. 스킬 `.claude/skills/roblox-map-optimize`.
> **다음 (새 세션)**: 4절 순서 4번 — 큰 건물(사무실 빌딩·대형 마트·병원·상가) 반투명 조각을 재고 같은 방법으로 합치기.

## 0. 스폰 고침 (2026-12-22, 사용자 요청 "스폰 위치 임의로 바꿔줘")
- 원인: 맵에 SpawnLocation 이 없고 `workspace.RaidSpawns` 가 비어 있었음 → 원점(0,0,0)에 생겨 맵 밖으로 떨어짐 (y −500 에서 사라짐). 이 place 에서는 Raid 의 도착 자리 옮기기가 돌지 않음.
- 넣은 것: `workspace.Town2_Spawn` (SpawnLocation, 6×1×6, 투명·충돌 끔·Neutral, 위치 (440, 1.1, −1460.5) 도로 위) — 플레이로 캐릭터가 (440, 4, −1460) 에 생기는 것 확인.
- 같이 넣은 것: `workspace.RaidSpawns.Spawn1~6` (투명 4×1×4, Raid 가 도는 place 에서 쓰는 도착 자리): (440,1.6,−1460.5) (718,25.1,−1775.7) (−464.5,1.6,−1306) (−226,1.6,−1411.5) (−34,1.6,−1339.6) (−690,1.6,−1198.5).
- 되돌리기: 두 가지를 지우면 끝 (`Town2_Spawn`, `RaidSpawns` 아래 Spawn1~6).

## 1. 재는 법 (다음 세션도 이대로)
- 플레이 켜기 → Client 에서: `PlayerGui.Intro.Enabled=false`, `Camera.IntroBlur.Enabled=false`.
- **Intro 스크립트가 매 프레임 카메라를 맵 밖(2375,224,−2727)으로 옮김** → `RunService:BindToRenderStep("MeasureCam", Enum.RenderPriority.Last.Value+50, function() cam.CameraType=Scriptable; cam.CFrame=_G.MCF end)` 로 고정하고 `_G.MCF` 만 바꿈.
- `SceneAnalysisService:GetTriangleCompositionAsync()` 값은 **천천히 따라옴 → 카메라를 옮기고 3.5~5초 기다린 뒤** 읽기. 그림자(Shadows) 값은 0 과 300만 사이를 오가니 따로 본다.
- 묶음별 무게 = Client 에서 그 폴더를 잠깐 `Parent=nil` 로 하고 잰 값과의 차이 (재는 동안 값이 조금씩 흘러 작은 묶음은 ±127 드로우콜·±7.7만 삼각형쯤 잡음).
- 스트리밍 켜져 있음 → 먼 자리는 `LocalPlayer:RequestStreamAroundAsync(pos, 8)`.

## 2. 잰 결과 (2026-12-22, 마을 place 82342558870429)
### 자리별 (눈높이, 4방향 중 가장 무거운 쪽, 그림자 뺀 값; 기준 ≈ 삼각형 80만·드로우콜 600)
| 자리 | 방향 | 삼각형 | 드로우콜 |
|---|---|---|---|
| (−690, 2, −1198) | 동 | 329만 | 2,621 |
| (−440, 0, −1393) | 동 | 242만 | 2,025 |
| (42, 24, −1585) | 동 | 157만 | 1,551 |
| (−337, 0, −1483) | 동 | 171만 | 1,491 |
| (440, 2, −1460) | 동 | 73만 | 913 |
| (0, 0, −1900) | 동 | 32만 | 368 |
| (620, 0, −1489) | 서 | 52만 | 345 |
그림자: 잡힐 때 삼각형 280만~310만 · 드로우콜 1,300 (CastShadow 켠 것 중 두께 0.3 미만 납작한 것 3,580개, 크기 3 미만 작은 것 5,228개).

### 가장 무거운 자리 (−690, −1198 동) 에서 묶음을 빼 본 값 (잡음 빼기 전)
| 묶음 | 삼각형 | 드로우콜 | 개수 |
|---|---|---|---|
| Props.Wrecks (폐차 240대) | 55만 | 691 | MeshPart 2,520, 반투명 유리 864 |
| Props.WrecksOverpass (폐차 72대) | 29만 | 376 | MeshPart 752, 반투명 256 |
| Buildings.사무실 빌딩 | 41만 | 285 | 파트 2,167 (투명 충돌 2,046) |
| Buildings.대형 마트 + 주차장 | 21만 | 274 | 반투명 192 |
| Buildings.병원 본관 | 32만 | 200 | |
| Props.RoadPaint (도로 칠) | 7만 | 200 | 알파 SA 3,508 |
| Buildings.상가 4채 | 32만 | 174 | |
| Buildings.길모퉁이 카페 | 16만 | 177 | |
| Props.StreetFurniture | 11만 | 164 | 정밀 충돌 511 |
| Buildings.시청 | 27만 | 156 | |
| Props.WallRubble12 | 21만 | 151 | |
| Props.CurbDamage8 / SidewalkDamage5 | 7만 / 6만 | 152 / 152 | SidewalkDamage5 알파 SA 3,760·그림자 1,752 |
| Props.SidewalkWeeds7 | 8만 | 100 | 알파 SA 4,197 |

### 그 밖
- 파트 전체 46,693 (Town2_Props 21,408 · Buildings 6,754). MeshPart RenderFidelity 는 거의 Automatic(23,992), Precise 102.
- Town2 안에 스크립트·조명·파티클 없음. 스크립트 VM 12.7MB (가장 큰 것 LanguageData 1.1MB).
- 텍스처 메모리 256MB (Studio 클라이언트 기준), BaseParts 376MB.
- 콘솔에 `TexturePack asset creation has failed ... DependenciesPermissionDenied` 가 많이 뜸 → PBR 텍스처가 게임에서 안 보일 수 있음 (따로 확인할 일).

## 3. 1단계: 폐차 전조등·후미등 합치기 (2026-12-22 끝, place 저장은 사용자)
- 폐차 반투명 1,120조각이 드로우콜 857 (불투명 2,152조각은 160) — 같은 자리에서 있음→뺌→있음으로 잼.
- 반투명 4종: 유리 T0.35 3c464c · 금 간 유리 T0.25 a5aaa5 · 전조등 T0.20 cdc8b4 · 후미등 T0.15 82201a (모두 Glass, 텍스처 없음, 각 280).
- 합친 것: 전조등·후미등 **560조각 → 88 MeshPart** `workspace.Town2_WreckLights_Merged` (묶음 = 투명도 × 192 스터드 칸, 속성 Pieces). 원래 조각은 `ServerStorage.Town2_WreckLights_Original` (조각마다 ObjectValue `OrigParent`).
- 방법: Studio 안에서 EditableMesh 로 합쳐 `AssetService:CreateAssetAsync(em, Enum.AssetType.Mesh, {CreatorId=597081155, CreatorType=Group})` 로 바로 올림 (Blender·데이터 꺼내기 없음). 메시 ID 88개는 `scripts/town2_wreck_lights_merge.lua` DATA.
- 배치: `scripts/town2_wreck_lights_merge.lua` (에셋 77401184081951, StringValue 안 소스) — `_G.WLM_STAGE=1` 놓기 / `0` 되돌리기. Ctrl+Z 웨이포인트 "Town2 wreck lights merged".
- **함정**: 합친 메시는 테두리 상자 가운데가 아니라 **만들 때 기준점(원점)** 에 놓아야 맞음. 상자 가운데에 놓았더니 전조등이 차 옆으로 몇 스터드 밀림 → 고침 (스크립트는 조각들 Position±Size 상자 가운데에 놓음).
- 확인: 같은 자리 캡처 전후 같음 (차 198 앞 전조등, 보도 옆 폐차 줄). 숫자 (−690,−1198 동, 그림자 뺌, **같은 플레이에서 전후 번갈아 2번**): 드로우콜 2,038 → **1,876** (−162, 8%), 삼각형 316.0만 → 317.3만. (처음 적었던 2,425~2,620 → 2,032 는 서로 다른 플레이의 값이라 틀림.)
- 처음에 "유리는 합치면 어두워진다"고 적었으나 자리 실수가 섞인 시험이라 틀림 → 3단계(7절)에서 합침. 꼭짓점 색 알파가 안 먹는다는 시험도 같은 상태에서 한 것이라 확실하지 않음.

## 4. 다음 할 일 (효과 큰 순서, 화질 그대로)
1. ~~폐차 전조등·후미등~~ (끝)
2. ~~폐차 유리·금 간 유리~~ (끝, 7절)
3. 고가 위 폐차(WrecksOverpass)는 1단계에 이미 포함됨.
4. 큰 건물(사무실 빌딩·대형 마트 192 반투명·병원·상가)의 반투명 조각 — 같은 방법으로 반투명 수부터 재기.
5. 도로 칠(RoadPaint 알파 SA 3,508) — 같은 텍스처·SA 끼리 합치기.
- 하지 않기로 한 것: 바닥에 누운 납작한 조각 그림자 끄기 (1,133개 꺼도 그림자 드로우콜 약 30 줄어 효과 없음).

## 5. 메시별 삼각형 순위 (2026-12-22, 읽기만 함)
- Town2 보이는 MeshPart 메시 1,801종, 삼각형 합 (삼각형 × 쓰인 수) **812만** + 일반 파트 8,270개 약 22만. 34종은 읽기 실패 (권한 추정, 순위에서 빠짐).
- 빠르게 읽는 법: `CreateEditableMeshAsync` 를 `task.spawn` 10개로 동시에 → 1,051종 68초 (하나씩이면 300종 213초).
- 묶음별: Props.Wrecks 183만 · WrecksOverpass 55만 · 사무실 빌딩 31만 · Warehouse 30만 · 병원 27만 · WallRubble12 27만 · Overpass7 27만 · Villa 26만 · SidewalkWeeds7 26만 · 상가 4채 24만.
- 메시 순위 (삼각형 × 개수): 폐차 차체 8종이 1~8위 — Pickup_Rust_Body 5,304×49 · Van_Rust_Body 4,988×52 · Sedan_Rust_Body 4,716×51 · Hatch_Rust_Body 4,348×51 · Pickup_Crash 5,304×26 · Sedan_Crash 4,716×27 · Van_Crash 4,988×23 · Hatch_Crash 4,348×24 (+ Burnt 4종 각 ×9~11). 차체만 약 160만.
  그다음: WR_Heap_L_White 2,130×37 · PS_Tree1_Leaves 15,680×5 · WR_Heap_M_White 1,534×46 · RD_Pothole_A 879×78 · RG_Tuft_A 240×267 · CC_Tree6_Leaves 12,800×5 · Wreck_*_Interior·Trim 800~1,200×51 · Hydrant_Kit 1,160×45.
- 다음 후보: 폐차 차체 12종을 Blender 에서 모양 그대로 줄이기 (평면 정리·숨은 면 지우기, 원본 `scripts/wreck_kit_build.py`). 같은 메시를 갈아 끼우면 맵 전체에 한 번에 적용됨.

## 6. 2단계: 폐차 차체 12종 줄이기 — 만들었지만 되돌림 (2026-12-22)
- **지금 맵은 원래 차체** (341개 모두 원래 MeshId 로 되돌리고 확인).
- 만든 것: `scripts/wreck_body_lod.py` → `exports/wreck/lod/WreckLod_*.fbx` → 그룹 모델 12개(`exports/texture_ids.json` `_models` 의 WreckLod_*). 차체 삼각형 61~77% 로 줄임, 표면 어긋남 최대 0.05 스터드, 크기·위치·UV 원래와 같음, 법선 다른 꼭짓점 0.1~0.4%. 가까이·중간 캡처 두 자리 전후 같음. 아랫면·바퀴집은 남김 (사용자: 뒤집혔을 때 보임).
- 갈아 끼우기: `scripts/town2_wreck_body_lod.lua` (에셋 71773319260429) `_G.WBL_STAGE=1` 줄인 것 / `0` 원래.
- **되돌린 까닭**: 같은 플레이에서 번갈아 재니 (−690,−1198 동) 삼각형 원래 317.3만 / 줄인 것 325.7만 (+8.3만). 원래 메시는 멀면 RenderFidelity Automatic 이 절반으로 간략화하는데 (24대: 300 이하 116,136 → 450 이상 58,062), 새 메시는 3,000 스터드에서도 그대로 (77,664). 가까이만 33% 이득.
- 까닭은 확인 못 함: 올린 직후라 간략화 메시가 아직 안 만들어졌을 수 있음.
- **다시 해 볼 때**: 먼저 줄인 메시 12종을 거리 600 에 놓고 삼각형을 잼 (한 대 약 3,300 이면 아직 간략화 없음, 절반쯤이면 생긴 것). 생겼으면 STAGE 1 → 같은 플레이 번갈아 재기로 확인 후 둠. 안 생기면 두지 않음.
- 5절의 합 812만은 간략화 전 숫자라 **화면에 그려지는 양이 아님**. 이 자리에서 차체가 실제로 차지한 것은 약 39만.

## 7. 3단계: 폐차 유리·금 간 앞유리 합치기 (2026-12-22 끝, place 저장은 사용자)
- 옆·뒷유리 T0.35 280조각 + 금 간 앞유리 T0.25 280조각 → **87 MeshPart** `workspace.Town2_WreckGlass_Merged` (192 스터드 칸 × 투명도). 원래 조각은 `ServerStorage.Town2_WreckGlass_Original` (ObjectValue `OrigParent`). 원래 유리도 충돌·총알 판정이 없던 것이라(CanCollide·CanQuery 모두 false) 게임 동작은 그대로.
- 배치: `scripts/town2_wreck_glass_merge.lua` (에셋 116701632811547, StringValue 안 소스) — `_G.WGM_STAGE=1` 놓기 / `0` 되돌리기. 메시 ID 는 스크립트 DATA.
- 숫자 (**같은 플레이에서 번갈아**, 그림자 뺌): (−690,−1198 동) 3번 — 드로우콜 2,279 → **1,932** (−346, 15%), 삼각형 322.9만 → 326.0만 (+1%, 새 메시에 먼 거리 간략화가 없어서). (−236,−1411 서) 2번 — 919 → **814** (−11%), 113.3만 → 114.0만.
- 모양: Edit 3자리·플레이 2자리 전후 캡처. 앞유리를 통과해 뒷유리가 겹쳐 보이는 자리도 창 밝기 같음 (Edit 평균색 차이 0~0.2/255). **예전 "어두워짐" 은 합친 메시를 상자 가운데에 놓아 밀린 탓** — 두 유리는 같은 면이 아니라 앞창/옆·뒷창으로 나뉘어 있음.
- 다른 점 하나: Roblox Glass 재질의 희미한 긁힌 무늬 위치가 달라짐 (무늬가 파트 기준 좌표로 깔림). 대비를 5배 키워야 보이는 정도(2~3/255).
- **재는 함정**: 플레이 중에는 해가 움직여 몇 초 사이 창 밝기가 90 → 141 로 변함 → 전후 캡처를 비교할 때는 전·후·전·후로 찍어 시간 탓인지 가를 것. `screen_capture` 뒤 카메라가 Fixed 로 바뀌니 자리마다 Scriptable 로 다시 맞출 것.
