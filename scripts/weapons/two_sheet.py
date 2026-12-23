# 견본 한 장: 왼쪽 비스듬히 크게 + 오른쪽 앞·옆 + 머리 크게.  python two_sheet.py <비스듬.png> <앞.png> <옆.png> <머리.png> <제목> <작은 글> <나온 jpg>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
a, b, c, d, T, S, out = sys.argv[1:8]; H = 1500; F = lambda s, w=1: ImageFont.truetype('C:/Windows/Fonts/malgun%s.ttf' % ('bd' if w else ''), s); GC = np.array([float(q) for q in os.environ.get('GLOW', '1,.25,.2').split(',')]); GK = float(os.environ.get('GK', .0))
def load(f, h):
    if os.environ.get('BLOOM'): sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from glow_cmp import bloom; i = bloom(f); return i.resize((round(i.width * h / i.height), h), 3)
    i = Image.open(f).convert('RGB'); g = f.replace('.png', '_g.png')
    if GK and os.path.exists(g):
        m = Image.open(g).convert('L'); A = np.asarray(i, float) / 255
        for r, w in ((4, .55), (14, .60), (40, .55)): A = 1 - (1 - A) * (1 - np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(r * i.height / 1000)), float)[..., None] / 255 * w * GK * GC, 0, 1))
        i = Image.fromarray((A * 255).astype('uint8'))
    return i.resize((round(i.width * h / i.height), h), 3)
A = load(a, H); B, C = load(b, 960), load(c, 960); w = B.width + C.width; D = load(d, 900); D = D.resize((w, round(w * D.height / D.width)), 3); D = D.crop((0, max(0, (D.height - 540) // 2), w, max(0, (D.height - 540) // 2) + 540)); o = Image.new('RGB', (A.width + w, H), A.getpixel((3, 3))); o.paste(A, (0, 0)); o.paste(B, (A.width, 0)); o.paste(C, (A.width + B.width, 0)); o.paste(D, (A.width, 960)); g = ImageDraw.Draw(o)
g.rectangle((A.width, 962, A.width + w - 14, H - 14), outline=(150, 132, 112), width=2); g.text((44, 34), T, font=F(62), fill=(240, 232, 220)); g.text((46, 118), S, font=F(32, 0), fill=(176, 164, 150)); o.save(out, quality=93); print(o.size)
