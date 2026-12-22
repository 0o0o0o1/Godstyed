# 군 대피소 소품 묶음 Kit18 (2026-12-22, docs/zones/Town2_외관기획.md 1번)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/shelter_kit_build.py -- build [bake] [export] [prev [글자…]]
#   bake = 천막 천 한 장 (textures/shelter/tent_*.png, 세 천막이 같은 UV), export = exports/ShelterKit.fbx + shelter_kit_info.json (메시 가운데 + 충돌 상자), 전단 그림은 shelter_kit_posters.py
# 좌표: Blender x·y 땅, z 위, 원점 = 바닥 가운데 → Studio 로컬 (-x, z, y). 도구(Kit·S_ 등)는 crashed_heli_build.py 것을 씀.
import sys
sys.dont_write_bytecode = True
_h = open(r"D:\god\scripts\crashed_heli_build.py", encoding="utf-8").read()
exec(_h.split("# ---------------- 동체 곡선 ----------------")[0], globals())
exec("class S_:" + _h.split("class S_:")[1].split("def livery():")[0], globals())
T_, R3 = Matrix.Translation, lambda deg, ax: Matrix.Rotation(rad(deg), 4, ax)
TEX = ROOT + r"\exports\textures\shelter"; WTEX = ROOT + r"\exports\textures\warehouse"; os.makedirs(TEX, exist_ok=True)
# 재질: (묶음, 이름표 Color/Normal/Roughness/Metalness, 톤, UV 한 타일 스터드) 또는 단색
SKIN = {"Tent": ("Shelter", "tent", "tent", "tent", None, (255, 255, 255), None), "Hesco": ("Shelter", "hesco", "hesco", "hesco", None, (255, 255, 255), None), "Poster": ("Shelter", "poster", None, None, None, (235, 230, 218), None),
        "Wood": ("Warehouse", "wood", "wood", "wood", None, (222, 214, 200), 4), "Board": ("Warehouse", "board", "wood", "wood", None, (225, 218, 205), 4),
        "Metal": ("Warehouse", "metal", "metal", "metal", "metal", (190, 190, 180), 6), "Steel": ("Warehouse", "steel", "steel", "steel", None, (255, 255, 255), 6),
        "Olive": ("Warehouse", "trucki", "chipb", "chipb", None, (128, 130, 92), 8), "White": ("Warehouse", "trucki", "chipb", "chipb", None, (225, 222, 208), 8),
        "Blue": ("Warehouse", "drum", "chip", "chip", None, (205, 215, 215), 6), "Yellow": ("Warehouse", "fork", "chip", "chip", None, (225, 215, 190), 6), "Tin": ("Warehouse", "sheetr", "sheetr", "sheetr", None, (235, 230, 225), 9)}
PLAIN = {"Rope": ("Fabric", (126, 114, 88)), "Dark": ("SmoothPlastic", (24, 24, 23)), "Rubber": ("Rubber", (34, 33, 32)), "Net": ("Fabric", (82, 86, 54)), "Netb": ("Fabric", (100, 84, 56)), "Lens": ("Glass", (196, 192, 172)), "Red": ("SmoothPlastic", (120, 40, 32))}
COLS.update({k: tuple((c / 255) ** 2.2 for c in v[1]) for k, v in PLAIN.items()})
for k in SKIN: COLS[k] = (.3, .3, .25)
PROPS, BOX = {}, {}


def prop(*boxes):                                                          # 충돌 상자 (x0,x1,y0,y1,z0,z1)
    def deco(fn): PROPS[fn.__name__] = fn; BOX[fn.__name__] = boxes; return fn
    return deco


def quad(K, key, pts, n, uvs=None):
    f = K.poly(key, pts, n)
    if f and uvs:
        uv = K.bm(key).loops.layers.uv.active; P = [V(p) for p in pts]
        for lp in f.loops: i = min(range(len(P)), key=lambda j: (P[j] - lp.vert.co).length); lp[uv].uv = uvs[i]


def lathe_z(K, key, prof, c=(0, 0, 0), seg=16, M=None):                    # prof = [(반지름, z)] 아래→위 바깥면
    M = M or T_(c); f = lambda q, t: M @ V((math.cos(2 * math.pi * t / seg) * prof[q][0], math.sin(2 * math.pi * t / seg) * prof[q][0], prof[q][1])); M3 = M.to_3x3()
    for a in range(len(prof) - 1):
        dr, dz = prof[a + 1][0] - prof[a][0], prof[a + 1][1] - prof[a][1]
        for j in range(seg):
            q = [f(a, j), f(a, j + 1), f(a + 1, j + 1), f(a + 1, j)]
            if prof[a + 1][0] == 0: q = q[:3]
            if prof[a][0] == 0: q = q[1:]
            t = 2 * math.pi * (j + .5) / seg; K.poly(key, q, M3 @ V((math.cos(t) * dz, math.sin(t) * dz, -dr)))


# ---------------- 큰 천막 (길이 34 = x, 폭 18 = y, 처마 5.6, 용마루 11.6) ----------------
TL, TW, TE, TR = 17.0, 9.0, 5.6, 11.6; SL = math.hypot(TW, TR - TE); TT = 2 * (TE + SL); AT = 46.8; FX = (-17, -5.7, 5.7, 17)
SM = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a))))


def sect(s):                                                               # 단면 길이 s → (y, z)
    d = s - TT / 2; a = abs(d); g = 1 if d >= 0 else -1
    return (g * TW * a / SL, TR - (TR - TE) * a / SL) if a <= SL else (g * TW, TE - (a - SL))


def tdef(p, mode):
    x, y, z = p; f = min(1, abs(y) / TW); wall = abs(y) > TW - .02 and z < TE + .01; nz = MN.noise_vector(V((x * .28, y * .28, z * .28)) + V((mode == "B", 4, 2)) * 3)
    bay = math.sin(math.pi * (x + 17) / 11.33) ** 2
    if wall:
        k = (TE - z) / TE; g = 1 if y > 0 else -1; y += g * (.38 * k * k + .20 * k * math.sin(x * 2.9 + 2 * math.sin(x * .7)) + .30 * k * nz.x); z += .12 * nz.z * k
    elif abs(abs(x) - TL) < .01 and z < TR - (TR - TE) * f - .05:
        x += (1 if x > 0 else -1) * (.10 + .22 * math.sin(y * 2.3 + x) * (1 - z / TR)) + .3 * nz.y
    else: z -= .62 * math.sin(math.pi * f) * (.35 + .65 * bay) + .5 * bay * (1 - f) + .14 * nz.z
    if mode == "B":
        h = 1 - .93 * SM(-3.5, 11.5, x + 2.2 * nz.x + .15 * y); w = 1 - h; n2 = MN.noise_vector(V((x * .22, y * .30, z * .35)) + V((9, 1, 4)))
        z = max(.06, z * h + w * (.55 + .9 * n2.z) * min(1, z * .8)); y = y * (1 + .10 * w) + w * 1.3 * n2.y; x += w * (1.2 * n2.x - 1.2)
        if z < TR - 1: z = max(z, min(6.2 - 1.25 * math.hypot(x - 7.6, (y - 1.5) * .9), TR) if w > .2 else 0)       # 부러진 기둥이 떠받친 자리
    return V((x, y, z))


def tent_cells(mode):
    """(점 4개 rest, uv 4개, 바깥 방향) 목록과 구멍 결정. mode None = 굽기용 온전한 천"""
    ns, nx = 36, 36; out = []; rng = random.Random({"A": 3, "B": 5, "C": 8}.get(mode, 0)); gs = [TT * i / ns for i in range(ns + 1)]
    for i, b in enumerate(gs):                                              # 꺾이는 선에 맞춤
        for e in (TE, TT / 2, TT - TE):
            if abs(b - e) < TT / ns / 2: gs[i] = e
    gx = [-TL + 2 * TL * i / nx for i in range(nx + 1)]; U = lambda x, s: ((x + TL + .3) / AT, (s + .3) / AT)

    def keep(x, s):
        if mode is None: return True
        y, z = sect(s); n = MN.noise(V((x * .16, s * .16, {"A": 1.5, "B": 7.2, "C": 3.1}[mode]))); n2 = MN.noise(V((x * .6, s * .6, 5)))
        if mode == "A": return not (s < TE and -5.7 < x < 5.7) and not (n > .43 + .12 * n2 and abs(y) < 8 and z > TE + .4)
        if mode == "B": return n < .40 + .15 * n2 or x < -12
        return n + .2 * n2 - .030 * (x + 5) + (.12 if s > TT * .6 else 0) > .20
    for i in range(nx):
        for j in range(ns):
            if keep((gx[i] + gx[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2):
                q = [(gx[i], gs[j]), (gx[i + 1], gs[j]), (gx[i + 1], gs[j + 1]), (gx[i], gs[j + 1])]; c = sect((gs[j] + gs[j + 1]) / 2)
                out.append(([V((x, *sect(s))) for x, s in q], [U(x, s) for x, s in q], V((0, c[0], c[1] - 4 if c[1] > TE else 0))))
    ny, nz = 20, 11
    for e, (g, v0) in enumerate(((1, .3), (-1, 19.0))):                    # 앞·뒤 막음 천
        for i in range(ny):
            for j in range(nz):
                ys = (-TW + 2 * TW * i / ny, -TW + 2 * TW * (i + 1) / ny); H = lambda y: TR - (TR - TE) * abs(y) / TW; ym = sum(ys) / 2; zm = H(ym) * (j + .5) / nz
                if mode and ((abs(ym) < 3.2 and zm < 7.4 and (g > 0 or mode == "C")) or (mode == "C" and MN.noise(V((ym * .3, zm * .3, 2 + e))) < (.0 if g < 0 else .3)) or (mode == "A" and g < 0 and abs(ym + 4) < 1.3 and zm < 4.6)): continue
                q = [(ys[0], j), (ys[1], j), (ys[1], j + 1), (ys[0], j + 1)]
                out.append(([V((g * TL, y, H(y) * k / nz)) for y, k in q], [((2 * TL + .9 + H(y) * k / nz) / AT, (v0 + y + TW) / AT) for y, k in q], V((g, 0, 0))))
    return out


def tent(K, rng, mode):
    cells_ = tent_cells(mode); cnt = {}
    kf = lambda p: (round(p.x, 2), round(p.y, 2), round(p.z, 2))
    if mode != "B":                                                        # 허공에 뜬 천 조각 빼기: 이어진 덩어리 가운데 큰 것만
        par = {}
        def root(k):
            while par.setdefault(k, k) != k: k = par[k]
            return k
        for P, _, _ in cells_:
            for q in P[1:]: par[root(kf(q))] = root(kf(P[0]))
        num = {}
        for P, _, _ in cells_: r = root(kf(P[0])); num[r] = num.get(r, 0) + 1
        big_ = max(num.values()); cells_ = [c for c in cells_ if num[root(kf(c[0][0]))] >= (big_ if mode == "C" else 40)]
    for P, _, _ in cells_:
        for a in range(4): e = tuple(sorted((kf(P[a]), kf(P[(a + 1) % 4])))); cnt[e] = cnt.get(e, 0) + 1
    rag = {}
    for e, c in cnt.items():
        if c == 1:
            for v in e:
                if v[2] > .3: rag[v] = V((rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.uniform(-.55, .12)))        # 찢긴 가장자리
    for P, U, n in cells_:
        pts = [tdef(p, mode) + rag.get(kf(p), V()) for p in P]; c = (pts[2] - pts[0]).cross(pts[3] - pts[1]); r = (P[2] - P[0]).cross(P[3] - P[1]); quad(K, "Tent", pts, c * (1 if r.dot(n) > 0 else -1), U)
    ok = lambda x: mode != "B" or x < -3
    small = lambda u, v: (.10 + (u % 1) * .03, .30 + (v % 1) * .03)

    def ctube(pts, r, seg=7):                                              # 말아 올린 천·묶은 문자락
        n0 = len(K.bm("Tent").faces); K.tube("Tent", pts, r, seg=seg); b = K.bm("Tent"); uv = b.loops.layers.uv.active; b.faces.ensure_lookup_table()
        for f in b.faces[n0:]:
            for lp in f.loops: lp[uv].uv = small(lp[uv].uv.x, lp[uv].uv.y)
    if mode == "A": ctube([(x, -TW - .12 - .06 * math.sin(x * 2), TE - .35 - .12 * math.sin(x * 1.3)) for x in [-5.7 + 11.4 * i / 10 for i in range(11)]], .30)
    if mode != "B":
        for g in (1, -1): ctube([(TL + .1, g * 3.35, 7.6), (TL + .25, g * 3.6, 5.6), (TL + .2, g * 3.85, 4.0), (TL + .35, g * 3.6, 2.0), (TL + .3, g * 3.5, .1)], .36)
    for x in FX:                                                           # 뼈대
        s = -.16 if x > 0 else .16; X = x + s; bend = (mode == "C" and x == 5.7)
        if ok(x):
            K.tube("Metal", [(X, 0, 0), (X, .0, TR - .75 - (.5 if abs(x) < 10 else 0))], .13, seg=7)
            for g in (1, -1):
                K.tube("Metal", [(X, g * (TW - .3), 0), (X, g * (TW - .3), TE - .28)], .10, seg=6)
                K.tube("Metal", [(X, g * (TW - .3), TE - .28), (X, g * TW * .5, (TE + TR) / 2 - (1.15 if not bend else 2.4)), (X, 0, TR - .75 - (.5 if abs(x) < 10 else 0))], .085, seg=6)
            for g in (1, -1): K.tube("Rope", [tdef(V((x, g * (TW - .02), TE + .02)), mode), V((x + rng.uniform(-.5, .5), g * 13.2, .05))], .045, seg=4); K.box("Steel", x - .07, x + .07, g * 13.2 - .07, g * 13.2 + .07, -.3, .45)
        else:
            K.tube("Metal", [(7.6, 1.5, 0), (7.6, 1.5, 5.7)] if x < 10 else [(13, -8, .3), (17.5, -2.6, .5)], .13, seg=7)
            K.tube("Metal", [(x - 2, 10.6, .2), (x + 2.6, 11.8, .15)], .10, seg=6)
    n = 2 if mode == "B" else 4
    pts = [V((x + (.16 if x < 0 else -.16), 0, TR - .75 - (.5 if abs(x) < 10 else 0))) for x in FX[:n]]
    if mode == "B": pts.append(V((1.5, .8, 6.2)))
    K.tube("Metal", pts, .10, seg=6)
    if mode == "C":
        for g in (1, -1): K.tube("Metal", [(x + (.16 if x < 0 else -.16), g * (TW - .3), TE - .28) for x in FX], .085, seg=6)


@prop((-17, -5.7, -9.3, -8.7, 0, 5.4), (5.7, 17, -9.3, -8.7, 0, 5.4), (-17, 17, 8.7, 9.3, 0, 5.4), (-17.3, -16.7, -9, 9, 0, 9), (16.7, 17.3, 3.3, 9, 0, 6.5), (16.7, 17.3, -9, -3.3, 0, 6.5))
def TentA(K, rng): tent(K, rng, "A")


@prop((-17, -3, -9.3, -8.7, 0, 5.4), (-17, -3, 8.7, 9.3, 0, 5.4), (-17.3, -16.7, -9, 9, 0, 9), (-3, 4, -9, 9, 0, 4.4), (4, 11, -6, 7, 0, 3.6), (11, 16.5, -9, 9, 0, .9))
def TentB(K, rng): tent(K, rng, "B")


@prop(*[(x - .3, x + .3, y - .3, y + .3, 0, 5.4) for x in (-16.8, -5.5, 5.5, 16.8) for y in (-8.7, 0, 8.7)])
def TentC(K, rng): tent(K, rng, "C")


# ---------------- 세우는 것 ----------------
def cross(K, key, a, b, r=.08): K.tube(key, [a, b], r, seg=5)


@prop((-.9, .9, 11.6, 13.4, 0, 14), (-.9, .9, -13.4, -11.6, 0, 14), (-.6, .6, -13, 13, 11.6, 14))
def Gate(K, rng):                                                          # 정문: 양쪽 철탑 + 간판 (한쪽 줄이 끊겨 기움)
    for g in (1, -1):
        c = g * 12.5; q = [(-.75, c - .75), (.75, c - .75), (.75, c + .75), (-.75, c + .75)]
        for x, y in q: K.box("Steel", x - .13, x + .13, y - .13, y + .13, 0, 14)
        for k in range(6):
            for j in range(4):
                a, b = q[j], q[(j + 1) % 4]; z = .4 + 2.2 * k; a, b = (a, b) if (k + j) % 2 else (b, a); cross(K, "Steel", (*a, z), (*b, z + 2.2))
        K.box("Olive", -1.3, 1.3, c - 1.3, c + 1.3, 0, .55)
    for z in (11.8, 13.7):
        for x in (-.7, .7): K.box("Steel", x - .11, x + .11, -11.74, 11.74, z, z + .22)
    for k in range(14):
        y = -11.6 + 23.2 * k / 14; y2 = y + 23.2 / 14
        for x in (-.7, .7): cross(K, "Steel", (x, y, 12.02 if k % 2 else 13.7), (x, y2, 13.7 if k % 2 else 12.02), .07)
    M = T_((1.05, .4, 10.3)) @ R3(-6.5, 'X'); w, h = 9.2, 1.45
    K.box("Olive", -.16, .02, -w, w, -h, h, M)
    for s, sg in ((.045, 1), (-.185, -1)):
        q = [M @ V((s, y, z)) for y, z in ((-w + .1, -h + .1), (w - .1, -h + .1), (w - .1, h - .1), (-w + .1, h - .1))]; uv = [(0, 1 - 928 / 1024), (1, 1 - 928 / 1024), (1, 1 - 768 / 1024), (0, 1 - 768 / 1024)]
        quad(K, "Poster", q, (sg, 0, 0), uv if sg > 0 else [uv[1], uv[0], uv[3], uv[2]])
    for y, z in ((-8, h), (8, h)): p = M @ V((-.07, y, z)); K.tube("Dark", [p, (.7, p.y, 11.85)], .06, seg=5)
    for g in (1, -1):                                                      # 투광등
        N_ = T_((1.0, g * 12.5, 14.35)) @ R3(28, 'Y') @ R3(g * -14, 'Z'); K.box("Dark", -.5, .45, -.8, .8, -.55, .55, N_); K.box("Lens", .46, .52, -.68, .68, -.43, .43, N_)
        K.tube("Steel", [(.4, g * 12.5, 13.9), (.8, g * 12.5, 14.1)], .1, seg=5)


@prop((-5, 5, -5, 5, 15, 15.8), (-5, 5, 4.7, 5, 15.8, 19), (-5, 5, -5, -4.7, 15.8, 19), (4.7, 5, -5, 5, 15.8, 19), (-5, -4.7, 1.4, 5, 15.8, 19), (-5, -4.7, -5, -1.4, 15.8, 19), (-5.4, 5.4, -5.4, 5.4, 25, 25.6),
      *[(x - .5, x + .5, y - .5, y + .5, 0, 25) for x in (-4.8, 4.8) for y in (-4.8, 4.8)])
def WatchTower(K, rng):                                                    # 감시탑: 통나무 네 다리 + 판자 난간 + 골판 지붕 (한 장 빠짐)
    leg = lambda sx, sy, z: V((sx * (5.6 - .9 * min(z, 15) / 15), sy * (5.6 - .9 * min(z, 15) / 15), z))
    for sx in (1, -1):
        for sy in (1, -1): K.tube("Wood", [leg(sx, sy, 0), leg(sx, sy, 15), V((sx * 4.7, sy * 4.7, 25))], .34, seg=8)
    for ax in (0, 1):
        for s in (1, -1):
            f = lambda t, z: (lambda p: V((p.x, p.y, p.z)) if ax == 0 else V((p.y, p.x, p.z)))(leg(t, s, z) + V((0, s * .36, 0)))
            for z0, z1 in ((1.2, 7.6), (7.9, 14.4)): K.tube("Wood", [f(1, z0), f(-1, z1)], .16, seg=6); K.tube("Wood", [f(-1, z0) + V((0, s * .3, 0) if ax == 0 else (s * .3, 0, 0)), f(1, z1) + V((0, s * .3, 0) if ax == 0 else (s * .3, 0, 0))], .16, seg=6)
    for y in (-4.4, 0, 4.4): K.box("Wood", -5.2, 5.2, y - .22, y + .22, 14.7, 15.25)
    for i in range(11):
        x = -5 + .93 * i; K.box("Board", x, x + .86, -5.2 + rng.uniform(-.2, .1), 5.2 + rng.uniform(-.1, .25), 15.26 + .002 * i, 15.45)
    for ax in (0, 1):                                                      # 난간 판자
        for s in (1, -1):
            for k in range(4):
                z = 15.75 + .82 * k; w = rng.uniform(-.05, .05); r_ = R3(rng.uniform(-1.4, 1.4), 'X' if ax else 'Y')
                if ax and s < 0:
                    for a, b in ((-4.95, -1.5), (1.5, 4.95)): K.box("Board", -5.02, -4.86, a, b, z, z + .7)
                elif not (k == 3 and s > 0 and ax == 0):
                    M = T_((0, s * 5.0, z + .35) if ax == 0 else (s * 5.0, 0, z + .35)) @ r_; e = 5.05 + w; K.box("Board", *((-e, e, -.08, .08) if ax == 0 else (-.08, .08, -e, e)), -.35, .35, M)
    for x in (-4.7, 0, 4.7): K.box("Wood", x - .16, x + .16, -5.4, 5.4, 24.6 + (4.7 - x) * .07, 24.95 + (4.7 - x) * .07)
    M = T_((0, 0, 25.32)) @ R3(4, 'Y')
    for i, (y0, y1) in enumerate(((-6, -3.0), (-3.05, .0), (.0, 3.0), (3.0, 6.0))):
        if i == 2: K.box("Tin", -6.1, .4, y0, y1, 0, .07, M @ T_((0, 0, .02)) @ R3(-3, 'X'))
        else: K.box("Tin", -6.1 + rng.uniform(-.3, .3), 6.1, y0, y1, .02 * i, .07 + .02 * i, M @ R3(rng.uniform(-1, 1), 'X'))
    for y in (-.75, .75): K.tube("Wood", [(-7.4, y, 0), (-5.3, y, 17.4)], .13, seg=6)                                         # 사다리 (뒤쪽)
    for k in range(14):
        if k != 8: z = .9 + 1.12 * k; K.tube("Wood", [(-7.4 + 2.1 * z / 17.4, -.85, z), (-7.4 + 2.1 * z / 17.4, .85, z)], .09, seg=5)
    N_ = T_((5.1, 3.6, 19.6)) @ R3(24, 'Y'); K.box("Dark", -.5, .5, -.7, .7, -.7, .7, N_); K.box("Lens", .51, .56, -.58, .58, -.58, .58, N_)


@prop((-3, 3, -1.8, 1.8, 0, 3.6), (-.5, .5, -.5, .5, 3.6, 21))
def LightTower(K, rng):                                                    # 이동식 조명탑
    K.box("Yellow", -2.6, 2.6, -1.5, 1.5, 1.1, 3.3); K.box("Dark", -2.3, -.4, -1.53, 1.53, 1.5, 2.9); K.box("Steel", -3.0, 3.6, -.18, .18, .85, 1.09); K.box("Steel", -2.8, 2.8, -1.6, 1.6, 3.31, 3.45)
    for g in (1, -1):
        for x, zz in ((2.3, 0), (-2.3, .25)): K.tube("Steel", [(x, g * 1.4, .95), (x, g * 3.0, .95)], .12, seg=5); K.tube("Steel", [(x, g * 3.0, .98), (x, g * 3.0, .1 + zz)], .1, seg=5); K.box("Steel", x - .35, x + .35, g * 3.0 - .35, g * 3.0 + .35, zz, .1 + zz)
        M = T_((0, g * 1.95, .8)); lathe_z(K, "Rubber", [(.3, -.3), (.8, -.3), (.8, .3), (.3, .3)], M=M @ R3(90, 'X'), seg=14); K.box("Metal", -.3, .3, -.28, .28, -.3, .3, M)
    for r, a, b in ((.34, 3.4, 10.5), (.25, 10.3, 16.5), (.16, 16.3, 20.6)): K.box("Metal", -r, r, -r, r, a, b)
    K.box("Metal", -.1, .1, -2.7, 2.7, 20.5, 20.72); K.tube("Dark", [(.36, .1, 3.5), (.42, .2, 8), (.3, -.1, 13), (.2, .1, 20.3)], .05, seg=4)
    for i, (y, p, yw) in enumerate(((-2.3, 32, -12), (-.8, 28, -3), (.8, 35, 5), (2.3, 74, 14))):                             # 등 넷, 하나는 꺾임
        M = T_((.25, y, 20.2 if i < 3 else 19.9)) @ R3(yw, 'Z') @ R3(p, 'Y'); K.box("Dark", -.3, .4, -.62, .62, -.5, .5, M); K.box("Lens", .41, .46, -.52, .52, -.4, .4, M)


def pin(K, M, cell, w=1.3, h=1.3, curl=.06):                               # 전단 한 장 (cell 0-7 전단, 8-11 안내문)
    c, r = cell % 4, cell // 4; u0, u1, v1, v0 = c / 4 + .006, (c + 1) / 4 - .006, 1 - r / 4 - .006, 1 - (r + 1) / 4 + .006
    rows = [(-h / 2, v0, curl), (-h / 6, v0 + (v1 - v0) / 3, .012), (h / 2, v1, .008)]
    for (z0, a0, x0), (z1, a1, x1) in zip(rows, rows[1:]): quad(K, "Poster", [M @ V(p) for p in ((x0, -w / 2, z0), (x0, w / 2, z0), (x1, w / 2, z1), (x1, -w / 2, z1))], M.to_3x3() @ V((1, 0, 0)), [(u0, a0), (u1, a0), (u1, a1), (u0, a1)])


@prop((-.5, .5, -7.2, 7.2, 0, 8.6))
def MissingBoard(K, rng):                                                  # 실종자 게시판
    for y in (-6.8, 0, 6.8): K.box("Wood", -.26, .02, y - .2, y + .2, -.4, 8.4); K.tube("Wood", [(-.2, y, 5.5), (-2.6, y, .05)], .12, seg=6)
    for i, (y0, y1) in enumerate(((-7.1, -2.4), (-2.38, 2.36), (2.38, 7.1))): K.box("Board", .021, .16, y0, y1, 1.6 + .08 * (i % 2), 7.7 + .1 * (i % 2))
    K.box("Tin", -.9, 1.3, -7.5, 7.5, 0, .08, T_((0, 0, 8.35)) @ R3(9, 'Y'))
    used = []; n = 0
    for _ in range(400):
        y, z = rng.uniform(-6.3, 6.3), rng.uniform(2.4, 7.0); s = rng.uniform(.95, 1.45)
        if all(abs(y - a) > (s + b) * .44 or abs(z - c) > (s + b) * .44 for a, c, b in used): used.append((y, z, s))
        if len(used) >= 27: break
    for i, (y, z, s) in enumerate(used): pin(K, T_((.175 + .004 * (i % 5), y, z)) @ R3(rng.uniform(-9, 9), 'X'), (i * 5 + 3) % 12 if i % 4 == 0 else (i * 3 + i // 8) % 8, s, s, rng.choice((.03, .09, .25)))
    for y in (-4.6, -3.9, 1.2, 4.1): lathe_z(K, "White", [(.13, 0), (.13, rng.uniform(.3, .8)), (0, .82)], (.95 + rng.uniform(-.2, .3), y, 0), seg=8)       # 초


@prop((-1.9, 1.9, -1.9, 1.9, 0, 8.4))
def Latrine(K, rng):
    K.box("Dark", -1.85, 1.85, -1.85, 1.85, 0, .35)
    for a, b, c, d in ((-1.8, 1.8, 1.62, 1.8), (-1.8, 1.8, -1.8, -1.62), (-1.8, -1.62, -1.61, 1.61), (1.62, 1.8, 1.2, 1.61), (1.62, 1.8, -1.61, -1.2)): K.box("Blue", a, b, c, d, .36, 7.3)
    for g in (1, -1): K.box("Blue", -1.4, 1.4, *sorted((g * 1.81, g * 1.9)), .8, 6.2)
    K.box("Blue", 1.62, 1.8, -1.19, 1.19, 6.75, 7.3); K.box("White", -1.95, 1.95, -1.95, 1.95, 7.31, 7.6); K.box("White", -1.5, 1.5, -1.5, 1.5, 7.61, 8.0); K.tube("Dark", [(-1.2, 1.2, 7.8), (-1.2, 1.2, 8.9)], .16, seg=7)
    M = T_((1.72, 1.17, 0)) @ R3(-52, 'Z'); K.box("Blue", -.07, .07, -2.32, 0, .5, 6.7, M); K.box("Dark", .071, .12, -2.1, -1.8, 3.4, 3.8, M); K.box("White", -1.6, -.5, -1.0, 1.0, .36, 2.0); K.box("Dark", -1.3, -.6, -.4, .4, 2.01, 2.07)


@prop((-3.9, 3.9, -1.9, 1.9, 0, 5.2))
def Generator(K, rng):
    K.box("Olive", -3.6, 3.6, -1.7, 1.7, 1.2, 4.9); K.box("Olive", -3.7, 3.7, -1.8, 1.8, 4.91, 5.1); K.box("Steel", -3.9, 5.0, -.2, .2, .9, 1.19); K.box("Steel", -3.7, 3.7, -1.5, 1.5, .95, 1.18)
    for g in (1, -1):
        for x in (-2.4, -.9):
            for k in range(6): K.box("Dark", x - .6, x + .6, *sorted((g * 1.701, g * 1.75)), 2.0 + .4 * k, 2.2 + .4 * k)
        K.box("Metal", 1.2, 3.2, *sorted((g * 1.701, g * 1.76)), 1.7, 4.3); lathe_z(K, "Rubber", [(.45, -.35), (1.0, -.35), (1.05, 0), (1.0, .35), (.45, .35)], M=T_((-.4, g * 2.15, 1.0)) @ R3(90, 'X'), seg=16); K.box("Metal", -.45, .45, -.33, .33, -.45, .45, T_((-.4, g * 2.15, 1.0)))
    K.tube("Steel", [(-2.8, .9, 5.0), (-2.8, .9, 6.3), (-3.3, .9, 6.7)], .2, seg=8); K.tube("Rubber", [(3.7, .5, 2.4), (4.6, .9, .9), (5.6, 1.8, .10), (7.6, 2.4, .10), (9.0, 1.2, .10), (10.6, 1.8, .10)], .10, seg=6)


@prop((-5, 5, -5, 5, 0, 3.0))
def WaterTank(K, rng):                                                     # 천 물통 + 수도꼭지 줄
    lathe_z(K, "Olive", [(4.5, 0), (5.1, .5), (5.0, 1.3), (4.2, 2.3), (2.7, 3.0), (1.4, 3.25), (.7, 3.3), (.65, 3.7), (0, 3.72)], seg=22); K.tube("Metal", [(4.7, 0, .7), (6.4, 0, .7), (6.6, 0, 2.6), (6.6, 0, 3.0)], .15, seg=7); K.tube("Metal", [(6.6, -3.2, 3.0), (6.6, 3.2, 3.0)], .14, seg=7)
    for y in (-2.8, -1.4, 1.4, 2.8): K.tube("Metal", [(6.6, y, 2.98), (7.1, y, 2.95), (7.15, y, 2.55)], .08, seg=6)
    for y in (-3.1, 3.1): K.tube("Metal", [(6.6, y, 0), (6.6, y, 3.0)], .10, seg=6)
    lathe_z(K, "Blue", [(.55, 0), (.72, 1.15), (.66, 1.16), (.5, .12), (0, .1)], (7.4, 1.5, 0), seg=12)


@prop((-2.2, 2.2, -1.2, 1.2, 0, 2))
def Jerry(K, rng):                                                         # 기름통 무더기
    def can(M, key):
        K.box(key, -.62, .62, -.3, .3, 0, 1.75, M); K.box(key, -.48, .48, -.32, .32, .3, 1.35, M); K.box(key, -.62, .1, -.2, .2, 1.751, 1.86, M)
        for y in (-.17, 0, .17): K.box(key, -.35, .5, y - .045, y + .045, 2.0, 2.1, M)
        for x in (-.32, .44): K.box(key, x - .05, x + .05, -.21, .21, 1.75, 2.0, M)
        lathe_z(K, "Dark", [(.13, 0), (.13, .22), (0, .23)], M=M @ T_((-.5, 0, 1.8)) @ R3(-30, 'Y'), seg=7)
    can(T_((-1.5, .1, 0)) @ R3(86, 'Z'), "Olive"); can(T_((-.75, -.1, 0)) @ R3(95, 'Z'), "Olive"); can(T_((.05, .05, 0)) @ R3(88, 'Z'), "Red"); can(T_((1.6, .2, .34)) @ R3(24, 'Z') @ R3(90, 'X'), "Olive")


@prop((-11, -10.5, -8, -7.5, 0, 8), (10.5, 11, -8, -7.5, 0, 8), (-11, -10.5, 7.5, 8, 0, 8), (10.5, 11, 7.5, 8, 0, 8))
def CamoNet(K, rng):                                                       # 위장막: 기둥 다섯 + 천 조각 그물
    P = {(-10.8, -7.8): 7.6, (10.8, -7.8): 8.4, (-10.8, 7.8): 8.0, (10.8, 7.8): 5.2, (0, 0): 10.0}

    def H(x, y):
        w = sum(1 / (.6 + math.hypot(x - a, y - b)) ** 2.4 for a, b in P); return sum(z / (.6 + math.hypot(x - a, y - b)) ** 2.4 for (a, b), z in P.items()) / w - 1.0 * min(1, min(math.hypot(x - a, y - b) for a, b in P) / 6)
    for (x, y), z in P.items():
        K.tube("Metal", [(x * 1.0, y, 0), (x, y, z)], .13, seg=6)
        if x: K.tube("Rope", [(x, y, z - .1), (x * 1.35, y * 1.4, .05)], .045, seg=4)
    e = [(-10.8, -7.8), (10.8, -7.8), (10.8, 7.8), (-10.8, 7.8)]
    for a, b in zip(e, e[1:] + e[:1]): K.tube("Rope", [(a[0] + (b[0] - a[0]) * t / 6, a[1] + (b[1] - a[1]) * t / 6, H(a[0] + (b[0] - a[0]) * t / 6, a[1] + (b[1] - a[1]) * t / 6)) for t in range(7)], .05, seg=4)
    for i in range(33):
        for j in range(24):
            x, y = -10.7 + 21.4 * i / 32 + rng.uniform(-.25, .25), -7.7 + 15.4 * j / 23 + rng.uniform(-.25, .25)
            if MN.noise(V((x * .22, y * .22, 1.7))) > .42: continue
            z = H(x, y); g = V((-(H(x + .2, y) - z) / .2, -(H(x, y + .2) - z) / .2, 1)).normalized(); a = rng.uniform(0, math.pi); d = V((math.cos(a), math.sin(a), 0)); d = (d - g * d.dot(g)).normalized(); s = (g.cross(d) + g * rng.uniform(-.5, .5)).normalized(); l, w = rng.uniform(.5, .85), rng.uniform(.16, .3); p = V((x, y, z)); dr = V((0, 0, -rng.uniform(0, .35)))
            K.poly("Netb" if MN.noise(V((x * .3, y * .3, 6))) > .1 else "Net", [p - d * l - s * w + dr, p + d * l - s * w * .6, p + d * l * .9 + s * w, p - d * l * .8 + s * w * .8 + dr], (0, 0, 1))


@prop((-3.1, 3.1, -1.3, 1.3, 0, 3.0))
def Table(K, rng):                                                         # 접이식 책상 + 서류·무전기
    K.box("Board", -3, 3, -1.25, 1.25, 2.75, 2.9); K.box("Metal", -3.04, 3.04, -1.29, 1.29, 2.6, 2.749)
    for x in (-2.5, 2.5):
        for g in (1, -1): K.tube("Metal", [(x, g * 1.0, 2.62), (x * .92, g * .95, 0)], .07, seg=5)
        K.tube("Metal", [(x * .95, -.98, 1.1), (x * .95, .98, 1.1)], .05, seg=5)
    U = T_((0, 0, 2.925)) @ R3(-90, 'Y')
    for x, y, c, a in ((-1.9, .3, 9, 20), (-1.2, -.4, 11, -12), (.4, .5, 2, 40), (.1, -.5, 8, -4)): pin(K, T_((x, y, 2.9)) @ R3(a, 'Z') @ R3(-90, 'Y'), c, 1.0, 1.0, .02)
    K.box("Olive", 1.2, 2.5, -.6, .4, 2.901, 3.75, None); K.box("Dark", 1.3, 2.4, .401, .45, 3.0, 3.65); K.tube("Dark", [(2.3, -.4, 3.75), (2.4, -.5, 6.2)], .035, seg=4)


@prop((-4, 4, -1.3, 1.3, 0, .32))
def Duck(K, rng):                                                          # 진흙길 깔판
    for y in (-.95, .95): K.box("Wood", -4, 4, y - .12, y + .12, 0, .16)
    for i in range(13):
        if i not in (4, 9): x = -3.85 + .62 * i; K.box("Board", -.24, .24, -1.3 + rng.uniform(-.1, .1), 1.3 + rng.uniform(-.1, .1), .161, .29, T_((x, 0, 0)) @ R3(rng.uniform(-3, 3), 'Z'))


@prop((-.3, .3, -.3, .3, 0, 7))
def SignPost(K, rng):                                                      # 갈림 표지 (등록·의무실·출입 금지)
    K.box("Wood", -.18, .18, -.18, .18, -.3, 7.2)
    for i, (z, a) in enumerate(((6.2, 8), (4.9, -14), (3.5, 21))):
        M = T_((0, 0, z)) @ R3(a, 'Z') @ R3((2, -3, 7)[i], 'X'); K.box("Board", .185, .3, -1.7, 2.1, -.52, .52, M); u0, u1 = i * 341 / 1024 + .004, (i + 1) * 341 / 1024 - .004; v0, v1 = .004, 96 / 1024 - .004
        quad(K, "Poster", [M @ V((.31, y, zz)) for y, zz in ((-1.6, -.45), (2.0, -.45), (2.0, .45), (-1.6, .45))], (1, 0, 0), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


# ---------------- 흙 방벽 (길이 12.4 = x, 폭 4 = y, 높이 약 4) — 그림은 shelter_hesco_tex.py ----------------
def hesco(K, rng, rim, fat, burst=False, dip=0.):                          # rim = 네 기둥 자리의 윗높이
    X0 = [-6.2, -2.07, 2.07, 6.2]; NX, NZ = 5, 4; off = V((rng.uniform(0, 50), rng.uniform(0, 50), 0)); lean = [rng.uniform(-.22, .22) for _ in X0]
    quads = ((0, .5),) * 4 + ((0, 0),) * 4 + ((.5, .5),)                                       # 그림 칸 왼아래 (u, v)

    def pt(a, b, t, v, sg, ax):                                              # a·b = 기둥 번호 / 앞뒤 면(ax 0) 또는 끝 면(ax 1)
        if ax == 0: x = X0[a] + (X0[b] - X0[a]) * t; h = rim[a] + (rim[b] - rim[a]) * t - dip * math.sin(math.pi * t); y = sg * 2.0 + (lean[a] * (1 - t) + lean[b] * t) * v
        else: x = X0[a]; y = -2 + 4 * t; h = rim[a]; y += lean[a] * v
        nz = MN.noise_vector(V((x * .55, y * .55, v * 2)) + off); o = fat * math.sin(math.pi * t) ** .75 * (.28 + .85 * math.sin(math.pi * min(1, .12 + .80 * (1 - v))) ** 1.2) * (1 + .7 * nz.x)
        z = h * v - (0 if v > .01 else .25) + (.10 * nz.z if 0 < v < 1 else .16 * nz.z * math.sin(math.pi * t) if v == 1 else 0)
        return V((x, y + sg * o, z)) if ax == 0 else V((x + sg * o, y, z))

    def side(a, b, sg, ax, rows=NZ, jag=None):
        qu, qv = rng.choice(quads); fl = rng.random() < .5; e = .006
        for i in range(NX):
            for j in range(rows):
                P, U = [], []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    t, v = (i + di) / NX, (j + dj) / NZ
                    if jag and j + dj == rows: v += jag[i + di]
                    P.append(pt(a, b, t, v, sg, ax)); tu = 1 - t if fl else t; U.append((qu + e + tu * (.5 - 2 * e), qv + e + v * (.5 - 2 * e)))
                quad(K, "Hesco", P, (0, sg, 0) if ax == 0 else (sg, 0, 0), U)

    tri = lambda v: abs((v + 1) % 2 - 1)                                       # 거울 반복
    def soil(pts, n=(0, 0, 1)): quad(K, "Hesco", pts, n, [(.52 + .45 * tri((p[0] + 7) / 7.3), .02 + .45 * tri((p[1] + 7) / 7.7)) for p in pts])
    for c in range(3):
        torn = burst and c == 2
        if torn: side(c, c + 1, -1, 0, 2, [1 - (.45 + 1.55 * math.sin(math.pi * (.9 * i / NX + .05))) / rim[c] + rng.uniform(.03, .13) - .5 for i in range(NX + 1)])
        else: side(c, c + 1, -1, 0)
        side(c, c + 1, 1, 0)
        n = 4; hp = rng.uniform(.0, .45); g = {}                                # 윗면 흙: 가운데가 솟거나 꺼짐
        for i in range(n + 1):
            for j in range(n + 1):
                t, w = i / n, j / n; x = X0[c] + (X0[c + 1] - X0[c]) * t; y = -2 + 4 * w; h = rim[c] + (rim[c + 1] - rim[c]) * t - dip * math.sin(math.pi * t); ed = min(math.sin(math.pi * t), math.sin(math.pi * w)); nz = MN.noise_vector(V((x * .9, y * .9, 3)) + off)
                z = h - .30 + hp * ed + .34 * nz.x * ed
                if torn: z = h - .45 - 1.55 * (1 - w) * math.sin(math.pi * min(1, t * .9 + .05)) + .3 * nz.x * ed
                ya, yb = (pt(c, c + 1, t, min(1, z / h), sg, 0).y for sg in (-1, 1)); ya = max(ya, -2.05 if torn else -9); g[i, j] = V((x, ya + .02 + (yb - ya - .04) * w, z))          # 가장자리는 천 안쪽에 딱 붙임
        for i in range(n):
            for j in range(n): soil([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]])
    side(0, 0, -1, 1); side(3, 3, 1, 1)
    if burst:                                                               # 쏟아진 흙더미
        n, m = 9, 6; g = {}; cx = (X0[2] + X0[3]) / 2
        for i in range(n + 1):
            for j in range(m + 1):
                a = math.pi * i / n; r = j / m; R = 3.3 + .7 * math.sin(a) + .55 * MN.noise(V((a * 1.7, 5, 0)) + off); x = cx + math.cos(a) * R * r; y = -1.95 - math.sin(a) * R * r * 1.0; nz = MN.noise(V((x * .8, y * .8, 7)) + off)
                g[i, j] = V((x, y, max(-.2, 1.95 * (.5 + .5 * math.cos(math.pi * min(1, r))) ** .85 + .45 * nz * math.sin(math.pi * r) - (.2 if j == m else 0))))
        for i in range(n):
            for j in range(m):
                q = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]; soil(q if j else [q[0], q[2], q[3]])
    for a in range(4):                                                        # 이음 자리 철사 기둥 (앞뒤), 위는 조금 휘어 나옴
        for sg in (-1, 1): p = [V((X0[a] + rng.uniform(-.03, .03), sg * 2.03 + lean[a] * v, rim[a] * v)) for v in (0, 1)] + [V((X0[a] + rng.uniform(-.12, .12), sg * 2.0 + lean[a], rim[a] + rng.uniform(.10, .42)))]; K.tube("Metal", [p[0] - V((0, 0, .2))] + p[1:], .075, seg=4)
    for sg in (-1, 1):
        for c in range(3):
            if not (burst and c == 2 and sg < 0): K.tube("Metal", [pt(c, c + 1, t, 1, sg, 0) for t in (0, .33, .67, 1)], .055, seg=3)


@prop((-6.3, 6.3, -2.1, 2.1, 0, 3.9))
def HescoA(K, rng): hesco(K, rng, (4.1, 3.95, 4.05, 3.9), .34)


@prop((-6.3, 2, -2.2, 2.2, 0, 3.7), (2, 6.3, -2.2, 2.2, 0, 2.9))
def HescoB(K, rng): hesco(K, rng, (4.0, 3.85, 3.35, 2.75), .62, dip=.3)


@prop((-6.3, 2.2, -2.1, 2.1, 0, 3.8), (2.2, 6.3, -1, 2.1, 0, 3.0), (2, 6.4, -3.4, -1, 0, 1.2))
def HescoC(K, rng): hesco(K, rng, (3.95, 4.0, 3.7, 3.35), .45, True, .12)


# ---------------- 짓기 ----------------
def build():
    col = bpy.data.collections.new("KIT"); bpy.context.scene.collection.children.link(col); info = {}
    for i, (n, fn) in enumerate(PROPS.items()):
        K = Kit("SH" + n); fn(K, random.Random(500 + i)); obs = K.finish(col)
        for o in obs:
            key = o.name.split("_")[1]; sc = SKIN.get(key, (0,) * 6 + (4,))[6]
            if sc:
                for d in o.data.uv_layers.active.data: d.uv = d.uv * (4 / sc)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=rad(70 if key == "Tent" else 40))
        lo = [min(v.co[a] for o in obs for v in o.data.vertices) for a in range(3)]; hi = [max(v.co[a] for o in obs for v in o.data.vertices) for a in range(3)]
        print("소품 %-12s 재질 %d 삼각형 %5d  %.1f×%.1f×높이 %.1f (바닥 %.2f)" % (n, len(obs), sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons), hi[0] - lo[0], hi[1] - lo[1], hi[2], lo[2]))
    return col


def bake_tent(size=1024):
    """온전한 천막 천(rest)에 얼룩·이음새를 구움 → tent_Color/Normal/Roughness"""
    me = bpy.data.meshes.new("TB"); vs, fs, us = [], [], []
    for P, U, n in tent_cells(None):
        if (P[2] - P[0]).cross(P[3] - P[1]).dot(n) < 0: P, U = P[::-1], U[::-1]
        fs.append(range(len(vs), len(vs) + 4)); vs += P; us += U
    me.from_pydata(vs, [], [list(f) for f in fs]); uv = me.uv_layers.new(name="UVMap")
    for i, u in enumerate(us): uv.data[i].uv = u
    o = bpy.data.objects.new("TB", me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bm.to_mesh(me); bm.free(); me.shade_smooth()
    m = bpy.data.materials.new("TM"); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; ln = nt.links.new
    for n in list(nd):
        if n.type != "OUTPUT_MATERIAL": nd.remove(n)
    Pc = nd.new("ShaderNodeTexCoord").outputs["Object"]; sp = nd.new("ShaderNodeSeparateXYZ"); ln(Pc, sp.inputs[0]); x, y, z = (S_(nt, q) for q in sp.outputs)

    def noise(sc, det=6, ro=.6, w=0., st=None):
        n = nd.new("ShaderNodeTexNoise"); n.noise_dimensions = '4D'; src = Pc
        for k, v in (("Scale", sc), ("Detail", det), ("Roughness", ro), ("W", w)): n.inputs[k].default_value = v
        if st: v = nd.new("ShaderNodeVectorMath"); v.operation = 'MULTIPLY'; ln(Pc, v.inputs[0]); v.inputs[1].default_value = st; src = v.outputs[0]
        ln(src, n.inputs["Vector"]); return S_(nt, n.outputs[0])

    def mix_(f, a, b):
        n = nd.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.clamp_factor = True; ln(f.o, n.inputs[0]) if isinstance(f, S_) else setattr(n.inputs[0], "default_value", f)
        for v, i in ((a, 6), (b, 7)):
            if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: ln(v, n.inputs[i])
        return n.outputs[2]
    big, mid, fine = noise(.10, 4, .55, 1), noise(.45, 7, .62, 2), noise(2.6, 8, .7, 3); roof = z.st(TE - .1, TE + .1); down = z * -1 + TR
    seam = (x.mod(4.25) - 2.125).abs().st(2.06, 2.10).max((z - TE).abs().st(.12, .06)); seamw = (x.mod(4.25) - 2.125).abs().st(1.93, 1.98); weave = noise(1, 2, .5, 4, (9, 9, 9))
    c = mix_(big.st(.4, .6), (.128, .118, .064), (.185, .165, .100)); c = mix_(((x * (1 / 4.25)).op("FLOOR") * 12.98).op("SINE").st(-1, 1) * .35, c, (.21, .19, .125)); c = mix_(roof * mid.st(.38, .7) * .6 * z.st(6, 11), c, (.31, .28, .205))
    streak = noise(1, 5, .6, 5, (1.5, .16, .16)).st(.52, .68) * down.st(.4, 3.5); c = mix_(streak * .55, c, (.062, .054, .033))                                                      # 용마루에서 흘러내린 물때
    mold = (mid * .7 + big * .6 + (z - TE).abs().st(2.2, 0) * .10).st(.70, .84); c = mix_(mold * .75, c, (.040, .040, .026)); spots = (fine * .6 + mid * .5).st(.62, .66) * mid.st(.45, .6); c = mix_(spots * .5, c, (.035, .033, .022))
    mud = ((3.0 - z) * .42 + (mid - .5) * 2.2).st(.0, .9); c = mix_(mud * .85, c, mix_(fine.st(.3, .7), (.135, .10, .06), (.225, .172, .108))); c = mix_(seamw * .22, c, (.05, .045, .028)); c = mix_(seam * .7, c, (.035, .03, .02)); c = mix_((weave - .5).st(0, .3) * .18, c, (.05, .045, .03))
    patch = None
    for px, py, w, h, s_ in ((-9.5, 4.2, 1.5, 1.1, 1), (4.5, -5.0, 1.1, 1.5, -1), (12.2, 3.0, 1.0, 1.0, 1)):                                                                            # 덧댄 천
        d = ((x - px).abs() * (1 / w)).max((y - py).abs() * (1 / h)); on = d.st(1.02, 1.0) * roof; c = mix_(on * .8, c, mix_(fine.st(.3, .7), (.20, .165, .085), (.15, .12, .065))); e = d.st(.86, .88) * d.st(.94, .92) * roof; c = mix_(e * .7, c, (.03, .027, .018)); patch = on if patch is None else patch.max(on)
    rough = mud * .05 + .86; h = seam * .5 + seamw * .3 + weave * .10 + mid * .5 + noise(.9, 3, .5, 9, (.35, 1, 1)) * .8 + patch * .35
    b = nd.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .12; ln(h.o, b.inputs["Height"]); pr = nd.new("ShaderNodeBsdfPrincipled"); ln(b.outputs[0], pr.inputs["Normal"]); o.data.materials.append(m)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.render.bake.margin = 6; out = next(n for n in nd if n.type == "OUTPUT_MATERIAL"); em = nd.new("ShaderNodeEmission"); t = nd.new("ShaderNodeTexImage"); nd.active = t
    for q in sc.objects: q.hide_render = q is not o; q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    for ch, src in (("Color", c), ("Roughness", rough.o), ("Normal", None)):
        im = bpy.data.images.new("tent_" + ch, size, size, alpha=False); im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"; t.image = im
        if src: ln(src, em.inputs[0]); ln(em.outputs[0], out.inputs[0])
        else: ln(pr.outputs[0], out.inputs[0])
        bpy.ops.object.bake(type='EMIT' if src else 'NORMAL'); im.filepath_raw = TEX + "\\tent_%s.png" % ch; im.file_format = 'PNG'; im.save()
    bpy.data.objects.remove(o, do_unlink=True); print("천막 천 구움", flush=True)


def rb(v): return [round(-v[0], 4), round(v[2], 4), round(v[1], 4)]


def export(col):
    obs = list(col.objects); bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=ROOT + r"\exports\ShelterKit.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    cen = {o.name: rb([(min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2 for i in range(3)]) for o in obs}
    cols = {n: [[*rb(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)), round(b[1] - b[0], 3), round(b[5] - b[4], 3), round(b[3] - b[2], 3)] for b in bs] for n, bs in BOX.items()}
    json.dump({"centers": cen, "cols": cols, "skin": {k: v for k, v in SKIN.items()}, "plain": PLAIN}, open(ROOT + r"\exports\shelter_kit_info.json", "w")); print("EXPORT", len(obs))


def preview(col, which):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1300, 700; mats = {}
    for k in {o.name.split("_")[1] for o in col.objects}:
        m = mats[k] = bpy.data.materials.new("PV" + k); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Roughness"].default_value = .85; bs.inputs["Base Color"].default_value = (*COLS[k], 1)
        if k in SKIN:
            g, cn, nn, rn, mn, tone, _ = SKIN[k]; dr = TEX if g == "Shelter" else WTEX
            for nm, ch, sk in ((cn, "Color", "Base Color"), (rn, "Roughness", "Roughness"), (mn, "Metalness", "Metallic"), (nn, "Normal", None)):
                p = dr + "\\%s_%s.png" % (nm, ch)
                if not nm or not os.path.exists(p): continue
                t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True); t.image.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
                if ch == "Color": mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*[(c / 255) ** 2.2 for c in tone], 1); nt.links.new(mx.outputs[2], bs.inputs[sk])
                elif sk: nt.links.new(t.outputs[0], bs.inputs[sk])
                else: q = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], q.inputs["Color"]); nt.links.new(q.outputs[0], bs.inputs["Normal"])
    at = {"TentA": (0, 0, 200), "TentB": (34, -6, 215), "TentC": (-36, -4, 150), "Gate": (0, 60, 90), "WatchTower": (24, 62, 60), "LightTower": (-22, 60, 60), "MissingBoard": (0, 112, 95), "Latrine": (12, 112, 75), "Generator": (-15, 113, 40), "WaterTank": (24, 113, 60), "Jerry": (-7, 119, 0), "CamoNet": (-34, 106, 20), "Table": (7, 120, 60), "Duck": (1, 120, 10), "SignPost": (17, 119, 95), "HescoA": (-13, 170, 4), "HescoB": (0, 170, -2), "HescoC": (13, 170.5, 3)}
    for o in col.objects:
        n = o.name.split("_")[0][2:]; x, y, a = at[n]; o.matrix_world = T_((x, y, 0)) @ R3(a, 'Z'); o.data.materials.clear(); o.data.materials.append(mats[o.name.split("_")[1]])
    bpy.ops.mesh.primitive_plane_add(size=600); g = bpy.context.object; gm = bpy.data.materials.new("G"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.23, .17, .11, 1); g.data.materials.append(gm)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 4; sun.data.angle = .03; sun.rotation_euler = (rad(48), 0, rad(35)); w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .62, .6, 1); bg.inputs[1].default_value = .75
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    for nm, p, t, lens in (("a", (2, 52, 20), (0, 0, 3), 26), ("b", (6, 103, 13), (0, 60, 9), 30), ("c", (2, 146, 11), (-2, 112, 3), 28), ("d", (14, 128, 6), (5, 113, 3.6), 30), ("e", (12, 152, 8), (8, 170, 1.2), 25)):
        if which and nm not in which: continue
        cam.location = p; cam.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.render.filepath = OUT + "\\kit_%s.png" % nm; bpy.ops.render.render(write_still=True); print("PREV", nm, flush=True)


if __name__ == "__main__":
    steps = sys.argv[sys.argv.index("--") + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    if "bake" in steps: bake_tent()
    c = build()
    if "export" in steps: export(c)
    if "prev" in steps: preview(c, [s for s in steps if len(s) == 1])
