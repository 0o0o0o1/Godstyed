# ⑦-3b Kit5: sidewalk_damage_build.py 아틀라스로 판 맞춤 손상 메시 + FBX + 눈높이 미리보기.
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/sidewalk_damage_blender.py -- all|export|prev
# 좌표: 메시 원점 = 판 (i,j) 가운데, 높이 0 = 보도 윗면. 타일 (du,dv) → Blender (x,y) = (-du, +dv)
#   (보도 월드 x = xmax − u, z = zmax − v. 2026-12-12 Roblox EditableMesh 로 잼: FBX -Z forward·Y up 은 Roblox X = −Blender x, Z = +Blender y
#    (처음 가정과 180° 반대) → do_export 에서 메시를 Z 축 180° 돌려 내보냄. 빌드·미리보기 좌표는 그대로)
#   → Roblox 에선 회전 없이(정방향) 판 가운데에 놓으면 그 판 사진과 딱 맞음. 임의 Y 회전 금지 (사진이 어긋남).
# 결과 exports/sidewalk/dmg/: SidewalkDamage_Kit5.fbx, kit5_mesh.json (조각마다 Roblox 지역 bbox 가운데 오프셋·크기·SA 종류),
#   prev5_eye.png · prev5_eye2.png · prev5_topview.png
import bpy, bmesh, json, math, sys, random
from mathutils import Vector, Matrix

OUT = "D:/god/exports/sidewalk/dmg/"
meta = json.load(open(OUT + "kit5_pieces.json"))
P, S, PAD = meta["P"], meta["S"], meta["pad_px"]
U, V, JW = meta["U"], meta["V"], meta["JW"]
SY0, SH = meta["side_y0"], meta["side_h"]
DEPTH = 0.30           # 상자 두께 (윗면 아래로; 보도 속에 묻힘)
DECAL_Z = 0.004
R = random.Random(20261216)


def to_b(du, dv, z=0.0):
    return Vector((-du, dv, z))


def uv_tile(u, v):         # 타일 (u,v) 스터드 → 아틀라스 UV
    return ((PAD + u * P) / S, 1 - (PAD + v * P) / S)


def uv_px(px, py):
    return (px / S, 1 - py / S)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def decal(name, d, uc, vc, z=DECAL_Z):
    """칸 d (x,y,w,h px, u0,v0 스터드) 그대로 판 데칼."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    u0, v0 = d["u0"], d["v0"]; u1, v1 = u0 + d["w"] / P, v0 + d["h"] / P
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    vs = [bm.verts.new(to_b(u - uc, v - vc, z)) for u, v in corners]
    f = bm.faces.new(vs)
    if f.normal.z < 0:
        f.normal_flip()
    for lp in f.loops:
        co = lp.vert.co
        u, v = -co.x + uc, co.y + vc
        lp[uvl].uv = uv_px(d["x"] + (u - u0) * P, d["y"] + (v - v0) * P)
    return new_obj(name, bm)


def prism(bm, uvl, poly, uc, vc, xf, side_row):
    """poly: 타일 (u,v) 다각형 (윗면 사진 = 그 자리 사진). xf: 판 가운데 기준 Blender 행렬 (기울임·밀림)."""
    top = [bm.verts.new(xf @ to_b(u - uc, v - vc, 0.0)) for u, v in poly]
    bot = [bm.verts.new(xf @ to_b(u - uc, v - vc, -DEPTH)) for u, v in poly]
    ft = bm.faces.new(top)
    if ft.normal.z < 0:
        ft.normal_flip()
    for lp in ft.loops:
        k = top.index(lp.vert); lp[uvl].uv = uv_tile(*poly[k])
    n = len(poly)
    run = 0.0
    for k in range(n):
        a, b = k, (k + 1) % n
        L = math.dist(poly[a], poly[b])
        f = bm.faces.new([top[a], bot[a], bot[b], top[b]])
        cen = sum((v.co for v in f.verts), Vector()) / 4
        mid = sum((v.co for v in ft.verts), Vector()) / n
        if (f.normal).dot(cen - mid) < 0:
            f.normal_flip()
        x0 = 1088 + (run % 6.0) * P; run += L + 0.3
        y0 = SY0 + side_row * SH
        for lp in f.loops:
            vt = lp.vert
            along = 0.0 if vt in (top[a], bot[a]) else L
            down = 0.0 if vt in (top[a], top[b]) else DEPTH
            lp[uvl].uv = uv_px(x0 + along * P, y0 + down * P * (SH / P) / 0.625)
    return top


def slab_rect(i, j, shrink):
    u0, u1, v0, v1 = U[i] + shrink, U[i + 1] - shrink, V[j] + shrink, V[j + 1] - shrink
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def clip(poly, a, b, c):
    """반평면 a*u + b*v <= c 로 자름 (Sutherland–Hodgman)."""
    out = []
    for k in range(len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0) != (fq < 0) and fp != fq:
            t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def lift(rec):
    i, j, prm = rec["i"], rec["j"], rec["prm"]
    uc, vc = (U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2
    poly = slab_rect(i, j, JW / 2 + 0.012)
    hw, hh = (U[i + 1] - U[i]) / 2, (V[j + 1] - V[j]) / 2
    if prm["mode"] == "tilt":
        # 한쪽 줄눈을 경첩으로 반대쪽이 rise 만큼 들림 (나무뿌리·서릿발) + 옆으로 살짝 비틀림
        e = prm["edge"]
        if e in ("+u", "-u"):
            L = 2 * hw; ang = math.atan2(prm["rise"], L)
            hinge = to_b(-hw if e == "+u" else hw, 0)          # 들리는 쪽 반대편 줄눈
            axis = Vector((0, 1, 0)); sgn = 1 if e == "+u" else -1
            # +u 쪽이 들리면 Blender -x 쪽이 올라감 (y 축 + 회전은 -x 를 올림)
            rot = Matrix.Rotation(sgn * ang, 4, axis)
        else:
            L = 2 * hh; ang = math.atan2(prm["rise"], L)
            hinge = to_b(0, hh if e == "-v" else -hh)
            axis = Vector((1, 0, 0)); sgn = 1 if e == "-v" else -1
            rot = Matrix.Rotation(-sgn * ang, 4, axis)
        roll = Matrix.Rotation(math.radians(R.uniform(-1.2, 1.2)), 4, Vector((1, 0, 0)) if e in ("+u", "-u") else Vector((0, 1, 0)))
        xf = Matrix.Translation(hinge) @ rot @ roll @ Matrix.Translation(-hinge)
    else:
        # 어긋남: 옆으로 밀리고 돌고, 한 모서리가 들림
        t = Matrix.Translation(to_b(prm["du"], prm["dv"], prm["rise"]))
        rz = Matrix.Rotation(math.radians(prm["rot"]), 4, "Z")
        tilt = Matrix.Rotation(math.radians(R.uniform(1.0, 2.2)), 4, Vector((1, 1, 0)).normalized())
        xf = t @ rz @ tilt
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    top = prism(bm, uvl, poly, uc, vc, xf, 0)
    zs = [v.co.z for v in top]
    print("LIFT", rec["name"], "top z %.3f..%.3f" % (min(zs), max(zs)))
    if min(zs) < DECAL_Z:        # 윗면 최저점 ≥ 0.006 (보도에 묻히지 않게)
        for v in bm.verts:
            v.co.z += DECAL_Z - min(zs) + 0.002
    ob = new_obj(rec["name"], bm)
    return ob


def broken(rec):
    i, j, prm = rec["i"], rec["j"], rec["prm"]
    uc, vc = (U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2
    base = slab_rect(i, j, JW / 2 + 0.008)
    cells = [[tuple(q) for q in poly] for poly in rec["polys"]]   # 빌드 스크립트가 흔들린 금으로 가른 조각
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    drop = rec["name"].endswith("_C")      # C: 작은 조각 하나 빠짐 (흙 보임)
    if drop:
        area = lambda p: abs(sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))) / 2
        cells.remove(min(cells, key=area))
    for poly in cells:
        cu = sum(p[0] for p in poly) / len(poly); cv = sum(p[1] for p in poly) / len(poly)
        c = to_b(cu - uc, cv - vc, 0)
        ax = Vector((R.uniform(-1, 1), R.uniform(-1, 1), 0)).normalized()
        rot = Matrix.Rotation(math.radians(R.uniform(1.0, 3.5)), 4, ax)
        xf = Matrix.Translation(c) @ rot @ Matrix.Translation(-c)
        # 윗면 최저점을 0.004~0.03 로
        mz = min((xf @ to_b(u - uc, v - vc, 0)).z for u, v in poly)
        xf = Matrix.Translation((0, 0, DECAL_Z + R.uniform(0.0, 0.03) - mz)) @ xf
        prism(bm, uvl, poly, uc, vc, xf, 1)
    return new_obj(rec["name"], bm)


def build():
    clear()
    obs = []
    for rec in meta["pieces"]:
        i, j = rec["i"], rec["j"]
        uc, vc = (U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2
        if rec["kind"] in ("C", "M"):
            o = decal(rec["name"], rec["decal"], uc, vc); o["sa"] = "T"; obs.append(o)
        else:
            sk = decal(rec["name"] + "_Skirt", rec["skirt"], uc, vc, 0.002); sk["sa"] = "T"; obs.append(sk)
            o = lift(rec) if rec["kind"] == "L" else broken(rec); o["sa"] = "O"; obs.append(o)
    return obs


def mesh_info(obs):
    info = {}
    for o in obs:
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2
        # Roblox 지역: X = -x, Y = z, Z = y (Roblox 에서 잼; 180° 돌린 뒤의 메시 기준)
        info[o.name] = {"off": [round(-cx, 4), round(cz, 4), round(cy, 4)],
                        "size": [round(max(xs) - min(xs), 4), round(max(zs) - min(zs), 4), round(max(ys) - min(ys), 4)],
                        "sa": o["sa"], "tris": sum(len(p.vertices) - 2 for p in o.data.polygons)}
    return info


def do_export():
    obs = build()
    for o in obs:                      # Roblox 가져오기 축 보정 (위 머리말)
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.data.update()
    plain = bpy.data.materials.new("SW5_Plain")
    for o in obs:
        o.data.materials.append(plain); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "SidewalkDamage_Kit5.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    info = mesh_info(obs)
    json.dump(info, open(OUT + "kit5_mesh.json", "w"), indent=1)
    print("EXP", len(obs), "tris", sum(v["tris"] for v in info.values()))


def atlas_mat(name, blend):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(OUT + n, check_existing=True); t.image.colorspace_settings.name = cs
        return t
    c = img("SWDmg_Color.png", "sRGB"); nr = img("SWDmg_Normal.png", "Non-Color"); r = img("SWDmg_Roughness.png", "Non-Color")
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    if blend:
        nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    return m


def ground_mat():
    m = bpy.data.materials.new("SW"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")          # 월드 X = -u, Y = v → 그림 (u, 1-v)/10
    mp.inputs["Scale"].default_value = (-0.1, -0.1, 1); mp.inputs["Location"].default_value = (0, 1, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load("D:/god/exports/sidewalk/" + n); t.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    c = img("SW_Color.png", "sRGB"); nr = img("SW_Normal.png", "Non-Color"); r = img("SW_Roughness.png", "Non-Color")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    nt.links.new(c.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (0.855, 0.807, 0.716, 1)   # (238,232,220) 선형
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    return m


def do_prev():
    obs = build()
    mo, mt = atlas_mat("SW5_O", False), atlas_mat("SW5_T", True)
    sc = bpy.context.scene
    for o in obs:
        rec = next(r for r in meta["pieces"] if o.name.startswith(r["name"]))
        uc, vc = (U[rec["i"]] + U[rec["i"] + 1]) / 2, (V[rec["j"]] + V[rec["j"] + 1]) / 2
        o.location = to_b(uc, vc)          # 원점(판 가운데)을 타일 자리로
        o.data.materials.append(mo if o["sa"] == "O" else mt)
    me = bpy.data.meshes.new("G"); me.from_pydata([(-20, -10, 0), (10, -10, 0), (10, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("G", me); sc.collection.objects.link(g); g.data.materials.append(ground_mat())
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(35))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    cam = bpy.data.cameras.new("C"); cam.lens = 30; co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    for nm, loc, rot in [("prev5_eye.png", (-5, -4.5, 4.6), (62, 0, 0)), ("prev5_eye2.png", (-13.5, 5, 3.2), (70, 0, -110)), ("prev5_topview.png", (-5, 5, 14), (0, 0, 0))]:
        co.location = loc; co.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True); print("PREV", nm)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "export"):
        do_export()
    if a[0] in ("all", "prev"):
        do_prev()
