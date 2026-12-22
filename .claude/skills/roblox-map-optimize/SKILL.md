---
name: roblox-map-optimize
description: Roblox 맵(Town2 등)을 보이는 모양은 그대로 두고 가볍게 만드는 법 — 플레이 중 삼각형·드로우콜을 믿을 수 있게 재는 절차(Intro 카메라 고정, 값 따라오기 기다림, 있음→뺌→있음), 무엇이 무거운지 가르는 법(반투명/불투명/그림자), 화질을 안 떨어뜨리는 줄이기(같은 속성 반투명 조각을 구역별로 한 메시로 합치기)와 하지 말 것. "최적화", "렉", "드로우콜", "무거운 곳", "프레임", "가볍게" 라고 하면 쓴다.
---

# Roblox 맵 최적화 (모양 그대로)

먼저 Roblox 스킬 `rbx-scene-analysis` (SceneAnalysisService 질의 모양)를 읽는다. 이 스킬은 이 프로젝트에서 겪은 함정과 정한 규칙만 적는다. 기록·숫자는 `docs/handoff/Town2_최적화.md`.

## 1. 재기 — 함정부터
1. **스폰**: 캐릭터가 맵 밖에 생기면 맵이 스트리밍되지 않는다. 마을 place 는 `workspace.Town2_Spawn` (SpawnLocation) 이 있어야 한다.
2. 플레이 켜고 Client 에서 `PlayerGui.Intro.Enabled=false`, `Camera.IntroBlur.Enabled=false`.
3. **Intro 스크립트가 매 프레임 카메라를 맵 밖으로 옮긴다** → CameraType 만 바꾸면 안 된다. 반드시
   `RunService:BindToRenderStep("MeasureCam", Enum.RenderPriority.Last.Value+50, function() cam.CameraType=Enum.CameraType.Scriptable; cam.CFrame=_G.MCF end)` 로 고정하고 `_G.MCF` 만 바꾼다.
4. `GetTriangleCompositionAsync()` 값은 **천천히 따라온다**: 카메라를 옮기거나 무엇을 숨긴 뒤 **4초** 기다리고 읽는다 (1초면 앞 화면 값이 섞임).
5. **그림자(Shadows) 값은 몇 초마다 한 번만 잡힌다** (나머지는 0). 그림자는 0.5초마다 24번 읽어 가장 큰 값으로 비교한다. 다른 값은 그림자를 뺀 값으로 본다.
6. 묶음 무게 = 같은 자리에서 **있음 → 뺌 → 있음** 세 번 재고 `(있음1+있음2)/2 − 뺌`. 한 줄로 여러 묶음을 빼 보면 값이 흘러 묶음마다 ±127 드로우콜쯤 잡음이 붙는다.
   빼기는 Client 에서 `Parent=nil`(묶음 통째) 또는 `LocalTransparencyModifier=1`(일부 파트만). 플레이를 끄면 다 돌아온다.
7. 스트리밍이 켜져 있으면 먼 자리는 `LocalPlayer:RequestStreamAroundAsync(pos, 8)` 를 먼저.
8. 한 `execute_luau` 는 5분 안에 끝나게 (자리 7곳×4방향 ≈ 2분). 넘으면 나눈다.
9. **전후 비교는 반드시 같은 플레이 안에서 번갈아 (전→후→전→후)**. 플레이를 새로 켜면 같은 자리도 삼각형 295만~329만, 드로우콜 수백이 달라져 비교가 안 된다 (2026-12-22, 1단계 효과를 3배쯤 크게 잘못 보고함).
10. 기준 (대략, 판정 아님): 그림자 뺀 삼각형 80만·드로우콜 600 안팎이면 대부분 기기 60fps.

## 2. 무엇이 비싼지 가르기
- 반투명(0<Transparency<1) 파트는 **한 개가 드로우콜 하나**에 가깝다 (같은 메시라도 묶여 그려지지 않음). 불투명은 같은 메시끼리 묶여 싸다.
  예: 폐차 312대의 반투명 1,120개 = 드로우콜 857, 불투명 2,152개 = 160.
- 그래서 먼저 볼 것: 묶음별 **반투명 파트 수**, 알파 SA(AlphaMode=Transparency) MeshPart 수.
- 완전 투명(Transparency=1) 충돌 파트는 그리지 않는다 → 그리기 비용 아님 (물리·메모리만).
- RenderFidelity 는 Automatic 이면 이미 멀리서 줄여 그린다 (폐차는 300~450 스터드 사이에서 절반).
- **새로 올린 메시는 이 간략화가 없을 수 있다** (올린 직후 3,000 스터드에서도 그대로였음, 나중에 생기는지는 미확인). 메시를 갈아 끼우기 전에 거리 600 에 놓고 삼각형이 줄어드는지 먼저 잰다. "삼각형 수 × 개수" 순위는 그려지는 양이 아니다.

## 3. 모양 그대로 줄이는 법 (순서대로 해 볼 것)
1. **같은 속성 반투명 조각을 구역별로 한 MeshPart 로 합치기** — 가장 큰 효과.
   - 묶음 키 = Material·Color·Transparency·Reflectance·TextureID/SA 가 **모두 같은 것** × 구역 격자 (약 96 스터드). 다르면 절대 섞지 않는다 (투명도를 평균 내지 않음).
   - 반투명과 불투명은 섞지 않는다.
   - 흐름 (가장 쉬움, 폐차 전조등 때 씀 — `scripts/town2_wreck_lights_merge.lua`): Studio 안에서 `AssetService:CreateEditableMeshAsync(Content.fromUri(MeshId))` 로 원래 메시 읽기 → 조각마다 `rel = CFrame.new(-기준점) * part.CFrame`, 꼭짓점 `rel * ((v - 원래 상자 가운데) * (Size / 원래 상자 크기))`, 법선 `(rel.Rotation * (n / 크기비)).Unit` → 새 EditableMesh 에 모음 → `AssetService:CreateAssetAsync(em, Enum.AssetType.Mesh, {Name, Description, CreatorId=597081155, CreatorType=Enum.AssetCreatorType.Group})` 로 바로 올림 (데이터 꺼내기·Blender 없음, 한 개 몇 초) → `CreateMeshPartAsync(Content.fromAssetId(id), {CollisionFidelity=Box, RenderFidelity=Precise})` → 속성 복사 (CanCollide·CanQuery·CanTouch=false, CastShadow·Material·Color·Transparency·Reflectance 원래대로).
   - **놓는 자리 = 기준점** (메시 상자 가운데가 아님). 상자 가운데에 놓으면 그만큼 밀린다 (전조등이 차 옆으로 빠짐, 2026-12-22).
   - 텍스처·UV 가 있는 조각은 바닥 낡음 때처럼 Blender 흐름(`scripts/floor_wear_merge.py`)도 있음.
   - 꼭짓점 색(AddColor 알파)으로 투명도 다른 층을 한 메시에 넣는 방법은 한 번 시험해 안 됐지만, 자리 실수가 있던 때라 확실하지 않다.
   - 원래 조각은 지우지 않고 ServerStorage 보관 폴더로 옮기고, 되돌리는 STAGE 0 을 배치 스크립트에 둔다.
   - 확인: 합친 꼭짓점 ↔ 원래 위치 어긋남 0.01 스터드 미만, 전후 같은 자리 캡처 2~3장, 전후 드로우콜.
   - **겹쳐 보이는 반투명도 합칠 수 있다, 단 투명도별로 따로 합치고 캡처로 확인**: 폐차 앞유리(0.25)와 옆·뒷유리(0.35)를 각각 합쳐도 창 밝기가 같았다 (2026-12-22). 창이 어두워지거나 이중으로 보이면 순서 문제보다 **놓는 자리 실수**를 먼저 의심한다. 같은 면에 딱 붙은 층(데칼·얼룩)은 아직 시험 안 함 → 한 칸만 먼저 시험.
   - 재질 무늬는 파트 기준 좌표로 깔리므로 합치면 위치가 달라진다 (Glass 의 희미한 긁힘은 눈에 안 띔). 무늬가 뚜렷한 재질(벽돌·나무·콘크리트)은 이 방법으로 합치면 눈에 띌 수 있으니 한 칸 시험부터.
   - 캡처 비교: 플레이 중에는 해가 움직여 몇 초 사이에도 밝기가 크게 변한다 → 전·후·전·후로 찍거나 Edit 에서 찍고, 창 부분 픽셀 평균을 비교한다. `screen_capture` 뒤에는 카메라가 Fixed 로 바뀌니 자리마다 Scriptable 로 다시 맞춘다.
   - 스트리밍: 합친 메시는 구역 가운데 기준으로 들어오고 나간다. 격자가 반경(StreamingTargetRadius)보다 훨씬 작으면 눈에 띄지 않는다.
2. 알파 SA 바닥 조각(도로 칠·보도 얼룩·잡초)도 같은 방법으로 합친다 (텍스처·SA 색이 같은 것끼리).
3. 불투명 메시가 많은 것(차 한 대 11조각 등)은 차종별로 합쳐도 되지만, 이미 같은 메시끼리 묶여 그려지면 효과가 작다 — 먼저 2절 방식으로 재 보고 정한다.

## 4. 하지 말 것 (화질이 떨어지거나 효과가 없음)
- 그림자 끄기: 바닥에 붙어 누운 납작한 조각 1,133개를 꺼도 그림자 드로우콜이 약 30 줄었을 뿐 → 하지 않음. 서 있는 것의 그림자는 모양을 바꾼다.
- 투명도·재질·색을 비슷한 값으로 맞춰 합치기, 조각 지우기, 텍스처 해상도 낮추기, RenderFidelity 를 Performance 로 낮추기 — 사용자가 따로 허락할 때만.
- SLIM(`Model.LevelOfDetail=SLIM`)은 스트리밍으로 빠진 먼 모델에만 쓰인다 (베타, Team Create 필요). 가까운 화면은 못 줄인다.

## 5. 지금까지 결과 (Town2)
- 폐차 전조등·후미등 560 → 88: 가장 무거운 자리 드로우콜 2,038 → 1,876 (같은 플레이에서 잼).
- 폐차 유리·금 간 앞유리 560 → 87: 같은 자리 드로우콜 2,279 → 1,932 (−15%), 삼각형 +1% (먼 거리 간략화 없음).
- 폐차 차체 12종 삼각형 30% 줄이기: 새 메시에 먼 거리 간략화가 없어 오히려 +8.3만 → 되돌림. 자세히는 `docs/handoff/Town2_최적화.md`.

## 6. 끝날 때
- `docs/handoff/Town2_최적화.md` 에 전후 숫자·보관 폴더·되돌리는 법을 적고 커밋 + push. place 저장은 사용자가 한다.
