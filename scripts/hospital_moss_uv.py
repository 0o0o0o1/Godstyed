# 병원 옥상 이끼 원판 UV → 2×2 이끼 아틀라스 (hospital_textures.py moss()) 로 바꾸기
# 실행: exec(open(r"D:\god\scripts\hospital_moss_uv.py", encoding="utf-8").read())
# 원판 UV = 중심 (0.5,0.5), 반지름 0.44 (map_overgrowth.moss_tops). 원판(연결 덩어리)마다
#   uv' = 칸중심 + 회전(θ)·뒤집기·(uv−0.5)×0.5  → 반지름 0.22, 칸(0.5) 안에 들어감.
# 원판 모양·위치는 그대로 → Studio 에서는 같은 MeshPart 에 ApplyMesh 만 하면 됨.
import bpy, bmesh, math, random, os

SRC = [r"D:\god\exports\HospitalMain.fbx", r"D:\god\exports\HospitalMain_Ivy2.fbx"]
NAMES = ["HospitalMain_A_Moss", "HospitalMain_C_Moss"]
OUT = r"D:\god\exports\HospitalMain_Moss2.fbx"
FBX_EXPORT = dict(use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                  apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                  bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                  mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)


def import_moss():
    """FBX 두 개를 불러와 Moss 객체만 남김."""
    keep = []
    for path in SRC:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=path, axis_forward="-Z", axis_up="Y")
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.name.split(".")[0] in NAMES and o.type == "MESH":
                o.name = o.name.split(".")[0]
                keep.append(o)
            else:
                bpy.data.objects.remove(o, do_unlink=True)
    return keep


def reuv(obj, seed):
    rng = random.Random(seed)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table()
    seen = set(); islands = 0
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        # 연결 덩어리 (점 공유)
        stack = [f0]; isl = []
        seen.add(f0.index)
        while stack:
            f = stack.pop(); isl.append(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g.index not in seen:
                        seen.add(g.index); stack.append(g)
        cx, cy = rng.choice((0.25, 0.75)), rng.choice((0.25, 0.75))
        th = rng.uniform(0, 2 * math.pi); c, s = math.cos(th), math.sin(th)
        fl = rng.choice((1, -1))
        for f in isl:
            for lp in f.loops:
                u, v = lp[uv].uv
                du, dv = (u - 0.5) * 0.5 * fl, (v - 0.5) * 0.5
                lp[uv].uv = (cx + c * du - s * dv, cy + s * du + c * dv)
        islands += 1
    bm.to_mesh(obj.data); bm.free()
    return islands


objs = import_moss()
for i, o in enumerate(objs):
    n = reuv(o, 500 + i)
    us = [l.uv for l in o.data.uv_layers.active.data]
    print(o.name, "원판", n, "삼각형", len(o.data.polygons), "크기", tuple(round(d, 2) for d in o.dimensions),
          "uv 범위", round(min(u[0] for u in us), 3), round(max(u[0] for u in us), 3))
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT, **FBX_EXPORT)
print("내보냄", OUT, os.path.getsize(OUT))
