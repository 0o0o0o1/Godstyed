# 1타 움직임을 사용자에게 보여 줄 그림 묶기.   python scripts/rapier/motion_sheet.py → docs/handoff/레이피어사진/ 의 1타_움직임.gif · 1타_펼친그림.jpg · 고친자세_전후.jpg
#   재료 = studio_motion.lua 로 찍은 화면 (exports/anim_ref/rapier/cap/): motion_side1~3 (4×3칸, 362×262), motion_game1~3 (6×2칸, 241×394) 모두 NOTEXT, 시각은 0.02초 간격 (FRAMES = .4, 1.6, 2.8 … 41.2, 42 → 14번째 칸이 16 = 맞는 순간)
#            pose_ab (diag, 5×2칸, 위 = 고치기 전 / 아래 = 고친 뒤: 준비·1타당김·1타찌름·2타당김·2타찌름)
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); CAP = os.path.join(H, "..", "..", "exports", "anim_ref", "rapier", "cap"); OUT = os.path.normpath(os.path.join(H, "..", "..", "docs", "handoff", "레이피어사진"))
F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf" if b else "C:/Windows/Fonts/malgun.ttf", s)
def cells(name, cols, rows, w, h): return [im.crop((c * w, r * h, c * w + w, r * h + h)) for k in (1, 2, 3) for im in [Image.open(os.path.join(CAP, f"{name}{k}.jpg")).convert("RGB")] for r in range(rows) for c in range(cols)]
def still(L):      # 끝까지 안 움직이는 자리만 모든 장면의 가운데 값으로 똑같이 (화면 저장 때 생긴 얼룩을 없애 파일이 작아짐). 한 번이라도 몸·칼이 지나간 자리는 찍은 그대로 (안 그러면 희미한 선·얼룩이 남음)
    a = np.stack([np.asarray(x) for x in L]).astype(int); m = np.median(a, 0).astype(int); ok = (np.abs(a - m).max((0, 3)) < 20)[..., None]; return [Image.fromarray(np.where(ok, m, x).astype(np.uint8)) for x in a]
SIDE, GAME = still(cells("motion_side", 4, 3, 362, 262)), still(cells("motion_game", 6, 2, 241, 394)); N, HIT = len(SIDE), 16 / 60; at = lambda i: min((.4 + 1.2 * i) / 60, .7)
PHASE = [(0, "준비"), (.02, "당김"), (.14, "찌름"), (HIT, "맞고 잠깐 멈춤"), (.35, "돌아옴"), (.63, "준비")]
phase = lambda t: [n for a, n in PHASE if t >= a - 1e-6][-1]


def frame(i, tag):
    t = at(i); K = 1.3; s = SIDE[i].crop((0, 10, 362, 235)).resize((round(362 * K), round(225 * K)), Image.LANCZOS); g = GAME[i].crop((0, 85, 241, 394)); g = g.resize((round(241 * s.height / 309), s.height), Image.LANCZOS)
    im = Image.new("RGB", (s.width + g.width + 6, s.height + 62), (28, 30, 36)); im.paste(s, (0, 34)); im.paste(g, (s.width + 6, 34)); d = ImageDraw.Draw(im)
    d.text((8, 5), "옆", font=F(17), fill=(140, 200, 235)); d.text((s.width + 14, 5), "게임 시점 (등 뒤)", font=F(17), fill=(140, 200, 235)); d.text((44, 5), tag, font=F(17), fill=(255, 235, 170))
    y = im.height - 22; x = lambda q: 8 + (im.width - 16) * q / .7; d.rectangle((x(0), y + 2, x(.7), y + 8), fill=(80, 84, 94)); d.rectangle((x(0), y + 2, x(t), y + 8), fill=(90, 190, 235)); d.rectangle((x(HIT) - 2, y - 3, x(HIT) + 2, y + 13), fill=(255, 90, 80))
    d.text((160, 5), f"{t:.2f}초  {phase(t)}", font=F(17), fill=(255, 255, 255)); return im


def gif():
    fr, ms = [], []
    for tag, d in (("실제 빠르기", 20), ("실제 빠르기", 20), ("4배 느리게", 80)):
        for i in range(N): fr.append(frame(i, tag)); ms.append(d + (500 if i in (0, N - 1) else 0))
    base = Image.new("RGB", (fr[0].width, fr[0].height * 3)); [base.paste(fr[k], (0, j * fr[0].height)) for j, k in enumerate((0, 13, 25))]; base.paste((255, 90, 80), (0, 0, 90, 34)); pal = base.quantize(96, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]; p = os.path.join(OUT, "1타_움직임.gif"); q[0].save(p, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True, disposal=1); print(p, fr[0].size, round(os.path.getsize(p) / 1e6, 2), "MB")


def sheet():
    pick = [0, 3, 6, 8, 10, 11, 12, 13, 16, 20, 24, 30]; W, S, GH, CAPH = 290, 210, 372, 30; cols = 6; im = Image.new("RGB", (cols * (W + 6) + 6, 60 + 2 * (CAPH + S + GH + 14)), (28, 30, 36)); d = ImageDraw.Draw(im)
    d.text((10, 10), "서리날개 레이피어 1타 — 펼친 장면 (위 = 옆, 아래 = 게임 시점)", font=F(26), fill=(255, 255, 255))
    for n, i in enumerate(pick):
        x = 6 + (n % cols) * (W + 6); y = 56 + (n // cols) * (CAPH + S + GH + 14); t = at(i); hit = i == 13
        d.text((x + 4, y + 2), f"{t:.2f}초  " + ("맞는 순간 (0.27)" if hit else phase(t)), font=F(18), fill=(255, 120, 100) if hit else (255, 235, 170)); im.paste(SIDE[i].resize((W, S), Image.LANCZOS), (x, y + CAPH))
        g = GAME[i].crop((0, 85, 241, 394)).resize((W, GH), Image.LANCZOS); im.paste(g, (x, y + CAPH + S + 4))
    im.save(os.path.join(OUT, "1타_펼친그림.jpg"), quality=88); print("1타_펼친그림.jpg", im.size)


def ab():
    a = Image.open(os.path.join(CAP, "pose_ab.jpg")).convert("RGB"); w, h, y0, ch = 289, 394, 62, 262; im = Image.new("RGB", (5 * (w + 6) + 6 + 70, 80 + 2 * (ch + 8)), (28, 30, 36)); d = ImageDraw.Draw(im)
    d.text((10, 8), "멈춘 자세에서 고친 곳: 왼손이 몸통에 박히던 것, 1타 당김에서 앞발이 뒤로 끌리던 것", font=F(22), fill=(255, 255, 255))
    for r, t in enumerate(("전", "후")):
        d.text((16, 84 + r * (ch + 8) + ch // 2 - 20), t, font=F(30), fill=(255, 235, 170))
        for c in range(5): im.paste(a.crop((c * w, r * h + y0 - 5, c * w + w, r * h + y0 - 5 + ch)), (76 + c * (w + 6), 78 + r * (ch + 8)))
    for c, n in enumerate(("준비", "1타 당김", "1타 찌름", "2타 당김", "2타 찌름")): d.text((80 + c * (w + 6), 48), n, font=F(19), fill=(140, 200, 235))
    im.save(os.path.join(OUT, "고친자세_전후.jpg"), quality=88); print("고친자세_전후.jpg", im.size)


gif(); sheet(); ab()
