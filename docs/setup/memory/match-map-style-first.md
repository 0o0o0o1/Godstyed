---
name: match-map-style-first
description: "새 건물·소품·나무는 그 맵 자체 것(재질·식생 키트)으로 맞추고, 만든 메시는 겹침을 전수 검사할 것"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ce9834cc-ec4a-4177-9118-8c2f4b03d4b6
  modified: 2026-11-27T07:10:20.222Z
---

야외 "마을" place(82342558870429)에서 두 번 지적받음 (2026-11-27):
1. 녹슨 PBR 컨테이너 시장 골목 → "이 맵 분위기하고 전혀 어울리지 않아", 전부 삭제.
2. 덩굴·나무를 ShopRoadKit/OvergrowthTool 로 덮음 → "너가 만든 나무는 상가에 있는 나무야, 이 맵 나무하고 맞춰줘" + "메시 겹친 거 다 확인해서 싹 고쳐".

**Why:** 같은 universe 의 다른 place(상점 지구 등) 키트가 ServerStorage 에 섞여 있어서, 이름만 보고 가져다 쓰면 맵 결이 틀어짐. 사용자는 겹침(관통)을 아주 싫어함.

**How to apply:**
- 새로 만들기 전에 주변 기존 건물·식생이 실제로 무엇을 쓰는지(Workspace 에서 누가 쓰는 키트인지) 조사하고, 그 맵 것만 씀. 결 방향은 만들기 전에 사용자에게 확인.
- 마을 맵 식생 = PlazaProps(TreeA/TreeB/WeedBush/GrassTuft) + 건물 메시 덩굴·이끼(`scripts/map_overgrowth.py`). 자세한 건 `docs/zones/Town_이어서할일.md` 0-3.
- 모델을 만들면 `scripts/overlap_check.py` 로 부품 겹침 0 확인, Studio 배치 뒤 소품·구조물끼리도 검사.
- 색만 다른 문제면 [[tweak-not-rebuild]] 도 참고.
