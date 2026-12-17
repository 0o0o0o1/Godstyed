# 경찰차 2종 (2026-12-18, 사용자 "경찰서 앞에 경찰차 2종류") — 폐차 키트(wreck_kit_build.py) 의 세단·승합 몸통 + 경찰 도색 + 경찰 장비.
#   Patrol = 순찰 세단 (흑백, 경광등·앞 범퍼 가드·탐조등·안쪽 칸막이)   PVan = 경찰 승합 (흰 바탕 파란 띠, 경광등·창 철창·지붕 환풍기)
#   상태 2: Rust(녹슨 방치) · Crash(앞 찌그러짐). 몸통 UV = 폐차 원본(WKB_Sedan_Body·WKB_Van_Body) 그대로
#     → Normal·Roughness·Metalness 는 올려 둔 WreckSedanRust_*·WreckVanRust_* 를 같이 쓰고 Color 만 새로 (Wreck<종>RustStd_Color.png).
#   실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_car_build.py -- <build|bake|prev|export|check ...>
#   wreck_kit.blend 는 읽기만 함 (저장은 exports/wreck/police_cars.blend). 이름이 달라 맵의 폐차 에셋은 안 바뀜.
import bpy, sys, os, copy, math, random, time, traceback
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args.pop(0) if args and (":" in args[0]) else "D:/god/exports/wreck"      # 미리보기 폴더
SRC = r"D:\god\exports\wreck\wreck_kit.blend"; BLEND = r"D:\god\exports\wreck\police_cars.blend"
bpy.ops.wm.open_mainfile(filepath=SRC if "build" in args or not os.path.exists(BLEND) else BLEND)
exec(open(r"D:\god\scripts\wreck_kit_build.py", encoding="utf-8").read())
BASE = {"Patrol": "Sedan", "PVan": "Van"}
for k_, b_ in BASE.items():
    SPECS[k_] = copy.deepcopy(SPECS[b_])
PSTATES = ("Rust", "Crash")
NW = {"Patrol": 41.0, "PVan": 0.0}     # 녹 자리 (scan 으로 고름: 글자가 양쪽 다 읽힘). 0 이면 폐차 원본 N/R/M 을 같이 씀, 아니면 4장 다 새로
COLS.update(LampRed=(0.45, 0.02, 0.015), LampBlue=(0.02, 0.06, 0.40), LampClear=(0.6, 0.6, 0.55), PushBar=(0.03, 0.03, 0.032), Grille=(0.05, 0.05, 0.052))
DUST = (0.04, 0.32)
BLEACH = (0.06, 0.20)              # 검은 보닛이 허옇게 안 뜨게


# ---------------- 도색 (PIL 그림 → 물체 좌표로 비춤) ----------------
PX = 44.0                          # 스터드당 픽셀
XA, XB, ZT, YH = -14.0, 14.0, 12.0, 7.0


def _img(name, w, h, rows):
    im = bpy.data.images.get(name)
    if im:
        bpy.data.images.remove(im)
    return bpy.data.images.load(rows, check_existing=False)


def draw_livery(car, tmp):
    """tmp 에 <car>_L/R/T/B.png. L = 왼쪽(+Y, 보는 사람 오른쪽 = −X), R = 오른쪽(−Y), T = 위, B = 뒤(−X 면).
    블렌더에 PIL 이 없으므로 시스템 파이썬으로 그림 (police_car_livery.py)."""
    import subprocess
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    subprocess.run(["python", r"D:\god\scripts\police_car_livery.py", car, tmp], check=True, env=env)


def livery(car, tmp):
    def f(nt, sp, sn):
        def img(tag, ua, u0, u1, va, v0, v1):
            c = N(nt, "ShaderNodeCombineXYZ")
            for i, (ax, a, b) in enumerate(((ua, u0, u1), (va, v0, v1))):
                m = mrange(nt, sp, ax, min(a, b), max(a, b), 0.0 if a < b else 1.0, 1.0 if a < b else 0.0, smooth=False)
                L(nt, m, 0, c, i)
            t = N(nt, "ShaderNodeTexImage"); t.extension = 'EXTEND'
            t.image = bpy.data.images.load(os.path.join(tmp, "%s_%s.png" % (car, tag)), check_existing=False)
            t.image.colorspace_settings.name = "sRGB"
            L(nt, c, 0, t, 0)
            return t
        tl = img("L", 0, XB, XA, 2, 0.0, ZT); tr = img("R", 0, XA, XB, 2, 0.0, ZT)
        tt = img("T", 0, XA, XB, 1, -YH, YH); tb = img("B", 1, YH, -YH, 2, 0.0, ZT)
        s = mix(nt, mrange(nt, sn, 1, -0.02, 0.02, 0.0, 1.0), 0, tr, tl)
        s = mix(nt, mrange(nt, sn, 0, -0.72, -0.62, 1.0, 0.0), 0, s, tb)
        return mix(nt, mrange(nt, sn, 2, 0.62, 0.72, 0.0, 1.0), 0, s, tt)
    return f


# ---------------- 장비 ----------------
def prism_y(K, key, prof, y0, y1, M):
    """단면 prof [(x, z)] 를 y0..y1 로 민 볼록 막대."""
    n = len(prof); c = Vector((sum(p[0] for p in prof) / n, (y0 + y1) / 2, sum(p[1] for p in prof) / n))
    c = M @ c
    A = [M @ Vector((x, y0, z)) for x, z in prof]; B = [M @ Vector((x, y1, z)) for x, z in prof]
    for i in range(n):
        j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]
        K.poly(key, q, sum(q, Vector()) / 4 - c)
    K.poly(key, A, A[0] - B[0]); K.poly(key, B, B[0] - A[0])


def light_bar(S, K, xc, hy, state):
    z0 = S.fR(xc) + 0.04
    M = Matrix.Translation((xc, 0, z0)) @ Matrix.Rotation(math.radians(4 if state == "Crash" else 0), 4, 'Z')
    for s in (1, -1):                                         # 받침발
        ya, yb = sorted((s * (hy - 0.75), s * (hy - 0.35)))
        K.box("Trim", -0.55, 0.55, ya, yb, -0.22, 0.26, M)
    prism_y(K, "Trim", [(-0.85, 0.26), (0.85, 0.26), (0.85, 0.40), (0.72, 0.50), (-0.72, 0.50), (-0.85, 0.40)], -hy, hy, M)
    lens = [(-0.70, 0.52), (0.70, 0.52), (0.66, 0.86), (0.44, 1.12), (-0.44, 1.12), (-0.66, 0.86)]
    hs = 0.72                                                 # 가운데 사이렌 상자
    prism_y(K, "Trim", [(-0.66, 0.52), (0.66, 0.52), (0.60, 1.0), (-0.60, 1.0)], -hs, hs, M)
    for j in range(5):                                        # 사이렌 앞 그릴 살
        y = -0.52 + j * 0.26
        K.box("Metal", 0.67, 0.74, y - 0.05, y + 0.05, 0.60, 0.92, M)
    mid = (hs + hy) / 2
    segs = [(hs + 0.04, mid - 0.04), (mid + 0.04, hy - 0.12)]
    gone = {("Rust", 1, 0), ("Crash", -1, 1)}                 # 렌즈가 깨져 없어진 칸 → 안쪽 반사판·전구가 보임
    for s, key in ((1, "LampRed"), (-1, "LampBlue")):
        for i, (a, b) in enumerate(segs):
            ya, yb = sorted((s * a, s * b))
            if (state, s, i) in gone:
                ym = (ya + yb) / 2
                K.tube("Metal", [(0, ym, 0.50), (0, ym, 0.62)], 0.30, seg=10, M=M)
                K.tube("LampClear", [(0, ym, 0.62), (0, ym, 0.86)], 0.13, seg=8, M=M)
                prism_y(K, "Metal", [(-0.34, 0.52), (-0.28, 0.52), (-0.40, 0.98), (-0.46, 0.98)], ym - 0.28, ym + 0.28, M)
                prism_y(K, key, [(-0.70, 0.52), (-0.62, 0.52), (-0.60, 0.72), (-0.67, 0.80)], ya, ya + 0.45, M)   # 남은 조각
            else:
                prism_y(K, key, lens, ya, yb, M)
        ya, yb = sorted((s * (hy - 0.10), s * hy))
        prism_y(K, "Trim", [(-0.74, 0.50), (0.74, 0.50), (0.70, 0.88), (0.47, 1.16), (-0.47, 1.16), (-0.70, 0.88)], ya, yb, M)
        ya, yb = sorted((s * (mid - 0.035), s * (mid + 0.035)))
        prism_y(K, "Trim", [(-0.72, 0.50), (0.72, 0.50), (0.68, 0.87), (0.45, 1.14), (-0.45, 1.14), (-0.68, 0.87)], ya, yb, M)


def push_bar(S, K):
    xf = S.xf; lf = S.d.get("lift", 0.0); k = "PushBar"
    for s in (1, -1):
        ya, yb = sorted((s * 1.28, s * 1.52))
        K.box(k, xf + 0.50, xf + 0.78, ya, yb, 1.95 + lf, 4.55 + lf)
        K.box("Trim", xf + 0.80, xf + 0.92, ya - 0.04, yb + 0.04, 2.1 + lf, 4.4 + lf)          # 고무 덧댐
        K.box(k, xf + 0.36, xf + 0.50, ya, yb, 2.15 + lf, 2.55 + lf)                           # 범퍼에 붙는 발
        # 전조등 앞 둥근 가드
        K.tube(k, [(xf + 0.64, s * 1.52, 4.2 + lf), (xf + 0.64, s * 3.3, 4.2 + lf), (xf + 0.48, s * 4.1, 4.0 + lf), (xf + 0.42, s * 4.3, 3.6 + lf),
                   (xf + 0.48, s * 4.1, 3.2 + lf), (xf + 0.64, s * 3.3, 3.05 + lf), (xf + 0.64, s * 1.52, 3.05 + lf)], 0.10, seg=7)
    for z in (2.35, 3.25, 4.2):
        K.tube(k, [(xf + 0.64, -1.28, z + lf), (xf + 0.64, 1.28, z + lf)], 0.11, seg=7)


def spot_light(S, K, sides):
    x = S.G["xa"] - 1.2; w = S.fW(x); t = S.fT(x)
    for s in sides:
        K.tube("Trim", [(x, s * (w - 0.75), t + 0.25), (x, s * (w - 0.12), t + 0.5)], 0.08, seg=6)
        K.tube("Trim", [(x - 0.28, s * (w + 0.02), t + 0.72), (x - 0.12, s * (w + 0.02), t + 0.72), (x + 0.4, s * (w + 0.02), t + 0.72)], 0.36, seg=12)
        K.tube("LampClear", [(x + 0.4, s * (w + 0.02), t + 0.72), (x + 0.46, s * (w + 0.02), t + 0.72)], 0.30, seg=12)


def side_pt(S, x, t, off):
    """유리방 옆면 위 점 (t 0 = 창 아래, 1 = 창 위), 바깥으로 off."""
    Lr, _ = gh_ring(S, x); (ya, za), (yb, zb) = Lr[1], Lr[2]
    n = Vector((0, zb - za, ya - yb)).normalized()
    return Vector((x, ya + (yb - ya) * t, za + (zb - za) * t)) + n * off


def window_grille(S, K, x0, x1, rng, loose):
    for s in (1, -1):
        def P(x, t, o=0.13):
            p = side_pt(S, x, t, o); return (p.x, p.y * s, p.z)
        for t in (0.05, 0.36, 0.67, 0.96):                    # 가로
            K.tube("Grille", [P(x0 + (x1 - x0) * j / 3, t) for j in range(4)], 0.075 if 0.2 < t < 0.9 else 0.10, seg=6)
        n = max(2, round((x1 - x0) / 0.62))
        for j in range(n + 1):                                # 세로 (가로 바깥쪽에 붙음)
            x = x0 + (x1 - x0) * j / n
            if 0 < j < n and rng.random() < loose:
                continue                                      # 빠진 살
            K.tube("Grille", [P(x, 0.02, 0.25), P(x, 0.99, 0.25)], 0.06, seg=6)


def EXTRA_PARTS(S, K, state):
    rng = random.Random(77 + PSTATES.index(state) if state in PSTATES else 0)
    if S.name == "Patrol":
        light_bar(S, K, -1.2, 3.35, state); push_bar(S, K); spot_light(S, K, (1, -1) if state == "Rust" else (1,))
        z = S.fT(-9.4)
        K.tube("Trim", [(-9.4, 1.6, z + 0.02), (-9.4, 1.6, z + 0.35)], 0.14, seg=8)
        K.tube("Trim", [(-9.4, 1.6, z + 0.35), (-9.6, 1.62, z + 1.6), (-10.1, 1.7, z + 2.9)], 0.035, seg=5)
        xc = -1.95; zb = S.fT(xc) - 0.25; zt = S.fR(xc) - 0.42     # 앞뒤 칸막이 철망
        for j in range(13):
            y = -3.6 + 0.6 * j
            K.tube("Metal", [(xc, y, zb), (xc, y, zt)], 0.05, seg=5)
        for zz in (zb + 0.4, (zb + zt) / 2, zt):
            K.tube("Metal", [(xc - 0.11, -3.7, zz), (xc - 0.11, 3.7, zz)], 0.06, seg=5)
    elif S.name == "PVan":
        light_bar(S, K, 2.6, 3.9, state); push_bar(S, K); spot_light(S, K, (1,))
        for (a, b) in ((-4.2, 1.2), (-9.2, -5.0), (-12.05, -10.0)):
            window_grille(S, K, a, b, rng, 0.10 if state == "Rust" else 0.16)
        for x in (-3.4, -8.6):                                # 지붕 환풍기
            z = S.fR(x)
            K.box("Trim", x - 0.95, x + 0.95, -0.95, 0.95, z - 0.08, z + 0.24)
            K.box("Metal", x - 0.75, x + 0.75, -0.75, 0.75, z + 0.24, z + 0.50)
        z = S.fR(-11.2)
        K.tube("Trim", [(-11.2, -2.6, z - 0.1), (-11.2, -2.6, z + 0.3)], 0.14, seg=8)
        K.tube("Trim", [(-11.2, -2.6, z + 0.3), (-11.4, -2.6, z + 1.8), (-11.9, -2.55, z + 3.0)], 0.035, seg=5)


def share_body(car):
    """폐차 원본 몸통 메시(UV 포함)를 이 차종 이름으로 복사 → bake_body_mesh 가 그대로 씀."""
    nm = "WKB_%s_Body" % car
    if bpy.data.meshes.get(nm):
        return
    src = bpy.data.meshes["WKB_%s_Body" % BASE[car]]
    me = src.copy(); me.name = nm
    ob = bpy.data.objects.new(nm, me); bpy.data.collections["WK_WORK"].objects.link(ob); ob.hide_render = True


def psmat(name, c, rough, metal=0.0):
    m = prev_mat(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal


def preview_police(tag, cam, tgt, lens=34, res=(1400, 800), solo=None):
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'; sc.cycles.samples = 28; sc.cycles.use_denoising = True
    for c in bpy.data.collections:
        if c.name.startswith("Wreck_"):
            for o in c.objects:
                o.hide_render = not (c.name.startswith("Wreck_Patrol_") or c.name.startswith("Wreck_PVan_"))
    for i, (car, st) in enumerate((("Patrol", "Rust"), ("Patrol", "Crash"), ("PVan", "Rust"), ("PVan", "Crash"))):
        for o in bpy.data.collections["Wreck_%s_%s" % (car, st)].objects:
            o.location = (0, 24 - 16 * i, 0)
            if solo:
                o.location = (0, 0, 0); o.hide_render = solo != car + st
    co = bpy.data.objects.get("WK_Cam") or bpy.data.objects.new("WK_Cam", bpy.data.cameras.new("WK_Cam"))
    if not co.users_collection:
        sc.collection.objects.link(co)
    sc.camera = co; co.data.lens = lens; co.location = cam
    co.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + "/police_" + tag + ".png"
    bpy.ops.render.render(write_still=True)
    for car in BASE:
        for st in PSTATES:
            for o in bpy.data.collections["Wreck_%s_%s" % (car, st)].objects:
                o.location = (0, 0, 0)


def preview_setup():
    preview_tex("Sedan", OUT + "/_tmp.png", samples=1)         # 원본 재질·해·바닥 준비
    for car in BASE:
        src = bpy.data.materials["M_WKP_" + BASE[car] + "R"]
        m = bpy.data.materials.get("M_PC_" + car)
        if m:
            bpy.data.materials.remove(m)
        m = src.copy(); m.name = "M_PC_" + car
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        t = bs.inputs["Base Color"].links[0].from_node
        t.image = bpy.data.images.load(TEX_OUT + "Wreck%sRustStd_Color.png" % car, check_existing=False)
        if NW[car]:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.name != t.name:
                    n.image = bpy.data.images.load(TEX_OUT + n.image.name.split(".")[0].replace(BASE[car], car) + ".png", check_existing=False); n.image.colorspace_settings.name = "Non-Color"
        for st in PSTATES:
            b = bpy.data.objects["Wreck_%s_%s_Body" % (car, st)]
            b.data.materials.clear(); b.data.materials.append(m)
    psmat("LampRed", (0.45, 0.012, 0.01), 0.15); psmat("LampBlue", (0.012, 0.04, 0.42), 0.15); psmat("LampClear", (0.6, 0.6, 0.55), 0.2)
    psmat("PushBar", (0.03, 0.03, 0.032), 0.55, 0.4); psmat("Grille", (0.05, 0.045, 0.042), 0.7, 0.3)


t0 = time.time()
try:
    if "build" in args:
        for car in BASE:
            share_body(car)
            for st in PSTATES:
                print("RES", build_state(car, st))
    if "scan" in args:                                        # 녹 자리 고르기 (글자가 읽히는 NOISE_W 찾기)
        tmp = os.path.join(bpy.app.tempdir or OUT, "livery"); os.makedirs(tmp, exist_ok=True)
        for car in BASE:
            draw_livery(car, tmp); PAINTS[car] = {"Std": livery(car, tmp)}
        preview_tex("Van", OUT + "/_tmp.png", samples=1)
        for nw in (0.0, 13.0, 27.0, 41.0):
            NOISE_W = nw
            for car in BASE:
                bake_textures(car, jobs=[("rust", "Std", "Color")], samples=4, size=512)
            preview_setup()
            preview_police("scan%d_L" % nw, (0, 80, 20), (0, 24, 4), 40, (700, 350)); preview_police("scan%d_R" % nw, (0, -80, 20), (0, -24, 4), 40, (700, 350))
            preview_police("scan%d_M" % nw, (0, -14, 6), (0, 8, 4), 20, (700, 350)); preview_police("scan%d_N" % nw, (0, 5, 6.5), (0, -8, 5), 12, (700, 350))
    if "bake" in args:
        tmp = os.path.join(bpy.app.tempdir or OUT, "livery"); os.makedirs(tmp, exist_ok=True)
        for car in BASE:
            draw_livery(car, tmp)
            PAINTS[car] = {"Std": livery(car, tmp)}
            NOISE_W = NW[car]
            jobs = [("rust", "Std", "Color")] + ([("rust", "Std", c) for c in ("Normal", "Rough", "Metal")] if NW[car] else [])
            print("BAKED", bake_textures(car, jobs=jobs, samples=24), "%.0fs" % (time.time() - t0))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    if "prev" in args:
        for car in BASE.values():
            PAINTS.setdefault(car, {})
        # preview_tex 는 승합 재질을 안 만듦 → 두 번 불러 준비
        preview_tex("Van", OUT + "/_tmp.png", samples=1); preview_setup()
        want = [a[2:] for a in args if a.startswith("v=")]
        V = {"left": ((6, 66, 13), (0, 0, 4), 34), "front": ((46, 34, 17), (0, 0, 3), 34), "rear": ((-46, -36, 17), (0, 0, 3), 34),
             "sL": ((7, 27, 8), (0, 0, 4), 34, (1000, 560), "PatrolRust"), "sR": ((9, -26, 8), (0, 0, 4), 34, (1000, 560), "PatrolRust"),
             "sB": ((-25, -14, 11), (0, 0, 4), 34, (1000, 560), "PatrolRust"), "cF": ((25, -14, 10), (0, 0, 4), 34, (1000, 560), "PatrolCrash"),
             "vL": ((8, 29, 9), (0, 0, 5), 34, (1000, 560), "PVanRust"), "vB": ((-27, 16, 11), (0, 0, 5), 34, (1000, 560), "PVanRust"), "patrolF": ((24, 34, 10), (5, 22, 4.5), 34),
             "vanR": ((12, -48, 9), (0, -24, 5), 34), "vanF": ((26, -40, 13), (2, -24, 5), 32), "vanB": ((-28, -40, 12), (-2, -24, 5), 34),
             "bar": ((8, 33, 13), (-1, 24, 8.3), 40), "top": ((4, 0, 80), (0, 0, 4), 34)}
        for tag in want or ("front", "rear"):
            preview_police(tag, *V[tag]); print("PREV", tag)
    if "export" in args:
        for car in BASE:
            for st in PSTATES:
                print("EXP", export_state(car, st))
    if "check" in args:
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read())
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read())
        for car in BASE:
            for st in PSTATES:
                cn = "Wreck_%s_%s" % (car, st)
                print("OVERLAP", cn, check_overlaps([cn])); print("COPLANAR", cn, check_coplanar([cn]))
except Exception:
    traceback.print_exc()
