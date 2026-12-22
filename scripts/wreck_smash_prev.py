# wreck_smash_build.py 의 prev 단계 (찌그러진 차 16대를 한 장으로)
P = r"D:\god\exports\textures\wreck" + "\\"
def _img(n, col):
    im = bpy.data.images.load(P + n + ".png", check_existing=True)
    im.colorspace_settings.name = "sRGB" if col else "Non-Color"
    return im
def _pm(tag, cfile, pre):
    m = bpy.data.materials.new("SMP_" + tag); m.use_nodes = True; nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for fn, sock, col in ((cfile, "Base Color", True), (pre + "_Roughness", "Roughness", False), (pre + "_Metalness", "Metallic", False)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(fn, col); nt.links.new(t.outputs[0], bs.inputs[sock])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(pre + "_Normal", False)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    return m
sc = bpy.context.scene
for o in sc.objects:
    o.hide_render = True
PAINT = {"Sedan": "Red", "Hatch": "Yellow", "Pickup": "Blue", "Van": "White"}
YAW = {"Front": 40, "Rear": 215, "Side": -60, "Roof": -40}
for i, nm in enumerate(PAINT):
    bm_ = _pm(nm, "Wreck%sRust%s_Color" % (nm, PAINT[nm]), "Wreck%sRust" % nm)
    for j, kd in enumerate(KINDS):
        for o in bpy.data.collections["Wreck_%s_%s" % (nm, kd)].objects:
            o.hide_render = False
            o.matrix_world = Matrix.Translation(((i - 1.5) * 33, (1.5 - j) * 30, 0)) @ Matrix.Rotation(math.radians(YAW[kd] - 90), 4, "Z")
            if o.name.endswith("_Body"):
                o.data.materials.clear(); o.data.materials.append(bm_)
            elif not o.data.materials:
                o.data.materials.append(prev_mat(o.name.split("_")[-1]))
me = bpy.data.meshes.new("SM_G"); me.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
g = bpy.data.objects.new("SM_G", me); sc.collection.objects.link(g); gm = bpy.data.materials.new("SM_G"); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.16, 0.155, 0.15, 1); me.materials.append(gm)
sun = bpy.data.objects.new("SM_S", bpy.data.lights.new("SM_S", "SUN")); sun.data.energy = 3.2; sun.data.angle = 0.03; sun.rotation_euler = (0.8, 0.25, 0.5); sc.collection.objects.link(sun)
w = bpy.data.worlds.new("SM_W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.56, 0.65, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7; sc.world = w
cam = bpy.data.objects.new("SM_C", bpy.data.cameras.new("SM_C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
cam.location = (0, -150, 95); cam.rotation_euler = (Vector((0, -6, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x = 1900; sc.render.resolution_y = 1350; sc.render.resolution_percentage = 100
sc.render.filepath = os.path.join(os.getcwd(), "smash.png"); sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True); print("PREV", sc.render.filepath)
