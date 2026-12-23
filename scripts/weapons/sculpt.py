# 조각 도구 (2026-12-23 사용자: "진짜 너무 별로야 인터넷 참고해서 만들어"): 판을 따로 붙이는 대신, 뿌리·갈기·칼몸을 한 덩어리로 녹여 붙여 조각처럼 만든다.  one_kit.py 다음에 exec
#   단위 = 픽셀 (100 = 1). 점은 (앞뒤 x, 옆 y, 아래로 잰 높이 h) 또는 (옆, 높이).   root() 줄기 · fuse() 녹여 붙이기 · relief() 외곽선에서 부풀린 조각판
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
R1 = random.Random(7)


def nz(x, y, zz=0., k=1.): return noise.noise(V((x * k, y * k, zz)))      # -1..1 안팎의 매끈한 잡음
def ridged(x, y, s=0.): return 1 - abs(nz(x, y, s)) * 2.2
def lerp(T, y):                                                     # 표 [(높이, 값…)] 에서 매끈하게 읽기
    for a, b in zip(T, T[1:]):
        if y <= b[0]: u = max(0, (y - a[0]) / (b[0] - a[0])); u = u * u * (3 - 2 * u) * .5 + u * .5; return a[1] + (b[1] - a[1]) * u
    return T[-1][1]
def P3(p): return V((p[0] / 100, p[1] / 100, (1132 - p[2]) / 100))
def mesh_(bm, mat, ang=60, name='s'):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(ang)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); K.OBJ.append([o, mat, K.GROUP[0]]); return o
def root(P, r, mat='e_char', seg=8, n=None, tip=(1., 0.), rough=.16, seed=0, flat=1., pw=.8):      # 울퉁불퉁한 줄기. r = 굵기(px) 또는 r(u); tip = (처음, 끝) 굵기 비율
    Q = [V(p) for p in cr([tuple(p) for p in P], 8)]; L = sum((b - a).length for a, b in zip(Q, Q[1:])); n = n or max(6, int(L / 7)); Q = resample(Q, n); f = r if callable(r) else (lambda u: r); W = [P3(q) for q in Q]
    def rad_(i, a): u = i / n; k = f(u) * (tip[0] + (1 - tip[0]) * min(1, u * 3.) ** pw) * (tip[1] + (1 - tip[1]) * min(1, (1 - u) * 2.2) ** pw); return max(.0035, k / 100 * (1 + rough * nz(u * L * .035 + seed * 9.7, a * .8, seed * 3.1)))
    return tube(W, rad_, mat, seg, flat=flat, ang=70)
def fuse(objs, vox=.020, mat=None, it=3, fib=0., fk=(.10, .010), target=None):      # 겹친 줄기들을 한 덩어리로 녹여 붙이고 매끈하게, fib = 결을 따라 파인 홈 깊이(px)
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data)
    mat = mat or next(q[1] for q in K.OBJ if q[0] is objs[0]); K.OBJ[:] = [q for q in K.OBJ if q[0] not in objs]
    for o in objs: bpy.data.objects.remove(o)
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox
    if it: s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = it
    if target: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 1.
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me2); bpy.data.meshes.remove(me2)
    if fib:
        bm.normal_update()
        for v in bm.verts: c = v.co; v.co = c + v.normal * fib / 100 * (ridged((c.y + c.x * .6) * 100 * fk[0], c.z * 100 * fk[1], c.x * 2.) - .55)
    return mesh_(bm, mat, 75)
def inside(P, Q):                                                   # P 안에 있는 Q 점들 + 외곽까지 거리
    P = np.asarray(P, float); Q = np.asarray(Q, float); A, B = P, np.roll(P, -1, 0); ins = np.zeros(len(Q), bool); D = np.full(len(Q), 1e9)
    for a, b in zip(A, B):
        c = (a[1] > Q[:, 1]) != (b[1] > Q[:, 1]); t = np.where(c, (b[0] - a[0]) * (Q[:, 1] - a[1]) / ((b[1] - a[1]) or 1e-9) + a[0], -1e9); ins ^= c & (Q[:, 0] < t); d = b - a; u = np.clip(((Q - a) @ d) / max(1e-9, d @ d), 0, 1); D = np.minimum(D, np.hypot(*(Q - a - u[:, None] * d).T))
    return ins, D
def dense(P, s):
    o = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, round(math.dist(a, b) / s)); o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return o
def relief(out, hf, mat, res=4., holes=(), rim=0., x0=0., ang=60, seed=1, ky=1.6, rings=()):      # 외곽 (옆, 높이) 안을 채운 앞뒤 대칭 조각판. hf(옆, 높이, 가장자리까지 거리) = 반 두께(px). holes = 뚫린 곳, rim = 가장자리 반 두께
    rg = np.random.default_rng(seed); O = dense(out, res); H = [dense(h, res) for h in holes]; A = np.asarray(O); x0_, y0_ = A.min(0); x1_, y1_ = A.max(0); gx, gy = np.meshgrid(np.arange(x0_, x1_, res), np.arange(y0_, y1_, res * ky)); G_2 = np.stack([gx.ravel(), gy.ravel()], 1) + rg.uniform(-.28, .28, (gx.size, 2)) * res; G_2[:, 0] += (np.arange(gx.size) // gx.shape[1] % 2) * res * .5
    ok, D = inside(O, G_2); ok &= D > res * .62
    for h in H: i, d = inside(h, G_2); ok &= ~i & (d > res * .62)
    if rings:                                                       # 외곽선·구멍을 나란히 따라가는 점줄 (턱·홈이 톱니처럼 거칠어지지 않게)
        def dist(P_): m, d = inside(O, P_); q = [inside(h, P_) for h in H]; return (np.minimum.reduce([d] + [b for _, b in q]), np.logical_and.reduce([m] + [~a for a, _ in q]))
        ok &= dist(G_2)[0] > rings[-1] + res * .7; add = []
        for L_ in [O] + H:
            q = np.asarray(L_); t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1)
            for r_ in rings:
                for sg in (1, -1): c = q + nn * r_ * sg; d, m = dist(c); add.append(c[m & (d > r_ * .97)])
        add = np.concatenate(add); keep_ = []; cell = {}
        for p in add:                                               # 너무 붙은 점은 버림
            g = (int(p[0] // res), int(p[1] // res))
            if all((p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2 > (res * .55) ** 2 for a in (-1, 0, 1) for b in (-1, 0, 1) for o in cell.get((g[0] + a, g[1] + b), ())): cell.setdefault(g, []).append(p); keep_.append(p)
        G_2 = np.concatenate([G_2[ok], np.asarray(keep_)]); ok = np.ones(len(G_2), bool)
    I_ = G_2[ok]; pts = [V(p) for p in O]; loops = [list(range(len(O)))]
    for h in H: loops.append(list(range(len(pts), len(pts) + len(h)))); pts += [V(p) for p in h]
    nb = len(pts); pts += [V(p) for p in I_]; ed = [(l[i], l[(i + 1) % len(l)]) for l in loops for i in range(len(l))]; vo, _, fo, *_ = delaunay_2d_cdt(pts, ed, [], 0, 1e-7); C = np.asarray([(sum(vo[i].x for i in f) / 3, sum(vo[i].y for i in f) / 3) for f in fo]); keep, _ = inside(O, C)
    for h in H: i, _ = inside(h, C); keep &= ~i
    Vo = np.asarray([tuple(v) for v in vo]); _, D = inside(O, Vo)
    for h in H: D = np.minimum(D, inside(h, Vo)[1])
    edge_ = D < 1e-3; T = [(max(.05, rim(p[0], p[1])) if callable(rim) else rim) if e else max(.05, hf(p[0], p[1], d)) for p, d, e in zip(Vo, D, edge_)]; bm = bmesh.new(); F = [bm.verts.new(P3((x0 + t, p[0], p[1]))) for p, t in zip(Vo, T)]; Bk = [f if (e and rim == 0) else bm.verts.new(P3((x0 - t, p[0], p[1]))) for f, p, t, e in zip(F, Vo, T, edge_)]; cnt = {}
    for f, k in zip(fo, keep):
        if not k: continue
        for S_, q in ((F, f), (Bk, f[::-1])):
            try: bm.faces.new([S_[i] for i in q])
            except ValueError: pass
        for i in range(len(f)): e = (f[i], f[(i + 1) % len(f)]); cnt[e] = cnt.get(e, 0) + 1
    if rim:
        for (a, b_) in cnt:
            if (b_, a) not in cnt: bm.faces.new((F[b_], F[a], Bk[a], Bk[b_]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); return mesh_(bm, mat, ang)
def smp(P, k=6): return [tuple(p) for p in cr(P, k)]
def edge_in(E, off, win=16, y0=None):                                # 날선 E 에서 안쪽으로 off 만큼 들어간 매끈한 선 (이 빠진 자리는 넓게 돌아감). off = 수 또는 off(높이)
    ys = np.arange(E[0][1], E[-1][1] + .1, 3.); xs = np.interp(ys, [p[1] for p in E], [p[0] for p in E]); m = max(1, int(win / 3)); p = np.pad(xs, m, 'edge'); mx = np.max([p[i:i + len(xs)] for i in range(2 * m + 1)], 0); p = np.pad(mx, m, 'edge'); sm = np.mean([p[i:i + len(xs)] for i in range(2 * m + 1)], 0); xs = np.maximum(sm, xs + 1.5)
    return [(float(x + (off(y) if callable(off) else off)), float(y)) for x, y in zip(xs, ys)]
