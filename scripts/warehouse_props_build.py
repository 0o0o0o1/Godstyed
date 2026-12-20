# 물류 창고 소품 묶음 Kit17 (2026-12-21, docs/zones/Town_이어서할일.md ⑦-24 ⑥)
# 실행: D:/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/warehouse_props_build.py -- check|export|prev <그림 폴더>
#   export = exports/WarehouseProps.fbx + WarehouseProps_centers.json (소품 원점 기준 가운데 + 충돌 상자), prev = 텍스처 입힌 미리보기 1장
# 소품마다 원점 = 바닥 가운데 (PalletLean 만 기대는 면이 z 0). 메시 이름 = WP<소품>_<재질>, 재질 표는 warehouse_mats.py (새 텍스처 없음).
import sys, os
sys.path.insert(0, r"D:\god\scripts")
exec(open(r"D:\god\scripts\warehouse_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0], globals())
O0 = (0.0, 0.0, 0.0)
PROPS, COLS = {}, {}


def prop(*cols):
    """cols = 충돌 상자 (x0,x1,y0,y1,z0,z1)"""
    def deco(fn):
        PROPS[fn.__name__] = fn; COLS[fn.__name__] = [tuple(c) for c in cols]; return fn
    return deco


def seed_for(lo, hi, s=1):                                                # load() 의 종류를 고르는 씨앗
    while not lo <= random.Random(s).random() < hi:
        s += 1
    return random.Random(s)


def tire(A, f, c, r=1.45, w=.95, axis="w"):
    f.lathe(A, [(r * .55, 0, "rubber"), (r * .92, 0, "rubber"), (r, .12, "rubber"), (r, w - .12, "rubber"), (r * .92, w, "rubber"), (r * .55, w, "rubber"), (r * .5, w * .5, "rubber"), (r * .55, 0, None)], c, axis=axis, seg=16)


@prop((-2.4, 2.4, 0, 3.6, -2.1, 2.1))
def PalletStack(A, rng):
    for k in range(8):
        pallet(A, Fr((rng.uniform(-.16, .16), .452 * k, rng.uniform(-.16, .16)), rng.uniform(-4, 4) + (9 if k == 7 else 0)), 2.3, 1.95)


@prop((-2.5, 2.5, 0, 1.35, -2.2, 2.2))
def PalletLow(A, rng):
    for k in range(3):
        pallet(A, Fr((rng.uniform(-.2, .2), .452 * k, rng.uniform(-.2, .2)), (3, -7, 21)[k]), 2.3, 1.95)


@prop((-2.6, 2.6, 0, 3.7, .1, 2.0))
def PalletLean(A, rng):
    th = math.radians(72); s, c = math.sin(th), math.cos(th)
    for k, (dx, dd) in enumerate(((-.15, 0), (.3, .56))):                  # 두 장 겹쳐 기댐, 윗면이 앞을 봄
        f = Fr((dx, 1.95 * s + .003, 1.95 * c + dd / s + .02), 0); f.u, f.v, f.w = Vector((-1, 0, 0)), Vector((0, s, -c)), Vector((0, c, s)); pallet(A, f, 2.3, 1.95)


@prop((-2.3, 2.3, 0, 4.3, -2.3, 2.3))
def LoadBox(A, rng):
    load(A, Fr(O0, 0), 4.6, 4.4, 4.6, seed_for(0, .5, 5))


@prop((-2.3, 2.3, 0, 3.8, -2.2, 2.2))
def LoadCrate(A, rng):
    load(A, Fr(O0, 0), 4.6, 3.8, 4.4, seed_for(.5, .68))


@prop((-2.3, 2.3, 0, 4.6, -2.3, 2.3))
def LoadWrap(A, rng):
    load(A, Fr(O0, 0), 4.6, 4.6, 4.6, seed_for(.68, .86))


@prop((-2.6, 1.5, 0, 1.3, -1.7, 1.5))
def BoxSpill(A, rng):
    def bx(x, z, yaw, a, b, h, y=0.0, lid=False, tilt=None):
        f = Fr((x, y, z), yaw, tilt)
        if not lid:
            f.box(A, "box", -a, a, -b, b, 0, h); return
        t = .05                                                            # 열린 상자: 네 벽 + 바닥 + 젖혀진 날개
        f.box(A, "box", -a, a, -b, b, 0, t)
        f.box(A, "box", -a, a, -b, -b + t, t, h); f.box(A, "box", -a, a, b - t, b, t, h); f.box(A, "box", -a, -a + t, -b + t, b - t, t, h); f.box(A, "box", a - t, a, -b + t, b - t, t, h)
        for s in (-1, 1):
            g = Fr(f.p(0, s * (b + .01), h), yaw, ("u", s * 38)); g.box(A, "box", -a + .03, a - .03, *sorted((0, s * b * .9)), -t, 0)
    bx(-1.7, -.6, 12, .8, .7, 1.3); bx(.1, -.8, -9, .75, .65, 1.1); bx(-.8, .75, 33, .7, .55, .9, lid=True); bx(1.0, .85, -24, .65, .5, .8)
    bx(-1.65, -.55, -14, .55, .5, .8, y=1.305); bx(2.3, -.5, 51, .5, .42, .7); bx(-2.6, 1.3, 70, .6, .45, .14); bx(1.9, 2.1, 15, .75, .55, .07); bx(.35, 2.15, -38, .5, .4, .6, lid=True)


@prop((-1.2, 1.2, 0, .8, -2.2, 2.6))
def Jack(A, rng):
    f = Fr(O0, 0); b = lambda m, *a: f.box(A, m, *a)
    for s in (-1, 1):                                                      # 포크 2 (앞 = −v)
        b("fork", *sorted((s * .42, s * 1.08)), -2.2, 1.5, .34, .55); b("rubber", *sorted((s * .56, s * .94)), -1.95, -1.55, .02, .33)
    b("fork", -1.08, 1.08, 1.5, 1.95, .34, 1.25); b("metal", -.22, .22, 1.96, 2.4, .62, 1.75); b("fork", -.36, .36, 1.96, 2.52, .42, .61)
    for s in (-1, 1):
        f.lathe(A, [(0, 0, "metal"), (.2, 0, "metal"), (.22, 0, "rubber"), (.41, 0, "rubber"), (.41, .24, "rubber"), (.22, .24, "metal"), (0, .24, None)], (.05 if s > 0 else -.29, 2.25, .415), axis="u", seg=12)
    tube_path(A, "fork", [f.p(0, 2.41, 1.5), f.p(0, 2.95, 2.9), f.p(0, 3.35, 3.9)], .09, seg=6)
    tube_path(A, "dark", [f.p(-.2, 3.36, 3.92), f.p(-.5, 3.42, 4.1), f.p(-.5, 3.6, 4.55), f.p(.5, 3.6, 4.55), f.p(.5, 3.42, 4.1), f.p(.2, 3.36, 3.92)], .07, seg=6)


@prop((-1.7, 1.7, 0, 6.0, -1.4, 1.4))
def RollCage(A, rng):
    f = Fr(O0, 0); w, d, y0, y1 = 1.6, 1.3, .62, 5.9
    f.box(A, "metal", -w, w, -d, d, y0 - .14, y0)
    for su in (-1, 1):
        for sv in (-1, 1):
            f.box(A, "steel", su * 1.35 - .12, su * 1.35 + .12, sv * 1.05 - .1, sv * 1.05 + .1, .38, y0 - .141)
            f.lathe(A, [(0, 0, "metal"), (.1, 0, "rubber"), (.24, 0, "rubber"), (.24, .18, "rubber"), (.1, .18, "metal"), (0, .18, None)], (su * 1.35 - .09, sv * 1.05, .245), axis="u", seg=10)
    for su in (-1, 1):                                                     # 옆 철망 2 + 뒤 철망
        x = su * (w - .08)
        tube_path(A, "metal", [(x, y0, -d + .08), (x, y1, -d + .08), (x, y1, d - .08), (x, y0, d - .08)], .075, seg=6)
        for k in range(1, 6):
            bar(A, "metal", (x, y0 + .02, -d + .08 + (2 * d - .16) * k / 6), (x, y1 - .06, -d + .08 + (2 * d - .16) * k / 6), .05)
        for y in (2.2, 3.9):
            bar(A, "metal", (x - su * .05, y, -d + .12), (x - su * .05, y, d - .12), .06)
    for y in (2.4, 4.1, 5.75):
        bar(A, "metal", (-w + .12, y, -d + .08), (w - .12, y, -d + .08), .07)
    for k in range(1, 7):
        x = -w + 2 * w * k / 7; bar(A, "metal", (x, y0 + .02, -d + .15), (x, 5.75, -d + .15), .05)
    for (x, z, a, b_, h, yaw, y) in ((-.62, .05, .7, .85, 1.1, 2, 0), (.78, .1, .55, .8, .9, -3, 0), (-.6, .1, .6, .7, .9, -5, 1.105)):
        g = Fr((x, y0 + .005 + y, z), yaw); g.box(A, "box", -a, a, -b_, b_, 0, h)


@prop((-3.2, 3.2, 0, 4.9, -4.4, 4.4), (-3.2, 3.2, 1.8, 4.9, -6.0, 6.0))
def Skip(A, rng):
    w, t, h = 3.1, .14, 4.8; zb, zt = 4.3, 6.0                             # 길이 z, 양 끝 비스듬
    e = lambda y: zb + (zt - zb) * max(0, (y - .3)) / (h - .3)
    f = Fr(O0, 0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (w - t), s * w))
        P2 = [(-e(.3), .3), (e(.3), .3), (e(h), h), (-e(h), h)]
        for x, n in ((x0, -1), (x1, 1)):
            A.face("drum", [(x, y, z) for z, y in P2], (n, 0, 0))
        A.face("drum", [(x0, h, -e(h)), (x1, h, -e(h)), (x1, h, e(h)), (x0, h, e(h))], (0, 1, 0))
        for z in (-3.6, -1.8, 0, 1.8, 3.6):                                # 옆 갈비
            f.box(A, "drum", *sorted((s * (w + .005), s * (w + .16))), z - .13, z + .13, .5, h - .42)
        f.box(A, "drum", *sorted((s * (w + .005), s * (w + .22))), -e(h) + .1, e(h) - .1, h - .4, h - .08)
        sl = Vector((0, h - .3, s * (zt - zb))).normalized(); nn = Vector((0, -s * sl.z, sl.y * 1.0)) if s > 0 else Vector((0, sl.z, -sl.y))
        nn = Vector((0, -(zt - zb), s * (h - .3))).normalized()            # 끝판 (바깥·안 두 겹 + 윗변)
        for off, k in ((0, 1), (t, -1)):
            A.face("drum", [(x, y, s * (e(y) - off)) for x, y in ((-w + t, .3), (w - t, .3), (w - t, h), (-w + t, h))], tuple(nn * k))
        A.face("drum", [(-w + t, h, s * e(h)), (w - t, h, s * e(h)), (w - t, h, s * (e(h) - t)), (-w + t, h, s * (e(h) - t))], (0, 1, 0))
        f.box(A, "steel", s * 1.9 - .18, s * 1.9 + .18, -4.1, 4.1, 0, .295)   # 받침 보
        for x in (-2.2, 2.2):                                              # 걸이 고리
            cyl(A, "steel", (x, 3.1, s * (e(3.1) + .18)), "x", .16, .7, seg=8)
    A.face("drum", [(-w, .3, -zb), (w, .3, -zb), (w, .3, zb), (-w, .3, zb)], (0, -1, 0))
    nx, nz = 7, 13; xs = [-w + t + (2 * w - 2 * t) * i / nx for i in range(nx + 1)]      # 속 잔해: 울퉁불퉁한 격자
    H = [[3.3 + 1.0 * math.exp(-((x + .5) ** 2 / 5 + (z / 12 * 2 - 13 / 12) ** 2 * 3)) + rng.uniform(-.28, .28) for z in range(nz + 1)] for x in xs]
    g = lambda i, k: (xs[i], H[i][k], (e(H[i][k]) - t) * (-1 + 2 * k / nz))
    for i in range(nx):
        for k in range(nz):
            A.face("rubble", [g(i, k), g(i + 1, k), g(i + 1, k + 1)], (0, 1, 0)); A.face("rubble", [g(i, k), g(i + 1, k + 1), g(i, k + 1)], (0, 1, 0))
    for (x, z, yaw, ti, L, m) in ((-1.1, -2.2, 20, 24, 2.7, "wood"), (.9, 1.2, -50, -19, 2.4, "board"), (.4, -3.2, 75, 15, 2.0, "wood"), (-.9, 2.9, 8, -27, 2.5, "wood")):
        q = Fr((x, 4.35, z), yaw, ("u", ti)); q.box(A, m, -.28, .28, -L, L, 0, .16)
    for (x, z, yaw, a, b_, hh, y) in ((1.6, -1.6, 31, .8, .6, 1.0, 3.75), (-1.7, .6, -14, .7, .7, .9, 4.0), (1.3, 3.7, 60, .7, .5, .8, 3.4)):
        Fr((x, y, z), yaw, ("u", 9)).box(A, "box", -a, a, -b_, b_, 0, hh)


def reel(A, f, rng):                                                       # 전선 감개: 축 = f.w, 높이 2.6, 반지름 2.3
    f.lathe(A, [(0, 0, "wood"), (2.3, 0, "board"), (2.3, .28, "wood"), (1.5, .28, None)], O0, seg=20)
    f.lathe(A, [(1.5, .285, "rubber"), (1.58, .5, "rubber"), (1.5, .72, "rubber"), (1.58, .94, "rubber"), (1.42, 1.16, "rubber"), (1.5, 1.38, "rubber"), (1.15, 1.6, "rubber"), (1.22, 1.9, "rubber"), (1.1, 2.315, None)], O0, seg=20)
    f.lathe(A, [(1.1, 2.32, "wood"), (2.3, 2.32, "board"), (2.3, 2.6, "wood"), (0, 2.6, None)], O0, seg=20)
    for k in range(6):
        a = math.pi * k / 3; c, s = math.cos(a), math.sin(a)
        f.lathe(A, [(.13, 2.602, "metal"), (.13, 2.68, "metal"), (0, 2.68, None)], (1.7 * c, 1.7 * s, 0), seg=6)
    f.lathe(A, [(.42, 2.602, "metal"), (.42, 2.64, "metal"), (.2, 2.64, "dark"), (0, 2.61, None)], O0, seg=10)


@prop((-2.0, 2.0, 0, 2.6, -2.0, 2.0))
def ReelFlat(A, rng):
    reel(A, Fr(O0, 0), rng)


@prop((-1.3, 1.3, 0, 4.5, -1.9, 1.9))
def ReelRoll(A, rng):
    f = Fr((-1.3, 2.3, 0), 0); f.u, f.v, f.w = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)); reel(A, f, rng)
    tube_path(A, "rubber", [(.25, .75, 1.2), (.5, .25, 2.1), (1.0, .08, 3.2), (.4, .08, 4.1), (-.9, .08, 4.0), (-1.5, .08, 3.1), (-2.4, .08, 3.3)], .08, seg=6)


def cone(A, f):
    f.box(A, "dark", -.62, .62, -.62, .62, 0, .12)
    f.lathe(A, [(.47, .121, "shelf"), (.34, .8, "trucki"), (.25, 1.25, "shelf"), (.12, 1.95, "shelf"), (.07, 2.0, "dark"), (0, 1.9, None)], O0, seg=14)


@prop()
def Cone(A, rng):
    cone(A, Fr(O0, 0))


@prop()
def ConeFallen(A, rng):
    th = math.atan2(.62 - .1, 2.0); s, c = math.sin(th), math.cos(th)       # 밑판 모서리와 꼭대기로 누움
    f = Fr((0, .62 * c + .004, -1.0), 0); f.u, f.v, f.w = Vector((1, 0, 0)), Vector((0, c, s)), Vector((0, -s, c)); cone(A, f)


@prop((-1.4, 1.4, 0, 2.85, -1.4, 1.4))
def Tires(A, rng):
    for k in range(3):
        tire(A, Fr((rng.uniform(-.14, .14), .955 * k, rng.uniform(-.14, .14)), 0), O0)
    f = Fr((2.75, .48, .2), 25, ("v", -0.0)); th = math.radians(62)        # 옆에 기댄 한 짝
    f = Fr((2.62, 1.45 * math.sin(th) + .002, .25), 0); f.w, f.u, f.v = Vector((-math.sin(th), -math.cos(th), 0)), Vector((math.cos(th), -math.sin(th), 0)), Vector((0, 0, 1)); tire(A, f, (0, 0, -.95))


def build_kit():
    GOPS.clear(); CHUNKS.clear(); col = _col("WarehouseProps"); rep = {}
    for i, (n, fn) in enumerate(PROPS.items()):
        A = Acc("WP" + n, O0); fn(A, random.Random(1700 + i))
        for (nm, tr) in A.finish(col):
            rep[nm] = tr
    return col, rep


def bb(o):
    v = [(-p.co.x, p.co.z, p.co.y) for p in o.data.vertices]; return [min(q[k] for q in v) for k in range(3)], [max(q[k] for q in v) for k in range(3)]


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]; col, rep = build_kit()
    obs = list(col.objects); B = {o.name: bb(o) for o in obs}
    for n in PROPS:
        q = [k for k in B if k.rsplit("_", 1)[0] == "WP" + n]; lo = [min(B[k][0][a] for k in q) for a in range(3)]; hi = [max(B[k][1][a] for k in q) for a in range(3)]
        print("소품 %-12s 재질 %d 삼각형 %5d  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (n, len(q), sum(rep[k] for k in q), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    if "check" in args:
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        for i, o in enumerate(obs):                                        # 소품끼리 겹치지 않게 벌려 놓고 검사
            o.location.x = 40 * list(PROPS).index(o.name.rsplit("_", 1)[0][2:])
        bpy.context.view_layer.update(); print("COPL", check_coplanar(["WarehouseProps"], limit=20))
        for o in obs:
            o.location.x = 0
    if "export" in args:
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "WarehouseProps.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                                 mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
        json.dump({"centers": {k: [round((a + b) / 2, 4) for a, b in zip(*v)] for k, v in B.items()}, "cols": COLS}, open(os.path.join(OUT, "WarehouseProps_centers.json"), "w"), indent=1)
        print("내보냄", len(obs), "삼각형", sum(rep.values()))
    if "prev" in args:
        src = open(r"D:\god\scripts\warehouse_texprev.py", encoding="utf-8").read().split("\nprint(build())")[0].split("import warehouse_mats as WM")[1]
        exec("import warehouse_mats as WM" + src, globals()); VIEWS.clear(); ORG = O0; names = list(PROPS)
        for o in obs:
            i = names.index(o.name.rsplit("_", 1)[0][2:]); o.location.x = -(9 * (i % 6) - 22); o.location.y = 12 * (i // 6)
            if not o.data.materials[0].get("done"):
                skin(o.data.materials[0], o.name.rsplit("_", 1)[-1]); o.data.materials[0]["done"] = 1
        bpy.ops.mesh.primitive_plane_add(size=200)
        VIEWS.update({"kit_a": ((-8, 13, 28), (-8, 1, 8)), "kit_b": ((14, 13, 28), (14, 1, 8)), "kit_c": ((0, 12, 46), (0, 1, 24))}); VIEWS.update({"kit_a": ((-12, 10, 19), (-12, 2, 4)), "kit_b": ((13, 10, 19), (13, 2, 4)), "kit_c": ((0, 13, 47), (0, 2, 26))})
        shoot(args[args.index("prev") + 1])
