# Town2 ⑦-6c 고인 물웅덩이 키트 Kit11 (덧씌우는 납작 메시 + 아틀라스 1장 공유).
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/puddle_build.py -- <단계...>
#   단계: build | bake | prev | export | all (= build bake prev export)
# 원리 (2026-12-12):
#   - 판 높이 Z0 = 0.016 (차도 윗면 기준; 차선 페인트 윗면 +0.0105, Kit4 균열 +0.0055 보다 위 → z-fighting 없음).
#   - 꼭짓점 속성 M.r = 부호 거리장 d (스터드, 0.5 + d/4 로 저장): d > 0 물, 0..-RIM 젖은 띠(반투명 어두운 색), 그 밖 알파 0.
#     물 = 불투명·거칠기 0.03 (하늘 반사, Lighting EnvironmentSpecularScale 1) · 흙탕 회갈색 · 물가에 마른 흙 띠.
#     젖은 띠는 "어둡게 하는 색" 만 (알파 0.3~0.55) → 아스팔트·보도 어디든 맞음.
#   - 격자 메시 (간격 GRID), 네 꼭짓점 모두 d < -RIM-0.15 인 칸은 지움.
#   - 도랑(PD_Gutter_*): 원점 = 연석 선 가운데, 연석 쪽 = Blender +Y (그 변은 곧게 잘림), 물은 −Y 쪽.
# Blender 좌표: z 위, 1 단위 = 1 스터드. 오브젝트 원점 = 웅덩이 가운데 (도랑은 연석 선) 바닥.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, noise

OUT = "D:\\god\\exports\\puddle\\"
BLEND = OUT + "puddle_kit.blend"
TEX = 2048
Z0 = 0.016
GRID = 0.3
RIM = 0.9             # 젖은 띠 폭 (스터드)
DMAP = 4.0            # 저장 배율: M.r = 0.5 + d / DMAP

# 이름, 덩어리 [(cx, cy, a, b, 각도°)], 섬 [(cx, cy, a, b, 각도°)], 노이즈 폭, 시드, 도랑 여부
KIT = [
    ("PD_Small_A", [(0, 0, 1.3, 0.95, 10), (0.9, 0.35, 0.7, 0.55, 0)], [], 0.22, 11, False),
    ("PD_Small_B", [(0, 0, 1.0, 0.8, -20), (-0.8, -0.3, 0.75, 0.5, 30), (0.75, 0.2, 0.45, 0.4, 0)], [], 0.2, 23, False),
    ("PD_Mid_A", [(0, 0, 2.4, 1.5, 5), (1.6, -0.6, 1.1, 0.8, -25), (-1.7, 0.5, 0.9, 0.7, 20)], [], 0.32, 37, False),
    ("PD_Mid_B", [(0, 0, 2.8, 1.9, -8), (-2.0, -0.9, 1.0, 0.8, 0)], [(0.7, 0.3, 0.55, 0.35, 30)], 0.34, 41, False),
    ("PD_Large_A", [(0, 0, 3.8, 2.3, 0), (2.6, 1.0, 1.5, 1.1, 25), (-2.9, -0.8, 1.6, 1.2, -15)],
     [(-0.9, 0.4, 0.8, 0.45, 15), (1.5, -0.7, 0.5, 0.35, -30), (-2.6, -0.9, 0.35, 0.3, 0)], 0.4, 53, False),
    ("PD_Gutter_A", [(0, -0.2, 4.6, 0.85, 0), (2.8, -0.35, 1.6, 0.9, 0), (-3.1, -0.25, 1.3, 0.7, 0)], [], 0.18, 61, True),
    ("PD_Gutter_B", [(0, -0.3, 6.6, 1.05, 0), (-3.5, -0.5, 2.2, 1.2, 0), (4.2, -0.2, 1.8, 0.8, 0)], [(1.2, -0.75, 0.45, 0.25, 0)], 0.2, 73, True),
    ("PD_Rut_A", [(-0.3, 2.6, 3.6, 0.42, 2), (2.6, 2.55, 1.2, 0.34, 0), (0.4, -2.6, 3.0, 0.4, -2), (-2.6, -2.55, 1.1, 0.3, 0)], [], 0.12, 89, False),
]


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pnoise(x, y, seed, f=1.0, oct=3):
    return noise.fractal(Vector((x * f, y * f, seed * 3.17)), 0.5, 2.0, oct, noise_basis='PERLIN_ORIGINAL')


def ell(x, y, cx, cy, a, b, ang):
    """타원 근사 부호 거리 (안 +, 스터드)."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = x - cx, y - cy
    u, v = dx * c + dy * s, -dx * s + dy * c
    rn = math.sqrt((u / a) ** 2 + (v / b) ** 2)
    return (1.0 - rn) * min(a, b) if rn < 1 else (1.0 - rn) * math.sqrt(a * b)


def field(x, y, blobs, isl, amp, seed):
    d = max(ell(x, y, *bl) for bl in blobs)
    for bl in isl:
        d = min(d, -ell(x, y, *bl))
    d += amp * pnoise(x, y, seed, 0.55, 3) + amp * 0.35 * pnoise(x, y, seed + 7, 1.8, 2)
    return d


def build_puddle(name, blobs, isl, amp, seed, gutter):
    xs0 = min(b[0] - max(b[2], b[3]) for b in blobs) - RIM - 0.8
    xs1 = max(b[0] + max(b[2], b[3]) for b in blobs) + RIM + 0.8
    ys0 = min(b[1] - max(b[2], b[3]) for b in blobs) - RIM - 0.8
    ys1 = 0.0 if gutter else max(b[1] + max(b[2], b[3]) for b in blobs) + RIM + 0.8
    nx = int(math.ceil((xs1 - xs0) / GRID))
    ny = int(math.ceil((ys1 - ys0) / GRID))
    bm = bmesh.new()
    lm = bm.loops.layers.float_color.new("M")
    vv, dd = {}, {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = xs0 + (xs1 - xs0) * i / nx
            y = ys0 + (ys1 - ys0) * j / ny
            d = field(x, y, blobs, isl, amp, seed)
            if gutter:   # 연석 쪽으로 물이 붙음 (연석 0.4 안에선 물 쪽으로 당김)
                d += 0.35 * sstep(-0.6, 0.0, y)
            dd[(i, j)] = d
    cut = -RIM - 0.15
    for i in range(nx):
        for j in range(ny):
            cs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(dd[c] < cut for c in cs):
                continue
            fv = []
            for c in cs:
                if c not in vv:
                    x = xs0 + (xs1 - xs0) * c[0] / nx
                    y = ys0 + (ys1 - ys0) * c[1] / ny
                    vv[c] = bm.verts.new((x, y, Z0))
                fv.append(vv[c])
            f = bm.faces.new(fv)
            for lp, c in zip(f.loops, cs):
                d = dd[c]
                lp[lm] = (min(1, max(0, 0.5 + d / DMAP)), 0, 0, 1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- UV 아틀라스 (위에서 투영, 선반 채우기)
def atlas_uv(obs):
    items = []
    for ob in obs:
        xs = [v.co.x for v in ob.data.vertices]
        ys = [v.co.y for v in ob.data.vertices]
        items.append((ob, min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
    pad = 0.2
    best = None
    for W in [x * 0.25 for x in range(40, 200)]:
        x = y = rowh = 0.0
        place = []
        for it in sorted(items, key=lambda t: -t[4]):
            w, h = it[3] + pad, it[4] + pad
            if x + w > W:
                x, y, rowh = 0.0, y + rowh, 0.0
            place.append((it, x, y))
            x += w
            rowh = max(rowh, h)
        S = max(W, y + rowh)
        if best is None or S < best[0]:
            best = (S, place)
    S, place = best
    for (ob, x0, y0, w, h), px, py in place:
        me = ob.data
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = ((px + pad / 2 + co.x - x0) / S, (py + pad / 2 + co.y - y0) / S)
    return S


# ---------------------------------------------------------------- 셰이더 (절차적 → 굽기)
def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def build_material():
    mat = bpy.data.materials.get("PD_Bake") or bpy.data.materials.new("PD_Bake")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial")
    tc = node(nt, "ShaderNodeTexCoord")
    oi = node(nt, "ShaderNodeObjectInfo")
    sh = node(nt, "ShaderNodeVectorMath", operation="SCALE")
    L(oi.outputs["Random"], sh.inputs["Scale"])
    one = node(nt, "ShaderNodeCombineXYZ", X=91.0, Y=57.0, Z=13.0)
    L(one.outputs[0], sh.inputs[0])
    P = node(nt, "ShaderNodeVectorMath", operation="ADD")
    L(tc.outputs["Object"], P.inputs[0]); L(sh.outputs[0], P.inputs[1])
    P = P.outputs[0]
    am = node(nt, "ShaderNodeAttribute", attribute_name="M")
    sm = node(nt, "ShaderNodeSeparateColor"); L(am.outputs["Color"], sm.inputs[0])

    def noi(scale, detail=4, rough=0.55):
        n = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        L(P, n.inputs["Vector"])
        return n.outputs["Fac"]

    def vor(scale, rand=1.0):
        n = node(nt, "ShaderNodeTexVoronoi", feature="F1")
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        L(P, n.inputs["Vector"])
        return n

    def math_(op, a, b=None):
        n = node(nt, "ShaderNodeMath", operation=op)
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L(x, n.inputs[k])
        return n.outputs[0]

    def mr(x, a, b, c=0.0, d=1.0):
        n = node(nt, "ShaderNodeMapRange", clamp=True)
        L(x, n.inputs["Value"])
        n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c; n.inputs["To Max"].default_value = d
        return n.outputs["Result"]

    def mixc(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MIX", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(x, tuple):
                sock.default_value = (*x, 1.0)
            else:
                L(x, sock)
        return n.outputs[2]

    def mixf(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="FLOAT", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[2], a), (n.inputs[3], b)):
            if isinstance(x, (int, float)):
                sock.default_value = x
            else:
                L(x, sock)
        return n.outputs[0]

    # 거리장 d (스터드) + 고운 노이즈로 물가 흐트림
    D = math_("MULTIPLY", math_("SUBTRACT", sm.outputs[0], 0.5), DMAP)
    D = math_("ADD", D, math_("MULTIPLY", math_("SUBTRACT", noi(3.5, 5, 0.6), 0.5), 0.16))
    WATER = mr(D, -0.015, 0.015)                         # 물 (1)
    SILT = math_("MULTIPLY", mr(D, -0.16, -0.05), mr(D, -0.03, -0.06))   # 물가 마른 흙 띠
    SILT = math_("MULTIPLY", SILT, mr(noi(1.6, 3), 0.42, 0.62, 0.0, 0.8))
    WET = mr(D, -RIM, -0.02)                             # 젖은 정도 (1 = 물가)
    # 물: 흙탕 회갈, 깊은 곳 조금 더 어둡고, 바닥 골재 희미하게
    deep = mr(D, 0.0, 0.9)
    agg = vor(30.0)
    agg_dot = mr(agg.outputs["Distance"], 0.0, 0.17, 1.0, 0.0)
    wat = mixc(deep, (0.03, 0.028, 0.023), (0.017, 0.017, 0.016))
    wat = mixc(mr(noi(0.9, 3), 0.35, 0.65), wat, (0.026, 0.025, 0.021))
    wat = mixc(math_("MULTIPLY", agg_dot, math_("SUBTRACT", 1.0, deep)), wat, (0.036, 0.034, 0.029))
    # 물에 뜬 작은 부스러기 (드묾)
    spk = vor(9.0)
    spk_m = math_("MULTIPLY", mr(spk.outputs["Distance"], 0.0, 0.05, 1.0, 0.0), mr(noi(2.0, 2), 0.58, 0.62))
    wat = mixc(spk_m, wat, (0.07, 0.055, 0.035))
    # 마른 흙 띠 · 젖은 띠
    silt_c = mixc(mr(noi(6.0, 3), 0.3, 0.7), (0.085, 0.078, 0.064), (0.115, 0.104, 0.085))
    wet_c = (0.008, 0.008, 0.008)
    col = mixc(SILT, wet_c, silt_c)
    col = mixc(WATER, col, wat)
    # 알파: 물 1, 흙 띠 0.6, 젖은 띠 0.5 → 0 (노이즈로 흐트림)
    wet_a = math_("MULTIPLY", math_("POWER", WET, 0.9), mr(noi(1.4, 4), 0.25, 0.7, 0.12, 0.42))
    al = math_("MAXIMUM", wet_a, math_("MULTIPLY", SILT, 0.4))
    al = math_("MAXIMUM", al, WATER)
    # 거칠기
    rough = mixf(WET, 0.85, 0.42)
    rough = mixf(SILT, rough, 0.9)
    rough = mixf(WATER, rough, mixf(spk_m, 0.03, 0.6))
    # 노멀: 물은 아주 약한 잔물결, 흙 띠는 마른 흙결
    hgt = math_("MULTIPLY", math_("ADD", noi(14.0, 3), math_("MULTIPLY", noi(4.0, 2), 0.6)), 0.0025)
    hgt = mixf(SILT, hgt, math_("MULTIPLY", noi(10.0, 4), 0.02))
    hgt = mixf(math_("SUBTRACT", 1.0, math_("MAXIMUM", WATER, SILT)), hgt,
               math_("ADD", math_("MULTIPLY", agg_dot, 0.006), math_("MULTIPLY", noi(5.0, 4), 0.006)))
    bump = node(nt, "ShaderNodeBump", invert=False)
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 1.0
    L(hgt, bump.inputs["Height"])
    bsdf = node(nt, "ShaderNodeBsdfPrincipled")
    L(col, bsdf.inputs["Base Color"]); L(rough, bsdf.inputs["Roughness"])
    L(al, bsdf.inputs["Alpha"])
    L(bump.outputs["Normal"], bsdf.inputs["Normal"])
    outs = {"Color": col, "Rough": rough, "Alpha": al}
    for k, s in outs.items():
        e = node(nt, "ShaderNodeEmission")
        e.name = "OUT_" + k
        L(s, e.inputs["Color"])
    nb = nt.nodes.new("ShaderNodeBsdfPrincipled"); nb.name = "OUT_Normal"
    L(bump.outputs["Normal"], nb.inputs["Normal"])
    bsdf.name = "PREVIEW"
    L(bsdf.outputs[0], out.inputs["Surface"])
    tgt = nt.nodes.new("ShaderNodeTexImage"); tgt.name = "BAKE_TARGET"
    return mat


# ---------------------------------------------------------------- 단계
def do_build():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    obs = [build_puddle(*k) for k in KIT]
    S = atlas_uv(obs)
    mat = build_material()
    x = 0.0
    for ob in obs:
        ob.data.materials.append(mat)
        xs = [v.co.x for v in ob.data.vertices]
        ob.location.x = x - min(xs)
        x += max(xs) - min(xs) + 1.0
    for ob in obs:
        xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print("RES %s tris %d  x %.2f..%.2f  y %.2f..%.2f" % (ob.name, tris, min(xs), max(xs), min(ys), max(ys)))
    print("ATLAS %.2f studs -> %.0f px/stud" % (S, TEX / S))


def do_bake():
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'
    sc.render.bake.margin = 6
    sc.render.bake.normal_space = 'TANGENT'
    obs = [o for o in sc.objects if o.name.startswith("PD_")]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True); o.hide_render = False
    bpy.context.view_layer.objects.active = obs[0]
    nt = bpy.data.materials["PD_Bake"].node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tgt = nt.nodes["BAKE_TARGET"]
    imgs = {}
    for ch in ("Color", "Alpha", "Rough", "Normal"):
        im = bpy.data.images.new("PD_" + ch, TEX, TEX, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        im.generated_color = (0.5, 0.5, 1.0, 1.0) if ch == "Normal" else (0.0, 0.0, 0.0, 1.0)
        tgt.image = im; nt.nodes.active = tgt
        nt.links.new(nt.nodes["OUT_" + ch].outputs[0], out.inputs["Surface"])
        sc.cycles.samples = 4
        bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
        imgs[ch] = im
        print("BAKED", ch)
    nt.links.new(nt.nodes["PREVIEW"].outputs[0], out.inputs["Surface"])
    import array
    n = TEX * TEX * 4
    c = array.array('f', [0.0]) * n; imgs["Color"].pixels.foreach_get(c)
    a = array.array('f', [0.0]) * n; imgs["Alpha"].pixels.foreach_get(a)
    for i in range(0, n, 4):
        c[i + 3] = a[i]
    rgba = bpy.data.images.new("PD_ColorA", TEX, TEX, alpha=True)
    rgba.colorspace_settings.name = "sRGB"
    rgba.pixels.foreach_set(c)
    os.makedirs(OUT, exist_ok=True)
    for im, fn in ((rgba, "Puddle_Color"), (imgs["Normal"], "Puddle_Normal"), (imgs["Rough"], "Puddle_Roughness")):
        im.filepath_raw = OUT + fn + ".png"; im.file_format = 'PNG'
        im.save()
    print("SAVED 3 png")


def do_prev():
    """구운 텍스처로 미리보기 (아스팔트 판 + 도랑 옆 연석, Cycles)."""
    sc = bpy.context.scene
    mat = bpy.data.materials.get("PD_Prev") or bpy.data.materials.new("PD_Prev")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")

    def img(fn, cs):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(OUT + fn + ".png", check_existing=True)
        t.image.colorspace_settings.name = cs
        return t
    c = img("Puddle_Color", "sRGB"); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    r = img("Puddle_Roughness", "Non-Color"); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    nm = img("Puddle_Normal", "Non-Color"); nn = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nm.outputs["Color"], nn.inputs["Color"]); nt.links.new(nn.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], o.inputs["Surface"])
    obs = [x for x in sc.objects if x.name.startswith("PD_")]
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(mat)
    xmax = max(ob.location.x + max(v.co.x for v in ob.data.vertices) for ob in obs)
    # 아스팔트 판 (노이즈로 결)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(xmax / 2, -2, 0))
    pl = bpy.context.active_object; pl.scale = (xmax + 10, 22, 1)
    pm = bpy.data.materials.new("Road"); pm.use_nodes = True
    pb = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tn = pm.node_tree.nodes.new("ShaderNodeTexNoise"); tn.inputs["Scale"].default_value = 60
    cr = pm.node_tree.nodes.new("ShaderNodeMapRange")
    cr.inputs["To Min"].default_value = 0.045; cr.inputs["To Max"].default_value = 0.07
    pm.node_tree.links.new(tn.outputs["Fac"], cr.inputs["Value"])
    pm.node_tree.links.new(cr.outputs["Result"], pb.inputs["Base Color"])
    pb.inputs["Roughness"].default_value = 0.9
    pl.data.materials.append(pm)
    # 도랑 변형 옆 연석 (y 0 위쪽)
    curbs = []
    for ob in obs:
        if "Gutter" in ob.name:
            xs = [v.co.x for v in ob.data.vertices]
            bpy.ops.mesh.primitive_cube_add(size=1, location=(ob.location.x + (min(xs) + max(xs)) / 2, 0.75, 0.25))
            cb = bpy.context.active_object; cb.scale = (max(xs) - min(xs) + 1, 1.5, 0.5)
            cm = bpy.data.materials.new("Curb"); cm.use_nodes = True
            next(n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.25, 0.24, 0.22, 1)
            cb.data.materials.append(cm); curbs.append(cb)
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.0
    so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.2, 0.6)
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    sky = w.node_tree.nodes.new("ShaderNodeTexSky") if False else None
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.55, 0.58, 0.6, 1)
    sc.world = w
    cam = bpy.data.cameras.new("Cam"); cam.lens = 30
    co = bpy.data.objects.new("Cam", cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1800, 600
    sc.cycles.samples = 32
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.view_settings.view_transform = 'Standard'
    for tag, loc, rot in (("top", (xmax / 2, -2, 30), (0, 0, 0)), ("eye", (xmax / 2, -24, 5.5), (math.radians(80), 0, 0))):
        co.location = loc; co.rotation_euler = rot
        if tag == "top":
            cam.type = 'ORTHO'; cam.ortho_scale = xmax + 4
        else:
            cam.type = 'PERSP'
        sc.render.filepath = OUT + "prev_%s.png" % tag
        bpy.ops.render.render(write_still=True)
        print("PREV", tag)
    for x in [pl] + curbs:
        bpy.data.objects.remove(x, do_unlink=True)
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials["PD_Bake"])


def do_export():
    obs = [o for o in bpy.context.scene.objects if o.name.startswith("PD_")]
    plain = bpy.data.materials.get("PD_Plain") or bpy.data.materials.new("PD_Plain")
    keep = {}
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        keep[o.name] = (list(o.data.materials), o.location.copy())
        o.data.materials.clear(); o.data.materials.append(plain)
        o.location = (0, 0, 0)
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = OUT + "Puddle_Kit11.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    for o in obs:
        mats, loc = keep[o.name]
        o.data.materials.clear()
        for m in mats:
            o.data.materials.append(m)
        o.location = loc
    print("EXP", path, len(obs))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in args:
        args = ["build", "bake", "prev", "export"]
    os.makedirs(OUT, exist_ok=True)
    if "build" not in args and os.path.exists(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    import traceback
    try:
        if "build" in args:
            do_build()
        if "bake" in args:
            do_bake()
        if "prev" in args:
            do_prev()
        if "export" in args:
            do_export()
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    except Exception:
        traceback.print_exc()
