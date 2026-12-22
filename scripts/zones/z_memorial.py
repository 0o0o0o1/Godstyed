# 구역 3: 추모 앞마당 (2026-12-23). 광장에서 절벽 계단까지 이어진 길 + 추모식이 열리다 끊긴 자리.
exec(open(r"D:/god/scripts/zones/zkit.py", encoding="utf-8").read())
s = Zone("memorial", -10, -1735, 24.5, seed=33, chunk=125); R = s.rng; TOP = 25.1
KEEP = [("계단 앞", -74, -50, -1880, -1845), ("큰길", -74, -50, -1846, -1672), ("시청 쪽", 104, 130, -1800, -1590), ("병원 쪽", -160, -132, -1800, -1590), ("의자 사잇길", 14, 26, -1792, -1700)]


# ---------------- 바닥: 큰길(계단 입구 x −62) + 가로지르는 길 + 추모식 자리 ----------------
def keep(X, Z):
    n = MN.noise(V((X * .045, Z * .045, 2.2))) * 9 + MN.noise(V((X * .14, Z * .14, 7))) * 4
    main = -80 < X < -44 and Z < -1670; cross = abs(Z + 1712 + 5 * math.sin(X * .02)) < 11 + n * .6 and -46 < X < 74; plz = -22 < X < 62 and -1806 + n < Z < -1720 - n * .3
    hole = MN.noise(V((X * .055, Z * .055, 11.7))) > .36 and not (-72 < X < -52 and Z > -1700)
    if main: return not (hole and abs(X + 62) > 6) and not ((X < -75 or X > -49) and n > 5.5)
    return (cross or plz or (-80 < X < 78 and Z > -1680 + n * .8)) and not hole


topf = lambda X, Z: TOP - .42 * max(0, min(1, (-1848 - Z) / 26))
s.paving("Pave", -85, 80, -1880, -1670, 5, topf, keep, sunk=.09, lock=lambda X, Z: Z > -1671 or Z < -1879)
s.at(0, -1670.6, 0, y=TOP)                                                 # 옛 광장과 만나는 돌 띠 (무늬 이음새 가림)
for i in range(16):
    if i in (4, 11): continue
    x = -75 + i * 10; s.at(x, -1670.4, R.uniform(-.6, .6), y=TOP - .55); s.slab("Stone", -4.9, 4.9, -.65, .65, 0, .62 + R.uniform(-.03, .06), ch=.05, chip=.25, step=3.3, skip="-z")


# ---------------- 부서진 기념비 (광장 한가운데, 임시 상자와 같은 자리·크기) ----------------
def monument():
    X, Z = 0, -1611; s.at(X, Z, 0, y=TOP - .1); s.tag = "기념비"; s.foot(10.6, 10.6, h=32)
    for i, (r, z0, z1) in enumerate(((10.4, 0, 1.0), (8.6, 1.0, 1.9), (6.9, 1.9, 2.8))): s.slab("Stone", -r, r, -r, r, z0, z1, ch=.10, chip=.55, step=2.6, skip="-z"); s.col(-r, r, -r, r, z0, z1)
    s.slab("Stone", -4.9, 4.9, -4.9, 4.9, 2.8, 3.5, ch=.14, chip=.3, step=2.6, skip="-z"); s.slab("Stone", -4.2, 4.2, -4.2, 4.2, 3.5, 9.6, ch=.10, chip=.35, step=2.0, skip="-z+z"); s.slab("Stone", -4.8, 4.8, -4.8, 4.8, 9.6, 10.5, ch=.16, chip=.5, step=2.4); s.slab("Stone", -3.5, 3.5, -3.5, 3.5, 10.5, 11.3, ch=.12, chip=.4, step=2.3, skip="-z")
    s.col(-4.8, 4.8, -4.8, 4.8, 2.8, 10.5)
    tp = lambda p: V((p.x * (1 - (p.z - 11) * .0135), p.y * (1 - (p.z - 11) * .0135), p.z))
    s.slab("Stone", -2.75, 2.75, -2.75, 2.75, 11.3, 29.5, ch=.12, chip=.45, step=1.8, brk={"+z": 7.5}, skip="-z", taper=tp); s.col(-2.7, 2.7, -2.7, 2.7, 10.5, 25)
    with s.sub(T_((0, 0, 24)) @ RY(-90)): s.rebar(0, -1.6, 1.6, -1.6, 1.6, 7, 4.6, 5)
    for a in (0, 90, 180, 270):                                             # 네 면 동판 (한 장은 떨어져 나감)
        with s.sub(RZ(a)):
            if a == 180: s.box("Dark", -2.9, 2.9, -4.24, -4.19, 4.6, 8.8)
            else: s.box("Bronze", -3.0, 3.0, -4.42, -4.18, 4.4, 9.0, skip="+y"); s.sign("plaque", (0, -4.47, 6.7), (2.8, 0, 0), (0, 0, 2.12))
            s.box("Stone", -2.05, 2.05, -2.62, -2.52, 13.2, 13.5); s.box("Stone", -1.95, 1.95, -2.58, -2.46, 16.6, 16.9)
    s.at(9.2, -1604.6, 28, y=TOP + .25, tilt=RX(-76)); s.box("Bronze", -3, 3, -.12, .12, 0, 4.6); s.sign("plaque", (0, -.17, 2.3), (2.8, 0, 0), (0, 0, 2.1))
    # 부러져 떨어진 윗동 (세 도막)
    s.at(15.4, -1596.6, 128, y=TOP + 1.7, tilt=RY(3) @ RX(9)); s.tag = "윗동"; s.foot(5.4, 2.6); s.slab("Stone", -5.2, 5.2, -1.95, 1.95, -1.9, 1.9, ch=.12, chip=.6, step=1.8, brk={"-x": 2.6, "+x": 1.8}); s.rebar(-4.0, -1.2, 1.2, -1, 1, 1, .1, 3); s.col(-4.8, 4.8, -1.9, 1.9, -1.9, 1.9)
    with s.sub(RZ(180)): s.rebar(3.6, -1.3, 1.3, -1.1, 1.1, 6, 3.4, 9)
    s.at(22.4, -1588.6, 146, y=TOP + 1.2, tilt=RX(-24)); s.tag = "꼭대기"; s.foot(3.2, 2.2); s.slab("Stone", -2.6, 1.2, -1.7, 1.7, -1.6, 1.6, ch=.1, chip=.6, step=1.6, brk={"-x": 1.2}); s.col(-2.4, 2.8, -1.6, 1.6, -1.6, 1.6)
    A, B = [(1.2, y, z) for y, z in ((-1.7, -1.6), (1.7, -1.6), (1.7, 1.6), (-1.7, 1.6))], (4.2, .1, .1)
    for i in range(4): a, b = V(A[i]), V(A[(i + 1) % 4]); s.poly("Stone", [a, b, B], (a + b) / 2 - V((1.2, 0, 0)) + V((.8, 0, 0)))
    s.rubble(11, -1602, 26, 7, "Stone", (.25, .95), 2); s.rubble(-6, -1599.5, 9, 4, "Stone", (.2, .6), 4); s.rubble(20, -1592, 12, 4, "Stone", (.2, .7), 6)
    # 앞쪽(광장으로 올라오는 쪽)에 놓인 초·꽃·사진
    for i, (x, sp) in enumerate(((-5.5, 1.5), (.5, 1.9), (5.6, 1.0))): s.candles(x, -1599.2, 15, (sp, .55), 20 + i, y=TOP)
    for i in range(13): s.bouquet(-8 + i * 1.25 + R.uniform(-.4, .4), -1598 + R.uniform(-.7, 1.0), R.uniform(130, 230), y=TOP, seed=i)
    for i in range(9): frame(-7.4 + i * 1.75 + R.uniform(-.3, .3), -1599.85, 180 + R.uniform(-16, 16), TOP + .9 - .9, .9 + R.random() * .35)


def frame(X, Z, yaw, y, h=1.1, lean=-14):                                  # 세워 둔 사진 액자 (앞 = 보는 쪽)
    w = h * .82; s.at(X, Z, yaw, y=y, tilt=RX(lean)); s.box("Wood", -w / 2, w / 2, 0, .09, 0, h, skip="+y"); s.atlas("Photo", (0, -.05, h / 2), (w / 2 - .09, 0, 0), (0, 0, h / 2 - .09))


monument()


# ---------------- 화단과 마른 가로수 ----------------
def planter(X, Z, yaw, tree=None, broken=False, seed=0, L=6.2, w=2.7):
    s.at(X, Z, yaw); s.tag = "화단"; s.foot(L + .1, w + .1); q = .62; h = 2.35
    s.slab("Conc", -L, L, -w, -w + q, -.5, h, ch=.09, chip=.5, step=2.4, skip="-z"); s.slab("Conc", -L, -L + q, -w + q, w - q, -.5, h, ch=.09, chip=.5, step=2.2, skip="-z-y+y"); s.slab("Conc", L - q, L, -w + q, w - q, -.5, h, ch=.09, chip=.6, step=2.2, skip="-z-y+y")
    if broken:
        s.slab("Conc", -L, -.6, w - q, w, -.5, h, ch=.09, chip=.6, step=2.2, brk={"+x": 1.6}, skip="-z"); s.rebar(-1.2, w - .5, w - .15, .3, 1.8, 3, 1.6, seed)
        s.slab("Conc", .4, L - .4, -.3, .3, 0, 2.2, T_((.5, w + 1.3, -.1)) @ RX(-78) @ RZ(4), ch=.09, chip=.7, step=2.0, brk={"-x": 1.4})
    else: s.slab("Conc", -L, L, w - q, w, -.5, h, ch=.09, chip=.5, step=2.4, skip="-z")
    n, m = 10, 5; o = R.random() * 30                                       # 흙
    zf = lambda a, b: 1.75 + .5 * MN.noise(V((a * .5, b * .5, o))) + .22 * math.sin(math.pi * (b + w) / (2 * w)) - ((max(0, 1 - math.hypot(a - 2.4, b - w) / 3.4) * 1.6) if broken else 0)
    G = [[(-L + q + (2 * L - 2 * q) * i / n, -w + q + (2 * w - 2 * q + (.5 if broken else 0)) * j / m) for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n): p = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; s.poly("Soil", [(a, b, zf(a, b)) for a, b in p], (0, 0, 1))
    if broken: s.rock("Soil", (3.4, 2.6, .95), T_((2.6, w + 1.0, -.1)), sub=2, seed=seed, cuts=2, rough=.3, bury=.1)
    s.col(-L, L, -w, w, -.5, h)
    if tree:
        s.at(X + tree[0] * math.cos(rad(yaw)), Z - tree[0] * math.sin(rad(yaw)), R.uniform(0, 360), y=s.ground(X, Z) + 1.6); s.tree(h=tree[1], r=tree[1] * .036, seed=seed, lean=R.uniform(2, 9), snap=tree[2] if len(tree) > 2 else None); s.col(-tree[1] * .04, tree[1] * .04, -tree[1] * .04, tree[1] * .04, 0, 11)
    for _ in range(3):
        a, b = R.uniform(-L + 1, L - 1), R.uniform(-1.4, 1.4); c, d = math.cos(rad(yaw)), math.sin(rad(yaw)); s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Tuft_A")), X + a * c + b * d, Z - a * d + b * c, R.randrange(360), y=s.ground(X, Z) + 1.8, scale=1.25)


for i, (X, Z, yw, tr, br) in enumerate(((-86, -1692, 90, (0, 24), 0), (-87, -1728, 91, (-1, 27), 0), (-86, -1764, 88, None, 1), (-88, -1803, 93, (1, 22), 0), (-86, -1838, 90, (0, 25, .55), 0),
                                        (-38, -1744, 90, (1, 25), 0), (-37, -1782, 87, (0, 28), 1), (-39, -1822, 92, None, 0), (-38, -1857, 90, (-1, 23), 0),
                                        (84, -1690, 4, (0, 23), 0), (-30, -1688, -3, None, 0))): planter(X, Z, yw, tr, br, seed=40 + i)
# 뿌리째 넘어진 가로수 (큰길 서쪽 화단 옆, 길은 안 막음)
s.at(-101, -1776, 64, up=1.5, tilt=RY(82)); s.tree(h=26, r=.95, seed=71, lean=0); s.tag = "쓰러진 나무"; s.at(-111, -1781, 64); s.foot(11, 1.4, h=3); s.at(-101, -1776, 64); s.col(-22, 0, -.9, .9, .2, 2.2); s.at(-100.6, -1775.8, 64, up=.5); s.rock("Soil", (1.6, 2.9, 2.8), sub=2, seed=5, cuts=3, rough=.45, bury=.2)


# ---------------- 추모식 자리: 의자, 무대 겸 제단, 현수막, 화환 ----------------
def chair(X, Z, yaw, st, seed):
    r = random.Random(seed); y = TOP if keep(X, Z) else s.ground(X, Z); T = None; up = 0
    if st == "back": T = RX(-86 + r.uniform(-4, 4)); up = .32
    elif st == "side": T = RY(r.choice((-1, 1)) * 88); up = .82
    elif st == "front": T = RX(100); up = 1.2
    s.at(X, Z, yaw, y=y, up=up, tilt=T); k = "Seat" if r.random() < .8 else "Red"
    s.box(k, -.82, .82, -.8, .72, 1.72, 1.84); s.box(k, -.82, .82, .74, .83, 2.5, 3.5, RX(-7))
    for a in (-.8, .8): s.beam("Dark", (a, -.95, 0), (a, .98, 3.45), .1); s.beam("Dark", (a * .86, .95, 0), (a * .86, -.55, 1.72), .1)
    s.beam("Dark", (-.8, -.55, .72), (.8, -.55, .72), .08)
    if st == "up": s.col(-.85, .85, -.85, .95, 0, 1.85); s.tag = "~의자"; s.foot(.9, 1)
    if st == "up" and r.random() < .22: s.at(X, Z, yaw, y=y); s.quad("Paper", (r.uniform(-.2, .2), 0, 1.90), (.3, .06, 0), (-.08, .4, 0), (.01, .01, .24, .24), (0, 0, 1))


CX = 20
for row in range(7):
    for c in range(12):
        a = c % 6; side = -1 if c < 6 else 1; X = CX + side * (7.6 + a * 2.75) + R.gauss(0, .16); Z = -1789 + row * 5.0 + a * a * .11 + R.gauss(0, .2); f = MN.noise(V((X * .08, Z * .08, 4.4))) + (.25 if a < 2 else 0) + R.uniform(-.3, .3)
        if R.random() < .12 or (side > 0 and row > 4 and a > 3): continue
        st = "up" if f < .30 else R.choice(("back", "side", "back", "front")); push = 0 if st == "up" else R.uniform(-1.6, 1.6)
        chair(X + push, Z + (R.uniform(-1, 1.6) if st != "up" else 0), side * -a * 1.6 + R.gauss(0, 5 if st == "up" else 50), st, row * 20 + c)
for i, (X, Z, yw) in enumerate(((36, -1748, 70), (3, -1740, 200), (-12, -1752, 320), (47, -1769, 120), (24.5, -1746, 15))): chair(X, Z, yw, ("side", "back")[i % 2], 300 + i)


def stage():
    X, Z = CX, -1813; s.at(X, Z, 180, y=TOP - .3); s.tag = "무대"; s.foot(16.2, 7.2, h=16); H = 2.7
    for i in range(29):                                                     # 널빤지 (몇 장은 빠지고 들림)
        x = -15.4 + i * 1.1
        if i in (6, 7, 21): continue
        k = .05 * R.uniform(-1, 1); s.box("Wood", x - .5, x + .5, -7 + R.uniform(-.12, .12), 7 + R.uniform(-.1, .1), H - .22 + k, H + k, RZ(R.uniform(-.25, .25)))
    s.box("Wood", -9.1, -8.2, -3, 6.4, 0, .2, T_((0, 0, H + .1)) @ RY(9) @ RZ(6))
    for y in (-6.6, 0, 6.6): s.box("Rust", -15.8, 15.8, y - .16, y + .16, H - .62, H - .24)
    for x in (-15.4, -7.7, 0, 7.7, 15.4):
        for y in (-6.6, 6.6): s.box("Rust", x - .16, x + .16, y - .16, y + .16, 0, H - .6)
    for a, b in (((-15.4, -6.6), (-7.7, -6.6)), ((7.7, -6.6), (15.4, -6.6)), ((15.4, -6.6), (15.4, 6.6))): s.beam("Rust", (*a, .2), (*b, H - .7), .14)
    for i in range(5):                                                      # 앞자락 검은 천 (찢김)
        x0 = -15.6 + i * 6.3
        if i == 3: continue
        P = [(x0 + 6.0 * k / 6, -7.12 - .18 * math.sin(k * 2.2 + i), 0) for k in range(7)]
        for k in range(6): a, b = V(P[k]), V(P[k + 1]); lo = lambda q: .15 + .8 * max(0, MN.noise(V((q.x * .5, i, 3))) + .1); s.poly("Black", [a + V((0, .1, H - .2)), b + V((0, .1, H - .2)), b + V((0, 0, lo(b))), a + V((0, 0, lo(a)))], (0, -1, 0)); s.poly("Black", [a + V((0, .13, H - .2)), b + V((0, .13, H - .2)), b + V((0, .03, lo(b))), a + V((0, .03, lo(a)))], (0, 1, 0))
    s.col(-15.8, 15.8, -7.1, 7.1, 0, H)
    for k in range(4): s.box("Wood", 3.4, 8.6, -7.3 - 1.0 * (k + 1), -7.3 - 1.0 * k + .05, 0, H - .62 * (k + 1)); s.col(3.4, 8.6, -7.3 - (k + 1), -7.3 - k, 0, H - .62 * (k + 1))
    s.tag = "무대 계단"; s.at(X - 6, Z + 9.3, 180, y=TOP - .3); s.foot(2.8, 2.1, h=3); s.at(X, Z, 180, y=TOP - .3)
    # 뒤 틀 + 현수막 (오른쪽 끈이 끊겨 처짐)
    for x in (-14.6, 14.6):
        for d in (-.45, .45): s.tube("Metal", [(x + d, 6.0, H), (x + d, 6.0, 17.4)], .13, seg=5); s.tube("Metal", [(x, 6.0 + d, H), (x, 6.0 + d, 17.4)], .13, seg=5)
        for k in range(8): z = H + .4 + k * 1.8; s.beam("Metal", (x - .45, 6, z), (x + .45, 6, z + 1.6), .09); s.beam("Metal", (x, 5.55, z), (x, 6.45, z + 1.6), .09)
        s.col(x - .6, x + .6, 5.4, 6.6, H, 17.4)
    for z in (16.6, 17.4): s.tube("Metal", [(-15, 6.0, z), (15, 6.0, z)], .13, seg=5)
    for k in range(16): x = -14.4 + k * 1.8; s.beam("Metal", (x, 6, 16.6), (x + 1.75, 6, 17.4), .08)
    n, m = 22, 5; bu = SIGN["banner"]; BF = lambda i, j: V((-13.2 + 26.4 * i / n + .5 * max(0, i / n - .72) * 6 * (j / m), 5.55 - .30 * math.sin(i * 1.1 + j * .6) * (j / m) - .25 * math.sin(i * .5), 16.3 - 3.9 * j / m - .35 * math.sin(math.pi * i / n) - (max(0, i / n - .70) / .30) ** 1.6 * 7.2 * (.72 + .28 * j / m)))
    for i in range(n):
        for j in range(m):
            if (i, j) in ((15, 4), (16, 4), (16, 3), (4, 4), (21, 4), (20, 4)): continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; uv = [(bu[0] + (bu[2] - bu[0]) * a / n, bu[3] + (bu[1] - bu[3]) * b / m) for a, b in q]; P = [BF(*a) for a in q]; s.poly("Sign", P, (0, -1, 0), uv); s.poly("Black", [p + V((0, .04, 0)) for p in P], (0, 1, 0))
    s.tube("Dark", [(-13.2, 5.5, 16.3), (-14.5, 5.9, 17.0)], .05, seg=3); s.tube("Dark", [(14.4, 5.9, 17.0), (14.0, 5.7, 14.2), (13.8, 5.5, 12.8)], .05, seg=3)
    # 제단 3단 + 사진 액자·초·꽃
    for i, (d, z1) in enumerate(((4.6, 1.3), (3.1, 2.6), (1.6, 3.9))): s.box("Black", -9.6 + i * .5, 9.6 - i * .5, 5.0 - d, 5.0, H + z1 - 1.3, H + z1); s.box("Petal", -9.7 + i * .5, 9.7 - i * .5, 5.0 - d - .04, 5.0 - d + .5, H + z1, H + z1 + .05)
    s.col(-9.6, 9.6, .4, 5, H, H + 3.9)
    base = TOP - .3 + H
    for lv, (yy, z1) in enumerate(((.9, 1.3), (2.35, 2.6), (3.9, 3.9))):
        for i in range(11 - lv):
            if R.random() < .16: continue
            lx = -8.6 + lv * .5 + i * 1.72 + R.uniform(-.2, .2); frame(X - (-lx) * -1 if False else X + lx, Z - yy - R.uniform(0, .2), 180 + R.uniform(-9, 9), base + z1 + .05, R.uniform(1.0, 1.45))
    for i in range(16): s.candles(X + R.uniform(-9, 9), Z - R.choice((.62, 2.1)), 1, (.1, .05), 200 + i, y=base + R.choice((1.3, 1.3)) if False else base + 1.35, big=.9) if i % 2 else s.bouquet(X + R.uniform(-9, 9), Z + 1.0 + R.uniform(-.6, .8), R.uniform(150, 210), y=base, seed=60 + i)
    # 넘어진 연단, 마이크, 스피커 두 무더기
    s.at(X + 9.6, Z + 3.4, 205, y=base + .95, tilt=RX(-84)); s.box("Wood", -1.3, 1.3, -.95, .95, 0, 3.7); s.box("Wood", -1.55, 1.55, -1.2, 1.1, 3.7, 3.9, RX(-10)); s.quad("Sign", (0, -1.0, 2.1), (1.05, 0, 0), (0, 0, .82), SIGN["plaque"]); s.col(-1.4, 1.4, -1, 1, 0, 3.9)
    s.at(X + 4.5, Z + 4.6, 30, y=base); s.lathe("Dark", [(.6, 0), (.55, .12), (.06, .2), (.06, .3)], seg=8); s.tube("Dark", [(0, 0, .2), (.1, 0, 4.2), (.55, 0, 4.9)], .05, seg=4); s.lathe("Dark", [(.0, 0), (.14, .06), (.14, .34), (0, .42)], c=(.55, 0, 4.9), seg=6)
    for sx in (-1, 1):
        s.at(X + sx * 20.5, Z + 3.5, 180 - sx * 14, y=s.ground(X + sx * 20.5, Z + 3.5)); s.tag = "스피커"; s.foot(1.9, 1.7, h=9)
        for k in range(2):
            T = T_((.15 * k, 0, 4.1 * k)) @ RZ(5 * k); s.box("Dark", -1.7, 1.7, -1.5, 1.5, 0, 4.0, T)
            with s.sub(T @ T_((0, -1.51, 1.7)) @ RX(90)): s.lathe("Rubber", [(1.25, 0), (1.3, .1), (1.1, .1), (.35, -.35), (0, -.25)], seg=14)
            with s.sub(T @ T_((0, -1.51, 3.35)) @ RX(90)): s.lathe("Seat", [(.42, 0), (.42, .08), (0, .02)], seg=8)
        s.col(-1.8, 1.8, -1.6, 1.6, 0, 8.1)

    s.under.append([X - 17, X + 17, Z - 8, Z + 13])


stage()


def wreath(X, Z, yaw, fall=None, seed=0):                                  # 근조 화환: 세 발 받침 + 꽃 고리 두 단 + 리본
    r = random.Random(seed); y = TOP if keep(X, Z) else s.ground(X, Z); s.at(X, Z, yaw, y=y, up=.35 if fall else 0, tilt=RX(fall) if fall else RX(-6)); s.tag = "화환"
    for a, b in (((-1.5, -.4, 0), (-.2, .2, 7.8)), ((1.5, -.4, 0), (.2, .2, 7.8)), ((0, 2.3, 0), (0, .25, 7.2))): s.beam("Wood", a, b, .16, .1)
    s.beam("Wood", (-1.2, -.25, 1.7), (1.2, -.25, 1.7), .16, .1)
    for cz, R0, r0, k in ((6.0, 1.7, .5, "Petal"), (2.75, 1.3, .42, r.choice(("Flower", "Petal")))):
        n = 15 if R0 > 1.5 else 12; s.tube("Leaf", [(R0 * math.cos(2 * math.pi * i / n), -.3, cz + R0 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], r0 * .72, seg=5, cap=False)
        for i in range(n):
            if r.random() < .12: continue                                  # 말라 떨어진 자리
            a = 2 * math.pi * (i + r.uniform(-.2, .2)) / n; q = R0 + r.uniform(-.12, .14); s.bloom("Flower" if (i + seed) % 5 == 0 else k, (q * math.cos(a), -.5 - r.random() * .12, cz + q * math.sin(a)), r0 * r.uniform(.85, 1.2))
    for sx in (-1, 1): s.quad("Sign", (sx * .52, -1.02, 3.6), (.36, 0, 0), (sx * .22, .12, 2.1), SIGN["sash"], (0, -1, 0))
    if not fall: s.col(-1.8, 1.8, -.8, 1.6, 0, 7); s.foot(1.9, 1.3)


for i, (X, Z, yw, f) in enumerate(((-5.5, -1808, 170, None), (-10.6, -1805.6, 163, None), (-15.8, -1801.5, 156, -88), (45.8, -1807.6, 191, None), (51, -1805, 198, None), (55.4, -1800, 204, 86), (59.5, -1795.5, 214, None))): wreath(X, Z, yw, f, i)


# ---------------- 실종자 벽 (동쪽, 지그재그) ----------------
def wall(X, Z, yaw, seed, L=6.6, h=9.4, lean=0, brk=None, dense=1.0, crush=False):
    r = random.Random(seed); s.at(X, Z, yaw, up=-.3, tilt=RX(lean)); s.tag = "실종자 벽"; s.foot(L + .2, 1.5, h=10); s.slab("Conc", -L, L, -.62, .62, 0, h, ch=.09, chip=.55, step=2.2, brk=brk, skip="-z"); s.slab("Conc", -L + .8, -L + 2.4, -1.4, 1.4, -.2, .95, ch=.08, chip=.5, step=2.4, skip="-z"); s.slab("Conc", L - 2.4, L - .8, -1.4, 1.4, -.2, .95, ch=.08, chip=.5, step=2.4, skip="-z"); s.col(-L, L, -.65, .65, 0, h)
    if brk:
        with s.sub(T_((0, 0, h - 2.2)) @ RY(-90)): s.rebar(0, -.3, .3, -L + 3, L - 1, 7, 3.0, seed)
    n = int(46 * dense); st = []
    for i in range(n):                                                     # 겹쳐 붙은 전단·사진·쪽지 (눈높이에 몰림)
        x = r.gauss(r.choice((-3.2, .4, 3.4)), 1.7); z = r.gauss(5.0, 1.45)
        if abs(x) > L - .7 or not 1.4 < z < h - (3.2 if brk else 1.0): continue
        a = rad(r.gauss(0, 7)); y = -.67 - s.layer(st, x, z, .72, .84); u, v = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))); k = r.random(); c = V((x, y, z))
        if k < .52: q = r.uniform(.62, .8); s.poster(c, u * q * .82, v * q, r.choice((0, 1, 2, 3, 4, 5, 6, 7, 0, 3, 4, 6, 8, 11)))
        elif k < .80: q = r.uniform(.42, .62); s.atlas("Photo", c, u * q, v * q, r.randrange(16))
        else: q = r.uniform(.36, .55); s.atlas("Paper", c, u * q, v * q, r.randrange(16))
    c0, c1 = math.cos(rad(yaw)), math.sin(rad(yaw))                        # 벽 앞(로컬 −y = Studio −z 쪽)
    W_ = lambda lx, lz: (X + lx * c0 + lz * c1, Z - lx * c1 + lz * c0)
    if crush: return
    for i in range(3): p = W_(r.uniform(-4.6, 4.6), -2.1); s.candles(p[0], p[1], 7, (.75, .75), seed * 10 + i)
    for i in range(int(7 * dense)): p = W_(r.uniform(-5.6, 5.6), -r.uniform(1.5, 3.4)); s.bouquet(p[0], p[1], yaw + r.uniform(-50, 50), seed=seed * 20 + i)
    for i in range(3): p = W_(r.uniform(-5, 5), -1.15); frame(p[0], p[1], yaw + r.uniform(-12, 12), s.ground(*p), r.uniform(.9, 1.3))
    p = W_(r.uniform(-3, 3), -2.2); bear(p[0], p[1], yaw + r.uniform(-20, 20))


def bear(X, Z, yaw):                                                       # 곰 인형
    s.at(X, Z, yaw, tilt=RX(-8)); f = lambda c, r, q=6: s.lathe("Plush", [(0, -r)] + [(r * math.sin(math.pi * k / 4), -r * math.cos(math.pi * k / 4)) for k in (1, 2, 3)] + [(0, r)], c=c, seg=q)
    f((0, 0, .5), .5, 7); f((0, -.05, 1.2), .38, 7); f((-.3, 0, 1.52), .14, 5); f((.3, 0, 1.52), .14, 5); f((0, -.4, 1.13), .14, 5); f((-.5, -.25, .72), .18, 5); f((.5, -.25, .72), .18, 5); f((-.3, -.55, .2), .21, 5); f((.3, -.55, .2), .21, 5)


wall(84, -1716, 78, 1); wall(88.5, -1733, 104, 2, dense=1.25); wall(84.5, -1750.5, 76, 3); wall(89, -1768, 101, 4, brk={"+z": 3.4}, dense=.8)
s.at(83, -1797, 60, up=.9, tilt=RX(-83)); s.slab("Conc", -6.4, 6.4, -.62, .62, 0, 9, ch=.09, chip=.7, step=2.0, brk={"+x": 3.0}); s.tag = "넘어진 벽"; s.at(79, -1799, 60); s.foot(6.4, 4.6, h=2)
for i in range(9): x, z = R.uniform(-4.5, 3), R.uniform(2.5, 7); s.at(83, -1797, 60, up=.9, tilt=RX(-83)); s.poster((x, -.67 - i * .03, z), (.55, 0, .05), (-.05, 0, .68))
s.at(83, -1797, 60, up=.9, tilt=RX(-83)); s.col(-6.2, 5, -.6, .6, 0, 9)

# ---------------- 절벽에서 떨어진 바위 ----------------
for i, (X, Z, r, yw) in enumerate(((58, -1846, (14, 11, 15), 20), (87, -1822, (10, 8, 10.5), 110), (33, -1865, (9, 7, 9), 60), (92, -1856, (12, 9.5, 15), 200), (77, -1869, (9.5, 7, 10), 300), (42, -1829, (4.4, 3.6, 4.6), 10), (72, -1806, (4.6, 3.6, 4.6), 80), (96, -1801, (5, 4, 4.8), 140), (8, -1867, (5.2, 4, 5), 200), (20, -1843, (3, 2.6, 2.8), 33), (-20, -1870, (4, 3.2, 3.6), 70))):
    s.at(X, Z, yw, up=-.6); s.rock("Rock", r, sub=3 if r[0] > 6 else 2, seed=300 + i, cuts=13, rough=.24, bury=.10); s.tag = "바위"; s.foot(r[0] * .8, r[1] * .8, h=r[2]); s.col(-r[0] * .72, r[0] * .72, -r[1] * .72, r[1] * .72, -.5, r[2] * .8)
for X, Z, n, sp in ((62, -1836, 16, 15), (90, -1836, 14, 13), (30, -1858, 12, 12), (-14, -1868, 6, 8), (80, -1802, 10, 8)): s.rubble(X, Z, n, sp, "Rock", (.5, 1.9), int(X) % 50, mix=None)

# ---------------- 꽃 파는 수레 ----------------
s.at(54, -1684, 205, y=TOP); s.tag = "꽃수레"; s.foot(4.2, 2.4, h=9); s.box("Wood", -3.8, 3.8, -1.9, 1.9, 2.5, 2.75)
for a in (-3.7, 3.7):
    for b in (-1.8, 1.8): s.box("Wood", a - .12, a + .12, b - .12, b + .12, 2.7, 8.2)
for a in (-2.4, 2.4): s.box("Wood", -3.8, 3.8, a * .75 - .06, a * .75 + .06, 2.75, 3.4)
for b in (-2.15, 2.15):
    with s.sub(T_((1.2, b, 1.6)) @ RX(90)): s.lathe("Rubber", [(1.35, -.12), (1.6, -.12), (1.6, .12), (1.35, .12), (1.35, -.12)], seg=16); s.lathe("Rust", [(.3, -.2), (.3, .2), (0, .22)], seg=8)
    for k in range(8): a = math.pi * k / 4; s.beam("Wood", (1.2, b, 1.6), (1.2 + 1.4 * math.cos(a), b, 1.6 + 1.4 * math.sin(a)), .1)
s.box("Wood", -3.4, -3.1, -.2, .2, 0, 2.5)
for i in range(9):                                                          # 줄무늬 없는 방수천 지붕 (한쪽 찢김)
    x0, x1 = -4.3 + i * .955, -4.3 + (i + 1) * .955; zz = lambda x, y: 8.9 - .20 * abs(y) ** 1.5 - .16 * math.sin(x * 1.9) * abs(y) / 2.3
    for y0, y1 in ((-2.6, -1.2), (-1.2, 0), (0, 1.2), (1.2, 2.6)):
        if i in (6, 7) and y0 == 1.2: continue
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; s.poly("Tarp", [(a, b, zz(a, b)) for a, b in q], (0, 0, 1)); s.poly("Tarp", [(a, b, zz(a, b) - .04) for a, b in q], (0, 0, -1))
s.col(-3.9, 3.9, -2, 2, 0, 3.4)
for i, (x, y, z) in enumerate(((-2.8, -.9, 2.75), (-1.3, .5, 2.75), (.4, -.7, 2.75), (1.9, .6, 2.75), (3.0, -.8, 2.75), (-5.2, -1.4, 0), (-6.4, .4, 0), (5.4, -1.8, 0))):
    fall = i == 6; T = T_((x, y, z + (.55 if fall else 0))) @ (RY(88) if fall else Matrix.Identity(4)); s.lathe("Metal", [(.48, 0), (.66, 1.35), (.6, 1.35), (.45, .3), (0, .3)], seg=10, M=T, wob=.02)
    if not fall and i != 3:
        for k in range(4): a = k * 1.7 + i; c = (x + .3 * math.cos(a), y + .3 * math.sin(a), z + 1.2); e = (x + .75 * math.cos(a), y + .75 * math.sin(a), z + 2.3 + .3 * math.sin(k * 3)); s.tube("Leaf", [c, e], .05, seg=3); s.lathe(("Flower", "Petal")[(i + k) % 2], [(0, -.2), (.27, 0), (.2, .22), (0, .26)], c=e, seg=6, wob=.12)

# ---------------- 재고: 벤치·울타리·짐·풀 ----------------
for X, Z, yw in ((-83.5, -1710, -90), (-83.5, -1746, -86), (-84, -1820, -94), (-41.5, -1763, 90), (-41, -1803, 84), (-41.5, -1840, 92)): s.stock("Plaza", "Bench", X, Z, yw + 0, half=(3.1, 1.2), y=TOP - .1 if keep(X, Z) else None)
s.stock("Plaza", "Bench", -108, -1746, 30, roll=-88, up=.9)
for i in range(14):
    Z = -1684 - i * 12.9
    if i in (3, 8, 9): continue
    s.stock("Plaza", "IronFence", -126 + R.uniform(-.4, .4), Z, 90 + R.uniform(-3, 3), roll=(0, 0, 0, 8, 0, 0, 78, 0, 0, 0, -10, 0, 0, 0)[i], up=.3 if i == 6 else 0, half=(6.2, .4) if i != 6 else None)
for n, X, Z, yw in (("AB_Duffel", 3.6, -1757, 20), ("AB_Clothes", 13, -1737, 140), ("AB_Stroller", -6, -1731, 220), ("AB_Duffel", 40, -1737, 80), ("AB_Clothes", 69, -1742, 10), ("AB_StrollerFallen", 66, -1716, 100), ("AB_Clothes", -52, -1779, 60), ("AB_Duffel", -70, -1846, 0)): s.stock("Kit16", n, X, Z, yw, y=TOP if keep(X, Z) else None)
WEED = ("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A", "RG_Tuft_A")
nw = 0
for _ in range(900):                                                        # 풀: 포장 깨진 자리와 가장자리에 무더기로
    X, Z = R.uniform(-122, 100), R.uniform(-1874, -1674); n = MN.noise(V((X * .05, Z * .05, 21)))
    if n < .16 or nw > 95: continue
    k = keep(X, Z)
    if k and R.random() < .8: continue
    if any(abs(X - r[1]) < max(r[4], r[5]) and abs(Z - r[2]) < max(r[4], r[5]) for r in s.rects if not r[0].startswith("~")): continue
    s.stock("Kit10", R.choice(WEED), X, Z, R.randrange(360), scale=R.uniform(.9, 1.7), y=TOP - .03 if k else None); nw += 1
for X, Z in ((-108, -1700), (-112, -1840), (-20, -1846), (98, -1712), (4, -1850)): s.stock("Plaza", "WeedBush", X, Z, R.randrange(360))

s.finish(); s.zfix(); s.zcheck(); s.check(KEEP, ignore=("Obelisk",)); s.plan(-160, 130, -1900, -1580, keep=KEEP)
CTX = ((112, 152, 24, 78, -1632, -1590), (-255, -154, 24, 57, -1665, -1616), (-300, 300, 24, 104, -1990, -1880), (-80, 80, 24.4, 25.1, -1670, -1553))
CAMS = {"a": ((0, 34, -1555), (4, 34, -1800), 24), "b": ((20, 30.5, -1722), (20, 31, -1815), 24), "c": ((58, 30.5, -1738), (96, 29, -1748), 22), "d": ((-62, 31, -1664), (-60, 34, -1880), 24), "e": ((-30, 90, -1665), (5, 24, -1790), 24), "f": ((20, 31, -1580), (0, 36, -1612), 28), "g": ((30, 31, -1800), (75, 28, -1850), 24)}
A = args()
if "export" in A: s.export(dict(folder="Town2_Z_Memorial", replace=["Town2_Props/Props/Obelisk"]))
if "prev" in A: s.preview(CAMS, [a for a in A if len(a) == 1], ctx=CTX)
