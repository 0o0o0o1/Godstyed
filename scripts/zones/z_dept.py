# 구역 2: 백화점(MERIDIAN) 주차장·하역장 (2026-12-23). 손님 주차장 / 뒤 하역장 / HT 탑에서 떨어진 외벽 / 온실 / 마지막 세일 천막.
exec(open(r"D:/god/scripts/zones/zkit.py", encoding="utf-8").read())
MAT.update({"Paint": ("SmoothPlastic", "", (146, 142, 130)), "Pot": ("Concrete", "", (132, 82, 62)), "Cloth": ("Fabric", "", (92, 66, 62)), "ClothB": ("Fabric", "", (60, 70, 82)), "ClothC": ("Fabric", "", (134, 126, 108))})
PV.update({"Paint": (.42, .40, .34), "Pot": (.24, .09, .05), "Cloth": (.12, .05, .045), "ClothB": (.05, .065, .09), "ClothC": (.25, .22, .16), "HTw": (.16, .27, .33)}); NOSHADOW.add("Paint")
SKIN["Canvas"] = ("Memorial", "cloth", "cloth", "cloth", None, (214, 204, 184), None)   # 세로 띠 네 개: 노랑·흰·검정·노랑
stripe = lambda k, m, w=2: (lambda i, j, a, b: ((((i // w) + k) % 2) * .25 + .006 + .238 * (a - i // w * w) / w, b / m * .9 + .05))
plain = lambda m: (lambda i, j, a, b: (.256 + .238 * abs((a / 6) % 2 - 1), b / m * .9 + .05))
SKIN["HTw"] = ("#", "72117890533625", "97332314151348", "132112154229949", None, (255, 255, 255), 10)
s = Zone("dept", -230, -930, .5, seed=52, chunk=160); R = s.rng; TOP = .92
KEEP = [("백화점 정문", -340, -304, -1018, -958), ("백화점 뒷문", -326.8, -317, -829, -800), ("HT 정문", -160, -94, -1070, -1052), ("HT 뒷문", -134, -122, -982, -966), ("하역장 문", -291, -267, -770, -752), ("온실 사잇길", -224.5, -219.5, -940, -884), ("천막 앞", -72, -60, -915, -895)]
nz = lambda X, Z, k, o: MN.noise(V((X * k, Z * k, o)))


# ---------------- 바닥 ----------------
def keep(X, Z):
    n = nz(X, Z, .05, 2.2) * 7 + nz(X, Z, .15, 5) * 3
    if math.hypot(X + 367, Z + 942) < 7 or math.hypot(X + 292.5, Z + 968) < 6 or math.hypot(X + 281, Z + 841) < 7 or math.hypot(X + 191, Z + 996) < 9: return False   # 나무 밑동
    lot = -406 < X < -197 + n and -1111 < Z < -984 + max(0, n); road = -286 + min(0, n * .4) < X < -251 + n * .5 and -990 < Z < -800; yard = -405 < X < -238 and -806 < Z < -761 and not (Z < -800 and X < -330)
    link = -256 < X < -178 and -846 + n * .5 < Z < -822 + n * .5; b = -186 + n < X < -57 and -958 + n < Z < -806 + n
    hole = nz(X, Z, .055, 31.7) > (.42 if lot or yard else .27 if b else .36)
    return (lot or road or yard or link or b) and not hole


flat = s.paving("Asph", -406, -54, -1111, -761, 7, lambda X, Z: TOP, keep, sunk=.035, jit=1.6, thick=.8, seed=9)


def line(X0, Z0, X1, Z1, w=.5, wear=.30, seed=0):                          # 닳은 흰 줄 (조각조각)
    d = math.hypot(X1 - X0, Z1 - Z0); n = max(1, round(d / 2)); ux, uz = (X1 - X0) / d, (Z1 - Z0) / d; s.at((X0 + X1) / 2, (Z0 + Z1) / 2, 0, y=TOP + .06); mx, mz = (X0 + X1) / 2, (Z0 + Z1) / 2
    for i in range(n):
        t0, t1 = i * d / n, (i + 1) * d / n; x, z = X0 + ux * (t0 + t1) / 2, Z0 + uz * (t0 + t1) / 2
        if nz(x, z, .11, 8.1) + nz(x, z, .5, 3) * .6 > wear or not all(flat(x + a, z + b) for a in (-1.4, 1.4) for b in (-1.4, 1.4)): continue
        a, b = w / 2 * R.uniform(.55, 1), w / 2 * R.uniform(.55, 1); P = [(X0 + ux * t + -uz * k, Z0 + uz * t + ux * k) for t, k in ((t0, -a), (t1, -a), (t1, b), (t0, b))]; s.poly("Paint", [(-(p[0] - mx), p[1] - mz, 0) for p in P], (0, 0, 1))


BAY = [-399 + 15 * i for i in range(14)]
for i, x in enumerate(BAY): line(x, -1106, x, -1081); line(x, -1046, x, -1020)
line(BAY[0], -1046.2, BAY[-1], -1046.2); line(-399, -985.5, -345, -985.5, .7)
for i in range(9): line(-343 + i * 5, -1012, -339 + i * 5, -992, 1.1, .22)     # 정문 앞 빗금
for i in range(7): line(-180 + i * 15, -955, -180 + i * 15, -932); line(-180 + i * 15, -834, -180 + i * 15, -812)
for X, Z, a in ((-372, -1063, 0), (-250, -1063, 0), (-268, -960, 1), (-268, -880, 1), (-310, -790, 0)):      # 화살표
    s.at(X, Z, 90 * a, y=TOP + .06)
    if flat(X, Z) and flat(X + 3, Z) and flat(X - 3, Z): s.poly("Paint", [(-4, -.35, 0), (1, -.35, 0), (1, .35, 0), (-4, .35, 0)], (0, 0, 1)); s.poly("Paint", [(1, -1.1, 0), (3.6, 0, 0), (1, 1.1, 0)], (0, 0, 1))


# ---------------- 손님 주차장 ----------------
def island(X, Z, hx, hz, tree=None, seed=0):                               # 연석 두른 화단 섬
    s.at(X, Z, 0, y=TOP - .2); s.tag = "화단 섬"; s.foot(hx, hz, h=3); q = .7
    for a in (-1, 1): s.slab("Conc", -hx, hx, a * hz - (q if a > 0 else 0), a * hz + (0 if a > 0 else q), 0, 1.0, ch=.08, chip=.45, step=2.6, skip="-z"); s.slab("Conc", a * hx - (q if a > 0 else 0), a * hx + (0 if a > 0 else q), -hz + q, hz - q, 0, 1.0, ch=.08, chip=.45, step=2.6, skip="-z-y+y")
    n, m = max(2, int(hx)), max(2, int(hz / 1.6)); f = lambda i, j: V((-hx + q + (2 * hx - 2 * q) * i / n, -hz + q + (2 * hz - 2 * q) * j / m, .75 + .45 * MN.noise(V((i * .7, j * .6, seed))) + .35 * math.sin(math.pi * i / n)))
    for i in range(n):
        for j in range(m): s.poly("Soil", [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], (0, 0, 1))
    s.col(-hx, hx, -hz, hz, 0, 1.0)
    if tree: s.at(X, Z + tree[0], R.uniform(0, 360), y=TOP + .5); s.tree(h=tree[1], r=tree[1] * .036, seed=seed, lean=R.uniform(3, 9), snap=tree[2] if len(tree) > 2 else None); s.col(-.9, .9, -.9, .9, 0, 12)
    for _ in range(4): s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A")), X + R.uniform(-hx + 1, hx - 1), Z + R.uniform(-hz + 1.5, hz - 1.5), R.randrange(360), y=TOP + .55, scale=R.uniform(1.1, 1.6))


island(-399.5, -1093, 3.4, 12, (3, 21), 3); island(-200.5, -1093, 3.2, 12, (-2, 24), 4); island(-399.5, -1033, 3.4, 12, None, 5); island(-200.5, -1042, 3.2, 4.4, None, 6); island(-301.5, -1033, 3.2, 12, (0, 23), 7)
for i in range(13):                                                        # 바퀴 멈춤턱
    x = (BAY[i] + BAY[i + 1]) / 2
    for z, k in ((-1104.6, 0), (-1022.4, 1)):
        if (i + k * 5) % 6 == 4 or min(abs(x - a) for a in (-399.5, -200.5, -301.5)) < 8: continue
        s.at(x + R.uniform(-.4, .4), z, R.uniform(-4, 4) if R.random() < .75 else R.uniform(20, 50), y=TOP - .05); s.slab("Conc", -3.4, 3.4, -.38, .38, 0, .7, ch=.07, chip=.4, step=2.2, skip="-z"); s.col(-3.4, 3.4, -.38, .38, 0, .7)
for X, Z, yw, kw in ((-354, -1093.5, 90, dict(lean=2)), (-249, -1093.5, 88, dict()), (-354, -1033, 92, dict(lean=-3)), (-256.5, -1033, 24, dict(fallen=True, h=22))): s.lamp(X, Z, yw, y=TOP, **kw)


def cart(X, Z, yaw, y=TOP, fall=None):                                      # 쇼핑 카트 (철망)
    s.at(X, Z, yaw, y=y, up=.95 if fall else 0, tilt=RY(fall) if fall else None); t = lambda a, b, r=.035, k="Metal", g=3: s.tube(k, [a, b], r * 1.75, seg=g, cap=False)
    F = lambda x, y, z: (x * (.80 + .12 * (z - 1.7) / 1.5 + .06 * y), y - (.25 * (z - 1.7) / 1.5 if y < 0 else 0), z)
    for z in (1.7, 2.2, 2.7, 3.2):
        for a in (-1, 1): t(F(a, -1.7, z), F(a, 1.4, z), .05 if z == 3.2 else .03)
        t(F(-1, -1.7, z), F(1, -1.7, z), .05 if z == 3.2 else .03); t(F(-1, 1.4, z), F(1, 1.4, z), .03)
    for k in range(6):
        for a in (-1, 1): yy = -1.7 + 3.1 * k / 5; t(F(a, yy, 1.7), F(a, yy, 3.2), .025)
    for k in (-.5, 0, .5): t(F(k, -1.7, 1.7), F(k, -1.7, 3.2), .025); t(F(k, -1.7, 1.7), F(k, 1.4, 1.7), .025); t(F(k, 1.4, 1.7), F(k, 1.4, 3.2), .025)
    for a in (-1, 1): t((a * .85, 1.5, .35), (a * .85, 1.75, 3.5), .06, "Metal", 4); t((a * .85, 1.5, .4), (a * .6, -1.5, .5), .06, "Metal", 4); t((a * .6, -1.5, .5), (a * .7, -1.2, 1.7), .05)
    s.tube("Red", [(-.9, 1.75, 3.5), (.9, 1.75, 3.5)], .13, seg=5)
    for a, b in ((-.6, -1.5), (.6, -1.5), (-.85, 1.5), (.85, 1.5)): s.box("Rubber", a - .06, a + .06, b - .24, b + .24, 0, .46)


def corral(X, Z, yaw, n, seed):                                            # 카트 보관대
    r = random.Random(seed); s.at(X, Z, yaw, y=TOP); s.tag = "카트 보관대"; s.foot(4.7, 12, h=9)
    for a in (-4.4, 4.4):
        for z in (1.5, 3.2): s.tube("Metal", [(a, -11.5, z), (a, 11, z)], .13, seg=6)
        for y in (-11.5, -5.8, 0, 5.8, 11): s.tube("Metal", [(a, y, 0), (a, y, 3.3 if y != -11.5 else 7.6)], .15, seg=6)
        s.col(a - .15, a + .15, -11.5, 11, 0, 3.4)
    s.tube("Metal", [(-4.4, 11, 3.2), (4.4, 11, 3.2)], .13, seg=6); s.tube("Metal", [(-4.4, -11.5, 7.5), (4.4, -11.5, 7.5)], .13, seg=6); s.col(-4.4, 4.4, 10.9, 11.1, 0, 3.3)
    with s.sub(T_((0, -11.5, 6.6)) @ RY(0 if seed % 2 else 7)): s.box("Metal", -4.4, 4.4, -.06, .06, -.62, .62); s.sign("cart", (0, -.13, 0), (4.3, 0, 0), (0, 0, .5)); s.sign("cart", (0, .13, 0), (-4.3, 0, 0), (0, 0, .5))
    c, q = math.cos(rad(yaw)), math.sin(rad(yaw))
    for k in range(n): lx, lz = (-2 if k % 2 else 2.1) + r.uniform(-.15, .15), 9 - (k // 2) * 1.05 - r.uniform(0, .15); cart(X + lx * c + lz * q, Z - lx * q + lz * c, yaw + 180 + r.uniform(-3, 3))
    s.at(X, Z, yaw, y=TOP); s.col(-3.4, 3.4, 9.8 - n * .53 - 2.2, 10.9, 0, 3.2)


corral((BAY[4] + BAY[5]) / 2, -1033, 180, 11, 1); corral((BAY[9] + BAY[10]) / 2, -1093, 0, 7, 2)
for X, Z, yw, f in ((-338, -1052, 40, None), (-331, -1066, 200, 88), (-318, -1004, 300, None), (-296, -1012, 120, -90), (-262, -1070, 75, None), (-346, -1015, 10, 86), (-300, -990, 250, None), (-282, -1052, 160, None), (-236, -1012, 20, 91)): cart(X, Z, yw, fall=f)
CAR = [("Sedan_Rust_White", BAY[2] + 7.0, -1092, 90), ("Van_Rust_Beige", BAY[4] + 7.6, -1093, -89), ("Hatch_Burnt_V", BAY[5] + 7.2, -1092, 86), ("Sedan_Rust_White", BAY[11] + 7.4, -1091, -92), ("Hatch_Rust_Green", BAY[1] + 7.6, -1034, -91), ("Hatch_Burnt_V", BAY[10] + 7.6, -1034, -84),
       ("Van_Rust_Beige", -289, -1066, 24), ("Hatch_Rust_Green", -168, -943, 92), ("Hatch_Burnt_V", -83, -944, 78), ("Sedan_Rust_White", -157, -824, -88)]      # 종류를 4가지로 (같은 것끼리 한 번에 그려짐)
for n, X, Z, yw in CAR: s.stock("Wrecks", "Wreck_" + n, X, Z, yw, y=TOP, half=((14 if "Van" in n or "Pick" in n else 13, 6)))


def pylon(X, Z, yaw):                                                       # 큰 간판 기둥
    s.at(X, Z, yaw, y=TOP - .3); s.tag = "간판"; s.foot(9.2, 1.9, h=34); s.slab("Conc", -9, 9, -1.8, 1.8, 0, 2.6, ch=.1, chip=.6, step=2.6, skip="-z"); s.col(-9, 9, -1.8, 1.8, 0, 2.6)
    for a in (-6.4, 6.4): s.box("Metal", a - .55, a + .55, -.55, .55, 2.4, 33); s.col(a - .55, a + .55, -.55, .55, 2.4, 33)
    s.box("Metal", -13.2, 13.2, -1.0, 1.0, 26.6, 32.6); s.col(-13.2, 13.2, -1, 1, 26.6, 32.6)
    for a in (-1, 1): s.sign("store", (0, a * 1.09, 29.6), (-a * 12.7, 0, 0), (0, 0, 2.5))
    for z in (26.4, 32.7): s.box("Rust", -13.5, 13.5, -1.15, 1.15, z - .16, z + .16)
    for a in (-1, 1):                                                       # 아래 작은 판: 앞은 붙어 있고 뒤는 한쪽 끈이 끊어져 매달림
        with s.sub(T_((0, a * .75, 22.6)) if a < 0 else T_((-5.4, .8, 24.6)) @ RY(-62) @ T_((5.4, 0, -2))): s.box("Metal", -5.6, 5.6, -.12, .12, -1.5, 1.5); s.sign("sale", (0, a * .19, 0), (-a * 5.4, 0, 0), (0, 0, 1.25))
    for x, z in ((-6.4, 15), (6.4, 9)): s.box("Rust", x - .62, x + .62, -.62, .62, z, z + 1.6)
    s.beam("Metal", (-6.4, 0, 14), (6.4, 0, 14), .5)


pylon(-382.5, -1098, 0)
for n, X, Z, yw in (("AB_Clothes", -310, -1022, 30), ("AB_Duffel", -326, -1024, 100), ("AB_Case", -118, -1078, 70), ("AB_CaseOpen", -134, -1084, 210), ("AB_Case", -141, -1071, 330)): s.stock("Kit16", n, X, Z, yw, y=TOP if keep(X, Z) else None)


# ---------------- HT 탑 앞마당과 떨어진 외벽 ----------------
fk = lambda X, Z: math.hypot(X, Z + 1160) > 122 and abs(X + 128) < 40 + nz(X, Z, .1, 4) * 12 and not nz(X, Z, .07, 17) > .34
s.paving("Pave", -176, -80, -1112, -1053, 5, lambda X, Z: 1.0, fk, sunk=.08, seed=14)
for X, Z, yw, tr in ((-166, -1094, 90, 20), (-166, -1070, 90, None), (-91, -1066, 88, 18)):
    s.at(X, Z, yw); s.tag = "화분"; s.foot(5, 2.2, h=4); s.slab("Conc", -5, 5, -2.2, -1.6, -.2, 2.9, ch=.08, chip=.5, step=2.6, skip="-z"); s.slab("Conc", -5, 5, 1.6, 2.2, -.2, 2.9, ch=.08, chip=.5, step=2.6, skip="-z")
    for a in (-5, 4.4): s.slab("Conc", a, a + .6, -1.6, 1.6, -.2, 2.9, ch=.08, chip=.5, step=2.6, skip="-z-y+y")
    s.box("Soil", -4.4, 4.4, -1.6, 1.6, 1.6, 2.35, skip="-z-x+x-y+y"); s.col(-5, 5, -2.2, 2.2, 0, 2.9)
    if tr: s.at(X, Z, 30, up=1.9); s.tree(h=tr, r=.7, seed=int(-Z), lean=5); s.col(-.7, .7, -.7, .7, 0, 11)
    for k in (-3, 0, 2.6): s.stock("Kit10", "RG_Tuft_A", X, Z + k, R.randrange(360), y=2.75, scale=1.4)


def debris(X, Z, seed):                                                    # 외벽 더미: 봉우리 + 큰 벽 조각 + 철근 + 방 안 물건
    r = random.Random(seed); s.at(X, Z, 10, up=-.8); s.tag = "외벽 더미"; s.foot(13, 13.5, h=8); s.rock("ConcD", (15, 14, 5.6), sub=3, seed=seed, cuts=9, rough=.55, bury=.06); s.col(-7, 7, -7, 7, 0, 4.4); s.col(-11, 11, -10, 10, 0, 2.2)
    hf = lambda x, z: 4.3 * max(0, 1 - (x * x + z * z) / 205); s.chunks(X, Z, 40, 14, ("Conc", "ConcD", "Conc", "HTw"), (1.6, 4.4), seed + 40, hf); s.chunks(X - 4, Z, 16, 21, ("Conc", "HTw"), (1.0, 2.6), seed + 41)
    for i, (dx, dz, yw, tx, up, w, h, bk) in enumerate(((-7, -5, 60, -52, 3.6, 5.4, 9, "+z"), (4, 8, 200, -38, 4.2, 6.2, 8, "+x"), (-12, 6, 100, -68, 1.2, 5, 8.5, "+z"), (-2, -10, 15, -60, 2.2, 6.4, 7, "-x"), (3, -2, 140, -24, 6.0, 4.6, 7.5, "+z"), (-17, -3, 80, -84, .5, 5.2, 7.4, "+x"))):
        s.at(X + dx, Z + dz, yw, up=up, tilt=RX(tx) @ RY(r.uniform(-9, 9))); s.slab("HTw", -w, w, -.62, 0, 0, h, ch=.04, chip=.22, step=1.7, brk={bk: 2.6, ("-x" if bk != "-x" else "+x"): 1.5}); s.slab("Conc", -w + .7, w - .7, .02, .75, .5, h - .8, ch=.08, chip=.6, step=2.2, brk={bk: 3.0}); s.col(-w, w, -.6, .7, 0, h - 1)
        if i % 2 == 0:
            with s.sub(T_((0, .3, h - 2.4)) @ RY(-90)): s.rebar(0, -.2, .2, -w + 1, w - 1, 6, 3.2, seed + i)
    for i, (dx, dz, yw, tl, up, L) in enumerate(((2, -4, 30, 24, 5.5, 13), (-9, 1, 115, 14, 2.6, 15), (-1, 7, 170, 34, 5, 11), (-13, -8, 60, 5, .6, 12))):   # 부러진 콘크리트 보
        s.at(X + dx, Z + dz, yw, up=up, tilt=RY(tl)); s.slab("Conc", -L / 2, L / 2, -.75, .75, -.75, .75, ch=.09, chip=.5, step=2, brk={"+x": 1.6, "-x": 1.2}); s.rebar(L / 2 - 1, -.5, .5, -.5, .5, 5, 2.6, seed * 3 + i); s.col(-L / 2, L / 2, -.7, .7, -.7, .7)
    for i, (dx, dz, yw, tl) in enumerate(((-20, 8, 40, 0), (-6, -15, 100, 20), (-9, 12, 10, -12))):                                                          # 침대 매트리스
        s.at(X + dx, Z + dz, yw, up=.25 + abs(tl) * .05, tilt=RX(tl)); s.slab("Plaster", -2.2, 2.2, -3.6, 3.6, 0, 1.0, ch=.22, chip=.1, step=1.8); s.box("ClothB" if i else "Cloth", -2.26, 2.26, -1.2, 3.3, .35, 1.06, RZ(3), skip="-z")
    s.at(X - 15, Z + 13, 70, up=.1); s.box("Wood", -2.4, 2.4, -.9, .9, 0, .16, RY(8)); s.box("Wood", -2.4, -2.2, -.9, .9, 0, 2.6, RY(-20))
    for q, n, sp, sz in ((1, 34, 25, (.35, 1.5)), (2, 16, 15, (.9, 2.3))): s.rubble(X - 6, Z, n, sp, "Conc", sz, seed + q)
    s.rubble(X - 7, Z + 2, 20, 22, "HTw", (.3, 1.1), seed + 5, mix=None)


debris(-199, -1020, 8)
s.stock("Wrecks", "Wreck_Hatch_Burnt_V", -225, -1017, 104, y=.6, half=(12, 6))
s.rubble(-67, -1052, 16, 11, "HTw", (.4, 1.6), 71, mix=("Conc",)); s.at(-68, -1048, 40, up=.5, tilt=RX(-78)); s.slab("HTw", -4, 4, -.6, 0, 0, 6.5, ch=.08, chip=.6, step=1.9, brk={"+z": 2.6, "-x": 1.5}); s.col(-4, 4, -.6, 0, 0, 5.5)


# ---------------- 뒤 하역장 ----------------
def shed():
    X, Z = -345, -817; s.at(X, Z, 0, y=.5); s.tag = "하역 창고"; s.foot(12.2, 12.2, h=15); H = 3.4; T = 15
    s.slab("Conc", -12, 12, -12, 17, -.3, H, ch=.09, chip=.5, step=3.2, skip="-z"); s.col(-12, 12, -12, 17, -.3, H); s.box("Yellow", -12.02, 12.02, 16.4, 17.05, H - .30, H + .03, skip="-z-y")
    W_ = lambda *a, b=None, k="Block": (s.slab(k, *a, ch=.06, chip=.35, step=3.2, brk=b, skip="-z"), s.col(*a))
    W_(11.2, 12, -12, 10.2, H, T); W_(-12, -11.2, -12, -2, H, T); W_(-12, -11.2, 3, 10.2, H, T); W_(-12, -11.2, -2, 3, 11.4, T)
    for a, b in ((-12, -10.2), (-1.4, 1.4), (10.2, 12)): W_(a, b, 10.2, 11, H, 12.6)
    W_(-12, 12, 10.2, 11, 12.6, T, k="Conc")
    for x in (-10.2, -1.4, 1.4, 10.2): s.box("Yellow", x - .16, x + .16, 10.98, 11.12, H, 12.6)
    s.cloth("Sheet", lambda u, v: (-10.2 + 8.8 * u, 10.6 + .06 * math.sin(v * 40), 7.4 + 5.2 * v - .5 * u * (1 - v)), 5, 8)                                      # 반쯤 열린 셔터
    s.cloth("Sheet", lambda u, v: (1.4 + 8.8 * u, 10.6 - 1.5 * math.exp(-((u - .45) ** 2 + (v - .35) ** 2) * 14) + .05 * math.sin(v * 50), H + 9.2 * v), 9, 10, skip=lambda i, j: (i, j) in ((8, 0), (8, 1), (7, 0))); s.col(1.4, 10.2, 10.4, 10.8, H, 12.6)
    s.sign("dock", (0, 11.09, 13.8), (-2.6, 0, 0), (0, 0, 1.08)); s.sign("staff", (-12.09, -4.4, 8.2), (0, -1.5, 0), (0, 0, .72))
    for x in (-9.2, -2.4, 2.4, 9.2): s.box("Rubber", x - .5, x + .5, 17.0, 17.5, 1.7, 3.2)
    for y in (-11, -3.6, 3.8, 10.6): s.box("Rust", -12, 12, y - .22, y + .22, T - .1, T + .5)
    for i in range(8):                                                      # 골함석 지붕 (빠지고 들림)
        x = -12.6 + i * 3.2
        if i in (2, 5): continue
        s.cloth("Tin", lambda u, v, x=x, i=i: (x + 3.1 * u, -12 + 24.4 * v, T + .56 + .10 * math.cos(u * 6.28 * 3) + (.9 * max(0, v - .55) ** 2 * 6 if i == 6 else 0) + .03 * (i % 2)), 6, 3)
    s.col(-12.6, 12.6, -12, 12.4, T + .3, T + .7)
    for k in range(5): s.slab("Conc", -12 - 1.1 * (k + 1), -12 - 1.1 * k, -2, 3, -.3, H - .68 * (k + 1) + .0, ch=.05, chip=.25, step=3, skip="-z"); s.col(-12 - 1.1 * (k + 1), -12 - 1.1 * k, -2, 3, -.3, H - .68 * (k + 1))
    s.tube("Metal", [(-12, 3.2, H), (-12, 3.2, H + 3), (-17, 3.2, 3.2), (-17, 3.2, 0)], .1, seg=5); s.tag = "하역 계단"; s.at(X + 15, Z + .5, 0, y=.5); s.foot(2.7, 2.8, h=4)
    y = .5 + H
    for n, dx, dz, yw in (("WP_RollCage", 8, -6, 10), ("WP_RollCage", 4.6, -7.5, 340), ("WP_PalletStack", -8, -6, 90), ("WP_BoxSpill", 1, 1, 40), ("WP_Jack", 6, 5, 200)): s.stock("Kit17", n, X + dx, Z + dz, yw, y=y)
    s.stock("Kit17", "WP_RollCage", -336.5, -803.4, 75, y=y)


def truck(X, Z, yaw):                                                       # 백화점 배달 트럭
    s.at(X, Z, yaw, y=TOP); s.tag = "배달 트럭"; s.foot(5, 15.4, h=15); s.box("Dark", -1.8, 1.8, -13, 14.6, 2.3, 3.3)
    s.slab("White", -4.6, 4.6, -4, 15, 3.6, 14, ch=.07, chip=.1, step=3.4); s.col(-4.6, 4.6, -4, 15, 3.4, 14)
    for a in (-1, 1): s.sign("store", (a * 4.68, 5.6, 10), (0, a * 8.3, 0), (0, 0, 1.63)); s.box("Metal", a * 4.62 - .1, a * 4.62 + .1, -4.05, 15.05, 13.7, 14.05); s.box("Metal", a * 4.62 - .1, a * 4.62 + .1, -4.05, 15.05, 3.5, 3.9)
    s.prism("White", [(-15, 2.4), (-15, 6.4), (-14.6, 7.1), (-11.4, 7.9), (-9.6, 12.3), (-8.9, 12.8), (-4.7, 12.8), (-4.7, 2.4)], -4.1, 4.1); s.col(-4.1, 4.1, -15, -4.7, 2, 7.6); s.col(-4.1, 4.1, -10.4, -4.7, 7.6, 12.8)
    d = V((0, -4.4, -1.8)).normalized() * .05; s.poly("Dark", [V(p) + d for p in ((-3.6, -11.2, 8.4), (3.6, -11.2, 8.4), (3.4, -9.85, 11.7), (-3.4, -9.85, 11.7))], (0, -1, .4))
    for a in (-1, 1): s.poly("Dark", [(a * 4.16, -10.7, 8.1), (a * 4.16, -6.2, 8.1), (a * 4.16, -6.2, 11.8), (a * 4.16, -9.2, 11.8)], (a, 0, 0)); s.box("Rust", a * 4.1 - .05, a * 4.1 + .05, -9.5, -5.6, 3.0, 4.1); s.box("Seat", a * 2.9 - .6, a * 2.9 + .6, -15.1, -14.9, 4.9, 6.0); s.box("Metal", a * 4.6 - .3, a * 4.6 + .3, -10.6, -10.3, 8.2, 10.6)
    s.box("Dark", -2.1, 2.1, -15.09, -14.95, 3.9, 6.1); s.box("Metal", -4.3, 4.3, -15.7, -14.9, 2.0, 3.1, RZ(2))
    for a in (-3.7, 3.7): s.wheel((a, -11, 1.75), 1.85, 1.1); s.wheel((a, 9.6, 1.75), 1.85, 1.5)


shed(); truck(-351.2, -783.8, 180)
s.at(-301, -817, 0, y=.5); s.tag = "~쓰레기장"; s.slab("Conc", -11, 11, -9, 9, -.3, .55, ch=.08, chip=.5, step=3.4, skip="-z"); s.col(-11, 11, -9, 9, -.3, .55)
for a, b, h in ((-10, -8, 12), (10, -8, 12), (-10, 8, 11), (10, 8, 6.4)): s.box("Rust", a - .3, a + .3, b - .3, b + .3, .4, h); s.col(a - .3, a + .3, b - .3, b + .3, .4, h)
for i in range(7):                                                          # 반쯤 주저앉은 차양 (서쪽 앞 모서리가 내려앉음)
    x = -11.2 + i * 3.2
    if i == 4: continue
    s.cloth("Tin", lambda u, v, x=x: (x + 3.1 * u, -9.6 + 19.2 * v, 12.4 - .8 * v - 4.7 * max(0, (x + 3.1 * u + 11) / 22) ** 1.6 * v ** 1.3 + .1 * math.cos(u * 18.85)), 6, 4)
s.beam("Rust", (-10, -8, 12.1), (10, -8, 12.1), .4); s.beam("Rust", (-10, 8, 11.1), (10, 8, 6.5), .4)
s.stock("Kit17", "WP_Skip", -304, -815, 88, y=1.05, half=(6.2, 3.7)); s.stock("Kit17", "WP_PalletStack", -294, -820, 4, y=1.05); s.stock("Kit17", "WP_PalletLean", -293.5, -812, 80, y=1.05)
for n, X, Z, yw in ( ("WP_LoadWrap", -378, -783, 80), ("WP_PalletLow", -368, -778, 40), ("WP_BoxSpill", -332, -790, 100), ("WP_Tires", -392, -768, 20), ("WP_PalletStack", -248, -772, 88), ("WP_Jack", -322, -778, 130), ("WP_Tires", -246, -802, 200)): s.stock("Kit17", n, X, Z, yw, y=TOP if keep(X, Z) else None)
s.fence_wall("Brick", (-405, -758), (-237, -758), 8.4, 14, {2: "low", 5: "gap", 8: "open", 9: "open", 11: "lean"}, seed=1)
s.fence_wall("Brick", (-237, -758), (-237, -856), 8.4, 14, {1: "low", 3: "gap", 4: "gap", 6: "low"}, seed=2, first=False)
s.fence_wall("Brick", (-405, -758), (-405, -828), 8.4, 14, {1: "gap", 4: "low"}, seed=3, first=False)
s.at(-291, -764, 8, y=TOP); s.tag = "~문짝"                                    # 하역장 철문: 한 짝은 열려 있고 한 짝은 뜯겨 누움
def gate(L=12.6, h=7.6):
    for z in (.4, h): s.tube("Metal", [(0, 0, z), (L, 0, z)], .16, seg=6)
    for x in (0, L): s.tube("Metal", [(x, 0, .2), (x, 0, h + .1)], .18, seg=6)
    for k in range(1, 13): s.tube("Metal", [(L * k / 13, 0, .4), (L * k / 13, 0, h)], .07, seg=4, cap=False)
    s.beam("Metal", (.2, 0, .6), (L - .2, 0, h - .3), .14)
s.at(-266, -757, -76, y=TOP); gate(); s.sign("noexit", (6, -.24, 5), (2.3, 0, 0), (0, 0, 1.08)); s.sign("noexit", (6, .24, 5), (-2.3, 0, 0), (0, 0, 1.08)); s.col(0, 12.6, -.2, .2, 0, 7.6)
s.at(-314, -773, 20, y=TOP + .25, tilt=RX(-87)); gate()


# ---------------- 온실 (정원 매장) ----------------
def greenhouse():
    X, Z = -222, -912; s.at(X, Z, 0, y=.5); s.tag = "~온실"; W2, L2, E, RG = 14, 24, 9.6, 16.6
    def bend(x, y, z): k = max(0, (-y - 8) / 16) ** 2 * (z / RG) ** 1.5; return V((x + 3.4 * k, y + 1.2 * k, z - 3.0 * k * (1 if x < 2 else .35)))   # 북쪽 끝이 눌려 휨
    ys = [-L2 + 8 * i for i in range(7)]; tb = lambda a, b, r=.17, k="White": s.tube(k, [bend(*(a[i] + (b[i] - a[i]) * t / 2 for i in range(3))) for t in range(3)], r, seg=5, cap=False)
    for y in ys:
        for a in (-1, 1): tb((a * W2, y, 0), (a * W2, y, E)); tb((a * W2, y, E), (0, y, RG)); s.col(a * W2 - .2, a * W2 + .2, y - .2, y + .2, 0, E)
        tb((-W2, y, E), (W2, y, E), .1)
    for i in range(6):
        y0, y1 = ys[i], ys[i + 1]
        for a in (-1, 1):
            for x, z in ((W2, 5.8), (W2, E), (W2 / 2, (E + RG) / 2)): tb((a * x, y0, z), (a * x, y1, z), .1)
        tb((0, y0, RG), (0, y1, RG), .15)
    r = random.Random(4); gl = []
    def pane(p, q, u, v):                                                   # 유리 한 장: 멀쩡 / 깨진 조각 / 없음
        P = [bend(*x) for x in (p, q, u, v)]; k = r.random()
        if k < .30: gl.append(P)
        elif k < .62: c = [P[0].lerp(P[1], r.uniform(.2, .8)), P[0].lerp(P[3], r.uniform(.25, .9))]; gl.append([P[0], c[0], c[1]]); (r.random() < .5) and gl.append([P[2], P[2].lerp(P[3], r.uniform(.2, .7)), P[2].lerp(P[1], r.uniform(.2, .8))])
    for i in range(6):
        for h in (0, 1):
            y0, y1 = ys[i] + 4 * h, ys[i] + 4 * h + 4
            for a in (-1, 1):
                for z0, z1 in ((2.4, 5.8), (5.8, E)): pane((a * W2, y0, z0), (a * W2, y1, z0), (a * W2, y1, z1), (a * W2, y0, z1))
                for t0, t1 in ((0, .5), (.5, 1)): f = lambda t: (a * W2 * (1 - t), E + (RG - E) * t); (x0, z0), (x1, z1) = f(t0), f(t1); pane((x0, y0, z0), (x0, y1, z0), (x1, y1, z1), (x1, y0, z1))
            if h == 0: tb((-W2, y1, 2.4), (-W2, y1, E), .06); tb((W2, y1, 2.4), (W2, y1, E), .06); tb((-W2, y1, E), (0, y1, RG), .06); tb((W2, y1, E), (0, y1, RG), .06)
    for P in gl: n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); s.poly("Glass", P, n); s.poly("Glass", [p - n * .04 for p in P], -n)
    for a in (-1, 1):                                                       # 아래 블록 벽 (양 끝은 문 자리 비움)
        for i in range(3): y0 = -L2 + 16 * i; s.slab("Block", a * W2 - .3, a * W2 + .3, y0 + .02, y0 + 15.98, -.3, 2.4, ch=.06, chip=.45, step=2.8, skip="-z", brk={"+z": 1.8} if (i + a) % 4 == 1 else None)
        s.col(a * W2 - .3, a * W2 + .3, -L2, L2, 0, 2.4)
        for b in (-1, 1): s.slab("Block", b * 4.2 if b > 0 else -W2 + .3, W2 - .3 if b > 0 else -4.2, a * L2 - .3, a * L2 + .3, -.3, 2.4, ch=.06, chip=.45, step=2.8, skip="-z"); s.col(b * 4.2, b * W2, a * L2 - .3, a * L2 + .3, 0, 2.4)
        for x in (-4.2, 4.2): tb((x, a * L2, 0), (x, a * L2, E), .13)
    pots = lambda x, y, z, q, k: s.lathe("Pot", [(q * .62, 0), (q * .95, q * 1.25), (q * 1.1, q * 1.25), (q * 1.1, q * 1.55), (q * .88, q * 1.55), (q * .85, q * 1.3), (0, q * 1.3)], c=(x, y, z), seg=8, M=RX(86) if k else None)
    for bx in (-10.6, -5.4, 5.4, 10.6):                                     # 나무 선반 네 줄
        for by in (-17, -8.5, 0, 8.5, 17):
            if r.random() < .22: continue
            tip = r.random() < .16; s.at(X - bx, Z + by, r.uniform(-3, 3), y=.5, up=1.3 if tip else 0, tilt=RY(80) if tip else None)
            for k in range(4): s.box("Wood", -1.7 + k * .88, -.95 + k * .88, -3.6, 3.6, 2.8, 2.95)
            for a in (-1.5, 1.5):
                for b in (-3.3, 3.3): s.box("Wood", a - .13, a + .13, b - .13, b + .13, 0, 2.8)
                s.box("Wood", a - .1, a + .1, -3.3, 3.3, .7, .95)
            s.col(-1.7, 1.7, -3.6, 3.6, 0, 2.95)
            if tip: continue
            for k in range(6):
                if r.random() < .3: continue
                x, y, q = r.uniform(-1.1, 1.1), -3 + k * 1.2, r.uniform(.42, .62); fl = r.random() < .2; pots(x, y, 2.95 + (q if fl else 0), q, fl)
                if not fl and r.random() < .55:
                    for m in range(4): a = m * 1.6 + k; s.tube("Twig" if r.random() < .5 else "Leaf", [(x, y, 2.95 + q * 1.3), (x + .35 * math.cos(a), y + .35 * math.sin(a), 3.0 + q * 2.6), (x + .8 * math.cos(a), y + .8 * math.sin(a), 2.9 + q * r.uniform(2.6, 3.6))], .035, seg=3, cap=False)
    for k in range(10): x, y = r.uniform(-3, 3), r.uniform(-20, 20); s.at(X - x, Z + y, r.uniform(0, 360), y=.5, up=.3); pots(0, 0, 0, r.uniform(.4, .7), k % 3)
    for dx, dz, sc in ((-8, -20, .9), (8.2, 12.6, .8), (8.6, -12.4, .7), (-8, 4.4, .75)): s.stock("Plaza", "WeedBush", X + dx, Z + dz, r.randrange(360), scale=sc)
    s.tag = "온실 벽"
    for a in (-1, 1): s.at(X + a * W2, Z, 0); s.foot(.5, 24, h=10)


greenhouse()
for i, (X, Z, h, f) in enumerate(((-241, -934, 9, 0), (-242, -925, 10, 0), (-241.5, -915, 8, 1), (-242, -905, 11, 0), (-203, -932, 9, 0), (-202, -922, 10, 1), (-203, -893, 8, 0))):       # 화분째 말라 죽은 나무
    s.at(X, Z, i * 50, up=1.4 if f else 0, tilt=RX(84) if f else None); s.lathe("Pot" if i % 3 else "Dark", [(1.1, 0), (1.55, 2.3), (1.7, 2.3), (1.7, 2.8), (1.4, 2.8), (1.35, 2.4), (0, 2.45)], seg=10); s.col(-1.4, 1.4, -1.4, 1.4, 0, 2.6)
    with s.sub(T_((0, 0, 2.4))): s.tree(h=h, r=.24, seed=90 + i, lean=4)
for i, (X, Z, yw) in enumerate(((-203, -912, 4), (-202.5, -903, 86), (-240.5, -893, 92))):                                                                                  # 흙 포대 팔레트
    s.stock("Kit17", "WP_PalletLow", X, Z, yw); g = s.ground(X, Z)
    for k in range(8 if i != 1 else 5): lx, lz, l = (-1.3 if k % 2 else 1.3), (-1.0 if k % 4 < 2 else 1.0), k // 4; s.at(X + lx, Z + lz, yw + R.uniform(-9, 9), y=g + 1.15 + l * .62); s.slab("Tarp" if (i + k) % 3 else "Black", -1.2, 1.2, -.85, .85, 0, .62, ch=.22, chip=.08, step=1.4)


# ---------------- 마지막 세일 천막 ----------------
def tent():
    X, Z = -114, -905; s.at(X, Z, 0, y=TOP); s.tag = "~천막"; A, C, E = 30, 16, 9.4; mast = (-18, 0, 18)
    def top(x, y):
        p = max(math.exp(-(abs(x - m) / 8.5) ** 1.15 - (abs(y) / 9.5) ** 1.15) for m in mast); sag = .8 * math.sin(math.pi * (x / A + 1) * 3.5) ** 2 * (abs(y) / C); drop = max(0, (x - 12) / 18) * max(0, (y - 3) / 13) * 5.4   # 서쪽 앞 모서리는 기둥이 빠져 처짐
        return E + 9.6 * p - .5 * (1 - abs(y) / C) - sag * .5 - drop
    hole = lambda i, j: nz(i, j, .37, 9) > .33 or (i, j) in ((3, 2), (3, 3), (4, 3), (20, 6))
    s.cloth("Canvas", lambda u, v: ((u * 2 - 1) * A, (v * 2 - 1) * C, top((u * 2 - 1) * A, (v * 2 - 1) * C)), 24, 12, skip=hole, uv=stripe(0, 12))
    for m in mast: s.tube("Wood", [(m, 0, 0), (m, 0, 19.2)], .34, seg=7); s.col(m - .35, m + .35, -.35, .35, 0, 18)
    for k in range(9):
        x = -A + 7.5 * k
        for b in (-1, 1):
            z = top(x, b * C)
            if k == 8 and b > 0: s.tube("Metal", [(x - 1, 20, .15), (x - 9, 23, .15)], .13, seg=5); continue
            s.tube("Metal", [(x, b * C, 0), (x, b * C, z)], .13, seg=5); s.tube("Dark", [(x, b * C, z), (x, b * (C + 4.4), 0)], .035, seg=3, cap=False); s.col(x - .15, x + .15, b * C - .15, b * C + .15, 0, z)
    for a in (-1, 1):
        for y in (-8, 0, 8): z = top(a * A, y); s.tube("Metal", [(a * A, y, 0), (a * A, y, z)], .13, seg=5); s.tube("Dark", [(a * A, y, z), (a * (A + 4.4), y, 0)], .035, seg=3, cap=False); s.col(a * A - .15, a * A + .15, y - .15, y + .15, 0, z)
    for k in range(16):                                                    # 가장자리에 늘어진 자락
        for b in (-1, 1):
            if (k * 7 + b) % 5 in (0, 2): continue
            x0, x1 = -A + 3.75 * k, -A + 3.75 * (k + 1); d = 1.5 + 1.5 * abs(nz(k, b, .7, 3)); s.cloth("Canvas", lambda u, v: (x0 + (x1 - x0) * u, b * (C + .02 + .25 * v * math.sin(u * 5 + k)), top(x0 + (x1 - x0) * u, b * C) - d * v * (1 + .3 * math.sin(u * 3.1))), 2, 2, uv=lambda i, j, a, b, k=k: ((k % 2) * .25 + .006 + .119 * a, b * .1 + .3))
    with s.sub(T_((-A - .35, 0, 7.4)) @ RZ(-90) @ RY(2)):                    # 큰길 쪽(동쪽) 현수막
        bu = SIGN["sale"]; n = 12; f = lambda i, j: V((-10 + 20 * i / n, .16 * math.sin(i * 1.1), 2.35 - 4.7 * j / 2 - .5 * math.sin(math.pi * i / n) - (max(0, i / n - .75) * 4) ** 2 * 1.4))
        for i in range(n):
            for j in range(2):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; P = [f(*a) for a in q]; s.poly("Sign", P, (0, -1, 0), [(bu[0] + (bu[2] - bu[0]) * a / n, bu[3] + (bu[1] - bu[3]) * b / 2) for a, b in q]); s.poly("Canvas", [p + V((0, .06, 0)) for p in P], (0, 1, 0), [(.3 + .15 * a / n, b * .1 + .2) for a, b in q])
    r = random.Random(12)

    def rack(X, Z, yaw, fall, seed):                                       # 옷걸이: 철봉에 옷
        q = random.Random(seed); s.at(X, Z, yaw, y=TOP, up=.3 if fall else 0, tilt=RX(82) if fall else None); L = 4.2; s.tube("Metal", [(-L, 0, 5.6), (L, 0, 5.6)], .09, seg=5)
        for a in (-L, L): s.tube("Metal", [(a, 0, .2), (a, 0, 5.6)], .09, seg=5); s.tube("Metal", [(a, -1.2, .15), (a, 1.2, .15)], .09, seg=5)
        x = -L + .5
        while x < L - .4:
            if q.random() < .62:
                k = q.choice(("Cloth", "ClothB", "ClothC", "Black", "ClothB", "ClothC")); h, w = q.uniform(2.0, 3.6), q.uniform(.75, 1.05); t = q.uniform(-.25, .25); s.poly(k, [(x + t * .2, -w * .45, 5.35), (x + t * .2, w * .45, 5.35), (x + t, w, 5.0 - h), (x + t, -w, 5.0 - h)], (1, 0, 0)); s.poly(k, [(x + t * .2 + .1, -w * .45, 5.35), (x + t * .2 + .1, w * .45, 5.35), (x + t + .22, w, 5.0 - h), (x + t + .22, -w, 5.0 - h)], (1, 0, 0)); s.poly(k, [(x + t * .2 - .04, -w * .45, 5.35), (x + t * .2 - .04, w * .45, 5.35), (x + t - .06, w, 5.0 - h), (x + t - .06, -w, 5.0 - h)], (-1, 0, 0))
            x += q.uniform(.32, .6)
        if not fall: s.col(-L, L, -.8, .8, 0, 5.6); s.tag = "옷걸이"; s.foot(L, 1.2, h=6)
    for i, (dx, dz, yw, f) in enumerate(((-22, -9, 4, 0), (-11, -9.5, -3, 0), (9, -9, 6, 0), (21, -8, -8, 1), (-22, 8.6, 2, 0), (-9, 9, 12, 1), (8, 9.5, -4, 0))): rack(X + dx, Z + dz, yw, f, 30 + i)
    for i, (dx, dz, yw, f) in enumerate(((-12, 0, 90, 0), (8.5, 0, 88, 0), (24, 2, 70, 1))):                                  # 진열대와 상자
        s.at(X + dx, Z + dz, yw, y=TOP, up=2.2 if f else 0, tilt=RX(96) if f else None); s.box("Board", -3.6, 3.6, -1.6, 1.6, 2.9, 3.1)
        for a in (-3.2, 3.2):
            for b in (-1.3, 1.3): s.beam("Metal", (a, b, 0), (a * .92, b, 2.9), .14)
        if not f:
            s.tag = "진열대"; s.foot(3.6, 1.6, h=4); s.col(-3.6, 3.6, -1.6, 1.6, 0, 3.1)
            for k in range(5): x, w, h = -2.7 + k * 1.35, r.uniform(.4, .6), r.uniform(.5, 1.1); s.box("Box", x - w, x + w, -w, w, 3.1, 3.1 + h, RZ(r.uniform(-14, 14)))
    s.stock("Kit16", "AB_Clothes", X - 4, Z + 5, 30, y=TOP); s.stock("Kit16", "AB_Clothes", X + 16, Z - 3.6, 200, y=TOP); s.stock("Kit17", "WP_BoxSpill", X + 14, Z + 6, 140, y=TOP); cart(X - 17, Z + 3.4, 250); cart(X + 1.5, Z - 6.4, 130, fall=88)


def fallen_tent(X, Z, yaw):                                                 # 주저앉은 작은 천막
    s.at(X, Z, yaw, y=TOP); s.tag = "~무너진 천막"; A, C = 17, 12; P = [(-9, -3, 8.6, 5), (6, 4, 5.4, 4.5), (13, -6, 3.2, 3.5), (-3, 7, 2.6, 4)]
    f = lambda x, y: .28 + max([h * math.exp(-(math.hypot(x - a, y - b) / w) ** 1.25) for a, b, h, w in P]) + .5 * max(0, MN.noise(V((x * .28, y * .28, 5)))) + .12 * math.sin(x * 1.3 + y * .7)
    s.cloth("Canvas", lambda u, v: ((u * 2 - 1) * A + 1.4 * MN.noise(V((v * 5, u * 2, 1))), (v * 2 - 1) * C + 1.6 * MN.noise(V((u * 6, v * 2, 7))), f((u * 2 - 1) * A, (v * 2 - 1) * C)), 24, 16, skip=lambda i, j: MN.noise(V((i * .3, j * .3, 2.2))) > .40, uv=plain(16))
    for a, b, h, w in P[:3]: s.tube("Wood", [(a + 1.2, b + .5, 0), (a, b, h + .7)], .24, seg=6)
    s.tube("Metal", [(-20, -9, .15), (-12, -14, .15)], .13, seg=5); s.tube("Metal", [(17, 9, .15), (20, 2, .15)], .13, seg=5)
    s.col(-12, -6, -6, 0, 0, 5); s.col(3, 9, 1, 7, 0, 3.4)
    with s.sub(T_((-2, -13.2, .45)) @ RZ(7) @ RX(-4)): s.box("Metal", -5.6, 5.6, -1.35, 1.35, -.1, .05); s.sign("sale", (0, 0, .13), (5.4, 0, 0), (0, 1.25, 0))
    s.foot(10, 8, h=6)


tent(); fallen_tent(-118, -852, 14)
s.fence_wall("Brick", (-50, -962), (-50, -794), 3.4, 14, {1: "low", 3: "open", 4: "open", 7: "gap", 10: "low"}, seed=6, t=.5)
s.lamp(-150, -884, 20, y=TOP, lean=3); s.lamp(-74, -872, 100, y=TOP); s.lamp(-190, -870, 60, lean=-4)
for X, Z, yw in ((-66, -930, 90), (-66, -880, 84), (-170, -905, -88)): s.stock("Plaza", "Bench", X, Z, yw, half=(3.1, 1.2), y=TOP if keep(X, Z) else None)


# ---------------- 풀과 마른 나무 ----------------
for i, (X, Z, h, sn) in enumerate(((-396, -950, 24, None), (-392, -880, 22, None), (-396, -905, 20, .5), (-176, -968, 23, None), (-88, -790, 25, None), (-150, -790, 21, .6), (-208, -790, 23, None))): s.at(X, Z, i * 70); s.tag = "마른 나무"; s.foot(1, 1, h=20); s.tree(h=h, r=h * .036, seed=140 + i, lean=R.uniform(3, 9), snap=sn); s.col(-.85, .85, -.85, .85, 0, 12)
nw = 0
for _ in range(1500):
    X, Z = R.uniform(-402, -56), R.uniform(-1106, -764); n = nz(X, Z, .05, 21)
    if n < .14 or nw > 105: continue
    if (-358 < X < -288 and -956 < Z < -829) or (-181 < X < -73 and -1050 < Z < -982): continue
    k = keep(X, Z)
    if k and R.random() < .72: continue
    if any(abs(X - r[1]) < max(r[4], r[5]) and abs(Z - r[2]) < max(r[4], r[5]) for r in s.rects if not r[0].startswith("~")): continue
    s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A", "RG_Tuft_A")), X, Z, R.randrange(360), scale=R.uniform(1, 1.8), y=TOP - .03 if k else None); nw += 1
for X, Z in ((-396, -930), (-394, -860), (-244, -870), (-190, -944), (-60, -800), (-176, -800), (-215, -776), (-398, -838)): s.stock("Plaza", "WeedBush", X, Z, R.randrange(360))

s.finish(); s.zfix(); s.zcheck(); s.check(KEEP, ignore=("DeptStore", "HT 탑")); s.plan(-420, -40, -1120, -740, keep=KEEP)
CTX = ((-358, -288, .5, 80, -955, -830), (-179, -75, .5, 140, -1048, -984))
CAMS = {"a": ((-405, 14, -1120), (-300, 6, -1010), 22), "b": ((-262, 7, -1062), (-340, 6, -1030), 22), "c": ((-235, 9, -1040), (-196, 8, -1016), 20), "d": ((-300, 8, -764), (-352, 8, -812), 20), "e": ((-222, 7, -956), (-222, 7, -905), 20), "f": ((-60, 8, -925), (-116, 8, -900), 20), "g": ((-226, 150, -720), (-226, 0, -940), 22), "h": ((-90, 6, -905), (-130, 6, -902), 18)}
A = args()
if "export" in A: s.export(dict(folder="Town2_Z_Dept", replace=[]))
if "prev" in A: s.preview(CAMS, [a for a in A if len(a) == 1], ctx=CTX)
