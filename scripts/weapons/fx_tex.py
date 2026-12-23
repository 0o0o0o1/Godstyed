# 데이사이드 파티클 그림 네 장 (4×4 넘김 그림, 1024): 재 조각·서리 나비·얼음/쇳조각·검은 연기.   python fx_tex.py → exports/weapons/fx/w3fx_<이름>.png + 확인용 fx_chk.jpg
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = 'D:/god/exports/weapons/fx/'; os.makedirs(OUT, exist_ok=True); C = 256; S = 4; R = np.random.default_rng(7)
def cell(): return Image.new('L', (C * S, C * S), 0)
def poly(P, w=None):
    i = cell(); d = ImageDraw.Draw(i); q = [((x * .5 + .5) * C * S, (.5 - y * .5) * C * S) for x, y in P]
    d.polygon(q, fill=255) if w is None else d.line(q, fill=255, width=max(1, int(w * C * S)), joint='curve'); return i
def arr(i, b=0.): return np.asarray((i.filter(ImageFilter.GaussianBlur(b * S)) if b else i).resize((C, C), Image.LANCZOS), 'f4') / 255
def comp(L):                                                        # [(가림, 색)] 아래부터 → 곧은 알파 RGBA, 빈 곳은 가장 가까운 색으로
    rgb = np.zeros((C, C, 3), 'f4'); a = np.zeros((C, C), 'f4')
    for m, c in L: c = np.asarray(c, 'f4'); c = c if c.ndim == 3 else np.broadcast_to(c, (C, C, 3)); rgb = rgb * (1 - m[..., None]) + c * m[..., None]; a = a + m - a * m
    base = np.asarray(L[0][1], 'f4'); base = base if base.ndim == 1 else base.reshape(-1, 3).mean(0); return np.dstack([np.where(a[..., None] > .004, rgb / np.maximum(a, .004)[..., None], base), a])
def sheet(name, F):
    o = np.zeros((C * 4, C * 4, 4), 'f4')
    for k, f in enumerate(F): o[k // 4 * C:k // 4 * C + C, k % 4 * C:k % 4 * C + C] = f
    Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype('u1')).save(f'{OUT}w3fx_{name}.png'); return o
def noise(n, f, seed):                                              # 이어지는 부드러운 무늬 0~1
    r = np.random.default_rng(seed); o = np.zeros((n, n)); fx = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(fx, fx)); z = np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(k / f) ** 2) * (k > .5); o = np.fft.ifft2(z).real; o = (o - o.mean()) / o.std(); return np.clip(o * .25 + .5, 0, 1).astype('f4')
def tumble(P, th, ax):                                              # 납작한 조각을 ax 방향 축으로 돌린 모습
    c, s = math.cos(ax), math.sin(ax); o = []
    for x, y in P: u, v = x * c + y * s, -x * s + y * c; z = v * math.sin(th); v = v * math.cos(th); k = 1 / (1 - z * .28); u *= k; v *= k; o.append((u * c - v * s, u * s + v * c))
    return o

# 1. 타는 재 조각: 울퉁불퉁한 조각 하나가 뒤집히며 돌고, 가장자리가 타들어 감
an = np.sort(R.uniform(0, 2 * math.pi, 15)); FL = [(math.cos(a) * r * 1.1, math.sin(a) * r * .74) for a, r in zip(an, R.uniform(.34, .80, 15))]; N1 = noise(C, 9, 3)
# 한쪽 끝부터 타들어 가는 길쭉한 재 (테두리만 빛나면 멀리서 속 빈 고리로 보여서 바꿈)
AS = [(-.80, -.02), (-.58, .24), (-.20, .30), (-.08, .22), (.16, .34), (.50, .22), (.84, -.14), (.42, -.18), (.30, -.30), (-.10, -.24), (-.22, -.33), (-.56, -.20)]
H1 = [(.02, .5), (-.10, .20), (.08, .10), (-.06, -.04), (.10, -.18), (-.02, -.5), (1.1, -.5), (1.1, .5)]; H2 = [(.50, .5), (.40, .20), (.52, .10), (.42, -.02), (.56, -.12), (.46, -.5), (1.1, -.5), (1.1, .5)]
AV = [[(-.62, -.16), (-.44, .02), (-.50, .22)], [(-.44, .02), (-.18, -.03), (-.12, .24)], [(-.18, -.03), (-.06, -.24)]]   # 숯의 갈라진 틈 (잎맥처럼 가운데를 잇지 말 것)
def ash(k):
    th = k / 16 * 2 * math.pi; T = lambda P: tumble(P, th, .5); m = arr(poly(T(AS))); h1 = arr(poly(T(H1)), 13) * m; h2 = arr(poly(T(H2)), 11) * m; v = np.zeros((C, C), 'f4')
    for q in AV: v = np.maximum(v, arr(poly(T(q), .014), 1.5))
    dark = np.array([.115, .085, .080]) + .16 * N1[..., None] * abs(math.cos(th)); g = arr(poly(T(H1)), 13) * arr(poly(T(AS)), 9) * .42 * (1 - m); mot = .62 + .55 * np.clip((N1 - .30) * 2.4, 0, 1)
    return comp([(g, (1., .30, .04)), (m, dark), (np.clip(h1 * mot, 0, 1), (.92, .20, .02)), (np.clip(h2 * mot, 0, 1), (1., .66, .20)), (v * m * .8, (1., .34, .05))])
# 2. 서리 나비: 레이피어 날개와 같은 뾰족한 앞날개·꼬리 달린 뒷날개, 열여섯 장에 날갯짓 한 번
FW = [(.03, .06), (.16, .34), (.42, .66), (.80, .90), (.72, .58), (.78, .40), (.58, .30), (.52, .12), (.24, .03)]; HW = [(.03, .02), (.30, -.02), (.62, -.06), (.52, -.22), (.58, -.40), (.40, -.42), (.36, -.82), (.22, -.44), (.08, -.22)]
VN = [[(.05, .08), (.34, .42), (.70, .80)], [(.05, .06), (.38, .28), (.68, .44)], [(.05, .0), (.30, -.12), (.50, -.28)], [(.05, -.02), (.22, -.28), (.34, -.66)]]
def fly(k):
    a = math.radians(46 + 32 * math.cos(k / 16 * 2 * math.pi)); L = []; bob = .05 * math.cos(k / 16 * 2 * math.pi + .6)
    def W(P, sd): return [((x * math.sin(a) * (1. if sd > 0 else .93)) * sd * .96 + y * .05, y * .80 + x * math.cos(a) * .42 + bob) for x, y in P]
    I = lambda P, s: [(.36 * (1 - s) + x * s, (.40 if P is FW else -.24) * (1 - s) + y * s) for x, y in P]
    G = np.zeros((C, C), 'f4'); out = G.copy(); inn = G.copy(); vn = G.copy()
    for sd in (-1, 1):
        for P in (HW, FW): i = poly(W(P, sd)); G = np.maximum(G, arr(i, 10)); out = np.maximum(out, arr(i)); inn = np.maximum(inn, arr(poly(W(I(P, .80), sd))))
        for q in VN: i = poly(W(q, sd), .012); vn = np.maximum(vn, arr(i))
    yy = np.linspace(1, -1, C)[:, None, None]; blue = np.array([.16, .50, .92]) * (1 - (yy + 1) / 2) + np.array([.50, .86, 1.]) * ((yy + 1) / 2); blue = np.broadcast_to(blue, (C, C, 3)).astype('f4'); body = arr(poly([(0, .20 + bob), (.030, .02 + bob), (0, -.36 + bob), (-.030, .02 + bob)]))
    return comp([(G * .34 * (1 - out), (.35, .75, 1.)), (out, (.03, .07, .15)), (inn * .95, blue), (vn * .95, (.86, .98, 1.)), (body, (.88, .98, 1.))])
# 3. 뾰족한 조각: 각진 얼음·쇳조각이 뒤집히며 번쩍임 (흰색, 게임에서 색을 입힘)
SH = [(-.14, -.86), (.13, -.30), (.20, .16), (.03, .92), (-.17, .24)]
def sliver(k):
    th = k / 16 * 2 * math.pi; q = tumble(SH, th, 1.4); m = arr(poly(q)); r = tumble([(.03, .92), (.02, -.05), (-.14, -.86)], th, 1.4); half = arr(poly(q[2:4] + r[1:] + q[1:2])); ed = arr(poly(q + q[:1], .012)); gl = max(0, math.cos(th - .5)) ** 6
    return comp([(arr(poly(q), 7) * (.22 + .45 * gl) * (1 - m), (1, 1, 1)), (m, np.array([.34, .38, .44]) + .62 * gl), (half * .9, np.array([.70, .74, .80]) + .30 * gl), (ed * .9, (1, 1, 1))])
# 4. 연기: 가늘게 찢기며 흩어지는 김 (흰색, 게임에서 검게)
def smoke():
    n = 512; y, x = np.mgrid[0:C, 0:C] / C * 2 - 1; W1, W2 = noise(n, 3, 11), noise(n, 3, 12); O = [noise(n, f, 40 + i) for i, f in enumerate((4, 8, 16, 32))]; F = []
    def at(I, u, v): u = (u % 1) * n; v = (v % 1) * n; i, j = u.astype(int), v.astype(int); fu, fv = (u - i).astype('f4'), (v - j).astype('f4'); i %= n; j %= n; i1, j1 = (i + 1) % n, (j + 1) % n; return (I[j, i] * (1 - fu) + I[j, i1] * fu) * (1 - fv) + (I[j1, i] * (1 - fu) + I[j1, i1] * fu) * fv
    for k in range(16):
        t = k / 15; s = .34 - .06 * t; u, v = x * s * 1.15, y * s * .80 + t * .05; du, dv = at(W1, u + .1, v + .2) - .5, at(W2, u + .4, v + .3) - .5; u2, v2 = u + du * .16, v + dv * .16
        d = sum(at(I, u2 + .13 * q, v2 + t * .025 * (q + 1)) * a for q, (I, a) in enumerate(zip(O, (.50, .27, .15, .08)))); ax = (x + .16 * np.sin(y * 2.6 + t * 1.2)) / (.50 + .22 * t); e = np.clip(1 - ax ** 2 - (y / .92) ** 2, 0, 1) ** .9
        a = np.clip((d * .85 + e * .55 - (.60 + .20 * t)) * 2.3, 0, 1) * np.clip(e * 2.2, 0, 1) * (1 - .30 * t); a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.2)), 'f4') / 255; F.append(np.dstack([np.clip(.62 + .9 * (d - .4), .4, 1)[..., None].repeat(3, 2).astype('f4'), a]))
    return F
if __name__ == '__main__':
    S_ = {'ash': sheet('ash', [ash(k) for k in range(16)]), 'frostfly': sheet('frostfly', [fly(k) for k in range(16)]), 'sliver': sheet('sliver', [sliver(k) for k in range(16)]), 'smoke': sheet('smoke', smoke())}
    o = np.concatenate([(v[..., :3] * v[..., 3:] + np.array([.10, .10, .14] if q != 'smoke' else [.2, .22, .3]) * (1 - v[..., 3:]))[::2, ::2] for q, v in S_.items()], 1); Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')).save(OUT + 'fx_chk.jpg', quality=92); print(o.shape)
