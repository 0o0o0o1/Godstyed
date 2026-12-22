# 튜토리얼 검 6등급 — 게임 느낌 (2026-12-23 사용자: "너무 사실적이지 않고 멋있는 게임같이"). sword_mid.py 의 여섯 콘셉트를 과감한 비율·큰 덩어리·또렷한 면으로.
#   blender -b --factory-startup -P sword_game.py -- <1~6> preview <out.png> [배율] [샘플] [zc,h]
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector as V, Matrix
from wkit import *
import wkit as K, wmat
A = sys.argv[sys.argv.index('--') + 1:]; T = int(A[0]); MODE = A[1]; random.seed(7); reset(); pick = lambda *a: a[T - 1]; ZG = .84
bz = lambda *p, n=16: [(q.y, q.z) for q in bez(*[(0, *a) for a in p], n=n)]
ulen = lambda a, b: length([(0, *q) for q in a]) / length([(0, *q) for q in a + b])
slot = lambda y0, y1, z0, z1, sl=1.25: [(y0, z0 + sl * (y1 - y0)), (y1, z0), (y1, z1), (y0, z1 + sl * (y1 - y0))]


def big(y, z, x0, r=.075, h=.055, mat='g_brass'):               # 큰 볼트 (양쪽 같은 모양)
    for s in (1, -1): lathe([(r * 1.42, 0), (r * 1.30, .022)], 'g_dark', at((s * x0, y, z), (s, 0, 0)), 10, cap0=False); lathe([(r, .02), (r, .02 + h * .62), (r * .70, .02 + h)], mat, at((s * x0, y, z), (s, 0, 0), .26 + y * 3), 6, 25, cap0=False)


def gplate(poly, x, t, mat, bev=.03, holes=()): [plate(poly, q * x, t, mat, holes, bev=bev) for q in (1, -1)]


def core(x, mat='g_steel', sc=1.24):                              # 공통 가드: 큰 팔각 판 + 황동 볼트 다섯
    OC = [(-.40, .69), (-.40, .91), (-.28, 1.03), (.28, 1.03), (.40, .91), (.40, .69), (.28, .57), (-.28, .57)]; f = lambda k: [(a * k, ZG + (b - .80) * k) for a, b in OC]
    plate(f(sc * .93), 0, x * 2 - .04, 'g_dark', bev=.02); gplate(f(sc), x, .10, mat, .035); gplate(f(sc * .62), x + .055, .05, 'g_dark', .02)
    for a in (-.30, .30):
        for b in (-.125, .125): big(a * sc, ZG + b * sc, x + .05, .050, .040)
    big(0, ZG, x + .078, .105, .075)


def grip():                                                      # 공통 손잡이: 굵은 감개 + 테 + 큰 육각 끝
    lathe([(.12, -.66), (.12, .62)], 'g_dark', None, 10); wrap(-.50, .46, .135, .160, pick('g_cloth', 'g_canvas', 'g_leather', 'g_leather', 'g_leatherdk', 'g_leatherdk'), .225, .046, 14, 5, 1, .004)
    if T >= 2: crosscord(-.38, .34, .190, .215, pick(0, 1.05, 1.05, 1.6, 1.6, 1.6), .024, 'g_cord')
    for z in (.50, -.55): lathe([(.15, -.07), (.215, -.05), (.215, .05), (.15, .07)], pick('g_steel', 'g_steel', 'g_brass', 'g_brass', 'g_brass', 'g_brass'), Matrix.Translation((0, 0, z)), 12, 30)
    r = pick(.20, .21, .22, .235, .245, .245); lathe([(r * .82, 0), (r, .05), (r, .17), (r * .80, .23)], pick('g_steel', 'g_steel', 'g_steel', 'g_dark', 'g_dark', 'g_dark'), at((0, 0, -.62), (0, 0, -1)), 6, 25)
    if T == 1: lathe([(.09, 0), (.09, .10), (.06, .14)], 'g_brass', at((0, 0, -.84), (0, 0, -1)), 6, 25); [ribbon(bez((.02 * q, .15, -.48), (.14 * q, .34, -.60), (.05 * q, .26, -.92), (.16 * q, .40 + .08 * q, -1.22 - .10 * q), n=8), .16, 'g_cloth', .022, up=(1, 0, 0), jag=.05, seed=4 + q) for q in (1, -1)]
    elif T < 6: lathe([(.15, 0), (.17, .06), (.13, .10), (.004, pick(0, .24, .40, .34, .42, 0))], 'g_brass' if T < 4 else 'g_steel', at((0, 0, -.83), (0, 0, -1)), 6, 25)


def d1():       # 고철 대검: 위로 넓어지는 판, 큰 이 빠짐, 덧댄 판, 천 감은 밑동
    S = [(.27, .95), (.37, 5.20)]; tip = [(-.50, 6.35)]; u = ulen(S, tip)
    sblade([(-.32, .95), (-.44, 4.6), (-.50, 6.35)], S + tip, .17, .27, ('g_rust', 'g_edgeold'), lambda q: .75 if q < u - .01 else .10, None, 16, nick=.17, nn=4, seed=11, tip=.3, sbw=lambda q: .05 if q < u - .01 else .22, must=(u,))
    q = slot(-.10, .24, 2.75, 3.55, .7); gplate(q, .095, .055, 'g_steel', .022); [big(y, z, .118, .055, .04) for y, z in ((-.02, 3.60), (.15, 2.98))]
    for k, (z, tl) in enumerate(((1.40, .10), (1.63, .02), (1.87, .12))): L = loop(.105, .345, 0, 26, .09); j = max(range(len(L)), key=lambda q: L[q].y); L = L[j:] + L[:j]; flatbar([V((p.x, p.y - .02, z + tl * p.y)) for p in L + [L[0]]], .25, .040, 'g_cloth', up=(1, 0, 0))
    ribbon(bez((.13, .20, 1.55), (.20, .52, 1.60), (.10, .55, 1.25), (.16, .74, .98), n=8), .17, 'g_cloth', .022, up=(1, 0, 0), jag=.05, seed=3)
    P = resample(bez((0, -1.05, 1.22), (0, -.62, .80), (0, 0, .84), n=12)[:-1] + bez((0, 0, .84), (0, .62, .80), (0, 1.05, 1.22), n=12), 30); tube(P, lambda i, a: .082 + (.022 if i % 2 else 0), 'g_rust', 8, ang=50); core(.135)


def d2():       # 스패너 곡도: 크게 휘어 앞이 무거운 칼
    E = bz((-.30, .95), (.06, 2.7), (-1.06, 3.7), (-.94, 5.15), n=20) + bz((-.94, 5.15), (-.90, 5.95), (-.46, 6.70), n=8)[1:]; S = bz((.30, .95), (.66, 2.6), (-.06, 3.6), (.24, 5.16), n=20); tip = [(-.46, 6.70)]; u = ulen(S, tip)
    sblade(E, S + tip, .19, lambda q: .24 + .16 * smooth((q - .3) / .3), ('g_dark', 'g_edge'), lambda q: .7 if q < u - .01 else .10, None, 26, nick=.12, nn=2, seed=5, tip=.35, sbw=lambda q: .07 if q < u - .01 else .24, must=(u,))
    gplate([(-.10, 1.0), (-.10, 1.72), (.14, 2.34), (.40, 2.02), (.36, 1.0)], .112, .06, 'g_steel', .025); big(.12, 1.42, .14, .062, .045); big(.19, 1.92, .14, .062, .045)
    for z, y, r in ((3.10, .10, .105), (3.72, -.08, .125), (4.40, -.16, .145)): lathe([(r, -.103), (r, .103)], 'g_black', Matrix.Translation((0, y, z)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 14); [lathe([(r * 1.32, 0), (r * 1.22, .035), (r, .035), (r * .98, .0)], 'g_brass', at((q * .092, y, z), (q, 0, 0)), 14, 35) for q in (1, -1)]; lathe([(r * .52, -.110), (r * .52, .110)], 'g_glow', Matrix.Translation((0, y, z)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 6)
    c, s = math.cos, math.sin; Y, R = -.98, .33; hd = [(Y + R * c(a), ZG + R * s(a)) for a in (math.radians(34 + 20 * i) for i in range(7))]; hd2 = [(Y + R * c(a), ZG + R * s(a)) for a in (math.radians(206 + 20 * i) for i in range(7))]
    jaw = hd + [(Y - .26, ZG + .15), (Y + .05, ZG + .15), (Y + .14, ZG), (Y + .05, ZG - .15), (Y - .26, ZG - .15)] + hd2 + [(-.60, ZG - .13), (.62, ZG - .12)] + [(.92 + .27 * c(a), ZG + .27 * s(a)) for a in (math.radians(-154 + 28 * i) for i in range(12))] + [(.62, ZG + .12), (-.60, ZG + .13)]
    plate(jaw, 0, .24, 'g_steel', [circ(.92, ZG, .165, 6)], .045, seg=1); core(.165)


def d3():       # 톱날 너클 검: 길고 날카로운 실루엣, 큰 톱니 여섯
    E = bz((-.30, .95), (-.44, 3.0), (-.26, 5.0), (-.42, 7.45), n=20); S = [(.27, .95), (.31, 4.55)]; tip = bz((.31, 4.55), (.10, 5.7), (-.42, 7.45), n=10)[1:]; u = ulen(S, tip)
    sblade(E, S + tip, .19, .25, ('g_dark', 'g_edge'), lambda q: .75 if q < u - .01 else .08, (.49, .71, .055, .16, .62), 26, nick=.10, nn=2, seed=3, tip=.3, sbw=lambda q: .05 if q < u - .01 else .20, must=(u,))
    gplate([(-.005, 2.30), (.022, 2.20), (.050, 2.34), (.066, 4.05), (.050, 4.50), (.026, 4.0)], .052, .030, 'g_glow', .004)
    O = [(.16, 1.86), (.30, 1.92)]
    for i in range(6): z = 1.98 + i * .46; h = .26 + .035 * i; O += [(.315, z), (.42, z + .10), (.33 + h, z + .40), (.33 + h * .92, z + .47), (.36, z + .37)]
    O += [(.31, 4.78), (.16, 4.86)]; plate(O, 0, .115, 'g_edge', bev=.032)
    gplate([(-.12, 1.0), (-.12, 1.62), (.06, 2.10), (.36, 1.66), (.36, 1.0)], .115, .06, 'g_steel', .025); big(.12, 1.44, .143, .062, .045)
    kp = bez((0, -.40, .86), (0, -.92, .90), (0, -.94, .42), n=5)[:-1] + [V((0, -.94, .42)), V((0, -.92, -.10))] + bez((0, -.92, -.10), (0, -.90, -.78), (0, -.16, -.74), n=6); flatbar(kp, .27, .095, 'g_steel')
    for z, y in ((.46, -.96), (.10, -.955), (-.26, -.93)): lathe([(.125, 0), (.105, .05), (.004, .36)], 'g_edge', at((0, y - .02, z), (0, -1, .16)), 6, 25); lathe([(.15, 0), (.15, .055), (.12, .075)], 'g_brass', at((0, y - .02, z), (0, -1, .16)), 8, 30)
    q = bez((0, .40, .84), (0, 1.02, .78), (0, 1.02, 1.42), n=9); tube(q, lambda i, a: .115 * (1 - i / 9) ** .7 + .004, 'g_steel', 6, ang=30, up=(1, 0, 0)); core(.150)


def d4():       # 톱니바퀴 대검: 아주 넓은 몸, 도끼날 같은 세 조각
    B = [(-.30, .95), (-.44, 1.60), (-.44, 6.10), (.34, 5.10), (.44, 5.24), (1.02, 6.12), (.92, 5.05), (.60, 4.42), (.62, 4.02), (1.02, 4.44), (.88, 3.52), (.60, 3.02), (.62, 2.62), (.96, 2.98), (.82, 2.16), (.56, 1.76), (.32, 1.40), (.32, .95)]
    plate(B, 0, .17, 'g_dark', [circ(.08, 4.62, .235, 8, PI / 8), circ(.08, 3.98, .205, 8, PI / 8), circ(.08, 3.43, .175, 8, PI / 8)], .042)
    for z, r in ((4.62, .235), (3.98, .205), (3.43, .175)): plate(circ(.08, z, r + .02, 8, PI / 8), 0, .075, 'g_glow', [circ(.08, z, r - .045, 8, PI / 8)], .004)
    for z in (3.04, 4.48): plate(rrect(-.395, -.17, z - .022, z + .022, .008, 1), 0, .19, 'g_glow', bev=.004)
    for z0, z1, top in ((1.66, 2.98, 0), (3.10, 4.42, 0), (4.54, 5.9, 1)):
        E = bz((-.70, z0 + .02), (-1.02, (z0 + z1) / 2), (-.70, z1 - .02), n=8); S = [(-.16, z0), (-.16, z1)]
        if top: E = bz((-.72, z0 + .02), (-1.06, 5.5), (-.86, 7.15), n=10); S = [(-.16, z0), (-.16, 5.70)]; tip = [(-.86, 7.15)]; u = ulen(S, tip); S += tip
        sblade(E, S, .28, .36, ('g_steel', 'g_edge'), (lambda q: .85) if not top else (lambda q: .85 if q < u - .01 else .10), None, 10 if not top else 14, nick=.12, nn=1, seed=int(z0 * 10), tip=.45, sbw=(lambda q: .05) if not top else (lambda q: .05 if q < u - .01 else .20), must=() if not top else (u,))
        for z in ((z0 + .30, z1 - .30) if not top else (z0 + .30, z0 + .92)): big(-.31, z, .140, .085, .06)
    gplate([(-.10, 1.0), (-.10, 2.92), (.50, 2.55), (.50, 1.92), (.30, 1.48), (.30, 1.0)], .115, .07, 'g_hazard', .025); [big(y, z, .148, .055, .04) for y, z in ((.01, 2.68), (.38, 2.42), (.01, 1.80))]
    for x in (1, -1): gear(0, ZG, .66, .90, 10, x * .215, .10, 'g_dark', 5, .001, .5) if False else plate([(r * math.cos(a), ZG + r * math.sin(a)) for i in range(10) for r, a in ((r, 2 * PI * (i + d) / 10) for d, r in ((-.32, .66), (-.17, .90), (.17, .90), (.32, .66)))], x * .215, .10, 'g_steel', bev=.030)
    core(.300)
    for s in (1, -1): lathe([(.11, .40), (.11, .98), (.17, 1.0), (.19, 1.05), (.19, 1.20), (.15, 1.26)], 'g_brass', at((0, 0, ZG), (0, s, 0)), 6, 25)


def bigchain(path, p):                                            # 굵은 톱 체인
    Q = resample(path, round(length(path) / p)); C = [(-.12, 0), (-.115, .17), (-.05, .245), (.12, .19), (.12, .12), (.035, .08), (.03, 0)]
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; t = (b - a).normalized(); nn = V((0, -t.z, t.y)); M = Matrix.Translation((a + b) / 2) @ Matrix(((1, 0, 0), t, nn)).transposed().to_4x4()
        if i % 2 == 0: plate(C, 0, .13, 'g_edge', bev=.022, M=M); [plate(lobes(p, .068, .85, 2), q * .088, .045, 'g_dark', bev=.012, M=M) for q in (1, -1)]
        else: plate(lobes(p, .068, .85, 2), 0, .12, 'g_brass', bev=.012, M=M)


def d5():       # 엔진 톱 검
    E0, E1, S0, ZE, ZS, TH = -.34, -.46, .36, 7.40, 5.72, .19; yb = lambda z: E0 + (E1 - E0) * (z - .95) / (ZE - .95); SL = (ZE - ZS) / (S0 + .06 - E1); S = [(S0, .95), (S0 + .06, ZS)]; tip = [(E1, ZE)]; u = ulen(S, tip)
    sblade([(E0, .95), (E1, ZE)], S + tip, TH, .28, ('g_black', 'g_edge'), lambda q: .75 if q < u - .01 else .08, None, 14, tip=.35, sbw=lambda q: .06 if q < u - .01 else .26, must=(u,))
    z1, z2 = 1.62, 5.62; gplate([(-.14, z1), (yb(z1) - .13, z1), (yb(z2) - .13, z2 - .10), (yb(z2) - .02, z2 + .16), (-.16, z2 + .02)], .110, .075, 'g_steel', .028)
    for z in (2.15, 3.10, 4.05, 5.0): big(-.30, z, .140, .062, .045)
    path = [V((0, yb(z1) - .10, z1 - .22))] + [V((0, yb(z) - .185, z)) for z in (z1 + (z2 - .12 - z1) * i / 12 for i in range(13))] + [V((0, yb(z2) - .10, z2 + .12)), V((0, yb(z2) + .06, z2 + .20))]; bigchain(path, .27)
    gplate([(-.02, 1.0), (-.02, 2.75), (.20, 2.42), (.20, 5.30), (.46, 4.88), (.44, 1.0)], .115, .065, 'g_dark', .026); [big(.33, z, .143, .055, .04) for z in (2.55, 3.35, 4.15, 4.80)]
    for a, b in ((3.05, 3.75), (4.05, 4.75)): gplate(slot(-.05, .10, a, b, SL * .8), .098, .022, 'g_glow', .006)
    C = [(-.58, .46), (-.72, .70), (-.72, 1.26), (-.54, 1.58), (.34, 1.72), (.62, 1.46), (.64, .70), (.48, .46)]; plate(C, 0, .50, 'g_red', bev=.075, seg=1); plate([(a * .86 - .005, .92 + (b - .92) * .80 + .06) for a, b in C], 0, .60, 'g_dark', bev=.035); core(.315)
    for k in range(3): gplate(slot(-.40 + k * .17, -.31 + k * .17, 1.24, 1.40, .5), .303, .012, 'g_glow', .004)
    plate(rrect(.55, 1.30, .84, 1.36, .05, 1), 0, .30, 'g_dark', bev=.03)
    for k in range(4): s = .33 - .02 * k; plate(rrect(.70 + k * .135, .775 + k * .135, 1.10 - s, 1.10 + s, .03, 1), 0, s * 1.8, 'g_steel', bev=.022)
    lathe([(.12, 0), (.12, .08), (.075, .10), (.075, .22), (.04, .24), (.04, .32)], 'g_brass', at((0, 1.28, 1.10), (0, 1, .12)), 8, 30, cap0=False); tube(bez((0, 1.56, 1.13), (.05, 1.98, 1.14), (.30, 1.52, .42), (.22, .50, .60), 10), .045, 'g_rubber', 7, ang=70)
    for x in (.135, -.135):
        P = bez((x, .58, 1.42), (x, .80, 1.95), (x * 1.1, .64, 2.30), n=5) + bez((x * 1.1, .64, 2.30), (x * 1.2, .56, 2.70), (x * 1.5, .98, 3.20), n=5)[1:]; tube(P, .105, 'g_steel', 8, ang=50); d = (P[-1] - P[-2]).normalized(); lathe([(.105, -.34), (.155, -.31), (.155, -.18), (.125, -.16), (.125, -.06), (.165, -.03), (.185, .16), (.135, .16), (.10, .0)], 'g_brass', at(P[-1], d), 8, 30, cap0=False); lathe([(.128, .06), (.128, .10)], 'g_glow', at(P[-1], d), 8, 30)
    kp = bez((0, -.56, .72), (0, -1.10, .70), (0, -1.02, .05), n=5)[:-1] + bez((0, -1.02, .05), (0, -.98, -.80), (0, -.18, -.76), n=7); tube(kp, .085, 'g_dark', 6, ang=30); tube([(0, -1.03 + .010 * i, .30 - .085 * i) for i in range(7)], lambda i, a: .118 + (.016 if i % 2 else 0), 'g_rubber', 8, ang=50)


def d6():       # 이빨과 발톱의 검: 큰 이빨 여섯, 거대한 발톱
    E0, E1, S0, ZE, ZS, TH = -.24, -.36, .36, 6.0, 5.2, .22; yb = lambda z: E0 + (E1 - E0) * (z - .95) / (ZE - .95); S = [(S0, .95), (S0 + .04, ZS)]; tip = [(E1, ZE)]; u = ulen(S, tip)
    sblade([(E0, .95), (E1, ZE)], S + tip, TH, .08, ('g_black', 'g_black'), lambda q: .7, None, 12, tip=.2, sbw=lambda q: .07, must=(u,)); K.GROUP[0] = 'Bone'
    zz = (1.62, 2.38, 3.14, 3.90, 4.66, 5.38)
    for i, z in enumerate(zz): k = (1.62, 1.85, 1.70, 1.98, 1.80, 1.50)[i]; M = Matrix.Translation((0, yb(z) + .04, z)) @ Matrix.Scale(k, 4); e = bz((.03, -.27), (-.34, -.19), (-.42, .36), n=9); s = bz((.03, .17), (-.12, .15), (-.42, .36), n=9); sblade(e, s, .135, .16, ('g_tooth', 'g_tooth'), lambda u: .5, None, 8, seed=i, M=M, tip=.22)
    ck = [(.02, 1.55), (.13, 2.05), (.03, 2.45), (.14, 2.95), (.02, 3.30), (.15, 3.85), (.04, 4.20), (.12, 4.62)]; wd = (.012, .036, .050, .058, .062, .054, .040, .010)
    gplate([(y - w, z + w * .4) for (y, z), w in zip(ck, wd)] + [(y + w, z - w * .4) for (y, z), w in list(zip(ck, wd))[::-1]], .110, .016, 'g_glow', .002)
    for y, z, a, b in ((.03, 2.45, -.10, 2.72), (.02, 3.30, -.11, 3.08), (.15, 3.85, .21, 4.12), (.04, 4.20, -.09, 4.46)): gplate([(y - .012, z - .035), (y + .012, z + .035), (a, b)], .110, .016, 'g_glow', .001)
    K.GROUP[0] = 'Blade'; gplate([(yb(1.0) - .06, 1.0), (yb(5.7) - .06, 5.62), (yb(5.7) + .13, 5.40), (yb(1.0) + .13, 1.0)], .135, .075, 'g_steel', .028)
    for a, b in zip(zz, zz[1:]): z = (a + b) / 2 - .02; big(yb(z) + .035, z, .165, .062, .045)
    gplate([(.02, 1.0), (.02, 2.42), (.22, 2.10), (.22, 4.86), (.46, 4.52), (.44, 1.0)], .130, .065, 'g_dark', .026); [big(.34, z, .158, .055, .04) for z in (2.35, 3.15, 3.95)]
    K.GROUP[0] = 'Bone'; hook = resample(bez((0, .06, 4.70), (0, .86, 5.90), (0, .50, 7.40), (0, -.98, 7.72), 18), 15); o = tube(hook, lambda i, a: (.40 * (1 - i / 15) ** .66 + .004) * (.70 if i == 0 else 1.08 if i in (2, 5) else 1) * (1 + .07 * math.cos(3 * a)), 'g_claw', 9, up=(0, 1, 0), ang=40)
    for v in o.data.vertices: v.co.x *= .60
    for z, tl in ((4.98, .16), (5.24, -.14), (5.50, .12)): coil(0, .06 + (z - 4.98) * .22, z, .265, .50 - (z - 5.0) * .08, 'g_cord', .036, 2, .072, tl, 14)
    for x in (1, -1):
        for s in (1, -1): J = resample(bez((x * .34, -s * .06, .44), (x * .44, s * .92, .28), (x * .40, s * 1.10, 1.36), (x * .20, s * .74, 2.36), 14), 11); tube(J, lambda i, a: (.168 * (1 - i / 11) ** .66 + .004) * (.8 if i == 0 else 1) * (1 + .06 * math.cos(3 * a)), 'g_tusk', 8, ang=45, up=(1, 0, 0))
        for k in range(3): tube([V((x * .345 + .180 * math.cos(a), -.075 + k * .075 + .02 * math.sin(a), .445 + .185 * math.sin(a))) for a in (2 * PI * i / 11 for i in range(11))], .036, 'g_cord', 5, closed=True, ang=180)
    for s in (1, -1): fang(bez((0, s * .40, .82), (0, s * 1.50, .66), (0, s * 1.66, 1.42), (0, s * 1.34, 2.20), 14), .185, 'g_horn', 8, .06, 1.); lathe([(.20, 0), (.225, .05), (.225, .13), (.19, .18)], 'g_brass', at((0, s * .60, .795), (0, s, -.10)), 9, 30)
    K.GROUP[0] = 'Hilt'; core(.200)
    for i in range(3): a = PI / 2 + i * 2 * PI / 3; c, s = math.cos(a), math.sin(a); fang(bez((c * .12, s * .12, -.76), (c * .42, s * .42, -.90), (c * .32, s * .32, -1.24), (c * .05, s * .05, -1.40), 10), .100, 'g_horn', 7, .05, 1.)


K.GROUP[0] = 'Blade'; globals()['d%d' % T](); grip()
MAP = dict(bolt='g_brass', steel_dark='g_dark', steel_plate='g_steel', steel_zinc='g_steel', cord='g_cord', weld='g_dark')
for o in K.OBJ: o[1] = MAP.get(o[1], o[1])
print('TRIS', T, K.tris()); exec(open(os.path.join(HERE, 'sword_out.py'), encoding='utf-8').read())
