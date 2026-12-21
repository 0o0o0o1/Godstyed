# Town2 바닥 낡음 조각 합치기 (바닥 통일 4단계 다듬기 2): 투명 MeshPart 5,160개 → 묶음별 합친 메시 FBX 하나.
#   timeout 300 /d/blender.exe -b --factory-startup --python scripts/floor_wear_merge.py
#   입력: exports/floor_wear_pieces.txt  (Studio 에서 꺼낸 조각 한 줄 = 아틀라스 칸 종류 R G B + 네 모서리 월드 좌표 ×4,
#         모서리 순서 = 조각 로컬 (+X,−Z)(−X,−Z)(−X,+Z)(+X,+Z) = 판 메시 UV (u0,v0)(u1,v0)(u1,v1)(u0,v1), floor_wear_quads.py 와 같음)
#   출력: exports/FloorWearMerged.fbx (+ exports/FloorWearMerged.json = 이름 → Roblox 가운데 좌표·SA 색·조각 수)
#   올리기: python scripts/upload_models.py exports/FloorWearMerged.fbx → Studio 에서 town2_floor_wear_merge.lua
# 묶음 = 아틀라스(wearf·wearg·tarc) × SA 색 × 구역 격자 3×3. SA 색: 흰색(wearf·wearg 전부)·타르·땜질은 한 색,
#   밝은 먼지·연석 모래(조각마다 0.5~0.95 밝기)는 밝기 8단계로 나눠 단계 평균색 (단계 폭 ≈ 0.06, 어긋남 ±3%).
# 메시 안 삼각형 순서 = 배치 스크립트의 LAYER 순 (아래 깔리는 것 먼저 그림).
import bpy, bmesh, os, json, math

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "exports", "floor_wear_pieces.txt")
OUT = os.path.join(ROOT, "exports", "FloorWearMerged.fbx")
LAYER = {"pale": 1, "broad": 0, "grime": 1, "sand": 1, "dust": 2, "puddle": 2, "oil": 3, "tire": 3, "tar": 3, "patch": 2, "moss": 3, "debris": 4}
GX, GZ = (-881.0, 903.0), (-2179.0, -779.0)   # 조각 가운데 범위 (x −880..902, z −2178..−780)
NG = 3
NB, B0, B1 = 8, 0.49, 0.96                     # 밝은 것 밝기 단계
E = 0.5 / 1024

pieces = []
for ln in open(SRC, encoding="utf-8"):
    f = ln.split()
    if len(f) != 18 or f[0] not in ("wearf", "wearg", "tarc"):
        continue
    col = tuple(float(v) for v in f[3:6])
    pts = [tuple(float(v) for v in f[6 + 3 * i: 9 + 3 * i]) for i in range(4)]
    pieces.append(dict(atlas=f[0], cell=int(f[1]), kind=f[2], col=col, pts=pts, idx=len(pieces)))
print("PIECES", len(pieces))


def cbucket(p):
    c = p["col"]
    if c == (1.0, 1.0, 1.0):
        return "w"
    if p["kind"] in ("tar", "patch"):
        return p["kind"]
    b = min(NB - 1, max(0, int((c[0] - B0) / (B1 - B0) * NB)))
    return "b%d" % b


groups = {}
for p in pieces:
    cx = sum(q[0] for q in p["pts"]) / 4
    cz = sum(q[2] for q in p["pts"]) / 4
    gx = min(NG - 1, max(0, int((cx - GX[0]) / (GX[1] - GX[0]) * NG)))
    gz = min(NG - 1, max(0, int((cz - GZ[0]) / (GZ[1] - GZ[0]) * NG)))
    key = "FWM_%s_%s_%d%d" % (p["atlas"], cbucket(p), gx, gz)
    groups.setdefault(key, []).append(p)

bpy.ops.wm.read_factory_settings(use_empty=True)
info, objs, flips = {}, [], 0
for name in sorted(groups):
    ps = sorted(groups[name], key=lambda p: (LAYER.get(p["kind"], 2), p["idx"]))
    allp = [q for p in ps for q in p["pts"]]
    lo = [min(q[i] for q in allp) for i in range(3)]
    hi = [max(q[i] for q in allp) for i in range(3)]
    ctr = [(lo[i] + hi[i]) / 2 for i in range(3)]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for p in ps:
        k = p["cell"]
        c, r = k % 4, k // 4
        u0, u1 = c / 4 + E, (c + 1) / 4 - E
        v0, v1 = 1 - (r + 1) / 4 + E, 1 - r / 4 - E
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        # Roblox (X,Y,Z) → Blender (−X, Z, Y), 묶음 가운데 원점
        bp = [(-(q[0] - ctr[0]), q[2] - ctr[2], q[1] - ctr[1]) for q in p["pts"]]
        a, b, d = bp[0], bp[1], bp[3]
        nz = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
        order = [0, 1, 2, 3]
        if nz < 0:   # 뒤집힌 CFrame → 면이 아래를 보지 않게 순서 뒤집음 (UV 는 꼭짓점에 붙은 그대로)
            order = [0, 3, 2, 1]; flips += 1
        vs = [bm.verts.new(bp[i]) for i in order]
        fc = bm.faces.new(vs)
        for lp, i in zip(fc.loops, order):
            lp[uvl].uv = uvs[i]
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    objs.append(ob)
    cols = [p["col"] for p in ps]
    info[name] = dict(center=ctr, size=[hi[i] - lo[i] for i in range(3)], n=len(ps), atlas=ps[0]["atlas"],
                      color=[round(sum(c[i] for c in cols) / len(cols), 4) for i in range(3)],
                      colspread=round(max(c[0] for c in cols) - min(c[0] for c in cols), 4), tris=2 * len(ps))
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
wanted = dict(filepath=OUT, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
              axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
              mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
valid = {p.identifier for p in bpy.ops.export_scene.fbx.get_rna_type().properties}
bpy.ops.export_scene.fbx(**{k: v for k, v in wanted.items() if k in valid})
json.dump(info, open(OUT.replace(".fbx", ".json"), "w", encoding="utf-8"), indent=1)
print("EXPORTED", OUT, "meshes", len(objs), "flips", flips, "maxtris", max(v["tris"] for v in info.values()),
      "maxsize", [round(max(v["size"][i] for v in info.values())) for i in range(3)],
      "maxspread_b", max(v["colspread"] for k, v in info.items() if "_b" in k))
