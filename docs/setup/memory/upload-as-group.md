---
name: upload-as-group
description: Godstayed 게임은 그룹 597081155 소유 — 이미지·소리 등 에셋은 그룹 소유로 올려야 게임에서 보임
metadata:
  node_type: memory
  type: project
  originSessionId: d1bd202e-fd78-4776-9c44-b27208b89a95
  modified: 2026-12-03T14:28:03.117Z
---

Godstayed 게임(마을 place 133122559439695)은 그룹 597081155 소유다. Studio MCP `upload_image` 는 개인 계정(userId 11895492913) 소유로 올려서, 심사(Approved)를 통과해도 게임 안에서 로드되지 않는다(ImageLabel.IsLoaded false). 2026-12-03 체력 숫자 글자에서 겪음.

**Why:** 개인 소유 에셋은 그룹 게임에서 쓸 권한이 없음. PreloadAsync 결과는 믿을 수 없고(로드되는 이미지도 Failure), IsLoaded 로 확인해야 함.

**How to apply:** 이 게임용 에셋은 `open_cloud_invoke` 로 `POST /assets/v1/assets`, body 의 `creationContext.creator.groupId = "597081155"`, files 에 로컬 PNG — 그다음 `GET /assets/v1/operations/{id}` 로 assetId. 소유 확인은 `GET /assets/v1/assets/{id}?readMask=creationContext`.
