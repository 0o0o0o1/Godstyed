# 다섯 등급의 윤곽을 1초 만에 견줘 보는 간이 그림 (Blender·Studio 안 켬). Data.lua 에 뽑힌 숫자를 게임과 같은 식으로 움직여 게임 카메라로 봄
#   python burst_quick.py <out.jpg> [game|side] [때,때,...] [한 칸 폭]      나비 = 파란 날개 두 장, 얼음 조각 = 흰 선, 회색 = 나와 허수아비. 빛·찬 김·가루는 없음
import sys, os, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; VIEW = sys.argv[2] if len(sys.argv) > 2 else 'game'; WHEN = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '.09,.18,.3,.45,.6,.8,1.0').split(',')]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 260
src = open(os.path.join(H, '..', 'packages', 'Controllers', 'Vfx_FrostBurst_Data.lua'), encoding='utf-8').read(); DATA = {}
for nm, body in re.findall(r'\n\t(\w+) = \{\n(.*?)\n\t\},', src, re.S): DATA[nm] = {k: np.array(eval(v.replace('{', '[').replace('}', ']'))) for k, v in re.findall(r'\n\t\t(\w+) = (\{ \{.*?\} \}),', '\n' + body)}
unit = lambda v: v / (np.linalg.norm(v) + 1e-9); exp, sin, cos, pi = math.exp, math.sin, math.cos, math.pi
me = np.array([0, 0, 6.5]); T, a, b, d = (me + [0, 4.2, -2], math.radians(22), math.radians(14), 13) if VIEW == 'game' else (np.array([0, 4., 1.]), math.radians(8), math.radians(88), 17); EYE = T + d * np.array([sin(b) * cos(a), sin(a), cos(b) * cos(a)]); F = unit(T - EYE); R = unit(np.cross(F, [0, 1, 0])); Up = np.cross(R, F)
def scr(p): v = p - EYE; z = max(v @ F, .3); f = .5 * W * 1.2 / math.tan(math.radians(35)); return W / 2 + v @ R / z * f, W * .42 - v @ Up / z * f
def path(f, t): dt = max(t - f[0], 0); u = dt / f[1]; r = f[9] + (f[3] - f[9]) * (1 - exp(-3.8 * u)) / .978 + .5 * u; a = f[7] + f[8] * (1 - exp(-2.3 * u)) / .9; y = f[10] + f[4] * (1 - exp(-2.6 * u)) / .926 + .7 * u * u + .13 * sin(2 * pi * (f[6] + f[5] * dt - .3)) * min(1, u * 5) * f[2] / .4; return np.array([r * cos(a), max(y, .75), -r * sin(a)])
def flap(ph): ph %= 1; return 74 - 96 * (.5 - .5 * cos(pi * ph / .42)) if ph < .42 else -22 + 96 * (.5 - .5 * cos(pi * (ph - .42) / .58))
def cell(D, t):
    im = Image.new('RGB', (W * 2, int(W * 1.5)), (22, 24, 32)); g = ImageDraw.Draw(im); S = lambda p: tuple(2 * x for x in scr(np.asarray(p, 'f8')))
    for c in (np.zeros(3), me):
        for w, y0, y1 in ((1, 0, 4), (.6, 4, 5.2)): g.polygon([S(c + R * s * w + [0, y, 0]) for s, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))], fill=(58, 60, 70))
    for f in D['fly']:
        age = t - f[0]; q = age / f[1]
        if not 0 < q < 1: continue
        p0, p, p2 = path(f, t - .02), path(f, t), path(f, t + .02); v = (p2 - p0) / .04; Y = unit(v + [0, 1.1 * max(np.linalg.norm(v), 1.5), 0]); Z = unit(np.array([0, 1, 0]) - Y * Y[1]); X = np.cross(Y, Z); s = f[2] * min(1, age / .1) * (1 - .8 * max(0, (q - .5) / .5)); an = math.radians(flap(f[6] + f[5] * age))
        for k in (1, -1): o = (X * k * cos(an) + Z * sin(an)) * 2.3 * s; g.polygon([S(p + Y * .5 * s), S(p + o + Y * 1.8 * s), S(p + o * .8 - Y * .2 * s), S(p + o * .55 - Y * 1.5 * s), S(p - Y * .4 * s)], fill=(90, 180, 255) if k > 0 else (60, 140, 235))
    for r in D['ring']:
        a = t - r[1]; q = a / r[2]
        if not 0 < q < 1: continue
        A = r[5] + .55 * (1 - exp(-a / .16)); c, x, y, n = D['arc'][int(r[0]) - 1].reshape(4, 3); o = x * cos(A) + y * sin(A); sk = r[7] * (1 + 1.6 * q); p = c + o * (r[6] * (.18 + .82 * (1 - exp(-a / .062))) + .8 * q) + n * r[8] * (1 + 3 * q); p[1] = max(p[1], .12); ax = unit(np.cross(n, o) * cos(sk) + o * sin(sk) + n * .25 * r[7]); ln = r[3] * min(1, (1 - q) * 2.2) ** .7; g.line([S(p - ax * ln * .38), S(p + ax * ln * .62)], fill=(235, 245, 255), width=3)
    for r in D['spray']:
        a = t - r[0]; q = a / r[1]
        if not 0 < q < 1: continue
        dr = r[7:10]; p = r[4:7] + dr * (.5 + r[10] * (1 - exp(-6.5 * a)) / 6.5) - [0, 5 * a * a, 0]; p[1] = max(p[1], .12); ln = r[2] * min(1, (1 - q) * 2.2) ** .7; g.line([S(p - dr * ln * .38), S(p + dr * ln * .62)], fill=(170, 210, 245), width=3)
    return im.resize((W, int(W * .75)), Image.LANCZOS)
h = int(W * .75); sh = Image.new('RGB', (W * len(WHEN) + 70, h * len(DATA) + 24), (10, 11, 16)); D_ = ImageDraw.Draw(sh); font = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 14)
for i, t in enumerate(WHEN): D_.text((76 + i * W, 3), '%.2f초' % t, font=font, fill=(255, 220, 120))
for j, (nm, D) in enumerate(DATA.items()):
    D_.text((6, 30 + j * h), {'small': '언커먼', 'rare': '레어', 'epic': '에픽', 'legend': '레전더리', 'grand': '데이사\n이드'}[nm], font=font, fill=(220, 235, 250))
    for i, t in enumerate(WHEN): sh.paste(cell(D, t), (70 + i * W, 24 + j * h))
    late = max((D['fly'][:, 0] + D['fly'][:, 1]).max(), (D['ring'][:, 1] + D['ring'][:, 2]).max(), (D['spray'][:, 0] + D['spray'][:, 1]).max()); print(nm, '나비', len(D['fly']), '조각', len(D['ring']) + len(D['spray']), '마지막 %.2f초' % late)
sh.save(out, quality=90); print(sh.size)
