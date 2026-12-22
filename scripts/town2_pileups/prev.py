# 추돌 더미 미리보기: blender -b --python prev.py -- W1,R1 → 스크래치에 pile_<이름>.png (진짜 차 모양 + 페인트)
import bpy, sys, json, math, os
from mathutils import Vector, Matrix
sys.path.insert(0, r"D:\god\scripts\town2_pileups"); from clusters import C
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=r"D:\god\exports\wreck\wreck_smash.blend")
sc = bpy.context.scene; TX = "D:\\god\\exports\\textures\\wreck\\"
for o in list(sc.objects): o.hide_render = True
MAP = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); mats = {}
GND = json.load(open(r"D:\god\exports\pileups\ground.json"))
def mat(t, st, paint):
    k = "Wreck%sBurnt_Color" % t if st == "Burnt" else "Wreck%sRust%s_Color" % (t, paint)
    if k not in mats:
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(TX + k + ".png"); nt.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7; mats[k] = m
    return mats[k]
gm = bpy.data.materials.new("GR"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.1, .1, .105, 1)
sun = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.7, .3, .4); sc.collection.objects.link(sun)
w = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .56, .65, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7; sc.world = w
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 34
sc.render.engine = "CYCLES"; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.render.resolution_x = 1300; sc.render.resolution_y = 620; sc.render.image_settings.file_format = "PNG"; sc.render.use_persistent_data = True
for nm in A[0].split(","):
    c = next(x for x in C if x["name"] == nm); D = json.load(open(r"D:\god\exports\pileups\%s.json" % nm)); tmp = []
    for q in D["cars"]:
        _, t, st = q["kind"].split("_"); R = Matrix([q["R"][0:3], q["R"][3:6], q["R"][6:9]]); Rb = MAP @ R @ MAP.transposed()
        p = Vector((-(q["p"][0] - c["x"]), q["p"][2] - c["z"], q["p"][1] - c["y"])); M = Matrix.Translation(p) @ Rb.to_4x4()
        for o in bpy.data.collections[q["kind"]].objects:
            if o.type != "MESH": continue
            k = o.copy(); k.hide_render = False; k.matrix_world = M; sc.collection.objects.link(k); tmp.append(k)
            if o.name.endswith("_Body"):
                k.material_slots[0].link = "OBJECT"; k.material_slots[0].material = mat(t, st, q["paint"])
    V, F = [], []
    for g in GND[nm]:
        if g[0] not in "BMW": continue
        from mathutils import Quaternion
        Rq = Quaternion((g[7], g[4], g[5], g[6])).to_matrix(); h = [x / 2 for x in g[8:]]; b = len(V)
        if h[1] > 12: continue
        P = [(-1, -1, -1), (1, -1, -1), (-1, -1, 1), (1, -1, 1), (-1, 1, 1), (1, 1, 1)] if g[0] == "W" else [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        fc = [(0, 1, 3, 2), (2, 3, 5, 4), (0, 4, 5, 1), (0, 2, 4), (1, 5, 3)] if g[0] == "W" else [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for a in P:
            s = Rq @ Vector([a[i] * h[i] for i in range(3)]) + Vector(g[1:4]); V.append((-(s.x - c["x"]), s.z - c["z"], s.y - c["y"]))
        F += [[b + i for i in f] for f in fc]
    b = len(V); V += [(-400, -400, -.4), (400, -400, -.4), (400, 400, -.4), (-400, 400, -.4)]; F.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new("g"); me.from_pydata(V, [], F); me.materials.append(gm); g = bpy.data.objects.new("g", me); sc.collection.objects.link(g); tmp.append(g)
    a = math.radians(c["ang"]); d = MAP @ Vector((math.cos(a), 0, math.sin(a))); l = MAP @ Vector((-math.sin(a), 0, math.cos(a)))
    if len(A) > 1: l = -l
    cen = sum((Vector((-(q["p"][0] - c["x"]), q["p"][2] - c["z"], q["p"][1] - c["y"])) for q in D["cars"]), Vector()) / len(D["cars"])
    r = max(40, c["L"] * 1.05); cam.location = cen + l * r * 1.05 + d * r * .35 + Vector((0, 0, r * .62)); cam.rotation_euler = (cen - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(os.getcwd(), "pile_%s.png" % nm); bpy.ops.render.render(write_still=True)
    for o in tmp: bpy.data.objects.remove(o)
    print("PREV", nm, flush=True)
