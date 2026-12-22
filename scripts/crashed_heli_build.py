# 군 대피소 대표 장면: 추락한 군용 수송 헬기 (2026-12-22, docs/zones/Town2_외관기획.md 1번)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/crashed_heli_build.py -- build|bake|prev|export ...
#   build → exports/heli/heli.blend, bake → exports/textures/heli/Heli{A,B}_*.png, prev → exports/heli/prev_*.png, export → exports/CrashedHeli.fbx + heli/heli_info.json (메시 가운데 + 충돌 상자)
# 좌표: 앞 +X, 왼쪽 +Y, 위 +Z, 1 = 1 스터드. Studio 로컬 = (-x, z, y). 원점 = 동체 밑 땅.
# 구조: 멀쩡한 자세(rest)에서 만들고 → UV·굽기 → 찌그러뜨림(crush) → 부서진 자세(POSE)로 옮김.
#   A = 동체 겉판 (텍스처 HeliA), B = 엔진·날개·꼬리·문 (텍스처 HeliB), 나머지 부품은 Studio 재질.
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise as MN
sys.dont_write_bytecode = True
ROOT = r"D:\god"; OUT = ROOT + r"\exports\heli"; TEX = ROOT + r"\exports\textures\heli"; BLEND = OUT + r"\heli.blend"
os.makedirs(OUT, exist_ok=True); os.makedirs(TEX, exist_ok=True)
_s = open(ROOT + r"\scripts\wreck_kit_build.py", encoding="utf-8").read()
exec(_s.split("# ---------------- 몸통 ----------------")[0], globals())
COLS.update(Inner=(.09, .09, .065), Floor=(.08, .08, .07), Seat=(.13, .115, .06), Dark=(.012, .012, .011), Trim=(.03, .03, .03), Glass=(.05, .06, .065), GlassCrack=(.3, .32, .3), Metal=(.12, .10, .08), Tire=(.02, .02, .02), A=(.11, .115, .065), B=(.11, .115, .065))
rad = math.radians
V = Vector

# ---------------- 동체 곡선 ----------------
ZT = pchip([(-37, 9.7), (-27, 9.9), (-16.5, 10.2), (-13.5, 10.5), (-10.5, 11.1), (-6, 11.5), (7.5, 11.5), (11, 11.4), (12.4, 11.1), (14, 9.9), (17.2, 6.7), (18.8, 6.35), (20.2, 5.9), (21.3, 5.3), (22, 4.6)])
ZB = pchip([(-37, 7.9), (-27, 6.9), (-16.5, 5.9), (-15, 5.5), (-12, 4.0), (-9, 2.2), (-6, 1.5), (11, 1.5), (17.2, 1.6), (18.8, 1.75), (20.2, 2.1), (21.3, 2.6), (22, 3.4)])
W = pchip([(-37, .9), (-27, 1.5), (-16.5, 2.1), (-13.5, 2.7), (-10.5, 3.9), (-7.5, 4.9), (-4.5, 5.3), (11, 5.3), (14, 5.0), (17.2, 4.5), (18.8, 3.9), (20.2, 3.0), (21.3, 2.0), (22, 1.0)])
RF = [(0, 0), (.5, 0), (.8, .035), (.96, .12), (1, .22), (1, .40), (.995, .5), (.955, .84), (.84, .95), (.5, .995), (0, 1)]
XS = [22, 21.3, 20.2, 18.8, 17.2, 15.6, 14, 12.4, 11, 9.6, 8.6, 7.5, 6, 4.5, 3, 1.5, 0, -1.5, -3, -4.5, -6, -7.5, -9, -10.5, -12, -13.5, -15, -16.5]
XT = [-16.5, -18, -20, -22, -24, -26, -28, -30, -32, -34, -35.6, -37]


def pt(x, k, s, inset=0.0, floor=True):
    w, zb, h = W(x), ZB(x), ZT(x) - ZB(x); fy, fz = RF[k]
    y, z = fy * w, zb + fz * h
    if inset:
        zf = zb + .22 * h
        if floor and k <= 4:
            z = zf + .02; y = [0, .5 * w, .75 * w, .9 * w, w - inset][k]
        else:
            y = max(0, y - inset * (1 if fy > .9 else .6 if fy > 0 else 0)); z -= inset * max(0, (fz - .6) / .4)
    return V((x, s * y, z))


def cells(x0, x1, k0, k1, sides):
    return {(i, k, s) for i in range(len(XS) - 1) if XS[i] <= x0 + 1e-6 and XS[i + 1] >= x1 - 1e-6 for k in range(k0, k1) for s in sides}


DOOR = cells(7.5, -1.5, 4, 7, (1,))
WIN_R = cells(6, 3, 6, 7, (-1,)) | cells(1.5, -1.5, 6, 7, (-1,))
WIN_C = cells(14, 9.6, 6, 7, (1, -1))
SHIELD = cells(17.2, 12.4, 8, 10, (1, -1))
OPEN = DOOR | WIN_R | WIN_C | SHIELD


def ringpoly(f):
    return [f(k, 1) for k in range(11)] + [f(k, -1) for k in range(9, 0, -1)]


def hull(K):
    n = len(XS); rng = random.Random(4)
    tear = {(k, s): rng.uniform(-1.3, .9) for k in range(11) for s in (1, -1)}
    for k in (0, 10):
        tear[(k, -1)] = tear[(k, 1)]

    def O(i, k, s):
        p = pt(XS[i], k, s)
        if i == n - 1:
            p.x += tear[(k, s)]
        return p
    I = lambda i, k, s: pt(XS[i], k, s, .32)
    lo, hi = 4, 20                                                         # 안쪽 껍데기: 조종석 앞 (x 17.2) ~ 뒤 칸막이 (x -6)
    for i in range(n - 1):
        cen = V(((XS[i] + XS[i + 1]) / 2, 0, (ZT(XS[i]) + ZB(XS[i])) / 2))
        for k in range(10):
            for s in (1, -1):
                c = (i, k, s)
                q = [O(i, k, s), O(i + 1, k, s), O(i + 1, k + 1, s), O(i, k + 1, s)]; f = sum(q, V()) / 4
                if c not in OPEN:
                    K.poly("A", q, f - cen)
                if not lo <= i < hi:
                    continue
                r = [I(i, k, s), I(i + 1, k, s), I(i + 1, k + 1, s), I(i, k + 1, s)]; g = sum(r, V()) / 4
                if c not in OPEN:
                    K.poly("Floor" if k < 4 else "Inner", r, cen + V((0, 0, .5 if k >= 4 else 9)) - g)
                    continue
                for (d, a, b) in (((i - 1, k, s), (i, k), (i, k + 1)), ((i + 1, k, s), (i + 1, k), (i + 1, k + 1)), ((i, k - 1, s), (i, k), (i + 1, k)), ((i, k + 1, s), (i, k + 1), (i + 1, k + 1))):
                    if d not in OPEN and d[1] <= 9:                         # 구멍 테두리 (겉판 ↔ 속판)
                        e = [O(*a, s), O(*b, s), I(*b, s), I(*a, s)]; K.poly("Trim", e, f - sum(e, V()) / 4)
    K.poly("A", ringpoly(lambda k, s: O(0, k, s)), (1, 0, 0))
    for i, key, d in ((hi, "Inner", 1), (lo, "Dark", -1)):
        K.poly(key, [I(i, k, 1) for k in range(4, 11)] + [I(i, k, -1) for k in range(9, 3, -1)], (d, 0, 0))
    torn(K, lambda k, s: O(n - 1, k, s), -14.6, 1)
    for k, s, ln in ((2, 1, 2.6), (6, 1, 1.9), (8, -1, 3.1), (5, -1, 2.2), (9, 1, 1.5)):   # 부러진 자리의 세로 살대
        a = pt(-14.5, k, s, .22, False); b = pt(-16.5, k, s, .22, False); d = (b - a).normalized()
        K.tube("Metal", [a, b, b + d * ln * .6 + V((0, s * .15, -.1)), b + d * ln + V((0, s * .8, -.5 * ln))], .09, seg=5)


def torn(K, edge, xin, sgn):                                               # 찢긴 단면 안쪽 (어두운 속)
    zc = (ZT(-16.5) + ZB(-16.5)) / 2
    J = lambda k, s: pt(xin, k, s, .55, False)
    f = lambda v: V((v.x, v.y * .93, zc + (v.z - zc) * .93))
    for k in range(10):
        for s in (1, -1):
            a, b = edge(k, s), edge(k + 1, s); q = [f(a), f(b), J(k + 1, s), J(k, s)]; c = sum(q, V()) / 4
            K.poly("Dark", q, V((c.x, 0, zc)) - c); K.poly("Metal", [a, b, f(b), f(a)], (-sgn, 0, 0))
    K.poly("Dark", ringpoly(J), (-sgn, 0, 0))


def lathe_x(K, key, prof, y, z, seg=14, cap=(True, True), tilt=0.0, inside=False):   # prof = [(x, r)]
    ring = [[V((x, y + tilt * (prof[0][0] - x) + math.cos(2 * math.pi * j / seg) * r, z + math.sin(2 * math.pi * j / seg) * r)) for j in range(seg)] for x, r in prof]
    fl = -1 if inside else 1; fw = 1 if prof[0][0] > prof[-1][0] else -1
    for a in range(len(ring) - 1):
        dr = prof[a + 1][1] - prof[a][1]; dx = prof[a + 1][0] - prof[a][0]
        for j in range(seg):
            q = [ring[a][j], ring[a][(j + 1) % seg], ring[a + 1][(j + 1) % seg], ring[a + 1][j]]; c = sum(q, V()) / 4
            rd = V((0, c.y - y - tilt * (prof[0][0] - c.x), c.z - z)).normalized()
            K.poly(key, q, (rd * abs(dx) + V((fw, 0, 0)) * dr) * fl)
    if cap[0]: K.poly(key, ring[0], (fw * fl, 0, 0))
    if cap[1]: K.poly(key, ring[-1], (-fw * fl, 0, 0))


def skin(K, key, R_, cap=(True, True)):                                    # 단면 고리들을 이음
    m = len(R_[0])
    for a in range(len(R_) - 1):
        cen = (sum(R_[a], V()) + sum(R_[a + 1], V())) / (2 * m)
        for j in range(m):
            q = [R_[a][j], R_[a][(j + 1) % m], R_[a + 1][(j + 1) % m], R_[a + 1][j]]; K.poly(key, q, sum(q, V()) / 4 - cen)
    if cap[0]: K.poly(key, R_[0], sum(R_[0], V()) - sum(R_[1], V()))
    if cap[1]: K.poly(key, R_[-1], sum(R_[-1], V()) - sum(R_[-2], V()))


def loft_box(K, key, secs):                                                # secs = [(x, 반폭, z0, z1, 모따기)]
    skin(K, key, [[V((x, y, z)) for y, z in ((-w, z0), (-w, z1 - c), (-w + c * .45, z1 - c * .3), (-w + c * 1.3, z1), (w - c * 1.3, z1), (w - c * .45, z1 - c * .3), (w, z1 - c), (w, z0))] for x, w, z0, z1, c in secs])


SEC6 = [(0, 0), (.22, .5), (.6, .38), (1, .03), (1, -.03), (.6, -.38), (.22, -.5)]     # 날개 단면 (시위 비율, 두께 비율)


def foil(K, key, secs, jag=None):                                          # secs = [(앞전, 뒷전, 두께방향, 두께)]
    R_ = [[le + (te - le) * u + n.normalized() * (v * t) for u, v in SEC6] for le, te, n, t in secs]
    if jag:
        ax = (secs[-1][0] - secs[-2][0]).normalized(); R_[-1] = [p + ax * jag.uniform(-1.0, .7) for p in R_[-1]]
    skin(K, key, R_)


def blade(K, key, path, chord=1.9, t=.3, r0=1.0, jag=None):                # path = 점들 (뿌리 → 끝)
    P = [V(p) for p in path]; secs = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); side = d.cross(V((0, 0, 1))).normalized(); c = chord * (r0 if i == 0 else 1)
        secs.append((p + side * c * .3, p - side * c * .7, side.cross(d), t))
    foil(K, key, secs, jag)


T_, R3 = Matrix.Translation, lambda deg, ax: Matrix.Rotation(rad(deg), 4, ax)
HUB = V((1.5, 0, 15.4))
P_MAIN = T_((2, 0, -.25)) @ R3(9, 'X') @ R3(4.5, 'Y') @ T_((-2, 0, -1.5))
P_TAIL = T_((-24.5, 6.0, -.35)) @ R3(-27, 'Z') @ R3(-15, 'X') @ R3(-3.5, 'Y') @ T_((22, 0, -5.9))


def engine(K):
    loft_box(K, "B", [(10.2, 1.9, 10.9, 11.6, .25), (8.6, 2.5, 10.9, 12.9, .6), (6, 2.7, 10.9, 13.7, .8), (3, 2.7, 10.9, 13.85, .8), (0, 2.7, 10.9, 13.9, .8), (-2.5, 2.6, 10.9, 13.7, .8), (-5, 2.4, 10.9, 13.3, .8), (-9, 1.7, 10.6, 12.2, .6), (-12.5, .9, 10.2, 11.1, .3)])
    for s in (1, -1):
        lathe_x(K, "B", [(5.6, 1.05), (5.2, 1.35), (4, 1.5), (0.5, 1.5), (-3, 1.5), (-6, 1.25), (-7.6, 1.0)], s * 3.35, 12.35, cap=(False, False))
        lathe_x(K, "Dark", [(5.6, 1.04), (4.6, .85), (4.55, .3)], s * 3.35, 12.35, cap=(False, True), inside=True)
        lathe_x(K, "Metal", [(-7.1, .92), (-8.8, 1.0), (-10.3, 1.12)], s * 3.35, 12.35, cap=(False, False), tilt=s * .22)
        lathe_x(K, "Dark", [(-10.28, 1.1), (-9.2, .92), (-8.2, .5)], s * (3.35 + .22 * 3.18), 12.35, cap=(False, True), tilt=s * .22, inside=True)
    K.tube("B", [(1.5, 0, 13.6), (1.5, 0, 14.4)], 1.15, seg=12); K.tube("Metal", [(1.5, 0, 14.3), (1.5, 0, 16.1)], .42, seg=10)
    K.tube("B", [(1.5, 0, 15.0), (1.5, 0, 15.75)], 1.35, seg=12)
    K.box("B", 11.2, 12.6, -.12, .12, 11.0, 12.3); K.tube("Trim", [(-7, 1.2, 12.4), (-7.4, 1.2, 14.6)], .07, seg=5)
    # 큰 날개 (세계 좌표로 그려서 되돌림): 왼앞 = 땅까지 휘어 닿음, 오른뒤 = 꺾인 채 붙음, 나머지 둘 = 부러진 밑동
    inv = P_MAIN.inverted(); hw = P_MAIN @ HUB

    def way(az, fn, L_, n):
        d = V((math.cos(rad(az)), math.sin(rad(az)), 0)); out = []
        for i in range(n + 1):
            r = 1.2 + (L_ - 1.2) * i / n; w = hw + d * r; w.z = hw.z + fn(r); out.append(inv @ w)
        return out
    blade(K, "Bl", way(36, lambda r: -(hw.z - .1) * max(0, (r - 5) / 20.5) ** 1.55, 25.5, 11), r0=.6)
    blade(K, "Bl", way(207, lambda r: -.035 * r - (max(0, r - 15) * .42), 22, 9), r0=.6)
    blade(K, "Bl", way(332, lambda r: -.05 * r - .012 * r * r, 10.5, 5), r0=.6, jag=random.Random(3))
    blade(K, "Bl", way(118, lambda r: .06 * r, 6.0, 3), r0=.6, jag=random.Random(8))


def boom(K):
    n = len(XT); rng = random.Random(9); tear = {(k, s): rng.uniform(-1.2, 1.2) for k in range(11) for s in (1, -1)}
    for k in (0, 10): tear[(k, -1)] = tear[(k, 1)]

    def O(i, k, s):
        p = pt(XT[i], k, s)
        if i == 0: p.x += tear[(k, s)]
        return p
    for i in range(n - 1):
        cen = V(((XT[i] + XT[i + 1]) / 2, 0, (ZT(XT[i]) + ZB(XT[i])) / 2))
        for k in range(10):
            for s in (1, -1):
                q = [O(i, k, s), O(i + 1, k, s), O(i + 1, k + 1, s), O(i, k + 1, s)]; K.poly("B", q, sum(q, V()) / 4 - cen)
    K.poly("B", ringpoly(lambda k, s: O(n - 1, k, s)), (-1, 0, 0)); torn(K, lambda k, s: O(0, k, s), -18.7, -1)
    Y, Z = V((0, 1, 0)), V((0, 0, 1))
    fin = lambda f: (V((-31.5, 0, 9.3)).lerp(V((-38.2, 0, 18.4)), f), V((-37.6, 0, 8.6)).lerp(V((-41.4, 0, 18.4)), f))
    foil(K, "B", [(*fin(f), Y, .95 - .45 * f) for f in (0, .25, .5, .75, 1)])
    foil(K, "B", [(V((-34.6 - .12 * y, y, 8.7 + .02 * y)), V((-37.4 + .02 * y, y, 8.7 + .02 * y)), Z, .55 - .03 * y) for y in (.5, 2.5, 4.5, 6.6)])
    foil(K, "B", [(V((-34.6 - .12 * y, -y, 8.7 - .042 * y * y)), V((-37.4 + .02 * y, -y, 8.7 - .042 * y * y)), Z, .55 - .03 * y) for y in (.5, 2.0, 3.6)], jag=random.Random(5))
    # 꼬리 날개 (오른쪽)
    c = V((-39.0, 0, 16.4)); K.tube("Metal", [c + V((0, .1, 0)), c + V((0, -1.5, 0))], .32, seg=8); K.tube("B", [c + V((0, -.95, 0)), c + V((0, -1.4, 0))], .62, seg=10)
    for a, L_, bend in ((20, 4.6, 0), (110, 4.6, .9), (200, 2.1, 0), (290, 4.4, -1.6)):
        d = V((math.cos(rad(a)), 0, math.sin(rad(a)))); sd = V((-d.z, 0, d.x)); secs = []
        for f in (.12, .5, .8, 1):
            p = c + V((0, -1.18, 0)) + d * L_ * f + V((0, bend * max(0, f - .4) ** 1.5 * 2.2, 0)); secs.append((p + sd * .3, p - sd * .55, Y, .16))
        foil(K, "Bl", secs, jag=random.Random(a) if L_ < 3 else None)
    K.tube("Metal", [(-33.5, 0, 7.8), (-34.4, 0, 6.6)], .16, seg=6); wheel(K, (-34.6, 0, 6.6), .75, .5, Matrix.Identity(4))
    K.tube("Trim", [(-20, 0, ZT(-20) - .05), (-20.4, 0, ZT(-20) + 1.5)], .06, seg=5); K.box("B", -30, -28.8, -.08, .08, ZT(-29) - .1, ZT(-29) + .9)
    for k, s, ln in ((3, 1, 2.0), (7, -1, 2.5), (9, 1, 1.6)):
        a = pt(-18.5, k, s, .2, False); b = pt(-16.8, k, s, .2, False); K.tube("Metal", [a, b, b + V((ln * .6, .2 * s, 0)), b + V((ln, .9 * s, -.7))], .08, seg=5)


def wheel(K, c, r, w, M):
    M = T_(c) @ M; prof = [(.0, w * .5), (.42, w * .5), (.5, w * .42), (.82, w * .5), (1, w * .32), (1, -w * .32), (.82, -w * .5), (.5, -w * .42), (.42, -w * .5), (0, -w * .5)]; seg = 16
    M3 = M.to_3x3(); up = M3 @ V((0, 1, 0))
    f = lambda q, t: M @ V((math.cos(2 * math.pi * t / seg) * prof[q][0] * r, prof[q][1], math.sin(2 * math.pi * t / seg) * prof[q][0] * r))
    for a in range(len(prof) - 1):
        key = "Metal" if a in (0, 1, len(prof) - 2, len(prof) - 3) else "Tire"; dr, dy = (prof[a + 1][0] - prof[a][0]) * r, prof[a + 1][1] - prof[a][1]
        for j in range(seg):
            pts = [f(a, j), f(a, j + 1), f(a + 1, j + 1), f(a + 1, j)]
            if prof[a][0] == 0: pts = pts[1:]
            if prof[a + 1][0] == 0: pts = pts[:3]
            th = 2 * math.pi * (j + .5) / seg; K.poly(key, pts, (M3 @ V((math.cos(th), 0, math.sin(th)))) * -dy + up * dr)


def fittings(K):
    def pane(cs, key, off=.12):                                            # 유리 (양면)
        for (i, k, s) in sorted(cs):
            for o, d in ((off, 1), (off + .05, -1)): K.poly(key, [pt(XS[a], b, s, o, False) for a, b in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))], (.2 * d, s * d, .3 * d))
    pane({c for c in SHIELD if c[2] < 0}, "GlassCrack"); pane({c for c in WIN_C if c[2] < 0 and XS[c[0]] < 13}, "GlassCrack"); pane({c for c in WIN_R if XS[c[0]] < 2}, "Glass")
    rng = random.Random(6)

    def shards(i0, i1, k0, k1, s, n):                                      # 테두리에 남은 뾰족한 조각
        q = lambda u, v: pt(XS[i0] + (XS[i1] - XS[i0]) * u, k0, s, .1, False).lerp(pt(XS[i0] + (XS[i1] - XS[i0]) * u, k1, s, .1, False), v)
        for _ in range(n):
            e, t, L_, w = rng.randrange(4), rng.uniform(.12, .88), rng.uniform(.5, 1.5), rng.uniform(.06, .12)
            tri = {0: (q(t - w, 0), q(t + w, 0), q(t, .1 + .16 * L_)), 1: (q(t - w, 1), q(t + w, 1), q(t, .9 - .16 * L_)), 2: (q(0, t - w), q(0, t + w), q(.06 + .1 * L_, t)), 3: (q(1, t - w), q(1, t + w), q(.94 - .1 * L_, t))}[e]
            K.poly("GlassCrack", tri, (0, s, .3)); K.poly("GlassCrack", [p - V((0, s * .03, .03)) for p in tri], (0, -s, -.3))
    shards(6, 9, 6, 7, 1, 9); shards(12, 14, 6, 7, -1, 7)
    K.tube("Trim", [pt(x, 10, 1) + V((0, 0, .05)) for x in (17.3, 15.6, 14, 12.3)], .17, seg=6)
    for s in (1, -1):                                                      # 앞유리 옆 기둥, 와이퍼
        K.tube("Trim", [pt(x, 8, s) + V((0, 0, .03)) for x in (17.3, 15.6, 14, 12.4)], .13, seg=6)
        K.tube("Trim", [pt(17.35, 9, s) + V((0, 0, .1)), pt(15.2, 9, s) + V((0, s * .5, .12))], .05, seg=5)
    zf = lambda x: ZB(x) + .22 * (ZT(x) - ZB(x)) + .02
    for y in (2.35, -2.35):                                                # 조종석 의자
        z = zf(12.5); K.box("Trim", 11.9, 13.3, y - .55, y + .55, z, z + .9); K.box("Seat", -.95, 1.15, -.95, .95, .005, .42, T_((12.6, y, z + .9)))
        M = T_((11.75, y, z + 1.1)) @ R3(-9, 'Y'); K.box("Seat", -.22, .22, -.95, .95, 0, 2.6, M); K.box("Seat", -.2, .2, -.5, .5, 2.62, 3.4, M)
    z = zf(16); K.box("Dark", 15.3, 16.3, -3.6, 3.6, z, z + 1.7); K.box("Dark", 13.6, 15.29, -.55, .55, z, z + 1.0)
    # 객실: 뒤 칸막이 긴 의자, 옆 의자 하나는 무너짐
    z = zf(-4); K.box("Seat", -5.4, -3.8, -4.3, 4.3, z + 1.35, z + 1.6); K.box("Seat", -5.62, -5.42, -4.3, 4.3, z + 1.8, z + 4.6)
    for y in (-4.2, -1.4, 1.4, 4.2): K.tube("Metal", [(-3.95, y, z), (-3.95, y, z + 1.35)], .07, seg=5); K.tube("Metal", [(-5.33, y, z + 1.61), (-5.33, y, z + 4.9)], .06, seg=5)
    M = T_((8.6, -2.6, zf(8))) @ R3(-31, 'X') @ R3(8, 'Z'); K.box("Seat", -.8, .8, -2.0, 2.0, .3, .52, M)
    for x in (-.7, .7): K.tube("Metal", [M @ V((x, -1.9, .22)), M @ V((x, 1.9, .22))], .06, seg=5)
    for x in (8.05, 2.9, -2.2): K.tube("Metal", [pt(x, k, s, .42, False) for s, k in ((-1, 6), (-1, 7), (-1, 8), (-1, 9), (1, 9), (1, 8), (1, 7))], .1, seg=5)   # 천장 갈비
    K.tube("Trim", [pt(x, 7, 1) + V((0, .14, .28)) for x in (8.2, 3, -3, -7.4)], .1, seg=5)                                                                  # 문 레일
    K.tube("Metal", [(6.2, 4.7, 3.0), (7.4, 7.3, 2.6)], .28, seg=8); K.tube("Metal", [(9.4, 4.8, 3.6), (7.6, 7.2, 2.75)], .17, seg=6)                         # 왼쪽 바퀴 (벌어짐)
    wheel(K, (7.5, 8.0, 2.75), 1.35, .95, R3(17, 'X') @ R3(12, 'Z'))
    for y, x1, z1 in ((1.0, -18.5, 3.5), (-.6, -17.9, 4.4), (.2, -18.9, 5.6)): K.tube("Trim", [(-15.5, y, 8.6), (-16.9, y * 1.1, 7.9), (-17.8, y * 1.4, 6.2), (x1, y * 1.6, z1)], .06, seg=4)   # 전선


def loose_door(K):                                                         # 떨어진 옆문 (rest = 닫힌 자리)
    zs = [pt(3, k, 1).z for k in (4, 5, 6, 7)]; ys = [5.75, 5.75, 5.72, 5.53]; xs = [7.35, 6, 3.6, 2.4, 0, -1.35]; hole = {(1, 2), (3, 2)}
    fr = lambda a, d: V((xs[a[0]], ys[a[1]] - d, zs[a[1]]))

    def rim(a, b, toward, sg):
        q = [fr(a, 0), fr(b, 0), fr(b, .22), fr(a, .22)]; c = sum(q, V()) / 4; K.poly("B", q, (V((toward[0], c.y, toward[1])) - c) * sg)
    for i in range(5):
        for j in range(3):
            if (i, j) in hole:
                for a, b in (((i, j), (i + 1, j)), ((i, j + 1), (i + 1, j + 1)), ((i, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1))): rim(a, b, ((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2), 1)
            else:
                for d, w in ((0, 1), (.22, -1)): K.poly("B", [fr((i, j), d), fr((i + 1, j), d), fr((i + 1, j + 1), d), fr((i, j + 1), d)], (0, w, 0))
    loop = [(i, 0) for i in range(6)] + [(5, 1), (5, 2)] + [(i, 3) for i in range(5, -1, -1)] + [(0, 2), (0, 1)]
    for a, b in zip(loop, loop[1:] + loop[:1]): rim(a, b, (3, (zs[0] + zs[3]) / 2), -1)


# ---------------- 찌그러뜨림 (rest → rest) ----------------
def bump(p, c, r): return math.exp(-((p - V(c)).length / r) ** 2)


def crush_main(p):
    p = p.copy(); q = p.copy(); t = max(0, (p.x - 14.5) / 7.5); nz = MN.noise_vector(q * .33 + V((3, 1, 7)))
    p.x -= 2.6 * t * t * (1 + .5 * nz.x); p.z += t * (.9 * nz.z + .5 * t); p.y += t * (1.3 * nz.y - .5)
    low = max(0, min(1, (3.4 - q.z) / 1.9)) * (1 if q.x > -9 else 0); p.z += low * (.35 + .35 * nz.x)
    d = bump(q, (-7.5, -4.6, 7.5), 3.6); p.y += 1.35 * d; p.x += .4 * d
    d = bump(q, (9.8, 5.3, 4.2), 2.6); p.y -= .7 * d
    d = bump(q, (-3.5, 0, 13.6), 4.0); p.z -= .7 * d * (1 if q.z > 11.2 else .15); p.y += .4 * d * nz.y
    for c_, r_, a_ in (((3.5, -5.3, 5.0), 2.4, (0, .75, 0)), ((13.2, -4.8, 5.6), 2.2, (-.3, .7, 0)), ((-3.6, 5.3, 6.2), 1.9, (0, -.6, 0)), ((-9.5, 4.0, 6.0), 2.6, (.2, -.8, .2)), ((17.6, 2.6, 5.2), 2.2, (-.9, -.7, -.5)), ((18.6, -2.2, 6.0), 1.8, (-.4, 0, -.9)), ((5.5, 1.0, 13.8), 2.2, (0, 0, -.5))):
        p += V(a_) * bump(q, c_, r_)
    return p + MN.noise_vector(q * .8) * .07 + MN.noise_vector(q * .42 + V((9, 2, 5))) * .16


def crush_tail(p):
    p = p.copy(); q = p.copy(); f = MN.noise_vector(q * .7)
    d = bump(q, (-25, -1.6, 8.6), 2.8); p.y += .95 * d; d = bump(q, (-29.5, 1.4, 9.4), 2.0); p.y -= .5 * d
    t = max(0, (q.z - 13.2) / 5.2); p.y += 1.7 * t * t + .5 * t * f.y; p.z -= .5 * t * t
    p.y *= 1 - .22 * max(0, min(1, (q.x + 18.6) / 2.4)); return p + f * .07


GROUPS = {"Main": (hull, engine, fittings), "Tail": (boom,), "Door": (loose_door,)}


def finish_mesh(ob, deg):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.to_mesh(ob.data); bm.free()
    ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=rad(deg))


def rest_objects():
    col = bpy.data.collections.new("REST"); bpy.context.scene.collection.children.link(col)
    for g, fns in GROUPS.items():
        K = Kit(g)
        for f in fns: f(K)
        K.finish(col)
    rng = random.Random(12)
    K = Kit("BladeL"); blade(K, "Bl", [(-60 + 1.7 * i, 20, 5 + .018 * i * i) for i in range(10)], jag=rng); K.finish(col)
    K = Kit("BladeS"); blade(K, "Bl", [(-60 + 1.8 * i, 30, 5 + (.10 * max(0, i - 3) ** 2)) for i in range(7)], jag=rng); K.finish(col)
    K = Kit("Wheel"); wheel(K, (0, 40, 5), 1.35, .95, Matrix.Identity(4)); K.tube("Metal", [(0, 40.5, 5), (0, 41.7, 5.1)], .2, seg=8); K.finish(col)
    for o in list(col.objects): finish_mesh(o, 38 if o.name.endswith(("_A", "_B")) else 50)


def atlas(names, tag):                                                     # 여러 메시를 한 장에 폄
    obs = [bpy.data.objects[n] for n in names]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=rad(55), island_margin=0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.006, margin_method='FRACTION')
    bpy.ops.object.mode_set(mode='OBJECT')
    ar = sum(p.area for o in obs for p in o.data.polygons); u = 0
    for o in obs:
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            c = [uv[i].uv for i in p.loop_indices]; u += abs(sum(c[i].x * c[(i + 1) % len(c)].y - c[(i + 1) % len(c)].x * c[i].y for i in range(len(c)))) / 2
    print("ATLAS", tag, "면적 %.0f, 채움 %.0f%%, 1스터드 %.0f px" % (ar, u * 100, 1024 * math.sqrt(u / ar)))


ATL = {"HeliA": ["Main_A"], "HeliB": ["Main_B", "Main_Bl", "Tail_B", "Tail_Bl", "Door_B", "BladeL_Bl", "BladeS_Bl"]}


# ---------------- 텍스처 ----------------
class S_:                                                                  # 노드 계산을 식처럼 쓰기
    def __init__(s, nt, sock): s.nt, s.o = nt, sock

    def op(s, o, b=None, r=False):
        n = s.nt.nodes.new("ShaderNodeMath"); n.operation = o
        for i, v in enumerate([b, s] if r else [s, b]):
            if isinstance(v, S_): s.nt.links.new(v.o, n.inputs[i])
            elif v is not None: n.inputs[i].default_value = v
        return S_(s.nt, n.outputs[0])

    def __add__(s, b): return s.op("ADD", b)
    def __sub__(s, b): return s.op("SUBTRACT", b)
    def __rsub__(s, b): return s.op("SUBTRACT", b, True)
    def __mul__(s, b): return s.op("MULTIPLY", b)
    __radd__, __rmul__ = __add__, __mul__
    def abs(s): return s.op("ABSOLUTE")
    def max(s, b): return s.op("MAXIMUM", b)
    def min(s, b): return s.op("MINIMUM", b)
    def mod(s, b): return s.op("FLOORED_MODULO", b)

    def st(s, a, b, c=0.0, d=1.0):                                         # 부드러운 계단 a→b 를 c→d 로
        n = s.nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP'
        if a > b: a, b, c, d = b, a, d, c
        s.nt.links.new(s.o, n.inputs[0])
        for i, v in enumerate((a, b, c, d)): n.inputs[i + 1].default_value = v
        return S_(s.nt, n.outputs[0])


def livery():                                                              # 글자 가면 두 장 (Blender 에 PIL 이 없어 바깥 파이썬으로)
    import subprocess; subprocess.run(["python", ROOT + r"\scripts\crashed_heli_livery.py"], check=True)


def heli_mat(kind):
    m = bpy.data.materials.get("M_H_" + kind)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new("M_H_" + kind); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes
    for n in list(nd):
        if n.type != "OUTPUT_MATERIAL": nd.remove(n)
    ln = nt.links.new; P = nd.new("ShaderNodeTexCoord").outputs["Object"]
    sep = nd.new("ShaderNodeSeparateXYZ"); ln(P, sep.inputs[0]); x, y, z = (S_(nt, o) for o in sep.outputs)
    geo = nd.new("ShaderNodeNewGeometry"); sn = nd.new("ShaderNodeSeparateXYZ"); ln(geo.outputs["Normal"], sn.inputs[0]); nx, ny, nzz = (S_(nt, o) for o in sn.outputs)

    def noise(sc, det=6, ro=.6, w=0., stretch=None):
        n = nd.new("ShaderNodeTexNoise"); n.noise_dimensions = '4D'
        for k, v in (("Scale", sc), ("Detail", det), ("Roughness", ro), ("W", w)): n.inputs[k].default_value = v
        src = P
        if stretch:
            v = nd.new("ShaderNodeVectorMath"); v.operation = 'MULTIPLY'; ln(P, v.inputs[0]); v.inputs[1].default_value = stretch; src = v.outputs[0]
        ln(src, n.inputs["Vector"]); return S_(nt, n.outputs[0])

    def mix_(f, a, b, mode='MIX'):
        n = nd.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
        if isinstance(f, S_): ln(f.o, n.inputs[0])
        else: n.inputs[0].default_value = f
        for v, i in ((a, 6), (b, 7)):
            if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: ln(v, n.inputs[i])
        return n.outputs[2]

    def dist(p): v = nd.new("ShaderNodeVectorMath"); v.operation = 'DISTANCE'; ln(P, v.inputs[0]); v.inputs[1].default_value = p; return S_(nt, v.outputs["Value"])
    big, mid, fine = noise(.16, 5, .6, 1.), noise(.7, 7, .62, 2.), noise(3.4, 9, .7, 3.)
    up, side = nzz.st(.45, .85), ny.abs().st(.45, .8)
    bev = nd.new("ShaderNodeBevel"); bev.inputs["Radius"].default_value = .1; bev.samples = 6; dt = nd.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; ln(bev.outputs[0], dt.inputs[0]); ln(geo.outputs["Normal"], dt.inputs[1])
    edge = S_(nt, dt.outputs["Value"]).st(.985, .88)
    ao = nd.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 1.4; ao.samples = 12
    if kind == "paint":
        seam = riv = None; add = lambda a, b: b if a is None else a.max(b)          # 판 이음새 + 리벳
        for v in (19.0, 14.75, 9.1, -1.9, -5.0, -8.2, -11.4, -14.4, -18.6, -21.6, -27.1, -30.2, -33.4):
            d = (x - v).abs(); seam = add(seam, d.st(.05, .02) * (.45 + big * .9)); rr = (d - .26).abs(); q = (z.mod(.5) - .25).abs() * side + (y.mod(.5) - .25).abs() * (1 - side)
            riv = add(riv, (rr * rr + q * q).op("SQRT").st(.062, .035))
        for v in (4.55, 10.35):
            d = (z - v).abs(); on = side * x.st(18.5, 18.3); seam = add(seam, d.st(.05, .02) * on * (.45 + mid * .9)); rr = (d - .26).abs(); q = (x.mod(.5) - .25).abs(); riv = add(riv, (rr * rr + q * q).op("SQRT").st(.062, .035) * on)
        seam = add(seam, (y.abs() - 1.55).abs().st(.07, .03) * up * (z - 11.0).st(.3, .6))
        pid = (x * .31).op("FLOOR") * 7.13 + (z * .22).op("FLOOR") * 3.7 + ny.st(-.1, .1); pv = (pid.op("SINE") * 43758.5).op("FRACT")     # 판마다 조금 다른 바램
        c = mix_(big.st(.38, .62), (.074, .080, .046), (.128, .124, .074)); c = mix_(pv * .5, c, (.165, .155, .105)); c = mix_(up * mid.st(.35, .7) * .6, c, (.25, .225, .155))
        for s_, sg in (("L", 1), ("R", -1)):
            im = nd.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(TEX + "\\_livery_%s.png" % s_, check_existing=True); im.image.colorspace_settings.name = "Non-Color"; im.extension = 'CLIP'
            cb = nd.new("ShaderNodeCombineXYZ"); ln((((22 - x) if sg > 0 else (x + 42)) * (1 / 64)).o, cb.inputs[0]); ln(((z - 1) * (1 / 19)).o, cb.inputs[1]); ln(cb.outputs[0], im.inputs[0])
            ch = nd.new("ShaderNodeSeparateColor"); ln(im.outputs[0], ch.inputs[0]); on = (ny * sg).st(.35, .6) * (mid * .5 + fine * .5).st(.36, .5)
            c = mix_(S_(nt, ch.outputs[0]) * on * .82, c, (.52, .50, .42)); c = mix_(S_(nt, ch.outputs[1]) * on * .85, c, (.48, .33, .045))
        # 벗겨짐 → 회색 밑칠 → 녹
        wear = fine * .5 + mid * .7 + edge * .22 + seam * .10 + riv * .12; prim = wear.st(.69, .72); rust = (wear + noise(.35, 5, .6, 8.) * .45).st(.905, .95)
        streak = noise(1., 4, .5, 4., (2.2, 2.2, .1)).st(.6, .72) * side * (seam.max(z.st(9.5, 10.4)) * .4 + .5)
        c = mix_(prim, c, (.27, .27, .24)); c = mix_(rust, c, mix_(fine.st(.35, .65), (.20, .085, .035), (.085, .04, .022))); c = mix_(streak * .75, c, (.115, .062, .032)); grime = noise(1., 5, .6, 9., (.9, .9, .16)).st(.5, .72) * side + (1 - side) * mid.st(.5, .7) * .6; c = mix_(grime * .55, c, (.045, .040, .028))
        # 그을음: 엔진 둘레, 부러진 자리, 배기 뒤
        soot = (dist((-6.0, 0, 13.2)) + (mid - .5) * 11).st(4.5, 12.0, 1, 0).max(((x + 16.5).abs() + (mid - .5) * 7).st(.5, 5.0, .95, 0)).max((dist((-8, -5.2, 10.5)) + (big - .5) * 8).st(2.0, 8.5, .9, 0))
        c = mix_(soot * (fine * .7 + .55), c, (.018, .017, .016)); c = mix_(soot * (fine * .6 + big * .7).st(.68, .82) * up * .6, c, (.24, .225, .20))
        mud = ((5.0 - z) * .33 + (mid - .5) * 1.8).st(.05, .8); c = mix_(mud * .88, c, mix_(fine.st(.3, .7), (.155, .115, .07), (.235, .18, .115)))
        scrape = noise(1.2, 4, .5, 6., (.12, 2.5, 2.5)).st(.6, .66) * z.st(3.6, 2.0) * .7; c = mix_(scrape, c, (.33, .32, .30))
        c = mix_(.62, c, ao.outputs["Color"], 'MULTIPLY'); c = mix_(seam * .75, c, (.022, .021, .017)); c = mix_(riv * (1 - soot) * .35, c, (.06, .045, .03))
        rough = (prim * -.12 + .74 + mud * .18 + soot * .12 + rust * .1).min(1.); metal = (scrape * .6 + rust * .1 + edge * prim * .4) * (1 - mud) * (1 - soot)
        h = seam * -.9 + riv * .28 + prim * -.18 + rust * (fine * .5 - .3) + mud * fine * .5 + noise(.45, 3, .5, 11.) * .8; st, ds = .6, .05
    else:                                                                  # 큰 날개: 검은 회색, 앞전 벗겨짐
        c = mix_(big.st(.4, .6), (.045, .046, .044), (.075, .074, .068)); prim = (fine * .55 + mid * .6 + edge * .5).st(.80, .85); c = mix_(prim, c, (.26, .25, .23)); c = mix_((mid * .6 + noise(.3, 4, .6, 5.) * .7).st(.68, .8) * .75, c, (.19, .155, .10))
        rust = (fine * .4 + mid * .8).st(.78, .84); c = mix_(rust * .7, c, (.12, .065, .035)); c = mix_(.5, c, ao.outputs["Color"], 'MULTIPLY'); rough = prim * -.2 + .7 + rust * .15; metal = prim * .5; h = prim * -.3 + fine * .25; st, ds = .5, .04
    for nm, src in (("Color", c), ("Roughness", rough.o), ("Metalness", metal.o)):
        e = nd.new("ShaderNodeEmission"); e.name = "OUT_" + nm; ln(src, e.inputs[0])
    b = nd.new("ShaderNodeBump"); b.inputs["Strength"].default_value = st; b.inputs["Distance"].default_value = ds; ln(h.o, b.inputs["Height"]); pr = nd.new("ShaderNodeBsdfPrincipled"); pr.name = "OUT_Normal"; ln(b.outputs[0], pr.inputs["Normal"])
    t = nd.new("ShaderNodeTexImage"); t.name = "TARGET"; return m


def bake(size=1024):
    livery(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.margin = 3; sc.render.bake.normal_space = 'TANGENT'
    M = {"paint": heli_mat("paint"), "blade": heli_mat("blade")}
    for tag, names in ATL.items():
        obs = [bpy.data.objects[n] for n in names]
        for o in sc.objects: o.hide_render = o not in obs
        for o in obs: o.data.materials.clear(); o.data.materials.append(M["blade" if o.name.endswith("_Bl") else "paint"])
        for ch in ("Color", "Roughness", "Metalness", "Normal"):
            old = bpy.data.images.get("%s_%s" % (tag, ch))
            if old: bpy.data.images.remove(old)
            im = bpy.data.images.new("%s_%s" % (tag, ch), size, size, alpha=False); im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
            for m in M.values():
                nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(nt.nodes["OUT_" + ch].outputs[0], out.inputs[0]); nt.nodes["TARGET"].image = im; nt.nodes.active = nt.nodes["TARGET"]
            sc.cycles.samples = 6 if ch == "Normal" else 16
            for i, o in enumerate(obs):
                bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.use_clear = i == 0
                bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
            im.filepath_raw = TEX + "\\%s_%s.png" % (tag, ch); im.file_format = 'PNG'; im.save(); print("BAKE", tag, ch, flush=True)


# ---------------- 부서진 자세 ----------------
def final():
    old = bpy.data.collections.get("FINAL")
    if old:
        for o in list(old.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new("FINAL"); bpy.context.scene.collection.children.link(col); same = lambda p: p.copy()
    pose = {"Main": (P_MAIN, crush_main), "Tail": (P_TAIL, crush_tail),
            "Door": (T_((5.5, 15.2, .55)) @ R3(-24, 'Z') @ R3(5, 'Y') @ R3(86, 'X') @ T_((-3, -5.65, -6.8)), lambda p: p + V((0, .28 * math.sin((p.x + p.z) * .55), 0))),
            "BladeL": (T_((21.5, -17.5, 12.6)) @ R3(35, 'Z') @ R3(-63, 'Y') @ T_((44.7, -20, -6.46)), same),     # 땅에 박힘, 부러진 끝이 위
            "BladeS": (T_((-14, -15.5, .3)) @ R3(74, 'Z') @ R3(3, 'X') @ T_((54, -30, -5)), same), "Wheel": (T_((13.5, -11.5, .5)) @ R3(81, 'X') @ T_((0, -40, -5)), same)}
    for o in list(bpy.data.collections["REST"].objects):
        g, key = o.name.split("_"); P, cr = pose[g]; me = o.data.copy(); keep = g == "Main" and key == "Bl"
        for v in me.vertices: v.co = P @ (v.co if keep else cr(v.co))
        me.update(); n = bpy.data.objects.new("Heli_%s_%s" % (g, key), me); col.objects.link(n); me.materials.clear(); me.materials.append(prev_mat("B"))

    def join(dst, names):
        obs = [col.objects["Heli_" + n] for n in names if "Heli_" + n in col.objects]
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        obs[0].name = obs[0].data.name = "Heli_" + dst
    join("HullA", ["Main_A"]); join("TopB", ["Main_B", "Main_Bl"]); join("TailB", ["Tail_B", "Tail_Bl"]); join("LooseB", ["Door_B", "BladeL_Bl", "BladeS_Bl"])
    for k in ("Metal", "Dark", "Tire", "Trim", "Inner", "Floor", "Seat", "Glass", "GlassCrack"): join(k, [g + "_" + k for g in ("Main", "Tail", "Wheel")])
    print("꼬리 바닥 z %.2f, 동체 바닥 z %.2f" % tuple(min(v.co.z for v in col.objects[n].data.vertices) for n in ("Heli_TailB", "Heli_HullA")))
    ts = {o.name[5:]: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects}; print("삼각형", sum(ts.values()), ts)
    return col


def colliders():
    B, T = P_MAIN, P_TAIL
    return [("Floor", -6.3, 15.5, -5.2, 5.2, 1.6, 3.7, B), ("Nose", 15.5, 19.5, -4.2, 4.2, 1.8, 6.4, B), ("WallR", -6, 14.5, -5.4, -4.9, 3.7, 10.6, B), ("WallL1", 7.6, 14.5, 4.9, 5.4, 3.7, 10.6, B), ("WallL2", -6, -1.6, 4.9, 5.4, 3.7, 10.6, B),
            ("Back", -10.5, -5.7, -4.4, 4.4, 2.2, 11.2, B), ("Stub", -16.4, -10.5, -2.7, 2.7, 4.8, 10.6, B), ("Roof", -9, 12.5, -5, 5, 10.9, 11.7, B), ("Engine", -8.5, 8.6, -4.7, 4.7, 11.7, 13.8, B), ("Shield", 12.4, 14.6, -4.4, 4.4, 9.4, 10.8, B),
            ("Panel", 14.9, 16.4, -3.6, 3.6, 3.7, 7.4, B), ("Seat1", 11.4, 13.6, 1.3, 3.4, 3.7, 7.4, B), ("Seat2", 11.4, 13.6, -3.4, -1.3, 3.7, 7.4, B), ("Bench", -5.7, -3.8, -4.4, 4.4, 3.7, 5.4, B), ("Wheel", 6.2, 8.9, 7.4, 8.6, 1.4, 4.1, B),
            ("Boom1", -30, -16.6, -1.8, 1.8, 6.3, 10.1, T), ("Boom2", -38, -30, -1.2, 1.2, 7.6, 9.8, T), ("Fin", -39.5, -35, -.5, .5, 9.8, 17.8, T)]


def rb(v): return [round(-v[0], 4), round(v[2], 4), round(v[1], 4)]


def simple_mats(obs):
    for o in obs:
        for p in o.data.polygons: p.material_index = 0
        k = o.name.split("_")[1]; o.data.materials.clear(); o.data.materials.append(prev_mat(k if k in COLS else "A"))


def export(col):
    obs = list(col.objects); simple_mats(obs)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=ROOT + r"\exports\CrashedHeli.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    cen = {o.name: rb([(min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2 for i in range(3)]) for o in obs}
    S = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); cols = []
    for nm, x0, x1, y0, y1, z0, z1, P in colliders():
        Q = S @ P.to_3x3() @ S.transposed(); cols.append([nm, rb(P @ V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))), [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], [round(Q[i][j], 5) for i in range(3) for j in range(3)]])
    json.dump({"centers": cen, "cols": cols}, open(OUT + r"\heli_info.json", "w")); print("EXPORT", len(obs))


def preview(col, views, samples=32, res=(1200, 700)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res
    for o in sc.objects: o.hide_render = o.name not in col.objects
    simple_mats(col.objects); tx = {}
    for tag in ATL:
        m = tx[tag] = bpy.data.materials.new("PV_" + tag); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        for ch, sk in (("Color", "Base Color"), ("Roughness", "Roughness"), ("Metalness", "Metallic"), ("Normal", None)):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + "\\%s_%s.png" % (tag, ch)); t.image.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
            if sk: nt.links.new(t.outputs[0], bs.inputs[sk])
            else: n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], bs.inputs["Normal"])
    for o in col.objects:
        k = o.name.split("_")[1]
        if k not in COLS: o.data.materials[0] = tx["Heli" + k[-1]]; continue
        m = o.data.materials[0]; m.use_nodes = True; bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Base Color"].default_value = (*COLS[k], 1); bs.inputs["Roughness"].default_value = .2 if "Glass" in k else .85; bs.inputs["Alpha"].default_value = .45 if "Glass" in k else 1
        m.use_backface_culling = True
    bpy.ops.mesh.primitive_plane_add(size=300); g = bpy.context.object; gm = bpy.data.materials.new("G"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.23, .17, .11, 1); g.data.materials.append(gm)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 4; sun.data.angle = .03; sun.rotation_euler = (rad(48), 0, rad(150))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .62, .6, 1); bg.inputs[1].default_value = .75
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    for nm, p, t, lens in views:
        cam.location = p; cam.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.render.filepath = OUT + "\\prev_%s.png" % nm; bpy.ops.render.render(write_still=True); print("PREV", nm, flush=True)


VIEWS = [("1_left", (30, 46, 14), (-6, 2, 5), 30), ("2_right", (22, -46, 12), (-8, 0, 5), 30), ("3_door", (10, 22, 7), (2, 0, 5), 26), ("4_top", (-30, 34, 34), (-10, 0, 4), 30)]
if __name__ == "__main__":
    steps = sys.argv[sys.argv.index("--") + 1:]
    if "build" in steps:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
        rest_objects()
        for tag, names in ATL.items(): atlas(names, tag)
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    else: bpy.ops.wm.open_mainfile(filepath=BLEND)
    if "bake" in steps: bake(); bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    if {"final", "export", "prev"} & set(steps):
        c = final()
        if "export" in steps: export(c)
        if "prev" in steps: preview(c, [v for v in VIEWS if not [s for s in steps if s[0].isdigit()] or v[0][0] in steps])
