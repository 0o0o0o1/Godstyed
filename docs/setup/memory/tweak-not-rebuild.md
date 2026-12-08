---
name: tweak-not-rebuild
description: "사용자가 마음에 든 연출에 \"느낌이 다르다\"류 피드백을 주면 갈아엎지 말고 가장 작은 변경(색 등)부터 — 칼날 회오리 사례"
metadata:
  node_type: memory
  type: feedback
  originSessionId: abfc7c67-f000-44da-8928-3de96312f25c
  modified: 2026-11-25T15:53:34.732Z
---

사용자가 이미 "모양은 괜찮다"고 한 연출에 "다른 스킬과 결이 달라 혼자 다른 게임 같다"고 하면, 새로 만들지 말고 색·밝기처럼 가장 작은 변경으로 맞춘다. 범위가 애매하면 먼저 묻는다.

**Why:** 2026-11-26 칼날 회오리 — 위 피드백을 "연출을 다시 다듬기"로 받아들여 v6 를 새로 짰는데, 사용자는 "색을 바꿔 달라는 거였어"라며 중단시킴. v5 로 되돌리고 키트 색·밝기만 바꿔 마무리.

**How to apply:** 사용자가 좋다고 한 부분은 유지 대상으로 본다. 결이 다르다는 지적이면 먼저 색 규칙([[weapon-color-palette]], VfxConfig.WEAPON_COLORS: 흰 + 무기 본색 + 중간색, 밝기 3~5)부터 맞추고 화면으로 확인([[vfx-visual-check]]). 이후 사용자가 Python(numpy·Pillow) 붓질 텍스처 시험을 보고 "잘 만들었어"라고 함 → 이 방식도 쓸 만한 선택지 ([[skill-vfx-pipeline]]).
