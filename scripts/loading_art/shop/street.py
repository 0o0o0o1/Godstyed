# 상가 건물·길 (lib.py 먼저 exec). scripts/thumbnail/street.py 를 옮겨 고침 — 치수는 게임의 거리 생성 규칙 그대로:
#   한 칸 24, 한 층 20, 차도 폭 54, 보도 9, 셔터·유리 비율, 위층 창 70%, 꼭대기 모서리 무너짐
# 고친 것: 셔터가 올라간 가게("open") = 안이 있는 방, 덩굴은 창·문 구멍을 피함, 벽에 벗겨진 자리·밑동 때, 젖은 길, 네거리
BAY, FLOOR = 24, 20
WALLS = [(178, 172, 160), (168, 166, 158), (184, 176, 158), (160, 158, 152)]


# ---------- 재질 ----------
def grime(name, tex, tint, rough=0.9, nor=None, amount=0.55, spec=0.25, peel=0.0, base=True, wet=0.0):
    """그림 x 색 + 위에서 흘러내린 때 + 뭉친 얼룩 + 밑동 때 (+ 칠이 벗겨져 속이 드러난 자리)"""
    if name in _mats:
        return _mats[name]
    m = material(name, tint, tex=tex, nor=nor, rough=rough, nstr=0.7, spec=spec); nt = m.node_tree; b = bsdf(m); N = Nodes(nt)
    col = N.mul(b.inputs["Base Color"].links[0].from_socket, [c * 1.9 for c in tint]) if tex else tint
    big = N.noise(0.035, 0.035, 0.05, 3, 0.35, 0.70, off=(3, 8, 1)); col = N.mul(col, N.mix((0.72, 0.72, 0.74), (1.12, 1.08, 1.02), big))      # 넓은 바램 (타일 반복을 지움)
    z = N.sep(N.pos)[2]; r = rough
    if peel:
        f = N.math("ADD", N.noise(0.13, 0.13, 0.15, 6, 0.0, 1.0, off=(11, 2, 5), rough=0.58, smooth=False), N.noise(0.03, 0.03, 0.045, 3, 0.38, 0.62, off=(2, 9, 4), to=(-0.16, 0.06)))      # 넓은 잡음으로 몰리게
        k = 0.645 - peel * 0.12; n = N.rng(f, k, k + 0.010)
        under = N.mix((0.13, 0.115, 0.10), (0.20, 0.175, 0.15), N.noise(0.9, 0.9, 1.3, 3, 0.4, 0.6))
        edge = N.rng(f, k - 0.022, k)
        col = N.mix(N.mul(col, N.mix((1, 1, 1), (0.62, 0.58, 0.52), edge)), under, n)
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.25; bp.invert = True; nt.links.new(n, bp.inputs["Height"])
        if b.inputs["Normal"].links:
            nt.links.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    streak = N.noise(0.75, 0.75, 0.05, 4, 0.50, 0.72); patch = N.noise(0.05, 0.05, 0.03, 3, 0.42, 0.62, off=(20, 1, 7))
    col = N.mul(col, (0.30, 0.25, 0.20), N.math("MULTIPLY", N.math("MULTIPLY", streak, patch), amount))
    blotch = N.noise(0.09, 0.09, 0.09, 6, 0.48, 0.66); col = N.mul(col, (0.42, 0.37, 0.31), N.math("MULTIPLY", blotch, amount))
    if base:
        h = N.math("ADD", z, N.noise(0.25, 0.25, 0.25, 4, 0.3, 0.7, to=(-3.2, 3.2), smooth=False)); g = N.rng(h, 1.0, 6.5, 0.85, 0.0)
        col = N.mul(col, (0.26, 0.23, 0.19), g); r = N.math("SUBTRACT", rough, N.math("MULTIPLY", g, 0.35))
    nt.links.new(col, b.inputs["Base Color"])
    if hasattr(r, "links"):
        nt.links.new(r, b.inputs["Roughness"])
    return m


def mats():
    M = {}
    for i, c in enumerate(WALLS):
        M["wall%d" % i] = grime("st_wall%d" % i, tx("conc_c") if i % 2 == 0 else tx("plas_c"), rgb(*c), nor=tx("conc_n"), peel=0.45)
        g = [a * 0.65 + b * 0.35 for a, b in zip(c, (95, 92, 86))]
        M["gwall%d" % i] = grime("st_gwall%d" % i, tx("conc_c"), rgb(*g), nor=tx("conc_n"), amount=0.75, peel=0.6)
    M["trim"] = grime("st_trim", tx("conc_c"), srgb("a5a39c"), nor=tx("conc_n"), amount=0.7)
    M["shut"] = grime("st_shut", tx("shut_c"), srgb("8f9190"), rough=0.42, amount=0.85, spec=0.5)
    M["shut2"] = grime("st_shut2", tx("rust_c"), srgb("8a7466"), rough=0.6, amount=0.7, spec=0.5)
    M["metal"] = grime("st_metal", tx("rust_c"), srgb("6e6156"), rough=0.55, amount=0.4, spec=0.5, base=False)
    M["glass"] = material("st_glass", srgb("161c20"), rough=0.10)
    M["dark"] = material("st_dark", srgb("0b0b0c"), rough=0.95)
    M["frame"] = material("st_frame", srgb("3c3a37"), rough=0.5, metal=0.3)
    M["board"] = grime("st_board", tx("board_c"), srgb("968068"), amount=0.5, base=False)
    M["slab"] = grime("st_slab", tx("conc_c"), srgb("8c8a84"), amount=0.5)
    for i in range(1, 7):
        M["sign%d" % i] = grime("st_sign%d" % i, tx("sign%d" % i), (0.36, 0.34, 0.32), rough=0.5, amount=0.9, base=False, peel=0.7)
    M["cloth"] = grime("st_cloth", None, srgb("6d675c"), amount=0.8, base=False)
    M["litw"] = material("st_litw", srgb("a08a62"), rough=0.9, emit=(1.0, 0.55, 0.22), estr=0.9)
    M["rebar"] = material("st_rebar", srgb("5a3420"), rough=0.8)
    M["wire"] = material("st_wire", srgb("131313"), rough=0.6)
    for n, h, t in (("leaf", "4c5c30", (0.20, 0.26, 0.06)), ("leaf2", "6b6a38", (0.28, 0.25, 0.08)), ("leaf3", "39492a", (0.12, 0.2, 0.05))):
        m = M[n] = material("st_" + n, srgb(h), rough=0.45); nt = m.node_tree; b = bsdf(m)
        tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"); tr.inputs[0].default_value = (*t, 1); mx.inputs[0].default_value = 0.35
        o_ = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
    return M


LIT = []      # 불 켜진 먼 가게 자리 (행렬, 칸 시작)


# ---------- 건물 ----------
def wall(g, mat, u0, u1, z0, z1, v, holes, s=9.0, depth=0.9, rmat=None):
    """구멍 뚫린 앞벽 (v = 앞면 깊이). holes = [(u0,u1,z0,z1)]"""
    us = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]}); zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            m = ((a + b) / 2, (c + d) / 2)
            if any(h[0] < m[0] < h[1] and h[2] < m[1] < h[3] for h in holes):
                continue
            g.quad(mat, [V((a, v, c)), V((b, v, c)), V((b, v, d)), V((a, v, d))], [(a / s, c / s), (b / s, c / s), (b / s, d / s), (a / s, d / s)])
    r = rmat or mat
    for a, b, c, d in holes:
        w = v + depth
        for pts in ([V((a, v, c)), V((a, v, d)), V((a, w, d)), V((a, w, c))], [V((b, v, d)), V((b, v, c)), V((b, w, c)), V((b, w, d))],
                    [V((a, v, d)), V((b, v, d)), V((b, w, d)), V((a, w, d))], [V((b, v, c)), V((a, v, c)), V((a, w, c)), V((b, w, c))]):
            g.quad(r, pts, [((p.x + p.y) / s, p.z / s) for p in pts])


def shutter(g, M, u0, u1, z0, z1, v, rng, mat="shut", skew=0.0, dents=2):
    """주름 셔터: 홈이 있는 단면을 가로로 민 것 + 밑대 + 양옆 레일. 여기저기 찌그러지고, 밑이 조금 기울 수 있음(skew)."""
    n = max(2, int((z1 - z0) / 0.62)); D = [(rng.uniform(u0 + 3, u1 - 3), rng.uniform(z0, z1 - 1), rng.choice([0, 0.3, 0.55, 0.75]), rng.uniform(2.2, 4.5)) for _ in range(dents)]
    cols = [u0 + 0.2 + (u1 - u0 - 0.4) * i / 14 for i in range(15)]
    off = lambda u, z: v + sum(a * math.exp(-((u - du) / w) ** 2 - ((z - dz) / (w * 0.7)) ** 2) for du, dz, a, w in D)
    prof = [(0.0, 0.0), (0.12, -0.16), (0.72, -0.16), (0.84, 0.0), (1.0, 0.0)]; m = M[mat]; so = rng.uniform(0, 1)
    zz = lambda u, t: (z0 + skew * ((u - u0) / (u1 - u0) - 0.5)) * (1 - t) + z1 * t
    for i in range(n):
        for (a, oa), (b, ob) in zip(prof, prof[1:]):
            ta, tb = (i + a) / n, (i + b) / n
            for c0, c1 in zip(cols, cols[1:]):
                p = [V((c0, 0, zz(c0, ta))), V((c1, 0, zz(c1, ta))), V((c1, 0, zz(c1, tb))), V((c0, 0, zz(c0, tb)))]
                for q, o in zip(p, (oa, oa, ob, ob)):
                    q.y = off(q.x, q.z) + o
                g.quad(m, p, [(q.x / 10 + so, q.z / 10 + so) for q in p])
    a = math.atan2(skew, u1 - u0); mid = Matrix.Translation(((u0 + u1) / 2, 0, z0)) @ Matrix.Rotation(-a, 4, "Y"); L = (u1 - u0) / 2 - 0.25
    g.box(M["metal"], (-L, v - 0.32, -0.15), (L, v + 0.12, 0.42), M=mid)
    if z0 > 2:
        g.box(M["metal"], (-0.9, v - 0.5, -0.05), (0.9, v - 0.32, 0.2), M=mid)      # 손잡이
    for u in (u0, u1 - 0.5):
        g.box(M["metal"], (u, v - 0.45, 0), (u + 0.5, v + 0.14, z1))


def planks(g, M, u0, u1, z0, z1, v, rng):
    z = z0 + rng.uniform(0, 0.6)
    while z < z1 - 0.8:
        w = rng.uniform(0.9, 1.4)
        if rng.random() < 0.86:
            a = rng.uniform(-3, 3); mid = V(((u0 + u1) / 2 + rng.uniform(-.3, .3), v - rng.uniform(0, 0.06), z + w / 2)); L = (u1 - u0) / 2 + rng.uniform(0, 0.5)
            g.box(M["board"], (-L, -0.14, -w / 2), (L, 0.1, w / 2), 6.0, Matrix.Translation(mid) @ Matrix.Rotation(math.radians(a), 4, "Y"), uo=(rng.random(), rng.random()))
        z += w + rng.uniform(0.05, 0.5)


def ivy(g, M, u0, u1, z0, z1, v, rng, dens=1.0, holes=(), hang=0.0, size=(0.26, 0.56)):
    """벽에 붙은 잎 뭉치 (줄기는 안 그림). 잡음이 높은 곳에만 자라 가장자리가 불규칙. 창·문 구멍(holes) 위에는 안 자람, hang = 구멍 위쪽에서 늘어지는 길이."""
    s = rng.uniform(0, 99); n = int((u1 - u0) * (z1 - z0) * 6.5 * dens)
    for _ in range(n):
        u, z = rng.uniform(u0, u1), rng.uniform(z0, z1)
        k = mnoise.noise((u * 0.14 + s, z * 0.09, s)) + 0.35 * mnoise.noise((u * 0.6 + s, z * 0.5, s + 9)) + (z1 - z) / (z1 - z0) * -0.25 + 0.08
        if k < 0:
            continue
        r = rng.uniform(*size)
        if any(a - r * 0.4 < u < b + r * 0.4 and c - 0.3 < z < d - hang * (0.4 + 0.6 * abs(mnoise.noise((u * 0.5, s, 3)) * 2)) for a, b, c, d in holes):
            continue
        a = rng.uniform(0, 6.28); t = rng.uniform(0.15, 0.9); d = V((math.cos(a) * r, 0, math.sin(a) * r)); e = V((-math.sin(a) * r * 0.62, 0, math.cos(a) * r * 0.62)); o = V((0, -t * r, 0))
        c = V((u, v - rng.uniform(0.05, 0.2 + 1.2 * min(k, 0.45)), z)); m = rng.random()
        g.quad(M["leaf"] if m < 0.45 else M["leaf3"] if m < 0.8 else M["leaf2"], [c - d, c + e + o, c + d + o * 0.5, c - e + o])


def ac_unit(g, M, x, z, rng):
    """벽에 단 실외기: 몸통 + 둥근 바람구멍(살) + 받침"""
    g.box(M["shut"], (x - 1.7, -1.75, z), (x + 1.7, -0.25, z + 2.3), 6); g.cyl(M["dark"], (x - 0.45, -1.70, z + 1.15), (x - 0.45, -1.78, z + 1.15), 0.92, 18)
    for q in range(4):
        r = 0.22 + q * 0.22
        P = [V((x - 0.45 + math.cos(t * math.pi / 9) * r, -1.83, z + 1.15 + math.sin(t * math.pi / 9) * r)) for t in range(18)]
        for a, b in zip(P, P[1:] + P[:1]):
            g.cyl(M["frame"], a, b, 0.03, 4, cap=False)
    for q in (-1.4, 1.2):
        g.box(M["metal"], (x + q, -1.7, z - 0.22), (x + q + 0.2, 0, z)); g.cyl(M["metal"], (x + q + 0.1, -1.6, z - 0.15), (x + q + 0.1, -0.05, z - 1.3), 0.06, 5)
    g.cyl(M["wire"], (x + 1.4, -0.5, z + 0.3), (x + 1.4, -0.12, z - 2.6), 0.07, 5)


def window(g, M, a, b, c, d, rng, detail, lit=None):
    r = rng.random(); g.box(M["dark"], (a, 0.9, c), (b, 1.0, d), skip="lrtdb")
    if r > 0.2:
        g.box(M["glass"], (a, 0.72, c), (b, 0.78, d), skip="lrtdb")
        if r > 0.62:                                      # 안쪽에 늘어진 커튼·블라인드
            h = rng.uniform(0.25, 0.9); g.box(M["cloth"], (a + 0.2, 0.80, d - (d - c) * h), (a + (b - a) * rng.uniform(0.35, 0.95), 0.84, d - 0.2), 5, skip="lrtdb")
    if r > 0.87:
        planks(g, M, a - 0.3, b + 0.3, c, d, -0.1, rng)
    if detail > 0:
        for x in (a, (a + b) / 2 - 0.15, b - 0.3):
            g.box(M["frame"], (x, 0.45, c), (x + 0.3, 0.8, d))
        for y in (c, d - 0.3, c + 5.4):
            g.box(M["frame"], (a, 0.42, y), (b, 0.79, y + 0.3))
        g.box(M["trim"], (a - 0.5, -0.45, c - 0.55), (b + 0.5, 0.05, c)); g.box(M["trim"], (a - 0.4, -0.22, d), (b + 0.4, 0.05, d + 0.6))


def building(pos, yaw, bays, depth, floors, seed, detail=2, collapse=None, cside=None, ivy_d=0.8, where="Street", kinds=None, room=None, signs=True, raise_z=8.4):
    """pos = 앞면 왼쪽 모서리(바닥), yaw = 앞면이 볼 방향(도, 0 = -Y 를 봄). 앞면은 로컬 v = 0, 안쪽이 +v."""
    rng = random.Random(seed); g = Geo(); M = MT
    k = rng.randrange(4); W, D, H = bays * BAY, depth * BAY, floors * FLOOR
    wm, gm = M["wall%d" % k], M["gwall%d" % k]; holes = []
    if collapse is None:
        collapse = rng.random() < 0.35
    cs = rng.choice([0, 1]); cside = cs if cside is None else cside; top = floors - 1; X = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for i in range(bays):
        u = i * BAY; hole = (u + 1.5, u + 22.5, 0, 14.6); holes.append(hole)
        wall(g, gm, u, u + BAY, 0, FLOOR, 0, [hole]); kind = kinds[i] if kinds else ("shut" if rng.random() < 0.55 else "glass")
        if kind == "lit":                                 # 멀리서 보이는 불 켜진 가게: 얕은 방 + 은은히 빛나는 안쪽
            shutter(g, M, hole[0], hole[1], rng.uniform(5.5, 7.5), 14.6, 0.6, rng, skew=0.6); LIT.append((X, u))
            for i_ in range(14):
                a_, w_ = rng.uniform(hole[0], hole[1] - 3), rng.uniform(1.2, 3.4); b_ = rng.uniform(5.0, 8.0); g.box(M["board"], (a_, b_, 0), (a_ + w_, b_ + 1.4, rng.uniform(1.2, 6.5)), 5)
            g.quad(M["litw"], [V((hole[0], 9.5, 0)), V((hole[1], 9.5, 0)), V((hole[1], 9.5, 14.6)), V((hole[0], 9.5, 14.6))]); g.quad(M["litw"], [V((hole[1], 9.5, 0)), V((hole[1], 1, 0)), V((hole[1], 1, 14.6)), V((hole[1], 9.5, 14.6))])
            g.quad(M["litw"], [V((hole[0], 1, 0)), V((hole[0], 9.5, 0)), V((hole[0], 9.5, 14.6)), V((hole[0], 1, 14.6))]); g.quad(M["slab"], [V((hole[0], 0, .02)), V((hole[1], 0, .02)), V((hole[1], 9.5, .02)), V((hole[0], 9.5, .02))])
        elif kind == "open":
            shutter(g, M, hole[0], hole[1], raise_z, 14.6, 0.6, rng, skew=0.9, dents=3); g.box(M["shut2"], (hole[0] - 0.3, -0.75, 13.3), (hole[1] + 0.3, 0.55, 15.1), 9)
            g.box(M["dark"], (hole[0], 1.0, 14.0), (hole[1], 1.1, 14.6), skip="d")
        if kind in ("shut", "glass"):
            g.box(M["dark"], (hole[0], 1.4, 0), (hole[1], 1.5, 14.6), skip="lrtdb")
        if kind == "shut":
            shutter(g, M, hole[0], hole[1], rng.choice([0.2, 0.2, 0.2, 1.6]), 14.6, 0.6, rng, mat=rng.choice(["shut", "shut", "shut2"]))
        elif kind == "glass":
            if rng.random() < 0.5:
                planks(g, M, hole[0], hole[1], 0.3, 13.8, 0.15, rng)
            g.box(M["glass"], (hole[0], 0.95, 1.6), (hole[1], 1.0, 14.6))
            for x in (hole[0], hole[0] + 7, hole[0] + 14, hole[1] - 0.4):
                g.box(M["frame"], (x, 0.7, 0), (x + 0.4, 1.1, 14.6))
            g.box(M["metal"], (hole[0], 0.6, 0), (hole[1], 1.1, 1.6)); g.box(M["frame"], (hole[0], 0.68, 10.4), (hole[1], 1.12, 10.8))
        g.box(M["trim"], (u, -0.7, 15.2), (u + BAY, 0.0, 15.9), skip="b"); g.box(M["trim"], (u, -0.6, 19.3), (u + BAY, 0.0, 20.2), skip="b")
        if signs and rng.random() < 0.8:
            a = rng.choice([0, 0, 0, -4, 5]); g.box(M["sign%d" % rng.randint(1, 6)], (-10.2, -0.22, -1.55), (10.2, 0.3, 1.55), 8.0, Matrix.Translation((u + 12, -0.55, 17.6)) @ Matrix.Rotation(math.radians(a), 4, "Y"))
    for f in range(1, floors):
        z = f * FLOOR
        for i in range(bays):
            u = i * BAY
            if collapse and f == top and i == (0 if cside == 0 else bays - 1):
                broken(g, M, wm, u, z, cside, D, rng); continue
            hs = [(u + 12 + s * 6 - 3.15, u + 12 + s * 6 + 3.15, z + 6.3, z + 14.6) for s in (-1, 1)] if rng.random() < 0.8 else []
            holes += hs; wall(g, wm, u, u + BAY, z, z + FLOOR, 0, hs)
            for a, b, c, d in hs:
                window(g, M, a, b, c, d, rng, detail)
                if rng.random() < 0.34 and detail > 0:
                    ac_unit(g, M, (a + b) / 2 + rng.uniform(-1, 1), c - 3.3, rng)
            g.box(M["trim"], (u, -0.25, z), (u + BAY, 0.02, z + 1.0), skip="b")
    zt = H if not collapse else H - FLOOR
    for x0, nm in ((0.0, "l"), (W, "r")):
        hcol = collapse and ((cside == 0) == (nm == "l")); z1 = H - FLOOR if hcol else H
        pts = [V((x0, D, 0)), V((x0, 0, 0)), V((x0, 0, z1)), V((x0, D, z1))]
        if nm == "r":
            pts = [pts[1], pts[0], pts[3], pts[2]]
        g.quad(wm, pts, [(p.y / 9, p.z / 9) for p in pts])
        for f in range(1, floors - (1 if hcol else 0)):
            for y in range(depth):
                if rng.random() < 0.45:
                    a = y * BAY + 9; e = -0.05 if nm == "l" else 0.05
                    g.box(M["glass"], (x0 + min(e, 0), a, f * FLOOR + 6.5), (x0 + max(e, 0), a + 6, f * FLOOR + 14.5)); e *= 3
                    for A_, B_ in (((a - .15, 6.5), (a + .25, 14.6)), ((a + 5.75, 6.5), (a + 6.15, 14.6)), ((a + 2.85, 6.5), (a + 3.15, 14.6)), ((a, 6.5), (a + 6, 6.8)), ((a, 11.6), (a + 6, 11.9)), ((a, 14.3), (a + 6, 14.7))):
                        g.box(M["frame"], (x0 + min(e, 0), A_[0], f * FLOOR + A_[1]), (x0 + max(e, 0), B_[0], f * FLOOR + B_[1]))
                    g.box(M["trim"], (x0 - 0.3, a - 0.4, f * FLOOR + 5.9), (x0 + 0.3, a + 6.4, f * FLOOR + 6.5))
    g.quad(wm, [V((W, D, 0)), V((0, D, 0)), V((0, D, H if not collapse else H - FLOOR)), V((W, D, H if not collapse else H - FLOOR))])
    a, b = (BAY if collapse and cside == 0 else 0), (W - BAY if collapse and cside == 1 else W)
    if b > a:
        g.box(M["slab"], (a, 0.01, H - 0.5), (b, D, H + 0.1), skip="f")
        for A, B in (((a, -0.1, H), (b, 0.9, H + 3)), ((a, D - 1, H), (b, D, H + 3)), ((a, 0.9, H), (a + 1, D - 1, H + 3)), ((b - 1, 0.9, H), (b, D - 1, H + 3))):
            g.box(wm, A, B, 9)
        g.box(M["trim"], (a - 0.3, -0.5, H + 3), (b + 0.3, 1.1, H + 3.4)); g.box(M["trim"], (a, -0.3, H), (b, 0.02, H + 0.8), skip="b")
        if rng.random() < 0.6:
            x, y = rng.uniform(a + 4, b - 8), rng.uniform(4, D - 10); g.cyl(M["metal"], (x, y, H + 2.2), (x, y, H + 9.5), 3.0, 18)
            for q in ((-2, -2), (2, -2), (2, 2), (-2, 2)):
                g.box(M["metal"], (x + q[0] - .2, y + q[1] - .2, H), (x + q[0] + .2, y + q[1] + .2, H + 2.4))
        x = rng.uniform(a + 3, b - 6); g.box(M["slab"], (x, D * .4, H), (x + 5, D * .4 + 5, H + 5))
        if rng.random() < 0.6:                            # 안테나
            x = rng.uniform(a + 2, b - 2); g.cyl(M["frame"], (x, 1.8, H), (x + 0.4, 1.8, H + 10), 0.09, 5)
            for q in range(4):
                g.cyl(M["frame"], (x - 1.4 + q * .2 + .35, 1.8, H + 7 + q * .8), (x + 1.4 - q * .2 + .35, 1.8, H + 7 + q * .8), 0.05, 4)
    for _ in range(rng.randint(0, 2)):
        x = rng.choice([0.9, W - 0.9, BAY * rng.randint(1, bays) - 0.2 if bays > 1 else 0.9]); g.cyl(M["metal"], (x, -0.45, 0.0), (x, -0.45, zt - 1), 0.3, 8)
        for q in range(1, int(zt / 9)):
            g.box(M["metal"], (x - 0.42, -0.8, q * 9), (x + 0.42, 0, q * 9 + 0.35))
    if signs and rng.random() < 0.7:
        x = rng.choice([1.2, W - 1.2]); z = FLOOR + rng.uniform(3, 8)
        g.box(M["trim"], (x - 0.4, -3.2, z), (x + 0.4, -0.9, z + 11)); g.box(M["sign%d" % rng.randint(1, 6)], (x - 0.5, -3.0, z + 0.6), (x + 0.5, -1.1, z + 10.4), 6)
        g.box(M["frame"], (x - 0.15, -1.0, z + 2), (x + 0.15, 0, z + 2.4)); g.box(M["frame"], (x - 0.15, -1.0, z + 8.5), (x + 0.15, 0, z + 8.9))
    if ivy_d and detail > 0:
        for _ in range(rng.randint(1, 3)):
            u = rng.uniform(0, W - 12); w = rng.uniform(9, 18); z1 = rng.uniform(0.5, 1.0) * zt
            ivy(g, M, u, min(W, u + w), max(0, z1 - rng.uniform(16, 34)), z1, -0.2, rng, ivy_d, holes)
        lo, hi = (a, b) if collapse else (0, W); ivy(g, M, lo, hi, max(H - 9, 0), H + 3, -0.4, rng, ivy_d * 0.6, holes)
    g.flush("BD%d" % seed, X, where)
    return X, holes


def broken(g, M, wm, u, z, side, D, rng):
    """무너진 꼭대기 모서리: 비스듬히 깨진 앞벽 + 드러난 바닥판·철근 + 뒷벽 조각."""
    s = rng.uniform(0, 99); n = 24; xs = [u + BAY * i / n for i in range(n + 1)]

    def hgt(i):
        t = i / n if side == 0 else 1 - i / n
        return max(0.4, min(FLOOR, FLOOR * (t ** 1.3) * 1.05 + 5.0 * mnoise.noise((i * 0.37, s, 0)) + 2.0 * mnoise.noise((i * 1.3, s, 4))))
    H = [hgt(i) for i in range(n + 1)]
    for i in range(n):
        a, b = xs[i], xs[i + 1]; p = [V((a, 0, z)), V((b, 0, z)), V((b, 0, z + H[i + 1])), V((a, 0, z + H[i]))]
        g.quad(wm, p, [(q.x / 9, q.z / 9) for q in p]); g.quad(M["slab"], [p[3], p[2], p[2] + V((0, 1, 0.3)), p[3] + V((0, 1, 0.3))])
        r = [V((b, 1, z)), V((a, 1, z)), p[3] + V((0, 1, .3)), p[2] + V((0, 1, .3))]; g.quad(M["slab"], r, [(t.x / 9, t.z / 9) for t in r])
        if rng.random() < 0.4:
            c = V((a, 0.5, z + H[i])); g.cyl(M["rebar"], c - V((0, 0, 1)), c + V((rng.uniform(-.8, .8), rng.uniform(-.6, .6), rng.uniform(1.2, 3.2))), 0.09, 5)
    g.box(M["slab"], (u, 0.02, z - 0.6), (u + BAY, D, z + 0.1), skip="f"); x = u + BAY if side == 0 else u
    g.box(wm, (x - 0.5, 0.5, z), (x + 0.5, D, z + FLOOR), 9)
    for _ in range(9):
        c = V((u + rng.uniform(2, 22), rng.uniform(1.6, 9), z + 0.6)); r = rng.uniform(0.6, 2.2)
        g.box(M["slab"], (-r, -r * .7, -r * .35), (r, r * .7, r * .35), 6, Matrix.Translation(c) @ Euler((rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(0, 3))).to_matrix().to_4x4())


# ---------- 폐차·가로등 ----------
WK = {"Glass": ("3c464c", .15, 0), "GlassCrack": ("a5aaa5", .3, 0), "Interior": ("2a2723", .9, 0), "Trim": ("242425", .6, 0), "Light": ("cdc8b4", .2, 0),
      "TailLight": ("82201a", .25, 0), "Tire": ("222120", .9, 0), "Hub": ("604a36", .7, .4), "Metal": ("4c3a2d", .7, .4)}


def wreck(typ, var, paint, x, y, rot, z=0.0, tilt=(0, 0), dim=0.8):
    for n, me in kit(r"wreck\Wreck_%s_%s.fbx" % (typ, var)).items():
        tag = n.split("_")[-1]
        if tag == "Body":
            m = material("k_w%s_%s" % (typ, paint), tex=tx("w%s_%s" % (typ, paint)), nor=tx("w%s_n" % typ), rough=0.38, metal=0.1, tint=(dim,) * 3)      # 비에 젖어 반들거림
        else:
            c = WK.get(tag, WK["Metal"]); m = material("k_wk_" + tag, srgb(c[0]), rough=c[1], metal=c[2])
        place(me, m, x, y, z, rot, 1.0, tilt)


def lamp(x, y, spin=0.0, lean=0.0, z=0.98):
    """도시·상가 맵의 가로등 (팔은 로컬 +X 쪽)"""
    if "lamp" not in _kits:
        j = json.load(open(os.path.join(EXP, "thumbnail", "lamp.json"))); v = np.array(j["v"]); v = v / (v.max(0) - v.min(0)) * np.array(j["size"]); me = bpy.data.meshes.new("lamp")
        me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1] - v[:, 1].min()], 1).tolist(), [], j["f"]); me.validate(); _kits["lamp"] = me
    return place(_kits["lamp"], material("k_lamp", srgb("4a413a"), rough=0.5, metal=0.5), x, y, z, spin, 1.0, (lean, lean * 0.6))


# ---------- 젖은 길 ----------
def wet_ground(name, tex, nor, tint, rough, puddles=(), spec=0.5, lo=0.60, hi=0.655, alpha=False):
    """젖은 바닥: 고인 물(거울) · 젖은 곳 · 덜 젖은 곳이 큰 잡음으로 섞임. puddles = [(x, y, 반지름, 세기)] 물이 꼭 고일 자리"""
    if name in _mats:
        return _mats[name]
    m = material(name, tint, tex=tex, nor=nor, rough=rough, nstr=1.0, spec=spec, alpha=alpha); nt = m.node_tree; b = bsdf(m); N = Nodes(nt)
    col = N.mul(b.inputs["Base Color"].links[0].from_socket, [c * 1.9 for c in tint])
    col = N.mul(col, N.mix((0.55, 0.55, 0.57), (1.15, 1.13, 1.1), N.noise(0.03, 0.03, 0.03, 5, 0.35, 0.65)))
    f = N.math("ADD", N.noise(0.085, 0.125, 0.05, 5, 0.0, 1.0, off=(4.2, 1.7, 0), rough=0.50, smooth=False), N.noise(0.021, 0.021, 0.02, 2, 0.3, 0.7, off=(1, 5, 0), to=(-0.07, 0.05))); P = N.sep(N.pos)
    for x, y, r, k in puddles:
        dx = N.math("SUBTRACT", P[0], x); dy = N.math("MULTIPLY", N.math("SUBTRACT", P[1], y), 1.0); d = N.math("SQRT", N.math("ADD", N.math("MULTIPLY", dx, dx), N.math("MULTIPLY", dy, dy)))
        f = N.math("ADD", f, N.rng(d, 0.0, r, k, 0.0))
    pud = N.rng(f, lo, hi - 0.045); damp = N.rng(f, lo - 0.24, lo + 0.01)      # 물가는 또렷하게
    r_ = N.math("ADD", N.mix(rough, rough * 0.42, damp), N.noise(0.5, 0.5, 0.5, 5, 0.3, 0.7, to=(-0.05, 0.07), smooth=False)); r_ = N.mix(r_, 0.025, pud)
    nt.links.new(N.mul(N.mul(col, (0.55, 0.56, 0.58), damp), (0.42, 0.44, 0.46), pud), b.inputs["Base Color"]); nt.links.new(r_, b.inputs["Roughness"])
    nm = next((n for n in nt.nodes if n.type == "NORMAL_MAP"), None)
    if nm:
        nt.links.new(N.math("MULTIPLY", N.rng(pud, 0.0, 1.0, 1.0, 0.0, smooth=False), N.rng(damp, 0, 1, 1.25, 0.65, smooth=False)), nm.inputs["Strength"])
    # 물 위 아주 작은 물결
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.05; nt.links.new(N.math("MULTIPLY", pud, 0.10), bp.inputs["Strength"]); nt.links.new(N.noise(1.3, 0.9, 1, 2, 0, 1, smooth=False), bp.inputs["Height"])
    if nm:
        nt.links.new(nm.outputs[0], bp.inputs["Normal"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def ground(c0, c1, y0, y1, puddles):
    """큰길(x ±27, 앞뒤로) + 네거리에서 만나는 옆길(y c0..c1, 양옆으로) + 연석 + 보도 네 귀퉁이"""
    g = Geo(); r = wet_ground("st_road", tx("asphalt_c"), tx("asphalt_n"), (0.70, 0.70, 0.72), 0.62, puddles=puddles)
    p = wet_ground("st_walk", tx("pave_c"), tx("conc_n"), (0.50, 0.49, 0.48), 0.70, lo=0.60, hi=0.67); c = MT["trim"]

    def flat(m, x0, x1, a, b, z, s):
        nx, ny = max(1, int((x1 - x0) / 40)), max(1, int((b - a) / 40))
        for i in range(nx):
            for j in range(ny):
                X0, X1, Y0, Y1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, a + (b - a) * j / ny, a + (b - a) * (j + 1) / ny
                q = [V((X0, Y0, z)), V((X1, Y0, z)), V((X1, Y1, z)), V((X0, Y1, z))]; g.quad(m, q, [(k.x / s, k.y / s) for k in q])
    flat(r, -27, 27, y0, y1, 0, 15); flat(r, -420, -27, c0, c1, 0, 15); flat(r, 27, 420, c0, c1, 0, 15)

    def curb(x0, x1, a, b):
        along = x1 - x0 > b - a; t, e = (x0, x1) if along else (a, b); rg = random.Random(int(x0 * 7 + a))
        while t < e:
            n = min(e, t + 8); dz = rg.uniform(0.0, 0.05)      # 보도보다 늘 조금 높게 (낮으면 틈으로 빛이 샘)
            g.box(c, (t + 0.05, a, -0.5) if along else (x0, t + 0.05, -0.5), (n - 0.05, b, 1.0 + dz) if along else (x1, n - 0.05, 1.0 + dz), 6, skip="d"); t = n
    for sd in (-1, 1):
        # 카메라 쪽(앞) 보도는 화면 아래 구석에만 걸려서 만들지 않고 길로 둠
        curb(*sorted((sd * 27, sd * 28.2)), c1 + 1.2, y1); flat(p, *sorted((sd * 28.2, sd * 420)), c1 + 1.2, y1, 0.98, 10); curb(*sorted((sd * 27, sd * 420)), c1, c1 + 1.2)
        flat(r, *sorted((sd * 27, sd * 200)), y0, c0, 0, 15)
    g.flush("ground", Matrix.Identity(4), "Street")
