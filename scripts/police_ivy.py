# 경찰서 덩굴·이끼 — 시청 결 (observatory_ivy.py 방식, 2026-12-18, 인수인계 ⑦-18)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_ivy.py [-- prev <폴더>]
# 결과: exports/Police_IvyCH.fbx · Police_IvyCH_centers.json (MeshPart CFrame = CFrame.new(-636, 2.1, -870) * CFrame.new(가운데))
# 규칙: 잎 없는 줄기 금지 → prune. 문·디딤·휠체어 경사로·현관(지붕 글자 POLICE)·깃대·간판·차고 셔터는 NOGO.
#       덩굴은 북·서·남(무너진 남서 모서리)·차고에 몰고, 정면(동쪽)은 모서리만 — 파란 띠·글자가 보이게.
# 수치는 police_layout (Y) 만. police_build.py·police_props.py 는 안 고침 (건물 검사값 46 / 0 / 1013 그대로).
import sys
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--" in sys.argv:
    sys.argv = sys.argv[:sys.argv.index("--")]
exec(open(r"D:\god\scripts\police_build.py", encoding="utf-8").read(), globals())
print("BUILD", build()[:80])
_preview = preview
OX, OY, OZ = ORG
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())
from mathutils.kdtree import KDTree
import police_layout as Y
PFX, COL = "Police_CH", "Police"
LPS_SCALE = 0.75
GY = Y.G - Y.F1                                   # Blender 땅 z (ivy_stats 의 '땅 가까운 잎')
G, F1, F2, F3, R, PARA = Y.G, Y.F1, Y.F2, Y.F3, Y.R, Y.PARA
X0, X1, Z1, ZN = Y.X0, Y.X1, Y.Z1, Y.ZN
GX0, GX1, GZ0, GZ1, GR = Y.GX0, Y.GX1, Y.GZ0, Y.GZ1, Y.GR
TOP = R + PARA + 0.3                              # 난간턱 갓 윗면


def W(x, y, z):
    return Vector((-(x - OX), z - OZ, y - OY))


def Wi(v):
    return (-v.x + OX, v.z + OY, v.y + OZ)


L = lambda v: Wi(v)

# ---- NOGO (월드 상자 x0,x1,y0,y1,z0,z1) ----
NOGO_W = []
for w in Y.WALLS:                                 # 바깥 문·차고 셔터 앞뒤
    if not w["name"].startswith(("북벽", "남벽", "동벽", "서벽", "차고")):
        continue
    for op in w["ops"]:
        if op[4] not in ("door", "bay"):
            continue
        u0, u1, y0, y1 = op[0] - 1.2, op[1] + 1.2, G - 1, op[3] + 1.5
        t0, t1 = w["t"] - 6, w["t"] + 6
        NOGO_W.append((u0, u1, y0, y1, t0, t1) if w["ax"] == "x" else (t0, t1, y0, y1, u0, u1))
for s in Y.SLABS:                                 # 바깥 디딤
    if "디딤" in s["name"] or s["name"] == "현관 단":
        for r in s["r"]:
            NOGO_W.append((r[0] - 1, r[1] + 1, G - 1, F1 + 4, r[2] - 1, r[3] + 1))
NOGO_W += [(X1, X1 + 7.2, G - 1, F1 + 4, Y.PZ1 - 1, Y.PZ1 + 13),                   # 휠체어 경사로
           (X1 - 1, Y.PX + 2.5, G - 1, Y.CANY - 0.2, Y.PZ0 - 2, Y.PZ1 + 2),        # 현관 (기둥·지붕 옆 글자 POLICE)
           (X1 - 1, X1 + 1.5, Y.CANY - 0.2, Y.CANY + 2.5, Y.PZ0 - 2, Y.PZ1 + 2),   # 현관 지붕 위 벽 밑 (글자 뒤)
           (-563, -559, G - 1, 40, -903, -893),                                   # 깃대 2
           (-483, -474, G - 1, 9, -901, -883),                                    # 간판
           (-572, -560, G - 1, 4, -894, -887),                                    # 화분
           (-739, -731, G - 1, 7, -898, -892)]                                    # 발전기 (마당)


def nogo(v):
    x, y, z = Wi(v)
    if Y.RTOP < x < Y.RAMP_END + 1 and Y.RZ0 - 1 < z < Y.RZ1 + 1:                 # 무너진 지붕판 윗면 위 6
        top = R - (x - Y.RTOP) * math.tan(Y.A)
        if top - .2 < y < top + 6:
            return True
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


# 면: (축, 면 좌표, 바깥 방향, 따라가는 범위, 면에서 더 들어가도 되는 깊이)
FACE = {"N": ("z", ZN, -1, (X0, X1), .6), "S": ("z", Z1, 1, (X0, X1), .6), "E": ("x", X1, 1, (ZN, Z1), .6), "W": ("x", X0, -1, (ZN, Z1), .6),
        "GN": ("z", GZ0, -1, (GX0, GX1), .6), "GW": ("x", GX0, -1, (GZ0, GZ1), .6),
        "GRN": ("z", GZ0 - .6, -1, (GX0 - .6, GX1 + .6), .8), "GRW": ("x", GX0 - .6, -1, (GZ0 - .6, GZ1 + .6), .8)}


def pt(face, a, y, off=0.0):
    ax, t, s, _, _ = FACE[face]
    t += s * off
    return (t, y, a) if ax == "x" else (a, y, t)


def hit_face(g, face, a, y):
    ax, t, s, _, tol = FACE[face]
    o = W(*pt(face, a, y, 2.0)); d = (W(*pt(face, a, y, 0.0)) - o).normalized()
    h = g.tree.ray_cast(o, d, 2.0 + tol + .05)
    return None if h[0] is None or abs(h[1].z) > 0.3 else (h[0], h[1].normalized())


def climb(P_, face, a, width, y0, height, n, lps=2.3):
    a0, a1 = FACE[face][3]
    for _ in range(n):
        g = P_.g; u = min(a1 - .05, max(a0 + .05, a + g.rng.uniform(-width / 2, width / 2)))
        h = hit_face(g, face, u, y0 + g.rng.uniform(.3, .9))
        if h:
            strand(P_, h[0], h[1], height * g.rng.uniform(.7, 1.0), lps=lps, sway=.7)


def drape(P_, face, a, width, ytop, length, n, lps=2.3):
    a0, a1 = FACE[face][3]
    for _ in range(n):
        g = P_.g; u = min(a1 - .05, max(a0 + .05, a + g.rng.uniform(-width / 2, width / 2)))
        h = hit_face(g, face, u, ytop - g.rng.uniform(.15, .4))
        if h:
            strand(P_, h[0], h[1], length * g.rng.uniform(.5, 1.0), down=True, lps=lps, sway=.5)


def tuft(P_, x, z, r, y):
    """땅 덤불."""
    for _ in range(int(r * r * 5)):
        g = P_.g; u, v = g.rng.uniform(-1, 1), g.rng.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        f = 1 - math.sqrt(u * u + v * v)
        leaf_ch(g, W(x + u * r, y + .25 + f * g.rng.uniform(.5, 1.4), z + v * r), (Vector((0, 0, 1)) + Vector((-u, v, 0)) * .5).normalized(), g.rng.uniform(*CH_LEAF["size"]), up_bias=.3)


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


col = bpy.data.collections[COL]
Q = Pool(col, 1918)
# 북쪽 (뒤, 빈 공터 쪽) — 가장 무성하게: 땅에서 오르는 덩어리 4 + 난간턱에서 늘어짐 3
climb(Q, "N", -691, 10, G, 30, 14); climb(Q, "N", -657, 8, G, 22, 10); climb(Q, "N", -603, 12, G, 40, 16); climb(Q, "N", -573.5, 4, G, 46, 8)
drape(Q, "N", -676, 14, TOP, 12, 14); drape(Q, "N", -627, 10, TOP, 9, 10); drape(Q, "N", -590, 8, TOP, 14, 8); drape(Q, "N", -699, 4, TOP, 18, 5)
# 서쪽 (마당·차고 쪽)
climb(Q, "W", -937, 6, G, 45, 10); climb(Q, "W", -902, 8, G, 25, 10); climb(Q, "W", -855, 8, G, 30, 10); climb(Q, "W", -845, 3, G, 40, 5)
drape(Q, "W", -910, 12, TOP, 10, 10); drape(Q, "W", -880, 8, TOP, 8, 7); drape(Q, "W", -935, 6, TOP, 14, 6)
# 남쪽 (진입로) — 무너진 남서 모서리 밑동에서 늘어짐 + 모서리 기둥
climb(Q, "S", -699.5, 4, G, 36, 7); climb(Q, "S", -628, 8, G, 18, 8); climb(Q, "S", -585, 6, G, 14, 6)
drape(Q, "S", -682, 22, F3 + 2.6, 9, 14); drape(Q, "S", -610, 10, TOP, 8, 7); drape(Q, "S", -575, 4, TOP, 10, 4)
# 동쪽 (정면) — 모서리만 가볍게
climb(Q, "E", -939, 4, G, 30, 6); climb(Q, "E", -844.5, 3, G, 20, 5); drape(Q, "E", -937, 6, TOP, 6, 5)
# 차고 — 북·서 벽 오름 + 지붕 끝 늘어짐
climb(Q, "GN", -782, 6, G, 18, 5); climb(Q, "GN", -754, 6, G, 14, 6); climb(Q, "GW", -884, 8, G, 18, 6); climb(Q, "GW", -862, 4, G, 12, 4)
drape(Q, "GRN", -770, 10, GR + 1.2, 7, 8); drape(Q, "GRW", -876, 8, GR + 1.2, 6, 6)
# 땅 덤불 (메시 바닥 위만: 북쪽 띠 0.8 · 마당 0.95 · 진입로 0.9 · 앞 보도 1.1)
for (x, z, r) in ((-691, ZN - 2, 1.8), (-657, ZN - 2, 1.5), (-603, ZN - 2, 1.9), (-574, ZN - 2, 1.4), (-785, GZ0 - 2, 1.6), (-754, GZ0 - 2, 1.3), (-720, GZ0 - 2, 1.5)):
    tuft(Q, x, z, r, 0.8)
for (x, z, r) in ((X0 - 2.2, -855, 1.9), (X0 - 2.2, -886, 1.6), (-725, -896, 1.4), (GX1 + 2, -846, 1.6)):
    tuft(Q, x, z, r, Y.PAV)
for (x, z, r) in ((-699, Z1 + 2.2, 1.9), (-628, Z1 + 2.2, 1.6), (-585, Z1 + 2, 1.4)):
    tuft(Q, x, z, r, Y.ASP)
for (x, z, r) in ((X1 + 2, -938, 1.6), (X1 + 1.8, -905, 1.2)):
    tuft(Q, x, z, r, Y.WLK)
for g in Q.gs:
    print(g.finish())
rest = [o for o in col.objects if o.type == "MESH" and not o.name.startswith(PFX)]
iv = [o for o in col.objects if o.name.startswith(PFX)]
tr = tree_of(rest)


def buried(f):
    """면 가운데에서 위로 쏴 처음 맞은 면이 위를 보면 = 덩어리(바닥판·벽) 안."""
    c = f.calc_center_median() + Vector((0, 0, .01))
    h = tr.ray_cast(c, Vector((0, 0, 1)), 200)
    return h[0] is not None and h[1].z > 0.5


for o in iv:
    print("NOGO", o.name, trim(o, lambda f: nogo(f.calc_center_median())))
    bad = {a for a, b in tree_of([o]).overlap(tr)}
    print("CUT", trim(o, lambda f: f.index in bad))
    print("BURIED", trim(o, buried))
    print("LOW", trim(o, lambda f: any(Wi(v.co)[1] < G - .05 for v in f.verts)))
for o in iv:                                       # 잎 앞면이 벽 바깥을 보게
    if o.name.endswith("Leaves"):
        bm = bmesh.new(); bm.from_mesh(o.data); nf = 0
        for f in bm.faces:
            c = f.calc_center_median(); h = tr.find_nearest(c)
            d = (c - h[0]).normalized() if h[0] is not None and (c - h[0]).length > 1e-3 else Vector((0, 0, 1))
            if f.normal.dot(d) < 0:
                f.normal_flip(); nf += 1
        bm.to_mesh(o.data); bm.free(); print("FLIP", o.name, nf)
# 외톨이 잎 지우기: 가운데끼리 1.5 안으로 이어진 무리가 8장보다 적으면
LO = [o for o in iv if o.name.endswith("Leaves")]
AL = [(o.name, p.index, p.center.copy()) for o in LO for p in o.data.polygons]
kd = KDTree(len(AL)); [kd.insert(c, i) for i, (_, _, c) in enumerate(AL)]; kd.balance()
seen, lone = set(), {o.name: set() for o in LO}
for i in range(len(AL)):
    if i in seen:
        continue
    grp, todo = [], [i]; seen.add(i)
    while todo:
        j = todo.pop(); grp.append(j)
        for _, k, _ in kd.find_range(AL[j][2], 1.5):
            if k not in seen:
                seen.add(k); todo.append(k)
    if len(grp) < 8:
        for j in grp:
            lone[AL[j][0]].add(AL[j][1])
for o in LO:
    print("LONE", o.name, trim(o, lambda f: f.index in lone[o.name]))
leaf_c = [p.center.copy() for o in iv if o.name.endswith("Leaves") for p in o.data.polygons]
kd = KDTree(len(leaf_c))
for i, p in enumerate(leaf_c):
    kd.insert(p, i)
kd.balance()
for o in iv:
    if o.name.endswith("Stems"):
        print("PRUNE", trim(o, lambda f: kd.find(f.calc_center_median())[2] > 1.2))

# 이끼: 옥상·차고 지붕·현관 지붕·바깥 바닥 윗면에만 (소품 윗면 X). 원판 UV 를 이끼 아틀라스(2×2 칸)로
LEVELS = (R, GR + 1.2, Y.CANY, R + 12.0, 0.8, Y.ASP, Y.PAV, Y.WLK)
gm = Grower(PFX + "_G", col, 88)
made = gm.moss_tops(70, r=(1.0, 2.6))
gm.finish()
mo = bpy.data.objects[PFX + "_G_Moss"]; uvl = mo.data.uv_layers[0].data; rr = random.Random(5)
for k in range(0, len(mo.data.polygons), 10):
    th = rr.uniform(0, 6.28); cs, sn = math.cos(th), math.sin(th); cu, cv = rr.choice((.25, .75)), rr.choice((.25, .75)); fl = rr.choice((1, -1))
    for p in [mo.data.polygons[i] for i in range(k, min(k + 10, len(mo.data.polygons)))]:
        for li in p.loop_indices:
            u, v = uvl[li].uv[0] - .5, (uvl[li].uv[1] - .5) * fl
            uvl[li].uv = (cu + (u * cs - v * sn) * .5, cv + (u * sn + v * cs) * .5)


def moss_bad(f):
    x, y, z = Wi(f.calc_center_median())
    return nogo(f.calc_center_median()) or not any(abs(y - l) < .12 for l in LEVELS)


print("MOSS", made, trim(mo, moss_bad), len(mo.data.polygons))
print("STATS", ivy_stats())
print("OVERLAP", len(tree_of(iv).overlap(tr)))
for o in iv + [mo]:
    o.data.calc_loop_triangles(); print("TRIS", o.name, len(o.data.loop_triangles))
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Police_IvyCH.fbx", r"D:\god\exports\Police_IvyCH_centers.json")[:400])
if "prev" in ARGS:
    VIEWS.clear()
    VIEWS.update({"i1_north": ((-560, 70, -1010), (-640, 20, -930)), "i2_nw": ((-800, 55, -980), (-700, 15, -900)), "i3_west": ((-736, 28, -870), (-702, 18, -905)),
                  "i4_sw": ((-760, 60, -790), (-670, 20, -860)), "i5_south": ((-640, 30, -800), (-660, 25, -842)), "i6_front": ((-500, 30, -870), (-575, 15, -885)),
                  "i7_ne": ((-520, 60, -960), (-620, 12, -890)), "i8_roof": ((-620, R + 30, -840), (-660, R, -890)), "i9_garage": ((-815, 30, -925), (-765, 8, -880))})
    _preview(ARGS[ARGS.index("prev") + 1])
