# 버스 차고지(0-18) 덩굴 — 시청 결 (hospital_ivy_ch.py 의 configure → grow_site_ch, 2026-12-09)
# 실행: D:\blender.exe -b --factory-startup --python scripts/busdepot_ivy_ch.py
# 결과: exports/BusDepot_IvyCH.fbx · BusDepot_IvyCH_centers.json (BD 로컬, MeshPart CFrame = CFrame.new(220, 24.5, −306) * CFrame.new(가운데))
# 두 번 키움: 차고(BusDepotGar, x 110..331 · z −330..−282, 지붕 꼭대기 39.5) / 사무동(BusDepotOff, x 331..371 · z −330..−290, 지붕 51).
# 트인 차고라 WALL_TOL 로 면 선에서 깊은 점(기둥 사이로 들어간 곳·허리벽 위 트인 곳)은 버림 → 기둥·허리벽·보 끝·사무동 벽에만 붙음.
# NOGO 는 월드 상자로 (차고·사무동 안, 버스 출입구 앞 경사로·반쯤 나온 버스, 뒷문 2, 사무동 북문, 바깥 철계단, 다리, 연석 너머 땅).
# Blender = (−(x−220), z+306, y−24.5) — busdepot_build.py 의 BD 와 같음.
import sys, bpy, bmesh, math, random, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

exec(open(r"D:\god\scripts\busdepot_build.py", encoding="utf-8").read(), globals())
SPLIT = False
print("BUILD", str(build_busdepot(18))[:160])
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())

OXW, OYW, OZW = 220.0, 24.5, -306.0


def Wi(v):                                   # Blender → 월드
    return (OXW - v.x, v.z + OYW, v.y + OZW)


# 월드 상자 (x0, x1, y0, y1, z0, z1)
NOGO_W = [
    (110.9, 330.1, 25.0, 39.3, -329.1, -282.9),   # 차고 안 (지붕 밑)
    (331.9, 370.1, 24.0, 52.0, -329.1, -290.9),   # 사무동 안
    (330.0, 332.5, 24.0, 52.0, -290.5, -281.0),   # 차고↔사무동 틈 (남쪽 끝)
    (207.0, 233.0, 23.0, 41.0, -345.0, -327.0),   # 무너진 지붕판 경사로 (버스 출입구 앞)
    (288.0, 314.0, 23.0, 38.0, -348.0, -326.0),   # 칸 300 반쯤 나온 버스
    (156.0, 166.0, 23.0, 33.0, -283.0, -275.5),   # 남쪽 뒷문 (x 158..164)
    (260.0, 270.0, 23.0, 33.0, -283.0, -275.5),   # 남쪽 뒷문 (x 262..268)
    (343.0, 353.0, 23.0, 36.0, -337.0, -329.0),   # 사무동 북문
    (370.3, 380.0, 23.0, 53.0, -333.0, -282.0),   # 바깥 철계단 + 2층 동문
    (265.0, 283.0, 23.0, 42.0, -284.0, -258.0),   # 다리·비계 받침
    (60.0, 420.0, 23.0, 26.5, -400.0, -335.3),    # 연석 너머 (도로) 땅 — 덤불·이끼 안 둠
]


def nogo(v):                                 # hospital_ivy_ch 의 nogo 를 덮어씀 (leaf_ch·_tube·cut_nogo 가 부름)
    x, y, z = Wi(v)
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO_W)


col = bpy.data.collections["BusDepot"]
SITES = [
    # pfx, W, D, cx, cz, H, bands, seed, f
    ("BusDepotGar", 221.0, 48.0, 110.0, 24.0, 15.0, [7.0], 1801, None),
    ("BusDepotOff", 40.0, 40.0, -111.0, 16.0, 26.5, [15.0], 1802, None),
]
LPS_SCALE = 0.7
for pfx, Wd, Dd, cx, cz, H, bands, seed, f in SITES:
    configure("BusDepot", pfx, Wd, Dd, cx, cz, 0.0, (), None, 8.0, True, door_tol=1.6, wall_tol=1.6)
    globals()["nogo"] = nogo                 # configure 가 NOGO 를 비우지만 nogo() 는 월드 상자를 씀
    print("GROW", pfx, grow_site_ch(H, bands, seed, f=f))
PFXS = tuple(s[0] for s in SITES)


def _ivy(o):
    return o.name.startswith(PFXS)


def _btree(objs):
    vs, ps = [], []
    for ob in objs:
        b = len(vs); vs += [(ob.matrix_world @ v.co).copy() for v in ob.data.vertices]
        ps += [[b + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


def _rest():
    return [o for o in col.objects if o.type == 'MESH' and not _ivy(o)]


def _del_faces(o, pred):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bad = [fc for fc in bm.faces if pred(fc)]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    n = len(bm.faces); bm.to_mesh(o.data); bm.free()
    return len(bad), n


def cut_nogo_all():
    return ", ".join("%s -%d" % (o.name, _del_faces(o, lambda fc: nogo(fc.calc_center_median()))[0])
                     for o in col.objects if _ivy(o))


def cut_overlaps():
    t_rest = _btree(_rest()); rep = []
    for o in [o for o in col.objects if _ivy(o)]:
        bad = {a for a, b in _btree([o]).overlap(t_rest)}
        rep.append("%s -%d" % (o.name, _del_faces(o, lambda fc: fc.index in bad)[0]))
    return ", ".join(rep)


def cut_below_ground(tol=0.15):
    return ", ".join("%s -%d" % (o.name, _del_faces(o, lambda fc: any(Wi(v.co)[1] < OYW - tol for v in fc.verts))[0])
                     for o in col.objects if _ivy(o))


def prune_bare_stems(keep=1.3):
    pts = [o.matrix_world @ p.center for o in col.objects if _ivy(o) and o.name.endswith("_IvyLeaves") for p in o.data.polygons]
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    return ", ".join("%s -%d (left %d)" % ((o.name,) + _del_faces(o, lambda fc: kd.find(fc.calc_center_median())[2] > keep))
                     for o in col.objects if _ivy(o) and o.name.endswith("_IvyStems"))


def stats():
    out = []
    for p in PFXS:
        globals()["PFX"] = p
        out.append("%s: %s" % (p, ivy_stats()))
    return " || ".join(out)


def export_all(path, centers):
    objs = [o for o in col.objects if o.type == 'MESH' and _ivy(o) and len(o.data.polygons) > 0]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        out[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(out, open(centers, "w"), indent=1)
    return "%d meshes %s" % (len(objs), out)


print("CUT", cut_nogo_all())
print("XCUT", cut_overlaps())
print("GCUT", cut_below_ground())
print("PRUNE", prune_bare_stems())
print("STATS", stats())
print("OVERLAP", len(_btree([o for o in col.objects if _ivy(o)]).overlap(_btree(_rest()))))
if "--noexport" not in sys.argv:
    print("EXPORT", export_all(r"D:\god\exports\BusDepot_IvyCH.fbx", r"D:\god\exports\BusDepot_IvyCH_centers.json"))
