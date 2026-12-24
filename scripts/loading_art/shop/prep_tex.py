# 로딩 그림(상가)용 그림 준비: 우리 원본 그림을 줄여 exports/loading/shop/tex 에 모음 (메모리 절약)
#   python scripts/loading_art/shop/prep_tex.py
import os
from PIL import Image
E = r"D:\god\exports"; O = os.path.join(E, "loading", "shop", "tex"); os.makedirs(O, exist_ok=True)
A = r"roaddmg\scan_dl\Asphalt026C_4K-JPG\Asphalt026C_4K-JPG_"
W = r"textures\warehouse\%s_Color.png"
JOBS = {"asphalt_c": (A + "Color.jpg", 2048), "asphalt_n": (A + "NormalGL.jpg", 2048),
        "conc_c": (r"textures\overpass\base_Color.png", 1024), "conc_n": (r"textures\overpass\base_Normal.png", 1024),
        "plas_c": (r"textures\villa\plaster_Color.png", 1024), "shut_c": (r"textures\shopstrip\shutter_Color.png", 1024),
        "metal_c": (r"textures\shopstrip\metal_Color.png", 512), "rust_c": (r"textures\rustdark\RustDark_Color.png", 1024),
        "board_c": (r"boarded\BD_Board_Color.png", 2048), "board_n": (r"boarded\BD_Board_Normal.png", 1024), "ply_c": (r"boarded\BD_Ply_Color.png", 2048), "ply_n": (r"boarded\BD_Ply_Normal.png", 1024),
        "rd1_c": (r"roaddmg\RoadDmg_Color.png", 1024), "rd1_n": (r"roaddmg\RoadDmg_Normal.png", 1024),
        "rd2_c": (r"roaddmg\RoadDmg2_Color.png", 1024), "rd2_n": (r"roaddmg\RoadDmg2_Normal.png", 1024),
        "paint_c": (r"roadpaint\RoadPaint_Color.png", 1024), "wr_c": (r"wallrubble\WR_Color_White.png", 1024), "wr_n": (r"wallrubble\WR_Normal.png", 1024),
        "kit9_c": (r"furniture\Kit9_Color.png", 1024), "kit9_n": (r"furniture\Kit9_Normal.png", 1024), "pave_c": (r"roaddmg\scan_dl\PavingStones112_2K-JPG\PavingStones112_2K-JPG_Color.jpg", 1024),
        "k16m_c": (r"abandoned\K16_Metal_Color.png", 1024), "k16s_c": (r"abandoned\K16_Soft_Color.png", 1024), "drum_c": (r"barricade\BC_Drum_Color.png", 1024), "drum_n": (r"barricade\BC_Drum_Normal.png", 1024),
        "wfloor_c": (r"textures\warehouse\floor_Color.png", 1024), "stw_c": (r"textures\stall\StallSteel_Color_DirtyWhite.png", 1024), "stb_c": (r"textures\stall\StallSteel_Color_FadedBlue.png", 1024), "str_c": (r"textures\stall\StallSteel_Color_RustRed.png", 1024)}
for n in "box board drum steel wood wrap metal shelf rubber fork dark".split():
    JOBS["wp_" + n] = (W % n, 1024)
for i in range(1, 7):
    JOBS["sign%d" % i] = (r"textures\shopstrip\sign%d_Color.png" % i, 512)
for t, cs in {"Sedan": "Red White Blue", "Hatch": "Green Yellow White", "Pickup": "Blue Gray Red", "Van": "White Beige Sky"}.items():
    for c in cs.split():
        JOBS["w%s_%s" % (t, c)] = (r"textures\wreck\Wreck%sRust%s_Color.png" % (t, c), 2048)
    JOBS["w%s_n" % t] = (r"textures\wreck\Wreck%sRust_Normal.png" % t, 1024)
    JOBS["w%s_r" % t] = (r"textures\wreck\Wreck%sRust_Roughness.png" % t, 1024)
miss = []
for k, (f, n) in JOBS.items():
    p = os.path.join(E, f)
    if not os.path.exists(p):
        miss.append(k); continue
    im = Image.open(p); im = im.convert("RGBA" if im.mode == "RGBA" else "RGB")
    if max(im.size) > n:
        im = im.resize((n * im.width // max(im.size), n * im.height // max(im.size)), Image.LANCZOS)
    im.save(os.path.join(O, k + ".png"))
print("끝", len(JOBS) - len(miss), "없음", miss)
