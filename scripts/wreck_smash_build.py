# 심하게 찌그러진 폐차 (2026-12-22, Town2 추돌 더미용). wreck_kit_build.py 의 몸통·UV·텍스처를 그대로 쓰고 모양만 크게 우그러뜨림.
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/wreck_smash_build.py -- <단계...>   (build prev export)
# 종류: Front(정면 충돌) · Rear(뒤에서 받힘) · Side(옆구리 받힘) · Roof(굴러서 지붕 눌림, 뒤집어 놓는 차에 씀)
# 유리는 전부 깨져 없음 → 반투명 조각이 없어 가볍다. 결과: exports/wreck/Wreck_<차종>_<종류>.fbx, 원본 exports/wreck/wreck_smash.blend
import bpy, sys, os, math, random, time
exec(open(r"D:\god\scripts\wreck_kit_build.py", encoding="utf-8").read())
KINDS = ("Front", "Rear", "Side", "Roof")
BLEND = r"D:\god\exports\wreck\wreck_kit.blend"
OUT = r"D:\god\exports\wreck\wreck_smash.blend"


def crush_fn(t, push):
    """0~1 → 끝으로 갈수록 많이 눌림. 단조 증가 유지."""
    return t - push * t * t * (1.35 - 0.35 * t)


def smash_field(S, kind, seed):
    rng = random.Random(seed)
    dents = dent_field(S, rng, 12, 0.55)
    o1 = Vector([rng.uniform(0, 50) for _ in range(3)])
    o2 = Vector([rng.uniform(0, 50) for _ in range(3)])
    G = S.G; W0 = S.fW(0); lift = S.d.get("lift", 0.0)
    Tcab = S.fT((G["xA"] + G["xC"]) / 2)
    ztop = max(z for _, z in S.d["R"])
    hit = -1                                              # 많이 받힌 쪽 (오른쪽 = -y)

    def base(c):
        n = MN.noise_vector(c * 0.30 + o1); m = MN.noise_vector(c * 0.85 + o2)
        p = c + Vector((n.x * 0.12, n.y * 0.17, n.z * 0.15)) + Vector((m.x * 0.04, m.y * 0.07, m.z * 0.07))
        for (dc, R, d, dep) in dents:
            dd = (c - dc).length
            if dd < R:
                p += d * dep * (1 - (dd / R) ** 2) ** 2
        return p

    def end_crush(c, p, sg, xs, push0, tent_h, up):
        """sg=+1 앞 / -1 뒤. xs = 눌림이 시작되는 x (차 가운데 쪽)."""
        L = abs((S.xf if sg > 0 else S.xr) - xs)
        k = (c.x - xs) * sg
        if k <= 0:
            return p
        t = min(1.0, k / L); s = max(-1.0, min(1.0, c.y * hit / W0))
        push = push0 * (1 + 0.32 * s)
        q = crush_fn(t, min(0.70, push))
        p.x += sg * (q * L - k)
        hi = sstep(Tcab - 1.5, Tcab - 0.3, c.z)           # 윗면(보닛·트렁크)
        tent = max(0.0, 1 - abs(t - 0.46) / 0.34)
        fold = (abs(((k / 0.95) % 2.0) - 1.0) - 0.5)
        p.z += hi * (tent_h * tent * (1 - 0.35 * (c.y / W0) ** 2) * (1 + 0.25 * s) + fold * 0.55 * t)
        p.y += (1 - hi) * max(-1, min(1, c.y / 2.0)) * (fold * 0.55 * t + 0.35 * tent)
        p.y += -hit * 1.05 * t * t                        # 코가 옆으로 돌아감
        p.z += up * t * t * (1 - hi * 0.5)
        return p

    def roof(c, p, f0, f1, lean, zb=None):
        zb = Tcab + 0.15 if zb is None else zb
        h = c.z - zb
        if h <= 0:
            return p
        u = max(-1.0, min(1.0, (c.x - (G["xA"] + G["xC"]) / 2) / max(1.0, (G["xa"] - G["xc"]) / 2)))
        s = max(-1.0, min(1.0, c.y * hit / W0))
        n = MN.noise_vector(Vector((c.x * 0.22, c.y * 0.3, 3.7)) + o2)
        f = f0 + (f1 - f0) * (0.5 - 0.5 * s) + n.x * 0.16 + 0.10 * u
        p.z -= h * (1 - max(0.18, min(1.0, f)))
        p.y += -hit * lean * h
        p.x += -0.22 * h
        return p

    def f(c):
        p = base(c)
        if kind == "Front":
            p = end_crush(c, p, 1, G["xa"] - 1.2, 0.50, 1.9, -0.55)
            p = roof(c, p, 0.84, 0.95, 0.03)
        elif kind == "Rear":
            xs = G["xc"] + 1.0 if S.name in ("Sedan",) else (-5.0 if S.name == "Hatch" else -4.6)
            p = end_crush(c, p, -1, xs, 0.46, 1.5 if S.name in ("Sedan",) else 0.6, 0.35)
            p = roof(c, p, 0.86, 0.95, 0.02)
        elif kind == "Side":
            x0 = 0.6; gx = math.exp(-((c.x - x0) / 4.4) ** 2)
            gz = 1 - 0.45 * sstep(Tcab, ztop, c.z)
            far = max(0.0, min(1.0, (c.y * hit + W0) / (2 * W0)))
            p.y += -hit * 3.3 * gx * gz * far ** 1.25
            p.y += -hit * -0.011 * (c.x - x0) ** 2         # 바나나처럼 휨
            p.z += 0.5 * gx * far * sstep(Tcab - 1.0, ztop, c.z)
            p = roof(c, p, 0.66, 0.92, 0.10)
        else:
            p = roof(c, p, 0.34, 0.60, 0.42)
            hi = sstep(Tcab - 1.2, Tcab, c.z)
            n = MN.noise_vector(c * 0.4 + o1)
            p.z -= hi * (0.35 + 0.5 * abs(n.z))
        return p
    return f


def build_smash(name, kind, seed=5):
    S = Spec(name); asset = "Wreck_%s_%s" % (name, kind)
    col = bpy.data.collections.get(asset)
    if col is None:
        col = bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed * 911 + KINDS.index(kind))
    base = bake_body_mesh(S)
    body = bpy.data.objects.new(asset + "_Body", base.copy()); body.data.name = asset + "_Body"; col.objects.link(body)
    body.data.materials.clear(); body.data.materials.append(prev_mat("Body"))
    K = Kit(asset)
    build_body(S, K); K.bms.pop("Body").free(); K.bms.pop("Glass").free()
    build_interior(S, K, burnt=False)
    build_trim(S, K, "Crash", rng)
    kill = {"Front": ("Light",), "Rear": ("TailLight",), "Side": (), "Roof": ("Light",)}[kind]
    for k in kill:
        if k in K.bms:
            K.bms.pop(k).free()
    obs = K.finish(col, lambda c, key: c) + [body]
    fld = smash_field(S, kind, seed * 37 + KINDS.index(kind) * 101 + len(name))
    WH = S.WH; r = WH["r"]
    # 바퀴: 원래 자리에서 만든 뒤 축마다 통째로 옮기고 꺾음
    dz = {"Front": {(0, 1): -0.25, (0, -1): -0.75, (1, 1): 0.05, (1, -1): 0.0}, "Rear": {(0, 1): 0.0, (0, -1): 0.0, (1, 1): -0.2, (1, -1): -0.7},
          "Side": {(0, 1): 0.0, (0, -1): -0.35, (1, 1): 0.0, (1, -1): -0.3}, "Roof": {(0, 1): -0.2, (0, -1): -0.1, (1, 1): 0.0, (1, -1): -0.35}}[kind]
    M = plane_matrix(S, dz)
    for ob in obs:
        me = ob.data
        for v in me.vertices:
            v.co = M @ fld(v.co)
        me.update()
    miss = {"Front": (0, -1), "Rear": (1, -1), "Side": None, "Roof": (1, 1)}[kind]
    turn = {"Front": {(0, 1): (22, 8)}, "Rear": {(1, 1): (-10, 12)}, "Side": {(0, -1): (-28, 14), (1, -1): (8, 6)}, "Roof": {(0, 1): (16, 6), (0, -1): (16, -5)}}[kind]
    for ia, ax in enumerate(WH["ax"]):
        for sd in (1, -1):
            KW = Kit("%s_W%d%d" % (asset, ia, sd + 1))
            key = (ia, sd)
            if key == miss:
                drum(KW, 0, sd * 0.001, 0)
            else:
                wheel(KW, 0, sd * 0.001, 0, r, WH["w"], flat=0.35 if key in turn and kind != "Roof" else 0.0)
            part = KW.finish(col)
            c0 = Vector((ax, sd * WH["track"], r)); p = M @ fld(c0)
            if kind == "Roof":
                z = p.z
            else:
                z = r - (0.35 if key in turn else 0) if key != miss else 1.0
            yw, cam = turn.get(key, (0, 0))
            T = Matrix.Translation((p.x, p.y + (sd * 0.15 if key in turn else 0), z)) @ Matrix.Rotation(math.radians(yw), 4, 'Z') @ Matrix.Rotation(math.radians(cam) * sd, 4, 'X')
            for o in part:
                o.data.transform(T); o["wk"] = o.name.split("_")[-1]
            obs += part
    # 바퀴 조각을 부품별로 하나로
    for key in ("Tire", "Hub", "Metal"):
        ws = [o for o in obs if "wk" in o and o["wk"] == key]
        if not ws:
            continue
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in ws:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ws[0]
        if len(ws) > 1:
            bpy.ops.object.join()
        obs = [o for o in col.objects]
        ws[0].name = asset + "_Wheel_" + key; ws[0].data.name = ws[0].name
    obs = [o for o in col.objects]
    zmin = min(v.co.z for o in obs for v in o.data.vertices)
    for ob in obs:
        if kind != "Roof" and zmin < 0:
            pass
        smooth(ob, 38 if ob.name.endswith("_Body") or "Interior" in ob.name else 30)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    b = [[f(v.co[i] for o in obs for v in o.data.vertices) for f in (min, max)] for i in range(3)]
    return "%s parts %d tris %d box %s" % (asset, len(obs), tris, " ".join("%.1f~%.1f" % tuple(x) for x in b))


def shot(path, kinds, names, paints):
    sc = bpy.context.scene
    for c in bpy.data.collections:
        for o in c.objects:
            o.hide_render = True
    import itertools
    rp = r"D:\god\exports\wreck" + "\\"
    files = os.listdir(rp + "tex") if os.path.isdir(rp + "tex") else []
    for i, nm in enumerate(names):
        for j, kd in enumerate(kinds):
            for o in bpy.data.collections["Wreck_%s_%s" % (nm, kd)].objects:
                o.hide_render = False
                o.location = ((i - (len(names) - 1) / 2) * 17, (j - (len(kinds) - 1) / 2) * 34, 0)
                o.rotation_euler = (0, 0, 0)
    for o in list(sc.objects):
        if o.name.startswith("SM_"):
            bpy.data.objects.remove(o)
    cam = bpy.data.objects.new("SM_Cam", bpy.data.cameras.new("SM_Cam")); sc.collection.objects.link(cam); sc.camera = cam
    return cam


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
    bpy.ops.wm.open_mainfile(filepath=BLEND if "build" in args else OUT)
    if "build" in args:
        for nm in SPECS:
            if nm in ("Sedan", "Hatch", "Pickup", "Van"):
                for kd in KINDS:
                    print("RES", build_smash(nm, kd), flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=OUT)
    if "prev" in args:
        exec(open(r"D:\god\scripts\wreck_smash_prev.py", encoding="utf-8").read())
    if "export" in args:
        for nm in ("Sedan", "Hatch", "Pickup", "Van"):
            for kd in KINDS:
                print("EXP", export_state(nm, kd), flush=True)
