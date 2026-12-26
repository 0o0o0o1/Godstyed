# The Foreman v3 확인용 그림 + 숫자 검사 (백그라운드 Blender)
# D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python scripts/foreman3_render.py -- [front side back eye smash up siren]
import bpy, sys, os, math, types
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for f in ("monster_kit.py", "foreman3_build.py"):
    exec(open(os.path.join(HERE, f), encoding="utf-8").read())
import anim_kit, foreman_anim as FA
from progress import Progress

want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["front", "side", "back", "eye"]
FINAL = "final" in want
want = [w for w in want if w != "final"]
OUT = os.path.join(HERE, "..", "exports", "_preview")

# ---- 숫자: 삼각형, 지킬 자리 ----
tri = {}
for o in col.objects:
    k = o.name.split("__")[0]; tri[k] = tri.get(k, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
print("TRIS", sum(tri.values()), tri)
def bb(name):
    c = [v.co for v in bpy.data.objects[name].data.vertices]
    lo = [min(v[i] for v in c) for i in range(3)]; hi = [max(v[i] for v in c) for i in range(3)]
    return [round((a + b) / 2, 2) for a, b in zip(lo, hi)], [round(a, 2) for a in lo], [round(a, 2) for a in hi]
for n in ("RightHand__Hook", "LeftHand__Mega", "RightLowerArm__Paint", "RightHand__Paint", "UpperTorso__Paint", "LeftFoot__Steel", "Head__Glow", "Head__Helmet"):
    print("BB", n, *bb(n))

# ---- 화면 ----
sc = bpy.context.scene
render_setup()
sc.cycles.samples = 20
if FINAL:
    sc.cycles.samples = 40
for kind in ('OPTIX', 'CUDA', 'HIP'):       # 그래픽 카드가 있으면 그걸로 (훨씬 빠름)
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = kind; pr.get_devices()
        if any(d.type == kind for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == kind
            sc.cycles.device = 'GPU'; print('GPU', kind); break
    except Exception as e:
        print('GPU 못 씀', kind, e)
sc.render.resolution_x = 900; sc.render.resolution_y = 1100
for o in list(bpy.data.objects):
    if o.name.startswith("MKP_K") or o.name.startswith("MKP_R"):
        bpy.data.objects.remove(o, do_unlink=True)
w = sc.world; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.34, 0.40, 1); bg.inputs[1].default_value = 0.75
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 3.2; sun.angle = 0.05; sun.color = (1, 0.93, 0.82)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
def mat(name, c, rough=0.8, em=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    if em:
        b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    return m
mat("MK_Glow", (1.0, 0.30, 0.04), 0.5, 9)
g = mat("MK_Glass", MATCOL["Glass"], 0.15)
next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = 0.45
me = bpy.data.meshes.new("Floor"); me.from_pydata([(-60, -60, GROUND), (60, -60, GROUND), (60, 60, GROUND), (-60, 60, GROUND)], [], [(0, 1, 2, 3)])
fl = bpy.data.objects.new("Floor", me); sc.collection.objects.link(fl); me.materials.append(mat("FloorM", (0.10, 0.10, 0.10)))
# 크기 비교용 플레이어 (키 5 스터드 = 5 / 3.5)
s = 1 / 3.5
man = []
for c, d in (((0, 0, 1), (2, 1, 2)), ((0, 0, 3), (2, 1, 2)), ((-1.5, 0, 3), (1, 1, 2)), ((1.5, 0, 3), (1, 1, 2)), ((0, 0, 4.6), (1.2, 1.2, 1.2))):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.scale = [q * s for q in d]; o.location = (c[0] * s, c[1] * s, c[2] * s + GROUND)
    o.data.materials.append(mat("Player", (0.05, 0.16, 0.30))); man.append((o, o.location.copy()))

def place_man(at):
    for o, l in man:
        o.hide_render = at is None
        if at:
            o.location = l + Vector(at)

def snap(name, frm, tgt, lens=50, sun_from=(3, -5, 6)):
    cam = sc.camera; cam.data.lens = lens; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24
    cam.location = Vector(frm); cam.rotation_euler = (Vector(tgt) - Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
    so.rotation_euler = Vector(sun_from).to_track_quat('Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, "fm3_%s.png" % name)
    bpy.ops.render.render(write_still=True)

# ---- 동작 자세 (부위별 강체 회전). 관절 = RIG 표에서 어림 (Roblox 좌표) ----
J = {"LowerTorso": (0, -0.9, 0), "UpperTorso": (0, -0.6, 0), "Head": (0, 1.1, 0), "UpperArm": (1.0, 0.83, 0), "LowerArm": (1.47, 0.09, 0), "Hand": (1.47, -0.73, 0),
     "UpperLeg": (0.5, -0.87, 0), "LowerLeg": (0.5, -1.90, 0), "Foot": (0.5, -2.90, 0)}
B = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def joint(part):
    for side, sx in (("Left", -1), ("Right", 1)):
        if part.startswith(side):
            j = J[part[len(side):]]; return Vector((sx * j[0], j[1], j[2]))
    return Vector(J[part])
def set_pose(pose):
    out = {}
    def rec(part, M):
        pos, ang = pose.get(part, ((0, 0, 0), (0, 0, 0)))
        j = joint(part)
        L = Matrix.Translation(j + Vector(pos)) @ Matrix(anim_kit.rot(*ang)).to_4x4() @ Matrix.Translation(-j)
        out[part] = M @ L
        for c in anim_kit.TREE.get(part, []):
            rec(c, out[part])
    rec("LowerTorso", Matrix.Identity(4))
    for o in col.objects:
        o.matrix_world = B @ out[o.name.split("__")[0]] @ B.inverted()
    bpy.context.view_layer.update()
    for n in ("RightHand__Hook", "LeftFoot__Steel", "RightFoot__Steel"):
        o = bpy.data.objects[n]; q = min((o.matrix_world @ v.co for v in o.data.vertices), key=lambda p: p.z)
        print("LOW", n, [round(a, 2) for a in q], "ground gap", round(q.z - GROUND, 2))

with Progress("공장 보스 그림 " + "·".join(want), total=len(want)) as pg:
    for v in want:
        pg.now(v)
        if v in ("front", "side", "back", "eye", "face"):
            set_pose({})
        place_man((1.75, -1.7, 0) if v == "eye" else None)
        if v == "front":
            snap(v, (0, -15, 0.6), (0, 0, -0.12), 50)
        elif v == "side":
            snap(v, (15, -1.5, 0.6), (0, 0, -0.12), 50, (6, -4, 6))
        elif v == "back":
            snap(v, (-6, 13.5, 2.0), (0, 0, -0.12), 50, (-5, 5, 6))
        elif v == "eye":
            snap(v, (0.9, -7.2, GROUND + 1.75), (0, 0, 0.0), 21)
        elif v == "face":
            snap(v, (0.6, -6.0, 0.2), (0, -0.8, 0.9), 60)
        elif v in ("smash", "up", "siren", "throw"):
            print("POSE", v)
            set_pose({"smash": FA.DOWN, "up": FA.UP2, "siren": FA.BLARE, "throw": FA.OUT}[v])
            snap(v, (-9 if v != "siren" else 8, -12, 1.5), (0, -0.5, 0.0), 42)
        pg.step()
        print("SHOT", v, flush=True)
