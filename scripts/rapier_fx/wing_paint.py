# 서리 나비 날개 그림 세 가지 (레이피어 스킬 견본, 2026-12-24).  python wing_paint.py → exports/rapier_fx/wing_<a|b|c>_<fore|hind>.png + wing_chk.jpg
#   a = 무기 날개: 레이피어 날개 가드(one_rapier.py 의 FORE·HIND)와 같은 모양, 검은 쇠 테 + 면이 갈린 푸른 유리 + 빛줄기
#   b = 얼음 결정: 테 없이 뿌리에서 자란 얼음. 갈라진 면, 서리 가지, 하얗게 언 가장자리
#   c = 서리 혼: 부드러운 나비 윤곽, 비치는 막 + 가는 빛 맥, 가장자리가 서리 가루로 흩어짐
# 좌표: 무기 코드와 같은 (바깥 x, 아래 y). 그림 한 장 = x -20~300, y 는 앞날개 -300~20 / 뒷날개 -90~230 (320 x 320)
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'exports', 'rapier_fx'); os.makedirs(OUT, exist_ok=True)
N, S = 1536, 1536 / 320
ORG = {'fore': (-20, -300), 'hind': (-20, -90)}

FORE = ([[(8, -14), (52, -92), (126, -186), (236, -286)], [(236, -286), (216, -214), (184, -164)], [(184, -164), (194, -140), (222, -116)], [(222, -116), (150, -80), (78, -28), (8, 2)]],
    [([(28, -42), (70, -112), (134, -188), (212, -258)], [(28, -42), (86, -98), (150, -168), (212, -258)]), ([(36, -38), (94, -92), (154, -158), (194, -214)], [(36, -38), (76, -66), (134, -116), (172, -160), (194, -214)]), ([(42, -32), (80, -58), (136, -106), (196, -120)], [(42, -32), (86, -42), (144, -84), (196, -120)])])
HIND = ([[(8, -8), (72, -28), (140, -46), (222, -50)], [(222, -50), (182, -20), (168, 12)], [(168, 12), (178, 34), (204, 56)], [(204, 56), (156, 56), (128, 78)], [(128, 78), (138, 128), (176, 206)], [(176, 206), (112, 140), (82, 84), (48, 42), (8, 12)]],
    [([(38, -12), (96, -30), (190, -42)], [(38, -12), (94, -14), (150, -20), (190, -42)]), ([(42, -4), (96, -7), (150, 0), (190, 48)], [(42, -4), (86, 18), (136, 40), (190, 48)]), ([(38, 6), (86, 32), (120, 66), (128, 118), (154, 172)], [(38, 6), (70, 44), (98, 88), (124, 136), (154, 172)])])


def cr(P, n=16):                                                    # 점들을 지나는 매끈한 곡선
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; R = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(R + [P[-1]])
def even(P, n):                                                     # 길이대로 고르게 다시 나눔
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])]
class Cv:                                                           # 그림판: 무기 좌표 → 픽셀
    def __init__(s, part): s.o = ORG[part]; Y, X = np.mgrid[0:N, 0:N].astype('f4'); s.X, s.Y = X / S + s.o[0], Y / S + s.o[1]
    def px(s, P): return [((x - s.o[0]) * S, (y - s.o[1]) * S) for x, y in P]
    def poly(s, P): i = Image.new('L', (N, N)); ImageDraw.Draw(i).polygon(s.px(P), fill=255); return np.asarray(i) > 127
    def line(s, L):                                                 # 선들까지의 거리 (무기 좌표 단위)
        i = Image.new('L', (N, N)); d = ImageDraw.Draw(i)
        for P in L: d.line(s.px(P), fill=255, width=1)
        return nd.distance_transform_edt(np.asarray(i) < 128).astype('f4') / S
    def taper(s, L):                                                # [(점들, 뿌리 굵기, 끝 굵기)] → 0~1 선 (부드러운 가장자리)
        i = Image.new('L', (N, N)); d = ImageDraw.Draw(i)
        for P, a, b in L:
            Q = s.px(even(P, max(8, len(P) * 3))); m = len(Q) - 1
            for k in range(m):
                w = (a + (b - a) * k / m) * S; d.line([Q[k], Q[k + 1]], fill=255, width=max(1, int(round(w)))); r = w / 2
                if r > 1.2: d.ellipse([Q[k][0] - r, Q[k][1] - r, Q[k][0] + r, Q[k][1] + r], fill=255)
        return nd.gaussian_filter(np.asarray(i, 'f4') / 255, 1.0)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(f, seed, oct=4, sx=1., sy=1.):                            # 0~1 부드러운 무늬
    r = np.random.default_rng(seed); T = np.zeros((N, N), 'f4'); A = 0
    for o in range(oct):
        g = r.random((int(f * sy * 2 ** o) + 3, int(f * sx * 2 ** o) + 3)).astype('f4'); z = nd.zoom(g, (N / (g.shape[0] - 2), N / (g.shape[1] - 2)), order=3)[:N, :N]; T += z * .5 ** o; A += .5 ** o
    T /= A; return np.clip((T - T.mean()) / (T.std() * 4) + .5, 0, 1)
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def col(*c): return np.array(c, 'f4')
def save(name, rgb, a):
    a = np.clip(a, 0, 1); rgb = np.clip(rgb, 0, 1); im = np.dstack([rgb, a]); im = Image.fromarray((im * 255 + .5).astype('u1'), 'RGBA')
    p = np.asarray(im, 'f4') / 255; pm = np.dstack([p[..., :3] * p[..., 3:], p[..., 3:]]); k = N // 768; q = pm.reshape(768, k, 768, k, 4).mean((1, 3)); c = q[..., :3] / np.maximum(q[..., 3:], 1e-4)
    hole = q[..., 3] < .004; ix = nd.distance_transform_edt(hole, return_distances=False, return_indices=True); c = c[ix[0], ix[1]]      # 빈 곳은 가까운 색으로 (가장자리에 검은 테 방지)
    Image.fromarray((np.dstack([c, q[..., 3]]) * 255 + .5).astype('u1'), 'RGBA').save(os.path.join(OUT, name + '.png'))
def outline(W): return np.vstack([cr(s) for s in W[0]])


def wing_a(part):
    W = {'fore': FORE, 'hind': HIND}[part]; C = Cv(part); O = C.poly(outline(W)); H = [(cr(A), cr(B)) for A, B in W[1]]; holes = [C.poly(np.vstack([A, B[::-1]])) for A, B in H]
    hole = np.any(holes, 0); fr = O & ~hole; R = np.hypot(C.X, C.Y)
    d = nd.distance_transform_edt(fr) / S; h = np.minimum(d, 2.2) ** .8; gy, gx = np.gradient(nd.gaussian_filter(h, 2.0)); L = np.clip(.5 + (-gx * .45 - gy * .9) * 5.5, 0, 1); br = noise(26, 3, 3, 1, 1)      # 쇠 테: 모서리를 깎은 단면에 위에서 온 빛
    rgb = mix(col(.018, .022, .035), col(.20, .25, .33), L ** 2.2) * (.75 + .5 * br)[..., None]; rgb = mix(rgb, col(.62, .84, 1.), sm(.80, 1., L) * .85); a = fr.astype('f4')
    for i, ((A, B), m) in enumerate(zip(H, holes)):
        A_, B_ = even(A, 60), even(B, 60); mid = (A_ + B_) / 2; dA = C.line([A_]); dB = C.line([B_]); dm = C.line([mid]); up = sm(-.15, .15, (dB - dA) / (dA + dB + 1e-3)); u = np.clip((R - 45) / 190, 0, 1)      # 가운데 능선 위·아래로 두 면
        ax = mid[-1] - mid[0]; ax = ax / np.hypot(*ax); al = C.X * ax[0] + C.Y * ax[1]; ac = -C.X * ax[1] + C.Y * ax[0]
        st = nd.map_coordinates(noise(30, 11 + i, 4), [np.clip(ac * S * 1.0 % (N - 1), 0, N - 1), np.clip(al * S * .16 % (N - 1), 0, N - 1)], order=1)      # 길이 방향 결
        cut = .5 + .5 * np.sin(al * .105 + ac * .20 + 2.1 * i); facet = sm(.46, .54, cut)      # 비스듬히 갈린 면
        g = mix(col(.035, .16, .42), col(.16, .56, .96), .25 + .45 * up + .22 * facet * up + .25 * (st - .5)); g = mix(g, col(.55, .90, 1.), sm(.55, 1.05, u + .25 * (st - .5)) * .55)
        rim = np.exp(-np.minimum(dA, dB) / 1.5); g = mix(g, col(.70, .95, 1.), rim * .55); ln = np.exp(-(dm / 1.05) ** 2); gl = np.exp(-dm / 5.0); e = np.clip(np.minimum(np.hypot(C.X - mid[0][0], C.Y - mid[0][1]), np.hypot(C.X - mid[-1][0], C.Y - mid[-1][1])) / 26, 0, 1)
        g = mix(g, col(.36, .80, 1.), gl * .50 * e); g = mix(g, col(.93, 1., 1.), ln * e); rgb = np.where(m[..., None], g, rgb); a = np.where(m, .66 + .22 * up + .30 * rim + .3 * ln, a)
    if part == 'fore': dl = C.line([cr(W[0][0])]); lead = np.exp(-(dl / 1.5) ** 2) * O * sm(18, 60, R); rgb = mix(rgb, col(.86, .96, 1.), lead * .95)      # 창백하게 갈린 앞날
    a = nd.gaussian_filter(np.where(O, a, 0).astype('f4'), .8); save('wing_a_' + part, rgb, a)


def frost(start, ang, ln, r, depth=0, bend=0.):                     # 60도로 갈라지는 성긴 서리 가지
    n = 9; P = [np.array(start, float)]; q = ang
    for k in range(n): q += bend / n + r.normal(0, .02); P.append(P[-1] + ln / n * np.array([math.cos(q), math.sin(q)]))
    L = [(np.array(P), (1.2, .7, .45)[depth], (.3, .25, .2)[depth])]
    if depth < 2:
        m = int(ln / (13, 9)[depth])
        for k in range(1, m):
            u = k / m; j = u * n; i = min(n - 1, int(j)); p = P[i] + (P[i + 1] - P[i]) * (j - i); l2 = ln * .24 * math.sin(math.pi * min(1, u * .8 + .14)) * r.uniform(.5, 1.2)
            for sd in (-1, 1):
                if r.random() < .8: L += frost(p, ang + bend * u + sd * math.radians(58 + r.normal(0, 4)), l2, r, depth + 1)
    return L
# 얼음 칼날들: (끝점, 반폭, 가장 넓은 자리, 휨, 능선 자리) 뒤에서 앞 순서
BLADES = {'fore': [((168, -236), 9, .42, .05, .25), ((178, -92), 9.5, .45, -.04, -.2), ((224, -128), 14, .46, -.05, .22), ((206, -208), 15, .44, .03, -.22), ((244, -290), 19, .40, .06, .2)],
          'hind': [((190, 8), 7.5, .45, .03, .2), ((132, 104), 8.5, .48, -.06, -.2), ((226, -48), 13.5, .44, .05, .2), ((208, 58), 16, .46, -.03, -.22), ((180, 212), 15, .40, -.09, .2)]}
def web(part, root):                                                # 막: 칼날 끝(88%)을 잇고 칼날 사이는 안쪽으로 팽팽하게 당겨 들어감
    B = sorted(BLADES[part], key=lambda b: math.atan2(b[0][1], b[0][0])); T = [np.array(b[0], float) for b in B]; P = [root]; r2 = lambda v, k: root + (v - root) * k
    for a, b in zip(T, T[1:]): p, q = r2(a, .90), r2(b, .90); m = (p + q) / 2; d = r2(m, .80); P += [*(((1 - t) ** 2 * p + 2 * t * (1 - t) * d + t * t * q) for t in np.linspace(0, 1, 14))]
    return np.array(P)
def wing_b(part):
    C = Cv(part); r = np.random.default_rng({'fore': 5, 'hind': 9}[part]); root = np.array([2., -4.]); R = np.hypot(C.X, C.Y); n1, n2 = noise(9, 21, 4), noise(42, 31, 3); P_ = np.zeros((N, N, 3), 'f4'); A_ = np.zeros((N, N), 'f4')
    def over(rgb, a):
        nonlocal P_, A_; a = np.clip(a, 0, 1)[..., None]; P_ = np.clip(rgb, 0, 1) * a + P_ * (1 - a); A_ = a[..., 0] + A_ * (1 - a[..., 0])
    # 칼날 사이에 얇게 언 막 + 성긴 서리 가지
    M = C.poly(web(part, root)); dM = nd.distance_transform_edt(M) / S; F = []
    for (t, *_) in BLADES[part][:2]: v = np.array(t) - root; F += frost(root + v * .18, math.atan2(v[1], v[0]), np.hypot(*v) * .66, r)
    f = C.taper(F) * M; rim = np.exp(-dM / 1.0) * M; g = mix(col(.08, .30, .72), col(.34, .74, 1.), np.clip(R / 200 + .5 * (n1 - .5), 0, 1)); g = mix(g, col(.90, .98, 1.), np.maximum(f * .85, rim * .7)); over(g, np.where(M, np.maximum(np.maximum(.40 + .30 * (n1 - .4), f * .8), rim * .85) * sm(0, 1.2, dM), 0))
    for i, (tip, W, pk, bend, rd) in enumerate(BLADES[part]):
        v = np.array(tip) - root; ln = np.hypot(*v); v /= ln; al = ((C.X - root[0]) * v[0] + (C.Y - root[1]) * v[1]) / ln; ac = -(C.X - root[0]) * v[1] + (C.Y - root[1]) * v[0]; ac = ac - bend * ln * 4 * al * (1 - al) * .5
        t = np.clip(al, 0, 1); w = W * np.where(t < pk, .22 + .78 * (t / pk) ** .9, np.clip(1 - (t - pk) / (1 - pk), 0, 1) ** .92); s_ = ac / np.maximum(w, 1e-3); m = (np.abs(s_) < 1) & (al > 0) & (al < 1); dE = (1 - np.abs(s_)) * w; dR = np.abs(s_ - rd) * w
        up = sm(-.03, .03, s_ - rd); cut = sm(-.02, .02, (t - .66 - .10 * s_)); cut2 = sm(-.02, .02, (.30 + .14 * s_ - t)); st = nd.map_coordinates(n2, [np.clip((s_ * 60 + 300 + 90 * i) * 1.6, 0, N - 1), np.clip(t * 420, 0, N - 1)], order=1)
        L = .30 + .42 * (up if i % 2 else 1 - up) + .20 * cut * (1 if i % 2 else -1) * (up - .5) * 2 + .10 * cut2 + .30 * (st - .5); g = mix(col(.05, .24, .62), col(.46, .74, 1.), np.clip(L, 0, 1)); g = mix(g, col(.76, .90, 1.), sm(.62, 1., t) * .55)      # 능선 양쪽 두 면 + 끝에서 한 번 더 깎인 면
        ck = np.exp(-np.abs(t - .52 - .05 * i - .11 * s_ - .02 * np.sin(s_ * 9)) * ln / .35) * .45 * (n1 > .45); e = np.exp(-dE / .75); k = np.exp(-(dR / .55) ** 2) * sm(0, .1, t); fr = sm(.62, .80, n1 + .25 * np.exp(-dE / 3)) * .35      # 속에 간 실금, 언 모서리, 능선 빛, 서리 낀 자리
        g = mix(g, col(.95, 1., 1.), np.clip(np.maximum.reduce([e * .95, k * .95, ck, fr]), 0, 1)); over(np.where(m[..., None], g, 0), np.where(m, np.maximum.reduce([.50 + .30 * np.clip(L, 0, 1), e, k, fr]) * sm(0, .35, dE), 0))
    save('wing_b_' + part, P_ / np.maximum(A_, 1e-3)[..., None], nd.gaussian_filter(A_, .7))


SOFT = {      # 부드러운 나비: 앞날개는 길고 끝이 뾰족, 뒷날개는 긴 꼬리. 맥 = 뿌리 → 가장자리
    'fore': ([(6, -8), (40, -84), (104, -178), (178, -248), (240, -282), (250, -276), (240, -236), (224, -190), (214, -150), (206, -116), (182, -92), (138, -64), (78, -28), (6, 2)],
             [[(8, -8), (52, -84), (122, -176), (236, -276)], [(8, -7), (62, -80), (138, -166), (238, -240)], [(8, -6), (70, -72), (146, -146), (226, -196)], [(8, -5), (74, -60), (144, -118), (214, -152)], [(8, -4), (72, -46), (134, -88), (200, -112)], [(8, -3), (66, -32), (120, -58), (168, -82)]]),
    'hind': ([(6, -4), (60, -34), (130, -52), (188, -46), (214, -20), (212, 18), (192, 52), (168, 78), (156, 104), (160, 142), (176, 186), (186, 214), (178, 216), (150, 182), (118, 136), (84, 88), (44, 40), (6, 10)],
             [[(8, -2), (70, -28), (138, -40), (204, -26)], [(8, 0), (74, -10), (140, -10), (212, 8)], [(8, 1), (72, 8), (134, 20), (196, 46)], [(8, 3), (64, 24), (118, 50), (170, 76)], [(8, 4), (56, 38), (104, 84), (142, 138), (180, 208)], [(8, 6), (44, 38), (76, 74), (104, 112)]])}
def wing_c(part):
    out, V = SOFT[part]; C = Cv(part); O = C.poly(cr(out + [out[0]])); dO = nd.distance_transform_edt(O) / S; R = np.hypot(C.X, C.Y); u = np.clip(R / {'fore': 330, 'hind': 250}[part], 0, 1); r = np.random.default_rng(3)
    Vc = [cr(v) for v in V]; dv = C.line(Vc); cross = []      # 맥 사이를 잇는 가는 가로 맥
    for i in range(len(Vc) - 1):
        p, q = even(Vc[i], 100), even(Vc[i + 1], 100)
        for k in (38, 62, 80): j = k + int(r.integers(-5, 6)); m = (p[j] + q[min(99, j + 3)]) / 2 + np.array([p[j][0], p[j][1]]) / np.hypot(*p[j]) * -5; cross.append((cr([p[j], m, q[min(99, j + 3)]]), .55, .55))
    n1, n2 = noise(7, 61, 5), noise(34, 71, 4); ev = sm(.0, .5, dv / 16)      # 맥에서 멀수록 옅은 막
    rgb = mix(col(.04, .20, .74), col(.16, .62, 1.), np.clip(u * 1.05 + .30 * (n1 - .5), 0, 1)); rgb = mix(rgb, col(.60, .82, 1.), sm(.55, 1.05, u + .3 * (n1 - .5)) * .7); a = (.36 + .42 * u ** 1.2) * (1 - .35 * ev) + .10 * (n1 - .5)
    band = np.exp(-dO / 7.5); rgb = mix(rgb, col(.46, .74, 1.), band * .75); a = np.maximum(a, band * .78 * (.55 + .6 * n1))
    ln = C.taper([(v, 1.7, .55) for v in Vc]); lc = C.taper(cross) * .55; gl = np.exp(-dv / 3.2); rgb = mix(rgb, col(.35, .78, 1.), gl * .6); rgb = mix(rgb, col(.94, 1., 1.), np.maximum(ln, lc)); a = np.maximum(a, np.maximum(gl * .55, np.maximum(ln * .98, lc)))
    edge = np.exp(-(dO / .9) ** 2); rgb = mix(rgb, col(.86, .94, 1.), edge * .9); a = np.maximum(a, edge * .9)
    # 바깥 가장자리가 서리 가루로 흩어짐: 끝으로 갈수록 잘게 뚫리고, 밖으로 가루가 날림
    n3 = noise(80, 81, 3); q = n3 * .72 + n1 * .28; wear = sm(.58, 1.02, u) * sm(15, 0, dO); keep = sm(-.04, .04, q - wear * .66); a = a * keep; bite = np.abs(q - wear * .66) < .03; rgb = mix(rgb, col(.95, 1, 1), (bite & (wear > .15)) * .7)
    a = np.where(O, a, 0); dust = Image.new('L', (N, N)); dd = ImageDraw.Draw(dust); E = even(cr(out)[int(16 * 3.0):int(16 * (9.5 if part == 'fore' else 15))], 400)
    for k in range(420): p = E[r.integers(0, 400)]; v = p / np.hypot(*p); q = p + v * abs(r.normal(0, 13)) + r.normal(0, 4, 2); w = r.uniform(.2, .95) * S; x, y = C.px([q])[0]; dd.polygon([(x - w * .55, y), (x, y - w), (x + w * .55, y), (x, y + w)], fill=int(r.uniform(110, 255)))
    d_ = nd.gaussian_filter(np.asarray(dust, 'f4') / 255, .9); rgb = np.where((a < .02)[..., None], col(.72, .88, 1.), rgb); rgb = mix(rgb, col(.86, .94, 1.), d_ * (a < .5)); a = np.maximum(a, d_ * .95)
    a = nd.gaussian_filter(a.astype('f4'), .8); save('wing_c_' + part, rgb, a)


def check():                                                        # 양쪽 날개를 펼친 확인 그림 (어두운·밝은 바탕)
    W, H = 1500, 1120; B = Image.new('RGB', (W, H))
    for row, bg in enumerate(((14, 16, 22), (128, 134, 128))):
        ImageDraw.Draw(B).rectangle([0, row * 560, W, row * 560 + 560], fill=bg)
        for i, v in enumerate('abc'):
            c = Image.new('RGBA', (640, 640)); k = 1.0
            for part in ('hind', 'fore'):
                im = Image.open(os.path.join(OUT, f'wing_{v}_{part}.png')).resize((320, 320), Image.LANCZOS); ox, oy = ORG[part]
                for f in (0, 1): t = im.transpose(Image.FLIP_LEFT_RIGHT) if f else im; L = Image.new('RGBA', (640, 640)); L.paste(t, (320 + ox if not f else 320 - ox - 320, 330 + oy)); c = Image.alpha_composite(c, L)
            c = c.crop((60, 20, 580, 570)).resize((500, 529), Image.LANCZOS); B.paste(c, (i * 500, row * 560 + 15), c)
    B.save(os.path.join(OUT, 'wing_chk.jpg'), quality=92)
if __name__ == '__main__':                                          # python wing_paint.py b fore | python wing_paint.py check   (한 장에 약 8초, 여러 장은 나란히 실행)
    if sys.argv[1:] == ['check']: check()
    else: globals()['wing_' + sys.argv[1]](sys.argv[2]); print('OK', *sys.argv[1:3], flush=True)
