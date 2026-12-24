# 썸네일 합격 검사 (기획서 6절): python scripts/thumbnail/check.py <그림.png> [저장할 앞머리]
# 밝기 = 192x108 로 줄여 0.2126R+0.7152G+0.0722B 평균 x100 (40~55), 아주 어두운 면적 = 그 값이 12 아래인 칸의 비율 (10% 아래)
import sys, os
import numpy as np
from PIL import Image, ImageDraw

L = np.array([.2126, .7152, .0722])


def stat(im):
    n = np.asarray(im.convert("RGB").resize((192, 108))) / 255.0
    lum = n @ L
    mx, mn = n.max(2), n.min(2)
    return dict(밝기=round(float(lum.mean()) * 100, 1), 어두운면적=round(float((lum < .12).mean()) * 100, 1),
                대비=round(float(lum.std()) * 100, 1), 진하기=round(float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean()) * 100, 1))


if __name__ == "__main__":
    p = sys.argv[1]
    im = Image.open(p).convert("RGB")
    s = stat(im)
    ok = 40 <= s["밝기"] <= 55 and s["어두운면적"] < 10
    print(p, im.size, "%.2fMB" % (os.path.getsize(p) / 1048576), s, "합격" if ok else "불합격")
    if len(sys.argv) > 2:
        out = sys.argv[2]
        im.resize((190, 107), Image.LANCZOS).save(out + "_190.png")
        g = im.copy(); d = ImageDraw.Draw(g); w, h = g.size
        for x in range(0, w, 24):
            d.line((x, h * .85, x + 12, h * .85), fill="white", width=max(1, h // 360))
        g.save(out + "_line.jpg", quality=88)
