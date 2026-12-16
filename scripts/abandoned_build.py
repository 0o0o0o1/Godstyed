# Town2 ⑦-10d 생존자 흔적 4: 버려진 물건 키트 (Kit16) — 피난 때 버리고 간 쇼핑카트·유모차·캐리어·더플백·비닐봉투·옷 (몇 달 지남)
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/abandoned_build.py -- <build|bake|prev|export|all>
#   (build+export 는 짧음, bake+prev 는 CPU 로 오래 → 백그라운드. 일부 아틀라스만 다시 굽기: 환경 변수 K16_ONLY=Metal)
# 도구 함수(seg_box·lathe·tube·gshell·ico·drop_·clear_up·resolve·cull_bottom·Mod·output·unwrap·N·S·pick4·bake_to·save·gpu·
#   tex_mat·flat·boxo)는 campfire_build.py(Kit15)를 그대로 불러 씀 → 그 파일의 함수 이름·인자를 바꾸면 여기도 확인.
# 크기 (2026-12-16) — 캐릭터 5 기준으로 손잡이가 허리쯤 오게 (1 m ≈ 3.1~3.3 스터드, Kit15 의 3.6 보다 조금 작게: 카트 손잡이 3.6 은 너무 큼)
#   쇼핑카트: 바구니 위 테 2.85 × 길이 2.85 × 폭 1.84, 손잡이 높이 3.15, 바퀴 Ø0.4
#   유모차: 손잡이 3.25, 뒷바퀴 Ø0.84 · 앞 겹바퀴 Ø0.44, 의자 폭 1.2, 덮개 반지름 0.8
#   캐리어: 1.5 × 0.84 × 2.2 (바퀴 포함), 늘인 손잡이 3.12 · 더플백 길이 2.1 Ø0.9 · 비닐봉투 0.85 안팎
# 원리 (Kit13~15 와 같음)
#   - 부품(L_)만 UV·텍스처를 굽고 모듈은 부품 복제 → 아틀라스 공유. 옷처럼 자리에 맞춰 덮이는 것은 모듈 자리에서 만든 하나뿐인 부품.
#   - 아틀라스 2장: Metal(철사·틀·플라스틱·고무·캐리어 껍데기, 금속도 맵 포함) / Soft(천·옷·더플백·비닐봉투).
#   - 카트 철망은 진짜 관(4각)으로 — 알파 판 안 씀 (Roblox 뒷면 안 그림·알파 깜빡임). 넘어진 것은 밑·안이 보이므로 바퀴·축·안감까지 만듦.
#   - 오래 버려짐: 아연 흐려짐·아래쪽 녹과 흘러내린 녹 줄, 천은 해에 바래고 빗물 얼룩(흙색), 비닐은 흙 묻음. 흰 곰팡이·거북등 금 무늬 금지.
# 좌표: 앞 = −y, 바닥 = z 0, 원점 = 바닥 가운데. 내보낼 때 Z 180° (Kit8·12~15 규칙) → Roblox 지역 X = −x, Z = +y.
# 결과 exports/abandoned/: Abandoned_Kit16.fbx, kit16_mesh.json(off·size·tris·atlas·mod), K16_{Metal,Soft}_*.png, prev_*.png
import bpy, bmesh, json, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix, noise

__name__ = "k15lib"
exec(compile(open("D:/god/scripts/campfire_build.py", encoding="utf-8").read(), "campfire_build.py", "exec"), globals())
__name__ = "__main__"

OUT = "D:/god/exports/abandoned/"
os.makedirs(OUT, exist_ok=True)
BLEND = OUT + "kit16.blend"
TEX = 2048
MATS = ["Wire", "Plastic", "Rubber", "Shell", "Fabric", "Film"]
MI = {m: i for i, m in enumerate(MATS)}
ATLASES = ("Metal", "Soft")


def lerp(a, b, t):
    return a + (b - a) * t


def xf(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def ground0(bm):
    zm = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zm


def rustz(p):
    return (.1, .25 + .75 * (1 - sm(.15, 2.0, p.z)), 0, 1)


def wheel(Rw, w, seg=14, hub_col=.35):
    """바퀴: x 축으로 굴러감, 가운데 원점. 고무 타이어 + 플라스틱 허브."""
    prof = [(0, -w * .32), (Rw * .3, -w * .32), (Rw * .5, -w * .45), (Rw * .8, -w * .5), (Rw * .95, -w * .42), (Rw, -w * .2),
            (Rw, w * .2), (Rw * .95, w * .42), (Rw * .8, w * .5), (Rw * .5, w * .45), (Rw * .3, w * .32), (0, w * .32)]
    bm = lathe(prof, seg)
    for f in bm.faces:
        rr = min(math.hypot(v.co.x, v.co.y) for v in f.verts)
        if rr > Rw * .72:
            paint(bm, [f], "Rubber", (.1, 0, 0, 1))
        else:
            paint(bm, [f], "Plastic", (hub_col, 0, 0, 1))
    xf(bm, Ry(math.pi / 2))
    return bm


def put_bm(dst, src, M=None):
    if M is not None:
        xf(src, M)
    absorb(dst, src)


# ---------------------------------------------------------------- 쇼핑카트
def cart_pt(s, a, h):
    """s 옆(±1), a 앞(0)→뒤(1), h 바닥(0)→위 테(1)."""
    fx, fy = lerp(.60, .72, a), lerp(-1.15, 1.20, a)
    rx, ry = lerp(.80, .92, a), lerp(-1.55, 1.30, a)
    return Vector((s * lerp(fx, rx, h), lerp(fy, ry, h), lerp(1.45, 2.85, h)))


def end_pt(a, u, h):
    p = cart_pt(1, a, h)
    return Vector((u * p.x, p.y, p.z))


def perim(h, k=6, bv=.06):
    c = [cart_pt(-1, 0, h), cart_pt(1, 0, h), cart_pt(1, 1, h), cart_pt(-1, 1, h)]
    pts = []
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        d = b - a; L = d.length; d.normalize()
        for j in range(k + 1):
            pts.append(a + d * (bv + (L - 2 * bv) * j / k))
    return pts


def cart(name, R):
    bm = new_bm(); W = []
    for a in [k / 16 for k in range(17)]:
        for s in (-1, 1):
            W += tube(bm, [cart_pt(s, a, 0), cart_pt(s, a, 1)], .013, 4)
    for u in [-1 + 2 * k / 8 for k in range(1, 8)]:
        for a in (0, 1):
            W += tube(bm, [end_pt(a, u, 0), end_pt(a, u, 1)], .013, 4)
    for u in [-1 + 2 * k / 10 for k in range(1, 10)]:
        W += tube(bm, [end_pt(0, u, 0), end_pt(1, u, 0)], .012, 4)
    for a in (.25, .5, .75):
        W += tube(bm, [cart_pt(-1, a, 0), cart_pt(1, a, 0)], .012, 4)
    for h, r in ((0, .022), (.36, .013), (.7, .013), (1, .03)):
        W += tube(bm, perim(h), r, 6 if r > .02 else 4, closed=True)

    def rail(s, y):
        return Vector((s * lerp(.55, .70, (y + 1.05) / 2.43), y, .55))
    for s in (-1, 1):
        W += tube(bm, [rail(s, -1.05), rail(s, 1.38)], .032, 6)
        u0, u1 = Vector((s * .70, 1.38, .55)), Vector((s * .92, 1.62, 3.15))
        W += tube(bm, [u0, u1], .03, 6)
        upz = lambda z: u0.lerp(u1, (z - .55) / 2.6)
        W += tube(bm, [cart_pt(s, 1, 1), upz(2.85)], .018, 4)
        W += tube(bm, [cart_pt(s, 1, 0), upz(1.45)], .018, 4)
        W += tube(bm, [cart_pt(s, 0, 0), rail(s, -.95)], .022, 6)
        p = cart_pt(s, .5, 0); W += tube(bm, [p, rail(s, p.y)], .018, 4)
    W += tube(bm, [rail(-1, -1.05), rail(1, -1.05)], .03, 6)
    for x in (-.4, -.2, 0, .2, .4):
        W += tube(bm, [Vector((x, -.85, .6)), Vector((x, 1.2, .6))], .012, 4)
    for y in (-.85, .2, 1.2):
        xx = lerp(.55, .70, (y + 1.05) / 2.43)
        W += tube(bm, [Vector((-xx, y, .58)), Vector((xx, y, .58))], .015, 4)
    paintv(bm, W, "Wire", rustz)
    H = tube(bm, [Vector((x, 1.62, 3.15)) for x in (-.98, -.5, 0, .5, .98)], .062, 8)
    paint(bm, H, "Plastic", (.1, 0, 0, 1))
    fl = seg_box((.7, .028, .28), (5, 1, 3), .02)            # 아이 의자 판 (뒤 문 안쪽)
    paint(fl, fl.faces, "Plastic", (.1, 0, 0, 1)); put_bm(bm, fl, T(0, 1.08, 2.42) @ Rx(-.22))
    for x, y in ((-.55, -1.0), (.55, -1.0), (-.70, 1.35), (.70, 1.35)):
        pl = seg_box((.08, .08, .015), (1, 1, 1), .005); paintv(pl, pl.faces, "Wire", rustz); put_bm(bm, pl, T(x, y, .52))
        for sx in (-1, 1):
            f = seg_box((.008, .075, .17), (1, 2, 3), .004); paintv(f, f.faces, "Wire", lambda p: (.1, 1, 0, 1)); put_bm(bm, f, T(x + sx * .065, y + .04, .35))
        put_bm(bm, wheel(.2, .09, 12), T(x, y + .06, .2))
    sd = R.uniform(0, 99)
    for v in bm.verts:                                  # 오른쪽 벽 찌그러짐 + 철망 조금 휨
        p = v.co
        if p.z > 1.3:
            w = math.exp(-((p.y - .1) / .5) ** 2 - ((p.z - 2.3) / .45) ** 2) * sm(.3, .8, p.x)
            p.x -= .14 * w
            p.x += .012 * nz(p.y * 2, p.z * 2, sd); p.y += .01 * nz(p.x * 2, p.z * 2, sd + 3)
    return lib(bm, name, "Metal")


# ---------------------------------------------------------------- 유모차
def rl(s, t):
    return Vector((s * lerp(.80, .76, t), lerp(.9, 1.35, t), lerp(.42, 3.25, t)))


def rlz(s, z):
    return rl(s, (z - .42) / 2.83)


CAN_C = Vector((0, 1.0, 2.15))


def stroller_frame(name, R):
    bm = new_bm(); W = []; P = []
    for s in (-1, 1):
        J = rlz(s, 1.75); f0 = Vector((s * .74, -1.15, .46))
        flz = lambda y: f0.lerp(J, (y + 1.15) / (J.y + 1.15))
        W += tube(bm, [rl(s, 0), rl(s, 1)], .03, 8)
        W += tube(bm, [f0, J], .028, 8)
        rail = [Vector((s * .665, -.42, 1.36)), Vector((s * .665, .55, 1.28)), Vector((s * .665, .8, 1.85)), Vector((s * .665, .95, 2.36))]
        W += tube(bm, rail, .025, 6)
        W += tube(bm, [flz(-.42), rail[0]], .022, 6)
        W += tube(bm, [rail[1], J], .022, 6)
        W += tube(bm, [rail[3], rlz(s, 2.36)], .022, 6)
        W += tube(bm, [Vector((s * .70, CAN_C.y, CAN_C.z)), rlz(s, CAN_C.z)], .02, 6)
        W += tube(bm, [Vector((s * .72, -.66, flz(-.66).z)), Vector((s * .72, -.66, .88))], .02, 6)
        hb = lathe([(0, 0), (.05, 0), (.055, .04), (.05, .08), (0, .08)], 12)
        paint(hb, hb.faces, "Plastic", (.6, 0, 0, 1)); put_bm(bm, hb, T(.64 if s > 0 else -.72, CAN_C.y, CAN_C.z) @ Ry(math.pi / 2))
        th = [math.radians(lerp(-5, 150, k / 14)) for k in range(15)]
        arc = [CAN_C + Vector((s * .62, .745 * math.cos(t), .745 * math.sin(t))) for t in th]
        W += tube(bm, arc, .016, 5)
        W += tube(bm, [CAN_C + Vector((s * .62, 0, 0)), arc[0]], .014, 5)
        W += tube(bm, [CAN_C + Vector((s * .62, 0, 0)), arc[-1]], .014, 5)
        hs = seg_box((.05, .06, .06), (1, 1, 1), .02); paint(hs, hs.faces, "Plastic", (.6, 0, 0, 1)); put_bm(bm, hs, T(s * .74, -1.15, .44))
        for dx in (-.055, .055):
            put_bm(bm, wheel(.22, .06, 12, .6), T(s * .74 + dx, -1.15, .22))
        put_bm(bm, wheel(.42, .12, 18, .6), T(s * .88, .9, .42))
    W += tube(bm, [rl(-1, 1), rl(1, 1)], .03, 8)
    W += tube(bm, [Vector((-.95, .9, .42)), Vector((.95, .9, .42))], .025, 6)
    paintv(bm, W, "Wire", lambda p: (.6, .2 + .8 * (1 - sm(.2, 1.8, p.z)), 0, 1))
    G_ = tube(bm, [Vector((x, 1.35, 3.25)) for x in (-.56, 0, .56)], .052, 8)
    paint(bm, G_, "Rubber", (.6, 0, 0, 1))
    P += tube(bm, [Vector((x, -.66, .88)) for x in (-.74, 0, .74)], .028, 6)
    paint(bm, P, "Plastic", (.6, 0, 0, 1))
    return lib(bm, name, "Metal")


def resample(pts, n):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    out = []
    for k in range(n + 1):
        d = L[-1] * k / n
        i = max(j for j in range(len(L) - 1) if L[j] <= d + 1e-9) if d < L[-1] else len(L) - 2
        t = (d - L[i]) / max(1e-9, L[i + 1] - L[i])
        out.append(pts[i].lerp(pts[i + 1], min(1, t)))
    return out


def seat(name, R):
    path = resample([Vector(p) for p in ((-.60, 1.0), (-.42, 1.33), (0, 1.22), (.5, 1.24), (.72, 1.7), (.93, 2.32))], 26)
    sd = R.uniform(0, 99); nu = 14; P = []
    for i in range(nu + 1):
        u = -1 + 2 * i / nu; row = []
        for j, q in enumerate(path):
            y, z = q.x, q.y
            pan = sm(-.5, -.35, y) * (1 - sm(.45, .6, y))
            z += pan * (.1 * abs(u) ** 4 - .045 * (1 - u * u)) + .012 * nz(u * 3, y * 3, sd)
            row.append(Vector((u * .60, y + (1 - pan) * .008 * nz(u * 4, z * 3, sd + 2), z)))
        P.append(row)
    bm = new_bm()
    fs = gshell(bm, P, .06, Vector((0, -1, 1)))
    paint(bm, fs, "Fabric", (.1, 0, 0, 1))
    return lib(bm, name, "Soft")


def canopy(name, R):
    sd = R.uniform(0, 99); nu, nv = 14, 22; P = []

    def tmax(u):
        return math.radians(150 - 10 * abs(nz(u * 3, sd, 0)) - 28 * math.exp(-((u - .35) / .13) ** 2))
    for i in range(nu + 1):
        u = -1 + 2 * i / nu; row = []
        for j in range(nv + 1):
            th = lerp(math.radians(-5), tmax(u), j / nv)
            r = .80 + .012 * nz(u * 3, th * 2, sd + 1) - .02 * (1 - abs(u)) * math.sin(th * 3) ** 2
            row.append(CAN_C + Vector((u * (.62 + .04 * j / nv), r * math.cos(th), r * math.sin(th))))
        P.append(row)
    bm = new_bm()
    fs = gshell(bm, P, .025, Vector((0, .3, 1)))
    F = []                                             # 찢어져 늘어진 조각
    for i in range(6):
        u = .2 + .3 * i / 5; th = tmax(u) + .02
        e = CAN_C + Vector((u * .64, .795 * math.cos(th), .795 * math.sin(th)))
        F.append([e + Vector((0, -.035 * k + .01 * nz(u * 5, k, sd), -.11 * k + .01 * nz(k, u * 5, sd + 4))) for k in range(7)])
    fs += gshell(bm, F, .02, Vector((0, -1, 0)))
    paint(bm, fs, "Fabric", (.1, 0, 0, 1))
    return lib(bm, name, "Soft")


def sbasket(name, R):
    bm = seg_box((.48, .42, .17), (6, 6, 2), .05); sd = R.uniform(0, 99)
    for v in bm.verts:
        v.co.z -= .04 * (1 - (v.co.x / .48) ** 2) * (1 - (v.co.y / .42) ** 2) - .01 * nz(v.co.x * 4, v.co.y * 4, sd)
    xf(bm, T(0, .32, .64))
    paint(bm, bm.faces, "Fabric", (.85, 0, 0, 1))
    return lib(bm, name, "Soft")


# ---------------------------------------------------------------- 캐리어
def case(name, R, col):
    hx, hy, hz = .75, .42, 1.0; zc = hz + .2
    bm = seg_box((hx, hy, hz), (20, 6, 14), .1); sd = R.uniform(0, 99)
    for v in bm.verts:
        x, y, z = v.co
        if abs(y) > hy - .06:
            g = max(math.exp(-((x - k) / .05) ** 2) for k in (-.45, -.15, .15, .45)) * sm(.95, .8, abs(z) / hz)
            y -= math.copysign(.028 * g, y)
        d = math.exp(-((x - .55) / .22) ** 2 - ((z + .62) / .25) ** 2) * sm(.2, .42, -y)
        y += .07 * d
        y += .006 * nz(x * 3, z * 3, sd) * (abs(y) > .3)
        v.co = Vector((x, y, z + zc))
    paintv(bm, bm.faces, "Shell", lambda p: (col, 1.0 if abs(p.y) < .01 else 0.0, 0, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            hs = seg_box((.07, .07, .05), (1, 1, 1), .02); paint(hs, hs.faces, "Plastic", (.6, 0, 0, 1)); put_bm(bm, hs, T(sx * .64, sy * .33, .155))
            put_bm(bm, wheel(.08, .05, 10, .6), T(sx * .64, sy * .33, .08))
    W = []
    for sx in (-1, 1):
        W += tube(bm, [Vector((sx * .38, .28, 2.15)), Vector((sx * .38, .28, 3.0))], .028, 6)
    paint(bm, W, "Wire", (.85, .3, 0, 1))
    P = tube(bm, [Vector(p) for p in ((-.38, .28, 2.98), (-.36, .28, 3.1), (0, .28, 3.12), (.36, .28, 3.1), (.38, .28, 2.98))], .045, 6)
    P += tube(bm, [Vector(p) for p in ((-.22, 0, 2.17), (-.18, 0, 2.3), (.18, 0, 2.3), (.22, 0, 2.17))], .035, 6)
    paint(bm, P, "Plastic", (.6, 0, 0, 1))
    return lib(bm, name, "Metal")


def tray(h, t, r, n, col):
    """뚜껑 없는 껍데기 그릇 (가운데 원점, 바깥 = 껍데기, 안 = 안감 b 1)."""
    o = seg_box(h, n, r)
    i = seg_box((h[0] - t, h[1] - t, h[2] - t / 2), n, max(.01, r - t))
    xf(i, T(0, 0, t / 2))
    for b in (o, i):
        b.normal_update()
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.normal.z > .5 and f.calc_center_median().z > 0], context="FACES")
    paint(o, o.faces, "Shell", (col, 0, 0, 1)); paint(i, i.faces, "Shell", (col, 0, 1, 1))
    absorb(o, i)
    nf = bmesh.ops.bridge_loops(o, edges=[e for e in o.edges if e.is_boundary])["faces"]
    paint(o, nf, "Shell", (col, 0, 0, 1))
    return o


def case_tray(name, R, hz, col, wheels):
    bm = tray((.75, 1.0, hz), .035, .07, (10, 14, 3), col); sd = R.uniform(0, 99)
    for v in bm.verts:
        v.co += Vector((.006 * nz(v.co.x * 3, v.co.y * 3, sd), .006 * nz(v.co.y * 3, v.co.z * 3, sd + 1), 0))
    xf(bm, T(0, 0, hz))
    if wheels:
        for sx in (-1, 1):
            hs = seg_box((.07, .05, .07), (1, 1, 1), .02); paint(hs, hs.faces, "Plastic", (.6, 0, 0, 1)); put_bm(bm, hs, T(sx * .6, -1.03, .1))
            put_bm(bm, wheel(.075, .045, 10, .6), T(sx * .6, -1.08, .085))
    return lib(bm, name, "Metal")


# ---------------------------------------------------------------- 더플백·비닐봉투·옷
def duffel(name, R, strap=True):
    L = 2.1; sd = R.uniform(0, 99)
    bm = lathe([(0, 0), (.28, 0), (.38, .04), (.44, .14), (.45, .3), (.45, L - .3), (.44, L - .14), (.38, L - .04), (.28, L), (0, L)], 18)
    xf(bm, T(-L / 2, 0, 0) @ Ry(math.pi / 2))
    for v in bm.verts:
        x, y, z = v.co
        z *= .72
        if z < -.2:
            z = -.2 + (z + .2) * .25
        y *= 1 + .08 * (1 - (z / .32) ** 2)
        v.co = Vector((x, y, z)) + Vector((0, 0, 1)) * .025 * nz(x * 2.5, y * 3, sd) + v.co.normalized() * .015 * nz(x * 6, y * 6, z * 6 + sd)
    ground0(bm)
    zt = max(v.co.z for v in bm.verts)
    paintv(bm, bm.faces, "Fabric", lambda p: (.35, 0, 1.0 if (abs(p.y) < .04 and p.z > zt - .12) else 0.0, 1))
    S_ = []
    for yy in (-.09, .09):
        S_ += tube(bm, [Vector((lerp(-.34, .34, t), yy + .1 * math.sin(math.pi * t), zt - .04 + .2 * math.sin(math.pi * t))) for t in [k / 10 for k in range(11)]], .03, 6)
    if strap:
        S_ += tube(bm, [Vector(p) for p in ((-1.0, .25, .42), (-1.08, .6, .06), (-.4, .86, .035), (.4, .88, .035), (1.08, .6, .06), (1.0, .25, .42))], .045, 6, flat=.35, up=Vector((0, 0, 1)))
    paint(bm, S_, "Fabric", (.35, 0, 1, 1))
    return lib(bm, name, "Soft")


def pbag(name, R, col, s=1.0):
    """묶은 비닐봉투: 짐이 찬 몸통(세로 구김) → 위로 모아 묶은 목 → 매듭 + 늘어진 손잡이 귀 둘."""
    bm = ico(R, (.4 * s, .34 * s, .44 * s), 3, .16); sd = R.uniform(0, 99)
    for v in bm.verts:
        x, y, z = v.co
        if z < -.24 * s:
            z = -.24 * s + (z + .24 * s) * .2
        a = math.atan2(y, x)
        cre = .035 * s * (1 - abs(nz(a * 2.2, z * 1.5 / s, sd))) ** 3       # 세로로 접힌 구김
        q = Vector((x, y, 0)); r = q.length
        if r > 1e-4:
            q *= (r - cre) / r
        g = sm(.12 * s, .44 * s, z)                                       # 위로 모은 목
        q *= 1 - .65 * g ** 1.5
        v.co = Vector((q.x, q.y, z + .015 * s * g))
    zt = max(v.co.z for v in bm.verts)
    kn = ico(R, (.09 * s, .075 * s, .045 * s), 2, .25); xf(kn, T(0, 0, zt - .005 * s)); absorb(bm, kn)
    for sx in (-1, 1):
        e = ico(R, (.2 * s, .03 * s, .1 * s), 2, .25)
        for v in e.verts:
            v.co.z -= .5 * (v.co.x * sx / s) ** 2 * 1.6       # 바깥으로 늘어짐
        xf(e, T(sx * .1 * s, R.uniform(-.03, .03) * s, zt - .02 * s) @ Rz(R.uniform(-.5, .5)) @ Ry(sx * R.uniform(.9, 1.25)) @ T(sx * .14 * s, 0, 0)); absorb(bm, e)
    ground0(bm)
    paint(bm, bm.faces, "Film", (col, 0, 0, 1))
    return lib(bm, name, "Soft")


def cloth(name, m, R, cx, cy, ang, W, H, gc, under=None, nx=26, ny=22, t=.035, amp=.16, shirt=False):
    """옷 한 벌: 아래 것을 덮어 늘어진 두께 있는 천 (Kit15 blanket 과 같은 방식) — 구겨진 능선 주름, 들쭉날쭉한 가장자리,
    shirt=True 면 위쪽 줄이 소매로 넓어진 윗옷 모양."""
    under = m.under() if under is None else under
    tree = tree_of(under); sd = R.uniform(0, 99); ca, sa = math.cos(ang), math.sin(ang)
    P = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            vn = j / ny - .5
            u = (-.5 + i / nx) * W; v = vn * H
            if shirt:
                u *= .62 + .7 * sm(.12, .22, vn) - .1 * sm(.4, .5, vn) * (1 - abs(i / nx - .5) * 2)
            k = .07 * nz(u * 2, v * 2, sd + 9)
            if i in (0, nx) or j in (0, ny):
                k += .2 * nz(u * 1.5, v * 1.5, sd)
            u *= 1 + k; v *= 1 + k
            P[i, j] = (cx + u * ca - v * sa, cy + u * sa + v * ca)
    Z = {k: surf_max(tree, *p, .6 * W / nx) + .014 for k, p in P.items()}
    cell = W / nx
    for _ in range(16):
        for i in range(nx + 1):
            for j in range(ny + 1):
                nb = max(Z.get((i + di, j + dj), -9) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                Z[i, j] = max(Z[i, j], nb - 1.5 * cell)

    def fold(i, j):
        x, y = P[i, j]
        e = min(1, min(i, nx - i, j, ny - j) / 2.5)
        a_, b_ = x * ca + y * sa, -x * sa + y * ca
        r1 = 1 - abs(nz(a_ * 2.4, b_ * .9, sd + 2)); r2 = 1 - abs(nz(a_ * .8 + 3, b_ * 2.8, sd + 7))
        curl = .05 * (1 - e) * max(0, nz(a_ * 3, b_ * 3, sd + 11))
        return e * (amp * r1 ** 4 + amp * .7 * r2 ** 4 + .03 * nz(x * 5, y * 5, sd + 5)) + curl
    bm = new_bm()
    top, rest = hshell(bm, nx, ny, lambda i, j: P[i, j], lambda i, j: Z[i, j] + t + max(0, fold(i, j)), lambda i, j: Z[i, j])
    paint(bm, top + rest, "Fabric", (.6, gc, 0, 1))
    o = lib(bm, name, "Soft")
    if under:
        resolve(o, under)
    cull_bottom(o, under)
    return o


# ---------------------------------------------------------------- 모듈
def build_modules(R):
    mods = []
    cart("L_cart", R)
    stroller_frame("L_sFrame", R); seat("L_sSeat", R); canopy("L_sCanopy", R); sbasket("L_sBasket", R)
    case("L_case", R, .1); case_tray("L_trayB", R, .2, .6, True); case_tray("L_trayL", R, .15, .6, False)
    duffel("L_duffel", R); duffel("L_duffelC", R, False)
    pbag("L_bagW", R, .1); pbag("L_bagB", R, .5, .85); pbag("L_bagK", R, .9, 1.1)
    ST = ("L_sFrame", "L_sSeat", "L_sCanopy", "L_sBasket")

    # 1. 선 카트 + 안에 더플백·봉투
    m = Mod("AB_Cart"); m.put("L_cart", drop=False)
    m.put("L_duffelC", T(0, .05, 0) @ Rz(math.pi / 2 + .08))
    m.put("L_bagW", T(.2, -.75, 0) @ Rz(.6))
    mods.append(m)

    # 2. 옆으로 넘어진 카트 (+x 쪽이 땅, 바구니 입구 = +x) + 쏟아진 옷·봉투
    m = Mod("AB_CartFallen")
    m.put("L_cart", Rz(.25) @ T(-1.6, 0, 0) @ Ry(math.pi / 2), axis=(-math.sin(.25), math.cos(.25)), bmax=.3)
    cloth("L_clA", m, R, 2.75, .4, .4, 1.5, 1.2, .1, shirt=True); m.put("L_clA", drop=False)
    cloth("L_clB", m, R, 2.55, -1.15, -.3, 1.1, 1.0, .6); m.put("L_clB", drop=False)
    m.put("L_bagB", T(3.3, 1.5, 0) @ Rz(1.1))
    m.put("L_bagW", T(2.2, -2.1, 0) @ Rz(2.3) @ Rx(1.3), axis=(math.cos(2.3), math.sin(2.3)))
    mods.append(m)

    # 3. 선 유모차 + 의자에 아기 담요
    m = Mod("AB_Stroller")
    for p in ST:
        m.put(p, drop=False)
    cloth("L_clC", m, R, 0, -.12, .12, .9, .8, .35, under=[m.tmp[1]], nx=14, ny=12, t=.03, amp=.06); m.put("L_clC", drop=False)
    mods.append(m)

    # 4. 넘어진 유모차 (+x 쪽이 땅) + 떨어진 담요
    m = Mod("AB_StrollerFallen")
    a = -.4
    m.put("L_sFrame", Rz(a) @ T(-1.6, 0, 0) @ Ry(math.pi / 2), axis=(-math.sin(a), math.cos(a)), bmax=.3)
    M = m.items[-1][1]
    for p in ST[1:]:
        m.put(p, M, drop=False)
    cloth("L_clD", m, R, .4, -1.9, .3, 1.0, .9, .35, t=.03, amp=.08); m.put("L_clD", drop=False)
    mods.append(m)

    # 5. 선 캐리어 (손잡이 뺀)
    m = Mod("AB_Case"); m.put("L_case", Rz(.15), drop=False); mods.append(m)

    # 6. 열려 옷 쏟아진 캐리어 (바닥 껍데기 + 옆에 펼친 뚜껑)
    m = Mod("AB_CaseOpen")
    m.put("L_trayB", drop=False); m.put("L_trayL", T(1.58, 0, 0), drop=False)
    cloth("L_clE", m, R, 0, .25, .1, 1.3, 1.4, .2, amp=.13, shirt=True); m.put("L_clE", drop=False)
    cloth("L_clF", m, R, -.95, -.35, .5, 1.4, 1.2, .85, shirt=True); m.put("L_clF", drop=False)
    cloth("L_clG", m, R, 1.58, .3, -.2, 1.0, 1.1, .45, amp=.1); m.put("L_clG", drop=False)
    m.put("L_bagK", T(.3, -1.95, 0) @ Rz(.4))
    mods.append(m)

    # 7. 더플백 + 봉투 둘
    m = Mod("AB_Duffel"); m.put("L_duffel", Rz(.2), drop=False)
    m.put("L_bagW", T(.3, 1.25, 0) @ Rz(.4)); m.put("L_bagB", T(-1.0, 1.15, 0) @ Rz(2.0))
    mods.append(m)

    # 8. 흩어진 옷 + 누운 봉투
    m = Mod("AB_Clothes")
    cloth("L_clH", m, R, 0, 0, .3, 1.7, 1.5, .1, shirt=True); m.put("L_clH", drop=False)
    cloth("L_clI", m, R, 1.3, .7, -.5, 1.1, .9, .6); m.put("L_clI", drop=False)
    cloth("L_clJ", m, R, -.7, 1.4, 1.2, 1.4, 1.2, .85, shirt=True); m.put("L_clJ", drop=False)
    m.put("L_bagW", T(.9, -1.3, 0) @ Rz(.5) @ Ry(1.4), axis=(math.cos(.5), math.sin(.5)))
    mods.append(m)
    return mods


def do_build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R = random.Random(16016)
    mods = build_modules(R)
    for m in mods:
        m.free()
    libs = [o for o in bpy.data.objects if o.name.startswith("L_")]
    for o in libs:
        for p in o.data.polygons:
            p.use_smooth = True
    for tag in ATLASES:
        unwrap([o for o in libs if o["atlas"] == tag], tag)
    for m in mods:
        output(m)
    for o in bpy.data.objects:
        if not o.name.startswith("L_"):
            me = o.data
            b = [tuple(round(q, 2) for q in (min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices))) for i in range(3)]
            print("MOD", o.name, "삼각형", len(me.polygons), "범위", b, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)


# ---------------------------------------------------------------- 재질
def mats():
    # 철사·틀: r .1 카트 아연 도금 / .6 유모차 도장 틀 / .85 캐리어 알루미늄 봉, g 녹 양 (아래쪽일수록)
    n = N(mat("Wire")); e, bn = n.edge(.012)
    zinc = n.mix(n.ss(n.noi(5, 5, .6), .3, .7), S(168, 170, 168), S(194, 194, 190))
    zinc = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.4, 6, .62), .42, .7), .75), zinc, S(118, 116, 108))
    streak = n.noi(2.2, 6, .62, 0, n.stretch(1.5, 1.5, .35))          # 아래로 흐른 녹 줄
    rust = n.ss(n.m("ADD", n.m("MULTIPLY", n.g, .5), n.m("MULTIPLY", streak, .75)), .62, .8)
    rustc = n.mix(n.ss(n.noi(10, 5, .7), .3, .7), S(104, 50, 24), S(146, 80, 38))
    rustc = n.mix(n.m("MULTIPLY", n.ss(n.noi(16, 4, .6), .55, .7), .7), rustc, S(62, 32, 18))
    pnt = n.mix(n.ss(n.noi(3, 5, .6), .3, .7), S(40, 42, 44), S(56, 58, 60))
    pnt = n.mix(n.m("MULTIPLY", n.ss(n.nz, .3, .9), .35), pnt, S(92, 94, 94))
    chip = n.m("MULTIPLY", e, n.ss(n.noi(7, 4, .6), .45, .6))
    pnt = n.mix(chip, pnt, S(150, 150, 146))
    alu = n.mix(n.ss(n.noi(5, 5, .6), .3, .7), S(156, 158, 160), S(182, 182, 180))
    base = pick4(n, n.r, (zinc, zinc, pnt, alu))
    rs = n.m("MULTIPLY", rust, pick4(n, n.r, (G(1), G(1), G(.45), G(.12))))
    c = n.mix(rs, base, rustc)
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .5, 0), .35), c, S(96, 84, 68))
    metal = n.mix(rs, pick4(n, n.r, (G(.5), G(.5), n.mix(chip, G(0), G(.85)), G(.9))), G(0))
    rough = n.mix(rs, pick4(n, n.r, (G(.55), G(.55), G(.62), G(.4))), G(.88))
    n.finish(c, rough, n.m("ADD", n.m("MULTIPLY", rs, .5), n.m("MULTIPLY", n.noi(25, 4, .7), .15)), .006, bn, metal)
    # 플라스틱: r .1 빨강(카트 손잡이·아이 의자) / .35 회색(카트 바퀴 허브) / .6 검정(유모차·캐리어)
    n = N(mat("Plastic")); e, bn = n.edge(.015)
    red = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(150, 38, 34), S(168, 50, 42))
    red = n.mix(n.m("MULTIPLY", n.ss(n.nz, .2, .9), .55), red, S(176, 118, 104))
    gry = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(84, 86, 88), S(102, 104, 104))
    blk = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(30, 30, 32), S(42, 42, 44))
    blk = n.mix(n.m("MULTIPLY", n.ss(n.nz, .2, .9), .5), blk, S(84, 84, 82))
    c = pick4(n, n.r, (red, gry, blk, blk))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2.4, 6, .7), .58, .72), .55), c, S(112, 100, 82))
    scr = n.ss(n.noi(1, 3, .5, 0, n.stretch(30, 2, 2)), .62, .66)
    c = n.mix(n.m("MULTIPLY", scr, .4), c, S(150, 146, 138))
    n.finish(c, n.mix(n.ss(n.nz, .2, .9), G(.5), G(.75)), n.m("ADD", n.m("MULTIPLY", n.noi(30, 3), .1), n.m("MULTIPLY", scr, -.2)), .008, bn, 0.0)
    # 고무: 타이어·손잡이 폼
    n = N(mat("Rubber")); e, bn = n.edge(.01)
    c = n.mix(n.ss(n.noi(4, 5, .6), .3, .7), S(28, 28, 28), S(40, 40, 39))
    c = n.mix(n.m("MULTIPLY", e, .6), c, S(70, 68, 64))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(3, 6, .65), .5, .7), .6), c, S(96, 86, 70))
    n.finish(c, .9, n.m("MULTIPLY", n.noi(40, 3), .2), .006, bn)
    # 캐리어 껍데기: r .1 청록 / .6 자주, b 안감, g 지퍼 솔기
    n = N(mat("Shell")); e, bn = n.edge(.03)
    teal = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(36, 88, 98), S(46, 102, 110))
    mar = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(98, 34, 42), S(114, 44, 50))
    sh = n.mix(n.ss(n.r, .3, .4), teal, mar)
    sh = n.mix(n.m("MULTIPLY", n.ss(n.nz, .2, .9), .4), sh, n.mix(1, sh, (1.5, 1.45, 1.4), "MULTIPLY"))
    scr = n.m("MULTIPLY", n.ss(n.noi(1, 3, .5, 0, n.stretch(2.5, 2.5, 45)), .63, .655), n.ss(n.noi(1.4, 3, .5), .48, .62))   # 가로로 긴 긁힘, 일부 자리만
    sh = n.mix(n.m("MULTIPLY", scr, .45), sh, S(150, 148, 140))
    sh = n.mix(n.m("MULTIPLY", e, .5), sh, S(150, 148, 140))
    lin = n.mix(n.ss(n.noi(6, 4, .6), .3, .7), S(70, 70, 76), S(88, 88, 94))
    lin = n.mix(n.ss(n.wave(70, "X"), .4, .6), lin, n.mix(1, lin, (.85, .85, .85), "MULTIPLY"))
    c = n.mix(n.ss(n.bb, .4, .6), sh, lin)
    c = n.mix(n.ss(n.g, .6, .9), c, S(26, 26, 28))
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .5, 0), n.ss(n.noi(2, 6, .6), .35, .65)), c, S(104, 90, 70))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(1.6, 6, .7), .6, .72), .4), c, S(120, 110, 92))
    n.finish(c, n.mix(n.ss(n.bb, .4, .6), G(.42), G(.92)), n.m("ADD", n.m("MULTIPLY", scr, -.3), n.m("MULTIPLY", n.noi(20, 4), .08)), .006, bn)
    # 천: r .1 유모차(빛바랜 남색) / .35 더플백(국방 캔버스, b 끈·지퍼) / .6 옷(g 청·체크·회색 니트·겨자) / .85 유모차 바구니
    n = N(mat("Fabric")); e, bn = n.edge(.02)
    nav = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(44, 58, 84), S(56, 72, 98))
    nav = n.mix(n.m("MULTIPLY", n.ss(n.nz, .1, .9), .6), nav, S(108, 116, 124))
    duf = n.mix(n.ss(n.noi(3, 6, .6), .3, .7), S(84, 86, 60), S(102, 104, 74))
    duf = n.mix(n.ss(n.bb, .4, .6), duf, S(32, 32, 30))
    den = n.mix(n.ss(n.noi(4, 5, .6), .3, .7), S(62, 82, 112), S(82, 100, 128))
    pl = n.m("MAXIMUM", n.ss(n.wave(5, "X"), .5, .58), n.ss(n.wave(5, "Y"), .5, .58))
    fla = n.mix(pl, S(140, 44, 40), S(54, 28, 26))
    kn = n.mix(n.ss(n.noi(6, 5, .6), .3, .7), S(120, 118, 112), S(140, 138, 130))
    mus = n.mix(n.ss(n.noi(3, 5, .6), .3, .7), S(168, 132, 52), S(184, 150, 70))
    clo = pick4(n, n.g, (den, fla, kn, mus))
    clo = n.mix(n.m("MULTIPLY", n.ss(n.nz, .2, .9), .35), clo, n.mix(1, clo, (1.25, 1.22, 1.18), "MULTIPLY"))
    msh = n.mix(n.ss(n.noi(5, 4), .3, .7), S(28, 28, 30), S(40, 40, 42))
    c = pick4(n, n.r, (nav, duf, clo, msh))
    wet = n.noi(1.0, 6, .62)
    c = n.mix(n.m("MULTIPLY", n.ss(wet, .55, .66), .65), c, n.mix(1, c, (.72, .66, .58), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(wet, .6, .62), n.ss(wet, .67, .64)), .6), c, S(92, 78, 60))
    c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.ss(n.z, .35, 0), n.ss(n.noi(3, 6, .65), .4, .62)), .8), c, S(88, 76, 60))
    weave = n.m("MULTIPLY", n.m("ADD", n.wave(90, "X"), n.wave(90, "Y")), .5)
    n.finish(c, pick4(n, n.r, (G(.85), G(.9), G(.92), G(.8))), n.m("ADD", n.m("MULTIPLY", weave, .1), n.m("MULTIPLY", n.noi(3, 5, .6), .4)), .02, bn)
    # 비닐봉투: r .1 흰 / .5 파랑 / .9 검정, 구김
    n = N(mat("Film")); e, bn = n.edge(.02)
    wh = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(196, 194, 186), S(214, 212, 204))
    bl = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(52, 86, 140), S(66, 100, 154))
    bk = n.mix(n.ss(n.noi(2, 5, .6), .3, .7), S(26, 26, 28), S(38, 38, 40))
    c = n.mix(n.ss(n.r, .3, .35), wh, n.mix(n.ss(n.r, .7, .75), bl, bk))
    cr = n.noi(6, 8, .7, 1.5)
    c = n.mix(n.m("MULTIPLY", n.ss(cr, .55, .75), .25), c, n.mix(1, c, (1.15, 1.15, 1.15), "MULTIPLY"))
    c = n.mix(n.m("MULTIPLY", n.ss(n.noi(2, 6, .65), .55, .7), .6), c, S(110, 98, 78))
    c = n.mix(n.m("MULTIPLY", n.ss(n.z, .3, 0), .5), c, S(96, 84, 66))
    n.finish(c, n.mix(n.ss(cr, .4, .7), G(.35), G(.55)), cr, .02, bn)


def do_bake():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; gpu(sc)
    sc.world = sc.world or bpy.data.worlds.new("w")
    for i, o in enumerate(bpy.data.objects):
        o.hide_render = True
        if o.name.startswith("L_"):
            o.location = ((i % 8) * 16, (i // 8) * 16, 0)
    only = os.environ.get("K16_ONLY", "")
    for tag in (only.split(",") if only else ATLASES):
        MODE[0] = "pbr"; mats()
        obs = [o for o in bpy.data.objects if o.name.startswith("L_") and o["atlas"] == tag]
        ao = bake_to(obs, "ao" + tag, TEX, "AO", 12)[..., :1]
        save(bake_to(obs, "n" + tag, TEX, "NORMAL", 4), OUT + "K16_%s_Normal.png" % tag)
        save(bake_to(obs, "r" + tag, TEX, "ROUGHNESS", 1), OUT + "K16_%s_Roughness.png" % tag)
        c = bake_to(obs, "c" + tag, TEX, "DIFFUSE", 3); c[..., :3] *= .55 + .45 * ao; c[..., 3] = 1
        save(c, OUT + "K16_%s_Color.png" % tag)
        if tag == "Metal":
            MODE[0] = "metal"; mats()
            mt = bake_to(obs, "m" + tag, TEX, "EMIT", 1); mt[..., 3] = 1
            save(mt, OUT + "K16_Metal_Metalness.png"); print("금속 평균", float(mt[..., 0].mean()), flush=True)
        for o in obs:
            o.hide_render = True


LINEUP = {"AB_Cart": (0, 0, .3), "AB_CartFallen": (6, 0, 0), "AB_Stroller": (13, 0, -.3), "AB_StrollerFallen": (19, .5, 0),
          "AB_Case": (25, 0, .2), "AB_CaseOpen": (29.5, 0, 0), "AB_Duffel": (35.5, 0, 0), "AB_Clothes": (40.5, 0, 0)}


def do_prev():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; gpu(sc); sc.cycles.samples = 48; sc.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.name.startswith("L_"):
            bpy.data.objects.remove(o)
    clay = os.environ.get("K16_CLAY")                  # 굽기 전 모양만 보기: K16_CLAY=1 → 회색 모형 clay_*.png
    if clay:
        sc.cycles.samples = 16
        tm = {"Metal": flat("cm", (150, 150, 155), .5), "Soft": flat("cs", (196, 170, 140), .8)}
    else:
        tm = {a: tex_mat("t" + a, a, folder=OUT, pre="K16_") for a in ATLASES}
    mods = {}
    for o in list(bpy.data.objects):
        if "mod" in o:
            me = o.data; me.materials.clear(); me.materials.append(tm[o["atlas"]])
            for p in me.polygons:
                p.material_index = 0
            mods.setdefault(o["mod"], []).append(o)
    dirt = flat("dirt", (106, 98, 88), .95); man = flat("man", (200, 200, 200), .6)
    boxo("g", (20, 0, -1), (200, 200, 2), dirt)
    for mod, (x, y, yaw) in LINEUP.items():
        for o in mods[mod]:
            c = bpy.data.objects.new(o.name + "_A", o.data); sc.collection.objects.link(c)
            c.location = (x, y, 0); c.rotation_euler.z = yaw
    for o in list(bpy.data.objects):
        if "mod" in o:
            bpy.data.objects.remove(o)
    cap = bpy.data.meshes.new("cap"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.9)
    for v in bm.verts:
        v.co.z = v.co.z * 2.78 + 2.5
    bm.to_mesh(cap); bm.free(); cap.materials.append(man)
    for p in ((-2.6, 1.5), (16, 2.5), (27.3, 2.2)):
        link("man", cap).location = (p[0], p[1], 0)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (.5, .55, .6, 1); sc.world = w
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.0; s.angle = .05; so = link("s", s); so.rotation_euler = (math.radians(50), 0, math.radians(-30))
    cam = link("c", bpy.data.cameras.new("c")); sc.camera = cam
    sc.view_settings.view_transform = "Standard"

    def shot(nm, loc, at, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        if clay:
            nm = nm.replace("prev_", "clay_"); rx //= 2; ry //= 2
        sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True)
    shot("prev_all.png", (20, -30, 9), (20, 0, 1.2), 30, 2000, 800)
    shot("prev_carts.png", (3.5, -8.5, 5), (3.2, 0, 1.5), 30, 1600, 1000)
    shot("prev_strollers.png", (16, -8.5, 5), (16, .2, 1.6), 30, 1600, 1000)
    shot("prev_cases.png", (31, -8.5, 5.5), (31, 0, 1), 30, 1800, 1000)
    shot("prev_clothes.png", (38, -6, 6), (38.5, .3, .4), 30, 1600, 1000)
    shot("prev_carts_back.png", (3, 8, 5.5), (3, 0, 1.4), 30, 1600, 1000)


def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    info = {"_좌표": "모듈마다 아틀라스별 MeshPart (<모듈>_Metal/_Soft), 같은 모듈은 원점 같음 = 바닥 가운데. Roblox 지역 X=−x, Y=z, Z=+y, 앞(−y) = 지역 −Z. "
                    "off = 원점에서 메시 가운데까지 (Kit13~15 와 같은 방식)."}
    sel = []
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.name.startswith("L_"):
            continue
        me = o.data
        c = [[f(v.co[i] for v in me.vertices) for f in (min, max)] for i in range(3)]
        mid = [(q[0] + q[1]) / 2 for q in c]
        atlas = o["atlas"]
        info[o.name] = {"mod": o["mod"], "atlas": atlas, "off": [round(-mid[0], 4), round(mid[2], 4), round(mid[1], 4)],
                        "size": [round(c[0][1] - c[0][0], 4), round(c[2][1] - c[2][0], 4), round(c[1][1] - c[1][0], 4)],
                        "tris": len(me.polygons), "ground": round(c[2][0], 4)}
        for ly in list(me.color_attributes):
            me.color_attributes.remove(ly)
        me.materials.clear(); me.materials.append(mat("Kit16" + atlas))
        for p in me.polygons:
            p.material_index = 0
        me.transform(Matrix.Rotation(math.pi, 4, "Z")); me.update(); o.select_set(True); sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "Abandoned_Kit16.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit16_mesh.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("EXP", {k: v["tris"] for k, v in info.items() if not k.startswith("_")})


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in st:
        st = ["build", "bake", "prev", "export"]
    for s in st:
        {"build": do_build, "bake": do_bake, "prev": do_prev, "export": do_export}[s]()
