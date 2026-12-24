# 2번 스킬 동작을 움직이는 그림으로.   python scripts/rapier/flurry_sheet.py → docs/handoff/레이피어사진/2번스킬_동작.gif (실제 빠르기 두 번 → 4배 느리게 한 번)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from flurry import *
from preview import *
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
CAM["side"] = (V(-60, -.2, -3.2), V(0, -.2, -3.2), 0, 8.0)
W, H = 460, 300; HF = [round(h * 60) for h in HITS]; OUT = os.path.join(ROOT, "docs", "handoff", "레이피어사진", "2번스킬_동작.gif")
def cell(i):
    s, _ = pose_at(min(i / 60, END)); return [cv2.resize(render(s, v, W * 2, H * 2), (W, H), interpolation=cv2.INTER_AREA) for v in ("side", "zoom")]
if __name__ == "__main__":
    n = round(END * 60) + 1
    with ProcessPoolExecutor(8) as ex: C = list(ex.map(cell, range(n)))
    f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 19); out, dur = [], []
    def add(i, slow, d):
        im = Image.new("RGB", (W * 2 + 6, H + 34), (24, 26, 32)); [im.paste(Image.fromarray(c), (k * (W + 6), 34)) for k, c in enumerate(C[i])]; g = ImageDraw.Draw(im)
        g.text((10, 5), "4배 느리게" if slow else "실제 빠르기", font=f, fill=(255, 226, 150)); hit = sum(i >= h for h in HF); near = [k for k, h in enumerate(HF) if 0 <= i - h <= (4 if k < 3 else 14)]
        for k in range(4): x = W + 60 + k * 92; g.text((x, 5), ("빠르게 " + str(k + 1)) if k < 3 else "강하게", font=f, fill=(140, 220, 255) if k in near else (235, 235, 235) if k < hit else (95, 98, 108))
        out.append(im); dur.append(d)
    for _ in range(2):
        for i in range(0, n, 2): add(i, False, 30 if (i // 2) % 3 else 40)
        dur[-1] = 450
    for i in range(0, 62): add(i, True, 70)
    for i in range(62, n, 2): add(i, True, 70)
    dur[-1] = 700; pal = out[len(out) // 2].quantize(96, dither=0); q = [o.quantize(palette=pal, dither=0) for o in out]; q[0].save(OUT, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True); print(os.path.getsize(OUT) // 1024, "KB", len(q))
    pick = [0, 4, 8, 11, 14, 17, 20, 24, 28, 31, 33, 35]; sh = Image.new("RGB", (6 * 330, 2 * 215)); [sh.paste(Image.fromarray(C[i][0]).resize((330, 215)), ((k % 6) * 330, k // 6 * 215)) for k, i in enumerate(pick)]; sh.save(os.path.join(ROOT, "exports", "anim_ref", "rapier", "flurry", "check.jpg"))
