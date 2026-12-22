# 구역 6: 로터리 시계탑 (2026-12-23). 맵 어디서나 보이는 길잡이 + 스폰하자마자 보이는 첫 물건. 군이 모래주머니로 막았던 마지막 검문 자리.
exec(open(r"D:/god/scripts/zones/zkit.py", encoding="utf-8").read())
MAT.update({"Copper": ("Concrete", "", (84, 108, 95)), "BrickT": ("Concrete", "City_Brick04", (170, 142, 126))}); PV.update({"Copper": (.10, .19, .15), "BrickT": (.30, .19, .15)})
s = Zone("clock", 0, -1160, 2.0, seed=61, chunk=400); R = s.rng; G = 2.0; TOP = 2.32
KEEP = [("스폰", 38, 54, -1140, -1124), ("트럭 길", -90, 90, -1235, -1200), ("탑 안 남북", -2.6, 2.6, -1192, -1128), ("탑 안 동서", -32, 32, -1162.6, -1157.4)]
nz = lambda X, Z, k, o: MN.noise(V((X * k, Z * k, o)))


# ---------------- 섬 바닥: 네 갈래 돌길 + 탑 둘레 ----------------
def keep(X, Z):
    r = math.hypot(X, Z + 1160); return r < 33 and (r < 16.5 + nz(X, Z, .2, 3) * 3 or min(abs(X), abs(Z + 1160)) < 5) and nz(X, Z, .16, 7) < .40


s.paving("Pave", -33, 33, -1193, -1127, 3, lambda X, Z: TOP, keep, sunk=.07, jit=.7, thick=.5, seed=4)


# ---------------- 시계탑 (로컬 −y = 북, +x = 서) ----------------
def disc(key, r, y, cell_c=None, k=0, n=24, both=False):                    # −y 를 보는 원판
    P = [V((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for i in range(n)]; uv = lambda a: (cell_c[0] + k * math.cos(a), cell_c[1] + k * math.sin(a)) if cell_c else None
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; s.poly(key, [V((0, y, 0)), P[i], P[(i + 1) % n]], (0, -1, 0), [cell_c, uv(a), uv(b)] if cell_c else None)


def face(hands=True, broken=False):                                         # 시계판 (가운데 0,0,0, −y 를 봄)
    n = 24; c = (.498, .6875)
    for i in range(n):
        if broken and i in (3, 4, 5, 6): continue
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [(0, 0), (3.5 * math.cos(a), 3.5 * math.sin(a)), (3.5 * math.cos(b), 3.5 * math.sin(b))]; s.poly("Sign", [(x, 0, z) for x, z in q], (0, -1, 0), [(c[0] + x / 3.5 * .163, c[1] + z / 3.5 * .163) for x, z in q])
    with s.sub(RX(90)): s.lathe("Bronze", [(3.42, .0), (3.46, .34), (3.95, .30), (4.05, -.2)], seg=24)
    if hands:                                                               # 3시 7분에 멈춤
        for ang, L, w in ((-3.5 - 90, 2.0, .34), (-42 + 90 - 0, 2.9, .22)):
            with s.sub(RY(-ang)): s.box("Dark", -.5, L, -.14, -.07, -w / 2, w / 2)
        with s.sub(T_((0, -.14, 0)) @ RX(90)): s.lathe("Dark", [(.3, 0), (.26, .08), (0, .08)], seg=8)


def arch(key, w, zs, zt, y0, y1, n=8):                                       # 아치 위 벽 (문 폭 w, 시작 높이 zs, 벽 위 zt)
    r = w / 2; P = [(-r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, za), (b, zb) in zip(P, P[1:]):
        s.poly(key, [(a, y0, za), (b, y0, zb), (b, y0, zt), (a, y0, zt)], (0, -1, 0)); s.poly(key, [(a, y1, za), (b, y1, zb), (b, y1, zt), (a, y1, zt)], (0, 1, 0)); s.poly(key, [(a, y0, za), (b, y0, zb), (b, y1, zb), (a, y1, za)], (-(a + b) / 2, 0, zs - (za + zb) / 2 - .01))
    s.box("Stone", -.55, .55, y0 - .25, y0 + .3, zs + r - .15, zs + r + 1.3)     # 머릿돌


def tower():
    s.at(0, -1160, 0, y=G); s.tag = "시계탑"
    for sx in (-1, 1):
        for sz in (-1, 1): s.at(sx * 6.9, -1160 + sz * 6.9, 0, y=G); s.foot(3.8, 3.8, h=44)
    s.at(0, -1160, 0, y=G)
    for r, z0, z1 in ((11, -.2, .75), (9.7, .75, 1.35), (8.5, 1.35, 1.95)): s.slab("Stone", -r, r, -r, r, z0, z1, ch=.08, chip=.45, step=2.6, skip="-z"); s.col(-r, r, -r, r, z0, z1)
    A = 1.95
    for sx in (-1, 1):                                                      # 네 다리
        for sy in (-1, 1):
            a = sorted((sx * 3.3, sx * 7.0)); b = sorted((sy * 3.3, sy * 7.0)); s.slab("Stone", *a, *b, A, 12.1, ch=.10, chip=.45, step=2.4, skip="-z+z"); s.col(*a, *b, A, 11.6)
            e = sorted((sx * 3.0, sx * 7.4)); f = sorted((sy * 3.0, sy * 7.4)); s.slab("Stone", *e, *f, A, A + 1.5, ch=.10, chip=.4, step=2.4, skip="-z")
    for a in (0, 90, 180, 270):
        with s.sub(RZ(a)): arch("Stone", 6.6, 7.0, 12.1, -6.6, -4.6)
    s.box("Stone", -4.7, 4.7, -4.7, 4.7, 11.2, 11.6, skip="+z"); s.slab("Stone", -7.6, 7.6, -7.6, 7.6, 11.6, 12.7, ch=.13, chip=.5, step=2.6); s.slab("Stone", -6.7, 6.7, -6.7, 6.7, 12.3, 13.5, ch=.1, chip=.35, step=2.8, skip="-z"); s.col(-7.6, 7.6, -7.6, 7.6, 11.2, 13.5)
    s.slab("BrickT", -5.7, 5.7, -5.7, 5.7, 13.0, 22.1, ch=.06, chip=.35, step=2.8, skip="-z+z"); s.col(-5.9, 5.9, -5.9, 5.9, 13.5, 30.6)
    for sx in (-1, 1):                                                      # 모서리 돌
        for sy in (-1, 1):
            for k in range(6): w, d = ((1.9, 1.25) if k % 2 else (1.25, 1.9)); a = sorted((sx * (5.9 - w), sx * 5.9)); b = sorted((sy * (5.9 - d), sy * 5.9)); s.box("Stone", *a, *b, 13.55 + k * 1.35, 13.55 + k * 1.35 + 1.25)
    for a in (0, 90, 180, 270):                                             # 좁은 창 + 이름판
        with s.sub(RZ(a)):
            for x in (-2.4, 0, 2.4): s.box("Dark", x - .42, x + .42, -5.74, -5.6, 15.2, 19.6, skip="+y"); s.box("Stone", x - .7, x + .7, -6.05, -5.6, 14.7, 15.2); s.box("Stone", x - .7, x + .7, -5.95, -5.6, 19.6, 20.1)
    s.slab("Stone", -6.5, 6.5, -6.5, 6.5, 21.6, 22.5, ch=.1, chip=.4, step=2.8); s.slab("Stone", -6.0, 6.0, -6.0, 6.0, 22.0, 31.1, ch=.10, chip=.45, step=2.6, skip="-z+z")
    for i, a in enumerate((0, 90, 180, 270)):                                # 시계 네 면 (동쪽 = 270 은 떨어짐)
        with s.sub(RZ(a) @ T_((0, -6.12, 26.5))):
            if a == 270:                                                     # 빈 구멍 속 톱니
                disc("Dark", 3.45, -.02)
                with s.sub(RX(90)): s.lathe("Bronze", [(3.42, .0), (3.46, .34), (3.95, .30), (4.05, -.2)], seg=24)
                for gx, gz, gr, n in ((-.8, .5, 1.5, 12), (1.25, -.7, 1.0, 9), (.9, 1.6, .7, 8)):
                    with s.sub(T_((gx, -.1, gz)) @ RX(90)): s.lathe("Rust", [(gr * .75, 0), (gr * .75, .16), (gr * .25, .16), (gr * .2, .3), (0, .3)], seg=n); [s.box("Rust", gr * .7, gr, -.13, .13, 0, .16, RZ(360 * k / n)) for k in range(n)]
                s.beam("Rust", (-3, -.2, -1.6), (2.6, -.2, -2.2), .2)
            else: face(broken=(a == 180))
    s.slab("Stone", -7.0, 7.0, -7.0, 7.0, 30.6, 31.6, ch=.12, chip=.6, step=2.4, brk=None); s.col(-7, 7, -7, 7, 30.6, 31.6)
    B0, B1 = 31.6, 37.6                                                     # 종루: 북동 모서리(−x, −y)가 날아감
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        a = sorted((sx * 3.7, sx * 5.5)); b = sorted((sy * 3.7, sy * 5.5)); bad = (sx, sy) == (-1, -1); s.slab("Stone", *a, *b, B0 - .4, B0 + 1.7 if bad else B1 + .4, ch=.08, chip=.4, step=.9 if bad else 1.9, skip="-z"); s.col(*a, *b, B0, B0 + 1.5 if bad else B1)
    for dx, dy, z, r3 in ((-4.75, -4.7, 1.9, (.98, .95, .85)), (-4.3, -4.95, 2.6, (.6, .5, .7)), (-5.0, -4.3, 2.5, (.5, .55, .5))):      # 부러진 기둥 윗면
        with s.sub(T_((dx, dy, B0 + z)) @ RZ(dx * 40)): s.rock("Stone", r3, sub=1, seed=int(z * 10), cuts=6, rough=.3, bury=0)
    for a in (90, 180):
        with s.sub(RZ(a)): arch("Stone", 7.4, B0 + 1.9, B1 + .4, -5.3, -4.0, 8)
    with s.sub(RZ(0)): s.slab("Stone", .8, 3.8, -5.3, -4.0, B1 - 1.6, B1, ch=.08, chip=.5, step=1.4, brk={"-x": 1.6})
    with s.sub(RZ(270)): s.slab("Stone", -3.8, -.4, -5.3, -4.0, B1 - 1.6, B1, ch=.08, chip=.5, step=1.4, brk={"+x": 1.8})
    for a, k in ((0, 0), (90, 1), (180, 1), (270, 0)):                       # 난간
        with s.sub(RZ(a)):
            for x in (-3, -1.8, -.6, .6, 1.8, 3):
                if not k and x * (-1 if a == 0 else 1) > 0: continue
                s.box("Rust", x - .08, x + .08, -4.9, -4.74, B0, B0 + 1.8)
            if k: s.box("Rust", -3.7, 3.7, -4.94, -4.7, B0 + 1.8, B0 + 1.95)
    s.box("Wood", -4.6, 4.6, -.3, .3, B1 - .9, B1 - .2); s.box("Wood", -.3, .3, -4.6, 4.6, B1 - 1.4, B1 - .9)       # 종 (기울어 매달림)
    with s.sub(T_((0, 0, B1 - 1.4)) @ RX(13) @ RY(-8) @ T_((0, 0, -3.3))): s.lathe("Bronze", [(1.55, 0), (1.75, .05), (1.5, .55), (1.05, 1.6), (.95, 2.4), (.6, 2.95), (0, 3.05)], seg=16); s.lathe("Dark", [(1.5, .1), (1.0, 1.5), (0, 2.4)], seg=12); s.lathe("Rust", [(.0, -.35), (.3, -.1), (.12, .2), (.08, 1.6)], seg=6); s.box("Rust", -.2, .2, -.2, .2, 2.95, 3.5)
    for a in (90, 180): 
        with s.sub(RZ(a)): s.slab("Stone", -6.4, 6.4, -6.4, -3.6, B1, B1 + .9, ch=.1, chip=.5, step=2.2)
    with s.sub(RZ(0)): s.slab("Stone", 0.2, 3.6, -6.4, -3.6, B1, B1 + .9, ch=.1, chip=.5, step=1.8, brk={"-x": 1.8})
    with s.sub(RZ(270)): s.slab("Stone", -3.6, .6, -6.4, -3.6, B1, B1 + .9, ch=.1, chip=.5, step=1.8, brk={"+x": 1.9})
    Z0 = B1 + .9; f = lambda u, v: V(((u * 2 - 1) * 6.7 * (1 - v) + .02, -6.7 * (1 - v), Z0 + 10.2 * v ** 1.12 - .25 * math.sin(math.pi * v) + .10 * math.sin(u * 31) * (1 - v)))   # 구리 지붕
    for a in (0, 90, 180, 270):
        hole = (lambda i, j: i + j * .9 < 5.2) if a == 0 else (lambda i, j: (9 - i) + j * .9 < 4.6) if a == 270 else (lambda i, j: (i, j) in ((7, 1), (6, 1)))
        with s.sub(RZ(a)): s.cloth("Copper", f, 10, 7, skip=hole, off=.14)
    ridge = lambda v: V((6.7 * (1 - v), -6.7 * (1 - v), Z0 + .1 + 10.2 * v ** 1.12))      # 모서리 구리 마루 + 안쪽 나무 뼈대
    for a in range(4):
        with s.sub(RZ(90 * a)):
            lo = .42 if a == 3 else 0
            for k in range(4): v0, v1 = lo + (.96 - lo) * k / 4, lo + (.96 - lo) * (k + 1) / 4; s.beam("Copper", ridge(v0), ridge(v1), .34)
            s.beam("Wood", (0, -6.0, Z0 - .5), (0, -.3, Z0 + 8.5), .32) if a in (1, 2) else s.beam("Wood", (0, -3.5, Z0 + 3.4), (0, -.3, Z0 + 8.5), .32); s.beam("Wood", (3.2, -3.0, Z0 + 3.6), (-3.2, -3.0, Z0 + 3.6), .3)
    for k in range(7):                                                      # 종루 바닥에 남은 돌
        q = R.uniform(.45, 1.0)
        with s.sub(T_((R.uniform(-5.2, -1.6), R.uniform(-5.2, -1.6), B0 + q * .25)) @ RZ(R.uniform(0, 180))): s.rock("Stone", (q, q * .8, q * .6), sub=1, seed=70 + k, cuts=5, rough=.3, bury=0)
    s.lathe("Copper", [(.55, Z0 + 9.7), (.5, Z0 + 10.6), (.16, Z0 + 10.9), (.42, Z0 + 11.5), (.12, Z0 + 12.1), (.05, Z0 + 14.2), (0, Z0 + 14.3)], seg=8); s.beam("Rust", (-1.4, 0, Z0 + 12.9), (1.5, 0, Z0 + 12.9), .1, .5)
    s.col(-4.5, 4.5, -4.5, 4.5, Z0, Z0 + 4)


tower()
# 떨어진 시계판: 동쪽 계단에 기대어 스폰을 봄
s.at(13.4, -1152.6, -84, y=TOP + 3.0, tilt=RX(-24) @ RY(22)); face(hands=True); disc("Rust", 3.6, .12); s.tag = "떨어진 시계판"; s.at(13.2, -1152.6, -84); s.foot(3.6, 1.6, h=7); s.at(13.4, -1152.6, -84, y=TOP + 3, tilt=RX(-24)); s.col(-3.4, 3.4, -.3, .3, -3, 3.4)
with s.sub(T_((0, .1, 0)) @ RX(-90)): s.lathe("Rust", [(3.6, 0), (3.6, .1), (0, .12)], seg=24)
# 북동쪽 아래 돌 무더기
hf = lambda x, z: 2.4 * max(0, 1 - (x * x + z * z) / 60); s.at(13.5, -1174, 0, y=G - .3); s.tag = "~돌 무더기"; s.rock("Stone", (6.6, 5.6, 2.9), sub=2, seed=5, cuts=8, rough=.5, bury=.08); s.col(-4, 4, -3.4, 3.4, 0, 2.2); s.chunks(13.5, -1174, 17, 7.6, ("Stone", "Stone", "BrickT"), (1.4, 3.6), 21, hf); s.rubble(14, -1174, 24, 13, "Stone", (.3, 1.1), 22, mix=("BrickT",))
s.at(19, -1168.5, 30, up=.7, tilt=RX(-70)); s.cloth("Copper", lambda u, v: (5 * u - 2.5, 0.35 * math.sin(u * 5), 4.4 * v - 1 + .3 * math.sin(v * 5 + u * 3)), 6, 5, skip=lambda i, j: i + j > 8, off=.12)


# ---------------- 군이 막았던 자리 ----------------
def ringed(a, r, da=0): t = rad(a); return r * math.cos(t), -1160 + r * math.sin(t), -a + 90 + da   # 가운데에서 a 도(동 0, 남 90), 바깥을 보게


for a, r, up, da in ((24, 26.5, 0, 0), (59, 26.5, 0, 0), (125, 26.5, 0, 0), (153, 26.5, 0, 0), (139, 26.4, 2.1, -4), (207, 26.5, 0, 0), (236, 26.5, 0, 6)):
    X, Z, yw = ringed(a, r, da); s.stock("Plaza", "SandbagWall", X, Z, yw, up=up, y=G - .05, half=(6.2, 1.1) if not up else None)
for a in (20, 63, 146): X, Z, yw = ringed(a, 30.4); s.stock("Plaza", "BarbedWire", X, Z, yw, y=G)
X, Z, _ = ringed(41, 21); s.stock("Plaza", "SupplyCrates", X, Z, 50, y=G, half=(3.3, 1.4)); X, Z, _ = ringed(126, 20.5); s.stock("Plaza", "Cot", X, Z, 146, y=G, half=(3.1, 1.3))


def mg(X, Z, yaw):                                                          # 삼각대 기관총 자리 (총은 가져가고 받침만) + 탄통
    s.at(X, Z, yaw, y=G + 2.2); [s.tube("Olive", [(0, 0, 1.7), (1.7 * math.cos(rad(a)), 1.7 * math.sin(rad(a)), 0)], .1, seg=5) for a in (90, 215, 325)]; s.lathe("Olive", [(.22, 1.6), (.26, 2.1), (0, 2.2)], seg=8)
    s.at(X, Z, yaw, y=G); s.box("Olive", -1.8, -.7, 2.2, 3.2, 0, .9, RZ(14)); s.box("Olive", .4, 1.5, 2.6, 3.5, 0, .9, RZ(-24)); s.box("Dark", .5, 1.4, 2.7, 3.4, .9, .94, RZ(-24))
    for k in range(14): s.box("Bronze", -.05, .05, -.16, .16, 0, .09, T_((R.uniform(-2.5, 2.5), R.uniform(1.5, 4), .02)) @ RZ(R.uniform(0, 180)))


mg(*ringed(59, 26.4)[:2], ringed(59, 1)[2]); mg(*ringed(139, 26.4)[:2], ringed(139, 1)[2])


def board(X, Z, yaw):                                                       # 대피 안내판
    s.at(X, Z, yaw, y=G); s.tag = "안내판"; s.foot(4.4, .8, h=9)
    for a in (-3.8, 3.8): s.box("Wood", a - .22, a + .22, -.2, .2, -.3, 8.6); s.col(a - .22, a + .22, -.2, .2, 0, 8.6)
    for k in range(5): s.box("Board", -4.1, 4.1, .2, .38, 2.4 + k * 1.16, 3.5 + k * 1.16, RZ(0)); 
    s.box("Wood", -4.5, 4.5, -.7, .8, 8.6, 8.8, RX(-9)); s.col(-4, 4, .1, .4, 2.4, 8.2); st = []
    for i in range(19): x, z = R.uniform(-3.4, 3.4), R.uniform(3.2, 7.4); a = rad(R.gauss(0, 6)); q = R.uniform(.55, .75); s.poster((x, .15 - s.layer(st, x, z, .7, .85), z), V((math.cos(a), 0, math.sin(a))) * q * .82, V((-math.sin(a), 0, math.cos(a))) * q, R.choice((8, 9, 10, 11, 8, 10, 0, 3, 5)))


board(24.5, -1168.4, -150); s.candles(26.2, -1165.4, 6, (.8, .8), 3, y=G)
for X, Z, yw in ((-17, -1152.2, 90), (-15, -1170.4, 122), (6.8, -1141, 180)): s.stock("Plaza", "Bench", X, Z, yw, y=G if not keep(X, Z) else TOP - .05, half=(3.0, 1.1))


def oldlamp(X, Z, st):                                                      # 옛날식 가로등
    s.at(X, Z, R.uniform(0, 90), y=G, up=.5 if st == "down" else 0, tilt=RX(86) if st == "down" else RX(R.uniform(-4, 4))); s.lathe("Dark", [(.8, 0), (.75, .5), (.42, .9), (.3, 1.6), (.2, 2.0), (.17, 10.4), (.34, 10.6), (.1, 10.8)], seg=8)
    for a in range(4):
        with s.sub(RZ(90 * a)): s.beam("Dark", (.32, .32, 10.7), (.6, .6, 12.3), .07); (a != 1) and s.poly("Glass", [(-.33, .34, 10.75), (.33, .34, 10.75), (.58, .6, 12.25), (-.58, .6, 12.25)], (0, 1, 0))
    s.lathe("Dark", [(1.05, 12.3), (.5, 12.9), (.12, 13.1), (0, 13.6)], seg=8); s.col(-.4, .4, -.4, .4, 0, 12)


oldlamp(-10.2, -1184, "up"); oldlamp(10.2, -1184.5, "up"); oldlamp(-27.6, -1149, "up"); oldlamp(-9.6, -1137.4, "down"); oldlamp(27.4, -1176.5, "up")
for i, (X, Z, h, sn) in enumerate(((-14, -1132.6, 19, None), (-21.8, -1183.4, 21, None), (18.4, -1185.6, 17, .6))): s.at(X, Z, i * 60, y=G); s.tag = "마른 나무"; s.foot(.9, .9, h=18); s.tree(h=h, r=h * .036, seed=330 + i, lean=R.uniform(3, 8), snap=sn); s.col(-.8, .8, -.8, .8, 0, 11)
for X, Z, n in ((24, -1176, "AB_Duffel"), (9.5, -1138, "AB_Case")): s.stock("Kit16", n, X, Z, R.randrange(360), y=G)
nw = 0
for _ in range(500):
    a, r = R.uniform(0, 6.28), math.sqrt(R.random()) * 32; X, Z = r * math.cos(a), -1160 + r * math.sin(a)
    if nw >= 46 or (max(abs(X), abs(Z + 1160)) < 11.4) or (keep(X, Z) and R.random() < .85): continue
    if any(abs(X - q[1]) < max(q[4], q[5]) * .8 and abs(Z - q[2]) < max(q[4], q[5]) * .8 for q in s.rects if not q[0].startswith("~")): continue
    s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A", "RG_Tuft_A")), X, Z, R.randrange(360), scale=R.uniform(1.1, 2.0), y=TOP - .03 if keep(X, Z) else G - .02); nw += 1
for X, Z in ((-24, -1166), (13, -1189)): s.stock("Plaza", "WeedBush", X, Z, R.randrange(360), y=G - .05, scale=.7)
s.under = []

s.finish(); s.zfix(); s.zcheck(); s.check(KEEP); s.plan(-60, 60, -1220, -1100, keep=KEEP)
CTX = ()
CAMS = {"a": ((52, 6, -1130), (2, 22, -1160), 22), "b": ((4, 7, -1235), (0, 24, -1160), 24), "c": ((24, 44, -1186), (-1, 39, -1160), 30), "d": ((26, 7, -1144), (0, 8, -1161), 18), "e": ((-60, 20, -1120), (0, 18, -1160), 24), "f": ((0, 5.8, -1140), (0, 9, -1165), 16)}
A = args()
if "export" in A: s.export(dict(folder="Town2_Z_Clock", replace=[]))
if "prev" in A: s.preview(CAMS, [a for a in A if len(a) == 1], ctx=CTX)
