# 경찰서 메시 (2026-12-17, docs/zones/Town_이어서할일.md ⑦-18)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_build.py -- check|export|prev <그림 폴더>
# 수치는 scripts/police_layout.py (상자 모형 = 충돌 과 같은 파일, 벽 = wall_boxes, 계단 = steps). 원점 ORG, 회전 없음. Blender = (−lx, lz, ly).
#   exports/Police.fbx · Police_centers.json → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 도우미 = observatory_build.py 의 `if __name__` 앞까지 exec (Acc·obox·box·prism·cyl·tube_path·Fr·rail·rack·chunk·_runs·fix_tj·cull_hidden·_col).
# 뼈대 = 칸 격자 한 덩어리 (바깥벽은 바깥 반 = ext/band, 안 반 = 회반죽 → 안팎 재질이 갈리고 안쪽 면 없음).
# 재질 이름은 글자만 (배치 Lua 가 name:match("_([%a]+)$") 로 찾음).
import sys, math, random, json, os
sys.path.insert(0, r"D:\god\scripts")
_src = open(r"D:\god\scripts\observatory_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0]
exec(_src, globals())
import police_layout as Y

OUT = r"D:\god\exports"
F1, F2, F3, R, FH, TH, G = Y.F1, Y.F2, Y.F3, Y.R, Y.FH, Y.TH, Y.G
X0, X1, Z0, Z1, IX0, IX1, IZ0, IZ1 = Y.X0, Y.X1, Y.Z0, Y.Z1, Y.IX0, Y.IX1, Y.IZ0, Y.IZ1
ZN, IZN = Y.ZN, Y.IZN                         # 2026-12-17 키움: 북쪽 바깥면 = ZN, Z0 줄 = 남쪽 동·북관 사이 안벽
ORG = (-636.0, F1, -870.0)                    # y = 1층 바닥 → 벽 v 가 층 바닥에서 시작
LOBX = -606.0                                 # 이보다 동쪽 = 로비 (로비 회반죽·돌 바닥) — 남쪽 동(z > Z0)·1~2층(y < F3)만


def lobby_split(ax, t, u0, u1, y0, y1):
    """벽 안쪽 반을 로비/일반 회반죽으로 나눔 → [(u0,u1,y0,y1,코드)]."""
    us = sorted({u0, u1} | {c for c in ((LOBX,) if ax == "x" else (Z0,)) if u0 < c < u1})
    ys = sorted({y0, y1} | ({F3} if y0 < F3 < y1 else set()))
    out = []
    for a, b in zip(us, us[1:]):
        for c, d in zip(ys, ys[1:]):
            m = (a + b) / 2
            x, z = (m, t) if ax == "x" else (t, m)
            out.append((a, b, c, d, LOBC if (x > LOBX and z > Z0 and d <= F3 + 1e-6) else PLC))
    return out
RGB = {"ext": (.60, .60, .58), "band": (.55, .53, .50), "trim": (.75, .74, .72), "plaster": (.82, .80, .76), "lobby": (.84, .82, .76),
       "floor": (.42, .42, .40), "stone": (.30, .29, .28), "tile": (.70, .68, .63), "carpet": (.26, .30, .36), "ceil": (.85, .84, .80),
       "roof": (.45, .45, .44), "conc": (.56, .55, .52), "yard": (.50, .49, .46), "asph": (.20, .20, .21), "walk": (.62, .61, .58),
       "rebar": (.42, .26, .18), "steel": (.34, .33, .31), "metal": (.45, .46, .47), "glass": (.6, .72, .74), "wood": (.45, .34, .24),
       "shutter": (.55, .56, .57), "rail": (.30, .22, .18), "dark": (.10, .10, .11), "sign": (.15, .25, .55), "white": (.92, .92, .9)}
UVSC = {"ext": (20., 16.), "band": (16., 8.), "trim": (10., 10.), "plaster": (16., 16.), "lobby": (16., 16.), "floor": (16., 16.),
        "stone": (16., 16.), "tile": (8., 8.), "carpet": (16., 16.), "ceil": (16., 16.), "roof": (32., 32.), "conc": (9., 9.),
        "yard": (16., 16.), "asph": (16., 16.), "walk": (16., 16.), "rebar": (7., 7.), "steel": (7., 7.), "metal": (6., 6.),
        "wood": (4., 4.), "shutter": (6., 6.), "rail": (4., 4.), "sign": (7., 7.)}
SEE_THROUGH = ("glass",)

# 칸 재질 코드 → (윗면, 옆면, 밑면)
CM = {}
def _c(n, t, s, b):
    CM[len(CM) + 1] = (t, s, b); return len(CM)
EXTC = _c("ext", "trim", "ext", "ext")
BANDC = _c("band", "trim", "band", "band")
TRIMC = _c("trim", "trim", "trim", "trim")
PLC = _c("pl", "trim", "plaster", "plaster")
LOBC = _c("lob", "trim", "lobby", "lobby")
FLC = _c("fl", "floor", "trim", "ceil")
STC = _c("st", "stone", "trim", "ceil")
TLC = _c("tl", "tile", "trim", "ceil")
CPC = _c("cp", "carpet", "trim", "ceil")
ROOFC = _c("roof", "roof", "trim", "ceil")
STEPC = _c("step", "stone", "stone", "ceil")
OSTEPC = _c("ostep", "conc", "conc", "conc")
CONCC = _c("conc", "conc", "conc", "conc")
GFLC = _c("gfl", "conc", "band", "conc")
GINC = _c("gin", "trim", "conc", "conc")
YARDC = _c("yard", "yard", "conc", "conc")
ASPHC = _c("asph", "asph", "conc", "conc")
WALKC = _c("walk", "walk", "trim", "conc")
SIGNBC = _c("signb", "trim", "sign", "trim")          # 동쪽 층 띠 = 파란 띠 (옆면만 sign)
CANOC = _c("cano", "roof", "sign", "ceil")            # 현관 지붕 = 옆면 파란 띠
GROUND_MATS = ("yard", "asph", "walk")


def pshell(AS, skip):
    """GOPS → 경계면만, 면 재질·자리로 Acc 나눔 (땅 / 차고 / 본관)."""
    r4 = lambda v: round(v, 4)
    ax = [np.array(sorted({r4(v) for o in GOPS for v in (o[1 + 2 * k], o[2 + 2 * k])})) for k in range(3)]
    Gd = np.zeros(tuple(len(a) - 1 for a in ax), dtype=np.uint8)
    for o in GOPS:
        sl = tuple(slice(np.searchsorted(ax[k], r4(o[1 + 2 * k])), np.searchsorted(ax[k], r4(o[2 + 2 * k]))) for k in range(3))
        Gd[sl] = o[0]
    names = sorted({m for v in CM.values() for m in v}); mid = {m: i + 1 for i, m in enumerate(names)}
    tab = np.zeros((3, max(CM) + 1), dtype=np.int32)
    for c, t in CM.items():
        for k in range(3):
            tab[k][c] = mid[t[k]]
    Q = np.zeros(tuple(s + 2 for s in Gd.shape), dtype=np.uint8); Q[1:-1, 1:-1, 1:-1] = Gd
    quads = []
    for axis in range(3):
        mv = np.moveaxis(Q, axis, 0)[:, 1:-1, 1:-1]
        oth = [k for k in range(3) if k != axis]
        for p in range(Gd.shape[axis] + 1):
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
        cx = sum(p[0] for p in poly) / len(poly)
        A = AS["ground"] if m in GROUND_MATS else (AS["garage"] if cx < Y.GX1 + 1.5 else AS["main"])
        A.face(m, poly, n)
    GOPS.clear()


_PSH = {}
def planar_uv(mat, bp, n):
    """회반죽은 평면마다 가로 시작·좌우 뒤집기 (벽 무늬 반복 숨김, hospital_main_build.plaster_shift 와 같음)."""
    su, sv = UVSC.get(mat, (4.0, 4.0))
    if abs(n.z) > 0.7:
        return [(c.x / su, c.y / sv) for c in bp]
    t = Vector((-n.y, n.x, 0.0)).normalized()
    off, fl = 0.0, 1
    if mat in ("plaster", "lobby"):
        k = max(range(2), key=lambda i: abs(n[i]))
        key = (k, round(bp[0][k] * 20), n[k] > 0)
        if key not in _PSH:
            r = random.Random(hash(key) & 0xffffffff); _PSH[key] = (r.random(), r.choice((1, -1)))
        off, fl = _PSH[key]
    return [(fl * c.dot(t) / su + off, c.z / sv) for c in bp]


# ---------------- 벽 ----------------
def _home(w):
    if w["name"].startswith("차고"):
        return ((Y.GX0 + Y.GX1) / 2, (Y.GZ0 + Y.GZ1) / 2)
    if w["name"].startswith("머리집"):
        return (-660.0, -886.0)
    return ((X0 + X1) / 2, (ZN + Z1) / 2)


def walls():
    for w in Y.WALLS:
        th, t = w["th"], w["t"]
        outer = w["mat"] in ("ext", "ext1")
        hx, hz = _home(w)
        s = (1 if (hz if w["ax"] == "x" else hx) > t else -1) if outer else 1     # 안쪽 방향
        def put(code, u0, u1, y0, y1, a, b):                                    # a·b = 두께 방향 구간
            if w["ax"] == "x":
                gadd(code, u0, u1, y0, y1, min(a, b), max(a, b))
            else:
                gadd(code, min(a, b), max(a, b), y0, y1, u0, u1)
        for (u0, u1, y0, y1) in Y.wall_boxes(w):
            if outer:
                oc = BANDC if w["mat"] == "ext1" else EXTC
                put(oc, u0, u1, y0, y1, t - s * th / 2, t)
                if w["name"].startswith("차고"):
                    put(GINC, u0, u1, y0, y1, t, t + s * th / 2)
                else:
                    for (a, b, c, d, cd) in lobby_split(w["ax"], t, u0, u1, y0, y1):
                        put(cd, a, b, c, d, t, t + s * th / 2)
                    # 층 사이 띠 (바깥 반, 평평) — 1·2층 사이, 2·3층 사이
                    for fy in (F2, F3):
                        ya, yb = max(y0, fy - 1.4), min(y1, fy + 0.2)
                        if yb > ya + 1e-6 and not w["name"].startswith("머리집"):
                            put(SIGNBC if w["name"].startswith("동벽") else TRIMC, u0, u1, ya, yb, t - s * th / 2, t)
            elif w["name"].startswith("북관 경계벽"):                       # 남쪽 동·북관 사이 (두께 T): 북쪽 반 회반죽, 남쪽 반은 로비 쪽만 로비 회반죽
                put(PLC, u0, u1, y0, y1, t - th / 2, t)
                for (a, b, c, d, cd) in lobby_split("x", Z0 + 1.0, u0, u1, y0, y1):
                    put(cd, a, b, c, d, t, t + th / 2)
            elif w["mat"] == "plasB":                                        # 로비 쪽 반 = 로비 회반죽
                put(PLC, u0, u1, y0, y1, t - th / 2, t); put(LOBC, u0, u1, y0, y1, t, t + th / 2)
            else:
                put(PLC, u0, u1, y0, y1, t - th / 2, t + th / 2)


# ---------------- 슬래브 ----------------
ROOMS = {   # 바닥 윗면 재질 (기본 floor)
    "1층 바닥": [((LOBX, IX1, IZ0, IZ1), STC), ((IX0, -666.0, IZ0, IZ1), TLC), ((-654.0, -630.0, Y.CS, IZ1), TLC), ((-666.0, -642.0, Y.NCS, Z0), TLC)],
    "2층 바닥": [((LOBX, IX1, IZ0, IZ1), STC), ((-666.0, -642.0, Y.CS, IZ1), CPC), ((-630.0, -606.0, IZN, Y.NCN), TLC)],
    "3층 바닥": [((-606.0, IX1, Y.NCS, Z0), TLC)],
}
SLABC = {"floor1": FLC, "floor2": FLC, "roof": ROOFC, "garage": GFLC, "yard": YARDC, "asph": ASPHC, "walk": WALKC, "cano": CANOC, "wallb": LOBC}


def slabs():
    for s in Y.SLABS:
        for (x0, x1, z0, z1) in s["r"]:
            if s["mat"] == "para":
                gadd(EXTC, x0, x1, s["y0"], s["y1"] - 0.3, z0, z1)
                gadd(TRIMC, x0 - (0.1 if x0 <= X0 + 1e-6 else 0), x1 + (0.1 if x1 >= X1 - 1e-6 else 0), s["y1"] - 0.3, s["y1"],
                     z0 - (0.1 if z0 <= ZN + 1e-6 else 0), z1 + (0.1 if z1 >= Z1 - 1e-6 else 0))
                continue
            if s["mat"] == "step":
                code = STEPC if (IX0 - 1e-6 <= x0 and x1 <= IX1 + 1e-6 and IZ0 - 1e-6 <= z0 and z1 <= IZ1 + 1e-6) else OSTEPC
            else:
                code = SLABC[s["mat"]]
            gadd(code, x0, x1, s["y0"], s["y1"], z0, z1)
            for ((a, b, c, d), rc) in ROOMS.get(s["name"], ()):
                p, q, u, v = max(a, x0), min(b, x1), max(c, z0), min(d, z1)
                if q > p + 1e-6 and v > u + 1e-6:
                    gadd(rc, p, q, s["y0"], s["y1"], u, v)
    for s in Y.STAIRS:
        for (p, q, y) in Y.steps(s):
            lo, hi = min(p, q), max(p, q)
            if s["ax"] == "x":
                gadd(STEPC, lo, hi, max(F1, y - 1.5), y, s["w0"], s["w1"])
            else:
                gadd(STEPC, s["w0"], s["w1"], max(F1, y - 1.5), y, lo, hi)
    for e in Y.EXTRA:
        n, k, cx, cy, cz, sx, sy, sz = e[:8]
        if k == "conc":
            gadd(BANDC, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2)


# ---------------- 무너진 지붕판 · 부스러기 ----------------
def ramp(A, rng):
    a = Y.A; ca, sa = math.cos(a), math.sin(a)
    D = Vector((ca, -sa)); N = Vector((sa, ca))                     # (x, y) 비탈 아래 / 면 위
    top0 = Vector((Y.RTOP + .04, R - .04 * sa / ca))
    def pt(s, t):
        return top0 + D * s + N * t
    cuts = [0.0, 9.6, 19.0, Y.RL]
    z0, z1 = Y.RZ0, Y.RZ1
    for i in range(3):
        s0, s1 = cuts[i] + (.06 if i else 0), cuts[i + 1] - (.06 if i < 2 else 0)
        zs = jag(rng, z0, z1, 1.4, 3.0)
        # 앞뒤 끝(금)은 z 를 따라 들쭉날쭉
        e0 = [s0 + (0 if i == 0 else rng.uniform(0, .3)) for _ in zs]
        e1 = [s1 - (0 if i == 2 else rng.uniform(0, .3)) for _ in zs]
        dt = (0.0, -.05, .06)[i]                                     # 마지막 조각: 아래 끝이 3층 바닥과 딱 맞닿던 것 → 0.026 띄움 (부스러기가 가림)
        if i == 0:
            bot0 = None
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            # 한 띠 = 4꼭짓점 판 (윗면·밑면·옆면)
            def P(s, t, z):
                q = pt(s, t); return (q.x, q.y, z)
            sa0, sb0 = e0[j], e0[j + 1]; sa1, sb1 = e1[j], e1[j + 1]
            tt, tb = dt, dt - TH
            if i == 0:                                                  # 윗 끝은 수직으로 잘림 (남은 지붕 속으로 안 들어감)
                top = [P(0, tt, za), P(sa1, tt, za), P(sb1, tt, zb), P(0, tt, zb)]
                cut = (TH) * sa / ca
                bot = [P(cut, tb, za), P(sa1, tb, za), P(sb1, tb, zb), P(cut, tb, zb)]
                bot[0] = (top0.x, top0.y - TH / ca, za); bot[3] = (top0.x, top0.y - TH / ca, zb)
            else:
                top = [P(sa0, tt, za), P(sa1, tt, za), P(sb1, tt, zb), P(sb0, tt, zb)]
                bot = [P(sa0, tb, za), P(sa1, tb, za), P(sb1, tb, zb), P(sb0, tb, zb)]
            A.face("roof", top, (N.x, N.y, 0)); A.face("ceil", bot, (-N.x, -N.y, 0))
            A.face("conc", [top[0], top[3], bot[3], bot[0]], (-D.x, -D.y, 0))   # 위쪽 끝
            A.face("conc", [top[1], bot[1], bot[2], top[2]], (D.x, D.y, 0))     # 아래쪽 끝
            if j == 0:
                A.face("conc", [top[0], top[1], bot[1], bot[0]], (0, 0, -1))
            if j == len(zs) - 2:
                A.face("conc", [top[3], top[2], bot[2], bot[3]], (0, 0, 1))
    for s in cuts[1:3]:                                                 # 금 사이 철근
        for k in range(7):
            z = z0 + 1.5 + 2.3 * k + rng.uniform(-.3, .3); t = -rng.uniform(.35, .6)
            q0, q1, q2 = pt(s - .7, t), pt(s, t - .03), pt(s + .7, t)
            tube_path(A, "rebar", [(q0.x, q0.y, z), (q1.x, q1.y, z + rng.uniform(-.05, .05)), (q2.x, q2.y, z)], .06, seg=5)
    # 부스러기 비탈 (경사로 아래 끝 → 3층 바닥)
    xa, xb = Y.RAMP_END + .02, Y.RAMP_END + Y.WEDGE + .6
    H = Y.RAMP_ENDY - F3; nz, nx = 14, 5; g = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            x, z = xa + (xb - xa) * u, z0 + .1 + (z1 - z0 - .2) * v
            h = H * (1 - u) ** 1.2
            if 0 < i < nx and 0 < j < nz:
                h *= 1 + rng.uniform(-.12, .12); x += rng.uniform(-.12, .12)
            if i == 0:
                h = H - .04 - rng.uniform(0, .1)
            row.append((x, F3 + (max(h, .04) if i < nx else .03), z))
        g.append(row)
    for j in range(nz):
        for i in range(nx):
            a_, b_, c_, d_ = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            A.face("conc", [a_, b_, c_], (0, 1, 0)); A.face("conc", [a_, c_, d_], (0, 1, 0))
    for j, sg in ((0, -1), (nz, 1)):
        for i in range(nx):
            a_, b_ = g[j][i], g[j][i + 1]
            A.face("conc", [a_, b_, (b_[0], F3 + .03, b_[2]), (a_[0], F3 + .03, a_[2])], (0, 0, sg))
    # 지붕 구멍 가장자리 철근 (북·동 변)
    for k in range(12):
        x = Y.RHOLE[0] + 1.2 + 2.0 * k + rng.uniform(-.3, .3)
        if x > Y.RHOLE[1] - .8:
            break
        y = R - rng.uniform(.3, .9); L = rng.uniform(.9, 1.8); zc = Y.RHOLE[2]
        tube_path(A, "rebar", [(x, y, zc - .6), (x, y - .02, zc + L * .6), (x + rng.uniform(-.2, .2), y - rng.uniform(.2, .9), zc + L)], .06, seg=5)


def wheel_ramp(A):
    """휠체어 경사로 (현관 남쪽, 높은 쪽 = 북)."""
    e = next(e for e in Y.EXTRA if e[1] == "wedge")
    _, _, cx, cy, cz, sx, sy, sz = e[:8]
    x0, x1 = cx - sx / 2, cx + sx / 2; y0, y1 = cy - sy / 2, cy + sy / 2; za, zb = cz - sz / 2, cz + sz / 2
    prism(A, {"*": "conc", 0: None, 2: None}, [(za, y0), (zb, y0), (za, y1)], lambda a, b, t: (t, b, a), x0, x1, (1, 0, 0))


# ---------------- 창·문·셔터 (벽 좌표: u = 벽 따라, d = 두께 방향(+ = 세계 +z 또는 +x), y) ----------------
class WF:
    def __init__(s, w):
        s.w = w; s.t = w["t"]; s.x = w["ax"] == "x"
        hx, hz = _home(w)
        s.ins = (1 if (hz if s.x else hx) > s.t else -1) if w["mat"] in ("ext", "ext1") else 0   # 안쪽 d 부호 (바깥벽만)

    def p(s, u, y, d):
        return (u, y, s.t + d) if s.x else (s.t + d, y, u)

    def vec(s, du, dd):
        return (du, 0, dd) if s.x else (dd, 0, du)

    def box(s, A, mats, u0, u1, y0, y1, d0, d1):
        if s.x:
            box(A, mats, u0, u1, y0, y1, s.t + d0, s.t + d1)
        else:
            box(A, mats, s.t + d0, s.t + d1, y0, y1, u0, u1)

    def obox(s, A, mats, u, y, d, au, ad, hl, hy, ht):
        """가로 방향 (au, ad) 로 놓인 판: 길이 반 hl, 높이 반 hy, 두께 반 ht."""
        a = Vector(s.vec(au, ad)).normalized(); b = Vector((0, 1, 0)).cross(a)
        obox(A, mats, s.p(u, y, d), tuple(a), (0, 1, 0), tuple(b), hl, hy, ht)


def nof(f, mat, *keys):
    """벽 구멍 면에 맞닿는 면은 안 만듦. keys: 'u-' 'u+' 'y-' 'y+' 'd-' 'd+'."""
    m = {"*": mat}
    for k in keys:
        ax = {"u": "x" if f.x else "z", "y": "y", "d": "z" if f.x else "x"}[k[0]]
        m[k[1] + ax] = None
    return m


def wframe(A, f, u0, u1, y0, y1, d0, d1, w=.18, mat="metal", mull=True):
    f.box(A, nof(f, mat, "u-", "y-", "y+"), u0, u0 + w, y0, y1, d0, d1); f.box(A, nof(f, mat, "u+", "y-", "y+"), u1 - w, u1, y0, y1, d0, d1)
    f.box(A, nof(f, mat, "y-"), u0 + w, u1 - w, y0, y0 + w, d0, d1); f.box(A, nof(f, mat, "y+"), u0 + w, u1 - w, y1 - w, y1, d0, d1)
    if mull and u1 - u0 > 4.5:
        m = (u0 + u1) / 2; f.box(A, mat, m - w * .35, m + w * .35, y0 + w, y1 - w, d0 + .03, d1 - .03)
        return [(u0 + w, m - w * .35), (m + w * .35, u1 - w)]
    return [(u0 + w, u1 - w)]


def broken_glass(A, rng, f, a, b, y0, y1, d):
    """깨진 유리: 틀 가장자리에 남은 들쭉날쭉한 조각."""
    a, b = a + .07, b - .07
    pts = [(a, y0), (b, y0)]
    yb = y0 + rng.uniform(.4, 1.2); pts.append((b, yb))
    u = b
    while u > a + .5:
        u -= rng.uniform(.4, .9); pts.append((max(u, a), y0 + rng.uniform(.15, 1.0)))
    pts.append((a, y0 + rng.uniform(.6, 1.8)))
    prism(A, "glass", pts, lambda p, q, t: f.p(p, q, d + t), -.02, .02, f.vec(0, 1))
    if rng.random() < .7:                                          # 위 모서리에 걸린 조각
        c = rng.choice((a, b)); sg = 1 if c == a else -1; h = rng.uniform(.6, 1.6)
        prism(A, "glass", [(c, y1), (c + sg * rng.uniform(.5, 1.3), y1), (c, y1 - h)], lambda p, q, t: f.p(p, q, d + t), -.02, .02, f.vec(0, 1))


def window(A, rng, f, u0, u1, y0, y1, st, inner=False):
    th = f.w["th"]; sd = f.ins or 1
    d0, d1 = -.15, .15
    panes = wframe(A, f, u0, u1, y0, y1, d0, d1, mull=st in ("g", "p"))
    w = .18
    for (a, b) in panes:
        if st in ("g", "h", "p") or inner:
            f.box(A, {"*": "glass"}, a, b, y0 + w, y1 - w, -.02, .02)
        elif st == "b":
            broken_glass(A, rng, f, a, b, y0 + w, y1 - w, 0.0)
    if st == "h":                                                   # 높은 창: 바깥 창살
        n = max(2, int((u1 - u0) / .55))
        for k in range(1, n):
            u = u0 + (u1 - u0) * k / n
            f.box(A, nof(f, "steel", "y-", "y+"), u - .05, u + .05, y0, y1, -sd * (th / 2 - .05), -sd * (th / 2 - .15))
    if st == "p":                                                   # 판자 (바깥쪽, 벽 두께 안)
        dd = -sd * (d1 + .03 + .06); hgt = y1 - y0; n = max(3, int(hgt / 1.6))   # 틀 앞 0.03 (예전 th/2−.14 는 0.10~0.25 떠 있었음)
        for k in range(n):
            yc = y0 + .5 + (hgt - 1.0) * k / (n - 1)
            hb = .38                                                # 양 끝 모서리가 틀 세로대 (u0..u0+.18) 위에 얹히게
            ang = math.radians(rng.uniform(-7, 7)); L = (u1 - u0 - .18) / 2 / math.cos(ang) - hb * abs(math.tan(ang))
            ca, sa = math.cos(ang), math.sin(ang)
            # 판은 벽 면 안에서 기욺: u·y 평면에서 돌림
            c = Vector(f.p((u0 + u1) / 2 + rng.uniform(-.03, .03), yc, dd))
            ax = Vector(f.vec(ca, 0)) + Vector((0, sa, 0)); ax.normalize()
            ay = Vector(f.vec(-sa, 0)) * 1 + Vector((0, ca, 0)); ay.normalize()
            az = ax.cross(ay)
            if abs(yc - (y0 + y1) / 2) < hgt / 2 - (L * abs(sa) + hb * ca) - .05 and L > 0:
                obox(A, "wood", tuple(c), tuple(ax), tuple(ay), tuple(az), L, hb, .06)


DOOR_LEAVES = []      # 문짝 자리 (월드 사각형) — 소품 겹침 검사용


def _quad_ok(q, f0, avoid):
    for (y0, y1, q2) in avoid:
        if y1 <= f0 + .1 or y0 >= f0 + 9:
            continue
        if Y._sep(q, q2) < -.01:
            return False
    return True


AVOID = []


def _avoid():
    AVOID.clear()
    for (n, k, x, y, z, sx, sy, sz, rx, ry, rz) in Y.blocks():
        if abs(rx) > 1 or abs(rz) > 1 or k in ("glass",) or sy < .5:
            continue
        AVOID.append((y - sy / 2, y + sy / 2, Y._quad(x, z, sx, sz, ry)))
    for p in Y.PROPS:
        w_, d_, h_ = Y.size(p["k"], p["o"])
        AVOID.append((p["f"], p["f"] + h_, Y._quad(p["x"], p["z"], w_, d_, p["yaw"])))


def leaf(A, rng, f, u0, u1, y0, kind, h):
    """문짝 하나 (거의 다 열려 벽에 기댄 모양). 경첩 끝·쪽을 소품·벽과 안 겹치게 고름."""
    th = f.w["th"]; L = u1 - u0
    mats = {"wood": "wood", "steel": "metal", "vault": "metal", "glass": "metal", "bars": "steel", "cage": "steel"}[kind]
    tk = .5 if kind == "vault" else .2
    best = None
    for ang in (12, 30, 55):
        for (hu, e) in ((u0, 1), (u1, -1)):
            for sd in ((f.ins, -f.ins) if f.ins else (1, -1)):
                a = math.radians(ang)
                hd = sd * (th / 2 + .08)
                dirv = (-e * math.cos(a), sd * math.sin(a))                 # 경첩에서 문짝 끝 쪽 (u, d)
                cu, cd = hu + dirv[0] * L / 2 + sd * 0 , hd + dirv[1] * L / 2 + sd * tk / 2 * math.cos(a)
                wx, wz = f.p(cu, 0, cd)[0], f.p(cu, 0, cd)[2]
                v = f.vec(*dirv); yaw = -math.degrees(math.atan2(v[2], v[0]))
                q = Y._quad(wx, wz, L - .1, tk + .1, yaw)
                if _quad_ok(q, y0, AVOID):
                    best = (hu, e, sd, a, hd, dirv, cu, cd, yaw, q); break
            if best: break
        if best: break
    if not best:
        return 0
    hu, e, sd, a, hd, dirv, cu, cd, yaw, q = best
    AVOID.append((y0, y0 + h, q)); DOOR_LEAVES.append((y0, q))
    au, ad = dirv
    hl, hy = L / 2 - .05, h / 2 - .08
    c = (cu, y0 + .06 + hy, cd)
    if kind in ("bars", "cage"):                                        # 창살 문: 틀 + 세로살
        for (pu, pyy) in ((-hl + .06, None), (hl - .06, None)):
            f.obox(A, "steel", cu + au * pu, c[1], cd + ad * pu, au, ad, .06, hy, .06)
        nu, nd = -ad * .12, au * .12
        for yy in (-hy + .08, hy - .08, -hy + 3.2):
            f.obox(A, "steel", cu + nu, c[1] + yy, cd + nd, au, ad, hl, .07, .05)
        n = int(2 * hl / .45)
        for k in range(1, n):
            pu = -hl + 2 * hl * k / n
            f.obox(A, "steel", cu + au * pu, c[1], cd + ad * pu, au, ad, .04, hy, .04)
        return 1
    if kind == "glass":
        for (p0, p1, q0, q1) in ((-hl, -hl + .2, -hy, hy), (hl - .2, hl, -hy, hy), (-hl + .2, hl - .2, -hy, -hy + 1.0), (-hl + .2, hl - .2, hy - .2, hy)):
            pu, py = (p0 + p1) / 2, (q0 + q1) / 2
            f.obox(A, "metal", cu + au * pu, c[1] + py, cd + ad * pu, au, ad, (p1 - p0) / 2, (q1 - q0) / 2, .1)
        if rng.random() < .5:
            f.obox(A, "glass", cu, c[1] + .4, cd, au, ad, hl - .2, hy - .6, .02)
        return 1
    f.obox(A, mats, cu, c[1], cd, au, ad, hl, hy, tk / 2)
    # 손잡이
    pu = hl - .5
    for s2 in (-1, 1):
        nx, nz = -ad, au                                                # 문짝 면 법선 (u, d)
        f.obox(A, "steel", cu + au * pu + nx * s2 * (tk / 2 + .08), c[1] - .5, cd + ad * pu + nz * s2 * (tk / 2 + .08), au, ad, .08, .1, .08)
    return 1


def door(A, rng, f, u0, u1, y0, y1, o):
    th = f.w["th"]
    jw = .15
    f.box(A, nof(f, "trim", "u-", "y-", "y+"), u0, u0 + jw, y0, y1, -th / 2, th / 2); f.box(A, nof(f, "trim", "u+", "y-", "y+"), u1 - jw, u1, y0, y1, -th / 2, th / 2)
    f.box(A, nof(f, "trim", "y+"), u0 + jw, u1 - jw, y1 - jw, y1, -th / 2, th / 2)
    k = o.get("leaf")
    if not k:
        return 0
    h = y1 - y0 - jw
    if k == "glass2":
        m = (u0 + u1) / 2
        return leaf(A, rng, f, u0 + jw, m, y0, "glass", h) + leaf(A, rng, f, m, u1 - jw, y0, "glass", h)
    return leaf(A, rng, f, u0 + jw, u1 - jw, y0, k, h)


def shutter(A, rng, f, u0, u1, y0, y1, st):
    """차고 셔터. 통은 안쪽 위."""
    th = f.w["th"]; sd = f.ins
    f.box(A, nof(f, "metal", "d-" if sd > 0 else "d+"), u0 - .3, u1 + .3, y1, y1 + 1.3, sd * th / 2, sd * (th / 2 + 1.3))
    for (a, b, k) in ((u0, u0 + .2, "u-"), (u1 - .2, u1, "u+")):          # 레일
        f.box(A, nof(f, "steel", k, "y-", "y+"), a, b, y0, y1, -.2, .2)
    if st == "open":
        return
    yb = y0 if st == "shut" else y0 + 6.4
    n = int((y1 - yb) / .32); dy = (y1 - yb) / n
    for i in range(n):
        ya = y1 - dy * i; m = 8 if st == "torn" else 1
        for k in range(m):
            p, q = u0 + .2 + (u1 - u0 - .4) * k / m, u0 + .2 + (u1 - u0 - .4) * (k + 1) / m
            def bend(u, yy):
                if st != "torn":
                    return 0.0
                return -sd * .9 * max(0, 1 - abs(u - (u0 + u1) / 2 - 1.5) / 3.5) * max(0, (yb + 3.0 - yy) / 3.0) ** 1.4
            for (y_a, y_b, da, db) in ((ya, ya - dy * .5, 0, .07), (ya - dy * .5, ya - dy, .07, 0)):
                V4 = [f.p(p, y_a, da + bend(p, y_a)), f.p(q, y_a, da + bend(q, y_a)), f.p(q, y_b, db + bend(q, y_b)), f.p(p, y_b, db + bend(p, y_b))]
                A.face("shutter", V4, f.vec(0, -sd)); A.face("shutter", [(v[0] + (0 if f.x else .05 * sd), v[1], v[2] + (.05 * sd if f.x else 0)) for v in V4], f.vec(0, sd))


def openings(AS, rng):
    _avoid(); DOOR_LEAVES.clear()
    n = {"win": 0, "door": 0, "leaf": 0, "bay": 0}
    for w in Y.WALLS:
        f = WF(w); A = AS["garage"] if w["name"].startswith("차고") else AS["main"]
        for (u0, u1, y0, y1, k, o) in w["ops"]:
            if k == "win":
                window(A, rng, f, u0, u1, y0, y1, o["st"], inner=o.get("inner")); n["win"] += 1
            elif k == "door":
                n["leaf"] += door(A, rng, f, u0, u1, y0, y1, o); n["door"] += 1
            elif k == "bay":
                shutter(A, rng, f, u0, u1, y0, y1, o["st"]); n["bay"] += 1
    return n


# ---------------- 창살·난간·울타리 ----------------
def bars_row(A, x0, x1, y0, y1, z, step=.5, r=.06, skip=()):
    n = max(1, int((x1 - x0) / step))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        if any(abs(x - q) < .4 + r + .02 for q in skip):
            continue
        box(A, {"*": "steel", "-y": None}, x - r, x + r, y0, y1, z - r, z + r)


def cell_bars(A):
    for q in Y.BARS:
        z = q["t"]; y0, y1 = q["y0"], q["y1"]
        u = q["a0"]; cs = 1 if z < -870 else -1                        # 복도 쪽
        fz = (z + cs * .06, z + cs * .2); sk = q.get("posts", ())
        for (d0, d1, st) in sorted(q["doors"]) + [(q["a1"], q["a1"], None)]:
            if d0 > u + .2:
                bars_row(A, u + .1, d0 - .1, y0, y1, z, skip=sk)
                for yy in (y0 + .05, y0 + 4.5, y1 - .12):
                    box(A, {"*": "steel", "-y": None} if yy < y0 + .1 else "steel", u, d0, yy - .07 if yy > y0 + .1 else y0, yy + .07, *fz)   # 바닥에 놓인 밑 가로대는 밑면 없음
            if st:
                bars_row(A, d0 + .1, d1 - .1, y0 + 9.0, y1, z)
                box(A, "steel", d0, d1, y0 + 8.9, y0 + 9.1, *fz); box(A, "steel", d0, d1, y1 - .19, y1 - .05, *fz)
                if st == "shut":
                    bars_row(A, d0 + .2, d1 - .2, y0 + .1, y0 + 8.8, z, r=.05)
                    for yy in (y0 + .2, y0 + 4.5, y0 + 8.75):
                        box(A, "steel", d0 + .1, d1 - .1, yy - .07, yy + .07, *fz)
                else:                                                   # 열린 창살문 (복도 쪽으로 열림)
                    sg = 1 if z > -870 else -1
                    sd = -sg
                    f = WF(dict(t=z, ax="x", mat="plas", name="x", th=.3))
                    a = math.radians(85); L = d1 - d0 - .2   # ④: 70° 는 문틈 2.8 이라 길찾기(반지름 1.5)가 감방에 못 들어감
                    # 복도 쪽으로 열림. 앞 문짝(DOOR_LEAVES)과 겹치면 감방 안쪽으로 (④: 유치장 동벽 문짝 14 ~ 동쪽 감방 문.
                    #   서쪽 경첩으로 돌리면 문짝 14 와 틈 1.9 라 감방에 못 들어감)
                    for s2 in (sd, -sd):
                        hu0, au, ad = d1 - .1, -math.cos(a), s2 * math.sin(a)
                        cu, cd = hu0 + au * L / 2, ad * L / 2 + s2 * .15
                        qg = Y._quad(cu, z + cd, L, .4, -math.degrees(math.atan2(ad, au)))
                        if all(Y._sep(qg, q2) >= -.01 for (yq, q2) in DOOR_LEAVES if abs(yq - y0) < 1):
                            break
                    hy = 4.4
                    for pu in (-L / 2 + .06, L / 2 - .06):
                        f.obox(A, "steel", cu + au * pu, y0 + .1 + hy, cd + ad * pu, au, ad, .06, hy, .06)
                    k12 = .12 if -ad * au > 0 else -.12                     # 가로대는 경첩(옆 창살) 반대쪽 면에 (85° 면 남쪽 문이 옆 창살 가로대에 닿음)
                    nu, nd = -ad * k12, au * k12
                    for yy in (-hy + .1, hy - .1, 0):
                        f.obox(A, "steel", cu + nu, y0 + .1 + hy + yy, cd + nd, au, ad, L / 2, .07, .05)
                    m = int(L / .45)
                    for kk in range(1, m):
                        pu = -L / 2 + L * kk / m
                        f.obox(A, "steel", cu + au * pu, y0 + .1 + hy, cd + ad * pu, au, ad, .04, hy, .04)
                    if s2 != sd:                                            # 안쪽으로 연 문: 감방 쪽에는 창살 가로대가 없어 문이 뜸 (틈 0.1) → 짧은 가로대 토막으로 이음
                        fz2 = tuple(sorted((z - cs * .06, z - cs * .2)))
                        for yy in (y0 + .05, y0 + 4.5, y1 - .12):
                            box(A, {"*": "steel", "-y": None} if yy < y0 + .1 else "steel", d1, d1 + .5, yy - .07 if yy > y0 + .1 else y0, yy + .07, *fz2)
                    DOOR_LEAVES.append((y0, Y._quad(cu, z + cd, L, .4, -math.degrees(math.atan2(ad, au)))))
            u = d1


def palisade(A, a, b, y0, h, posts=8.0, pick=.42):
    """철 울타리: 기둥 + 가로대 2 + 세로살 (끝 뾰족)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    f = Fr((a[0], y0, a[1]), -math.degrees(math.atan2(dz, dx)))
    n = max(1, round(L / posts))
    us = [min(max(L * i / n, .2), L - .2) for i in range(n + 1)]
    for u in us:
        f.box(A, {"*": "steel", "-y": None}, u - .17, u + .17, -.17, .17, 0, h)
    for a, b in zip(us, us[1:]):
        for yy in (.8, h - 1.0):
            f.box(A, "steel", a + .17, b - .17, .05, .15, yy, yy + .2)
    m = int(L / pick)
    for k in range(1, m):
        u = L * k / m
        if min(abs(u - L * i / n) for i in range(n + 1)) < .3:
            continue
        f.box(A, {"*": "steel", "-y": None, "+y": None}, u - .05, u + .05, -.05, .05, .1, h - .45)
        prism(A, {"*": "steel", 0: None}, [(-.05, h - .45), (.05, h - .45), (0, h - .1)], lambda p, q, t: f.p(u + p, t, q), -.05, .05, tuple(f.v))


def yard(A, rng):
    P = Y.PAV
    for (x0, z0, x1, z1) in Y.FENCE:
        palisade(A, (x0, z0), (x1, z1), P, 8.9)
    palisade(A, (-735.0, Y.Z1 - 1.2), (-719.0, Y.Z1 - 1.2), P + .3, 8.2, posts=16.0)     # 열린 미닫이 정문
    for x in (-735.0, -719.0):
        box(A, "metal", x - .2, x + .2, P, P + .3, Y.Z1 - 1.35, Y.Z1 - 1.05)
    K = Y.KEN
    for x in K["x"]:                                                      # 견사 칸막이 (창살 판)
        box(A, {"*": "steel", "-y": None}, x - .12, x + .12, P, P + K["h"], K["z0"], K["z0"] + .24)
        box(A, {"*": "steel", "-y": None}, x - .12, x + .12, P, P + K["h"], K["z1"] - .24, K["z1"])
        for yy in (.1, K["h"] - .2):
            box(A, "steel", x - .1, x + .1, P + yy, P + yy + .15, K["z0"] + .24, K["z1"] - .24)
        n = int((K["z1"] - K["z0"]) / .5)
        for k in range(1, n):
            z = K["z0"] + (K["z1"] - K["z0"]) * k / n
            box(A, {"*": "steel", "-y": None, "+y": None}, x - .04, x + .04, P + .25, P + K["h"] - .2, z - .04, z + .04)
    for i in range(3):
        x0, x1 = K["x"][i] + .15, K["x"][i + 1] - .15
        segs = [(x0, x0 + 4.4)] + ([(x0 + 4.4, x1)] if i == 1 else [])
        for (a, b) in segs:
            z = K["z1"] - .15
            bars_row(A, a + .1, b - .1, P + .2, P + K["h"] - .2, z, step=.45, r=.04)
            for yy in (.05, K["h"] - .2):
                box(A, "steel", a, b, P + yy, P + yy + .15, z + .04, z + .14)
        if i != 1:                                                       # 열린 칸 문 (밖으로 열림)
            f = Fr((x0 + 4.4, P, K["z1"]), -70 if i == 0 else -110)
            f.box(A, "steel", .3, x1 - x0 - 4.6, .05, .15, .1, K["h"] - .3)
            c = f.p((x1 - x0 - 4.3) / 2, .1, 0)
            DOOR_LEAVES.append((P, Y._quad(c[0], c[2], x1 - x0 - 4.9, .3, -70 if i == 0 else -110)))
    a, b = K["x"][0] - .5, K["x"][-1] + .5
    corrugated(A, "shutter", Vector((a, P + K["h"] + .25, K["z0"])), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)),
               0, b - a, 0, K["z1"] + .8 - K["z0"], P=.8, d=.12, t=.04, edge_mat="shutter")


def rails(A, rng):
    for (x0, z0, x1, z1, y) in Y.RAILS:
        rail(A, rng, (x0, z0), (x1, z1), y, span=3.0, h=3.4)
    # 중앙 계단 손잡이 (z −888.8)
    for s in Y.STAIRS[:2]:
        st = Y.steps(s); z = -888.8
        for k in (0, 4, 8):
            p, q, yy = st[k]; xc = (p + q) / 2
            box(A, {"*": "rail", "-y": None}, xc - .1, xc + .1, yy, yy + 2.95, z - .1, z + .1)
        a0 = Vector(((st[0][0] + st[0][1]) / 2, st[0][2] + 3.2, z)); a1 = Vector(((st[-1][0] + st[-1][1]) / 2, st[-1][2] + 3.2, z))
        d = (a1 - a0).normalized()
        obox(A, "rail", tuple((a0 + a1) / 2), tuple(d), tuple(Vector((0, 0, 1)).cross(d)), (0, 0, 1), (a1 - a0).length / 2 + .3, .1, .12)
    rail(A, rng, (-589.55, -888.8), (-586.65, -888.8), F1 + 8, span=3.2, h=3.4)
    for e in Y.EXTRA:
        if e[1] != "rail":
            continue
        n, k, cx, cy, cz, sx, sy, sz = e[:8]
        y0 = cy - sy / 2
        if sx > sz:
            rail(A, rng, (cx - sx / 2 + .3, cz), (cx + sx / 2 - .3, cz), y0, span=2.6, h=sy - .1)
        else:
            rail(A, rng, (cx, cz - sz / 2 + .3), (cx, cz + sz / 2 - .3), y0, span=3.0, h=sy - .1)


def build(seed=18, cull=True):
    GOPS.clear(); CHUNKS.clear(); _PSH.clear()
    col = _col("Police"); rng = random.Random(seed)
    AS = {k: Acc("Police" + k.capitalize(), ORG) for k in ("main", "garage", "ground")}
    walls(); slabs()
    pshell(AS, G - 0.6)
    if not cull:                                                        # 검사: 종류별로 따로 (겹침 목록에 이름이 남게)
        for k in ("Xramp", "Xops", "Xbars", "Xrails", "Xfence"):
            AS[k] = Acc("Police" + k, ORG)
    X = (lambda k, d: AS[k] if k in AS else AS[d])
    ramp(X("Xramp", "main"), rng); wheel_ramp(AS["ground"])
    op = openings({"main": X("Xops", "main"), "garage": X("Xops", "garage")}, rng); cell_bars(X("Xbars", "main")); rails(X("Xrails", "main"), rng); yard(X("Xfence", "garage"), rng)
    exec(open(r"D:\god\scripts\police_props.py", encoding="utf-8").read(), globals())   # 소품 (난수 따로 seed+100)
    pr = props(AS, seed, cull)
    print("PROPS", pr)
    for w_ in PP_WARN[:int(os.environ.get("PPW", "15"))]:
        print("  PPWARN", w_)
    for w_ in PP_OVER[:int(os.environ.get("PPW", "15"))]:
        print("  PPOVER", w_)
    cu = sum(cull_hidden(A) for A in AS.values()) if cull else 0
    rep = []
    for A in AS.values():
        rep += A.finish(col)
    return "삼각형 %d, 가장 큰 것 %d, 숨은 면 지움 %d, 구멍 %s | %s" % (sum(t for _, t in rep), max(t for _, t in rep), cu, op, ", ".join("%s %d" % (n[6:], t) for n, t in rep))


def export():
    obs = [o for o in bpy.data.collections["Police"].objects if o.type == "MESH"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Police.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", use_mesh_modifiers=True,
                             use_triangles=True, add_leaf_bones=False, bake_anim=False)
    C = {}
    for o in obs:
        vs = [v.co for v in o.data.vertices]
        c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]
        C[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    json.dump(C, open(os.path.join(OUT, "Police_centers.json"), "w"), indent=1)
    json.dump([dict(y=y, quad=[[round(a, 3), round(b, 3)] for a, b in q]) for y, q in DOOR_LEAVES], open(os.path.join(OUT, "Police_leaves.json"), "w"), indent=0)
    return "내보냄 %d" % len(obs)


VIEWS = {"1_ne": ((-520, 60, -960), (-620, 12, -875)), "2_sw": ((-760, 70, -790), (-660, 15, -870)), "3_se": ((-520, 45, -790), (-620, 15, -860)),
         "4_nw": ((-800, 55, -950), (-700, 12, -870)), "5_roof": ((-620, R + 30, -840), (-670, R, -870)), "6_lobby": ((-574, F1 + 9, -846), (-600, F1 + 5, -880)),
         "7_corr2": ((-604, F2 + 6, -870), (-690, F2 + 3, -870)), "8_ramp": ((-668, F3 + 9, -846), (-695, F3 + 6, -856)), "10_hole": ((-668, R + 16, -858), (-684, R - 6, -853)), "9_cells": ((-667, F1 + 9, -870), (-700, F1 + 3, -887)),
         "11_north": ((-560, 70, -1010), (-640, 20, -930)), "12_annex1": ((-575, F1 + 6, -919.5), (-690, F1 + 4, -919.5)), "13_corr3": ((-574, F3 + 6, -870), (-690, F3 + 3, -870)),
         "14_porch": ((-540, 12, -935), (-571, 6, -920)), "15_annex3": ((-604, F3 + 8, -938), (-690, F3 + 3, -930)), "16_nw": ((-740, 20, -935), (-702, 6, -919)),
         "17_letters": ((-538, 15, -862), (-558, 14.4, -870)), "18_sign": ((-462, 7, -878), (-478.6, 3.5, -892)), "19_detect2": ((-608, F2 + 8, -846), (-630, F2 + 2, -856)),
         "20_evidence": ((-632, F1 + 9, -877), (-648, F1 + 2, -890)), "21_locker": ((-632, F1 + 9, -845), (-648, F1 + 2, -858)), "22_situation": ((-608, F2 + 8, -877), (-622, F2 + 2, -892)),
         "23_hall3": ((-636, F3 + 9, -927), (-680, F3 + 2, -936)), "24_garage": ((-745, 9, -862), (-780, 2, -885)), "25_front": ((-500, 30, -870), (-575, 12, -880))}


def preview(folder):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name in ("Cube", "Light", "Camera")]:
        bpy.data.objects.remove(o)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = os.environ.get("NOSHADOW") is None; sh.show_backface_culling = True
    sc.render.resolution_x, sc.render.resolution_y = 1200, 700
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 24; cam.data.clip_end = 2000
    B = lambda p: Vector((-(p[0] - ORG[0]), p[2] - ORG[2], p[1] - ORG[1]))
    for k, (a, b) in VIEWS.items():
        cam.location = B(a); cam.rotation_euler = (B(b) - B(a)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(folder, k + ".png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if "check" in args:
        print("BUILD", build(cull=False))
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read(), globals())
        obs = [o for o in bpy.data.collections["Police"].objects if not o.name.startswith("PoliceX")]
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
        print("OVER", check_overlaps(["Police"], limit=int(os.environ.get("OVL", "70"))))
    print("BUILD", build())
    if "check" in args:
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        print("COPL", check_coplanar(["Police"], limit=int(os.environ.get("OVL", "25"))))
    if "export" in args:
        print(export())
    if "prev" in args:
        preview(args[args.index("prev") + 1])
