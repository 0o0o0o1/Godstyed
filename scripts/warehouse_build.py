# 물류 창고 메시 (2026-12-21, docs/zones/Town_이어서할일.md ⑦-24)
# 실행: D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/warehouse_build.py -- check|export|prev <그림 폴더>
#   check = 겹침(종류별 + 자리 장부) · 같은 면 · 밟는 면 높이,  export = exports/Warehouse.fbx + Warehouse_centers.json,  prev = 미리보기 (VIEW=1_se,2_ne 로 골라 찍기)
# 수치는 scripts/warehouse_layout.py 하나. ROWS = Studio 에 세운 상자 400 (exports/town2_warehouse.lua 와 같은지 시작할 때 대조).
#   원점 ORG (−603, 24.5, −1819), 회전 없음. 로컬 = 월드 − 원점, Blender = (−lx, lz, ly). MeshPart CFrame = 원점CF * CFrame.new(centers).
# 도우미 = parking_build.py 의 `if __name__` 앞까지 exec (Acc·obox·prism·tube_path·Fr·chunk·jag·pshell·cull_hidden·Scatter …), 표·UV 만 바꿔 씀.
# 짓는 법: 바닥·콘크리트 벽·사무실·데크 = 칸 격자 한 덩어리 / 골판 = 장마다 따로 (patch: 찌그러짐·찢김·빠짐) / 나머지 = 상자 모형 줄마다 그 자리에.
# 재질 이름은 글자만. 골판 UV: 벽 v = (높이 − 34.5) / 18 (동·서 벽 / 28), 지붕 v = 용마루 0 → 처마 1, u = 12 스터드 한 타일, 장마다 골 간격 단위로 엇갈림.
import sys, math, random, json, os, re
sys.path.insert(0, r"D:\god\scripts")
_src = open(r"D:\god\scripts\parking_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0]
exec(_src, globals())
import warehouse_layout as Y

# ---------------- 수치 (layout 그대로) ----------------
WALLS = {}
_wall2 = Y.wall2
def _rec(name, ax, t0, t1, u0, u1, ops=(), glass=()):
    WALLS[name] = (ax, t0, t1, u0, u1, list(ops), list(glass)); _wall2(name, ax, t0, t1, u0, u1, ops, glass)
Y.wall2 = _rec
random.seed(24)                                                          # 선반 짐은 전역 random → 한 번만 지어 얼려 둠
ROWS = [tuple(r) for r in Y.build()]
Y.wall2 = _wall2


def same_as_studio():
    src = open(r"D:\god\exports\town2_warehouse.lua", encoding="utf-8").read()
    got = re.findall(r'^\{"([^"]+)","([^"]+)",([-\d.,]+)\}', src, re.M)
    assert len(got) == len(ROWS), "줄 수 %d / %d" % (len(got), len(ROWS))
    for g, r in zip(got, ROWS):
        assert g[0] == r[0] and g[1] == r[1] and all(abs(float(a) - b) < .0011 for a, b in zip(g[2].split(","), r[2:])), (g, r)
    return len(got)


G, F, M, X0, X1, Z0, Z1, T = Y.G, Y.F, Y.M, Y.X0, Y.X1, Y.Z0, Y.Z1, Y.T
EAVE, RIDGE, ZR, BASE, BAY, FX, PIT, OX, OZ = Y.EAVE, Y.RIDGE, Y.ZR, Y.BASE, Y.BAY, Y.FX, Y.PIT, Y.OX, Y.OZ
CP, SP, TP = math.cos(PIT), math.sin(PIT), math.tan(PIT)
xi0, xi1, zs, zn = X0 + T, X1 - T, Z0 - T, Z1 + T
P0 = 24.8                                                                # 달개 바닥
ORG = (-603.0, G, -1819.0)
RL = (Z0 + 2 - ZR) / CP                                                  # 지붕 한 면 길이
ROWN = lambda s: [r for r in ROWS if r[0].startswith(s)]
EXT = lambda r: (r[2] - r[5] / 2, r[2] + r[5] / 2, r[3] - r[6] / 2, r[3] + r[6] / 2, r[4] - r[7] / 2, r[4] + r[7] / 2)

RGB = {"conc": (.60, .58, .53), "floor": (.46, .46, .44), "sheet": (.46, .53, .55), "sheetb": (.56, .60, .58), "sheetr": (.46, .30, .21), "roof": (.50, .37, .29),
       "roofb": (.55, .45, .38), "roofr": (.38, .22, .15), "sky": (.75, .80, .72), "glass": (.62, .74, .74), "steel": (.36, .30, .27), "trim": (.40, .43, .44),
       "core": (.74, .71, .62), "lino": (.50, .48, .42), "deck": (.38, .39, .40), "rail": (.74, .60, .20), "step": (.52, .51, .48), "rack": (.20, .32, .52),
       "shelf": (.72, .38, .18), "board": (.60, .50, .36), "wood": (.56, .44, .30), "box": (.66, .53, .36), "wrap": (.62, .66, .66), "drum": (.22, .38, .46),
       "fork": (.80, .62, .16), "dark": (.09, .09, .10), "rubber": (.08, .08, .08), "metal": (.44, .45, .46), "truck": (.56, .27, .22), "trucki": (.62, .60, .55),
       "door": (.70, .55, .24), "road": (.34, .34, .34), "rubble": (.52, .49, .44), "rebar": (.42, .24, .16), "hazard": (.82, .66, .16), "sign": (.20, .34, .48),
       "num": (.88, .86, .78), "lamp": (.86, .86, .80), "paint": (.86, .72, .22)}
UVSC = {"conc": (9., 9.), "floor": (16., 16.), "core": (12., 12.), "lino": (12., 12.), "deck": (8., 8.), "step": (8., 8.), "road": (16., 16.), "rubble": (9., 9.),
        "steel": (6., 6.), "metal": (6., 6.), "trim": (6., 6.), "truck": (8., 8.), "trucki": (8., 8.), "door": (6., 6.), "rebar": (7., 7.)}
PANEL = {}
SEE_THROUGH = ("glass", "sky")
CM.clear()
FLC, BASEC, CORC, DKC, LINC, STC, ORC = (_c(*t) for t in (("floor", "conc", "conc"), ("conc", "conc", "conc"), ("core", "core", "core"), ("deck", "steel", "steel"),
                                                        ("lino", "steel", "steel"), ("step", "step", "step"), ("metal", "core", "core")))
EDGE = []                                                                # 동쪽 구멍 아랫변 (z0, z1, 높이)
LOOSE = []                                                               # 충돌 없는 장식 이름 (인수인계용)


def planar_uv(mat, bp, n):
    """평면마다 UV 시작·뒤집기를 다르게 (tile_uv.shift)."""
    su, sv = UVSC.get(mat, (4.0, 4.0)); flat = abs(n.z) > 0.7
    if flat:
        uv = [(c.x / su, c.y / sv) for c in bp]
    else:
        t = Vector((-n.y, n.x, 0.0)).normalized(); uv = [(c.dot(t) / su, c.z / sv) for c in bp]
    if mat in ("conc", "floor", "core", "lino", "deck", "road", "steel", "truck", "trucki", "box", "wood", "board", "metal"):
        step = {"deck": (.125, .125), "lino": (1 / 6, 1 / 6)}.get(mat, (0, 0))
        key = (mat, round(n.x, 2), round(n.y, 2), round(n.z, 2), round(bp[0].dot(n) + .137, 1 if mat in ("box", "wood", "board") else 0))
        f = TU.shift(key, (0, None) if mat == "core" and not flat else step, (True, not (mat == "core" and not flat)))
        uv = [f(u, v) for u, v in uv]
    return uv


# ---------------- 골판 한 장 ----------------
def patch(A, mat, fr, u0, u1, lo, hi, P, rows=1, fn=None, d=.35, t=.08, vscale=None, key=None, phase=0.0):
    """fr = (O, U, N, W). 물결 방향 U, 골은 W 를 따라 곧음. lo·hi = W 쪽 끝 (수 또는 u 의 함수), fn(u, w) → (du, dn, dw) 휨·찢김.
    앞뒤 두 겹 + 가장자리 두께. 장마다 떨어진 덩어리."""
    O, U, N, W = (Vector(v) for v in fr)
    L = lo if callable(lo) else (lambda u: lo); H = hi if callable(hi) else (lambda u: hi)
    us = {u0, u1}
    k0 = math.floor((u0 - phase) / P) - 1
    for k in range(k0, k0 + int((u1 - u0) / P) + 4):
        for f in (.15, .35, .65, .85):
            uu = phase + (k + f) * P
            if u0 + .05 < uu < u1 - .05:
                us.add(uu)
    us = sorted(us); sg = 1 if U.cross(W).dot(N) > 0 else -1
    key = key if key is not None else (mat, round(u0, 2), round(L(u0), 2), tuple(round(v, 1) for v in O))
    su = math.floor(TU.h01(key, "u") * 9) * P / 12.0; vs = vscale or (lambda w: w / 18.0); fv = TU.h01(key, "f") < .5
    R = []
    for u in us:
        a, b = L(u), H(u); col = []
        for r in range(rows + 1):
            w = a + (b - a) * r / rows
            du, dn, dw = fn(u, w) if fn else (0, 0, 0)
            c = O + U * (u + du) + N * (wave(u, P, d, phase) + dn) + W * (w + dw)
            col.append((c + N * (t / 2), c - N * (t / 2), ((-u if fv else u) / 12.0 + su, vs(w))))
        R.append(col)
    q = lambda *p: [tuple(v) for v in p]
    for i in range(len(us) - 1):
        for r in range(rows):
            a, b, c, e = R[i][r], R[i + 1][r], R[i + 1][r + 1], R[i][r + 1]
            nr = (c[0] - a[0]).cross(e[0] - b[0]) * sg; uv = [a[2], b[2], c[2], e[2]]
            if nr.length < 1e-6:
                continue
            A.face(mat, q(a[0], b[0], c[0], e[0]), tuple(nr), uv=uv); A.face(mat, q(a[1], b[1], c[1], e[1]), tuple(-nr), uv=uv)
        for r, s in ((0, -1), (rows, 1)):
            a, b = R[i][r], R[i + 1][r]
            A.face(mat, q(a[0], b[0], b[1], a[1]), tuple(W * s), uv=[a[2], b[2], b[2], a[2]])
    for i, s in ((0, -1), (len(us) - 1, 1)):
        for r in range(rows):
            a, b = R[i][r], R[i][r + 1]
            A.face(mat, q(a[0], b[0], b[1], a[1]), tuple(U * s), uv=[a[2], b[2], b[2], a[2]])


def vjag(rng, amp, step=.33):
    """u → 들쭉날쭉한 값 (같은 u 는 늘 같은 값)."""
    k = rng.random()
    return lambda u: amp * TU.h01(k, round(u / step))


def pick(rng, base, x, z, key):
    """장마다 바랜 정도: 녹슨 장은 몰려 있게."""
    q = TU.patchy(x, z, key=key, scale=.05)
    return base + ("r" if rng.random() < .06 + .5 * q * q else "b" if rng.random() < .3 else "")


# ---------------- 칸 격자: 바닥·콘크리트 벽·사무실·데크 ----------------
def grid(rng):
    cuts = []
    for r in ROWS:
        n, k = r[0], r[1]
        if abs(r[8]) + abs(r[9]) + abs(r[10]) > .01:
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r)
        if k == "floor":
            gadd(FLC, X1 if n == "달개 바닥" else x0, x1, y0, y1, z0, z1)
        elif k == "base":
            gadd(BASEC, x0, x1, y0, y1, z0, z1)
            if n.startswith("달개"):                                      # 부서진 벽 윗변
                ax = x1 - x0 > z1 - z0; a, e = (x0, x1) if ax else (z0, z1)
                while a < e - .1:
                    b = min(e, a + rng.uniform(.7, 2.2)); dy = rng.uniform(0, .75)
                    if dy > .15:
                        cuts.append((a, b, y1 - dy, y1, z0, z1) if ax else (x0, x1, y1 - dy, y1, a, b))
                    a = b
        elif k == "core":
            gadd(CORC, x0, x1, y0, y1, z0, z1)
        elif k == "deck":
            gadd(ORC if n == "사무실 지붕" else DKC, x0, x1, y0, y1, z0, z1)
        elif k == "step" and "문" in n:
            gadd(STC, x0, x1, y0, y1, z0, z1)
    # 사무실 안 2층 바닥 = 장판 (기둥 구멍은 그대로 비어 있게 기둥 사이만)
    cx = [c for c in FX if xi0 < c < OX]
    edges = [xi0] + [v for c in cx for v in (c - .6, c + .6)] + [OX - T]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        gadd(LINC, a, b, M - 1, M, zn if i % 2 == 0 else zn + 1.6, OZ - T)
    # 동쪽 벽: 상판이 뚫은 자리 아랫변 + 드나드는 구멍 옆변을 깨진 홈으로
    a = -1857.9
    while a < -1822.4:
        b = min(-1822.2, a + rng.uniform(.6, 2.0)); dy = rng.choice((0, .25, .5, .8)) * rng.uniform(.7, 1.2)
        if dy:
            cuts.append((xi1, X1, 31 - dy, 31, a, b))
        EDGE.append((a, b, 31 - dy)); a = b
    for (z, s, mx) in ((-1821.0, -1, .3), (-1805.0, 1, .8)):
        y = F + .4
        while y < BASE - .3:
            b = min(BASE, y + rng.uniform(.5, 1.5)); dz = rng.uniform(.1, mx)
            cuts.append((xi1, X1, y, b, *sorted((z, z + s * dz)))); y = b + rng.choice((0, 0, .4))
    for c in cuts:
        gcut(*c)


# ---------------- 골판 벽 + 안쪽 띠장 + 문틀·창틀 ----------------
NV = {"남쪽 벽": (0, 0, 1), "북쪽 벽": (0, 0, -1), "서쪽 벽": (-1, 0, 0), "동쪽 벽": (1, 0, 0)}
FRW = .3                                                                 # 문틀 폭 (벽 안쪽에 둠 → 열린 폭은 그대로)
roofy = lambda z: RIDGE - abs(z - ZR) * TP


def walls(AS, AD, AG, rng):
    for wi, (name, (ax, t0, t1, u0, u1, ops, glass)) in enumerate(WALLS.items()):
        A = AS[name]; n = NV[name]; end = ax == "z"; east = name == "동쪽 벽"
        tout = {"남쪽 벽": Z0, "북쪽 벽": Z1, "서쪽 벽": X0, "동쪽 벽": X1}[name]
        if ax == "x":
            u0, u1 = u0 + T, u1 - T                                      # 모서리는 모서리 기둥
        O = (0, 0, tout) if ax == "x" else (tout, 0, 0); U = (1, 0, 0) if ax == "x" else (0, 0, 1)
        fr = (tuple(Vector(O) - Vector(n) * .22), U, n, (0, 1, 0))
        nP = round((u1 - u0) / 3.93); W = (u1 - u0) / nP; P = W / 3
        tears = [o for o in ops] if east else []
        holes = [(p - FRW, q + FRW, a - FRW, c + FRW) for (p, q, a, c) in (list(glass) + ([] if east else [o for o in ops if o[3] > BASE]))] + tears
        # 윗변: 남·북 = 처마, 서 = 박공, 동 = 남쪽 반만 박공
        top = (lambda u: EAVE - .03) if not end else (lambda u: roofy(u) - .2) if not east else (lambda u: roofy(u) - .2 if u >= ZR - .01 else EAVE - .1)
        vs = (lambda w: (w - BASE) / 28.0) if end else (lambda w: (w - BASE) / 18.0)
        gone = set(rng.sample(range(2, nP - 2), 2)) if not east else set()
        for i in range(nP):
            ua, ub = u0 + W * i, u0 + W * (i + 1)
            brk = sorted({ua, ub} | {min(max(v, ua), ub) for h in holes for v in h[:2]} | ({ZR} if end and ua < ZR < ub else set()))
            for a, b in zip(brk, brk[1:]):
                if b - a < .12:
                    continue
                m = (a + b) / 2; sp = []; y = BASE + .06
                for h in sorted([h for h in holes if h[0] < m < h[1]], key=lambda h: h[2]):
                    if h[2] > y + .1:
                        sp.append((y, h[2] - .02, "cut"))
                    y = max(y, h[3] + .02)
                if y < top(m) - .3:
                    sp.append((y, None, "top"))
                for (ya, yb, kind) in sp:
                    key = (name, i, round(a, 1), round(ya, 1)); r = TU.h01(key, "k"); zc = (m, tout) if ax == "x" else (tout, m)
                    mat = pick(rng, "sheet", *zc, 30 + wi); lo, hi, rows, fn = ya, (top if yb is None else yb), 1, None
                    if i in gone and ya < BASE + 1 and yb is None:        # 위쪽이 떨어져 나간 장 (띠장이 보임)
                        j = vjag(rng, 1.3); hi = lambda u, j=j: 42.0 + (i % 3) * 1.6 + j(u); r = 1
                    eds = [e for h in tears for e in h[:2] if min(abs(a - e), abs(b - e)) < .05 and not (ya > 40 and h[0] > -1822)]
                    if eds and yb is None:           # 찢긴 자리 옆: 안쪽(−n)으로 말리고 들쭉날쭉
                        e = min(eds, key=lambda e: abs(m - e)); sgn = 1 if m > e else -1; rows = 14; wmax = 40.0 if e > -1821.5 else 99
                        jj = {k: TU.h01(key, k) for k in range(80)}
                        bb = b if sgn < 0 else a; sw = b - a
                        def fn(u, w, bb=bb, jj=jj, sgn=sgn, sw=sw, up=ya > 40, wmax=wmax):
                            q = max(0.0, 1 - abs(u - bb) / max(sw, .5)) ** 2 if w < wmax else 0; k = jj[int((w - BASE) * 2.1) % 80]
                            return (sgn * q * (k * 1.1 - .25) * (1 if sw > 1.5 else .4), -q * (.15 + .9 * k) if up or sw > .9 else 0.0, 0)
                    elif r < .16 and (yb is None or yb - ya > 3) and not tears:   # 안으로 눌린 자국 (띠장 사이)
                        cy = 37.3 if ya < 35 and not (36 < ya < 40) else 43.2; cu = m + (TU.h01(key, "c") - .5) * 2; dep = .15 + .2 * TU.h01(key, "d"); rows = 14
                        fn = lambda u, w, cy=cy, cu=cu, dep=dep: (0, -dep * math.exp(-((u - cu) / 1.1) ** 2 - ((w - cy) / .95) ** 2), 0)
                    elif r < .30 and ya < BASE + 1 and yb is None and not (name == "남쪽 벽" and b > -582):   # 아래 끝이 풀려 밖으로 들림
                        rows = 6; cu = a if TU.h01(key, "s") < .5 else b; dep = .5 + .8 * TU.h01(key, "d")
                        fn = lambda u, w, cu=cu, dep=dep: (0, dep * max(0, 1 - (w - BASE) / 4.5) ** 2 * max(0, 1 - abs(u - cu) / 3.9), 0)
                        j = vjag(rng, .5); lo = lambda u, j=j: BASE + .36 + j(u)
                    if r > .86 and ya < BASE + 1 and fn is None:         # 밑단이 삭아 없어진 장
                        j = vjag(rng, 1.1, .5); lo = lambda u, j=j: BASE + .06 + max(0, j(u) - .25)
                    if tears and yb is None and m < -1858 or tears and -1822 < m < -1821:
                        j = vjag(rng, 5.0 if m > -1830 else 2.5, .6); hi = lambda u, j=j: EAVE - .6 - j(u)
                    if b - a < .4 and fn is None and rows == 1 and (yb is not None and yb - ya < .3):
                        continue
                    patch(A, mat, fr, a + .02, b - .02, lo, hi, P, rows, fn, vscale=vs, key=key, phase=u0)
        # 띠장 (안쪽 수평 앵글) · 밑 물끊기
        Q = lambda u, y, nn: tuple(Vector(O) + Vector(U) * u + Vector(n) * nn + Vector((0, y, 0)))
        def ubox(B_, mats, a, b, y0, y1, n0, n1):
            p, q = Q(a, y0, n0), Q(b, y1, n1); box(B_, mats, *sorted((p[0], q[0])), y0, y1, *sorted((p[2], q[2])))
        def runs(y0, y1, a=u0, b=u1, pad=.03):
            gp = pad if east else .03; cut = sorted([(h[0] - gp, h[1] + gp) for h in holes if h[2] - .05 < y1 and h[3] + .05 > y0])
            out, c = [], a
            for (p, q) in cut:
                if p > c + .1:
                    out.append((c, min(p, b)))
                c = max(c, q)
            if b > c + .1:
                out.append((c, b))
            return [o for o in out if o[1] - o[0] > .3]
        for yg in (40.3, 46.0, 51.0) + ((55.8,) if end else ()):
            a, b = (u0, u1) if yg < 53 else ((ZR if east else ZR - 25), ZR + 25)
            for (p, q) in runs(yg - .15, yg + .15, a, b, 4.0):
                if east and yg > 41 and p < -1858 + .1:
                    continue
                ubox(AD, "steel", p + .02, q - .02, yg - .15, yg + .15, -.97, -.66)
                ubox(AD, {"*": "steel"}, p + .02, q - .02, yg - .15, yg - .07, -.65, -.56)
        back = {(0, 0, 1): "-z", (0, 0, -1): "+z", (1, 0, 0): "-x", (-1, 0, 0): "+x"}[n]
        for (p, q) in runs(BASE - .3, BASE + .25):
            c = p
            while c < q - .2:                                            # 물끊기: 토막마다 끊기고 몇 개는 없음
                e = min(q, c + rng.uniform(6, 13)); e = q if q - e < 2 else e
                if rng.random() < .85:
                    ubox(AD, {"*": "trim", back: None}, c + .03, e - .03, BASE - .3, BASE + .25, 0, .12)
                c = e
        # 문틀 · 창틀 (벽 두께 속)
        for (p, q, a, c) in ([] if east else [o for o in ops if o[3] > BASE]):
            y0 = BASE + .01
            for (s0, s1) in ((p - FRW + .01, p), (q, q + FRW - .01)):
                ubox(AD, {"*": "steel", "-y": None}, s0, s1, y0, c, -.99, .06)
            ubox(AD, "steel", p - FRW + .01, q + FRW - .01, c + .01, c + FRW, -.99, .06)
        for (p, q, a, c) in glass:
            for (s0, s1) in ((p - FRW + .01, p), (q, q + FRW - .01)):
                ubox(AD, "trim", s0, s1, a, c, -.8, .06)
            ubox(AD, "trim", p - FRW + .01, q + FRW - .01, c + .01, c + FRW, -.8, .06); ubox(AD, "trim", p - FRW + .01, q + FRW - .01, a - FRW, a - .01, -.8, .14)
            nu = max(2, round((q - p) / 3)); ym = (a + c) / 2
            for k in range(1, nu):
                x = p + (q - p) * k / nu; ubox(AD, {"*": "trim", "-y": None, "+y": None}, x - .08, x + .08, a, c, -.58, -.42)
            for k in range(nu):
                xa, xb = p + (q - p) * k / nu + (.09 if k else .01), p + (q - p) * (k + 1) / nu - (.09 if k < nu - 1 else .01)
                ubox(AD, "trim", xa, xb, ym - .06, ym + .06, -.56, -.44)
                for (ya, yb) in ((a + .01, ym - .07), (ym + .07, c - .01)):
                    r = rng.random()
                    if r < .42:
                        pane(AG, Q, n, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
                    elif r < .8:                                         # 깨진 유리: 모서리에 남은 조각
                        w, h = xb - xa, yb - ya
                        pane(AG, Q, n, [(xa, ya), (xa + w * rng.uniform(.5, .95), ya), (xa + w * rng.uniform(.2, .4), ya + h * rng.uniform(.2, .5)), (xa, ya + h * rng.uniform(.5, .95))])
                        if rng.random() < .6:
                            pane(AG, Q, n, [(xb, yb), (xb - w * rng.uniform(.3, .6), yb), (xb - w * .15, yb - h * rng.uniform(.2, .4)), (xb, yb - h * rng.uniform(.4, .8))])
    # 모서리 기둥 (1 × 1)
    for (x, z) in ((X0, Z0 - T), (X1 - T, Z0 - T), (X0, Z1), (X1 - T, Z1)):
        ne = x > -600 and z == Z1
        box(AD, {"*": "trim", "-y": None}, x + .01, x + T - .01, BASE + .01, EAVE - (4.2 if ne else .05), z + .01, z + T - .01)


def pane(A, Q, n, pts, t=.05):
    for nn, s in ((-.5 + t / 2, 1), (-.5 - t / 2, -1)):
        A.face("glass", [Q(u, y, nn) for u, y in pts], tuple(s * v for v in n))


# ---------------- 지붕 ----------------
def rp(x, s, u, n):
    """지붕 면 위 점: x, 남(+1)/북(−1), 용마루에서 잰 길이 u, 면에서 위로 n."""
    return (x, RIDGE - u * SP + n * CP, ZR + s * (u * CP + n * SP))


def roof(AR_, AD, rng):
    bands = ((.16, .4 * RL - .02, "roof"), (.4 * RL + .02, .6 * RL - .02, "sky"), (.6 * RL + .02, RL, "roof"))
    for s in (1, -1):
        A = AR_[s]; fr = ((0, RIDGE + .49 * CP, ZR + s * .49 * SP), (1, 0, 0), (0, CP, s * SP), (0, -SP, s * CP))
        for i in range(6):
            xa, xb = X0 + BAY * i - (1.5 if i == 0 else 0), X0 + BAY * (i + 1) + (1.5 if i == 5 else 0)
            W = (xb - xa) / 5; P = W / 3; torn = i == 5 and s == -1
            for j in range(5):
                a, b = xa + W * j + .02, xa + W * (j + 1) - .02; m = (a + b) / 2
                for bi, (u0, u1, kd) in enumerate(bands):
                    key = ("roof", s, i, j, bi); r = TU.h01(key, "r"); lo, hi, rows, fn = u0, u1, 1, None
                    if torn and bi:
                        continue
                    if kd == "sky":
                        if r < .24:
                            continue                                     # 채광판 빠짐
                        if r < .5:                                       # 반쯤 깨짐
                            jg = vjag(rng, 3.2, .4); cutl = u0 + (u1 - u0) * (.35 + .4 * TU.h01(key, "c")); hi = lambda u, jg=jg, c=cutl: c + jg(u) * .6
                        mat = "sky"
                    else:
                        mat = pick(rng, "roof", m, ZR + s * (u0 + u1) / 2, 40 + s)
                        if r < .045 and not torn:
                            continue
                        if torn:                                         # 뜯긴 칸: 아래 끝이 찢기고 처짐
                            jg = vjag(rng, 3.4, .5); hi = lambda u, jg=jg: u1 - .3 - jg(u); rows = 9; dep = .5 + 1.6 * TU.h01(key, "d")
                            fn = lambda u, w, dep=dep: (0, -dep * min(1, max(0, (u - xa - .8) / 2.5)) * max(0, (w - 14.3) / 4) ** 2, 0)
                        elif i == 4 and s == -1 and j == 4 and bi == 2:   # 뜯긴 칸 옆 장: 옆변이 들려 말림
                            rows = 7; jk = vjag(rng, 1.0, .9)
                            fn = lambda u, w, jk=jk: (-(u > b - .1) * jk(w), .9 * max(0, (u - a) / W) ** 3 * (.4 + jk(w * 1.7)), 0)
                        elif r < .17 and bi == 2:                        # 처마 끝이 들림
                            rows = 5; dep = .4 + .9 * TU.h01(key, "d"); cu = a if TU.h01(key, "s") < .5 else b
                            fn = lambda u, w, dep=dep, cu=cu: (0, dep * max(0, (w - u1 + 6) / 6) ** 2 * max(0, 1 - abs(u - cu) / W), 0)
                        elif r > .93:                                    # 삭아서 뚫린 아래 끝
                            jg = vjag(rng, 2.6, .5); hi = lambda u, jg=jg, u1=u1: u1 - jg(u)
                    patch(A, mat, fr, a, b, lo, hi, P, rows, fn, d=.3, vscale=lambda w: w / RL, key=key, phase=xa)
            # 중도리 (서까래 위, 골판 밑)
            for u in (1.0, 6.8, 12.6, .4 * RL, 23.1, .6 * RL, 33.5, 39.3, 45.4):
                pa, pb = xa + .02, xb - .02
                if torn and abs(u - .4 * RL) < .1:
                    continue
                if torn and u > .4 * RL - 1:
                    L = rng.uniform(1.2, 5.5)
                    if u > .4 * RL + 1 and rng.random() < .75:
                        e = pa + L; dr = rng.uniform(.4, 1.6)                  # 서까래 옆에 남은 휜 토막
                        hsweep(AD, "steel", [rp(pa, s, u, .06), rp(pa + L * .5, s, u, .03), rp(e, s, u + rng.uniform(-.3, .3), -dr)], [(0, CP, s * SP)] * 3, .43, .3, .07, .07)
                        continue
                    if u > .4 * RL + 1:
                        continue
                f = [Vector(rp((pa + pb) / 2, s, u, .0625)), Vector((1, 0, 0)), Vector((0, CP, s * SP)), Vector((0, -SP, s * CP))]
                obox(AD, "steel", f[0], f[1], f[2], f[3], (pb - pa) / 2, .2175, .16)
        # 옆 끝 마감 (박공 쪽)
        for (x, uu) in ((X0 - 1.57, RL), (X1 + 1.57, .4 * RL - 2 if s < 0 else RL)):
            obox(AD, "trim", rp(x, s, (uu + .12) / 2, .27), (1, 0, 0), (0, CP, s * SP), (0, -SP, s * CP), .05, .5, (uu - .12) / 2)
    # 용마루 덮개: 토막마다, 하나는 없음
    x = X0 - 1.5; k = 0
    while x < X1 + 1.4:
        e = min(X1 + 1.5, x + rng.uniform(9, 15)); e = X1 + 1.5 if X1 + 1.5 - e < 4 else e; k += 1
        if k != 4:
            w = 1.6; n0, n1 = .73 + .012 * (k % 2), .80 + .012 * (k % 2); yy = lambda u, n: (u * CP + n * SP, RIDGE - u * SP + n * CP)
            a, b = yy(w, n0), yy(w, n1)
            prism(AD, "trim", [(-b[0], b[1]), (-a[0], a[1]), (0, RIDGE + n0 / CP), a, b, (0, RIDGE + n1 / CP)], lambda p, q, t: (t, q, ZR + p), x + .02, e - .02, (1, 0, 0))
        x = e
    # 처마 물받이 (처지고 군데군데 떨어짐) + 선홈통
    R_, r_ = .45, .38; arc = [math.pi + math.pi * q / 6 for q in range(7)]
    prof = [(R_ * math.cos(q), R_ * math.sin(q)) for q in arc] + [(r_ * math.cos(q), r_ * math.sin(q)) for q in arc[::-1]]
    for s in (1, -1):
        zc = (Z0 if s > 0 else Z1) + s * 2.5; x = X0 - 1.4; k = 0; end = X1 + 1.4 if s > 0 else X0 + BAY * 5
        while x < end - 1:
            e = min(end, x + rng.uniform(8, 14)); k += 1; q = rng.random()
            if q > .16:
                d0, d1 = (0, 0) if q > .5 else (0, rng.uniform(.3, 1.6)) if q > .33 else (rng.uniform(.3, 1.2), 0)
                prism(AD, "trim", prof, lambda a, b, t, x=x, e=e, d0=d0, d1=d1: (t, 51.95 + b - d0 - (d1 - d0) * (t - x) / (e - x), zc + a), x + .03, e - .03, (1, 0, 0))
            x = e
        for px in ((-680.5, -664.5) if s > 0 else (-661.0, -606.0)):
            zz = Z0 if s > 0 else Z1; cut = rng.uniform(33, 37) if px == -664.5 or px == -606.0 else G + .3
            pts = [(px, 50.1, zz + s * 2.4), (px, 49.4, zz + s * 2.2), (px, 48.4, zz + s * .55), (px, cut, zz + s * .5)]
            tube_path(AD, "trim", pts, .22, seg=7)
            for yy in (47, 42, 37.8):
                box(AD, "trim", px - .34, px + .34, yy, yy + .2, *sorted((zz + s * .02, zz + s * .26)))
    LOOSE.append("물받이·선홈통")


# ---------------- 철골 뼈대 ----------------
def hprof(d, w, tf, tw):
    """H 단면: 깊이 d 가 둘째 축."""
    a, b, t = w / 2, d / 2, tw / 2
    return [(-a, -b), (a, -b), (a, -b + tf), (t, -b + tf), (t, b - tf), (a, b - tf), (a, b), (-a, b), (-a, b - tf), (-t, b - tf), (-t, -b + tf), (-a, -b + tf)]


def frame_steel(A, rng):
    HP = hprof(1.55, 1.1, .15, .13); HR = hprof(1.8, .95, .14, .12)
    rafter = lambda d: RIDGE - d * TP - 1.1                               # 들보 가운데 높이 (용마루에서 수평 거리 d)
    for k, x in enumerate(FX):
        for s, zc in ((-1, zn + .775), (1, zs - .775)):
            bot = lambda b, zc=zc: rafter(abs(zc + b - ZR)) - .9 / CP - .01
            side = 0 if s < 0 else 6                                     # 벽에 붙는 면 (아랫벽 높이까지만 없음)
            box(A, {"*": "steel", "-y": None, ("-z" if s < 0 else "+z"): None}, x - .85, x + .85, F, F + .12, *sorted((zc - .775, zc + .775)))
            prism(A, {"*": "steel", "cap": None, side: None}, HP, lambda a, b, t, zc=zc, x=x: (x + a, t, zc + b), F + .12, BASE, (0, 1, 0))
            prism(A, {"*": "steel", "cap": None}, HP, lambda a, b, t, zc=zc, x=x, bot=bot: (x + a, BASE if t == 0 else bot(b), zc + b), 0, 1, (0, 1, 0))
            cut = 42.0; bend = None
            if k == 4 and s < 0:                                         # 상판에 맞은 들보: 부러져 처짐
                bend = [(0, 0), (20, 0), (26, -.5), (31, -2.2), (34.5, -4.6)]
            prof = HR
            if bend:
                st = [(d, rafter(d) + dy) for d, dy in bend]
                for (da, ya), (db, yb) in zip(st, st[1:]):
                    prism(A, {"*": "steel", "cap": "steel" if db == st[-1][0] else None}, prof, lambda a, b, t, da=da, ya=ya, db=db, yb=yb: (x + a, (ya if t == 0 else yb) + b / CP, ZR - (da if t == 0 else db)), 0, 1, (0, 0, -1))
                prism(A, "steel", prof, lambda a, b, t: (x + a, rafter(t) + b / CP, ZR - t), 39.0, 42.0, (0, 0, -1))   # 기둥 위에 남은 토막
            else:
                prism(A, {"*": "steel", "cap": None}, prof, lambda a, b, t, s=s: (x + a, rafter(t) + b / CP, ZR + s * t), 0.0, cut, (0, 0, s))
                A.face("steel", [(x + a, rafter(cut) + b / CP, ZR + s * cut) for a, b in HR], (0, 0, s))
    # 벽면 가새 (X 자, 두 줄이 안 닿게 깊이를 다르게)
    for (i, z, s) in ((2, zn, 1), (1, zs, -1), (4, zs, -1)):
        xa, xb = FX[i - 1] + .75, FX[i] - .75
        tube_path(A, "steel", [(xa, 41.0, z + s * .35), (xb, 49.6, z + s * .35)], .09, seg=6); tube_path(A, "steel", [(xa, 49.6, z + s * .62), (xb - (0 if i != 4 else 6), 41.0 + (0 if i != 4 else 2.6), z + s * .62)], .09, seg=6)
    # 매달린 등
    for x in FX[:4]:
        for z in (-1830.5, -1807.5):
            q = rng.random(); yt = rafter(abs(z - ZR)) - .95 / CP
            if q < .2:
                tube_path(A, "dark", [(x, yt, z), (x + .1, yt - 2, z), (x - .1, yt - 4.2, z + .2)], .04, seg=5); continue
            ti = 0 if q < .7 else rng.uniform(-.5, .5); yl = max(47.6, yt - 5.5)
            tube_path(A, "dark", [(x, yt, z), (x + ti, yl + 1.05, z)], .04, seg=5)
            lathe(A, [(0, 1.0, "metal"), (.3, 1.0, "metal"), (.35, .6, "metal"), (1.1, 0, "metal"), (1.02, 0, "lamp"), (.3, .5, None)], rot_to((-ti * .3, 1, 0)), (x + ti, yl, z), seg=10)
    LOOSE.append("매달린 등·가새")


# ---------------- 기둥 받침·난간·계단·다리 끝 ----------------
def posts(A):
    for r in ROWS:
        if r[1] != "steel" or r[0] in ("뼈대 기둥", "뼈대 들보"):
            continue
        x0, x1, y0, y1, z0, z1 = EXT(r); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        px0, px1 = cx - .7, min(cx + .7, OX + .2) if "데크" in r[0] else cx + .7
        box(A, {"*": "steel", "-y": None}, px0, px1, y0, y0 + .12, cz - .7, cz + .7)
        for (dx, dz) in ((-.28, 0), (.28, 0)):                           # ㄷ 형강 두 개를 맞댄 기둥
            box(A, {"*": "steel", "-y": None, "+y": None}, cx + dx - .12, cx + dx + .12, y0 + .12, y1, z0, z1)
        for k in range(4):
            yy = y0 + 1.4 + k * (y1 - y0 - 2.0) / 3.4
            box(A, "steel", cx - .15, cx + .15, yy, yy + .5, z0 + .06, z0 + .14); box(A, "steel", cx - .15, cx + .15, yy, yy + .5, z1 - .14, z1 - .06)


def rails(A, rng):
    for r in ROWN("난간"):
        x0, x1, y0, y1, z0, z1 = EXT(r); al = x1 - x0 > z1 - z0; a, b = (x0, x1) if al else (z0, z1); c = (z0 + z1) / 2 if al else (x0 + x1) / 2
        a += .03; b -= .03; h = y1 - y0
        def bx(p, q, w, ya, yb, drop=()):
            mt = {"*": "rail"}; mt.update({k: None for k in drop})
            box(A, mt, *((p, q, ya, yb, c - w, c + w) if al else (c - w, c + w, ya, yb, p, q)))
        n = max(1, round((b - a) / 3.4)); d = (b - a - .22) / n; ea, eb = ("-x", "+x") if al else ("-z", "+z")
        for i in range(n + 1):
            bx(a + i * d, a + i * d + .22, .11, y0, y1 - .2, ("-y", "+y"))
        for i in range(n):
            p, q = a + i * d + .22, a + (i + 1) * d
            if rng.random() > .12:
                bx(p, q, .06, y0 + 1.75, y0 + 1.9, (ea, eb))
            elif d > 2:                                                   # 한쪽이 빠져 늘어진 중간대
                v = (lambda t, y: (t, y, c)) if al else (lambda t, y: (c, y, t))
                tube_path(A, "rail", [v(p + .04, y0 + 1.8), v(p + d * .45, y0 + 1.2), v(p + d * .72, y0 + .64)], .06, seg=5)
            if rng.random() > .2:
                bx(p, q, .04, y0 + .02, y0 + .5, (ea, eb))
        bx(a, b, .12, y1 - .2, y1)


def stairs(A, AR, rng):
    for nm, sx, zz in (("계단 서", 1, (-1797.0, -1791.0)), ("계단 동", -1, (-1853.0, -1847.5))):
        rows = [r for r in ROWS if r[0] == nm and r[1] == "step"]; z0, z1 = zz
        for r in rows:
            x0, x1, y0, y1, _, _ = EXT(r); bent = rng.random() < .12
            box(A, "deck", x0 + .03, x1 - .03, y1 - .14, y1, z0 + .22, z1 - .22)
            box(A, {"*": "steel", "+y": None}, *((x1 - .13, x1 - .05) if sx > 0 else (x0 + .05, x0 + .13)), y1 - .38, y1 - .14, z0 + .22, z1 - .22)   # 디딤판 앞 턱
        xs0 = -675.0 if sx > 0 else -576.0; xe = xs0 + sx * 1.4 * 15; rr = (M - F) / 16
        line = lambda x: M - rr - abs(x - xs0) / 1.4 * rr                  # 디딤판 앞 모서리 줄
        for zc in (z0, z1 - .18):
            top0, top1 = line(xs0) + .35, line(xe) + .35
            pf = [(xs0 + sx * .02, top0), (xe, top1), (xe, F + .01), (xe - sx * 1.2, F + .01), (xs0 + sx * .02, top0 - 1.35)]
            prism(A, "steel", pf, lambda a, b, t: (a, b, t), zc + .01, zc + .17, (0, 0, 1))
        zz_ = z1 - .1; xa, xb = xs0 + sx * .6, xs0 + sx * (12 if sx > 0 else 9)      # 손잡이: 위쪽 반만 남음
        tube_path(AR, "rail", [(xa, line(xa) + 3.6, zz_), (xb, line(xb) + 3.6, zz_), (xb + sx * 1.1, line(xb) + 2.1, zz_ + .5)], .09, seg=6)
        for k in range(4):
            x = xa + (xb - xa) * k / 3.05
            tube_path(AR, "rail", [(x, line(x) + .37, zz_), (x, line(x) + 3.5, zz_)], .07, seg=5, caps=(False, False))
    LOOSE.append("계단 손잡이")
    # 끊긴 다리 끝: 아래로 꺾인 바닥판 + 찢긴 보
    b0, b1 = -1805.0, -1799.0; P = lambda a, n, b: (-592.0 + .05 + a * math.cos(.95) + n * math.sin(.95) * .99, M - .42 - a * math.sin(.95) + n * math.cos(.95), b0 + b)
    sts = jag(rng, .15, 5.85, .5, 1.1)
    for i in range(len(sts) - 1):
        L0, L1 = (1.2 + 2.6 * TU.h01("br", k) for k in (i, i + 1)); a, b = sts[i], sts[i + 1]
        q = [(0, a), (L0, a), (L1, b), (0, b)]
        A.face("deck", [P(u, .06, v) for u, v in q], (1, 1, 0)); A.face("deck", [P(u, -.06, v) for u, v in q], (-1, -1, 0))
        A.face("deck", [P(L0, .06, a), P(L1, .06, b), P(L1, -.06, b), P(L0, -.06, a)], (1, -1, 0)); A.face("deck", [P(0, .06, a), P(0, .06, b), P(0, -.06, b), P(0, -.06, a)], (-1, 1, 0))
        if i == 0:
            A.face("deck", [P(0, .06, a), P(L0, .06, a), P(L0, -.06, a), P(0, -.06, a)], (0, 0, -1))
        if i == len(sts) - 2:
            A.face("deck", [P(0, .06, b), P(L1, .06, b), P(L1, -.06, b), P(0, -.06, b)], (0, 0, 1))
    # 데크 밑 장선 (다리·북쪽 통로)
    for x in [-658.5 + 3.9 * k for k in range(17)]:
        if not any(abs(x - c) < .9 for c in FX) and x < -593:
            box(A, {"*": "steel", "+y": None}, x - .12, x + .12, M - 1.35, M - .8, b0 + .05, b1 - .05)
    for x in [-658.5 + 3.9 * k for k in range(22)]:
        if not any(abs(x - c) < 1.2 for c in FX) and x < -573:
            box(A, {"*": "steel", "+y": None}, x - .12, x + .12, M - 1.35, M - .8, zn + .05, -1853.05)


# ---------------- 문 · 차양 · 간판 ----------------
def doors(A, rng):
    zm = (zs + Z0) / 2
    def section(c, y0, y1, w, roll=0.0, pitch=0.0):
        f = Fr((c, (y0 + y1) / 2, zm), 0)
        if roll:
            f = Fr((c, (y0 + y1) / 2, zm), 0, ("v", roll))
        elif pitch:
            f = Fr((c, (y0 + y1) / 2, zm), 0, ("u", pitch))
        h = (y1 - y0) / 2 - .02
        f.box(A, "door", -w, w, -.14, .14, -h, h)
        n = 5
        for i in range(n):                                               # 밖으로 도드라진 판
            a, b = -w + 2 * w * i / n + .14, -w + 2 * w * (i + 1) / n - .14
            f.box(A, {"*": "door", "-z": None}, a, b, .14, .21, -h + .25, h - .25)
    c = Y.DOCKS[1]
    for k in range(5):
        section(c, F + .03 + 2.19 * k, F + .03 + 2.19 * (k + 1), 4.95, pitch=(0, 3.0, -2.0, 0, 0)[k])
    c = Y.DOCKS[2]
    section(c, F + 8.8, F + 10.97, 4.95); section(c + .04, F + 6.1, F + 8.3, 4.82, roll=2.6)
    # 감긴 문통 (문 위 안쪽)
    for c, w in [(d, 5.0) for d in Y.DOCKS] + [(sum(Y.RAMP_D) / 2, 5.25)]:
        y = F + 12.3
        cyl(A, "door", (c - w + .1, y, zs - .95), "x", .72, 2 * w - .2, seg=12, caps=(False, False))
        for x in (c - w - .12, c + w - .08):
            box(A, {"*": "steel", "+z": None}, x, x + .2 - .02, y - .9, y + .9, zs - 1.75, zs)
    # 하역문 고무 받이 · 빗금 판
    for i, (c, w) in enumerate([(d, 5.0) for d in Y.DOCKS] + [(sum(Y.RAMP_D) / 2, 5.25)]):
        for s in (-1, 1):
            if i < 4:
                box(A, {"*": "rubber", "-z": None}, c + s * (w - .9) - .45, c + s * (w - .9) + .45, F - 1.8, F - .45, Z0, Z0 + .34)
            a, b = sorted((c + s * (w + .08), c + s * (w + .85)))
            if not (i == 2 and s > 0):                                   # 한 장은 떨어져 나감
                box(A, {"*": "hazard", "-z": None}, a, b, F + .05, BASE - .4, Z0, Z0 + .07)
    for i, c in enumerate(Y.DOCKS):                                      # 하역문 번호판 (UV 가로 1/4 씩)
        f = Fr((c + (.3 if i == 2 else 0), F + 12.1, Z0 + .16), 0, ("v", (0, 0, -9, 0)[i]))
        f.box(A, {"*": "num", "+z": None}, -.85, .85, -.06, .06, -.55, .55)
        A.face("num", [f.p(u, .06, w) for u, w in ((-.85, -.55), (.85, -.55), (.85, .55), (-.85, .55))], tuple(f.v), uv=[((i + q) / 4, v) for q, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
    # 사람 문 · 북문 문짝 (열린 채 기움)
    f = Fr((Y.MAN[0] + .25, F + .04, zs - .12), 78); f.box(A, "door", 0, 5.6, -.1, .1, 0, 7.8)
    f.box(A, "metal", 4.9, 5.3, .11, .25, 3.5, 3.7)
    f = Fr((Y.NEXIT[1] - .2, F + .04, Z1 - .15), 112); f.box(A, "door", 0, 2.9, -.1, .1, 0, 7.8)
    LOOSE.append("사람 문·북문 문짝")
    # 사무실 문짝·창틀
    for y in (F, M):
        f = Fr((-672.9, y + .04, OZ + .12), -115 if y == F else -100); f.box(A, "door", 0, 4.6, -.08, .08, 0, 7.7)
    xa, xb = OX - .72, OX - .28; p, q, a, c = -1848.0, -1830.0, M + 3, M + 8
    box(A, "trim", xa, xb, a + .01, a + .18, p + .01, q - .01); box(A, "trim", xa, xb, c - .18, c - .01, p + .01, q - .01)
    for k in range(7):
        z = p + .01 + (q - p - .22) * k / 6; box(A, {"*": "trim", "-y": None, "+y": None}, xa, xb, a + .18, c - .18, z, z + .2)
        if k < 6:
            r = rng.random(); z0, z1 = z + .2, z + (q - p - .22) / 6; h = c - a - .36
            if r < .35:
                box(A, {"*": None, "-x": "glass", "+x": "glass"}, OX - .52, OX - .48, a + .18, c - .18, z0, z1)
            elif r < .75:
                pt = [(z0, a + .18), (z1, a + .18), (z1, a + .18 + h * rng.uniform(.1, .5)), (z0 + (z1 - z0) * .5, a + .18 + h * rng.uniform(.1, .3)), (z0, a + .18 + h * rng.uniform(.3, .8))]
                for x, s in ((OX - .48, 1), (OX - .52, -1)):
                    A.face("glass", [(x, y, zz) for zz, y in pt], (s, 0, 0))


def awning(A, AS, rng):
    x0, x1, y0, y1, z0, z1 = EXT(ROWN("하역장 차양")[0])
    arms = [x0 + .5 + (x1 - x0 - 1) * k / 6 for k in range(7)]
    for k, x in enumerate(arms):
        box(A, {"*": "steel", "-z": None}, x - .15, x + .15, y0, y0 + .3, z0, z1 - .15)
        box(A, {"*": "steel", "-z": None}, x - .35, x + .35, 47.0, 47.9, z0 + .0, z0 + .1)
        if k != 4:
            tube_path(A, "steel", [(x, 47.45, z0 + .12), (x, y1 + .12, z1 - 1.2)], .08, seg=6)
        else:
            tube_path(A, "steel", [(x, 47.45, z0 + .22), (x + .2, 45.4, z0 + .55), (x + .1, 43.2, z0 + .7)], .08, seg=6)
    for z in (z0 + 1.2, z0 + 4.6, z1 - .5):
        box(A, "steel", x0 + .05, x1 - .05, y0 + .31, y0 + .44, z - .12, z + .12)
    n = 20; W = (x1 - x0) / n; fr = ((0, y0 + .555, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for i in range(n):
        a, b = x0 + W * i + .02, x0 + W * (i + 1) - .02; r = rng.random(); fn, rows = None, 1
        if r < .1:
            continue
        if r < .4 and not any(a - .6 < q < b + .6 for q in arms):
            dep = rng.uniform(.3, 1.3); rows = 5; fn = lambda u, w, dep=dep: (0, dep * max(0, (w - z1 + 4) / 4) ** 2, 0)
        hi = z1 - .09
        if r > .85:
            j = vjag(rng, 3.0, .5); hi = lambda u, j=j: z1 - .1 - j(u)
        patch(AS, pick(rng, "roof", (a + b) / 2, Z0, 47), fr, a, b, z0 + .16, hi, W / 3, rows, fn, d=.12, t=.06, vscale=lambda w: (w - z0) / 20, key=("aw", i), phase=x0)
    x = x0
    while x < x1 - .5:                                                   # 앞 마감판: 토막마다 조금씩 처짐
        e = min(x1, x + rng.uniform(8, 16)); e = x1 if x1 - e < 4 else e
        f = Fr(((x + e) / 2, y0 + .16, z1 + .0), 0, ("v", rng.choice((0, 0, rng.uniform(-1.2, 1.2))))); f.box(A, "trim", -(e - x) / 2 + .05, (e - x) / 2 - .05, -.05, .05, -.3, .3)
        x = e
    # 큰 간판 (지게차 문 위, 한쪽이 내려앉음)
    f = Fr((-652.0, 46.9, Z0 + .34), 0, ("v", -3.5)); w, h = 8.5, 2.2
    
    for pts, nn in (([(-w, .12, -h), (w, .12, -h), (w, -.12, -h), (-w, -.12, -h)], -f.w), ([(-w, .12, h), (w, .12, h), (w, -.12, h), (-w, -.12, h)], f.w), ([(-w, .12, -h), (-w, .12, h), (-w, -.12, h), (-w, -.12, -h)], -f.u),
                    ([(w, .12, -h), (w, .12, h), (w, -.12, h), (w, -.12, -h)], f.u), ([(-w, -.12, -h), (w, -.12, -h), (w, -.12, h), (-w, -.12, h)], -f.v)):
        A.face("sign", [f.p(*q) for q in pts], tuple(nn), uv=[(.01, .01), (.02, .01), (.02, .02), (.01, .02)])
    A.face("sign", [f.p(u, .12, v) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))], tuple(f.v), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (-658.5, -645.5):
        box(A, {"*": "steel"}, x - .12, x + .12, 45.2, 48.6, Z0 + .01, Z0 + .2)


# ---------------- 선반 · 짐 · 지게차 · 트레일러 ----------------
def pallet(A, f, w, d):
    """나무 팔레트 (높이 .45): 밑받침 3 + 윗판 5. w = u 반폭, d = v 반폭."""
    for u in (-w + .14, 0, w - .14):
        f.box(A, {"*": "wood", "-y": None}, u - .13, u + .13, -d + .02, d - .02, .01, .33)
    n = 5
    for i in range(n):
        v = -d + .2 + (2 * d - .4) * i / (n - 1); f.box(A, "wood", -w, w, v - .2, v + .2, .34, .45)


def load(A, f, sx, h, sz, rng):
    """짐 한 덩어리를 자리(sx × h × sz) 안에."""
    w, d = sx / 2 - .04, sz / 2 - .04; pallet(A, f, w, d); y0, H = .47, h - .47; q = rng.random()
    if q < .5:                                                           # 골판지 상자 더미
        nu, nv, nl = (2 if sx > 3.6 else rng.choice((1, 2))), rng.choice((2, 2, 3)), rng.choice((2, 3)) if H > 2.6 else 2
        top = [rng.random() < .3 for _ in range(nu * nv)]
        for l in range(nl):
            for i in range(nu):
                for j in range(nv):
                    if l == nl - 1 and top[i * nv + j]:
                        continue
                    cu, cv = -w + 2 * w * (i + .5) / nu, -d + 2 * d * (j + .5) / nv
                    g = Fr(f.p(cu, cv, y0 + H * l / nl), 0); g.u, g.v, g.w = f.u, f.v, f.w
                    r = math.radians(rng.uniform(-2, 2)); g.u, g.v = f.u * math.cos(r) + f.v * math.sin(r), f.v * math.cos(r) - f.u * math.sin(r)
                    a, b = w / nu - .07 - rng.uniform(0, .08), d / nv - .07 - rng.uniform(0, .08)
                    g.box(A, "box", -a, a, -b, b, 0.005, H / nl * (1 if l < nl - 1 else rng.uniform(.86, 1)) - .01)
    elif q < .68:                                                        # 나무 궤짝
        a, b = w - .12, d - .12; f.box(A, "wood", -a, a, -b, b, y0, y0 + H - .06)
        for s in (-1, 1):
            for (p0, p1, v0, v1) in ((-a, a, y0 + .02, y0 + .34), (-a, a, y0 + H - .42, y0 + H - .1)):
                f.box(A, {"*": "board", ("-z" if s > 0 else "+z"): None}, p0, p1, *sorted((s * b, s * (b + .08))), v0, v1)
            for u in (-a, a - .3):
                f.box(A, {"*": "board", ("-z" if s > 0 else "+z"): None, "-y": None, "+y": None}, u, u + .3, *sorted((s * b, s * (b + .08))), y0 + .34, y0 + H - .42)
    elif q < .86:                                                        # 비닐로 감은 짐
        c = .35; pr = [(-w + c, -d + .05), (w - c, -d + .05), (w - .05, -d + c), (w - .05, d - c), (w - c, d - .05), (-w + c, d - .05), (-w + .05, d - c), (-w + .05, -d + c)]
        st = [(y0, .97), (y0 + H * .3, 1.0), (y0 + H * .62, .96), (y0 + H * .92, .99), (y0 + H - .02, .84)]; rg = []
        for (y, k) in st:
            rg.append([f.p(a * k, b * k, y) for a, b in pr])
        for i in range(len(st) - 1):
            o = f.o + f.w * st[i][0]
            for k in range(8):
                j = (k + 1) % 8; mid = (Vector(rg[i][k]) + Vector(rg[i][j])) / 2
                A.face("wrap", [rg[i][k], rg[i][j], rg[i + 1][j], rg[i + 1][k]], tuple(mid - o))
        A.face("wrap", rg[-1], tuple(f.w)); A.face("wrap", rg[0], tuple(-f.w))
    else:                                                                # 드럼통
        r = min(w, d / 2 if d > w else w) * .94 if w < d else w / 2 * .94; r = min(r, w / (1 if w < 1 else 2) * .95)
        hh = min(H, r * 3.1)
        for i in range(max(1, int(w / r + .02))):
            for j in range(max(1, int(d / r + .02))):
                nu_, nv_ = max(1, int(w / r + .02)), max(1, int(d / r + .02))
                if rng.random() < .15:
                    continue
                cu, cv = -w + 2 * w * (i + .5) / nu_, -d + 2 * d * (j + .5) / nv_
                f.lathe(A, [(0, 0, "drum"), (r * .95, 0, "drum"), (r * .95, hh * .32, "drum"), (r, hh * .34, "drum"), (r * .95, hh * .37, "drum"), (r * .95, hh, "drum"), (r * .86, hh, "drum"), (r * .86, hh - .08, "drum"), (0, hh - .08, None)], (cu, cv, y0), seg=9)


def racks(A, AP, rng):
    for nm, x in Y.RACKS:
        pr = [EXT(r) for r in ROWS if r[0] == nm + " 기둥"]
        for k, (x0, x1, y0, y1, z0, z1) in enumerate(pr):
            for (a, b, c, d) in ((x0, x0 + .12, z0, z1), (x1 - .12, x1, z0, z1)):  # ㄷ 자 기둥: 양 옆판 + 등판
                box(A, {"*": "rack", "-y": None}, a, b, y0 + .06, y1, c, d)
            zc = (z0 + z1) / 2
            box(A, {"*": "rack", "-x": None, "+x": None, "-y": None}, x0 + .12, x1 - .12, y0 + .06, y1 - .01, zc - .06, zc + .06)
            box(A, {"*": "rack", "-y": None}, x0 - .1, x1 + .1, y0, y0 + .06, z0 + .02, z1 - .02)
        for j in range(5):                                               # 옆 가새 (기둥 사이, 선반 보와 안 닿게)
            xs = sorted({(p[0], p[1]) for p in pr}); z0 = sorted({p[4] for p in pr})[j]; top = [p[3] for p in pr if p[4] == z0][0]
            zb = z0 + (.14 if j == 0 else .36 if j == 4 else .25)
            for (p, q) in zip(xs, xs[1:]):
                y = F + .9; up = True
                while y + 2.6 < top:
                    a, b = (p[1] + .12, y), (q[0] - .12, y + 2.5)
                    if not up:
                        a, b = (p[1] + .12, y + 2.5), (q[0] - .12, y)
                    bar(A, "rack", (a[0], a[1], zb), (b[0], b[1], zb), .1, .2, up=(0, 0, 1)); y += 2.9; up = not up
        for r in ROWS:
            if r[0] != nm + " 단":
                continue
            x0, x1, y0, y1, za, zb = EXT(r)
            if za < Y.RZ1 + .4:                                           # 끝 칸: 가운데 기둥 자리(0.20)만큼 판을 잘라 냄
                ca = Y.RZ1 + .53
            else:
                ca = za
            cb = Y.RZ0 - .53 if zb > Y.RZ0 - .4 else zb
            for (a, b) in ((x0 + .03, x0 + .16), (x1 - .16, x1 - .03)):
                box(A, "shelf", a, b, y0 - .12, y1 - .12, za, zb)
            box(A, "shelf", x0 + 3.4, x0 + 3.6, y0, y1 - .12, ca, cb)
            n = 6
            for i in range(n):
                a, b = ca + (cb - ca) * i / n + .03, ca + (cb - ca) * (i + 1) / n - .03
                # 판은 빠짐없이 (충돌이 통판이라 빠지면 투명한 바닥이 됨): 조금씩 밀리고, 끝이 이 빠지고, 새 판이 섞임
                m = "wood" if rng.random() < .22 else "board"; dy = rng.choice((0, 0, .012, .025)); e0, e1 = x0 + .03 + rng.uniform(0, .12), x1 - .03 - rng.uniform(0, .12)
                if rng.random() < .3:
                    c = a + (b - a) * rng.uniform(.3, .7); d0 = rng.uniform(.1, .3)
                    for (q0, q1, dd) in ((a, c, 0), (c, b, d0)):
                        box(A, m, e0, e1 - dd, y1 - .09 - dy, y1 - dy, q0, q1)
                else:
                    box(A, m, e0, e1, y1 - .09 - dy, y1 - dy, a, b)
    for r in ROWS:
        if r[1] == "prop":
            f = Fr((r[2], r[3] - r[6] / 2, r[4]), r[9]); load(AP, f, r[5], r[6], r[7], rng)


def forklift(A):
    r = ROWN("지게차")[-1] if ROWN("지게차")[-1][1] == "fork" else [q for q in ROWS if q[1] == "fork"][0]
    f = Fr((r[2], r[3] - r[6] / 2, r[4]), r[9]); b = lambda m, *a: f.box(A, m, *a)
    b("fork", -1.8, 1.8, -3.55, 1.2, .8, 2.5); b("dark", -1.9, 1.9, -4.45, -3.57, .7, 3.3); b("fork", -1.5, 1.5, -3.55, -1.3, 2.52, 3.6)
    b("dark", -.8, .8, -2.7, -1.4, 3.62, 3.95); b("dark", -.8, .8, -3.1, -2.72, 3.62, 5.1); b("metal", -1.7, 1.7, -1.28, 1.15, 2.52, 2.6)
    b("fork", -1.0, 1.0, .75, 1.15, 2.62, 3.9)
    tube_path(A, "dark", [f.p(0, .72, 3.6), f.p(0, .1, 4.3)], .07, seg=6); f.lathe(A, [(.35, 0, "dark"), (.52, 0, "dark"), (.52, .1, "dark"), (.35, .1, "dark"), (.35, 0, None)], (0, .05, 4.32), seg=10)
    for u in (-1.62, 1.62):                                              # 지붕틀
        for (v0, v1) in ((-3.3, -2.9), (.95, .85)):
            bar(A, "dark", f.p(u, v0, 3.65 if v0 < 0 else 2.65), f.p(u, v1, 6.75), .16)
        b("dark", u - .1, u + .1, -3.1, 1.1, 6.8, 6.95)
    for k in range(7):
        v = -3.0 + .64 * k; b("dark", -1.5, 1.5, v - .07, v + .07, 6.81, 6.93)
    for u in (-1.15, 1.0):                                               # 마스트
        b("dark", u, u + .18, 1.35, 1.75, .35, 6.7)
    for y in (1.9, 4.4, 6.4):
        b("dark", -.95, .98, 1.45, 1.65, y, y + .2)
    b("metal", -1.3, 1.3, 1.78, 1.95, .7, 1.0); b("metal", -1.3, 1.3, 1.78, 1.95, 1.8, 2.1)
    for u in (-.95, .65):
        b("metal", u, u + .32, 1.97, 2.12, .22, 2.0); b("metal", u, u + .32, 2.13, 4.45, .22, .36)
    for (v, rr) in ((.45, 1.0), (-2.75, .8)):
        for u in (-2.42, 1.86):
            f.lathe(A, [(0, .08, "metal"), (rr * .5, .08, "metal"), (rr * .55, 0, "rubber"), (rr * .93, 0, "rubber"), (rr, .1, "rubber"), (rr, .46, "rubber"), (rr * .93, .56, "rubber"), (rr * .55, .56, "metal"), (0, .48, None)], (u, v, rr + .01), axis="u", seg=14)


def trailer(A, rng):
    c = Y.DOCKS[3]; za, zb = Z0 + .4, Z0 + 28.4; y0 = F - 1.4
    box(A, {"*": "truck", "+y": "trucki"}, c - 5.5, c + 5.5, F - .5, F, za, zb)
    for s in (-1, 1):                                                    # 세로 보 + 가로 보
        x = c + s * 1.7; prism(A, "steel", hprof(.88, .6, .1, .09), lambda a, b, t, x=x: (x + a, F - .95 + b, t), za + .3, zb - .4, (0, 0, 1))
    for k in range(9):
        z = za + 1.2 + 3.15 * k
        for (a, b) in ((c - 5.4, c - 2.03), (c - 1.37, c + 1.37), (c + 2.03, c + 5.4)):
            box(A, {"*": "steel", "+y": None}, a, b, F - .95, F - .5, z - .09, z + .09)
    for s in (-1, 1):                                                    # 옆벽: 판 + 세로 갈비
        xo, xi = c + s * 5.4, c + s * 5.15
        box(A, {"*": "truck", ("-x" if s > 0 else "+x"): "trucki", "-y": None}, *sorted((xo, xi)), F, F + 9, za, zb - .42)
        n = 13
        for k in range(n):
            z = za + .12 + (zb - za - .7) * k / (n - 1); box(A, {"*": "truck", ("-x" if s > 0 else "+x"): None}, *sorted((xo, xo + s * .1)), F + .1, F + 8.95, z - .1, z + .1)
        # 활짝 열려 옆벽에 붙은 뒷문짝 (밖, 벽 쪽 끝)
    box(A, {"*": "truck", "-z": "trucki", "-y": None}, c - 5.4, c + 5.4, F, F + 9, zb - .4, zb - .02)
    box(A, {"*": "truck", "-y": "trucki"}, c - 5.5, c + 5.5, F + 9.02, F + 9.35, za, zb)
    for (za_, s) in ((za + 4.7, 0), (za + 8.0, 0)):                      # 차축 2 · 겹바퀴
        cyl(A, "steel", (c - 2.45, G + 1.3, za_), "x", .2, 4.9, seg=8, caps=(False, False))
        for s in (-1, 1):
            for q in (0, 1):
                if s > 0 and za_ > za + 6 and q:
                    continue                                             # 바퀴 하나 빠짐
                x = c + s * (2.5 + 1.02 * q) if s > 0 else c - 2.5 - 1.02 * q - .95
                f = Fr((x, G + 1.31, za_), 0)
                f.lathe(A, [(0, .25, "metal"), (.6, .25, "metal"), (.7, .05, "rubber"), (1.15, 0, "rubber"), (1.28, .12, "rubber"), (1.28, .83, "rubber"), (1.15, .95, "rubber"), (.7, .9, "metal"), (0, .7, None)], (0, 0, 0), axis="u", seg=16)
    for s in (-1, 1):                                                    # 받침 다리
        box(A, {"*": "steel", "+y": None}, c + s * 2.6 - .25, c + s * 2.6 + .25, G + .2, F - .95, zb - 6.75, zb - 6.25)
        box(A, {"*": "steel", "-y": None}, c + s * 2.6 - .6, c + s * 2.6 + .6, G, G + .2, zb - 7.0, zb - 6.0)
    bar(A, "steel", (c - 2.3, G + 1.2, zb - 6.5), (c + 2.3, F - 1.6, zb - 6.5), .12)
    for s in (-1, 1):                                                    # 뒤 등
        box(A, {"*": "hazard"}, c + s * 4.6 - .5, c + s * 4.6 + .5, F - 1.0, F - .6, za + .02, za + .1)


# ---------------- 동쪽: 떨어진 고가 조각 · 달개 · 잔해 ----------------
def fslab(A, AR, rng, P, La, Lb, th, cuts, amp, rl=2.0, clear0=0.0):
    """깨진 상판. P(a 길이, n 윗면 위로, b 폭) → 월드. cuts = 금 자리, amp = (a 시작, a 끝, b 양옆) 들쭉날쭉 (안쪽으로만)."""
    D = lambda a, n, b: tuple(Vector(P(a, n, b)) - Vector(P(0, 0, 0)))
    E = [0.0] + list(cuts) + [La]; bs = jag(rng, 0, Lb, 1.3, 2.9); bs = [b for b in bs[:-1] if b < Lb - 1.25] + [Lb]; nb = len(bs)   # 끝 토막이 좁으면 옆면이 접힘
    for i in range(len(E) - 1):
        a0, a1 = E[i], E[i + 1]; am0, am1 = amp[0] if i == 0 else .5, amp[1] if i == len(E) - 2 else .5
        g0, g1 = (0 if i == 0 else .07), (0 if i == len(E) - 2 else .07)
        e0 = [a0 + g0 + rng.uniform(0, am0) for _ in bs]; e1 = [a1 - g1 - rng.uniform(0, am1) for _ in bs]
        f0 = [e + rng.uniform(0, .5 * min(1, am0 * 2)) for e in e0]; f1 = [e - rng.uniform(0, .5 * min(1, am1 * 2)) for e in e1]
        na = max(2, round((a1 - a0) / 5)); rows = []
        for j, b in enumerate(bs):
            rt, rb = [], []
            for k in range(na + 1):
                q = k / na; bt = bb = b
                if j in (0, nb - 1):                                     # 옆 끊긴 면
                    sg = 1 if j == 0 else -1; bt = b + sg * rng.uniform(0, amp[2]); bb = bt + sg * rng.uniform(0, .5)
                rt.append((e0[j] + (e1[j] - e0[j]) * q, bt)); rb.append((f0[j] + (f1[j] - f0[j]) * q, bb))
            rows.append((rt, rb))
        for j in range(nb - 1):
            (t0, u0), (t1, u1) = rows[j], rows[j + 1]
            for k in range(na):
                A.face("road", [P(t0[k][0], 0, t0[k][1]), P(t0[k + 1][0], 0, t0[k + 1][1]), P(t1[k + 1][0], 0, t1[k + 1][1]), P(t1[k][0], 0, t1[k][1])], D(0, 1, 0))
                A.face("conc", [P(u0[k][0], -th, u0[k][1]), P(u0[k + 1][0], -th, u0[k + 1][1]), P(u1[k + 1][0], -th, u1[k + 1][1]), P(u1[k][0], -th, u1[k][1])], D(0, -1, 0))
            for k, s in ((0, -1), (na, 1)):
                A.face("conc", [P(t0[k][0], 0, t0[k][1]), P(t1[k][0], 0, t1[k][1]), P(u1[k][0], -th, u1[k][1]), P(u0[k][0], -th, u0[k][1])], D(s, 0, 0))
                out = (k == 0 and i == 0 and amp[0] > .2) or (k == na and i == len(E) - 2 and amp[1] > .2)
                if out:
                    for h in (.35, .72):
                        if rng.random() < .7 and not (k == 0 and bs[j] < clear0):   # clear0 = 시작 끝이 통로 바닥과 맞닿는 폭 (철근 없음)
                            q = (Vector(P(t0[k][0], 0, t0[k][1])) + Vector(P(t1[k][0], 0, t1[k][1]))) * (1 - h) / 2 + (Vector(P(u0[k][0], -th, u0[k][1])) + Vector(P(u1[k][0], -th, u1[k][1]))) * h / 2
                            o = Vector(D(s, 0, 0)).normalized(); L = rng.uniform(.35, rl); side = Vector(D(0, 0, 1)).normalized()
                            tube_path(AR, "rebar", [q + o * .02, q + o * L * .5 + side * rng.uniform(-.1, .1), q + o * L + side * rng.uniform(-.4, .4) + Vector((0, -rng.uniform(0, .7) * L * .5, 0))], .065, seg=5, caps=(False, True))
        for j, s in ((0, -1), (nb - 1, 1)):
            t, u = rows[j]
            for k in range(na):
                A.face("conc", [P(t[k][0], 0, t[k][1]), P(t[k + 1][0], 0, t[k + 1][1]), P(u[k + 1][0], -th, u[k + 1][1]), P(u[k][0], -th, u[k][1])], D(0, 0, s))
                for h in (.3, .7):
                    if rng.random() < .8:
                        w = rng.uniform(.25, .75); m = lambda v, n: (Vector(P(v[k][0], n, v[k][1])) * (1 - w) + Vector(P(v[k + 1][0], n, v[k + 1][1])) * w)
                        q = m(t, 0) * (1 - h) + m(u, -th) * h; o = Vector(D(0, 0, s)).normalized(); L = rng.uniform(.4, 1.5)
                        tube_path(AR, "rebar", [q + o * .02, q + o * L * .6, q + o * L + Vector((rng.uniform(-.3, .3), -rng.uniform(.05, .35), 0))], .065, seg=5, caps=(False, True))


def mound(A, rng, x0, x1, z0, z1, fn, base, step=1.2, nz=.18, mat="rubble"):
    """잔해 더미 (높이판 + 옆 치마, 밑면 없음). fn(x, z) = 윗면 높이."""
    base += .015
    nx, nzz = max(2, round((x1 - x0) / step)), max(2, round((z1 - z0) / step)); g = []
    for j in range(nzz + 1):
        row = []
        for i in range(nx + 1):
            ed = i in (0, nx) or j in (0, nzz); x = x0 + (x1 - x0) * i / nx + (0 if ed else rng.uniform(-.25, .25) * step); z = z0 + (z1 - z0) * j / nzz + (0 if ed else rng.uniform(-.25, .25) * step)
            row.append((x, max(base + .03, fn(x, z) + rng.uniform(-nz, min(.1, nz * .6))), z))
        g.append(row)
    for j in range(nzz):
        for i in range(nx):
            a, b, c, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            for tri in (([a, b, c], [a, c, d]) if rng.random() < .5 else ([a, b, d], [b, c, d])):
                A.face(mat, tri, (0, 1, 0))
    sk = [([g[0][i] for i in range(nx + 1)], (0, 0, -1)), ([g[nzz][i] for i in range(nx + 1)], (0, 0, 1)), ([g[j][0] for j in range(nzz + 1)], (-1, 0, 0)), ([g[j][nx] for j in range(nzz + 1)], (1, 0, 0))]
    for L, n in sk:
        tall = max(p[1] for p in L) - base > 1.5; mid = []
        for q, p in enumerate(L):                                        # 옆면 가운데를 들쭉날쭉 안으로 (네모 상자처럼 안 보이게)
            k = rng.uniform(.1, .9) if 0 < q < len(L) - 1 else 0; mid.append((p[0] - n[0] * k, base + (p[1] - base) * (rng.uniform(.35, .65) if k else .5), p[2] - n[2] * k))
        for q, (a, b) in enumerate(zip(L, L[1:])):
            lo = lambda p: (p[0], base, p[2])
            if tall:
                c, d = mid[q], mid[q + 1]
                for t in ([a, b, d], [a, d, c], [c, d, lo(b)], [c, lo(b), lo(a)]):
                    A.face(mat, t, n)
            else:
                A.face(mat, [a, b, lo(b), lo(a)], n)


def f3p(a, n, b):
    ca, sa = math.cos(Y.SA_A), math.sin(Y.SA_A)
    return (Y.SA_X + a * ca + n * sa, M - a * sa + n * ca, Y.SA_Z[0] + b)


def laid(A, mat, x, y, z, yaw, w, l, rng, curl=.5):
    """바닥에 떨어진 골판 한 장 (한쪽이 들림)."""
    r = math.radians(yaw); P = w / 3; k = rng.random(); e = rng.choice((-1, 1)); jg = vjag(rng, .8, .5)
    patch(A, mat, ((x, y + .26, z), (math.cos(r), 0, math.sin(r)), (0, 1, 0), (-math.sin(r), 0, math.cos(r))), -w / 2, w / 2, lambda u: -l / 2 + jg(u), l / 2, P, 5,
          lambda u, v: (0, curl * max(0, e * v / (l / 2)) ** 2 * (.5 + k * max(0, u / w + .5)), 0), d=.3, vscale=lambda v: v / 18, key=("laid", x, z))


def east(A, AR, AS, AC, rng):
    # 떨어진 상판 F3 (19.1°): 가운데 금 하나, 동쪽 끝은 방호벽이 붙은 원래 모서리
    s = [r for r in ROWS if r[0] == "고가 F3 상판"][0]; c = f3p(20, -.75, 17)
    assert max(abs(c[k] - s[2 + k]) for k in range(3)) < 1e-6, ("F3 자리", c, s)
    fslab(A, AR, rng, f3p, 40.0, 34.0, 1.5, (23.0,), (.55, 0.0, .5), clear0=10.5)
    for (b0, b1, brk) in ((.6, 10.0, 1), (26.0, 33.4, 0)):                # 방호벽 (부러진 끝은 비스듬히)
        pf = [(38.85, .0), (39.96, .0), (39.96, .7), (39.7, 3.0), (39.2, 3.0), (38.85, .7)]
        n = 4; st = [b0 + (b1 - b0) * k / n for k in range(n + 1)]
        def Q(a, h, t, b0=b0, b1=b1, brk=brk):
            q = (t - b0) / (b1 - b0); q = q if brk else 1 - q; cut = max(0, (q - .72) / .28)
            return f3p(a, h * (1 - .75 * cut * (.7 + .3 * TU.h01("pb", round(a, 1), brk))), t)
        for k in range(n):
            t0, t1 = st[k], st[k + 1]
            prism(A, {"*": "conc", 0: None, "cap": None}, pf, lambda a, h, t: Q(a, h, t), t0, t1, (0, 0, 1))
        A.face("conc", [Q(a, h, b0) for a, h in pf], (0, 0, -1)); A.face("conc", [Q(a, h, b1) for a, h in pf], (0, 0, 1))
        for k in range(4):
            e, sg = (b1, 1) if brk else (b0, -1); a = 39.05 + .22 * k; h = .3 + .1 * (k % 2); L = rng.uniform(.6, 1.6)
            tube_path(AR, "rebar", [f3p(a, h, e + sg * .02), f3p(a, h + .1, e + sg * L * .6), f3p(a + .2 * (k - 1.5), h + rng.uniform(.0, .6), e + sg * L)], .065, seg=5, caps=(False, True))
    # 기울어 걸친 조각
    r = [q for q in ROWS if q[0] == "고가 F3 조각"][0]; a2 = -math.radians(r[8]); N, Zv = Vector((0, math.cos(a2), -math.sin(a2))), Vector((0, math.sin(a2), math.cos(a2))); C = Vector(r[2:5])
    fslab(A, AR, rng, lambda a, n, b: tuple(C + Vector((1, 0, 0)) * (a - r[5] / 2) + N * (n + .75) + Zv * (b - r[7] / 2)), r[5], r[7], 1.5, (12.4,), (.6, .6, .55), .8)
    # 상판 밑 잔해 · 밟고 오르는 비탈 둘
    bx = [EXT(q) for q in ROWN("고가 F3 밑 잔해")]
    edge = lambda v, a, b, w: min(1.0, min(v - a, b - v) / w + .42 + .2 * math.sin(v * 1.3))
    (ax0, ax1, _, ay, az0, az1), (bx0, bx1, _, by, bz0, bz1) = bx
    mound(A, rng, ax0, ax1 - .02, az0, az1, lambda x, z: P0 + (ay - P0) * edge(z, az0, az1, 2.4), P0, step=1.0, nz=.4)
    mound(A, rng, bx0 + .02, bx1, bz0, bz1, lambda x, z: P0 + (by - P0) * min(edge(z, bz0, bz1, 2.0), min(1, (bx1 - x) / 2.0 + .4)), P0, step=1.0, nz=.4)
    (x0, x1, _, _, z0, z1) = -564.0, -555.0, 0, 0, -1821.0, -1805.0
    mound(A, rng, x0 + .1, x1, z0 + .15, z1 - .15, lambda x, z: F - .02 - (F - P0) * (x - x0) / (x1 - x0), P0, step=1.1, nz=.12)
    xe = Y.SA_X + 40 * math.cos(Y.SA_A)
    mound(A, rng, xe + .25, xe + 5, -1846.4, -1831.6, lambda x, z: Y.SA_LOW - .05 - (Y.SA_LOW - P0) * (x - xe) / 5, P0, step=1.0, nz=.12)
    # 달개 남은 골판 벽: 위가 찢기고 기욺 + 휜 기둥
    for q in ROWN("달개"):
        if q[1] != "sheet":
            continue
        x0, x1, y0, y1, z0, z1 = EXT(q); al = x1 - x0 > z1 - z0
        if al:
            x0 = max(x0, X1 + .05); n = max(1, round((x1 - x0) / 3.9)); W = (x1 - x0) / n; fr = ((0, 0, Z1 + .25), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        else:
            x0, x1 = z0 + 1.2, z1; n = round((x1 - x0) / 3.9); W = (x1 - x0) / n; fr = ((-522.25, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0))
        for k in range(n):
            if k and rng.random() < .12:
                continue
            j = vjag(rng, 2.4, .45); ln = rng.uniform(-.5, 1.4) if al else rng.uniform(-.3, .9); top = y1
            patch(AS, pick(rng, "sheet", x0 + W * k, z0, 52), fr, x0 + W * k + .02, x0 + W * (k + 1) - .02, P0 + .03, lambda u, j=j: top - j(u) + .4, W / 3, 5,
                  lambda u, w, ln=ln, y1=y1: (0, ln * ((w - P0) / (y1 - P0)) ** 2 * (.6 + .4 * math.sin(u)), 0), key=("lean", k, round(y1)), vscale=lambda w: (w - P0) / 18)
    for (x, h, lx) in ((-552.0, 10.5, 1.6), (-540.0, 6.4, -1.2), (-526.5, 3.2, .8)):
        z = zn + .5
        hsweep(A, "steel", [(x, P0 + .01, z), (x, P0 + h * .6, z), (x + lx * .4, P0 + h * .85, z + .25), (x + lx, P0 + h, z + .9)], [(0, 0, 1)] * 4, .7, .6, .1, .09)
    # 찢긴 구멍 가장자리 철근 (콘크리트 벽)
    for k in range(13):
        z = -1856.8 + 2.75 * k + rng.uniform(-.4, .4)
        if z > -1823.2:
            break
        x = X1 - rng.uniform(.35, .65); h = rng.uniform(.5, 1.5)
        e = [e for e in EDGE if e[0] + .12 < z < e[1] - .12]
        if not e:
            continue
        y = e[0][2]; tube_path(AR, "rebar", [(x, y + .015, z), (x, 31 + h * .5, z), (x - rng.uniform(.3, 1.0), 31 + h, z + rng.uniform(-.3, .3))], .065, seg=5, caps=(False, True))
    for y in (30.1, 31.7, 33.4):
        L = rng.uniform(.5, 1.1); tube_path(AR, "rebar", [(X1 - .5, y, -1805.15), (X1 - .5, y, -1805 - L * .5), (X1 - .45, y - rng.uniform(.1, .5), -1805 - L)], .065, seg=5, caps=(False, True))
    # 안쪽 늘어진 지붕 골판
    q = ROWN("늘어진 골판")[0]; a = math.radians(q[8]); Nn, Zz = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
    for k in range(3):
        j = vjag(rng, 2.0, .5); W = q[5] / 3; L = q[7] / 2
        patch(AS, ("roofr", "roof", "roofb")[k], ((q[2], q[3], q[4]), (1, 0, 0), Nn, Zz), -q[5] / 2 + W * k + .05, -q[5] / 2 + W * (k + 1) - .05, lambda u, j=j: -L + j(u), L, W / 3, 5,
              lambda u, w, k=k: (0, (.3 + .25 * k) * (w / L) ** 2, 0), d=.3, key=("hang", k), vscale=lambda w: w / RL)
    # 떨어진 골판·덩어리
    for (x, y, z, yw, w, l, m) in ((-569.5, F, -1813.5, 24, 3.9, 6.5, "roofr"), (-588.5, F, -1836.0, 70, 3.9, 8.0, "roof"), (-527.5, P0, -1828.0, 12, 3.9, 8.0, "sheetr"), (-526.3, P0, -1841.0, 5, 3.4, 5.4, "sheet"),
                                   (-613.0, F, -1857.4, 86, 3.9, 6.0, "roofb")):
        laid(AS, m, x, y, z, yw, w, l, rng)
    CHUNKS.extend([(-569.5, -1813.5, 3.4), (-588.5, -1836.0, 4.2), (-527.5, -1828.0, 4.2), (-526.3, -1841.0, 3.0)])
    for (x0, x1, z0, z1, y, cnt) in ((-573.5, -566.5, -1845.5, -1822.0, F, 26), (-554, -536, -1794.0 + 1.6, -1793.4, P0, 0), (-528.7, -523.8, -1848.5, -1822.5, P0, 30), (-562.5, -535.0, -1860.2, -1858.3, P0, 14), (-554.5, -534.5, -1823.3, -1821.6, P0, 10)):
        n = 0
        for _ in range(cnt * 12):
            if n >= cnt:
                break
            r_ = .18 + .62 * rng.random() ** 2; n += chunk(AC, rng, rng.uniform(x0 + r_, x1 - r_), rng.uniform(z0 + r_, z1 - r_), y + .015, r_, r_ * rng.uniform(.5, .95), "rubble")


def litter(A, AS, rng):
    """바닥에 흩어진 납작한 상자·판자 (충돌 없음, 낮음)."""
    n = 0
    for _ in range(400):
        if n >= 34:
            break
        x, z = rng.uniform(-657, -568), rng.uniform(-1845, -1780); q = rng.random(); r = .9 if q < .6 else 1.5
        if any(abs(x - a) < b + r and abs(z - c) < d + r for a, b, c, d in BUSY) or any(math.hypot(x - a, z - b) < r + c for a, b, c in CHUNKS):
            continue
        CHUNKS.append((x, z, r)); n += 1; f = Fr((x, F + .01, z), rng.uniform(0, 360))
        if q < .6:
            w, d = rng.uniform(.5, .8), rng.uniform(.4, .7); f.box(A, "box", -w, w, -d, d, 0, rng.uniform(.06, .5))
        else:
            for k in range(rng.choice((1, 2))):
                f.box(A, "wood", -1.4, 1.2 + .2 * k, -.3 + .45 * k, .1 + .45 * k, 0, .13)
    LOOSE.append("바닥 상자·판자·골판")


BUSY = [(r[2], r[5] / 2 + (1.4 if r[9] else 0), r[4], r[7] / 2 + (1.4 if r[9] else 0)) for r in ROWS
        if r[3] - r[6] / 2 < F + 3 and r[3] + r[6] / 2 > F + .05 and r[1] not in ("floor", "truck") and min(r[5], r[7]) > .2 and r[2] > -661]


def ramp(A):
    """지게차 경사로 (남쪽 벽 → 남쪽으로 내려감)."""
    x0, x1 = Y.RAMP_D; r = ROWN("지게차 경사로")[0]; z1 = Z0 + r[7]
    A.face("floor", [(x0, F, Z0), (x1, F, Z0), (x1, G, z1), (x0, G, z1)], (0, 1, .4))
    for x, s in ((x0, -1), (x1, 1)):
        A.face("conc", [(x, G, Z0), (x, F, Z0), (x, G, z1)], (s, 0, 0))


# ---------------- 낡음 조각 (parking wear 와 같은 아틀라스 칸: wearf 기름 0-3·웅덩이 4-7·타이어 8-11·이끼 12-13·흙먼지 14-15 / wearg 밑때 0-3·넓은 얼룩 4-7·물때 8-11·부스러기 12-15 / wearw 8-11 위가 사라지는 물때·12-15 벗겨짐) ----------------
def wear(col, seed=31):
    rng = random.Random(seed); A = Acc("WarehouseWear", ORG); U = rng.uniform
    W = lambda p: (ORG[0] - p.x, p.z + ORG[1], p.y + ORG[2]); L = lambda x, y, z: Vector((ORG[0] - x, z - ORG[2], y - ORG[1]))
    S = TU.Scatter([o for o in col.objects if o.type == "MESH"]); rep = {}
    def go(kind, mat, cells, x, y, z, n, up, w, h, allow, full=None, **k):
        ok = S.add(lambda m, q, uv: A.face(m, [W(p) for p in q], n, uv=full or uv), mat, rng.choice(cells), L(x, y, z), Vector((-n[0], n[2], n[1])), Vector((-up[0], up[2], up[1])), w, h, allow, flipu=rng.random() < .5, **k)
        rep[kind] = rep.get(kind, 0) + ok; return ok
    spin = lambda: (lambda a: (math.cos(a), 0, math.sin(a)))(U(0, 2 * math.pi)); size = lambda lo, hi: lo * (hi / lo) ** (rng.random() ** 1.6); UP = (0, 1, 0)
    def flat(x0, x1, z0, z1, y, al, dens, key, oil=1.0, moss=1.0, nr=UP, hy=None):
        ar = (x1 - x0) * (z1 - z0) / 1000.0 * dens; yy = hy or (lambda x, z: y)
        for kind, mat, cells, cnt, lo, hi, lay, g in (("넓은 얼룩", "wearg", range(4, 8), 8, 7, 26, 0, .25), ("흙먼지", "wearf", (14, 15), 9, 3, 15, 2, .2), ("기름", "wearf", range(0, 4), 6 * oil, 1.5, 7, 2, 0), ("기름 방울", "wearf", range(0, 4), 8 * oil, .4, 1.6, 2, 0),
                                                      ("물웅덩이", "wearf", range(4, 8), 5, 2, 12, 2, .25), ("이끼", "wearf", (12, 13), 12 * moss, 1, 6, 2, .2), ("부스러기", "wearg", range(12, 16), 10, 2, 8, 3, .25)):
            c = cnt * ar
            for t in range(int(c * 5) + 2):
                if c <= 0:
                    break
                x, z = U(x0, x1), U(z0, z1)
                if lay and rng.random() > TU.patchy(x, z, key=key + len(kind), sharp=4) ** 1.6:
                    continue
                d = size(lo, hi); c -= go(kind, mat, cells, x, yy(x, z), z, nr, spin(), d, d * U(.55, 1.05), al, layer=lay, gap=g)
    def wall(ax, c, n, a0, a1, y0, y1, al, dens, key):
        """평평한 벽 한 면: 넓은 얼룩 · 밑 때 · 위에서 흐른 물때 · 벗겨짐."""
        P = lambda t: (t, c) if ax == "x" else (c, t); ln = (a1 - a0) / 10 * dens; H = y1 - y0
        for _ in range(int(ln * 3)):
            w = U(3, 14); h = min(H * .9, w * U(.4, .9)); x, z = P(U(a0, a1)); go("벽 얼룩", "wearg", range(4, 8), x, U(y0 + h / 2, y1 - h / 2), z, n, UP, w, h, al, shrink=.95, clear=.06, layer=0, gap=0)
        t = a0 + U(0, 2)
        while t < a1:
            w = U(2.5, 10); x, z = P(t + w / 2); q = TU.patchy(x, z, key=key, scale=.06)
            if rng.random() < dens * (.4 + .7 * q):
                h = min(H * .95, U(.8, 2.2) + 2 * q * rng.random()); go("벽 밑 때", "wearg", range(0, 4), x, y0 + h / 2 + .01, z, n, UP, w, h, al, shrink=.95, clear=.06, layer=1, gap=0)
            if rng.random() < dens * (.35 + .8 * q):
                h = min(H * .95, U(1.2, 3.5) + 3 * q * rng.random()); go("벽 물때", "wearg", range(8, 12), x, y1 - h / 2 - .02, z, n, UP, w * .7, h, al, shrink=.95, clear=.06, layer=1, gap=0)
            t += w * U(.5, 1.1)
        for _ in range(int(ln * 3.5)):
            d = size(.7, 4.5); h = min(H * .9, d * U(.6, 1.1)); x, z = P(U(a0, a1))
            if rng.random() < .25 + TU.patchy(x, z, key=key + 5, scale=.08):
                go("벽 벗겨짐", "wearw", range(12, 16), x, U(y0 + h / 2, y1 - h / 2), z, n, UP, d, h, al, clear=.06, layer=2, gap=.2)
    FL = ("floor",); CO = ("conc",)
    # 바닥 칠 선 (통로·하역 띠): 닳아 끊김
    quad = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for (ax, c, a0, a1) in (("z", -650.6, -1846, -1804), ("z", -637.4, -1846, -1804), ("z", -604.6, -1846, -1804), ("z", -591.4, -1846, -1804), ("z", -585.5, -1846, -1804), ("x", -1798.0, -656, -568), ("x", -1780.5, -656, -568)):
        t = a0
        while t < a1:
            l = U(1.2, 4.5); x, z = (t + l / 2, c) if ax == "x" else (c, t + l / 2)
            if rng.random() < .72:
                go("칠 선", "paint", (0,), x, F, z, UP, (1, 0, 0) if ax == "x" else (0, 0, 1), .42, l * .97, FL, full=[(u, v * l / 4 + TU.h01(t)) for u, v in quad], layer=-.2, gap=0, clear=.3)
            t += l
    flat(xi0, xi1, zn, zs, F, FL, 1.5, 3, 1.2, .5); flat(X1, -523, zn, -1794, P0, FL, 1.5, 6, .2, 2.0); flat(xi0, OX, zn, -1797, M, ("lino", "deck"), 2.0, 9, .1, .6); flat(OX, -572, zn, -1853, M, ("deck",), 1.6, 12, .2, .6)
    flat(OX, -592, -1805, -1799, M, ("deck",), 1.6, 13, .2, .6); flat(xi0, OX, -1859, OZ, M + 10.6, ("metal",), 2.0, 14, 0, .3)
    for _ in range(26):                                                  # 지게차 타이어 자국
        w = U(6, 13); al = rng.random() < .6; go("타이어", "wearf", range(8, 12), U(-652, -570) if al else rng.choice((-657, -634, -610, -588)) + U(-2, 2), F, U(-1797, -1780) if al else U(-1842, -1803), UP, (U(-.2, .2), 0, 1) if al else (1, 0, U(-.2, .2)), w, U(4, 6), FL, layer=2, gap=0)
    sa, ca = math.sin(Y.SA_A), math.cos(Y.SA_A)
    flat(Y.SA_X + 1, -535, -1856, -1824, 0, ("road",), 2.2, 16, .5, 1.6, nr=(sa, ca, 0), hy=lambda x, z: M - (x - Y.SA_X) * math.tan(Y.SA_A))
    r = [q for q in ROWS if q[0] == "고가 F3 조각"][0]; a2 = -math.radians(r[8])
    flat(-552, -525, -1819, -1793, 0, ("road",), 2.2, 18, .3, 1.6, nr=(0, math.cos(a2), -math.sin(a2)), hy=lambda x, z: r[3] + .75 / math.cos(a2) + (z - r[4]) * math.tan(a2))
    wall("x", Z0, (0, 0, 1), X0, X1, G + .1, BASE - .35, CO, 1.5, 20); wall("x", Z1, (0, 0, -1), X0, X1, G + .1, BASE - .35, CO, 1.5, 21); wall("z", X0, (-1, 0, 0), Z1, Z0, G + .1, BASE - .35, CO, 1.4, 22); wall("z", X1, (1, 0, 0), Z1, Z0, P0, BASE - .35, CO, 1.5, 23)
    wall("x", zs, (0, 0, -1), xi0, xi1, F, BASE, CO, 1.3, 24); wall("x", zn, (0, 0, 1), xi0, xi1, F, BASE, CO, 1.3, 25); wall("z", xi0, (1, 0, 0), zn, zs, F, BASE, CO, 1.3, 26); wall("z", xi1, (-1, 0, 0), zn, zs, F, BASE, CO, 1.3, 27)
    for y0, y1, k in ((F, M - 1, 0), (M, M + 10, 4)):
        wall("z", OX, (1, 0, 0), zn, OZ, y0, y1, ("core",), 2.0, 30 + k); wall("x", OZ, (0, 0, 1), xi0, OX, y0, y1, ("core",), 2.0, 31 + k); wall("z", OX - T, (-1, 0, 0), zn, OZ, y0, y1, ("core",), 1.6, 32 + k); wall("x", OZ - T, (0, 0, -1), xi0, OX, y0, y1, ("core",), 1.6, 33 + k)
    wall("z", -523.0, (-1, 0, 0), -1804, -1794.2, P0, 29.2, CO, 1.5, 40); wall("z", -522.0, (1, 0, 0), -1804, -1794.2, P0, 29.2, CO, 1.5, 41); wall("x", -1793.2, (0, 0, 1), -555, -535, P0, 29.2, CO, 1.5, 42)
    A.finish(col)
    for o in col.objects:
        if o.name.startswith("WarehouseWear"):
            o.data.materials[0].diffuse_color = {"f": (.24, .20, .14, 1), "w": (.40, .36, .30, 1), "g": (.33, .28, .20, 1), "t": (.86, .72, .22, 1)}[o.name[-1]]
    return "낡음 조각 %d (못 놓음 %d) %s" % (S.n, S.miss, rep)


# ---------------- 빌드 ----------------
def build(seed=24, cull=True):
    GOPS.clear(); CHUNKS.clear(); LOOSE.clear(); EDGE.clear(); same_as_studio()
    col = _col("Warehouse"); rng = random.Random(seed); R = lambda k: random.Random(seed * 100 + k); AS = {}
    def acc(k, real):
        n = real if cull else "X" + k                                    # 검사 때는 종류별로 이름을 나눔
        return AS.setdefault(n, Acc("Warehouse" + n, ORG))
    step = lambda s: print("STEP", s, flush=True)
    AS["FrameW"], AS["FrameE"] = Acc("WarehouseFrameW", ORG), Acc("WarehouseFrameE", ORG)
    frameAS = {"frameW": AS["FrameW"], "frameE": AS["FrameE"]}
    grid(R(1)); pshell(frameAS, G + .01 if cull else -1e9); ramp(AS["FrameW"]); step("콘크리트·사무실")
    sk = {"남쪽 벽": acc("sheetS", "SkinS"), "북쪽 벽": acc("sheetN", "SkinN"), "서쪽 벽": acc("sheetW", "SkinW"), "동쪽 벽": acc("sheetE", "SkinE")}
    walls(sk, acc("trim", "Detail"), acc("pane", "Detail"), R(2)); step("골판 벽")
    roof({1: acc("roofS", "RoofS"), -1: acc("roofN", "RoofN")}, acc("purlin", "Steel"), R(3)); step("지붕")
    frame_steel(acc("frame", "Steel"), R(4)); step("철골")
    posts(acc("post", "Inside")); rails(acc("rail", "Inside"), R(5)); stairs(acc("stair", "Inside"), acc("hand", "Inside"), R(6)); step("통로·계단")
    doors(acc("door", "Detail"), R(7)); awning(acc("awn", "Detail"), acc("awnsheet", "SkinS"), R(8)); step("문·차양")
    racks(acc("rack", "Rack"), acc("load", "Load"), R(9)); forklift(acc("fork", "Truck")); trailer(acc("trailer", "Truck"), R(10)); step("선반·짐·차")
    east(acc("slab", "Ruin"), acc("rebar", "Ruin"), acc("ruinsheet", "SkinE"), acc("chunk", "Ruin"), R(11)); litter(acc("litter", "Load"), None, R(12)); step("무너진 동쪽")
    cu = sum(cull_hidden(A) for A in AS.values()) if cull else 0
    rep = []
    for A in AS.values():
        rep += A.finish(col)
    for o in col.objects:
        m = o.data.materials[0]; c = RGB.get(o.name.split("_")[-1], (.5, .5, .5)); m.diffuse_color = (c[0], c[1], c[2], 1)
    rep.sort(key=lambda t: -t[1])
    return "메시 %d, 삼각형 %d, 숨은 면 지움 %d, 큰 것 %s" % (len(rep), sum(t for _, t in rep), cu, rep[:6])


def stand_check(col):
    """밟는 면: 상자 모형 윗면과 메시 윗면 높이가 맞는지 (0.3 넘게 다르면 알림)."""
    vs, ps = [], []
    for o in col.objects:
        b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); bad, n = {}, 0
    def ray(nm, x, y, z):
        nonlocal n
        loc, _, _, d = t.ray_cast(Vector((ORG[0] - x, z - ORG[2], y + .9 - ORG[1])), Vector((0, 0, -1)), 6); n += 1
        e = None if loc is None else d - .9
        if e is None or abs(e) > .3:
            bad.setdefault(nm, []).append((round(x, 1), round(z, 1), None if e is None else round(-e, 2)))
    for r in ROWS:
        if abs(r[8]) + abs(r[9]) + abs(r[10]) < .01 and r[1] in ("floor", "deck", "step", "shelf"):
            x0, x1, y0, y1, z0, z1 = EXT(r); nx, nz = max(1, int((x1 - x0) / 3)), max(1, int((z1 - z0) / 3))
            for i in range(nx):
                for j in range(nz):
                    x, z = x0 + (x1 - x0) * (i + .5) / nx, z0 + (z1 - z0) * (j + .5) / nz
                    if any(q is not r and q[1] not in ("glass",) and abs(x - q[2]) < q[5] / 2 + .4 + 2.5 * (abs(q[9]) % 90 > 1) and abs(z - q[4]) < q[7] / 2 + .4 + 2.5 * (abs(q[9]) % 90 > 1) and q[3] + q[6] / 2 > y1 + .02 and q[3] - q[6] / 2 < y1 + 1.2 for q in ROWS):
                        continue
                    ray(r[0], x, y1, z)
    for i in range(12):
        for j in range(10):
            a, b = 1 + 37 * i / 11, 1.2 + 31.6 * j / 9; p = f3p(a, 0, b); ray("고가 F3 상판", *p)
    for (nm, x0, x1, ya, yb, z0, z1) in (("찢긴 곳 비탈", -563.5, -555.5, F, P0, -1820, -1806), ("상판 끝 비탈", -533.6, -529.6, Y.SA_LOW, P0, -1845.5, -1832.5)):
        for i in range(8):
            for j in range(8):
                q = (i + .5) / 8; ray(nm, x0 + (x1 - x0) * q, ya + (yb - ya) * q, z0 + (z1 - z0) * (j + .5) / 8)
    return "점 %d, 어긋남 %d %s" % (n, sum(map(len, bad.values())), {k: (len(v), v[:8]) for k, v in bad.items()})


def export():
    obs = [o for o in bpy.data.collections["Warehouse"].objects if o.type == "MESH"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Warehouse.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    C = {}
    for o in obs:
        vs = [v.co for v in o.data.vertices]; c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]; C[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    json.dump(C, open(os.path.join(OUT, "Warehouse_centers.json"), "w"), indent=1)
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs}; big = {k: v for k, v in tri.items() if v > 20000}
    return "내보냄 %d, 삼각형 %d, 2만 넘는 것 %s" % (len(obs), sum(tri.values()), big)


VIEWS = {"1_se": ((-505, 78, -1705), (-600, 38, -1815)), "2_ne": ((-492, 62, -1868), (-562, 34, -1828)), "3_tear": ((-600, 47, -1812), (-562, 38, -1840)), "4_aisle": ((-655, 34, -1786), (-610, 36, -1830)),
         "5_office": ((-640, 47, -1800), (-668, 38, -1835)), "6_roof": ((-600, 130, -1770), (-605, 50, -1822)), "7_docks": ((-655, 33, -1738), (-600, 34, -1776)), "8_nw": ((-720, 80, -1915), (-620, 42, -1830)),
         "9_stairE": ((-604, 42, -1838), (-578, 36, -1852)), "10_slab": ((-520, 40, -1800), (-556, 30, -1840)), "11_fork": ((-634, 34, -1806), (-622, 31, -1796)), "12_walk": ((-655, 45.5, -1857), (-590, 41, -1857)),
         "13_rack": ((-634, 36, -1826), (-645, 37, -1826)), "14_under": ((-566, 33, -1786), (-600, 45, -1830))}


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if "check" in args:
        LEDGER.reset("report")
        print("BUILD", build(cull=False), flush=True)
        try:
            print("LEDGER", str(LEDGER.summary())[:int(os.environ.get("LDG", "5000"))], flush=True)
        except Exception as e:
            print("LEDGER 오류", e, flush=True)
        LEDGER.reset("off")
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read(), globals())
        kinds = {}                                                       # 물건 종류마다 재질을 합쳐 닫힌 덩어리로 (재질 경계가 겹침으로 잘못 잡히지 않게)
        for o in bpy.data.collections["Warehouse"].objects:
            k = o.name.rsplit("_", 1)[0]; kinds.setdefault("WarehouseFrame" if "Frame" in k else k, []).append(o)
        for obs in kinds.values():
            if len(obs) > 1:
                with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
                    bpy.ops.object.join()
        print("OVER", check_overlaps(["Warehouse"], limit=int(os.environ.get("OVL", "70"))), flush=True)
    print("BUILD", build(), flush=True); print("LOOSE", LOOSE)
    if "check" in args:
        print("STAND", stand_check(bpy.data.collections["Warehouse"]), flush=True)
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        print("COPL", check_coplanar(["Warehouse"], limit=int(os.environ.get("OVL", "25"))), flush=True)
    if "export" in args or "prev" in args and os.environ.get("NOWEAR") is None:
        print("WEAR", wear(bpy.data.collections["Warehouse"]), flush=True)
    if "export" in args:
        print(export(), flush=True)
    if "prev" in args:
        bpy.context.scene.view_settings.exposure = 1.1; preview(args[args.index("prev") + 1])
