# 양손 경량(TwoHandedLight) 성유물 아이콘 5개 (2026-12-02) — 기존 성유물 아이콘(scripts/spear_relic_icons.py)과 같은 스타일:
# 빛나는 룬이 새겨진 회색 돌판 + 가장자리 빛 + 주변 반짝이. 양손 경량 색 = 흰 + 파랑.
# 사용자 규칙: 같은 무기 종류는 같은 비석 → 5개 모두 같은 오벨리스크(금색 받침·띠), 새김 무늬만 스킬마다 다름.
# 무늬는 3D 시안(docs/relic_design/*_3d.html, 사용자 확인)을 옮김.
#   섬광 베기: 사선으로 가르는 한 줄기 빛 + 잔상 두 줄 + 끝 반짝임
#   초승달 베기: 160도 초승달 + 안쪽 궤적 + 바깥으로 밀어내는 꺾쇠 셋
#   삼연참: 아래에서 위로 엇갈린 베기 둘 + 120도 호 + 위로 꺾쇠 둘 + 점 셋
#   칼날 폭풍: 날아가는 초승달 둘 + 꿰뚫는 세로 길 + X자 + 꺾쇠 셋
#   환영 칼날: 진짜 검 + 흐린 잔상 검 + 베기 고리 + 터지는 파편 + 잔상으로 들어가는 화살표
# 실행: D:\blender.exe -b --factory-startup --python D:\god\scripts\twohandedlight_relic_icons.py
#   → exports/icons/Relic_<id>.png (512x512, 투명 배경)
import bpy, bmesh, math, os, random
from mathutils import Vector

OUT = r"D:\god\exports\icons"
SIZE = 512
# v3 (2026-12-02 사용자): 비석은 기존 성유물 그림(130318329623590)을 그대로 쓰고 무늬만 바꿈 →
#   환경 변수 RELIC_GLYPH_ONLY=1 이면 비석·반짝이 없이 무늬만 1024 로 렌더 (exports/icons/glyph/Glyph_<id>.png),
#   합성은 scripts/twohandedlight_relic_v3.py
GLYPH_ONLY = os.environ.get("RELIC_GLYPH_ONLY") == "1"
if GLYPH_ONLY:
    OUT = os.path.join(OUT, "glyph")
    SIZE = 1024
os.makedirs(OUT, exist_ok=True)
BLUE = (0.22, 0.52, 1.0, 1)
BLUE_SOFT = (0.66, 0.82, 1.0, 1)
CORE = (0.9, 0.95, 1.0, 1)
RIM = (0.38, 0.62, 1.0, 1)

# 무늬 좌표(3D 시안의 비석 앞면 좌표) → 아이콘 좌표
G = 0.8
GLYPH_Y = -0.1


def clear():
    for o in list(bpy.data.objects):
        if o.type not in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)


def setup():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    # 기존 성유물 아이콘과 같게 Standard (AgX 는 발광 파랑이 빠져 보임)
    sc.view_settings.view_transform = "Standard"
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0  # 2.2 → 2.0: 가방 칸에 꽉 차 보이게 (사용자 2026-12-02)
    cam = bpy.data.objects.new("Cam", cam_data)
    cam.location = (0, 0, 6)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.lights.new("Key", "SUN")
    sun.energy = 2.4
    sun.angle = math.radians(8)
    so = bpy.data.objects.new("Key", sun)
    so.rotation_euler = (math.radians(35), math.radians(-30), math.radians(-20))
    sc.collection.objects.link(so)
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.6, 0.65, 0.7, 1)
    bg.inputs[1].default_value = 0.22
    sc.world = w


def mat_stone(seed):
    m = bpy.data.materials.new("Stone%d" % seed)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.6
    try:
        nz.noise_dimensions = "4D"
        nz.inputs["W"].default_value = seed * 1.7
    except Exception:
        pass
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.07, 0.075, 0.08, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.34, 0.35, 0.37, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_gold():
    m = bpy.data.materials.new("Gold")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.68, 0.28, 1)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.35
    # 주변이 어두워 금속이 검게 보이지 않게 약한 자체 발광
    for name in ("Emission Color", "Emission"):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = (0.85, 0.6, 0.25, 1)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.18
    return m


def mat_flat(color, rough=1.0):
    m = bpy.data.materials.new("Flat")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    return m


def mat_glow(color, strength, alpha):
    m = bpy.data.materials.new("Glow")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = color
    e.inputs["Strength"].default_value = strength
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


def link(me, name, mat):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def poly(points, z, mat, name="Poly"):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], z)) for p in points]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    bm.to_mesh(me)
    bm.free()
    return link(me, name, mat)


def block(x0, x1, y0, y1, z0, z1, mat, name="Block"):
    """금 장식 판: 얇은 상자 + 모서리 깎기"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
        v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    bm.to_mesh(me)
    bm.free()
    ob = link(me, name, mat)
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 2
    return ob


def jitter_outline(points, amount, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(len(points)):
        a = Vector(points[i])
        b = Vector(points[(i + 1) % len(points)])
        for k in range(4):
            p = a.lerp(b, k / 4)
            out.append((p.x + rnd.uniform(-amount, amount), p.y + rnd.uniform(-amount, amount)))
    return out


# 양손 경량 공통 비석: 납작한 오벨리스크 (아래 넓고 위로 좁아지다 뾰족)
OBELISK = [(0.0, 0.93), (0.245, 0.56), (0.335, -0.78), (0.12, -0.8), (-0.12, -0.8), (-0.335, -0.78), (-0.245, 0.56)]
STONE_SEED = 21  # 같은 비석이 되게 5개 모두 같은 씨앗


def stone(depth=0.22):
    pts = jitter_outline(OBELISK, 0.014, STONE_SEED)
    me = bpy.data.meshes.new("Stone")
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], 0)) for p in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0, 0, -depth))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = link(me, "Stone", mat_stone(STONE_SEED))
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.05
    bev.segments = 3
    bev.limit_method = "ANGLE"
    sub = ob.modifiers.new("Sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 4
    tex = bpy.data.textures.new("StoneLumps", "CLOUDS")
    tex.noise_scale = 0.35
    disp = ob.modifiers.new("Disp", "DISPLACE")
    disp.texture = tex
    disp.strength = 0.07
    disp.direction = "Z"
    # 가장자리 빛 (파랑)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for scale, alpha, z in ((1.04, 0.75, -0.3), (1.09, 0.35, -0.32), (1.16, 0.16, -0.34), (1.25, 0.07, -0.36)):
        poly([(cx + (p[0] - cx) * scale, cy + (p[1] - cy) * scale) for p in pts], z, mat_glow(RIM, 0.9, alpha), "Rim")
    # 금 받침 + 끝 아래 금 띠 (3D 시안과 같게)
    gold = mat_gold()
    block(-0.43, 0.43, -0.93, -0.8, -0.2, 0.06, gold, "Plinth")
    block(-0.37, 0.37, -0.82, -0.78, -0.18, 0.09, gold, "PlinthTop")
    block(-0.265, 0.265, 0.52, 0.575, -0.15, 0.1, gold, "Band")
    return ob


def strip(points, width, z, mat, taper=False):
    """폴리라인을 띠로. taper=True 면 가운데 굵고 두 끝이 뾰족 (베기 모양)"""
    me = bpy.data.meshes.new("Strip")
    bm = bmesh.new()
    left, right = [], []
    n = len(points)
    for i in range(n):
        p = Vector(points[i])
        if i == 0:
            d = Vector(points[1]) - p
        elif i == n - 1:
            d = p - Vector(points[i - 1])
        else:
            d = Vector(points[i + 1]) - Vector(points[i - 1])
        d.normalize()
        nrm = Vector((-d.y, d.x))
        k = (0.12 + 0.88 * math.sin(math.pi * i / (n - 1)) ** 0.7) if taper else 1.0
        left.append(bm.verts.new((p.x + nrm.x * width * k / 2, p.y + nrm.y * width * k / 2, z)))
        right.append(bm.verts.new((p.x - nrm.x * width * k / 2, p.y - nrm.y * width * k / 2, z)))
    for i in range(n - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    bm.to_mesh(me)
    bm.free()
    return link(me, "Rune", mat)


def resample(points, step=0.03):
    """직선 두 점도 여러 점으로 (끝이 뾰족해지는 taper 용)"""
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / step))
        for i in range(1, n + 1):
            p = a.lerp(b, i / n)
            out.append((p.x, p.y))
    return out


def rune(strokes, scale=1.0, power=1.0, taper=False, width=1.0):
    """룬 선: 넓은 빛 → 파란 번짐 → 파란 심 → 흰 심 (기존 성유물과 같은 4겹). power 로 밝기, width 로 굵기"""
    wide = mat_glow(BLUE, 2.0, 0.12 * power)
    halo = mat_glow(BLUE, 2.5, 0.35 * power)
    mid = mat_glow(BLUE, 4.0, 0.85 * power)
    core = mat_glow(CORE, 5.0 * min(1.0, 0.35 + power), min(1.0, power))
    for s in strokes:
        s = [(p[0] * scale, p[1] * scale) for p in s]
        if taper:
            s = resample(s)
        # v3(무늬만)은 기존 성유물 룬처럼 흰 심을 굵게
        kc, km, kh = (2.4, 1.5, 1.2) if GLYPH_ONLY else (1.0, 1.0, 1.0)
        strip(s, 0.2 * width, 0.09, wide, taper)
        strip(s, 0.11 * width * kh, 0.095, halo, taper)
        strip(s, 0.055 * width * km, 0.1, mid, taper)
        strip(s, 0.022 * width * kc, 0.105, core, taper)


def dot(x, y, r, power=1.0):
    def circle(rr, z, mat):
        poly([(x + math.cos(a) * rr, y + math.sin(a) * rr) for a in [i * 2 * math.pi / 20 for i in range(20)]], z, mat, "Dot")
    circle(r * 2.4, 0.09, mat_glow(BLUE, 2.0, 0.15 * power))
    circle(r * 1.5, 0.095, mat_glow(BLUE, 3.0, 0.5 * power))
    circle(r, 0.105, mat_glow(CORE, 5.0, power))


def star(x, y, r):
    """네 갈래 반짝임"""
    for rr, mat, z in ((r * 1.6, mat_glow(BLUE, 2.5, 0.3), 0.108), (r, mat_glow(CORE, 6.0, 1.0), 0.11)):
        pts = []
        for i in range(8):
            a = i * math.pi / 4 + math.pi / 2
            q = rr if i % 2 == 0 else rr * 0.2
            pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
        poly(pts, z, mat, "Star")


def arc_pts(cx, cy, r, a0, a1, steps=28):
    return [(cx + math.cos(a0 + (a1 - a0) * i / steps) * r, cy + math.sin(a0 + (a1 - a0) * i / steps) * r) for i in range(steps + 1)]


def diamonds(positions):
    mat = mat_glow(BLUE_SOFT, 1.3, 0.95)
    halo = mat_glow(BLUE, 1.2, 0.35)
    for (x, y, r) in positions:
        for rr, m, z in ((r * 1.9, halo, 0.12), (r, mat, 0.13)):
            poly([(x, y + rr * 1.4), (x + rr * 0.7, y), (x, y - rr * 1.4), (x - rr * 0.7, y)], z, m, "Dia")


def render(name):
    sc = bpy.context.scene
    if GLYPH_ONLY:
        name = name.replace("Relic_", "Glyph_")
    path = os.path.join(OUT, name + ".png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("relic icon:", path)


SPARKS = [(-0.66, 0.52, 0.07), (0.68, 0.32, 0.055), (-0.64, -0.46, 0.05), (0.66, -0.58, 0.07), (0.5, 0.82, 0.045), (-0.7, 0.08, 0.04)]  # 왼쪽 아래 것이 화면 범위 2.0 에서 잘려서 옮김


def g(x, y, s=1.0):
    """3D 시안의 무늬 좌표 → 아이콘 좌표"""
    return (x * G * s, y * G * s + GLYPH_Y)


def gl(points, s=1.0):
    return [g(x, y, s) for (x, y) in points]


def base():
    clear()
    if GLYPH_ONLY:
        return
    stone()
    diamonds(SPARKS)


# 섬광 베기: 사선 빛 + 잔상 두 줄 + 끝 반짝임
def relic_flash_slash():
    base()
    A = math.pi / 4.2
    d = (math.cos(A), math.sin(A))
    n = (-math.sin(A), math.cos(A))
    rune([gl([(-d[0] * 0.68, -d[1] * 0.68), (d[0] * 0.68, d[1] * 0.68)])], taper=True, width=1.35)
    for off, ln, pw in ((-0.13, 0.9, 0.55), (-0.26, 0.62, 0.32)):
        back = -0.28 + off
        cx, cy = n[0] * off + d[0] * back, n[1] * off + d[1] * back
        rune([gl([(cx - d[0] * ln / 2, cy - d[1] * ln / 2), (cx + d[0] * ln / 2, cy + d[1] * ln / 2)])], taper=True, power=pw, width=0.8)
    sx, sy = g(d[0] * 0.66, d[1] * 0.66)
    star(sx, sy, 0.12)
    render("Relic_flash_slash")


def chevron_pts(cx, cy, ang, w=0.12, h=0.07):
    """ang 방향을 가리키는 꺾쇠(V) 폴리라인"""
    c, s = math.cos(ang), math.sin(ang)
    def rot(px, py):
        return (cx + px * c - py * s, cy + px * s + py * c)
    return [rot(-h / 2, w / 2), rot(h / 2, 0), rot(-h / 2, -w / 2)]


# 초승달 베기: 160도 초승달 + 안쪽 궤적 둘 + 바깥 꺾쇠 셋
def relic_crescent_slash():
    base()
    SPAN = math.radians(160)
    MID = -math.pi / 2 - 0.42
    rune([gl(arc_pts(0, 0, 0.4, MID - SPAN / 2, MID + SPAN / 2))], taper=True, width=1.6)
    rune([gl(arc_pts(0, 0, 0.28, MID - SPAN * 0.46, MID + SPAN * 0.46))], taper=True, power=0.5, width=0.7)
    rune([gl(arc_pts(0, 0, 0.18, MID - SPAN * 0.42, MID + SPAN * 0.42))], taper=True, power=0.3, width=0.55)
    for da in (-0.5, 0, 0.5):
        a = MID + da
        rune([gl(chevron_pts(math.cos(a) * 0.53, math.sin(a) * 0.53, a, 0.13, 0.07))], power=0.85, width=0.6)
    tip = MID + SPAN / 2
    sx, sy = g(math.cos(tip) * 0.4, math.sin(tip) * 0.4)
    star(sx, sy, 0.11)
    render("Relic_crescent_slash")


def slash_pts(cx, cy, rot, ln):
    d = (math.cos(rot), math.sin(rot))
    return [(cx - d[0] * ln / 2, cy - d[1] * ln / 2), (cx + d[0] * ln / 2, cy + d[1] * ln / 2)]


# 삼연참: 엇갈린 베기 둘 + 120도 호 + 위 꺾쇠 둘 + 점 셋
def relic_triple_slash():
    base()
    rune([gl(slash_pts(-0.04, -0.42, -0.45, 0.62))], taper=True, power=0.6, width=0.9)
    rune([gl(slash_pts(0.03, -0.12, 0.42, 0.74))], taper=True, power=0.8, width=1.0)
    SPAN = math.radians(120)
    rune([gl(arc_pts(0, -0.12, 0.4, math.pi / 2 - SPAN / 2, math.pi / 2 + SPAN / 2))], taper=True, width=1.5)
    for row in (0, 1):
        rune([gl(chevron_pts(0, -0.12 + 0.5 + row * 0.1, math.pi / 2, 0.2, 0.08))], power=0.85, width=0.65)
    for x, r in ((-0.13, 0.016), (0, 0.016), (0.13, 0.024)):
        dx, dy = g(x, -0.72)
        dot(dx, dy, r)
    tip = math.pi / 2 - SPAN / 2
    sx, sy = g(math.cos(tip) * 0.4, -0.12 + math.sin(tip) * 0.4)
    star(sx, sy, 0.1)
    render("Relic_triple_slash")


# 칼날 폭풍: 초승달 둘 + 세로 길 + X + 꺾쇠 셋
def relic_blade_tempest():
    base()
    rune([gl([(0, -0.67), (0, 0.57)])], power=0.35, width=0.45)
    SPAN = math.radians(100)
    for y, R, pw in ((-0.62, 0.28, 0.55), (-0.42, 0.32, 0.8)):
        rune([gl(arc_pts(0, y, R, math.pi / 2 - SPAN / 2, math.pi / 2 + SPAN / 2))], taper=True, power=pw, width=1.1)
    for rot in (math.pi / 4, -math.pi / 4):
        rune([gl(slash_pts(0, 0.12, rot, 0.82))], taper=True, width=1.4)
    for row, w in ((0, 0.22), (1, 0.19), (2, 0.16)):
        rune([gl(chevron_pts(0, 0.5 + row * 0.085, math.pi / 2, w, 0.08))], power=0.85, width=0.6)
    sx, sy = g(0, 0.12)
    star(sx, sy, 0.13)
    render("Relic_blade_tempest")


def sword_pts(x, y, rot, s=1.0):
    """검 윤곽(날) + 가드 + 손잡이 폴리라인 (원점 = 손잡이 위, 위로 날)"""
    c, sn = math.cos(rot), math.sin(rot)
    def tr(px, py):
        px, py = px * s, py * s
        return (x + px * c - py * sn, y + px * sn + py * c)
    w = 0.07
    blade = [tr(-w, 0), tr(-w, 0.56), tr(0, 0.72), tr(w, 0.56), tr(w, 0)]
    guard = [tr(-0.15, -0.02), tr(0.15, -0.02)]
    grip = [tr(0, -0.04), tr(0, -0.2)]
    return blade, guard, grip


# 환영 칼날: 진짜 검 + 흐린 잔상 검 + 베기 고리 + 파편 여섯 + 화살표 (3D 시안처럼 무늬 전체 0.7배)
def relic_phantom_edge():
    base()
    S = 0.82
    real = (-0.26, -0.34, 0.1)
    ghost = (0.14, -0.2, -0.12)
    b, gd, gp = sword_pts(*real)
    rune([gl(b, S), gl(gd, S), gl(gp, S)], width=0.85)
    b, gd, gp = sword_pts(*ghost)
    rune([gl(b, S), gl(gd, S), gl(gp, S)], power=0.4, width=0.75)
    rc = (ghost[0], ghost[1] + 0.2)
    rune([gl(arc_pts(rc[0], rc[1], 0.3, 0, 2 * math.pi, 48), S)], power=0.6, width=0.55)
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.35
        r0 = 0.37 + (i % 2) * 0.03
        p0 = (rc[0] + math.cos(a) * r0, rc[1] + math.sin(a) * r0)
        p1 = (rc[0] + math.cos(a) * (r0 + 0.08), rc[1] + math.sin(a) * (r0 + 0.08))
        rune([gl([p0, p1], S)], taper=True, power=0.85, width=0.8)
    ac = ((real[0] + ghost[0]) / 2, 0.38)
    a0, a1 = math.pi * 0.95, math.pi * 0.45
    rune([gl(arc_pts(ac[0], ac[1], 0.2, a0, a1, 16), S)], power=0.75, width=0.5)
    hx, hy = ac[0] + math.cos(a1) * 0.2, ac[1] + math.sin(a1) * 0.2
    rune([gl(chevron_pts(hx, hy, a1 - math.pi / 2, 0.08, 0.05), S)], power=0.8, width=0.5)
    tipx = real[0] - math.sin(real[2]) * 0.72
    tipy = real[1] + math.cos(real[2]) * 0.72
    sx, sy = g(tipx, tipy, S)
    star(sx, sy, 0.09)
    render("Relic_phantom_edge")


setup()
relic_flash_slash()
relic_crescent_slash()
relic_triple_slash()
relic_blade_tempest()
relic_phantom_edge()
print("done")
