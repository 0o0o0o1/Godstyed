# 불 켜진 모퉁이 가게의 안과 앞 (scene.py 가 불러 씀). 가게 로컬 = 월드 - (HX, 0, HZ), 안쪽 = +y. 앞 가운데 열린 칸 x 1.5..22.5, 닫힌 칸 25.5..46.5
hr = random.Random(5); hg = Geo(); HX4 = Matrix.Translation((HX, 0, HZ))
rw = grime("rm_wall", tx("plas_c"), srgb("8d8676"), nor=tx("conc_n"), amount=0.9, peel=0.55)
rf = material("rm_floor", tex=tx("wfloor_c"), rough=0.30, tint=(0.8, 0.76, 0.7)); rc = material("rm_ceil", srgb("5d584e"), rough=0.9)
rsh = material("rm_shelf", srgb("565b5e"), rough=0.5, metal=0.4); rfx = material("rm_shade", srgb("2f3a35"), rough=0.4, metal=0.3); rin = material("rm_shadein", srgb("e6dcc4"), rough=0.5)
rt = material("rm_bulb", (1, .8, .5), emit=(1.0, 0.70, 0.36), estr=60.0)
RD = 25.0; x0, x1, y0, z1 = 0.6, 23.4, 0.95, 16.0            # 방 크기
q4 = lambda m, pts, i, j, s=8.0: hg.quad(m, [V(p) for p in pts], [(p[i] / s, p[j] / s) for p in pts])
q4(rf, [(x0, 0, 0.012), (x1, 0, 0.012), (x1, RD, 0.012), (x0, RD, 0.012)], 0, 1, 12); q4(rc, [(x0, y0, z1), (x0, RD, z1), (x1, RD, z1), (x1, y0, z1)], 0, 1)
q4(rw, [(x0, RD, 0), (x1, RD, 0), (x1, RD, z1), (x0, RD, z1)], 0, 2, 9); q4(rw, [(x0, y0, 0), (x0, RD, 0), (x0, RD, z1), (x0, y0, z1)], 1, 2, 9); q4(rw, [(x1, RD, 0), (x1, y0, 0), (x1, y0, z1), (x1, RD, z1)], 1, 2, 9)
for a, b, c, d in ((x0, 1.5, 0, z1), (22.5, x1, 0, z1), (1.5, 22.5, 14.6, z1)):      # 앞벽 안쪽 (빛이 새지 않게)
    q4(rw, [(b, y0, c), (a, y0, c), (a, y0, d), (b, y0, d)], 0, 2)
# 매단 등: 전선 + 갓 + 알전구. 눈높이에서 셔터 밑으로 보이는 높이
HERO_LAMPS = []
for lx, ly, lz, tilt, e in ((9.4, 9.0, 7.7, 5, 6200), (18.0, 16.5, 8.3, -3, 7000)):
    M_ = Matrix.Translation((lx, ly, lz)) @ Matrix.Rotation(math.radians(tilt), 4, "Y"); n = 20; prof = [(0.22, 1.0), (0.30, 0.72), (1.25, 0.10), (1.30, 0.0)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = [V((math.cos(t) * r, math.sin(t) * r, h)) for t, r, h in ((a, r1, h1), (b, r1, h1), (b, r0, h0), (a, r0, h0))]
            hg.quad(rfx, [M_ @ p for p in P]); hg.quad(rin, [M_ @ (p * 0.965) for p in reversed(P)])
    hg.cyl(MT["wire"], (lx, ly, z1), M_ @ V((0, 0, 1.0)), 0.05, 5); c = M_ @ V((0, 0, 0.18))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.27, location=(c.x + HX, c.y, c.z + HZ)); o = bpy.context.object; o.data.materials.append(rt); o.visible_shadow = False
    HERO_LAMPS.append((HX + c.x, c.y, c.z - 0.05, e))


def boxes(m, xa, xb, ya, yb, z, rng, hmax, axis):
    """선반 위에 종이 상자·통을 줄지어 (빈 자리도 있게)"""
    t = xa if axis == 0 else ya; end = xb if axis == 0 else yb
    while t < end - 0.9:
        w = rng.uniform(0.8, 2.1); h = rng.uniform(0.45, 1.0) * hmax
        if t + w > end:
            break
        if rng.random() < 0.74:
            r_ = rng.random(); d = rng.uniform(0.75, 0.95); a = rng.uniform(-7, 7)
            c = V((t + w / 2, (ya + yb) / 2, z)) if axis == 0 else V(((xa + xb) / 2, t + w / 2, z)); q = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, "Z"); D_ = (yb - ya if axis == 0 else xb - xa) * d / 2; W_2 = w * 0.46
            if r_ < 0.72:
                A, B = ((-W_2, -D_, 0), (W_2, D_, h)) if axis == 0 else ((-D_, -W_2, 0), (D_, W_2, h)); hg.box(m[0], A, B, 3.2, q, uo=(rng.random(), rng.random()))
            else:
                for k_ in range(max(1, int(w / 0.75))):
                    e_ = V((-W_2 + 0.36 + k_ * 0.75, 0, 0)) if axis == 0 else V((0, -W_2 + 0.36 + k_ * 0.75, 0)); hh = rng.uniform(0.7, 1.1); hg.cyl(m[1 + rng.randrange(3)], q @ e_, q @ (e_ + V((0, 0, hh))), 0.31, 12)
        t += w + rng.uniform(0.02, 0.5)


BX = material("rm_box", tex=tx("wp_box"), rough=0.85); CN = [material("rm_can%d" % i, srgb(h), rough=0.4, metal=0.2) for i, h in enumerate(("8a3a2c", "5c6b70", "a08a55"))]
def shelf(xa, xb, ya, yb, levels, axis, rng, posts=3):
    for z in levels:
        hg.box(rsh, (xa, ya, z - 0.12), (xb, yb, z)); boxes([BX] + CN, xa + 0.1, xb - 0.1, ya + 0.1, yb - 0.1, z, rng, 1.75, axis)
    for i in range(posts):
        t = i / (posts - 1)
        for s_ in (0, 1):
            p = (xa + 0.06 + (xb - xa - 0.12) * t, ya + 0.06 + (yb - ya - 0.12) * s_) if axis == 0 else (xa + 0.06 + (xb - xa - 0.12) * s_, ya + 0.06 + (yb - ya - 0.12) * t); hg.box(rsh, (p[0] - .08, p[1] - .08, 0), (p[0] + .08, p[1] + .08, levels[-1] + 1.2))


shelf(7.4, 14.6, 22.6, 24.7, (0.5, 2.7, 4.9, 7.1), 0, hr); shelf(15.4, 22.0, 22.6, 24.7, (0.5, 2.7, 4.9, 7.1), 0, hr); shelf(21.2, 23.2, 7.0, 13.6, (0.5, 2.7, 4.9, 7.1), 1, hr); shelf(21.2, 23.2, 14.4, 21.0, (0.5, 2.7, 4.9, 7.1), 1, hr)

# ---------- 열린 칸 위 간판: 깨져서 오른쪽이 떨어져 나간 불 꺼진 간판 (글자 없음) ----------
sg = MT["sign2"]; g_ = hg; fr = MT["frame"]
g_.box(MT["dark"], (2.4, -0.55, 16.15), (21.6, -0.02, 19.05), skip="b")
for a, b in (((2.2, -1.0, 15.95), (21.8, -0.02, 16.2)), ((2.2, -1.0, 19.0), (21.8, -0.02, 19.25)), ((2.2, -1.0, 16.2), (2.5, -0.02, 19.0)), ((21.5, -1.0, 16.2), (21.8, -0.02, 19.0))):
    g_.box(fr, a, b)
for z in (16.9, 18.2):
    g_.cyl(material("k_deadtube", srgb("9a988c"), rough=0.3), (2.9, -0.72, z), (21.1, -0.72, z), 0.13, 8)
def shard(pts, y=-0.95):
    c = [V((x, y, z)) for x, z in pts]; g_.quad(sg, c, [(p.x / 8, p.z / 8) for p in c]); n = len(c)
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]; g_.quad(sg, [b, a, a + V((0, .09, 0)), b + V((0, .09, 0))])
shard([(2.5, 16.2), (9.6, 16.2), (10.3, 17.0), (9.7, 17.7), (11.2, 18.3), (10.8, 19.0), (2.5, 19.0)]); shard([(18.6, 16.2), (21.5, 16.2), (21.5, 19.0), (20.1, 19.0), (20.6, 18.1), (19.3, 17.5)]); shard([(12.4, 19.0), (14.6, 19.0), (14.0, 18.2), (13.1, 17.8)]); shard([(12.6, 16.2), (13.4, 16.9), (15.0, 16.2)])
for a, b in (((14.8, -0.7, 16.2), (15.3, -1.25, 13.0)), ((15.0, -0.7, 16.2), (14.5, -1.2, 14.0))):
    g_.cyl(MT["wire"], a, b, 0.05, 5)

# ---------- 닫힌 칸 위 차양: 바랜 붉은 천, 한쪽이 찢어져 처짐 ----------
aw = grime("st_awn", None, srgb("8a3527"), rough=0.75, amount=1.0, base=False, spec=0.3); nx, ny = 44, 10
def awn(i, j):
    u, t = i / nx, j / ny; tear = max(0, (u - 0.62) / 0.38); x = 25.2 + 21.6 * u; ln = 5.4 * (1 - 0.10 * abs(math.sin(u * 23)) - 0.35 * tear * (0.5 + 0.5 * mnoise.noise((u * 9, 2, 1)))) + 0.5 * mnoise.noise((u * 14, 5, 0))
    y = -0.2 - ln * t * (1 - 0.55 * tear); z = 15.0 - 2.3 * t - 0.45 * math.sin(math.pi * t) * (0.6 + 0.4 * math.cos(u * 2 * math.pi * 4)) - 2.6 * tear * t ** 1.4; return V((x, y, z))
for i in range(nx):
    for j in range(ny):
        if j >= 7 and mnoise.noise((i * 0.42, j * 0.5, 7)) > 0.22:
            continue                                         # 구멍·해진 끝
        g_.quad(aw, [awn(i, j), awn(i + 1, j), awn(i + 1, j + 1), awn(i, j + 1)])
for x in (25.4, 32.4, 39.4, 46.4):
    g_.cyl(MT["metal"], (x, -0.05, 14.85), (x, -5.0, 12.45), 0.09, 6); g_.cyl(MT["metal"], (x, -0.05, 11.2), (x, -5.0, 12.45), 0.07, 6)
g_.cyl(MT["metal"], (25.2, -5.0, 12.45), (46.6, -5.0, 12.45), 0.10, 6)
# 계량기함·배선관
g_.box(MT["shut"], (23.0, -0.62, 6.2), (24.8, 0, 9.0), 5); g_.cyl(MT["metal"], (23.9, -0.25, 9.0), (23.9, -0.25, 15.2), 0.13, 6); g_.cyl(MT["metal"], (23.5, -0.25, 0), (23.5, -0.25, 6.2), 0.10, 6)
hg.flush("HERO", HX4, "Hero")

# ---------- 우리 원본 소품 ----------
WP, AB, BK = kit("WarehouseProps.fbx"), kit(r"abandoned\Abandoned_Kit16.fbx"), kit(r"barricade\Barricade_Kit13.fbx"); BD = kit(r"boarded\Boarded_Kit14.fbx")
def wpm(t):
    p = {"dark": None, "rubber": None}.get(t, tx("wp_" + t)); return material("k_wp_" + t, srgb("1c1b1a"), tex=p, rough=0.8 if t in ("box", "wood", "board") else 0.5)
abm = lambda t: material("k_ab_" + t, tex=tx("k16m_c" if t == "Metal" else "k16s_c"), rough=0.4 if t == "Metal" else 0.8, metal=0.3 if t == "Metal" else 0)
drm = material("k_drum", tex=tx("drum_c"), nor=tx("drum_n"), rough=0.45, metal=0.2)
hat = lambda x, y: (HX + x, y, HZ + 0.02)
group(WP, "WPLoadCrate", wpm, *hat(17.3, 9.2), 12); group(WP, "WPLoadCrate", wpm, *hat(12.6, 17.0), -8); group(WP, "WPLoadBox", wpm, *hat(18.0, 19.6), 4); group(WP, "WPLoadBox", wpm, *hat(6.9, 18.4), 8)
group(WP, "WPBoxSpill", wpm, *hat(12.0, 6.6), 200, 0.85); group(WP, "WPRollCage", wpm, *hat(20.2, 4.6), 82)
# 보도: 문 왼쪽 드럼통·상자, 닫힌 칸 앞 팔레트·기대 놓은 판자, 손수레
place(BK["DR_Red"], drm, *hat(-0.4, -3.0), 40); place(BK["DR_Burnt"], drm, *hat(2.0, -1.7), 100); place(BK["DR_Fallen"], drm, *hat(25.6, -5.6), 64)
group(WP, "WPPalletStack", wpm, *hat(43.4, -3.4), 7); group(WP, "WPPalletLean", wpm, *hat(37.8, -2.4), 182); group(WP, "WPTires", wpm, *hat(32.0, -3.4), 6)
place(BD["BD_Lean"], material("k_bdb", tex=tx("board_c"), nor=tx("board_n"), rough=0.7), *hat(27.6, -1.5), 0)
group(AB, "AB_Cart", abm, *hat(5.4, -5.6), 62); group(AB, "AB_CartFallen", abm, 33.0, -20.5, 0.0, 150); group(AB, "AB_CaseOpen", abm, 21.5, -31.0, 0.0, 30)
