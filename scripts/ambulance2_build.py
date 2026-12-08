# 병원 앞 구급차 2판 (2026-12-08, Blender, exec → build_ambulances2())
# 먼저 hospital_main_build.py 를 exec 해 둘 것 (_fix_tjunctions 를 씀).
# Blender 좌표: 앞 = +X, 왼쪽(운전석) = +Y, 위 = +Z, 원점 = 바닥 중앙. 1 BU = 1 stud. Studio 모델 로컬 = (-x, z, y) → 앞이 Roblox -X.
# 결정(사용자): 2대 — Ambulance2_Open (응급실 앞, 뒷문·옆문 열림, 들것 옆에 넘어짐), Ambulance2_Crashed (차양 기둥에 들이받음:
#   앞이 찌그러지고 보닛 들림, 범퍼 한쪽 떨어져 늘어짐, 앞유리 깨짐, 왼쪽 앞바퀴 펑크).
# 구조:
#   환자칸(상자)·차대·문 = 칸 격자(상자 합치기 → 경계면만) → 빨간 띠·십자·문틈 홈·창이 벽 면 자체의 재질/홈이라 깜빡임 없음.
#   운전석 = 옆 윤곽을 Y 로 민 몸통 + 위가 좁아지는 유리 상자(면마다 재질), 바퀴(타이어 홈·휠·너트), 경광등 바, 거울 등은 따로.
#   붙는 부품은 0.06 이상 띄우거나 몸통 속에 박음 (맞붙은 면 없음). 면 방향은 만들 때 바깥으로 감음 (recalc 없음).
# 재질 = 맵 차 키트(ShopRoadKit.Car_*)처럼 이름으로: Paint/Stripe/Trim/Glass/GlassBroken/Light/TailLight/Amber/LightRed/LightBlue/
#   Tire/Hub/Metal/Interior/Floor. 텍스처 없음 (Studio 에서 색·재질·MV).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

COLS = {
    "Paint": (0.62, 0.61, 0.57), "Stripe": (0.45, 0.10, 0.08), "Trim": (0.03, 0.03, 0.035), "Glass": (0.03, 0.04, 0.045),
    "GlassBroken": (0.05, 0.06, 0.07), "Light": (0.55, 0.55, 0.5), "TailLight": (0.25, 0.02, 0.02), "Amber": (0.5, 0.25, 0.02),
    "LightRed": (0.5, 0.03, 0.03), "LightBlue": (0.03, 0.08, 0.5), "Tire": (0.05, 0.05, 0.05), "Hub": (0.15, 0.15, 0.14),
    "Metal": (0.3, 0.3, 0.29), "Interior": (0.3, 0.3, 0.28), "Floor": (0.04, 0.04, 0.04),
}
GM = {1: "Paint", 2: "Stripe", 3: "Trim", 4: "Glass", 5: "Floor", 6: "Interior", 7: "Metal", 8: "TailLight", 9: "Amber", 10: "Light", 11: "LightRed"}
PAINT, STRIPE, TRIM, GLASS, FLOOR, INTER, METAL, TAIL, AMBER, LIGHT, LRED = range(1, 12)

# 환자칸
BX0, BX1 = -13.0, 3.2
W2 = 4.8
BZ0, BZ1 = 3.6, 11.4
T = 0.3
RAX, FAX, WR = -6.2, 8.6, 1.75     # 뒤·앞 차축 x, 바퀴 반지름


class Kit:
    def __init__(self, asset):
        self.asset = asset; self.bms = {}

    def bm(self, key):
        if key not in self.bms:
            b = bmesh.new(); b.loops.layers.uv.new("UVMap"); self.bms[key] = b
        return self.bms[key]

    def poly(self, key, pts, want=None, s=4.0):
        """pts 3D 목록. want(바깥 방향)이 있으면 Newell 법선과 맞춰 감음."""
        b = self.bm(key)
        P = [Vector(p) for p in pts]
        nw = Vector((0, 0, 0))
        for i in range(len(P)):
            a, c = P[i], P[(i + 1) % len(P)]
            nw += Vector(((a.y - c.y) * (a.z + c.z), (a.z - c.z) * (a.x + c.x), (a.x - c.x) * (a.y + c.y)))
        if want is not None and nw.dot(Vector(want)) < 0:
            P = P[::-1]; nw = -nw
        try:
            f = b.faces.new([b.verts.new(p) for p in P])
        except ValueError:
            return None
        uv = b.loops.layers.uv.active
        ax = max(range(3), key=lambda i: abs(nw[i]))
        for lp in f.loops:
            c = lp.vert.co
            u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
            lp[uv].uv = (u / s, v / s)
        return f

    def box(self, key, x0, x1, y0, y1, z0, z1, M=None):
        cs = [Vector((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        cen = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        if M is not None:
            cs = [M @ c for c in cs]; cen = M @ cen
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            pts = [cs[i] for i in q]
            fc = sum(pts, Vector()) / 4
            self.poly(key, pts, fc - cen)

    def tube(self, key, pts, r, seg=6, M=None):
        """점 목록을 잇는 관 (양 끝 막음)."""
        P = [Vector(p) if M is None else M @ Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
            u = d.cross(a).normalized(); v = d.cross(u)
            rings.append([p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)])
        for i in range(len(rings) - 1):
            mid = (P[i] + P[i + 1]) / 2
            for k in range(seg):
                q = [rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]]
                self.poly(key, q, sum(q, Vector()) / 4 - mid)
        self.poly(key, rings[0], P[0] - P[1]); self.poly(key, rings[-1], P[-1] - P[-2])

    def finish(self, col, deform=None):
        obs = []
        for key, b in self.bms.items():
            if deform is not None:
                for v in b.verts:
                    v.co = deform(v.co, key)
            name = self.asset + "_" + key
            old = bpy.data.objects.get(name)
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
            ob = bpy.data.objects.new(name, me); col.objects.link(ob)
            m = bpy.data.materials.get("M_Amb_" + key) or bpy.data.materials.new("M_Amb_" + key)
            c = COLS[key]; m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
            obs.append(ob)
        return obs


# ---------------- 칸 격자 ----------------
def grid_faces(ops):
    xs = np.array(sorted({round(v, 4) for o in ops for v in (o[1], o[2])}))
    ys = np.array(sorted({round(v, 4) for o in ops for v in (o[3], o[4])}))
    zs = np.array(sorted({round(v, 4) for o in ops for v in (o[5], o[6])}))
    A = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in ops:
        i0, i1 = np.searchsorted(xs, round(x0, 4)), np.searchsorted(xs, round(x1, 4))
        j0, j1 = np.searchsorted(ys, round(y0, 4)), np.searchsorted(ys, round(y1, 4))
        k0, k1 = np.searchsorted(zs, round(z0, 4)), np.searchsorted(zs, round(z1, 4))
        A[i0:i1, j0:j1, k0:k1] = m
    P = np.zeros((A.shape[0] + 2, A.shape[1] + 2, A.shape[2] + 2), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = A
    quads = []
    for axis in range(3):
        cuts = (xs, ys, zs)[axis]
        for p in range(A.shape[axis] + 1):
            if axis == 0:
                L, R = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, R = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, R = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            c = cuts[p]
            for sgn, mask, cell in ((+1, (L != 0) & (R == 0), L), (-1, (L == 0) & (R != 0), R)):
                if not mask.any():
                    continue
                K = np.where(mask, cell, 0).astype(np.int32)
                for (u0, u1, v0, v1, key) in _runs(K):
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
                    quads.append((pts, tuple(nrm), int(key), 0))
    return _fix_tjunctions(quads)


def emit(K, polys, M=None):
    R3 = None if M is None else M.to_3x3()
    for poly, nrm, m, _ in polys:
        pts = [Vector(p) for p in poly]; n = Vector(nrm)
        if M is not None:
            pts = [M @ p for p in pts]; n = R3 @ n
        K.poly(GM[m], pts, n)


def _rect_groove(ops, axis_side, x0, x1, z0, z1, y_face, depth=0.08, w=0.08):
    """옆벽(y_face 바깥 면) 에 사각 홈. axis_side = +1(왼쪽 벽) / -1(오른쪽 벽)."""
    ya, yb = sorted((y_face, y_face - axis_side * depth))
    for (a0, a1, b0, b1) in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0, z1), (x1 - w, x1, z0, z1)):
        ops.append((0, a0, a1, ya, yb, b0, b1))


# ---------------- 환자칸 ----------------
def module_ops(open_doors):
    o = []
    A = lambda m, *b: o.append((m,) + tuple(b))
    A(PAINT, BX0, BX1, -W2, W2, BZ0, BZ1)                    # 통 상자 → 안 비움
    A(0, BX0 + T, BX1 - T, -W2 + T, W2 - T, BZ0 + T, BZ1 - T)
    A(FLOOR, BX0 + T, BX1 - T, -W2 + T, W2 - T, BZ0 + T, BZ0 + T + 0.1)
    # 빨간 띠(넓은 띠 + 가는 선) = 바깥 0.08 껍질만 Stripe
    for (z0, z1) in ((5.5, 6.7), (7.0, 7.25)):
        A(STRIPE, BX0, BX1, W2 - 0.08, W2, z0, z1); A(STRIPE, BX0, BX1, -W2, -W2 + 0.08, z0, z1)
        A(STRIPE, BX0, BX0 + 0.08, -W2, W2, z0, z1)
    # 양옆 빨간 십자 (x -8.6, z 9.0)
    for s in (1, -1):
        ya, yb = sorted((s * W2, s * (W2 - 0.08)))
        A(STRIPE, -9.0, -8.2, ya, yb, 7.8, 10.2); A(STRIPE, -9.8, -7.4, ya, yb, 8.6, 9.4)
    # 뒤 십자 (뒷문 위)
    A(STRIPE, BX0, BX0 + 0.08, -0.3, 0.3, 10.45, 11.25); A(STRIPE, BX0, BX0 + 0.08, -0.7, 0.7, 10.6, 11.1)
    # 왼쪽(+Y) 수납함 문 2 (홈 + 손잡이는 따로), 작은 옆창
    _rect_groove(o, 1, -12.5, -10.0, 3.9, 9.6, W2)
    _rect_groove(o, 1, 0.2, 2.7, 3.9, 5.3, W2)
    A(0, -3.8, -1.0, W2 - T, W2, 8.0, 10.4); A(GLASS, -3.8, -1.0, W2 - 0.2, W2 - 0.1, 8.0, 10.4)
    # 오른쪽(-Y) 옆문 구멍 x -1.8..1.8, z 3.9..10.9
    DX0, DX1, DZ0, DZ1 = -1.8, 1.8, BZ0 + T, 10.9
    if open_doors:
        A(0, DX0, DX1, -W2, -W2 + T, DZ0, DZ1)
    else:
        _rect_groove(o, -1, DX0 - 0.08, DX1 + 0.08, DZ0, DZ1 + 0.08, -W2)
        A(0, DX0 + 0.6, DX1 - 0.6, -W2, -W2 + T, 8.2, 10.2); A(GLASS, DX0 + 0.6, DX1 - 0.6, -W2 + 0.1, -W2 + 0.2, 8.2, 10.2)
    # 뒷문 구멍 y -4.2..4.2, z 3.9..10.3
    RZ1 = 10.3
    if open_doors:
        A(0, BX0, BX0 + T, -4.2, 4.2, BZ0 + T, RZ1)
    else:
        for (a, b) in ((-4.28, -4.2), (4.2, 4.28), (-0.04, 0.04)):
            A(0, BX0, BX0 + 0.08, a, b, BZ0 + T, RZ1 + 0.08)
        A(0, BX0, BX0 + 0.08, -4.28, 4.28, RZ1, RZ1 + 0.08)
        for (a, b) in ((-3.5, -0.8), (0.8, 3.5)):
            A(0, BX0, BX0 + T, a, b, 7.9, 9.9); A(GLASS, BX0 + 0.1, BX0 + 0.2, a, b, 7.9, 9.9)
    # 바퀴 칸 아래 치마 + 펜더 띠
    for s in (1, -1):
        ya, yb = sorted((s * W2, s * (W2 - 0.3)))
        for (a, b) in ((BX0 + 0.4, RAX - 2.2), (RAX + 2.2, BX1)):
            A(PAINT, a, b, ya, yb, 2.6, BZ0)
        yc, yd = sorted((s * W2, s * (W2 + 0.15)))
        A(TRIM, RAX - 2.4, RAX + 2.4, yc, yd, BZ0, BZ0 + 0.35)
        A(TRIM, RAX - 2.4, RAX - 2.1, yc, yd, 2.6, BZ0); A(TRIM, RAX + 2.1, RAX + 2.4, yc, yd, 2.6, BZ0)
        A(TRIM, BX0 + 0.4, RAX - 2.4, yc, yd, 2.6, 2.9); A(TRIM, RAX + 2.4, BX1, yc, yd, 2.6, 2.9)
    # 지붕 모서리 경광등 (앞·뒤 위 구석, 바깥으로 0.15) + 뒤 가운데 주황
    for (xa, xb) in ((BX1, BX1 + 0.15), (BX0 - 0.15, BX0)):
        for s in (1, -1):
            ya, yb = sorted((s * (W2 - 0.25), s * (W2 - 1.25)))
            A(LRED, xa, xb, ya, yb, BZ1 - 0.8, BZ1 - 0.15)
    A(AMBER, BX0 - 0.15, BX0, -0.9, 0.9, BZ1 - 0.7, BZ1 - 0.25)
    # 뒤 미등 세로 (빨강·주황·흰) — 뒷문 옆 기둥
    for s in (1, -1):
        ya, yb = sorted((s * 4.35, s * 4.7))
        A(TAIL, BX0 - 0.12, BX0, ya, yb, 4.3, 5.6); A(AMBER, BX0 - 0.12, BX0, ya, yb, 5.7, 6.3); A(LIGHT, BX0 - 0.12, BX0, ya, yb, 6.4, 6.9)
        # 옆 표시등 (주황 앞, 빨강 뒤)
        yc, yd = sorted((s * W2, s * (W2 + 0.1)))
        A(AMBER, BX1 - 0.6, BX1 - 0.2, yc, yd, 10.5, 10.9); A(LRED, BX0 + 0.2, BX0 + 0.6, yc, yd, 10.5, 10.9)
    # 뒤 발판 범퍼 (Metal 무늬판) + 견인 고리 받침
    A(METAL, BX0 - 0.9, BX0 + 0.5, -4.3, 4.3, 2.5, 3.1)
    A(TRIM, BX0 - 0.7, BX0 + 0.5, -4.4, -4.3, 2.4, 3.2); A(TRIM, BX0 - 0.7, BX0 + 0.5, 4.3, 4.4, 2.4, 3.2)
    # 지붕 냉방기 + 지붕 테두리 띠
    A(PAINT, -7.0, -2.6, -1.6, 1.6, BZ1, BZ1 + 0.55); A(TRIM, -6.8, -2.8, -1.4, 1.4, BZ1 + 0.55, BZ1 + 0.65)
    A(TRIM, BX0, BX1, W2 - 0.3, W2, BZ1, BZ1 + 0.12); A(TRIM, BX0, BX1, -W2, -W2 + 0.3, BZ1, BZ1 + 0.12)
    # 안: 왼쪽 벽 수납장(아래 서랍 + 위 선반), 오른쪽 벤치, 천장 등, 앞 칸막이 창
    A(INTER, BX0 + 1.0, -2.0, W2 - T - 1.6, W2 - T, BZ0 + T + 0.1, BZ0 + 3.4)
    A(PAINT, BX0 + 1.0, -2.0, W2 - T - 1.1, W2 - T, 8.6, BZ1 - T)
    A(INTER, -9.0, -2.6, -W2 + T, -W2 + T + 1.6, BZ0 + T + 0.1, BZ0 + 1.9)
    A(INTER, -9.0, -2.6, -W2 + T, -W2 + T + 0.4, BZ0 + 1.9, BZ0 + 4.2)
    for x in (-10.0, -6.0, -2.0):
        A(LIGHT, x - 0.7, x + 0.7, -0.6, 0.6, BZ1 - T - 0.06, BZ1 - T)
    A(0, BX1 - T, BX1, -1.6, 1.6, 8.0, 9.8); A(GLASS, BX1 - 0.2, BX1 - 0.1, -1.6, 1.6, 8.0, 9.8)
    # 차대 (운전석 아래까지)
    A(TRIM, -11.5, 11.0, -2.4, 2.4, 1.7, 2.6)
    return o, (DX0, DX1, DZ0, DZ1, RZ1)


def door_ops(kind, side=1):
    """문짝 (닫힌 자리 기준 좌표). kind = 'rear' (side +1 왼쪽 짝 / -1 오른쪽 짝) 또는 'side'."""
    o = []
    A = lambda m, *b: o.append((m,) + tuple(b))
    if kind == "rear":
        ya, yb = (0.04, 4.2) if side > 0 else (-4.2, -0.04)
        x0, x1 = BX0, BX0 + 0.25
        A(PAINT, x0, x1, ya, yb, BZ0 + T, 10.3)
        wa, wb = (0.8, 3.5) if side > 0 else (-3.5, -0.8)
        A(0, x0, x1, wa, wb, 7.9, 9.9); A(GLASS, x0 + 0.08, x0 + 0.17, wa, wb, 7.9, 9.9)
        for (z0, z1) in ((5.5, 6.7), (7.0, 7.25)):
            A(STRIPE, x0, x0 + 0.08, ya, yb, z0, z1)
            A(PAINT, x1 - 0.08, x1, ya, yb, z0, z1)
        ha, hb = (0.4, 1.3) if side > 0 else (-1.3, -0.4)
        A(TRIM, x0 - 0.12, x0, ha, hb, 6.0, 6.35)
        A(PAINT, x0 + 0.25, x0 + 0.5, ya + 0.3, yb - 0.3, BZ0 + T + 0.3, BZ0 + T + 1.0)   # 안쪽 덧판
    else:
        DX0, DX1, y0 = -1.8, 1.8, -W2
        A(PAINT, DX0, DX1, y0, y0 + 0.25, BZ0 + T, 10.9)
        A(0, DX0 + 0.6, DX1 - 0.6, y0, y0 + 0.25, 8.2, 10.2); A(GLASS, DX0 + 0.6, DX1 - 0.6, y0 + 0.08, y0 + 0.17, 8.2, 10.2)
        for (z0, z1) in ((5.5, 6.7), (7.0, 7.25)):
            A(STRIPE, DX0, DX1, y0, y0 + 0.08, z0, z1)
        A(TRIM, DX0 + 0.3, DX0 + 1.2, y0 - 0.12, y0, 6.05, 6.3)
    return o


# ---------------- 운전석 ----------------
def cab(K, crashed=False):
    # 아래 몸통: 옆 윤곽 (x, z) 반시계 (+Y 에서 봄), 앞바퀴 아치
    arch = []
    for i in range(13):
        a = math.pi - math.pi * i / 12.0
        arch.append((FAX + 2.15 * math.cos(a), 1.75 + 2.15 * math.sin(a)))
    arch = [(x, max(z, 2.2)) for x, z in arch]
    prof = [(3.1, 2.2), (FAX - 2.15, 2.2)] + arch[1:-1] + [(FAX + 2.15, 2.2), (12.3, 2.2), (12.55, 2.7), (12.6, 4.9),
                                                          (12.35, 5.55), (11.4, 5.85), (10.2, 6.25), (3.1, 6.25)]
    w = 4.3
    L = [Vector((x, w, z)) for x, z in prof]; R = [Vector((x, -w, z)) for x, z in prof]
    K.poly("Paint", L, (0, 1, 0)); K.poly("Paint", R, (0, -1, 0))
    n = len(prof)
    cen = Vector((7.5, 0, 4.0))
    for i in range(n):
        j = (i + 1) % n
        q = [L[i], L[j], R[j], R[i]]
        x0, z0 = prof[i]; x1, z1 = prof[j]
        key = "Paint"
        if abs(x0 - 12.6) < 0.01 and abs(x1 - 12.6) < 0.01:
            key = "Trim"                       # 그릴 면
        if z0 <= 2.21 and z1 <= 2.21 or (FAX - 2.2 < (x0 + x1) / 2 < FAX + 2.2 and min(z0, z1) < 3.95):
            key = "Trim"                       # 밑면·바퀴 아치 안
        mid = sum(q, Vector()) / 4
        out = Vector((-(z1 - z0), 0, (x1 - x0)))     # 윤곽 바깥 법선 (반시계 → 오른쪽)
        out = Vector((z1 - z0, 0, -(x1 - x0))) if out.dot(mid - cen) < 0 else out
        K.poly(key, q, out)
    # 위 유리 상자: 벨트라인 z 6.15 → 지붕 z 10.0, 폭 4.25 → 3.85 (옆면 평면). 앞유리·옆창 Glass, 지붕·B 기둥 Paint
    zb, zt = 6.15, 10.0
    def wz(z):
        return 4.25 + (3.85 - 4.25) * (z - zb) / (zt - zb)
    gp = [(3.1, zb), (10.3, zb), (8.55, 9.75), (8.2, zt), (3.1, zt)]
    for part, (xa, xb) in (("rear", (3.1, 4.7)), ("front", (4.7, 10.3))):
        pts = []
        for (x, z) in gp:
            pts.append((min(max(x, xa), xb), z))
        # 자른 윤곽 다시 만들기
        if part == "rear":
            P = [(3.1, zb), (4.7, zb), (4.7, zt), (3.1, zt)]
        else:
            P = [(4.7, zb), (10.3, zb), (8.55, 9.75), (8.2, zt), (4.7, zt)]
        Lp = [Vector((x, wz(z), z)) for x, z in P]; Rp = [Vector((x, -wz(z), z)) for x, z in P]
        side_key = "Paint" if part == "rear" else "Glass"
        K.poly(side_key, Lp, (0, 1, 0)); K.poly(side_key, Rp, (0, -1, 0))
        c2 = Vector(((P[0][0] + P[1][0]) / 2, 0, (zb + zt) / 2))
        for i in range(len(P)):
            j = (i + 1) % len(P)
            (x0, z0), (x1, z1) = P[i], P[j]
            if abs(z0 - zb) < 0.01 and abs(z1 - zb) < 0.01:
                continue                                  # 밑면 (몸통 속)
            if part == "front" and abs(x0 - 4.7) < 0.01 and abs(x1 - 4.7) < 0.01:
                continue                                  # 두 덩어리 사이 면 (안)
            if part == "rear" and abs(x0 - 4.7) < 0.01 and abs(x1 - 4.7) < 0.01:
                continue
            if abs(x0 - 3.1) < 0.01 and abs(x1 - 3.1) < 0.01:
                continue                                  # 뒤 끝면 (환자칸 앞벽 속)
            q = [Lp[i], Lp[j], Rp[j], Rp[i]]
            mid = sum(q, Vector()) / 4
            out = Vector((z1 - z0, 0, -(x1 - x0)))
            if out.dot(mid - c2) < 0:
                out = -out
            key = ("GlassBroken" if crashed else "Glass") if (part == "front" and x0 > 8.5 and z0 < 9.8 and x1 > 8.5) else "Paint"
            K.poly(key, q, out)
        if part == "rear":
            # 뒤 끝면 (환자칸 앞벽 속 x 3.1 < 3.2) 은 안 보임 → 만들지 않음
            pass
    # 앞유리 틀(A 기둥)·옆창 틀: 유리면에서 0.08 띄운 검은 띠
    def on_glass_strip(p0, p1, width, n, off=0.08):
        d = (p1 - p0).normalized(); s = n.cross(d).normalized() * (width / 2)
        q = [p0 - s + n * off, p1 - s + n * off, p1 + s + n * off, p0 + s + n * off]
        K.poly("Trim", q, n)
        # 두께 옆면
        for a, b in ((q[0], q[1]), (q[2], q[3])):
            K.poly("Trim", [a, b, b - n * (off + 0.02), a - n * (off + 0.02)], (a + b) / 2 - (p0 + p1) / 2)
    wsn = Vector((9.75 - 6.15, 0, 10.3 - 8.55)).normalized()      # 앞유리 바깥 법선
    for s in (1, -1):
        a = Vector((10.3, s * wz(zb), zb)); b = Vector((8.55, s * wz(9.75), 9.75))
        on_glass_strip(a - Vector((0, s * 0.25, 0)), b - Vector((0, s * 0.25, 0)), 0.5, wsn)
    on_glass_strip(Vector((8.6, -wz(9.75) + 0.55, 9.65)), Vector((8.6, wz(9.75) - 0.55, 9.65)), 0.3, wsn)
    on_glass_strip(Vector((10.2, -wz(zb) + 0.55, zb + 0.2)), Vector((10.2, wz(zb) - 0.55, zb + 0.2)), 0.3, wsn)
    # 와이퍼
    for y in (-1.6, 1.4):
        on_glass_strip(Vector((10.1, y, 6.5)), Vector((9.6, y + 2.0, 7.3)), 0.12, wsn, 0.12)
    # 옆문 틈·손잡이·거울 (몸통 옆면에서 0.07 띄움)
    for s in (1, -1):
        y0 = s * w; y1 = s * (w + 0.07)
        a, b = sorted((y0, y1))
        K.box("Trim", 4.55, 4.65, a, b, 2.4, 6.2)
        K.box("Trim", FAX - 2.3, FAX - 2.2, a, b, 3.9, 6.2)
        K.box("Trim", 4.65, FAX - 2.3, a, b, 6.1, 6.2)
        a2, b2 = sorted((s * (w - 0.03), s * (w + 0.15)))
        K.box("Metal", 5.2, 6.0, a2, b2, 5.4, 5.6)
        # 거울: 팔 + 거울 상자
        K.tube("Trim", [(9.6, s * 4.1, 7.0), (9.5, s * 4.9, 7.1), (9.3, s * 5.3, 7.0)], 0.07)
        a3, b3 = sorted((s * 5.15, s * 5.65))
        K.box("Trim", 9.0, 9.4, a3, b3, 6.4, 8.0)
        # 옆 계단
        a5, b5 = sorted((s * 3.9, s * 4.55))
        K.box("Metal", 4.8, 6.4, a5, b5, 1.85, 2.1)
    # 범퍼·그릴 창살·전조등·방향등·번호판
    if crashed:
        # 범퍼 오른쪽(-Y) 끝이 떨어져 땅에 닿음: 왼쪽 끝(y 4.45) 을 축으로 기울임
        Mb = Matrix.Translation((12.9, 4.3, 2.5)) @ Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(math.radians(-9), 4, 'Z') @ Matrix.Translation((-12.9, -4.3, -2.5))
        K.box("Trim", 12.45, 13.35, -4.45, 4.45, 1.9, 3.05, Mb)
        K.box("Metal", 13.3, 13.58, -0.9, 0.9, 2.15, 2.85, Mb)
    else:
        K.box("Trim", 12.45, 13.35, -4.45, 4.45, 1.9, 3.05)
        K.box("Metal", 13.3, 13.45, -0.9, 0.9, 2.15, 2.85)               # 번호판 자리
    for z in (3.35, 3.75, 4.15, 4.55):
        K.box("Metal", 12.45, 12.72, -2.4, 2.4, z, z + 0.18)
    for s in (1, -1):
        a, b = sorted((s * 2.7, s * 4.05))
        K.box("Light", 12.55, 12.75, a, b, 3.55, 4.7)
        a, b = sorted((s * 2.7, s * 4.05))
        K.box("Amber", 12.5, 12.72, a, b, 3.1, 3.45)
    # 운전석 지붕 경광등 바: 받침 + 6칸 (빨강·흰·파랑)
    K.box("Trim", 4.6, 7.4, -3.5, 3.5, zt - 0.05, zt + 0.28)
    segs = ["LightRed", "LightRed", "Light", "Light", "LightBlue", "LightBlue"]
    for i, key in enumerate(segs):
        y0 = -3.4 + i * 1.13
        K.box(key, 5.0, 7.0, y0 + 0.04, y0 + 1.09, zt + 0.25, zt + 0.79)
    K.box("Trim", 4.9, 7.1, -3.5, 3.5, zt + 0.75, zt + 0.86)
    # 지붕 앞 표시등 3 (주황)
    for y in (-1.0, 0.0, 1.0):
        K.box("Amber", 8.0, 8.25, y - 0.2, y + 0.2, zt - 0.05, zt + 0.12)


def wheel(K, cx, cy, cz, r, w, flat=0.0, seg=24, M=None):
    """타이어: 트레드(홈 있는 바깥) + 둥근 어깨 + 옆면 → 휠(오목) + 허브캡 + 너트 6."""
    s = 1 if cy > 0 else -1
    yo, yi = cy + s * w / 2, cy - s * w / 2          # 바깥·안 옆면
    rr = [r, r - 0.12, r * 0.62]                      # 트레드, 어깨, 휠 테
    def ring(rad, y, k_off=0.0):
        out = []
        for i in range(seg):
            a = 2 * math.pi * (i + k_off) / seg
            z = cz + rad * math.sin(a); x = cx + rad * math.cos(a)
            if flat > 0 and rad > r * 0.7:
                z = max(z, cz - r + flat)
            out.append(Vector((x, y, z)))
        return out
    T = lambda v: v if M is None else M @ v
    ys = [yi + s * 0.0, yi + s * 0.12, yo - s * 0.12, yo]
    rings = [ring(rr[1], ys[0]), ring(rr[0], ys[1]), ring(rr[0], ys[2]), ring(rr[1], ys[3]),
             ring(rr[2], yo - s * 0.05), ring(rr[2] * 0.97, yo - s * 0.35)]
    rings = [[T(v) for v in rg] for rg in rings]
    C = T(Vector((cx, cy, cz)))
    axis = (T(Vector((cx, cy + s, cz))) - C).normalized()
    for k in range(5):
        a, b = rings[k], rings[k + 1]
        key = "Tire" if k < 4 else "Hub"
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i], a[j], b[j], b[i]]
            mid = sum(q, Vector()) / 4
            rad = mid - C - axis * (mid - C).dot(axis)
            if k == 3:
                want = axis                                  # 옆면 → 바깥
            elif k == 4:
                want = -rad                                  # 휠 안쪽 오목 벽 → 축 쪽
            elif k == 0:
                want = -axis * 0.5 + rad.normalized()
            elif k == 2:
                want = axis * 0.5 + rad.normalized()
            else:
                want = rad
            K.poly(key, q, want)
    # 안쪽 옆면 (안쪽 원판 — 차대 쪽이라 단순히 막음)
    K.poly("Tire", rings[0], -axis)
    # 휠 바닥 원판 + 허브캡 + 너트
    K.poly("Hub", rings[5], axis)
    hub_c = T(Vector((cx, yo - s * 0.35, cz)))
    cap = [T(Vector((cx + 0.35 * math.cos(2 * math.pi * i / 10), yo - s * 0.35, cz + 0.35 * math.sin(2 * math.pi * i / 10)))) for i in range(10)]
    cap2 = [v + axis * 0.22 for v in cap]
    for i in range(10):
        j = (i + 1) % 10
        q = [cap[i], cap[j], cap2[j], cap2[i]]
        K.poly("Metal", q, sum(q, Vector()) / 4 - hub_c - axis * 0.11)
    K.poly("Metal", cap2, axis)
    for i in range(6):
        a = 2 * math.pi * i / 6
        px, pz = cx + 0.6 * math.cos(a), cz + 0.6 * math.sin(a)
        y0 = yo - s * 0.35
        ya, yb = sorted((y0 - s * 0.04, y0 + s * 0.12))
        if M is None:
            K.box("Metal", px - 0.08, px + 0.08, ya, yb, pz - 0.08, pz + 0.08)
        else:
            K.box("Metal", px - 0.08, px + 0.08, ya, yb, pz - 0.08, pz + 0.08, M)


def stretcher(K, M):
    """넘어진 들것: 매트 + 관 틀 + 다리 4 + 바퀴 4 (로컬: 길이 x 6.4, 폭 y 2.2, 위 z)."""
    K.box("Interior", -3.1, 3.1, -1.0, 1.0, 2.6, 3.05, M)
    K.box("Interior", 2.0, 2.95, -0.8, 0.8, 2.95, 3.45, M)               # 베개 쪽 경사 대신 두툼
    K.tube("Metal", [(-3.2, 1.1, 2.6), (3.2, 1.1, 2.6)], 0.07, M=M)
    K.tube("Metal", [(-3.2, -1.1, 2.6), (3.2, -1.1, 2.6)], 0.07, M=M)
    K.tube("Metal", [(-3.2, -1.1, 2.6), (-3.2, 1.1, 2.6)], 0.07, M=M)
    K.tube("Metal", [(3.2, -1.1, 2.6), (3.2, 1.1, 2.6)], 0.07, M=M)
    for x in (-2.4, 2.4):
        for y in (-0.9, 0.9):
            K.tube("Metal", [(x, y, 2.55), (x * 0.9, y, 0.45)], 0.07, M=M)
            K.box("Trim", x * 0.9 - 0.22, x * 0.9 + 0.22, y - 0.09, y + 0.09, 0.0, 0.42, M)
    K.tube("Metal", [(-2.4, -0.9, 1.2), (2.4, -0.9, 1.2)], 0.06, M=M)
    K.tube("Metal", [(-2.4, 0.9, 1.2), (2.4, 0.9, 1.2)], 0.06, M=M)
    # 난간
    for y in (-1.1, 1.1):
        K.tube("Metal", [(-1.8, y, 2.6), (-1.8, y, 3.4), (1.6, y, 3.4), (1.6, y, 2.6)], 0.06, M=M)


def rotz(deg, px, py):
    return Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-px, -py, 0))


def build(asset, variant):
    col = bpy.data.collections.get(asset)
    if col is None:
        col = bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    K = Kit(asset)
    open_doors = variant == "open"
    ops, (DX0, DX1, DZ0, DZ1, RZ1) = module_ops(open_doors)
    emit(K, grid_faces(ops))
    # 왼쪽 수납함 손잡이
    for (x0, x1, z) in ((-11.6, -10.9, 6.6), (1.1, 1.8, 4.4)):
        K.box("Metal", x0, x1, W2 - 0.03, W2 + 0.12, z, z + 0.22)
    if open_doors:
        emit(K, grid_faces(door_ops("rear", 1)), rotz(-105, BX0 + 0.25, 4.3))
        emit(K, grid_faces(door_ops("rear", -1)), rotz(98, BX0 + 0.25, -4.3))
        emit(K, grid_faces(door_ops("side")), rotz(-82, DX1 + 0.05, -W2 - 0.05))
        # 넘어진 들것: 뒤 오른쪽(문 쪽) 땅 위, 옆으로 누움
        Ms = Matrix.Translation((BX0 - 5.5, -6.8, 1.05)) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(88), 4, 'X') @ Matrix.Translation((0, 0, -1.8))
        stretcher(K, Ms)
    else:
        # 닫힌 문은 환자칸 벽(홈·창) 자체 → 손잡이만
        for (a, b) in ((0.4, 1.3), (-1.3, -0.4)):
            K.box("Metal", BX0 - 0.12, BX0 + 0.03, a, b, 6.05, 6.3)
        K.box("Metal", DX0 + 0.3, DX0 + 1.2, -W2 - 0.12, -W2 + 0.03, 6.05, 6.3)
    cab(K, variant == "crashed")
    # 바퀴: 앞 1쌍, 뒤 2쌍(겹바퀴, 0.12 틈)
    for s in (1, -1):
        # 찌그러진 차: 왼쪽 앞바퀴 펑크(0.3), 대각선 오른쪽 뒷바퀴는 하중이 빠져 0.25 처짐 → 네 바퀴가 다 땅에 닿음
        fl = 0.3 if (variant == "crashed" and s > 0) else 0.0
        droop = 0.25 if (variant == "crashed" and s < 0) else 0.0
        wheel(K, FAX, s * 3.85, WR, WR, 1.15, flat=fl)
        wheel(K, RAX, s * 4.2, WR - droop, WR, 0.95)
        wheel(K, RAX, s * 3.13, WR - droop, WR, 0.95)
        # 흙받이
        a, b = sorted((s * 3.6, s * 4.7))
        K.box("Trim", RAX - 2.55, RAX - 2.45, a, b, 0.9, 2.75)
    deform = None
    if variant == "crashed":
        # 범퍼 한쪽(오른쪽 -Y) 이 떨어져 늘어짐: 범퍼 상자를 따로 다시 만들고 기울임
        def deform(c, key):
            if c.x > 9.2:
                k = c.x - 9.2
                # 앞이 눌림(오른쪽이 더) + 보닛 가운데가 들림 (아핀 + 부드러운 들림)
                push = 0.34 + 0.08 * (-c.y / 4.4)
                lift = 0.0
                if 5.0 < c.z < 6.4 and abs(c.y) < 4.2:
                    lift = 0.55 * max(0.0, 1 - abs(c.y) / 4.2) * min(1.0, k / 2.0)
                return Vector((c.x - k * push, c.y, c.z - k * 0.07 + lift))
            return c
    obs = K.finish(col, deform)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    return "%s: %d objects, %d tris" % (asset, len(obs), tris)


def build_ambulances2():
    return build("Ambulance2_Open", "open") + "\n" + build("Ambulance2_Crashed", "crashed")
