# 튜토리얼 검 6등급 — 같은 시리즈 + 등급마다 다른 실루엣 (2026-12-23 사용자: 다 다르면 "다른 무기 같다", 다 같으면 "너무 똑같다" → 그 중간).
#   공통: 가운데 팔각 볼트 판(크기·볼트 자리 같음) + 감은 손잡이 + 육각 끝 + 어두운 몸통/밝은 날 + 비스듬히 자른 덧판과 칼끝(끝은 늘 날 쪽)
#   다름: 칼날 모양과 가드에 끼운 물건 (철근 → 스패너 → 가시 너클 → 톱니바퀴 → 엔진 → 엄니와 뿔)
#   blender -b --factory-startup -P sword_mid.py -- <1~6> preview <out.png> [배율] [샘플] [zc,h]
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector as V, Matrix
from wkit import *
import wkit as K, wmat
A = sys.argv[sys.argv.index('--') + 1:]; T = int(A[0]); MODE = A[1]; random.seed(7); reset(); pick = lambda *a: a[T - 1]; ZG = .80
bz = lambda *p, n=16: [(q.y, q.z) for q in bez(*[(0, *a) for a in p], n=n)]
slot = lambda y0, y1, z0, z1, sl=1.25: [(y0, z0 + sl * (y1 - y0)), (y1, z0), (y1, z1), (y0, z1 + sl * (y1 - y0))]


def strap(x, lev, yo, sl, mat, t=.038):                          # 칼등 덧판: 안쪽 끝이 칼끝처럼 비스듬함 (모든 등급 공통 모양)
    pl = [(lev[0][0], 1.0)]
    for i, (y, z) in enumerate(lev): y2 = lev[i + 1][0] if i + 1 < len(lev) else yo; pl += [(y, z), (y2, z - sl * (y2 - y))]
    pl.append((yo, 1.0)); [plate(pl, q * x, t, mat, bev=.010) for q in (1, -1)]


def core(x, plmat, back=None):                                    # 공통 가드: 팔각 볼트 판
    OC = [(-.40, .69), (-.40, .91), (-.28, 1.03), (.28, 1.03), (.40, .91), (.40, .69), (.28, .57), (-.28, .57)]
    if back: plate([(a * .94, ZG + (b - ZG) * .92) for a, b in OC], 0, x * 2 - .05, back, bev=.006)
    for q in (1, -1): plate(OC, q * x, .052, plmat, bev=.014)
    for a in (-.27, .27):
        for b in (.70, .90): through(a, b, x + .026, .042, .034)
    through(0, ZG, x + .026, .062, .050)


def grip():                                                      # 공통 손잡이: 굵기·길이 같음, 감개만 다름
    trim = pick('steel_dark', 'steel_zinc', 'steel_zinc', 'steel_plate', 'steel_saw', 'steel_plate'); lathe([(.10, -.64), (.10, .60)], 'steel_dark', None, 10)
    wrap(-.54, .50, .118, .140, pick('cloth', 'canvas', 'leather', 'leather', 'leather_black', 'leather_black'), .150, .026, 14, 4, 1, .006 if T < 3 else .004)
    if T >= 2: crosscord(-.42, .36, .152, .174, pick(0, 1.6, 1.6, 2.1, 2.1, 2.1), .0145, 'wire' if T in (4, 5) else 'cord')
    if T == 1: band(.47, .10, .140, .160, 'tape', t=.008, tilt=.02); band(-.50, .11, .140, .160, 'tape', t=.008, tilt=-.03); ribbon(bez((.135, .02, -.42), (.20, .08, -.60), (.17, .16, -.80), (.20, .13, -1.02), n=9), .10, 'cloth', up=(1, 0, 0), jag=.05)
    elif T < 5: clamp(.455, .142, .162); clamp(-.50, .142, .162)
    else:
        for z in (.455, -.52): band(z, .10, .140, .162, trim, t=.026); band(z, .035, .150, .172, 'steel_dark', t=.028)
    r = pick(.150, .158, .165, .178, .190, .190); h = pick(.14, .14, .15, .16, .17, .17); lathe([(.05, 0), (r * 1.10, 0), (r * 1.10, .028), (r * 1.04, .036)], 'steel_dark', at((0, 0, -.60), (0, 0, -1)), 16); nut((0, 0, -.636), (0, 0, -1), r, h, 'steel_plate' if T < 5 else trim, .42); z = -.636 - h + .02
    if T == 1: lathe([(.055, 0), (.055, .14), (.043, .155)], 'bolt', at((0, 0, z), (0, 0, -1)), 8)
    elif T == 2: lathe([(.075, 0), (.075, .09), (.05, .125)], 'steel_dark', at((0, 0, z), (0, 0, -1)), 8)
    elif T < 6: lathe([(.115, 0), (.115, .05), (.09, .075), (.006, pick(0, 0, .34, .26, .30, 0))], 'steel_dark', at((0, 0, z), (0, 0, -1)), 6, 25)
    if T in (4, 5): dogtag((0, .15, -.70))


def d1():       # 곧은 고철판
    ZE, ZS, E0, E1, S, TH = 5.97, 5.26, -.265, -.315, .25, .078; ey = lambda z: E0 + (E1 - E0) * (z - .92) / (ZE - .92)
    chips = [(ey(z) + .005, z, s, z * 3) for z, s in ((2.2, .055), (3.05, .035), (3.42, .075), (4.55, .045), (5.2, .03))] + [(S + .01, 2.05, .05, 1), (S + .015, 3.9, .07, 2), (S + .01, 4.62, .04, 1)]
    blade([(E0, .92), (E1, ZE), (S, ZS), (S, .92)], TH, [(0, .20), (1, .16)], ('blade_rust', 'edge_rough'), chips)
    for x in (1, -1): q = slot(-.02, .17, 2.50, 2.86); plate(q, x * (TH / 2 + .009), .02, 'steel_plate', bev=.006); bead([(x * (TH / 2 + .008), *a) for a in q + q[:1]], .017, seed=3); bead([(x * (TH / 2 + .012), -.25, 1.04), (x * (TH / 2 + .012), .24, 1.04)], .021, seed=4 + x)
    core(.076, 'steel_plate', 'steel_dark'); RL = .60; tube([(0, -RL + 2 * RL * i / 36, ZG) for i in range(37)], lambda i, a: .040 + (.013 if i % 2 else 0), 'rebar', 7, ang=60); [nut((0, s * (RL + .02), ZG), (0, s, 0), .062, .07, 'steel_dark', .6) for s in (1, -1)]


def d2():       # 앞으로 휜 판스프링 칼 + 스패너 가드
    E = bz((-.25, .92), (-.10, 2.5), (-.66, 3.9), (-.66, 5.0), n=22) + bz((-.66, 5.0), (-.66, 5.55), (-.44, 6.15), n=8)[1:]; S = bz((.27, .92), (.42, 2.5), (.02, 3.7), (.16, 5.12), n=22); u = length([(0, *q) for q in S]); S += [(-.44, 6.15)]; u /= length([(0, *q) for q in S])
    sblade(E, S, .086, lambda q: .19 + .07 * smooth((q - .35) / .3), ('blade_spring', 'edge_clean'), lambda q: .8 if q < u - .02 else .12, None, 34, nick=.05, nn=5, seed=4, sbw=lambda q: .03 if q < u - .01 else .11, must=(u,))
    strap(.086 / 2 + .019, [(-.05, 1.72)], .285, 1.15, 'steel_plate')
    for y, z in ((.05, 1.24), (.18, 1.24)): through(y, z, .081, .040, .032)
    for z, y in ((2.35, .15), (2.78, .10), (3.21, .035)): lathe([(.050, -.0445), (.050, .0445)], 'steel_dark', Matrix.Translation((0, y, z)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 12)
    core(.122, 'steel_plate'); c, s = math.cos, math.sin; z0 = ZG; R = .205; Y = -.72
    hd = [(Y + R * c(a), z0 + R * s(a)) for a in (math.radians(36 + 16 * i) for i in range(8))]; hd2 = [(Y + R * c(a), z0 + R * s(a)) for a in (math.radians(212 + 16 * i) for i in range(8))]
    jaw = hd + [(Y - .19, z0 + .09), (Y + .02, z0 + .09), (Y + .08, z0), (Y + .02, z0 - .09), (Y - .19, z0 - .09)] + hd2 + [(-.48, z0 - .088), (.50, z0 - .078)] + [(.68 + .175 * c(a), z0 + .175 * s(a)) for a in (math.radians(-154 + 25.6 * i) for i in range(13))] + [(.50, z0 + .078), (-.48, z0 + .088)]
    plate(jaw, 0, .185, 'steel_zinc', [circ(.68, z0, .105, 12)], .020, seg=2)


def d3():       # 길고 뾰족한 톱날검 + 가시 너클
    E = [(-.255, .92), (-.262, 3.0), (-.27, 5.0), (-.255, 6.92)]; S = [(.225, .92), (.225, 3.0), (.225, 4.86)]; u = length([(0, *q) for q in S]); S += bz((.225, 4.86), (.04, 5.55), (-.255, 6.92), n=10)[1:]; u /= length([(0, *q) for q in S])
    sblade(E, S, .094, .165, ('blade_dark', 'edge_clean'), lambda q: .85 if q < u - .01 else .10, (.50, .78, .026, .10, .66), 40, nick=.035, nn=4, seed=2, sbw=lambda q: .03 if q < u - .01 else .10, must=(u,))
    O = [(.12, 1.92), (.225, 1.98)]
    for i in range(11): z = 2.04 + i * .238; O += [(.232, z), (.30, z + .05), (.385, z + .165), (.392, z + .195), (.275, z + .185)]
    O += [(.225, 4.70), (.12, 4.76)]; plate(O, 0, .058, 'steel_saw', bev=.009)
    strap(.047 + .019, [(-.07, 1.86)], .262, 1.35, 'steel_plate')
    for y, z in ((.03, 1.22), (.17, 1.22), (.13, 1.50)): through(y, z, .085, .038, .030)
    core(.110, 'steel_plate', 'steel_dark')
    q = bez((0, .34, ZG), (0, .76, .80), (0, .80, 1.12), n=7) + bez((0, .80, 1.12), (0, .80, 1.30), (0, .64, 1.27), n=4)[1:]; tube(q, lambda i, a: .062 - .0020 * i, 'steel_plate', 8, ang=60); lathe([(0, -.07), (.056, -.04), (.070, 0), (.056, .04), (0, .07)], 'steel_plate', Matrix.Translation(q[-1]), 9, 70)
    kp = bez((0, -.34, .80), (0, -.72, .82), (0, -.74, .40), n=6)[:-1] + [V((0, -.74, .40)), V((0, -.72, .12)), V((0, -.70, -.16))] + bez((0, -.70, -.40), (0, -.68, -.74), (0, -.14, -.70), n=6); flatbar(kp, .20, .044, 'steel_plate')
    for z, y in ((.42, -.755), (.14, -.738), (-.14, -.720), (-.40, -.715)): nut((0, y, z), (0, -1, .06), .074, .038, 'steel_dark', .5); lathe([(.054, .02), (.048, .07), (.004, .225)], 'steel_saw', at((0, y, z), (0, -1, .10)), 8, 40)


def d4():       # 넓은 철거 대검 + 톱니바퀴
    B = [(-.27, .95), (-.40, 1.50), (-.40, 6.02), (.30, 5.22), (.36, 5.30), (.72, 5.98), (.66, 5.22), (.47, 4.66), (.48, 4.28), (.74, 4.54), (.64, 3.90), (.47, 3.48), (.48, 3.12), (.72, 3.34), (.62, 2.70), (.46, 2.30), (.45, 1.72), (.29, 1.36), (.29, .95)]
    plate(B, 0, .094, 'blade_dark', [circ(.04, 4.88, .170, 14), circ(.04, 4.32, .155, 14), circ(.04, 3.80, .140, 14), circ(.04, 3.33, .122, 14)], .016)
    for z0, z1, top in ((1.60, 2.94, 0), (3.02, 4.36, 0), (4.44, 5.62, 1)):
        E = [(-.62, z0 + .02), (-.685, (z0 + z1) / 2), (-.62, z1 - .02)]; S = [(-.165, z0), (-.165, (z0 + z1) / 2), (-.165, z1)]
        if top: E = [(-.62, z0 + .02), (-.69, 5.2), (-.70, 6.0), (-.66, 6.78)]; S = [(-.165, z0), (-.165, 5.0), (-.165, 5.72), (-.66, 6.78)]
        sblade(E, S, .160, .245, ('blade_steel', 'edge_clean'), lambda u: .9, None, 12 if not top else 18, nick=.05, nn=2, seed=int(z0 * 10), tip=.40)
        for z in (z0 + .22, (z1 - .22) if not top else z0 + .80): through(-.275, z, .080, .054, .042)
    strap(.047 + .021, [(-.10, 2.96)], .40, .62, 'sign', .042)
    for y, z in ((-.02, 1.64), (.29, 1.64), (-.02, 2.15), (.29, 2.08), (-.02, 2.66), (.29, 2.50)): through(y, z, .090, .038, .030)
    for x in (1, -1): gear(0, ZG, .545, .69, 14, x * .192, .058, 'steel_dark', 8, .034, .465)
    core(.247, 'steel_plate', 'steel_dark')
    for s in (1, -1): tube([(0, s * (.36 + .56 * i / 16), ZG) for i in range(17)], lambda i, a: .054 + (.015 if i % 2 else 0), 'rebar', 8, ang=60); nut((0, s * .90, ZG), (0, s, 0), .098, .11, 'steel_plate', .5)


def d5():       # 엔진 검: 날 쪽에 톱 체인이 돌고 칼끝은 강철
    E0, E1, S, ZE, ZS, TH = -.29, -.37, .29, 6.86, 5.62, .096; yb = lambda z: E0 + (E1 - E0) * (z - .92) / (ZE - .92); SL = (ZE - ZS) / (S - E1)
    blade([(E0, .92), (E1, ZE), (S, ZS), (S, .92)], TH, [(0, .22), (1, .20)], ('blade_onyx', 'edge_fine'), holes=[(slot(-.055, .075, a, b, SL), -.3, .3) for a, b in ((2.60, 3.26), (3.52, 4.18), (4.44, 5.02))])
    z1, z2 = 1.42, 5.50; bar = [(-.13, z1), (yb(z1) - .12, z1)] + [(yb(z2) - .12 + .11 * (1 - math.cos(a)), z2 + .15 * math.sin(a)) for a in (PI / 2 * i / 6 for i in range(7))] + [(-.17, z2 + .15), (-.12, z2 - .02)]
    plate(bar, 0, .134, 'steel_plate', [slot(-.325, -.255, z, z + .36, SL) for z in (2.35, 3.35, 4.35)], bev=.010)
    for z in (1.98, 3.02, 4.02, 5.28): through(-.235, z, .068, .036, .028)
    path = [V((0, yb(z1) - .02, z1 - .20)), V((0, yb(z1) - .138, z1 + .0))] + [V((0, yb(z) - .142, z)) for z in (z1 + (z2 - z1) * i / 20 for i in range(1, 21))] + [V((0, yb(z2) - .142 + .13 * (1 - math.cos(a)), z2 + .17 * math.sin(a))) for a in (PI / 2 * i / 6 for i in range(1, 7))] + [V((0, -.20, z2 + .17))]; sawchain(path, .150, 'edge_fine')
    strap(TH / 2 + .019, [(-.10, 2.10), (.135, 5.10)], S + .055, SL, 'steel_dark'); plate([(S - .02, 1.0), (S - .02, 4.86), (S + .055, 4.76), (S + .055, 1.0)], 0, TH, 'steel_dark', bev=.004)
    for z in (2.42, 3.14, 3.86, 4.58): through(.24, z, TH / 2 + .038, .036, .030)
    C = [(-.44, .50), (-.54, .70), (-.54, 1.16), (-.42, 1.40), (.24, 1.50), (.46, 1.34), (.50, .72), (.36, .50)]; plate(C, 0, .38, 'housing', bev=.045, seg=2); plate([(-.40, .54), (-.49, .72), (-.49, 1.14), (-.39, 1.34), (.22, 1.44), (.41, 1.30), (.45, .74), (.33, .54)], 0, .44, 'steel_dark', bev=.02)
    for y, z in ((-.37, 1.22), (.12, 1.32), (.34, 1.18)): through(y, z, .220, .034, .028)
    core(.250, 'steel_saw')
    plate(rrect(.44, .92, .78, 1.18, .03), 0, .24, 'steel_dark', bev=.02)
    for k in range(6): s = .235 - .012 * abs(k - 2); plate(rrect(.555 + k * .064, .586 + k * .064, .98 - s, .98 + s, .012, 1), 0, s * 1.78, 'steel_zinc', bev=.006)
    plate(rrect(.925, 1.01, .82, 1.14, .03), 0, .29, 'steel_plate', bev=.018); lathe([(.062, 0), (.062, .05), (.040, .055), (.046, .085), (.036, .10), (.034, .20), (.018, .205), (.018, .25)], 'ceramic', at((0, 1.00, .98), (0, 1, .15)), 9, cap0=False)
    tube(bez((0, 1.23, 1.02), (.02, 1.46, 1.06), (.22, 1.10, .50), (.17, .38, .60), 12), .026, 'rubber', 6, ang=70); lathe([(.045, 0), (.045, .11), (.03, .125)], 'rubber', at((0, 1.16, 1.005), (0, 1, .15)), 8)
    for x in (.10, -.10):
        P = bez((x, .46, 1.22), (x, .62, 1.55), (x * 1.1, .52, 1.80), n=6) + bez((x * 1.1, .52, 1.80), (x * 1.15, .46, 2.05), (x * 1.3, .66, 2.50), n=6)[1:]; tube(P, .070, 'pipe', 9, ang=50); d = (P[-1] - P[-2]).normalized(); lathe([(.070, -.24), (.096, -.22)] + [(r, -.18 + k * .04 + o) for k in range(4) for o, r in ((0, .094), (.014, .106), (.028, .094))] + [(.096, .02), (.078, .10), (.062, .10), (.054, .0)], 'pipe', at(P[-1], d), 10, cap0=False)
    flatbar([(-.21, .42, 1.92), (-.21, .54, 1.95), (-.12, .60, 1.96), (.12, .60, 1.96), (.21, .54, 1.95), (.21, .42, 1.92)], .07, .016, 'steel_zinc', up=(1, 0, 0))
    tube(bez((0, -.46, .72), (0, -.88, .70), (0, -.82, .10), n=8)[:-1] + bez((0, -.82, .10), (0, -.78, -.66), (0, -.12, -.72), n=9), .056, 'pipe', 8, ang=60); tube([(0, -.815 + .004 * i, .26 - .058 * i) for i in range(9)], lambda i, a: .072 + (.008 if i % 2 else 0), 'rubber', 8, ang=60)


def d6():       # 검은 강철 몸통에 이빨 날 + 발톱 칼끝 + 엄니·뿔 가드
    E0, E1, S, ZE, ZS, TH = -.22, -.33, .29, 5.75, 5.10, .120; yb = lambda z: E0 + (E1 - E0) * (z - .92) / (ZE - .92)
    blade([(E0, .92), (E1, ZE), (S, ZS), (S, .92)], TH, [(0, .06)], ('blade_black', 'steel_dark'), holes=[(slot(-.05, .085, a, b, 1.05), -.3, .3) for a, b in ((2.55, 3.15), (3.38, 3.98), (4.21, 4.72))]); K.GROUP[0] = 'Bone'
    n = 9; tz = [1.36 + i * .515 for i in range(n)]
    for i, z in enumerate(tz):                                    # 이빨 날 (밝은 날 자리)
        k = 1.12 + .20 * math.sin(i * 2.1 + .6) + .05 * i / n * 4; M = Matrix.Translation((0, yb(z), z)) @ Matrix.Scale(k, 4); e = bz((.12, -.25), (-.30, -.17), (-.40, .30), n=9); s = bz((.12, .20), (-.13, .17), (-.40, .30), n=9); sblade(e, s, .115, .15, ('bone', 'bone'), lambda u: .5, None, 9, seed=i, M=M, tip=.20)
    K.GROUP[0] = 'Blade'
    for x in (1, -1): plate([(yb(1.0) - .035, 1.0), (yb(5.55) - .035, 5.50), (yb(5.55) + .10, 5.36), (yb(1.0) + .10, 1.0)], x * (TH / 2 + .022), .044, 'steel_dark', bev=.012)      # 이빨 물림쇠
    for i in range(n - 1): z = tz[i] + .26; through(yb(z) + .032, z, TH / 2 + .044, .032, .026)
    strap(TH / 2 + .019, [(-.06, 2.05), (.145, 4.72)], S + .055, 1.05, 'steel_dark'); plate([(S - .02, 1.0), (S - .02, 4.58), (S + .055, 4.50), (S + .055, 1.0)], 0, TH, 'steel_dark', bev=.004)
    for y, z in ((.12, 1.24), (.12, 1.72), (.245, 2.62), (.245, 3.38), (.245, 4.14)): through(y, z, TH / 2 + .038, .038, .030)
    K.GROUP[0] = 'Bone'; hook = resample(bez((0, .04, 4.72), (0, .52, 5.80), (0, .34, 7.05), (0, -.72, 7.46), 18), 16); o = tube(hook, lambda i, a: (.262 * (1 - i / 16) ** .62 + .004) * (1 + .05 * math.sin(a * 4 + i * .3)) * (.72 if i == 0 else 1.06 if i in (2, 4, 7) else 1), 'bone', 12, up=(0, 1, 0), ang=75)
    for v in o.data.vertices: v.co.x *= .56
    for z, tl in ((4.98, .10), (5.24, -.10), (5.48, .08)): coil(0, .02 + (z - 4.98) * .16, z, .172, .375 - (z - 5.0) * .06, tl=tl, n=16)
    for x in (1, -1):
        for s in (1, -1): J = resample(bez((x * .245, -s * .05, .47), (x * .31, s * .70, .36), (x * .28, s * .84, 1.24), (x * .13, s * .56, 2.02), 14), 12); tube(J, lambda i, a: (.118 * (1 - i / 12) ** .66 + .004) * (1 + .05 * math.sin(a * 3 + i * .5)) * (.8 if i == 0 else 1), 'bone', 10, flat=.92, ang=75, up=(1, 0, 0))
        for k in range(4): tube([V((x * .25 + .126 * math.cos(a), -.075 + k * .05 + .02 * math.sin(a), .475 + .133 * math.sin(a))) for a in (2 * PI * i / 12 for i in range(12))], .021, 'cord', 4, closed=True, ang=180)
    for s in (1, -1):
        fang(bez((0, s * .32, .76), (0, s * 1.16, .66), (0, s * 1.28, 1.22), (0, s * 1.06, 1.80), 14), .122, 'horn', 10, .04, 1.)
        for k in range(3): tube([V((.130 * math.cos(a), s * (.52 + k * .043), .748 + .130 * math.sin(a))) for a in (2 * PI * i / 11 for i in range(11))], .021, 'cord', 4, closed=True, ang=180)
    K.GROUP[0] = 'Hilt'; core(.150, 'steel_plate', 'steel_dark')
    for i in range(4): a = PI / 4 + i * PI / 2; c, s = math.cos(a), math.sin(a); fang(bez((c * .10, s * .10, -.72), (c * .32, s * .32, -.84), (c * .24, s * .24, -1.10), (c * .05, s * .05, -1.21), 10), .062, 'horn', 7, .04, 1.)
    for a, l, sd in ((.3, .85, 3), (-.7, 1.05, 5)): ribbon(bez((.17 * math.sin(a), .18 * math.cos(a), -.58), (.26 * math.sin(a), .34 * math.cos(a), -.74), (.12 * math.sin(a * 2), .36 * math.cos(a), -1.0), (.24 * math.sin(a + 1), .28 * math.cos(a), -.58 - l), n=11), .16, 'rag', up=(1, 0, 0), jag=.09, seed=sd)


K.GROUP[0] = 'Blade'; globals()['d%d' % T](); grip(); print('TRIS', T, K.tris()); exec(open(os.path.join(HERE, 'sword_out.py'), encoding='utf-8').read())
