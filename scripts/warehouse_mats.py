# 물류 창고 재질 표 (인수인계 ⑦-24). 미리보기 warehouse_texprev.py 와 ④ 배치가 같이 씀.
# SA[재질] = (Color, Normal, Roughness, Metalness, SurfaceAppearance.Color 톤) — 값은 exports/textures/warehouse 파일 이름 앞부분
#   = texture_ids.json "Warehouse" 의 열쇠 (예: "sheetb" 의 Normal 은 ["sheet"]["Normal"]). "Parking:wearf" = "Parking" 묶음. None = 비움.
# ALPHA = 알파 텍스처 → SA AlphaMode Transparency + MeshPart.Transparency 0.02. 이끼·얼룩처럼 부드럽게 섞임.
# PLAIN[재질] = (Enum.Material 이름, RGB, 투명) — 텍스처 없이 색만.
_1 = (255, 255, 255)
SA = {
    "sheet": ("sheet", "sheet", "sheet", None, _1), "sheetb": ("sheetb", "sheet", "sheet", None, _1), "sheetr": ("sheetr", "sheetr", "sheetr", None, _1),
    "roof": ("roof", "roof", "roof", None, _1), "roofb": ("roofb", "roof", "roof", None, _1), "roofr": ("roofr", "sheetr", "sheetr", None, _1),
    "sky": ("sky", "roof", "roof", None, _1), "glass": ("glass", None, None, None, _1),
    "floor": ("floor", "floor", "floor", None, _1), "conc": ("conc", "conc", "conc", None, _1), "rubble": ("conc", "conc", "conc", None, (236, 232, 224)),
    "step": ("conc", "conc", "conc", None, (238, 238, 236)), "core": ("core", "core", "core", None, _1), "lino": ("lino", "lino", "lino", None, _1),
    "deck": ("deck", "deck", "deck", "deck", _1), "steel": ("steel", "steel", "steel", None, _1), "rebar": ("steel", "steel", "steel", None, (236, 190, 160)),
    "metal": ("metal", "metal", "metal", "metal", _1), "trim": ("metal", "metal", "metal", "metal", (205, 212, 214)),
    "board": ("board", "wood", "wood", None, _1), "wood": ("wood", "wood", "wood", None, _1), "box": ("box", "box", "box", None, _1), "wrap": ("wrap", "wrap", "wrap", None, _1),
    "sign": ("sign", "sign", "sign", None, _1), "num": ("num", "chip", "chip", None, _1), "paint": ("paint", None, None, None, _1),
    "wearf": ("Parking:wearf",) * 3 + (None, _1), "wearg": ("Parking:wearg",) * 3 + (None, _1), "wearw": ("Parking:wearw",) * 3 + (None, _1),
}
for _k in ("rack", "shelf", "rail", "door", "fork", "truck", "trucki", "drum", "hazard"):   # 칠한 쇠: 까짐 무늬를 나눠 씀 (넓은 판은 chipb)
    _n = "chipb" if _k in ("door", "truck", "trucki") else "chip"; SA[_k] = (_k, _n, _n, None, _1)
ALPHA = ("sky", "glass", "paint", "wearf", "wearg", "wearw")
PLAIN = {
    "road": ("Asphalt", (62, 62, 64), 0),                    # 기존 Town2_OverpassWest 상판과 같은 재질·색 (떨어진 조각이 그 고가 것)
    "dark": ("SmoothPlastic", (27, 27, 28), 0), "rubber": ("Rubber", (30, 29, 28), 0), "lamp": ("SmoothPlastic", (186, 182, 164), 0),
}
