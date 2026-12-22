# 견본 판: python sheet.py kind:rune ... → _sample.png (맨 왼쪽은 기존 라이트)
import sys, finish
from PIL import Image
L = [a.split(':') for a in sys.argv[1:]]; c = 420; W = Image.new('RGB', ((len(L) + 1) * c, c + 300), (24, 26, 32))
def put(p, x, y, s): im = Image.open(p).convert('RGBA').resize((s, s), Image.LANCZOS); W.paste(im, (x, y), im)
put('exports/icons/Relic_blade_tempest.png', 5, 5, 410); put('exports/icons/Relic_blade_tempest.png', 330, c + 60, 64)
for i, (k, r) in enumerate(L):
    x = (i + 1) * c; p = finish.relic(k, r); put(p, x + 5, 5, 410); put(p, x + 330, c + 60, 64); p = finish.skill(k, r); put(p, x + 20, c + 5, 280); put(p, x + 340, c + 160, 50); put(p, x + 350, c + 235, 32)
W.save('exports/icons/rune3d/_sample.png')
