# 전망대 메시 (2026-12-17, docs/zones/Town_이어서할일.md ⑦-17)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/observatory_build.py -- check|export|prev <그림 폴더>
# 수치는 scripts/observatory_layout.py (상자 모형 = 충돌 과 같은 파일). 원점 (0, 104.5, −1972), 회전 없음. 로컬 = 월드 − 원점, Blender = (−lx, lz, ly).
#   exports/Observatory.fbx · Observatory_centers.json → MeshPart CFrame = 원점CF * CFrame.new(가운데). 배치 scripts/observatory_place.lua
# 도우미 = shopstrip_build·memorial_build·steelframe_build (Acc·obox·prism·lathe·tube_path·gadd/gcut·scatter_plates·cull_hidden).
# 재질 = 전부 맵 것 Clone (새 PBR 없음). 큰 콘크리트(기둥·보·슬래브·턱·벽)는 칸 격자 한 덩어리 → 안쪽 면·겹침 없음.
import sys, math, random, json, os
sys.path.insert(0, r"D:\god\scripts")
exec(open(r"D:\god\scripts\steelframe_build.py", encoding="utf-8").read(), globals())
import observatory_layout as Y

P, R, CEIL = Y.P, Y.R, Y.CEIL
PV = P
ORG = (0.0, 104.5, -1972.0)
RGB = {"conc": (.56, .55, .52), "pave": (.62, .61, .58), "cap": (.68, .66, .62), "roof": (.40, .40, .39), "ceil": (.60, .59, .56),
       "wall": (.70, .67, .61), "floor": (.64, .62, .57), "soil": (.24, .19, .14), "rail": (.30, .22, .18), "rebar": (.42, .26, .18),
       "steel": (.34, .33, .31), "shade": (.42, .36, .31), "wood": (.45, .34, .24), "sign": (.28, .40, .44), "shutter": (.55, .56, .57),
       "metal": (.45, .46, .47), "glass": (.7, .8, .8), "dark": (.10, .10, .11), "box": (.62, .52, .38), "canvas": (.52, .30, .24),
       "vend": (.50, .22, .20), "viewer": (.24, .36, .42), "brass": (.48, .40, .24), "paper": (.86, .84, .78), "photo": (.55, .5, .45),
       "lockA": (.52, .43, .25), "lockB": (.45, .20, .18), "lamp": (.88, .88, .84)}
UVSC = {"conc": (9., 9.), "cap": (10., 10.), "roof": (32., 32.), "ceil": (16., 16.), "wall": (9., 9.), "floor": (16., 16.), "pave": (16., 16.),
        "shutter": (6., 6.), "metal": (6., 6.), "steel": (7., 7.), "shade": (7., 7.), "sign": (7., 7.), "vend": (7., 7.), "viewer": (7., 7.),
        "rebar": (7., 7.), "rail": (4., 4.), "wood": (4., 4.), "soil": (8., 8.), "canvas": (4., 4.)}

CONC, CAPC, PAVEC, SOILC, WALLC, ROOFC, FLOORC, CEILC = range(1, 9)
#            윗면    옆면    밑면
CM = {CONC: ("conc", "conc", "conc"), CAPC: ("cap", "cap", "cap"), PAVEC: ("pave", "conc", "conc"), SOILC: ("soil", "soil", "soil"),
      WALLC: ("wall", "wall", "wall"), ROOFC: ("roof", "conc", "ceil"), FLOORC: ("floor", "floor", "floor"), CEILC: ("conc", "conc", "ceil")}
I3 = Matrix.Identity(3)


def oshell(A, skip):
    """GOPS → 경계면만. skip 이하 밑면은 안 만듦 (땅·포장 위)."""
    r4 = lambda v: round(v, 4)
    ax = [np.array(sorted({r4(v) for o in GOPS for v in (o[1 + 2 * k], o[2 + 2 * k])})) for k in range(3)]
    G = np.zeros(tuple(len(a) - 1 for a in ax), dtype=np.uint8)
    for o in GOPS:
        sl = tuple(slice(np.searchsorted(ax[k], r4(o[1 + 2 * k])), np.searchsorted(ax[k], r4(o[2 + 2 * k]))) for k in range(3))
        G[sl] = o[0]
    names = sorted({m for v in CM.values() for m in v}); mid = {m: i + 1 for i, m in enumerate(names)}
    tab = np.zeros((3, 10), dtype=np.int32)
    for c, t in CM.items():
        for k in range(3):
            tab[k][c] = mid[t[k]]
    Q = np.zeros(tuple(s + 2 for s in G.shape), dtype=np.uint8); Q[1:-1, 1:-1, 1:-1] = G
    quads = []
    for axis in range(3):
        mv = np.moveaxis(Q, axis, 0)[:, 1:-1, 1:-1]
        oth = [k for k in range(3) if k != axis]
        for p in range(G.shape[axis] + 1):
            Lc, Rc = mv[p], mv[p + 1]; c = ax[axis][p]
            for sgn, mask, cell in ((1, (Lc != 0) & (Rc == 0), Lc), (-1, (Lc == 0) & (Rc != 0), Rc)):
                if not mask.any() or (axis == 1 and sgn < 0 and c <= skip + 1e-6):
                    continue
                kind = 1 if axis != 1 else (0 if sgn > 0 else 2)
                for (u0, u1, v0, v1, key) in _runs(np.where(mask, tab[kind][cell], 0)):
                    a0, a1 = ax[oth[0]][u0], ax[oth[0]][u1]; b0, b1 = ax[oth[1]][v0], ax[oth[1]][v1]
                    pts = []
                    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                        q = [0, 0, 0]; q[axis] = float(c); q[oth[0]] = float(a); q[oth[1]] = float(b); pts.append(tuple(q))
                    n = [0, 0, 0]; n[axis] = sgn
                    quads.append((pts, tuple(n), names[int(key) - 1]))
    for poly, n, m in fix_tj(quads):
        A.face(m, poly, n)
    GOPS.clear()


class Fr:
    """놓인 물건 틀: 원점 o, yaw(도). u 오른쪽, v 앞(yaw 0 = 남쪽 +z), w 위. tilt = (축 'u'|'v', 도)."""
    def __init__(s, o, yaw=0.0, tilt=None):
        r = math.radians(yaw)
        s.o = Vector(o); s.u = Vector((math.cos(r), 0, -math.sin(r))); s.v = Vector((math.sin(r), 0, math.cos(r))); s.w = Vector((0, 1, 0))
        if tilt:
            m = Matrix.Rotation(math.radians(tilt[1]), 3, s.u if tilt[0] == "u" else s.v)
            s.u, s.v, s.w = m @ s.u, m @ s.v, m @ s.w

    def p(s, u, v, w):
        return tuple(s.o + s.u * u + s.v * v + s.w * w)

    def box(s, A, mats, u0, u1, v0, v1, w0, w1):
        obox(A, mats, s.p((u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2), tuple(s.u), tuple(s.w), tuple(s.v),
             (u1 - u0) / 2, (w1 - w0) / 2, (v1 - v0) / 2)

    def lathe(s, A, prof, c, axis="w", seg=10):
        lathe(A, prof, rot_to({"u": s.u, "v": s.v, "w": s.w}[axis]), s.p(*c), seg=seg)


# ---------------- 포장 ----------------
def paving(A, rng):
    X0, X1, ZN, ZS = Y.TX0, Y.TX1, Y.TZN, Y.TZS
    W0, W1, WN, WS, WY = Y.WALK
    gadd(PAVEC, X0, X1, 103.9, P, ZN, ZS)
    gadd(PAVEC, Y.PX0, Y.PX1, 102.4, P, ZS, Y.PZS)
    gadd(PAVEC, W0, W1, 103.9, WY, WN, WS)
    e = 0.9                                                        # 가장자리 돌
    for (a, b, c, d) in ((X0, W0, ZN, ZN + e), (W1, X1, ZN, ZN + e), (X0, X0 + e, ZN + e, ZS), (X1 - e, X1, ZN + e, ZS),
                         (Y.PX0, X0, ZS, ZS + e), (X1, Y.PX1, ZS, ZS + e), (Y.PX0, Y.PX0 + e, ZS + e, Y.PZS), (Y.PX1 - e, Y.PX1, ZS + e, Y.PZS)):
        gadd(CAPC, a, b, 103.9 if d <= ZS else 102.4, P, c, d)
    gadd(FLOORC, 0.4, 25.1, 104.4, P, Y.KZN + 0.4, Y.KZS - 0.4)
    # 빠진 포장 판 (4×4 칸, 흙이 드러남) · 내려앉은 판
    busy = [(-28.5, -12, -1989, -1956), (-40, -28, -1992, -1953), (0, 38.5, -1989, -1952), (-13, -2.5, -1972, -1967), (-21, -10, -1994, -1989), (10, 25, -1994, -1989)]
    spots = []
    for _ in range(600):
        if len(spots) >= 13:
            break
        x, z = 4 * rng.randint(-9, 8), -1990 + 4 * rng.randint(0, 9)
        if any(a - 4 < x < b and c - 4 < z < d for a, b, c, d in busy) or (x, z) in spots or x < X0 + 1 or x + 4 > X1 - 1 or z + 4 > ZS - 0.5:
            continue
        spots.append((x, z))
    spots += [(-30, -1948), (6, -1947), (36, -1947), (56, -1947), (-6, -2003), (2, -2012), (-2, -2021), (-6, -2034), (2, -2040)]
    for i, (x, z) in enumerate(spots):
        top = P if z > ZN else WY
        if i % 5 < 2:
            for (a, b, c, d) in ((x, x + 2, z, z + 4), (x + 2, x + 4, z + 2, z + 4)):
                gcut(a, b, top - 0.16, top, c, d); gadd(SOILC, a, b, top - 0.4, top - 0.16, c, d)
        else:
            gcut(x, x + 2, top - 0.07, top, z, z + 2); gcut(x + 2, x + 4, top - 0.1, top, z + 2, z + 4)
    for (x, z, s) in ((-33.0, ZN, 1.6), (17.0, ZN, 2.2), (31.0, ZN, 1.2), (52.0, ZS, 2.0)):       # 깨진 가장자리 돌
        gcut(x, x + s, P - 0.22, P, z, z + 0.45)
    oshell(A, 104.3)


# ---------------- 뼈대: 기둥·보·슬래브·턱·벽·화단 ----------------
def jag(rng, a, b, lo=0.7, hi=1.7):
    out = [a]
    while out[-1] < b - hi:
        out.append(round(out[-1] + rng.uniform(lo, hi), 2))
    return out + [b]


def frame_shell(A, rng):
    BT, FB = CEIL - 1.2, R - 2.2                                  # 보 밑, 처마 띠 밑
    for (x, z) in Y.COLS:
        gadd(CONC, x - 1.0, x + 1.0, P, P + 0.5, z - 1.0, z + 1.0)
        gadd(CONC, x - 0.8, x + 0.8, P, CEIL, z - 0.8, z + 0.8)
        for s in (-1, 1):                                          # 기둥 면 세로 홈
            gcut(x + s * 0.8, x + s * 0.72, P + 1.1, BT - 1.0, z - 0.22, z + 0.22)
            gcut(x - 0.22, x + 0.22, P + 1.1, BT - 1.0, z + s * 0.8, z + s * 0.72)
        gadd(CONC, x - 1.4, x + 1.4, BT - 0.45, BT, z - 0.8, z + 0.8)     # 주두
        gadd(CONC, x - 0.8, x + 0.8, BT - 0.45, BT, z - 1.4, z + 1.4)
    gadd(ROOFC, Y.BREAK, Y.RX1, CEIL, R, Y.RZN, Y.RZS)
    gadd(ROOFC, Y.RX0, Y.BREAK, CEIL, R, Y.RZN, Y.STRIP)
    for z in Y.COLZ:
        gadd(CEILC, -25.5 if z == Y.COLZ[0] else -12.6, 26.1, BT, CEIL, z - 0.6, z + 0.6)
    for x in (-12.0, 0.0, 12.0, 25.5):
        gadd(CEILC, x - 0.6, x + 0.6, BT, CEIL, Y.RZN + 0.6, Y.RZS - 0.6)
    gadd(CEILC, -26.1, -24.9, BT, CEIL, Y.RZN + 0.6, Y.STRIP)
    FA = ((Y.RX0, Y.RX1, Y.RZN, Y.RZN + 0.6), (Y.RX0, Y.RX0 + 0.6, Y.RZN, Y.STRIP), (Y.RX1 - 0.6, Y.RX1, Y.RZN, Y.RZS), (Y.BREAK, Y.RX1, Y.RZS - 0.6, Y.RZS))
    for (a, b, c, d) in FA:                                        # 처마 띠 (슬래브보다 0.8 내려옴)
        gadd(CEILC, a, b, FB, R - 0.1, c, d); gadd(ROOFC, a, b, R - 0.1, R, c, d)
    g0, g1, gd = FB + .45, FB + .57, .07                          # 처마 띠 가로 홈
    gcut(Y.RX0, Y.RX1, g0, g1, Y.RZN, Y.RZN + gd); gcut(Y.RX0, Y.RX0 + gd, g0, g1, Y.RZN, Y.STRIP)
    gcut(Y.RX1 - gd, Y.RX1, g0, g1, Y.RZN, Y.RZS); gcut(Y.BR + .3, Y.RX1, g0, g1, Y.RZS - gd, Y.RZS)
    # 턱 (콘크리트 + 갓)
    t = 0.6; SZT = Y.step_list()[15][1]
    W = [(Y.RX0, Y.RX1 + 10.0, Y.RZN, Y.RZN + t), (Y.RX0, Y.RX0 + t, Y.RZN + t, Y.STRIP), (Y.RX1 - t, Y.RX1, SZT, Y.RZS - t),
         (Y.BREAK + 0.2, -Y.BR + 0.6, Y.RZS - t, Y.RZS), (Y.BR - 0.6, Y.RX1, Y.RZS - t, Y.RZS)]
    for (a, b, c, d) in W:
        gadd(CONC, a, b, R, R + 0.82, c, d)
        if b - a > d - c:
            c2, d2 = (c, d + 0.08) if c == Y.RZN else (c - 0.08, d)
            gadd(CAPC, a, b, R + 0.82, R + 1.0, c2, d2)
        else:
            gadd(CAPC, a - (0.08 if a > 0 else 0), b + (0.08 if a < 0 else 0), R + 0.82, R + 1.0, c, d)
    for (x, s) in ((-21.0, 1.3), (-4.0, 0.9), (9.5, 1.6), (21.0, 1.0), (33.0, 1.4)):       # 갓 깨진 곳
        gcut(x, x + s, R + 0.7, R + 1.0, Y.RZN, Y.RZN + 0.13)
    for (x, s) in ((14.0, 1.5), (23.0, 0.8)):
        gcut(x, x + s, R + 0.62, R + 1.0, Y.RZS - 0.13, Y.RZS)
    # 윗참 밑은 계단 메시가 채움 → 북쪽 턱 동쪽 끝은 계단 윗참 위에 얹힘
    # 무너진 가장자리 (위·아래 층 따로 들쭉날쭉)
    zs = jag(rng, Y.STRIP, Y.RZS)
    for a, b in zip(zs, zs[1:]):
        d1 = round(rng.uniform(0.0, 0.85), 2); d2 = round(min(0.38, max(0.0, d1 + rng.uniform(-0.2, 0.2))), 2)
        ym = round(CEIL + rng.uniform(0.5, 0.9), 2)
        if d1 > 0.03:
            gcut(Y.BREAK, Y.BREAK + min(d1, 0.18 if b > Y.RZS - 0.7 else 1), ym, R, a, b)
        if d2 > 0.03:
            gcut(Y.BREAK, Y.BREAK + d2, CEIL, ym, a, b)
    gcut(Y.BREAK, Y.BREAK + 0.45, FB, R - 1.0, Y.RZS - 0.6, Y.RZS)
    xs = jag(rng, Y.RX0 + 0.6, Y.BREAK)
    for a, b in zip(xs, xs[1:]):
        d1 = round(rng.uniform(0.05, 0.6), 2); ym = round(CEIL + rng.uniform(0.5, 0.9), 2)
        gcut(a, b, ym, R, Y.STRIP - d1, Y.STRIP); gcut(a, b, CEIL, ym, Y.STRIP - round(d1 * 0.6, 2), Y.STRIP)
    gcut(Y.BR + 0.5, Y.RX1 - 1.2, R - 0.06, R, Y.RZS - 1.3, Y.RZS - 0.9)                     # 옥상 배수 홈
    # 매점 벽
    k = 0.4
    WALLS = [(0.8, 11.2, Y.KZN - k, Y.KZN + k), (12.8, 24.7, Y.KZN - k, Y.KZN + k), (25.1, 25.9, Y.KZN + .8, Y.KZS - .8), (-k, k, Y.KZN + .8, Y.KZS - .8),
             (0.8, 11.2, Y.KZS - k, Y.KZS + k), (12.8, 24.7, Y.KZS - k, Y.KZS + k)]
    for (a, b, c, d) in WALLS:
        gadd(WALLC, a, b, P, BT, c, d)
        if b - a > d - c:                                          # 걸레받이 (남쪽만 — 북쪽엔 자판기)
            if c > -1980:
                gadd(CONC, a + .2, b - .2, P, P + 0.9, d, d + 0.08)
    z0, z1, h = Y.DOOR
    gcut(-k, k, P, P + h, z0, z1)
    for c in (Y.COUNTER, Y.COUNTER2):
        gcut(c[0], c[1], P + c[2], P + c[3], Y.KZS - k, Y.KZS + k)
        gadd(CAPC, c[0] - 0.3, c[1] + 0.3, P + c[2] - 0.25, P + c[2], Y.KZS - k - 0.5, Y.KZS + k + 0.7)      # 판매대 상판
    for (a, b) in ((3.0, 9.0), (15.0, 22.0)):                       # 북쪽 높은 창
        gcut(a, b, P + 7.6, P + 9.4, Y.KZN - k, Y.KZN + k)
    for (a, b, c, d) in Y.PLANTERS:
        gadd(CONC, a, b, P, P + 1.45, c, d)
        gadd(CAPC, a - .12, b + .12, P + 1.45, P + 1.7, c - .12, d + .12)
        gcut(a + .7, b - .7, P + 1.2, P + 1.7, c + .7, d - .7)
        gadd(SOILC, a + .7, b - .7, P, P + 1.3, c + .7, d - .7)
        x = round(rng.uniform(a + 1, b - 2.5), 2)
        gcut(x, x + 1.2, P + 1.3, P + 1.7, d - .3, d + .12)
    st = Y.step_list(); SB = 1.5
    gadd(CONC, Y.SX0 + .6, Y.SX1 - .6, P, st[7][2] - SB, st[7][0] + 1.6, st[7][1] - 1.6)
    gadd(CONC, Y.SX1 - 1.8, Y.SX1 - .2, P, R - SB, -1986.3, -1984.7)
    x, z = -25.5, Y.COLZ[1]                                        # 부러진 기둥 밑동
    gadd(CONC, x - 1, x + 1, P, P + .5, z - 1, z + 1)
    for i in range(4):
        for j in range(4):
            gadd(CONC, x - .8 + .4 * i, x - .4 + .4 * i, P, P + round(rng.uniform(2.3, 3.6), 2), z - .8 + .4 * j, z - .4 + .4 * j)
    oshell(A, P)


def balcony(A):
    """반원 발코니: 슬래브 + 처마 띠 + 턱. 지붕과 맞닿는 평면(z = RZS) 쪽 면은 없음."""
    n = 24; z0 = Y.RZS
    an = [math.pi * i / n for i in range(n + 1)]

    def ring(r, y):
        return [(r * math.cos(a), y, z0 + r * math.sin(a)) for a in an]

    def wall(mat, r, ya, yb, out):
        a, b = ring(r, ya), ring(r, yb); s = 1 if out else -1
        L = r * math.pi / n; su, sv = UVSC[mat]
        for i in range(n):
            m = (an[i] + an[i + 1]) / 2
            uv = [(i * L / su, ya / sv), ((i + 1) * L / su, ya / sv), ((i + 1) * L / su, yb / sv), (i * L / su, yb / sv)]
            A.face(mat, [a[i], a[i + 1], b[i + 1], b[i]], (s * math.cos(m), 0, s * math.sin(m)), uv=uv)

    def flat(mat, ra, rb, y, up):
        a, b = ring(ra, y), ring(rb, y)
        for i in range(n):
            A.face(mat, [a[i], a[i + 1], b[i + 1], b[i]], (0, up, 0))
    r1, r0 = Y.BR, Y.BR - 0.6; FB = R - 2.2
    A.face("roof", ring(r0, R), (0, 1, 0)); A.face("ceil", ring(r0, CEIL), (0, -1, 0))
    wall("conc", r1, FB, R + .82, True); wall("conc", r0, FB, CEIL, False); flat("conc", r0, r1, FB, -1)
    wall("conc", r0, R, R + .82, False)
    wall("cap", r1 + .08, R + .82, R + 1.0, True); wall("cap", r0 - .08, R + .82, R + 1.0, False)
    flat("cap", r0 - .08, r1 + .08, R + 1.0, 1); flat("cap", r1, r1 + .08, R + .82, -1); flat("cap", r0 - .08, r0, R + .82, -1)
    x, z, r = Y.BCOL
    lathe(A, [(r + .35, P, "conc"), (r + .35, P + .55, "conc"), (r + .1, P + .7, "conc"), (r, P + .75, "conc"), (r, CEIL - 3.2, "conc"), (r + .12, CEIL - 3.1, "conc"),
              (r + .12, CEIL - 2.8, "conc"), (r + .5, CEIL - 1.9, "conc"), (r + 1.3, CEIL - .8, "conc"), (r + 2.0, CEIL - .25, "conc"), (r + 2.0, CEIL, None)],
          I3, (x, 0, z), seg=20)


# ---------------- 무너진 슬래브 ----------------
DN = Vector((0, -math.sin(Y.A), math.cos(Y.A)))                   # 비탈 아래 방향
UPN = Vector((0, math.cos(Y.A), math.sin(Y.A)))                   # 면 위 방향


def ramp_pt(x, s, t):
    """윗 모서리에서 s 만큼 내려간 곳, 면 위 t."""
    return Vector((x, R, Y.STRIP)) + DN * s + UPN * t


def ramp(A, rng):
    x0, x1, T = Y.RAMP_X0, Y.RAMP_X1, Y.TH
    cuts = [0.0, 8.6, 17.8, Y.RL]
    for i in range(3):
        s0, s1 = cuts[i] + (.07 if i else 0), cuts[i + 1] - (.07 if i < 2 else 0)
        nx = jag(rng, x0, x1, 1.4, 3.0)
        # 금 = 조각 앞뒤 끝이 들쭉날쭉
        up = [(a, s0 + (0.0 if i == 0 else rng.uniform(0, .26))) for a in nx]
        dn = [(a, s1 - (0.0 if i == 2 else rng.uniform(0, .26))) for a in reversed(nx)]
        poly = up + [(x1 - rng.uniform(0, .45), s0 + (s1 - s0) * k / 5) for k in range(1, 5)] + dn
        dt = (0.0, -0.06, 0.0)[i]; db = dt - T + (.06 if i == 1 else 0)

        def PT(a, s, t):
            q = ramp_pt(a, s, t)
            if i == 0 and s < 0.01:                                # 윗 끝은 수직으로 잘림 (남은 띠 속으로 안 들어감)
                q = Vector((a, R + .0 + t * math.cos(Y.A) - (.04 + max(0, -t * math.sin(Y.A))) * math.tan(Y.A), Y.STRIP + .04)) if t < -.5 else Vector((a, R - .02, Y.STRIP + .04))
            return q
        top = [PT(a, s, dt) for a, s in poly]; bot = [PT(a, s, db) for a, s in poly]
        A.face("roof", [tuple(v) for v in top], tuple(UPN)); A.face("ceil", [tuple(v) for v in bot], tuple(-UPN))
        ar = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
        for k in range(len(poly)):
            k2 = (k + 1) % len(poly)
            da, dq = poly[k2][0] - poly[k][0], poly[k2][1] - poly[k][1]
            n = (Vector((dq, 0, 0)) + DN * (-da)) * (1 if ar > 0 else -1)
            A.face("conc", [tuple(top[k]), tuple(top[k2]), tuple(bot[k2]), tuple(bot[k])], tuple(n))

    def bar(mat, xa, xb, sa, sb, ta, tb):
        obox(A, mat, tuple(ramp_pt((xa + xb) / 2, (sa + sb) / 2, (ta + tb) / 2)), (1, 0, 0), tuple(UPN), tuple(DN), (xb - xa) / 2, (tb - ta) / 2, (sb - sa) / 2)
    s0, s1 = Y.RPARA                                              # 서쪽 턱 (슬래브와 같이 기욺, 중간 끊김)
    for (a, b, d) in ((s0, 8.1, 0.0), (9.1, 13.1, -.06), (13.16, s1, -.06)):
        bar("conc", x0, x0 + .6, a, b, d, .82 + d)
        bar("cap", x0, x0 + .68, a, b - (.5 if b > 16 else 0), .82 + d, 1.0 + d)
        s = a + .5
        while s < b - .9:
            if rng.random() < .75:
                bar("rail", x0 + .18, x0 + .42, s, s + .24, 1.0 + d, 1.0 + d + rng.uniform(1.4, 2.4))
            s += 3.0
    for s in cuts[1:3]:                                            # 금 사이로 드러난 철근 (조각을 이어 줌)
        for k in range(7):
            a = x0 + 1.4 + 1.95 * k + rng.uniform(-.3, .3); t = -rng.uniform(.35, .6)
            tube_path(A, "rebar", [tuple(ramp_pt(a, s - .7, t)), tuple(ramp_pt(a + rng.uniform(-.05, .05), s, t - .03)), tuple(ramp_pt(a, s + .7, t))], .06, seg=5)
    for k in range(9):                                             # 동쪽 부서진 변 철근
        s = 9.8 + 1.65 * k + rng.uniform(0, .8); q = ramp_pt(x1 + .02, s, -rng.uniform(.45, 1.0)); L = rng.uniform(.4, .7)
        tube_path(A, "rebar", [tuple(q - Vector((.55, 0, 0))), tuple(q + Vector((L * .55, rng.uniform(-.1, .15), 0))), tuple(q + Vector((L, rng.uniform(-.4, .4), rng.uniform(-.2, .2))))], .06, seg=5)


def rebars(A, rng):
    used = []
    for _ in range(60):                                            # 남은 지붕의 부서진 변 (서쪽, 경사로 위 공간)
        z = rng.uniform(Y.STRIP + 9.5, Y.RZS - 1.0)
        if len(used) >= 13 or any(abs(z - u) < .7 for u in used):
            continue
        used.append(z); y = rng.uniform(CEIL + 1.0, R - .2); L = rng.uniform(1.4, 2.4); x = Y.BREAK + .87
        tube_path(A, "rebar", [(x, y, z), (x - L * .6, y - .03, z), (x - L, y - rng.uniform(.1, .8), z + rng.uniform(-.25, .25))], .06, seg=5)
    x, z = -25.5, Y.COLZ[1]
    for (dx, dz) in ((-.55, -.55), (.55, -.55), (-.55, .55), (.55, .55), (0, .55)):
        tube_path(A, "rebar", [(x + dx * .9, P + 2.2, z + dz * .9), (x + dx * 1.1, P + 4.05, z + dz * 1.0), (x + dx * 1.7, P + 4.25, z + dz * 1.1)], .06, seg=5)


CHUNKS = []


def chunk(A, rng, x, z, y, r, h, mat="conc"):
    """깨진 덩어리 (밑면 평평). CHUNKS 로 서로·다른 물건과 안 겹치게."""
    if any(math.hypot(x - a, z - b) < (r + q) * 1.2 for a, b, q in CHUNKS):
        return 0
    CHUNKS.append((x, z, r))
    n = rng.randint(5, 7); a0 = rng.uniform(0, 6.28); lo, hi = [], []
    sq = rng.uniform(.6, 1.0); ya = rng.uniform(0, 3.14)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n + rng.uniform(-.2, .2); q = r * rng.uniform(.75, 1.1)
        px, pz = q * math.cos(a), q * math.sin(a) * sq
        dx, dz = px * math.cos(ya) - pz * math.sin(ya), px * math.sin(ya) + pz * math.cos(ya)
        k = rng.uniform(.6, .9)
        lo.append((x + dx, y, z + dz)); hi.append((x + dx * k, y + h * rng.uniform(.75, 1.1), z + dz * k))
    top = (x, y + h * 1.05, z)
    for i in range(n):
        j = (i + 1) % n
        m = (lo[i][0] + lo[j][0] - 2 * x, .2, lo[i][2] + lo[j][2] - 2 * z)
        A.face(mat, [lo[i], lo[j], hi[j]], m); A.face(mat, [lo[i], hi[j], hi[i]], m)
        A.face(mat, [hi[i], hi[j], top], (0, 1, 0))
    return 1


def rubble(A, rng):
    # 경사로 아래 끝 부스러기 비탈 (한 덩어리 높이판)
    x0, x1, z0, z1 = Y.RAMP_X0 + .1, Y.RAMP_X1 - .1, Y.RAMP_END + .04, Y.RAMP_END + Y.WEDGE + .9
    H = Y.RAMP_ENDY - P; nx, nz = 26, 8; g = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            v, u = j / nz, i / nx
            x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * v
            lim = 1.0 - .25 * abs(math.sin(u * 9.0 + 1.3)) * v
            h = H * (1 - v / lim * .98) if v < lim else 0.0
            if 0 < j < nz:
                h *= 1 + rng.uniform(-.09, .09) + .16 * math.sin(u * 23 + v * 7) * math.sin(u * 11 + 2)
                if 0 < i < nx:
                    x += rng.uniform(-.3, .3); z += rng.uniform(-.22, .22)
            if j == 0:
                h = H - .03 - rng.uniform(0, .12)
            row.append((x, P + (max(h, .03) if j < nz else .01), z))
        g.append(row)
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            for t in (([a, b, c], [a, c, d]) if rng.random() < .5 else ([a, b, d], [b, c, d])):
                A.face("conc", t, (0, 1, 0))
        for i, s in ((0, -1), (nx, 1)):
            a, b = g[j][i], g[j + 1][i]
            A.face("conc", [a, b, (b[0], P + .008, b[2]), (a[0], P + .008, a[2])], (s, 0, 0))
    # 쓰러진 기둥: 두 토막
    f = Fr((-34.0, P, -1956.2), 12)
    f.box(A, {"*": "conc", "-y": None}, -4.5, 1.3, -.8, .8, 0, 1.6)
    f2 = Fr(f.p(3.35, 0, 0), 17); f2.box(A, {"*": "conc", "-y": None}, -1.5, 1.3, -.8, .8, 0, 1.6)
    for (v, w) in ((-.5, .4), (.5, .5), (-.45, 1.25), (.4, 1.2)):
        tube_path(A, "rebar", [f.p(-4.52, v, w), f.p(-4.9, v * 1.1, w + .05), f.p(-5.2, v * 1.3, w + .3)], .06, seg=5)
    CHUNKS.extend([(-37.5, -1955.5, 2.2), (-34, -1956.2, 2.6), (-30.5, -1957.0, 2.2), (-25.5, Y.COLZ[1], 1.4), (-25.5, Y.COLZ[0], 1.4),
                   (-12, Y.COLZ[0], 1.4), (-12, Y.COLZ[1], 1.4), (-12, Y.COLZ[2], 1.4)])
    n = 0
    for _ in range(1500):
        if n >= 36:
            break
        q = rng.random()
        if q < .5:
            x, z = rng.uniform(-27, -11), rng.uniform(Y.RAMP_END + Y.WEDGE + 1.5, -1951.2)
        elif q < .75:
            x, z = rng.uniform(-30.1, -28.6), rng.uniform(-1982, -1959)
        else:
            x, z = rng.uniform(-26, -14.5), rng.uniform(-1983, -1977)
        r = rng.uniform(.16, .7)
        if -30.2 < x < -28.5:
            r = min(r, .5)
        n += chunk(A, rng, x, z, P, r, r * rng.uniform(.5, .95))


# ---------------- 철 난간 ----------------
def rail(A, rng, a, b, y, span=3.2, h=2.5, miss=(), bent=(), mids=(.55,)):
    """a·b = (x, z). 기둥 + 손잡이(기둥 위) + 중간대(기둥 사이). miss = 손잡이 없는 칸, bent = 끊겨 처진 칸."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / span)); d = L / n
    f = Fr((a[0], y, a[1]), -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    off = set(miss) | set(bent)
    for i in range(n + 1):
        f.box(A, {"*": "rail", "-y": None}, i * d - .14, i * d + .14, -.14, .14, 0, h - .22)
    i = 0
    while i < n:                                                   # 손잡이는 이어진 칸끼리 한 줄
        if i in off:
            if i in bent:
                tube_path(A, "rail", [f.p(i * d + .16, 0, h - .34), f.p(i * d + d * .5, .14, h - .75), f.p((i + 1) * d - .5, .33, h - 1.5)], .1, seg=6)
            i += 1; continue
        j = i
        while j < n and j not in off:
            f.box(A, "rail", j * d + .14, (j + 1) * d - .14, -.07, .07, h * mids[0] - .07, h * mids[0] + .07); j += 1
        f.box(A, "rail", i * d - .14, j * d + .14, -.12, .12, h - .22, h)
        i = j


def locks(A, rng, f, L, h, cnt):
    """자물쇠: 중간대에 걸림 (안쪽 v < 0)."""
    us = []
    for _ in range(cnt * 8):
        if len(us) >= cnt:
            break
        u = rng.uniform(.35, L - .35)
        if any(abs(u - q) < .31 for q in us):
            continue
        us.append(u)
        w, hh = rng.uniform(.1, .13), rng.uniform(.2, .3); y0 = h * .55 - .07
        f.box(A, rng.choice(("lockA", "lockA", "lockB", "brass")), u - w, u + w, -.17, -.09, y0 - .12 - hh, y0 - .12)
        for s in (-1, 1):
            f.box(A, {"*": "metal", "-y": None}, u + s * w * .6 - .02, u + s * w * .6 + .02, -.15, -.11, y0 - .12, y0 + .16)
        f.box(A, "metal", u - w * .6 - .02, u + w * .6 + .02, -.15, -.11, y0 + .16, y0 + .2)


def roof_rails(A, rng):
    y = R + 1.0; SZT = Y.step_list()[15][1]; h = 2.5
    rail(A, rng, (Y.RX0 + .3, Y.RZN + .3), (Y.SX1 - .3, Y.RZN + .3), y, h=h, miss=(6,), bent=(13,))
    rail(A, rng, (Y.RX0 + .3, Y.RZN + 1.4), (Y.RX0 + .3, Y.STRIP - .5), y, span=2.4, h=h)
    rail(A, rng, (Y.RX1 - .3, SZT + .3), (Y.RX1 - .3, Y.RZS - 1.4), y, h=h, miss=(2,))
    rail(A, rng, (Y.BR + .6, Y.RZS - .3), (Y.RX1 - .3, Y.RZS - .3), y, h=h, bent=(3,))
    rail(A, rng, (Y.BREAK + .9, Y.RZS - .3), (-Y.BR - .4, Y.RZS - .3), y, span=2.6, h=h)
    r, n = Y.BR - .3, 10
    pts = [Vector((r * math.cos(math.pi * i / n), Y.RZS + r * math.sin(math.pi * i / n))) for i in range(n + 1)]
    pts[0].y += .16; pts[n].y += .16
    tn = math.tan(math.pi / n / 2)
    for i in range(n + 1):
        cyl(A, "rail", (pts[i].x, y, pts[i].y), "y", .16, h - .22, seg=8, caps=(False, True))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        dr = (b - a).normalized(); L = (b - a).length
        yaw = -math.degrees(math.atan2(dr.y, dr.x)); f = Fr((a.x, y, a.y), yaw)
        if i == 7:
            continue
        # v 가 안쪽(원 가운데)인지
        inn = Vector((-(a.x + b.x) / 2, 0, Y.RZS - (a.y + b.y) / 2)); s = 1 if f.v.dot(inn) > 0 else -1
        w = .12; k = w * tn                                        # 손잡이: 안쪽은 짧게, 바깥은 길게 (끝이 맞물림)
        q = [f.p(k + .004, s * w, 0), f.p(L - k - .004, s * w, 0), f.p(L + k - .004, -s * w, 0), f.p(-k + .004, -s * w, 0)]
        prism(A, "rail", [(p[0], p[2]) for p in q], lambda a_, b_, t_: (a_, t_, b_), y + h - .22, y + h, (0, 1, 0))
        f.box(A, "rail", .165, L - .165, -.07, .07, h * .55 - .07, h * .55 + .07)
        if 3 <= i <= 6:
            locks(A, rng, Fr((b.x, y, b.y), yaw + 180) if s > 0 else f, L, h, (9, 10, 10, 6)[i - 3])


# ---------------- 계단 ----------------
def stairs(A, rng):
    st = Y.step_list(); SB = 1.5; x0, x1 = Y.SX0 + .04, Y.SX1
    prof = [(Y.SZ0, P)]
    for (za, zb, y) in st:
        prof += [(zb, y), (za, y)]
    prof += [(Y.RZN, R - SB), (st[15][1] + .4, R - SB), (st[7][0] - .4, st[7][2] - SB), (st[7][1], st[7][2] - SB), (st[1][1] - .2, P)]
    prism(A, "conc", prof, lambda a, b, t: (t, b, a), x0, x1, (1, 0, 0))
    for k, (za, zb, y) in enumerate(st):                           # 디딤판 앞코
        if k not in (3, 10):
            box(A, {"*": "cap", "-z": None}, x0 + .25, x1 - .7, y - .16, y - .02, zb, zb + .06)
    xr = x1 - .22; sl = Y.RISE / Y.TREAD

    def post(k, h):
        za, zb, y = st[k]; zc = zb - .45
        box(A, {"*": "rail", "-y": None}, xr - .14, xr + .14, y, y + h, zc - .14, zc + .14)
    for k in (0, 2, 4, 6, 8, 10, 12, 14):
        post(k, 3.1 if k not in (4, 12) else 1.3)

    def hand(k0, k1, w, off, yoff, ext=.3):
        p0 = Vector((xr + off, st[k0][2] + yoff, st[k0][1] - .45)); p1 = Vector((xr + off, st[k1][2] + yoff, st[k1][1] - .45)); d = (p1 - p0).normalized()
        obox(A, "rail", tuple((p0 + p1) / 2), (1, 0, 0), tuple(Vector((1, 0, 0)).cross(d)), tuple(d), w / 2, w / 2, (p1 - p0).length / 2 + ext)
    hand(0, 2, .2, 0, 3.32); hand(8, 10, .2, 0, 3.32)
    hand(0, 2, .14, .215, 1.7); hand(8, 10, .14, .215, 1.7)
    # 끊긴 손잡이가 14번 기둥에서 바깥으로 처짐
    p = Vector((xr, st[14][2] + 3.21, st[14][1] - .45))
    tube_path(A, "rail", [tuple(p + Vector((0, 0, -.2))), tuple(p + Vector((.05, -.02, .35))), tuple(p + Vector((.6, -1.5, 2.2)))], .1, seg=6)
    za, zb, y = st[7]
    rail(A, rng, (xr, zb - .6), (xr, za + .4), y, span=2.0, h=3.4)
    rail(A, rng, (xr, st[15][1] - .6), (xr, Y.RZN + 1.0), R, span=2.8, h=3.5)


# ---------------- 소품 ----------------
def bench_s(A, rng, x0, x1, z, y, yaw=0, wreck=False):
    """등받이 벤치 (남쪽 봄)."""
    h = (x1 - x0) / 2; f = Fr(((x0 + x1) / 2, y, z), yaw)
    for u in (-h + .5, h - .5, 0):
        f.box(A, {"*": "steel", "-y": None}, u - .09, u + .09, -.85, -.68, 0, 2.95)
        f.box(A, {"*": "steel", "-y": None}, u - .09, u + .09, .62, .8, 0, 1.12)
        f.box(A, "steel", u - .09, u + .09, -.68, .62, .96, 1.12)
    miss = rng.sample(range(7), 2 if wreck else 1)
    for k, (a, b) in enumerate(((-.54, -.24), (-.18, .12), (.18, .48), (.54, .84))):
        if k not in miss:
            f.box(A, "wood", -h, h, a, b, 1.12, 1.25)
    for k, (a, b) in enumerate(((1.5, 1.82), (1.98, 2.3), (2.46, 2.78))):
        if k + 4 not in miss:
            f.box(A, "wood", -h, h, -.68, -.57, a, b)


def viewer_body(A, g):
    """두 눈 통 (가운데 = 원점, 앞 = +v)."""
    g.box(A, "viewer", -.5, .5, -.55, .5, -.3, .3)
    g.box(A, {"*": "viewer", "-y": None}, -.44, .44, -.48, .42, .3, .42)
    for s in (-1, 1):
        g.lathe(A, [(.21, .5, "viewer"), (.23, .9, "viewer"), (.24, .92, "viewer"), (.24, 1.3, "viewer"), (.2, 1.3, "viewer"), (.19, 1.2, "dark"), (0, 1.2, None)], (s * .25, 0, 0), axis="v", seg=12)
        g.lathe(A, [(0, -.86, "dark"), (.1, -.86, "dark"), (.15, -.84, "dark"), (.12, -.55, None)], (s * .25, 0, 0), axis="v", seg=10)
        a, b = sorted((s * .5, s * .569)); g.box(A, "steel", a, b, -.1, .1, -.1, .1)


def viewer(A, rng, x, z, yaw, y, pitch=0, down=False):
    """동전 망원경: 받침 → 기둥 → 동전통 → 꺾쇠 → 두 눈 통."""
    f = Fr((x, y, z), yaw)
    f.lathe(A, [(.62, 0, "steel"), (.62, .1, "steel"), (.5, .16, "steel"), (.24, .2, "steel"), (.17, .3, "steel"), (.17, 2.6, "steel"), (.26, 2.68, "steel"), (.26, 2.86, "steel"), (0, 2.86, None)], (0, 0, 0), seg=12)
    if down:
        return
    f.box(A, "viewer", -.34, .34, -.26, .26, 2.86, 3.4)
    f.box(A, {"*": "metal", "-z": "metal"}, -.14, .14, -.33, -.26, 3.0, 3.25)
    f.box(A, "steel", -.67, .67, -.14, .14, 3.4, 3.5)
    for s in (-1, 1):
        a, b = sorted((s * .57, s * .67)); f.box(A, "steel", a, b, -.14, .14, 3.5, 4.35)
    viewer_body(A, Fr(f.p(0, 0, 4.1), yaw, ("u", pitch)))


def dir_table(A, rng):
    """방향 안내판: 콘크리트 받침 + 둥근 돌판 + 놋쇠 고리·눈금."""
    c = (0.0, 0.0, -1957.0); y = R + 2.72
    lathe(A, [(1.3, R, "conc"), (1.3, R + .25, "conc"), (.95, R + .4, "conc"), (.8, R + 2.1, "conc"), (1.2, R + 2.35, "conc"), (1.2, R + 2.4, None)], I3, c, seg=16)
    lathe(A, [(0, R + 2.4, "cap"), (1.95, R + 2.4, "cap"), (2.0, R + 2.46, "cap"), (2.0, R + 2.66, "cap"), (1.94, R + 2.72, "cap"), (0, R + 2.72, None)], I3, c, seg=28)
    lathe(A, [(1.72, y, "brass"), (1.72, y + .06, "brass"), (1.6, y + .06, "brass"), (1.6, y, None)], I3, c, seg=28)
    lathe(A, [(.34, y, "brass"), (.34, y + .06, "brass"), (0, y + .12, None)], I3, c, seg=14)
    for k in range(24):
        if k in (7, 16):
            continue
        a = 2 * math.pi * k / 24; big = k % 6 == 0
        r0, r1, w = (.42, 1.54, .055) if big else ((1.15, 1.54, .03) if k % 3 == 0 else (1.36, 1.54, .02))
        d = (math.cos(a), 0, math.sin(a))
        obox(A, {"*": "brass", "-y": None}, ((r0 + r1) / 2 * d[0], y + .0275, c[2] + (r0 + r1) / 2 * d[2]), d, (0, 1, 0), (-d[2], 0, d[0]), (r1 - r0) / 2, .0275, w)


def shade(A, rng):
    """옥상 철골 그늘막: 기둥 6 + 보 + 살 (몇 개 빠짐·떨어짐)."""
    S = Y.SH; h = S["h"]; xs = (S["x0"], (S["x0"] + S["x1"]) / 2, S["x1"]); w = .25
    for x in xs:
        for z in (S["zn"], S["zs"]):
            box(A, {"*": "steel", "-y": None}, x - .55, x + .55, R, R + .1, z - .55, z + .55)
            box(A, "steel", x - w, x + w, R + .1, R + h, z - w, z + w)
            for a in (-.4, .4):
                for b in (-.4, .4):
                    box(A, {"*": "metal", "-y": None}, x + a - .06, x + a + .06, R + .1, R + .2, z + b - .06, z + b + .06)
    y = R + h
    for z in (S["zn"], S["zs"]):
        box(A, "steel", S["x0"] - .9, S["x1"] + .9, y, y + .5, z - .25, z + .25)
    n = 20
    for i in range(n + 1):
        if i in (3, 4, 10, 11, 16):
            continue
        x = S["x0"] - .6 + (S["x1"] - S["x0"] + 1.2) * i / n
        z1 = S["zn"] + 9.5 if i == 12 else S["zs"] + 1.4           # 12번은 부러짐
        box(A, "shade", x - .09, x + .09, y + .5, y + .95, S["zn"] - .9, z1)
    Fr((10.6, R, -1982.4), 24).box(A, {"*": "shade", "-y": None}, -4.6, 4.6, -.09, .09, 0, .45)        # 바닥에 떨어진 살
    a, b = Vector((24.2, R + .07, -1966.4)), Vector((24.2, y - .2, -1972.5)); d = (b - a).normalized()    # 보에 기댄 살
    obox(A, "shade", tuple((a + b) / 2), (1, 0, 0), tuple(d.cross(Vector((1, 0, 0)))), tuple(d), .09, .12, (b - a).length / 2)


def kiosk(A, rng):
    zs, zi = Y.KZS + .4, Y.KZS - .4
    for (a, b) in ((1.5, 10.5), (13.5, 24.0)):                     # 간판 (글자 없음)
        box(A, {"*": "steel", "-z": None}, a, b, P + 8.95, P + 10.3, zs, zs + .3)
        box(A, {"*": "sign", "-z": None}, a + .15, b - .15, P + 9.1, P + 10.15, zs + .3, zs + .36)
    for c in (Y.COUNTER, Y.COUNTER2):                              # 판매 창 틀 + 셔터 통
        x0, x1, y0, y1 = c[0], c[1], P + c[2], P + c[3]
        for (a, b, q, w) in ((x0, x0 + .15, y0, y1), (x1 - .15, x1, y0, y1), (x0 + .15, x1 - .15, y1 - .15, y1)):
            box(A, "steel", a, b, q, w, zs - .5, zs - .3)
        box(A, "steel", x0 + .15, x1 - .15, y1 - .95, y1 - .15, zi + .02, zs - .52)

    def slats(x0, x1, ytop, ybot, z, bend=None):
        n = max(2, int((ytop - ybot) / .3)); dy = (ytop - ybot) / n; m = 8 if bend else 1
        fz = lambda x, yy: bend(x, yy) if bend else 0.0
        for i in range(n):
            a = ytop - dy * i
            for (ya, yb, za, zb) in ((a, a - dy * .5, z, z + .08), (a - dy * .5, a - dy, z + .08, z)):
                for k in range(m):
                    p, q = x0 + (x1 - x0) * k / m, x0 + (x1 - x0) * (k + 1) / m
                    V4 = [(p, ya, za + fz(p, ya)), (q, ya, za + fz(q, ya)), (q, yb, zb + fz(q, yb)), (p, yb, zb + fz(p, yb))]
                    A.face("shutter", V4, (0, 0, 1)); A.face("shutter", [(v[0], v[1], v[2] - .06) for v in V4], (0, 0, -1))
    c = Y.COUNTER
    slats(c[0] + .16, c[1] - .16, P + c[3] - .16, P + c[2] + 2.6, zs - .42)
    c = Y.COUNTER2; xm, yt = (c[0] + c[1]) / 2 + 1.2, P + c[3] - .16
    slats(c[0] + .16, c[1] - .16, yt, P + c[2] + .9, zs - .42,
          bend=lambda x, yy: .75 * max(0.0, 1 - abs(x - xm) / 3.0) * max(0.0, (yt - 1.0 - yy) / 4.0) ** 1.3)
    for x in (2.6, 6.5, 10.4):                                     # 차양: 꺾쇠 + 찢어진 천
        tube_path(A, "steel", [(x, P + 8.7, zs + .02), (x, P + 8.0, zs + 2.9)], .06, seg=6)
        if x != 6.5:                                              # 가운데는 창이라 벽이 없음
            tube_path(A, "steel", [(x, P + 6.9, zs + .02), (x, P + 8.03, zs + 2.6)], .05, seg=6)
    out = [(2.3, zs + .06), (10.7, zs + .06), (10.7, zs + 3.0)]; xx = 10.7
    while xx > 3.2:
        xx -= rng.uniform(.4, .8); out.append((max(xx, 2.4), zs + rng.choice((3.0, 2.95, 2.6, 2.2))))
    out.append((2.3, zs + 2.9))
    prism(A, "canvas", out, lambda a, b, t: (a, P + 8.8 - (b - zs) * .7 / 2.9 + t, b), 0.0, .05, (0, 1, 0))
    z0, z1, h = Y.DOOR                                            # 문틀 + 바깥으로 열린 문짝
    for (a, b, q, w) in ((z0, z0 + .15, P, P + h), (z1 - .15, z1, P, P + h), (z0 + .15, z1 - .15, P + h - .15, P + h)):
        box(A, {"*": "steel", "-y": None}, -.36, 0, q, w, a, b)
    f = Fr((-.56, P + .06, z1 + .1), 0); r = math.radians(18)
    f.u = Vector((-math.cos(r), 0, math.sin(r))); f.v = Vector((math.sin(r), 0, math.cos(r)))
    f.box(A, "sign", .05, 4.2, -.08, .08, 0, h - .25)
    for s in (-1, 1):
        a, b = sorted((s * .08, s * .14)); f.box(A, "steel", .35, 3.9, a, b, .3, 1.6)
        a, b = sorted((s * .08, s * .22)); f.box(A, "metal", 3.95, 4.07, a, b, 3.6, 4.2)
    for (a, b) in ((3.0, 9.0), (15.0, 22.0)):                      # 북쪽 높은 창: 틀 + 깨진 유리
        y0, y1, zc, m = P + 7.6, P + 9.4, Y.KZN, (a + b) / 2
        for (p, q, u, w) in ((a, a + .14, y0, y1), (b - .14, b, y0, y1), (a + .14, b - .14, y0, y0 + .14), (a + .14, b - .14, y1 - .14, y1), (m - .06, m + .06, y0 + .14, y1 - .14)):
            box(A, "steel", p, q, u, w, zc - .12, zc + .12)
        box(A, "glass", a + .15, m - .07, y0 + .15, y1 - .15, zc - .02, zc + .02)
        pr = [(m + .07, y0 + .15), (b - .15, y0 + .15), (b - .15, y0 + .9), (b - 1.1, y0 + .45), (m + 1.2, y0 + .8), (m + .07, y0 + .5)]
        prism(A, "glass", pr, lambda p, q, t: (p, q, t), zc - .02, zc + .02, (0, 0, 1))
    zw = Y.KZN + .4                                               # 안: 선반·냉동고·상자·등
    rack(A, rng, 14.1, 18.9, P, P + 6.4, zw + .06, zw + 1.9, levels=5, fill=.5)
    rack(A, rng, 19.1, 23.9, P, P + 6.4, zw + .06, zw + 1.9, levels=5, fill=.35)
    x0, x1, a, b = Y.FRIDGE
    box(A, {"*": "metal", "-y": None}, x0 + .1, x1 - .1, P, P + .3, a + .1, b - .1)
    box(A, "lamp", x0, x1, P + .3, P + 2.75, a, b)
    box(A, {"*": "metal", "-y": None}, x0, x1, P + 2.75, P + 2.9, a, b)
    box(A, {"*": "glass", "-y": None}, x0 + .2, (x0 + x1) / 2 + .1, P + 2.9, P + 2.98, a + .2, b - .2)
    for (x, z, s, yaw) in ((2.4, -1983.4, 1.5, 8), (4.8, -1984.0, 1.1, -14), (9.6, -1983.9, 1.6, 4), (12.6, -1978.0, 1.2, 33)):
        ybox(A, {"*": "box", "-y": None}, x, z, yaw, s, P, P + s * .75, s * .85)
    ybox(A, {"*": "box", "-y": None}, 2.45, -1983.45, -12, 1.0, P + 1.125, P + 1.85, .9)
    for (x, z) in ((6.0, -1979.2), (18.0, -1979.2), (-6.0, -1979.2), (6.0, -1966.8), (-6.0, -1966.8), (18.5, -1966.8)):
        box(A, {"*": "metal", "+y": None}, x - 2.0, x + 2.0, CEIL - .2, CEIL, z - .22, z + .22)
        if (x, z) != (-6.0, -1966.8):
            box(A, {"*": "lamp", "+y": None}, x - 1.85, x + 1.85, CEIL - .32, CEIL - .2, z - .1, z + .1)


def vending(A, rng):
    """자판기 2 (앞 = 북쪽). 하나는 유리 깨짐."""
    z0, z1 = Y.VZ
    for k, (x0, x1) in enumerate(Y.VEND):
        f = Fr(((x0 + x1) / 2, P, z0), 180); hw, D = (x1 - x0) / 2, z1 - z0; bd = "vend" if k == 0 else "viewer"; gx = hw - .95
        f.box(A, {"*": "dark", "-y": None}, -hw + .1, hw - .1, -D + .1, -.3, 0, .3)
        f.box(A, bd, -hw, hw, -D, -.25, .3, 7.0)
        for (a, b, c, d) in ((-hw, -hw + .16, .3, 7.0), (hw - .16, hw, .3, 7.0), (-hw + .16, hw - .16, 6.7, 7.0), (-hw + .16, hw - .16, .3, .9), (gx, hw - .16, .9, 6.7)):
            f.box(A, bd, a, b, -.25, 0 if a != gx else -.08, c, d)
        f.box(A, "dark", gx + .15, hw - .3, -.08, -.015, 4.0, 5.3); f.box(A, "metal", gx + .2, hw - .35, -.08, 0, 3.2, 3.6)
        f.box(A, "dark", -hw + .16, gx, -.25, -.06, .9, 1.9)
        f.box(A, "lamp", -hw + .16, gx, -.25, -.185, 1.9, 6.7)
        for r in range(4):
            y = 2.15 + r * 1.12
            f.box(A, "metal", -hw + .18, gx - .02, -.185, -.09, y - .08, y)
            for c in range(6):
                if rng.random() < (.75 if k == 0 else .3):
                    q = f.p(-hw + .4 + c * (gx + hw - .55) / 5.6, -.135, y)
                    cyl(A, rng.choice(("lockB", "brass", "sign")), q, "y", .045, .34, seg=7)
        if k == 0:
            f.box(A, "glass", -hw + .16, gx, -.055, -.03, 1.9, 6.7)
        else:
            pr = [(-hw + .16, 1.9), (gx, 1.9), (gx, 3.4), (gx - .6, 2.5), (-.4, 3.0), (-hw + .7, 2.3), (-hw + .16, 3.8)]
            prism(A, "glass", pr, lambda a, b, t: f.p(a, t, b), -.055, -.03, tuple(f.v))


def board(A, rng):
    """안내 게시판 (남북 양쪽에서 읽음) + 사람 찾는 쪽지."""
    x0, x1, zc = -24.0, -16.0, -1948.3
    for x in (x0, x1 - .5):
        box(A, {"*": "wood", "-y": None}, x, x + .5, P, P + 7.6, zc - .25, zc + .25)
    for (a, b, t) in ((2.5, 2.8, .22), (7.0, 7.3, .22), (2.8, 7.0, .12)):
        box(A, "wood", x0 + .5, x1 - .5, P + a, P + b, zc - t, zc + t)
    prism(A, "shade", [(-1.0, 7.6), (1.0, 7.6), (1.0, 7.68), (0, 8.1), (-1.0, 7.68)], lambda a, b, t: (t, P + b, zc + a), x0 - .5, x1 + .5, (1, 0, 0))
    kinds = [("paper", (0.6, 0.95), (0.7, 1.05)), ("paper", (0.4, 0.6), (0.45, 0.65)), ("photo", (0.55, 0.8), (0.65, 0.9))]
    for s, n in ((-1, 26), (1, 22)):
        scatter_plates(A, rng, n, x0 + .6, x1 - .6, P + 2.9, P + 6.9, zc + s * .12, s, kinds, max_layer=1)


def bins(A, rng):
    for (x, z) in ((-10.5, -1946.0), (31.0, -1944.4)):
        r = .95; prof = [(r - .05, P, "rail")]
        for yy in (.7, 2.3):
            prof += [(r - .02, P + yy - .07, "rail"), (r + .05, P + yy - .03, "rail"), (r + .05, P + yy + .03, "rail"), (r, P + yy + .07, "rail")]
        prof += [(r, P + 3.0, "rail"), (r + .06, P + 3.05, "rail"), (r + .06, P + 3.15, "rail"), (r - .05, P + 3.15, "rail"), (r - .07, P + 1.6, "dark"), (0, P + 1.75, None)]
        lathe(A, prof, I3, (x, 0, z), seg=16)


def build(seed=17, cull=True):
    GOPS.clear(); CHUNKS.clear()
    col = _col("Observatory"); A = Acc("Observatory", ORG); rng = random.Random(seed)
    for fn in (paving, frame_shell, lambda a, r: balcony(a), ramp, rebars, rubble, stairs, roof_rails):
        fn(A, rng)
    for (x0, x1, z, _) in Y.BENCH:
        bench_s(A, rng, x0, x1, z, P, wreck=x0 > 40)
    for (x0, x1, z, _) in Y.RBENCH:
        bench_s(A, rng, x0, x1, z, R)
    for (x, z), yaw, pit in zip(Y.VIEWERS, (-14, 4, 22, -8), (6, 10, -8, 4)):
        viewer(A, rng, x, z, yaw, R, pit, down=(x == 19.0))
    viewer_body(A, Fr((17.0, R + .31, -1963.0), 140))              # 떨어진 망원경 몸통
    for fn in (dir_table, shade, kiosk, vending, board, bins):
        fn(A, rng)
    cu = cull_hidden(A) if cull else 0
    rep = A.finish(col)
    return "삼각형 %d, 가장 큰 것 %d, 숨은 면 지움 %d | %s" % (sum(t for _, t in rep), max(t for _, t in rep), cu, ", ".join("%s %d" % (n[12:], t) for n, t in rep))


def export():
    obs = [o for o in bpy.data.collections["Observatory"].objects if o.type == "MESH"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Observatory.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", use_mesh_modifiers=True,
                             use_triangles=True, add_leaf_bones=False, bake_anim=False)
    C = {}
    for o in obs:
        vs = [v.co for v in o.data.vertices]
        c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]
        C[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    json.dump(C, open(os.path.join(OUT, "Observatory_centers.json"), "w"), indent=1)
    return "내보냄 %d" % len(obs)


VIEWS = {"1_sw": ((-58, 128, -1915), (-2, 110, -1968)), "2_ne": ((62, 132, -2022), (4, 111, -1972)), "3_roof": ((-9, R + 8, -1986), (8, R + 1, -1957)),
         "4_kiosk": ((2, P + 6, -1953), (9, P + 5.5, -1974)), "5_ramp": ((-40, P + 9, -1946), (-20, P + 5, -1972)), "6_view": ((-5, R + 5.5, -1958), (2, R + 3, -1948.5)),
         "7_vend": ((-3, P + 6, -1998), (9, P + 4, -1986)), "8_in": ((1.5, P + 6.5, -1983.5), (20, P + 3, -1977)), "9_stair": ((52, P + 9, -1950), (33, P + 7, -1972))}


def preview(folder):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name in ("Cube", "Light", "Camera")]:
        bpy.data.objects.remove(o)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = True; sh.show_backface_culling = True
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 28; cam.data.clip_end = 2000
    B = lambda p: Vector((-(p[0] - ORG[0]), p[2] - ORG[2], p[1] - ORG[1]))
    for k, (a, b) in VIEWS.items():
        cam.location = B(a); cam.rotation_euler = (B(b) - B(a)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(folder, k + ".png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if "check" in args:
        print("BUILD", build(cull=False))
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read(), globals())
        obs = list(bpy.data.collections["Observatory"].objects)      # 재질로 나뉜 한 덩어리를 합쳐서
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
        print("OVER", check_overlaps(["Observatory"], limit=70))
    print("BUILD", build())
    if "check" in args:
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        print("COPL", check_coplanar(["Observatory"], limit=25))
    if "export" in args:
        print(export())
    if "prev" in args:
        preview(args[args.index("prev") + 1])
