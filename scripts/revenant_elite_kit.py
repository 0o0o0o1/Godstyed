# 이빨 망령 에픽·레전더리 공통 강화형 부품 (2026-12-08)
# 셔터 볏(등) · 오른쪽 어깨 셔터 견갑 · 큰 톱날 팔 · 갈비뼈 코어
# 좌표: 기본 모델(ServerStorage.Assets.Enemies.ToothedRevenant, 크기 배율 1) 의 HumanoidRootPart 기준.
#   Roblox 루트 공간 (rx, ry, rz) → Blender (-rx, rz, ry)   (앞 = Roblox -Z = Blender -Y)
# 실행: exec(open(r"D:\god\scripts\revenant_elite_kit.py", encoding="utf-8").read())
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

COL = "RevenantElite"
EXPORT = r"D:\god\exports\RevenantElite.fbx"
rng = random.Random(7)


def R(rx, ry, rz):
    return Vector((-rx, rz, ry))


def col(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def clear(name):
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)


MATS = {"Iron": (0.16, 0.15, 0.14), "Rust": (0.30, 0.14, 0.07), "Shutter": (0.42, 0.41, 0.39),
        "Glow": (0.75, 0.35, 1.0), "Proxy": (0.25, 0.3, 0.2)}


def mat(key):
    m = bpy.data.materials.get("M_RE_" + key)
    if m is None:
        m = bpy.data.materials.new("M_RE_" + key)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*MATS[key], 1)
        b.inputs["Roughness"].default_value = 0.6
        b.inputs["Metallic"].default_value = 0.0 if key in ("Glow", "Proxy") else 0.7
        if key == "Glow":
            b.inputs["Emission Color"].default_value = (*MATS[key], 1)
            b.inputs["Emission Strength"].default_value = 4
    return m


def obj_from_bm(name, bm, key, collection=COL):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col(collection).objects.link(o)
    me.materials.append(mat(key))
    return o


def finish(o, solid=0.0, uv=True):
    """두께·UV 를 실제 메시에 반영, 변환 적용"""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    if solid:
        m = o.modifiers.new("S", "SOLIDIFY")
        m.thickness = solid
        m.offset = 0
        bpy.ops.object.modifier_apply(modifier="S")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in o.data.polygons:
        p.use_smooth = False
    if uv:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.cube_project(cube_size=1.5)
        bpy.ops.object.mode_set(mode="OBJECT")
    return o


# ── 셔터 판 하나 (긴 쪽 = 로컬 X, 높이 = 로컬 Z, 볼록 = 로컬 -Y) ──
def slat_bm(length, height=0.34, nx=10, bend=0.10, torn=0.12):
    prof = [(0.0, 0.0), (-0.035, 0.06), (-0.06, 0.13), (-0.05, 0.21), (-0.015, 0.28), (0.02, 1.0)]
    prof = [(y, z * height if z < 1 else height) for y, z in prof]
    bm = bmesh.new()
    rows = []
    for u in range(nx + 1):
        t = u / nx
        x = (t - 0.5) * length
        # 찌그러짐: 가운데가 뒤로 휘고 끝이 처짐 + 무작위 우그러짐
        by = bend * (1 - (2 * t - 1) ** 2) + rng.uniform(-0.025, 0.025)
        bz = -0.06 * (2 * t - 1) ** 2 + rng.uniform(-0.02, 0.02)
        row = []
        for j, (py, pz) in enumerate(prof):
            xx = x
            if u in (0, nx):  # 찢긴 끝
                xx += (-1 if u == 0 else 1) * rng.uniform(-torn, torn * 0.3)
            row.append(bm.verts.new((xx, py + by, pz + bz)))
        rows.append(row)
    for u in range(nx):
        for j in range(len(prof) - 1):
            bm.faces.new((rows[u][j], rows[u + 1][j], rows[u + 1][j + 1], rows[u][j + 1]))
    return bm


def place(o, loc, rot_deg=(0, 0, 0)):
    o.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    o.location = loc


def box_bm(sx, sy, sz, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    return bm


def build_proxy():
    clear("RE_PROXY")
    bones = {  # Roblox 루트 공간 중심, 크기
        "Head": ((0, 1.67, 0), (1.16, 1.18, 1.16)), "UpperTorso": ((0, 0.25, 0), (1.94, 1.70, 1.0)),
        "LowerTorso": ((0, -0.8, 0), (1.99, 0.4, 1.0)), "RUA": ((1.47, 0.43, 0), (1, 1.24, 1)),
        "RLA": ((1.47, -0.2, 0), (1, 1.12, 1)), "LUA": ((-1.47, 0.43, 0), (1, 1.24, 1)),
        "LLA": ((-1.47, -0.2, 0), (1, 1.12, 1)), "RUL": ((0.5, -1.47, 0), (0.99, 1.36, 0.97)),
        "LUL": ((-0.5, -1.47, 0), (0.99, 1.36, 0.97)), "RLL": ((0.5, -2.6, 0), (0.9, 1.2, 0.9)),
        "LLL": ((-0.5, -2.6, 0), (0.9, 1.2, 0.9)),
    }
    for n, (c, s) in bones.items():
        o = obj_from_bm("PROXY_" + n, box_bm(s[0] * 0.8, s[2] * 0.8, s[1] * 0.92), "Proxy", "RE_PROXY")
        o.location = R(*c)


def build_crest():
    """등의 셔터 볏: 5장이 위·뒤로 부채처럼 솟아 머리 위까지"""
    objs = []
    for i in range(6):
        L = 2.6 - i * 0.22
        bm = slat_bm(L, height=0.36, bend=0.10 + i * 0.03)
        o = obj_from_bm(f"EliteCrest_Slat{i}__Shutter", bm, "Shutter")
        y = 0.78 + i * 0.47
        z = 0.74 + i * 0.12 + i * i * 0.015
        tilt = 16 + i * 7        # 뒤로 젖힘
        yaw = (-1) ** i * rng.uniform(3, 7)
        roll = (-1) ** (i + 1) * rng.uniform(3, 8)
        # Blender: 판 높이(+Z)를 위로, 볼록(-Y)= 앞(몸 쪽)… 볏은 바깥(뒤, +Y)이 볼록하도록 Z 180°
        place(o, R(0, y, z), (-tilt, roll, 180 + yaw))
        objs.append(finish(o, solid=0.055))
    # 판을 잡아 주는 쇠 띠 2개 (등에서 볏 꼭대기까지 휘어 올라감)
    for side in (-1, 1):
        bm = bmesh.new()
        pts = []
        for k in range(9):
            t = k / 8
            y = 0.35 + t * 2.85
            z = 0.56 + 0.16 * t + 0.40 * t * t
            pts.append(R(side * 0.42, y, z))
        w, d = 0.13, 0.07
        rings = []
        for k, p in enumerate(pts):
            tan = (pts[min(k + 1, 8)] - pts[max(k - 1, 0)]).normalized()
            side_v = Vector((1, 0, 0))
            nrm = tan.cross(side_v).normalized()
            ring = [bm.verts.new(p + side_v * sx * w / 2 + nrm * sy * d / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            rings.append(ring)
        for k in range(8):
            for q in range(4):
                a, b = rings[k][q], rings[k][(q + 1) % 4]
                c, e = rings[k + 1][(q + 1) % 4], rings[k + 1][q]
                bm.faces.new((a, b, c, e))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        o = obj_from_bm(f"EliteCrest_Strut{'L' if side < 0 else 'R'}__Iron", bm, "Iron")
        objs.append(finish(o))
    # 판 사이 틈에서 새는 빛 (얇은 막대 4개)
    bm = bmesh.new()
    for i in range(5):
        y = 0.78 + i * 0.47 + 0.33
        z = 0.74 + i * 0.12 + (i + 0.5) ** 2 * 0.015 + 0.10
        L = 1.9 - i * 0.22
        b2 = box_bm(L, 0.04, 0.05)
        m = Matrix.Translation(R(0, y, z)) @ Euler((math.radians(-(19 + i * 7)), 0, 0)).to_matrix().to_4x4()
        bmesh.ops.transform(b2, matrix=m, verts=b2.verts)
        tmp = bpy.data.meshes.new("tmp")
        b2.to_mesh(tmp)
        b2.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    o = obj_from_bm("EliteCrest_Glow__Glow", bm, "Glow")
    objs.append(finish(o, uv=False))
    return objs


def build_shoulder():
    """오른쪽 어깨: 셔터 판 3장이 어깨를 감싸며 겹쳐 내려감 + 철근 가시 3개"""
    objs = []
    cx, cy = 1.30, 0.50
    for i in range(3):
        r = 0.95 - i * 0.05
        oy = -i * 0.28
        ox = i * 0.10
        bm = bmesh.new()
        n = 9
        a0, a1 = math.radians(25 + i * 18), math.radians(150 - i * 4)
        depth = 1.36 - i * 0.12
        rows = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            rr = r + rng.uniform(-0.03, 0.03)
            # 바깥(오른쪽, +X) 으로 열린 아치: 각도 0 = +X
            px = cx + ox + rr * math.cos(math.pi - a) * -1
            py = cy + oy + rr * math.sin(a) * 0.85
            row = []
            for zz in (-depth / 2, -depth / 4, 0, depth / 4, depth / 2):
                ripple = 0.03 * math.sin(zz * 9 + i)
                row.append(bm.verts.new(R(px + ripple, py + ripple * 0.5, zz)))
            rows.append(row)
        for k in range(n):
            for j in range(4):
                bm.faces.new((rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]))
        o = obj_from_bm(f"EliteShoulder_R{i}__Shutter", bm, "Shutter")
        objs.append(finish(o, solid=0.06))
    # 철근 가시
    bm = bmesh.new()
    for k, (dx, dz, ang, ln) in enumerate(((0.15, -0.35, 28, 0.95), (0.35, 0.05, 40, 1.15), (0.25, 0.42, 22, 0.8))):
        b2 = bmesh.new()
        bmesh.ops.create_cone(b2, cap_ends=True, segments=6, radius1=0.075, radius2=0.012, depth=ln)
        bmesh.ops.translate(b2, vec=(0, 0, ln / 2), verts=b2.verts)
        m = (Matrix.Translation(R(cx + dx, cy + 0.78, dz))
             @ Euler((math.radians(-dz * 30), math.radians(ang), 0)).to_matrix().to_4x4())
        bmesh.ops.transform(b2, matrix=m, verts=b2.verts)
        tmp = bpy.data.meshes.new("tmp")
        b2.to_mesh(tmp)
        b2.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    o = obj_from_bm("EliteShoulder_RSpikes__Rust", bm, "Rust")
    objs.append(finish(o))
    return objs


def build_saw():
    """큰 톱날 (지름 2.2, 축 = Roblox X) + 축 허브 + 팔 덮개 + 톱날 덮개"""
    objs = []
    C = (1.66, -1.08, 0.0)
    teeth, R1, R2 = 28, 0.96, 1.12
    bm = bmesh.new()
    outer, inner = [], []
    for k in range(teeth * 2):
        a = 2 * math.pi * k / (teeth * 2)
        r = R2 if k % 2 == 0 else R1
        a2 = a + (0.06 if k % 2 == 0 else 0)  # 톱니 기울기
        outer.append((r * math.cos(a2), r * math.sin(a2)))
    for k in range(16):
        a = 2 * math.pi * k / 16
        inner.append((0.2 * math.cos(a), 0.2 * math.sin(a)))
    th = 0.09
    vo = [[bm.verts.new(R(C[0] + s * th / 2, C[1] + y, C[2] + z)) for (y, z) in outer] for s in (-1, 1)]
    vi = [[bm.verts.new(R(C[0] + s * th / 2, C[1] + y, C[2] + z)) for (y, z) in inner] for s in (-1, 1)]
    no, ni = len(outer), len(inner)
    for k in range(no):  # 바깥 테두리
        bm.faces.new((vo[0][k], vo[0][(k + 1) % no], vo[1][(k + 1) % no], vo[1][k]))
    for k in range(ni):  # 안쪽 구멍
        bm.faces.new((vi[0][k], vi[1][k], vi[1][(k + 1) % ni], vi[0][(k + 1) % ni]))
    for s in (0, 1):  # 양 면: 바깥점과 안쪽점을 이어 띠
        for k in range(no):
            j0 = int(k * ni / no) % ni
            j1 = int((k + 1) * ni / no) % ni
            if j0 == j1:
                f = (vo[s][k], vo[s][(k + 1) % no], vi[s][j0])
            else:
                f = (vo[s][k], vo[s][(k + 1) % no], vi[s][j1], vi[s][j0])
            bm.faces.new(f if s == 1 else f[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = obj_from_bm("EliteSaw_R__Iron", bm, "Iron")
    objs.append(finish(o))
    # 허브 (톱날과 같이 돈다)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.3, radius2=0.3, depth=0.26)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler((0, math.radians(90), 0)).to_matrix())
    bmesh.ops.translate(bm, vec=R(*C), verts=bm.verts)
    o = obj_from_bm("EliteSaw_RHub__Rust", bm, "Rust")
    objs.append(finish(o))
    # 팔 덮개 (아래팔을 감싼 두꺼운 쇠통, 톱날 축까지 뻗음)
    bm = box_bm(0.78, 1.0, 1.15, bevel=0.08)
    bmesh.ops.translate(bm, vec=R(1.52, -0.45, 0.0), verts=bm.verts)
    o = obj_from_bm("EliteSawArm_R__Iron", bm, "Iron")
    objs.append(finish(o))
    bm = box_bm(0.2, 0.5, 0.75, bevel=0.03)  # 축 받침
    bmesh.ops.translate(bm, vec=R(1.86, -1.0, 0.0), verts=bm.verts)
    o = obj_from_bm("EliteSawArm_RMount__Rust", bm, "Rust")
    objs.append(finish(o))
    # 톱날 덮개: 위·뒤쪽 반을 덮는 휜 판 (돌지 않음)
    bm = bmesh.new()
    rows = []
    for k in range(11):
        a = math.radians(-10 + 150 * k / 10)  # 위에서 뒤쪽으로
        y, z = 1.22 * math.sin(a + math.pi / 2) * 1.0, 1.22 * math.cos(a + math.pi / 2) * -1.0
        row = [bm.verts.new(R(C[0] + dx, C[1] + y, C[2] + z)) for dx in (-0.16, 0.0, 0.16)]
        rows.append(row)
    for k in range(10):
        for j in range(2):
            bm.faces.new((rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]))
    o = obj_from_bm("EliteSawGuard_R__Shutter", bm, "Shutter")
    objs.append(finish(o, solid=0.05))
    return objs


def build_ribs():
    """가슴: 금 간 갈비뼈 철띠 3쌍 + 그 틈의 빛"""
    objs = []
    bm = bmesh.new()
    for side in (-1, 1):
        for i in range(3):
            y = 0.72 - i * 0.30
            pts = []
            for k in range(7):
                t = k / 6
                x = side * (0.24 + t * 0.78)
                z = -0.54 + 0.42 * t * t
                yy = y - 0.10 * t + rng.uniform(-0.015, 0.015)
                pts.append(R(x, yy, z))
            w, d = 0.11, 0.07
            rings = []
            for k, p in enumerate(pts):
                tan = (pts[min(k + 1, 6)] - pts[max(k - 1, 0)]).normalized()
                up = Vector((0, 0, 1))
                nrm = tan.cross(up).normalized()
                ring = [bm.verts.new(p + up * sy * w / 2 + nrm * sx * d / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                rings.append(ring)
            for k in range(6):
                for q in range(4):
                    bm.faces.new((rings[k][q], rings[k][(q + 1) % 4], rings[k + 1][(q + 1) % 4], rings[k + 1][q]))
            bm.faces.new(rings[0][::-1])
            bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = obj_from_bm("EliteRibs__Iron", bm, "Iron")
    objs.append(finish(o))
    # 갈비뼈 틈의 빛 (가슴 표면 바로 위 얇은 판)
    bm = bmesh.new()
    for side in (-1, 1):
        for i in range(2):
            y = 0.57 - i * 0.30
            b2 = box_bm(0.62, 0.025, 0.07)
            m = (Matrix.Translation(R(side * 0.55, y - 0.04, -0.505))
                 @ Euler((0, math.radians(side * -8), 0)).to_matrix().to_4x4())
            bmesh.ops.transform(b2, matrix=m, verts=b2.verts)
            tmp = bpy.data.meshes.new("tmp")
            b2.to_mesh(tmp)
            b2.free()
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
    o = obj_from_bm("EliteRibs_Glow__Glow", bm, "Glow")
    objs.append(finish(o, uv=False))
    return objs


def build_all():
    clear(COL)
    col(COL)
    build_proxy()
    objs = build_crest() + build_shoulder() + build_saw() + build_ribs()
    tris = 0
    lines = []
    deps = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        tris += n
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        s = mx - mn
        # Roblox 루트 공간 중심/크기로 기록 (rx=-bx, ry=bz, rz=by)
        lines.append(f"{o.name}|{-c.x:.3f},{c.z:.3f},{c.y:.3f}|{s.x:.3f},{s.z:.3f},{s.y:.3f}|{n}")
    return f"{len(objs)} parts, {tris} tris\n" + "\n".join(lines)


def export_kit():
    bpy.ops.object.select_all(action="DESELECT")
    objs = [o for o in bpy.data.collections[COL].objects if o.type == "MESH"]
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=EXPORT, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE",
                             add_leaf_bones=False, bake_anim=False, path_mode="AUTO")
    return "exported " + EXPORT
