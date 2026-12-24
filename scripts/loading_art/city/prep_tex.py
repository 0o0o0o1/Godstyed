# 도시 로딩 그림용 텍스처를 줄여 exports/loading_art_city/tex 에 모음 (원본은 그대로). python scripts/loading_art/city/prep_tex.py
import os
from PIL import Image
E = r"D:\god\exports"; O = os.path.join(E, "loading_art_city", "tex"); os.makedirs(O, exist_ok=True)
J = {}
for k, f in {"conc": "overpass/base", "plas": "villa/plaster", "brick": "villa/brick", "hext": "hospital/ext", "oext": "office/ext", "oband": "office/band", "ostone": "office/stone", "roof": "office/roof",
             "tile": "police/tile", "metal": "shopstrip/metal", "bus": "shopstrip/bus", "bus2": "shopstrip/bus2"}.items():
    for s in ("Color", "Normal"):
        J[k + "_" + s[0].lower()] = ("textures/%s_%s.png" % (f, s), 1024)
for k, f in {"sw": "sidewalk/SW", "rd1": "roaddmg/RoadDmg", "rd2": "roaddmg/RoadDmg2", "pud": "puddle/Puddle", "wr": "wallrubble/WR"}.items():
    for s in ("Color", "Normal", "Roughness"):
        J[k + "_" + s[0].lower()] = ("%s_%s.png" % (f, s), 1024)
J["wr_c"] = ("wallrubble/WR_Color_White.png", 1024)
J["swd_c"] = ("sidewalk/dmg/SWDmg_Color.png", 1024); J["swd_n"] = ("sidewalk/dmg/SWDmg_Normal.png", 1024)
J["paint_c"] = ("roadpaint/RoadPaint_Color.png", 1024); J["rust_c"] = ("textures/rustdark/RustDark_Color.png", 512); J["leaf_c"] = ("nature/leaf_standin.png", 512)
J["k9_c"] = ("furniture/Kit9_Color.png", 1024); J["k16m_c"] = ("abandoned/K16_Metal_Color.png", 1024); J["k16s_c"] = ("abandoned/K16_Soft_Color.png", 1024)
A = "roaddmg/scan_dl/Asphalt026C_4K-JPG/Asphalt026C_4K-JPG_"
J["asphalt_c"], J["asphalt_n"], J["asphalt_r"] = (A + "Color.jpg", 2048), (A + "NormalGL.jpg", 2048), (A + "Roughness.jpg", 1024)
for t, cs in {"Sedan": "Red White Blue", "Hatch": "Green Yellow White", "Pickup": "Blue Gray Red", "Van": "White Beige Sky"}.items():
    for c in cs.split():
        J["w%s_%s" % (t, c)] = ("textures/wreck/Wreck%sRust%s_Color.png" % (t, c), 1024)
    J["w%s_n" % t] = ("textures/wreck/Wreck%sRust_Normal.png" % t, 1024); J["w%s_r" % t] = ("textures/wreck/Wreck%sRust_Roughness.png" % t, 512)
bad = []
for k, (f, n) in J.items():
    p, q = os.path.join(E, f), os.path.join(O, k + ".png")
    if not os.path.exists(p):
        bad.append(f); continue
    if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(p):
        continue
    im = Image.open(p); im = im.convert("RGBA" if im.mode in ("RGBA", "P", "LA") else "RGB")
    if max(im.size) > n:
        im = im.resize((n * im.width // max(im.size), n * im.height // max(im.size)), Image.LANCZOS)
    im.save(q)
print("모음", len(J) - len(bad), "없음", bad)
