# 이어 치기 고치기 전·후를 실제 플레이 화면으로 나란히.   python scripts/rapier/chain_sheet.py → docs/handoff/레이피어사진/ 의 이어치기_전후.gif(3배 느리게) · 이어치기_전후.jpg
#   재료: exports/anim_ref/rapier/chain/{before,after}_{stand,walk}.jpg = scripts/tests/play_strip.lua 화면 (7×5칸, 첫 클릭 뒤 .27초부터 .05초마다)
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(ROOT, "exports", "anim_ref", "rapier", "chain"); OUT = os.path.join(ROOT, "docs", "handoff", "레이피어사진")
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", s)
CW, CH = 207, 157; K = 2.1; BG = (28, 30, 36)
def cells(n):
    im = Image.open(os.path.join(D, n + ".jpg")).convert("RGB"); return [im.crop((round(c * CW) + 1, r * CH + 21, round(c * CW) + 206, r * CH + 135)) for r in range(5) for c in range(7)]
S = {(k, w): cells(f"{k}_{w}") for k in ("before", "after") for w in ("stand", "walk")}; T = [.27 + i * .05 for i in range(35)]
W, H = round(205 * K), round(114 * K); ROW = (("stand", "서서 이어 치기"), ("walk", "걸으며 이어 치기")); COL = (("before", "고치기 전", (255, 150, 130)), ("after", "지금", (140, 230, 170)))


def frame(i):
    im = Image.new("RGB", (2 * W + 18, 2 * (H + 30) + 34), BG); d = ImageDraw.Draw(im); n = min(int((T[i] + 1e-6) / .6), 2)
    for r, (w, tw) in enumerate(ROW):
        for c, (k, tk, col) in enumerate(COL):
            x, y = 6 + c * (W + 6), 4 + r * (H + 30); d.text((x + 2, y), f"{tk} · {tw}", font=F(18), fill=col); im.paste(S[k, w][i].resize((W, H), Image.LANCZOS), (x, y + 27))
    y = im.height - 24; X = lambda t: 70 + (im.width - 84) * (t - .27) / (T[-1] - .27); d.text((8, y - 5), f"{n + 1}타", font=F(18), fill=(255, 235, 170)); d.rectangle((X(.27), y + 5, X(T[-1]), y + 11), fill=(80, 84, 94)); d.rectangle((X(.27), y + 5, X(T[i]), y + 11), fill=(90, 190, 235))
    for q in (.27, .87, 1.47): d.rectangle((X(q) - 2, y, X(q) + 2, y + 16), fill=(255, 90, 80))
    return im


fr = [frame(i) for i in range(35)]; pal = fr[8].quantize(160, method=Image.Quantize.MEDIANCUT); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]; p = os.path.join(OUT, "이어치기_전후.gif")
q[0].save(p, save_all=True, append_images=q[1:], duration=[150] * 34 + [700], loop=0, optimize=True, disposal=1); print(fr[0].size, round(os.path.getsize(p) / 1e6, 2), "MB")
I = (3, 5, 6, 7, 8, 9, 10, 12); J = (17, 19, 20, 21, 22, 24, 25, 27); w, h = 205, 114; im = Image.new("RGB", (8 * (w + 4) + 64, 4 * (h + 4) * 2 // 2 + 2 * 30 + 6), BG); d = ImageDraw.Draw(im)
for r, (L, t) in enumerate(((I, "서서 1타 → 2타"), (J, "서서 2타 → 3타"))):
    y = 4 + r * (2 * (h + 4) + 30); d.text((64, y), t, font=F(18), fill=(255, 235, 170))
    for c, i in enumerate(L):
        d.text((64 + c * (w + 4) + 150, y + 3), f"{T[i]:.2f}초", font=F(14), fill=(200, 205, 215))
        for b, (k, tk, col) in enumerate(COL): im.paste(S[k, "stand"][i], (64 + c * (w + 4), y + 26 + b * (h + 4))); d.text((6, y + 70 + b * (h + 4)), "전" if b == 0 else "지금", font=F(20), fill=col)
im.save(os.path.join(OUT, "이어치기_전후.jpg"), quality=90); print(im.size); fr[8].save(os.path.join(D, "f8.png"))
