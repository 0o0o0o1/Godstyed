# 병원 앞 약국 (2026-12-08, Blender, exec → build_pharmacy())
# 먼저 hospital_props.py (Acc·shelf·cart·boxes·shards·flat_litter) 를 exec 해 둘 것. 덩굴은 grow_pharmacy() (map_overgrowth 먼저 exec).
# 결정(사용자): 1층 길모퉁이 약국 · 약탈당함. 블록아웃 Workspace.Pharmacy_Blockout 과 같은 배치 (docs/zones/Town_이어서할일.md 0-9).
# 좌표: 약국 로컬 (lx 동쪽, ly 위, lz 남쪽) = 월드 − (−402, 0.45, −80). 바닥판 x −19..19, z −20..20. Blender = (−lx, lz, ly).
#   Roblox 모델 원점 = 월드 (−402, 0.45, −80), 회전 없음.
# 껍데기: 병원 본관과 같은 "칸 격자" (상자 add/cut → 칸 재질 → 찬 칸/빈 칸 경계면만) → 안쪽 면·같은 평면 겹침이 생기지 않음.
#   남동 모서리 45° 깎은 벽(출입문)만 격자 밖에서 돌린 상자로 만듦: 양끝이 남·동 벽 두께 속에 묻히고, 위는 지붕 속(16.8), 밑은 바닥판 속(0.1).
# 재질(이름 끝 → Studio): ext 바깥벽 (맵 상가 SA, UV 9), trim 띠·창틀·난간 (상가 trim SA, UV 10), floor/plaster/ceil/roof = 병원 본관 SA 복사
#   (plaster v = (y−0.3)/16 → 걸레받이가 바닥에), metal, glass, sign/blade/prod = TextureID (scripts/pharmacy_textures.py), shutter 양면 Metal.
#   소품: metal/paint/wood/dark/paper/box/lamp = 기본 재질 + 색.
import bpy, bmesh, math, random, bisect
import numpy as np
from mathutils import Vector, Matrix

PH_ORIGIN = (-402.0, 0.45, -80.0)
FT, CH, RT, PT = 0.3, 16.3, 17.3, 19.3      # 바닥 윗면, 천장, 지붕 윗면, 난간 위
X0, X1, Z0, Z1 = -19.0, 19.0, -20.0, 20.0
CS = Vector((11.0, 0.0, 20.0))              # 깎은 모서리 바깥 시작점 (남쪽 벽 끝)
CT = Vector((1.0, 0.0, -1.0)).normalized()  # 깎은 벽 방향 (→ 동쪽 벽 끝 (19, 12))
CN = Vector((1.0, 0.0, 1.0)).normalized()   # 깎은 벽 바깥 법선
CL = 8.0 * math.sqrt(2.0)                   # 깎은 벽 길이 11.314
DOOR_U = (CL / 2 - 3.5, CL / 2 + 3.5)       # 출입문 (폭 7)
DOOR_H = 9.55
EXT, TRIM, SLAB, INT, METAL = 1, 2, 3, 4, 5
PMAT_RGB = {"ext": (0.62, 0.6, 0.56), "trim": (0.72, 0.71, 0.68), "floor": (0.75, 0.74, 0.7), "plaster": (0.85, 0.84, 0.8),
            "ceil": (0.88, 0.87, 0.84), "roof": (0.4, 0.4, 0.4), "metal": (0.45, 0.46, 0.47), "glass": (0.7, 0.8, 0.8),
            "sign": (0.2, 0.45, 0.3), "blade": (0.9, 0.9, 0.88), "prod": (0.9, 0.9, 0.9), "shutter": (0.55, 0.56, 0.57),
            "paint": (0.82, 0.83, 0.82), "wood": (0.55, 0.42, 0.3), "dark": (0.12, 0.12, 0.13), "paper": (0.86, 0.85, 0.8),
            "box": (0.62, 0.52, 0.38), "lamp": (0.95, 0.95, 0.92)}
UVSC = {"ext": (9.0, 9.0), "trim": (10.0, 10.0), "floor": (16.0, 16.0), "plaster": (16.0, 16.0), "ceil": (16.0, 16.0),
        "roof": (32.0, 32.0), "metal": (6.0, 6.0)}
PCOLS = []      # 충돌: (월드 cx, cy, cz, sx, sy, sz, yaw도)


def B(p):
    return Vector((-p[0], p[2], p[1]))


def chamfer_pt(u, y, w):
    p = CS + CT * u + CN * w
    return (p.x, y, p.z)


# ---------------- 메시 모음 (재질별, UV 직접) ----------------
class PAcc:
    def __init__(self):
        self.m = {}

    def face(self, mat, pts, uvs):
        vs, fs, us = self.m.setdefault(mat, ([], [], []))
        b = len(vs); vs.extend(pts); fs.append(list(range(b, b + len(pts)))); us.append(uvs)

    def finish(self, col, prefix="Pharmacy_"):
        out = []
        for mat, (vs, fs, us) in sorted(self.m.items()):
            name = prefix + mat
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
            c = PMAT_RGB.get(mat, (0.5, 0.5, 0.5))
            m = bpy.data.materials.get("PH_" + mat) or bpy.data.materials.new("PH_" + mat)
            m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
            out.append((name, sum(len(p.vertices) - 2 for p in me.polygons)))
        return out


def planar_uv(mat, bpts, nrm_b):
    """Blender 점 목록 + Blender 법선 → 재질 스케일 평면 UV. 세로 면은 u = 수평 접선, v = 높이."""
    su, sv = UVSC.get(mat, (4.0, 4.0))
    out = []
    if abs(nrm_b.z) > 0.7:
        for c in bpts:
            out.append((c.x / su, c.y / sv))
        return out
    t = Vector((-nrm_b.y, nrm_b.x, 0.0)).normalized()
    for c in bpts:
        v = c.z - (FT if mat == "plaster" else 0.0)
        out.append((c.dot(t) / su, v / sv))
    return out


def pface(A, mat, lpts, uv=None, away=None):
    """로컬 점(감는 방향 = 바깥에서 볼 때 반시계) → Blender 면 추가. away(로컬 점)가 있으면 그 점 반대쪽을 보게 뒤집음."""
    bp = [B(p) for p in lpts]
    n = (bp[1] - bp[0]).cross(bp[2] - bp[0])
    if n.length < 1e-9:
        return
    n.normalize()
    if away is not None and n.dot(sum(bp, Vector()) / len(bp) - B(away)) < 0:
        bp = bp[::-1]; n = -n
        if uv is not None:
            uv = uv[::-1]
    A.face(mat, bp, uv if uv is not None else planar_uv(mat, bp, n))


def lbox(A, mats, corners):
    """corners = 로컬 8점 [(u0,y0,w0)..] 순서 P(i,j,k) i=u, j=y, k=w. mats = dict 면 → 재질 (key: '-u','+u','-y','+y','-w','+w'). None 이면 안 만듦."""
    P = lambda i, j, k: corners[i * 4 + j * 2 + k]
    F = {"-u": ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), "+u": ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
         "-y": ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "+y": ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
         "-w": ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), "+w": ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))}
    ctr = sum((Vector(c) for c in corners), Vector()) / 8
    for key, f in F.items():
        mat = mats.get(key)
        if not mat:
            continue
        pts = [P(*v) for v in f]
        bp = [B(p) for p in pts]
        n = (bp[1] - bp[0]).cross(bp[2] - bp[0])
        if n.dot(sum(bp, Vector()) / 4 - B(tuple(ctr))) < 0:
            pts = pts[::-1]
        pface(A, mat, pts)


def cbox(A, mats, u0, u1, y0, y1, w0, w1):
    """깎은 모서리 틀 상자 (u 벽 따라, y 위, w 바깥 +)."""
    cs = []
    for u in (u0, u1):
        for y in (y0, y1):
            for w in (w0, w1):
                cs.append(chamfer_pt(u, y, w))
    lbox(A, mats, cs)


# ---------------- 격자 껍데기 ----------------
OPS = []


def add(m, x0, x1, y0, y1, z0, z1):
    OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cut(x0, x1, y0, y1, z0, z1):
    add(0, x0, x1, y0, y1, z0, z1)


S_WIN = [(-16.0, -9.0), (-6.0, 6.0)]        # 남쪽 진열창 x
E_WIN = [(-16.0, -8.0), (-4.0, 8.0)]        # 동쪽 창 z
WIN_Y = (2.55, 10.55)
BACK_DOOR = (-15.0, -11.0)                  # 서쪽 뒷문 z
STORE_DOOR = (-15.0, -11.0)                 # 창고 동쪽 문 z (x −3..−2)
DOOR_Y = 8.3


def design():
    OPS.clear()
    add(SLAB, X0, X1, 0.0, FT, Z0, Z1)                                  # 바닥판 (모서리 바깥 삼각형 = 출입 단)
    add(EXT, X0, X1, FT, CH, Z0, Z0 + 1)                                # 북
    add(EXT, X0, X0 + 1, FT, CH, Z0 + 1, Z1)                            # 서
    add(EXT, X0 + 1, CS.x, FT, CH, Z1 - 1, Z1)                          # 남 (깎은 곳까지)
    add(EXT, X1 - 1, X1, FT, CH, Z0 + 1, 12.0)                          # 동 (깎은 곳까지)
    add(SLAB, X0, X1, CH, RT, Z0, Z1)                                   # 지붕판 (모서리는 출입문 위 처마)
    for (a, b, c, d) in ((X0, X1, Z0, Z0 + 1), (X0, X0 + 1, Z0, Z1), (X0, X1, Z1 - 1, Z1), (X1 - 1, X1, Z0, Z1)):
        add(EXT, a, b, RT, PT, c, d)                                    # 난간
    for (a, b, c, d) in ((X0 - 0.15, X1 + 0.15, Z0 - 0.15, Z0 + 1.15), (X0 - 0.15, X0 + 1.15, Z0 - 0.15, Z1 + 0.15),
                         (X0 - 0.15, X1 + 0.15, Z1 - 1.15, Z1 + 0.15), (X1 - 1.15, X1 + 0.15, Z0 - 0.15, Z1 + 0.15)):
        add(TRIM, a, b, PT, PT + 0.3, c, d)                             # 난간 갓돌
    # 처마 띠 (지붕판 가장자리 둘레, 0.3 나옴)
    add(TRIM, X0 - 0.3, X1 + 0.3, CH - 0.1, RT + 0.1, Z0 - 0.3, Z0 + 0.5)
    add(TRIM, X0 - 0.3, X0 + 0.5, CH - 0.1, RT + 0.1, Z0 - 0.3, Z1 + 0.3)
    add(TRIM, X0 - 0.3, X1 + 0.3, CH - 0.1, RT + 0.1, Z1 - 0.5, Z1 + 0.3)
    add(TRIM, X1 - 0.5, X1 + 0.3, CH - 0.1, RT + 0.1, Z0 - 0.3, Z1 + 0.3)
    # 굽돌 (바깥 아래 띠, 0.2 나옴)
    add(TRIM, X0 - 0.2, X1 + 0.2, 0.0, 0.9, Z0 - 0.2, Z0 + 0.5)
    add(TRIM, X0 - 0.2, X0 + 0.5, 0.0, 0.9, Z0 - 0.2, Z1 + 0.2)
    add(TRIM, X0 - 0.2, CS.x, 0.0, 0.9, Z1 - 0.5, Z1 + 0.2)
    add(TRIM, X1 - 0.5, X1 + 0.2, 0.0, 0.9, Z0 - 0.2, 12.0)
    # 창 (남·동): 구멍 + 틀 + 바깥 창턱
    y0, y1 = WIN_Y
    for (a, b) in S_WIN:
        cut(a, b, y0, y1, Z1 - 1.3, Z1 + 0.3)
        for (p, q, r, s) in ((a, a + 0.3, y0, y1), (b - 0.3, b, y0, y1), (a, b, y0, y0 + 0.3), (a, b, y1 - 0.3, y1)):
            add(TRIM, p, q, r, s, Z1 - 0.75, Z1 - 0.2)
        if b - a > 9:
            add(TRIM, (a + b) / 2 - 0.15, (a + b) / 2 + 0.15, y0, y1, Z1 - 0.75, Z1 - 0.2)
        add(TRIM, a - 0.3, b + 0.3, y0 - 0.3, y0, Z1 - 0.2, Z1 + 0.45)
    for (a, b) in E_WIN:
        cut(X1 - 1.3, X1 + 0.3, y0, y1, a, b)
        for (p, q, r, s) in ((a, a + 0.3, y0, y1), (b - 0.3, b, y0, y1), (a, b, y0, y0 + 0.3), (a, b, y1 - 0.3, y1)):
            add(TRIM, X1 - 0.75, X1 - 0.2, r, s, p, q)
        if b - a > 9:
            add(TRIM, X1 - 0.75, X1 - 0.2, y0, y1, (a + b) / 2 - 0.15, (a + b) / 2 + 0.15)
        add(TRIM, X1 - 0.2, X1 + 0.45, y0 - 0.3, y0, a - 0.3, b + 0.3)
    # 남쪽 큰 창 셔터 통 (간판 아래) + 레일
    a, b = S_WIN[1]
    add(TRIM, a - 0.6, b + 0.6, y1 + 0.05, y1 + 0.85, Z1 - 0.2, Z1 + 0.85)
    for x in (a - 0.45, b + 0.05):
        add(METAL, x, x + 0.4, y0, y1 + 0.05, Z1 - 0.2, Z1 + 0.45)
    # 서쪽 뒷문 (진입로 쪽)
    a, b = BACK_DOOR
    cut(X0 - 0.3, X0 + 1.0, FT, DOOR_Y, a, b)
    add(SLAB, X0, X0 + 1.0, 0.0, FT, a, b)
    for (p, q, r, s) in ((a, a + 0.3, FT, DOOR_Y), (b - 0.3, b, FT, DOOR_Y), (a, b, DOOR_Y - 0.3, DOOR_Y)):
        add(TRIM, X0 - 0.15, X0 + 1.15, r, s, p, q)
    # 창고 벽 + 문
    add(INT, X0 + 1, -2.0, FT, CH, -5.0, -4.0)
    add(INT, -3.0, -2.0, FT, CH, Z0 + 1, -5.0)
    a, b = STORE_DOOR
    cut(-3.0, -2.0, FT, DOOR_Y, a, b)
    for (p, q, r, s) in ((a, a + 0.3, FT, DOOR_Y), (b - 0.3, b, FT, DOOR_Y), (a, b, DOOR_Y - 0.3, DOOR_Y)):
        add(TRIM, -3.15, -1.85, r, s, p, q)


def _grid():
    xs = sorted({round(v, 4) for o in OPS for v in (o[1], o[2])})
    ys = sorted({round(v, 4) for o in OPS for v in (o[3], o[4])})
    zs = sorted({round(v, 4) for o in OPS for v in (o[5], o[6])})
    xs, ys, zs = np.array(xs), np.array(ys), np.array(zs)
    G = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in OPS:
        i0, i1 = np.searchsorted(xs, round(x0, 4)), np.searchsorted(xs, round(x1, 4))
        j0, j1 = np.searchsorted(ys, round(y0, 4)), np.searchsorted(ys, round(y1, 4))
        k0, k1 = np.searchsorted(zs, round(z0, 4)), np.searchsorted(zs, round(z1, 4))
        G[i0:i1, j0:j1, k0:k1] = m
    return xs, ys, zs, G


def _inside(cx, cy, cz):
    return (cx > X0 + 0.99) & (cx < X1 - 0.99) & (cz > Z0 + 0.99) & (cz < Z1 - 0.99) & (cy > FT - 0.01) & (cy < CH + 0.01) & (cx + cz < 29.7)


FM = {1: "ext", 2: "trim", 3: "floor", 4: "plaster", 5: "roof", 6: "metal", 7: "ceil"}


def _face_mat(cell, axis_sign, ex, ey, ez):
    out = np.zeros(cell.shape, dtype=np.int32)
    ins = np.broadcast_to(_inside(ex, ey, ez), cell.shape)
    up, down = axis_sign == 2, axis_sign == 3
    out[cell == TRIM] = 2
    out[cell == METAL] = 6
    out[cell == INT] = 4
    e = cell == EXT
    if up:
        out[e] = 1
    else:
        out[e & ins] = 4; out[e & ~ins] = 1
    s = cell == SLAB
    if up:
        roof = np.broadcast_to(ey, cell.shape) > RT - 0.2
        out[s & roof] = 5; out[s & ~roof] = 3
    elif down:
        out[s] = 7
    else:
        out[s] = 1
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


def grid_faces(xs, ys, zs, G):
    quads = []
    cx = (xs[:-1] + xs[1:]) / 2; cy = (ys[:-1] + ys[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2
    nx, ny, nz = G.shape
    P = np.zeros((nx + 2, ny + 2, nz + 2), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = G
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
                if axis == 1 and sgn == -1 and abs(c) < 1e-6:
                    continue
                cellm = np.where(mask, cell, 0)
                if axis == 0:
                    ex = nbc(cx, nb_i); ey = cy[:, None]; ez = cz[None, :]
                elif axis == 1:
                    ex = cx[:, None]; ey = nbc(cy, nb_i); ez = cz[None, :]
                else:
                    ex = cx[:, None]; ey = cy[None, :]; ez = nbc(cz, nb_i)
                fm = _face_mat(cellm, axis * 2 + (0 if sgn > 0 else 1), ex, ey, ez)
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
                    quads.append((pts, tuple(nrm), FM[key]))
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


def shell_to_acc(A):
    design()
    xs, ys, zs, G = _grid()
    polys = fix_tj(grid_faces(xs, ys, zs, G))
    for poly, nrm, fm in polys:
        bp = [B(p) for p in poly]
        want = B(nrm)
        nw = Vector((0, 0, 0))
        for i in range(len(bp)):
            a, b = bp[i], bp[(i + 1) % len(bp)]
            nw += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if nw.dot(want) < 0:
            bp = bp[::-1]
        A.face(fm, bp, planar_uv(fm, bp, want))
    return xs, ys, zs, G


def chamfer(A):
    """남동 모서리 깎은 벽 + 출입문 틀 + 굽돌."""
    a, b = DOOR_U
    side = {"-u": "ext", "+u": "ext", "-y": None, "+y": None, "-w": "plaster", "+w": "ext"}
    cbox(A, dict(side, **{"-u": None, "+u": "trim"}), 0.0, a, 0.1, 16.8, -1.0, 0.0)
    cbox(A, dict(side, **{"-u": "trim", "+u": None}), b, CL, 0.1, 16.8, -1.0, 0.0)
    cbox(A, dict(side, **{"-u": None, "+u": None, "-y": "trim"}), a, b, DOOR_H, 16.8, -1.0, 0.0)
    T6 = {k: "trim" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}
    cbox(A, T6, a - 0.15, a + 0.3, 0.15, DOOR_H + 0.2, -0.9, 0.15)         # 문틀 (벽 속으로 0.15 묻힘)
    cbox(A, T6, b - 0.3, b + 0.15, 0.15, DOOR_H + 0.2, -0.9, 0.15)
    cbox(A, T6, a - 0.05, b + 0.05, DOOR_H - 0.3, DOOR_H + 0.15, -0.8, 0.22)
    cbox(A, T6, a + 0.25, b - 0.25, 0.22, FT + 0.06, -0.85, 0.05)            # 문턱 (바닥 위 0.06, 문틀 속으로 묻힘)
    for (u0, u1) in ((0.0, a - 0.08), (b + 0.08, CL)):                        # 굽돌 (끝은 문틀 속)
        cbox(A, dict(T6, **{"-y": None}), u0, u1, 0.2, 0.9, -0.3, 0.27)
    # 문 위 작은 간판 대신 번지수 판
    cbox(A, T6, CL / 2 - 1.2, CL / 2 + 1.2, 11.2, 12.4, -0.1, 0.12)


def signs(A):
    """간판 띠 (남·동, 앞면 sign 텍스처 0..1), 모서리 돌출 간판 (blade)."""
    y0, y1 = 11.55, 14.55
    def band(p0, p1, out_n, depth=0.45):
        # p0→p1 = 바깥에서 볼 때 왼→오, out_n = 바깥 법선 (로컬 x,z)
        p0 = Vector((p0[0], 0, p0[1])); p1 = Vector((p1[0], 0, p1[1])); n = Vector((out_n[0], 0, out_n[1]))
        back, front = -0.1, depth
        def P(t, y, w):
            q = p0 + (p1 - p0) * t + n * w
            return (q.x, y, q.z)
        ctr = P(0.5, (y0 + y1) / 2, (back + front) / 2)
        pface(A, "sign", [P(0, y0, front), P(1, y0, front), P(1, y1, front), P(0, y1, front)], [(0, 0), (1, 0), (1, 1), (0, 1)])
        g = [(0.02, 0.02)] * 4
        pface(A, "sign", [P(0, y1, back), P(0, y1, front), P(1, y1, front), P(1, y1, back)], g, away=ctr)
        pface(A, "sign", [P(0, y0, back), P(1, y0, back), P(1, y0, front), P(0, y0, front)], g, away=ctr)
        pface(A, "sign", [P(0, y0, back), P(0, y0, front), P(0, y1, front), P(0, y1, back)], g, away=ctr)
        pface(A, "sign", [P(1, y0, back), P(1, y1, back), P(1, y1, front), P(1, y0, front)], g, away=ctr)
    band((-17.0, 20.0), (9.0, 20.0), (0, 1))
    band((19.0, 10.0), (19.0, -18.0), (1, 0))
    # 돌출 간판: 깎은 벽 가운데에서 바깥(CN)으로 팔, 아래 매달린 광고판 (면 = ±CT)
    um = CL / 2
    MET = {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}
    cbox(A, MET, um - 0.15, um + 0.15, 14.3, 14.6, -0.3, 3.6)                 # 팔 (벽 속으로 0.3)
    cbox(A, MET, um - 0.3, um + 0.3, 13.9, 15.0, -0.2, 0.25)                  # 벽 받침
    for w in (0.9, 3.0):
        cbox(A, MET, um - 0.06, um + 0.06, 13.3, 14.32, w - 0.06, w + 0.06)   # 고리
    # 광고판: u 두께 0.6, w 0.45..3.45, y 10.3..13.3
    u0, u1, w0, w1, b0, b1 = um - 0.3, um + 0.3, 0.45, 3.45, 10.3, 13.3
    def Q(u, y, w):
        return chamfer_pt(u, y, w)
    bc = Q(um, (b0 + b1) / 2, (w0 + w1) / 2)
    pface(A, "blade", [Q(u1, b0, w1), Q(u1, b0, w0), Q(u1, b1, w0), Q(u1, b1, w1)], [(0, 0), (1, 0), (1, 1), (0, 1)], away=bc)
    pface(A, "blade", [Q(u0, b0, w0), Q(u0, b0, w1), Q(u0, b1, w1), Q(u0, b1, w0)], [(0, 0), (1, 0), (1, 1), (0, 1)], away=bc)
    cbox(A, {"-y": "metal", "+y": "metal", "-w": "metal", "+w": "metal"}, u0 - 0.02, u1 + 0.02, b0 - 0.12, b1 + 0.12, w0 - 0.12, w1 + 0.12)


# ---------------- 소품 ----------------
def tf(x, z, yaw=0.0, y=0.0):
    """소품 로컬 (x 앞, y 왼쪽, z 위) → Blender. yaw = 앞방향 각 (0 = +x 동쪽, 90 = −z 북쪽)."""
    return Matrix.Translation(B((x, y, z))) @ Matrix.Rotation(math.radians(180.0 + yaw), 4, 'Z')


def col_box(x, z, sx, sz, h, y=0.0, yaw=0.0):
    PCOLS.append((PH_ORIGIN[0] + x, PH_ORIGIN[1] + y + h / 2, PH_ORIGIN[2] + z, sx, h, sz, yaw))


def pbox(PA, mat, M, c, s, bottom=True, uvs=None):
    """PAcc 에 상자 (Blender 행렬 M, 소품 로컬 c, s). uvs: 면별 UV 함수 (key → 4 uv) 없으면 평면 투영(4 스터드)."""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    P = lambda i, j, k: M @ Vector((c[0] + (hx if i else -hx), c[1] + (hy if j else -hy), c[2] + (hz if k else -hz)))
    F = {"-x": ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), "+x": ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
         "-y": ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "+y": ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
         "-z": ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), "+z": ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))}
    for key, f in F.items():
        if key == "-z" and not bottom:
            continue
        pts = [P(*v) for v in f]
        if uvs and key in uvs:
            uv = uvs[key]
        else:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-9:
                continue
            n.normalize()
            ax = max(range(3), key=lambda i: abs(n[i]))
            uv = [((p.y, p.z) if ax == 0 else ((p.x, p.z) if ax == 1 else (p.x, p.y))) for p in pts]
            uv = [(a / 4.0, b / 4.0) for a, b in uv]
        PA.face(mat, pts, uv)


def prod(PA, M, c, s, rng, front="+x", bottom=False):
    """약 상자: 앞면 = 아틀라스 칸 (행 0..6), 나머지 = 마지막 줄 단색 칸 한 점."""
    r, cc = rng.randrange(7), rng.randrange(8)
    u0, u1 = cc / 8 + 0.004, (cc + 1) / 8 - 0.004
    v1, v0 = 1 - r / 8 - 0.004, 1 - (r + 1) / 8 + 0.004
    sc = rng.randrange(8); pu, pv = (sc + 0.5) / 8, 0.5 / 8
    solid = [(pu, pv)] * 4
    # 면 점 순서별 UV: 앞면이 똑바로 보이게 (아래-왼, ...)
    face_uv = {"+x": [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], "-x": [(u1, v0), (u1, v1), (u0, v1), (u0, v0)],
               "+y": [(u1, v0), (u1, v1), (u0, v1), (u0, v0)], "-y": [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]}
    uvs = {k: solid for k in ("-x", "+x", "-y", "+y", "-z", "+z")}
    uvs[front] = face_uv[front]
    pbox(PA, "prod", M, c, s, bottom=bottom, uvs=uvs)


def gondola(PA, A, M, rng, L=14.0, loot=0.5, sides=(1, -1), H=6.0):
    """양면 진열대 (로컬 x = 길이, y = 양옆, z 위). 뒤판·밑판·선반 4단·끝판. loot = 비어 있는 비율."""
    pbox(PA, "paint", M, (0, 0, 0.3), (L - 0.3, 2.8, 0.6), bottom=False)
    pbox(PA, "paint", M, (0, 0, (H - 0.15 + 0.5) / 2), (L - 0.3, 0.2, H - 0.15 - 0.5))
    for sx in (-1, 1):
        pbox(PA, "paint", M, (sx * (L / 2 - 0.1), 0, H / 2), (0.2, 3.0, H), bottom=False)
    for sy in sides:
        for i, z in enumerate((1.7, 3.0, 4.3, 5.6) if H > 5 else (1.7, 3.0)):
            ok = rng.random() > 0.12 * loot
            if ok:
                pbox(PA, "metal", M, (0, sy * 0.8, z), (L - 0.5, 1.3, 0.08))
            else:   # 떨어진 선반: 한쪽이 처짐
                Mt = M @ Matrix.Translation((0, sy * 0.8, z - 0.5)) @ Matrix.Rotation(math.radians(sy * rng.uniform(15, 30)), 4, 'X')
                pbox(PA, "metal", Mt, (0, 0, 0), (L - 0.5, 1.3, 0.08))
                continue
            x = -L / 2 + 0.4
            while x < L / 2 - 0.9:
                w = rng.uniform(0.5, 0.9); h = rng.uniform(0.5, 1.0); d = rng.uniform(0.5, 1.0)
                if rng.random() > loot and x + w < L / 2 - 0.3:
                    Mi = M @ Matrix.Translation((x + w / 2, sy * (0.25 + d / 2 + rng.uniform(0, 0.2)), z + 0.04 + h / 2 - 0.03)) @ Matrix.Rotation(math.radians(rng.uniform(-8, 8)), 4, 'Z')
                    prod(PA, Mi, (0, 0, 0), (w, d, h), rng, front="+y" if sy > 0 else "-y")
                x += w + rng.uniform(0.05, 0.35)
    return (L, 3.0, H)


def gondola_fallen(PA, A, M, rng, L=12.0):
    """넘어진 진열대: 옆으로 누움 (뒤판이 거의 수평), 한쪽 끝이 바닥에."""
    """선반 쪽(+y)이 위를 보게 누움 → 빈 선반 칸이 보이고, 쏟아진 약 상자는 litter 로 둘레에."""
    Mt = M @ Matrix.Translation((0, 0, 1.82)) @ Matrix.Rotation(math.radians(84), 4, 'X') @ Matrix.Translation((0, 0, -3.0))
    gondola(PA, A, Mt, rng, L=L, loot=1.0, sides=(1,))
    return (L, 6.5, 3.2)


def wall_shelf(PA, A, M, rng, L=18.0, H=7.0, loot=0.6):
    """벽 선반 (한 면, 앞 = 로컬 +x). 뒤판은 벽에서 0.15 떨어짐."""
    pbox(PA, "paint", M, (-0.7, 0, (H - 0.15) / 2), (0.2, L - 0.3, H - 0.15))
    pbox(PA, "paint", M, (0.075, 0, 0.3), (1.55, L - 0.3, 0.6), bottom=False)
    for sy in (-1, 1):
        pbox(PA, "paint", M, (0.1, sy * (L / 2 - 0.1), H / 2), (1.6, 0.2, H), bottom=False)
    for z in (1.8, 3.1, 4.4, 5.7):
        pbox(PA, "metal", M, (0.15, 0, z), (1.4, L - 0.5, 0.08))
        y = -L / 2 + 0.4
        while y < L / 2 - 0.9:
            w = rng.uniform(0.5, 0.9); h = rng.uniform(0.5, 1.0); d = rng.uniform(0.5, 0.9)
            if rng.random() > loot and y + w < L / 2 - 0.3:
                Mi = M @ Matrix.Translation((-0.4 + d / 2 + rng.uniform(0, 0.2), y + w / 2, z + 0.04 + h / 2 - 0.03)) @ Matrix.Rotation(math.radians(rng.uniform(-8, 8)), 4, 'Z')
                prod(PA, Mi, (0, 0, 0), (d, w, h), rng, front="+x")
            y += w + rng.uniform(0.05, 0.35)
    return (1.8, L, H)


def counter(PA, A, M, rng, L=12.0):
    """계산대 한 토막 (앞 = 로컬 +x 손님 쪽). 높이 3.6, 깊이 2."""
    pbox(PA, "wood", M, (0, 0, 1.75), (1.8, L, 3.5), bottom=False)
    pbox(PA, "trim_dark", M, (0.05, 0, 3.58), (2.2, L + 0.2, 0.2))
    pbox(PA, "paint", M, (0.95, 0, 1.7), (0.12, L - 0.4, 2.6))           # 앞 판 (색 띠, 몸통 속 0.01)
    return (2.2, L, 3.7)


def register(PA, A, M, rng):
    pbox(PA, "dark", M, (0, 0, 0.25), (1.4, 1.6, 0.5), bottom=False)
    Mt = M @ Matrix.Translation((0.2, 0, 0.6)) @ Matrix.Rotation(math.radians(-25), 4, 'Y')
    pbox(PA, "dark", Mt, (0, 0, 0.25), (0.9, 1.2, 0.5))
    pbox(PA, "metal", M, (0.95, 0, 0.18), (0.6, 1.2, 0.3))               # 열린 돈통
    return (2.0, 1.6, 1.0)


def drawer_cab(PA, A, M, rng, L=17.0, H=8.0):
    """약장: 아래 서랍 칸 (일부 열림·빠짐), 위 유리문 선반 (문 열림). 앞 = 로컬 +x, 깊이 1.6."""
    pbox(PA, "wood", M, (-0.75, 0, (H - 0.15) / 2), (0.15, L - 0.3, H - 0.15))   # 뒤판
    for sy in (-1, 1):
        pbox(PA, "wood", M, (0.0375, sy * (L / 2 - 0.1), H / 2), (1.525, 0.2, H), bottom=False)
    pbox(PA, "wood", M, (0, 0, H - 0.15), (1.5, L - 0.3, 0.2))
    pbox(PA, "wood", M, (0, 0, 0.2), (1.5, L - 0.3, 0.4), bottom=False)
    pbox(PA, "wood", M, (0, 0, 3.6), (1.5, L - 0.5, 0.12))
    ncol = int((L - 0.4) // 1.3)
    dw = (L - 0.4) / ncol
    for i in range(ncol):
        for j in range(5):
            y = -L / 2 + 0.2 + dw * (i + 0.5); z = 0.4 + 0.62 * j + 0.31
            r = rng.random()
            if r < 0.12:
                continue                                                  # 빠진 서랍 (구멍)
            out = rng.uniform(0.6, 1.3) if r < 0.4 else 0.0
            pbox(PA, "wood_l", M, (0.75 + out, y, z), (0.08, dw - 0.08, 0.54))
            if out > 0:
                for sy in (-1, 1):
                    pbox(PA, "wood_l", M, (0.75 + out - 0.6, y + sy * (dw / 2 - 0.1), z - 0.05), (1.2, 0.06, 0.4))
    for z in (5.0, 6.4):
        pbox(PA, "wood", M, (0, 0, z), (1.45, L - 0.5, 0.08))
        y = -L / 2 + 0.4
        while y < L / 2 - 0.8:
            w = rng.uniform(0.4, 0.8); h = rng.uniform(0.4, 0.9)
            if rng.random() > 0.7:
                Mi = M @ Matrix.Translation((-0.2, y + w / 2, z + 0.04 + h / 2 - 0.03)) @ Matrix.Rotation(math.radians(rng.uniform(-10, 10)), 4, 'Z')
                prod(PA, Mi, (0, 0, 0), (0.7, w, h), rng, front="+x")
            y += w + rng.uniform(0.1, 0.5)
    # 유리문: 몇 짝은 활짝 열림
    nd = int(L // 3.4); dd = (L - 0.4) / nd
    for i in range(nd):
        y = -L / 2 + 0.2 + dd * i
        ang = rng.choice([0, 0, 70, 110, 95])
        hinge = (0.8, y if i % 2 == 0 else y + dd)
        sgn = 1 if i % 2 == 0 else -1
        Mh = M @ Matrix.Translation((hinge[0], hinge[1], 0)) @ Matrix.Rotation(math.radians(-sgn * ang), 4, 'Z')
        pbox(PA, "wood", Mh, (0.05, sgn * dd / 2, 5.8), (0.08, dd - 0.06, 4.1))
    return (1.7, L, H)


def lamp_fix(PA, A, x, z, hang=False, rng=None):
    """천장 형광등 (천장 속 0.1 묻힘). hang = 한쪽 줄만 남아 늘어짐."""
    if not hang:
        M = tf(x, z, 0.0, CH - 0.35)
        pbox(PA, "metal", M, (0, 0, 0.25), (4.2, 1.3, 0.5))
        pbox(PA, "lamp", M, (0, 0, 0.0), (3.9, 1.05, 0.2))
        return
    # 동쪽 끝은 천장에 붙어 있고 서쪽 끝이 떨어져 35° 처짐 + 끝을 잡은 사슬
    ang = math.radians(35)
    d = Vector((-math.cos(ang), -math.sin(ang), 0.0)); up = Vector((-math.sin(ang), math.cos(ang), 0.0)); wz = Vector((0, 0, 1.0))
    A0 = Vector((x + 2.0, CH + 0.12, z))
    def bx(u0, u1, h0, h1, w0, w1, mat):
        cs = []
        for u in (u0, u1):
            for h in (h0, h1):
                for w in (w0, w1):
                    q = A0 + d * u + up * h + wz * w; cs.append((q.x, q.y, q.z))
        lbox(PA, {k: mat for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)
    bx(0.0, 4.2, -0.5, 0.0, -0.65, 0.65, "metal")
    bx(0.15, 4.05, -0.62, -0.42, -0.52, 0.52, "lamp")
    end = A0 + d * 4.0
    yy = end.y - 0.05
    while yy < CH - 0.1:
        q = (end.x, yy + 0.19, end.z)
        lbox(PA, {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")},
             [(q[0] + sx * 0.04, q[1] + sy * 0.18, q[2] + sz * 0.04) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
        yy += 0.42


def litter_prod(PA, rng, x0, x1, z0, z1, n):
    k = 0
    while k < n:
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if blocked(x, z):
            continue
        k += 1
        w, d, h = rng.uniform(0.5, 0.9), rng.uniform(0.5, 0.9), rng.uniform(0.3, 0.6)
        lie = rng.random() < 0.6
        M = tf(x, z, rng.uniform(0, 360), FT - 0.03)
        if lie:
            M = M @ Matrix.Rotation(-math.radians(rng.uniform(84, 96)), 4, 'Y')
            prod(PA, M, (h / 2, 0, 0), (h, w, d), rng, front=rng.choice(["+y", "-y"]), bottom=True)
        else:
            prod(PA, M, (0, 0, h / 2), (w, d, h), rng, front="+x")


def window_glass(PA, rng, broken):
    """창 유리: broken 이면 틀 가장자리에 남은 삼각 조각만."""
    y0, y1 = WIN_Y[0] + 0.3, WIN_Y[1] - 0.3
    panes = []
    for (a, b), br in zip(S_WIN, broken[:2]):
        segs = [(a + 0.3, (a + b) / 2 - 0.15), ((a + b) / 2 + 0.15, b - 0.3)] if b - a > 9 else [(a + 0.3, b - 0.3)]
        for s in segs:
            panes.append(("S", s, br))
    for (a, b), br in zip(E_WIN, broken[2:]):
        segs = [(a + 0.3, (a + b) / 2 - 0.15), ((a + b) / 2 + 0.15, b - 0.3)] if b - a > 9 else [(a + 0.3, b - 0.3)]
        for s in segs:
            panes.append(("E", s, br))
    for side, (p, q), br in panes:
        def P(t, y, w):
            if side == "S":
                return (p + (q - p) * t, y, Z1 - 0.475 + w)
            return (X1 - 0.475 + w, y, q - (q - p) * t)
        th = 0.05
        if not br:
            # 온전한 판: 틀 속으로 0.1 묻힘
            corners = []
            for t in (-0.1 / (q - p), 1 + 0.1 / (q - p)):
                for y in (y0 - 0.1, y1 + 0.1):
                    for w in (-th, th):
                        corners.append(P(t, y, w))
            lbox(PA, {k: "glass" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, corners)
            continue
        # 깨진 판: 가장자리 삼각 조각 5~9 (서로 겹치지 않게)
        boxes_ = []
        for _ in range(rng.randint(5, 9)):
            edge = rng.choice(["l", "r", "b", "t"])
            if edge in "lr":
                t0 = 0.0 if edge == "l" else 1.0
                ya = rng.uniform(y0, y1 - 1.0); yb = ya + rng.uniform(0.6, 2.2)
                tip = (abs(t0 - rng.uniform(0.08, 0.35)), rng.uniform(ya, yb))
                tri = [(t0 + (-0.02 if t0 == 0 else 0.02), ya), (t0 + (-0.02 if t0 == 0 else 0.02), min(yb, y1)), tip]
            else:
                yy = y0 if edge == "b" else y1
                ta = rng.uniform(0.0, 0.8); tb = ta + rng.uniform(0.1, 0.3)
                tip = (rng.uniform(ta, tb), yy + (1 if edge == "b" else -1) * rng.uniform(0.4, 1.6))
                yy2 = yy + (-0.1 if edge == "b" else 0.1)
                tri = [(ta, yy2), (min(tb, 1.0), yy2), tip]
            bb = (min(t for t, _ in tri), max(t for t, _ in tri), min(y for _, y in tri), max(y for _, y in tri))
            if any(not (bb[1] < o[0] or o[1] < bb[0] or bb[3] < o[2] or o[3] < bb[2]) for o in boxes_):
                continue
            boxes_.append(bb)
            dw = rng.uniform(-0.04, 0.04)
            lo = [B(P(t, y, -th + dw)) for t, y in tri]; hi = [B(P(t, y, th * 0.6 + dw)) for t, y in tri]
            mid = sum(lo + hi, Vector()) / 6
            def F(pts):
                n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
                if n.dot(sum(pts, Vector()) / len(pts) - mid) < 0:
                    pts = pts[::-1]
                PA.face("glass", pts, [(0, 0)] * len(pts))
            F(hi); F(lo)
            for i in range(3):
                j = (i + 1) % 3
                F([lo[i], lo[j], hi[j], hi[i]])


def shutter(PA, rng):
    """남쪽 큰 창 반쯤 내려온 셔터: 가로 골 철판, 왼쪽이 더 내려오고 아래 끝이 바깥으로 휨 + 찌그러짐 (양면 재질)."""
    a, b = S_WIN[1]
    xa, xb = a - 0.25, b + 0.25
    top = WIN_Y[1] + 0.3
    nu, nv = 36, 40
    def bottom(t):
        return 5.0 + 1.8 * t + 0.25 * math.sin(t * 9.0)
    pts = {}
    for i in range(nu + 1):
        t = i / nu; x = xa + (xb - xa) * t
        yb = bottom(t)
        for j in range(nv + 1):
            s = j / nv; y = top + (yb - top) * s
            z = Z1 + 0.25 + 0.06 * abs(math.sin(math.pi * (top - y) / 0.4))
            z += 0.9 * max(0.0, s - 0.75) ** 2 * 16 * (1.0 - 0.6 * t)                    # 아래 끝 바깥으로 휨
            dx, dy = x - 1.8, y - 7.4
            z -= 0.45 * math.exp(-(dx * dx + dy * dy) / 1.6)                             # 안쪽으로 찌그러진 자리
            pts[i, j] = B((x, y, z))
    for i in range(nu):
        for j in range(nv):
            q = [pts[i, j], pts[i + 1, j], pts[i + 1, j + 1], pts[i, j + 1]]
            PA.face("shutter", q, [(i / 6.0, j / 6.0), ((i + 1) / 6.0, j / 6.0), ((i + 1) / 6.0, (j + 1) / 6.0), (i / 6.0, (j + 1) / 6.0)])
    # 아래 끝 보강 막대
    for i in range(nu):
        t0, t1 = i / nu, (i + 1) / nu
        p0, p1 = pts[i, nv], pts[i + 1, nv]
        A_ = [p0 + Vector((0, 0, -0.1)), p1 + Vector((0, 0, -0.1)), p1 + Vector((0, 0, 0.1)), p0 + Vector((0, 0, 0.1))]
        PA.face("shutter", A_, [(0, 0)] * 4)


def front_doors(PA, rng):
    """깎은 벽 유리문 2짝: 왼쪽은 유리 없이 바깥으로 70° 열림, 오른쪽은 닫힘(유리 있음)."""
    a, b = DOOR_U
    wd = (b - a - 0.7) / 2
    def leaf(hu, sgn, ang, glass):
        # 경첩 (u=hu, w=−0.5), 문 방향 = sgn·CT, ang 만큼 바깥(CN)으로 돌림
        hp = Vector(chamfer_pt(hu, 0, -0.5))
        dirv = (CT * sgn) * math.cos(math.radians(ang)) + CN * math.sin(math.radians(ang))
        nrm = Vector((-dirv.z, 0, dirv.x))
        def P(s, y, w):
            q = hp + dirv * s + nrm * w
            return (q.x, y, q.z)
        def bx(s0, s1, y0, y1, w0, w1, mat):
            cs = [P(s, y, w) for s in (s0, s1) for y in (y0, y1) for w in (w0, w1)]
            lbox(PA, {k: mat for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)
        y0, y1 = FT + 0.15, DOOR_H - 0.35
        bx(0.0, 0.3, y0, y1, -0.1, 0.1, "metal"); bx(wd - 0.3, wd, y0, y1, -0.1, 0.1, "metal")
        bx(0.28, wd - 0.28, y0 + 0.02, y0 + 0.6, -0.08, 0.08, "metal"); bx(0.28, wd - 0.28, y1 - 0.4, y1 - 0.02, -0.08, 0.08, "metal")
        bx(0.28, wd - 0.28, 4.2, 4.5, -0.11, 0.11, "metal")                       # 손잡이 막대
        if glass:
            bx(0.25, wd - 0.25, y0 + 0.55, y1 - 0.35, -0.02, 0.02, "glass")
    leaf(a + 0.35, 1, 70, False)
    leaf(b - 0.35, -1, 0, True)


def back_door(PA):
    """서쪽 뒷문: 철문 짝, 창고 안으로 100° 열림 (경첩 z −15)."""
    a, b = BACK_DOOR
    hp = Vector((X0 + 0.5, 0, a))
    ang = math.radians(100)
    d = Vector((math.sin(ang), 0, math.cos(ang)))          # 닫힘 (0,0,1) → 열림
    n = Vector((d.z, 0, -d.x))
    cs = []
    for s in (0.15, 3.85):
        for y in (FT + 0.1, DOOR_Y - 0.4):
            for w in (-0.08, 0.08):
                q = hp + d * s + n * w; cs.append((q.x, y, q.z))
    lbox(PA, {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)


def place(PA, A, fn, x, z, yaw=0.0, y=FT, sink=0.03, collide=True, h_scale=0.92, **kw):
    M = tf(x, z, yaw, y - sink)
    L, Wd, H = fn(PA, A, M, A.rng, **kw)
    if collide:
        a = math.radians(yaw)
        sx = abs(L * math.cos(a)) + abs(Wd * math.sin(a)); sz = abs(L * math.sin(a)) + abs(Wd * math.cos(a))
        col_box(x, z, sx, sz, H * h_scale, y)
    return (L, Wd, H)


def hp_wrap(fn):
    """hospital_props 소품 (A, M, rng) → (PA, A, M, rng) 꼴."""
    def g(PA, A, M, rng, **kw):
        return fn(A, M, rng, **kw)
    return g


def acc_to_pacc(A, PA):
    for (k, mat), (vs, fs) in A.parts.items():
        for f in fs:
            pts = [vs[i] for i in f]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            ax = max(range(3), key=lambda i: abs(n[i])) if n.length > 1e-9 else 2
            uv = [((p.y, p.z) if ax == 0 else ((p.x, p.z) if ax == 1 else (p.x, p.y))) for p in pts]
            PA.face(mat, pts, [(a / 4.0, b / 4.0) for a, b in uv])
    A.parts = {}


def props(PA, A, rng):
    # --- 판매대 ---
    place(PA, A, gondola, -9.0, 3.5, 0, L=14.0, loot=0.55)
    place(PA, A, gondola, -10.0, 11.5, 0, L=12.0, loot=0.7)
    place(PA, A, gondola_fallen, 4.0, 10.0, 90, L=10.0)
    place(PA, A, wall_shelf, -17.05, 9.0, 0, L=17.6, loot=0.65)
    # --- 계산대 (손님 쪽 = 남) ---
    place(PA, A, counter, 6.0, -3.0, -90, L=12.0)                       # 앞 z −4..−2, x 0..12
    place(PA, A, counter, 11.0, -7.05, 0, L=5.6)                        # 옆 x 10..12, z −10..−4 (앞 계산대와 0.05 띄움)
    place(PA, A, register, 7.5, -3.2, -90, y=FT + 3.7, collide=False)
    # --- 약제실 (계산대 뒤) ---
    place(PA, A, drawer_cab, 8.0, -18.05, -90, L=17.4)
    place(PA, A, hp_wrap(cart), 5.5, -12.0, 15)
    place(PA, A, hp_wrap(boxes), 15.0, -15.0, 0)
    # --- 창고 ---
    place(PA, A, hp_wrap(shelf), -15.4, -17.85, 0, L=5.0)                # 길이 = 로컬 x → yaw 0 이면 동서
    place(PA, A, hp_wrap(shelf), -9.4, -17.85, 0, L=5.0)
    place(PA, A, hp_wrap(shelf), -16.85, -7.9, 90, L=5.0)
    place(PA, A, hp_wrap(boxes), -9.5, -10.5, 20)
    # --- 바닥 어지름 ---
    litter_prod(PA, rng, -15.5, -2, 6.0, 9.0, 14)
    litter_prod(PA, rng, 7.8, 16, 4.0, 18.0, 16)
    litter_prod(PA, rng, -1.8, 0.4, 6.0, 15.0, 5)
    litter_prod(PA, rng, -15, -5, 14.5, 18, 8)
    litter_prod(PA, rng, 9.0, 16, -16, -11, 6)
    litter_prod(PA, rng, 1.0, 9.4, -9.0, -5.0, 6)
    litter_prod(PA, rng, -13, 0, -1.0, 1.2, 6)
    for _ in range(26):
        x, z = rng.uniform(-16, 16), rng.uniform(-3, 18)
        if blocked(x, z):
            continue
        flat_litter(A, tf(x, z, 0, FT), rng, "paper", (rng.uniform(0.6, 1.1), rng.uniform(0.8, 1.3)), 0.03)
    for (x, z) in ((-12.5, 18.0), (0.0, 17.8), (-5.0, 22.0), (2.5, 21.5), (16.6, 2.0), (21.5, 2.0)):
        shards(A, tf(x, z, rng.uniform(0, 90), FT if (x < 18.5 and z < 19.5) else 0.0), rng, rng.randint(6, 10))
    # --- 천장등 ---
    for (x, z) in ((-9.0, 7.5), (2.0, 7.5), (-9.0, 15.5), (12.0, 0.0), (8.0, -12.0), (-10.0, -12.0)):
        lamp_fix(PA, A, x, z)
    lamp_fix(PA, A, 3.0, 15.5, hang=True)
    # --- 바깥 ---
    place(PA, A, bin_, 22.0, 22.0, 30, y=0.0)
    place(PA, A, aframe, 21.0, 14.0, 60, y=0.0, collide=False)
    place(PA, A, basket, 15.5, 16.0, 40, collide=False)
    place(PA, A, basket, -6.0, 7.0, 200, collide=False)


def bin_(PA, A, M, rng):
    for k in range(10):
        a0, a1 = k / 10 * 2 * math.pi, (k + 1) / 10 * 2 * math.pi
        p = [M @ Vector((math.cos(a) * r, math.sin(a) * r, z)) for (a, r, z) in ((a0, 1.0, 0), (a1, 1.0, 0), (a1, 1.05, 3.2), (a0, 1.05, 3.2))]
        PA.face("paint_g", p, [(k / 4, 0), ((k + 1) / 4, 0), ((k + 1) / 4, 0.8), (k / 4, 0.8)])
        PA.face("paint_g", p[::-1], [(0, 0)] * 4)
    pbox(PA, "dark", M, (0, 0, 0.1), (1.6, 1.6, 0.2), bottom=False)
    return (2.1, 2.1, 3.2)


def aframe(PA, A, M, rng):
    """쓰러진 입간판 (바닥에 누움)."""
    Mt = M @ Matrix.Translation((0, 0, 0.25)) @ Matrix.Rotation(math.radians(8), 4, 'Y')
    pbox(PA, "paint", Mt, (0, 0, 0), (3.2, 2.0, 0.12))
    pbox(PA, "metal", Mt, (0, 0, 0.12), (3.4, 2.2, 0.1))
    Mt2 = M @ Matrix.Translation((-1.4, 0, 0.9)) @ Matrix.Rotation(math.radians(-38), 4, 'Y')
    pbox(PA, "paint", Mt2, (0, 0, 0), (3.0, 2.0, 0.12))
    return (3.6, 2.2, 1.8)


def basket(PA, A, M, rng):
    """장바구니 (빈 것, 조금 기울어 한쪽이 바닥에 묻힘)."""
    Mt = M @ Matrix.Rotation(math.radians(rng.uniform(3, 8)), 4, 'X')
    for (c, s) in (((0, 0, 0.05), (1.5, 0.9, 0.1)), ((0.77, 0, 0.45), (0.06, 0.9, 0.8)), ((-0.77, 0, 0.45), (0.06, 0.9, 0.8)),
                   ((0, 0.47, 0.45), (1.5, 0.06, 0.82)), ((0, -0.47, 0.45), (1.5, 0.06, 0.82))):
        pbox(PA, "red", Mt, c, s)
    return (1.7, 1.1, 0.9)


def blocked(x, z):
    """종이 등을 놓지 않을 자리 (진열대·계산대·넘어진 진열대 밑, 벽 가까이, 깎은 벽 바깥)."""
    if x + z > 27.8 or z > 17.9 or x > 16.9 or x < -16.9 or z < -17.9:
        return True
    for (a, b, c, d) in ((-16.2, -1.8, 1.8, 5.2), (-16.2, -3.8, 9.8, 13.2), (0.6, 7.4, 4.8, 15.2), (-0.2, 12.2, -4.2, -1.8), (9.8, 12.2, -10.0, -4.0), (-18.0, -15.9, 0.0, 18.0)):
        if a < x < b and c < z < d:
            return True
    return False


# ---------------- 만들기 ----------------
def build_pharmacy(seed=21):
    global PCOLS
    PCOLS = []
    col = bpy.data.collections.get("Pharmacy")
    if col is None:
        col = bpy.data.collections.new("Pharmacy"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed)
    PA = PAcc()
    A = Acc(); A.rng = random.Random(seed + 1)
    xs, ys, zs, G = shell_to_acc(PA)
    chamfer(PA)
    signs(PA)
    window_glass(PA, rng, broken=(True, True, False, True))
    shutter(PA, rng)
    front_doors(PA, rng)
    back_door(PA)
    props(PA, A, rng)
    acc_to_pacc(A, PA)
    res = PA.finish(col)
    shell_cols(xs, ys, zs, G)
    tot = sum(t for _, t in res)
    return "tris %d | %s | colliders %d" % (tot, ", ".join("%s %d" % r for r in res), len(PCOLS))


def shell_cols(xs, ys, zs, G):
    S = np.isin(G, (EXT, SLAB, INT))
    used = np.zeros_like(S)
    nx, ny, nz = S.shape
    for i, j, k in np.argwhere(S):
        if used[i, j, k]:
            continue
        k1 = k + 1
        while k1 < nz and S[i, j, k1] and not used[i, j, k1]:
            k1 += 1
        i1 = i + 1
        while i1 < nx and S[i1, j, k:k1].all() and not used[i1, j, k:k1].any():
            i1 += 1
        j1 = j + 1
        while j1 < ny and S[i:i1, j1, k:k1].all() and not used[i:i1, j1, k:k1].any():
            j1 += 1
        used[i:i1, j:j1, k:k1] = True
        x0, x1, y0, y1, z0, z1 = xs[i], xs[i1], ys[j], ys[j1], zs[k], zs[k1]
        if min(x1 - x0, y1 - y0, z1 - z0) < 0.3:
            continue
        PCOLS.append((PH_ORIGIN[0] + (x0 + x1) / 2, PH_ORIGIN[1] + (y0 + y1) / 2, PH_ORIGIN[2] + (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0.0))
    # 깎은 벽 3 조각 (돌린 상자, yaw = −45: 로컬 x 축이 CT)
    a, b = DOOR_U
    for (u0, u1, y0, y1) in ((0.0, a, FT, CH), (b, CL, FT, CH), (a, b, DOOR_H, CH)):
        c = Vector(chamfer_pt((u0 + u1) / 2, (y0 + y1) / 2, -0.5))
        PCOLS.append((PH_ORIGIN[0] + c.x, PH_ORIGIN[1] + c.y, PH_ORIGIN[2] + c.z, u1 - u0, y1 - y0, 1.0, 45.0))
    # 온전한 창 유리 (동쪽 작은 창)
    a, b = E_WIN[0]
    PCOLS.append((PH_ORIGIN[0] + X1 - 0.475, PH_ORIGIN[1] + (WIN_Y[0] + WIN_Y[1]) / 2, PH_ORIGIN[2] + (a + b) / 2, 0.3, WIN_Y[1] - WIN_Y[0], b - a, 0.0))


def pharmacy_cols_line():
    return ";".join(",".join("%g" % round(v, 3) for v in c) for c in PCOLS)


def pharmacy_overlap(skip=("_IvyLeaves", "_IvyStems", "_Moss")):
    from mathutils.bvhtree import BVHTree
    obs = [o for o in bpy.data.collections["Pharmacy"].objects if o.type == 'MESH' and not o.name.endswith(skip)]
    trees = {}
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        trees[o.name] = BVHTree.FromBMesh(bm); bm.free()
    out = []
    for i in range(len(obs)):
        for j in range(i + 1, len(obs)):
            n = len(trees[obs[i].name].overlap(trees[obs[j].name]))
            if n:
                out.append("%s~%s %d" % (obs[i].name[9:], obs[j].name[9:], n))
    return out


def grow_pharmacy(seed=91, count=6):
    """덩굴만 (map_overgrowth.Grower). 다른 메시를 뚫는 잎·줄기 면은 지움."""
    from mathutils.bvhtree import BVHTree
    col = bpy.data.collections["Pharmacy"]
    g = Grower("Pharmacy", col, seed)
    a = g.ivy_walls(count, (3, 9))
    rep = g.finish()
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for suf in ("_IvyLeaves", "_IvyStems"):
        ob = bpy.data.objects.get("Pharmacy" + suf)
        if ob is None:
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        t = BVHTree.FromBMesh(bm)
        bad = set()
        for tt in trees:
            for i, j in t.overlap(tt):
                bad.add(i)
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
        bm.to_mesh(ob.data); bm.free()
        cut_.append("%s -%d" % (suf, len(bad)))
    return "walls %d | %s | cut %s" % (a, rep, ", ".join(cut_))


def export_pharmacy(path=r"D:\god\exports\Pharmacy.fbx", centers=r"D:\god\exports\Pharmacy_centers.json"):
    import json
    objs = [o for o in bpy.data.collections["Pharmacy"].objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        out[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(out, open(centers, "w"), indent=1)
    open(r"D:\god\exports\Pharmacy_cols.txt", "w").write(pharmacy_cols_line())
    return "%s, %d objects" % (path, len(objs))
