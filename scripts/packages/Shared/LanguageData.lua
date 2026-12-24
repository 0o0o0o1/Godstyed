--!strict
-- 언어 데이터 (자동 생성 — 직접 고치지 말 것). 원본: 저장소 scripts/lang/ko.tsv → build_language_data.py
-- 아래 SOURCE 는 TSV 원문 (키 | 영어 | 한국어). 키가 '-' 이면 "## 구역" + 영어 단어로 키를 만든다.
-- 돌려줌: { names = { en, ko }, entries = { [키] = { en = 영어, ko = 한국어 } } }. 영어·한국어가 같은 키를 쓴다.
-- 쓰는 곳: Controllers.LanguageController. 형식 문구 규칙은 그쪽 머리말 참고.

local SOURCE = [==[
## Common
- | %s: %s | %s: %s
- | %s · %s | %s · %s
- | %s  ·  %s | %s  ·  %s
- | %s / %s | %s / %s
- | %s x%d | %s x%d
- | %s +%d | %s +%d
- | +%d %s | +%d %s
- | Close | 닫기
- | Cancel | 취소
- | Max | 최대
- | Back | 뒤로
- | Confirm | 확인
- | ON | 켜짐
- | OFF | 꺼짐
- | None | 없음
- | Nothing. | 없음.
- | Working... | 작업 중...
- | Not enough gold. | 골드가 부족합니다.
- | Something went wrong. | 문제가 생겼습니다.
- | Something went wrong. Please try again. | 문제가 생겼습니다. 다시 시도해 주세요.
- | Could not reach the server. | 서버에 연결할 수 없습니다.
- | Invalid request. | 잘못된 요청입니다.
- | Slow down. | 조금 천천히 해 주세요.
- | Already full. | 이미 가득 찼습니다.
- | Already claimed. | 이미 받았습니다.
- | Already completed. | 이미 완료했습니다.
## Terms
- | Inventory | 인벤토리
- | Equipment | 장비
- | Equip | 장착
- | Unequip | 장착 해제
- | Equipped | 장착 중
- | Drop | 버리기
- | Use | 사용
- | Weapon | 무기
- | Weapons | 무기
- | Armor | 방어구
- | Relic | 성유물
- | Relics | 성유물
- | Material | 재료
- | Materials | 재료
- | Consumable | 소모품
- | Supplies | 보급품
- | Other | 기타
- | Item | 아이템
- | Items | 아이템
- | Bag | 가방
- | Backpack | 가방
- | Character | 캐릭터
- | Item Info | 아이템 정보
- | Level | 레벨
- | Item Level | 아이템 레벨
- | Health | 체력
- | Max Health | 최대 체력
- | Stamina | 기력
- | Sanity | 정신력
- | Sanity Cost | 정신력 소모
- | Defense | 방어력
- | Damage | 피해
- | Element | 속성
- | Grade | 등급
- | Trait | 특성
- | Traits | 특성
- | Unique | 고유
- | Unique Trait | 고유 특성
- | Damage Taken | 받는 피해
- | Abilities | 능력
- | Extracted Ability | 추출 능력
- | Empty Trait Slot | 빈 특성 칸
- | Traits  %d / %d | 특성  %d / %d
- | Effect | 효과
- | UI Scale | UI 배율
- | Click an item to take it | 아이템을 눌러 꺼내세요
- | Click to store  ·  Drag to the storage | 클릭: 보관  ·  보관함으로 끌어다 놓기
- | Click to take  ·  Drag to the bag | 클릭: 꺼내기  ·  가방으로 끌어다 놓기
- | Drop here to store | 여기에 놓아 보관
- | Drop here to take | 여기에 놓아 꺼내기
- | New contracts in %dh %dm | 새 의뢰까지 %d시간 %d분
- | New contracts in %dm | 새 의뢰까지 %d분
- | In bag | 가방에
- | Turn in | 납품하기
- | Not enough | 수량 부족
- | Claim reward | 보상 받기
- | In progress | 진행 중
- | HUNT | 사냥
- | DELIVERY | 납품
- | EXTRACT | 탈출
- | Equipped  %d / %d | 장착  %d / %d
- | Drag a consumable here | 소모품을 끌어다 놓으세요
- | Expand relic sockets at the relic keeper | 성유물 관리인에게서 성유물 소켓을 늘릴 수 있습니다
- | Ability | 능력
- | Original Ability | 원본 능력
- | Socket | 소켓
- | Sockets | 소켓
- | Skill | 스킬
- | Recipe | 제작법
- | Blueprint | 설계도
- | Learn | 배우기
- | Learned | 배움
- | Owned | 보유
- | Use Time | 사용 시간
- | Max Health / Second | 초당 최대 체력
- | Heal Duration | 회복 시간
- | You are already healing. | 이미 회복하고 있습니다.
- | Status | 상태
- | Original | 원본
- | Extracted | 추출됨
- | Destroyed | 파괴됨
- | Lost | 사라짐
- | Kept | 유지
- | Keep | 유지
- | New | 새로
- | Replaced | 교체됨
- | Target | 대상
- | Compare | 비교
- | Description | 설명
- | Chance | 확률
- | Success | 성공
- | Fail | 실패
- | Limit | 한도
- | Cost | 비용
- | Total | 합계
- | Amount | 수량
- | Reward | 보상
- | Rewards | 보상
- | Guide | 안내
- | Summary | 요약
- | Add | 추가
- | Add All | 모두 추가
- | Remove | 빼기
- | Clear | 비우기
- | Sort | 정렬
- | Pick | 선택
- | Check | 확인
- | Open | 열림
- | Next | 다음
- | Locked | 잠김
- | Available | 입장 가능
- | Map | 지도
- | Boss | 보스
- | Players | 인원
- | Monsters | 몬스터
- | Experience | 경험치
- | Result | 결과
- | Continue | 계속
- | Party | 파티
- | Me | 나
- | Settings | 설정
- | Language | 언어
- | Upgrade | 업그레이드
- | Upgrades | 업그레이드
- | Contract | 의뢰
- | Contracts | 의뢰
- | Archive | 도감
- | Collection | 수집
- | Enemies | 적
- | Merchant | 상인
- | Blacksmith | 대장장이
- | Storage | 보관함
- | Buy | 구매
- | Sell | 판매
- | Craft | 제작
- | Enhance | 강화
- | Enhanced | 강화됨
- | Awaken | 각성
- | AWAKENED | 각성
- | Absorb | 흡수
- | Transplant | 이식
- | Dismantle | 분해
- | Expand | 확장
- | Exchange | 교환
- | Shards | 파편
- | Stone | 각성석
- | Gear | 장비
- | Dash | 대시
- | Sprint | 달리기
- | Attack | 공격
- | ATK | 공격
- | Jump | 점프
- | Pick up | 줍기
- | Search | 뒤지기
- | Break | 깨기
- | Glass | 유리
- | Common | 일반
- | Uncommon | 고급
- | Rare | 희귀
- | Epic | 영웅
- | Legendary | 전설
- | Deicide | 신살
- | Divine | 신성
- | Steel | 강철
- | Holy | 성스러움
- | Earth | 대지
- | Dagger | 단검
- | Polearm | 창
- | OneHanded | 한손 무기
- | TwoHandedLight | 양손 경량 무기
- | TwoHandedHeavy | 양손 중량 무기
- | Gold | 골드
- | Crystal | 크리스탈
- | Gold x%d | 골드 x%d
- | %d Gold | 골드 %d
- | %d XP | 경험치 %d
- | %d Crystal | 크리스탈 %d
- | +%d Crystal | 크리스탈 +%d
- | %s XP | 경험치 %s
- | XP +%d%% | 경험치 +%d%%
- | Space Distortion | 공간 왜곡
## Status
- | Bleed | 출혈
- | Infection | 감염
- | Slow | 둔화
- | Freeze | 빙결
- | Stun | 기절
- | Rooted | 속박
- | Frozen | 얼어붙음
- | Stunned | 기절
## UI.Inventory
- | This socket is locked. | 이 소켓은 잠겨 있습니다.
- | Select an item to inspect. | 살펴볼 아이템을 선택하세요.
- | Relic Sockets | 성유물 소켓
- | Select a destination (same slot cancels) | 옮길 곳을 선택하세요 (같은 칸을 누르면 취소)
- | SAFE POUCH %d/%d  ·  KEPT ON DEATH | 안전 주머니 %d/%d  ·  사망 시 유지
- | UNSECURED %d  ·  LOST ON DEATH | 미확보 %d  ·  사망 시 잃음
- | Socket %d | 소켓 %d
- | SOCKET %d | 소켓 %d
- | Escape to secure | 탈출해야 확보됩니다
- | Empty | 비어 있음
- | EMPTY  %d | 빈 칸  %d
- | Quick Slots | 퀵슬롯
- | Drag here | 끌어다 놓기
- | Drag to rotate | 끌어서 돌리기
- | Safe Pouch | 안전 주머니
- | Open Chest | 상자 열기
- | Hover: info  ·  Click: actions | 올리기: 정보  ·  클릭: 메뉴
- | Click for actions  ·  Drag onto the weapon slot to equip | 클릭: 메뉴  ·  왼쪽 무기 칸에 끌어다 놓으면 장착
- | Click for actions  ·  Drag onto the armor slot to equip | 클릭: 메뉴  ·  왼쪽 방어구 칸에 끌어다 놓으면 장착
- | Relics are socketed at the relic keeper | 성유물 장착은 성유물 관리인에게서
- | Click for actions  ·  Use with keys 1-4 | 클릭: 메뉴  ·  1~4 키로 사용
- | Drag to move  ·  Drag outside to drop | 끌어서 옮기기  ·  창 밖으로 끌면 버리기
- | Escape to secure  ·  Drag outside to drop | 탈출해야 확보됩니다  ·  창 밖으로 끌면 버리기
- | Drag to move | 끌어서 옮기기
- | Click to unequip | 클릭: 장착 해제
- | Drop Item | 아이템 버리기
- | %s (You have %d) | %s (보유 %d)
- | LV x%.2f | 레벨 x%.2f
- | ENH x%.2f | 강화 x%.2f
- | GRADE x%.2f | 등급 x%.2f
- | TRAITS  %d / %d | 특성  %d / %d
- | ABILITIES  %d / %d | 능력  %d / %d
- | ABILITIES  %d / 2 | 능력  %d / 2
- | Empty slot | 빈 칸
- | LEVEL UP!  LV %d | 레벨 업!  LV %d
- | PvP is only available from level %d. | PVP는 %d레벨부터 가능합니다.
- | INFAMY %d | 악명 %d
- | Infamy %d: you take %d%% more damage. | 악명 %d: 받는 피해가 %d%% 늘어납니다.
- | Infamy %d: damage taken +%d%% | 악명 %d: 받는 피해 +%d%%
- | Drops by 1 every %d minutes while online. | 접속 중 %d분마다 1씩 줄어듭니다.
- | Next drop: %s | 다음 감소: %s
- | Fully gone: %s | 전부 사라짐: %s
- | Infamy -1 (now %d). | 악명 -1 (남은 악명 %d)
- | Your infamy has faded. | 악명이 사라졌습니다.
- | HEALTH  %s / %s | 체력  %s / %s
- | STAMINA  %d / %d | 기력  %d / %d
- | SANITY  %d / %d | 정신력  %d / %d
- | LV %d  ·  XP %s / %s | LV %d  ·  경험치 %s / %s
- | LV %d  ·  MAX | LV %d  ·  최대
- | Locked socket | 잠긴 소켓
- | Unsecured ×%d | 미확보 ×%d
- | Closing... | 닫히는 중...
- | %s  -  STAGGERED | %s  -  무력화
## UI.Contracts
- | The contract board is not available. | 지금은 의뢰 게시판을 쓸 수 없습니다.
- | The contract board is only in town. | 의뢰 게시판은 마을에만 있습니다.
- | Contracts refresh every 4 hours. Hunts and extractions count in raids; bring deliveries here. | 의뢰는 4시간마다 바뀝니다. 사냥·탈출 의뢰는 레이드에서 진행되고, 납품 의뢰는 여기로 가져오세요.
- | Carried over | 이월됨
- | Every 4 hours | 4시간마다
- | NEW CONTRACTS IN %dH %dM | 새 의뢰까지 %d시간 %d분
- | NEW CONTRACTS IN %dM | 새 의뢰까지 %d분
- | Completed | 완료
- | Ready | 보상 가능
- | Delivered | 납품 완료
- | IN BAG  %s | 가방에  %s
- | In Bag | 가방 보유
- | Kills | 처치
- | Extractions | 탈출
- | Turn In | 납품
- | Not Enough | 부족
- | Claim Reward | 보상 받기
- | In Progress | 진행 중
- | Hunt | 사냥
- | Delivery | 납품
- | Extract | 탈출
- | Shop | 상가
- | Dungeon | 던전
## UI.Attendance
- | Daily Rewards | 출석 보상
- | Daily | 출석
- | One a day. Miss a day and you pick up where you left off. | 하루에 하나씩. 빠진 날이 있어도 이어서 받습니다.
- | Day %d | %d일차
- | Claim | 받기
- | Today | 오늘
- | Next reward in %dh %dm | 다음 보상까지 %d시간 %d분
- | Next reward in %dm | 다음 보상까지 %d분
- | Daily reward claimed! | 출석 보상을 받았습니다!
- | Daily rewards are still loading. | 출석 보상을 아직 불러오는 중입니다.
- | Finish the tutorial first. | 튜토리얼을 먼저 끝내세요.
- | You can't carry any more crystals. | 크리스탈을 더 들 수 없습니다.
## UI.Blacksmith
- | You do not have this blueprint. | 이 설계도를 가지고 있지 않습니다.
- | Blueprint learned. You can craft it now. | 설계도를 배웠습니다. 이제 제작할 수 있습니다.
- | Could not learn this blueprint. | 이 설계도를 배울 수 없습니다.
- | COST  ·  %s | 비용  ·  %s
- | Drop on DONOR or RECEIVER. | 제공 칸이나 수령 칸에 놓으세요.
- | Choose two weapons or two armor pieces. | 무기 두 개 또는 방어구 두 개를 고르세요.
- | Equipped items cannot be given. | 장착한 아이템은 줄 수 없습니다.
- | This weapon has no traits to give. | 이 무기에는 줄 특성이 없습니다.
- | DONOR  ·  DESTROYED | 제공  ·  파괴됨
- | Donor | 제공
- | Equipment to give | 줄 장비
- | Receiver | 수령
- | Your equipment | 내 장비
- | %s  ·  EQUIPPED | %s  ·  장착 중
- | Pick a slot | 칸 선택
- | → SLOT %d | → %d번 칸
- | Click to replace | 눌러서 교체
- | Click to place | 눌러서 배치
- | Not allowed | 불가
- | SLOT %d  ·  %s | %d번 칸  ·  %s
- | EXTRACTED  ·  CANNOT MOVE | 추출됨  ·  이동 불가
- | ORIGINAL  ·  LOCKED | 원본  ·  잠김
- | %s will be destroyed. Unmoved abilities are lost. | %s은(는) 파괴됩니다. 옮기지 않은 능력은 사라집니다.
- | %s will be destroyed. Unmoved traits are lost. | %s은(는) 파괴됩니다. 옮기지 않은 특성은 사라집니다.
- | will be destroyed. Unmoved abilities are lost. | 은(는) 파괴됩니다. 옮기지 않은 능력은 사라집니다.
- | will be destroyed. Unmoved traits are lost. | 은(는) 파괴됩니다. 옮기지 않은 특성은 사라집니다.
- | %d MOVING%s | {1}개 이동{2}
- | ·  %d LOST | ·  {1}개 사라짐
- | Drag equipment into DONOR and RECEIVER. | 장비를 제공 칸과 수령 칸에 끌어다 놓으세요.
- | Click the hammer again to transplant. | 망치를 한 번 더 누르면 이식합니다.
- | Drag another armor piece into DONOR. | 다른 방어구를 제공 칸에 끌어다 놓으세요.
- | Drag a weapon with traits into DONOR. | 특성이 있는 무기를 제공 칸에 끌어다 놓으세요.
- | Drag your armor into RECEIVER. | 방어구를 수령 칸에 끌어다 놓으세요.
- | Drag your weapon into RECEIVER. | 무기를 수령 칸에 끌어다 놓으세요.
- | Pick a slot on the right. | 오른쪽에서 칸을 고르세요.
- | Pick the original ability, then slot 2. Click it again to undo. | 원본 능력을 고른 뒤 2번 칸을 고르세요. 다시 누르면 취소됩니다.
- | Pick a trait, then a slot. Click a filled slot to undo. | 특성을 고른 뒤 칸을 고르세요. 채워진 칸을 누르면 취소됩니다.
- | Pick the original ability or a trait, then a slot. Click a filled slot to undo. | 원본 능력이나 특성을 고른 뒤 칸을 고르세요. 채워진 칸을 누르면 취소됩니다.
- | → Extract slot | → 추출 칸
- | Godscar Pearl | 신흔 진주
- | Learning... | 배우는 중...
- | %s  ·  LV %d  ·  DEFENSE %d  ·  HEALTH +%d | %s  ·  LV %d  ·  방어력 %d  ·  체력 +%d
- | %s  ·  LV %d  ·  DAMAGE %d | %s  ·  LV %d  ·  피해 %d
- | %s  ·  LV %d | %s  ·  LV %d
- | WEAPONS\nONLY | 무기\n전용
- | Click LEARN twice to learn this recipe (uses 1 blueprint). | 배우기를 두 번 누르면 이 제작법을 배웁니다 (설계도 1개 사용).
- | Click LEARN again to learn. | 배우기를 한 번 더 누르세요.
- | Select an armor | 방어구 선택
- | Select a weapon | 무기 선택
- | Select an item | 아이템 선택
- | Select two items | 아이템 두 개 선택
- | Select a relic | 성유물 선택
- | Missing materials | 재료 부족
- | %s PEARL | %s 진주
- | No pearl | 진주 없음
- | Choose a pearl | 진주 선택
- | Pearl | 진주
- | Click the pearl slot to add a random trait (optional). | 진주 칸을 누르면 무작위 특성을 더할 수 있습니다 (선택).
- | Click + to add a pearl and get a random trait (optional). | +를 눌러 진주를 넣으면 무작위 특성이 붙습니다 (선택).
- | Click the hammer twice to craft. | 망치를 두 번 누르면 제작합니다.
- | Click the hammer again to craft. | 망치를 한 번 더 누르면 제작합니다.
- | No recipes yet. Find blueprints in raids and use them to learn. | 아직 아는 제작법이 없습니다. 레이드에서 설계도를 찾아 사용하면 배울 수 있습니다.
- | Pick an armor on the left. | 왼쪽에서 방어구를 고르세요.
- | Pick a weapon on the left. | 왼쪽에서 무기를 고르세요.
- | Not enough materials. | 재료가 부족합니다.
- | Not enough Enhancement Stones. Monsters drop them. | 강화석이 부족합니다. 몬스터가 떨굽니다.
- | Click the hammer again to enhance. | 망치를 한 번 더 누르면 강화합니다.
- | Click the hammer twice to enhance. | 망치를 두 번 누르면 강화합니다.
- | CHANCE  ·  +%d → +%d | 확률  ·  +%d → +%d
- | LEVEL  +%d / +%d | 강화 단계  +%d / +%d
- | AWAKEN TO UNLOCK +%d | 각성하면 +%d 해금
- | +%d%%  PER LEVEL | 단계당  +%d%%
- | Level  +%d / +%d | 강화 단계  +%d / +%d
- | Awaken to unlock +%d | 각성하면 +%d 해금
- | +%d%%  per level | 단계당  +%d%%
- | +%d health this level | 이번 단계 체력 +%d
- | Downgrade | 하락
- | Drop here | 여기에 놓기
- | Max Level | 최대 단계
- | %s limit +%d. Awaken to raise it. | %s 한도 +%d. 각성하면 한도가 오릅니다.
- | Max level reached. | 최대 단계에 도달했습니다.
- | Fails from this level can drop a level. | 이 단계부터는 실패하면 단계가 내려갈 수 있습니다.
- | Click the hammer again to awaken. | 망치를 한 번 더 누르면 각성합니다.
- | Click the hammer twice to awaken. | 망치를 두 번 누르면 각성합니다.
- | Drag a weapon or armor into the slot. | 무기나 방어구를 칸에 끌어다 놓으세요.
- | %s  ·  MAX GRADE | %s  ·  최고 등급
- | Max Grade | 최고 등급
- | +%d kept | +%d 유지
- | UPGRADE | 상승
- | No change | 변화 없음
- | Highest grade reached. | 최고 등급에 도달했습니다.
- | Not enough %s. | %s이(가) 부족합니다.
- | Drop outside the slot to remove it. | 칸 밖에 놓으면 빠집니다.
- | Drop on the slot to %s it. | 칸에 놓으면 %s합니다.
- | This weapon cannot go here. | 이 무기는 여기에 놓을 수 없습니다.
- | Drag a weapon into the slot. | 무기를 칸에 끌어다 놓으세요.
- | Click or drag to the slot | 클릭하거나 칸으로 끌어다 놓기
- | Click or drag out to remove | 클릭하거나 밖으로 끌어내 빼기
- | Enhance Level | 강화 단계
- | Choose a weapon to enhance | 강화할 무기를 고르세요
- | Choose a weapon or armor to enhance | 강화할 무기나 방어구를 고르세요
- | Chances, damage and cost appear here. | 확률, 피해, 비용이 여기에 표시됩니다.
- | Chances, stats and cost appear here. | 확률, 능력치, 비용이 여기에 표시됩니다.
- | Grade limit | 등급 상한
- | Fully enhanced | 강화 완료
- | Awaken to raise the limit. | 각성하면 상한이 올라갑니다.
- | Choose a weapon or armor to awaken | 각성할 무기나 방어구를 고르세요
- | Trait, damage and cost appear here. | 특성, 피해, 비용이 여기에 표시됩니다.
- | Choose a weapon or armor to absorb | 키울 무기나 방어구를 고르세요
- | Stats, losses and cost appear here. | 능력치, 사라지는 것, 비용이 여기에 표시됩니다.
- | Your Level | 내 레벨
- | %d moving | %d개 이동
- | %d lost | %d개 사라짐
- | Abilities  %d / %d | 능력  %d / %d
- | → Slot %d | → %d번 칸
- | Queue  %d | 분해 목록  %d
- | +%d, no traits | +%d, 특성 없음
- | %d destroyed | %d개 파괴
- | Recipes | 레시피
- | Click a recipe to see it | 레시피를 눌러 보기
- | No recipes yet. | 아직 레시피가 없습니다.
- | No recipes yet | 아직 레시피가 없습니다
- | Find blueprints in raids and use them to learn. | 레이드에서 설계도를 찾아 사용하면 배울 수 있습니다.
- | Weapons only | 무기 전용
- | Optional | 선택
- | Materials and cost appear here. | 재료와 비용이 여기에 표시됩니다.
- | Learn this recipe to craft it. Uses 1 blueprint. | 이 레시피를 배우면 만들 수 있습니다. 설계도 1개를 씁니다.
- | Pick an armor on the right. | 오른쪽에서 방어구를 고르세요.
- | Pick a weapon on the right. | 오른쪽에서 무기를 고르세요.
- | Growth | 상승률
- | No weapon | 무기 없음
- | BEFORE  →  AFTER | 이전  →  이후
- | Drop on FEED or TARGET. | 재료 칸이나 대상 칸에 놓으세요.
- | Drag your weapon or armor into TARGET. | 무기나 방어구를 대상 칸에 끌어다 놓으세요.
- | Click the hammer again to absorb. | 망치를 한 번 더 누르면 흡수합니다.
- | Click the hammer twice to absorb. | 망치를 두 번 누르면 흡수합니다.
- | Armor can only absorb armor. | 방어구는 방어구만 흡수할 수 있습니다.
- | Weapons can only absorb weapons. | 무기는 무기만 흡수할 수 있습니다.
- | Equipped items cannot be absorbed. | 장착한 아이템은 흡수할 수 없습니다.
- | Remove the relics first. | 먼저 성유물을 빼세요.
- | Needs an item level above %d. | 아이템 레벨이 %d보다 높아야 합니다.
- | You must be level %d to absorb this item. | 이 아이템을 흡수하려면 레벨 %d이 필요합니다.
- | FEED  ·  DESTROYED | 재료  ·  파괴됨
- | Feed | 재료
- | Item to absorb | 흡수할 아이템
- | Your item | 내 아이템
- | ITEM LEVEL  %d → %s / %d | 아이템 레벨  %d → %s / %d
- | ITEM LEVEL  %d / %d | 아이템 레벨  %d / %d
- | YOUR LEVEL %d  ·  FEED LIMIT | 내 레벨 %d  ·  재료 한도
- | Req. Level | 필요 레벨
- | Lost with feed | 재료와 함께 사라짐
- | Nothing else is lost. | 그 밖에 잃는 것은 없습니다.
- | Target keeps its grade and abilities. | 대상은 등급과 능력을 유지합니다.
- | Target keeps its grade, enhance and abilities. | 대상은 등급, 강화 단계, 능력을 유지합니다.
- | Target keeps its grade, enhance and traits. | 대상은 등급, 강화, 특성을 유지합니다.
- | Target keeps its grade, enhance, abilities and traits. | 대상은 등급, 강화, 능력, 특성을 유지합니다.
- | Enhance  %s | 강화  %s
- | Ability  %s | 능력  %s
- | Trait  %s | 특성  %s
- | %s {value}% | %s {value}%
- | LV %d → %d | LV %d → %d
- | Drag a higher-level armor into FEED. | 레벨이 더 높은 방어구를 재료 칸에 끌어다 놓으세요.
- | Drag a higher-level weapon into FEED. | 레벨이 더 높은 무기를 재료 칸에 끌어다 놓으세요.
- | Click the hammer again to dismantle. | 망치를 한 번 더 누르면 분해합니다.
- | Click the hammer twice to dismantle. | 망치를 두 번 누르면 분해합니다.
- | Equipped items cannot be dismantled. | 장착한 아이템은 분해할 수 없습니다.
- | %s items cannot be dismantled. | %s 아이템은 분해할 수 없습니다.
- | Drop outside the queue to remove it. | 목록 밖에 놓으면 빠집니다.
- | Drop on the queue. | 분해 목록에 놓으세요.
- | QUEUE  %d | 분해 목록  %d
- | Queue | 분해 목록
- | Queued | 대기 중
- | ADD ALL  ·  +%d, NO TRAITS | 모두 추가  ·  +%d, 특성 없음
- | You get | 얻는 것
- | Check before | 확인하세요
- | %d DESTROYED | {1}개 파괴
- | %d item%s (up to +%d) | {1}개 (최대 +{3})
- | With traits | 특성 있음
- | %d item%s | {1}개
- | No enhanced or traited items. | 강화했거나 특성이 있는 아이템은 없습니다.
- | Move traits or abilities with Transplant first. | 특성이나 능력은 먼저 이식으로 옮기세요.
- | DISMANTLE  ·  %d ITEM%s | 분해  ·  {1}개
- | →  %d %s%s | →  {2} x{1}
- | Drag weapons or armor into the queue. | 무기나 방어구를 분해 목록에 끌어다 놓으세요.
## UI.Relic
- | %s  ·  %d/%d SOCKETS | %s  ·  소켓 %d/%d
- | No open sockets. Expand them in the EXPAND tab. | 열린 소켓이 없습니다. 확장 탭에서 소켓을 여세요.
- | Click a relic to socket it. Click a socketed relic to remove it. | 성유물을 누르면 소켓에 끼웁니다. 끼운 성유물을 누르면 뺍니다.
- | Hover a relic. | 성유물에 마우스를 올려 보세요.
- | SANITY -%d | 정신력 -%d
- | Choose a weapon first. | 먼저 무기를 고르세요.
- | No empty socket. Expand sockets in the EXPAND tab. | 빈 소켓이 없습니다. 확장 탭에서 소켓을 늘리세요.
- | Click the hammer again to open a socket. | 망치를 한 번 더 누르면 소켓을 엽니다.
- | Click the hammer twice to open a socket. | 망치를 두 번 누르면 소켓을 엽니다.
- | %s  ·  %d/%d MAX | %s  ·  %d/%d 최대
- | Max Sockets | 최대 소켓
- | All sockets are open. | 모든 소켓이 열렸습니다.
- | FITS: %s | 장착 가능: %s
- | FITS: ANY WEAPON | 장착 가능: 모든 무기
- | No relic | 성유물 없음
- | Pick a relic on the left to forge it from Relic Shards. | 왼쪽에서 성유물을 고르면 성유물 파편으로 만들 수 있습니다.
- | %d RELIC SHARDS  →  %s | 성유물 파편 %d개  →  %s
- | 1 RELIC | 성유물 1개
- | Pick a relic to forge. | 만들 성유물을 고르세요.
- | Not enough Relic Shards. | 성유물 파편이 부족합니다.
- | Click the hammer again to forge the relic. | 망치를 한 번 더 누르면 성유물을 만듭니다.
- | Click the hammer twice to forge the relic. | 망치를 두 번 누르면 성유물을 만듭니다.
## UI.RelicSocketG1
- | Open sockets | 열린 소켓
- | Socketed relics | 장착한 성유물
- | Relics in bag | 가방의 성유물
- | No relics socketed. | 장착한 성유물이 없습니다.
- | No relics in the bag. | 가방에 성유물이 없습니다.
- | Fit this weapon (bright in the bag) | 이 무기에 맞음 (가방에서 밝게 표시)
- | Choose a weapon to see which fit. | 무기를 올리면 맞는 성유물이 표시됩니다.
- | Click a relic in the bag to socket it. Click a socketed relic to remove it. | 가방의 성유물을 누르면 장착하고, 장착한 성유물을 누르면 뺍니다.
- | Drop on an empty socket to socket it. | 빈 소켓에 놓으면 장착됩니다.
- | Drop outside the socket to remove it. | 소켓 밖에 놓으면 뺍니다.
- | Click or drag to a socket | 클릭하거나 소켓에 끌어다 놓기
- | All open | 모두 열림
- | Up to %d sockets | 최대 소켓 %d개
- | Pick a relic | 성유물 선택
- | Click to pick | 클릭해서 고르기
- | Click to clear | 클릭해서 선택 해제
- | Weapons are not used here. | 여기서는 무기를 쓰지 않습니다.
- | Add all | 모두 추가
- | Click or drag to the queue | 클릭하거나 분해 목록에 끌어다 놓기
- | One-Handed | 한손 무기
- | Two-Handed Light | 양손 경량 무기
- | Two-Handed Heavy | 양손 중량 무기
- | Any weapon | 모든 무기
- | Weapon Type | 무기 타입
## UI.RelicTier
- | Tier | 티어
- | Tier %s | 티어 %s
- | Tier %s: skill damage x%.2f | 티어 %s: 스킬 피해 x%.2f
- | Skill Damage | 스킬 피해
- | Skill DMG | 스킬 피해
- | Contains | 내용물
- | Open Chest | 상자 열기
- | YOU FOUND | 획득
- | Pick-up | 픽업
- | Choose one. It's free. | 하나만 고를 수 있습니다. 무료입니다.
- | Type x1.5 | 타입 x1.5
- | Relic x2 | 성유물 x2
- | Every relic has the same chance. | 모든 성유물이 같은 확률로 나옵니다.
- | %d relics | 성유물 %d개
- | Not affected | 대상 아님
- | Only one relic of this type. Same as a relic pick-up. | 이 타입은 성유물이 1개뿐이라 성유물 픽업과 같습니다.
- | Starts on your equipped weapon type. | 처음에는 장착한 무기 타입이 골라져 있습니다.
- | Pick a relic to raise its chance. | 확률을 올릴 성유물을 고르세요.
- | Odds | 확률
- | %d relics  ·  Tier %s | 성유물 %d종  ·  티어 %s
- | Base %s | 기본 %s
- | Each relic: %s | 1종당 %s
- | Each picked-type relic: %s (base %s) | 고른 타입 1종당 %s (기본 %s)
- | Each other relic: %s | 나머지 1종당 %s
- | Tier %s  ·  Owned %d | 티어 %s  ·  보유 %d
- | No pick-up | 픽업 없음
- | Pick-up: %s | 픽업: %s
- | PICK UP! | 픽업!
- | Pick-up relic received! | 픽업 성유물을 받았습니다!
- | 1 Tier %s relic | 티어 %s 성유물 1개
- | Merge | 합성
- | RELIC %d | 성유물 %d
- | TIER %s  ·  %s | 티어 %s  ·  %s
- | PLACE TWO OF THE SAME RELIC | 같은 성유물 두 개를 올리세요
- | Put two of the same relic and tier into the slots. They merge into one relic of the next tier. | 같은 성유물·같은 티어 두 개를 칸에 올리세요. 다음 티어 성유물 하나로 합쳐집니다.
- | MERGE  ·  %d / 2 RELICS | 합성  ·  성유물 %d / 2
- | →  TIER %s | →  티어 %s
- | %d  (+1 Tier %s) | %d  (+ 티어 %s 1개)
- | Drag two of the same relic into the slots. | 같은 성유물 두 개를 칸에 끌어다 놓으세요.
- | Add one more of the same relic and tier. | 같은 성유물·같은 티어를 하나 더 올리세요.
- | Click the hammer again to merge. | 망치를 한 번 더 누르면 합성합니다.
- | Click the hammer twice to merge. | 망치를 두 번 누르면 합성합니다.
- | Drop on a slot to merge it. | 칸에 놓으면 합성 재료로 올라갑니다.
- | This relic cannot go here. | 이 성유물은 여기에 놓을 수 없습니다.
- | Both slots need the same relic and tier. | 두 칸에는 같은 성유물·같은 티어를 올려야 합니다.
- | Tier %s is the highest tier for now. | 지금은 티어 %s가 가장 높은 티어입니다.
- | ADD ALL  ·  BY TIER | 모두 추가  ·  티어별
- | TIER %s | 티어 %s
- | OWNED  %s | 보유  %s
- | Tier %s  %s | 티어 %s  %s
- | Only Tier I relics. | 티어 I 성유물만 있습니다.
- | Two of the same tier can be merged instead. | 같은 티어 두 개는 분해 대신 합성할 수 있습니다.
- | DISMANTLE  ·  %d RELIC%s | 분해  ·  성유물 {1}개
- | →  %d SHARD%s | →  파편 {1}개
- | Drag relics into the queue. | 성유물을 분해 목록에 끌어다 놓으세요.
- | You found %s! | %s을(를) 얻었습니다!
- | %s is already at the highest tier. | %s은(는) 이미 가장 높은 티어입니다.
- | You need two of the same relic and tier in your bag. | 가방에 같은 성유물·같은 티어가 두 개 있어야 합니다.
- | You merged %s! | %s을(를) 합성했습니다!
- | Nothing to dismantle. | 분해할 성유물이 없습니다.
- | Those relics are no longer in your bag. | 그 성유물들이 더 이상 가방에 없습니다.
- | Dismantled %d relic%s into %d Relic Shards. | 성유물 {1}개를 분해해 성유물 파편 {3}개를 얻었습니다.
- | This chest is empty. | 이 상자는 비어 있습니다.
Items.ShutterbackRelicChestI.Name | Shutterback Relic Chest I | 셔터 갑각 성유물 상자 I
Items.ShutterbackRelicChestI.Description | A rusted strongbox pried from the Shutterback's core. Something holy hums inside. Open it to receive one Tier I relic. | 셔터 갑각의 코어에서 뜯어낸 녹슨 금고. 안에서 무언가 성스러운 것이 웅웅거립니다. 열면 티어 I 성유물 하나를 얻습니다.
Items.ForemanRelicChestII.Name | Foreman Relic Chest II | 작업반장 성유물 상자 II
Items.ForemanRelicChestII.Description | A crane-yellow gang box chained shut on the Steelworks floor. Holy light leaks through its vents. Open it to receive one Tier II relic. | 제철소 바닥에 잠겨 있던 크레인색 공구함. 통풍구 사이로 성스러운 빛이 새어 나옵니다. 열면 티어 II 성유물 하나를 얻습니다.

## UI.Settings
- | Control | 조작
- | Click a key, then press the new key. Esc cancels. | 키 칸을 누른 뒤 새 키를 누르세요. Esc를 누르면 취소됩니다.
- | Press Key | 키 입력
- | Could not save. Try again. | 저장하지 못했습니다. 다시 시도하세요.
- | Relic Skills | 성유물 스킬
- | Skill Keys | 스킬 키
- | Weapon Skill | 무기 스킬
- | Shield | 보호막
- | Unlocks at %s grade | %s 등급부터 사용할 수 있습니다
- | Changes are saved automatically. | 바꾼 내용은 바로 저장됩니다.
- | Display | 화면
- | My Overhead Bar | 내 머리 위 체력바
- | Screen Shake | 화면 흔들림
- | Reset Default | 기본값으로
- | Button Layout | 버튼 배치
- | Edit | 편집
- | Drag a button to move it. Tap one to change its size. | 버튼을 끌어서 옮기세요. 버튼을 누르면 크기를 바꿀 수 있습니다.
- | All Buttons | 모든 버튼
- | Tap a button | 버튼을 누르세요
- | Reset to default. Press Save to keep it. | 기본 배치로 되돌렸습니다. 저장을 눌러야 유지됩니다.
- | Button layout saved. | 버튼 배치를 저장했습니다.
- | Save | 저장
- | Menu | 메뉴
- | Skill %d | 스킬 %d
- | Ping | 핑
- | Go here | 여기로
- | Enemy | 적
- | Loot | 전리품
- | Need help | 도와줘
- | Exit | 탈출구
- | %s can't be used. Use A-Z (not WASD, Q, E, C, B, P, J, I, K, M, O) or 5-0. | %s 키는 쓸 수 없습니다. A-Z(WASD, Q, E, C, B, P, J, I, K, M, O 제외)나 5-0을 쓰세요.
## UI.Party
- | In Combat | 전투 중
- | MEMBERS  %d / %d | 파티원  %d / %d
- | No party yet. Invite a player from the list. Two members earn XP +10%. | 아직 파티가 없습니다. 목록에서 플레이어를 초대하세요. 2명이면 경험치 +10%.
- | Make Leader | 파티장 넘기기
- | Alive | 생존
- | In Party | 파티 중
- | Invite | 초대
- | No friends on this server. | 이 서버에 친구가 없습니다.
- | No other players found. | 다른 플레이어가 없습니다.
- | Waiting for %s...  %ds | %s 님의 응답을 기다리는 중...  %d초
- | %s (@%s) invited you to a party.  %ds | %s (@%s) 님이 파티에 초대했습니다.  %d초
- | Message your party... | 파티에 메시지 보내기...
- | Join a party to chat. | 파티에 들어가면 대화할 수 있습니다.
- | Leave | 나가기
- | Disband | 해산
- | Party Chat | 파티 채팅
- | Send | 보내기
- | PLAYERS | 플레이어
- | Leave Party | 파티 나가기
- | Info | 정보
- | Loading... | 불러오는 중...
- | Could not load this player's gear. | 이 플레이어의 장비를 불러오지 못했습니다.
- | All | 전체
- | Friends | 친구
- | Search name or display name | 이름 또는 표시 이름 검색
- | Accept | 수락
- | Decline | 거절
## UI.Raid
- | Requirements | 조건
- | Raid Time | 레이드 시간
- | PvP | PvP
- | Enter | 입장
- | Coming Soon | 준비 중
- | %d+   (YOU %d) | %d+   (나 %d)
- | %d MIN | %d분
- | UP TO %d | 최대 %d명
- | UP TO %d PLAYERS | 최대 %d명
- | This zone is not open yet. | 아직 열리지 않은 구역입니다.
- | Die and you lose the loot and gold from this raid. | 죽으면 이번 레이드에서 얻은 전리품과 골드를 잃습니다.
- | Reach level %d to enter. | 레벨 %d부터 입장할 수 있습니다.
- | Often | 자주
- | Sometimes | 가끔
- | Rarely | 드물게
- | Boss Only | 보스 전용
- | Uncommon+ Crates | 고급 이상 상자
- | Rare+ Crates | 희귀 이상 상자
- | Epic+ Crates | 영웅 이상 상자
- | Legendary Crates | 전설 상자
- | Bosses | 보스
- | Blueprints | 설계도
- | per crate | 상자당
- | Loot info coming soon. | 전리품 정보는 준비 중입니다.
- | Escaped | 탈출 성공
- | Secured Loot | 확보한 전리품
- | Secured loot is now in your bag. | 확보한 전리품이 가방에 들어왔습니다.
- | Nothing new this time. | 이번에는 새로 얻은 것이 없습니다.
- | Killed in Action | 전사
- | Lost Loot | 잃은 전리품
- | Your equipped gear was kept. | 장착한 장비는 지켰습니다.
- | Nothing was lost. | 잃은 것이 없습니다.
- | No items were lost. | 잃은 아이템이 없습니다.
- | Lost Gold | 잃은 골드
- | Gold lost: %s. Reviving won't bring it back. | 잃은 골드 %s · 부활해도 돌아오지 않습니다
- | Missing in Action | 실종
- | KEPT  ·  SAFE POUCH | 유지  ·  안전 주머니
- | You made it out alive. | 살아서 빠져나왔습니다.
- | Killed by %s. | %s에게 당했습니다.
- | Killed by %s | %s에게 사망
- | You were killed. | 사망했습니다.
- | Time ran out before you reached an exit. | 출구에 닿기 전에 시간이 다 됐습니다.
- | You left the raid before escaping. | 탈출하기 전에 레이드를 떠났습니다.
- | Raid Report | 레이드 결과
- | %s    SURVIVED %s | %s    생존 시간 %s
- | %d min | %d분
- | Up to %d players | 최대 %d명
- | Tip | 팁
- | Loading | 불러오는 중
- | No Revives Left | 남은 부활 없음
- | Too Late to Revive | 부활하기엔 늦었습니다
- | REVIVE  %d R$ | 부활  %d R$
- | Return to Lobby | 로비로 돌아가기
- | Returning to lobby... | 로비로 돌아가는 중...
- | Reviving... | 부활하는 중...
- | Revives left: %d   ·   Returning to lobby in %d | 남은 부활: %d   ·   %d초 후 로비로 돌아갑니다
- | LOST IF YOU LEAVE | 로비로 가면 잃는 아이템
- | %s is deciding  ·  %d | %s 결정 중  ·  %d
- | %s is deciding | %s 결정 중
- | Your loot  ·  %d | 내 전리품  ·  %d
- | %s's party only  ·  %d | %s 파티 전용  ·  %d
- | %s's loot | %s의 전리품
- | %s revived | %s 부활
- | %s, who you took down, has revived. | 쓰러뜨린 %s 님이 부활했습니다.
- | %s has revived. Their gold is still in the bag. | %s 님이 부활했습니다. 골드는 가방에 남아 있습니다.
- | You can't take back your own gold. | 빼앗긴 골드는 되찾을 수 없습니다.
- | 1 item  ·  %d Gold | 1개  ·  골드 %d
- | %d items  ·  %d Gold | %d개  ·  골드 %d
- | 1 item | 1개
- | %d items | %d개
- | Open | 열기
- | Click an item to take it. It goes to your unsecured loot. | 아이템을 눌러 가져가세요. 미확보 칸으로 들어갑니다.
- | %s is still deciding. | %s이(가) 아직 결정 중입니다.
- | Only %s's party can loot this for %d sec. | %s 파티만 열 수 있습니다 (%d초 남음).
- | Your bag is full. Some items were left in the chest. | 가방이 가득 찼습니다. 일부는 상자에 남았습니다.
- | You can't move loot while dead. | 죽은 동안에는 전리품을 옮길 수 없습니다.
- | DEPARTING  —  %s | 출발  —  %s
- | ARRIVING  —  %s | 도착  —  %s
- | Surface | 지상
- | BUNKER 07  //  SURFACE ACCESS  //  CONVOY 1 | 벙커 07  //  지상 출입구  //  호송대 1
- | CONVOY 1  //  QUARANTINE CHECKPOINT  //  DROP-OFF | 호송대 1  //  검역 검문소  //  하차 지점
- | EXIT %s | 출구 %s
- | Closes in %s | %s 후 닫힘
- | Open until the end · %s | 끝까지 열림 · %s
- | Open until the end | 끝까지 열림
- | EXTRACTING · EXIT %s · %.1fs | 탈출 중 · 출구 %s · %.1f초
- | [M] Close | [M] 닫기
- | Tap to close | 눌러서 닫기
## UI.BossEvent
- | The sky turns red... | 하늘이 붉게 물든다...
- | A crimson eye opens. | 붉은 눈이 뜨인다.
- | has risen | 깨어났다
- | STEELWORKS  ·  BOSS | 제철소  ·  보스
- | Welded shut inside the fallen crane | 무너진 크레인 속에 용접된 채 갇힌 자
- | BOSS | 보스
## UI.Merchant
- | The merchant is not here. | 상인이 여기 없습니다.
- | Scrap | 고철
- | Sell List | 판매 목록
- | You can sell up to %d stacks at once. | 한 번에 최대 %d묶음까지 팔 수 있습니다.
- | Drop outside the list to remove it. | 목록 밖에 놓으면 빠집니다.
- | Drop on the sell list. | 판매 목록에 놓으세요.
- | %s EACH | 개당 %s
- | Not for sale. | 팔 수 없습니다.
- | SELL LIST  %d | 판매 목록  %d
- | Nothing selected | 선택한 것 없음
- | Pick an item in the sell list\nto change how many to sell. | 판매 목록에서 아이템을 골라\n팔 개수를 바꾸세요.
- | Subtotal | 합계
- | %d ENHANCED | 강화됨 %d개
- | %d WITH TRAITS | 특성 있음 %d개
- | %d RARE OR HIGHER | 희귀 이상 %d개
- | Nothing valuable in the list. | 목록에 귀한 아이템은 없습니다.
- | Sold items can't be bought back | 판 아이템은 다시 살 수 없습니다
- | SELL  ·  %d ITEM%s | 판매  ·  {1}개
- | Counting coins... | 동전 세는 중...
- | Click the coin again to sell. | 동전을 한 번 더 누르면 팝니다.
- | Click the coin twice to sell. | 동전을 두 번 누르면 팝니다.
- | For Sale | 판매 중
- | RESTOCK IN %d:%02d:%02d | 재입고까지 %d:%02d:%02d
- | RESTOCK IN %02d:%02d | 재입고까지 %02d:%02d
- | Sold Out | 품절
- | %d LEFT | %d개 남음
- | Common · +0 | 일반 · +0
- | Click an item to see it | 아이템을 눌러 살펴보세요
- | Nothing for sale | 팔 물건이 없습니다
- | Come back after the restock. | 재입고 뒤에 다시 오세요.
- | Stock | 재고
- | Price | 가격
- | About | 설명
- | Pick an item on the right. | 오른쪽에서 아이템을 고르세요.
- | No description. | 설명이 없습니다.
- | Buying... | 구매 중...
- | Sold out. Wait for the restock. | 품절입니다. 재입고를 기다리세요.
- | Damage %d | 피해 %d
- | Defense %d | 방어력 %d
- | Click or drag to sell | 누르거나 끌어서 판매 목록에 담기
- | Sells for %s each | 개당 %s에 팔림
- | Drag out to remove | 밖으로 끌면 빠집니다
- | Click Sell again to sell. | 판매를 한 번 더 누르면 팝니다.
- | Click Sell twice to sell. | 판매를 두 번 누르면 팝니다.
- | Click Buy again to buy. | 구매를 한 번 더 누르면 삽니다.
## UI.Storage
- | The storage is not available. | 지금은 보관함을 쓸 수 없습니다.
- | Drop on the storage to store it. | 보관함에 놓으면 보관합니다.
- | Drop on the bag to take it. | 가방에 놓으면 꺼냅니다.
- | Click an item to move the whole stack. Drag it to the other side to move it too. | 아이템을 누르면 한 묶음을 통째로 옮깁니다. 반대쪽으로 끌어서 옮길 수도 있습니다.
- | click to store | 눌러서 보관
- | click to take | 눌러서 꺼내기
- | Capacity | 용량
- | Store Materials | 재료 모두 보관
- | Upgrades are not available. | 지금은 업그레이드를 쓸 수 없습니다.
- | Upgrades are permanent. Materials come from your bag. | 업그레이드는 영구적입니다. 재료는 가방에서 씁니다.
- | Slots | 칸
- | Stacks Kept | 유지되는 묶음
- | Maxed | 최대
- | Fully Upgraded | 업그레이드 완료
- | Stacks kept | 지키는 묶음
- | Members | 파티원
## UI.Valuables
- | Valuables | 귀중품
- | Valuable | 귀중품
- | VALUABLE | 귀중품
- | Sell Price | 판매 가격
## UI.Archive
- | The archive is not available. | 지금은 도감을 쓸 수 없습니다.
- | Craft at the blacksmith (blueprint needed). | 대장장이에게서 제작 (설계도 필요).
- | Craft at the blacksmith. | 대장장이에게서 제작.
- | Not Discovered | 미발견
- | Defeat this enemy to record it. | 이 적을 처치하면 기록됩니다.
- | Obtain this item to record it. | 이 아이템을 얻으면 기록됩니다.
- | FOUND IN  ·  %s | 발견 장소  ·  %s
- | DAMAGE %d  ·  x%s  ·  MAX ENHANCE +%d | 피해 %d  ·  x%s  ·  최대 강화 +%d
- | Obtained | 획득
- | Not Yet Obtained | 미획득
- | Damage at item level 1, +0. | 아이템 레벨 1, +0 기준 피해.
- | No unique ability. | 고유 능력 없음.
- | %s  ·  BODY ARMOR | %s  ·  몸 방어구
- | DEFENSE %d  ·  HEALTH +%d | 방어력 %d  ·  체력 +%d
- | At item level 1. Absorb and awaken to raise them. | 아이템 레벨 1 기준. 흡수와 각성으로 올릴 수 있습니다.
- | LV %d  ·  HEALTH %d%s | LV %d  ·  체력 %d%s
- | ·  BOSS | ·  보스
- | DEFEATED  x%d | 처치  x%d
- | Drops | 드롭
- | New archive entry | 새 도감 기록
- | New archive entry: %s | 새 도감 기록: %s
- | Invalid reward. | 잘못된 보상입니다.
- | Not discovered yet. | 아직 발견하지 않았습니다.
- | The archive is still loading. | 도감을 아직 불러오는 중입니다.
- | Obtain this material to record it. | 이 재료를 얻으면 기록됩니다.
- | Found In | 발견 장소
- | Crates | 상자
- | %s  ·  MATERIAL | %s  ·  재료
- | Rooftop Chest | 옥상 상자
- | Special | 특수
- | Godwound | 신의 상처
- | Normal | 일반
- | Size x%s | 크기 x%s
## UI.Intro
- | T A P   T O   S T A R T | 화 면 을   눌 러   시 작
- | P R E S S   A N Y   K E Y   T O   S T A R T | 아 무   키 나   눌 러   시 작
## UI.Tutorial
- | The shelter is safe. The city is not. | 대피소는 안전합니다. 도시는 아닙니다.
- | TUTORIAL  %d/%d | 튜토리얼  %d/%d
- | First Steps | 첫걸음
- | Objective | 목표
- | Press Equip | 장착을 누르세요
- | Click your sword | 검을 누르세요
- | Close to continue | 닫고 계속하기
- | Press Buy | 구매를 누르세요
- | Select the bandage | 붕대를 고르세요
- | Click an item to store it | 아이템을 눌러 보관하세요
- | Drag the bandage to a quickslot | 붕대를 퀵슬롯으로 끌어다 놓으세요
- | 3 new contracts every 4 hours | 4시간마다 새 의뢰 3개
- | Claim rewards here when done | 완료하면 여기서 보상을 받으세요
- | Press Enter | 입장을 누르세요
- | Press Deploy | 출격을 누르세요
- | SELECT %s | %s 선택
- | Complete | 완료
- | Escaped! Return to town to claim your tutorial reward. | 탈출 성공! 마을로 돌아가 튜토리얼 보상을 받으세요.
- | Escaped! Open the Archive in town to finish the tutorial. | 탈출 성공! 마을에서 도감을 열어 튜토리얼을 마무리하세요.
- | OPEN THE ARCHIVE | 도감을 여세요
- | Raid failed. Head out again and reach an exit alive. | 레이드 실패. 다시 출발해 살아서 출구에 도착하세요.
- | +%d Bandage | 붕대 +%d
- | Tutorial complete! | 튜토리얼 완료!
- | Hold Space to skip | 스페이스를 길게 눌러 건너뛰기
- | Skip >> | 건너뛰기 >>
- | Press M | M을 누르세요
- | Tap the map | 지도를 누르세요
- | Tap outside to close | 지도 밖을 눌러 닫기
- | Tap to ping · Hold for more | 눌러서 핑 · 길게 누르면 더 보기
- | Click to ping · Hold for more | 클릭해서 핑 · 길게 누르면 더 보기
- | Tap an exit to ping it | 탈출구를 눌러 핑을 찍으세요
- | Click an exit to ping it | 탈출구를 클릭해 핑을 찍으세요
- | Click to ping | 클릭해서 핑
- | Tap to ping | 눌러서 핑
- | DOWN | 쓰러짐
- | Hardware Store | 철물점
- | General Store | 잡화점
- | Sporting Goods | 스포츠용품점
- | Pawn Shop | 전당포
- | Pharmacy | 약국
- | Cathedral | 성당
- | Worker Camp | 노동자 숙소
- | Power Plant | 발전소
- | Steel Mill | 제철 구역
- | Freight Yard | 화물 구역
Tutorial.Equip.Title | Equip your weapon | 무기를 장착하세요
Tutorial.Move.Title | Go to the training dummy | 훈련용 허수아비로 가세요
Tutorial.Move.Text | Double-tap W or press Ctrl to sprint. Press Q to dash at least once on the way. | W를 빠르게 두 번 누르거나 Ctrl을 누르면 달립니다. 가는 길에 Q로 대시를 한 번 이상 해 보세요.
Tutorial.Attack.Title | Strike the training dummy | 훈련용 허수아비를 공격하세요
Tutorial.Attack.Text | Click to attack. Keep clicking to chain a combo. | 클릭하면 공격합니다. 계속 클릭하면 연속 공격이 이어집니다.
Tutorial.Buy.Title | Buy a bandage | 붕대를 사세요
Tutorial.Buy.Text | The merchant sells supplies. Buy a Bandage to heal during raids. | 상인은 보급품을 팝니다. 레이드 중 회복할 붕대를 사세요.
Tutorial.Storage.Title | Put an item in storage | 보관함에 아이템을 넣으세요
Tutorial.Storage.Text | Loot found in a raid is lost if you die before escaping. Storage keeps things safe. | 레이드에서 얻은 전리품은 탈출 전에 죽으면 잃습니다. 보관함에 두면 안전합니다.
Tutorial.Bandage.Title | Equip the bandage | 붕대를 장착하세요
Tutorial.Bandage.Text | Open your bag and drag the Bandage into a quickslot. In a raid, press its number key to heal. | 가방을 열고 붕대를 퀵슬롯으로 끌어다 놓으세요. 레이드에서 그 칸의 숫자 키를 누르면 회복합니다.
Tutorial.Bandage.TouchText | Open your bag and drag the Bandage into a quickslot. In a raid, tap it to heal. | 가방을 열고 붕대를 퀵슬롯으로 끌어다 놓으세요. 레이드에서 그 칸을 누르면 회복합니다.
Tutorial.Board.Title | Check the contract board | 의뢰 게시판을 확인하세요
Tutorial.Board.Text | Contracts change every 4 hours and pay extra rewards. Progress counts on its own. | 의뢰는 4시간마다 바뀌고 추가 보상을 줍니다. 진행도는 저절로 올라갑니다.
Tutorial.Depart.Title | Head out on a raid | 레이드에 출발하세요
Tutorial.Depart.Text | Walk to the raid gate and choose Shop District. | 레이드 관문으로 걸어가 상가 거리를 고르세요.
Tutorial.Extract.Title | Escape the raid | 레이드에서 탈출하세요
Tutorial.Extract.Text | Grab loot, then stand in an exit to leave. If time runs out, you still return with your loot. If you die, you lose what you found here. | 전리품을 챙긴 뒤 출구에 서면 탈출합니다. 시간이 다 돼도 전리품을 들고 돌아갑니다. 죽으면 여기서 얻은 것을 잃습니다.
Tutorial.Archive.Title | Check the Archive | 도감을 확인하세요
Tutorial.Archive.Text | Everything you find and defeat is recorded here. New entries pay crystals. | 찾은 것과 처치한 것은 모두 도감에 기록됩니다. 새 항목은 크리스탈을 줍니다.
Tutorial.Archive.RaidText | Escape the raid, then open the Archive in town. | 레이드에서 탈출한 뒤 마을에서 도감을 여세요.
Tutorial.Archive.TouchText | Tap the Archive in the menu. Everything you find and defeat is recorded there. New entries pay crystals. | 메뉴에서 도감을 누르세요. 찾은 것과 처치한 것은 모두 도감에 기록됩니다. 새 항목은 크리스탈을 줍니다.
Tutorial.Map.Title | Open the map | 지도를 여세요
Tutorial.Map.Text | Press M to see where you are and where the exits are. | M을 누르면 내 위치와 출구 위치를 볼 수 있습니다.
Tutorial.Map.TouchText | Tap the map button to see where you are and where the exits are. | 지도 버튼을 누르면 내 위치와 출구 위치를 볼 수 있습니다.
Tutorial.Ping.Title | Ping an exit | 탈출구에 핑을 찍으세요
Tutorial.Ping.Text | Open the map and click an exit to ping it. Hold to choose other pings. Your party sees your pings. | 지도를 열고 탈출구를 누르면 핑이 찍힙니다. 누르고 있으면 다른 핑을 고를 수 있습니다. 핑은 파티원에게 보입니다.
Tutorial.Ping.TouchText | Open the map and tap an exit to ping it. Hold to choose other pings. Your party sees your pings. | 지도를 열고 탈출구를 누르면 핑이 찍힙니다. 누르고 있으면 다른 핑을 고를 수 있습니다. 핑은 파티원에게 보입니다.
Tutorial.Kill.Title | Defeat 3 monsters | 몬스터 3마리를 처치하세요
Tutorial.ShopKill.Title | Defeat the monsters at the lit shop | 불이 켜진 가게 앞의 몬스터를 처치하세요
Tutorial.ShopKill.Text | A shop near you has opened. Defeat the monsters in front of it. Press Q to dash out of their swings. | 가까운 가게의 셔터가 올라갔습니다. 가게 앞의 몬스터를 처치하세요. 공격이 날아오면 Q로 대시해 피하세요.
Tutorial.Kill.Text | The district is full of them. Attack, and press Q to dash out of their swings. | 거리에는 몬스터가 가득합니다. 공격하고, 공격이 날아오면 Q로 대시해 피하세요.
Tutorial.Crate.Title | Search a crate inside a shop | 가게 안 상자를 뒤지세요
Tutorial.Crate.Text | Find a lit shop with its shutter raised. Go inside and hold E on a crate to search it. | 셔터가 올라가 불이 켜진 가게를 찾으세요. 안으로 들어가 상자 앞에서 E를 길게 누르면 뒤질 수 있습니다.
Tutorial.Crate.TouchText | Find a lit shop with its shutter raised. Go inside and hold the Search button on a crate. | 셔터가 올라가 불이 켜진 가게를 찾으세요. 안으로 들어가 상자의 뒤지기 버튼을 길게 누르세요.
Tutorial.ShopCrate.Title | Search a glowing spot inside the shop | 가게 안 빛나는 곳을 뒤지세요
Tutorial.ShopCrate.Text | Go inside the lit shop and hold E on a glowing shelf or box to search it. | 불이 켜진 가게로 들어가 빛나는 선반이나 상자 앞에서 E를 길게 누르면 뒤질 수 있습니다.
Tutorial.ShopCrate.TouchText | Go inside the lit shop and hold the Search button on a glowing shelf or box. | 불이 켜진 가게로 들어가 빛나는 선반이나 상자의 뒤지기 버튼을 길게 누르세요.
Tutorial.Retry.Title | Escape a raid | 레이드에서 탈출하기
Tutorial.Retry.Text | Head out again. Reach an exit alive to finish the tutorial. | 다시 출발하세요. 살아서 출구에 도착하면 튜토리얼이 끝납니다.
## Story
- | Talk | 대화하기
- | FORGE MASTER | 대장간 주인
- | NEXT | 다음
- | STORY  %d/%d | 스토리  %d/%d
- | %s  %d / %d | %s  %d / %d
- | Return to the Blacksmith | 대장장이에게 돌아가기
- | The Blacksmith's Lessons | 대장장이의 무기 개조 수업
- | Tutorial skipped. | 튜토리얼을 건너뛰었습니다.
- | Tutorial already finished. | 이미 끝난 튜토리얼입니다.
- | CHAPTER %d  ·  %d/%d | %d장  ·  %d/%d
- | Click to continue | 클릭해서 계속
- | Tap to continue | 눌러서 계속
- | Step complete! | 단계 완료!
- | Story complete! | 스토리 완료!
- | Objective complete! Return to the Blacksmith. | 목표 달성! 대장장이에게 돌아가세요.
- | +%d XP | 경험치 +%d
- | +%d Gold | 골드 +%d
- | +1 %s (Lv %d) | %s +1 (Lv %d)
- | CLICK YOUR WEAPON | 무기를 클릭하세요
- | CLICK YOUR EQUIPPED WEAPON | 장착한 무기를 클릭하세요
- | CLICK THE HAMMER TWICE | 망치를 두 번 누르세요
- | WEAPONS TAB | 무기 탭
- | ADD THE PEARL | 진주를 넣으세요
- | CLICK THE KNIGHT'S SWORD | 기사의 검을 클릭하세요
- | EXPAND TAB | 확장 탭
- | SOCKET TAB | 소켓 탭
- | CLICK THE RELIC | 성유물을 클릭하세요
- | PRESS THE SKILL KEY | 스킬 키를 눌러 보세요
- | HOLD THE WEAPON WITH THE RELIC | 성유물을 끼운 무기를 드세요
- | CLICK + TO ADD THE PEARL | +를 눌러 진주를 넣으세요
- | Put the Godscar Pearl in the pearl slot first. | 먼저 진주 칸에 신흔 진주를 넣으세요.
- | YOU NEED A GODSCAR PEARL | 신흔 진주가 필요합니다
- | NOW THE WEAPON WITH THE TRAIT | 이제 특성이 있는 무기를 클릭하세요
- | EQUIP YOUR OLD WEAPON FIRST | 먼저 원래 무기를 다시 장착하세요
- | CLICK THE TRAIT | 특성을 클릭하세요
- | CLICK A SLOT | 칸을 클릭하세요
- | NOW THE LEVEL 4 SWORD | 이제 4레벨 검을 클릭하세요
- | ENHANCE TAB | 강화 탭
- | CRAFT TAB | 제작 탭
- | TRANSPLANT TAB | 이식 탭
- | ABSORB TAB | 흡수 탭
Story.Intro.1 | Hey! I run the forge here. | 안녕! 나는 여기 대장간을 맡고 있어.
Story.Intro.2 | You want help getting used to this world? Sure! | 이 세상에 적응할 수 있게 도와달라고? 좋아!
Story.Intro.3 | We found a way to fight the gods: we rework our weapons. I'll teach you how, one step at a time! | 우리는 무기를 개조해서 신에게 대항하는 방법을 찾아냈어. 이제부터 하나씩 너에게 무기를 개조하는 방법을 알려줄게!
Story.NotYet | Hey there, newcomer. Finish learning the basics first, then come talk to me. | 어이, 신입. 기본부터 다 배우고 나서 다시 말 걸어 줘.
Story.Done | Go see the Relic Keeper. I've taught you all I can for now. | 성유물 관리인에게 가 봐. 지금 내가 알려줄 수 있는 건 다 알려줬어.
Story.DoneOld | Keep that weapon close. I'll have more to teach you soon. | 그 무기 잘 챙겨. 곧 더 알려줄 게 있을 거야.
Story.Scrap.Title | Collect 3 Enhancement Stones | 강화석 3개를 모으세요
Story.Scrap.Text | Monsters drop Enhancement Stones. Collect 3, escape the raid safely, and bring them to the Blacksmith. | 몬스터가 강화석을 떨굽니다. 3개를 모아 레이드에서 안전하게 탈출한 뒤 대장장이에게 가져가세요.
Story.Scrap.Offer | First, materials. Bring me 3 Enhancement Stones. Only monsters carry them. | 먼저 재료부터. 강화석 3개를 모아 와. 그건 몬스터만 지니고 있어.
Story.Scrap.Waiting | Monsters drop Enhancement Stones. Bring me 3, and make sure you get out alive with them. | 몬스터들이 강화석을 떨구거든. 3개 모아서 꼭 살아서 들고 나와.
Story.SecureHint | Escape the raid safely to secure your loot | 레이드에서 안전하게 탈출해야 확보됩니다
Story.Scrap.TurnIn | That's plenty. Keep it, you'll need it at the forge. | 이 정도면 충분해. 가지고 있어, 대장간에서 쓸 거야.
Story.Enhance.Title | Enhance a weapon | 무기를 강화하세요
Story.Enhance.Text | Step into the forge. On the ENHANCE tab, pick your weapon and enhance it. | 대장간에 들어가세요. 강화 탭에서 무기를 골라 강화하세요.
Story.Enhance.Offer | Now take it to the forge right here and enhance your weapon once. | 이제 바로 여기 대장간에서 무기를 한 번 강화해 봐.
Story.Enhance.Waiting | Step into the forge, pick your weapon on the ENHANCE tab and hit it. | 대장간에 들어가서 강화 탭에서 무기를 고르고 두드려 봐.
Story.Enhance.TurnIn.1 | Feel the difference? Here, take this pearl. | 달라진 게 느껴져? 자, 이 진주를 받아.
Story.Enhance.TurnIn.2 | Put it in when you craft, and the new weapon comes out with a trait. | 제작할 때 넣으면 새 무기에 특성이 붙어 나와.
Story.Craft.Title | Craft a weapon with a pearl | 진주를 넣어 무기를 제작하세요
Story.Craft.Text | On the CRAFT tab, put the Godscar Pearl in the pearl slot and craft a weapon. | 제작 탭에서 신흔 진주를 진주 칸에 넣고 무기를 제작하세요.
Story.Craft.Offer | A Knight's Sword takes 25 Scrap Metal and 10 Duct Tape. Gather them and craft one with the pearl. | 기사의 검은 고철 25개와 덕트 테이프 10개가 들어. 모아서 진주를 넣고 하나 만들어 봐.
Story.Craft.Waiting | 25 Scrap Metal, 10 Duct Tape, and the pearl in the pearl slot. Then craft. | 고철 25개, 덕트 테이프 10개, 그리고 진주 칸에 진주. 그다음에 제작해.
Story.Craft.TurnIn | It came out with a trait. But you don't have to use that weapon. | 특성이 붙어서 나왔네. 그런데 그 무기를 꼭 쓸 필요는 없어.
Story.Craft.Offer.2 | Then, right there at the forge, move its trait onto the weapon you're holding. | 다 만들면 바로 대장간에서 그 특성을 네가 들고 있는 무기로 옮겨.
Story.Craft.Transplant.Text | Don't equip the new sword. On the TRANSPLANT tab, put your equipped weapon in RECEIVER and the new sword in DONOR, then move the trait. | 새 검은 장착하지 마세요. 이식 탭에서 장착한 무기는 받는 쪽(RECEIVER), 새 검은 주는 쪽(DONOR)에 넣고 특성을 옮기세요.
Story.Transplant.Title | Transplant a trait to your weapon | 특성을 내 무기로 이식하세요
Story.Transplant.Text | On the TRANSPLANT tab, put your equipped weapon in RECEIVER and the new one in DONOR, then move the trait. | 이식 탭에서 장착한 무기는 받는 쪽(RECEIVER), 새 무기는 주는 쪽(DONOR)에 넣고 특성을 옮기세요.
Story.Transplant.Offer | Move that trait onto the weapon you're holding. The forge's TRANSPLANT tab does it. | 그 특성을 네가 들고 있는 무기로 옮겨. 대장간 이식 탭에서 할 수 있어.
Story.Transplant.Waiting | Your equipped weapon goes in RECEIVER, the new one in DONOR. Then move the trait. | 장착한 무기는 받는 쪽, 새 무기는 주는 쪽. 그다음 특성을 옮겨.
Story.Transplant.TurnIn | Now your weapon has both an enhancement and a trait. | 이제 네 무기는 강화도 특성도 다 갖췄어.
Story.Level.Title | Reach level 5 | 5레벨을 달성하세요
Story.Level.Text | Raids are the fastest way to grow. Come back to the Blacksmith at level 5. | 레이드가 가장 빠르게 강해지는 방법입니다. 5레벨이 되면 대장장이에게 돌아오세요.
Story.Level.Offer | Get a bit stronger. Come back when you reach level 5. | 조금 더 강해져서 와. 5레벨이 되면 다시 와.
Story.Level.Waiting | Raids are the fastest way to grow. Come back at level 5. | 강해지는 데는 레이드가 제일 빨라. 5레벨이 되면 다시 와.
Story.Level.TurnIn | There you are. Take this level 4 sword. | 왔구나. 이 4레벨 검을 받아.
Story.Absorb.Title | Absorb the level 4 sword | 4레벨 검을 흡수하세요
Story.Absorb.Text | On the ABSORB tab, choose your equipped weapon, then feed it the level 4 sword. | 흡수 탭에서 장착한 무기를 고르고, 4레벨 검을 먹이세요.
Story.Absorb.Offer | Don't switch to it. Feed it to your weapon on the ABSORB tab, and your weapon takes its level. | 그걸로 갈아타지 마. 흡수 탭에서 네 무기에 먹이면 네 무기가 그 레벨을 받아.
Story.Absorb.Waiting | ABSORB tab: your equipped weapon first, then the level 4 sword to feed it. | 흡수 탭: 먼저 장착한 무기, 그다음 먹일 4레벨 검.
Story.Absorb.TurnIn.1 | Enhancement, trait, level, all on one weapon. That's how we fight the gods. | 강화, 특성, 레벨이 전부 한 무기에 남았지? 그게 우리가 신에게 맞서는 방법이야.
Story.Absorb.TurnIn.3 | Now go see the Relic Keeper. Something's waiting for you there. | 이제 성유물 관리인을 찾아가 봐. 너를 기다리는 게 있을 거야.
- | Relic received! | 성유물을 받았습니다!
- | Return to the Relic Keeper | 성유물 관리인에게 돌아가기
- | Objective complete! Return to the Relic Keeper. | 목표 달성! 성유물 관리인에게 돌아가세요.
- | The Relic Keeper's Gift | 성유물 관리인의 선물
- | Relic Keeper | 성유물 관리인
- | Keeper of Relics | 유물을 지키는 자
Story2.Intro.1 | So, the blacksmith sent you. Come closer. | 대장장이가 자네를 보냈군. 가까이 오게.
Story2.Intro.2 | When a god falls, pieces of its body remain. We call them relics. | 신이 쓰러지면 그 몸의 조각이 남는다네. 우리는 그것을 성유물이라 부르지.
Story2.Intro.3 | Each relic holds one of the god's powers. Set it in your weapon's socket, and that power becomes your skill. | 성유물마다 신의 힘이 하나씩 깃들어 있네. 무기의 소켓에 끼우면 그 힘이 자네의 스킬이 되지.
Story2.Intro.4 | But each relic answers only to certain weapons. Take this one. It is yours now. | 다만 성유물은 저마다 응하는 무기가 정해져 있네. 이것을 받게. 이제 자네 것일세.
Story2.NotYet | The blacksmith still has lessons for you. Finish them, then come back to me. | 대장장이에게 아직 배울 것이 남았네. 그 가르침을 마치고 다시 오게.
Story2.Done | May the god's power guide your blade. | 신의 힘이 자네의 칼날을 이끌기를.
Story2.Expand.Title | Open a socket on your weapon | 무기의 소켓을 여세요
Story2.Expand.Text | Stand in the red circle by the Relic Keeper. On the EXPAND tab, open your weapon's first socket. | 성유물 관리인 앞 붉은 원 안에 서세요. 확장 탭에서 무기의 첫 소켓을 여세요.
Story2.Expand.Offer.1 | A relic needs a socket to rest in, and your weapon has none yet. | 성유물이 깃들려면 소켓이 있어야 하네. 자네 무기엔 아직 없군.
Story2.Expand.Offer.2 | Opening one takes a Bloodstone and gold. This once, I will provide them. Step into the circle and open it. | 소켓을 여는 데는 신혈석과 골드가 드네. 이번만은 내가 내어 주지. 원 안으로 들어와 열어 보게.
Story2.Expand.Waiting | Step into the red circle and open a socket on the EXPAND tab. | 붉은 원 안으로 들어와 확장 탭에서 소켓을 열게.
Story2.Expand.TurnIn | Good. Now your weapon can hold a relic. | 좋네. 이제 자네 무기가 성유물을 품을 수 있네.
Story2.Socket.Title | Set the relic in your weapon | 무기에 성유물을 끼우세요
Story2.Socket.Text | On the SOCKET tab, pick your weapon and click the relic to set it. | 소켓 탭에서 무기를 고르고 성유물을 눌러 끼우세요.
Story2.Socket.Offer | Now set the relic I gave you into that socket. | 이제 내가 준 성유물을 그 소켓에 끼우게.
Story2.Socket.Waiting | On the SOCKET tab, choose your weapon, then the relic. | 소켓 탭에서 무기를 고르고, 그다음 성유물을 고르게.
Story2.Socket.TurnIn | It has taken hold. Can you feel it? | 자리를 잡았군. 느껴지는가?
Story2.Skill.Title | Use the relic's skill | 성유물 스킬을 사용하세요
Story2.Skill.Text | Hold the weapon with the relic and use its skill once. The training dummy will do. | 성유물을 끼운 무기를 들고 스킬을 한 번 쓰세요. 훈련용 허수아비에 써도 됩니다.
Story2.Skill.Offer | Now call on its power. Hold that weapon and use the skill once. | 이제 그 힘을 불러 보게. 그 무기를 들고 스킬을 한 번 써 보게.
Story2.Skill.Waiting | Hold the weapon with the relic and use its skill. | 성유물을 끼운 무기를 들고 스킬을 쓰게.
Story2.Skill.TurnIn.1 | That is a god's power, now in your hands. | 그것이 신의 힘일세. 이제 자네 손에 있네.
Story2.Skill.TurnIn.2 | If you want more relics, defeat bosses. They sometimes leave behind a Relic Chest. Open it from your bag, and a relic comes out. | 성유물을 더 얻고 싶다면 보스를 쓰러뜨리게. 보스는 가끔 성유물 상자를 남기지. 가방에서 열면 성유물이 하나 나온다네.
Story2.Skill.TurnIn.3 | Bring me two of the same relic, and I will merge them into a stronger one. Those you don't need can be broken into shards. | 같은 성유물 두 개를 가져오면 더 강한 하나로 합쳐 주겠네. 필요 없는 것은 부숴서 조각으로 만들 수 있네.
- | Relic quest ready. Talk to the Relic Keeper. | 성유물 퀘스트 준비 완료. 성유물 관리인에게 말을 걸어 보세요.
- | Added to your bag. | 가방에 넣었습니다.
- | Your bag is full. Placed in an extra slot. | 가방이 가득 차서 초과 칸에 넣었습니다.
Story.Absorb.TurnIn.2 | Here's an awakening stone for what comes next. I'll teach you that another time. | 다음을 위한 각성석이야. 그건 다음에 알려줄게.
## Guide
- | Guide Quest | 길잡이 퀘스트
- | GUIDE  ·  %d/%d | 길잡이  ·  %d/%d
- | Guide complete! | 길잡이 퀘스트 완료!
- | Talk to the Blacksmith | 대장장이에게 말을 거세요
- | The Blacksmith stands by the forge in town. | 대장장이는 마을 대장간 옆에 있습니다.
- | Finish the Blacksmith's quest | 대장장이 퀘스트를 클리어하세요
- | Follow the Blacksmith's lessons to the end. | 대장장이의 수업을 끝까지 따라가세요.
- | Talk to the Relic Keeper | 성유물 관리인에게 말을 거세요
- | The Relic Keeper waits at the Reliquary in town. | 성유물 관리인은 마을 성유물 보관소에서 기다립니다.
- | Finish the Relic Keeper's quest | 성유물 퀘스트를 클리어하세요
- | Follow the Relic Keeper's lessons to the end. | 성유물 관리인의 수업을 끝까지 따라가세요.
- | Spend stat points | 스탯 포인트를 사용하세요
- | Press K to open the stat nodes. You earn stat points as you level up. | K를 눌러 스탯 노드를 열 수 있습니다. 레벨이 오르면 스탯 포인트를 얻습니다.
- | Hunt in a gray building | 회색 건물에서 사냥하세요
- | Press M and enter a building marked in gray to meet Common monsters. Enhancement Stones only drop from monsters. | M을 눌러 회색으로 표시된 건물에 들어가면 common 등급 몬스터를 만날 수 있습니다. 강화석은 몬스터에게서만 나옵니다.
- | Defeat Common monsters | common 등급 몬스터 처치
- | Get Enhancement Stones | 강화석 획득하기
- | Try enhancing a weapon | 무기 강화하기
- | On the forge's ENHANCE tab, enhance a weapon with Enhancement Stones. | 대장간 강화 탭에서 강화석으로 무기를 강화하세요.
- | Craft a plain weapon | 일반 무기 제작하기
- | Don't use a Godscar Pearl (recommended). This weapon is food to level up your equipped weapon. New gear matches your level. | 신흔 진주를 사용하지 마세요(권장). 이 무기는 장착 중인 무기의 레벨을 올리는 데 쓰입니다. 새로 만든 장비의 레벨은 플레이어 레벨을 따라갑니다.
- | Move the level to your equipped weapon | 장착 중인 무기로 레벨 옮기기
- | On the forge's ABSORB tab, pick your equipped weapon first, then the weapon you just crafted. | 대장간 흡수 탭에서 장착 중인 무기를 먼저 고르고, 방금 만든 무기를 나중에 고르세요.
- | Craft armor with a pearl | 진주를 넣어 방어구 제작하기
- | Put the Godscar Pearl in the pearl slot and craft armor. The armor gets a trait. | 신흔 진주를 진주 칸에 넣고 방어구를 제작하세요. 방어구에 특성이 붙습니다.
- | Try enhancing armor | 방어구 강화하기
- | On the forge's ENHANCE tab, enhance your armor with Enhancement Stones. | 대장간 강화 탭에서 강화석으로 방어구를 강화하세요.
- | Defeat the Shutterback | 셔터 갑각 처치하기
- | In the Shop District, the boss appears when 15 minutes of raid time are left. | 상가 거리에서 레이드 남은 시간이 15분이 되면 보스가 나타납니다.
- | Return to town to get your reward | 마을로 돌아가면 보상을 받습니다
## UI.Loading
- | Raid loot is only secured once you extract. | 레이드에서 주운 물건은 탈출해야만 확보됩니다.
- | Die in a raid and your raid loot drops where you fall. | 레이드에서 죽으면 그 판에서 주운 전리품이 쓰러진 자리에 떨어집니다.
- | Die in a raid and you lose the gold you earned there, even if you revive. | 레이드에서 죽으면 그 판에서 번 골드를 잃습니다. 부활해도 돌아오지 않습니다.
- | When the timer runs out, you return to town with your loot. | 시간이 다 되면 전리품을 들고 마을로 돌아갑니다.
- | Gear is locked during a raid. Choose it in Godstayed. | 레이드 중에는 장비를 바꿀 수 없습니다. 신이 머물렀다에서 고르세요.
- | Deicide Stone is the blood of a god, crystallized into red ore. | 신살석은 붉은 광석으로 굳은 신의 피입니다.
- | Relics hold a god's memory. Your Sanity pays for every use. | 성유물에는 신의 기억이 깃들어 있습니다. 쓸 때마다 정신력을 치릅니다.
- | Quit mid-raid and you lose everything you've collected. | 레이드 중에 게임을 끄면 얻은 아이템과 골드를 모두 잃습니다.
- | Relics can be obtained from bosses. | 성유물은 보스에게서 얻을 수 있습니다.
- | Combine two relics to boost their power. | 성유물 두개를 합성하여 성능을 증가시킬 수 있습니다
- | Dismantle relics to get relic shards. | 성유물을 분해하여 성유물 조각을 얻을 수 있습니다
- | Crafted gear matches your current level. | 장비를 제작하면 현재 자신의 레벨의 장비가 제작됩니다.
- | Use a Godscar Pearl to give your weapon a trait. | 신흔 진주를 사용하여 무기에 특성을 부여하세요
- | Infamy drops by 1 every 5 minutes. | 악명은 5분이 지날때마다 1씩 사라집니다.
- | You can't escape for a few seconds after attacking. | 공격한 뒤 몇 초 동안은 탈출할 수 없습니다.
- | The Ash Scavengers keep their safe zones alive with recovered relics. | 잿빛 약탈자들은 되찾은 성유물로 안전 구역을 지킵니다.
- | Entering raid | 레이드 입장
- | Returning to | 귀환
- | Godstayed | 신이 머물렀다
- | Lobby | 로비
- | Craft and upgrade | 제작과 업그레이드
- | Traveling | 이동 중
## World
- | Squad Up | 파티 모집
- | Forge | 대장간
- | Reliquary | 성유물 보관소
- | BUY  ·  SALVAGE  ·  TRADE | 구매  ·  판매  ·  거래
- | PERSONAL VAULT  ·  NO. 07 | 개인 금고  ·  07번
- | Hell Dungeon | 지옥 던전
- | ⚠ GODWOUND BREACH ⚠ | ⚠ 신의 상처 균열 ⚠
- | BUNKER 07  —  LAST SHELTER | 벙커 07  —  마지막 대피소
- | Raid Gate | 레이드 관문
- | SECTOR 7  ·  SURFACE ACCESS  ·  NO RETURN WITHOUT CLEARANCE | 7구역  ·  지상 출입구  ·  허가 없이 귀환 불가
- | Deploy | 출격
## Places
Places.OfficeBuilding.Name | Office Building | 사무 빌딩
Places.OfficeBuilding.Description | A district of glass towers. Loot gets better the higher you climb. | 유리 빌딩이 늘어선 구역. 높이 올라갈수록 전리품이 좋아집니다.
Places.Godwound.Name | The Godwound | 신의 상처
Places.Godwound.Description | A burning wound in the earth. Relic bosses roam here. | 땅에 난 불타는 상처. 성유물 보스들이 돌아다닙니다.
Places.ShopDistrict.Name | Shop District | 상가 거리
Places.ShopDistrict.Description | A ruined shopping street. Shutters open at random. | 폐허가 된 상가 거리. 셔터가 무작위로 열립니다.
Places.Steelworks.Name | Steelworks | 제철소
Places.Steelworks.Description | A dead steel mill. The furnaces are cold, but the workers never left. | 멈춰 버린 제철소. 용광로는 식었지만 작업자들은 떠나지 않았습니다.
Places.RuinedCity.Name | Ruined City | 폐허 도시
Places.TownTower.Name | Town Tower | 마을 탑
## Currency
Currency.Gold.Description | Currency used in the ruins. Spend it in shops and trades. | 폐허에서 쓰는 화폐. 상점과 거래에 씁니다.
Currency.Crystal.Description | A special currency purchased with Robux. | Robux로 사는 특별한 화폐.
## Crates
Crates.SupplyCrate | Supply Crate | 보급 상자
Crates.StoreSupplies | Store Supplies | 상점 물품
Crates.MedicineCabinet | Medicine Cabinet | 약품 수납장
Crates.Toolbox | Toolbox | 공구함
Crates.MechanicsToolbox | Mechanic's Toolbox | 정비공의 공구함
Crates.WorkersToolChest | Worker's Tool Chest | 작업자 공구 상자
Crates.SurvivorStash | Survivor Stash | 생존자 은닉처
## Contracts
Contracts.ClearTheStreet.Title | Clear the Street | 거리 청소
Contracts.ClearTheStreet.Text | Kill %d monsters in the Shop District. | 상가 거리에서 몬스터 %d마리를 처치하세요.
Contracts.ThinTheHorde.Title | Thin the Horde | 무리 솎아 내기
Contracts.ThinTheHorde.Text | Kill %d monsters in any raid. | 아무 레이드에서 몬스터 %d마리를 처치하세요.
Contracts.IntoTheWound.Title | Into the Wound | 상처 속으로
Contracts.IntoTheWound.Text | Kill %d monsters in The Godwound. | 신의 상처에서 몬스터 %d마리를 처치하세요.
Contracts.BigGame.Title | Big Game | 대물 사냥
Contracts.BigGame.Text | Defeat bosses in any raid. | 아무 레이드에서 보스를 처치하세요.
Contracts.ScrapDrive.Title | Scrap Drive | 고철 모으기
Contracts.ScrapDrive.Text | Bring %d Scrap Metal to the board. | 고철 %d개를 게시판으로 가져오세요.
Contracts.Firewood.Title | Firewood | 땔감
Contracts.Firewood.Text | Bring %d Scrap Wood to the board. | 폐목재 %d개를 게시판으로 가져오세요.
Contracts.PatchJob.Title | Patch Job | 땜질
Contracts.PatchJob.Text | Bring %d Duct Tape to the board. | 덕트 테이프 %d개를 게시판으로 가져오세요.
Contracts.NailsForTheWall.Title | Nails for the Wall | 벽에 박을 못
Contracts.NailsForTheWall.Text | Bring %d Rusted Nails to the board. | 녹슨 못 %d개를 게시판으로 가져오세요.
Contracts.SharpSupply.Title | Sharp Supply | 날카로운 보급
Contracts.SharpSupply.Text | Bring %d Saw Blades to the board. | 톱날 %d개를 게시판으로 가져오세요.
Contracts.MakeItHome.Title | Make It Home | 무사 귀환
Contracts.MakeItHome.Text | Extract alive from any raid. | 아무 레이드에서 살아서 탈출하세요.
Contracts.ShoppingTrip.Title | Shopping Trip | 장보기
Contracts.ShoppingTrip.Text | Extract alive from the Shop District. | 상가 거리에서 살아서 탈출하세요.
Contracts.BackFromTheWound.Title | Back From the Wound | 상처에서 돌아오다
Contracts.BackFromTheWound.Text | Extract alive from The Godwound. | 신의 상처에서 살아서 탈출하세요.
## Upgrades
Upgrades.StorageSpace.Name | Storage Space | 보관 공간
Upgrades.StorageSpace.Description | More shelves in your vault. Raises how many stacks your storage can hold. | 금고에 선반을 더 놓습니다. 보관함에 둘 수 있는 묶음 수가 늘어납니다.
Upgrades.BiggerBag.Name | Bigger Bag | 더 큰 가방
Upgrades.BiggerBag.Description | A tougher, roomier pack. More bag slots, so you can carry more loot out of a raid. | 더 튼튼하고 넉넉한 배낭. 가방 칸이 늘어 레이드에서 전리품을 더 많이 가지고 나올 수 있습니다.
Upgrades.SecurePouch.Name | Secure Pouch | 안전 주머니
Upgrades.SecurePouch.Description | A hidden pouch for your best finds. Drag loot into it during a raid. If you die, what is in the pouch stays with you. | 가장 좋은 전리품을 숨겨 두는 주머니. 레이드 중에 전리품을 끌어다 넣으세요. 죽어도 주머니에 든 것은 남습니다.
## Skills
Skills.BladeWhirl.Name | Blade Whirl | 칼날 회오리
Skills.BladeWhirl.Description | Spin on the spot in a storm of shadowed steel, cutting everything around you three times. The last turn throws them back. | 그림자 진 칼날의 폭풍 속에서 제자리를 돌며 주위의 모든 것을 세 번 벱니다. 마지막 회전은 적을 뒤로 날려 버립니다.
Skills.ShadowStep.Name | Shadow Step | 그림자 걸음
Skills.ShadowStep.Description | Melt into shadow and reappear behind the nearest foe, driving your blade into its back. Nothing can touch you while you are unseen. | 그림자에 녹아들어 가장 가까운 적의 등 뒤에 나타나 칼날을 꽂습니다. 모습을 감춘 동안에는 아무것도 당신을 건드리지 못합니다.
Skills.ShadowChain.Name | Shadow Chain | 그림자 연쇄
Skills.ShadowChain.Description | Vanish into shadow and cut through every foe around your mark, one after another, never striking the same one twice. Then return to the first and finish it - the more it has bled, the harder it falls. | 그림자 속으로 사라져 표식 주위의 적을 하나씩 베어 나갑니다. 같은 적은 두 번 베지 않습니다. 그리고 첫 번째 적에게 돌아가 끝을 냅니다. 피를 많이 흘렸을수록 더 크게 쓰러집니다.
Skills.Vanish.Name | Vanish | 은신
Skills.Vanish.Description | Slip out of sight and leave a still copy of yourself behind. Foes chase the copy while you move faster, unseen. Striking or using another skill reveals you, and that first blow lands harder. | 모습을 감추고 그 자리에 움직이지 않는 분신을 남깁니다. 적이 분신을 쫓는 동안 당신은 보이지 않은 채 더 빠르게 움직입니다. 공격하거나 다른 스킬을 쓰면 모습이 드러나고, 그 첫 일격은 더 강하게 들어갑니다.
Skills.LeapStrike.Name | Leap Strike | 도약 강타
Skills.LeapStrike.Description | Vault high and drive your spear down where you aim. The ground breaks around the point, hurling everything nearby away. Nothing can touch you in the air. | 높이 뛰어올라 겨눈 곳에 창을 내리꽂습니다. 창끝 주위의 땅이 갈라지며 근처의 모든 것을 날려 버립니다. 공중에 있는 동안에는 아무것도 당신을 건드리지 못합니다.
Skills.SpearSweep.Name | Spear Sweep | 창 휩쓸기
Skills.SpearSweep.Description | Swing your spear in one full circle at arm's length. Everything it reaches is hurled away. | 팔을 쭉 뻗어 창을 한 바퀴 크게 휘두릅니다. 창이 닿는 모든 것이 날아갑니다.
Skills.SpearOfGod.Name | Spear of God | 신의 창
Skills.SpearOfGod.Description | Point your spear at the ground and call down a colossal lance of light from the sky. It pierces everything around where it lands and pins them in place. | 창끝으로 땅을 가리키면 하늘에서 거대한 빛의 창이 떨어집니다. 떨어진 곳 주위의 모든 것을 꿰뚫어 그 자리에 묶어 둡니다.
Skills.ChainHook.Name | Chain Hook | 사슬 갈고리
Skills.ChainHook.Description | Hurl your spear on a length of chain. Whatever it bites is dragged to your feet. | 사슬에 매단 창을 던집니다. 창에 걸린 것은 발밑까지 끌려옵니다.
Skills.SunfireOrb.Name | Sunfire Orb | 태양불 구슬
Skills.SunfireOrb.Description | Opens a sacred circle and hurls an orb of holy fire that bursts on impact. | 신성한 원을 펼치고, 부딪히면 터지는 성스러운 불의 구슬을 던집니다.
Skills.GroundSlam.Name | Ground Slam | 대지 강타
Skills.GroundSlam.Description | Slams the ground and drives a wave of sacred earth spikes forward, launching every enemy in its path. | 땅을 내리쳐 신성한 바위 가시의 물결을 앞으로 밀어 보내고, 그 길에 있는 모든 적을 띄워 올립니다.
Skills.JudgmentHalo.Name | Judgment Halo | 심판의 광륜
Skills.JudgmentHalo.Description | A halo of judgment descends around you, drags every nearby enemy to its heart, and bursts in a pillar of holy light. | 심판의 광륜이 주위에 내려와 근처의 모든 적을 한가운데로 끌어당긴 뒤 성스러운 빛기둥으로 터집니다.
Skills.Parry.Name | Parry | 패링
Skills.Parry.Description | Raise your weapon to catch an incoming blow. A caught strike is turned back on the attacker, leaving it stunned. | 무기를 들어 날아오는 공격을 받아 냅니다. 받아 낸 공격은 상대에게 되돌아가고, 상대는 기절합니다.
Skills.PiercingLunge.Name | Piercing Lunge | 관통 돌진
Skills.PiercingLunge.Description | Lower the spearhead and charge, skewering every enemy in your path. Nothing can touch you mid-charge. | 창끝을 낮추고 돌진해 길에 있는 모든 적을 꿰뚫습니다. 돌진하는 동안에는 아무것도 당신을 건드리지 못합니다.
Skills.FlashSlash.Name | Flash Slash | 섬광 베기
Skills.FlashSlash.Description | Vanish forward in a single stroke of light. A heartbeat later, everything you passed through falls apart. Nothing can touch you mid-dash. | 한 줄기 빛이 되어 앞으로 사라집니다. 한순간 뒤, 지나간 자리의 모든 것이 갈라집니다. 돌진하는 동안에는 아무것도 당신을 건드리지 못합니다.
Skills.CrescentSlash.Name | Crescent Slash | 초승달 베기
Skills.CrescentSlash.Description | Draw back and cleave a great crescent of light before you, hurling everything in its arc away. | 무기를 끌어당겼다가 앞으로 거대한 초승달 모양의 빛을 베어 내, 그 호 안의 모든 것을 날려 버립니다.
Skills.TripleSlash.Name | Triple Slash | 삼연참
Skills.TripleSlash.Description | Three cuts faster than the eye can follow, each a step deeper. The last one throws everything in front of you back. | 눈으로 좇을 수 없을 만큼 빠른 세 번의 베기. 한 번 벨 때마다 한 걸음씩 파고듭니다. 마지막 베기는 앞의 모든 것을 뒤로 날려 버립니다.
Skills.BladeTempest.Name | Blade Tempest | 칼날 폭풍
Skills.BladeTempest.Description | Two crescents of steel, then a crossing storm. Every cut tears through all that stands in line. | 강철 초승달 두 번, 이어서 교차하는 폭풍. 한 번 벨 때마다 줄지어 선 모든 것을 찢어 놓습니다.
Skills.PhantomEdge.Name | Phantom Edge | 환영 칼날
Skills.PhantomEdge.Description | Leave a blue afterimage where you stand. For a few seconds it repeats your strikes a heartbeat later, then shatters in a burst of steel. Press again to step into it and break it at once. | 선 자리에 푸른 잔상을 남깁니다. 몇 초 동안 잔상이 한순간 늦게 당신의 공격을 따라 하다가 강철 파편으로 부서집니다. 다시 누르면 잔상 속으로 들어가 바로 부숩니다.
Skills.SunderedAir.Name | Sundered Air | 허공 절단
Skills.SunderedAir.Description | Cut the air itself where you aim. The slashes hang there, drawing foes in, until your blade slides home and every one of them opens at once. | 조준한 곳의 허공을 벱니다. 칼자국은 그 자리에 남아 적을 끌어들이다가, 칼이 칼집에 들어가는 순간 한꺼번에 벌어집니다.
Skills.RedHarvest.Name | Red Harvest | 붉은 수확
Skills.RedHarvest.Description | Spin the blade and begin the harvest. For {duration} seconds, every strike leaves a hook in your foe, up to {maxMarks}. Cast again to tear them all out at once for up to {p_damage}% of weapon damage, more for every hook. When time runs out, they tear free on their own. | 칼을 돌려 쥐고 수확을 시작합니다. {duration}초 동안 공격이 맞을 때마다 적에게 갈고리 자국을 하나씩, 최대 {maxMarks}개까지 남깁니다. 다시 쓰면 모든 자국을 한꺼번에 뜯어 자국 수에 따라 무기 피해의 최대 {p_damage}%를 줍니다. 시간이 다 되면 저절로 뜯겨 나갑니다.
Skills.StoneHusk.Name | Stone Husk | 돌껍질
Skills.StoneHusk.NoBurstDescription | Drive your spear into the ground and wear the stone it wakes. The husk takes damage in your place, up to {p_shieldRatio}% of your max health, and crumbles away over {duration} seconds. From Epic grade, it bursts when it gives out. | 창을 땅에 박아 깨어난 돌을 몸에 두릅니다. 돌껍질은 최대 체력의 {p_shieldRatio}%까지 피해를 대신 받고 {duration}초에 걸쳐 부서져 내립니다. 영웅 등급부터는 다 부서질 때 사방으로 터집니다.
Skills.StoneHusk.Description | Drive your spear into the ground and wear the stone it wakes. The husk takes damage in your place, up to {p_shieldRatio}% of your max health, and crumbles away over {duration} seconds. When it gives out, it bursts for {p_damage}% of weapon damage to everything within {radius} studs. | 창을 땅에 박아 깨어난 돌을 몸에 두릅니다. 돌껍질은 최대 체력의 {p_shieldRatio}%까지 피해를 대신 받고 {duration}초에 걸쳐 부서져 내립니다. 다 부서지면 사방으로 터져 {radius}스터드 안의 모든 적에게 무기 피해의 {p_damage}%를 줍니다.
Skills.NamelessVow.Name | Nameless Vow | 이름 없는 맹세
Skills.NamelessVow.Description | Raise your blade until the gem's light fills it, then bring it down in one long stroke, cutting everything within {length} studs ahead for {p_damage}% of weapon damage. | 보석의 빛이 칼날에 가득 찰 때까지 검을 들어 올렸다가 한 번에 길게 내려베어, 앞쪽 {length}스터드 안의 모든 적에게 무기 피해의 {p_damage}%를 줍니다.
Skills.Earthbreaker.Name | Earthbreaker | 대지 분쇄
Skills.Earthbreaker.Description | Bring your weapon down with all your weight. The ground splits around you and hurls every nearby enemy away. | 온 체중을 실어 무기를 내리칩니다. 주위의 땅이 갈라지며 근처의 모든 적을 날려 버립니다.
Skills.ShoulderCharge.Name | Shoulder Charge | 어깨 돌진
Skills.ShoulderCharge.Description | Drop your shoulder and charge. Anything in your way is carried along and thrown aside at the end. Nothing can touch you mid-charge. | 어깨를 낮추고 돌진합니다. 길을 막는 것은 함께 밀려가다가 끝에서 옆으로 내던져집니다. 돌진하는 동안에는 아무것도 당신을 건드리지 못합니다.
Skills.ExecutionersFall.Name | Executioner's Fall | 처형인의 일격
Skills.ExecutionersFall.Description | Hold to raise your weapon and gather its weight, then release to bring it down. The longer you hold, the harder and wider it lands, and the wounded suffer most. | 누르고 있으면 무기를 들어 올려 무게를 모으고, 떼면 내리칩니다. 오래 누를수록 더 세고 넓게 떨어지며, 다친 적일수록 더 큰 피해를 입습니다.
Skills.IronWill.Name | Iron Will | 강철 의지
Skills.IronWill.Description | A great shield of light crashes down before you. For a few seconds nothing can move you, you take less damage, and every nearby enemy turns to face you. | 거대한 빛의 방패가 앞에 내리꽂힙니다. 몇 초 동안 밀려나지 않고, 받는 피해가 줄며, 근처의 모든 적이 당신을 향해 돌아섭니다.
## Relics
Relics.Parry.Description | Raise your weapon for {window} seconds to catch an incoming blow from the front. A caught strike is turned back on the attacker for {p_damage}% of weapon damage and stuns it for {stun} seconds (shortened on bosses). | 무기를 들어 {window}초 동안 앞쪽에서 날아오는 공격을 받아 냅니다. 받아 낸 공격은 상대에게 되돌아가 무기 피해의 {p_damage}%를 주고 {stun}초 동안 기절시킵니다(보스는 기절 시간이 줄어듭니다).
Relics.ShadowStep.Description | Melt into shadow and reappear behind the nearest foe within {maxDistance} studs, driving your blade into its back for {p_damage}% of weapon damage (Flinch: {flinch}s). You cannot be touched while you are unseen. | 그림자에 녹아들어 {maxDistance}스터드 안에서 가장 가까운 적의 등 뒤에 나타나 칼날을 꽂습니다(무기 피해의 {p_damage}%, 경직 {flinch}초). 모습을 감춘 동안에는 무적입니다.
Relics.BladeWhirl.Description | Spin on the spot in a storm of shadowed steel, cutting everything within {radius} studs three times for {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}% and {p_damage_x_hits_3_damage}% of weapon damage. The last turn throws them back (Knockback: {hits_3_knockback}). | 그림자 진 칼날의 폭풍 속에서 제자리를 돌며 반경 {radius}스터드 안의 모든 적을 세 번 벱니다(무기 피해의 {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}%, {p_damage_x_hits_3_damage}%). 마지막 회전은 적을 뒤로 날려 버립니다(넉백: {hits_3_knockback}).
Relics.ShadowChain.Description | Vanish into shadow and cut up to {maxTargets} foes within {chainRadius} studs of your mark, one after another, for {p_damage}% of weapon damage each, never striking the same one twice. Then return to the first and finish it for {p_executeBase}% of weapon damage + {p_executeScale}% x its lost health ratio (bosses: bonus capped at {p_executeBossCap}%). | 그림자 속으로 사라져 표식 주위 {chainRadius}스터드 안의 적을 최대 {maxTargets}명까지 하나씩 벱니다(각 무기 피해의 {p_damage}%, 같은 적은 두 번 베지 않음). 그리고 첫 번째 적에게 돌아가 끝을 냅니다(무기 피해의 {p_executeBase}% + 잃은 체력 비율 x {p_executeScale}%, 보스는 추가분 최대 {p_executeBossCap}%).
Relics.Vanish.Description | Slip out of sight and leave a still copy of yourself behind. For {duration} seconds foes chase the copy while you move {p_speedBoost}% faster, unseen. Striking or using another skill reveals you, and everything you deal in the next {ambushWindow} seconds is increased to {p_ambushMult}%. | 모습을 감추고 그 자리에 움직이지 않는 분신을 남깁니다. {duration}초 동안 적은 분신을 쫓고, 당신은 보이지 않은 채 이동 속도가 {p_speedBoost}% 빨라집니다. 공격하거나 다른 스킬을 쓰면 모습이 드러나고, 이후 {ambushWindow}초 동안 주는 피해가 {p_ambushMult}%가 됩니다.
Relics.SunfireOrb.Description | Opens a sacred circle and hurls an orb of holy fire up to {maxDistance} studs that bursts on impact, dealing {p_damage}% of weapon damage to everything within {blastRadius} studs. | 신성한 원을 펼치고 최대 {maxDistance}스터드를 날아가 부딪히면 터지는 성스러운 불의 구슬을 던집니다. 터진 곳 반경 {blastRadius}스터드 안의 적에게 무기 피해의 {p_damage}%를 줍니다.
Relics.JudgmentHalo.Description | A halo of judgment descends up to {distance} studs ahead and drags every enemy within {radius} studs to its heart (Slow: {p_slow_value}% for {slow_duration}s). {blastDelay}s later it bursts in a pillar of holy light, dealing {p_damage}% of weapon damage within {blastRadius} studs. | 심판의 광륜이 앞쪽 최대 {distance}스터드에 내려와 반경 {radius}스터드 안의 모든 적을 한가운데로 끌어당깁니다(이동 속도 {p_slow_value}% 감소, {slow_duration}초). {blastDelay}초 뒤 성스러운 빛기둥으로 터져 반경 {blastRadius}스터드 안의 적에게 무기 피해의 {p_damage}%를 줍니다.
Relics.FlashSlash.Description | Vanish forward {distance} studs in a single stroke of light. {cutDelay} seconds later, everything you passed through ({width} studs wide) falls apart for {p_damage}% of weapon damage (Flinch: {flinch}s). You cannot be touched mid-dash, and killing a foe lets you cast again within {recastWindow} seconds with no cooldown. | 한 줄기 빛이 되어 앞으로 {distance}스터드를 사라집니다. {cutDelay}초 뒤, 지나간 자리(폭 {width}스터드)의 모든 적이 갈라집니다(무기 피해의 {p_damage}%, 경직 {flinch}초). 돌진하는 동안에는 무적이며, 적을 처치하면 {recastWindow}초 안에 쿨타임 없이 한 번 더 쓸 수 있습니다.
Relics.CrescentSlash.Description | Draw back and cleave a great crescent of light across a {arc} degree arc, {radius} studs deep. Everything in the arc takes {p_damage}% of weapon damage and is hurled away (Knockback: {knockback}). | 무기를 끌어당겼다가 앞쪽 {arc}도, {radius}스터드 범위에 거대한 초승달 모양의 빛을 베어 냅니다. 호 안의 모든 적이 무기 피해의 {p_damage}%를 받고 날아갑니다(넉백: {knockback}).
Relics.TripleSlash.Description | Three cuts faster than the eye can follow across a {arc} degree arc, {radius} studs deep, for {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}% and {p_damage_x_hits_3_damage}% of weapon damage. Each cut steps you {step} studs deeper, and the last one throws everything in front of you back (Knockback: {hits_3_knockback}). | 눈으로 좇을 수 없을 만큼 빠르게 앞쪽 {arc}도, {radius}스터드 범위를 세 번 벱니다(무기 피해의 {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}%, {p_damage_x_hits_3_damage}%). 한 번 벨 때마다 {step}스터드씩 파고들고, 마지막 베기는 앞의 모든 것을 뒤로 날려 버립니다(넉백: {hits_3_knockback}).
Relics.BladeTempest.Description | Two crescents of steel, then a crossing storm. Each {length}-stud slash pierces everything in line for {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}% and {p_damage_x_hits_3_damage}% of weapon damage. The last, X-shaped slash is {hits_3_width} studs wide and throws them back (Knockback: {hits_3_knockback}). | 강철 초승달 두 번, 이어서 교차하는 폭풍. 길이 {length}스터드의 검기가 줄지어 선 모든 적을 꿰뚫습니다(무기 피해의 {p_damage_x_hits_1_damage}%, {p_damage_x_hits_2_damage}%, {p_damage_x_hits_3_damage}%). 마지막 X자 검기는 폭 {hits_3_width}스터드로 적을 뒤로 날려 버립니다(넉백: {hits_3_knockback}).
Relics.PhantomEdge.Description | Leave a blue afterimage where you stand and cut around it ({radius} studs, {p_damage}% of weapon damage). For {duration} seconds it repeats your strikes {echoDelay} seconds later at {p_echoScale}% damage, then shatters in a burst of steel ({burstRadius} studs, {p_burstDamage}% of weapon damage, Knockback: {knockback}). Press again to step into it and break it at once. | 선 자리에 푸른 잔상을 남기며 주위를 벱니다(반경 {radius}스터드, 무기 피해의 {p_damage}%). {duration}초 동안 잔상이 {echoDelay}초 늦게 당신의 공격을 {p_echoScale}%의 피해로 따라 하다가 강철 파편으로 터집니다(반경 {burstRadius}스터드, 무기 피해의 {p_burstDamage}%, 넉백: {knockback}). 다시 누르면 잔상 속으로 들어가 바로 터뜨립니다.
Relics.SunderedAir.Description | Cut the air itself up to {maxDistance} studs away, drawing in foes within {radius} studs (Slow: {p_slow_value}% for {slow_duration}s). Five slashes each deal {p_damage_x_hits_1_damage}% of weapon damage and hang where they fell. {severTime} seconds after you cast, they all open at once, dealing {p_damage_x_severPerCut}% of weapon damage for every slash that struck the target. | 최대 {maxDistance}스터드 떨어진 허공을 베어 반경 {radius}스터드 안의 적을 끌어들입니다(이동 속도 {p_slow_value}% 감소, {slow_duration}초). 다섯 번의 베기가 각각 무기 피해의 {p_damage_x_hits_1_damage}%를 주고 그 자리에 칼자국으로 남습니다. 시전 {severTime}초 뒤 칼자국이 한꺼번에 벌어지며, 대상이 맞은 칼자국 하나마다 무기 피해의 {p_damage_x_severPerCut}%를 줍니다.
Relics.GroundSlam.Description | Slams the ground and drives a {length}-stud-long, {width}-stud-wide wave of sacred earth spikes forward, hitting every enemy in its path for {p_damage}% of weapon damage and launching them for {airborne} second. | 땅을 내리쳐 길이 {length}스터드, 폭 {width}스터드의 성스러운 바위 가시 물결을 앞으로 밀어 보냅니다. 길에 있는 모든 적에게 무기 피해의 {p_damage}%를 주고 {airborne}초 동안 띄워 올립니다.
Relics.Earthbreaker.Description | Bring your weapon down with all your weight. The ground splits around you, dealing {p_damage}% of weapon damage to every enemy within {radius} studs and hurling them away (Knockback: {knockback}, half at the edge). | 온 체중을 실어 무기를 내리칩니다. 땅이 갈라지며 반경 {radius}스터드 안의 모든 적에게 무기 피해의 {p_damage}%를 주고 날려 버립니다(넉백: {knockback}, 가장자리는 절반).
Relics.ShoulderCharge.Description | Drop your shoulder and charge {distance} studs. Anything in your way ({width} studs wide) takes {p_damage}% of weapon damage, is carried along, and is thrown aside at the end (Knockback: {knockback}). You cannot be touched mid-charge. | 어깨를 낮추고 {distance}스터드를 돌진합니다. 길을 막는 적(폭 {width}스터드)에게 무기 피해의 {p_damage}%를 주고 함께 밀고 가다가 끝에서 옆으로 내던집니다(넉백: {knockback}). 돌진하는 동안에는 무적입니다.
Relics.ExecutionersFall.Description | Hold up to {chargeMax} seconds to raise your weapon and gather its weight, then release to bring it down. Deals {p_damage}% of weapon damage in {radiusMin} studs, up to {p_damage_x_chargeDamage}% in {radiusMax} studs when fully charged (Knockback: {knockback}, half if released at once). Wounded foes take up to {1_plus_executeBonus}x more. | 누르고 있으면 최대 {chargeMax}초까지 무기를 들어 올려 무게를 모으고, 떼면 내리칩니다. 무기 피해의 {p_damage}%를 반경 {radiusMin}스터드에, 완전히 모으면 최대 {p_damage_x_chargeDamage}%를 반경 {radiusMax}스터드에 줍니다(넉백: {knockback}, 바로 떼면 절반). 다친 적일수록 최대 {1_plus_executeBonus}배의 피해를 입습니다.
Relics.IronWill.Description | A great shield of light crashes down before you. For {duration} seconds nothing can move you, you take {p_damageReduction}% less damage, and every enemy within {tauntRadius} studs turns to face you. | 거대한 빛의 방패가 앞에 내리꽂힙니다. {duration}초 동안 밀려나지 않고, 받는 피해가 {p_damageReduction}% 줄며, 반경 {tauntRadius}스터드 안의 모든 적이 당신만 쫓습니다.
Relics.PiercingLunge.Description | Lower the spearhead and charge {distance} studs, skewering every enemy in a {width}-stud-wide path for {p_damage}% of weapon damage (Flinch: {flinch}s). You cannot be touched mid-charge. | 창끝을 낮추고 {distance}스터드를 돌진해 폭 {width}스터드 길에 있는 모든 적을 꿰뚫습니다(무기 피해의 {p_damage}%, 경직 {flinch}초). 돌진하는 동안에는 무적입니다.
Relics.ChainHook.Description | Hurl your spear on a chain up to {maxDistance} studs. Whatever it bites takes {p_damage}% of weapon damage, is dragged to your feet and stunned for {stun} seconds (bosses take damage only). | 사슬에 매단 창을 최대 {maxDistance}스터드까지 던집니다. 창에 걸린 적은 무기 피해의 {p_damage}%를 받고 발밑까지 끌려오며 {stun}초 동안 기절합니다(보스는 피해만 받습니다).
Relics.LeapStrike.Description | Vault high and drive your spear down up to {maxDistance} studs away. The ground breaks around the point, dealing {p_damage}% of weapon damage within {radius} studs and hurling everything away (Knockback: {knockback}). You cannot be touched in the air. | 높이 뛰어올라 최대 {maxDistance}스터드 앞의 겨눈 곳에 창을 내리꽂습니다. 창끝 주위의 땅이 갈라지며 반경 {radius}스터드 안의 모든 적에게 무기 피해의 {p_damage}%를 주고 날려 버립니다(넉백: {knockback}). 공중에 있는 동안에는 무적입니다.
Relics.SpearSweep.Description | Swing your spear in one full circle at arm's length. Everything within {radius} studs takes {p_damage}% of weapon damage and is hurled away (Knockback: {flingDistance}). | 팔을 쭉 뻗어 창을 한 바퀴 크게 휘두릅니다. 반경 {radius}스터드 안의 모든 적이 무기 피해의 {p_damage}%를 받고 날아갑니다(넉백: {flingDistance}).
Relics.SpearOfGod.Description | Point your spear at the ground and call down three colossal lances of light up to {maxDistance} studs away. Each pierces everything within {strikes_1_radius} studs for {p_damage_x_strikes_1_damage}%, {p_damage_x_strikes_2_damage}% and {p_damage_x_strikes_3_damage}% of weapon damage, and the last one pins them in place for {root} seconds. | 창끝으로 땅을 가리키면 최대 {maxDistance}스터드 앞의 겨눈 곳에 하늘에서 거대한 빛의 창이 세 번 떨어집니다. 반경 {strikes_1_radius}스터드 안의 모든 적을 꿰뚫어 무기 피해의 {p_damage_x_strikes_1_damage}%, {p_damage_x_strikes_2_damage}%, {p_damage_x_strikes_3_damage}%를 주고, 마지막 창은 {root}초 동안 그 자리에 묶어 둡니다.
## Items
Items.Bandage.Name | Bandage | 붕대
Items.Bandage.Description | A simple bandage for emergency first aid. | 응급 처치용 간단한 붕대.
Items.Painkillers.Name | Painkillers | 진통제
Items.Painkillers.Description | A rattling bottle of pills. Swallow on the move; the pain fades slowly. | 달그락거리는 알약 병. 걸으면서 삼킬 수 있고, 통증이 천천히 가라앉습니다.
Items.FirstAidKit.Name | First Aid Kit | 구급상자
Items.FirstAidKit.Description | A dented army medkit. Find cover, patch up, and get back in the fight. | 찌그러진 군용 구급상자. 엄폐한 뒤 치료하고 다시 싸움에 나서세요.
Items.SurgicalKit.Name | Surgical Kit | 수술 도구
Items.SurgicalKit.Description | A leather roll of field surgery tools. Takes time and a steady hand, but mends deep wounds. | 야전 수술 도구를 말아 둔 가죽 꾸러미. 시간이 걸리고 손이 떨리면 안 되지만, 깊은 상처도 아물게 합니다.
Items.PurificationSerum.Name | Purification Serum | 정화 혈청
Items.PurificationSerum.Description | Washes away divine contamination and restores sanity. | 신성 오염을 씻어 내고 정신력을 회복합니다.
Items.DeicideStone.Name | Deicide Stone | 신살석
Items.DeicideStone.Description | A fully awakened Deicide Stone pulsing with the absolute malice of a dead god. Binding this relic to a weapon severs the boundaries of mortal physics, turning the blade into a divine-slaying instrument. | 죽은 신의 절대적인 악의로 맥동하는, 완전히 깨어난 신살석. 이 성유물을 무기에 묶으면 필멸의 물리 법칙이 끊어지고, 칼날은 신을 베는 도구가 됩니다.
Items.ScrapMetal.Name | Scrap Metal | 고철
Items.ScrapMetal.Description | Rusty scraps salvaged from the ruins. Used to craft weapons at the blacksmith. | 폐허에서 건진 녹슨 쇳조각. 대장장이에게서 무기를 제작하는 데 씁니다.
Items.EnhanceStone.Name | Enhancement Stone | 강화석
Items.EnhanceStone.Description | A cluster of blue crystal, clear as glass and hard as steel, with a cold light burning inside. Only the creatures of the ruins carry it. The blacksmith hammers it into weapons and armor to enhance them. | 유리처럼 맑고 강철처럼 단단한 푸른 결정. 속에서 차가운 빛이 타오릅니다. 폐허의 괴물들만 지니고 있습니다. 대장장이가 무기와 방어구에 두드려 넣어 강화합니다.
Items.GrindingStone.Name | Grinding Stone | 숫돌
Items.GrindingStone.Description | A high-density sharpening stone salvaged from a building maintenance workshop. | 건물 관리 작업장에서 건진 고밀도 숫돌.
Items.SurgicalBlade.Name | Surgical Blade | 수술용 칼날
Items.SurgicalBlade.Description | Found inside sealed medical supply cases in a deserted hospital. | 버려진 병원의 봉인된 의료 용품 상자 안에서 찾았습니다.
Items.CrystallizedBlade.Name | Crystallized Catalyst | 결정화된 촉매
Items.CrystallizedBlade.Description | Unstable chemical crystals recovered from a ruined school science lab. | 무너진 학교 과학실에서 건진 불안정한 화학 결정.
Items.DeicideStoneShard.Name | Deicide Stone Shard | 신살석 파편
Items.DeicideStoneShard.Description | A razor-sharp shard chipped from a Deicide Stone. Cold to the touch, it pulses with a faint crimson light. | 신살석에서 떨어져 나온 면도날처럼 날카로운 파편. 만지면 차갑고, 희미한 진홍빛으로 맥동합니다.
Items.ScrapWood.Name | Scrap Wood | 폐목재
Items.ScrapWood.Description | Splintered planks from collapsed homes. Good enough for a handle. | 무너진 집에서 나온 쪼개진 널빤지. 손잡이로 쓰기엔 충분합니다.
Items.RustedNails.Name | Rusted Nails | 녹슨 못
Items.RustedNails.Description | A fistful of bent, rusted nails. Still sharp where it counts. | 구부러지고 녹슨 못 한 줌. 필요한 곳은 아직 날카롭습니다.
Items.DuctTape.Name | Duct Tape | 덕트 테이프
Items.DuctTape.Description | Holds the world together, one weapon at a time. | 무기 하나씩, 세상을 붙들어 놓습니다.
Items.SawBlade.Name | Saw Blade | 톱날
Items.SawBlade.Description | A chipped circular saw blade pulled from a dead workshop. | 멈춘 작업장에서 뽑아 온 이 빠진 원형 톱날.
Items.SlagChunk.Name | Slag Chunk | 슬래그 덩어리
Items.SlagChunk.Description | A lump of cooled slag scraped off the casting floor. Heavier and harder than scrap, it hammers into blades and armor plates. | 주조장 바닥에서 긁어낸 식은 슬래그 덩어리. 고철보다 무겁고 단단해서 두드려 무기 날과 갑옷 판을 만듭니다.
Items.SteelRivets.Name | Steel Rivets | 강철 리벳
Items.SteelRivets.Description | A tin of mill rivets, still bright under the soot. They hold plate together where nails would shear. | 그을음 아래에서도 아직 반짝이는 제철소 리벳 한 통. 못이 부러질 곳에서도 판을 단단히 묶어 줍니다.
Items.MachineGrease.Name | Machine Grease | 기계 그리스
Items.MachineGrease.Description | Thick black grease from the rolling mill's gearboxes. It seals joints and keeps a weapon from seizing in the heat. | 압연기 기어박스에서 퍼낸 걸쭉한 검은 그리스. 이음새를 막고 열기 속에서도 무기가 뻑뻑해지지 않게 합니다.
Items.HoistChain.Name | Hoist Chain | 호이스트 체인
Items.HoistChain.Description | A length of crane chain torn from the hoists. Wrapped around a grip or a haft, it never lets go. | 크레인 호이스트에서 뜯어 낸 쇠사슬. 손잡이나 자루에 감으면 절대 놓치지 않습니다.
Items.FireproofCanvas.Name | Fireproof Canvas | 방화 캔버스
Items.FireproofCanvas.Description | Heat-proof cloth cut from a furnace worker's suit. It lines armor against blows and burns alike. | 용광로 작업복에서 잘라 낸 내열 천. 갑옷 안감으로 대면 타격도 화상도 막아 줍니다.
Items.TemperedSteelIngot.Name | Tempered Steel Ingot | 담금질 강철괴
Items.TemperedSteelIngot.Description | A bar from the last good pour before the mill went dark. The heart of any blade worth carrying out of the steelworks. | 제철소가 멈추기 전 마지막으로 제대로 부은 쇠막대. 제철소에서 들고 나올 만한 칼이라면 모두 이것으로 만듭니다.
Items.EmberCore.Name | Ember Core | 잔불 핵
Items.EmberCore.Description | A knot of furnace heat that never cooled. Something divine is still burning inside it. | 끝내 식지 않은 용광로의 열 덩어리. 안에서 무언가 신성한 것이 아직 타고 있습니다.
Items.UncommonAwakeningStone.Name | Uncommon Awakening Stone | 고급 각성석
Items.UncommonAwakeningStone.Description | A crystal that awakens a weapon to Uncommon grade at the blacksmith. | 대장장이에게서 무기를 고급 등급으로 각성시키는 결정.
Items.RareAwakeningStone.Name | Rare Awakening Stone | 희귀 각성석
Items.RareAwakeningStone.Description | A crystal that awakens a weapon to Rare grade at the blacksmith. | 대장장이에게서 무기를 희귀 등급으로 각성시키는 결정.
Items.EpicAwakeningStone.Name | Epic Awakening Stone | 영웅 각성석
Items.EpicAwakeningStone.Description | A crystal that awakens a weapon to Epic grade at the blacksmith. | 대장장이에게서 무기를 영웅 등급으로 각성시키는 결정.
Items.LegendaryAwakeningStone.Name | Legendary Awakening Stone | 전설 각성석
Items.LegendaryAwakeningStone.Description | A crystal that awakens a weapon to Legendary grade at the blacksmith. | 대장장이에게서 무기를 전설 등급으로 각성시키는 결정.
Items.RelicShard.Name | Relic Shard | 성유물 파편
Items.RelicShard.Description | A splinter of divine power torn from a guardian of the Godwound. Gather enough and the relic keeper can forge them into a whole relic. | 신의 상처의 수호자에게서 뜯겨 나온 신성한 힘의 조각. 충분히 모으면 성유물 관리인이 온전한 성유물로 만들어 줍니다.
Items.RelicShards | Relic Shards | 성유물 파편
Items.CommonGodscarPearl.Name | Common Godscar Pearl | 일반 신흔 진주
Items.GodscarPearl.Description | A pearl formed in the wound of a fallen god. Add it when crafting to grant a random trait. Its grade affects the trait value. | 쓰러진 신의 상처에서 생긴 진주. 제작할 때 넣으면 무작위 특성이 붙습니다. 진주 등급이 특성 수치에 영향을 줍니다.
Items.UncommonGodscarPearl.Name | Uncommon Godscar Pearl | 고급 신흔 진주
Items.RareGodscarPearl.Name | Rare Godscar Pearl | 희귀 신흔 진주
Items.EpicGodscarPearl.Name | Epic Godscar Pearl | 영웅 신흔 진주
Items.LegendaryGodscarPearl.Name | Legendary Godscar Pearl | 전설 신흔 진주
Items.Blueprint.Name | %s Blueprint | %s 설계도
Items.ScrapPlateVestBlueprint.Description | A creased, oil-stained sheet showing how to rivet scrap plates onto a work vest. Use it to learn the recipe at the blacksmith. | 작업 조끼에 고철판을 리벳으로 박는 법이 그려진, 구겨지고 기름 묻은 종이. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.RiotVestBlueprint.Description | A police supply sheet for a padded riot vest, first-aid pouch marked in pencil. Use it to learn the recipe at the blacksmith. | 패드를 댄 진압 조끼의 경찰 보급 문서. 구급 주머니가 연필로 표시돼 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.ButchersApronBlueprint.Description | A slaughterhouse supply sheet for a heavy leather apron, the margins smudged with grease. Use it to learn the recipe at the blacksmith. | 두꺼운 가죽 앞치마의 도축장 보급 문서. 여백이 기름으로 얼룩져 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.RimeheartMailBlueprint.Description | A frost-rimed sheet that never quite thaws: plate armor grown over with ice around a glowing shard. Use it to learn the recipe at the blacksmith. | 끝내 녹지 않는 서리 낀 종이. 빛나는 파편 둘레로 얼음이 자라난 판금 갑옷이 그려져 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.NightveilLeathersBlueprint.Description | A pattern sheet inked in silver, folded small enough to hide in a boot: layered leathers, crescent clasps, a stone at the collar. Use it to learn the recipe at the blacksmith. | 장화 속에 숨길 만큼 작게 접은, 은색 잉크로 그린 본. 겹친 가죽, 초승달 걸쇠, 깃의 보석이 그려져 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.EmberforgePlateBlueprint.Description | A smith's plan scorched at the edges: heavy plate with a furnace grate set in the chest. Use it to learn the recipe at the blacksmith. | 가장자리가 그을린 대장장이의 설계. 가슴에 화로 창살을 박은 무거운 판금 갑옷입니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.RiftveilMantleBlueprint.Description | A sheet torn from the Shutterback's shell. The lines on it keep shifting a little to the left. Use it to learn the recipe at the blacksmith. | 셔터 갑각의 껍데기에서 뜯어낸 종이. 그려진 선이 자꾸 조금씩 왼쪽으로 밀립니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.LastlightWarhideBlueprint.Description | A hide pattern sketched in charcoal, horns drawn huge in the margins and a cage of ribs traced around the body. Use it to learn the recipe at the blacksmith. | 숯으로 그린 가죽 재단 도안. 여백에 뿔이 크게 그려져 있고, 몸통을 감싸는 갈비뼈가 덧그려져 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.GalewardHarnessBlueprint.Description | A scout's pattern pinned down with a stone so the wind could not take it: crossed straps, a short split cape, feathered shoulder scales. Use it to learn the recipe at the blacksmith. | 바람에 날아가지 않게 돌로 눌러 둔 정찰병의 본. 엇갈린 끌, 두 갈래로 갈라진 짧은 망토, 깃털 모양 어깨 비늘이 그려져 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.KnightsSwordBlueprint.Description | A smudged sketch of a nameless knight's sword, with a horned guard and a blue gem set at its center. Use it to learn the recipe at the blacksmith. | 이름 모를 기사가 지니던 검의 번진 스케치. 뿔처럼 휜 날밑 한가운데에 푸른 보석이 박혀 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.NailBatBlueprint.Description | A page torn from a notebook: a baseball bat, nails, and a lot of tape. Use it to learn the recipe at the blacksmith. | 공책에서 찢어 낸 한 장. 야구 배트, 못, 그리고 테이프가 잔뜩. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.JunkyardRipperBlueprint.Description | Grease-stained plans for mounting a saw blade on a pipe handle. Use it to learn the recipe at the blacksmith. | 파이프 손잡이에 톱날을 다는 법이 적힌 기름 얼룩진 설계도. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.RustyGreatswordBlueprint.Description | A forger's outline of a long, notched greatsword with a hooked guard. Use it to learn the recipe at the blacksmith. | 갈고리 날밑이 달린, 이 빠진 긴 대검을 그린 대장장이의 밑그림. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.StoneSpearBlueprint.Description | A long pole, a knapped stone head, and rope wound tight to hold it. Use it to learn the recipe at the blacksmith. | 긴 장대, 깨뜨려 다듬은 돌 창끝, 그리고 그것을 단단히 감아 고정하는 밧줄. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.KarambitBlueprint.Description | A hooked blade traced on the back of a receipt, with an iron ring at the grip. Use it to learn the recipe at the blacksmith. | 영수증 뒷면에 따라 그린 갈고리 칼날. 손잡이에 쇠고리가 달려 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.ThornbloomBlueprint.Description | A sketch of a notched sword with a guard of twisted branches. A dry leaf is pressed into the fold. Use it to learn the recipe at the blacksmith. | 뒤틀린 가지가 날밑을 이룬, 이 빠진 검의 스케치. 접힌 자리에 마른 잎 하나가 눌려 있습니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.DuskroseBlueprint.Description | A sketch of a long spear with a single rosebud tied below the blade. The paper still smells of roses. Use it to learn the recipe at the blacksmith. | 창날 아래에 장미 봉오리 하나를 묶은 긴 창의 스케치. 종이에서 아직 장미 향이 납니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.StargyreBlueprint.Description | A sketch of a greatsword built around a small caged star. Star charts crowd every margin. Use it to learn the recipe at the blacksmith. | 고리 안에 갇힌 작은 별을 품은 대검의 스케치. 여백마다 별자리 그림이 빼곡합니다. 사용하면 대장장이에게서 제작법을 배웁니다.
Items.GoldPlatedRing.Name | Gold-Plated Ring | 도금 반지
Items.GoldPlatedRing.Description | The gold is wearing thin, but it still shines enough to sell. | 금박이 닳아 가지만, 팔 만큼은 아직 반짝입니다.
Items.Cufflinks.Name | Cufflinks | 커프스 단추
Items.Cufflinks.Description | A matching pair in navy enamel. Nobody dresses up anymore, but the merchant pays. | 남색 법랑을 입힌 한 쌍. 이제 차려입는 사람은 없지만 상인은 값을 쳐 줍니다.
Items.OldCoins.Name | Old Coins | 옛 동전
Items.OldCoins.Description | A handful of coins from before the fall. Collectors still ask for them. | 세상이 무너지기 전의 동전 한 줌. 아직도 찾는 수집가가 있습니다.
Items.SilverNecklace.Name | Silver Necklace | 은목걸이
Items.SilverNecklace.Description | A silver locket set with a pale moonstone. It fetches a fair price. | 창백한 월장석이 박힌 은 로켓. 꽤 괜찮은 값을 받습니다.
Items.CameoBrooch.Name | Cameo Brooch | 카메오 브로치
Items.CameoBrooch.Description | An ivory profile on coral stone, framed in gold. Someone pawned an heirloom. | 산호색 돌 위에 상아빛 옆얼굴을 새기고 금테를 둘렀습니다. 누군가 맡긴 가보입니다.
Items.SilverPocketWatch.Name | Silver Pocket Watch | 은 회중시계
Items.SilverPocketWatch.Description | Still ticking after all this time. The merchant has a soft spot for these. | 그 오랜 세월에도 아직 재깍거립니다. 상인이 유독 좋아하는 물건입니다.
Items.GoldChain.Name | Gold Chain | 금목걸이
Items.GoldChain.Description | Thick, solid links of real gold. Heavy in the hand and heavy on the scale. | 진짜 금으로 만든 굵은 사슬. 손에도 저울에도 묵직합니다.
Items.SapphireRing.Name | Sapphire Ring | 사파이어 반지
Items.SapphireRing.Description | A deep blue sapphire held by six silver claws. Worth a good haul. | 은 발톱 여섯 개가 짙푸른 사파이어를 붙들고 있습니다. 제법 큰돈이 됩니다.
Items.LuxuryWristwatch.Name | Luxury Wristwatch | 명품 손목시계
Items.LuxuryWristwatch.Description | Gold and steel around a dark green dial. It once cost more than a car. | 짙은 녹색 문자판을 금과 강철로 감쌌습니다. 한때는 차보다 비쌌습니다.
Items.GoldBars.Name | Gold Bars | 골드바
Items.GoldBars.Description | Three stamped bars from the back of the vault. Gold never goes out of style. | 금고 안쪽에 있던 각인된 금괴 세 개. 금은 유행을 타지 않습니다.
Items.EmeraldNecklace.Name | Emerald Necklace | 에메랄드 목걸이
Items.EmeraldNecklace.Description | A full row of cut emeralds ending in one great green stone. Sell it somewhere safe. | 에메랄드가 줄지어 달리고 끝에는 커다란 녹색 보석이 매달려 있습니다. 안전한 곳에서 파세요.
Items.RubyTiara.Name | Ruby Tiara | 루비 티아라
Items.RubyTiara.Description | Nine rubies under nine golden arches. It was made for a ball that never came. | 황금 아치 아홉 개 아래 루비 아홉 개. 끝내 열리지 못한 무도회를 위해 만들어졌습니다.
Items.FlawlessDiamond.Name | Flawless Diamond | 무결점 다이아몬드
Items.FlawlessDiamond.Description | Not a single flaw, even under the glass. Stones like this had names once. | 확대경으로 봐도 흠 하나 없습니다. 이런 보석에는 한때 이름이 붙었습니다.
Items.ImperialJadeSeal.Name | Imperial Jade Seal | 황제의 옥새
Items.ImperialJadeSeal.Description | A guardian beast of jade and gold. It once spoke for an emperor. | 옥과 금으로 빚은 수호 짐승. 한때 황제의 뜻을 대신했습니다.
Items.JeweledCrown.Name | Jeweled Crown | 보석 왕관
Items.JeweledCrown.Description | Gold, velvet and every jewel a king could want. The kingdom is gone, the crown still sells. | 금과 벨벳, 그리고 왕이 탐낼 모든 보석. 왕국은 사라졌어도 왕관은 팔립니다.
Items.BrassHinges.Name | Brass Hinges | 황동 경첩
Items.BrassHinges.Description | Solid brass, pulled off a door that no longer needs them. | 이제는 쓸모없어진 문에서 떼어 낸 통황동 경첩입니다.
Items.OldPadlock.Name | Old Padlock | 낡은 자물쇠
Items.OldPadlock.Description | The key still turns. Whatever it guarded is long gone. | 열쇠는 아직 돌아갑니다. 지키던 물건은 오래전에 사라졌습니다.
Items.TapeMeasure.Name | Tape Measure | 줄자
Items.TapeMeasure.Description | It still snaps back like new. Builders are rare, but they pay for good tools. | 아직도 새것처럼 착 감깁니다. 목수는 드물어졌지만 좋은 연장에는 값을 치릅니다.
Items.CopperWireCoil.Name | Copper Wire Coil | 구리선 뭉치
Items.CopperWireCoil.Description | A heavy coil of bare copper. Everyone with a generator wants some. | 묵직한 구리 알선 뭉치. 발전기가 있는 사람이라면 누구나 탐냅니다.
Items.BrassLevel.Name | Brass Level | 황동 수평계
Items.BrassLevel.Description | Dark wood and brass, with the bubble still dead center. They don't make them like this anymore. | 짙은 나무와 황동으로 만들었고 기포는 아직 한가운데에 있습니다. 이제 이런 물건은 나오지 않습니다.
Items.SocketWrenchSet.Name | Socket Wrench Set | 소켓 렌치 세트
Items.SocketWrenchSet.Description | Every socket is still in its place. A full set is worth far more than the parts. | 소켓이 하나도 빠지지 않았습니다. 온전한 세트는 낱개보다 훨씬 비쌉니다.
Items.PowerDrill.Name | Power Drill | 전동 드릴
Items.PowerDrill.Description | Three green lights on the battery. A working drill is a small miracle these days. | 배터리에 초록불 세 개가 들어옵니다. 요즘 세상에 작동하는 드릴은 작은 기적입니다.
Items.WeldingMask.Name | Welding Mask | 용접 마스크
Items.WeldingMask.Description | The paint is chipped, but the dark glass is flawless. Welders will fight over it. | 칠은 벗겨졌지만 차광 유리는 흠 하나 없습니다. 용접공들이 서로 가지려 할 물건입니다.
Items.LaserRangefinder.Name | Laser Rangefinder | 레이저 측정기
Items.LaserRangefinder.Description | Point it at a wall and it knows how far. The screen still lights up. | 벽에 대면 거리를 알려 줍니다. 화면도 아직 켜집니다.
Items.TitaniumToolbox.Name | Titanium Toolbox | 티타늄 공구함
Items.TitaniumToolbox.Description | Light, strong and locked tight. The box alone is worth more than most tools. | 가볍고 튼튼하고 단단히 잠깁니다. 상자만으로도 웬만한 공구보다 비쌉니다.
Items.SilverSolderIngots.Name | Silver Solder Ingots | 은괴 땜납
Items.SilverSolderIngots.Description | Six bars of silver solder and a full spool of wire. Too fine for ordinary pipes. | 은 땜납 막대 여섯 개와 가득 감긴 선 한 타래. 평범한 배관에 쓰기에는 아깝습니다.
Items.DiamondDrillBits.Name | Diamond Drill Bits | 다이아몬드 드릴 비트
Items.DiamondDrillBits.Description | Five bits tipped with real diamond. They cut stone, and they sell like jewels. | 진짜 다이아몬드를 박은 비트 다섯 개. 돌도 뚫고, 보석만큼 값을 받습니다.
Items.GoldenHammer.Name | Master's Golden Hammer | 장인의 황금 망치
Items.GoldenHammer.Description | Given to a master builder at the end of a long life of work. It never hit a single nail. | 평생을 일한 장인에게 바친 망치. 못 하나 박아 본 적이 없습니다.
Items.PlatinumCrucible.Name | Platinum Crucible | 백금 도가니
Items.PlatinumCrucible.Description | The gold inside never cooled, and no one can say why. Handle it by the ears. | 안에 담긴 금은 식은 적이 없고, 그 까닭은 아무도 모릅니다. 손잡이를 잡으세요.
Items.MasterVaultLock.Name | Master's Vault Lock | 명장의 금고 자물쇠
Items.MasterVaultLock.Description | The finest lock ever built, taken from a vault no one could open. It opened for you. | 역사상 가장 뛰어난 자물쇠. 아무도 열지 못한 금고에서 나왔고, 당신에게는 열렸습니다.
Items.EnamelMug.Name | Enamel Mug | 법랑 머그컵
Items.EnamelMug.Description | Chipped at the edges, with a little red flower still bright on the side. | 군데군데 칠이 떨어졌지만 옆면의 작은 빨간 꽃은 아직 선명합니다.
Items.WindupAlarmClock.Name | Wind-Up Alarm Clock | 태엽 자명종
Items.WindupAlarmClock.Description | No battery needed. Wind the key and it rings loud enough to wake the dead, so don't. | 건전지가 필요 없습니다. 태엽을 감으면 죽은 자도 깨울 만큼 크게 울리니, 감지 마세요.
Items.OldFlashlight.Name | Old Flashlight | 낡은 손전등
Items.OldFlashlight.Description | Heavy, dented and still bright. It even comes with two good batteries. | 무겁고 찌그러졌지만 아직 밝습니다. 쓸 만한 건전지도 두 개 딸려 있습니다.
Items.ThermosFlask.Name | Thermos Flask | 보온병
Items.ThermosFlask.Description | Keeps soup hot through a whole night watch. Guards pay well for one. | 밤새 보초를 서는 동안에도 수프가 식지 않습니다. 경비병들이 값을 후하게 쳐줍니다.
Items.PortableRadio.Name | Portable Radio | 휴대용 라디오
Items.PortableRadio.Description | Mostly static these days. People still buy it, just in case someone answers. | 요즘은 잡음만 나옵니다. 그래도 누군가 응답할까 싶어 사 가는 사람이 있습니다.
Items.SealedCoffeeTin.Name | Sealed Coffee Tin | 밀봉 커피통
Items.SealedCoffeeTin.Description | The seal has never been broken. Real coffee is worth more than most medicine. | 한 번도 뜯지 않았습니다. 진짜 커피는 웬만한 약보다 비쌉니다.
Items.SewingMachine.Name | Sewing Machine | 재봉틀
Items.SewingMachine.Description | Black iron with gold scrollwork, and the needle still runs true. A tailor would pay dearly. | 검은 무쇠에 금빛 덩굴무늬를 새겼고 바늘도 아직 똑바로 움직입니다. 재단사라면 큰돈을 낼 겁니다.
Items.SilverCutlerySet.Name | Silver Cutlery Set | 은식기 세트
Items.SilverCutlerySet.Description | Forks, knives and spoons in a velvet-lined case. Not one piece is missing. | 벨벳을 깐 상자에 담긴 포크와 나이프와 숟가락. 하나도 빠지지 않았습니다.
Items.PorcelainTeapot.Name | Porcelain Teapot | 도자기 찻주전자
Items.PorcelainTeapot.Description | Blue blossoms on white porcelain, without a single crack. It survived better than the city did. | 흰 도자기에 푸른 꽃을 그렸고 금 간 곳 하나 없습니다. 이 도시보다 잘 버텼습니다.
Items.InstantCamera.Name | Instant Camera | 즉석카메라
Items.InstantCamera.Description | One last picture slid out of it, a sunset over the hills. There is still film inside. | 마지막으로 나온 사진에는 언덕 너머 노을이 담겨 있습니다. 필름도 아직 남았습니다.
Items.AntiqueGramophone.Name | Antique Gramophone | 축음기
Items.AntiqueGramophone.Description | Turn the crank and the brass horn begins to sing. No one has heard music like this in years. | 손잡이를 돌리면 황동 나팔이 노래를 시작합니다. 이런 음악은 몇 년째 아무도 듣지 못했습니다.
Items.CrystalMusicBox.Name | Crystal Music Box | 크리스탈 오르골
Items.CrystalMusicBox.Description | A silver dancer turns beneath a crystal roof. The tune is slow and very sad. | 크리스탈 지붕 아래에서 은빛 무용수가 돕니다. 곡은 느리고 무척 슬픕니다.
Items.GoldenLuckyCat.Name | Golden Lucky Cat | 황금 복고양이
Items.GoldenLuckyCat.Description | It sat by the register and waved in good fortune. Today the fortune is yours. | 계산대 옆에 앉아 손짓으로 복을 부르던 고양이. 오늘 그 복은 당신 것입니다.
Items.JeweledEgg.Name | Jeweled Egg | 보석 장식 달걀
Items.JeweledEgg.Description | Green enamel under a net of gold, with a jewel at every knot. Only a few were ever made. | 초록 에나멜 위에 금 그물을 두르고 매듭마다 보석을 박았습니다. 세상에 몇 개 없는 물건입니다.
Items.GoldenGlobe.Name | Golden Globe | 황금 지구본
Items.GoldenGlobe.Description | The whole world in gold and deep blue, just as it used to be. | 금과 짙은 푸른빛으로 빚은 온 세상. 예전 모습 그대로입니다.
Items.SportsWhistle.Name | Sports Whistle | 호루라기
Items.SportsWhistle.Description | One sharp blow and everyone stops. So does everything else that can hear. | 한 번 세게 불면 모두가 멈춥니다. 소리를 듣는 다른 것들도 마찬가지입니다.
Items.OldBaseball.Name | Old Baseball | 낡은 야구공
Items.OldBaseball.Description | Scuffed and brown from a hundred games. Someone out there still wants to play. | 수많은 경기를 치르며 닳고 누렇게 변했습니다. 아직도 야구를 하고 싶은 사람은 있습니다.
Items.Stopwatch.Name | Stopwatch | 스톱워치
Items.Stopwatch.Description | The red hand still sweeps without a stutter. Scouts use them to time patrols. | 빨간 바늘이 아직도 멈칫하지 않고 돕니다. 정찰병들이 순찰 시간을 잴 때 씁니다.
Items.LeatherMitt.Name | Leather Mitt | 가죽 글러브
Items.LeatherMitt.Description | Thick leather, broken in just right. Good leather always finds a buyer. | 두툼한 가죽이 딱 알맞게 길들었습니다. 좋은 가죽은 언제나 살 사람이 있습니다.
Items.BoxingGloves.Name | Boxing Gloves | 권투 글러브
Items.BoxingGloves.Description | A matching pair, hardly used. The fighting pits pay well for these. | 거의 쓰지 않은 한 켤레. 투기장에서 값을 잘 쳐줍니다.
Items.FishingReel.Name | Fishing Reel | 고급 낚시 릴
Items.FishingReel.Description | Smooth as the day it was made, with a full spool of line. It can feed a family. | 처음 만든 날처럼 부드럽게 돌고 줄도 가득 감겨 있습니다. 한 가족을 먹여 살릴 수 있는 물건입니다.
Items.CarbonRacket.Name | Carbon Racket | 카본 라켓
Items.CarbonRacket.Description | Light as a feather and strung tight. Professionals once paid a fortune for it. | 깃털처럼 가볍고 줄도 팽팽합니다. 한때는 프로 선수들이 큰돈을 주고 샀습니다.
Items.LimitedSneakers.Name | Limited Sneakers | 한정판 운동화
Items.LimitedSneakers.Description | People camped outside overnight for a pair like this. These were never worn. | 이런 신발 한 켤레를 사려고 가게 앞에서 밤을 새우곤 했습니다. 한 번도 신지 않은 새것입니다.
Items.SilverMedal.Name | Silver Medal | 은메달
Items.SilverMedal.Description | Second place, in solid silver. The merchant does not care who came first. | 순은으로 만든 2등의 증표. 누가 1등이었는지 상인은 신경 쓰지 않습니다.
Items.TitaniumGolfClub.Name | Titanium Golf Club | 티타늄 골프채
Items.TitaniumGolfClub.Description | A titanium driver built for one perfect swing. The ball came with it. | 완벽한 한 번의 스윙을 위해 만든 티타늄 드라이버. 공도 함께 있었습니다.
Items.ChampionshipRing.Name | Championship Ring | 우승 반지
Items.ChampionshipRing.Description | A ruby on a golden star, ringed with diamonds. A whole team gave everything for it. | 황금 별 위에 루비를 얹고 다이아몬드를 둘렀습니다. 온 팀이 한 시즌을 다 바쳐 얻은 반지입니다.
Items.GoldMedal.Name | Gold Medal | 금메달
Items.GoldMedal.Description | The best in the world wore this once. The ribbon has not even faded. | 한때 세계 최고가 목에 걸었던 메달. 리본 색조차 바래지 않았습니다.
Items.GoldenTrophy.Name | Golden Trophy | 황금 우승컵
Items.GoldenTrophy.Description | Every champion drank from this cup. There will not be another final. | 모든 우승자가 이 잔으로 축배를 들었습니다. 다음 결승전은 이제 없습니다.
Items.GoldenSoccerBall.Name | Golden Soccer Ball | 황금 축구공
Items.GoldenSoccerBall.Description | Given to the greatest player alive. Twelve diamonds, and not one kick. | 당대 최고의 선수에게 준 상. 다이아몬드 열두 개가 박혔고, 한 번도 차인 적이 없습니다.
Items.ChampionBelt.Name | Champion Belt | 챔피언 벨트
Items.ChampionBelt.Description | The title was never lost, only left behind. Now you hold the belt. | 타이틀은 빼앗긴 적이 없고 그저 남겨졌을 뿐입니다. 이제 벨트는 당신 손에 있습니다.
Items.WaxCandle.Name | Wax Candles | 밀랍 초
Items.WaxCandle.Description | Half burned on their brass dish. Someone prayed here until the very end. | 황동 접시 위에서 반쯤 타다 남았습니다. 누군가 마지막까지 이곳에서 기도했습니다.
Items.WoodenRosary.Name | Wooden Rosary | 나무 묵주
Items.WoodenRosary.Description | The beads are worn smooth by many hands. It still smells faintly of incense. | 수많은 손을 거쳐 알이 매끈하게 닳았습니다. 아직도 향냄새가 희미하게 납니다.
Items.BrassBell.Name | Brass Bell | 황동 종
Items.BrassBell.Description | It once called the faithful to prayer. Ring it now and something else will come. | 한때 신자들을 기도로 불러 모았습니다. 지금 울리면 다른 것이 찾아옵니다.
Items.OrnateKey.Name | Ornate Key | 장식 열쇠
Items.OrnateKey.Description | A heavy old key set with a blue stone. Nobody remembers which door it opens. | 푸른 보석이 박힌 묵직한 옛 열쇠. 어느 문을 여는 열쇠인지 아무도 기억하지 못합니다.
Items.SilverCandlestick.Name | Silver Candlestick | 은촛대
Items.SilverCandlestick.Description | Three arms of old silver. Good light is worth a lot after dark. | 오래된 은으로 만든 세 갈래 촛대. 해가 지면 좋은 불빛은 값이 나갑니다.
Items.IncenseBurner.Name | Incense Burner | 향로
Items.IncenseBurner.Description | It swings on its chains without a sound. The smoke was said to keep evil away. | 사슬에 매달려 소리 없이 흔들립니다. 그 연기가 악을 쫓는다고 했습니다.
Items.StainedGlassShard.Name | Stained Glass Shard | 스테인드글라스 조각
Items.StainedGlassShard.Description | A broken piece of the great rose window. It still paints the floor in color. | 커다란 장미창에서 떨어져 나온 조각. 아직도 바닥을 색색으로 물들입니다.
Items.SilverChalice.Name | Silver Chalice | 은성배
Items.SilverChalice.Description | Silver outside, gold within. It was only brought out on holy days. | 겉은 은, 속은 금. 축일에만 꺼내 쓰던 잔입니다.
Items.IlluminatedManuscript.Name | Illuminated Manuscript | 채색 필사본
Items.IlluminatedManuscript.Description | Painted by hand over many years. The gold on its pages has never dulled. | 여러 해에 걸쳐 손으로 그린 책. 책장의 금빛은 한 번도 바랜 적이 없습니다.
Items.GildedIcon.Name | Gilded Icon | 금박 성화
Items.GildedIcon.Description | A folding altar covered in gold leaf. Travelers once walked for weeks to see it. | 금박을 입힌 접이식 제단화. 이것을 보려고 몇 주를 걸어온 순례자들이 있었습니다.
Items.BishopsRing.Name | Bishop's Ring | 주교의 반지
Items.BishopsRing.Description | A great amethyst in a ring of diamonds. Kings once bowed to kiss it. | 커다란 자수정을 다이아몬드가 둘러쌌습니다. 한때는 왕들도 고개를 숙여 입을 맞췄습니다.
Items.JeweledReliquary.Name | Jeweled Reliquary | 보석 성물함
Items.JeweledReliquary.Description | A golden house for something holy. It is locked, and perhaps that is for the best. | 성스러운 것을 모신 황금 집. 잠겨 있는데, 어쩌면 그편이 나을지도 모릅니다.
Items.ArchbishopsStaff.Name | Archbishop's Staff | 대주교의 지팡이
Items.ArchbishopsStaff.Description | The staff that led a whole nation in prayer. Its star still glows at dusk. | 온 나라의 기도를 이끌던 지팡이. 해 질 녘이면 별 장식이 아직도 은은하게 빛납니다.
Items.GoldenMonstrance.Name | Golden Monstrance | 황금 성광
Items.GoldenMonstrance.Description | A sun of solid gold from the high altar. Even the dead turn away from it. | 중앙 제단에 있던 순금의 태양. 죽은 자들조차 고개를 돌립니다.
Items.GoldenAngel.Name | Golden Angel | 황금 천사상
Items.GoldenAngel.Description | It watched over the cathedral for centuries. When God stayed silent, the angel stayed too. | 수백 년 동안 성당을 지켜보았습니다. 신이 침묵할 때에도 천사는 자리를 지켰습니다.
Items.TinLunchbox.Name | Tin Lunchbox | 양철 도시락
Items.TinLunchbox.Description | A shift worker's lunch pail, dented by a hundred mornings. Good tin and hinges still sell. | 백 번의 아침을 버틴 교대 노동자의 도시락. 찌그러졌어도 양철과 경첩은 팔립니다.
Items.Harmonica.Name | Harmonica | 하모니카
Items.Harmonica.Description | Played on the night shift between whistles. Every reed still sings. | 야간 근무 때 호각 소리 사이사이에 불던 것. 리드가 아직 모두 울립니다.
Items.OilLighter.Name | Oil Lighter | 기름 라이터
Items.OilLighter.Description | A brass case and a sure spark. Fire is worth paying for these days. | 황동 케이스에 불꽃이 확실히 튑니다. 요즘은 불도 돈을 주고 삽니다.
Items.SilverCardCase.Name | Silver Card Case | 은 명함 케이스
Items.SilverCardCase.Description | Gold-washed inside and still full of cards. Whoever handed them out is long gone. | 안쪽은 금을 입혔고 명함이 그대로 들어 있습니다. 이걸 건네던 사람은 오래전에 떠났습니다.
Items.SilverCanteen.Name | Silver Canteen | 은 수통
Items.SilverCanteen.Description | Leather-wrapped silver that kept water cold in the furnace heat. | 용광로 열기 속에서도 물을 차갑게 지켜 주던, 가죽을 감은 은 수통.
Items.PhotoLocket.Name | Photo Locket | 사진 로켓 목걸이
Items.PhotoLocket.Description | A family on one side, a house on a hill on the other. Someone carried them into every shift. | 한쪽엔 가족, 다른 쪽엔 언덕 위의 집. 누군가 매 근무마다 품고 다니던 것입니다.
Items.ServiceBadge.Name | Service Badge | 근속 은배지
Items.ServiceBadge.Description | A silver gear and crossed hammers, given for twenty years at the furnace. | 용광로 앞에서 보낸 이십 년에 주어진 은 톱니와 엇갈린 망치.
Items.StashTin.Name | Stash Tin | 비상금 깡통
Items.StashTin.Description | Rolled notes and coins hidden under a bunk. A lifetime of savings, never spent. | 침상 밑에 숨겨 둔 지폐 뭉치와 동전. 평생 모은 돈이 끝내 쓰이지 않았습니다.
Items.GoldFountainPen.Name | Gold Fountain Pen | 금장 만년필
Items.GoldFountainPen.Description | The foreman signed every order with it. The ink bottle is still half full. | 공장장은 모든 지시서에 이 펜으로 서명했습니다. 잉크병은 아직 반쯤 남았습니다.
Items.GoldTiePin.Name | Gold Tie Pin | 금 넥타이핀
Items.GoldTiePin.Description | A gold tie bar and a ruby pin in a velvet box. Worn only when head office came to visit. | 벨벳 상자 속의 금 넥타이 바와 루비 핀. 본사에서 손님이 올 때만 찼습니다.
Items.UnionStrongbox.Name | Union Strongbox | 노조 금고 상자
Items.UnionStrongbox.Description | The workers' fund: coins sorted by hand, notes tied in bundles. Nobody came back to claim it. | 노동자들의 기금. 손으로 나눈 동전과 묶어 둔 지폐. 찾으러 온 사람은 없었습니다.
Items.SignetRing.Name | Foreman's Signet Ring | 공장장 인장 반지
Items.SignetRing.Description | Gold and onyx, cut with the works' gear. Its seal still marks the wax beside it. | 공장의 톱니를 새긴 금과 오닉스. 옆의 밀랍에 아직 인장이 찍혀 있습니다.
Items.FounderBust.Name | Founder's Golden Bust | 창업주 황금 흉상
Items.FounderBust.Description | The man who built the steelworks, cast in gold. He still looks proud of what is left. | 제철소를 세운 사람을 금으로 떠낸 흉상. 남은 것을 보고도 여전히 자랑스러운 얼굴입니다.
Items.ForemansSafe.Name | Foreman's Hidden Safe | 공장장 비밀 금고
Items.ForemansSafe.Description | Bolted behind the office wall. Gold bars, cash and a velvet pouch, all still inside. | 사무실 벽 뒤에 숨겨 둔 금고. 금괴와 현금, 벨벳 주머니가 모두 그대로입니다.
Items.GoldenPlaque.Name | Golden Works Plaque | 공장 부조 황금 기념패
Items.GoldenPlaque.Description | The steelworks in gold relief, smoke and all. Made to last forever, and it did. | 연기까지 새긴 제철소의 황금 부조. 영원하라고 만들었고, 정말로 남았습니다.
Items.CopperFuses.Name | Copper Fuses | 구리 퓨즈
Items.CopperFuses.Description | Ceramic cartridges with copper caps. Blown or not, the copper is worth the trip. | 구리 마개를 씌운 세라믹 퓨즈. 끊어졌든 아니든 구리만으로도 챙길 값어치가 있습니다.
Items.VacuumTube.Name | Vacuum Tubes | 진공관
Items.VacuumTube.Description | Smoky glass and a silver getter. Nobody makes these anymore. | 그을린 유리와 은빛 게터. 이제는 아무도 만들지 않는 물건입니다.
Items.CeramicInsulator.Name | Ceramic Insulator String | 세라믹 애자 줄
Items.CeramicInsulator.Description | Glazed discs that once held a line above the yard. Not one is cracked. | 한때 마당 위로 전선을 붙들던 유약 바른 원반들. 금 간 것이 하나도 없습니다.
Items.SilverRelay.Name | Silver-Contact Relay | 은 접점 계전기
Items.SilverRelay.Description | A copper coil and silver contacts on a bakelite base. It still clicks. | 베이클라이트 받침에 구리 코일과 은 접점. 아직도 딸깍 소리가 납니다.
Items.AnalogVoltmeter.Name | Panel Voltmeter | 아날로그 전압계
Items.AnalogVoltmeter.Description | Pulled from the control room wall. The needle still rests where the power died. | 제어실 벽에서 뜯어 온 계기. 바늘은 전기가 끊긴 그 자리에 멈춰 있습니다.
Items.QuartzCrystals.Name | Quartz Crystal Tray | 수정 진동자 상자
Items.QuartzCrystals.Description | Raw quartz points and sealed crystal units, sorted in a wooden tray. | 나무 상자에 가지런히 나눠 담은 수정 원석과 밀봉된 수정 진동자.
Items.PlatinumCatalyst.Name | Platinum Catalyst | 백금 촉매 벌집
Items.PlatinumCatalyst.Description | A honeycomb core coated in platinum, from the gas cleaning line. Light, and very valuable. | 가스 정화 설비에서 나온 백금 입힌 벌집 심. 가볍지만 아주 비쌉니다.
Items.GoldCircuitBoard.Name | Gold Circuit Board | 금도금 회로판
Items.GoldCircuitBoard.Description | Gold fingers, gold traces, a gold-lidded chip. The control room's best board. | 금 단자, 금 배선, 금 뚜껑 칩. 제어실에서 가장 좋은 회로판입니다.
Items.AlloyTurbineBlade.Name | Alloy Turbine Blade | 합금 터빈 날개
Items.AlloyTurbineBlade.Description | A spare blade for the plant turbine, still on its holder. The alloy alone is a fortune. | 받침에 꽂힌 채 남은 발전 터빈 예비 날개. 합금만으로도 큰돈입니다.
Items.PalladiumCartridge.Name | Palladium Cartridge | 팔라듐 촉매 통
Items.PalladiumCartridge.Description | A bolted canister packed with palladium honeycomb. The cap was opened once, then never again. | 팔라듐 벌집이 꽉 찬 볼트 조임 통. 뚜껑은 한 번 열린 뒤 다시 닫히지 않았습니다.
Items.SingleCrystalBlades.Name | Single-Crystal Blade Case | 단결정 터빈 날개
Items.SingleCrystalBlades.Description | Three heat-tinted blades grown as one crystal each, packed in foam like jewels. | 하나의 결정으로 길러 낸 열빛 날개 세 장. 보석처럼 스펀지에 담겨 있습니다.
Items.RareEarthMagnets.Name | Rare-Earth Magnets | 희토류 자석 다발
Items.RareEarthMagnets.Description | Discs, blocks and rings that grab steel from across the bench. Handle them with care. | 작업대 너머의 쇠붙이까지 끌어당기는 원판·막대·고리 자석. 조심해서 다루세요.
Items.PlatinumResistor.Name | Platinum Standard Resistor | 백금 기준 저항기
Items.PlatinumResistor.Description | The plant's reference standard: a brass can and a coil of pure platinum wire. Every meter was set by it. | 발전소의 기준기. 황동 통과 순백금 선 코일. 모든 계기가 이것으로 맞춰졌습니다.
Items.SuperconductingCoil.Name | Superconducting Coil | 초전도 코일
Items.SuperconductingCoil.Description | Miles of rare wire wound on a steel bobbin. The plant's future, never switched on. | 강철 실패에 감긴 몇 킬로미터의 귀한 선. 한 번도 켜지 못한 발전소의 미래입니다.
Items.CopperNozzle.Name | Copper Tuyere | 구리 냉각 노즐
Items.CopperNozzle.Description | A water-cooled copper nozzle that blew hot air into the furnace. Heavy, and all copper. | 용광로에 뜨거운 바람을 불어 넣던 수랭식 구리 노즐. 무겁고, 전부 구리입니다.
Items.BrassThermometer.Name | Brass Thermometer | 황동 온도계
Items.BrassThermometer.Description | A long-stem dial thermometer from the casting floor. The needle still swings. | 주조장 바닥에서 쓰던 긴 대 다이얼 온도계. 바늘이 아직 움직입니다.
Items.SteelCoupons.Name | Steel Test Coupons | 검사용 강철 시편
Items.SteelCoupons.Description | Pulled, bent and broken to prove each heat. Good steel, even in pieces. | 쇳물마다 당기고 굽히고 끊어 시험한 시편. 조각이 나도 좋은 강철입니다.
Items.NickelIngots.Name | Nickel Ingots | 니켈 주괴
Items.NickelIngots.Description | Bright nickel bars stacked for the alloy shop. They never got melted down. | 합금 공장으로 보낼 반짝이는 니켈 덩이. 끝내 녹여지지 않았습니다.
Items.TungstenRods.Name | Tungsten Rod Bundle | 텅스텐 봉 묶음
Items.TungstenRods.Description | Dark rods, wire-tied, far heavier than they look. Hard to cut, easy to sell. | 철사로 묶은 검은 봉. 보기보다 훨씬 무겁습니다. 자르기는 어렵고 팔기는 쉽습니다.
Items.ChromeBearing.Name | Chrome Bearing | 크롬 도금 베어링
Items.ChromeBearing.Description | A mill roll bearing, chrome races and a full ring of balls. It still spins clean. | 압연기 롤에 들어가던 베어링. 크롬 레이스와 가득 찬 구슬. 아직도 매끄럽게 돕니다.
Items.OpticalPyrometer.Name | Optical Pyrometer | 광학 고온계
Items.OpticalPyrometer.Description | Aim it at molten steel and read the heat from afar. The lens is still clear. | 쇳물에 겨누면 멀리서도 온도를 읽습니다. 렌즈가 아직 맑습니다.
Items.MolybdenumIngot.Name | Molybdenum Slab | 몰리브덴 주괴
Items.MolybdenumIngot.Description | A strapped slab of molybdenum on its own pallet. Too precious to leave on the floor. | 전용 팔레트에 띠로 묶인 몰리브덴 덩이. 바닥에 두기엔 너무 귀합니다.
Items.VanadiumSamples.Name | Vanadium Sample Case | 바나듐 합금 시편 상자
Items.VanadiumSamples.Description | Alloy samples in a felt-lined case, each heat-tinted its own color. | 펠트를 댄 상자에 담긴 합금 시편. 열처리로 제각기 다른 빛을 띱니다.
Items.CobaltIngots.Name | Cobalt Ingots | 코발트 주괴
Items.CobaltIngots.Description | Blue-gray cobalt bars and rounds on a steel tray, kept under lock in the alloy store. | 합금 창고에 자물쇠를 채워 두던 푸른 회색 코발트 덩이와 알갱이.
Items.PlatinumThermocouple.Name | Platinum Thermocouple | 백금 열전대
Items.PlatinumThermocouple.Description | A ceramic probe with platinum leads and a spare coil of platinum wire, cased in velvet. | 백금 선이 달린 세라믹 측정봉과 예비 백금 선 한 타래. 벨벳 상자에 담겨 있습니다.
Items.GoldOre.Name | Gold-Studded Ore | 금이 박힌 광석 덩어리
Items.GoldOre.Description | A lump from the ore yard, glittering with gold. Someone saved it from the furnace. | 금이 반짝이는 원료 야적장의 광석. 누군가 용광로에 들어가기 전에 빼돌려 두었습니다.
Items.GoldenLadle.Name | Golden First-Pour Ladle | 첫 쇳물 기념 황금 국자
Items.GoldenLadle.Description | Cast to honor the works' first pour of iron. It held gold once, and still shines like it. | 공장의 첫 쇳물을 기념해 부어 만든 국자. 한때 금을 담았고, 지금도 그렇게 빛납니다.
Items.MeteoriteIron.Name | Meteorite Iron | 운석철 덩어리
Items.MeteoriteIron.Description | Iron that fell from the sky, cut and etched to show its crossed pattern. The founder's pride. | 하늘에서 떨어진 철. 잘라서 부식시켜 엇갈린 무늬를 드러냈습니다. 창업자의 자랑이었습니다.
Items.PlatinumSpinneret.Name | Platinum Bushing Block | 백금 방사 노즐 블록
Items.PlatinumSpinneret.Description | A solid platinum block with rows of tiny nozzles. Worth more than the mill around it. | 작은 노즐이 줄지어 난 통백금 블록. 둘러싼 공장보다 더 비쌉니다.
Items.CoffeeSack.Name | Coffee Bean Sack | 커피 원두 자루
Items.CoffeeSack.Description | Real coffee beans, still in the sack. Worth more than most things in the yard. | 자루에 그대로 담긴 진짜 커피 원두. 야적장의 웬만한 물건보다 비쌉니다.
Items.CannedFood.Name | Canned Food Bundle | 통조림 꾸러미
Items.CannedFood.Description | Seven tins tied with twine. The labels faded, but the seals held. | 노끈으로 묶은 통조림 일곱 개. 상표는 바랬지만 밀봉은 멀쩡합니다.
Items.BatteryPack.Name | Battery Pack | 건전지 꾸러미
Items.BatteryPack.Description | A tray of unused batteries from a crate that never got delivered. Some still hold a charge. | 끝내 배달되지 못한 상자에서 나온 새 건전지 한 판. 아직 전기가 남은 것도 있습니다.
Items.SilkBolts.Name | Silk Bolts | 비단 원단 두루마리
Items.SilkBolts.Description | Three bolts of silk in crimson, gold and teal. Light to carry, easy to sell. | 진홍·금빛·청록 비단 세 필. 가볍고 팔기 쉽습니다.
Items.SpiceCrate.Name | Spice Crate | 향신료 상자
Items.SpiceCrate.Description | Paprika, turmeric, pepper and cinnamon, sorted in a wooden crate. The smell is still strong. | 파프리카·강황·후추·계피를 나눠 담은 나무 상자. 향이 아직 진합니다.
Items.RailwayLantern.Name | Railway Lantern | 구리 철도 등
Items.RailwayLantern.Description | A copper signal lantern with a red globe. It hung at the end of every night train. | 붉은 유리를 끼운 구리 신호등. 밤기차 끝에 늘 매달려 있었습니다.
Items.PearlJewelryBox.Name | Mother-of-Pearl Box | 자개 보석함
Items.PearlJewelryBox.Description | Black lacquer inlaid with pearl flowers. Shipped from far away and never claimed. | 검은 옻칠에 자개 꽃을 박은 함. 멀리서 실려 왔지만 주인이 찾지 않았습니다.
Items.WatchRoll.Name | Smuggled Watch Roll | 밀수 손목시계 두루마리
Items.WatchRoll.Description | A leather roll hiding eight wristwatches. Customs never found it. | 손목시계 여덟 개를 숨긴 가죽 두루마리. 세관은 끝내 찾지 못했습니다.
Items.CarpetRoll.Name | Woven Carpet Roll | 융단 두루마리
Items.CarpetRoll.Description | A hand-woven carpet, rolled for shipping. Heavy, but worth the effort. | 배송하려고 말아 둔 손으로 짠 융단. 무겁지만 들고 갈 만합니다.
Items.GoldCoinSack.Name | Seized Gold Coin Sack | 압수 금화 자루
Items.GoldCoinSack.Description | Taken by customs and locked in the yard office. The coins spill out when you lift it. | 세관이 압수해 야적장 사무실에 가둬 둔 자루. 들면 금화가 쏟아집니다.
Items.JadePagoda.Name | Jade Pagoda | 비취 탑 조각상
Items.JadePagoda.Description | A tiered pagoda carved from a single block of jade, crowned with gold. | 비취 한 덩이로 깎은 층탑. 꼭대기에 금을 얹었습니다.
Items.GoldenSpike.Name | Golden Railway Spike | 철도 기념 황금 못
Items.GoldenSpike.Description | Driven to open the line, then pulled and kept in a velvet case. | 철도 개통 때 박았다가 도로 뽑아 벨벳 상자에 간직한 못.
Items.DiplomaticPouch.Name | Sealed Diplomatic Pouch | 봉인된 외교 행낭
Items.DiplomaticPouch.Description | Locked, sealed in wax and never opened. Whatever is inside, someone paid a lot to move it. | 잠기고 밀랍으로 봉인된 채 한 번도 열리지 않았습니다. 안에 뭐가 든, 누군가 큰돈을 들여 옮기려 했습니다.
Items.GoldenLocomotive.Name | Golden Locomotive Model | 황금 기관차 모형
Items.GoldenLocomotive.Description | The railway's first engine, cast in gold on its own stretch of track. | 철도의 첫 기관차를 황금으로 부어 선로 위에 올린 모형.
Items.GemstoneCase.Name | Gemstone Case | 보석 원석 상자
Items.GemstoneCase.Description | Rubies, sapphires, emeralds and diamonds, cut and set in black velvet. | 검은 벨벳에 박힌 루비·사파이어·에메랄드·다이아몬드.
Items.GoldCommutator.Name | Solid Gold Commutator | 순금 정류자
Items.GoldCommutator.Description | Twenty-four segments of solid gold from the plant's great generator. Resting on its blocks, still bright. | 발전소 큰 발전기에서 나온 순금 조각 스물네 개. 받침 위에서 아직도 빛납니다.
## Weapons
Weapons.KnightsSword.Name | Knight's Sword | 기사의 검
Weapons.KnightsSword.Description | A slender sword once carried by a nameless knight. The blue gem in its guard still holds its light. | 이름 모를 기사가 지니던 날렵한 검. 날밑의 푸른 보석은 아직 빛을 잃지 않았다.
Weapons.RustyGreatsword.Name | Rusty Greatsword | 녹슨 대검
Weapons.RustyGreatsword.Description | A long blade gone red with rust. Quick enough to swing, and its last strike shakes the ground. | 녹으로 붉게 변한 긴 칼날. 휘두르기에 충분히 빠르고, 마지막 일격은 땅을 뒤흔듭니다.
Weapons.NailBat.Name | Nail Bat | 못 박힌 배트
Weapons.JunkyardRipper.Name | Junkyard Ripper | 고철장 톱날검
Weapons.JunkyardRipper.Description | Scrap pipe with a rusted saw blade bolted to the end. Crude, heavy, and brutal. | 끝에 녹슨 톱날을 볼트로 박은 고철 파이프. 조잡하고, 무겁고, 잔인합니다.
Weapons.StoneSpear.Name | Stone Spear | 돌창
Weapons.StoneSpear.Description | A long spear with a stone head. | 돌 창끝을 단 긴 창.
Weapons.Karambit.Name | Karambit | 카람빗
Weapons.Karambit.Description | A hook blade ground out of scrap, with an iron ring for the finger. | 고철을 갈아 만든 갈고리 칼날. 손가락을 거는 쇠고리가 달려 있습니다.
Weapons.Thornbloom.Name | Thornbloom | 가시꽃 검
Weapons.Thornbloom.Description | A dead sword wrapped in thorns and roots. Something inside it is still growing. | 가시와 뿌리에 휘감긴 죽은 검. 그 안에서 무언가가 아직 자라고 있습니다.
Weapons.Duskrose.Name | Duskrose | 황혼장미 창
Weapons.Duskrose.Description | A silver spear with a violet rose that never withers. Its ribbons stir even when the air is still. | 시들지 않는 보랏빛 장미가 핀 은빛 창. 바람이 없어도 리본이 흔들립니다.
Weapons.Stargyre.Name | Stargyre | 별고리 대검
Weapons.Stargyre.Description | A greatsword with a small star caged in its guard. The rings around it never stop turning. | 날밑에 작은 별을 가둔 대검. 별을 두른 고리는 결코 멈추지 않습니다.
Weapons.BattleAxe.Name | Battle Axe | 배틀엑스
Weapons.BattleAxe.Description | A great axe of black plate and pale steel. One clean swing clears the road ahead. | 검은 강철판과 흰 칼날로 벼린 큰 도끼. 한 번 휘두르면 앞길이 열립니다.
Weapons.FrostwingRapier.Name | Frostwing Rapier | 서리날개 레이피어
Weapons.FrostwingRapier.Description | A long, slender blade with wings of frost folded around the hilt. It is always cold to the touch. | 손잡이를 서리 날개가 감싼 길고 가는 칼. 언제 쥐어도 차갑습니다.
Weapons.Cinderbrand.Name | Cinderbrand | 불타는 재
Weapons.Cinderbrand.Description | A blade of charred slag with embers still burning in its cracks. It never cooled. | 갈라진 틈마다 불씨가 남은 숯덩이 칼. 한 번도 식은 적이 없습니다.
Weapons.MasterSword.Name | Master Sword | 마스터 소드
Weapons.MasterSword.Description | Temporary test weapon. | 임시 시험용 무기.
## Armor
Armor.ScrapPlateVest.Name | Scrap Plate Vest | 고철판 조끼
Armor.ScrapPlateVest.Description | Rusted sheet metal riveted over a work vest. It rattles with every step. | 작업 조끼 위에 리벳으로 박은 녹슨 철판. 걸을 때마다 덜컹거립니다.
Armor.RiotVest.Name | Riot Vest | 진압 조끼
Armor.RiotVest.Description | A police riot vest, padded and scuffed. Someone stitched a first-aid pouch to the front. | 패드를 댄, 긁힌 경찰 진압 조끼. 누군가 앞에 구급 주머니를 꿰매 달았습니다.
Armor.ButchersApron.Name | Butcher's Apron | 도축업자의 앞치마
Armor.ButchersApron.Description | A heavy slaughterhouse apron, black with old grease. Meat hooks still hang from the belt. | 묵은 기름때로 검게 변한 무거운 도축장 앞치마. 허리띠에는 아직 고기 갈고리가 매달려 있습니다.
Armor.RimeheartMail.Name | Rimeheart Mail | 서리심장 갑옷
Armor.RimeheartMail.Description | Steel overgrown with ice that never melts. A shard of the fallen god's frost still glows at its heart. | 녹지 않는 얼음으로 뒤덮인 강철. 한가운데에는 쓰러진 신의 서리 조각이 아직 빛납니다.
Armor.NightveilLeathers.Name | Nightveil Leathers | 밤장막 가죽 갑옷
Armor.NightveilLeathers.Description | Layered dark leathers clasped with silver crescents. The moonstone at the collar glows brighter the faster you strike. | 은빛 초승달 걸쇠로 여민 겹겹의 검은 가죽. 빠르게 공격할수록 깃의 월장석이 더 밝게 빛납니다.
Armor.EmberforgePlate.Name | Emberforge Plate | 잉걸불 판금 갑옷
Armor.EmberforgePlate.Description | Blackened plate forged around a living ember. Every blow it takes stokes the fire in its seams. | 살아 있는 불씨를 품고 벼린 검게 그을린 판금. 공격을 받을 때마다 이음매의 불길이 거세집니다.
Armor.RiftveilMantle.Name | Riftveil Mantle | 균열장막 망토
Armor.RiftveilMantle.Description | Torn cloth that never quite lines up with itself. A cracked red halo drifts behind the shoulders, still turning. | 끝내 제 모양이 맞지 않는 찢어진 천. 어깨 뒤로 금 간 붉은 광륜이 떠다니며 아직도 돕니다.
Armor.LastlightWarhide.Name | Lastlight Warhide | 잔광 전투 가죽
Armor.LastlightWarhide.Description | Oxblood-dyed hide under crimson horned plates, caged in bone ribs that wrap the body. A red stone burns at its heart, brighter the closer you come to falling. | 검붉게 물들인 가죽 위에 뿔 달린 진홍색 판을 두르고, 몸을 감싸는 뼈 갈비로 묶은 갑옷. 가슴의 붉은 돌은 쓰러질 때가 가까울수록 더 밝게 타오릅니다.
Armor.GalewardHarness.Name | Galeward Harness | 바람파수 하네스
Armor.GalewardHarness.Description | A scout's harness of faded sea-green cloth and feathered steel, from a temple the storm carried away. The wind still pushes at your back whenever you throw yourself forward. | 폭풍에 쓸려 간 신전의 정찰병이 입던, 빛바랜 청록색 천과 깃털 모양 강철의 하네스. 몸을 앞으로 던질 때마다 아직도 바람이 등을 밀어 줍니다.
Armor.BodyArmor | Body Armor | 몸 방어구
## Enemies
Enemies.ToothedRevenant | Toothed Revenant | 이빨 망령
Enemies.Shutterback | The Shutterback | 셔터 갑각
Enemies.ShutterbackShort | Shutterback | 셔터 갑각
Enemies.FailedSubject | Failed Subject | 실패한 실험체
Enemies.OvertimeHusk | Overtime Husk | 야근 망자
Enemies.WardPatient | Ward Patient | 병동 환자
Enemies.StockroomBrute | Stockroom Brute | 창고 거한
Enemies.ScaldedBarista | Scalded Barista | 화상 입은 바리스타
Enemies.CinderHusk | Cinder Husk | 잿불 망자
Enemies.ScorchedStalker | Scorched Stalker | 그을린 추적자
Enemies.MoltenBrute | Molten Brute | 용암 거한
Enemies.AbyssAbomination | Abyss Abomination | 심연의 흉물
Enemies.WardenOfTheRuinedKeep | Warden of the Ruined Keep | 무너진 성채의 파수꾼
Enemies.CanyonDevourer | Canyon Devourer | 협곡 포식자
Enemies.HeartOfTheCaldera | Heart of the Caldera | 칼데라의 심장
Enemies.LordOfTheBurningLake | Lord of the Burning Lake | 불타는 호수의 군주
Enemies.ScionOfTheWound | Scion of the Wound | 상처의 후예
Enemies.SlagWalker | Slag Walker | 슬래그 배회자
Enemies.MoltenWalker | Molten Walker | 용융 배회자
Enemies.HookHauler | Hook Hauler | 갈고리 운반자
Enemies.FurnaceTender | Furnace Tender | 용광로 화부
Enemies.FurnaceWarden | Furnace Warden | 용광로 수문장
Enemies.TheForeman | The Foreman | 작업반장
Enemies.Foreman | Foreman | 작업반장
Enemies.AshenHusk | Ashen Husk | 잿빛 망자
## Traits
Traits.SurvivorsRhythm.Name | Survivor's Rhythm | 생존자의 리듬
Traits.SurvivorsRhythm.Description | Each enemy hit grants +{speedPerStack}% attack speed, up to {maxStacks} stacks. Loses 1 stack every {decayInterval}s without a hit, and all stacks when you take damage. | 적을 맞힐 때마다 공격 속도 +{speedPerStack}% (최대 {maxStacks}중첩). 맞히지 못하면 {decayInterval}초마다 1중첩씩 잃고, 피해를 받으면 모두 잃습니다.
Traits.SurvivorsRhythm.Extra | Reaching max stacks makes your next hit a guaranteed critical. | 최대 중첩에 도달하면 다음 공격이 반드시 치명타로 들어갑니다.
Traits.Tetanus.Name | Tetanus | 파상풍
Traits.Tetanus.Description | Hits infect the target for {duration}s. Each stack makes it take +{perStack}% damage, up to {maxStacks} stacks. | 공격하면 대상을 {duration}초 동안 감염시킵니다. 중첩마다 받는 피해 +{perStack}% (최대 {maxStacks}중첩).
Traits.Tetanus.Extra | Enemies that die at max stacks spread the infection to nearby enemies. | 최대 중첩에서 죽은 적은 근처 적에게 감염을 퍼뜨립니다.
Traits.SerratedEdge.Name | Serrated Edge | 톱니 칼날
Traits.SerratedEdge.Description | Hits apply {stacksPerHit} Bleed stacks for {duration}s. Each stack deals {perStack}% weapon damage per second, up to {maxStacks} stacks. | 공격하면 출혈 {stacksPerHit}중첩을 {duration}초 동안 겁니다. 중첩마다 매초 무기 피해의 {perStack}%를 줍니다 (최대 {maxStacks}중첩).
Traits.SerratedEdge.Extra | Critical hits on bleeding enemies detonate all remaining Bleed at once. | 출혈 중인 적에게 치명타를 넣으면 남은 출혈이 한 번에 터집니다.
Traits.RustQuake.Name | Rust Quake | 녹슨 진동
Traits.RustQuake.Description | The last hit of a combo sends out a shockwave dealing {damagePercent}% weapon damage within {radius} studs. | 연속 공격의 마지막 타격이 충격파를 일으켜 {radius}스터드 안에 무기 피해의 {damagePercent}%를 줍니다.
Traits.RustQuake.Extra1 | It stuns enemies for {stunDuration}s. | 적을 {stunDuration}초 동안 기절시킵니다.
Traits.RustQuake.Extra2 | It also infects them: +{infectPerStack}% damage taken per stack. | 감염도 겁니다: 중첩마다 받는 피해 +{infectPerStack}%.
Traits.ScrapPlating.Name | Scrap Plating | 고철 도금
Traits.ScrapPlating.Description | Each time you take damage, you take {perStack}% less damage, up to {maxStacks} stacks. Stacks reset {duration}s after the last hit. | 피해를 받을 때마다 받는 피해 {perStack}% 감소 (최대 {maxStacks}중첩). 마지막으로 맞고 {duration}초가 지나면 중첩이 초기화됩니다.
Traits.SecondWind.Name | Second Wind | 기사회생
Traits.SecondWind.Description | When a hit leaves you below {threshold}% health, instantly restore {healPercent}% of your max health. Cooldown {cooldown}s. | 공격을 받아 체력이 {threshold}% 아래로 떨어지면 즉시 최대 체력의 {healPercent}%를 회복합니다. 재사용 대기시간 {cooldown}초.
Traits.BloodPrice.Name | Blood Price | 피의 대가
Traits.BloodPrice.Description | Hits on Bleeding enemies deal +{bonus}% damage and heal you for {healPercent}% of the damage dealt. | 출혈 중인 적에게 주는 피해 +{bonus}%, 준 피해의 {healPercent}%만큼 체력을 회복합니다.
Traits.Shatter.Name | Shatter | 산산조각
Traits.Shatter.Description | Hits on Slowed, Freezing, Frozen, Stunned or Rooted enemies deal +{bonus}% damage. | 둔화·빙결·얼어붙음·기절·속박 상태의 적에게 주는 피해 +{bonus}%.
Traits.Shatter.Extra | Hitting a Frozen enemy shatters the ice, dealing {shatterPercent}% weapon damage to enemies within {shatterRadius} studs (once per freeze). | 얼어붙은 적을 치면 얼음이 깨지며 {shatterRadius}스터드 안의 적에게 무기 피해의 {shatterPercent}%를 줍니다 (빙결마다 한 번).
Traits.MoonlitFrenzy.Name | Moonlit Frenzy | 달빛 광란
Traits.MoonlitFrenzy.Description | +{critChance}% critical hit chance. Critical hits grant +{speedPerStack}% attack speed, up to {maxStacks} stacks. Stacks fade {duration}s after the last critical hit. | 치명타 확률 +{critChance}%. 치명타마다 공격 속도 +{speedPerStack}% (최대 {maxStacks}중첩). 마지막 치명타 뒤 {duration}초가 지나면 중첩이 사라집니다.
Traits.MoonlitFrenzy.Extra | Critical hits at max stacks heal you for {healPercent}% of your max health. | 최대 중첩에서 치명타를 넣으면 최대 체력의 {healPercent}%를 회복합니다.
Traits.Backdraft.Name | Backdraft | 역화
Traits.Backdraft.Description | Taking damage builds 1 Heat, up to {maxStacks}. Heat fades {duration}s after the last hit. The last hit of your combo vents all Heat, dealing {perStack}% weapon damage per Heat to enemies within {radius} studs. | 피해를 받으면 열기가 1 쌓입니다 (최대 {maxStacks}). 마지막으로 맞고 {duration}초가 지나면 열기가 사라집니다. 연속 공격의 마지막 타격이 열기를 모두 뿜어, {radius}스터드 안의 적에게 열기 1당 무기 피해의 {perStack}%를 줍니다.
Traits.Backdraft.Extra | Venting also makes you take {guardPercent}% less damage for {guardDuration}s. | 열기를 뿜으면 {guardDuration}초 동안 받는 피해도 {guardPercent}% 줄어듭니다.
Traits.DimensionalEcho.Name | Dimensional Echo | 차원 메아리
Traits.DimensionalEcho.Description | Every {every} attacks that land, a rift afterimage repeats the last one {delay}s later, dealing {echoPercent}% of its damage again to the same enemies. | 공격을 {every}번 적중시킬 때마다 균열 잔상이 {delay}초 뒤 마지막 공격을 되풀이해, 같은 적에게 그 피해의 {echoPercent}%를 다시 줍니다.
Traits.LastRite.Name | Last Rite | 마지막 의식
Traits.LastRite.Description | Deal +{perTenth}% damage for every 10% of health you are missing, up to +{maxBonus}%. | 잃은 체력 10%마다 주는 피해가 {perTenth}% 늘어납니다 (최대 {maxBonus}%).
Traits.LastRite.Extra | Below {healThreshold}% health, hits heal you for {healPercent}% of the damage dealt. | 체력이 {healThreshold}% 미만이면 준 피해의 {healPercent}%만큼 회복합니다.
Traits.Slipstream.Name | Slipstream | 후류
Traits.Slipstream.Description | Dashing charges your next attack within {window}s to deal +{bonus}% damage. | 대시하면 {window}초 안의 다음 공격이 {bonus}% 더 큰 피해를 줍니다.
Traits.Slipstream.Extra | A charged attack that lands restores {refund} stamina. | 충전된 공격이 맞으면 스태미나를 {refund} 돌려받습니다.
Traits.BleedingEdge.Name | Bleeding Edge | 출혈 칼날
Traits.BleedingEdge.Description | {value}% chance on hit to apply 1 Bleed stack ({perStack}% weapon damage per second for {duration}s, up to {maxStacks} stacks). | 공격 시 {value}% 확률로 출혈 1중첩 (매초 무기 피해의 {perStack}%, {duration}초, 최대 {maxStacks}중첩).
Traits.Contagion.Name | Contagion | 전염
Traits.Contagion.Description | {value}% chance on hit to apply 1 Infection stack (+{perStack}% damage taken for {duration}s, up to {maxStacks} stacks). | 공격 시 {value}% 확률로 감염 1중첩 ({duration}초 동안 받는 피해 +{perStack}%, 최대 {maxStacks}중첩).
Traits.Frostbite.Name | Frostbite | 동상
Traits.Frostbite.Description | {value}% chance on hit to apply 1 Freeze stack (-{perStack}% move and attack speed for {duration}s, up to {maxStacks} stacks). | 공격 시 {value}% 확률로 빙결 1중첩 ({duration}초 동안 이동·공격 속도 -{perStack}%, 최대 {maxStacks}중첩).
Traits.Hamstring.Name | Hamstring | 힘줄 끊기
Traits.Hamstring.Description | {value}% chance on hit to Slow the target by {amount}% for {duration}s. | 공격 시 {value}% 확률로 대상을 {duration}초 동안 {amount}% 둔화시킵니다.
Traits.Concussive.Name | Concussive | 뇌진탕
Traits.Concussive.Description | {value}% chance on hit to Stun the target for {duration}s. | 공격 시 {value}% 확률로 대상을 {duration}초 동안 기절시킵니다.
Traits.Keen.Name | Keen | 예리함
Traits.Keen.Description | +{value}% critical hit chance. | 치명타 확률 +{value}%.
Traits.Swift.Name | Swift | 신속
Traits.Swift.Description | +{value}% attack speed. | 공격 속도 +{value}%.
Traits.Leech.Name | Leech | 흡혈
Traits.Leech.Description | Heal {value}% of max health for each enemy hit. | 적을 맞힐 때마다 최대 체력의 {value}%를 회복합니다.
Traits.AttackUp.Name | Attack Up | 공격력 증가
Traits.AttackUp.Description | +{value}% damage. | 피해 +{value}%.
Traits.Vitality.Name | Vitality | 활력
Traits.Vitality.Description | +{value}% max health. | 최대 체력 +{value}%.
Traits.Plated.Name | Plated | 철갑
Traits.Plated.Description | Take {value}% less damage. | 받는 피해 {value}% 감소.
Traits.Regeneration.Name | Regeneration | 재생
Traits.Regeneration.Description | Heal {value}% of max health every {interval}s, even in combat. | {interval}초마다 최대 체력의 {value}%를 회복합니다 (전투 중에도).
Traits.Fleet.Name | Fleet | 날렵함
Traits.Fleet.Description | +{value}% move speed. | 이동 속도 +{value}%.
Traits.Retaliation.Name | Retaliation | 보복
Traits.Retaliation.Description | After taking damage, your next attack within {window}s deals +{value}% damage. | 피해를 받은 뒤 {window}초 안에 하는 다음 공격의 피해 +{value}%.
Traits.Adrenaline.Name | Adrenaline | 아드레날린
Traits.Adrenaline.Description | After taking damage, gain +{value}% attack speed for {duration}s. | 피해를 받으면 {duration}초 동안 공격 속도 +{value}%.
Traits.LastStand.Name | Last Stand | 배수진
Traits.LastStand.Description | Below {threshold}% health, take {value}% less damage. | 체력이 {threshold}% 미만이면 받는 피해 {value}% 감소.
Traits.Focus.Name | Focus | 집중
Traits.Focus.Description | Skill cooldowns are {value}% shorter. | 스킬 재사용 대기시간 {value}% 감소.
Traits.Breaker.Name | Breaker | 분쇄
Traits.Breaker.Description | +{value}% groggy power against bosses. | 보스 그로기 공격력 +{value}%.
Traits.Thorns.Name | Thorns | 가시
Traits.Thorns.Description | Return {value}% of the damage you take from an attack to the attacker. | 공격으로 받은 피해의 {value}%를 공격한 상대에게 돌려줍니다.
Traits.Scavenger.Name | Scavenger | 수색꾼
Traits.Scavenger.Description | Crates take {value}% less time to open. | 상자를 여는 시간 {value}% 감소.
## Messages
- | Your data is being saved on another server. Please rejoin in a moment. | 다른 서버에서 데이터를 저장하는 중입니다. 잠시 뒤 다시 접속해 주세요.
- | The game has been updated. Please rejoin. | 게임이 업데이트됐습니다. 다시 접속해 주세요.
- | Failed to load your data. Please rejoin in a moment. | 데이터를 불러오지 못했습니다. 잠시 뒤 다시 접속해 주세요.
- | Cannot access the data store. | 데이터 저장소에 접근할 수 없습니다.
- | Your account's data was opened on another server. Please rejoin. | 다른 서버에서 계정 데이터가 열렸습니다. 다시 접속해 주세요.
- | You can't change equipment during a raid. | 레이드 중에는 장비를 바꿀 수 없습니다.
- | You can't drop items from your bag during a raid. | 레이드 중에는 가방에서 아이템을 버릴 수 없습니다.
- | Blueprint learned: %s. Craft it at the blacksmith. | 설계도를 배웠습니다: %s. 대장장이에게서 제작하세요.
- | You cannot drop items right now. | 지금은 아이템을 버릴 수 없습니다.
- | The secure pouch is only used in raids. | 안전 주머니는 레이드에서만 씁니다.
- | Invalid slot. | 잘못된 칸입니다.
- | That slot is empty. | 그 칸은 비어 있습니다.
- | Upgrade your Secure Pouch at the vault first. | 먼저 금고에서 안전 주머니를 업그레이드하세요.
- | Your secure pouch is full. | 안전 주머니가 가득 찼습니다.
- | Your secure pouch kept %d stack%s. | 안전 주머니가 {1}묶음을 지켰습니다.
- | Your loot is secured. | 전리품을 확보했습니다.
- | Invalid amount. | 잘못된 수량입니다.
- | A weapon with relics socketed cannot be discarded. Remove the relics first. | 성유물을 끼운 무기는 버릴 수 없습니다. 먼저 성유물을 빼세요.
- | That is the same slot. | 같은 칸입니다.
- | That item cannot be equipped there. | 그 아이템은 거기에 장착할 수 없습니다.
- | That item cannot be equipped. | 그 아이템은 장착할 수 없습니다.
- | Requires level %d. | 레벨 %d이 필요합니다.
- | Invalid equipment slot. | 잘못된 장비 칸입니다.
- | Nothing is equipped there. | 거기에 장착한 것이 없습니다.
- | Your bag is full. | 가방이 가득 찼습니다.
- | Invalid weapon. | 잘못된 무기입니다.
- | That weapon does not exist. | 그 무기는 없습니다.
- | That socket does not exist. | 그 소켓은 없습니다.
- | A relic is already socketed there. | 거기에는 이미 성유물이 끼워져 있습니다.
- | That item is not a relic. | 그 아이템은 성유물이 아닙니다.
- | %s only fits %s weapons. | %s은(는) %s 무기에만 끼울 수 있습니다.
- | That socket is empty. | 그 소켓은 비어 있습니다.
- | Invalid quickslot. | 잘못된 빠른 칸입니다.
- | Only consumables can be assigned to a quickslot. | 빠른 칸에는 소모품만 넣을 수 있습니다.
- | That is the same quickslot. | 같은 빠른 칸입니다.
- | That item cannot be used. | 그 아이템은 쓸 수 없습니다.
- | You cannot use that right now. | 지금은 쓸 수 없습니다.
- | That quickslot is empty. | 그 빠른 칸은 비어 있습니다.
- | This blueprint is not ready yet. | 이 설계도는 아직 쓸 수 없습니다.
- | You already know this blueprint. | 이미 아는 설계도입니다.
- | You do not have enough materials. | 재료가 부족합니다.
- | You do not have enough Enhancement Stones. | 강화석이 부족합니다.
- | This weapon's sockets cannot be expanded any further. | 이 무기의 소켓은 더 늘릴 수 없습니다.
- | Currency data is still loading. | 화폐 정보를 아직 불러오는 중입니다.
- | Invalid price. | 잘못된 가격입니다.
- | Contract complete: %s. Claim it at the board. | 의뢰 완료: %s. 게시판에서 보상을 받으세요.
- | Invalid contract. | 잘못된 의뢰입니다.
- | Your bag is still loading. | 가방을 아직 불러오는 중입니다.
- | You need %d %s. | {2} {1}개가 필요합니다.
- | Not finished yet. | 아직 끝나지 않았습니다.
- | Contract complete! +%s | 의뢰 완료! +%s
- | Contract complete! | 의뢰 완료!
- | Contracts are still loading. | 의뢰를 아직 불러오는 중입니다.
- | Step up to the contract board. | 의뢰 게시판 앞으로 가세요.
- | Inventory data is still loading. | 인벤토리를 아직 불러오는 중입니다.
- | You are too far from the blacksmith. | 대장장이에게서 너무 멉니다.
- | You cannot afford that. | 비용이 부족합니다.
- | Enhancement succeeded! %s | 강화 성공! %s
- | Enhancement failed. The weapon was not damaged. | 강화 실패. 무기는 손상되지 않았습니다.
- | Enhancement failed. The weapon dropped to +%d. | 강화 실패. 무기가 +%d(으)로 떨어졌습니다.
- | Enhancement failed. The armor was not damaged. | 강화 실패. 방어구는 손상되지 않았습니다.
- | Enhancement failed. The armor dropped to +%d. | 강화 실패. 방어구가 +%d(으)로 떨어졌습니다.
- | %s awakened to %s! | %s이(가) %s 등급으로 각성했습니다!
- | Choose items to dismantle. | 분해할 아이템을 고르세요.
- | Nothing could be dismantled. | 분해할 수 있는 것이 없습니다.
- | Dismantled %d item%s. Got %s.%s | {1}개를 분해했습니다. 얻은 것: {3}.{4}
- | %d skipped. | {1}개는 건너뛰었습니다.
- | Level data is still loading. | 레벨 정보를 아직 불러오는 중입니다.
- | %s is now item level %d! | %s의 아이템 레벨이 %d이 되었습니다!
- | Crafted %s! | %s을(를) 제작했습니다!
- | Crafted %s with %s (%s%%)! | %s을(를) 제작했습니다! 특성: %s (%s%%)
- | Crafted | 제작 완료
- | Recipe Learned | 레시피 습득
- | Transplanted | 이식 완료
- | Moved %d trait%s to %s! | {3}에 특성 {1}개를 옮겼습니다!
- | Extracted %s into %s! | %s을(를) %s에 추출했습니다!
- | This weapon is already at the maximum enhancement level. | 이 무기는 이미 최대 강화 단계입니다.
- | This item is already at the maximum enhancement level. | 이 아이템은 이미 최대 강화 단계입니다.
- | %s weapons cannot go above +%d. Awaken it to raise the limit. | %s 무기는 +%d을 넘을 수 없습니다. 각성하면 한도가 오릅니다.
- | %s items cannot go above +%d. Awaken it to raise the limit. | %s 아이템은 +%d을 넘을 수 없습니다. 각성하면 한도가 오릅니다.
- | That item does not exist. | 그 아이템은 없습니다.
- | This item is already at the highest grade. | 이 아이템은 이미 최고 등급입니다.
- | You do not have enough materials to awaken to %s. | %s 등급으로 각성할 재료가 부족합니다.
- | Choose two different items. | 서로 다른 아이템 두 개를 고르세요.
- | Unequip the item to absorb first. | 흡수할 아이템의 장착을 먼저 해제하세요.
- | Remove the relics from the weapon to absorb first. | 흡수할 무기에서 먼저 성유물을 빼세요.
- | Absorb an item with a higher item level. | 아이템 레벨이 더 높은 아이템을 흡수하세요.
- | That recipe does not exist. | 그 제작법은 없습니다.
- | You have not learned this blueprint yet. | 아직 이 설계도를 배우지 않았습니다.
- | Finish the Blacksmith's lesson first: craft a Knight's Sword. | 대장장이 수업부터 끝내세요: 기사의 검을 제작하세요.
- | Pearls can only be used on weapons. | 진주는 무기에만 쓸 수 있습니다.
- | That pearl cannot be used. | 그 진주는 쓸 수 없습니다.
- | You do not have that pearl. | 그 진주가 없습니다.
- | Choose two different pieces of equipment. | 서로 다른 장비 두 개를 고르세요.
- | Remove the relics from the donor weapon first. | 제공할 무기에서 먼저 성유물을 빼세요.
- | Choose an ability to move. | 옮길 능력을 고르세요.
- | Invalid transplant. | 잘못된 이식입니다.
- | Armor cannot have the same ability twice. | 방어구에 같은 능력을 두 번 넣을 수 없습니다.
- | The original ability cannot be replaced. | 원본 능력은 바꿀 수 없습니다.
- | Choose a trait to move. | 옮길 특성을 고르세요.
- | Choose an ability or trait to move. | 옮길 능력이나 특성을 고르세요.
- | That trait can only replace the same trait. | 그 특성은 같은 특성만 대신할 수 있습니다.
- | A weapon cannot have the same trait twice. | 무기에 같은 특성을 두 번 넣을 수 없습니다.
- | Unknown item. | 알 수 없는 아이템입니다.
- | Unknown weapon. | 알 수 없는 무기입니다.
- | The merchant won't buy %s. | 상인은 %s을(를) 사지 않습니다.
- | Unequip it first. | 먼저 장착을 해제하세요.
- | The merchant won't touch divine relics. | 상인은 신성한 성유물에 손대지 않습니다.
- | A %s store has opened in the market district! | 상가 거리에 %s 상점이 열렸습니다!
- | The shutter is closing in %d seconds! | %d초 뒤 셔터가 닫힙니다!
- | You were pushed out as the shutter closed. | 셔터가 닫히면서 밖으로 밀려났습니다.
- | The store is empty. The shutter is closing. | 가게가 비었습니다. 셔터가 닫힙니다.
- | Shutters are rising in the market district. | 상가 거리의 셔터가 올라가고 있습니다.
- | A %s building has opened in the market district! | 상가 거리에 %s 건물이 열렸습니다!
- | The building is closing in %d seconds! | %d초 뒤 건물이 닫힙니다!
- | You were pushed out as the building closed. | 건물이 닫히면서 밖으로 밀려났습니다.
- | Nothing left to search. The building is closing. | 더 뒤질 곳이 없습니다. 건물이 닫힙니다.
- | Doors are opening in the market district. | 상가 거리의 건물 문이 열리고 있습니다.
- | A %s cathedral has opened in the market district! | 상가 거리에 %s 성당이 열렸습니다!
- | A %s building has opened in the steelworks! | 제철소에 %s 건물이 열렸습니다!
- | The steelworks buildings can now be searched. | 이제 제철소 건물을 뒤질 수 있습니다.
- | Golden Key | 황금 열쇠
- | The Golden Key is found! The door opens, and the way back seals behind you. | 황금 열쇠를 찾았습니다! 문이 열리고, 돌아가는 길은 등 뒤에서 막힙니다.
- | The elevator is open! | 엘리베이터가 열렸습니다!
- | All monsters down. Find the Golden Key to open the elevator. | 몬스터를 모두 쓰러뜨렸습니다. 황금 열쇠를 찾아 엘리베이터를 여세요.
- | Find the Golden Key on this floor to open the door! | 이 층에서 황금 열쇠를 찾아 문을 여세요!
- | Monsters awaken! Defeat them all (%d) | 몬스터가 깨어납니다! 모두 처치하세요 (%d)
- | Monsters left: %d | 남은 몬스터: %d
- | The tower falls silent again. You are back outside. | 탑이 다시 조용해집니다. 밖으로 돌아왔습니다.
- | The tower resets in %d seconds! | %d초 뒤 탑이 초기화됩니다!
- | The broken elevator groans and carries you to the next floor... | 고장 난 엘리베이터가 삐걱거리며 다음 층으로 데려갑니다...
- | The elevator shudders to a stop. You reach the rooftop. | 엘리베이터가 덜컹이며 멈춥니다. 옥상에 도착했습니다.
- | You escaped the building! | 건물에서 탈출했습니다!
- | You leave the tower behind. | 탑을 뒤로하고 떠납니다.
- | The entrance is sealed. Wait for the tower to reset. | 입구가 막혔습니다. 탑이 초기화될 때까지 기다리세요.
- | You step into the ruined building... | 무너진 건물 안으로 들어섭니다...
- | %s now has %d socket%s! | {1}의 소켓이 {2}개가 되었습니다!
- | That relic does not exist. | 그 성유물은 없습니다.
- | You forged %s! | %s을(를) 만들었습니다!
- | You are too far from the relic keeper. | 성유물 관리인에게서 너무 멉니다.
- | Relic socketed. | 성유물을 끼웠습니다.
- | Relic removed. | 성유물을 뺐습니다.
- | You can't invite yourself. | 자기 자신은 초대할 수 없습니다.
- | That player is not on this server. | 그 플레이어는 이 서버에 없습니다.
- | That player is not on your friends list. | 그 플레이어는 친구 목록에 없습니다.
- | Could not check your friends list. Try again. | 친구 목록을 확인하지 못했습니다. 다시 시도하세요.
- | That player is already in a party. | 그 플레이어는 이미 파티에 있습니다.
- | You are already in a party. | 이미 파티에 있습니다.
- | The party is full. | 파티가 가득 찼습니다.
- | Only the party leader can do that. | 파티장만 할 수 있습니다.
- | You are not in a party. | 파티에 속해 있지 않습니다.
- | That player is not in your party. | 그 플레이어는 내 파티에 없습니다.
- | You already have an invite waiting. | 이미 대기 중인 초대가 있습니다.
- | That player already has an invite waiting. | 그 플레이어에게는 이미 대기 중인 초대가 있습니다.
- | Answer your invite first. | 받은 초대에 먼저 답하세요.
- | That invite is no longer available. | 더 이상 유효하지 않은 초대입니다.
- | That invite has expired. | 초대가 만료됐습니다.
- | Wait a moment before sending another invite. | 잠시 뒤에 다시 초대하세요.
- | You are sending messages too quickly. | 메시지를 너무 빨리 보내고 있습니다.
- | You can't leave the party during combat. | 전투 중에는 파티를 나갈 수 없습니다.
- | Invite sent to %s. | %s 님에게 초대를 보냈습니다.
- | Party formed! XP +10% | 파티 결성! 경험치 +10%
- | %s declined your invite. | %s 님이 초대를 거절했습니다.
- | %s cancelled the party invite. | %s 님이 파티 초대를 취소했습니다.
- | You left the party. | 파티를 나갔습니다.
- | %s left the party. | %s 님이 파티를 나갔습니다.
- | The party was disbanded. | 파티가 해산됐습니다.
- | You are now the party leader. | 이제 당신이 파티장입니다.
- | %s is now the party leader. | 이제 %s 님이 파티장입니다.
- | %s left the server. | %s 님이 서버를 떠났습니다.
- | Your invite to %s expired. | %s 님에게 보낸 초대가 만료됐습니다.
- | Your party is back together. | 파티가 다시 모였습니다.
- | %s must be level %d to enter. | %s 님은 레벨 %d이 돼야 입장할 수 있습니다.
- | Exit %s has closed. | 출구 %s이(가) 닫혔습니다.
- | Exit %s closes in %d sec. | 출구 %s이(가) %d초 뒤 닫힙니다.
- | %s closes in %d min. You'll return to town with your loot. | %s이(가) %d분 뒤 닫힙니다. 전리품을 들고 마을로 돌아갑니다.
- | %s closes in %d sec. | %s이(가) %d초 뒤 닫힙니다.
- | Time's up. Returning to town with your loot. | 시간이 다 됐습니다. 전리품을 챙겨 마을로 돌아갑니다.
- | No revives left. | 남은 부활이 없습니다.
- | Revive is unavailable. | 지금은 부활할 수 없습니다.
- | Nothing to sell. | 팔 것이 없습니다.
- | Step into the merchant's zone to sell. | 팔려면 상인 구역으로 들어가세요.
- | Your bag changed. Check the list again. | 가방이 바뀌었습니다. 목록을 다시 확인하세요.
- | That item can't be sold. | 그 아이템은 팔 수 없습니다.
- | Sold %d item%s for %s$. | {1}개를 {3}$에 팔았습니다.
- | The shop is still loading. | 상점을 아직 불러오는 중입니다.
- | The merchant just restocked. Take another look. | 상인이 방금 물건을 채웠습니다. 다시 살펴보세요.
- | That item is not for sale. | 그 아이템은 팔지 않습니다.
- | Sold out. Wait for the next restock. | 품절입니다. 다음 재입고를 기다리세요.
- | Step into the merchant's zone to buy. | 사려면 상인 구역으로 들어가세요.
- | Bought %s. Your bag is full. | %s을(를) 샀습니다. 가방이 가득 찼습니다.
- | Bought %s. | %s을(를) 샀습니다.
- | That item is missing. | 그 아이템이 없습니다.
- | Your storage is full. | 보관함이 가득 찼습니다.
- | Nothing to store. | 보관할 것이 없습니다.
- | Stored what fit. Your storage is full. | 들어가는 만큼 보관했습니다. 보관함이 가득 찼습니다.
- | Your storage is still loading. | 보관함을 아직 불러오는 중입니다.
- | Step into the vault to use your storage. | 보관함을 쓰려면 금고 안으로 들어가세요.
- | Invalid upgrade. | 잘못된 업그레이드입니다.
- | Your upgrades are still loading. | 업그레이드 정보를 아직 불러오는 중입니다.
- | Already at the highest level. | 이미 최고 단계입니다.
- | %s upgraded to level %d! | %s이(가) %d단계로 올랐습니다!
- | Step into the upgrade area. | 업그레이드 구역으로 들어가세요.
- | A %s cache is glowing in the steelworks! | 제철소에서 %s 보급 상자가 빛나고 있습니다!
- | The %s cache fades in %d seconds! | %s 보급 상자가 %d초 뒤 사라집니다!
- | Caches are glowing across the steelworks. | 제철소 곳곳에서 보급 상자가 빛나고 있습니다.
## Loot Container
- | Take All | 모두 가져오기
- | Click to take | 클릭해서 가져오기
- | Click an item to take it | 아이템을 클릭하면 가져옵니다
- | Click an item to move it | 아이템을 클릭하면 옮깁니다
- | Container | 보관함
- | Apparel Wall | 의류 진열벽
- | Backpack Wall | 배낭 진열벽
- | Ball Cage | 공 보관 철망
- | Ball Cart | 공 카트
- | Bat Barrel | 배트 통
- | Bookshelf | 책장
- | Boot Bench | 부츠 벤치
- | Bulk Bins | 대용량 통
- | Cage Shelf | 철망 선반
- | Camp | 야영지
- | Cash Island | 계산대
- | Chair Bin | 의자 통
- | Club Barrel | 골프채 통
- | Cooler | 아이스박스
- | Counter | 카운터
- | Counter Rack | 카운터 진열대
- | Crate Stand | 상자 진열대
- | Cubby Wall | 칸막이 진열벽
- | Cutting Table | 재단 테이블
- | Desk | 책상
- | Drawer | 서랍
- | Drill Press | 드릴 프레스
- | Drink Cooler | 음료 냉장고
- | Dumbbell Rack | 덤벨 거치대
- | File Cabinet | 서류함
- | Float Bin | 튜브 통
- | Freezer | 냉동고
- | Fridge | 냉장고
- | Garment Rack | 옷걸이
- | Glove Wall | 장갑 진열벽
- | Gondola | 진열대
- | Grinder | 그라인더
- | Gym Ball Bin | 짐볼 통
- | Heat Press | 열 프레스기
- | Helmet Table | 헬멧 테이블
- | Jacket Rack | 재킷 걸이
- | Jersey Rack | 유니폼 걸이
- | Lantern Table | 랜턴 테이블
- | Laundry | 세탁물
- | Lockers | 사물함
- | Longboard Bin | 롱보드 통
- | Lookout | 망루
- | Pillow Bin | 베개 통
- | Rack | 선반
- | Racket Wall | 라켓 진열벽
- | Roll Cage | 롤 카트
- | Rug Bin | 러그 통
- | Sale Bin | 할인 통
- | Sandbag Nest | 모래주머니 진지
- | Scooter Rack | 킥보드 거치대
- | Shoe Wall | 신발 진열벽
- | Skate Wall | 스케이트 진열벽
- | Ski Wall | 스키 진열벽
- | Sleeping Bag Wall | 침낭 진열벽
- | Snowboard Wall | 스노보드 진열벽
- | Sort Table | 분류 테이블
- | Tool Barrel | 공구 통
- | Torso Bin | 마네킹 통
- | Tote Shelf | 가방 선반
- | Umbrella Bin | 우산 통
- | Upright Cooler | 업소용 냉장고
- | Wall Shelf | 벽 선반
- | Wax Bench | 왁스 작업대
- | Wetsuit Rack | 잠수복 걸이
- | Wheel Wall | 바퀴 진열벽
- | Wire Rack | 철제 선반
- | Workbench | 작업대
- | Yoga Bin | 요가 매트 통
- | Jewel Case | 보석 진열장
- | Teller Station | 창구 단말
- | Safe | 금고
- | Safe Cabinet | 대형 금고
- | Pawn Shelf | 전당물 선반
- | Cash Trolley | 현금 카트
- | Guitar Wall | 기타 진열벽
- | Elec Shelf | 전자제품 진열대
- | Tool Table | 공구 탁자
- | Storage Rack | 보관 랙
- | Bedroll | 침구
- | Appraisal Desk | 감정 책상
- | Smelt Bench | 용해 작업대
- | Watch Cabinet | 시계 진열장
- | Deposit Wall | 대여금고
- | Viewing Table | 열람 탁자
- | Gold Crate | 금괴 상자
- | Money Bags | 돈자루
- | Guard Desk | 경비 책상
- | Cage | 철망 보관함
- | Armored Van | 현금 수송차
- | Tool Chest | 공구 카트
- | Generator | 발전기
- | Archive Shelf | 기록 선반
- | Records Desk | 기록 책상
- | Box Pile | 상자 더미
- | Security Console | 관제 책상
- | Server Rack | 서버 랙
- | Evidence Shelf | 보관물 선반
- | Radio Table | 무전기 탁자
- | Kitchen Counter | 주방 조리대
- | Vending | 자판기
- | Dining Table | 식탁
- | Jeweler Bench | 보석 작업대
- | Drawer Cabinet | 서랍장
- | Work Table | 작업 탁자
- | Pallet Rack | 팔레트 랙
- | Safe Row | 금고 줄
- | Bike Rack | 자전거 거치대
- | Window Display | 창가 진열대
- | Lathe | 선반 기계
- | Mill | 밀링 머신
- | Parts Shelf | 부품 선반
- | Freight Container | 화물 컨테이너
- | Relay Cabinet | 신호 제어함
- | Gang Box | 현장 공구함
- | Rail Trolley | 선로 수레
- | Baggage Cart | 수하물 수레
- | Tarp Cargo | 방수포 화물
- | Spare Rack | 예비 부품 선반
- | Jerry Rack | 연료통 선반
- | Freight Desk | 화물 접수대
- | Yard Lockers | 작업자 사물함
- | Ore Skip | 광석 운반통
- | Parts Crate | 부품 상자
- | Drum Pallet | 드럼통 팔레트
- | Coal Cart | 석탄 수레
- | Sample Bench | 시료 검사대
- | Oven Tool Rack | 화로 공구 걸이
- | Tar Station | 타르 작업대
- | Gas Cage | 가스통 보관함
- | Sack Pallet | 자루 팔레트
- | Control Desk | 제어 콘솔
- | Wheelbarrow | 손수레
- | Roller Rack | 롤러 선반
- | Brick Pallet | 벽돌 팔레트
- | Rescue Locker | 구조 장비함
- | Cable Reel | 전선 드럼
- | Fuel Trailer | 연료 트레일러
- | Slag Pot | 슬래그 통
- | Clay Cart | 점토 수레
- | Probe Cart | 온도 측정 카트
- | Crew Table | 휴게 탁자
- | Pig Pallet | 선철 팔레트
- | Tuyere Rack | 송풍구 선반
- | Valve Bench | 밸브 작업대
- | Hose Cart | 호스 카트
- | Filter Rack | 필터 선반
- | Chem Tote | 약품 탱크
- | Dust Bin | 분진 수거통
- | Air Set Rack | 공기호흡기 선반
- | Gauge Panel | 계기판
- | Pipe Rack | 파이프 선반
- | Pump Skid | 펌프 장치
- | Forklift | 지게차
- | Lashing Rack | 고박 장비 걸이
- | Twistlock Bin | 컨테이너 고정쇠 통
- | Customs Table | 세관 검사대
- | Seized Cage | 압수품 철창
- | Reefer Unit | 냉동 컨테이너 장치
- | Bike Crate | 오토바이 상자
- | Tire Cage | 타이어 철창
- | Cargo Net | 그물 화물
- | Import Pallet | 수입품 팔레트
- | Barrel Cradle | 술통 받침대
- | Gate Booth | 정문 초소
- | Pallet Jack | 핸드 파렛트 트럭
- | Radio Post | 무전 초소
- | Furniture Load | 이삿짐
- | Stock Rack | 재고 선반
- | Band Saw | 띠톱
- | Welding Cart | 용접 카트
- | Peg Wall | 걸이 진열벽
- | Spinner | 회전 진열대
- | Season Island | 계절 상품 단
- | Mop Barrel | 대걸레 통
- | Rail Table | 난간 평대
- | Bat Wall | 배트 진열벽
- | Mitt Wall | 글러브 진열벽
- | Ball Bin | 공 바구니
- | Ball Bucket | 공 양동이
- | Rod Rack | 낚싯대 거치대
- | Tackle Wall | 낚시 용품 진열벽
- | Cooler Stack | 아이스박스 더미
- | Net Barrel | 뜰채 통
- | Pitching Machine | 피칭 머신
- | Ring Tower | 튜브 기둥
- | Noodle Bin | 수영 누들 통
- | Swim Rack | 수영복 걸이
- | Kick Shelf | 킥판 선반
- | Vest Rack | 구명조끼 걸이
- | Base Display | 야구 진열단
- | Shelving | 철제 선반
- | Carton Stack | 상자 더미
- | Wrap Stack | 랩 감은 더미
- | Net Rolls | 그물 뭉치
- | Ball Sack | 공 자루
- | Sewing Table | 재봉 테이블
- | Trophy Case | 트로피 진열장
- | Medal Wall | 메달 진열벽
- | Mat Stack | 매트 더미
- | Hurdle Stack | 허들 더미
- | Dorm | 숙소 침상
- | TVStack | TV 더미
- | Drum | 드럼통
- | Tire Stack | 타이어 더미
- | Crate | 나무 상자
- | Rx Counter | 조제 카운터
- | Drawer Wall | 약품 서랍장
- | Rx Bench | 조제 작업대
- | Altar | 제단
- | Side Altar | 경당 제단
- | Tabernacle | 감실
- | Candle Rack | 촛대 걸이
- | Offering Box | 헌금함
- | Confessional | 고해실
- | Vestment Wardrobe | 제의 옷장
- | Vestment Chest | 제의 서랍장
- | Choir Stall | 성가대석
- | Aid Table | 구호 탁자
- | Memorial Table | 추모 탁자
- | Relief Stack | 구호품 더미
- | Pew Pile | 장의자 더미
## UI.StatTree
- | Stats | 스탯
- | Attributes | 능력치
- | Level %d | 레벨 %d
- | Points | 포인트
- | Reset | 초기화
- | Confirm Reset? | 초기화할까요?
- | %d pts | %d포인트
- | Lv | 레벨
- | %s  ·  Node %d | %s  ·  %d번 노드
- | Now | 현재
- | Per point | 포인트당
- | Per rank | 단계당
- | Next rank | 다음 단계
- | Not enough points | 포인트 부족
- | Tap again to add a rank | 한 번 더 누르면 1단계 투자
- | Not enough points (need %d). | 포인트가 부족합니다 (%d 필요).
- | Full Bonus  ·  Active | 완성 보너스  ·  적용 중
- | Full Bonus  ·  at %d / %d | 완성 보너스  ·  %d / %d 달성 시
- | Requires %d points in %s  (%d / %d) | %d포인트를 %s에 투자하면 열림  (%d / %d)
- | This node is full | 가득 찬 노드
- | No points left | 남은 포인트 없음
- | Tap again to add 1 point | 한 번 더 누르면 1포인트 투자
- | Click +1  ·  Shift+Click +5  ·  Ctrl+Click Max | 클릭 +1  ·  Shift+클릭 +5  ·  Ctrl+클릭 최대
- | Total Bonuses | 보너스 합계
- | No points spent yet | 아직 투자한 포인트가 없습니다
- | Stats are not available. | 스탯을 불러올 수 없습니다.
- | Put %d points into the previous node first. | 앞 노드에 먼저 %d포인트를 투자하세요.
- | This node is full. | 이미 가득 찬 노드입니다.
- | No points left. | 남은 포인트가 없습니다.
- | Your data is still loading. | 데이터를 불러오는 중입니다.
- | Your level is still loading. | 레벨을 불러오는 중입니다.
- | Nothing to reset. | 초기화할 포인트가 없습니다.
- | All points returned. | 모든 포인트를 돌려받았습니다.
- | Strength | 힘
- | Agility | 민첩
- | Mind | 정신
- | Brute Force | 완력
- | Bone Breaker | 뼈 부수기
- | Executioner | 처형자
- | Deep Lungs | 깊은 호흡
- | Second Wind | 두 번째 숨
- | Fleetfoot | 날랜 발
- | Iron Mind | 강철 정신
- | Keen Eye | 날카로운 눈
- | Thick Hide | 두꺼운 가죽
- | Mending | 회복
- | Last Breath | 마지막 숨결
- | Damage +%d%% | 피해 +%d%%
- | Combo finisher damage +%d%% | 콤보 마무리 피해 +%d%%
- | Critical chance +%d%% | 치명타 확률 +%d%%
- | Stagger power +%d%% | 그로기 위력 +%d%%
- | Max health +%d | 최대 체력 +%d
- | Max health +%d%% | 최대 체력 +%d%%
- | Health regen +%d%% | 체력 회복 +%d%%
- | Below 30%% health: damage taken -%d%% | 체력 30%% 미만일 때 받는 피해 -%d%%
- | Max stamina +%d | 최대 스태미나 +%d
- | Stamina regen +%d%% | 스태미나 회복 +%d%%
- | Move speed +%d%% | 이동 속도 +%d%%
- | Dash stamina cost -%d%% | 대시 스태미나 소모 -%d%%
- | Max sanity +%d | 최대 정신력 +%d
- | Skill cooldown -%d%% | 스킬 재사용 대기시간 -%d%%
- | Search time -%d%% | 수색 시간 -%d%%
- | %s  ·  Key Node | %s  ·  핵심 노드
- | Fill one to unlock: | 하나를 다 채우면 열림:
- | Fill to unlock: | 다 채우면 열림:
- | %s  (%d / %d) | %s  (%d / %d)
- | Fill a connected node first. | 이어진 노드를 먼저 다 채우세요.
- | Finishing Blow | 마무리 일격
- | Weak Spot | 급소 노리기
- | Conditioning | 근력 단련
- | Heavy Hand | 무거운 손
- | Slayer | 학살자
- | Exploit | 틈 파고들기
- | Crusher | 파쇄자
- | Critical damage +%d%% | 치명타 피해 +%d%%
- | Damage to enemies below 25%% health +%d%% | 체력 25%% 이하인 적에게 피해 +%d%%
- | Damage to staggered enemies +%d%% | 그로기 상태인 적에게 피해 +%d%%
- | On kill: damage +%d%% for 5s | 처치하면 5초 동안 피해 +%d%%
- | First hit on a staggered enemy is always critical | 그로기 상태인 적에게 넣는 첫 타격은 반드시 치명타
- | Center | 가운데로
- | Brute Force I | 완력 Ⅰ
- | Brute Force II | 완력 Ⅱ
- | Brute Force III | 완력 Ⅲ
- | Finishing Blow I | 마무리 일격 Ⅰ
- | Finishing Blow II | 마무리 일격 Ⅱ
- | Finishing Blow III | 마무리 일격 Ⅲ
- | Weak Spot I | 급소 노리기 Ⅰ
- | Weak Spot II | 급소 노리기 Ⅱ
- | Weak Spot III | 급소 노리기 Ⅲ
- | Conditioning I | 근력 단련 Ⅰ
- | Conditioning II | 근력 단련 Ⅱ
- | Conditioning III | 근력 단련 Ⅲ
- | Heavy Hand I | 무거운 손 Ⅰ
- | Heavy Hand II | 무거운 손 Ⅱ
- | Heavy Hand III | 무거운 손 Ⅲ
- | Bone Breaker I | 뼈 부수기 Ⅰ
- | Bone Breaker II | 뼈 부수기 Ⅱ
- | Bone Breaker III | 뼈 부수기 Ⅲ
- | Exploit I | 틈 파고들기 Ⅰ
- | Exploit II | 틈 파고들기 Ⅱ
- | Exploit III | 틈 파고들기 Ⅲ
- | Iron Grip | 강철 손아귀
- | Full Weight | 체중 싣기
- | Nimble I | 날렵함 Ⅰ
- | Nimble II | 날렵함 Ⅱ
- | Nimble III | 날렵함 Ⅲ
- | Deep Lungs I | 깊은 호흡 Ⅰ
- | Deep Lungs II | 깊은 호흡 Ⅱ
- | Deep Lungs III | 깊은 호흡 Ⅲ
- | Catch Breath I | 숨 고르기 Ⅰ
- | Catch Breath II | 숨 고르기 Ⅱ
- | Catch Breath III | 숨 고르기 Ⅲ
- | Light Feet I | 가벼운 발 Ⅰ
- | Light Feet II | 가벼운 발 Ⅱ
- | Light Feet III | 가벼운 발 Ⅲ
- | Quick Hands I | 날랜 손 Ⅰ
- | Quick Hands II | 날랜 손 Ⅱ
- | Quick Hands III | 날랜 손 Ⅲ
- | Sprint I | 질주 Ⅰ
- | Sprint II | 질주 Ⅱ
- | Sprint III | 질주 Ⅲ
- | Soft Step I | 은밀한 걸음 Ⅰ
- | Soft Step II | 은밀한 걸음 Ⅱ
- | Soft Step III | 은밀한 걸음 Ⅲ
- | Afterimage | 잔상
- | Tailwind | 바람걸음
- | Steady Breath | 호흡 조절
- | Footwork | 몸놀림
- | Insight I | 깨달음 Ⅰ
- | Insight II | 깨달음 Ⅱ
- | Insight III | 깨달음 Ⅲ
- | Focus I | 집중 Ⅰ
- | Focus II | 집중 Ⅱ
- | Focus III | 집중 Ⅲ
- | Honed Technique I | 날 선 기술 Ⅰ
- | Honed Technique II | 날 선 기술 Ⅱ
- | Honed Technique III | 날 선 기술 Ⅲ
- | Iron Mind I | 강철 정신 Ⅰ
- | Iron Mind II | 강철 정신 Ⅱ
- | Iron Mind III | 강철 정신 Ⅲ
- | Firm Will I | 굳은 의지 Ⅰ
- | Firm Will II | 굳은 의지 Ⅱ
- | Firm Will III | 굳은 의지 Ⅲ
- | Keen Eye I | 날카로운 눈 Ⅰ
- | Keen Eye II | 날카로운 눈 Ⅱ
- | Keen Eye III | 날카로운 눈 Ⅲ
- | Quick Count I | 셈 빠른 손 Ⅰ
- | Quick Count II | 셈 빠른 손 Ⅱ
- | Quick Count III | 셈 빠른 손 Ⅲ
- | Immersion | 몰입
- | Unshaken | 흔들림 없음
- | Treasure Hunter | 보물 사냥꾼
- | Meditation | 명상
- | Composure | 침착함
- | Toughness I | 강인함 Ⅰ
- | Toughness II | 강인함 Ⅱ
- | Toughness III | 강인함 Ⅲ
- | Thick Hide I | 두꺼운 가죽 Ⅰ
- | Thick Hide II | 두꺼운 가죽 Ⅱ
- | Thick Hide III | 두꺼운 가죽 Ⅲ
- | Brace I | 버팀 Ⅰ
- | Brace II | 버팀 Ⅱ
- | Brace III | 버팀 Ⅲ
- | Recovery I | 회복력 Ⅰ
- | Recovery II | 회복력 Ⅱ
- | Recovery III | 회복력 Ⅲ
- | First Aid I | 응급 처치 Ⅰ
- | First Aid II | 응급 처치 Ⅱ
- | First Aid III | 응급 처치 Ⅲ
- | Breather I | 숨 돌리기 Ⅰ
- | Breather II | 숨 돌리기 Ⅱ
- | Breather III | 숨 돌리기 Ⅲ
- | Cornered I | 궁지의 힘 Ⅰ
- | Cornered II | 궁지의 힘 Ⅱ
- | Cornered III | 궁지의 힘 Ⅲ
- | Tenacious Life | 끈질긴 생명
- | Undying | 불굴
- | Hardening | 단련
- | Staying Power | 버티는 힘
- | Damage taken -%d%% | 받는 피해 -%d%%
- | Healing item recovery +%d%% | 치료 아이템 회복량 +%d%%
- | Health regenerates in combat at %d%% speed | 전투 중에도 자연 회복 (%d%% 속도)
- | On kill: restore %d%% of max health | 처치하면 최대 체력의 %d%% 회복
- | At 50%% health or less: damage +%d%% | 체력이 50%% 이하면 주는 피해 +%d%%
- | Lethal damage leaves you at 1 health (180s cooldown) | 죽을 피해를 받으면 체력 1로 버틴다 (재사용 대기 180초)
- | Experience gained +%d%% | 경험치 획득 +%d%%
- | Gold gained +%d%% | 골드 획득 +%d%%
- | Skill damage +%d%% | 스킬 피해 +%d%%
- | Relic sanity cost -%d%% | 성유물 정신력 소모 -%d%%
- | After using a skill: basic attack damage +%d%% for 3s | 스킬을 쓴 뒤 3초 동안 기본 공격 피해 +%d%%
- | Sanity at 50%% or more: damage +%d%% | 정신력이 50%% 이상이면 주는 피해 +%d%%
- | Opening a container: %d%% chance of 1 extra item | 보관함을 열 때 %d%% 확률로 아이템 1개 더
- | Attack speed +%d%% | 공격 속도 +%d%%
- | After a dash: damage taken -%d%% for 1s | 대시 뒤 1초 동안 받는 피해 -%d%%
- | When stamina runs out, restore %d%% (60s cooldown) | 스태미나가 바닥나면 %d%% 회복 (재사용 대기 60초)
- | Enemy detection range -%d%% | 적이 알아채는 거리 -%d%%
- | Out of combat: move speed +%d%% | 전투 중이 아닐 때 이동 속도 +%d%%
- | Drag to move  ·  Scroll to zoom | 끌어서 이동  ·  휠로 확대·축소
- | Drag to move  ·  Pinch to zoom | 끌어서 이동  ·  두 손가락으로 확대·축소
## UI.Haggle
- | Deal! | 좋아. 거래!
- | Raise the price a little. | 가격을 조금 더 올려줘.
- | I can't sell at this price. | 이 가격엔 팔 수 없어.
- | Answer the merchant first. | 먼저 상인에게 대답하세요.
- | Appraise | 감정 받기
- | Sell at Base Price | 원가에 팔기
- | Click again to sell at base price. | 한 번 더 누르면 원가에 팔립니다.
- | Click twice to sell at base price. | 두 번 누르면 원가에 팔립니다.
- | Sell at base price, or get an appraisal. | 원가에 팔거나 감정을 받으세요.
- | The list is locked. Click Sell twice to sell. | 판매 목록이 잠겼습니다. 판매를 두 번 누르세요.
- | The list is locked until you sell it. | 팔 때까지 판매 목록을 바꿀 수 없습니다.
- | The merchant is looking it over... | 상인이 물건을 살펴보는 중...
- | The merchant can't appraise this right now. | 지금은 감정을 받을 수 없습니다.
- | The appraised items are gone. | 감정받은 물건이 없습니다.
- | Add a valuable to get an appraisal. | 감정을 받으려면 귀중품을 담으세요.
- | Get an appraisal first. | 먼저 감정을 받으세요.
- | Your list is appraised. Sell it at the appraised price. | 감정받은 목록입니다. 감정 가격으로 파세요.
- | Locked for the appraisal | 감정 중이라 바꿀 수 없음
- | How did you get your hands on this? I'll pay %d%% more! | 이 비싼 귀중품을 어떻게 구한 거지? %d%% 더 쳐 주지!
- | Haven't seen one of these in ages. %d%% extra, and don't take it anywhere else. | 이런 물건은 오랜만이군. %d%% 올려 줄 테니 다른 데 가져가지 마.
- | Collecting things for a hobby? That's a lot of valuables. %d%% extra, come back often. | 물건 모으는 데 취미가 있나? 귀중품이 아주 많군. %d%% 올려 줄게, 자주 보자고.
- | Bringing it all at once saves me the trouble. I'll add %d%%. | 한꺼번에 가져오니 일이 편하군. %d%% 더 얹어 주지.
- | I was just looking for one of these. %d%% extra, sell it to me. | 마침 딱 이게 필요했어. %d%% 올려 줄게, 나한테 팔아.
- | Common stuff, but it's what I was after. %d%% extra. | 흔한 물건이지만 마침 찾던 거야. %d%% 올려 주지.
- | Good condition. I'll pay %d%% more. | 상태가 괜찮군. %d%% 더 쳐 줄게.
- | I'm in a good mood today. %d%% extra. | 오늘은 기분이 좋아서 말이야. %d%% 올려 주지.
- | Common valuables. Easy to come by, so I'll pay the usual price. | 흔한 귀중품이군. 쉽게 구할 수 있으니 정가에 가져갈게.
- | Not bad. I'll pay the usual price. | 나쁘지 않아. 딱 정가에 사지.
- | Fine piece, but it looks worn. I'll take it at -%d%%. | 좋은 물건이긴 한데 상태가 안 좋아 보이네. -%d%%에 살게.
- | Too many valuables! I'm short on coin to buy them all. -%d%%. | 귀중품이 너무 많아! 다 사들일 돈이 모자라서 말이야. -%d%%에 사지.
- | I already have plenty of these. -%d%% or no deal. | 이 물건들은 이미 잔뜩 가지고 있어. -%d%% 아니면 안 사.
- | Buying one piece at a time costs me too. How about -%d%%? | 물건을 한 개씩 사들이면 나도 손해를 감수해야 돼서. -%d%%는 어때?
- | My storeroom is full of these. I'll take them at -%d%%. | 이런 건 창고에 넘쳐. -%d%%면 받아 주지.
- | These don't sell well lately. -%d%%. | 요즘 이런 물건은 잘 안 팔려. -%d%%에 가져갈게.
- | Deal. | 거래 성립이군.
- | Hmm... fine, %s%%. Not a coin more. | 흠… 좋아, %s%%. 이 이상은 안 돼.
- | Getting greedy, are we? Then %s%%. | 욕심이 과하군. 그럼 %s%%야.
- | Ha, you've got nerve. Fine, %s%% it is! | 허, 배짱 좋군. 좋아, %s%%로 하지!
- | If that's your attitude... %s%%, take it or leave it. | 그렇게 나오면 곤란하지. %s%%, 싫으면 말고.
- | Good doing business. Bring more and I'll name a new price. | 좋은 거래였어. 또 가져오면 다시 값을 쳐 주지.
## UI.Missing
- | Unique Ability | 고유 능력
- | Defeated | 처치
- | Unclaimed | 받지 않은 보상
- | Click a dark slot to claim | 어두운 칸을 누르면 보상을 받습니다
- | Click an entry to see it | 항목을 누르면 자세히 볼 수 있습니다
- | +%d more archive entries | 도감 기록 %d개 추가
- | ABSORBED | 흡수 완료
- | %s  (was %s) | %s  (이전: %s)
- | Drop on the slot to socket relics into it. | 칸에 놓으면 성유물을 끼울 수 있습니다.
- | Unsecured | 미확보
- | "Fresh stock. Well, fresh enough." | "신선한 물건이야. 뭐, 이 정도면 신선하지."
- | "No refunds. Don't ask." | "환불은 없어. 묻지도 마."
- | "Stock changes every hour. Don't wait too long." | "물건은 한 시간마다 바뀌어. 너무 오래 고민하지 마."
- | "Scrap's scrap, friend. Price is fair." | "고철은 고철이지, 친구. 값은 제대로 쳐 줄게."
- | "Everything has a price down here." | "이 아래에선 모든 것에 값이 있지."
- | "Bring me something worth the trip." | "찾아온 보람이 있는 물건으로 가져와."
- | Add to sell list | 판매 목록에 담기
- | Change amount | 수량 바꾸기
- | Click to change amount, drag out to remove | 클릭: 수량 바꾸기, 밖으로 끌면 빼기
- | In bag: %d | 가방에 %d개
- | %d stacks · %d items | %d칸 · %d개
- | Nothing in the sell list yet. | 아직 판매 목록이 비어 있습니다.
- | Receipt | 영수증
- | OPEN THE BUY TAB | 구매 탭을 여세요
- | Crushed out of a broken dimension | 부서진 차원에서 으스러져 나온 것
- | Gear is locked during a raid. | 레이드 중에는 장비를 바꿀 수 없습니다.
- | Door | 문
- | Lava | 용암
- | Burning | 화상
- | Nothing left to search here. | 더 뒤질 것이 없습니다.
- | Pearls can only be used on weapons and armor. | 진주는 무기와 방어구에만 쓸 수 있습니다.
- | No target in reach. | 닿는 거리에 대상이 없습니다.
- | You can't escape right after attacking. | 공격한 직후에는 탈출할 수 없습니다.
- | Only %s's party can use this portal. | %s 님과 파티원만 쓸 수 있는 포탈입니다.
- | Only the party leader can start a raid. | 파티장만 레이드를 시작할 수 있습니다.
- | All party members must be alive to start. | 파티원이 모두 살아 있어야 출발할 수 있습니다.
- | Teleport failed. Please try again. | 이동하지 못했습니다. 다시 시도해 주세요.
- | %s is closing. Returning to the city. | %s 입장이 마감됩니다. 마을로 돌아갑니다.
- | Some items were left on the ground. | 일부 아이템은 바닥에 남았습니다.
- | You can't carry any more gold. | 골드를 더 들 수 없습니다.
- | A baseball bat with rusty nails driven through it and tape wound around the grip. | 녹슨 못을 박고 손잡이에 테이프를 감은 야구 방망이.
- | Use the stick to walk there. Tap DASH at least once on the way. | 스틱으로 걸어가세요. 가는 길에 대시 버튼을 한 번 이상 눌러 보세요.
- | Tap the attack button. Keep tapping to chain a combo. | 공격 버튼을 누르세요. 계속 누르면 연속 공격이 이어집니다.
- | A shop near you has opened. Defeat the monsters in front of it. Tap DASH to get out of their swings. | 가까운 가게의 셔터가 올라갔습니다. 가게 앞의 몬스터를 처치하세요. 공격이 날아오면 대시 버튼으로 피하세요.
]==]

local entries = {}
local used = {}
local section = ""

local function autoKey(sec: string, en: string): string
	local words = {}
	for word in string.gmatch(en, "[%w]+") do
		if #words >= 6 then
			break
		end
		table.insert(words, string.upper(string.sub(word, 1, 1)) .. string.lower(string.sub(word, 2)))
	end
	local base = if #words > 0 then table.concat(words) else "Text"
	local key = if sec ~= "" then sec .. "." .. base else base
	local k, n = key, 2
	while used[k] do
		k = key .. "_" .. n
		n += 1
	end
	return k
end

for line in string.gmatch(SOURCE, "[^\n]+") do
	if string.sub(line, 1, 3) == "## " then
		section = string.match(string.sub(line, 4), "^%s*(.-)%s*$")
	elseif string.sub(line, 1, 2) ~= "# " then
		local key, en, ko = string.match(line, "^(.-) | (.-) | (.*)$")
		if key and en and en ~= "" then
			en = string.gsub(en, "\\n", "\n")
			ko = string.gsub(ko, "\\n", "\n")
			if key == "" or key == "-" then
				key = autoKey(section, en)
			end
			if not used[key] then
				used[key] = true
				entries[key] = { en = en, ko = ko }
			end
		end
	end
end

return {
	names = { en = "English", ko = "한국어" },
	entries = entries,
}




