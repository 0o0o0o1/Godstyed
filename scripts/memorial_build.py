# 성당 앞 추모 쉼터 (2026-12-09, docs/zones/Town_이어서할일.md 0-16)
# 실행: 백그라운드 Blender — D:\blender.exe -b --factory-startup --python <러너>, 러너는 이 파일을 exec 한 뒤 build_memorial() → export_memorial().
# 원본 = scripts/memorial_blockout.lua (Studio Memorial_Blockout 46 파트, 길 찾기 7/7). 수치는 그 파일과 같게 옮김.
# 모델 1개 "Memorial", 원점(월드) (−190, 0.5, −151), 회전 없음. 로컬 = 월드 − 원점, Blender = (−lx, lz, ly).
#   exports/Memorial_centers.json = 메시마다 꼭짓점 범위 가운데(Roblox 로컬) → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 도우미(Acc·obox·box·prism·cyl·_runs·fix_tj·cull_hidden·_col)는 shopstrip_build.py 를 exec 해서 씀 (RGB·UVSC 는 아래에서 바꿈).
# 돌담 = 칸 격자: 모르타르 심(블록아웃 상자 그대로) + 겉면에 0.06~0.09 튀어나온 돌 블록(줄눈 0.05) + 갓돌(넘침 0.14, 이음 홈).
#   → 블록끼리·심과 맞닿은 면은 격자에서 사라져 겹침/같은 평면이 원리적으로 없음. 갓돌 깨진 곳은 cut.
# 벽·게시판의 사진·쪽지·천 = 얇은 판(한 면), 가장 튀어나온 돌 면에서 0.06 + 겹치면 층마다 0.05 더 띄움.
# 아틀라스 UV (텍스처 단계용): photo 4×4, paper 4×4, cloth 4×2 칸.
# 나무 3그루(화단 마른 나무 · 서쪽 잔디 2)는 Blender 에서 안 만듦 — Studio 에서 맵 나무(ForestKit Tree_DeadB, Chapel TreeB)를 복제.
# 충돌 = Studio 에서 블록아웃 파트 복제 (Memorial.Collision). 메시는 충돌 없음.
exec(open(r"D:\god\scripts\shopstrip_build.py", encoding="utf-8").read())
from mathutils import Matrix

ORIGIN = (-190.0, 0.5, -151.0)
PV = 0.7                     # 포장 윗면
RGB = {"stone": (0.6, 0.58, 0.54), "mortar": (0.42, 0.41, 0.38), "cap": (0.66, 0.64, 0.6), "pave": (0.5, 0.49, 0.46),
       "soil": (0.24, 0.19, 0.14), "wood": (0.45, 0.34, 0.24), "iron": (0.2, 0.2, 0.21), "rust": (0.42, 0.26, 0.16),
       "ash": (0.14, 0.13, 0.12), "tarp": (0.2, 0.33, 0.45), "photo": (0.55, 0.5, 0.45), "paper": (0.86, 0.84, 0.78),
       "cloth": (0.7, 0.3, 0.3), "wax": (0.9, 0.87, 0.78), "glass": (0.7, 0.8, 0.8), "wrap": (0.78, 0.74, 0.68),
       "flower": (0.38, 0.16, 0.16), "stem": (0.3, 0.27, 0.17), "plush": (0.55, 0.4, 0.28), "plush2": (0.85, 0.8, 0.76),
       "string": (0.6, 0.1, 0.1), "pin": (0.75, 0.2, 0.2), "frame": (0.22, 0.17, 0.13)}
UVSC = {"stone": (8.0, 8.0), "mortar": (8.0, 8.0), "cap": (10.0, 10.0), "pave": (16.0, 16.0), "soil": (8.0, 8.0),
        "wood": (4.0, 4.0), "iron": (4.0, 4.0), "rust": (4.0, 4.0), "tarp": (8.0, 8.0), "frame": (2.0, 2.0)}
R2 = lambda v: round(v, 3)


# ---------------- 칸 격자 (조각마다 따로) ----------------
MORTAR, STONE, CAP, PAVE, SOIL, WOOD = 1, 2, 3, 4, 5, 6
CODE_MAT = {MORTAR: ("stone", "mortar"), STONE: ("stone", "stone"), CAP: ("cap", "cap"), PAVE: ("pave", "pave"),
            SOIL: ("soil", "soil"), WOOD: ("wood", "wood")}
MATS = sorted({m for v in CODE_MAT.values() for m in v})
MID = {m: i + 1 for i, m in enumerate(MATS)}
GOPS = []


def gadd(m, x0, x1, y0, y1, z0, z1):
    GOPS.append((m, R2(min(x0, x1)), R2(max(x0, x1)), R2(min(y0, y1)), R2(max(y0, y1)), R2(min(z0, z1)), R2(max(z0, z1))))


def gcut(x0, x1, y0, y1, z0, z1):
    gadd(0, x0, x1, y0, y1, z0, z1)


def gshell(A):
    """GOPS → 경계면만 A 에 넣고 GOPS 비움. 땅·포장 위 밑면(y ≤ 0.7)은 안 만듦."""
    global GOPS
    R = lambda v: round(v, 4)
    xs = np.array(sorted({R(v) for o in GOPS for v in (o[1], o[2])}))
    ys = np.array(sorted({R(v) for o in GOPS for v in (o[3], o[4])}))
    zs = np.array(sorted({R(v) for o in GOPS for v in (o[5], o[6])}))
    G = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in GOPS:
        G[np.searchsorted(xs, R(x0)):np.searchsorted(xs, R(x1)), np.searchsorted(ys, R(y0)):np.searchsorted(ys, R(y1)),
          np.searchsorted(zs, R(z0)):np.searchsorted(zs, R(z1))] = m
    top = np.zeros(8, dtype=np.int32); side = np.zeros(8, dtype=np.int32)
    for c, (t, s) in CODE_MAT.items():
        top[c] = MID[t]; side[c] = MID[s]
    inv = {v: k for k, v in MID.items()}
    if LEDGER.active:
        LEDGER.cells(A, xs, ys, zs, G)
    P = np.zeros(tuple(s + 2 for s in G.shape), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = G
    quads = []
    for axis in range(3):
        cuts = (xs, ys, zs)[axis]
        for p in range(G.shape[axis] + 1):
            if axis == 0:
                L, Rr = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, Rr = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, Rr = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            c = cuts[p]
            for sgn, mask, cell in ((+1, (L != 0) & (Rr == 0), L), (-1, (L == 0) & (Rr != 0), Rr)):
                if not mask.any():
                    continue
                if axis == 1 and sgn == -1 and c <= PV + 1e-6:
                    continue
                fm = np.where(mask, (top if axis == 1 else side)[cell], 0)
                for (u0, u1, v0, v1, key) in _runs(fm):
                    if axis == 0:
                        a0, a1 = ys[u0], ys[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(c, a0, b0), (c, a1, b0), (c, a1, b1), (c, a0, b1)]
                    elif axis == 1:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
                    else:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = ys[v0], ys[v1]
                        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
                    nrm = [0, 0, 0]; nrm[axis] = sgn
                    quads.append((pts, tuple(nrm), inv[int(key)]))
    for poly, nrm, fm in fix_tj(quads):
        A.face(fm, poly, nrm)
    GOPS = []


def face_blocks(rng, axis, t, sgn, a0, a1, y0, y1, proud=(0.06, 0.09), ch=0.62, blen=(0.9, 2.0), gap=0.05):
    """세로 면(법선 axis 'x'|'z', 평면 t, 바깥 sgn)에 돌 블록 쌓기. a = 다른 가로축 범위."""
    n = max(1, int(round((y1 - y0) / ch)))
    h = (y1 - y0) / n
    for k in range(n):
        yb, yt = y0 + k * h + (gap / 2 if k else 0.0), y0 + (k + 1) * h - gap / 2
        a = a0 - rng.uniform(0, blen[0]) if k % 2 else a0
        while a < a1 - 1e-6:
            L = rng.uniform(*blen)
            b = min(a + L, a1)
            if a1 - b < 0.5:
                b = a1
            s, e = max(a, a0) + (gap / 2 if a > a0 + 1e-6 else 0), b - (gap / 2 if b < a1 - 1e-6 else 0)
            if e - s > 0.2:
                p = round(rng.uniform(*proud), 2)
                if axis == "x":
                    gadd(STONE, t, t + sgn * p, yb, yt, s, e)
                else:
                    gadd(STONE, s, e, yb, yt, t, t + sgn * p)
            a = b


# ---------------- 낮은 담 ----------------
YCAP, YTOP, OH = 2.05, 2.3, 0.14
BROKEN = []                          # (중심 x, z, 방향 axis) — 떨어진 갓돌 놓을 곳


def low_wall(A, rng, along, a0, a1, t0, t1, faces, ends=(), cap_cut=(), broken=(), oh_skip=()):
    """along 'x'|'z' = 길이 축. faces = [(sgn, [(a0,a1,y0)])] 블록 붙일 긴 면 구간. ends = [(a, sgn, y0)] 끝면.
    broken = [(a0,a1)] 갓돌 없는 구간. oh_skip = [(sgn, a0, a1)] 갓돌 넘침 자를 구간."""
    def g(code, a_0, a_1, y_0, y_1, t_0, t_1, cut=False):
        if along == "x":
            (gcut if cut else (lambda *v: gadd(code, *v)))(a_0, a_1, y_0, y_1, t_0, t_1)
        else:
            (gcut if cut else (lambda *v: gadd(code, *v)))(t_0, t_1, y_0, y_1, a_0, a_1)
    tax = "z" if along == "x" else "x"
    g(MORTAR, a0, a1, 0.5, YCAP, t0, t1)
    for sgn, segs in faces:
        for (s0, s1, yb) in segs:
            face_blocks(rng, tax, t1 if sgn > 0 else t0, sgn, s0, s1, yb, YCAP)
    for (a, sgn, yb) in ends:
        face_blocks(rng, "x" if along == "x" else "z", a, sgn, t0, t1, yb, YCAP, blen=(0.4, 0.6))
    g(CAP, a0, a1, YCAP, YTOP, t0 - OH, t1 + OH)
    for (sgn, s0, s1) in oh_skip:
        if sgn > 0:
            g(0, s0, s1, YCAP, YTOP, t1, t1 + OH, cut=True)
        else:
            g(0, s0, s1, YCAP, YTOP, t0 - OH, t0, cut=True)
    a = a0 + rng.uniform(1.6, 2.6)
    while a < a1 - 0.8:
        g(0, a - 0.02, a + 0.02, YCAP, YTOP, t0 - OH, t1 + OH, cut=True)   # 갓돌 이음 홈
        a += rng.uniform(2.0, 3.0)
    for (s0, s1) in broken:
        g(0, s0, s1, YCAP, YTOP, t0 - OH, t1 + OH, cut=True)
        # 깨진 끝: 한쪽 갓돌 모서리 떨어짐
        g(0, s1, s1 + 0.5, YCAP + 0.12, YTOP, t0 - OH, (t0 + t1) / 2, cut=True)
        BROKEN.append(((s0 + s1) / 2, along))
    gshell(A)


def low_walls(A, rng):
    # 남 서쪽: x −191..−168, z −111..−110. 안(−z, 광장) 0.7 부터, 바깥(+z) 0.5 부터. 동쪽 끝(−168)은 입구 기둥.
    low_wall(A, rng, "x", -191, -168, -111, -110, [(-1, [(-190, -168, PV)]), (+1, [(-191, -168, 0.5)])],
             ends=[(-191, -1, 0.5)], broken=[(-184.2, -182.0)], oh_skip=[(-1, -191, -189.86)])
    # 남 동쪽: x −152..−129
    low_wall(A, rng, "x", -152, -129, -111, -110, [(-1, [(-152, -130, PV)]), (+1, [(-152, -129, 0.5)])],
             ends=[(-129, +1, 0.5)], oh_skip=[(-1, -130.14, -129)])
    # 서: z −151..−111, x −191..−190. 안(+x) z −150..−111, 바깥(−x) 전부.
    low_wall(A, rng, "z", -151, -111, -191, -190, [(+1, [(-150, -111, PV)]), (-1, [(-151, -111, 0.5)])],
             ends=[(-151, -1, 0.5)], broken=[(-125.0, -122.6)], oh_skip=[(+1, -151, -149.86)])
    # 북: x −190..−129, z −151..−150. 안(+z): 추모 벽 뒤(x −180..−140)는 블록·넘침 없음.
    low_wall(A, rng, "x", -190, -129, -151, -150, [(+1, [(-190, -180, PV), (-140, -130, PV)]), (-1, [(-190, -129, 0.5)])],
             ends=[(-129, +1, 0.5)], broken=[(-161.0, -158.4)], oh_skip=[(+1, -181, -139), (+1, -130.14, -129)])
    # 동 북: x −130..−129, z −150..−136 (남쪽 끝 = 정자 길 열림)
    low_wall(A, rng, "z", -150, -136, -130, -129, [(-1, [(-150, -136, PV)]), (+1, [(-150, -136, 0.5)])],
             ends=[(-136, +1, PV)], oh_skip=[(-1, -150, -149.86)])
    # 동 남: x −130..−129, z −128..−111
    low_wall(A, rng, "z", -128, -111, -130, -129, [(-1, [(-128, -111, PV)]), (+1, [(-128, -111, 0.5)])],
             ends=[(-128, -1, PV)], broken=[(-120.5, -118.3)])


def gate_piers(A, rng):
    for (x0, x1, side) in ((-168, -166, +1), (-154, -152, -1)):
        gadd(MORTAR, x0, x1, 0.5, 4.2, -111, -109.5)
        face_blocks(rng, "z", -111, -1, x0, x1, PV, 4.2, blen=(0.6, 1.0))          # 광장 쪽
        face_blocks(rng, "z", -109.5, +1, x0, x1, 0.5, 4.2, blen=(0.6, 1.0))       # 보도 쪽
        gx = x1 if side > 0 else x0                                                # 입구 쪽 면
        face_blocks(rng, "x", gx, side, -111, -109.5, PV, 4.2, blen=(0.5, 0.75))
        ox = x0 if side > 0 else x1                                                # 담 쪽 면: 담 위로만
        face_blocks(rng, "x", ox, -side, -111, -109.5, YTOP, 4.2, blen=(0.5, 0.75))
        gadd(CAP, x0 - 0.12, x1 + 0.12, 4.2, 4.5, -111.12, -109.38)
        gshell(A)


# ---------------- 추모 벽 ----------------
WALL_FRONT = -148.2 + 0.07          # 벽 앞 돌 블록 면 (고르게 0.07)


def memorial_wall(A, rng):
    gadd(MORTAR, -178, -142, PV, 7.2, -149.6, -148.2)
    face_blocks(rng, "z", -148.2, +1, -178, -142, 1.7, 7.2, proud=(0.07, 0.07), ch=0.7, blen=(1.2, 2.2))
    gadd(STONE, -178, -177, PV, 1.7, -149.6, -148.2); gadd(STONE, -143, -142, PV, 1.7, -149.6, -148.2)
    gadd(CAP, -178, -142, 7.2, 7.7, -149.9, -147.9)
    gcut(-146.2, -144.9, 7.48, 7.7, -148.4, -147.9)          # 갓돌 앞 모서리 깨짐
    gcut(-171.3, -170.6, 7.55, 7.7, -148.4, -148.1)
    # 양 끝 기둥 (x −180..−178 · −142..−140, z −150..−147.6, 0.7..8.5)
    for (x0, x1, out) in ((-180, -178, -1), (-142, -140, +1)):
        gadd(MORTAR, x0, x1, PV, 8.2, -150, -147.6)
        face_blocks(rng, "z", -147.6, +1, x0, x1, PV, 8.2, blen=(0.7, 1.1))
        face_blocks(rng, "x", x0 if out < 0 else x1, out, -149.8, -147.6, PV, 8.2, blen=(0.6, 0.9))
        inner = x1 if out < 0 else x0                                       # 벽 쪽 면: 벽 앞 z −148.2..−147.6 만
        face_blocks(rng, "x", inner, -out, -148.2 + 0.08, -147.6, 7.75, 8.2, proud=(0.06, 0.06), blen=(0.5, 0.6))
        gadd(CAP, x0 - 0.12, x1 + 0.12, 8.2, 8.5, -150, -147.48)
    # 촛불 단 + 디딤
    gadd(STONE, -177, -143, PV, 1.5, -148.2, -146.4)
    gadd(CAP, -177.1, -142.9, 1.5, 1.7, -148.2, -146.3)
    gadd(STONE, -177, -143, PV, 1.0, -146.4, -145.2)
    gshell(A)


# ---------------- 포장 · 화단 ----------------
SUNK = [(-184, -115), (-176, -130), (-146, -126), (-138, -140), (-170, -118), (-156, -140), (-118, -144), (-110, -126.5)]


def paving(A, rng):
    gadd(PAVE, -190, -130, 0.5, PV, -150, -111)
    gadd(PAVE, -166, -154, 0.5, PV, -111, -109.1)
    gadd(PAVE, -130, -126, 0.5, PV, -136, -128)
    gadd(PAVE, -126, -104, 0.5, PV, -146, -124)
    for (x, z) in SUNK:                     # 내려앉은 판 몇 장
        gcut(x - 1, x + 1, PV - 0.08, PV, z - 1, z + 1)
    gshell(A)


def planter(A, rng):
    x0, x1, z0, z1 = -166, -154, -134, -126
    gadd(MORTAR, x0, x1, PV, 1.7, z0, z1)
    gcut(x0 + 0.6, x1 - 0.6, 1.4, 1.7, z0 + 0.6, z1 - 0.6)
    gadd(SOIL, x0 + 0.6, x1 - 0.6, PV, 1.4, z0 + 0.6, z1 - 0.6)
    face_blocks(rng, "z", z0, -1, x0, x1, PV, 1.7, ch=0.5, blen=(0.8, 1.4))
    face_blocks(rng, "z", z1, +1, x0, x1, PV, 1.7, ch=0.5, blen=(0.8, 1.4))
    face_blocks(rng, "x", x0, -1, z0, z1, PV, 1.7, ch=0.5, blen=(0.8, 1.4))
    face_blocks(rng, "x", x1, +1, z0, z1, PV, 1.7, ch=0.5, blen=(0.8, 1.4))
    for (a, b, c, d) in ((x0 - 0.12, x1 + 0.12, z0 - 0.12, z0 + 0.6), (x0 - 0.12, x1 + 0.12, z1 - 0.6, z1 + 0.12),
                         (x0 - 0.12, x0 + 0.6, z0 + 0.6, z1 - 0.6), (x1 - 0.6, x1 + 0.12, z0 + 0.6, z1 - 0.6)):
        gadd(CAP, a, b, 1.7, 1.9, c, d)
    gshell(A)


# ---------------- 얇은 판 (사진·쪽지·천) ----------------
ATLAS = {"photo": (4, 4), "paper": (4, 4), "cloth": (4, 2)}


def plate(A, mat, c, u, v, hu, hv, n, cell):
    """c 가운데, u·v 단위 방향(월드), 반 크기, n 바깥 법선. cell = 아틀라스 칸 번호."""
    c, u, v = Vector(c), Vector(u), Vector(v)
    cu, cv = ATLAS[mat]
    i, j = cell % cu, (cell // cu) % cv
    pts = [c - u * hu - v * hv, c + u * hu - v * hv, c + u * hu + v * hv, c - u * hu + v * hv]
    uv = [(i / cu, j / cv), ((i + 1) / cu, j / cv), ((i + 1) / cu, (j + 1) / cv), (i / cu, (j + 1) / cv)]
    A.face(mat, [tuple(p) for p in pts], tuple(n), uv=uv)


def scatter_plates(A, rng, n_items, x0, x1, y0, y1, plane, sgn, kinds, max_layer=3, dens=None):
    """세로 면(z = plane, 바깥 sgn)에 판 붙이기. 겹치면 층마다 0.05 더 띄움. 판 목록(x,y,r,layer) 돌려줌."""
    placed = []
    tries = 0
    while len(placed) < n_items and tries < n_items * 30:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if dens and rng.random() > dens(x, y):
            continue
        mat, (w0, w1), (h0, h1) = rng.choice(kinds)
        hw, hh = rng.uniform(w0, w1) / 2, rng.uniform(h0, h1) / 2
        if x - hw * 1.2 < x0 or x + hw * 1.2 > x1 or y - hh * 1.2 < y0 or y + hh * 1.2 > y1:
            continue
        r = math.hypot(hw, hh)
        lay = 0
        for (px, py, pr, pl, _) in placed:
            if math.hypot(px - x, py - y) < pr + r:
                lay = max(lay, pl + 1)
        if lay > max_layer:
            continue
        ang = math.radians(rng.uniform(-9, 9))
        cs, sn = math.cos(ang), math.sin(ang)
        u, v = ((cs, sn, 0.0), (-sn, cs, 0.0)) if sgn > 0 else ((-cs, sn, 0.0), (sn, cs, 0.0))
        z = plane + sgn * (0.06 + 0.06 * lay)
        cu, cv = ATLAS[mat]
        plate(A, mat, (x, y, z), u, v, hw, hh, (0, 0, sgn), rng.randrange(cu * cv))
        placed.append((x, y, r, lay, hh))
    return placed


def wall_plates(A, rng):
    kinds = [("photo", (0.55, 0.8), (0.7, 1.0)), ("photo", (0.8, 1.1), (0.6, 0.8)), ("paper", (0.5, 0.9), (0.6, 1.1)),
             ("paper", (0.35, 0.5), (0.35, 0.5)), ("cloth", (0.6, 1.2), (0.5, 1.4))]
    dens = lambda x, y: max(0.15, 1.0 - abs(x + 160) / 22) * (1.0 if 2.3 < y < 5.8 else 0.45)
    scatter_plates(A, rng, 150, -177.6, -142.4, 1.95, 7.05, WALL_FRONT, +1, kinds, dens=dens)
    # 갓돌에 묶어 늘어뜨린 천 띠 (두께 0.06, 앞뒤로 보임)
    for k in range(9):
        x = -175 + k * 3.9 + rng.uniform(-0.8, 0.8)
        w = rng.uniform(0.25, 0.4); L = rng.uniform(1.4, 2.6)
        box(A, "cloth", x - w / 2, x + w / 2, 7.7 - L, 7.7, -147.84, -147.78)
        box(A, "cloth", x - w / 2, x + w / 2, 7.7, 7.76, -148.5, -147.78)


# ---------------- 회전체 (촛불·유리 촛대·꽃다발·인형·드럼통) ----------------
def lathe(A, prof, M, c, seg=10, noise=None, rest=None):
    """prof = [(r, y, 다음 마디 재질)], M = 3×3 회전(로컬 y = 축), c = 월드 가운데. rest = 바닥 y 면에 최저점을 맞춤."""
    rings = []
    for k, (r, y, _) in enumerate(prof):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r * (1 + (noise(k, i) if noise else 0.0))
            ring.append(M @ Vector((rr * math.cos(a), y, rr * math.sin(a))))
        rings.append(ring)
    sh = Vector(c)
    if rest is not None:
        sh.y = rest - min(p.y for rg in rings for p in rg)
    if LEDGER.active:
        LEDGER.points_hook(A, [p + sh for rg in rings for p in rg], axis=M @ Vector((0, 1, 0)), kind="lathe")
    for k in range(len(prof) - 1):
        mat = prof[k][2]
        if not mat:
            continue
        dr, dy = prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]
        for i in range(seg):
            j = (i + 1) % seg
            am = 2 * math.pi * (i + 0.5) / seg
            nl = M @ Vector((dy * math.cos(am), -dr, dy * math.sin(am)))
            if prof[k][0] < 1e-6:
                pts = [rings[k][0], rings[k + 1][j], rings[k + 1][i]]
            elif prof[k + 1][0] < 1e-6:
                pts = [rings[k][i], rings[k][j], rings[k + 1][0]]
            else:
                pts = [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]]
            A.face(mat, [tuple(p + sh) for p in pts], tuple(nl))
    return sh


def rot_to(d, roll=0.0):
    """로컬 +y 를 방향 d 로 돌리는 3×3."""
    d = Vector(d).normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    return q.to_matrix() @ Matrix.Rotation(roll, 3, "Y")


def sphere_prof(r, rings=5, mat="plush"):
    return [(r * math.sin(math.pi * k / rings), -r * math.cos(math.pi * k / rings), mat) for k in range(rings + 1)]


def candle(A, rng, x, y, z):
    r = rng.uniform(0.06, 0.13); h = rng.uniform(0.15, 0.6)
    prof = [(r, 0, "wax"), (r * 1.06, h * 0.25, "wax"), (r, h, "wax"), (r * 0.8, h - 0.03, "wax"), (0.015, h - 0.04, "string"),
            (0.012, h + 0.05, "string"), (0, h + 0.05, None)]
    lathe(A, prof, Matrix.Identity(3), (x, y, z), seg=8)
    return r


def jar_candle(A, rng, x, y, z):
    r = rng.uniform(0.17, 0.24); h = rng.uniform(0.4, 0.65)
    lathe(A, [(r, 0, "glass"), (r, h, "glass"), (r - 0.025, h, "glass"), (r - 0.025, 0.07, "glass"), (0, 0.07, None)],
          Matrix.Identity(3), (x, y, z), seg=10)
    hw = rng.uniform(0.08, 0.25)
    lathe(A, [(r - 0.06, 0.07, "wax"), (r - 0.06, 0.07 + hw, "wax"), (0, 0.07 + hw, None)], Matrix.Identity(3), (x, y, z), seg=10)
    return r


def bouquet(A, rng, x, y, z, yaw, L=None):
    L = L or rng.uniform(1.0, 1.5); R = L * rng.uniform(0.24, 0.3)
    prof = [(0, -0.35, "stem"), (0.05, -0.34, "stem"), (0.05, 0.0, "wrap"), (R, L, "wrap"), (R * 1.18, L + 0.06, "wrap"),
            (R * 0.92, L + 0.04, "flower"), (R * 0.95, L + R * 0.35, "flower"), (R * 0.7, L + R * 0.75, "flower"),
            (R * 0.35, L + R * 0.95, "flower"), (0, L + R, None)]
    tilt = math.radians(rng.uniform(6, 14))
    d = Vector((math.cos(yaw) * math.cos(tilt), math.sin(tilt), math.sin(yaw) * math.cos(tilt)))
    mid = (L + R - 0.35) / 2
    x, z = x - d.x * mid, z - d.z * mid
    lathe(A, prof, rot_to(d, rng.uniform(0, 6)), (x, y, z), seg=8, rest=y,
          noise=lambda k, i: (0.0 if k < 5 else 0.12 * math.sin(i * 2.7 + k * 1.3)))
    return L * 0.6


def teddy(A, rng, x, y, z, yaw, s=None):
    s = s or rng.uniform(0.7, 1.0)
    mat = rng.choice(("plush", "plush2"))
    fw = Vector((math.cos(yaw), 0, math.sin(yaw))); side = Vector((-fw.z, 0, fw.x)); up = Vector((0, 1, 0))
    rb, rh, re, ra, rl, rs = 0.32 * s, 0.24 * s, 0.08 * s, 0.11 * s, 0.13 * s, 0.08 * s
    parts = [(Vector((0, 0, 0)), rb)]
    hc = up * (rb + rh); parts.append((hc, rh))
    for sd in (-1, 1):
        parts.append((hc + (side * sd * 0.6 + up * 0.8).normalized() * (rh + re), re))
        parts.append(((side * sd * 0.85 + up * 0.2 + fw * 0.45).normalized() * (rb + ra), ra))
        parts.append(((side * sd * 0.5 - up * 0.55 + fw * 0.66).normalized() * (rb + rl), rl))
    parts.append((hc + fw * (rh + rs), rs))
    low = min((c.y - r) for c, r in parts)
    base = Vector((x, y - low, z))
    for c, r in parts:
        lathe(A, sphere_prof(r, 5, mat), Matrix.Identity(3), tuple(base + c), seg=8)
    return 0.55 * s


def photo_frame(A, rng, x, y, z, yaw):
    w, h, t = rng.uniform(0.6, 0.9), rng.uniform(0.75, 1.05), 0.07
    tilt = math.radians(rng.uniform(8, 14))
    fw = Vector((math.sin(yaw), 0, math.cos(yaw)))           # 앞(보는 쪽)
    sd = Vector((math.cos(yaw), 0, -math.sin(yaw)))
    upv = (Vector((0, 1, 0)) * math.cos(tilt) - fw * math.sin(tilt)).normalized()
    nv = sd.cross(upv).normalized()
    if nv.dot(fw) < 0:
        nv = -nv
    c = Vector((x, y, z)) + upv * (h / 2) + nv * (t / 2)
    c.y = y + (h / 2) * math.cos(tilt) + (t / 2) * math.sin(tilt) + 1e-3
    obox(A, {"*": "frame", "+z": None}, tuple(c), tuple(sd), tuple(upv), tuple(nv), w / 2, h / 2, t / 2)
    fc = c + nv * (t / 2)
    plate(A, "photo", tuple(fc), tuple(sd), tuple(upv), w / 2 - 0.08, h / 2 - 0.08, tuple(nv), rng.randrange(16))
    for (a, b, hu, hv) in ((0, h / 2 - 0.04, w / 2, 0.04), (0, -h / 2 + 0.04, w / 2, 0.04),
                           (w / 2 - 0.04, 0, 0.04, h / 2 - 0.08), (-w / 2 + 0.04, 0, 0.04, h / 2 - 0.08)):
        bc = fc + sd * a + upv * b + nv * 0.025
        obox(A, {"*": "frame", "-z": None}, tuple(bc), tuple(sd), tuple(upv), tuple(nv), hu, hv, 0.025)
    return max(w, h) * 0.55


def card(A, rng, x, y, z):
    w, d = rng.uniform(0.35, 0.6), rng.uniform(0.25, 0.45)
    ybox(A, {"*": "paper", "-y": None}, x, z, rng.uniform(0, 180), w, y, y + 0.06, d)
    return math.hypot(w, d) / 2


class Placer:
    def __init__(self, x0, x1, z0, z1):
        self.b, self.p = (x0, x1, z0, z1), []

    def spot(self, rng, r, rz=None, tries=80):
        rz = r if rz is None else rz
        x0, x1, z0, z1 = self.b
        if x1 - x0 < 2 * r or z1 - z0 < 2 * rz:
            return None
        for _ in range(tries):
            x, z = rng.uniform(x0 + r, x1 - r), rng.uniform(z0 + rz, z1 - rz)
            if all(abs(x - a) > r + q + 0.03 or abs(z - b) > rz + qz + 0.03 for a, b, q, qz in self.p):
                self.p.append((x, z, r, rz)); return x, z
        return None


def offerings(A, rng):
    # 촛불 단 위 (z −148.05..−146.45, 윗면 1.7)
    L = Placer(-176.8, -143.2, -148.0, -146.45)
    for _ in range(6):
        s = L.spot(rng, 0.62)
        if s:
            photo_frame(A, rng, s[0], 1.7, s[1] + 0.05, rng.uniform(-0.25, 0.25))
    for _ in range(4):
        s = L.spot(rng, 0.6)
        if s:
            teddy(A, rng, s[0], 1.7, s[1], math.pi / 2 + rng.uniform(-0.4, 0.4), s=0.8)
    for _ in range(14):
        s = L.spot(rng, 0.26)
        if s:
            jar_candle(A, rng, s[0], 1.7, s[1])
    for _ in range(30):
        s = L.spot(rng, 0.14)
        if s:
            candle(A, rng, s[0], 1.7, s[1])
    # 디딤 위 (z −146.3..−145.2, 윗면 1.0)
    S = Placer(-176.8, -143.2, -146.2, -145.25)
    for _ in range(18):
        s = S.spot(rng, 0.14)
        if s:
            candle(A, rng, s[0], 1.0, s[1])
    for _ in range(6):
        s = S.spot(rng, 0.26)
        if s:
            jar_candle(A, rng, s[0], 1.0, s[1])
    # 바닥 더미 1 (x −172..−164, z −145.2..−142.8, 높이 0.8), 더미 2 (x −158..−150, z −145.2..−143.4)
    for (x0, x1, z0, z1, nb, nt) in ((-172, -164, -145.1, -142.9, 9, 3), (-158, -150, -145.1, -143.5, 6, 2)):
        G = Placer(x0, x1, z0, z1)
        for _ in range(nb):
            L = rng.uniform(0.95, 1.25)
            yaw = rng.choice((0.0, math.pi)) + rng.uniform(-0.25, 0.25)
            hl = (L + L * 0.3 + 0.35) / 2 + 0.12
            s = G.spot(rng, hl * abs(math.cos(yaw)) + 0.5 * abs(math.sin(yaw)), hl * abs(math.sin(yaw)) + 0.48)
            if s:
                bouquet(A, rng, s[0], PV, s[1], yaw, L=L)
        for _ in range(nt):
            s = G.spot(rng, 0.5)
            if s:
                teddy(A, rng, s[0], PV, s[1], math.pi / 2 + rng.uniform(-0.6, 0.6), s=0.75)
        for _ in range(8):
            s = G.spot(rng, 0.26)
            if s:
                jar_candle(A, rng, s[0], PV, s[1])
        for _ in range(10):
            s = G.spot(rng, 0.33)
            if s:
                card(A, rng, s[0], PV, s[1])
        for _ in range(14):
            s = G.spot(rng, 0.14)
            if s:
                candle(A, rng, s[0], PV, s[1])


# ---------------- 벤치 ----------------
def bench(A, rng, x0, x1, z0, z1, back):
    """서/동 벤치 (길이 z). back = 'W'|'E' 등받이 쪽. 로컬 u=z, v=등받이에서 앞으로, w=위."""
    def X(v):
        return x0 + v if back == "W" else x1 - v
    def B(mat, u0, u1, v0, v1, w0, w1, skip_bottom=False):
        xa, xb = X(v0), X(v1)
        m = {"*": mat, "-y": None} if (skip_bottom or w0 <= 0) else mat
        box(A, m, min(xa, xb), max(xa, xb), PV + w0, PV + w1, z0 + u0, z0 + u1)
    L = z1 - z0
    for uc in (0.5, L - 0.5):
        u0, u1 = uc - 0.08, uc + 0.08
        B("iron", u0, u1, 0.1, 0.25, 0, 0.93)                # 뒤 다리
        B("iron", u0, u1, 1.7, 1.85, 0, 0.93)                # 앞 다리
        B("iron", u0, u1, 0.1, 1.9, 0.93, 1.08)              # 앉는 받침
        B("iron", u0, u1, 0.1, 0.25, 1.08, 3.0)              # 등받이 기둥
    miss = rng.randrange(6)
    for k, (v0, v1) in enumerate(((0.4, 0.72), (0.78, 1.1), (1.16, 1.48), (1.54, 1.86))):
        if k == miss:
            continue
        B("wood", 0, L, v0, v1, 1.08, 1.2)
    for k, (w0, w1) in enumerate(((1.6, 1.9), (2.1, 2.4), (2.6, 2.9))):
        if k + 4 == miss:
            continue
        B("wood", 0, L, 0.25, 0.35, w0, w1)


def bench_overturned(A, rng, x0, x1, z0, z1, base):
    """뒤집힌 등받이 없는 벤치 (길이 x). 판이 땅에, 다리가 위로."""
    zc = (z0 + z1) / 2
    for k, (v0, v1) in enumerate(((-0.9, -0.5), (-0.42, -0.02), (0.06, 0.46), (0.54, 0.94))):
        if k == 2:
            continue
        box(A, {"*": "wood", "-y": None}, x0, x1, base, base + 0.12, zc + v0, zc + v1)
    for xc in (x0 + 0.6, x1 - 0.6):
        box(A, "iron", xc - 0.08, xc + 0.08, base + 0.12, base + 0.27, zc - 0.95, zc + 0.95)
        for zz in (zc - 0.9, zc + 0.75):
            box(A, {"*": "iron", "-y": None}, xc - 0.08, xc + 0.08, base + 0.27, base + 0.8, zz, zz + 0.15)
    # 빠진 판 하나는 옆 바닥에
    ybox(A, {"*": "wood", "-y": None}, (x0 + x1) / 2 + 0.3, z0 - 0.35, 4.0, (x1 - x0) * 0.6, base, base + 0.12, 0.4)


# ---------------- 쪽지 게시판 ----------------
def notice_board(A, rng):
    gadd(WOOD, -151, -150.4, PV, 7.0, -114.4, -113.8)
    gadd(WOOD, -143.6, -143, PV, 7.0, -114.4, -113.8)
    gadd(WOOD, -150.4, -143.6, 2.2, 6.5, -114.4, -114)
    gadd(WOOD, -151.3, -142.7, 7.0, 7.15, -114.9, -113.4)          # 작은 지붕 판
    gadd(WOOD, -150.4, -143.6, 2.05, 2.2, -114.5, -113.9)           # 아래 턱
    gshell(A)
    kinds = [("paper", (0.5, 0.8), (0.6, 0.9)), ("paper", (0.35, 0.5), (0.4, 0.55)), ("photo", (0.5, 0.7), (0.6, 0.8))]
    # 북쪽을 보는 면: z = −114.4, 바깥 −z → scatter 는 x 축 반대로 보이므로 법선만 −z
    placed = scatter_plates(A, rng, 32, -150.25, -143.75, 2.35, 6.35, -114.4, -1, kinds, max_layer=2)
    pins = []
    for (x, y, r, lay, hh) in placed:
        covered = any(q[3] > lay and math.hypot(q[0] - x, q[1] - y) < q[2] + r for q in placed)
        if not covered and rng.random() < 0.6 and all(math.hypot(x - a, y + hh * 0.6 - b) > 0.2 for a, b in pins):
            zs = -114.4 - (0.06 + 0.06 * lay) - 0.006
            px, py = x, y + hh * 0.6
            cyl(A, "pin", (px, py, zs), "z", 0.03, -(0.24 - (0.06 + 0.06 * lay) - 0.006), seg=6, caps=(False, False))
            cyl(A, "pin", (px, py, -114.4 - 0.24), "z", 0.06, -0.04, seg=8)
            pins.append((px, py))
    rng.shuffle(pins)
    for k in range(min(4, len(pins) // 2)):
        (ax, ay), (bx, by) = pins[2 * k], pins[2 * k + 1]
        d = math.hypot(bx - ax, by - ay)
        if d < 0.5:
            continue
        zc = -114.4 - 0.31 - 0.04 * k
        u = ((bx - ax) / d, (by - ay) / d, 0.0)
        obox(A, "string", ((ax + bx) / 2, (ay + by) / 2, zc), u, (-u[1], u[0], 0.0), (0, 0, 1), d / 2, 0.012, 0.012)


# ---------------- 쉼터 정자 ----------------
def yb(z):                      # 들보 밑면 = 기둥 윗면 (북 z −144.5 에서 9.9 → 남 −125.5 에서 8.9)
    return 9.9 - (z + 144.5) / 19.0


def slope_bar(A, mat, x0, x1, za, zb, h, base, skip_bottom=False):
    """z 방향으로 경사진 막대: 밑면 = base(z), 높이 h, x 범위."""
    prof = [(za, base(za)), (zb, base(zb)), (zb, base(zb) + h), (za, base(za) + h)]
    m = {"*": mat}
    if skip_bottom:
        m[0] = None
    prism(A, m, prof, lambda a, b, t: (t, b, a), x0, x1, (1, 0, 0))


def pergola(A, rng):
    for (x0, x1) in ((-125, -124), (-106, -105)):
        for (z0, z1) in ((-145, -144), (-126, -125)):
            prof = [(z0, PV), (z1, PV), (z1, yb(z1)), (z0, yb(z0))]
            prism(A, {"*": "wood", 0: None, 2: None}, prof, lambda a, b, t: (t, b, a), x0, x1, (1, 0, 0))
        slope_bar(A, "wood", x0, x1, -146.0, -124.0, 0.5, yb)                     # 들보
    yt = lambda z: yb(z) + 0.5
    for zc in (-145.6, -141.2, -136.8, -132.4, -128.0, -124.4):
        slope_bar(A, "wood", -126.6, -103.4, zc - 0.2, zc + 0.2, 0.3, yt)         # 도리
    yr = lambda z: yt(z) + 0.3
    # 찢어진 방수포 (두께 0.07): 너덜한 가장자리 + 남동쪽 큰 찢김 + 북동 모서리 없음
    out = []
    def edge(p0, p1, n, amp):
        for i in range(n):
            t = i / n
            out.append((p0[0] + (p1[0] - p0[0]) * t + rng.uniform(-amp, amp) * (p1[1] != p0[1]),
                        p0[1] + (p1[1] - p0[1]) * t + rng.uniform(-amp, amp) * (p1[0] != p0[0])))
    edge((-126.9, -146.3), (-108.5, -146.3), 10, 0.15)
    out += [(-107.2, -145.0), (-105.8, -143.2)]
    edge((-103.3, -141.5), (-103.3, -123.7), 9, 0.15)
    edge((-103.3, -123.7), (-111.0, -123.7), 4, 0.15)
    out += [(-112.0, -126.5), (-113.4, -131.0), (-114.2, -127.2), (-115.0, -124.2)]       # 찢김 V
    edge((-115.6, -123.7), (-126.9, -123.7), 6, 0.15)
    edge((-126.9, -123.7), (-126.9, -146.3), 10, 0.15)
    prism(A, "tarp", out, lambda a, b, t: (a, yr(b) + t, b), 0.0, 0.07, (0, 1, 0))
    # 찢김에서 늘어진 조각
    hinge = Vector((-113.0, yr(-125.3) - 0.05, -125.3))
    dn = Vector((0.15, -0.95, 0.28)).normalized(); sd = Vector((1, 0, 0)).cross(dn).normalized()
    c = hinge + dn * 1.3
    obox(A, "tarp", tuple(c), (1, 0, 0), tuple(dn), tuple(sd), 0.8, 1.3, 0.035)
    # 탁자 (x −119..−111, z −138..−132, 윗면 3.4)
    for k in range(5):
        z0 = -138 + k * 1.2
        box(A, "wood", -119, -111, 3.12, 3.4, z0 + 0.04, z0 + 1.16)
    for (x0, x1) in ((-118.4, -118.0), (-112.0, -111.6)):
        for (z0, z1) in ((-137.5, -137.1), (-132.9, -132.5)):
            box(A, {"*": "wood", "-y": None}, x0, x1, PV, 2.82, z0, z1)
        box(A, "wood", x0, x1, 2.82, 3.12, -137.6, -132.4)
    box(A, "wood", -118.0, -112.0, 2.82, 3.02, -135.2, -134.8)
    # 긴 의자 2
    for (z0, z1) in ((-141, -139.4), (-130.6, -129)):
        box(A, "wood", -119, -111, 1.62, 1.9, z0, z1)
        for x0 in (-118.4, -112.0):
            box(A, {"*": "wood", "-y": None}, x0, x0 + 0.4, PV, 1.62, z0 + 0.3, z1 - 0.3)
    # 드럼통 (x −108..−105, z −129..−126) — 위 열림, 안에 재
    r = 1.38
    prof = [(r, PV, "rust")]
    for yy in (1.6, 2.9):
        prof += [(r, yy - 0.08, "rust"), (r + 0.05, yy - 0.04, "rust"), (r + 0.05, yy + 0.04, "rust"), (r, yy + 0.08, "rust")]
    prof += [(r, 4.42, "rust"), (r + 0.04, 4.46, "rust"), (r + 0.04, 4.5, "rust"), (r - 0.04, 4.5, "rust"),
             (r - 0.04, 2.3, "ash"), (0, 2.45, None)]
    lathe(A, [(a, b - 0.0, m) for a, b, m in prof], Matrix.Identity(3), (-106.5, 0.0, -127.5), seg=14,
          noise=lambda k, i: 0.0 if k < len(prof) - 2 else 0.04 * math.sin(i * 1.9))


# ---------------- 잔해 (떨어진 갓돌) ----------------
def rubble(A, rng):
    spots = {"x": [], "z": []}
    for (a, along) in BROKEN:
        spots[along].append(a)
    # 남 서 (x −183), 서 (z −123.8), 북 (x −159.7), 동 남 (z −120.2) — 담 바깥쪽 땅에
    pieces = [(-183.1, -108.6, 0.5, 90), (-192.5, -123.8, 0.5, 0), (-159.7, -152.5, 0.5, 90), (-127.5, -119.4, 0.5, 0)]
    for (x, z, base, yaw) in pieces:
        for k in (-1, 1):
            w = rng.uniform(0.9, 1.2); r = math.radians(yaw)
            ybox(A, {"*": "cap", "-y": None}, x + k * 0.95 * math.sin(r), z + k * 0.95 * math.cos(r),
                 yaw + rng.uniform(-10, 10), w, base, base + 0.25, 1.1)


# ---------------- 만들기 ----------------
def build_memorial(seed=16):
    BROKEN.clear()
    col = _col("Memorial")
    A = Acc("Memorial", ORIGIN); rng = random.Random(seed)
    paving(A, rng)
    low_walls(A, rng)
    gate_piers(A, rng)
    memorial_wall(A, rng)
    planter(A, rng)
    notice_board(A, rng)
    wall_plates(A, rng)
    offerings(A, rng)
    bench(A, rng, -188.5, -186.5, -142, -136, "W")
    bench(A, rng, -188.5, -186.5, -126, -120, "W")
    bench(A, rng, -133.5, -131.5, -146, -140, "E")
    bench(A, rng, -133.5, -131.5, -124, -118, "E")
    bench_overturned(A, rng, -150, -144, -121, -119, PV)
    bench_overturned(A, rng, -207, -201, -128, -126, 0.5)
    pergola(A, rng)
    rubble(A, rng)
    culled = cull_hidden(A) if CULL else 0
    # 한 재질이 너무 크면 둘로 나눔 (Roblox 메시 한도)
    for mat in list(A.m.keys()):
        vs, fs, us = A.m[mat]
        tris = sum(len(f) - 2 for f in fs)
        if tris > 15000:
            xs_ = sorted(sum(vs[i].x for i in f) / len(f) for f in fs)
            mid = xs_[len(xs_) // 2]
            a = [k for k, f in enumerate(fs) if sum(vs[i].x for i in f) / len(f) < mid]
            b = [k for k, f in enumerate(fs) if sum(vs[i].x for i in f) / len(f) >= mid]
            A.m[mat] = (vs, [fs[k] for k in a], [us[k] for k in a])
            A.m[mat + "2"] = (vs, [fs[k] for k in b], [us[k] for k in b])
            RGB[mat + "2"] = RGB[mat]; UVSC[mat + "2"] = UVSC.get(mat, (4.0, 4.0))
    rep = A.finish(col)
    tot = sum(t for _, t in rep)
    return "tris %d, max %d, culled %d | %s" % (tot, max(t for _, t in rep), culled, ", ".join("%s %d" % r for r in rep))


def export_memorial():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["Memorial"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Memorial.fbx"), use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(centers, open(os.path.join(OUT, "Memorial_centers.json"), "w"), indent=1)
    return "fbx %d objects" % len(obs)
