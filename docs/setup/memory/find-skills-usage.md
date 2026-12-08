---
name: find-skills-usage
description: "스킬 찾아줘" 하면 find-skills 스킬(npx skills find, skills.sh)로 찾고, 설치 뒤 링크를 실제 폴더로 바꿈
metadata:
  type: feedback
---

사용자가 "스킬 찾아줘"라고 하면 find-skills 스킬로 찾는다: `npx skills find <검색어>` (안 되면 skills.sh 검색 페이지), 설치 수·출처 확인 뒤 표로 추천, 설치는 사용자가 고른 것만.

**Why:** 2026-12-02 사용자가 find-skills 로 찾으라고 직접 설치 명령까지 줌. 그때 Node 20.14 라 `npx skills` 가 crc32 오류로 안 돌아서 Node 를 20.20.2 로 올림.
**How to apply:** 설치는 `npx skills add <owner/repo> --skill <이름> -y` → `.claude/skills` 의 링크를 실제 폴더로 바꾸고 `.agents`·`skills-lock.json` 삭제, CLAUDE.md 스킬 목록 갱신 후 커밋(여러 PC 에서 git 으로 씀). 다른 PC 는 Node 20.15 이상인지 먼저 확인.
