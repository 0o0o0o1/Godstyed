# 공사 중 철골 건물(0-17) 덩굴 — 시청 결 (memorial_ivy_ch.py 와 같은 strand/leaf_ch/Pool, 2026-12-09)
# 공사장이라 "조금만": 가설 울타리 바깥·안 곳곳, 1층 기둥 밑(남·서), 2층 바닥판 남쪽 끝에서 늘어짐, 비탈 위 기초·북쪽 울타리.
# 규칙: 잎 없는 줄기 금지 → prune_bare_stems. 트럭 문·가설 계단·현장 사무실·가로등·크레인 마스트·북쪽 틈은 NOGO.
# 실행: D:\blender.exe -b --factory-startup --python scripts/steelframe_ivy_ch.py
# 결과: exports/SteelFrame_IvyCH.fbx · SteelFrame_IvyCH_centers.json (SFB 로컬, MeshPart CFrame = CFrame.new(74, 0.5, −207) * CFrame.new(가운데))
# 좌표: 아래 수치는 전부 월드 (x, y, z). Blender = (−(x−74), z+207, y−0.5) — steelframe_build.py 의 SFB 와 같음.
# 땅: scripts/data/steelframe_ground.txt (Studio 레이캐스트 격자) — 북쪽은 비탈이라 높이를 여기서 읽음.
import sys, bpy, bmesh, math, random, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

exec(open(r"D:\god\scripts\steelframe_build.py", encoding="utf-8").read(), globals())
SPLIT = False
print("BUILD", str(build_steelframe())[:160])
for o in [o for o in bpy.data.collections["SteelFrame"].objects if o.name.startswith("SFC_")]:
    bpy.data.objects.remove(o, do_unlink=True)          # 크레인은 다른 원점 — 덩굴 안 붙임 (같은 Blender 자리에 겹쳐 있음)
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())

OX, OY, OZ = 74.0, 0.5, -207.0


def W(x, y, z):
    return Vector((-(x - OX), z - OZ, y - OY))


def Wi(v):
    return (-v.x + OX, v.z + OY, v.y + OZ)


GRID = [[float(t) for t in ln.split(",")] for ln in open(r"D:\god\scripts\data\steelframe_ground.txt", encoding="utf-8")
        if not ln.startswith("#") and ln.strip()]


def ground(x, z):
    fx = min(max((x - 40.0) / 4.0, 0), len(GRID[0]) - 1.001); fz = min(max((-148.0 - z) / 4.0, 0), len(GRID) - 1.001)
    i, j = int(fz), int(fx); u, v = fx - j, fz - i
    a = GRID[i][j] * (1 - u) + GRID[i][j + 1] * u
    b = GRID[i + 1][j] * (1 - u) + GRID[i + 1][j + 1] * u
    return a * (1 - v) + b * v


# 들어가면 안 되는 곳 (월드 상자 x0,x1, y0,y1, z0,z1)
NOGO_W = [
    (62.0, 86.0, -1.0, 12.0, -166.0, -138.0),    # 트럭 문·열린 문짝·넘어진 문짝(보도)·마당 트럭 길
    (55.0, 62.0, -1.0, 14.0, -190.0, -166.5),    # 가설 계단 (1층→2층)
    (82.0, 97.0, -1.0, 9.0, -162.5, -152.5),     # 현장 사무실
    (39.0, 48.5, -1.0, 30.0, -184.0, -176.0),    # 가로등 (z −180)
    (39.0, 48.5, -1.0, 30.0, -144.0, -136.0),    # 가로등 (z −140)
    (38.0, 49.0, -1.0, 40.0, -272.0, -257.0),    # 깔린 울타리·쓰러진 가로등·크레인 쪽
    (61.0, 71.0, -1.0, 60.0, -267.0, -257.0),    # 크레인 마스트 밑
    (77.0, 91.0, -1.0, 40.0, -274.0, -262.0),    # 북쪽 틈 (언덕에서 들어오는 길)
    (84.0, 97.0, -1.0, 60.0, -167.0, -161.5),    # 무너진 남동 칸 잔해 더미
]


def nogo(v):
    x, y, z = Wi(v)
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


L = lambda v: Wi(v)
GY = 0.0
PFX, COL = "SteelFrame_CH", "SteelFrame"
globals()["LPS_SCALE"] = 0.6
DENS = 1.5

# 면: (축, 면 좌표, 바깥 방향 부호, 따라가는 범위 a0..a1)
FACE = {
    "S_out": ("z", -152.0, +1, (48.0, 97.2)),      # 남쪽 울타리 보도 쪽
    "S_in": ("z", -152.0, -1, (48.0, 97.2)),
    "W_out": ("x", 47.7, -1, (-267.5, -152.3)),    # 서쪽 울타리 도로 쪽
    "W_in": ("x", 47.7, +1, (-267.5, -152.3)),
    "E_out": ("x", 97.5, +1, (-267.5, -152.3)),    # 동쪽 울타리 테라스 쪽
    "E_in": ("x", 97.5, -1, (-267.5, -152.3)),
    "N_out": ("z", -268.0, -1, (48.0, 97.2)),      # 북쪽 울타리 언덕 쪽
    "N_in": ("z", -268.0, +1, (48.0, 97.2)),
    "C54S_S": ("z", -165.4, +1, (53.45, 54.55)),   # 1층 기둥 (54, −166) 남쪽 면
    "C54S_W": ("x", 53.4, -1, (-166.55, -165.45)),
    "C64S_S": ("z", -165.4, +1, (63.45, 64.55)),
    "C54_182_W": ("x", 53.4, -1, (-183.05, -181.95)),
    "C94_199_E": ("x", 94.6, +1, (-199.55, -198.45)),
    "C94_215_E": ("x", 94.6, +1, (-216.05, -214.95)),
    "C54_232_W": ("x", 53.4, -1, (-232.55, -231.45)),
    "SLAB2_S": ("z", -165.34, +1, (54.0, 84.0)),    # 2층 바닥판 남쪽 끝 (늘어짐)
}


def pt(face, a, y, off=0.0):
    ax, t, s, _ = FACE[face]
    t = t + s * off
    return (t, y, a) if ax == "x" else (a, y, t)


def gnd(face, a, off=0.8):
    x, _, z = pt(face, a, 0, off)
    return ground(x, z)


def hit_face(g, face, a, y):
    """면 바깥 3 스터드에서 면 쪽으로 쏴서 벽 점·노멀 (면 좌표에서 0.6 넘게 들어간 점은 버림)."""
    ax, t, s, _ = FACE[face]
    o = W(*pt(face, a, y, 3.0)); d = W(*pt(face, a, y, 0.0)) - o
    h = g.tree.ray_cast(o, d.normalized(), 5.0)
    if h[0] is None or abs(h[1].z) > 0.3:
        return None
    x, _, z = Wi(h[0])
    dep = ((x - t) if ax == "x" else (z - t)) * s
    if dep < -0.6:
        return None
    return h[0], h[1].normalized()


def climb(P, face, a, width, height, n, lps=3.4, y0=(0.3, 1.0)):
    """면 한 구간(a ± width/2)을 땅 위 y0 에서 땅 + height 까지 줄 n 개."""
    made = 0
    a0, a1 = FACE[face][3]
    for _ in range(int(round(n * DENS))):
        g = P.g
        u = min(a1 - 0.05, max(a0 + 0.05, a + g.rng.uniform(-width / 2, width / 2)))
        gy = gnd(face, u)
        h = hit_face(g, face, u, gy + g.rng.uniform(*y0))
        if h is None:
            continue
        top = gy + height
        if strand(P, h[0], h[1], max(0.6, top - Wi(h[0])[1]) * g.rng.uniform(0.75, 1.0), lps=lps, sway=0.6) >= 3:
            made += 1
    return made


def drape(P, face, a, width, ytop, length, n, lps=3.2):
    """윗 끝(월드 ytop) 바로 밑에서 아래로 늘어짐."""
    made = 0
    for _ in range(int(round(n * DENS))):
        g = P.g
        u = a + g.rng.uniform(-width / 2, width / 2)
        h = hit_face(g, face, u, ytop - g.rng.uniform(0.15, 0.4))
        if h is None:
            continue
        if strand(P, h[0], h[1], length * g.rng.uniform(0.6, 1.0), down=True, lps=lps, sway=0.5) >= 3:
            made += 1
    return made


def tuft(P, face, a, r):
    """벽·울타리·기둥 밑 덤불 (땅 높이는 격자에서)."""
    ax, t, s, _ = FACE[face]
    nwall = W(*pt(face, a, 0.5, 1.0)) - W(*pt(face, a, 0.5, 0.0)); nwall.normalize()
    tw = Vector((0, 0, 1)).cross(nwall).normalized()
    ok = 0
    for _ in range(int(r * r * 2.2)):
        g = P.g
        u = g.rng.uniform(-1, 1); v = g.rng.uniform(0, 1)
        if u * u + v * v > 1:
            continue
        f = 1 - math.sqrt(u * u + v * v)
        base0 = W(*pt(face, a, 0.0, 0.0)) + tw * (u * r) + nwall * (0.6 + v * r * 0.7)
        x, _, z = Wi(base0)
        c = base0 + Vector((0, 0, ground(x, z) - 0.5 + 0.25 + f * g.rng.uniform(0.8, 1.7)))
        nn = (Vector((0, 0, 1)) + nwall * 0.6 + tw * u * 0.5).normalized()
        ok += 1 if leaf_ch(g, c, nn, g.rng.uniform(*CH_LEAF["size"]), up_bias=0.3) else 0
    return ok


# ---- 자리 (조금만) ----
PLAN = [
    # 남쪽 울타리 바깥 (보도): 서쪽 모서리·사무실 뒤 동쪽 끝만, 덤불은 모서리 둘
    ("climb", "S_out", 50.5, 4.5, 4.0, 5), ("tuft", "S_out", 49.5, 2.2),
    ("climb", "S_out", 58.0, 2.5, 2.6, 2),
    ("climb", "S_out", 93.0, 5.0, 4.6, 5), ("tuft", "S_out", 95.5, 2.4),
    # 남쪽 울타리 안 (마당): 서쪽 모서리 덤불
    ("climb", "S_in", 51.0, 3.0, 3.0, 3), ("tuft", "S_in", 50.5, 2.0),
    # 서쪽 울타리 바깥 (도로 쪽): 가로등 사이 한 덩어리, 비탈 한 덩어리
    ("climb", "W_out", -160.0, 5.0, 4.2, 5), ("tuft", "W_out", -159.0, 2.2),
    ("climb", "W_out", -205.0, 6.0, 3.6, 5), ("tuft", "W_out", -206.0, 2.6),
    ("climb", "W_out", -238.0, 3.5, 3.0, 3),
    # 서쪽 울타리 안 (비계 밑): 비탈에 작은 덤불
    ("tuft", "W_in", -246.0, 2.0),
    # 동쪽 울타리 바깥 (테라스 쪽)
    ("climb", "E_out", -174.0, 5.0, 4.5, 5), ("tuft", "E_out", -173.0, 2.4),
    ("climb", "E_out", -226.0, 5.5, 4.0, 4), ("tuft", "E_out", -227.0, 2.2),
    # 동쪽 울타리 안 (비탈)
    ("climb", "E_in", -255.0, 4.0, 3.2, 3), ("tuft", "E_in", -255.5, 2.2),
    # 북쪽 울타리 (언덕 위 보도 쪽 바깥, 안쪽 한 곳)
    ("climb", "N_out", 56.0, 6.0, 4.5, 5), ("tuft", "N_out", 57.0, 2.6),
    ("climb", "N_out", 95.0, 4.0, 3.8, 3),
    ("climb", "N_in", 74.0, 4.0, 3.0, 3), ("tuft", "N_in", 73.0, 2.0),
    # 1층 기둥 밑 (남·서): 사람 키 정도만
    ("climb", "C54S_S", 54.0, 1.0, 5.0, 3), ("climb", "C54S_W", -166.0, 1.0, 6.5, 3), ("tuft", "C54S_W", -166.0, 1.6),
    ("climb", "C64S_S", 64.0, 1.0, 3.5, 2),
    ("climb", "C54_182_W", -182.5, 1.0, 4.5, 2), ("tuft", "C54_182_W", -182.5, 1.5),
    ("climb", "C94_199_E", -199.0, 1.0, 5.5, 3), ("tuft", "C94_199_E", -199.0, 1.8),
    ("climb", "C94_215_E", -215.5, 1.0, 3.5, 2),
    ("climb", "C54_232_W", -232.0, 1.0, 4.0, 2), ("tuft", "C54_232_W", -232.0, 1.6),
    # 2층 바닥판 남쪽 끝에서 늘어짐 (계단·문 앞은 NOGO 가 막음)
    ("drape", "SLAB2_S", 64.5, 2.0, 12.7, 3.6, 3), ("drape", "SLAB2_S", 79.0, 2.5, 12.7, 4.4, 3),
]


def prune_bare_stems(col, keep=1.3):
    """잎 가운데에서 keep 보다 먼 줄기 면은 지움 (잎 없는 줄기 = 'AI 티 나는 균열')."""
    kd_pts = []
    for o in col.objects:
        if o.name.startswith(PFX + "_I") and o.name.endswith("_IvyLeaves"):
            kd_pts += [o.matrix_world @ p.center for p in o.data.polygons]
    kd = KDTree(len(kd_pts))
    for i, p in enumerate(kd_pts):
        kd.insert(p, i)
    kd.balance()
    rep = []
    for o in [o for o in col.objects if o.name.startswith(PFX + "_I") and o.name.endswith("_IvyStems")]:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = [f for f in bm.faces if kd.find(f.calc_center_median())[2] > keep]
        bmesh.ops.delete(bm, geom=bad, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        n = len(bm.faces)
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d (left %d)" % (o.name, len(bad), n))
    return ", ".join(rep)


def _btree(objs):
    vs, ps = [], []
    for ob in objs:
        b = len(vs); vs += [(ob.matrix_world @ v.co).copy() for v in ob.data.vertices]
        ps += [[b + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


def _rest(col):
    return [o for o in col.objects if o.type == 'MESH' and not o.name.startswith(PFX) and not o.name.endswith("_TmpGround")]


def cut_overlaps(col):
    """덩굴 면 중 철골 메시와 교차하는 면을 지움."""
    t_rest = _btree(_rest(col)); rep = []
    for o in [o for o in col.objects if o.name.startswith(PFX)]:
        t = _btree([o]); bad = {a for a, b in t.overlap(t_rest)}
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d" % (o.name, len(bad)))
    return ", ".join(rep)


def cut_below_ground(col, tol=0.15):
    """땅(격자)보다 tol 넘게 밑으로 들어간 꼭짓점이 있는 잎·줄기 면은 지움."""
    rep = []
    for o in [o for o in col.objects if o.name.startswith(PFX)]:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = []
        for f in bm.faces:
            for v in f.verts:
                x, y, z = Wi(v.co)
                if y < ground(x, z) - tol:
                    bad.append(f); break
        bmesh.ops.delete(bm, geom=bad, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d" % (o.name, len(bad)))
    return ", ".join(rep)


def overlap_check(col):
    return len(_btree([o for o in col.objects if o.name.startswith(PFX)]).overlap(_btree(_rest(col))))


col = bpy.data.collections[COL]
# 임시 땅 (격자 그대로 — 북쪽 비탈)
gv, gf = [], []
NZ, NX = len(GRID), len(GRID[0])
for i in range(NZ):
    for j in range(NX):
        gv.append(W(40 + 4 * j, GRID[i][j], -148 - 4 * i))
for i in range(NZ - 1):
    for j in range(NX - 1):
        a = i * NX + j
        gf.append((a, a + 1, a + NX + 1, a + NX))
me = bpy.data.meshes.new("SteelFrame_TmpGround"); me.from_pydata(gv, [], gf)
tg = bpy.data.objects.new("SteelFrame_TmpGround", me); col.objects.link(tg)
TRY[0] = TRY[1] = 0
P = Pool(col, 1717)
rep = {}
for item in PLAN:
    k = item[0]
    r = {"climb": climb, "drape": drape, "tuft": tuft}[k](P, *item[1:])
    rep[k] = rep.get(k, 0) + r
res = [g.finish() for g in P.gs]
bpy.data.objects.remove(tg, do_unlink=True)
print("GROW", rep, "leaf ok %d / %d" % (TRY[1], TRY[0]), " / ".join(res))
print("CUT", cut_nogo(col))
print("XCUT", cut_overlaps(col))
print("GCUT", cut_below_ground(col))
print("PRUNE", prune_bare_stems(col))
print("STATS", ivy_stats())
print("OVERLAP", overlap_check(col))
print("EXPORT", export_hospital_ivy(r"D:\god\exports\SteelFrame_IvyCH.fbx", r"D:\god\exports\SteelFrame_IvyCH_centers.json"))
