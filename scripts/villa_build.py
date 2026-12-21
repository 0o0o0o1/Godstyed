# 빌라 2동 + 놀이터 메시 (2026-12-21, docs/zones/Town_이어서할일.md ⑦-25)
# 실행: D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/villa_build.py -- check|export|prev <그림 폴더>
#   check = 겹침(종류별 + 자리 장부) · 같은 면 · 밟는 면 높이,  export = exports/Villa.fbx + Villa_centers.json,  prev = 미리보기 (VIEW=1_n,2_sw 로 골라 찍기)
# 수치는 scripts/villa_layout.py 하나. ROWS = Studio 에 세운 상자 789 (exports/town2_villa.lua 와 같은지 시작할 때 대조).
#   원점 ORG (−182, 104.5, −2003), 회전 없음. 로컬 = 월드 − 원점, Blender = (−lx, lz, ly). MeshPart CFrame = 원점CF * CFrame.new(centers).
#   칸 격자는 x < −182 = VillaFrameW (서쪽 동·담 서쪽), 나머지 VillaFrameE.
# 도우미 = parking_build.py 의 `if __name__` 앞까지 exec (Acc·obox·box·cyl·tube_path·pshell·fix_tj·cull_hidden·chunk·preview …).
# 짓는 법: 돌리지 않은 벽돌·미장·바닥·계단·포장 상자 = 칸 격자 한 덩어리 (창틀·문틀도 칸으로 → 겹침 0).
#   벽돌 벽 안쪽 면은 건물 속(외벽 1 안쪽)이면 미장으로 바꿈. 벽돌 UV 는 월드 높이에 줄 맞춤(가로만 평면마다 밀기).
#   무너진 곳: 동쪽 동 GONE 바닥 끝·서쪽 동 3층 구멍 = 들쭉날쭉 홈 + 철근, 무너진 벽 구멍 = 벽돌 이빨 (0.8 줄마다).
#   나머지(유리·난간·가구·놀이기구·정자·잔해·물탱크 …)는 상자 모형 줄마다 그 상자 안에.
# 재질 이름은 글자만 (배치 Lua 가 name:match("_([%a]+)$") 로 찾음).
import sys, math, random, json, os, re
sys.path.insert(0, r"D:\god\scripts")
_src = open(r"D:\god\scripts\parking_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0]
exec(_src, globals())
import villa_layout as Y
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

# ---------------- 수치 (layout 그대로, 벽 호출은 기록) ----------------
WREC = []
_wall = Y.Bld.wall
def _rec(s, name, kind, ax, t0, t1, a0, a1, y0, y1, ops=(), glass=(), mir=False):
    WREC.append((s.nm, s.x, s.z, name, kind, ax, t0, t1, a0, a1, y0, y1, list(ops), list(glass), mir))
    return _wall(s, name, kind, ax, t0, t1, a0, a1, y0, y1, ops, glass, mir)
Y.Bld.wall = _rec
ROWS = [tuple(r) for r in Y.build()]
Y.Bld.wall = _wall

G, W, D, T, FL, R, FH, ST = Y.G, Y.W, Y.D, Y.T, Y.FL, Y.R, Y.FH, Y.ST
C0, C1, CV, FLV, PAVE, PH, DH = Y.C0, Y.C1, Y.CV, Y.FLV, Y.PAVE, Y.PH, Y.DH
ORG = (-182.0, G, -2003.0)
BLD = {"서쪽 동": Y.WEST, "동쪽 동": Y.EAST}
EXT = lambda r: (r[2] - r[5] / 2, r[2] + r[5] / 2, r[3] - r[6] / 2, r[3] + r[6] / 2, r[4] - r[7] / 2, r[4] + r[7] / 2)
ROT = lambda r: abs(r[8]) + abs(r[9]) + abs(r[10]) > .01


def same_as_studio():
    src = open(r"D:\god\exports\town2_villa.lua", encoding="utf-8").read()
    got = re.findall(r'^\{"([^"]+)","([^"]+)",([-\d.,]+)\}', src, re.M)
    assert len(got) == len(ROWS), "줄 수 %d / %d" % (len(got), len(ROWS))
    for g, r in zip(got, ROWS):
        assert g[0] == r[0] and g[1] == r[1] and all(abs(float(a) - b) < .0011 for a, b in zip(g[2].split(","), r[2:])), (g, r)
    return len(got)


RGB = {"brick": (.50, .24, .18), "plaster": (.80, .77, .70), "cap": (.62, .60, .56), "floor": (.70, .55, .30), "ceil": (.84, .82, .77), "conc": (.58, .57, .54),
       "tile": (.66, .64, .60), "step": (.60, .59, .56), "roof": (.30, .45, .33), "pave": (.50, .49, .46), "sand": (.66, .58, .44), "frame": (.72, .73, .72),
       "door": (.38, .30, .24), "glass": (.62, .74, .74), "rail": (.22, .30, .26), "steel": (.36, .33, .30), "rebar": (.42, .24, .16), "wood": (.48, .36, .24),
       "furn": (.55, .44, .32), "cloth": (.55, .50, .44), "metal": (.55, .56, .57), "tank": (.42, .58, .66), "sheet": (.42, .48, .52), "rubble": (.52, .40, .34),
       "soil": (.25, .20, .15), "onggi": (.32, .22, .16), "giwa": (.24, .25, .27), "playred": (.72, .22, .18), "playblue": (.20, .38, .62),
       "playyellow": (.86, .70, .18), "dark": (.09, .09, .10), "white": (.86, .85, .80)}
UVSC = {"brick": (8., 8.), "plaster": (10., 10.), "cap": (8., 8.), "floor": (12., 12.), "ceil": (14., 14.), "conc": (9., 9.), "tile": (8., 8.), "step": (8., 8.),
        "roof": (32., 32.), "pave": (16., 16.), "sand": (10., 10.), "rubble": (9., 9.), "frame": (4., 4.), "door": (6., 6.), "steel": (6., 6.), "metal": (6., 6.),
        "rail": (4., 4.), "rebar": (7., 7.), "wood": (4., 4.), "furn": (6., 6.), "tank": (8., 8.), "sheet": (8., 8.), "giwa": (8., 8.), "soil": (6., 6.)}
PANEL = {}
SEE_THROUGH = ("glass",)
CM.clear()
BRKC, PLAC, FLRC, ROOFC_, TILEC, STEPC_, CONCC, PAVEC_, SANDC, FRAMEC, DOORC, SHEETC = (_c(*t) for t in (
    ("cap", "brick", "brick"), ("plaster", "plaster", "plaster"), ("floor", "conc", "ceil"), ("roof", "conc", "ceil"), ("tile", "conc", "ceil"),
    ("step", "step", "ceil"), ("conc", "conc", "conc"), ("pave", "conc", "conc"), ("sand", "conc", "conc"), ("frame", "frame", "frame"),
    ("door", "door", "door"), ("sheet", "sheet", "ceil")))


def planar_uv(mat, bp, n):
    su, sv = UVSC.get(mat, (4.0, 4.0)); flat = abs(n.z) > 0.7
    pl = (mat, round(n.x, 2), round(n.y, 2), round(n.z, 2), round(bp[0].dot(n) + .137, 0))
    if flat:
        uv = [(c.x / su, c.y / sv) for c in bp]
    else:
        t = Vector((-n.y, n.x, 0.0)).normalized(); uv = [(c.dot(t) / su, c.z / sv) for c in bp]
    if mat == "brick" and not flat:                                      # 줄은 월드 높이에 맞춤, 가로만 밀기
        f = TU.shift(pl, (1 / 8, None), (True, False))
    elif mat in ("plaster", "conc", "floor", "ceil", "roof", "pave", "tile", "step", "sand"):
        f = TU.shift(pl, {"tile": (1 / 8, 1 / 8), "floor": (0, 0)}.get(mat, (0, 0)), (True, not (mat == "plaster" and not flat)))
    else:
        return uv
    return [f(u, v) for u, v in uv]


# ---------------- 도우미 ----------------
def rmat(r):
    M = Matrix.Rotation(math.radians(r[9]), 3, 'Y') @ Matrix.Rotation(math.radians(r[8]), 3, 'X') @ Matrix.Rotation(math.radians(r[10]), 3, 'Z')
    return [tuple(M.col[k]) for k in range(3)]


def rbox(A, mats, r, sx=1.0, sy=1.0, sz=1.0, off=(0, 0, 0)):
    """상자 모형 줄 r 그대로 (돌린 것 포함), 크기 비율·로컬 밀기."""
    ax = rmat(r); c = Vector(r[2:5]) + sum((Vector(ax[k]) * off[k] for k in range(3)), Vector())
    obox(A, mats, tuple(c), *ax, r[5] / 2 * sx, r[6] / 2 * sy, r[7] / 2 * sz)


def lpt(r, lx, ly, lz):
    ax = rmat(r); return tuple(Vector(r[2:5]) + Vector(ax[0]) * lx + Vector(ax[1]) * ly + Vector(ax[2]) * lz)


def bar(A, mat, a, b, w, h=None):
    """a→b 네모 막대 (위 = 월드 y, 세로 막대는 z)."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; d /= L
    up = Vector((0, 1, 0)) if abs(d.y) < .95 else Vector((0, 0, 1))
    s = d.cross(up).normalized(); u = s.cross(d).normalized()
    obox(A, mat, tuple((a + b) / 2), tuple(d), tuple(u), tuple(s), L / 2, (h or w) / 2, w / 2)


ENV = []                                                                 # 건물 속 (미장으로 바꿀 곳)
for (x, z) in BLD.values():
    ENV.append((x + T, x + W - T, G, R, z + T, z + D - T))
    ENV.append((x + C0 + T, x + C1 - T, R, R + 10, z + T, z + CV - T))
ENV.append((Y.WEST[0] + 52 + T, Y.WEST[0] + 74 - T, R, R + 9, Y.WEST[1] + 5 + T, Y.WEST[1] + 25 - T))


class Inside:
    """격자 면을 받아 벽돌 옆면·밑면이 건물 속을 보면 미장으로."""
    def __init__(s, A):
        s.A = A

    def face(s, m, poly, n=None, uv=None):
        if m == "brick" and n is not None:
            c = [sum(p[k] for p in poly) / len(poly) + .05 * n[k] for k in range(3)]
            if any(e[0] < c[0] < e[1] and e[2] < c[1] < e[3] and e[4] < c[2] < e[5] for e in ENV):
                m = "plaster"
        s.A.face(m, poly, n, uv)


# 벽 기록 → 월드 상자
def wbox(w, a0, a1, y0, y1, t0=None, t1=None):
    nm, bx, bz, name, kind, ax, wt0, wt1, *_ = w; mir = w[14]
    t0 = wt0 if t0 is None else t0; t1 = wt1 if t1 is None else t1
    if ax == "u":
        u0, u1, v0, v1 = a0, a1, t0, t1
    else:
        u0, u1, v0, v1 = t0, t1, a0, a1
    if mir:
        u0, u1 = W - u1, W - u0
    return (bx + u0, bx + u1, y0, y1, bz + v0, bz + v1)


def wnorm(w):
    """바깥 방향 (월드) 또는 None (안쪽 벽)."""
    ax, t0, t1, mir = w[5], w[6], w[7], w[14]
    if ax == "u":
        return (0, 0, -1) if t1 <= T + 1e-6 else (0, 0, 1) if t0 >= D - T - 1e-6 else None
    if t1 <= T + 1e-6:
        return (1, 0, 0) if mir else (-1, 0, 0)
    return (-1, 0, 0) if mir and t0 >= W - T - 1e-6 else (1, 0, 0) if t0 >= W - T - 1e-6 else None


def openings():
    """(벽 기록, 종류, a0, a1, lo, hi): win(유리) · open(깨진 창) · door · rag(무너진 구멍)"""
    out = []
    for w in WREC:
        ops, glass, y0, y1 = w[12], w[13], w[10], w[11]
        gonewall = any(o[3] - o[2] > 50 for o in ops)
        for (p, q, lo, hi) in glass:
            out.append((w, "win", p, q, max(lo, y0), min(hi, y1)))
        for (p, q, lo, hi) in ops:
            lo, hi = max(lo, y0), min(hi, y1)
            if hi - lo > 40 or (hi >= y1 - .01 and lo > y0 + .01):
                k = "rag"
            elif "집 사이 벽" in w[3] or (gonewall and lo <= y0 + .01):
                k = "rag"
            elif lo <= y0 + .01:
                k = "door"
            else:
                k = "open"
            out.append((w, k, p, q, lo, hi))
    return out


# ---------------- 칸 격자 ----------------
SLABCODE = (("옥상 바닥", ROOFC_), ("옥탑 지붕", ROOFC_), ("베란다 바닥", TILEC), ("현관 바닥", TILEC), ("계단 중간 참", STEPC_), ("층 바닥", FLRC),
            ("1층 바닥", FLRC))
FRW = .3
CUTS = []                                                                 # (x0..z1) 들쭉날쭉 홈 (철근 자리 계산용)
REBAR = []                                                                # (시작점, 방향, 길이)


def grid(rng):
    for r in ROWS:
        if ROT(r):
            continue
        n, k = r[0], r[1]; e = EXT(r)
        if k == "brick":
            gadd(BRKC, *e)
        elif k == "plaster":
            gadd(PLAC, *e)
        elif k == "step":
            gadd(STEPC_, *e)
        elif k == "pave":
            gadd(PAVEC_, *e)
        elif k == "sand":
            gadd(SANDC, *e)
        elif k == "roof" and "옥탑방" in n:
            gadd(SHEETC, *e)
        elif k == "slab":
            gadd(next((c for s, c in SLABCODE if s in n), CONCC), *e)
    # 바닥 윗면: 욕실 타일 · 계단실 참 (층 바닥판 윗 1 만)
    for nm, (bx, bz) in BLD.items():
        for k in range(4):
            y = FL[k]
            if k < 3:
                for (u0, u1) in ((T, 10), (W - 10, W - T)):
                    gadd(TILEC, bx + u0, bx + u1, y - ST, y, bz + 14.5, bz + 25)
            gadd(STEPC_, bx + C0 + T, bx + C1 - T, y - ST, y, bz + FLV, bz + CV - T)
    # 창틀·문틀 (구멍 안쪽 0.3, 벽 가운데 깊이)
    for (w, kd, p, q, lo, hi) in OPEN:
        if kd == "rag":
            continue
        t0, t1 = w[6] + .22, w[7] - .22; c = DOORC if kd == "door" else FRAMEC
        if kd == "open" and rng.random() < .3:                          # 틀까지 떨어져 나간 창
            continue
        fw = .2 if kd == "door" else FRW
        gadd(c, *wbox(w, p, p + fw, lo, hi, t0, t1)); gadd(c, *wbox(w, q - fw, q, lo, hi, t0, t1))
        gadd(c, *wbox(w, p + fw, q - fw, hi - fw, hi, t0, t1))
        if kd != "door":
            gadd(c, *wbox(w, p + fw, q - fw, lo, lo + fw, t0, t1))
    # 무너진 벽 구멍: 벽돌 이빨
    for (w, kd, p, q, lo, hi) in OPEN:
        if kd != "rag":
            continue
        a0, a1, y0, y1 = w[8], w[9], w[10], w[11]
        for (e, s) in ((p, -1), (q, 1)):                                 # 세로 변
            if not (a0 + .05 < e < a1 - .05):
                continue
            y = lo
            while y < hi - .05:
                b = min(hi, y + .8); d = rng.choice((0, .3, .55, .85)) * rng.uniform(.8, 1.2)
                if d > .05:
                    a, c2 = sorted((e, e + s * d)); gcut(*wbox(w, max(a, a0), min(c2, a1), y, b))
                y = b
        for (yy, s) in ((lo, -1), (hi, 1)):                              # 아랫변·윗변
            if not (y0 + .05 < yy < y1 - .05):
                continue
            a = p
            while a < q - .05:
                b = min(q, a + rng.uniform(.6, 1.4)); d = rng.choice((0, .27, .54, .8))
                if d > .05:
                    gcut(*wbox(w, a, b, *sorted((yy, yy + s * d))))
                a = b
    # 바닥판 끝: 들쭉날쭉 홈 (동쪽 동 GONE · 서쪽 동 3층 구멍)
    def gc(*b):
        CUTS.append(b); gcut(*b)
    def edge(bx, bz, y, axis, fix, a0, a1, s):
        a = a0
        while a < a1 - .05:
            b = min(a1, a + rng.uniform(.6, 2.0)); d = rng.uniform(.25, 1.3); full = rng.random() < .6
            ys = (y - ST, y) if full else (y - .5, y)
            if axis == "u":                                              # 변이 u = fix 를 따라 v 방향
                gc(*sorted((bx + fix, bx + fix + s * d)), *ys, bz + a, bz + b)
                pos = fix + s * (d if full else 0)
                for vv in [a + .45 + .9 * i for i in range(int((b - a) / .9))]:
                    if rng.random() < .6:
                        REBAR.append(((bx + pos, y - ST + .25, bz + vv), (-s, 0, 0)))
            else:
                gc(bx + a, bx + b, *ys, *sorted((bz + fix, bz + fix + s * d)))
                pos = fix + s * (d if full else 0)
                for uu in [a + .45 + .9 * i for i in range(int((b - a) / .9))]:
                    if rng.random() < .6:
                        REBAR.append(((bx + uu, y - ST + .25, bz + pos), (0, 0, -s)))
            a = b
    ex, ez = Y.EAST
    for k in (1, 2, 3):
        u0, u1, v0, v1 = Y.GONE[k]
        edge(ex, ez, FL[k], "u", u1, v0 + .01, D - .01, 1)
        edge(ex, ez, FL[k], "v", v0, u0 + .01, u1 - .01, -1)
    wx, wz = Y.WEST; u0, u1, v0, v1 = Y.HOLE_W3
    edge(wx, wz, FL[2], "u", u0, v0, v1, -1); edge(wx, wz, FL[2], "u", u1, v0, v1, 1)
    edge(wx, wz, FL[2], "v", v0, u0, u1, -1); edge(wx, wz, FL[2], "v", v1, u0, u1, 1)


_RB = None
GRIDQ = False
def filled(q):
    for o in reversed(GOPS):
        if o[1] < q.x < o[2] and o[3] < q.y < o[4] and o[5] < q.z < o[6]:
            return o[0] != 0
    return False


def blocked(pts, pad=.1, floor=True):
    """꺾인 선이 상자 모형(돌린 것 포함)·비탈·조각 속을 지나면 True (첫 15 % 는 빼고)."""
    global _RB
    if _RB is None:
        _RB = [(Vector(r[2:5]), [Vector(a) for a in rmat(r)], (r[5] / 2, r[6] / 2, r[7] / 2), math.sqrt(r[5] ** 2 + r[6] ** 2 + r[7] ** 2) / 2, "층 바닥" in r[0]) for r in ROWS if r[1] != "glass"]
    rx0, rx1, rz0, rz1 = RAMP_BOX
    P = [Vector(q) for q in pts]
    for i in range(len(P) - 1):
        for k in range(4):
            t = (k + 1) / 4
            if i == 0 and t < .2:
                continue
            q = P[i].lerp(P[i + 1], t)
            if rx0 < q.x < rx1 and rz0 < q.z < rz1 and q.y < G + 18:          # 잔해 비탈 + 흘러내린 옆 더미
                h, bs = ramp_h(q.x, q.z)
                if h > bs + .1 and q.y < h + .9:
                    return True
            if any(math.hypot(q.x - a, q.z - b) < c + .2 and q.y < G + 18 for a, b, c in CHUNKS):
                return True
            if GRIDQ and filled(q):
                return True
            for (c, ax, h, rad, fl) in _RB:
                dv = q - c
                if (floor or not fl) and dv.length < rad + pad and all(abs(dv.dot(ax[j])) < h[j] + pad for j in range(3)):
                    return True
    return False


def rebars(A, rng):
    n = 0
    for (p, d) in REBAR:
        d = Vector(d); p = Vector(p) + d * .04; L = rng.uniform(.6, 2.4); dr = rng.uniform(.1, .9)
        pts = [tuple(q) for q in (p, p + d * L * .5 + Vector((0, -dr * .25, 0)), p + d * L + Vector((0, -dr, 0)))]
        if blocked(pts, .1, False):
            continue
        tube_path(A, "rebar", pts, .06, 5, (False, True)); n += 1
    return n


# ---------------- 유리창 (미닫이 두 짝) · 1층 방범창 · 창턱 ----------------
def windows(AF, AG, AS, rng):
    for (w, kd, p, q, lo, hi) in OPEN:
        if kd not in ("win", "open"):
            continue
        tm = (w[6] + w[7]) / 2; n = wnorm(w)
        if kd == "win":
            a, b, ya, yb = p + FRW + .01, q - FRW - .01, lo + FRW + .01, hi - FRW - .01; mid = (a + b) / 2
            for i, (sa, sb, dt) in enumerate(((a, mid + .1, -.06), (mid - .1, b, .06))):
                f = lambda a0, a1, y0, y1, dt=dt: box(AF, "frame", *wbox(w, a0, a1, y0, y1, tm + dt - .05, tm + dt + .05))
                f(sa, sb, ya, ya + .16); f(sa, sb, yb - .16, yb); f(sa, sa + .16, ya + .16, yb - .16); f(sb - .16, sb, ya + .16, yb - .16)
                x0, x1, y0, y1 = sa + .17, sb - .17, ya + .17, yb - .17; r = rng.random()
                pane = lambda pts, dt=dt: AG.face("glass", [wpt(w, a_, y_, tm + dt) for a_, y_ in pts], None)
                if r < .45:
                    pane([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
                elif r < .85:
                    ww, hh = x1 - x0, y1 - y0
                    pane([(x0, y0), (x0 + ww * rng.uniform(.4, .9), y0), (x0 + ww * rng.uniform(.1, .3), y0 + hh * rng.uniform(.3, .6)), (x0, y0 + hh * rng.uniform(.5, .9))])
                    if rng.random() < .6:
                        pane([(x1, y1), (x1 - ww * rng.uniform(.3, .7), y1), (x1, y1 - hh * rng.uniform(.3, .7))])
        if n is None:
            continue
        # 바깥 창턱 (콘크리트) + 1층 유리창 방범창
        to = w[6] if w[7] <= T + 1e-6 else w[7]; out = -1 if to == w[6] else 1
        zb = wbox(w, p - .4, q + .4, lo - .4, hi + .1, *sorted((to, to + out * .6)))
        if any(not ROT(r_) and r_[1] in ("furn", "steel", "tank", "rubble") and all(EXT(r_)[2 * k] < zb[2 * k + 1] and EXT(r_)[2 * k + 1] > zb[2 * k] for k in range(3)) for r_ in ROWS):
            continue
        box(AS, "cap", *wbox(w, p - .3, q + .3, lo - .35, lo - .01, *sorted((to, to + out * .3))))
        if kd == "win" and lo < FL[0] + 6:
            t2 = to + out * .38
            for yb_ in (lo + .2, hi - .2):
                box(AS, "rail", *wbox(w, p - .3, q + .3, yb_ - .06, yb_ + .06, *sorted((to + out * .46, to + out * .54))))
                for a in (p - .24, q + .24):
                    box(AS, "rail", *wbox(w, a - .04, a + .04, yb_ - .05, yb_ + .05, *sorted((to + out * .01, to + out * .43))))
            nb = max(3, int((q - p) / .55))
            for i in range(nb + 1):
                a = p - .05 + (q - p + .1) * i / nb
                box(AS, "rail", *wbox(w, a - .05, a + .05, lo + .02, hi, *sorted((to + out * .32, to + out * .43))))


def wpt(w, a, y, t):
    b = wbox(w, a, a, y, y, t, t); return (b[0], y, b[4])


# ---------------- 난간 (철 살대) ----------------
def railing(A, a, b, y0, y1, w=.12, gap=.5, post=2.4, mat="rail"):
    """a, b = 밑변 끝 (월드, 같은 높이 y0), 꼭대기 y1."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; dn = d / L
    bar(A, mat, a + dn * .02 + Vector((0, y1 - y0 - .1, 0)), b - dn * .02 + Vector((0, y1 - y0 - .1, 0)), .2, .2)
    bar(A, mat, a + dn * .02 + Vector((0, .06, 0)), b - dn * .02 + Vector((0, .06, 0)), .14, .1)
    n = max(2, int(L / gap))
    for i in range(n + 1):
        p = a + dn * (.1 + (L - .2) * i / n)
        big = i in (0, n) or (i * gap) % post < gap * .99
        bar(A, mat, tuple(p + Vector((0, .14, 0))), tuple(p + Vector((0, y1 - y0 - .23, 0))), .16 if big else w)


def rails(A, rng):
    for r in ROWS:
        if r[1] != "rail":
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r)
        if "계단 난간" in r[0]:                                         # 돌린 줄: 위·아래 손잡이 + 세로 살
            L = r[7] / 2 - .05; hy = r[6] / 2 - .1
            top = [lpt(r, 0, hy, s * L) for s in (-1, 1)]; bot = [lpt(r, 0, -hy + .3, s * L) for s in (-1, 1)]
            tube_path(A, "rail", top, .09, 6); bar(A, "rail", bot[0], bot[1], .08)
            for i in range(1, int(2 * L / .55)):
                t = i * .55 / (2 * L); pb = Vector(bot[0]).lerp(Vector(bot[1]), t)
                tt = min(1, max(0, t + (hy * 2 - .3) * math.sin(math.radians(abs(r[8]))) / (2 * L) * (1 if r[8] > 0 else -1)))
                pt = Vector(top[0]).lerp(Vector(top[1]), tt); pt = Vector((pb.x, pt.y - .1, pb.z))
                if pt.y - pb.y > .4:
                    bar(A, "rail", tuple(pb + Vector((0, .07, 0))), tuple(pt - Vector((0, .03, 0))), .07)
            continue
        if "절벽 난간" in r[0] and "살" not in r[0]:
            box(A, "conc", x0, x1, y0 + .4, y1, z0, z1); continue          # 땅 위 턱 (밑 0.4 는 땅 속)
        lng = x1 - x0 > z1 - z0; m = (z0 + z1) / 2 if lng else (x0 + x1) / 2
        a = (x0, y0, m) if lng else (m, y0, z0); b = (x1, y0, m) if lng else (m, y0, z1)
        railing(A, a, b, y0, y1)


# ---------------- 가구 · 마당 물건 ----------------
def furn(A, AW, rng):
    for r in ROWS:
        if r[1] not in ("furn", "steel", "tank"):
            continue
        n = r[0]; x0, x1, y0, y1, z0, z1 = EXT(r); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; lx = x1 - x0 > z1 - z0
        if "싱크대" in n:
            box(A, "white", x0, x1, y0 + .3, y1 - .25, z0, z1); box(A, "dark", x0 + .1, x1 - .1, y0, y0 + .3, z0 + .15, z1 - .15)
            box(A, "cap", x0, x1, y1 - .25, y1, z0, z1)
        elif "장롱" in n:
            box(A, "furn", x0, x1, y0 + .3, y1, z0, z1); box(A, "dark", x0 + .1, x1 - .1, y0, y0 + .3, z0 + .1, z1 - .1)
        elif "침대" in n:
            box(A, "wood", x0, x1, y0, y0 + 1.0, z0, z1); box(A, "cloth", x0 + .15, x1 - .15, y0 + 1.0, y1, z0 + .15, z1 - .15)
        elif "소파" in n:
            box(A, "cloth", x0, x1, y0, y0 + 1.4, z0, z1)
            bx_ = BLD[n.split(" ")[0] + " " + n.split(" ")[1]][0]
            if x0 - bx_ < 38:
                box(A, "cloth", x1 - .7, x1, y0 + 1.4, y1, z0, z1)
            else:
                box(A, "cloth", x0, x0 + .7, y0 + 1.4, y1, z0, z1)
        elif "거실장" in n:
            box(A, "furn", x0, x1, y0 + .25, y1, z0, z1); box(A, "dark", x0 + .1, x1 - .1, y0, y0 + .25, z0 + .1, z1 - .1)
        elif "평상" in n or "정자 마루" in n:
            th = .35 if "평상" in n else .5
            box(AW, "wood", x0, x1, y1 - th, y1, z0, z1)
            for px in (x0 + .2, x1 - .7):
                for pz in (z0 + .2, z1 - .7):
                    box(AW, "wood", px, px + .5, y0 + (.2 if "정자" in n else 0), y1 - th, pz, pz + .5)
        elif "장독대" in n:
            box(A, "cap", x0, x1, y0, y0 + .45, z0, z1)
            for i in range(5):
                for j in range(2):
                    rr = rng.uniform(.6, .75); c = (x0 + 1.1 + i * 2.2, y0 + .45, z0 + 2 + j * 4)
                    prof = [(rr * .6, 0), (rr, .35), (rr * .95, .7), (rr * .55, .9), (rr * .55, .95)]
                    for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
                        seg = 10
                        for s in range(seg):
                            t0, t1 = 2 * math.pi * s / seg, 2 * math.pi * (s + 1) / seg
                            P = lambda rad, yy, t: (c[0] + rad * math.cos(t), c[1] + yy, c[2] + rad * math.sin(t))
                            A.face("onggi", [P(ra, ya, t0), P(ra, ya, t1), P(rb, yb, t1), P(rb, yb, t0)], (math.cos(t0 + .3), .2, math.sin(t0 + .3)))
                    A.face("onggi", [(c[0] + rr * .55 * math.cos(2 * math.pi * s / 10), c[1] + .95, c[2] + rr * .55 * math.sin(2 * math.pi * s / 10)) for s in range(10)], (0, 1, 0))
        elif "텃밭" in n:
            box(AW, {"*": "wood", "+y": None}, x0, x1, y0, y1, z0, z1); box(AW, "soil", x0 + .15, x1 - .15, y1 - .3, y1 - .29, z0 + .15, z1 - .15)
        elif "긴 의자" in n:
            for (a, b) in ((z0 + .3, z0 + .8), (z1 - .8, z1 - .3)):
                box(AW, "steel", x0 + .2, x1 - .2, y0, y1 - .25, a, b) if lx else box(AW, "steel", x0 + .2, x1 - .2, y0, y1 - .25, a, b)
            for k in range(3):
                xa = x0 + .05 + k * .65
                box(AW, "wood", xa, xa + .55, y1 - .25, y1, z0, z1)
        elif "분리수거장" in n:
            for px in (x0, x1 - .3):
                for pz in (z0, z1 - .3):
                    box(A, "steel", px, px + .3, y0, y1 - .3, pz, pz + .3)
            box(A, "sheet", x0, x1, y1 - .3, y1, z0, z1)
            box(A, "sheet", x0 + .3, x1 - .3, y0 + .5, y1 - .3, z0 + .05, z0 + .15)
            for i in range(4):
                bx_ = x0 + 1 + i * 3.1; box(A, "playblue" if i % 2 else "dark", bx_, bx_ + 2.4, y0, y0 + 3.2, z0 + .5, z0 + 3.0)
        elif "자전거" in n:
            for i in range(6):
                xx = x0 + 1 + i * 2.4
                tube_path(A, "steel", [(xx, y0, z0 + .6), (xx, y1 - .6, z0 + .6), (xx, y1 - .3, cz), (xx, y1 - .6, z1 - .6), (xx, y0, z1 - .6)], .1, 6)
        elif "가스통" in n:
            box(A, "metal", x0, x1, y0, y1, z0, z1)
            for i in range(9):
                yy = y0 + 1 + i * .5; box(A, {"*": "dark", "+z": None}, x0 + .4, x1 - .4, yy, yy + .12, z0 - .05, z0)
        elif "물탱크 받침" in n:
            for (a, b) in ((z0, z0 + .4), (z1 - .4, z1)):
                box(A, "steel", x0, x1, y0, y1, a, b)
            for k in range(1, 4):
                zz = z0 + (z1 - z0) * k / 4; box(A, "steel", x0, x1, y1 - .3, y1, zz - .2, zz + .2)
        elif "빨래 기둥" in n:
            cyl(A, "steel", (cx, y0, cz), "y", .2, y1 - y0, 8)
        elif "물탱크" in n:
            box(A, "tank", x0 + .12, x1 - .12, y0, y1, z0 + .12, z1 - .12)
            for k in range(1, 5):                                        # 판 이음 띠
                yy = y0 + (y1 - y0) * k / 5
                box(A, "tank", x0, x1, yy - .1, yy + .1, z0, z0 + .12); box(A, "tank", x0, x1, yy - .1, yy + .1, z1 - .12, z1)
                box(A, "tank", x0, x0 + .12, yy - .1, yy + .1, z0 + .12, z1 - .12); box(A, "tank", x1 - .12, x1, yy - .1, yy + .1, z0 + .12, z1 - .12)
            for k in range(1, 4):
                xx = x0 + (x1 - x0) * k / 4
                for j in range(5):
                    ya, yb = y0 + (y1 - y0) * j / 5 + (.1 if j else 0), y0 + (y1 - y0) * (j + 1) / 5 - (.1 if j < 4 else .01)
                    box(A, "tank", xx - .1, xx + .1, ya, yb, z0, z0 + .12); box(A, "tank", xx - .1, xx + .1, ya, yb, z1 - .12, z1)
        elif "정자 기둥" in n:
            cyl(AW, "wood", (cx, y0, cz), "y", .48, min(y1, G + 10.68) - y0, 10)
        else:
            box(A, "furn", x0, x1, y0, y1, z0, z1)
    # 빨래 줄 (서쪽 동 옥상)
    bx, bz = Y.WEST
    bar(A, "steel", (bx + 24.25, R + 6.6, bz + 40.7), (bx + 24.25, R + 6.6, bz + 49.8), .05)
    for k, c in enumerate(("cloth", "white", "playred")):
        z = bz + 42 + k * 2.6; box(A, c, bx + 24.17, bx + 24.33, R + 4.0 + k * .4, R + 6.55, z, z + 1.8)


# ---------------- 놀이터 · 정자 지붕 ----------------
def playground(A, AW, rng):
    for r in ROWS:
        n, k = r[0], r[1]
        if not k.startswith("play"):
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if "놀이대 기둥" in n:
            rf = min((q for q in ROWS if q[0] == "놀이대 지붕"), key=lambda q: abs(q[2] - cx)); ay = Vector(rmat(rf)[1])
            p0 = Vector(rf[2:5]) - ay * (rf[6] / 2); top = p0.y - (ay.x * (cx - p0.x) + ay.z * (cz - p0.z)) / ay.y - .25 * abs(ay.z / ay.y) - .02
            cyl(A, "playblue", (cx, y0, cz), "y", .24, min(y1, top) - y0, 10)
        elif "기둥" in n:
            cyl(A, "playblue", (cx, y0, cz), "y", .24, y1 - y0, 10)
        elif "그네 다리" in n:
            L = r[6] / 2 - .05; a, b = Vector(lpt(r, 0, -L, 0)), Vector(lpt(r, 0, L, 0)); yt = Y.G + .15 + 9.5 - .3
            b = a.lerp(b, (yt - a.y) / (b.y - a.y)) if b.y > yt else b
            tube_path(A, "playblue", [tuple(a), tuple(b)], .26, 10)
        elif "가로대" in n:
            tube_path(A, "playblue" if "그네" in n else "playyellow", [(x0 + .02, (y0 + y1) / 2, cz), (x1 - .02, (y0 + y1) / 2, cz)], (y1 - y0) / 2, 10)
        elif "그네 자리" in n:
            box(A, "dark", x0, x1, y0, y1, z0, z1)
            for xx in (x0 + .15, x1 - .15):
                for zz in (z0 + .25, z1 - .25):
                    bar(A, "steel", (xx, y1 + .01, zz), (xx, Y.G + .15 + 9.48, zz), .06)
        elif "다리" in n:                                                 # 흔들 다리: 널 + 빠진 널
            L = r[5] / 2; m = int(r[5] / 1.0)
            for i in range(m):
                if i in (3, 7):
                    continue
                a = -L + i * r[5] / m + .06; b = -L + (i + 1) * r[5] / m - .06
                obox(AW, "wood", lpt(r, (a + b) / 2, 0, 0), *rmat(r), (b - a) / 2, r[6] / 2, r[7] / 2 - .05)
        elif "미끄럼틀" in n:
            rbox(A, "playyellow", r, 1, 1, .985)
        elif "지붕" in n:
            rbox(A, "playred", r)
        elif "시소 판" in n:
            rbox(AW, "wood", r)
            for s in (-1, 1):
                p = lpt(r, s * 5.6, .2, 0); bar(A, "playred", p, (p[0], p[1] + 1.2, p[2]), .12)
        else:
            box(A, "playred" if k == "play2" else "playyellow" if k == "play3" else "playblue", x0, x1, y0, y1, z0, z1)
    # 줄이 끊긴 둘째 그네: 가로대에 매달린 짧은 줄 + 땅에 떨어진 자리
    g = Y.G + .15
    for xx in (-190.7, -189.3):
        for zz in (-2034.25, -2033.75):
            bar(A, "steel", (xx, g + 9.49, zz), (xx + rng.uniform(-.2, .2), g + 9.49 - rng.uniform(2, 5), zz), .06)
    obox(A, "dark", (-188.5, g + .08, -2031.0), (math.cos(.4), 0, math.sin(.4)), (0, 1, 0), (-math.sin(.4), 0, math.cos(.4)), 1.7, .08, .7)
    # 정자 지붕 (우진각) : 처마 G+11 → 용마루 G+14
    cx, cz = -192.0, -1968.0; y0, y1 = G + 11, G + 14
    ex, ez, rx = 10.0, 9.0, 4.0
    E = [(cx - ex, y0, cz - ez), (cx + ex, y0, cz - ez), (cx + ex, y0, cz + ez), (cx - ex, y0, cz + ez)]
    Rr = [(cx - rx, y1, cz), (cx + rx, y1, cz)]
    AW.face("giwa", [E[0], E[1], Rr[1], Rr[0]], (0, 1, -1)); AW.face("giwa", [E[2], E[3], Rr[0], Rr[1]], (0, 1, 1))
    AW.face("giwa", [E[3], E[0], Rr[0]], (-1, 1, 0)); AW.face("giwa", [E[1], E[2], Rr[1]], (1, 1, 0))
    Eb = [(p[0], p[1] - .3, p[2]) for p in E]
    for i in range(4):
        j = (i + 1) % 4; nn = [(0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)][i]
        AW.face("wood", [Eb[i], Eb[j], E[j], E[i]], nn)
    AW.face("wood", Eb[::-1], (0, -1, 0))
    bar(AW, "giwa", (cx - rx - .3, y1 + .21, cz), (cx + rx + .3, y1 + .21, cz), .5, .4)


# ---------------- 잔해 (비탈 · 더미 · 떨어진 판) ----------------
def inside_bld(x, z):
    return any(bx <= x <= bx + W and bz <= z <= bz + D for (bx, bz) in BLD.values())


def mound(A, rng, x0, x1, z0, z1, top, step=1.0, edge=1.5):
    """top(x, z) → 윗면 높이. 가장자리 edge 안에서 바닥까지 내려감. 밑 = 건물 안 1층 바닥 / 마당 포장."""
    nx, nz = max(2, int((x1 - x0) / step)), max(2, int((z1 - z0) / step))
    base = lambda x, z: Y.F1 if inside_bld(x, z) else PAVE
    H = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            x, z = x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz
            d = min(x - x0, x1 - x, z - z0, z1 - z); f = min(1, d / edge) ** .7
            b = base(x, z); h = top(x, z) + (TU.h01(31, i, j) - .5) * .5
            H[i, j] = (x, b + max(.06, (h - b) * f) if f > 0 else b + .06, z)
    for i in range(nx):
        for j in range(nz):
            q = [H[i, j], H[i + 1, j], H[i + 1, j + 1], H[i, j + 1]]
            A.face("rubble", [q[0], q[1], q[2]], (0, 1, 0)); A.face("rubble", [q[0], q[2], q[3]], (0, 1, 0))


# 잔해 비탈 (2026-12-21 고침, 사용자 "직삼각형이 왜 있나"): 윗면 = 충돌 쐐기 그대로, 옆은 바깥으로 흘러내린 더미 (30~40°, 가장자리 들쭉날쭉).
#   북쪽 건물 밖 ≤ 8.5 (마당) · 북쪽 건물 안 ≤ 3 (2층 바닥 끝 z −1997 까지, 그 밑 1층 방 = 무너진 거실 가는 길) · 남쪽 = 무너진 남쪽 벽을 넘어 z −1961 까지 (절벽 난간 쪽 마당 길 13 남김)
#   · 동쪽 끝(x > −132)은 남쪽 벽 바깥만 · 2층 바닥 밑은 119.3 아래.  충돌은 그대로라 옆 더미는 보이기만 함.
_RX0, _RX1, _RZ0, _RZ1 = Y.EAST[0] + Y.RAMP[0], Y.EAST[0] + Y.RAMP[1], Y.EAST[1] + Y.RAMP[2], Y.EAST[1] + Y.RAMP[3]
RAMP_ZS = -1961.0                        # 남쪽 더미 끝
RAMP_BOX = (_RX0 - .5, _RX1 + 18.0, _RZ0 - 9.0, RAMP_ZS + 1.5)
_RH = {}


def _vn(seed, t, per=3.0):
    """부드러운 1차원 값 잡음 0..1 (가장자리 들쭉날쭉)."""
    k = math.floor(t / per); f = t / per - k; f = f * f * (3 - 2 * f)
    return TU.h01(seed, k) * (1 - f) + TU.h01(seed, k + 1) * f


def ramp_h(x, z):
    """→ (높이, 밑). 비탈 윗면 = 쐐기, 밖 = 흘러내린 더미 (없으면 높이 = 밑)."""
    key = (round(x, 2), round(z, 2))
    if key in _RH:
        return _RH[key]
    x0, x1, z0, z1 = _RX0, _RX1, _RZ0, _RZ1; ex, ez = Y.EAST
    top = lambda xx: G + (FL[1] - G) * (xx - x0) / (x1 - x0)
    bs = Y.F1 if inside_bld(x, z) else PAVE
    cx, cz = min(max(x, x0), x1), min(max(z, z0), z1)
    jit = (TU.h01(31, round(x * 2), round(z * 2)) - .5) * .5
    if cx == x and cz == z:
        r = (top(x) + jit, bs)
    else:
        d = math.hypot(x - cx, z - cz); he = top(cx) - bs; h = bs
        if z < z0:                                          # 북쪽
            cap = 0 if x > x1 else 8.5 if x < ex else 3.0
            t = x
        else:                                               # 남쪽 · 동쪽 끝
            cap = 0 if (x > x1 and z < ez + Y.D) else (RAMP_ZS - z1) * math.hypot(1, (x - cx) / max(.01, z - cz))
            t = x + (z - cz) * .3 if z > z1 else 200 + z
        if he > 0 and cap > 0:
            sl = math.tan(math.radians(30 + 10 * _vn(41, t)))                        # 기울기 30~40°
            run = min(he / sl * (.85 + .3 * _vn(43, t, 2.2)), cap * (.88 + .12 * _vn(47, t, 2.6)))
            if d < run:
                f = 1 - d / run
                h = bs + he * f ** 1.12 + jit * f + (TU.h01(53, round(x), round(z)) - .5) * .7 * f * (1 - f) * 2
        if z < ez + 33 and x >= ex:                         # 2층 바닥 밑
            h = min(h, FL[1] - ST - .2)
        r = (h, bs)
    _RH[key] = r
    return r


def ramp_mesh(A, rng):
    x0, x1, z0, z1 = RAMP_BOX; step = 1.0
    xs = [_RX0 + step * i for i in range(int((x1 - _RX0) / step) + 1)]
    zs = [_RZ0 - 9 + step * j for j in range(int((z1 - _RZ0 + 9) / step) + 1)]
    H = {}
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            h, bs = ramp_h(x, z); H[i, j] = (x, max(h, bs + .06), z, h > bs + .08)
    n = 0
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            q = [H[i, j], H[i + 1, j], H[i + 1, j + 1], H[i, j + 1]]
            if not any(p[3] for p in q):
                continue
            q = [p[:3] for p in q]
            if (i + j) % 2:
                A.face("rubble", [q[0], q[1], q[2]], (0, 1, 0)); A.face("rubble", [q[0], q[2], q[3]], (0, 1, 0))
            else:
                A.face("rubble", [q[0], q[1], q[3]], (0, 1, 0)); A.face("rubble", [q[1], q[2], q[3]], (0, 1, 0))
            n += 1
    # 옆 더미에 흩어진 벽돌·판 조각 (비탈 기울기에 맞춰 반쯤 묻음)
    def grad(x, z):
        return (ramp_h(x + .3, z)[0] - ramp_h(x - .3, z)[0]) / .6, (ramp_h(x, z + .3)[0] - ramp_h(x, z - .3)[0]) / .6
    plates = 0
    for k in range(260):
        x = rng.uniform(_RX0 + 1, _RX1 + 12)
        z = rng.uniform(_RZ0 - 8.5, _RZ0 - .3) if rng.random() < .35 else rng.uniform(_RZ1 + .3, RAMP_ZS)
        h, bs = ramp_h(x, z)
        if h < bs + .35:
            continue
        gx, gz = grad(x, z); g = math.hypot(gx, gz)
        if g > 1.1:
            continue
        if plates < 9 and rng.random() < .12 and h > bs + 1.2:       # 깨진 바닥판 조각
            if any(math.hypot(x - p, z - q) < 3.6 for p, q, _ in CHUNKS):
                continue
            CHUNKS.append((x, z, 1.8))
            nn = Vector((-gx, 1, -gz)).normalized(); a = rng.uniform(0, 6.28)
            ax = Vector((math.cos(a), 0, math.sin(a))); ax = (ax - nn * ax.dot(nn)).normalized(); az = ax.cross(nn).normalized()
            obox(A, {"*": "conc", "-y": "ceil", "+y": "floor" if rng.random() < .4 else "conc"}, (x, h + .02, z), tuple(ax), tuple(nn), tuple(az), rng.uniform(.9, 1.7), .16, rng.uniform(.6, 1.2))
            plates += 1
            continue
        r = rng.uniform(.3, .75)
        if any(not ROT(q) and q[1] in ("brick", "plaster") and EXT(q)[0] - r - .3 < x < EXT(q)[1] + r + .3 and EXT(q)[4] - r - .3 < z < EXT(q)[5] + r + .3 and EXT(q)[2] < h + .6 and EXT(q)[3] > h - 1 for q in ROWS):
            continue                                                       # 벽 토막에 박힘
        chunk(A, rng, x, z, max(h - r * g - .12, bs + .03), r, rng.uniform(.22, .55), "brick" if rng.random() < .65 else "conc")
    return n


def ruins(A, AR, rng):
    ex, ez = Y.EAST; u0, u1, v0, v1 = Y.RAMP
    x0, x1, z0, z1 = ex + u0, ex + u1, ez + v0, ez + v1
    top = lambda x, z: G + (FL[1] - G) * (x - x0) / (x1 - x0)
    print("RAMP 칸", ramp_mesh(A, random.Random(707)), flush=True)          # 따로 난수 (윗면 조각 자리는 그대로)
    for _ in range(12):
        x, z = rng.uniform(x0 + 4, x1 - 4), rng.uniform(z0 + 2.5, z1 - 2.5); a = rng.uniform(0, 3.14)
        if any(math.hypot(x - p, z - q) < 4.6 for p, q, _ in CHUNKS):
            continue
        CHUNKS.append((x, z, 2.3))
        sl = math.atan2(FL[1] - G, x1 - x0)
        ax = Vector((math.cos(a) * math.cos(sl), math.cos(a) * math.sin(sl), math.sin(a))).normalized()
        nn = Vector((-math.sin(sl), math.cos(sl), 0)); az = ax.cross(nn).normalized(); ay = az.cross(ax)
        c = Vector((x, top(x, z) + .1, z))
        obox(A, {"*": "conc", "-y": "ceil"}, tuple(c), tuple(ax), tuple(ay), tuple(az), rng.uniform(1.2, 2.2), .3, rng.uniform(.8, 1.6))
        for s in (-1, 1):
            if rng.random() < .5:
                p = c + ax * s * 1.2 + ay * .05; pts = [tuple(p), tuple(p + ax * s * 1.3 + Vector((0, .5, 0)))]
                CHUNKS.pop(); bl = blocked(pts); CHUNKS.append((x, z, 2.3))
                if not bl:
                    tube_path(AR, "rebar", pts, .06, 5)
    for _ in range(70):                                                   # 위에 얹힌 벽돌 조각
        x, z = rng.uniform(x0 + 1, x1 - 1.5), rng.uniform(z0 + 1, z1 - 1)
        chunk(A, rng, x, z, top(x, z) - .15, rng.uniform(.3, .8), rng.uniform(.25, .6), "brick" if rng.random() < .6 else "conc")
    for r in ROWS:
        n = r[0]
        if r[1] == "rubble":                                              # 벽돌 더미
            bx0, bx1, by0, by1, bz0, bz1 = EXT(r); cx, cz = (bx0 + bx1) / 2, (bz0 + bz1) / 2
            hx, hz = (bx1 - bx0) / 2, (bz1 - bz0) / 2
            tp = lambda x, z: by1 - (by1 - PAVE) * min(1, (((x - cx) / hx) ** 2 + ((z - cz) / hz) ** 2)) ** 1.2
            mound(A, rng, bx0, bx1, bz0, bz1, tp, .8, .5)
            for _ in range(int(hx * hz * .8)):
                x, z = rng.uniform(bx0 + .5, bx1 - .5), rng.uniform(bz0 + .5, bz1 - .5)
                if ramp_h(x, z)[0] > tp(x, z) + .1:                      # 비탈 옆 더미에 묻힘
                    continue
                chunk(A, rng, x, z, tp(x, z) - .1, rng.uniform(.3, .55), rng.uniform(.2, .4), "brick")
        elif ROT(r) and r[1] == "slab":                                   # 늘어진 옥상 판 · 떨어진 판 · 떨어진 베란다
            rbox(A, {"*": "conc", "+y": "roof" if "옥상" in n else "tile" if "베란다" in n else "floor", "-y": "ceil"}, r)
            hx = r[5] / 2
            for s in (-1, 1):
                for k in range(int(r[7] / 1.1)):
                    if rng.random() < .45:
                        zz = -r[7] / 2 + .5 + k * 1.1; p = Vector(lpt(r, s * hx, -.2, zz)); d = Vector(lpt(r, s * (hx + 1), -.2, zz)) - p
                        pts = [tuple(p), tuple(p + d * rng.uniform(.6, 1.8) + Vector((0, -rng.uniform(0, .6), 0)))]
                        if not blocked(pts, .05):
                            tube_path(AR, "rebar", pts, .06, 5, (False, True))
            if "베란다" in n:                                             # 같이 떨어진 난간 조각 (휨)
                p0 = Vector(lpt(r, -hx + .5, .5, r[7] / 2 - .4)); p1 = Vector(lpt(r, hx - 3, .5, r[7] / 2 - .4))
                for i in range(9):
                    p = p0.lerp(p1, i / 8); bar(AR, "rail", tuple(p), tuple(p + Vector((rng.uniform(-.3, .3), 2.2 - abs(i - 4) * .25, rng.uniform(.2, .8)))), .1)


# ---------------- 짓기 ----------------
def build(seed=25, cull=True):
    global OPEN
    GOPS.clear(); CHUNKS.clear(); CUTS.clear(); REBAR.clear(); same_as_studio()
    col = _col("Villa"); R_ = lambda k: random.Random(seed * 100 + k); AS = {}
    OPEN = openings()
    def acc(k, real):
        n = real if cull else "X" + k
        return AS.setdefault(n, Acc("Villa" + n, ORG))
    step = lambda s: print("STEP", s, flush=True)
    fw, fe = Acc("VillaFrameW", ORG), Acc("VillaFrameE", ORG); AS["FrameW"], AS["FrameE"] = fw, fe
    global GRIDQ
    grid(R_(1)); GRIDQ = True; rebars(acc("rebar", "Ruin"), R_(2)); GRIDQ = False
    pshell({"frameW": Inside(fw), "frameE": Inside(fe)}, G); step("격자")
    windows(acc("sash", "Window"), acc("pane", "Window"), acc("sill", "Detail"), R_(3)); step("창")
    rails(acc("rail", "Rail"), R_(4)); step("난간")
    furn(acc("furn", "Furn"), acc("wood", "Wood"), R_(5)); step("가구")
    playground(acc("play", "Play"), acc("pwood", "Wood"), R_(6)); step("놀이터")
    ruins(acc("ruin", "Ruin"), acc("rebar", "Ruin"), R_(7)); step("잔해")
    cu = sum(cull_hidden(A) for A in AS.values()) if cull else 0
    rep = []
    for A in AS.values():
        rep += A.finish(col)
    for o in col.objects:
        m = o.data.materials[0]; c = RGB.get(o.name.split("_")[-1], (.5, .5, .5)); m.diffuse_color = (c[0], c[1], c[2], 1)
    rep.sort(key=lambda t: -t[1])
    return "메시 %d, 삼각형 %d, 숨은 면 지움 %d, 큰 것 %s" % (len(rep), sum(t for _, t in rep), cu, rep[:6])


def stand_check(col):
    """밟는 면: 상자 모형 윗면과 메시 윗면 높이 (0.3 넘게 다르면 알림)."""
    vs, ps = [], []
    for o in col.objects:
        b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); bad, n = {}, 0
    def ray(nm, x, y, z):
        nonlocal n
        loc, _, _, d = t.ray_cast(Vector((ORG[0] - x, z - ORG[2], y + .9 - ORG[1])), Vector((0, 0, -1)), 6); n += 1
        e = None if loc is None else d - .9
        if e is None or abs(e) > .3:
            bad.setdefault(nm.split(" ")[-1] if False else nm, []).append((round(x, 1), round(z, 1), None if e is None else round(-e, 2)))
    near = lambda x, z, q, pad: abs(x - q[2]) < q[5] / 2 + pad and abs(z - q[4]) < q[7] / 2 + pad
    for r in ROWS:
        if ROT(r) or r[1] not in ("slab", "step", "pave", "sand") or "벽" in r[0]:
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r); nx, nz = max(1, int((x1 - x0) / 3)), max(1, int((z1 - z0) / 3))
        for i in range(nx):
            for j in range(nz):
                x, z = x0 + (x1 - x0) * (i + .5) / nx, z0 + (z1 - z0) * (j + .5) / nz
                if any(q is not r and near(x, z, q, .5 + (3.5 if ROT(q) else 0)) and q[3] + q[6] / 2 > y1 + .02 and q[3] - q[6] / 2 < y1 + 1.2 + (6 if ROT(q) else 0) for q in ROWS):
                    continue
                if any(abs(x - (e[0] + e[1]) / 2) < (e[1] - e[0]) / 2 + 1.4 and abs(z - (e[4] + e[5]) / 2) < (e[5] - e[4]) / 2 + 1.4 for e in CUTS):
                    continue
                ray(r[0], x, y1, z)
    ex, ez = Y.EAST; u0, u1, v0, v1 = Y.RAMP
    for i in range(10):
        for j in range(5):
            q = (i + .5) / 10; x = ex + u0 + (u1 - u0) * q; ray("잔해 비탈", x, G + (FL[1] - G) * q, ez + v0 + 2 + (v1 - v0 - 4) * (j + .5) / 5)
    return "점 %d, 어긋남 %d %s" % (n, sum(map(len, bad.values())), {k: (len(v), v[:6]) for k, v in list(bad.items())[:30]})


def export():
    obs = [o for o in bpy.data.collections["Villa"].objects if o.type == "MESH"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Villa.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    C = {}
    for o in obs:
        vs = [v.co for v in o.data.vertices]; c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]; C[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    json.dump(C, open(os.path.join(OUT, "Villa_centers.json"), "w"), indent=1)
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs}; big = {k: v for k, v in tri.items() if v > 20000}
    return "내보냄 %d, 삼각형 %d, 2만 넘는 것 %s" % (len(obs), sum(tri.values()), big)


# ---------------- 낡음 조각 (warehouse_build.wear 와 같은 방식, pbr_pipeline 5.6 ③④) ----------------
# 아틀라스 칸: wearf 기름 0-3·웅덩이 4-7·타이어 8-11·이끼 12-13·흙먼지 14-15 / wearg 밑때 0-3·넓은 얼룩 4-7·물때(윗변 딱) 8-11·부스러기 12-15 / wearw 8-11 위가 사라지는 물때·12-15 벗겨짐
# 바닥 = 상자 모형 바닥 줄 윗면마다 (돌린 판 포함, lpt 로), 벽 = 벽 기록(WREC) 면마다 + 기록 밖 벽돌 상자(담·난간벽·현관 벽) 네 옆면.
# 바깥 벽돌 벽은 층마다 띠를 맞추지 않음: 밑때는 1층만, 물때는 창·문 아래(창턱)·난간벽 꼭대기에서만 윗변 딱, 나머지는 위가 사라지는 물때.
def wear(col, seed=33):
    rng = random.Random(seed); A = Acc("VillaWear", ORG); U = rng.uniform
    W_ = lambda p: (ORG[0] - p.x, p.z + ORG[1], p.y + ORG[2]); L = lambda x, y, z: Vector((ORG[0] - x, z - ORG[2], y - ORG[1]))
    S = TU.Scatter([o for o in col.objects if o.type == "MESH"]); rep = {}
    def go(kind, mat, cells, c, n, up, w, h, allow, **k):
        x, y, z = c
        ok = S.add(lambda m, q, uv: A.face(m, [W_(p) for p in q], n, uv=uv), mat, rng.choice(cells), L(x, y, z), Vector((-n[0], n[2], n[1])), Vector((-up[0], up[2], up[1])), w, h, allow, flipu=rng.random() < .5, **k)
        rep[kind] = rep.get(kind, 0) + ok; return ok
    size = lambda lo, hi: lo * (hi / lo) ** (rng.random() ** 1.6)
    FLOORS = ("floor", "tile", "roof", "step", "pave", "sand", "conc", "cap", "rubble")
    def flat(r, dens, key, oil=1.0, moss=1.0, dust=1.0, big=1.0, allow=FLOORS):
        """상자 줄 r 의 윗면 (돌린 판도)."""
        ax = rmat(r); n = ax[1]; hx, hz = r[5] / 2, r[7] / 2; ar = 4 * hx * hz / 1000.0 * dens
        for kind, mat, cells, cnt, lo, hi, lay, g in (("넓은 얼룩", "wearg", range(4, 8), 8 * big, 6, 22, 0, .25), ("흙먼지", "wearf", (14, 15), 10 * dust, 2.5, 12, 2, .2),
                                                      ("기름", "wearf", range(0, 4), 5 * oil, 1.2, 6, 2, 0), ("물웅덩이", "wearf", range(4, 8), 4 * moss, 2, 10, 2, .25),
                                                      ("이끼", "wearf", (12, 13), 10 * moss, 1, 5, 2, .2), ("부스러기", "wearg", range(12, 16), 10 * dust, 1.5, 6, 3, .25)):
            c = cnt * ar
            for t in range(int(c * 5) + 2):
                if c <= 0:
                    break
                lx, lz = U(-hx, hx), U(-hz, hz); p = lpt(r, lx, r[6] / 2, lz)
                if lay and rng.random() > TU.patchy(p[0], p[2], key=key + len(kind), sharp=4) ** 1.6:
                    continue
                d = min(size(lo, hi), 2 * hx * .9, 2 * hz * .9)
                if d < .4:
                    continue
                a = U(0, 2 * math.pi); up = tuple(Vector(ax[0]) * math.cos(a) + Vector(ax[2]) * math.sin(a))
                c -= go(kind, mat, cells, p, n, up, d, d * U(.55, 1.05), allow, layer=lay, gap=g)
    WALLS = ("brick", "plaster", "cap", "conc")
    UP = (0, 1, 0)
    def wall(P, n, a0, a1, y0, y1, dens, key, foot=True, top=None, ops=(), leak=0.0):
        """평평한 벽 한 면. P(a, y) = 면 위 점, a = 벽 따라. top = 'g' 윗변 딱 물때 / 'w' 위가 사라지는 물때 / None. ops = 창·문 (a0,a1,아래,위) → 아래로 창턱 물때."""
        ln = (a1 - a0) / 10 * dens; H = y1 - y0
        if H < .8 or a1 - a0 < 1:
            return
        for _ in range(int(ln * 2.5 + rng.random())):
            w = min(U(3, 12), (a1 - a0) * .95); h = min(H * .9, w * U(.4, .9)); a = U(a0 + w / 2, a1 - w / 2) if a1 - a0 > w else (a0 + a1) / 2
            go("벽 얼룩", "wearg", range(4, 8), P(a, U(y0 + h / 2, y1 - h / 2)), n, UP, w, h, WALLS, shrink=.95, clear=.06, layer=0, gap=0)
        t = a0 + U(0, 2)
        while t < a1 - .5:
            w = min(U(2.5, 9), a1 - t); a = t + w / 2; q = TU.patchy(*(lambda p: (p[0], p[2]))(P(a, y0)), key=key, scale=.06)
            if foot and rng.random() < dens * (.35 + .7 * q):
                h = min(H * .9, U(.7, 2.0) + 1.8 * q * rng.random()); go("벽 밑 때", "wearg", range(0, 4), P(a, y0 + h / 2 + .01), n, UP, w, h, WALLS, shrink=.95, clear=.06, layer=1, gap=0)
            if top and rng.random() < dens * (.3 + .8 * q):
                h = min(H * .9, U(1.2, 3.5) + 3 * q * rng.random())
                if top == "g":
                    go("난간벽 물때", "wearg", range(8, 12), P(a, y1 - h / 2 - .02), n, UP, w * .7, h, WALLS, shrink=.95, clear=.06, layer=1, gap=0)
                else:
                    go("흐린 물때", "wearw", range(8, 12), P(a, U(y0 + h / 2, y1 - h / 2)), n, UP, w * .6, h, WALLS, shrink=.95, clear=.06, layer=1, gap=0)
            t += w * U(.5, 1.1)
        for (p, q_, lo, hi) in ops:                                      # 창턱·문 위 아래로 흐른 물때
            if lo - y0 > 1.2 and rng.random() < .75:
                w = (q_ - p) * U(.5, 1.0); h = min(lo - y0 - .6, U(1.5, 5)); go("창 밑 물때", "wearg", range(8, 12), P(U(p + w / 2, q_ - w / 2) if q_ - p > w else (p + q_) / 2, lo - h / 2 - .5), n, UP, w, h, WALLS, shrink=.95, clear=.06, layer=1, gap=0)
        if leak and rng.random() < leak:                                 # 천장에서 샌 물
            w = U(2, 6); h = min(H * .8, U(2, 6)); go("샌 물", "wearw", range(8, 12), P(U(a0 + 1, a1 - 1), y1 - h / 2 - .05), n, UP, w, h, WALLS, shrink=.95, clear=.06, layer=1, gap=0)
        for _ in range(int(ln * 3)):
            d = size(.7, 4); h = min(H * .9, d * U(.6, 1.1)); a = U(a0, a1); pt = P(a, U(y0 + h / 2, y1 - h / 2))
            if rng.random() < .25 + TU.patchy(pt[0], pt[2], key=key + 5, scale=.08):
                go("벽 벗겨짐", "wearw", range(12, 16), pt, n, UP, d, h, WALLS, clear=.06, layer=2, gap=.2)
    # 바닥
    for i, r in enumerate(ROWS):
        nm = r[0]
        if r[1] not in ("slab", "pave", "sand", "roof", "rubble") or "기둥" in nm or "테두리" in nm or "정자" in nm:
            continue
        out = any(k in nm for k in ("옥상", "옥탑", "베란다", "마당", "모래", "떨어진", "늘어진", "차양", "현관 바닥"))
        if "모래" in nm:
            flat(r, 1.2, i, oil=0, moss=.6, dust=1.2, big=.6)
        elif "옥상" in nm or "옥탑" in nm or "늘어진" in nm or "차양" in nm:
            flat(r, 2.2, i, oil=.2, moss=2.2, dust=1.0)
        elif out:
            flat(r, 2.2, i, oil=.4, moss=1.6, dust=1.3)
        else:
            flat(r, 1.8, i, oil=.15, moss=.25, dust=1.5)                # 집 안 장판·욕실·계단 참
        if not ROT(r) and r[1] == "slab" and r[3] - r[6] / 2 > G + 2:   # 천장 얼룩 (윗집 물 샘)
            x0, x1, y0, y1, z0, z1 = EXT(r); ar = (x1 - x0) * (z1 - z0) / 1000.0
            for _ in range(int(ar * 3 + rng.random())):
                d = size(2, 9); go("천장 얼룩", "wearg", range(4, 8), (U(x0, x1), y0, U(z0, z1)), (0, -1, 0), (math.cos(U(0, 6.3)), 0, math.sin(U(0, 6.3))), d, d * U(.6, 1), ("ceil",), layer=0, gap=.3)
    # 벽 기록 (층마다 벽 한 줄)
    seen = set()
    for k, (bn, bx, bz, name, kind, ax, t0, t1, a0, a1, y0, y1, ops, glass, mir) in enumerate(WREC):
        key = (bn, name, ax, t0, t1, a0, a1, y0)
        if key in seen:
            continue
        seen.add(key); allop = list(ops) + list(glass)
        def flip(a):
            return W - a if mir else a
        cx, cz = bx + W / 2, bz + D / 2; floor1 = abs(y0 - FL[0]) < .1
        if ax == "u":                                                    # x 따라 긴 벽, 면은 z = bz + t
            xa, xb = sorted((bx + flip(a0), bx + flip(a1)))
            o2 = [tuple(sorted((bx + flip(p), bx + flip(q)))) + (lo, hi) for p, q, lo, hi in allop]
            for zc, s in ((bz + t0, -1), (bz + t1, 1)):
                outside = kind == "brick" and (zc - cz) * s > 0
                P = lambda a, y, zc=zc, s=s: (a, y, zc + s * .0)
                wall(P, (0, 0, s), xa, xb, y0, y1, 2.0 if outside else 1.3, 100 + k * 2 + (s > 0), foot=floor1 or not outside, top="w" if outside else None, ops=o2 if outside else (), leak=0 if outside else .35)
        else:                                                            # z 따라 긴 벽, 면은 x = bx + t
            ta, tb = sorted((flip(t0), flip(t1)))
            o2 = [(bz + p, bz + q, lo, hi) for p, q, lo, hi in allop]
            for xc, s in ((bx + ta, -1), (bx + tb, 1)):
                outside = kind == "brick" and (xc - cx) * s > 0
                P = lambda a, y, xc=xc: (xc, y, a)
                wall(P, (s, 0, 0), bz + a0, bz + a1, y0, y1, 2.0 if outside else 1.3, 300 + k * 2 + (s > 0), foot=floor1 or not outside, top="w" if outside else None, ops=o2 if outside else (), leak=0 if outside else .35)
    # 기록 밖 벽돌 상자 (담·난간벽·현관 벽·차양 기둥): 네 옆면
    wn = {r_[0] + " " + r_[3] for r_ in WREC}
    for i, r in enumerate(ROWS):
        if r[1] not in ("brick", "plaster") or r[0] in wn or ROT(r):
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r); para = "난간벽" in r[0] or "담" in r[0]
        top = "g" if para else "w"; foot = not ("난간벽" in r[0])
        wall(lambda a, y, z0=z0: (a, y, z0), (0, 0, -1), x0, x1, y0, y1, 1.6, 600 + i * 4, foot=foot, top=top)
        wall(lambda a, y, z1=z1: (a, y, z1), (0, 0, 1), x0, x1, y0, y1, 1.6, 601 + i * 4, foot=foot, top=top)
        wall(lambda a, y, x0=x0: (x0, y, a), (-1, 0, 0), z0, z1, y0, y1, 1.6, 602 + i * 4, foot=foot, top=top)
        wall(lambda a, y, x1=x1: (x1, y, a), (1, 0, 0), z0, z1, y0, y1, 1.6, 603 + i * 4, foot=foot, top=top)
    A.finish(col)
    for o in col.objects:
        if o.name.startswith("VillaWear"):
            o.data.materials[0].diffuse_color = {"f": (.24, .20, .14, 1), "w": (.40, .36, .30, 1), "g": (.33, .28, .20, 1)}[o.name[-1]]
    return "낡음 조각 %d (못 놓음 %d) %s" % (S.n, S.miss, rep)


VIEWS = {"1_n": ((-150, 150, -2120), (-185, 122, -2030)), "2_sw": ((-185, 132, -1945), (-140, 114, -1995)), "3_play": ((-186, 122, -2068), (-186, 106, -2020)),
         "4_room": ((-262, 110, -1984), (-240, 109.5, -2005)), "5_roof": ((-300, 175, -1960), (-250, 150, -2010)),
         "6_ramp_s": ((-152, 114, -1949), (-148, 110, -1985)), "7_ramp_w": ((-196, 116, -1986), (-150, 110, -1986)), "8_ramp_nw": ((-182, 120, -2016), (-152, 110, -1990))}


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if "check" in args:
        LEDGER.reset("report")
        print("BUILD", build(cull=False), flush=True)
        try:
            print("LEDGER", str(LEDGER.summary())[:int(os.environ.get("LDG", "3000"))], flush=True)
        except Exception as e:
            print("LEDGER 오류", e, flush=True)
        LEDGER.reset("off")
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read(), globals())
        kinds = {}
        for o in bpy.data.collections["Villa"].objects:
            k = o.name.rsplit("_", 1)[0]; kinds.setdefault("VillaFrame" if "Frame" in k else k, []).append(o)
        for obs in kinds.values():
            if len(obs) > 1:
                with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
                    bpy.ops.object.join()
        print("OVER", check_overlaps(["Villa"], limit=int(os.environ.get("OVL", "50"))), flush=True)
    print("BUILD", build(), flush=True)
    if "check" in args:
        print("STAND", stand_check(bpy.data.collections["Villa"]), flush=True)
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        print("COPL", check_coplanar(["Villa"], limit=int(os.environ.get("OVL", "25"))), flush=True)
    if ("export" in args or "prev" in args) and os.environ.get("NOWEAR") is None:
        print("STEP 낡음 조각", flush=True); print("WEAR", wear(bpy.data.collections["Villa"]), flush=True)
    if "export" in args:
        print(export(), flush=True)
    if "prev" in args:
        bpy.context.scene.view_settings.exposure = 1.1; preview(args[args.index("prev") + 1])
