# 상가 거리 (thumb_lib 먼저 exec). 건물은 게임의 거리 생성 규칙(StreetBuilder/ShopBuilder)과 같은 치수로 다시 세움:
#   한 칸 24, 한 층 20, 차도 폭 54, 보도(연석~건물) 9, 건물 사이 4~10, 1층 셔터 55%·유리 45%, 위층 창 70%, 꼭대기 모서리 무너짐 35%
#   (상가 부품 원본은 친구 계정 소유라 Studio 가 읽기를 막음 → 원본을 꺼내지 않고 다시 만듦)
# 폐차·도로 균열·웅덩이·차선·풀·판자·잔해·가로등은 게임에 실제로 깔린 우리 원본 그대로.
import random
import mathutils.noise as mnoise
T1K = os.path.join(DATA, "t1k")
EXP = os.path.join(ROOT, "exports")
BAY, FLOOR = 24, 20
WALLS = [(178, 172, 160), (168, 166, 158), (184, 176, 158), (160, 158, 152)]


def rgb(r, g, b):
    return srgb("%02x%02x%02x" % (int(r), int(g), int(b)))


def t1(n):
    p = os.path.join(T1K, n + ".png")
    return p if os.path.exists(p) else None


class Geo:
    """재질별 면 모음 (한 건물 = 재질 수만큼의 메시)."""

    def __init__(self):
        self.d = {}

    def quad(self, mat, pts, uv=None):
        v, f, u = self.d.setdefault(mat, ([], [], []))
        i = len(v)
        v.extend(pts); f.append(tuple(range(i, i + len(pts))))
        u.extend(uv or [(0, 0)] * len(pts))

    def box(self, mat, a, b, s=8.0, M=None, skip=""):
        (x0, y0, z0), (x1, y1, z1) = a, b
        P = lambda x, y, z: Vector((x, y, z))
        F = {"f": ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], 0, 2), "b": ([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], 0, 2),
             "l": ([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], 1, 2), "r": ([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], 1, 2),
             "t": ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], 0, 1), "d": ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)], 0, 1)}
        for k, (pts, i, j) in F.items():
            if k in skip:
                continue
            self.quad(mat, [M @ p for p in pts] if M else pts, [(p[i] / s, p[j] / s) for p in pts])

    def cyl(self, mat, a, b, r, n=8, s=4.0):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        x = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized(); y = d.cross(x)
        R = [x * math.cos(2 * math.pi * i / n) * r + y * math.sin(2 * math.pi * i / n) * r for i in range(n)]
        L = (b - a).length
        for i in range(n):
            j = (i + 1) % n
            self.quad(mat, [a + R[j], a + R[i], b + R[i], b + R[j]], [((i + 1) / n, 0), (i / n, 0), (i / n, L / s), ((i + 1) / n, L / s)])
        self.quad(mat, [b + p for p in reversed(R)]); self.quad(mat, [a + p for p in R])

    def flush(self, name, M, where):
        for mat, (v, f, u) in self.d.items():
            me = bpy.data.meshes.new(name + "_" + mat.name)
            me.from_pydata([tuple(p) for p in v], [], f)
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(u, dtype=np.float32).ravel())
            me.materials.append(mat)
            o = bpy.data.objects.new(me.name, me); o.matrix_world = M
            coll(where).objects.link(o)


# ---------- 재질 ----------
def grime(name, tex, tint, rough=0.9, nor=None, amount=0.55, scale=1.0, spec=0.25):
    """그림 x 색 + 위에서 흘러내린 때·얼룩 (세로로 늘인 잡음 두 겹)."""
    if name in _mats:
        return _mats[name]
    m = material(name, tint, tex=tex, nor=nor, rough=rough, nstr=0.7)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Specular IOR Level"].default_value = spec
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    def noise(sx, sz, detail, lo, hi):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sx, sz)
        nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = detail
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
        nt.links.new(n.outputs[0], r.inputs["Value"])
        return r.outputs["Result"]

    def mul(a, bb, fac, mode="MULTIPLY"):
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        c = [i for i in x.inputs if i.type == "RGBA"]; f = [i for i in x.inputs if i.type == "VALUE"][0]
        if hasattr(fac, "links"):
            nt.links.new(fac, f)
        else:
            f.default_value = fac
        for s, v in zip(c, (a, bb)):
            if hasattr(v, "links"):
                nt.links.new(v, s)
            else:
                s.default_value = (*v, 1)
        return [o for o in x.outputs if o.type == "RGBA"][0]
    col = mul(src, [c * 1.9 for c in tint], 1.0) if src else tint
    streak = noise(0.75 * scale, 0.05 * scale, 4, 0.48, 0.72)
    blotch = noise(0.09 * scale, 0.09 * scale, 6, 0.46, 0.66)
    col = mul(col, (0.30, 0.25, 0.20), streak if amount > 0.8 else mul((0, 0, 0), (amount,) * 3, streak, "MIX"))
    col = mul(col, (0.42, 0.37, 0.31), mul((0, 0, 0), (amount,) * 3, blotch, "MIX"))
    nt.links.new(col, b.inputs["Base Color"])
    return m


def alpha_mat(name, tex, nor=None, rough=0.8, rtex=None, tint=None, metal=0.0, spec=0.5):
    if name in _mats:
        return _mats[name]
    m = material(name, tex=tex, nor=nor, rough=rough, rtex=rtex, metal=metal)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = b.inputs["Base Color"].links[0].from_node
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Specular IOR Level"].default_value = spec
    if tint:
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"
        c = [i for i in x.inputs if i.type == "RGBA"]; [i for i in x.inputs if i.type == "VALUE"][0].default_value = 1
        nt.links.new(t.outputs["Color"], c[0]); c[1].default_value = (*tint, 1)
        nt.links.new([o for o in x.outputs if o.type == "RGBA"][0], b.inputs["Base Color"])
    return m


def mats():
    M = {}
    for i, c in enumerate(WALLS):
        M["wall%d" % i] = grime("st_wall%d" % i, t1("conc_c") if i % 2 == 0 else t1("plas_c"), rgb(*c), nor=t1("conc_n"))
        g = [a * 0.65 + b * 0.35 for a, b in zip(c, (95, 92, 86))]
        M["gwall%d" % i] = grime("st_gwall%d" % i, t1("conc_c"), rgb(*g), nor=t1("conc_n"), amount=0.75)
    M["trim"] = grime("st_trim", t1("conc_c"), srgb("a5a39c"), nor=t1("conc_n"), amount=0.7)
    M["shut"] = grime("st_shut", t1("shut_c"), srgb("96948e"), rough=0.55, amount=0.75, spec=0.5)
    M["metal"] = grime("st_metal", t1("rust_c"), srgb("7a6c5e"), rough=0.6, amount=0.4, spec=0.5)
    M["glass"] = material("st_glass", srgb("20282a"), rough=0.12)
    M["dark"] = material("st_dark", srgb("0e0d0c"), rough=0.95)
    M["frame"] = material("st_frame", srgb("3c3a37"), rough=0.6, metal=0.3)
    M["board"] = grime("st_board", t1("board_c"), srgb("968068"), amount=0.5)
    M["slab"] = grime("st_slab", t1("conc_c"), srgb("8c8a84"), amount=0.5)
    for i in range(1, 7):
        M["sign%d" % i] = grime("st_sign%d" % i, t1("sign%d" % i), (0.42, 0.40, 0.37), rough=0.6, amount=0.7)
    M["leaf"] = material("st_leaf", srgb("5d6b34"), rough=0.6)
    M["leaf2"] = material("st_leaf2", srgb("7a7437"), rough=0.6)
    for n in ("leaf", "leaf2"):
        b = next(x for x in M[n].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Transmission Weight"].default_value = 0.0
        if "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = 0.0
        nt = M[n].node_tree; tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")      # 역광에 비치는 잎
        tr.inputs[0].default_value = (0.42, 0.40, 0.10, 1); mx.inputs[0].default_value = 0.45
        o_ = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
    M["rebar"] = material("st_rebar", srgb("5a3420"), rough=0.8)
    return M


# ---------- 건물 ----------
def wall(g, mat, u0, u1, z0, z1, v, holes, s=9.0, depth=0.9, back=None, rmat=None):
    """구멍 뚫린 앞벽 (v = 앞면 깊이). holes = [(u0,u1,z0,z1)]"""
    us = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]}); zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    V = Vector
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


def shutter(g, M, u0, u1, z0, z1, v, rng):
    """주름 셔터: 홈이 있는 단면을 가로로 민 것 + 밑대 + 양옆 레일. 조금 휘고 찌그러짐."""
    n = max(2, int((z1 - z0) / 0.62)); V = Vector
    du, dz, amp = rng.uniform(u0 + 3, u1 - 3), rng.uniform(z0 + 2, z1 - 4), rng.choice([0, 0.35, 0.7])
    cols = [u0 + (u1 - u0) * i / 10 for i in range(11)]
    off = lambda u, z: v + amp * math.exp(-((u - du) / 4) ** 2 - ((z - dz) / 3) ** 2)
    prof = [(0.0, 0.0), (0.12, -0.16), (0.72, -0.16), (0.84, 0.0), (1.0, 0.0)]
    h = (z1 - z0) / n
    for i in range(n):
        for (a, oa), (b, ob) in zip(prof, prof[1:]):
            za, zb = z0 + (i + a) * h, z0 + (i + b) * h
            for c0, c1 in zip(cols, cols[1:]):
                g.quad(M["shut"], [V((c0, off(c0, za) + oa, za)), V((c1, off(c1, za) + oa, za)), V((c1, off(c1, zb) + ob, zb)), V((c0, off(c0, zb) + ob, zb))],
                       [(c0 / 10, za / 10), (c1 / 10, za / 10), (c1 / 10, zb / 10), (c0 / 10, zb / 10)])
    g.box(M["metal"], (u0, v - 0.3, z0 - 0.1), (u1, v + 0.1, z0 + 0.45))
    for u in (u0, u1 - 0.5):
        g.box(M["metal"], (u, v - 0.45, 0), (u + 0.5, v + 0.1, z1))


def planks(g, M, u0, u1, z0, z1, v, rng):
    z = z0 + rng.uniform(0, 0.6)
    while z < z1 - 0.8:
        w = rng.uniform(0.9, 1.4)
        if rng.random() < 0.86:
            a = rng.uniform(-3, 3); mid = Vector(((u0 + u1) / 2 + rng.uniform(-.3, .3), v, z + w / 2)); L = (u1 - u0) / 2 + rng.uniform(0, 0.8)
            R = Matrix.Translation(mid) @ Matrix.Rotation(math.radians(a), 4, "Y")
            g.box(M["board"], (-L, -0.14, -w / 2), (L, 0.1, w / 2), 6.0, R)
        z += w + rng.uniform(0.05, 0.5)


def ivy(g, M, u0, u1, z0, z1, v, rng, dens=1.0):
    """벽에 붙은 잎 뭉치 (줄기는 안 그림). 잡음이 높은 곳에만 자라 가장자리가 불규칙."""
    s = rng.uniform(0, 99); n = int((u1 - u0) * (z1 - z0) * 6.5 * dens)
    for _ in range(n):
        u, z = rng.uniform(u0, u1), rng.uniform(z0, z1)
        if mnoise.noise((u * 0.14 + s, z * 0.09, s)) + (z1 - z) / (z1 - z0) * -0.25 + 0.10 < 0:
            continue
        r = rng.uniform(0.26, 0.56); a = rng.uniform(0, 6.28); t = rng.uniform(0.15, 0.9)
        d = Vector((math.cos(a) * r, 0, math.sin(a) * r)); e = Vector((-math.sin(a) * r * 0.62, 0, math.cos(a) * r * 0.62)); o = Vector((0, -t * r, 0))
        c = Vector((u, v - rng.uniform(0.05, 0.7), z))
        g.quad(M["leaf"] if rng.random() < 0.65 else M["leaf2"], [c - d, c + e + o, c + d + o * 0.5, c - e + o])


def building(pos, yaw, bays, depth, floors, seed, detail=2, collapse=None, ivy_d=0.8, where="Street", kinds=None):
    """pos = 앞면 왼쪽 모서리(바닥), yaw = 앞면이 볼 방향(도, 0 = -Y 를 봄). 앞면은 로컬 v = 0, 안쪽이 +v."""
    rng = random.Random(seed); g = Geo(); M = MT
    k = rng.randrange(4); W, D, H = bays * BAY, depth * BAY, floors * FLOOR
    wm, gm = M["wall%d" % k], M["gwall%d" % k]
    if collapse is None:
        collapse = rng.random() < 0.35
    cside = rng.choice([0, 1]); top = floors - 1
    # 1층
    for i in range(bays):
        u = i * BAY; hole = (u + 1.5, u + 22.5, 0, 14.6)
        wall(g, gm, u, u + BAY, 0, FLOOR, 0, [hole])
        kind = kinds[i] if kinds else ("shut" if rng.random() < 0.55 else "glass")
        g.box(M["dark"], (hole[0], 1.4, 0), (hole[1], 1.5, 14.6))
        if kind == "shut":
            shutter(g, M, hole[0], hole[1], rng.choice([0.2, 0.2, 0.2, 2.6]), 14.6, 0.6, rng)
        else:
            if rng.random() < 0.5:
                planks(g, M, hole[0], hole[1], 0.3, 13.8, 0.15, rng)
            g.box(M["glass"], (hole[0], 0.95, 1.6), (hole[1], 1.0, 14.6))
            for x in (hole[0], hole[0] + 7, hole[0] + 14, hole[1] - 0.4):
                g.box(M["frame"], (x, 0.7, 0), (x + 0.4, 1.1, 14.6))
            g.box(M["metal"], (hole[0], 0.6, 0), (hole[1], 1.1, 1.6)); g.box(M["frame"], (hole[0], 0.7, 10.4), (hole[1], 1.1, 10.8))
        # 간판띠
        g.box(M["trim"], (u, -0.7, 15.2), (u + BAY, 0.0, 15.9)); g.box(M["trim"], (u, -0.6, 19.3), (u + BAY, 0.0, 20.2))
        if rng.random() < 0.8:
            a = rng.choice([0, 0, 0, -4, 5]); R = Matrix.Translation((u + 12, -0.55, 17.6)) @ Matrix.Rotation(math.radians(a), 4, "Y")
            g.box(M["sign%d" % rng.randint(1, 6)], (-10.2, -0.22, -1.55), (10.2, 0.3, 1.55), 8.0, R)
    # 위층
    for f in range(1, floors):
        z = f * FLOOR
        for i in range(bays):
            u = i * BAY
            gone = collapse and f == top and i == (0 if cside == 0 else bays - 1)
            if gone:
                broken(g, M, wm, u, z, cside, D, rng)
                continue
            if rng.random() < 0.8:
                hs = [(u + 12 + s * 6 - 3.15, u + 12 + s * 6 + 3.15, z + 6.3, z + 14.6) for s in (-1, 1)]
            else:
                hs = []
            wall(g, wm, u, u + BAY, z, z + FLOOR, 0, hs)
            for a, b, c, d in hs:
                r = rng.random()
                g.box(M["dark"], (a, 0.9, c), (b, 1.0, d))
                if r > 0.2:
                    g.box(M["glass"], (a, 0.72, c), (b, 0.78, d))
                if r > 0.85:
                    planks(g, M, a - 0.3, b + 0.3, c, d, -0.1, rng)
                if detail > 0:
                    for x in (a, (a + b) / 2 - 0.15, b - 0.3):
                        g.box(M["frame"], (x, 0.45, c), (x + 0.3, 0.8, d))
                    for y in (c, d - 0.3, c + 5.4):
                        g.box(M["frame"], (a, 0.45, y), (b, 0.8, y + 0.3))
                    g.box(M["trim"], (a - 0.5, -0.45, c - 0.55), (b + 0.5, 0.05, c)); g.box(M["trim"], (a - 0.4, -0.22, d), (b + 0.4, 0.05, d + 0.6))
                if rng.random() < 0.3 and detail > 0:
                    x = (a + b) / 2 + rng.uniform(-1, 1)
                    g.box(M["shut"], (x - 1.6, -1.6, c - 3.4), (x + 1.6, -0.3, c - 1.2), 6); g.box(M["metal"], (x - 1.2, -1.64, c - 3.1), (x + 0.5, -1.58, c - 1.5), 6)
                    g.box(M["trim"], (x - 1.8, -1.6, c - 3.7), (x + 1.8, 0, c - 3.4))
            g.box(M["trim"], (u, -0.25, z), (u + BAY, 0.02, z + 1.0))
    # 옆벽·뒷벽·지붕
    zt = H if not collapse else H - FLOOR
    for x0, nm in ((0.0, "l"), (W, "r")):
        hcol = collapse and ((cside == 0) == (nm == "l"))
        z1 = H - FLOOR if hcol else H
        pts = [Vector((x0, D, 0)), Vector((x0, 0, 0)), Vector((x0, 0, z1)), Vector((x0, D, z1))]
        if nm == "r":
            pts = [pts[1], pts[0], pts[3], pts[2]]
        g.quad(wm, pts, [(p.y / 9, p.z / 9) for p in pts])
        for f in range(1, floors - (1 if hcol else 0)):
            for y in range(depth):
                if rng.random() < 0.45:
                    a = y * BAY + 9; e = -0.05 if nm == "l" else 0.05
                    g.box(M["glass"], (x0 + min(e, 0), a, f * FLOOR + 6.5), (x0 + max(e, 0), a + 6, f * FLOOR + 14.5))
                    g.box(M["trim"], (x0 - 0.3, a - 0.4, f * FLOOR + 5.9), (x0 + 0.3, a + 6.4, f * FLOOR + 6.5))
    g.quad(wm, [Vector((W, D, 0)), Vector((0, D, 0)), Vector((0, D, H)), Vector((W, D, H))])
    a, b = (BAY if collapse and cside == 0 else 0), (W - BAY if collapse and cside == 1 else W)
    if b > a:
        g.box(M["slab"], (a, 0, H - 0.5), (b, D, H + 0.1))
        for A, B in (((a, -0.1, H), (b, 0.9, H + 3)), ((a, D - 1, H), (b, D, H + 3)), ((a, 0, H), (a + 1, D, H + 3)), ((b - 1, 0, H), (b, D, H + 3))):
            g.box(wm, A, B, 9)
        g.box(M["trim"], (a - 0.3, -0.5, H + 3), (b + 0.3, 1.1, H + 3.4)); g.box(M["trim"], (a, -0.3, H), (b, 0.02, H + 0.8))
        if rng.random() < 0.6:      # 옥상 물탱크·환기통
            x, y = rng.uniform(a + 4, b - 8), rng.uniform(4, D - 10)
            g.cyl(M["metal"], (x, y, H + 2.2), (x, y, H + 9.5), 3.0, 14)
            for q in ((-2, -2), (2, -2), (2, 2), (-2, 2)):
                g.box(M["metal"], (x + q[0] - .2, y + q[1] - .2, H), (x + q[0] + .2, y + q[1] + .2, H + 2.4))
        x = rng.uniform(a + 3, b - 6); g.box(M["slab"], (x, D * .4, H), (x + 5, D * .4 + 5, H + 5))
    # 배관·세로 간판
    for _ in range(rng.randint(0, 2)):
        x = rng.choice([0.9, W - 0.9, BAY * rng.randint(1, bays) - 0.2 if bays > 1 else 0.9])
        g.cyl(M["metal"], (x, -0.45, 0.5), (x, -0.45, zt - 1), 0.3, 6)
    if rng.random() < 0.7:
        x = rng.choice([1.2, W - 1.2]); z = FLOOR + rng.uniform(3, 8)
        g.box(M["trim"], (x - 0.4, -3.2, z), (x + 0.4, -0.9, z + 11)); g.box(M["sign%d" % rng.randint(1, 6)], (x - 0.5, -3.0, z + 0.6), (x + 0.5, -1.1, z + 10.4), 6)
        g.box(M["frame"], (x - 0.15, -1.0, z + 2), (x + 0.15, 0, z + 2.4)); g.box(M["frame"], (x - 0.15, -1.0, z + 8.5), (x + 0.15, 0, z + 8.9))
    if ivy_d and detail > 0:
        for _ in range(rng.randint(1, 3)):
            u = rng.uniform(0, W - 12); w = rng.uniform(9, 18); z1 = rng.uniform(0.5, 1.0) * zt
            ivy(g, M, u, min(W, u + w), max(0, z1 - rng.uniform(16, 34)), z1, -0.2, rng, ivy_d)
        ivy(g, M, 0, W, max(zt - 9, 0), zt + 3, -0.4, rng, ivy_d * 0.6)
    g.flush("BD%d" % seed, Matrix.Translation(pos) @ Matrix.Rotation(math.radians(yaw), 4, "Z"), where)
    return W, D, H


def broken(g, M, wm, u, z, side, D, rng):
    """무너진 꼭대기 모서리: 비스듬히 깨진 앞벽 + 드러난 바닥판·철근 + 뒷벽 조각."""
    s = rng.uniform(0, 99); n = 16
    xs = [u + BAY * i / n for i in range(n + 1)]
    def hgt(i):
        t = i / n if side == 0 else 1 - i / n
        return max(0.4, min(FLOOR, FLOOR * (t ** 1.3) * 1.05 + 5.0 * mnoise.noise((i * 0.55, s, 0)) + 1.5 * mnoise.noise((i * 1.7, s, 4))))
    H = [hgt(i) for i in range(n + 1)]
    for i in range(n):
        a, b = xs[i], xs[i + 1]; p = [Vector((a, 0, z)), Vector((b, 0, z)), Vector((b, 0, z + H[i + 1])), Vector((a, 0, z + H[i]))]
        g.quad(wm, p, [(q.x / 9, q.z / 9) for q in p])
        q = [p[3], p[2], p[2] + Vector((0, 1, 0.3)), p[3] + Vector((0, 1, 0.3))]
        g.quad(M["slab"], q); r = [Vector((b, 1, z)), Vector((a, 1, z)), p[3] + Vector((0, 1, .3)), p[2] + Vector((0, 1, .3))]; g.quad(M["slab"], r, [(t.x / 9, t.z / 9) for t in r])
        if rng.random() < 0.5:
            c = Vector((a, 0.5, z + H[i])); g.cyl(M["rebar"], c - Vector((0, 0, 1)), c + Vector((rng.uniform(-.8, .8), rng.uniform(-.6, .6), rng.uniform(1.2, 3.2))), 0.09, 5)
    g.box(M["slab"], (u, 0, z - 0.6), (u + BAY, D, z + 0.1)); g.box(wm, (u, D - 1, z), (u + BAY, D, z + 13), 9)
    x = u + BAY if side == 0 else u
    g.box(wm, (x - 0.5, 0.5, z), (x + 0.5, D, z + FLOOR), 9)
    for _ in range(9):
        c = Vector((u + rng.uniform(2, 22), rng.uniform(1, 9), z + 0.6)); r = rng.uniform(0.6, 2.2)
        g.box(M["slab"], (-r, -r * .7, -r * .35), (r, r * .7, r * .35), 6, Matrix.Translation(c) @ Euler((rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.uniform(0, 3))).to_matrix().to_4x4())


# ---------- 우리 원본 부품 ----------
_kits = {}


def kit(path):
    """FBX 하나를 읽어 {이름: 메시}. 물체는 지움."""
    if path in _kits:
        return _kits[path]
    old = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, path))
    out = {}
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type == "MESH":
            me = o.data; me.transform(o.matrix_world.to_3x3().to_4x4())
            out[o.name.split(".")[0]] = me
        bpy.data.objects.remove(o)
    _kits[path] = out
    return out


def place(me, mat, x, y, z, rot=0.0, s=1.0, tilt=(0, 0), where="Props"):
    if not me.materials or me.materials[0] is not mat:
        me = me.copy() if me.materials and me.materials[0] and me.materials[0].name.startswith("k_") else me
        me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new("K_" + me.name, me)
    sc_ = s if isinstance(s, (tuple, list)) else (s, s, s)
    o.matrix_world = STM @ Matrix.Translation((x, y, z)) @ Euler((math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))).to_matrix().to_4x4() @ Matrix.Diagonal((*sc_, 1))
    coll(where).objects.link(o)
    return o


WK = {"Glass": ("3c464c", .15, 0), "GlassCrack": ("a5aaa5", .3, 0), "Interior": ("2a2723", .9, 0), "Trim": ("242425", .6, 0), "Light": ("cdc8b4", .2, 0),
      "TailLight": ("82201a", .25, 0), "Tire": ("222120", .9, 0), "Hub": ("604a36", .7, .4), "Metal": ("4c3a2d", .7, .4)}


def wreck(typ, var, paint, x, y, rot, z=0.0, tilt=(0, 0)):
    for n, me in kit(r"wreck\Wreck_%s_%s.fbx" % (typ, var)).items():
        tag = n.split("_")[-1]
        if tag == "Body":
            m = material("k_w%s_%s" % (typ, paint), tex=t1("w%s_%s" % (typ, paint)), nor=t1("w%s_n" % typ), rtex=t1("w%s_r" % typ), metal=0.15)
        else:
            c = WK.get(tag, WK["Metal"]); m = material("k_wk_" + tag, srgb(c[0]), rough=c[1], metal=c[2])
        place(me, m, x, y, z, rot, 1.0, tilt)


def lamp(x, y, side, lean=0.0, spin=0.0):
    j = json.load(open(os.path.join(DATA, "lamp.json"))); v = np.array(j["v"])
    if "lamp" not in _kits:
        v = v / (v.max(0) - v.min(0)) * np.array(j["size"]); me = bpy.data.meshes.new("lamp")
        me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1] - v[:, 1].min()], 1).tolist(), [], j["f"]); me.validate(); _kits["lamp"] = me
    place(_kits["lamp"], material("k_lamp", srgb("5a4c42"), rough=0.6, metal=0.5), x, y, 1.0, (0 if side > 0 else 180) + spin, 1.0, (lean, lean * 0.6))


# ---------- 길 ----------
def asphalt():
    m = grime("st_road", t1("asphalt_c"), (0.75, 0.72, 0.70), rough=0.80, nor=t1("asphalt_n"), amount=0.45, scale=0.9, spec=0.45)
    next(n for n in m.node_tree.nodes if n.type == "NORMAL_MAP").inputs["Strength"].default_value = 1.3
    return m


def ground(length, y0, cross):
    """차도(가운데 0, ±27) + 연석 + 보도. cross = 왼쪽 교차로 (y 시작, y 끝)."""
    g = Geo(); r, c, p = asphalt(), MT["trim"], grime("st_walk", t1("pave_c") or t1("conc_c"), (0.55, 0.53, 0.50), amount=0.6, nor=t1("conc_n"))
    V = Vector
    def flat(m, x0, x1, a, b, z, s):
        n = max(1, int((b - a) / 40))
        for i in range(n):
            u, w = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            q = [V((x0, u, z)), V((x1, u, z)), V((x1, w, z)), V((x0, w, z))]; g.quad(m, q, [(k.x / s, k.y / s) for k in q])
    flat(r, -27, 27, y0, length, 0, 15)
    for sd in (-1, 1):
        spans = [(y0, length)]
        if sd < 0 and cross:
            spans = [(y0, cross[0]), (cross[1], length)]
            flat(r, -400, -27, cross[0], cross[1], 0, 22)
        for a, b in spans:
            y = a
            while y < b:
                e = min(b, y + 8); g.box(c, (min(sd * 27, sd * 28.2), y + 0.05, -0.5), (max(sd * 27, sd * 28.2), e - 0.05, 1.0), 6, skip="d"); y = e
            flat(p, *sorted((sd * 28.2, sd * 120)), a, b, 0.98, 14)
    g.flush("ground", STM, "Street")
