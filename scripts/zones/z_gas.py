# 구역 4: 모퉁이 주유소 HILLTOP FUEL (2026-12-23). 가운데가 꺾여 주저앉은 지붕 / QUICK STOP 매점 / 처박힌 유조차 / 기름을 기다리다 버려진 차 줄.
exec(open(r"D:/god/scripts/zones/zkit.py", encoding="utf-8").read())
MAT.update({"Paint": ("SmoothPlastic", "", (146, 142, 130)), "Soot": ("Asphalt", "Road_AsphaltOld1", (74, 70, 64)), "Oil": ("SmoothPlastic", "", (24, 23, 23)), "Can": ("SmoothPlastic", "", (120, 60, 48)), "CanB": ("SmoothPlastic", "", (74, 92, 104)), "Plaster": ("Concrete", "Town_Plaster", (172, 162, 142))})
PV.update({"Paint": (.42, .40, .34), "Soot": (.035, .033, .03), "Oil": (.02, .02, .02), "Can": (.2, .05, .04), "CanB": (.07, .11, .14)}); NOSHADOW.update({"Paint", "Soot", "Oil", "Can", "CanB"})
s = Zone("gas", -112, -1306, .5, seed=77, chunk=160); R = s.rng; TOP = .92
KEEP = [("큰길 들머리", -62, -46, -1326, -1292), ("북쪽 들머리", -124, -96, -1403, -1390), ("매점 문", -141, -128, -1304, -1296), ("매점 뒷문", -181, -171.5, -1316, -1308)]
nz = lambda X, Z, k, o: MN.noise(V((X * k, Z * k, o))); ring = lambda X, Z: math.hypot(X, Z + 1160)


def keep(X, Z):
    n = nz(X, Z, .05, 4.2) * 8 + nz(X, Z, .16, 5) * 3; hole = nz(X, Z, .06, 13.7) > .34 and not (-116 < X < -80 and -1332 < Z < -1270)
    return -182 + n < X < -45 and -1403 < Z < -1236 + n and ring(X, Z) > 126 and not hole and not (-172 < X < -143 and -1321 < Z < -1279)


flat = s.paving("Asph", -185, -45, -1403, -1214, 7, lambda X, Z: TOP, keep, sunk=.035, jit=1.6, thick=.8, seed=5)


def line(X0, Z0, X1, Z1, w=.5, wear=.30):
    d = math.hypot(X1 - X0, Z1 - Z0); n = max(1, round(d / 2)); ux, uz = (X1 - X0) / d, (Z1 - Z0) / d; mx, mz = (X0 + X1) / 2, (Z0 + Z1) / 2; s.at(mx, mz, 0, y=TOP + .06)
    for i in range(n):
        t0, t1 = i * d / n, (i + 1) * d / n; x, z = X0 + ux * (t0 + t1) / 2, Z0 + uz * (t0 + t1) / 2
        if nz(x, z, .11, 8.1) + nz(x, z, .5, 3) * .6 > wear or not all(flat(x + a, z + b) for a in (-1.4, 1.4) for b in (-1.4, 1.4)): continue
        a, b = w / 2 * R.uniform(.55, 1), w / 2 * R.uniform(.55, 1); P = [(X0 + ux * t - uz * k, Z0 + uz * t + ux * k) for t, k in ((t0, -a), (t1, -a), (t1, b), (t0, b))]; s.poly("Paint", [(-(p[0] - mx), p[1] - mz, 0) for p in P], (0, 0, 1))


for i in range(5): line(-139, -1276 + i * 14, -121, -1276 + i * 14)           # 매점 앞 주차 줄
for x in (-117, -79): line(x, -1330, x, -1268)
for X, Z, yw in ((-73, -1309, 0), (-110, -1384, 90)):
    s.at(X, Z, yw, y=TOP + .06); s.poly("Paint", [(-4, -.35, 0), (1, -.35, 0), (1, .35, 0), (-4, .35, 0)], (0, 0, 1)); s.poly("Paint", [(1, -1.1, 0), (3.6, 0, 0), (1, 1.1, 0)], (0, 0, 1))


# ---------------- 주유기와 꺾인 지붕 ----------------
CX, HZ = -98, -1302                                                         # 지붕 가운데 X, 꺾인 곳 Z (남쪽 반은 멀쩡, 북쪽 반은 땅에 처박힘)


def pump(X, Z, yaw, st="up"):
    s.at(X, Z, yaw, y=TOP + .55, up=.8 if st == "down" else 0, tilt=RX(84) if st == "down" else RY(9) if st == "lean" else None); b = "Dark" if st == "burnt" else "White"; s.box("Dark" if st == "burnt" else "Red", -1.15, 1.15, -.85, .85, 0, 2.0); s.box(b, -1.1, 1.1, -.8, .8, 2.0, 5.9); s.box("Dark" if st == "burnt" else "Red", -1.25, 1.25, -.95, .95, 5.9, 6.6)
    if st != "burnt":
        for a in (-1, 1): s.sign("pump", (0, a * .87, 3.75), (-a * .66, 0, 0), (0, 0, 1.84))
    for a in (-1, 1): s.box("Dark", a * 1.1, a * 1.4, -.25, .25, 3.0, 4.2); s.tube("Dark", [(a * 1.25, .2, 4.0), (a * 1.9, .3, 2.6), (a * 1.75, .3, 1.0), (a * 1.35, .3, 2.4), (a * 1.3, .1, 5.4)] if (a > 0) != (st == "up") else [(a * 1.25, .2, 4.0), (a * 2.4, -.4, .6), (a * 3.8, -1.2, .12), (a * 5.0, .4, .12)], .09, seg=4)
    s.col(-1.3, 1.3, -.95, .95, 0, 6.5)


def forecourt():
    for ix in (-9, 9):
        X = CX + ix; s.at(X, -1301, 0, y=TOP - .1); s.tag = "주유 섬"; s.foot(2.2, 20.5, h=8); s.slab("Conc", -2.1, 2.1, -20, 20, 0, .68, ch=.09, chip=.5, step=2.8, skip="-z"); s.col(-2.1, 2.1, -20, 20, 0, .68)
        for a in (-20.4, 20.4): s.tube("Yellow", [(-1.7, a, 0), (-1.7, a, 3), (1.7, a, 3), (1.7, a, 0)], .24, seg=7); s.col(-1.9, 1.9, a - .25, a + .25, 0, 3.2)
        Z1 = -1285; s.at(X, Z1, 0, y=TOP + .5); s.box("White", -.8, .8, -.8, .8, 0, 16.4); s.box("Red", -.86, .86, -.86, .86, 2.4, 3.6); s.col(-.8, .8, -.8, .8, 0, 16.4)
        # 북쪽 기둥은 부러져 누움
        s.at(X, -1318, 0, y=TOP + .5); s.slab("White", -.8, .8, -.8, .8, 0, 3.2, ch=.04, chip=.2, step=1.2, brk={"+z": 1.6}, skip="-z"); s.col(-.8, .8, -.8, .8, 0, 2.6)
        s.at(X + (3.4 if ix < 0 else -2.6), -1322 if ix < 0 else -1325, 24 if ix < 0 else -38, y=TOP + .9, tilt=RY(84)); s.slab("White", -.8, .8, -.8, .8, -5.5, 5.5, ch=.05, chip=.3, step=1.6, brk={"-z": 1.4}); s.col(-.8, .8, -.8, .8, -5.5, 5.5)
    for ix, Z, st in ((-9, -1293, "up"), (-9, -1308, "lean"), (9, -1293, "down"), (9, -1309, "burnt")): pump(CX + ix, Z, 90, st)
    W, H = 17.5, 16.6                                                       # 멀쩡한 반쪽
    s.at(CX, HZ, 0, y=TOP); s.tag = "~지붕"

    def half(L, sg, seed):                                                  # 로컬: 꺾인 곳 y=0, 끝 y=L. 두께 z 0~3.4
        s.box("Sheet", -W + .3, W - .3, .3, L - .3, .35, .5, skip="+z-x+x-y+y"); s.box("Tin", -W + .3, W - .3, .2, L - .3, 2.7, 2.9, skip="-z-x+x-y+y")
        for a in (-1, 1): s.box("White", a * W - .25, a * W + .25, 0, L, 0, 3.4); s.box("Red", a * (W + .29) - .04, a * (W + .29) + .04, 0, L, .25, .95)
        s.box("White", -W, W, L - .25, L + .25, 0, 3.4); s.box("Red", -W, W, L + .26, L + .32, .25, .95)
        for k in range(6): x = -14 + k * 5.6; s.beam("Rust", (x, -1.2 - (k * 1.7) % 2.2, 1.6 + .2 * math.sin(k)), (x, 5, 1.6), .5, .9)      # 끊어진 들보 끝
        for k in range(4):                                                  # 천장 등
            x, y = (-8, 8)[k % 2], L * (.3 if k < 2 else .72); s.box("Seat" if k != 1 else "Dark", x - 1.4, x + 1.4, y - 2.2, y + 2.2, .2, .34, skip="+z")
        s.cloth("Sheet", lambda u, v: (-W + 5 + 9 * u, .4 + 2.6 * v, .4 - 3.4 * v * (.6 + .4 * u) - .4 * math.sin(u * 7)), 5, 3)           # 늘어진 천장판
        s.col(-W, W, 0, L, 0, 3.4)
    with s.sub(T_((0, 0, H))): half(31, 1, 1); s.sign("brand", (-W - .36, 16, 2.2), (0, -5.1, 0), (0, 0, 1.12)); s.sign("brand", (W + .36, 16, 2.2), (0, 5.1, 0), (0, 0, 1.12)); s.sign("brand", (0, 31.36, 2.2), (-5.1, 0, 0), (0, 0, 1.12))
    ang = 27.4
    with s.sub(T_((.8, -.6, H - .4)) @ RZ(180 + 2.2) @ RX(-ang)): half(33.5, -1, 2); s.sign("brand", (W + .36, 17, 2.2), (0, 5.1, 0), (0, 0, 1.12)); s.sign("brand", (-W - .36, 17, 2.2), (0, -5.1, 0), (0, 0, 1.12))
    for k in range(5): s.at(CX - 14 + k * 7, -1334 + R.uniform(-2, 2), R.uniform(0, 360), y=TOP, up=.2, tilt=RX(R.uniform(-18, 18))); s.cloth("Tin", lambda u, v, k=k: (5 * u - 2.5, 3 * v - 1.5, .5 * math.sin(u * 5 + k) * (v + .3) + .1 * math.cos(u * 25)), 8, 2)
    s.rubble(CX, -1332, 26, 20, "Conc", (.3, 1.2), 5)


s.stain("Soot", CX + 6, -1312, 13, TOP + .09, 3); s.stain("Oil", CX - 5, -1289, 4.5, TOP + .08, 5, 1.5); s.stain("Oil", -128, -1366, 9, TOP + .075, 8, 1.6)
forecourt()


# ---------------- QUICK STOP 매점 (정면 = 동쪽, 로컬 +x = 북, +y = 서) ----------------
def shop():
    X, Z = -142, -1300; s.at(X, Z, -90, y=.5); s.tag = "매점"; s.foot(14, 22.3, X=X - 14, Z=Z, yaw=0, h=16); W, D, H, F = 22, 28, 12.6, 1.0; s.under.append([X - 29, X + 4, Z - 23, Z + 23])
    s.slab("Conc", -W - .4, W + .4, -3.4, D + .3, -.4, F, ch=.08, chip=.4, step=4, skip="-z"); s.slab("Conc", -5, 5, -4.7, -3.4, -.4, F - .3, ch=.08, chip=.4, step=3, skip="-z"); s.slab("Conc", 7.6, 14.6, D + .3, D + 2.2, -.4, F - .3, ch=.08, chip=.4, step=3, skip="-z"); s.col(7.6, 14.6, D + .3, D + 2.2, -.4, F - .3); s.col(-W - .4, W + .4, -3.4, D + .3, -.4, F)
    wl = lambda *a, k="Plaster", b=None: (s.slab(k, *a, ch=.05, chip=.35, step=3.2, brk=b, skip="-z"), s.col(*a))
    wl(W - .7, W, 0, D, F, H); wl(-W, -W + .7, 0, D, F, H); wl(-W + .7, 8.8, D - .7, D, F, H); wl(13.4, W - .7, D - .7, D, F, H); wl(8.8, 13.4, D - .7, D, 8.6, H)
    for a in (-1, 1): wl(a * W - (.7 if a > 0 else 0) - (1.3 if a > 0 else -.7), a * W - (.7 if a > 0 else 0) + (0 if a > 0 else 2.0), 0, .7, F, H)
    for x in (-3.6, 3.0): s.box("Metal", x, x + .6, 0, .6, F, 10.4); s.col(x, x + .6, 0, .6, F, 10.4)
    for x0, x1 in ((-20, -3.6), (3.6, 20)):                                 # 진열창: 낮은 벽 + 틀 + 깨진 유리
        s.slab("Brick", x0, x1, 0, .7, F, 2.6, ch=.05, chip=.4, step=2.6, skip="-z"); s.col(x0, x1, 0, .7, F, 2.6); n = 4; w = (x1 - x0) / n
        for i in range(n + 1): s.box("Metal", x0 + i * w - .14, x0 + i * w + .14, .18, .48, 2.6, 10.4)
        s.box("Metal", x0, x1, .16, .5, 10.2, 10.5); s.box("Metal", x0, x1, .16, .5, 2.55, 2.8); r = random.Random(int(x0) + 60)
        for i in range(n):
            a, b = x0 + i * w + .14, x0 + (i + 1) * w - .14; k = r.random()
            if k < .25: P = [(a, 2.8), (b, 2.8), (b, 10.2), (a, 10.2)]
            elif k < .85: P = [(a, 2.8), (b, 2.8), (b, r.uniform(3.4, 7)), ((a + b) / 2 + .4, r.uniform(2.9, 4)), (a, r.uniform(4, 9))]
            else: s.box("Wood", a - .3, b + .3, -.05, .12, 4.0, 5.2, RY(3)); s.box("Wood", a - .3, b + .3, -.05, .12, 6.4, 7.7, RY(-4)); continue
            for yy, w_ in ((.30, -1), (.36, 1)): s.poly("Glass", [(p[0], yy, p[1]) for p in P], (0, w_, 0))
            if r.random() < .5: s.poster((a + w * .45, .06, 4.2), (.72, 0, .03), (-.03, 0, .86))
    s.box("White", -W - .6, W + .6, -1.3, 0, 10.4, 15.4); s.box("Red", -W - .64, W + .64, -1.36, 0, 10.4, 11.1); s.col(-W - .6, W + .6, -1.3, 0, 10.4, 15.4); s.sign("mart", (0, -1.42, 13.2), (8.1, 0, 0), (0, 0, 2.04)); s.box("Metal", -W - .7, W + .7, -1.45, .1, 15.4, 15.7)
    for a in (-1, 1): s.box("White", a * W - .35, a * W + .35, 0, D, H, 14.2)
    s.box("White", -W, W, D - .5, D + .2, H, 14.2)
    for i in range(6):                                                      # 지붕판 (뒤쪽 두 칸이 내려앉음)
        for j in range(3):
            x0, y0 = -W + .7 + i * 7.1, .1 + j * 9.1
            if (i, j) in ((1, 1), (1, 2)): continue
            if (i, j) == (2, 2): s.slab("Conc", x0, x0 + 7.0, y0, y0 + 9.0, 0, .6, T_((0, 0, H - .2)) @ T_((x0 + 7, 0, 0)) @ RY(-31) @ T_((-x0 - 7, 0, 0)), ch=.07, chip=.6, step=2.4, brk={"-x": 2.2}); continue
            s.slab("Conc", x0, x0 + 7.08, y0, y0 + 9.08, H, H + .6, ch=.03, chip=.2, step=4, brk={"-x": 1.2} if (i, j) == (2, 1) else None); s.col(x0, x0 + 7.1, y0, y0 + 9.1, H, H + .6)
    s.box("Metal", 9, 14, 12, 17, H + .6, H + 3.6); s.box("Dark", 9.4, 13.6, 11.95, 12, H + 1, H + 3.2)      # 지붕 위 실외기
    for y in (9.2, 18.3): s.box("Rust", -W + .7, W - .7, y - .2, y + .2, H - .8, H)
    r = random.Random(8)

    def shelf(x, y, L, st, seed):                                          # 진열대 (양면 네 단) + 남은 물건
        q = random.Random(seed); T = T_((x, y, F)) if st == "up" else T_((x, y, F + 1.4)) @ RY(83 if st == "r" else -83)
        with s.sub(T):
            s.box("Seat", -.08, .08, -L / 2, L / 2, .2, 5.6)
            for a in (-L / 2, L / 2): s.box("Metal", -1.4, 1.4, a - .06, a + .06, 0, .7); s.box("Metal", -.16, .16, a - .1, a + .1, 0, 5.8)
            for z in (.7, 2.1, 3.4, 4.7):
                d = 1.4 if z < 1 else 1.05; s.box("Seat", -d, d, -L / 2, L / 2, z, z + .1)
                for sd in (-1, 1):
                    yy = -L / 2 + .4
                    while yy < L / 2 - .4:
                        g = q.uniform(.35, .75)
                        if q.random() < (.30 if st == "up" else .08): h = q.uniform(.4, 1.0); k = q.choice(("Box", "Can", "CanB", "Paper", "Can")); s.box(k, sd * .25, sd * (.25 + q.uniform(.35, .7)), yy, yy + g, z + .1, z + .1 + h, skip="-z") if k != "Paper" else s.box("Seat", sd * .25, sd * .8, yy, yy + g, z + .1, z + .1 + h, skip="-z")
                        yy += g + q.uniform(.05, .5)
            s.col(-1.4, 1.4, -L / 2, L / 2, 0, 5.7)
    for x, y, L, st in ((-17, 12.5, 11, "up"), (-11.4, 12, 11, "r"), (-5.8, 13, 10, "up"), (8.2, 14.6, 6.4, "up"), (15.4, 17, 8, "r")): shelf(x, y, L, st, int(x * 3) + 90)
    s.box("Wood", 8, 19.4, 6.6, 8.6, F, F + 3.4); s.box("Seat", 7.8, 19.6, 6.4, 8.8, F + 3.4, F + 3.65); s.box("Wood", 17.4, 19.4, 2.6, 6.6, F, F + 3.4); s.box("Seat", 17.2, 19.6, 2.4, 6.4, F + 3.4, F + 3.65); s.col(8, 19.4, 6.6, 8.6, F, F + 3.6); s.col(17.4, 19.4, 2.6, 6.6, F, F + 3.6)
    s.box("Dark", 10, 11.6, 7, 8.2, F + 3.65, F + 4.5, RZ(4)); s.box("Dark", 13.2, 14.6, -.6, .6, 0, 1.1, T_((0, 3.4, F + .1)) @ RZ(30))
    for i in range(6):                                                      # 뒷벽 냉장고 줄
        x = -20.4 + i * 4.7
        if i == 3: T = T_((x + 2, D - 4.6, F + 1.0)) @ RX(82) @ T_((-2.2, 0, 0))
        else: T = T_((x, D - 3.2, F))
        with s.sub(T):
            s.box("White", 0, 4.4, .25, 2.4, 0, 8.6); s.box("Dark", .3, 4.1, .18, .25, .8, 7.8)
            for z in (2.4, 4.2, 6.0): s.box("Seat", .35, 4.05, .06, .2, z, z + .12)
            for k in range(5):
                if r.random() < .4: z = r.choice((.9, 2.52, 4.32, 6.12)); xx = .5 + k * .7; s.box(r.choice(("Can", "CanB")), xx, xx + .42, -.02, .17, z, z + .8)
            op = i in (1, 4); M = T_((.2, .05, 0)) @ RZ(-74 if op else 0)
            with s.sub(M): s.box("Metal", 0, 4.0, -.1, .0, .6, .85); s.box("Metal", 0, 4.0, -.1, 0, 7.7, 7.95); s.box("Metal", 0, .22, -.1, 0, .85, 7.7); s.box("Metal", 3.78, 4.0, -.1, 0, .85, 7.7); (i != 2) and (s.poly("Glass", [(.2, -.05, .8), (3.8, -.05, .8), (3.8, -.05, 7.7), (.2, -.05, 7.7)], (0, -1, 0)), s.poly("Glass", [(.2, -.04, .8), (3.8, -.04, .8), (3.8, -.04, 7.7), (.2, -.04, 7.7)], (0, 1, 0)))
            s.col(0, 4.4, 0, 2.4, 0, 8.6)
    for i in range(22): x, y = r.uniform(-18, 18), r.uniform(1.5, 23); s.box(r.choice(("Can", "CanB", "Box", "Seat")), -.25, .25, -.3, .3, 0, r.uniform(.3, .7), T_((x, y, F + .02)) @ RZ(r.uniform(0, 180)))
    with s.sub(T_((8.8, D - .3, F)) @ RZ(68)): s.box("Metal", 0, 4.5, -.1, .1, 0, 8.0); s.sign("staff", (2.25, -.16, 5.4), (1.5, 0, 0), (0, 0, .72)); s.col(0, 4.5, -.1, .1, 0, 8)
    # 앞 처마 밑: 자판기·얼음통·가스통 우리
    for x, yw in ((-18.4, 3), (-14.6, -5)):
        with s.sub(T_((x, -1.7, F)) @ RZ(yw)): s.box("Red", -1.6, 1.6, -1.0, 1.0, 0, 7); s.sign("vend", (0, -1.06, 3.8), (1.5, 0, 0), (0, 0, 1.45)); s.col(-1.6, 1.6, -1, 1, 0, 7)
    with s.sub(T_((9.6, -1.8, F)) @ RZ(-3)): s.box("White", -2.6, 2.6, -1.1, 1.1, 0, 3.4); s.box("White", -2.7, 2.7, -1.15, 1.1, 3.4, 3.6, T_((0, 1.1, 3.4)) @ RX(-52) @ T_((0, -1.1, -3.4))); s.col(-2.6, 2.6, -1.1, 1.1, 0, 3.4)
    with s.sub(T_((16.6, -1.9, F))):
        for x in (-2.4, 2.4):
            for y in (-1, 1): s.box("Rust", x - .1, x + .1, y - .1, y + .1, 0, 5)
        for z in (.1, 2.5, 4.9): s.box("Rust", -2.4, 2.4, -1, 1, z, z + .1)
        for k in range(9): s.tube("Metal", [(-2.2 + k * .55, -1, .1), (-2.2 + k * .55, -1, 5)], .035, seg=3, cap=False)
        for k, z in ((-1.4, .2), (.2, .2), (1.5, 2.6), (-.7, 2.6)): s.lathe("White", [(.45, 0), (.62, .3), (.62, 1.2), (.3, 1.6), (.3, 1.9), (0, 1.9)], c=(k, .1, z), seg=9)
        s.col(-2.5, 2.5, -1.1, 1.1, 0, 5)
    s.rubble(-162, -1289, 14, 6, "Conc", (.3, 1.3), 9)


shop()


# ---------------- 처박힌 유조차 ----------------
def tanker(X, Z, yaw):
    s.at(X, Z, yaw, y=TOP); s.tag = "유조차"; s.foot(4.6, 19, h=12)
    with s.sub(RY(4) @ T_((0, 0, 6.6)) @ RX(-90)):
        s.lathe("Metal", [(0, -18), (2.6, -17.8), (3.8, -17), (4.0, -16), (4.0, 0), (4.0, 16), (3.8, 17), (2.6, 17.8), (0, 18)], seg=16)
        for z in (-15.6, -7.8, 0, 7.8, 15.6): s.lathe("Rust", [(4.02, z - .25), (4.16, z - .2), (4.16, z + .2), (4.02, z + .25)], seg=16)
    for a in (-1, 1): s.sign("brand", (a * 4.34, 0, 6.9), (0, a * 7, 0), (0, 0, 1.6)); s.box("Metal", a * 4.18 - .1, a * 4.18 + .1, -7.2, 7.2, 5.1, 8.7)
    s.box("Dark", -1.7, 1.7, -16, 17, 2.4, 3.2); s.box("Metal", -.9, .9, -14, 14, 10.5, 10.75); s.col(-4, 4, -17.5, 17.5, 2.6, 10.6)
    for y in (-8, 0, 8): s.lathe("Metal", [(1.1, 0), (1.1, .5), (.8, .7), (0, .75)], c=(0, y, 10.6), seg=10)
    for y in (9.5, 13.8):
        for a in (-3.3, 3.3): s.wheel((a, y, 1.8), 1.85, 1.5)
    for a in (-2, 2): s.box("Metal", a - .2, a + .2, -9.3, -8.9, .2, 3); s.box("Metal", a - .6, a + .6, -9.6, -8.6, 0, .25)
    for k in range(6): s.tube("Metal", [(-.7, 18.3, 3.6 + k), (.7, 18.3, 3.6 + k)], .07, seg=4)
    for a in (-.7, .7): s.tube("Metal", [(a, 18.3, 3), (a, 18.3, 9.6), (a, 17, 10.8)], .08, seg=4)


tanker(-137, -1366, 254); TX, TZ, TW = -122.4, -1361.2, 206; lx, lz = -math.sin(rad(TW)), -math.cos(rad(TW))      # 머리가 옆으로 꺾인 채 멈춤
s.at(TX + lx * 9.5, TZ + lz * 9.5, TW, y=TOP); s.tag = "~유조차 머리"; s.foot(4.6, 6.2, h=13); s.at(TX, TZ, TW, y=TOP); s.cab("Red"); s.box("Dark", -1.7, 1.7, -5, 4, 2.3, 3.1)
for a in (-3.4, 3.4): s.wheel((a, .6, 1.75), 1.85, 1.6)
s.tube("Rubber", [(-3, 1, 3), (-4.8, 3, 1.2), (-3.4, 5.6, .3), (.5, 7, .25)], .16, seg=5)


# ---------------- 간판 ----------------
def price(X, Z, yaw):
    s.at(X, Z, yaw, y=TOP - .3); s.tag = "가격 간판"; s.foot(5.2, 2, h=30); s.slab("Brick", -5, 5, -1.9, 1.9, 0, 3.2, ch=.08, chip=.5, step=2.6, skip="-z"); s.col(-5, 5, -1.9, 1.9, 0, 3.2)
    for a in (-3.6, 3.6): s.box("Metal", a - .45, a + .45, -.45, .45, 3, 29); s.col(a - .45, a + .45, -.45, .45, 3, 29)
    with s.sub(T_((0, 0, 21)) @ RY(4)): s.box("Metal", -4.9, 4.9, -.8, .8, -7.6, 7.6); [s.sign("price", (0, a * .87, 0), (-a * 4.7, 0, 0), (0, 0, 7.3)) for a in (-1, 1)]; s.box("Rust", -5.1, 5.1, -.95, .95, 7.5, 7.9); s.box("Rust", -5.1, 5.1, -.95, .95, -7.9, -7.5); s.col(-4.9, 4.9, -.8, .8, -7.6, 7.6)
    s.beam("Metal", (-3.6, 0, 8), (3.6, 0, 11), .35)


price(-58, -1391, 38)
s.at(-84, -1246, 30, y=TOP); s.tag = "넘어진 간판"; s.foot(7.6, 2.4, h=6)            # 로터리 쪽: 넘어진 이름 간판
for a in (-5, 5): s.box("Rust", a - .35, a + .35, -.35, .35, -.3, 2.4, RX(-6))
with s.sub(T_((0, .9, 1.9)) @ RX(-58) @ RY(5)): s.box("Metal", -7.4, 7.4, -.3, .3, -1.8, 1.8); s.sign("brand", (0, -.38, 0), (7.1, 0, 0), (0, 0, 1.6)); s.col(-7.4, 7.4, -.3, .3, -1.8, 1.8)


# ---------------- 차 줄·울타리·나무·풀 ----------------
for n, X, Z, yw in (("Hatch_Burnt_V", CX, -1312, 90), ("Sedan_Rust_White", CX - 1, -1262, 93), ("Van_Rust_Beige", CX + 3, -1354, 78), ("Hatch_Rust_Green", -72, -1374, 30), ("Sedan_Rust_White", -131, -1261, 186)): s.stock("Wrecks", "Wreck_" + n, X, Z, yw, y=TOP, half=(13, 6))
s.island(-55, -1356, 5, 16, TOP, (0, 4, 23), 3); s.island(-72, -1396.5, 7, 4.4, TOP, None, 4, tufts=3); s.island(-150, -1396.5, 20, 4.4, TOP, (-8, 0, 21, .6), 5, tufts=6); s.island(-126, -1240, 13, 4, TOP, (4, 0, 24), 6)
for X, Z in ((-49, -1336), (-49, -1288), (-88, -1400), (-129, -1400)):       # 들머리 노란 말뚝
    s.at(X, Z, 0, y=TOP); s.tube("Yellow", [(0, 0, 0), (R.uniform(-.3, .3), R.uniform(-.3, .3), 3.3)], .38, seg=8); s.col(-.4, .4, -.4, .4, 0, 3.3)
s.lamp(-66, -1334, 90, y=TOP, lean=4); s.lamp(-121, -1338, 0, y=TOP)
for n, X, Z, yw in (("WP_Tires", -138, -1328, 10), ("WP_Skip", -152, -1262, 176), ("WP_PalletStack", -139.5, -1334, 80), ("WP_BoxSpill", -160, -1326, 30)): s.stock("Kit17", n, X, Z, yw, y=TOP if keep(X, Z) else None, half=(6.2, 3.7) if n == "WP_Skip" else None)
for n, X, Z, yw in (("AB_Case", -83, -1284, 40), ("AB_Clothes", -112, -1276, 100), ("AB_Duffel", -121, -1306, 10)): s.stock("Kit16", n, X, Z, yw, y=TOP)
for i in range(5):                                                         # 기름통 (줄 서다 버린)
    X, Z = -95 + R.uniform(-3, 3), -1278 + i * 2.6; s.at(X, Z, R.uniform(0, 360), y=TOP, up=.55 if i % 2 else 0, tilt=RX(90) if i % 2 else None); s.box("Red" if i != 3 else "Blue", -.75, .75, -.45, .45, 0, 1.6); s.box("Dark", -.5, .5, -.08, .08, 1.6, 1.85)
s.fence_wall("Brick", (-181, -1398), (-181, -1342), 6.6, 14, {1: "low", 3: "gap"}, seed=4)
for i, (X, Z, h, sn) in enumerate(((-168, -1246, 25, None), (-150, -1226, 22, None), (-112, -1222, 20, .55), (-170, -1352, 21, None))): s.at(X, Z, i * 80); s.tag = "마른 나무"; s.foot(1, 1, h=20); s.tree(h=h, r=h * .036, seed=230 + i, lean=R.uniform(3, 9), snap=sn); s.col(-.85, .85, -.85, .85, 0, 12)
nw = 0
for _ in range(1000):
    X, Z = R.uniform(-180, -48), R.uniform(-1401, -1212); n = nz(X, Z, .05, 27)
    if n < .12 or nw > 62 or ring(X, Z) < 124: continue
    k = keep(X, Z)
    if (k and R.random() < .72) or (-173 < X < -139 and -1324 < Z < -1276): continue
    if any(abs(X - r[1]) < max(r[4], r[5]) and abs(Z - r[2]) < max(r[4], r[5]) for r in s.rects if not r[0].startswith("~")): continue
    s.stock("Kit10", R.choice(("RG_Tuft_A", "RG_Patch_A", "RG_Dand_A", "RG_Tuft_A")), X, Z, R.randrange(360), scale=R.uniform(1, 1.8), y=TOP - .03 if k else None); nw += 1
for X, Z in ((-176, -1330), (-172, -1268), (-134, -1218), (-168, -1390)): s.stock("Plaza", "WeedBush", X, Z, R.randrange(360))

s.finish(); s.zfix(); s.zcheck(); s.check(KEEP); s.plan(-200, -20, -1420, -1200, keep=KEEP)
CTX = ((-260, -187, .5, 48, -1360, -1262),)
CAMS = {"a": ((-44, 9, -1268), (-104, 8, -1304), 22), "b": ((-52, 8, -1350), (-104, 7, -1312), 20), "c": ((-116, 7.5, -1286), (-142, 7, -1302), 18), "d": ((-146, 6.5, -1300), (-164, 5, -1296), 15), "e": ((-88, 9, -1400), (-125, 5, -1366), 22), "f": ((-40, 80, -1230), (-112, 0, -1318), 24), "g": ((-70, 8, -1410), (-60, 18, -1391), 20), "h": ((-108, 7, -1278), (-94, 8, -1320), 17)}
A = args()
if "export" in A: s.export(dict(folder="Town2_Z_Gas", replace=[]))
if "prev" in A: s.preview(CAMS, [a for a in A if len(a) == 1], ctx=CTX)
