# ⑦-3b 3번 경계석(연석) 파손 Kit8: 깨진 연석 마디 메시 + FBX + 미리보기.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/curb_damage_blender.py -- all|export|prev
# 연석 = Concrete Part, 단면 폭 1 × 높이 0.7 (Town2: 윗면 = 보도 +0.1, 밑면 = 차도 윗면 −0.1~0.15).
# 마디 하나 = 연석 길이 L 구간을 통째로 바꿈 (배치 때 연석 Part 를 그 자리에서 둘로 자르고 끼움). 두 끝 단면은 1×0.7 그대로.
# Blender 좌표: x = 연석 길이 방향 (가운데 0, −L/2..L/2), y = 폭 (−0.5 차도 쪽 .. +0.5 보도 쪽), z = 0 연석 밑면.
#   차도 = y < −0.5, 윗면 z 0.10 (평평 기준) / 보도 = y > 0.5, 윗면 z 0.60.
# 축: Kit5 규칙 — 내보낼 때 Z 축 180° 돌림 → Roblox 지역 X = −Blender x, Z = +Blender y.
#   → Roblox 지역 −Z = 차도 쪽. 배치 때 지역 −Z 가 차도를 보게 Y 회전 (0/90/180/270).
# 메시마다 물체 3가지 (같은 원점): <이름> = 겉면 (연석 Concrete 그대로), <이름>_Break = 깨진 면·부스러기 (색 다르게),
#   <이름>_Dirt = 흙 (틈·빠진 자리 바닥). 깨짐은 볼록 껍질 칼(평평한 면, 각진 모서리)로 Boolean — 노이즈 덩어리 금지 (AI 티).
# 결과 exports/curb/: CurbDamage_Kit8.fbx, kit8_mesh.json (물체마다 Roblox 지역 bbox 가운데 off·size·tris + 마디 길이 L),
#   prev8_<종류>.png · prev8_close.png
import bpy, bmesh, json, math, sys, random, os
from mathutils import Vector, Matrix

OUT = "D:/god/exports/curb/"
SW = "D:/god/exports/sidewalk/"
os.makedirs(OUT, exist_ok=True)
W, H = 1.0, 0.7
ROAD_Z, SIDE_Z = 0.10, 0.60
UVS = 8.0                       # UV = 스터드 / 8 (Studio 시험: Concrete 무늬가 옅어 배율 차이 안 보임)

# (이름, 종류, 길이 L, 씨앗)
PIECES = [
    ("Curb_Chip_A", "chip", 2.0, 11), ("Curb_Chip_B", "chip", 2.5, 12), ("Curb_Chip_C", "chip", 3.0, 13), ("Curb_Chip_D", "chip", 2.0, 14),
    ("Curb_Tilt_A", "tilt", 3.0, 21), ("Curb_Tilt_B", "tilt", 4.0, 22), ("Curb_Tilt_C", "tilt", 2.5, 23), ("Curb_Tilt_D", "tilt", 3.5, 24),
    ("Curb_Crumb_A", "crumb", 3.0, 31), ("Curb_Crumb_B", "crumb", 4.0, 32), ("Curb_Crumb_C", "crumb", 3.5, 33), ("Curb_Crumb_D", "crumb", 2.5, 34),
    ("Curb_Gap_A", "gap", 3.5, 41), ("Curb_Gap_B", "gap", 4.5, 42), ("Curb_Gap_C", "gap", 3.0, 43), ("Curb_Gap_D", "gap", 5.0, 44),
]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def new_obj(name, bm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(mat(m))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def box_bm(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    return bm


def hull_bm(pts):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    junk = list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert) and g.is_valid})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def rock_pts(R, c, sx, sy, sz, n=9):
    """각진 콘크리트 덩이: 상자 모서리 8개를 10~20% 흔들고 + 점 1~3 → 평평한 면이 있는 덩어리 (뾰족한 조각 금지)."""
    pts = []
    for ix in (-1, 1):
        for iy in (-1, 1):
            for iz in (-1, 1):
                j = 0.2
                pts.append(c + Vector((ix * sx * R.uniform(1 - j, 1), iy * sy * R.uniform(1 - j, 1), iz * sz * R.uniform(1 - j, 1))))
    # 모서리 하나 잘라낸 듯: 꼭짓점 1~2 개를 안쪽으로
    for k in R.sample(range(8), R.randint(1, 2)):
        pts[k] = c + (pts[k] - c) * R.uniform(0.45, 0.7)
    for _ in range(R.randint(1, 3)):
        pts.append(c + Vector((R.uniform(-sx, sx), R.uniform(-sy, sy), sz * R.uniform(0.8, 1.05))))
    return pts


def cut(target, cutters):
    """target 에서 cutter(볼록 껍질 bm 목록)를 빼고 새 메시로. 칼 면 = 재질 Break."""
    dg = bpy.context.evaluated_depsgraph_get()
    for k, cbm in enumerate(cutters):
        co = new_obj(target.name + "_cut%d" % k, cbm, ["Break"])
        md = target.modifiers.new("b", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = co
        try:
            md.material_mode = "TRANSFER"
        except Exception:
            pass
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
        target.modifiers.clear(); old = target.data; target.data = me; bpy.data.meshes.remove(old)
        bpy.data.objects.remove(co)
    return target


def split_break(o):
    """재질 Break 면을 따로 물체 <이름>_Break 로 떼어냄."""
    names = [m.name for m in o.data.materials]
    bi = names.index("Break") if "Break" in names else -1
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm2 = bmesh.new(); bm2.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == bi], context="FACES")
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.material_index != bi], context="FACES")
    for b in (bm, bm2):
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        for f in b.faces:
            f.material_index = 0
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(mat("Skin"))
    if not bm2.faces:
        bm2.free(); return None
    return new_obj(o.name + "_Break", bm2, ["Break"])


def join(objs, name):
    objs = [o for o in objs if o]
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in objs:
        bpy.data.objects.remove(o)
    return bm


def chips(R, n, xr, yr, scale=1.0):
    """차도 위 부스러기 n 개 (밑면 z = ROAD_Z − 0.02)."""
    out = []
    for _ in range(n):
        sx, sy, sz = (R.uniform(0.08, 0.2) * scale for _ in range(3))
        sz *= 0.7
        c = Vector((R.uniform(*xr), R.uniform(*yr), 0))
        bm = hull_bm(rock_pts(R, Vector((0, 0, 0)), sx, sy, sz, n=8))
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(R.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(R.uniform(-0.5, 0.5), 3, "X"))
        zmin = min(v.co.z for v in bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=c + Vector((0, 0, ROAD_Z - 0.02 - zmin)))
        out.append(bm)
    return out


def merge_bms(bms):
    me = bpy.data.meshes.new("t"); acc = bmesh.new()
    for b in bms:
        b.to_mesh(me); acc.from_mesh(me); b.free()
    bpy.data.meshes.remove(me)
    return acc


def dirt_bm(R, x0, x1, y0, y1, z0, z1, nx=4):
    """흙 바닥: 가로 nx 칸 × 세로 2 칸, y0 쪽 높이 z0 → y1 쪽 z1 (보도 밑에서 흘러나온 흙), 조금 울퉁불퉁."""
    bm = bmesh.new(); grid = []
    for i in range(nx + 1):
        row = []
        for j in range(3):
            t = j / 2
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * t
            z = z0 + (z1 - z0) * t ** 1.5 + (R.uniform(-0.02, 0.03) if 0 < i < nx else 0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nx):
        for j in range(2):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    return bm


def edge_cutter(R, x, size, depth_y, depth_z, side=-1):
    """연석 위·앞 모서리(차도 쪽 side=−1)를 길게 떼어낸 칼.
    x 방향으로 정거장 5~6개, 깊이는 양 끝 0 → 가운데 최대 (sin, 볼록) + 정거장마다 흔듦 → 윗면 윤곽이 불규칙한 선, 바닥은 여러 평면."""
    ey = side * W / 2
    inward = -side
    n = R.randint(5, 6)
    pts = []
    for i in range(n):
        t = i / (n - 1)
        xi = x - size + 2 * size * t + (R.uniform(-0.08, 0.08) * size if 0 < i < n - 1 else 0)
        f = math.sin(math.pi * t) ** 0.6
        dy = depth_y * f * R.uniform(0.75, 1.15)
        dz = depth_z * f * R.uniform(0.75, 1.15)
        # 바깥 (위·앞) — 칼이 모서리를 넉넉히 덮게
        pts.append(Vector((xi, ey + side * 0.3, H + 0.3)))
        if f < 0.05:
            pts.append(Vector((xi, ey + side * 0.02, H + 0.02)))
            continue
        # 윗면 안쪽 선 / 앞면 아래 선
        pts.append(Vector((xi, ey + inward * dy, H + 0.05)))
        pts.append(Vector((xi, ey + side * 0.05, H - dz)))
        # 깨진 바닥 (안쪽 점) — 정거장마다 깊이 다르게 → 여러 면
        pts.append(Vector((xi, ey + inward * dy * R.uniform(0.45, 0.7), H - dz * R.uniform(0.45, 0.75))))
    return hull_bm(pts)


def end_cutter(R, x, side_x, top=True):
    """마디 끝(x 쪽)의 금 간 모서리 깨짐 (작게)."""
    y = R.choice([-1, 1]) * W / 2 if not top else -W / 2
    s = R.uniform(0.08, 0.18)
    pts = [Vector((x + side_x * R.uniform(-0.02, 0.12), y + R.uniform(-s, s), H + R.uniform(-s, s * 0.5))) for _ in range(6)]
    pts += [Vector((x + side_x * 0.25, y, H + 0.2)), Vector((x - side_x * 0.2, y - math.copysign(0.2, y), H + 0.2))]
    return hull_bm(pts)


def build_piece(name, kind, L, seed):
    R = random.Random(seed)
    parts = []                                    # (물체, 세움) 겉면
    brk, dirt = [], []
    hx = L / 2
    if kind == "chip":
        o = new_obj(name, box_bm(-hx, hx, -W / 2, W / 2, 0, H), ["Skin"])
        cs = [edge_cutter(R, R.uniform(-hx * 0.25, hx * 0.25), R.uniform(0.45, 0.75), R.uniform(0.4, 0.65), R.uniform(0.3, 0.5))]
        if R.random() < 0.6:
            cs.append(edge_cutter(R, cs and R.uniform(-hx * 0.6, hx * 0.6), R.uniform(0.12, 0.22), 0.25, 0.2))
        if R.random() < 0.5:
            cs.append(end_cutter(R, R.choice([-hx, hx]) * 0 + R.uniform(-hx * 0.8, hx * 0.8), 1))
        cut(o, cs)
        parts.append(o)
        brk += chips(R, R.randint(1, 3), (-hx * 0.6, hx * 0.6), (-1.1, -0.6), 0.8)
    elif kind == "tilt":
        g = R.uniform(0.04, 0.08)                 # 끝 틈
        o = new_obj(name, box_bm(-hx + g, hx - g, -W / 2, W / 2, 0, H), ["Skin"])
        cs = [end_cutter(R, -hx + g, -1), end_cutter(R, hx - g, 1)]
        if R.random() < 0.7:
            cs.append(edge_cutter(R, R.uniform(-hx * 0.5, hx * 0.5), R.uniform(0.15, 0.3), 0.3, 0.25))
        cut(o, cs)
        th = math.radians(R.uniform(5, 11)); sink = R.uniform(0.05, 0.12); yaw = math.radians(R.uniform(-1.2, 1.2))
        M = Matrix.Translation((0, -W / 2, 0)) @ Matrix.Rotation(th, 4, "X") @ Matrix.Translation((0, W / 2, 0))
        M = Matrix.Translation((0, 0, -sink)) @ Matrix.Rotation(yaw, 4, "Z") @ M
        o.data.transform(M)
        parts.append(o)
        # 보도 쪽으로 벌어진 틈 밑 흙
        gap = (W / 2) - (W / 2 * math.cos(th) - H * math.sin(th))
        dirt.append(dirt_bm(R, -hx + 0.02, hx - 0.02, W / 2 - 0.05, W / 2 + gap + 0.05, SIDE_Z - 0.22, SIDE_Z - 0.08))
        brk += chips(R, R.randint(0, 2), (-hx, hx), (-0.95, -0.6), 0.6)
    elif kind == "crumb":
        o = new_obj(name, box_bm(-hx, hx, -W / 2, W / 2, 0, H), ["Skin"])
        span = R.uniform(0.35, 0.5) * L; c0 = R.uniform(-hx + span / 2 + 0.2, hx - span / 2 - 0.2)
        cs = []
        nbig = 3 if L > 3 else 2
        for k in range(nbig):
            x = c0 - span / 2 + span * (k + 0.5) / nbig + R.uniform(-0.1, 0.1)
            cs.append(edge_cutter(R, x, span / nbig * 0.9, R.uniform(0.6, 0.9), R.uniform(0.35, 0.55)))
        cs.append(edge_cutter(R, c0 + R.choice([-1, 1]) * (span / 2 + 0.2), 0.15, 0.3, 0.2))
        cut(o, cs)
        parts.append(o)
        brk += chips(R, R.randint(3, 6), (c0 - span / 2, c0 + span / 2), (-1.4, -0.6), 1.2)
        brk += chips(R, R.randint(1, 2), (c0 - span, c0 + span), (-2.0, -1.2), 0.7)
    elif kind == "gap":
        s0 = R.uniform(0.35, 0.7); s1 = R.uniform(0.35, 0.7)
        a = new_obj(name, box_bm(-hx, -hx + s0 + 0.35, -W / 2, W / 2, 0, H), ["Skin"])
        b = new_obj(name + "_b", box_bm(hx - s1 - 0.35, hx, -W / 2, W / 2, 0, H), ["Skin"])
        # 안쪽 끝을 각지게 깨뜨림 (끝면 전체를 덮는 칼 2개)
        for ob, xe, sx in ((a, -hx + s0, 1), (b, hx - s1, -1)):
            cs = []
            for k in range(2):
                pts = [Vector((xe + sx * R.uniform(-0.05, 0.15), R.uniform(-0.6, 0.6), R.uniform(-0.1, 0.8))) for _ in range(5)]
                pts += [Vector((xe + sx * 1.0, y, z)) for y in (-0.7, 0.7) for z in (-0.2, 0.9)]
                pts += [Vector((xe - sx * R.uniform(0.05, 0.25), -0.6 if k == 0 else R.uniform(-0.6, 0.0), H + 0.1))]
                cs.append(hull_bm(pts))
            cut(ob, cs)
        # 두 덩이를 한 겉면 물체로
        bm = bmesh.new(); bm.from_mesh(a.data); bm.from_mesh(b.data)
        bpy.data.objects.remove(b); bm.to_mesh(a.data); bm.free()
        parts.append(a)
        g0, g1 = -hx + s0 - 0.1, hx - s1 + 0.1
        dirt.append(dirt_bm(R, g0, g1, -W / 2 - 0.08, W / 2 + 0.02, ROAD_Z + 0.01, SIDE_Z - 0.18, nx=5))
        brk += chips(R, R.randint(3, 5), (g0 + 0.2, g1 - 0.2), (-0.4, 0.3), 1.3)
        brk += chips(R, R.randint(2, 3), (g0, g1), (-1.5, -0.7), 0.8)
    o = parts[0]
    sb = split_break(o)
    allbrk = [sb] if sb else []
    if brk:
        allbrk.append(new_obj(name + "_chips", merge_bms(brk), ["Break"]))
    res = [o]
    if allbrk:
        bm = join(allbrk, name + "_Break"); res.append(new_obj(name + "_Break", bm, ["Break"]))
    if dirt:
        res.append(new_obj(name + "_Dirt", merge_bms(dirt), ["Dirt"]))
    for r in res:
        bm = bmesh.new(); bm.from_mesh(r.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        uvl = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                p = lp.vert.co
                uv = (p.y, p.z) if ax == 0 else (p.x, p.z) if ax == 1 else (p.x, p.y)
                lp[uvl].uv = (uv[0] / UVS, uv[1] / UVS)
        bm.to_mesh(r.data); bm.free()
        r["L"] = L
    return res


def build():
    obs = []
    for name, kind, L, seed in PIECES:
        obs += build_piece(name, kind, L, seed)
    return obs


def mesh_info(obs):
    info = {}
    for o in obs:
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2
        info[o.name] = {"off": [round(-cx, 4), round(cz, 4), round(cy, 4)],
                        "size": [round(max(xs) - min(xs), 4), round(max(zs) - min(zs), 4), round(max(ys) - min(ys), 4)],
                        "tris": len(o.data.polygons), "L": o.get("L")}
    return info


def do_export():
    obs = build()
    info = {}
    for o in obs:
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.data.update()
        o.data.materials.clear(); o.data.materials.append(mat("Kit8_Plain")); o.select_set(True)
    # mesh_info 는 돌리기 전 좌표 기준 식 (Kit5·7 과 같음) → 돌린 걸 되돌려 잼
    for o in obs:
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
    info = mesh_info(obs)
    for o in obs:
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.data.update()
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "CurbDamage_Kit8.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    json.dump(info, open(OUT + "kit8_mesh.json", "w"), indent=1)
    per = {}
    for k, v in info.items():
        base = k.replace("_Break", "").replace("_Dirt", ""); per[base] = per.get(base, 0) + v["tris"]
    print("EXP", len(obs), "per piece tris", per, "sum", sum(per.values()))


# ---------- 미리보기 ----------
def pbr(name, rgb, rough, bump_scale, voronoi=False):
    m = mat(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tx = nt.nodes.new("ShaderNodeTexVoronoi" if voronoi else "ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 14 if voronoi else 22
    nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_scale
    nt.links.new(tx.outputs["Distance" if voronoi else "Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.25; mx.inputs[6].default_value = (*rgb, 1)
    nt.links.new(tx.outputs["Distance" if voronoi else "Fac"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def sidewalk_mat():
    m = mat("SW"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (-0.1, -0.1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(SW + "SW_Color.png"); t.projection = "BOX"; t.projection_blend = 0.1; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    nt.links.new(t.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (0.855, 0.807, 0.716, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    return m


def slab(name, x0, x1, y0, y1, z0, z1, m):
    o = new_obj(name, box_bm(x0, x1, y0, y1, z0, z1), [])
    o.data.materials.append(m); return o


def do_prev():
    obs = build()
    skin = pbr("Skin", (0.51, 0.50, 0.46), 0.85, 0.08)
    brk = pbr("Break", (0.20, 0.19, 0.165), 0.95, 0.35, voronoi=True)
    drt = pbr("Dirt", (0.10, 0.075, 0.05), 1.0, 0.5)
    road = pbr("Road", (0.045, 0.045, 0.05), 0.9, 0.3, voronoi=True)
    sw = sidewalk_mat()
    for o in obs:
        nm = o.name
        o.data.materials.clear()
        o.data.materials.append(brk if nm.endswith("_Break") else drt if nm.endswith("_Dirt") else skin)
    sc = bpy.context.scene
    kinds = ["chip", "tilt", "crumb", "gap"]
    rows = {}
    for o in obs:
        base = o.name.replace("_Break", "").replace("_Dirt", "")
        kind = next(p[1] for p in PIECES if p[0] == base)
        rows.setdefault(kind, {}).setdefault(base, []).append(o)
    for r, kind in enumerate(kinds):
        y = r * 12; x = 0.0
        stub = 2.0
        for base, os_ in rows[kind].items():
            L = os_[0]["L"]
            slab("stub", x, x + stub, y - 0.5, y + 0.5, 0, H, skin); x += stub
            for o in os_:
                o.location = (x + L / 2, y, 0)
            x += L
        slab("stub", x, x + stub, y - 0.5, y + 0.5, 0, H, skin); x += stub
        slab("road", -3, x + 3, y - 6, y - 0.5, -0.5, ROAD_Z, road)
        slab("side", -3, x + 3, y + 0.5, y + 5, -0.5, SIDE_Z, sw)
        rows[kind]["_len"] = x
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(40), 0, math.radians(160))  # 보도 쪽 위에서 → 앞면(차도 쪽) 그늘, 모서리 선 보이게
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    cam = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 700
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    for r, kind in enumerate(kinds):
        Lx = rows[kind]["_len"]; y = r * 12
        co.location = (Lx / 2, y - 9.5, 4.6); co.rotation_euler = (math.radians(66), 0, 0); cam.lens = 24
        sc.render.filepath = OUT + "prev8_%s.png" % kind; bpy.ops.render.render(write_still=True); print("PREV", kind)
    # 눈높이 (차도에서 5 위, 연석 따라 봄)
    for r, kind in enumerate(kinds):
        y = r * 12
        co.location = (-1.5, y - 3.5, 5.0); co.rotation_euler = (math.radians(68), 0, math.radians(-72)); cam.lens = 28
        sc.render.filepath = OUT + "prev8_eye_%s.png" % kind; bpy.ops.render.render(write_still=True); print("PREV eye", kind)
    # 가까이: crumb 줄 첫 마디, gap 줄 첫 마디
    for nm, kind in (("prev8_close_crumb.png", "crumb"), ("prev8_close_gap.png", "gap")):
        base = next(k for k in rows[kind] if k != "_len"); o = rows[kind][base][0]
        cx = o.location.x; y = kinds.index(kind) * 12
        co.location = (cx + 1.5, y - 3.2, 2.4); co.rotation_euler = (math.radians(62), 0, math.radians(20)); cam.lens = 30
        sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True); print("PREV", nm)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "export"):
        clear(); do_export()
    if a[0] in ("all", "prev"):
        clear(); do_prev()
