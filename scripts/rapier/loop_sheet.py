# 서 있기·걷기·달리기를 사용자에게 보여 줄 그림 묶기.   python scripts/rapier/loop_sheet.py → docs/handoff/레이피어사진/ 의 서있기.gif · 걷기.gif · 달리기.gif · 서있기·걷기·달리기_펼친그림.jpg
#   재료 = 올린 동작을 studio_clip.lua 로 세워 찍은 화면 (exports/anim_ref/rapier/cap/, 1449×788, NOTEXT, 걷기·달리기는 SPEED 11·18)
#          <동작>_side1·2 (4×3칸), <동작>_game1·2 (6×2칸). 칸마다 한 바퀴를 24로 나눈 시각 (FRAMES = 길이×60×칸/24)
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); CAP = os.path.join(H, "..", "..", "exports", "anim_ref", "rapier", "cap"); OUT = os.path.normpath(os.path.join(H, "..", "..", "docs", "handoff", "레이피어사진"))
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", s)
CLIPS = {"idle": ("서 있기", "서있기", 4.8, 1), "walk": ("걷기", "걷기", 1.018, 2), "sprint": ("달리기", "달리기", .757, 2)}      # 이름, 파일, 한 바퀴(초), 실제 빠르기로 되풀이하는 수
N = 24


def cells(name, cols, rows):
    L = []
    for k in (1, 2):
        im = Image.open(os.path.join(CAP, f"{name}{k}.jpg")).convert("RGB"); w, h = im.width // cols, im.height // rows
        L += [im.crop((c * w, r * h, c * w + w, r * h + h)) for r in range(rows) for c in range(cols)]
    return L


def frame(S, G, i, label, tag, sec):
    s = S[i].resize((round(S[i].width * 1.3), round(S[i].height * 1.3)), Image.LANCZOS); g = G[i].crop((0, 40, G[i].width, G[i].height)); g = g.resize((round(g.width * s.height / g.height), s.height), Image.LANCZOS)
    im = Image.new("RGB", (s.width + g.width + 6, s.height + 34), (28, 30, 36)); im.paste(s, (0, 34)); im.paste(g, (s.width + 6, 34)); d = ImageDraw.Draw(im)
    d.text((8, 5), f"{label} — 옆", font=F(17), fill=(140, 200, 235)); d.text((s.width - 130, 5), tag, font=F(17), fill=(255, 235, 170)); d.text((s.width + 14, 5), "게임 시점 (등 뒤)", font=F(17), fill=(140, 200, 235)); return im


def gif(key):
    label, out, sec, loops = CLIPS[key]; S, G = cells(key + "_side", 4, 3), cells(key + "_game", 6, 2); fr, ms = [], []
    for tag, slow, n in (("실제 빠르기", 1, loops), ("3배 느리게", 3, 1)) if key != "idle" else (("실제 빠르기", 1, 1),):
        at = np.round(np.arange(N * n + 1) * sec * slow / N * 100) * 10      # gif 는 0.01초 단위 → 쌓인 시각을 맞춰 전체 길이가 어긋나지 않게
        for i in range(N * n): fr.append(frame(S, G, i % N, label, tag, sec)); ms.append(int(at[i + 1] - at[i]))
    base = Image.new("RGB", (fr[0].width, fr[0].height * 3)); [base.paste(fr[k], (0, j * fr[0].height)) for j, k in enumerate((0, 8, 16))]; pal = base.quantize(112, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]; p = os.path.join(OUT, out + ".gif"); q[0].save(p, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True, disposal=1); print(out + ".gif", fr[0].size, len(fr), "장", sum(ms) / 1000, "초", round(os.path.getsize(p) / 1e6, 2), "MB")
    return S, G


def sheet(D):
    W, SH, GH = 230, 166, 330; pick = range(0, N, 3); im = Image.new("RGB", (8 * (W + 5) + 5, 44 + 3 * (30 + SH + GH + 12)), (28, 30, 36)); d = ImageDraw.Draw(im); d.text((10, 7), "서리날개 레이피어 — 한 바퀴를 여덟 장으로 (위 = 옆, 아래 = 게임 시점)", font=F(23), fill=(255, 255, 255))
    for r, (key, (S, G)) in enumerate(D.items()):
        for c, i in enumerate(pick):
            x, y = 5 + c * (W + 5), 42 + r * (30 + SH + GH + 12); d.text((x + 4, y + 2), f"{CLIPS[key][0]} {CLIPS[key][2] * i / N:.2f}초", font=F(17), fill=(255, 235, 170)); im.paste(S[i].resize((W, SH), Image.LANCZOS), (x, y + 30)); im.paste(G[i].crop((0, 48, G[i].width, G[i].height)).resize((W, GH), Image.LANCZOS), (x, y + 33 + SH))
    im.save(os.path.join(OUT, "서있기·걷기·달리기_펼친그림.jpg"), quality=88); print("펼친그림", im.size)


sheet({k: gif(k) for k in CLIPS})
