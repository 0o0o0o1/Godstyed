# 고철 무기 부품 도구 (Blender 5.x 백그라운드). 단위 = 스터드. 칼 축 = +Z, 날 쪽 = -Y, 두께 = X, 원점 = 손잡이 파트 가운데.
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix, noise
PI = math.pi
OBJ = []                                        # (object, 재질 이름, 묶음 이름)
GROUP = ['Hilt']


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); OBJ.clear()


def finish(bm, mat, ang=38, name='p'):
    if not bm.loops.layers.uv.get('UVMap'): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(ang)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    OBJ.append([o, mat, GROUP[0]]); return o


def xform(o, M): o.data.transform(M); return o


def plate(outer, x, t, mat, holes=(), bev=.012, ang=38, seg=1, M=None):   # (y,z) 외곽을 두께 t 판으로. 가장자리를 깎고 구멍도 냄. x = 판 가운데
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; bev = min(bev, t * .45); cu.extrude = t / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = seg - 1; cu.offset = -bev
    for ring in (outer, *holes):
        s = cu.splines.new('POLY'); s.points.add(len(ring) - 1); s.use_cyclic_u = True
        for p, (a, b) in zip(s.points, ring): p.co = (a, b, 0, 1)
    o = bpy.data.objects.new('c', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.transform(Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    if M: bm.transform(M)
    return finish(bm, mat, ang)


def circ(y, z, r, n=14, a0=0): return [(y + r * math.cos(a0 + 2 * PI * i / n), z + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]
def rrect(y0, y1, z0, z1, r, n=3):
    P = []
    for cy, cz, a in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)):
        for i in range(n + 1): t = math.radians(a + 90 * i / n); P.append((cy + r * math.cos(t), cz + r * math.sin(t)))
    return P


def frames(P, closed=False, up=None):
    n = len(P); T = [((P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i > 0 else P[i])).normalized() for i in range(n)]
    u = V(up) if up else (V((0, 0, 1)) if abs(T[0].z) < .9 else V((1, 0, 0))); N = (u - T[0] * u.dot(T[0])).normalized(); F = []
    for i in range(n):
        if i: N = (N - T[i] * N.dot(T[i])).normalized()
        F.append((P[i], N.copy(), T[i].cross(N), T[i]))
    return F


def gridfaces(bm, R, L, closed=False):                    # 고리들을 면으로 잇고 펼친 UV(스터드 단위)를 바로 넣음
    uv = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); m = len(R); seg = len(R[0]); W = sum(sum((r[k].co - r[k - 1].co).length for k in range(seg)) for r in R) / m
    for i in range(m if closed else m - 1):
        for k in range(seg):
            f = bm.faces.new((R[i][k], R[i][(k + 1) % seg], R[(i + 1) % m][(k + 1) % seg], R[(i + 1) % m][k]))
            for lp, (a, b) in zip(f.loops, ((k, L[i]), (k + 1, L[i]), (k + 1, L[i + 1]), (k, L[i + 1]))): lp[uv].uv = (a / seg * W, b)


def capuv(bm, f):
    uv = bm.loops.layers.uv['UVMap']; f.normal_update(); q = f.normal.to_track_quat('Z', 'Y').inverted(); c = f.calc_center_median()
    for lp in f.loops: a = q @ (lp.vert.co - c); lp[uv].uv = (a.x + 50, a.y + 50)


def tube(P, r, mat, seg=10, closed=False, cap=True, flat=1.0, up=None, ang=50, inner=None):   # r = 수 또는 r(i, 각) ; flat = N 쪽 비율
    P = [V(p) for p in P]; F = frames(P, closed, up); bm = bmesh.new(); fr = r if callable(r) else (lambda i, a: r); R = []
    for i, (p, n, b, t) in enumerate(F): R.append([bm.verts.new(p + (n * math.cos(a) * flat + b * math.sin(a)) * fr(i, a)) for a in (2 * PI * k / seg for k in range(seg))])
    m = len(R); L = [0.]
    for i in range(1, m + 1): L.append(L[-1] + (P[i % m] - P[i - 1]).length)
    gridfaces(bm, R, L, closed)
    if cap and not closed: capuv(bm, bm.faces.new(R[0][::-1])); capuv(bm, bm.faces.new(R[-1]))
    return finish(bm, mat, ang)


def lathe(prof, mat, M=None, seg=16, ang=38, cap0=True):            # prof = [(r, h)…] 축 = +Z
    bm = bmesh.new(); R = []
    for r, h in prof: R.append([bm.verts.new((r * math.cos(2 * PI * k / seg), r * math.sin(2 * PI * k / seg), h)) for k in range(seg)] if r > 1e-6 else [bm.verts.new((0, 0, h))])
    for a, b in zip(R, R[1:]):
        for k in range(seg):
            q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]; q = list(dict.fromkeys(q))
            if len(q) > 2: bm.faces.new(q)
    for r in ((R[0][::-1], R[-1]) if cap0 else (R[-1],)):
        if len(r) > 2: bm.faces.new(r)
    if M: bm.transform(M)
    return finish(bm, mat, ang)


def at(p, axis=(0, 0, 1), roll=0):                          # 로컬 +Z 를 axis 로
    q = V(axis).normalized().to_track_quat('Z', 'Y'); return Matrix.Translation(V(p)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')


def bolt(p, axis, r=.055, h=.045, mat='bolt', washer=True, roll=None):   # 육각 머리 볼트 + 와셔
    roll = random.uniform(0, PI) if roll is None else roll; w = .012 if washer else 0
    if washer: lathe([(r * 1.45, 0), (r * 1.40, w)], 'steel_dark', at(p, axis), 10, cap0=False)
    lathe([(r, w), (r, w + h * .78), (r * .82, w + h)], mat, at(p, axis, roll), 6, 25, cap0=False)


def nut(p, axis, r, h, mat='steel_dark', bore=.5, seg=6): lathe([(r * .86, 0), (r, h * .16), (r, h * .84), (r * .86, h), (r * bore, h), (r * bore, h * .7)], mat, at(p, axis), seg, 25)


def bead(P, r, mat='weld', seg=5, step=.06, seed=1):        # 용접 비드: 물고기 비늘처럼 겹친 줄
    P = [V(p) for p in P]; L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = max(6, int(L[-1] / step * 2)); Q = []
    for i in range(n + 1):
        d = L[-1] * i / n; k = max(j for j in range(len(P) - 1) if L[j] <= d + 1e-9); Q.append(P[k].lerp(P[k + 1], (d - L[k]) / max(L[k + 1] - L[k], 1e-9)))
    rnd = random.Random(seed); J = [rnd.uniform(.8, 1.2) for _ in range(n // 4 + 2)]
    return tube(Q, lambda i, a: r * J[i // 4] * (.74 if i % 2 else 1.06) * (.55 if i in (0, n) else 1), mat, seg, ang=70)


def wrap(z0, z1, rx, ry, mat, pitch=.13, ridge=.022, seg=14, per=4, seed=0, rough=.006, dirn=1):   # 끈·천을 비스듬히 겹쳐 감은 손잡이
    n = max(6, int((z1 - z0) / pitch * per)); bm = bmesh.new(); R = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n; q = []
        for k in range(seg):
            a = 2 * PI * k / seg; ph = ((z - z0) / pitch + dirn * k / seg + seed * .37) % 1; e = ridge * (1 - ph) ** .7 if ph > .08 else ridge * ph / .08
            e += rough * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, z * 9 + seed))) * 2; tp = .5 if i in (0, n) else 1; q.append(bm.verts.new(((rx + e * tp) * math.cos(a), (ry + e * tp) * math.sin(a), z)))
        R.append(q)
    gridfaces(bm, R, [(z1 - z0) * i / n for i in range(n + 1)]); return finish(bm, mat, 60)


def band(z, h, rx, ry, mat, seg=14, t=.012, tilt=0):       # 얇은 띠 (테이프·호스 클램프)
    P = [(rx, -h / 2), (rx + t, -h / 2 + .006), (rx + t, h / 2 - .006), (rx, h / 2)]; bm = bmesh.new(); R = []
    for r, dz in P: R.append([bm.verts.new((r * math.cos(a), (r + ry - rx) * math.sin(a), z + dz + tilt * math.sin(a))) for a in (2 * PI * k / seg for k in range(seg))])
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    return finish(bm, mat, 40)


def clamp(z, rx, ry, w=.075):                               # 호스 클램프: 띠 + 나사 몸통
    band(z, w, rx, ry, 'steel_zinc', t=.014); y = ry + .035
    plate(rrect(y - .035, y + .035, z - .045, z + .045, .012), 0, .13, 'steel_zinc', bev=.01); lathe([(.026, 0), (.026, .03), (.02, .036), (0, .036)], 'bolt', at((.065, y, z), (1, 0, 0)), 8)


def ribbon(P, w, mat, t=.012, up=(1, 0, 0), jag=.03, seed=3):   # 천·끈 꼬리
    P = [V(p) for p in P]; F = frames(P, up=up); bm = bmesh.new(); rnd = random.Random(seed); R = []; n = len(P)
    for i, (p, u, b, tt) in enumerate(F):
        ww = w * (1 - .25 * i / n) / 2; a = b * (ww + rnd.uniform(-jag, jag) * .3); c = b * (ww + rnd.uniform(-jag, jag) * .3); R.append([bm.verts.new(q) for q in (p - a + u * t / 2, p + c + u * t / 2, p + c - u * t / 2, p - a - u * t / 2)])
    for a, b in zip(R, R[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return finish(bm, mat, 60)


def loop(hx, hy, z, n=48, r=.05, tilt=0, ph=0):               # 칼 단면을 감는 둥근 네모 고리 (x,y), tilt = y 따라 z 기울기
    P = []; r = min(r, hx * .98); per = [(hx, -hy + r, hx, hy - r), None, (hx - r, hy, -hx + r, hy), None, (-hx, hy - r, -hx, -hy + r), None, (-hx + r, -hy, hx - r, -hy), None]; Q = []
    C = [(hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)]
    for cx, cy, a in C:
        for i in range(5): t = math.radians(a + 22.5 * i); Q.append(V((cx + r * math.cos(t), cy + r * math.sin(t), 0)))
    return resample(Q + [Q[0]], n)[:-1] if not tilt else [V((p.x, p.y, z + tilt * p.y)) for p in resample(Q + [Q[0]], n)[:-1]]


def resample(P, n):
    P = [V(p) for p in P]; L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    out = []; k = 0
    for i in range(n + 1):
        d = L[-1] * i / n
        while k < len(P) - 2 and L[k + 1] < d: k += 1
        out.append(P[k].lerp(P[k + 1], min(1, (d - L[k]) / max(L[k + 1] - L[k], 1e-9))))
    return out


def length(P): return sum((V(b) - V(a)).length for a, b in zip(P, P[1:]))


def lobes(p, r, waist=.72, n=3):                                # 체인 옆판 모양: 두 동그라미 + 잘록한 허리 (길이 축 = 첫 좌표)
    Q = [(p / 2 + r * math.cos(t), r * math.sin(t)) for t in (math.radians(-65 + 130 * i / n) for i in range(n + 1))] + [(0, r * waist)]
    Q += [(-p / 2 + r * math.cos(t), r * math.sin(t)) for t in (math.radians(115 + 130 * i / n) for i in range(n + 1))] + [(0, -r * waist)]; return Q


def rollerchain(P, pitch=.17, w=.10, r=.06, mat='chain', axis=None):     # 오토바이 체인. axis(i, p, t) → 핀 방향
    P = resample(P, max(2, round(length(P) / pitch))); n = len(P) - 1
    for i in range(n):
        a, b = P[i], P[i + 1]; t = (b - a).normalized(); ax = V(axis(i, (a + b) / 2, t)) if axis else V((0, 0, 1)); ax = (ax - t * ax.dot(t)).normalized(); s = ax.cross(t); M = Matrix.Translation((a + b) / 2) @ Matrix((t, s, ax)).transposed().to_4x4()
        off = w / 2 if i % 2 else w / 2 - .02; L = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))    # plate 좌표(x=두께,y,z) → (길이, 폭, 축)
        for q in (1, -1): plate(lobes((b - a).length, r), q * off, .022, mat, bev=0, M=M @ L)
        lathe([(r * .62, -w / 2 - .012), (r * .62, w / 2 + .012)], mat, Matrix.Translation(a) @ Matrix((t, s, ax)).transposed().to_4x4(), 6)


def barbed(P, r=.013, gap=.27, mat='wire', seed=5):              # 두 가닥 꼰 철조망 + 가시
    P = resample(P, max(8, int(length(P) / .055))); F = frames(P); rnd = random.Random(seed)
    for h in (0, PI): tube([p + (n * math.cos(i * 1.1 + h) + b * math.sin(i * 1.1 + h)) * r * .9 for i, (p, n, b, t) in enumerate(F)], r, mat, 3, ang=180)
    k = int(gap / .055)
    for i in range(k // 2, len(F) - 2, k):
        p, n, b, t = F[i]; a0 = rnd.uniform(0, PI)
        for j in range(4):
            a = a0 + j * PI / 2 + rnd.uniform(-.3, .3); d = (n * math.cos(a) + b * math.sin(a) + t * rnd.uniform(-.35, .35)).normalized(); q = p + t * (.018 * (j % 2 * 2 - 1)); tube([q, q + d * .12], lambda i, _: (r * .95, r * .15)[i], mat, 3, ang=180, cap=False)
        tube([p + t * (x * .012) + (n * math.cos(x * 1.6) + b * math.sin(x * 1.6)) * r * 2.1 for x in (-4, -2.6, -1.3, 0, 1.3, 2.6, 4)], r * .9, mat, 3, ang=180)


def fang(P, r0, mat='bone', seg=8, ridge=.05, flat=.8):          # 휘어 뾰족해지는 이빨·발톱
    P = resample(P, 10); n = len(P) - 1; return tube(P, lambda i, a: r0 * ((1 - i / n) ** .72 * (1 + ridge * math.sin(a * 3)) + .02) * (.86 if i == 0 else 1), mat, seg, flat=flat, ang=70)


def bez(p0, p1, p2, p3=None, n=16):
    p0, p1, p2 = V(p0), V(p1), V(p2)
    if p3 is None: return [(p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t) for t in (i / n for i in range(n + 1))]
    p3 = V(p3); return [(p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3) for t in (i / n for i in range(n + 1))]


def blade(out, t, cuts, mats, chips=(), bev=.01, holes=()):                 # out = 볼록한 (y,z) 외곽, cuts = [(외곽 변 번호, 날 폭)] 그 변을 양쪽에서 비스듬히 갊. mats = (면, 날)
    bm = bmesh.new(); A = [bm.verts.new((-t / 2, y, z)) for y, z in out]; B = [bm.verts.new((t / 2, y, z)) for y, z in out]; n = len(out); bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); c = V((0, sum(y for y, z in out) / n, sum(z for y, z in out) / n)); lay = bm.faces.layers.int.new('edge')
    for i, w in cuts:
        p, q = V((0, *out[i])), V((0, *out[(i + 1) % n])); d = (q - p).normalized(); inn = V((1, 0, 0)).cross(d).normalized()
        if inn.dot(c - p) < 0: inn = -inn
        for s in (1, -1):
            a = p + V((s * .006, 0, 0)); m = p + inn * w + V((s * t / 2, 0, 0)); no = d.cross(m - a).normalized()
            if no.x * s < 0: no = -no
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=a, plane_no=no, clear_outer=True, dist=1e-6); es = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
            for f in bmesh.ops.holes_fill(bm, edges=es, sides=0)['faces']: f[lay] = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('blade'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('blade', me); bpy.context.scene.collection.objects.link(o)
    for ch in chips:                                             # 이 빠진 자국: (y, z, 크기, 각)
        y, z, s, a = ch; rnd = random.Random(int(z * 1000)); k = 6; bm = bmesh.new(); pts = [(y + s * rnd.uniform(.7, 1.15) * math.cos(a + 2 * PI * j / k) * .8, z + s * rnd.uniform(.7, 1.2) * math.sin(a + 2 * PI * j / k)) for j in range(k)]
        A = [bm.verts.new((-.3, u, v + s * .25)) for u, v in pts]; B = [bm.verts.new((.3, u, v - s * .25)) for u, v in pts]; bm.faces.new(A[::-1]); bm.faces.new(B); [bm.faces.new((A[j], A[(j + 1) % k], B[(j + 1) % k], B[j])) for j in range(k)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m2 = bpy.data.meshes.new('ch'); bm.to_mesh(m2); bm.free(); co = bpy.data.objects.new('ch', m2); bpy.context.scene.collection.objects.link(co); md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = co; md.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; bpy.data.objects.remove(co)
    for poly, x0, x1 in holes:                                   # 뚫린 구멍·파낸 홈: (y,z) 다각형을 x0~x1 두께로 뺌
        bm = bmesh.new(); A = [bm.verts.new((x0, *q)) for q in poly]; B = [bm.verts.new((x1, *q)) for q in poly]; k = len(poly); bm.faces.new(A[::-1]); bm.faces.new(B); [bm.faces.new((A[j], A[(j + 1) % k], B[(j + 1) % k], B[j])) for j in range(k)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m2 = bpy.data.meshes.new('ch'); bm.to_mesh(m2); bm.free(); co = bpy.data.objects.new('ch', m2); bpy.context.scene.collection.objects.link(co); md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = co; md.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; bpy.data.objects.remove(co)
    bm = bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o); lay = bm.faces.layers.int.get('edge'); bmesh.ops.triangulate(bm, faces=bm.faces)
    E = [f for f in bm.faces if (f[lay] if lay else abs(f.normal.x) < .995 and abs(f.normal.x) > .3)]; b2 = bm.copy(); ei = {f.index for f in E}; bm.faces.index_update()
    ei = {f.index for f in E}; b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in ei], context='FACES'); bmesh.ops.delete(bm, geom=E, context='FACES')
    r = []
    for b, m in ((bm, mats[0]), (b2, mats[1])):
        for f in b.faces: f.smooth = True
        for e in b.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(12)
        me = bpy.data.meshes.new('blade'); b.to_mesh(me); b.free(); q = bpy.data.objects.new('blade', me); bpy.context.scene.collection.objects.link(q); OBJ.append([q, m, GROUP[0]]); r.append(q)
    return r


def tris(): return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o, *_ in OBJ)


def hidden(ob, reach=2.5, k=26):                              # 어디서도 안 보이는 면(속에 묻힌 면) 지우기
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); bv = BVHTree.FromBMesh(bm); D = []; g = PI * (3 - 5 ** .5)
    for i in range(k * 2): z = 1 - 2 * (i + .5) / (k * 2); r = (1 - z * z) ** .5; D.append(V((r * math.cos(g * i), r * math.sin(g * i), z)))
    kill = []
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal; dd = [d for d in D if d.dot(n) > .08]; S = [c] + [c.lerp(v.co, .86) for v in f.verts] + [c.lerp((f.verts[i].co + f.verts[i - 1].co) / 2, .9) for i in range(len(f.verts))]
        if not any(bv.ray_cast(q + n * .0015, d, reach)[0] is None for q in S for d in dd): kill.append(f)
    k0 = len(bm.faces); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(ob.data); bm.free(); return len(kill), k0


def flatbar(P, w, t, mat, up=(0, 1, 0)):                       # 구부린 납작 쇠 (폭 = X)
    P = [V(p) for p in P]; F = frames(P, up=up); bm = bmesh.new(); R = []; c = t * .3
    for p, u, b, tt in F: R.append([bm.verts.new(p + b * x + u * y) for x, y in ((-w / 2 + c, -t / 2), (w / 2 - c, -t / 2), (w / 2, -t / 2 + c), (w / 2, t / 2 - c), (w / 2 - c, t / 2), (-w / 2 + c, t / 2), (-w / 2, t / 2 - c), (-w / 2, -t / 2 + c))])
    for a, b in zip(R, R[1:]):
        for k in range(8): bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return finish(bm, mat, 30)


def through(y, z, x0, r=.045, h=.036, mat='bolt', tipmat='bolt'):     # 관통 볼트: +X 머리, -X 너트 + 나사 끝
    bolt((x0, y, z), (1, 0, 0), r, h, mat); lathe([(r, 0), (r, h * .72), (r * .84, h * .9)], tipmat, at((-x0, y, z), (-1, 0, 0), y * 9 + z * 7), 6, 25, cap0=False); lathe([(r * .52, h * .9), (r * .48, h * 1.5)], tipmat, at((-x0, y, z), (-1, 0, 0)), 6, cap0=False)


def rivet(y, z, x0, r=.05, h=.022, mat='bolt'):
    for s in (1, -1): lathe([(r, 0), (r * .86, h * .6), (r * .45, h)], mat, at((s * x0, y, z), (s, 0, 0)), 9, 60, cap0=False)


def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def sblade(E, S, t, bw, mats, ts=None, ful=None, n=36, e0=.006, nick=0., nn=0, seed=1, M=None, tip=.22, sbw=None, must=()):   # 굽은 칼날: E = 날 곡선, S = 칼등 곡선 [(y,z)…]. bw = 날 폭 (수 또는 u→수), ts = u→칼등 두께 비율, ful = (시작, 끝, 깊이, u0, u1) 혈조
    E = resample([(0, *p) for p in E], 600); S = resample([(0, *p) for p in S], 600); rnd = random.Random(seed); U = [i / n for i in range(n + 1)]; U = [u for u in U if all(abs(u - q) > .3 / n for q in must)] + list(must); ND = {}      # 이 빠진 자국은 좁은 V 자로 따로 끼움 (nn 개, 깊이 nick)
    for k in range(nn):
        u0 = .07 + .80 * (k + rnd.uniform(.1, .9)) / nn; w = nick * rnd.uniform(.5, 1.) / length(E); U = [u for u in U if abs(u - u0) > w * 1.8 or u in (0, 1)] + [u0 - w * 1.2, u0, u0 + w * .8]; ND[u0] = nick * rnd.uniform(.35, 1.)
    U.sort(); n = len(U) - 1; E, S = ([X[min(599, int(u * 600))].lerp(X[min(599, int(u * 600)) + 1], u * 600 - min(599, int(u * 600))) for u in U] for X in (E, S)); fb = bw if callable(bw) else (lambda u: bw); ts = ts or (lambda u: .8); C = []
    for i, (e, s) in enumerate(zip(E, S)):
        u = U[i]; d = s - e; L = d.length; k = min(1, L / tip) ** .8 if L > 1e-6 else 0
        dn = ND.get(u, 0); b = min(.72, fb(u) / max(L, 1e-6)); fe = min(b * .8, dn / max(L, 1e-6)); h = t / 2 * k; col = [(fe, max(min(e0, h), h * fe / b) if L > 1e-6 else 0), (b, h)]
        if ful: a = smooth((u - ful[3]) / .05) * smooth((ful[4] - u) / .05); f0, f1 = max(ful[0], b + .03), max(ful[1], b + .1); w = (f1 - f0) * .22; col += [(f0, h), (f0 + w, h - ful[2] * a * k), (f1 - w, h - ful[2] * a * k), (f1, h)]
        g = 1 - (min(.12, .03 / max(L, .03)) if not sbw else min(.26, sbw(u) / max(L, .03))); col += [(g, h), (1, h * ts(u))]; C.append([(e + d * f, x) for f, x in col])
    out = []; nc = len(C[0])
    for lo, hi, mat, ang in ((0, 2, mats[1], 14), (1, nc, mats[0], 22)):
        bm = bmesh.new(); G = {sg: [[bm.verts.new((p.x + sg * x, p.y, p.z)) for p, x in c[lo:hi]] for c in C] for sg in (1, -1)}; m = hi - lo
        def q(*v):
            try: bm.faces.new(v)
            except ValueError: pass
        for sg in (1, -1):
            for a, b in zip(G[sg], G[sg][1:]):
                for j in range(m - 1): q(a[j], a[j + 1], b[j + 1], b[j])
        j = 0 if lo == 0 else m - 1
        for i in range(n): q(G[1][i][j], G[1][i + 1][j], G[-1][i + 1][j], G[-1][i][j])
        q(*G[1][0], *G[-1][0][::-1])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
        c0 = V((0, 0, 0)); [c0.__iadd__(v.co) for v in bm.verts]; c0 /= len(bm.verts)
        for f in bm.faces:                                       # 바깥 방향: 옆면은 x 부호, 나머지는 가운데 기준
            f.normal_update(); fc = f.calc_center_median(); s = f.normal.x * fc.x if abs(f.normal.x) > .15 and abs(fc.x) > 1e-4 else f.normal.dot(fc - c0)
            if s < 0: f.normal_flip()
        for f in bm.faces: f.smooth = True
        bm.normal_update()
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(ang)
        if M: bm.transform(M)
        me = bpy.data.meshes.new('blade'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('blade', me); bpy.context.scene.collection.objects.link(o); OBJ.append([o, mat, GROUP[0]]); out.append(o)
    return out


def sawchain(path, p, tooth='edge_clean'):                      # 전기톱 날: 옆판 + 갈고리 날(좌우 번갈아) + 구동 이
    Q = resample(path, round(length(path) / p)); CUT = [(-.064, .0), (-.058, .115), (-.030, .136), (.058, .112), (.064, .086), (.018, .060), (.012, .0)]
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; t = (b - a).normalized(); nn = V((0, -t.z, t.y)); M = Matrix.Translation((a + b) / 2) @ Matrix(((1, 0, 0), t, nn)).transposed().to_4x4()
        if i % 2 == 0:
            for q in (1, -1): plate(lobes(p, .038, .8, 2), q * .034, .018, 'sawchain', bev=0, M=M)
            plate(CUT, .016 if i % 4 else -.016, .052, tooth, bev=0, M=M)
        else: plate([(-.068, -.03), (-.062, .036), (.01, .040), (.050, .076), (.068, .030), (.062, -.03)], 0, .046, 'sawchain', bev=0, M=M)
        lathe([(.017, -.050), (.017, .050)], 'sawchain', Matrix.Translation(a) @ Matrix.Rotation(PI / 2, 4, 'Y'), 5)


def coil(cx, cy, z, rx, ry, mat='cord', r=.021, k=3, dz=.042, tl=0., n=14):      # 끈 감기 (z 축 둘레)
    for j in range(k): tube([V((cx + rx * math.cos(a), cy + ry * math.sin(a), z + j * dz + tl * math.sin(a))) for a in (2 * PI * i / n for i in range(n))], r, mat, 4, closed=True, ang=180)


def crosscord(z0, z1, rx, ry, turns=2.1, r=.0135, mat='cord'):
    n = int(turns * 11)
    for q in (1, -1): tube([((rx + .004 * math.sin(a * 2)) * math.cos(q * a), ry * math.sin(q * a), z0 + (z1 - z0) * i / n) for i, a in ((i, 2 * PI * turns * i / n) for i in range(n + 1))], r, mat, 4, ang=180)


def dogtag(p, n=12):
    p = V(p); q = p + V((.03, .10, -.38)); bc = bez(p, p + V((.05, .13, -.12)), q, n=n)
    for c in bc: lathe([(0, -.018), (.016, 0), (0, .018)], 'steel_zinc', Matrix.Translation(c), 5, 180)
    for dx, r in ((0, .10), (.035, -.22)): M = Matrix.Translation(q + V((dx, 0, 0))) @ Matrix.Rotation(r, 4, 'X'); plate(rrect(-.075, .075, -.30, .012, .06, 2), 0, .016, 'steel_zinc', [circ(0, -.02, .013, 5)], 0, M=M); plate(rrect(-.055, .055, -.255, -.055, .03, 1), 0, .021, 'steel_zinc', bev=0, M=M)


def gear(y, z, R0, R1, nT, x, t, mat, holes=6, hr=.092, hd=.335, th=2):
    G = [(y + r * math.cos(a), z + r * math.sin(a)) for i in range(nT) for r, a in ((r, 2 * PI * (i + d) / nT) for d, r in ((-.29, R0), (-.13, R1), (.13, R1), (.29, R0)))]
    plate(G, x, t, mat, [circ(y + hd * math.cos(a), z + hd * math.sin(a), hr, 9) for a in (PI / holes + i * 2 * PI / holes for i in range(holes))], bev=.009)
