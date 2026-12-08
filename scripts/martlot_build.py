# 마트 주차장 소품 (2026-12-09, Blender, exec → build_lot())
# 먼저 hospital_props · map_overgrowth · coplanar_check · pharmacy_build · cafe_build · mart_build 를 exec 해 둘 것
#   (PAcc·pface·lbox·lseg·tbox·tf·CAcc·acc_to_pacc·cart 를 그대로 씀). **백그라운드 Blender**: blender -b --factory-startup --python <러너> < /dev/null
# 결정(사용자): 버려진 차 많이 · 기둥 간판 · 카트 보관소·가로등 · 풀·금 간 바닥.
# 바닥(아스팔트·주차선·금·구멍·풀)·가로등·차는 **맵 것** (Studio 에서 Road_AsphaltOld·LineWorn·Road_* 꾸밈·Foliage_GrassClump·
#   StreetLamp(Fallen)·Car_* 복제) — 여기서는 맵에 없는 것만: 기둥 간판(pylon 텍스처, 영어만), 카트 보관소(+ 마트 카트), 연석 섬, 차 멈춤턱.
# 좌표: 주차장 로컬 (x 동, y 위, z 남) = 월드 − (518, 0.5, 119). 아스팔트 윗면 로컬 y 0.2 (월드 0.7). Blender = (−x, z, y).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

LOT_O = (518.0, 0.5, 119.0)
MT_ORIGIN = LOT_O; PH_ORIGIN = LOT_O; CF_ORIGIN = LOT_O      # W·col_box·place 가 읽음 (마트 값 덮어씀)
AY = 0.2                                                       # 아스팔트 윗면
PCOLS = []; RAMPS = []; TILTS = []
PMAT_RGB.update({"conc": (0.62, 0.61, 0.58), "dirt": (0.33, 0.28, 0.21), "steel": (0.62, 0.63, 0.64), "pylon": (0.6, 0.2, 0.15),
                 "red": (0.6, 0.15, 0.12), "metal": (0.5, 0.5, 0.52), "dark": (0.12, 0.12, 0.13)})
UVSC.update({"conc": (4.0, 4.0), "dirt": (6.0, 6.0)})
ALL6 = ("-u", "+u", "-y", "+y", "-w", "+w")

# 주차칸: 칸 가운데 x = −106 + 14k (k 0..15). 행 머리(통로 반대쪽) z, 머리에서 칸 안쪽 방향
ROWS = {"A": (-71.0, 1), "B": (12.0, -1), "C": (16.0, 1)}       # 행 A 월드 z 48..78 / B 102..131 / C 135..164
CORRALS = [("B", 3), ("C", 11), ("A", 7)]                       # 카트 보관소 칸
ISLAND = (12.0, 16.0)
ISLAND_SEG = [(-113.0, -7.0), (7.0, 113.0)]
PYLON = (-106.0, -73.0)                                         # 월드 (412, 46) 북서 모퉁이 보도


def Wl(p):
    return (LOT_O[0] + p[0], LOT_O[1] + p[1], LOT_O[2] + p[2])


def wbox(PA, mat, x0, x1, y0, y1, z0, z1, skip=()):
    mats = mat if isinstance(mat, dict) else {k: (None if k in skip else mat) for k in ALL6}
    lbox(PA, mats, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def colw(x0, x1, y0, y1, z0, z1, yaw=0.0):
    c = Wl(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    PCOLS.append(c + (x1 - x0, y1 - y0, z1 - z0, yaw))


# ---------------- 기둥 간판 ----------------
def pylon(PA):
    """판 16×8 (y 24..32), 두께 1.2, 두 면에 pylon 텍스처. 기둥 2 (H형 강) + 콘크리트 받침 + 판 테두리·윗덮개, 아래 사다리·발판."""
    x, z = PYLON
    a, b, y0, y1 = x - 8.0, x + 8.0, 24.0, 32.0
    zf, zb = z - 0.6, z + 0.6
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    ctr = (x, (y0 + y1) / 2, z)
    # 북쪽 면 (큰길에서 봄): 보는 사람 왼쪽 = 동(+x) → u 0 을 b 에
    pface(PA, "pylon", [(b, y0, zf), (a, y0, zf), (a, y1, zf), (b, y1, zf)], uv, away=ctr)
    # 남쪽 면 (주차장에서 봄): 왼쪽 = 서(−x) → u 0 을 a 에
    pface(PA, "pylon", [(a, y0, zb), (b, y0, zb), (b, y1, zb), (a, y1, zb)], uv, away=ctr)
    # 테두리 (판보다 0.15 밖, 앞뒤로 0.1 나옴 → 판 면과 겹치지 않음)
    t = 0.35
    for (u0, u1, v0, v1) in ((a - t, b + t, y1, y1 + t), (a - t, b + t, y0 - t, y0), (a - t, a, y0, y1), (b, b + t, y0, y1)):
        wbox(PA, "metal", u0, u1, v0, v1, zf - 0.1, zb + 0.1)
    wbox(PA, "metal", a - 0.6, b + 0.6, y1 + t, y1 + t + 0.3, zf - 0.4, zb + 0.4)            # 윗덮개
    for u in (x - 4.5, x + 4.5):                                                             # 기둥 (H형: 가운데 판 + 양쪽 날개)
        wbox(PA, "steel", u - 0.12, u + 0.12, -0.3, y0 - t + 0.05, z - 0.55, z + 0.55, skip=("-y",))
        for dz in (-0.55, 0.55):
            wbox(PA, "steel", u - 0.6, u + 0.6, -0.3, y0 - t + 0.05, z + dz - 0.08, z + dz + 0.08, skip=("-y",))
        wbox(PA, "conc", u - 1.4, u + 1.4, -0.3, 0.9, z - 1.4, z + 1.4, skip=("-y",))       # 받침
        for dx in (-0.9, 0.9):                                                              # 받침 볼트
            for dz in (-0.9, 0.9):
                wbox(PA, "dark", u + dx - 0.12, u + dx + 0.12, 0.85, 1.15, z + dz - 0.12, z + dz + 0.12, skip=("-y",))
    for yy in (8.0, 16.0):                                                                   # 기둥 사이 가로대
        wbox(PA, "steel", x - 4.38, x + 4.38, yy - 0.25, yy + 0.25, z - 0.2, z + 0.2)
    # 판 밑 점검 발판 (뒤쪽) + 사다리 (서쪽 기둥 남쪽)
    wbox(PA, "metal", a + 1.0, b - 1.0, y0 - t - 0.25, y0 - t, zb + 0.15, zb + 1.6)
    ux = x - 4.5 + 0.9
    for side in (-0.35, 0.35):
        lseg(PA, "metal", (ux + side, 2.0, z + 1.05), (ux + side, y0 - t - 0.2, z + 1.05), 0.1, 0.1)
    for yy in range(3, int(y0) - 1, 1):
        lseg(PA, "metal", (ux - 0.45, float(yy), z + 1.05), (ux + 0.45, float(yy), z + 1.05), 0.07, 0.07)
    colw(x - 6.0, x - 3.0, -0.3, 24.0, z - 1.4, z + 1.4)
    colw(x + 3.0, x + 6.0, -0.3, 24.0, z - 1.4, z + 1.4)
    colw(a, b, y0 - 0.5, y1 + 0.7, zf - 0.3, zb + 0.3)


# ---------------- 연석 섬 ----------------
def islands(PA, rng):
    """주차 행 B·C 사이 섬 (z 12..16), 가운데 틈 (x −7..7) 으로 사람이 지나감. 연석 0.5 + 흙 (윗면 0.6, 연석보다 낮음). 연석 몇 군데 깨짐."""
    z0, z1 = ISLAND
    for (a, b) in ISLAND_SEG:
        top = 0.75
        wbox(PA, {"-u": "conc", "+u": "conc", "-y": None, "+y": "conc", "-w": "conc", "+w": "conc"}, a, b, 0.05, top, z0, z0 + 0.5)
        wbox(PA, {"-u": "conc", "+u": "conc", "-y": None, "+y": "conc", "-w": "conc", "+w": "conc"}, a, b, 0.05, top, z1 - 0.5, z1)
        wbox(PA, {"-u": "conc", "+u": "conc", "-y": None, "+y": "conc", "-w": None, "+w": None}, a, a + 0.5, 0.05, top, z0 + 0.5, z1 - 0.5)
        wbox(PA, {"-u": "conc", "+u": "conc", "-y": None, "+y": "conc", "-w": None, "+w": None}, b - 0.5, b, 0.05, top, z0 + 0.5, z1 - 0.5)
        pface(PA, "dirt", [(a + 0.5, 0.6, z0 + 0.5), (b - 0.5, 0.6, z0 + 0.5), (b - 0.5, 0.6, z1 - 0.5), (a + 0.5, 0.6, z1 - 0.5)], away=(0, -5, 0))
        # 깨진 연석 조각 (떨어져 나와 아스팔트에 뒹굶)
        for _ in range(3):
            u = rng.uniform(a + 4, b - 4); sz = rng.choice((z0 - 0.9, z1 + 0.9))
            M = rotm(("Y", rng.uniform(0, 360)), ("X", rng.uniform(-14, 14)))
            tbox(PA, "conc", (u, AY + 0.2, sz), (rng.uniform(0.9, 1.6), 0.42, 0.5), M)
        colw(a, b, 0.05, top, z0, z1)


# ---------------- 차 멈춤턱 ----------------
def wheel_stops(PA, rng):
    """칸마다 콘크리트 멈춤턱 (6×0.45×0.5, 머리선에서 칸 안쪽 1.0). 15% 없음, 15% 비뚤어짐, 10% 두 동강."""
    skip = {(r, k) for r, k in CORRALS}
    for r, (zh, sgn) in ROWS.items():
        for k in range(16):
            if (r, k) in skip:
                continue
            x = -106.0 + 14.0 * k
            z = zh + sgn * 1.0
            p = rng.random()
            if p < 0.15:
                continue
            if p < 0.25:      # 두 동강
                for (dx, L, yaw) in ((-1.6, 2.7, rng.uniform(-8, 8)), (1.7, 2.6, rng.uniform(10, 35))):
                    tbox(PA, "conc", (x + dx, AY + 0.2, z + rng.uniform(-0.2, 0.6) * sgn), (L, 0.45, 0.5), rotm(("Y", yaw)))
                continue
            yaw = rng.uniform(-25, 25) if p < 0.4 else rng.uniform(-2, 2)
            dz = rng.uniform(0.3, 2.2) * sgn if p < 0.4 else 0.0
            tbox(PA, "conc", (x + rng.uniform(-0.3, 0.3), AY + 0.2, z + dz), (6.0, 0.45, 0.5), rotm(("Y", yaw)))
            for dx in (-2.0, 2.0):          # 쇠말뚝 머리
                q = Vector((x, 0, z + dz)) + rotm(("Y", yaw)) @ Vector((dx, 0, 0))
                wbox(PA, "dark", q.x - 0.07, q.x + 0.07, AY + 0.4, AY + 0.5, q.z - 0.07, q.z + 0.07, skip=("-y",))


# ---------------- 카트 보관소 ----------------
def corral(PA, A, rng, r, k):
    """6×20 철 파이프 울 (머리 쪽 막힘, 통로 쪽 열림) + 위 빨간 판 + 안에 카트 겹쳐 꽂힘 3~5."""
    zh, sgn = ROWS[r]
    x = -106.0 + 14.0 * k
    za, zb = zh + sgn * 2.0, zh + sgn * 22.0
    lo, hi = min(za, zb), max(za, zb)
    xs = (x - 3.0, x + 3.0)
    for xx in xs:
        for zz in (lo, (lo + hi) / 2, hi):
            wbox(PA, "steel", xx - 0.15, xx + 0.15, AY - 0.1, AY + 3.8, zz - 0.15, zz + 0.15, skip=("-y",))
        for yy in (1.3, 2.5, 3.6):
            lseg(PA, "steel", (xx, AY + yy, lo + 0.16), (xx, AY + yy, hi - 0.16), 0.16, 0.16)
    zc = za                                                           # 막힌 쪽 (머리)
    for yy in (1.3, 2.5, 3.6):
        lseg(PA, "steel", (xs[0] + 0.16, AY + yy, zc), (xs[1] - 0.16, AY + yy, zc), 0.16, 0.16)
    wbox(PA, "red", x - 2.8, x + 2.8, AY + 3.85, AY + 5.0, zc - 0.08, zc + 0.08)        # 판
    wbox(PA, "steel", x - 0.1, x + 0.1, AY + 3.65, AY + 3.9, zc - 0.1, zc + 0.1)
    n = rng.randint(3, 5)
    yaw = 90.0 if sgn > 0 else -90.0                                  # 카트 손잡이(로컬 −x) 가 통로 쪽
    for i in range(n):
        zz = za + sgn * (2.5 + i * 1.1)
        cart(PA, A, tf(x + i * 0.07, zz, yaw, AY + i * 0.06), rng)
    colw(x - 3.2, x + 3.2, AY - 0.1, AY + 5.0, lo - 0.2, hi + 0.2)


def build_lot(seed=81):
    global PCOLS, RAMPS, TILTS
    PCOLS = []; RAMPS = []; TILTS = []
    col = bpy.data.collections.get("MartLot")
    if col is None:
        col = bpy.data.collections.new("MartLot"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed)
    PA = PAcc(); A = CAcc(); A.rng = random.Random(seed + 1)
    pylon(PA)
    islands(PA, rng)
    wheel_stops(PA, rng)
    for r, k in CORRALS:
        corral(PA, A, rng, r, k)
    acc_to_pacc(A, PA)
    res = PA.finish(col, prefix="MartLot_")
    big = [x for x in res if x[1] > 18000]
    return "tris %d | %s | colliders %d | OVER18k %s" % (sum(t for _, t in res), ", ".join("%s %d" % x for x in res), len(PCOLS), big)


def export_lot(path=r"D:\god\exports\MartLot.fbx", centers=r"D:\god\exports\MartLot_centers.json"):
    import json
    objs = [o for o in bpy.data.collections["MartLot"].objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        out[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
        out[o.name + "_tris"] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    json.dump(out, open(centers, "w"), indent=1)
    fmt = lambda L: ";".join(",".join("%g" % round(v, 4) for v in c) for c in L)
    open(r"D:\god\exports\MartLot_cols.txt", "w").write(fmt(PCOLS))
    return "%s, %d objects" % (path, len(objs))
