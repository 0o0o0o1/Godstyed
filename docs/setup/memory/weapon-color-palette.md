---
name: weapon-color-palette
description: 무기 종류별 스킬 이펙트 색·성격 (창=흰+초록 등) — 스킬 VFX 만들 때 반드시 따름
metadata:
  node_type: memory
  type: project
  originSessionId: cfb51927-205e-4af2-a61c-a6ff823c83dd
  modified: 2026-11-23T14:35:49.044Z
---

무기 종류별 정체성과 스킬 이펙트 색 (2026-11-23 사용자 지정):
- 투핸드 헤비 — 느리지만 땅을 흔드는 파괴자 / 흰 + 주황
- 대거 (카람빗) — 빠르고, 뒤를 노리는 암살자 / 흰 + 보라
- 투핸드 라이트 — 균형 잡힌 연속기의 검사 / 흰 + 파랑
- 창 (Polearm) — 긴 사거리로 거리를 지배하는 창병 / 흰 + 초록
- 원핸드 — 빠른 기절과 보조를 겸하는 만능형 / 흰 + 자홍

**Why:** 사용자가 도약 찌르기 이펙트 색을 물었을 때 이 표로 답함. 기존 창 스킬(Piercing Lunge·Chain Hook·Leap Strike)은 흰+금빛으로 만들어져 있었음 → 창은 흰+초록이 맞음.
**How to apply:** 새 스킬 VFX는 그 무기 색으로. 기존 창 스킬 금빛을 초록으로 바꿀지는 사용자에게 확인. 이펙트 제작 방식 선호: [[skill-vfx-pipeline]] (Blender 시뮬·렌더 → 플립북, PC 우선 고품질).
