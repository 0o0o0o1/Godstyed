# The Foreman v3 텍스처: 부위 묶음 5개(아틀라스)로 UV 를 펴고, 낡음·녹·그을음을 몸 전체 좌표로 그려 1024 맵 4종으로 굽는다.
#   B="D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1"
#   $B --python scripts/foreman3_tex.py -- prep                                   → exports/foreman3/fm3.blend (UV 까지)
#   $B exports/foreman3/fm3.blend --python scripts/foreman3_tex.py -- bake Cab    (Cab Chassis Boom Legs Man, 둘씩 나눠 돌리기)
#   $B exports/foreman3/fm3.blend --python scripts/foreman3_tex.py -- fbx         → Foreman3.fbx + 중심 좌표 표(json)
# 반복 타일이 아니라 부위마다 하나뿐인 그림이라 얼룩이 되풀이되지 않는다. 올린 ID 는 texture_ids.json "Foreman3".
import bpy, bmesh, sys, os, math, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.normpath(os.path.join(HERE, "..", "exports", "foreman3")); os.makedirs(OUT, exist_ok=True)
SIZE = int(os.environ.get("FM_SIZE", 1024))
SKIP = ("Glass", "Glow")


def atlas_of(name):
    part, key = name.split("__")
    if key in SKIP:
        return None
    if part == "Head" or part in ("LeftUpperArm", "LeftLowerArm", "LeftHand") or (part == "UpperTorso" and key in ("Cloth", "Vest", "Strip", "Skin")):
        return "Man"
    if name == "UpperTorso__Paint":
        return "Cab"
    if part in ("UpperTorso", "LowerTorso"):
        return "Chassis"
    return "Boom" if part in ("RightUpperArm", "RightLowerArm", "RightHand") else "Legs"


ATL = ("Cab", "Chassis", "Boom", "Legs", "Man")


def group(a):
    return [o for o in bpy.data.objects if o.type == 'MESH' and "__" in o.name and not o.name.startswith("BAKE") and atlas_of(o.name) == a]


def only(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def hidden_faces():
    """바깥에서 거의 안 보이는 면(판 뒷면·실내) 찾기: 면마다 반구로 광선 14개, 멀리 빠져나가는 비율."""
    from mathutils.bvhtree import BVHTree
    import random
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and "__" in o.name and "__Gl" not in o.name]
    vs = []; fs = []
    for o in objs:
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[i + k for i in p.vertices] for p in o.data.polygons]
    T = BVHTree.FromPolygons(vs, fs); r = random.Random(3); dirs = [Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() for _ in range(14)]
    vis = {}
    for o in objs:
        L = []
        for p in o.data.polygons:
            n = p.normal; c = p.center + n * 0.004
            L.append(sum(T.ray_cast(c, d if d.dot(n) > 0 else -d, 5.0)[0] is None for d in dirs) / 14)
        vis[o.name] = L
    return vis


def shrink_hidden(o, vis, k=0.3):
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv[0]; bm.faces.ensure_lookup_table(); seen = set(); cnt = 0
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        isl = []; st = [f0]; seen.add(f0.index)
        while st:
            f = st.pop(); isl.append(f)
            for l in f.loops:
                for l2 in l.edge.link_loops:
                    g = l2.face
                    if g.index not in seen and (l2[uv].uv - l.link_loop_next[uv].uv).length < 1e-5 and (l2.link_loop_next[uv].uv - l[uv].uv).length < 1e-5:
                        seen.add(g.index); st.append(g)
        A = sum(f.calc_area() for f in isl) or 1; w = sum(f.calc_area() * vis[f.index] for f in isl) / A
        if w < 0.16:
            cnt += len(isl)
            for f in isl:
                for l in f.loops:
                    l[uv].uv *= k if w < 0.07 else 0.55
    bm.to_mesh(o.data); bm.free(); return cnt


def prep():
    g = globals()
    for f in ("monster_kit.py", "foreman3_build.py"):
        exec(open(os.path.join(HERE, f), encoding="utf-8").read(), g)
    vis = hidden_faces(); print('VIS', flush=True)
    for a in ATL:
        objs = group(a)
        for o in objs:
            while o.data.uv_layers:
                o.data.uv_layers.remove(o.data.uv_layers[0])
            o.data.uv_layers.new(name="UVMap")
        only(objs)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT')
        print('숨은 면', a, sum(shrink_hidden(o, vis[o.name]) for o in objs), flush=True)
        k = {"Head__Skin": 2.1, "Head__Helmet": 1.7, "UpperTorso__Vest": 1.4, "Head__Dark": 0.6, "LeftHand__Dark": 0.6, "UpperTorso__Dark": 0.35, "LowerTorso__Dark": 0.4}
        for o in objs:      # 얼굴·안전모는 크게, 안 보이는 실내는 작게
            f = k.get(o.name, 1.0)
            if f != 1.0:
                for l in o.data.uv_layers[0].data:
                    l.uv *= f
        only(objs)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=0.002, shape_method='CONVEX')
        bpy.ops.object.mode_set(mode='OBJECT')
        area = 0; bad = 0
        for o in objs:
            uv = o.data.uv_layers[0].data
            for p in o.data.polygons:
                q = [uv[i].uv for i in p.loop_indices]
                area += abs(sum(q[i].x * q[(i + 1) % len(q)].y - q[(i + 1) % len(q)].x * q[i].y for i in range(len(q)))) / 2
                bad += any(c.x < -1e-3 or c.x > 1.001 or c.y < -1e-3 or c.y > 1.001 for c in q)
        print("UV %s: 물체 %d, 채움 %.0f%%, 밖으로 나감 %d" % (a, len(objs), area * 100, bad), flush=True)
    print("TRIS", sum(len(p.vertices) - 2 for o in col.objects for p in o.data.polygons))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "fm3.blend"))


# ================= 셰이더 (식으로 씀) =================
class X:
    nt = None

    def __init__(s, sock):
        s.s = sock

    def _m(op, a, b=None, c=None):
        n = X.nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, X):
                X.nt.links.new(v.s, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return X(n.outputs[0])

    def __add__(a, b): return X._m("ADD", a, b)
    __radd__ = __add__
    def __mul__(a, b): return X._m("MULTIPLY", a, b)
    __rmul__ = __mul__
    def __sub__(a, b): return X._m("SUBTRACT", a, b)
    def __rsub__(a, b): return X._m("SUBTRACT", b, a)


def mx(a, b): return X._m("MAXIMUM", a, b)
def clamp(a): return X._m("MINIMUM", X._m("MAXIMUM", a, 0.0), 1.0)


def ramp(x, a, b):
    """a→0, b→1 로 부드럽게 (a > b 도 됨)."""
    n = X.nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP'
    X.nt.links.new(x.s, n.inputs[0])
    if a <= b:
        n.inputs[1].default_value = a; n.inputs[2].default_value = b
        return X(n.outputs[0])
    n.inputs[1].default_value = b; n.inputs[2].default_value = a
    return 1.0 - X(n.outputs[0])


def pos(sx=1, sy=1, sz=1, off=(0, 0, 0)):
    g = X.nt.nodes.new("ShaderNodeNewGeometry"); m = X.nt.nodes.new("ShaderNodeMapping")
    X.nt.links.new(g.outputs["Position"], m.inputs[0]); m.inputs["Scale"].default_value = (sx, sy, sz); m.inputs["Location"].default_value = off
    return m.outputs[0]


def noise_(v, sc, det=4, ro=0.55, dist=0.0):
    n = X.nt.nodes.new("ShaderNodeTexNoise"); X.nt.links.new(v, n.inputs["Vector"])
    n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = ro; n.inputs["Distortion"].default_value = dist
    return X(next(o for o in n.outputs if o.type == 'VALUE'))


def cracks(v, sc):
    n = X.nt.nodes.new("ShaderNodeTexVoronoi"); n.feature = 'DISTANCE_TO_EDGE'; X.nt.links.new(v, n.inputs["Vector"]); n.inputs["Scale"].default_value = sc
    return X(n.outputs[0])


def comps(node_out):
    n = X.nt.nodes.new("ShaderNodeSeparateXYZ"); X.nt.links.new(node_out, n.inputs[0]); return [X(o) for o in n.outputs]


def geo():
    g = X.nt.nodes.new("ShaderNodeNewGeometry"); return comps(g.outputs["Position"]), comps(g.outputs["True Normal"])


def ao(dist=0.4):
    n = X.nt.nodes.new("ShaderNodeAmbientOcclusion"); n.samples = 6; n.inputs["Distance"].default_value = dist; return X(n.outputs["AO"])


def edge(r=0.022):
    b = X.nt.nodes.new("ShaderNodeBevel"); b.samples = 6; b.inputs[0].default_value = r
    g = X.nt.nodes.new("ShaderNodeNewGeometry"); d = X.nt.nodes.new("ShaderNodeVectorMath"); d.operation = 'DOT_PRODUCT'
    X.nt.links.new(b.outputs[0], d.inputs[0]); X.nt.links.new(g.outputs["True Normal"], d.inputs[1])
    return 1.0 - X(d.outputs["Value"])


def mixc(f, a, b):
    n = X.nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'
    I = [i for i in n.inputs if i.type == 'RGBA']; F = next(i for i in n.inputs if i.type == 'VALUE' and i.name == "Factor")
    X.nt.links.new(f.s, F)
    for i, c in zip(I, (a, b)):
        if isinstance(c, tuple):
            i.default_value = (*c, 1)
        else:
            X.nt.links.new(c, i)
    return next(o for o in n.outputs if o.type == 'RGBA')


def shade(c, f):
    """색 × 값"""
    n = X.nt.nodes.new("ShaderNodeVectorMath"); n.operation = 'SCALE'
    if isinstance(c, tuple):
        n.inputs[0].default_value = c
    else:
        X.nt.links.new(c, n.inputs[0])
    X.nt.links.new(f.s, n.inputs["Scale"]); return n.outputs[0]


def decal(img, u, v):
    """u, v = X(0..1). 밖이면 0."""
    c = X.nt.nodes.new("ShaderNodeCombineXYZ"); X.nt.links.new(u.s, c.inputs[0]); X.nt.links.new(v.s, c.inputs[1])
    t = X.nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img, check_existing=True); t.extension = 'CLIP'; t.image.colorspace_settings.name = "Non-Color"
    X.nt.links.new(c.outputs[0], t.inputs[0]); s = X.nt.nodes.new("ShaderNodeSeparateColor"); X.nt.links.new(t.outputs[0], s.inputs[0]); return X(s.outputs[0])


def finishmat(m, color, rough, metal, height, strength=0.6, dist=0.02):
    nt = X.nt
    def em(name, src):
        e = nt.nodes.new("ShaderNodeEmission"); e.name = "OUT_" + name
        if isinstance(src, X):
            c = nt.nodes.new("ShaderNodeCombineXYZ")
            for i in range(3):
                nt.links.new(src.s, c.inputs[i])
            src = c.outputs[0]
        nt.links.new(src, e.inputs[0])
    em("Color", color); em("Roughness", clamp(rough)); em("Metalness", clamp(metal))
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
    nt.links.new(height.s, b.inputs["Height"])
    bv = nt.nodes.new("ShaderNodeBevel"); bv.samples = 4; bv.inputs[0].default_value = 0.012; nt.links.new(bv.outputs[0], b.inputs["Normal"])
    p = nt.nodes.new("ShaderNodeBsdfDiffuse"); p.name = "OUT_Normal"; nt.links.new(b.outputs[0], p.inputs["Normal"])
    nt.nodes.new("ShaderNodeOutputMaterial").name = "MATOUT"
    nt.nodes.new("ShaderNodeTexImage").name = "TARGET"
    return m


def new(name):
    m = bpy.data.materials.new("FT_" + name); m.use_nodes = True; m.node_tree.nodes.clear(); X.nt = m.node_tree; return m


RUST_D, RUST_M, RUST_L, STEEL = (0.030, 0.014, 0.009), (0.105, 0.040, 0.016), (0.26, 0.095, 0.026), (0.155, 0.150, 0.140)


def rustcol(v):
    n = noise_(v, 7, 6, 0.65); big = noise_(v, 1.7, 3)
    c = mixc(ramp(n, 0.38, 0.62), RUST_D, RUST_M)
    return mixc(ramp(n * 0.6 + big * 0.6, 0.62, 0.78), c, RUST_L), n


def grime(c, a, lo=0.22, soot=None):
    """틈새 어둡게 + 그을음"""
    c = shade(c, lo + (1.0 - lo) * ramp(a, 0.15, 0.85))
    if soot is not None:
        c = mixc(soot, c, (0.012, 0.011, 0.010))
    return c


def paint(name, base, fade, rust_amt=0.0, haz=None, marks=None):
    m = new(name); P, Nn = geo(); v = pos(); a = ao(); e = edge()
    big = noise_(pos(off=(3, 1, 5)), 1.15, 4, 0.6, 0.4); mid = noise_(v, 4.2, 6, 0.62); fine = noise_(v, 26, 4, 0.6)
    streak = noise_(pos(8, 8, 0.75), 1.6, 5, 0.6); streak2 = noise_(pos(21, 21, 1.4, (4, 2, 1)), 1.3, 3)
    # 칠: 해에 바랜 자리 / 진한 자리 / 때
    c = mixc(ramp(noise_(pos(off=(7, 2, 2)), 1.9, 4), 0.35, 0.68), base, fade)
    c = shade(c, 0.80 + 0.34 * mid + 0.10 * (fine - 0.5))
    if haz:      # 검정 빗금 (닳아 지워짐)
        w = X._m("PINGPONG", (P[2] + P[1] * 0.9 + P[0] * 0.9) * 4.2, 0.5)
        c = mixc(ramp(w, 0.235, 0.265) * ramp(mid + fine * 0.3, 0.86, 0.70) * haz(P, Nn), c, (0.020, 0.019, 0.018))
    if marks:
        c = marks(c, P, Nn, mid, fine)
    # 뭉친 녹 + 아래로 흐른 녹물 + 모서리 벗겨짐
    clump = big * 0.62 + mid * 0.38 + ramp(a, 0.65, 0.25) * 0.10 + rust_amt
    rust = ramp(clump + (fine - 0.5) * 0.14, 0.555, 0.585)
    halo = ramp(clump, 0.47, 0.57)
    drip = ramp(streak, 0.49, 0.64) * ramp(big + rust_amt, 0.42, 0.60) * ramp(X._m("ABSOLUTE", Nn[2]), 0.8, 0.3)
    chip = ramp(ramp(e, 0.015, 0.16) * 0.55 + mid * 0.50 + fine * 0.22, 0.62, 0.70)
    spots = ramp(noise_(v, 11, 3, 0.5) + big * 0.35, 0.83, 0.86)
    rc, rn = rustcol(v)
    c = mixc(clamp(halo * 0.45 + drip * 0.62), c, (0.115, 0.046, 0.016))
    c = mixc(mx(rust, spots), c, rc)
    bare = chip * ramp(noise_(v, 5.5, 3), 0.44, 0.52)
    c = mixc(chip, c, rc); c = mixc(bare, c, STEEL)
    soot = clamp(ramp(noise_(pos(off=(1, 8, 3)), 1.5, 4, 0.6), 0.48, 0.70) * 0.72 + ramp(streak2, 0.60, 0.80) * 0.30 * ramp(a, 0.95, 0.4))
    dust = ramp(Nn[2], 0.55, 0.95) * ramp(mid, 0.38, 0.62) * 0.45
    c = mixc(dust, c, (0.16, 0.125, 0.085)); c = grime(c, a, 0.16, soot)
    any_ = mx(mx(rust, spots), chip)
    return finishmat(m, c, 0.62 + any_ * 0.26 - bare * 0.42 + soot * 0.15 + (fine - 0.5) * 0.12, bare * 0.85,
                     (1.0 - any_) * 0.55 + any_ * rn * 0.55 + fine * 0.08 + mid * 0.25, 0.75, 0.022)


def rustmat(name, dark=1.0, steel=0.55):
    m = new(name); v = pos(); a = ao(); e = edge(); c, rn = rustcol(v); mid = noise_(v, 4.5, 5, 0.6); fine = noise_(v, 30, 3)
    c = shade(c, 0.85 * dark + 0.3 * (fine - 0.4)); old = ramp(noise_(pos(off=(4, 4, 9)), 1.9, 4), 0.50, 0.62)
    c = mixc(old * 0.75, c, (0.040, 0.034, 0.030))      # 아직 검은 쇠가 남은 자리
    b = ramp(ramp(e, 0.02, 0.2) * 0.6 + mid * 0.5, 0.60, 0.72) * steel
    c = grime(mixc(b, c, STEEL), a, 0.20)
    return finishmat(m, c, 0.88 - b * 0.45 - old * 0.18, clamp(b * 0.9 + old * 0.25), rn * 0.8 + fine * 0.2 + mid * 0.4, 0.8, 0.02)


def steelmat(name, base, bright, rustk, mud=False):
    m = new(name); P, Nn = geo(); v = pos(); a = ao(); e = edge(0.03); mid = noise_(v, 5, 6, 0.65); fine = noise_(v, 34, 3)
    scr = noise_(pos(3, 40, 6), 2.2, 2, 0.5); rc, rn = rustcol(v)
    c = mixc(ramp(mid, 0.35, 0.66), base, tuple(q * 1.7 for q in base)); r = ramp(mid * 0.55 + noise_(v, 1.8, 3) * 0.5 + ramp(a, 0.7, 0.2) * 0.12 + rustk, 0.56, 0.64)
    c = mixc(r, c, rc); s = clamp(ramp(e, 0.02, 0.18) * ramp(mid, 0.36, 0.52) + ramp(scr, 0.68, 0.74) * 0.5) * (1.0 - r * 0.6)
    c = mixc(s, c, bright); c = grime(c, a, 0.25)
    if mud:
        k = ramp(P[2] + (mid - 0.5) * 0.5, -2.92, -3.15) * 0.75
        c = mixc(k, c, (0.075, 0.055, 0.038))
    return finishmat(m, c, 0.50 + r * 0.38 - s * 0.16 + (fine - 0.5) * 0.15, clamp(0.85 - r * 0.85), rn * r * 0.6 + mid * 0.35 + fine * 0.15, 0.6, 0.02)


def clothmat(name, base, dirt=(0.060, 0.047, 0.034), oil=0.8, cl=6.0):
    m = new(name); P, Nn = geo(); v = pos(); a = ao(0.3); big = noise_(v, 2.0, 4, 0.6, 0.3); mid = noise_(v, cl, 5, 0.6); fine = noise_(v, 60, 2)
    wv = X._m("SINE", P[2] * 210.0) * X._m("SINE", (P[0] + P[1]) * 210.0)
    wr = noise_(pos(3, 3, 9), 1.6, 3, 0.5, 1.2)      # 가로 주름
    c = shade(base, 0.72 + mid * 0.6 + wv * 0.05); c = mixc(ramp(big, 0.40, 0.60) * 0.85, c, dirt)
    c = mixc(ramp(noise_(pos(off=(9, 3, 3)), 2.8, 4), 0.55, 0.64) * oil, c, (0.012, 0.011, 0.010))
    c = grime(mixc(ramp(edge(0.03), 0.05, 0.3) * 0.35, c, (0.17, 0.155, 0.13)), a, 0.2)
    return finishmat(m, c, 0.93 - 0.05 * fine, mid * 0.0, wr * 1.2 + mid * 0.4 + wv * 0.05 + fine * 0.08, 0.8, 0.03)


def skinmat():
    m = new("Skin"); P, Nn = geo(); v = pos(); a = ao(0.22); big = noise_(v, 3.2, 4, 0.6); mid = noise_(v, 11, 5, 0.62); fine = noise_(v, 55, 3)
    vein = ramp(cracks(pos(1, 1, 0.55, (0, 0, 0)), 5.5) + (mid - 0.5) * 0.10, 0.045, 0.0)
    c = mixc(ramp(mid, 0.36, 0.66), (0.155, 0.092, 0.070), (0.30, 0.205, 0.155)); c = mixc(ramp(big, 0.50, 0.66) * 0.7, c, (0.20, 0.050, 0.032))      # 덴 자리
    c = mixc(vein * 0.45, c, (0.055, 0.030, 0.038)); c = mixc(ramp(noise_(pos(off=(5, 5, 1)), 4.4, 5, 0.65), 0.53, 0.68) * 0.8, c, (0.024, 0.019, 0.016))      # 그을음
    c = shade(c, 0.85 + 0.3 * fine); c = grime(c, a, 0.10)
    return finishmat(m, c, 0.66 - 0.2 * ramp(big, 0.5, 0.66) + 0.1 * fine, fine * 0.0, mid * 0.6 + vein * 0.5 + fine * 0.18, 0.7, 0.018)


def helmetmat():
    m = new("Helmet"); P, Nn = geo(); v = pos(); a = ao(0.18); e = edge(0.02); mid = noise_(v, 7, 5, 0.6); fine = noise_(v, 45, 3); big = noise_(v, 3.0, 4)
    crack = ramp(cracks(pos(1, 1, 1, (0.3, 0.1, 0)), 3.1) + (mid - 0.5) * 0.035, 0.012, 0.004) * ramp(big, 0.47, 0.53)
    c = mixc(ramp(big, 0.35, 0.7), (0.62, 0.595, 0.52), (0.50, 0.445, 0.33)); c = shade(c, 0.9 + 0.2 * mid)
    dr = ramp(noise_(pos(17, 17, 1.6), 1.5, 4), 0.56, 0.74) * 0.55
    c = mixc(dr, c, (0.12, 0.075, 0.040)); c = mixc(ramp(mid * 0.7 + fine * 0.35 + ramp(e, 0.02, 0.2) * 0.25, 0.66, 0.76) * 0.8, c, (0.115, 0.100, 0.082))
    c = mixc(ramp(noise_(pos(off=(2, 6, 2)), 4.0, 4), 0.56, 0.70) * 0.72, c, (0.030, 0.026, 0.022)); c = mixc(crack, c, (0.012, 0.010, 0.010))
    return finishmat(m, grime(c, a, 0.25), 0.55 + mid * 0.3, mid * 0.0, 1.0 - crack + mid * 0.12 + fine * 0.05, 0.6, 0.015)


def darkmat():
    m = new("Dark"); v = pos(); n = noise_(v, 6, 5); c = mixc(ramp(n, 0.4, 0.7), (0.007, 0.007, 0.007), (0.030, 0.022, 0.016))
    return finishmat(m, c, 0.75 + n * 0.3, n * 0.0, n, 0.5, 0.02)


def scrawl():
    """날짜 빗금 + DAY 112 (손으로 긁어 쓴 흰 분필·긁힌 자국) → 흑백 그림 두 장"""
    from importlib import util
    return [os.path.join(OUT, n) for n in ("scrawl_side.png", "scrawl_front.png", "stencil.png")]


def materials():
    side, front, sten = scrawl()
    def cabmarks(c, P, Nn, mid, fine):
        wear = ramp(mid + fine * 0.25, 0.80, 0.60)
        d = decal(side, (P[1] + 0.58) * (1 / 1.30), (P[2] + 0.56) * (1 / 0.74)) * ramp(Nn[0], 0.45, 0.6)          # 왼 옆구리 (+x): 뒤(+y)가 오른쪽
        f1 = decal(front, (P[0] - 0.42) * (1 / 0.46), (P[2] + 0.52) * (1 / 0.72)) * ramp(Nn[1], -0.4, -0.6)       # 앞 아래 왼쪽
        f2 = decal(front, (P[0] + 0.92) * (1 / 0.46), (P[2] + 0.52) * (1 / 0.72)) * ramp(Nn[1], -0.4, -0.6)
        s = decal(sten, (0.80 - P[0]) * (1 / 1.5), (P[2] + 0.62) * (1 / 1.0)) * ramp(Nn[1], 0.5, 0.7)             # 뒤 균형추 글씨
        c = mixc(s * wear, c, (0.025, 0.024, 0.022))
        return mixc(clamp(d + f1 + f2) * ramp(mid + fine * 0.2, 0.86, 0.66), c, (0.56, 0.53, 0.45))
    Y, YF = (0.36, 0.175, 0.030), (0.43, 0.270, 0.095)
    return {
        ("Cab", "Paint"): paint("CabPaint", Y, YF, 0.016, None, cabmarks),
        ("*", "Paint"): paint("Paint", Y, YF, 0.022),
        ("RightHand", "Paint"): paint("PaintHaz", Y, YF, -0.01, lambda P, Nn: ramp(P[2], -0.78, -0.84)),
        ("*", "Mega"): paint("Mega", (0.24, 0.026, 0.016), (0.30, 0.075, 0.045), 0.0),
        ("*", "Rust"): rustmat("Rust"), ("*", "Steel"): steelmat("Steel", (0.045, 0.043, 0.041), (0.26, 0.25, 0.235), 0.02, True),
        ("*", "Hook"): steelmat("Hook", (0.115, 0.110, 0.104), (0.46, 0.45, 0.43), -0.035),
        ("*", "Cloth"): clothmat("Cloth", (0.052, 0.062, 0.075)), ("*", "Vest"): clothmat("Vest", (0.40, 0.105, 0.018), (0.095, 0.045, 0.022), 0.75),
        ("*", "Strip"): clothmat("Strip", (0.33, 0.33, 0.29), (0.12, 0.10, 0.075), 0.6), ("*", "Skin"): skinmat(), ("*", "Helmet"): helmetmat(), ("*", "Dark"): darkmat()}


def bake(a):
    import time
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    M = materials(); src = group(a); dup = []
    for o in src:
        d = o.copy(); d.data = o.data.copy(); d.name = "BAKE_" + o.name; sc.collection.objects.link(d); d.data.materials.clear()
        part, key = o.name.split("__"); d.data.materials.append(M.get((a, key)) or M.get((part, key)) or M["*", key]); dup.append(d); o.hide_render = True
    only(dup); bpy.ops.object.join(); J = bpy.context.view_layer.objects.active
    fl = bpy.data.objects.get("Cube")
    for ch, smp in (("Color", 24), ("Normal", 12), ("Roughness", 12), ("Metalness", 12)):
        t0 = time.time()
        im = bpy.data.images.new("%s_%s" % (a, ch), SIZE, SIZE, alpha=False); im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        for s in J.material_slots:
            nt = s.material.node_tree; nt.links.new(nt.nodes["OUT_" + ch].outputs[0], nt.nodes["MATOUT"].inputs[0]); t = nt.nodes["TARGET"]; t.image = im; nt.nodes.active = t
        sc.cycles.samples = smp; sc.render.bake.margin = 6; sc.render.bake.normal_space = 'TANGENT'
        only([J]); bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
        im.filepath_raw = os.path.join(OUT, "%s_%s.png" % (a, ch)); im.file_format = 'PNG'; im.save()
        print("BAKED %s_%s %.0f초" % (a, ch, time.time() - t0), flush=True)


def fbx():
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and "__" in o.name and not o.name.startswith("BAKE")]
    T = {}
    for o in objs:
        c = [v.co for v in o.data.vertices]; lo = [min(v[i] for v in c) for i in range(3)]; hi = [max(v[i] for v in c) for i in range(3)]
        T[o.name] = {"c": [round(-(lo[0] + hi[0]) / 2, 4), round((lo[2] + hi[2]) / 2, 4), round((lo[1] + hi[1]) / 2, 4)],
                     "s": [round(hi[0] - lo[0], 4), round(hi[2] - lo[2], 4), round(hi[1] - lo[1], 4)], "a": atlas_of(o.name)}
    json.dump(T, open(os.path.join(OUT, "parts.json"), "w"), indent=0)
    only(objs)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Foreman3.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    print("FBX", len(objs), max(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs))


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    if A[0] == "prep":
        prep()
    elif A[0] == "bake":
        for a in A[1:]:
            bake(a)
    elif A[0] == "fbx":
        fbx()
