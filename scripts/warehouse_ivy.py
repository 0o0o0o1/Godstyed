# 물류 창고 덩굴·이끼 — 시청 결 (police_ivy.py 방식, 2026-12-21, 인수인계 ⑦-24 ⑤)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/warehouse_ivy.py [-- prev <폴더>]
# 결과: exports/Warehouse_IvyCH.fbx · Warehouse_IvyCH_centers.json (MeshPart CFrame = CFrame.new(-603, 24.5, -1819) * CFrame.new(가운데))
# 규칙: 잎 없는 줄기 금지 → prune. 문·하역문·번호·간판·경사로·계단·찢긴 구멍·고가 상판 길·건물 안은 NOGO.
#       북쪽(절벽 쪽 뒤)·서쪽에 몰고, 남쪽 정면은 모서리와 하역문 사이만. 골판은 광선 노멀을 벽 방향으로 펴서 골을 따라 끊기지 않게 함.
# 주변 고가 조각(scripts/data/warehouse_near.json, Studio 에서 잰 상자)은 장애물로만 넣음 (거기엔 안 자람).
import sys, json
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--" in sys.argv:
    sys.argv = sys.argv[:sys.argv.index("--")]
exec(open(r"D:\god\scripts\warehouse_build.py", encoding="utf-8").read(), globals())
print("BUILD", build()[:80], flush=True)
_preview = preview
OX_, OY_, OZ_ = ORG
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())
from mathutils.kdtree import KDTree
PFX, COL = "Warehouse_CH", "Warehouse"
LPS_SCALE = 0.75
GY = 0.0
G, F, X0, X1, Z0, Z1, ZR = Y.G, Y.F, Y.X0, Y.X1, Y.Z0, Y.Z1, Y.ZR
TPI = math.tan(Y.PIT)
col = bpy.data.collections[COL]


def W(x, y, z):
    return Vector((-(x - OX_), z - OZ_, y - OY_))


def Wi(v):
    return (-v.x + OX_, v.z + OY_, v.y + OZ_)


L = lambda v: Wi(v)
roof_y = lambda z: Y.RIDGE - abs(z - ZR) * TPI

# ---- 주변 고가 조각 = 장애물 ----
vs, fs = [], []
for nm, cl, s, c in json.load(open(r"D:\god\scripts\data\warehouse_near.json", encoding="utf-8")):
    b = len(vs)
    for i in (-.5, .5):
        for j in (-.5, .5):
            for k in (-.5, .5):
                p = (s[0] * i, s[1] * j, s[2] * k)
                vs.append(W(*(c[r] + sum(c[3 + 3 * r + q] * p[q] for q in range(3)) for r in range(3))))
    fs += [[b + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
me = bpy.data.meshes.new("Near"); me.from_pydata(vs, [], fs)
near = bpy.data.objects.new("Near", me); col.objects.link(near); me.materials.append(bpy.data.materials.new("near"))

# ---- NOGO (월드 상자 x0,x1,y0,y1,z0,z1) ----
NOGO_W = [(Y.MAN[0] - 2, Y.MAN[1] + 2, G - 1, F + 9.5, Z0 - 2, Z0 + 10.5),                   # 사람 문 + 계단
          (Y.RAMP_D[0] - 2, Y.RAMP_D[1] + 2, G - 1, F + 12.5, Z0 - 2, Z0 + 12),              # 지게차 경사로
          (-662, -642, 43.2, 50.4, Z0 - 1, Z0 + 5),                                          # 간판
          (-580.8, -566.8, G - 1, F + 10, Z0, Z0 + 30),                                      # 트레일러
          (Y.NEXIT[0] - 1.8, Y.NEXIT[1] + 1.8, G - 1, F + 9.8, Z1 - 10, Z1 + 2),             # 북문 + 계단
          (-569, -545, G - 1, F + 13.5, -1822.6, -1803.4),                                   # 동쪽 찢긴 구멍 비탈
          (-540, -523, G - 1, 33, -1846.5, -1831.5)]                                         # 상판 끝 비탈
NOGO_W += [(c - 6.2, c + 6.2, G - 1, F + 13.6, Z0 - 2, Z0 + 12) for c in Y.DOCKS]             # 하역문·번호


def inside(x, y, z):
    return X0 + .15 < x < X1 - .15 and Z1 + .15 < z < Z0 - .15 and F - .5 < y < roof_y(z) - .1


def nogo(v):
    x, y, z = Wi(v)
    if inside(x, y, z):
        return True
    if Y.SA_X < x < -533 and -1856.2 < z < -1823.8:                                           # 상판 윗면 위 7 (걸어 오르는 길)
        t = Y.M - (x - Y.SA_X) * math.tan(Y.SA_A)
        if t - .3 < y < t + 7:
            return True
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


class Smooth:
    """골판 골 때문에 흔들리는 세로 면 노멀을 가장 가까운 축으로 편다 (덩굴 안내용)."""
    def __init__(s, t):
        s.t = t

    def find_nearest(s, *a):
        return s.t.find_nearest(*a)

    def ray_cast(s, *a):
        h = s.t.ray_cast(*a)
        if h[0] is None or abs(h[1].z) > .35:
            return h
        n = h[1]; m = Vector((math.copysign(1, n.x), 0, 0)) if abs(n.x) > abs(n.y) else Vector((0, math.copysign(1, n.y), 0))
        d = Vector(a[1])
        if abs(n.x * d.x + n.y * d.y) > .15:                                                  # 쏜 방향 쪽 면으로
            m = Vector((-math.copysign(1, d.x), 0, 0)) if abs(d.x) > abs(d.y) else Vector((0, -math.copysign(1, d.y), 0))
        return (h[0], m, h[2], h[3])


_init = Grower.__init__
_cache = {}


def _ginit(s, asset, c, seed):
    global _tree
    if "t" not in _cache:
        _cache["t"] = _tree(c)
    keep = _tree; _tree = lambda c_: _cache["t"]
    _init(s, asset, c, seed); _tree = keep
    s.tree = Smooth(s.tree)


Grower.__init__ = _ginit

# 면: (축, 면 좌표, 바깥 방향, 따라가는 범위, 면에서 더 들어가도 되는 깊이, 쏘는 거리)
FACE = {"N": ("z", Z1, -1, (X0, X1), .7, 1.3), "S": ("z", Z0, 1, (X0, X1), .7, 1.3), "W": ("x", X0, -1, (Z1, Z0), .7, 1.3), "E": ("x", X1, 1, (-1805, Z0), .7, 1.3),
        "EVN": ("z", Z1 - 2.0, -1, (X0 - 1, -585), .9, 1.6), "EVS": ("z", Z0 + 2.0, 1, (X0 - 1, X1 + 1), .9, 1.6),
        "LN": ("z", Z1, -1, (X1, -522.2), .7, 1.5), "LE": ("x", -522.0, 1, (-1861.5, -1794.5), .7, 1.5), "LS": ("z", -1793.2, 1, (-554.8, -535.2), .7, 1.5),
        "LSI": ("z", -1794.2, -1, (-554.8, -535.2), .7, 1.0), "SLS": ("z", -1823.0, 1, (-570, -535), 1.2, 1.2), "SLN": ("z", -1857.0, -1, (-562, -535), 1.2, 1.2)}


def hit_face(g, face, a, y):
    ax, t, s, _, tol, out = FACE[face]
    p = (t + s * out, y, a) if ax == "x" else (a, y, t + s * out)
    d = Vector((s, 0, 0)) if ax == "x" else Vector((0, -s, 0))                                # Blender x 는 뒤집힘
    h = g.tree.ray_cast(W(*p), d, out + tol)
    return None if h[0] is None or abs(h[1].z) > 0.35 else (h[0], h[1].normalized())


MISS = {}


def climb(P_, face, a, width, height, n, y0=G, lps=2.3):
    a0, a1 = FACE[face][3]
    for _ in range(n):
        g = P_.g; u = min(a1 - .1, max(a0 + .1, a + g.rng.gauss(0, width / 3)))
        h = hit_face(g, face, u, y0 + g.rng.uniform(.3, .9))
        if h:
            strand(P_, h[0], h[1], height * g.rng.uniform(.45, 1.0), lps=lps, sway=.75)
        else:
            MISS[face] = MISS.get(face, 0) + 1


def drape(P_, face, a, width, ytop, length, n, lps=2.2):
    a0, a1 = FACE[face][3]
    for _ in range(n):
        g = P_.g; u = min(a1 - .1, max(a0 + .1, a + g.rng.gauss(0, width / 3)))
        yt = ytop(u) if callable(ytop) else ytop
        h = hit_face(g, face, u, yt - g.rng.uniform(.0, .3))
        if h:
            strand(P_, h[0], h[1], length * g.rng.uniform(.4, 1.0), down=True, lps=lps, sway=.5)
        else:
            MISS[face] = MISS.get(face, 0) + 1


def tuft(P_, x, z, r, y):
    """땅 덤불."""
    for _ in range(int(r * r * 5)):
        g = P_.g; u, v = g.rng.uniform(-1, 1), g.rng.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        f = 1 - math.sqrt(u * u + v * v)
        leaf_ch(g, W(x + u * r, y + .25 + f * g.rng.uniform(.5, 1.4), z + v * r), (Vector((0, 0, 1)) + Vector((-u, v, 0)) * .5).normalized(), g.rng.uniform(*CH_LEAF["size"]), up_bias=.3)


def mat(P_, x, z, rx, rz, n, y=75.0):
    """지붕·차양 위로 넘어온 덩굴 무더기: 가운데가 두껍고 가장자리는 손가락처럼 갈라짐."""
    ph = [P_.g.rng.uniform(0, 6.28) for _ in range(3)]
    for _ in range(n):
        g = P_.g; a = g.rng.uniform(0, 6.28); q = g.rng.random() ** .6
        e = .62 + .22 * math.sin(3 * a + ph[0]) + .16 * math.sin(5 * a + ph[1]) + .1 * math.sin(9 * a + ph[2])
        px, pz = x + math.cos(a) * rx * q * e, z + math.sin(a) * rz * q * e
        h = g.tree.ray_cast(W(px, y, pz), Vector((0, 0, -1)), 200)
        if h[0] is None or h[1].z < .5 or Wi(h[0])[1] < 40:
            continue
        leaf_ch(g, h[0] + h[1] * g.rng.uniform(.35, .5 + .8 * (1 - q)), h[1], g.rng.uniform(*CH_LEAF["size"]), up_bias=.5)


def trim(o, bad):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    B_ = [f for f in bm.faces if bad(f)]
    bmesh.ops.delete(bm, geom=B_, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free()
    return len(B_)


def tree_of(objs):
    vs, ps = [], []
    for ob in objs:
        b = len(vs); vs += [v.co.copy() for v in ob.data.vertices]; ps += [[b + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


Q = Pool(col, 2412)
# 북쪽 (절벽 쪽 뒤) — 가장 무성: 큰 무더기 3 + 작은 것 2, 처마 위로 넘어감 (북문 x −636..−630 은 비움)
climb(Q, "N", -677, 11, 30, 22); climb(Q, "N", -655, 9, 22, 12); climb(Q, "N", -612, 15, 30, 26); climb(Q, "N", -586, 7, 14, 8); climb(Q, "N", -568, 6, 24, 10)
drape(Q, "EVN", -672, 14, 51.9, 9, 14); drape(Q, "EVN", -610, 13, 51.9, 7, 12); drape(Q, "EVN", -641, 5, 51.9, 5, 4)
mat(Q, -673, Z1 + 3, 13, 14, 520); mat(Q, -611, Z1 + 1, 15, 11, 480); mat(Q, -642, Z1 - .5, 5, 4, 70)
# 서쪽 (언덕길 쪽)
climb(Q, "W", -1857, 7, 34, 14); climb(Q, "W", -1838, 8, 20, 11); climb(Q, "W", -1811, 9, 30, 14); climb(Q, "W", -1781, 6, 26, 10); climb(Q, "W", -1794, 5, 9, 5)
# 기둥처럼 따로 서지 않게: 무더기 사이 낮은 치마 + 옆으로 빠진 외줄
climb(Q, "W", -1848, 12, 8, 8); climb(Q, "W", -1803, 8, 6, 5); climb(Q, "W", -1850, 5, 26, 2, lps=1.7); climb(Q, "W", -1820, 5, 34, 3, lps=1.7)
climb(Q, "N", -666, 12, 10, 8); climb(Q, "N", -599, 12, 7, 7); climb(Q, "N", -577, 9, 6, 4); climb(Q, "N", -625, 2, 28, 2, lps=1.7); climb(Q, "N", -604, 4, 33, 3, lps=1.7); climb(Q, "N", -648, 4, 30, 2, lps=1.7)
# 남쪽 (정면) — 서쪽·동쪽 모서리 + 하역문 사이 밑동, 차양 위 무더기
climb(Q, "S", -680.2, 3, 27, 9); climb(Q, "S", -664, 4, 13, 6); climb(Q, "S", -623, 4, 9, 6); climb(Q, "S", -583.7, 3.5, 7, 4); climb(Q, "S", -565, 2, 26, 6)
drape(Q, "EVS", -677, 7, 51.9, 6, 7); drape(Q, "EVS", -612, 12, 51.9, 6, 10); drape(Q, "EVS", -570, 7, 51.9, 8, 7)
mat(Q, -676, Z0 - 1, 7, 8, 150); mat(Q, -612, Z0 - .5, 12, 6, 220); mat(Q, -571, Z0 - 1, 7, 7, 150)
mat(Q, -608, Z0 + 4, 10, 5, 190, y=46.5); mat(Q, -573, Z0 + 3, 6, 5, 90, y=46.5)
# 동쪽 남은 벽 (찢긴 구멍 남쪽)
climb(Q, "E", -1780, 8, 27, 13, y0=24.8); climb(Q, "E", -1797, 5, 12, 5, y0=24.8)
# 달개: 남은 북벽·동벽·남벽, 상판 옆구리에서 늘어짐
climb(Q, "LN", -558, 6, 12, 8); climb(Q, "LN", -545, 8, 9, 9); climb(Q, "LN", -529, 6, 6, 7); climb(Q, "LE", -1856, 6, 6, 8); climb(Q, "LE", -1799, 6, 6, 8)
climb(Q, "LS", -546, 12, 6, 11); drape(Q, "LSI", -546, 10, 29.2, 4, 5)
sly = lambda x: Y.M - (x - Y.SA_X) * math.tan(Y.SA_A) - .7
drape(Q, "SLS", -548, 10, sly, 6, 8); drape(Q, "SLN", -547, 14, sly, 6, 10)
# 땅 덤불
for (x, z, r) in ((-677, Z1 - 2, 2.1), (-655, Z1 - 1.8, 1.6), (-613, Z1 - 2.2, 2.3), (-604, Z1 - 1.6, 1.4), (-568, Z1 - 1.8, 1.6), (-546, Z1 - 1.7, 1.5),
                  (X0 - 2, -1857, 2.0), (X0 - 1.8, -1837, 1.6), (X0 - 2.1, -1811, 2.1), (X0 - 1.6, -1782, 1.6), (-681, Z0 + 1.8, 1.4), (-664, Z0 + 1.7, 1.3), (-623, Z0 + 1.5, 1.3),
                  (-520.2, -1799, 1.5), (-520.2, -1856, 1.4), (-547, -1791.4, 1.5)):
    tuft(Q, x, z, r, G)
for (x, z, r) in ((X1 + 2, -1779, 1.6), (-526, -1858, 1.6), (-526, -1797, 1.3)):
    tuft(Q, x, z, r, 24.8)
print("MISS", MISS, "TRY", TRY, flush=True)
for g in Q.gs:
    print(g.finish())
rest = [o for o in col.objects if o.type == "MESH" and not o.name.startswith(PFX)]
iv = [o for o in col.objects if o.name.startswith(PFX)]
tr = tree_of(rest)


def buried(f):
    c = f.calc_center_median() + Vector((0, 0, .01))
    h = tr.ray_cast(c, Vector((0, 0, 1)), 200)
    return h[0] is not None and h[1].z > 0.5 and (h[0] - c).length < 6


for o in iv:
    cut = [trim(o, lambda f: nogo(f.calc_center_median()) or any(inside(*Wi(v.co)) for v in f.verts))]
    bad = {a for a, b in tree_of([o]).overlap(tr)}
    cut.append(trim(o, lambda f: f.index in bad)); cut.append(trim(o, buried)); cut.append(trim(o, lambda f: any(Wi(v.co)[1] < G - .05 for v in f.verts)))
    print("CUT", o.name, "길·안", cut[0], "관통", cut[1], "묻힘", cut[2], "땅속", cut[3])
LO = [o for o in iv if o.name.endswith("Leaves")]; SO = [o for o in iv if o.name.endswith("Stems")]
for o in LO:                                       # 잎 앞면이 벽 바깥을 보게
    bm = bmesh.new(); bm.from_mesh(o.data); nf = 0
    for f in bm.faces:
        c = f.calc_center_median(); h = tr.find_nearest(c)
        d = (c - h[0]).normalized() if h[0] is not None and (c - h[0]).length > 1e-3 else Vector((0, 0, 1))
        if f.normal.dot(d) < 0:
            f.normal_flip(); nf += 1
    bm.to_mesh(o.data); bm.free()


def kd_of(objs):
    P = [p.center.copy() for o in objs for p in o.data.polygons]; kd = KDTree(len(P)); [kd.insert(c, i) for i, c in enumerate(P)]; kd.balance(); return kd


def far(objs, lim):
    """표면·줄기·땅 어느 것과도 lim 보다 먼 잎 = 떠 있음."""
    st = tree_of([o for o in SO if len(o.data.polygons)])
    def f_(f):
        c = f.calc_center_median()
        return c.z > lim + .4 and tr.find_nearest(c)[3] > lim and (st.find_nearest(c)[3] or 99) > lim
    return [trim(o, f_) for o in objs]


def lone(objs, r=1.5, k=10):
    AL = [(o.name, p.index, p.center.copy()) for o in objs for p in o.data.polygons]
    kd = KDTree(len(AL)); [kd.insert(c, i) for i, (_, _, c) in enumerate(AL)]; kd.balance()
    seen, lo = set(), {o.name: set() for o in objs}
    for i in range(len(AL)):
        if i in seen:
            continue
        grp, todo = [], [i]; seen.add(i)
        while todo:
            j = todo.pop(); grp.append(j)
            for _, q, _ in kd.find_range(AL[j][2], r):
                if q not in seen:
                    seen.add(q); todo.append(q)
        if len(grp) < k:
            for j in grp:
                lo[AL[j][0]].add(AL[j][1])
    return [trim(o, lambda f: f.index in lo[o.name]) for o in objs]


def bare(o):
    """줄기 토막 양 끝·가운데 모두 1.4 안에 잎이 6장 이상이어야 남김 (잎 사이로 검은 선이 드러나지 않게)."""
    kd = kd_of(LO); return trim(o, lambda f: any(len(kd.find_range(c, 1.4)) < 6 for c in [f.calc_center_median()] + [v.co for v in f.verts]))


for k in range(3):                                 # 서로 물려 있어 세 번 돌림
    print("PRUNE", k, "줄기", [bare(o) for o in SO], "뜬 잎", far(LO, 1.9), "외톨이", lone(LO), flush=True)

# ---- 이끼: 골판·상판·잔해 결을 따라 휘는 조각 (원판 대신 격자, 아틀라스 2×2 칸) ----
rr = random.Random(77); mb = bmesh.new(); muv = mb.loops.layers.uv.new("UVMap"); SPOT = []
solid = tree_of([o for o in rest if o.name != "Near" and not o.name.endswith(("_sky", "_glass")) and not o.name.startswith("WarehouseSteel")])   # 비치는 채광판 위 이끼는 떠 보여서 뺌, 그 밑 도리에도 안 얹음


def moss(x, y, z, r, off=.1, d=(0, -1, 0), minn=.6, ok=lambda p: True, st=.42):
    D = Vector((-d[0], d[2], d[1])).normalized(); a0 = W(x, y, z)
    h = solid.ray_cast(a0, D, 40)
    if h[0] is None or -h[1].dot(D) < minn or not ok(Wi(h[0])) or any((h[0] - c).length < (r + q) * .5 for c, q in SPOT):
        return 0
    off += .016 * (len(SPOT) % 7)                  # 겹친 조각끼리 높이를 달리해 깜빡임 막음
    t, b, _ = _frame(-D); n = max(3, int(math.ceil(r / st))); cu, cv = rr.choice((.25, .75)), rr.choice((.25, .75)); th = rr.uniform(0, 6.28); cs, sn = math.cos(th), math.sin(th); asp = rr.uniform(.65, 1.0); V = {}
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, v = i / n, j / n
            if u * u + v * v > 1.12:
                continue
            q = h[0] + t * (u * r) + b * (v * r * asp) - D * 1.2
            k = solid.ray_cast(q, D, 2.6)
            if k[0] is None or -k[1].dot(D) < .35:
                continue
            p = k[0] - D * off
            if nogo_moss(p):
                continue
            V[i, j] = (mb.verts.new(p), (cu + (u * cs - v * sn) * .2, cv + (u * sn + v * cs) * .2), (k[0] - h[0]).dot(D))
    m = 0
    for i in range(-n, n):
        for j in range(-n, n):
            q = [V.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if None in q or max(w[2] for w in q) - min(w[2] for w in q) > .75:
                continue
            f = mb.faces.new([w[0] for w in q]); f.normal_update()
            uvs = [w[1] for w in q]
            for lp, w in zip(f.loops, uvs):
                lp[muv].uv = w
            if f.normal.dot(D) > 0:
                f.normal_flip()
            m += 1
    if m:
        SPOT.append((h[0].copy(), r))
    return 1 if m else 0


STAIR = [(Y.MAN[0] - 1.2, Y.MAN[1] + 1.2, Z0 - .1, Z0 + 9), (Y.NEXIT[0] - 1.2, Y.NEXIT[1] + 1.2, Z1 - 9, Z1 + .1)]


def nogo_moss(p):
    x, y, z = Wi(p)
    return any(a < x < b and c < z < d for a, b, c, d in STAIR)


def patch_moss(n, x0, x1, z0, z1, y, r, key, tight=2.0, **k):
    """무리 중심 몇 개에 몰아서 (고르게 뿌리지 않음)."""
    cen = [(rr.uniform(x0, x1), rr.uniform(z0, z1)) for _ in range(max(2, n // 6))]; m = 0
    for _ in range(n * 12):
        if m >= n:
            break
        c = rr.choice(cen); x, z = c[0] + rr.gauss(0, 4 * tight), c[1] + rr.gauss(0, 2.2 * tight)
        if x0 < x < x1 and z0 < z < z1:
            yy = y(x, z) if callable(y) else y
            m += moss(x, yy, z, r[0] * (r[1] / r[0]) ** (rr.random() ** 1.5), **k)
    CNT[key] = m


CNT = {}
RF = lambda x, z: roof_y(z) + 3
patch_moss(34, X0, X1 - 22, Z1 - 1.2, ZR - 8, RF, (1.0, 3.4), "북쪽 지붕", off=.09, st=.3, ok=lambda p: p[1] > 50)
patch_moss(12, X0, X1, ZR + 22, Z0 + 1, RF, (.9, 2.4), "남쪽 지붕", off=.09, st=.3, ok=lambda p: p[1] > 50)
patch_moss(10, -642, -566, Z0 + 1, Z0 + 8.6, 45.5, (.8, 2.2), "차양", off=.07, st=.28, ok=lambda p: 41 < p[1] < 43.5)
patch_moss(20, X1 + 1, -523, -1861, -1794, lambda x, z: 27.5, (.8, 2.6), "달개 바닥", ok=lambda p: p[1] < 25.2)
patch_moss(16, Y.SA_X + 8, -535, -1856, -1824, lambda x, z: 44, (1.0, 3.2), "고가 상판", minn=.8)
patch_moss(8, -552, -525, -1819, -1793, lambda x, z: 36, (.9, 2.6), "고가 조각", minn=.8)
patch_moss(12, -600, X1 - 1.5, -1860.5, -1806, F + 1.2, (.7, 2.2), "안 바닥 (찢긴 쪽)", ok=lambda p: abs(p[1] - F) < .06)
for face, a0, a1, d, pos in (("북", X0 + 2, X1 - 2, (0, 0, 1), lambda a, y: (a, y, Z1 - 2)), ("서", Z1 + 2, Z0 - 2, (1, 0, 0), lambda a, y: (X0 - 2, y, a)), ("남", -666, -568, (0, 0, -1), lambda a, y: (a, y, Z0 + 2))):
    m = 0; cen = [rr.uniform(a0, a1) for _ in range(5)]; want = {"북": 16, "서": 12, "남": 7}[face]
    for _ in range(300):
        if m >= want:
            break
        a = rr.choice(cen) + rr.gauss(0, 5); r = rr.uniform(.7, 1.9); y = G + r * rr.uniform(.45, .95)
        if a0 < a < a1 and not nogo(W(*pos(a, y))):
            m += moss(*pos(a, y), r, d=d, minn=.9, off=.1, ok=lambda p: p[1] < Y.BASE)
    CNT[face + "벽 밑"] = m
mn_ = PFX + "_G_Moss"; mm = bpy.data.meshes.new(mn_)
bmesh.ops.delete(mb, geom=[v for v in mb.verts if not v.link_faces], context='VERTS')
low = [v for v in mb.verts if Wi(v.co)[1] < G + .02]; bmesh.ops.delete(mb, geom=low, context='VERTS')
mb.to_mesh(mm); mb.free(); mo = bpy.data.objects.new(mn_, mm); col.objects.link(mo)
m_ = bpy.data.materials.get("M_Moss") or bpy.data.materials.new("M_Moss"); m_.diffuse_color = (.25, .35, .15, 1); mm.materials.append(m_)
print("MOSS", CNT, len(mm.polygons))

# ---- 마지막 검사 ----
print("STATS", ivy_stats())
kd = kd_of(LO); st = [(kd.find(p.center)[2], Wi(p.center)) for o in SO for p in o.data.polygons]
print("검사: 관통", len(tree_of(LO + SO).overlap(tr)), "| 안쪽 잎", sum(inside(*Wi(p.center)) for o in LO + SO for p in o.data.polygons), "| 막는 자리", sum(nogo(p.center) for o in LO + SO for p in o.data.polygons),
      "| 빈 줄기 최대 거리 %.2f" % max(st)[0], "| 잎 없는 덩굴 메시", [o.name for o in iv if not len(o.data.polygons)])
for o in iv + [mo]:
    o.data.calc_loop_triangles(); print("TRIS", o.name, len(o.data.loop_triangles))
col.objects.unlink(near)
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Warehouse_IvyCH.fbx", r"D:\god\exports\Warehouse_IvyCH_centers.json")[:900])
if "prev" in ARGS:
    VIEWS.clear()
    VIEWS.update({"i1_nw": ((-725, 60, -1905), (-650, 36, -1850)), "i2_north": ((-600, 60, -1915), (-615, 36, -1862)), "i3_west": ((-735, 45, -1790), (-682, 36, -1822)), "i4_south": ((-625, 45, -1700), (-620, 40, -1776)),
                  "i5_se": ((-520, 60, -1735), (-575, 38, -1785)), "i6_east": ((-480, 55, -1835), (-550, 30, -1830)), "i7_top": ((-640, 135, -1870), (-620, 50, -1822)), "i9_alley": ((-588, 31, -1869.5), (-618, 40, -1863)), "i10_swlow": ((-700, 30, -1764), (-680, 38, -1785)), "i11_se": ((-556, 30, -1768), (-566, 38, -1786)), "i12_lean": ((-512, 30, -1868), (-545, 28, -1861)), "i8_in": ((-640, 36, -1800), (-566, 36, -1830))})
    bpy.data.materials["M_IvyStems"].diffuse_color = (1, 0, 0, 1)            # 줄기는 빨강 = 드러난 줄기를 찾기 쉽게
    bpy.context.scene.view_settings.exposure = 1.1; _preview(ARGS[ARGS.index("prev") + 1])
