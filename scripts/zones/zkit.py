# Town2 빈 땅 채우기 — 구역을 통째로 재질별 메시로 굽는 도구 (2026-12-23). 구역 파일(scripts/zones/z_<이름>.py)이 exec 해서 씀.
#   실행: timeout 590 D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/zones/z_memorial.py -- [export] [prev 글자…]
# 좌표: 놓기는 Studio 월드 (X 동, Z 남, yaw = CFrame.Angles(0, rad(yaw), 0)). 물건 로컬은 Blender (x, y, z 위) — 앞 = 로컬 −y = Studio lookVector.
#   yaw 0 = 앞이 −Z(남북으로 "위쪽"), 90 = −X, 180 = +Z, −90 = +X.  Blender (x,y,z) ↔ Studio (−x, z, y).
# 메시 = 구역 × 덩어리(기본 72스터드 칸) × 재질. 충돌은 s.col() 상자. 이미 있는 재고(ServerStorage)는 s.stock().
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise as MN
sys.dont_write_bytecode = True
ROOT = "D:/god"; EXP = ROOT + "/exports/zones"; os.makedirs(EXP, exist_ok=True)
V, rad, T_ = Vector, math.radians, Matrix.Translation
RZ, RX, RY = (lambda a: Matrix.Rotation(rad(a), 4, 'Z')), (lambda a: Matrix.Rotation(rad(a), 4, 'X')), (lambda a: Matrix.Rotation(rad(a), 4, 'Y'))
SIGN = json.load(open(ROOT + "/scripts/zones/signs.json"))
# 그림 재질: (texture_ids 묶음, 이름표 Color/Normal/Roughness/Metalness, 톤, 한 타일 스터드 — None = UV 를 직접 줌)
W = "Warehouse"
SKIN = {"Wood": (W, "wood", "wood", "wood", None, (214, 204, 188), 4), "Board": (W, "board", "wood", "wood", None, (215, 206, 190), 4), "Metal": (W, "metal", "metal", "metal", "metal", (190, 190, 182), 6),
        "Steel": (W, "steel", "steel", "steel", None, (255, 255, 255), 6), "White": (W, "trucki", "chipb", "chipb", None, (222, 218, 204), 8), "Olive": (W, "trucki", "chipb", "chipb", None, (126, 128, 92), 8),
        "Red": (W, "truck", "chip", "chip", None, (232, 214, 205), 8), "Blue": (W, "drum", "chip", "chip", None, (200, 210, 210), 6), "Green": (W, "trucki", "chipb", "chipb", None, (92, 116, 98), 8), "Yellow": (W, "fork", "chip", "chip", None, (222, 212, 188), 6),
        "Tin": (W, "sheetr", "sheetr", "sheetr", None, (232, 228, 222), 9), "Sheet": (W, "sheet", "sheet", "sheet", None, (226, 222, 212), 9), "Block": (W, "core", "core", "core", None, (214, 208, 196), 10), "Box": (W, "box", "box", "box", None, (225, 215, 200), 4),
        "Sign": ("ZoneSign", "sign", None, None, None, (240, 236, 226), None), "Poster": ("Shelter", "poster", None, None, None, (235, 230, 218), None), "Photo": ("Memorial", "photo", "photo", "photo", None, (225, 220, 210), None), "Paper": ("Memorial", "paper", "paper", "paper", None, (228, 222, 210), None),
        "Flower": ("Memorial", "flower", "flower", "flower", None, (235, 225, 220), 1.2), "Petal": ("Memorial", "plush2", "plush2", "plush2", None, (222, 212, 190), 1.6), "Plush": ("Memorial", "plush", "plush", "plush", None, (225, 215, 205), 2), "Tarp": ("Memorial", "tarp", "tarp", "tarp", None, (150, 156, 146), 9)}
# 맵 재질: (Material, 변형 이름, 색)
MAT = {"Conc": ("Concrete", "Town2_Overpass_Conc", (214, 207, 193)), "ConcD": ("Concrete", "Town2_Overpass_Conc", (176, 168, 154)), "Pave": ("Pavement", "Town2_Sidewalk", (226, 206, 190)), "Stone": ("Concrete", "Town2_Overpass_Conc", (196, 192, 186)), "Rock": ("Rock", "", (108, 104, 98)),
       "Soil": ("Ground", "", (92, 78, 62)), "Brick": ("Concrete", "City_Brick04", (190, 172, 158)), "Plaster": ("Concrete", "Town_Plaster", (208, 200, 184)), "Rust": ("CorrodedMetal", "Town_RustDark", (190, 170, 158)), "Bark": ("Wood", "Tree_Bark", (150, 138, 122)), "Twig": ("Wood", "", (96, 82, 66)),
       "Dark": ("SmoothPlastic", "", (26, 26, 25)), "Rubber": ("Rubber", "", (34, 33, 32)), "Black": ("Fabric", "", (38, 37, 38)), "Wax": ("SmoothPlastic", "", (206, 196, 168)), "Leaf": ("Fabric", "", (74, 78, 44)), "Glass": ("Glass", "", (92, 104, 104)), "Seat": ("SmoothPlastic", "", (118, 116, 108)), "Bronze": ("Metal", "", (96, 78, 52)), "Asph": ("Asphalt", "Road_AsphaltOld1", (204, 194, 162))}
NOSHADOW = {"Photo", "Paper", "Poster", "Wax", "Flower", "Petal", "Leaf", "Glass", "Twig"}
PV = {"Conc": (.52, .49, .43), "ConcD": (.36, .33, .28), "Pave": (.44, .37, .32), "Stone": (.42, .41, .38), "Rock": (.24, .22, .19), "Soil": (.13, .10, .07), "Brick": (.36, .25, .20), "Plaster": (.55, .50, .42), "Rust": (.16, .09, .055), "Bark": (.17, .14, .11), "Twig": (.12, .09, .06), "Dark": (.012, .012, .011), "Rubber": (.02, .02, .02), "Black": (.02, .02, .022),
      "Wax": (.62, .55, .40), "Leaf": (.07, .08, .025), "Glass": (.1, .13, .13), "Seat": (.18, .175, .15), "Bronze": (.12, .08, .035), "Asph": (.10, .095, .08)}


class Zone:
    def __init__(s, name, cx, cz, y0, seed=1, chunk=72):
        s.name, s.cx, s.cz, s.y0, s.ck, s.rng = name, cx, cz, y0, chunk, random.Random(seed); s.bms = {}; s.M = Matrix.Identity(4); s.M3 = s.M.to_3x3(); s.ch = "A"; s.cols = []; s.items = []; s.rects = []; s.uo = V((0, 0)); s.cnt = {}; s.tag = "?"; s.under = []
        g = json.load(open(EXP + "/grid.json")).get(name); s.grid = g

    # ---- 자리 ----
    def ground(s, X, Z, floor=True, default=None):                                       # 땅 높이 (지형, 바닥 파트가 더 높으면 그쪽)
        g = s.grid; fx, fz = (X - g["x0"]) / 4, (Z - g["z0"]) / 4; i, j = int(math.floor(fx)), int(math.floor(fz)); hs = []; w = 0; h = 0
        for dj in (0, 1):
            for di in (0, 1):
                a, b = min(max(j + dj, 0), len(g["t"]) - 1), min(max(i + di, 0), len(g["t"][0]) - 1); t, f = g["t"][a][b], g["f"][a][b]; v = t if t is not None else None
                if floor and f is not None and (v is None or f > v): v = f
                if v is None: continue
                k = (1 - abs(fx - i - di)) * (1 - abs(fz - j - dj)); w += k; h += k * v
        if w < .01 and default is not None: return default
        if w < .01: raise SystemExit("땅 높이를 모름 %.0f, %.0f" % (X, Z))
        return h / w

    def at(s, X, Z, yaw=0, y=None, up=0, tilt=None):                       # 물건 자리 잡기. y 없으면 땅 위. tilt = 추가 회전 행렬
        yy = (s.ground(X, Z) if y is None else y) + up; s.M = T_((-(X - s.cx), Z - s.cz, yy - s.y0)) @ RZ(yaw)
        if tilt is not None: s.M = s.M @ tilt
        s.M3 = s.M.to_3x3(); s.ch = "%s%d" % (chr(65 + int((X - s.cx + 1000) // s.ck) - int((-300 + 1000) // s.ck)), int((Z - s.cz + 1000) // s.ck) - int((-300 + 1000) // s.ck)); s.uo = V((s.rng.random(), s.rng.random())); s.pos = (X, Z, yaw, yy); return s

    def sub(s, M):                                                         # 지금 자리 안에서 한 번 더 옮김 (with 문)
        class C:
            def __enter__(c): c.o = (s.M, s.M3, s.uo); s.M = s.M @ M; s.M3 = s.M.to_3x3(); s.uo = V((s.rng.random(), s.rng.random()))
            def __exit__(c, *a): s.M, s.M3, s.uo = c.o
        return C()

    def foot(s, hx, hz, name=None, X=None, Z=None, yaw=None, h=9):          # 겹침 검사용 네모 (Studio 로컬 반폭 x, z)
        p = s.pos; s.rects.append((name or s.tag, X if X is not None else p[0], Z if Z is not None else p[1], yaw if yaw is not None else p[2], hx, hz, p[3], h))

    def col(s, x0, x1, y0, y1, z0, z1, M=None):                            # 충돌 상자 (로컬)
        m = s.M @ (M or Matrix.Identity(4)); c = m @ V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); r = m.to_3x3(); A = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); R = A @ r @ A.transposed()
        s.cols.append((s.ch, [-c.x + s.cx, c.z + s.y0, c.y + s.cz] + [R[i][j] for i in range(3) for j in range(3)], [abs(x1 - x0), abs(z1 - z0), abs(y1 - y0)]))

    def stock(s, src, name, X, Z, yaw=0, up=0, roll=0, scale=1, half=None, y=None):   # 이미 있는 재고 놓기 (src = Plaza 또는 Assets 묶음 이름)
        yy = (s.ground(X, Z) if y is None else y); s.at(X, Z, yaw, y=yy); s.items.append((s.ch, src, name, round(X, 2), round(yy + up, 2), round(Z, 2), round(yaw, 1), roll, scale)); s.cnt["재고 " + name] = s.cnt.get("재고 " + name, 0) + 1
        if half: s.foot(half[0], half[1], name)

    # ---- 면 ----
    def poly(s, key, pts, want=None, uvs=None):
        k = (s.ch, key); b = s.bms.get(k)
        if b is None: b = bmesh.new(); b.loops.layers.uv.new("UVMap"); s.bms[k] = b
        P = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(len(P)): a, c = P[i], P[(i + 1) % len(P)]; n += V(((a.y - c.y) * (a.z + c.z), (a.z - c.z) * (a.x + c.x), (a.x - c.x) * (a.y + c.y)))
        if n.length < 1e-7: return None
        if want is not None and n.dot(V(want)) < 0: P = P[::-1]; n = -n; uvs = uvs[::-1] if uvs else None
        try: f = b.faces.new([b.verts.new(s.M @ p) for p in P])
        except ValueError: return None
        L = b.loops.layers.uv.active
        if uvs:
            for lp, u in zip(f.loops, uvs): lp[L].uv = u
        else:
            t = SKIN[key][6] if key in SKIN and SKIN[key][6] else 4; ax = max(range(3), key=lambda i: abs(n[i])); o = [i for i in range(3) if i != ax]
            if getattr(s, "gz", None) is not None and s.gz in o: o = [s.gz] + [i for i in o if i != s.gz]                                       # 나뭇결 방향 = u
            for lp, p in zip(f.loops, P): lp[L].uv = (p[o[0]] / t + s.uo.x, p[o[1]] / t + s.uo.y)
        return f

    def quad(s, key, c, u, v, cell, n=None):                               # 그림 한 칸 판: 가운데 c, 반폭 벡터 u(오른쪽)·v(위). cell = (u0,v0,u1,v1)
        c, u, v = V(c), V(u), V(v); a, b, e, d = cell; s.poly(key, [c - u - v, c + u - v, c + u + v, c - u + v], n if n is not None else u.cross(v), [(a, b), (e, b), (e, d), (a, d)])

    def sign(s, name, c, u, v, both=False):
        c, u, v = V(c), V(u), V(v); s.quad("Sign", c, u, v, SIGN[name])
        if both: s.quad("Sign", c - u.cross(v).normalized() * .06, -u, v, SIGN[name])

    def poster(s, c, u, v, i=None):                                        # 전단 0~7 실종, 8~11 안내
        i = s.rng.randrange(12) if i is None else i; q = 1 / 4; r = i // 4; s.quad("Poster", c, u, v, (i % 4 * q + .004, 1 - (r + 1) * .245 + .004, (i % 4 + 1) * q - .004, 1 - r * .245 - .004))

    def atlas(s, key, c, u, v, i=None):
        i = s.rng.randrange(16) if i is None else i; q = .25; s.quad(key, c, u, v, (i % 4 * q + .006, i // 4 * q + .006, (i % 4 + 1) * q - .006, (i // 4 + 1) * q - .006))

    def box(s, key, x0, x1, y0, y1, z0, z1, M=None, skip=""):               # 결은 가장 긴 쪽으로
        d = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)); old = getattr(s, "gz", None); s.gz = d.index(max(d)); ou = s.uo; s.uo = V((s.rng.random(), s.rng.random()))
        c = [V((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; f = {"-z": (0, 2, 3, 1), "+z": (4, 5, 7, 6), "-y": (0, 1, 5, 4), "+y": (2, 6, 7, 3), "-x": (0, 4, 6, 2), "+x": (1, 3, 7, 5)}; w = {"-z": (0, 0, -1), "+z": (0, 0, 1), "-y": (0, -1, 0), "+y": (0, 1, 0), "-x": (-1, 0, 0), "+x": (1, 0, 0)}
        def go():
            for k, q in f.items():
                if k not in skip: s.poly(key, [c[i] for i in q], w[k])
        if M is None: go()
        else:
            with s.sub(M): go()
        s.gz = old; s.uo = ou

    def beam(s, key, a, b, w, h=None, roll=0):                             # 두 점 사이 각재
        a, b = V(a), V(b); d = b - a; q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); h = h or w; s.box(key, 0, d.length, -w / 2, w / 2, -h / 2, h / 2, T_(a) @ q @ RX(roll))

    def tube(s, key, pts, r, seg=6, cap=True):                             # r = 수 또는 점마다 목록
        P = [V(p) for p in pts]; rs = r if isinstance(r, (list, tuple)) else [r] * len(P); rg = []; u = None
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            if u is None: u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized()
            else: u = (u - d * u.dot(d)).normalized()
            v = d.cross(u); rg.append([p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * rs[i] for k in range(seg)])
        for i in range(len(P) - 1):
            m = (P[i] + P[i + 1]) / 2
            for k in range(seg): q = [rg[i][k], rg[i][(k + 1) % seg], rg[i + 1][(k + 1) % seg], rg[i + 1][k]]; s.poly(key, q, sum(q, V((0, 0, 0))) / 4 - m)
        if cap: s.poly(key, rg[0], P[0] - P[1]); s.poly(key, rg[-1], P[-1] - P[-2])

    def lathe(s, key, prof, c=(0, 0, 0), seg=12, M=None, keys=None, wob=0): # prof [(반지름, z)] 아래→위
        M = T_(c) @ (M or Matrix.Identity(4))
        with s.sub(M):
            f = lambda q, t: V((math.cos(2 * math.pi * t / seg) * prof[q][0] * (1 + wob * math.sin(t * 2.7 + q * 1.3)), math.sin(2 * math.pi * t / seg) * prof[q][0] * (1 + wob * math.sin(t * 2.7 + q * 1.3)), prof[q][1]))
            for a in range(len(prof) - 1):
                k = keys[a] if keys else key; dr, dz = prof[a + 1][0] - prof[a][0], prof[a + 1][1] - prof[a][1]
                for j in range(seg):
                    q = [f(a, j), f(a, (j + 1) % seg), f(a + 1, (j + 1) % seg), f(a + 1, j)]
                    if prof[a + 1][0] < 1e-5: q = q[:3]
                    elif prof[a][0] < 1e-5: q = q[1:]
                    t = 2 * math.pi * (j + .5) / seg; s.poly(k, q, V((math.cos(t) * dz, math.sin(t) * dz, -dr)))

    def slab(s, key, x0, x1, y0, y1, z0, z1, M=None, ch=.12, chip=.5, step=2.2, brk=None, skip="", taper=None):
        """모서리가 깨지고 닳은 콘크리트·돌 덩어리. brk = {"+x": 깊이} 그쪽 끝이 들쭉날쭉 부러짐. taper(p) → p 로 모양 바꿈"""
        o3 = V((s.rng.random() * 50, s.rng.random() * 50, s.rng.random() * 50)); lo, hi = V((x0, y0, z0)), V((x1, y1, z1)); G = []
        for a in range(3):
            L = hi[a] - lo[a]; e = min(ch * 2.2, L * .3); n = max(1, round((L - 2 * e) / (min(step, 1.0) if brk and key in ("Brick", "Block", "BrickT") and "xyz"[a] not in "".join(brk) and L > 1.5 else step))); G.append([lo[a], lo[a] + e] + [lo[a] + e + (L - 2 * e) * i / n for i in range(1, n)] + [hi[a] - e, hi[a]])
        def pos(i, j, k):
            I = (i, j, k); p = V((G[0][i], G[1][j], G[2][k])); q = p.copy(); edge = [0 if I[a] == 0 else 1 if I[a] == len(G[a]) - 1 else None for a in range(3)]; near = [0 if I[a] == 1 else 1 if I[a] == len(G[a]) - 2 else None for a in range(3)]
            n1 = MN.noise(p * .55 + o3); n2 = MN.noise(p * 1.7 + o3 * 2); big = max(0, n1 * .8 + n2 * .5 - .18) * chip * 2.4; ne = sum(e is not None for e in edge)
            if ne >= 2:
                for a in range(3):
                    if edge[a] is not None: m = min(hi[a] - lo[a], 6) * .32; q[a] += (1 if edge[a] == 0 else -1) * min(m, ch * (.8 + n2 * .7) + big)
            elif ne == 1 and any(x is not None for x in near):
                a = next(i for i in range(3) if edge[i] is not None); q[a] += (1 if edge[a] == 0 else -1) * min((hi[a] - lo[a]) * .2, big * .35)
            for kf, dep in (brk or {}).items():
                a = "xyz".index(kf[1]); e = 1 if kf[0] == "+" else 0; L = hi[a] - lo[a]; w = p.copy(); w[a] = 0      # 자르는 자리는 그 줄에서 하나 → 접히거나 속이 비지 않음
                th = min((b for b in range(3) if b != a), key=lambda b: hi[b] - lo[b]); w[th] *= .35; d = min(L * .94, dep * max(0, .55 + MN.noise(w * .21 + o3 * 3) * 1.5 + MN.noise(w * .9 + o3 * 5) * .45))
                if key in ("Brick", "Block", "BrickT"): d = round(d / .75) * .75 + .1 * MN.noise(w * 1.7 + o3 * 2)                                         # 벽돌 단으로 층지게
                q[a] = min(q[a], hi[a] - d) if e else max(q[a], lo[a] + d)
            return taper(q) if taper else q
        F = {"-x": (0, 0, (-1, 0, 0)), "+x": (0, 1, (1, 0, 0)), "-y": (1, 0, (0, -1, 0)), "+y": (1, 1, (0, 1, 0)), "-z": (2, 0, (0, 0, -1)), "+z": (2, 1, (0, 0, 1))}
        def go():
            for k, (a, e, n) in F.items():
                if k in skip: continue
                b, c = [i for i in range(3) if i != a]; f = len(G[a]) - 1 if e else 0
                for i in range(len(G[b]) - 1):
                    for j in range(len(G[c]) - 1):
                        I = []
                        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): t = [0, 0, 0]; t[a] = f; t[b] = i + di; t[c] = j + dj; I.append(pos(*t))
                        s.poly(key, I, n)
        if M is None: go()
        else:
            with s.sub(M): go()

    def rock(s, key, r, M=None, sub=2, seed=None, cuts=8, rough=.22, bury=.25):   # 떨어진 바위 (평평하게 깨진 면 + 거친 결)
        R = random.Random(seed if seed is not None else s.rng.random()); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); o = V((R.random() * 40, R.random() * 40, R.random() * 40)); pl = []
        for _ in range(cuts): d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8))).normalized(); pl.append((d, R.uniform(.55, .88)))
        r = V(r) if not isinstance(r, (int, float)) else V((r, r, r))
        def go():
            for v in bm.verts:
                p = v.co.copy()
                for d, t in pl:
                    k = p.dot(d)
                    if k > t: p -= d * (k - t) * .94
                p *= 1 + rough * MN.noise(p * 1.6 + o) + rough * .45 * MN.noise(p * 4.1 + o); v.co = V((p.x * r.x, p.y * r.y, max(p.z, -bury) * r.z))
            for f in bm.faces: s.poly(key, [v.co for v in f.verts], f.normal if f.normal.length else f.calc_center_median())
        bm.normal_update()
        if M is None: go()
        else:
            with s.sub(M): go()
        bm.free()

    def tree(s, h=22, r=.9, seed=1, lean=6, snap=None, twigs=True):        # 마른 가로수: 줄기 + 가지 3단. snap = 부러진 높이 비율
        R = random.Random(seed); stop = snap or 1
        def limb(p, d, L, r0, dep):
            n = 5 if dep == 0 else 4 if dep == 1 else 3; pts, rs = [p.copy()], [r0]; dd = d.normalized()
            for i in range(n):
                dd = (dd + V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .6))) * (.09 + dep * .10) + V((0, 0, .05 if dep else 0))).normalized(); p = p + dd * L / n; pts.append(p.copy()); rs.append(r0 * (1 - .62 * (i + 1) / n) if dep < 2 else r0 * (1 - .8 * (i + 1) / n))
                if dep == 0 and stop < 1 and (i + 1) / n >= stop: break
            s.tube("Bark" if dep < 2 else "Twig", pts, rs, seg=(9, 5, 3)[dep], cap=dep < 1)
            if dep == 0:
                for a in range(5): t = 2 * math.pi * a / 5 + R.random(); s.tube("Bark", [V((math.cos(t) * r0 * .3, math.sin(t) * r0 * .3, 1.3)), V((math.cos(t) * r0 * 1.1, math.sin(t) * r0 * 1.1, .35)), V((math.cos(t) * r0 * 2.0, math.sin(t) * r0 * 2.0, -.35))], [r0 * .55, r0 * .45, r0 * .2], seg=5, cap=False)
            if dep >= 2 or (dep == 1 and not twigs): return
            for i in range((6 if stop == 1 else 3) if dep == 0 else 4):
                q = R.uniform(.45, .98) if dep == 0 else R.uniform(.35, 1); f = q * (len(pts) - 1); j = min(int(f), len(pts) - 2); b = pts[j].lerp(pts[j + 1], f - j); a = R.uniform(0, 6.28) if dep else i * 2.4 + R.uniform(-.4, .4); out = V((math.cos(a), math.sin(a), 0)); axis = (pts[j + 1] - pts[j]).normalized()
                limb(b, (axis * R.uniform(.35, .8) + out * R.uniform(.6, 1)), L * (R.uniform(.38, .55) if dep == 0 else R.uniform(.4, .6)), rs[j] * R.uniform(.38, .55), dep + 1)
        s.gz = 2; limb(V((0, 0, -.3)), V((math.sin(rad(lean)), 0, 1)), h, r, 0); s.gz = None

    # ---- 여러 구역이 같이 쓰는 것 ----
    def cloth(s, key, f, n, m, skip=None, back=None, off=.05, uv=None):              # 천·우그러진 판: f(u, v) 0~1 → 점. skip(i, j) 참이면 찢긴 칸. 앞뒤 두 겹
        H = {(i, j) for i in range(n) for j in range(m) if skip and skip(i, j)}; R = random.Random(len(H) * 7 + n); G = []
        for j in range(m + 1):                                              # 찢긴 가장자리 꼭짓점은 흔들어서 네모 칸 티를 없앰
            row = []
            for i in range(n + 1): c = [(i - a, j - b) in H for a in (0, 1) for b in (0, 1) if 0 <= i - a < n and 0 <= j - b < m]; k = .34 if any(c) and not all(c) else 0; row.append(V(f(min(1, max(0, (i + R.uniform(-k, k)) / n)), min(1, max(0, (j + R.uniform(-k, k)) / m)))))
            G.append(row)
        for j in range(m):
            for i in range(n):
                P = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; I = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if (i, j) in H:                                             # 구멍 칸: 이웃 천과 닿은 모서리에 세모 조각을 남김
                    nb = [(i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)]; ok = [0 <= a < n and 0 <= b < m and (a, b) not in H for a, b in nb]; t = [q for q in range(4) if ok[q] and ok[q - 1]]
                    if not t or R.random() < .15: continue
                    q = R.choice(t); P = [P[q - 1], P[q], P[(q + 1) % 4]]; I = [I[q - 1], I[q], I[(q + 1) % 4]]
                N = (P[1] - P[0]).cross(P[2] - P[1]) if len(P) == 3 else (P[2] - P[0]).cross(P[3] - P[1])
                if N.length < 1e-6: continue
                N.normalize(); w = [uv(i, j, a, b) for a, b in I] if uv else [((p.x + p.y * .3) / 6, (p.z + p.y * .8) / 6) for p in P]; s.poly(key, P, N, w if key in SKIN else None); s.poly(back or key, [p - N * off for p in P], -N, w if (back or key) in SKIN else None)

    def prism(s, key, prof, x0, x1, sides=True):                           # 옆모습 [(y, z)…] (바깥이 왼쪽이 되게 돌지 않아도 됨) 을 x 로 뽑음
        c = sum((V((0, *p)) for p in prof), V((0, 0, 0))) / len(prof); n = len(prof)
        for i in range(n): a, b = prof[i], prof[(i + 1) % n]; m = V((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) - c; d = V((0, b[1] - a[1], -(b[0] - a[0]))); s.poly(key, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], d if d.dot(m) > 0 else -d)
        if sides:
            for x, w in ((x0, -1), (x1, 1)): s.poly(key, [(x, *p) for p in prof], (w, 0, 0))

    def wheel(s, c, r=1.9, w=1.0, flat=.25, key="Rust"):                    # 옆으로 선 바퀴 (축 = x)
        with s.sub(T_(c) @ RY(90)): s.lathe("Rubber", [(r * .58, -w / 2), (r * .94, -w / 2), (r, -w * .3), (r, w * .3), (r * .94, w / 2), (r * .58, w / 2)], seg=14); s.lathe(key, [(0, -w * .30), (r * .6, -w * .34)], seg=10); s.lathe(key, [(r * .6, w * .34), (r * .25, w * .22), (0, w * .30)], seg=10)

    def fence_wall(s, key, a, b, h=8, L=14, state=None, seed=0, pier=True, t=.42, cap="Conc", first=True):   # 담장: (X,Z) a→b. state = {칸: "low"|"gap"|"lean"}
        R = random.Random(seed); A, D = V(a), V(b) - V(a); n = max(1, round(D.length / L)); l = D.length / n; yaw = math.degrees(math.atan2(-D.y, D.x)); state = state or {}
        for i in range(n + 1):
            p = A + D * i / n
            if pier and (i or first) and not ((i - 1 in state and state[i - 1] in ("open",)) and (i in state and state[i] == "open")): s.at(p.x, p.y, yaw); s.slab(key, -.85, .85, -.85, .85, -.4, h + .5, ch=.07, chip=.3, step=2.8, skip="-z"); s.slab(cap, -1.05, 1.05, -1.05, 1.05, h + .5, h + .95, ch=.08, chip=.3, step=3); s.col(-.9, .9, -.9, .9, -.4, h + .9)
            if i == n: break
            q = A + D * (i + .5) / n; st = state.get(i); s.at(q.x, q.y, yaw); w = l / 2 - .8
            if st == "open": continue
            s.tag = "담장"; s.foot(w, .5, h=h)
            if st == "gap":
                s.slab(key, w - 2.6, w, -t, t, -.4, h * .7, ch=.07, chip=.5, step=2, brk={"-x": 1.6}, skip="-z"); s.slab(key, -w, -w + 2.2, -t, t, -.4, h * .5, ch=.07, chip=.5, step=2, brk={"+x": 1.4}, skip="-z"); s.col(w - 2, w, -t, t, 0, h * .7); s.col(-w, -w + 1.6, -t, t, 0, h * .5)
                s.rubble(q.x, q.y, 13, 6, key, (.3, 1.2), seed * 7 + i, mix=None)
            elif st == "low": s.slab(key, -w, w, -t, t, -.4, h, ch=.07, chip=.5, step=2, brk={"+z": h * .75}, skip="-z"); s.col(-w, w, -t, t, 0, h * .5); s.rubble(q.x, q.y, 8, 5, key, (.25, .9), seed * 7 + i, mix=None)
            elif st == "lean":
                with s.sub(RX(R.choice((-1, 1)) * 13)): s.slab(key, -w, w, -t, t, -.6, h, ch=.07, chip=.5, step=2.8, skip="-z"); s.col(-w, w, -t, t, 0, h)
            else: s.slab(key, -w, w, -t, t, -.4, h, ch=.07, chip=.4, step=3, skip="-z"); s.box(cap, -w, w, -t - .16, t + .16, h, h + .3); s.col(-w, w, -t, t, 0, h + .3)

    def island(s, X, Z, hx, hz, top, tree=None, seed=0, yaw=0, tufts=4):       # 연석 두른 낮은 화단
        R = random.Random(seed); s.at(X, Z, yaw, y=top - .2); s.tag = "화단 섬"; s.foot(hx, hz, h=3); q = .7
        for a in (-1, 1): s.slab("Conc", -hx, hx, a * hz - (q if a > 0 else 0), a * hz + (0 if a > 0 else q), 0, 1.0, ch=.08, chip=.45, step=2.6, skip="-z"); s.slab("Conc", a * hx - (q if a > 0 else 0), a * hx + (0 if a > 0 else q), -hz + q, hz - q, 0, 1.0, ch=.08, chip=.45, step=2.6, skip="-z-y+y")
        n, m = max(2, int(hx / 1.4)), max(2, int(hz / 1.6)); f = lambda i, j: V((-hx + q + (2 * hx - 2 * q) * i / n, -hz + q + (2 * hz - 2 * q) * j / m, .75 + .45 * MN.noise(V((i * .7, j * .6, seed))) + .3 * math.sin(math.pi * i / n)))
        for i in range(n):
            for j in range(m): s.poly("Soil", [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], (0, 0, 1))
        s.col(-hx, hx, -hz, hz, 0, 1.0); c, k = math.cos(rad(yaw)), math.sin(rad(yaw)); W = lambda a, b: (X + a * c + b * k, Z - a * k + b * c)
        if tree: p = W(tree[0], tree[1]); s.at(*p, R.uniform(0, 360), y=top + .5); s.tree(h=tree[2], r=tree[2] * .036, seed=seed, lean=R.uniform(3, 9), snap=tree[3] if len(tree) > 3 else None); s.col(-.9, .9, -.9, .9, 0, 12)
        for _ in range(tufts): p = W(R.uniform(-hx + 1.2, hx - 1.2), R.uniform(-hz + 1.2, hz - 1.2)); s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A")), p[0], p[1], R.randrange(360), y=top + .55, scale=R.uniform(1.1, 1.6))

    def cab(s, key="White"):                                               # 트럭 앞머리 (로컬 −y 앞, y −15~−4.7)
        s.prism(key, [(-15, 2.4), (-15, 6.4), (-14.6, 7.1), (-11.4, 7.9), (-9.6, 12.3), (-8.9, 12.8), (-4.7, 12.8), (-4.7, 2.4)], -4.1, 4.1); s.col(-4.1, 4.1, -15, -4.7, 2, 7.6); s.col(-4.1, 4.1, -10.4, -4.7, 7.6, 12.8)
        d = V((0, -4.4, -1.8)).normalized() * .05; s.poly("Dark", [V(p) + d for p in ((-3.6, -11.2, 8.4), (3.6, -11.2, 8.4), (3.4, -9.85, 11.7), (-3.4, -9.85, 11.7))], (0, -1, .4))
        for a in (-1, 1): s.poly("Dark", [(a * 4.16, -10.7, 8.1), (a * 4.16, -6.2, 8.1), (a * 4.16, -6.2, 11.8), (a * 4.16, -9.2, 11.8)], (a, 0, 0)); s.box("Rust", a * 4.1 - .05, a * 4.1 + .05, -9.5, -5.6, 3.0, 4.1); s.box("Seat", a * 2.9 - .6, a * 2.9 + .6, -15.1, -14.9, 4.9, 6.0); s.box("Metal", a * 4.6 - .3, a * 4.6 + .3, -10.6, -10.3, 8.2, 10.6); s.wheel((a * 3.7, -11, 1.75), 1.85, 1.1)
        s.box("Dark", -2.1, 2.1, -15.09, -14.95, 3.9, 6.1); s.box("Metal", -4.3, 4.3, -15.7, -14.9, 2.0, 3.1, RZ(2))

    def stain(s, key, X, Z, r, y, seed=0, k=1.0):                           # 바닥에 번진 그을음·기름 (들쭉날쭉한 판)
        R = random.Random(seed); s.at(X, Z, R.uniform(0, 360), y=y); n = 22; P = []
        for i in range(n): a = 2 * math.pi * i / n; q = r * (.72 + .5 * MN.noise(V((math.cos(a) * 1.4, math.sin(a) * 1.4, seed * 3.1))) + .16 * R.random()); P.append(V((q * math.cos(a) * k, q * math.sin(a), 0)))
        for i in range(n): a, b = P[i], P[(i + 1) % n]; s.poly(key, [V((0, 0, 0)), a, b], (0, 0, 1))

    def lamp(s, X, Z, yaw, y=None, h=23, lean=0, fallen=False, arm=3.2):    # 주차장 가로등 (머리 둘)
        s.at(X, Z, yaw, y=y); s.tag = "주차장 등"; s.foot(1.3, 1.3, h=h); s.slab("Conc", -1.2, 1.2, -1.2, 1.2, -.3, 1.9, ch=.08, chip=.4, step=3, skip="-z"); s.col(-1.2, 1.2, -1.2, 1.2, 0, 1.9); T = RY(lean)
        if fallen: s.rebar(-.2, -.4, .4, 1.9, 2.0, 4, .1, 3); T = T_((1.6, 0, .8)) @ RY(86)
        with s.sub(T_((0, 0, 1.9)) @ T if not fallen else T):
            s.tube("Metal", [(0, 0, 0), (0, 0, h * .5), (0, 0, h)], [.36, .3, .22], seg=7); s.box("Metal", -arm, arm, -.12, .12, h - .3, h - .05)
            for a in (-1, 1): s.box("Metal", a * arm - 1.1, a * arm + 1.1, -.55, .55, h - .42, h + .08); s.box("Seat", a * arm - .9, a * arm + .9, -.4, .4, h - .52, h - .42, skip="+z")
            s.col(-.4, .4, -.4, .4, 0, h)

    def paving(s, key, x0, x1, z0, z1, cell, top, keep, sunk=.10, jit=1.2, lock=None, thick=.9, seed=3):
        """칸 격자 바닥 (가장자리 들쭉날쭉, 드문드문 꺼진 판). top(X,Z) 윗면 높이, keep(X,Z) 참이면 칸을 깜. lock(X,Z) 참인 꼭짓점은 안 흔듦"""
        R = random.Random(seed); nx, nz = round((x1 - x0) / cell), round((z1 - z0) / cell); K = [[bool(keep(x0 + (i + .5) * cell, z0 + (j + .5) * cell)) for i in range(nx)] for j in range(nz)]; g = lambda i, j: 0 <= i < nx and 0 <= j < nz and K[j][i]
        nd = {}
        for j in range(nz + 1):
            for i in range(nx + 1):
                n = sum(g(i - a, j - b) for a in (0, 1) for b in (0, 1)); X, Z = x0 + i * cell, z0 + j * cell
                if 0 < n < 4 and not (lock and lock(X, Z)): X += R.uniform(-jit, jit); Z += R.uniform(-jit, jit)
                nd[i, j] = (X, Z)
        H = {}
        for j in range(nz):
            for i in range(nx):
                if not K[j][i]: continue
                edge = not (g(i - 1, j) and g(i + 1, j) and g(i, j - 1) and g(i, j + 1)); d = [0, 0, 0, 0]
                if R.random() < sunk * (2.2 if edge else 1): a, b, c = R.uniform(-.32, -.06), R.uniform(-.13, .13), R.uniform(-.13, .13); d = [a - b - c, a + b - c, a + b + c, a - b + c]
                H[i, j] = [top(*nd[q]) + e for q, e in zip(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)), d)]
        for (i, j), h in H.items():
            q = [nd[i, j], nd[i + 1, j], nd[i + 1, j + 1], nd[i, j + 1]]; cx, cz = x0 + (i + .5) * cell, z0 + (j + .5) * cell; s.at(cx, cz, 0, y=0); L = lambda p, y: V((-(p[0] - cx), p[1] - cz, y))
            P = [L(p, y) for p, y in zip(q, h)]; s.poly(key, P, (0, 0, 1))
            for a, (di, dj, m0, m1) in enumerate(((0, -1, 3, 2), (1, 0, 0, 3), (0, 1, 1, 0), (-1, 0, 2, 1))):
                b = (a + 1) % 4; o = H.get((i + di, j + dj)); lo = (o[m0], o[m1]) if o else (h[a] - thick, h[b] - thick)
                if h[a] - lo[0] > .02 or h[b] - lo[1] > .02: s.poly(key, [P[a], P[b], L(q[b], min(lo[1], h[b])), L(q[a], min(lo[0], h[a]))], V(((0, -1, 0), (-1, 0, 0), (0, 1, 0), (1, 0, 0))[a]))
        used = set()                                                       # 충돌: 줄마다 이어진 칸 → 아래로 같은 폭이면 합침
        for j in range(nz):
            for i in range(nx):
                if not K[j][i] or (i, j) in used: continue
                e = i
                while e + 1 < nx and K[j][e + 1] and (e + 1, j) not in used and e - i < 24: e += 1
                f = j
                while f + 1 < nz and all(K[f + 1][q] and (q, f + 1) not in used for q in range(i, e + 1)) and (f - j) * cell < 24: f += 1
                for a in range(i, e + 1):
                    for b in range(j, f + 1): used.add((a, b))
                X, Z = x0 + (i + e + 1) / 2 * cell, z0 + (j + f + 1) / 2 * cell; s.at(X, Z, 0, y=top(X, Z)); w, l = (e - i + 1) * cell / 2, (f - j + 1) * cell / 2; s.col(-w, w, -l, l, -1.2, 0); s.under.append([X - w, X + w, Z - l, Z + l])
        def flat(X, Z): h = H.get((int((X - x0) // cell), int((Z - z0) // cell))); return bool(h) and max(h) - min(h) < .02 and abs(h[0] - top(X, Z)) < .03
        return flat

    def rebar(s, x, y0, y1, z0, z1, n, L, seed=0, key="Rust"):               # 부러진 면에서 튀어나온 철근 (+x 쪽)
        R = random.Random(seed)
        for i in range(n): y, z = R.uniform(y0, y1), R.uniform(z0, z1); l = L * R.uniform(.4, 1); s.tube(key, [(x - .5, y, z), (x + l * .5, y + R.uniform(-.2, .2), z + R.uniform(-.1, .1)), (x + l, y + R.uniform(-.7, .7), z + R.uniform(-.7, .2))], .06, seg=4)

    def rubble(s, X, Z, n, spread, key="Conc", size=(.3, 1.3), seed=0, mix=("ConcD",)):   # 부스러기 무더기 (가운데로 몰림)
        R = random.Random(seed)
        for i in range(n):
            a, r = R.uniform(0, 6.28), abs(R.gauss(0, .5)) * spread; q = R.uniform(*size) * (1.25 - .5 * min(1, r / spread)); x, z = X + r * math.cos(a), Z + r * math.sin(a); s.at(x, z, R.uniform(0, 360), tilt=RX(R.uniform(-35, 35)) @ RY(R.uniform(-35, 35))); s.rock(key if R.random() < .7 or not mix else R.choice(mix), (q, q * R.uniform(.5, .9), q * R.uniform(.35, .7)), sub=1, seed=i + seed * 100, bury=.6, cuts=6)

    def chunks(s, X, Z, n, spread, key="Conc", size=(1.2, 3.6), seed=0, hf=None):   # 각진 콘크리트 토막 더미 (판 조각). hf(dx, dz) = 쌓인 높이
        R = random.Random(seed)
        for i in range(n):
            a, r = R.uniform(0, 6.28), math.sqrt(R.random()) * spread; x, z = r * math.cos(a), r * math.sin(a); w, d, t = R.uniform(*size), R.uniform(*size) * .7, R.uniform(.45, .9); s.at(X + x, Z + z, R.uniform(0, 360), up=(hf(x, z) if hf else 0) + R.uniform(-.1, .5), tilt=RX(R.gauss(0, 24)) @ RY(R.gauss(0, 24)))
            s.slab(key if isinstance(key, str) else R.choice(key), -w / 2, w / 2, -d / 2, d / 2, -t / 2, t / 2, ch=.06, chip=.35, step=1.6, brk={R.choice(("+x", "-x")): w * .3, R.choice(("+y", "-y")): d * .3})
            if R.random() < .3: s.rebar(w / 2 - .3, -d * .3, d * .3, -.1, .1, 2, 1.7, seed + i)

    def candles(s, X, Z, n, spread, seed=0, y=None, big=1):
        R = random.Random(seed)
        for i in range(n):
            x, z = X + R.gauss(0, spread[0]), Z + R.gauss(0, spread[1]); s.at(x, z, 0, y=y); h, r = R.uniform(.25, 1.1) * big, R.uniform(.11, .2) * big
            s.lathe("Wax", [(r * 1.5, 0), (r * 1.05, h * .16), (r, h), (r * .45, h - .07), (0, h - .05)], seg=6)

    def bloom(s, key, c, r, seed=0):                                       # 꽃 한 송이 뭉치 (울퉁불퉁한 공)
        s.lathe(key, [(0, -r * .92), (r * .78, -r * .55), (r, r * .1), (r * .72, r * .68), (0, r * .92)], c=c, seg=7, wob=.13)

    def bouquet(s, X, Z, yaw, y=None, seed=0, L=1.7, up=.0):                  # 바닥에 눕힌 꽃다발
        R = random.Random(seed); k = R.choice(("Flower", "Petal", "Petal")); s.at(X, Z, yaw, y=y, up=.26 + up, tilt=RX(84) @ RZ(R.uniform(0, 60))); r = L * .27
        s.lathe("Leaf", [(.05, -.55), (.07, 0)], seg=4); s.lathe("Paper", [(.07, 0), (r * .55, L * .55), (r * 1.15, L)], seg=7, wob=.07)
        for i in range(5): a = i * 1.257 + R.random(); q = r * (.62 if i else 0); s.bloom(k if i % 3 else ("Petal" if k == "Flower" else "Flower"), (q * math.cos(a), q * math.sin(a), L * R.uniform(.97, 1.08)), r * R.uniform(.5, .66))

    def layer(s, store, x, z, hw, hh, step=.03):                             # 벽에 겹쳐 붙는 종이: 먼저 붙은 것과 겹치면 한 겹 더 띄움 (깜빡임 막기)
        q = [l for a, b, c, d, l in store if abs(a - x) < c + hw and abs(b - z) < d + hh]; l = 1 + max(q) if q else 0; store.append((x, z, hw, hh, l)); return l * step

    def _zhits(s, only=None, gap=.02, amin=.12):                              # 같은 쪽을 보는 면이 gap 안에 겹친 쌍 [(면 i, 면 j, 자리, 거리)]
        from mathutils.bvhtree import BVHTree
        F, info = [], []
        for o in s.obs:
            vc = [v.co.copy() for v in o.data.vertices]
            for p in o.data.polygons: F.append(([vc[i] for i in p.vertices], p.normal.copy())); info.append((o.name, p.area, p.index))
        vs, ps = [], []
        for P, n in F: ps.append(tuple(range(len(vs), len(vs) + len(P)))); vs += P
        t = BVHTree.FromPolygons(vs, ps); out = []
        for i, (P, n) in enumerate(F):
            if info[i][1] < amin or (only is not None and i not in only): continue
            c = sum(P, V((0, 0, 0))) / len(P)
            if c.z + s.y0 < s.ground(-c.x + s.cx, c.y + s.cz, default=-999) - .3: continue             # 땅속
            for w in (0, .5):
                for q in ([c] if w == 0 else [c.lerp(p, .5) for p in P]):
                    for loc, nn, j, d in t.find_nearest_range(q, gap):
                        if j != i and F[j][1].dot(n) > .996 and info[j][1] > .02 and abs((loc - q).dot(n)) >= d * .7 - 1e-6 and (d > 1e-5 or not any((a - b).length < 1e-3 for a in P for b in F[j][0])): out.append((i, j, q, d))
        return out, F, info

    def zfix(s, step=.03, rounds=5):                                          # 겹친 쌍에서 작은 덩어리를 바깥으로 살짝 (0.03) 밀어 깜빡임을 없앰
        isl, area, mem, k = [], [], [], 0                                     # 면마다 덩어리 번호 (이어진 면 묶음)
        for oi, o in enumerate(s.obs):
            par = list(range(len(o.data.vertices)))
            def f(a):
                while par[a] != a: par[a] = par[par[a]]; a = par[a]
                return a
            for p in o.data.polygons:
                r = f(p.vertices[0])
                for v in p.vertices[1:]: par[f(v)] = r
            ids = {}
            for p in o.data.polygons:
                r = f(p.vertices[0])
                if r not in ids: ids[r] = len(area); area.append(0); mem.append((oi, set()))
                q = ids[r]; isl.append(q); area[q] += p.area; mem[q][1].update(p.vertices)
        only = None; moved = 0
        for rd in range(rounds):
            H, F, info = s._zhits(only); mv = {}; touch = set()
            for i, j, q, d in H:
                a, b = isl[i], isl[j]
                if a == b: continue
                w = a if area[a] < area[b] else b; L = mv.setdefault(w, []); n = F[i][1]
                if not any(n.dot(m) > .9 for m in L): L.append(n)
                touch.update((a, b))
            if not mv: break
            for w, L in mv.items():
                oi, vv = mem[w]; m = s.obs[oi].data; o3 = sum((n * step * (1 + .35 * (w % 3)) for n in L), V((0, 0, 0)))
                for v in vv: m.vertices[v].co += o3
            moved += len(mv); only = {i for i, q in enumerate(isl) if q in touch}
        for o in s.obs: o.data.update()
        print("깜빡임 고침: 덩어리", moved, "번 밀음")

    def zcheck(s):
        H, F, info = s._zhits(); hit = {}; own = {}
        for i, j, q, d in H: k = tuple(sorted((info[i][0], info[j][0]))); hit.setdefault(k, []).append((round(-q.x + s.cx, 1), round(q.z + s.y0, 1), round(q.y + s.cz, 1), round(d, 4)))
        n = sum(len(v) for v in hit.values()); print("깜빡일 자리", n, "그중 다른 재질", sum(len(v) for k, v in hit.items() if k[0].split("_")[-1] != k[1].split("_")[-1])); [print("  ", k, len(v), v[:3]) for k, v in sorted(hit.items(), key=lambda e: -len(e[1]))[:12]]; return n

    # ---- 마무리 ----
    def finish(s):
        s.col_ = bpy.data.collections.new(s.name); bpy.context.scene.collection.children.link(s.col_); s.obs = []; tot = 0
        for key in {k for _, k in s.bms}:                                   # 작은 조각(면 260개 아래)은 같은 재질의 가장 큰 메시에 합침 (드로우콜 절약)
            L = sorted((k for k in s.bms if k[1] == key), key=lambda k: -len(s.bms[k].faces)); big = s.bms[L[0]]
            for k in L[1:]:
                if len(s.bms[k].faces) > 260 or len(big.faces) > 9000: continue
                b = s.bms.pop(k); ul, vl = big.loops.layers.uv.active, b.loops.layers.uv.active; vm = {v: big.verts.new(v.co) for v in b.verts}
                for f in b.faces:
                    g = big.faces.new([vm[v] for v in f.verts])
                    for x, y in zip(g.loops, f.loops): x[ul].uv = y[vl].uv
                b.free()
        for (ch, key), b in sorted(s.bms.items()):
            bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0015); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); me = bpy.data.meshes.new("Z_%s_%s" % (ch, key)); b.to_mesh(me); b.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(28 if key in ("Rock",) else 22 if key in ("HTw",) else 38)); o = bpy.data.objects.new(me.name, me); s.col_.objects.link(o); s.obs.append(o)
            t = sum(len(p.vertices) - 2 for p in me.polygons); tot += t; s.cnt["삼각형 " + key] = s.cnt.get("삼각형 " + key, 0) + t
            if t > 19500: raise SystemExit("메시 하나가 너무 큼 %s %d" % (o.name, t))
        s.bms = {}; print("메시 %d개, 삼각형 %d, 충돌 %d, 재고 %d" % (len(s.obs), tot, len(s.cols), len(s.items))); print({k: v for k, v in sorted(s.cnt.items(), key=lambda q: -q[1])})

    def check(s, keep=(), ignore=()):                                      # 네모끼리 + 이미 있던 것(scan.json)과 겹침. keep = 비워 둘 네모 (이름, x0, x1, z0, z1)
        def R(X, Z, yaw, hx, hz): c, q = math.cos(rad(yaw)), math.sin(rad(yaw)); return [(X + a * c + b * q, Z - a * q + b * c) for a, b in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz))]
        def dep(p, q):
            best = 1e9
            for pl in (p, q):
                for i in range(4):
                    ex, ez = pl[(i + 1) % 4][0] - pl[i][0], pl[(i + 1) % 4][1] - pl[i][1]; l = math.hypot(ex, ez) or 1; nx, nz = -ez / l, ex / l; a = [v[0] * nx + v[1] * nz for v in p]; b = [v[0] * nx + v[1] * nz for v in q]; best = min(best, min(max(a), max(b)) - max(min(a), min(b)))
            return best
        A = [(n, R(X, Z, y, hx, hz), yy, yy + h) for n, X, Z, y, hx, hz, yy, h in s.rects]; bad = 0
        for i in range(len(A)):
            for j in range(i + 1, len(A)):
                d = dep(A[i][1], A[j][1])
                if d > .15 and A[i][2] < A[j][3] and A[j][2] < A[i][3] and not (A[i][0].startswith("~") or A[j][0].startswith("~")): bad += 1; print("겹침 %.1f %s × %s @%d,%d" % (d, A[i][0], A[j][0], s.rects[j][1], s.rects[j][2]))
        for e in json.load(open(EXP + "/scan.json", encoding="utf-8")).get(s.name, []):
            b = e["b"]
            if b[4] - b[1] < .7 or any(q in e["k"] for q in ("잔해띠", "/길/", "Stain", "얼룩") + tuple(ignore)): continue
            q = R((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, 0, (b[3] - b[0]) / 2, (b[5] - b[2]) / 2)
            for n, p, lo, hi in A:
                d = dep(p, q)
                if d > .3 and lo < b[4] and b[1] < hi: bad += 1; print("있던 것과 겹침 %.1f %s × %s (%d,%d)" % (d, n, e["k"][:50], (b[0] + b[3]) / 2, (b[2] + b[5]) / 2))
        for nm, x0, x1, z0, z1 in keep:
            q = R((x0 + x1) / 2, (z0 + z1) / 2, 0, (x1 - x0) / 2, (z1 - z0) / 2)
            for n, p, lo, hi in A:
                if dep(p, q) > .3: bad += 1; print("비울 곳 침범 %s × %s" % (n, nm))
        print("겹침", bad); return bad

    def plan(s, x0, x1, z0, z1, k=5, keep=()):                              # 위에서 본 그림 → exports/zones/<이름>_plan.json (그림은 plan_draw.py)
        json.dump(dict(r=[x0, x1, z0, z1], rects=s.rects, items=s.items, keep=keep), open(EXP + "/%s_plan.json" % s.name, "w"))

    def export(s, extra=None):
        bpy.ops.object.select_all(action='DESELECT')
        for o in s.obs: o.select_set(True)
        bpy.context.view_layer.objects.active = s.obs[0]
        bpy.ops.export_scene.fbx(filepath=EXP + "/Zone_%s.fbx" % s.name, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
        ms = []
        for o in s.obs: c = [(min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2 for i in range(3)]; _, ch, key = o.name.split("_"); ms.append([o.name, ch, key, [round(-c[0] + s.cx, 4), round(c[2] + s.y0, 4), round(c[1] + s.cz, 4)]])
        json.dump(dict(name=s.name, meshes=ms, cols=s.cols, items=s.items, skin=SKIN, mat=MAT, noshadow=sorted(NOSHADOW), extra=extra or {}, under=s.under), open(EXP + "/%s_info.json" % s.name, "w"), ensure_ascii=False); print("내보냄", len(ms))

    def preview(s, cams, which="", samples=10, res=(930, 480), ctx=()):    # cams = {글자: ((X,Y,Z) 카메라, (X,Y,Z) 보는 곳, 렌즈)}, ctx = 회색 상자 (x0,x1,y0,y1,z0,z1)
        TD = {"Warehouse": "warehouse", "Shelter": "shelter", "Memorial": "memorial", "ZoneSign": "zones"}; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; B = lambda p: V((-(p[0] - s.cx), p[2] - s.cz, p[1] - s.y0)); mats = {}
        for key in {o.name.split("_")[2] for o in s.obs}:
            m = mats[key] = bpy.data.materials.new("PV" + key); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Roughness"].default_value = .88
            if key in SKIN and SKIN[key][0] != "#":
                g, cn, nn, rn, mn, tone, _ = SKIN[key]; p = ROOT + "/exports/textures/%s/%s_Color.png" % (TD[g], cn); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*[(c / 255) ** 2.2 for c in tone], 1); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
            else:
                n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .35; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = .68; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .6; mr.inputs[4].default_value = 1.25; nt.links.new(n1.outputs[0], mr.inputs[0])
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*PV[key], 1); nt.links.new(mr.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
        for o in s.obs: o.data.materials.clear(); o.data.materials.append(mats[o.name.split("_")[2]])
        g = s.grid; vs, fs = [], []; nx, nz = len(g["t"][0]), len(g["t"])
        for j in range(nz):
            for i in range(nx): X, Z = g["x0"] + i * 4, g["z0"] + j * 4; t, f = g["t"][j][i], g["f"][j][i]; vs.append(B((X, max(v for v in (t, f, s.y0 - 9) if v is not None), Z)))
        for j in range(nz - 1):
            for i in range(nx - 1): a = j * nx + i; fs.append((a, a + 1, a + nx + 1, a + nx))
        me = bpy.data.meshes.new("G"); me.from_pydata(vs, [], fs); go = bpy.data.objects.new("G", me); sc.collection.objects.link(go); gm = bpy.data.materials.new("GM"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.16, .125, .085, 1); me.materials.append(gm)
        for x0, x1, y0, y1, z0, z1 in ctx: bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; q.location = B(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); q.scale = (x1 - x0, z1 - z0, y1 - y0)
        for ch, src, name, X, Y, Z, yaw, roll, sc_ in s.items: bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; q.location = B((X, Y + 1.2, Z)); q.scale = (2, 2, 2.4)
        sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 4; sun.data.angle = .03; sun.rotation_euler = (rad(46), 0, rad(215)); w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.55, .62, .70, 1); bg.inputs[1].default_value = .75; cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.clip_end = 3000; sc.collection.objects.link(cam); sc.camera = cam
        for k, (p, t, ln) in cams.items():
            if which and k not in which: continue
            cam.location = B(p); cam.rotation_euler = (B(t) - B(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = ln; sc.render.filepath = EXP + "/prev_%s_%s.png" % (s.name, k); bpy.ops.render.render(write_still=True); print("그림", k, flush=True)


def args(): return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


for _o in list(bpy.data.objects): bpy.data.objects.remove(_o, do_unlink=True)
