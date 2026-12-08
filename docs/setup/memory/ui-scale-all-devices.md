---
name: ui-scale-all-devices
description: 모든 UI 는 비율(화면 크기 기준)로 만들어 어떤 기기에서도 맞게 — 고정 픽셀 금지
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3e656361-10b0-4dbe-8175-fbd810e3e35e
  modified: 2026-12-01T23:23:17.715Z
---

모든 UI 작업은 비율로 해서 어떤 기기(PC·휴대폰·태블릿)든 호환되게 한다 (2026-12-02 사용자, 대장장이 G1 작업 중).

**Why:** 사용자가 PC 먼저 작업하자고 하면서도 다른 기기에서 깨지지 않기를 원함. 가방 휴대폰 배치에서 크기·여백 문제가 반복됐음.

**How to apply:** 창은 설계 좌표 + 화면 크기로 계산한 UIScale(ScreenFit) 로 통째로 줄이고 키우는 방식을 기본으로 하고, 기기마다 고정 픽셀 크기가 그대로 남는 곳이 없게 한다. 새 창을 만들면 PC·iPhone 시뮬레이터 둘 다에서 확인. 이 방식(설계 좌표 + 화면 맞춤 UIScale 로 창 전체 확대·축소)을 사용자가 확정함 (2026-12-02, "이 방식으로") — 순수 UDim2 Scale 로 다시 짤 필요 없음. 휴대폰에서 너무 작아지면 가방처럼 터치 배치(COMPACT)를 따로 둔다. [[tweak-not-rebuild]]
