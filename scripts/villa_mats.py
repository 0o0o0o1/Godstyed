# 빌라 2동 + 놀이터 재질 표 (인수인계 ⑦-25). ③ 배치 (villa_place.*) 와 미리보기가 같이 씀. 형식 = warehouse_mats.py.
# SA[재질] = (Color, Normal, Roughness, Metalness, SurfaceAppearance.Color 톤)
#   이름만 = texture_ids.json "Villa" 묶음 (scripts/villa_textures.py 로 새로 구운 것), "묶음:키" = 다른 묶음 (맵에 이미 있는 것을 다시 씀). None = 비움.
#   새로 구운 것: brick plaster ceil floor sand soil cloth onggi giwa (+ 색만: door rail tank sheet playred playblue playyellow — 노멀·거칠기는 창고 chip/chipb)
#   다시 쓰는 것: 창고 conc·floor·steel·metal·wood·glass·chip, 경찰서 tile·roof (villa_build UVSC 를 거기 맞춰 tile 8·roof 32 로 바꿈), 주차 빌딩 낡음 조각 wear*.
# ALPHA = 알파 텍스처 → SA AlphaMode Transparency + MeshPart.Transparency 0.02.
# PLAIN[재질] = (Enum.Material 이름, RGB, 투명) — 텍스처 없이 색만.
_1 = (255, 255, 255)
_C = ("Warehouse:conc",) * 3
SA = {
    # 새로 구운 것
    "brick": ("brick", "brick", "brick", None, _1), "plaster": ("plaster", "plaster", "plaster", None, _1), "ceil": ("ceil", "ceil", "ceil", None, _1),
    "floor": ("floor", "floor", "floor", None, _1), "sand": ("sand", "sand", "sand", None, _1), "soil": ("soil", "soil", "soil", None, _1),
    "cloth": ("cloth", "cloth", "cloth", None, _1), "furn": ("Warehouse:wood",) * 3 + (None, (214, 196, 176)),       # 장롱·밥상 (나무, 짙게)
    "onggi": ("onggi", "onggi", "onggi", None, _1), "giwa": ("giwa", "giwa", "giwa", None, _1),
    "door": ("door", "Warehouse:chipb", "Warehouse:chipb", None, _1), "tank": ("tank", "Warehouse:chipb", "Warehouse:chipb", None, _1),
    "sheet": ("sheet", "Warehouse:chipb", "Warehouse:chipb", None, _1), "rail": ("rail", "Warehouse:chip", "Warehouse:chip", None, _1),
    "playred": ("playred", "Warehouse:chip", "Warehouse:chip", None, _1), "playblue": ("playblue", "Warehouse:chip", "Warehouse:chip", None, _1),
    "playyellow": ("playyellow", "Warehouse:chip", "Warehouse:chip", None, _1),
    # 맵 것 다시 씀
    "conc": _C + (None, _1), "cap": _C + (None, (236, 234, 230)), "step": _C + (None, (238, 238, 236)), "rubble": _C + (None, (236, 226, 216)),
    "pave": ("Warehouse:floor",) * 3 + (None, (250, 248, 244)),                                                   # 마당 포장 (8 간격 줄눈)
    "tile": ("Police:tile",) * 3 + (None, _1), "roof": ("Police:roof",) * 3 + (None, _1),
    "frame": ("Warehouse:metal",) * 4 + ((214, 218, 220),), "metal": ("Warehouse:metal",) * 4 + (_1,),
    "steel": ("Warehouse:steel",) * 3 + (None, _1), "rebar": ("Warehouse:steel",) * 3 + (None, (236, 190, 160)),
    "wood": ("Warehouse:wood",) * 3 + (None, _1), "glass": ("Warehouse:glass", None, None, None, _1),
    "wearf": ("Parking:wearf",) * 3 + (None, _1), "wearg": ("Parking:wearg",) * 3 + (None, _1), "wearw": ("Parking:wearw",) * 3 + (None, _1),
}
ALPHA = ("glass", "wearf", "wearg", "wearw")
PLAIN = {
    "dark": ("SmoothPlastic", (27, 27, 28), 0), "white": ("SmoothPlastic", (214, 210, 198), 0),
}
