# 거리용 그림을 작게 줄여 exports/thumbnail/t1k 에 모음 (메모리 절약). python scripts/thumbnail/prep_tex.py
import os
from PIL import Image
E = r"D:\god\exports"; O = os.path.join(E, "thumbnail", "t1k"); os.makedirs(O, exist_ok=True)
A = r"roaddmg\scan_dl\Asphalt026C_4K-JPG\Asphalt026C_4K-JPG_"
JOBS = {"asphalt_c": (A + "Color.jpg", 2048), "asphalt_n": (A + "NormalGL.jpg", 2048), "asphalt_r": (A + "Roughness.jpg", 1024),
        "conc_c": (r"textures\overpass\base_Color.png", 1024), "conc_n": (r"textures\overpass\base_Normal.png", 1024),
        "plas_c": (r"textures\villa\plaster_Color.png", 1024), "shut_c": (r"textures\shopstrip\shutter_Color.png", 1024),
        "metal_c": (r"textures\shopstrip\metal_Color.png", 512), "rust_c": (r"textures\rustdark\RustDark_Color.png", 512),
        "board_c": (r"boarded\BD_Board_Color.png", 1024), "ply_c": (r"boarded\BD_Ply_Color.png", 1024),
        "rd1_c": (r"roaddmg\RoadDmg_Color.png", 1024), "rd1_n": (r"roaddmg\RoadDmg_Normal.png", 1024),
        "rd2_c": (r"roaddmg\RoadDmg2_Color.png", 1024), "rd2_n": (r"roaddmg\RoadDmg2_Normal.png", 1024),
        "pud_c": (r"puddle\Puddle_Color.png", 1024), "pud_n": (r"puddle\Puddle_Normal.png", 1024), "pud_r": (r"puddle\Puddle_Roughness.png", 1024),
        "paint_c": (r"roadpaint\RoadPaint_Color.png", 1024), "wr_c": (r"wallrubble\WR_Color_White.png", 1024), "wr_n": (r"wallrubble\WR_Normal.png", 1024),
        "kit9_c": (r"furniture\Kit9_Color.png", 1024), "pave_c": (r"roaddmg\scan_dl\PavingStones112_2K-JPG\PavingStones112_2K-JPG_Color.jpg", 1024)}
for i in range(1, 7):
    JOBS["sign%d" % i] = (r"textures\shopstrip\sign%d_Color.png" % i, 512)
for t, cs in {"Sedan": "Red White Blue", "Hatch": "Green Yellow White", "Pickup": "Blue Gray Red", "Van": "White Beige Sky"}.items():
    for c in cs.split():
        JOBS["w%s_%s" % (t, c)] = (r"textures\wreck\Wreck%sRust%s_Color.png" % (t, c), 1024)
    JOBS["w%s_n" % t] = (r"textures\wreck\Wreck%sRust_Normal.png" % t, 1024)
    JOBS["w%s_r" % t] = (r"textures\wreck\Wreck%sRust_Roughness.png" % t, 512)
for k, (f, n) in JOBS.items():
    p = os.path.join(E, f)
    if not os.path.exists(p):
        print("없음", k, f); continue
    im = Image.open(p)
    im = im.convert("RGBA" if im.mode == "RGBA" else "RGB")
    if max(im.size) > n:
        im = im.resize((n * im.width // max(im.size), n * im.height // max(im.size)), Image.LANCZOS)
    im.save(os.path.join(O, k + ".png"))
print("끝", len(JOBS))
