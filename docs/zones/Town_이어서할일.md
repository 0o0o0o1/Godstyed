# 마을(야외) — 이어서 할 일 (인수인계)

## 0-12. 마트 주차장 (2026-12-09, **완성·Studio 배치 — place 저장 안 함**)
- 조사: 마트 앞 x 365..673 × z 40..200 = 빈 보도 (윗면 0.5) + 가장자리 풀뿐. 자리 표시 `[보조] 마트 주차장` 230×130 (518, 118). 맵 길가 차 = `CityRoadNetwork.RoadDressing.StreetProps` 의 Car_Sedan(26.7×8.3×11.4)·Car_Hatch(21.7×8.4×11)·Car_Truck(27.5×10.6×11.6) — 길이 = 피벗 X 축, 피벗 = 바닥, Paint 만 충돌.
- 결정(사용자): **버려진 차 많이** · 기둥 간판 · 카트 보관소·가로등 · 풀·금 간 바닥.
- **블록아웃** `Workspace.MartParking_Blockout`: 아스팔트 x 403..633, z 48..190 (윗면 0.7), 북쪽 입구 2 (x 440..470, 568..598). 주차칸 14×30 — 행 A z 48..78, 통로 78..102, 행 B 102..131, 섬 131..135 (가로등 4), 행 C 135..164, 통로 164..188, 앞 보도 188..200. 북쪽 가장자리 가로등 3, 기둥 간판 (412, 46) 높이 36, 카트 보관소 3. 맵 차 복제 21대 (칸에 45%, 통로에 비뚤게 2, 뒤집힌 해치백 1). 길 찾기: 큰길 → 서·동 출입문, 큰길 → 매장 통로 성공.
- **바닥·가로등·차 = 맵 것** (Blender 아님, 맵 결 맞추기): `Workspace.MartParking`
  - Ground: 아스팔트 Part (Asphalt + `Road_AsphaltOld1`, 도로 색) x 403..633, z 48..186 윗면 0.7 + 북쪽 입구 2. 앞 보도(z 186..200)는 원래 보도 (마트 바깥 카트가 묻히지 않게).
  - Lines: 맵 `LineWorn` 복제 129 (주차칸 선, 끊기고 바램, 투명 0.35~0.65, 바닥 0.7 + 0.025).
  - Dressing: 맵 `Road_CrackLarge` 20·`Road_Pothole` 7·`Road_HeavedSlab_A/B/C` 각 2 (B 는 원본 피벗이 위에 있어 따로 내림)·`Road_GutterDebris` 5·`AsphaltPatch` 9·`Foliage_GrassClump` 108 (섬 흙·금 옆·가장자리). 맵 조각은 도로 윗면 0 기준 → +0.7. 차·충돌·가로등 자리 피함.
  - Lamps: 맵 `StreetLamp` 6 (섬 위 3 + 북쪽 보도 3, 하나 7° 기욺) + `StreetLampFallen` 1 (섬 셋째 자리).
  - Cars: 블록아웃 차 21대 그대로 옮김. 탄 차 3 (유리·등 지움, Paint = Metal + `Car_PaintWeathered` 짙은 색, 안·테 검게). 뒤집힌 해치백 바닥 0.69 확인.
- **Blender** `scripts/martlot_build.py` (맵에 없는 것만): 기둥 간판 (판 16×8, y 24..32, 두 면 `pylon` 텍스처 "SUPER MARKET / PARKING OPEN 24H", H형 기둥 2·콘크리트 받침·볼트·사다리·발판), 연석 섬 2 (z 131..135 월드, 가운데 틈 x 511..525, 흙 윗면 1.1), 차 멈춤턱 (칸마다, 15% 없음·15% 비뚤·10% 두 동강, 쇠말뚝 머리), 카트 보관소 3 (철 파이프 6×20 + 빨간 판 + 마트 카트 3~5 겹쳐 꽂힘). 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build·mart_build·martlot_build exec → `build_lot(81)` → `export_lot()` (`exports/MartLot.fbx`·`_centers.json`·`_cols.txt`). 약 5.9천 삼각형 / 메시 7. 겹침 검사: 카트 속 작은 면(0.06 이하)만. 텍스처 `python scripts/mart_textures.py pylon`.
  - Studio `MartParking.Props` (그룹 에셋 **134275331543258**), 원점 (518, 0.5, 119) + centers. 재질: conc Concrete (맵 연석 색), dirt Mud + `Road_MudDark`, steel Metal + `OfficeF_Stainless`, pylon TextureID (`texture_ids.json` Mart.pylon). 충돌 `MartParking.Collision` 8 (간판 기둥 2·판, 섬 2, 보관소 3).
- 블록아웃은 `ServerStorage.Blockouts`, 자리 표시 `[보조] 마트 주차장` 숨김.
- 길 찾기(반지름 2, 점프 가능) 성공: 큰길 서·동 입구 → 마트 서·동 문, 큰길 → 매장 통로, 서쪽 보도 → 섬 틈 → 앞 보도, 앞 보도 동 → 주차장 서쪽, 통로 → 카트 보관소. 입구는 맵 연석(윗면 1.0) 을 넘어감 (점프 가능이라 통과).
- 확인 캡처 (큰길에서): 기둥 간판 글자 바르게 읽힘, 떠 있던 들뜬 판 2 고침.
- 다음: 사용자 확인 → place 저장.

## 0-11. 대형 마트 (2026-12-09, **완성 — place 저장 버전 156**)
- 순서(사용자): 약국 끝 → 카페는 다른 세션이 만듦 → **마트** 시작. 몬스터 = 창고 거한(StockroomBrute, 모델 약 3.9×5.5×1.4).
- 조사: 블록 = 보도 한 판 x 365..673 × z 40..335 (윗면 0.5, 평평). 북 = 큰길 (z 3..39, 중앙분리대 z −3..3), 남 = 옆길 z 336..364, 동 = 남북 큰길 x 674..726, 서 = 옆길 x 336..364. 위에 있던 것 = 풀 6 + 가로등 (391, 327) 뿐 → 건물 자리 풀 2개 (419,252)·(420,209) 치움 (Parent=nil). 자리 표시 `[메인] 대형 마트` 230×120 (518, 268) 그대로 맞음 → 투명·선 숨김.
- 결정(사용자): **남쪽에 건물 + 북쪽 주차장** (정문 북쪽, 하역장 남쪽 옆길) · **약탈 + 지붕 일부 무너짐** (창고 랙 쓰러져 미로처럼) · **1층 매장 + 뒤 창고 + 2층 사무실**.
- **블록아웃** `Workspace.Mart_Blockout` (회색 Part 117, 충돌 있음). 몸통 x 403..633, z 200..320, 바닥 윗면 0.8, 천장(지붕 밑) 20, 지붕 1 + 난간 3. 벽 두께 1.
  - 북 정면: 출입문 2 (x 430..444, 592..606, 높이 10) + 진열창 3 (x 407..427, 447..589, 609..629, 창턱 3·위 12), 문 위 차양 2 (y 12..13, 기둥) + 간판 띠 (x 470..566, 난간 위 y 24..29). 서쪽 옆문 z 248..256 + 창 2, 동쪽 창 1. 남쪽 하역 셔터문 3 (x 500..512, 522..534, 544..556, 높이 12) + 뒷문 x 420..426 (사무실 아래 창고) + 바깥 하역 앞판 x 494..562, z 320..332 + 볼라드 2.
  - 매장 z 201..280: 진열대 7줄 (x 476..560, 14 간격, z 236..272, 높이 7) + 넘어진 진열대 1, 계산대 7 (z 212..222), 고객센터 (서쪽 입구 옆), 정육·냉장 케이스 동쪽 벽·뒷벽 동쪽, 카트 더미 안·밖.
  - **무너진 지붕** x 412..462, z 228..262 (하늘 보임) — 잔해 더미 2단 + 떨어진 지붕판 2 (기울어짐) + 찌그러진 진열대 3.
  - 칸막이 z 280..281: 창고 문 2 (x 500..510, 545..555), 냉동실 문 x 598..606, 사무실에서 매장 내려다보는 창 x 410..466 (y 13..17).
  - 창고 z 281..319: 랙 높이 14 (z 287..290 두 줄, z 298..301 동쪽, z 309..312 두 줄) + 쓰러져 기댄 랙 1 (x 487..537, z ≈300), 팔레트 더미. 냉동실 x 584..632 (창고 쪽 문 z 300..306, 지붕 y 12).
  - 2층 사무실 x 404..470, z 281..319, 바닥 10..10.8, 가운데 벽 x 437 (문 z 296..302), 아래는 기둥 3 으로 트인 창고. 계단 x 472..478, z 287 (y 0.8) → 313.5 (y 10.8), 계단참 z 313.5..319, 사무실 문 z 314..318.5 (동쪽 벽).
  - 검사: 다른 모델과 겹침 = 보도 맞닿음(기울어진 판·랙·계단 끝이 바닥 밑으로 조금)만. 길 찾기(반지름 1.5, 점프 없음) 전부 성공: 주차장 → 매장, 진열대 사이, 정육 코너, 매장 → 창고, 창고 → 냉동실, 매장 → 냉동실 문, 창고 → 하역장 밖, 창고 → 계단 → 사무실, 사무실 방 → 방, 서쪽 옆문 → 매장, 뒷문 → 사무실 아래.
- **Blender** `scripts/mart_build.py` (텍스처 `scripts/mart_textures.py` → `exports/textures/mart/` sign "SUPERMARKET"·aisle 통로 번호판 1~8·prod 식료품 상자 아틀라스, 한글 없음). 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build·mart_build 순서로 exec → `build_mart(41)` → `grow_mart(63)` → `export_mart()` (`exports/Mart.fbx`·`_centers.json`·`_cols.txt`·`_ramps.txt`·`_tilts.txt`). **`blender -b --factory-startup --python <러너> < /dev/null` + timeout** (stdin 을 막지 않으면 명령이 백그라운드로 넘어감).
  - 약 5.1만 삼각형 + 덩굴 3묶음(잎 약 1.2만) / 메시 45, 18k 넘는 것 없음 (진열대 MartGW_/MartGE_, 창고 MartR_ 로 나눔). 블록아웃과 같은 배치.
  - 검사: `check_coplanar(["Mart"])` 901 → 319 (카트 겹쳐 꽂기 0.07씩 비킴, 셔터 판 앞뒤 0.08, 레일, 냉장고 끝판·뒤판, 랙 보, 하역 앞판 0.08 낮춤). 남은 것은 공용 가구(책상·상자 더미)와 작은 면(0.1 스터드² 안팎)뿐.
  - 고친 것: 넘어진 랙이 남쪽 발을 축으로 돌아 북쪽 발이 바닥 아래 2.25 → 북쪽 발(z 38.1)이 바닥에 닿게 평행 이동(충돌 Tilt 도 같이). 옆으로 누운 카트가 바닥 밑에 묻힘 → `M @ T(0,0,0.92) @ RotX(tip)`. 쏟아진 상자 눕힐 때 높이.
- **Studio** `Workspace.Mart` (그룹 에셋 **112191582378515**, PackageLink 지움). 메시 CFrame = 원점 (518, 0.5, 260) + `Mart_centers.json`, 회전 없음, 메시 충돌 끔. 재질: 카페 같은 이름 메시에서 복사(+ 덩굴 잎 TextureID·이끼 SA) 후 ext Concrete+`Town_Plaster` (0.63,0.61,0.57 회색 쪽), floor Plastic+`OfficeF_FloorTile`, ofloor 같은 MV 어둡게, stair/rubble/ceil `Town_Plaster`, rack 주황 Metal, wrap 반투명, sign/aisle/prod TextureID (`texture_ids.json` Mart).
  - 충돌 `Mart.Collision`: Col 210 + 계단 Ramp 1 + Tilt 3 (넘어진 랙·떨어진 지붕판 2). 블록아웃은 `ServerStorage.Blockouts` 로 옮김. 자리 표시는 숨긴 그대로.
  - 길 찾기(반지름 2, 점프 가능) 성공: 주차장 → 매장 통로(서·동), 매장 → 진열 통로·동쪽 청과·창고, 창고 → 냉동실·하역장 밖·뒷문 밖, 계단 밑 → 계단참 → 사무실, 매장 → 사무실, 사무실 방 → 방, 매장 → 서쪽 문 밖, 주차장 → 창고. (시험점이 진열대 안·넘어진 랙 밑이면 NoPath — 점 잘못.)
  - 확인 캡처: 북쪽 정면 간판 "SUPERMARKET" 바르게 읽힘. 안쪽 바닥이 어둡고 푸르게 보임, 벽 덩굴은 잎이 적어 줄기가 금처럼 보일 수 있음 — 사용자 의견 받아 조정.
  - 사용자 "좋아" → place 저장 (버전 156).
  - **덩굴 줄기 지움** (2026-12-09 사용자 "외관에 AI 티 나는 균열 없애줘"): 정면 검은 갈래 선 = 잎이 잘려 나가고 남은 `Mart_*IvyStems` → Studio 에서 3개 지움, `grow_mart` 도 줄기를 지우게 고침 (잎·이끼는 그대로). 다음: 마트 북쪽 주차장(보조).

## 0-10. 길모퉁이 카페 (2026-12-09, **Blender 완성·Studio 배치 — place 저장 안 함**)
- 순서(사용자): 병원 앞 보조 3개 끝 → **카페** 다음.
- 조사: 옛 주유소 자리 빈 보도 x 553..661 × z −177..−52 (윗면 0.5, 평평, 위에 아무것도 없음). 남 = 큰길(연석 z −40, 보도 z −52..−40), 동 = 보도 x 661..673 + 남북 교차로 x 674..726, 북 = 언덕 Terrace 벽 z ≈ −177 + Slope, 서 = 보도 x 540..552 + 고가도로(x 508..532). 자리 표시 120×80 (630, −105) 은 동쪽 길을 16 침범 → 안 씀(투명으로 숨김).
- 결정(사용자): **빈 땅 거의 다 씀** · **불탄 흔적** (1층 주방·바에서 불, 그을린 벽·탄 가구, 연기 자국, 건물은 서 있음) · **오래된 베이지 미장 카페** (맵 `Town_Plaster`, 아치 창, 아늑한 느낌) · **안 계단 + 바깥 철계단**으로 옥상 테라스.
- **블록아웃** `Workspace.Cafe_Blockout` (회색 Part 205, 충돌 있음, **place 저장 안 함**). 몸통 x 558..656, z −160..−58 (98×102), 바닥 윗면 0.8, 2층 바닥 16..16.8, 지붕 32..32.8, 난간벽 36. 바깥벽 두께 1.
  - 1층: 남쪽 창 5 (창턱 3.3, 위 12.8) + 정문 x 636..646 (높이 10), 동쪽 창 2 + 주방 뒷문 z −150..−144, 서쪽 창 2, 북쪽 뒷문 x 600..606 (창고 → 뒷마당) + 주방 작은 창. 홀(남쪽 반) — 창가 탁자·서쪽 부스·동쪽 탁자, 가운데 비움. 바 = 앞 z −112..−109 x 596..626 + 서쪽 꺾임, 뒤 선반(주방 벽). 주방 x 621..655, z −159..−121 (남벽 문 x 628..638 + 배식 창, 서벽 문). 창고 x 591..620, z −159..−131 (남·서 문).
  - **주방 위 2층 바닥이 불에 타 뚫림** x 630..648, z −152..−134 → 주방에서 **잔해 경사로** (x 635..643, z −128 → −152, 높이 0.8 → 16.8) 로 2층 로스터리에 올라감 (돌아 도는 동선).
  - 안 계단 서쪽: 1→2층 x 559..568 (z −150 → −122), 2층→옥상 x 568..576 (z −122 → −150), 옥상 계단실 x 566..578, z −152..−120 (북쪽 문).
  - 2층: 남쪽 라운지(소파 벽쪽, 가운데 비움), 북쪽 줄 벽 z −121 (문 3: 사무실 x 586..594, 로스터리 x 610..618, 불탄 구멍 x 632..642). 사무실 x 580..600 (서·동 문), 로스터리 x 601..655 (로스터 기계·자루 더미, 뚫린 바닥). 북벽 문 x 640..646 → 바깥 계단 참.
  - 옥상: 탁자·화분(남쪽 난간)·퍼걸러(x 585..645, z −92..−66)·물탱크·실외기, 북쪽 난간 틈 x 606..614 (바깥 계단 끝).
  - 바깥 철계단 (뒷마당 z −172..−160): 1단 z −172..−166 x 612 → 638 (0.5 → 16.8), 2층 참 x 638..648, 2단 z −166..−160 x 638 → 612 (16.8 → 32.8), 옥상 참 x 606..612.
  - 앞: 남쪽 창 위 천 차양 4 (y 12.8), 간판 띠 남·동 (y 13.8..15.8).
  - 검사: 다른 모델과 겹침 = 보도 윗면 맞닿음만. 길 찾기(반지름 1.5, 점프 없음) 전부 성공: 보도 → 홀, 홀 → 바 뒤·주방·창고, 주방 → 동쪽 문 밖, 창고 → 뒷마당, 홀 → 2층(안 계단) → 옥상, 주방 → 잔해 경사로 → 로스터리, 2층 → 사무실, 뒷마당 → 바깥 계단 → 2층·옥상 (바깥 계단 지나는 것 확인).
- **Blender** `scripts/cafe_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build·cafe_build 순서로 exec → `build_cafe(31)` → `grow_cafe(57, 10)` → `export_cafe()` (`exports/Cafe.fbx`·`_centers.json`·`_cols.txt`·`_ramps.txt`). **`blender -b --factory-startup --python <러너>` + timeout 으로** (러너는 위 exec 후 build·grow·export). 약 3.2만 삼각형 / 메시 34 (가장 큰 Cafe_wood 약 7.9k) + 덩굴 잎 579. 텍스처 `python scripts/cafe_textures.py [sign blade soot menu]` → `exports/textures/cafe/` (sign "COFFEE" 간판 띠, blade 둥근 컵 간판, menu 칠판, soot 2×2 그을음 아틀라스 RGBA).
  - 껍데기 = 약국과 같은 칸 격자. 아치 창 = 네모 구멍 + 따로 만든 스팬드럴·곡선 테. 주방 위 2층 바닥 구멍 B (판·장선 잔해 + 숯 경사판), 안 계단 2단, 옥상 계단실, 바깥 철계단 2단+참 2, 옥상 데크·퍼걸러, 차양 4 (멀쩡·찢김·멀쩡·탐), 덧창, 깨진 유리, 바·부스·소파·로스터·자루 등 소품(일부 탄 것). 블록아웃과 바뀐 자리 없음.
  - 검사: `check_coplanar(["Cafe"])` 남은 것은 그을음(벽에서 0.04)·작은 나무/숯 면(0.014~0.05)·아치 시작점 테뿐. BVH 겹침은 의도한 묻힘(소품 바닥 0.03, 유리 틀 0.1, 천장등)만. 덩굴은 바닥 아래에서 자라 주방 안에 생기던 것 → `z_start=(0.5,1.1)` + 건물 안 중심 면 지움.
- **Studio** `Workspace.Cafe` (그룹 에셋 **127316135997827**, PackageLink 지움). 메시 CFrame = 원점 (607, 0.5, −109) + `Cafe_centers.json`, 회전 없음, 메시 충돌 끔. 재질(맵 것만): ext Concrete + MV `Town_Plaster` (205,188,158), trim `Shop_trim`, plaster/ceil/rubble `Town_Plaster` (크림·밝은 색), roof `Town_RoofConc`, tile CeramicTiles + `Shop_WallTile_Weathered`, floor/stair WoodPlanks + `Shop_Wood_Boards`, kfloor `OfficeF_FloorTile`, wood/fascia `OfficeF_Wood`, steel `OfficeF_Stainless`, metal CorrodedMetal, char Wood (35,30,28), canvas Fabric 양면, glass 투명 0.55, sign/blade/menu TextureID (`exports/texture_ids.json` "Cafe"), 덩굴 잎 77669247244330 / 줄기 Wood + Tree_Bark. 충돌 `Cafe.Collision` = 상자 387 + 경사로 5 (주방 잔해, 안 계단 2, 바깥 계단 2 — 윗면 중심선에서 두께 1 아래로).
  - ⚠ **그을음**: MeshPart TextureID 는 알파를 투명으로 안 써서 짙은 사각형, SurfaceAppearance AlphaMode=Transparency 는 알파 0.5 에서 잘려 딱딱함 → `Cafe_soot` 메시는 Transparency 1 로 숨기고, EditableMesh 로 판 28장을 읽어 **판마다 투명 Part + `Texture`** (StudsPerTile/Offset 로 아틀라스 칸 고름, `Cafe.Soot`). 텍스처는 가장자리 번짐·최대 진하기 0.7 로 다시 구움 (2차 87567800192121).
  - 자리 표시 `[메인] 길모퉁이 카페` 지움 (SelectionBox 노란 선이 건물을 지나가 보였음). 블록아웃은 `ServerStorage.Blockouts` 로 옮김.
  - 길 찾기(반지름 2, 점프 가능) 8개 성공: 남쪽 길 → 홀·바 뒤, 홀 → 주방, 홀 → 2층(안 계단) → 옥상, 북쪽 길 → 바깥 계단 → 옥상, 주방 → 잔해 경사로 → 2층, 동쪽 길 → 홀.
  - 확인 캡처: 남쪽 정면(아치 창·차양·간판 "COFFEE"·돌출 간판·덧창, 문 위로 번지는 그을음), 주방(그을린 천장, 뚫린 바닥, 경사판) 좋음. 타일 MV 는 금 간 벽돌처럼 보임 — 맵 상가 것 그대로.
- **덩굴 많이 (2026-12-09, 사용자 "덩쿨 많이 추가" → "더 추가")**: 잎 579 → **약 2.4만 장** (메시 5개, 잎 메시당 삼각형 2만 한도 = 잎 약 4.9천 → `ivy_clumps(..., cap=4800)`), 줄기, 이끼 50.
  - 재현: build_cafe(31) → `grow_cafe4(58)` (= `grow_cafe2` 기본 줄 34·난간 28·띠 12·계단실 8·이끼 36+14 → `grow_cafe3` 덩어리 B·C (벽 아래쪽) → D (2층까지 큰 덩어리)·E (난간에서 늘어짐)). 덩어리 = 벽 한 점 둘레 ±4~5 안에서 줄 6~10개 (`ivy_clumps`). 각 단계에서 다른 메시와 겹치거나 건물 안에 든 면 지움.
  - 내보내기 `export_cafe_ivy(path, centers, prefixes)` — 덩굴 메시만. 그룹 에셋: A·B·C + 이끼 **70942049609711** (`Cafe_Ivy2.fbx` 2차), D·E **139819976077927** (`Cafe_Ivy4.fbx`). (A 만 있던 86588693351033 은 안 씀.) Studio 에서 같은 이름은 바꾸고 새 것은 추가, 재질은 `Cafe_IvyLeaves`(TextureID 77669247244330)·`Cafe_IvyStems` 에서 복사, 이끼는 `HospitalMain_A_Moss` 의 SA 복사 (CastShadow·CanQuery 끔). 위치 = 원점 + `*_centers.json`.
  - 확인 캡처: 남동·남서에서 1층 덩어리·2층까지 오른 줄·난간에서 늘어진 덩굴 무성함. 무게: 카페 덩굴만 삼각형 약 15만 (잎 약 9.6만 + 줄기 약 5.9만) — 느리면 E·D 부터 빼면 됨.
- **덩굴 4차 + 벽 살짝 어둡게 (2026-12-09, 사용자 "살짝 어둡게, 덩쿨 일직선 말고 수 조금 줄여 가로로 더 퍼지게")** — ⚠ 위 3차를 **대체**:
  - 벽: `Cafe_ext` (205,188,158) → **(178,162,136)**, `Cafe_trim` (196,186,166) → (170,160,142). 옛 색은 속성 `OldColor`.
  - 덩굴: `grow_cafe5(61)` — 전부 `climb_wide` (줄기가 S 자로 좌우 약 ±3 흔들리며 오르고, 걸음마다 14% 확률로 거의 가로인 옆 가지 2~7 스터드, 잎 걸음당 3장) + `wide_clumps`. A = 낱줄 (벽 24·난간 16·띠 6·계단실 5) + 이끼 50, B = 아래 덩어리 14, C = 2층까지 덩어리 13, D = 난간에서 늘어지는 덩어리 20. 잎 **약 1.38만** (3차 2.4만의 약 58%), 메시 9개 (`Cafe_IvyLeaves/Stems/Moss`, `Cafe_B/C/D_IvyLeaves/Stems`). 3차의 `Cafe_E_*` 는 없앰.
  - 그룹 에셋 **98871156560882** (`exports/Cafe_Ivy5.fbx`, `Cafe_Ivy5_centers.json`). Studio 에서 옛 덩굴 11개 지우고 9개 넣음 (재질은 옛 A 것 복사).
  - 확인 캡처: 남동 — 가지 친 덩굴이 옆으로 퍼짐, 벽 톤 살짝 내려감.
- **덩굴 5차 — 소방서(FireStationNE) 결 (2026-12-09, 사용자 "firestationNE 같은 느낌으로 다시" → "너무 촘촘, 밀도 줄이고 건물 전체에 퍼지게")** — ⚠ 4차를 **대체**:
  - 소방서 `FS_IvyLeaves0~3` 메시 분석: 같은 육각 잎·아틀라스·재질인데 잎이 약 1.35배 큼(삼각형 가운데 변 1.04 vs 4차 0.77), 벽에서 들려 기울어짐(|노멀 y| 평균 0.26 vs 0.08), 줄기 마디 길고 적음(1.54) — 모양은 거의 세로 줄 + 처마에서 늘어지는 커튼. 출처 스크립트는 저장소에 없음.
  - `scripts/cafe_build.py` 끝의 `leaf_fs`·`climb_fs`(곧은 세로 줄, 잎 1.15~1.75 기울기 ±1.0·벽에서 0.5~1.0, 줄기는 5 걸음마다 한 마디, 창 구멍은 9 걸음까지 건너뜀, 0.9 스터드 이하 띠는 넘고 차양은 못 넘음)·`fs_even`(네 벽을 따라 일정 간격으로 시작점) → **`grow_cafe7(81)`**: A 바닥에서 오르는 줄 29 + 이끼 50, B 처마 커튼 42, C 2층 띠 29(바로 밑이 차양으로 막힌 자리는 건너뜀)·계단실 4, D 2층까지 큰 줄 12. 잎은 걸음당 1~2장(`FS_LEAF` side 1.6, lift 0.25, extra 0.5). 잎 **약 4.6천** (4차 1.38만), 줄기 삼각형 약 7.2천. (`grow_cafe6` 은 중간판 — 촘촘해서 안 씀.)
  - 재현: 러너에서 build_cafe(31) → grow_cafe7(81) → `export_cafe_ivy(r"D:\god\exports\Cafe_Ivy7.fbx", r"D:\god\exports\Cafe_Ivy7_centers.json")`. 그룹 에셋 **134916520899800** (중간판 112238303924019·106237891451796·76799850331286 은 안 씀). 메시 이름은 4차와 같은 9개.
  - Studio: 4차 덩굴 9개는 **`ServerStorage.Cafe_Ivy5_Old`** 로 옮겨 둠(되돌리기용, 재질 원본). 새 것은 가져온 모델에서 **Clone** 해서 넣음 (⚠ 한 번은 꺼내 옮긴 메시가 나중에 통째로 사라졌음 — 원인 모름, Clone + PackageLink 지우고 SetWaypoint 하니 남음). 재질은 Old 의 잎(TextureID 77669247244330)·줄기·이끼 SA 복사, 위치 = 원점 + `Cafe_Ivy7_centers.json`.
  - 확인 캡처: 남동·북서 — 네 면 모두 처마에서 늘어진 줄·바닥에서 오른 줄이 고르게, 잎 사이 벽이 보임. **place 저장 안 함.**
  - **무작위 세로 늘어짐 추가 (사용자 "군데군데 랜덤으로 수직으로 자유롭게 내려가는 덩굴 조금 더")**: grow_cafe7(81) 뒤 **`grow_cafe7e(91)`** → `Cafe_E_IvyLeaves/Stems` 만 더함 (기존 9개는 같은 seed 로 똑같이 나옴 확인). 시작점 무작위(`fs_strands`): 처마 18 (길이 6~28), 2층 띠 8 (4~13), 2층 벽 중간 8 (3~10, 바로 밑 막힌 자리 건너뜀). 잎 약 1천 장(+22%). 내보내기 `export_cafe_ivy(r"D:\god\exports\Cafe_Ivy7E.fbx", r"D:\god\exports\Cafe_Ivy7E_centers.json", prefixes=["Cafe_E"])`, 그룹 에셋 **115247815011555**, 위치 = 원점 + 중심 (잎 0.1229, 20.3955, −0.2537 / 줄기 0.1157, 20.4314, −0.2688). 카페 덩굴 메시 11개. **place 저장 안 함.**
  - **같은 양 한 번 더 (사용자 "랜덤으로 방금만큼 더")**: `grow_cafe7e(97, "Cafe_F")` (E 다음에 부름, 함수에 prefix 인자 추가) → `Cafe_F_IvyLeaves/Stems`, 줄 34·잎 약 1.06천. `Cafe_Ivy7F.fbx`, 그룹 에셋 **139408106206170**, 중심 잎 (0.0512, 20.5221, 0.1269) / 줄기 (−0.0901, 20.6383, 0.2133). 카페 덩굴 메시 13개, 잎 합계 약 6.7천. **place 저장 안 함.**
- **덩굴 6차 — 병원과 같은 시청 결 (2026-12-09, 사용자 "cafe, FireStationNE, DeptStore, BK 방금 덩굴 모양대로")** — ⚠ 위 5차(소방서 결, I·B·C·D·E·F)를 **대체** (옥상 `Cafe_Moss` 는 그대로):
  - `scripts/hospital_ivy_ch.py` 를 건물 공통으로 바꿈: `configure(col, pfx, W, D, cx, cz, gy, nogo, canopy_floor, ray_out, door_check)` (설계 좌표 lx 0..W 동, lz 0..D 북·남쪽 면 0, ly 땅 0, Blender = (cx−lx, cz−lz, gy+ly)) → `grow_site_ch(H, bands, seed)` (병원 구성을 바깥벽 넓이 비율 f 로 줄임, 문·트인 곳 앞엔 덤불·늘어짐 안 둠) → `ivy_stats()` → `export_hospital_ivy(path, centers)`. 병원 `grow_hospital_ch` 는 그대로(재현 같음).
  - 카페: 러너에서 build_cafe(31) 뒤 map_overgrowth·hospital_ivy_ch exec → `configure("Cafe","Cafe",98,102,49,51,0,NG,None,8,True)` (NG = 남쪽 차양 4개 y 10.6~14 바깥 4.8, 정문·동문·북문·2층 북문 앞) → `grow_site_ch(35.5, [16.6], 311)`. 잎 **약 5.8천** (f 0.268), 잎 변 1.31·|Ny| 0.54·칸당 21.4·15·52·땅 13% (시청 20.3·10·49·14%). 삼각형 잎 2.3만 + 줄기 0.9만.
  - 그룹 에셋 **94672009066960** (`exports/Cafe_IvyCH.fbx`) → `Cafe_I1·I2_IvyLeaves/Stems` + `Cafe_G_Moss`(땅 이끼, 병원 G_Moss 의 SA). 재질은 병원 I1 것 복사. 5차 덩굴 12개는 **`ServerStorage.Cafe_Ivy7_Old`**. **place 저장 안 함.**
- **카페 덩굴 6차 2판 (2026-12-09, 사용자 "카페 덩굴은 다른 거 같아, 제대로")** — 원인: 카페는 낮아서(높이 35.5) 자동 비율 f 가 0.268 → 큰 덩어리 2개뿐, 가는 줄만 보임. 잎 면 방향은 다른 건물과 같음(EditableMesh 로 확인), 잎이 어두워 보인 건 해 반대쪽(그늘) 면이라서 — 소방서도 같은 방향에선 똑같이 어두움.
  - `scripts/cafe_ivy_ch.py` = 1판 러너에 `LPS_SCALE = 0.55` + `grow_site_ch(35.5, [16.6], 313, f=0.46)` (백화점과 같은 식). 잎 **약 7.7천** (1판 5.8천), 칸당 23.2/14/56, 땅 19%. 메시 I1·I2 + G_Moss (I3 없음).
  - 그룹 에셋 **74362141314957** (`exports/Cafe_IvyCH2.fbx`) → `Workspace.Cafe` 의 `Cafe_I1/I2_IvyLeaves/Stems`·`Cafe_G_Moss` 에 `ApplyMesh` + Size 맞춤 + 잎 TextureID 다시, 위치 = 원점 (607, 0.5, −109) + `Cafe_IvyCH2_centers.json`. 1판은 **`ServerStorage.Cafe_IvyCH1_Old`**. 사용자 "저장해줘" → **place 저장 버전 167**.
- **덩굴 6차 이어서 — FireStationNE·DeptStore·BK 도 같은 시청 결 (2026-12-09)** — 카페 다음 나머지 셋 끝:
  - 맵 건물이라 Blender 원본이 없음 → Studio 에서 메시를 EditableMesh 로 읽어 월드 좌표 OBJ 로 받음 (`exports/geo/FS·DS·BK.obj`, 받는 법은 `scripts/map_bldg_geo.py` 머리말 — Studio HTTP 는 막혀 있고, 오른쪽 클릭 메뉴는 캡처에 안 잡혀 "선택 항목 내보내기" 못 씀, `.obj로 내보내기` 는 place 전체라 안 씀).
  - `hospital_ivy_ch.py` `configure` 에 `door_tol`·`wall_tol`(면 선보다 깊은 벽 점 버림)·`tmp_ground`(받침 위 건물은 False) 추가 — 기본값은 예전과 같음(카페·병원 재현 그대로). `ivy_stats` 땅 비율은 GY 기준으로.
  - 러너 `scripts/map_bldg_ivy_ch.py` (설정 표 SITES): FS W104 D96 (북쪽 계단탑 포함, 본벽은 26 안쪽) ray_out·wall_tol·door_tol 30, H 53, 띠 22.5·36, seed 411 / DS W70 D125 H 84, 띠 19.9·39.9·59.9, wall_tol 16, **f 0.45 + LPS_SCALE 0.55** (높고 좁아 칸당 잎이 37 로 몰려서), seed 511 / BK 받침 위 GY 4.45, W140 D72 H 52, 띠 24, tmp_ground False, seed 611.
  - 결과(잎·칸당 평균/가운데/상위10%·땅): FS 7.5천 21.0/13/56/12%, DS 12.4천 23.5/16/58/9%, BK 11.5천 21.6/14/53 (시청 20.3/10/49/14%, 카페 21.4/15/52/13%). 잎 변 1.31·|Ny| 0.54~0.55.
  - 그룹 에셋 FS **123992985603080** · DS **77695721993646** · BK **102273585176790** → 각 건물 모델(`FireStationNE`, `DeptStore`, `PlazaBuildings`) 안에 `<키>_CH_I*_IvyLeaves/Stems` + `<키>_CH_G_Moss`. 위치 = centers 그대로(월드), 회전 없음. 재질은 카페 I1 잎·줄기·G_Moss 를 Clone + `ApplyMesh` (⚠ ApplyMesh 는 Size 를 안 바꿈 → Size = MeshSize 로 다시 맞춤, 잎 TextureID 다시 넣음). 옛 덩굴(잎·줄기)은 **`ServerStorage.FS_Ivy_Old`·`DS_Ivy_Old`·`BK_Ivy_Old`**, 옥상 `*_Moss` 는 그대로.
  - 확인 캡처: 세 건물 모두 벽에 붙음, 소방서 차고 앞·BK 받침 위 이끼 정상. 사용자 "저장해줘" → **place 저장 버전 166** (그동안 저장 안 했던 카페 6차 덩굴·약국 벽·마트 주차장 등도 함께 저장됨).
- **약국 바깥벽 밝게 (2026-12-09, 사용자 "조금 밝게")**: 공용 콘크리트 SA(125301297105006)는 텍스처 자체가 어두워 색으로 못 밝힘 → `Pharmacy_ext` 의 SA 빼고 Concrete + MV `Town_Plaster` + 색 (150,145,136) (병원 미장과 같은 맵 재질). 옛 SA ID 는 속성 `OldExtSA` 에 남김. 확인 캡처: 검정 → 중간 회색. **place 저장 안 함.**

## 0-9. 약국 (2026-12-09, **완성 — place 저장 버전 149** (간판·약 상자 한글 뺀 상태))
- **Blender** `scripts/pharmacy_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·pharmacy_build 순서로 exec → `build_pharmacy(21)` → `grow_pharmacy(91, 6)` → `export_pharmacy()` (`exports/Pharmacy.fbx`·`_centers.json`·`_cols.txt`). 약 9.4k 삼각형 + 덩굴 잎 197. 텍스처 `scripts/pharmacy_textures.py` → `exports/textures/pharmacy/` (sign 간판 띠 — 2차 한글 없이 십자 + "PHARMACY" (사용자 지시), blade 돌출 간판 십자, products 약 상자 8×8 아틀라스 (2차: 이름 영어, 한글 없음 — 사용자 지시) — 전부 TextureID 용).
  - 껍데기 = 병원과 같은 칸 격자 (add/cut). 남동 깎은 벽(출입문)만 돌린 상자 (`chamfer()`), 양끝은 남·동 벽 속, 위는 지붕 속.
  - 블록아웃과 바뀐 점 없음 (계산대·창고·진열대·셔터·간판 자리 그대로). 출입문 = 유리문 2짝 (왼쪽 유리 없이 바깥으로 70° 열림), 뒷문 철문 창고 안으로 100° 열림, 늘어진 천장등 1, 남쪽 두 창·동쪽 큰 창 깨짐(틀에 조각), 동쪽 작은 창 온전(충돌 있음).
  - 검사: `check_coplanar(["Pharmacy"])` HIDDEN 0, SAME 은 소품 속 작은 면(≤0.09, 대부분 금속 선반 다리·서랍 레일). 바닥 어지름은 `blocked()` 로 진열대 밑·벽 가까이·깎은 벽 바깥 피함.
  - ⚠ 첫 판은 창고 북쪽 선반 2개가 yaw −90 이라 남북으로 놓여 북쪽 벽을 0.35 뚫음 → yaw 0 으로 고쳐 다시 빌드·내보내기·올림 (2차). 백그라운드 Blender 로 검사: 소품 중 북쪽 벽 안쪽 면(로컬 z −19.5)을 넘는 점 0.
  - ⚠ **화면 Blender 가 MCP 작업 중 자꾸 멈춤** (CPU·GPU 0% 로 굳음, 2026-12-08 22:42·12-09 00:17 등 Windows 응답 없음 기록). 같은 코드를 `blender -b` 로 돌리면 즉시 끝남 → 작업 문제 아님, 2023년판 Intel 그래픽 드라이버 의심. **빌드·검사·내보내기는 `D:lender.exe -b --factory-startup --python <스크립트>` + timeout 으로** (스크립트 안에서 위 4개 exec → build·grow·export).
- **Studio** `Workspace.Pharmacy` (그룹 에셋 2차 **76805008648155** — 1차 73023145413904 은 안 씀, 메시 24개를 같은 이름 메시의 재질·SA·TextureID 그대로 옮겨 바꿈, PackageLink 없음). 충돌은 63개 그대로 + 창고 북쪽 선반 2개 크기 (5, 8.28, 2) 로 고침. CFrame = 원점 (−402, 0.45, −80) + `Pharmacy_centers.json`. 재질: ext = 병원 `HospitalMain_Rubble` SA(시청 돔 콘크리트, 맵 상가와 같은 것) 복사, trim = `HospitalMain_F5_trim` SA, plaster/floor/ceil/roof = 병원 F1/F5 SA, sign/blade/prod = TextureID 111303457580673 (2차, 한글 뺌) / 95742971076450 / 103101156001680 (2차, 약 상자 이름 영어), 나머지 기본 재질+색. 충돌 `Pharmacy.Collision` 63 (격자 상자 + 깎은 벽 3 (Y 45°) + 소품 + 온전한 창). 블록아웃은 `ServerStorage.Blockouts` 로 옮김.
  - 길 찾기: 보도 → 진열대 사이·계산대 뒤·남쪽 통로, 안 → 창고 → 뒷문 → 진입로, 보도 → 병원 경사로, 천막 → 경사로 성공. "보도 → 창고 (−410, −92)" 는 목표점이 상자 더미 충돌 속이라 실패(경로 문제 아님).
  - 확인 캡처: 바깥(간판 "약국" 보임, 셔터·깨진 창), 안(진열대·약장·계산대·바닥 약 상자·천장 텍스) 좋음. 바깥벽 SA 가 어둡게 보임 — 사용자 의견 받을 것.
- 조사: 자리 표시 `[보조] 약국` (−414, −72) 56×40 은 진입로 동쪽 팔 ArmE (x −438..−424) 를 침범. 빈 보도 = ArmE 동쪽 x −424 ~ 옆길 연석 x −365, 병원 정면 z −110 ~ 큰길 연석 z −40 (윗면 ≈0.45). 병원 바깥 잔해 경사로 = 중심 (−388.7, 8.7, −135), 폭 24 (z −147..−123), 땅 쪽 끝 x ≈ −370 → **동쪽 x −383..−365 띠를 경사로 가는 길로 비움.**
- 결정(사용자): **1층 길모퉁이 약국** · **약탈당함** (건물은 서 있음, 진열창 깨짐, 셔터 반쯤 내려와 찌그러짐, 진열대 넘어짐, 약 상자 흩어짐, 약장 문 열림).
- **블록아웃** `Workspace.Pharmacy_Blockout` (회색 Part 49, 충돌 있음, place 저장 안 함). 자리 표시는 투명으로 숨김.
  - 바닥 x −421..−383, z −100..−60, 윗면 0.75 (보도보다 0.3 높음), 천장(지붕 밑) 16.75, 지붕 1 + 난간 2.
  - 남동 모서리 45° 깎음 (−391,−60)→(−383,−68), 가운데 출입문 폭 7·높이 9.25. 남쪽 진열창 x −418..−411, −408..−396 / 동쪽 창 z −96..−88, −84..−72 (창턱 3, 위 11). 북쪽 벽 막힘(병원 정면과 10 떨어짐). 서쪽 벽 뒷문 z −95..−91 (진입로 쪽).
  - 안: 창고 x −420..−404, z −99..−84 (문 동쪽 벽 z −95..−91, 뒷문과 이어짐). 계산대 L자 (z −84..−82, x −402..−390 + x −392..−390 z −90..−84), 뒤 약장 선반 북쪽·동쪽 벽. 판매대 진열대 2줄(높이 6, 통로 7) + 넘어진 진열대 1 + 서쪽 벽 선반 + 상자 더미 2. 간판 띠 남·동 (y 12..15, 초록), 모서리 십자 돌출 간판, 남쪽 큰 창 반쯤 내려온 셔터(y 6..11).
  - 검사: 다른 모델과 겹침 0 (보도 맞닿음만). 길 찾기(반지름 1.5, 점프 없음) 성공: 보도 → 진열대 사이, 보도 → 계산대 뒤, 안 → 창고 → 뒷문 → 진입로, 보도 → 창고, 보도 → 병원 경사로 아래, 천막 → 경사로.

## 0-8. 응급 의료 천막 (2026-12-08, **완성 — place 저장 버전 135**)
- **Studio** `Workspace.MedTent` (그룹 에셋 **123154617035593**, PackageLink 지움). 메시마다 CFrame = 원점 (−637, 0.45, −72.5) + `exports/MedTent_centers.json`, 회전 없음, 메시 충돌 전부 끔.
  - 재질: 천 A·B·통로·모래주머니 = 광장 `ReliefTent_canvas` SA 복사 (직접 만든 canvas 텍스처는 올렸지만 Studio 에서 4 스터드마다 얼룩 반복이 보여 안 씀), 뼈대 = `ReliefTent_metal` SA 복사, 십자 = MeshPart **TextureID** 92543989473872 + 색 (205,200,186) (SurfaceAppearance 로는 안 보였음), 소품 = 병원 Props 와 같은 기본 재질+색 (olive Metal, cot Fabric, tank/red SmoothPlastic, Rope Fabric 추가), 덩굴 잎 TextureID 77669247244330 / 줄기 Wood + Tree_Bark.
  - 충돌 `MedTent.Collision`: 소품 상자 `PropBox` 28 (`MedTent_cols.txt`) + 블록아웃의 천·옆벽·끝벽·무너진 천·통로 지붕·기둥 Part 88 복사(`Shell_*`, 투명). 뼈대는 충돌 없음.
  - 블록아웃은 `ServerStorage.Blockouts.MedTent_Blockout` 으로 옮김. 자리 표시 `[보조] 응급 의료 천막` 지움.
  - 길 찾기(반지름 1.5, 점프 없음) 7개 성공: 남쪽 보도 → A 북쪽 끝(A 안 곧게), A → 통로 → B (z −80..−77, 통로로 지남), 본관 앞 → A·B 북문, B → 남쪽 보도, 남쪽 보도 → 진입로 옆, A 안 남→북. **플레이 테스트 안 함.**
  - 확인 캡처: 바깥·A 안 — 침대·칸막이·등 보임, 십자 보임. 남은 것: B 찢어진 자리 젖혀진 천 조각이 하늘색으로 밝게 보임(작음, 다음에 볼 것).
  - Blender 검사: 천 ↔ 뼈대·소품 BVH 겹침 0. `check_coplanar(["MedTent"])` SAME 은 소품 안 작은 면(넓이 ≤0.06, 같은 재질 metal/olive), HIDDEN 은 줄 1 (0.06).
- **Blender** `scripts/medtent_build.py` — 재현: hospital_props·map_overgrowth·coplanar_check·medtent_build 순서로 exec → `build_medtent(12)` → `grow_medtent2(81, 9)` → `export_medtent()` (`exports/MedTent.fbx`·`_centers.json`·`_cols.txt`). 45.6k 삼각형(천 A 14.9k, B 13.5k, 뼈대 9.1k, 소품), 덩굴 잎 474. 소품 충돌 상자 28 (천막 껍데기 충돌은 블록아웃 Part 를 씀). 텍스처 `scripts/medtent_textures.py` (canvas 올리브 천 8×8 스터드, cross 빨간 십자 알파) → `exports/textures/medtent/`. **아직 Studio 에 안 넣음.**
- **블록아웃** `Workspace.MedTent_Blockout` (회색 Part 302, 충돌 있음, **place 저장 안 함**). 바닥 y 0.45(보도 윗면). 아치 = 옆벽 높이 3 + 반지름 12 반원(8 조각, 꼭대기 y 15.45), 뼈대 5.5 간격. 자리 표시 `[보조] 응급 의료 천막` 은 투명으로 숨김.
  - `TentA_Standing` cx −656 (x −668..−644), z −100..−45. 북쪽 끝 문 8×8, 남쪽 끝 입구 10×8, 동쪽 통로 문 z −80..−66 (옆벽 + 아래 아치 2조각 뺌, 높이 약 11).
  - `TentB_Collapsed` cx −618 (x −630..−606). z −100..−66 서 있음(북쪽 문 8×8, 서쪽 통로 문 z −80..−66), z −66..−47 무너짐 = 꼭대기에서 땅까지 처진 천 판 + 양옆 흘러내린 천 + 꺾인 뼈대 6.
  - `Passage` x −644..−630, z −80..−66, 덮개 y ≈10 + 기둥 4.
  - `Props`: 간이침대 A 13 / B 5 (벽쪽 2.6×6.5), 칸막이 천 2(A, 충돌 없앨 것), 선반 2(북쪽 끝 구석), 상자, 수술대(B 동쪽 벽, 가운데 비움), 바깥 발전기·물탱크(통로 북쪽), 모래주머니 3(남쪽 보도·진입로 옆), 들것 더미(통로 남쪽).
  - 검사: 다른 모델과 겹침 = 보도 윗면 맞닿음만. 길 찾기(반지름 1.5, 점프 없음) 성공: 남쪽 보도 → A 북쪽 끝, A → 통로 → B, 본관 앞 → A·B 북문, B → 무너진 천 가장자리, B → 남쪽 보도, 남쪽 보도 → 진입로 서팔 옆. (가운데 수술대가 B 안을 막아서 벽쪽으로 옮김.)
- 조사: 자리 표시 `[보조] 응급 의료 천막` (−655, −72) 110×45 는 서쪽 큰길(Road x −726..−674)을 37 침범. 실제 빈 보도 = 서쪽 연석 x −673.5 ~ 진입로 서쪽 팔 ArmW (x −600..−586), 본관 정면 z −110 ~ 큰길 연석 z −39.5 → 약 70×68. 보도 윗면 ≈0.45. 큰길 위 세단(−646, −33)은 길 위라 안 걸림.
- 결정(사용자): **보도 안에 맞춤** (x −672..−602, z −108..−42, 길은 그대로) · **아치형 야전병원 천막 2동** (각 약 24×55, 나란히 + 사이 덮개 통로, 안에 들어가 싸울 수 있게, 간이침대·칸막이·약 상자) · **한 동은 서 있지만 찢어지고 처짐, 다른 동은 뼈대 일부가 꺾여 천이 땅까지 내려앉음 (들어갈 수 있는 곳은 남김)**.
- 재질: 광장 구호 캠프 `PlazaDressing.Camp.ReliefTent` 와 같은 SA — 천 138422372252634, 금속 80247272746742 (맵 결 맞추기). 모래주머니도 같은 천 SA. 덩굴은 `map_overgrowth.Grower` 만.
- 규칙: 정문(lx 122..138 → 월드 x −544..−528)과는 멀어서 상관없음. ArmW 진입로·연석 안 막기, 메시 겹침 `check_coplanar` 0, 소품 전투 규칙(병원 본관과 같음).

## 0-7. 병원 앞 응급 차양 + 구급차 2대 (2026-12-08, 완성 — **place 저장 버전 132**)
- **place 저장 버전 122** = 병원 본관 완성 상태 (아래 0-6 의 "place 저장 안 함" 들은 이 저장으로 해결됨).
- 순서 결정(사용자): 병원 앞 보조 건물 3개 중 **응급 차양 + 구급차** 먼저 → 다음 응급 의료 천막, 약국.
- 차양 상태(사용자): **멀쩡함 + 낡음** (뼈대 온전, 녹·물 자국·떨어진 천장판, 지붕 위로는 못 올라감).
- 차양 동쪽(사용자): **응급실까지 덮고 위에 떨어진 덩어리** — 정문(lx 122..138, 월드 x −544..−528)~응급실(lx 204..216, 월드 x −462..−450)을 한 차양으로, 동쪽 끝 지붕 위에 무너진 3·4층(COLL lx 196..260)에서 떨어진 콘크리트 덩어리·철근, 천장판 한두 장 빠짐.
- 구급차(사용자): **2대** — 1대는 응급실 입구 앞에 뒷문 열린 채(들것 반쯤 나옴), 1대는 차양 기둥에 들이받고 기울어짐. 맵 차 키트 재질(`Car_PaintDusty` MV, Rubber + `Car_TireOld`), 예전 11부품·1.3k 삼각형보다 훨씬 자세히, 비율 27×11.6×9.6.
- 조사(2026-12-08): 본관 정면 = 월드 z −110 (월드 x = lx−666, z = −110−디자인z, y = 디자인y+0.5). 정문 위 작은 차양 lx 112..148, 바깥 10, y 13..15 + 기둥 2. 층 띠 y 15.4..16.6, 2층 창 아래 띠 y 20.4. 빨간 십자는 4층(y 50~62) → 안 가림. 앞마당은 보도 한 판(윗면 ≈0.45, 연석 z −40) — 옛 진입로·화단 없음 → 진입로(연석 끊김)도 이번에 만듦. `HospitalFront` 에 남은 옛 조각(ApronE, 떠 있는 GrassTuft, 포트홀) 정리 필요.
- 규칙: 덩굴은 `map_overgrowth.Grower` 만, `check_coplanar(["HospitalMain", 차양])` 로 벽 이음 확인, 정문·응급실 문 앞(문 폭+2 × 6) 비움.
- **만듦 (2026-12-08, place 저장 안 함 — 사용자 확인 후 저장)** `Workspace.HospitalFront` 안:
  - `HospitalCanopy2` — Blender `scripts/hospital_canopy2_build.py` (`build_canopy2()` 다음 `grow_canopy2()`; 먼저 hospital_main_build·hospital_main_detail·map_overgrowth exec). 본관처럼 칸 격자. lx 100..226 × lz 0..−36 (월드 x −566..−440, z −110..−74), 판 y 12.9..15.2(밑 높이 월드 13.4), 앞·옆 보 y 12.2..16.4 + 머리띠·물끊기 띠, 위로 솟은 보 3, 기둥 5 (lx 101.5/132.5/163/194/224.5, lz −34.4) + 받침·머리, 홈통 2, 꺼진 매립등 2줄. 정문 위 옛 작은 차양은 판 속에 묻힘. 응급실 쪽 앞 보에 바탕판 + 빨간 십자 + 빨간 띠, 동쪽 옆 보에도 십자. 천장 텍스(HM_ceil) 는 16 칸마다 4 스터드 단위 UV 엇갈림(반복 안 보임). 동쪽 끝 지붕 위 떨어진 덩어리 16 + 벽에 기댄 바닥판 조각 + 철근, 매달린 천장판 2·땅에 떨어진 것 4. 덩굴·이끼(병원 옥상 이끼 아틀라스 UV) — 덩굴·이끼 메시만 2차 수정본(아래). 그룹 에셋 **86384797145995** (첫 판 72075583023129 은 안 씀). 재질은 HospitalMain 메시에서 복사(ext←F1_ext, trim←F1_trim, roof←F5_roof, ceil·Panel←F1_ceil, metal←F1_metal, sign←F4_sign, Rubble/Rebar←HospitalMain_Rubble/Rebar, 덩굴·이끼←HospitalMain_C_*), 등 SmoothPlastic (196,192,176). 위치 = 원점(−536, 0.5, −175) + `exports/HospitalCanopy2_centers.json`. RenderFidelity 는 Automatic (잠깐 Precise 로 했다가 되돌림).
  - `Ambulance2_Open` (그룹 에셋 **100346780210040**) 피벗 (−483, 0.55, −92) 회전 없음(앞 = 서쪽), 차선 위 정문~응급실 사이, 뒷문 두 짝·오른쪽(병원 쪽) 옆문 열림, 뒤 동쪽 땅에 들것 넘어짐(응급실 문 앞 비움). 안에 수납장·벤치·천장등.
  - `Ambulance2_Crashed` (그룹 에셋 **85552028500796**, 첫 판 78233017688090 은 안 씀) 기둥 lx 163 (월드 −503, −75.6) 을 오른쪽 앞으로 들이받음 (앞 0.6~0.7 이 기둥에 박힘). 앞 찌그러짐·보닛 들림·오른쪽 범퍼 늘어짐·앞유리 깨짐(투명 0.5)·왼쪽 앞바퀴 펑크 0.3 + 대각선 오른쪽 뒷바퀴 0.25 처짐(한 바퀴만 펑크면 강체라 네 바퀴가 다 안 닿음) → 네 바퀴 땅과 차이 ≤0.02. 피벗(WorldPivot) = `hospital_canopy2_build.py` 의 `CRASHED_PIVOT` (= CFrame(−504.2, 0.45, −75.6)·Y 205°·(11.3, 0, 1.2)·(0, 0.079, 0)·X 1.8°·Z 1.0°). Blender 에서 `place_crashed()` 로 같은 자리에 놓음.
  - 구급차 = `scripts/ambulance2_build.py` (`build_ambulances2()`, 먼저 hospital_main_build exec). 환자칸·문은 칸 격자(띠·십자·문 홈·오목한 창이 벽 면 자체), 운전석 = 옆 윤곽 몸통 + 위가 좁아지는 유리 상자, 바퀴(트레드·휠·허브·너트 6, 뒤 겹바퀴), 경광등 바 6칸, 거울·계단·흙받이. 5.1k / 4.7k 삼각형. 재질 이름별: Paint·Stripe SmoothPlastic + MV **Car_PaintDusty2** (맵 차 72개와 같음 — Car_PaintDusty 는 금속처럼 은색으로 보여서 안 씀), Paint (214,210,200), Stripe (150,40,34), Trim (38,38,40), Glass 투명 0.2, 등류 Glass, Tire Rubber + Car_TireOld, Hub/Metal Metal, Interior Fabric, Floor SmoothPlastic.
  - 진입로 `HospitalFront.Driveway`: 아스팔트(MV Road_AsphaltOld1, 큰길 색) 윗면 0.55 — 차선 x −600..−424 × z −99..−79, 서쪽 팔 x −600..−586, 동쪽 팔 x −438..−424 (z −79..−40.5), 연석 끊은 자리 쐐기 2. 큰길 연석(x −673..−365, z −40) 을 3 조각으로 나눔. 끊은 자리 길 소품(풀·배수구 쓰레기) 7개 지움. 옛 `HospitalFront` 조각(ApronE·떠 있던 풀 18·포트홀) 지움.
  - 충돌 `HospitalFront.Collision` 21: 기둥 5 + 받침 5, 차양 통 상자, 열린 구급차 9(운전석·바닥·지붕·양옆 벽(옆문 자리 비움)·칸막이·수납장·벤치 → 안에 들어갈 수 있음), 찌그러진 차 1.
  - 검사: `check_coplanar(["HospitalMain","HospitalCanopy2"])` 차양 관련 0, 구급차 각각 SAME 0 / HIDDEN 0. BVH 로 차양 ↔ 구급차 겹침: 열린 차 0, 찌그러진 차는 기둥 충돌 부분만(의도). 본관 앞벽 덩굴 A·B 가 차양 판을 뚫던 것 → `cut_hospital_ivy()` 로 차양 판·보·기둥과 겹치거나 속에 든 면 지움(잎 −76/−85, 줄기 −60/−50).
  - **덩굴 겹침 2차 수정 (2026-12-08)**: 재현 순서 = Blender 에서 `build_hospital(11)`·`build_detail(5)` → (hospital_main_build exec 후) ambulance2_build `build("Ambulance2_Crashed","crashed")` → hospital_main_build·detail·map_overgrowth·canopy2 다시 exec → `build_canopy2(31)` → `place_crashed()` → `grow_canopy2(57)` (찌그러진 차를 표면에 넣어 키우고, 본관 메시·차와 겹치거나 속에 든 잎·줄기·이끼 원판 지움: 잎 −2, 줄기 −5, 이끼 1판) → `cut_hospital_ivy()`. ⚠ 스크립트마다 `UVS`·`Kit` 등 같은 이름을 다시 정의하므로 **빌드 바로 앞에 그 스크립트를 exec** (ambulance2 는 hospital_main_build 의 `_runs` 를 씀). 덩굴·이끼 7 메시(차양 3 + 본관 A·B 4)만 그룹 에셋 **70999709148443** (`exports/HospitalIvyFix.fbx`) 으로 올려 `ApplyMesh` 로 교체(재질 그대로, 차양 것은 원점+새 중심, 본관 것은 크기·중심 그대로). 열린 구급차와도 BVH 겹침 0. 차양 덩굴·이끼 새 중심(원점 기준): IvyLeaves (32.9779, 7.9162, 92.8035), IvyStems (32.9526, 7.8835, 95.5105), Moss (33.7159, 15.24, 82.0448). 본관 A·B 덩굴 중 차양 판 속에 중심이 든 면 0 확인. ⚠ `ApplyMesh` 는 잎의 **TextureID 를 지움** → 77669247244330 다시 넣음 (이끼 SurfaceAppearance·재질·DoubleSided 는 그대로). PackageLink 없음.
  - Blender 가 한 번 멈춰 꺼짐(180초 응답 없음) → 다시 켬. 장면은 위 순서로 다시 만들 수 있음.
  - ⚠ `insert_asset` 은 모델을 카메라 쪽으로 돌려서 넣음(이번엔 Y −19°) → 메시마다 **CFrame 통째로** 다시 넣을 것 (Position 만 바꾸면 돌아간 채로 남음 — 차양이 뒤집혀 보였던 원인).
  - 확인 캡처: 앞·옆·충돌 자리 — 깜빡임 없음, 십자·띠 보임. 위치 표시 `[보조] 응급 차양 + 구급차` 지움. **플레이 테스트 안 함.**
  - 다음: 응급 의료 천막 (−655, −72), 약국 (−414, −72).

## 0-6. 빈자리 다시 채우기 기획 (2026-12-08, **배치 확정** — 다음: 병원 본관부터 하나씩 결정 → 블록아웃 → Blender)
- **사용자가 일부러 지운 것 (2026-12-08 확인)**: 병원 본관(옹벽·계단·YardGround 만 남음), 아파트 ApartmentsW, E블록, 주유소, 병원 차양·구급차 2대, 상가 줄 ShopRow 모델. 아래 1장 표·칸 지도는 지우기 전 기록 — **새 기획은 지금 맵을 다시 조사해서** 할 것. 남은 것: 성당, 소방서, 고가도로(x 500..540, z −369..−39), 시청·백화점·광장 건물·PG/PS/CC, 남쪽 띠 차·나무.
- 필수 메인 건물 4채 = 이미 디자인한 몬스터의 집. **안에서 싸우므로 크게** (층 높이 16): 병원↔병동 환자(WardPatient), 카페↔화상 입은 바리스타(ScaldedBarista), 마트↔창고 거한(StockroomBrute), 사무실↔야근 망자(OvertimeHusk — `Assets.Enemies` 에 아직 모델 없음).
- **보스 자리 = PG_Building (사용자 결정)**. **옥상 데크에서 싸움 (사용자 확인 2026-12-08)** — x 120..300, z −265..−155, 바닥 y 36.5, 약 180×110. PG 데크 층: y 12·24(언덕 쪽 바닥)·36(옥상).
- 작업 방식(사용자 2026-12-08): **선택사항·질문이 있으면 계속 물어볼 것.**
- **이끼·덩굴 통일 (사용자 2026-12-08)**: 새 건물 전부 맵 기존 건물과 같은 것만 — 조사 결과 시청·PG·PS·CC·소방서·성당·영묘·버스 등 전부 같은 세트: 잎 `*_IvyLeaves` TextureID 77669247244330 (Plastic), 이끼 `*_Moss` SA 88648852029370, 줄기 `*_IvyStems` Wood + MV Tree_Bark (149,140,130). → Blender `scripts/map_overgrowth.py` 의 `Grower` 로만 만든다 (`OvergrowthTool`·`ShopRoadKit` 숲 소품 쓰지 않음).
- 작업 방식 추가(사용자 2026-12-08): **추천이 확실하면 추천대로 만들고 보고, 애매한 것만 질문.**
- 병원 본관 결정: **일부만 무너짐** — **남동 모서리(로터리 쪽) 3~4층 + 지붕**이 무너지고 잔해 경사로가 바깥 → 2층.
- **병원 본관 블록아웃** `Workspace.HospitalMain_Blockout` (부품 약 1,000, 회색 Part, 충돌 있음, place 저장 안 함). 로컬 원점 = 월드 (−666, 0.5, −110), lx 동쪽 +, lz 북쪽(월드 −z) +. 260×130, 층 높이 16 × 4층, 지붕 y 64(+난간 3).
  - 평면(층마다 같음): 앞 방 lz 0..40 (폭 20, 창 쪽) · 앞 복도 lz 40..54 · 가운데 덩어리 lz 54..86 (서쪽 계단실 lx 14..40, 동쪽 계단실 lx 220..246, 가로 통로 lx 54..68·192..206, 간호사실 트임 lx 120..140, 고장 난 엘리베이터 통 lx 140..152) · 뒤 복도 lz 86..100 · 뒤 방 lz 100..130. 복도 두 줄이 양 끝(lx 0..14, 246..260)과 가로 통로로 이어져 **돌아 도는 동선**.
  - 1층: 앞쪽 lx 80..260 트임 = 로비(정문 lx 120..140) + 응급실(구급차 입구 lx 200..220), 뒷문 lx 120..140. 3층 뒤 방은 40 폭(수술실).
  - 계단: 한 층에 한 번 꺾지 않고 오르는 긴 경사(lz 56↔84, 층마다 방향 바뀜). 서쪽은 옥상까지, 동쪽은 4층까지.
  - 무너짐: lx 200..260, lz 0..50 의 3·4층 바닥·지붕·바깥벽 없음, 3층 높이에 들쭉날쭉한 벽 남김 + 2층 위 잔해 10. 동쪽 2층 벽 lz 0..40 깨짐 → **잔해 경사로**(폭 30, 월드 x −370 → −406, z −135, 땅 → 2층). 경사로 끝을 병원 부지 동쪽 옹벽(x −365)에 안 닿게 줄임.
  - 겹침: 월드 구조물과 없음. 위치 표시 `[메인] 병원 본관` 은 투명으로 숨김.
- **병원 본관 Blender 완성 → Studio 배치 (2026-12-08)** `Workspace.HospitalMain` (그룹 에셋 **131732159853104**, 블록아웃은 지움, **place 저장 안 함 — 사용자 확인 후 저장**).
  - 사용자 지시: "메시가 겹치거나 딱 붙어 어색하게 보이지 않게 Blender 에서부터 확인". → **칸(격자) 방식**으로 새로 만듦: 상자 더하기/빼기 → 칸 채움 배열 → 찬 칸과 빈 칸 경계면만 면으로 냄 ⇒ 안쪽 면·같은 평면에 붙은 면이 구조상 생길 수 없음. 같은 방향 면은 길게 합치고, T자 이음은 점을 넣어 메움(틈 없음).
  - 생성: `scripts/hospital_main_build.py` (`build_hospital(seed=11)`, 껍데기 27 객체 약 29.1k 삼각형, `colliders()`), `scripts/hospital_main_detail.py` (`build_detail(seed=5)` 잔해·떨어진 3층 슬래브 경사로·철근). 덩굴은 `map_overgrowth.Grower` 두 번(A seed 41 이끼 있음, B seed 77 이끼 없음 — 이끼 두 겹 겹침 방지).
  - 검사: `scripts/coplanar_check.py` `check_coplanar(["HospitalMain"])` → SAME(깜빡임) 0 / HIDDEN(붙은 면) 0. 땅 위 열린 모서리 0(물샐틈없음). 잔해·철근은 비스듬히 박힘만 있음(깜빡임 없음). `overlap_check.py` 는 열린 격자면에서 거짓 경보가 나니 이 모델엔 안 씀. 이 PC Blender 는 look·Workbench 가 빈 그림 → `scripts/hm_shot.py` (Cycles CPU)로 확인.
  - 바뀐 점(추천대로 정함): 복도 폭 14 → **16**. 침대·커튼·책상 등 안 소품과 유리 조각은 **다음 단계**.
  - 좌표: 모델 원점 월드 (−536, 0.5, −175), 회전 없음. Roblox 로컬 = (lx−130, ly, 65−lz), Blender = (−x, z, y).
  - 재질(맵 것만): `_ext`·`_roof`·`Rubble` = 시청 CH_Dome SA, `_trim` = CH_Trim SA, `_floor` = PS_floor SA, `_plaster` = Concrete + MV Town_Plaster (196,190,176), `_metal` Metal (70,72,74), `_sign` 빨간 십자 SmoothPlastic (140,44,38), `Rebar` 녹 Metal. 덩굴·이끼·줄기는 CityHall/성당 것과 같은 설정.
  - 충돌: 메시는 전부 CanCollide 꺼짐. `HospitalMain.Collision` 투명 Part 759 (상자 750 + 계단 경사 7 + 바깥 잔해 경사로·슬래브 경사로 2). 자료 `exports/HospitalMain_cols.txt` (Blender `colliders()` 로 다시 만들 수 있음).
  - Studio 확인 화면: 깜빡임·틈 안 보임. **플레이 테스트 통과 (2026-12-08)**: 바깥 잔해 경사로 → 2층, 떨어진 슬래브 → 3층, 서쪽 계단 1층 → 옥상, 동쪽 계단 1층 → 4층 모두 자동 이동으로 올라감.
  - **덩굴 추가 (사용자 "적당한 선에서 늘려줘")**: `Grower("HospitalMain_C", col, 123)` — 이끼 겹침 막으려고 A_Moss 원판(11점씩 중심+테)을 `g.mosses` 에 먼저 넣음. ivy_walls(16,(10,30)) · ivy_walls(10,(4,12),z_start=(32.5,33.5)) · ivy_hang(10,(63.5,65.5),(4,12)) · ivy_hang(8,(31.5,32.5),(2,6)) · moss_tops(40). 잎 2,262 추가(전체 5,340 → 7,602, 약 +40%). 따로 올린 그룹 에셋 **122023879357785** (`HospitalMain_Ivy2`) → 3개 MeshPart 를 `HospitalMain` 안으로 옮김. 위치 = 원점 + Blender 경계 중심 (−bx, bz, by) (B 잎으로 맞는지 확인함), 재질은 A 것 복사.
  - **덩굴 시청 결로 다시 (2026-12-09, 사용자 "city hall 덩굴을 분석해서 그런 분위기가 100% 일치하도록")** — ⚠ 위 A·B·C 덩굴(잎·줄기 6개)을 **대체** (옥상 이끼 A_Moss·C_Moss 는 그대로):
    - 시청 `CH_IvyLeaves0~5`(메시 크기 0.0901 배 보정) 분석: 같은 육각 잎·아틀라스, 잎 변 1.32, |노멀 y| 0.53, 줄기 마디 1.55, 잎 약 2.4만 / 168×96 높이 72, 6 스터드 칸당 평균 20.3·가운데 10·상위10% 49, 땅 2.5 아래 14%, 넓은 덩어리 + 층 띠 따라 가로로 걸친 줄 + 기둥 감기 + 벽 밑 덤불 + 땅 이끼.
    - `scripts/hospital_ivy_ch.py` `grow_hospital_ch(201)` → `ivy_stats()` → `export_hospital_ivy()` (`exports/HospitalMain_IvyCH.fbx`·`_centers.json`). 재현: hospital_main_build exec → build_hospital(11) → hospital_main_detail exec → build_detail(5) → map_overgrowth exec → 이 파일 exec. 구성: 큰 덩어리 9 · 모서리 4 · 필라스터 감기 · 층 띠/처마 가로 줄(늘어짐 35%) · 무작위 늘어짐 75 · 낱줄 75 · 벽 밑 덤불 105 · 땅 이끼 70 (임시 땅 판, 병원 이끼 아틀라스 UV). 줄은 S 자로 흔들리며 7% 확률로 옆 가지. 차양 판·기둥·문 앞(`NOGO`)엔 잎·줄기 없음, 차양 밑 땅엔 덤불·이끼 없음.
    - 결과 수치 (시청 대비): 잎 **약 2.78만**, 잎 변 1.31 (1.32), |Ny| 0.55 (0.53), 칸당 19.6·11·50 (20.3·10·49), 땅 가까이 11% (14%). 삼각형 잎 11.1만 + 줄기 4.3만 (무거움 — 느리면 `LPS_SCALE`·`branch_p` 를 줄일 것).
    - 중간판: 처음엔 곧은 세로 줄만이라 기둥처럼 보임 → 흔들림·옆 가지·가로 줄 늘림. 1판 에셋 112623080179594 은 안 씀.
    - Studio: 그룹 에셋 **104839549508872** → `HospitalMain_I1~I7_IvyLeaves/_IvyStems` + `HospitalMain_G_Moss` (15 메시, 위치 = 원점 (−536, 0.5, −175) + 중심). 옛 A·B·C 잎·줄기 6개는 **`ServerStorage.HospitalIvy_Old`** (재질 원본: 잎 TextureID 77669247244330, 줄기 Wood + Tree_Bark, 줄기 CastShadow 켬 — 시청과 같게). 땅 이끼는 `HospitalMain_A_Moss` 의 SA(이끼 아틀라스, Transparency) 복사.
    - 확인 캡처: 서쪽 모서리·정면 — 넓게 번진 덩어리, 띠 따라 걸친 줄, 벽 밑 덤불. **place 저장 안 함.**
  - **병원 전용 텍스처 + 안 소품 (2026-12-08, 사용자 "소품 다 만들고 병원 전용 텍스처도 만들어서 퀄리티를 높여줘, 너무 단순해")**
    - 텍스처: `scripts/hospital_textures.py` (명령줄 python, `python scripts/hospital_textures.py [wall ceil floor ext roof]` → `exports/textures/hospital/*_{Color,Normal,Roughness}.png`, 1024, 이음매 없음). 벽 = 걸레받이(높이 1~1.5)·청록 아래 페인트(~5.2)·띠·크림 위, 물 흐른 자국·벗겨짐·곰팡이·금. 천장 = 2×4 텍스 + T바, 얼룩, 빠진 칸 2·깨진 칸 2. 바닥 = 2×2 비닐 타일(크림 + 초록 섞임), 깨진 모서리·때. 바깥 = 20×16 (창 한 칸) 흰 미장, 창 밑 빗물 자국·줄눈·떨어진 곳. 지붕 = 방수 시트 이음·덧댐·물웅덩이 자국. 그룹 소유 업로드, ID 는 `exports/texture_ids.json` "HospitalMain".
    - **옥상 이끼 원판 → 자연스러운 덩어리 완료 (2026-12-08)**: `scripts/hospital_moss_uv.py` (Blender 에서 `exports/HospitalMain.fbx`·`HospitalMain_Ivy2.fbx` 를 불러 Moss 객체만 UV 바꿈 → `exports/HospitalMain_Moss2.fbx`, 그룹 에셋 **127493153208441**). 크기가 같아 Studio 두 Moss MeshPart 에 `ApplyMesh` 만 함(위치 그대로), SA = 이끼 아틀라스 3장(`texture_ids.json` moss_*), AlphaMode **Transparency**. 확인 캡처: 원 테두리 안 보이고 덩어리 모양. **place 저장 안 함.** 아래는 당시 기록.
    - (기록) 옥상 이끼 원판(동그라미) 자연스럽게 — 원인: `moss_tops` 가 10각 원판 + 공용 이끼 SA(88648852029370, 알파 없음, AlphaMode Overlay)라 원 테두리가 그대로 보임. 새 `hospital_textures.py moss()` → `exports/textures/hospital/moss_*.png` (2×2 아틀라스, 들쭉날쭉한 덩어리 + 알파, 원판 UV 반지름 = 칸의 0.44 → 칸 가운데 (0.25/0.75) 기준 반지름 0.22 안에 들어감). **남은 일**: Blender 에서 `HospitalMain_A_Moss`(원판 60)·`HospitalMain_C_Moss`(40) UV 를 원판(연결 덩어리)마다 uv' = 칸중심 + 회전(θ)·뒤집기·(uv−0.5)×0.5 로 바꿔 내보내기 → 텍스처 3장 그룹 업로드 → Studio 두 Moss MeshPart 교체, SA AlphaMode=**Transparency**, 화면 확인. 원판 모양(위치·높이 +0.04)은 그대로라 겹침 검사 결과 같음.
    - **지붕 반복 고침** (사용자 "옥상 텍스처 반복이 티 남, 바닥은 반복돼도 티 안 남"): 지붕 타일 16 → **32×32 스터드** (Roblox 는 1024 넘는 이미지를 줄이므로 한 장 크게는 안 함). 바닥처럼 규칙 구조로 다시 그림 — 4 스터드 폭 방수 시트 띠(띠마다 톤 조금씩, 끝 겹침 자리 엇갈림), 큰 웅덩이·눈에 띄는 덧댐은 빼고 작은 젖은 자국·옅은 덧댐 3개만. `hospital_main_build.py` UVS `HM_roof` (32, 32) → 지붕 메시만 다시 내보냄 `exports/HospitalMain_Roof3.fbx` (그룹 에셋 **139719978097663**, 중심 그대로 (0, 65, 0)) → Studio `HospitalMain_F5_roof` 교체. 확인 캡처: 반복 안 보임. (옥상 이끼 원판은 위 항목에서 이끼 아틀라스로 고침.)
    - 벽은 Studio 에서 보니 위쪽 회색 벗겨짐이 스티커처럼 보여서 위쪽(크림) 벗겨짐 줄이고 미장색을 크림 쪽으로, 금 색 연하게 → 다시 올림(`wall` 2판).
    - 껍데기 다시 굽기: `hospital_main_build.py` 에 `HM_ceil`(천장 = 아래 보는 미장 면) 재질 추가, UV 크기 재질별 (su, sv) (바깥 20×16, 나머지 16). 벽 UV v = 높이/16 을 층마다 맞춤 → 걸레받이가 늘 바닥에. `build_hospital` 은 `HospitalMain_F*` 만 지움(덩굴·잔해 유지). 31 객체 29.1k 삼각형. 그룹 에셋 **102160224704083** (Shell2).
    - 소품: `scripts/hospital_props.py` `build_props(seed=7)` → 컬렉션 `HospitalProps` (층×재질 47 객체, 소품 533개, 80.9k 삼각형). 병실(침대·협탁·링거대·커튼), 진료실·사무실(책상·의자·모니터·서류장), 수술실·창고·검사실(수술대·선반·카트·상자), 간호사실·기록실·린넨실, 로비(대기 의자 줄·접수대·휠체어·응급 칸 들것+커튼), 복도(휠체어·들것·카트), 바닥 종이·깨진 타일·유리 조각. 문 앞·복도 가운데는 비움(발자국 겹침 검사). 그룹 에셋 **111646710181561**.
    - 소품 재질은 Roblox 기본 재질 + 색 (metal/paint Metal, fabric/sheet/curtain Fabric, wood, dark/seat/paper SmoothPlastic, glass 0.35 투명, box Cardboard, tile Concrete). curtain·sheet·paper 양면, paper·tile·glass 는 CanQuery·그림자 끔. 따로 텍스처 안 만듦(작은 물체라 기본 재질이 충분, 텍스처 수 절약).
    - 겹침: `check_coplanar(["HospitalMain","HospitalProps"])` → HIDDEN 0, 껍데기와 맞닿은 면 0 (소품은 바닥에 0.03 박음). 남은 SAME 은 같은 색 천 매트리스 옆면끼리라 보이지 않음.
    - 충돌: 소품마다 AABB(높이 0.92배) 투명 Part `PropBox` 478개를 `HospitalMain.Collision` 에 (`exports/HospitalProps_cols.txt`). 종이·유리 조각은 충돌 없음.
    - Studio: `HospitalMain` 안 옛 `HospitalMain_F*` 지우고 Shell2 로 교체 + `HospitalMain.Props` 모델. 확인 캡처(병실·로비·바깥): 텍스처 방향 맞음(걸레받이 아래, 빗물 자국 창 밑으로), 깜빡임 없음. **플레이 이동 확인**: 로비 → 1층 병실·뒤쪽 사무실·동쪽 응급실, 계단 → 2층 병실 모두 도착. 전리품은 레이드 서비스가 뿌리므로 따로 안 놓음. **place 저장 안 함.**
  - **작은 방 합치기 + 방마다 다른 소품 (2026-12-08, 사용자 "작은 방 2~3개를 합쳐 크게, 방마다 똑같은 느낌 안 들게, 소품이 전투에 방해 안 되게")**
    - 껍데기: `hospital_main_build.py` `FRONT_WALLS`·`BACK_WALLS` 고정 표로 칸막이 40개 뺌 (rng 순서 그대로 → 바깥벽·창·무너짐·계단 부재가 예전과 완전히 같은 것 확인). 2층 이상 앞쪽 x ≥ 180(무너진 쪽·경사로 입구)은 그대로. 방문은 예전 것 전부 유지 + 3층 뒤 동쪽 끝 방 문 하나 추가(예전엔 문 없던 칸). 덩굴이 빠진 벽에 붙은 곳 없음 확인.
    - 바뀐 메시 13개만 다시 올림(층별 floor·ceil·plaster + F3_trim): 그룹 에셋 **91514694835325** (Shell3), 중심 `exports/HospitalMain_v3_centers.json`.
    - 방 테마 (앞 = 창 남쪽, 뒤 = 북쪽): 1층 앞 사무실·영상의학실(CT) / 뒤 약제실·영안실·물품 하역실(뒷문 통로 비움)·창고·검사실·직원 휴게실 · 2층 앞 다인 병실·물리치료실·직원 휴게실·창가 칸막이 병실 / 뒤 진료실·약제실·창고·뒤쪽 병실·검사실 · 3층 앞 중환자실·격리 병실·다인 병실·사무실 / 뒤 수술실·큰 수술실(수술대 2)·수술 준비실·수술실·뒤쪽 병실 · 4층 앞 회의실·원장실·생존자 은신처·창가 칸막이 병실 / 뒤 창고·사무실·직원 휴게실·린넨실·진료실·창고. 같은 테마도 좌우 뒤집기·rng 로 배치가 다름.
    - 소품: `hospital_props.py` — 새 소품 탁자·자판기·CT·영안실 냉장 칸·바닥 매트·평행봉·병풍·세면대·소파·린넨 선반·게시판/화이트보드. 테마별 함수 `r_*` + 남은 벽에 테마 소품 무리 `dress()`. 642개, 80.2k 삼각형(가장 큰 객체 10.2k), 그룹 에셋 **89177755036847** (Props 2판).
    - **전투 규칙**: 단단한 소품은 벽에 붙임, 방 가운데(앞 방 v 5~31 / 뒤 방 v 5~16.5)와 문 앞(문 폭+2 × 양쪽 6)은 충돌 있는 소품 금지, 키 큰 선반·사물함은 벽에만, 링거대·커튼·병풍·매트·게시판·책상 의자는 충돌 없음. 결과: 모든 방 빈 바닥 76% 이상, 가장 큰 빈 칸 16×32 이상(대부분 30×18 이상). `build_props()` 가 방마다 출력.
    - 겹침: `check_coplanar` HIDDEN 0. 재질이 다른 근접 면은 바닥 종이·유리 조각끼리 닿는 0.15 이하 조각만 남음.
    - Studio: 충돌 `Box` 41개 빼고 2개 더함(711), `PropBox` 513개로 교체, 계단·잔해 `Ramp` 9 그대로. 확인 캡처(물리치료실·영안실·중환자실·은신처) + 플레이 자동 이동: 로비 → 1층 사무실 구석, 영안실, 2층 물리치료실, 3층 큰 수술실, 4층 은신처 모두 도착. **place 저장 안 함.**
    - 남은 개선 후보: 생존자 은신처가 좀 휑함(매트가 납작해 잘 안 보임).
  - **바깥벽 금 없앰 + 방문 하나씩/큰 구멍 (2026-12-08, 사용자 "외관 벽 텍스처 균열 없애고, 한 방에 문 3개를 큰 구멍이나 하나만 뚫어서 변화, 하나는 어디는 오른쪽 어디는 왼쪽")**
    - 텍스처: `hospital_textures.py ext()` 금 그리기 지움(`cracks()` 호출은 rng 순서 때문에 남김) → `ext3` 3장 다시 올림(`texture_ids.json` ext3_*), Studio 바깥 메시 5개 SA 교체. 실내 바닥도 금 없앰(사용자 요청, `floor()` 같은 방식) → `floor2` 3장(`texture_ids.json` floor2_*), 층별 `HospitalMain_F*_floor` 5개 SA 교체, 되돌림 지점 "병원 바닥 균열 제거". 실내 벽도 금 없앰 → `wall3` 3장(`texture_ids.json` wall3_*), `HospitalMain_F*_plaster` 5개 SA 교체, 되돌림 지점 "병원 실내 벽 균열 제거". 이제 실내 텍스처엔 금 없음(지붕 `roof` 만 남음).
  - **벽 페인트 벗겨짐 반복 없앰 (2026-12-08, 사용자 "벽 페인트 벗겨진 게 너무 반복적" → 추천안 "그렇게 진행해")**
    - 원인: 벽 텍스처 한 장(16 스터드)에 큰 벗겨짐이 그려져 긴 복도에서 같은 덩어리가 줄지어 보였음.
    - 벽 텍스처 `wall` 4판: 큰 벗겨짐 뺌(물 자국·때·곰팡이·긁힘만, rng 순서 유지). `texture_ids.json` wall4_*.
    - 벽 평면별 UV 엇갈림: `hospital_main_build.py plaster_shift(ax, plane, sign)` — 세로 실내벽 평면마다 가로 시작 위치 0..1·좌우 뒤집기(같은 평면은 이어짐). 빌드 UV 루프에 들어가 있어 `build_hospital` 다시 돌려도 같음. 지금 씬은 `hospital_peel.py reuv_plaster()` 로 같은 규칙 적용.
    - 벗겨짐 조각: `hospital_textures.py peel()` 4×4 알파 아틀라스(칸 0~7 아래 청록 띠용 어두운 미장, 8~15 위 크림용 밝은 미장, 옛 페인트 층 띠 + 옅은 둘레 그늘). `scripts/hospital_peel.py build_peel(seed=2026)`: 벽 평면마다 상태 배수 m(0.3~2.0) → 아래 띠 L/45·m 개(사용자 "아래 초록 띠는 지금의 1/5 정도만" → 1747 → 361개, 30% 확률로 옆에 작은 조각), 위 L/13·m 개. 벽에서 0.04 띄움, 문·창 피함(면 안 검사), 조각끼리 안 겹침, 벽 앞 1.2 안에 소품 있으면 뺌(광선). 361 + 1322 = 1683 조각, 3.4k 삼각형, `check_coplanar` 결과 벽 면과의 의도된 0.04 외엔 없음.
    - 내보내기 `exports/HospitalMain_Peel.fbx` (plaster 5 + Peel) → 그룹 에셋 **98341083726576** (Peel5). Studio: `HospitalMain_F*_plaster` 5개 `ApplyMesh` + SA wall4, `HospitalMain.HospitalMain_Peel` MeshPart(충돌·쿼리·그림자 끔, SA AlphaMode Transparency, peel_*) 위치 = 원점 + (−0.0103, 32.8328, −0.0003). 되돌림 지점 "병원 벽 아래 띠 벗겨짐 1/5". 확인 캡처: 벽마다 무늬 다르고 반복 안 보임. **place 저장 안 함.**
    - 문: `hospital_main_build.py` `door_plan(k, side)` — 방(남은 칸막이 사이)마다 rng(7000+층*10+앞0/뒤1)로 L(왼쪽 끝)·R(오른쪽 끝)·M(가운데) 폭 10 문 하나, 또는 W 큰 구멍(14/18/22, 방 폭−8 까지). 같은 종류 연달아 안 나옴. 1층 뒤 하역실(126~134)은 뒷문 통로라 고정 R. 2~4층 앞 x ≥ 180(무너진 쪽)은 예전 문 그대로.
      | 층 | 앞 | 뒤 |
      |---|---|---|
      | 1 | M, W | L, W, R(고정), M, L, W |
      | 2 | L, W, L, W | M, L, W, R, L |
      | 3 | L, R, L, M | W, M, L, W, M |
      | 4 | R, M, L, R | M, L, R, M, W, M |
    - 문 아닌 연산은 HEAD 와 같음 확인(바깥·덩굴·잔해 그대로). 껍데기 그룹 에셋 **127777750654155** (Shell4, 23 메시, 중심 `exports/HospitalMain_v4_centers.json`). 소품은 새 문 위치로 다시 배치: 638개 79.3k 삼각형, 모든 방 빈 바닥 76% 이상, HIDDEN 0 — 그룹 에셋 **130208407512771** (Props3).
    - Studio: 충돌 `Box` 89개 빼고 새로 넣어 674, `PropBox` 519개로 교체(`exports/HospitalProps_cols.txt`), `Ramp` 9 그대로. 되돌림 지점 "병원 문 배치·외벽 균열 제거". 복도 확인 캡처 + 플레이 자동 이동: 1층 앞 방, 1층 뒤 방, 3층 뒤 방, 4층 앞 방 도착. **place 저장 안 함.**
- 위치 표시: Studio `Workspace.BuildingPlanMarkers` (반투명 블록 + 이름표, 충돌 없음, **다 만들면 폴더째 지움**, place 저장 안 함). 표시 모두 건물과 안 겹침(차·나무·잔해 소품만 걸침 → 지을 때 치움).

| 구분 | 건물 | 중심 (x, z) | 크기 | 높이·층 |
|---|---|---|---|---|
| 메인 | 병원 본관 | (−536, −175) 옛 병원 부지 | 260×130 | 4층 |
| 메인 | 사무실 빌딩 | (−536, 165) 옛 아파트 자리 | 220×130 | 5층 |
| 메인 | 대형 마트 | (518, 268) 옛 E블록 남쪽 | 230×120 | 매장 천장 20 + 뒤 창고 |
| 메인 | 길모퉁이 카페 | (630, −105) 옛 주유소, 고가 동쪽 | 120×80 | 2층 + 옥상 테라스 |
| 보스 | PG 건물 옥상 | (210, −210) | 180×110 | y 36.5 |
| 보조 | 마트 주차장 | (518, 118) | 230×130 | 바닥 |
| 보조 | 응급 차양 + 구급차 / 응급 의료 천막 / 약국 | (−519,−72) / (−655,−72) / (−414,−72) | 150×45 / 110×45 / 56×40 | 1층 |
| 보조 | 작은 상가 줄 + 버스 정류장 | (−540, 312) | 300×40 | 1층 + 지붕 |
| 보조 | 작은 가게 줄 | (−229, −122) | 190×24 | 1층 |
| 보조 | 공사 중 철골 건물 | (66, −210) 북쪽 비탈 | 56×100 | 골조 |
| 보조 | 버스 차고지 | (250, −322) 언덕 위 | 300×50 | 지붕 승강장 |
| 보조 | 무선 중계 철탑 | (630, −318) 언덕 위 | 120×50 | 60 |
| 보조 | 주차 빌딩 / 경찰서 / 빌라 2동+놀이터 / 물류 창고 | 남쪽 띠 z 410: x −500 / −185 / 190 / 515 | 약 200~240×60 | 2~3층 |

> 마지막 작업: 2026-11-27 · **아파트 남쪽 1층 상가 줄 + 버스 정류장 공터 (Studio 저장 버전 93)** — 다음 자리 사용자 결정 대기
> 그 전: 장미창 뒤집힌 면 수정(92), 나무·덩굴 맵 것으로 교체 + 겹침 수정(91), 성당(89), 구급차(88), 차양(87)
> 그 전: **컨테이너 시장 골목 전부 제거 (Studio 저장 버전 86)** — 사용자: "이 맵 분위기하고 전혀 어울리지 않아". 맵(Workspace)·블록아웃 백업·`ServerStorage.Assets.MarketAlley` 템플릿 삭제, 옮겼던 길 소품 4개 원래 폴더로 되돌림. 병원 앞마당은 다시 빈 자리. 아래 0장은 기록으로만 남김(되살리려면 place 버전 85). 다음 자리·건물은 사용자 결정 대기
> 그 전: 시장 골목 노점 컨테이너 5종 제작·배치(버전 85) · 그 전: 블록아웃(버전 84), 배치 조사 + 구상안
> **이 맵은 몬스터 잡는 레이드 맵 (사용자 2026-11-27) → NPC 없음.** 3장 구상안의 "게임 역할"(상인·의뢰판 등)은 무시하고, 건물은 버려진 장소·전투 공간으로 만든다.
> 작업 방식(사용자): "순서대로 차근차근 물어보면서 하나씩".

## 0-5. 아파트 남쪽 1층 상가 줄 + 버스 정류장 (2026-11-27, 버전 93)
결정(사용자): **동쪽에 상가 줄, 서쪽은 버스 정류장·공터**, **1층 + 올라갈 수 있는 평지붕**, 가게 **섞임**(2칸 열림·2칸 셔터).
- 자리: 아파트(남쪽 면 z≈262)와 큰길(z≈337) 사이 띠, 가운데 남북 골목 x≈−540. 동쪽 덩어리에 상가, 서쪽 덩어리(x −688..−546)는 공터.
- Blender `scripts/shoprow_build.py` → `build_shoprow()` (컬렉션 `ShopRow`, 삼각형 1,744 + 덩굴), 충돌 `colstr()`. 원점 월드 **(−451, 0.5, 302)** 회전 없음, +Z = 큰길 쪽 정면. 모델 assetId 128653219011997, `Workspace.ShopRow_Site.ShopRow`.
  - 144×40, 1층 높이 16, 지붕판 16..16.8, 난간벽 18.6. 가게 4칸(폭 36, 칸막이 벽): ① 열림(깨진 유리 조각·문 없음·계산대·선반 2·상자, 간판 빨강) ② 셔터(간판 파랑) ③ 열림(계산대 살짝 틀어짐·선반·**찢긴 천 차양 3조각** + 받침 팔, 간판 크림) ④ 셔터(간판이 떨어져 셔터에 기댐). 뒷벽에 닫힌 철문 2(①·③ 뒤).
  - 지붕: 실외기 2·환기구, 이끼. 뒤(북쪽) 동쪽 끝 바깥 **철제 계단**(21단, 0.8×1.15, 옆판·난간) → 꼭대기 발판 → 뒤 난간벽 틈(x 42..46)으로 지붕. 계단 충돌은 매끈한 경사판 1장(`ColRamp`).
  - 재질 = 맵 S1~S4 건물 것 복사: SR_gwall←S1_gwall, SR_trim←S1_trim, SR_floor←S1_floor, SR_roof←S1_roof(UV 9~10), SR_metal←구호텐트 철물 SA, SR_canvas←구호텐트 천 SA, 유리 Glass 0.35, 나무 WoodPlanks, 간판 SmoothPlastic + MV Car_PaintDusty(바랜 빨강/파랑/크림).
  - 덩굴·이끼: `map_overgrowth.Grower("SR", ..., 41)` 벽 덩굴 14·늘어진 5·지붕 이끼 14. 부품 겹침 검사 **0**.
- 서쪽 공터 `ShopRow_Site.Dressing` (모두 PlazaProps): 버스 정류장(−600, 326)·벤치, 가로등 2, **불탄 버스**(−640, 300, 8°, 원래 3.4 묻혀 있던 피벗을 바닥에 맞춤), 저지 장벽 2, TreeA(−676, 280)·TreeB(−560, 291.5 — 아파트 충돌과 닿아 남쪽으로 13.5 옮김), 잡초 덤불·풀, 상가 앞뒤 풀.
- 겹침: 상가 충돌 상자 ↔ 월드 없음(풀 1개만 지움). 소품끼리·구조물: 버스 밑 풀 4, 겹친 풀 1·덤불 1 지움. **플레이 테스트 안 함**(계단으로 지붕 오르기 확인 필요).

## 0-4. 뒤집힌 면 수정 (2026-11-27, 버전 92)
- 사용자: 성당 장미창이 "메시가 겹쳐서 반짝거려". 원인: `chapel_build.py` 의 `poly()` 가 면마다 꼭짓점을 따로 만들어 `recalc_face_normals` 가 면 방향을 못 잡음 → 일부 면이 안쪽을 보고, 벽과 맞닿은 뒷면이 보여 벽면과 깜빡임.
- 고침: `solid()` 에서 Newell 법선으로 다각형 방향을 구해 윗면·밑면·옆면을 직접 바깥으로 감음(Blender 좌표 거울 변환 뒤 기준), 피라미드 지붕은 중심 기준으로 뒤집기, `finish()` 의 recalc 삭제. `map_overgrowth.py` 의 줄기 관·이끼 원판도 recalc 하지 않음(만들 때 바깥/위로 감음).
- 확인용 캡처: 장미창 깨끗함. 모델 assetId: Chapel 104233567256000, HospitalCanopy 96309918402689, Ambulance_Open 77828910470914, Ambulance_Crashed 122036211212338 (자리·충돌 그대로 교체).
- ⚠ 다음부터 Blender 메시를 면마다 따로 만들 때는 recalc 대신 감는 방향으로 노멀을 정할 것.

## 0-3. 나무·덩굴 맵 것으로 교체 + 겹침 전수 수정 (2026-11-27, 버전 91)

사용자: "이 맵에 있는 나무하고 맞춰줘, 너가 만든 나무는 상가에 있는 나무야. 메시가 겹쳐있는 거 다 확인해서 싹 고쳐."

**이 맵 식생 규칙 (조사 결과)**
- 맵 자체 것: `ServerStorage.PlazaProps` 의 **TreeA / TreeB / WeedBush / GrassTuft / GrassStrip** (EBlockLandscape·PlazaPathGreen·PlazaDressing 이 씀), 건물에 붙은 **메시 덩굴·이끼**(HP_/영묘 등: `*_IvyLeaves`·`*_IvyStems`·`*_Moss`).
- `ShopRoadKit` 의 Tree_Leafy/Tree_Dying/Bush/Foliage_Ivy*/MossStrip 과 `ServerStorage.OvergrowthTool` 은 **상가(상점 지구) 것** → 이 맵 새 건물에 쓰지 말 것. (LotDressing 에 남은 Bush·Tree_* 는 도시 복사 때 남은 것)
- 덩굴 잎: 육각 카드(약 1.4 스터드), TextureID **77669247244330**(잎 4장 2×2 아틀라스), Plastic, DoubleSided. 줄기: Wood + MV `Tree_Bark`, 149,140,130. 이끼: 윗면 원판, `HP_Moss` 의 SurfaceAppearance(88648852029370), UV 중심 0.5, CastShadow 끔.

**한 것**
- `scripts/map_overgrowth.py` (Blender, `Grower(에셋접두사, 컬렉션, seed)` → `ivy_walls` / `ivy_hang` / `moss_tops` → `finish()`): 위 규칙대로 덩굴·이끼 메시를 만들어 모델에 포함(`<접두사>_IvyLeaves/_IvyStems/_Moss`). 잎 0.3·줄기 0.15·이끼 0.04 띄우고 BVH 거리로 표면 관통 금지. ⚠ BVH 는 `FromPolygons` 로 (bmesh 로 만든 뒤 free 하면 Blender 가 죽음 — 두 번 겪음).
  - 차양: 기둥 타고 오르는 덩굴 5, 앞 보에서 늘어진 덩굴 14, 지붕 이끼 10 (잎 1,036). 성당: 벽 덩굴 18, 처마 늘어짐 6, 지붕·벽 위 이끼 16 (잎 1,255). 구급차: 덩굴 2·지붕 이끼 3씩.
- Studio: 상가 키트 `Overgrowth` 폴더 4개 삭제, `Greenery`·`Dressing` 의 Bush → WeedBush, Foliage_GrassClump → GrassTuft (TreeA/TreeB 는 원래 맵 것).
- **겹침 검사** `scripts/overlap_check.py` (`check_overlaps([컬렉션...])`): 꼭짓점 합친 뒤 떨어진 덩어리마다 0.03 안으로 줄인 BVH 끼리 검사(닿는 면은 제외, 파고든 것만). 잎·이끼 오브젝트는 제외.
  - 고친 것 — 차양: 철근이 콘크리트를 뚫던 것(시작점을 깨진 면 바깥으로), 떨어진 조각이 기둥을 뚫던 것(화단 위로 옮기고 흙 윗면에 얹음). 구급차: 앞 범퍼·그릴·전조등이 운전석에 박힌 것(앞면 수직), 문 틈 막대가 앞바퀴를 뚫던 것, 닫힌 뒷문과 미등, 찌그러짐 변형을 아핀으로(붙은 부품끼리 안 파고듦). 성당: 문틀↔계단, 장미창 십자 막대끼리·고리, 처마 띠↔지붕판, 지붕판 끝이 종탑 벽을 뚫던 것(끝면 수직), 용마루를 V홈에 맞는 모양으로, 마룻대·서까래↔지붕판, 떨어진 지붕판·넘어진 의자가 바닥을 뚫던 것(의자는 서 있게만 틀고 하나 뺌), 열린 문짝↔의자, 쓰러진 문짝↔계단.
  - 결과: 차양 35·구급차 62/59·성당 117 덩어리 모두 **겹침 0**.
- 모델 다시 올림: HospitalCanopy 117226911825500, Ambulance_Open 90583407712484, Ambulance_Crashed 87721781865141, Chapel 98366810292930 (같은 자리·같은 재질로 교체, 성당 충돌 92 + 사다리 Truss 2).
- 배치 겹침(Studio): 성당이 묘지 철책 한 칸을 파고들어 성당 자리 전체를 **남쪽으로 2.5** 옮김(원점 월드 (−71, 0.5, −127.5)). 처박힌 구급차는 앞바퀴가 연석을 파고들어 **뒤로 3.5** 뺌. 구조물·연석과 닿던 소품(풀 7·잡초 덤불 3·잔해 3·균열 2)은 지움. 화단 나무 2그루와 성당 안 나무(TreeB 0.22배, 로컬 (−3, −13), 벽·지붕·의자에 안 닿는 자리로 자동 탐색)는 다시 심음.
  - 남은 것: 상자 충돌판 근사로만 닿는 것(처박힌 구급차의 아래 충돌 상자 ↔ 연석, 풀 1~2) — 실제 메시끼리는 안 닿음(GetPartsInPart 확인).

## 0-2. 묘지 옆 무너진 성당 (2026-11-27, Studio 저장 버전 89)

결정(사용자): 자리 = 묘지 남쪽 울타리(z −156)와 로터리 사이 빈 필지(Lot_050 근처), **본당 + 종탑**, **지붕 절반 무너짐**, **돌블록 벽 + 슬레이트 지붕**, **안에 들어감 + 종탑 오름**.

- Blender `scripts/chapel_build.py` → `build_chapel()` (컬렉션 `Chapel`, 5 오브젝트, 삼각형 2,430), 충돌 상자 목록은 `colstr()` (회전 상자는 CFrame 행렬 문자열, 94개).
  - 좌표 = Roblox 모델 로컬, 원점 월드 **(−71, 0.5, −130)** 회전 없음. +Z 남(입구·로터리 쪽), −Z 북(제단·묘지 쪽), −X 서(종탑).
  - 본당 24×40 (x ±12, z −22..18), 벽 두께 1.6·높이 14, 박공 꼭대기 24. 양 옆벽 뾰족 아치 창(폭 3, 창턱 4.5~11.5+아치 1), 버팀벽, 처마 띠. 남쪽 입구(폭 6, 높이 9 + 아치) + 문틀 + 장미창 장식(구멍 없음) + 계단판. 북쪽 박공은 위가 부서짐.
  - 지붕: 경사 약 40°, **남쪽 절반만 남음**(북쪽 끝이 들쭉날쭉), 무너진 쪽에 서까래 2쌍·마룻대 일부, 떨어진 지붕판 1장(안쪽 경사), 용마루 테두리.
  - 실내: 돌 바닥, 제단 단 + 제단, 긴 의자 8개 서 있음 + 3개 넘어짐/틀어짐, 문짝 하나 안으로 열림·하나 계단 위에 쓰러짐.
  - 종탑 x −21..−12, z 9..18, 높이 36 + 피라미드 지붕(꼭대기 45), 종 칸 4면 아치 구멍(y 30~35), 나무 종 들보 + 종. 본당 서쪽 벽 문(z 12..15, 높이 7)으로 들어감 → 나무 사다리(보이는 것) + **투명 TrussPart** 로 1층 → 층계참(y 15, 뚜껑 구멍) → 종 칸 바닥(y 30, 뚜껑 구멍).
- Studio `Workspace.Chapel_Site.Chapel` (처음 assetId 128914915498517 → 0-3 에서 교체):
  - 재질: CH_stone = 묘지 영묘 돌 SA(117495829238370, UV 8), CH_trim = 영묘 테두리 SA(124399009663796, UV 10), CH_roof = Slate + MV `Town_Slate`(120,122,126), CH_wood = WoodPlanks + MV `Shop_Wood_Boards`, CH_metal = Metal 녹 갈색.
  - 충돌: `Chapel.Collision` (상자 94 + 사다리 Truss 2). 메쉬는 충돌 없음.
  - 덩굴: `OvergrowthTool.run(성당, 29, 1.0)` → 벽 덩굴 3·늘어진 덩굴 1·풀 4·덤불 2·마른 나무 1.
  - `Chapel_Site.Dressing`: 지붕 구멍으로 자란 나무(TreeB 0.5배, 로컬 (3.5, −11.5)), 잔해 더미 3, 실내 풀·덤불 14, 입구 앞 풀 6.
  - 자리에 있던 소품(풀 5, 묘지 나무 TreeA 1)은 `ServerStorage.Chapel_RemovedDressing` 으로 옮김(속성 OriginalParent). 묘지 철책은 그대로.
- 확인용 캡처 1장(로터리 쪽 위에서) — 주변 돌 건물·묘지와 결 맞음. **플레이 테스트 안 함** (종탑 사다리로 실제 올라가지는지 확인 필요). 넘어진 의자 2개는 일부가 바닥 아래로 묻혀 있음.

## 0. 진행 중: 병원 앞 구급차 진입 차양 (2026-11-27~)

결정(사용자): 앞마당 = **구급차 진입 차양**, 상태 **멀쩡한 차양 + 잔해**, 구급차 **2대**(아직 안 만듦), **U자 진입로 + 화단**.

맵의 결(조사 결과): 건물은 회색 콘크리트 메쉬 + 공용 SurfaceAppearance(병원 `HP_part` 콘크리트 SA 125301297105006, `HP_trim` 테두리 SA 115364150156490, 이끼 SA 88648852029370, UV ≈ 16 스터드/1), 벽은 MaterialVariant `Town_Plaster`, 덩굴·이끼·나무는 `ServerStorage.OvergrowthTool` + `ShopRoadKit` 숲 소품, 광장 소품은 `ServerStorage.PlazaProps`. 차량 키트(`ShopRoadKit.Car_*`)는 텍스처 없는 단순 색(SmoothPlastic 등). 길은 Asphalt + `Road_AsphaltOld*`.
**주의**: `PlazaProps` 모델은 원래 배율이 1 이 아님 → `ScaleTo(m:GetScale() * s)` 로 상대 배율. (그냥 `ScaleTo(1.2)` 하면 풀이 수백 배로 커짐 — 실제로 겪음)

- 병원 기존 포치(입구 지붕): x −551..−487, 아래 18.5 / 위 20, 앞 z −98. 그 위 간판 MainSign(y 21.5–26.5, z −99).
- **차양** `Workspace.HospitalFront.HospitalCanopy` (Blender `scripts/hospital_canopy_build.py` → `build_canopy()`, 모델 assetId 114534610722944, 삼각형 528):
  - 원점 월드 (−519, 0.5, −82), 회전 없음 (스크립트 좌표 = Roblox 로컬 그대로, Blender 로 B() 변환).
  - 지붕판 64×32 (z −98..−66, 아래 18.5·위 20 — 포치와 이어짐), 테두리 보(높이 16.5–20.4) 서·앞·동, 앞 기둥 3개(x −548.5 / −519 / −489.5, z −69, 높이 16.5, 받침·기둥머리), 앞 받침 보, 천장 매립등 6(꺼짐).
  - 잔해: 동쪽 앞 모서리 지붕판이 깨져 나가고 앞·옆 테두리 보 끝이 부서짐 + 철근, 떨어진 지붕 조각·테두리 조각 2개(화단 위) + 잔해 더미.
  - 재질: AC_part·AC_chunkA = HP_part SA 복제, AC_trim·AC_chunkB = HP_trim SA 복제, 철근 Metal 녹색, 매립등 SmoothPlastic.
  - 충돌: `HospitalCanopy.Collision` 투명 상자(지붕판 3, 테두리 3, 기둥·받침 6, 조각 2). 메쉬는 충돌 없음.
  - 덩굴·이끼: `OvergrowthTool.run(차양, 17, 0.9)` → 늘어진 덩굴 4, 이끼 띠 7, 풀 9, 덤불 2, 벽 덩굴 1 (`HospitalCanopy.Overgrowth`).
- **진입로** `HospitalFront.Driveway`: 아스팔트(Road_AsphaltOld1) x −592..−448, z −96..−48, 윗면 0.7 + 큰길 쪽 진입부 2곳(서 x −592..−578, 동 −462..−448, z −48..−41.5). 차양 밑 차로 z −96..−78, 양쪽 팔 폭 14.
  - 화단 섬 x −578..−462, z −78..−48 (북쪽 모서리 반지름 6), 흙·잔디(Grass, 96,104,62) 윗면 1.3, 연석(Concrete 150,149,145, 높이 0.9) 둘레. 앞 기둥 3개가 화단 안에 섬.
- **화단·길 꾸미기** `HospitalFront.Greenery`: TreeA(−567,−57, 0.62배)·TreeB(−472,−57, 0.58배) — 차양 바깥 x 에 둬서 지붕과 안 겹침, 덤불 6·잡초 덤불 6·풀 28, 아스팔트 균열 2·포트홀·들뜬 판·틈새 풀 8, 잔해 더미 1.
- 확인: 확인용 캡처 1장(큰길 쪽에서) — 병원·광장과 결이 맞음. 큰길 높이에서 보면 차양 앞 보가 병원 간판(CITY GENERAL HOSPITAL) 아래쪽을 조금 가림. **플레이 테스트 안 함**.
- **구급차 2대** (2026-11-27, 버전 88) — 결정(사용자): 상자형, 2번째는 화단 연석에 처박힘, 덩굴 조금.
  - Blender `scripts/ambulance_build.py` → `build_ambulances()` (컬렉션 `Ambulance_Open`, `Ambulance_Crashed`, 각 11 부품·1,296 삼각형). 앞 = Blender +X → Roblox 로컬 −X, 크기 약 27×11.6×9.6. 운전석(바퀴 아치 깎은 옆모양), 속 빈 환자칸(바닥 매트·수납장·들것), 빨간 띠, 지붕 경광등 바(빨강/파랑), 상자 모서리 등, 뒷문 2짝·오른쪽 옆문(창·띠·손잡이), 거울·범퍼·그릴·전조등, 바퀴 4.
  - 맵 차량 키트(`ShopRoadKit.Car_Truck`)처럼 텍스처 없이 이름으로 색·재질: Paint SmoothPlastic 192,189,181 + MV `Car_PaintDusty`, Stripe 140,44,38 + `Car_PaintDusty1`, Trim 38,38,40, Glass(투명 0.2), Tire Rubber + `Car_TireOld`, Hub Metal, Interior Fabric, 경광등 Glass.
  - 모델 assetId: Ambulance_Open 136254551437819, Ambulance_Crashed 84965475226119.
  - `HospitalFront.Ambulance_Open`: 차양 밑 (−515, 0.7, −87.5), 회전 없음(앞 = 서쪽), 옆문(북쪽, 병원 입구 쪽)·뒷문 열림. 충돌은 벽마다 상자라 **환자칸 안에 들어갈 수 있음**.
  - `HospitalFront.Ambulance_Crashed`: 서쪽 진입로에서 화단 서쪽 연석에 처박힘 — 피벗 (−585.8, 0.7, −54.3), Y −120° + 앞으로 숙임 1.5°·옆 기울기 2°, 앞 범퍼 ≈ (−579, −66). 앞이 찌그러지고(오른쪽 더 많이) 앞유리 깨짐(투명 0.45), 왼쪽 앞바퀴 펑크. 충돌 = 통 상자.
  - 덩굴: `OvergrowthTool.run(차, seed, 1.6)` (작은 물체는 density 를 높여야 뭔가 생김) 후 지붕 위 나무는 지움 → 늘어진 덩굴 2·이끼 띠 1~2·벽 덩굴 1.
  - 확인용 캡처 1장(서쪽 큰길에서) — 결 맞음. 플레이 테스트 안 함.
- 남은 것(필요하면): 바닥 표시(구급차 전용 글씨), 들것·의료 소품, 병원 간판이 차양 앞 보에 조금 가리는 것.

## 0. (제거됨, 기록) 컨테이너 시장 골목 (병원 앞마당)

> **교훈 (2026-11-27)**: 새 녹슨 PBR 컨테이너가 이 맵의 결(담쟁이 덮인 단순한 건물·평평한 색, 도시 폐허)과 안 맞았음. 다음 건물은 만들기 전에 주변 기존 건물(HospitalNW·PlazaBuildings 등)의 재질·디테일 수준을 먼저 보고, 사용자에게 분위기 방향을 확인할 것.

결정 (사용자, 2026-11-27):
- 배치: 병원 입구 길(x −568~−512) 비우고 **양옆 두 덩어리**, 노점 **8칸**, 앞마당 나무 2그루는 골목 한가운데 그대로.
- 노점 종류: 대장간·수리점 / 무기·탄약상 / 고철·잡동사니 교환소 / 식료품·약·술집.
- 상태: **버려진 지 오래** (도시와 같은 결: 녹·담쟁이·잡초·찢긴 방수포). NPC 없음.
- 내부: **대부분 들어감** (8칸 중 5칸 열림, 3칸 셔터 닫힘).
- 높이: **일부 2단 + 지붕 길** (사다리·철판 다리).
- 전리품 상자: 나중에 맵 전체 배치 때 따로.
- 모양: **노점용 새 컨테이너**(긴 옆면을 잘라 위로 열어 차양) Blender 새로 제작, 색은 기존 Container_40ft 와 맞춤.
- 순서: **블록아웃 먼저** → 확인 → Blender.

블록아웃 `Workspace.MarketAlley_Blockout` (바닥 y 0.5, 앞마당 인도 위). 북쪽 줄 z −108~−96(남쪽으로 열림), 남쪽 줄 z −78~−66(북쪽으로 열림), 골목 z −96~−78 (폭 18, 파란 반투명 표시).

| 칸 | 종류 | x 범위 | 줄 | 크기 | 상태 |
|---|---|---|---|---|---|
| W1 | 대장간 | −680~−632 | 북 | 40ft | 열림, 위 서쪽 반에 20ft 2단(W1_Up) |
| W2 | 고철 교환소 | −596~−572 | 북 | 20ft | 닫힘 |
| W3 | 식료품·약 | −680~−632 | 남 | 40ft | 열림 |
| W4 | 무기·탄약 | −596~−572 | 남 | 20ft | 열림 |
| E1 | 술집 | −490~−442 | 북 | 40ft | 열림, 위 서쪽 반에 20ft 2단(E1_Up) |
| E2 | 무기·탄약 | −404~−380 | 북 | 20ft | 닫힘 |
| E3 | 고철·잡동사니 | −490~−442 | 남 | 40ft | 열림 |
| E4 | 수리점 | −404~−380 | 남 | 20ft | 닫힘 |

- 나무: 서쪽 HP_Tree3 (−614, −90), 동쪽 HP_Tree4 (−424, −92) → 각 줄의 40ft 와 20ft 사이 빈 틈(약 36)에 들어감.
- 지붕 길: 남쪽 칸 뒤(인도 쪽) 사다리(TrussPart) → 남쪽 칸 지붕(y 12.5) → 골목 위 철판 다리(6×18) → 북쪽 40ft 지붕 동쪽 반 → 짧은 사다리 → 2단 지붕(y 24.5). 서쪽은 x −640/−644/−655, 동쪽은 x −452/−456/−465.
- 겹침 검사: 기존 길 소품(쓰레기 더미 1, 풀 2)만 W1·W3 자리와 겹침 → 실제 에셋 넣을 때 지움.

### 노점 컨테이너 1차 완성 (2026-11-27, Studio 저장 버전 85)
결정(사용자): 열림 방식 **섞음**(철판 차양 / 찢긴 방수포), 색 **4색 섞기**, 표면 **새 PBR 타일 텍스처**, 닫힌 칸 **말림 셔터**(한 칸은 아래가 찌그러져 틈).

- Blender: `scripts/market_stall_build.py` (`build_all()`), 텍스처 `scripts/market_stall_tex.py` (`tex_kit.py` 먼저 exec, `build_mats()` → `bake_jobs`). 작업 파일 `exports/MarketStalls.blend`(저장소 밖).
  - 실행: `exec(open(r"D:\god\scripts\market_stall_build.py", encoding="utf-8").read()); build_all()`
  - 원점 바닥 중앙, 긴 쪽 X, 문 끝 +X, 열린 옆면 −Y → Studio 모델 로컬에서 열린 옆면 **−Z**, 문 끝 −X.
  - 구성: 모서리 주물·기둥·레일(Frame), 골판 벽(두께 있는 사다리꼴 골, 가장자리 0 인 찌그러짐), 문 끝 잠금 막대 4개·받침·손잡이, 판자 바닥(윗면 y 1.15), 얕은 골 지붕(윗면 ≈ 11.8).
  - 5종 (Studio `ServerStorage.Assets.MarketAlley`, 모델 assetId 는 `texture_ids.json` → `StallSteel.Models`):
    | 에셋 | 크기 | 열린 면 | 삼각형 |
    |---|---|---|---|
    | Stall40F | 48×12×12 | 옆판(36 길이)을 위로 들어 −110° 차양 + 받침대 2, 아래 카운터 벽(한쪽 8 비워 출입) | 5,776 |
    | Stall40C | 48×12×12 | 옆판 없음, 찢긴 방수포 차양(구멍·찢긴 끝) + 기둥 2 (골목 쪽 5.6) | 5,008 |
    | Stall20F | 24×12×12 | 철판 차양(16), 카운터 벽(한쪽 6 출입) | 3,568 |
    | Stall20S | 24×12×12 | 말림 셔터 닫힘 + 자물쇠 | 3,368 |
    | Stall20B | 24×12×12 | 말림 셔터, 왼쪽 아래가 안으로 찌그러져 틈(들어갈 수 없음) | 5,540 |
  - 삼각형이 규칙의 컨테이너 목표(2,500)보다 많음 — 골판을 안팎 두 면으로 만든 탓(칸 안에서 안쪽 벽이 보임). 8칸뿐이라 그대로 둠.
  - 겹침 검사: 오브젝트를 0.025 안으로 줄여 BVH 검사 → 0 (닿는 면만 있음).
- 텍스처 **StallSteel** (1024, 그룹 이미지, `texture_ids.json` → `StallSteel`): U = 길이 24 스터드 반복, V = 높이 12 (아래 때·물튀김, 위 녹 번짐, 세로 녹물 줄, 녹 얼룩, 페인트 벗겨짐). 색 4종 RustRed/FadedBlue/Olive/DirtyWhite + Normal/Roughness/Metalness 공유. 셔터는 창고 `WhSiding` ShutterOrange 재사용(u = 높이/9.6).
- 후처리: 이름 규칙대로 색·재질(Metal — CorrodedMetal 은 이 게임에서 분홍), 충돌은 메쉬마다 투명 상자(`<이름>_Collider`), `__NoCollide`(프레임·차양·방수포·철물)는 충돌 없음.
- 배치 `Workspace.MarketAlley` (블록아웃은 `ServerStorage.MarketAlley_Blockout_Backup` 으로 옮김):
  | 칸 | 에셋 | 색 | 중심 (x, z) | 방향 |
  |---|---|---|---|---|
  | W1_Forge 대장간·수리점 | Stall40F | RustRed | (−656, −102) | 북 줄, 180° |
  | W2_Scrap 고철 교환소(닫힘) | Stall20S | Olive | (−584, −102) | 북 |
  | W3_Grocer 식료품·약 | Stall40C | FadedBlue | (−656, −72) | 남 줄, 0° |
  | W4_Arms 무기·탄약 | Stall20F | DirtyWhite | (−584, −72) | 남 |
  | E1_Bar 술집 | Stall40C | Olive | (−466, −102) | 북 |
  | E2_Arms 무기·탄약(찌그러진 셔터) | Stall20B | RustRed | (−392, −102) | 북 |
  | E3_Junk 고철·잡동사니 | Stall40F | DirtyWhite | (−466, −72) | 남 |
  | E4_Repair 수리점(닫힘) | Stall20S | FadedBlue | (−392, −72) | 남 |
  - 2단: 기존 `Container_20ft` 를 W1 서쪽 반 위(−668, y 12.5, FadedBlue)·E1 서쪽 반 위(−478, RustRed).
  - 지붕 길 `MarketAlley.RoofPath`: 차양과 안 겹치게 다리를 칸 끝 벽 쪽으로 옮김 → 서쪽 x −635, 동쪽 x −445 (남쪽 칸 뒤 사다리 → 남쪽 지붕 → 철판 다리 5×18.4 + 난간 → 북쪽 지붕 → 짧은 사다리 x −655 / −465 → 2단 지붕). 다리·난간은 아직 Part(DiamondPlate), 사다리는 TrussPart.
  - 겹치던 길 소품 4개(쓰레기 더미·풀·갈라진 판 등)는 `ServerStorage.MarketAlley_RemovedDressing` 으로 옮김.
  - 확인: 8칸 모두 열린 면이 골목 쪽, 골목 가운데(z −87) 바닥~높이 8.5 사이 막힘 없음, 텍스처 로드 확인(확인용 캡처 1장). **플레이 테스트 안 함**.
> 대상: Studio place **"마을" (placeId 82342558870429, universe 10768843846)**. 이 place 는 코드 설정(`Shared.PlaceConfig`)에 없음 — 지금 게임에서 마을로 쓰는 곳은 실내 로비 홀인 "신이 머물렀다"(133122559439695, `PlaceConfig.TOWN`).
> 사용자가 2026-11-27 에 "②(야외 마을 place)"를 고름. 로비 홀은 이번 범위 밖.

## 1. 현재 배치 (2026-11-27 조사)

도시(76001235376585) 복사본 계열의 폐허 도시. 땅은 대부분 파트(높이 0), 북쪽 가장자리만 y 24 언덕 단(z < −290)이고 z −180 까지 비탈.
`Zones`·`RaidSpawns`·`RaidExits`·`LayoutBlockout`·`OuterBuildings`·`NewBuildings` 폴더는 비어 있고 SpawnLocation 도 없음 → 게임 기능은 아직 없음.

| 건물/구역 | 중심 (x, z) | 크기 (x×z, 높이) | 비고 |
|---|---|---|---|
| 로터리 + 오벨리스크 기념비 | (0, 0) | 지름 207 | 맵 한가운데, 섬 잔디·MonumentBase·Obelisk |
| 시청 CityHall | (161, 130) | 237×159, 101 | 로터리 남동, 돔·열주·담쟁이 |
| 백화점 DeptStore | (−90, 237) | 131×168, 105 | 로터리 남서 |
| 광장 건물 BK | (−224, 95) | 195×117 | 서쪽 |
| 광장 건물 BT | (−216, −73) | 200×79 | 서북 |
| 광장 건물 HT (탑) | (−267, 238) | 153×86, 150 | 남서, 가장 높은 건물 |
| 상가 줄 S1~S4 | (144~336, −88) | 70×72 씩 | 로터리 동북 길가 4채 |
| CC 건물 | (−252, −217) | 120×127, 118 | 북서 |
| PG 건물 | (203, −207) | 205×130 | 북쪽 |
| PS 건물 | (149, 262) | 175×118 | 남쪽(시청 남) |
| 병원 HospitalNW + 부지 | (−527, −182) | 316×234, 144 | 북서 끝, 옹벽·계단 단지, 헬리패드 |
| 아파트 ApartmentsW | (−522, 156) | 269×246, 110 | 서쪽 끝 |
| E 블록 EBlock + 조경 | (518, 192) | 271×292, 145 | 동쪽 끝 |
| 소방서 FireStationNE | (432, −107) | 129×110 | 동북 |
| 주유소 GasStationNE | (607, −100) | 126×111 | 동북 끝, 고가도로 동쪽 |
| 고가도로 Overpass | (520, −204) | 40×330 | 남북 방향 |
| 묘지 Cemetery | (−113, −192) | 149×176 | 묘비 155·영묘 2·철책 |
| 언덕 모퉁이 HillCorner | (349, −216) | 85×143 | 급수탑·광고판 |
| 검문소 Checkpoint | (7, 197) | 96×132 | 불탄 버스·군용 트럭·초소·바리케이드 |
| 구호 캠프 Camp | (53, 244) | 24×90 | 구호 천막 3·모래주머니·보급 상자 |
| 남쪽 주차장·녹지 띠 | z 372~444 | 전체 폭 | Lot_037·087 주차장(차 17대), Lot_053·069 녹지 |
| 운하 + 운하 창고 존 | z 460~600 | 1464×128 | `ZoneContent.Zone_CanalWarehouse` (보류 존) |

도로: 동서 큰길 z −36~36 / z 348, 남북 큰길 x −60~−12(로터리 관통) / x ±690 가장자리, 골목은 아파트 동쪽 하나.
`LotDressing` 63개 중 대부분은 빈 폴더(소품이 지워짐). 남은 것은 남쪽 주차장·녹지 4곳과 북쪽 단 위 쓰레기·잔해(Lot_063·083) 정도.

### 칸 지도 (한 칸 24 스터드, 위 = 북쪽 z−)
대문자·숫자 = 건물, `=` 도로, `@` 로터리, `O` 고가, `-` 인도·빈 바닥, `g` 잔디, `o` 필지 소품, `+` 묘지, `^` 언덕 모퉁이, `y` 마당 소품, `!` 검문소, `k` 캠프, `w` 병원 부지
```
      -732 -612 -492 -372 -252 -132 -12  108  228  348  468  588  708
 -324 :==wwwwwwwwwwww===---------oo====o--ooo-ooooo----oooOO-------
 -300  ==wwwwwwwwwwwww=------------====o--oooooooo---ooo--OO-----==
 -276  ==wHHHHHHHHHHHH=--cccc++++++====---------o-^^^o-o--OO-----==
 -252 :==wHHHHHHHHHHHH=--cccc++++++====---pppppppp-^^-----OO-----==
 -228  =HHHHHHHHHHHHHH=-ccccc++++++====---pppppppp^^^-----OO-----==
 -204  =HHHHHHHHHHHHHH=-ccccc++++++====---pppppppp--------OO-----==
 -180  ==wHHHHHHHHHHHH=-ccccc++++++====---pppppppp^^^-----OO-------
 -156 -==wHHHHHHHHHHHH=----cc++++++====--ppppppppp^^FFFFFFOO-------
 -132 :==wHHHHHHHHHHHH=----------++====-------22----FFFFFFOOGGGGG--
 -108 -==wHHHHHHHHHHHH=-----TT---@@====@@11122233344FFFFFFOOGGGGG--
  -84 -==-HH------HH-:=-TTTTTTTT@@@@@@@@@@1122233344FFFFFFOOGGGGG--
  -60 :==-------------=-TTTTTTTT@@@@@@@@@@1122233344FFFFFFOOGGGGG--
  -36 :=================TTTTTTTT=@@@@@@@@==========================-
  -12 -==========================@@@@@@@@==========================
   12 -==========================@@@@@@@@==========================
   36 -===AAAAAAAAAAA===K=KKKKK==@@@@@@@@==========================-
   60 :==-AAAAAAAAAAA:=gKKKKKKKg@@@@@@@@CCCCCCCCCgg=:EEEEEEEEEEEg==:
  108 -==-AAAAAAAAAAA-=gKKKKKKKgg@@====@CCCCCCCgggg=gEEEEEEEEEEEg==-
  156 -==-AAAAAAAAAAA-=ggyyyygggggD====!CCCCCCCgggg=gEEEEEEEEEEEg==-
  204 -==-AAAAAAAAAAA-=ghhhhhgDDDDD====Csggyyyyyyy-=gEEEEEEEEEEEg==-
  252 :==-AAAAAAAAAAA:=hhhhhhggDDDD====ksssssssgggg=:EEEEEEEEEEEg==:
  300 -==-------------=ggggggggDDDDD=== sssssssgggg=gEEEEEEEEEEE-==-
  324 :==------------:=gggggggggggg====  gggggggggg=:EEEEEEEEEEE ==:
  348 -============================================================-
  396 :==  o oo  o  oo  ooooooooooo====oooooooooooo=:  oo   oooo ==:
  444 -==oooooooooooooo-oooooo---oo====oo-oooo---o-=oooooooooooo-==-
```
(H 병원, A 아파트, C 시청, D 백화점, E E블록, F 소방서, G 주유소, K BK, T BT, h HT, 1~4 상가, c CC, p PG, s PS)

## 2. 빈 자리 (건물·큰 소품 없음, 레이캐스트로 높이 확인)

| # | 자리 | 범위 (x, z) | 크기 | 땅 |
|---|---|---|---|---|
| ① | 고가도로 동쪽 북쪽 언덕 | x 540~720, z −350~−160 | 위 평지 180×50 + 비탈 | 위 y 24 평지, z −290→−180 에서 24→0 비탈 |
| ② | 병원 남쪽 띠 | x −720~−380, z −95~−45 | 340×50 | 평지 y 0, 큰길 바로 북쪽 |
| ③ | 묘지 동쪽 Lot_050 | x −100~−40, z −185~−110 | 60×75 | 평지 y 0, 로터리 북쪽 입구 |
| ④ | 북쪽 비탈 띠 (PG 서쪽) | x 30~110, z −290~−130 | 80×160 | 24→0 비탈 |
| ⑤ | 아파트 남쪽 띠 | x −720~−380, z 290~335 | 340×45 | 평지 y 0 |
| ⑥ | BT 동쪽 좁은 띠 | x −360~−120, z −135~−100 | 240×35 | 평지 y 0 |
| ⑦ | 북쪽 언덕 단 전체 가장자리 | x 40~470, z −350~−290 | 430×60 | y 24 평지, 잔해 소품만 |
| ⑧ | 로터리 중앙 섬 | (0, 0) | 섬 지름 약 60 | 오벨리스크 있음 — 손질 후보 |

## 3. 구상안 (컨셉: 시청 광장을 중심으로 생존자들이 폐허 도시를 되살리는 정착촌)

이미 있는 구호 캠프·검문소·묘지와 이어지게, 로비 홀 기능(상인·대장간·보관함·의뢰판·성유물 제단·파티·출격)을 바깥 정착촌으로 옮겨 올 수 있는 건물 위주로 구상.

| 우선 | 자리 | 후보 | 분위기·모양 | 대략 크기 (스터드) | 게임 역할 |
|---|---|---|---|---|---|
| **1** | ② 병원 남쪽 띠 | **컨테이너 시장 골목** | 개조 컨테이너 노점 6~8칸이 큰길을 따라 늘어섬, 방수포 지붕·줄 전구·손글씨 간판, 가운데 대장간 화덕 칸 | 300×40, 컨테이너 1칸 = 트럭 길이(28)×12 | 상인·대장장이·강화 NPC 자리 |
| **1** | ① 동쪽 언덕 위 | **무선 중계소 + 철탑** (랜드마크) | 40~60 높이 격자 철탑, 위성 접시·안테나, 태양광 판, 발전기 컨테이너, 비탈엔 케이블과 계단 | 위 평지 120×45, 탑 높이 50 | 의뢰판(무전으로 의뢰 받음), 마을 어디서나 보이는 실루엣 |
| **1** | ③ 묘지 동쪽 | **작은 예배당 · '신이 머물렀던 자리' 제단** | 반쯤 무너진 석조 예배당, 깨진 스테인드글라스, 촛불·헌화, 묘지 철책과 이어짐 | 40×55, 높이 30 | 성유물 제단 NPC, 게임 제목과 연결되는 이야기 장소 |
| 2 | ⑥ BT 동쪽 띠 | **차량 정비소 · 출격 차고** | 지붕 천막 정비 칸 2~3개, 레이드 트럭(28×11×12) 세워 둠, 연료 드럼·타이어 더미 | 120×35 | 레이드 출발 장소(트럭 출발 연출과 연결) |
| 2 | ⑤ 아파트 남쪽 | **공동 취사장 · 배급소** | 긴 탁자·드럼통 화덕·솥, 배급 줄 바리케이드, 빨랫줄 | 150×40 | 파티 모임 장소, 생활감 |
| 2 | ⑧ 로터리 중앙 | **기념비 손질** | 오벨리스크에 생존자 천·명판·촛불·꽃, 밤에 불빛 | 섬 안 | 광장 중심 조형물(새 건물 아님) |
| 3 | ④ 북쪽 비탈 | **계단식 텃밭 + 빗물 저수조** | 비탈을 3~4단 밭으로, 물탱크·허수아비·호스 | 80×160 | 분위기(정착촌이 먹고 사는 모습) |
| 3 | ⑦ 북쪽 언덕 가장자리 | **방벽 · 감시 초소 2~3개** | 컨테이너·철판 방벽, 나무 망루, 탐조등 | 초소 12×12×20 | 맵 경계 막기, 분위기 |

## 4. 다음에 정할 것 (사용자)
- 어느 후보부터 만들지 (추천: 1순위 3개 중 하나 — 컨테이너 시장 골목).
- 이 야외 마을이 나중에 로비 홀을 대신할지(NPC·기능을 옮길지), 아니면 모습만 만들지.
- 컨셉(생존자 정착촌) 이대로 갈지.
- 만들 때는 Blender 메시(blender-to-roblox 규칙) 로 할지.
