# 그레이트 소드(기본)·낫창(PRE=scy)·배틀엑스(PRE=axe)·망치(PRE=ham) 1~6단계를 같은 축척·같은 가드 높이로 한 줄에.  python great_line.py <나온 jpg> [실루엣 1]     5·6단계 그림은 lineup.sh 가 만든 ln_sword_great_*.png
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; H = 1500; sil = len(sys.argv) > 2; PRE = os.environ.get('PRE', 'low'); SET = {'kat': ('', '녹슨 카타나|벼린 카타나|흑철의 카타나|균열의 카타나|피안화|만개한 피안화'), 'rap': ('', '녹슨 레이피어|벼린 레이피어|흑철의 레이피어|균열의 레이피어|서리 나비|서리 나비의 여왕'), 'whp': ('', '녹슨 사슬검|벼린 사슬검|흑철의 사슬검|균열의 사슬검|호박 전갈|호박 전갈의 왕'), 'mac': ('', '녹슨 철퇴|벼린 철퇴|흑철의 철퇴|균열의 철퇴|별똥별|추락한 별'), 'scy': ('ln_sword_scythe_', '녹슨 낫창|벼린 낫창|흑철의 낫창|균열의 낫창|보라 낫창|보라 낫창'), 'axe': ('ln_sword_axe_', '녹슨 배틀엑스|벼린 배틀엑스|흑철의 배틀엑스|균열의 배틀엑스|백야의 배틀엑스|단죄의 배틀엑스'), 'ham': ('ln_sword_hammer_', '녹슨 전쟁 망치|벼린 전쟁 망치|흑철의 전쟁 망치|균열의 전쟁 망치|전쟁 망치|전쟁 망치')}; LN, N = SET.get(PRE, ('ln_sword_great_', '녹슨 그레이트 소드|벼린 그레이트 소드|흑철의 그레이트 소드|균열의 그레이트 소드|심연의 그레이트 소드|종언의 그레이트 소드')); N = N.split('|'); G = ('커먼', '언커먼', '레어', '에픽', '레전더리', '데이사이드'); I = []
for t in range(1, 7):
    i = bloom(f'{W}{PRE}{t}_0.png' if t < 5 or not LN else f'{W}{LN}{t}.png', 1. if t > 3 else 0.); i = i.resize((round(i.width * H / i.height), H), 3); a = np.asarray(i, int); m = np.abs(a - a[4, 4]).max(2) > 9; bg = tuple(int(v) for v in a[4, 4]); xs = np.where(m.any(0))[0]
    if t > 4 and PRE == 'ham': i = Image.fromarray(np.maximum(a, np.array(bg0)).astype('uint8')); bg = bg0      # 망치 5·6단계 그림은 바탕이 검정이라 다른 단계 바탕색에 맞춤
    bg0 = bg
    if sil: i = Image.fromarray(np.where(m[..., None], 215, 18).astype('uint8').repeat(3, 2))
    I.append(i.crop((max(0, xs.min() - 10), 0, min(i.width, xs.max() + 10), H)))
gap = 74; o = Image.new('RGB', (sum(i.width for i in I) + gap * 5 + 160, H + 170), (18, 18, 18) if sil else bg); d = ImageDraw.Draw(o); F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('malgunbd.ttf' if b else 'malgun.ttf'), s); x = 80
for t, i in enumerate(I):
    o.paste(i, (x, 10)); c = x + i.width / 2; d.text((c, H + 22), f'{t + 1}단계 · {G[t]}', font=F(40), fill=(240, 234, 224), anchor='ma'); d.text((c, H + 80), N[t], font=F(31, False), fill=(178, 166, 196), anchor='ma'); x += i.width + gap
o.save(sys.argv[1], quality=92); print(o.size)
