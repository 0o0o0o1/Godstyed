# 병원 본관 덩굴을 시청(CityHall) 덩굴 결로 다시 키움 (2026-12-09 사용자: "city hall 덩굴을 분석해서 그런 분위기가 100% 일치하도록")
# 시청 CH_IvyLeaves0~5 / CH_IvyStems / CH_Moss 분석 (Studio, 메시 크기 보정 후):
#   잎 = 같은 육각 카드·아틀라스(77669247244330). 삼각형 가운데 변 1.32 (Grower 기본 0.77 → 잎 크기 약 1.7배),
#   |노멀 y| 평균 0.53 (크게 위로 들려 하늘빛 → 밝은 초록), 줄기 마디 약 1.55.
#   잎 약 2.4만 장 / 건물 168×96 높이 72 (바깥벽 약 3.8만 ㎡) → 병원(260×130, 68) 은 약 3만 장.
#   뭉침: 6 스터드 칸당 평균 20 · 가운데 10 · 상위 10% 49 장 → 고르게가 아니라 큰 덩어리(벽 한쪽을 통째로, 모서리·기둥 감기),
#   층 띠·처마를 따라 가로로 걸친 줄에서 짧게 늘어짐, 바닥 가까이(2.5 아래) 14% = 벽 밑 덤불, 바닥 이끼 판 많음.
# 실행 (창 없는 Blender): hospital_main_build → build_hospital(11) → hospital_main_detail → build_detail(5) → map_overgrowth →
#   이 파일 exec → grow_hospital_ch(seed) → export_hospital_ivy(...)
# 기존 옥상 이끼 HospitalMain_A_Moss·C_Moss(이끼 아틀라스 UV)는 그대로 둠. 새 메시 = HospitalMain_I1..In_IvyLeaves/_IvyStems, HospitalMain_G_Moss(바닥).
import bpy, bmesh, math, random
from mathutils import Vector

CH_LEAF = dict(size=(1.5, 2.3), tilt=1.0, lift=1.6, stand=(0.4, 1.2))
CAP = 4400
LPS_SCALE = 0.7      # 줄 걸음당 잎 수 배율 (퍼진 범위는 두고 칸당 잎만 시청 수준으로)
W_, D_ = 260.0, 130.0
TRY = [0, 0]
# 건물마다 바뀌는 값 (configure 로 바꿈). 설계 좌표: lx 0..W 동쪽, ly 위(땅 0), lz 0..D 북쪽(남쪽 면 = lz 0).
CX, CZ, GY = 130.0, 65.0, 0.0        # Blender = (CX − lx, CZ − lz, GY + ly)
PFX = "HospitalMain"                 # 메시 이름 앞부분 (PFX_I1_IvyLeaves …, PFX_G_Moss)
COL = "HospitalMain"
RAY_OUT = 8.0                        # 벽 찾기: 바깥 몇 스터드에서 쏘는지 (들어간 면이 있는 건물은 크게)
DOOR_CHECK = False                   # True: 덤불·늘어짐을 벽이 깊이 들어간 곳(문·트인 곳) 앞에 안 둠
DOOR_TOL = 2.5                       # 문 판정: 벽 점이 설계 면 선에서 이만큼 넘게 들어가면 문·트인 곳
WALL_TOL = None                      # 숫자면 wall_hit 가 면 선에서 이보다 깊은 점(문 안·건물 안)을 버림 (들어간 면이 있는 맵 건물용)
TMP_GROUND = True                    # 임시 땅 판 (건물이 받침 위에 있으면 False — 받침 밖에 떠 버림)


def B(lx, ly, lz):                    # 설계 → Blender
    return Vector((CX - lx, CZ - lz, GY + ly))


def L(v):                             # Blender → 설계
    return (CX - v.x, v.z - GY, CZ - v.y)


# 문 앞(문 폭+2, 높이 14, 깊이 6) · 차양 판/보 · 차양 기둥 — 잎·줄기가 들어가면 안 되는 곳 (설계 좌표 상자)
NOGO = [(119, 141, -1, 14.5, -6, 1), (202, 218, -1, 14.5, -6, 1), (122, 134, -1, 14.5, 129, 136),
        (99, 227, 11.8, 16.8, -37, 0.5)]
for _x in (101.5, 132.5, 163.0, 194.0, 224.5):
    NOGO.append((_x - 1.8, _x + 1.8, -1, 17, -34.4 - 1.8, -34.4 + 1.8))
CANOPY_FLOOR = (99, 227, -40, 0.5)    # 차양 밑 땅 (lx0, lx1, lz0, lz1) — 덤불·이끼 안 둠 (진입로·구급차)


def nogo(v):
    x, y, z = L(v)
    return any(a <= x <= b and c <= y <= d and e <= z <= f for a, b, c, d, e, f in NOGO)


class Pool:
    """잎이 CAP 넘으면 다음 Grower(메시) 로. 이름 HospitalMain_I1.."""
    def __init__(self, col, seed):
        self.col, self.seed, self.gs = col, seed, []
        self.rng = random.Random(seed)
        self.new()

    def new(self):
        g = Grower("%s_I%d" % (PFX, len(self.gs) + 1), self.col, self.seed + 17 * len(self.gs))
        self.gs.append(g)
        return g

    @property
    def g(self):
        g = self.gs[-1]
        return g if g.nleaf < CAP else self.new()


def leaf_ch(g, c, n, size, up_bias=0.0):
    t, b, n = _frame(n)
    a = g.rng.uniform(0, 2 * math.pi)
    tl = g.rng.uniform(-CH_LEAF["tilt"], CH_LEAF["tilt"])
    rt = t * math.cos(a) + b * math.sin(a)
    rn = (n + rt * tl + Vector((0, 0, g.rng.uniform(0.0, CH_LEAF["lift"]) + up_bias))).normalized()
    rt = (rt - rn * rt.dot(rn)).normalized(); rb = rn.cross(rt).normalized()
    pts = [c + (rt * x + rb * y) * size for x, y in LEAF_POS]
    TRY[0] += 1
    if nogo(c) or not all(g.clear(p, 0.06) for p in pts):
        return False
    TRY[1] += 1
    q = QUADS[g.rng.randrange(4)]
    f = g.leaves.faces.new([g.leaves.verts.new(p) for p in pts])
    for lp, (u, v) in zip(f.loops, LEAF_HEX):
        lp[g.luv].uv = (q[0] + u * 0.5, q[1] + v * 0.5)
    g.nleaf += 1
    return True


def _tube(g, pts, r):
    sp = pts[::5] if r >= 0.09 else pts[::8]      # 가지(가는 줄기)는 마디를 더 성기게 (삼각형 절약)
    if sp[-1] is not pts[-1]:
        sp.append(pts[-1])
    sp = [p for p in sp if not nogo(p)]
    if len(sp) >= 2:
        g.tube(sp, r)


def strand(P, start, normal, max_h, down=False, lps=2.0, side=1.8, sway=1.0, step=0.5, hdir=None, hlen=0.0, branch_p=0.07):
    """한 줄. hdir 가 있으면 가로(띠 따라)로 hlen 만큼. 창 구멍은 9 걸음까지 건너고, 0.9 이하 띠는 넘음."""
    g = P.g
    pts, p, n = [], start.copy(), normal.normalized()
    up = Vector((0, 0, -1 if down else 1))
    drift = g.rng.uniform(-0.3, 0.3)
    phase = g.rng.uniform(0, 2 * math.pi); freq = g.rng.uniform(0.08, 0.16)
    h0 = start.z; air = 0; walked = 0.0
    for i in range(400):
        g = P.g
        sp = p + n * 0.16
        if not g.clear(sp, 0.12):
            for _o in range(3):
                p = p + n * 0.3; sp = p + n * 0.16
                if g.clear(sp, 0.12):
                    break
            else:
                break
        pts.append(sp)
        t = Vector((0, 0, 1)).cross(n)
        t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
        lp_ = lps * LPS_SCALE
        k = int(lp_) + (1 if g.rng.random() < lp_ - int(lp_) else 0)
        for _ in range(k):
            off = t * g.rng.uniform(-side, side) + up * g.rng.uniform(-0.4, 0.4)
            leaf_ch(g, p + n * g.rng.uniform(*CH_LEAF["stand"]) + off, n, g.rng.uniform(*CH_LEAF["size"]))
        if hdir is not None:
            dirv = hdir + Vector((0, 0, g.rng.uniform(-0.25, 0.15)))
        else:
            # 시청처럼 S 자로 흔들리며 오르고, 가끔 옆으로 가지 (곧은 세로 기둥처럼 안 보이게)
            dirv = up + t * (drift + sway * math.sin(i * freq + phase) + g.rng.uniform(-0.25, 0.25))
            if i > 3 and g.rng.random() < branch_p:
                strand(P, p, n, 0, down=down, lps=max(1.2, lps - 0.4), side=1.2, hdir=t * (1 if g.rng.random() < 0.5 else -1),
                       hlen=g.rng.uniform(2.0, 7.0), branch_p=0.0)
        dirv -= n * dirv.dot(n)
        if dirv.length < 1e-4:
            break
        q = p + dirv.normalized() * step
        walked += step
        hit = g.tree.ray_cast(q + n * 0.8, -n, 1.6)
        if hit[0] is None or hit[1].dot(n) < 0.8:
            if not down or hdir is not None:
                air += 1
                if air > 9:
                    break
                p = q
            else:
                p = p + Vector((g.rng.uniform(-0.08, 0.08), g.rng.uniform(-0.08, 0.08), -step)) + n * 0.03
                if h0 - p.z > max_h:
                    break
                continue
        else:
            air = 0
            p, n = hit[0], hit[1]
        if hdir is not None:
            if walked > hlen:
                break
        elif (not down and p.z - h0 > max_h) or (down and h0 - p.z > max_h):
            break
    while pts and air > 0:
        pts.pop(); air -= 1
    if len(pts) >= 2:
        _tube(P.g, pts, 0.09 if hdir is None else 0.07)
    return len(pts)


def wall_hit(g, lx, ly, lz, outward):
    """설계 점 바깥(outward = 설계 (dx, dz))에서 벽 쪽으로 쏴서 벽 점·노멀."""
    o = B(lx + outward[0] * RAY_OUT, ly, lz + outward[1] * RAY_OUT)
    d = B(lx, ly, lz) - o
    hit = g.tree.ray_cast(o, d.normalized(), RAY_OUT * 2 + 8)
    if hit[0] is None or abs(hit[1].z) > 0.3:
        return None
    if WALL_TOL is not None:
        x, y, z = L(hit[0])
        if (x - lx) * outward[0] + (z - lz) * outward[1] < -WALL_TOL:
            return None
    return hit[0], hit[1].normalized()


def solid_at(g, side, u, ly, tol=None):
    """그 자리 벽이 겉면 가까이에 있는지 (문·트인 곳이면 False)."""
    lx, lz, o, L_ = side_pt(side, u)
    h = wall_hit(g, lx, ly, lz, o)
    if h is None:
        return False
    x, y, z = L(h[0])
    return abs((x - lx) * o[0] + (z - lz) * o[1]) <= (DOOR_TOL if tol is None else tol)


SIDES = {"S": ((0, 0), (W_, 0), (0, -1)), "N": ((0, D_), (W_, D_), (0, 1)),
         "W": ((0, 0), (0, D_), (-1, 0)), "E": ((W_, 0), (W_, D_), (1, 0))}


def side_pt(side, u):
    (ax, az), (bx, bz), o = SIDES[side]
    L_ = math.hypot(bx - ax, bz - az)
    return ax + (bx - ax) * u / L_, az + (bz - az) * u / L_, o, L_


def mass(P, side, u0, width, top, n_str, lps=1.5):
    """큰 덩어리: 벽 한 구간(u0 ± width/2)을 바닥에서 top 높이까지 줄 n_str 개로 덮음 + 위 끝에서 옆으로 뻗음."""
    made = 0
    for k in range(n_str):
        g = P.g
        u = u0 + g.rng.uniform(-width / 2, width / 2)
        lx, lz, o, L_ = side_pt(side, u)
        if u < 0.5 or u > L_ - 0.5:
            continue
        h = wall_hit(g, lx, g.rng.uniform(0.3, 1.2), lz, o)
        if h is None:
            continue
        hmax = top * g.rng.uniform(0.3, 1.0)
        if strand(P, h[0], h[1], hmax, lps=lps) >= 3:
            made += 1
    return made


def corner(P, lx, lz, top, n_str):
    """모서리 감기: 두 면에 줄을 붙여 모서리를 덮음."""
    made = 0
    sides = []
    if lx < 1: sides.append(("W", lz))
    if lx > W_ - 1: sides.append(("E", lz))
    if lz < 1: sides.append(("S", lx))
    if lz > D_ - 1: sides.append(("N", lx))
    for s, u in sides:
        made += mass(P, s, u + (3 if u < 1 else -3), 6.0, top, n_str)
    return made


def festoon(P, side, u0, length, ly, drops=0.25, lps=2.2):
    """띠 위를 따라 가로로 걸친 줄 + 걸음마다 drops 확률로 짧게 늘어짐 (시청 1층 띠 같은 것)."""
    g = P.g
    lx, lz, o, L_ = side_pt(side, u0)
    h = wall_hit(g, lx, ly, lz, o)
    if h is None:
        return 0
    n = h[1]; t = Vector((0, 0, 1)).cross(n).normalized() * (1 if g.rng.random() < 0.5 else -1)
    # 가로 줄
    strand(P, h[0], n, 0, lps=lps, side=0.8, hdir=t, hlen=length, branch_p=0.0)
    # 늘어짐
    steps = int(length / 1.5)
    for i in range(steps):
        if P.g.rng.random() < drops:
            q = h[0] + t * (i * 1.5)
            hh = P.g.tree.ray_cast(q + n * 1.0, -n, 2.0)
            if hh[0] is not None and hh[1].dot(n) > 0.8:
                strand(P, hh[0], hh[1], P.g.rng.uniform(2, 9), down=True, lps=1.8)
    return 1


def hang(P, side, u, ly, length, lps=2.0):
    g = P.g
    if DOOR_CHECK and not solid_at(g, side, u, 2.0):
        return 0
    lx, lz, o, L_ = side_pt(side, u)
    h = wall_hit(g, lx, ly, lz, o)
    if h is None:
        return 0
    return 1 if strand(P, h[0], h[1], length, down=True, lps=lps) >= 3 else 0


def mound(P, side, u, r):
    """벽 밑 덤불: 땅 위 반타원(벽 따라 r, 바깥 0.7r) 안에 잎 — 높이 2.2 → 가장자리 0.2."""
    g = P.g
    lx, lz, o, L_ = side_pt(side, u)
    if CANOPY_FLOOR and CANOPY_FLOOR[0] <= lx <= CANOPY_FLOOR[1] and CANOPY_FLOOR[2] <= lz - 0.1 * o[1] <= CANOPY_FLOOR[3] and side == "S":
        return 0
    if DOOR_CHECK and not solid_at(g, side, u, 1.5):
        return 0
    nwall = B(lx + o[0], 0, lz + o[1]) - B(lx, 0, lz); nwall.normalize()
    tw = Vector((0, 0, 1)).cross(nwall).normalized()
    n_leaves = int(r * r * 2.2)
    for _ in range(n_leaves):
        g = P.g
        a = g.rng.uniform(-1, 1); b = g.rng.uniform(0, 1)
        if a * a + b * b > 1:
            continue
        f = 1 - math.sqrt(a * a + b * b)
        c = B(lx, 0, lz) + tw * (a * r) + nwall * (0.6 + b * r * 0.7) + Vector((0, 0, 0.25 + f * g.rng.uniform(1.0, 2.2)))
        nn = (Vector((0, 0, 1)) + nwall * 0.6 + tw * a * 0.5).normalized()
        leaf_ch(g, c, nn, g.rng.uniform(*CH_LEAF["size"]), up_bias=0.3)
    return 1


def ground_moss(gm, count, rng):
    """땅 이끼 판: 벽에서 1~14 스터드 바깥 고리에서 아래로 쏴 땅(임시 판)·잔해 윗면에 원판."""
    made = 0
    for _ in range(count * 30):
        if made >= count:
            break
        side = rng.choice("SNWE")
        lx, lz, o, L_ = side_pt(side, rng.uniform(0, SIDES_LEN[side]))
        d = rng.uniform(1.0, 14.0)
        lx += o[0] * d + rng.uniform(-2, 2); lz += o[1] * d + rng.uniform(-2, 2)
        if CANOPY_FLOOR and CANOPY_FLOOR[0] - 2 <= lx <= CANOPY_FLOOR[1] + 2 and lz <= CANOPY_FLOOR[3]:
            continue
        hit = gm.tree.ray_cast(B(lx, 3.0, lz), Vector((0, 0, -1)), 6.0)
        if hit[0] is None or hit[1].z < 0.6:
            continue
        c, n = hit[0], hit[1].normalized()
        t, b, n = _frame(n)
        rad = rng.uniform(1.2, 3.6)
        seg = 10
        ok = False
        while rad >= 0.8:
            rim = [c + (t * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * rad for k in range(seg)]
            good = True
            for p in rim:
                h = gm.tree.ray_cast(p + n * 0.5, -n, 0.62)
                if h[0] is None or h[1].dot(n) < 0.95:
                    good = False; break
            if good:
                ok = True; break
            rad *= 0.75
        if not ok or any((c - c2).length < rad + r2 + 0.1 for c2, r2 in gm.mosses):
            continue
        if not all(gm.clear(p + n * 0.04, 0.03) for p in rim + [c]):
            continue
        gm.mosses.append((c.copy(), rad))
        cen = gm.moss.verts.new(c + n * 0.04)
        ring = [gm.moss.verts.new(p + n * 0.04) for p in rim]
        s = 0.44 / rad
        for k in range(seg):
            k2 = (k + 1) % seg
            f = gm.moss.faces.new([cen, ring[k], ring[k2]])
            for lp, vtx in zip(f.loops, (None, k, k2)):
                if vtx is None:
                    lp[gm.muv].uv = (0.5, 0.5)
                else:
                    a = 2 * math.pi * vtx / seg
                    lp[gm.muv].uv = (0.5 + math.cos(a) * rad * s, 0.5 + math.sin(a) * rad * s)
        gm.nmoss += 1
        made += 1
    return made


SIDES_LEN = {"S": W_, "N": W_, "W": D_, "E": D_}


def _moss_atlas(name, seed):
    """병원 옥상 이끼와 같은 2×2 이끼 아틀라스 UV (grow_canopy2 와 같은 방식)."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        return
    rng = random.Random(seed)
    bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table(); seen = set()
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        stack = [f0]; isl = []; seen.add(f0.index)
        while stack:
            f = stack.pop(); isl.append(f)
            for v in f.verts:
                for h in v.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        cx, cy = rng.choice((0.25, 0.75)), rng.choice((0.25, 0.75))
        th = rng.uniform(0, 2 * math.pi); cs, sn = math.cos(th), math.sin(th); fl = rng.choice((1, -1))
        for f in isl:
            for lp in f.loops:
                u, v = lp[uv].uv
                du, dv = (u - 0.5) * 0.5 * fl, (v - 0.5) * 0.5
                lp[uv].uv = (cx + cs * du - sn * dv, cy + sn * du + cs * dv)
    bm.to_mesh(ob.data); bm.free()


def grow_hospital_ch(seed=201):
    col = bpy.data.collections["HospitalMain"]
    for o in [o for o in col.objects if o.name.startswith(("HospitalMain_I", "HospitalMain_G_", "HospitalMain_TmpGround"))
              or o.name in ("HospitalMain_A_IvyLeaves", "HospitalMain_A_IvyStems", "HospitalMain_B_IvyLeaves",
                            "HospitalMain_B_IvyStems", "HospitalMain_C_IvyLeaves", "HospitalMain_C_IvyStems")]:
        bpy.data.objects.remove(o, do_unlink=True)
    # 임시 땅 판 (덤불·이끼·벽 밑 시작점용) — 끝나면 지움
    me = bpy.data.meshes.new("HospitalMain_TmpGround")
    m = 20.0
    vs = [B(-m, -0.05, -m - 30), B(W_ + m + 40, -0.05, -m - 30), B(W_ + m + 40, -0.05, D_ + m), B(-m, -0.05, D_ + m)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)]); ob = bpy.data.objects.new("HospitalMain_TmpGround", me); col.objects.link(ob)
    TRY[0] = TRY[1] = 0
    P = Pool(col, seed)
    rng = random.Random(seed)
    rep = {}

    def cnt(k, v):
        rep[k] = rep.get(k, 0) + v

    # 1) 큰 덩어리 — 시청처럼 벽 한 구간을 통째로 (면마다 1~2개, 위치는 무작위, 차양 뒤 1층은 비게 됨)
    big = [("W", 70, 34, 68, 26), ("W", 20, 14, 52, 12), ("N", 40, 40, 68, 30), ("N", 170, 30, 60, 22),
           ("N", 235, 22, 48, 16), ("E", 95, 34, 66, 26), ("S", 30, 40, 68, 30), ("S", 250, 18, 34, 12),
           ("S", 165, 24, 64, 18)]
    for s, u, w, top, ns in big:
        cnt("mass", mass(P, s, u + rng.uniform(-6, 6), w, top, ns))
    # 2) 모서리 감기 (네 모서리 — 남동은 무너진 쪽이라 낮게)
    for lx, lz, top, ns in ((0, 0, 66, 7), (W_, D_, 66, 7), (0, D_, 66, 7), (W_, 0, 30, 5)):
        cnt("corner", corner(P, lx, lz, top, ns))
    # 3) 필라스터(기둥형 띠) 감기 — 시청 기둥처럼
    for x in (40.0, 80.0, 160.0, 200.0, 240.0):
        for s in ("S", "N"):
            if rng.random() < 0.6:
                cnt("pilaster", mass(P, s, x, 3.5, rng.uniform(30, 66), 3, lps=2.0))
    for z in (40.5, 88.5):
        for s in ("W", "E"):
            if rng.random() < 0.6:
                cnt("pilaster", mass(P, s, z, 3.5, rng.uniform(30, 66), 3, lps=2.0))
    # 4) 층 띠·처마 따라 가로 줄 + 늘어짐
    for s in "SNWE":
        L_ = SIDES_LEN[s]
        for ly in (16.7, 32.7, 48.7, 68.7):
            for _ in range(rng.randint(2, 5)):
                cnt("festoon", festoon(P, s, rng.uniform(4, L_ - 4), rng.uniform(10, 40), ly, drops=0.35))
    # 5) 처마·띠·창 위에서 무작위로 늘어짐
    for _ in range(75):
        s = rng.choice("SNWE")
        cnt("hang", hang(P, s, rng.uniform(2, SIDES_LEN[s] - 2), rng.choice((68.5, 68.5, 48.8, 32.8, 16.8, 60.0, 44.0, 28.0)),
                         rng.uniform(4, 26)))
    # 6) 낱줄 (바닥에서)
    for _ in range(75):
        s = rng.choice("SNWE")
        cnt("single", mass(P, s, rng.uniform(2, SIDES_LEN[s] - 2), 0.1, rng.uniform(8, 40), 1, lps=2.0))
    # 7) 벽 밑 덤불 (시청 잎의 14%)
    for _ in range(105):
        s = rng.choice("SNWE")
        cnt("mound", mound(P, s, rng.uniform(2, SIDES_LEN[s] - 2), rng.uniform(2.0, 4.5)))
    res = []
    for g in P.gs:
        res.append(g.finish())
    gm = Grower("HospitalMain_G", col, seed + 999)
    cnt("gmoss", ground_moss(gm, 70, random.Random(seed + 5)))
    res.append(gm.finish())
    _moss_atlas("HospitalMain_G_Moss", seed + 6)
    bpy.data.objects.remove(bpy.data.objects["HospitalMain_TmpGround"], do_unlink=True)
    cut = cut_nogo(col)
    return "%s | leaf ok %d / %d | %s | cut %s" % (rep, TRY[1], TRY[0], " / ".join(res), cut)


def cut_nogo(col):
    """잎·줄기 면 중심이 NOGO(차양·문 앞) 안이면 지움."""
    rep = []
    for o in [o for o in col.objects if o.name.startswith((PFX + "_I", PFX + "_G_"))]:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = [f for f in bm.faces if nogo(f.calc_center_median())]
        bmesh.ops.delete(bm, geom=bad, context='FACES')
        bm.to_mesh(o.data); bm.free()
        rep.append("%s -%d" % (o.name, len(bad)))
    return ", ".join(rep)


def ivy_stats():
    """시청과 비교할 수치: 잎 가운데 변, |노멀 z|(Roblox y), 줄기 가운데 변, 잎 수."""
    import statistics
    e, nz, se, nl = [], [], [], 0
    for o in bpy.data.collections[COL].objects:
        if not o.name.startswith(PFX + "_I"):
            continue
        me = o.data; me.calc_loop_triangles()
        for tri in me.loop_triangles:
            a, b, c = (me.vertices[i].co for i in tri.vertices)
            el = ((a - b).length + (b - c).length + (c - a).length) / 3
            if o.name.endswith("_IvyLeaves"):
                e.append(el); nz.append(abs(tri.normal.z))
            else:
                se.append(el)
        if o.name.endswith("_IvyLeaves"):
            nl += len(me.polygons)
    # 뭉침: 잎 중심을 6 스터드 칸에 넣어 칸당 잎 수 (시청: 평균 20.3 · 가운데 10 · 상위10% 49, 땅 2.5 아래 14%)
    bins, low = {}, 0
    for o in bpy.data.collections[COL].objects:
        if o.name.startswith(PFX + "_I") and o.name.endswith("_IvyLeaves"):
            for pg in o.data.polygons:
                c = pg.center
                k = (int(c.x // 6), int(c.y // 6), int(c.z // 6)); bins[k] = bins.get(k, 0) + 1
                if c.z - GY < 2.5:
                    low += 1
    a = sorted(bins.values())
    return "leaves %d, leaf medEdge %.2f, |Ny| %.2f, stem medEdge %.2f, leafTris %d, stemTris %d | bins %d mean %.1f med %d p90 %d low %.0f%%" % (
        nl, statistics.median(e), sum(nz) / len(nz), statistics.median(se), len(e), len(se),
        len(a), sum(a) / len(a), a[len(a) // 2], a[int(len(a) * 0.9)], 100.0 * low / max(nl, 1))


def export_hospital_ivy(path=r"D:\god\exports\HospitalMain_IvyCH.fbx", centers=r"D:\god\exports\HospitalMain_IvyCH_centers.json"):
    import json
    objs = [o for o in bpy.data.collections[COL].objects
            if o.type == 'MESH' and o.name.startswith((PFX + "_I", PFX + "_G_"))]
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
    return "%s %s" % (path, out)


# ================= 다른 건물에도 같은 결로 (2026-12-09 사용자: "cafe, FireStationNE, DeptStore, BK 방금 덩굴 모양대로") =================
def configure(col, pfx, W, D, cx, cz, gy=0.0, nogo=(), canopy_floor=None, ray_out=8.0, door_check=True,
              door_tol=2.5, wall_tol=None, tmp_ground=True):
    """건물 설정. 설계 좌표 lx 0..W(동), lz 0..D(북, 남쪽 면 0), ly 땅 0. Blender = (cx − lx, cz − lz, gy + ly)."""
    global W_, D_, CX, CZ, GY, PFX, COL, NOGO, CANOPY_FLOOR, RAY_OUT, DOOR_CHECK, SIDES, SIDES_LEN, DOOR_TOL, WALL_TOL, TMP_GROUND
    W_, D_, CX, CZ, GY, PFX, COL = W, D, cx, cz, gy, pfx, col
    NOGO = list(nogo); CANOPY_FLOOR = canopy_floor; RAY_OUT = ray_out; DOOR_CHECK = door_check
    DOOR_TOL = door_tol; WALL_TOL = wall_tol; TMP_GROUND = tmp_ground
    SIDES = {"S": ((0, 0), (W_, 0), (0, -1)), "N": ((0, D_), (W_, D_), (0, 1)),
             "W": ((0, 0), (0, D_), (-1, 0)), "E": ((W_, 0), (W_, D_), (1, 0))}
    SIDES_LEN = {"S": W_, "N": W_, "W": D_, "E": D_}


def grow_site_ch(H, bands, seed=301, f=None, old=()):
    """병원 grow_hospital_ch 와 같은 구성을 건물 크기(둘레×높이)에 맞춰 줄임/늘림.
    H = 처마(난간 위) 높이, bands = 층 띠 높이들(띠 윗면 근처), old = 지울 옛 덩굴 객체 이름들."""
    col = bpy.data.collections[COL]
    for o in [o for o in col.objects if o.name.startswith((PFX + "_I", PFX + "_G_", PFX + "_TmpGround")) or o.name in old]:
        bpy.data.objects.remove(o, do_unlink=True)
    if TMP_GROUND:
        me = bpy.data.meshes.new(PFX + "_TmpGround")
        m = 20.0
        vs = [B(-m, -0.05, -m), B(W_ + m, -0.05, -m), B(W_ + m, -0.05, D_ + m), B(-m, -0.05, D_ + m)]
        me.from_pydata(vs, [], [(0, 1, 2, 3)]); ob = bpy.data.objects.new(PFX + "_TmpGround", me); col.objects.link(ob)
    TRY[0] = TRY[1] = 0
    P = Pool(col, seed)
    rng = random.Random(seed)
    rep = {}
    if f is None:
        f = (2 * (W_ + D_) * H) / (780.0 * 68.0)          # 병원 대비 바깥벽 넓이
    rep["f"] = round(f, 3)

    def cnt(k, v):
        rep[k] = rep.get(k, 0) + v

    def n(x):
        return max(1, int(round(x * f)))

    def rside():
        r = rng.uniform(0, 2 * (W_ + D_))
        for s_ in "SNWE":
            if r < SIDES_LEN[s_]:
                return s_
            r -= SIDES_LEN[s_]
        return "E"

    # 1) 큰 덩어리 (병원 9개 → 넓이 비율)
    for _ in range(n(9)):
        s = rside(); L_ = SIDES_LEN[s]
        w = min(L_ * 0.5, rng.uniform(14, 40))
        cnt("mass", mass(P, s, rng.uniform(w / 2, L_ - w / 2), w, H * rng.uniform(0.5, 1.0), max(3, int(w * 0.55))))
    # 2) 모서리 감기
    for lx, lz in ((0, 0), (W_, D_), (0, D_), (W_, 0)):
        if rng.random() < 0.85:
            cnt("corner", corner(P, lx, lz, H * rng.uniform(0.45, 1.0), max(3, int(round(7 * min(1.0, f * 2))))))
    # 3) 필라스터·기둥 감기 대신: 면마다 몇 군데 좁은 덩어리
    for _ in range(n(17)):
        s = rside()
        cnt("pilaster", mass(P, s, rng.uniform(3, SIDES_LEN[s] - 3), 3.5, H * rng.uniform(0.45, 1.0), 3, lps=2.0))
    # 4) 띠·처마 따라 가로 줄 + 늘어짐
    for s in "SNWE":
        L_ = SIDES_LEN[s]
        for ly in list(bands) + [H + 0.3]:
            for _ in range(rng.randint(1, max(2, int(round(5 * L_ / 260.0 + 1))))):
                cnt("festoon", festoon(P, s, rng.uniform(3, L_ - 3), rng.uniform(8, min(40, L_ * 0.6)), ly, drops=0.35))
    # 5) 무작위 늘어짐
    tops = [H - 0.2] * 2 + [b + 0.1 for b in bands] + [H * 0.88, H * 0.6, H * 0.38]
    for _ in range(n(75)):
        s = rside()
        cnt("hang", hang(P, s, rng.uniform(2, SIDES_LEN[s] - 2), rng.choice(tops), rng.uniform(4, min(26, H * 0.8))))
    # 6) 낱줄
    for _ in range(n(75)):
        s = rside()
        cnt("single", mass(P, s, rng.uniform(2, SIDES_LEN[s] - 2), 0.1, rng.uniform(6, H * 0.8), 1, lps=2.0))
    # 7) 벽 밑 덤불
    for _ in range(n(105)):
        s = rside()
        cnt("mound", mound(P, s, rng.uniform(2, SIDES_LEN[s] - 2), rng.uniform(2.0, 4.5)))
    res = [g.finish() for g in P.gs]
    gm = Grower(PFX + "_G", col, seed + 999)
    cnt("gmoss", ground_moss(gm, n(70), random.Random(seed + 5)))
    res.append(gm.finish())
    _moss_atlas(PFX + "_G_Moss", seed + 6)
    if TMP_GROUND:
        bpy.data.objects.remove(bpy.data.objects[PFX + "_TmpGround"], do_unlink=True)
    cut = cut_nogo(col)
    return "%s | leaf ok %d / %d | %s | cut %s" % (rep, TRY[1], TRY[0], " / ".join(res), cut)
