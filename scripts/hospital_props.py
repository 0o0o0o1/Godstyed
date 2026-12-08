# 병원 본관 안 소품 (Blender, exec → build_props(seed)) — 컬렉션 "HospitalProps", 층·재질별로 합친 객체 HospitalProps_F{층}_{재질}
# 셸(scripts/hospital_main_build.py)과 같은 설계 좌표: lx 동쪽, ly 위, lz 북쪽. Blender = (130-lx, 65-lz, ly). Roblox 로컬 = (lx-130, ly, 65-lz).
# 겹침 규칙 (사용자 2026-12-08 "메시가 겹치거나 딱 붙어 어색하지 않게"):
#   - 바닥에 놓는 것은 바닥 아래로 0.03 묻음(같은 평면 안 됨), 벽 앞은 0.1 이상 띄움, 소품끼리는 바닥 자리(사각형)가 안 겹치게만 놓음.
#   - 종이·유리 조각·떨어진 천장 타일 같은 납작한 것은 두께를 주고 조금씩 기울여 놓음(서로 같은 높이 평면 금지).
#   - 확인: check_coplanar(["HospitalMain", "HospitalProps"]) (scripts/coplanar_check.py) + 바닥 자리 겹침 검사(build_props 가 셈).
# 재질(Roblox 기본 재질, 이름 끝으로 Studio 에서 지정): metal 회색 강철, paint 칠한 철(옅은 청록), fabric 매트리스, sheet 침대 시트, curtain 커튼(양면),
#   wood 책상 상판, dark 검은 플라스틱(모니터·바퀴), seat 파란 의자, paper 종이(양면), glass 유리 조각, box 골판지, tile 떨어진 천장 타일.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

W, D, T, FH = 260.0, 130.0, 2.0, 16.0
MATS = ["metal", "paint", "fabric", "sheet", "curtain", "wood", "dark", "seat", "paper", "glass", "box", "tile"]
RGB = {"metal": (0.55, 0.56, 0.56), "paint": (0.45, 0.55, 0.53), "fabric": (0.36, 0.45, 0.52), "sheet": (0.8, 0.79, 0.74),
       "curtain": (0.56, 0.68, 0.66), "wood": (0.52, 0.42, 0.32), "dark": (0.15, 0.15, 0.16), "seat": (0.26, 0.36, 0.5),
       "paper": (0.86, 0.85, 0.8), "glass": (0.7, 0.8, 0.8), "box": (0.62, 0.52, 0.38), "tile": (0.83, 0.82, 0.78)}
UVS = 4.0


def ftop(k):
    return k * FH + 1.0


def D2B(lx, ly, lz):
    return Vector((130.0 - lx, 65.0 - lz, ly))


# ---------------- 메시 모음 ----------------
class Acc:
    def __init__(self):
        self.parts = {}          # (층, 재질) → (verts, faces)
        self.k = 0

    def _get(self, mat):
        return self.parts.setdefault((self.k, mat), ([], []))

    def poly(self, mat, pts, inside=None):
        """pts 는 월드(Blender) 점. inside 가 있으면 면이 그 점 반대쪽을 보게 감음."""
        if inside is not None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            c = sum(pts, Vector()) / len(pts)
            if n.dot(c - inside) < 0:
                pts = pts[::-1]
        vs, fs = self._get(mat)
        b = len(vs); vs.extend(pts); fs.append(list(range(b, b + len(pts))))

    def box(self, mat, M, c, s, bottom=True):
        """M = 소품 변환, c = 로컬 중심, s = 크기. bottom=False 면 밑면 없음(바닥에 묻히는 것)."""
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        P = lambda i, j, k: M @ Vector((c[0] + (hx if i else -hx), c[1] + (hy if j else -hy), c[2] + (hz if k else -hz)))
        F = [((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
             ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
             ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
        for n, f in enumerate(F):
            if n == 4 and not bottom:
                continue
            self.poly(mat, [P(*v) for v in f])

    def cyl(self, mat, M, p0, p1, r, seg=6, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        a = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
        u = ax.cross(a).normalized(); v = ax.cross(u)
        r0 = [M @ (p0 + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)]
        r1 = [M @ (p1 + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)]
        mid = M @ ((p0 + p1) / 2)
        for i in range(seg):
            j = (i + 1) % seg
            self.poly(mat, [r0[i], r0[j], r1[j], r1[i]], inside=mid)
        if caps:
            self.poly(mat, r0[::-1], inside=mid); self.poly(mat, r1, inside=mid)

    def grid(self, mat, pts_fn, nu, nv):
        """pts_fn(u,v) → 월드 점. 한 겹 면(양면 재질용)."""
        P = [[pts_fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                self.poly(mat, [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]])


def frame(lx, lz, y, fwd=(1.0, 0.0), yaw_jit=0.0, roll=0.0, pitch=0.0):
    """소품 로컬(x 앞, y 왼쪽, z 위, 원점 = 바닥 자리 가운데) → Blender. fwd = 설계 방향 (dx, dz)."""
    yaw = math.atan2(-fwd[1], -fwd[0]) + math.radians(yaw_jit)
    return Matrix.Translation(D2B(lx, y, lz)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Rotation(math.radians(pitch), 4, 'Y')


# ---------------- 소품 ----------------
def bed(A, M, rng, sheet=True):
    L, Wd = 10.0, 4.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * 4.3, sy * 1.7, 1.2), (0.22, 0.22, 1.3), bottom=False)
            A.box("dark", M, (sx * 4.3, sy * 1.7, 0.29), (0.55, 0.4, 0.6), bottom=False)            # 바퀴 (바닥에 0.03 묻힘, 다리가 박힘)
    A.box("metal", M, (0, 0, 1.95), (9.4, 3.8, 0.4))                                                  # 받침
    A.box("fabric", M, (1.45, 0, 2.48), (6.3, 3.6, 0.7))                                               # 다리 쪽 매트리스
    Mh = M @ Matrix.Translation((-1.7, 0, 2.15)) @ Matrix.Rotation(math.radians(22), 4, 'Y')
    A.box("fabric", Mh, (-1.55, 0, 0.35), (3.1, 3.54, 0.7))                                           # 머리 쪽 (세운 것)
    A.box("paint", M, (-4.9, 0, 3.0), (0.3, 4.2, 2.8))                                              # 머리판
    A.box("paint", M, (4.9, 0, 2.6), (0.3, 4.2, 2.0))                                               # 발판
    for sy in (-1, 1):
        A.box("metal", M, (-1.75, sy * 1.95, 3.25), (6.3, 0.12, 0.12))                                 # 난간 (머리판에 박힘)
    A.box("sheet", Mh, (-2.2, 0, 0.95), (1.2, 2.6, 0.55))                                            # 베개
    if sheet:                                                                                        # 구겨진 시트 (매트리스 위 0.06 이상, 옆으로 늘어짐)
        ph = [rng.uniform(0, 6.28) for _ in range(4)]
        def sp(u, v):
            x = -0.9 + u * 5.4
            y = (v - 0.5) * 4.6
            over = max(0.0, abs(y) - 1.86)
            z = 2.91 + 0.06 + 0.12 * (1 + math.sin(x * 1.7 + ph[0]) * math.sin(y * 2.1 + ph[1])) + 0.08 * (1 + math.sin(x * 3.1 + ph[2]))
            if over > 0:
                y = math.copysign(1.86 + 0.06, y); z = 2.91 - over * 1.6 + 0.05
            return M @ Vector((x, y, z))
        A.grid("sheet", sp, 6, 5)
    return (L, Wd, 4.4)


def cabinet(A, M, rng):
    A.box("paint", M, (0, 0, 1.4), (1.8, 1.7, 2.8), bottom=False)
    A.box("metal", M, (0.94, 0, 2.2), (0.1, 0.9, 0.12))
    A.box("dark", M, (0.93, 0, 1.0), (0.1, 1.4, 0.06))
    return (1.8, 1.7, 2.8)


def iv_stand(A, M, rng):
    for i in range(5):
        a = 2 * math.pi * i / 5
        A.box("metal", M @ Matrix.Rotation(a, 4, 'Z'), (0.6, 0, 0.08), (1.2, 0.15, 0.12))
    A.cyl("metal", M, (0, 0, 0.1), (0, 0, 7.2), 0.08, 5)
    A.box("metal", M, (0, 0, 7.1), (1.6, 0.08, 0.08))
    A.box("glass", M, (0.6, 0, 6.2), (0.35, 0.6, 1.0))
    A.box("metal", M, (0.6, 0, 6.9), (0.05, 0.05, 0.45))
    A.cyl("dark", M, (0.6, 0, 5.7), (0.9, 0.3, 2.5), 0.03, 3, caps=False)
    return (1.4, 1.4, 7.2)


def gurney(A, M, rng):
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * 3.8, sy * 1.0, 1.75), (0.18, 0.18, 2.3), bottom=False)
            A.box("dark", M, (sx * 3.8, sy * 1.0, 0.25), (0.45, 0.38, 0.55), bottom=False)
    A.box("metal", M, (0, 0, 1.0), (7.8, 2.2, 0.12))
    A.box("metal", M, (0, 0, 3.0), (8.6, 2.6, 0.25))
    A.box("fabric", M, (0, 0, 3.3), (8.2, 2.4, 0.4))
    for sy in (-1, 1):
        A.box("metal", M, (0, sy * 1.32, 3.6), (6.0, 0.1, 0.1))
        for x in (-2.5, 2.5):
            A.box("metal", M, (x, sy * 1.32, 3.3), (0.1, 0.1, 0.62))
    return (8.8, 2.9, 3.6)


def wheelchair(A, M, rng):
    A.box("fabric", M, (0, 0, 1.75), (1.8, 1.8, 0.2))
    A.box("fabric", M, (-0.95, 0, 2.8), (0.15, 1.8, 2.0))
    for sy in (-1, 1):
        A.cyl("dark", M, (-0.2, sy * 1.15, 1.22), (-0.2, sy * 1.35, 1.22), 1.2, 10, caps=False)
        A.cyl("metal", M, (-0.2, sy * 1.1, 1.22), (-0.2, sy * 1.42, 1.22), 0.15, 5)
        A.box("metal", M, (-0.05, sy * 0.97, 2.5), (2.1, 0.1, 0.1))
        A.box("metal", M, (0.97, sy * 0.97, 1.5), (0.1, 0.1, 2.0))
        A.cyl("dark", M, (0.97, sy * 1.06, 0.25), (0.97, sy * 0.88, 0.25), 0.28, 6)
        A.box("metal", M, (-1.1, sy * 0.95, 2.4), (0.1, 0.1, 2.4))
    A.box("metal", M, (1.2, 0, 0.55), (0.5, 1.96, 0.06))
    return (2.8, 2.9, 3.9)


def seat_row(A, M, rng, n=4):
    L = n * 2.1
    A.box("metal", M, (0, 0, 1.6), (L, 0.4, 0.15))
    for sx in (-1, 1):
        A.box("metal", M, (sx * (L / 2 - 0.4), 0, 0.8), (0.15, 0.4, 1.6), bottom=False)
        A.box("metal", M, (sx * (L / 2 - 0.4), 0, 0.04), (0.2, 1.8, 0.14), bottom=False)
    for i in range(n):
        x = -L / 2 + 1.05 + i * 2.1
        A.box("seat", M, (x, -0.1, 1.75), (1.8, 1.8, 0.2))
        Mb = M @ Matrix.Translation((x, -1.0, 1.78)) @ Matrix.Rotation(math.radians(-12), 4, 'X')
        A.box("seat", Mb, (0, -0.05, 1.0), (1.8, 0.18, 2.0))
    return (L, 2.4, 3.9)


def desk(A, M, rng):
    A.box("wood", M, (0, 0, 3.2), (7.0, 3.4, 0.2))
    A.box("metal", M, (-3.3, 0, 1.575), (0.2, 3.2, 3.15), bottom=False)
    A.box("metal", M, (2.2, 0, 1.575), (2.4, 3.2, 3.15), bottom=False)
    for i in range(3):
        A.box("dark", M, (2.2, -1.64, 0.6 + i * 1.0), (1.2, 0.1, 0.1))
    A.box("metal", M, (-0.6, 1.5, 2.05), (5.3, 0.12, 2.15))
    return (7.0, 3.4, 3.3)


def chair(A, M, rng, tipped=False):
    for i in range(5):
        a = 2 * math.pi * i / 5
        A.box("dark", M @ Matrix.Rotation(a, 4, 'Z'), (0.55, 0, 0.06), (1.1, 0.14, 0.12))
    A.cyl("metal", M, (0, 0, 0.1), (0, 0, 1.7), 0.1, 5)
    A.box("seat", M, (0, 0, 1.75), (1.8, 1.8, 0.3))
    A.box("seat", M, (-0.95, 0, 2.83), (0.2, 1.7, 1.9))
    return (2.0, 2.0, 3.9)


def monitor(A, M, rng):
    A.box("dark", M, (0, 0, 0.05), (0.8, 1.0, 0.1), bottom=False)
    A.box("dark", M, (0, 0, 0.4), (0.15, 0.2, 0.7))
    A.box("dark", M, (0.1, 0, 1.25), (0.25, 1.8, 1.2))
    A.box("dark", M, (1.2, 0, 0.07), (0.6, 1.6, 0.14), bottom=False)
    return (1.6, 1.8, 1.9)


def lockers(A, M, rng, n=3):
    L = n * 3.0
    A.box("paint", M, (0, 0, 4.75), (2.5, L, 9.5), bottom=False)
    for i in range(n):
        y = -L / 2 + 1.5 + i * 3.0
        open_ = rng.random() < 0.25
        if open_:
            Md = M @ Matrix.Translation((1.27, y - 1.42, 0)) @ Matrix.Rotation(math.radians(70), 4, 'Z')
            A.box("paint", Md, (0, 1.4, 5.0), (0.08, 2.8, 8.6))
            A.box("dark", M, (1.26, y, 5.0), (0.1, 2.6, 8.4))
        else:
            A.box("paint", M, (1.275, y, 5.0), (0.11, 2.8, 8.6))
            A.box("metal", M, (1.36, y + 1.0, 5.0), (0.1, 0.12, 0.6))
            A.box("dark", M, (1.35, y, 8.5), (0.08, 1.4, 0.5))
    return (2.6, L, 9.5)


def shelf(A, M, rng, L=5.0, boxes=True):
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * (L / 2 - 0.1), sy * 0.9, 4.5), (0.15, 0.15, 9.0), bottom=False)
    for i in range(5):
        A.box("metal", M, (0, 0, 0.4 + i * 2.1), (L, 2.0, 0.1))
        if boxes and i < 4:
            x = -L / 2 + 0.3
            while x < L / 2 - 1.0:
                w = rng.uniform(0.8, 1.6); h = rng.uniform(0.6, 1.5)
                if rng.random() < 0.75 and x + w < L / 2 - 0.35:
                    A.box("box" if rng.random() < 0.7 else "paper", M @ Matrix.Translation((x + w / 2, rng.uniform(-0.2, 0.2), 0.45 + i * 2.1 + h / 2 - rng.uniform(0.02, 0.06))) @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, 'Z'),
                          (0, 0, 0), (w, rng.uniform(1.0, 1.6), h), bottom=False)
                x += w + rng.uniform(0.15, 0.5)
    return (L, 2.0, 9.0)


def or_table(A, M, rng, ceil_h):
    A.box("metal", M, (0, 0, 0.1), (3.6, 2.4, 0.2), bottom=False)
    A.cyl("metal", M, (0, 0, 0.15), (0, 0, 3.1), 0.5, 8)
    A.box("metal", M, (0, 0, 3.15), (9.0, 2.6, 0.3))
    A.box("fabric", M, (0, 0, 3.48), (8.8, 2.4, 0.4))
    A.cyl("metal", M, (0, 0, ceil_h + 0.2), (0, 0, ceil_h - 2.5), 0.15, 6)                         # 천장에서 내려온 무영등 (천장에 묻힘)
    A.box("metal", M, (0.9, 0, ceil_h - 2.5), (1.8, 0.2, 0.2))
    A.cyl("metal", M, (1.8, 0, ceil_h - 2.3), (1.8, 0, ceil_h - 3.2), 1.3, 10)
    A.cyl("glass", M, (1.8, 0, ceil_h - 3.15), (1.8, 0, ceil_h - 3.3), 1.05, 10)
    return (9.0, 2.6, 4.0)


def cart(A, M, rng):
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * 1.4, sy * 0.9, 1.8), (0.12, 0.12, 3.0), bottom=False)
            A.box("dark", M, (sx * 1.4, sy * 0.9, 0.15), (0.32, 0.3, 0.33), bottom=False)
    for z in (1.0, 2.2, 3.3):
        A.box("metal", M, (0, 0, z), (3.0, 2.0, 0.1))
    for i in range(rng.randint(2, 5)):
        A.box(rng.choice(["glass", "paper", "dark", "box"]), M @ Matrix.Rotation(math.radians(rng.uniform(0, 90)), 4, 'Z'),
              (rng.uniform(-1.0, 1.0), rng.uniform(-0.5, 0.5), 3.35 + 0.18 - rng.uniform(0.02, 0.07)), (rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.5), rng.uniform(0.25, 0.5)), bottom=False)
    return (3.1, 2.1, 3.6)


def boxes(A, M, rng):
    for i in range(rng.randint(2, 4)):
        w = rng.uniform(1.4, 2.2); d = rng.uniform(1.2, 1.9); h = rng.uniform(1.0, 1.9)
        Mi = M @ Matrix.Translation((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 0)) @ Matrix.Rotation(math.radians(rng.uniform(0, 90)), 4, 'Z')
        A.box("box", Mi, (0, 0, h / 2 - 0.03), (w, d, h), bottom=False)
        if rng.random() < 0.4:
            h2 = rng.uniform(0.8, 1.3)
            A.box("box", Mi @ Matrix.Rotation(math.radians(rng.uniform(-20, 20)), 4, 'Z'), (0, 0, h + h2 / 2 - 0.08), (w * 0.8, d * 0.8, h2), bottom=False)
    return (3.6, 3.6, 3.3)


def flat_litter(A, M, rng, mat, size, lift):
    """종이(한 장 면, 양면 재질)·타일(두께 있는 판): 조금 기울여 한쪽은 바닥에 묻힘 (바닥과 같은 평면 안 됨)."""
    Mt = M @ Matrix.Rotation(math.radians(rng.uniform(0, 360)), 4, 'Z') @ Matrix.Rotation(math.radians(rng.uniform(1.5, 5.0)), 4, 'X')
    if mat == "paper":
        hx, hy = size[0] / 2, size[1] / 2
        A.poly(mat, [Mt @ Vector((x, y, lift)) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])
        return
    A.box(mat, Mt, (0, 0, lift), size)


def shards(A, M, rng, n):
    for _ in range(n):
        c = Vector((rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2), 0))
        r = rng.uniform(0.15, 0.6)
        a0 = rng.uniform(0, 6.28)
        tri = [c + Vector((math.cos(a0 + a) * r * rng.uniform(0.6, 1.3), math.sin(a0 + a) * r * rng.uniform(0.6, 1.3), 0)) for a in (0, 2.2, 4.1)]
        tilt = Matrix.Rotation(math.radians(rng.uniform(2, 8)), 4, Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized())
        lo = [M @ (tilt @ (p - c) + c + Vector((0, 0, 0.0))) for p in tri]
        hi = [M @ (tilt @ (p - c) + c + Vector((0, 0, 0.05))) for p in tri]
        mid = sum(lo + hi, Vector()) / 6
        A.poly("glass", hi, inside=mid); A.poly("glass", lo, inside=mid)
        for i in range(3):
            j = (i + 1) % 3
            A.poly("glass", [lo[i], lo[j], hi[j], hi[i]], inside=mid)


def curtain(A, M, rng, length, top, bottom, rail_len):
    """천장 레일(천장에 0.2 묻힘) + 주름 커튼 (양면 재질). 로컬 x 방향으로 걸림, 원점 = 레일 시작."""
    A.box("metal", M, (rail_len / 2, 0, top - 0.3), (rail_len, 0.15, 0.12))
    for x in (0.3, rail_len - 0.3):
        A.box("metal", M, (x, 0, top - 0.05), (0.08, 0.08, 0.6))
    per = 0.7; amp = 0.22
    def cp(u, v):
        x = 0.2 + u * length
        y = amp * math.sin(x / per * 2 * math.pi) * (0.6 + 0.4 * v)
        z = top - 0.33 - v * (top - 0.33 - bottom)
        return M @ Vector((x, y + 0.05 * math.sin(v * 7 + x), z))
    A.grid("curtain", cp, max(4, int(length / per * 2)), 3)


# ---------------- 배치 ----------------
class Placer:
    def __init__(self, A, rng):
        self.A, self.rng = A, rng
        self.rects = {}          # 층 → [(x0,x1,z0,z1)]
        self.cols = []           # Roblox 로컬 상자
        self.n = 0
        self.fails = []          # 자리가 없어 못 놓은 것 (층, 이름, x, z)
        self.solid = {}          # 층 → 충돌 있는 소품 바닥 자리 (전투 공간 계산용)
        self.clears = {}         # 층 → 방 가운데 비울 자리 (충돌 있는 소품만 막음)

    def block(self, k, r, soft_ok=False):
        """벽·문 앞(soft_ok False) / 방 가운데 비울 자리(soft_ok True = 충돌 없는 소품은 들어와도 됨)."""
        (self.clears if soft_ok else self.rects).setdefault(k, []).append(r)

    def size(self, fn, **kw):
        return fn(Acc(), Matrix.Identity(4), random.Random(0), **kw)

    def free(self, k, r):
        for q in self.rects.get(k, []):
            if r[0] < q[1] and q[0] < r[1] and r[2] < q[3] and q[2] < r[3]:
                return False
        return True

    def put(self, k, fn, lx, lz, fwd=(1, 0), yaw_jit=0.0, roll=0.0, pitch=0.0, y=None, collide=True, sink=0.03, check=True, **kw):
        y = (ftop(k) - sink) if y is None else y
        M = frame(lx, lz, y, fwd, yaw_jit, roll, pitch)
        # 바닥 자리 (설계 좌표 사각형) — 먼저 크기만 알아내려고 가짜로 한 번 부름
        tmp = Acc(); size = fn(tmp, M, random.Random(0), **kw)
        if size is None:
            fn(self.A, M, self.rng, **kw); return True
        L, Wd, H = size
        pts = [M @ Vector((sx * L / 2, sy * Wd / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]
        xs = [130.0 - p.x for p in pts]; zs = [65.0 - p.y for p in pts]
        r = (min(xs), max(xs), min(zs), max(zs))
        if check and (not self.free(k, r) or (collide and any(r[0] < q[1] and q[0] < r[1] and r[2] < q[3] and q[2] < r[3] for q in self.clears.get(k, [])))):
            self.fails.append((k, fn.__name__, round(lx, 1), round(lz, 1)))
            return False
        self.A.k = k
        fn(self.A, M, self.rng, **kw)
        self.rects.setdefault(k, []).append(r)
        self.n += 1
        if collide:
            self.solid.setdefault(k, []).append(r)
            rx0, rx1 = r[0] - 130.0, r[1] - 130.0; rz0, rz1 = 65.0 - r[3], 65.0 - r[2]
            yb = ftop(k); h = H * 0.92
            self.cols.append(((rx0 + rx1) / 2, yb + h / 2, (rz0 + rz1) / 2, rx1 - rx0, h, rz1 - rz0))
        return True

    def litter(self, k, x0, x1, z0, z1, n, kinds=("paper",)):
        for _ in range(n):
            kind = self.rng.choice(kinds)
            lx, lz = self.rng.uniform(x0, x1), self.rng.uniform(z0, z1)
            M = frame(lx, lz, ftop(k), (1, 0))
            self.A.k = k
            if kind == "paper":
                flat_litter(self.A, M, self.rng, "paper", (self.rng.uniform(0.7, 1.1), self.rng.uniform(0.9, 1.4), 0.03), 0.01)
            elif kind == "tile":
                if self.free(k, (lx - 2.3, lx + 2.3, lz - 2.3, lz + 2.3)):
                    flat_litter(self.A, M, self.rng, "tile", (2.0, 4.0, 0.12), 0.03)
            elif kind == "glass":
                shards(self.A, M, self.rng, self.rng.randint(3, 7))


def _ward(P, k, x0, x1, rng):
    """앞 방 병실 (z 2..40, 문 x0+5.5..x0+13.5 북쪽). 서쪽 벽에 침대 2, 동쪽 벽에 1."""
    for zc in (7.2, 19.4):
        P.put(k, bed, x0 + 0.25 + 5.0, zc, fwd=(1, 0), yaw_jit=rng.uniform(-3, 3))
        P.put(k, cabinet, x0 + 0.25 + 0.95, zc + 3.4, fwd=(1, 0), yaw_jit=rng.uniform(-4, 4))
        if rng.random() < 0.7:
            P.put(k, iv_stand, x0 + 2.6, zc - 3.25, collide=False, yaw_jit=rng.uniform(0, 70))
    if rng.random() < 0.85:
        P.put(k, bed, x1 - 0.25 - 5.0, 13.3, fwd=(-1, 0), yaw_jit=rng.uniform(-4, 4), sheet=rng.random() < 0.6)
    P.A.k = k
    if rng.random() < 0.8:
        curtain(P.A, frame(x0 + 0.6, 13.3, 0, (1, 0)), rng, rng.uniform(2.5, 4.5), FH * (k + 1), ftop(k) + 1.3, 8.0)
    if rng.random() < 0.6:
        P.put(k, wheelchair, x1 - 2.5, 32.0, fwd=(rng.choice([1, -1]), 0), yaw_jit=rng.uniform(-30, 30))
    P.litter(k, x0 + 1, x1 - 1, 24, 38, rng.randint(2, 6), ("paper", "paper", "tile"))
    P.litter(k, x0 + 11, x1 - 3, 4.2, 4.6, 1, ("glass",))


def _office(P, k, x0, x1, rng):
    P.put(k, desk, x0 + 9.0, 2.0 + 0.2 + 1.7, fwd=(-1, 0), yaw_jit=rng.uniform(-2, 2))
    P.put(k, monitor, x0 + 9.5, 3.6, fwd=(0, 1), y=ftop(k) + 3.24, collide=False, check=False)
    P.put(k, chair, x0 + 9.0, 7.6, fwd=(0, -1), yaw_jit=rng.uniform(-40, 40))
    P.put(k, lockers, x0 + 0.15 + 1.3, 30.0, fwd=(1, 0))
    P.put(k, gurney, x1 - 0.2 - 1.45, 16.0, fwd=(0, 1), yaw_jit=rng.uniform(-3, 3))
    P.put(k, cabinet, x0 + 1.1, 16.0, fwd=(1, 0))
    P.litter(k, x0 + 1, x1 - 1, 9, 38, rng.randint(3, 7), ("paper",))


def _back(P, k, x0, x1, rng, kind):
    m = (x0 + x1) / 2
    if kind == "or":
        P.put(k, or_table, m, 118.5, fwd=(1, 0), ceil_h=FH * (k + 1) - ftop(k) + 0.03, collide=True)
        P.put(k, cart, m - 9.0, 119.0, fwd=(0, 1), yaw_jit=rng.uniform(-20, 20))
        P.put(k, cart, m + 9.5, 113.0, fwd=(1, 0), yaw_jit=rng.uniform(-20, 20))
        for xx in (x0 + 4.0, x1 - 4.0):
            P.put(k, shelf, xx, 126.85, fwd=(1, 0), boxes=True)
        P.put(k, iv_stand, m + 6.5, 122.0, collide=False)
        P.litter(k, x0 + 2, x1 - 2, 108, 126, rng.randint(3, 6), ("paper", "glass"))
        return
    if kind == "store":
        for xx in (x0 + 3.0, x1 - 3.0):
            P.put(k, shelf, xx, 126.85, fwd=(1, 0), boxes=True)
        P.put(k, boxes, x0 + 2.6, 112.0)
    elif kind == "office":
        P.put(k, desk, m, 126.0, fwd=(1, 0), yaw_jit=rng.uniform(-2, 2))
        P.put(k, chair, m + rng.uniform(-1, 1), 122.0, fwd=(0, 1), yaw_jit=rng.uniform(-60, 60))
        P.put(k, lockers, x0 + 1.45, 117.0, fwd=(1, 0), n=2)
    else:
        P.put(k, cart, x0 + 3.0, 124.0, fwd=(1, 0))
        P.put(k, gurney, x1 - 1.7, 118.0, fwd=(0, 1), yaw_jit=rng.uniform(-4, 4))
        P.put(k, cabinet, m, 127.0, fwd=(0, -1))
    P.litter(k, x0 + 1, x1 - 1, 108, 126, rng.randint(2, 5), ("paper", "paper", "tile"))


def _middle(P, k, rng):
    for z in (64.0, 70.0, 76.0, 82.0):                          # 서쪽 창고 lx 40..56
        P.put(k, shelf, 41.25, z, fwd=(0, 1), boxes=True)
    P.put(k, boxes, 49.0, 80.0)
    for z in (64.0, 70.0, 76.0, 82.0):                          # 기록실 lx 72..116
        P.put(k, shelf, 73.35, z, fwd=(0, 1)); P.put(k, shelf, 114.75, z, fwd=(0, 1))
    for x in (82.0, 104.0):
        P.put(k, shelf, x, 80.0, fwd=(1, 0)); P.put(k, shelf, x + 5.6, 80.0, fwd=(1, 0))
    P.litter(k, 74, 114, 60, 86, rng.randint(4, 9), ("paper", "paper", "tile"))
    # 간호사실 lx 117..139 (카운터 z 57..59, 위 y+4)
    P.put(k, desk, 122.0, 86.0, fwd=(1, 0)); P.put(k, desk, 134.0, 86.0, fwd=(1, 0))
    P.put(k, chair, 123.0, 81.5, fwd=(0, 1), yaw_jit=rng.uniform(-60, 60)); P.put(k, chair, 133.5, 80.0, fwd=(0, -1), yaw_jit=rng.uniform(-60, 60))
    P.put(k, lockers, 118.45, 70.0, fwd=(1, 0)); P.put(k, cabinet, 138.0, 66.0, fwd=(-1, 0))
    P.put(k, monitor, 124.0, 58.0, fwd=(0, -1), y=ftop(k) + 4.0 - 0.02, collide=False, check=False)
    P.put(k, monitor, 132.0, 58.2, fwd=(0, -1), yaw_jit=25, y=ftop(k) + 4.0 - 0.02, collide=False, check=False)
    for i in range(rng.randint(3, 6)):
        P.A.k = k
        flat_litter(P.A, frame(rng.uniform(118, 138), rng.uniform(57.3, 58.7), ftop(k) + 4.0), rng, "paper", (0.8, 1.1, 0.03), 0.03 + 0.04 * i)
    P.litter(k, 118, 138, 60, 84, rng.randint(3, 7), ("paper",))
    # 린넨·장비실 lx 152..188
    P.put(k, gurney, 158.0, 60.6, fwd=(1, 0), yaw_jit=rng.uniform(-3, 3)); P.put(k, gurney, 181.0, 60.6, fwd=(1, 0), yaw_jit=rng.uniform(-3, 3))
    for x in (157.0, 163.0, 175.0, 181.0):
        P.put(k, shelf, x, 86.85, fwd=(1, 0), boxes=True)
    P.put(k, wheelchair, 160.0, 72.0, fwd=(0, 1), yaw_jit=rng.uniform(-20, 20)); P.put(k, wheelchair, 165.0, 72.5, fwd=(0, 1), yaw_jit=rng.uniform(-20, 20))
    # 동쪽 작은 창고 lx 204..220
    for z in (64.0, 72.0, 80.0):
        P.put(k, shelf, 218.75, z, fwd=(0, 1), boxes=True)
    P.put(k, boxes, 207.0, 80.0)


def _corridors(P, k, rng):
    """복도 A (lz 41..57) / B (lz 89..105) 벽 쪽에 몇 개, 가운데는 비움."""
    gone_x = 180.0 if k == 1 else (186.0 if k >= 2 else 999.0)
    xmaxA = 78.0 if k == 0 else gone_x
    def okA(x):                                                # 앞방 문(x 20j+6..14)·가로 통로·간호사실 피함
        return all(not (20 * j + 4 < x < 20 * j + 16) for j in range(13)) and not (54 < x < 74) and not (115 < x < 141) and 4 < x < xmaxA - 5
    for _ in range(4):
        x = rng.uniform(6, xmaxA - 6)
        if okA(x):
            fn = rng.choice([gurney, wheelchair, boxes, iv_stand])
            if fn is gurney:
                P.put(k, gurney, x, 42.75, fwd=(1, 0), yaw_jit=rng.uniform(-6, 6))
            elif fn is wheelchair:
                P.put(k, wheelchair, x, 43.0, fwd=(rng.choice([1, -1]), 0), yaw_jit=rng.uniform(-40, 40))
            elif fn is iv_stand:
                P.put(k, iv_stand, x, 43.0, collide=False)
            else:
                P.put(k, boxes, x, 43.5)
    for _ in range(4):
        x = rng.uniform(6, 254)
        if all(not (20 * j + 5 < x < 20 * j + 15) for j in range(13)) and not (54 < x < 74) and not (186 < x < 206) and not (10 < x < 44) and not (216 < x < 250) and not (k == 2 and any(abs(x - (40 * j + 20)) < 9 for j in range(7))):
            if rng.random() < 0.5:
                P.put(k, gurney, x, 103.4, fwd=(1, 0), yaw_jit=rng.uniform(-4, 4))
            else:
                P.put(k, seat_row, x, 103.6, fwd=(-1, 0), n=3)
    P.litter(k, 4, xmaxA - 2, 42, 56, rng.randint(4, 9), ("paper", "paper", "tile"))
    P.litter(k, 4, 256, 90, 104, rng.randint(4, 9), ("paper", "paper", "tile"))


def _lobby(P, rng):
    k = 0
    for (xa, za, f) in ((84.5, 9.0, (0, 1)), (84.5, 15.0, (0, -1)), (103.0, 9.0, (0, 1)), (103.0, 15.0, (0, -1)),
                        (148.0, 9.0, (0, 1)), (148.0, 15.0, (0, -1)), (161.0, 9.0, (0, 1)), (161.0, 15.0, (0, -1))):
        P.put(k, seat_row, xa + 4.2, za, fwd=(1, 0), yaw_jit=rng.uniform(-3, 3) + (180 if f[1] < 0 else 0))
    P.put(k, wheelchair, 108.0, 28.0, fwd=(0, 1), yaw_jit=35)
    P.put(k, wheelchair, 152.0, 31.0, fwd=(1, 0), yaw_jit=-20, roll=0)
    for x in (122.0, 130.0, 138.0):
        P.put(k, monitor, x, 30.0, fwd=(0, -1), yaw_jit=rng.uniform(-15, 15), y=ftop(0) + 4.0 - 0.02, collide=False, check=False)
    P.put(k, chair, 125.0, 34.0, fwd=(0, -1), yaw_jit=50); P.put(k, chair, 135.0, 34.5, fwd=(0, -1), yaw_jit=-70)
    P.litter(k, 82, 196, 3, 38, 18, ("paper", "paper", "tile", "glass"))
    # 응급실 lx 196..258: 동쪽 벽 침상 칸 4 + 커튼
    for z in (6.0, 14.0, 22.0, 30.0):
        P.put(k, gurney, 252.5, z, fwd=(1, 0), yaw_jit=rng.uniform(-4, 4))
        P.put(k, iv_stand, 246.0, z + 2.6, collide=False, yaw_jit=rng.uniform(0, 70))
    P.A.k = k
    for z in (10.0, 18.0, 26.0):
        curtain(P.A, frame(240.5, z, 0, (1, 0)), rng, rng.uniform(4.0, 9.0), FH, ftop(0) + 1.3, 17.0)
    P.put(k, cart, 230.0, 36.0, fwd=(1, 0), yaw_jit=15)
    P.put(k, gurney, 228.0, 12.0, fwd=(0, 1), yaw_jit=28)
    P.put(k, cabinet, 256.5, 38.0, fwd=(-1, 0))
    P.litter(k, 198, 256, 3, 38, 12, ("paper", "glass", "tile"))


# ================= 2026-12-08 합친 큰 방 (사용자 "작은 방 2~3개를 합쳐 크게, 방마다 다른 느낌, 전투에 방해 안 되게") =================
# 규칙: 단단한(충돌 있는) 소품은 벽에 붙임 → 방 가운데(CLEAR)와 문 앞(문 폭+2 × 양쪽 6)은 비움.
#       키 큰 선반·사물함은 벽에만. 링거대·커튼·칸막이 병풍·바닥 매트·종이는 충돌 없음.
#       방마다 빈 바닥 비율(목표 60% 이상)과 가장 큰 빈 사각형(목표 12×12 이상)을 계산해 출력.

def table(A, M, rng, L=8.0, Wd=3.6):
    A.box("wood", M, (0, 0, 3.1), (L, Wd, 0.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * (L / 2 - 0.4), sy * (Wd / 2 - 0.4), 1.52), (0.22, 0.22, 3.1), bottom=False)
    return (L, Wd, 3.2)


def vending(A, M, rng):
    A.box("paint", M, (0, 0, 3.6), (2.6, 3.2, 7.2), bottom=False)
    A.box("dark", M, (1.335, 0.3, 4.4), (0.09, 2.3, 4.7))                           # 진열 칸 (검은 판, 몸통 앞면을 가로지름)
    A.box("glass", M, (1.47, 0.3, 4.4), (0.06, 2.2, 4.6))                            # 유리 (검은 판에서 0.06 띄움)
    A.box("dark", M, (1.33, -1.15, 1.1), (0.16, 0.7, 0.5))
    A.box("dark", M, (1.33, 0.3, 1.0), (0.16, 2.0, 0.8))
    return (2.7, 3.2, 7.2)


def scanner(A, M, rng):
    """CT 촬영기: 몸통(구멍은 검은 원판) + 환자 침대."""
    A.box("paint", M, (-3.0, 0, 3.7), (1.8, 7.0, 7.4), bottom=False)
    A.box("metal", M, (-3.0, 0, 0.12), (2.6, 6.2, 0.3), bottom=False)
    for x0, x1 in ((-4.0, -3.8), (-2.2, -2.0)):
        A.cyl("dark", M, (x0, 0, 3.9), (x1, 0, 3.9), 2.0, 16)
    A.box("paint", M, (1.5, 0, 1.45), (4.5, 1.6, 2.9), bottom=False)
    A.box("paint", M, (0.5, 0, 3.0), (8.0, 1.9, 0.3))
    A.box("fabric", M, (1.3, 0, 3.25), (5.6, 1.6, 0.25))
    return (9.4, 7.2, 7.4)


def morgue_wall(A, M, rng, n=4):
    L = n * 2.6
    A.box("metal", M, (0, 0, 3.9), (2.6, L, 7.8), bottom=False)
    for i in range(n):
        y = -L / 2 + 1.3 + i * 2.6
        for z in (1.4, 3.9, 6.4):
            if rng.random() < 0.18:
                A.box("dark", M, (1.3, y, z), (0.16, 2.0, 1.9))
                Md = M @ Matrix.Translation((1.32, y - 1.1, z)) @ Matrix.Rotation(math.radians(rng.uniform(60, 100)), 4, 'Z')
                A.box("metal", Md, (0, 1.05, 0), (0.1, 2.1, 2.0))
            else:
                A.box("metal", M, (1.35, y, z), (0.12, 2.2, 2.1))
                A.box("dark", M, (1.45, y + 0.7, z), (0.1, 0.15, 0.5))
    return (2.7, L, 7.8)


def mattress(A, M, rng):
    A.box("fabric", M, (0, 0, 0.3), (7.0, 3.4, 0.6), bottom=False)
    ph = rng.uniform(0, 6.28)
    def bl(u, v):
        x = -1.6 + u * 5.0; y = (v - 0.5) * 3.9
        over = max(0.0, abs(y) - 1.7)
        z = 0.63 + 0.05 + 0.1 * (1 + math.sin(x * 1.9 + ph) * math.cos(y * 2.3))
        if over > 0:
            y = math.copysign(1.72, y); z = 0.63 - over * 1.4
        return M @ Vector((x, y, z))
    A.grid("sheet", bl, 6, 5)
    A.box("sheet", M, (-2.8, 0, 0.75), (1.0, 2.4, 0.45))
    return (7.2, 3.6, 1.0)


def bars(A, M, rng, L=10.0):
    A.box("wood", M, (0, 0, 0.12), (L, 3.4, 0.3), bottom=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * (L / 2 - 0.4), sy * 1.3, 1.7), (0.2, 0.2, 3.4), bottom=False)
    for sy in (-1, 1):
        A.cyl("metal", M, (-L / 2 + 0.4, sy * 1.3, 3.3), (L / 2 - 0.4, sy * 1.3, 3.3), 0.1, 6)
    return (L, 3.4, 3.4)


def screen(A, M, rng):
    """접이식 칸막이 병풍 3폭 (충돌 없음)."""
    for i in range(3):
        ang = math.radians(22 if i % 2 == 0 else -22)
        Mi = M @ Matrix.Translation((0, (i - 1) * 2.15, 0)) @ Matrix.Rotation(ang, 4, 'Z')
        for sy in (-1, 1):
            A.box("metal", Mi, (0, sy * 1.08, 3.0), (0.1, 0.1, 6.0), bottom=False)
            A.box("dark", Mi, (0, sy * 1.08, 0.1), (0.5, 0.3, 0.2), bottom=False)
        A.grid("curtain", lambda u, v, Mi=Mi: Mi @ Vector((0.04 * math.sin(u * 9.0), -0.98 + u * 1.96, 0.8 + v * 4.9)), 3, 2)
    return (2.0, 7.0, 6.0)


def sink(A, M, rng):
    A.box("paint", M, (0, 0, 1.5), (2.0, 3.6, 3.0), bottom=False)
    A.box("metal", M, (0.05, 0, 3.0), (2.4, 3.8, 0.2))
    A.box("dark", M, (0.2, 0, 3.12), (1.2, 1.4, 0.1))
    A.cyl("metal", M, (-0.75, 0, 3.05), (-0.75, 0, 4.0), 0.08, 5)
    A.cyl("metal", M, (-0.75, 0, 3.95), (-0.2, 0, 3.95), 0.07, 5)
    return (2.3, 3.8, 4.0)


def couch(A, M, rng):
    A.box("fabric", M, (0, 0, 0.8), (3.0, 6.5, 1.6), bottom=False)
    A.box("fabric", M, (-1.15, 0, 2.4), (0.8, 6.4, 2.0))
    for sy in (-1, 1):
        A.box("fabric", M, (0, sy * 3.0, 1.3), (3.1, 0.7, 2.6), bottom=False)
    for i in range(2):
        A.box("seat", M, (0.1, -1.6 + i * 3.2, 1.75), (2.6, 3.0, 0.35))                 # 방석 (바닥 판에 박힘)
    return (3.2, 6.8, 3.4)


def linen_shelf(A, M, rng, L=5.0):
    """선반 + 접힌 시트 더미."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * (L / 2 - 0.1), sy * 0.9, 4.5), (0.15, 0.15, 9.0), bottom=False)
    for i in range(5):
        A.box("metal", M, (0, 0, 0.4 + i * 2.1), (L, 2.0, 0.1))
        if i < 4:
            x = -L / 2 + 0.4
            while x < L / 2 - 1.2:
                if rng.random() < 0.8:
                    h = rng.uniform(0.5, 1.4)
                    A.box("sheet", M @ Matrix.Translation((x + 0.55, rng.uniform(-0.15, 0.15), 0.45 + i * 2.1 + h / 2 - 0.03)) @ Matrix.Rotation(math.radians(rng.uniform(-5, 5)), 4, 'Z'),
                          (0, 0, 0), (1.1, 1.5, h), bottom=False)
                x += 1.35
    return (L, 2.0, 9.0)


def board(A, M, rng, kind="cork", Wd=5.0, H=3.2):
    """벽 게시판(코르크 + 종이) / 화이트보드 (벽에서 0.15 띄움, 충돌 없음). 크기는 인자로 (자리 계산과 같게)."""
    zc = 5.6
    if kind == "white":
        A.box("sheet", M, (0, 0, zc), (0.08, Wd, H))
        for sy in (-1, 1):
            A.box("metal", M, (0.04, sy * (Wd / 2 + 0.03), zc), (0.3, 0.16, H + 0.22))
        for sz in (-1, 1):
            A.box("metal", M, (0.04, 0, zc + sz * (H / 2 + 0.03)), (0.3, Wd, 0.16))
        A.box("metal", M, (0.3, 0, zc - H / 2 - 0.25), (0.4, Wd * 0.8, 0.08))
    else:
        A.box("wood", M, (0, 0, zc), (0.12, Wd, H))
        for i in range(rng.randint(3, 7)):
            y = rng.uniform(-Wd / 2 + 0.6, Wd / 2 - 0.6); z = rng.uniform(zc - H / 2 + 0.6, zc + H / 2 - 0.6)
            a = math.radians(rng.uniform(-12, 12)); x = 0.06 + 0.07 + 0.025 * i
            hw, hh = rng.uniform(0.35, 0.5), rng.uniform(0.45, 0.62)
            pts = [Vector((x, y + (dy * math.cos(a) - dz * math.sin(a)), z + (dy * math.sin(a) + dz * math.cos(a)))) for dy, dz in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
            A.poly("paper", [M @ p for p in pts])
    return (0.2, Wd + 0.3, zc + H / 2)


POOL_MED = [(cabinet, {}, "away"), (cart, {}, "along"), (wheelchair, {}, "away"), (boxes, {}, "away"), (seat_row, {"n": 3}, "seat"), (lockers, {"n": 1}, "away")]
POOL_OFFICE = [(cabinet, {}, "away"), (lockers, {"n": 1}, "away"), (boxes, {}, "away"), (shelf, {"boxes": False, "L": 4.0}, "along"), (seat_row, {"n": 2}, "seat")]
POOL_STORE = [(boxes, {}, "away"), (cart, {}, "along"), (shelf, {"boxes": True, "L": 4.0}, "along"), (cabinet, {}, "away")]
POOL_LAB = [(cabinet, {}, "away"), (sink, {}, "away"), (cart, {}, "along"), (boxes, {}, "away")]
POOL_CAMP = [(boxes, {}, "away"), (boxes, {}, "away"), (cart, {}, "along"), (table, {"L": 5.0, "Wd": 3.0}, "along"), (seat_row, {"n": 2}, "seat")]


def dress(P, R, rng, pool, n=4, boards=1, walls=("left", "right", "door")):
    """빈 벽 자리에 테마 소품을 몇 개 더 (자리 없으면 건너뜀) + 게시판."""
    nf = len(P.fails)
    for _ in range(n * 3):
        if n <= 0:
            break
        fn, kw, mode = rng.choice(pool)
        wall = rng.choice(walls)
        Lw = R.w if wall in ("back", "door") else R.d
        if wput(P, R, fn, wall, rng.uniform(2.0, Lw - 2.0), mode=mode, jit=rng.uniform(-5, 5), **kw):
            n -= 1
    for _ in range(boards * 4):
        if boards <= 0:
            break
        wall = rng.choice(("left", "right"))
        if wput(P, R, board, wall, rng.uniform(4.0, R.d - 4.0), mode="away", gap=0.05, collide=False,
                kind=rng.choice(["cork", "white", "cork"]), Wd=rng.choice([4.0, 5.0, 6.0]), H=rng.choice([2.6, 3.2])):
            boards -= 1
    del P.fails[nf:]


NORMAL = {"back": (0, 1), "left": (1, 0), "right": (-1, 0), "door": (0, -1)}


def R90(n):
    return (-n[1], n[0])


class Room:
    """합친 방 하나. 방 좌표 (u 폭 방향, v 창 쪽 벽 0 → 복도 쪽 벽 d). 앞 방은 그대로, 뒤 방은 180° 돌림(회전이라 소품이 뒤집히지 않음).
    mirror 면 왼쪽·오른쪽을 바꿈(배치만, 소품 모양은 회전 그대로)."""
    def __init__(self, k, x0, x1, side, mirror=False):
        self.k, self.x0, self.x1, self.side, self.mirror = k, x0, x1, side, mirror
        self.w = x1 - x0
        self.d = 38.0 if side == "F" else 22.0

    def p(self, u, v):
        if self.mirror:
            u = self.w - u
        return (self.x0 + u, 2.0 + v) if self.side == "F" else (self.x1 - u, 128.0 - v)

    def dirv(self, du, dv):
        if self.mirror:
            du = -du
        return (du, dv) if self.side == "F" else (-du, -dv)

    def rect(self, u0, u1, v0, v1):
        a, b = self.p(u0, v0), self.p(u1, v1)
        return (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]))


def wput(P, R, fn, wall, s, mode="away", gap=0.25, jit=0.0, collide=True, **kw):
    """벽에 붙여 놓기. s = 벽을 따라 잰 위치(back/door 는 u, left/right 는 v).
    mode away = 소품 앞(+x)이 방 쪽 (침대·사물함·자판기), along = 벽과 나란히 + 로컬 y 가 벽 쪽 (책상·선반·들것), seat = 등받이가 벽 쪽."""
    n = NORMAL[wall]
    L, Wd, H = P.size(fn, **kw)
    if mode == "away":
        f, depth = n, L
    elif mode == "along":
        f, depth = R90(n), Wd
    else:
        f, depth = (n[1], -n[0]), Wd
    wp = {"back": (s, 0.0), "door": (s, R.d), "left": (0.0, s), "right": (R.w, s)}[wall]
    a = math.radians(abs(jit))                                          # 비틀면 바닥 자리가 커지므로 그만큼 벽에서 띄움
    off = gap + 0.1 + (abs(math.cos(a)) * depth + math.sin(a) * (Wd if depth == L else L)) / 2
    lx, lz = R.p(wp[0] + n[0] * off, wp[1] + n[1] * off)
    return P.put(R.k, fn, lx, lz, fwd=R.dirv(*f), yaw_jit=jit, collide=collide, **kw)


def fput(P, R, fn, u, v, f=(1, 0), jit=0.0, collide=True, **kw):
    lx, lz = R.p(u, v)
    return P.put(R.k, fn, lx, lz, fwd=R.dirv(*f), yaw_jit=jit, collide=collide, **kw)


def rcurtain(P, R, u, v, f, length, rail):
    """방 좌표 (u, v) 에서 f 방향으로 걸린 천장 레일 커튼."""
    lx, lz = R.p(u, v)
    P.A.k = R.k
    curtain(P.A, frame(lx, lz, 0, R.dirv(*f)), P.rng, length, FH * (R.k + 1), ftop(R.k) + 1.3, rail)


def rlitter(P, R, n, kinds, u0=1.0, u1=None, v0=1.0, v1=None):
    r = R.rect(u0, R.w - 1.0 if u1 is None else u1, v0, R.d - 1.0 if v1 is None else v1)
    P.litter(R.k, r[0], r[1], r[2], r[3], n, kinds)


def clear(P, R, u0, u1, v0, v1, hard=False):
    """방 가운데 비울 자리. hard 면 충돌 없는 소품도 못 들어옴 (하역실 통로)."""
    if u1 - u0 > 1 and v1 - v0 > 1:
        P.block(R.k, R.rect(u0, u1, v0, v1), soft_ok=not hard)


def wall_slots(R, length, step, margin=0.4, wall_len=None):
    """벽 길이를 따라 length 짜리를 step 간격으로 놓을 때 가운데 위치 목록 (벽 끝 넘지 않게)."""
    total = R.w if wall_len is None else wall_len
    out = []; s = margin + length / 2
    while s + length / 2 <= total - margin + 1e-6:
        out.append(s); s += step
    return out


# ---- 앞 방 (d 38, 창 v 0, 복도 문 v 38) ----
def r_ward(P, R, rng):
    """다인 병실: 양옆 벽에 침대 머리, 사이 협탁·링거대, 가운데 통로 비움."""
    clear(P, R, 10.6, R.w - 10.6, 5.0, 31.0)
    vs = [6.5, 17.0, 27.5]
    for wall in ("left", "right"):
        for v in vs:
            if rng.random() < 0.88:
                wput(P, R, bed, wall, v, jit=rng.uniform(-4, 4), sheet=rng.random() < 0.7)
                wput(P, R, cabinet, wall, v + 3.4, jit=rng.uniform(-5, 5))
                if rng.random() < 0.6:
                    s = R.p(*((2.6, v - 3.2) if wall == "left" else (R.w - 2.6, v - 3.2)))
                    P.put(R.k, iv_stand, s[0], s[1], collide=False, yaw_jit=rng.uniform(0, 70))
        for v in (11.7, 22.2):
            if rng.random() < 0.55:
                rcurtain(P, R, 0.6 if wall == "left" else R.w - 0.6, v, (1, 0) if wall == "left" else (-1, 0), rng.uniform(2.5, 6.5), 9.5)
    if rng.random() < 0.7:
        wput(P, R, seat_row, "back", R.w / 2 + rng.uniform(-3, 3), mode="seat", n=3)
    wput(P, R, wheelchair, "door", R.w - 4.0 if rng.random() < 0.5 else 4.0, mode="away", jit=rng.uniform(-30, 30))
    rlitter(P, R, rng.randint(4, 9), ("paper", "paper", "tile", "glass"))


def r_ward_curtain(P, R, rng):
    """창가 칸막이 병실: 창 쪽 벽에 침대 머리 4~5개 + 침대 사이 커튼, 복도 쪽은 사물함·휠체어."""
    clear(P, R, 4.0, R.w - 4.0, 11.5, 31.0)
    n = int((R.w - 4) // 8.2)
    u0 = (R.w - (n - 1) * 8.2) / 2
    for i in range(n):
        u = u0 + i * 8.2
        if rng.random() < 0.9:
            wput(P, R, bed, "back", u, jit=rng.uniform(-3, 3), sheet=rng.random() < 0.6)
        if i < n - 1:
            rcurtain(P, R, u + 4.1, 0.6, (0, 1), rng.uniform(3.0, 10.0), 11.0)
            if rng.random() < 0.6:
                s = R.p(u + 4.1, 3.0)
                P.put(R.k, iv_stand, s[0], s[1], collide=False)
    wput(P, R, lockers, "left", R.d - 9.0, n=2)
    wput(P, R, cabinet, "right", 14.0)
    wput(P, R, cart, "right", 22.0, mode="along", jit=rng.uniform(-8, 8))
    rlitter(P, R, rng.randint(3, 7), ("paper", "tile"))


def r_icu(P, R, rng):
    """중환자실: 창 쪽 침대 + 침대마다 장비 카트(모니터), 옆벽 세면대·약품장, 병풍."""
    clear(P, R, 4.0, R.w - 4.0, 12.5, 31.0)
    n = int((R.w - 6) // 11.0)
    u0 = (R.w - (n - 1) * 11.0) / 2
    for i in range(n):
        u = u0 + i * 11.0
        wput(P, R, bed, "back", u - 1.5, jit=rng.uniform(-2, 2), sheet=rng.random() < 0.8)
        if wput(P, R, cart, "back", u + 3.6, mode="away"):
            c = R.p(u + 3.6, 0.25 + 1.55)
            P.put(R.k, monitor, c[0], c[1], fwd=R.dirv(0, 1), y=ftop(R.k) + 3.4, collide=False, check=False)
        if rng.random() < 0.5:
            s = R.p(u - 5.5, 3.0)
            P.put(R.k, iv_stand, s[0], s[1], collide=False)
    wput(P, R, sink, "left", R.d - 8.0)
    wput(P, R, cabinet, "left", 14.0); wput(P, R, cabinet, "right", 14.0)
    wput(P, R, screen, "right", 22.0, mode="along", collide=False)
    wput(P, R, gurney, "left", 24.0, mode="along", jit=rng.uniform(-4, 4))
    rlitter(P, R, rng.randint(4, 8), ("paper", "glass", "tile"))


def r_isolation(P, R, rng):
    """격리 병실: 침대 둘레를 병풍·커튼으로 둘러침, 상자·카트 쌓임."""
    clear(P, R, 10.6, R.w - 10.6, 5.0, 31.0)
    for wall in ("left", "right"):
        v = rng.uniform(7.0, 12.0)
        wput(P, R, bed, wall, v, sheet=True)
        u = 12.5 if wall == "left" else R.w - 12.5
        fput(P, R, screen, u, v, f=(1, 0), collide=False, jit=rng.uniform(-8, 8))
        rcurtain(P, R, 0.6 if wall == "left" else R.w - 0.6, v + 4.8, (1, 0) if wall == "left" else (-1, 0), rng.uniform(5, 9), 11.0)
        wput(P, R, boxes, wall, 26.0, mode="away")
    wput(P, R, cart, "back", R.w / 2, mode="along", jit=rng.uniform(-10, 10))
    wput(P, R, cabinet, "door", R.w / 2, mode="away")
    rlitter(P, R, rng.randint(6, 10), ("paper", "glass", "tile"))


def r_rehab(P, R, rng):
    """물리치료실: 창가 평행봉, 바닥 매트(충돌 없음), 옆벽 휠체어 줄·벤치."""
    clear(P, R, 6.0, R.w - 6.0, 6.0, 31.0)
    for u in (R.w * 0.3, R.w * 0.68):
        wput(P, R, bars, "back", u + rng.uniform(-2, 2), mode="along", gap=0.6)
    for i in range(3):
        wput(P, R, wheelchair, "left", 8.0 + i * 3.4, mode="away", jit=rng.uniform(-10, 10))
    wput(P, R, seat_row, "right", 12.0, mode="seat", n=4)
    wput(P, R, cabinet, "right", 24.0)
    for i in range(rng.randint(2, 3)):
        fput(P, R, mattress, R.w * 0.35 + i * 8.5, 18.0 + rng.uniform(-2, 2), f=(0, 1), jit=rng.uniform(-10, 10), collide=False)
    rlitter(P, R, rng.randint(3, 6), ("paper", "tile"))


def r_lounge(P, R, rng):
    """직원 휴게실: 소파, 자판기, 탁자, 사물함."""
    deep = R.d > 30
    clear(P, R, 5.0, R.w - 5.0, 5.5 if deep else 5.0, 31.0 if deep else 16.5)
    wput(P, R, couch, "back", R.w * 0.3, jit=rng.uniform(-4, 4))
    if R.w > 45:
        wput(P, R, couch, "back", R.w * 0.62, jit=rng.uniform(-4, 4))
    wput(P, R, vending, "left", R.d - 7.0 if deep else 6.0)
    if rng.random() < 0.6:
        wput(P, R, vending, "left", R.d - 10.5 if deep else 9.5, jit=rng.uniform(-14, 14))
    wput(P, R, table, "right", 8.0 if deep else 10.0, mode="along", L=7.0, Wd=3.4)
    for dv in (-2.2, 2.2):
        c = (R.w - 0.25 - 3.4 - 1.6, (8.0 if deep else 10.0) + dv)
        fput(P, R, chair, c[0], c[1], f=(1, 0), jit=rng.uniform(-50, 50), collide=False, check=False)
    wput(P, R, lockers, "right", R.d - 8.0 if deep else 18.0, n=2)
    rlitter(P, R, rng.randint(3, 7), ("paper", "paper", "glass"))


def r_office(P, R, rng, big=False):
    """사무실·원무과·원장실: 창가 책상 + 의자, 옆벽 서류장·사물함, 큰 방은 소파."""
    deep = R.d > 30
    clear(P, R, 4.5, R.w - 4.5, 6.0 if deep else 5.2, 31.0 if deep else 16.5)
    n = 1 if big else max(1, int((R.w - 8) // 10))
    u0 = (R.w - (n - 1) * 10) / 2
    for i in range(n):
        u = u0 + i * 10 + rng.uniform(-1, 1)
        if wput(P, R, desk, "back", u, mode="along", gap=0.2, jit=rng.uniform(-2, 2)):
            c = R.p(u + 0.5, 0.2 + 3.4 - 0.4)
            P.put(R.k, monitor, c[0], c[1], fwd=R.dirv(0, -1), y=ftop(R.k) + 3.24, collide=False, check=False)
            cc = R.p(u, 0.2 + 3.4 + 1.6)
            P.put(R.k, chair, cc[0], cc[1], fwd=R.dirv(0, -1), yaw_jit=rng.uniform(-50, 50), collide=False, check=False)
    for i in range(3 if deep else 2):
        wput(P, R, cabinet, "left", 6.0 + i * 2.1, jit=rng.uniform(-3, 3))
    if big:
        wput(P, R, couch, "right", R.d * 0.45)
        wput(P, R, shelf, "left", R.d - 8.0, mode="along", boxes=False)
    else:
        wput(P, R, lockers, "right", R.d - 8.0 if deep else 12.0, n=2 if deep else 1)
        wput(P, R, boxes, "right", 7.0, mode="away")
    rlitter(P, R, rng.randint(6, 12), ("paper", "paper", "paper", "tile"))


def r_scanner(P, R, rng):
    """영상의학실: 창가 CT 촬영기, 옆벽 조작 책상·모니터·약품장."""
    clear(P, R, 4.0, R.w - 4.0, 9.0, 31.0)
    wput(P, R, scanner, "back", R.w * 0.45, mode="along", gap=0.4)
    if wput(P, R, desk, "right", 25.0, mode="along"):
        for dv in (-1.6, 1.6):
            c = (R.w - 0.25 - 0.8, 25.0 + dv)
            P.put(R.k, monitor, *R.p(*c), fwd=R.dirv(-1, 0), y=ftop(R.k) + 3.24, collide=False, check=False)
    wput(P, R, cabinet, "left", 14.0); wput(P, R, cabinet, "left", 16.2)
    wput(P, R, gurney, "left", 26.0, mode="along")
    rlitter(P, R, rng.randint(3, 6), ("paper", "glass"))


def r_meeting(P, R, rng):
    """회의실: 창가 긴 탁자 + 의자(몇 개 넘어짐), 옆벽 상자·서류장."""
    clear(P, R, 4.0, R.w - 4.0, 11.0, 31.0)
    wput(P, R, table, "back", R.w / 2, mode="along", gap=2.6, L=16.0, Wd=4.2)
    for i in range(6):
        u = R.w / 2 - 6.25 + i * 2.5
        if rng.random() < 0.8:
            c = R.p(u + rng.uniform(-0.4, 0.4), 2.6 + 4.2 + 1.4 + rng.uniform(0, 1.2))
            P.put(R.k, chair, c[0], c[1], fwd=R.dirv(0, -1), yaw_jit=rng.uniform(-60, 60), collide=False, check=False)
    wput(P, R, cabinet, "left", 18.0); wput(P, R, boxes, "right", 20.0)
    wput(P, R, lockers, "right", 30.0, n=1)
    rlitter(P, R, rng.randint(6, 12), ("paper", "paper", "tile"))


def r_camp(P, R, rng):
    """생존자가 버티던 자리: 바닥 매트, 상자 더미, 넘어진 탁자, 물자 선반 (사람은 없음)."""
    clear(P, R, 9.0, R.w - 9.0, 9.0, 31.0)
    for i in range(int((R.w - 6) // 8.5)):
        wput(P, R, mattress, "back", 5.0 + i * 8.5 + rng.uniform(-0.6, 0.6), mode="along", gap=0.4, jit=rng.uniform(-6, 6), collide=False)
    for v in (12.0, 20.0, 28.0):
        wput(P, R, boxes, "left", v + rng.uniform(-1.5, 1.5), mode="away")
    wput(P, R, shelf, "right", 13.0, mode="along", boxes=True)
    wput(P, R, shelf, "right", 19.0, mode="along", boxes=True)
    wput(P, R, table, "right", 28.0, mode="along", jit=rng.uniform(-10, 10), L=7.0, Wd=3.4)
    wput(P, R, cart, "door", R.w / 2, mode="away", jit=rng.uniform(-20, 20))
    rlitter(P, R, rng.randint(10, 16), ("paper", "paper", "glass", "tile"))


# ---- 뒤 방 (d 22, 창 v 0, 복도 문 v 22) ----
def r_pharmacy(P, R, rng):
    """약제실: 창가·옆벽 선반, 약 상자, 깨진 약병(유리) 많이."""
    clear(P, R, 5.0, R.w - 5.0, 5.0, 16.5)
    for u in wall_slots(R, 5.0, 6.0):
        if rng.random() < 0.85:
            wput(P, R, shelf, "back", u, mode="along", boxes=True)
    wput(P, R, shelf, "left", 9.0, mode="along", boxes=True)
    wput(P, R, shelf, "right", 9.0, mode="along", boxes=True)
    wput(P, R, boxes, "left", 15.5, mode="away")
    rlitter(P, R, rng.randint(8, 14), ("glass", "glass", "paper", "tile"))


def r_morgue(P, R, rng):
    """영안실: 창 쪽 냉장 칸 벽, 옆벽 들것(시트 덮음), 세면대."""
    clear(P, R, 5.0, R.w - 5.0, 5.0, 16.5)
    m = R.w / 2
    wput(P, R, morgue_wall, "back", m - 5.4, n=4); wput(P, R, morgue_wall, "back", m + 5.4, n=4)
    wput(P, R, gurney, "left", 10.0, mode="along", jit=rng.uniform(-4, 4))
    wput(P, R, gurney, "right", 10.0, mode="along", jit=rng.uniform(-4, 4))
    wput(P, R, sink, "left", 17.0)
    rlitter(P, R, rng.randint(2, 5), ("paper", "tile"))


def r_receiving(P, R, rng, door_u):
    """물품 하역실 (뒷문 있음): 뒷문 → 복도 문 길은 비우고 양옆에 상자·카트·선반."""
    clear(P, R, door_u - 6.0, door_u + 6.0, 0.0, R.d, hard=True)
    clear(P, R, 4.5, R.w - 4.5, 5.0, 16.5)
    for u in [3.0] + [u for u in wall_slots(R, 5.0, 5.6) if u > door_u + 9.0][::2]:
        wput(P, R, shelf, "back", u, mode="along", boxes=True)
    for u in [u for u in wall_slots(R, 5.0, 5.6) if u > door_u + 9.0][1::2]:
        wput(P, R, boxes, "back", u, mode="away")
    for v in (8.0, 14.0):
        wput(P, R, boxes, "left", v, mode="away"); wput(P, R, boxes, "right", v, mode="away")
    wput(P, R, cart, "back", door_u - 9.0, mode="away", gap=4.0, jit=rng.uniform(-20, 20))
    rlitter(P, R, rng.randint(5, 9), ("paper", "tile"))


def r_storage(P, R, rng):
    clear(P, R, 4.0, R.w - 4.0, 5.0, 16.5)
    for u in wall_slots(R, 5.0, 5.6 if rng.random() < 0.5 else 6.4):
        if rng.random() < 0.85:
            wput(P, R, shelf, "back", u, mode="along", boxes=True)
        else:
            wput(P, R, boxes, "back", u, mode="away")
    wput(P, R, boxes, "left", 12.0, mode="away")
    if rng.random() < 0.6:
        wput(P, R, boxes, "right", 12.0, mode="away")
    wput(P, R, cart, "right", 17.0, mode="along")
    rlitter(P, R, rng.randint(3, 7), ("paper", "tile"))


def r_linen(P, R, rng):
    clear(P, R, 4.0, R.w - 4.0, 5.0, 16.5)
    for u in wall_slots(R, 5.0, 6.0):
        wput(P, R, linen_shelf, "back", u, mode="along")
    wput(P, R, cart, "left", 10.0, mode="along"); wput(P, R, cart, "right", 10.0, mode="along")
    for i in range(rng.randint(1, 3)):
        fput(P, R, mattress, R.w * 0.3 + i * 8.0, 11.0, f=(1, 0), jit=rng.uniform(-15, 15), collide=False)
    rlitter(P, R, rng.randint(3, 6), ("paper",))


def r_lab(P, R, rng):
    """검사실: 창가 실험대(탁자) + 유리병 + 모니터, 옆벽 세면대·약품장."""
    clear(P, R, 4.5, R.w - 4.5, 5.2, 16.5)
    for u in wall_slots(R, 8.0, 9.5, margin=0.8):
        if wput(P, R, table, "back", u, mode="along", L=8.0, Wd=3.4):
            for i in range(rng.randint(2, 4)):
                c = R.p(u + rng.uniform(-3, 3), 0.25 + 1.7 + rng.uniform(-0.8, 0.8))
                P.A.k = R.k
                Mi = frame(c[0], c[1], ftop(R.k) + 3.2 - 0.03, (1, 0), rng.uniform(0, 90))
                P.A.box("glass", Mi, (0, 0, 0.35), (0.4, 0.4, 0.7), bottom=False)
            if rng.random() < 0.5:
                c = R.p(u + 2.0, 0.25 + 2.2)
                P.put(R.k, monitor, c[0], c[1], fwd=R.dirv(0, 1), y=ftop(R.k) + 3.17, collide=False, check=False)
    wput(P, R, sink, "left", 13.0)
    wput(P, R, cabinet, "right", 13.0); wput(P, R, cabinet, "right", 15.2)
    rlitter(P, R, rng.randint(4, 8), ("glass", "paper", "paper"))


def r_consult(P, R, rng):
    """진료실: 책상 + 진찰 침대 + 병풍 세트를 방 폭에 맞게 1~2개."""
    clear(P, R, 4.5, R.w - 4.5, 5.2, 16.5)
    sets = 2 if R.w > 45 else 1
    for i in range(sets):
        a = R.w * (i / sets); b = R.w * ((i + 1) / sets)
        wput(P, R, desk, "back", a + 6.0, mode="along", gap=0.2)
        c = R.p(a + 6.0, 0.2 + 3.4 + 1.6)
        P.put(R.k, chair, c[0], c[1], fwd=R.dirv(0, -1), yaw_jit=rng.uniform(-40, 40), collide=False, check=False)
        wput(P, R, gurney, "back", b - 7.0, mode="along", gap=0.3)
        if i == 0 and sets == 2:
            fput(P, R, screen, b, 6.0, f=(1, 0), collide=False, jit=rng.uniform(-6, 6))
    wput(P, R, cabinet, "left", 10.0); wput(P, R, sink, "right", 10.0)
    rlitter(P, R, rng.randint(4, 8), ("paper", "paper", "tile"))


def r_ward_back(P, R, rng):
    """뒤쪽 병실: 창가에 침대를 나란히(벽과 평행), 사이 협탁·커튼."""
    clear(P, R, 4.0, R.w - 4.0, 5.2, 16.5)
    n = int((R.w - 4) // 13.0)
    u0 = (R.w - (n - 1) * 13.0) / 2
    for i in range(n):
        u = u0 + i * 13.0
        wput(P, R, bed, "back", u, mode="along", jit=rng.uniform(-2, 2), sheet=rng.random() < 0.7)
        if i < n - 1:
            wput(P, R, cabinet, "back", u + 6.5)
            rcurtain(P, R, u + 6.5, 2.6, (0, 1), rng.uniform(2.5, 5.0), 6.0)
    wput(P, R, wheelchair, "left", 12.0, mode="away"); wput(P, R, iv_stand, "right", 12.0, collide=False)
    rlitter(P, R, rng.randint(3, 7), ("paper", "tile"))


def r_or(P, R, rng, tables=1):
    """수술실: 수술대(가운데) + 무영등, 카트, 창가 선반·세면대."""
    for i in range(tables):
        u = R.w * (i + 0.5) / tables
        fput(P, R, or_table, u, 11.0, f=(1, 0), jit=rng.uniform(-4, 4), ceil_h=FH * (R.k + 1) - ftop(R.k) + 0.03)
        fput(P, R, cart, u - 7.5, 7.5, f=(0, 1), jit=rng.uniform(-20, 20))
        s = R.p(u + 5.5, 7.0)
        P.put(R.k, iv_stand, s[0], s[1], collide=False)
    clear(P, R, 4.0, R.w - 4.0, 14.0, 16.5)
    for u in wall_slots(R, 5.0, 9.0):
        if rng.random() < 0.6:
            wput(P, R, shelf, "back", u, mode="along", boxes=True)
    wput(P, R, sink, "left", 12.0)
    if tables > 1:
        wput(P, R, sink, "right", 12.0)
        fput(P, R, screen, R.w / 2, 15.0, f=(0, 1), collide=False)
    rlitter(P, R, rng.randint(4, 8), ("paper", "glass"))


def r_scrub(P, R, rng):
    """수술 준비실: 창가 세면대 줄, 옆벽 사물함, 카트."""
    clear(P, R, 4.0, R.w - 4.0, 5.0, 16.5)
    for i in range(int((R.w - 4) // 6.0)):
        wput(P, R, sink, "back", 4.0 + i * 6.0)
    wput(P, R, lockers, "left", 10.0, n=2); wput(P, R, lockers, "right", 10.0, n=2)
    wput(P, R, cart, "right", 17.5, mode="along")
    rlitter(P, R, rng.randint(3, 6), ("paper", "glass"))


THEMES_F = [  # 층 → [(x0, x1, 테마)]  (앞 방, 2층 이상 x ≥ 180 은 무너진 쪽이라 그대로 빈 방)
    [(2.0, 39.5, "office"), (40.5, 79.5, "scanner")],
    [(2.0, 39.5, "ward"), (40.5, 99.5, "rehab"), (100.5, 139.5, "lounge"), (140.5, 179.5, "ward_curtain")],
    [(2.0, 59.5, "icu"), (60.5, 99.5, "isolation"), (100.5, 139.5, "ward"), (140.5, 179.5, "office")],
    [(2.0, 39.5, "meeting"), (40.5, 79.5, "office_big"), (80.5, 139.5, "camp"), (140.5, 179.5, "ward_curtain")],
]
THEMES_B = [
    [(2.0, 39.5, "pharmacy"), (40.5, 79.5, "morgue"), (80.5, 139.5, "receiving"), (140.5, 179.5, "storage"), (180.5, 219.5, "lab"), (220.5, 258.0, "lounge")],
    [(2.0, 59.5, "consult"), (60.5, 99.5, "pharmacy"), (100.5, 139.5, "storage"), (140.5, 199.5, "ward_back"), (200.5, 258.0, "lab")],
    [(2.0, 39.5, "or"), (40.5, 119.5, "or2"), (120.5, 159.5, "scrub"), (160.5, 199.5, "or"), (200.5, 258.0, "ward_back")],
    [(2.0, 39.5, "storage"), (40.5, 99.5, "office"), (100.5, 139.5, "lounge"), (140.5, 179.5, "linen"), (180.5, 219.5, "consult"), (220.5, 258.0, "storage")],
]
THEME_KO = {"office": "사무실", "office_big": "원장실", "scanner": "영상의학실", "ward": "다인 병실", "ward_curtain": "창가 칸막이 병실",
            "rehab": "물리치료실", "lounge": "직원 휴게실", "icu": "중환자실", "isolation": "격리 병실", "meeting": "회의실",
            "camp": "생존자 은신처", "pharmacy": "약제실", "morgue": "영안실", "receiving": "물품 하역실", "storage": "창고",
            "lab": "검사실", "consult": "진료실", "ward_back": "뒤쪽 병실", "or": "수술실", "or2": "큰 수술실", "scrub": "수술 준비실",
            "linen": "린넨실"}


THEME_DRESS = {  # 테마 → (벽 소품 무리, 더 놓을 수, 게시판 수)
    "office": (POOL_OFFICE, 4, 2), "office_big": (POOL_OFFICE, 3, 1), "meeting": (POOL_OFFICE, 3, 2), "scanner": (POOL_LAB, 3, 1),
    "ward": (POOL_MED, 3, 1), "ward_curtain": (POOL_MED, 4, 1), "icu": (POOL_LAB, 3, 1), "isolation": (POOL_STORE, 3, 1),
    "rehab": (POOL_MED, 4, 2), "lounge": (POOL_OFFICE, 3, 2), "camp": (POOL_CAMP, 6, 0), "pharmacy": (POOL_STORE, 3, 0),
    "morgue": (POOL_LAB, 2, 1), "receiving": (POOL_STORE, 4, 1), "storage": (POOL_STORE, 3, 0), "lab": (POOL_LAB, 3, 1),
    "consult": (POOL_OFFICE, 3, 1), "ward_back": (POOL_MED, 3, 1), "or": (POOL_LAB, 2, 0), "or2": (POOL_LAB, 3, 0),
    "scrub": (POOL_LAB, 2, 1), "linen": (POOL_STORE, 3, 0)}


def _rooms(P, k, rng, hb):
    P.room_list = getattr(P, "room_list", [])
    for side, table_ in (("F", THEMES_F), ("B", THEMES_B)):
        for (x0, x1, th) in table_[k]:
            R = Room(k, x0, x1, side, mirror=rng.random() < 0.5 and th != "receiving")
            before = len(P.solid.get(k, []))
            if th == "receiving":
                r_receiving(P, R, rng, door_u=x1 - 128.0)
            elif th == "office_big":
                r_office(P, R, rng, big=True)
            elif th == "or2":
                r_or(P, R, rng, tables=2)
            else:
                globals()["r_" + th](P, R, rng)
            pool, n, nb = THEME_DRESS.get(th, (POOL_MED, 3, 1))
            dress(P, R, rng, pool, n=n, boards=nb, walls=("left", "right", "door") if side == "F" else ("left", "right"))
            P.room_list.append((k, side, x0, x1, th, R))


def _shell_ops():
    hb = {}
    exec(open(r"D:\god\scripts\hospital_main_build.py", encoding="utf-8").read(), hb)
    hb["design"](11)
    return hb


def _block_walls(P, k, hb):
    """껍데기 벽·기둥·계단·카운터 자리와 문 앞을 소품 금지 자리로 넣음."""
    ya, yb = ftop(k) + 0.5, ftop(k) + 8.0
    for (m, x0, x1, y0, y1, z0, z1) in hb["OPS"]:
        if m == 0:
            if abs(y0 - ftop(k)) < 0.01 and y1 - y0 <= 10.01 and (z1 - z0) <= 1.01 and z0 in (40.0, 105.0, 57.0):
                P.block(k, (x0 - 1.0, x1 + 1.0, z0 - 6.0, z1 + 6.0))       # 문 앞
            continue
        if m == hb["SLAB"] or y1 <= ya or y0 >= yb:
            continue
        P.block(k, (x0 - 0.1, x1 + 0.1, z0 - 0.1, z1 + 0.1))


def room_report(P):
    """방마다 빈 바닥 비율과 가장 큰 빈 사각형 (0.5 스터드 격자)."""
    import numpy as np
    out = []
    for (k, side, x0, x1, th, R) in P.room_list:
        z0, z1 = (2.0, 40.0) if side == "F" else (106.0, 128.0)
        h = 0.5
        nx, nz = int((x1 - x0) / h), int((z1 - z0) / h)
        G = np.zeros((nx, nz), bool)
        for r in P.solid.get(k, []):
            i0, i1 = int(max(0, (r[0] - x0) / h)), int(min(nx, math.ceil((r[1] - x0) / h)))
            j0, j1 = int(max(0, (r[2] - z0) / h)), int(min(nz, math.ceil((r[3] - z0) / h)))
            if i0 < i1 and j0 < j1:
                G[i0:i1, j0:j1] = True
        free = 1.0 - G.mean()
        best = (0, 0, 0); hgt = np.zeros(nz, int)
        for i in range(nx):
            hgt = np.where(G[i], 0, hgt + 1)
            st = []
            for j in range(nz + 1):
                cur = hgt[j] if j < nz else 0
                start = j
                while st and st[-1][1] >= cur:
                    s, hh = st.pop()
                    area = hh * (j - s)
                    if area > best[0]:
                        best = (area, hh, j - s)
                    start = s
                st.append((start, cur))
        out.append("%d층 %s %s %.0f~%.0f (%.0f×%.0f): 빈 바닥 %.0f%%, 가장 큰 빈 칸 %.0f×%.0f" % (
            k + 1, "앞" if side == "F" else "뒤", THEME_KO[th], x0, x1, x1 - x0, z1 - z0, free * 100, best[1] * h, best[2] * h))
    return "\n".join(out)


def build_props(seed=7):
    rng = random.Random(seed)
    A = Acc(); P = Placer(A, rng)
    hb = _shell_ops()
    for k in range(4):
        _block_walls(P, k, hb)
    _lobby(P, rng)
    for k in range(4):
        rk = random.Random(seed * 100 + k)
        P.rng = rk
        _rooms(P, k, rk, hb)
        _middle(P, k, rk)
        _corridors(P, k, rk)
    # 메시로
    col = bpy.data.collections.get("HospitalProps")
    if col is None:
        col = bpy.data.collections.new("HospitalProps"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    tris = 0; out = []
    for (k, mat), (vs, fs) in sorted(A.parts.items()):
        name = "HospitalProps_F%d_%s" % (k + 1, mat)
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs)
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
                uv.data[li].uv = (u / UVS, v / UVS)
        me.update()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        m = bpy.data.materials.get("MP_" + mat) or bpy.data.materials.new("MP_" + mat)
        c = RGB[mat]; m.diffuse_color = (c[0], c[1], c[2], 1)
        m.use_nodes = True
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1)
        ob.data.materials.append(m)
        t = sum(len(p.vertices) - 2 for p in me.polygons); tris += t
        out.append("%s %d" % (name, t))
    global PROP_COLS, LAST_PLACER
    PROP_COLS = P.cols; LAST_PLACER = P
    big = max(out, key=lambda s: int(s.split()[-1]))
    return "props %d, objects %d, tris %d (가장 큰 것 %s), colliders %d, 못 놓은 것 %d\n%s" % (
        P.n, len(out), tris, big, len(P.cols), len(P.fails), room_report(P))


def prop_cols_line():
    return ";".join("%g,%g,%g,%g,%g,%g" % tuple(round(v, 3) for v in c) for c in PROP_COLS)
