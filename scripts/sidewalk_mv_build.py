# ⑦-3 인도 바닥: ambientCG PavingStones112 (CC0) → Roblox MaterialVariant 용 1024 맵
# 실행: python -E -P D:/god/scripts/sidewalk_mv_build.py
# 결과: exports/sidewalk/SW_{Color,Normal,Roughness}.png
#  - Color = 스캔 Color × AO^AO_POW (MaterialVariant 에 AO 칸이 없어 줄눈 깊이가 빠지므로)
#  - Normal = GL (Roblox 는 OpenGL 형식)
#  - 한 장 = 5×5 판, StudsPerTile 10 → 판 하나 2 스터드
import os
import numpy as np
from PIL import Image

SRC = r"D:/god/exports/roaddmg/scan_dl/PavingStones112_2K-JPG/PavingStones112_2K-JPG_"
OUT = r"D:/god/exports/sidewalk"
N = 1024
AO_POW = 0.8
os.makedirs(OUT, exist_ok=True)

def load(name, mode="RGB"):
    return Image.open(SRC + name + ".jpg").convert(mode).resize((N, N), Image.LANCZOS)

col = np.asarray(load("Color"), np.float32) / 255.0
ao = np.asarray(load("AmbientOcclusion", "L"), np.float32) / 255.0
lin = col ** 2.2 * (ao[..., None] ** AO_POW)
Image.fromarray(np.clip(lin ** (1 / 2.2) * 255 + 0.5, 0, 255).astype(np.uint8)).save(OUT + "/SW_Color.png")
load("NormalGL").save(OUT + "/SW_Normal.png")
load("Roughness", "L").save(OUT + "/SW_Roughness.png")
print("ok", N, "mean col", (lin ** (1 / 2.2)).mean(axis=(0, 1)))
