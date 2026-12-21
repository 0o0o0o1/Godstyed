# 빌라 2동 + 담 이끼·덩굴 — 맵 공통 결 (warehouse_ivy.py 방식, 2026-12-21, 인수인계 ⑦-25 ④)
# 실행: timeout 900 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/villa_ivy.py [-- prev D:/god/exports/_villa_ivy_prev]
# 결과: exports/Villa_IvyCH.fbx · Villa_IvyCH_centers.json (MeshPart CFrame = CFrame.new(-182, 104.5, -2003) * CFrame.new(가운데))
# 규칙: 잎 없는 줄기 금지 → bare·far·lone 3번. NOGO = 창·문(openings 의 win/open/door, 벽에서 2.5) · 현관 차양 · 베란다 바닥 위·마당 계단 ·
#       대문 · 북쪽 담 틈 · 전망대 샛길 · 놀이터 · 정자 · 잔해 비탈 윗면 위 7 · 옥상 가운데 · 건물 안 (무너진 구멍 rag 은 허용).
#       남쪽(절벽 쪽)·서쪽 동 서벽·동쪽 동 동벽·담 안쪽에 몰고, 북쪽 정면(대문 쪽)·놀이터 쪽은 모서리·창 사이만. 동쪽 담 바깥(절벽 계단 길)은 비움.
# ⚠ villa_build 의 W(=76)·D·G·ORG 를 덮지 않게 변환 함수는 Wv/Wvi. 빌라 표는 도우미 exec 전에 만든다.
import sys, json
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--" in sys.argv:
    sys.argv = sys.argv[:sys.argv.index("--")]
exec(open(r"D:\god\scripts\villa_build.py", encoding="utf-8").read(), globals())
print("STEP 빌라", "BUILD", build()[:90], flush=True)
_preview = preview
OX_, OY_, OZ_ = ORG
HALL, VD, CV, PH_ = Y.HALL, Y.VD, Y.CV, Y.PH
XW, XE, ZN, ZS = Y.YARD
BL = ((Y.WEST, False), (Y.EAST, True))

# ---- NOGO (월드 상자 x0,x1,y0,y1,z0,z1) — 도우미 exec 전에 ----
NOGO_W = []
for (w, k, p, q, lo, hi) in openings():
    if k != "rag":
        NOGO_W.append(wbox(w, p - .5, q + .5, lo - .4, hi + .4, w[6] - 2.5, w[7] + 2.5))
NWIN = len(NOGO_W)
for (bx, bz), east in BL:
    NOGO_W.append((bx + 36.5, bx + 47.5, G - 1, HALL + DH + 2, bz - 6, bz + 13))                          # 현관·차양
    for mir in (False, True):
        if east and not mir:
            continue
        u0, u1 = (8.5, 16.5) if not mir else (W - 16.5, W - 8.5)
        NOGO_W.append((bx + u0, bx + u1, G - 1, G + 9, bz + D + VD - .8, bz + D + VD + 5.2))               # 베란다 → 마당 계단
        a0, a1 = (4.6, 33.4) if not mir else (W - 33.4, W - 4.6)
        for k in range(3):
            if not east and not mir and k == 2:
                continue
            NOGO_W.append((bx + a0, bx + a1, FL[k] - .1, FL[k] + 7, bz + D, bz + D + VD - .7))             # 베란다 바닥 위
NOGO_W += [(Y.GATE[0] - 2.5, Y.GATE[1] + 2.5, G - 1, G + 12, ZN - 4, ZN + 5),                            # 대문
           (Y.BREACH[0] - 1, Y.BREACH[1] + 1, G - 1, G + 9, ZN - 4, ZN + 5),                             # 북쪽 담 틈
           (XE - 4, XE + 4, G - 1, G + 9, -2005, -1987),                                                 # 전망대 샛길
           (XE, XE + 20, G - 1, G + 30, ZN - 5, ZS + 5),                                                 # 동쪽 담 바깥 = 절벽 계단 길
           (Y.PIT[0] - 1.5, Y.PIT[1] + 1.5, G - 1, G + 16, Y.PIT[2] - 1.5, Y.PIT[3] + 1.5),             # 놀이터
           (-202, -182, G - 1, G + 15, -1979, -1957)]                                                    # 정자
INB = [(bx, bz) for (bx, bz), _ in BL]
POD = [(bx + C0 + .15, bx + C1 - .15, R - .1, R + 10, bz + .15, bz + CV - .15) for bx, bz in INB] + \
      [(Y.WEST[0] + 5.15, Y.WEST[0] + 72.85, R - .1, R + 9, Y.WEST[1] + 5.15, Y.WEST[1] + 24.85)]          # 옥탑 · 옥탑방 속
_W0, _D0, _G0, _ORG0 = W, D, G, ORG

exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())
assert (W, D, G, ORG) == (_W0, _D0, _G0, _ORG0) == (76.0, 56.0, 104.5, (-182.0, 104.5, -2003.0)), (W, D, G, ORG)
from mathutils.kdtree import KDTree
PFX, COL = "Villa_CH", "Villa"
LPS_SCALE = 0.75
GY = 0.0
col = bpy.data.collections[COL]


def Wv(x, y, z):
    return Vector((-(x - OX_), z - OZ_, y - OY_))


def Wvi(v):
    return (-v.x + OX_, v.z + OY_, v.y + OZ_)


def inside(x, y, z):
    if FL[0] - .5 < y < R - .1 and any(bx + .15 < x < bx + W - .15 and bz + .15 < z < bz + D - .15 for bx, bz in INB):
        return True
    return any(a < x < b and c < y < d and e < z < f for a, b, c, d, e, f in POD)


def nogo(v):
    x, y, z = Wvi(v)
    if inside(x, y, z):
        return True
    if R - .5 < y < R + 8 and any(bx + 7 < x < bx + W - 7 and bz + 7 < z < bz + D - 7 for bx, bz in INB):  # 옥상 가운데
        return True
    if _RX0 < x < _RX1 and _RZ0 < z < _RZ1 and y < ramp_h(x, z)[0] + 7:                                  # 잔해 비탈 윗면
        return True
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


class Smooth:
    """창 둘레 등으로 흔들리는 세로 면 노멀을 가장 가까운 축으로 편다 (덩굴 안내용)."""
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
        if abs(n.x * d.x + n.y * d.y) > .15:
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
(WX, WZ), (EX, EZ) = Y.WEST, Y.EAST
# 면: (축, 면 좌표, 바깥 방향, 따라가는 범위, 면에서 더 들어가도 되는 깊이, 쏘는 거리)
FACE = {"WN": ("z", WZ, -1, (WX, WX + W), .7, 1.3), "WS": ("z", WZ + D, 1, (WX, WX + W), .7, 1.3), "WW": ("x", WX, -1, (WZ, WZ + D), .7, 1.3), "WE": ("x", WX + W, 1, (WZ, WZ + D), .7, 1.3),
        "EN": ("z", EZ, -1, (EX, EX + W), .7, 1.3), "ES": ("z", EZ + D, 1, (EX + 24, EX + W), .7, 1.3), "EW": ("x", EX, -1, (EZ, EZ + 32), .7, 1.3), "EE": ("x", EX + W, 1, (EZ, EZ + D), .7, 1.3),
        "WVS": ("z", WZ + D + VD, 1, (WX + 4, WX + W - 4), .7, 1.0), "EVS": ("z", EZ + D + VD, 1, (EX + W - 34, EX + W - 4), .7, 1.0),
        "FNo": ("z", ZN, -1, (XW, XE), .7, 1.3), "FNi": ("z", ZN + 1, 1, (XW + 1, XE - 1), .7, 1.3),
        "FWo": ("x", XW, -1, (ZN, -1962), .7, 1.3), "FWi": ("x", XW + 1, 1, (ZN + 1, -1962), .7, 1.3), "FEi": ("x", XE - 1, -1, (ZN + 1, -1962), .7, 1.3)}


def hit_face(g, face, a, y):
    ax, t, s, _, tol, out = FACE[face]
    p = (t + s * out, y, a) if ax == "x" else (a, y, t + s * out)
    d = Vector((s, 0, 0)) if ax == "x" else Vector((0, -s, 0))                                # Blender x 는 뒤집힘
    h = g.tree.ray_cast(Wv(*p), d, out + tol)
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


def tuft(P_, x, z, r, y=G):
    """땅 덤불."""
    for _ in range(int(r * r * 5)):
        g = P_.g; u, v = g.rng.uniform(-1, 1), g.rng.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        f = 1 - math.sqrt(u * u + v * v)
        leaf_ch(g, Wv(x + u * r, y + .25 + f * g.rng.uniform(.5, 1.4), z + v * r), (Vector((0, 0, 1)) + Vector((-u, v, 0)) * .5).normalized(), g.rng.uniform(*CH_LEAF["size"]), up_bias=.3)


def mat(P_, x, z, rx, rz, n, y, ymin):
    """옥상·담 위로 넘어온 덩굴 무더기: 가운데가 두껍고 가장자리는 손가락처럼 갈라짐."""
    ph = [P_.g.rng.uniform(0, 6.28) for _ in range(3)]
    for _ in range(n):
        g = P_.g; a = g.rng.uniform(0, 6.28); q = g.rng.random() ** .6
        e = .62 + .22 * math.sin(3 * a + ph[0]) + .16 * math.sin(5 * a + ph[1]) + .1 * math.sin(9 * a + ph[2])
        px, pz = x + math.cos(a) * rx * q * e, z + math.sin(a) * rz * q * e
        h = g.tree.ray_cast(Wv(px, y, pz), Vector((0, 0, -1)), 200)
        if h[0] is None or h[1].z < .5 or Wvi(h[0])[1] < ymin:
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


RT = R + PH_                                       # 옥상 난간벽 꼭대기 151.9
FT = G + 6                                         # 담 꼭대기 110.5
Q = Pool(col, 2512)
print("STEP 덩굴", flush=True)
# ---- 서쪽 동 ----
# 서벽 (담과 6 사이 그늘진 골목) — 가장 무성, 남서 모서리는 옥상까지 넘어감
climb(Q, "WW", -2028, 8, 40, 18); climb(Q, "WW", -2004, 6, 24, 10); climb(Q, "WW", -1987, 9, 46, 22); climb(Q, "WW", -2016, 10, 8, 8); climb(Q, "WW", -1996, 4, 34, 3, lps=1.7)
drape(Q, "WW", -1988, 8, RT, 10, 10); mat(Q, WX + 4, WZ + D - 5, 6, 7, 260, R + 6, R - .5)
# 남쪽 (절벽 쪽): 남서 모서리·집 사이 기둥·남동 모서리, 베란다 앞 난간에서 늘어짐
climb(Q, "WS", WX + 2, 2.5, 44, 12); climb(Q, "WS", WX + 38, 3, 30, 10); climb(Q, "WS", WX + W - 2, 2.5, 20, 7); climb(Q, "WS", WX + 20, 9, 5, 5)
drape(Q, "WVS", WX + 20, 10, FL[1] + PH_, 9, 12); drape(Q, "WVS", WX + 60, 8, FL[2] + PH_, 11, 10); drape(Q, "WVS", WX + 50, 6, FL[3] - 3, 7, 5)
drape(Q, "WS", WX + 10, 9, RT, 9, 9); mat(Q, WX + 10, WZ + D - 3, 9, 4, 160, R + 6, R - .5)
# 북쪽 (대문 쪽 정면) — 모서리만
climb(Q, "WN", WX + 1.5, 2, 22, 6); climb(Q, "WN", WX + W - 1.5, 2, 12, 4); climb(Q, "WN", WX + 24, 3, 6, 3)
# 동벽 (놀이터 쪽) — 한 무더기
climb(Q, "WE", WZ + 30, 4, 22, 8); climb(Q, "WE", WZ + 52, 3, 10, 4)
# ---- 동쪽 동 ----
# 동벽 (담과 7 사이 골목) — 무성
climb(Q, "EE", EZ + 8, 7, 44, 18); climb(Q, "EE", EZ + 32, 6, 28, 12); climb(Q, "EE", EZ + 50, 5, 38, 12); climb(Q, "EE", EZ + 20, 10, 8, 8); climb(Q, "EE", EZ + 42, 4, 30, 3, lps=1.7)
drape(Q, "EE", EZ + 9, 7, RT, 10, 9); mat(Q, EX + W - 4, EZ + 7, 6, 7, 240, R + 6, R - .5)
# 남쪽 — 남동 모서리 + 남은 남쪽 벽, 베란다에서 늘어짐
climb(Q, "ES", EX + W - 2, 2.5, 42, 12); climb(Q, "ES", EX + 38, 3, 24, 9); climb(Q, "ES", EX + 30, 4, 10, 6)
drape(Q, "EVS", EX + 60, 9, FL[1] + PH_, 9, 10); drape(Q, "EVS", EX + 56, 7, FL[2] + PH_, 8, 7)
mat(Q, EX + W - 8, EZ + D - 3, 7, 4, 140, R + 6, R - .5)
# 서벽 북쪽 (무너진 모서리 위) + 북쪽 모서리
climb(Q, "EW", EZ + 14, 6, 30, 10); climb(Q, "EW", EZ + 26, 3, 12, 4)
climb(Q, "EN", EX + 1.5, 2, 20, 6); climb(Q, "EN", EX + W - 1.5, 2.5, 16, 6); climb(Q, "EN", EX + 22, 3, 7, 3)
# ---- 담 ----
climb(Q, "FWi", -2045, 7, 7, 10); drape(Q, "FWi", -2040, 9, FT, 5, 8); climb(Q, "FWi", -1975, 6, 7, 8); drape(Q, "FWi", -1972, 6, FT, 5, 6)
climb(Q, "FWo", -2030, 10, 7, 9); drape(Q, "FWo", -1985, 8, FT, 5, 7)
climb(Q, "FNi", -284, 6, 7, 9); drape(Q, "FNi", -238, 8, FT, 5, 7); climb(Q, "FNi", -132, 6, 7, 7); climb(Q, "FNi", -82, 7, 7, 9)
climb(Q, "FNo", -277, 8, 7, 9); drape(Q, "FNo", -228, 7, FT, 5, 6); drape(Q, "FNo", -150, 9, FT, 5, 8); climb(Q, "FNo", -88, 6, 7, 7)
climb(Q, "FEi", -2045, 7, 7, 9); drape(Q, "FEi", -2025, 9, FT, 5, 8); climb(Q, "FEi", -1972, 6, 7, 8)
for (x, z, rx, rz, n) in ((XW + .5, -2040, .6, 7, 50), (XW + .5, -1974, .6, 5, 35), (-238, ZN + .5, 7, .6, 45), (-150, ZN + .5, 8, .6, 45), (XE - .5, -2026, .6, 8, 50)):
    mat(Q, x, z, rx, rz, n, FT + 4, FT - .3)
# ---- 땅 덤불 ----
for (x, z, r) in ((WX - 2, -2028, 2.0), (WX - 1.8, -1987, 2.2), (WX - 1.6, -2012, 1.4), (WX + 2, WZ + D + VD + 1.8, 1.5), (WX + 38, WZ + D + VD + 1.6, 1.4), (WX + W - 2, WZ + D + VD + 1.6, 1.3),
                  (EX + W + 2, EZ + 8, 2.0), (EX + W + 2.2, EZ + 32, 1.7), (EX + W + 2, EZ + 50, 1.9), (EX + W - 2, EZ + D + VD + 1.8, 1.5), (EX + 38, EZ + D + 1.8, 1.4), (EX - 1.8, EZ + 14, 1.6),
                  (XW + 2.2, -2045, 1.8), (XW + 2, -1975, 1.6), (-284, ZN + 2.2, 1.7), (-132, ZN + 2, 1.4), (-82, ZN + 2.2, 1.8), (XE - 2.2, -2045, 1.8), (XE - 2, -1972, 1.5),
                  (XW - 1.8, -2030, 1.6), (-277, ZN - 1.8, 1.5), (-88, ZN - 1.6, 1.3)):
    tuft(Q, x, z, r)
# 잔해 비탈 옆 더미에 걸친 덤불 (윗면은 NOGO)
for (x, z, r) in ((-140, -1966, 1.6), (-128, -1969, 1.3), (-168, -1985, 1.4)):
    tuft(Q, x, z, r, ramp_h(x, z)[0] - .3)
print("MISS", MISS, "TRY", TRY, flush=True)
for g in Q.gs:
    print(g.finish())
print("STEP 다듬기", flush=True)
rest = [o for o in col.objects if o.type == "MESH" and not o.name.startswith(PFX)]
iv = [o for o in col.objects if o.name.startswith(PFX)]
tr = tree_of(rest)


def buried(f):
    c = f.calc_center_median() + Vector((0, 0, .01))
    h = tr.ray_cast(c, Vector((0, 0, 1)), 200)
    return h[0] is not None and h[1].z > 0.5 and (h[0] - c).length < 6


for o in iv:
    cut = [trim(o, lambda f: nogo(f.calc_center_median()) or any(inside(*Wvi(v.co)) for v in f.verts))]
    bad = {a for a, b in tree_of([o]).overlap(tr)}
    cut.append(trim(o, lambda f: f.index in bad)); cut.append(trim(o, buried)); cut.append(trim(o, lambda f: any(Wvi(v.co)[1] < G - .05 for v in f.verts)))
    print("CUT", o.name, "길·안", cut[0], "관통", cut[1], "묻힘", cut[2], "땅속", cut[3])
LO = [o for o in iv if o.name.endswith("Leaves")]; SO = [o for o in iv if o.name.endswith("Stems")]
for o in LO:                                       # 잎 앞면이 벽 바깥을 보게
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        c = f.calc_center_median(); h = tr.find_nearest(c)
        d = (c - h[0]).normalized() if h[0] is not None and (c - h[0]).length > 1e-3 else Vector((0, 0, 1))
        if f.normal.dot(d) < 0:
            f.normal_flip()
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

# ---- 이끼: 면 결을 따라 휘는 조각 (아틀라스 2×2 칸) ----
print("STEP 이끼", flush=True)
rr = random.Random(77); mb = bmesh.new(); muv = mb.loops.layers.uv.new("UVMap"); SPOT = []
NOMOSS = ("_glass", "_rail", "_rebar", "_steel", "_sand", "_cloth", "_tank", "_playred", "_playblue", "_playyellow", "_frame", "_door", "_furn", "_metal", "_sheet")
solid = tree_of([o for o in rest if not o.name.endswith(NOMOSS)])


def moss(x, y, z, r, off=.1, d=(0, -1, 0), minn=.6, ok=lambda p: True, st=.42):
    D_ = Vector((-d[0], d[2], d[1])).normalized(); a0 = Wv(x, y, z)
    h = solid.ray_cast(a0, D_, 40)
    if h[0] is None or -h[1].dot(D_) < minn or not ok(Wvi(h[0])) or any((h[0] - c).length < (r + q) * .5 for c, q in SPOT):
        return 0
    off += .016 * (len(SPOT) % 7)                  # 겹친 조각끼리 높이를 달리해 깜빡임 막음
    t, b, _ = _frame(-D_); n = max(3, int(math.ceil(r / st))); cu, cv = rr.choice((.25, .75)), rr.choice((.25, .75)); th = rr.uniform(0, 6.28); cs, sn = math.cos(th), math.sin(th); asp = rr.uniform(.65, 1.0); V = {}
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, v = i / n, j / n
            if u * u + v * v > 1.12:
                continue
            q = h[0] + t * (u * r) + b * (v * r * asp) - D_ * 1.2
            k = solid.ray_cast(q, D_, 2.6)
            if k[0] is None or -k[1].dot(D_) < .35:
                continue
            p = k[0] - D_ * off
            if nogo_moss(p):
                continue
            V[i, j] = (mb.verts.new(p), (cu + (u * cs - v * sn) * .2, cv + (u * sn + v * cs) * .2), (k[0] - h[0]).dot(D_))
    m = 0
    for i in range(-n, n):
        for j in range(-n, n):
            q = [V.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if None in q or max(w[2] for w in q) - min(w[2] for w in q) > .75:
                continue
            f = mb.faces.new([w[0] for w in q]); f.normal_update()
            for lp, w in zip(f.loops, [w[1] for w in q]):
                lp[muv].uv = w
            if f.normal.dot(D_) > 0:
                f.normal_flip()
            m += 1
    if m:
        SPOT.append((h[0].copy(), r))
    return 1 if m else 0


def nogo_moss(p):
    x, y, z = Wvi(p)
    return any(a < x < b and c < y < d and e < z < f for a, b, c, d, e, f in POD)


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
    CNT[key] = CNT.get(key, 0) + m


CNT = {}
onroof = lambda p: R - .1 < p[1] < R + .4
for (bx, bz), east in BL:
    nm = "동쪽 동" if east else "서쪽 동"
    # 옥상: 난간벽 밑 띠 (물 고이는 곳)에 몰고, 가운데는 조금
    patch_moss(14, bx + 1, bx + W - 1, bz + 1, bz + 6, R + 2, (.9, 2.8), nm + " 옥상 가장자리", off=.06, st=.3, ok=onroof, tight=1.2)
    patch_moss(14, bx + 1, bx + W - 1, bz + D - 6, bz + D - 1, R + 2, (.9, 2.8), nm + " 옥상 가장자리", off=.06, st=.3, ok=onroof, tight=1.2)
    patch_moss(10, bx + 1, bx + 6, bz + 1, bz + D - 1, R + 2, (.9, 2.4), nm + " 옥상 가장자리", off=.06, st=.3, ok=onroof, tight=1.2)
    patch_moss(10, bx + W - 6, bx + W - 1, bz + 1, bz + D - 1, R + 2, (.9, 2.4), nm + " 옥상 가장자리", off=.06, st=.3, ok=onroof, tight=1.2)
    patch_moss(6, bx + 6, bx + W - 6, bz + 6, bz + D - 6, R + 2, (.8, 2.0), nm + " 옥상 가운데", off=.06, st=.3, ok=onroof)
    patch_moss(5, bx + C0 - .8, bx + C1 + .8, bz - .8, bz + CV + .8, R + 14, (.7, 1.8), nm + " 옥탑 지붕", off=.06, st=.28, ok=lambda p: p[1] > R + 10)
    patch_moss(4, bx + 37, bx + 47, bz - 5, bz, HALL + DH + 4, (.6, 1.4), nm + " 현관 차양", off=.06, st=.25, ok=lambda p: HALL + DH + .9 < p[1] < HALL + DH + 1.4)
    for k in range(3):                             # 베란다 바닥 끝 (난간 밑)
        patch_moss(4, bx + 4, bx + W - 4, bz + D + VD - 1.6, bz + D + VD - .6, FL[k] + 2, (.5, 1.2), nm + " 베란다", off=.05, st=.25, ok=lambda p, y=FL[k]: abs(p[1] - y) < .15, tight=.8)
# 담 꼭대기
for (x0, x1, z0, z1) in ((XW, XW + 1, ZN, -1962), (XE - 1, XE, ZN, -1962), (XW, XE, ZN, ZN + 1)):
    patch_moss(16, x0 - .2, x1 + .2, z0, z1, FT + 2, (.5, 1.0), "담 꼭대기", off=.05, st=.22, ok=lambda p: FT - .3 < p[1] < FT + .3, tight=1.5)
# 잔해 비탈 옆 더미
patch_moss(14, RAMP_BOX[0], RAMP_BOX[1], RAMP_BOX[2], RAMP_BOX[3], lambda x, z: ramp_h(x, z)[0] + 3, (.8, 2.2), "잔해 더미", minn=.5, ok=lambda p: p[1] > PAVE + .15)
# 벽 밑 (벽돌 밑동, 그늘진 쪽에 몰아서)
WALLB = (("서쪽 동 서벽", WZ + 2, WZ + D - 2, (1, 0, 0), lambda a, y: (WX - 2, y, a), 12), ("서쪽 동 남벽", WX + 2, WX + W - 2, (0, 0, -1), lambda a, y: (a, y, WZ + D + 2), 6),
         ("동쪽 동 동벽", EZ + 2, EZ + D - 2, (-1, 0, 0), lambda a, y: (EX + W + 2, y, a), 12), ("동쪽 동 북벽", EX + 2, EX + W - 2, (0, 0, 1), lambda a, y: (a, y, EZ - 2), 5),
         ("서쪽 동 북벽", WX + 2, WX + W - 2, (0, 0, 1), lambda a, y: (a, y, WZ - 2), 4),
         ("서쪽 담 안", ZN + 3, -1964, (-1, 0, 0), lambda a, y: (XW + 3, y, a), 8), ("북쪽 담 안", XW + 3, XE - 3, (0, 0, -1), lambda a, y: (a, y, ZN + 3), 8), ("동쪽 담 안", ZN + 3, -1964, (1, 0, 0), lambda a, y: (XE - 3, y, a), 7))
for face, a0, a1, d, pos, want in WALLB:
    m = 0; cen = [rr.uniform(a0, a1) for _ in range(4)]
    for _ in range(300):
        if m >= want:
            break
        a = rr.choice(cen) + rr.gauss(0, 5); r = rr.uniform(.6, 1.6); y = PAVE + r * rr.uniform(.45, .95)
        if a0 < a < a1 and not nogo(Wv(*pos(a, y))):
            m += moss(*pos(a, y), r, d=d, minn=.9, off=.1, ok=lambda p: p[1] < PAVE + 3.5)
    CNT[face + " 밑"] = m
mn_ = PFX + "_G_Moss"; mm = bpy.data.meshes.new(mn_)
bmesh.ops.delete(mb, geom=[v for v in mb.verts if not v.link_faces], context='VERTS')
low = [v for v in mb.verts if Wvi(v.co)[1] < G + .02]; bmesh.ops.delete(mb, geom=low, context='VERTS')
mb.to_mesh(mm); mb.free(); mo = bpy.data.objects.new(mn_, mm); col.objects.link(mo)
m_ = bpy.data.materials.get("M_Moss") or bpy.data.materials.new("M_Moss"); m_.diffuse_color = (.25, .35, .15, 1); mm.materials.append(m_)
print("MOSS", CNT, len(mm.polygons))

# ---- 마지막 검사 ----
print("STEP 검사", flush=True)
print("STATS", ivy_stats())
kd = kd_of(LO); st = [(kd.find(p.center)[2], Wvi(p.center)) for o in SO for p in o.data.polygons]
blk = [Wvi(p.center) for o in LO + SO for p in o.data.polygons if nogo(p.center)]
print("검사: 관통", len(tree_of(LO + SO).overlap(tr)), "| 안쪽 잎", sum(inside(*Wvi(p.center)) for o in LO + SO for p in o.data.polygons), "| 막는 자리", len(blk), blk[:5],
      "| 창·문 NOGO", NWIN, "| 빈 줄기 최대 거리 %.2f" % (max(st)[0] if st else 0), "| 잎 없는 덩굴 메시", [o.name for o in iv if not len(o.data.polygons)])
for o in iv + [mo]:
    o.data.calc_loop_triangles(); print("TRIS", o.name, len(o.data.loop_triangles))
for o in [o for o in iv if not len(o.data.polygons)]:
    bpy.data.objects.remove(o)
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Villa_IvyCH.fbx", r"D:\god\exports\Villa_IvyCH_centers.json")[:600])
if "prev" in ARGS:
    print("STEP 미리보기", flush=True)
    VIEWS.clear()
    VIEWS.update({"i1_sw": ((-310, 135, -1940), (-260, 120, -1985)), "i2_west": ((-320, 125, -2010), (-288, 122, -2008)), "i3_se": ((-50, 135, -1940), (-95, 120, -1985)),
                  "i4_east": ((-45, 125, -2000), (-76, 122, -2002)), "i5_north": ((-180, 135, -2110), (-182, 118, -2040)), "i6_ramp": ((-185, 122, -1950), (-148, 112, -1985)),
                  "i7_roof": ((-250, 185, -2070), (-240, 148, -2010)), "i8_fence": ((-282, 112, -2052), (-294, 108, -2010))})
    bpy.data.materials["M_IvyStems"].diffuse_color = (1, 0, 0, 1)            # 줄기는 빨강 = 드러난 줄기를 찾기 쉽게
    bpy.context.scene.view_settings.exposure = 1.1; _preview(ARGS[ARGS.index("prev") + 1])
