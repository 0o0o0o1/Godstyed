# 여백을 잘라 크게 나란히: python row.py <나올 jpg> <줄 높이> <그림 이름…>   줄을 바꾸려면 '+', 줄 이름은 '이름=글'
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; H = int(sys.argv[2]); rows = [[]]; cap = ['']; BG = None
for f in sys.argv[3:]:
    if f == '+': rows.append([]); cap.append(''); continue
    if f.startswith('이름='): cap[-1] = f[3:]; continue
    i = bloom(W + f + '.png', 1.); a = np.asarray(i, int); BG = BG or tuple(int(v) for v in a[4, 4]); m = np.abs(a - a[4, 4]).max(2) > 9; xs = np.where(m.any(0))[0]; i = Image.fromarray(np.maximum(a, np.array(BG)).astype('uint8')); i = i.crop((max(0, xs.min() - 26), 0, min(i.width, xs.max() + 26), i.height)); rows[-1].append(i.resize((round(i.width * H / i.height), H), 3))
w = max(sum(i.width for i in r) for r in rows); o = Image.new('RGB', (w, H * len(rows)), BG); d = ImageDraw.Draw(o)
for n, r in enumerate(rows):
    g = (w - sum(i.width for i in r)) / len(r); x = g / 2
    for i in r: o.paste(i, (round(x), n * H)); x += i.width + g
    if cap[n]: d.text((26, n * H + 18), cap[n], (205, 208, 220), ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', max(20, H // 26)))
o.save(W + sys.argv[1], quality=91); print(o.size)
