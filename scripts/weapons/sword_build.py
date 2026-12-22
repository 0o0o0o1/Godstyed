# 튜토리얼 검 6등급 (Novice's Sword). 등급 N = 등급 N-1 의 부품 + 새 부품.
#   미리 보기: blender -b --factory-startup -P scripts/weapons/sword_build.py -- 1 preview <out.png> [px] [samples]
#   굽기·내보내기: ... -- 1 bake
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector as V, Matrix
from wkit import *
import wkit as K, wmat
A = sys.argv[sys.argv.index('--') + 1:]; T = int(A[0]); MODE = A[1]
TIER = ['', 'common', 'uncommon', 'rare', 'epic', 'legendary', 'deicide']; random.seed(7)
reset()
def grp(g): K.GROUP[0] = g


def flatbar(P, w, t, mat, up=(0, 1, 0)):                       # 구부린 납작 쇠 (폭 = X)
    P = [V(p) for p in P]; F = frames(P, up=up); bm = bmesh.new(); R = []; c = t * .3
    for p, u, b, tt in F: R.append([bm.verts.new(p + b * x + u * y) for x, y in ((-w / 2 + c, -t / 2), (w / 2 - c, -t / 2), (w / 2, -t / 2 + c), (w / 2, t / 2 - c), (w / 2 - c, t / 2), (-w / 2 + c, t / 2), (-w / 2, t / 2 - c), (-w / 2, -t / 2 + c))])
    for a, b in zip(R, R[1:]):
        for k in range(8): bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return finish(bm, mat, 30)


def through(y, z, x0, r=.045, h=.036, mat='bolt', tipmat='bolt'):     # 관통 볼트: +X 머리, -X 너트 + 나사 끝
    bolt((x0, y, z), (1, 0, 0), r, h, mat); lathe([(r, 0), (r, h * .72), (r * .84, h * .9)], tipmat, at((-x0, y, z), (-1, 0, 0), y * 9 + z * 7), 6, 25, cap0=False); lathe([(r * .52, h * .9), (r * .48, h * 1.5)], tipmat, at((-x0, y, z), (-1, 0, 0)), 6, cap0=False)


# ───────── 칼날 ─────────
grp('Blade'); TH = .078; big = T >= 5
if not big: E0, E1, S, ZE, ZS = -.265, -.315, .25, 5.97, 5.26
else: E0, E1, S, ZE, ZS = -.29, -.36, .27, 6.52, 5.72
out = [(E0, .92), (E1, ZE), (S, ZS), (S, .92)]
bm_ = {1: ('blade_rust', 'edge_rough'), 2: ('blade_worn', 'edge_clean'), 3: ('blade_steel', 'edge_clean'), 4: ('blade_steel', 'edge_clean'), 5: ('blade_dark', 'edge_clean'), 6: ('blade_black', 'edge_black')}[T]
ey = lambda z: E0 + (E1 - E0) * (z - .92) / (ZE - .92)
ch = {1: [(2.2, .055), (3.05, .035), (3.42, .075), (4.55, .045), (5.2, .03)], 2: [(3.42, .045), (4.55, .025)], 3: [(3.42, .035)], 4: [(3.42, .03)], 5: [(6.1, .03)], 6: [(6.0, .05)]}[T]
chips = [(ey(z) + .005, z, s, z * 3) for z, s in ch] + ([(S + .01, 2.05, .05, 1), (S + .015, 3.9, .07, 2), (S + .01, 4.62, .04, 1)] if T == 1 else [])
blade(out, TH, [(0, .20 if T < 5 else .22), (1, .15 if T < 5 else .20)], bm_, chips)
if T == 1:                                                    # 원래 철판에 남은 볼트 구멍 자리와 때운 용접
    for x in (1, -1): plate(rrect(-.02, .17, 2.55, 3.02, .03), x * (TH / 2 + .009), .02, 'steel_plate', bev=.006); bead([(x * (TH / 2 + .008), y, z) for y, z in ((-.02, 2.55), (.17, 2.55), (.17, 3.02), (-.02, 3.02), (-.02, 2.55))], .017, seed=3)

# ───────── 가드: 볼트 철판 두 장 + 철근 ─────────
grp('Hilt'); GP = [(-.45, .68), (-.45, .90), (-.33, 1.04), (.33, 1.04), (.45, .90), (.45, .68), (.27, .57), (-.27, .57)]; gx = .078
for x in (1, -1): plate(GP, x * gx, .05, 'steel_plate' if T < 5 else 'steel_dark', bev=.012)
plate([(-.36, .64), (-.36, .98), (.36, .98), (.36, .64)], 0, .10, 'steel_dark', bev=.004)
if T < 4:
    for y in (-.31, .31):
        for z in (.71, .91): through(y, z, gx + .025, .044, .036)
through(0, .81, gx + .025, .052, .042)
RL = .60 if T < 4 else .74
tube([(0, -RL + 2 * RL * i / 36, .81) for i in range(37)], lambda i, a: .040 + (.013 if i % 2 else 0), 'rebar', 7, ang=60)
for x in (1, -1): bead([(x * (TH / 2 + .012), -.27, 1.045), (x * (TH / 2 + .012), .25, 1.045)], .021, seed=4 + x)
for s in (1, -1): bead([(gx * .98 * math.cos(a), s * .452, .81 + .052 * math.sin(a)) for a in (PI * 2 * i / 7 for i in range(8))], .016, seed=9 + s)
if T < 5:
    for s in (1, -1): nut((0, s * (RL + .03), .81), (0, -s, 0), .062, .07, 'steel_dark', .6)
# 철사 버팀: 철근 끝 → 손잡이 목
for s in (1, -1):
    P = bez((.0, s * (RL - .10), .77), (.02 * s, s * .30, .60), (.0, s * .135, .47), n=6)
    for o in (0, .035): tube([p + V((o - .017, 0, 0)) for p in P], .012, 'wire', 4, ang=180)
    tube([(.055 * math.cos(a), s * (RL - .10) + .0105 * (a / 3), .81 + .055 * math.sin(a)) for a in (i * .9 for i in range(16))], .012, 'wire', 4, ang=180)
tube([(.150 * math.cos(a), .168 * math.sin(a), .425 + a * .0044) for a in (i * .62 for i in range(31))], .012, 'wire', 4, ang=180)

# ───────── 손잡이 ─────────
lathe([(.10, -.62), (.10, .62)], 'steel_dark', None, 12)
wrap(-.56, .56, .110, .130, 'cloth', .135, .024, 14, 4, 0)
if T == 1: ribbon(bez((.135, .02, -.42), (.20, .08, -.60), (.17, .16, -.80), (.20, .13, -1.02), n=9), .10, 'cloth', up=(1, 0, 0), jag=.05)
band(.52, .10, .132, .150, 'tape', t=.008, tilt=.02); band(-.50, .11, .132, .150, 'tape', t=.008, tilt=-.03); band(-.46, .09, .136, .154, 'tape', t=.007, tilt=.05)
if T >= 2:
    lm = 'leather' if T < 5 else 'leather_black'; wrap(-.37, .36, .128, .148, lm, .165, .026, 14, 4, 2, .004, -1)
    for q in (1, -1): tube([((.160 + .004 * math.sin(a * 2)) * math.cos(q * a), .180 * math.sin(q * a), -.31 + a * .0472) for a in (i * .56 for i in range(24))], .0135, 'cord', 4, ang=180)
    clamp(.445, .134, .154); clamp(-.425, .134, .154)
lathe([(.05, 0), (.16, 0), (.165, .024), (.16, .032)], 'steel_dark', at((0, 0, -.605), (0, 0, -1)), 16)
nut((0, 0, -.637), (0, 0, -1), .148 if T < 4 else .175, .14, 'steel_plate' if T < 5 else 'steel_dark', .42)
if T < 4: lathe([(.052, 0), (.052, .20), (.040, .215), (0, .215)], 'bolt', at((0, 0, -.72), (0, 0, -1)), 10)

# ───────── 2 언커먼: 칼등 보강 철판, 가드 혀판 ─────────
if T >= 2:
    grp('Blade'); sm = 'steel_plate' if T < 5 else 'steel_dark'; top = 4.62
    for x in (1, -1): plate([(.095, 1.0), (.095, top - .26), (.20, top), (.315, top), (.315, 1.0)], x * (TH / 2 + .019), .036, sm, bev=.009)
    plate([(.24, 1.0), (.24, top), (.315, top), (.315, 1.0)], 0, TH, 'steel_dark', bev=.004)
    for z in (1.22, 1.98, 2.62, 3.26, 3.86, 4.36): through(.205, z, TH / 2 + .037, .040, .032)
    for x in (1, -1): plate([(-.15, 1.0), (-.15, 1.36), (-.05, 1.62), (.05, 1.36), (.05, 1.0)], x * (TH / 2 + .017), .032, sm, bev=.009)
    through(-.05, 1.40, TH / 2 + .033, .034, .028)

# ───────── 3 레어: 톱날 칼등, 손 보호대, 감은 체인 ─────────
if T >= 3:
    grp('Blade'); z0, p, m = 2.36, .245, 9; O = [(.26, z0 - .12), (.36, z0 - .05)]
    for i in range(m): z = z0 + i * p; k = 1. if i % 3 != 1 else .86; O += [(.375, z), (.40, z + .03), (.40 + .165 * k, z + .155), (.40 + .17 * k, z + .185), (.45, z + .205), (.385, z + .225)]
    O += [(.36, z0 + m * p + .04), (.26, z0 + m * p + .10)]; plate(O, 0, .046, 'steel_saw', bev=.006)
    grp('Hilt'); kp = bez((0, -.42, .80), (0, -.74, .72), (0, -.66, -.02), (0, -.56, -.42), 12)[:-1] + bez((0, -.56, -.42), (0, -.50, -.66), (0, -.20, -.63), n=6); flatbar(kp, .17, .034, 'steel_plate' if T < 5 else 'steel_dark')
    for i in (5, 8, 11): a, b = kp[i - 1], kp[i + 1]; d = (b - a).normalized(); nn = V((0, d.z, -d.y)); nn = nn if nn.y < 0 else -nn; nut(kp[i] + nn * .016, nn, .058, .035, 'steel_dark', .5); lathe([(.040, 0), (.036, .05), (.006, .15), (0, .15)], 'steel_saw', at(kp[i] + nn * .03, nn), 10)
    grp('Chain')
    for tl, z in ((.20, 1.72), (-.20, 1.76)):
        L = loop(TH / 2 + .037 + .052, .372, z, 48, .06, tl); L = [V((q.x, q.y + .015, q.z)) for q in L]; rollerchain(L + [L[0]], .172, .095, .056, 'chain', lambda i, a, t, tl=tl: (0, -tl, 1))

# ───────── 4 에픽: 톱니바퀴 가드, 표지판 장갑, 철조망, 인식표 ─────────
if T >= 4:
    grp('Hilt'); R0, R1, nT = .49, .605, 16; G = []
    for i in range(nT):
        for da, r in ((-.29, R0), (-.13, R1), (.13, R1), (.29, R0)): a = 2 * PI * (i + da) / nT; G.append((r * math.cos(a), .81 + r * math.sin(a)))
    H = [circ(.335 * math.cos(a), .81 + .335 * math.sin(a), .092, 9) for a in (PI / 6 + i * PI / 3 for i in range(6))]
    for x in (1, -1): plate(G, x * .132, .048, 'steel_dark', H, bev=.009, seg=1); lathe([(.21, 0), (.21, .02), (.19, .032)], 'steel_plate', at((x * .155, 0, .81), (x, 0, 0)), 16, cap0=False); nut((x * .180, 0, .81), (x, 0, 0), .105, .055, 'bolt', .5)
    for i in range(6): a = i * PI / 3; through(.335 * math.cos(a), .81 + .335 * math.sin(a), .157, .036, .028)
    grp('Blade'); AP = [(-.185, 2.02), (-.205, 2.98), (-.10, 3.18), (.080, 3.18), (.080, 2.10), (.0, 2.02)]
    for x in (1, -1): plate(AP, x * (TH / 2 + .020), .038, 'sign' if T < 6 else 'steel_dark', bev=.009)
    for y, z in ((-.13, 2.14), (.02, 2.16), (-.14, 2.94), (.02, 3.07)): through(y, z, TH / 2 + .038, .030, .024)
    grp('Chain'); W = []
    for i in range(int(20 * 3.6)): a = 2 * PI * i / 20; q = loop(TH / 2 + .058, .175, 0, 20, .05)[i % 20]; W.append(V((q.x, q.y + .225, 3.36 + .30 * i / 20 * .9)))
    barbed(W, .0145, .28)
    grp('Hilt'); lathe([(.05, 0), (.13, 0), (.15, .02), (.15, .07), (.10, .11), (.055, .20), (.008, .345)], 'steel_dark', at((0, 0, -.775), (0, 0, -1)), 10)
    bc = bez((.0, .17, -.60), (.05, .30, -.72), (.02, .27, -.98), n=12)
    for q in bc: lathe([(0, -.018), (.016, 0), (0, .018)], 'steel_zinc', Matrix.Translation(q), 5, 180)
    for i, (dx, r) in enumerate(((0, .10), (.035, -.22))): M = Matrix.Translation((.02 + dx, .27, -.985)) @ Matrix.Rotation(r, 4, 'X'); plate(rrect(-.075, .075, -.30, .012, .06, 2), 0, .016, 'steel_zinc', [circ(0, -.02, .013, 5)], 0, M=M); plate(rrect(-.055, .055, -.255, -.055, .03, 1), 0, .021, 'steel_zinc', bev=0, M=M)

# ───────── 5 레전더리: 전기톱 날, 배기관, 점화 플러그 ─────────
if T >= 5:
    grp('Saw'); yb = lambda z: E0 + (E1 - E0) * (z - .92) / (ZE - .92); z1, z2 = 1.36, 5.62
    bar = [(-.16, z1), (yb(z1) - .10, z1)] + [(yb(z2) - .10 + .085 * (1 - math.cos(a)), z2 + .11 * math.sin(a)) for a in (PI / 2 * i / 6 for i in range(7))] + [(-.20, z2 + .11), (-.145, z2 - .02)]
    plate(bar, 0, .108, 'steel_plate' if T < 6 else 'steel_dark', [rrect(-.285, -.235, z, z + .34, .02, 2) for z in (3.55, 4.15, 4.75)], bev=.008)
    for z in (1.60, 2.55, 3.40, 5.40): through(-.245, z, .056, .034, .026)
    path = [V((0, yb(z1) - .115 + .10, z1 - .10)), V((0, yb(z1) - .118, z1 + .02))] + [V((0, yb(z) - .118, z)) for z in (z1 + (z2 - z1) * i / 20 for i in range(1, 21))] + [V((0, yb(z2) - .118 + .10 * (1 - math.cos(a)), z2 + .128 * math.sin(a))) for a in (PI / 2 * i / 6 for i in range(1, 7))] + [V((0, -.21, z2 + .128))]
    p = .136; Q = resample(path, round(length(path) / p))
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; t = (b - a).normalized(); nn = V((0, -t.z, t.y)); M = Matrix.Translation((a + b) / 2) @ Matrix(((1, 0, 0), t, nn)).transposed().to_4x4()    # 로컬 y = 진행, z = 바깥
        if i % 2 == 0:
            for q in (1, -1): plate(lobes(p, .038, .8, 2), q * .034, .018, 'sawchain', bev=0, M=M)
            if i % 4 == 0: plate([(-.064, .0), (-.058, .115), (-.030, .136), (.058, .112), (.064, .086), (.018, .060), (.012, .0)], .016, .052, 'edge_clean' if T < 6 else 'edge_black', bev=0, M=M)
            else: plate([(-.064, .0), (-.058, .115), (-.030, .136), (.058, .112), (.064, .086), (.018, .060), (.012, .0)], -.016, .052, 'edge_clean' if T < 6 else 'edge_black', bev=0, M=M)
        else: plate([(-.068, -.03), (-.062, .036), (.01, .040), (.050, .076), (.068, .030), (.062, -.03)], 0, .046, 'sawchain', bev=0, M=M)
        lathe([(.017, -.050), (.017, .050)], 'sawchain', Matrix.Translation(a) @ Matrix.Rotation(PI / 2, 4, 'Y'), 5)
    grp('Pipe')
    for x in (.082, -.082):
        P = bez((x * .9, .20, .98), (x, .46, 1.02), (x, .475, 1.30), n=5) + bez((x, .475, 1.95), (x, .475, 2.10), (x * 1.15, .56, 2.30), n=5)[1:]; tube(P, lambda i, a: .072, 'pipe', 10, ang=50); e = P[-1]; d = (P[-1] - P[-2]).normalized()
        lathe([(.072, -.10), (.086, -.09)] + [(r, -.05 + k * .034 + o) for k in range(5) for o, r in ((0, .084), (.012, .094), (.024, .084))] + [(.086, .17), (.066, .17), (.058, .03)], 'pipe', at(e, d), 10, cap0=False)
    for z in (1.36, 1.93): flatbar([(-.165, .475, z), (-.165, .52, z), (-.13, .555, z), (.13, .555, z), (.165, .52, z), (.165, .475, z), (.13, .30, z), (.06, .27, z)], .06, .014, 'steel_zinc', up=(1, 0, 0)); flatbar([(-.165, .475, z), (-.13, .30, z), (-.06, .27, z)], .06, .014, 'steel_zinc', up=(1, 0, 0)); bolt((0, .562, z), (0, 1, 0), .032, .026)
    grp('Hilt')
    if T == 5:
        for s in (1, -1): M = at((0, s * (RL - .02), .81), (0, s, 0)); nut((0, s * (RL - .02), .81), (0, s, 0), .078, .075, 'steel_zinc', .4); lathe([(.052, .07), (.056, .10), (.046, .12), (.050, .14), (.040, .16), (.034, .30), (.018, .31), (.018, .345), (.026, .35), (.026, .385)], 'ceramic', M, 9)

# ───────── 6 데이사이드: 괴물 발톱 갈고리, 턱뼈 가드, 송곳니, 찢긴 천 ─────────
if T >= 6:
    grp('Bone'); hook = resample(bez((0, .22, 4.62), (0, .74, 5.75), (0, .66, 6.95), (0, -.42, 7.18), 18), 16)     # 칼등에 묶은 괴물 발톱: 칼끝을 덮는 낫 모양
    o = tube(hook, lambda i, a: (.225 * (1 - i / 16) ** .60 + .004) * (1 + .05 * math.sin(a * 4 + i * .3)) * (.80 if i == 0 else 1.07 if i in (2, 5, 8) else 1), 'horn', 11, up=(0, 1, 0), ang=75)
    for v in o.data.vertices: v.co.x *= .50
    for z, tl in ((4.80, .16), (5.06, -.14), (5.32, .12)):
        for k in range(3): L = loop(.140, .345, 0, 18, .11); tube([V((q.x, q.y + .20 + (z - 4.80) * .10, z + k * .042 + tl * q.y)) for q in L], .021, 'cord', 4, closed=True, ang=180)
    for x in (1, -1):                                           # 톱니바퀴를 앞뒤에서 감싼 엄니 한 쌍
        for s in (1, -1):
            J = resample(bez((x * .225, -s * .05, .33), (x * .27, s * .62, .24), (x * .25, s * .70, 1.10), (x * .13, s * .43, 1.86), 14), 12); tube(J, lambda i, a: (.112 * (1 - i / 12) ** .66 + .004) * (1 + .05 * math.sin(a * 3 + i * .5)) * (.8 if i == 0 else 1), 'bone', 10, flat=.92, ang=75, up=(1, 0, 0))
        for k in range(4): tube([V((x * .225 + .118 * math.cos(a), -.075 + k * .05 + .02 * math.sin(a), .335 + .125 * math.sin(a))) for a in (2 * PI * i / 12 for i in range(12))], .021, 'cord', 4, closed=True, ang=180)
    for s in (1, -1):                                           # 가드 양 끝 뿔
        fang(bez((0, s * .56, .81), (0, s * 1.06, .70), (0, s * 1.16, 1.22), (0, s * .92, 1.74), 14), .100, 'horn', 9, .04, 1.)
        for k in range(4): tube([V((.112 * math.cos(a), s * (.625 + k * .042), .795 + .112 * math.sin(a))) for a in (2 * PI * i / 11 for i in range(11))], .021, 'cord', 4, closed=True, ang=180)
    for z, y, L in ((2.72, .44, .46), (3.45, .44, .54), (4.18, .44, .46)): fang(bez((0, y - .12, z), (0, y + L * .62, z + .02), (0, y + L * .78, z + L * .72), n=10), .090, 'bone', 8, .05, .8)
    grp('Hilt')
    for i, (a, l, sd) in enumerate(((.3, .95, 3), (-.5, 1.15, 5), (1.2, .75, 8))): ribbon(bez((.15 * math.sin(a), .16 * math.cos(a), -.56), (.24 * math.sin(a), .30 * math.cos(a), -.72), (.10 * math.sin(a * 2), .30 * math.cos(a), -1.0), (.22 * math.sin(a + 1), .20 * math.cos(a), -.56 - l), n=11), .17, 'rag', up=(1, 0, 0), jag=.09, seed=sd)
    wrap(-.60, -.50, .150, .170, 'rag', .05, .03, 14, 4, 5, .01)

print('TRIS', T, K.tris(), {g: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o, m, gg in K.OBJ if gg == g) for g in dict.fromkeys(x[2] for x in K.OBJ)})
exec(open(os.path.join(HERE, 'sword_out.py'), encoding='utf-8').read())
