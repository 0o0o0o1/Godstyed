# 병원 본관 격자 밖 부재: 잔해 더미(바깥 경사로·2층 안), 떨어진 바닥판, 철근 (Blender, exec → build_detail())
# hospital_main_build.py 를 먼저 exec 해서 build_hospital() 한 뒤 실행. 설계 좌표(lx, ly, lz) → _to_blender.
# 규칙: 격자 면과 같은 평면에 붙는 면을 만들지 않는다(잔해 바닥은 열어 두고 바닥보다 조금 아래로, 판은 기울여서).
#       잔해가 벽·판을 비스듬히 파고드는 건 자연스러운 모습이라 허용 (깜빡임 없음). coplanar_check 로 0 확인.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

DETAIL_RAMPS = []      # 걷는 충돌 판 (Roblox 로컬: 시작 xyz, 끝 xyz, 폭)
DETAIL_BOXES = []      # 충돌 상자 (Roblox 로컬 중심 xyz, 크기 xyz)


def _rl(p):           # 설계 → Roblox 로컬
    return (p[0] - 130.0, p[1], 65.0 - p[2])


class Mesh:
    def __init__(self, name, mat, uvs):
        self.name, self.mat, self.s = name, mat, uvs
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap")

    def face(self, pts):
        vs = [self.bm.verts.new(_to_blender(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.normal_update(); n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co
            u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
            lp[self.uv].uv = (u / self.s, v / self.s)
        return f

    def finish(self, col, rgb):
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        ob = bpy.data.objects.new(self.name, me); col.objects.link(ob)
        m = bpy.data.materials.get("M_" + self.mat) or bpy.data.materials.new("M_" + self.mat)
        m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1); ob.data.materials.append(m)
        return ob


def _heightfield(M, x0, x1, z0, z1, step, hfun, y_base, skirt=0.25):
    """위를 보는 높이장 (바닥 열림). 가장자리는 y_base - skirt 까지 내려 틈이 안 보이게."""
    nx = max(2, int(round((x1 - x0) / step))); nz = max(2, int(round((z1 - z0) / step)))
    P = {}
    for i in range(nx + 1):
        for k in range(nz + 1):
            x = x0 + (x1 - x0) * i / nx; z = z0 + (z1 - z0) * k / nz
            edge = i in (0, nx) or k in (0, nz)
            h = hfun(x, z)
            P[i, k] = (x, (y_base - skirt) if (edge and h < 0.6) else y_base + h, z)
    for i in range(nx):
        for k in range(nz):
            a, b, c, d = P[i, k], P[i + 1, k], P[i + 1, k + 1], P[i, k + 1]
            # 위(+y)를 보게: 설계 좌표에서 (x,z) 시계 방향 확인은 _to_blender 뒤 법선으로
            f = M.face([a, d, c, b])
            if f.normal.z < 0:
                f.normal_flip()


def _chunk(M, c, size, rot, rng):
    """깨진 콘크리트 덩어리: 모서리를 조금씩 흔든 상자."""
    sx, sy, sz = size
    R = Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z')
    corners = []
    for dx in (-1, 1):
        for dy in (-1, 1):
            for dz in (-1, 1):
                j = Vector((dx * sx / 2 * rng.uniform(0.75, 1.0), dy * sy / 2 * rng.uniform(0.7, 1.0), dz * sz / 2 * rng.uniform(0.75, 1.0)))
                corners.append(Vector(c) + R @ j)
    idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    cen = sum(corners, Vector()) / 8
    for q in idx:
        pts = [tuple(corners[i]) for i in q]
        f = M.face(pts)
        fc = f.calc_center_median()
        if (fc - _to_blender(tuple(cen))).dot(f.normal) < 0:
            f.normal_flip()


def _slab_piece(M, p0, p1, width, thick, rng, ragged=True):
    """p0→p1 로 기운 판 (위 면 기준), 폭 방향은 설계 z. 끝 가장자리는 들쭉날쭉."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0); L = d.length; d.normalize()
    side = Vector((0, 0, 1)); up = side.cross(d).normalized()
    if up.y < 0:
        up = -up
    n = 6
    top, bot = [], []
    for e in (0, 1):
        for i in range(n + 1):
            s = -width / 2 + width * i / n
            along = 0.0 if e == 0 else L
            if ragged and e == 1:
                along -= rng.uniform(0, 2.5)
            p = p0 + d * along + side * s
            top.append(p); bot.append(p - up * thick)
    # 위·아래 면 (띠 사각형)
    for i in range(n):
        a, b, c, dd = top[i], top[i + 1], top[n + 1 + i + 1], top[n + 1 + i]
        f = M.face([tuple(a), tuple(b), tuple(c), tuple(dd)])
        if f.normal.dot(_to_blender(tuple(up)) - _to_blender((0, 0, 0))) < 0:
            f.normal_flip()
        a, b, c, dd = bot[i], bot[i + 1], bot[n + 1 + i + 1], bot[n + 1 + i]
        f = M.face([tuple(a), tuple(b), tuple(c), tuple(dd)])
        if f.normal.dot(_to_blender(tuple(up)) - _to_blender((0, 0, 0))) > 0:
            f.normal_flip()
    # 옆면 둘레
    ring = list(range(n + 1)) + [n + 1 + i for i in range(n, -1, -1)]
    cen = (p0 + p1) / 2 - up * thick / 2
    for j in range(len(ring)):
        i0, i1 = ring[j], ring[(j + 1) % len(ring)]
        f = M.face([tuple(top[i0]), tuple(top[i1]), tuple(bot[i1]), tuple(bot[i0])])
        if (f.calc_center_median() - _to_blender(tuple(cen))).dot(f.normal) < 0:
            f.normal_flip()


def _bar(M, pts, r=0.12):
    """철근: 점 목록을 잇는 4각 관 (끝은 열림 — 판 속에서 시작)."""
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        u = d.cross(a).normalized(); v = d.cross(u)
        rings.append([p + (u * math.cos(t) + v * math.sin(t)) * r for t in (0, math.pi / 2, math.pi, 1.5 * math.pi)])
    for i in range(len(rings) - 1):
        for k in range(4):
            a, b = rings[i][k], rings[i][(k + 1) % 4]
            c, d = rings[i + 1][(k + 1) % 4], rings[i + 1][k]
            f = M.face([tuple(a), tuple(b), tuple(c), tuple(d)])
            mid = (Vector(pts[i]) + Vector(pts[i + 1])) / 2
            if (f.calc_center_median() - _to_blender(tuple(mid))).dot(f.normal) < 0:
                f.normal_flip()
    # 끝 마개 (바깥 끝)
    end = rings[-1]
    f = M.face([tuple(p) for p in end])
    if (f.calc_center_median() - _to_blender(tuple(pts[-2]))).dot(f.normal) < 0:
        f.normal_flip()


def _shell_tree(col):
    verts, polys = [], []
    for ob in col.objects:
        if ob.type != 'MESH' or ob.name.startswith(("HospitalMain_Rubble", "HospitalMain_Rebar")) or ob.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss")):
            continue
        base = len(verts); mw = ob.matrix_world
        verts += [(mw @ v.co).copy() for v in ob.data.vertices]
        polys += [[base + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(verts, polys)


def _edge(tree, origin, direction):
    """설계 좌표 origin 에서 direction 으로 쏴서 처음 맞는 면까지의 설계 좌표."""
    o = _to_blender(origin); d = _to_blender(direction) - _to_blender((0, 0, 0))
    hit = tree.ray_cast(o, d.normalized(), 500.0)
    if hit[0] is None:
        return None
    b = hit[0]
    return (130.0 - b.x, b.z, 65.0 - b.y)


def build_detail(seed=5):
    rng = random.Random(seed)
    DETAIL_RAMPS.clear(); DETAIL_BOXES.clear()
    col = bpy.data.collections["HospitalMain"]
    for o in list(col.objects):
        if o.name.startswith(("HospitalMain_Rubble", "HospitalMain_Rebar")):
            bpy.data.objects.remove(o, do_unlink=True)
    tree = _shell_tree(col)
    RB = Mesh("HospitalMain_Rubble", "HM_ext", 9.0)
    RE = Mesh("HospitalMain_Rebar", "HM_rebar", 4.0)
    # ---- 1) 바깥 잔해 경사로: 동쪽 벽(lx 260) → lx 296, lz 8..42, 땅 → 2층 바닥(17) ----
    def h_out(x, z):
        u = (x - 259.8) / (296.0 - 259.8)
        base = 17.15 * max(0.0, 1 - u) ** 1.08
        e = min(z - 8.0, 42.0 - z)
        taper = max(0.0, min(1.0, e / 5.0)) ** 0.7
        nz = noise.noise(Vector((x * 0.22, z * 0.22, 1.7))) * (0.25 if u < 0.12 else 1.1)
        return max(0.0, base * taper + nz * taper)
    _heightfield(RB, 259.8, 296.0, 8.0, 42.0, 1.5, h_out, 0.0, skirt=0.3)
    DETAIL_RAMPS.append((_rl((296.0, 0.4, 25.0)), _rl((259.0, 17.0, 25.0)), 24.0))
    # 경사로 위 덩어리 (위 6 스터드는 걷는 길이라 비움)
    for _ in range(26):
        x = rng.uniform(266, 294); z = rng.uniform(10, 40)
        y = h_out(x, z)
        s = rng.uniform(1.2, 3.6)
        _chunk(RB, (x, y + s * 0.18, z), (s, s * rng.uniform(0.4, 0.8), s * rng.uniform(0.6, 1.0)),
               (rng.uniform(-0.5, 0.5), rng.uniform(0, 6.3), rng.uniform(-0.5, 0.5)), rng)
    # ---- 2) 2층 안 잔해 (무너진 칸, 바닥 17) ----
    def h_in(x, z):
        ex = min(x - 197.5, 256.5 - x); ez = min(z - 3.5, 50.5 - z)
        taper = max(0.0, min(1.0, min(ex, ez) / 6.0))
        bump = 2.2 + 1.6 * noise.noise(Vector((x * 0.09, z * 0.09, 4.2))) + 0.6 * noise.noise(Vector((x * 0.35, z * 0.35, 9.1)))
        # 동쪽 입구(경사로 끝) 쪽은 낮게 — 걸어 들어갈 길
        if x > 244 and 10 < z < 40:
            bump *= 0.35
        return max(0.0, bump * taper)
    _heightfield(RB, 197.5, 256.5, 3.5, 50.5, 2.0, h_in, 17.0, skirt=0.2)
    for i in range(5):
        for k in range(4):
            x0 = 197.5 + 59.0 * i / 5; x1 = 197.5 + 59.0 * (i + 1) / 5
            z0 = 3.5 + 47.0 * k / 4; z1 = 3.5 + 47.0 * (k + 1) / 4
            h = min(h_in(x, z) for x in (x0, x1, (x0 + x1) / 2) for z in (z0, z1, (z0 + z1) / 2))
            if h > 0.8:
                c = _rl(((x0 + x1) / 2, 17.0 + h * 0.4, (z0 + z1) / 2))
                DETAIL_BOXES.append((c, (x1 - x0, h * 0.8, z1 - z0)))
    for _ in range(30):
        x = rng.uniform(200, 254); z = rng.uniform(6, 48)
        y = 17.0 + h_in(x, z); s = rng.uniform(1.0, 3.2)
        _chunk(RB, (x, y + s * 0.15, z), (s, s * rng.uniform(0.35, 0.7), s * rng.uniform(0.6, 1.0)),
               (rng.uniform(-0.6, 0.6), rng.uniform(0, 6.3), rng.uniform(-0.6, 0.6)), rng)
    # ---- 3) 떨어진 3층 바닥판: 3층 가장자리(lx 196, y 32.4)에서 2층 잔해 위로 기댐 → 3층으로 오르는 길 ----
    zc = 30.0
    for zt in (30.0, 28.0, 32.0, 26.0, 34.0, 24.0):
        e = _edge(tree, (230.0, 32.5, zt), (-1, 0, 0))
        if e and e[0] > 195.5:
            zc = zt; break
    ex = e[0] if e else 196.0
    p0 = (ex - 0.63, 32.57, zc + 0.13)      # 격자 평면(0.5 단위)과 안 겹치게 살짝 비킴
    p1 = (229.0, 17.0 + h_in(229.0, zc) + 0.2, zc + 0.13)
    _slab_piece(RB, p0, p1, 13.0, 1.0, rng)
    DETAIL_RAMPS.append((_rl(p1), _rl((ex - 1.0, 33.0, zc)), 12.0))
    # 떨어진 4층 판 조각 (잔해 위에 비스듬히, 걷지 않음)
    _slab_piece(RB, (238.0, 17.0 + h_in(238, 12) + 4.5, 12.0), (252.0, 17.0 + h_in(252, 12) + 0.3, 6.0), 9.0, 1.0, rng)
    # ---- 4) 철근: 깨진 바닥판 가장자리에서 튀어나옴 ----
    for y in (32.5, 48.5, 64.5):
        for _ in range(9):
            z = rng.uniform(4, 50)
            e = _edge(tree, (240.0, y, z), (-1, 0, 0))
            if e is None or e[0] < 186:
                continue
            p = Vector((e[0] - 0.8, y, z))                # 판 속(깨진 가장자리 안쪽)에서 시작
            L = rng.uniform(1.5, 4.0); droop = rng.uniform(0.3, 2.2)
            pts = [tuple(p), tuple(p + Vector((1.3, 0, 0))), tuple(p + Vector((1.3 + L * 0.5, -droop * 0.3, rng.uniform(-0.4, 0.4)))),
                   tuple(p + Vector((1.3 + L, -droop, rng.uniform(-0.8, 0.8))))]
            _bar(RE, pts)
        for _ in range(7):
            x = rng.uniform(198, 256)
            e = _edge(tree, (x, y, 20.0), (0, 0, 1))
            if e is None or e[2] > 60:
                continue
            p = Vector((x, y, e[2] + 0.8))
            L = rng.uniform(1.5, 3.5); droop = rng.uniform(0.3, 2.0)
            pts = [tuple(p), tuple(p + Vector((0, 0, -1.3))), tuple(p + Vector((rng.uniform(-0.4, 0.4), -droop * 0.3, -1.3 - L * 0.5))),
                   tuple(p + Vector((rng.uniform(-0.8, 0.8), -droop, -1.3 - L)))]
            _bar(RE, pts)
    a = RB.finish(col, (0.55, 0.55, 0.53)); b = RE.finish(col, (0.35, 0.2, 0.12))
    t = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return "rubble tris %d, rebar tris %d, ramps %d, boxes %d" % (t(a), t(b), len(DETAIL_RAMPS), len(DETAIL_BOXES))
