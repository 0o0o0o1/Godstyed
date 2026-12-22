---
name: blender-headless
description: 화면 Blender(MCP)가 자꾸 멈춤 → 빌드·검사·내보내기는 창 없는 blender -b 로 돌림 (2026-12-09 사용자 결정)
metadata:
  node_type: memory
  type: feedback
  originSessionId: c32c7498-96c5-4dbe-b888-afa453265736
  modified: 2026-12-08T15:40:43.286Z
---

에셋 빌드·겹침 검사·FBX 내보내기는 Blender MCP(화면 Blender) 대신 **창 없는 백그라운드 Blender** 로 돌린다:
`timeout 150 /d/Programs/Blender/blender.exe -b --factory-startup --python <스크래치패드 스크립트>` (스크립트 안에서 저장소 `scripts/*.py` 를 exec 한 뒤 build·grow·export 호출, 결과는 print).
화면 Blender 는 결과를 눈으로 볼 때만 쓴다.

**Why:** 2026-12-08~09 화면 Blender 가 MCP 작업 중 여러 번 "응답 없음"(CPU·GPU 0% 로 굳음, Windows Application Hang 기록). 같은 코드를 `-b` 로 돌리면 즉시 끝남 → 작업 내용 문제가 아님. 의심 원인 = 2023년판 Intel Iris Xe / Arc A350M 드라이버 (확정 아님). 사용자가 "컴퓨터가 못 버티나" 물었음 — 사양 문제 아님(메모리 여유 있음).

**How to apply:** 무거운 BVH 겹침 조사·빌드는 항상 `-b` + timeout. 화면 Blender 가 굳으면 사용자에게 작업 관리자로 끝내도 된다고 안내(장면은 스크립트로 다시 만듦). 관련: [[skill-vfx-pipeline]]
