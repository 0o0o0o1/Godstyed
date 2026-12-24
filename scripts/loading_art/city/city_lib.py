# 도시 로딩 그림 부품 (base_lib.py, base_street.py 다음에 exec). 좌표: 길 방향 +Y, 카메라 y = 0, 1 단위 = 1 스터드
# 게임 원본 = 백화점(DS)·광장 건물(BK)·소방서(FS): 도시 맵에서 읽어 둔 exports/geo/*.obj / 사무실·병원·버스·덩굴·폐차·가로등·신호등·길 조각: 우리 FBX
T1K = os.path.join(EXP, "loading_art_city", "tex")
STM = Matrix.Identity(4)


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def boxuv(me, s):
    """면 방향에 따라 옆·위에서 내려찍은 UV (s 스터드 = 그림 한 장)"""
    n = len(me.loops); co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    li = np.empty(n, dtype=np.int32); me.loops.foreach_get("vertex_index", li)
    fn = np.empty(len(me.polygons) * 3, dtype=np.float32); me.polygons.foreach_get("normal", fn); lt = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("loop_total", lt)
    a = np.repeat(np.abs(fn.reshape(-1, 3)).argmax(1), lt); p = co[li]
    uv = np.where((a == 0)[:, None], p[:, [1, 2]], np.where((a == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]])) / s
    lay = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", uv.astype(np.float32).ravel())


def leaf_mat(name="c_leaf", gain=1.0):
    """게임 덩굴 잎. 잎마다 색이 조금씩 다르고(바랜 초록 ~ 마른 갈색) 뒤에서 오는 빛이 비침"""
    if name in _mats:
        return _mats[name]
    m = material(name, tex=t1("leaf_c"), rough=0.62); nt = m.node_tree; b = bsdf(m)
    g = nt.nodes.new("ShaderNodeNewGeometry"); r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    cols = [(0.0, "46583a"), (0.30, "5c7049"), (0.58, "758756"), (0.80, "919762"), (0.93, "9c8d5c"), (1.0, "7a6042")]
    while len(e) < len(cols):
        e.new(0.5)
    for q, (p, h) in zip(e, cols):
        q.position = p; q.color = (*srgb(h), 1)
    nt.links.new(g.outputs["Random Per Island"], r.inputs[0])
    tx = b.inputs["Base Color"].links[0].from_node; bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(tx.outputs[0], bw.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.01, 0.14, 1.0 * gain, 1.5 * gain
    nt.links.new(bw.outputs[0], mr.inputs["Value"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; c = [i for i in x.inputs if i.type == "RGBA"]; [i for i in x.inputs if i.type == "VALUE"][0].default_value = 1
    nt.links.new(r.outputs[0], c[0]); nt.links.new(mr.outputs[0], c[1]); col = [o for o in x.outputs if o.type == "RGBA"][0]
    nt.links.new(col, b.inputs["Base Color"]); b.inputs["Specular IOR Level"].default_value = 0.3
    tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"); nt.links.new(col, tr.inputs[0]); mx.inputs[0].default_value = 0.5
    o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def cmats():
    C = lambda h: srgb(h)
    G = lambda n, t, h, s, **k: (grime("c_" + n, t1(t + "_c"), C(h), nor=t1(t + "_n"), **k), s)
    M = {"wallA": G("wallA", "conc", "aaa69a", 22, amount=0.72), "wallA2": G("wallA2", "conc", "8f8b80", 18, amount=0.8), "trim": G("trim", "conc", "a3a094", 16, amount=0.75), "slab": G("slab", "conc", "7d7a72", 14, amount=0.6),
         "in": G("in", "conc", "6d6a62", 18, amount=0.6), "brick": G("brick", "brick", "9a8378", 11, amount=0.7), "ext": G("ext", "hext", "b0ab9c", 20, amount=0.75), "oext": G("oext", "oext", "a6a093", 16, amount=0.75),
         "band": G("band", "oband", "9a9083", 14, amount=0.8), "teal": G("teal", "plas", "7f938b", 18, amount=0.8), "sand": G("sand", "plas", "a89d86", 18, amount=0.8), "grayp": G("grayp", "plas", "8f9290", 18, amount=0.8),
         "roof": G("roof", "roof", "6f7068", 20, amount=0.6), "stone": G("stone", "ostone", "8b8982", 16, amount=0.6)}
    M["metal"] = (grime("c_metal", t1("rust_c"), C("6f6358"), rough=0.6, amount=0.4, spec=0.5), 6); M["rust"] = (material("c_rust", C("5a3a28"), rough=0.8), 6)
    M["glass"] = (material("c_glass", C("222b2b"), rough=0.10), 10); M["glassd"] = (material("c_glassd", C("39423f"), rough=0.35), 10)
    M["dark"] = (material("c_dark", C("171816"), rough=0.95), 10); M["frame"] = (material("c_frame", C("45443f"), rough=0.6, metal=0.3), 6)
    M["bark"] = (material("c_bark", C("5b5247"), rough=0.9), 4); M["leaf"] = (leaf_mat(), 0)
    return M


# ---------- 게임 건물 원본 ----------
import bmesh
_src = {}


def drop_leaves(me, bad):
    """잎 한 장(이어진 면 덩어리)의 가운데가 bad 이면 통째로 지움"""
    bm = bmesh.new(); bm.from_mesh(me); seen, kill = set(), []
    for v in bm.verts:
        if v in seen or not bad(v.co):
            continue
        st, isl = [v], {v}
        while st:
            for e in st.pop().link_edges:
                for q in e.verts:
                    if q not in isl:
                        isl.add(q); st.append(q)
        seen |= isl
        if bad(sum((q.co for q in isl), Vector()) / len(isl)):
            kill += isl
    print("잎 뺌", me.name, len(kill), "점"); bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(me); bm.free()


def load_src(key, path):
    """OBJ/FBX → [(이름, 메시)] (원본 좌표 그대로)"""
    if key in _src:
        return _src[key]
    out = []
    if path.endswith(".obj"):
        V, objs = [], []
        for l in open(os.path.join(EXP, path), encoding="utf-8"):
            if l.startswith("o "):
                objs.append((l[2:].strip(), []))
            elif l.startswith("v "):
                V.append(tuple(map(float, l[2:].split())))
            elif l.startswith("f "):
                objs[-1][1].append([int(i) - 1 for i in l[2:].split()])
        for n, F in objs:
            if n == "DS_roof":                       # 무너진 모서리 위에 얹혀 떠 보이는 토막 하나는 뺌
                F = [f for f in F if not all(69 < V[i][0] < 77 and 281 < V[i][1] < 293 and V[i][2] > 79 for i in f)]
            us = sorted({i for f in F for i in f}); r = {o: k for k, o in enumerate(us)}; me = bpy.data.meshes.new(n)
            me.from_pydata([V[i] for i in us], [], [[r[i] for i in f] for f in F]); me.validate(); me.update(); out.append((n, me))
    else:
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, path))
        for o in [o for o in bpy.data.objects if o not in old]:
            if o.type == "MESH":
                o.data.transform(o.matrix_world)
                if "Leaves" in o.name and path.startswith("DS_"):          # 지붕 모서리 밖 허공으로 뻗은 잎은 뺌
                    drop_leaves(o.data, lambda c: c[2] > 76 and c[0] > 129.0)
                out.append((o.name.split(".")[0], o.data))
            bpy.data.objects.remove(o)
    _src[key] = out
    return out


BLD = {  # 이름: (파일들, {메시 끝 이름: 재질}, 안 쓰는 것)
    "DS": (["geo/DS.obj", "DS_IvyCH.fbx"], {"uwall": "wallA", "gwall": "wallA2", "trim": "trim", "floor": "in", "roof": "roof", "part": "in", "stairs": "slab", "Trunk": "bark"}),
    "BK": (["geo/BK.obj", "BK_IvyCH.fbx"], {"uwall": "stone", "gwall": "stone", "trim": "trim", "floor": "in", "roof": "roof", "part": "in", "stairs": "slab", "Trunk": "bark"}),
    "FS": (["geo/FS.obj", "FS_IvyCH.fbx"], {"uwall": "brick", "gwall": "brick", "twall": "brick", "trim": "trim", "floor": "in", "roof": "roof", "part": "in", "stairs": "slab", "rebar": "rust", "rubble": "brick", "door": "metal"}),
    "OF": (["Office.fbx", "Office_IvyCH.fbx"], {"band": "band", "ceil": "in", "conc": "slab", "ext": "oext", "glass": "glass", "metal": "frame", "plaster": "in", "ramp": "slab", "stone": "stone", "tile": "in", "trim": "trim", "carpet": "in", "roof": "roof"}),
    "HM": (["HospitalMain_Shell4.fbx", "HospitalMain_IvyCH.fbx"], {"ext": "ext", "ceil": "in", "floor": "in", "metal": "frame", "plaster": "in", "trim": "trim", "roof": "roof"}),
}


def put_building(key, world, skip=()):
    files, table = BLD[key]; n = 0
    for f in files:
        for name, me in load_src(key + f, f):
            if "Stems" in name or "Moss" in name or any(s in name for s in skip):
                continue
            if "Leaves" in name:
                mat, s = CM["leaf"]
            else:
                k = next((v for t, v in table.items() if name.endswith(t)), "slab"); mat, s = CM[k]
            if not me.get("done"):
                if s:
                    boxuv(me, s)
                me.materials.clear(); me.materials.append(mat); me["done"] = 1
                if "Leaves" not in name and "Trunk" not in name:
                    me.shade_flat()
            o = bpy.data.objects.new(key + "_" + name, me); o.matrix_world = world; coll("Bld_" + key).objects.link(o); n += len(me.polygons)
    return n


def at(x, y, z=0.0, rot=0.0, about=(0, 0)):
    """원본 좌표의 about 점을 (x, y) 로 옮기고 rot 도 돌림"""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Translation((-about[0], -about[1], 0))


# ---------- 멀리 선 고층 건물 (새로 만듦: 게임 건물과 같은 층높이 20·창 비율·재질. 특정 건물을 본뜨지 않음) ----------
def tower(name, x, y, nx, ny, nf, style, seed, bay=17.0, fl=20.0, bite=None, holes=(), rot=0.0, ivy_n=0, lod=1, setback=None, where="Towers"):
    """nx·ny = 가로·세로 칸 수, nf = 층수. 앞면 = -Y. bite = [(i, j, f, ri, rj, rf)] 무너져 없어진 덩어리(칸 단위 타원체), holes = [(면, 칸, 층, 반지름)] 벽만 뚫린 곳
    setback = (층, 양옆 줄일 칸) : 그 층부터 좁아짐"""
    rng = random.Random(seed); g = Geo(); ns = rng.uniform(0, 99)
    W = {"punch": "wallA", "ribbon": "oext", "pier": "teal", "sand": "sand", "gray": "grayp", "brick": "brick"}[style]; wm, ws = CM[W]; tm, ts = CM["trim"]; sm, ss_ = CM["slab"]; dk = CM["dark"][0]; im = CM["in"][0]
    kind = {"punch": "punch", "ribbon": "ribbon", "pier": "pier", "sand": "punch", "gray": "pier", "brick": "punch"}[style]
    def inside(i, j, f):
        if not (0 <= i < nx and 0 <= j < ny and 0 <= f < nf):
            return False
        if setback and f >= setback[0] and not (setback[1] <= i < nx - setback[1] and setback[1] <= j < ny - setback[1]):
            return False
        for (a, b, c, ra, rb, rc) in (bite or ()):
            q = ((i - a) / ra) ** 2 + ((j - b) / rb) ** 2 + ((f - c) / rc) ** 2
            if q < 1 + 0.55 * mnoise.noise((i * 0.8 + ns, j * 0.8, f * 0.55)):
                return False
        return True
    ex = {(i, j, f) for i in range(nx) for j in range(ny) for f in range(nf) if inside(i, j, f)}
    # 밑이 없어진 칸은 같이 무너짐
    for f in range(1, nf):
        for i in range(nx):
            for j in range(ny):
                if (i, j, f) in ex and (i, j, f - 1) not in ex:
                    ex.discard((i, j, f))
    X = lambda i: (i - nx / 2) * bay
    Y = lambda j: j * bay
    V = Vector
    def face(side, i, j):
        """바깥 벽면 자리: (왼쪽 아래 점, 오른쪽 방향, 안쪽 방향)"""
        return {"f": (V((X(i), Y(j), 0)), V((1, 0, 0)), V((0, 1, 0))), "b": (V((X(i + 1), Y(j + 1), 0)), V((-1, 0, 0)), V((0, -1, 0))),
                "l": (V((X(i), Y(j + 1), 0)), V((0, -1, 0)), V((1, 0, 0))), "r": (V((X(i + 1), Y(j), 0)), V((0, 1, 0)), V((-1, 0, 0)))}[side]
    def q(mat, o, u, n, a, b, c, d, dep=0.0, s=18.0):
        p = [o + u * a + n * dep + V((0, 0, c)), o + u * b + n * dep + V((0, 0, c)), o + u * b + n * dep + V((0, 0, d)), o + u * a + n * dep + V((0, 0, d))]
        g.quad(mat, p, [((t.x + t.y) / s, t.z / s) for t in p])
    def bx(mat, o, u, n, a, b, c, d, d0, d1, s=16.0):
        """벽에 붙은 상자 (d0 = 바깥으로 나온 깊이(음수), d1 = 안쪽)"""
        P = lambda e, k, z: o + u * e + n * k + V((0, 0, z))
        for pts in ([P(a, d0, c), P(b, d0, c), P(b, d0, d), P(a, d0, d)], [P(a, d1, c), P(a, d0, c), P(a, d0, d), P(a, d1, d)], [P(b, d0, c), P(b, d1, c), P(b, d1, d), P(b, d0, d)],
                    [P(a, d0, d), P(b, d0, d), P(b, d1, d), P(a, d1, d)], [P(a, d1, c), P(b, d1, c), P(b, d0, c), P(a, d0, c)]):
            g.quad(mat, pts, [((t.x + t.y) / s, t.z / s) for t in pts])
    def window(o, u, n, a, b, c, d):
        for pts in ([(a, 0, c), (a, 0, d), (a, 1.3, d), (a, 1.3, c)], [(b, 0, d), (b, 0, c), (b, 1.3, c), (b, 1.3, d)], [(a, 0, d), (b, 0, d), (b, 1.3, d), (a, 1.3, d)], [(b, 0, c), (a, 0, c), (a, 1.3, c), (b, 1.3, c)]):
            P = [o + u * e + n * k + V((0, 0, z)) for e, k, z in pts]; g.quad(wm, P, [((t.x + t.y) / ws, t.z / ws) for t in P])
        r = rng.random()
        if r < 0.42:
            q(dk, o, u, n, a, b, c, d, 5.0)
        elif r < 0.60:                       # 반쯤 깨진 유리
            m = a + (b - a) * rng.choice((0.33, 0.5, 0.66)); q(dk, o, u, n, a, b, c, d, 5.0); q(CM["glass"][0], o, u, n, a, m, c, d, 1.3)
        elif r < 0.92:
            q(CM["glass"][0], o, u, n, a, b, c, d, 1.3)
        else:
            q(CM["glassd"][0], o, u, n, a, b, c, d, 1.3)
        if lod and r > 0.42:
            for e in ((a + b) / 2,):
                bx(CM["frame"][0], o, u, n, e - 0.2, e + 0.2, c, d, 0.8, 1.35)
    hole = {}
    for (sd, hi, hf, rr) in holes:
        for a in range(-4, 5):
            for b in range(-4, 5):
                if (a / rr) ** 2 + (b / rr) ** 2 < 1 + 0.5 * mnoise.noise((a * 0.9 + ns, b * 0.9, 3.3)):
                    hole[(sd, hi + a, hf + b)] = 1
    for (i, j, f) in sorted(ex):
        z = f * fl; openside = False
        for sd, (di, dj) in {"f": (0, -1), "b": (0, 1), "l": (-1, 0), "r": (1, 0)}.items():
            nb = (i + di, j + dj, f)
            if nb in ex:
                continue
            lvl = setback and f >= setback[0]; e0, e1 = (setback[1], nx - 1 - setback[1]) if lvl else (0, nx - 1); h0, h1 = (setback[1], ny - 1 - setback[1]) if lvl else (0, ny - 1)
            outer = {"f": j == h0, "b": j == h1, "l": i == e0, "r": i == e1}[sd]; k = i if sd in "fb" else j
            o, u, n = face(sd, i, j); o = o + V((0, 0, z))
            if not outer or (sd, k, f) in hole:
                openside = True
                q(dk if rng.random() < 0.25 else im, o, u, n, 0, bay, 0, fl, bay * rng.uniform(0.55, 0.95))         # 안쪽 칸막이 벽
                if outer and rng.random() < 0.5:                                                                 # 덜 떨어진 벽 조각
                    w = rng.uniform(2, 6); a = rng.choice((0, bay - w)); q(wm, o, u, n, a, a + w, 0, rng.uniform(4, fl), 0.0, ws)
                continue
            top_open = (i, j, f + 1) not in ex and f < nf - 1 and not (setback and f == setback[0] - 1)
            if top_open and rng.random() < 0.8:                                                                  # 무너진 자리 밑: 들쭉날쭉 깨진 벽
                m = 7; H = [fl * min(1, max(0.08, 0.45 + 0.75 * mnoise.noise((k * 1.0 + t / m + ns, f * 1.3, 7.7)) + rng.uniform(-.12, .12))) for t in range(m + 1)]
                for t in range(m):
                    a, b = bay * t / m, bay * (t + 1) / m; p = [o + u * a, o + u * b, o + u * b + V((0, 0, H[t + 1])), o + u * a + V((0, 0, H[t]))]; g.quad(wm, p, [((c.x + c.y) / ws, c.z / ws) for c in p])
                    p2 = [p[3], p[2], p[2] + n * 1.4, p[3] + n * 1.4]; g.quad(sm, p2, [(c.x / 9, c.y / 9) for c in p2])
                continue
            if sd == "b":
                q(wm, o, u, n, 0, bay, 0, fl, 0, ws); continue
            if f == 0:
                a, b, c, d = 2.0, bay - 2.0, 0.0, 14.5
            elif kind == "ribbon":
                a, b, c, d = 0.5, bay - 0.5, 7.0, 16.5
            elif kind == "pier":
                a, b, c, d = 4.2, bay - 4.2, 3.2, 17.4
            else:
                a, b, c, d = bay / 2 - 4.6, bay / 2 + 4.6, 4.2, 16.2
            q(wm, o, u, n, 0, a, 0, fl, 0, ws); q(wm, o, u, n, b, bay, 0, fl, 0, ws); q(wm, o, u, n, a, b, d, fl, 0, ws)
            if c > 0:
                q(wm, o, u, n, a, b, 0, c, 0, ws)
            window(o, u, n, a, b, c, d)
            if kind == "ribbon":
                bx(CM["band"][0], o, u, n, 0, bay, 0.0, 6.3, -0.9, 0)
            elif kind == "pier":
                bx(tm, o, u, n, 0, 2.2, 0, fl, -1.5, 0)
                if lod:
                    bx(tm, o, u, n, a, b, c - 0.8, c, -0.5, 0)
            else:
                bx(tm, o, u, n, 0, bay, fl - 1.0, fl, -0.7, 0)
                if lod:
                    bx(tm, o, u, n, a - 0.6, b + 0.6, c - 0.8, c, -0.7, 0)
                    if rng.random() < 0.18:                                                                    # 실외기
                        e = rng.uniform(a, b - 3.2); bx(CM["metal"][0], o, u, n, e, e + 3.2, c - 4, c - 1.6, -2.0, -0.4)
        # 바닥판·기둥 (열린 칸), 지붕
        x0, x1, y0, y1 = X(i), X(i + 1), Y(j), Y(j + 1)
        roof = (i, j, f + 1) not in ex
        if openside or roof:
            for zz in ((z, z + fl) if roof else (z,)):
                e = [rng.uniform(-1.6, 0.8) if (i + a, j + b, f) not in ex and openside else 0 for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                g.box(sm if zz == z or not roof else CM["roof"][0], (x0 - e[0], y0 - e[2], zz - 1.1), (x1 + e[1], y1 + e[3], zz + 0.02), 14)
            if openside:
                for cx, cy in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
                    g.box(sm, (cx - 0.9, cy - 0.9, z), (cx + 0.9, cy + 0.9, z + fl - 1.1), 14, skip="td")
                for _ in range(rng.randint(0, 3)):
                    c = V((rng.uniform(x0 + 2, x1 - 2), rng.uniform(y0 + 2, y1 - 2), z + 0.5)); r = rng.uniform(0.8, 2.6)
                    g.box(sm, (-r, -r * .7, -r * .3), (r, r * .7, r * .3), 9, Matrix.Translation(c) @ Euler((rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(0, 3))).to_matrix().to_4x4())
            if roof and f < nf - 1 and not (setback and f == setback[0] - 1):                                  # 무너진 윗면: 남은 기둥·철근·토막
                for _ in range(rng.randint(1, 3)):
                    c = V((rng.uniform(x0, x1), rng.uniform(y0, y1), z + fl)); g.cyl(CM["rust"][0], c, c + V((rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(3, 8))), 0.16, 4)
                if rng.random() < 0.4:
                    c = V((rng.choice((x0 + 1, x1 - 1)), rng.choice((y0 + 1, y1 - 1)), z + fl)); g.box(sm, (c.x - .9, c.y - .9, c.z), (c.x + .9, c.y + .9, c.z + rng.uniform(3, 15)), 14)
            if roof and (f == nf - 1 or (setback and f == setback[0] - 1)):                                    # 난간벽
                for sd, (di, dj) in {"f": (0, -1), "b": (0, 1), "l": (-1, 0), "r": (1, 0)}.items():
                    if (i + di, j + dj, f) not in ex:
                        o, u, n = face(sd, i, j); bx(wm, o + V((0, 0, z + fl)), u, n, 0, bay, 0, 4.0, -0.4, 1.0, ws); bx(tm, o + V((0, 0, z + fl)), u, n, 0, bay, 4.0, 4.7, -0.9, 1.4)
    # 옥상: 계단탑·물탱크·안테나 (지붕이 남은 칸 위에만)
    tops = [(i, j) for (i, j, f) in ex if f == nf - 1]
    if tops:
        i, j = rng.choice(tops); z = nf * fl; x0, y0 = X(i) + 2, Y(j) + 2; h = rng.uniform(9, 18); g.box(wm, (x0, y0, z), (x0 + 13, y0 + 12, z + h), ws); g.box(tm, (x0 - .5, y0 - .5, z + h), (x0 + 13.5, y0 + 12.5, z + h + .8), 14)
        for (i, j) in rng.sample(tops, min(len(tops), 2)):
            c = V((X(i) + bay / 2, Y(j) + bay / 2, z)); r = rng.uniform(3.2, 4.6); hh = rng.uniform(7, 10)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                g.box(CM["metal"][0], (c.x + a * r * .6 - .25, c.y + b * r * .6 - .25, z), (c.x + a * r * .6 + .25, c.y + b * r * .6 + .25, z + 4), 6)
            g.cyl(CM["metal"][0], c + V((0, 0, 4)), c + V((0, 0, 4 + hh)), r, 14); 
        i, j = rng.choice(tops); c = V((X(i) + bay * .5, Y(j) + bay * .4, z)); H = rng.uniform(24, 46); t = V((rng.uniform(-.05, .05), 0, 1))
        g.cyl(CM["metal"][0], c, c + t * H, 0.45, 6)
        for a in (0.55, 0.7, 0.85):
            w = rng.uniform(2, 4.5); g.box(CM["metal"][0], (c.x + t.x * H * a - w, c.y - .15, c.z + H * a), (c.x + t.x * H * a + w, c.y + .15, c.z + H * a + .35), 6)
    M = STM @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    # 덩굴: 게임 잎과 같은 크기의 잎을 뭉치로 (줄기 없음). 벽이 남은 칸에만
    if ivy_n:
        lf = CM["leaf"][0]
        for _ in range(ivy_n):
            sd = rng.choice("fffrl"); k = rng.randrange(nx if sd == "f" else ny); s0 = rng.uniform(0, 99); hz = rng.choice((fl * rng.randint(1, max(1, nf // 2)), nf * fl + 3)); L = rng.uniform(26, 70); wd = rng.uniform(16, 34)
            o, u, n = face(sd, k if sd == "f" else (0 if sd == "l" else nx - 1), k if sd != "f" else 0); 
            for _ in range(int(L * wd * 0.42)):
                a, z = rng.uniform(-wd / 2, wd / 2), hz - rng.uniform(0, L); t = (hz - z) / L
                if mnoise.noise((a * 0.10 + s0, z * 0.055, s0)) + 0.22 - t * 0.55 < 0 or z < 0.5:
                    continue
                ii, jj = (int(math.floor((a + bay / 2) / bay)) + k, 0) if sd == "f" else ((0 if sd == "l" else nx - 1), k + int(math.floor((bay / 2 - a if sd == "l" else a + bay / 2) / bay)))
                if (ii, jj, min(nf - 1, int(z // fl))) not in ex or (setback and z > setback[0] * fl):
                    continue
                r = rng.uniform(1.0, 1.8); th = rng.uniform(0, 6.28); d = (u * math.cos(th) + V((0, 0, 1)) * math.sin(th)) * r; e = (u * -math.sin(th) + V((0, 0, 1)) * math.cos(th)) * r * .8
                c = o + u * (bay / 2 + a) - n * rng.uniform(0.9, 2.6) + V((0, 0, z)); b = n * (-r * rng.uniform(.2, .7)); g.quad(lf, [c - d, c + e + b, c + d, c - e + b], [(0.1, 0.1), (0.4, 0.1), (0.4, 0.4), (0.1, 0.4)])
    g.flush("TW_" + name, M, where)
    return len(ex)


# ---------- 끊어진 고가 (새로 만듦: 마을·폐허 도시의 고가와 같은 T자 기둥 + 상자 보) ----------
def deck(g, M, L, width, seed, ends=(1, 1), bars=22):
    """고가 상판 한 토막 (가로 = +X, 길이 L, 윗면 z 0.6). ends = 부러진 끝(왼쪽, 오른쪽)"""
    rng = random.Random(seed); sm, dk = CM["slab"][0], CM["dark"][0]; V = Vector
    prof = [(-width / 2, 3.4), (-width / 2, 0.0), (-width / 2 + 1.2, -1.2), (-width * .24, -3.0), (-width * .20, -8.0), (width * .20, -8.0), (width * .24, -3.0), (width / 2 - 1.2, -1.2), (width / 2, 0.0), (width / 2, 3.4), (width / 2 - 1.1, 3.4), (width / 2 - 1.1, 0.6), (-width / 2 + 1.1, 0.6), (-width / 2 + 1.1, 3.4)]
    P = []                                                             # 단면 둘레를 잘게 나눠 부러진 끝이 들쭉날쭉하게
    for t, p in enumerate(prof):
        q = prof[(t + 1) % len(prof)]; m = max(1, int(math.dist(p, q) / 2.2)); P += [(p[0] + (q[0] - p[0]) * k / m, p[1] + (q[1] - p[1]) * k / m) for k in range(m)]
    s0, s1 = rng.uniform(0, 99), rng.uniform(0, 99); jag = lambda p, s: 5.5 * mnoise.noise((p[0] * 0.17, p[1] * 0.3, s)) + 2.4 * mnoise.noise((p[0] * 0.7, p[1] * 0.8, s))
    n = max(2, int(L / 20)); ring = lambda k: [V((L * k / n + (jag(p, s0) if k == 0 and ends[0] else 0) + (jag(p, s1) if k == n and ends[1] else 0), p[0], p[1])) for p in P]
    for k in range(n):
        A, B = ring(k), ring(k + 1)
        for t in range(len(P)):
            s = (t + 1) % len(P); g.quad(sm, [M @ A[t], M @ A[s], M @ B[s], M @ B[t]], [(A[t].x / 16, t * 2.2 / 16), (A[s].x / 16, (t + 1) * 2.2 / 16), (B[s].x / 16, (t + 1) * 2.2 / 16), (B[t].x / 16, t * 2.2 / 16)])
        if 0 < k and k % 3 == 0:
            g.box(dk, (L * k / n - .25, -width / 2 - .06, -.2), (L * k / n + .25, width / 2 + .06, 3.42), 6, M)
    for e in (0, 1):
        r = ring(n if e else 0); r = r if e else r[::-1]; g.quad(sm, [M @ p for p in r], [(p.y / 16, p.z / 16) for p in r])
        if ends[e]:
            for _ in range(bars):
                x = L if e else 0; d = 1 if e else -1; a = V((x - d * 4, rng.uniform(-width * .47, width * .47), rng.uniform(-.8, .3))); a = a if rng.random() < .6 else V((a.x, a.y * .4, rng.uniform(-7, -3)))
                g.cyl(CM["rust"][0], M @ a, M @ (a + V((d * rng.uniform(6, 13), rng.uniform(-1.5, 1.5), rng.uniform(-6, 1.0)))), 0.17, 5)


def overpass(y, spans, fallen, z=50.0, width=34.0, seed=5, piers=()):
    """길을 가로지르다 끊어진 고가. spans = [(x0, x1, 왼끝 부러짐, 오른끝 부러짐)], fallen = [(x, y, z, 길이, (rx, ry, rz))]"""
    g = Geo(); sm, tm = CM["slab"][0], CM["trim"][0]
    for k, (a, b, ea, eb) in enumerate(spans):
        deck(g, Matrix.Translation((a, y, z)), b - a, width, seed + k, (ea, eb))
    for k, (x, yy, zz, L, r) in enumerate(fallen):
        deck(g, Matrix.Translation((x, yy, zz)) @ Euler([math.radians(q) for q in r]).to_matrix().to_4x4(), L, width, seed + 20 + k, (1, 1), 14)
    for px in piers:
        g.box(sm, (px - 4.2, y - 4.2, 0), (px + 4.2, y + 4.2, z - 13), 16); g.box(sm, (px - 5.4, y - width * .42, z - 13), (px + 5.4, y + width * .42, z - 8), 16); g.box(tm, (px - 6.5, y - 6.5, 0), (px + 6.5, y + 6.5, 2.2), 16)
    g.flush("OVP", STM, "Overpass")


# ---------- 소품 ----------
def bus(x, y, rot, z=0.0, tilt=(0, 0)):
    C = {"dark": ("23231f", .8, 0), "glass": ("2a3233", .12, 0), "lamp": ("b8b29c", .3, 0), "metal": ("5a4a3e", .6, .4), "paint": ("8c877a", .7, 0), "rubber": ("1f1e1c", .9, 0), "seat": ("4d4a44", .9, 0)}
    for n, me in kit("ShopStrip.fbx").items():
        if not n.startswith("Bus_"):
            continue
        t = n.split("_")[1]; m = material("k_" + n, tex=t1(t + "_c"), nor=t1(t + "_n"), rough=0.6) if t in ("bus", "bus2") else material("k_" + n, srgb(C[t][0]), rough=C[t][1], metal=C[t][2]); place(me, m, x, y, z, rot, 1.0, tilt)


def signal(kind, x, y, rot, s=1.0, z=0.5):
    for n, me in kit(r"furniture\StreetFurniture_Kit9.fbx").items():
        if n in ("Signal_%s_Kit" % kind, "Signal_%s_Metal" % kind) or (kind == "" and n in ("Signal_Kit", "Signal_Metal")):
            place(me, material("k_k9", tex=t1("k9_c"), rough=0.6) if n.endswith("_Kit") else material("k_sigm", srgb("4f5049"), rough=0.55, metal=0.5), x, y, z, rot, s)


def sapling(k, x, y, z, rot, s):
    for n, me in kit(r"nature\Nature_Kit10.fbx").items():
        if n.startswith("Sap_%s_" % k):
            t = n.split("_")[-1]; place(me, {"Bark": CM["bark"][0], "Leaves": leaf_mat("c_sap", 1.9), "Grass": leaf_mat("c_sap", 1.9), "Chunks": CM["slab"][0]}[t], x, y, z, rot, s)


def cground(y0, y1, walk=62.0):
    """차도 ±27, 연석 윗면 0.5 (게임 도시 보도 윗면과 같음), 보도 ±walk 까지, 그 밖은 포장 광장"""
    g = Geo(); V = Vector; r = grime("c_road", t1("asphalt_c"), (0.74, 0.75, 0.72), rough=0.62, nor=t1("asphalt_n"), amount=0.4, scale=0.9, spec=0.5); p = grime("c_walk", t1("sw_c"), (0.50, 0.50, 0.46), rough=0.75, nor=t1("sw_n"), amount=0.6, spec=0.4); c = CM["trim"][0]
    def flat(m, x0, x1, a, b, z, s):
        n = max(1, int((b - a) / 60))
        for i in range(n):
            u, w = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; q = [V((x0, u, z)), V((x1, u, z)), V((x1, w, z)), V((x0, w, z))]; g.quad(m, q, [(k.x / s, k.y / s) for k in q])
    flat(r, -27, 27, y0, y1, 0, 17)
    prev = y0
    for a, b in CROSS + [(y1, y1)]:
        for sd in (-1, 1):
            if a > prev:
                y = prev
                while y < a:
                    e = min(a, y + 10); g.box(c, (min(sd * 27, sd * 28.2), y + .05, -.5), (max(sd * 27, sd * 28.2), e - .05, .52), 6, skip="d"); y = e
                flat(p, *sorted((sd * 28.2, sd * 2600)), prev, a, 0.5, 17)
                for yy in (prev, a):                 # 가로지르는 길 쪽 연석
                    if yy > y0:
                        g.box(c, (min(sd * 28.2, sd * 700), yy - .6, -.5), (max(sd * 28.2, sd * 700), yy + .6, .52), 6, skip="d")
            if b > a:
                flat(r, *sorted((sd * 27, sd * 2600)), a, b, 0, 17)
        prev = b
    flat(r, -4000, 4000, y1, y1 + 3000, -0.02, 40)
    g.flush("ground", STM, "Street")


def lamp(x, y, side, lean=0.0, spin=0.0):
    """게임 가로등 (base_street 의 lamp 는 보도 1.0 기준이라 도시 보도 0.5 에 맞춤, 기운 것은 밑동을 조금 묻음)"""
    j = json.load(open(os.path.join(DATA, "lamp.json"))); v = np.array(j["v"])
    if "lamp" not in _kits:
        v = v / (v.max(0) - v.min(0)) * np.array(j["size"]); me = bpy.data.meshes.new("lamp"); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1] - v[:, 1].min()], 1).tolist(), [], j["f"]); me.validate(); _kits["lamp"] = me
    place(_kits["lamp"], material("k_lamp", srgb("5c5148"), rough=0.6, metal=0.4), x, y, 0.5 - abs(lean) * 0.03, (0 if side > 0 else 180) + spin, 1.0, (lean, lean * 0.6))


# ---------- 검사용: 물건 하나씩 묶어 적어 둠 ----------
ITEMS = []


def _track(fn, kind):
    def g(*a, **k):
        old = len(coll("Props").objects); fn(*a, **k); ITEMS.append((kind + " " + " ".join(str(v) for v in a[:7]), kind, list(coll("Props").objects)[old:]))
    return g


wreck, bus, lamp, signal, sapling = _track(wreck, "차"), _track(bus, "버스"), _track(lamp, "가로등"), _track(signal, "신호등"), _track(sapling, "나무")
