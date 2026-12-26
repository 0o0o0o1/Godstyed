# 공장 보스 등장 "고철이 모여 조립" 에 쓰는 고철 조각 12개 (보스와 같은 도구·재질, 아틀라스 한 장 1024).
#   B="D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1"
#   $B --python scripts/crane_scrap.py -- prep                                   → exports/cranescrap/scrap.blend, CraneScrap.fbx
#   $B exports/cranescrap/scrap.blend --python scripts/crane_scrap.py -- bake Color   (Normal Roughness Metalness 는 따로따로 나란히)
#   $B exports/cranescrap/scrap.blend --python scripts/crane_scrap.py -- shot     → exports/_preview/crane_scrap.png
# 단위는 보스 scale 1 과 같음 (게임에서 3.5배). WindowPlate 는 운전실 앞창을 막은 철판(마지막에 뜯겨 나감).
import bpy, bmesh, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import foreman3_tex as FT
OUT = os.path.normpath(os.path.join(HERE, "..", "exports", "cranescrap")); os.makedirs(OUT, exist_ok=True)
SIZE = int(os.environ.get("FM_SIZE", 1024)); GAP = 5.0


def build():
    g = globals()
    exec(open(os.path.join(HERE, "monster_kit.py"), encoding="utf-8").read(), g)
    src = open(os.path.join(HERE, "foreman3_build.py"), encoding="utf-8").read()
    exec(src[:src.index("# ================= 1)")].replace('reset("Foreman3")', 'reset("CraneScrap")'), g)
    P, R, K = (lambda n: n + "__Paint"), (lambda n: n + "__Rust"), (lambda n: n + "__Steel")
    items = []
    def item(n, fn):
        m = begin(); fn(n); k = len(items); items.append(n)
        finish(m, lambda v: v + V((k * GAP, 0, 0)), n + "__")
    def boomlong(n):
        lattice(P(n), (0, 0, -1.7), (0.10, 0.05, 0.4), (0.34, 0.34), (0.32, 0.30), 4, seed=3, brace=P(n), skip=((1, 2),))
        lattice(P(n), (0.10, 0.05, 0.4), (0.42, 0.10, 1.6), (0.32, 0.30), (0.20, 0.24), 3, seed=5, brace=R(n), skip=((0, 2), (2, 1)))
        sheet(R(n), (-0.36, -0.37, -1.5), (0.36, -0.37, -1.5), (0.36, -0.38, -0.9), (-0.36, -0.38, -0.9), 4, 4, 0.03, 0.05, 7, tear=0.08)
        for i, x in enumerate((-0.2, 0.2, 0.5)):
            rebar(R(n), [(x, 0.1, 1.4), (x + 0.1, 0.0, 1.8), (x + 0.3 - i * 0.2, -0.2, 2.05)], 0.026)
    def boomshort(n):
        lattice(P(n), (0, 0, -0.8), (0.06, 0, 0.8), (0.30, 0.26), (0.24, 0.30), 3, seed=11, brace=R(n), skip=((2, 1),))
        sheet(P(n), (-0.32, 0.28, -0.7), (-0.32, 0.28, 0.0), (0.32, 0.30, 0.0), (0.32, 0.30, -0.7), 4, 4, 0.03, 0.05, 13, tear=0.1)
    def ibeam(n):
        prism(R(n), P_I(0.30, 0.36, 0.05), [(0, 0, -1.5), (0.02, 0, -0.6), (0.16, 0.05, 0.1), (0.52, 0.06, 0.8), (0.70, 0.02, 1.35)], up=(0, 1, 0), jit=0.02, seed=17, twist=16)
        plate(P(n), [(-0.22, -0.2, -1.5), (0.22, -0.2, -1.5), (0.22, 0.2, -1.5), (-0.22, 0.2, -1.5)], (0, 0, 1), 0.05)
    def panel(n):
        sheet(P(n), (-0.85, 0.05, -0.65), (0.85, -0.05, -0.65), (0.75, 0.12, 0.65), (-0.8, -0.12, 0.6), 7, 6, 0.04, 0.10, 19, keep=lambda u, v: not (u > 0.72 and v > 0.7), tear=0.12)
        prism(R(n), P_L(0.12, 0.03), [(-0.85, 0.09, -0.6), (0.0, 0.10, -0.55), (0.82, 0.02, -0.6)], up=(0, 1, 0), jit=0.02, seed=23)
    def window(n):
        # 앞창 막이: 겹쳐 덧댄 철판 두 장 + 가로 띠 두 개 (폭 2.05 × 높이 1.7, 앞 = -y)
        sheet(P(n), (-1.02, 0, -0.85), (0.30, 0.02, -0.88), (0.22, 0.03, 0.86), (-1.0, 0.0, 0.84), 6, 7, 0.045, 0.06, 29, tear=0.05)
        sheet(R(n), (0.02, -0.06, -0.80), (1.03, -0.02, -0.86), (1.02, -0.02, 0.82), (0.10, -0.07, 0.88), 5, 7, 0.045, 0.06, 31, tear=0.06)
        for z, a in ((-0.42, 0.10), (0.44, -0.08)):
            prism(R(n), P_box(0.05, 0.17), [(-1.08, -0.10, z - a), (-0.3, -0.13, z), (0.4, -0.13, z + a * 0.4), (1.08, -0.10, z + a)], up=(0, 1, 0), jit=0.015, seed=37)
            for x in (-0.95, -0.35, 0.45, 0.95):
                bolt(R(n), (x, -0.14, z + a * x), (0, -1, 0), 0.045, 0.05)
    def pulley(n):
        revolve(R(n), [(-0.10, 0.12), (-0.10, 0.50), (-0.04, 0.52), (-0.02, 0.42), (0.02, 0.42), (0.04, 0.52), (0.10, 0.50), (0.10, 0.12)], (0, 0, 0), (0, 1, 0), 18, 0.12, 3)
        for i in range(5):
            a = i * 2 * math.pi / 5
            prism(P(n), P_box(0.09, 0.05), [(math.cos(a) * 0.06, 0, math.sin(a) * 0.06), (math.cos(a) * 0.46, 0, math.sin(a) * 0.46)], up=(0, 1, 0))
        revolve(R(n), [(-0.2, 0.0), (-0.2, 0.10), (0.2, 0.10), (0.2, 0.0)], (0, 0, 0), (0, 1, 0), 8)
    def rebars(n):
        r = random.Random(41)
        for i in range(9):
            x, y = r.uniform(-0.16, 0.16), r.uniform(-0.14, 0.14)
            rebar(R(n), [(x * 1.2, y, -1.3 + r.uniform(-0.2, 0.2)), (x, y, -0.4), (x * 1.3 + 0.05, y * 1.2, 0.4), (x * 4 + 0.15, y * 4, 1.2 + r.uniform(-0.3, 0.3))], 0.032)
        for z in (-0.6, 0.25):
            torus(R(n), (0.02, 0, z), 0.22, 0.20, 0.02, Matrix.Identity(3), 10, 4)
    def pipe(n):
        prof = [(math.cos(math.pi * i / 5) * 0.16, math.sin(math.pi * i / 5) * 0.16) for i in range(10)]
        prism(K(n), prof, [(0, 0, -1.2), (0.02, 0, -0.2), (0.12, 0, 0.12), (0.40, 0.02, 0.30), (0.95, 0.04, 0.36)], up=(0, 1, 0), jit=0.012, seed=43, scale=(1, 1, 0.9, 0.95, 1))
        revolve(R(n), [(-0.05, 0.13), (-0.05, 0.27), (0.05, 0.27), (0.05, 0.13)], (0, 0, -1.15), (0, 0, 1), 10, 0.05, 2, 1.0, (1, 0, 0))
        revolve(R(n), [(-0.05, 0.13), (-0.05, 0.26), (0.05, 0.26), (0.05, 0.13)], (0.9, 0.04, 0.355), (1, 0, 0.1), 10, 0.05, 5)
    def corr(n):
        k = 12; A = []
        for i in range(k + 1):
            u = i / k; A.append((-0.7 + 1.4 * u, 0.06 * (1 if i % 2 else -1) + 0.35 * u * u))
        bm = bm_for(R(n)); r = random.Random(47); rows = []
        for j in range(6):
            z = -0.95 + 1.9 * j / 5; b = 0.18 * math.sin(j * 1.1)
            rows.append([[bm.verts.new((x + r.uniform(-.015, .015), y + b * (0.4 + x) + s * 0.012, z + (r.uniform(-0.12, 0.12) if j in (0, 5) else 0))) for x, y in A] for s in (1, -1)])
        for a, b in zip(rows, rows[1:]):
            for s in (0, 1):
                for i in range(k):
                    q = (a[s][i], a[s][i + 1], b[s][i + 1], b[s][i]); bm.faces.new(q if s else tuple(reversed(q)))
            for i in (0, k):
                bm.faces.new((a[0][i], b[0][i], b[1][i], a[1][i]))
        for a in (rows[0], rows[-1]):
            for i in range(k):
                bm.faces.new((a[0][i], a[0][i + 1], a[1][i + 1], a[1][i]))
    def drum(n):
        revolve(P(n), [(-0.62, 0.0), (-0.62, 0.40), (-0.56, 0.43), (-0.2, 0.39), (-0.17, 0.42), (0.17, 0.40), (0.2, 0.37), (0.56, 0.42), (0.62, 0.40), (0.60, 0.36), (0.52, 0.34), (0.50, 0.0)], (0, 0, 0), (0, 0, 1), 18, 0.55, 6, 0.86, (1, 0, 0))
        torus(R(n), (0, 0, 0.60), 0.35, 0.41, 0.03, Matrix.Identity(3), 16, 4)
    def cable(n):
        r = random.Random(53)
        for i in range(6):
            M = Matrix.Rotation(r.uniform(-0.25, 0.25), 3, 'X') @ Matrix.Rotation(r.uniform(-0.25, 0.25), 3, 'Y')
            torus(R(n), (r.uniform(-.05, .05), r.uniform(-.05, .05), -0.12 + i * 0.05), 0.48 + r.uniform(-.08, .06), 0.42 + r.uniform(-.06, .08), 0.038, M, 20, 5)
        rebar(R(n), [(0.4, 0, 0.1), (0.7, 0.2, 0.05), (0.9, 0.55, -0.12)], 0.036)
    def shard(n):
        sheet(R(n), (-0.32, 0, -0.22), (0.30, 0.03, -0.26), (0.10, 0.06, 0.30), (-0.20, -0.03, 0.24), 3, 3, 0.035, 0.06, 59, tear=0.12)
    for n, f in (("BoomLong", boomlong), ("BoomShort", boomshort), ("IBeam", ibeam), ("Panel", panel), ("WindowPlate", window), ("Pulley", pulley),
                 ("Rebars", rebars), ("Pipe", pipe), ("Corrugated", corr), ("Drum", drum), ("Cable", cable), ("Shard", shard)):
        item(n, f)
    print(finalize(col, {"Paint": (.4, .25, .05), "Rust": (.2, .08, .04), "Steel": (.2, .2, .2)}, sharp_keys=("Paint", "Rust", "Steel")))
    res = []
    for k, n in enumerate(items):
        objs = [o for o in col.objects if o.name.startswith(n + "__")]
        FT.only(objs)
        if len(objs) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = "CS_" + n
        res.append(o)
    return res


def prep():
    objs = build()
    for o in objs:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    FT.only(objs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in objs:
        if o.name in ("CS_WindowPlate", "CS_Panel"):      # 화면 가득 보이는 판은 크게
            for l in o.data.uv_layers[0].data:
                l.uv *= 1.7
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=0.002, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
    print("TRIS", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "scrap.blend"))
    for k, o in enumerate(objs):      # 내보낼 때만 제자리(0,0,0)로
        for v in o.data.vertices:
            v.co.x -= k * GAP
        while len(o.data.materials) > 1:
            o.data.materials.pop()
    FT.only(objs)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "CraneScrap.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)


def bake(ch):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    Y, YF = (0.36, 0.175, 0.030), (0.43, 0.270, 0.095)
    M = {"Paint": FT.paint("Paint", Y, YF, 0.03), "Rust": FT.rustmat("Rust"), "Steel": FT.steelmat("Steel", (0.045, 0.043, 0.041), (0.26, 0.25, 0.235), 0.04)}
    objs = [o for o in bpy.data.objects if o.name.startswith("CS_")]
    for o in objs:
        for s in o.material_slots:
            s.material = M[s.material.name.split("_")[1].split(".")[0]]
    FT.only(objs); bpy.ops.object.join(); J = bpy.context.view_layer.objects.active
    im = bpy.data.images.new("Scrap_" + ch, SIZE, SIZE, alpha=False); im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
    for m in M.values():
        nt = m.node_tree; nt.links.new(nt.nodes["OUT_" + ch].outputs[0], nt.nodes["MATOUT"].inputs[0]); t = nt.nodes["TARGET"]; t.image = im; nt.nodes.active = t
    sc.cycles.samples = 24 if ch == "Color" else 12; sc.render.bake.margin = 6; sc.render.bake.normal_space = 'TANGENT'
    FT.only([J]); bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
    im.filepath_raw = os.path.join(OUT, "Scrap_%s.png" % ch); im.file_format = 'PNG'; im.save(); print("BAKED", ch, flush=True)


def shot():
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    m = bpy.data.materials.new("PV"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for ch, inp in (("Color", "Base Color"), ("Roughness", "Roughness"), ("Metalness", "Metallic"), ("Normal", None)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(OUT, "Scrap_%s.png" % ch)); t.image.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        if inp:
            nt.links.new(t.outputs[0], b.inputs[inp])
        else:
            n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    for o in [o for o in bpy.data.objects if o.name.startswith("CS_")]:
        k = round(sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) / GAP); o.data.materials.clear(); o.data.materials.append(m)
        o.location = (-k * GAP + (k % 4) * 3.0, 0, -(k // 4) * 3.9)
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.34, .38, .44, 1)
    l = bpy.data.lights.new("S", 'SUN'); l.energy = 4; lo = bpy.data.objects.new("S", l); sc.collection.objects.link(lo); lo.rotation_euler = Vector((4, -5, 6)).to_track_quat('Z', 'Y').to_euler()
    c = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(c); sc.camera = c; c.location = (5.5, -22, -1.0); c.rotation_euler = (Vector((4.6, 0, -3.8)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 52
    sc.render.filepath = os.path.join(HERE, "..", "exports", "_preview", "crane_scrap.png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    {"prep": prep, "shot": shot}[A[0]]() if A[0] != "bake" else bake(A[1])
