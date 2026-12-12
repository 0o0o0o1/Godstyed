# Town2 ⑦-9 건물 주변 흔적 1묶음: 떨어진 벽돌·벽 조각 키트 (Kit12)
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/wall_rubble_build.py -- <build|bake|prev|export|all>
# 원리
#   - 부품 모음(LIB: 벽돌·깨진 벽돌·줄눈 붙은 벽돌 덩이·미장 조각·콘크리트 조각·부스러기)만 UV·텍스처를 굽고, 더미는 부품을 복제해 만듦 → 텍스처 1장 공유.
#   - 더미 모양은 손으로 안 놓고 강체 시뮬레이션: 벽(y=0)에서 떨어뜨려 쌓인 그대로 → 서로 안 파고들고 손으로 놓은 티가 안 남.
#   - 벽돌 크기 = 맵 벽 무늬에서 잰 것 (상가 4채 벽: 1.3~1.6 × 0.45~0.6 스터드).
#   - 더미마다 물체 2개(같은 원점): <이름> = 벽돌·둔덕(불투명), <이름>_Dust = 바닥 가루·잔돌(알파).
# 좌표: 벽 면 = y 0, 바깥 = −y, 바닥 = z 0. 내보낼 때 Z 180° (Kit8 규칙) → Roblox 지역 X = −x, Z = +y → 벽 쪽 = +Z, 바깥 = −Z.
# 결과 exports/wallrubble/: WallRubble_Kit12.fbx, kit12_mesh.json(off·size·tris), WR_Color_Red/White.png, WR_Normal/Roughness.png, WR_Dust_Color(RGBA)/Normal.png, prev_*.png
import bpy, bmesh, json, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix, noise

OUT = "D:/god/exports/wallrubble/"
os.makedirs(OUT, exist_ok=True)
BLEND = OUT + "kit12.blend"
TEX, DTEX = 2048, 1024
BL, BH, BD = 1.36, 0.46, 0.64      # 벽돌 길이·높이·깊이
JT = 0.07                          # 줄눈
GRIT = (6.0, 3.6)                  # 둔덕이 쓰는 부스러기 판 크기
DUST = (10.0, 6.4)                 # 바닥 가루 판 크기

# 이름: (폭 반, 깊이, 둔덕 높이, {부품 종류: 개수}, 씨앗, 가루 배율)
PILES = {
    "WR_Heap_L":  (3.6, 3.4, 0.75, dict(brick=17, broken=24, clump=3, big=1, conc=2, chip=95), 11, 1.0),
    "WR_Heap_M":  (2.5, 2.6, 0.50, dict(brick=9, broken=15, clump=3, conc=1, chip=62), 23, 0.78),
    "WR_Heap_S":  (1.6, 1.8, 0.28, dict(brick=4, broken=9, clump=1, conc=0, chip=42), 37, 0.55),
    "WR_Slab":    (1.8, 2.8, 0.15, dict(brick=3, broken=8, big=1, conc=1, chip=50), 41, 0.66),
    "WR_Scat_A":  (2.8, 3.2, 0.0, dict(brick=4, broken=7, clump=0, conc=0, chip=44), 53, 0.80),
    "WR_Scat_B":  (1.7, 2.6, 0.0, dict(brick=2, broken=4, clump=0, conc=0, chip=28), 67, 0.58),
    "WR_Plas_L":  (3.0, 3.0, 0.55, dict(broken=10, brick=4, pclump=2, flake=20, conc=2, pchip=70), 71, 0.88),
    "WR_Plas_M":  (2.2, 2.4, 0.32, dict(broken=6, brick=1, pclump=1, flake=13, conc=0, pchip=48), 83, 0.68),
    "WR_Plas_S":  (2.2, 2.8, 0.0, dict(broken=3, brick=0, pclump=0, flake=10, conc=0, pchip=36), 97, 0.62),
}
MATS = ["Brick", "Mortar", "Plaster", "Core", "Conc", "Grit"]


def mat(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def hull(pts):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    junk = list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert) and g.is_valid})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


class Piece:
    """부품 하나: 여러 볼록 덩이를 재질·무작위 값(벽돌마다 색)과 함께 모음."""
    def __init__(self):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("R")

    def add(self, bm, mi, R, rnd=None, front=None):
        c = rnd or (R.random(), R.random(), R.random(), 1)
        mp = {v: self.bm.verts.new(v.co) for v in bm.verts}
        for f in bm.faces:
            try:
                nf = self.bm.faces.new([mp[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            if front is not None and f.normal.y < -0.8:
                nf.material_index = front
            for lp in nf.loops:
                lp[self.col] = c
        bm.free()

    def obj(self, name):
        self.bm.normal_update()
        c = Vector()
        for v in self.bm.verts:
            c += v.co
        c /= len(self.bm.verts)
        for v in self.bm.verts:
            v.co -= c
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me); self.bm.free()
        for m in MATS:
            me.materials.append(mat(m))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def brick_pts(R, L=BL, H=BH, D=BD, chips=2, brk=0):
    """모서리가 이 빠진 벽돌. brk=1 이면 한쪽 끝이 비스듬히 부러짐."""
    hx, hy, hz = L / 2, D / 2, H / 2
    cs = {}
    for ix in (-1, 1):
        for iy in (-1, 1):
            for iz in (-1, 1):
                cs[(ix, iy, iz)] = Vector((ix * hx + R.uniform(-.012, .012), iy * hy + R.uniform(-.012, .012), iz * hz + R.uniform(-.01, .01)))
    pts = []
    chipk = R.sample(sorted(cs), chips)
    for k, p in cs.items():
        if brk and k[0] == 1:
            continue
        if k in chipk:
            a, b, c = R.uniform(.06, .3), R.uniform(.05, .18), R.uniform(.04, .14)
            pts += [p - Vector((k[0] * a, 0, 0)), p - Vector((0, k[1] * b, 0)), p - Vector((0, 0, k[2] * c))]
        else:
            pts.append(p)
    if brk:
        sl, st = R.uniform(-.28, .28), R.uniform(-.2, .2)
        for iy, iz in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, R.uniform(-.3, .3)), (1, R.uniform(-.3, .3)), (R.uniform(-.4, .4), 1), (R.uniform(-.4, .4), -1)):
            pts.append(Vector((hx + sl * iy * .5 + st * iz * .5 + R.uniform(-.09, .05), iy * hy, iz * hz)))
        pts.append(Vector((hx + R.uniform(.0, .09), R.uniform(-.1, .1), R.uniform(-.08, .08))))
    return pts


def make_clump(name, R, nx, nz, plaster=False):
    """벽에서 통째로 떨어진 벽돌 덩이 (엇갈려 쌓기 그대로, 가장자리 벽돌은 들쭉날쭉). 앞면 = −y."""
    P = Piece()
    seed = R.uniform(0, 99)
    kept = []
    for j in range(nz):
        off = (BL + JT) / 2 * (j % 2)
        for i in range(-1, nx + 1):
            cx = (i - (nx - 1) / 2) * (BL + JT) + off - (BL + JT) / 4
            cz = (j - (nz - 1) / 2) * (BH + JT)
            rx, rz = cx / (nx * (BL + JT) / 2), cz / (nz * (BH + JT) / 2)
            if rx * rx + rz * rz * .8 + .35 * noise.noise(Vector((cx * .7, cz * 1.1, seed))) > .82:
                continue
            kept.append((i, j, cx, cz, rx))
    ks = {(i, j) for i, j, *_ in kept}
    for i, j, cx, cz, rx in kept:
        edge = (i - 1, j) not in ks or (i + 1, j) not in ks
        L = BL
        if edge and R.random() < .6:
            L = BL * R.uniform(.5, .85)
            sgn = 1 if (i + 1, j) not in ks else -1
            pts = brick_pts(R, L, chips=1, brk=1)
            pts = [Vector((p.x * sgn, p.y, p.z)) for p in pts]
            cx -= sgn * (BL - L) / 2
        else:
            pts = brick_pts(R, L, chips=R.choice((0, 0, 1)))
        dy = R.uniform(-.015, .015)
        P.add(hull([p + Vector((cx, dy, cz)) for p in pts]), 0, R)
        # 줄눈: 벽돌보다 조금 얇고 사방 줄눈 폭만큼 큼 (깨진 쪽은 안 나감)
        mx = [cx - L / 2 - JT * (.9 if (i - 1, j) in ks else R.uniform(-.8, .5)), cx + L / 2 + JT * (.9 if (i + 1, j) in ks else R.uniform(-.8, .5))]
        mz = [cz - BH / 2 - JT * (.6 if any(k[1] == j - 1 for k in ks) else R.uniform(0, .6)), cz + BH / 2 + JT * R.uniform(.2, .6)]
        P.add(hull([Vector((x + R.uniform(-.015, .015), y + R.uniform(-.01, .01), z + R.uniform(-.015, .015)))
                    for x in mx for y in (-BD / 2 + .045, BD / 2 - .045) for z in mz]), 1, R)
    if plaster:
        xs = [k[2] for k in kept]; zs = [k[3] for k in kept]
        w, h = (max(xs) - min(xs)) / 2 + BL * .3, (max(zs) - min(zs)) / 2 + BH * .35
        pts2 = jag(R, w * .92, h * .92, 22)
        ox, oz = R.uniform(-.15, .15), R.uniform(-.1, .1)
        t = .11
        P.add(slab(R, [(x + ox, z + oz) for x, z in pts2], -BD / 2 - t, -BD / 2 + .03), 3, R, front=2)
    return P.obj(name)


def ragged(R, w, h, n, mn=.6):
    a0 = R.uniform(0, 6.28)
    return [(math.cos(a0 + math.tau * (k + R.uniform(-.3, .3)) / n) * w * R.uniform(mn, 1.1),
             math.sin(a0 + math.tau * (k + R.uniform(-.3, .3)) / n) * h * R.uniform(mn, 1.1)) for k in range(n)]


def slab(R, pts2, y0, y1, dz=0.0):
    """오목한 곳도 있는 부러진 판 (볼록 껍질 안 씀). pts2 = 각도 순서 (x, z). 뒤쪽은 조금 작게 → 부러진 옆면이 비스듬함."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts2]
    b = [bm.verts.new((x * R.uniform(.86, .99), y1, z * R.uniform(.86, .99))) for x, z in pts2]
    bm.faces.new(a); bm.faces.new(b[::-1])
    n = len(a)
    for i in range(n):
        bm.faces.new([a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    return bm


def jag(R, w, h, n):
    """부러진 미장 테두리: 큰 흐름 + 잔 톱니."""
    sd = R.uniform(0, 99); a0 = R.uniform(0, 6.28); out = []
    for k in range(n):
        t = math.tau * (k + R.uniform(-.32, .32)) / n
        q = .86 + .42 * noise.noise(Vector((math.cos(t) * 1.1, math.sin(t) * 1.1, sd))) + R.uniform(-.11, .07)
        q *= 1 / max(abs(math.cos(t)), abs(math.sin(t))) ** .45
        out.append((math.cos(t) * w * q, math.sin(t) * h * q))
    return out


def build_lib():
    L = {k: [] for k in ("brick", "broken", "clump", "big", "pclump", "flake", "conc", "chip", "pchip")}
    R = random.Random(7712)
    for k in range(6):
        P = Piece(); P.add(hull(brick_pts(R, chips=R.choice((1, 2, 3)))), 0, R); L["brick"].append(P.obj("L_brick%d" % k))
    for k in range(9):
        P = Piece(); P.add(hull(brick_pts(R, BL * R.uniform(.35, .72), chips=2, brk=1)), 0, R); L["broken"].append(P.obj("L_broken%d" % k))
    for k, (a, b) in enumerate(((2, 4), (3, 3), (3, 4))):
        L["clump"].append(make_clump("L_clump%d" % k, R, a, b))
    L["big"].append(make_clump("L_big0", R, 4, 7)); L["big"].append(make_clump("L_big1", R, 3, 6))
    for k, (a, b) in enumerate(((2, 4), (3, 3))):
        L["pclump"].append(make_clump("L_pclump%d" % k, R, a, b, True))
    for k in range(7):                                    # 미장 조각: 앞면 칠, 뒤·옆 거친 속
        s = R.uniform(.35, 1.0); P = Piece(); t = R.uniform(.09, .14)
        pts2 = jag(R, s * .9, s * R.uniform(.5, .85), R.choice((9, 11, 13)))
        P.add(slab(R, pts2, -t / 2, t / 2), 3, R, front=2)
        L["flake"].append(P.obj("L_flake%d" % k))
    for k in range(3):                                    # 창턱·띠 콘크리트 조각: 긴 네모 토막, 끝이 부러짐
        P = Piece(); P.add(hull(brick_pts(R, R.uniform(1.2, 2.0), R.uniform(.5, .62), R.uniform(.6, .8), chips=2, brk=1)), 4, R); L["conc"].append(P.obj("L_conc%d" % k))
    for k in range(7):
        s = R.uniform(.09, .2); P = Piece()
        P.add(hull([Vector((R.uniform(.6, 1) * a * s * 1.4, R.uniform(.6, 1) * b * s, R.uniform(.5, 1) * c * s * .7)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]), (0, 0, 0, 1, 1, 0, 1)[k], R)
        L["chip"].append(P.obj("L_chip%d" % k))
    for k in range(5):
        s = R.uniform(.1, .22); P = Piece()
        P.add(hull([Vector((x, y, z)) for x, z in ragged(R, s * 1.3, s, 5) for y in (-.045, .045)]), 3, R, front=2)
        L["pchip"].append(P.obj("L_pchip%d" % k))
    L["pchip"] += L["chip"][3:5]
    # 부스러기 판
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5)
    for v in bm.verts:
        v.co.x *= GRIT[0]; v.co.y *= GRIT[1]
    me = bpy.data.meshes.new("L_grit"); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    me.polygons[0].material_index = 5
    g = bpy.data.objects.new("L_grit", me); bpy.context.scene.collection.objects.link(g)
    me.color_attributes.new("R", "FLOAT_COLOR", "CORNER")
    obs = []
    for v in L.values():
        for o in v:
            if o not in obs:
                obs.append(o)
    obs.append(g)
    # UV: 전부 한꺼번에 펼쳐 한 장에
    x = 0
    for i, o in enumerate(obs):
        o.location = ((i % 8) * 9, (i // 8) * 9, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.0022)
    bpy.ops.object.mode_set(mode="OBJECT")
    a3 = a2 = 0
    for o in obs:
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            a3 += p.area
            q = [uv[i].uv for i in p.loop_indices]
            a2 += abs(sum(q[i].x * q[(i + 1) % len(q)].y - q[(i + 1) % len(q)].x * q[i].y for i in range(len(q)))) / 2
    print("LIB", len(obs), "면적", round(a3), "px/스터드", round(math.sqrt(a2 * TEX * TEX / a3)), "UV 사용", round(a2, 2))
    return L, g


def mound(a, d, H, seed, grit):
    """벽에 기댄 부스러기 둔덕. 가장자리는 바닥 밑(−0.08)으로 들어감."""
    nx, ny = 16, 9
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); cl = bm.loops.layers.float_color.new("R")
    guv = [grit.data.uv_layers.active.data[i].uv.copy() for i in grit.data.polygons[0].loop_indices]
    gco = [grit.data.vertices[grit.data.loops[i].vertex_index].co.copy() for i in grit.data.polygons[0].loop_indices]
    o = min(range(4), key=lambda k: gco[k].x + gco[k].y)
    ux = next(k for k in range(4) if gco[k].x > 0 and gco[k].y < 0); uy = next(k for k in range(4) if gco[k].x < 0 and gco[k].y > 0)
    O, UX, UY = guv[o], guv[ux] - guv[o], guv[uy] - guv[o]
    G = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            u, v = -1 + 2 * i / nx, j / ny
            w = 1 + .16 * noise.noise(Vector((u * 2.1, seed, v)))
            e = 1 + .22 * noise.noise(Vector((u * 2.3, seed + 5, 0)))
            r = min(1, math.sqrt((u * u) ** 1.2 + (v * v) ** 1.0))
            h = H * max(0, (1 - r)) ** .85 * (1 + .35 * noise.noise(Vector((u * 3.2, v * 3.2, seed))))
            z = h - .08 * (r > .93) - .02 * (r > .8)
            row.append((bm.verts.new((u * a * w, -v * d * .8 * e, z)), i / nx, j / ny))
        G.append(row)
    for i in range(nx):
        for j in range(ny):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]
            if all(t[0].co.z < -.05 for t in q):
                continue
            f = bm.faces.new([t[0] for t in q]); f.material_index = 5
            for lp, t in zip(f.loops, q):
                fu = .02 + .96 * (t[1] - .5) * min(1, 2 * a / GRIT[0]) + .48
                fv = .02 + .96 * t[2] * min(1, d * .8 / GRIT[1])
                lp[uvl].uv = O + UX * fu + UY * fv
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("mound"); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("mound", me); bpy.context.scene.collection.objects.link(ob)
    return ob


def rb(o, kind, shape):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body
    r.collision_shape = shape; r.use_margin = True; r.collision_margin = .004
    r.friction = .85; r.restitution = .03
    if kind == "ACTIVE":
        r.linear_damping = .12; r.angular_damping = .3
        r.mass = max(.02, o.dimensions.x * o.dimensions.y * o.dimensions.z * 4)


def box(name, c, s):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = c   # 강체 BOX 모양은 원점 가운데라 위치로 옮김
    bpy.context.view_layer.update()
    return o


def build_pile(name, lib, grit):
    a, d, H, cnt, seed, ds = PILES[name]
    sc = bpy.context.scene
    R = random.Random(seed)
    statics = [box("gnd", (0, 0, -1), (60, 60, 2)), box("wall", (0, 1.0, 15), (60, 2, 34))]
    md = mound(a, d, H, seed, grit) if H > 0 else None
    for s in statics:
        rb(s, "PASSIVE", "BOX")
    if md:
        rb(md, "PASSIVE", "MESH")
    big = []; small = []
    for k in ("big", "pclump", "clump", "conc", "brick", "broken", "flake"):
        big += [k] * cnt.get(k, 0)
    head = [k for k in big if k in ("pclump", "clump")]; rest = [k for k in big if k not in head]
    R.shuffle(rest)
    # 덩이는 중간쯤 섞여 떨어지게
    rest = [k for k in rest if k != "big"]
    seq = rest[:len(rest) // 4] + ["big"] * cnt.get("big", 0) + rest[len(rest) // 4:len(rest) // 2] + head + rest[len(rest) // 2:]
    small = ["chip"] * cnt.get("chip", 0) + ["pchip"] * cnt.get("pchip", 0)
    act = []
    scat = H == 0
    z = 1.2
    for k in seq + small:
        src = R.choice(lib[k])
        o = bpy.data.objects.new("p", src.data); sc.collection.objects.link(o)
        e = min(1.0, abs(R.gauss(0, .5)))
        y = -(.55 + (d - .6) * (R.random() if scat else e))
        x = max(-a, min(a, R.gauss(0, a * (.62 if scat else .42))))
        if k == "big":
            x, y = R.uniform(-.5, .5), -2.1
        o.location = (x, y, z)
        if k in ("big", "clump", "pclump"):
            o.rotation_euler = (math.radians(R.uniform(62, 88)) * R.choice((1, 1, -1) if k != "pclump" else (-1,)), R.uniform(-.2, .2), R.uniform(-.5, .5))
            z += 1.6
        else:
            o.rotation_euler = (R.uniform(-3.1, 3.1), R.uniform(-.5, .5), R.uniform(0, 6.28))
            z += .42 if k not in ("chip", "pchip") else .08
        act.append((o, k))
        rb(o, "ACTIVE", "CONVEX_HULL")
    w = sc.rigidbody_world
    w.substeps_per_frame = 12; w.solver_iterations = 30
    sc.frame_start = 1; sc.frame_end = 330; w.point_cache.frame_start = 1; w.point_cache.frame_end = 330
    bpy.ops.ptcache.free_bake_all()
    for f in range(1, 331):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    keep = []
    for o, k in act:
        mw = o.evaluated_get(dg).matrix_world.copy()
        p = mw.translation
        if p.z < -.3 or p.y < -(d + 1.6) or abs(p.x) > a + 1.6 or p.y > -.03:
            continue
        if k in ("brick", "broken", "conc") and abs((mw.to_3x3() @ Vector((1, 0, 0))).normalized().z) > .8:
            continue      # 세로로 곧게 선 벽돌은 어색해서 뺌
        me = o.data.copy(); me.transform(mw); keep.append(me)
    for o, k in act:
        bpy.data.objects.remove(o)
    for s in statics:
        bpy.data.objects.remove(s)
    bm = bmesh.new()
    if md:
        bm.from_mesh(md.data); bpy.data.objects.remove(md)
    nm = len(bm.faces)
    for me in keep:
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    zm = max(v.co.z for v in bm.verts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    # 바닥 가루: 벽에서 시작해 바깥으로 퍼지는 판 (알파 텍스처)
    W, D = DUST[0] * ds, DUST[1] * ds
    bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(p) for p in ((-W / 2, -D, .012), (W / 2, -D, .012), (W / 2, -.02, .012), (-W / 2, -.02, .012))]
    f = bm.faces.new(vs)
    for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[ul].uv = q
    dm = bpy.data.meshes.new(name + "_Dust"); bm.to_mesh(dm); bm.free(); dm.materials.append(mat("Dust"))
    dobj = bpy.data.objects.new(name + "_Dust", dm); sc.collection.objects.link(dobj)
    b = [tuple(round(q, 2) for q in (min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices))) for i in range(3)]
    print("PILE", name, "조각", len(keep), "/", len(act), "삼각형", len(me.polygons), "범위", b)


def do_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib, grit = build_lib()
    bpy.ops.rigidbody.world_add()
    sc = bpy.context.scene
    sc.rigidbody_world.collection = sc.rigidbody_world.collection or bpy.data.collections.new("RB")
    for n in PILES:
        build_pile(n, lib, grit)
    bpy.ops.rigidbody.world_remove()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)


# ---------------------------------------------------------------- 재질
class N:
    def __init__(s, m):
        m.use_nodes = True
        s.t = m.node_tree; s.t.nodes.clear()
        s.out = s.n("ShaderNodeOutputMaterial"); s.b = s.n("ShaderNodeBsdfPrincipled")
        s.l(s.b.outputs[0], s.out.inputs[0]); s.geo = s.n("ShaderNodeTexCoord").outputs["Object"]
        a = s.n("ShaderNodeVertexColor"); a.layer_name = "R"
        sp = s.n("ShaderNodeSeparateColor"); s.l(a.outputs[0], sp.inputs[0]); s.r, s.g, s.bb = sp.outputs
        # 부품마다 무늬가 달라지게 좌표를 무작위 값으로 밂
        v = s.n("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; s.l(a.outputs[0], v.inputs[0]); v.inputs[1].default_value = (37, 53, 71); s.l(s.geo, v.inputs[2])
        s.p = v.outputs[0]
        i = s.n("ShaderNodeTexImage"); s.img = i

    def n(s, k): return s.t.nodes.new(k)

    def l(s, a, b): s.t.links.new(a, b)

    def put(s, x, sock):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x + (1,) if len(x) == 3 else x
        else: s.l(x, sock)

    def noi(s, sc, det=4, rough=.55, dist=0.0):
        k = s.n("ShaderNodeTexNoise"); s.l(s.p, k.inputs["Vector"])
        k.inputs["Scale"].default_value = sc; k.inputs["Detail"].default_value = det; k.inputs["Roughness"].default_value = rough; k.inputs["Distortion"].default_value = dist
        return k.outputs[0]

    def ss(s, x, a, b):
        k = s.n("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"; s.put(x, k.inputs[0]); k.inputs[1].default_value = a; k.inputs[2].default_value = b
        return k.outputs[0]

    def m(s, op, a, b):
        k = s.n("ShaderNodeMath"); k.operation = op; s.put(a, k.inputs[0]); s.put(b, k.inputs[1]); return k.outputs[0]

    def mix(s, f, a, b, mode="MIX"):
        k = s.n("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = mode
        s.put(f, k.inputs[0]); s.put(a, k.inputs[6]); s.put(b, k.inputs[7]); return k.outputs[2]

    def vor(s, sc, feat="F1"):
        k = s.n("ShaderNodeTexVoronoi"); k.feature = feat; s.l(s.p, k.inputs["Vector"]); k.inputs["Scale"].default_value = sc
        return k

    def edge(s, rad=.05):
        """모서리 닳음 0..1 (Bevel 법선과 면 법선 차이)."""
        bv = s.n("ShaderNodeBevel"); bv.samples = 8; bv.inputs[0].default_value = rad
        g = s.n("ShaderNodeNewGeometry")
        d = s.n("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; s.l(bv.outputs[0], d.inputs[0]); s.l(g.outputs["True Normal"], d.inputs[1])
        return s.ss(d.outputs["Value"], .985, .80), bv.outputs[0]

    def finish(s, col, rough, h, dist, nrm=None):
        s.l(col, s.b.inputs["Base Color"]); s.put(rough, s.b.inputs["Roughness"])
        k = s.n("ShaderNodeBump"); k.inputs["Strength"].default_value = 1; k.inputs["Distance"].default_value = dist; s.l(h, k.inputs["Height"])
        if nrm: s.l(nrm, k.inputs["Normal"])
        s.l(k.outputs[0], s.b.inputs["Normal"])


def S(r, g, b):
    """sRGB 0..255 → 선형"""
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(c / 255) for c in (r, g, b))


PAL = {  # 벽돌 어두움·보통·밝음·가끔 섞이는 색, 깨진 속
    "Red": (S(84, 58, 52), S(112, 79, 70), S(131, 96, 85), S(92, 77, 73), S(137, 93, 78)),
    "White": (S(96, 95, 96), S(132, 131, 130), S(160, 159, 156), S(134, 113, 94), S(150, 146, 140)),
}
MORT = S(142, 137, 129)


def mats(var):
    dk, md, lt, odd, raw = PAL[var]
    # 벽돌
    n = N(mat("Brick"))
    e, bn = n.edge(.055)
    c = n.mix(n.ss(n.r, 0, .55), dk, md); c = n.mix(n.ss(n.r, .55, 1), c, lt)
    c = n.mix(n.m("MULTIPLY", n.ss(n.g, .78, .84), .85), c, odd)
    c = n.mix(n.ss(n.noi(2.3, 5), .42, .72), c, n.mix(1, c, (.62, .60, .60), "MULTIPLY"))
    sp = n.vor(34); c = n.mix(n.m("MULTIPLY", n.ss(sp.outputs["Distance"], .32, .12), .35), c, lt)
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(22, 3), .55, .75), .4), c, dk)
    brk = n.m("MULTIPLY", e, n.ss(n.noi(7, 4), .38, .56)); c = n.mix(n.m("MULTIPLY", brk, .8), c, raw)
    # 줄눈 찌꺼기: 벽돌마다 다름(b 값), 얼룩덜룩 두께 있게
    mm = n.m("ADD", n.noi(1.7, 8, .70, .3), n.m("MULTIPLY", n.ss(n.bb, .45, 1), .17)); mm = n.ss(n.m("ADD", mm, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(19, 4, .7), .5), .16)), .645, .70)
    mc = n.mix(n.ss(n.noi(9, 4), .35, .65), MORT, n.mix(1, MORT, (.72, .70, .68), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", mm, .78), c, mc)
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(3.6, 7, .68), .46, .70), .30), c, MORT)      # 얇은 가루
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.4, 5), .52, .75), .45), c, S(70, 62, 52))      # 흙때
    h = n.m("ADD", n.m("MULTIPLY", n.noi(13, 6, .65), .6), n.m("MULTIPLY", mm, .55)); h = n.m("SUBTRACT", h, n.m("MULTIPLY", n.ss(n.vor(15).outputs["Distance"], .22, .05), .35))
    n.finish(c, .92, h, .045, bn)
    # 줄눈
    n = N(mat("Mortar")); e, bn = n.edge(.05)
    c = n.mix(n.ss(n.noi(5, 5), .3, .7), n.mix(1, MORT, (.6, .58, .56), "MULTIPLY"), MORT)
    c = n.mix(n.m("MULTIPLY", n.ss(n.vor(26).outputs["Distance"], .3, .1), .5), c, S(172, 166, 156))
    n.finish(c, .95, n.noi(16, 6, .7), .07, bn)
    # 미장 칠면 (카페 크림)
    n = N(mat("Plaster")); e, bn = n.edge(.04)
    P = S(186, 175, 153)
    c = n.mix(n.ss(n.noi(2.1, 5), .4, .7), P, S(156, 146, 127)); c = n.mix(n.m("MULTIPLY", n.ss(n.noi(6, 5), .58, .72), .6), c, S(118, 106, 88))
    cr = n.ss(n.noi(5.5, 8, .72), .60, .66)      # 칠 벗겨진 자리 (다각형 금 금지 — AI 티)
    c = n.mix(n.m("MULTIPLY", cr, .8), c, S(140, 133, 122)); c = n.mix(n.m("MULTIPLY", e, .8), c, S(150, 144, 134))
    n.finish(c, .9, n.m("SUBTRACT", n.m("MULTIPLY", n.noi(8, 5), .35), cr), .03, bn)
    # 미장 속 (거친 회색 모르타르)
    n = N(mat("Core")); e, bn = n.edge(.035)
    c = n.mix(n.ss(n.noi(4, 5), .3, .7), S(112, 106, 98), S(150, 144, 134)); c = n.mix(n.m("MULTIPLY", n.ss(n.vor(22).outputs["Distance"], .3, .12), .45), c, S(176, 170, 160))
    n.finish(c, .96, n.noi(15, 6, .7), .07, bn)
    # 콘크리트 조각 (창턱·띠)
    n = N(mat("Conc")); e, bn = n.edge(.07)
    c = n.mix(n.ss(n.noi(2.6, 6), .35, .7), S(134, 133, 130), S(104, 102, 99)); c = n.mix(n.m("MULTIPLY", e, n.ss(n.noi(6, 4), .4, .6)), c, S(158, 154, 147))
    c = n.mix(n.m("MULTIPLY", n.ss(n.vor(18).outputs["Distance"], .25, .08), .35), c, S(82, 80, 77))
    n.finish(c, .92, n.noi(11, 6, .65), .05, bn)
    # 부스러기 둔덕·바닥 가루
    for nm in ("Grit", "Dust"):
        n = N(mat(nm)); grit(n, dk, md, lt)


def grit(n, dk, md, lt):
    """크기 다른 잔돌 세 겹 + 모르타르 가루 (실루엣이 같은 알갱이 무늬가 되지 않게 밀도를 얼룩지게)."""
    base = n.mix(n.ss(n.noi(1.6, 6, .62), .32, .68), S(92, 84, 75), S(128, 121, 110))
    base = n.mix(n.m("MULTIPLY", n.ss(n.noi(30, 3, .7), .4, .7), .45), base, S(74, 66, 58))
    h = n.m("MULTIPLY", n.noi(24, 4, .7), .12); cov = 0.0
    for sc, th, lo in ((15, .30, .42), (8, .33, .47), (4.2, .34, .52)):
        v = n.vor(sc); ed = n.vor(sc, "DISTANCE_TO_EDGE")
        edv = n.m("ADD", ed.outputs["Distance"], n.m("MULTIPLY", n.m("SUBTRACT", n.noi(sc * 2.2, 3), .5), .10))
        sh = n.ss(edv, .10, .15)
        pick = n.n("ShaderNodeSeparateColor"); n.l(v.outputs["Color"], pick.inputs[0])
        mk = n.m("MULTIPLY", sh, n.m("GREATER_THAN", n.m("ADD", pick.outputs[0], n.m("MULTIPLY", n.m("SUBTRACT", n.noi(.9, 4), .5), 1.2)), lo + .16))
        cc = n.mix(n.ss(pick.outputs[1], .25, .3), n.mix(pick.outputs[2], dk, lt), n.mix(pick.outputs[2], S(110, 105, 98), S(156, 150, 140)))
        base = n.mix(mk, base, n.mix(n.m("MULTIPLY", n.ss(n.noi(sc * 2.4, 3), .4, .7), .5), cc, S(84, 76, 68)))
        h = n.m("MAXIMUM", h, n.m("MULTIPLY", mk, n.m("MULTIPLY", n.ss(edv, .08, .26), .22 + 1.1 / sc)))
        cov = n.m("MAXIMUM", cov, mk)
    n.cov = cov
    n.finish(base, .95, h, .07)


def dust_alpha(n):
    """가루 판 알파: 벽 쪽 진하고 바깥으로 갈수록 얼룩지며 사라짐, 끝에는 잔돌만 드문드문."""
    uv = n.n("ShaderNodeTexCoord").outputs["UV"]; sx = n.n("ShaderNodeSeparateXYZ"); n.l(uv, sx.inputs[0])
    u = n.m("ABSOLUTE", n.m("MULTIPLY", n.m("SUBTRACT", sx.outputs[0], .5), 2), 0); v = n.m("SUBTRACT", 1, sx.outputs[1])
    r = n.m("SQRT", n.m("ADD", n.m("POWER", u, 2.2), n.m("POWER", v, 1.8)), 0)
    wob = n.m("MULTIPLY", n.m("SUBTRACT", n.noi(.62, 6, .62, .5), .5), 1.0)
    q = n.m("ADD", r, wob)
    film = n.m("MULTIPLY", n.ss(q, .95, .25), .88)
    stones = n.m("MULTIPLY", n.cov, n.ss(q, 1.08, .75))
    lim = n.m("MULTIPLY", n.ss(u, .97, .80), n.ss(v, .97, .80))
    return n.m("MULTIPLY", n.m("MAXIMUM", film, stones), lim)


def bake_to(objs, name, size, kind, path, samples=8):
    img = bpy.data.images.get(name) or bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    if kind in ("NORMAL", "ROUGHNESS", "EMIT", "AO"):
        img.colorspace_settings.name = "Non-Color"
    for m in bpy.data.materials:
        if m.use_nodes:
            t = next((x for x in m.node_tree.nodes if x.type == "TEX_IMAGE"), None)
            if t:
                t.image = img; m.node_tree.nodes.active = t
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    sc = bpy.context.scene; sc.cycles.samples = samples
    kw = dict(type=kind, margin=8, use_clear=True)
    if kind == "DIFFUSE":
        kw["pass_filter"] = {"COLOR"}
    bpy.ops.object.bake(**kw)
    print("BAKE", name, kind, flush=True)
    a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(size, size, 4).copy()
    return a


def save(a, path, rgba=False):
    h, w = a.shape[:2]
    im = bpy.data.images.new("sv", w, h, alpha=rgba); im.colorspace_settings.name = "Non-Color" if False else im.colorspace_settings.name
    im.alpha_mode = "CHANNEL_PACKED" if rgba else "NONE"
    im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


def do_bake():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cp.compute_device_type = t; cp.get_devices()
                if any(d.type == t for d in cp.devices):
                    for d in cp.devices:
                        d.use = True
                    sc.cycles.device = "GPU"; break
            except TypeError:
                pass
    except Exception as ex:
        print("GPU 없음", ex)
    lib = [o for o in bpy.data.objects if o.name.startswith("L_")]
    for o in bpy.data.objects:
        o.hide_render = not o.name.startswith("L_")
    sc.world = sc.world or bpy.data.worlds.new("w")
    mats("Red")
    ao = bake_to(lib, "ao", TEX, "AO", None, 12)[..., :1]
    nrm = bake_to(lib, "nrm", TEX, "NORMAL", None, 4); save(nrm, OUT + "WR_Normal.png")
    rg = bake_to(lib, "rgh", TEX, "ROUGHNESS", None, 1); save(rg, OUT + "WR_Roughness.png")
    for var in PAL:
        mats(var)
        c = bake_to(lib, "col" + var, TEX, "DIFFUSE", None, 3)
        c[..., :3] *= .45 + .55 * ao; c[..., 3] = 1
        save(c, OUT + "WR_Color_%s.png" % var)
    # 가루 판
    mats("Red")
    me = bpy.data.meshes.new("dq"); me.from_pydata([(0, 0, 0), (DUST[0], 0, 0), (DUST[0], DUST[1], 0), (0, DUST[1], 0)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        ul.data[i].uv = q
    me.color_attributes.new("R", "FLOAT_COLOR", "CORNER"); me.materials.append(mat("Dust"))
    dq = bpy.data.objects.new("dq", me); sc.collection.objects.link(dq)
    c = bake_to([dq], "dcol", DTEX, "DIFFUSE", None, 3)
    dn = bake_to([dq], "dnrm", DTEX, "NORMAL", None, 4); save(dn, OUT + "WR_Dust_Normal.png")
    m = mat("Dust"); n = N(m); grit(n, *PAL["Red"][:3]); al = dust_alpha(n)
    em = n.n("ShaderNodeEmission"); n.l(al, em.inputs[0]); n.l(em.outputs[0], n.out.inputs[0])
    a = bake_to([dq], "dalp", DTEX, "EMIT", None, 3)
    c[..., 3] = np.clip(a[..., 0], 0, 1); save(c, OUT + "WR_Dust_Color.png", True)
    print("DUST 알파 평균", float(c[..., 3].mean()), "가장자리 최대", float(max(c[0, :, 3].max(), c[:, 0, 3].max(), c[:, -1, 3].max())))


def tex_mat(name, col, nrm, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(OUT + col); t.links.new(i.outputs[0], b.inputs["Base Color"])
    if alpha:
        i.image.alpha_mode = "CHANNEL_PACKED"; t.links.new(i.outputs[1], b.inputs["Alpha"])
    j = t.nodes.new("ShaderNodeTexImage"); j.image = bpy.data.images.load(OUT + nrm); j.image.colorspace_settings.name = "Non-Color"
    k = t.nodes.new("ShaderNodeNormalMap"); t.links.new(j.outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .93
    return m


def do_prev():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.name.startswith("L_"):
            bpy.data.objects.remove(o)
    red, wh, du = tex_mat("tR", "WR_Color_Red.png", "WR_Normal.png"), tex_mat("tW", "WR_Color_White.png", "WR_Normal.png"), tex_mat("tD", "WR_Dust_Color.png", "WR_Dust_Normal.png", True)
    g = bpy.data.materials.new("pg"); g.use_nodes = True; next(x for x in g.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = S(104, 94, 88) + (1,)
    wl = bpy.data.materials.new("pw"); wl.use_nodes = True; next(x for x in wl.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = S(96, 94, 92) + (1,)
    a = box("g", (0, 0, -1), (200, 200, 2)); a.data.materials.append(g)
    b = box("w", (0, 1, 5), (200, 2, 30)); b.data.materials.append(wl)
    x = 0
    for i, n in enumerate(PILES):
        for s in ("", "_Dust"):
            o = bpy.data.objects[n + s]; o.location.x = i * 10.5
            o.data.materials.clear(); o.data.materials.append(du if s else (wh if n in ("WR_Heap_M", "WR_Scat_B") else red))
            for p in o.data.polygons:
                p.material_index = 0
    w = bpy.data.worlds.new("w"); w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (.55, .62, .7, 1); sc.world = w
    s = bpy.data.lights.new("s", "SUN"); s.energy = 2.6; s.angle = .05; so = bpy.data.objects.new("s", s); so.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(so)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    sc.view_settings.view_transform = "Standard"
    def shot(nm, loc, at, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True)
    shot("prev_b.png", (62, -19, 6), (62, -1, .6), 14, 1800, 520)
    shot("prev_close.png", (-1.5, -9, 4.2), (0, -1.2, .6), 32, 1300, 760)
    shot("prev_close2.png", (31.5, -8.5, 4.2), (31.5, -1.5, .5), 32, 1300, 700)
    shot("prev_close3.png", (63, -8.5, 4.2), (63, -1.2, .5), 32, 1300, 700)
    shot("prev_close4.png", (10.5, -8.5, 4.2), (10.5, -1.2, .5), 30, 1300, 700)


def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    info = {}; sel = []
    bpy.ops.object.select_all(action="DESELECT")
    for n in PILES:
        for s in ("", "_Dust"):
            o = bpy.data.objects[n + s]; me = o.data
            c = [[f(v.co[i] for v in me.vertices) for f in (min, max)] for i in range(3)]
            mid = [(q[0] + q[1]) / 2 for q in c]
            info[o.name] = {"off": [round(-mid[0], 4), round(mid[2], 4), round(mid[1], 4)], "size": [round(c[0][1] - c[0][0], 4), round(c[2][1] - c[2][0], 4), round(c[1][1] - c[1][0], 4)], "tris": len(me.polygons)}
            for ly in list(me.color_attributes):
                me.color_attributes.remove(ly)
            me.materials.clear(); me.materials.append(mat("Kit12"))
            for p in me.polygons:
                p.material_index = 0
            me.transform(Matrix.Rotation(math.pi, 4, "Z")); me.update(); o.select_set(True); sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "WallRubble_Kit12.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit12_mesh.json", "w"), indent=1)
    print("EXP", {k: v["tris"] for k, v in info.items() if not k.endswith("_Dust")})


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in st:
        st = ["build", "bake", "prev", "export"]
    for s in st:
        {"build": do_build, "bake": do_bake, "prev": do_prev, "export": do_export}[s]()
