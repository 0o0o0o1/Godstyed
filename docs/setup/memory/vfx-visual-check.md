---
name: vfx-visual-check
description: 스킬 VFX는 숫자 확인만으로 끝내지 말고 플레이 화면 캡처로 눈으로 확인 — 방법(Intro 숨기기)과 실패 사례
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7552ef44-8d14-478b-934b-74e23d39b64f
  modified: 2026-12-02T10:37:35.362Z
---

스킬 이펙트를 만들거나 고치면 반드시 플레이 화면을 캡처해 실제로 보이는지 확인한다. 생성 개수·투명도 숫자만 확인하고 "정상"이라 보고하지 않는다.

**Why:** 2026-11-25 칼날 회오리 v3·v4 — SurfaceAppearance 그라데이션 텍스처 칼날이 화면에서 거의 안 보였는데(어둡고 대부분 투명), 숫자로만 확인해 "정상"으로 보고함. 사용자가 "VFX 만드는 스킬의 한계를 봤다"고 실망.

**How to apply:**
- 편집 화면 screen_capture 는 빈 화면이 될 때가 있음. 플레이 시작 → 클라이언트 execute_luau 로 `PlayerGui.Intro`(타이틀 화면) ScreenGui 를 Enabled=false → screen_capture(인자 없이) 하면 실제 게임 카메라로 찍힘. 카메라 위치 인자는 플레이 중엔 무시됨.
- **UI(ScreenGui)는 Studio MCP screen_capture 에 안 찍힘** (3D 만 나옴), Studio 창이 뒤에 있으면 아예 검게 나옴 (2026-12-02 보상 카드). → 사용자에게 Studio 를 앞으로 띄워 달라고 하고 computer-use(Roblox Studio, 모니터 "VA2419 Series")로 screenshot/zoom.
- 비교할 때는 같은 자리에서 단색 Neon 기준 물체를 같이 놓고 찍으면 밝기 문제가 바로 보임.
- 관련: [[skill-vfx-pipeline]], [[weapon-color-palette]]
