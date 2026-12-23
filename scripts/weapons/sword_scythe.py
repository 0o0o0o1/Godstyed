# 창(폴암) 레전더리·데이사이드 = 보라 낫창 (2026-12-23 사용자 사진: Lv.5 = 레전더리, Lv.6 = 데이사이드). 견본, 게임 적용 전.
#   모양은 사진을 자루가 곧게 서도록 돌린 그림(exports/weapons/ref/scythe_up.jpg)의 점을 그대로 따서 만듦: g(픽셀 x, 픽셀 y) → (Y, Z), 100 픽셀 = 1. 마지막에 S 배 해서 전체 16 스터드.
#   blender -b --factory-startup -P sword_scythe.py -- <1~8> preview <out.png> [배율] [샘플]     번호는 sword_hammer.py 와 같음 (1~3·7 레전더리, 4~6·8 데이사이드)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'sword_hammer.py'), encoding='utf-8').read(); exec(src.split("\n\ndef body(st):")[0]); exec("def moved" + src.split("\n\ndef moved")[1].split("\n\n\n")[0]) if 'moved' not in globals() else None
G_, B_, C_, L_, W_ = 'v_trim', 'v_blade', 'v_core', 'v_lacq', 'v_glow'
for f_ in (star, ring, collar, rib, claw): f_.__defaults__ = tuple(G_ if d == 'h_trim' else d for d in f_.__defaults__)
AX = [(18, 1135), (308, 1085), (520, 1082), (850, 1095), (1132, 1130)] if DAY else [(18, 366), (260, 318), (342, 293), (480, 301), (850, 345), (1132, 370)]


def ax(py):
    for (a, x), (b, y) in zip(AX, AX[1:]):
        if py <= b: return x + (y - x) * (py - a) / (b - a)
    return AX[-1][1]


def g(x, y): return ((x - ax(y)) / 100, (1132 - y) / 100)
def G(P): return [g(*p) for p in P]
def z(y): return (1132 - y) / 100
def flat_(Q, w, t, n, x, mat, be=.035, h1=.50):                    # 가운데 줄 Q=(y, z) 을 따라 폭 w(u, 옆) 의 능선 선 납작한 판
    Q = resample([(0, *p) for p in Q], n); E, S = [], []
    for i, p in enumerate(Q): d = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); q = V((0, -d.z, d.y)); E.append((p - q * w(i / n, 0))[1:]); S.append((p + q * w(i / n, 1))[1:])
    loft(E, S, t, be, be, (mat, mat), .5, None, n, x=x, h1=h1, grow=.8)


def thorn(P, r, flat=.60, x=0., n=7, mat=None, pw=1.45): flat_(G(P), lambda u, s: r * 1.75 * (1 - u) ** pw + .0015, r * 2.3, n, x, mat or G_)      # 넓은 뿌리에서 오목하게 뾰족해지는 가시
def bone(P, r0, r1, x=0., n=6, mat=None, flat=.8):                  # 얽힌 뼈대: 좌우로 번갈아 작은 미늘이 돋은 납작한 가지
    x0 = x if not isinstance(x, tuple) else x[0]; n = 12
    for m in ((1, -1) if not isinstance(x, tuple) and x == 0 else (1,)): flat_(G(P), lambda u, s: (r0 + (r1 - r0) * u) * 1.45 * (1.75 if round(u * n) % 4 == (1 if s else 3) else 1) * (1 if u < .97 else .1) * min(1, .45 + u * 5), r0 * 2.1, n, x0 * m, mat or G_)


def edge(E, S, t, be=.10, bs=.10, mats=(B_, B_), n=18, x=0, ridge=.5, h1=.42): loft(G(E), G(S), t, be, bs, mats, ridge, None, n, x=x, h1=h1)


def torus(c, R, r, mat, n=24, seg=6, M=None, wob=0.):
    P = [V((0, c[0] + R * math.cos(a), c[1] + R * math.sin(a))) for a in (2 * PI * i / n for i in range(n))]; P = [M @ p for p in P] if M else P; return tube(P, r if not wob else (lambda i, a: r * (1 + wob * math.sin(i * 2.6))), mat, seg, closed=True, ang=30)


def ball_(c, r, mat, seg=14, rows=8, x=0, flat=1.): lathe([(max(1e-7 if k in (0, rows) else 0, r * math.sin(PI * k / rows)), -r * flat * math.cos(PI * k / rows)) for k in range(rows + 1)], mat, Matrix.Translation((x, *c)) @ Matrix.Rotation(PI / 2, 4, 'Y'), seg, 60)


def core(c, R, crystal=True, spark=False):                          # 가운데 보석 구슬: 어두운 틀 + 은금 고리 두 겹 + 빛나는 구슬 + 별 결정
    lathe([(R * 1.02, -.20), (R * 1.22, -.13), (R * 1.22, .13), (R * 1.02, .20)], C_, Matrix.Translation((0, *c)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 12, 25); ball_(c, R * .98, 'v_orb', flat=.86)
    for s in (1, -1):
        torus(c, R * 1.13, .066, G_, M=Matrix.Translation((s * .165, 0, 0)), wob=.16)
        for k in range(8):
            a = PI / 8 + k * PI / 4; d = V((0, math.cos(a), math.sin(a))); p = V((s * .17, *c)) + d * R * 1.12
            if k % 2: claw([p + d * .03, p - d * R * .22 + X * s * .085, p - d * R * .62 + X * s * .100], .070, n=4, up=(1, 0, 0), flat=.7)
            e = V((0, -d.z, d.y)) * (.05 if k % 2 else -.04); q = p + X * s * .035; flat_([(q - d * .10)[1:], (q + d * .06)[1:], (q + d * (.24 if k % 2 else .15) + e)[1:]], lambda u, _: .105 * (1 - u) ** 1.4 + .001, .10, 5, s * .20, G_)
        if crystal: star(basis((s * R * .72, *c), (s, 0, 0)), (R * .62, R * .36, R * .62, R * .36), R * .17, R * .42, 'v_gem', n=3, skirt=.02)
        if spark: star(basis((s * R * .80, *c), (s, 0, 0)) @ Matrix.Rotation(PI / 8, 4, 'Z'), (R * .95, R * .80, R * .95, R * .80), R * .10, R * .16, W_, n=4, skirt=.02)


def kite_gem(c, w, h, x):                                           # 끝 장식의 긴 마름모 보석
    for s in (1, -1): gem2(basis((s * x, *c), (s, 0, 0)), w, h, .075)


def gem2(M, w, h, t):
    bm = bmesh.new(); O = [(0, h), (w, 0), (0, -h), (-w, 0)]; a = [bm.verts.new((*p, 0)) for p in O]; q = bm.verts.new((0, 0, t)); lo = [bm.verts.new((*p, -.06)) for p in O]
    for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], q)); bm.faces.new((lo[i], lo[j], a[j], a[i]))
    bm.transform(M); done(bm, 'v_gem', 5, M.to_3x3() @ Z)
    for i in range(4): j = (i + 1) % 4; a, b = V((*O[i], 0)), V((*O[j], 0)); rib([M @ (a * 1.22), M @ ((a + b) / 2 * 1.10), M @ (b * 1.22)], M.to_3x3() @ Z, .060, .055, e=(.7, .7))


def veil(P, w, seed=1, n=44, mat='v_veil', jag=.30, up=None, tongues=0):        # 휘날리는 보랏빛 불꽃 천: 갈수록 가늘고 끝이 갈라짐
    rnd = random.Random(seed); Q = resample([V(p) for p in P], n); bm = bmesh.new(); R = []; j0 = j1 = 0.
    for i, p in enumerate(Q):
        u = i / n; t = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); o = V((p.x, p.y, 0)); o = o.normalized() if o.length > .05 and up is None else V(up or (1, 0, 0)); b = t.cross(o).normalized(); k = w(u) if callable(w) else w * math.sin(PI * min(1, max(0, u))) ** .6
        if i % 5 == 0: j0, j1 = rnd.uniform(0, jag), rnd.uniform(0, jag)
        f = (i % 5) / 5; R.append([bm.verts.new(q) for q in (p - b * k * (1 + j0 * (1 - f)), p + o * k * .22, p + b * k * (1 + j1 * (1 - f)))])
    uv = bm.loops.layers.uv.new('UVMap'); L_n = length(Q) / n
    for i, (a, b) in enumerate(zip(R, R[1:])):
        for k in range(2):
            f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
            for lp, q in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): lp[uv].uv = (q[0] * L_n + seed * 7, q[1] / 2)
    o_ = finish(bm, mat, 60); wf = w if callable(w) else (lambda u: w)
    for j in range(tongues):                                       # 옆으로 갈라져 나온 불꽃 혀
        i = int(n * (j + .7) / (tongues + .6)); p = Q[i]; t = (Q[i + 1] - Q[i - 1]).normalized(); o = V((p.x, p.y, 0)); o = o.normalized() if o.length > .05 else X; b = t.cross(o).normalized() * (1 if j % 2 else -1); k = max(.10, wf(i / n)); veil([p - t * k * .8, p + b * k * .9 + t * k * .6, p + b * k * 1.9 + t * k * 2.0, p + b * k * 2.3 + t * k * 4.0 + o * k * .6], lambda u: k * .75 * (1 - u) ** .9 + .004, seed + 31 + j, 8, up=tuple(o))
    return o_


def helix(z0, z1, R, turns, a0=0., n=60, dy=0.): return [V((R(u) * math.cos(a0 + 2 * PI * turns * u) * .85, R(u) * math.sin(a0 + 2 * PI * turns * u) + dy, z0 + (z1 - z0) * u)) for u in (i / n for i in range(n + 1))]


def chain(P, pitch=.17, r=.020, hw=.040, mat=G_, seg=5, m=10):
    n = max(1, round(length([V(p) for p in P]) / pitch)); Q = resample([V(p) for p in P], n)
    for i in range(n): d = (Q[i + 1] - Q[i]).normalized(); w = d.cross(X).normalized(); s_ = (X * .75 + w * .66 if i % 2 else w * .75 - X * .66).normalized(); c = (Q[i] + Q[i + 1]) / 2; hl = pitch * .54; tube([c + d * (hl * math.copysign(1, math.cos(a)) + hw * math.cos(a)) + s_ * hw * 1.3 * math.sin(a) for a in (2 * PI * (k + .5) / m for k in range(m))], r, mat, seg, closed=True, ang=60)
    return Q


def knot(y, r, H, U=.20, D_=.26, col=True):                         # 자루에 두른 가시 고리
    if col: collar(z(y), r * 1.5, .13, .66)
    spikes(z(y), r * 1.05, (U, r * .85, D_, r * .85), .055, H, p=2.2)


def shaft_(y0, y1, r, turns):
    ring([(r, z(y1)), (r, z(y0))], L_, 12, ang=40); tube([((r + .004) * math.cos(a), (r + .004) * math.sin(a), z(y1) + (z(y0) - z(y1)) * a / (2 * PI * turns)) for a in (2 * PI * i / 12 for i in range(int(12 * turns) + 1))], .017, G_, 4, ang=30)


def foot(cy, k):                                                    # 아래 끝 장식: 검은 결정 창끝 + 은금 뼈대 + 보석. cy = 보석 픽셀 높이, k = 크기
    h = lambda x, y: (ax(y) + x * k, y)
    edge([h(-9, 866), h(-26, 905), h(-31, 955), h(-22, 1000), h(-20, 1050), h(0, 1132)], [h(9, 866), h(26, 905), h(31, 955), h(22, 1000), h(20, 1050), h(0, 1132)], .34, .08, .08, (C_, C_), 16)
    edge([h(-9, 985), h(-10, 1035), h(0, 1112)], [h(9, 985), h(10, 1035), h(0, 1112)], .42, .04, .04, (W_, W_), 8)       # 가운데 빛나는 틈
    for s in (1, -1):
        edge([h(s * 47, 1000), h(s * 38, 1045), h(s * 22, 1090), h(0, 1138)], [h(s * 24, 1000), h(s * 19, 1045), h(s * 9, 1090), h(0, 1138)], .20, .06, .04, (B_, B_), 10)      # 옆 유리 날
        thorn([h(s * 14, 915), h(s * 36, 902), h(s * 52, 878), h(s * (74 if s > 0 else 56), 838 if s > 0 else 858)], .125 * k); thorn([h(s * 18, 945), h(s * 48, 948), h(s * 70, 930), h(s * (92 if DAY else 78), 898)], .120 * k); thorn([h(s * 16, 985), h(s * 44, 1000), h(s * 62, 990), h(s * 76, 962)], .115 * k); thorn([h(s * 26, 990), h(s * 44, 1022), h(s * 46, 1062)], .085 * k); thorn([h(s * 16, 1035), h(s * 32, 1052), h(s * 44, 1044)], .060 * k)
        for m in (1, -1): bone([h(s * 5, 868), h(s * 25, 905), h(s * 30, 950), h(s * 20, 1000), h(s * 14, 1060)], .052 * k, .020, m * .13); bone([h(s * 32, 935), h(s * 22, 970), h(s * 4, 1000)], .042 * k, .020, m * .17)
    kite_gem(g(ax(cy), cy), .105 * k, .20 * k, .19)


def neck_(y0, y1, k):                                               # 머리 밑 목: 얽힌 뼈대와 가시
    ring([(.13, z(y1)), (.17, z((y0 + y1) / 2 + 15)), (.12, z((y0 + y1) / 2 - 10)), (.20, z(y0))], C_, 8)
    for i, d in enumerate(DIR + DG): q = d.cross(Z) * (.05 if i % 2 else -.05); tube([d * .20 + Z * z(y0), d * .13 + q + Z * z(y0 * .6 + y1 * .4), d * .18 - q + Z * z(y0 * .35 + y1 * .65), d * .12 + Z * z(y1)], lambda i, a: .040, G_, 5, ang=25)


def slab(P, t=.26): plate(G(P), 0, t, C_, bev=.05)


def scythe_L():
    slab([(256, 366), (236, 344), (246, 312), (262, 276), (296, 262), (322, 268), (346, 254), (372, 262), (366, 300), (376, 344), (352, 384), (318, 402), (276, 396)]); edge([(306, 330), (318, 262), (340, 216), (362, 130)], [(372, 330), (378, 262), (376, 216), (366, 130)], .30, .08, .08, (C_, G_), 12); edge([(285, 312), (236, 324), (190, 340), (146, 384)], [(285, 380), (240, 372), (196, 372), (146, 398)], .27, .06, .06, (C_, G_), 12)
    edge([(303, 262), (320, 222), (341, 184), (352, 128), (366, 18)], [(388, 262), (381, 214), (386, 172), (379, 120), (366, 18)], .26, .12, .10, n=20); edge([(322, 262), (338, 226), (356, 190), (362, 140)], [(372, 262), (368, 226), (374, 186), (366, 140)], .31, .05, .05, (C_, C_), 10)     # 위로 선 창날
    for m in (1, -1): bone([(318, 285), (330, 240), (352, 208), (362, 158)], .058, .016, m * .13, 6); bone([(350, 290), (372, 246), (366, 212), (380, 176)], .056, .014, m * .12, 6)
    thorn([(352, 300), (384, 278), (398, 252), (408, 212)], .105); thorn([(338, 262), (376, 236), (392, 206), (390, 178)], .070); thorn([(312, 268), (302, 240), (308, 206)], .070)
    edge([(262, 326), (212, 336), (165, 366), (128, 420), (107, 484), (114, 542)], [(262, 366), (234, 392), (188, 412), (152, 446), (129, 490), (114, 542)], .22, .11, .13, n=22)      # 왼쪽 낫날
    edge([(250, 376), (226, 402), (186, 424), (156, 452), (134, 494)], [(240, 392), (232, 418), (190, 436), (162, 462), (134, 494)], .10, .03, .03, ('v_glass', W_), 12)
    for m in (1, -1): bone([(275, 312), (236, 322), (196, 338), (160, 372), (132, 418)], .075, .014, m * .10, 8); bone([(272, 372), (246, 366), (222, 352), (186, 352)], .055, .014, m * .11, 5)
    thorn([(214, 340), (186, 342), (172, 316), (176, 274)], .100); thorn([(250, 370), (244, 398), (232, 420)], .075); thorn([(176, 356), (152, 372), (140, 366)], .055, n=3)
    thorn([(276, 300), (250, 280), (238, 236), (228, 170)], .125); thorn([(262, 320), (240, 304), (228, 288)], .070, n=3); thorn([(300, 296), (280, 268), (270, 236)], .075)
    thorn([(322, 344), (372, 350), (412, 326), (456, 286)], .115); thorn([(322, 326), (356, 322), (372, 304)], .075, n=3); thorn([(318, 366), (344, 392), (344, 418)], .080); thorn([(268, 366), (258, 392), (262, 412)], .060, n=3); thorn([(372, 346), (400, 362), (408, 388)], .060, n=3)
    for m in (1, -1): bone([(326, 306), (352, 272), (374, 296), (366, 330), (334, 348)], .046, .022, m * .15); bone([(268, 318), (252, 290), (276, 264), (306, 274), (318, 296)], .044, .022, m * .15); bone([(330, 362), (356, 352), (362, 380), (336, 396)], .038, .018, m * .15)
    core(g(293, 342), .27); neck_(376, 500, 1.); knot(462, .15, .30, .16, .24); spikes(z(420), .15, (.12, .09, .16, .09), .045, .16, DG, p=2.); shaft_(500, 862, .100, 5.); knot(512, .115, .07, .10, .20); knot(852, .150, .13, .22, .22); knot(806, .105, .04, .10, .08, False); foot(945, 1.0)
    veil(helix(z(420), z(905), lambda u: .24 + 1.05 * math.sin(PI * u ** .9) ** .8, 2.05, .5), lambda u: (.15 + .06 * math.sin(u * 17)) * math.sin(PI * u) ** .55 + .006, 3, 60, tongues=5); veil([(0, *g(x, y)) for x, y in ((392, 356), (424, 372), (420, 424), (384, 470), (360, 500))], lambda u: .15 * math.sin(PI * u) ** .7 + .01, 5, 18, up=(1, 0, 0))


def scythe_D():
    slab([(1040, 356), (1022, 322), (1044, 282), (1078, 256), (1104, 250), (1136, 262), (1150, 306), (1156, 346), (1124, 390), (1085, 408), (1050, 392)]); edge([(1080, 330), (1090, 262), (1110, 210), (1130, 130)], [(1146, 330), (1152, 262), (1146, 210), (1134, 130)], .32, .08, .08, (C_, G_), 12)
    edge([(1085, 300), (1030, 308), (980, 318), (936, 352), (916, 430)], [(1085, 352), (1034, 342), (992, 346), (956, 380), (930, 440)], .27, .06, .06, (C_, G_), 14); edge([(1090, 300), (1160, 318), (1222, 342), (1268, 392), (1284, 470), (1266, 560)], [(1090, 356), (1156, 364), (1200, 384), (1238, 430), (1246, 500), (1240, 572)], .29, .07, .07, (C_, G_), 16)
    edge([(1052, 236), (1088, 205), (1106, 166), (1118, 112), (1135, 18)], [(1162, 232), (1158, 196), (1152, 156), (1150, 104), (1135, 18)], .28, .13, .13, n=20); edge([(1086, 275), (1102, 228), (1118, 190), (1128, 142)], [(1140, 275), (1144, 226), (1138, 190), (1134, 142)], .34, .05, .05, (C_, C_), 10)
    for m in (1, -1): bone([(1094, 282), (1106, 236), (1126, 204), (1120, 158)], .060, .016, m * .14, 6); bone([(1130, 282), (1148, 240), (1132, 206), (1146, 166)], .060, .016, m * .13, 6)
    thorn([(1132, 268), (1160, 250), (1168, 218), (1164, 180)], .095); thorn([(1100, 262), (1072, 240), (1068, 206)], .085); thorn([(1140, 230), (1164, 206), (1166, 176)], .060)
    edge([(947, 254), (926, 318), (906, 386), (912, 470), (948, 552)], [(947, 254), (960, 322), (948, 392), (940, 460), (948, 552)], .22, .11, .11, n=20)                                    # 왼쪽 낫날
    edge([(1048, 330), (1002, 342), (962, 384), (944, 440), (948, 552)], [(1048, 352), (1010, 366), (980, 402), (960, 452), (948, 552)], .13, .04, .04, ('v_glass', W_), 16)
    edge([(1208, 356), (1246, 392), (1280, 402), (1284, 500), (1252, 598), (1168, 696)], [(1190, 372), (1226, 424), (1240, 470), (1232, 545), (1200, 614), (1168, 696)], .24, .13, .13, n=24)      # 오른쪽 큰 낫날
    edge([(1130, 374), (1190, 392), (1226, 446), (1224, 530), (1196, 610), (1168, 696)], [(1130, 392), (1172, 414), (1200, 458), (1200, 526), (1184, 590), (1168, 696)], .15, .05, .05, ('v_glass', W_), 20)
    for m in (1, -1):
        bone([(1064, 304), (1028, 318), (990, 326), (962, 338), (938, 372), (926, 424)], .085, .016, m * .11, 8); bone([(1060, 336), (1020, 330), (984, 344), (958, 330)], .060, .018, m * .11, 5)
        bone([(1108, 318), (1150, 330), (1200, 344), (1238, 376), (1262, 420), (1258, 500), (1226, 590)], .095, .016, m * .12, 10); bone([(1108, 346), (1152, 352), (1196, 336), (1240, 352), (1272, 392)], .065, .018, m * .12, 6); bone([(1214, 366), (1236, 420), (1246, 470), (1234, 540)], .050, .014, m * .14, 6)
    thorn([(1212, 362), (1242, 346), (1266, 312), (1282, 260)], .150); thorn([(1258, 430), (1284, 424), (1296, 396)], .080, n=3); thorn([(1170, 340), (1196, 306), (1192, 256)], .110); thorn([(1138, 332), (1158, 306), (1152, 278)], .075, n=3); thorn([(1160, 344), (1168, 372), (1160, 398)], .070, n=3)
    thorn([(1052, 298), (1038, 272), (1042, 218)], .100); thorn([(1030, 314), (1010, 294), (1012, 262)], .080); thorn([(980, 336), (962, 352), (958, 376)], .070, n=3); thorn([(1026, 330), (1010, 350), (1008, 372)], .060, n=3); thorn([(958, 330), (948, 300), (950, 262)], .075)
    core(g(1085, 308), .32, spark=True); neck_(345, 520, 1.); knot(452, .17, .58, .15, .24); spikes(z(452), .18, (.12, .10, .20, .10), .05, .34, DG, p=2.2); spikes(z(400), .16, (.14, .10, .18, .10), .05, .36, p=2.2, tilt=.45); kite_gem(g(ax(428), 428), .055, .12, .20)
    shaft_(520, 862, .105, 5.); knot(530, .125, .22, .20, .30); knot(700, .110, .05, .12, .12, False); knot(852, .155, .15, .22, .24); foot(950, 1.18)
    M = Matrix.Translation((-.34, 0, z(385))) @ Matrix.Rotation(rad(9), 4, 'Z') @ Matrix.Rotation(rad(-7), 4, 'Y'); R = 2.38; f = lambda a, k=1.: M @ V((0, R * k * math.cos(a), R * k * .97 * math.sin(a)))      # 뒤에 떠 있는 가시 고리
    tube([f(2 * PI * i / 72) for i in range(72)], lambda i, a: .052 + .012 * math.sin(i * 1.3), G_, 6, closed=True, ang=30); tube([f(2 * PI * i / 60, .945) for i in range(60)], .014, W_, 4, closed=True, ang=60)
    for a, k in ((130, 1.), (158, .7), (182, .85), (214, .6), (247, .8), (283, .7), (318, .6), (350, .8), (22, .7), (48, .9), (75, .6), (102, .7)): a = rad(a); t = (f(a + .05) - f(a - .05)).normalized(); o = (f(a) - f(a, .9)).normalized(); claw([f(a) - t * .12, f(a) + o * .05, f(a) + o * .16 * k + t * .06, f(a) + o * .44 * k + t * .16], .085 * k + .02, n=4, up=(1, 0, 0), flat=.8); claw([f(a), f(a) - o * .10 - t * .04, f(a) - o * .22 * k - t * .10], .055, n=3, up=(1, 0, 0), flat=.8)
    q = chain([(0, *g(x, y)) for x, y in ((1262, 556), (1304, 548), (1344, 566), (1366, 612), (1362, 668), (1350, 712))]); c = q[-1] + V((0, -.16, -.20)); ball_((c.y, c.z), .20, C_, 8, 5, flat=1.)                # 사슬 끝의 가시 철퇴
    for v in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)] + [(a, b, d) for a in (1, -1) for b in (1, -1) for d in (1, -1)]: v = V(v).normalized(); lathe([(.060, .11), (.024, .23), (.0, .36)], C_ if abs(v.x) > .9 else G_, at(c, v), 4, 15)
    veil(helix(z(560), z(925), lambda u: .22 + 1.55 * math.sin(PI * u ** .8) ** .8, 1.55, 2.6), lambda u: (.20 + .09 * math.sin(u * 15 + 1)) * math.sin(PI * u) ** .55 + .006, 4, 60, tongues=6); veil(helix(z(880), z(960), lambda u: .3 + 1.15 * math.sin(PI * u) ** .8, .95, -.6), lambda u: (.17 + .06 * math.sin(u * 11)) * math.sin(PI * u) ** .6 + .006, 8, 34, tongues=2)
    for i, a in enumerate((40, 62, 84, 112)): a = rad(a); veil([f(a - .16, .99), f(a, 1.02), f(a + .13, 1.09), f(a + .20, 1.30 + .08 * (i % 2))], lambda u: .15 * math.sin(PI * min(1, u ** .75)) ** .8 + .004, 20 + i, 12, up=(1, 0, 0), tongues=2)


S = 16 / 11.14; K.GROUP[0] = 'Weapon'; moved(Matrix.Scale(S, 4), scythe_D if DAY else scythe_L); print('TRIS', NO, K.tris())
M = Matrix() if not VIEW else Matrix.Rotation(PI / 2, 4, 'Z') if VIEW == 1 else Matrix.Translation((0, 0, 8)) @ Matrix.Rotation(rad(-24), 4, 'X') @ Matrix.Rotation(rad(6), 4, 'Y') @ Matrix.Rotation(rad(14), 4, 'Z') @ Matrix.Translation((0, 0, -8)); MI = M.inverted()
os.environ['YAW'] = '0'; cl = NO > 6; os.environ['FR'] = ('12.0,8.8' if DAY else '12.3,8.4') if cl else '8,16.8' if VIEW < 2 else ('8.4,16.6' if DAY else '8.0,16.2'); os.environ['RX'] = '1500' if cl else ('900', '420', '1150')[VIEW]
o_ = rd('sword_out.py'); a_ = "sc.render.threads_mode = 'FIXED'"; assert o_.count(a_) == 1; MV = "bpy.context.view_layer.update(); [setattr(q, 'matrix_world', MI @ q.matrix_world) for q in sc.objects if q.type in ('CAMERA', 'LIGHT')]; "
for a, b in ((a_, MV + a_), ('L((7, -5, 8), (0, 0, 3), 3.5, 900, (1, .95, .88))', 'L((9, -10, 20), (0, 0, 10), 3.2, 2500, (1, .95, .92))'), ('L((5, 7, 3), (0, 0, 3), 5, 320, (.80, .88, 1))', 'L((12, 7, 6), (0, 0, 8), 7, 420, (.62, .45, 1.))'), ('L((-6, 3, 7), (0, 0, 3), 2.5, 700, (.9, .95, 1))', 'L((-9, 5, 18), (0, 0, 9), 4, 1900, (.58, .34, 1.)); L((-6, -8, 2), (0, 0, 5), 4, 1100, (.45, .20, 1.))'), ("'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'", "'Standard'")): assert o_.count(a) == 1, a; o_ = o_.replace(a, b)
exec(o_)
