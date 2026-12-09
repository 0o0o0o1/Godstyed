# 성당 앞 추모 쉼터(0-16) 덩굴 — 시청 결 (office_shop_ivy_ch.py 와 같은 strand/leaf_ch/LPS, 2026-12-09)
# 쉼터는 건물 상자가 아니라 낮은 돌담 조각이라 grow_site_ch 대신 담 면마다 손으로 정한 자리(PLAN)에만 "조금" 붙임.
# 규칙: 잎 없는 줄기 금지 → 다 키운 뒤 잎 가운데에서 STEM_KEEP 보다 먼 줄기 면은 지움(prune_bare_stems).
#       추모 벽 앞(사진·쪽지·천 판, 촛불 단, 봉헌물)과 벤치·게시판·입구 길·보도 쪽은 NOGO.
# 실행: D:\blender.exe -b --factory-startup --python scripts/memorial_ivy_ch.py
# 결과: exports/Memorial_IvyCH.fbx · Memorial_IvyCH_centers.json (Roblox 로컬, MeshPart CFrame = 원점CF * CFrame.new(가운데))
# 좌표: 아래 수치는 전부 월드 (x, y, z). Blender = (−(x+190), z+151, y−0.5) — memorial_build.py 와 같음.
import sys, bpy, bmesh, math, random, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

exec(open(r"D:\god\scripts\memorial_build.py", encoding="utf-8").read(), globals())
print("BUILD", str(build_memorial())[:160])
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())

OX, OY, OZ = -190.0, 0.5, -151.0


def W(x, y, z):
    return Vector((-(x - OX), z - OZ, y - OY))


def Wi(v):
    return (-v.x + OX, v.z + OY, v.y + OZ)


# 들어가면 안 되는 곳 (월드 상자 x0,x1, y0,y1, z0,z1)
NOGO_W = [
    (-178.2, -141.8, -1.0, 9.0, -148.35, -139.0),   # 추모 벽 앞: 판·천 띠·촛불 단·디딤·봉헌물 더미
    (-189.0, -186.0, -1.0, 4.0, -142.5, -135.5),    # 서쪽 벤치 2
    (-189.0, -186.0, -1.0, 4.0, -126.5, -119.5),
    (-134.0, -131.0, -1.0, 4.0, -146.5, -139.5),    # 동쪽 벤치 2
    (-134.0, -131.0, -1.0, 4.0, -124.5, -117.5),
    (-152.0, -142.0, -1.0, 6.0, -116.0, -111.0),    # 쪽지 게시판 앞
    (-166.2, -153.8, -1.0, 9.0, -111.2, -105.0),    # 입구 (열린 곳 + 보도 쪽)
    (-195.0, -125.0, -1.0, 9.0, -109.3, -100.0),    # 보도 (z −109.1 남쪽) — 남쪽 담 바깥 덤불·늘어짐 금지
    (-130.2, -125.0, -1.0, 9.0, -136.2, -127.8),    # 정자 길 열린 곳
]


def nogo(v):
    x, y, z = Wi(v)
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


L = lambda v: Wi(v)   # ivy_stats 용 (y 만 씀)
GY = 0.0
PFX, COL = "Memorial_CH", "Memorial"
globals()["LPS_SCALE"] = 0.6
DENS = 1.7          # 줄 수 배율 (1.0 = 잎 약 340 — 너무 성김)

# 면: (축, 면 좌표(돌 블록 겉면 근처), 바깥 방향 부호, 따라가는 범위 a0..a1, 위 높이)
FACE = {
    "W_out": ("x", -191.0, -1, (-151, -111), 2.3),
    "W_in": ("x", -190.0, +1, (-150, -111), 2.3),
    "N_out": ("z", -151.0, -1, (-190, -129), 2.3),
    "N_in": ("z", -150.0, +1, (-190, -130), 2.3),
    "S_out": ("z", -110.0, +1, (-191, -129), 2.3),
    "S_in": ("z", -111.0, -1, (-190, -130), 2.3),
    "E_out": ("x", -129.0, +1, (-150, -111), 2.3),
    "E_in": ("x", -130.0, -1, (-150, -111), 2.3),
    "MW_back": ("z", -149.6, -1, (-178, -142), 7.2),      # 추모 벽 뒷면 (북쪽, 묘지 쪽에서 담 너머로 보임)
    "PW_out": ("x", -180.0, -1, (-150, -147.6), 8.2),     # 서쪽 끝 기둥 바깥
    "PW_front": ("z", -147.6, +1, (-180, -178), 8.2),     # 서쪽 끝 기둥 앞 (판 없는 기둥 면)
    "PE_out": ("x", -140.0, +1, (-150, -147.6), 8.2),
    "GW_walk": ("z", -109.5, +1, (-168, -166), 4.2),      # 입구 서쪽 기둥 보도 쪽
}


def pt(face, a, y, off=0.0):
    ax, t, s, _, _ = FACE[face]
    t = t + s * off
    return (t, y, a) if ax == "x" else (a, y, t)


def outv(face):
    ax, t, s, _, _ = FACE[face]
    return (s, 0.0) if ax == "x" else (0.0, s)


def hit_face(g, face, a, y):
    """면 바깥 3 스터드에서 면 쪽으로 쏴서 벽 점·노멀 (면 좌표에서 0.6 넘게 들어간 점은 버림)."""
    ax, t, s, _, _ = FACE[face]
    o = W(*pt(face, a, y, 3.0)); d = W(*pt(face, a, y, 0.0)) - o
    h = g.tree.ray_cast(o, d.normalized(), 5.0)
    if h[0] is None or abs(h[1].z) > 0.3:
        return None
    x, _, z = Wi(h[0])
    dep = ((x - t) if ax == "x" else (z - t)) * s
    if dep < -0.6:
        return None
    return h[0], h[1].normalized()


def climb(P, face, a, width, top, n, lps=3.4, y0=(0.3, 1.0)):
    """면 한 구간(a ± width/2)을 아래에서 top(월드 y) 까지 줄 n 개."""
    made = 0
    a0, a1 = FACE[face][3]
    for _ in range(int(round(n * DENS))):
        g = P.g
        u = min(a1 - 0.3, max(a0 + 0.3, a + g.rng.uniform(-width / 2, width / 2)))
        h = hit_face(g, face, u, g.rng.uniform(*y0))
        if h is None:
            continue
        if strand(P, h[0], h[1], max(0.6, top - Wi(h[0])[1]) * g.rng.uniform(0.75, 1.0), lps=lps, sway=0.6) >= 3:
            made += 1
    return made


def drape(P, face, a, width, ytop, length, n, lps=3.2):
    """갓돌 바로 밑에서 아래로 늘어짐."""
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


def creep(P, face, a, length):
    """갓돌 윗면을 따라 가로로 기는 줄 (담 위로 올라온 덩굴이 갓돌을 덮은 느낌)."""
    ytop = FACE[face][4]
    g = P.g
    ax, t, s, _, _ = FACE[face]
    mid = t - s * 0.5                                   # 담 두께 가운데
    x, z = (mid, a) if ax == "x" else (a, mid)
    h = g.tree.ray_cast(W(x, ytop + 1.5, z), Vector((0, 0, -1)), 3.0)
    if h[0] is None or h[1].z < 0.8:
        return 0
    along = W(*((0, 0, 1) if ax == "x" else (1, 0, 0))) - W(0, 0, 0)
    along.normalize()
    if g.rng.random() < 0.5:
        along = -along
    return 1 if strand(P, h[0], h[1].normalized(), 0, lps=3.0, side=0.6, hdir=along, hlen=length * 1.4, branch_p=0.0) >= 3 else 0


def tuft(P, face, a, r):
    """담 밑 덤불 (hospital mound 와 같은 모양, 면 기준)."""
    ax, t, s, _, _ = FACE[face]
    base = W(*pt(face, a, 0.5 if face.endswith("_out") or face in ("PW_out", "PE_out") else 0.7, 0.0))
    nwall = W(*pt(face, a, 0.5, 1.0)) - W(*pt(face, a, 0.5, 0.0)); nwall.normalize()
    tw = Vector((0, 0, 1)).cross(nwall).normalized()
    ok = 0
    for _ in range(int(r * r * 2.2)):
        g = P.g
        u = g.rng.uniform(-1, 1); v = g.rng.uniform(0, 1)
        if u * u + v * v > 1:
            continue
        f = 1 - math.sqrt(u * u + v * v)
        c = base + tw * (u * r) + nwall * (0.6 + v * r * 0.7) + Vector((0, 0, 0.25 + f * g.rng.uniform(0.8, 1.7)))
        nn = (Vector((0, 0, 1)) + nwall * 0.6 + tw * u * 0.5).normalized()
        ok += 1 if leaf_ch(g, c, nn, g.rng.uniform(*CH_LEAF["size"]), up_bias=0.3) else 0
    return ok


# ---- 자리 (조금만: 담 둘레 곳곳에 작은 덩어리, 추모 벽은 뒷면·서쪽 기둥만) ----
PLAN = [
    # 북서 모서리 감기 (묘지 쪽에서 보임)
    ("climb", "W_out", -148.5, 4.5, 2.3, 6), ("climb", "N_out", -187.5, 5.0, 2.3, 6),
    ("creep", "W_out", -147.0, 3.5), ("creep", "N_out", -186.0, 4.0),
    ("tuft", "W_out", -147.5, 2.6), ("tuft", "N_out", -186.5, 2.8), ("tuft", "N_out", -182.0, 2.0),
    # 서쪽 바깥 (잔디 비탈 쪽)
    ("climb", "W_out", -131.0, 6.0, 2.3, 5), ("creep", "W_out", -129.0, 3.0),
    ("tuft", "W_out", -131.5, 3.0), ("tuft", "W_out", -118.0, 2.2), ("climb", "W_out", -117.5, 2.5, 2.0, 2),
    # 북쪽 바깥 (묘지 철책 쪽)
    ("climb", "N_out", -166.0, 6.5, 2.3, 6), ("tuft", "N_out", -166.5, 2.8), ("creep", "N_out", -168.0, 3.5),
    ("climb", "N_out", -146.0, 3.5, 2.3, 3), ("tuft", "N_out", -145.0, 2.2),
    ("climb", "N_out", -134.0, 4.0, 2.3, 4), ("tuft", "N_out", -133.0, 2.5),
    # 추모 벽 뒷면: 갓돌에서 늘어짐 (담 위로 보이는 부분만)
    ("drape", "MW_back", -173.5, 3.0, 7.2, 4.2, 4), ("drape", "MW_back", -163.0, 2.0, 7.2, 3.0, 2),
    ("drape", "MW_back", -149.5, 3.5, 7.2, 4.6, 4),
    # 서쪽 끝 기둥: 바깥 면을 타고 오름 (앞면은 판 없는 기둥 면만, NOGO 가 사진 쪽을 막음)
    ("climb", "PW_out", -148.8, 2.0, 6.6, 4), ("climb", "PW_front", -179.3, 1.0, 4.8, 2),
    ("tuft", "PW_out", -148.8, 1.6),
    # 동쪽 끝 기둥: 아래쪽만 조금
    ("climb", "PE_out", -148.6, 1.8, 3.6, 2),
    # 동쪽 바깥 (성당 쪽)
    ("climb", "E_out", -144.5, 5.0, 2.3, 5), ("tuft", "E_out", -144.0, 2.2), ("creep", "E_out", -143.0, 3.0),
    ("climb", "E_out", -117.0, 3.5, 2.3, 3), ("tuft", "E_out", -116.5, 2.0),
    # 남쪽 바깥 (보도 쪽: 덤불 없이 오름·늘어짐만)
    ("climb", "S_out", -186.5, 4.5, 2.3, 4), ("creep", "S_out", -185.0, 3.0),
    ("drape", "S_out", -176.0, 3.0, 2.3, 1.4, 3),
    ("climb", "S_out", -137.0, 5.0, 2.3, 4), ("creep", "S_out", -138.5, 3.0),
    # 입구 서쪽 기둥 보도 면
    ("climb", "GW_walk", -167.0, 1.6, 3.9, 3),
    # 안쪽 (광장 쪽, 아주 조금)
    ("climb", "W_in", -131.0, 3.0, 2.3, 3), ("tuft", "W_in", -131.0, 1.8),
    ("climb", "S_in", -183.0, 2.5, 2.3, 2),
    ("climb", "E_in", -113.5, 2.5, 2.3, 2), ("tuft", "E_in", -114.0, 1.6),
    ("climb", "N_in", -186.0, 3.0, 2.3, 3),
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
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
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
    """덩굴 면 중 쉼터 메시와 교차하는 면을 지움 (잎 꼭짓점 검사로 못 잡는 모서리 걸침·줄기 관)."""
    t_rest = _btree(_rest(col)); rep = []
    for o in [o for o in col.objects if o.name.startswith(PFX)]:
        t = _btree([o]); bad = {a for a, b in t.overlap(t_rest)}
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d" % (o.name, len(bad)))
    return ", ".join(rep)


def cut_front(col):
    """추모 벽 앞(판 자리)에 꼭짓점이 하나라도 들어간 잎·줄기 면은 지움 (NOGO 는 잎 가운데만 봄)."""
    rep = []
    for o in [o for o in col.objects if o.name.startswith(PFX)]:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = []
        for f in bm.faces:
            for v in f.verts:
                x, y, z = Wi(v.co)
                if -178.2 <= x <= -141.8 and 1.6 <= y <= 8.6 and z > -148.25:
                    bad.append(f); break
        bmesh.ops.delete(bm, geom=bad, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d" % (o.name, len(bad)))
    return ", ".join(rep)


def overlap_check(col):
    """덩굴 ↔ 쉼터 메시 BVH 겹침 쌍 수."""
    return len(_btree([o for o in col.objects if o.name.startswith(PFX)]).overlap(_btree(_rest(col))))


col = bpy.data.collections[COL]
me = bpy.data.meshes.new("Memorial_TmpGround")
me.from_pydata([W(-215, 0.5, -160), W(-100, 0.5, -160), W(-100, 0.5, -100), W(-215, 0.5, -100)], [], [(0, 1, 2, 3)])
tg = bpy.data.objects.new("Memorial_TmpGround", me); col.objects.link(tg)
TRY[0] = TRY[1] = 0
P = Pool(col, 1616)
rep = {}
for item in PLAN:
    k = item[0]
    if k == "creep":
        creep(P, item[1], item[2] + 1.5, item[3])     # 갓돌 위 기는 줄은 두 가닥
    if k == "climb":
        r = climb(P, *item[1:])
    elif k == "drape":
        r = drape(P, *item[1:])
    elif k == "creep":
        r = creep(P, *item[1:])
    else:
        r = tuft(P, *item[1:])
    rep[k] = rep.get(k, 0) + r
res = [g.finish() for g in P.gs]
bpy.data.objects.remove(tg, do_unlink=True)
print("GROW", rep, "leaf ok %d / %d" % (TRY[1], TRY[0]), " / ".join(res))
print("CUT", cut_nogo(col))
print("XCUT", cut_overlaps(col))
print("FRONT", cut_front(col))
print("PRUNE", prune_bare_stems(col))
print("STATS", ivy_stats())
print("OVERLAP", overlap_check(col))
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Memorial_IvyCH.fbx", r"D:\god\exports\Memorial_IvyCH_centers.json"))
