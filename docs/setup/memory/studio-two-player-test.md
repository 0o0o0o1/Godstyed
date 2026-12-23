---
name: studio-two-player-test
description: Studio 에서 진짜 두 명(서버 1 + 클라이언트 2)을 MCP 로 띄워 시험하는 법. 남에게 보이는지, 파티·PvP 확인할 때
metadata:
  type: reference
---

`execute_luau`(Edit, timeout 300) 안에서 `StudioTestService:ExecuteMultiplayerTestAsync(2, "이름")` 이 된다 (2026-12-23 확인, 한 번에 1분쯤). 서버 임시 Script 가 `StudioTestService:EndTest(글)` 을 부르면 그 글이 돌아온다. 클라이언트 값은 임시 RemoteEvent 로 서버에 모은다.

**Why:** roblox-studio-mcp 스킬 문서에는 여러 명 시험이 안 된다고 적혀 있지만 된다. 예전에는 주인 없는 캐릭터 복제로 흉내 내서 은신 중 이름표가 떠다니는 것을 놓쳤다.
**How to apply:** "남한테 보인다", 파티, PvP 처럼 다른 사람 화면이 중요한 일은 이걸로 잰다. 본보기 `scripts/tests/vanish_two_players.lua`. 임시 스크립트는 끝나면 지운다. 시험 클라이언트 창은 화면 캡처가 안 되니 모습은 혼자 플레이로 따로 본다 → [[vfx-visual-check]]
