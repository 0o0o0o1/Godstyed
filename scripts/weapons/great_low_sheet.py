# 그레이트 소드(기본)·낫창(PRE=scy) 1~4단계 자세히 보기: 위 = 비스듬히 본 전체, 아래 = 가드 확대.   python great_low_sheet.py <나온 jpg>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; CW = 840; PRE = os.environ.get('PRE', 'low'); HA, HB = 1330, 900; N = ('1단계 · 녹슨', '2단계 · 벼린', '3단계 · 흑철', '4단계 · 균열'); o = None
for t in range(1, 5):
    a = bloom(f'{W}{PRE}{t}_2.png', 1. if t > 3 else 0.); b = bloom(f'{W}{PRE}{t}_3.png', 1. if t > 3 else 0.); bg = a.getpixel((4, 4))
    if o is None: o = Image.new('RGB', (CW * 4, HA + HB + 100), bg); d = ImageDraw.Draw(o)
    m = np.abs(np.asarray(a, int) - np.asarray(bg)).max(2) > 9; ys, xs = np.where(m); a = a.crop((xs.min(), ys.min(), xs.max(), ys.max())); k = min((CW - 40) / a.width, (HA - 40) / a.height); a = a.resize((int(a.width * k), int(a.height * k)), 3); x = (t - 1) * CW
    o.paste(a, (x + (CW - a.width) // 2, 90 + (HA - a.height) // 2)); k = HB / b.height; b = b.resize((int(b.width * k), HB), 3); c = (b.width - CW) // 2; o.paste(b.crop((c, 0, c + CW, HB)) if c >= 0 else b, (x + max(0, -c), HA + 100)); d.text((x + CW // 2, 24), N[t - 1], font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 46), fill=(240, 234, 224), anchor='ma')
o.save(sys.argv[1], quality=91); print(o.size)
