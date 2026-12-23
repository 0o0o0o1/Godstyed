# 그레이트 소드 1~6단계를 같은 축척·같은 가드 높이로 한 줄에.  python great_line.py <나온 jpg> [실루엣 1]     5·6단계 그림은 lineup.sh 가 만든 ln_sword_great_*.png
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; H = 1500; sil = len(sys.argv) > 2; N = ('녹슨 그레이트 소드', '벼린 그레이트 소드', '흑철의 그레이트 소드', '균열의 그레이트 소드', '심연의 그레이트 소드', '종언의 그레이트 소드'); G = ('커먼', '언커먼', '레어', '에픽', '레전더리', '데이사이드'); I = []
for t in range(1, 7):
    i = bloom(f'{W}low{t}_0.png' if t < 5 else f'{W}ln_sword_great_{t}.png', 1. if t > 3 else 0.); i = i.resize((round(i.width * H / i.height), H), 3); a = np.asarray(i, int); m = np.abs(a - a[4, 4]).max(2) > 9; bg = tuple(int(v) for v in a[4, 4]); xs = np.where(m.any(0))[0]
    if sil: i = Image.fromarray(np.where(m[..., None], 215, 18).astype('uint8').repeat(3, 2))
    I.append(i.crop((max(0, xs.min() - 10), 0, min(i.width, xs.max() + 10), H)))
gap = 74; o = Image.new('RGB', (sum(i.width for i in I) + gap * 5 + 160, H + 170), (18, 18, 18) if sil else bg); d = ImageDraw.Draw(o); F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('malgunbd.ttf' if b else 'malgun.ttf'), s); x = 80
for t, i in enumerate(I):
    o.paste(i, (x, 10)); c = x + i.width / 2; d.text((c, H + 22), f'{t + 1}단계 · {G[t]}', font=F(40), fill=(240, 234, 224), anchor='ma'); d.text((c, H + 80), N[t], font=F(31, False), fill=(178, 166, 196), anchor='ma'); x += i.width + gap
o.save(sys.argv[1], quality=92); print(o.size)
