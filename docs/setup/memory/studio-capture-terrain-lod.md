---
name: studio-capture-terrain-lod
description: "screen_capture 에 카메라 좌표를 바로 주면 거친(먼 거리용) 지형이 찍힘 — 편집 카메라를 세워 두고 기다렸다 찍기"
metadata:
  type: feedback
---

지형이 있는 곳의 화면 확인은 `execute_luau` 로 `workspace.CurrentCamera.CFrame`·`Focus` 를 그 자리에 두고 6~20초 (멀리 옮길수록 오래) 기다린 뒤, `screen_capture` 를 **camera_position 없이** 부른다.

**Why:** camera_position 을 주면 잠깐만 옮겨 찍어서 지형이 낮은 정밀도로 나온다. 흙이 실제보다 두껍게 차도·방호벽을 덮고 풀이 안 보여, 멀쩡한 것을 두 번 고쳤다 (2026-12-20 막힌 길 작업, 레이 높이와 화면이 달라 알게 됨).
**How to apply:** 흙·둔덕·풀·도로 가장자리를 화면으로 판단할 때마다. 화면과 레이 높이가 다르면 먼저 이것부터 의심. [[vfx-visual-check]] [[studio-luau-utf8-clean]]
