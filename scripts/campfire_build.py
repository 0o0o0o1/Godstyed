# Town2 ⑦-10c 생존자 흔적 3: 꺼진 모닥불·야영 키트 (Kit15) — 며칠 전 떠난 불자리·조리·잠자리·앉을 것·짐
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/campfire_build.py -- <build|bake|prev|export|all>
#   (build+export 는 짧음, bake+prev 는 CPU 로 오래 → 백그라운드)
# 크기 (2026-12-16, 맵 기준물에 맞춤 — 1 m ≈ 3.6 스터드로 통일)
#   캐릭터 5 · Kit13 드럼 Ø2.25×3.5 · 모닥불 돌 둘레 바깥 Ø3.4 / 안 Ø2.2 · 장작 Ø0.25~0.4 · 통나무 의자 Ø1.1×4.6
#   나무 상자 2.0×1.4×1.4 · 플라스틱 의자 앉는 높이 1.6 / 전체 2.9 · 매트리스 3.2×6.6×0.7 · 냄비 Ø0.9 · 깡통 Ø0.35×0.45
#   방수포 7.6 폭 · 능선 3.95 (캐릭터가 기어 들어갈 높이) · 침낭 2.6×7.0
# 원리 (Kit13·14 와 같음)
#   - 부품(L_)만 UV·텍스처를 굽고 모듈은 부품 복제 → 아틀라스 공유. 매트리스 위 담요·방수포처럼 자리에 맞춰 휘는 것은
#     모듈 자리에서 바로 만든 하나뿐인 부품(L_ 이름, 항등 행렬).
#   - 쌓기 = drop(): 위에서 내려 아래 조각·땅(z 0)에 닿게 (조각 점 → 아래로 광선 + 아래 점 → 위로 광선), 한 축으로 기울기 허용(전단).
#   - 아틀라스 3장: Fire(돌·벽돌·숯 장작·나무·재), Soft(매트리스·담요·침낭·방수포·박스·배낭·밧줄), Metal(석쇠·냄비·깡통·숟가락·
#     플라스틱 의자·물통·병, 금속도 맵 포함) + 그을음 판 Soot (RGBA 1024, 땅에서 0.012 위).
#   - 한 모듈이 아틀라스 여럿이면 <모듈>_Fire / _Soft / _Metal / _Soot 로 나눔 — 원점 같음 (Roblox MeshPart 하나에 SurfaceAppearance 하나).
#   - 며칠 전 떠남: 재는 검고 숯 빛 없음, 불빛·연기 없음. Roblox 는 뒷면을 안 그림 → 천·방수포·박스는 두께 있는 닫힌 껍데기.
# 좌표: 앞 = −y, 바닥 = z 0, 원점 = 바닥 가운데. 내보낼 때 Z 180° (Kit8·12·13·14 규칙) → Roblox 지역 X = −x, Z = +y.
#   CK_StoveTop 원점 = Kit13 DR_Burnt 원점(드럼 바닥 가운데) → DR_Burnt 와 같은 피벗으로 놓으면 석쇠가 드럼 테 위에 얹힘.
# 결과 exports/campfire/: Campfire_Kit15.fbx, kit15_mesh.json(off·size·tris·atlas·mod), K15_{Fire,Soft,Metal}_*.png, K15_Soot_*.png, prev_*.png
import bpy, bmesh, json, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

OUT = "D:/god/exports/campfire/"
os.makedirs(OUT, exist_ok=True)
BLEND = OUT + "kit15.blend"
K13 = "D:/god/exports/barricade/kit13.blend"
K13TEX = "D:/god/exports/barricade/"
TEX, STEX = 2048, 1024
SOOT = 6.0
MATS = ["Stone", "Brick", "Char", "Wood", "Ash", "Fabric", "Tarp", "Card", "Rope", "Steel", "Plastic"]
MI = {m: i for i, m in enumerate(MATS)}
ATLASES = ("Fire", "Soft", "Metal")
TAU = math.tau


def sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz(x, y, z):
    return noise.noise(Vector((x, y, z)))


def mat(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def link(name, me):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def new_bm():
    bm = bmesh.new(); bm.loops.layers.float_color.new("R"); return bm


def paint(bm, faces, m, col):
    cl = bm.loops.layers.float_color.get("R") or bm.loops.layers.float_color.new("R")
    for f in faces:
        f.material_index = MI[m]
        for lp in f.loops:
            lp[cl] = col


def paintv(bm, faces, m, fn):
    cl = bm.loops.layers.float_color.get("R") or bm.loops.layers.float_color.new("R")
    for f in faces:
        f.material_index = MI[m]
        for lp in f.loops:
            lp[cl] = fn(lp.vert.co)


def absorb(dst, src):
    me = bpy.data.meshes.new("tmp"); src.to_mesh(me); src.free(); dst.from_mesh(me); bpy.data.meshes.remove(me)


def tmp_mesh(bm):
    me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free(); return me


def lib(bm, name, atlas, recalc=True):
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mat(m))
    o = link(name, me); o["atlas"] = atlas
    return o


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def Rz(a): return Matrix.Rotation(a, 4, "Z")
def Rx(a): return Matrix.Rotation(a, 4, "X")
def Ry(a): return Matrix.Rotation(a, 4, "Y")


# ---------------------------------------------------------------- 기본 모양
def seg_box(h, n, r):
    """둥근 모서리 상자 (가운데 원점). h 반 크기, n 축별 나눔, r 모서리 반지름."""
    bm = new_bm(); V = {}

    def gv(i, j, k):
        key = (i, j, k)
        if key not in V:
            p = Vector((-h[0] + 2 * h[0] * i / n[0], -h[1] + 2 * h[1] * j / n[1], -h[2] + 2 * h[2] * k / n[2]))
            q = Vector([max(-(h[a] - r), min(h[a] - r, p[a])) for a in range(3)])
            d = p - q
            if d.length > 1e-7:
                p = q + d.normalized() * r
            V[key] = bm.verts.new(p)
        return V[key]
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (0, n[a]):
            for u in range(n[b]):
                for w in range(n[c]):
                    def ix(uu, ww):
                        t = [0, 0, 0]; t[a] = s; t[b] = uu; t[c] = ww; return gv(*t)
                    q = [ix(u, w), ix(u + 1, w), ix(u + 1, w + 1), ix(u, w + 1)]
                    bm.faces.new(q if s else q[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def lathe(prof, seg, bm=None):
    bm = bm or new_bm(); rings = []
    for r, z in prof:
        if r < 1e-4:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(TAU * k / seg), r * math.sin(TAU * k / seg), z)) for k in range(seg)])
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


def tube(bm, pts, r, sides=6, closed=False, cap=True, flat=1.0, up=None, phase=0.0):
    rings = []; N = len(pts); prev = None
    for i, p in enumerate(pts):
        if closed:
            t = pts[(i + 1) % N] - pts[(i - 1) % N]
        else:
            t = pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]
        t.normalize()
        if up is not None:
            n = up - t * up.dot(t)
        elif prev is None:
            n = t.orthogonal()
        else:
            n = prev - t * prev.dot(t)
        if n.length < 1e-6:
            n = t.orthogonal()
        n.normalize(); prev = n; bn = t.cross(n)
        rr = r(i / max(1, N - 1)) if callable(r) else r
        rings.append([bm.verts.new(p + n * math.cos(a) * rr * flat + bn * math.sin(a) * rr)
                      for a in [TAU * k / sides + phase for k in range(sides)]])
    faces = []
    for i in range(N if closed else N - 1):
        A, B = rings[i], rings[(i + 1) % N]
        for k in range(sides):
            faces.append(bm.faces.new([A[k], A[(k + 1) % sides], B[(k + 1) % sides], B[k]]))
    if not closed and cap:
        faces.append(bm.faces.new(rings[0][::-1])); faces.append(bm.faces.new(rings[-1]))
    return faces


def hshell(bm, nx, ny, xy, ztop, zbot=None):
    """격자 높이장: xy(i,j)→(x,y), ztop/zbot(i,j)→z. zbot 없으면 윗면만 (가장자리가 땅 밑)."""
    T_ = [[bm.verts.new((*xy(i, j), ztop(i, j))) for j in range(ny + 1)] for i in range(nx + 1)]
    top = [bm.faces.new([T_[i][j], T_[i + 1][j], T_[i + 1][j + 1], T_[i][j + 1]]) for i in range(nx) for j in range(ny)]
    rest = []
    if zbot is not None:
        B = [[bm.verts.new((*xy(i, j), zbot(i, j))) for j in range(ny + 1)] for i in range(nx + 1)]
        rest += [bm.faces.new([B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], B[i][j]]) for i in range(nx) for j in range(ny)]
        loop = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
        for k in range(len(loop)):
            a, b = loop[k], loop[(k + 1) % len(loop)]
            rest.append(bm.faces.new([T_[a[0]][a[1]], B[a[0]][a[1]], B[b[0]][b[1]], T_[b[0]][b[1]]]))
    return top, rest


def gshell(bm, P, t, hint):
    """일반 격자 껍데기: P[i][j] 윗면 점, 법선 반대로 t 만큼 밑면."""
    nu, nv = len(P), len(P[0])

    def nrm(i, j):
        du = P[min(i + 1, nu - 1)][j] - P[max(i - 1, 0)][j]
        dv = P[i][min(j + 1, nv - 1)] - P[i][max(j - 1, 0)]
        n = du.cross(dv).normalized()
        return n if n.dot(hint) >= 0 else -n
    T_ = [[bm.verts.new(P[i][j]) for j in range(nv)] for i in range(nu)]
    B = [[bm.verts.new(P[i][j] - nrm(i, j) * t) for j in range(nv)] for i in range(nu)]
    fs = [bm.faces.new([T_[i][j], T_[i + 1][j], T_[i + 1][j + 1], T_[i][j + 1]]) for i in range(nu - 1) for j in range(nv - 1)]
    fs += [bm.faces.new([B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], B[i][j]]) for i in range(nu - 1) for j in range(nv - 1)]
    loop = [(i, 0) for i in range(nu - 1)] + [(nu - 1, j) for j in range(nv - 1)] + [(i, nv - 1) for i in range(nu - 1, 0, -1)] + [(0, j) for j in range(nv - 1, 0, -1)]
    for k in range(len(loop)):
        a, b = loop[k], loop[(k + 1) % len(loop)]
        fs.append(bm.faces.new([T_[a[0]][a[1]], B[a[0]][a[1]], B[b[0]][b[1]], T_[b[0]][b[1]]]))
    return fs


def ico(R, s, sub=2, wob=.16, sd=None):
    bm = new_bm(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    sd = R.uniform(0, 99) if sd is None else sd
    for v in bm.verts:
        p = v.co.copy()
        p *= 1 + wob * noise.noise(p * 1.2 + Vector((sd, 0, 0))) + wob * .3 * noise.noise(p * 3.3 + Vector((0, sd, 0)))
        v.co = Vector((p.x * s[0], p.y * s[1], p.z * s[2]))
    return bm


# ---------------------------------------------------------------- 부품: Fire
STONES = [(.70, .58, .46), (.64, .55, .40), (.72, .60, .50), (.66, .52, .44), (.60, .56, .38), (.68, .62, .48)]


def stone(name, R, sx, sy, sz):
    """둘레 돌: 지역 −y 쪽이 그을린 면 (둘레에서 불 쪽으로 돌림)."""
    bm = new_bm(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    sd = R.uniform(0, 99)
    planes = [(Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, 1))).normalized(), R.uniform(.6, .82)) for _ in range(3)]
    for v in bm.verts:
        p = v.co.copy()
        p *= 1 + .13 * noise.noise(p * 1.2 + Vector((sd, 0, 0))) + .04 * noise.noise(p * 3.3 + Vector((0, sd, 0)))
        for nr, off in planes:
            s = p.dot(nr) - off
            if s > 0:
                p -= nr * s * .85
        v.co = Vector((p.x * sx / 2, p.y * sy / 2, p.z * sz / 2))
    zb = -sz * .22
    for v in bm.verts:
        if v.co.z < zb:
            v.co.z = zb + (v.co.z - zb) * .2
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm
    var = R.random()
    paintv(bm, bm.faces, "Stone", lambda p: (var, sm(-.15, .9, -p.y / (sy / 2)) * (.55 + .45 * sm(0, sz, p.z)), 0, 1))
    return lib(bm, name, "Fire")


def brick(name, R, half=False, soot=1.0):
    hx = .19 if half else .38
    bm = seg_box((hx, .18, .115), (3 if half else 6, 3, 2), .022)
    sd = R.uniform(0, 99)
    corners = [Vector((sx * hx, sy * .18, sz * .115)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    chips = R.sample(corners, 2)
    for v in bm.verts:
        for c in chips:
            d = (v.co - c).length
            if d < .15:
                v.co -= (c - Vector((0, 0, 0))).normalized() * (.15 - d) * .7
        v.co += v.co.normalized() * .008 * nz(v.co.x * 9, v.co.y * 9, v.co.z * 9 + sd)
        v.co.z += .115
    var = R.random()
    paintv(bm, bm.faces, "Brick", lambda p: (var, soot * sm(-.2, 1.0, -p.y / .18), 0, 1))
    return lib(bm, name, "Fire")


def charlog(name, R, L, r0):
    """타다 남은 장작: 지역 +x 끝이 타서 뾰족, −x 끝은 자른 면."""
    n = 10; sd = R.uniform(0, 99); prof = [(0, 0)]
    for k in range(n + 1):
        z = L * k / n
        rr = r0 * (1 + .1 * nz(z * 2, sd, 0))
        if z > L - .7:
            rr *= max(.08, ((L - z) / .7) ** .75)
        prof.append((max(.02, rr), z))
    prof.append((0, L))
    bm = lathe(prof, 9)
    for v in bm.verts:
        q = Vector((v.co.x, v.co.y, 0))
        if q.length > 1e-4:
            v.co += q.normalized() * .025 * nz(v.co.x * 6, v.co.y * 6, v.co.z * 2 + sd)
    bmesh.ops.transform(bm, matrix=Ry(math.pi / 2), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((-L / 2, 0, 0)), verts=bm.verts)
    bm.normal_update()
    var = R.random()
    cut = [f for f in bm.faces if f.normal.x < -.85]
    paintv(bm, bm.faces, "Char", lambda p: (var, .4 + .6 * sm(-L / 2, L / 2, p.x), 0, 1))
    paintv(bm, cut, "Char", lambda p: (var, .35, 1, 1))
    return lib(bm, name, "Fire")


def firewood(name, R, L, r0, kind):
    """쪼갠 장작: 단면 yz (축 = 원래 통나무 축 = 원점), 반쪽은 평평한 면이 아래."""
    a0, a1 = {"half": (0, math.pi), "quarter": (0, math.pi / 2), "third": (0, 2.1)}[kind]
    na, nl = 7, 6; sd = R.uniform(0, 99); bm = new_bm(); rings = []
    for k in range(nl + 1):
        x = -L / 2 + L * k / nl
        ring = []
        for i in range(na + 1):
            a = a0 + (a1 - a0) * i / na
            rr = r0 * (1 + .07 * nz(x * .8, a * 2, sd))
            ring.append(bm.verts.new((x + .06 * math.sin(a) * (1 if k == nl else -1 if k == 0 else 0), rr * math.cos(a), rr * math.sin(a))))
        ring.append(bm.verts.new((x, .015 * nz(x, sd, 1), .015 * nz(x, sd, 2))))
        rings.append(ring)
    m = len(rings[0]); bark, split = [], []
    for k in range(nl):
        A, B = rings[k], rings[k + 1]
        for i in range(m):
            f = bm.faces.new([A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]])
            (bark if i < na else split).append(f)
    caps = [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    var = .78 + R.uniform(0, .15)
    paint(bm, bark, "Wood", (var, 0, 1, 1)); paint(bm, split, "Wood", (var, 0, 0, 1)); paint(bm, caps, "Wood", (var, 1, 0, 1))
    return lib(bm, name, "Fire", recalc=False)


def logseat(name, R, L=4.6, r0=.55):
    n = 14; sd = R.uniform(0, 99); prof = [(0, -.04)]
    for k in range(n + 1):
        z = L * k / n
        prof.append((r0 * (1 + .05 * nz(z * .7, sd, 0) + .06 * (1 - min(z, L - z) / .5 if min(z, L - z) < .5 else 0)), z))
    prof.append((0, L + .05))
    bm = lathe(prof, 18)
    for v in bm.verts:
        q = Vector((v.co.x, v.co.y, 0))
        if q.length > r0 * .5:
            a = math.atan2(v.co.y, v.co.x)
            v.co += q.normalized() * .035 * nz(v.co.z * .5, math.cos(a) * 3, math.sin(a) * 3 + sd)
    bmesh.ops.transform(bm, matrix=Ry(math.pi / 2), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((-L / 2, 0, 0)), verts=bm.verts)
    # 가지 자른 혹
    st = new_bm()
    tube(st, [Vector((.7, .25, .28)), Vector((.78, .45, .52)), Vector((.82, .55, .68))], lambda t: .11 - .02 * t, 8)
    absorb(bm, st)
    bm.normal_update()
    side = [f for f in bm.faces if abs(f.normal.x) < .8]
    ends = [f for f in bm.faces if abs(f.normal.x) >= .8]
    paint(bm, side, "Wood", (.12, 0, 1, 1)); paint(bm, ends, "Wood", (.12, 1, 0, 1))
    return lib(bm, name, "Fire")


def plank_bm(c, h, n, R, var, warp=.0):
    b = seg_box(h, n, .012)
    sd = R.uniform(0, 99)
    for v in b.verts:
        L = max(h)
        ax = 0 if h[0] == L else 1 if h[1] == L else 2
        t = v.co[ax] / L
        v.co += Vector(c)
        v.co.z += warp * (1 - t * t) if ax != 2 else 0
        v.co.x += .004 * nz(v.co.x * 5, v.co.y * 5, v.co.z * 5 + sd)
    b.normal_update()
    ends, sides = [], []
    for f in b.faces:
        L = max(h); ax = 0 if h[0] == L else 1 if h[1] == L else 2
        (ends if abs(f.normal[ax]) > .9 else sides).append(f)
    paint(b, sides, "Wood", (var, 0, 0, 1)); paint(b, ends, "Wood", (var, 1, 0, 1))
    return b


def crate(name, R):
    bm = new_bm(); X, Y, Z, th = 1.0, .7, 1.4, .06
    for sx in (-1, 1):
        for sy in (-1, 1):
            absorb(bm, plank_bm(((X - th - .07) * sx, (Y - th - .07) * sy, (Z - .06) / 2), (.07, .07, (Z - .06) / 2), (2, 2, 6), R, .42 + R.uniform(0, .06)))
    for z in (.2, .65, 1.1):
        for sy in (-1, 1):
            absorb(bm, plank_bm((0, (Y - th / 2) * sy, z), (X, th / 2, .17), (8, 1, 2), R, .38 + R.uniform(0, .14), R.uniform(-.015, .015)))
        for sx in (-1, 1):
            absorb(bm, plank_bm(((X - th / 2) * sx, 0, z), (th / 2, Y - th - .002, .17), (1, 6, 2), R, .38 + R.uniform(0, .14)))
    for y in (-.525, -.175, .175, .525):
        absorb(bm, plank_bm((0, y + R.uniform(-.01, .01), Z - .03), (X, .16, .03), (8, 2, 1), R, .38 + R.uniform(0, .14), R.uniform(-.02, .01)))
    return lib(bm, name, "Fire", recalc=False)


def pole(name, R, L, r0, r1, pointed=False):
    n = 8; sd = R.uniform(0, 99); prof = [(0, 0)] if not pointed else [(0, -.12)]
    for k in range(n + 1):
        z = L * k / n
        prof.append((r0 + (r1 - r0) * k / n + .008 * nz(z * 2, sd, 0), z))
    prof.append((0, L))
    bm = lathe(prof, 7)
    bmesh.ops.transform(bm, matrix=Ry(math.pi / 2), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((-L / 2, 0, 0)), verts=bm.verts)
    bm.normal_update()
    side = [f for f in bm.faces if abs(f.normal.x) < .8]; ends = [f for f in bm.faces if abs(f.normal.x) >= .8]
    paint(bm, side, "Wood", (.15, 0, 1, 1)); paint(bm, ends, "Wood", (.15, 1, 0, 1))
    return lib(bm, name, "Fire")


def ash_pile(name, R, rad, H, cx=0.0, cy=0.0, n=22):
    bm = new_bm(); sd = R.uniform(0, 99)

    def xy(i, j):
        return (cx + rad * 1.2 * (-1 + 2 * i / n), cy + rad * 1.2 * (-1 + 2 * j / n))

    def zt(i, j):
        x, y = xy(i, j); dx, dy = x - cx, y - cy
        q = math.hypot(dx, dy) / rad + .15 * nz(dx * 1.5, dy * 1.5, sd)
        f = max(0.0, 1 - q * q) ** 1.3
        return H * f * (1 + .25 * nz(dx * 4, dy * 4, sd + 3)) - .045 + .018 * nz(dx * 6, dy * 6, sd + 7)
    top, _ = hshell(bm, n, n, xy, zt)
    paint(bm, top, "Ash", (R.random(), 0, 0, 1))
    return lib(bm, name, "Fire", recalc=False)


# ---------------------------------------------------------------- 부품: Soft
def mattress(name, R):
    hx, hy, hz = 1.6, 3.3, .35
    bm = seg_box((hx, hy, hz), (14, 30, 3), .16)
    sd = R.uniform(0, 99); tc = Vector((.95, 2.35))
    torn = set()
    for v in bm.verts:
        x, y, z = v.co
        top = sm(-.05, .3, z)
        u, w = x / hx, y / hy
        sag = .09 * (1 - u * u) * (1 - w * w) + .035 * nz(x * .7, y * .7, sd)
        cx_ = max(-.8, min(.8, round(x / .8) * .8)); cy_ = max(-2.87, min(2.87, round(y / .82) * .82))
        dent = .035 * math.exp(-((x - cx_) ** 2 + (y - cy_) ** 2) / .02)
        z -= top * (sag + dent)
        if abs(x) > hx - .25:
            x += math.copysign(.03, x) * (1 - (z / hz) ** 2)
        q = ((x - tc.x) ** 2 + ((y - tc.y) / 1.3) ** 2) ** .5 / .42 + .25 * nz(x * 3, y * 3, sd + 4)
        if z > .1 and q < 1:
            z -= .07 * (1 - q) ** .5; torn.add(v)
        v.co = Vector((x, y, z))
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm
    bm.normal_update()
    paint(bm, bm.faces, "Fabric", (.1, 0, 0, 1))
    paint(bm, [f for f in bm.faces if sum(v in torn for v in f.verts) >= 3], "Fabric", (.1, 1, 0, 1))
    return lib(bm, name, "Soft")


def backpack(name, R):
    bm = seg_box((.62, .88, .38), (6, 8, 4), .2); sd = R.uniform(0, 99)
    for v in bm.verts:
        x, y, z = v.co
        if z > 0:
            z *= .82
        x *= 1 + .08 * (1 - (z / .38) ** 2)
        v.co = Vector((x, y, z)) + v.co.normalized() * .025 * nz(x * 3, y * 3, z * 3 + sd)
    pk = seg_box((.42, .36, .14), (4, 4, 2), .1)
    bmesh.ops.translate(pk, vec=Vector((0, -.32, .24)), verts=pk.verts)
    absorb(bm, pk)
    fl = seg_box((.58, .32, .06), (4, 3, 1), .05)
    for v in fl.verts:
        v.co.z -= .25 * max(0, v.co.y) ** 2 * 4
    bmesh.ops.translate(fl, vec=Vector((0, .62, .3)), verts=fl.verts)
    absorb(bm, fl)
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm
    body = list(bm.faces)
    up = Vector((0, 0, 1))
    st = []
    for sx, pts in ((-1, [(-.35, -.55, .07), (-.75, -1.05, .035), (-1.0, -1.6, .03), (-.75, -2.0, .03)]),
                    (1, [(.4, -.62, .07), (.6, -1.15, .035), (.45, -1.55, .03)])):
        st += tube(bm, [Vector(p) for p in pts], .156, 4, flat=.2, up=up, phase=math.pi / 4)
    st += tube(bm, [Vector((-.15, .9, .35)), Vector((-.1, 1.02, .5)), Vector((.1, 1.02, .5)), Vector((.15, .9, .35))], .035, 5)
    paint(bm, body, "Fabric", (.85, 0, 0, 1)); paint(bm, st, "Fabric", (.85, 0, 1, 1))
    return lib(bm, name, "Soft")


# ---------------------------------------------------------------- 부품: Metal
def pot(name, R):
    prof = [(0, 0), (.36, 0), (.42, .02), (.445, .06), (.45, .5), (.465, .535), (.47, .56), (.455, .58), (.435, .565),
            (.425, .53), (.425, .07), (.4, .045), (.33, .035), (0, .035)]
    bm = lathe(prof, 22)
    a0 = R.uniform(0, TAU)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > .3:
            da = (math.atan2(v.co.y, v.co.x) - a0 + math.pi) % TAU - math.pi
            w = math.exp(-(da / .35) ** 2 - ((v.co.z - .32) / .16) ** 2)
            v.co.x *= 1 - .13 * w; v.co.y *= 1 - .13 * w
    body = list(bm.faces)
    for sx in (-1, 1):
        e = seg_box((.03, .06, .04), (1, 2, 1), .01)
        bmesh.ops.translate(e, vec=Vector((sx * .47, 0, .47)), verts=e.verts); absorb(bm, e)
    tl = math.radians(28)
    pts = [Vector((.49 * math.cos(t), -.49 * math.sin(t) * math.cos(tl), .47 + .49 * math.sin(t) * math.sin(tl))) for t in [math.pi * k / 14 for k in range(15)]]
    hd = tube(bm, pts, .018, 5)
    bm.normal_update()
    paintv(bm, bm.faces, "Steel", lambda p: (.33, 1 - sm(.02, .42, p.z), 0, 1))
    inner = [f for f in body if math.hypot(*f.calc_center_median().xy) < .432 and f.calc_center_median().z > .03]
    paintv(bm, inner, "Steel", lambda p: (.33, 0, 1, 1))
    return lib(bm, name, "Metal", recalc=False)


def grill(name, R, X=1.3, Y=.85):
    bm = new_bm(); rc = .08; pts = []
    for cx, cy, a0 in ((X - rc, Y - rc, 0), (-X + rc, Y - rc, 90), (-X + rc, -Y + rc, 180), (X - rc, -Y + rc, 270)):
        for k in range(4):
            a = math.radians(a0 + 90 * k / 3)
            pts.append(Vector((cx + rc * math.cos(a), cy + rc * math.sin(a), 0)))
    tube(bm, pts, .04, 6, closed=True)
    for k in range(13):
        x = -X + .12 + k * (2 * X - .24) / 12
        tube(bm, [Vector((x, -Y, 0)), Vector((x, -Y / 3, 0)), Vector((x, Y / 3, 0)), Vector((x, Y, 0))], .026, 5)
    sd = R.uniform(0, 99)
    for v in bm.verts:
        v.co.z -= .05 * (1 - (v.co.x / X) ** 2) * (1 - .5 * (v.co.y / Y) ** 2) - .008 * nz(v.co.x * 2, v.co.y * 2, sd)
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm
    paint(bm, bm.faces, "Steel", (.1, 0, 0, 1))
    return lib(bm, name, "Metal")


def can(name, R, kind):
    prof = [(0, 0), (.16, 0), (.175, .012), (.172, .03)]
    for z in (.06, .1, .14, .18, .22, .26, .3, .34, .38):
        prof.append((.175 if round(z * 50) % 2 else .169, z))
    prof += [(.175, .42), (.181, .436), (.176, .45)]
    if kind == "closed":
        prof += [(.16, .443), (.15, .432), (0, .432)]
    else:
        prof += [(.163, .443), (.163, .04), (.15, .03), (0, .03)]
    bm = lathe(prof, 16)
    body = list(bm.faces)
    sd = R.uniform(0, 99)
    if kind in ("open", "lying"):
        ld = lathe([(0, 0), (.155, 0), (.155, .008), (0, .008)], 16)
        for v in ld.verts:
            r = math.hypot(v.co.x, v.co.y)
            if r > .1:
                v.co.x *= 1 + .05 * nz(v.co.x * 30, v.co.y * 30, sd); v.co.y *= 1 + .05 * nz(v.co.x * 30, v.co.y * 30, sd)
        ang = math.radians(-105 if kind == "open" else -60)
        bmesh.ops.transform(ld, matrix=T(.155, 0, .446) @ Ry(ang) @ T(-.155, 0, 0), verts=ld.verts)
        absorb(bm, ld)
    if kind == "crushed":
        a0 = R.uniform(0, TAU)
        for v in bm.verts:
            v.co.z *= .5
            a = math.atan2(v.co.y, v.co.x)
            k = 1 + .22 * math.sin(2 * (a - a0)) * math.sin(math.pi * min(1, v.co.z / .225)) + .04 * nz(v.co.x * 9, v.co.y * 9, v.co.z * 9 + sd)
            v.co.x *= k; v.co.y *= k * .72
    bm.normal_update()
    lab = 1.0 if kind in ("open", "closed") else .5
    paintv(bm, bm.faces, "Steel", lambda p: (.6, lab * sm(.05, .07, p.z) * (1 - sm(.37, .39, p.z)) * sm(.165, .17, math.hypot(p.x, p.y)), 0, 1))
    return lib(bm, name, "Metal", recalc=False)


def spoon(name, R):
    bm = new_bm(); up = Vector((0, 0, 1))
    tube(bm, [Vector((-.3, 0, .012)), Vector((-.1, 0, .016)), Vector((.06, 0, .026))], .032, 6, flat=.3, up=up)
    b = ico(R, (.11, .075, .028), 2, .02)
    bmesh.ops.translate(b, vec=Vector((.15, 0, .03)), verts=b.verts); absorb(bm, b)
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm
    paint(bm, bm.faces, "Steel", (.9, 0, 0, 1))
    return lib(bm, name, "Metal")


def jerrycan(name, R):
    bm = seg_box((.29, .63, .8), (3, 6, 8), .07)
    bmesh.ops.translate(bm, vec=Vector((0, 0, .8)), verts=bm.verts)
    for v in bm.verts:
        if abs(v.co.x) > .26:
            d = min(abs(v.co.y / .63 - (v.co.z - .8) / .8), abs(v.co.y / .63 + (v.co.z - .8) / .8))
            v.co.x -= math.copysign(.02, v.co.x) * math.exp(-(d / .12) ** 2) * sm(.75, .55, abs(v.co.y / .63)) * sm(.75, .55, abs(v.co.z - .8) / .8)
    tube(bm, [Vector((0, -.42, 1.58)), Vector((0, -.38, 1.84)), Vector((0, -.1, 1.9)), Vector((0, .1, 1.84)), Vector((0, .14, 1.58))], .045, 6)
    sp = lathe([(0, 0), (.1, 0), (.1, .18), (.115, .18), (.115, .3), (0, .3)], 10)
    bmesh.ops.translate(sp, vec=Vector((0, .42, 1.53)), verts=sp.verts); absorb(bm, sp)
    paint(bm, bm.faces, "Plastic", (.85, 0, 0, 1))
    return lib(bm, name, "Metal")


def bottle(name, R):
    bm = lathe([(0, 0), (.12, 0), (.16, .04), (.165, .6), (.12, .75), (.06, .82), (.06, .88), (.07, .88), (.07, .95), (0, .95)], 14)
    sd = R.uniform(0, 99)
    for v in bm.verts:
        q = Vector((v.co.x, v.co.y, 0))
        if q.length > .1 and .05 < v.co.z < .7:
            v.co -= q.normalized() * .035 * max(0, nz(v.co.x * 6, v.co.y * 6, v.co.z * 4 + sd))
    paint(bm, bm.faces, "Plastic", (.6, 0, 0, 1))
    return lib(bm, name, "Metal")


def chair(name, R):
    bm = new_bm()
    seat = seg_box((.8, .76, .045), (8, 8, 1), .04)
    for v in seat.verts:
        v.co.z += 1.6 - .07 * (1 - (v.co.x / .8) ** 2) * (1 - ((v.co.y + .05) / .76) ** 2)
        if v.co.y < -.6:
            v.co.z -= (v.co.y + .6) ** 2 * 1.5
    absorb(bm, seat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = Vector((sx * .66, sy * .6, 1.58)); b = Vector((sx * .86, sy * .84, -.05))
            tube(bm, [a.lerp(b, t) for t in (0, .33, .66, 1)], lambda t: .085 - .02 * t, 8)
    P = []
    for i in range(15):
        u = -.78 + 1.56 * i / 14; row = []
        for j in range(11):
            w = j / 10
            row.append(Vector((u * (1 - .08 * w), .6 + .32 * w + .12 * (u / .78) ** 2, 1.58 + 1.32 * w)))
        P.append(row)
    gshell(bm, P, .06, Vector((0, -1, .2)))
    for sx in (-1, 1):
        tube(bm, [Vector((sx * .74, .78, 2.28)), Vector((sx * .84, .2, 2.2)), Vector((sx * .82, -.45, 1.98)), Vector((sx * .76, -.6, 1.62))], .055, 6, flat=.6, up=Vector((0, 0, 1)))
    for v in bm.verts:
        v.co.z = max(0.0, v.co.z)
    paint(bm, bm.faces, "Plastic", (.1, 0, 0, 1))
    return lib(bm, name, "Metal")


# ---------------------------------------------------------------- 쌓기
def tree_of(meshes):
    vs, ps = [], []
    for me in meshes:
        o = len(vs)
        vs += [v.co.copy() for v in me.vertices]
        ps += [[o + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs, ps) if ps else None


def surf(tree, x, y):
    if tree is None:
        return 0.0
    h = tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
    return max(0.0, h[0].z) if h[0] is not None else 0.0


def surf_max(tree, x, y, d):
    return max(surf(tree, x + a * d, y + b * d) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))


def drop_(me, under, axis=None, bmax=.35, ground=True, eps=.006):
    """조각을 아래로 내려 아래 조각·땅에 닿게. axis=(ax, ay) 면 그 방향으로 기울기 허용 (전단). 행렬을 돌려줌."""
    ut = tree_of(under) if under else None
    pt = tree_of([me])
    S_ = []
    for v in me.vertices:
        p = v.co
        lim = (p.z - eps) if ground else 1e9
        if ut:
            h = ut.ray_cast(p, Vector((0, 0, -1)))
            if h[0] is not None:
                lim = min(lim, p.z - h[0].z - eps)
        S_.append((p.copy(), lim))
    for um in under:
        for v in um.vertices:
            h = pt.ray_cast(v.co, Vector((0, 0, 1)))
            if h[0] is not None:
                S_.append((v.co.copy(), h[0].z - v.co.z - eps))
    ax = Vector((1, 0, 0)) if axis is None else Vector((axis[0], axis[1], 0)).normalized()
    ts = [(s[0].dot(ax), s[1]) for s in S_]
    if axis is None:
        a, b = min(l for _, l in ts), 0.0
    else:
        t0, t1 = min(t for t, _ in ts), max(t for t, _ in ts)
        if t1 - t0 < 1e-3:
            a, b = min(l for _, l in ts), 0.0
        else:
            cut = (t1 - t0) / 3
            aL = min(l for t, l in ts if t <= t0 + cut); aR = min(l for t, l in ts if t >= t1 - cut)
            b = max(-bmax, min(bmax, (aR - aL) / (t1 - t0 - cut)))
            a = min(l - b * t for t, l in ts)
    M = Matrix.Identity(4); M[2][0] = -b * ax.x; M[2][1] = -b * ax.y; M[2][3] = -a
    me.transform(M); me.update()
    return M


def clear_up(me, under, step=.01, it=60):
    """아직 겹치면 조금씩 들어 올림 (광선 사이로 파고든 곳)."""
    if not under:
        return Matrix()
    ut = tree_of(under); tot = 0.0
    for _ in range(it):
        if not tree_of([me]).overlap(ut):
            break
        me.transform(T(0, 0, step)); tot += step
    me.update()
    return T(0, 0, tot)


def resolve(obj, under, step=.012, rad=.2, it=40):
    """하나뿐인 천·박스: 아래와 겹친 면 둘레 점만 올림."""
    me = obj.data; ut = tree_of(under)
    for k in range(it):
        pairs = tree_of([me]).overlap(ut)
        if not pairs:
            return k
        cs = {(round(me.polygons[i].center.x, 2), round(me.polygons[i].center.y, 2)) for i, _ in pairs}
        for v in me.vertices:
            if any((v.co.x - c[0]) ** 2 + (v.co.y - c[1]) ** 2 < rad * rad for c in cs):
                v.co.z += step
        me.update()
    print("  resolve 못 풂", obj.name, flush=True)
    return it


def cull_bottom(obj, under, gap=.05):
    """땅·아래 조각에 붙은 밑면은 안 보이므로 지움 (텍스처 자리 아낌)."""
    me = obj.data; ut = tree_of(under) if under else None
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    dead = []
    for f in bm.faces:
        if f.normal.z < -.7:
            c = f.calc_center_median()
            if c.z - surf(ut, c.x, c.y) < gap:
                dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(me); bm.free(); me.update()
    print("CULL", obj.name, len(dead), flush=True)


class Mod:
    def __init__(s, name):
        s.name = name; s.items = []; s.tmp = []; s.refs = []; s.soot = None

    def under(s):
        return s.tmp + s.refs

    def put(s, part, M=None, drop=True, axis=None, bmax=.35, z0=8.0, ground=True):
        M = M or Matrix()
        src = bpy.data.objects[part]; me = src.data.copy()
        if drop:
            M = T(0, 0, z0) @ M
        me.transform(M)
        if drop:
            M = drop_(me, s.under(), axis, bmax, ground) @ M
            M = clear_up(me, s.under()) @ M
        s.items.append((part, M.copy())); s.tmp.append(me)
        return me

    def free(s):
        for me in s.tmp + s.refs:
            bpy.data.meshes.remove(me)
        s.tmp, s.refs = [], []


def place_ring(m, R, stones, n=9, rc=1.38):
    for k in range(n):
        th = TAU * k / n + R.uniform(-.03, .03)
        m.put(stones[k % len(stones)], T(rc * math.cos(th), rc * math.sin(th), 0) @ Rz(th - math.pi / 2 + R.uniform(-.15, .15)))


def place_logs(m, R, logs, cx=0.0, cy=0.0):
    """장작: (부품, 각도°, 끝 반경) — 탄 끝(+x)이 가운데로."""
    for part, phi, rt in logs:
        L = bpy.data.objects[part].dimensions.x
        f = math.radians(phi); rm = rt + L / 2
        m.put(part, T(cx + rm * math.cos(f), cy + rm * math.sin(f), 0) @ Rz(f + math.pi) @ Rx(R.uniform(0, TAU)), axis=(math.cos(f), math.sin(f)))


def coals(name, m, R, cx, cy, rad, k):
    ms = []
    for i in range(k):
        s = R.uniform(.07, .13)
        bm = ico(R, (s * R.uniform(1, 1.5), s * R.uniform(.9, 1.3), s * R.uniform(.6, .9)), 1, .25)
        paint(bm, bm.faces, "Char", (R.random(), 1, 0, 1))
        me = tmp_mesh(bm)
        a = R.uniform(0, TAU); r = rad * math.sqrt(R.random())
        me.transform(T(cx + r * math.cos(a), cy + r * math.sin(a), 8) @ Rz(R.uniform(0, TAU)) @ Rx(R.uniform(-.4, .4)))
        drop_(me, m.under() + ms, None); clear_up(me, m.under() + ms)
        ms.append(me)
    bm = new_bm()
    for me in ms:
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    return lib(bm, name, "Fire", recalc=False)


def blanket(name, m, R, cx, cy, ang, W, H, nx=28, ny=24, t=.05):
    tree = tree_of(m.under()); sd = R.uniform(0, 99); ca, sa = math.cos(ang), math.sin(ang)
    P = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            u = (-.5 + i / nx) * W; v = (-.5 + j / ny) * H
            if i in (0, nx) or j in (0, ny):
                u += .07 * nz(u, v, sd); v += .07 * nz(v, u, sd + 1)
            P[i, j] = (cx + u * ca - v * sa, cy + u * sa + v * ca)
    S_ = {k: surf_max(tree, *p, .6 * W / nx) for k, p in P.items()}
    Z = {k: S_[k] + .014 for k in P}
    cell = W / nx
    for _ in range(16):
        for i in range(nx + 1):
            for j in range(ny + 1):
                nb = max(Z.get((i + di, j + dj), -9) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                Z[i, j] = max(Z[i, j], nb - 1.5 * cell)
    fd = Vector((math.cos(ang + .9), math.sin(ang + .9)))

    def fold(i, j):
        x, y = P[i, j]; a = x * fd.x + y * fd.y; b = -x * fd.y + y * fd.x
        e = min(i, nx - i, j, ny - j) / 3
        return min(1, e) * (.1 * max(0, nz(a * 1.6, b * .35, sd + 2)) + .03 * nz(x * 3, y * 3, sd + 5))
    bm = new_bm()
    top, rest = hshell(bm, nx, ny, lambda i, j: P[i, j], lambda i, j: Z[i, j] + t + max(0, fold(i, j)), lambda i, j: Z[i, j])

    def stripe(p):
        u = abs((p.x - cx) * ca + (p.y - cy) * sa)
        return (.35, 0, 1.0 if .5 * W - .55 < u < .5 * W - .3 else 0.0, 1)
    paintv(bm, top + rest, "Fabric", stripe)
    return lib(bm, name, "Soft")


def card(name, m, R, cx, cy, ang, W, H, nx=10, ny=13, t=.045):
    tree = tree_of(m.under()); sd = R.uniform(0, 99); ca, sa = math.cos(ang), math.sin(ang)
    UV = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            u = (-.5 + i / nx) * W; v = (-.5 + j / ny) * H
            UV[i, j] = (u, v, (cx + u * ca - v * sa, cy + u * sa + v * ca))
    Zb = {}
    for k, (u, v, p) in UV.items():
        e = min(.5 * W - abs(u), .5 * H - abs(v))
        curl = .07 * (1 - sm(0, .45, e)) ** 2 * (1 + .6 * nz(u * 2, v * 2, sd))
        crease = .018 * math.exp(-(v / .12) ** 2)
        Zb[k] = surf_max(tree, *p, .6 * W / nx) + .012 + max(0, curl) + crease
    for _ in range(4):
        for k in Zb:
            i, j = k
            nb = max(Zb.get((i + di, j + dj), -9) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            Zb[k] = max(Zb[k], nb - .45 * W / nx)
    bm = new_bm()
    top, rest = hshell(bm, nx, ny, lambda i, j: UV[i, j][2], lambda i, j: Zb[i, j] + t, lambda i, j: Zb[i, j])
    paint(bm, top + rest, "Card", (R.random(), 0, 0, 1))
    return lib(bm, name, "Soft")


def sleeping_bag(m, R, cx, cy, ang, L=7.0):
    tree = tree_of(m.under()); sd = R.uniform(0, 99); ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = 12, 44
    wid = lambda v: 2.6 - .5 * (1 - v / L)
    to_w = lambda u, v: (cx + u * ca - (v - L / 2) * sa, cy + u * sa + (v - L / 2) * ca)

    def puff(uu, v):
        p = .2 * max(0.0, 1 - uu ** 4) ** .5
        return p * (1 - .22 * (.5 + .5 * math.cos(TAU * v / .95)) ** 6) + .012 * nz(uu * 3, v, sd)
    G = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            v = L * j / ny; uu = -1 + 2 * i / nx
            p = to_w(uu * wid(v) / 2, v)
            zb = surf_max(tree, *p, .12) + .014
            G[i, j] = (p, zb, zb + .08 + max(0, puff(uu, v)))
    bm = new_bm()
    top, rest = hshell(bm, nx, ny, lambda i, j: G[i, j][0], lambda i, j: G[i, j][2], lambda i, j: G[i, j][1])
    paint(bm, rest, "Fabric", (.6, 0, 0, 1)); paint(bm, top, "Fabric", (.6, 0, 1, 1))
    bot = lib(bm, "L_sbag", "Soft")
    # 덮개: 발쪽 반을 덮고, 대각선 접힌 곳에 말린 두께
    tr2 = tree_of(m.under() + [bot.data])
    vf = lambda uu: 3.4 + .9 * uu
    fx, fy = 10, 22; F = {}
    for i in range(fx + 1):
        for j in range(fy + 1):
            uu = (-1 + 2 * i / fx) * .985
            v = .03 + (vf(uu) - .03) * j / fy
            p = to_w(uu * wid(v) / 2, v)
            zb = surf_max(tr2, *p, .1) + .02
            roll = .15 * math.exp(-((vf(uu) - v) / .32) ** 2)
            F[i, j] = (p, zb, zb + .07 + roll + .5 * max(0, puff(uu, v)))
    bm = new_bm()
    top, rest = hshell(bm, fx, fy, lambda i, j: F[i, j][0], lambda i, j: F[i, j][2], lambda i, j: F[i, j][1])
    paint(bm, top + rest, "Fabric", (.6, 0, 0, 1))
    lib(bm, "L_sflap", "Soft")
    return "L_sbag", "L_sflap"


TARP_X, TARP_LA, TARP_LG, POLE_X = 3.8, 5.4, 2.2, 3.5


def ridge(x):
    return 3.95 - .16 * (1 - (min(abs(x), POLE_X) / POLE_X) ** 2) - .25 * sm(POLE_X, TARP_X, abs(x))


def tarp(name, R):
    nx, ns = 26, 30; sd = R.uniform(0, 99)
    h0 = 3.9; Yg = math.sqrt(TARP_LA ** 2 - h0 ** 2)
    P = []
    for i in range(nx + 1):
        x = -TARP_X + 2 * TARP_X * i / nx; row = []
        for j in range(ns + 1):
            s = (TARP_LA + TARP_LG) * j / ns
            if s <= TARP_LA:
                f = s / TARP_LA
                y = .2 + f * (Yg - .2)
                z = (ridge(x) - .05) * (1 - f) + .06 * f - .32 * math.sin(math.pi * f) * (1 - .4 * (abs(x) / TARP_X) ** 2)
            else:
                y = Yg + (s - TARP_LA); z = .06 + .1 * max(0, nz(x * .8, y * 1.2, sd))
            z += .035 * nz(x * 1.3, s * .9, sd + 5)
            row.append(Vector((x + .05 * nz(s, sd, 0) * (1 if i in (0, nx) else 0), y, max(z, .05))))
        P.append(row)
    bm = new_bm()
    fs = gshell(bm, P, .03, Vector((0, .55, .85)))
    hem = lambda p: (.3, 1.0 if (abs(p.x) > TARP_X - .16 or p.y < .36 or p.y > Yg + TARP_LG - .16) else 0.0, 0, 1)
    paintv(bm, fs, "Tarp", hem)
    return lib(bm, name, "Soft"), Yg


def rope(name, R):
    bm = new_bm(); rr = .035; fs = []
    for sx in (-1, 1):
        for zc in (3.905, 3.985):
            pts = [Vector((sx * POLE_X + .131 * math.cos(a), .131 * math.sin(a), zc + .008 * math.sin(a))) for a in [TAU * k / 12 for k in range(12)]]
            fs += tube(bm, pts, rr, 6, closed=True)
    xs = [-POLE_X + .131 + (2 * POLE_X - .262) * k / 15 for k in range(16)]
    fs += tube(bm, [Vector((x, 0, ridge(x) + .0)) for x in xs], rr, 6)
    for sx in (-1, 1):
        a = Vector((sx * (POLE_X + .131), 0, 3.95)); b = Vector((sx * 5.0, -.9, .32))
        b = b + (a - b).normalized() * .08
        fs += tube(bm, [a.lerp(b, t) + Vector((0, 0, -.1 * math.sin(math.pi * t))) for t in [k / 10 for k in range(11)]], rr, 6)
    paint(bm, fs, "Rope", (R.random(), 0, 0, 1))
    return lib(bm, name, "Soft")


# ---------------------------------------------------------------- 모듈
def build_modules(R):
    mods = []
    stones = [stone("L_st%d" % k, R, *s) for k, s in enumerate(STONES)]
    stones = [o.name for o in stones]
    for k, half, so in ((0, False, 1), (1, False, 1), (2, False, 0), (3, False, 0), (4, True, 1)):
        brick("L_bk%d" % k, R, half, so)
    for k, (L, r0) in enumerate(((2.3, .19), (1.9, .17), (1.6, .13), (1.1, .12))):
        charlog("L_ch%d" % k, R, L, r0)
    for k, (L, r0, kd) in enumerate(((2.2, .27, "half"), (2.0, .33, "quarter"), (2.3, .3, "third"), (1.9, .26, "half"))):
        firewood("L_fw%d" % k, R, L, r0, kd)
    logseat("L_log", R); crate("L_crate", R)
    pole("L_pole", R, 4.4, .1, .08); pole("L_stake", R, .75, .07, .05)
    mattress("L_mat", R); backpack("L_pack", R)
    pot("L_pot", R); grill("L_grill", R)
    can("L_can0", R, "open"); can("L_can1", R, "lying"); can("L_can2", R, "crushed"); can("L_can3", R, "closed")
    spoon("L_spoon", R); jerrycan("L_jerry", R); bottle("L_bottle", R); chair("L_chair", R)

    # 1. 돌 둘레 불자리
    m = Mod("CF_FireStone"); place_ring(m, R, stones)
    ash_pile("L_ashA", R, .92, .2); m.put("L_ashA", drop=False)
    place_logs(m, R, [("L_ch0", 20, .12), ("L_ch1", 105, .18), ("L_ch2", 200, .1), ("L_ch0", 280, .25), ("L_ch3", 160, .05)])
    coals("L_coalA", m, R, 0, 0, .6, 12); m.put("L_coalA", drop=False)
    m.soot = (0, 0, SOOT * .9); mods.append(m)

    # 2. 벽돌 화덕 (앞 −y 열림) + 석쇠 + 냄비
    m = Mod("CF_FireBrick")
    for c in range(3):
        y2 = (-.4, .4) if c != 1 else (0,)
        for sx in (-1, 1):
            for y in y2:
                m.put("L_bk%d" % R.choice((0, 1)), T(sx * 1.1, y + R.uniform(-.02, .02), 0) @ Rz(-sx * math.pi / 2 + R.uniform(-.04, .04)), axis=(0, 1), bmax=.08)
        for x in ((-.4, .4) if c != 1 else (0,)):
            m.put("L_bk%d" % R.choice((0, 1)), T(x + R.uniform(-.02, .02), .95, 0) @ Rz(R.uniform(-.04, .04)), axis=(1, 0), bmax=.08)
    m.put("L_bk4", T(-.6, -1.05, 0) @ Rz(.5))
    ash_pile("L_ashB", R, .72, .1, 0, .05); m.put("L_ashB", drop=False)
    place_logs(m, R, [("L_ch2", -70, .2), ("L_ch3", -112, .15), ("L_ch3", -88, .45)])
    coals("L_coalB", m, R, 0, .1, .45, 7); m.put("L_coalB", drop=False)
    m.put("L_grill", T(0, .1, 0) @ Rz(R.uniform(-.05, .05)), axis=(1, 0), bmax=.1)
    m.put("L_pot", T(.32, .12, 0) @ Rz(R.uniform(0, TAU)), axis=(1, 0), bmax=.08)
    m.soot = (0, -.1, SOOT * .65); mods.append(m)

    # 3. 드럼통 난로 위 (Kit13 DR_Burnt 재사용 — 피벗 같음)
    m = Mod("CK_StoveTop")
    with bpy.data.libraries.load(K13, link=False) as (src, dst):
        dst.objects = ["DR_Burnt"]
    ref = dst.objects[0]; bpy.context.scene.collection.objects.link(ref); ref.name = "REF_DR_Burnt"
    ref.data.materials.clear(); ref.data.materials.append(mat("RefDrum"))
    for p in ref.data.polygons:
        p.material_index = 0
    m.refs.append(ref.data.copy())
    gm = m.put("L_grill", Rz(.35), axis=(1, 0), bmax=.1)
    print("STOVE 석쇠 바닥 z", round(min(v.co.z for v in gm.vertices), 4), "드럼 테 꼭대기", round(max(v.co.z for v in ref.data.vertices), 4), flush=True)
    m.put("L_pot", T(.28, -.12, 0), axis=(1, 0), bmax=.08)
    mods.append(m)

    # 4. 깡통·숟가락
    m = Mod("CK_Cans")
    for part, x, y, M in (("L_can0", -.6, .35, Rz(.4)), ("L_can3", -.95, -.35, Rz(1.1)), ("L_can2", .1, -.5, Rz(R.uniform(0, TAU)) @ Rx(.2)),
                          ("L_can1", .55, .45, Rz(.9) @ Rx(math.pi / 2)), ("L_can0", .95, -.25, Rz(2.2) @ Rx(math.pi / 2)), ("L_spoon", -.15, .05, Rz(-.7))):
        m.put(part, T(x, y, 0) @ M, axis=(1, 0) if part in ("L_can1",) else None)
    mods.append(m)

    # 5. 매트리스 + 던져 놓은 담요
    m = Mod("SL_Mattress"); m.put("L_mat", Rz(.06))
    o = blanket("L_blanket", m, R, .55, .5, .35, 4.0, 3.4); resolve(o, m.under()); cull_bottom(o, m.under())
    cull_bottom(bpy.data.objects["L_mat"], [])
    m.put("L_blanket", drop=False)
    mods.append(m)

    # 6. 박스 깔개 + 반쯤 열린 침낭
    m = Mod("SL_Bedroll")
    o = card("L_card0", m, R, 0, .2, .05, 3.0, 4.2); m.put("L_card0", drop=False)
    o1 = card("L_card1", m, R, .1, -2.9, -.12, 2.8, 3.0); resolve(o1, m.under()); m.put("L_card1", drop=False)
    a, b = sleeping_bag(m, R, 0, -.9, .04)
    resolve(bpy.data.objects[a], m.under()); m.put(a, drop=False)
    resolve(bpy.data.objects[b], m.under()); m.put(b, drop=False)
    for k, nm in enumerate(("L_card0", "L_card1", a, b)):
        cull_bottom(bpy.data.objects[nm], [x for x in m.tmp[:k]])
    mods.append(m)

    # 7. 방수포 지붕 (능선 y 0, 열린 쪽 = −y, 땅까지 내려온 끝을 벽돌로 누름)
    m = Mod("SL_Tarp")
    for sx in (-1, 1):
        m.put("L_pole", T(sx * POLE_X, 0, 1.95) @ Ry(-math.pi / 2), drop=False)
        m.put("L_stake", T(sx * 5.0, -.9, -.02) @ Rx(.12) @ Ry(-math.pi / 2), drop=False)
    _, Yg = tarp("L_tarp", R); m.put("L_tarp", drop=False)
    rope("L_rope", R); m.put("L_rope", drop=False)
    for x, dy, yaw in ((-2.1, 1.2, .3), (.5, 1.6, -.2), (2.6, .9, 1.3)):
        m.put("L_bk%d" % R.choice((2, 3)), T(x, Yg + dy, 0) @ Rz(yaw), axis=(math.cos(yaw), math.sin(yaw)), bmax=.25)
    mods.append(m)

    # 8~12. 앉을 것·짐
    m = Mod("ST_Log"); m.put("L_log", Rz(.04)); mods.append(m)
    m = Mod("ST_Crate"); m.put("L_crate", Rz(.0)); mods.append(m)
    m = Mod("ST_Chair"); m.put("L_chair"); mods.append(m)
    m = Mod("ST_ChairFallen"); m.put("L_chair", Rz(.5) @ Rx(-math.radians(95)), axis=(-math.sin(.5), math.cos(.5)), bmax=.4); mods.append(m)
    m = Mod("ST_Pack")
    cull_bottom(bpy.data.objects["L_pack"], [])
    m.put("L_pack", Rz(.3)); m.put("L_jerry", T(1.6, .5, 0) @ Rz(-.4) @ Ry(math.pi / 2)); m.put("L_bottle", T(-1.1, -1.4, 0) @ Rz(2.0) @ Ry(math.pi / 2), axis=(math.cos(2.0), math.sin(2.0)))
    mods.append(m)
    m = Mod("ST_Wood")
    fw = ["L_fw0", "L_fw1", "L_fw2", "L_fw3"]
    for k, x in enumerate((-.87, -.29, .29, .87)):
        m.put(fw[k], T(x, R.uniform(-.1, .1), 0) @ Rz(math.pi / 2 + R.uniform(-.05, .05)))
    for k, x in enumerate((-.58, 0, .58)):
        m.put(fw[(k + 1) % 4], T(x, R.uniform(-.1, .1), 0) @ Rz(math.pi / 2 + R.uniform(-.06, .06)) @ Rx(R.choice((0, math.pi))), axis=(1, 0), bmax=.3)
    m.put("L_fw2", T(.05, .1, 0) @ Rz(.15), axis=(0, 1), bmax=.3)
    mods.append(m)
    return mods


def unwrap(obs, tag):
    for i, o in enumerate(obs):
        o.location = ((i % 6) * 14, (i // 6) * 14, 0)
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


def output(m):
    pieces = []
    for part, M in m.items:
        src = bpy.data.objects[part]; me = src.data.copy(); me.transform(M); me.update()
        pieces.append((me, src["atlas"], part))
    refs = [r for r in m.refs]
    bad = 0
    trees = [(tree_of([p[0]]), p[2]) for p in pieces] + [(tree_of([r]), "REF") for r in refs]
    for i in range(len(trees)):
        for j in range(i + 1, len(trees)):
            if trees[i][1] == "REF" and trees[j][1] == "REF":
                continue
            k = len(trees[i][0].overlap(trees[j][0]))
            if k:
                bad += k; print("  겹침", m.name, trees[i][1], trees[j][1], k, flush=True)
    zs = [v.co.z for p in pieces for v in p[0].vertices if p[2] not in ("L_pole", "L_stake")]
    tri = sum(len(pp.vertices) - 2 for q in pieces for pp in q[0].polygons)
    print("CHK", m.name, "조각", len(pieces), "겹침", bad, "z최소", round(min(zs), 3), "삼각형", tri,
          "PASS" if bad == 0 and min(zs) >= -.08 else "FAIL", flush=True)
    for atlas in ATLASES:
        ms = [p[0] for p in pieces if p[1] == atlas]
        if not ms:
            continue
        bm = new_bm()
        for me in ms:
            bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        me = bpy.data.meshes.new(m.name + "_" + atlas); bm.to_mesh(me); bm.free()
        for mm in MATS:
            me.materials.append(mat(mm))
        o = link(m.name + "_" + atlas, me); o["mod"] = m.name; o["atlas"] = atlas
    for p in pieces:
        bpy.data.meshes.remove(p[0])
    if m.soot:
        cx, cy, s = m.soot
        bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap")
        f = bm.faces.new([bm.verts.new((cx + x * s / 2, cy + y * s / 2, .012)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[ul].uv = q
        dm = bpy.data.meshes.new(m.name + "_Soot"); bm.to_mesh(dm); bm.free(); dm.materials.append(mat("Soot"))
        o = link(m.name + "_Soot", dm); o["mod"] = m.name; o["atlas"] = "Soot"


def do_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R = random.Random(15015)
    mods = build_modules(R)
    for m in mods:
        m.free()
    libs = [o for o in bpy.data.objects if o.name.startswith("L_")]
    for o in libs:
        for p in o.data.polygons:
            p.use_smooth = True
    for tag in ATLASES:
        unwrap([o for o in libs if o["atlas"] == tag], tag)
    for m in mods:
        if m.name == "CK_StoveTop":
            m.refs = [bpy.data.objects["REF_DR_Burnt"].data.copy()]
        output(m)
        for r in m.refs:
            bpy.data.meshes.remove(r)
        m.refs = []
    for o in bpy.data.objects:
        if not o.name.startswith(("L_", "REF_")):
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

    def stretch(s, sx, sy, sz, vec=None):
        k = s.n("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; s.l(vec or s.p, k.inputs[0]); k.inputs[1].default_value = (sx, sy, sz); return k.outputs[0]

    def ss(s, x, a, b):
        k = s.n("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"; s.put(x, k.inputs[0]); k.inputs[1].default_value = a; k.inputs[2].default_value = b
        return k.outputs[0]

    def m(s, op, a, b=0.0):
        k = s.n("ShaderNodeMath"); k.operation = op; s.put(a, k.inputs[0]); s.put(b, k.inputs[1]); return k.outputs[0]

    def mix(s, f, a, b, mode="MIX"):
        k = s.n("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = mode
        s.put(f, k.inputs[0]); s.put(a, k.inputs[6]); s.put(b, k.inputs[7]); return k.outputs[2]

    def vor(s, sc, feat="F1", vec=None):
        k = s.n("ShaderNodeTexVoronoi"); k.feature = feat; s.l(vec or s.p, k.inputs["Vector"]); k.inputs["Scale"].default_value = sc
        return k.outputs["Distance"]

    def wave(s, sc, d="X", kind="BANDS", dist=0.0, vec=None):
        k = s.n("ShaderNodeTexWave"); k.wave_type = kind
        if kind == "BANDS":
            k.bands_direction = d
        else:
            k.rings_direction = d
        s.l(vec or s.geo, k.inputs["Vector"]); k.inputs["Scale"].default_value = sc; k.inputs["Distortion"].default_value = dist
        return k.outputs[1]

    def edge(s, rad=.03):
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


def G(v):
    return (v, v, v)


def soot_on(n, c):
    """g = 그을음 양 (불 쪽 면)."""
    so = n.m("MULTIPLY", n.g, n.ss(n.m("ADD", n.noi(2, 5, .6), n.m("MULTIPLY", n.g, .45)), .42, .66))
    return n.mix(n.m("MINIMUM", n.m("MULTIPLY", so, 1.4), .95), c, S(24, 22, 21)), so


def mats():
    # 돌: r 종류, g 그을음
    n = N(mat("Stone")); e, bn = n.edge(.04)
    c = pick4(n, n.r, (S(128, 124, 116), S(150, 136, 112), S(96, 94, 92), S(168, 162, 148)))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2.2, 6, .6), .35, .7), .6), c, n.mix(1, c, (.76, .74, .7), "MULTIPLY"))
    gr = n.vor(28); c = n.mix(n.m("MULTIPLY", n.ss(gr, .25, .05), .45), c, S(62, 60, 58))
    c = n.mix(n.m("MULTIPLY", e, .5), c, n.mix(1, c, (1.2, 1.18, 1.14), "MULTIPLY"))
    li = n.m("MULTIPLY", n.m("MULTIPLY", n.ss(n.noi(3.5, 5, .65), .63, .69), n.ss(n.nz, .3, .8)), n.m("SUBTRACT", 1, n.g))
    c = n.mix(n.m("MULTIPLY", li, .75), c, S(138, 136, 100))
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .14, 0), .7), c, S(88, 74, 58))
    c, so = soot_on(n, c)
    h = n.m("ADD", n.m("MULTIPLY", n.noi(9, 6, .7), .5), n.m("MULTIPLY", gr, .25))
    n.finish(c, .84, h, .03, bn)
    # 벽돌
    n = N(mat("Brick")); e, bn = n.edge(.03)
    c = pick4(n, n.r, (S(122, 66, 52), S(104, 56, 46), S(134, 82, 64), S(92, 58, 50)))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(3, 6, .6), .3, .7), .5), c, n.mix(1, c, (.8, .76, .74), "MULTIPLY"))
    pit = n.ss(n.vor(40), .18, .04); c = n.mix(n.m("MULTIPLY", pit, .6), c, S(70, 40, 32))
    mort = n.m("MULTIPLY", n.ss(n.noi(2.5, 6, .7), .6, .66), n.m("SUBTRACT", 1, n.g))
    c = n.mix(mort, c, S(174, 168, 154))
    c = n.mix(n.m("MULTIPLY", e, .5), c, S(144, 98, 80))
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .1, 0), .6), c, S(88, 74, 58))
    c, so = soot_on(n, c)
    h = n.m("SUBTRACT", n.m("ADD", n.m("MULTIPLY", n.noi(14, 5, .7), .4), n.m("MULTIPLY", mort, .3)), n.m("MULTIPLY", pit, .3))
    n.finish(c, .88, h, .02, bn)
    # 숯 장작: g 탄 정도, b 자른 면
    n = N(mat("Char")); e, bn = n.edge(.03)
    bark = n.mix(n.ss(n.noi(1, 5, .6, 0, n.stretch(1, 7, 7)), .3, .7), S(78, 64, 50), S(110, 94, 76))
    endw = n.mix(n.ss(n.noi(6, 4), .3, .7), S(128, 102, 74), S(96, 76, 54))
    base = n.mix(n.ss(n.bb, .4, .6), bark, endw)
    crack = n.ss(n.vor(3.2, "DISTANCE_TO_EDGE", n.stretch(1.8, 4, 4)), .07, 0)
    blk = n.mix(n.ss(n.noi(8, 4, .6), .3, .7), S(22, 21, 20), S(46, 44, 42))
    blk = n.mix(n.m("MULTIPLY", n.ss(n.noi(5, 6, .7), .55, .7), .8), blk, S(120, 118, 114))
    blk = n.mix(crack, blk, S(9, 9, 9))
    burn = n.ss(n.m("ADD", n.g, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(2.5, 5), .5), .5)), .35, .55)
    c = n.mix(burn, base, blk)
    h = n.m("ADD", n.m("MULTIPLY", n.m("SUBTRACT", 1, crack), burn), n.m("MULTIPLY", n.noi(12, 4), .2))
    n.finish(c, n.mix(burn, G(.8), G(.95)), h, .03, bn)
    # 나무: r <.3 통나무 껍질, .3~.6 상자 판, >.6 쪼갠 장작 / b 껍질, g 끝 나이테
    n = N(mat("Wood")); e, bn = n.edge(.03)
    grain = n.noi(1, 6, .6, 0, n.stretch(.6, 9, 9))
    plank = n.mix(n.ss(grain, .35, .7), S(128, 118, 100), S(164, 150, 126))
    plank = n.mix(n.m("MULTIPLY", n.ss(n.noi(2, 6, .6), .5, .7), .6), plank, S(100, 92, 80))
    plank = n.mix(n.m("MULTIPLY", e, .5), plank, S(176, 166, 146))
    split = n.mix(n.ss(grain, .3, .7), S(172, 136, 92), S(200, 166, 120))
    split = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.5, 5, .6), .55, .7), .6), split, S(132, 112, 86))
    wood = n.mix(n.ss(n.r, .58, .62), plank, split)
    fis = n.ss(n.noi(1.3, 6, .62, .5, n.stretch(.3, 4.5, 4.5)), .52, .36)      # 결 따라 길게 파인 골 (거북등 금 무늬는 AI 티)
    barkc = n.mix(n.ss(n.noi(3, 6, .6), .3, .7), S(70, 60, 50), S(102, 90, 76)); barkc = n.mix(fis, barkc, S(34, 28, 24))
    barkc = n.mix(n.m("MULTIPLY", n.ss(n.noi(4, 5, .7), .6, .7), .7), barkc, S(106, 108, 82))
    c = n.mix(n.ss(n.bb, .4, .6), wood, barkc)
    rg = n.wave(6, "X", "RINGS", 3)
    endc = n.mix(n.ss(rg, .3, .7), S(146, 114, 78), S(184, 148, 102))
    endc = n.mix(n.m("MULTIPLY", n.ss(n.noi(3, 4), .55, .7), .5), endc, S(90, 72, 52))
    c = n.mix(n.ss(n.g, .4, .6), c, endc)
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .25, 0), .5), c, S(82, 70, 56))
    h = n.mix(n.ss(n.bb, .4, .6), n.m("MULTIPLY", grain, .4), n.m("MULTIPLY", n.m("SUBTRACT", 1, fis), .9))
    n.finish(c, .9, h, .025, bn)
    # 재
    n = N(mat("Ash"))
    c = n.mix(n.ss(n.noi(3, 6, .65), .3, .7), S(44, 42, 40), S(96, 93, 89))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.2, 5, .6), .42, .6), .8), c, S(34, 32, 31))
    bits = n.ss(n.vor(18), .16, .05); c = n.mix(bits, c, S(18, 17, 16))
    c = n.mix(n.m("MULTIPLY", n.ss(n.vor(55), .12, .03), .5), c, S(150, 146, 140))
    h = n.m("ADD", n.m("MULTIPLY", n.noi(25, 4, .7), .3), n.m("MULTIPLY", bits, .5))
    n.finish(c, .97, h, .015)
    # 천: r .1 매트리스(g 찢어진 속 스펀지) / .35 담요(b 줄) / .6 침낭(b 안감) / .85 배낭(b 끈)
    n = N(mat("Fabric")); e, bn = n.edge(.03)
    stripe = n.ss(n.wave(7, "X"), .9, .97)
    tick = n.mix(stripe, S(202, 194, 174), S(88, 102, 122))
    st = n.noi(1.0, 6, .62)
    tick = n.mix(n.m("MULTIPLY", n.ss(st, .55, .65), .7), tick, n.mix(1, tick, (.86, .78, .6), "MULTIPLY"))
    tick = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(st, .6, .62), n.ss(st, .66, .63)), .8), tick, S(118, 94, 62))
    foam = n.mix(n.ss(n.vor(30), .25, .05), S(204, 168, 90), S(146, 112, 56))
    torn = n.ss(n.m("ADD", n.g, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(6, 4), .5), .6)), .45, .55)
    tick = n.mix(torn, tick, foam)
    wool = n.mix(n.ss(n.noi(4, 6, .7), .3, .7), S(82, 82, 68), S(102, 100, 82)); wool = n.mix(n.ss(n.bb, .4, .6), wool, S(58, 40, 34))
    plaid = n.m("MAXIMUM", n.ss(n.wave(4, "X"), .5, .56), n.ss(n.wave(4, "Y"), .5, .56))
    nylon = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(46, 60, 92), S(70, 84, 112))
    nylon = n.mix(n.m("MULTIPLY", n.ss(n.nz, .3, .9), .45), nylon, S(104, 112, 126))
    bag = n.mix(n.ss(n.bb, .4, .6), nylon, n.mix(plaid, S(150, 40, 36), S(40, 22, 20)))
    pack = n.mix(n.ss(n.noi(3, 6, .6), .3, .7), S(72, 74, 50), S(92, 94, 66)); pack = n.mix(n.ss(n.bb, .4, .6), pack, S(30, 30, 28))
    c = pick4(n, n.r, (tick, wool, bag, pack))
    dirt = n.m("MULTIPLY", n.ss(n.z, .3, 0), n.ss(n.noi(3, 6, .65), .4, .6)); c = n.mix(n.m("MULTIPLY", dirt, .8), c, S(84, 72, 58))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.6, 6, .7), .58, .7), .5), c, n.mix(1, c, (.7, .68, .64), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(n.noi(2.4, 6, .7), .56, .72), .6), n.ss(n.nz, .4, .9)), c, S(78, 68, 54))
    weave = n.m("MULTIPLY", n.m("ADD", n.wave(90, "X"), n.wave(90, "Y")), .5)
    h = n.m("ADD", n.m("ADD", n.m("MULTIPLY", weave, .1), n.m("MULTIPLY", n.noi(3, 5, .6), .4)), n.m("MULTIPLY", torn, -.3))
    n.finish(c, pick4(n, n.r, (G(.9), G(.95), G(.6), G(.85))), h, .02, bn)
    # 방수포: g 테두리
    n = N(mat("Tarp")); e, bn = n.edge(.02)
    c = n.mix(n.ss(n.noi(1.5, 6, .6), .3, .7), S(36, 82, 138), S(58, 102, 150))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(n.nz, .2, .9), n.ss(n.noi(.8, 5, .6), .3, .65)), .6), c, S(128, 148, 164))
    grid = n.m("MULTIPLY", n.m("ADD", n.wave(30, "X"), n.wave(30, "Y")), .5)
    c = n.mix(n.m("MULTIPLY", grid, .15), c, S(20, 50, 90))
    c = n.mix(n.ss(n.g, .5, .7), c, S(30, 66, 112))
    mud = n.m("MULTIPLY", n.ss(n.z, .6, .05), n.ss(n.noi(2.5, 6, .65), .35, .6)); c = n.mix(n.m("MULTIPLY", mud, .9), c, S(92, 78, 60))
    mil = n.m("MULTIPLY", n.ss(n.vor(12), .12, .02), n.ss(n.noi(1.5, 4), .5, .65)); c = n.mix(n.m("MULTIPLY", mil, .7), c, S(40, 44, 36))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(3, 6, .7), .6, .7), .4), c, S(150, 140, 124))
    h = n.m("ADD", n.m("MULTIPLY", grid, .15), n.m("MULTIPLY", n.noi(6, 4), .3))
    n.finish(c, .7, h, .015, bn)
    # 박스 종이
    n = N(mat("Card")); e, bn = n.edge(.02)
    c = n.mix(n.ss(n.noi(2, 6, .6), .3, .7), S(148, 114, 76), S(174, 138, 96))
    wet = n.noi(1.1, 6, .62)
    c = n.mix(n.m("MULTIPLY", n.ss(wet, .55, .65), .8), c, n.mix(1, c, (.62, .55, .48), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(wet, .6, .62), n.ss(wet, .67, .64)), .7), c, S(90, 66, 42))
    mark = n.m("MULTIPLY", n.ss(n.noi(.6, 2, .4, 0, n.stretch(1, 3, 1)), .62, .63), n.ss(n.noi(9, 2), .3, .5))
    c = n.mix(n.m("MULTIPLY", mark, .6), c, S(40, 36, 32))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(3, 6, .65), .58, .7), .6), c, S(96, 84, 66))
    flute = n.wave(40, "Y")
    h = n.m("ADD", n.m("MULTIPLY", flute, .05), n.m("MULTIPLY", n.noi(5, 5, .6), .3))
    n.finish(c, .92, h, .02, bn)
    # 밧줄
    n = N(mat("Rope"))
    c = n.mix(n.ss(n.noi(8, 5, .6), .3, .7), S(148, 138, 108), S(176, 166, 136))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2, 5, .6), .55, .7), .6), c, S(98, 88, 70))
    tw = n.wave(60, "X", "BANDS", 4)
    n.finish(c, .85, n.m("MULTIPLY", tw, .5), .01)
    # 쇠: r .1 석쇠 / .33 냄비(g 그을음, b 안 눌어붙음) / .6 깡통(g 종이 라벨) / .9 숟가락
    n = N(mat("Steel")); e, bn = n.edge(.02)
    gr = n.mix(n.ss(n.noi(6, 5, .6), .3, .7), S(30, 28, 27), S(56, 50, 46))
    rs1 = n.ss(n.noi(4, 6, .7), .5, .65); gr = n.mix(n.m("MULTIPLY", rs1, .9), gr, S(118, 60, 32))
    al = n.mix(n.ss(n.noi(3, 5, .6), .3, .7), S(148, 148, 144), S(176, 174, 168))
    al = n.mix(n.m("MULTIPLY", n.ss(n.noi(10, 4), .5, .7), .4), al, S(108, 106, 102))
    sootp = n.m("MINIMUM", n.m("MULTIPLY", n.g, n.ss(n.noi(2, 5, .6), .2, .55)), 1)
    al = n.mix(sootp, al, S(20, 19, 18))
    crust = n.mix(n.ss(n.noi(8, 5, .7), .4, .7), S(40, 26, 16), S(88, 58, 30)); al = n.mix(n.ss(n.bb, .4, .6), al, crust)
    tin = n.mix(n.ss(n.noi(5, 5, .6), .3, .7), S(158, 158, 154), S(188, 186, 180))
    rs2 = n.ss(n.noi(7, 6, .7), .56, .68); tin = n.mix(rs2, tin, S(128, 64, 30))
    labm = n.m("MULTIPLY", n.g, n.ss(n.noi(4, 5, .7), .35, .5))
    tin = n.mix(labm, tin, n.mix(n.ss(n.noi(3, 4, .6), .4, .6), S(168, 58, 46), S(198, 188, 168)))
    sp = n.mix(n.ss(n.noi(9, 4), .5, .7), S(150, 150, 148), S(110, 108, 104))
    c = pick4(n, n.r, (gr, al, tin, sp))
    mt_g = n.mix(rs1, G(.55), G(0))
    mt_a = n.mix(n.m("MAXIMUM", sootp, n.ss(n.bb, .4, .6)), G(.9), G(0))
    mt_t = n.mix(n.m("MAXIMUM", labm, rs2), G(1), G(0))
    metal = pick4(n, n.r, (mt_g, mt_a, mt_t, G(.9)))
    rough = pick4(n, n.r, (G(.75), n.mix(sootp, G(.45), G(.85)), n.mix(n.m("MAXIMUM", labm, rs2), G(.35), G(.85)), G(.4)))
    h = n.m("ADD", n.m("MULTIPLY", n.noi(20, 5, .7), .3), n.m("MULTIPLY", rs2, .2))
    n.finish(c, rough, h, .01, bn, metal)
    # 플라스틱: r .1 흰 의자 / .6 물병 / .85 물통
    n = N(mat("Plastic")); e, bn = n.edge(.02)
    wh = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(194, 190, 178), S(212, 208, 196))
    wh = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.2, 5, .6), .55, .7), .6), wh, S(176, 164, 126))
    wh = n.mix(n.m("MULTIPLY", n.ss(n.z, .9, 0), n.ss(n.noi(3, 6, .6), .3, .6)), wh, S(118, 106, 88))
    wh = n.mix(n.m("MULTIPLY", n.ss(n.noi(9, 4, .7), .62, .72), .6), wh, S(100, 96, 88))
    bt = n.mix(n.ss(n.noi(3, 4), .3, .7), S(150, 178, 196), S(172, 196, 210))
    jr = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(34, 74, 138), S(52, 94, 156))
    jr = n.mix(n.m("MULTIPLY", n.ss(n.nz, .3, .9), .4), jr, S(110, 136, 166))
    c = pick4(n, n.r, (wh, wh, bt, jr))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2.4, 6, .7), .6, .7), .5), c, S(136, 126, 108))
    scr = n.ss(n.noi(1, 3, .5, 0, n.stretch(30, 2, 2)), .62, .66)
    h = n.m("ADD", n.m("MULTIPLY", n.noi(30, 3), .1), n.m("MULTIPLY", scr, -.2))
    n.finish(c, pick4(n, n.r, (G(.6), G(.6), G(.3), G(.5))), h, .01, bn, 0.0)
    # 그을음 판
    n = N(mat("Soot"))
    c = n.mix(n.ss(n.noi(3, 6, .65), .3, .7), S(20, 19, 18), S(52, 50, 47))
    c = n.mix(n.m("MULTIPLY", n.ss(n.vor(26), .14, .04), .8), c, S(150, 146, 140))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.4, 5, .6), .55, .7), .6), c, S(74, 64, 52))
    n.finish(c, .97, n.noi(20, 4), .01)


def soot_alpha(n):
    uv = n.n("ShaderNodeTexCoord").outputs["UV"]; sx = n.n("ShaderNodeSeparateXYZ"); n.l(uv, sx.inputs[0])
    u = n.m("MULTIPLY", n.m("SUBTRACT", sx.outputs[0], .5), 2); v = n.m("MULTIPLY", n.m("SUBTRACT", sx.outputs[1], .5), 2)
    r = n.m("SQRT", n.m("ADD", n.m("MULTIPLY", u, u), n.m("MULTIPLY", v, v)))
    q = n.m("ADD", r, n.m("MULTIPLY", n.m("SUBTRACT", n.noi(.8, 6, .62, .5), .5), .8))
    film = n.m("MULTIPLY", n.ss(q, .95, .25), .94)
    specks = n.m("MULTIPLY", n.ss(n.vor(34), .2, .07), n.ss(q, 1.2, .75))
    return n.m("MULTIPLY", n.m("MAXIMUM", film, specks), n.ss(r, .98, .86))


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
            o.location = ((i % 8) * 16, (i // 8) * 16, 0)       # 겹쳐 있으면 AO 가 서로 가림 (재질은 Object 좌표라 영향 없음)
    only = os.environ.get("K15_ONLY", "")          # 일부 아틀라스만 다시: K15_ONLY=Fire,Soft (그을음 판은 건너뜀)
    for tag in (only.split(",") if only else ATLASES):
        MODE[0] = "pbr"; mats()
        obs = [o for o in bpy.data.objects if o.name.startswith("L_") and o["atlas"] == tag]
        ao = bake_to(obs, "ao" + tag, TEX, "AO", 12)[..., :1]
        save(bake_to(obs, "n" + tag, TEX, "NORMAL", 4), OUT + "K15_%s_Normal.png" % tag)
        save(bake_to(obs, "r" + tag, TEX, "ROUGHNESS", 1), OUT + "K15_%s_Roughness.png" % tag)
        c = bake_to(obs, "c" + tag, TEX, "DIFFUSE", 3); c[..., :3] *= .55 + .45 * ao; c[..., 3] = 1
        save(c, OUT + "K15_%s_Color.png" % tag)
        if tag == "Metal":
            MODE[0] = "metal"; mats()
            mt = bake_to(obs, "m" + tag, TEX, "EMIT", 1); mt[..., 3] = 1
            save(mt, OUT + "K15_Metal_Metalness.png"); print("금속 평균", float(mt[..., 0].mean()), flush=True)
        for o in obs:
            o.hide_render = True
    if only:
        return
    MODE[0] = "pbr"; mats()
    me = bpy.data.meshes.new("dq"); me.from_pydata([(0, 0, 0), (SOOT, 0, 0), (SOOT, SOOT, 0), (0, SOOT, 0)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        ul.data[i].uv = q
    me.color_attributes.new("R", "FLOAT_COLOR", "CORNER"); me.materials.append(mat("Soot"))
    dq = link("dq", me)
    c = bake_to([dq], "scol", STEX, "DIFFUSE", 3)
    save(bake_to([dq], "snrm", STEX, "NORMAL", 4), OUT + "K15_Soot_Normal.png")
    n = N(mat("Soot")); al = soot_alpha(n)
    em = n.n("ShaderNodeEmission"); n.l(al, em.inputs[0]); n.l(em.outputs[0], n.out.inputs[0])
    a = bake_to([dq], "salp", STEX, "EMIT", 3)
    c[..., 3] = np.clip(a[..., 0], 0, 1); save(c, OUT + "K15_Soot_Color.png", True)
    print("SOOT 알파 평균", float(c[..., 3].mean()), flush=True)


def tex_mat(name, tag, alpha=False, folder=OUT, pre="K15_"):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")

    def img(f, col=True):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(folder + f)
        if not col:
            i.image.colorspace_settings.name = "Non-Color"
        return i
    i = img("%s%s_Color.png" % (pre, tag)); t.links.new(i.outputs[0], b.inputs["Base Color"])
    if alpha:
        i.image.alpha_mode = "CHANNEL_PACKED"; t.links.new(i.outputs[1], b.inputs["Alpha"])
    k = t.nodes.new("ShaderNodeNormalMap"); t.links.new(img("%s%s_Normal.png" % (pre, tag), False).outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
    if os.path.exists(folder + "%s%s_Roughness.png" % (pre, tag)):
        t.links.new(img("%s%s_Roughness.png" % (pre, tag), False).outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = .95
    if os.path.exists(folder + "%s%s_Metalness.png" % (pre, tag)):
        t.links.new(img("%s%s_Metalness.png" % (pre, tag), False).outputs[0], b.inputs["Metallic"])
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


LINEUP = {"CF_FireStone": (0, 0, 0), "CF_FireBrick": (7, 0, 0), "CK_StoveTop": (12, 0, 0), "CK_Cans": (16, 0, 0),
          "SL_Mattress": (0, 14, 0), "SL_Bedroll": (7, 14, 0), "SL_Tarp": (18, 12, 0),
          "ST_Log": (0, -9, 0), "ST_Crate": (5, -9, 0), "ST_Chair": (9, -9, 0), "ST_ChairFallen": (13, -9, 0), "ST_Pack": (18, -9, 0), "ST_Wood": (23, -9, 0)}
OX = 60
CAMP = {"CF_FireStone": (OX, 0, 0), "ST_Log": (OX + .3, -4.0, .1), "ST_Crate": (OX + 3.8, -2.6, .5), "ST_Chair": (OX - 3.6, -2.2, 2.11),
        "ST_ChairFallen": (OX + 4.6, 2.4, -.6), "SL_Tarp": (OX - 1, 8.0, 0), "SL_Bedroll": (OX - .9, 7.5, .04),
        "SL_Mattress": (OX + 8.5, 4.5, .3), "CK_StoveTop": (OX - 7, -1, .8), "CK_Cans": (OX - 5.2, 1.6, .3),
        "CF_FireBrick": (OX + 9, -5, -.4), "ST_Pack": (OX - 5.9, 4.5, .7), "ST_Wood": (OX + 5.3, 8.9, .2)}


def do_prev():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; gpu(sc); sc.cycles.samples = 48; sc.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.name.startswith("L_"):
            bpy.data.objects.remove(o)
    tm = {a: tex_mat("t" + a, a) for a in ATLASES}
    tm["Soot"] = tex_mat("tS", "Soot", True)
    drum = tex_mat("tDrum", "Drum", folder=K13TEX, pre="BC_")
    ref = bpy.data.objects["REF_DR_Burnt"]; ref.data.materials.clear(); ref.data.materials.append(drum)
    mods = {}
    for o in list(bpy.data.objects):
        if "mod" in o:
            me = o.data; me.materials.clear(); me.materials.append(tm[o["atlas"]])
            for p in me.polygons:
                p.material_index = 0
            mods.setdefault(o["mod"], []).append(o)
    dirt = flat("dirt", (106, 92, 74), .95); man = flat("man", (200, 200, 200), .6)
    boxo("g", (30, 0, -1), (200, 200, 2), dirt)

    def inst(mod, x, y, yaw, tag):
        objs = mods[mod] + ([ref] if mod == "CK_StoveTop" else [])
        for o in objs:
            c = bpy.data.objects.new(o.name + tag, o.data); sc.collection.objects.link(c)
            c.location = (x, y, 0); c.rotation_euler.z = yaw
    for mod, (x, y, yaw) in LINEUP.items():
        inst(mod, x, y, yaw, "_A")
    for mod, (x, y, yaw) in CAMP.items():
        inst(mod, x, y, yaw, "_B")
    for o in list(bpy.data.objects):
        if "mod" in o or o.name == "REF_DR_Burnt":
            bpy.data.objects.remove(o)
    cap = bpy.data.meshes.new("cap"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.9)
    for v in bm.verts:
        v.co.z = v.co.z * 2.78 + 2.5
    bm.to_mesh(cap); bm.free(); cap.materials.append(man)
    for p in ((-3.5, -3), (OX + 2.2, -6.5), (OX - 3.2, 11.8)):
        link("man", cap).location = (p[0], p[1], 0)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (.5, .55, .6, 1); sc.world = w
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.0; s.angle = .05; so = link("s", s); so.rotation_euler = (math.radians(50), 0, math.radians(-30))
    cam = link("c", bpy.data.cameras.new("c")); sc.camera = cam
    sc.view_settings.view_transform = "Standard"

    def shot(nm, loc, at, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True)
    shot("prev_camp_eye.png", (OX + 1, -21, 5.2), (OX, 2.5, 1.4), 24, 1800, 900)
    shot("prev_camp_top.png", (OX + 12, -16, 19), (OX + 1, 2, 0), 24, 1800, 1000)
    shot("prev_fire.png", (3.5, -6.5, 4.5), (3.5, 0, .6), 30, 1600, 900)
    shot("prev_cook.png", (14.5, -5.5, 5.2), (14, .3, 2.2), 32, 1400, 900)
    shot("prev_sleep.png", (8, 2, 9), (10, 14, .8), 26, 1800, 1000)
    shot("prev_seats.png", (11.5, -21, 5.5), (11.5, -9, 1.2), 24, 1800, 800)


def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    info = {"_좌표": "모듈마다 아틀라스별 MeshPart (<모듈>_Fire/_Soft/_Metal/_Soot), 같은 모듈은 원점 같음 = 바닥 가운데. Roblox 지역 X=−x, Y=z, Z=+y, 앞(−y) = 지역 −Z. "
                    "off = 원점에서 메시 가운데까지 (Kit13·14 와 같은 방식). CK_StoveTop 원점 = Kit13 DR_Burnt 원점(드럼 바닥 가운데) — 같은 CFrame 으로 놓음. "
                    "SL_Tarp 원점 = 능선 아래 땅 (기둥·말뚝 밑은 땅 속 0.25~0.4)."}
    sel = []
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.name.startswith(("L_", "REF_")):
            continue
        me = o.data
        c = [[f(v.co[i] for v in me.vertices) for f in (min, max)] for i in range(3)]
        mid = [(q[0] + q[1]) / 2 for q in c]
        atlas = o["atlas"]
        info[o.name] = {"mod": o["mod"], "atlas": atlas, "off": [round(-mid[0], 4), round(mid[2], 4), round(mid[1], 4)],
                        "size": [round(c[0][1] - c[0][0], 4), round(c[2][1] - c[2][0], 4), round(c[1][1] - c[1][0], 4)],
                        "tris": len(me.polygons), "ground": round(c[2][0], 4)}
        for ly in list(me.color_attributes):
            me.color_attributes.remove(ly)
        me.materials.clear(); me.materials.append(mat("Kit15" + atlas))
        for p in me.polygons:
            p.material_index = 0
        me.transform(Matrix.Rotation(math.pi, 4, "Z")); me.update(); o.select_set(True); sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "Campfire_Kit15.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit15_mesh.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("EXP", {k: v["tris"] for k, v in info.items() if not k.startswith("_")})


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in st:
        st = ["build", "bake", "prev", "export"]
    for s in st:
        {"build": do_build, "bake": do_bake, "prev": do_prev, "export": do_export}[s]()
