# ⑦-2c Kit4: 스캔 균열 아틀라스(road_damage_scan_build.py 결과)로 얇은 판 메시 11개 + FBX + 눈높이 미리보기.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_scan_blender.py -- all|export|prev
# 판: 원점 = 조각 가운데, 크기 w×h 스터드, Blender +y = 이미지 위쪽 = Roblox 지역 +Z (Kit3 와 같은 내보내기 설정).
import bpy, json, math, sys
OUT = "D:/god/exports/roaddmg/scan/"
meta = json.load(open(OUT + "kit4_pieces.json"))
A = meta["atlas_stud"]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def quad(p):
    w, h = p["w"], p["h"]
    me = bpy.data.meshes.new(p["name"])
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    u0, u1 = p["x"] / A, (p["x"] + w) / A
    v1, v0 = 1 - p["y"] / A, 1 - (p["y"] + h) / A
    for li, (u, v) in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        uv.data[li].uv = (u, v)
    ob = bpy.data.objects.new(p["name"], me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def decal_mat():
    m = bpy.data.materials.new("Kit4")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(OUT + n); t.image.colorspace_settings.name = cs
        return t
    c = img("RoadDmg4_Color.png", "sRGB"); nr = img("RoadDmg4_Normal.png", "Non-Color"); r = img("RoadDmg4_Roughness.png", "Non-Color")
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"]); nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def road_mat():
    m = bpy.data.materials.new("Road")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.036, 0.036, 0.039, 1); cr.color_ramp.elements[1].color = (0.06, 0.059, 0.06, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def build():
    clear()
    obs = [quad(p) for p in meta["pieces"]]
    return obs


def do_export():
    obs = build()
    plain = bpy.data.materials.new("RD_Plain")
    for o in obs:
        o.data.materials.append(plain); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "RoadDamage_Kit4.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    print("EXP", len(obs))


def do_prev():
    obs = build()
    dm = decal_mat()
    sc = bpy.context.scene
    # 길 폭 24 (큰길 비슷), 길이 방향 = x. 긴 금은 길 방향, 거북등은 바퀴 자리
    lay = {"RD_ScanL_A": (-4, -4, 0.15), "RD_ScanL_B": (20, 5, -0.1), "RD_ScanG_A": (8, -6, 0.3), "RD_ScanG_D": (32, -3, 0),
           "RD_ScanL_D": (-14, 4, 1.45), "RD_ScanL_E": (40, 6, 0.2), "RD_ScanG_B": (-20, -5, 0.5), "RD_ScanL_C": (55, -6, -0.05)}
    for o in obs:
        if o.name in lay:
            x, y, r = lay[o.name]; o.location = (x, y, 0.004); o.rotation_euler[2] = r; o.data.materials.append(dm)
        else:
            bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(20, 0, 0)); rd = bpy.context.object; rd.scale = (140, 24, 1); bpy.ops.object.transform_apply(scale=True); rd.data.materials.append(road_mat())
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    cam = bpy.data.cameras.new("C"); cam.lens = 30; co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    for nm, loc, rot in [("prev4_eye.png", (-30, -3, 5.2), (82, 0, -90)), ("prev4_eye2.png", (2, -10, 5.2), (78, 0, -60)), ("prev4_topview.png", (20, 0, 60), (0, 0, 0))]:
        co.location = loc; co.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True); print("PREV", nm)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "export"):
        do_export()
    if a[0] in ("all", "prev"):
        do_prev()
