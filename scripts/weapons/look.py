# 확인용: python look.py <나온 jpg> <높이> <파일 이름…>  → exports/weapons/ 의 그림을 빛 번짐 얹어 나란히
import sys, os
from glow_cmp import bloom
from PIL import Image
W = 'D:/god/exports/weapons/'; H = int(sys.argv[2]); I = [bloom(W + f + '.png', 1. if os.path.exists(W + f + '_g.png') else 0.) for f in sys.argv[3:]]; I = [i.resize((round(i.width * H / i.height), H), 3) for i in I]; o = Image.new('RGB', (sum(i.width for i in I), H)); x = 0
for i in I: o.paste(i, (x, 0)); x += i.width
o.save(W + sys.argv[1], quality=90); print(o.size)
