---
name: new-session-every-task
description: 사용자가 새 일을 시킬 때마다 그 세션에서 하지 말고 무조건 새 세션을 열어 넘김
metadata:
  type: feedback
---
새 일("다음 할거 해줘" 포함)을 시키면 지금 세션에서 시작하지 말고 바로 start_session 으로 새 세션을 열어 넘긴다. 같은 일의 작은 수정(예: 방금 만든 것 색 진하게)만 지금 세션에서 한다.

**Why:** 긴 대화를 도구 호출마다 다시 읽는 비용(크레딧 절약). 2026-12-09 "다음 할거해줘"에 그대로 작업을 시작했다가 "새 세션 무조건 열라고 했을텐데" 지적받음.
**How to apply:** 다음 단계 요청 → 인수인계 문서가 최신인지 확인 → start_session(user_asked, fresh, 인수인계 문서 보고 이어서) → 끝. [[korean-only]]
