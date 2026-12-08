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
                if rng.random() < 0.75 and x + w < L / 2 - 0.2:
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
        if check and not self.free(k, r):
            return False
        self.A.k = k
        fn(self.A, M, self.rng, **kw)
        self.rects.setdefault(k, []).append(r)
        self.n += 1
        if collide:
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


def build_props(seed=7):
    rng = random.Random(seed)
    A = Acc(); P = Placer(A, rng)
    _lobby(P, rng)
    for k in range(4):
        rk = random.Random(seed * 100 + k)
        P.rng = rk
        # 앞 방
        for j in range(13):
            x0 = 20.0 * j + (T if j == 0 else 0.5); x1 = 20.0 * (j + 1) - (T if j == 12 else 0.5)
            if k == 0 and j >= 4:
                continue
            if k == 1 and j >= 9:
                continue
            if k >= 2 and j >= 9:
                continue
            if k == 0:
                _office(P, k, x0, x1, rk)
            else:
                _ward(P, k, x0, x1, rk)
        # 뒤 방
        step = 40.0 if k == 2 else 20.0
        for j in range(int(W // step)):
            x0 = step * j + (T if j == 0 else 0.5); x1 = step * (j + 1) - (T if (j + 1) * step >= W else 0.5)
            if k == 0 and j == 6:
                P.put(k, cabinet, x0 + 1.1, 120.0, fwd=(1, 0)); P.put(k, boxes, x1 - 3.0, 112.0)
                continue                                         # 뒷문 통로
            kind = "or" if k == 2 else rk.choice(["store", "office", "lab", "store"])
            _back(P, k, x0, x1, rk, kind)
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
    global PROP_COLS
    PROP_COLS = P.cols
    return "props %d, objects %d, tris %d, colliders %d\n%s" % (P.n, len(out), tris, len(P.cols), ", ".join(out))


def prop_cols_line():
    return ";".join("%g,%g,%g,%g,%g,%g" % tuple(round(v, 3) for v in c) for c in PROP_COLS)
