# 겹침·떠 있음 검사 (city.py ... full check). 면끼리 실제로 만나는지 BVH 로 봄
from mathutils.bvhtree import BVHTree
T1 = time.time(); bpy.context.view_layer.update()


def bvh(objs):
    V, F = [], []
    for o in objs:
        n = len(V); m = np.array(o.matrix_world); co = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        V.extend(co.tolist()); F.extend([[i + n for i in p.vertices] for p in o.data.polygons])
    return np.array(V), BVHTree.FromPolygons(V, F)


it = [(l, k, *bvh(o)) for l, k, o in ITEMS if o]
for o in coll("Props").objects:                 # 잔해 더미
    if o.name.startswith("K_WR_Heap"):
        it.append(("잔해 %.0f %.0f" % (o.matrix_world.translation.x, o.matrix_world.translation.y), "잔해", *bvh([o])))
big = [(c.name, "건물", *bvh([o for o in c.objects if "Leaves" not in o.name])) for c in bpy.data.collections if c.name.startswith("Bld_") or c.name == "Overpass"]
tw = {}
for o in coll("Towers").objects:
    tw.setdefault(o.name.split("_")[1], []).append(o)
big += [(n, "건물", *bvh([o for o in os_ if "leaf" not in o.name])) for n, os_ in tw.items()]
al = it + big; bad = 0
for i in range(len(al)):
    for j in range(i + 1, len(al)):
        A, B = al[i], al[j]
        if (A[2].min(0) > B[2].max(0)).any() or (B[2].min(0) > A[2].max(0)).any():
            continue
        n = len(A[3].overlap(B[3]))
        if n:
            bad += 1; print("겹침", A[0], "|", B[0], n, flush=True)
for l, k, v, _ in it:
    z = v[:, 2].min(); low = v[v[:, 2] < z + 0.4]; g_ = 0.5 if abs(np.median(low[:, 0])) > 28.2 and all(not (a < np.median(low[:, 1]) < b) for a, b in CROSS) else 0.0
    if not -1.2 < z - g_ < 0.12:
        print("높이", l, round(float(z), 2), "바닥", g_, flush=True)
print("검사 물건", len(it), "건물", len(big), "겹침", bad, round(time.time() - T1, 1), "초", flush=True)
# 화면 이음새(가운데 세로줄, x 1024) 가까이에 가로등·신호등 기둥이 있는지
from bpy_extras.object_utils import world_to_camera_view as wv
for l, k, v, _ in it:
    if k in ("가로등", "신호등"):
        a = wv(sc, co, Vector(v[v[:, 2].argmin()].tolist())); print("기둥", l, "가로 자리", round(a.x * 2048), flush=True) if abs(a.x - .5) < 0.03 and a.z > 0 else None
