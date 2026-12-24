---
name: skill-vfx-pipeline
description: "스킬 이펙트 제작 방식 선호 — Blender 시뮬·렌더로 프레임 시트(플립북), AI티 나는 텍스처 금지, PC 우선 고품질"
metadata:
  node_type: memory
  type: feedback
  originSessionId: cfb51927-205e-4af2-a61c-a6ff823c83dd
  modified: 2026-11-23T14:35:59.946Z
---

스킬 이펙트는 Blender에서 실제로 만들고(연기 시뮬·셰이더) 프레임을 렌더해 스프라이트 시트로 합쳐, Roblox 투명 메시/판에 한 칸씩 재생하는 방식. 균열은 Blender에서 실제 갈라진 형태로 만들어 구운 투명 데칼 + 솟았다 가라앉는 돌판 조각 메시 둘 다. 성능은 PC 우선 고품질.

**Why:** 2026-11-23 사용자: 도약 찌르기의 지그재그 균열 텍스처가 "너무 AI티가 남", 이펙트가 "밋밋함". 결정 질문에서 Blender 시뮬·렌더 / 균열 둘 다 / PC 우선을 골랐음. "차근차근 물어봐" — 단계마다 질문.
**How to apply:** 새 스킬 VFX도 이 방식 기본. 색은 [[weapon-color-palette]].

**스킬이 아닌 이펙트도 같은 방식 (2026-12-24):** 부활 빛기둥을 있는 그림·Beam 으로 빨리 만들었더니 사용자가 "퀄리티가 낮아 스킬을 만들던 방법으로 퀄리티 높여서" 라고 함 → 처음부터 장면 그림을 계산해 그려(파이썬 가닥 시뮬도 됨) 판에 재생하고, 화면으로 보며 다듬을 것. [[vfx-visual-check]]
