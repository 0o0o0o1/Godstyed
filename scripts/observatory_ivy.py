# 전망대 덩굴·이끼 — 시청 결 (steelframe_ivy_ch.py 방식, 2026-12-17, 인수인계 ⑦-17)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/observatory_ivy.py [-- prev <폴더>]
# 결과: exports/Observatory_IvyCH.fbx · Observatory_IvyCH_centers.json (MeshPart CFrame = CFrame.new(0, 104.5, −1972) * CFrame.new(가운데))
# 규칙: 잎 없는 줄기 금지 → prune. 계단·경사로 윗면·문·판매 창·자판기 앞·망원경 둘레는 NOGO.
import sys
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--" in sys.argv:
    sys.argv = sys.argv[:sys.argv.index("--")]
exec(open(r"D:\god\scripts\observatory_build.py", encoding="utf-8").read(), globals())
print("BUILD", build()[:60])
_preview = preview
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())
from mathutils.kdtree import KDTree
PFX, COL = "Observatory_CH", "Observatory"
LPS_SCALE = 0.75
P, R, CEIL = Y.P, Y.R, Y.CEIL
OX, OY, OZ = ORG
FB = R - 2.2


def W(x, y, z):
    return Vector((-(x - OX), z - OZ, y - OY))


def Wi(v):
    return (-v.x + OX, v.z + OY, v.y + OZ)


NOGO_W = [(Y.SX0 - .2, Y.SX1 + .6, P - 1, R + 6, -1981.5, Y.SZ0 + 2), (Y.SX0, Y.SX1 + .5, R - .1, R + 6, -1987, -1980),     # 계단
          (-6.5, -.3, P - 1, P + 10, -1982.5, -1973.5),                                                                # 문
          (2.0, 24.2, P + 2.9, P + 9.0, Y.KZS, Y.KZS + 4), (1.4, 10.2, P - 1, P + 7.6, -1991.5, Y.KZN),                # 판매 창, 자판기
          (Y.RAMP_X0 + 1.2, Y.RAMP_X1 + .2, P - 1, P + 1.6, Y.RAMP_END - 1, Y.RAMP_END + 6),                           # 경사로 들어가는 곳
          (-7.8, 7.8, R - .1, R + 7, -1962, -1949.2), (-24.5, -15.5, P - 1, P + 9, -1950.5, -1946),                     # 망원경, 게시판
          (-60, 70, P - 1, P + 6, -1944.6, -1940)]                                                                     # 절벽 난간(계단 쪽 것)


def nogo(v):
    x, y, z = Wi(v)
    if Y.RAMP_X0 + .9 < x < Y.RAMP_X1 and Y.STRIP < z < Y.RAMP_END + 1:               # 경사로 윗면 위 5
        top = R - (z - Y.STRIP) * math.tan(Y.A)
        if top - .2 < y < top + 6:
            return True
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


L = lambda v: Wi(v)
# 면: (축, 면 좌표, 바깥 방향, 따라가는 범위, 면에서 더 들어가도 되는 깊이)
FACE = {"N_fas": ("z", Y.RZN, -1, (-28, 38), .6), "E_fas": ("x", Y.RX1, 1, (-1980, -1958), .6), "S_fas": ("z", Y.RZS, 1, (10.2, 28), .6),
        "W_fas": ("x", Y.RX0, -1, (-1988, -1984.2), .6), "BAL": ("z", Y.RZS + Y.BR, 1, (-8, 8), 6.0), "BRK": ("x", Y.BREAK, -1, (-1974, -1959), 1.2),
        "N_wall": ("z", Y.KZN - .4, -1, (1, 24.6), .6), "E_wall": ("x", 25.9, 1, (-1984.6, -1974), .6),
        "C1W": ("x", -26.3, -1, (-1986.2, -1984.8), .3), "C1N": ("z", -1986.3, -1, (-26.2, -24.8), .3), "C2N": ("z", -1986.3, -1, (-12.7, -11.3), .3),
        "C2W": ("x", -12.8, -1, (-1986.2, -1984.8), .3), "C6S": ("z", -1959.7, 1, (-12.7, -11.3), .3), "C7S": ("z", -1959.7, 1, (11.3, 12.7), .3),
        "C8S": ("z", -1959.7, 1, (24.8, 26.2), .3), "C8E": ("x", 26.3, 1, (-1961.2, -1959.8), .3), "C5E": ("x", 26.3, 1, (-1986.2, -1984.8), .3),
        "STUB": ("x", -26.3, -1, (-1973.7, -1972.3), .4), "BC": ("z", Y.BCOL[1] + 1.5, 1, (-1.1, 1.1), 1.0), "LAND": ("x", 37.4, 1, (-1969.6, -1966.5), .4),
        "PW": ("x", -37.12, -1, (-1990, -1966.5), .4), "PE": ("x", -30.88, 1, (-1990, -1966.5), .4), "P2N": ("z", -1993.12, -1, (-19.5, -11.5), .4),
        "P3N": ("z", -1993.12, -1, (11.5, 23.5), .4), "TW": ("x", Y.TX0, -1, (-1993, -1951), .4), "TE": ("x", Y.TX1, 1, (-1993, -1951), .4), "TN": ("z", Y.TZN, -1, (-39, 39), .4)}


def pt(face, a, y, off=0.0):
    ax, t, s, _, _ = FACE[face]
    t += s * off
    return (t, y, a) if ax == "x" else (a, y, t)


def hit_face(g, face, a, y):
    ax, t, s, _, tol = FACE[face]
    o = W(*pt(face, a, y, 2.0)); d = (W(*pt(face, a, y, 0.0)) - o).normalized()
    h = g.tree.ray_cast(o, d, 2.0 + tol + .05)
    return None if h[0] is None or abs(h[1].z) > 0.3 else (h[0], h[1].normalized())


def climb(P_, face, a, width, y0, height, n, lps=3.2):
    a0, a1 = FACE[face][3]
    for _ in range(n):
        g = P_.g; u = min(a1 - .05, max(a0 + .05, a + g.rng.uniform(-width / 2, width / 2)))
        h = hit_face(g, face, u, y0 + g.rng.uniform(.3, .9))
        if h:
            strand(P_, h[0], h[1], height * g.rng.uniform(.7, 1.0), lps=lps, sway=.7)


def drape(P_, face, a, width, ytop, length, n, lps=3.2):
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
        leaf_ch(g, W(x + u * r, y + .25 + f * g.rng.uniform(.5, 1.4), z + v * r), (Vector((0, 0, 1)) + W(u, 0, v) * 0 + Vector((-u, v, 0)) * .5).normalized(), g.rng.uniform(*CH_LEAF["size"]), up_bias=.3)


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
Q = Pool(col, 1972)
# 북쪽 처마·턱: 서쪽 큰 덩어리, 동쪽 한 덩어리
drape(Q, "N_fas", -23, 9, R + .75, 8, 11); drape(Q, "N_fas", -13, 5, R + .75, 4, 4); drape(Q, "N_fas", 22, 9, R + .75, 6, 9); drape(Q, "N_fas", 33, 4, R + .75, 3.5, 4)
drape(Q, "W_fas", -1986, 4, R + .75, 7, 7); climb(Q, "C1W", -1985.5, 1.2, P, 11, 6); climb(Q, "C1N", -25.5, 1.2, P, 10, 5)
climb(Q, "C2N", -12, 1.2, P, 5, 4); climb(Q, "C2W", -1985.5, 1.2, P, 4, 3)
climb(Q, "N_wall", 19.5, 8, P, 10, 13); climb(Q, "N_wall", 13.6, 1.6, P, 7, 3); climb(Q, "E_wall", -1981, 6, P, 11, 11); climb(Q, "E_wall", -1975.5, 2.5, P, 5, 3)
drape(Q, "E_fas", -1971, 14, R + .75, 6, 10); drape(Q, "S_fas", 24, 6, R + .75, 7, 8); drape(Q, "S_fas", 13.5, 4, R + .75, 3.5, 4)
climb(Q, "C8S", 25.5, 1.2, P, 10, 5); climb(Q, "C8E", -1960.5, 1.2, P, 9, 5); climb(Q, "C5E", -1985.5, 1.2, P, 8, 4); climb(Q, "C6S", -12, 1.2, P, 4, 3); climb(Q, "C7S", 12, 1.2, P, 3, 2)
drape(Q, "BAL", -6, 4, R + .7, 5, 6); drape(Q, "BAL", 5.5, 5, R + .7, 4, 5); climb(Q, "BC", 0, 1.8, P, 8, 6)
drape(Q, "BRK", -1970, 5, R - .1, 5, 5); drape(Q, "BRK", -1962, 4, R - .1, 4, 4)
climb(Q, "STUB", -1973, 1.2, P, 3, 4); climb(Q, "LAND", -1968, 3, P, 4.5, 5)
drape(Q, "PE", -1984, 7, P + 1.6, 1.5, 7, 4.0); drape(Q, "PE", -1970, 4, P + 1.6, 1.5, 4, 4.0); drape(Q, "PW", -1976, 10, P + 1.6, 1.8, 8, 4.0)
drape(Q, "P2N", -15.5, 6, P + 1.6, 1.5, 5, 4.0); drape(Q, "P3N", 18, 8, P + 1.6, 1.5, 7, 4.0)
for (x, z, r) in ((-34, -1984, 2.6), (-34.4, -1976, 2.2), (-33.6, -1969, 2.2), (-17, -1991.5, 1.5), (-13.4, -1991.5, 1.2), (14, -1991.5, 1.5), (20.5, -1991.5, 1.6)):
    tuft(Q, x, z, r, P + 1.3)
for (x, z, r) in ((-28.6, -1986.8, 1.7), (-27.4, -1974, 1.4), (27.6, -1984, 2.0), (27.4, -1977, 1.6), (21, -1987.2, 1.7), (15, -1987, 1.2), (27.4, -1959, 1.6), (37.5, -1990.5, 2.0),
                  (2.4, -1951.3, 1.1), (-14.6, -1981.5, 1.6), (-38, -1962, 1.6), (38.5, -1973, 1.7)):
    tuft(Q, x, z, r, P)
for g in Q.gs[:-1] + [Q.gs[-1]]:
    print(g.finish())
rest = [o for o in col.objects if o.type == "MESH" and not o.name.startswith(PFX)]
iv = [o for o in col.objects if o.name.startswith(PFX)]
tr = tree_of(rest)
for o in iv:
    print("NOGO", o.name, trim(o, lambda f: nogo(f.calc_center_median())))
    bad = {a for a, b in tree_of([o]).overlap(tr)}
    print("CUT", trim(o, lambda f: f.index in bad))
    print("LOW", trim(o, lambda f: any(Wi(v.co)[1] < (P - .05 if Y.TX0 < Wi(v.co)[0] < Y.TX1 and Y.TZN < Wi(v.co)[2] < Y.TZS else G0) for v in f.verts) if (G0 := Y.G - .1) else False))
for o in iv:                                       # 잎 앞면이 벽 바깥을 보게 (일부 면에서 뒤집혀 나와 뒷면 컬링 때 안 보임)
    if o.name.endswith("Leaves"):
        bm = bmesh.new(); bm.from_mesh(o.data); nf = 0
        for f in bm.faces:
            c = f.calc_center_median(); h = tr.find_nearest(c)
            d = (c - h[0]).normalized() if h[0] is not None and (c - h[0]).length > 1e-3 else Vector((0, 0, 1))
            if f.normal.dot(d) < 0:
                f.normal_flip(); nf += 1
        bm.to_mesh(o.data); bm.free(); print("FLIP", o.name, nf)
# 외톨이 잎 지우기: 가운데끼리 1.5 안으로 이어진 무리가 8장보다 적으면 (NOGO·겹침으로 잘리고 남은 조각)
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

# 이끼: 원판 UV 를 이끼 아틀라스(2×2 칸)로 — 동그란 테두리가 안 보이게
gm = Grower(PFX + "_G", col, 88); made = 0
made = gm.moss_tops(46, r=(1.0, 2.6))
gm.finish()
mo = bpy.data.objects[PFX + "_G_Moss"]; uvl = mo.data.uv_layers[0].data; rr = random.Random(5)
for k in range(0, len(mo.data.polygons), 10):
    th = rr.uniform(0, 6.28); cs, sn = math.cos(th), math.sin(th); cu, cv = rr.choice((.25, .75)), rr.choice((.25, .75)); fl = rr.choice((1, -1))
    for p in mo.data.polygons[k:k + 10] if False else [mo.data.polygons[i] for i in range(k, min(k + 10, len(mo.data.polygons)))]:
        for li in p.loop_indices:
            u, v = uvl[li].uv[0] - .5, (uvl[li].uv[1] - .5) * fl
            uvl[li].uv = (cu + (u * cs - v * sn) * .5, cv + (u * sn + v * cs) * .5)
print("MOSS", made, trim(mo, lambda f: nogo(f.calc_center_median()) or not (P - .1 < Wi(f.calc_center_median())[1])))
print("STATS", ivy_stats())
print("OVERLAP", len(tree_of(iv).overlap(tr)))
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Observatory_IvyCH.fbx", r"D:\god\exports\Observatory_IvyCH_centers.json")[:400])
if "prev" in ARGS:
    _preview(ARGS[ARGS.index("prev") + 1])
