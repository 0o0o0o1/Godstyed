# ⑦-5 시설물 Kit9: 표지판·소화전·신호등 메시 + FBX + 미리보기.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/street_furniture_blender.py -- all|tex|export|prev
#   tex    = 소화전 페인트 타일 굽기 (tex_kit.rust_mat, 512) → exports/textures/furniture/ → street_furniture_atlas.py 실행 (Kit9 아틀라스)
#   export = FBX exports/furniture/StreetFurniture_Kit9.fbx + kit9_mesh.json (+ 겹침 검사)
#   prev   = 미리보기 PNG exports/furniture/prev9_*.png (가로등 19.3 대용 + 5 스터드 사람 + 연석·보도)
# 변형마다 물체 둘 (같은 원점 = 기둥 밑 가운데, 땅 z 0): <이름>_Metal (맵 가로등 철 SA 80247272746742 + SA.Color),
#   <이름>_Kit (Kit9 아틀라스: 표지판 글자면·뒷면, 소화전 페인트, 신호등 렌즈·차양). 소화전은 _Kit 만.
# Blender 축: z 위, 표지판·신호등 앞(글자·렌즈) = −y, 신호등 팔 = +x. (Roblox 쪽 방향은 업로드 뒤 Studio 에서 비대칭 조각으로 확인할 것 — Kit8 교훈)
# 크기 기준 = 맵 가로등 19.3 높이, 사람 5, 연석 0.7. 표지판판 밑면 ≥ 7.6 (점프 머리에 안 걸림).
# 기욺은 배치 때 회전으로 (메시 변형은 모양이 실제로 다른 것만: 휜 기둥·매달림·쓰러짐·깨짐).
import bpy, bmesh, json, math, sys, random, os, subprocess
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = "D:/god/exports/furniture/"
TEXSRC = "D:/god/exports/textures/furniture/"
os.makedirs(OUT, exist_ok=True); os.makedirs(TEXSRC, exist_ok=True)
AS = 1024.0
MUV = 7.0                      # 철 UV = 스터드 / 7 (busdepot·steelframe 의 가로등 철과 같음)
AT = None


def atlas():
    global AT
    if AT is None:
        AT = json.load(open(OUT + "kit9_atlas.json"))["rects"]
    return AT


def ruv(rect, u, v):
    """칸 안 (u, v) 0..1 (v 0 = 칸 위) → 아틀라스 UV."""
    x, y, w, h = atlas()[rect]
    return ((x + u * w) / AS, 1 - (y + v * h) / AS)


# ---------------- 조각 (bmesh + UV) ----------------
class Prim:
    def __init__(self, name, kind):
        self.name, self.kind = name, kind
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap")

    def face(self, vs, uvs, smooth=False):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        for lp, t in zip(f.loops, uvs):
            lp[self.uv].uv = t
        f.smooth = smooth
        return f

    def xf(self, M):
        bmesh.ops.transform(self.bm, matrix=M, verts=self.bm.verts); return self


def planar(p, n):
    ax = max(range(3), key=lambda i: abs(n[i]))
    return (p.y / MUV, p.z / MUV) if ax == 0 else (p.x / MUV, p.z / MUV) if ax == 1 else (p.x / MUV, p.y / MUV)


def frames(path):
    """평행 이동 틀 (점, 접선, 법선, 종법선) 목록."""
    out = []; n0 = None
    for i, p in enumerate(path):
        if i == 0:
            t = (path[1] - path[0]).normalized()
        elif i == len(path) - 1:
            t = (path[-1] - path[-2]).normalized()
        else:
            t = ((path[i + 1] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()).normalized()
        if n0 is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            n0 = (ref - t * ref.dot(t)).normalized()
        else:
            n0 = (n0 - t * n0.dot(t)).normalized()
        out.append((p, t, n0, t.cross(n0)))
    return out


def tube(name, kind, path, radii, segs=10, caps=(True, True), smooth=True, uvf=None, phase=0.0, jag=None):
    """관: path 점 목록, radii = 수 또는 점마다 반지름. uvf(j/segs, s, i) → uv (kit), 없으면 철 원통 UV.
    jag = (끝 'a'|'b', 깊이, 씨앗) → 그 끝 고리를 들쭉날쭉 (부러진 관), 그 끝 뚜껑은 안쪽 벽으로."""
    P = Prim(name, kind); fr = frames(path); n = len(path)
    rs = radii if isinstance(radii, (list, tuple)) else [radii] * n
    s_acc = [0.0]
    for i in range(1, n):
        s_acc.append(s_acc[-1] + (path[i] - path[i - 1]).length)
    rings = []
    rnd = random.Random(jag[2]) if jag else None
    for i, (p, t, nn, bb) in enumerate(fr):
        ring = []
        for j in range(segs):
            a = phase + math.tau * j / segs
            q = p + (nn * math.cos(a) + bb * math.sin(a)) * rs[i]
            if jag and ((jag[0] == "b" and i == n - 1) or (jag[0] == "a" and i == 0)):
                q = q + t * (rnd.uniform(-1, 0.3) * jag[1] * (1 if jag[0] == "b" else -1))
            ring.append(P.bm.verts.new(q))
        rings.append(ring)
    for i in range(n - 1):
        for j in range(segs):
            j2 = (j + 1) % segs
            if uvf:
                uvs = [uvf(j / segs, s_acc[i], i), uvf((j + 1) / segs, s_acc[i], i), uvf((j + 1) / segs, s_acc[i + 1], i + 1), uvf(j / segs, s_acc[i + 1], i + 1)]
            else:
                c0, c1 = math.tau * rs[i] / MUV, math.tau * rs[i + 1] / MUV
                uvs = [(c0 * j / segs, s_acc[i] / MUV), (c0 * (j + 1) / segs, s_acc[i] / MUV), (c1 * (j + 1) / segs, s_acc[i + 1] / MUV), (c1 * j / segs, s_acc[i + 1] / MUV)]
            P.face([rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]], uvs, smooth)
    for end, on in (("a", caps[0]), ("b", caps[1])):
        if not on:
            continue
        ring = rings[0] if end == "a" else rings[-1]
        p, t = (fr[0][0], fr[0][1]) if end == "a" else (fr[-1][0], fr[-1][1])
        if jag and jag[0] == end:
            # 안쪽 벽 (두께 0.12 r) → 들여다봐도 비지 않게
            r_in = (rs[0] if end == "a" else rs[-1]) * 0.86
            inner = []
            for j, v in enumerate(ring):
                d = (v.co - p); d = d - t * d.dot(t)
                inner.append(P.bm.verts.new(v.co - d.normalized() * (d.length - r_in)))
            deep = []
            for v in inner:
                deep.append(P.bm.verts.new(v.co - t * (0.4 if end == "b" else -0.4)))
            for j in range(segs):
                j2 = (j + 1) % segs
                o = [ring[j], ring[j2], inner[j2], inner[j]] if end == "b" else [ring[j2], ring[j], inner[j], inner[j2]]
                P.face(o, [planar(v.co, t) for v in o])
                o = [inner[j], inner[j2], deep[j2], deep[j]] if end == "b" else [inner[j2], inner[j], deep[j], deep[j2]]
                P.face(o, [planar(v.co, t) for v in o])
            o = list(reversed(deep)) if end == "b" else deep
            P.face(o, [planar(v.co, t) for v in o])
            continue
        vs = list(reversed(ring)) if end == "a" else ring
        if uvf:
            uvs = [uvf(0.5 + 0.0 * k, (s_acc[0] if end == "a" else s_acc[-1]), 0 if end == "a" else n - 1) for k in range(segs)]
        else:
            uvs = [planar(v.co, t) for v in vs]
        P.face(vs, uvs)
    return P


def box(name, kind, c, size, M=None, rect=None):
    P = Prim(name, kind); hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    vs = [P.bm.verts.new((sx * hx, sy * hy, sz * hz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    idx = lambda sx, sy, sz: vs[(sx > 0) * 4 + (sy > 0) * 2 + (sz > 0)]
    quads = [((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
             ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)),
             ((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    Mw = Matrix.Translation(c) @ (M.to_4x4() if M is not None else Matrix.Identity(4))
    for q in quads:
        vv = [idx(*k) for k in q]
        if rect:
            uvs = [ruv(rect, 0.1 + 0.8 * (k[0] > 0), 0.1 + 0.8 * (k[2] < 0)) for k in q]
            P.face(vv, uvs)
        else:
            nrm = Vector((sum(k[0] for k in q), sum(k[1] for k in q), sum(k[2] for k in q))) / 4
            wn = (Mw.to_3x3() @ nrm).normalized()
            P.face(vv, [planar(Mw @ v.co, wn) for v in vv])
    return P.xf(Mw)


def lathe(name, kind, prof, segs, rect=None, vband=(0.0, 1.0), smooth=True, phase=0.0, jag=None):
    """회전체 (z 축): prof = [(r, z)...] 아래→위. kit 이면 u = 각도, v = 윤곽 길이 (vband 안). r 0 은 한 점으로."""
    P = Prim(name, kind)
    L = [0.0]
    for i in range(1, len(prof)):
        L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    tot = L[-1] or 1
    rings = []
    rnd = random.Random(jag[1]) if jag else None
    joff = [rnd.uniform(-jag[0], jag[0] * 0.3) for _ in range(segs)] if jag else None
    jsel = (lambda i: i >= len(prof) - jag[2]) if jag and jag[2] > 0 else (lambda i: i < -jag[2]) if jag else (lambda i: False)
    for i, (r, z) in enumerate(prof):
        if r < 1e-6:
            rings.append([P.bm.verts.new((0, 0, z))] * segs)
        else:
            ring = []
            for j in range(segs):
                a = phase + math.tau * j / segs
                zz = z + (joff[j] * (1 if jag[2] > 0 else -1) if jsel(i) else 0)
                ring.append(P.bm.verts.new((r * math.cos(a), r * math.sin(a), zz)))
            rings.append(ring)
    for i in range(len(prof) - 1):
        for j in range(segs):
            j2 = (j + 1) % segs
            vs = [rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]]
            if vs[0] is vs[1]:
                vs = [vs[0], vs[2], vs[3]]; uu = [(j + 0.5) / segs, (j + 1) / segs, j / segs]; ll = [L[i], L[i + 1], L[i + 1]]
            elif vs[2] is vs[3]:
                vs = [vs[0], vs[1], vs[2]]; uu = [j / segs, (j + 1) / segs, (j + 0.5) / segs]; ll = [L[i], L[i], L[i + 1]]
            else:
                uu = [j / segs, (j + 1) / segs, (j + 1) / segs, j / segs]; ll = [L[i], L[i], L[i + 1], L[i + 1]]
            if rect:
                uvs = [ruv(rect, u, vband[1] - (vband[1] - vband[0]) * l / tot) for u, l in zip(uu, ll)]
            else:
                uvs = [(u * math.tau * max(prof[i][0], 0.05) / MUV, l / MUV) for u, l in zip(uu, ll)]
            P.face(vs, uvs, smooth)
    return P


def disc_uv_face(P, center, nrm, r, segs, rect, dome=0.0, rings=2):
    """둥근 면 (렌즈 등): 칸 가운데 원으로 UV. nrm 방향으로 dome 만큼 볼록."""
    t = nrm.normalized(); a0 = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    e1 = (a0 - t * a0.dot(t)).normalized(); e2 = t.cross(e1)
    tip = P.bm.verts.new(center + t * dome); prev = None; rv = []
    for k in range(1, rings + 1):
        f = k / rings; ring = []
        for j in range(segs):
            a = math.tau * j / segs
            ring.append(P.bm.verts.new(center + (e1 * math.cos(a) + e2 * math.sin(a)) * r * f + t * dome * (1 - f * f)))
        rv.append((f, ring))
    uvp = lambda f, a: ruv(rect, 0.5 + 0.47 * f * math.cos(a), 0.5 - 0.47 * f * math.sin(a))
    f0, r0 = rv[0]
    for j in range(segs):
        j2 = (j + 1) % segs
        P.face([tip, r0[j], r0[j2]], [ruv(rect, 0.5, 0.5), uvp(f0, math.tau * j / segs), uvp(f0, math.tau * (j + 1) / segs)], True)
    for (fa, ra), (fb, rb) in zip(rv, rv[1:]):
        for j in range(segs):
            j2 = (j + 1) % segs
            P.face([ra[j], rb[j], rb[j2], ra[j2]], [uvp(fa, math.tau * j / segs), uvp(fb, math.tau * j / segs), uvp(fb, math.tau * (j + 1) / segs), uvp(fa, math.tau * (j + 1) / segs)], True)
    return rv[-1][1]


# ---------------- 표지판 ----------------
POLE_R = 0.14
BAND_I = POLE_R / math.cos(math.pi / 10) + 0.004     # 10각 기둥 꼭짓점 밖
BAND_O = BAND_I + 0.028


def octagon(s):
    r = s / 2 / math.cos(math.radians(22.5))
    return [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]


def rrect(w, h, rc=0.07, n=2):
    pts = []
    for cx, cy, a0 in ((w / 2 - rc, -h / 2 + rc, -90), (w / 2 - rc, h / 2 - rc, 0), (-w / 2 + rc, h / 2 - rc, 90), (-w / 2 + rc, -h / 2 + rc, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return pts


def span(poly, x):
    ys = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        elif x0 == x1 == x:
            ys += [y0, y1]
    return min(ys), max(ys)


def plate(name, poly, w, h, rect, t=0.05, double=False, deform=None, step=0.22, ny=6):
    """표지판판 (지역: x 오른쪽, y 위, z 앞). 볼록 윤곽 poly 를 세로 띠로 나눈 격자 → deform 으로 휠 수 있음."""
    P = Prim(name, "kit")
    xmin, xmax = min(p[0] for p in poly), max(p[0] for p in poly)
    xs = sorted(set([round(p[0], 5) for p in poly] + [round(xmin + (xmax - xmin) * k / max(1, int((xmax - xmin) / step)), 5)
                                                       for k in range(int((xmax - xmin) / step) + 1)]))
    xs = [x for x in xs if xmin - 1e-6 <= x <= xmax + 1e-6]
    xs[0], xs[-1] = xmin + 1e-4, xmax - 1e-4
    D = deform or (lambda v: v)
    F, B, G = [], [], []
    for x in xs:
        y0, y1 = span(poly, x); cf, cb, cg = [], [], []
        for k in range(ny + 1):
            y = y0 + (y1 - y0) * k / ny
            cf.append(P.bm.verts.new(D(Vector((x, y, t / 2))))); cb.append(P.bm.verts.new(D(Vector((x, y, -t / 2))))); cg.append((x, y))
        F.append(cf); B.append(cb); G.append(cg)
    fu = lambda x, y: ruv(rect, x / w + 0.5, 0.5 - y / h)
    bu = (lambda x, y: ruv(rect, 0.5 - x / w, 0.5 - y / h)) if double else (lambda x, y: ruv("back", 0.04 + 0.92 * (x / w + 0.5), 0.04 + 0.92 * (0.5 - y / h)))
    for i in range(len(xs) - 1):
        for k in range(ny):
            q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
            P.face([F[a][b] for a, b in q], [fu(*G[a][b]) for a, b in q])
            qb = list(reversed(q))
            P.face([B[a][b] for a, b in qb], [bu(*G[a][b]) for a, b in qb])
    loop = [(i, 0) for i in range(len(xs))] + [(len(xs) - 1, k) for k in range(1, ny + 1)] + \
           [(i, ny) for i in range(len(xs) - 2, -1, -1)] + [(0, k) for k in range(ny - 1, 0, -1)]
    for m in range(len(loop)):
        a, b = loop[m], loop[(m + 1) % len(loop)]
        if a == b:
            continue
        vs = [F[a[0]][a[1]], B[a[0]][a[1]], B[b[0]][b[1]], F[b[0]][b[1]]]
        P.face(vs, [ruv("back", 0.02, 0.02), ruv("back", 0.03, 0.02), ruv("back", 0.03, 0.06), ruv("back", 0.02, 0.06)])
    bmesh.ops.remove_doubles(P.bm, verts=P.bm.verts, dist=1e-5)
    return P


def bolt(name, pos, nrm, r=0.045, hgt=0.035):
    """육각 볼트 머리 (철). pos = 붙는 면 위 점, nrm = 바깥 방향."""
    t = nrm.normalized()
    return tube(name, "metal", [pos - t * 0.004, pos + t * hgt], r, segs=6, smooth=False)


def path_at(path, s):
    acc = 0.0
    for i in range(1, len(path)):
        L = (path[i] - path[i - 1]).length
        if acc + L >= s or i == len(path) - 1:
            f = min(1.0, (s - acc) / L) if L else 0
            return path[i - 1].lerp(path[i], f), (path[i] - path[i - 1]).normalized()
        acc += L


def pole_frame(path, s, roll=0.0, front=Vector((0, -1, 0))):
    """기둥 위 s 지점 틀: 지역 y = 기둥 방향, z = 앞 (front 를 기둥에 수직으로 맞춤), x = y×z."""
    p, t = path_at(path, s)
    z = (front - t * front.dot(t)).normalized()
    z = Matrix.Rotation(roll, 3, t) @ z
    x = t.cross(z)
    M = Matrix((x, t, z)).transposed()
    return p, M


def bent_path(H, bend_at, ang, rad=1.2, below=0.5, axis="y"):
    """z 로 올라가다 bend_at 에서 +axis 쪽으로 ang 만큼 휨."""
    pts = [Vector((0, 0, -below)), Vector((0, 0, bend_at))]
    n = 8
    for k in range(1, n + 1):
        a = ang * k / n
        d = rad * (1 - math.cos(a)); zz = bend_at + rad * math.sin(a)
        pts.append(Vector((0, d, zz)) if axis == "y" else Vector((d, 0, zz)))
    rest = H - (bend_at + rad * ang)
    t = Vector((0, math.sin(ang), math.cos(ang))) if axis == "y" else Vector((math.sin(ang), 0, math.cos(ang)))
    pts.append(pts[-1] + t * max(0.1, rest))
    return pts


def mount_sign(prims, tag, path, s_c, poly, w, h, rect, bolts_uv, roll=0.0, deform=None, missing=(), hang=None, double=False, front=Vector((0, -1, 0))):
    """기둥 path 의 s_c 높이에 표지판판 + 볼트 + 뒤 받침 + 기둥 띠. hang = (볼트 번호, 각도) → 그 볼트 하나에 매달려 돌아감."""
    off = BAND_O + 0.04 + 0.025
    p, M = pole_frame(path, s_c, roll, front)
    D0 = deform or (lambda v: v)
    if hang is not None:
        bu = bolts_uv[hang[0]]; piv = Vector(((bu[0] - 0.5) * w, (0.5 - bu[1]) * h, 0))
        Rh = Matrix.Rotation(hang[1], 3, "Z")
        D = lambda v: Rh @ (D0(v) - piv) + piv
    else:
        D = D0
    W = Matrix.Translation(p) @ M.to_4x4() @ Matrix.Translation((0, 0, off))
    prims.append(plate(tag + "_plate", poly, w, h, rect, deform=D, double=double).xf(W))
    for k, (u, v) in enumerate(bolts_uv):
        loc = Vector(((u - 0.5) * w, (0.5 - v) * h, 0))
        # 기둥 쪽 받침 (판 뒤 → 기둥 띠) — 빠진 볼트 자리도 띠는 남음
        zc = loc.y
        prims.append(lathe(tag + "_band%d" % k, "metal", [(BAND_I, -0.06), (BAND_O, -0.06), (BAND_O, 0.06), (BAND_I, 0.06), (BAND_I, -0.06)], 10, smooth=False)
                     .xf(Matrix.Translation(p) @ M.to_4x4() @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, 0))
                         if False else Matrix.Translation(path_at(path, s_c + zc)[0]) @ pole_frame(path, s_c + zc, roll, front)[1].to_4x4() @ Matrix.Rotation(-math.pi / 2, 4, "X")))
        if k in missing:
            continue
        if hang is not None and k != hang[0]:
            continue
        a = D(loc + Vector((0, 0, 0.025))); b = D(loc + Vector((0, 0, 0.065)))
        prims.append(bolt(tag + "_bolt%d" % k, W @ a, (W.to_3x3() @ (b - a)).normalized()))
        if hang is None or k == hang[0]:
            # 판 뒤 받침 (판 뒤면 → 기둥 띠 바깥)
            c = D(loc + Vector((0, 0, -0.025 - 0.02)))
            prims.append(box(tag + "_brk%d" % k, "metal", W @ c, (0.22, 0.10, 0.04), M @ (Rh if hang is not None else Matrix.Identity(3))))
    return p, M


def pole(prims, tag, path, cap=True, jag=None):
    prims.append(tube(tag + "_pole", "metal", path, POLE_R, segs=10, caps=(False, cap and not jag), jag=jag))
    if cap and not jag:
        p, t = path[-1], (path[-1] - path[-2]).normalized()
        prims.append(tube(tag + "_cap", "metal", [p - t * 0.0, p + t * 0.07], POLE_R + 0.025, segs=10, smooth=True))


def sign_variants():
    V = {}
    # S1 정지 + 거리 이름판 둘 (위, 서로 직각)
    pr = []; path = [Vector((0, 0, -0.5)), Vector((0, 0, 12.2))]
    pole(pr, "s1", path, cap=False)
    mount_sign(pr, "s1", path, 0.5 + 9.15, octagon(2.6), 2.6, 2.6, "stop", [(0.5, 0.12), (0.5, 0.88)])
    # 이름판: 기둥 꼭대기 십자 받침
    top = Vector((0, 0, 12.2))
    pr.append(tube("s1_capbr", "metal", [top + Vector((0, 0, -1.25)), top + Vector((0, 0, 0.12))], POLE_R + 0.035, segs=10, caps=(False, True), smooth=True))
    for k, (rect, yaw, zc) in enumerate((("blade_oak", 0.0, 11.3), ("blade_main", math.pi / 2, 12.15))):
        M = Matrix.Rotation(yaw, 3, "Z") @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        # 이름판은 기둥 옆이 아니라 가운데를 지나는 홈 받침에 끼움 → 판을 기둥 앞으로 살짝 띄움
        W = Matrix.Translation((0, 0, zc)) @ M.to_4x4() @ Matrix.Translation((0, 0, POLE_R + 0.035 + 0.03 + 0.025))
        pr.append(plate("s1_blade%d" % k, [(-2, -0.4), (2, -0.4), (2, 0.4), (-2, 0.4)], 4.0, 0.8, rect, double=True, ny=2).xf(W))
        pr.append(box("s1_bladebr%d" % k, "metal", (Matrix.Translation((0, 0, zc)) @ M.to_4x4()) @ Vector((0, 0, POLE_R + 0.035 + 0.015)), (0.5, 0.8, 0.03), M))
    V["Sign_Stop"] = (pr, "똑바로 선 정지 + 거리 이름판 (OAK ST / MAIN ST)")
    # S2 제한속도 — 기둥이 1.6 위에서 뒤로 24° 휨 (차에 받힘), 판 살짝 비틀림
    pr = []; path = bent_path(11.0, 1.6, math.radians(24))
    pole(pr, "s2", path)
    mount_sign(pr, "s2", path, 0.5 + 9.0, rrect(2.0, 2.6), 2.0, 2.6, "speed", [(0.5, 0.08), (0.5, 0.92)], roll=math.radians(7))
    V["Sign_Speed_Bent"] = (pr, "제한속도 25 — 기둥 아래가 24° 휨")
    # S3 주차 금지 — 아래 볼트 빠져 위 볼트 하나에 매달려 33° 돌아감, 아래 모서리 앞으로 말림
    pr = []; path = [Vector((0, 0, -0.5)), Vector((0, 0, 10.6))]
    pole(pr, "s3", path)
    curl = lambda v: Vector((v.x, v.y, v.z + 0.22 * max(0.0, (-v.y - 0.55)) ** 2 * (1 + 0.6 * max(0.0, v.x))))
    mount_sign(pr, "s3", path, 0.5 + 8.75, rrect(2.0, 2.6), 2.0, 2.6, "nopark", [(0.5, 0.08), (0.5, 0.92)], deform=curl, missing=(1,), hang=(0, math.radians(33)))
    V["Sign_NoPark_Hang"] = (pr, "주차 금지 — 볼트 하나로 매달려 돌아감, 아래 말림")
    # S5 버스 정류장 — 똑바로, 왼쪽 아래 모서리 접힘
    pr = []; path = [Vector((0, 0, -0.5)), Vector((0, 0, 11.2))]
    pole(pr, "s5", path)
    n = Vector((1, 1)).normalized(); c0 = 1.2; al = math.radians(42)

    def fold(v):
        d = v.x * n.x + v.y * n.y + c0
        if d >= 0:
            return v
        return Vector((v.x - d * n.x + d * math.cos(al) * n.x, v.y - d * n.y + d * math.cos(al) * n.y, v.z - d * math.sin(al)))
    mount_sign(pr, "s5", path, 0.5 + 9.15, rrect(2.0, 2.8), 2.0, 2.8, "bus", [(0.5, 0.07), (0.5, 0.93)], deform=fold)
    V["Sign_Bus"] = (pr, "버스 정류장 — 왼쪽 아래 모서리 접힘")
    # S4 일방통행 — 밑동 부러져 쓰러짐, 판이 기둥에 걸쳐 양끝이 땅으로 휨
    pr = []
    pr.append(tube("s4_stub", "metal", [Vector((0, 0, -0.5)), Vector((0, 0, 0.55))], POLE_R, segs=10, caps=(False, True), jag=("b", 0.12, 7)))
    lp = [Vector((0, 0, 0)), Vector((0, 0, 9.6))]
    sub = []
    pole(sub, "s4", lp, cap=True)
    pole_part = sub[0]
    # 부러진 아래 끝 (들쭉날쭉)
    sub[0] = tube("s4_pole", "metal", lp, POLE_R, segs=10, caps=(True, False), jag=("a", 0.12, 8))
    drape = lambda v: Vector((v.x, v.y, v.z - 0.068 * v.x * v.x))
    mount_sign(sub, "s4", lp, 8.6, [(-1.8, -0.6), (1.8, -0.6), (1.8, 0.6), (-1.8, 0.6)], 3.6, 1.2, "oneway", [(0.5, 0.5)], deform=drape)
    Mlay = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0)))       # 지역 z(기둥) → +x, 앞(−y) → +z
    Wl = Matrix.Translation((0.55, 0.35, POLE_R)) @ Matrix.Rotation(math.radians(6), 4, "Z") @ Mlay.to_4x4()
    for p_ in sub:
        pr.append(p_.xf(Wl))
    V["Sign_OneWay_Fallen"] = (pr, "일방통행 — 밑동 부러져 쓰러짐 (밑동 남음), 판이 기둥에 걸쳐 휨")
    return V


# ---------------- 소화전 ----------------
HYD_PROF = [(0.62, 0.0), (0.62, 0.12), (0.50, 0.12), (0.44, 0.20), (0.42, 0.28), (0.41, 1.0), (0.40, 1.74), (0.47, 1.76),
            (0.50, 1.80), (0.50, 1.88), (0.44, 1.88), (0.44, 1.95), (0.41, 2.10), (0.33, 2.25), (0.22, 2.35), (0.14, 2.40), (0.0, 2.40)]


def hyd_uv(r, v0, u0=0.0):
    """작은 원통 부품도 몸통과 같은 텍셀 밀도 (타일 = 둘레 2.64 × 높이 2.8 스터드)."""
    return lambda u, s, i: ruv("hydrant", min(0.99, u0 + u * math.tau * r / 2.64), v0 + s / 2.8)


def hyd_nozzle(pr, tag, ang, z, r, L, cap_r, cap=True, nut=6, open_=False):
    """몸통 (반지름 ~0.405) 에서 ang 방향으로 나온 주둥이 + 캡(육각 너트) — kit (소화전 페인트)."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    a = Vector((0, 0, z)) + d * 0.36; b = Vector((0, 0, z)) + d * L
    uvn = hyd_uv(r * 1.06, 0.30, 0.1)
    pr.append(tube(tag + "_noz", "kit", [a, b - d * 0.08, b], [r, r, r * 1.12], segs=14, caps=(False, not cap and not open_), uvf=uvn))
    if open_:
        # 열린 주둥이: 안쪽 어두운 면 (차양 칸 = 거의 검정)
        P = Prim(tag + "_hole", "kit")
        ring = disc_uv_face(P, b - d * 0.02, d, r * 1.0, 14, "visor", dome=-0.12)
        pr.append(P)
        # 나사산 테 (철)
        pr.append(tube(tag + "_thr", "metal", [b - d * 0.005, b + d * 0.05], r * 0.98, segs=14, caps=(False, False)))
        return
    if cap:
        pr.append(tube(tag + "_cap", "kit", [b, b + d * 0.16], cap_r, segs=nut, smooth=False, uvf=hyd_uv(cap_r, 0.70, 0.3)))
        pr.append(tube(tag + "_nut", "kit", [b + d * 0.16, b + d * 0.24], cap_r * 0.42, segs=5, smooth=False, uvf=hyd_uv(cap_r * 0.42, 0.80, 0.6)))


def hyd_bolts(pr, tag, z, r, n, broken=(), rr=0.035):
    for k in range(n):
        if k in broken:
            continue
        a = math.tau * (k + 0.5) / n; c = Vector((r * math.cos(a), r * math.sin(a), z))
        pr.append(tube(tag + "_b%d" % k, "kit", [c - Vector((0, 0, 0.002)), c + Vector((0, 0, 0.06))], rr, segs=6, smooth=False,
                       uvf=hyd_uv(rr, 0.05, 0.1 * k)))


def hydrant_body(pr, tag, cap_off=False):
    pr.append(lathe(tag + "_body", "kit", HYD_PROF, 20, rect="hydrant", vband=(0.02, 0.98)))
    pr.append(tube(tag + "_opnut", "kit", [Vector((0, 0, 2.395)), Vector((0, 0, 2.58))], 0.12, segs=5, smooth=False,
                   uvf=hyd_uv(0.12, 0.88, 0.5)))
    hyd_bolts(pr, tag + "_fb", 0.12, 0.56, 6)
    hyd_bolts(pr, tag + "_ub", 1.88, 0.47, 6, rr=0.024)
    hyd_nozzle(pr, tag + "_pump", -math.pi / 2, 1.30, 0.24, 0.72, 0.28, nut=8, cap=not cap_off, open_=cap_off)
    hyd_nozzle(pr, tag + "_l", math.pi, 1.48, 0.15, 0.64, 0.18, nut=6, open_=False)
    hyd_nozzle(pr, tag + "_r", 0.0, 1.48, 0.15, 0.64, 0.18, nut=6, cap=not cap_off, open_=cap_off)


def hydrant_variants():
    V = {}
    pr = []; hydrant_body(pr, "h1"); V["Hydrant"] = (pr, "소화전 — 서 있음 (페인트 벗겨짐·녹)")
    pr = []; hydrant_body(pr, "h2", cap_off=True)
    # 빠진 캡 둘: 땅에 굴러 있음
    for k, (pos, r, n, rot) in enumerate((((0.95, -0.85, 0), 0.28, 8, 0.6), ((1.25, 0.35, 0), 0.18, 6, -1.1))):
        c = Vector(pos)
        sub = []
        sub.append(tube("h2_lcap%d" % k, "kit", [Vector((0, 0, 0)), Vector((0, 0, 0.16))], r, segs=n, smooth=False, uvf=hyd_uv(r, 0.70, 0.3)))
        sub.append(tube("h2_lnut%d" % k, "kit", [Vector((0, 0, 0.16)), Vector((0, 0, 0.24))], r * 0.42, segs=5, smooth=False, uvf=hyd_uv(r * 0.42, 0.80, 0.6)))
        Mc = Matrix.Translation(c + Vector((0, 0, r * math.cos(math.radians(20)) * 0 + 0.0))) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, r * 0.0, -0.12))
        # 옆으로 누운 캡: 원통 축 수평, 밑면 z 0
        Mc = Matrix.Translation(c + Vector((0, 0, r * math.cos(math.pi / n)))) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -0.12))
        for s in sub:
            pr.append(s.xf(Mc))
    V["Hydrant_CapOff"] = (pr, "소화전 — 캡 둘 빠져 땅에 구름, 주둥이 열림")
    # H3 밑동만 남고 몸통은 옆으로 쓰러짐
    pr = []
    stub = [(0.62, 0.0), (0.62, 0.12), (0.50, 0.12), (0.44, 0.20), (0.42, 0.28), (0.415, 0.42)]
    pr.append(lathe("h3_stub", "kit", stub, 20, rect="hydrant", vband=(0.80, 0.98), jag=(0.07, 31, 1)))
    P = Prim("h3_stubhole", "kit"); disc_uv_face(P, Vector((0, 0, 0.36)), Vector((0, 0, 1)), 0.40, 20, "visor", dome=-0.1); pr.append(P)
    hyd_bolts(pr, "h3_fb", 0.12, 0.56, 6, broken=(1, 4))
    for k in (1, 4):      # 부러진 볼트 그루터기
        a = math.tau * (k + 0.5) / 6; c = Vector((0.56 * math.cos(a), 0.56 * math.sin(a), 0.12))
        pr.append(tube("h3_bs%d" % k, "metal", [c - Vector((0, 0, 0.002)), c + Vector((0, 0, 0.025))], 0.022, segs=6, smooth=False))
    body = [(0.415, 0.46), (0.41, 1.0), (0.40, 1.74), (0.47, 1.76), (0.50, 1.80), (0.50, 1.88), (0.44, 1.88), (0.44, 1.95), (0.41, 2.10),
            (0.33, 2.25), (0.22, 2.35), (0.14, 2.40), (0.0, 2.40)]
    sub = [lathe("h3_body", "kit", [(0.0, 0.52)] + body, 20, rect="hydrant", vband=(0.02, 0.85), jag=None)]
    # 부러진 아래 끝: 들쭉날쭉 테 + 어두운 속
    rnd = random.Random(33)
    ring = Prim("h3_brk", "kit")
    vs_o, vs_i = [], []
    for j in range(20):
        a = math.tau * j / 20; zz = 0.46 + rnd.uniform(-0.06, 0.05)
        vs_o.append(ring.bm.verts.new((0.418 * math.cos(a), 0.418 * math.sin(a), zz)))
        vs_i.append(ring.bm.verts.new((0.35 * math.cos(a), 0.35 * math.sin(a), zz + 0.02)))
    for j in range(20):
        j2 = (j + 1) % 20
        ring.face([vs_o[j2], vs_o[j], vs_i[j], vs_i[j2]], [ruv("visor", 0.1, 0.1), ruv("visor", 0.2, 0.1), ruv("visor", 0.2, 0.2), ruv("visor", 0.1, 0.2)])
    sub = [lathe("h3_body", "kit", [(0.35, 0.53)] + body, 20, rect="hydrant", vband=(0.02, 0.85), jag=(0.07, 33, -2))]
    sub2 = []
    hyd_nozzle(sub2, "h3_pump", -math.pi / 2, 1.30, 0.24, 0.72, 0.28, nut=8)
    hyd_nozzle(sub2, "h3_l", math.pi, 1.48, 0.15, 0.64, 0.18, nut=6)
    hyd_nozzle(sub2, "h3_r", 0.0, 1.48, 0.15, 0.64, 0.18, nut=6, cap=False)
    sub2.append(tube("h3_opnut", "kit", [Vector((0, 0, 2.395)), Vector((0, 0, 2.58))], 0.12, segs=5, smooth=False, uvf=hyd_uv(0.12, 0.88, 0.5)))
    hyd_bolts(sub2, "h3_ub", 1.88, 0.47, 6, rr=0.024)
    # 옆으로 눕힘: 몸통 축 z → +x (윗부분이 x 쪽), 펌프 주둥이(−y)가 위로 비스듬 → 위 플랜지(0.5)가 땅에 닿게
    Mb = Matrix.Translation((0.55, 0.9, 0.5)) @ Matrix.Rotation(math.radians(-18), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(-55), 4, "Z") @ Matrix.Translation((0, 0, -0.46))
    for s in sub + sub2:
        pr.append(s.xf(Mb))
    V["Hydrant_Broken"] = (pr, "소화전 — 밑동 부러져 몸통이 옆으로 쓰러짐 (볼트 둘 끊김)")
    return V


# ---------------- 신호등 ----------------
SIG_H = 18.0
ARM_Z = 16.6
ARM_L = 15.0


def arm_path(L=ARM_L, droop=None):
    pts = []
    for k in range(13):
        x = 0.36 + L * k / 12; z = ARM_Z + 0.8 * (k / 12) ** 2
        pts.append(Vector((x, 0, z)))
    if droop:
        x0, ang = droop
        out = []
        for p in pts:
            if p.x <= x0:
                out.append(p); continue
            d = p - Vector((x0, 0, ARM_Z + 0.8 * ((x0 - 0.36) / L) ** 2))
            out.append(Vector((x0, 0, ARM_Z + 0.8 * ((x0 - 0.36) / L) ** 2)) + Matrix.Rotation(ang, 3, "Y") @ d)
        pts = out
    return pts


def arm_radius(n):
    return [0.24 - 0.11 * k / (n - 1) for k in range(n)]


def signal_head(pr, tag, broken=(), bent_visor=None, missing_lens=()):
    """지역: 원점 = 상자 윗면 가운데, 앞 −y, 아래로 3.3."""
    hw, hd, hh = 0.575, 0.425, 3.3
    pr.append(box(tag + "_house", "metal", Vector((0, 0, -hh / 2)), (2 * hw, 2 * hd, hh)))
    pr.append(box(tag + "_back", "metal", Vector((0, hd + 0.025, -hh / 2)), (2.1, 0.05, 4.2)))
    rects = ("lens_r", "lens_y", "lens_g")
    for k in range(3):
        zc = -0.55 - 1.1 * k
        pr.append(box(tag + "_door%d" % k, "metal", Vector((0, -hd - 0.03, zc)), (1.05, 0.06, 1.02)))
        P = Prim(tag + "_lens%d" % k, "kit")
        if k not in missing_lens:
            disc_uv_face(P, Vector((0, -hd - 0.062, zc)), Vector((0, -1, 0)), 0.40, 16, "lens_b" if k in broken else rects[k], dome=0.07)
            pr.append(P)
        # 차양: 위쪽 반 원통 (안 r .44, 밖 r .47, 길이 .62), 끝은 비스듬
        V = Prim(tag + "_visor%d" % k, "kit"); segs = 10; L = 0.62
        a0, a1 = math.radians(-15), math.radians(195)
        oi, oo, ei, eo = [], [], [], []
        for j in range(segs + 1):
            a = a0 + (a1 - a0) * j / segs
            cx, cz = math.cos(a), math.sin(a)
            lj = L * (0.55 + 0.45 * max(0.0, cz))
            y0 = -hd - 0.06
            oi.append(V.bm.verts.new((0.44 * cx, y0, zc + 0.44 * cz))); oo.append(V.bm.verts.new((0.47 * cx, y0, zc + 0.47 * cz)))
            ei.append(V.bm.verts.new((0.44 * cx, y0 - lj, zc + 0.44 * cz))); eo.append(V.bm.verts.new((0.47 * cx, y0 - lj, zc + 0.47 * cz)))
        vu = lambda a, b: ruv("visor", a, b)
        for j in range(segs):
            u0, u1 = j / segs, (j + 1) / segs
            V.face([oi[j], ei[j], ei[j + 1], oi[j + 1]], [vu(u0, 0), vu(u0, 1), vu(u1, 1), vu(u1, 0)], True)
            V.face([oo[j + 1], eo[j + 1], eo[j], oo[j]], [vu(u1, 0), vu(u1, 1), vu(u0, 1), vu(u0, 0)], True)
            V.face([ei[j + 1], ei[j], eo[j], eo[j + 1]], [vu(u1, 0.9), vu(u0, 0.9), vu(u0, 1), vu(u1, 1)])
        for j in (0, segs):
            vs = [oi[j], oo[j], eo[j], ei[j]] if j == 0 else [oi[j], ei[j], eo[j], oo[j]]
            V.face(vs, [vu(0, 0), vu(0.05, 0), vu(0.05, 1), vu(0, 1)])
        if bent_visor and k in bent_visor:
            ang = bent_visor[k]
            piv = Vector((0, -hd - 0.06, zc + 0.47))
            M = Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Translation(-piv)
            V.xf(M)
        pr.append(V)


def signal_mount(pr, tag, arm_pts, x, cable=0.0):
    """팔 아래 x 위치 매달기 관 + 팔 감는 띠. 반환: 상자 윗면 점."""
    rs = arm_radius(len(arm_pts))
    # 팔 위 x 에서의 점·반지름
    for i in range(1, len(arm_pts)):
        if arm_pts[i].x >= x or i == len(arm_pts) - 1:
            f = (x - arm_pts[i - 1].x) / max(1e-6, arm_pts[i].x - arm_pts[i - 1].x)
            p = arm_pts[i - 1].lerp(arm_pts[i], max(0, min(1, f))); r = rs[i - 1] + (rs[i] - rs[i - 1]) * max(0, min(1, f))
            tg = (arm_pts[i] - arm_pts[i - 1]).normalized()
            break
    pr.append(tube(tag + "_clamp", "metal", [p - tg * 0.12, p + tg * 0.12], r + 0.03, segs=10, caps=(True, True)))
    top = p - Vector((0, 0, r + 0.03))
    pr.append(tube(tag + "_hang", "metal", [top + Vector((0, 0, 0.0)), top - Vector((0, 0, 0.55))], 0.07, segs=8))
    return top - Vector((0, 0, 0.55))


def signal_base(pr, tag, H=SIG_H, jag=None, arm=True):
    pr.append(box(tag + "_bplate", "metal", Vector((0, 0, 0.075)), (1.7, 1.7, 0.15)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Vector((sx * 0.62, sy * 0.62, 0.15))
            pr.append(tube(tag + "_anc%d%d" % (sx, sy), "metal", [c, c + Vector((0, 0, 0.32))], 0.05, segs=6, smooth=False))
            pr.append(tube(tag + "_nut%d%d" % (sx, sy), "metal", [c, c + Vector((0, 0, 0.1))], 0.1, segs=6, smooth=False))
    pr.append(lathe(tag + "_skirt", "metal", [(0.62, 0.15), (0.62, 0.32), (0.46, 0.62), (0.405, 0.66)], 14))
    top = H if jag is None else jag[0]
    pts = [Vector((0, 0, 0.15)), Vector((0, 0, top))]
    rr = [0.40, 0.40 - 0.10 * (top - 0.15) / (H - 0.15)]
    pr.append(tube(tag + "_pole", "metal", pts, rr, segs=14, caps=(False, jag is None), jag=("b", 0.25, jag[1]) if jag else None))
    if jag is None:
        pr.append(lathe(tag + "_ptop", "metal", [(0.33, H), (0.33, H + 0.08), (0.2, H + 0.22), (0.0, H + 0.26)], 14))
        # 손 구멍 덮개
        pr.append(box(tag + "_hand", "metal", Vector((0, 0.395, 1.4)), (0.36, 0.04, 0.7)))
    if arm and jag is None:
        pr.append(box(tag + "_armplate", "metal", Vector((0.345, 0, ARM_Z)), (0.06, 0.7, 0.9)))


def signal_variants():
    V = {}
    # T1 서 있음, 꺼진 렌즈
    pr = []; signal_base(pr, "t1"); ap = arm_path()
    pr.append(tube("t1_arm", "metal", ap, arm_radius(len(ap)), segs=12))
    for k, x in enumerate((8.5, 13.6)):
        top = signal_mount(pr, "t1_m%d" % k, ap, x)
        sub = []; signal_head(sub, "t1_h%d" % k)
        for s in sub:
            pr.append(s.xf(Matrix.Translation(top)))
    V["Signal"] = (pr, "신호등 — 서 있음, 렌즈 꺼짐·먼지")
    # T2 팔이 6.5 에서 26° 처짐, 바깥 상자는 전선 하나에 매달려 기울어짐
    pr = []; signal_base(pr, "t2"); ap = arm_path(droop=(6.5, math.radians(26)))
    pr.append(tube("t2_arm", "metal", ap, arm_radius(len(ap)), segs=12))
    top = signal_mount(pr, "t2_m0", ap, 8.0)
    sub = []; signal_head(sub, "t2_h0", bent_visor={0: math.radians(-25)})
    piv = top
    Mi = Matrix.Translation(top) @ Matrix.Rotation(math.radians(-14), 4, "Y")
    for s in sub:
        pr.append(s.xf(Mi))
    # 바깥: 매달기 관 끊김 → 전선 (늘어진 곡선) 끝에 상자가 비스듬히 매달림
    endp = ap[-2]
    a = endp - Vector((0, 0, 0.16)); hang_top = a + Vector((0.5, 0.15, -2.2))
    cab = [a.lerp(hang_top, k / 6) + Vector((0.25 * math.sin(math.pi * k / 6), 0, 0)) for k in range(7)]
    pr.append(tube("t2_cable", "metal", cab, 0.04, segs=6))
    sub = []; signal_head(sub, "t2_h1", broken=(1,))
    Mh = Matrix.Translation(hang_top) @ Matrix.Rotation(math.radians(38), 4, "Y") @ Matrix.Rotation(math.radians(20), 4, "Z") @ Matrix.Translation((0, 0, -0.02))
    for s in sub:
        pr.append(s.xf(Mh))
    V["Signal_Droop"] = (pr, "신호등 — 팔 처짐, 바깥 상자 전선에 매달림")
    # T3 서 있음, 안쪽 상자 렌즈 깨짐·차양 휨, 바깥 상자 떨어져 없음 (매달기 관만)
    pr = []; signal_base(pr, "t3"); ap = arm_path()
    pr.append(tube("t3_arm", "metal", ap, arm_radius(len(ap)), segs=12))
    top = signal_mount(pr, "t3_m0", ap, 8.5)
    sub = []; signal_head(sub, "t3_h0", broken=(0, 2), bent_visor={1: math.radians(-35), 2: math.radians(-20)})
    for s in sub:
        pr.append(s.xf(Matrix.Translation(top) @ Matrix.Rotation(math.radians(9), 4, "Z")))
    top2 = signal_mount(pr, "t3_m1", ap, 13.6)
    c0 = top2 + Vector((0, 0, 0.0))
    cab = [c0 + Vector((0.05 * k, 0.03 * k, -0.35 * k - 0.04 * k * k)) for k in range(6)]
    pr.append(tube("t3_cable", "metal", cab, 0.035, segs=6))
    V["Signal_Smashed"] = (pr, "신호등 — 렌즈 깨지고 차양 휨, 바깥 상자 떨어져 없음")
    # T4 밑동 부러져 쓰러짐: 기둥 +y 쪽으로 누움, 팔은 땅에 납작, 상자는 위 보고 누움
    pr = []; signal_base(pr, "t4", jag=(1.1, 41))
    sub = []
    sub.append(tube("t4_pole", "metal", [Vector((0, 0, 1.25)), Vector((0, 0, SIG_H))], [0.394, 0.30], segs=14, caps=(False, True), jag=("a", 0.25, 42)))
    sub.append(lathe("t4_ptop", "metal", [(0.33, SIG_H), (0.33, SIG_H + 0.08), (0.2, SIG_H + 0.22), (0.0, SIG_H + 0.26)], 14))
    sub.append(box("t4_armplate", "metal", Vector((0.345, 0, ARM_Z)), (0.06, 0.7, 0.9)))
    ap = arm_path()
    sub.append(tube("t4_arm", "metal", ap, arm_radius(len(ap)), segs=12))
    heads = []
    for k, x in enumerate((8.5, 13.6)):
        top = signal_mount(sub, "t4_m%d" % k, ap, x)
        hs = []; signal_head(hs, "t4_h%d" % k, broken=(0, 1) if k == 0 else (2,), bent_visor={0: math.radians(-40), 2: math.radians(-30)}, missing_lens=(1,) if k == 1 else ())
        for s in hs:
            heads.append(s.xf(Matrix.Translation(top)))
    Rx = Matrix.Rotation(math.radians(-90), 4, "X")     # 지역 z → +y, 앞(−y) → +z
    lift = 0.43
    for s in sub:
        s.xf(Matrix.Translation((0, 0.0, lift)) @ Rx)
        # 팔(x > 0.5) 은 땅 쪽으로 휨 (뜨지 않게)
        for v in s.bm.verts:
            if v.co.x > 0.5:
                v.co.z -= 0.25 * min(1.0, (v.co.x - 0.5) / 3.0)
        pr.append(s)
    for s in heads:
        s.xf(Matrix.Translation((0, 0.0, lift)) @ Rx)
        pr.append(s)
    V["Signal_Fallen"] = (pr, "신호등 — 밑동 부러져 쓰러짐, 상자 깨짐")
    return V


def all_variants():
    V = {}
    V.update(sign_variants()); V.update(hydrant_variants()); V.update(signal_variants())
    return V


# ---------------- 물체 만들기 · 겹침 검사 ----------------
def prim_obj(p, name=None):
    me = bpy.data.meshes.new(name or p.name); p.bm.to_mesh(me)
    o = bpy.data.objects.new(name or p.name, me); bpy.context.scene.collection.objects.link(o)
    return o


def merge(prims, name):
    bm = bmesh.new(); uvl = None; me = bpy.data.meshes.new("tmp")
    for p in prims:
        p.bm.to_mesh(me); bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    o = bpy.data.objects.new(name, out); bpy.context.scene.collection.objects.link(o)
    return o


def overlap_report(V):
    """변형 안 조각 쌍 BVH 겹침. 맞닿는 이음(판↔받침↔띠, 주둥이↔몸통 등)도 잡히므로 깊이 대신 쌍 이름을 보고."""
    rep = {}
    for vn, (prims, _) in V.items():
        trees = []
        for p in prims:
            bm = p.bm.copy(); bmesh.ops.triangulate(bm, faces=bm.faces)
            if not bm.verts:
                continue
            co = [v.co.copy() for v in bm.verts]
            lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
            hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
            trees.append((p.name, BVHTree.FromBMesh(bm), lo, hi)); bm.free()
        hits = []
        for i in range(len(trees)):
            for j in range(i + 1, len(trees)):
                a, b = trees[i], trees[j]
                if any(a[3][k] < b[2][k] - 1e-4 or b[3][k] < a[2][k] - 1e-4 for k in range(3)):
                    continue
                n = len(a[1].overlap(b[1]))
                if n:
                    hits.append("%s~%s:%d" % (a[0], b[0], n))
        rep[vn] = hits
    return rep


def build_objects(V):
    obs = []
    for vn, (prims, _) in V.items():
        for kind in ("metal", "kit"):
            ps = [p for p in prims if p.kind == kind]
            if not ps:
                continue
            o = merge(ps, "%s_%s" % (vn, "Metal" if kind == "metal" else "Kit"))
            o["variant"] = vn; o["kind"] = kind
            obs.append(o)
    return obs


def do_export():
    V = all_variants()
    rep = overlap_report(V)
    obs = build_objects(V)
    info = {}
    for o in obs:
        me = o.data
        for poly in me.polygons:
            pass
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        info[o.name] = {"variant": o["variant"], "kind": o["kind"], "desc": V[o["variant"]][1],
                        "bl_center": [round((min(xs) + max(xs)) / 2, 4), round((min(ys) + max(ys)) / 2, 4), round((min(zs) + max(zs)) / 2, 4)],
                        "bl_size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
                        "bl_minz": round(min(zs), 4), "tris": tris, "front_bl": "-y", "arm_bl": "+x"}
        me.materials.append(bpy.data.materials.get("Kit9_Plain") or bpy.data.materials.new("Kit9_Plain"))
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "StreetFurniture_Kit9.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump({"objects": info, "overlaps": rep}, open(OUT + "kit9_mesh.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    per = {}
    for k, v in info.items():
        per[v["variant"]] = per.get(v["variant"], 0) + v["tris"]
    print("EXP", len(obs), "tris", per, "sum", sum(per.values()))
    for vn, h in rep.items():
        print("OVL", vn, len(h), " ".join(h[:40]))


# ---------------- 소화전 타일 굽기 ----------------
def do_tex():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exec(open(r"D:\god\scripts\tex_kit.py", encoding="utf-8").read(), globals())
    m = rust_mat("Hydrant", paint=(0.27, 0.035, 0.022), seed=17.0)
    # tex_kit 기본은 크레인용이라 녹이 많음 → 소화전은 페인트가 더 남게 (벗겨짐 경계 0.64→0.75), 울퉁불퉁 줄임
    for nd in m.node_tree.nodes:
        if nd.type == "MAP_RANGE" and abs(nd.inputs[1].default_value - 0.64) < 1e-4 and abs(nd.inputs[2].default_value - 0.68) < 1e-4:
            nd.inputs[1].default_value, nd.inputs[2].default_value = 0.71, 0.75
        if nd.type == "BUMP":
            nd.inputs["Strength"].default_value = 0.35
    jobs = [("Hydrant", "Color", "Hydrant_Color"), ("Hydrant", "Rough", "Hydrant_Roughness"), ("Hydrant", "Metal", "Hydrant_Metalness"), ("Hydrant", "Normal", "Hydrant_Normal")]
    print("BAKE", bake_jobs(jobs, "furniture", size=512))
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONHOME", "PYTHONPATH")}
    r = subprocess.run(["python", "-E", "D:/god/scripts/street_furniture_atlas.py"], env=env, capture_output=True, text=True)
    print("ATLAS", r.returncode, r.stdout.strip()[-200:], r.stderr.strip()[-500:])


# ---------------- 미리보기 ----------------
def img(nm, color):
    im = bpy.data.images.load(OUT + nm, check_existing=True)
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return im


def kit_mat():
    m = bpy.data.materials.new("PV_Kit"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for fn, sock, c in (("Kit9_Color.png", "Base Color", True), ("Kit9_Roughness.png", "Roughness", False), ("Kit9_Metalness.png", "Metallic", False)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(fn, c); nt.links.new(t.outputs[0], b.inputs[sock])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img("Kit9_Normal.png", False)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def metal_mat(name, tint):
    """미리보기용 철 (실제는 맵 가로등 철 SA × SA.Color). 먼지 낀 칠 + 녹 얼룩."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.56; mr.inputs[2].default_value = 0.66
    nt.links.new(n1.outputs["Fac"], mr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*tint, 1); mx.inputs[7].default_value = (0.20, 0.085, 0.035, 1)
    nt.links.new(mr.outputs[0], mx.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 0.35
    nt.links.new(mx.outputs[2], mul.inputs[6]); nt.links.new(n2.outputs["Fac"], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72; b.inputs["Metallic"].default_value = 0.35
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
    nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def flat_mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m


def slab(name, x0, x1, y0, y1, z0, z1, m):
    p = box(name, "metal", Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), (x1 - x0, y1 - y0, z1 - z0))
    o = prim_obj(p); o.data.materials.append(m); return o


def figure(x, y, z, m):
    parts = [((-0.5, 0, 1.0), (1, 1, 2)), ((0.5, 0, 1.0), (1, 1, 2)), ((0, 0, 3.0), (2, 1, 2)), ((-1.5, 0, 3.0), (1, 1, 2)), ((1.5, 0, 3.0), (1, 1, 2)), ((0, 0, 4.6), (1.2, 1.2, 1.2))]
    for c, s in parts:
        o = prim_obj(box("fig", "metal", Vector((x + c[0], y + c[1], z + c[2])), s)); o.data.materials.append(m)


def lamp_proxy(x, y, z, m):
    """맵 가로등 대용 (높이 19.3, 팔 5.7)."""
    p = tube("lamp", "metal", [Vector((x, y, z)), Vector((x, y, z + 18.6))], [0.32, 0.2], segs=12)
    o = prim_obj(p); o.data.materials.append(m)
    p = tube("lampa", "metal", [Vector((x, y, z + 18.4)), Vector((x, y - 2.5, z + 19.2)), Vector((x, y - 5.2, z + 19.0))], 0.12, segs=8)
    o = prim_obj(p); o.data.materials.append(m)
    o = prim_obj(box("lamph", "metal", Vector((x, y - 5.2, z + 18.8)), (0.7, 1.4, 0.4))); o.data.materials.append(m)


def place(V, vn, loc, yaw, mats):
    out = []
    for kind in ("metal", "kit"):
        ps = [p for p in V[vn][0] if p.kind == kind]
        if not ps:
            continue
        o = merge(ps, vn + "_" + kind)
        o.data.materials.append(mats[kind] if kind == "kit" else mats[vn.split("_")[0]])
        o.location = loc; o.rotation_euler = (0, 0, yaw); out.append(o)
    return out


def do_prev():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V = all_variants()
    sc = bpy.context.scene
    kit = kit_mat()
    mats = {"kit": kit, "Sign": metal_mat("PV_Galv", (0.42, 0.42, 0.40)), "Signal": metal_mat("PV_SigM", (0.10, 0.10, 0.085)),
            "Hydrant": kit}
    lampm = metal_mat("PV_Lamp", (0.19, 0.165, 0.11))
    road = flat_mat("PV_Road", (0.05, 0.05, 0.055)); side = flat_mat("PV_Side", (0.33, 0.31, 0.28)); curb = flat_mat("PV_Curb", (0.42, 0.41, 0.38))
    figm = flat_mat("PV_Fig", (0.55, 0.42, 0.30), 0.6)
    SZ = 0.5          # 보도 윗면 (차도 0)
    # 거리: 차도 y < −1, 연석 −1..0, 보도 0..10, x −12..110
    slab("road", -14, 112, -32, -1, -0.5, 0.0, road)
    slab("curb", -14, 112, -1, 0, -0.5, SZ + 0.1 - 0.1, curb)
    slab("side", -14, 112, 0, 12, -0.5, SZ, side)
    # 표지판 줄 (보도, 앞 = 차도 −y)
    xs = {"Sign_Stop": 0, "Sign_Speed_Bent": 7, "Sign_NoPark_Hang": 13, "Sign_Bus": 19, "Sign_OneWay_Fallen": 24}
    for vn, x in xs.items():
        place(V, vn, (x, 1.4, SZ), 0.0, mats)
    hx = {"Hydrant": 38, "Hydrant_CapOff": 42, "Hydrant_Broken": 46}
    for vn, x in hx.items():
        place(V, vn, (x, 1.6, SZ), 0.0, mats)
    # 신호등: 팔이 차도 쪽 (지역 +x → −y), 렌즈 앞은 −x
    tx = {"Signal": 56, "Signal_Droop": 70, "Signal_Smashed": 84, "Signal_Fallen": 98}
    for vn, x in tx.items():
        if vn == "Signal_Fallen":
            place(V, vn, (x, 1.2, SZ), math.radians(-90), mats)
        else:
            place(V, vn, (x, 1.0, SZ), math.radians(-90), mats)
    lamp_proxy(35.5, 0.8, SZ, lampm); lamp_proxy(63, 0.8, SZ, lampm)
    figure(3.5, 3.5, SZ, figm); figure(40, 3.5, SZ, figm); figure(60, 4, SZ, figm)
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.2; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(48), 0, math.radians(-35))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.55, 0.6, 0.66, 1); bg.inputs[1].default_value = 0.7
    cam = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"

    def shot(fn, loc, look, lens=28):
        co.location = loc; d = Vector(look) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.lens = lens
        sc.render.filepath = OUT + fn; bpy.ops.render.render(write_still=True); print("PREV", fn)
    shot("prev9_signs.png", (14, -25, 8.0), (16, 2, 4.5), 24)
    shot("prev9_hydrants.png", (42, -7.5, 3.6), (42, 1.8, 1.0), 32)
    shot("prev9_signals.png", (52, -42, 9.0), (80, -4, 8.5), 22)
    shot("prev9_eye.png", (24, -14, 5.0), (52, 2, 6.0), 24)
    shot("prev9_close_stop.png", (2.2, -5.0, 9.8), (0, 1.4, 10.0), 40)
    shot("prev9_close_hydrant.png", (43.6, -2.2, 2.6), (42, 1.6, 1.5), 40)
    shot("prev9_close_signal.png", (64, -11, 10), (70, -7.5, 13.0), 30)
    shot("prev9_close_fallen.png", (36.5, -4.0, 3.6), (32.5, 1.5, 0.4), 32)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "tex"):
        do_tex()
    if a[0] in ("all", "export"):
        bpy.ops.wm.read_factory_settings(use_empty=True); do_export()
    if a[0] in ("all", "prev"):
        do_prev()
