# Town2 ⑦-10a 생존자 흔적 1: 바리케이드 키트 (Kit13) — 모래주머니 벽·녹슨/불탄 드럼통·가시 철조망 코일
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/barricade_build.py -- <build|bake|prev|export|all>
#   (build+export 와 bake+prev 를 따로 백그라운드로 — 굽기가 김)
# 크기 (2026-12-13 정함, 맵 기준물에 맞춤 — 실제 비율 아님)
#   캐릭터 키 5 · JerseyBarrier 높이 3 · 기존 Prop_OilDrum 2.25×3.5
#   모래주머니 3.2×1.8×0.72 (4단 ≈ 2.9 = JerseyBarrier 높이, 허리) · 드럼통 Ø2.25×3.5 · 철조망 코일 Ø2.5
# 원리
#   - 부품(LIB: 모래주머니 8·터진 주머니 2·모래 더미 3 / 드럼통 6)만 UV·텍스처를 굽고, 벽은 부품을 복제해 쌓음 → 아틀라스 공유.
#   - 쌓을 때 윗단 주머니의 밑면 꼭짓점을 아랫단 표면에 맞춰 내림(광선) → 틈으로 처지고 파고들지 않음 (겹침 금지 규칙).
#   - 아틀라스 2장: Bag(모래주머니·모래), Drum(드럼통, 금속도 맵 포함). 철조망은 텍스처 없이 색+재질(Rust/CorrodedMetal).
# 좌표: 벽 앞(바깥) = −y, 바닥 = z 0, 원점 = 바닥 가운데. 내보낼 때 Z 180° (Kit8·12 규칙) → Roblox 지역 X = −x, Z = +y.
# 결과 exports/barricade/: Barricade_Kit13.fbx, kit13_mesh.json(off·size·tris·atlas), BC_Bag_*.png, BC_Drum_*.png, BC_Dust_*.png, prev_*.png
import bpy, bmesh, json, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

OUT = "D:/god/exports/barricade/"
os.makedirs(OUT, exist_ok=True)
BLEND = OUT + "kit13.blend"
TEX, DTEX = 2048, 1024
BL, BW, BT = 3.2, 1.8, 0.78        # 모래주머니 길이·폭·두께
DR, DH = 1.125, 3.5                # 드럼통 반지름·높이
DUST = 6.0                         # 모래 가루 판 크기
MATS = ["Bag", "Sand", "Paint", "Burnt", "Wire"]
BAGLIB = 8

# 드럼통 부품: (이름, 칠 r, 녹 정도, 불탐, 찌그러짐 [(각도°, 높이, 반경, 깊이)], 윗테 휨)
DRUMS = [
    ("L_dr0", .10, .40, 0, [(35, 1.9, .42, .07), (200, .75, .35, .05)], .0),     # 빛바랜 파랑
    ("L_dr1", .45, .55, 0, [(120, 2.5, .62, .13)], .05),                          # 빨강
    ("L_dr2", .80, .35, 0, [(300, 1.3, .45, .08)], .0),                           # 국방색
    ("L_dr3", .10, .80, 0, [(90, 1.7, .75, .17), (250, 2.8, .4, .07)], .12),      # 녹 심한 파랑 (넘어짐)
    ("L_dr4", .45, .0, 1, [(160, 1.5, .5, .09)], .10),                            # 불탄 통 (선 것)
    ("L_dr5", .80, .0, 1, [(80, 1.8, 1.0, .34), (260, 2.4, .7, .2)], .22),        # 불타 찌그러진 통 (넘어짐)
]


def mat(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def link(name, me):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def bm_to_obj(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    return link(name, me)


def paint(bm, faces, mi, col):
    cl = bm.loops.layers.float_color.get("R") or bm.loops.layers.float_color.new("R")
    for f in faces:
        f.material_index = mi
        for lp in f.loops:
            lp[cl] = col


# ---------------------------------------------------------------- 모래주머니
def bag_bm(R, var, dirt, slump=0.0, tear=False):
    """주머니 하나 (가운데 원점). u = 길이 방향 −1..1 (−1 = 꿰맨 끝, +1 = 묶어 접은 끝)."""
    L, W, T = BL * R.uniform(.95, 1.05), BW * R.uniform(.96, 1.04), BT * R.uniform(.94, 1.04)
    nu, nv = 15, 16
    sd = R.uniform(0, 99)
    bm = bmesh.new()
    rings = []
    for i in range(nu):
        u = math.sin(math.pi / 2 * (-1 + 2 * i / (nu - 1)))
        au = abs(u)
        if u < 0:     # 꿰맨 끝: 납작한 솔기 선으로 모임
            sy, sz = 1 - .16 * au ** 4, max(.07, (1 - au ** 4) ** .5)
        else:         # 묶은 끝: 옆도 오므라듦
            sy, sz = 1 - .42 * au ** 3, max(.09, (1 - au ** 3.4) ** .5)
        ring = []
        for j in range(nv):
            a = math.tau * j / nv
            ca, sa = math.cos(a), math.sin(a)
            pz = 2.6 if sa > 0 else 6.0            # 위는 둥글게, 바닥은 납작
            y = W / 2 * sy * math.copysign(abs(ca) ** (2 / 3.2), ca)
            z = T / 2 * sz * math.copysign(abs(sa) ** (2 / pz), sa)
            if sa > 0 and slump:
                z *= 1 - slump * math.exp(-((u - .35) / .55) ** 2)
            # 덩어리 (모래 고르지 않음) + 끝으로 모이는 주름
            lump = .045 * noise.noise(Vector((u * 1.4, ca * 1.3, sa * 1.3 + sd)))
            crease = .05 * au ** 2.2 * (.45 - abs(noise.noise(Vector((u * 1.6, ca * 4.5, sa * 4.5 + sd * 2)))))
            d = lump + crease
            nrm = Vector((0, ca, sa * 1.4)).normalized()
            p = Vector((u * L / 2, y, z)) + nrm * d * (1 if sa > -.6 else .3)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(nu - 1):
        for j in range(nv):
            bm.faces.new([rings[i][j], rings[i][(j + 1) % nv], rings[i + 1][(j + 1) % nv], rings[i + 1][j]])
    for rg, rev in ((rings[0], True), (rings[-1], False)):
        bm.faces.new(rg[::-1] if rev else rg)
    # 묶은 끝 귀 (접힌 천 끝이 납작하게 삐져나옴)
    cx = max(v.co.x for v in rings[-1])
    w = W * R.uniform(.17, .24); ez = R.uniform(-.03, .03)
    outl = [(cx - .06, -w), (cx + R.uniform(.08, .14), -w * .75), (cx + R.uniform(.16, .26), R.uniform(-.2, .2) * w), (cx + R.uniform(.08, .14), w * .8), (cx - .06, w)]
    top = [bm.verts.new((x, y, ez + .022 + R.uniform(-.01, .01))) for x, y in outl]
    bot = [bm.verts.new((x, y, ez - .022)) for x, y in outl]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for k in range(5):
        bm.faces.new([top[k], bot[k], bot[(k + 1) % 5], top[(k + 1) % 5]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    paint(bm, bm.faces, 0, (var, R.random(), dirt, 1))
    if tear:
        tree = BVHTree.FromBMesh(bm)
        hole = []
        for f in bm.faces:
            c = f.calc_center_median()
            u = c.x / (L / 2)
            q = ((u - .38) / .42) ** 2 + (c.y / (W * .30)) ** 2 + .35 * noise.noise(Vector((c.x * 2.2, c.y * 2.2, sd)))
            if c.z > 0 and q < 1:
                hole.append(f)
        edge_v = {v for f in hole for v in f.verts}
        bmesh.ops.delete(bm, geom=hole, context="FACES_ONLY")
        for v in edge_v:
            if v.link_faces and v.is_valid:
                v.co.z -= R.uniform(.02, .06); v.co.y *= .97
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        # 안에 든 모래 (구멍 자리만 위로, 나머지는 천 밑에 숨음)
        n = 12; sand = []
        G = {}
        for i in range(n + 1):
            for j in range(n + 1):
                x = (-.05 + 1.1 * i / n) * L / 2
                y = (-.5 + j / n) * W * .82
                hu = tree.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))
                hd = tree.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1)))
                if hu[0] is None or hd[0] is None:
                    continue
                u = x / (L / 2)
                q = ((u - .38) / .42) ** 2 + (y / (W * .30)) ** 2
                inside = q < 1.25
                z = hu[0].z - (.035 if inside else .07) + (.025 * noise.noise(Vector((x * 3, y * 3, sd))) if inside else 0)
                if inside:
                    z -= R.uniform(.0, .015)
                z = max(hd[0].z + .03, z)
                G[i, j] = bm.verts.new((x, y, z))
        for i in range(n):
            for j in range(n):
                q = [G.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                if all(q):
                    sand.append(bm.faces.new(q))
        paint(bm, sand, 1, (R.random(), R.random(), 0, 1))
    bm.normal_update()
    return bm


def sand_pile_bm(R, a, b, H, seed):
    """흘러나와 쌓인 모래 더미 (가장자리는 바닥 밑으로)."""
    n = 16; bm = bmesh.new(); G = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -1 + 2 * i / n, -1 + 2 * j / n
            w = 1 + .22 * noise.noise(Vector((x * 1.6, y * 1.6, seed)))
            r = math.sqrt(x * x + y * y) / w
            if r > 1.08:
                continue
            h = H * max(0, 1 - r) ** 1.25 * (1 + .25 * noise.noise(Vector((x * 3, y * 3, seed + 3)))) - .05 * (r > .9)
            G[i, j] = bm.verts.new((x * a, y * b, h))
    for i in range(n):
        for j in range(n):
            q = [G.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if all(q):
                bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    paint(bm, bm.faces, 1, (R.random(), R.random(), 0, 1))
    return bm


# ---------------------------------------------------------------- 드럼통
def lathe(prof, seg):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-4:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(math.tau * k / seg), r * math.sin(math.tau * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(a) == 1:
                bm.faces.new([a[0], b[k], b[k2]])
            elif len(b) == 1:
                bm.faces.new([a[k], a[k2], b[0]])
            else:
                bm.faces.new([a[k], a[k2], b[k2], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def drum_outer():
    R, H = DR, DH
    p = [(0, .075), (R * .55, .07), (R - .07, .065), (R - .045, .03), (R - .02, 0), (R + .014, .012), (R + .03, .05), (R + .022, .095), (R + .006, .135), (R, .17)]
    z = .17
    for hz in (H / 3, 2 * H / 3):
        while z + .3 < hz - .1:
            z += .3; p.append((R, z))
        p += [(R + .008, hz - .075), (R + .036, hz - .04), (R + .05, hz), (R + .036, hz + .04), (R + .008, hz + .075), (R, hz + .11)]
        z = hz + .11
    while z + .3 < H - .17:
        z += .3; p.append((R, z))
    p += [(R, H - .17), (R + .006, H - .135), (R + .022, H - .095), (R + .03, H - .05), (R + .014, H - .012), (R - .02, H)]
    return p


def bung(bm, x, y, z, r, h, seg=10):
    vs = []
    for zz in (z - .01, z + h):
        vs.append([bm.verts.new((x + r * math.cos(math.tau * k / seg), y + r * math.sin(math.tau * k / seg), zz)) for k in range(seg)])
    for k in range(seg):
        bm.faces.new([vs[0][k], vs[0][(k + 1) % seg], vs[1][(k + 1) % seg], vs[1][k]])
    bm.faces.new(vs[1]); bm.faces.new(vs[0][::-1])


def dent(bm, ang, zc, rad, depth, sd):
    a0 = math.radians(ang)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r < DR * .6:
            continue
        da = (math.atan2(v.co.y, v.co.x) - a0 + math.pi) % math.tau - math.pi
        d = math.hypot(da * DR, v.co.z - zc)
        if d < rad:
            k = (1 - (d / rad) ** 2) ** 2 * (1 + .25 * noise.noise(Vector((da * 3, v.co.z * 3, sd))))
            s = (r - depth * k) / r
            v.co.x *= s; v.co.y *= s


def make_drum(name, pr, rust, burnt, dents, bend, R):
    seg = 30
    sd = R.uniform(0, 99)
    po = drum_outer()
    if not burnt:
        lid = DH - .075
        prof = po + [(DR - .045, DH - .03), (DR - .07, DH - .065), (DR * .55, lid), (0, lid - .012)]
        bm = lathe(prof, seg)
        lidz = lambda r: lid - .012 * (1 - r / (DR * .55))
        bung(bm, DR * .68, 0, lidz(DR * .68), .16, .05)
        bung(bm, -DR * .62 * .7, DR * .62 * .7, lidz(DR * .62), .09, .045, 8)
        inner = set()
    else:
        zs = [z for r, z in po if DR - .001 <= r <= DR + .001 and .2 < z < DH - .2]
        top = po[:-1] + [(DR + .01, DH - .01), (DR - .005, DH + .004), (DR - .03, DH - .012)]
        inner_p = [(DR - .035, DH - .05)] + [(DR - .035, z) for z in reversed(zs)] + [(DR - .035, .13), (DR - .07, .1), (DR * .5, .095), (0, .095)]
        bm = lathe(top + inner_p, seg)
        bm.verts.ensure_lookup_table()
        # 숨구멍: 바깥·안 같은 자리 면을 지우고 이음
        for k in range(R.choice((3, 4))):
            a0 = math.tau * (k + R.uniform(-.2, .2)) / 4 + R.uniform(0, .3)
            z0 = .62 + R.uniform(-.04, .04)
            hole = []
            for f in bm.faces:
                c = f.calc_center_median(); r = math.hypot(c.x, c.y)
                da = (math.atan2(c.y, c.x) - a0 + math.pi) % math.tau - math.pi
                if r > DR * .8 and abs(da) < math.radians(9) and abs(c.z - z0) < .09:
                    hole.append(f)
            if len(hole) < 2:
                continue
            vs = {v for f in hole for v in f.verts}
            bmesh.ops.delete(bm, geom=hole, context="FACES_ONLY")
            ed = [e for e in bm.edges if len(e.link_faces) == 1 and e.verts[0] in vs and e.verts[1] in vs]
            try:
                bmesh.ops.bridge_loops(bm, edges=ed)
            except Exception as ex:
                print("구멍 이음 실패", ex)
            jit = {}
            for v in vs:      # 테두리를 들쭉날쭉하게 (바깥·안 같은 각도 꼭짓점은 같이 움직임)
                if v.is_valid:
                    key = round(math.atan2(v.co.y, v.co.x), 2), round(v.co.z, 2)
                    da, dz = jit.setdefault(key, (math.radians(R.uniform(-3.5, 3.5)), R.uniform(-.06, .06)))
                    v.co.rotate(Matrix.Rotation(da, 3, "Z")); v.co.z += dz
        inner = {f for f in bm.faces if math.hypot(*f.calc_center_median().xy) < DR - .02 and f.calc_center_median().z > .09}
        # 재 더미 (안 바닥)
        n = 10; G = {}
        for i in range(n + 1):
            for j in range(n + 1):
                x, y = (-1 + 2 * i / n) * (DR - .06), (-1 + 2 * j / n) * (DR - .06)
                r = math.hypot(x, y) / (DR - .06)
                if r > 1:
                    continue
                h = .1 + .28 * (1 - r ** 2) * (1 + .5 * noise.noise(Vector((x * 2, y * 2, sd)))) + .02
                G[i, j] = bm.verts.new((x, y, max(.11, h)))
        ash = []
        for i in range(n):
            for j in range(n):
                q = [G.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                if all(q):
                    ash.append(bm.faces.new(q))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in ash:
            if f.normal.z < 0:
                f.normal_flip()
    for ang, zc, rad, dep in dents:
        dent(bm, ang, zc, rad, dep, sd)
    a1 = R.uniform(0, math.tau)
    for v in bm.verts:   # 윗테 휨 + (불탄 통) 열로 뒤틀림
        r = math.hypot(v.co.x, v.co.y)
        if v.co.z > DH - .25 and r > DR * .8:
            v.co.z -= bend * max(0, math.cos(math.atan2(v.co.y, v.co.x) - a1)) ** 3 + (.03 * noise.noise(Vector((v.co.x * 2, v.co.y * 2, sd))) if burnt else 0)
        if burnt and r > DR * .8 and .15 < v.co.z < DH - .1:
            s = 1 + .018 * noise.noise(Vector((v.co.x * 1.3, v.co.y * 1.3, v.co.z * .9 + sd)))
            v.co.x *= s; v.co.y *= s
    bm.normal_update()
    if burnt:
        bm.faces.ensure_lookup_table()
        inner = {f for f in bm.faces if math.hypot(*f.calc_center_median().xy) < DR - .02 and f.calc_center_median().z > .09 and f.normal.z < .9}
        ashf = {f for f in bm.faces if f.normal.z > .5 and f.calc_center_median().z < .5 and math.hypot(*f.calc_center_median().xy) < DR - .05}
        paint(bm, bm.faces, 3, (pr, 0, 0, 1))
        paint(bm, inner - ashf, 3, (pr, 0, 1, 1))
        paint(bm, ashf, 3, (pr, 1, 1, 1))
    else:
        paint(bm, bm.faces, 2, (pr, R.random(), rust, 1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    return link(name, me)


# ---------------------------------------------------------------- 철조망
def tube(bm, pts, r, sides=4):
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = t.cross(Vector((0, 0, 1)))
        if n.length < .1:
            n = t.cross(Vector((0, 1, 0)))
        n.normalize(); b = t.cross(n)
        rings.append([bm.verts.new(p + r * (math.cos(math.tau * k / sides + .6) * n + math.sin(math.tau * k / sides + .6) * b)) for k in range(sides)])
    for a, b2 in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new([a[k], a[(k + 1) % sides], b2[(k + 1) % sides], b2[k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def spike(bm, p, d, side, ln, w):
    tip1, tip2 = p + d * ln, p - d * ln
    s1 = side.normalized() * w; s2 = d.cross(side).normalized() * w
    mid = [bm.verts.new(p + s1), bm.verts.new(p + s2 * .866 - s1 * .5), bm.verts.new(p - s2 * .866 - s1 * .5)]
    t1, t2 = bm.verts.new(tip1), bm.verts.new(tip2)
    for k in range(3):
        bm.faces.new([mid[k], mid[(k + 1) % 3], t1]); bm.faces.new([mid[(k + 1) % 3], mid[k], t2])


def make_coil(name, length, R, collapse=0.0, pickets=True):
    """늘인 철조망 코일: 고리마다 기울기가 번갈아 엇갈림(옆에서 마름모), 반지름·높이 흔들림, 바닥 닿는 쪽 눌림."""
    bm = bmesh.new()
    Rc, pitch, spl = 1.25, .5, 26
    nl = int(length / pitch)
    sd = R.uniform(0, 99)
    jit = [(R.uniform(-.08, .06), R.uniform(-.25, .25), R.uniform(-.12, .12)) for _ in range(nl + 2)]
    pts = []
    for s in range(nl * spl + 1):
        t = s / spl; k = int(t); f = t - k
        a = math.tau * t
        j0, j1 = jit[k], jit[k + 1]
        jr = j0[0] * (1 - f) + j1[0] * f
        lean = (j0[1] * (1 - f) + j1[1] * f) + (.42 if k % 2 else -.42)
        xc = -length / 2 + t * pitch
        cf = max(0, (xc / (length / 2) - (1 - collapse * 2)) / (collapse * 2 + 1e-6)) if collapse else 0
        rk = Rc * (1 + jr) * (1 - .45 * cf)
        zc = rk * .93 * (1 - .25 * cf)
        y = rk * math.cos(a)
        z = zc + rk * .93 * math.sin(a) + (j0[2] * (1 - f) + j1[2] * f)
        x = xc + lean * rk * .35 * math.sin(a) + .05 * noise.noise(Vector((t * 3, 0, sd)))
        y += .05 * noise.noise(Vector((t * 3, 5, sd))); z += .05 * noise.noise(Vector((t * 3, 9, sd)))
        ef = min(t, nl - t)
        if ef < .5:       # 끝 반 고리는 땅으로 내려앉음 (위로 솟은 끝 없음)
            z = .05 + (z - .05) * (ef / .5) ** 1.5
        pts.append(Vector((x, y, max(.045, z))))
    tube(bm, pts, .034, 4)
    # 가시: 약 0.5 마다 X 모양 (4갈래)
    acc = 0
    for i in range(1, len(pts) - 1):
        acc += (pts[i] - pts[i - 1]).length
        if acc < .5:
            continue
        acc = R.uniform(-.06, .06)
        t = (pts[i + 1] - pts[i - 1]).normalized()
        sd2 = t.cross(Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))).normalized()
        for d in (sd2, t.cross(sd2)):
            d = (d + t * .35).normalized()
            spike(bm, pts[i], d, t, .13, .014)
    if pickets:      # 끝 쪽 ㄱ자 쇠말뚝 2개
        for xp in (-length / 2 + .5, length / 2 - .6):
            hgt = 3.0 * (1 - .3 * collapse * (xp > 0))
            lean = Vector((R.uniform(-.12, .12), R.uniform(-.1, .1), 1)).normalized()
            prof = [(-.0, 0), (.16, 0), (.16, .03), (.03, .03), (.03, .16), (0, .16)]
            base = Vector((xp, -.08, -.3))
            lo = [bm.verts.new(base + Vector((px - .08, py - .08, 0))) for px, py in prof]
            hi = [bm.verts.new(base + lean * (hgt + .3) + Vector((px - .08, py - .08, 0))) for px, py in prof]
            for k in range(6):
                bm.faces.new([lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]])
            bm.faces.new(hi); bm.faces.new(lo[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 4
    return bm_to_obj(bm, name)


# ---------------------------------------------------------------- 쌓기
def ground_hit(tree, x, y):
    if tree is None:
        return 0.0
    h = tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
    return max(0.0, h[0].z) if h[0] is not None else 0.0


def settle(src, M, tree, squash=1.0):
    """부품을 옮겨 밑면을 아래 표면에 맞춤: 깊이 파고든 점은 표면으로, 살짝 뜬 점은 틈으로 처지게."""
    me = src.data.copy(); me.transform(M); me.update()
    bots = [v for v in me.vertices if v.normal.z < -.3]
    need = sorted(ground_hit(tree, v.co.x, v.co.y) - v.co.z for v in bots)
    dz = need[int(len(need) * .8)] if need else 0
    zs = [v.co.z for v in me.vertices]
    zmid = (min(zs) + max(zs)) / 2 + dz
    for v in me.vertices:
        v.co.z += dz
        if squash != 1 and v.co.z > zmid:
            v.co.z = zmid + (v.co.z - zmid) * squash
    for v in bots:
        h = ground_hit(tree, v.co.x, v.co.y)
        g = v.co.z - h
        if g < .004:
            v.co.z = h + .004
        elif g < .22:
            v.co.z -= (g - .004) * .8
    me.update()
    return me


def tree_of(meshes):
    vs, ps = [], []
    for me in meshes:
        o = len(vs)
        vs += [v.co.copy() for v in me.vertices]
        ps += [[o + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs, ps) if ps else None


def join(name, meshes):
    bm = bmesh.new()
    for me in meshes:
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm_to_obj(bm, name)


def M_at(x, y, z, yaw, flip=False, roll=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw + (math.pi if flip else 0), 4, "Z") @ Matrix.Rotation(roll, 4, "X")


def build_wall(name, lib, burst, n0, courses, R, burst_top=None, batter=.1):
    clean, dirty = lib[:4], lib[4:]
    placed = []
    tree = None
    for k in range(courses):
        n = n0 - (k % 2)
        course = []
        for i in range(n):
            x = (i - (n - 1) / 2) * BL * .975 + R.uniform(-.07, .07)
            y = batter * k + R.uniform(-.06, .06)
            src = R.choice(dirty if k == 0 else (dirty + clean if k == 1 else clean))
            if burst_top is not None and k == courses - 1 and i == burst_top:
                src = burst[0]
            yaw = math.radians(R.uniform(-3.5, 3.5))
            sq = 1.0 if k == courses - 1 else .93
            course.append(settle(src, M_at(x, y, BT / 2 + 3, yaw, R.random() < .5), tree, sq))
        placed += course
        tree = tree_of(placed)
    return placed


def do_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R = random.Random(13013)
    bag_lib, burst_lib, sand_lib = [], [], []
    for k in range(BAGLIB):
        var = (.1, .35, .6, .85)[k % 4] + R.uniform(-.05, .05)
        dirt = R.uniform(.1, .35) if k < 4 else R.uniform(.6, 1.0)
        o = bm_to_obj(bag_bm(R, var, dirt), "L_bag%d" % k)
        bag_lib.append(o)
    for k in range(2):
        burst_lib.append(bm_to_obj(bag_bm(R, (.1, .6)[k], .5, slump=.5, tear=True), "L_burst%d" % k))
    for k, (a, b, H) in enumerate(((1.6, 1.2, .55), (1.1, .9, .35), (2.2, 1.5, .7))):
        sand_lib.append(bm_to_obj(sand_pile_bm(R, a, b, H, k * 7.3), "L_sand%d" % k))
    drums = [make_drum(n, pr, ru, bt, dn, be, R) for n, pr, ru, bt, dn, be in DRUMS]
    # UV: 아틀라스 두 장
    def unwrap(obs, tag):
        for i, o in enumerate(obs):
            o.location = ((i % 6) * 8, (i // 6) * 8 + (0 if tag == "Bag" else 200), 0)
            if not o.data.uv_layers:
                o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.0025)
        bpy.ops.object.mode_set(mode="OBJECT")
        a3 = a2 = 0
        for o in obs:
            uv = o.data.uv_layers.active.data
            for p in o.data.polygons:
                a3 += p.area; q = [uv[i].uv for i in p.loop_indices]
                a2 += abs(sum(q[i].x * q[(i + 1) % len(q)].y - q[(i + 1) % len(q)].x * q[i].y for i in range(len(q)))) / 2
        print("ATLAS", tag, len(obs), "면적", round(a3), "px/스터드", round(math.sqrt(a2 * TEX * TEX / a3)), flush=True)
        for o in obs:
            o.location = (0, 0, 0)
    unwrap(bag_lib + burst_lib + sand_lib, "Bag")
    unwrap(drums, "Drum")
    # 모래주머니 모듈
    W = build_wall("SB_Wall_L", bag_lib, burst_lib, 4, 4, R)
    join("SB_Wall_L", W)
    W = build_wall("SB_Wall_S", bag_lib, burst_lib, 2, 3, R)
    join("SB_Wall_S", W)
    W = build_wall("SB_Wall_Burst", bag_lib, burst_lib, 3, 3, R, burst_top=0)
    tree = tree_of(W)
    sp = sand_lib[0].data.copy(); sp.transform(Matrix.Translation((-2.6, -1.8, 0)) @ Matrix.Rotation(.3, 4, "Z")); W.append(sp)
    join("SB_Wall_Burst", W)
    # 흩어진 주머니: 바닥 둘 + 걸친 하나 + 터진 하나와 모래
    L = []
    for src, x, y, yaw, roll in ((bag_lib[5], -1.2, .2, .4, 0), (bag_lib[6], 1.5, -.6, -.9, 0), (bag_lib[2], -.2, -.1, .15, .12), (burst_lib[1], 2.6, 1.6, 1.9, 0)):
        L.append(settle(src, M_at(x, y, 3, yaw, R.random() < .5, roll), tree_of(L)))
    sp = sand_lib[1].data.copy(); sp.transform(Matrix.Translation((3.7, 2.6, 0))); L.append(sp)
    join("SB_Loose", L)
    # 드럼통 모듈 (부품 = 선 상태로 굽고, 넘어진 것은 눕혀 내보냄)
    for nm, src, lie in (("DR_Blue", 0, 0), ("DR_Red", 1, 0), ("DR_OD", 2, 0), ("DR_Fallen", 3, 1), ("DR_Burnt", 4, 0), ("DR_BurntFallen", 5, 1)):
        me = drums[src].data.copy()
        if lie:
            me.transform(Matrix.Rotation(math.radians(R.uniform(-25, 25)), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -DH / 2)))
            zm = min(v.co.z for v in me.vertices)
            if nm == "DR_BurntFallen":      # 찌그러진 쪽이 땅에 눌림
                for v in me.vertices:
                    v.co.z = max(v.co.z, zm + .12)
                zm += .12
            me.transform(Matrix.Translation((0, 0, -zm)))
        bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm_to_obj(bm, nm)
    make_coil("BW_Coil_L", 9.0, R)
    make_coil("BW_Coil_S", 5.5, R, collapse=.35)
    # 가루 판
    for n in ("SB_Wall_Burst", "SB_Loose"):
        c = Vector((-2.6, -1.9, 0)) if n == "SB_Wall_Burst" else Vector((3.4, 2.3, 0))
        s = DUST * (.75 if n == "SB_Wall_Burst" else .6)
        bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap")
        f = bm.faces.new([bm.verts.new(c + Vector((x * s / 2, y * s / 2, .012))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[ul].uv = q
        dm = bpy.data.meshes.new(n + "_Dust"); bm.to_mesh(dm); bm.free(); dm.materials.append(mat("Dust"))
        link(n + "_Dust", dm)
    for o in bpy.data.objects:      # 부드러운 음영 (각진 면 안 보이게)
        if not o.name.endswith("_Dust"):
            for p in o.data.polygons:
                p.use_smooth = True
    for o in bpy.data.objects:
        if not o.name.startswith("L_"):
            me = o.data
            b = [tuple(round(q, 2) for q in (min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices))) for i in range(3)]
            print("MOD", o.name, "삼각형", sum(len(p.vertices) - 2 for p in me.polygons), "범위", b, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)


# ---------------------------------------------------------------- 재질
MODE = ["pbr"]


class N:
    def __init__(s, m):
        m.use_nodes = True
        s.t = m.node_tree; s.t.nodes.clear()
        s.out = s.n("ShaderNodeOutputMaterial"); s.b = s.n("ShaderNodeBsdfPrincipled")
        s.l(s.b.outputs[0], s.out.inputs[0])
        tc = s.n("ShaderNodeTexCoord"); s.geo = tc.outputs["Object"]
        sx = s.n("ShaderNodeSeparateXYZ"); s.l(s.geo, sx.inputs[0]); s.x, s.y, s.z = sx.outputs
        a = s.n("ShaderNodeVertexColor"); a.layer_name = "R"
        sp = s.n("ShaderNodeSeparateColor"); s.l(a.outputs[0], sp.inputs[0]); s.r, s.g, s.bb = sp.outputs
        v = s.n("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; s.l(a.outputs[0], v.inputs[0]); v.inputs[1].default_value = (37, 53, 71); s.l(s.geo, v.inputs[2])
        s.p = v.outputs[0]
        g = s.n("ShaderNodeNewGeometry"); sn = s.n("ShaderNodeSeparateXYZ"); s.l(g.outputs["Normal"], sn.inputs[0]); s.nz = sn.outputs[2]
        s.img = s.n("ShaderNodeTexImage")

    def n(s, k): return s.t.nodes.new(k)

    def l(s, a, b): s.t.links.new(a, b)

    def put(s, x, sock):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x + (1,) if len(x) == 3 else x
        else: s.l(x, sock)

    def noi(s, sc, det=4, rough=.55, dist=0.0, vec=None):
        k = s.n("ShaderNodeTexNoise"); s.l(vec or s.p, k.inputs["Vector"])
        k.inputs["Scale"].default_value = sc; k.inputs["Detail"].default_value = det; k.inputs["Roughness"].default_value = rough; k.inputs["Distortion"].default_value = dist
        return k.outputs[0]

    def stretch(s, sx, sy, sz):
        k = s.n("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; s.l(s.p, k.inputs[0]); k.inputs[1].default_value = (sx, sy, sz); return k.outputs[0]

    def ss(s, x, a, b):
        k = s.n("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"; s.put(x, k.inputs[0]); k.inputs[1].default_value = a; k.inputs[2].default_value = b
        return k.outputs[0]

    def m(s, op, a, b=0.0):
        k = s.n("ShaderNodeMath"); k.operation = op; s.put(a, k.inputs[0]); s.put(b, k.inputs[1]); return k.outputs[0]

    def mix(s, f, a, b, mode="MIX"):
        k = s.n("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = mode
        s.put(f, k.inputs[0]); s.put(a, k.inputs[6]); s.put(b, k.inputs[7]); return k.outputs[2]

    def vor(s, sc, feat="F1"):
        k = s.n("ShaderNodeTexVoronoi"); k.feature = feat; s.l(s.p, k.inputs["Vector"]); k.inputs["Scale"].default_value = sc
        return k

    def edge(s, rad=.05):
        bv = s.n("ShaderNodeBevel"); bv.samples = 8; bv.inputs[0].default_value = rad
        g = s.n("ShaderNodeNewGeometry")
        d = s.n("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; s.l(bv.outputs[0], d.inputs[0]); s.l(g.outputs["True Normal"], d.inputs[1])
        return s.ss(d.outputs["Value"], .985, .80), bv.outputs[0]

    def finish(s, col, rough, h, dist, nrm=None, metal=0.0):
        if MODE[0] == "metal":
            em = s.n("ShaderNodeEmission"); s.put((metal,) * 3 if isinstance(metal, (int, float)) else metal, em.inputs[0]); s.l(em.outputs[0], s.out.inputs[0]); return
        s.l(col, s.b.inputs["Base Color"]); s.put(rough, s.b.inputs["Roughness"]); s.put(metal, s.b.inputs["Metallic"])
        k = s.n("ShaderNodeBump"); k.inputs["Strength"].default_value = 1; k.inputs["Distance"].default_value = dist; s.l(h, k.inputs["Height"])
        if nrm: s.l(nrm, k.inputs["Normal"])
        s.l(k.outputs[0], s.b.inputs["Normal"])


def S(r, g, b):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(c / 255) for c in (r, g, b))


def pick4(n, x, cols):
    c = n.mix(n.ss(x, .22, .24), cols[0], cols[1]); c = n.mix(n.ss(x, .47, .49), c, cols[2]); return n.mix(n.ss(x, .72, .74), c, cols[3])


def sand_col(n):
    c = n.mix(n.ss(n.noi(1.8, 6, .6), .3, .7), S(150, 126, 92), S(182, 160, 122))
    sp = n.vor(70); c = n.mix(n.m("MULTIPLY", n.ss(sp.outputs["Distance"], .3, .08), .5), c, S(112, 96, 74))
    sp2 = n.vor(45); c = n.mix(n.m("MULTIPLY", n.ss(sp2.outputs["Distance"], .25, .05), .35), c, S(204, 190, 160))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(.9, 5), .55, .7), .35), c, S(120, 104, 80))
    h = n.m("ADD", n.m("MULTIPLY", n.noi(60, 3, .7), .25), n.m("MULTIPLY", n.noi(7, 5, .6), .6))
    return c, h


def mats():
    # 모래주머니 천 (폴리 마대): 색 4종(r), 아래 흙때(b), 위 햇볕 바램, 물 얼룩, 솔기, 직조
    n = N(mat("Bag")); e, bn = n.edge(.04)
    c = pick4(n, n.r, (S(150, 132, 100), S(126, 116, 86), S(166, 150, 116), S(92, 92, 66)))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.3, 6, .6), .35, .7), .5), c, n.mix(1, c, (.8, .78, .74), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.ss(n.nz, .25, .95), .4), c, S(184, 174, 150))                                     # 햇볕 바램
    stain = n.noi(1.1, 6, .62); tide = n.m("MULTIPLY", n.ss(stain, .56, .6), n.ss(stain, .66, .6))
    c = n.mix(n.m("MULTIPLY", n.ss(stain, .6, .7), .35), c, n.mix(1, c, (.72, .68, .62), "MULTIPLY"))            # 물 얼룩
    c = n.mix(n.m("MULTIPLY", tide, .5), c, S(96, 84, 64))
    dirt = n.m("MULTIPLY", n.ss(n.z, -.02, -.34), n.m("ADD", .25, n.bb))
    dirt = n.m("MULTIPLY", dirt, n.ss(n.m("ADD", n.noi(3, 6, .65), n.m("MULTIPLY", n.ss(n.z, -.05, -.3), .3)), .45, .62))
    c = n.mix(n.m("MINIMUM", dirt, .92), c, S(78, 66, 50))                                                        # 흙때
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(5, 4, .6), .6, .72), .45), c, S(70, 60, 48))                             # 튄 흙
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2.4, 6, .7), .55, .68), n.ss(n.nz, .4, .9)), c, S(168, 152, 124))       # 위에 앉은 먼지
    seam = n.m("MULTIPLY", n.ss(n.x, -1.36, -1.46), n.ss(n.x, -1.62, -1.5))
    c = n.mix(n.m("MULTIPLY", seam, .55), c, S(88, 80, 62))
    wv1 = n.n("ShaderNodeTexWave"); n.l(n.geo, wv1.inputs["Vector"]); wv1.inputs["Scale"].default_value = 60; wv1.bands_direction = "X"
    wv2 = n.n("ShaderNodeTexWave"); n.l(n.geo, wv2.inputs["Vector"]); wv2.inputs["Scale"].default_value = 60; wv2.bands_direction = "Y"
    weave = n.m("MULTIPLY", n.m("ADD", wv1.outputs[1], wv2.outputs[1]), .5)
    c = n.mix(n.m("MULTIPLY", weave, .08), c, S(60, 52, 40))
    wr = n.noi(1, 4, .5, 0, n.stretch(1.2, 7, 7))
    h = n.m("ADD", n.m("MULTIPLY", weave, .12), n.m("MULTIPLY", wr, .7)); h = n.m("ADD", h, n.m("MULTIPLY", seam, .4))
    n.finish(c, .93, h, .03, bn)
    # 모래
    n = N(mat("Sand")); c, h = sand_col(n); n.finish(c, .96, h, .04)
    # 칠한 드럼통: r = 칠(파랑·빨강·국방), b = 녹 정도
    n = N(mat("Paint")); e, bn = n.edge(.045)
    c = pick4(n, n.r, (S(58, 84, 108), S(132, 52, 40), S(132, 52, 40), S(80, 82, 58)))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.5, 6), .35, .7), .45), c, n.mix(1, c, (1.25, 1.22, 1.18), "MULTIPLY"))   # 고르지 않게 바램
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, 1.5, 3.5), .35), c, S(150, 146, 136))                                       # 위쪽 분필처럼 바램
    rustc = n.mix(n.ss(n.noi(6, 6, .7), .35, .7), S(72, 38, 22), S(146, 74, 34))
    rustc = n.mix(n.m("MULTIPLY", n.ss(n.noi(18, 4), .5, .7), .5), rustc, S(110, 56, 28))
    patch = n.ss(n.m("ADD", n.noi(1.7, 8, .7), n.m("MULTIPLY", n.bb, .25)), .62, .66)
    st = n.noi(1, 5, .6, 0, n.stretch(6, 6, .45))
    run = 0.0
    for hz in (DH / 3, 2 * DH / 3, DH - .1):
        d = n.m("SUBTRACT", hz, n.z)
        run = n.m("MAXIMUM", run, n.m("MULTIPLY", n.ss(d, 1.3, .02), n.m("GREATER_THAN", d, -.04)))
    streak = n.m("MULTIPLY", n.m("MULTIPLY", run, n.ss(st, .5, .64)), n.m("ADD", .35, n.bb))
    bottom = n.m("MULTIPLY", n.ss(n.z, .55, .04), n.ss(n.noi(4, 5), .3, .55))
    chip = n.m("MULTIPLY", e, n.ss(n.noi(9, 5), .42, .58))
    rk = n.m("MINIMUM", n.m("ADD", n.m("ADD", patch, bottom), n.m("MULTIPLY", streak, .75)), 1)
    c = n.mix(rk, c, rustc)
    c = n.mix(chip, c, n.mix(n.ss(n.noi(14, 3), .45, .6), S(84, 44, 26), S(122, 120, 114)))
    bare = n.m("MULTIPLY", chip, n.ss(n.noi(14, 3), .45, .6))
    c = n.mix(n.m("MULTIPLY", n.ss(n.nz, .7, .95), n.ss(n.noi(2, 6, .7), .4, .62)), c, S(128, 116, 96))           # 뚜껑 먼지
    rough = n.mix(rk, (.5, .5, .5), (.92, .92, .92)); rough = n.mix(bare, rough, (.42, .42, .42))
    h = n.m("ADD", n.m("MULTIPLY", rk, n.m("MULTIPLY", n.noi(20, 5, .7), .5)), n.m("MULTIPLY", n.noi(40, 3), .08))
    h = n.m("SUBTRACT", h, n.m("MULTIPLY", chip, .3))
    n.finish(c, rough, h, .015, bn, bare)
    # 불탄 드럼통: g = 재, b = 안쪽
    n = N(mat("Burnt")); e, bn = n.edge(.04)
    ox = n.mix(n.ss(n.noi(3, 7, .7), .3, .7), S(92, 46, 26), S(150, 80, 40))
    ox = n.mix(n.m("MULTIPLY", n.ss(n.noi(16, 4, .7), .5, .7), .6), ox, S(60, 34, 22))
    char = n.mix(n.ss(n.noi(2.5, 6, .7), .35, .7), S(34, 32, 31), S(70, 66, 62))
    hot = n.ss(n.m("ADD", n.z, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(1, 5, .6, 0, n.stretch(3, 3, .5)), .5), 1.6)), 1.4, 2.6)
    c = n.mix(hot, ox, char)
    tint = n.m("MULTIPLY", n.m("MULTIPLY", n.ss(n.z, .8, 1.4), n.ss(n.z, 2.2, 1.6)), .35)
    c = n.mix(n.m("MULTIPLY", tint, n.ss(n.noi(2, 5), .4, .6)), c, S(96, 92, 108))                                 # 열 변색
    rem = n.m("MULTIPLY", n.ss(n.z, 1.2, .3), n.ss(n.noi(3.2, 7, .7), .52, .6))
    paintc = pick4(n, n.r, (S(64, 80, 92), S(112, 58, 44), S(112, 58, 44), S(78, 78, 60)))
    c = n.mix(n.m("MULTIPLY", rem, .9), c, paintc)                                                                    # 남은 칠 (물집)
    soot = n.m("MULTIPLY", n.ss(n.noi(1, 5, .6, 0, n.stretch(5, 5, .6)), .45, .62), n.ss(n.z, 2.6, 3.5))
    c = n.mix(n.m("MULTIPLY", soot, .7), c, S(26, 24, 23))
    inn = n.mix(n.ss(n.noi(3, 6, .7), .4, .7), S(22, 20, 19), S(46, 42, 39))
    inn = n.mix(n.m("MULTIPLY", n.ss(n.noi(5, 5, .7), .58, .7), .7), inn, S(96, 90, 82))
    inn = n.mix(n.m("MULTIPLY", n.ss(n.noi(9, 4), .6, .72), .5), inn, S(98, 52, 28))
    c = n.mix(n.ss(n.bb, .4, .6), c, inn)
    ash = n.mix(n.ss(n.noi(4, 6, .7), .35, .7), S(84, 82, 78), S(156, 152, 146))
    cb = n.vor(22); ash = n.mix(n.ss(cb.outputs["Distance"], .2, .05), ash, S(20, 18, 17))
    c = n.mix(n.ss(n.g, .4, .6), c, ash)
    h = n.m("ADD", n.m("MULTIPLY", n.noi(14, 6, .7), .5), n.m("MULTIPLY", rem, .3))
    n.finish(c, .9, h, .02, bn)
    # 가루 판
    n = N(mat("Dust")); c, h = sand_col(n); n.finish(c, .96, h, .03)


def dust_alpha(n):
    uv = n.n("ShaderNodeTexCoord").outputs["UV"]; sx = n.n("ShaderNodeSeparateXYZ"); n.l(uv, sx.inputs[0])
    u = n.m("MULTIPLY", n.m("SUBTRACT", sx.outputs[0], .5), 2); v = n.m("MULTIPLY", n.m("SUBTRACT", sx.outputs[1], .5), 2)
    r = n.m("SQRT", n.m("ADD", n.m("MULTIPLY", u, u), n.m("MULTIPLY", v, v)))
    q = n.m("ADD", r, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(.7, 6, .62, .5), .5), .9))
    film = n.m("MULTIPLY", n.ss(q, .95, .3), .85)
    grains = n.m("MULTIPLY", n.ss(n.vor(40).outputs["Distance"], .22, .08), n.ss(q, 1.15, .7))
    lim = n.ss(r, .98, .85)
    return n.m("MULTIPLY", n.m("MAXIMUM", film, grains), lim)


def bake_to(objs, name, size, kind, samples=8):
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
    a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(size, size, 4).copy()


def save(a, path, rgba=False):
    h, w = a.shape[:2]
    im = bpy.data.images.new("sv", w, h, alpha=rgba)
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
    sc.world = sc.world or bpy.data.worlds.new("w")
    for o in bpy.data.objects:
        o.hide_render = True
    groups = {"Bag": [o for o in bpy.data.objects if o.name[:5] in ("L_bag", "L_bur", "L_san")],
              "Drum": [o for o in bpy.data.objects if o.name.startswith("L_dr")]}
    for tag, obs in groups.items():
        MODE[0] = "pbr"; mats()
        ao = bake_to(obs, "ao" + tag, TEX, "AO", 12)[..., :1]
        save(bake_to(obs, "n" + tag, TEX, "NORMAL", 4), OUT + "BC_%s_Normal.png" % tag)
        save(bake_to(obs, "r" + tag, TEX, "ROUGHNESS", 1), OUT + "BC_%s_Roughness.png" % tag)
        c = bake_to(obs, "c" + tag, TEX, "DIFFUSE", 3); c[..., :3] *= .5 + .5 * ao; c[..., 3] = 1
        save(c, OUT + "BC_%s_Color.png" % tag)
        if tag == "Drum":
            MODE[0] = "metal"; mats()
            mt = bake_to(obs, "m" + tag, TEX, "EMIT", 1); mt[..., 3] = 1
            save(mt, OUT + "BC_Drum_Metalness.png")
            print("금속 평균", float(mt[..., 0].mean()))
        for o in obs:
            o.hide_render = True
    MODE[0] = "pbr"; mats()
    me = bpy.data.meshes.new("dq"); me.from_pydata([(0, 0, 0), (DUST, 0, 0), (DUST, DUST, 0), (0, DUST, 0)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        ul.data[i].uv = q
    me.color_attributes.new("R", "FLOAT_COLOR", "CORNER"); me.materials.append(mat("Dust"))
    dq = link("dq", me)
    c = bake_to([dq], "dcol", DTEX, "DIFFUSE", 3)
    save(bake_to([dq], "dnrm", DTEX, "NORMAL", 4), OUT + "BC_Dust_Normal.png")
    n = N(mat("Dust")); sand_col(n); al = dust_alpha(n)
    em = n.n("ShaderNodeEmission"); n.l(al, em.inputs[0]); n.l(em.outputs[0], n.out.inputs[0])
    a = bake_to([dq], "dalp", DTEX, "EMIT", 3)
    c[..., 3] = np.clip(a[..., 0], 0, 1); save(c, OUT + "BC_Dust_Color.png", True)
    print("DUST 알파 평균", float(c[..., 3].mean()))


def tex_mat(name, tag, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    def img(f, col=True):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(OUT + f)
        if not col:
            i.image.colorspace_settings.name = "Non-Color"
        return i
    i = img("BC_%s_Color.png" % tag); t.links.new(i.outputs[0], b.inputs["Base Color"])
    if alpha:
        i.image.alpha_mode = "CHANNEL_PACKED"; t.links.new(i.outputs[1], b.inputs["Alpha"])
    k = t.nodes.new("ShaderNodeNormalMap"); t.links.new(img("BC_%s_Normal.png" % tag, False).outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
    if tag != "Dust":
        t.links.new(img("BC_%s_Roughness.png" % tag, False).outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = .95
    if tag == "Drum":
        t.links.new(img("BC_Drum_Metalness.png", False).outputs[0], b.inputs["Metallic"])
    return m


def flat(name, rgb, rough=.8, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = S(*rgb) + (1,); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m


def boxo(name, c, s, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return link(name, me)


def do_prev():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.name.startswith("L_"):
            bpy.data.objects.remove(o)
    bag, drum, dust = tex_mat("tB", "Bag"), tex_mat("tD", "Drum"), tex_mat("tU", "Dust", True)
    wire = flat("wire", (105, 60, 40), .75, .3)
    for o in bpy.data.objects:
        me = o.data
        tgt = dust if o.name.endswith("_Dust") else wire if o.name.startswith("BW_") else drum if o.name.startswith("DR_") else bag
        me.materials.clear(); me.materials.append(tgt)
        for p in me.polygons:
            p.material_index = 0
    asph = flat("asph", (74, 72, 70), .9); conc = flat("conc", (150, 146, 138), .85); dirt = flat("dirt", (104, 92, 76), .95); man = flat("man", (200, 200, 200), .6)
    boxo("g", (0, 0, -1), (400, 400, 2), asph)
    # 진열 줄: 기준물(캐릭터 5, Jersey 3, 기존 드럼 2.25×3.5) + 부품
    lay = {"SB_Wall_L": (0, 0, 0), "SB_Wall_S": (16, 0, 0), "SB_Wall_Burst": (27, 0, 0), "SB_Loose": (38, 0, 0),
           "DR_Blue": (0, 14, 0), "DR_Red": (3.2, 14, 0), "DR_OD": (6.4, 14, 0), "DR_Fallen": (10.5, 14, 0), "DR_Burnt": (15, 14, 0), "DR_BurntFallen": (19.5, 14, 0),
           "BW_Coil_L": (31, 14, 0), "BW_Coil_S": (43, 14, 0)}
    for n, p in lay.items():
        for s in ("", "_Dust"):
            o = bpy.data.objects.get(n + s)
            if o:
                o.location = p
    cap = bpy.data.meshes.new("cap"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.9)
    for v in bm.verts:
        v.co.z = v.co.z * 2.78 + 2.5 if True else 0
    bm.to_mesh(cap); bm.free(); cap.materials.append(man)
    for p in ((-8.5, -.5), (-6, 13.5)):
        link("man", cap).location = (p[0], p[1], 0)
    boxo("jersey", (-12, 0, 1.5), (1.6, 10, 3), conc)
    # D 자리 모형: 끊긴 길 끝 (x −40 앞) — 폐차 대신 상자, Jersey 2, 벽·통·철조망
    ox = 80
    boxo("dirtend", (ox, 6, -.05), (30, 6, .2), dirt)
    boxo("jA", (ox - 9, 1, 1.5), (10, 1.6, 3), conc); boxo("jB", (ox + 10.5, 1.5, 1.5), (10, 1.6, 3), conc)
    car = boxo("car", (ox + 2, 9, 2.6), (24, 10, 5.2), flat("car", (88, 70, 58), .8)); car.rotation_euler.z = .35
    for n, p, rz in (("SB_Wall_L", (ox - 1, -2, 0), 0), ("SB_Wall_Burst", (ox + 8.4, -1.2, 0), -.12), ("DR_Red", (ox - 7.6, -4.2, 0), 0),
                     ("DR_Fallen", (ox - 4.4, -5.4, 0), 0), ("DR_Burnt", (ox + 13.3, -3.4, 0), 0), ("BW_Coil_L", (ox + .5, -7.8, 0), .04)):
        src = bpy.data.objects[n]; o = bpy.data.objects.new(n + "_D", src.data); sc.collection.objects.link(o); o.location = p; o.rotation_euler.z = rz
        d = bpy.data.objects.get(n + "_Dust")
        if d:
            od = bpy.data.objects.new(n + "_DD", d.data); sc.collection.objects.link(od); od.location = p; od.rotation_euler.z = rz
    link("man", cap).location = (ox - 3, -14, 0)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (.5, .56, .62, 1); sc.world = w
    s = bpy.data.lights.new("s", "SUN"); s.energy = 2.8; s.angle = .05; so = link("s", s); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    cam = link("c", bpy.data.cameras.new("c")); sc.camera = cam
    sc.view_settings.view_transform = "Standard"
    def shot(nm, loc, at, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True)
    shot("prev_bags.png", (16, -27, 8), (16, 0, 1.4), 20, 1800, 700)
    shot("prev_drums.png", (8, -3, 5.5), (8, 14, 1.6), 22, 1800, 700)
    shot("prev_wire.png", (37, 1, 5), (37, 14, 1.2), 24, 1600, 640)
    shot("prev_D_eye.png", (ox - 3, -30, 5), (ox, 0, 2), 30, 1600, 900)
    shot("prev_bag_close.png", (25, -8, 4.2), (27, -.5, 1.4), 35, 1300, 760)
    shot("prev_drum_close.png", (10, 7, 3.6), (10, 14, 1.4), 32, 1300, 760)


def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    info = {}; sel = []
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.name.startswith("L_"):
            continue
        me = o.data
        c = [[f(v.co[i] for v in me.vertices) for f in (min, max)] for i in range(3)]
        mid = [(q[0] + q[1]) / 2 for q in c]
        atlas = "Dust" if o.name.endswith("_Dust") else "Wire" if o.name.startswith("BW_") else "Drum" if o.name.startswith("DR_") else "Bag"
        info[o.name] = {"off": [round(-mid[0], 4), round(mid[2], 4), round(mid[1], 4)], "size": [round(c[0][1] - c[0][0], 4), round(c[2][1] - c[2][0], 4), round(c[1][1] - c[1][0], 4)],
                        "tris": sum(len(p.vertices) - 2 for p in me.polygons), "atlas": atlas}
        for ly in list(me.color_attributes):
            me.color_attributes.remove(ly)
        me.materials.clear(); me.materials.append(mat("Kit13" + atlas))
        for p in me.polygons:
            p.material_index = 0
        me.transform(Matrix.Rotation(math.pi, 4, "Z")); me.update(); o.select_set(True); sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "Barricade_Kit13.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit13_mesh.json", "w"), indent=1)
    print("EXP", {k: v["tris"] for k, v in info.items()})


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in st:
        st = ["build", "bake", "prev", "export"]
    for s in st:
        {"build": do_build, "bake": do_bake, "prev": do_prev, "export": do_export}[s]()
