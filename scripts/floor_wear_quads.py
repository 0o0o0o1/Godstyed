# Town2 바닥 낡음 조각 (바닥 통일 4단계) 판 메시: 아틀라스 칸마다 1 × 1 판 하나 (UV = 그 칸) → FBX 하나.
#   timeout 150 /d/blender.exe -b --factory-startup --python scripts/floor_wear_quads.py
#   올리기: python scripts/upload_models.py exports/FloorWearQuads.fbx   (→ texture_ids.json "_models" FloorWearQuads)
# 이름 FW_<아틀라스>_<칸> (wearf·wearg = 주차 빌딩 그림, tarc = floor_wear_textures.py). 가운데 원점, 면 위(+Z) = Roblox +Y.
# Roblox 로컬: 이미지 가로(u) = ±X 축, 이미지 아래(v=0) = −Z 쪽 (Blender (x,y,z) → Roblox (−x, z, y)).
# 칸 가장자리는 반 텍셀 안으로 (옆 칸 번짐 막기). 크기·방향·위치는 Studio 배치 스크립트 town2_floor_wear.lua 가 정함.
import bpy, os, bmesh

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports")
bpy.ops.wm.read_factory_settings(use_empty=True)
e = 0.5 / 1024
objs = []
for atlas in ("wearf", "wearg", "tarc"):
    for k in range(16):
        c, r = k % 4, k // 4
        u0, u1 = c / 4 + e, (c + 1) / 4 - e
        v0, v1 = 1 - (r + 1) / 4 + e, 1 - r / 4 - e
        me = bpy.data.meshes.new("FW_%s_%d" % (atlas, k))
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in ((-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0))]
        f = bm.faces.new(vs)
        uv = bm.loops.layers.uv.new("UVMap")
        for lp, t in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            lp[uv].uv = t
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (len(objs) % 8 * 2.0, len(objs) // 8 * 2.0, 0)   # 겹치지 않게 늘어놓음 (Studio 에서 자리는 다시 정함)
        objs.append(ob)
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
path = os.path.join(OUT, "FloorWearQuads.fbx")
wanted = dict(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
              axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
              mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
valid = {p.identifier for p in bpy.ops.export_scene.fbx.get_rna_type().properties}
bpy.ops.export_scene.fbx(**{k: v for k, v in wanted.items() if k in valid})
print("EXPORTED", path, len(objs))
