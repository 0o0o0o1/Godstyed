import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; H = 1500; bg = None; I = []
for w, n5, n6 in (('sword_hammer', '전쟁 망치', '전쟁 망치'), ('sword_scythe', '보라 낫창', '보라 낫창'), ('sword_great', '심연의 그레이트 소드', '종언의 그레이트 소드')):
    for t, n in ((5, n5), (6, n6)):
        i = bloom(f'{W}ln_{w}_{t}.png') if w != 'sword_hammer' else Image.open(f'{W}ln_{w}_{t}.png').convert('RGB'); a = np.asarray(i, int); c = a[4, 4]; bg = tuple(int(v) for v in c) if w == 'sword_scythe' and t == 5 else bg
        m = np.abs(a - c).max(2) > 14; ys, xs = np.where(m); i = i.crop((max(0, xs.min() - 14), max(0, ys.min() - 8), xs.max() + 14, ys.max() + 8)); I.append((i.resize((round(i.width * H / i.height), H), 3), n, t))
gap, pair, top = 70, 150, 90; Wd = sum(i.width for i, *_ in I) + gap * 3 + pair * 2 + 180; o = Image.new('RGB', (Wd, H + top + 190), bg); d = ImageDraw.Draw(o); F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('malgunbd.ttf' if b else 'malgun.ttf'), s); x = 90
for k, (i, n, t) in enumerate(I):
    i = Image.fromarray(np.maximum(np.asarray(i), np.array(bg, 'uint8')))       # 망치 배경(검정)을 나머지와 같게
    o.paste(i, (x, top)); c = x + i.width / 2; d.text((c, H + top + 42), n, font=F(40), fill=(240, 234, 224), anchor='ma'); d.text((c, H + top + 98), f'{t}단계 · ' + ('레전더리' if t == 5 else '데이사이드'), font=F(32, False), fill=(178, 166, 196), anchor='ma'); x += i.width + (gap if k % 2 == 0 else pair)
o.save(W + '여섯자루_한줄.jpg', quality=92); print(o.size)
