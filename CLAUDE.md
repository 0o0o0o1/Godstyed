# Godstyed — Roblox "도시" 존 제작 작업 폴더

Roblox Studio(MCP) + Blender(MCP)로 포스트 아포칼립스 맵 존을 만드는 작업 폴더.
여러 컴퓨터에서 이어서 작업하므로 이 저장소(https://github.com/0o0o0o1/Godstyed)가 기준이다.

## 시작할 때
1. `git pull` 로 최신 상태를 받는다.
2. 진행 중인 작업의 인수인계 문서를 먼저 읽는다: **`docs/zones/Town_이어서할일.md`** (마을 야외 맵, 2026-12-09 기준). 끝난 절은 `Town_기록.md` — 필요할 때 grep 으로만.
   공장 place·패키지 코드 기록은 `Factory_이어서할일.md`(365KB, 통째로 읽지 말고 grep 으로 필요한 절만), 설계는 `Factory_계획서.md`. 운하 창고 존 `Zone_CanalWarehouse_이어서할일.md` 는 보류, 규칙 참고용.
   **새 Claude 계정이나 새 PC 라면 먼저 `docs/setup/새계정_준비.md`** (스킬·MCP·기억 메모 맞추기).
3. Blender→Roblox 에셋 작업은 `.claude/skills/blender-to-roblox/` 규칙을 따른다. 공장 에셋 생성 함수(배관·트러스·타워·갤러리 등)는 `scripts/factory_kit.py` 를 Blender 세션마다 한 번 붙여 넣어 쓴다.

## 작업이 끝날 때마다 (필수)
- 한 단계(에셋 하나, 문서 수정 등)가 끝날 때마다 `docs/zones/..._이어서할일.md` 를 갱신하고
  **커밋 + `git push`** 한다. 다른 컴퓨터에서 바로 이어 할 수 있게 하기 위함.
- 다 끝난 절은 인수인계 문서에서 `..._기록.md` 로 옮겨 인수인계를 짧게 유지한다 (새 세션이 매번 읽음).
- 다른 세션(하위 세션)이 남길 메모·넘길 단락은 저장소 `docs/handoff/` 에 파일로 쓰고 커밋한다 (앱 데이터 폴더에 두면 다음 세션이 못 찾음).
- 커밋 메시지는 한국어로 짧게 (예: `쓰러진 크레인 에셋 추가, 인수인계 갱신`).
- `exports/` 의 FBX·PNG는 올리지 않는다(.gitignore). 텍스처 업로드 ID는 `exports/texture_ids.json` 에 기록해 올린다.
  다른 PC에서 원본 FBX/PNG가 필요하면 Blender에서 다시 굽거나 Studio의 `ServerStorage.Assets` 를 쓴다.

## 크레딧 절약 (2026-12-09 사용자 지시)
비용 대부분은 긴 대화를 도구 호출마다 다시 읽는 것(캐시 읽기)이다. 그래서:
1. **세션을 짧게**: 한 단계(에셋 하나, 텍스처 한 묶음 등)가 끝나 인수인계 갱신 + 커밋 + 푸시를 하면, 그 세션에서 다음 단계로 넘어가지 말고
   wrap_up 질문으로 **"새 세션에서 이어 하기"** 를 첫 버튼으로 권한다. 그 전에 인수인계 문서에 다음 세션이 바로 시작할 수 있을 만큼
   (파일·함수 이름, 좌표, 정한 수치, 다음 할 일 순서) 적어 둔다. 사용자가 "여기서 계속"을 고르면 그대로 이어 한다.
   새 세션 첫 말은 "인수인계 문서 보고 <할 일> 이어서" 면 충분하다.
2. **반복 호출은 스크립트 하나로**: 같은 도구를 여러 번(이미지 업로드·작업 확인 폴링 등) 부르지 말고 명령 한 번으로 묶는다.
   - 이미지 업로드: `python scripts/upload_images.py <묶음키> <png...> [--prefix X_] [--lua]` — 그룹 업로드 → 승인 확인 → `exports/texture_ids.json` 기록까지 한 번. 환경 변수 `ROBLOX_API_KEY` 가 없으면 그때만 MCP `open_cloud_invoke` 로 하고, 사용자에게 키를 넣어 달라고 한 번 알린다 (키는 Claude 가 넣지 않음).
   - 큰 Luau(수만 자)는 대화로 붙여 넣지 말고 `python scripts/upload_luau.py <이름> <lua>` → 모델 에셋으로 올려 Studio 에서 `InsertService:LoadAsset` + `loadstring` (Studio HTTP 는 localhost·github 막힘).
   - Studio 작업도 한 `execute_luau` 안에서 여러 개를 처리하고, 결과는 숫자·실패 목록만 돌려받는다.
   - 명령 출력·파일 읽기는 `tail`·`grep`·줄 범위로 필요한 줄만, **한 번에 약 200줄 이하**.
   - **여러 개를 처리하거나 20초 넘게 걸리는 명령에는 진행 막대를 붙인다** (2026-12-20, 사용자가 작업 중인지 보이게 해 달라고 해서 만듦): 스킬 `progress-bar`, 도구 `scripts/progress.py`. 숫자는 스크립트가 스스로 올림 — 숫자를 보려고 도구를 부르지 않는다. 이상하면 `python scripts/progress.py doctor`. 도구를 고치면 `python scripts/tests/test_progress.py`(약 30초) 통과 + 설명서는 `scripts/progress_share/SKILL.ko.md` 를 고친 뒤 `python scripts/progress_share/make_zip.py` (스킬 폴더의 SKILL.md 는 여기서 만들어짐).
3. **1시간 넘게 쉬었으면 이어 하지 말고 새 세션** (2026-12-19): 캐시가 사라져 긴 대화를 통째로 다시 쓰는 값이 든다.
4. **화면 캡처는 확인할 자리만 묶어서 2~3장**.
5. **새 세션에서 읽을 문서(인수인계)의 첫 줄은 1,000자 이하**, 문서 전체는 40KB 이하로 유지. 옛 내력은 덧붙이지 말고 `Town_기록.md` 로 옮긴다.

## Claude 기억 메모 (2026-12-08, 계정 두 개로 작업)
- 기억 메모는 계정마다 따로 저장되므로, 메모를 새로 쓰거나 고치거나 지우면 **`docs/setup/memory/` 에도 똑같이 반영해 커밋 + 푸시**한다 (`MEMORY.md` 포함).
- 다른 계정은 `scripts/setup/new_account_setup.ps1` 을 실행해 받는다.

## Roblox 패키지 스크립트 수정 규칙 (2026-11-21 사용자 지시)
- 패키지 코드는 **마을 플레이스(Godstayed, 133122559439695)에서만** 수정하고, 게시는 사용자가 직접 한다.
- 수정은 `multi_edit` 으로 하고, 끝나면 `execute_luau` 로 Source 를 한 번 다시 써서(내용 + `"\n"` 후 원래 내용) 패키지 수정 표시를 띄운다.
  - **2026-12-04: 이것만으로는 수정 표시가 안 떠 사용자가 "최신이라 게시가 안 된다"고 함.** 고친 방법: Source 를 `원래 내용.."\n"` 으로 **남겨 두고** 같은 실행에서 `ChangeHistoryService:SetWaypoint("...")`. 스크립트가 아닌 것(예: Assets 에 MCP 로 넣은 모델)은 `Parent=nil` 후 다시 넣고 속성 하나 바꾼 뒤 SetWaypoint. 탐색기 아이콘에 노란 점이 생기고 오른쪽 클릭에 "패키지에 게시"가 보이면 됨 (computer-use 로 확인 가능, 게시는 누르지 않음).
  - 게시됐는지는 Open Cloud `GET /assets/v1/assets/<패키지ID>/versions?maxPageSize=2` 로 최신 버전 시각을 보고, 내용은 `InsertService:LoadAsset(<패키지ID>)` 로 받아 비교.
- 그 스크립트 탭이 Studio 에 열려 있으면 Source 수정이 되돌아가고, "자동 업데이트 비활성화" 확인 창이 뜨면 Studio 가 응답하지 않으니 사용자에게 확인을 눌러 달라고 한다.
- 작업이 끝나면 게시할 패키지 이름을 알려 준다.
- **코드 실행 시 불러오기 (2026-11-27)**: 각 place 의 서버/클라 `Main`(원본 `scripts/start/ServerMain.lua`·`ClientMain.lua`)이 서버 시작 때 코드 패키지 최신 게시 버전을 `InsertService:LoadAsset` 으로 받는다 → 코드 수정은 **패키지 게시만** 하면 모든 place 의 새 서버에 반영 (place 재게시 불필요, 맵을 바꿀 때만 place 게시). Studio 에서는 **마을만** 받지 않음(편집 사본으로 시험, 받으려면 Main 속성 ForceLiveCode) — 다른 place 는 Studio 플레이에서도 최신 게시본을 받으니, 마을에서 고친 것은 게시해야 다른 맵 테스트에 나온다. 새 place 를 만들면 이 두 Main 을 넣는다.
- 공장 전용 코드도 패키지 안에 있다 (2026-11-21 옮김): Services `FactoryRaid`·`FactoryHazards` (Shared `PlaceConfig.SERVICE_PLACE` 로 공장에서만 시작), Controllers `FactoryCrateOutlineController`·`FactoryFireHudController`·`FactoryLightFXController` (init 에서 공장 place 가 아니면 바로 끝). 원본은 저장소 `scripts/packages/<패키지>/<이름>.lua` — 마을 place 에서 고친 뒤 이 파일도 같이 고친다.

## 폴더 구조
| 경로 | 내용 |
|---|---|
| `docs/zones/` | 존별 계획서 · 인수인계(이어서 할 일) |
| `.claude/skills/` | 프로젝트 스킬 + 외부 스킬. 목록·출처·라이선스·설치 내력은 `docs/setup/스킬_설치내력.md`. **설치 규칙**: `npx skills add ...` 로 받은 뒤 `.claude/skills` 에 링크가 생기면 실제 폴더로 바꾸고 `.agents`·`skills-lock.json` 은 지움 (여러 PC 에서 git 으로 씀). 외부 Blender 스킬의 `scripts/*.py`는 참고만(실행 안 함), Roblox 규칙은 blender-to-roblox 가 우선. |
| `scripts/` | 몬스터 등 에셋 생성 스크립트. **Blender MCP 안전 모드는 2026-11-20부터 끔** → `exec(open(r"<저장소>\scripts\...py", encoding="utf-8").read())` 한 줄로 실행 (붙여 넣기 금지, 비용 절약) |
| `exports/` | Blender 내보내기 결과 (texture_ids.json만 저장소에 포함) |
| `.mcp.json` | Blender MCP 서버 설정 (uvx 필요) |

## 사용자 선호
- 한국어로 보고, 단계마다 결정 질문 → 작업 → 보고. **보고용 Studio 스크린샷은 찍지 않음** (2026-11-18 사용자 지시). 텍스처 로드 등 문제가 의심될 때만 확인용으로 찍음.
- 품질 기준: "무조건 높은 퀄리티".
