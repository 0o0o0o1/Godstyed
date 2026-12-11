# ⑦-4 Kit6 닳은 페인트: road_paint_build.py 의 kit6_pieces.json 으로 얇은 판 메시(칸마다 1개) + FBX.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_paint_blender.py
# 판: 원점 = 칸 가운데, 크기 w×h 스터드, Blender +y = 아틀라스 위쪽 = Roblox 지역 +Z (FBX -Z forward, Y up → Roblox X = −x, Z = +y).
import bpy, json

OUT = "D:/god/exports/roadpaint/"
meta = json.load(open(OUT + "kit6_pieces.json", encoding="utf-8"))
A = meta["atlas_stud"]

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new("RP_Plain")
obs = []
for p in meta["pieces"]:
    w, h = p["w"], p["h"]
    me = bpy.data.meshes.new(p["name"])
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    u0, u1 = p["x"] / A, (p["x"] + w) / A
    v1, v0 = 1 - p["y"] / A, 1 - (p["y"] + h) / A
    for li, (u, v) in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        uv.data[li].uv = (u, v)
    me.materials.append(mat)
    ob = bpy.data.objects.new(p["name"], me)
    bpy.context.scene.collection.objects.link(ob)
    ob.select_set(True)
    obs.append(ob)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.export_scene.fbx(filepath=OUT + "RoadPaint_Kit6.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                         apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                         use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                         bake_anim=False, path_mode="AUTO", embed_textures=False)
print("EXP", len(obs))
