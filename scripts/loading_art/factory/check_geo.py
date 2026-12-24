# 새로 놓은 것 검사 (scene.py 에 check=1 을 주면 렌더 대신 불러 씀, 뺄 풀을 뺀 뒤 상태를 봄; check=save 는 안 빼고 보고 목록을 새로 적음): 일꾼이 땅에 섰는지·맵 물건과 겹치는지, 풀·폐차가 뜨거나 물건 속에 들었는지
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()


def tree(obs):
    v, f = [], []
    for o in obs:
        n = len(v); M = o.matrix_world; v.extend([M @ a.co for a in o.data.vertices]); f.extend([tuple(n + i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(v, f), v


near = [o for o in coll("World").objects if o.name.startswith("b_") or 0 < (o.matrix_world @ Vector(o.bound_box[0])).length < 420]
W, _ = tree(near); print("검사할 맵 물체", len(near), flush=True)
mo = {}
for o in coll("Mon").objects:
    x, y = o.matrix_world.translation.xy; k = min(range(len(MONS)), key=lambda i: (MONS[i][0] - x) ** 2 + (MONS[i][1] - y) ** 2); mo.setdefault(k, []).append(o)
trees = {}
for k, obs in mo.items():
    t, v = tree(obs); trees[k] = t; lo = min(a.z for a in v); hits = [i for a, i in t.overlap(W)]; g = W.ray_cast(Vector((*MONS[k], 1.2)), Vector((0, 0, -1)))
    print("일꾼", k, "발바닥", round(lo, 2), "땅", round(g[0].z, 2) if g[0] else None, "키", round(max(a.z for a in v) - lo, 1), "맵과 닿은 면", len(hits), "화면", scr(Vector((*MONS[k], lo))), scr(Vector((*MONS[k], max(a.z for a in v)))), flush=True)
print("일꾼끼리 겹침", [(a, b, len(trees[a].overlap(trees[b]))) for a in trees for b in trees if a < b and trees[a].overlap(trees[b])])
fl = inn = n = 0; bad = []
RG = [o for o in coll("Props").objects if "RG_" in o.name]; ix = []
for q_, o in enumerate(RG):
    p = o.matrix_world.translation; n += 1; g = W.ray_cast(Vector((p.x, p.y, 1.6)), Vector((0, 0, -1)))
    if not g[0] or abs(g[0].z - p.z) > 0.22:
        fl += 1; bad.append(o); ix.append(q_)
print("풀", n, "떠 있거나 물건 속", fl, [round(o.matrix_world.translation.length) for o in bad][:20])
if OPT["check"] == "save":                       # 뺄 풀 번호를 적어 두면 props.py 가 다음 렌더에서 뺌 (카메라·씨앗을 바꾸면 다시)
    json.dump(ix, open(os.path.join(HERE, "grass_skip.json"), "w"))
car = [o for o in coll("Props").objects if "Wreck" in o.name and "Body" in o.name]; print("폐차", len(car), [(round(o.matrix_world.translation.length), round(min((o.matrix_world @ a.co).z for a in o.data.vertices), 1)) for o in car])
