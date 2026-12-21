# 물웅덩이 Kit11 (Town2_Props.Puddles11) 물 부분만 흙탕물로 (2026-12-22, 바닥 통일 다듬기 3)
#   원인: 물 거칠기 0.03 = 거울 → 낮은 각도에서 하늘(파란 환경 반사)을 그대로 비춰 새파랗게 보임.
#   exports/puddle/Puddle_Color.png·Puddle_Roughness.png (puddle_build.py 결과) 를 읽어 물(알파 ≈ 1)만 바꿈:
#     거칠기 = max(원래, R)  (물 위 반점 0.6 은 그대로) · 색 = 원래 × MUD (회색 → 갈색 흙탕).
#   python scripts/puddle_mud_tweak.py 0.5   → exports/puddle/mud/Puddle_Roughness_r50.png + Puddle_Color_mud3.png
#   (환경 변수 PUDDLE_MUD="r,g,b" 배율 · PUDDLE_MUD_NAME 파일 이름) → upload_images.py PuddleMud
#   최종: MUD (1.38,1.2,0.98) = 물 (60,51,38) · 거칠기 0.5 → Color 71669208262912 · Roughness 99380984032213 (Normal 그대로 109106665423712)
#   시험 기록: 원래 B/R 2.36 · 거칠기 0.35+mud(1.22,1.04,.8) 1.65 · 0.5 1.41 · 0.5+mud2(1.75,1.38,.95) 1.08 (가까이선 녹슨 갈색 = 과함) · 0.5+mud3 1.35 (가까이 1.23, 어두운 젖은 물)
import sys, os
import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(__file__), "..", "exports", "puddle")
OUT = os.path.join(D, "mud"); os.makedirs(OUT, exist_ok=True)
MUD = np.array([float(v) for v in os.environ.get("PUDDLE_MUD", "1.38,1.2,0.98").split(",")])   # 회갈 (44,43,39) → 갈색 흙탕

c = np.asarray(Image.open(os.path.join(D, "Puddle_Color.png"))).astype(np.float32)
r = np.asarray(Image.open(os.path.join(D, "Puddle_Roughness.png")).convert("L")).astype(np.float32) / 255
a = c[..., 3] / 255
w = np.clip((a - 0.85) / 0.15, 0, 1)          # 물 무게 (물가 띠는 0)

c2 = c.copy()
c2[..., :3] = c[..., :3] * (1 + w[..., None] * (MUD - 1))
Image.fromarray(np.clip(c2 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, os.environ.get("PUDDLE_MUD_NAME", "Puddle_Color_mud3") + ".png"))
for s in sys.argv[1:] or ["0.5"]:
    R = float(s)
    r2 = r + w * (np.maximum(r, R) - r)
    Image.fromarray((r2 * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(OUT, "Puddle_Roughness_r%02d.png" % round(R * 100)))
m = w > 0.99
print("water px", int(m.sum()), "col", c2[..., :3][m].mean(0).round(1))
