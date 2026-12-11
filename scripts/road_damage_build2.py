# Town2 ⑦-2 도로 손상 키트 2묶음: 배수구 4 + 자갈 4 + 콘크리트 파편 4 + 아스팔트 금 5 (Kit1 과 따로 아틀라스).
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build2.py -- <단계...>
#   단계: build | bake | prev | export | all
# 원리는 Kit1 (road_damage_build.py) 과 같음: 도로 윗면 +0.004 에 얹는 껍데기, 바깥은 Color 알파로 빠짐, 같은 아스팔트 색(COLOR_GAIN 1.25).
# Kit1 과 다른 점:
#   - 금(crack)은 띠(strip) 메시: 길이 방향으로 펼친 UV 섬. 가운데 금 줄은 셰이더가 '가로 위치(Q.r)·폭(Q.g)' 으로 그림.
#   - 조각·자갈·철근은 공유 칸(cell 1 돌 / 2 콘크리트 / 3 녹슨 철 / 4 벽돌) — 칸 안 색은 UV 기준 노이즈라 겹쳐 구워도 같음.
#   - 꼭짓점 색: M(바닥흙, 깨진턱, 알파, 물) N(철, 콘크리트, 낙엽, 돌조각) Q(금 가로, 금 폭, 거북등 금, 자갈) D(콘크리트 먼지, 녹, 벽돌, 쇠살) W(잡초)
# 지역 좌표: 배수구는 +y 가 연석 쪽, x 가 길 방향.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector

sys.path.insert(0, r"D:\god\scripts")
import road_damage_build as R1   # 도우미 (sstep, ring_noise, pnoise, node) — __main__ 아니라 실행 안 됨
from road_damage_build import sstep, ring_noise, pnoise, node

OUT = "D:\\god\\exports\\roaddmg\\"
BLEND = OUT + "road_damage_kit2.blend"
TEXN = "RoadDmg2_"
TEX = 2048
Z0 = 0.004
COLOR_GAIN = 1.25

CELLS = {1: 3.0, 2: 3.0, 3: 1.2, 4: 2.0}   # 공유 칸 크기 (스터드)

# 금(crack): 2026-12-12 사용자 "AI 티 나면 하지 마, 티 안 나면 만들어도 됨" → 매끈한 곡선·고른 폭·밝은 테두리·반듯한 다각형 금지.
#   짧게 꺾이는 선(walk), 폭 크게 변함, 가장자리 골재 떨어짐, 테두리 알파 0, 타르로 메운 금(sealed) 추가.
KIT = [
    ("RD_Drain_A", "drain", dict(sunk=False, lip=0.0, dirt=0.6, leaves=0.8, water=0.0, cover=0.15, chunks=0, seed=101)),
    ("RD_Drain_B", "drain", dict(sunk=False, lip=0.0, dirt=1.0, leaves=1.0, water=0.6, cover=0.75, chunks=2, seed=113)),
    ("RD_Drain_C", "drain", dict(sunk=True, lip=0.11, dirt=0.7, leaves=0.4, water=0.0, cover=0.1, chunks=5, seed=127)),
    ("RD_Drain_D", "drain", dict(sunk=False, lip=0.0, dirt=0.35, leaves=0.5, water=0.35, cover=0.35, chunks=3, seed=131)),
    ("RD_Gravel_A", "gravel", dict(rx=1.4, ry=1.2, dens=0.55, dust=0.3, peb=14, seed=201)),
    ("RD_Gravel_B", "gravel", dict(rx=2.8, ry=1.0, dens=0.45, dust=0.2, peb=20, seed=211)),
    ("RD_Gravel_C", "gravel", dict(rx=1.9, ry=1.7, dens=0.8, dust=0.6, peb=26, seed=223)),
    ("RD_Gravel_D", "gravel", dict(rx=2.3, ry=1.9, dens=0.3, dust=0.1, peb=12, seed=227)),
    ("RD_Debris_A", "debris", dict(rx=1.6, ry=1.3, big=0, small=9, rebar=0, brick=0, dust=0.5, seed=301)),
    ("RD_Debris_B", "debris", dict(rx=2.2, ry=1.8, big=2, small=7, rebar=2, brick=0, dust=0.7, seed=313)),
    ("RD_Debris_C", "debris", dict(rx=1.9, ry=1.6, big=1, small=6, rebar=0, brick=5, dust=0.45, seed=331)),
    ("RD_Debris_D", "debris", dict(rx=2.6, ry=1.4, big=1, small=12, rebar=1, brick=2, dust=0.35, seed=347)),
    ("RD_Crack_A", "crack", dict(form="long", seed=401)),
    ("RD_Crack_B", "crack", dict(form="trans", seed=409)),
    ("RD_Crack_C", "crack", dict(form="star", seed=419)),
    ("RD_Crack_D", "crack", dict(form="gator", seed=421)),
    ("RD_Crack_E", "crack", dict(form="weedy", seed=433)),
    ("RD_Crack_F", "crack", dict(form="sealed", seed=443)),
]

NOQ = (1.0, 0.0, 0.0, 0.0)   # 금 없음 (가로 위치 1 = 금에서 멂)
Z4 = (0.0, 0.0, 0.0, 0.0)


class MB2:
    def __init__(self):
        self.bm = bmesh.new()
        L = self.bm.loops.layers.float_color
        self.lay = {k: L.new("k" + k) for k in ("M", "N", "Q", "D", "W")}
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.cl = self.bm.faces.layers.int.new("cell")
        self.vdat = {}
        self.islands = {}      # 섬 번호(>=100) → (w, h)
        self.next_island = 100

    def v(self, x, y, z, M=(0, 0, 1, 0), N=Z4, Q=NOQ, D=Z4, W=Z4):
        vv = self.bm.verts.new((x, y, max(Z0, z)))
        self.vdat[vv] = dict(M=M, N=N, Q=Q, D=D, W=W)
        return vv

    def f(self, vs, uvs=None, cell=0):
        try:
            fc = self.bm.faces.new(vs)
        except ValueError:
            return None
        fc[self.cl] = cell
        for k, lp in enumerate(fc.loops):
            dat = self.vdat[lp.vert]
            for nm, ly in self.lay.items():
                lp[ly] = dat[nm]
            if uvs is not None:
                lp[self.uv].uv = uvs[k]
        return fc

    def rings_faces(self, rings):
        for r in range(len(rings) - 1):
            a, b = rings[r], rings[r + 1]
            n = len(a)
            for i in range(n):
                j = (i + 1) % n
                self.f([a[i], b[i], b[j], a[j]])

    def fan(self, center, ring):
        n = len(ring)
        for i in range(n):
            self.f([center, ring[i], ring[(i + 1) % n]])

    # ---- 조각 (공유 칸)
    def chunk(self, rng, cx, cy, cz, rad, th, cell, N=Z4, D=Z4, tilt=0.12, kmin=5, kmax=7):
        k = rng.randint(kmin, kmax)
        ang = [2 * math.pi * i / k + rng.uniform(-0.3, 0.3) * 2 * math.pi / k for i in range(k)]
        a0 = rng.uniform(0, 2 * math.pi)
        tx, ty = rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt)
        C = CELLS[cell]
        u0 = rng.uniform(0.05, C - 2 * rad - 0.05)
        v0 = rng.uniform(0.05, C - 2 * rad - 0.05)
        top, bot, tuv, pts = [], [], [], []
        for a in ang:
            rr = rad * rng.uniform(0.55, 1.0)
            x, y = cx + math.cos(a + a0) * rr, cy + math.sin(a + a0) * rr
            dz = (x - cx) * tx + (y - cy) * ty
            top.append(self.v(x, y, cz + th + dz, N=N, D=D))
            bot.append(self.v(x, y, cz - 0.03 + dz, N=N, D=D))
            tuv.append((u0 + x - cx + rad, v0 + y - cy + rad))
            pts.append((x, y))
        self.f(top, tuv, cell)
        per = sum(math.hypot(pts[(i + 1) % k][0] - pts[i][0], pts[(i + 1) % k][1] - pts[i][1]) for i in range(k))
        su = min(1.0, (C - 0.1) / per)
        hh = th + 0.06
        vs0 = rng.uniform(0.05, max(0.06, C - hh - 0.05))
        cum = 0.0
        for i in range(k):
            j = (i + 1) % k
            seg = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
            ua, ub = 0.05 + cum * su, 0.05 + (cum + seg) * su
            self.f([bot[i], bot[j], top[j], top[i]], [(ua, vs0), (ub, vs0), (ub, vs0 + hh), (ua, vs0 + hh)], cell)
            cum += seg

    # ---- 철근 (녹슨 철, 칸 3)
    def rebar(self, rng, x, y, z, h, L1, bend, r=0.02):
        pts = [Vector((x, y, z))]
        d = Vector((math.cos(h), math.sin(h), rng.uniform(0.15, 0.45))).normalized()
        pts.append(pts[-1] + d * L1)
        d2 = Vector((math.cos(h + bend), math.sin(h + bend), rng.uniform(-0.5, 0.2))).normalized()
        pts.append(pts[-1] + d2 * L1 * rng.uniform(0.5, 0.9))
        D = (0, 1, 0, 0)
        C = CELLS[3]
        for a, b in zip(pts[:-1], pts[1:]):
            ax = (b - a).normalized()
            up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
            s1 = ax.cross(up).normalized() * r
            s2 = ax.cross(s1).normalized() * r
            ring_a = [a + s1 + s2, a - s1 + s2, a - s1 - s2, a + s1 - s2]
            ring_b = [b + s1 + s2, b - s1 + s2, b - s1 - s2, b + s1 - s2]
            va = [self.v(p.x, p.y, p.z, N=Z4, D=D) for p in ring_a]
            vb = [self.v(p.x, p.y, p.z, N=Z4, D=D) for p in ring_b]
            ln = min((b - a).length, C - 0.2)
            u0 = rng.uniform(0.05, C - ln - 0.05)
            v0 = rng.uniform(0.05, C - 0.2)
            for i in range(4):
                j = (i + 1) % 4
                self.f([va[i], va[j], vb[j], vb[i]], [(u0, v0 + 0.04 * i), (u0, v0 + 0.04 * (i + 1)),
                                                      (u0 + ln, v0 + 0.04 * (i + 1)), (u0 + ln, v0 + 0.04 * i)], 3)
            self.f(list(reversed(vb)), [(u0 + 0.02, v0), (u0 + 0.06, v0), (u0 + 0.06, v0 + 0.04), (u0 + 0.02, v0 + 0.04)], 3)

    # ---- 금 띠
    def strip(self, pts, hw, wbase, seed, weeds=0.0, fade_in=False, zoff=0.0, seal=0.0):
        n = len(pts)
        cum = [0.0]
        for i in range(1, n):
            cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        L = cum[-1]
        isl = self.next_island
        self.next_island += 1
        self.islands[isl] = (L, 2 * hw)
        TS = (-1.0, -0.5, 0.0, 0.5, 1.0)
        secs = []
        for i in range(n):
            a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            s = cum[i] / L
            taper = sstep(0.0, 0.07 if not fade_in else 0.18, s) * (1 - sstep(0.88, 1.0, s))
            w = max(0.0, wbase * (0.25 + 1.2 * max(0.0, 0.5 + 0.6 * pnoise(cum[i], 0.3, seed, 1.3)) ** 1.5) * taper)
            am = sstep(0.0, 0.12, s) * (1 - sstep(0.9, 1.0, s)) if fade_in else sstep(0.0, 0.04, s) * (1 - sstep(0.94, 1.0, s))
            wd = weeds * (0.5 + 0.5 * pnoise(cum[i], 1.7, seed + 3, 0.6))
            sec = []
            for t in TS:
                wob = 1 + 0.25 * pnoise(cum[i], t, seed + 1, 2.0)
                x, y = pts[i][0] + nx * t * hw * wob, pts[i][1] + ny * t * hw * wob
                aa = abs(t)
                mb = 0.0   # 아스팔트 테두리 안 그림 (금·타르·잡초만 알파)
                sec.append(self.v(x, y, Z0 + zoff, M=(0, 0, mb * am, 0), Q=(aa, w, 0, 0), W=(wd, seal * am, 0, 0)))
            secs.append(sec)
        for i in range(n - 1):
            for k in range(len(TS) - 1):
                a, b, c, d = secs[i][k], secs[i][k + 1], secs[i + 1][k + 1], secs[i + 1][k]
                self.f([a, b, c, d], [(cum[i], (TS[k] + 1) * hw), (cum[i], (TS[k + 1] + 1) * hw),
                                      (cum[i + 1], (TS[k + 1] + 1) * hw), (cum[i + 1], (TS[k] + 1) * hw)], isl)
        return cum

    def finish(self, name):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        ob["islands"] = {str(k): list(v) for k, v in self.islands.items()}
        return ob


def walk(rng, x, y, h, L, wander, step=0.11, seed=0):
    """실제 금처럼: 몇 걸음 곧게 가다 꺾임 (매끈한 곡선 금지), 큰 방향은 천천히 흔들림."""
    pts = [(x, y)]
    d = 0.0
    hb = h
    hs = h
    run = 0
    while d < L:
        if run <= 0:
            hb += rng.gauss(0, 0.08) * wander
            hs = hb + rng.gauss(0, 0.38) * (0.6 + 0.6 * wander)
            run = rng.randint(1, 4)
        run -= 1
        st = step * rng.uniform(0.7, 1.3)
        x += math.cos(hs) * st; y += math.sin(hs) * st
        pts.append((x, y)); d += st
    return pts


# ---------------------------------------------------------------- 원판 껍데기 (자갈·파편·거북등)
def disc(K, rx, ry, seed, prof, seg=32, S=(0.2, 0.42, 0.62, 0.78, 0.9, 1.0, 1.12, 1.26, 1.4), jag=0.22):
    rh = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        e = 1.0 / math.sqrt((math.cos(th) / rx) ** 2 + (math.sin(th) / ry) ** 2)
        rh.append(e * (1 + jag * ring_noise(th, seed, 1.4)))
    rings = []
    for s in S:
        ring = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            x, y = math.cos(th) * rh[i] * s, math.sin(th) * rh[i] * s
            ring.append(K.v(x, y, **prof(s, x, y)))
        rings.append(ring)
    c = K.v(0, 0, **prof(0.0, 0.0, 0.0))
    K.fan(c, rings[0])
    K.rings_faces(rings)
    return rh


def build_gravel(name, rx, ry, dens, dust, peb, seed):
    rng = random.Random(seed)
    K = MB2()
    def prof(s, x, y):
        a = 1.0 - sstep(0.85, 1.4, s)
        zone = dens * (1 - sstep(0.35, 1.2, s)) * (0.7 + 0.3 * pnoise(x, y, seed, 0.8))
        return dict(z=Z0 + 0.006 * (1 - sstep(0, 1, s)), M=(0, 0, a, 0), Q=(1, 0, 0, max(0.0, zone)),
                    D=(dust * (1 - sstep(0.3, 1.25, s)), 0, 0, 0))
    disc(K, rx, ry, seed, prof)
    for k in range(peb):
        a = rng.uniform(0, 2 * math.pi)
        r = math.sqrt(rng.random()) * 0.85
        x, y = math.cos(a) * r * rx, math.sin(a) * r * ry
        K.chunk(rng, x, y, Z0 + 0.01, rng.uniform(0.04, 0.12), rng.uniform(0.03, 0.08), 1, N=(0, 0, 0, 1), tilt=0.3,
                kmin=5, kmax=6)
    return K.finish(name)


def build_debris(name, rx, ry, big, small, rebar, brick, dust, seed):
    rng = random.Random(seed)
    K = MB2()
    def prof(s, x, y):
        a = 1.0 - sstep(0.8, 1.4, s)
        return dict(z=Z0 + 0.004 * (1 - s), M=(0, 0, a, 0), Q=(1, 0, 0, 0.35 * (1 - sstep(0.2, 1.0, s))),
                    D=(dust * (1 - sstep(0.25, 1.2, s)) * (0.6 + 0.4 * pnoise(x, y, seed, 1.1)), 0, 0, 0))
    disc(K, rx, ry, seed, prof)
    bigs = []
    for k in range(big):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.0, 0.35)
        x, y = math.cos(a) * r * rx, math.sin(a) * r * ry
        rad = rng.uniform(0.42, 0.62)
        K.chunk(rng, x, y, Z0 + 0.0, rad, rng.uniform(0.12, 0.2), 2, N=(0, 1, 0, 0), tilt=0.22, kmin=4, kmax=6)
        bigs.append((x, y, rad))
    for k in range(small + brick):
        a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random()) * 0.9
        x, y = math.cos(a) * r * rx, math.sin(a) * r * ry
        if k < small:
            K.chunk(rng, x, y, Z0 + 0.01, rng.uniform(0.07, 0.26), rng.uniform(0.05, 0.14), 2, N=(0, 1, 0, 0),
                    tilt=0.3, kmin=4, kmax=6)
        else:   # 벽돌 조각: 네모에 가까움
            K.chunk(rng, x, y, Z0 + 0.01, rng.uniform(0.12, 0.22), rng.uniform(0.08, 0.13), 4, D=(0, 0, 1, 0),
                    tilt=0.15, kmin=4, kmax=4)
    for k in range(rebar):
        if bigs:
            bx, by, br = bigs[k % len(bigs)]
        else:
            bx, by, br = 0.0, 0.0, 0.2
        h = rng.uniform(0, 2 * math.pi)
        K.rebar(rng, bx + math.cos(h) * br * 0.5, by + math.sin(h) * br * 0.5, Z0 + 0.1, h, rng.uniform(0.35, 0.6),
                rng.uniform(-1.2, 1.2))
    return K.finish(name)


# ---------------------------------------------------------------- 배수구 (빗물받이 쇠살)
GX, GY, FW = 1.2, 0.48, 0.12


def rect_loop(hx, hy, n):
    """네모 둘레 점 (반시계, 모서리 포함), n 은 4 의 배수."""
    per = 4 * (hx + hy)
    pts = []
    corners = [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    sides = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for a, b in sides:
        (x0, y0), (x1, y1) = corners[a], corners[b]
        ln = math.hypot(x1 - x0, y1 - y0)
        m = max(2, round(n * ln / per))
        for k in range(m):
            t = k / m
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return pts


def build_drain(name, sunk, lip, dirt, leaves, water, cover, chunks, seed):
    rng = random.Random(seed)
    K = MB2()
    zf = 0.025 if sunk else 0.045            # 틀 윗면
    zg = zf - 0.018                          # 쇠살 윗면
    base = rect_loop(GX, GY, 48)
    n = len(base)
    def cov(x, y):
        return max(0.0, min(1.0, cover + 0.45 * pnoise(x, y, seed + 7, 1.3) + (0.25 if y > 0.1 else 0.0) * cover))
    # 쇠살 (가운데 + 둘레)
    gr = [K.v(x, y, zg, M=(0, 0, 1, 0), N=(1, 0, cov(x, y), 0), D=(0, 0, 0, 1)) for x, y in base]
    inner = [K.v(x * 0.5, y * 0.5, zg, M=(0, 0, 1, 0), N=(1, 0, cov(x * 0.5, y * 0.5), 0), D=(0, 0, 0, 1)) for x, y in base]
    c = K.v(0, 0, zg, M=(0, 0, 1, 0), N=(1, 0, cov(0, 0), 0), D=(0, 0, 0, 1))
    K.fan(c, inner)
    K.rings_faces([inner, gr])
    # 틀: 안쪽 벽 + 윗면
    def outward(x, y, d):
        ln = math.hypot(x, y)
        return x + x / ln * d, y + y / ln * d
    fr_lo = [K.v(x, y, zg, M=(0, 0, 1, 0), N=(1, 0, 0, 0), D=Z4) for x, y in base]
    fr_hi = [K.v(x, y, zf, M=(0, 0, 1, 0), N=(1, 0, 0, 0), D=Z4) for x, y in base]
    fo = [outward(x, y, FW) for x, y in base]
    fr_out = [K.v(x, y, zf, M=(0, 0, 1, 0), N=(1, 0, cov(x, y) * 0.5, 0), D=Z4) for x, y in fo]
    K.rings_faces([fr_lo, fr_hi, fr_out])
    # 둘레 껍데기: 연석 쪽(+y) 좁게, 길 쪽 넓게, 길 방향으로 길게
    ex_p, ex_m = rng.uniform(2.4, 3.2), rng.uniform(1.4, 2.0)
    ey_p, ey_m = rng.uniform(0.45, 0.7), rng.uniform(0.9, 1.4)
    E = []
    for i, (x, y) in enumerate(fo):
        th = math.atan2(y, x)
        sp = 0.5 + 0.5 * math.sin(th)
        ex = ex_m + (ex_p - ex_m) * sp
        ey = ey_p if y > 0 else ey_m
        e = 1.0 / math.sqrt((math.cos(th) / ex) ** 2 + (math.sin(th) / ey) ** 2)
        E.append(e * (1 + 0.22 * ring_noise(th, seed, 1.6)))
    S = (0.0, 0.12, 0.28, 0.45, 0.62, 0.78, 0.9, 1.0) if lip > 0 else (0.0, 0.15, 0.32, 0.5, 0.68, 0.84, 1.0)
    hv = [lip * (0.7 + 0.5 * (0.5 + 0.5 * ring_noise(math.atan2(y, x), seed + 3, 3.0, 2))) for x, y in fo]
    rings = [fr_out]
    for s in S[1:]:
        ring = []
        for i, (x0, y0) in enumerate(fo):
            x, y = outward(x0, y0, E[i] * s)
            curb = sstep(-0.2, 0.6, y)                 # 연석 쪽일수록 1
            fl = ed = wt = 0.0
            if lip > 0:
                if s <= 0.28:
                    fl = 1.0; z = zf + 0.01 + 0.02 * s
                elif s <= 0.45:
                    ed = 1.0; z = zf + 0.02 + (hv[i] - zf - 0.02) * sstep(0.28, 0.45, s)
                else:
                    z = hv[i] * (1 - sstep(0.45, 0.8, s)) ** 1.6
            else:
                z = zf * (1 - sstep(0.0, 0.3, s)) + dirt * 0.025 * curb * (1 - sstep(0.1, 0.7, s))
            fl = max(fl, dirt * (1 - sstep(0.15, 0.75, s)) * (0.45 + 0.55 * curb) * (0.7 + 0.3 * pnoise(x, y, seed, 1.2)))
            lv = leaves * (1 - sstep(0.25, 0.95, s)) * (0.4 + 0.6 * curb)
            if water > 0 and y < -0.2 and s < 0.6 and pnoise(x, y, seed + 2, 0.7) < water - 0.55:
                wt = 1.0; z = Z0 + 0.008
            a = 1.0 - sstep(0.6, 1.0, s)
            ring.append(K.v(x, y, z, M=(min(1.0, fl), ed, a, wt), N=(0, 0, lv, 0), Q=(1, 0, 0, 0.25 * dirt * (1 - s))))
        rings.append(ring)
    K.rings_faces(rings)
    for k in range(chunks):
        i = rng.randrange(n)
        x, y = outward(*fo[i], E[i] * rng.uniform(0.3, 0.6))
        K.chunk(rng, x, y, Z0 + 0.02, rng.uniform(0.08, 0.2), rng.uniform(0.04, 0.08), 1, N=(0, 0, 0, 1))
    return K.finish(name)


# ---------------------------------------------------------------- 금
def build_crack(name, form, seed):
    rng = random.Random(seed)
    K = MB2()
    def branch(cum, pts, s, side, L, hw=0.15, wb=0.28, weeds=0.0):
        i = min(len(pts) - 2, max(1, int(s * (len(pts) - 1))))
        hx, hy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        h = math.atan2(hy, hx) + side * rng.uniform(0.45, 1.0)
        bp = walk(rng, pts[i][0], pts[i][1], h, L, 0.9, seed=seed + int(s * 100))
        K.strip(bp, hw, wb, seed + int(s * 77), weeds=weeds, fade_in=True, zoff=0.0015)
        return bp
    if form == "long":
        p = walk(rng, -5.0, 0.0, 0.0, 10.0, 0.5, seed=seed)
        cum = K.strip(p, 0.22, 0.42, seed)
        branch(cum, p, 0.3, 1, 2.2); branch(cum, p, 0.68, -1, 3.0); branch(cum, p, 0.82, 1, 1.3, 0.12, 0.22)
    elif form == "trans":
        p = walk(rng, 0.0, -3.2, math.pi / 2, 6.5, 0.7, seed=seed)
        cum = K.strip(p, 0.22, 0.4, seed)
        branch(cum, p, 0.55, 1, 1.6)
    elif form == "star":
        for k in range(4):
            h = 2 * math.pi * k / 4 + rng.uniform(-0.5, 0.5)
            p = walk(rng, 0.0, 0.0, h, rng.uniform(1.8, 3.2), 0.8, seed=seed + k)
            K.strip(p, 0.2, 0.38, seed + k * 5, fade_in=False, zoff=0.0008 * k)
            if k % 2 == 0:
                branch(None, p, 0.6, 1 if k else -1, 1.1, 0.12, 0.22)
    elif form == "weedy":
        p = walk(rng, -4.0, 0.0, 0.15, 8.0, 1.0, seed=seed)
        cum = K.strip(p, 0.26, 0.5, seed, weeds=1.0)
        branch(cum, p, 0.45, -1, 1.8, 0.16, 0.3, weeds=0.6)
    elif form == "sealed":
        p = walk(rng, -4.5, 0.0, 0.05, 9.0, 0.7, seed=seed)
        K.strip(p, 0.42, 0.3, seed, seal=1.0)
        i = len(p) // 2
        q = walk(rng, p[i][0], p[i][1], 1.0, 2.6, 0.9, seed=seed + 1)
        K.strip(q, 0.36, 0.24, seed + 5, seal=1.0, fade_in=True, zoff=0.0015)
    elif form == "gator":
        def prof(s, x, y):
            a = 0.0
            zone = (1 - sstep(0.4, 1.15, s))
            fl = 1.0 if (s < 0.35 and pnoise(x, y, seed + 5, 1.6) > 0.25) else 0.0
            return dict(z=Z0 + (0.0 if fl else 0.004 * (1 - s)), M=(fl, 0, a, 0), Q=(1, 0, zone, 0))
        disc(K, 2.1, 1.6, seed, prof, seg=36, jag=0.28)
        p = walk(rng, -3.4, 0.6, -0.2, 3.0, 0.6, seed=seed)
        K.strip(p, 0.2, 0.36, seed + 9, fade_in=False, zoff=0.002)
        p = walk(rng, 1.6, -0.4, -0.4, 2.4, 0.6, seed=seed + 1)
        K.strip(p, 0.18, 0.3, seed + 19, fade_in=True, zoff=0.002)
    return K.finish(name)


# ---------------------------------------------------------------- UV 아틀라스
def atlas_uv(obs):
    items = []   # (key, w, h)
    tops = {}
    for ob in obs:
        me = ob.data
        cell = me.attributes["cell"].data
        xs, ys = [], []
        for p in me.polygons:
            if cell[p.index].value == 0:
                for vi in p.vertices:
                    xs.append(me.vertices[vi].co.x); ys.append(me.vertices[vi].co.y)
        if xs:
            tops[ob.name] = (min(xs), min(ys))
            items.append(((ob.name, 0), max(xs) - min(xs), max(ys) - min(ys)))
        for k, (w, h) in ob["islands"].items():
            items.append(((ob.name, int(k)), w, h))
    for c, sz in CELLS.items():
        items.append((("_S", c), sz, sz))
    pad = 0.2
    best = None
    for W in [x * 0.25 for x in range(40, 200)]:
        if any(w + pad > W for _, w, _ in items):
            continue
        x = y = rowh = 0.0
        place = []
        for key, w, h in sorted(items, key=lambda t: -t[2]):
            if x + w + pad > W:
                x, y, rowh = 0.0, y + rowh, 0.0
            place.append((key, x + pad / 2, y + pad / 2))
            x += w + pad
            rowh = max(rowh, h + pad)
        S = max(W, y + rowh)
        if best is None or S < best[0]:
            best = (S, place)
    S, place = best
    org = {key: (px, py) for key, px, py in place}
    for ob in obs:
        me = ob.data
        uv = me.uv_layers["UVMap"]
        cell = me.attributes["cell"].data
        for p in me.polygons:
            c = cell[p.index].value
            for li in p.loop_indices:
                if c == 0:
                    co = me.vertices[me.loops[li].vertex_index].co
                    px, py = org[(ob.name, 0)]
                    x0, y0 = tops[ob.name]
                    u, v = px + co.x - x0, py + co.y - y0
                else:
                    key = ("_S", c) if c < 100 else (ob.name, c)
                    px, py = org[key]
                    lu, lv = uv.data[li].uv
                    u, v = px + lu, py + lv
                uv.data[li].uv = (u / S, v / S)
    return S


# ---------------------------------------------------------------- 셰이더
def build_material(S):
    mat = bpy.data.materials.get("RD2_Bake") or bpy.data.materials.new("RD2_Bake")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial")
    tc = node(nt, "ShaderNodeTexCoord")
    oi = node(nt, "ShaderNodeObjectInfo")
    sh = node(nt, "ShaderNodeVectorMath", operation="SCALE")
    L(oi.outputs["Random"], sh.inputs["Scale"])
    one = node(nt, "ShaderNodeCombineXYZ", X=91.0, Y=57.0, Z=13.0)
    L(one.outputs[0], sh.inputs[0])
    Pn = node(nt, "ShaderNodeVectorMath", operation="ADD")
    L(tc.outputs["Object"], Pn.inputs[0]); L(sh.outputs[0], Pn.inputs[1])
    P = Pn.outputs[0]
    Uv = node(nt, "ShaderNodeVectorMath", operation="SCALE"); Uv.inputs["Scale"].default_value = S
    L(tc.outputs["UV"], Uv.inputs[0])
    PU = Uv.outputs[0]                     # 칸 안 좌표 (스터드)

    def attr(nm):
        a = node(nt, "ShaderNodeAttribute", attribute_name="k" + nm)   # "N" 은 Cycles 의 노멀 이름이라 피함
        s = node(nt, "ShaderNodeSeparateColor"); L(a.outputs["Color"], s.inputs[0])
        return s.outputs[0], s.outputs[1], s.outputs[2], a.outputs["Alpha"]
    FLOOR, EDGE, ALPHA, WATER = attr("M")
    METAL, CONC, LEAF, STONE = attr("N")
    CRA, CRW, GATOR, GRAV = attr("Q")
    DUST, RUST, BRICK, GRATE = attr("D")
    WEED, _w1, _w2, _w3 = attr("W")

    def noi(scale, detail=4, rough=0.55, vec=None):
        n = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        L(vec or P, n.inputs["Vector"])
        return n.outputs["Fac"]

    def vor(scale, feat="F1", rand=1.0, vec=None):
        n = node(nt, "ShaderNodeTexVoronoi", feature=feat)
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        L(vec or P, n.inputs["Vector"])
        return n

    def M_(op, a, b=None):
        n = node(nt, "ShaderNodeMath", operation=op)
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L(x, n.inputs[k])
        return n.outputs[0]

    def mr(x, a, b, c=0.0, d=1.0):
        n = node(nt, "ShaderNodeMapRange", clamp=True)
        L(x, n.inputs["Value"])
        for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L(x, n.inputs[k])
        return n.outputs["Result"]

    def mixc(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MIX", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(x, tuple):
                sock.default_value = (*x, 1.0)
            else:
                L(x, sock)
        return n.outputs[2]

    def mixf(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="FLOAT", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[2], a), (n.inputs[3], b)):
            if isinstance(x, (int, float)):
                sock.default_value = x
            else:
                L(x, sock)
        return n.outputs[0]

    def sep(v):
        n = node(nt, "ShaderNodeSeparateColor"); L(v, n.inputs[0])
        return n.outputs[0], n.outputs[1], n.outputs[2]

    # --- 아스팔트 (Kit1 과 같은 값)
    n_big = noi(0.9, 3)
    n_mid = noi(4.0, 5)
    agg = vor(38.0)
    agg_dot = mr(agg.outputs["Distance"], 0.0, 0.18, 1.0, 0.0)
    asph = mixc(mr(n_big, 0.35, 0.65), (0.027, 0.027, 0.029), (0.04, 0.039, 0.039))
    asph = mixc(M_("MULTIPLY", agg_dot, mr(n_mid, 0.45, 0.6, 0.2, 0.7)), asph, (0.075, 0.072, 0.068))
    # 금 줄 (띠): 가로 위치 흔들기
    cra_j = M_("ADD", CRA, M_("MULTIPLY", M_("SUBTRACT", noi(18.0, 3), 0.5), 0.55))
    cra_j = M_("ADD", cra_j, M_("MULTIPLY", M_("SUBTRACT", noi(5.0, 2), 0.5), 0.3))
    SEAL = _w1
    core = mr(M_("SUBTRACT", M_("MULTIPLY", CRW, 0.5), cra_j), -0.03, 0.03)
    halo = M_("MULTIPLY", mr(cra_j, 0.15, 0.6, 1.0, 0.0), mr(CRW, 0.0, 0.2))
    # 거북등 금 (보로노이 경계)
    dn = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D"); dn.inputs["Scale"].default_value = 1.8
    L(P, dn.inputs["Vector"])
    dv = node(nt, "ShaderNodeVectorMath", operation="SUBTRACT"); L(dn.outputs["Color"], dv.inputs[0])
    dv.inputs[1].default_value = (0.5, 0.5, 0.5)
    dv2 = node(nt, "ShaderNodeVectorMath", operation="SCALE"); L(dv.outputs[0], dv2.inputs[0]); dv2.inputs["Scale"].default_value = 0.35
    Pd = node(nt, "ShaderNodeVectorMath", operation="ADD"); L(P, Pd.inputs[0]); L(dv2.outputs[0], Pd.inputs[1])
    gv = vor(2.3, "DISTANCE_TO_EDGE", vec=Pd.outputs[0])   # 일그러진 칸 (반듯한 다각형 금지)
    gzone = mr(M_("ADD", GATOR, M_("MULTIPLY", M_("SUBTRACT", noi(1.6, 3), 0.5), 0.6)), 0.35, 0.6)
    gw = M_("MULTIPLY", mixf(gzone, 0.008, 0.035), mr(noi(4.0, 3), 0.3, 0.7, 0.35, 1.5))
    gline = M_("MULTIPLY", mr(gv.outputs["Distance"], 0.0, gw, 1.0, 0.0), gzone)
    gcell = vor(2.3, vec=Pd.outputs[0])
    gc_r, gc_g, _gc_b = sep(gcell.outputs["Color"])
    core = M_("MULTIPLY", core, M_("SUBTRACT", 1.0, M_("MULTIPLY", SEAL, 0.75)))
    sealm = M_("MULTIPLY", mr(M_("SUBTRACT", M_("ADD", 0.48, M_("MULTIPLY", M_("SUBTRACT", noi(1.6, 4), 0.5), 0.7)), CRA), 0.0, 0.1), SEAL)
    spv = vor(9.0)
    spm = M_("MULTIPLY", mr(M_("SUBTRACT", M_("ADD", M_("MULTIPLY", CRW, 0.5), 0.1), cra_j), 0.0, 0.03),
             mr(spv.outputs["Distance"], 0.45, 0.25))
    spm = M_("MULTIPLY", M_("MULTIPLY", spm, mr(CRW, 0.02, 0.12)), M_("SUBTRACT", 1.0, SEAL))
    crk = M_("MAXIMUM", core, gline)
    asph = mixc(M_("MULTIPLY", halo, 0.55), asph, (0.022, 0.021, 0.02))
    asph = mixc(M_("MULTIPLY", M_("MULTIPLY", gzone, gc_r), 0.35), asph, (0.05, 0.048, 0.045))  # 조각마다 바랜 정도
    asph = mixc(spm, asph, mixc(mr(noi(11, 2), 0.3, 0.7), (0.05, 0.046, 0.04), (0.075, 0.07, 0.062)))   # 금 가장자리 떨어져 나간 골재
    asph = mixc(sealm, asph, mixc(mr(noi(2.0, 3), 0.3, 0.7), (0.007, 0.007, 0.008), (0.013, 0.013, 0.013)))   # 타르 메움
    asph = mixc(crk, asph, (0.008, 0.008, 0.008))
    # 콘크리트 먼지
    dmask = M_("MULTIPLY", DUST, mr(noi(2.6, 4), 0.3, 0.65))
    asph = mixc(M_("MULTIPLY", dmask, 0.75), asph, mixc(mr(noi(9, 3), 0.3, 0.7), (0.1, 0.098, 0.092), (0.15, 0.145, 0.135)))
    # 깨진 턱
    ed_c = mixc(mr(noi(9.0, 3), 0.3, 0.7), (0.07, 0.065, 0.058), (0.13, 0.12, 0.105))
    ed_c = mixc(M_("MULTIPLY", agg_dot, 0.8), ed_c, (0.2, 0.19, 0.17))
    # 흙
    peb = vor(11.0)
    peb_h = mr(peb.outputs["Distance"], 0.0, 0.32, 1.0, 0.0)
    dirt = mixc(mr(noi(3.0, 4), 0.35, 0.65), (0.034, 0.029, 0.023), (0.052, 0.045, 0.035))
    dirt = mixc(M_("MULTIPLY", peb_h, mr(noi(1.8, 2), 0.4, 0.6, 0.3, 1.0)), dirt, (0.085, 0.078, 0.068))
    wet = mr(noi(1.2, 3), 0.35, 0.5)
    dirt = mixc(M_("MULTIPLY", wet, 0.6), dirt, (0.022, 0.02, 0.017))
    # 자갈 (흩어진 알갱이, 2D)
    gp = vor(7.0)
    gp_r, gp_g, gp_b = sep(gp.outputs["Color"])
    gsize = mixf(gp_r, 0.2, 0.42)
    pebm = mr(M_("SUBTRACT", gsize, gp.outputs["Distance"]), 0.0, 0.03)
    pebm = M_("MULTIPLY", pebm, mr(M_("SUBTRACT", GRAV, gp_g), -0.02, 0.02))
    pebc = mixc(gp_b, (0.06, 0.057, 0.052), (0.17, 0.16, 0.145))
    pebc = mixc(M_("MULTIPLY", gp_r, 0.5), pebc, (0.12, 0.085, 0.05))
    pebc = mixc(M_("MULTIPLY", mr(gp.outputs["Distance"], 0.0, 0.3), 0.6), pebc, (0.03, 0.03, 0.03))
    # 쇠살·틀 (녹슨 주철)
    sepo = node(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sepo.inputs[0])
    OX, OY = sepo.outputs[0], sepo.outputs[1]
    slots = mr(M_("ABSOLUTE", M_("SINE", M_("MULTIPLY", OX, math.pi / 0.17))), 0.42, 0.55)   # 1 = 구멍
    rim = M_("MAXIMUM", mr(M_("ABSOLUTE", OY), 0.33, 0.36), mr(M_("ABSOLUTE", OX), 1.05, 1.08))
    midbar = mr(M_("ABSOLUTE", OX), 0.05, 0.08, 1.0, 0.0)
    hole = M_("MULTIPLY", M_("MULTIPLY", slots, M_("SUBTRACT", 1.0, rim)), M_("SUBTRACT", 1.0, midbar))
    hole = M_("MULTIPLY", hole, GRATE)
    rust_m = mr(M_("ADD", noi(2.2, 5, 0.6), M_("MULTIPLY", RUST, 0.12)), 0.42, 0.62)
    iron = mixc(rust_m, (0.035, 0.033, 0.031), (0.07, 0.038, 0.02))
    iron = mixc(hole, iron, mixc(mr(noi(5, 3), 0.4, 0.6), (0.004, 0.004, 0.004), (0.02, 0.016, 0.01)))
    # 낙엽
    def stretch(sx, sy):
        n = node(nt, "ShaderNodeVectorMath", operation="MULTIPLY")
        L(P, n.inputs[0]); n.inputs[1].default_value = (sx, sy, 1.0)
        return n.outputs[0]
    lv1 = vor(3.5, vec=stretch(1.0, 1.8)); lv2 = vor(5.5, vec=stretch(1.7, 1.0))   # 길쭉한 잎 두 방향, 거리는 칸 단위 (0..1)
    l1r, l1g, l1b = sep(lv1.outputs["Color"])
    l2r, l2g, l2b = sep(lv2.outputs["Color"])
    lthr = M_("ADD", LEAF, M_("MULTIPLY", M_("SUBTRACT", noi(1.4, 3), 0.5), 0.7))
    b1 = M_("MULTIPLY", mr(lv1.outputs["Distance"], mixf(l1b, 0.28, 0.4), 0.5, 1.0, 0.0), mr(M_("SUBTRACT", lthr, l1g), -0.05, 0.05))
    b2 = M_("MULTIPLY", mr(lv2.outputs["Distance"], mixf(l2b, 0.25, 0.36), 0.45, 1.0, 0.0), mr(M_("SUBTRACT", lthr, l2g), -0.05, 0.05))
    leafm = M_("MULTIPLY", mr(M_("MAXIMUM", b1, b2), 0.3, 0.6), mr(LEAF, 0.03, 0.15))   # 낙엽 없는 곳엔 안 생김
    leafc = mixc(l1r, (0.075, 0.045, 0.02), (0.055, 0.047, 0.026))
    leafc = mixc(M_("MULTIPLY", l1b, 0.7), leafc, (0.03, 0.022, 0.013))
    leafc = mixc(M_("MULTIPLY", mr(M_("MAXIMUM", b1, b2), 1.0, 0.4), 0.6), leafc, (0.02, 0.014, 0.008))
    # 잡초 (금 안)
    wv = vor(13.0)
    weedm = M_("MULTIPLY", mr(wv.outputs["Distance"], 0.1, 0.28, 1.0, 0.0), WEED)
    weedm = M_("MULTIPLY", weedm, mr(M_("SUBTRACT", M_("ADD", M_("MULTIPLY", CRW, 0.5), 0.22), cra_j), 0.0, 0.08))
    weedm = M_("MULTIPLY", weedm, mr(noi(0.9, 2), 0.42, 0.55))
    weedc = mixc(mr(noi(12, 2), 0.3, 0.7), (0.028, 0.045, 0.012), (0.07, 0.07, 0.025))
    # 공유 칸 (UV 기준)
    sv = vor(1.3, vec=PU)
    s_r, s_g, s_b = sep(sv.outputs["Color"])
    stone = mixc(s_r, (0.055, 0.053, 0.05), (0.15, 0.142, 0.13))
    stone = mixc(M_("MULTIPLY", s_g, 0.5), stone, (0.11, 0.08, 0.05))
    stone = mixc(M_("MULTIPLY", mr(noi(14, 3, vec=PU), 0.3, 0.7), 0.4), stone, (0.03, 0.03, 0.03))
    conc = mixc(mr(noi(3.0, 4, vec=PU), 0.3, 0.7), (0.15, 0.148, 0.14), (0.24, 0.235, 0.225))
    conc = mixc(M_("MULTIPLY", mr(vor(30.0, vec=PU).outputs["Distance"], 0.0, 0.15, 1.0, 0.0), 0.7), conc, (0.09, 0.088, 0.083))
    conc = mixc(M_("MULTIPLY", mr(noi(1.2, 3, vec=PU), 0.55, 0.7), 0.7), conc, (0.07, 0.065, 0.058))
    rustc = mixc(mr(noi(8.0, 4, vec=PU), 0.35, 0.65), (0.05, 0.03, 0.022), (0.12, 0.045, 0.016))
    brickc = mixc(mr(noi(5.0, 4, vec=PU), 0.3, 0.7), (0.15, 0.048, 0.028), (0.22, 0.085, 0.045))
    brickc = mixc(M_("MULTIPLY", mr(noi(18, 2, vec=PU), 0.55, 0.7), 0.6), brickc, (0.18, 0.17, 0.16))
    # 합치기
    col = mixc(EDGE, asph, ed_c)
    col = mixc(FLOOR, col, dirt)
    col = mixc(pebm, col, pebc)
    col = mixc(WATER, col, (0.012, 0.014, 0.015))
    col = mixc(METAL, col, iron)
    col = mixc(leafm, col, leafc)
    col = mixc(weedm, col, weedc)
    col = mixc(STONE, col, stone)
    col = mixc(CONC, col, conc)
    col = mixc(RUST, col, rustc)
    col = mixc(BRICK, col, brickc)
    rough = mixf(EDGE, mr(n_mid, 0.3, 0.7, 0.86, 0.96), 0.95)
    rough = mixf(FLOOR, rough, mixf(wet, 0.95, 0.6))
    rough = mixf(sealm, rough, mixf(mr(noi(2.0, 3), 0.3, 0.7), 0.6, 0.8))
    rough = mixf(pebm, rough, 0.8)
    rough = mixf(WATER, rough, 0.06)
    rough = mixf(METAL, rough, mixf(rust_m, 0.55, 0.9))
    rough = mixf(leafm, rough, 0.85)
    rough = mixf(M_("MAXIMUM", M_("MAXIMUM", STONE, CONC), M_("MAXIMUM", RUST, BRICK)), rough, 0.9)
    metal = M_("MULTIPLY", M_("MULTIPLY", METAL, M_("SUBTRACT", 1.0, hole)), mixf(rust_m, 0.6, 0.05))
    metal = M_("MULTIPLY", metal, M_("SUBTRACT", 1.0, leafm))
    metal = M_("ADD", metal, M_("MULTIPLY", RUST, 0.15))
    # 높이
    hgt = M_("ADD", M_("MULTIPLY", agg_dot, 0.004), M_("MULTIPLY", crk, -0.03))
    hgt = M_("ADD", hgt, M_("MULTIPLY", M_("MULTIPLY", gzone, gc_g), 0.012))
    hgt = M_("ADD", hgt, M_("ADD", M_("MULTIPLY", sealm, 0.008), M_("MULTIPLY", spm, -0.012)))
    hgt = mixf(FLOOR, hgt, M_("ADD", M_("MULTIPLY", peb_h, 0.03), M_("MULTIPLY", n_mid, 0.01)))
    hgt = mixf(EDGE, hgt, M_("MULTIPLY", noi(6, 4), 0.04))
    hgt = mixf(pebm, hgt, M_("ADD", 0.01, M_("MULTIPLY", mr(gp.outputs["Distance"], 0.0, 0.36, 1.0, 0.0), 0.035)))
    hgt = mixf(WATER, hgt, 0.0)
    hgt = mixf(METAL, hgt, M_("ADD", M_("MULTIPLY", hole, -0.04), M_("MULTIPLY", rust_m, 0.004)))
    hgt = mixf(leafm, hgt, M_("ADD", 0.012, M_("MULTIPLY", noi(20, 2), 0.006)))
    hgt = mixf(STONE, hgt, M_("MULTIPLY", noi(10, 4, vec=PU), 0.03))
    hgt = mixf(CONC, hgt, M_("MULTIPLY", noi(12, 4, vec=PU), 0.03))
    hgt = mixf(BRICK, hgt, M_("MULTIPLY", noi(15, 3, vec=PU), 0.025))
    bump = node(nt, "ShaderNodeBump", invert=False)
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 1.0
    L(hgt, bump.inputs["Height"])
    bsdf = node(nt, "ShaderNodeBsdfPrincipled")
    L(col, bsdf.inputs["Base Color"]); L(rough, bsdf.inputs["Roughness"]); L(metal, bsdf.inputs["Metallic"])
    L(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # 알파
    al = M_("ADD", ALPHA, M_("MULTIPLY", M_("SUBTRACT", noi(2.2, 4), 0.5), 0.55))
    al = mr(al, 0.32, 0.62)
    solid = M_("MAXIMUM", M_("MAXIMUM", METAL, FLOOR), M_("MAXIMUM", M_("MAXIMUM", STONE, CONC), M_("MAXIMUM", RUST, BRICK)))
    al = M_("MAXIMUM", al, solid)
    al = M_("MAXIMUM", al, M_("MAXIMUM", core, gline))
    al = M_("MAXIMUM", al, M_("MAXIMUM", sealm, spm))
    al = M_("MAXIMUM", al, M_("MAXIMUM", pebm, M_("MAXIMUM", leafm, weedm)))
    al = M_("MAXIMUM", al, M_("MULTIPLY", dmask, 0.9))
    outs = {"Color": col, "Rough": rough, "Metal": metal, "Alpha": al}
    for k, s in outs.items():
        e = node(nt, "ShaderNodeEmission")
        e.name = "OUT_" + k
        L(s, e.inputs["Color"])
    nb = nt.nodes.new("ShaderNodeBsdfPrincipled"); nb.name = "OUT_Normal"
    L(bump.outputs["Normal"], nb.inputs["Normal"])
    bsdf.name = "PREVIEW"
    L(bsdf.outputs[0], out.inputs["Surface"])
    tgt = nt.nodes.new("ShaderNodeTexImage"); tgt.name = "BAKE_TARGET"
    return mat


# ---------------------------------------------------------------- 단계
BUILDERS = {"drain": build_drain, "gravel": build_gravel, "debris": build_debris, "crack": build_crack}


def do_build():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    obs = [BUILDERS[kind](name, **kw) for name, kind, kw in KIT]
    for ob in obs:      # 피벗 = 가운데 (배수구는 쇠살 가운데 그대로)
        if "Drain" in ob.name:
            continue
        xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        for v in ob.data.vertices:
            v.co.x -= cx; v.co.y -= cy
    S = atlas_uv(obs)
    mat = build_material(S)
    x = 0.0
    for ob in obs:
        ob.data.materials.append(mat)
        xs = [v.co.x for v in ob.data.vertices]
        ob.location.x = x - min(xs)
        x += max(xs) - min(xs) + 1.5
    for ob in obs:
        zs = [v.co.z for v in ob.data.vertices]
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
        print("RES %s tris %d  z %.3f..%.3f  x %.2f..%.2f y %.2f..%.2f" % (ob.name, tris, min(zs), max(zs),
              min(xs), max(xs), min(ys), max(ys)))
    print("ATLAS %.2f studs -> %.0f px/stud" % (S, TEX / S))


def do_bake():
    R1_bake_names = None
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'
    sc.render.bake.margin = 6
    sc.render.bake.normal_space = 'TANGENT'
    obs = [o for o in sc.objects if o.name.startswith("RD_")]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True); o.hide_render = False
    bpy.context.view_layer.objects.active = obs[0]
    nt = bpy.data.materials["RD2_Bake"].node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tgt = nt.nodes["BAKE_TARGET"]
    imgs = {}
    for ch in ("Color", "Alpha", "Rough", "Metal", "Normal"):
        im = bpy.data.images.new("RD2_" + ch, TEX, TEX, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        im.generated_color = (0.5, 0.5, 1.0, 1.0) if ch == "Normal" else (0.0, 0.0, 0.0, 1.0)
        tgt.image = im; nt.nodes.active = tgt
        nt.links.new(nt.nodes["OUT_" + ch].outputs[0], out.inputs["Surface"])
        sc.cycles.samples = 4
        bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
        imgs[ch] = im
        print("BAKED", ch)
    nt.links.new(nt.nodes["PREVIEW"].outputs[0], out.inputs["Surface"])
    import array
    n = TEX * TEX * 4
    c = array.array('f', [0.0]) * n; imgs["Color"].pixels.foreach_get(c)
    a = array.array('f', [0.0]) * n; imgs["Alpha"].pixels.foreach_get(a)
    for i in range(0, n, 4):
        c[i] *= COLOR_GAIN; c[i + 1] *= COLOR_GAIN; c[i + 2] *= COLOR_GAIN
        c[i + 3] = a[i]
    rgba = bpy.data.images.new("RD2_ColorA", TEX, TEX, alpha=True)
    rgba.colorspace_settings.name = "sRGB"
    rgba.pixels.foreach_set(c)
    for im, fn in ((rgba, "Color"), (imgs["Normal"], "Normal"), (imgs["Rough"], "Roughness"), (imgs["Metal"], "Metalness")):
        im.filepath_raw = OUT + TEXN + fn + ".png"; im.file_format = 'PNG'
        im.save()
    print("SAVED 4 png")


def do_prev():
    sc = bpy.context.scene
    mat = bpy.data.materials.get("RD2_Prev") or bpy.data.materials.new("RD2_Prev")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    def img(fn, cs):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(OUT + TEXN + fn + ".png", check_existing=True)
        t.image.colorspace_settings.name = cs
        return t
    c = img("Color", "sRGB"); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    r = img("Roughness", "Non-Color"); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    m = img("Metalness", "Non-Color"); nt.links.new(m.outputs["Color"], b.inputs["Metallic"])
    nm = img("Normal", "Non-Color"); nn = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nm.outputs["Color"], nn.inputs["Color"]); nt.links.new(nn.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], o.inputs["Surface"])
    obs = [x for x in sc.objects if x.name.startswith("RD_")]
    # 두 줄로 놓기 (배수구·자갈·파편 / 금)
    x = [0.0, 0.0]
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(mat)
        row = 1 if "Crack" in ob.name else 0
        xs = [v.co.x for v in ob.data.vertices]
        ob.location = (x[row] - min(xs), -row * 9.0, 0)
        x[row] += max(xs) - min(xs) + 1.0
    xmax = max(x)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(xmax / 2, -4.5, -0.001))
    pl = bpy.context.active_object; pl.scale = (xmax + 8, 22, 1)
    pm = bpy.data.materials.new("Road"); pm.use_nodes = True
    pb = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = (0.045, 0.045, 0.048, 1); pb.inputs["Roughness"].default_value = 0.9
    pl.data.materials.append(pm)
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.0
    so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.2, 0.6)
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
    sc.world = w
    cam = bpy.data.cameras.new("Cam"); cam.lens = 30
    co = bpy.data.objects.new("Cam", cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 2000, 800
    sc.cycles.samples = 32
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    half = x[0] / 2
    shots = [("topA", (half / 2, 0, 30), (0, 0, 0), half + 2), ("topB", (half * 1.5, 0, 30), (0, 0, 0), half + 2),
             ("topC", (x[1] / 2, -9, 30), (0, 0, 0), x[1] + 2),
             ("eyeL", (xmax * 0.25, -14, 4.0), (math.radians(76), 0, 0), 0), ("eyeR", (xmax * 0.7, -22, 4.0), (math.radians(76), 0, 0), 0)]
    for tag, loc, rot, osc in shots:
        cam.type = 'ORTHO' if osc else 'PERSP'
        if osc:
            cam.ortho_scale = osc
        co.location = loc; co.rotation_euler = rot
        sc.render.filepath = OUT + "prev2_%s.png" % tag
        bpy.ops.render.render(write_still=True)
        print("PREV", tag)
    bpy.data.objects.remove(pl, do_unlink=True)
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials["RD2_Bake"])


def do_export():
    obs = [o for o in bpy.context.scene.objects if o.name.startswith("RD_")]
    for o in obs:
        o.location = (0, 0, 0)
    plain = bpy.data.materials.get("RD_Plain") or bpy.data.materials.new("RD_Plain")
    keep = {}
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        keep[o.name] = list(o.data.materials)
        o.data.materials.clear(); o.data.materials.append(plain)
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = OUT + "RoadDamage_Kit2.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    for o in obs:
        o.data.materials.clear()
        for m in keep[o.name]:
            o.data.materials.append(m)
    print("EXP", path, len(obs))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in args:
        args = ["build", "bake", "prev", "export"]
    os.makedirs(OUT, exist_ok=True)
    if "build" not in args and os.path.exists(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    import traceback
    try:
        if "build" in args:
            do_build()
        if "bake" in args:
            do_bake()
        if "prev" in args:
            do_prev()
        if "export" in args:
            do_export()
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    except Exception:
        traceback.print_exc()
