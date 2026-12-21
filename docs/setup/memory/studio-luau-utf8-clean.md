---
name: studio-luau-utf8-clean
description: "execute_luau 결과에 잘린 한글이 있으면 5~16분 뒤 시간 초과 — script_grep/script_read 먼저, 글을 자르면 clean 통과"
metadata:
  type: feedback
---

Studio 스크립트 읽기 규칙 (사용자가 2026-12-20 에 줌):
- 코드를 찾고 읽을 때는 `script_grep`, `script_read` 를 먼저 쓴다. 큰 스크립트는 필요한 줄 범위만 읽는다.
- `script_grep` 은 50개까지만 나오고 `ServerStorage.Backup` 도 섞인다. 빠짐없이 찾아야 하면 `execute_luau` 로 찾는다.
- `execute_luau` 에서 글을 자르면(`sub`, `%.200s`, 바이트 단위 패턴 등) 돌려주기 직전에 **최종 결과 전체**를 아래 `clean` 에 통과시킨다.
- `clean` 을 거친 글은 보기용이다. 스크립트 Source 에 다시 쓰지 않는다.

```lua
local function clean(s)
    while true do
        local n, p = utf8.len(s)
        if n then return s end
        s = s:sub(1, p - 1) .. "?" .. s:sub(p + 1)
    end
end
```

**Why:** 결과에 깨진 한글(바이트 중간에서 잘린 글자)이 하나라도 있으면 응답이 오지 않고 5~16분 뒤 시간 초과가 난다. 검색량 때문이 아니다 (2026-12-20 확인).
**How to apply:** Studio 코드를 읽거나 `execute_luau` 로 글을 돌려받을 때마다.

- 2026-12-22: **SetAttribute 이름에 한글 금지** — 오류가 나고 그 오류 글 한글이 잘려 MCP 가 시간 초과, 뒤 명령까지 막힘 (Studio 는 멀쩡해 보임). 속성 이름은 영어로.
