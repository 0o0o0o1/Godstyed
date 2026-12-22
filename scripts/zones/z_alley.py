# 구역 5: 상가 뒷골목 (2026-12-23). 벽 쪽 = 쓰레기통·실외기·철제 비상계단·전봇대 골목 / 바깥쪽 = 배달 트럭이 처박힌 뒷마당 · 판자촌 · 셔터 차고 줄.
exec(open(r"D:/god/scripts/zones/zkit.py", encoding="utf-8").read())
MAT.update({"Paint": ("SmoothPlastic", "", (146, 142, 130)), "Oil": ("SmoothPlastic", "", (24, 23, 23)), "Bag": ("SmoothPlastic", "", (36, 37, 40)), "Can": ("SmoothPlastic", "", (120, 60, 48)), "CanB": ("SmoothPlastic", "", (74, 92, 104)), "Cloth": ("Fabric", "", (138, 126, 108)), "ClothB": ("Fabric", "", (86, 98, 108)), "Zinc": ("Concrete", "", (104, 104, 98)), "Pipe": ("Concrete", "", (84, 78, 70))})
PV.update({"Paint": (.42, .40, .34), "Oil": (.02, .02, .02), "Bag": (.025, .025, .03), "Can": (.2, .05, .04), "CanB": (.07, .11, .14), "Cloth": (.30, .25, .18), "ClothB": (.09, .12, .15), "Zinc": (.18, .18, .165), "Pipe": (.10, .09, .07)}); NOSHADOW.update({"Paint", "Oil", "Can", "CanB"})
s = Zone("alley", 236, -1364, .5, seed=91, chunk=172); R = s.rng; WALL = -1327; TOP = .86
DOORS = (129, 193, 257, 321)
KEEP = [("뒷문 %d" % x, x - 3.6, x + 3.6, -1344, -1328) for x in DOORS] + [("골목 길", 74, 402, -1346, -1340), ("서쪽 마당 들머리", 107, 118.5, -1404, -1392), ("판자촌 들머리", 232, 242, -1404, -1392), ("동쪽 들머리", 398, 405, -1374, -1356)]
nz = lambda X, Z, k, o: MN.noise(V((X * k, Z * k, o)))


def keep(X, Z):
    n = nz(X, Z, .05, 4.2) * 7; hole = nz(X, Z, .07, 13.7) > .36
    if hole: return False
    if Z > -1353: return 71 - n * .4 < X < 404
    return (72 < X < 168 + n and Z > -1402.5) or (288 + n < X < 404 and Z > -1402.5)


flat = s.paving("Conc", 68, 404, -1352, -1328, 8, lambda X, Z: TOP + .03 * math.sin(X * .2), keep, sunk=.05, jit=.9, thick=.8, seed=5)
flat2 = s.paving("Asph", 68, 404, -1403, -1353, 8, lambda X, Z: TOP - .06, keep, sunk=.05, jit=1.6, thick=.8, seed=8)
for X, Z, r, sd in ((150, -1343, 4.2, 1), (276, -1341, 3.4, 2), (352, -1344, 4.0, 3), (128, -1380, 5, 4), (352, -1370, 4.2, 5)): s.stain("Oil", X, Z, r, TOP + .09, sd, 1.7)
for i in range(6):                                                         # 뒷마당 주차 줄
    for k in range(5):
        x, z = 82 + i * 12, -1400 + k * 3.4
        if nz(x, z, .3, 2) < .12: s.at(x, z, 0, y=TOP + .02); s.box("Paint", -.2, .2, -1.4 * R.uniform(.6, 1), 1.4, 0, .02, skip="-z")


# ---------------- 벽에 붙은 것 (yaw 0: −y = 북쪽 = 골목 쪽) ----------------
def bags(X, Z, n, spread, seed, y=None):                                    # 쓰레기 봉지 더미
    q = random.Random(seed)
    for i in range(n):
        a, d = q.uniform(0, 6.28), spread * q.random() ** .7; r = q.uniform(.75, 1.25); up = 0 if d > spread * .45 else q.choice((0, .9)); s.at(X + d * math.cos(a), Z + d * math.sin(a), q.uniform(0, 360), y=TOP if y is None else y, up=up, tilt=RX(q.uniform(-16, 16)))
        s.lathe("Bag" if q.random() < .78 else "Seat", [(r * .55, 0), (r * 1.02, r * .28), (r * .96, r * .8), (r * .55, r * 1.25), (.13, r * 1.5), (.26, r * 1.78)], seg=8, wob=.10)


def dumpster(X, Z, yaw, key="Green", lid=(1, 0), tilt=0, seed=0):
    s.at(X, Z, yaw, y=TOP, tilt=RX(tilt) if tilt else None, up=1.4 if tilt else 0); s.tag = "쓰레기통"; s.foot(4.1, 2.6, h=6)
    s.prism(key, [(-2.0, .45), (2.2, .45), (2.4, 5.4), (-2.5, 4.3)], -3.7, 3.7, sides=True)
    for x in (-3.72, -1.25, 1.25, 3.72): s.beam(key, (x, -2.08, .6), (x, -2.58, 4.2), .22, .2); s.beam(key, (x, 2.28, .6), (x, 2.48, 5.3), .22, .2)
    s.box(key, -4.0, 4.0, -2.75, -2.45, 4.05, 4.4); s.box(key, -4.0, 4.0, 2.35, 2.62, 5.15, 5.5)
    for a in (-1, 1): s.box("Rust", a * 3.95 - .35, a * 3.95 + .35, -.6, .6, 2.6, 3.4); s.beam(key, (a * 3.8, -2.6, 4.25), (a * 3.8, 2.5, 5.4), .22, .26)
    for i, a in enumerate((-1, 1)):                                          # 뚜껑: 닫힘 0 / 젖힘 1
        x0, x1 = sorted((a * .06, a * 3.75)); M = T_((0, 2.5, 5.5)) @ RX(-112 if lid[i] else 12.5) @ T_((0, -5.1, 0)); s.box("Dark", x0, x1, 0, 5.1, 0, .16, M); s.box("Dark", x0 + .4, x1 - .4, .3, .6, .16, .34, M)
    for x in (-3, 3):
        for y in (-1.6, 1.8): s.lathe("Rubber", [(0, -.12), (.32, -.12), (.32, .12), (0, .12)], c=(x, y, .3), seg=8, M=RY(90))
    s.col(-3.8, 3.8, -2.5, 2.5, 0, 5); q = random.Random(seed)
    if any(lid):
        for k in range(4): x = q.uniform(.7, 3) * (1 if lid[1] else -1); r = q.uniform(.7, 1.0); s.lathe("Bag", [(r, 0), (r * .95, r * .5), (r * .4, r), (.2, r * 1.35)], c=(x, q.uniform(-1.4, 1.2), 4.2 + .22 * k), seg=7, wob=.1)


def ac(X, y, seed=0, fallen=None):                                          # 벽 실외기 (받침·관)
    if fallen: s.at(X, fallen[0], fallen[1], y=TOP, tilt=RX(fallen[2]), up=.9); y0 = 0
    else: s.at(X, WALL, 0, y=.5); y0 = y
    Y1 = -.3 if not fallen else 1.0; Y0 = Y1 - 2.0
    s.box("Seat", -2.1, 2.1, Y0, Y1, y0, y0 + 3.1); s.box("Metal", -2.16, 2.16, Y0 - .06, Y1, y0 + 3.02, y0 + 3.16); s.box("Rust", -2.24, 2.24, Y0 - .16, Y1, y0 - .06, y0 + .14)
    with s.sub(T_((-.45, Y0, y0 + 1.55)) @ RX(90)): s.lathe("Dark", [(1.42, .0), (1.4, .16), (1.28, .16), (1.24, .07), (0, .08)], seg=12); [s.box("Metal", *b, .11, .15, RZ(45 * k), skip="-z") for k in range(4) for b in ((.2, 1.3, -.03, .03), (-1.3, -.2, -.03, .03))]
    for k in range(5): s.box("Dark", 1.15, 1.95, Y0 - .08, Y0 - .0, y0 + .5 + k * .45, y0 + .72 + k * .45, skip="+y")
    if not fallen:
        for a in (-1.6, 1.6): s.beam("Rust", (a, 0, y0 - .1), (a, -2.3, y0 - .1), .16, .2); s.beam("Rust", (a, -2.1, y0 - .15), (a, 0, y0 - 1.9), .14)
        q = random.Random(seed); s.tube("Pipe", [(2.1, -.6, y0 + .6), (2.7, -.45, y0 + .4), (2.75, -.25, y0 - 1.5), (2.75, -.25, max(1.2, y0 - q.uniform(6, 11)))], .13, seg=5); s.col(-2.1, 2.1, Y0, 0, y0, y0 + 3.1)


def duct(X, y0, y1, w=1.3):                                                  # 주방 배기관
    s.at(X, WALL, 0, y=.5); s.box("Zinc", -w - .5, w + .5, -2.6, 0, y0, y0 + 2.6); z = y0 + 2.6; k = 0
    while z < y1: h = min(5.2, y1 - z); s.box("Zinc", -w, w, -2.1, -.3, z, z + h, skip="-z"); s.box("Zinc", -w - .12, w + .12, -2.22, -.2, z - .12, z + .14); s.box("Rust", -w - .3, w + .3, -.35, 0, z + 2.2, z + 2.5); z += h; k += 1
    with s.sub(T_((0, -1.2, y1)) @ RX(24)): s.box("Zinc", -w - .1, w + .1, -1.0, 1.0, -.4, 1.4)
    s.col(-w, w, -2.2, 0, y0, y1)


def stairs(X, flip=1, seed=0):                                              # 철제 비상계단: 2층(14.2)·3층(24.9) 발판, 아래 사다리는 끊어짐
    s.at(X, WALL, 0, y=.5); s.tag = "~비상계단"; D = 4.6; L = 15; q = random.Random(seed)
    for z, x0, x1 in ((13.6, -L, L), (24.4, -L, L)):
        for y in (-D, -.35): s.box("Rust", x0, x1, y - .14, y + .14, z - .42, z)
        for k in range(int((x1 - x0) / .85)):                                  # 발판 살 (끊긴 데 몇 개)
            x = x0 + .3 + k * .85
            if (z > 20 and -8.6 < flip * x < -1.0) or q.random() < .06: continue
            s.box("Rust", x - .24, x + .24, -D, -.3, z - .02, z + .07, skip="-y+y")
        for x in (x0 + .3, (x0 + x1) / 2, x1 - .3): s.beam("Rust", (x, -D, z - .3), (x, 0, z - 4.4), .22); s.box("Rust", x - .12, x + .12, -D, 0, z - .42, z - .1)
        s.col(x0, x1, -D, 0, z - .4, z + .05) if z < 20 else (s.col(*sorted((-L * flip, -8.6 * flip)), -D, 0, z - .4, z + .05), s.col(*sorted((-1.0 * flip, L * flip)), -D, 0, z - .4, z + .05))
        n = 10                                                               # 난간
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n; bent = q.uniform(-.5, .1) if q.random() < .3 else 0; s.beam("Rust", (x, -D, z), (x, -D + bent, z + 3.3), .12)
        for h in (1.7, 3.3): s.beam("Rust", (x0, -D, z + h), (x1, -D, z + h), .12)
        for x in (x0, x1): s.beam("Rust", (x, -D, z + 3.3), (x, 0, z + 3.3), .12); s.beam("Rust", (x, -D, z + 1.7), (x, 0, z + 1.7), .1)
        s.col(x0, x1, -D - .1, -D + .1, z, z + 3.3)
    a, b = V((flip * 3.4, 0, 13.6)), V((-flip * 8.2, 0, 24.4))                # 층 사이 계단
    for y in (-4.2, -1.7): s.beam("Rust", (a.x, y, a.z), (b.x, y, b.z), .16, .6); s.beam("Rust", (a.x, y, a.z + 3), (b.x, y, b.z + 3), .1)
    for k in range(13): p = a.lerp(b, (k + .5) / 13); s.box("Rust", p.x - .42, p.x + .42, -4.2, -1.7, p.z - .06, p.z + .06)
    with s.sub(T_((flip * 12.4, -D - .25, 14.4)) @ RY(flip * 7)):              # 끊어진 내림 사다리
        for x in (-.8, .8): s.box("Rust", x - .09, x + .09, -.09, .09, -8.4 + (1.6 if x > 0 else 0), 2.6)
        for k in range(9): s.box("Rust", -.8, .8, -.06, .06, -7 + k * 1.05, -6.88 + k * 1.05)


def door(X, awn=True, seed=0):                                               # 뒷문: 디딤판·차양·벽등·떨어진 문
    s.at(X, WALL, 0, y=.5); s.slab("Conc", -5, 5, -4.4, .6, -.3, .78, ch=.08, chip=.4, step=2.2, skip="-z"); s.col(-5, 5, -4.4, .6, -.3, .78)
    for a in (-1, 1): s.box("Rust", a * 3.95 - .28, a * 3.95 + .28, -.28, .5, .7, 10.9)
    s.box("Rust", -4.2, 4.2, -.28, .5, 10.7, 11.2)
    if awn: s.cloth("Tin", lambda u, v: (-5.6 + 11.2 * u, -5.0 * v, 13.4 - 1.5 * v - (1.7 * v * max(0, u - .55) * 2 if seed % 2 else 0) + .10 * math.sin(u * 38)), 16, 2, skip=lambda i, j: (i * 7 + seed) % 11 == 0 and j == 1, off=.1); [s.beam("Rust", (a, 0, 11.6), (a, -4.4, 12.0), .16) for a in (-4.8, 0, 4.8)]
    s.box("Dark", 5.0, 5.8, -.9, 0, 9.4, 10.0); s.sign("staff", (-6.6, -.09, 7.2), (1.9, 0, 0), (0, 0, .91)); s.box("Metal", 5.0, 6.8, -.5, 0, 4.2, 7.0); s.tube("Pipe", [(5.9, -.25, 7), (5.9, -.25, 13.6)], .1, seg=5)
    if seed == 1: s.box("Metal", -3.7, 3.7, -.14, .14, 0, 10, T_((-8.4, -2.3, .4)) @ RZ(8) @ RX(-13))
    elif seed == 2:
        with s.sub(T_((3.7, 0, .8)) @ RZ(-104 + 180)): s.box("Metal", 0, 7.2, -.14, .14, 0, 9.8); s.box("Dark", 5.6, 6.6, -.3, .3, 4.4, 4.7); s.col(0, 7.2, -.14, .14, 0, 9.8)


for i, x in enumerate(DOORS): door(x, True, i)
stairs(193, 1, 3); stairs(321, -1, 4)
for x, y, sd in ((106, 16.6, 1), (113, 16.6, 2), (152, 18.4, 3), (170, 8.4, 4), (246, 17.2, 6), (270, 16.6, 7), (277, 19.8, 8), (297, 9.4, 9), (346, 17.4, 10)): ac(x, y, sd)
ac(140, 0, 0, (-1332.6, 24, 82)); duct(146, 5.6, 40); duct(283, 5.6, 34)
for x in (103, 158.4, 218, 287, 350.4): s.at(x, WALL, 0, y=.5); s.tube("Pipe", [(0, -.5, 40), (0, -.5, 9.4 if x == 218 else 1.6)] + ([(0, -1.4, .6)] if x != 218 else [(.7, -.9, 8.6)]), .36, seg=7, cap=True); [s.box("Rust", -.5, .5, -.95, 0, z, z + .22) for z in (6, 15, 25, 35) if not (x == 218 and z == 6)]
dumpster(115, -1331.6, 4, "Green", (1, 0), seed=1); dumpster(203.5, -1331.8, -5, "Blue", (0, 1), seed=2); dumpster(271, -1331.6, 3, "Green", (0, 0), seed=3); dumpster(342, -1332.4, -14, "Blue", (1, 1), seed=4); dumpster(164, -1351.5, 82, "Green", (1, 1), tilt=0, seed=5)
bags(121.6, -1332, 9, 2.4, 1); bags(108.4, -1331.4, 6, 2.2, 2); bags(213.4, -1331.6, 8, 2.2, 3); bags(161, -1330.6, 11, 2.8, 4); bags(277.6, -1331.8, 6, 2.0, 5); bags(348.8, -1332, 9, 2.6, 6); bags(289, -1331, 9, 2.8, 7); bags(334.6, -1331, 4, 1.6, 8)
for n, X, Z, yw in (("WP_PalletLean", 100.4, -1329, 0), ("WP_PalletStack", 181, -1331.4, 8), ("WP_BoxSpill", 184.5, -1337, 60), ("WP_RollCage", 249, -1330.6, 12), ("WP_LoadBox", 243, -1331.4, 5), ("WP_PalletStack", 308, -1331.6, -6), ("WP_RollCage", 303, -1331, 40), ("WP_Tires", 356, -1331.6, 0)): s.stock("Kit17", n, X, Z, yw, y=TOP)
for i in range(70): X, Z = R.uniform(92, 398), -1328 - abs(R.gauss(0, 7)); s.at(X, Z, R.uniform(0, 360), y=TOP + .03); s.box(R.choice(("Can", "CanB", "Box", "Seat", "Box")), -R.uniform(.12, .5), R.uniform(.12, .5), -.2, .2, 0, R.uniform(.05, .34), skip="-z")


# ---------------- 전봇대와 늘어진 전선 ----------------
def pole(X, Z, lean=0, tr=True):
    s.at(X, Z, 0, y=.4, tilt=RY(lean)); s.tag = "전봇대"; s.foot(.8, .8, h=36); s.lathe("Bark", [(.78, 0), (.62, 14), (.46, 38), (0, 38.1)], seg=9); s.col(-.7, .7, -.7, .7, 0, 38)
    for z in (35.6, 32.4): s.box("Wood", -.25, .25, -4.2, 4.2, z, z + .5); [s.lathe("Seat", [(.13, 0), (.2, .2), (.12, .55), (0, .6)], c=(0, y, z + .5), seg=6) for y in (-3.8, -1.6, 1.6, 3.8)]
    if tr: s.lathe("Metal", [(0, 25), (1.2, 25), (1.25, 25.3), (1.25, 28.6), (1.1, 29), (0, 29.1)], c=(0, -1.9, 0), seg=10); s.box("Rust", -.3, .3, -1.2, 0, 26, 28)
    for k in range(9): s.box("Rust", -.05, .05, -.95 + .3, .95 - .3, 9 + k * 1.8, 9.12 + k * 1.8)
    return [s.M @ V((0, y, z + 1.05)) for z in (35.6, 32.4) for y in (-3.8, 1.6)]


def wire(a, b, sag, key="Dark", r=.07, n=10): s.at(236, -1364, 0, y=0); s.M = Matrix.Identity(4); s.tube(key, [a.lerp(b, t / n) - V((0, 0, sag * 4 * (t / n) * (1 - t / n))) for t in range(n + 1)], r, seg=3, cap=False)


P1, P2, P3, P4 = pole(86, -1351, 2), pole(176, -1354, -1.5, False), pole(280, -1353, 3), pole(376, -1351, -7, False)
for A, B, g in ((P1, P2, 4.5), (P2, P3, 5.5), (P3, P4, 5)):
    for k in range(4):
        if (A is P2 and k == 3): continue
        wire(A[k], B[k], g + k * .5)


# ---------------- 골목과 마당 사이 (골함석 울타리) ----------------
def tin(X0, X1, Z, seed, gaps=(), h=8):                                      # 골함석 판 줄
    n = max(1, round((X1 - X0) / 7.4)); w = (X1 - X0) / n; q = random.Random(seed)
    for i in range(n + 1): s.at(X0 + i * w, Z, 0, y=.4, tilt=RX(q.uniform(-3, 3))); s.box("Rust", -.2, .2, -.2, .2, -.3, h + .4)
    for i in range(n):
        if i in gaps:
            if q.random() < .7: s.at(X0 + (i + .5) * w, Z - 3.4, q.uniform(-20, 20), y=TOP + .1); s.cloth("Tin", lambda u, v: ((u - .5) * w, (v - .5) * h, .12 + .1 * math.sin(u * 40) + .5 * u * v), 12, 2, off=.08)
            continue
        ln = q.uniform(-7, 7) if q.random() < .5 else 0; s.at(X0 + (i + .5) * w, Z, 0, y=.4, tilt=RX(ln)); hh = h * q.uniform(.86, 1.04); d = q.uniform(0, 6); dent = q.uniform(0, .8)
        s.cloth("Tin" if q.random() < .7 else "Sheet", lambda u, v: ((u - .5) * (w + .3), .24 + .11 * math.sin(u * 44 + d) + dent * math.sin(u * 3.1) * math.sin(v * 3.1), hh * v), 14, 2, skip=(lambda a, b: b == 1 and a in (4, 5, 6)) if q.random() < .25 else None, off=.07); s.col(-w / 2, w / 2, 0, .4, 0, hh)
    s.at((X0 + X1) / 2, Z, 0, y=.4); s.tag = "~울타리"; [s.box("Rust", -(X1 - X0) / 2, (X1 - X0) / 2, -.18, -.04, z, z + .22) for z in (1.4, h - 1.6)] if not gaps else None


tin(92, 144, -1355, 1, (3, 4)); tin(182, 226, -1356.5, 2, (2,)); tin(246, 276, -1356.5, 3, (1,)); s.at(171, -1356, 90); s.tag = "~담"
s.fence_wall("Block", (170.5, -1402), (170.5, -1360), 7.4, 14, {1: "gap"}, seed=3); s.fence_wall("Block", (285.5, -1402), (285.5, -1360), 7.4, 14, {0: "low", 2: "lean"}, seed=6)
s.fence_wall("Brick", (72.5, -1402), (168, -1402), 6.4, 16, {0: "low", 2: "open", 4: "gap"}, seed=9)


# ---------------- 서쪽 마당: 울타리를 들이받은 배달 트럭 ----------------
def truck(X, Z, yaw):
    s.at(X, Z, yaw, y=TOP - .05); s.tag = "배달 트럭"; s.foot(5, 15.4, h=15); s.box("Dark", -1.8, 1.8, -13, 14.6, 2.3, 3.3); s.box("Wood", -4.4, 4.4, -3.8, 15, 3.5, 3.75); s.cab("Green")
    for a in (-1, 1): s.slab("White", *sorted((a * 4.35, a * 4.6)), -4, 15, 3.6, 14, ch=.05, chip=.1, step=3.4); s.sign("mart", (a * 4.68, 5.6, 9.4), (0, a * 7.6, 0), (0, 0, 1.92)); s.box("Metal", a * 4.62 - .1, a * 4.62 + .1, -4.05, 15.05, 13.7, 14.05); s.box("Metal", a * 4.62 - .1, a * 4.62 + .1, -4.05, 15.05, 3.5, 3.9); s.col(*sorted((a * 4.3, a * 4.6)), -4, 15, 3.4, 14)
    s.box("White", -4.6, 4.6, -4, -3.8, 3.6, 14); s.box("White", -4.6, 4.6, -4, 15, 13.9, 14.1); s.col(-4.6, 4.6, -4, 15, 3.3, 3.7); s.col(-4.6, 4.6, -4, 15, 13.9, 14.1); s.col(-4.6, 4.6, -4.2, -3.8, 3.6, 14)
    for a in (-1, 1):
        with s.sub(T_((a * 4.6, 15, 0)) @ RZ(a * (-22 if a > 0 else -64))): s.box("White", *sorted((0, a * .16)), 0, 4.5, 3.7, 13.8); s.box("Rust", *sorted((a * .16, a * .3)), 2.0, 2.2, 3.8, 13.6)
    for a in (-3.7, 3.7): s.wheel((a, 9.6, 1.75), 1.85, 1.5)
    for x, y, h in ((-3, -2.2, 3), (-.4, -2.4, 4.2), (2.6, -2, 2.8), (-2.8, 1.2, 2.2), (2.9, 2.4, 3.4)): s.box("Box", x - 1.2, x + 1.2, y - 1.2, y + 1.2, 3.75, 3.75 + h, T_((x, y, 0)) @ RZ(x * 5) @ T_((-x, -y, 0)))
    for x in (-2, 0, 2): s.box("Wood", x - .7, x + .7, 14.6, 21.8, 0, .16, T_((0, 14.6, 3.7)) @ RX(-29) @ T_((0, -14.6, 0)))


truck(118.5, -1367.5, 176); s.at(118.5, -1351.4, 14, y=TOP); s.cloth("Tin", lambda u, v: (7 * u - 3.5, 1.0 * math.sin(u * 3) + .1 * math.sin(u * 44), 3.2 * v + .4 * u), 12, 3, off=.08)
for n, X, Z, yw in (("WP_BoxSpill", 116, -1392, 40), ("WP_LoadBox", 124, -1392.6, 15), ("WP_BoxSpill", 130, -1396, 130), ("WP_PalletLow", 104, -1391, 20), ("WP_Jack", 101, -1386, 100)): s.stock("Kit17", n, X, Z, yw, y=TOP - .05)
for n, X, Z, yw in (("Hatch_Rust_Green", 146, -1382, 84), ("Sedan_Rust_White", 97, -1374, 97)): s.stock("Wrecks", "Wreck_" + n, X, Z, yw, y=TOP - .1, half=(13, 6))
s.island(78, -1391, 4.6, 7.5, TOP - .1, (0, 0, 22), 3); s.island(160, -1368, 4, 7, TOP - .1, None, 5, tufts=5)


# ---------------- 가운데 마당: 숨어 살던 판자촌 ----------------
def shack(X, Z, yaw, w, d, h, seed, tarp=False):
    q = random.Random(seed); s.at(X, Z, yaw, y=.5); s.tag = "판잣집"; s.foot(w + .6, d + .6, h=h + 2); H1, H0 = h + 1.7, h
    for x in (-w, 0, w):
        for y in (-d, d): s.box("Wood", x - .22, x + .22, y - .22, y + .22, -.3, (H1 if y < 0 else H0) + .1)
    s.box("Board", -w, w, -d, d, .1, .3); s.col(-w, w, -d, d, 0, .3)

    def wall(a, b, ha, hb, opn=None):                                        # 제각각인 판으로 이어 붙인 벽
        a, b = V(a), V(b); L = (b - a).length; u = (b - a).normalized(); t = 0; nrm = V((u.y, -u.x, 0))
        while t < L - .1:
            W_ = min(q.uniform(2.4, 5), L - t); W_ = L - t if L - t - W_ < 1.2 else W_
            if opn and opn[0] < t + W_ / 2 < opn[1]: t += W_; continue
            k = q.choice(("Board", "Tin", "Sheet", "Board", "Wood", "Blue")); m = ha + (hb - ha) * (t + W_ / 2) / L; hh = m - q.uniform(0, .9); off = nrm * q.uniform(.2, .42); p = a + u * t + off; e = a + u * (t + W_ + .2) + off; M = Matrix.Translation(p) @ u.to_track_quat('X', 'Z').to_matrix().to_4x4() @ RY(q.uniform(-2.5, 2.5))
            if k in ("Tin", "Sheet"):
                with s.sub(M): s.cloth(k, lambda uu, v: (uu * W_, .09 * math.sin(uu * W_ * 6), hh * v), max(6, int(W_ * 2.4)), 1, off=.07)
            else: s.box(k, 0, W_ + .1, -.08, .08, 0, hh, M)
            t += W_
        s.col(min(a.x, b.x) - .15, max(a.x, b.x) + .15, min(a.y, b.y) - .15, max(a.y, b.y) + .15, 0, min(ha, hb)) if not opn else [s.col(*sorted((a.x + u.x * t0, a.x + u.x * t1)), a.y - .15, a.y + .15, 0, ha) for t0, t1 in ((0, opn[0]), (opn[1], L)) if t1 - t0 > .3]
    wall((w, -d, .1), (-w, -d, .1), H1, H1, (w * .5, w * .5 + 4.4)); wall((-w, -d, .1), (-w, d, .1), H1, H0); wall((-w, d, .1), (w, d, .1), H0, H0); wall((w, d, .1), (w, -d, .1), H0, H1)
    s.cloth("Tin", lambda u, v: ((u * 2 - 1) * (w + 1.1), (v * 2 - 1) * (d + 1.3), H1 + .35 + (H0 - H1) * v + .10 * math.sin(u * w * 9) - .3 * math.sin(u * 3.1) * v), int(w * 4), 2, skip=lambda i, j: j == 1 and i in (3, 4, 5), off=.1); s.col(-w - 1, w + 1, -d - 1.2, d + 1.2, H0 + .4, H0 + .7)
    for k in range(4): x, y = q.uniform(-w, w), q.uniform(-d, d); z = H1 + .5 + (H0 - H1) * (y / d + 1) / 2; s.lathe("Rubber", [(.6, 0), (1.15, .1), (1.2, .4), (1.1, .7), (.6, .75)], c=(x, y, z), seg=10) if k % 2 else s.box("Block", x - .7, x + .7, y - .4, y + .4, z, z + .6)
    if tarp:                                                                 # 앞으로 뺀 방수포 처마
        s.cloth("Tarp", lambda u, v: ((u * 2 - 1) * (w - .3), -d - 6.2 * v, H1 + .1 - 1.8 * v - .7 * math.sin(math.pi * v) * (.5 + .5 * math.sin(u * 5)) - .25 * math.sin(u * 9) * v), 9, 6, skip=lambda i, j: i > 6 and j > 3, off=.06); [s.box("Wood", x - .14, x + .14, -d - 6.3, -d - 6.0, -.3, H1 - 1.6) for x in (-w + .4, w * .55)]
    s.box("Cloth", w - 3.2, w - .5, -d + .8, d - .6, .3, 1.0); s.box("ClothB", w - 3.3, w - .4, -d + 2.4, d - .5, .98, 1.14, RX(1)); s.box("Seat", w - 2.7, w - 1.0, -d + .9, -d + 2.0, 1.0, 1.4)       # 잠자리
    s.box("Wood", -w + .5, -w + 2.4, d - 2.6, d - .5, .3, 2.0); [s.lathe("Can" if k % 2 else "CanB", [(.2, 0), (.2, .55), (0, .55)], c=(-w + .9 + k * .45, d - 1.2 - (k % 2) * .5, 2.0), seg=7) for k in range(3)]
    for k in range(3): s.poster((-w * .1 + k * 1.1, d - .32, 4.2 + .3 * math.sin(k * 2)), (.42, 0, .02), (-.02, 0, .52))


shack(200, -1386, 158, 6.4, 4.8, 7.4, 11, True); shack(218, -1392, 184, 5.2, 4.4, 7.0, 12); shack(262, -1391, 190, 6.8, 4.6, 7.6, 13, True); shack(183, -1369, 262, 5.0, 4.0, 6.8, 14)
s.at(230, -1373, 0, y=.5); s.tag = "화덕"; s.foot(1.4, 1.4, h=4); s.lathe("Rust", [(1.15, 0), (1.2, .1), (1.2, 1.3), (1.26, 1.4), (1.2, 1.5), (1.2, 2.9), (1.26, 3.0), (1.12, 3.0), (1.1, 1.6), (0, 1.5)], seg=14); s.col(-1.2, 1.2, -1.2, 1.2, 0, 3)
for k in range(6): s.beam("Twig", (.3 * math.cos(k), .3 * math.sin(k), 1.5), (1.0 * math.cos(k * 1.3), 1.0 * math.sin(k * 1.3), 3.5 + .2 * (k % 3)), .2)
for a, r in ((20, 5.2), (100, 5.6), (190, 5.0), (300, 5.5)): X, Z = 230 + r * math.cos(rad(a)), -1373 + r * math.sin(rad(a)); s.at(X, Z, a * 1.7, y=.5, up=.0 if a != 190 else .8, tilt=None if a != 190 else RX(88)); s.box("Seat" if a % 40 else "Wood", -.9, .9, -.9, .9, 1.6, 1.8); [s.box("Metal", x - .07, x + .07, y - .07, y + .07, 0, 1.6) for x in (-.8, .8) for y in (-.8, .8)]; s.box("Seat" if a % 40 else "Wood", -.9, .9, .75, .9, 1.8, 3.6)
A, B = V((208, 0, -1366)), V((250, 0, -1369))                              # 빨랫줄
for X, Z in ((208, -1366), (250, -1369)): s.at(X, Z, 0, y=.4); s.box("Wood", -.2, .2, -.2, .2, 0, 8.6); s.col(-.25, .25, -.25, .25, 0, 8.6)
yw = math.degrees(math.atan2(-(B.z - A.z), B.x - A.x)); s.at(229, -1367.5, yw, y=.4); s.tag = "~빨랫줄"; hl = (B - A).length / 2; ln = lambda x: 8.3 - 1.3 * (1 - (x / hl) ** 2); s.tube("Dark", [(-hl + 2 * hl * k / 12, 0, ln(-hl + 2 * hl * k / 12)) for k in range(13)], .05, seg=3, cap=False); q = random.Random(5); x = -hl + 2.5
while x < hl - 4:
    w, h = q.uniform(1.6, 4.4), q.uniform(2.2, 4.4); k = q.choice(("Cloth", "ClothB", "Seat", "Cloth", "Olive")); x0 = x
    if q.random() < .78: s.cloth(k if k != "Olive" else "ClothB", lambda u, v: (x0 + w * u, .28 * math.sin(u * 6 + x0) * v, ln(x0 + w * u) - h * v), 5, 4, skip=(lambda i, j: j == 3 and i in (1, 3)) if q.random() < .5 else None, off=.04)
    x += w + q.uniform(.5, 2.4)
for n, X, Z, yw in (("AB_CartFallen", 224, -1382, 30), ("AB_Clothes", 210, -1377, 10), ("AB_Clothes", 254, -1382, 80), ("AB_Case", 238, -1384, 0), ("AB_Duffel", 236, -1378, 40), ("AB_StrollerFallen", 247, -1378, 200)): s.stock("Kit16", n, X, Z, yw)
for n, X, Z, yw in (("WP_PalletLow", 226, -1398, 0), ("WP_Skip", 277, -1368, 88), ("WP_PalletStack", 192, -1398, 20), ("WP_Tires", 246, -1397, 60), ("WP_ReelFlat", 221, -1377, 0)): s.stock("Kit17", n, X, Z, yw, half=(3.7, 6.2) if n == "WP_Skip" else None)
bags(272, -1382, 6, 2.4, 21, .5); bags(208.6, -1398, 7, 2.4, 22, .5)
s.stock("Plaza", "Cot", 206, -1373.6, 74)
tin(176, 230, -1402.2, 31, (3,), 7.4); tin(246, 282, -1402.2, 32, (2,), 7.4)


# ---------------- 동쪽 마당: 셔터 차고 줄 (정면 = 남쪽) ----------------
def garages(X, Z, st):
    s.at(X, Z, 180, y=.5); s.tag = "차고"; n = len(st); W = 12.6; w = n * W / 2; D = 21; H = 10.6; F = .5; s.foot(w + .4, D / 2 + .2, X=X, Z=Z - D / 2, yaw=0, h=12)      # 로컬 −y = 남쪽 앞, +y = 북쪽 (z 줄어듦)
    s.slab("Conc", -w - .3, w + .3, -1.6, D + .2, -.4, F, ch=.08, chip=.4, step=5, skip="-z"); s.col(-w - .3, w + .3, -1.6, D + .2, -.4, F)
    for i in range(n + 1): x = -w + i * W; bad = i == n - 1; s.slab("Block", x - .45, x + .45, 0, D, F, H if not bad else 6.4, ch=.06, chip=.35, step=3.2, skip="-z", brk={"+z": 3} if bad else None); s.col(x - .45, x + .45, 0, D, F, H if not bad else 4)
    s.slab("Block", -w, w, D - .8, D, F, H, ch=.06, chip=.35, step=3.4, skip="-z"); s.col(-w, w, D - .8, D, F, H)
    for i, k in enumerate(st):
        x = -w + (i + .5) * W; a = W / 2 - .45
        if k != "crush": s.slab("Conc", x - W / 2, x + W / 2, -.9, D + .3, H, H + .7, ch=.05, chip=.35, step=3.2); s.box("Block", x - a, x + a, 0, .8, 9.0, H); s.col(x - W / 2, x + W / 2, -.9, D + .3, H, H + .7); s.col(x - a, x + a, 0, .8, 9.0, H)
        rib = lambda z: .10 * math.sin(z * 7.2)
        if k in ("shut", "dent", "half"):
            z0 = F if k != "half" else 3.7; d = 1.5 if k == "dent" else 0; s.cloth("Sheet" if i % 2 else "Tin", lambda u, v: (x + (u * 2 - 1) * a, .35 + rib(z0 + (9.1 - z0) * v) + d * math.exp(-((u - .42) ** 2 * 22 + (v - .3) ** 2 * 9)) + (.25 * math.sin(u * 5) * (1 - v) if k == "half" else 0), z0 + (9.1 - z0) * v - (1.1 * max(0, u - .4) * (1 - v) if k == "half" else 0)), 6 if k == "shut" else 9, 22 if k != "half" else 14, off=.08); s.col(x - a, x + a, .1, .6, z0, 9.1)
        if k in ("open", "car"): s.lathe("Metal", [(0, -a), (.75, -a), (.75, a), (0, a)], c=(x, 1.5, 8.6), seg=10, M=RY(90)); [s.box("Rust", x + b * a - .12, x + b * a + .12, .1, .5, F, 9) for b in (-1, 1)]
    return W, w, D, H, F


def shutters():
    st = ("shut", "open", "dent", "car", "half", "crush", "shut"); X, Z = 345, -1380.5; W, w, D, H, F = garages(X, Z, st)      # i=0 이 로컬 −x = 동쪽
    mid = lambda i: -w + (i + .5) * W
    x = mid(1)                                                              # 열린 차고: 작업장
    s.box("Wood", x - 5.4, x + 5.4, D - 3.4, D - 1.0, 3.6, 3.95); [s.box("Metal", x + a, x + a + .3, D - 3.2, D - 2.9, F, 3.6) for a in (-5, 0, 4.7)]; s.box("Board", x - 5.2, x + 5.2, D - 1.0, D - .85, 4.8, 8.8)
    for k in range(9): a = x - 4.6 + k * 1.1; s.box("Metal", a - .09, a + .09, D - 1.12, D - 1.0, 5.4 + .3 * (k % 3), 7.6); s.box("Rust", a - .3, a + .3, D - 1.16, D - 1.0, 7.3, 7.8) if k % 2 else None
    for a, k in ((-4, "Red"), (-1.2, "Dark"), (2.6, "Box"), (4.2, "CanB")): s.box(k, x + a - .8, x + a + .8, D - 3, D - 1.6, 3.95, 4.9)
    s.box("Red", x + 3, x + 5.4, 6, 9.4, F, 5.0); [s.box("Metal", x + 2.96, x + 3.0, 6.3, 9.1, F + .5 + b, F + .65 + b) for b in (0, 1.2, 2.4, 3.6)]
    x = mid(5)                                       # 무너진 차고: 지붕판이 안으로
    s.slab("Conc", x - 6, x + 6, -.6, 10.2, 0, .7, T_((0, 0, .75)) @ RX(16), ch=.07, chip=.6, step=2.4, brk={"+y": 2.6}); s.slab("Conc", x - 6, x + 5.6, 0, 9.4, 0, .7, T_((0, D - .2, H - .3)) @ RZ(180) @ T_((-2 * x, 0, 0)) @ RX(-46), ch=.07, chip=.6, step=2.4, brk={"+y": 2.4}); s.col(x - 6, x + 6, 0, D - 1, F, 3.6)
    WX = lambda lx, ly: (X + lx, Z - ly); s.rubble(*WX(x, 2), 26, 8, "Conc", (.4, 1.7), 41, mix=("Block",)); s.chunks(*WX(x, 6), 9, 5, ("Conc", "Block"), (1.2, 3), 42)
    x = mid(3); s.stock("Wrecks", "Wreck_Hatch_Rust_Green", *WX(x, 11.5), 90, y=1.0); s.stock("Kit17", "WP_Tires", *WX(x - 4, 3.4), 80, y=1.0)
    x = mid(4); s.stock("Kit17", "WP_LoadBox", *WX(x + 2, 15), 10, y=1.0); s.stock("Kit17", "WP_LoadWrap", *WX(x - 3, 14), 80, y=1.0)


shutters()
s.stock("Wrecks", "Wreck_Van_Rust_Beige", 384, -1363, 172, y=TOP - .1, half=(13, 6)); s.stock("Wrecks", "Wreck_Sedan_Rust_White", 318, -1367, 12, y=TOP - .1, half=(13, 6))
for n, X, Z, yw in (("WP_Tires", 300, -1373, 20), ("WP_PalletLean", 393, -1378, 90), ("WP_BoxSpill", 339, -1374, 70), ("WP_ReelRoll", 296, -1364, 40)): s.stock("Kit17", n, X, Z, yw, y=TOP - .05)
s.at(349, -1372, 25, y=TOP); s.cloth("Tin", lambda u, v: ((u - .5) * 11, (v - .5) * 7, .15 + .10 * math.sin(v * 48) + 1.1 * math.sin(u * 2.6) * v * v), 8, 22, off=.08)
s.lamp(292, -1376, 90, y=TOP, lean=5); s.lamp(98, -1396, 180, y=TOP); s.island(397, -1392, 4, 7, TOP - .1, (0, 1, 21, .6), 7)
nw = 0
for _ in range(1400):
    X, Z = R.uniform(70, 403), R.uniform(-1401, -1329); n = nz(X, Z, .05, 27); k = keep(X, Z)
    if nw > 84 or n < .06 or (k and R.random() < .74): continue
    if any(abs(X - r[1]) < max(r[4], r[5]) and abs(Z - r[2]) < max(r[4], r[5]) for r in s.rects if not r[0].startswith("~")): continue
    s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A", "RG_Tuft_A")), X, Z, R.randrange(360), scale=R.uniform(1, 1.8), y=TOP - .05 if k else None); nw += 1
for X, Z in ((174, -1362), (281, -1398), (288, -1359), (75, -1352)): s.stock("Plaza", "WeedBush", X, Z, R.randrange(360), scale=.8)

s.finish(); s.zfix(); s.zcheck(); s.check(KEEP); s.plan(60, 412, -1410, -1322, keep=KEEP)
CTX = ((99, 159, .5, 48, -1326.9, -1310), (163, 223, .5, 48, -1326.9, -1310), (227, 287, .5, 44, -1326.9, -1310), (291, 351, .5, 48, -1326.9, -1310))
CAMS = {"a": ((76, 7, -1344), (150, 9, -1334), 20), "b": ((226, 7, -1345), (186, 12, -1330), 18), "c": ((280, 9, -1376), (222, 5, -1380), 18), "i": ((78, 8, -1414), (84, 3, -1402), 24), "j": ((372, 8, -1366), (356, 5, -1392), 18), "d": ((300, 9, -1352), (352, 6, -1384), 22), "e": ((66, 12, -1408), (122, 6, -1364), 22), "f": ((160, 85, -1450), (170, 0, -1362), 20), "g": ((330, 85, -1312), (330, 0, -1376), 20), "h": ((244, 7, -1398), (204, 5, -1382), 20)}
A = args()
if "export" in A: s.export(dict(folder="Town2_Z_Alley", replace=[]))
if "prev" in A: s.preview(CAMS, [a for a in A if len(a) == 1], ctx=CTX)
