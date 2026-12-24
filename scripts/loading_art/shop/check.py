# 로딩 화면에 넣은 모습으로 확인: python scripts/loading_art/shop/check.py <그림.png> → <그림>_화면.jpg (16:9 · 4:3 · 20:9 + 가장 크게 당겨졌을 때, 아래 어둡게·글자 자리)
# 어둡기·당김(1.04 → 1.12)·글자 자리는 게임 LoadingView 값 그대로. 글자는 자리만 보려고 넣은 것 (그림에는 안 들어감)
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
p = sys.argv[1]; im = Image.open(p).convert("RGB"); BG = np.array([11, 10, 9], np.float32)


def screen(ar, zoom, H=430, ui=True):
    W = int(H * ar); s = max(W / im.width, H / im.height) * zoom; b = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); x, y = (b.width - W) // 2, (b.height - H) // 2
    a = np.asarray(b.crop((x, y, x + W, y + H))).astype(np.float32); t = np.interp(np.arange(H) / H, [0, .4, .78, 1], [1, 1, .15, 0])[:, None, None]
    o = Image.fromarray((a * t + BG * (1 - t)).astype(np.uint8)) if ui else Image.fromarray(a.astype(np.uint8)); k = H / 720
    if ui:
        d = ImageDraw.Draw(o); F = lambda n, z: ImageFont.truetype(r"C:\Windows\Fonts\%s.ttf" % n, max(6, int(z * k)))
        d.rectangle([72 * k, (720 - 132 - 137) * k, 100 * k, (720 - 132 - 135) * k], fill=(217, 71, 47)); d.text((112 * k, (720 - 132 - 145) * k), "ENTERING RAID", font=F("arialbd", 15), fill=(232, 226, 214))
        d.text((72 * k, (720 - 132 - 122) * k), "SHOP DISTRICT", font=F("impact", 78), fill=(242, 237, 228)); d.text((72 * k, (720 - 132 - 20) * k), "30 MIN   ·   UP TO 12 PLAYERS", font=F("arial", 16), fill=(163, 156, 144))
    return o


A = [screen(16 / 9, 1.04), screen(4 / 3, 1.12), screen(20 / 9, 1.12), screen(16 / 9, 1.04, ui=False)]
S = Image.new("RGB", (max(A[0].width + A[1].width, A[2].width + A[3].width) + 10, 870), (60, 60, 60)); S.paste(A[0], (0, 0)); S.paste(A[1], (A[0].width + 10, 0)); S.paste(A[2], (0, 440)); S.paste(A[3], (A[2].width + 10, 440))
S.save(os.path.splitext(p)[0] + "_화면.jpg", quality=90)
a = np.asarray(im.resize((192, 96), Image.BOX)).astype(np.float32) @ [.2126, .7152, .0722] / 2.55; u = a[:58]
print("위 60%% 밝기 %.1f, 아주 어두운 면적(12 아래) %.1f%%, 아주 밝은 면적(90 위) %.1f%%" % (u.mean(), (u < 12).mean() * 100, (u > 90).mean() * 100))
