# 확인용 묶음 그림: python view.py <그림.png> <나올.jpg> → 원본, 로딩 화면처럼 어둡게 한 것, 20:9 · 16:9 · 4:3 로 자른 것
import sys
import numpy as np
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size


def crop(r):
    w, h = (W, int(W / r)) if W / H < r else (int(H * r), H); return im.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h))


def dark(i):
    """LoadingView 의 어둠: 40% 까지 0 → 78% 에서 85% → 맨 아래 100%"""
    a = np.asarray(i).astype(np.float32); y = np.linspace(0, 1, a.shape[0]); k = np.interp(y, [0, .4, .78, 1], [0, 0, .85, 1])[:, None, None]; return Image.fromarray((a * (1 - k) + np.array([10, 9, 8]) * k).astype(np.uint8))


w = 960; A = [dark(im).resize((w, w * H // W), Image.LANCZOS)]; row = [dark(crop(r)).resize((int(210 * r), 210), Image.LANCZOS) for r in (20 / 9, 16 / 9, 4 / 3)][:3]
if len(sys.argv) > 3:
    A.insert(0, im.resize((w, w * H // W), Image.LANCZOS))
wr = sum(i.width for i in row) + 8 * 2; o = Image.new("RGB", (max(w, wr), sum(i.height for i in A) + 8 * len(A) + 210), (40, 40, 40)); y = 0
for i in A:
    o.paste(i, (0, y)); y += i.height + 8
x = 0
for i in row:
    o.paste(i, (x, y)); x += i.width + 8
o.save(sys.argv[2], quality=90); print(o.size)
