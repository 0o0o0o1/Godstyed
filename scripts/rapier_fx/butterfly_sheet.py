# 나비 견본 비교 그림·움직이는 그림: butterfly_render.py 결과 → docs/handoff/레이피어사진/나비견본_*.   python butterfly_sheet.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); I = os.path.join(R, 'exports', 'rapier_fx'); O = os.path.join(R, 'docs', 'handoff', '레이피어사진')
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', s)
NAME = {'0': '지금 게임의 나비', 'a': '1번  무기 날개', 'b': '2번  얼음 칼날', 'c': '3번  서리 혼'}; NOTE = {'0': '정면만 있는 납작한 그림', 'a': '레이피어 날개와 똑같은 모양', 'b': '얼음 칼날에 얇게 언 막', 'c': '비치는 날개, 끝이 가루로 흩어짐'}
def bg(w, h, day): y = np.linspace(0, 1, h)[:, None, None]; a, b = ((150, 158, 160), (112, 112, 104)) if day else ((22, 26, 36), (10, 11, 16)); return np.broadcast_to(np.array(a) * (1 - y) + np.array(b) * y, (h, w, 3)).astype('f4') / 255
def comp(im, day, glow=.55):                                        # 배경 위에 얹고 빛 번짐 조금 (게임의 Bloom 흉내)
    p = np.asarray(im.convert('RGBA'), 'f4') / 255; c, a = p[..., :3], p[..., 3:]; x = bg(im.width, im.height, day) * (1 - a) + c * a
    L = Image.fromarray((np.clip(c * a * np.clip(c.max(-1, keepdims=True) * 1.6 - .75, 0, 1), 0, 1) * 255).astype('u1')); g = sum(np.asarray(L.filter(ImageFilter.GaussianBlur(r)), 'f4') / 255 * w for r, w in ((3, .8), (10, 1.1))); g = g * glow * (.45 if day else 1)
    return Image.fromarray((np.clip(1 - (1 - x) * (1 - np.clip(g, 0, 1)), 0, 1) * 255).astype('u1'))
W, SW = 560, (560, 457); im = Image.new('RGB', (W * 4, 74 + 330 + 330 + SW[1] * 2), (10, 11, 16)); d = ImageDraw.Draw(im)
for k, v in enumerate('0abc'):
    x = k * W; d.text((x + 18, 10), NAME[v], font=F(27), fill=(235, 242, 250)); d.text((x + 18, 46), NOTE[v], font=F(17), fill=(140, 170, 205))
    if v == '0': s = Image.open(os.path.join(R, 'exports', 'weapons', 'fx', 'w3fx_frostfly.png')); one = Image.new('RGBA', (560, 330)); c = s.crop((0, 0, 256, 256)).resize((250, 250)); one.paste(c, (155, 40), c); c = s.crop((512, 256, 768, 512)).resize((250, 250)); two = Image.new('RGBA', (560, 330)); two.paste(c, (155, 40), c)
    else: f = lambda n, i: Image.open(os.path.join(I, f'r_{v}_flap_{n:02d}.png')).crop((i * 375, 0, i * 375 + 375, 420)).resize((295, 330), Image.LANCZOS); one, two = Image.new('RGBA', (560, 330)), Image.new('RGBA', (560, 330)); one.paste(f(3, 0), (-12, 0)); one.paste(f(3, 3), (270, 0)); two.paste(f(13, 1), (-8, 0)); two.paste(f(1, 2), (270, 0))
    im.paste(comp(one, 0), (x, 74)); im.paste(comp(two, 0), (x, 404)); s = Image.open(os.path.join(I, f'r_{v}_swarm.png')).crop((205, 112, 965, 732)).resize(SW, Image.LANCZOS); im.paste(comp(s, 0), (x, 734)); im.paste(comp(s, 1), (x, 734 + SW[1]))
for y, t in ((744, '퍼질 때 (어두운 곳)'), (744 + SW[1], '퍼질 때 (밝은 낮)')): d.text((18, y), t, font=F(18), fill=(255, 255, 255))
im.save(os.path.join(O, '나비견본_비교.jpg'), quality=90)
G = []
for f in range(16):
    g = Image.new('RGB', (1000, 3 * 284), (10, 11, 16))
    for r, v in enumerate('abc'): c = comp(Image.open(os.path.join(I, f'r_{v}_flap_{f:02d}.png')).resize((1000, 280), Image.LANCZOS), 0); ImageDraw.Draw(c).text((12, 6), NAME[v], font=F(19), fill=(225, 235, 248)); g.paste(c, (0, r * 284))
    G.append(g)
pal = Image.fromarray(np.vstack([np.asarray(G[i]) for i in (0, 5, 10)])).quantize(200); G = [g.quantize(palette=pal, dither=0) for g in G]; G[0].save(os.path.join(O, '나비견본_날갯짓.gif'), save_all=True, append_images=G[1:], duration=50, loop=0, optimize=True)
