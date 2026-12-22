# 튜토리얼 검 6등급 — 가늘고 날카롭게 (2026-12-23 사용자: "날카로운 느낌이 나야 하는데 너무 유치하고 묵직한 느낌").
#   기준 = 예전 게임 속 검의 비율: 전체 약 7, 칼날 폭 .40~.52, 두께 .1 안팎. 모든 부품이 "양쪽에서 간 얇은 날"(loft) 하나로 되어 있음. 큰 볼트·톱니바퀴·두꺼운 테두리 금지.
#   blender -b --factory-startup -P sword_sharp.py -- <1~6> preview <out.png> [배율] [샘플] [zc,h]
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector as V, Matrix
from wkit import *
import wkit as K, wmat
A = sys.argv[sys.argv.index('--') + 1:]; T = int(A[0]); MODE = A[1]; random.seed(7); reset(); pick = lambda *a: a[T - 1]
bz = lambda *p, n=16: [(q.y, q.z) for q in bez(*[(0, *a) for a in p], n=n)]
mir = lambda P: [(-y, z) for y, z in P]; ZC = .62


def loft(E, S, t, be=.1, bs=.1, mats=('s_body', 's_edge'), ridge=.5, ful=None, n=30, grow=.5, h1=.60, x=0, gm='s_groove'):
    # 양쪽 외곽 E·S 사이를 마름모 단면으로 채운 얇은 날. be·bs = 밝게 간 날 폭(0 = 납작한 등). ful(u) = 가운데 홈 반폭. 끝은 두께까지 0 으로 모임
    E = resample([(0, *p) for p in E], n); S = resample([(0, *p) for p in S], n); W = [(b - a).length for a, b in zip(E, S)]; Wm = max(W); sg = 1 if sum((b - a).cross((E[min(i + 1, n)] - E[max(i - 1, 0)])).x for i, (a, b) in enumerate(zip(E, S))) > 0 else -1
    B = {}; vs = {}
    def vert(m, i, j, s, p):
        k = (m, i, j, s)
        if k not in vs: vs[k] = B.setdefault(m, bmesh.new()).verts.new(p)
        return vs[k]
    rows = []
    for i in range(n + 1):
        L = max(W[i], 1e-5); th = t / 2 * min(1, L / (grow * Wm)) ** .85; k1 = min(be / L, ridge * .90); k2 = 1 - min(bs / L, (1 - ridge) * .90) if bs else 1.; f = min(ful(i / n) / L, (ridge - k1) * .6, (k2 - ridge) * .6) if ful else 0
        pts = [(0, 0.), (k1, h1)] + ([(ridge - f, .97), (ridge, .97 - .62 * min(1, f * L / .012)), (ridge + f, .97)] if ful else [(ridge, 1.)]) + ([(k2, h1), (1, 0.)] if bs else [(1, .55)]); rows.append([(E[i] + (S[i] - E[i]) * k, h * th) for k, h in pts])
    J = len(rows[0]); edge = {0} | ({J - 2} if bs else set()); gr = {2, 3} if ful else set()
    for i in range(n):
        for j in range(J - 1):
            m = mats[1] if j in edge else gm if j in gr else mats[0]
            for s in (1, -1):
                q = [vert(m, a, b, 0 if rows[a][b][1] == 0 else s, rows[a][b][0] + V((x + s * rows[a][b][1], 0, 0))) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; q = q if s * sg > 0 else q[::-1]
                if len(set(q)) > 2: B[m].faces.new(q)
        if not bs:
            j = J - 1; q = [vert(mats[0], a, j, s, rows[a][j][0] + V((x + s * rows[a][j][1], 0, 0))) for a, s in ((i, 1), (i, -1), (i + 1, -1), (i + 1, 1))]; B[mats[0]].faces.new(q if sg > 0 else q[::-1])
    for m, bm in B.items(): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5); finish(bm, m, 14)


def fin(P, w, t, be=.035, mats=('s_guard', 's_edge'), n=14, pw=.75, w0=1., ridge=.5, x=0, bs=None):      # 휘어 뾰족해지는 얇은 가시·깃털. P = 가운데 줄 (y,z)
    P = resample([(0, *p) for p in P], n); E, S = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); q = V((0, -d.z, d.y)); u = i / n; h = w / 2 * (1 - u) ** pw * (w0 + (1 - w0) * min(1, u * 4)); E.append((p - q * h)[1:]); S.append((p + q * h)[1:])
    loft(E, S, t, be, be if bs is None else bs, mats, ridge, n=n, x=x)


def hair(P, w, x, t=.012, mat='s_glow', taper=(1, 1)):             # 실 같은 빛줄기 (앞뒤)
    P = [V((0, *p)) for p in P]; L, R = [], []; n = len(P) - 1
    for i, p in enumerate(P):
        d = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); q = V((0, -d.z, d.y)); k = w / 2 * (.12 if (i == 0 and taper[0]) or (i == n and taper[1]) else 1); L.append((p - q * k)[1:]); R.append((p + q * k)[1:])
    for s in (1, -1): plate([tuple(a) for a in L] + [tuple(a) for a in R[::-1]], s * x, t, mat, bev=.001)


def lz(y, z, w, h, x, t=.014, mat='s_glow'):
    for s in (1, -1): plate([(y, z - h), (y + w, z), (y, z + h), (y - w, z)], s * x, t, mat, bev=.002)


def kite(P, x0, x1, c, mat):                                       # 납작한 보석처럼 깎인 판
    bm = bmesh.new(); f = [bm.verts.new((x0, *p)) for p in P]; b = [bm.verts.new((-x0, *p)) for p in P]; a = bm.verts.new((x1, *c)); d = bm.verts.new((-x1, *c)); n = len(P)
    for i in range(n): j = (i + 1) % n; bm.faces.new((f[i], f[j], a)); bm.faces.new((b[j], b[i], d)); bm.faces.new((f[j], f[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, mat, 12)


def hilt():                                                        # 공통: 작은 깎은 목 + 가는 손잡이 + 뾰족한 끝
    kite([(0, 1.12), (.125, .72), (.150, ZC), (.095, .47), (-.095, .47), (-.150, ZC), (-.125, .72)], .058, .135, (0, .66), 's_guard')
    if T >= 3: lz(0, .67, .026, .115, .128, .022)
    else: lathe([(.034, -.140), (.034, .140)], 's_edge', Matrix.Translation((0, 0, .66)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 10, 30)
    lathe([(.070, -.56), (.070, .50)], 's_groove', None, 8); wrap(-.50, .44, .083, .104, 's_cloth' if T == 1 else 's_leather', .098, .013, 14, 5, 1, .002)
    if T > 1: crosscord(-.44, .38, .096, .118, pick(0, 2.1, 2.1, 2.6, 3.1, 3.1), .0085, 's_wire')
    for z in (.465, -.525): lathe([(.09, -.028), (.121, -.016), (.121, .016), (.09, .028)], 's_guard', Matrix.Translation((0, 0, z)) @ Matrix.Scale(.86, 4, (1, 0, 0)), 14, 30)
    lathe([(.075, 0), (.108, .085), (.088, .17), (.004, pick(.24, .34, .40, .40, .40, .46))], 's_guard', at((0, 0, -.55), (0, 0, -1)) @ Matrix.Scale(.80, 4, (1, 0, 0)), 6, 12)
    if T >= 3:
        for s in (1, -1): lathe([(.003, -.075), (.017, 0), (.003, .075)], 's_glow', Matrix.Translation((s * .070, 0, -.665)), 6, 20)
    if T == 1: ribbon(bez((.09, .03, -.46), (.13, .10, -.60), (.10, .12, -.78), (.12, .20, -.98), n=9), .075, 's_cloth', .010, up=(1, 0, 0), jag=.02)


def d1():       # 곧은 칼: 비스듬히 잘린 칼끝
    loft([(-.215, .66), (-.235, 5.66)], [(.165, .66), (.150, 4.78), (-.235, 5.66)], .092, .125, 0, ('s_raw', 's_edge'), .74, None, 44, .35)
    for z in (1.20, 1.235, 1.27, 1.305): tube([V((.062 * (1 if abs(math.sin(a)) < .72 else .25) * math.copysign(1, math.cos(a)) * min(1, abs(math.cos(a)) * 1.6), -.03 + .215 * math.sin(a), z + .025 * math.sin(a))) for a in (2 * PI * i / 20 for i in range(20))], .012, 's_wire', 5, closed=True, ang=180)
    for s in (1, -1): fin([(s * .05, .60), (s * .36, .585), (s * .64, .53)], .125, .105, .03, n=10, pw=.42)


def d2():       # 가늘게 휜 칼: 얕은 홈, S 자 가드
    loft(bz((-.20, .66), (.02, 2.3), (-.56, 3.2), (-.44, 4.55), n=22) + bz((-.44, 4.55), (-.36, 5.25), (.02, 5.88), n=8)[1:], bz((.18, .66), (.40, 2.2), (-.10, 3.1), (.02, 4.50), n=22) + bz((.02, 4.50), (.06, 5.05), (.02, 5.88), n=8)[1:], .095, .125, 0, ('s_body', 's_edge'), .66, lambda u: .017 * smooth((u - .06) / .05) * smooth((.72 - u) / .08), 40, .4)
    fin(bz((-.05, .61), (-.44, .66), (-.70, .50), (-.60, .16), n=12), .135, .105); fin(bz((.05, .61), (.44, .56), (.70, .74), (.60, 1.10), n=12), .135, .105)
    tube(bez((0, .0, -.90), (.02, .16, -.98), (.02, .02, -1.12), (.02, .14, -1.32), n=12), .012, 's_leather', 5, ang=180)


def d3():       # 바늘 장검: 실 같은 번개, 초승달 가드
    E = [(-.205, .66), (-.200, 3.0)] + bz((-.200, 3.0), (-.180, 4.65), (0, 5.95), n=12)[1:]
    loft(E, mir(E), .100, .095, .095, ('s_body', 's_edge'), .5, lambda u: .024 * smooth((u - .08) / .05) * smooth((.74 - u) / .12), 40)
    hair([(0, 1.24), (.007, 1.62), (-.007, 1.98), (.008, 2.40), (-.006, 2.78), (.007, 3.20), (-.004, 3.62), (0, 4.20)], .014, .030)
    for s in (1, -1):
        fin(bz((s * .06, .61), (s * .62, .44), (s * .96, .74), (s * .82, 1.52), n=14), .175, .120, .045); fin(bz((s * .30, .54), (s * .50, .46), (s * .58, .34), (s * .52, .12), n=8), .085, .07, .025)
        fin([(s * .17, .98), (s * .29, 1.16), (s * .325, 1.46)], .115, .06, .03, ('s_body', 's_edge'), 8)


def d4():       # 갈라진 검: 두 갈래 칼끝 사이의 가는 틈
    EA = bz((-.225, .66), (-.13, 1.35), (-.33, 2.1), (-.275, 3.7), n=18) + bz((-.275, 3.7), (-.24, 4.9), (-.085, 5.98), n=9)[1:]; SA = [(0, .66), (0, 1.95)] + bz((0, 1.95), (-.060, 2.5), (-.040, 4.4), (-.085, 5.98), n=14)[1:]
    SB = bz((.225, .66), (.13, 1.35), (.33, 2.1), (.285, 3.4), n=18) + bz((.285, 3.4), (.26, 4.2), (.150, 4.98), n=9)[1:]; EB = [(0, .66), (0, 1.95)] + bz((0, 1.95), (.055, 2.5), (.050, 3.7), (.150, 4.98), n=14)[1:]
    loft(EA, SA, .100, .090, .030, ('s_body', 's_edge'), .60, None, 40, .4); loft(EB, SB, .100, .030, .090, ('s_body', 's_edge'), .40, None, 40, .4)
    for z, w, h in ((1.30, .017, .085), (1.53, .021, .105), (1.80, .025, .130)): lz(0, z, w, h, .030, .030)
    for s in (1, -1):
        fin(bz((s * .06, .62), (s * .72, .46), (s * 1.02, .86), (s * 1.06, 1.78), n=14), .165, .115, .045); fin(bz((s * .26, .60), (s * .62, .66), (s * .76, .96), (s * .72, 1.46), n=12), .110, .085, .03, x=.0)
        fin(bz((s * .24, .54), (s * .46, .42), (s * .52, .26), (s * .44, .04), n=8), .085, .07, .025)


def saw(C, i0, i1, h, p, t):                                      # 아주 고운 톱니 (외곽 C 를 따라, 바깥쪽)
    C = resample([(0, *q) for q in C], 200); P = C[i0:i1]; n = round(length(P) / p); Q = resample(P, n); o = []; sg = 1 if Q[0].y > 0 else -1; k = lambda i: h * min(1, i / 5, (n - i) / 7)
    for i in range(n): d = (Q[i + 1] - Q[i]).normalized(); q = V((0, d.z, -d.y)) * sg; o += [Q[i], Q[i] + d * p * .92 + q * k(i)]
    o.append(Q[-1]); inn = [q - V((0, .035 * sg, 0)) for q in Q[::-1]]; plate([tuple(q[1:]) for q in o + inn], 0, t, 's_edge', bev=.002)


def d5():       # 고운 톱날 장검: 칼날 깃털 + 실고리
    E = bz((-.170, .66), (-.13, 1.7), (-.285, 2.8), (-.245, 4.1), n=20) + bz((-.245, 4.1), (-.20, 5.1), (0, 6.02), n=10)[1:]
    loft(E, mir(E), .100, .085, .085, ('s_black', 's_edge'), .5, lambda u: .022 * smooth((u - .08) / .05) * smooth((.80 - u) / .12), 40); saw(E, 28, 150, .042, .080, .020); saw(mir(E), 28, 150, .042, .080, .020)
    z = 1.26
    for i in range(13): h = .070 + .055 * math.sin(i * PI / 12) + .018 * (i % 2); lz(0, z + h, .009 + .006 * math.sin(i * PI / 12), h, .030, .012); z += 2 * h + .035
    for s in (1, -1):
        for i, (a, l, w) in enumerate(((66, 1.22, .115), (47, 1.20, .115), (28, 1.06, .110), (9, .88, .100), (-11, .66, .085))): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); c2, q2 = math.cos(math.radians(a + 13)), math.sin(math.radians(a + 13)); fin(bz((s * .05, .62), (s * (.05 + c * l * .55), .62 + q * l * .50), (s * (.05 + c2 * l), .62 + q2 * l), n=10), w, .070 - .004 * i, .030, x=.012 * (i % 2), w0=.6)
    N, R, c0 = 72, 1.12, (0, .74); P = []
    for i in range(N): a = 2 * PI * i / N; k = 2 * PI / N; P += [(c0[0] + R * math.cos(a), c0[1] + R * math.sin(a)), (c0[0] + (R + .050) * math.cos(a + k * .9), c0[1] + (R + .050) * math.sin(a + k * .9))]
    plate(P, 0, .026, 's_edge', [circ(*c0, R - .030, 72)], .003); plate(circ(*c0, R - .050, 72), 0, .016, 's_glow', [circ(*c0, R - .062, 72)], .001)


def d6():       # 검은 가시 검: 불꽃처럼 일어선 가시, 얇은 박쥐 날개, 부서진 고리
    BK = ('s_black', 's_edge'); E = bz((-.165, .66), (-.13, 1.8), (-.27, 3.0), (-.215, 4.2), n=20) + bz((-.215, 4.2), (-.17, 5.1), (.03, 6.08), n=10)[1:]; S = bz((.165, .66), (.20, 1.8), (.17, 3.0), (.225, 4.0), n=20) + bz((.225, 4.0), (.20, 5.0), (.03, 6.08), n=10)[1:]
    loft(E, S, .105, .040, .040, BK, .5, None, 40)
    for y, z, l, w in ((-.13, 1.22, .62, .150), (-.17, 2.02, .78, .165), (-.20, 2.92, .70, .160), (-.18, 3.72, .60, .130), (.14, 1.58, .66, .150), (.15, 2.46, .80, .165), (.16, 3.34, .64, .145), (.17, 4.02, .50, .110)): s = 1 if y > 0 else -1; fin(bz((y, z), (y + s * .16, z + l * .28), (y + s * .20, z + l), n=10), w, .066, .026, BK, 10, .8)
    m = [(0, 1.20), (.030, 1.62), (-.022, 2.02), (.034, 2.50), (-.020, 2.96), (.026, 3.42), (-.010, 3.86), (.012, 4.50)]; hair(m, .017, .047, .016)
    for y, z, dy, dz in ((.030, 1.62, .085, .30), (-.022, 2.02, -.095, .32), (.034, 2.50, .085, .34), (-.020, 2.96, -.110, .34), (.026, 3.42, .090, .32), (-.010, 3.86, -.085, .28)): hair([(y, z), (y + dy * .55, z + dz * .42), (y + dy, z + dz)], .011, .040, .022)
    for s in (1, -1):
        U, M_, D = bz((s * .05, .66), (s * .46, .82), (s * .86, 1.16), (s * 1.10, 1.92), n=12), bz((s * .05, .62), (s * .56, .74), (s * .94, .78), (s * 1.30, .98), n=12), bz((s * .05, .58), (s * .46, .54), (s * .74, .36), (s * .86, -.10), n=12)
        for P, w in ((U, .120), (M_, .105), (D, .100)): fin(P, w, .080, .028, BK)
        for a, b, c in ((U, M_, (s * .74, 1.02)), (M_, D, (s * .66, .60))): plate([a[0]] + a[1:10] + bz(a[9], c, b[9], n=6)[1:-1] + b[1:10][::-1], 0, .018, 's_black', bev=.002)
    for a0, a1 in ((-24, 34), (48, 80), (100, 140), (156, 206), (222, 256), (284, 318)): fin([(1.40 * math.cos(math.radians(a)), .70 + 1.40 * math.sin(math.radians(a))) for a in (a0 + (a1 - a0) * i / 12 for i in range(13))], .075, .034, .020, BK, 14, .6, .25)
    for a, h in ((41, .075), (90, .05), (148, .075), (214, .06), (-31, .06)): lz(1.40 * math.cos(math.radians(a)), .70 + 1.40 * math.sin(math.radians(a)), .017, h, .0, .018)


K.GROUP[0] = 'Blade'; globals()['d%d' % T](); K.GROUP[0] = 'Hilt'; hilt(); print('TRIS', T, K.tris()); exec(open(os.path.join(HERE, 'sword_out.py'), encoding='utf-8').read())
