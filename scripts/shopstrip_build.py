# 작은 상가 줄 + 버스 정류장 + 버려진 시내버스 (2026-12-09, docs/zones/Town_이어서할일.md 0-14)
# 실행: 백그라운드 Blender — D:\blender.exe -b --factory-startup --python <러너>, 러너는 이 파일을 exec 한 뒤 build_shopstrip() → export_shopstrip().
# 원본 = scripts/shopstrip_blockout.lua (Studio Workspace.ShopStrip_Blockout 128 파트, 길 찾기 16개 통과). 수치는 그 파일과 같게 옮김.
# 모델 4개, 원점(월드, 회전 없음 — 버스만 Y 3° 회전):
#   ShopW  (−668, 0.5, 290)  서쪽 블록 편의점·분식집·세탁소       ShopE (−512, 0.5, 290)  동쪽 블록 미용실·철물점·부동산 + 뒤 철계단
#   BusStop (−609, 0.5, 327.5) 정류장                              Bus   (−548, 0, 345.5) × Y 3°  버스 (버스 로컬: 앞 = −x, 오른쪽(문) = −z)
#   Blender = (−lx, lz, ly), 로컬 = 월드 − 원점. exports/ShopStrip_centers.json = 메시마다 꼭짓점 범위 가운데(Roblox 로컬)
#   → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 껍데기 = 약국·사무실과 같은 칸 격자 (상자 add/cut → 칸 재질 → 찬 칸/빈 칸 경계면만) → 안쪽 면·같은 평면 겹침이 원리적으로 없음.
# 재질 이름 = 맵 것 (약국·카페와 같은 키): ext trim floor plaster ceil roof metal glass shutter sign1..6 + 소품 paint wood dark box fabric
#   plastic mirror paper lamp + 버스 bus bus2 seat rubber. UV 스케일 = 약국 UVSC (맵 SA 그대로 Clone 해 붙일 수 있게).
# 간판은 글자 없음 (sign1..6 = 가게마다 바랜 색 판, 텍스처 단계에서).
# 충돌 = Studio 에서 블록아웃 파트 복제 (ShopStrip.Collision). 메시는 충돌 없음.
import bpy, bmesh, math, random, bisect, os, json
import numpy as np
from mathutils import Vector
exec(open(r"D:\god\scripts\place_ledger.py", encoding="utf-8").read())    # LEDGER (자리 예약 장부, 기본 꺼짐)

ROOT = r"D:\god"
OUT = os.path.join(ROOT, "exports")
ORIGINS = {"ShopW": (-668.0, 0.5, 290.0), "ShopE": (-512.0, 0.5, 290.0), "BusStop": (-609.0, 0.5, 327.5), "Bus": (0.0, 0.0, 0.0)}
BUS_ORIGIN, BUS_YAW = (-548.0, 0.0, 345.5), 3.0
FLOOR, WALLTOP, ROOFTOP, PARA = 0.8, 14.0, 14.8, 17.8
ZB, ZF = 290.0, 322.0
RGB = {"ext": (0.62, 0.6, 0.56), "trim": (0.72, 0.71, 0.68), "floor": (0.75, 0.74, 0.7), "plaster": (0.85, 0.84, 0.8),
       "ceil": (0.88, 0.87, 0.84), "roof": (0.4, 0.4, 0.4), "metal": (0.45, 0.46, 0.47), "glass": (0.7, 0.8, 0.8),
       "shutter": (0.55, 0.56, 0.57), "sign1": (0.25, 0.4, 0.55), "sign2": (0.6, 0.3, 0.2), "sign3": (0.3, 0.5, 0.6),
       "sign4": (0.55, 0.35, 0.45), "sign5": (0.6, 0.5, 0.2), "sign6": (0.3, 0.45, 0.3), "paint": (0.82, 0.83, 0.82),
       "wood": (0.55, 0.42, 0.3), "dark": (0.12, 0.12, 0.13), "box": (0.62, 0.52, 0.38), "fabric": (0.35, 0.33, 0.32),
       "plastic": (0.85, 0.86, 0.88), "mirror": (0.6, 0.65, 0.68), "paper": (0.86, 0.85, 0.8), "lamp": (0.95, 0.95, 0.92),
       "bus": (0.3, 0.48, 0.36), "bus2": (0.8, 0.8, 0.76), "seat": (0.2, 0.28, 0.45), "rubber": (0.08, 0.08, 0.08)}
UVSC = {"ext": (9.0, 9.0), "trim": (10.0, 10.0), "floor": (16.0, 16.0), "plaster": (16.0, 16.0), "ceil": (16.0, 16.0),
        "roof": (32.0, 32.0), "metal": (6.0, 6.0), "shutter": (6.0, 6.0), "bus": (12.0, 12.0), "bus2": (12.0, 12.0)}


# ---------------- 메시 모음 (모델 × 재질) ----------------
class Acc:
    def __init__(self, name, origin):
        self.name, self.o, self.m = name, origin, {}

    def B(self, p):
        return Vector((-(p[0] - self.o[0]), p[2] - self.o[2], p[1] - self.o[1]))

    def face(self, mat, pts, nrm=None, uv=None):
        """pts = 월드(버스는 버스 로컬) 점. nrm = 원하는 바깥 방향(월드) — 감는 방향을 맞춤."""
        bp = [self.B(p) for p in pts]
        n = Vector((0, 0, 0))
        for i in range(len(bp)):
            a, b = bp[i], bp[(i + 1) % len(bp)]
            n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-9:
            return
        if nrm is not None:
            w = Vector((-nrm[0], nrm[2], nrm[1]))
            if n.dot(w) < 0:
                bp = bp[::-1]; n = -n
                if uv is not None:
                    uv = uv[::-1]
        n.normalize()
        if uv is None:
            uv = planar_uv(mat, bp, n)
        vs, fs, us = self.m.setdefault(mat, ([], [], []))
        b0 = len(vs); vs.extend(bp); fs.append(list(range(b0, b0 + len(bp)))); us.append(uv)

    def finish(self, col):
        out = []
        for mat, (vs, fs, us) in sorted(self.m.items()):
            name = "%s_%s" % (self.name, mat)
            old = bpy.data.objects.get(name)
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs)
            uvl = me.uv_layers.new(name="UVMap")
            for p, uv in zip(me.polygons, us):
                for k, li in enumerate(p.loop_indices):
                    uvl.data[li].uv = uv[k]
            me.update()
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0005)
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(name, me); col.objects.link(ob)
            c = RGB.get(mat, (0.5, 0.5, 0.5))
            m = bpy.data.materials.get("SS_" + mat) or bpy.data.materials.new("SS_" + mat)
            m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
            out.append((name, sum(len(p.vertices) - 2 for p in me.polygons)))
        return out


def planar_uv(mat, bp, n):
    su, sv = UVSC.get(mat, (4.0, 4.0))
    if abs(n.z) > 0.7:
        return [(c.x / su, c.y / sv) for c in bp]
    t = Vector((-n.y, n.x, 0.0)).normalized()
    off = 0.3 if mat == "plaster" else 0.0
    return [(c.dot(t) / su, (c.z - off) / sv) for c in bp]


# ---------------- 기본 모양 ----------------
FACES = {"-x": (0, -1), "+x": (0, 1), "-y": (1, -1), "+y": (1, 1), "-z": (2, -1), "+z": (2, 1)}


def _mats(mats):
    if isinstance(mats, str) or mats is None:
        return {k: mats for k in FACES}
    d = dict(mats)
    base = d.pop("*", None)
    return {k: d.get(k, base) for k in FACES}


def obox(A, mats, c, ax, ay, az, hx, hy, hz):
    """돌린 상자: 가운데 c, 축 ax ay az(단위벡터), 반 크기."""
    if LEDGER.active:
        r = LEDGER.obox_hook(A, c, ax, ay, az, hx, hy, hz)
        if r is None:
            return
        c, hx, hy, hz = r
    M = _mats(mats)
    c = Vector(c); ax, ay, az = Vector(ax), Vector(ay), Vector(az)
    axes = (ax * hx, ay * hy, az * hz)
    for key, (k, s) in FACES.items():
        mat = M[key]
        if not mat:
            continue
        n = axes[k] * s
        o = [axes[i] for i in range(3) if i != k]
        cc = c + n
        pts = [cc - o[0] - o[1], cc + o[0] - o[1], cc + o[0] + o[1], cc - o[0] + o[1]]
        A.face(mat, [tuple(p) for p in pts], tuple(n))


def box(A, mats, x0, x1, y0, y1, z0, z1):
    obox(A, mats, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), (0, 0, 1),
         abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2)


def ybox(A, mats, cx, cz, yaw, sx, y0, y1, sz):
    """Y 축으로 yaw(도, Roblox 방향) 돌린 상자."""
    r = math.radians(yaw); cs, sn = math.cos(r), math.sin(r)
    obox(A, mats, (cx, (y0 + y1) / 2, cz), (cs, 0, -sn), (0, 1, 0), (sn, 0, cs), sx / 2, (y1 - y0) / 2, sz / 2)


def prism(A, mats, prof, P, t0, t1, tdir):
    """prof = 2D 다각형 [(a,b)], P(a,b,t) → 월드 점, tdir = t 증가 방향(월드). mats: 'cap' 또는 변 번호 → 재질, '*' 기본."""
    if LEDGER.active:
        r = LEDGER.prism_hook(A, prof, P, t0, t1, tdir)
        if r is None:
            return
        P, t0, t1 = r
    area = sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1] for i in range(len(prof)))
    if area < 0:
        n = len(prof); prof = prof[::-1]
        if isinstance(mats, dict):
            mats = {((n - 2 - k) % n if isinstance(k, int) else k): v for k, v in mats.items()}
    M = mats if isinstance(mats, dict) else {"*": mats}
    base = M.get("*")
    cap = M.get("cap", base)
    if cap:
        A.face(cap, [P(a, b, t1) for a, b in prof], tdir)
        A.face(cap, [P(a, b, t0) for a, b in prof], tuple(-v for v in tdir))
    n = len(prof)
    for i in range(n):
        mat = M.get(i, base)
        if not mat:
            continue
        (a0, b0), (a1, b1) = prof[i], prof[(i + 1) % n]
        da, db = a1 - a0, b1 - b0
        na, nb = db, -da                       # CCW 다각형의 바깥 법선
        p0, p1 = Vector(P(a0, b0, t0)), Vector(P(a0 + na * 0.01, b0 + nb * 0.01, t0))
        A.face(mat, [P(a0, b0, t0), P(a1, b1, t0), P(a1, b1, t1), P(a0, b0, t1)], tuple(p1 - p0))


def cyl(A, mat, c, axis, r, h, seg=12, caps=(True, True), capmat=None):
    """axis = 'x'|'y'|'z', c = 밑면 가운데."""
    k = "xyz".index(axis); o = [i for i in range(3) if i != k]
    if h < 0:
        c = list(c); c[k] += h; h = -h; caps = (caps[1], caps[0])
    def P(a, b, t):
        p = list(c); p[o[0]] += a; p[o[1]] += b; p[k] += t
        return tuple(p)
    prof = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    d = [0, 0, 0]; d[k] = 1
    M = {"*": mat, "cap": None}
    prism(A, M, prof, P, 0.0, h, tuple(d))
    for flag, t, s in ((caps[0], 0.0, -1), (caps[1], h, 1)):
        if flag:
            A.face(capmat or mat, [P(a, b, t) for a, b in prof], tuple(v * s for v in d))


# ---------------- 칸 격자 껍데기 ----------------
EXT, TRIM, SLAB, INT, METAL = 1, 2, 3, 4, 5      # 6..11 = 간판 sign1..6
OPS = []


def add(m, x0, x1, y0, y1, z0, z1):
    OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cut(x0, x1, y0, y1, z0, z1):
    add(0, x0, x1, y0, y1, z0, z1)


def _grid():
    R = lambda v: round(v, 4)
    xs = np.array(sorted({R(v) for o in OPS for v in (o[1], o[2])}))
    ys = np.array(sorted({R(v) for o in OPS for v in (o[3], o[4])}))
    zs = np.array(sorted({R(v) for o in OPS for v in (o[5], o[6])}))
    G = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in OPS:
        i0, i1 = np.searchsorted(xs, R(x0)), np.searchsorted(xs, R(x1))
        j0, j1 = np.searchsorted(ys, R(y0)), np.searchsorted(ys, R(y1))
        k0, k1 = np.searchsorted(zs, R(z0)), np.searchsorted(zs, R(z1))
        G[i0:i1, j0:j1, k0:k1] = m
    return xs, ys, zs, G


FMN = {1: "ext", 2: "trim", 3: "floor", 4: "plaster", 5: "roof", 6: "metal", 7: "ceil"}
FMN.update({10 + k: "sign%d" % k for k in range(1, 7)})


def _face_mat(cell, axis_sign, ex, ey, ez, X0, X1):
    out = np.zeros(cell.shape, dtype=np.int32)
    ins = np.broadcast_to((ex > X0 + 0.99) & (ex < X1 - 0.99) & (ez > ZB + 0.99) & (ez < ZF - 0.99) & (ey > FLOOR - 0.01) & (ey < WALLTOP + 0.01), cell.shape)
    up, down = axis_sign == 2, axis_sign == 3
    out[cell == TRIM] = 2
    out[cell == METAL] = 6
    out[cell == INT] = 4
    for k in range(1, 7):
        out[cell == 5 + k] = 10 + k
    e = cell == EXT
    if up:
        out[e] = 1
    else:
        out[e & ins] = 4; out[e & ~ins] = 1
    s = cell == SLAB
    hi = np.broadcast_to(ey, cell.shape) > 10.0
    if up:
        out[s & hi] = 5; out[s & ~hi] = 3
    elif down:
        out[s] = 7
    else:
        out[s & hi] = 1; out[s & ~hi] = 2
    return out


def _runs(K):
    nu, nv = K.shape
    active, out = {}, []
    for u in range(nu + 1):
        cur = set()
        if u < nu:
            row = K[u]
            ch = np.flatnonzero(np.diff(row)) + 1
            st = np.concatenate(([0], ch)); en = np.concatenate((ch, [nv]))
            for a, b in zip(st.tolist(), en.tolist()):
                k = int(row[a])
                if k:
                    cur.add((a, b, k))
        for r in list(active):
            if r not in cur:
                out.append((active.pop(r), u, r[0], r[1], r[2]))
        for r in cur:
            if r not in active:
                active[r] = u
    return out


def grid_faces(xs, ys, zs, G, X0, X1):
    quads = []
    cx = (xs[:-1] + xs[1:]) / 2; cy = (ys[:-1] + ys[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2
    P = np.zeros(tuple(s + 2 for s in G.shape), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = G
    BIG = 1e6
    def nbc(arr, i):
        return arr[i - 1] if 1 <= i <= len(arr) else (-BIG if i < 1 else BIG)
    for axis in range(3):
        cuts = (xs, ys, zs)[axis]
        for p in range(G.shape[axis] + 1):
            if axis == 0:
                L, R = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, R = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, R = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            plus = (L != 0) & (R == 0); minus = (L == 0) & (R != 0)
            if not plus.any() and not minus.any():
                continue
            c = cuts[p]
            for sgn, mask, cell, nb_i in ((+1, plus, L, p + 1), (-1, minus, R, p)):
                if not mask.any():
                    continue
                if axis == 1 and sgn == -1 and abs(c - 0.5) < 1e-6:
                    continue                                   # 보도 위에 놓인 밑면
                cellm = np.where(mask, cell, 0)
                if axis == 0:
                    ex = nbc(cx, nb_i); ey = cy[:, None]; ez = cz[None, :]
                elif axis == 1:
                    ex = cx[:, None]; ey = nbc(cy, nb_i); ez = cz[None, :]
                else:
                    ex = cx[:, None]; ey = cy[None, :]; ez = nbc(cz, nb_i)
                fm = _face_mat(cellm, axis * 2 + (0 if sgn > 0 else 1), ex, ey, ez, X0, X1)
                fm[cellm == 0] = 0
                for (u0, u1, v0, v1, key) in _runs(fm):
                    if axis == 0:
                        a0, a1 = ys[u0], ys[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(c, a0, b0), (c, a1, b0), (c, a1, b1), (c, a0, b1)]
                    elif axis == 1:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
                    else:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = ys[v0], ys[v1]
                        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
                    nrm = [0, 0, 0]; nrm[axis] = sgn
                    quads.append((pts, tuple(nrm), FMN[key]))
    return quads


def fix_tj(quads):
    R = lambda v: round(float(v), 4)
    lines = {}
    for pts, _, _ in quads:
        for p in pts:
            p = (R(p[0]), R(p[1]), R(p[2]))
            for ax in range(3):
                key = (ax,) + tuple(p[i] for i in range(3) if i != ax)
                lines.setdefault(key, set()).add(p[ax])
    lines = {k: sorted(v) for k, v in lines.items()}
    out = []
    for pts, nrm, fm in quads:
        Pp = [(R(p[0]), R(p[1]), R(p[2])) for p in pts]
        poly = []
        for i in range(4):
            a, b = Pp[i], Pp[(i + 1) % 4]
            poly.append(a)
            ax = next(k for k in range(3) if a[k] != b[k])
            key = (ax,) + tuple(a[k] for k in range(3) if k != ax)
            lst = lines[key]
            lo, hi = min(a[ax], b[ax]), max(a[ax], b[ax])
            mids = lst[bisect.bisect_right(lst, lo):bisect.bisect_left(lst, hi)]
            if a[ax] > b[ax]:
                mids = mids[::-1]
            for m in mids:
                q = list(a); q[ax] = m; poly.append(tuple(q))
        out.append((poly, nrm, fm))
    return out


def shell(A, X0, X1):
    xs, ys, zs, G = _grid()
    if LEDGER.active:
        LEDGER.cells(A, xs, ys, zs, G)
    for poly, nrm, fm in fix_tj(grid_faces(xs, ys, zs, G, X0, X1)):
        A.face(fm, poly, nrm)


# ---------------- 블록 설계 (shopstrip_blockout.lua 와 같은 수치) ----------------
def block(x0, x1, back_doors, roof_skip=None, front_para_skip=None, back_para_skip=None):
    add(SLAB, x0, x1, 0.5, FLOOR, ZB, ZF)
    add(EXT, x0, x1, FLOOR, WALLTOP, ZB, ZB + 1)                           # 뒤벽
    add(EXT, x0, x0 + 1, FLOOR, WALLTOP, ZB + 1, ZF - 1)                    # 끝벽
    add(EXT, x1 - 1, x1, FLOOR, WALLTOP, ZB + 1, ZF - 1)
    add(SLAB, x0, x1, WALLTOP, ROOFTOP, ZB, ZF)                             # 지붕판
    if roof_skip:
        cut(roof_skip[0], roof_skip[1], WALLTOP, ROOFTOP, roof_skip[2], ZF)
    # 난간벽 + 갓돌 (0.15 나옴)
    add(EXT, x0, x1, ROOFTOP, PARA, ZF - 1, ZF)
    add(EXT, x0, x1, ROOFTOP, PARA, ZB, ZB + 1)
    add(EXT, x0, x0 + 1, ROOFTOP, PARA, ZB + 1, ZF - 1)
    add(EXT, x1 - 1, x1, ROOFTOP, PARA, ZB + 1, ZF - 1)
    C = PARA + 0.3
    add(TRIM, x0 - 0.15, x1 + 0.15, PARA, C, ZF - 1.15, ZF + 0.15)
    add(TRIM, x0 - 0.15, x1 + 0.15, PARA, C, ZB - 0.15, ZB + 1.15)
    add(TRIM, x0 - 0.15, x0 + 1.15, PARA, C, ZB - 0.15, ZF + 0.15)
    add(TRIM, x1 - 1.15, x1 + 0.15, PARA, C, ZB - 0.15, ZF + 0.15)
    for (skip, z0, z1) in ((front_para_skip, ZF - 1.15, ZF + 0.15), (back_para_skip, ZB - 0.15, ZB + 1.15)):
        if skip:
            cut(skip[0], skip[1], ROOFTOP, C, z0, z1)
    # 굽돌 (뒤·끝벽 바깥, 0.15 나옴)
    add(TRIM, x0 - 0.15, x1 + 0.15, 0.5, 1.3, ZB - 0.15, ZB + 0.5)
    add(TRIM, x0 - 0.15, x0 + 0.5, 0.5, 1.3, ZB - 0.15, ZF)
    add(TRIM, x1 - 0.5, x1 + 0.15, 0.5, 1.3, ZB - 0.15, ZF)
    # 뒷문: 구멍 + 바깥 문틀
    for (d0, d1) in back_doors:
        cut(d0, d1, FLOOR, 8.0, ZB - 0.15, ZB + 1)
        add(TRIM, d0 - 0.3, d0, FLOOR, 8.3, ZB - 0.2, ZB)
        add(TRIM, d1, d1 + 0.3, FLOOR, 8.3, ZB - 0.2, ZB)
        add(TRIM, d0 - 0.3, d1 + 0.3, 8.0, 8.3, ZB - 0.2, ZB)


def party_wall(x):
    add(INT, x - 0.5, x + 0.5, FLOOR, WALLTOP, ZB + 1, ZF - 1)


def front(b0, b1, sign, left_top=WALLTOP, right_top=WALLTOP, no_sign=False, cornice=True, x_end=(False, False)):
    add(EXT, b0, b0 + 2, FLOOR, left_top, ZF - 1, ZF)
    add(EXT, b1 - 2, b1, FLOOR, right_top, ZF - 1, ZF)
    for (p0, p1, top, ext) in ((b0, b0 + 2, left_top, x_end[0]), (b1 - 2, b1, right_top, x_end[1])):
        add(TRIM, p0 - (0.15 if ext and p0 == b0 else 0), p1 + (0.15 if ext and p1 == b1 else 0), 0.5, 1.3, ZF - 0.5, ZF + 0.15)
    if not no_sign:
        add(EXT, b0 + 2, b1 - 2, 10.0, WALLTOP, ZF - 1, ZF)
        add(METAL, b0 + 2.85, b1 - 2.85, 10.35, 13.65, ZF, ZF + 0.5)       # 간판 테두리
        cut(b0 + 3.05, b1 - 3.05, 10.55, 13.45, ZF + 0.4, ZF + 0.5)
        add(5 + sign, b0 + 3.05, b1 - 3.05, 10.55, 13.45, ZF, ZF + 0.4)
    if cornice:
        add(TRIM, b0, b1, WALLTOP, WALLTOP + 0.5, ZF, ZF + 0.35)


def design_west():
    OPS.clear()
    block(-668, -536, [(-624, -620), (-590, -586), (-545, -541)], (-615.5, -576.5, 296.0), (-616, -576), None)
    party_wall(-616); party_wall(-576)
    front(-668, -616, 1, x_end=(True, False))
    front(-616, -576, 2, right_top=9.0, no_sign=True, cornice=False)
    front(-576, -536, 3, x_end=(False, True))
    # 편의점 뒤 창고
    add(INT, -630, -629, FLOOR, WALLTOP, 291, 300)
    add(INT, -667, -630, FLOOR, WALLTOP, 299, 300)
    cut(-660, -656, FLOOR, 8.0, 299, 300)


def design_east():
    OPS.clear()
    block(-512, -372, [(-480, -476), (-432, -428), (-416, -412)], None, None, (-378, -373))
    party_wall(-472); party_wall(-424)
    front(-512, -472, 4, x_end=(True, False))
    front(-472, -424, 5)
    front(-424, -372, 6, x_end=(False, True))


# ---------------- 가게 앞 유리·셔터 ----------------
FZ0, FZ1 = 321.2, 321.8          # 앞 틀 두께 (앞벽 321..322 안)
GZ0, GZ1 = 321.45, 321.55        # 유리


def _shards_edge(A, rng, u0, u1, y, down, n, hmax=1.8):
    """틀에 남은 유리 조각 (삼각 판), y = 틀 면, down = 아래로(+1 이면 위로)."""
    for _ in range(n):
        w = rng.uniform(0.6, 1.6)
        if u1 - u0 < w + 0.1:
            return
        a = rng.uniform(u0, u1 - w); h = rng.uniform(0.4, min(1.8, hmax)) * down
        tip = rng.uniform(a + 0.1, a + w - 0.1)
        prism(A, "glass", [(a, y), (a + w, y), (tip, y + h)], lambda p, q, t: (p, q, t), GZ0, GZ1, (0, 0, 1))
        u0 = a + w + 0.05


def floor_shards(A, rng, x0, x1, z0, z1, y, n):
    pts = []
    for _ in range(n * 6):
        if len(pts) >= n:
            break
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if any((x - a) ** 2 + (z - b) ** 2 < 0.8 for a, b in pts):
            continue
        pts.append((x, z))
        r = rng.uniform(0.15, 0.45); th = rng.uniform(0, 6.28)
        tri = [(x + r * math.cos(th + k * 2.1 + rng.uniform(-0.3, 0.3)), z + r * math.sin(th + k * 2.1)) for k in range(3)]
        prism(A, "glass", tri, lambda p, q, t: (p, t, q), y, y + 0.08, (0, 1, 0))


def storefront(A, rng, a, b, glass, shard_floor=True):
    """a..b = 기둥 사이 구멍. glass = 유리 남은 구간 [(g0,g1)]. 그 밖은 깨져 열린 입구(틀·문턱 없음 — 충돌 없음이라 걸어 지나감)."""
    box(A, "metal", a, b, 9.6, 10.0, FZ0, FZ1)                               # 머리틀
    segs = []
    cur = a
    for (g0, g1) in glass:
        if g0 > cur + 0.01:
            segs.append((cur, g0, False))
        segs.append((g0, g1, True)); cur = g1
    if cur < b - 0.01:
        segs.append((cur, b, False))
    for (s0, s1, ok) in segs:
        if not ok:
            _shards_edge(A, rng, s0 + 0.1, s1 - 0.1, 9.6, -1, max(1, int((s1 - s0) / 3)))
            continue
        # 유리 구간: 문턱틀 + 양끝 세로틀 + 칸 나눔 + 가로틀(8)
        box(A, "metal", s0, s1, FLOOR, 1.6, FZ0, FZ1)
        n = max(1, int(round((s1 - s0) / 5.0)))
        posts = [s0 + (s1 - s0) * k / n for k in range(n + 1)]
        bars = []
        for k, p in enumerate(posts):
            q0 = p if k == 0 else (p - 0.3 if k == n else p - 0.15)
            q1 = p + 0.3 if k == 0 else (p if k == n else p + 0.15)
            box(A, "metal", q0, q1, 1.6, 9.6, FZ0, FZ1)
            bars.append((q0, q1))
        for k in range(n):
            u0, u1 = bars[k][1], bars[k + 1][0]
            box(A, "metal", u0, u1, 7.8, 8.1, FZ0, FZ1)
            for (y0, y1) in ((1.6, 7.8), (8.1, 9.6)):
                if rng.random() < 0.12:                                      # 유리 구간 안에도 깨진 칸 하나 둘
                    _shards_edge(A, rng, u0, u1, y0, 1, 1, hmax=(y1 - y0) - 0.15)
                else:
                    box(A, "glass", u0, u1, y0, y1, GZ0, GZ1)
    if shard_floor:
        for (s0, s1, ok) in segs:
            if not ok:
                floor_shards(A, rng, s0 + 0.5, s1 - 0.5, 317.5, 320.6, FLOOR, int((s1 - s0) * 0.8))
                floor_shards(A, rng, s0 + 0.5, s1 - 0.5, 322.9, 324.6, 0.5, int((s1 - s0) * 0.5))


def shutter(A, a, b, bottom):
    """골판 셔터 (밑 bottom..9.6) + 양쪽 레일 + 셔터 통."""
    box(A, "metal", a, b, 9.6, 10.0, FZ0, 321.9)                            # 셔터 통 (간판 띠 밑)
    box(A, "metal", a, a + 0.3, FLOOR, 9.6, 321.3, 321.9)                   # 레일
    box(A, "metal", b - 0.3, b, FLOOR, 9.6, 321.3, 321.9)
    box(A, "metal", a + 0.3, b - 0.3, bottom, bottom + 0.25, 321.4, 321.8)  # 밑 막대
    prof = [(bottom + 0.25, 321.45)]
    y = bottom + 0.25; k = 0
    st = 0.36
    while y + st <= 9.6 + 1e-6:
        prof += [(y + 0.05, 321.72), (y + st - 0.05, 321.72), (y + st, 321.62)]
        y += st
    prof += [(9.6, 321.62), (9.6, 321.45)]
    prism(A, "shutter", prof, lambda p, q, t: (t, p, q), a + 0.3, b - 0.3, (1, 0, 0))


def back_door_leaves(A, rng, doors):
    for (d0, d1) in doors:
        box(A, "metal", d1 + 0.35, d1 + 4.05, 0.85, 7.9, ZB - 0.45, ZB - 0.3)  # 밖으로 활짝 열려 벽 쪽에 붙은 철문
        box(A, "dark", d1 + 0.6, d1 + 0.85, 3.8, 4.4, ZB - 0.55, ZB - 0.45)  # 손잡이


def downpipe(A, x):
    cyl(A, "metal", (x, 0.6, ZB - 0.4), "y", 0.22, 14.0, seg=8)
    box(A, "metal", x - 0.45, x + 0.45, 14.6, 15.5, ZB - 0.75, ZB)          # 깔때기 통
    for y in (4.0, 9.0, 13.0):
        box(A, "metal", x - 0.12, x + 0.12, y, y + 0.2, ZB - 0.18, ZB)     # 고정 띠


def ceiling_lamps(A, rng, spots, broken=0.3):
    for (x, z) in spots:
        if rng.random() < broken:      # 한쪽이 빠져 매달림
            obox(A, {"*": "metal", "-y": "lamp"}, (x, WALLTOP - 1.2728, z), (0.7071, -0.7071, 0), (0.7071, 0.7071, 0), (0, 0, 1), 0.1, 1.7, 0.3)
        else:
            box(A, {"*": "metal", "-y": "lamp"}, x - 2, x + 2, 13.8, WALLTOP, z - 0.3, z + 0.3)


# ---------------- 분식집 내려앉은 지붕판 · 뒤 철계단 ----------------
def collapsed_roof(A):
    k = 13.2 / 24.0
    d = 0.8 * math.sqrt(1 + k * k)
    zc = 296.0 + (14.8 - d - 0.8) / k
    prof = [(296.0, 14.8), (320.0, 1.6), (320.0, 0.8), (zc, 0.8), (296.0, 14.8 - d)]
    prism(A, {"*": "ext", 0: "roof", 3: "ceil"}, prof, lambda p, q, t: (t, q, p), -614.0, -578.0, (1, 0, 0))
    # 판 위 흩어진 방수층 조각·잔해 몇 개 (판 위에 납작하게)
    rng = random.Random(5)
    for i in range(6):
        x = -610.5 + i * 5.5 + rng.uniform(-0.5, 0.5); z = rng.uniform(300, 316); s = rng.uniform(0.6, 1.4)
        y = 14.8 - (z - 296) * k
        nrm = Vector((0, 1, k)).normalized(); tz = Vector((0, -k, 1)).normalized()
        obox(A, "ext", (x, y + 0.15 / 2 * nrm.y + 0.0, z + 0.075 * nrm.z), (1, 0, 0), tuple(nrm), tuple(tz), s, 0.075, s * 0.7)


def rear_stair(A):
    k = 14.3 / 26.0
    sl = lambda x: 0.5 + (x + 404.0) * k
    # 옆판 2
    xb = -404.0 + 0.6 / k
    prof = [(-404.0, 0.5), (xb, 0.5), (-378.0, 14.2), (-378.0, 15.3), (-404.0, 1.0)]
    for (z0, z1) in ((285.5, 285.8), (289.2, 289.5)):
        prism(A, "metal", prof, lambda p, q, t: (p, q, t), z0, z1, (0, 0, 1))
    # 디딤판 12 (윗면 가운데가 경사면 위)
    for i in range(1, 13):
        x0, x1 = -404.0 + (i - 0.5) * 2.0, -404.0 + (i + 0.5) * 2.0
        y = 0.5 + i * 1.1
        box(A, "metal", x0, x1, y - 0.15, y, 285.8, 289.2)
    # 난간 (바깥쪽): 기둥 + 경사 손잡이
    top = lambda x: sl(x) + 0.5
    for x in (-401.0, -395.0, -389.0, -383.0):
        box(A, "metal", x - 0.05, x + 0.05, top(x) + 0.005, top(x) + 3.2, 285.6, 285.7)
    rp = [(-404.0, top(-404.0) + 3.2), (-378.0, top(-378.0) + 3.2), (-378.0, top(-378.0) + 3.32), (-404.0, top(-404.0) + 3.32)]
    prism(A, "metal", rp, lambda p, q, t: (p, q, t), 285.59, 285.71, (0, 0, 1))
    # 꼭대기 발판 + 받침 기둥 + 난간
    box(A, "metal", -378.0, -372.0, ROOFTOP - 0.8, ROOFTOP, 285.5, 290.0)
    for x in (-377.8, -372.4):
        box(A, "metal", x, x + 0.2, 0.5, ROOFTOP - 0.8, 285.6, 285.8)
    for x in (-377.9, -375.0, -372.1):
        box(A, "metal", x - 0.05, x + 0.05, ROOFTOP, ROOFTOP + 3.2, 285.5, 285.6)
    box(A, "metal", -378.0, -372.0, ROOFTOP + 3.2, ROOFTOP + 3.32, 285.5, 285.62)
    for z in (287.5, 289.6):
        box(A, "metal", -372.15, -372.05, ROOFTOP, ROOFTOP + 3.2, z - 0.05, z + 0.05)
    box(A, "metal", -372.16, -372.04, ROOFTOP + 3.2, ROOFTOP + 3.32, 285.62, 289.75)


# ---------------- 소품 ----------------
def gondola(A, rng, x0, x1, y0, y1, z0, z1, along="z", loot=0.5):
    """양면 진열대 (가운데 판 + 선반), along = 긴 방향."""
    box(A, "dark", x0, x1, y0, y0 + 0.4, z0, z1)
    if along == "z":
        xc = (x0 + x1) / 2
        box(A, "paint", xc - 0.05, xc + 0.05, y0 + 0.4, y1, z0, z1)
        sides = ((x0, xc - 0.05), (xc + 0.05, x1))
    else:
        zc = (z0 + z1) / 2
        box(A, "paint", x0, x1, y0 + 0.4, y1, zc - 0.05, zc + 0.05)
        sides = ((z0, zc - 0.05), (zc + 0.05, z1))
    lv = y0 + 0.4
    levels = []
    while lv + 1.2 < y1:
        lv += 1.15; levels.append(lv)
    for (s0, s1) in sides:
        for y in levels:
            if along == "z":
                box(A, "paint", s0, s1, y, y + 0.08, z0, z1)
            else:
                box(A, "paint", x0, x1, y, y + 0.08, s0, s1)
        for y in [y0 + 0.4] + [v + 0.08 for v in levels]:
            L0, L1 = (z0, z1) if along == "z" else (x0, x1)
            t = L0 + 0.1
            while t < L1 - 0.6:
                w = rng.uniform(0.35, 0.8)
                if t + w > L1 - 0.1:
                    break
                if rng.random() > loot:
                    h = rng.uniform(0.3, 0.9); d = (s1 - s0) * rng.uniform(0.5, 0.85)
                    if along == "z":
                        box(A, "box", s0 + 0.05 if s0 != x0 else s1 - 0.05 - d, (s0 + 0.05 + d) if s0 != x0 else s1 - 0.05, y, y + h, t, t + w)
                    else:
                        box(A, "box", t, t + w, y, y + h, s0 + 0.05 if s0 != z0 else s1 - 0.05 - d, (s0 + 0.05 + d) if s0 != z0 else s1 - 0.05)
                t += w + rng.uniform(0.05, 0.4)


def rack(A, rng, x0, x1, y0, y1, z0, z1, levels=4, fill=0.6, mat="box"):
    """철제 앵글 선반 (모서리 기둥 4 + 판)."""
    for (a, b) in ((x0, z0), (x1 - 0.12, z0), (x0, z1 - 0.12), (x1 - 0.12, z1 - 0.12)):
        box(A, "metal", a, a + 0.12, y0, y1, b, b + 0.12)
    ys = [y0 + 0.3 + (y1 - y0 - 0.4) * k / (levels - 1) for k in range(levels)]
    along_z = (z1 - z0) > (x1 - x0)
    for y in ys:
        if along_z:
            box(A, "metal", x0, x1, y, y + 0.06, z0 + 0.12, z1 - 0.12)
        else:
            box(A, "metal", x0 + 0.12, x1 - 0.12, y, y + 0.06, z0, z1)
        if y + 0.9 > y1:
            continue
        L0, L1 = (z0 + 0.2, z1 - 0.2) if along_z else (x0 + 0.2, x1 - 0.2)
        t = L0
        while t < L1 - 0.5:
            w = rng.uniform(0.5, 1.4)
            if t + w > L1:
                break
            if rng.random() < fill:
                h = rng.uniform(0.4, 0.85)
                if along_z:
                    box(A, mat, x0 + 0.15, x1 - 0.15, y + 0.06, y + 0.06 + h, t, t + w)
                else:
                    box(A, mat, t, t + w, y + 0.06, y + 0.06 + h, z0 + 0.15, z1 - 0.15)
            t += w + rng.uniform(0.1, 0.5)


def counter(A, x0, x1, y0, y1, z0, z1, body="wood", top="wood"):
    box(A, {"*": body, "-y": None}, x0 + 0.1, x1 - 0.1, y0, y1 - 0.12, z0 + 0.1, z1 - 0.1)
    box(A, top, x0, x1, y1 - 0.12, y1, z0, z1)


def table(A, x0, x1, y0, y1, z0, z1):
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(A, "metal", cx - 0.6, cx + 0.6, y0, y0 + 0.1, cz - 0.6, cz + 0.6)
    box(A, "metal", cx - 0.12, cx + 0.12, y0 + 0.1, y1 - 0.12, cz - 0.12, cz + 0.12)
    box(A, "wood", x0, x1, y1 - 0.12, y1, z0, z1)


def sofa(A, x0, x1, y0, y1, z0, z1, back="-z"):
    box(A, {"*": "fabric", "-y": None}, x0 + 0.5, x1 - 0.5, y0, y0 + 1.2, z0, z1)
    if back == "-z":
        box(A, "fabric", x0 + 0.5, x1 - 0.5, y0 + 1.2, y1, z0, z0 + 0.6)
        box(A, "fabric", x0 + 0.6, x1 - 0.6, y0 + 1.2, y0 + 1.5, z0 + 0.6, z1 - 0.1)
    else:
        box(A, "fabric", x0 + 0.5, x1 - 0.5, y0 + 1.2, y1, z1 - 0.6, z1)
        box(A, "fabric", x0 + 0.6, x1 - 0.6, y0 + 1.2, y0 + 1.5, z0 + 0.1, z1 - 0.6)
    box(A, {"*": "fabric", "-y": None}, x0, x0 + 0.5, y0, y0 + 2.0, z0, z1)
    box(A, {"*": "fabric", "-y": None}, x1 - 0.5, x1, y0, y0 + 2.0, z0, z1)


def props_west(A, rng):
    # 1 편의점
    for x in (-660, -652, -636):
        gondola(A, rng, x, x + 2, FLOOR, 5.8, 304, 316, "z", loot=0.55)
    # 넘어진 진열대 (옆으로 누움: 판이 바닥과 나란히, 밑받침이 동쪽에 섬)
    box(A, "dark", -642.4, -642.0, FLOOR, 2.8, 304, 316)
    box(A, "paint", -647.0, -642.4, 1.75, 1.85, 304, 316)
    for x in (-643.6, -644.75, -645.9):
        box(A, "paint", x - 0.08, x, FLOOR, 1.75, 304, 316)
        box(A, "paint", x - 0.08, x, 1.85, 2.8, 304, 316)
    for i in range(10):                                                     # 쏟아진 상품
        if i % 3:
            ybox(A, "box", rng.uniform(-649.2, -647.8), 304.8 + i * 1.2, rng.uniform(0, 90), 0.5, FLOOR, FLOOR + 0.35, 0.4)
    # 냉장고 (동쪽 칸막이벽에 붙음, 유리문 서쪽)
    x0, x1, z0, z1 = -619.5, -616.5, 293.0, 318.0
    box(A, "paint", x0, x1, 7.3, 8.3, z0, z1)
    box(A, "paint", x0, x1, FLOOR, 1.4, z0, z1)
    box(A, "paint", x0, x1, 1.4, 7.3, z0, z0 + 0.2)
    box(A, "paint", x0, x1, 1.4, 7.3, z1 - 0.2, z1)
    box(A, {"*": "paint", "+x": None}, -617.0, x1, 1.4, 7.3, z0 + 0.2, z1 - 0.2)
    n = 8
    w = (z1 - z0 - 0.4) / n
    for k in range(n + 1):
        z = z0 + 0.2 + k * w
        box(A, "metal", x0, x0 + 0.2, 1.4, 7.3, max(z0 + 0.2, z - 0.1), min(z1 - 0.2, z + 0.1))
    for k in range(n):
        za, zb = z0 + 0.2 + k * w + 0.1, z0 + 0.2 + (k + 1) * w - 0.1
        if k in (2, 5):
            _ = 0                                                            # 깨져 빈 문
        else:
            box(A, "glass", x0 + 0.05, x0 + 0.15, 1.4, 7.3, za, zb)
    for y in (2.8, 4.2, 5.6):
        box(A, "metal", x0 + 0.2, -617.0, y, y + 0.06, z0 + 0.2, z1 - 0.2)
        t = z0 + 0.4
        while t < z1 - 0.8:
            if rng.random() < 0.35:
                box(A, "plastic", -618.6, -617.6, y + 0.06, y + 0.06 + rng.uniform(0.5, 0.9), t, t + 0.35)
            t += 0.55
    counter(A, -628, -621, FLOOR, 4.3, 312, 314, body="paint", top="wood")
    box(A, "dark", -626.0, -624.8, 4.3, 4.9, 312.4, 313.4)                  # 계산기
    rack(A, rng, -667, -665, FLOOR, 7.0, 291, 299, levels=4)
    ceiling_lamps(A, rng, [(-645, 306), (-645, 314), (-628, 306)])
    # 2 분식집
    counter(A, -615.5, -612.5, FLOOR, 4.3, 292, 308, body="metal", top="metal")
    for z in (294.0, 300.5):
        box(A, "dark", -615.2, -613.0, 4.3, 4.4, z, z + 2.0)                # 철판
    for z in (297, 303):
        for x in (-606, -594):
            table(A, x, x + 4, FLOOR, 3.3, z, z + 2.5)
    ceiling_lamps(A, rng, [(-596, 293)], broken=0.0)
    # 떨어진 간판 (보도에 누움, 4° 돌아감) + 잔해
    ybox(A, {"*": "metal", "+y": "sign2"}, -597.0, 324.6, 4.0, 30.0, 0.5, 1.0, 3.0)   # 블록아웃보다 0.1 남쪽 (보도 판 가장자리와 안 겹치게)
    cells = [(-611.4, 323.1), (-610.0, 323.25), (-608.6, 323.1), (-607.6, 323.3)]
    for (cx, cz) in cells:
        s = rng.uniform(0.5, 0.65)
        ybox(A, "ext", cx, cz, rng.uniform(0, 90), s * 0.85, 0.5, 0.5 + rng.uniform(0.5, 1.5), s * 0.6)
    # 3 세탁소
    counter(A, -570, -548, FLOOR, 4.3, 312, 314)
    for x in (-572.0, -546.2):
        box(A, "metal", x, x + 0.2, FLOOR, 7.0, 297.65, 297.85)
    box(A, "metal", -571.8, -546.2, 6.8, 7.0, 297.65, 297.85)
    t = -571.4
    while t < -546.9:
        if rng.random() < 0.7:
            m = "plastic" if rng.random() < 0.6 else "fabric"
            box(A, "dark", t + 0.06, t + 0.1, 6.6, 6.8, 297.7, 297.8)        # 옷걸이 고리
            box(A, m, t, t + 0.16, rng.uniform(2.6, 4.2), 6.6, 297.1, 298.4)
        t += 0.55
    for x in (-556.0, -552.0):
        box(A, "paint", x + 0.05, x + 3.95, FLOOR, 5.8, 291.0, 295.0)
        cyl(A, "metal", (x + 2.0, 3.0, 295.0), "z", 1.1, 0.15, seg=16, caps=(False, True), capmat="dark")
        box(A, "dark", x + 0.3, x + 3.7, 5.0, 5.6, 295.0, 295.12)
    rack(A, rng, -574.5, -572.5, FLOOR, 7.0, 302, 318, levels=5, mat="fabric")
    ceiling_lamps(A, rng, [(-556, 302), (-556, 312)])


def props_east(A, rng):
    # 4 미용실
    for zc in (297.25, 303.25, 309.25, 315.25):
        box(A, "dark", -511.0, -510.75, 3.6, 9.0, zc - 2.6, zc + 2.6)
        box(A, "mirror", -510.75, -510.62, 3.8, 8.8, zc - 2.4, zc + 2.4)
    box(A, "paint", -511.0, -510.5, 3.0, 3.3, 294.0, 318.0)                 # 거울 밑 선반
    for z in (296, 302, 308, 314):
        x0, x1 = -508.0, -505.5
        cyl(A, "metal", ((x0 + x1) / 2, FLOOR, z + 1.25), "y", 0.8, 0.15, seg=12)
        cyl(A, "metal", ((x0 + x1) / 2, FLOOR + 0.15, z + 1.25), "y", 0.18, 1.05, seg=8, caps=(False, False))
        box(A, "fabric", x0 + 0.15, x1 - 0.35, 2.0, 2.6, z + 0.2, z + 2.3)
        box(A, "fabric", x1 - 0.35, x1, 2.0, 4.0, z + 0.2, z + 2.3)
        box(A, "metal", x0 + 0.3, x1 - 0.35, 2.6, 2.75, z, z + 0.2)
        box(A, "metal", x0 + 0.3, x1 - 0.35, 2.6, 2.75, z + 2.3, z + 2.5)
    counter(A, -500, -488, FLOOR, 3.3, 291, 294, body="paint", top="paint")
    for x in (-497.0, -494.0, -491.0):
        box(A, "dark", x - 0.9, x + 0.9, 3.3, 3.4, 292.0, 293.6)            # 세면대 자리
        box(A, "metal", x - 0.08, x + 0.08, 3.3, 3.8, 291.1, 291.6)
    sofa(A, -484, -474, FLOOR, 3.3, 304, 306.5, back="-z")
    ceiling_lamps(A, rng, [(-492, 300), (-492, 312)])
    # 5 철물점
    rack(A, rng, -471, -469, FLOOR, 8.0, 292, 318, levels=5, mat="dark")
    rack(A, rng, -427, -425, FLOOR, 8.0, 292, 318, levels=5)
    gondola(A, rng, -455, -441, FLOOR, 5.3, 300, 306, "x", loot=0.45)
    counter(A, -440, -432, FLOOR, 4.3, 312, 314)
    for x in (-468.0, -436.0):                                              # 보도 진열 나무 상자
        box(A, "wood", x, x + 4, 0.5, 0.7, 323, 325)
        for (a, b, c, d) in ((x, x + 4, 323, 323.15), (x, x + 4, 324.85, 325), (x, x + 0.15, 323.15, 324.85), (x + 3.85, x + 4, 323.15, 324.85)):
            box(A, "wood", a, b, 0.7, 3.5, c, d)
        for i in range(3):
            box(A, "dark", x + 0.4 + i * 1.2, x + 1.3 + i * 1.2, 0.7, 0.7 + rng.uniform(0.8, 2.2), 323.4, 324.6)
    ceiling_lamps(A, rng, [(-448, 296), (-448, 311)])
    # 6 부동산
    for x in (-414, -398):
        box(A, "wood", x, x + 6, 3.45, 3.6, 300, 303)
        box(A, "wood", x + 0.1, x + 0.3, FLOOR, 3.45, 300.1, 302.9)
        box(A, "wood", x + 4.2, x + 5.9, FLOOR, 3.45, 300.1, 302.9)
        box(A, "dark", x + 2.0, x + 3.6, 3.6, 4.7, 300.6, 300.75)           # 모니터
        box(A, "paper", x + 1.0, x + 1.9, 3.6, 3.7, 301.5, 302.4)
    sofa(A, -390, -380, FLOOR, 3.3, 312, 314.5, back="+z")
    box(A, "wood", -373.3, -373.0, 3.0, 10.0, 296.0, 316.0)                 # 매물판 (끝벽 안쪽 면)
    box(A, "dark", -373.4, -373.3, 3.3, 9.7, 296.3, 315.7)
    for r in range(4):
        for c in range(9):
            if rng.random() < 0.75:
                z0 = 296.8 + c * 2.1; y0 = 3.8 + r * 1.45
                box(A, "paper", -373.5, -373.4, y0, y0 + 1.1, z0, z0 + 1.6)
    ceiling_lamps(A, rng, [(-398, 300), (-398, 312)])


# ---------------- 버스 정류장 ----------------
def bus_stop(A, rng):
    posts = [(-607.8, 328.4), (-588.2, 328.4), (-607.8, 333.8), (-588.2, 333.8)]
    for (x, z) in posts:
        box(A, "metal", x - 0.2, x + 0.2, 0.5, 10.8, z - 0.2, z + 0.2)
    # 지붕: 둘레 보 + 기둥 위 가로보 + 유리 (일부 빠짐)
    Y0, Y1 = 10.8, 11.2
    box(A, "metal", -609.0, -587.0, Y0, Y1, 327.5, 327.9)
    box(A, "metal", -609.0, -587.0, Y0, Y1, 334.6, 335.0)
    box(A, "metal", -609.0, -608.6, Y0, Y1, 327.9, 334.6)
    box(A, "metal", -587.4, -587.0, Y0, Y1, 327.9, 334.6)
    for z in (328.2, 333.6):
        box(A, "metal", -608.6, -587.4, Y0, Y1, z, z + 0.4)
    ribs = [-603.3, -598.0, -592.7]
    for x in ribs:
        box(A, "metal", x - 0.15, x + 0.15, Y0, Y1, 328.6, 333.6)
    xs = [-608.6] + [v for x in ribs for v in (x - 0.15, x + 0.15)] + [-587.4]
    for i in range(0, len(xs), 2):
        a, b = xs[i], xs[i + 1]
        for (z0, z1) in ((327.9, 328.2), (328.6, 333.6), (334.0, 334.6)):
            if (z1 - z0 > 1 and i == 4):
                _shards_edge_h(A, rng, a, b, z0, z1)
                continue
            box(A, "glass", a, b, 10.95, 11.05, z0, z1)
    # 뒤 유리벽 (가운데 깨짐)
    for y in (1.3, 8.0):
        box(A, "metal", -607.6, -588.4, y, y + 0.2, 328.3, 328.6)
    for x in (-601.2, -595.0):
        box(A, "metal", x, x + 0.2, 1.5, 8.0, 328.3, 328.6)
    for (a, b) in ((-607.6, -601.2), (-594.8, -588.4)):
        box(A, "glass", a, b, 1.5, 8.0, 328.4, 328.5)
    for k in range(3):
        a = -600.9 + k * 1.9; w = rng.uniform(0.7, 1.4)
        prism(A, "glass", [(a, 8.0), (a + w, 8.0), (a + w * 0.5, 8.0 - rng.uniform(0.5, 1.8))], lambda p, q, t: (p, q, t), 328.4, 328.5, (0, 0, 1))
    floor_shards(A, rng, -600.5, -595.5, 328.8, 331.5, 0.5, 6)
    # 광고판 (조명 상자)
    box(A, {"*": "metal", "-x": "sign1", "+x": "sign1"}, -608.4, -607.9, 1.0, 8.5, 328.6, 332.5)
    # 의자
    for x in (-603.6, -592.6):
        box(A, "metal", x, x + 0.2, 0.5, 1.7, 329.0, 329.8)
    box(A, "metal", -604.0, -592.0, 1.7, 1.9, 328.7, 330.1)
    # 꺼진 전광판 (매달림)
    box(A, {"*": "metal", "+z": "dark", "-z": "dark"}, -600.0, -596.0, 9.3, 10.3, 328.8, 329.2)
    for x in (-598.12, -597.98):                                             # 가운데 살대 밑에 매달림
        box(A, "metal", x, x + 0.1, 10.3, 10.8, 328.95, 329.05)
    # 노선판 + 다리
    box(A, {"*": "metal", "-x": "sign3", "+x": "sign3"}, -587.0, -586.6, 2.0, 8.5, 332.0, 334.5)
    for z in (332.3, 334.2):
        box(A, "metal", -586.85, -586.75, 0.5, 2.0, z - 0.05, z + 0.05)
    # 정류장 표지
    cyl(A, "metal", (-611.05, 0.5, 333.75), "y", 0.15, 9.5, seg=8)
    box(A, {"*": "metal", "-z": "sign4", "+z": "sign4"}, -612.2, -609.9, 8.0, 10.0, 333.9, 334.05)


def _shards_edge_h(A, rng, a, b, z0, z1):
    """지붕 유리 빠진 칸: 가장자리에 남은 조각."""
    for (z, d) in ((z0, 1), (z1, -1)):
        x = a + 0.1
        while x < b - 1.0:
            w = rng.uniform(0.6, 1.3)
            if x + w > b - 0.1:
                break
            tip = rng.uniform(x + 0.1, x + w - 0.1)
            prism(A, "glass", [(x, z), (x + w, z), (tip, z + d * rng.uniform(0.3, 1.2))], lambda p, q, t: (p, t, q), 10.95, 11.05, (0, 1, 0))
            x += w + rng.uniform(0.2, 0.8)


# ---------------- 버스 (버스 로컬: 앞 −x, 문 −z, 바닥 = 도로 y 0) ----------------
WHEELS = (-12.0, 11.0)
AR, AY = 2.0, 1.7          # 바퀴 구멍 반지름·가운데 높이
WR = 1.7


def _lower_prof(a, b):
    pts = [(a, 1.2)]
    for c in WHEELS:
        if a < c - AR and c + AR < b:
            dx = math.sqrt(AR * AR - (1.2 - AY) ** 2)
            pts.append((c - dx, 1.2))
            th0 = math.atan2(1.2 - AY, -dx); th1 = math.atan2(1.2 - AY, dx)
            n = 10
            for i in range(1, n):
                th = th0 + (th1 - th0 - 2 * math.pi) * i / n if th1 > th0 else th0 + (th1 - th0) * i / n
                pts.append((c + AR * math.cos(th), AY + AR * math.sin(th)))
            pts.append((c + dx, 1.2))
    pts += [(b, 1.2), (b, 5.2), (a, 5.2)]
    return pts


def bus(A, rng):
    def side(z_out, z_in, lower_segs, band_segs, sgn):
        out_key, in_key = ("-z", "+z") if sgn < 0 else ("+z", "-z")
        for (a, b) in lower_segs:
            M = {"*": "bus2", "cap": None}
            P = lambda p, q, t: (p, q, t)
            prof = _lower_prof(a, b)
            prism(A, M, prof, P, min(z_out, z_in), max(z_out, z_in), (0, 0, 1))
            zo, zi = z_out, z_in
            A.face("bus2", [(p, q, zo) for p, q in prof], (0, 0, sgn))
            A.face("paint", [(p, q, zi) for p, q in prof], (0, 0, -sgn))
        z0, z1 = min(z_out, z_in), max(z_out, z_in)
        box(A, {"*": "bus", in_key: "paint"}, -17.7, 17.7, 9.0, 10.2, z0, z1)
        for (a, b) in band_segs:
            n = max(1, int(round((b - a) / 4.2)))
            ps = [a + (b - a) * k / n for k in range(n + 1)]
            bars = []
            for k, p in enumerate(ps):
                q0 = p if k == 0 else (p - 0.4 if k == n else p - 0.2)
                bars.append((q0, q0 + 0.4))
                box(A, {"*": "dark", in_key: "paint"}, q0, q0 + 0.4, 5.2, 9.0, z0, z1)
            for k in range(n):
                u0, u1 = bars[k][1], bars[k + 1][0]
                g0, g1 = (z1 - 0.18, z1 - 0.08) if sgn > 0 else (z0 + 0.08, z0 + 0.18)
                if rng.random() < 0.4:
                    x = u0 + 0.1
                    while x < u1 - 0.9:
                        w = rng.uniform(0.6, 1.2)
                        if x + w > u1 - 0.1:
                            break
                        tip = rng.uniform(x + 0.1, x + w - 0.1)
                        prism(A, "glass", [(x, 5.2), (x + w, 5.2), (tip, 5.2 + rng.uniform(0.4, 1.5))], lambda p, q, t: (p, q, t), g0, g1, (0, 0, 1))
                        x += w + rng.uniform(0.2, 0.6)
                else:
                    box(A, "glass", u0, u1, 5.2, 9.0, g0, g1)
    # 오른쪽(−z, 문 쪽): 앞문 −17.7..−14.7, 가운데 문 −1..2.5
    side(-4.5, -4.25, [(-14.7, -1.0), (2.5, 17.7)], [(-14.7, -1.0), (2.5, 17.7)], -1)
    side(4.5, 4.25, [(-17.7, 17.7)], [(-17.7, 17.7)], 1)
    # 앞
    box(A, {"*": "bus2", "+x": "paint"}, -18.0, -17.7, 1.2, 3.6, -4.5, 4.5)
    box(A, {"*": "dark", "-x": "dark"}, -18.0, -17.7, 9.0, 10.2, -4.5, 4.5)  # 행선지 판 (꺼짐)
    for (z0, z1) in ((-4.5, -4.1), (-0.1, 0.1), (4.1, 4.5)):
        box(A, "dark", -18.0, -17.7, 3.6, 9.0, z0, z1)
    box(A, "glass", -17.9, -17.8, 3.6, 9.0, 0.1, 4.1)
    x = 0.3                                                                   # 오른쪽 앞유리 깨짐
    for k in range(3):
        w = rng.uniform(0.8, 1.2)
        prism(A, "glass", [(-0.1 - x, 3.6), (-0.1 - x - w, 3.6), (-0.1 - x - w / 2, 3.6 + rng.uniform(0.6, 1.6))], lambda p, q, t: (t, q, p), -17.9, -17.8, (1, 0, 0))
        x += w + 0.3
    # 뒤
    box(A, {"*": "bus", "-x": "paint"}, 17.7, 18.0, 1.2, 6.5, -4.5, 4.5)
    box(A, {"*": "bus", "-x": "paint"}, 17.7, 18.0, 9.0, 10.2, -4.5, 4.5)
    for (z0, z1) in ((-4.5, -3.0), (3.0, 4.5)):
        box(A, "dark", 17.7, 18.0, 6.5, 9.0, z0, z1)
    box(A, "glass", 17.8, 17.9, 6.5, 9.0, -3.0, 3.0)
    box(A, "dark", 18.0, 18.12, 2.3, 4.6, -2.6, 2.6)                          # 엔진 그릴
    # 지붕
    box(A, {"*": "bus", "-y": "paint"}, -18.0, 18.0, 10.2, 10.5, -4.5, 4.5)
    box(A, "bus2", -6.0, 4.0, 10.5, 11.1, -2.6, 2.6)                          # 지붕 냉방기 (위에 붙음)
    # 범퍼·등
    box(A, "dark", -18.3, -18.0, 1.2, 2.2, -4.4, 4.4)
    box(A, "dark", 18.0, 18.3, 1.2, 2.2, -4.4, 4.4)
    for s in (-1, 1):
        box(A, "lamp", -18.12, -18.0, 2.4, 3.0, min(s * 3.2, s * 4.2), max(s * 3.2, s * 4.2))
        box(A, "lamp", 18.0, 18.12, 3.0, 5.5, min(s * 3.8, s * 4.3), max(s * 3.8, s * 4.3))
        # 사이드 미러
        box(A, "dark", -18.75, -18.0, 7.9, 8.1, min(s * 4.3, s * 4.45), max(s * 4.3, s * 4.45))
        box(A, "dark", -18.95, -18.75, 6.0, 8.1, min(s * 4.2, s * 4.9), max(s * 4.2, s * 4.9))
    # 바닥 + 바퀴집 + 문 계단
    box(A, {"*": "dark", "-y": None}, -17.7, 17.7, 2.1, 2.4, -3.0, 3.0)
    for s in (-1, 1):
        za, zb = (3.0, 4.25) if s > 0 else (-4.25, -3.0)
        xs = [-17.7] + [v for c in WHEELS for v in (c - 2.0, c + 2.0)] + [17.7]
        if s < 0:
            xs = [-14.7, WHEELS[0] - 2.0, WHEELS[0] + 2.0, -1.0, 2.5, WHEELS[1] - 2.0, WHEELS[1] + 2.0, 17.7]
        for i in range(0, len(xs), 2):
            box(A, {"*": "dark", "-y": None}, xs[i], xs[i + 1], 2.1, 2.4, za, zb)
        for c in WHEELS:
            box(A, "dark", c - 2.0, c + 2.0, 3.6, 3.9, za, zb)
            wz0, wz1 = (3.0, 3.2) if s > 0 else (-3.2, -3.0)
            box(A, "dark", c - 2.0, c + 2.0, 2.4, 3.6, wz0, wz1)
            bz0, bz1 = (3.2, 4.25) if s > 0 else (-4.25, -3.2)
            box(A, "dark", c - 2.0, c - 1.9, 2.4, 3.6, bz0, bz1)
            box(A, "dark", c + 1.9, c + 2.0, 2.4, 3.6, bz0, bz1)
            cyl(A, "rubber", (c, AY, s * 3.3), "z", WR, s * 1.0, seg=16, caps=(True, True))
            cyl(A, "metal", (c, AY, s * 4.3), "z", 0.9, s * 0.12, seg=12, caps=(False, True))
    for (d0, d1) in ((-17.7, -14.7), (-1.0, 2.5)):
        box(A, "dark", d0, d1, 1.2, 1.75, -4.5, -3.8)
        box(A, "dark", d0, d1, 1.2, 2.4, -3.8, -3.0)
    # 앞문 접힌 문짝 (열림), 가운데 문 닫힘 (유리 깨짐)
    box(A, "dark", -17.7, -17.5, 1.75, 9.0, -4.4, -3.9)
    box(A, "dark", -14.9, -14.7, 1.75, 9.0, -4.4, -3.9)
    for (a, b) in ((-1.0, 0.75), (0.75, 2.5)):
        box(A, "dark", a, b, 1.75, 2.2, -4.42, -4.28)
        box(A, "dark", a, a + 0.15, 2.2, 9.0, -4.42, -4.28)
        box(A, "dark", b - 0.15, b, 2.2, 9.0, -4.42, -4.28)
    box(A, "glass", -0.85, 0.6, 2.2, 9.0, -4.39, -4.31)
    # 손잡이 기둥 (가운데 문 안)
    for x in (-1.3, 2.8):
        cyl(A, "metal", (x, 2.4, -2.6), "y", 0.08, 7.8, seg=8)
    # 운전석·계기판
    box(A, "dark", -17.7, -16.2, 2.4, 4.6, 0.3, 4.25)
    box(A, "seat", -15.9, -14.3, 3.6, 4.0, 1.6, 3.6)
    box(A, "seat", -14.3, -14.1, 4.0, 6.4, 1.6, 3.6)
    box(A, "metal", -15.2, -15.0, 2.4, 3.6, 2.5, 2.7)
    # 좌석 (승객은 앞(−x)을 봄 → 등받이 +x 쪽)
    def seat(c, z0, z1):
        zm = (z0 + z1) / 2
        box(A, "metal", c - 0.1, c + 0.1, 2.4, 3.6, zm - 0.1, zm + 0.1)
        box(A, "seat", c - 0.9, c + 0.9, 3.6, 4.0, z0, z1)
        box(A, "seat", c + 0.9, c + 1.1, 3.6, 6.2, z0, z1)
    for c in (-6.0, -3.4, 5.0, 7.6, 15.0):
        seat(c, -4.1, -0.6)
    for c in (-8.0, -5.4, -2.8, -0.2, 2.4, 5.0, 15.0):
        seat(c, 0.6, 4.1)


# ---------------- 맞붙어 안 보이는 면 지우기 ----------------
def _conv(P):
    n = len(P); sg = 0
    for i in range(n):
        a, b, c = P[i], P[(i + 1) % n], P[(i + 2) % n]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cr) > 1e-9:
            if sg == 0:
                sg = 1 if cr > 0 else -1
            elif (cr > 0) != (sg > 0):
                return None
    return P if sg >= 0 else P[::-1]


def _area2(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def _clip2(S, Q):
    R = S
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        out = []
        for j in range(len(R)):
            p, q = R[j], R[(j + 1) % len(R)]
            sp, sq = side(p), side(q)
            if sp >= -1e-9:
                out.append(p)
            if (sp >= -1e-9) != (sq >= -1e-9) and abs(sp - sq) > 1e-12:
                t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        R = out
        if len(R) < 3:
            return 0.0
    return abs(_area2(R))


SEE_THROUGH = ("glass", "mirror")


def cull_hidden(A):
    """같은 평면에서 서로 마주 보며, 반대쪽 면 하나에 다 덮인 면을 지움 (덮는 면이 유리면 안 지움). 축 정렬 면만."""
    buckets = {}
    for mat, (vs, fs, us) in A.m.items():
        for fi, f in enumerate(fs):
            P = [vs[i] for i in f]
            n = Vector((0, 0, 0))
            for i in range(len(P)):
                a, b = P[i], P[(i + 1) % len(P)]
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.length < 1e-9:
                continue
            n.normalize()
            k = max(range(3), key=lambda i: abs(n[i]))
            if abs(n[k]) < 0.9999:
                continue
            o = [i for i in range(3) if i != k]
            P2 = _conv([(p[o[0]], p[o[1]]) for p in P])
            if P2 is None:
                continue
            bb = (min(p[0] for p in P2), max(p[0] for p in P2), min(p[1] for p in P2), max(p[1] for p in P2))
            buckets.setdefault((k, round(P[0][k], 3)), []).append((mat, fi, 1 if n[k] > 0 else -1, P2, bb, abs(_area2(P2))))
    kill = set()
    for lst in buckets.values():
        if len(lst) < 2:
            continue
        for f in lst:
            if f[5] < 1e-6:
                continue
            for g in lst:
                if g[2] == f[2] or g[0] in SEE_THROUGH:
                    continue
                a, b = f[4], g[4]
                if a[0] < b[0] - 1e-4 or a[1] > b[1] + 1e-4 or a[2] < b[2] - 1e-4 or a[3] > b[3] + 1e-4:
                    continue
                if _clip2(f[3], g[3]) >= f[5] * 0.995:
                    kill.add((f[0], f[1])); break
    for mat, (vs, fs, us) in list(A.m.items()):
        keep = [i for i in range(len(fs)) if (mat, i) not in kill]
        A.m[mat] = (vs, [fs[i] for i in keep], [us[i] for i in keep])
        if not keep:
            del A.m[mat]
    return len(kill)


CULL = True
CULLED = {}


# ---------------- 만들기 ----------------
def _col(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def build_shopstrip(seed=14):
    col = _col("ShopStrip")
    rep = []
    # 서쪽
    A = Acc("ShopW", ORIGINS["ShopW"]); rng = random.Random(seed)
    design_west(); shell(A, -668.0, -536.0)
    storefront(A, rng, -666.0, -618.0, [(-666.0, -656.0), (-632.0, -618.0)])
    shutter(A, -574.0, -538.0, FLOOR)
    collapsed_roof(A)
    back_door_leaves(A, rng, [(-624, -620), (-590, -586), (-545, -541)])
    for x in (-650.0, -606.0, -560.0):
        downpipe(A, x)
    props_west(A, rng)
    CULLED[A.name] = cull_hidden(A) if CULL else 0
    rep += A.finish(col)
    # 동쪽
    A = Acc("ShopE", ORIGINS["ShopE"]); rng = random.Random(seed + 1)
    design_east(); shell(A, -512.0, -372.0)
    storefront(A, rng, -510.0, -474.0, [(-510.0, -494.0), (-489.0, -474.0)])
    shutter(A, -470.0, -426.0, 6.5)
    storefront(A, rng, -422.0, -374.0, [(-422.0, -410.0), (-386.0, -374.0)])
    back_door_leaves(A, rng, [(-480, -476), (-432, -428), (-416, -412)])
    for x in (-500.0, -452.0, -420.0):
        downpipe(A, x)
    rear_stair(A)
    props_east(A, rng)
    CULLED[A.name] = cull_hidden(A) if CULL else 0
    rep += A.finish(col)
    # 정류장
    A = Acc("BusStop", ORIGINS["BusStop"]); rng = random.Random(seed + 2)
    bus_stop(A, rng)
    CULLED[A.name] = cull_hidden(A) if CULL else 0
    rep += A.finish(col)
    # 버스
    A = Acc("Bus", ORIGINS["Bus"]); rng = random.Random(seed + 3)
    bus(A, rng)
    CULLED[A.name] = cull_hidden(A) if CULL else 0
    rep += A.finish(col)
    tot = sum(t for _, t in rep)
    return "tris %d, max %d, culled %s | %s" % (tot, max(t for _, t in rep), CULLED, ", ".join("%s %d" % r for r in rep))


def export_shopstrip():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["ShopStrip"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ShopStrip.fbx"), use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(centers, open(os.path.join(OUT, "ShopStrip_centers.json"), "w"), indent=1)
    return "fbx %d objects" % len(obs)
