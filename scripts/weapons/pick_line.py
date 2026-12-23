# 고르는 견본: 안마다 5·6단계를 나란히 놓고 사이에 세로 줄.   python pick_line.py <나올 jpg> "<안 이름>|<그림 앞이름>|<5단계 이름>|<6단계 이름>" ["..." ...]
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; H = 1500; F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('malgunbd.ttf' if b else 'malgun.ttf'), s); G = []
for q in sys.argv[2:]:
    nm, pre, *lb = q.split('|'); L = []
    for t, l in zip((5, 6), lb):
        i = bloom(f'{W}{pre}{t}_0.png', 1.); i = i.resize((round(i.width * H / i.height), H), 3); a = np.asarray(i, int); bg = tuple(int(v) for v in a[4, 4]); xs = np.where((np.abs(a - a[4, 4]).max(2) > 9).any(0))[0]; L.append((t, l, i.crop((max(0, xs.min() - 10), 0, min(i.width, xs.max() + 10), H))))
    G.append((nm, L))
cw = lambda i: max(i.width, 330); w = sum(sum(cw(i) for *_, i in L) + 90 + 180 for _, L in G); o = Image.new('RGB', (w, H + 290), bg); d = ImageDraw.Draw(o); x = 0
for k, (nm, L) in enumerate(G):
    gw = sum(cw(i) for *_, i in L) + 270; d.text((x + gw / 2, 26), nm, font=F(52), fill=(255, 222, 226), anchor='ma'); p = x + 90
    if k: d.line([(x, 60), (x, H + 240)], fill=(70, 62, 84), width=3)
    for t, l, i in L:
        c = p + cw(i) / 2; o.paste(i, (round(c - i.width / 2), 120)); d.text((c, H + 136), f'{t}단계 · ' + ('레전더리' if t == 5 else '데이사이드'), font=F(38), fill=(240, 234, 224), anchor='ma'); d.text((c, H + 194), l, font=F(31, False), fill=(178, 166, 196), anchor='ma'); p += cw(i) + 90
    x += gw
o.save(sys.argv[1], quality=92); print(o.size)
