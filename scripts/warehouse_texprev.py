# 물류 창고 메시에 텍스처를 입힌 미리보기 (EEVEE). 메시·FBX 는 안 건드림.
#   D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/warehouse_texprev.py -- <그림 폴더>      (VIEW=1_se,2_ne 로 골라 찍기)
# warehouse_build.py 를 불러 짓고 → warehouse_mats.py 표대로 exports/textures/warehouse (낡음 조각은 parking) 를 붙임.
import sys, os, math
sys.path.insert(0, r"D:\god\scripts")
exec(open(r"D:\god\scripts\warehouse_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0], globals())
import warehouse_mats as WM
from progress import Progress
TEX = r"D:\god\exports\textures"
VIEWS.update({"15_front": ((-640, 40, -1735), (-640, 40, -1776)), "16_wallclose": ((-625, 38, -1752), (-618, 41, -1776)), "17_roofclose": ((-640, 72, -1770), (-628, 52, -1800)), "18_core": ((-646, 34, -1822), (-661, 34, -1838)),
              "19_boxes": ((-620, 33, -1806), (-609, 33, -1818)), "20_lino": ((-664, 46, -1832), (-676, 40, -1850)), "21_sign": ((-652, 46, -1752), (-652, 46.5, -1776)), "22_truck": ((-560, 33, -1735), (-575, 33, -1760))})


def img(key, ch):
    grp, k = key.split(":") if ":" in key else ("Warehouse", key); p = os.path.join(TEX, grp.lower(), "%s_%s.png" % (k, ch)); im = bpy.data.images.load(p, check_existing=True)
    if ch != "Color":
        im.colorspace_settings.name = "Non-Color"
    return im


def skin(m, k):
    m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L = nt.links.new; T = lambda c: [(v / 255) ** 2.2 for v in c]
    if k in WM.PLAIN:
        b.inputs["Base Color"].default_value = (*T(WM.PLAIN[k][1]), 1); b.inputs["Roughness"].default_value = .9; return
    c, n, r, me, tint = WM.SA[k]
    def tx(key, ch):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(key, ch); return t
    t = tx(c, "Color"); mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = T(tint); L(t.outputs[0], mu.inputs[0]); L(mu.outputs[0], b.inputs["Base Color"])
    if k in WM.ALPHA:
        L(t.outputs[1], b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    b.inputs["Roughness"].default_value = .8 if k != "glass" else .35
    if r:
        L(tx(r, "Roughness").outputs[0], b.inputs["Roughness"])
    if me:
        L(tx(me, "Metalness").outputs[0], b.inputs["Metallic"])
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); L(tx(n, "Normal").outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])


def shoot(folder):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name in ("Cube", "Light", "Camera")]:
        bpy.data.objects.remove(o)
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.eevee.taa_render_samples = int(os.environ.get("SMP", "6")); sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1200, 700
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.60, .66, .72, 1); bg.inputs[1].default_value = .75
    s = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); s.data.energy = 3.0; s.data.angle = .02; s.data.color = (1, .93, .82); s.rotation_euler = (math.radians(48), 0, math.radians(152)); sc.collection.objects.link(s)
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 24; cam.data.clip_end = 2000
    B = lambda p: Vector((-(p[0] - ORG[0]), p[2] - ORG[2], p[1] - ORG[1])); only = os.environ.get("VIEW"); vs = [(k, v) for k, v in VIEWS.items() if not only or k in only.split(",")]
    with Progress("창고 미리보기 찍기", total=len(vs)) as p:
        for k, (a, b) in vs:
            p.now(k); cam.location = B(a); cam.rotation_euler = (B(b) - B(a)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(folder, k + ".png"); bpy.ops.render.render(write_still=True); p.step(); print("찍음", k, flush=True)


print(build()); print(wear(bpy.data.collections["Warehouse"])); miss = set()
for o in bpy.data.collections["Warehouse"].objects:
    k = o.name.rsplit("_", 1)[-1]
    if k not in WM.SA and k not in WM.PLAIN:
        miss.add(k); continue
    skin(o.data.materials[0], k) if not o.data.materials[0].get("done") else None; o.data.materials[0]["done"] = 1
print("표에 없는 재질:", miss or "없음", flush=True)
shoot(sys.argv[sys.argv.index("--") + 1])
