# 사무실 소품 (2026-12-09) — 블록아웃(scripts/data/office_blockout.txt) 소품 행마다 그 상자 안에 모양을 만듦. 충돌은 블록아웃 상자 그대로(Studio Office.Collision).
# 실행: 백그라운드 Blender, office_build.py 다음에 exec → build_props() → export_props().
# 좌표: office_build 와 같음. 설계 lx/ly/lz, Blender = (−lx, lz, ly). 소품 로컬 프레임 = Blender 축 그대로 + Z 회전(yaw) → 거울 뒤집기 없음.
# 겹침 규칙: 바닥에 닿는 것은 0.03 묻음, 상자 밖으로는 의자·종이처럼 충돌 없는 작은 것만 나옴(다른 블록아웃 상자와 바닥 자리 검사).
import bpy, bmesh, math, random, json, os
from mathutils import Vector, Matrix

PROPS_DATA = os.path.join(r"D:\god", "scripts", "data", "office_blockout.txt")
P_RGB = {"wood": (0.46, 0.36, 0.27), "laminate": (0.72, 0.7, 0.66), "metal": (0.55, 0.56, 0.57), "dark": (0.12, 0.12, 0.13),
         "fabric": (0.36, 0.4, 0.45), "seat": (0.18, 0.2, 0.24), "paper": (0.86, 0.85, 0.8), "screen": (0.05, 0.06, 0.07),
         "leather": (0.32, 0.24, 0.19), "soil": (0.2, 0.15, 0.1), "plant": (0.38, 0.33, 0.2), "box": (0.62, 0.52, 0.38),
         "paint": (0.45, 0.5, 0.52), "frp": (0.62, 0.64, 0.6), "steel": (0.42, 0.43, 0.44)}


def PB(p):
    return Vector((-p[0], p[2], p[1]))


class Acc:
    def __init__(self):
        self.parts = {}
        self.k = 0

    def poly(self, mat, pts, inside=None):
        if inside is not None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            c = sum(pts, Vector()) / len(pts)
            if n.dot(c - inside) < 0:
                pts = pts[::-1]
        vs, fs = self.parts.setdefault((self.k, mat), ([], []))
        b = len(vs); vs.extend(pts); fs.append(list(range(b, b + len(pts))))

    def box(self, mat, M, c, s, bottom=True):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        P = lambda i, j, k: M @ Vector((c[0] + (hx if i else -hx), c[1] + (hy if j else -hy), c[2] + (hz if k else -hz)))
        F = [((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
             ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
             ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
        for n, f in enumerate(F):
            if n == 4 and not bottom:
                continue
            self.poly(mat, [P(*v) for v in f])

    def cyl(self, mat, M, p0, p1, r, seg=8, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        a = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
        u = ax.cross(a).normalized(); v = ax.cross(u)
        ring = lambda p: [M @ (p + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)]
        r0, r1 = ring(p0), ring(p1)
        mid = M @ ((p0 + p1) / 2)
        for i in range(seg):
            j = (i + 1) % seg
            self.poly(mat, [r0[i], r0[j], r1[j], r1[i]], inside=mid)
        if caps:
            self.poly(mat, r0[::-1], inside=mid); self.poly(mat, r1, inside=mid)


def F(lx, lz, y, yaw=0.0, tilt=None):
    """소품 로컬 → Blender. 로컬 x = Blender X(= 설계 −x), 로컬 y = Blender Y(= 설계 +z), z 위. yaw 도."""
    M = Matrix.Translation(PB((lx, y, lz))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    if tilt:
        M = M @ tilt
    return M


# ---------------- 소품 모양 (로컬: x 폭, y 깊이(앞 = −y), z 위, 원점 = 바닥 자리 가운데) ----------------
def desk(A, M, rng, w, d, h, top="laminate", body="metal"):
    """top = 상판·가림판 재질, body = 다리·서랍 받침 재질 (임원 책상은 둘 다 wood)."""
    A.box(top, M, (0, 0, h - 0.1), (w, d, 0.2))
    A.box(body, M, (-w / 2 + 0.15, 0, (h - 0.2) / 2 - 0.015), (0.18, d - 0.3, h - 0.2 + 0.03), bottom=False)
    A.box(body, M, (w / 2 - 0.85, -0.05, (h - 0.2) / 2 - 0.015), (1.5, d - 0.4, h - 0.2 + 0.03), bottom=False)     # 서랍 받침
    for i in range(3):
        A.box("dark", M, (w / 2 - 0.85, -d / 2 + 0.17, 0.45 + i * 0.7), (0.8, 0.06, 0.08))
    A.box(top, M, (-0.6, d / 2 - 0.2, h * 0.55), (w - 1.9, 0.1, h * 0.7))                                            # 앞 가림판
    r = rng.random()
    if r < 0.75:                                                                                                     # 모니터
        Mm = M @ Matrix.Translation((rng.uniform(-1.2, 0.4), d / 2 - 0.9, h)) @ Matrix.Rotation(math.radians(180 + rng.uniform(-15, 15)), 4, 'Z')
        if r < 0.62:
            A.box("dark", Mm, (0, 0, 0.04), (0.9, 0.6, 0.1), bottom=False)
            A.box("dark", Mm, (0, 0.05, 0.4), (0.18, 0.12, 0.7))
            A.box("dark", Mm, (0, 0, 1.15), (2.0, 0.15, 1.2))
            A.poly("screen", [Mm @ Vector(p) for p in ((0.92, -0.08, 0.62), (-0.92, -0.08, 0.62), (-0.92, -0.08, 1.68), (0.92, -0.08, 1.68))])
        else:                                                                                                       # 엎어진 모니터
            Mt = Mm @ Matrix.Rotation(math.radians(88), 4, 'X')
            A.box("dark", Mt, (0, 0.62, 0.1), (2.0, 1.2, 0.15))
        Mk = M @ Matrix.Translation((rng.uniform(-1.4, 0.0), -0.4, h)) @ Matrix.Rotation(math.radians(rng.uniform(-8, 8)), 4, 'Z')
        A.box("dark", Mk, (0, 0, 0.04), (1.5, 0.5, 0.1), bottom=False)
    for _ in range(rng.randint(0, 3)):                                                                               # 서류
        Mp = M @ Matrix.Translation((rng.uniform(-w / 2 + 0.6, w / 2 - 0.6), rng.uniform(-d / 2 + 0.5, d / 2 - 0.6), h + 0.02)) @ Matrix.Rotation(math.radians(rng.uniform(0, 360)), 4, 'Z')
        A.box("paper", Mp, (0, 0, 0.01 + rng.uniform(0, 0.08)), (0.85, 1.1, 0.02 + rng.uniform(0, 0.1)), bottom=False)


def chair(A, M, rng):
    for i in range(5):
        a = 2 * math.pi * i / 5
        A.box("dark", M @ Matrix.Rotation(a, 4, 'Z'), (0.5, 0, 0.06), (1.0, 0.14, 0.12), bottom=False)
    A.cyl("metal", M, (0, 0, 0.1), (0, 0, 1.45), 0.09, 6)
    A.box("seat", M, (0, 0, 1.55), (1.7, 1.7, 0.28))
    A.box("seat", M, (0, 0.88, 2.55), (1.6, 0.2, 1.8))
    A.box("dark", M, (0, 0.8, 1.9), (0.3, 0.15, 0.7))


def panel(A, M, L, H, T, rng, lean=0.0):
    """칸막이 판: 로컬 x 길이, z 높이, y 두께. 천 + 알루미늄 테두리 + 발."""
    A.box("fabric", M, (0, 0, H / 2), (L - 0.24, T - 0.04, H - 0.24))
    A.box("metal", M, (0, 0, H - 0.06), (L, T, 0.12))
    A.box("metal", M, (-L / 2 + 0.06, 0, H / 2), (0.12, T, H))
    A.box("metal", M, (L / 2 - 0.06, 0, H / 2), (0.12, T, H))
    A.box("metal", M, (0, 0, 0.06), (L, T, 0.12))


def table(A, M, rng, w, d, h, n_chairs=True):
    A.box("laminate", M, (0, 0, h - 0.1), (w, d, 0.2))
    A.box("metal", M, (0, 0, h - 0.3), (w - 0.6, d - 0.6, 0.2))
    if w > 9 or d > 9:
        for sx in (-1, 1):                                                                                           # 큰 탁자: 받침 두 개
            A.box("metal", M, (sx * (w / 2 - 2.0), 0, (h - 0.4) / 2 - 0.015), (0.5, d * 0.55, h - 0.4 + 0.03), bottom=False)
            A.box("metal", M, (sx * (w / 2 - 2.0), 0, 0.06), (1.6, d * 0.7, 0.12), bottom=False)
    else:
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box("metal", M, (sx * (w / 2 - 0.4), sy * (d / 2 - 0.4), (h - 0.3) / 2 - 0.015), (0.2, 0.2, h - 0.3 + 0.03), bottom=False)


def stool(A, M):
    A.cyl("metal", M, (0, 0, -0.03), (0, 0, 1.7), 0.08, 6)
    A.cyl("seat", M, (0, 0, 1.7), (0, 0, 1.95), 0.6, 10)
    A.cyl("metal", M, (0, 0, -0.03), (0, 0, 0.06), 0.55, 10)


def sofa(A, M, rng, w, d, h):
    A.box("leather", M, (0, 0, 0.75), (w, d, 1.2))
    A.box("leather", M, (0, d / 2 - 0.5, 1.6), (w, 1.0, h - 0.2 + 1.0))
    for sx in (-1, 1):
        A.box("leather", M, (sx * (w / 2 - 0.4), 0, 1.65), (0.8, d, 0.9))
    n = max(2, int(w // 3.3))
    for i in range(n):
        x = -w / 2 + 0.8 + (w - 1.6) * (i + 0.5) / n
        A.box("leather", M @ Matrix.Translation((x, -0.3, 1.5)) @ Matrix.Rotation(math.radians(rng.uniform(-3, 3)), 4, 'Y'),
              (0, 0, 0), ((w - 1.6) / n - 0.08, d - 1.2, 0.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("dark", M, (sx * (w / 2 - 0.3), sy * (d / 2 - 0.3), 0.07), (0.3, 0.3, 0.2), bottom=False)


def _leaf(A, M, p, dirv, rr, size):
    """마른 잎 하나: 얇은 판(앞뒤 다 보이게 상자), 끝이 아래로 처지고 말림."""
    up = Vector((0, 0, 1))
    side = dirv.cross(up)
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    droop = rr.uniform(20, 70)                                                   # 마른 잎은 처짐
    Mrot = Matrix.Rotation(math.atan2(dirv.y, dirv.x) + rr.uniform(-0.8, 0.8), 4, 'Z') @ Matrix.Rotation(math.radians(droop), 4, 'Y') @ Matrix.Rotation(math.radians(rr.uniform(-40, 40)), 4, 'X')
    Ml = M @ Matrix.Translation(p) @ Mrot
    L = size * rr.uniform(0.8, 1.2)
    A.box("plant", Ml, (L / 2, 0, 0), (L, L * rr.uniform(0.35, 0.5), 0.025))


def planter(A, M, rng, w, d, h):
    A.box("dark", M, (0, 0, h * 0.4), (w * 0.8, d * 0.8, h * 0.8 + 0.03), bottom=False)
    A.box("soil", M, (0, 0, h * 0.8 - 0.1), (w * 0.8 - 0.3, d * 0.8 - 0.3, 0.25))
    for _ in range(72):                                                                                              # 예전 덤불이 쓰던 난수 72개 소비 (뒤 소품 배치가 그대로 이도록)
        rng.random()
    # 말라 죽은 관엽수 (벤자민 같은): 줄기 3 → 가지 → 잔가지 끝에 처진 마른 잎 뭉치. 난수는 따로 (자리로 씨앗).
    t = M.translation
    rr = random.Random(int(abs(t.x) * 7 + abs(t.y) * 13))
    top = h * 0.8 + 0.02
    for k in range(3):
        a0 = 2 * math.pi * k / 3 + rr.uniform(-0.4, 0.4)
        base = Vector((math.cos(a0) * 0.35, math.sin(a0) * 0.35, top - 0.1))
        lean = Vector((math.cos(a0) * rr.uniform(0.15, 0.35), math.sin(a0) * rr.uniform(0.15, 0.35), 1.0)).normalized()
        H = rr.uniform(3.6, 5.0)
        tip = base + lean * H
        A.cyl("plant", M, base, tip, 0.11, 6)
        for b in range(rr.randint(4, 6)):                                                                            # 가지: 줄기 위쪽 절반에서
            f = rr.uniform(0.4, 0.92)
            p0 = base + (tip - base) * f
            ab = rr.uniform(0, 2 * math.pi)
            bd = Vector((math.cos(ab), math.sin(ab), rr.uniform(0.3, 0.9))).normalized()
            bl = rr.uniform(0.9, 1.8) * (1.1 - f * 0.5)
            p1 = p0 + bd * bl
            A.cyl("plant", M, p0, p1, 0.045, 5)
            for tw in range(rr.randint(2, 3)):                                                                       # 잔가지 + 끝 잎 뭉치
                q0 = p0 + (p1 - p0) * rr.uniform(0.5, 1.0)
                td = (bd + Vector((rr.uniform(-0.7, 0.7), rr.uniform(-0.7, 0.7), rr.uniform(-0.2, 0.5)))).normalized()
                q1 = q0 + td * rr.uniform(0.4, 0.8)
                A.cyl("plant", M, q0, q1, 0.022, 4, caps=False)
                for _ in range(rr.randint(5, 8)):                                                                    # 잎은 잔가지 끝 쪽에 몰림 (맨 줄기만 남은 곳 없게)
                    s = rr.uniform(0.45, 1.0)
                    _leaf(A, M, q0 + (q1 - q0) * s, td, rr, 0.42)
        for _ in range(rr.randint(4, 7)):                                                                            # 줄기 꼭대기 잎
            _leaf(A, M, tip - lean * rr.uniform(0.0, 0.4), Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0.3)).normalized(), rr, 0.45)
    for _ in range(rr.randint(14, 20)):                                                                              # 흙 위·화분 둘레 바닥에 떨어진 잎
        if rr.random() < 0.6:
            p = Vector((rr.uniform(-1.8, 1.8), rr.uniform(-1.8, 1.8), top + 0.04))
        else:
            ang = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(w * 0.42, w * 0.42 + 1.2)
            p = Vector((math.cos(ang) * r0, math.sin(ang) * r0, 0.03))
        Ml = M @ Matrix.Translation(p) @ Matrix.Rotation(rr.uniform(0, 2 * math.pi), 4, 'Z') @ Matrix.Rotation(math.radians(rr.uniform(-12, 12)), 4, 'X')
        L = 0.4 * rr.uniform(0.8, 1.2)
        A.box("plant", Ml, (0, 0, 0), (L, L * 0.4, 0.02))


def reception(A, M, rng, w, d, h):
    A.box("wood", M, (0, -d / 2 + 0.25, h / 2 - 0.015), (w, 0.5, h + 0.03), bottom=False)                             # 앞판
    A.box("laminate", M, (0, -d / 2 + 0.55, h + 0.08), (w + 0.2, 1.2, 0.16))                                         # 위 판
    A.box("laminate", M, (0, 0.5, h * 0.72), (w - 0.6, d - 1.3, 0.16))                                               # 안쪽 작업대
    for sx in (-1, 1):
        A.box("wood", M, (sx * (w / 2 - 0.25), 0.2, h * 0.36 - 0.015), (0.5, d - 0.6, h * 0.72 + 0.03), bottom=False)
    for i in range(int(w // 5)):
        A.box("metal", M, (-w / 2 + 2.5 + i * 5, -d / 2 - 0.01, h * 0.5), (0.12, 0.04, h * 0.8))                       # 앞판 금속 줄눈
    Mm = M @ Matrix.Translation((-2.5, 0.8, h * 0.72 + 0.08))
    A.box("dark", Mm, (0, 0, 0.8), (2.0, 0.15, 1.2)); A.box("dark", Mm, (0, 0, 0.1), (0.8, 0.6, 0.2))


def counter(A, M, rng, w, d, h):
    A.box("metal", M, (0, 0, h - 0.08), (w, d, 0.16))
    A.box("paint", M, (0, 0, (h - 0.16) / 2 - 0.015), (w - 0.3, d - 0.4, h - 0.16 + 0.03), bottom=False)
    A.box("dark", M, (0, 0, 0.15), (w - 0.2, d - 0.3, 0.33), bottom=False)
    n = int(w // 6)
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        A.box("metal", M, (x, -d / 2 + 0.18, h * 0.5), (0.1, 0.06, h * 0.7))


def shelf_run(A, M, rng, L, D, H):
    """창고 선반 여러 칸 (로컬 x 길이)."""
    n = max(1, int(round(L / 6.0)))
    seg = L / n
    for i in range(n + 1):
        x = -L / 2 + i * seg
        for sy in (-1, 1):
            A.box("steel", M, (min(max(x, -L / 2 + 0.1), L / 2 - 0.1), sy * (D / 2 - 0.1), H / 2 - 0.015), (0.18, 0.18, H + 0.03), bottom=False)
    levels = [0.4, H * 0.33, H * 0.62, H - 0.2]
    for z in levels:
        A.box("steel", M, (0, 0, z), (L, D, 0.1))
    for i in range(n):
        for z in levels[:-1]:
            x = -L / 2 + i * seg + 0.3
            while x < -L / 2 + (i + 1) * seg - 1.0:
                w = rng.uniform(0.9, 1.8); hh = rng.uniform(0.6, min(1.6, H * 0.28))
                if rng.random() < 0.6 and x + w < -L / 2 + (i + 1) * seg - 0.3:
                    A.box("box" if rng.random() < 0.8 else "paper", M @ Matrix.Translation((x + w / 2, rng.uniform(-0.15, 0.15), z + 0.05 + hh / 2 - 0.02)) @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, 'Z'),
                          (0, 0, 0), (w, min(D - 0.4, rng.uniform(1.0, 1.6)), hh), bottom=False)
                x += w + rng.uniform(0.2, 0.6)


def lockers(A, M, rng, L, D, H):
    n = int(L // 2.0)
    A.box("paint", M, (0, 0.1, H / 2 - 0.015), (L, D - 0.2, H + 0.03), bottom=False)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        if rng.random() < 0.3:
            Md = M @ Matrix.Translation((x - L / n / 2 + 0.05, -D / 2 + 0.1, 0)) @ Matrix.Rotation(math.radians(-rng.uniform(40, 100)), 4, 'Z')
            A.box("paint", Md, (L / n / 2 - 0.05, -0.05, H / 2), (L / n - 0.12, 0.08, H - 0.4))
            A.box("dark", M, (x, -D / 2 + 0.17, H / 2), (L / n - 0.12, 0.05, H - 0.4))
        else:
            A.box("paint", M, (x, -D / 2 + 0.06, H / 2), (L / n - 0.08, 0.1, H - 0.4))
            for j in range(3):
                A.box("dark", M, (x, -D / 2 - 0.0, H - 0.8 - j * 0.25), (L / n * 0.5, 0.03, 0.08))
            A.box("metal", M, (x + L / n * 0.3, -D / 2 - 0.02, H * 0.5), (0.1, 0.06, 0.5))


def pallet(A, M, rng, w, d, h):
    for sy in (-1, 0, 1):
        A.box("wood", M, (0, sy * (d / 2 - 0.4), 0.22), (w, 0.8, 0.47), bottom=False)
    for i in range(7):
        A.box("wood", M, (-w / 2 + (i + 0.5) * w / 7, 0, 0.52), (w / 7 - 0.15, d, 0.12))
    z = 0.58
    while z < h - 0.8:
        hh = rng.uniform(1.0, 1.6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                if rng.random() < 0.85:
                    A.box("box", M @ Matrix.Rotation(math.radians(rng.uniform(-4, 4)), 4, 'Z'), (sx * w / 4, sy * d / 4, z + hh / 2 - 0.02), (w / 2 - 0.15, d / 2 - 0.15, hh), bottom=False)
        z += hh


def rack_row(A, M, rng, L, D, H):
    n = int(L // 2.5)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        u = L / n - 0.06
        A.box("dark", M, (x, 0, H / 2 - 0.015), (u, D, H + 0.03), bottom=False)
        A.box("steel", M, (x, -D / 2 - 0.02, H / 2), (u - 0.2, 0.05, H - 0.4))
        for j in range(int(H // 0.5) - 2):                                                                          # 앞문 통풍 구멍 줄
            A.box("dark", M, (x, -D / 2 - 0.05, 0.6 + j * 0.5), (u - 0.5, 0.03, 0.18))
        if rng.random() < 0.25:                                                                                      # 뜯겨 나간 서버 하나
            A.box("metal", M @ Matrix.Translation((x + rng.uniform(-0.3, 0.3), -D / 2 - 1.2, 0.0)) @ Matrix.Rotation(math.radians(rng.uniform(-30, 30)), 4, 'Z'),
                  (0, 0, 0.2), (u - 0.4, 1.6, 0.43), bottom=False)


def ac_unit(A, M, rng, w, d, h):
    A.box("paint", M, (0, 0, 0.35), (w, d, 0.7), bottom=False)
    A.box("frp", M, (0, 0, (h + 0.7) / 2), (w - 0.2, d - 0.2, h - 0.7))
    for sx in (-1, 1):
        A.cyl("dark", M, (sx * w / 4, 0, h - 0.05), (sx * w / 4, 0, h + 0.12), min(w / 4, d / 2) - 0.4, 14)
        A.cyl("steel", M, (sx * w / 4, 0, h + 0.12), (sx * w / 4, 0, h + 0.18), 0.35, 8)
        for k in range(4):
            Mg = M @ Matrix.Translation((sx * w / 4, 0, h + 0.14)) @ Matrix.Rotation(math.radians(k * 45), 4, 'Z')
            A.box("steel", Mg, (0, 0, 0), (2 * (min(w / 4, d / 2) - 0.4), 0.06, 0.05))
    for j in range(int((h - 1.2) // 0.35)):
        A.box("steel", M, (0, -d / 2 + 0.05, 0.9 + j * 0.35), (w - 0.5, 0.06, 0.06))                               # 앞 그릴
    A.cyl("steel", M, (w / 2 - 0.4, d / 2 - 0.3, 1.0), (w / 2 + 0.6, d / 2 - 0.3, 1.0), 0.15, 6)                  # 냉매관


def tank(A, M, rng, w, d, h):
    """조립식 FRP 물탱크: 판 이음 리브."""
    A.box("frp", M, (0, 0, h / 2), (w, d, h))
    nx, nz = int(w // 3.4), int(h // 3.3)
    for i in range(1, nx):
        x = -w / 2 + i * w / nx
        for sy in (-1, 1):
            A.box("frp", M, (x, sy * (d / 2 + 0.06), h / 2), (0.2, 0.12, h))
        A.box("frp", M, (x, 0, h + 0.06), (0.2, d, 0.12))
    for i in range(1, int(d // 3.4)):
        y = -d / 2 + i * d / int(d // 3.4)
        for sx in (-1, 1):
            A.box("frp", M, (sx * (w / 2 + 0.06), y, h / 2), (0.12, 0.2, h))
    for j in range(1, nz):
        z = j * h / nz
        for sy in (-1, 1):
            A.box("frp", M, (0, sy * (d / 2 + 0.06), z), (w, 0.12, 0.2))
        for sx in (-1, 1):
            A.box("frp", M, (sx * (w / 2 + 0.06), 0, z), (0.12, d, 0.2))
    A.box("steel", M, (w / 4, d / 4, h + 0.25), (2.4, 2.4, 0.3))                                                    # 맨홀
    A.box("steel", M, (0, 0, -0.25), (w + 0.4, d + 0.4, 0.5))                                                       # 받침 틀


# ---------------- 배치 ----------------
def _rows():
    rows = []
    for line in open(PROPS_DATA, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        f = line.split("|")
        r = {"name": f[0]}
        if f[4] == "A":
            r["box"] = tuple(float(v) for v in f[5:11])
        else:
            v = [float(t) for t in f[5:20]]
            r["c"], r["s"], r["rot"] = v[0:3], v[3:6], v[6:15]
        rows.append(r)
    return rows


def _lvl(y):
    return int(min(max((y + 0.5) // 16.0, 0), 5))


def build_props(seed=23):
    rng = random.Random(seed)
    rows = _rows()
    A = Acc()
    solid = {}                      # 층 → 바닥 자리 (x0,x1,z0,z1) 블록아웃 상자 전부 (의자 놓기 검사)
    for r in rows:
        if "box" in r:
            x0, x1, y0, y1, z0, z1 = r["box"]
            if y1 - y0 > 0.9 and r["name"] not in ("Slab", "StairHouseRoof", "MachineRoomRoof", "Canopy"):
                solid.setdefault(_lvl(y0), []).append((x0, x1, z0, z1, y0, y1))
    counts = {}

    def free(k, x0, x1, z0, z1, ylo):
        for (a, b, c, d, y0, y1) in solid.get(k, []):
            if a < x1 and b > x0 and c < z1 and d > z0 and y0 < ylo + 4.0 and y1 > ylo + 0.1:
                return False
        return True

    for r in rows:
        nm = r["name"]
        if "box" in r:
            x0, x1, y0, y1, z0, z1 = r["box"]
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            w, h, d = x1 - x0, y1 - y0, z1 - z0
            A.k = _lvl(y0)
        else:
            cx, cy, cz = r["c"]; w, h, d = r["s"]; y0 = cy - h / 2
            A.k = _lvl(y0)
        long_x = w >= d
        yaw = 0.0 if long_x else 90.0
        L, Dp = (w, d) if long_x else (d, w)
        done = True
        if nm == "Desk":
            # 앞(의자 쪽) = 비어 있는 쪽
            fz = None
            for sgn in (-1, 1):
                if long_x:
                    zz0, zz1 = (z0 - 1.9, z0 - 0.2) if sgn < 0 else (z1 + 0.2, z1 + 1.9)
                    if free(A.k, x0 + 1, x1 - 1, zz0, zz1, y0):
                        fz = sgn; break
                else:
                    xx0, xx1 = (x0 - 1.9, x0 - 0.2) if sgn < 0 else (x1 + 0.2, x1 + 1.9)
                    if free(A.k, xx0, xx1, z0 + 1, z1 - 1, y0):
                        fz = sgn; break
            # 로컬 −y 가 앞. 로컬 y = Blender Y = 설계 +z (yaw 0). 앞이 설계 −z 면 yaw 0, +z 면 180.
            if long_x:
                yw = 0.0 if (fz or -1) < 0 else 180.0
            else:                                                     # 로컬 x 가 설계 z 방향일 때: yaw 90 → 로컬 −y = Blender +X = 설계 −x
                yw = 90.0 if (fz or -1) < 0 else 270.0
            M = F(cx, cz, y0, yw)
            desk(A, M, rng, L, Dp, h)
            if fz is not None and rng.random() < 0.85:
                off = Dp / 2 + rng.uniform(0.85, 1.0)
                ch = M @ Matrix.Translation((rng.uniform(-1.0, 1.0), -off, -0.03)) @ Matrix.Rotation(math.radians(rng.uniform(-50, 50)), 4, 'Z')
                if rng.random() < 0.12:                               # 넘어진 의자
                    ch = ch @ Matrix.Translation((0, 0, 0.9)) @ Matrix.Rotation(math.radians(85), 4, 'X') @ Matrix.Translation((0, 0, -0.9))
                chair(A, ch, rng)
        elif nm == "ExecDesk":
            M = F(cx, cz, y0, 180.0)
            desk(A, M, rng, L, Dp, h, top="wood", body="wood")
            A.box("wood", M, (0, 0, h + 0.02), (L - 0.1, Dp - 0.1, 0.06))
            chair(A, M @ Matrix.Translation((0, Dp / 2 + 1.6, -0.03)) @ Matrix.Rotation(math.radians(180), 4, 'Z'), rng)
        elif nm == "Cube":
            if "box" in r:
                panel(A, F(cx, cz, y0 - 0.03, yaw), L, h + 0.03, Dp, rng)
            else:
                done = False
        elif nm == "CubeFallen":
            if "box" in r and h < 1.0:                                 # 바닥에 누운 판 (상자 높이 0.4)
                ln = max(w, d); wid = min(w, d)
                ya = 0.0 if w >= d else 90.0
                # 판(로컬 z = 높이 방향)을 눕힘: X 축으로 −90° → 높이가 로컬 −y 로
                tilt = Matrix.Translation((0, -wid / 2, 0)) @ Matrix.Rotation(math.radians(-90 + rng.uniform(-2.0, 0.0)), 4, 'X')
                M = F(cx, cz, y0 - 0.03, ya, tilt)
                panel(A, M @ Matrix.Translation((0, -0.2, 0)), ln, wid, 0.4, rng)
            else:
                cx2, cy2, cz2 = r["c"]; sx, sy, sz = r["s"]; m = r["rot"]
                # 회전 행렬 (Roblox) → 설계 yaw: 로컬 x 축 = (r00, r20) 설계 방향
                ang = math.degrees(math.atan2(m[6], m[0]))           # 설계 x→z 각
                ya = -ang                                             # Blender Y = 설계 z, Blender X = −설계 x → 각 반전
                tilt = Matrix.Translation((0, -sz / 2, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
                M = F(cx2, cz2, cy2 - sy / 2 - 0.03, ya, tilt)
                panel(A, M @ Matrix.Translation((0, -0.2, 0)), sx, sz, 0.4, rng)
        elif nm == "Table":
            M = F(cx, cz, y0, yaw)
            table(A, M, rng, L, Dp, h)
            if L <= 8.5:                                              # 식당 탁자 + 의자(스툴)
                for sx in (-2.2, 0.0, 2.2):
                    for sy in (-1, 1):
                        if rng.random() < 0.7:
                            stool(A, M @ Matrix.Translation((sx + rng.uniform(-0.3, 0.3), sy * (Dp / 2 + 1.0), 0)))
            else:                                                     # 회의 탁자 둘레 의자
                n = int(L // 3.2)
                for i in range(n):
                    for sy in (-1, 1):
                        if rng.random() < 0.8:
                            x = -L / 2 + (i + 0.5) * L / n
                            yy = sy * (Dp / 2 + rng.uniform(0.9, 1.5))
                            Mc = M @ Matrix.Translation((x, yy, -0.03)) @ Matrix.Rotation(math.radians((0 if sy > 0 else 180) + rng.uniform(-30, 30)), 4, 'Z')
                            t = Mc.translation
                            if free(A.k, -t.x - 0.85, -t.x + 0.85, t.y - 0.85, t.y + 0.85, y0):
                                chair(A, Mc, rng)
        elif nm == "Sofa":
            sofa(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "Planter":
            planter(A, F(cx, cz, y0, 0.0), rng, w, d, h)
        elif nm == "Reception":
            reception(A, F(cx, cz, y0, 0.0), rng, L, Dp, h)         # 앞(손님 쪽) = 로컬 −y = 설계 −z (정문 쪽)
        elif nm == "Counter":
            counter(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "Shelf":
            shelf_run(A, F(cx, cz, y0 - 0.0, yaw), rng, L, Dp, h)
        elif nm == "Lockers":
            lockers(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "Pallet":
            pallet(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "ServerRack":
            rack_row(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "ACUnit":
            ac_unit(A, F(cx, cz, y0, yaw), rng, L, Dp, h)
        elif nm == "WaterTank":
            tank(A, F(cx, cz, y0 + 0.25, 0.0), rng, w - 0.4, d - 0.4, h - 0.5)
        elif nm == "TankLeg":
            A.box("steel", F(cx, cz, y0 - 0.03, 0.0), (0, 0, h / 2), (w, d, h + 0.03), bottom=False)
        else:
            done = False
        if done:
            counts[nm] = counts.get(nm, 0) + 1
    return A, counts


def _uv(p, n):
    ax = max(range(3), key=lambda i: abs(n[i]))
    if ax == 2:
        return (p.x / 4.0, p.y / 4.0)
    if ax == 0:
        return (p.y / 4.0, p.z / 4.0)
    return (p.x / 4.0, p.z / 4.0)


def make_props(seed=23):
    A, counts = build_props(seed)
    col = bpy.data.collections.get("OfficeProps")
    if col is None:
        col = bpy.data.collections.new("OfficeProps"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    info = []
    for (k, mat), (vs, fs) in sorted(A.parts.items()):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        bv = [bm.verts.new(v) for v in vs]
        for f in fs:
            try:
                face = bm.faces.new([bv[i] for i in f])
            except ValueError:
                continue
            face.normal_update()
            for lp in face.loops:
                lp[uvl].uv = _uv(lp.vert.co, face.normal)
        name = "OfficeProps_%s_%s" % ("R" if k == 5 else "F%d" % (k + 1), mat)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        m = bpy.data.materials.get("OP_" + mat) or bpy.data.materials.new("OP_" + mat)
        c = P_RGB[mat]; m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
        info.append((name, sum(len(p.vertices) - 2 for p in me.polygons)))
    return counts, info


def export_props(path=r"D:\god\exports\OfficeProps.fbx"):
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["OfficeProps"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(centers, open(path.replace(".fbx", "_centers.json"), "w"), indent=1)
    return len(obs)
