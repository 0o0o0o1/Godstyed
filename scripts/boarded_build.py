# Town2 ⑦-10b 생존자 흔적 2: 판자로 막은 창·문 키트 (Kit14)
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/boarded_build.py -- <build|bake|prev|export|all>
#   (build+export 는 빠름, bake+prev 는 김 — 모양만 고칠 땐 build export 만 다시)
# 크기 기준 (2026-12-13, ShopStrip 실측 — Town_이어서할일 ⑦-10b)
#   캐릭터 키 5 · 판자 폭 0.62~0.9 × 두께 0.13 · 합판 3.6 × 7.2(또는 6.2) × 0.1
#   앞면 실제 구멍 5곳 (폭 × 높이, Roblox y): 문 3.5×7.4 (0.8..8.2) · 문 2.5×7.4 (0.8..8.2) · 창 7.5×5.6 (1.2..6.8)
#     · 깨진 창 8×2.4 (4.4..6.8) · 창 3×4.6 (3.6..8.2).  이미 막힌 앞 칸 폭 10~16 × 9.2 → 사용자 "몇 칸만 덧댐" (2026-12-13)
#   판자는 구멍 + 양쪽 0.4~0.8 걸침, 못은 끝에서 0.3 (틀에 박힘). 판자 길이 3종: S 4.4 · M 6.2 · L 9.4
# 모듈 좌표 (모든 모듈 같음)
#   원점 = 구멍(칸) 가운데 x · 지면 z 0 (= Roblox y 0.6) · 벽 접촉면 y 0 (= Roblox z −1048.6, 틀·판 바깥 면).
#   앞(바깥, 길) = −y, 모든 점 y ≤ 0, z ≥ 0. 구멍 밑은 z = (구멍 Roblox y 아래) − 0.6.
#   내보낼 때 Z 180° (Kit8·12·13 규칙) → Roblox 지역 X = −x, Y = z, Z = +y. 놓을 때: 원점 CFrame = (구멍 가운데 x, 0.6, −1048.6) * Angles(0, π, 0)
#   (지역 −Z = 바깥 → 세계 +Z = 길 쪽). 떨어진 판자(BD_Fallen)·기댄 판(BD_Lean)은 따로 — 바닥(잔해 띠 y≈0.75) 레이캐스트로 놓기.
# 원리 (Kit13 과 같음)
#   - 부품(L_: 판자 14·합판 3)만 UV·텍스처를 굽고, 모듈은 부품을 복제해 조립 → 아틀라스 2장 공유 (Board, Ply).
#   - 못 머리는 판자 부품 안에 (못 + 둘레 녹물이 같은 굽기). 못 빠진 자리는 구멍 + 녹 테만.
#   - 사선 버팀 부품은 최종 각도로 만들어 구움 → 녹물 줄이 세계 아래로 흐름. 나뭇결은 부품 자체 좌표(색 속성 Q)로.
#   - 겹치는 조각은 순서대로 앞으로 밀어 얹음 (합판 → 가로 판자 → 버팀 → 늘어진 판자), BVH 겹침 0 검사.
# 결과 exports/boarded/: Boarded_Kit14.fbx, kit14_mesh.json(off·size·tris·atlas·hole), BD_Board_*.png, BD_Ply_*.png, prev_*.png
import bpy, bmesh, json, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

OUT = "D:/god/exports/boarded/"
os.makedirs(OUT, exist_ok=True)
BLEND = OUT + "kit14.blend"
TEX = 2048
T, PT = .13, .1                    # 판자·합판 두께
NE = .3                            # 못 ~ 판자 끝 거리
LEN = {"S": 4.4, "M": 6.2, "L": 9.4}

# 판자 부품: 이름, 길이, 폭, 쪼개짐(끝 'L'/'R', 길이), 부러짐 끝, 왼끝 못, 오른끝 못, 사선 각도°, 빗김(miter: 끝, 기울기)
#   못 종류: n = 박힘, h = 빠진 구멍, b = 반쯤 빠져 굽은 못, p = 판자째 뜯겨 뒤로 삐죽 나온 못(떨어진 판자)
BOARDS = [
    ("L_S0", "S", .78, None, None, "nn", "nn", 0, None),
    ("L_S1", "S", .70, ("R", .9), None, "nn", "nh", 0, None),
    ("L_S2", "S", .84, None, None, "nh", "hb", 0, None),            # 늘어진 판자 (왼끝 못 하나로 매달림)
    ("L_S3", "S", .74, ("L", 1.1), None, "nn", "nn", 0, None),
    ("L_S4", "S", .66, None, None, "hn", "nn", 0, None),
    ("L_M0", "M", .74, None, None, "nn", "nn", 0, None),
    ("L_M1", "M", .82, ("L", 1.3), None, "bn", "nn", 0, None),
    ("L_M2", "M", .76, ("R", 1.0), None, "pp", "pp", 0, None),      # 떨어진 판자 (엎어짐, 못이 위로)
    ("L_M3", "M", .68, None, None, "nn", "hn", 0, None),
    ("L_M4", "M", .86, ("R", .8), None, "nn", "nn", 0, None),
    ("L_L0", "L", .80, None, None, "nn", "nn", 0, None),
    ("L_L1", "L", .72, ("R", 1.6), None, "nh", "hh", 0, None),     # 늘어진 긴 판자
    ("L_L2", "L", .86, None, None, "nn", "nb", 0, None),
    ("L_BA", "M", .76, None, None, "nn", "nn", -58, None),          # 문 3.5 사선 버팀
    ("L_BB", "M", .78, ("L", .9), None, "nn", "nn", 62, None),      # 문 2.5 X 한 줄
    ("L_BH1", 2.9, .72, None, None, "x", "nn", -62, ("L", -.674)),  # X 나머지 반쪽 (가운데 버팀에 맞춰 비스듬히 자름)
    ("L_BH2", 2.9, .72, None, None, "nn", "x", -62, ("R", -.674)),
    ("L_SB", 2.6, .74, None, "R", "bn", "x", 0, None),               # 부러진 조각 (떨어짐)
]
# 합판: 이름, 폭, 높이, 깨진 모서리(None 또는 (오른쪽 위 a, b)), 성질(0 보통, 1 물먹어 벗겨짐)
PLIES = [("L_P0", 3.6, 7.2, None, 0), ("L_P1", 3.6, 6.2, (1.5, 2.1), 0), ("L_P2", 3.6, 7.2, None, 1)]


def mat(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def link(name, me):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def bm_obj(bm, name, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(mat(m))
    return link(name, me)


def set_layers(bm, faces, col):
    cl = bm.loops.layers.float_color.get("R") or bm.loops.layers.float_color.new("R")
    q = bm.loops.layers.float_color.get("Q") or bm.loops.layers.float_color.new("Q")
    for f in faces:
        for lp in f.loops:
            lp[cl] = col
            c = lp.vert.co
            lp[q] = (c.x, c.y, c.z, 1)


# ---------------------------------------------------------------- 판(판자·합판) 격자
def slab(bm, xs, zs, keep, dup_at=None, gapf=None):
    """xz 격자 → 뒤판(y 0, 법선 +y) 면. keep(i, j) False 인 칸은 뺌. dup_at(i) → 그 열의 쪼갬 줄 j (윗칸용 겹꼭짓점)."""
    V = [[bm.verts.new((x, 0, z)) for z in zs] for x in xs]
    U = {}
    if dup_at:
        for i in range(len(xs)):
            js = dup_at(i)
            if js is not None:
                U[i] = (js, bm.verts.new(V[i][js].co))
    faces = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            if not keep(i, j):
                continue
            a, b, c, d = V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]
            if i in U and U[i][0] == j:
                a = U[i][1]
            if i + 1 in U and U[i + 1][0] == j:
                b = U[i + 1][1]
            faces.append(bm.faces.new([a, d, c, b]))
    return V, U, faces


def solid(bm, faces, t):
    ret = bmesh.ops.extrude_face_region(bm, geom=faces)
    nv = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, -t, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def cyl(bm, p, axis, r, h, seg=7, dome=0.0):
    """p 에서 axis 방향으로 h 만큼 원기둥 (+끝 볼록)."""
    axis = axis.normalized()
    u = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < .9 else Vector((1, 0, 0))).normalized(); w = axis.cross(u)
    a = [bm.verts.new(p + r * (math.cos(math.tau * k / seg) * u + math.sin(math.tau * k / seg) * w)) for k in range(seg)]
    b = [bm.verts.new(v.co + axis * h) for v in a]
    fs = [bm.faces.new([a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]]) for k in range(seg)]
    fs.append(bm.faces.new(a[::-1]))
    if dome:
        c = bm.verts.new(p + axis * (h + dome))
        fs += [bm.faces.new([b[k], b[(k + 1) % seg], c]) for k in range(seg)]
    else:
        fs.append(bm.faces.new(b))
    return fs


def wire(bm, pts, r=.016, sides=4):
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = t.cross(Vector((0, 0, 1)));
        if n.length < .1:
            n = t.cross(Vector((1, 0, 0)))
        n.normalize(); b = t.cross(n)
        rings.append([bm.verts.new(p + r * (math.cos(math.tau * k / sides) * n + math.sin(math.tau * k / sides) * b)) for k in range(sides)])
    fs = []
    for a, c in zip(rings, rings[1:]):
        fs += [bm.faces.new([a[k], a[(k + 1) % sides], c[(k + 1) % sides], c[k]]) for k in range(sides)]
    fs.append(bm.faces.new(rings[0][::-1])); fs.append(bm.faces.new(rings[-1]))
    return fs


def nail(bm, tree, x, z, kind, R):
    """못 머리·굽은 못·뒤로 삐죽 나온 못. 돌려준 면은 재질 1."""
    fs = []
    hf = tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    if hf[0] is None:
        return fs, None
    yf = hf[0].y
    if kind in "np":
        fs += cyl(bm, Vector((x, yf + .012, z)), Vector((0, -1, 0)), R.uniform(.045, .055), .032, 7, .008)
    if kind == "b":
        a = R.uniform(0, math.tau); d = Vector((math.cos(a), 0, math.sin(a)))
        pts = [Vector((x, yf + .01, z)), Vector((x, yf - .1, z)) + d * .01, Vector((x, yf - .17, z)) + d * .05, Vector((x, yf - .2, z)) + d * .14]
        fs += wire(bm, pts, .017)
        fs += cyl(bm, pts[-1] - d * .004, d, .045, .02, 7)
    if kind == "p":
        hb = tree.ray_cast(Vector((x, 5, z)), Vector((0, -1, 0)))
        yb = hb[0].y if hb[0] is not None else 0
        a = R.uniform(0, math.tau); d = Vector((math.cos(a), 0, math.sin(a)))
        k = R.uniform(.0, .12)
        pts = [Vector((x, yb - .01, z)), Vector((x, yb + .14, z)) + d * k * .2, Vector((x, yb + .26, z)) + d * k, Vector((x, yb + .33, z)) + d * k * 2.2]
        fs += wire(bm, pts, .016)
    return fs, yf


def board(spec, R):
    name, ln, W, split, broken, nl, nr, ang, miter = spec
    L = LEN[ln] if isinstance(ln, str) else ln
    nu = max(8, int(round(L / .28))); nv = 6 if broken else 4
    xs = [-L / 2 + L * i / nu for i in range(nu + 1)]
    zs = [-W / 2 + W * j / nv for j in range(nv + 1)]
    js = nv // 2
    tip = None
    if split:
        side, ls = split
        tip = min(i for i in range(nu + 1) if xs[i] >= L / 2 - ls) if side == "R" else max(i for i in range(nu + 1) if xs[i] <= -L / 2 + ls)
    dup = (lambda i: js if (tip is not None and ((split[0] == "R" and i > tip) or (split[0] == "L" and i < tip))) else None) if split else None
    bm = bmesh.new()
    V, U, faces = slab(bm, xs, zs, lambda i, j: True, dup)
    sd = R.uniform(0, 99)
    # 끝: 톱질한 끝은 살짝 들쭉날쭉, 부러진 끝은 가시처럼, 빗김 끝은 비스듬히
    for e, i in (("L", 0), ("R", nu)):
        sg = -1 if e == "L" else 1
        for j in range(nv + 1):
            v = V[i][j]
            if broken == e:
                v.co.x -= sg * (R.uniform(.0, .32) if j % 2 else R.uniform(.0, .1))
            else:
                v.co.x += R.uniform(-.018, .018)
            if miter and miter[0] == e:
                v.co.x += miter[1] * v.co.z
        if broken == e:      # 둘째 열도 조금 흐트러뜨려 날카로운 결 조각처럼
            for j in range(nv + 1):
                V[i - sg][j].co.x -= sg * R.uniform(0, .06)
        if miter and miter[0] == e and i in U:
            U[i][1].co.x = V[i][js].co.x
    for i, (j0, u) in U.items():
        u.co.x = V[i][j0].co.x
    # 쪼개짐: 틈 벌리고 아래 갈래는 바깥으로 휨
    if split:
        side, ls = split
        for i, (j0, u) in U.items():
            k = abs(xs[i] - xs[tip]) / ls
            g = .055 * k ** 1.3
            V[i][j0].co.z -= g / 2; u.co.z += g / 2
    solid(bm, faces, T)
    cup, tw, bow, bz = R.uniform(.0, .035), R.uniform(-.03, .03), R.uniform(.0, .04), R.uniform(-.04, .04)
    for v in bm.verts:
        xr, zr = v.co.x / (L / 2), v.co.z / (W / 2)
        v.co.y -= cup * zr * zr + tw * xr * zr + bow * (1 - xr * xr)
        v.co.z += bz * (1 - xr * xr)
        if split:
            side, ls = split
            dd = (v.co.x - (L / 2 - ls)) if side == "R" else ((-L / 2 + ls) - v.co.x)
            if dd > 0 and v.co.z < (zs[js] + .001):
                v.co.y -= .05 * (dd / ls) ** 2
    my = max(v.co.y for v in bm.verts)
    for v in bm.verts:
        v.co.y -= my
    set_layers(bm, bm.faces, (R.random(), R.random(), R.random(), 1))
    for f in bm.faces:
        f.material_index = 0
    # 못
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    nails = []
    for e, ks in (("L", nl), ("R", nr)):
        if ks == "x":
            continue
        sg = -1 if e == "L" else 1
        zz = (-W * .26, W * .26) if len(ks) == 2 else (R.uniform(-.1, .1),)
        for k, z in zip(ks, zz):
            x = sg * (L / 2 - NE - R.uniform(-.04, .06))
            if miter and miter[0] == e:
                x += miter[1] * z
            fs, yf = nail(bm, tree, x, z + R.uniform(-.04, .04), k, R)
            for f in fs:
                f.material_index = 1
            set_layers(bm, fs, (0, R.random(), 0, 1))
            nails.append([x, z, k])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    if ang:
        Mr = Matrix.Rotation(-math.radians(ang), 4, "Y")
        bmesh.ops.transform(bm, matrix=Mr, verts=bm.verts)
        for q in nails:
            p = Mr @ Vector((q[0], 0, q[1])); q[0], q[1] = p.x, p.z
    o = bm_obj(bm, name, ["M_" + name[2:], "Nail"])
    o["kind"] = "board"; o["L"] = L; o["W"] = W; o["ang"] = ang
    o["nails"] = json.dumps(nails)
    zsv = [v.co.z for v in o.data.vertices]; o["zmin"] = min(zsv); o["zmax"] = max(zsv)
    return o


def ply(spec, R):
    name, W, H, corner, wet = spec
    nu, nv = int(round(W / .3)), int(round(H / .3))
    xs = [-W / 2 + W * i / nu for i in range(nu + 1)]
    zs = [-H / 2 + H * j / nv for j in range(nv + 1)]
    sd = R.uniform(0, 99)

    def keep(i, j):
        if not corner:
            return True
        cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
        a, b = corner
        q = (cx - W / 2) / a + (cz - H / 2) / b + .28 * noise.noise(Vector((cx * 1.7, cz * 1.7, sd)))
        return q < -1
    bm = bmesh.new()
    V, U, faces = slab(bm, xs, zs, keep)
    # 깨진 가장자리 들쭉날쭉 (쪼개진 겹)
    used = {v for f in faces for v in f.verts}
    for v in [v for v in bm.verts if v not in used]:
        bm.verts.remove(v)
    bm.edges.ensure_lookup_table()
    edge_v = {v for e in bm.edges if len(e.link_faces) == 1 for v in e.verts}
    for v in edge_v:
        if corner and (v.co.x - W / 2) / corner[0] + (v.co.z - H / 2) / corner[1] > -1.6 and abs(v.co.x) < W / 2 - .01 and abs(v.co.z) < H / 2 - .01:
            v.co.x += R.uniform(-.09, .09); v.co.z += R.uniform(-.09, .09)
        else:
            v.co.x += R.uniform(-.008, .008) if abs(abs(v.co.x) - W / 2) < .01 else 0
    solid(bm, faces, PT)
    bow = R.uniform(.03, .07) * (1.6 if wet else 1)
    for v in bm.verts:
        zr, xr = v.co.z / (H / 2), v.co.x / (W / 2)
        v.co.y -= bow * (1 - zr * zr) + .02 * xr * zr
        if wet and v.co.z < -H / 2 + 1.2:          # 물먹어 아래가 부풀어 벌어짐
            k = (1 - (v.co.z + H / 2) / 1.2) ** 2
            v.co.y -= .03 * k * (1 if v.co.y < -PT / 2 else -.2)
    my = max(v.co.y for v in bm.verts)
    for v in bm.verts:
        v.co.y -= my
    set_layers(bm, bm.faces, (R.random(), R.random(), float(wet), 1))
    for f in bm.faces:
        f.material_index = 0
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    nails = []
    pts = []
    for z in np.arange(-H / 2 + .35, H / 2 - .2, 1.15):
        pts += [(-W / 2 + .18, z + R.uniform(-.1, .1)), (W / 2 - .18, z + R.uniform(-.1, .1))]
    for x in (-W / 2 + 1.2, 0, W / 2 - 1.2):
        pts += [(x + R.uniform(-.15, .15), -H / 2 + .18), (x + R.uniform(-.15, .15), H / 2 - .18)]
    for x, z in pts:
        if tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0] is None:
            continue
        if corner and (x - W / 2) / corner[0] + (z - H / 2) / corner[1] > -1.25:
            continue
        k = R.choices("nh", (.85, .15))[0]
        fs, yf = nail(bm, tree, x, z, k, R)
        for f in fs:
            f.material_index = 1
        set_layers(bm, fs, (0, R.random(), 0, 1))
        nails.append([x, z, k])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    o = bm_obj(bm, name, ["M_" + name[2:], "Nail"])
    o["kind"] = "ply"; o["W"] = W; o["H"] = H; o["wet"] = wet
    o["nails"] = json.dumps(nails)
    zsv = [v.co.z for v in o.data.vertices]; o["zmin"] = min(zsv); o["zmax"] = max(zsv)
    return o


# ---------------------------------------------------------------- 조립
def tree_of(meshes):
    vs, ps = [], []
    for me in meshes:
        o = len(vs)
        vs += [v.co.copy() for v in me.vertices]
        ps += [[o + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs, ps) if ps else None


def settle_y(me, under, axis, eps=.012):
    """조각을 앞으로(−y) 밀어 아래 조각·벽(y 0) 앞에 얹음. 축 방향으로 기울기 허용 (한쪽은 틀, 한쪽은 합판 위)."""
    ut = tree_of(under) if under else None
    pt = tree_of([me])
    ax = Vector((axis[0], 0, axis[1])).normalized()
    samples = []                       # (축 위치 t, 필요한 y 이동 ≤)
    for v in me.vertices:
        lim = -v.co.y - eps * .2
        if ut:
            h = ut.ray_cast(Vector((v.co.x, -50, v.co.z)), Vector((0, 1, 0)))
            if h[0] is not None:
                lim = min(lim, h[0].y - eps - v.co.y)
        samples.append((v.co.dot(ax), lim))
    for um in under:
        for v in um.vertices:
            h = pt.ray_cast(Vector((v.co.x, 50, v.co.z)), Vector((0, -1, 0)))
            if h[0] is not None:
                samples.append((v.co.dot(ax), v.co.y - eps - h[0].y))
    ts = [s[0] for s in samples]; t0, t1 = min(ts), max(ts)
    if t1 - t0 < 1e-3:
        a, b = min(s[1] for s in samples), 0
    else:
        cut = (t1 - t0) / 3
        aL = min(s[1] for s in samples if s[0] <= t0 + cut)
        aR = min(s[1] for s in samples if s[0] >= t1 - cut)
        b = (aR - aL) / (t1 - t0 - cut)
        a = aL - b * (t0 + cut / 2)
        a += min(0, min(s[1] - (a + b * s[0]) for s in samples))
    for v in me.vertices:
        v.co.y += a + b * v.co.dot(ax)
    me.update()


class Mod:
    def __init__(s, name, hole=None):
        s.name, s.hole = name, hole
        s.pieces = []                  # (me, atlas, 이름)
        s.spans = []

    def add(s, part, M, axis=(1, 0), settle=True, span=False):
        src = bpy.data.objects[part]
        me = src.data.copy(); me.transform(M); me.update()
        if settle:
            settle_y(me, [p[0] for p in s.pieces], axis)
        s.pieces.append((me, "Ply" if src["kind"] == "ply" else "Board", part))
        if span:
            nails = [(M @ Vector((q[0], 0, q[1]))).x for q in json.loads(src["nails"]) if q[2] in "nb"]
            xs = [v.co.x for v in me.vertices]
            s.spans.append((part, min(xs), max(xs), nails))
        return me

    def check(s, ground=False):
        bad = 0
        trees = [(tree_of([p[0]]), p[2]) for p in s.pieces]
        for i in range(len(trees)):
            for j in range(i + 1, len(trees)):
                k = len(trees[i][0].overlap(trees[j][0]))
                if k:
                    bad += k; print("  겹침", s.name, trees[i][1], trees[j][1], k, flush=True)
        ys = [v.co.y for p in s.pieces for v in p[0].vertices]; zs = [v.co.z for p in s.pieces for v in p[0].vertices]
        ov = []
        if s.hole:
            w = s.hole[0]
            for part, x0, x1, nx in s.spans:
                ok = x0 <= -w / 2 - .4 and x1 >= w / 2 + .4 and all(abs(x) >= w / 2 + .05 for x in nx)
                if not ok:
                    ov.append((part, round(x0, 2), round(x1, 2), [round(x, 2) for x in nx]))
        tri = sum(len(p.vertices) - 2 for q in s.pieces for p in q[0].polygons)
        print("CHK", s.name, "조각", len(s.pieces), "겹침", bad, "y최대", round(max(ys), 4), "z최소", round(min(zs), 3),
              "걸침부족", ov or 0, "삼각형", tri, "PASS" if (bad == 0 and (ground or max(ys) <= 1e-3) and min(zs) >= -1e-3 and not ov) else "FAIL", flush=True)

    def out(s):
        for atlas in ("Board", "Ply"):
            ms = [p[0] for p in s.pieces if p[1] == atlas]
            if not ms:
                continue
            bm = bmesh.new()
            for me in ms:
                bm.from_mesh(me)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            nm = s.name + ("_Ply" if atlas == "Ply" else "")
            o = bm_obj(bm, nm, [])
            if s.hole:
                o["hole"] = list(s.hole)
        for p in s.pieces:
            bpy.data.meshes.remove(p[0])


def Mh(x, z, ang=0.0, y=0.0):
    """가로 판자: 가운데 (x, z), 기울기 ang° (+ = 오른쪽 위로)."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.radians(ang), 4, "Y")


def Mhang(part, end, px, pz, ang):
    """못 하나에 매달린 판자: end 끝 못을 (px, pz) 에 두고 ang° 돌림."""
    o = bpy.data.objects[part]
    q = [n for n in json.loads(o["nails"]) if n[2] == "n" and (n[0] < 0) == (end == "L")][0]
    return Matrix.Translation((px, 0, pz)) @ Matrix.Rotation(-math.radians(ang), 4, "Y") @ Matrix.Translation((-q[0], 0, -q[1]))


def axis_of(ang):
    return (math.cos(math.radians(ang)), math.sin(math.radians(ang)))


def build_modules():
    mods = []
    # 문 3.5 × 7.4 (구멍 z 0.2..7.6): 가로 판자 4 + 사선 버팀 + 늘어진 판자 1
    m = Mod("BD_Door35", (3.5, 7.4, .2))
    for p, x, z, a in (("L_S0", .02, 1.15, 2.5), ("L_S1", -.02, 2.75, -3), ("L_S3", .01, 5.05, 1.5), ("L_S4", -.02, 6.75, -2.2)):
        m.add(p, Mh(x, z, a), axis_of(a), span=True)
    m.add("L_BA", Mh(.05, 3.95), axis_of(-58))
    m.add("L_S2", Mhang("L_S2", "L", -1.9, 4.05, -38), axis_of(-38))
    mods.append(m)
    # 문 2.5 × 7.4: 가로 3 + X (한 줄 통째 + 반쪽 둘)
    m = Mod("BD_Door25", (2.5, 7.4, .2))
    for p, x, z, a in (("L_S3", -.1, 1.0, -2), ("L_S4", .12, 4.1, 3), ("L_S0", -.05, 7.05, -1.5)):
        m.add(p, Mh(x, z, a), axis_of(a), span=True)
    m.add("L_BB", Mh(0, 4.0), axis_of(62))
    d2 = Vector((math.cos(math.radians(-62)), 0, math.sin(math.radians(-62))))
    for p, sg in (("L_BH1", 1), ("L_BH2", -1)):
        c = Vector((0, 0, 4.0)) + d2 * sg * (.47 + .06 + 1.45)
        m.add(p, Mh(c.x, c.z), axis_of(-62))
    mods.append(m)
    # 창 7.5 × 5.6 (z 0.6..6.2): 왼쪽 합판 한 장 + 오른쪽 가로 판자 4 (왼끝은 합판 위)
    m = Mod("BD_Win75", (7.5, 5.6, .6))
    m.add("L_P1", Mh(-2.38, .25 + 3.1), (0, 1))
    for p, x, z, a in (("L_M0", 1.6, 1.15, 1.5), ("L_M3", 1.55, 2.6, -2), ("L_M4", 1.65, 4.15, 2.2), ("L_M1", 1.5, 5.6, -1)):
        m.add(p, Mh(x, z, a), axis_of(a))
    mods.append(m)
    # 깨진 창 8 × 2.4 (z 3.8..6.2): 긴 판자 2 + 한쪽 못 빠져 처진 긴 판자
    m = Mod("BD_Win80", (8.0, 2.4, 3.8))
    for p, x, z, a in (("L_L0", .1, 4.35, 1.2), ("L_L2", -.1, 5.75, -.8)):
        m.add(p, Mh(x, z, a), axis_of(a), span=True)
    m.add("L_L1", Mhang("L_L1", "L", -4.35, 5.05, -14), axis_of(-14))
    mods.append(m)
    # 작은 창 3 × 4.6 (z 3.0..7.6): 엇갈린 가로 판자 4 + 늘어진 판자
    m = Mod("BD_Win30", (3.0, 4.6, 3.0))
    for p, x, z, a in (("L_S4", .1, 3.4, 5.5), ("L_S0", -.1, 4.55, -5), ("L_S3", .08, 5.75, 6), ("L_S1", -.06, 7.2, -4)):
        m.add(p, Mh(x, z, a), axis_of(a), span=True)
    m.add("L_S2", Mhang("L_S2", "L", -1.95, 6.45, -33), axis_of(-33))
    mods.append(m)
    # 덧댄 칸 11 × 9.2: 합판 3 + 이음매 건너 판자 2
    m = Mod("BD_Bay11")
    m.add("L_P0", Mh(-3.66, .7 + 3.6), (0, 1))
    m.add("L_P2", Mh(0, .7 + 3.6), (0, 1))
    m.add("L_P1", Mh(3.66, .7 + 3.1), (0, 1))
    m.add("L_L2", Mh(-1.7, 2.2, -1), axis_of(-1))
    m.add("L_M0", Mh(1.9, 6.15, 1.5), axis_of(1.5))
    mods.append(m)
    # 덧댄 칸 15 × 9.2: 합판 3 + 한 장 떨어진 자리를 판자로, 위에 긴 판자
    m = Mod("BD_Bay15")
    m.add("L_P2", Mh(-5.33, .7 + 3.6), (0, 1))
    m.add("L_P0", Mh(-1.68, .7 + 3.6), (0, 1))
    m.add("L_P1", Mh(5.38, .7 + 3.1), (0, 1))
    for p, z, a in (("L_S0", 1.5, 1.5), ("L_S3", 3.0, -2), ("L_S4", 4.6, 2.5), ("L_S1", 6.3, -1.5)):
        m.add(p, Mh(1.85, z, a), axis_of(a))
    m.add("L_L0", Mh(-2.4, 7.45, .8), axis_of(.8))
    mods.append(m)
    for m in mods:
        m.check(); m.out()
    # 떨어진 판자 (엎어져 못이 위로) + 부러진 조각 — 따로 바닥에
    m = Mod("BD_Fallen")
    Rx = Matrix.Rotation(math.pi / 2, 4, "X")
    m.add("L_M2", Matrix.Translation((0, 0, T + .01)) @ Matrix.Rotation(.25, 4, "Z") @ Rx, settle=False)
    m.add("L_SB", Matrix.Translation((.6, -1.6, .01)) @ Matrix.Rotation(-.55, 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X"), settle=False)
    for me, _, _ in m.pieces:
        zmn = min(v.co.z for v in me.vertices)
        for v in me.vertices:
            v.co.z -= zmn - .004
    m.check(True); m.out()
    # 벽에 기댄 합판 + 판자
    m = Mod("BD_Lean")
    for p, x, a, roll, vert in (("L_P0", 0, .2, .02, False), ("L_L2", 2.6, .13, -.05, True)):
        src = bpy.data.objects[p]
        Mv = Matrix.Rotation(-math.pi / 2, 4, "Y") if vert else Matrix()
        M0 = Matrix.Rotation(roll, 4, "Y") @ Matrix.Rotation(-a, 4, "X") @ Mv
        me = src.data.copy(); me.transform(M0)
        my = max(v.co.y for v in me.vertices); mz = min(v.co.z for v in me.vertices)
        me.transform(Matrix.Translation((x, -my - .005, -mz + .004))); me.update()
        m.pieces.append((me, "Ply" if src["kind"] == "ply" else "Board", p))
    m.check(); m.out()


def do_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R = random.Random(14014)
    boards = [board(s, R) for s in BOARDS]
    plies = [ply(s, R) for s in PLIES]

    def unwrap(obs, tag):
        for i, o in enumerate(obs):
            o.location = ((i % 6) * 12, (i // 6) * 12, 0)
            if not o.data.uv_layers:
                o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.003)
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
    unwrap(boards, "Board")
    unwrap(plies, "Ply")
    for o in boards + plies:
        for p in o.data.polygons:
            p.use_smooth = p.material_index == 1
    build_modules()
    for o in bpy.data.objects:
        if not o.name.startswith("L_"):
            me = o.data
            b = [tuple(round(q, 2) for q in (min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices))) for i in range(3)]
            print("MOD", o.name, "삼각형", len(me.polygons), "범위", b, flush=True)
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
        q = s.n("ShaderNodeVertexColor"); q.layer_name = "Q"; s.q = q.outputs[0]
        sq = s.n("ShaderNodeSeparateXYZ"); s.l(s.q, sq.inputs[0]); s.qx, s.qy, s.qz = sq.outputs
        v = s.n("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; s.l(a.outputs[0], v.inputs[0]); v.inputs[1].default_value = (37, 53, 71); s.l(s.q, v.inputs[2])
        s.p = v.outputs[0]
        g = s.n("ShaderNodeNewGeometry"); sn = s.n("ShaderNodeSeparateXYZ"); s.l(g.outputs["Normal"], sn.inputs[0]); s.nx, s.ny, s.nz = sn.outputs
        s.img = s.n("ShaderNodeTexImage")

    def n(s, k): return s.t.nodes.new(k)

    def l(s, a, b): s.t.links.new(a, b)

    def put(s, x, sock):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x + (1,) if len(x) == 3 else x
        else: s.l(x, sock)

    def vec(s, sx, sy, sz, base=None):
        k = s.n("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; s.l(base or s.p, k.inputs[0]); k.inputs[1].default_value = (sx, sy, sz); return k.outputs[0]

    def noi(s, sc, det=4, rough=.55, dist=0.0, vec=None):
        k = s.n("ShaderNodeTexNoise"); s.l(vec or s.p, k.inputs["Vector"])
        k.inputs["Scale"].default_value = sc; k.inputs["Detail"].default_value = det; k.inputs["Roughness"].default_value = rough; k.inputs["Distortion"].default_value = dist
        return k.outputs[0]

    def wave(s, sc, dist, det, direction, vec=None, rings=False):
        k = s.n("ShaderNodeTexWave"); s.l(vec or s.p, k.inputs["Vector"])
        k.wave_type = "RINGS" if rings else "BANDS"
        if rings:
            k.rings_direction = direction
        else:
            k.bands_direction = direction
        k.inputs["Scale"].default_value = sc; k.inputs["Distortion"].default_value = dist; k.inputs["Detail"].default_value = det
        k.inputs["Detail Scale"].default_value = 1.5
        return k.outputs["Fac"]

    def ss(s, x, a, b):
        k = s.n("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"; s.put(x, k.inputs[0]); s.put(a, k.inputs[1]); s.put(b, k.inputs[2])
        return k.outputs[0]

    def m(s, op, a, b=0.0):
        k = s.n("ShaderNodeMath"); k.operation = op; s.put(a, k.inputs[0]); s.put(b, k.inputs[1]); return k.outputs[0]

    def mix(s, f, a, b, mode="MIX"):
        k = s.n("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = mode
        s.put(f, k.inputs[0]); s.put(a, k.inputs[6]); s.put(b, k.inputs[7]); return k.outputs[2]

    def vor(s, sc, feat="F1", vec=None, rnd=1.0):
        k = s.n("ShaderNodeTexVoronoi"); k.feature = feat; s.l(vec or s.p, k.inputs["Vector"]); k.inputs["Scale"].default_value = sc
        k.inputs["Randomness"].default_value = rnd
        return k

    def edge(s, rad=.03):
        bv = s.n("ShaderNodeBevel"); bv.samples = 8; bv.inputs[0].default_value = rad
        g = s.n("ShaderNodeNewGeometry")
        d = s.n("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; s.l(bv.outputs[0], d.inputs[0]); s.l(g.outputs["True Normal"], d.inputs[1])
        return s.ss(d.outputs["Value"], .985, .80), bv.outputs[0]

    def finish(s, col, rough, h, dist, nrm=None):
        s.l(col, s.b.inputs["Base Color"]); s.put(rough, s.b.inputs["Roughness"]); s.b.inputs["Metallic"].default_value = 0
        k = s.n("ShaderNodeBump"); k.inputs["Strength"].default_value = 1; k.inputs["Distance"].default_value = dist; s.l(h, k.inputs["Height"])
        if nrm: s.l(nrm, k.inputs["Normal"])
        s.l(k.outputs[0], s.b.inputs["Normal"])


def S(r, g, b):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(c / 255) for c in (r, g, b))


def pick4(n, x, cols):
    c = n.mix(n.ss(x, .22, .24), cols[0], cols[1]); c = n.mix(n.ss(x, .47, .49), c, cols[2]); return n.mix(n.ss(x, .72, .74), c, cols[3])


def rust(n, nails):
    """못 자리마다 녹 테 + 아래로 흐른 녹물 줄 (부품 좌표 = 세계, 굽기 때). 돌려줌: (녹, 진한 테, 구멍)."""
    rr, ring, hole = 0.0, 0.0, 0.0
    for nx, nz, k in nails:
        dx = n.m("SUBTRACT", n.x, nx); dz = n.m("SUBTRACT", n.z, nz)
        d = n.m("SQRT", n.m("ADD", n.m("MULTIPLY", dx, dx), n.m("MULTIPLY", dz, dz)))
        big = 1.5 if k in "hp" else 1.0
        wob = n.m("MULTIPLY", n.m("SUBTRACT", n.noi(14, 3, .6), .5), .06)
        d2 = n.m("ADD", d, wob)
        halo = n.ss(d2, .13 * big, .035)
        down = n.m("MULTIPLY", -1, dz)
        ln = random.Random(hash((round(nx, 3), round(nz, 3)))).uniform(.5, 1.1) * big
        wd = n.m("ADD", .035, n.m("MULTIPLY", n.m("MAXIMUM", down, 0), .07))
        st = n.m("MULTIPLY", n.ss(n.m("ABSOLUTE", n.m("ADD", dx, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(3, 3, .5, 0, n.vec(1, 1, 1, n.geo)), .5), .08))), wd, 0),
                 n.m("MULTIPLY", n.ss(down, ln, 0), n.ss(down, -.03, .02)))
        st = n.m("MULTIPLY", st, n.ss(n.noi(2, 4, .6, 0, n.vec(5, 1, .6, n.geo)), .3, .55))
        rr = n.m("MAXIMUM", rr, n.m("MAXIMUM", halo, n.m("MULTIPLY", st, .85)))
        ring = n.m("MAXIMUM", ring, n.m("MULTIPLY", n.ss(d2, .07 * big, .045 * big), n.ss(d2, .02, .045 * big)))
        if k in "hp":
            hole = n.m("MAXIMUM", hole, n.ss(d, .03, .02))
    return rr, ring, hole


def mat_board(name, nails, zmin):
    n = N(mat(name)); e, bn = n.edge(.03)
    gp = n.vec(.22, 3.2, 3.2)                                       # 결은 길이 방향(Q x)으로 길게
    fib = n.wave(5, 7, 3, "Z", gp)
    late = n.ss(fib, .78, .97)                                      # 여름목(진한 결) 선
    base = n.mix(n.ss(n.noi(1.2, 5, .6, 0, gp), .3, .72), S(124, 120, 112), S(158, 152, 141))
    brown = n.mix(n.ss(n.noi(1.4, 5, .6, 0, gp), .3, .7), S(112, 102, 88), S(138, 126, 108))
    damp = n.mix(n.ss(n.noi(1.6, 5, .6, 0, gp), .3, .7), S(92, 92, 88), S(118, 116, 108))
    c = pick4(n, n.r, (base, base, brown, damp))
    # 남은 옛 칠 (일부만, 결 따라 벗겨짐)
    paintm = n.m("MULTIPLY", n.ss(n.r, .93, .95), n.ss(n.m("ADD", n.noi(2.2, 7, .7, 0, gp), n.m("MULTIPLY", late, -.3)), .55, .6))
    c = n.mix(paintm, c, n.mix(n.ss(n.noi(6, 4), .3, .7), S(132, 152, 138), S(156, 170, 156)))
    # 결 선, 바래 은빛 도는 결 사이, 미세 결
    c = n.mix(n.m("MULTIPLY", late, .55), c, n.mix(1, c, (.62, .6, .58), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(40, 3, .6, 0, n.vec(.08, 1, 1)), .55, .75), .25), c, S(170, 166, 156))
    # 갈라진 금 (결 따라 가늘고 김) + 옹이
    ck = n.vor(3.5, "DISTANCE_TO_EDGE", n.vec(.12, 2.6, 2.6))
    crack = n.m("MULTIPLY", n.ss(ck.outputs["Distance"], .025, .004), n.ss(n.noi(1.5, 4, .6, 0, gp), .48, .6))
    kn = n.vor(.9, "F1", n.vec(.55, 1.3, 1.3), .9)
    knot = n.m("MULTIPLY", n.ss(kn.outputs["Distance"], .11, .05), n.ss(n.g, .55, .6))
    knr = n.m("MULTIPLY", n.ss(kn.outputs["Distance"], .2, .1), n.ss(n.g, .55, .6))
    c = n.mix(n.m("MULTIPLY", knr, .5), c, S(96, 84, 70))
    c = n.mix(knot, c, S(58, 46, 36))
    c = n.mix(crack, c, S(44, 40, 36))
    # 가장자리 닳음, 아래 끝 때·이끼
    c = n.mix(n.m("MULTIPLY", e, .3), c, S(176, 170, 158))
    low = n.m("MULTIPLY", n.ss(n.z, zmin + .25, zmin), n.ss(n.noi(3, 5, .6), .4, .6))
    c = n.mix(n.m("MULTIPLY", low, .55), c, S(74, 70, 60))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", low, n.ss(n.noi(9, 4), .55, .7)), .6), c, S(84, 96, 70))
    # 뒷면(벽에 붙었던 면): 덜 바랜 갈색 + 얼룩
    back = n.ss(n.ny, .4, .7)
    bc = n.mix(n.ss(n.noi(1.5, 5, .6, 0, gp), .3, .7), S(138, 108, 78), S(166, 134, 98))
    bc = n.mix(n.m("MULTIPLY", late, .45), bc, S(104, 80, 58))
    bc = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.1, 6, .62), .58, .66), .6), bc, S(86, 72, 56))
    c = n.mix(back, c, bc)
    # 못 녹
    rr, ring, hole = rust(n, nails)
    rc = n.mix(n.ss(n.noi(10, 4, .6), .3, .7), S(112, 62, 34), S(150, 86, 44))
    c = n.mix(n.m("MINIMUM", n.m("MULTIPLY", rr, 1.1), 1), c, n.mix(.65, c, rc, "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", ring, .6), c, S(70, 40, 24))
    c = n.mix(hole, c, S(26, 20, 16))
    h = n.m("ADD", n.m("MULTIPLY", late, .35), n.m("MULTIPLY", n.noi(1, 4, .6, 0, n.vec(.1, 30, 30)), .25))
    h = n.m("SUBTRACT", h, n.m("ADD", n.m("MULTIPLY", crack, .9), n.m("MULTIPLY", hole, .8)))
    h = n.m("ADD", h, n.m("MULTIPLY", n.noi(12, 4), .12))
    rough = n.m("ADD", .86, n.m("MULTIPLY", n.noi(4, 3), .1))
    n.finish(c, rough, h, .012, bn)


def mat_ply(name, nails, wet, H):
    n = N(mat(name)); e, bn = n.edge(.02)
    fig = n.wave(.7, 16, 6, "X", n.vec(1, 1, .14))                 # 회전 깎기 합판의 넓은 무늬
    fig = n.m("MULTIPLY", fig, n.ss(n.noi(.7, 4, .6), .25, .65))
    c = n.mix(n.ss(n.noi(.8, 6, .6), .3, .72), S(132, 122, 104), S(160, 150, 130))
    c = n.mix(n.m("MULTIPLY", n.ss(fig, .6, .92), .22), c, S(108, 98, 82))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(30, 3, .6, 0, n.vec(1, 1, .1)), .55, .72), .25), c, S(172, 164, 148))
    # 물 먹은 아래쪽: 진한 띠 + 물자국 선 + 곰팡이
    zr = n.m("ADD", n.qz, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(1.2, 5, .6), .5), .5))
    wh = 1.6 if wet else .9
    lowz = -H / 2
    wetb = n.ss(zr, lowz + wh, lowz + wh * .3)
    tide = n.m("MULTIPLY", n.ss(zr, lowz + wh - .12, lowz + wh), n.ss(zr, lowz + wh + .06, lowz + wh - .02))
    c = n.mix(n.m("MULTIPLY", wetb, .55), c, S(96, 88, 76))
    c = n.mix(n.m("MULTIPLY", tide, .6), c, S(78, 68, 56))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", wetb, n.ss(n.noi(7, 5, .65), .55, .68)), .7), c, S(58, 62, 52))
    # 겉판 벗겨짐 (속 겹 드러남)
    dl = n.m("ADD", n.noi(1.1, 6, .65), n.m("MULTIPLY", n.bb, .1))
    peel = n.ss(dl, .71 - .03 * wet, .73 - .03 * wet)
    rim = n.m("MULTIPLY", n.ss(dl, .68 - .03 * wet, .71 - .03 * wet), n.m("SUBTRACT", 1, peel))
    inner = n.mix(n.ss(n.noi(3, 5, .6, 0, n.vec(1, 1, .3)), .35, .7), S(150, 134, 108), S(128, 112, 90))
    c = n.mix(peel, c, inner)
    c = n.mix(n.m("MULTIPLY", rim, .45), c, S(84, 76, 64))
    # 옆면 겹 줄무늬
    side = n.ss(n.m("ABSOLUTE", n.ny), .5, .2)
    lay = n.m("SINE", n.m("MULTIPLY", n.qy, 157))
    lc = n.mix(n.ss(lay, -.4, .5), S(78, 64, 48), S(176, 156, 118))
    c = n.mix(side, c, lc)
    c = n.mix(n.m("MULTIPLY", e, .35), c, S(170, 160, 140))
    back = n.ss(n.ny, .4, .7)
    bc = n.mix(n.ss(n.noi(.9, 5, .6), .3, .7), S(164, 142, 108), S(186, 166, 130))
    bc = n.mix(n.m("MULTIPLY", n.ss(fig, .6, .9), .4), bc, S(132, 110, 80))
    c = n.mix(back, c, bc)
    rr, ring, hole = rust(n, nails)
    rc = n.mix(n.ss(n.noi(10, 4, .6), .3, .7), S(112, 62, 34), S(150, 86, 44))
    c = n.mix(n.m("MINIMUM", n.m("MULTIPLY", rr, 1.1), 1), c, n.mix(.65, c, rc, "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", ring, .6), c, S(70, 40, 24))
    c = n.mix(hole, c, S(26, 20, 16))
    h = n.m("ADD", n.m("MULTIPLY", fig, .15), n.m("MULTIPLY", peel, -.5))
    h = n.m("ADD", h, n.m("MULTIPLY", n.noi(14, 4), .1))
    h = n.m("SUBTRACT", h, n.m("MULTIPLY", hole, .8))
    rough = n.m("ADD", .84, n.m("MULTIPLY", peel, .1))
    n.finish(c, rough, h, .01, bn)


def mat_nail():
    n = N(mat("Nail"))
    c = n.mix(n.ss(n.noi(40, 5, .7, 0, n.geo), .3, .7), S(58, 40, 30), S(128, 70, 36))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(90, 3, .6, 0, n.geo), .6, .75), .5), c, S(90, 88, 84))
    n.finish(c, .78, n.noi(120, 3, .6, 0, n.geo), .004)


def mats():
    for o in bpy.data.objects:
        if o.name.startswith("L_"):
            nails = json.loads(o["nails"])
            if o["kind"] == "board":
                mat_board("M_" + o.name[2:], nails, o["zmin"])
            else:
                mat_ply("M_" + o.name[2:], nails, o["wet"], o["H"])
    mat_nail()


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


def gpu(sc):
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cp.compute_device_type = t; cp.get_devices()
                if any(d.type == t for d in cp.devices):
                    for d in cp.devices:
                        d.use = True
                    sc.cycles.device = "GPU"; print("GPU", t); return
            except TypeError:
                pass
    except Exception as ex:
        print("GPU 없음", ex)


def do_bake():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; gpu(sc)
    sc.world = sc.world or bpy.data.worlds.new("w")
    for i, o in enumerate(bpy.data.objects):
        o.hide_render = True
        if o.name.startswith("L_"):
            o.location = (i * 14, 0, 0)          # 겹쳐 있으면 AO 가 서로 가려 얼룩이 생김 (재질은 Object 좌표라 영향 없음)
    mats()
    groups = {"Board": [o for o in bpy.data.objects if o.name.startswith("L_") and o["kind"] == "board"],
              "Ply": [o for o in bpy.data.objects if o.name.startswith("L_") and o["kind"] == "ply"]}
    for tag, obs in groups.items():
        ao = bake_to(obs, "ao" + tag, TEX, "AO", 12)[..., :1]
        save(bake_to(obs, "n" + tag, TEX, "NORMAL", 4), OUT + "BD_%s_Normal.png" % tag)
        save(bake_to(obs, "r" + tag, TEX, "ROUGHNESS", 1), OUT + "BD_%s_Roughness.png" % tag)
        c = bake_to(obs, "c" + tag, TEX, "DIFFUSE", 3); c[..., :3] *= .55 + .45 * ao; c[..., 3] = 1
        save(c, OUT + "BD_%s_Color.png" % tag)
        for o in obs:
            o.hide_render = True


def tex_mat(name, tag):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    def img(f, col=True):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(OUT + f)
        if not col:
            i.image.colorspace_settings.name = "Non-Color"
        return i
    t.links.new(img("BD_%s_Color.png" % tag).outputs[0], b.inputs["Base Color"])
    k = t.nodes.new("ShaderNodeNormalMap"); t.links.new(img("BD_%s_Normal.png" % tag, False).outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
    t.links.new(img("BD_%s_Roughness.png" % tag, False).outputs[0], b.inputs["Roughness"])
    return m


def flat(name, rgb, rough=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = S(*rgb) + (1,); b.inputs["Roughness"].default_value = rough
    return m


def boxo(name, c, s, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return link(name, me)


# 미리보기 벽: ShopStrip 앞면 순서 (문 3.5 → 칸 → 창 7.5 → 깨진 창 8 → 문 2.5 → 창 3 → 칸), 간격은 줄임
PREV = [("BD_Door35", 0), ("BD_Bay11", 9.5), ("BD_Win75", 21), ("BD_Lean", 28.2), ("BD_Win80", 36), ("BD_Door25", 47), ("BD_Win30", 54), ("BD_Bay15", 66)]


def do_prev():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; gpu(sc); sc.cycles.samples = 64; sc.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.name.startswith("L_"):
            bpy.data.objects.remove(o)
    tb, tp = tex_mat("tB", "Board"), tex_mat("tP", "Ply")
    for o in bpy.data.objects:
        me = o.data; me.materials.clear(); me.materials.append(tp if o.name.endswith("_Ply") else tb)
        for p in me.polygons:
            p.material_index = 0
    for nm, x in PREV:
        for s in ("", "_Ply"):
            o = bpy.data.objects.get(nm + s)
            if o:
                o.location = (x, 0, 0)
    f = bpy.data.objects.get("BD_Fallen"); f.location = (1.2, -2.6, 0); f.rotation_euler.z = .3
    # 모형 벽 (ShopStrip 치수: 구멍, 칸 판, 간판 띠) — 미리보기에만
    wallm = flat("wall", (150, 152, 144), .85); trim = flat("trim", (112, 118, 116), .7); dark = flat("dark", (16, 15, 14), 1)
    sign = flat("sign", (70, 74, 76), .6); side = flat("side", (128, 124, 118), .9); asph = flat("asph", (70, 69, 67), .92)
    holes = [(0, 3.5, .2, 7.6), (21, 7.5, .6, 6.2), (36, 8, 3.8, 6.2), (47, 2.5, .2, 7.6), (54, 3, 3.0, 7.6)]
    X0, X1, H = -6, 75, 9.4
    edges = sorted({X0, X1} | {c - w / 2 for c, w, a, b in holes} | {c + w / 2 for c, w, a, b in holes})
    for a, b in zip(edges, edges[1:]):
        mid = (a + b) / 2
        hh = [h for h in holes if abs(mid - h[0]) < h[1] / 2]
        if hh:
            _, _, zb, zt = hh[0]
            if zb > .01:
                boxo("w", (mid, .3, zb / 2), (b - a, .6, zb), wallm)
            boxo("w", (mid, .3, (zt + H) / 2), (b - a, .6, H - zt), wallm)
            for z in (zb, zt):     # 틀
                boxo("fr", (mid, .35, z), (b - a + .3, .5, .18), trim)
        else:
            boxo("w", (mid, .3, H / 2), (b - a, .6, H), wallm)
    for c, w, zb, zt in holes:
        for sg in (-1, 1):
            boxo("fr", (c + sg * (w / 2 + .09), .35, (zb + zt) / 2), (.18, .5, zt - zb), trim)
    for cx, w in ((9.5, 11), (66, 15)):     # 막힌 칸 판 테두리
        for sg in (-1, 1):
            boxo("fr", (cx + sg * w / 2, .05, H / 2), (.2, .1, H), trim)
    boxo("sign", (35, -.05, H + .6), (X1 - X0, .5, 1.2), sign)
    boxo("in", (35, 6, 5), (X1 - X0 - 1, 10, 10), dark)
    boxo("side", (35, -4, -.05), (90, 8, .1), side); boxo("road", (35, -18, -.15), (90, 20, .1), asph)
    man = flat("man", (200, 200, 200), .6)
    cap = bpy.data.meshes.new("cap"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.9)
    for v in bm.verts:
        v.co.z = v.co.z * 2.78 + 2.5
    bm.to_mesh(cap); bm.free(); cap.materials.append(man)
    for p in ((-3.6, -2.4), (41.5, -3.2), (60.5, -2.8)):
        link("man", cap).location = (p[0], p[1], 0)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (.5, .55, .6, 1); sc.world = w
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.0; s.angle = .05; so = link("s", s); so.rotation_euler = (math.radians(52), 0, math.radians(-28))
    cam = link("c", bpy.data.cameras.new("c")); sc.camera = cam
    sc.view_settings.view_transform = "Standard"

    def shot(nm, loc, at, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True)
    shot("prev_front.png", (34.5, -62, 5.5), (34.5, 0, 4.6), 26, 2000, 640)
    shot("prev_door35_bay11.png", (2, -17, 4.8), (6, 0, 4.2), 30, 1600, 900)
    shot("prev_win75_80.png", (29, -19, 5), (29, 0, 4), 30, 1600, 900)
    shot("prev_door25_win30.png", (48, -14, 4.6), (51, 0, 4.4), 32, 1600, 900)
    shot("prev_bay15.png", (62, -18, 4.6), (66, 0, 4.4), 32, 1600, 900)
    shot("prev_close.png", (-1.6, -4.2, 5.2), (.4, 0, 4.3), 34, 1400, 900)


def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    info = {"_좌표": "원점 = 구멍(칸) 가운데 x · 지면(Roblox y 0.6) · 벽 접촉면(Roblox z −1048.6). Roblox 지역 X=−x, Y=z, Z=+y. "
                    "놓기: CFrame.new(구멍x, 0.6, −1048.6) * Angles(0, π, 0) * CFrame.new(off) (지역 −Z = 바깥). back = 원점에서 뒷면까지 지역 Z(≈0), ground = 맨 아래 지역 Y."}
    sel = []
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.name.startswith("L_"):
            continue
        me = o.data
        c = [[f(v.co[i] for v in me.vertices) for f in (min, max)] for i in range(3)]
        mid = [(q[0] + q[1]) / 2 for q in c]
        atlas = "Ply" if o.name.endswith("_Ply") else "Board"
        info[o.name] = {"off": [round(-mid[0], 4), round(mid[2], 4), round(mid[1], 4)], "size": [round(c[0][1] - c[0][0], 4), round(c[2][1] - c[2][0], 4), round(c[1][1] - c[1][0], 4)],
                        "tris": len(me.polygons), "atlas": atlas, "back": round(c[1][1], 4), "ground": round(c[2][0], 4)}
        if "hole" in o:
            info[o.name]["hole"] = [round(q, 3) for q in o["hole"]]      # 폭, 높이, 구멍 밑 z(지면 기준)
        for ly in list(me.color_attributes):
            me.color_attributes.remove(ly)
        me.materials.clear(); me.materials.append(mat("Kit14" + atlas))
        for p in me.polygons:
            p.material_index = 0
        me.transform(Matrix.Rotation(math.pi, 4, "Z")); me.update(); o.select_set(True); sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "Boarded_Kit14.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit14_mesh.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("EXP", {k: v["tris"] for k, v in info.items() if not k.startswith("_")})


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in st:
        st = ["build", "bake", "prev", "export"]
    for s in st:
        {"build": do_build, "bake": do_bake, "prev": do_prev, "export": do_export}[s]()
