# 배틀엑스 확인용: python axe_look.py <나온 jpg> <방향> <단계…>
import sys
from glow_cmp import bloom
from PIL import Image
W = 'D:/god/exports/weapons/'; I = [bloom(f'{W}axe{t}_{sys.argv[2]}.png') for t in sys.argv[3:]]; o = Image.new('RGB', (sum(i.width for i in I), I[0].height)); x = 0
for i in I: o.paste(i, (x, 0)); x += i.width
o.save(W + sys.argv[1], quality=92); print(o.size)
