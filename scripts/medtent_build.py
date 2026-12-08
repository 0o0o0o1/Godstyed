# 병원 앞 응급 의료 천막 (2026-12-08, Blender, exec → build_medtent())
# 먼저 hospital_props.py (Acc·소품 함수) 와 map_overgrowth.py (Grower) 를 exec 해 둘 것. 덩굴은 grow_medtent().
# 결정(사용자): 보도 안(월드 x −668..−606, z −100..−45), 아치형 야전병원 천막 2동 + 사이 덮개 통로,
#   A(서쪽) = 서 있지만 찢어지고 처짐, B(동쪽) = 북쪽 절반 서 있음 + 남쪽 절반 뼈대가 꺾여 천이 땅까지 내려앉음.
# 좌표: Roblox 로컬 (x 동쪽, y 위, z 남쪽), 원점 = 월드 (−637, 0.45, −72.5) (보도 윗면). Blender = (−x, z, y).
# 겹침 규칙: 천은 뼈대 바깥 0.07 이상 (처짐은 뼈대 사이에서만 안쪽으로, 뼈대 자리에서 0), 소품은 바닥에 0.03 묻음,
#   끝벽은 끝 뼈대보다 0.3 바깥. 확인 = check_coplanar(["MedTent"]) + BVH 겹침 (medtent_overlap()).
# 재질(이름 끝): Canvas = 천막 천 SA (medtent canvas, DoubleSided), Cross = 빨간 십자 표시 SA (알파),
#   Frame = 뼈대 Metal, Rope = 줄 Fabric, 나머지는 hospital_props 의 MATS (+ olive 군용 칠, sand 모래주머니, cot 야전침대 천, tank 흰 플라스틱).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ORIGIN = (-637.0, 0.45, -72.5)
R, H0, YB = 12.0, 3.0, 0.1            # 아치 반지름, 옆벽 높이, 천 아래 끝
RIB_IN, RIB_R = 0.22, 0.15            # 뼈대 중심 = 천 반지름 − 0.22, 굵기 반지름
AX, BX = -19.0, 19.0                  # 천막 중심 x
Z0, Z1 = -27.5, 27.5                  # 끝 뼈대
ZE = 0.3                              # 끝벽 = 끝 뼈대 바깥
RIBS = [Z0 + 5.5 * i for i in range(11)]
DOOR_SIDE = (-7.5, 6.5)               # 통로 문 z 범위 (A 동쪽, B 서쪽)
DOOR_S = 9.0                          # 통로 문 높이 (옆에서부터 둘레 길이)
COLL_Z = (6.5, 15.0)                  # B 무너짐 시작·끝 (이 사이에서 점점)
S_WALL = H0 - YB
S_ARC = math.pi * R
S_TOT = 2 * S_WALL + S_ARC
CV = "Canvas_A"   # 지금 만드는 천 객체 (천막마다 나눔: 한 메시 20k 삼각형 상한)
MATS2 = {"Canvas_A": (0.37, 0.36, 0.22), "Canvas_B": (0.37, 0.36, 0.22), "Canvas_P": (0.37, 0.36, 0.22), "Canvas": (0.37, 0.36, 0.22), "Cross": (0.8, 0.2, 0.15), "Frame": (0.28, 0.29, 0.26), "Rope": (0.6, 0.55, 0.43),
         "olive": (0.28, 0.3, 0.2), "sand": (0.6, 0.53, 0.4), "cot": (0.35, 0.34, 0.22), "tank": (0.8, 0.8, 0.76), "red": (0.55, 0.15, 0.12)}


def B(p):
    return Vector((-p[0], p[2], p[1]))


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ---------------- 메시 모음 (재질별, UV 지정 가능) ----------------
class MAcc:
    def __init__(self):
        self.m = {}

    def face(self, mat, pts, uvs=None):
        vs, fs, us = self.m.setdefault(mat, ([], [], []))
        b = len(vs); vs.extend(pts); fs.append(list(range(b, b + len(pts)))); us.append(uvs)

    def finish(self, col, prefix="MedTent_"):
        out = []
        for mat, (vs, fs, us) in sorted(self.m.items()):
            name = prefix + mat
            old = bpy.data.objects.get(name)
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs)
            uvl = me.uv_layers.new(name="UVMap")
            for p, uv in zip(me.polygons, us):
                if uv is not None and len(uv) == p.loop_total:
                    for k, li in enumerate(p.loop_indices):
                        uvl.data[li].uv = uv[k]
                else:
                    n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
                    for li in p.loop_indices:
                        c = me.vertices[me.loops[li].vertex_index].co
                        u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
                        uvl.data[li].uv = (u / 4.0, v / 4.0)
            me.update()
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0005)
            bm.to_mesh(me); bm.free()
            me.shade_smooth()
            try:
                me.set_sharp_from_angle(angle=math.radians(38))
            except Exception as e:
                print("sharp", e)
            ob = bpy.data.objects.new(name, me); col.objects.link(ob)
            c = MATS2.get(mat) or RGB.get(mat, (0.5, 0.5, 0.5))
            m = bpy.data.materials.get("MT_" + mat) or bpy.data.materials.new("MT_" + mat)
            m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
            out.append((name, sum(len(p.vertices) - 2 for p in me.polygons)))
        return out


def acc_to_mesh(A, MA):
    """hospital_props.Acc (재질별 Blender 점) → MAcc 로 옮김 (UV 는 투영)."""
    for (k, mat), (vs, fs) in A.parts.items():
        for f in fs:
            MA.face(mat, [vs[i] for i in f])
    A.parts = {}


# ---------------- 천막 모양 ----------------
def profile(s, r=R):
    """옆 단면: s = 서쪽 아래 끝부터 둘레 길이 → (x 오프셋, y, 바깥 법선 (nx, ny))."""
    sw = H0 - YB
    if s <= sw:
        return -r, YB + s, (-1.0, 0.0)
    if s >= sw + math.pi * R:
        return r, H0 - (s - sw - math.pi * R), (1.0, 0.0)
    th = math.pi - (s - sw) / R
    return r * math.cos(th), H0 + r * math.sin(th), (math.cos(th), math.sin(th))


def rib_frac(z):
    """뼈대 사이 위치 0..1 (뼈대에서 0), 끝 뼈대 바깥은 0."""
    if z <= RIBS[0] or z >= RIBS[-1]:
        return 0.0
    i = int((z - RIBS[0]) // 5.5)
    return (z - RIBS[i]) / 5.5


class Tent:
    def __init__(self, cx, seed, pockets=(), tears=(), collapse=False):
        self.cx, self.rng = cx, random.Random(seed)
        self.pockets, self.tears, self.collapse = pockets, tears, collapse
        r = self.rng
        self.ph = [r.uniform(0, 6.28) for _ in range(6)]

    # 천 표면 한 점 (Roblox 로컬), off = 바깥 법선 방향 추가 거리
    def surf(self, s, z, off=0.0):
        x, y, (nx, ny) = profile(s)
        f = rib_frac(z)
        arc = 1.0 if S_WALL < s < S_WALL + S_ARC else 0.45
        sag = math.sin(math.pi * f) * (0.28 * arc + sum(a * math.exp(-((s - ps) ** 2 + (z - pz) ** 2) / (pr * pr))
                                                           for ps, pz, a, pr in self.pockets))
        wr = 0.025 * (2 + math.sin(z * 2.3 + s * 0.7 + self.ph[0]) + math.sin(z * 0.9 - s * 1.9 + self.ph[1]))
        d = wr - sag + off
        p = Vector((self.cx + x + nx * d, y + ny * d, z))
        return self.deform(p)

    def deform(self, p):
        if not self.collapse:
            return p
        c = smooth(COLL_Z[0], COLL_Z[1], p.z)
        if c <= 0:
            return p
        k = 1.0 - 0.92 * c
        dx = p.x - self.cx
        fold = 0.55 * (1 + math.sin(dx * 0.8 + p.z * 0.45 + self.ph[2])) * (0.5 + 0.5 * math.sin(p.z * 0.31 + dx * 0.2 + self.ph[3]))
        y = YB + 0.02 + (p.y - YB) * k + c * fold * min(1.0, p.y / 4.0)
        x = self.cx + dx * (1.0 + 0.25 * c * max(0.0, 1.0 - p.y / 15.0))
        return Vector((x, y, p.z + c * 0.06 * (p.y - YB)))

    def torn(self, s, z):
        for (ts, tz, L, W, ang) in self.tears:
            ca, sa = math.cos(ang), math.sin(ang)
            a = ((z - tz) * ca + (s - ts) * sa) / (L / 2)
            b = (-(z - tz) * sa + (s - ts) * ca) / (W / 2)
            jag = 0.18 * math.sin(a * 9.0 + ts) + 0.12 * math.sin(b * 7.0 + tz)
            if a * a + b * b < 1.0 + jag:
                return True
        return False


def canvas_shell(T, MA, z0, z1, door_side=None, ds=0.62, dz=0.62, cut=None):
    """아치 천. door_side = +1(동쪽)/−1(서쪽): DOOR_SIDE z 범위에서 그쪽 옆 DOOR_S 아래를 비움. cut(s,z) → 비울 칸."""
    ns = int(math.ceil(S_TOT / ds)); nz = int(math.ceil((z1 - z0) / dz))
    S = [S_TOT * i / ns for i in range(ns + 1)]
    Z = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
    # 칸 비움
    hole = [[False] * nz for _ in range(ns)]
    door = [[False] * nz for _ in range(ns)]
    for i in range(ns):
        sc = (S[i] + S[i + 1]) / 2
        for j in range(nz):
            zc = (Z[j] + Z[j + 1]) / 2
            if door_side and DOOR_SIDE[0] < zc < DOOR_SIDE[1]:
                if (door_side < 0 and sc < DOOR_S) or (door_side > 0 and sc > S_TOT - DOOR_S):
                    door[i][j] = True
            hole[i][j] = door[i][j] or T.torn(sc, zc) or (cut is not None and cut(sc, zc))
    # 찢어진 구멍 가장자리 점은 들쭉날쭉 (s, z 를 흔듦; 문 가장자리는 반듯하게)
    rng = T.rng
    P = {}
    for i in range(ns + 1):
        for j in range(nz + 1):
            cells = [(a, b) for a in (i - 1, i) for b in (j - 1, j) if 0 <= a < ns and 0 <= b < nz]
            hs = [hole[a][b] for a, b in cells]
            s, z = S[i], Z[j]
            if any(hs) and not all(hs) and not any(door[a][b] for a, b in cells) and 0 < i < ns and 0 < j < nz:
                s += rng.uniform(-0.26, 0.26); z += rng.uniform(-0.26, 0.26)
            P[i, j] = (T.surf(s, z), (z / 8.0, s / 8.0))
    n = 0
    for i in range(ns):
        for j in range(nz):
            if hole[i][j]:
                continue
            q = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]
            MA.face(CV, [B(p) for p, _ in q], [uv for _, uv in q]); n += 1
    return hole, S, Z


def end_wall(T, MA, z, sign, door_w, door_h, nx=34, ny=22):
    """끝벽: 끝 뼈대 바깥 ZE 평면. 아치 둘레(호 부분) 점에서 땅까지 세로 칸. sign = 바깥 방향 (−1 북, +1 남). 문 칸 비움."""
    ze = z + sign * ZE
    tops = [T.surf(S_WALL + S_ARC * i / nx, ze) for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            def pt(ii, jj):
                top = tops[ii]; b = jj / ny
                bow = 0.08 * math.sin(math.pi * b) * math.sin(math.pi * ii / nx) * sign
                return T.deform(Vector((top.x, YB + (top.y - YB) * b, ze + bow)))
            pa = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
            xc = (pa[0].x + pa[2].x) / 2 - T.cx; yc = (pa[0].y + pa[2].y) / 2
            if door_w > 0 and abs(xc) < door_w / 2 and yc < door_h:
                continue
            if sign > 0:
                pa = pa[::-1]
            MA.face(CV, [B(p) for p in pa], [(p.x / 8.0, p.y / 8.0) for p in pa])
    return ze


def tube(MA, mat, pts, r, seg=8, caps=False):
    """점 목록(Roblox 로컬)을 따라 관."""
    pts = [Vector(p) for p in pts]
    rings = []
    prev_u = None
    for k, p in enumerate(pts):
        t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        if prev_u is None:
            a = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            u = t.cross(a).normalized()
        else:
            u = (prev_u - t * prev_u.dot(t)).normalized()
        v = t.cross(u); prev_u = u
        rings.append([p + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)])
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            MA.face(mat, [B(rings[k][i]), B(rings[k + 1][i]), B(rings[k + 1][j]), B(rings[k][j])])
    if caps:
        MA.face(mat, [B(p) for p in rings[0]])
        MA.face(mat, [B(p) for p in rings[-1][::-1]])


def rib(T, MA, z, deform=True):
    pts = []
    rr = R - RIB_IN
    pts.append(Vector((T.cx - rr, 0.0, z)))
    for i in range(0, 25):
        th = math.pi - math.pi * i / 24
        pts.append(Vector((T.cx + rr * math.cos(th), H0 + rr * math.sin(th), z)))
    pts.append(Vector((T.cx + rr, 0.0, z)))
    # 다리를 세로로 잘게
    full = [pts[0], Vector((T.cx - rr, 1.5, z))] + pts[1:-1] + [Vector((T.cx + rr, 1.5, z)), pts[-1]]
    if deform:
        full = [T.deform(p) for p in full]
    tube(MA, "Frame", full, RIB_R, 8, caps=False)
    # 받침판 (땅에 0.03 묻힘)
    for sx in (-1, 1):
        p = T.deform(Vector((T.cx + sx * rr, 0.0, z))) if deform else Vector((T.cx + sx * rr, 0.0, z))
        box(MA, "Frame", p + Vector((0, 0.03, 0)), (0.9, 0.12, 0.9))


def box(MA, mat, c, s, rot=0.0):
    """Roblox 로컬 상자 (y 축 회전 rot 라디안)."""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    cr, sr = math.cos(rot), math.sin(rot)
    def P(i, j, k):
        x = hx if i else -hx; z = hz if k else -hz
        return B(Vector((c[0] + x * cr + z * sr, c[1] + (hy if j else -hy), c[2] - x * sr + z * cr)))
    F = [((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
         ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
         ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
    for f in F:
        MA.face(mat, [P(*v) for v in f][::-1])


def cross_decal(T, MA, s0, z0, size=6.0, n=8):
    for i in range(n):
        for j in range(n):
            def pt(a, b):
                s = s0 + (a / n - 0.5) * size; z = z0 + (b / n - 0.5) * size
                return T.surf(s, z, 0.2), (b / n, a / n)
            q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
            MA.face("Cross", [B(p) for p, _ in q], [uv for _, uv in q])


def flap(T, MA, ts, tz, L, W, ang, n=6):
    """찢어진 구멍 위쪽 가장자리에 매달려 안쪽 아래로 늘어진 천 조각."""
    rng = T.rng
    hinge_s = ts + W * 0.42
    m = 5
    for i in range(n):
        for j in range(m):
            def pt(a, b):
                z = tz + (a / n - 0.5) * L * 0.75
                top = T.surf(hinge_s, z, -0.06)
                drop = (b / m) * W * 0.85 * (0.75 + 0.25 * math.sin(a * 1.3 + tz))
                return top + Vector((0.12 * math.sin(b * 2.0 + a) , -drop, 0.1 * math.sin(a * 0.9 + b))), (z / 8.0, (hinge_s - drop) / 8.0)
            q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
            MA.face(CV, [B(p) for p, _ in q], [uv for _, uv in q])


def guy_ropes(T, MA, side, z_list):
    for z in z_list:
        top = T.surf(S_WALL if side < 0 else S_TOT - S_WALL, z, 0.05)
        stake = Vector((T.cx + side * (R + 3.4), 0.0, z))
        sag = [top.lerp(stake, t) + Vector((0, -0.12 * math.sin(math.pi * t), 0)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        sag[-1] = stake + Vector((0, 0.55, 0))
        tube(MA, "Rope", sag, 0.05, 4)
        box(MA, "Frame", stake + Vector((0, 0.25, 0)), (0.18, 0.7, 0.18), 0.3)


def roll(MA, x0, x1, y, z, r=0.38):
    """문 위에 말아 올린 천 (x 방향)."""
    tube(MA, CV, [Vector((x0, y, z)), Vector((x1, y, z))], r, 10, caps=True)


def lamp(MA, x, z):
    """뼈대 꼭대기에 매단 작업등 (줄 위 끝은 뼈대 안)."""
    tube(MA, "dark", [Vector((x, H0 + R - RIB_IN, z)), Vector((x, 12.9, z))], 0.04, 4)
    tube(MA, "metal", [Vector((x, 13.0, z)), Vector((x, 12.3, z))], 0.55, 10, caps=True)
    tube(MA, "glass", [Vector((x, 12.31, z)), Vector((x, 12.22, z))], 0.42, 10, caps=True)


# ---------------- 소품 ----------------
COLS = []     # (월드 중심 x, y, z, 크기 x, y, z) 충돌 상자


def tf(x, z, yaw=0.0, y=0.0):
    """소품 로컬 (x 앞, y 왼쪽, z 위) → Blender. yaw = Roblox 기준 앞방향 각 (0 = +x 동쪽, 90 = −z 북쪽)."""
    return Matrix.Translation(B((x, y, z))) @ Matrix.Rotation(math.radians(180.0 + yaw), 4, 'Z')


def col_box(x, z, sx, sz, h, y=0.0):
    COLS.append((ORIGIN[0] + x, ORIGIN[1] + y + h / 2, ORIGIN[2] + z, sx, h, sz))


def cot(A, M, rng, blanket=True, tipped=False):
    """접이식 야전침대 6.6 × 2.6 × 1.8: 나무 다리 X 자 + 천."""
    L, Wd, H = 6.6, 2.6, 1.8
    for sy in (-1, 1):
        A.box("wood", M, (0, sy * 1.2, H - 0.12), (L, 0.16, 0.16))                    # 긴 장대
    for x in (-2.9, 0.0, 2.9):                                                          # X 다리
        for sgn in (-1, 1):
            Mx = M @ Matrix.Translation((x, 0, H / 2 - 0.02)) @ Matrix.Rotation(sgn * math.radians(34), 4, 'X')
            A.box("wood", Mx, (0, 0, 0), (0.12, 0.12, H / math.cos(math.radians(34)) - 0.05))
    A.grid("cot", lambda u, v: M @ Vector((-L / 2 + 0.1 + u * (L - 0.2), -1.12 + v * 2.24, H - 0.02 - 0.18 * math.sin(math.pi * v) * math.sin(math.pi * u) ** 0.5)), 6, 4)
    if blanket:
        ph = rng.uniform(0, 6.28)
        A.grid("sheet", lambda u, v: M @ Vector((-1.6 + u * 4.4, -1.02 + v * 2.04,
               H + 0.1 + 0.1 * (1 + math.sin(u * 7 + ph) * math.sin(v * 5)) - 0.12 * math.sin(math.pi * v) * math.sin(math.pi * u))), 7, 5)
    return (L, Wd, H)


def stretcher(A, M, rng):
    for sy in (-1, 1):
        A.cyl("wood", M, (-3.6, sy * 1.0, 0.18), (3.6, sy * 1.0, 0.18), 0.12, 6)
    A.grid("cot", lambda u, v: M @ Vector((-2.8 + u * 5.6, -0.92 + v * 1.84, 0.18 - 0.1 * math.sin(math.pi * v))), 5, 3)
    return (7.2, 2.2, 0.35)


def surg_table(A, M, rng):
    A.box("metal", M, (0, 0, 0.08), (2.6, 1.8, 0.16))
    A.cyl("metal", M, (0, 0, 0.1), (0, 0, 2.6), 0.35, 8)
    A.box("metal", M, (0, 0, 2.7), (6.8, 2.2, 0.25))
    A.box("fabric", M, (0, 0, 2.98), (6.6, 2.0, 0.32))
    return (6.8, 2.2, 3.2)


def lamp_stand(A, M, rng):
    for i in range(3):
        a = 2 * math.pi * i / 3
        A.box("metal", M @ Matrix.Rotation(a, 4, 'Z'), (0.55, 0, 0.06), (1.1, 0.12, 0.1))
    A.cyl("metal", M, (0, 0, 0.08), (0, 0, 5.6), 0.07, 5)
    Mh = M @ Matrix.Translation((0.2, 0, 5.6)) @ Matrix.Rotation(math.radians(35), 4, 'Y')
    A.cyl("metal", Mh, (0, 0, 0), (0, 0, -0.7), 0.5, 10)
    A.cyl("glass", Mh, (0, 0, -0.68), (0, 0, -0.75), 0.42, 10)
    return (1.4, 1.4, 6.0)


def ammo_crate(A, M, rng, cross=True):
    """올리브색 군용 의약품 상자 (뚜껑·손잡이)."""
    L, Wd, H = rng.uniform(2.6, 3.0), rng.uniform(1.4, 1.7), rng.uniform(1.1, 1.5)
    A.box("olive", M, (0, 0, H / 2 - 0.03), (L, Wd, H), bottom=False)
    A.box("olive", M, (0, 0, H + 0.02), (L + 0.08, Wd + 0.08, 0.14))
    for sx in (-1, 1):
        A.box("metal", M, (sx * (L / 2 + 0.06), 0, H * 0.65), (0.08, 0.6, 0.1))
    if cross:
        A.box("red", M, (0, 0, H + 0.11), (0.8, 0.24, 0.1))
        A.box("red", M, (0, 0, H + 0.13), (0.24, 0.8, 0.1))
    return (L, Wd, H + 0.2)


def generator(A, M, rng):
    A.box("olive", M, (0, 0, 1.6), (4.2, 2.6, 2.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * 2.25, sy * 1.45, 1.5), (0.16, 0.16, 3.0), bottom=False)
        A.box("metal", M, (sx * 2.25, 0, 2.92), (0.12, 2.9, 0.12))
        A.box("metal", M, (sx * 1.6, 0, 0.1), (0.25, 3.2, 0.2), bottom=False)
    A.box("metal", M, (0, 0, 2.92), (4.5, 0.12, 0.12))
    A.cyl("dark", M, (1.4, 0.6, 2.6), (1.4, 0.6, 4.0), 0.18, 6)
    A.box("dark", M, (-2.13, 0, 1.6), (0.12, 1.6, 1.0))
    A.box("dark", M, (0, 0, 0.42), (3.8, 2.3, 0.4), bottom=False)
    return (4.7, 3.1, 4.0)


def ibc_tank(A, M, rng):
    A.box("tank", M, (0, 0, 2.45), (3.7, 3.7, 3.7))
    A.box("dark", M, (0, 0, 0.35), (4.0, 4.0, 0.7), bottom=False)
    for sx in (-1, 1):                                                    # 모서리 기둥
        for sy in (-1, 1):
            A.box("metal", M, (sx * 1.92, sy * 1.92, 2.45), (0.1, 0.1, 3.8))
    for t in (-1.0, 0.0, 1.0):                                            # 면마다 세로 살 3
        for sy in (-1, 1):
            A.box("metal", M, (t, sy * 1.92, 2.45), (0.08, 0.08, 3.76))
            A.box("metal", M, (sy * 1.92, t, 2.45), (0.08, 0.08, 3.76))
    for z in (1.0, 2.45, 3.9):                                            # 가로 띠 (x 띠가 바깥으로 0.01)
        for sy in (-1, 1):
            A.box("metal", M, (0, sy * 1.93, z), (3.8, 0.07, 0.07))
            A.box("metal", M, (sy * 1.91, 0, z + 0.09), (0.07, 3.8, 0.07))
    A.cyl("dark", M, (0, 0, 4.25), (0, 0, 4.55), 0.45, 8)
    A.cyl("dark", M, (1.8, 0, 0.95), (2.3, 0, 0.95), 0.2, 6)
    return (4.0, 4.0, 4.6)


def jerrycans(A, M, rng):
    for i in range(rng.randint(2, 4)):
        Mi = M @ Matrix.Translation((i * 0.95 - 1.2, rng.uniform(-0.2, 0.2), 0)) @ Matrix.Rotation(math.radians(rng.uniform(-8, 8)), 4, 'Z')
        A.box("olive", Mi, (0, 0, 0.95), (0.7, 1.4, 1.9), bottom=False)
        A.box("dark", Mi, (0, -0.35, 2.0), (0.3, 0.3, 0.25))
    return (3.6, 1.6, 2.2)


def sandbags(A, M, rng, L, rows=3):
    """모래주머니 줄 (불룩한 베개 모양, 위 줄은 반 칸 엇갈림)."""
    for r in range(rows):
        n = int(L / 2.0) - (r % 2)
        for i in range(n):
            x = -L / 2 + 1.0 + i * 2.0 + (1.0 if r % 2 else 0.0) + rng.uniform(-0.08, 0.08)
            Mi = M @ Matrix.Translation((x, rng.uniform(-0.06, 0.06), 0.38 + r * 0.72)) @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, 'Z')
            def bag(u, v, Mi=Mi):
                a = u * 2 * math.pi; b = (v - 0.5) * math.pi
                return Mi @ Vector((0.98 * math.copysign(abs(math.cos(b)) ** 0.35, math.cos(b)) * math.copysign(abs(math.cos(a)) ** 0.4, math.cos(a)),
                                    0.72 * math.copysign(abs(math.cos(b)) ** 0.35, math.cos(b)) * math.copysign(abs(math.sin(a)) ** 0.4, math.sin(a)),
                                    0.4 * math.copysign(abs(math.sin(b)) ** 0.6, math.sin(b))))
            A.grid("sand", bag, 10, 5)
    return (L, 1.5, rows * 0.72 + 0.1)


def cable(MA, pts):
    tube(MA, "dark", [Vector(p) for p in pts], 0.09, 5)


def place(A, fn, x, z, yaw=0.0, y=0.0, sink=0.03, collide=True, h_scale=0.92, **kw):
    M = tf(x, z, yaw, y - sink)
    L, Wd, H = fn(A, M, A.rng, **kw)
    if collide:
        a = math.radians(yaw)
        sx = abs(L * math.cos(a)) + abs(Wd * math.sin(a)); sz = abs(L * math.sin(a)) + abs(Wd * math.cos(a))
        col_box(x, z, sx, sz, H * h_scale, y)
    return (L, Wd, H)


# ---------------- 만들기 ----------------
A_POCKETS = [(17.0, -13.75, 0.75, 2.2), (27.5, 2.75, 0.6, 2.0), (21.0, 19.25, 0.9, 2.4), (12.0, 8.25, 0.4, 1.8)]
A_TEARS = [(14.5, -19.0, 4.2, 1.6, 0.5), (28.5, 13.5, 3.2, 1.2, -0.3), (22.5, -2.5, 2.4, 0.9, 1.2), (2.2, 21.0, 2.4, 1.0, 0.9)]
B_TEARS = [(29.0, -21.0, 2.6, 1.0, 0.4), (16.0, 10.5, 5.0, 2.0, 0.2), (26.0, 13.0, 4.0, 1.6, -0.6)]


def build_medtent(seed=12):
    global COLS, CV
    COLS = []
    col = bpy.data.collections.get("MedTent")
    if col is None:
        col = bpy.data.collections.new("MedTent"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    MA = MAcc()
    A = Acc(); A.rng = random.Random(seed)
    ta = Tent(AX, seed + 1, pockets=A_POCKETS, tears=A_TEARS)
    tb = Tent(BX, seed + 2, pockets=[(15.0, -19.25, 0.35, 2.0)], tears=B_TEARS, collapse=True)

    # --- 천막 A ---
    CV = "Canvas_A"
    canvas_shell(ta, MA, Z0 - ZE, Z1 + ZE, door_side=+1)
    for z in RIBS:
        rib(ta, MA, z, deform=False)
    end_wall(ta, MA, Z0, -1, 8.0, 8.0)
    end_wall(ta, MA, Z1, +1, 10.0, 8.0)
    for (ts, tz, L, W, ang) in A_TEARS[:3]:
        flap(ta, MA, ts, tz, L, W, ang)
    roll(MA, AX - 4.4, AX + 4.4, 8.45, Z0 - ZE - 0.45)                         # 북문 말아 올린 천
    roll(MA, AX - 5.4, AX + 5.4, 8.45, Z1 + ZE + 0.45)                         # 남문
    # 통로 문 위 말아 올린 천 (동쪽 옆, s = S_TOT − DOOR_S 자리 바깥)
    p0 = ta.surf(S_TOT - DOOR_S, DOOR_SIDE[0], 0.8); p1 = ta.surf(S_TOT - DOOR_S, DOOR_SIDE[1], 0.8)
    tube(MA, CV, [p0, p1], 0.38, 10, caps=True)
    cross_decal(ta, MA, S_WALL + S_ARC * 0.78, -16.5, 6.0)                      # 동쪽 지붕
    cross_decal(ta, MA, S_WALL + S_ARC * 0.22, 13.75, 6.0)                      # 서쪽 지붕
    for z in (-16.5, -5.5, 5.5, 16.5):
        lamp(MA, AX, z)
    guy_ropes(ta, MA, -1, [z for z in RIBS[1:-1]])
    guy_ropes(ta, MA, +1, [z for z in RIBS[1:-1] if not (DOOR_SIDE[0] - 1 < z < DOOR_SIDE[1] + 1)])

    # --- 천막 B --- 서 있는 북쪽 + 무너진 남쪽 (같은 표면에 변형)
    CV = "Canvas_B"
    canvas_shell(tb, MA, Z0 - ZE, Z1 + ZE, door_side=-1)
    for z in RIBS:
        if z <= 6.0:
            rib(tb, MA, z, deform=True)
    end_wall(tb, MA, Z0, -1, 8.0, 8.0)
    roll(MA, BX - 4.4, BX + 4.4, 8.45, Z0 - ZE - 0.45)
    p0 = tb.surf(DOOR_S, DOOR_SIDE[0], 0.8); p1 = tb.surf(DOOR_S, DOOR_SIDE[1], 0.8)
    tube(MA, CV, [p0, p1], 0.38, 10, caps=True)
    cross_decal(tb, MA, S_WALL + S_ARC * 0.78, -16.5, 6.0)
    for z in (-16.5, -5.5):
        lamp(MA, BX, z)
    guy_ropes(tb, MA, +1, [z for z in RIBS[1:] if z < 6.0])
    guy_ropes(tb, MA, -1, [z for z in RIBS[1:] if z < DOOR_SIDE[0] - 1])
    # 남쪽 끝벽: 무너져 땅 위에 엎어진 천 (끝 뼈대 바깥, 낮게 접힘)
    for i in range(10):
        for j in range(4):
            def ep(a, b):
                x = BX - 13.5 + a * 2.7
                z = Z1 + ZE + 0.2 + b * 0.9
                y = YB + 0.06 + 0.22 * (1 + math.sin(x * 1.1 + z * 2.0)) * (1 - b / 4)
                return Vector((x, y, z)), (x / 8.0, z / 8.0)
            q = [ep(i, j), ep(i, j + 1), ep(i + 1, j + 1), ep(i + 1, j)]
            MA.face(CV, [B(p) for p, _ in q][::-1], [uv for _, uv in q][::-1])
    # 꺾여 땅에 떨어진 뼈대 토막 (무너진 천 바깥 동쪽, 진입로 전)
    rng = random.Random(seed + 5)
    for k, (x, z) in enumerate(((BX + 15.9, 16.0), (BX + 16.4, 21.0), (BX + 15.8, 25.0))):
        d = Vector((0, 0, 1 if k % 2 == 0 else -1))
        pA = Vector((x, 0.12, z))
        tube(MA, "Frame", [pA - d * 2.0, pA, pA + d * 1.6 + Vector((0, 0.5, 0)), pA + d * 2.4 + Vector((0, 1.5, 0))], RIB_R, 8, caps=True)

    # --- 통로 덮개 (기둥 4 + 처진 방수포) ---
    CV = "Canvas_P"
    for x in (-6.2, 6.2):
        for z in (-7.0, 6.0):
            tube(MA, "Frame", [Vector((x, 0.0, z)), Vector((x, 9.9, z))], 0.16, 8, caps=True)
            box(MA, "Frame", Vector((x, 0.03, z)), (0.8, 0.12, 0.8))
    def tarp(u, v):
        x = -6.6 + u * 13.2; z = -7.4 + v * 13.8
        yy = 10.12 + 0.03 * u - 1.1 * math.sin(math.pi * u) * math.sin(math.pi * v) + 0.06 * math.sin(u * 13 + v * 4)
        return Vector((x, yy, z)), (z / 8.0, x / 8.0)
    n1, n2 = 14, 14
    for i in range(n1):
        for j in range(n2):
            q = [tarp(i / n1, j / n2), tarp(i / n1, (j + 1) / n2), tarp((i + 1) / n1, (j + 1) / n2), tarp((i + 1) / n1, j / n2)]
            MA.face(CV, [B(p) for p, _ in q], [uv for _, uv in q])

    # --- 안 소품: 천막 A (가운데 v 비움: 침대는 벽쪽 x = cx ± 8.6) ---
    for k, z in enumerate((-16.4, -9.2, -2.0, 5.2, 12.4, 19.6)):
        place(A, cot, AX - 8.6, z, 90 + A.rng.uniform(-4, 4), blanket=A.rng.random() < 0.6)
        if k in (0, 3):
            place(A, iv_stand, AX - 5.8, z - 2.4, A.rng.uniform(0, 360), collide=False)
    for k, z in enumerate((-16.4, 12.4, 19.6)):
        place(A, cot, AX + 8.6, z, 90 + A.rng.uniform(-4, 4), blanket=A.rng.random() < 0.5)
        if k == 1:
            place(A, iv_stand, AX + 5.8, z - 2.4, A.rng.uniform(0, 360), collide=False)
    place(A, screen, AX - 5.6, -5.6, 0, collide=False)
    place(A, screen, AX + 5.8, 16.0, 180, collide=False)
    place(A, shelf, AX - 7.4, Z0 + 1.6, 0, L=5.0)
    place(A, ammo_crate, AX + 5.6, Z0 + 1.6, A.rng.uniform(-3, 3))
    place(A, ammo_crate, AX + 8.4, -21.6, 90)
    place(A, cart, AX + 8.6, -9.0, 90)
    place(A, wheelchair, AX + 8.0, 24.6, 200)
    # --- 천막 B (북쪽) ---
    place(A, cot, BX + 8.6, -16.4, 91, blanket=True)
    place(A, cot, BX - 8.6, -16.4, 92, blanket=False)
    place(A, surg_table, BX + 8.4, -6.5, 90)
    place(A, lamp_stand, BX + 6.0, -2.2, 210, collide=False)
    place(A, cart, BX + 8.6, 1.4, 90)
    place(A, shelf, BX + 6.6, Z0 + 1.6, 0, L=4.0)
    place(A, ammo_crate, BX - 6.4, Z0 + 1.6, 0)
    place(A, ammo_crate, BX - 8.8, -9.2, 90)
    place(A, iv_stand, BX + 7.4, -11.0, 40, collide=False)
    # --- 바깥 ---
    place(A, generator, 0.0, -17.0, 90)
    place(A, ibc_tank, 0.0, -23.8, 0)
    place(A, jerrycans, 2.0, -12.6, 90)
    place(A, stretcher, 0.4, 15.0, 80, collide=False)
    place(A, stretcher, -0.2, 15.6, 95, y=0.36, collide=False)
    col_box(0.1, 15.3, 3.0, 7.6, 0.7)
    place(A, sandbags, -28.2, 30.4, 0, L=6.4)
    place(A, sandbags, -9.6, 30.4, 0, L=6.4)
    place(A, ammo_crate, -1.8, 21.6, 30)
    # 전선: 발전기 → 두 천막 (땅 위)
    cable(MA, [(-1.6, 0.1, -17.6), (-4.0, 0.1, -16.0), (-6.0, 0.1, -10.0), (-6.6, 0.1, -6.0), (-9.0, 0.1, -4.0)])
    cable(MA, [(1.6, 0.1, -17.6), (4.0, 0.1, -15.5), (6.0, 0.1, -10.0), (6.6, 0.1, -6.0), (9.0, 0.1, -4.0)])
    acc_to_mesh(A, MA)
    res = MA.finish(col)
    tot = sum(t for _, t in res)
    return "tris %d | %s | colliders %d" % (tot, ", ".join("%s %d" % r for r in res), len(COLS))


def medtent_cols_line():
    return ";".join("%g,%g,%g,%g,%g,%g" % tuple(round(v, 3) for v in c) for c in COLS)


def medtent_overlap(skip=("_IvyLeaves", "_IvyStems", "_Moss")):
    """객체 쌍 BVH 겹침 수 (천 ↔ 뼈대·소품 등)."""
    obs = [o for o in bpy.data.collections["MedTent"].objects if o.type == 'MESH' and not o.name.endswith(skip)]
    trees = {}
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        trees[o.name] = BVHTree.FromBMesh(bm); bm.free()
    out = []
    for i in range(len(obs)):
        for j in range(i + 1, len(obs)):
            n = len(trees[obs[i].name].overlap(trees[obs[j].name]))
            if n:
                out.append("%s~%s %d" % (obs[i].name[8:], obs[j].name[8:], n))
    return out


def grow_medtent(seed=81):
    col = bpy.data.collections["MedTent"]
    g = Grower("MedTent", col, seed)
    a = g.ivy_walls(10, (3, 8))
    b = g.moss_tops(12, (0.8, 2.0), zmin=0.5)
    rep = g.finish()
    return "walls %d moss %d | %s" % (a, b, rep)


def overlap_where(a, b, n=40):
    """두 객체 겹치는 삼각형 자리 (Roblox 로컬 x, y, z 반올림 → 개수)."""
    def tri(o):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table()
        return bm, BVHTree.FromBMesh(bm)
    A_, ta = tri(bpy.data.objects["MedTent_" + a]); B_, tb = tri(bpy.data.objects["MedTent_" + b])
    pts = {}
    for i, j in ta.overlap(tb):
        c = A_.faces[i].calc_center_median()
        k = (round(-c.x), round(c.z, 1), round(c.y))
        pts[k] = pts.get(k, 0) + 1
    return "%s~%s %s" % (a, b, sorted(pts.items())[:n])


def medtent_env():
    """다른 스크립트 함께 불러오기 (Blender 호출마다 이름 공간이 새로 생김)."""
    g = globals()
    for p in ("hospital_props.py", "map_overgrowth.py", "coplanar_check.py"):
        exec(open(r"D:\god\scripts\\" + p, encoding="utf-8").read(), g)


def grow_medtent2(seed=81, count=9):
    """덩굴만 (이끼는 천막 천 위에 어울리지 않아 뺌). 다른 메시를 뚫는 잎·줄기 면은 지움."""
    col = bpy.data.collections["MedTent"]
    g = Grower("MedTent", col, seed)
    a = g.ivy_walls(count, (3, 7))
    rep = g.finish()
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut = []
    for suf in ("_IvyLeaves", "_IvyStems"):
        ob = bpy.data.objects.get("MedTent" + suf)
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
        cut.append("%s -%d" % (suf, len(bad)))
    return "walls %d | %s | cut %s" % (a, rep, ", ".join(cut))


def export_medtent(path=r"D:\god\exports\MedTent.fbx", centers=r"D:\god\exports\MedTent_centers.json"):
    """FBX + 객체별 경계 중심 (Roblox 로컬, 원점 ORIGIN 기준) + 충돌 상자 (exports/MedTent_cols.txt)."""
    import json
    objs = [o for o in bpy.data.collections["MedTent"].objects if o.type == 'MESH']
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
    open(r"D:\god\exports\MedTent_cols.txt", "w").write(medtent_cols_line())
    return "%s, %d objects" % (path, len(objs))
