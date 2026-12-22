# Town2 최적화 — 인수인계

> **지금 상태 (2026-12-22)**: 재기 끝, 줄이기는 아직 시작하지 않음. 사용자가 줄일 순서를 고르는 중. 스폰 고침(아래 0절). **place 저장 전 (사용자가 저장)**.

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

## 3. 다음 할 일
- 사용자가 고른 순서대로 하나씩 줄인다. 줄이기 전후 같은 자리 캡처 2~3장 + 위 숫자 다시 재기.
- 지우거나 바꾸기 전에 ServerStorage 에 보관본을 두고, 되돌리는 법을 이 문서에 적는다.
