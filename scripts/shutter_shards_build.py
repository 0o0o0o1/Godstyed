# 셔터 갑각 등장 연출 — 차원 균열이 터질 때 날아가는 셔터 조각 메시 (2026-12-04)
# 사용자 결정: "휘고 찢긴 판 + 자잘한 쇠조각". 재질은 Studio 에서 맵 셔터 재질(Shop_Shutter_GreyRust*)을 씌움.
# 크기 기준: BossEventController.Rift 의 RIFT_SIZE 23x30 → 셔터 폭 SW = 23*0.82, 높이 SH = 30*0.78, 판 16장.
# 조각 (컬렉션 ShutterShards, 오브젝트 이름 = Studio MeshPart 이름):
#   SlatA, SlatB      닫힌 셔터 판 (골판 단면 + 잔 찌그러짐 2종)
#   SlatBent          활처럼 휘고 한쪽이 꺾인 판
#   SlatFolded        가운데가 V 로 접히며 구겨진 판
#   SlatTorn          반쯤 찢겨 나가 끝이 들쭉날쭉하고 말려 올라간 판
#   SlatTwisted       비틀린 판
#   Rail              옆 레일 (C 채널, 볼트)
#   Housing           위 셔터 통 (둥근 앞면, 끝판, 리벳)
#   BottomBar         아래 마감 바 (손잡이, 자물쇠 고리)
#   Scrap1~3, Bolt    자잘한 쇠조각·볼트
# 실행 (미리보기 렌더 + FBX):
#   D:\blender.exe -b --factory-startup --python-expr "exec(open(r'D:\god\scripts\shutter_shards_build.py', encoding='utf-8').read()); build_all(); render_preview(); export_fbx()"
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, noise

OUT = r"D:\god\exports"
SW, SH = 23 * 0.82, 30 * 0.78
PITCH = SH / 16                     # 판 한 장 높이 (1.4625)
HALF = SW / 2
THICK = 0.06                        # 철판 두께
UV_STUDS = 10.0                     # UV 1 = 10 스터드 (맵 셔터 재질 StudsPerTile 10 과 같게)

# 롤 셔터 판 단면 (z 높이, y 깊이) — 아래 걸쇠 → 거의 평평한 앞면(-y, 가운데 잔 골) → 위로 꺾여 들어간 홈 걸쇠
PROFILE = [(0.00, 0.05), (0.04, -0.02), (0.10, -0.08), (0.18, -0.10), (0.45, -0.12), (0.62, -0.125),
           (0.66, -0.10), (0.70, -0.09), (0.74, -0.10), (0.78, -0.125), (1.05, -0.12), (1.22, -0.10),
           (1.28, -0.05), (1.30, 0.03), (1.36, 0.05), (1.42, 0.03), (1.44, -0.02), (PITCH, -0.03)]


# ---------------------------------------------------------------- 공용
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "NONE"
    col = bpy.data.collections.new("ShutterShards")
    s.collection.children.link(col)
    return col


def collection():
    return bpy.data.collections["ShutterShards"]


def mat():
    m = bpy.data.materials.get("M_ShutterRust")
    if m:
        return m
    m = bpy.data.materials.new("M_ShutterRust")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    # 미리보기용: 회색 철 + 녹 얼룩 (Studio 로는 이름만 넘어감)
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 1.6
    tex.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.30, 0.29, 0.27, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.23, 0.10, 0.04, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.7
    bsdf.inputs["Roughness"].default_value = 0.6
    return m


def finish(name, verts, faces, smooth_angle=40, at=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    collection().objects.link(ob)
    me.materials.append(mat())
    # 원점 = 바운딩 중심 (Studio MeshPart 도 바운딩 중심을 씀)
    mn = Vector((min(v.co[i] for v in me.vertices) for i in range(3)))
    mx = Vector((max(v.co[i] for v in me.vertices) for i in range(3)))
    c = (mn + mx) / 2
    me.transform(Matrix.Translation(-c))
    ob.location = at
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    box_uv(me)
    return ob


def box_uv(me):
    # 면 방향 기준 상자 투영, 스터드 단위 (UV 1 = UV_STUDS 스터드)
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[a] / UV_STUDS, co[b] / UV_STUDS)


def profile_offsets(prof, thick):
    # 단면 점마다 안쪽(+y 쪽) 법선으로 두께만큼 민 점
    out = []
    n = len(prof)
    for j in range(n):
        z0, y0 = prof[max(j - 1, 0)]
        z1, y1 = prof[min(j + 1, n - 1)]
        tz, ty = z1 - z0, y1 - y0
        ln = math.hypot(tz, ty) or 1
        nz, ny = -ty / ln, tz / ln          # 왼쪽 법선
        if ny < 0:
            nz, ny = -nz, -ny
        out.append((prof[j][0] + nz * thick, prof[j][1] + ny * thick))
    return out


def sheet(xs, prof, thick, deform, rows_jag=None):
    """xs 열 × 단면 점으로 두께 있는 철판. deform(x, y, z, j, i) -> Vector.
    rows_jag[i][j] 가 있으면 그 열의 x 를 단면 점마다 다르게 밀어 들쭉날쭉한 끝을 만든다."""
    back = profile_offsets(prof, thick)
    nx, nj = len(xs), len(prof)
    verts, faces = [], []

    def vid(i, j, side):
        return (i * nj + j) * 2 + side

    for i, x in enumerate(xs):
        for j in range(nj):
            xx = x + (rows_jag[i][j] if rows_jag else 0)
            for side, pr in ((0, prof), (1, back)):
                z, y = pr[j]
                verts.append(deform(xx, y, z, j, i))
    for i in range(nx - 1):
        for j in range(nj - 1):
            faces.append((vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0)))
            faces.append((vid(i, j, 1), vid(i, j + 1, 1), vid(i + 1, j + 1, 1), vid(i + 1, j, 1)))
        for j in (0, nj - 1):   # 위·아래 두께 면
            faces.append((vid(i, j, 0), vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j, 0)))
    for i in (0, nx - 1):       # 양 끝 두께 면
        for j in range(nj - 1):
            faces.append((vid(i, j, 0), vid(i, j + 1, 0), vid(i, j + 1, 1), vid(i, j, 1)))
    return verts, faces


def linspace(a, b, n):
    return [a + (b - a) * k / (n - 1) for k in range(n)]


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def dents(x, z, seed, amp=0.07, count=7):
    # 잔 찌그러짐: 가우스 오목 + 노이즈
    rnd = random.Random(seed)
    d = 0.0
    for _ in range(count):
        cx, cz = rnd.uniform(-HALF, HALF), rnd.uniform(0.2, PITCH - 0.2)
        rx, rz = rnd.uniform(0.8, 2.2), rnd.uniform(0.35, 0.7)
        d += rnd.uniform(0.4, 1.0) * amp * math.exp(-((x - cx) ** 2 / rx ** 2 + (z - cz) ** 2 / rz ** 2))
    d += noise.noise(Vector((x * 0.35, z * 0.9, seed * 1.7))) * 0.025
    return d


def rot_about_z(p, pivot_x, ang):
    # 세로축(z) 둘레로 x=pivot_x 에서 꺾기
    dx, dy = p.x - pivot_x, p.y
    c, s = math.cos(ang), math.sin(ang)
    return Vector((pivot_x + dx * c - dy * s, dx * s + dy * c, p.z))


XS = linspace(-HALF, HALF, 19)


# ---------------------------------------------------------------- 판
def slat_intact(name, seed, at):
    def d(x, y, z, j, i):
        return Vector((x, y + dents(x, z, seed) + 0.04 * (x / HALF) ** 2, z))
    v, f = sheet(XS, PROFILE, THICK, d)
    return finish(name, v, f, at=at)


def slat_bent(at):
    k0 = 3.2

    def d(x, y, z, j, i):
        p = Vector((x, y + dents(x, z, 11, 0.12) + 1.6 * (x / HALF) ** 2, z))
        # x=k0 에서 28도 꺾임 (부드러운 접힘선), 꺾인 쪽은 처짐
        if x > k0 - 0.6:
            w = smoothstep(k0 - 0.6, k0 + 0.6, x)
            p = rot_about_z(p, k0, math.radians(-28) * w)
            p.z -= 0.25 * max(0, x - k0) / (HALF - k0) * w
        # 꺾인 자리 골판이 눌림
        g = math.exp(-((x - k0) / 0.7) ** 2)
        p.y += g * 0.18 * math.sin(z * 4.3)
        return p
    v, f = sheet(linspace(-HALF, HALF, 27), PROFILE, THICK, d)
    return finish("SlatBent", v, f, at=at)


def slat_folded(at):
    xf, xf2 = -1.4, 5.2

    def d(x, y, z, j, i):
        g = math.exp(-((x - xf) / 1.3) ** 2)
        # 접힌 자리: 골판이 눌려 납작해지고 위아래로 구겨짐
        zz = z * (1 - 0.18 * g) + g * 0.1
        yy = y * (1 - 0.6 * g) + dents(x, z, 23, 0.1)
        yy += g * 0.35 * noise.noise(Vector((x * 1.8, z * 2.2, 3.1)))
        p = Vector((x, yy, zz))
        if x < xf + 0.5:   # 왼쪽 절반을 앞으로 62도 접음
            w = 1 - smoothstep(xf - 0.5, xf + 0.5, x)
            p = rot_about_z(p, xf, math.radians(62) * w)
        if x > xf2 - 0.4:  # 오른쪽 끝을 뒤로 24도
            w = smoothstep(xf2 - 0.4, xf2 + 0.4, x)
            p = rot_about_z(p, xf2, math.radians(-24) * w)
        return p
    v, f = sheet(linspace(-HALF, HALF, 29), PROFILE, THICK, d)
    return finish("SlatFolded", v, f, at=at)


def slat_torn(at):
    xe = 1.6                                  # 찢긴 끝 x
    xs = linspace(-HALF, xe, 23)
    rnd = random.Random(7)
    jag_end = [rnd.uniform(-1.1, 0.5) for _ in PROFILE]
    jag = []
    for i, x in enumerate(xs):
        w = smoothstep(xe - 2.2, xe, x)       # 끝으로 갈수록 들쭉날쭉
        jag.append([e * w for e in jag_end])

    def d(x, y, z, j, i):
        p = Vector((x, y + dents(x, z, 31, 0.1), z))
        t = smoothstep(-2.5, xe + 0.5, x)
        # 찢긴 쪽이 앞으로 말리며(위 모서리일수록 더) 들림
        p.y -= t * t * (0.9 + 0.9 * z / PITCH)
        p.z += t * t * 0.35 * (z / PITCH)
        p.y += t * 0.12 * noise.noise(Vector((x * 2.5, z * 3.0, 9.0)))
        # 반대쪽 끝은 레일에서 뽑히며 살짝 휨
        p.y += 0.5 * smoothstep(-HALF + 2.5, -HALF, x)
        return p
    v, f = sheet(xs, PROFILE, THICK, d, rows_jag=jag)
    return finish("SlatTorn", v, f, at=at)


def slat_twisted(at):
    zc = PITCH / 2

    def d(x, y, z, j, i):
        ang = math.radians(55) * math.sin((x / HALF) * math.pi / 2)
        dz, dy = z - zc, y + dents(x, z, 41, 0.08)
        c, s = math.cos(ang), math.sin(ang)
        return Vector((x, dy * c - dz * s + 0.9 * (x / HALF) ** 2, zc + dy * s + dz * c))
    v, f = sheet(linspace(-HALF, HALF, 25), PROFILE, THICK, d)
    return finish("SlatTwisted", v, f, at=at)


# ---------------------------------------------------------------- 틀
def extrude_profile(outline, length, nseg, deform=None, axis="z"):
    """닫힌 2D 외곽선(a, b)을 길이 방향으로 밀어 낸 기둥. axis='z' 면 (x, y) 단면 / 'x' 면 (y, z) 단면."""
    n = len(outline)
    verts, faces = [], []
    ts = linspace(-length / 2, length / 2, nseg + 1)
    for k, t in enumerate(ts):
        for a, b in outline:
            p = Vector((a, b, t)) if axis == "z" else Vector((t, a, b))
            verts.append(deform(p) if deform else p)
    for k in range(nseg):
        for q in range(n):
            a0, a1 = k * n + q, k * n + (q + 1) % n
            faces.append((a0, a1, a1 + n, a0 + n))
    faces.append(tuple(range(n))[::-1])
    faces.append(tuple(nseg * n + q for q in range(n)))
    return verts, faces


def merge(*parts):
    verts, faces = [], []
    for v, f in parts:
        o = len(verts)
        verts += v
        faces += [tuple(i + o for i in fc) for fc in f]
    return verts, faces


def hexprism(center, axis, r, h, sides=6):
    # axis 방향으로 높이 h 인 육각 기둥 (볼트 머리·너트)
    ax = Vector(axis).normalized()
    u = ax.orthogonal().normalized()
    w = ax.cross(u)
    c0 = Vector(center)
    verts = []
    for e in (0, h):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(c0 + ax * e + (u * math.cos(a) + w * math.sin(a)) * r)
    faces = [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))]
    for k in range(sides):
        k1 = (k + 1) % sides
        faces.append((k, k1, k1 + sides, k + sides))
    return verts, faces


def rail(at):
    # C 채널: 바깥 벽 x=-0.35, 앞뒤 날개 y=±0.3, 안쪽(+x)으로 입이 열림 + 입술
    wt = 0.07
    o = [(-0.35, -0.30), (0.35, -0.30), (0.35, -0.16), (0.35 - wt, -0.16), (0.35 - wt, -0.30 + wt),
         (-0.35 + wt, -0.30 + wt), (-0.35 + wt, 0.30 - wt), (0.35 - wt, 0.30 - wt), (0.35 - wt, 0.16),
         (0.35, 0.16), (0.35, 0.30), (-0.35, 0.30)]
    L = SH + 1.0

    def d(p):
        return Vector((p.x + 0.03 * noise.noise(Vector((0, 0, p.z * 0.3))), p.y, p.z))
    parts = [extrude_profile(o, L, 12, d)]
    for k in range(7):   # 앞 날개 볼트
        z = -L / 2 + 1.5 + k * (L - 3) / 6
        parts.append(hexprism((0.0, -0.30, z), (0, -1, 0), 0.1, 0.06))
    v, f = merge(*parts)
    return finish("Rail", v, f, smooth_angle=30, at=at)


def housing(at):
    # 셔터 통: 깊이 1.6, 높이 1.9, 앞 아래 모서리 둥글게 (단면 y, z)
    D, Hh, R = 1.6, 1.9, 0.95
    o = [(D / 2, 0.0), (D / 2, Hh), (-D / 2, Hh), (-D / 2, R)]
    cy, cz = -D / 2 + R, R
    for k in range(1, 9):
        a = math.pi + (math.pi / 2) * k / 8
        o.append((cy + R * math.cos(a), cz + R * math.sin(a)))
    Wd = SW + 2.2

    def d(p):
        # 앞면 찌그러짐, 가운데가 살짝 내려앉음
        n = noise.noise(Vector((p.x * 0.25, p.y * 0.6, p.z * 0.6)))
        sag = -0.12 * math.cos(p.x / (Wd / 2) * math.pi / 2)
        dy = 0.08 * n if p.y < 0 else 0
        return Vector((p.x, p.y + dy, p.z + sag * (p.z / Hh)))
    parts = [extrude_profile(o, Wd, 24, d, axis="x")]
    # 양 끝판 (단면보다 조금 큰 판, 두께 0.1)
    big = [(y * 1.06, z * 1.04 - 0.04) for y, z in o]
    for sx in (-1, 1):
        v, f = extrude_profile(big, 0.1, 1, None, axis="x")
        v = [p + Vector((sx * (Wd / 2 + 0.05), 0, 0)) for p in v]
        parts.append((v, f))
    # 앞 윗모서리 리벳
    for k in range(9):
        x = -Wd / 2 + 1.0 + k * (Wd - 2) / 8
        parts.append(hexprism((x, -D / 2, Hh - 0.18), (0, -1, 0), 0.07, 0.04, sides=8))
    v, f = merge(*parts)
    return finish("Housing", v, f, smooth_angle=35, at=at)


def bottom_bar(at):
    # 앞판(세로) + 바닥 날개, 가운데 손잡이·자물쇠 고리
    o = [(-0.25, 0.0), (0.25, 0.0), (0.25, 0.08), (-0.17, 0.08), (-0.17, 0.45), (-0.25, 0.45)]
    parts = [extrude_profile(o, SW, 16, lambda p: Vector((p.x, p.y + 0.03 * noise.noise(Vector((p.x * 0.3, 0, 1))), p.z)), axis="x")]
    # 손잡이: 앞으로 튀어나온 ㄷ자 (육각 막대 3개)
    for sx in (-0.6, 0.6):
        parts.append(hexprism((sx, -0.25, 0.25), (0, -1, 0), 0.05, 0.28, sides=8))
    parts.append(hexprism((-0.65, -0.50, 0.25), (1, 0, 0), 0.05, 1.3, sides=8))
    # 자물쇠 고리 판 + 고리
    hv, hf = extrude_profile([(-0.27, 0.12), (-0.25, 0.12), (-0.25, 0.4), (-0.27, 0.4)], 0.4, 1, None, axis="x")
    hv = [p + Vector((2.2, 0, 0)) for p in hv]
    parts.append((hv, hf))
    parts.append(hexprism((2.2, -0.27, 0.32), (0, -1, 0), 0.07, 0.12, sides=8))
    v, f = merge(*parts)
    return finish("BottomBar", v, f, smooth_angle=30, at=at)


# ---------------------------------------------------------------- 자잘한 조각
def scrap_shard(at):
    # 골판 조각, 가장자리 들쭉날쭉 + 한 번 접힘
    sub = PROFILE[3:10]
    base = sub[0][0]
    prof = [(z - base, y) for z, y in sub]
    xs = linspace(-0.7, 0.7, 6)
    rnd = random.Random(3)
    jag = []
    for i in range(len(xs)):
        edge = i in (0, len(xs) - 1)
        jag.append([rnd.uniform(-0.25, 0.25) if edge else rnd.uniform(-0.05, 0.05) for _ in prof])

    def d(x, y, z, j, i):
        p = Vector((x, y + 0.04 * noise.noise(Vector((x * 3, z * 3, 1.3))), z))
        if x > 0:
            p = rot_about_z(p, 0.0, math.radians(-40) * smoothstep(0, 0.3, x))
        if j in (0, len(prof) - 1):   # 위아래 끝도 찢김
            p.x += rnd.uniform(-0.1, 0.1)
        return p
    v, f = sheet(xs, prof, THICK, d, rows_jag=jag)
    return finish("Scrap1", v, f, at=at)


def scrap_curl(at):
    # 가늘게 찢겨 말린 띠
    prof = [(0.0, 0.0), (0.12, -0.02), (0.24, 0.0)]
    xs = linspace(0, 1.9, 16)

    def d(x, y, z, j, i):
        t = x / 1.9
        r = 0.55 - 0.3 * t                    # 끝으로 갈수록 더 감김
        a = t * math.radians(260)
        return Vector((r * math.sin(a) + y * math.sin(a), -r * (1 - math.cos(a)) + y * math.cos(a), z + 0.15 * t))
    v, f = sheet(xs, prof, 0.05, d)
    return finish("Scrap2", v, f, at=at)


def scrap_crumple(at):
    # 구겨진 판 모서리 덩어리
    xs = linspace(-0.55, 0.55, 7)

    def d(x, y, z, j, i):
        n = noise.noise(Vector((x * 2.6, z * 2.6, 5.5)))
        p = Vector((x * (1 - 0.25 * z), y + 0.28 * n, z * 0.75 + 0.1 * noise.noise(Vector((x * 3, 0, 2)))))
        return rot_about_z(p, 0.0, math.radians(30) * x)
    v, f = sheet(xs, PROFILE, THICK, d)
    return finish("Scrap3", v, f, at=at)


def bolt(at):
    parts = [hexprism((0, 0, 0), (0, 0, 1), 0.13, 0.09),
             hexprism((0, 0, 0.09), (0, 0, 1), 0.055, 0.4, sides=8),
             hexprism((0, 0, 0.3), (0, 0, 1), 0.12, 0.08)]
    v, f = merge(*parts)
    return finish("Bolt", v, f, smooth_angle=30, at=at)


# ---------------------------------------------------------------- 전체
def build_all():
    reset()
    slat_intact("SlatA", 1, (0, 0, 0))
    slat_intact("SlatB", 2, (0, 0, 1.6))
    slat_bent((0, 4, 0))
    slat_folded((0, 8, 0))
    slat_torn((-4, 12, 0))
    slat_twisted((0, 16, 0))
    rail((13, 0, 6))
    housing((0, -4, 3))
    bottom_bar((0, -7, 0))
    scrap_shard((14, 6, 0))
    scrap_curl((14, 9, 0))
    scrap_crumple((14, 12, 0))
    bolt((14, 15, 0))
    rep = []
    for o in collection().objects:
        me = o.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        rep.append("%s tris=%d size=%.2fx%.2fx%.2f" % (o.name, tris, *o.dimensions))
    print("\n".join(rep))
    return rep


def render_preview(path=r"D:\god\exports\_preview\shutter_shards.png", engine="CYCLES"):
    s = bpy.context.scene
    s.render.engine = engine
    if engine == "CYCLES":
        s.cycles.device = "CPU"
        s.cycles.samples = 48
        s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = 1600, 1000
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    s.world = w
    ld = bpy.data.lights.new("Key", "SUN")
    ld.energy = 3.5
    lo = bpy.data.objects.new("Key", ld)
    lo.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(lo)
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 32
    co = bpy.data.objects.new("Cam", cd)
    s.collection.objects.link(co)
    co.location = (4, -30, 22)
    target = Vector((3, 5, 0.5))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    s.camera = co
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def preview_sheets():
    # 확인용 렌더 두 장: 큰 조각 격자(앞 3/4 위), 자잘한 조각 근접. 렌더 뒤 위치는 되돌림.
    obs = {o.name: o for o in collection().objects}
    keep = {n: (o.location.copy(), o.rotation_euler.copy()) for n, o in obs.items()}
    big = ["SlatA", "SlatB", "SlatBent", "SlatFolded", "SlatTorn", "SlatTwisted"]
    for k, n in enumerate(big):
        obs[n].location = (-11, 0, 27 - k * 5.0)
        obs[n].rotation_euler = (0, 0, 0)
    obs["Housing"].location = (12, 0, 26)
    obs["BottomBar"].location = (12, 0, 21)
    obs["Rail"].location = (12, 0, 15)
    obs["Rail"].rotation_euler = (0, math.radians(90), 0)
    small = ["Scrap1", "Scrap2", "Scrap3", "Bolt"]
    for k, n in enumerate(small):
        obs[n].location = (200 + k * 2.2, 0, 0)
        obs[n].rotation_euler = (0, 0, 0)
    s = bpy.context.scene
    render_preview(r"D:\god\exports\_preview\shards_big.png")
    co = s.camera
    co.data.type = "ORTHO"
    co.data.ortho_scale = 58
    co.location = (-14, -55, 42)
    co.rotation_euler = (Vector((0.5, 0, 12)) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = r"D:\god\exports\_preview\shards_big.png"
    bpy.ops.render.render(write_still=True)
    co.data.ortho_scale = 9.5
    co.location = (203.3, -12, 7)
    co.rotation_euler = (Vector((203.3, 0, 0.3)) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = r"D:\god\exports\_preview\shards_small.png"
    bpy.ops.render.render(write_still=True)
    for n, (l, r) in keep.items():
        obs[n].location, obs[n].rotation_euler = l, r


def export_fbx(path=OUT + r"\ShutterShards.fbx"):
    bpy.ops.object.select_all(action="DESELECT")
    obs = [o for o in collection().objects if o.type == "MESH"]
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE",
                             add_leaf_bones=False, bake_anim=False)
    print("exported", path)
    return path
