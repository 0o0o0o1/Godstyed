# The Foreman v3 — "크레인에 갇힌 반장" (2026-12-26 새 디자인, 설명 docs/handoff/공장보스_새디자인.md)
# 실행: D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python scripts/foreman3_render.py
#   (화면 Blender 라면 monster_kit.py 를 exec 한 뒤 이 파일을 exec)
# 좌표: Blender (x, y, z) = Roblox HRP 기준 (-X, Z, Y). 앞 = -y, 캐릭터 오른쪽(크레인 팔) = -x, 발바닥 z = -3.19.
# 매끈한 원통 금지: 판은 sheet(우그러진 철판), 뼈대는 prism(형강), 바퀴·나팔은 revolve(모난 회전체).
# 지킬 자리(메쉬 바운딩 중심, Blender): 갈고리 (-1.47,-0.48,-2.53) · 확성기 (1.49,-0.66,-0.70, 앞을 봄) · 붐 (-1.47,0.02,-0.38)
import math, random
from mathutils import Vector, Matrix, noise

V = Vector
col = reset("Foreman3")
for _n in ("Cube", "Light", "Camera"):
    if bpy.data.objects.get(_n):
        bpy.data.objects.remove(bpy.data.objects[_n], do_unlink=True)
rig_ref()
RND = random.Random(112)
GROUND = -3.19


# ================= 도우미 =================
def begin():
    return {n: len(b.verts) for n, b in PIECES.items()}


def finish(mark, fn, only=None):
    """begin() 뒤에 만든 꼭짓점에만 fn 적용."""
    for n, b in PIECES.items():
        if only and not n.startswith(only):
            continue
        b.verts.ensure_lookup_table()
        for v in b.verts[mark.get(n, 0):]:
            v.co = fn(v.co.copy())


def sheet(name, p00, p10, p11, p01, nu=5, nv=5, th=0.04, amp=0.03, seed=1, keep=None, tear=0.0, jit=0.22):
    """두께 있는 우그러진 철판. (u, v) 격자를 흩뜨려 삼각형으로 꺾는다. keep(u, v)=False 인 삼각형은 찢겨 나감."""
    bm = bm_for(name)
    r = random.Random(seed)
    A, B, C, D = V(p00), V(p10), V(p11), V(p01)
    n = ((B - A).cross(D - A) + (C - B).cross(C - D)).normalized()
    f = {}; k = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            eu = i in (0, nu); ev = j in (0, nv)
            u = (i + (0 if eu else r.uniform(-jit, jit))) / nu
            v = (j + (0 if ev else r.uniform(-jit, jit))) / nv
            p = (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v
            h = amp * r.uniform(-1, 1) * (0.35 if (eu or ev) else 1.0)
            if tear and (eu or ev):
                p += (((A + B + C + D) / 4) - p).normalized() * r.uniform(-0.3, 1.0) * tear
            f[i, j] = p + n * (h + th / 2); k[i, j] = p + n * (h - th / 2)
    tris = []
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                cu = sum(q[0] for q in t) / 3 / nu; cv = sum(q[1] for q in t) / 3 / nv
                if keep is None or keep(cu, cv):
                    tris.append(t)
    vf = {}; vk = {}
    def gv(d, src, q):
        if q not in d:
            d[q] = bm.verts.new(src[q])
        return d[q]
    edges = {}
    for t in tris:
        bm.faces.new([gv(vf, f, q) for q in t])
        bm.faces.new([gv(vk, k, q) for q in reversed(t)])
        for q in range(3):
            e = (t[q], t[(q + 1) % 3])
            edges[e] = True
    for (a, b) in edges:
        if (b, a) not in edges:
            bm.faces.new((vf[b], vf[a], vk[a], vk[b]))


def P_L(w, t):
    return [(0, 0), (w, 0), (w, t), (t, t), (t, w), (0, w)]


def P_box(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def P_I(w, h, t):
    a, b = w / 2, h / 2
    return [(-a, -b), (a, -b), (a, -b + t), (t / 2, -b + t), (t / 2, b - t), (a, b - t), (a, b), (-a, b), (-a, b - t), (-t / 2, b - t), (-t / 2, -b + t), (-a, -b + t)]


def P_C(w, h, t):
    b = h / 2
    return [(0, -b), (w, -b), (w, -b + t), (t, -b + t), (t, b - t), (w, b - t), (w, b), (0, b)]


def prism(name, prof, path, up=(1, 0, 0), jit=0.0, seed=0, twist=0.0, scale=None):
    """형강. prof = (u, v) 다각형, path = 점 2개 이상(꺾인 형강), up = u 축 방향."""
    bm = bm_for(name)
    r = random.Random(seed)
    P = [V(p) for p in path]
    rows = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = V(up) - t * V(up).dot(t)
        if u.length < 1e-3:
            u = V((0, 1, 0)) - t * t.y
        u.normalize()
        u = Matrix.Rotation(math.radians(twist) * i / max(1, len(P) - 1), 3, t) @ u
        w = t.cross(u)
        s = scale[i] if scale else 1.0
        o = V((r.uniform(-jit, jit), r.uniform(-jit, jit), r.uniform(-jit, jit)))
        rows.append([bm.verts.new(p + o + u * a * s + w * b * s) for a, b in prof])
    m = len(prof)
    for a, b in zip(rows, rows[1:]):
        for i in range(m):
            bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    bm.faces.new(list(reversed(rows[0]))); bm.faces.new(rows[-1])


def plate(name, pts, nrm, th):
    """평평한 다각형 판(보강판·옆판). pts = 3D 점들."""
    bm = bm_for(name)
    n = V(nrm).normalized() * th / 2
    a = [bm.verts.new(V(p) + n) for p in pts]; b = [bm.verts.new(V(p) - n) for p in pts]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((b[i], b[j], a[j], a[i]))


def bolt(name, p, n, r=0.035, h=0.03, segs=6):
    prism(name, [(math.cos(2 * math.pi * i / segs) * r, math.sin(2 * math.pi * i / segs) * r) for i in range(segs)],
          [V(p) - V(n).normalized() * 0.01, V(p) + V(n).normalized() * h], up=(0.3, 0.5, 0.8))


def revolve(name, prof, o, axis, segs=16, wob=0.0, seed=0, ell=1.0, up=(0, 0, 1)):
    """닫힌 단면 [(축 방향, 반지름)] 회전체. wob = 찌그러짐."""
    bm = bm_for(name)
    ax = V(axis).normalized()
    u = (V(up) - ax * V(up).dot(ax)); u.normalize(); w = ax.cross(u)
    rows = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        row = []
        for t, r in prof:
            d = u * math.cos(a) * ell + w * math.sin(a)
            q = V(o) + ax * t + d * r
            if wob:
                q += d * r * wob * noise.noise(V((math.cos(a) * 1.7 + seed, math.sin(a) * 1.7, t * 1.3)))
            row.append(bm.verts.new(q))
        rows.append(row)
    m = len(prof)
    for i in range(segs):
        a, b = rows[i], rows[(i + 1) % segs]
        for j in range(m):
            k = (j + 1) % m
            if prof[j][1] < 1e-6 and prof[k][1] < 1e-6:
                continue
            bm.faces.new((a[j], b[j], b[k], a[k]))


def lattice(name, a, b, wa, wb, bays, cw=0.085, ct=0.022, bw=0.05, up=(1, 0, 0), brace=None, seed=0, skip=()):
    """L형강 네 모서리 + 납작 가새 트러스. wa/wb = (반폭 u, 반폭 w)."""
    a = V(a); b = V(b); t = (b - a).normalized()
    u = (V(up) - t * V(up).dot(t)).normalized(); w = t.cross(u)
    r = random.Random(seed)
    def P(s, su, sw):
        hu = wa[0] + (wb[0] - wa[0]) * s; hw = wa[1] + (wb[1] - wa[1]) * s
        return a + (b - a) * s + u * hu * su + w * hw * sw
    for su, sw in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        # 모서리에서 안쪽으로 벌어지는 L
        pr = [(-su * x, -sw * y) for x, y in P_L(cw, ct)]
        if su * sw < 0:
            pr.reverse()
        prism(name, pr, [P(0, su, sw), P(0.5, su, sw), P(1, su, sw)], up=u, jit=0.008, seed=seed + su * 2 + sw)
    br = brace or name
    faces = (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1)))
    for fi, (c0, c1) in enumerate(faces):
        nrm = u * (c0[0] + c1[0]) + w * (c0[1] + c1[1])
        for k in range(bays):
            if (fi, k) in skip:
                continue
            x, y = (c0, c1) if (k + fi) % 2 else (c1, c0)
            p = P(k / bays, *x); q = P((k + 1) / bays, *y)
            d = (q - p).normalized()
            mid = (p + q) / 2 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.018
            prism(br, P_box(bw, 0.022), [p + d * 0.02, mid, q - d * 0.02], up=nrm.cross(d))
        for s in (0.0, 1.0):
            p, q = P(s, *c0), P(s, *c1)
            prism(name, P_box(cw * 0.9, 0.028), [p, q], up=t)


def rebar(name, path, r=0.032):
    prism(name, [(math.cos(math.pi * i / 3) * r, math.sin(math.pi * i / 3) * r) for i in range(6)], path, up=(0.2, 0.9, 0.1))


def slag(name, c, r, seed, amp=0.07, segs=9, rings=6):
    blob(name, c, r, segs, rings, amp, 5.0, seed, kind="rock")


# ================= 1) 운전실 (UpperTorso) — 숙이고 기운 채 우그러짐 =================
M_CAB = begin()
PT, GL, RU, DK = "UpperTorso__Paint", "UpperTorso__Glass", "UpperTorso__Rust", "UpperTorso__Dark"
FB = (0.82, -0.44, -0.56); FK = (0.99, -0.84, 0.28); FT = (1.04, -0.64, 1.96)
BB = (0.82, 0.62, -0.56); BK = (1.00, 0.86, 0.40); BT = (1.04, 0.80, 2.04)


def S(sx, p, dx=0.0):
    return V((sx * (p[0] + dx), p[1], p[2]))


def mix(p, q, t):
    return V(p) + (V(q) - V(p)) * t


# 틀: 두꺼운 ㄷ형강·각관
for sx in (-1, 1):
    for i, (p, q) in enumerate(((FB, FK), (FK, FT), (BB, BK), (BK, BT), (FK, BK), (FB, BB), (FT, BT))):
        a, b = S(sx, p), S(sx, q)
        prism(PT, P_box(0.13, 0.11), [a, a.lerp(b, 0.36), a.lerp(b, 0.7), b], up=(1, 0, 0), jit=0.022, seed=10 + i + sx)
for i, (p, q) in enumerate(((FT, FT), (BT, BT), (BK, BK), (BB, BB), (FB, FB))):
    a, b = S(-1, p), S(1, q)
    prism(PT, P_box(0.12, 0.11), [a, a.lerp(b, 0.3), a.lerp(b, 0.62), b], up=(0, 0, 1), jit=0.025, seed=30 + i)
# 무릎 높이의 앞 범퍼 I형강 — 가운데가 눌려 처짐, 양 끝이 튀어나옴
prism(RU, P_I(0.16, 0.22, 0.045), [(-1.14, -0.86, 0.30), (-0.45, -0.93, 0.27), (0.12, -0.96, 0.16), (0.55, -0.94, 0.22), (1.13, -0.84, 0.25)],
      up=(0, 1, 0), jit=0.012, seed=41)
for x in (-1.02, -0.86, 0.86, 1.02):
    bolt(RU, (x, -0.955, 0.28), (0, -1, 0), 0.04, 0.05)
# 옆 아래판·옆 머리띠·뒤판·바닥
for sx in (-1, 1):
    a, b, c, d = S(sx, FB, 0.03), S(sx, BB, 0.03), S(sx, BK, 0.03), S(sx, FK, 0.03)
    if sx < 0:
        a, b, c, d = b, a, d, c
    sheet(PT, a, b, c, d, 6, 5, 0.045, 0.045, 50 + sx, tear=0.03)
    a, b, c, d = mix(S(sx, FK), S(sx, FT), 0.84), mix(S(sx, BK), S(sx, BT), 0.84), S(sx, BT), S(sx, FT)
    if sx < 0:
        a, b, c, d = b, a, d, c
    sheet(PT, a, b, c, d, 6, 1, 0.05, 0.03, 54 + sx)
    # 가운데 창 기둥 (휘어짐)
    prism(PT, P_box(0.09, 0.08), [S(sx, (0.99, 0.30, 0.34)), S(sx, (1.06, 0.33, 0.95)), S(sx, (1.02, 0.34, 1.5)), S(sx, (1.04, 0.32, 1.99))], jit=0.02, seed=58 + sx)
sheet(PT, S(1, BB), S(-1, BB), S(-1, BK), S(1, BK), 6, 4, 0.045, 0.045, 60)
sheet(RU, S(-1, FB), S(-1, BB), S(1, BB), S(1, FB), 5, 6, 0.05, 0.03, 61)
# 앞 아래: 찢긴 철판 + 부러진 라디에이터 살
sheet(PT, S(-1, FB, -0.02), S(1, FB, -0.02), S(1, FK, -0.02), S(-1, FK, -0.02), 9, 4, 0.045, 0.045, 62,
      keep=lambda u, v: not (0.22 < u < 0.74 and 0.12 < v < 0.86))
sheet(DK, (-0.62, -0.42, -0.45), (0.62, -0.42, -0.45), (0.62, -0.66, 0.20), (-0.62, -0.66, 0.20), 2, 2, 0.03, 0.0, 63)
for i in range(7):
    x = -0.40 + i * 0.128
    if i == 4:
        continue
    lean = RND.uniform(-0.10, 0.10)
    prism(RU, P_box(0.055, 0.03), [(x - 0.03, -0.53, -0.44), (x + lean, -0.67 - abs(lean) * 0.6, -0.12), (x + 0.05, -0.80, 0.18)], up=(1, 0.5, 0), jit=0.015, seed=65 + i)
# 창 위 머리띠(앞) + 차양: 두껍고 한쪽이 처짐
sheet(PT, mix(S(-1, FK), S(-1, FT), 0.86), mix(S(1, FK), S(1, FT), 0.86), S(1, FT), S(-1, FT), 8, 1, 0.05, 0.03, 70, tear=0.03)
# 지붕: 앞뒤로 튀어나온 두꺼운 판, 가운데 주저앉음 (오른팔이 위로 올라오므로 -x 쪽은 짧게)
def roof_dip(p):
    return p
sheet(PT, (-1.10, -0.98, 2.03), (1.20, -0.98, 2.03), (1.20, 1.00, 2.12), (-1.10, 1.00, 2.12), 8, 7, 0.08, 0.05, 71, tear=0.05)
prism(RU, P_C(0.08, 0.15, 0.03), [(-1.10, -0.97, 2.05), (-0.4, -1.0, 2.03), (0.35, -0.99, 2.05), (1.20, -0.97, 2.03)], up=(0, 1, 0), jit=0.02, seed=72)
for sx, x in ((-1, -1.09), (1, 1.19)):
    prism(RU, P_C(0.08 * 1, 0.15, 0.03), [(x, -0.97, 2.05), (x, 0.0, 2.09), (x, 1.0, 2.12)], up=(-sx, 0, 0), jit=0.02, seed=73 + sx)
# 뜯긴 앞창: 가장자리에 남은 철판 이빨 (바깥으로 말림)
def fang(a, b, tip, th=0.03):
    a, b, tip = V(a), V(b), V(tip)
    plate(PT, [a, b, tip], (b - a).cross(tip - a), th)
for (a, b, t) in (((-0.92, -0.82, 0.62), (-0.93, -0.80, 0.95), (-0.70, -1.06, 0.80)), ((-0.95, -0.78, 1.10), (-0.96, -0.74, 1.32), (-0.76, -0.96, 1.16)),
                  ((0.95, -0.76, 1.05), (0.94, -0.80, 0.70), (0.72, -1.05, 0.86)), ((0.97, -0.72, 1.55), (0.96, -0.75, 1.28), (0.80, -0.92, 1.36)),
                  ((-0.60, -0.70, 1.72), (-0.30, -0.70, 1.72), (-0.46, -0.98, 1.60)), ((0.45, -0.70, 1.72), (0.72, -0.70, 1.72), (0.60, -0.92, 1.55))):
    fang(a, b, t)
# 창살: 비스듬히 꺾인 각봉 두 개 + 부러진 하나 (얼굴 앞은 비움)
prism(PT, P_box(0.075, 0.06), [(-0.80, -0.74, 1.78), (-0.74, -1.02, 1.36), (-0.60, -1.14, 0.92), (-0.66, -0.98, 0.34)], jit=0.01, seed=80)
prism(PT, P_box(0.075, 0.06), [(0.74, -0.74, 1.78), (0.66, -0.95, 1.42), (0.80, -1.20, 1.02), (0.58, -1.00, 0.30)], jit=0.01, seed=81)
prism(PT, P_box(0.07, 0.055), [(0.36, -0.74, 1.80), (0.40, -0.92, 1.66), (0.50, -1.14, 1.62)], jit=0.01, seed=82)
# 실내: 어두운 뒷벽·천장 + 부서진 의자
sheet(DK, (-0.94, 0.16, 0.20), (0.94, 0.16, 0.20), (0.98, 0.16, 1.95), (-0.98, 0.16, 1.95), 3, 3, 0.04, 0.02, 85)
sheet(DK, (-0.95, -0.60, 1.90), (0.95, -0.60, 1.90), (0.98, 0.70, 1.96), (-0.98, 0.70, 1.96), 2, 2, 0.03, 0.01, 86)
prism(DK, P_box(0.62, 0.14), [(0.02, -0.06, 0.25), (0.02, 0.00, 0.8), (0.02, 0.10, 1.42)], jit=0.01, seed=87)
# 유리 (2페이즈에 깨짐): 앞 창틀에 남은 이빨 모양 조각 + 옆 뒤쪽 창 + 뒤창
def shard(pts, n, th=0.018):
    plate(GL, [V(p) for p in pts], n, th)
fy = lambda z: -0.84 + (z - 0.28) * 0.119 + 0.02
for pts in (((-0.93, 0.36), (-0.34, 0.36), (-0.52, 0.62), (-0.70, 0.55), (-0.78, 1.05), (-0.94, 1.22)),
            ((0.93, 0.36), (0.94, 1.02), (0.80, 0.72), (0.64, 0.92), (0.56, 0.52), (0.36, 0.36)),
            ((-0.97, 1.74), (-0.97, 1.38), (-0.72, 1.52), (-0.55, 1.36), (-0.40, 1.74)),
            ((0.97, 1.74), (0.16, 1.74), (0.34, 1.58), (0.52, 1.66), (0.70, 1.34), (0.82, 1.52), (0.97, 1.18))):
    shard([(x, fy(z), z) for x, z in pts], (0, -1, 0.12))
for sx in (-1, 1):
    shard([(sx * 1.01, 0.36, 0.42), (sx * 1.01, 0.80, 0.44), (sx * 1.04, 0.78, 1.78), (sx * 1.04, 0.38, 1.76)], (1, 0, 0))
shard([(-0.93, 0.85, 1.12), (0.93, 0.85, 1.12), (0.96, 0.82, 1.74), (-0.96, 0.82, 1.74)], (0, 1, 0))
shard([(1.01, 0.26, 0.42), (1.01, -0.30, 0.42), (1.02, -0.05, 0.60), (1.03, 0.10, 0.52), (1.03, 0.27, 0.74)], (1, 0, 0))
shard([(1.04, 0.26, 1.76), (1.03, 0.27, 1.36), (1.04, 0.05, 1.56), (1.04, -0.20, 1.44), (1.04, -0.50, 1.76)], (1, 0, 0))
# 오른쪽 옆창은 고철판으로 때워 용접 (붐 어깨 받침 자리)
sheet(RU, (-1.05, 0.34, 0.34), (-1.05, -0.62, 0.40), (-1.09, -0.52, 1.42), (-1.09, 0.28, 1.30), 4, 4, 0.05, 0.03, 90, tear=0.06)
# 뒤: 창 아래 엔진 덮개 살 + 권양 드럼(와이어) + 균형추
for i in range(4):
    z = 0.62 + i * 0.115
    prism(PT, P_box(0.12, 0.028), [(-0.90, 0.88, z), (-0.2, 0.90, z + 0.01), (0.90, 0.88, z)], up=(0, 0.6, 0.8), jit=0.018, seed=92 + i)
sheet(DK, (0.93, 0.82, 0.46), (-0.93, 0.82, 0.46), (-0.93, 0.82, 1.10), (0.93, 0.82, 1.10), 2, 2, 0.03, 0.0, 96)
sheet(PT, (0.93, 0.85, 1.76), (-0.93, 0.85, 1.76), (-0.95, 0.82, 2.0), (0.95, 0.82, 2.0), 5, 1, 0.04, 0.03, 97)
drum = [(-0.50, 0.02), (-0.50, 0.34), (-0.44, 0.34), (-0.44, 0.22)]
for i in range(7):
    t = -0.42 + i * 0.12
    drum += [(t + 0.02, 0.255), (t + 0.08, 0.255), (t + 0.11, 0.225)]
drum += [(0.44, 0.22), (0.44, 0.34), (0.50, 0.34), (0.50, 0.02)]
revolve(RU, drum, (-0.12, 1.14, 0.78), (1, 0, 0), 12, 0.03, 3)
for x in (-0.70, 0.46):
    plate(PT, [(x, 0.84, 0.50), (x, 1.20, 0.62), (x, 1.30, 0.80), (x, 1.18, 0.98), (x, 0.84, 1.08)], (1, 0, 0), 0.05)
    bolt(RU, (x + (0.03 if x > 0 else -0.03), 1.14, 0.78), (1 if x > 0 else -1, 0, 0), 0.09, 0.05)
# 균형추: 모서리가 깨진 주철 덩이 (층층이)
for i, (w0, z0, z1, y1) in enumerate(((0.86, -0.50, -0.20, 1.16), (0.92, -0.18, 0.12, 1.22), (0.84, 0.14, 0.38, 1.12))):
    prism(PT if i != 1 else RU, [(-(z1 - z0) / 2, 0.0), ((z1 - z0) / 2, 0.0), ((z1 - z0) / 2, y1 - 0.80 - 0.035), ((z1 - z0) / 2 - 0.035, y1 - 0.80), (-(z1 - z0) / 2 + 0.02, y1 - 0.80), (-(z1 - z0) / 2, y1 - 0.80 - 0.07)],
          [(w0, 0.78, (z0 + z1) / 2), ((0.16, -0.22, 0.05)[i], 0.78, (z0 + z1) / 2 - 0.01)], up=(0, 0, 1), jit=0.02, seed=100 + i)
    prism(RU if i == 2 else PT, P_box(z1 - z0 - 0.03, y1 - 0.86), [((0.12, -0.26, 0.01)[i], 0.78 + (y1 - 0.86) / 2, (z0 + z1) / 2 - 0.02), (-w0 + 0.05 * i, 0.78 + (y1 - 0.86) / 2, (z0 + z1) / 2 - 0.05)], up=(0, 0, 1), jit=0.025, seed=104 + i)
# 지붕 위: 꺾여 부러진 붐 토막 (뒤 왼쪽 = +x, 오른팔이 올라올 자리는 비움)
lattice(PT, (0.42, 0.42, 2.06), (0.62, 0.62, 2.62), (0.19, 0.19), (0.17, 0.17), 2, 0.06, 0.018, 0.04, seed=110)
lattice(PT, (0.63, 0.62, 2.60), (1.12, 0.96, 3.00), (0.17, 0.17), (0.12, 0.13), 3, 0.055, 0.018, 0.035, seed=111, skip=((0, 2), (2, 1)))
prism(RU, P_box(0.05, 0.02), [(1.10, 0.95, 3.10), (1.28, 0.98, 3.22), (1.30, 1.00, 3.38)], seed=112)
prism(RU, P_box(0.045, 0.02), [(1.16, 1.06, 2.92), (1.34, 1.14, 2.94), (1.46, 1.12, 2.82)], seed=113)
sheet(RU, (0.10, 0.14, 2.14), (0.74, 0.10, 2.12), (0.78, 0.76, 2.20), (0.12, 0.74, 2.20), 3, 3, 0.05, 0.03, 114, tear=0.05)
# 철근 다발 (지붕을 뚫고 나옴)
for path in (((-0.55, 0.30, 2.0), (-0.62, 0.36, 2.55), (-0.80, 0.55, 2.98)), ((-0.42, 0.42, 2.0), (-0.40, 0.50, 2.70), (-0.28, 0.72, 3.22)),
             ((-0.30, 0.22, 2.0), (-0.34, 0.20, 2.42), (-0.52, 0.12, 2.66)), ((-0.70, 0.55, 2.0), (-0.80, 0.72, 2.40), (-0.84, 1.05, 2.62)),
             ((0.92, -0.30, 1.9), (1.02, -0.36, 2.34), (1.20, -0.30, 2.62)), ((0.05, 0.62, 2.0), (0.06, 0.70, 2.50), (-0.02, 0.98, 2.82))):
    rebar(RU, path)
slag(RU, (-0.46, 0.36, 2.10), (0.34, 0.30, 0.12), 120)
slag(RU, (0.92, -0.30, 2.04), (0.16, 0.15, 0.09), 121)
# 깨진 경광등 (꺼짐)
revolve(DK, [(0, 0.0), (0, 0.13), (0.05, 0.13), (0.05, 0.09), (0.14, 0.085), (0.12, 0.0)], (-0.72, -0.62, 2.09), (0.1, 0.05, 1), 8, 0.12, 5)
# 옆구리에서 늘어진 배선·호스 (왼쪽)
for i, (a, b, d) in enumerate((((1.06, -0.45, 0.30), (1.08, 0.10, 0.18), 0.34), ((1.06, -0.20, 0.32), (1.06, 0.55, 0.05), 0.42))):
    a, b = V(a), V(b)
    prism(DK, [(math.cos(math.pi * k / 2.5) * 0.028, math.sin(math.pi * k / 2.5) * 0.028) for k in range(5)],
          [a.lerp(b, t) + V((0.05 * math.sin(math.pi * t), 0, -d * math.sin(math.pi * t))) for t in (0, 0.15, 0.35, 0.55, 0.75, 0.9, 1)], up=(1, 0, 0))

# ================= 2) 반장: 창에 허리까지 끼여 앞으로 내밀린 마른 상체 =================
CL, VE, SK = "UpperTorso__Cloth", "UpperTorso__Vest", "UpperTorso__Skin"
loft(CL, [(0.02, -0.50, 0.10, 0.27, 0.19), (0.02, -0.72, 0.34, 0.24, 0.16), (0.01, -0.90, 0.56, 0.31, 0.185), (0.0, -0.99, 0.78, 0.37, 0.17), (0.0, -1.02, 0.92, 0.27, 0.12)],
     segs=16, sub=3, expo=0.72, cap0=0.02, cap1=0.05, amp=0.11, freq=7.0, seed=201)
# 조끼: 앞섶이 벌어진 뻣뻣한 천 조각 두 장 (가슴 앞을 따라 꺾임) + 반사 띠. 왼쪽 장은 아래가 뜯겨 나감
for sx, sd in ((-1, 203), (1, 204)):
    q = lambda x, y, z: (sx * x, y, z)
    lower = 0.36 if sx < 0 else 0.52
    a0, a1, a2 = q(0.08, -1.155 if sx < 0 else -1.135, lower), q(0.25, -1.10, lower + 0.02), q(0.36, -0.88, lower + 0.06)
    b0, b1, b2 = q(0.12, -1.235, 0.70), q(0.29, -1.19, 0.72), q(0.42, -0.98, 0.72)
    c0, c1, c2 = q(0.17, -1.13, 0.97), q(0.28, -1.09, 0.99), q(0.40, -0.98, 0.94)
    for k, (p, q_, r_, t_, nu) in enumerate(((a0, a1, b1, b0, 3), (a1, a2, b2, b1, 3), (b0, b1, c1, c0, 3), (b1, b2, c2, c1, 3))):
        quad = (p, q_, r_, t_) if sx > 0 else (q_, p, t_, r_)
        sheet(VE, *quad, nu, 3, 0.03, 0.022, sd * 10 + k, tear=0.03 if k < 2 else 0.0, keep=(lambda u, v: v > 0.35 or abs(math.sin(u * 7 + 1)) > 0.5) if k < 2 else None)
    prism("UpperTorso__Strip", P_box(0.075, 0.014), [q(0.105, -1.262, 0.665), q(0.29, -1.215, 0.68), q(0.43, -0.99, 0.69)], up=(0, 0, 1), jit=0.006, seed=sd)
# 목·쇄골 (살)
loft(SK, [(0.0, -0.97, 0.86, 0.17, 0.13), (0.0, -1.04, 1.02, 0.115, 0.115), (0.0, -1.10, 1.14, 0.12, 0.12)], segs=9, sub=1, cap1=0.02, amp=0.03, freq=9.0, seed=204)
# 벌어진 두 팔: 왼팔은 옆창 밖으로 빠져나가고, 오른팔은 붐 받침 용접에 먹힘
loft(CL, [(0.30, -0.95, 0.80, 0.13, 0.13), (0.55, -0.72, 0.90, 0.115, 0.115), (0.82, -0.34, 0.93, 0.12, 0.11), (1.04, -0.04, 0.90, 0.14, 0.13)], segs=8, sub=2, cap0=0.05, cap1=0.03, amp=0.10, freq=9.0, seed=205, up=(0, 0, 1))
loft(CL, [(-0.30, -0.95, 0.80, 0.13, 0.13), (-0.52, -0.74, 0.86, 0.115, 0.115), (-0.76, -0.46, 0.84, 0.13, 0.12)], segs=8, sub=2, cap0=0.05, cap1=0.03, amp=0.10, freq=9.0, seed=206, up=(0, 0, 1))
slag(RU, (-0.84, -0.40, 0.84), (0.24, 0.26, 0.24), 207, 0.10)
# 허리를 창턱에 붙인 용접 쇳물
for c, r, sd in (((-0.30, -0.80, 0.28), (0.26, 0.17, 0.13), 208), ((0.10, -0.88, 0.24), (0.24, 0.15, 0.12), 209), ((0.40, -0.76, 0.32), (0.20, 0.16, 0.13), 210)):
    slag(RU, c, r, sd, 0.06)
for x, z in ((-0.24, 0.22), (0.03, 0.18), (0.30, 0.26)):
    prism(RU, P_box(0.055, 0.05), [(x, -0.99, z), (x + 0.01, -1.02, z - 0.16), (x, -1.00, z - 0.30)], scale=[1, 0.7, 0.25])
# 가슴을 동여맨 사슬
chain(RU, [(-0.72, -0.86, 0.98), (-0.34, -1.17, 0.74), (0.10, -1.26, 0.56), (0.46, -1.10, 0.44), (0.70, -0.92, 0.34)], link_len=0.17, link_w=0.115, thick=0.022, useg=8, vseg=3)

# ---- 머리: 앙상한 얼굴 + 하얀 안전모 (아래에서 올려다보는 플레이어 쪽으로 숙임) ----
M_HEAD = begin()
HS, HH, HG, HD = "Head__Skin", "Head__Helmet", "Head__Glow", "Head__Dark"
# 원점 = 머리 중심, 앞 = -y
loft(HS, [(0, -0.13, -0.33, 0.09, 0.07), (0, -0.10, -0.27, 0.155, 0.14), (0, -0.04, -0.14, 0.195, 0.205), (0, 0.0, 0.0, 0.225, 0.25), (0, 0.02, 0.13, 0.235, 0.265), (0, 0.03, 0.24, 0.20, 0.23)],
     segs=16, sub=2, expo=0.88, cap0=0.02, cap1=0.04, amp=0.015, freq=9.0, seed=220)
for sx in (-1, 1):
    push(HS, (sx * 0.095, -0.24, 0.035), 0.10, -0.085)     # 눈구멍
    push(HS, (sx * 0.17, -0.16, -0.13), 0.12, -0.065)      # 꺼진 볼
    push(HS, (sx * 0.17, -0.17, -0.03), 0.07, 0.03)        # 광대
push(HS, (0, -0.25, -0.145), 0.085, -0.05)                 # 벌린 입
plate(HS, [(0, -0.21, 0.06), (0, -0.315, -0.055), (0, -0.23, -0.075)], (1, 0, 0), 0.055)   # 코
prism(HS, P_box(0.05, 0.05), [(-0.18, -0.20, 0.085), (-0.08, -0.255, 0.075), (0.0, -0.255, 0.085), (0.08, -0.255, 0.075), (0.18, -0.20, 0.085)], up=(0, 0, 1))   # 눈썹뼈
blob(HD, (0, -0.215, -0.15), (0.085, 0.03, 0.045), 8, 5)
for sx in (-1, 1):
    blob(HD, (sx * 0.093, -0.195, 0.03), (0.062, 0.03, 0.045), 8, 5)
    blob(HG, (sx * 0.093, -0.215, 0.028), (0.036, 0.022, 0.026), 7, 5)
for i in range(5):   # 이
    box(HH, (-0.05 + i * 0.025, -0.232, -0.118 - 0.006 * (i % 2)), (0.018, 0.012, 0.03))
mh = begin()
dome = [(0.02, 0.315), (0.09, 0.31), (0.18, 0.28), (0.26, 0.20), (0.305, 0.09), (0.31, 0.0), (0.28, 0.0), (0.22, 0.18), (0.06, 0.28), (-0.012, 0.29), (-0.025, 0.365), (0.0, 0.375)]
revolve(HH, dome, (0, 0, 0), (0, 0, 1), 18, 0.05, 9, up=(0, 1, 0))
for x, h in ((-0.10, 0.0), (0.0, 0.018), (0.10, 0.0)):     # 안전모 등줄 3개
    prism(HH, P_box(0.045, 0.05), [(x, -0.275, 0.13), (x, -0.18, 0.248 + h), (x, 0.0, 0.30 + h), (x, 0.17, 0.255 + h), (x, 0.275, 0.13)])
def hat(p):
    if p.z < 0.03 and p.y < -0.25:
        p.y *= 1.0 + 0.16 * max(0.0, 1 - abs(p.x) / 0.36)      # 챙
        p.z += 0.02
    d = (p - V((0.20, -0.14, 0.27))).length                     # 찍힌 자국
    if d < 0.17:
        p -= V((0.5, -0.35, 0.8)) * 0.09 * (1 - d / 0.17)
    return Matrix.Rotation(math.radians(-7), 3, 'X') @ Matrix.Rotation(math.radians(-7), 3, 'Y') @ p + V((0.008, 0.012, 0.125))
finish(mh, hat, HH)
HEAD_C = V((0.0, -1.20, 1.28))
HEAD_R = Matrix.Rotation(math.radians(6), 3, 'Y') @ Matrix.Rotation(math.radians(14), 3, 'X')
finish(M_HEAD, lambda p: HEAD_R @ (p * 1.10) + HEAD_C, "Head__")


# ---- 틀에 박힌 리벳 (몇 개는 빠져 나감) ----
def rivets(p, q, n, count, off):
    p = V(p); q = V(q); n_ = V(n).normalized()
    for i in range(count):
        if RND.random() < 0.18:
            continue
        c = p.lerp(q, (i + 0.6) / (count + 0.2)) + n_ * off
        prism(RU, [(math.cos(2 * math.pi * k / 5) * 0.026, math.sin(2 * math.pi * k / 5) * 0.026) for k in range(5)], [c - n_ * 0.03, c + n_ * 0.022], up=(0.3, 0.5, 0.8))
for sx in (-1, 1):
    rivets(S(sx, FK), S(sx, FT), (0, -1, 0.1), 8, 0.06)
    rivets(S(sx, FB), S(sx, FK), (0, -1, -0.4), 5, 0.06)
    rivets(S(sx, BK), S(sx, BT), (0, 1, 0), 7, 0.06)
rivets(S(1, FK), S(1, BK), (1, 0, 0), 9, 0.068)
rivets(S(1, FT), S(1, BT), (1, 0, 0), 8, 0.068)
rivets(S(-1, BK), S(1, BK), (0, 1, 0), 9, 0.058)

# ---- 운전실 전체: 큰 찌그러짐 → 앞으로 숙이고 왼쪽(+x)으로 기울임 ----
DENTS = (((1.10, -0.55, -0.05), 0.62, (-0.24, 0.10, 0.05)), ((-1.05, 0.55, 0.0), 0.55, (0.17, -0.08, 0.0)),
         ((0.45, 0.95, 1.95), 0.75, (0.0, -0.20, -0.20)), ((-0.50, -1.0, 2.05), 0.62, (0.02, 0.10, -0.20)),
         ((1.08, 0.80, 1.25), 0.60, (-0.16, -0.10, 0.0)), ((-1.05, -0.75, 1.45), 0.50, (0.13, 0.05, 0.0)),
         ((-0.35, 1.15, -0.45), 0.50, (0.0, -0.10, 0.14)), ((0.95, 1.0, 0.45), 0.45, (-0.12, -0.14, 0.05)))
CAB_ROT = Matrix.Rotation(math.radians(5.0), 3, 'Y') @ Matrix.Rotation(math.radians(6.0), 3, 'X')
CAB_PIV = V((0, 0, -0.60))
def crush(p):
    if p.z > 1.35:      # 왼쪽 앞 지붕 모서리가 주저앉음
        k = min(1.0, (p.z - 1.35) / 0.65)
        fx = max(0.0, min(1.0, (p.x + 0.05) / 1.15)); fy_ = max(0.0, min(1.0, (0.55 - p.y) / 1.4))
        p.z -= 0.36 * k * fx * fy_
    w_ = V((noise.noise(p * 1.1 + V((3, 1, 7))), noise.noise(p * 1.1 + V((8, 5, 2))), noise.noise(p * 1.1 + V((1, 9, 4)))))
    p += w_ * 0.09
    for c, r, d in DENTS:
        q = (p - V(c)).length
        if q < r:
            p += V(d) * (1 - q / r)
    return p
def cab_xf(p):
    return CAB_ROT @ (p - CAB_PIV) + CAB_PIV
for n_ in (PT, GL, RU, DK):
    finish(M_CAB, crush, n_)
finish(M_CAB, cab_xf)

# ================= 3) 허리·골반: 선회 베어링 + 찢긴 차대 =================
LP, LR, LC, LD = "LowerTorso__Paint", "LowerTorso__Rust", "LowerTorso__Cloth", "LowerTorso__Dark"
gear = []
bm_ = bm_for(LR)
N = 36     # 선회 기어 (톱니)
rows = []
for i in range(N * 2):
    a = math.pi * i / N
    r = 0.78 if (i // 2) % 2 else 0.70
    d = V((math.cos(a) * r, math.sin(a) * r * 0.86 + 0.08, 0))
    rows.append([bm_.verts.new(d + V((0, 0, z))) for z in (-0.615, -0.735)])
for i in range(N * 2):
    a, b = rows[i], rows[(i + 1) % (N * 2)]
    bm_.faces.new((a[0], a[1], b[1], b[0]))
bm_.faces.new([r[0] for r in rows]); bm_.faces.new([r[1] for r in reversed(rows)])
revolve(LD, [(-0.52, 0.0), (-0.52, 0.56), (-0.80, 0.60), (-0.80, 0.0)], (0, 0.06, 0), (0, 0, 1), 12, 0.05, 2)
for y in (-0.40, 0.50):
    prism(LP, P_I(0.15, 0.24, 0.045), [(-0.92, y, -0.88), (-0.2, y - 0.02, -0.87), (0.3, y, -0.90), (0.92, y, -0.88)], up=(0, 1, 0), jit=0.012, seed=int(300 + y * 10))
for x in (-0.80, 0.0, 0.80):
    prism(LR, P_I(0.14, 0.20, 0.04), [(x, -0.38, -0.87), (x, 0.50, -0.87)], up=(1, 0, 0), jit=0.01, seed=int(310 + x * 10))
for sx in (-1, 1):     # 고관절 받침판
    for dx in (0.10, 0.90):
        plate(LP, [(sx * dx, -0.30, -0.78), (sx * dx, 0.34, -0.78), (sx * dx, 0.24, -1.10), (sx * dx, 0.02, -1.22), (sx * dx, -0.20, -1.10)], (1, 0, 0), 0.05)
    bolt(LR, (sx * 0.93, 0.02, -1.02), (sx, 0, 0), 0.10, 0.05)
# 찢겨 늘어진 바닥 철판 자락 + 작업복 자락
sheet(LP, (-0.62, -0.50, -1.02), (-0.18, -0.52, -1.00), (-0.16, -0.50, -0.78), (-0.66, -0.50, -0.78), 3, 2, 0.035, 0.04, 320, tear=0.05)
sheet(LC, (-0.12, -0.50, -1.52), (0.34, -0.50, -1.42), (0.38, -0.49, -0.80), (-0.16, -0.49, -0.80), 7, 6, 0.03, 0.05, 321, tear=0.05, keep=lambda u, v: v > 0.75 - 0.7 * abs(math.sin(u * 7 + 0.6)))
sheet(LC, (0.40, 0.60, -1.46), (-0.36, 0.60, -1.36), (-0.40, 0.58, -0.80), (0.42, 0.58, -0.80), 7, 6, 0.03, 0.05, 322, tear=0.05, keep=lambda u, v: v > 0.75 - 0.6 * abs(math.sin(u * 8 + 1)))
# 열쇠 꾸러미 (문을 잠근 열쇠): 크게, 앞 오른쪽 허리
ring = Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed()
torus(LR, (-0.72, -0.55, -1.06), 0.13, 0.13, 0.02, ring, 10, 4)
for k in range(5):
    a = math.radians(-44 + 22 * k); d = V((math.sin(a), 0, -math.cos(a))); p = V((-0.72, -0.56 - 0.014 * (k % 2), -1.06)) + d * 0.12
    R = Matrix.Rotation(-a, 3, 'Y')
    box(LR, p + d * 0.05, (0.09, 0.018, 0.08), rot=R); box(LR, p + d * 0.18, (0.032, 0.018, 0.22), rot=R)
    box(LR, p + d * 0.25 + R @ V((0.03, 0, 0)), (0.05, 0.016, 0.035), rot=R)

# ================= 4) 다리: 앙상한 작업복 다리에 덧댄 철골 틀 + 넓은 강철 발 =================
for side, sx in (("Left", 1), ("Right", -1)):
    s0 = 400 + sx * 10
    UC, UP_, UR = side + "UpperLeg__Cloth", side + "UpperLeg__Paint", side + "UpperLeg__Rust"
    WC, WP, WR = side + "LowerLeg__Cloth", side + "LowerLeg__Paint", side + "LowerLeg__Rust"
    FS, FR = side + "Foot__Steel", side + "Foot__Rust"
    X = lambda x: sx * x
    loft(UC, [(X(.49), 0.03, -0.90, 0.27, 0.28), (X(.50), 0.02, -1.25, 0.25, 0.27), (X(.51), 0.0, -1.60, 0.20, 0.22), (X(.51), -0.02, -1.92, 0.19, 0.20)], segs=10, sub=2, expo=0.8, cap0=0.05, cap1=0.03, amp=0.10, freq=5.0, seed=s0)
    lattice(UP_, (X(.51), 0.02, -1.06), (X(.52), 0.0, -1.80), (0.36, 0.33), (0.30, 0.28), 2, 0.09, 0.025, 0.065, seed=s0 + 1, skip=((3, 0),) if sx > 0 else ((1, 1),))
    # 무릎: 옆 경첩판 + 앞 무릎 철판
    for dx in (0.185, 0.845):
        plate(UR, [(X(dx), -0.20, -1.74), (X(dx), 0.18, -1.74), (X(dx), 0.16, -2.00), (X(dx), 0.0, -2.08), (X(dx), -0.16, -2.00)], (1, 0, 0), 0.04)
    bolt(UR, (X(.865), 0.0, -1.92), (sx, 0, 0), 0.085, 0.05)
    sheet(WP, (X(.51) - 0.25, -0.33, -2.12), (X(.51) + 0.25, -0.33, -2.12), (X(.51) + 0.22, -0.36, -1.76), (X(.51) - 0.22, -0.36, -1.76), 4, 3, 0.05, 0.05, s0 + 3, tear=0.05)
    loft(WC, [(X(.51), -0.02, -1.84, 0.19, 0.20), (X(.51), 0.03, -2.15, 0.21, 0.23), (X(.51), 0.02, -2.50, 0.17, 0.18), (X(.51), 0.0, -2.90, 0.17, 0.18)], segs=10, sub=2, expo=0.8, cap0=0.03, cap1=0.03, amp=0.09, freq=5.0, seed=s0 + 4)
    lattice(WP, (X(.52), 0.0, -2.02), (X(.53), 0.0, -2.88), (0.29, 0.27), (0.36, 0.31), 3, 0.09, 0.025, 0.06, seed=s0 + 5, skip=((0, 1),) if sx > 0 else ((3, 2),))
    if sx < 0:      # 오른다리: 정강이에 덧댄 두꺼운 고철판
        sheet(WR, (X(.80), -0.36, -2.78), (X(.26), -0.36, -2.74), (X(.30), -0.33, -2.22), (X(.76), -0.33, -2.16), 4, 4, 0.05, 0.045, 470, tear=0.07)
        sheet(UR, (X(.88), 0.24, -1.68), (X(.88), -0.28, -1.60), (X(.90), -0.30, -1.16), (X(.90), 0.22, -1.22), 4, 3, 0.045, 0.04, 471, tear=0.07)
    else:           # 왼다리: 부러져 튀어나온 철근 + 전선 감김
        for a_, b_, c_ in (((0.78, 0.22, -2.0), (0.93, 0.36, -1.72), (1.02, 0.40, -1.44)), ((0.70, 0.27, -2.1), (0.76, 0.44, -1.80), (0.72, 0.54, -1.60))):
            rebar(WR, (a_, b_, c_), 0.028)
        sheet(UR, (0.30, -0.36, -1.62), (0.80, -0.36, -1.50), (0.84, -0.37, -1.18), (0.28, -0.37, -1.24), 4, 3, 0.04, 0.04, 472, tear=0.07, keep=lambda u, v: u + v > 0.45)
    # 정강이에 감아 용접한 띠쇠
    for z, k in ((-2.30, 0.31), (-2.64, 0.345)):
        c = (X(.525), 0.0, z)
        for a, b in (((-k, -k), (k, -k)), ((k, -k), (k, k)), ((k, k), (-k, k)), ((-k, k), (-k, -k))):
            prism(WR, P_box(0.09, 0.03), [(c[0] + a[0], a[1] * 0.93, z), (c[0] + b[0], b[1] * 0.93, z + RND.uniform(-0.03, 0.03))], up=(0, 0, 1))
    # 발: 바깥·앞으로 넓은 강철 신발 (안쪽은 0.07 까지만)
    inn, out = 0.07, 1.08
    zt, zb = -2.98, GROUND
    pts = [(inn, -0.62), (inn + 0.10, -0.80), (0.86, -0.84), (out, -0.62), (out, 0.30), (0.94, 0.50), (inn + 0.08, 0.50), (inn, 0.34)]
    bm_ = bm_for(FS)
    lo = [bm_.verts.new((X(x), y, zb)) for x, y in pts]; mi = [bm_.verts.new((X(x), y, zb + 0.09)) for x, y in pts]
    hi = [bm_.verts.new((X(0.54 + (x - 0.54) * 0.74), 0.0 + y * (0.62 if y < 0 else 0.80), zt + (0.02 if y > 0 else -0.05))) for x, y in pts]
    for a, b in ((lo, mi), (mi, hi)):
        for i in range(8):
            j = (i + 1) % 8
            bm_.faces.new((a[i], a[j], b[j], b[i]))
    bm_.faces.new(lo); bm_.faces.new(hi)
    prism(FR, P_box(0.05, 0.13), [(X(inn + 0.08), -0.80, zb + 0.066), (X(0.5), -0.835, zb + 0.066), (X(0.88), -0.84, zb + 0.066), (X(out), -0.60, zb + 0.066)], up=(0, 1, 0))       # 발끝 앵글
    for x in (0.22, 0.52, 0.82):     # 발등 갈비
        prism(FR, P_box(0.05, 0.08), [(X(x), -0.80, zb + 0.10), (X(0.54 + (x - .54) * .8), -0.44, zt - 0.02), (X(0.54 + (x - .54) * .8), -0.28, zt + 0.10)])
    for x, y in ((0.98, -0.45), (0.98, 0.10), (0.98, 0.34)):
        bolt(FR, (X(x), y, zb + 0.10), (sx * 0.4, 0, 1), 0.045, 0.04)
    sheet(FR, (X(0.24), 0.36, zb + 0.10), (X(0.86), 0.36, zb + 0.10), (X(0.82), 0.33, -2.78), (X(0.26), 0.33, -2.78), 3, 2, 0.04, 0.03, s0 + 7)     # 뒤꿈치 판

# ================= 5) 오른팔: 크레인 붐 =================
AX = -1.52      # 팔 굵기를 바깥으로 키움 (안쪽 면은 운전실과 떨어져야 함)
UAP, UAR = "RightUpperArm__Paint", "RightUpperArm__Rust"
SHO = V((AX, 0.02, 0.86))
# 운전실 쪽 받침 (UpperTorso): 두꺼운 브래킷
for y in (-0.30, 0.34):
    plate(RU, [(-0.86, y, 0.40), (-1.18, y, 0.62), (-1.22, y, 1.04), (-0.86, y, 1.34)], (0, 1, 0), 0.07)
revolve(RU, [(0, 0.0), (0, 0.30), (0.20, 0.27), (0.20, 0.0)], (-1.00, 0.02, 0.86), (-1, 0, 0), 10, 0.05, 8)
slag(RU, (-1.02, -0.20, 1.10), (0.16, 0.22, 0.20), 501, 0.09)
# 어깨 도르래 통: 모난 옆판 두 장 + 그 사이 와이어 드럼
def octo(x, r, name, th, squash=1.0, cut=0.42):
    pts = []
    for sy, sz in ((-cut, -1), (cut, -1), (1, -cut), (1, cut), (cut, 1), (-cut, 1), (-1, cut), (-1, -cut)):
        pts.append((x, SHO.y + sy * r, SHO.z + sz * r * squash))
    plate(name, pts, (1, 0, 0), th)
octo(AX - 0.37, 0.56, UAP, 0.07); octo(AX + 0.31, 0.50, UAP, 0.07)
revolve(UAR, [(-0.33, 0.02), (-0.33, 0.46), (-0.25, 0.46), (-0.23, 0.34), (-0.16, 0.38), (-0.09, 0.34), (-0.02, 0.38), (0.05, 0.34), (0.12, 0.38), (0.18, 0.34), (0.20, 0.44), (0.27, 0.44), (0.27, 0.02)],
        SHO, (1, 0, 0), 14, 0.03, 4)
bolt(UAR, (AX - 0.40, SHO.y, SHO.z), (-1, 0, 0), 0.17, 0.10, 8)
for k in range(6):
    a = math.pi * k / 3 + 0.3
    bolt(UAR, (AX - 0.40, SHO.y + math.cos(a) * 0.40, SHO.z + math.sin(a) * 0.40), (-1, 0, 0), 0.036, 0.035)
# 어깨 위 찢긴 덮개 철판
sheet(UAP, (AX - 0.50, -0.52, 1.20), (AX + 0.30, -0.48, 1.26), (AX + 0.26, 0.10, 1.54), (AX - 0.44, 0.10, 1.60), 4, 3, 0.05, 0.05, 510, tear=0.06)
sheet(UAP, (AX - 0.44, 0.10, 1.60), (AX + 0.26, 0.10, 1.54), (AX + 0.30, 0.56, 1.18), (AX - 0.50, 0.58, 1.16), 4, 2, 0.05, 0.05, 511, tear=0.06, keep=lambda u, v: not (u > 0.6 and v > 0.5))
lattice(UAP, (AX, 0.02, 0.62), (AX, 0.02, 0.17), (0.34, 0.35), (0.33, 0.34), 1, 0.10, 0.028, 0.07, seed=520)
# 팔꿈치 경첩
for x in (AX - 0.365, AX + 0.335):
    plate(UAP, [(x, -0.30, 0.30), (x, 0.34, 0.30), (x, 0.22, -0.04), (x, 0.02, -0.12), (x, -0.18, -0.04)], (1, 0, 0), 0.05)
prism(UAR, [(math.cos(math.pi * i / 4) * 0.095, math.sin(math.pi * i / 4) * 0.095) for i in range(8)], [(AX - 0.45, 0.02, 0.07), (AX + 0.40, 0.02, 0.07)], up=(0, 0, 1))
# 아래 붐
FAP, FAR = "RightLowerArm__Paint", "RightLowerArm__Rust"
for x in (AX - 0.30, AX + 0.275):
    plate(FAP, [(x, -0.14, 0.12), (x, 0.18, 0.12), (x, 0.30, -0.16), (x, -0.26, -0.16)], (1, 0, 0), 0.045)
lattice(FAP, (AX, 0.02, -0.10), (AX, 0.02, -0.86), (0.335, 0.34), (0.30, 0.31), 3, 0.10, 0.028, 0.065, seed=530, skip=((0, 1),))
for p, n in (((AX - 0.335, -0.14, -0.13), (-1, 0, 0)), ((AX - 0.335, 0.18, -0.13), (-1, 0, 0)), ((AX - 0.14, -0.33, -0.12), (0, -1, 0)), ((AX + 0.14, -0.33, -0.12), (0, -1, 0))):
    bolt(FAR, p, n, 0.035, 0.03)
hose = [(math.cos(math.pi * k / 3) * 0.05, math.sin(math.pi * k / 3) * 0.05) for k in range(6)]
prism(FAR, hose, [(AX + 0.05, 0.06, 0.02), (AX + 0.10, 0.12, -0.30), (AX - 0.04, 0.10, -0.60), (AX - 0.02, 0.02, -0.92)], up=(1, 0, 0))
sheet(FAR, (AX - 0.35, -0.12, -0.74), (AX - 0.35, 0.28, -0.66), (AX - 0.36, 0.26, -0.30), (AX - 0.36, -0.18, -0.40), 3, 3, 0.035, 0.03, 535, tear=0.05)     # 덧댄 고철판
# 붐 끝 (RightHand): 옆판 두 장 사이에 큰 도르래
HP, HR, HK = "RightHand__Paint", "RightHand__Rust", "RightHand__Hook"
for x in (AX - 0.245, AX + 0.245):
    plate(HP, [(x, -0.26, -0.84), (x, 0.30, -0.84), (x, 0.34, -1.10), (x, 0.18, -1.44), (x, -0.14, -1.44), (x, -0.32, -1.12)], (1, 0, 0), 0.05)
for y in (-0.25, 0.29):
    prism(HP, P_box(0.50, 0.05), [(AX, y, -0.84), (AX, y * 1.02, -0.98)], up=(1, 0, 0))
revolve(HR, [(-0.13, 0.05), (-0.13, 0.30), (-0.07, 0.30), (-0.03, 0.22), (0.03, 0.22), (0.07, 0.30), (0.13, 0.30), (0.13, 0.05)], (AX, 0.0, -1.18), (1, 0, 0), 14, 0.02, 6)
bolt(HR, (AX - 0.25, 0.0, -1.18), (-1, 0, 0), 0.10, 0.06); bolt(HR, (AX + 0.25, 0.0, -1.18), (1, 0, 0), 0.10, 0.05)
HOOK_YAW = math.radians(28)
hdir = V((-math.sin(HOOK_YAW), -math.cos(HOOK_YAW), 0)); hn = V((-math.cos(HOOK_YAW), math.sin(HOOK_YAW), 0))
HO = V((-1.33, -0.15, -0.02))
# 사슬 두 줄 → 갈고리 뭉치
for y in (-0.10, 0.14):
    chain(HR, [(AX, y, -1.34), (AX * 0.55 + HO.x * 0.45, y * 0.8 - 0.03, -1.62), (HO.x, y * 0.5 - 0.08, -1.94)], link_len=0.20, link_w=0.145, thick=0.032, useg=8, vseg=4)
# 갈고리: 단조 쇠 (모난 단면, 두꺼운 배, 뾰족한 끝). 로컬 (h = 앞, z). 살짝 바깥으로 돌려 앞에서도 모양이 읽힘
HC = (0.45, -2.62)      # 고리 중심
keys = [(0.0, -2.05, 0.10, 0.10), (0.0, -2.22, 0.115, 0.115)]
for a, w, t in ((178, 0.135, 0.12), (205, 0.17, 0.135), (232, 0.205, 0.145), (260, 0.215, 0.145), (290, 0.20, 0.14), (320, 0.165, 0.125), (350, 0.125, 0.105), (18, 0.09, 0.08), (42, 0.05, 0.05)):
    r = 0.41 + (0.05 if a in (350, 18) else 0) + (0.10 if a == 42 else 0)
    keys.append((HC[0] + math.cos(math.radians(a)) * r, HC[1] + math.sin(math.radians(a)) * r, w, t))
bm_ = bm_for(HK)
prof = [(-1, -0.45), (-0.55, -1), (0.45, -0.8), (1, -0.35), (1, 0.35), (0.45, 0.8), (-0.55, 1), (-1, 0.45)]     # 안쪽이 넓은 사다리꼴
rows = []
for i, (h, z, w, t) in enumerate(keys):
    q0 = keys[max(0, i - 1)]; q1 = keys[min(len(keys) - 1, i + 1)]
    d = V((q1[0] - q0[0], q1[1] - q0[1])).normalized()
    ou = V((d.y, -d.x))      # 고리 바깥쪽(왼손 방향이면 뒤집음)
    if ou.dot(V((h - HC[0], z - HC[1]))) < 0:
        ou = -ou
    row = []
    for a, b in prof:
        hh = h + ou.x * a * w * 0.62; zz = z + ou.y * a * w * 0.62
        row.append(bm_.verts.new(HO + hdir * hh + V((0, 0, zz)) + hn * b * t))
    rows.append(row)
for a, b in zip(rows, rows[1:]):
    for i in range(8):
        bm_.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
bm_.faces.new(rows[0]); tip = bm_.verts.new(sum((v.co for v in rows[-1]), V()) / 8 + V((0, 0, 0.09)) - hdir * 0.05)
for i in range(8):
    bm_.faces.new((rows[-1][i], rows[-1][(i + 1) % 8], tip))
# 갈고리 목: 너트 + 옆판 뭉치 (맨쇠)
prism(HK, [(math.cos(math.pi * i / 3) * 0.17, math.sin(math.pi * i / 3) * 0.17) for i in range(6)], [HO + V((0, 0, -2.00)), HO + V((0, 0, -2.13))], up=(1, 0, 0))
for s in (-1, 1):
    c = HO + hn * 0.10 * s
    plate(HK, [c + hdir * a + V((0, 0, z)) for a, z in ((-0.17, -2.06), (-0.22, -1.96), (-0.17, -1.84), (0.17, -1.84), (0.22, -1.96), (0.17, -2.06))], hn, 0.07)
prism(HK, P_box(0.07, 0.07), [HO + hn * 0.19 + V((0, 0, -1.94)), HO - hn * 0.19 + V((0, 0, -1.94))], up=(0, 0, 1))
# 부러진 안전 걸쇠
prism(HR, P_box(0.05, 0.025), [HO + hdir * 0.10 + V((0, 0, -2.28)), HO + hdir * 0.22 + V((0, 0, -2.38)), HO + hdir * 0.27 + V((0, 0, -2.54))], up=hn)

# ================= 6) 왼팔: 운전실 옆창에서 빠져나온 앙상한 사람 팔 + 녹아 붙은 확성기 =================
UL, UK = "LeftUpperArm__Cloth", "LeftUpperArm__Skin"
EL = V((1.56, 0.17, 0.10))
loft(UL, [(1.02, -0.02, 0.93, 0.16, 0.17), (1.24, 0.03, 0.88, 0.185, 0.18), (1.40, 0.08, 0.62, 0.155, 0.155), (1.47, 0.12, 0.42, 0.17, 0.165)], segs=11, sub=3, expo=0.85, cap0=0.05, cap1=0.0, amp=0.13, freq=8.0, seed=601, up=(0, 1, 0))
loft(UK, [(1.42, 0.09, 0.56, 0.11, 0.11), (1.50, 0.14, 0.32, 0.10, 0.105), (EL.x, EL.y, EL.z + 0.04, 0.115, 0.125)], segs=9, sub=2, cap0=0.02, cap1=0.05, amp=0.03, freq=9.0, seed=602, up=(0, 1, 0))
sheet("LeftUpperArm__Rust", (1.02, -0.24, 1.02), (1.44, -0.20, 0.86), (1.46, 0.02, 1.02), (1.00, 0.0, 1.16), 4, 2, 0.045, 0.04, 603, tear=0.06)      # 어깨에 박힌 고철판 (꺾인 두 면)
sheet("LeftUpperArm__Rust", (1.00, 0.0, 1.16), (1.46, 0.02, 1.02), (1.42, 0.26, 0.88), (1.02, 0.24, 1.04), 4, 2, 0.045, 0.04, 605, tear=0.07)
rebar("LeftUpperArm__Rust", [(1.30, -0.20, 0.74), (1.40, 0.10, 0.70), (1.46, 0.36, 0.72)], 0.028)      # 팔을 꿴 철근
LK, LRr = "LeftLowerArm__Skin", "LeftLowerArm__Rust"
WR_ = V((1.49, -0.02, -0.72))
loft(LK, [(EL.x, EL.y + 0.02, EL.z + 0.08, 0.10, 0.11), (EL.x, EL.y + 0.01, EL.z - 0.04, 0.125, 0.135), (1.555, 0.11, -0.20, 0.135, 0.13), (1.52, 0.04, -0.48, 0.105, 0.10), (WR_.x, WR_.y, WR_.z, 0.085, 0.08)],
     segs=10, sub=2, cap0=0.05, cap1=0.03, amp=0.035, freq=9.0, seed=604, up=(0, 1, 0))
push(LK, (EL.x + 0.03, EL.y + 0.16, EL.z), 0.13, 0.05)        # 튀어나온 팔꿈치 뼈
# 팔뚝에 친친 감은 확성기 전선 + 덧댄 쇠막대
pth = []
for i in range(26):
    t = i / 25; a = t * math.pi * 2 * 3.5
    c = V((1.555, 0.12, -0.14)).lerp(V((1.50, 0.0, -0.66)), t); r = 0.165 - 0.055 * t
    pth.append(c + V((math.cos(a) * r, math.sin(a) * r, 0.02 * math.sin(a * 2))))
prism("LeftLowerArm__Dark", [(0.022, 0), (0, 0.022), (-0.022, 0), (0, -0.022)], pth, up=(0, 0, 1))
prism(LRr, P_box(0.05, 0.03), [(1.71, 0.16, 0.06), (1.70, 0.10, -0.28), (1.62, 0.0, -0.70)], up=(0, 1, 0), jit=0.01)
# 손: 확성기 손잡이를 움켜쥔 뼈마디
LH, LM, LDk, LRu = "LeftHand__Skin", "LeftHand__Mega", "LeftHand__Dark", "LeftHand__Rust"
blob(LH, (1.49, -0.05, -0.84), (0.13, 0.15, 0.15), 9, 6, 0.03, 9.0, 610, square=0.85)
for i in range(4):
    z = -0.75 - i * 0.065
    finger(LH, [(1.37, -0.06, z), (1.35, -0.20, z - 0.01), (1.44, -0.28, z - 0.02), (1.54, -0.26, z - 0.02)], 0.042, 0.032, 5)
finger(LH, [(1.57, -0.10, -0.74), (1.60, -0.22, -0.72), (1.54, -0.30, -0.72)], 0.045, 0.035, 5)
# 확성기: 찌그러진 나팔 (앞 = -y, 사이렌 동작이 이 방향을 그대로 겨눔)
MO = V((1.49, -0.14, -0.70))
revolve(LM, [(0.02, 0.13), (0.16, 0.14), (0.18, 0.10), (0.30, 0.115), (0.52, 0.19), (0.74, 0.30), (0.90, 0.42), (0.98, 0.50), (0.985, 0.47), (0.90, 0.39), (0.74, 0.27), (0.52, 0.16), (0.30, 0.08), (0.02, 0.07)],
        MO, (0, -1, 0), 14, 0.16, 12)
revolve(LDk, [(0.36, 0.0), (0.36, 0.10), (0.52, 0.155), (0.74, 0.262), (0.90, 0.38), (0.86, 0.36), (0.70, 0.225), (0.50, 0.10), (0.62, 0.07), (0.66, 0.0)], MO, (0, -1, 0), 14, 0.16, 12)
revolve(LDk, [(-0.10, 0.0), (-0.10, 0.155), (0.10, 0.17), (0.10, 0.0)], MO, (0, -1, 0), 10, 0.05, 13)        # 뒤 울림통
prism(LDk, P_box(0.08, 0.10), [(1.49, -0.20, -0.80), (1.49, -0.16, -1.04)], up=(1, 0, 0))                     # 손잡이
revolve(LRu, [(0.95, 0.475), (0.95, 0.525), (1.01, 0.53), (1.01, 0.475)], MO, (0, -1, 0), 14, 0.16, 12)       # 테두리
for a in (40, 160, 280):     # 나팔 받침 살
    d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
    prism(LRu, P_box(0.045, 0.025), [MO + d * 0.15 + V((0, -0.04, 0)), MO + d * 0.175 + V((0, -0.40, 0)), MO + d * 0.35 + V((0, -0.78, 0))], up=d)
slag(LRu, (1.50, -0.20, -0.72), (0.17, 0.15, 0.13), 612, 0.09)
slag(LRu, (1.58, -0.06, -0.78), (0.12, 0.13, 0.13), 613, 0.08)

# ================= 마무리 =================
MATCOL = {"Cloth": (0.055, 0.060, 0.065), "Vest": (0.27, 0.075, 0.020), "Strip": (0.26, 0.25, 0.21), "Skin": (0.27, 0.165, 0.125), "Helmet": (0.74, 0.71, 0.62),
          "Steel": (0.075, 0.072, 0.070), "Rust": (0.115, 0.052, 0.026), "Paint": (0.37, 0.195, 0.045), "Hook": (0.30, 0.29, 0.27),
          "Glass": (0.20, 0.25, 0.26), "Dark": (0.012, 0.012, 0.012), "Glow": (1.0, 0.30, 0.04), "Mega": (0.26, 0.045, 0.030)}
print(finalize(col, MATCOL, decimate=None, sharp_keys=()))
SHARP = {"Skin": 42, "Cloth": 24, "Helmet": 34, "Vest": 34}       # 나머지(쇠)는 15도만 꺾여도 각이 섬 → 풍선 느낌 방지
for o in col.objects:
    lim = math.radians(SHARP.get(o.name.split("__")[1], 15))
    b2 = bmesh.new(); b2.from_mesh(o.data)
    for e in b2.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0) > lim:
            e.smooth = False
    b2.to_mesh(o.data); b2.free()
