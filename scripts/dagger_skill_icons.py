# 단검 스킬 아이콘 4개 (2026-12-02) — 기존 스킬 아이콘(흰 단색 기호, 투명 배경, spear_skill_icons.py)과 같은 스타일.
# 사용자: 스킬 칸에 이름 대신 아이콘이 뜨게 → 아이콘이 없던 단검 스킬 4개.
#   그림자 발걸음 shadow_step : 점선 호로 적 뒤로 돌아가 내리꽂는 카람빗 + 찌른 자리 반짝임
#   칼날 회오리 blade_whirl   : 세 겹 나선 호(세 바퀴) + 카람빗
#   그림자 연쇄 shadow_chain  : 표적 넷을 잇는 지그재그 점선 + 카람빗 + 마지막 처형 반짝임
#   은신 vanish               : 사선으로 그어진 눈 + 흩어지는 점
# 실행: D:\blender.exe -b --factory-startup --python D:\god\scripts\dagger_skill_icons.py → exports/icons/Skill_<id>.png (512)
import bpy, bmesh, math, os
from mathutils import Vector

OUT = r"D:\god\exports\icons"
SIZE = 512
os.makedirs(OUT, exist_ok=True)


def reset():
    for o in list(bpy.data.objects):
        if o.type != "CAMERA":
            bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)


def scene():
    sc = bpy.context.scene
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    cam_data = bpy.data.cameras.new("IconCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam = bpy.data.objects.new("IconCam", cam_data)
    cam.location = (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    w = bpy.data.worlds.new("IconWorld")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[1].default_value = 0.0
    sc.world = w


def white_mat():
    m = bpy.data.materials.get("IconWhite")
    if m:
        return m
    m = bpy.data.materials.new("IconWhite")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1, 1, 1, 1)
    e.inputs["Strength"].default_value = 1.0
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def link(me, name):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(white_mat())
    return ob


def poly(points, name="Poly"):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((p[0], p[1], 0)) for p in points]
    face = bm.faces.new(verts)
    bmesh.ops.triangulate(bm, faces=[face])
    bm.to_mesh(me)
    bm.free()
    return link(me, name)


def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def place(points, at, angle):
    return [(at[0] + rot(p, angle)[0], at[1] + rot(p, angle)[1]) for p in points]


def band(points_c, widths, name="Band"):
    """중심선 + 점마다 두께 → 띠 (오목해도 사각형 조각으로 만들어 안 메워짐)"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    left, right = [], []
    n = len(points_c)
    for i in range(n):
        p = Vector(points_c[i])
        d = (Vector(points_c[min(i + 1, n - 1)]) - Vector(points_c[max(i - 1, 0)])).normalized()
        nr = Vector((-d.y, d.x))
        w = max(widths[i], 1e-4) / 2
        left.append(bm.verts.new((p.x + nr.x * w, p.y + nr.y * w, 0)))
        right.append(bm.verts.new((p.x - nr.x * w, p.y - nr.y * w, 0)))
    for i in range(n - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    bm.to_mesh(me)
    bm.free()
    return link(me, name)


def arc(cx, cy, r, a0, a1, w0, w1, steps=60, pw=1.0):
    pts = [(cx + math.cos(a0 + (a1 - a0) * i / steps) * r, cy + math.sin(a0 + (a1 - a0) * i / steps) * r) for i in range(steps + 1)]
    ws = [w0 + (w1 - w0) * (i / steps) ** pw for i in range(steps + 1)]
    return band(pts, ws, "Arc")


def dashed_arc(cx, cy, r, a0, a1, w, dash, gap):
    a = a0
    step = 1 if a1 > a0 else -1
    while (a1 - a) * step > 0:
        b = a + step * min(dash, abs(a1 - a))
        arc(cx, cy, r, a, b, w, w, 8)
        a = b + step * gap


def ring(cx, cy, r, w, steps=40):
    me = bpy.data.meshes.new("Ring")
    bm = bmesh.new()
    o, i_ = [], []
    for s in range(steps):
        a = 2 * math.pi * s / steps
        o.append(bm.verts.new((cx + math.cos(a) * r, cy + math.sin(a) * r, 0)))
        i_.append(bm.verts.new((cx + math.cos(a) * (r - w), cy + math.sin(a) * (r - w), 0)))
    for s in range(steps):
        t = (s + 1) % steps
        bm.faces.new((o[s], o[t], i_[t], i_[s]))
    bm.to_mesh(me)
    bm.free()
    return link(me, "Ring")


def disc(cx, cy, r, steps=32):
    return poly([(cx + math.cos(2 * math.pi * i / steps) * r, cy + math.sin(2 * math.pi * i / steps) * r) for i in range(steps)], "Disc")


def star4(cx, cy, r, thin=0.28):
    pts = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * thin
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return poly(pts, "Star")


def streak(p0, p1, w0, w1=None):
    w1 = w0 if w1 is None else w1
    return band([p0, p1], [w0, w1], "Streak")


def dashed_line(p0, p1, w, dash, gap):
    a, b = Vector(p0), Vector(p1)
    L = (b - a).length
    d = (b - a) / L
    t = 0.0
    while t < L:
        e = min(t + dash, L)
        streak(tuple(a + d * t), tuple(a + d * e), w)
        t = e + gap


def karambit(tip, angle, L=0.66):
    """카람빗: 갈고리처럼 휜 날 + 손잡이 + 끝 고리. tip = 날 끝, angle = 날 끝이 향하는 방향"""
    bl = L * 0.55  # 날 길이
    blade_c, blade_w = [], []
    for i in range(25):
        k = i / 24
        x = -bl + bl * k
        y = 0.16 * k ** 2.2  # 끝으로 갈수록 위로 휨 (갈고리)
        blade_c.append((x, y))
        blade_w.append(0.17 * (1 - k ** 1.4) + 0.006)
    grip = [(-bl - 0.02, 0.06), (-L + 0.08, 0.065), (-L + 0.08, -0.065), (-bl - 0.02, -0.06)]
    guard = [(-bl + 0.01, 0.12), (-bl - 0.05, 0.12), (-bl - 0.05, -0.12), (-bl + 0.01, -0.12)]
    # 끝 좌표계: 날 끝 (0, 0.13) 이 tip 에 오게
    off = (0, -0.16)
    def tr(pts):
        return place([(p[0] + off[0], p[1] + off[1]) for p in pts], tip, angle)
    band(tr(blade_c), blade_w, "Blade")
    poly(tr(grip), "Grip")
    poly(tr(guard), "Guard")
    rc = tr([(-L + 0.0, 0.0)])[0]
    ring(rc[0], rc[1], 0.1, 0.042)


def render(name):
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("icon:", sc.render.filepath)


def icon_shadow_step():
    reset()
    dashed_arc(-0.12, -0.2, 0.62, math.radians(185), math.radians(25), 0.075, math.radians(16), math.radians(10))
    karambit((0.46, -0.62), math.radians(-100), 0.95)
    star4(0.44, -0.74, 0.17)
    render("Skill_shadow_step")


def icon_blade_whirl():
    reset()
    arc(0, 0, 0.8, math.radians(40), math.radians(320), 0.1, 0.0, pw=1.3)
    arc(0, 0, 0.58, math.radians(140), math.radians(410), 0.085, 0.0, pw=1.3)
    arc(0, 0, 0.36, math.radians(240), math.radians(500), 0.07, 0.0, pw=1.3)
    karambit((0.3, 0.3), math.radians(40), 0.8)
    star4(-0.62, 0.66, 0.1)
    star4(0.7, -0.68, 0.08)
    render("Skill_blade_whirl")


def icon_shadow_chain():
    reset()
    pts = [(-0.72, -0.55), (-0.3, 0.38), (0.08, -0.42), (0.52, 0.42)]
    for a, b in zip(pts, pts[1:]):
        va, vb = Vector(a), Vector(b)
        d = (vb - va).normalized()
        dashed_line(tuple(va + d * 0.13), tuple(vb - d * 0.13), 0.06, 0.1, 0.06)
    for p in pts[:-1]:
        ring(p[0], p[1], 0.11, 0.045)
    star4(pts[-1][0], pts[-1][1], 0.24)
    karambit((0.4, 0.28), math.radians(40), 0.85)
    render("Skill_shadow_chain")


def icon_vanish():
    reset()
    # 눈: 위·아래 호가 (±0.78, 0) 에서 만나는 렌즈 모양
    c, R = 0.514, 0.934
    a0, a1 = math.atan2(c, 0.78), math.pi - math.atan2(c, 0.78)
    arc(0, -c, R, a0, a1, 0.08, 0.08)
    arc(0, c, R, -a0, -a1, 0.08, 0.08)
    ring(0, 0, 0.22, 0.075)
    disc(0, 0, 0.08)
    # 사선 (눈을 가름)
    streak((-0.72, -0.72), (0.72, 0.72), 0.1)
    # 흩어지는 점 (오른쪽 아래로 사라짐)
    for (x, y, r) in ((0.55, -0.42, 0.05), (0.72, -0.56, 0.038), (0.86, -0.7, 0.028)):
        disc(x, y, r)
    render("Skill_vanish")


scene()
icon_shadow_step()
icon_blade_whirl()
icon_shadow_chain()
icon_vanish()
print("done")
