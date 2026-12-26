# 구운 맵을 입힌 확인 그림: blender -b exports/foreman3/fm3.blend --python scripts/foreman3_preview.py -- front side back eye face   → exports/_preview/fm3t_*.png
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from foreman3_tex import atlas_of, OUT
S = float(os.environ.get("FM_SCALE", 1)); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get("FM_SAMPLES", 24)); sc.cycles.use_denoising = True
sc.render.resolution_x = int(900 * S); sc.render.resolution_y = int(1100 * S)
C = {}
def mat(a):
    if a in C:
        return C[a]
    m = bpy.data.materials.new("PV_" + str(a)); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); C[a] = m
    if a in ("Glass", "Glow"):
        b.inputs["Base Color"].default_value = (0.13, 0.16, 0.16, 1) if a == "Glass" else (1, .3, .04, 1)
        if a == "Glass":
            b.inputs["Alpha"].default_value = 0.5; b.inputs["Roughness"].default_value = 0.2
        else:
            b.inputs["Emission Color"].default_value = (1, .3, .04, 1); b.inputs["Emission Strength"].default_value = 8
        return m
    for ch, inp in (("Color", "Base Color"), ("Roughness", "Roughness"), ("Metalness", "Metallic"), ("Normal", None)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(OUT, "%s_%s.png" % (a, ch))); t.image.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        if inp:
            nt.links.new(t.outputs[0], b.inputs[inp])
        else:
            n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    return m
for o in bpy.data.objects:
    if o.type == 'MESH' and "__" in o.name:
        a = atlas_of(o.name) or o.name.split("__")[1]; o.data.materials.clear()
        if a in ("Glass", "Glow") or os.path.exists(os.path.join(OUT, a + "_Metalness.png")):
            o.data.materials.append(mat(a))
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.34, 0.38, 0.44, 1); bg.inputs[1].default_value = 0.9
sd = bpy.data.lights.new("PSun", 'SUN'); sd.energy = 4.0; sd.angle = 0.05; sd.color = (1, .93, .82); so = bpy.data.objects.new("PSun", sd); sc.collection.objects.link(so)
me = bpy.data.meshes.new("PF"); me.from_pydata([(-60, -60, -3.19), (60, -60, -3.19), (60, 60, -3.19), (-60, 60, -3.19)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("PF", me))
fm = bpy.data.materials.new("PFM"); fm.use_nodes = True; next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.12, .12, .12, 1); me.materials.append(fm)
cam = bpy.data.objects.new("PCam", bpy.data.cameras.new("PCam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24
SH = {"front": ((0, -15, .6), (0, 0, -.12), 50, (3, -5, 6)), "side": ((15, -1.5, .6), (0, 0, -.12), 50, (6, -4, 6)), "back": ((-6, 13.5, 2), (0, 0, -.12), 50, (-5, 5, 6)),
      "eye": ((.9, -7.2, -1.44), (0, 0, 0), 21, (3, -5, 6)), "face": ((.9, -5.6, .1), (.1, -.8, .85), 50, (3, -5, 6)), "right": ((-13, -8, .6), (0, 0, -.12), 50, (-3, -6, 6))}
for v in sys.argv[sys.argv.index("--") + 1:]:
    f, t, l, s = SH[v]; cam.location = f; cam.rotation_euler = (Vector(t) - Vector(f)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l; so.rotation_euler = Vector(s).to_track_quat('Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(HERE, "..", "exports", "_preview", "fm3t_%s.png" % v); bpy.ops.render.render(write_still=True); print("SHOT", v, flush=True)
