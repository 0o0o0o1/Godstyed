# ⑦-3b 2번 보도 틈 잡초 Kit7: sidewalk_weeds_build.py 아틀라스로 가벼운 양면 카드 무더기 + FBX + 미리보기.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/sidewalk_weeds_blender.py -- all|export|prev
# 무더기 원점 = 뿌리, 높이 0 = 보도 윗면. 카드 밑동은 z = -BASE_Z (보도 속, 잘린 밑동 숨김).
# 양면: 면을 복제해 뒤집음 (DoubleSided 에 기대지 않음). 노멀은 앞·뒤 모두 위로 기울임 (잎 뒷면이 시커멓게 안 보이게).
# 축: Kit5 규칙 — 내보낼 때 메시를 Z 축 180° 돌림 → Roblox 지역 X = -Blender x, Z = +Blender y. 잡초는 Y 회전 아무렇게나 괜찮음.
# 결과 exports/sidewalk/weeds/: SidewalkWeeds_Kit7.fbx, kit7_mesh.json (무더기마다 Roblox 지역 bbox 가운데 off·size·tris),
#   prev7_eye.png · prev7_close.png · prev7_top.png
import bpy, bmesh, json, math, sys, random
from mathutils import Vector, Matrix

OUT = "D:/god/exports/sidewalk/weeds/"
SW = "D:/god/exports/sidewalk/"
meta = json.load(open(OUT + "weeds_pieces.json", encoding="utf-8"))
PC = {p["name"]: p for p in meta["pieces"]}
K5 = json.load(open(SW + "dmg/kit5_pieces.json"))
U, V = K5["U"], K5["V"]
BASE_Z = 0.05
UP_BLEND = 0.9          # 노멀을 위쪽으로 섞는 정도


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def card(bm, uvl, nrm, pc, root, az, elev, bend, roll, scale, segs=3):
    """잎 한 장: 뿌리 root 에서 방위 az·올림 elev(도) 로 뻗고 끝으로 갈수록 bend(도) 만큼 꺾임. 앞·뒤 면."""
    L = pc["length"] * scale
    Wd = pc["width"] * scale
    u0, v0, u1, v1 = pc["uv"]
    prof = pc["profile"]
    d = Vector((math.cos(az), math.sin(az), 0))
    side0 = Vector((-math.sin(az), math.cos(az), 0))
    # 행 k (0 = 밑동) 의 위치·너비
    pts, half = [], []
    p = Vector(root) + Vector((0, 0, -BASE_Z))
    pts.append(p.copy())
    # 첫 마디는 가파르게 (보도 속 밑동에서 바로 올라옴), 그다음 elev 에서 끝으로 갈수록 bend 만큼 처짐
    for s in range(segs):
        e = math.radians(max(elev + 30, 45)) if s == 0 else math.radians(elev - bend * s / (segs - 1))
        seg = L * (0.18 if s == 0 else 0.82 / (segs - 1))
        p = p + (d * math.cos(e) + Vector((0, 0, math.sin(e)))) * seg
        p.z = max(p.z, 0.012 + 0.008 * s)          # 끝이 보도 속으로 안 들어가게
        pts.append(p.copy())
    rows = []
    for k in range(segs + 1):
        t = k / segs
        # 윤곽: 이 높이 둘레 줄들의 합집합 + 여유 (알파가 모양을 냄, 카드는 빈 곳만 줄임)
        i0, i1 = max(0, int(t * 10) - 1), min(9, int(t * 10) + 1)
        lo = min(prof[i][0] for i in range(i0, i1 + 1)) - 0.04
        hi = max(prof[i][1] for i in range(i0, i1 + 1)) + 0.04
        lo, hi = max(0.0, lo), min(1.0, hi)
        # 방향(접선)
        if k < segs:
            tg = (pts[k + 1] - pts[k]).normalized()
        else:
            tg = (pts[k] - pts[k - 1]).normalized()
        sd = side0.copy()
        sd.rotate(Matrix.Rotation(math.radians(roll), 3, tg))
        rows.append((pts[k] + sd * (Wd * (lo - 0.5)), pts[k] + sd * (Wd * (hi - 0.5)),
                     (u0 + (u1 - u0) * lo, v0 + (v1 - v0) * t), (u0 + (u1 - u0) * hi, v0 + (v1 - v0) * t)))
    vs = [(bm.verts.new(a), bm.verts.new(b)) for a, b, _, _ in rows]
    for k in range(segs):
        quad = [vs[k][0], vs[k][1], vs[k + 1][1], vs[k + 1][0]]
        uvs = [rows[k][2], rows[k][3], rows[k + 1][3], rows[k + 1][2]]
        f = bm.faces.new(quad)
        fn = f.normal.copy()
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv
        # 뒷면: 같은 점을 거꾸로 돌아 새 꼭짓점 (노멀을 따로 주려고)
        bq = [bm.verts.new(v.co) for v in reversed(quad)]
        b = bm.faces.new(bq)
        for lp, uv in zip(b.loops, list(reversed(uvs))):
            lp[uvl].uv = uv
        up = Vector((0, 0, 1))
        nrm[f] = (fn + up * UP_BLEND).normalized()
        nrm[b] = (-fn + up * UP_BLEND).normalized()


def build_clump(name, spec, seed):
    R = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    nrm = {}
    for item in spec:
        kind, pcs, n, sc = item["kind"], item["pieces"], item["n"], item.get("scale", 1.0)
        a0 = R.uniform(0, math.tau)
        for i in range(n):
            pc = PC[pcs[i % len(pcs)]]
            off = item.get("at", (0, 0))
            if kind == "rosette":
                az = a0 + math.tau * i / n + R.uniform(-0.35, 0.35)
                root = (off[0] + math.cos(az) * 0.02, off[1] + math.sin(az) * 0.02, 0)
                card(bm, uvl, nrm, pc, root, az, R.uniform(10, 30), R.uniform(8, 22), R.uniform(-18, 18), sc * R.uniform(0.8, 1.1))
            elif kind == "fan":
                az = a0 + math.tau * i / n + R.uniform(-0.6, 0.6)
                sp = item.get("spread", 0.03)
                root = (off[0] + R.uniform(-sp, sp), off[1] + R.uniform(-sp, sp), 0)
                card(bm, uvl, nrm, pc, root, az, R.uniform(*item.get("elev", (58, 82))), R.uniform(10, 35), R.uniform(-25, 25), sc * R.uniform(0.75, 1.1), segs=2)
            elif kind == "line":      # 줄눈 따라 늘어선 풀 (지역 x 축 방향)
                ln = item["len"]
                x = off[0] + (i / max(1, n - 1) - 0.5) * ln + R.uniform(-0.04, 0.04)
                root = (x, off[1] + R.uniform(-0.03, 0.03), 0)
                az = (math.pi / 2 if R.random() < 0.5 else -math.pi / 2) + R.uniform(-0.7, 0.7)
                card(bm, uvl, nrm, pc, root, az, R.uniform(50, 80), R.uniform(10, 35), R.uniform(-25, 25), sc * R.uniform(0.6, 1.0), segs=2)
            elif kind == "flower":    # 로제트 가운데 낮게 핀 꽃 (꽃대 없음 — 잎 사이에서 고개만)
                c = Vector((off[0], off[1], 0.06 * sc))
                s = pc["length"] * sc / 2
                tilt = math.radians(R.uniform(15, 35)); az = R.uniform(0, math.tau)
                M = Matrix.Rotation(az, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")
                u0, v0, u1, v1 = pc["uv"]
                cs = [Vector((-s, -s, 0)), Vector((s, -s, 0)), Vector((s, s, 0)), Vector((-s, s, 0))]
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                f = bm.faces.new([bm.verts.new(c + M @ p) for p in cs])
                for lp, uv in zip(f.loops, uvs):
                    lp[uvl].uv = uv
                b = bm.faces.new([bm.verts.new(c + M @ p) for p in reversed(cs)])
                for lp, uv in zip(b.loops, list(reversed(uvs))):
                    lp[uvl].uv = uv
                nrm[f] = (f.normal + Vector((0, 0, 1))).normalized()
                nrm[b] = (b.normal + Vector((0, 0, 1.6))).normalized()
    me = bpy.data.meshes.new(name)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me)
    bm.free()
    # 노멀: 각 삼각형 면 노멀 + 위 (앞·뒤 같은 규칙이라 표 없이 다시 계산)
    me.update()
    cn = []
    for poly in me.polygons:
        n = (poly.normal + Vector((0, 0, UP_BLEND))).normalized()
        for _ in poly.loop_indices:
            cn.append(n)
    me.normals_split_custom_set(cn)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


DAND = ["D_LeafA", "D_LeafB", "D_LeafC", "D_LeafD"]
GREEN = ["G_Bundle", "G_Blade2", "G_Blade3", "G_Blade4"]
SHORT = ["G_Blade1", "G_Blade5", "G_Blade3", "G_Blade2"]
CLUMPS = [
    ("Weed_Dand_A", [dict(kind="rosette", pieces=["D_LeafA", "D_LeafC", "D_LeafB", "D_LeafD", "D_LeafC", "D_LeafA"], n=6, scale=1.0)]),
    ("Weed_Dand_B", [dict(kind="rosette", pieces=["D_LeafB", "D_LeafD", "D_LeafC", "D_LeafD", "D_LeafA"], n=5, scale=0.85)]),
    ("Weed_Dand_C", [dict(kind="rosette", pieces=["D_LeafD", "D_LeafB", "D_LeafD", "D_LeafC"], n=4, scale=0.6)]),
    ("Weed_Dand_F", [dict(kind="rosette", pieces=["D_LeafC", "D_LeafA", "D_LeafD", "D_LeafB", "D_LeafC"], n=5, scale=0.95),
                     dict(kind="flower", pieces=["D_Flower"], n=1, scale=1.0, at=(0.03, -0.02))]),
    ("Weed_Grass_A", [dict(kind="fan", pieces=["G_Bundle", "G_Blade4", "G_Blade2", "G_Dry1", "G_Bundle", "G_Blade3", "G_Blade4"], n=9, scale=0.95)]),
    ("Weed_Grass_B", [dict(kind="fan", pieces=["G_Blade1", "G_Blade5", "G_Bundle", "G_Blade3", "G_Dry2"], n=7, scale=0.75)]),
    ("Weed_Grass_C", [dict(kind="fan", pieces=["G_Dry1", "G_Bundle", "G_Dry2", "G_Blade2", "G_Blade4", "G_Dry2"], n=8, scale=0.85, elev=(45, 75))]),
    ("Weed_Line_A", [dict(kind="line", pieces=["G_Bundle", "G_Blade3", "G_Blade2", "G_Dry2", "G_Blade4", "G_Bundle", "G_Blade3", "G_Blade2", "G_Dry1"], n=9, scale=0.62, len=1.3)]),
    ("Weed_Line_B", [dict(kind="line", pieces=["G_Blade2", "G_Dry2", "G_Bundle", "G_Blade3", "G_Blade1", "G_Bundle", "G_Blade5"], n=7, scale=0.55, len=0.8)]),
    ("Weed_Mix_A", [dict(kind="rosette", pieces=["D_LeafD", "D_LeafB", "D_LeafD", "D_LeafC"], n=4, scale=0.65),
                    dict(kind="fan", pieces=["G_Blade1", "G_Bundle", "G_Dry2"], n=3, scale=0.7, at=(0.12, 0.05))]),
]


def build():
    obs = []
    for k, (name, spec) in enumerate(CLUMPS):
        obs.append(build_clump(name, spec, 7700 + k))
    return obs


def mesh_info(obs):
    info = {}
    for o in obs:
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2
        info[o.name] = {"off": [round(-cx, 4), round(cz, 4), round(cy, 4)],
                        "size": [round(max(xs) - min(xs), 4), round(max(zs) - min(zs), 4), round(max(ys) - min(ys), 4)],
                        "tris": len(o.data.polygons)}
    return info


def do_export():
    obs = build()
    for o in obs:
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.data.update()
    plain = bpy.data.materials.new("Weeds7_Plain")
    for o in obs:
        o.data.materials.append(plain); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "SidewalkWeeds_Kit7.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    info = mesh_info(obs)
    json.dump(info, open(OUT + "kit7_mesh.json", "w"), indent=1)
    print("EXP", len(obs), "tris", {k: v["tris"] for k, v in info.items()}, "sum", sum(v["tris"] for v in info.values()))


def weed_mat():
    m = bpy.data.materials.new("Weeds7"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(OUT + n); t.image.colorspace_settings.name = cs
        return t
    c = img("Weeds_Color.png", "sRGB"); nr = img("Weeds_Normal.png", "Non-Color"); r = img("Weeds_Roughness.png", "Non-Color")
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"]); nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    m.use_backface_culling = True
    return m


def ground_mat():
    m = bpy.data.materials.new("SW"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (-0.1, -0.1, 1); mp.inputs["Location"].default_value = (0, 1, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(SW + n); t.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    c = img("SW_Color.png", "sRGB"); nr = img("SW_Normal.png", "Non-Color"); r = img("SW_Roughness.png", "Non-Color")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    nt.links.new(c.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (0.855, 0.807, 0.716, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    return m


def do_prev():
    obs = build()
    mt = weed_mat()
    sc = bpy.context.scene
    # 보도 줄눈 교차점·줄눈 위에 놓음 (보도 그림: 월드 x = -u, y = v)
    spots = [(U[1], V[1]), (U[3], V[1]), (U[2], V[2]), (U[4], V[2]), (U[1], V[3]), (U[3], V[3]),
             (U[2], V[4]), (U[4], V[4]), ((U[1] + U[2]) / 2, V[2]), (U[3], (V[3] + V[4]) / 2)]
    R = random.Random(5)
    for o, (u, v) in zip(obs, spots):
        o.location = (-u, v, 0)
        if o.name.startswith("Weed_Line"):
            o.rotation_euler = (0, 0, 0)          # 지역 x = 줄눈 방향 (가로 줄눈 v 고정)
        else:
            o.rotation_euler = (0, 0, R.uniform(0, math.tau))
        o.data.materials.append(mt)
    me = bpy.data.meshes.new("G"); me.from_pydata([(-20, -10, 0), (10, -10, 0), (10, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("G", me); sc.collection.objects.link(g); g.data.materials.append(ground_mat())
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(35))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    cam = bpy.data.cameras.new("C"); cam.lens = 30; co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    shots = [("prev7_eye.png", (-5, -4.5, 4.6), (62, 0, 0), 30),        # 사람 눈높이 비슷 (Kit5 와 같은 자리)
             ("prev7_close.png", (-3.0, 0.2, 1.4), (68, 0, -15), 35),   # 가까이
             ("prev7_top.png", (-5, 5, 14), (0, 0, 0), 30)]
    for nm, loc, rot, lens in shots:
        co.location = loc; co.rotation_euler = tuple(math.radians(a) for a in rot); cam.lens = lens
        sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True); print("PREV", nm)
    # 10종 한 줄 (왼쪽부터 CLUMPS 순서), 판 줄눈 교차점마다 하나
    for k, o in enumerate(obs):
        o.location = (-(U[1] + 2 * k - 2 * (k // 5) * 5), V[1] + 2 * (k // 5) * 2, 0)
    co.location = (-5.0, -3.2, 2.0); co.rotation_euler = (math.radians(72), 0, 0); cam.lens = 28
    sc.render.filepath = OUT + "prev7_lineup.png"; bpy.ops.render.render(write_still=True); print("PREV lineup")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "export"):
        clear(); do_export()
    if a[0] in ("all", "prev"):
        clear(); do_prev()
