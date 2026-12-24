# 건물 원본 하나씩 흰 재질로 찍어 보기 (고르기용). blender -b --python preview_bld.py -- 이름 방위각 [이름 방위각 ...]
import sys, os, math
HERE = r"D:\god\scripts\loading_art\city"
for f in ("base_lib.py", "base_street.py"):
    exec(open(HERE + "\\" + f, encoding="utf-8").read())
import bpy
OUT = os.path.join(EXP, "loading_art_city", "prev"); os.makedirs(OUT, exist_ok=True)
a = sys.argv[sys.argv.index("--") + 1:]
def obj(path):
    V, objs, cur = [], [], None
    for l in open(path, encoding="utf-8"):
        if l.startswith("o "): cur = [l[2:].strip(), []]; objs.append(cur)
        elif l.startswith("v "): V.append(tuple(map(float, l[2:].split())))
        elif l.startswith("f "): cur[1].append([int(i) - 1 for i in l[2:].split()])
    for n, F in objs:
        us = sorted({i for f in F for i in f}); r = {o: k for k, o in enumerate(us)}
        me = bpy.data.meshes.new(n); me.from_pydata([V[i] for i in us], [], [[r[i] for i in f] for f in F]); me.validate()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(n, me))
SRC = {"DS": ("geo/DS.obj", "DS_IvyCH"), "BK": ("geo/BK.obj", "BK_IvyCH"), "FS": ("geo/FS.obj", "FS_IvyCH"), "Office": ("Office", "Office_IvyCH"), "Hosp": ("HospitalMain_Shell4", "HospitalMain_IvyCH"),
       "Steel": ("SteelFrame", "SteelFrame_IvyCH"), "Villa": ("Villa", "Villa_IvyCH"), "Police": ("Police", "Police_IvyCH"), "Parking": ("Parking",), "Clock": (r"zones\Zone_clock",), "Chapel": ("Chapel",)}
COL = {"glass": (.05, .07, .08), "Leaves": (.10, .2, .05), "Stems": (.2, .1, .05), "metal": (.25, .2, .17), "rebar": (.3, .1, .05), "trim": (.55, .53, .5), "band": (.5, .42, .35), "roof": (.3, .3, .3), "dark": (.02, .02, .02), "Moss": (.15, .2, .08), "crane": (.6, .4, .1)}
for n, az in zip(a[::2], a[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ms = {}
    for f in SRC[n]:
        if f.endswith(".obj"): obj(os.path.join(EXP, f))
        else: bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, f + ".fbx"))
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        k = next((k for k in COL if k in o.name), "_"); c = COL.get(k, (.6, .58, .54))
        if k not in ms:
            m = bpy.data.materials.new(k); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*c, 1); ms[k] = m
        o.data.materials.clear(); o.data.materials.append(ms[k])
        if "Leaves" in o.name or "Moss" in o.name: continue
        for q in o.bound_box:
            p = o.matrix_world @ Vector(q); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    c, d = (lo + hi) / 2, (hi - lo); R = max(d.x, d.y) * 1.25; t = math.radians(float(az))
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 5000; cam.data.lens = 30
    cam.location = (c.x + R * math.sin(t), c.y - R * math.cos(t), lo.z + d.z * .35); cam.rotation_euler = (Vector((c.x, c.y, lo.z + d.z * .5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(x for x in w.node_tree.nodes if x.type == "BACKGROUND").inputs[0].default_value = (.5, .55, .62, 1)
    l = bpy.data.lights.new("s", "SUN"); l.energy = 3; lo_ = bpy.data.objects.new("s", l); sc.collection.objects.link(lo_); lo_.rotation_euler = (math.radians(50), 0, t + .6)
    r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = 12; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 640, 420; r.filepath = os.path.join(OUT, "%s_%s.png" % (n, az)); bpy.ops.render.render(write_still=True)
    print("@", n, az, [round(x) for x in lo], [round(x) for x in hi])
