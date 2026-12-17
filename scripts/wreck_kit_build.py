# Town2 폐차 키트 (2026-12-10, Blender 백그라운드, exec → build_type("Sedan"))
# 결정(사용자): 4종 Sedan·Hatch·Pickup·Van × 3상태 rust(녹슨 방치)·crash(사고 찌그러짐)·burnt(불탐), 비율 녹6·찌3·불1, PBR 텍스처.
# 좌표: 앞 = +X, 왼쪽 = +Y, 위 = +Z, 원점 = 바닥 중앙, 1 BU = 1 stud. Studio 모델 로컬 = (-x, z, y) → 앞이 Roblox -X.
# 구조:
#   몸통(Body) = 단면 고리를 X 로 이은 로프트 (폭·바닥·윗면 곡선 = SPECS 의 키 표, 단조 3차 보간). 바퀴 자리는 단면 바닥을 아치로 올림.
#   유리방(그린하우스) = 같은 방식의 로프트, 아래 끝은 몸통 윗면 속에 0.12 묻힘. 면마다 Body / Glass(창 번호 pane) 로 나눔.
#   Body 는 차종마다 한 번 UV 를 펴서(smart_project + pack) 세 상태가 같은 UV 를 씀 → 찌그러짐·처짐은 UV 뒤 꼭짓점 이동.
#   상태별: 창 깨짐(pane 지움 / GlassCrack), 바퀴(펑크·빠짐+브레이크 드럼·불탄 림), 범퍼 늘어짐, 앞 구겨짐, 지붕 처짐, 기울기.
#   텍스처는 Body 한 장(1024 아틀라스)만. 나머지 부품은 Studio 에서 색 + 재질.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils import noise as MN

COLS = {
    "Body": (0.32, 0.30, 0.26), "Glass": (0.05, 0.06, 0.065), "GlassCrack": (0.30, 0.32, 0.30), "Interior": (0.035, 0.032, 0.028),
    "Trim": (0.025, 0.025, 0.026), "Light": (0.55, 0.53, 0.45), "TailLight": (0.22, 0.02, 0.015), "Tire": (0.02, 0.02, 0.02),
    "Hub": (0.10, 0.065, 0.04), "Metal": (0.07, 0.05, 0.035),
}
STATES = ("Rust", "Crash", "Burnt")

SPECS = {
    "Sedan": dict(
        xf=13.0, xr=-13.0, crown=0.14,
        W=[(-13, 4.9), (-12.6, 5.12), (-11.4, 5.24), (-6, 5.3), (6, 5.3), (11.4, 5.22), (12.6, 5.12), (13, 4.95)],
        F=[(-13, 2.15), (-11.8, 1.6), (-10.6, 1.4), (10.6, 1.4), (11.9, 1.65), (13, 2.2)],
        T=[(-13, 4.85), (-12.75, 5.12), (-11.2, 5.24), (-7.4, 5.25), (5.3, 5.12), (8.5, 4.98), (11.6, 4.8), (12.65, 4.64), (12.95, 4.42), (13, 4.2)],
        R=[(-7.3, 7.0), (-4.6, 7.82), (-2.4, 7.98), (0, 8.04), (1.5, 7.98), (5.3, 7.0)],
        G=dict(xa=5.3, xA=1.5, xC=-3.9, xc=-7.3, inset=0.6, roof_in=1.2, pillars=[(-1.0, 0.32)], side_x0=-5.4, side_h=0.5),
        WH=dict(r=1.85, w=1.45, track=4.35, ax=(8.3, -8.0)),
        seams_side=[4.75, -1.0, -5.75], hood_x=5.5, trunk_x=-7.55,
        seats=dict(front=0.0, rear=-4.7),
    ),
    # 해치백: 길이 22.6, 짧은 보닛, 지붕이 뒤 끝까지 → 거의 선 뒷유리(해치), 두꺼운 C 기둥. 끝단 높이(F·T)·폭은 세단과 같게 (부품 고정 높이 때문).
    "Hatch": dict(
        xf=11.3, xr=-11.3, crown=0.14,
        W=[(-11.3, 4.85), (-10.9, 5.02), (-9.9, 5.1), (-4, 5.12), (5, 5.12), (9.9, 5.05), (10.9, 4.95), (11.3, 4.8)],
        F=[(-11.3, 2.2), (-10.85, 1.65), (-10.45, 1.4), (9.0, 1.4), (10.2, 1.62), (11.3, 2.2)],
        T=[(-11.3, 4.95), (-11.1, 5.22), (-10.5, 5.34), (-6, 5.32), (3.4, 5.15), (6.2, 4.98), (9.0, 4.78), (10.6, 4.6), (11.15, 4.4), (11.3, 4.2)],
        R=[(-10.75, 7.0), (-9.1, 7.55), (-7, 7.8), (-3, 7.96), (-0.2, 7.92), (3.6, 7.0)],
        G=dict(xa=3.6, xA=-0.2, xC=-9.1, xc=-10.75, inset=0.6, roof_in=1.2, pillars=[(-2.3, 0.3)], side_x0=-6.7, side_h=0.5),
        WH=dict(r=1.75, w=1.4, track=4.2, ax=(7.3, -8.4)),
        seams_side=[3.1, -2.3, -6.4], hood_x=3.8, trunk_x=-10.55, bwrap=1.12,
        seats=dict(front=-1.7, rear=-6.2),
    ),
    # 픽업트럭: 길이 27, 레귤러 캡(거의 선 뒷유리) + 열린 짐칸. 차체가 높음 → lift 0.75 (범퍼·그릴·번호판·등·텍스처 높이 게이트를 올림).
    # 새 키 (이 차종만): lift, bed(짐칸 고리), handles(문손잡이 x). 세단·해치백은 키가 없어 기존 계산 그대로.
    "Pickup": dict(
        xf=13.5, xr=-13.5, crown=0.14, lift=0.75,
        W=[(-13.5, 5.35), (-13.3, 5.5), (-12.5, 5.55), (-3, 5.55), (4, 5.55), (11, 5.5), (12.8, 5.35), (13.5, 5.15)],
        F=[(-13.5, 2.9), (-12.9, 2.35), (-12.4, 2.1), (11.5, 2.1), (12.7, 2.35), (13.5, 2.95)],
        T=[(-13.5, 5.95), (-13.3, 6.05), (-12.8, 6.1), (-3, 6.1), (4.4, 6.0), (7, 5.85), (11, 5.65), (12.9, 5.45), (13.35, 5.25), (13.5, 5.0)],
        R=[(-2.5, 8.4), (-2.0, 9.2), (-1.2, 9.4), (0.5, 9.45), (1.6, 9.35), (4.4, 8.4)],
        G=dict(xa=4.4, xA=1.4, xC=-1.85, xc=-2.5, inset=0.6, roof_in=1.2, pillars=[(-1.6, 0.25)], side_x0=-1.35, side_h=0.5),
        WH=dict(r=2.05, w=1.55, track=4.45, ax=(8.7, -7.7)),
        seams_side=[4.0, -2.3, -13.1], hood_x=4.7, trunk_x=-13.1, bwrap=1.9,
        seats=dict(front=-0.8, rear=None), handles=[-1.5],
        bed=dict(x0=-13.1, x1=-2.85, floor=3.5),
        rust_dz={(1, 1): 0.05},
    ),
    # 승합(밴): 길이 27.2, 짧은 보닛 + 큰 유리방(지붕이 뒤 끝까지, 기둥 B·C·D) + 높은 지붕 (설계안 docs/handoff/승합_설계안.md). 새 키 없음.
    "Van": dict(
        xf=13.6, xr=-13.6, crown=0.14, lift=0.5,
        W=[(-13.6, 5.2), (-13.4, 5.38), (-12.6, 5.45), (-3, 5.45), (6, 5.45), (10.5, 5.4), (12.8, 5.25), (13.6, 5.05)],
        F=[(-13.6, 2.65), (-13.0, 2.1), (-12.5, 1.85), (11.0, 1.85), (12.4, 2.1), (13.6, 2.7)],
        T=[(-13.6, 5.7), (-13.4, 5.82), (-12.8, 5.86), (-3, 5.88), (6.5, 5.82), (7.9, 5.7), (10.0, 5.42), (12.2, 5.1), (13.25, 4.9), (13.6, 4.7)],
        R=[(-13.35, 9.6), (-13.0, 10.15), (-12.0, 10.32), (-3, 10.42), (3.5, 10.38), (4.6, 10.2), (7.9, 9.2)],
        G=dict(xa=7.9, xA=4.6, xC=-13.0, xc=-13.35, inset=0.45, roof_in=0.8, pillars=[(1.6, 0.3), (-4.6, 0.3), (-9.6, 0.3)],
               side_x0=-12.2, side_h=0.5),
        WH=dict(r=1.95, w=1.5, track=4.4, ax=(9.0, -8.3)),
        seams_side=[7.4, 1.9, -4.9], hood_x=8.15, trunk_x=-13.15, bwrap=1.9,
        seats=dict(front=2.6, rear=-4.0), handles=[2.5, -4.3],
    ),
}


class Spec:
    def __init__(self, name):
        d = SPECS[name]; self.name = name; self.d = d
        for k, v in d.items():
            setattr(self, k, v)
        self.fW = pchip(d["W"]); self.fF = pchip(d["F"]); self.fT = pchip(d["T"]); self.fR = pchip(d["R"])


def pchip(keys):
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]; n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        t = (x - xs[i]) / h[i]; t2 = t * t; t3 = t2 * t
        return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i]
                + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1])
    return f


# ---------------- 메시 도구 ----------------
class Kit:
    def __init__(self, asset):
        self.asset = asset; self.bms = {}

    def bm(self, key):
        if key not in self.bms:
            b = bmesh.new(); b.loops.layers.uv.new("UVMap"); b.faces.layers.int.new("pane"); self.bms[key] = b
        return self.bms[key]

    def poly(self, key, pts, want=None, pane=-1):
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
        f[b.faces.layers.int["pane"]] = pane
        uv = b.loops.layers.uv.active
        ax = max(range(3), key=lambda i: abs(nw[i]))
        for lp in f.loops:
            c = lp.vert.co
            u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
            lp[uv].uv = (u / 4, v / 4)
        return f

    def box(self, key, x0, x1, y0, y1, z0, z1, M=None):
        cs = [Vector((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        cen = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        if M is not None:
            cs = [M @ c for c in cs]; cen = M @ cen
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            pts = [cs[i] for i in q]
            self.poly(key, pts, sum(pts, Vector()) / 4 - cen)

    def tube(self, key, pts, r, seg=8, M=None, cap=True):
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
        if cap:
            self.poly(key, rings[0], P[0] - P[1]); self.poly(key, rings[-1], P[-1] - P[-2])

    def sweep(self, key, path, prof, M=None):
        """수평 경로(path: (x, y)) 를 따라 단면 prof [(바깥 오프셋, z)] 를 민 띠 (범퍼). 바깥 = 차 중심 반대쪽."""
        rings = []; cens = []
        n = len(path)
        for i, (x, y) in enumerate(path):
            a = Vector(path[max(i - 1, 0)] + (0,)); b = Vector(path[min(i + 1, n - 1)] + (0,))
            t = (b - a).normalized(); nn = Vector((t.y, -t.x, 0))
            if nn.dot(Vector((x, y, 0))) < 0:
                nn = -nn
            rg = [Vector((x, y, z)) + nn * o for (o, z) in prof]
            zc = sum(z for _, z in prof) / len(prof); oc = sum(o for o, _ in prof) / len(prof)
            cen = Vector((x, y, zc)) + nn * oc
            if M is not None:
                rg = [M @ p for p in rg]; cen = M @ cen
            rings.append(rg); cens.append(cen)
        m = len(prof)
        for i in range(n - 1):
            for k in range(m):
                q = [rings[i][k], rings[i][(k + 1) % m], rings[i + 1][(k + 1) % m], rings[i + 1][k]]
                mid = (cens[i] + cens[i + 1]) / 2
                self.poly(key, q, sum(q, Vector()) / 4 - mid)
        self.poly(key, rings[0], cens[0] - cens[1]); self.poly(key, rings[-1], cens[-1] - cens[-2])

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
            ob.data.materials.append(prev_mat(key))
            obs.append(ob)
        self.bms = {}
        return obs


def prev_mat(key):
    m = bpy.data.materials.get("M_WK_" + key) or bpy.data.materials.new("M_WK_" + key)
    c = COLS.get(key, (0.3, 0.3, 0.3)); m.diffuse_color = (c[0], c[1], c[2], 1)
    return m


# ---------------- 몸통 ----------------
def arch_z(S, x, f):
    r = S.WH["r"]; R = r + 0.32; best = f + 0.35
    for ax in S.WH["ax"]:
        dx = abs(x - ax)
        if dx < R:
            best = max(best, r + math.sqrt(R * R - dx * dx))
    return best


def stations(S):
    G = S.G; r = S.WH["r"] + 0.32
    xs = [S.xr, S.xr + 0.15, S.xr + 0.4, S.xf - 0.4, S.xf - 0.15, S.xf]
    x = S.xr + 0.9
    while x < S.xf - 0.85:
        xs.append(x); x += 0.5 if x < S.xf - 5.0 else 0.25
    for ax in S.WH["ax"]:
        for k in range(-8, 9):
            xs.append(ax + r * k / 8)
    keys = [G["xa"], G["xA"], G["xC"], G["xc"], G["side_x0"], S.hood_x, S.trunk_x] + S.seams_side
    bd = S.d.get("bed")
    if bd:
        keys += [bd["x0"], bd["x1"], bd["x1"] + 0.3]
    for (pc, pw) in G["pillars"]:
        keys += [pc - pw, pc + pw]
    keys = sorted(set(round(k, 4) for k in keys))
    xs = sorted(xs)
    out = []
    for x in xs:
        if any(abs(x - k) < 0.12 for k in keys):
            continue
        if out and x - out[-1] < 0.12:
            continue
        out.append(x)
    out = sorted(out + keys)
    return out


def lower_ring(S, x):
    w = S.fW(x); f = S.fF(x); zt = S.fT(x); zsh = zt - 0.5
    za = min(arch_z(S, x, f), zsh - 0.3)
    wi = min(S.WH["track"] - S.WH["w"] / 2 - 0.25, w - 0.6)
    c = S.crown
    L = [(0, f), (wi * 0.5, f), (wi, f), (wi, za), (w - 0.3, za)]
    for t, dy in ((0.12, -0.12), (0.3, -0.04), (0.5, 0.0), (0.7, -0.02), (0.88, -0.08)):
        L.append((w + dy, za + (zsh - za) * t))
    bd = S.d.get("bed")
    if not bd:
        L += [(w - 0.14, zsh), (w - 0.4, zt - 0.1), (w - 0.85, zt + c * 0.35), (w * 0.5, zt + c * 0.85), (0, zt + c)]
    elif bd["x0"] - 1e-4 <= x <= bd["x1"] + 1e-4:          # 짐칸: 난간 위 → 안벽 → 바퀴집 혹 → 바닥 (점 수 = 닫힌 고리와 같음)
        zfl = bd["floor"]; zw = max(zfl, za + 0.2); yw = S.WH["track"] - S.WH["w"] / 2 - 0.35
        L += [(w - 0.1, zt - 0.15), (w - 0.3, zt), (w - 0.55, zt - 0.12), (w - 0.6, zw), (yw, zw), (yw - 0.3, zfl), (0, zfl)]
    else:
        L += [(w - 0.14, zsh), (w - 0.4, zt - 0.1), (w - 0.85, zt + c * 0.35), (w * 0.75, zt + c * 0.62), (w * 0.55, zt + c * 0.8),
              (w * 0.3, zt + c * 0.95), (0, zt + c)]
    return L


def full_ring(L, x):
    R = [Vector((x, y, z)) for (y, z) in L]
    R += [Vector((x, -y, z)) for (y, z) in reversed(L[1:-1])]
    return R


def open_ring(L, x):
    R = [Vector((x, y, z)) for (y, z) in L]
    R += [Vector((x, -y, z)) for (y, z) in reversed(L[:-1])]
    return R


def gh_h(G, x):
    if x >= G["xa"] or x <= G["xc"]:
        return 0.0
    if x >= G["xA"]:
        t = (G["xa"] - x) / (G["xa"] - G["xA"])
    elif x <= G["xC"]:
        t = (x - G["xc"]) / (G["xC"] - G["xc"])
    else:
        return 1.0
    return t * (1.15 - 0.15 * t)


def gh_ring(S, x, inner=0.0):
    G = S.G; h = gh_h(G, x)
    zb = S.fT(x) - 0.12; w = S.fW(x); wb = w - G["inset"]; wr = w - G["roof_in"]; zr = S.fR(x)
    tg = [(wb, zb), (wb - 0.05, zb + 0.4), (wr + 0.22, zr - 0.6), (wr, zr - 0.22), (wr * 0.55, zr - 0.03), (0, zr + 0.04)]
    L = [(y, zb + (z - zb) * h) for (y, z) in tg]
    if inner:
        L = [(max(0.0, y - inner) if y > 0 else 0.0, z - (inner if i >= 3 else 0.0)) for i, (y, z) in enumerate(L)]
    return L, h


def build_body(S, K):
    xs = stations(S); G = S.G
    rings = [full_ring(lower_ring(S, x), x) for x in xs]
    m = len(rings[0]); nh = (m + 2) // 2  # 반쪽 점 수
    for i in range(len(xs) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        cab = G["xc"] + 0.3 < xm < G["xa"] - 0.3
        for k in range(m):
            q = [rings[i][k], rings[i][(k + 1) % m], rings[i + 1][(k + 1) % m], rings[i + 1][k]]
            ls = k if k < nh - 1 else m - 1 - k
            key = "Interior" if (cab and ls >= 12) else "Body"     # 윗면 (세단·해치백 nh-3 = 12, 픽업도 앞 12점 같음)
            K.poly(key, q)
    # 앞·뒤 막음 (부채꼴)
    for idx, sgn in ((0, -1), (len(xs) - 1, 1)):
        rg = rings[idx]; x = xs[idx]
        c = Vector((x, 0, (S.fF(x) + S.fT(x)) / 2))
        for k in range(m):
            K.poly("Body", [c, rg[k], rg[(k + 1) % m]], (sgn, 0, 0))
    # 유리방
    gx = [x for x in xs if G["xc"] <= x <= G["xa"]]
    gr = []; gi = []
    for x in gx:
        L, h = gh_ring(S, x); gr.append(open_ring(L, x))
        Li, _ = gh_ring(S, x, inner=0.16); gi.append(open_ring(Li, x))
    mg = len(gr[0])  # 6 + 5 = 11 점, 10 칸 (열린 고리)
    half = 5
    xB = G["pillars"][0][0]
    for i in range(len(gx) - 1):
        xm = (gx[i] + gx[i + 1]) / 2; hm = gh_h(G, xm)
        for k in range(mg - 1):
            ls = k if k < half else (mg - 2 - k)
            side = 1 if k < half else -1
            key = "Body"; pane = -1
            if ls == 1:
                inpil = any(abs(xm - pc) < pw for pc, pw in G["pillars"])
                if hm > G["side_h"] and xm > G["side_x0"] and not inpil:
                    key = "Glass"; pane = (2 if xm > xB else 3) + (0 if side > 0 else 2)
            elif ls >= 3 and hm < 0.999:
                key = "Glass"; pane = 0 if xm > (G["xA"] + G["xC"]) / 2 else 1
            q = [gr[i][k], gr[i][k + 1], gr[i + 1][k + 1], gr[i + 1][k]]
            K.poly(key, q, pane=pane)
            if key == "Body" and ls >= 1:
                qi = [gi[i + 1][k], gi[i + 1][k + 1], gi[i][k + 1], gi[i][k]]
                K.poly("Interior", qi)
    return xs


def build_interior(S, K, burnt=False):
    G = S.G; T = S.fT
    xf_, xr_ = S.seats["front"], S.seats["rear"]
    zt = T(xf_)
    for s in (1, -1):
        y0, y1 = sorted((s * 0.6, s * 3.5))
        Mb = Matrix.Translation((xf_, 0, zt - 0.3)) @ Matrix.Rotation(math.radians(-14), 4, 'Y')
        K.box("Interior", -0.35, 0.35, y0, y1, 0.0, 2.25, Mb)                     # 등받이
        K.box("Interior", -0.25, 0.25, y0 * 0.6 + y1 * 0.4 - 0.0, y0 * 0.4 + y1 * 0.6, 2.2, 2.85, Mb)  # 머리받이
    if xr_ is not None:                                      # 픽업(레귤러 캡)은 뒷좌석 없음
        zr_ = T(xr_)
        Mr = Matrix.Translation((xr_ + 0.3, 0, zr_ - 0.3)) @ Matrix.Rotation(math.radians(-8), 4, 'Y')
        K.box("Interior", -0.4, 0.4, -3.7, 3.7, 0.0, 1.45, Mr)
    # 계기판: 앞유리 밑면 아래로 따라감
    xa = G["xa"]; x0 = xa - 3.0
    prof = []
    for j in range(7):
        x = x0 + (xa - 0.2 - x0) * j / 6
        L, h = gh_ring(S, x)
        zg = L[3][1] - 0.45
        prof.append((x, max(T(x) - 0.05, min(zg, T(x) + 1.15))))
    wd = S.fW(x0) - G["inset"] - 0.45
    pts_top = [Vector((x, 0, z)) for x, z in prof]
    for i in range(len(prof) - 1):
        a, b = prof[i], prof[i + 1]
        K.poly("Interior", [(a[0], -wd, a[1]), (b[0], -wd, b[1]), (b[0], wd, b[1]), (a[0], wd, a[1])], (0, 0, 1))
        for s in (1, -1):
            K.poly("Interior", [(a[0], s * wd, T(a[0]) - 0.1), (b[0], s * wd, T(b[0]) - 0.1), (b[0], s * wd, b[1]), (a[0], s * wd, a[1])], (0, s, 0))
    a = prof[0]
    K.poly("Interior", [(a[0], -wd, T(a[0]) - 0.1), (a[0], wd, T(a[0]) - 0.1), (a[0], wd, a[1]), (a[0], -wd, a[1])], (-1, 0, 0))
    if not burnt:
        # 운전대 (왼쪽 +Y)
        c = Vector((x0 - 0.35, 2.0, prof[0][1] - 0.15))
        ring = []
        for j in range(13):
            a_ = 2 * math.pi * j / 12
            ring.append(c + Vector((0.35 * math.sin(a_) * 0.45, 0.75 * math.cos(a_), 0.75 * math.sin(a_))))
        K.tube("Trim", ring, 0.09, seg=6, cap=False)
        K.tube("Trim", [c, c + Vector((0.9, 0, 0.35))], 0.1, seg=6)


def build_trim(S, K, state, rng):
    xf, xr = S.xf, S.xr; W = S.fW; T = S.fT
    lf = S.d.get("lift", 0.0)                                # 차체가 높은 차종 (픽업 0.75): 범퍼·그릴·번호판·등 높이를 올림
    prof = [(o, z + lf) for (o, z) in [(-0.12, 1.75), (0.3, 1.75), (0.45, 1.95), (0.45, 2.7), (0.3, 2.9), (-0.12, 2.9)]]

    def bumper_path(front):
        xe = xf if front else xr; sg = 1 if front else -1
        pts = []
        wrap = S.d.get("bwrap", 2.3)                         # 범퍼가 옆으로 감싸는 길이 (세단 2.3, 짧은 오버행은 타이어에 안 닿게 줄임)
        for j in range(4):
            x = xe - sg * (wrap - (wrap - 1.1) * j / 3)
            pts.append((x, W(x) - 0.08))
        xc_ = xe - sg * 1.05; yc_ = W(xc_) - 0.08 - 1.0
        for j in range(1, 6):
            a = math.radians(90 - 18 * j)
            pts.append((xc_ + sg * math.cos(a), yc_ + math.sin(a)))
        pts.append((xe + sg * -0.05, 0.0))
        full = pts + [(x, -y) for (x, y) in reversed(pts[:-1])]
        return full

    burnt = state == "Burnt"
    # 앞 범퍼 (불탄 차는 녹아 없어짐, 사고 차는 오른쪽이 떨어져 늘어짐 → deform 에서)
    if not burnt:
        K.sweep("Trim", bumper_path(True), prof)
    K.sweep("Trim", bumper_path(False), prof)
    # 그릴·번호판
    for j in range(8):                                       # 그릴 살 8 (조각이라 찌그러짐을 따라감)
        y0 = -2.3 + j * 0.575
        K.box("Trim", xf - 0.3, xf + 0.12, y0 + 0.04, y0 + 0.535, 3.05 + lf, 3.95 + lf)
    K.box("Trim", xr - 0.12, xr + 0.12, -1.1, 1.1, 3.0 + lf, 3.6 + lf)
    if not burnt:
        K.box("Trim", xf + 0.36, xf + 0.42, -1.1, 1.1, 2.0 + lf, 2.6 + lf)
    # 전조등·후미등
    lights = []
    for s in (1, -1):
        y0, y1 = sorted((s * 2.45, s * 4.05))
        lights.append(("Light", (xf - 0.3, xf + 0.15, y0, y1, 3.15 + lf, 3.85 + lf)))
        t0 = T(xr) - 0.85
        y0, y1 = sorted((s * 2.9, s * 4.1))
        lights.append(("TailLight", (xr - 0.15, xr + 0.3, y0, y1, t0, t0 + 0.55)))
    for i, (key, bx) in enumerate(lights):
        if burnt:
            key = "Trim"
        if state == "Crash" and i == 2:      # 오른쪽 전조등 깨져 없음
            continue
        if state == "Rust" and i == 0 and rng.random() < 0.5:
            continue
        K.box(key, *bx)
    # 거울 (불탄 차: 왼쪽만 남음)
    xa = S.G["xa"]
    for s in (1, -1):
        if burnt and s < 0:
            continue
        xm = xa - 0.55; zt = T(xm); w = W(xm)
        ya, yb = sorted((s * (w - 0.3), s * (w + 0.5)))
        K.box("Trim", xm - 0.12, xm + 0.12, ya, yb, zt - 0.3, zt - 0.05)
        ya, yb = sorted((s * (w + 0.4), s * (w + 1.15)))
        K.box("Trim", xm - 0.25, xm + 0.15, ya, yb, zt - 0.2, zt + 0.45)
    # 문 손잡이
    for xh in S.d.get("handles") or (S.seams_side[0] - 0.9, S.seams_side[1] - 0.9):
        w = W(xh); zs = T(xh) - 0.5
        for s in (1, -1):
            ya, yb = sorted((s * (w - 0.14), s * (w + 0.07)))
            K.box("Trim", xh - 0.35, xh + 0.35, ya, yb, zs - 0.42, zs - 0.27)
    # 배기관
    ze = 1.45 + lf * 0.5
    K.tube("Metal", [(xr + 1.8, -2.6, ze), (xr - 0.25, -2.6, ze)], 0.17, seg=8)


# ---------------- 바퀴 ----------------
def wheel(K, cx, cy, cz, r, w, flat=0.0, seg=20):
    """타이어(트레드·어깨·옆면) + 휠(오목) + 허브캡 + 너트 5."""
    s = 1 if cy > 0 else -1
    yo, yi = cy + s * w / 2, cy - s * w / 2
    rr = [r, r - 0.14, r * 0.6]

    def ring(rad, y):
        out = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            z = cz + rad * math.sin(a); x = cx + rad * math.cos(a)
            if flat > 0 and rad > r * 0.7:
                z = max(z, cz - r + flat)
                if z < cz - r + flat + 0.25:          # 펑크: 옆으로 불룩
                    pass
            out.append(Vector((x, y, z)))
        return out
    ys = [yi, yi + s * 0.13, yo - s * 0.13, yo]
    rings = [ring(rr[1], ys[0]), ring(rr[0], ys[1]), ring(rr[0], ys[2]), ring(rr[1], ys[3]),
             ring(rr[2], yo - s * 0.05), ring(rr[2] * 0.97, yo - s * 0.32)]
    C = Vector((cx, cy, cz)); axis = Vector((0, s, 0))
    for k in range(5):
        a, b = rings[k], rings[k + 1]
        key = "Tire" if k < 4 else "Hub"
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i], a[j], b[j], b[i]]
            mid = sum(q, Vector()) / 4
            rad = mid - C - axis * (mid - C).dot(axis)
            if k == 3:
                want = axis
            elif k == 4:
                want = -rad
            elif k == 0:
                want = -axis * 0.5 + rad.normalized()
            elif k == 2:
                want = axis * 0.5 + rad.normalized()
            else:
                want = rad
            K.poly(key, q, want)
    K.poly("Tire", rings[0], -axis)
    K.poly("Hub", rings[5], axis)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        px, pz = cx + 0.42 * math.cos(a), cz + 0.42 * math.sin(a)
        y0 = yo - s * 0.32
        ya, yb = sorted((y0 - s * 0.03, y0 + s * 0.12))
        K.box("Metal", px - 0.07, px + 0.07, ya, yb, pz - 0.07, pz + 0.07)


def rim(K, cx, cy, cz, rr, w, seg=18):
    """불탄 차: 타이어 없이 림만 (테 2 + 가운데 판 + 구멍 5)."""
    s = 1 if cy > 0 else -1
    yo, yi = cy + s * w / 2, cy - s * w / 2
    pts = []
    K.tube("Hub", [(cx, yi, cz), (cx, yi + s * 0.18, cz)], rr, seg=seg)
    K.tube("Hub", [(cx, yo - s * 0.18, cz), (cx, yo, cz)], rr, seg=seg, cap=False)     # 바깥 테 (속 빈 고리)
    K.tube("Hub", [(cx, yi + s * 0.1, cz), (cx, yo - s * 0.5, cz)], rr - 0.12, seg=seg)  # 접시 (0.5 들어감)
    K.tube("Metal", [(cx, yo - s * 0.55, cz), (cx, yo - s * 0.35, cz)], 0.4, seg=10)


def drum(K, cx, cy, cz):
    s = 1 if cy > 0 else -1
    K.tube("Metal", [(cx, cy - s * 0.45, cz), (cx, cy + s * 0.2, cz)], 1.0, seg=16)
    K.tube("Metal", [(cx, cy + s * 0.12, cz), (cx, cy + s * 0.45, cz)], 0.45, seg=10)


# ---------------- 상태 ----------------
def dent_field(S, rng, n, depth):
    dents = []
    for _ in range(n):
        side = rng.choice((1, -1))
        if rng.random() < 0.75:
            x = rng.uniform(S.xr + 1.5, S.xf - 1.5); z = rng.uniform(2.2, S.fT(x) - 0.4)
            c = Vector((x, side * S.fW(x), z)); d = Vector((0, -side, 0))
        else:
            x = rng.uniform(S.G["xC"], S.G["xA"]); c = Vector((x, rng.uniform(-2, 2), S.fR(x))); d = Vector((0, 0, -1))
        dents.append((c, rng.uniform(1.0, 2.2), d, depth * rng.uniform(0.6, 1.2)))
    return dents


def sstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def make_field(S, state, seed):
    rng = random.Random(seed)
    dents = dent_field(S, rng, {"Rust": 5, "Crash": 7, "Burnt": 6}[state], {"Rust": 0.18, "Crash": 0.28, "Burnt": 0.22}[state])
    o1 = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    amp = {"Rust": 0.04, "Crash": 0.06, "Burnt": 0.07}[state]
    xf = S.xf; W0 = S.fW(0); Tref = S.fT(xf - 1.5); Tcab = S.fT((S.G["xA"] + S.G["xC"]) / 2)

    def f(c):
        p = c.copy()
        n = MN.noise_vector(c * 0.28 + o1)
        p += Vector((n.x * 0.25, n.y, n.z)) * amp
        for (dc, R, d, dep) in dents:
            dd = (c - dc).length
            if dd < R:
                p += d * dep * (1 - (dd / R) ** 2) ** 2
        if state == "Crash":
            x0 = xf - 4.6                                             # 보닛 들림·처짐 구역 (위아래로만)
            xp = S.WH["ax"][0] + S.WH["r"] + 0.32 + 0.25              # 앞뒤로 눌리는 구역은 앞바퀴 아치 앞에서 시작 (타이어 안 뚫게)
            Lp = xf - xp
            if c.x > xp:
                kp = c.x - xp; tp = kp / Lp
                push = 0.42 + 0.22 * max(0.0, -c.y / W0)
                kc = Lp - 0.5                                         # 맨 앞 0.5 (그릴·등·범퍼 두께) 는 통째로 밀림
                g = kp * (1 - push) if kp < kc else kc * (1 - push) + (kp - kc)
                p.x = xp + g + (p.x - c.x)
                p.y = p.y * (1 - 0.07 * tp * (1 if c.y < 0 else 0.3))
                fold_y = (abs(((kp / 0.7) % 2.0) - 1.0) - 0.5) * 0.4 * tp
            else:
                fold_y = 0.0
            if c.x > x0:
                k = c.x - x0; t = k / 4.6
                u = min(1.0, t * 1.15)
                tent = max(0.0, 1 - abs(u - 0.52) / 0.3)               # 보닛 가운데가 ∧ 로 꺾여 들림
                fold = (abs(((k / 0.85) % 2.0) - 1.0) - 0.5) * 0.45 * t  # 접힘 (삼각파)
                # 위치만의 매끈한 함수여야 부품(몸통·등·그릴)이 같이 움직임 → 높이 기준은 상수 Tref
                wt = sstep(Tref - 1.3, Tref - 0.5, c.z)
                p.z += (0.95 * tent * max(0.0, 1 - abs(c.y) / W0) ** 0.35 + fold * 0.6) * wt
                p.y += fold_y * max(-1.0, min(1.0, c.y)) * (1 - wt)
                p.z -= 0.22 * max(0.0, (c.x - xp) / Lp) ** 2
        if state == "Burnt":
            gx = S.G
            wr = sstep(Tcab + 0.8, Tcab + 1.8, c.z)
            if wr > 0:
                xm = (gx["xA"] + gx["xC"]) / 2; L = (gx["xA"] - gx["xC"]) / 2 + 1.5
                u = max(0.0, 1 - ((c.x - xm) / L) ** 2)
                p.z -= 0.32 * u * max(0.0, 1 - (c.y / W0) ** 2) * wr
        return p
    return f


def plane_matrix(S, corner_dz):
    """corner_dz = {(i_axle, side): dz} → 최소제곱 평면 z = a x + b y + c → 회전 + 이동."""
    A = []; B = []
    for (ia, sd), dz in corner_dz.items():
        A.append((S.WH["ax"][ia], sd * S.WH["track"], 1.0)); B.append(dz)
    # 정규방정식 3x3
    import itertools
    M = [[sum(a[i] * a[j] for a in A) for j in range(3)] for i in range(3)]
    v = [sum(a[i] * b for a, b in zip(A, B)) for i in range(3)]
    sol = Matrix(M).inverted() @ Vector(v)
    a, b, c = sol
    n = Vector((-a, -b, 1.0)).normalized()
    R = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
    return Matrix.Translation((0, 0, c)) @ R


def bake_body_mesh(S):
    """차종마다 Body 메시 한 번 만들고 UV 펴서 보관 (WKB_<종>_Body). 세 상태가 복사해 씀."""
    name = "WKB_%s_Body" % S.name
    me = bpy.data.meshes.get(name)
    if me is not None:
        return me
    K = Kit("WKB_" + S.name)
    build_body(S, K)
    b = K.bms["Body"]
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=0.0005)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me)
    col = bpy.data.collections.get("WK_WORK") or bpy.data.collections.new("WK_WORK")
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.004, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # 밑면(안 보임)·바퀴 집 안쪽은 UV 를 줄여 보이는 면에 해상도를 몰아줌
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table()
    bd = S.d.get("bed")
    for f in bm.faces:
        nz = f.normal.z; c = f.calc_center_median()
        if bd and bd["x0"] - 0.05 <= c.x <= bd["x1"] + 0.05 and c.z > bd["floor"] - 0.1:
            continue                                         # 짐칸 안쪽(바닥·벽·혹)은 보이는 면
        if nz < -0.5 or (c.z < 4.2 and abs(c.y) < S.fW(c.x) - 0.5 and abs(f.normal.y) > 0.5):
            cu = sum((lp[uvl].uv for lp in f.loops), Vector((0, 0))) / len(f.loops)
            for lp in f.loops:
                lp[uvl].uv = cu + (lp[uvl].uv - cu) * 0.25
    bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.hide_render = True
    return me


def build_state(name, state, seed=1):
    S = Spec(name)
    asset = "Wreck_%s_%s" % (name, state)
    col = bpy.data.collections.get(asset)
    if col is None:
        col = bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed * 7919 + STATES.index(state))
    base = bake_body_mesh(S)
    body = bpy.data.objects.new(asset + "_Body", base.copy()); body.data.name = asset + "_Body"; col.objects.link(body)
    body.data.materials.clear(); body.data.materials.append(prev_mat("Body"))
    K = Kit(asset)
    # 유리방(유리·안쪽) — Body 는 버림
    build_body(S, K)
    K.bms.pop("Body").free()
    gl = K.bms.get("Glass")
    lay = gl.faces.layers.int["pane"]
    if state == "Burnt":
        K.bms.pop("Glass").free()
    else:
        drop = set(rng.sample([2, 3, 4, 5], 2)) if state == "Rust" else {4}
        have = {f[lay] for f in gl.faces}
        drop = {p if p in have else p - 1 for p in drop}      # 픽업(옆창 한 장): 3→2, 5→4
        crack = {0} if state == "Rust" else {0, 2}
        kill = [f for f in gl.faces if f[lay] in drop]
        bmesh.ops.delete(gl, geom=kill, context='FACES')
        cb = K.bm("GlassCrack")
        for f in [f for f in gl.faces if f[lay] in crack]:
            K.poly("GlassCrack", [v.co.copy() for v in f.verts], pane=f[lay])
        bmesh.ops.delete(gl, geom=[f for f in gl.faces if f[lay] in crack], context='FACES')
    build_interior(S, K, burnt=state == "Burnt")
    build_trim(S, K, state, rng)
    if "EXTRA_PARTS" in globals():                          # 차종별 덧붙임 부품 (경광등 등) — 찌그러짐·기울기를 몸통과 같이 받음
        EXTRA_PARTS(S, K, state)

    def pre(c, key):
        if state == "Crash" and key == "Trim" and c.x > S.xf - 2.6 and c.z < 2.92 + S.d.get("lift", 0.0) and c.y < 1.0:
            t = max(0.0, (-c.y + 1.0) / (S.fW(0) + 1.0))
            return Vector((c.x + 0.25 * t, c.y, c.z - 1.05 * t ** 1.4))
        return c
    obs = K.finish(col, pre) + [body]
    fld = make_field(S, state, seed * 31 + STATES.index(state))
    WH = S.WH; r = WH["r"]
    if state == "Rust":
        miss = (0, 1)
        dz = {(0, 1): -(r - 1.0), (0, -1): -0.3, (1, 1): -0.15, (1, -1): -0.25}
        flats = {(1, -1): 0.3, (0, -1): 0.25}
        dz.update(S.d.get("rust_dz", {}))                    # 차종별 덮어쓰기 (픽업: 앞왼쪽이 1.05 내려가 뒷왼쪽 바퀴집이 타이어에 닿음 → 뒷왼쪽 올림)
    elif state == "Crash":
        miss = None
        dz = {(0, 1): -0.05, (0, -1): -0.4, (1, 1): 0.0, (1, -1): -0.05}
        flats = {(0, -1): 0.38}
    else:
        miss = None
        dz = {(0, 1): -(r - 1.3) - 0.1, (0, -1): -(r - 1.3) + 0.05, (1, 1): -(r - 1.3), (1, -1): -(r - 1.3) - 0.08}
        flats = {}
    M = plane_matrix(S, dz)
    for ob in obs:
        me = ob.data
        for v in me.vertices:
            v.co = M @ fld(v.co)
        me.update()
    # 바퀴: 몸통 기울기로 옮긴 자리의 x, y, 땅에 닿게 z
    KW = Kit(asset + "_Wheel")
    for ia, ax in enumerate(WH["ax"]):
        for sd in (1, -1):
            p = M @ Vector((ax, sd * WH["track"], r))
            if state == "Burnt":
                rim(KW, p.x, sd * WH["track"], 1.3, 1.3, WH["w"] - 0.1)
            elif miss == (ia, sd):
                drum(KW, p.x, sd * (WH["track"] - 0.2), 1.0)
            else:
                fl = flats.get((ia, sd), 0.0)
                wheel(KW, p.x, sd * WH["track"], r - fl, r, WH["w"], flat=fl)
    obs += KW.finish(col)
    for ob in obs:
        smooth(ob, 38 if ob.name.endswith("_Body") or "Interior" in ob.name else 30)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    return "%s: %d parts, %d tris" % (asset, len(obs), tris)


def smooth(ob, deg):
    me = ob.data
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(deg))
    except AttributeError:
        pass


def build_type(name, seed=1):
    return [build_state(name, st, seed) for st in STATES]


# ---------------- 미리보기 (Workbench, 모양 확인용) ----------------
def preview(name, path, angle="front", engine='BLENDER_WORKBENCH'):
    sc = bpy.context.scene
    if engine:
        try:
            sc.render.engine = engine
        except TypeError:
            pass
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
    sc.render.resolution_x = 1400; sc.render.resolution_y = 700
    offs = {}
    for i, st in enumerate(STATES):
        col = bpy.data.collections.get("Wreck_%s_%s" % (name, st))
        if col is None:
            continue
        for o in col.objects:
            o.location = (0, (1 - i) * 16, 0)
    cam = bpy.data.objects.get("WK_Cam")
    if cam is None:
        cam = bpy.data.objects.new("WK_Cam", bpy.data.cameras.new("WK_Cam")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.lens = 30
    pos, tgt = {"front": ((34, 30, 16), (0, 0, 4)), "rear": ((-34, -30, 14), (0, 0, 4)), "side": ((0, 62, 9), (0, 0, 4)),
                "top": ((8, 0, 60), (0, 0, 4)), "crash": ((24, -10, 8), (8, 0, 3.5)), "rustc": ((22, 26, 7), (4, 16, 3.5)),
                "burntc": ((20, -30, 9), (2, -16, 3.5))}[angle]
    cam.location = pos
    d = Vector(tgt) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    gnd = bpy.data.objects.get("WK_Ground")
    if gnd is None:
        me = bpy.data.meshes.new("WK_Ground"); me.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)])
        gnd = bpy.data.objects.new("WK_Ground", me); sc.collection.objects.link(gnd)
        m = bpy.data.materials.new("M_WK_Ground"); m.diffuse_color = (0.25, 0.24, 0.22, 1); me.materials.append(m)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for i, st in enumerate(STATES):
        col = bpy.data.collections.get("Wreck_%s_%s" % (name, st))
        if col:
            for o in col.objects:
                o.location = (0, 0, 0)
    return path


# ---------------- 텍스처 (Body 아틀라스 1024, 물체 좌표 절차 셰이더 → 굽기) ----------------
# 녹(Rust·Crash 공용): Normal·Roughness·Metalness 한 벌 + 페인트 색마다 Color. 불탐(Burnt): 네 장 따로.
# 색 기준 = 맵 BurntBus/가로등 철 SA (평균 sRGB 119,110,84 — 먼지 낀 베이지·갈색).
PAINTS = {   # 선형 RGB
    "Sedan": {"White": (0.40, 0.38, 0.32), "Red": (0.20, 0.035, 0.025), "Blue": (0.075, 0.11, 0.15)},
    "Hatch": {"Green": (0.075, 0.12, 0.065), "Yellow": (0.40, 0.27, 0.05), "White": (0.38, 0.37, 0.33)},
    "Pickup": {"Blue": (0.055, 0.095, 0.18), "Gray": (0.17, 0.17, 0.16), "Red": (0.24, 0.055, 0.032)},    "Van": {"White": (0.42, 0.41, 0.37), "Beige": (0.33, 0.27, 0.17), "Sky": (0.16, 0.25, 0.33)},
}
TEX_OUT = "D:\\god\\exports\\textures\\wreck\\"


def _tk():
    if "mrange" not in globals():
        exec(open(r"D:\god\scripts\tex_kit.py", encoding="utf-8").read(), globals())


def _nz(nt, vec, scale, detail=5, rough=0.6, w=0.0, aniso=None):
    v = vec
    if aniso is not None:
        vm = N(nt, "ShaderNodeVectorMath"); vm.operation = 'MULTIPLY'
        nt.links.new(vec.outputs[0] if hasattr(vec, "outputs") else vec, vm.inputs[0]); vm.inputs[1].default_value = aniso
        v = vm
    n = N(nt, "ShaderNodeTexNoise"); n.noise_dimensions = '4D'
    nt.links.new(v.outputs[0], n.inputs["Vector"]); n.inputs["W"].default_value = w + globals().get("NOISE_W", 0.0)   # 녹·얼룩 자리 바꾸기
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    return n


def _max(nt, a, ao, b, bo):
    n = mathn(nt, "MAXIMUM"); L(nt, a, ao, n, 0); L(nt, b, bo, n, 1); return n


def _lin(nt, a, ao, k, c):
    n = mathn(nt, "MULTIPLY_ADD"); L(nt, a, ao, n, 0); n.inputs[1].default_value = k; n.inputs[2].default_value = c; return n


def _add(nt, a, ao, b, bo):
    n = mathn(nt, "ADD"); L(nt, a, ao, n, 0); L(nt, b, bo, n, 1); return n


def body_mat(S, kind, paint=None, label=""):
    """kind = 'rust' | 'burnt'. 출력 OUT_Color / OUT_Rough / OUT_Metal (Emission), OUT_Normal (Principled+Bump)."""
    _tk()
    name = "M_WKT_%s_%s%s" % (S.name, kind, label)
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    tc = N(nt, "ShaderNodeTexCoord")
    P = N(nt, "ShaderNodeVectorMath"); P.operation = 'ADD'; L(nt, tc, "Object", P, 0)      # 통과용
    sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, tc, "Object", sp, 0)
    geo = N(nt, "ShaderNodeNewGeometry"); sn = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo, "Normal", sn, 0)
    img = N(nt, "ShaderNodeTexImage"); img.name = "BAKE_TARGET"
    up = mrange(nt, sn, 2, 0.45, 0.85, 0.0, 1.0)
    ay = mathn(nt, "ABSOLUTE"); L(nt, sn, 1, ay, 0); side = mrange(nt, ay, 0, 0.5, 0.8, 0.0, 1.0)
    lf = S.d.get("lift", 0.0)
    low = mrange(nt, sp, 2, 1.7 + lf, 3.3 + lf, 1.0, 0.0)
    big = _nz(nt, P, 0.22, 5, 0.6, 1.0); mid = _nz(nt, P, 0.9, 8, 0.65, 2.0); fine = _nz(nt, P, 3.6, 10, 0.7, 3.0)
    # 모서리 (Bevel 법선 · 원래 법선)
    bev = N(nt, "ShaderNodeBevel"); bev.inputs["Radius"].default_value = 0.12; bev.samples = 8
    dt = N(nt, "ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; L(nt, bev, 0, dt, 0); L(nt, geo, "Normal", dt, 1)
    edge = mrange(nt, dt, "Value", 0.985, 0.88, 0.0, 1.0)
    ao = N(nt, "ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 1.2; ao.samples = 12
    # 이음새 (문·보닛·트렁크): |x - s| 가 0.035 안
    seam = None
    for sx in S.seams_side:
        d = mathn(nt, "SUBTRACT", None, sx); L(nt, sp, 0, d, 0); a = mathn(nt, "ABSOLUTE"); L(nt, d, 0, a, 0)
        ln = mul(nt, mrange(nt, a, 0, 0.03, 0.055, 1.0, 0.0), 0, side, 0)
        ln = mul(nt, ln, 0, mrange(nt, sp, 2, 1.9 + lf, 2.1 + lf, 0.0, 1.0), 0)
        seam = ln if seam is None else _max(nt, seam, 0, ln, 0)
    W0 = S.fW(0) - 0.75
    ayP = mathn(nt, "ABSOLUTE"); L(nt, sp, 1, ayP, 0)
    for sx, sg in ((S.hood_x, 1), (S.trunk_x, -1)):
        d = mathn(nt, "SUBTRACT", None, sx); L(nt, sp, 0, d, 0); a = mathn(nt, "ABSOLUTE"); L(nt, d, 0, a, 0)
        ln = mul(nt, mrange(nt, a, 0, 0.03, 0.055, 1.0, 0.0), 0, mrange(nt, ayP, 0, W0, W0 + 0.05, 1.0, 0.0), 0)
        dy = mathn(nt, "SUBTRACT", None, W0); L(nt, ayP, 0, dy, 0); ay2 = mathn(nt, "ABSOLUTE"); L(nt, dy, 0, ay2, 0)
        inx = mrange(nt, sp, 0, sx - 0.02 * sg, sx + 0.02 * sg, 0.0, 1.0) if sg > 0 else mrange(nt, sp, 0, sx + 0.02, sx - 0.02, 0.0, 1.0)
        ln2 = mul(nt, mrange(nt, ay2, 0, 0.03, 0.055, 1.0, 0.0), 0, inx, 0)
        ln = mul(nt, _max(nt, ln, 0, ln2, 0), 0, up, 0)
        seam = _max(nt, seam, 0, ln, 0)
    if kind == "rust":
        streakn = _nz(nt, P, 1.0, 4, 0.5, 4.0, aniso=(2.4, 2.4, 0.12))
        streak = mul(nt, mul(nt, mrange(nt, streakn, "Fac", 0.6, 0.7, 0.0, 1.0), 0, side, 0), 0, mrange(nt, sp, 2, 2.0, 5.0, 0.25, 1.0), 0)
        r1 = mul(nt, mrange(nt, big, "Fac", 0.5, 0.58, 0.0, 1.0), 0, _lin(nt, up, 0, 0.5, 0.5), 0)
        r2 = mul(nt, low, 0, mrange(nt, madd(nt, fine, "Fac", 0.25, mid, "Fac"), 0, 0.55, 0.68, 0.0, 1.0), 0)
        r3 = mul(nt, edge, 0, mrange(nt, fine, "Fac", 0.4, 0.6, 0.0, 1.0), 0)
        r4 = mul(nt, up, 0, mrange(nt, mid, "Fac", 0.55, 0.6, 0.0, 1.0), 0)
        rs = _max(nt, _max(nt, r1, 0, r2, 0), 0, _max(nt, r3, 0, r4, 0), 0)
        rs = _max(nt, rs, 0, mul(nt, streak, 0, mrange(nt, fine, "Fac", 0.3, 0.7, 0.5, 0.9), 0), 0)
        ragged = madd(nt, fine, "Fac", 0.45, rs, 0)
        rustm = mrange(nt, ragged, 0, 0.62, 0.7, 0.0, 1.0)
        primer = mul(nt, mrange(nt, madd(nt, mid, "Fac", 0.7, mul(nt, fine, "Fac", fine, "Fac"), 0), 0, 0.69, 0.72, 0.0, 1.0), 0,
                     mrange(nt, rustm, 0, 0, 1, 1, 0), 0)
        pc = paint(nt, sp, sn) if callable(paint) else rgb(nt, paint)      # 함수면 도색 무늬 (경찰차 = police_car_build.py)
        bleach = mix(nt, mul(nt, up, 0, mrange(nt, big, "Fac", 0.3, 0.7, *globals().get("BLEACH", (0.35, 0.65))), 0), 0, pc, rgb(nt, (0.42, 0.40, 0.34)))
        dustn = mrange(nt, mid, "Fac", 0.25, 0.75, *globals().get("DUST", (0.1, 0.6)))
        c1 = mix(nt, dustn, 0, bleach, rgb(nt, (0.21, 0.18, 0.12)))
        c2 = mix(nt, primer, 0, c1, rgb(nt, (0.30, 0.29, 0.27)))
        rc = mix(nt, mrange(nt, fine, "Fac", 0.35, 0.65, 0.0, 1.0), 0, rgb(nt, (0.25, 0.105, 0.04)), rgb(nt, (0.10, 0.045, 0.022)))
        rc = mix(nt, mul(nt, mrange(nt, mid, "Fac", 0.6, 0.7, 0.0, 0.7), 0, up, 0), 0, rc, rgb(nt, (0.36, 0.16, 0.055)))
        c3 = mix(nt, rustm, 0, c2, rc)
        dirt = mul(nt, low, 0, mrange(nt, mid, "Fac", 0.2, 0.7, 0.45, 0.95), 0)
        c4 = mix(nt, _lin(nt, dirt, 0, 0.7, 0.0), 0, c3, rgb(nt, (0.17, 0.145, 0.10)))
        c5 = N(nt, "ShaderNodeMix"); c5.data_type = 'RGBA'; c5.blend_type = 'MULTIPLY'; c5.inputs[0].default_value = 0.65
        nt.links.new(c4.outputs[2], c5.inputs[6]); nt.links.new(ao.outputs["Color"], c5.inputs[7])
        col = mix(nt, mrange(nt, seam, 0, 0, 1, 0, 0.85), 0, c5, rgb(nt, (0.025, 0.022, 0.02)))
        rough = madd(nt, rustm, 0, 0.32, madd(nt, dirt, 0, 0.18, _lin(nt, primer, 0, 0.2, 0.55), 0), 0)
        bare = mul(nt, edge, 0, mrange(nt, rustm, 0, 0, 1, 1, 0), 0)
        metal = madd(nt, bare, 0, 0.35, _lin(nt, rustm, 0, 0.12, 0.0), 0)
        pits = N(nt, "ShaderNodeTexVoronoi"); pits.inputs["Scale"].default_value = 9.0; L(nt, P, 0, pits, "Vector")
        pit = mrange(nt, pits, "Distance", 0.0, 0.15, 1.0, 0.0)
        h = madd(nt, mrange(nt, rustm, 0, 0, 1, 1, 0), 0, 0.5, mul(nt, rustm, 0, madd(nt, fine, "Fac", 0.6, _lin(nt, pit, 0, -0.5, 0.0), 0), 0), 0)
        h = madd(nt, primer, 0, -0.15, h, 0)
        h = madd(nt, seam, 0, -1.2, h, 0)
        out_normal(nt, h, 0, 0.55, 0.05)
    else:
        streakn = _nz(nt, P, 1.0, 4, 0.5, 5.0, aniso=(2.0, 2.0, 0.15))
        heat = mrange(nt, madd(nt, big, "Fac", 1.2, mrange(nt, sp, 2, 2.0, 5.5, -0.6, 0.6), 0), 0, 0.2, 0.9, 0.0, 1.0)
        remnant = mul(nt, mrange(nt, sp, 2, 2.1, 3.0, 1.0, 0.0), 0, mrange(nt, madd(nt, fine, "Fac", 0.4, mid, "Fac"), 0, 0.62, 0.7, 0.0, 1.0), 0)
        soot = mrange(nt, madd(nt, mid, "Fac", 0.8, fine, "Fac"), 0, 0.75, 0.95, 0.0, 1.0)
        ash = mul(nt, up, 0, mrange(nt, madd(nt, fine, "Fac", 0.6, big, "Fac"), 0, 0.85, 0.98, 0.0, 1.0), 0)
        streak = mul(nt, mrange(nt, streakn, "Fac", 0.58, 0.68, 0.0, 1.0), 0, side, 0)
        base = mix(nt, mrange(nt, fine, "Fac", 0.3, 0.7, 0.0, 1.0), 0, rgb(nt, (0.22, 0.085, 0.03)), rgb(nt, (0.085, 0.038, 0.02)))
        b1 = mix(nt, mrange(nt, heat, 0, 0, 1, 1, 0), 0, base, rgb(nt, (0.06, 0.055, 0.05)))
        b2 = mix(nt, soot, 0, b1, rgb(nt, (0.016, 0.015, 0.014)))
        b3 = mix(nt, _lin(nt, streak, 0, 0.7, 0.0), 0, b2, rgb(nt, (0.14, 0.06, 0.025)))
        b4 = mix(nt, ash, 0, b3, rgb(nt, (0.30, 0.285, 0.26)))
        b5 = mix(nt, remnant, 0, b4, rgb(nt, (0.11, 0.115, 0.12)))
        b6 = mix(nt, _lin(nt, low, 0, 0.6, 0.0), 0, b5, rgb(nt, (0.15, 0.13, 0.09)))
        c5 = N(nt, "ShaderNodeMix"); c5.data_type = 'RGBA'; c5.blend_type = 'MULTIPLY'; c5.inputs[0].default_value = 0.7
        nt.links.new(b6.outputs[2], c5.inputs[6]); nt.links.new(ao.outputs["Color"], c5.inputs[7])
        col = mix(nt, mrange(nt, seam, 0, 0, 1, 0, 0.7), 0, c5, rgb(nt, (0.012, 0.011, 0.01)))
        rough = madd(nt, ash, 0, 0.05, madd(nt, remnant, 0, -0.2, _lin(nt, soot, 0, 0.05, 0.88), 0), 0)
        metal = _lin(nt, mul(nt, edge, 0, mrange(nt, soot, 0, 0, 1, 1, 0), 0), 0, 0.3, 0.08)
        blis = N(nt, "ShaderNodeTexVoronoi"); blis.inputs["Scale"].default_value = 6.0; L(nt, P, 0, blis, "Vector")
        bl = mrange(nt, blis, "Distance", 0.0, 0.35, 1.0, 0.0)
        h = madd(nt, fine, "Fac", 0.7, mul(nt, bl, 0, remnant, 0), 0)
        h = madd(nt, seam, 0, -1.0, h, 0)
        out_normal(nt, h, 0, 0.7, 0.05)
    out_emit(nt, "Color", col, 2 if col.bl_idname == "ShaderNodeMix" else 0)
    out_emit(nt, "Rough", rough, 0 if rough.bl_idname != "ShaderNodeMix" else 2)
    out_emit(nt, "Metal", metal, 0 if metal.bl_idname != "ShaderNodeMix" else 2)
    return m


def bake_textures(name, jobs=None, size=1024, samples=16):
    """jobs = [(kind, paint|None, 채널)]. 채널 Color/Rough/Metal/Normal. 파일 = Wreck<종><Rust|Burnt><색?>_<Color|Normal|Roughness|Metalness>.png"""
    import os
    S = Spec(name); os.makedirs(TEX_OUT, exist_ok=True)
    me = bake_body_mesh(S); ob = bpy.data.objects[me.name]
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'; sc.render.bake.margin = 8; sc.render.bake.normal_space = 'TANGENT'
    for o in sc.objects:
        o.hide_render = o is not ob
        o.select_set(False)
    ob.hide_render = False; ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    if jobs is None:
        jobs = [("rust", None, ch) for ch in ("Normal", "Rough", "Metal")] + [("rust", p, "Color") for p in PAINTS[name]] + \
               [("burnt", None, ch) for ch in ("Color", "Normal", "Rough", "Metal")]
    chn = {"Color": "Color", "Normal": "Normal", "Rough": "Roughness", "Metal": "Metalness"}
    done = []
    for kind, paint, ch in jobs:
        if kind == "rust":
            pk = paint or list(PAINTS[name])[0]
            mat = body_mat(S, "rust", PAINTS[name][pk], pk)
        else:
            mat = body_mat(S, "burnt")
        nt = mat.node_tree
        ob.data.materials.clear(); ob.data.materials.append(mat)
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        nt.links.new(nt.nodes["OUT_" + ch].outputs[0], out.inputs["Surface"])
        fname = "Wreck%s%s%s_%s" % (name, "Rust" if kind == "rust" else "Burnt", (paint or "") if ch == "Color" else "", chn[ch])
        im = bpy.data.images.get(fname)
        if im:
            bpy.data.images.remove(im)
        im = bpy.data.images.new(fname, size, size, alpha=False)
        im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        t = nt.nodes["BAKE_TARGET"]; t.image = im; nt.nodes.active = t
        sc.cycles.samples = 8 if ch == "Normal" else samples
        bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
        im.filepath_raw = TEX_OUT + fname + ".png"; im.file_format = 'PNG'; im.save()
        done.append(fname)
    ob.hide_render = True
    return done


def preview_tex(name, path, angle="front", paints=None, samples=24):
    """구운 텍스처를 Body 에 입혀 Cycles 로 렌더 (Rust=paints[0], Crash=paints[1])."""
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    for o in sc.objects:
        o.hide_render = o.name.startswith("WKB_") or (o.name.startswith("Wreck_") and not o.name.startswith("Wreck_%s_" % name))

    def img(fn, col):
        im = bpy.data.images.load(TEX_OUT + fn + ".png", check_existing=True)
        im.colorspace_settings.name = "sRGB" if col else "Non-Color"
        return im

    def pmat(tag, cfile, pre):
        m = bpy.data.materials.get("M_WKP_" + tag) or bpy.data.materials.new("M_WKP_" + tag)
        m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(n)
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(bs.outputs[0], out.inputs[0])
        for fn, sock, col in ((cfile, "Base Color", True), (pre + "_Roughness", "Roughness", False), (pre + "_Metalness", "Metallic", False)):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(fn, col); nt.links.new(t.outputs[0], bs.inputs[sock])
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(pre + "_Normal", False)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
        return m
    paints = paints or tuple(PAINTS[name])
    rp = "Wreck%sRust" % name; bp = "Wreck%sBurnt" % name
    mats = {"Rust": pmat(name + "R", rp + paints[0] + "_Color", rp), "Crash": pmat(name + "C", rp + paints[1] + "_Color", rp),
            "Burnt": pmat(name + "B", bp + "_Color", bp)}
    for st in STATES:
        col = bpy.data.collections.get("Wreck_%s_%s" % (name, st))
        if col:
            b = col.objects.get("Wreck_%s_%s_Body" % (name, st))
            b.data.materials.clear(); b.data.materials.append(mats[st])
    for key, c, rgh, met in (("Glass", (0.02, 0.025, 0.03), 0.05, 0.0), ("GlassCrack", (0.25, 0.27, 0.26), 0.4, 0.0), ("Trim", (0.02, 0.02, 0.021), 0.6, 0.0),
                             ("Tire", (0.018, 0.018, 0.018), 0.9, 0.0), ("Hub", (0.09, 0.055, 0.03), 0.85, 0.3), ("Metal", (0.06, 0.04, 0.03), 0.8, 0.4),
                             ("Interior", (0.03, 0.028, 0.025), 0.9, 0.0), ("Light", (0.5, 0.48, 0.42), 0.2, 0.0), ("TailLight", (0.2, 0.02, 0.015), 0.2, 0.0)):
        m = prev_mat(key); m.use_nodes = True
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1); bs.inputs["Roughness"].default_value = rgh; bs.inputs["Metallic"].default_value = met
    if not any(o.type == "LIGHT" for o in sc.objects):
        sun = bpy.data.objects.new("WK_Sun", bpy.data.lights.new("WK_Sun", "SUN")); sc.collection.objects.link(sun)
        sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.55, 0.6, 0.68, 1); bg.inputs[1].default_value = 0.8
    g = bpy.data.objects.get("WK_Ground")
    if g:
        gm = g.data.materials[0]; gm.use_nodes = True
        next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.16, 0.15, 0.13, 1)
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else sc.view_settings.view_transform
    return preview(name, path, angle, engine=None)


# ---------------- 내보내기 ----------------
def export_state(name, state, out_dir="D:\\god\\exports\\wreck\\"):
    """컬렉션 Wreck_<종>_<상태> → FBX. 이미지 노드 없는 단순 재질로 바꿔 내보냄. 메시 이름 = Studio MeshPart 이름."""
    asset = "Wreck_%s_%s" % (name, state)
    col = bpy.data.collections[asset]
    obs = [o for o in col.objects if o.type == "MESH"]
    keep = {}
    for o in obs:
        keep[o.name] = list(o.data.materials)
        key = o.name.split("_")[-1]
        o.data.materials.clear(); o.data.materials.append(prev_mat(key))
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = out_dir + asset + ".fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    for o in obs:
        o.data.materials.clear()
        for m in keep[o.name]:
            o.data.materials.append(m)
    sz = [max(v.co[i] for o in obs for v in o.data.vertices) - min(v.co[i] for o in obs for v in o.data.vertices) for i in range(3)]
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    return "%s  %.2f x %.2f x %.2f  %d tris  %d parts" % (path, sz[0], sz[2], sz[1], tris, len(obs))
