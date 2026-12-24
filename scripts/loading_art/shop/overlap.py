# 겹침·떠 있음 검사: scene.py 를 그림 없이(폭 0) 세운 뒤 소품끼리·소품과 건물이 파고든 것, 바닥에서 뜬 것을 셈
#   D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python scripts/loading_art/shop/overlap.py
import sys
src = open(r"D:\god\scripts\loading_art\shop\scene.py", encoding="utf-8").read().split("# ---------- 빛 ----------")[0]
sys.argv = ["x", "--", "64", "32", "1", "chk", "full"]; exec(src)
from mathutils.bvhtree import BVHTree
SKIP = ("RP_", "RD_", "RG_", "Sap_", "_Dust")      # 바닥에 붙인 판·풀은 뺌
bpy.context.view_layer.update(); T = {}; 
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("K_") or any(s in o.name for s in SKIP):
        continue
    if (o.matrix_world.translation - V((17, -74, 4))).length > 190:
        continue
    vs = [o.matrix_world @ v.co for v in o.data.vertices]; T[o] = (BVHTree.FromPolygons(vs, [p.vertices for p in o.data.polygons]), [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)])
key = lambda o: tuple(round(x, 2) for x in o.matrix_world.translation)      # 같은 원점 = 한 물건
G = {}
for o in T:
    G.setdefault(key(o), []).append(o)
ks = list(G); bad = 0
for i, a in enumerate(ks):
    for b in ks[i + 1:]:
        n = 0
        for p in G[a]:
            for q in G[b]:
                if all(T[p][1][k] < T[q][2][k] and T[q][1][k] < T[p][2][k] for k in range(3)):
                    n += len(T[p][0].overlap(T[q][0]))
        if n:
            bad += 1; print("겹침", G[a][0].name, a, "|", G[b][0].name, b, n)
st = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("BD", "HERO")) and "leaf" not in o.name]; S = []
for o in st:
    vs = [o.matrix_world @ v.co for v in o.data.vertices]; S.append((o.name, BVHTree.FromPolygons(vs, [p.vertices for p in o.data.polygons])))
for k in ks:
    for nm, t in S:
        n = sum(len(T[p][0].overlap(t)) for p in G[k])
        if n:
            bad += 1; print("건물에 닿음", G[k][0].name, k, "|", nm, n)
for k in ks:
    z = min(T[p][1][2] for p in G[k]); on = k[1] > -9 and abs(k[0]) > 27; gz = 1.0 if on else 0.0
    if abs(z - gz) > 0.12:
        print("높이", G[k][0].name, k, "밑", round(z, 2), "바닥", gz)
print("검사한 물건", len(ks), "문제", bad)
