# 스토리 퀘스트 2장 — 성유물 NPC (기획안, 2026-12-02)

> 상태: **결정 반영(2026-12-02), 남은 질문 3개 답 받으면 구현.** 코드는 아직 안 고침.
> 대상: 마을 place "신이 머물렀다"(133122559439695). 패키지 코드 수정 규칙은 CLAUDE.md 를 따른다 (마을에서만 수정, 게시는 사용자).

## 1. 지금 있는 것 (Studio 마을 place 조사)

### 스토리 퀘스트 1장 (대장장이)
- `Shared.Config.StoryQuestConfig` + 서버 `Services.StoryQuest` + 클라 `Controllers.StoryQuestController`(자식 `Dialog`·`QuestTracker`·`ForgeGuide`).
- 흐름: 튜토리얼 끝(`TutorialStep == "done"`) → 대장장이에게 E → INTRO + 1단계 offer → 목표 채우면 머리 위 `!` → 말 걸면 turnIn·보상·다음 단계. 6단계(고철→강화→진주 제작→이식→5레벨→흡수), 끝나면 `done`.
- 저장 섹션 `story = { step = 단계 id | "intro" | "done", ready }`. 보상 지급 순서 = **상태 먼저 바꿈 → grant → saveNow** (두 번 받기 방지). 가방이 차면 `addItemForced`(초과 칸).
- **한 장·한 NPC 전용으로 굳어 있음**: `Config.NPC_ID`("Blacksmith"), 서버 `setupNpc` 가 `StoryNpc == NPC_ID` 만 봄, 클라 `findNpc`·`QUEST_ID "story1"`·`readyText "Return to the Blacksmith"`·배너 문구·대화창 이름/직함.
- 1장 보상 골드 합계 약 **650**, 신혈석 없음.
- 번역: Studio `LanguageData` 775~811줄 `Story.*` (⚠ 저장소 `scripts/lang/ko.tsv` 에는 이 줄이 없음 — Studio 에만 들어간 줄. 인수인계에 적힌 "Studio LanguageData 가 약 2만 바이트 큼"과 같은 문제).

### 성유물
- 데이터 `Shared.Data.Relics.*Relics` — 22개, 등급은 모두 **Divine**(등급 차이 없음), 대신 **티어 I~IV**(`relic_x@2` 식 id, 합성으로 올림). 성유물 = 스킬 하나(`skill` 필드).
- **무기 종류 제한** `weaponTypes` (`InventoryLogic.socketRelic` 이 검사):
  | 무기 | 성유물 |
  |---|---|
  | TwoHandedLight (초보자의 검) | 심판의 후광·섬광 베기·초승달 베기·삼연참·칼날 폭풍·환영 칼날 (6) |
  | TwoHandedHeavy | 대지 강타·대지 파괴자·어깨 돌진·처형자의 낙하·강철 의지 (5) |
  | Dagger | 패링·그림자 발걸음·칼날 회오리·그림자 연쇄·은신 (5) |
  | Polearm | 관통 돌격·사슬 갈고리·도약 찌르기·창 휘두르기·신의 창 (5) |
  | OneHanded | 태양불 구슬 (1) |
- 서버 `Services.Relic`: `RelicKeeper` 속성 NPC 앞에 붉은 원(반경 7), 원 안에서 창 열림. 요청 socket/unsocket/expand/exchange/merge/dismantle (서버 거리 검사 10).
- **소켓**: 초보자의 검 `baseSockets = 0`. 1번 소켓 열기 = **신혈석 1 + 1000 골드** (`RelicConfig.EXPAND_COST`). → 지금 신규 유저는 성유물을 받아도 **끼울 수 없음**.
- 튜토리얼의 성유물 장착·스킬 사용 단계는 2026-11-25 에 뺌 → **이 2장이 성유물·스킬을 처음 가르치는 곳**이 됨.
- NPC: `Workspace.Lobby.NPCs.RelicKeeper` (Humanoid·Head·HRP 있음, 대장장이에서 약 129 스터드).

### "스킬상자" = 성유물 상자
- 따로 "스킬상자" 아이템은 없음. 있는 것은 `relic_chest_shutterback_1` **"Shutterback Relic Chest I"** (`Data.Items.RelicChests`, `RelicConfig.CHESTS`): 가방에서 열면 전체 22개 중 하나가 티어 I 로 나오고 `RelicChestController` 가 여는 연출을 보여 줌. 가방이 차면 안 열림(상자 돌려놓음).
- 떨구는 보스: **상가 거리 셔터백만, 10%** (임시값). 공장 보스(foreman)는 없음. 신의 상처 보스 5종은 상자 대신 성유물을 직접 2~4% 로 떨굼.
- 한국어 이름: Studio LanguageData 에만 "셔터 갑각 성유물 상자 I" 있음 (ko.tsv 에는 없음).

## 2. 퀘스트 개요 (제안)

- 장: **CHAPTER 2 "The Relic Keeper's Gift"** (가칭, 한국어 "성유물 관리인의 선물")
- NPC: **기존 RelicKeeper** 를 퀘스트 NPC 로 씀 (새 모델·자리 없음). 이름 "Relic Keeper", 직함 "Keeper of the God's Remains"(가칭).
- 시작 조건: 저장 `story.step == "done"` (대장장이 1장 완료). 이미 1장을 끝낸 유저는 접속하면 바로 관리인 머리 위에 `?`.
- 1장 끝 연결: 대장장이 `Story.Done`·흡수 turnIn 마지막 줄을 "성유물 관리인을 찾아가 봐" 로 바꿈 + 2장 시작 전엔 패널에 "Talk to the Relic Keeper" 한 줄(선택).

## 3. 대사·단계 흐름 (**확정: B안**, 2026-12-02 사용자 — 보스는 처치 단계 없이 대사로 언급만)

| # | 단계 id | 목표(패널) | 판정 | 관리인 대사 요지 | 보상 |
|---|---|---|---|---|---|
| 0 | intro | (머리 위 ?) | 1장 done | **성유물 설명**: 신의 몸에서 떨어진 조각, 안에 스킬이 하나 깃듦 / 무기 소켓에 끼우면 그 스킬을 씀 / 성유물마다 맞는 무기 종류가 있음 → "네 검에 맞는 걸 하나 주마" | **랜덤 성유물 1** (4장 규칙) |
| 1 | expand | 무기 소켓 1칸 열기 | Relic `expand` 성공 (이미 1칸 이상이면 받자마자 ready) | "끼우려면 소켓부터. 신혈석이 필요하다 — 이번엔 내가 내어 주마" | (단계 받을 때) **신혈석 1 + 1000 골드** (확정) |
| 2 | socket | 받은 성유물 끼우기 | Relic `socket` 성공 (아무 성유물이나) | "원 안에 들어와서 소켓 창에서 끼워" | XP·골드 |
| 3 | skill | 성유물 스킬 한 번 쓰기 | Skill 시전 성공(성유물 스킬) | "로비 허수아비에 써 봐. 키는 R" | XP·골드 |
| 4 | (turnIn → done) | — | — | **보스 상자 언급(대사로만)**: "더 많은 성유물을 원한다면 보스를 쓰러뜨려라. 보스는 가끔 **성유물 상자**를 남긴다. 가방에서 열면 성유물 하나가 나온다" (+ 합성·분해·조각 교환 안내는 아래 9장 질문 답에 따라) | XP·골드 |

- 대사에서 상자는 **"성유물 상자"** 로 부름 (확정, 아이템 이름은 그대로 "셔터 갑각 성유물 상자 I").
- 관리인 말투: 대장장이(반말·친근)와 다르게 **조용하고 경건한 말투** (확정).

## 4. 랜덤 지급 규칙

확정 (2026-12-02 사용자): **TwoHandedLight 성유물 중에서, 이미 가진 것은 빼고** 뽑는다. TwoHandedLight 6개를 모두 가졌으면 **전체 중에서(가진 것 빼고)** 뽑는다. 사용자: "성유물은 중복으로 가질 수 없어".

- **1차 풀**: 심판의 후광·섬광 베기·초승달 베기·삼연참·칼날 폭풍·환영 칼날 (장착 무기와 상관없이 이 6개).
- **2차 풀**: 6개를 다 가졌으면 나머지 성유물 전체(22개 중 가진 것 뺀 것).
- **"가졌다" 판정**: 가방(초과 칸 포함) + 모든 무기의 소켓 + 보관함. 티어는 무시 (`relic_x@2` 를 가졌으면 `relic_x` 도 가진 것).
- **22개를 다 가졌을 때** (거의 없음): 성유물 대신 성유물 조각 60개(= 교환 1번 값) — 9장 질문.
- 지급 티어는 I.
- **뽑기·저장**: 서버에서 뽑고 결과 id 를 저장 `story2.relic` 에 둠. 순서는 1장과 같게 **상태(step=expand, relic=id) 먼저 → 지급 → saveNow**. 다시 말 걸거나 재접속해도 다시 뽑지 않음.
- **연출**: 지급 순간 `RelicChestController` 의 상자 여는 연출을 재사용해 무엇이 나왔는지 크게 보여 줌 — 또는 보상 배너만.

### 4-1. 가방이 가득 찼을 때 (추천: 초과 칸에 넣기)
- **추천 = 그냥 준다, 초과 칸으로.** `InventoryLogic.addItemForced` 가 가방 뒤(31번째 칸~)에 "초과 칸"을 만들어 넣음. 이미 1장 보상·의뢰 보상·신의 상처 전리품이 쓰는 방식.
  - 저장된다: 불러올 때 가방 크기 뒤 칸 아이템도 버리지 않고 초과 칸으로 살림 (`InventoryLogic` 불러오기).
  - 저절로 정리된다: 앞쪽에 빈칸이 생기면 초과 칸 아이템이 그리로 옮겨짐 (`settleOverfill`).
  - 바로 다음 단계가 "그 성유물을 소켓에 끼우기" 라서 끼우는 순간 초과 칸이 사라짐 → 사실상 문제가 남지 않음.
  - 신혈석도 같은 방식.
  - 대화가 끝날 때 배너 한 줄 추가: "가방이 가득 차서 초과 칸에 넣었습니다."
- **구현 때 꼭 확인**: 성유물 소켓 창·`socketRelic` 의 `isValidSlot` 이 초과 칸(31~)을 받아 주는지. 안 받으면 초과 칸에 있는 성유물을 끼울 수 없어 퀘스트가 막힘 → 그 경우 초과 칸도 끼울 수 있게 고치거나, 지급 때 가방이 차 있으면 아래 대안으로.
- 대안 (추천 안 함): 가방이 차 있으면 지급하지 않고 "가방을 한 칸 비우고 오너라" 대사 → 단계가 안 넘어감. 안전하지만 유저가 막히고 다시 와야 함.
- 대안 (추천 안 함): 보관함으로 보내기 — 보관함도 찰 수 있고, 금고까지 가야 해서 흐름이 끊김.

## 5. 데이터 저장

- 새 섹션 `story2 = { step = "intro"|"expand"|"socket"|"skill"|"done", ready = bool?, relic = 성유물 id? }`.
  (또는 `story` 섹션을 `{ chapter = 2, step, ready, relic }` 로 바꾸는 방법 — 기존 저장을 옮겨야 해서 섹션 추가 추천)
- 플레이어 속성 `Story2Step` (디버그), Studio `ServerStorage.StoryDebug` 에 2장 set/talk 추가.

## 6. 구조 변경 (일반화)

- `StoryQuestConfig` → `CHAPTERS = { [1] = 대장장이(지금 내용), [2] = 관리인 }` 로 묶고, 장마다 `SECTION`·`NPC_ID`·`NPC_NAME`·`NPC_TITLE`·`INTRO`·`STEPS`·`unlock` 을 가짐. 리모트는 그대로 하나(화면 데이터에 chapter 별로).
- 서버 `StoryQuest`: 장마다 state, `setupNpc` 가 장별 NPC 를 찾음. **관리인은 Workspace 속성을 새로 달지 않고 기존 `RelicKeeper = true` 로 찾음** → place 게시 없이 패키지만으로 반영(코드 실행 시 불러오기).
- 클라: 마커·대화창·패널을 장별로 (`QUEST_ID "story2"`, readyText "Return to the Relic Keeper", 배너 문구).
- **창 겹침**: 관리인은 반경 7 원에 들어가면 성유물 창이 자동으로 열림, 대화 표시는 10 에서 보임 → 말 걸러 다가가다 창이 뜰 수 있음. 해결안: 대화 중엔 성유물 창 자동 열기 막기 + `canHideHud` 가 RelicController 도 보게. 또는 대화 거리를 원 바깥(8~10)에서만 되게.

## 7. UI·번역

- 대화창·퀘스트 패널·머리 위 표시는 1장 것 그대로 (새 UI 없음). 지급 연출만 상자 연출 재사용.
- 번역 키 `Story2.*` (Intro.1~n, NotYet, Done, Expand/Socket/Skill 의 Title·Text·Offer·Waiting·TurnIn, Chapter 제목, "Return to the Relic Keeper", 관리인 이름·직함) + 1장 Done 문구 변경.
- **먼저 할 일**: Studio `LanguageData` 와 저장소 `ko.tsv` 맞추기(Story.* 등 Studio 에만 있는 줄을 ko.tsv 로 옮김) → 그다음 `build_language_data.py` 로 재생성.

## 8. 고칠 파일 (승인 뒤)

| 패키지/위치 | 파일 | 내용 |
|---|---|---|
| Shared | `Config.StoryQuestConfig` | CHAPTERS 로 묶고 2장 추가, 1장 Done 문구 |
| Shared | `Config.RelicConfig` | (선택) 퀘스트 지급 풀 함수 `questPool(weaponType)` |
| Shared | `Data.LanguageData` (+ 저장소 `scripts/lang/ko.tsv`) | Story2.* 번역, 상자 이름 |
| Services | `StoryQuest` | 장 일반화, 2장 판정, 랜덤 지급, story2 저장 |
| Services | `Relic` | `Relic.onAction(fn)` 훅 (expand·socket 성공 알림), 대화 중 창 자동 열기 막기 |
| Services | `Skill` | 성유물 스킬 시전 성공 알림 훅 (`onCast` 이름의 무언가가 있음 — 구현 때 확인) |
| Controllers | `StoryQuestController` (+ Dialog·QuestTracker 필요하면) | 장별 마커·대화창·패널·배너, 지급 연출 |
| Controllers | `RelicController` / `RelicChestController` | 대화 중 창 안 열기, 지급 연출 재사용 함수 |
| 문서 | `docs/zones/Factory_이어서할일.md` | 진행 기록 |

게시할 패키지(예상): **Shared · Services · Controllers**. Workspace 는 안 건드림(place 게시 필요 없음).

## 9. 결정 (2026-12-02 사용자)

1. 단계: **B안** (소켓 열기·끼우기·스킬 쓰기). 보스는 처치 단계 없이 "보스를 잡으면 얻을 수 있다" 고 언급만.
2. 랜덤: **TwoHandedLight 중 안 가진 것 → 다 가졌으면 전체 중 안 가진 것**. 성유물은 중복으로 가질 수 없음.
3. 소켓 1칸: 신혈석 1 + 1000 골드를 주고 직접 열게.
4. 보스 상자: 대사로만.
5. 대사 호칭: "성유물".
6. NPC: 기존 RelicKeeper.
7. 말투: 조용하고 경건하게.

### 남은 질문
- **"중복으로 가질 수 없다" 의 범위**: 지금 게임에는 같은 성유물 2개 → 티어 +1 **합성**이 있고, 보스 상자·신의 상처 보스·조각 교환은 가진 성유물도 다시 나올 수 있음. 
  - a. 이 퀘스트 지급만 중복 없이 (추천 — 지금 합성·상자 규칙은 그대로)
  - b. 게임 전체 규칙으로 (상자·드롭·교환도 가진 것은 안 나오게, 합성 방식도 바꿔야 함 — 큰 작업, 따로 기획)
  - 이 답에 따라 마지막 대사의 "같은 성유물 2개를 합성" 안내를 넣을지 뺄지 정함.
- 22개를 다 가진 유저 → 성유물 조각 60개로 대신 줄지.
- 가방 찼을 때 → 4-1 추천(초과 칸)대로 갈지.
