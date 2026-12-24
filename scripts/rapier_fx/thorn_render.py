# 서리날개 2번 스킬의 얼음 가시 결정 네 가지를 진짜 유리로 구움 (창 없는 Blender).
#   /d/Programs/Blender/blender.exe -b --factory-startup --python scripts/rapier_fx/thorn_render.py   → exports/rapier_fx/thorn/raw_0~3.png (세로 = 뿌리(아래) → 끝(위))
#   그 다음 python scripts/rapier_fx/thorn_tex.py   → exports/rapier_fx/game/fx_thorn0~1.png (한 장에 두 가지)
import bpy, bmesh, math, os, random
from mathutils import Vector
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "rapier_fx", "thorn")); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 160; sc.cycles.use_denoising = False
try: sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_denoising = True
except Exception as e: print("denoise", e)
sc.cycles.max_bounces = 16; sc.cycles.transmission_bounces = 14; sc.cycles.caustics_refractive = True
sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 256, 1024; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"
# 둘레: 위·왼쪽은 창백하고 아래·오른쪽은 깊은 남색 → 면마다 다른 하늘이 비쳐 결정이 또렷해짐
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND")
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); wv = n.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 2.1; wv.inputs["Detail"].default_value = 1.; cr = n.new("ShaderNodeValToRGB")
l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], wv.inputs["Vector"]); l.new(wv.outputs[0], cr.inputs["Fac"]); l.new(cr.outputs["Color"], bg.inputs["Color"])
e = cr.color_ramp.elements; e[0].position, e[0].color = .36, (.004, .022, .085, 1); e[1].position, e[1].color = .66, (.80, .95, 1., 1)
for p, c in ((.46, (.015, .11, .36, 1)), (.54, (.07, .36, .80, 1))): q = e.new(p); q.color = c
bg.inputs["Strength"].default_value = 1.15
def strip(loc, size, power, col):
    a = bpy.data.lights.new("a", "AREA"); a.shape, a.size, a.size_y, a.energy, a.color = "RECTANGLE", size[0], size[1], power, col; o = bpy.data.objects.new("a", a); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
strip((-5, -4, 6), (.7, 11), 900, (.86, .95, 1)); strip((5, -2, 4), (.35, 10), 420, (.35, .66, 1)); strip((1.5, 6, 7), (2, 9), 700, (.55, .8, 1))

def glass():
    m = bpy.data.materials.new("ice"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); I = p.inputs
    I["Base Color"].default_value = (.72, .90, 1, 1); I["Roughness"].default_value = .035; I["IOR"].default_value = 1.31; I["Transmission Weight"].default_value = 1
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL"); ab = n.new("ShaderNodeVolumeAbsorption"); ab.inputs["Color"].default_value = (.22, .60, 1, 1); ab.inputs["Density"].default_value = 1.5; l.new(ab.outputs[0], out.inputs["Volume"])
    no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 5; no.inputs["Detail"].default_value = 5; b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .10; b.inputs["Distance"].default_value = .05; l.new(no.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], I["Normal"]); return m
def frost():                                                          # 속의 금: 창백하게 비치는 얇은 면
    m = bpy.data.materials.new("vein"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; out = next(x for x in n if x.type == "OUTPUT_MATERIAL"); em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.70, .90, 1, 1); em.inputs["Strength"].default_value = 1.25; tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 7; no.inputs["Detail"].default_value = 6; r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .52, .72
    l.new(no.outputs[0], r.inputs["Fac"]); l.new(r.outputs["Color"], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs["Surface"]); return m
ICE, VEIN = glass(), frost(); LEN, W = 10., 1.0

def crystal(seed):                                                     # 여섯모 결정: 뿌리는 좁고 1/4 쯤에서 가장 굵다가 바늘처럼 가늘어짐. 모서리마다 끝나는 높이가 달라 면이 어긋남
    r = random.Random(seed); K = 6; ph = r.random() * 6.28; rad = [r.uniform(.62, 1.12) for _ in range(K)]; ang = [ph + (i + r.uniform(-.22, .22)) / K * 6.283 for i in range(K)]; bend = r.uniform(-.16, .16); tip = Vector((bend * 1.1, r.uniform(-.1, .1), LEN)); H = [0, .9, 2.4, 5.2, 7.9]; S = [.34, .78, 1., .60, .27]
    bm = bmesh.new(); R = []
    for j, (h, s) in enumerate(zip(H, S)): R.append([bm.verts.new((math.cos(a) * q * s * W * .5 + bend * (h / LEN) ** 2, math.sin(a) * q * s * W * .5, h + (r.uniform(-.55, .55) if 0 < j else 0))) for a, q in zip(ang, rad)])
    t = bm.verts.new(tip); b0 = bm.verts.new((0, 0, -.35))
    for A, B in zip(R, R[1:]):
        for i in range(K): bm.faces.new((A[i], A[(i + 1) % K], B[(i + 1) % K], B[i]))
    for i in range(K): bm.faces.new((R[-1][i], R[-1][(i + 1) % K], t)); bm.faces.new((R[0][(i + 1) % K], R[0][i], b0))
    bmesh.ops.connect_verts_concave(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); me.materials.append(ICE); o = bpy.data.objects.new("c", me); sc.collection.objects.link(o); bv = o.modifiers.new("b", "BEVEL"); bv.width = .014; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(9); L = [o]
    for _ in range(7):                                               # 속의 금
        h = r.uniform(.8, 7.2); s = float(max(0, 1 - h / LEN)) * W * .30; a = r.random() * 6.28; v = [(math.cos(a) * s * x, math.sin(a) * s * x, h + z) for x, z in ((-1, -.1), (.2, -.5), (1, .25), (-.1, .7))]; v = [(x + r.uniform(-.04, .04), y, z) for x, y, z in v]; me = bpy.data.meshes.new("v"); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.materials.append(VEIN); q = bpy.data.objects.new("v", me); sc.collection.objects.link(q); L.append(q)
    return L
cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = LEN * 1.04 + .4; co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); co.location = (0, -20, LEN / 2 - .15); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co
sc.render.pixel_aspect_x = 1.
for k, seed in enumerate((3, 11, 24, 37)):
    L = crystal(seed); mp.inputs["Location"].default_value = (k * 1.7, k * .6, 0); sc.render.filepath = os.path.join(OUT, f"raw_{k}.png"); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in L]; print("SHOT", k, flush=True)
