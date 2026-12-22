# 추돌 더미 둘레에 흩어질 조각 (바퀴·범퍼·보닛·문짝) + 모든 폐차의 원점 자리 표·물리용 볼록 모양 점 (2026-12-22)
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/wreck_bits_build.py -- <결과 json>
import bpy, sys, os, json
_a = sys.argv; sys.argv = _a[:_a.index("--") + 1] + ["none"] if "--" in _a else _a
exec(open(r"D:\god\scripts\wreck_smash_build.py", encoding="utf-8").read().split('if __name__ == "__main__":')[0])
OUTJ = _a[_a.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=OUT)
info = {}
for col in bpy.data.collections:
    if not col.name.startswith("Wreck_") or col.name.count("_") != 2:
        continue
    t, st = col.name.split("_")[1:]
    if t not in ("Sedan", "Hatch", "Pickup", "Van"):
        continue
    V = [v.co.copy() for o in col.objects if o.type == "MESH" for v in o.data.vertices]
    bd = [o for o in col.objects if o.name.endswith("_Body")][0]
    B = [v.co.copy() for v in bd.data.vertices]
    lo = [min(v[i] for v in B) for i in range(3)]; hi = [max(v[i] for v in B) for i in range(3)]
    # 볼록 모양 3개: 앞 아래 · 뒤 아래 · 객실 (몸통+바퀴 점, 옆 거울은 뺌)
    S = Spec(t); belt = S.fT((S.G["xA"] + S.G["xC"]) / 2); W = S.fW(0) + 0.75
    P = [v for o in col.objects if o.type == "MESH" and ("Body" in o.name or "Wheel" in o.name) for v in (q.co for q in o.data.vertices) if abs(v.y) < W + 1.4]
    cab0, cab1 = S.G["xc"], S.G["xa"]
    low = [v for v in P if v.z <= belt + 0.05 or v.x > cab1 or v.x < cab0]
    parts = [[v for v in low if v.x >= -0.5], [v for v in low if v.x <= 0.5], [v for v in P if v.z >= belt - 0.4 and cab0 - 0.6 <= v.x <= cab1 + 0.6]]
    hulls = []
    for pts in parts:
        bm = bmesh.new()
        for v in pts:
            bm.verts.new(v)
        r = bmesh.ops.convex_hull(bm, input=bm.verts)
        keep = {e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)}
        hv = [v.co.copy() for v in bm.verts if v.link_faces]
        bm.free()
        # 점이 많으면 방향 60개로 줄임
        dirs = [Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) for b in (-1.4, -0.9, -0.45, 0, 0.45, 0.9, 1.4) for a in [k * math.pi / 6 for k in range(12)]]
        sel = {max(range(len(hv)), key=lambda i: hv[i].dot(d)) for d in dirs}
        hulls.append([[round(c, 2) for c in hv[i]] for i in sorted(sel)])
    info["Wreck_%s_%s" % (t, st)] = {"body": [round((a + b) / 2, 4) for a, b in zip(lo, hi)], "hulls": hulls}
json.dump(info, open(OUTJ, "w"))
print("INFO", len(info), sorted(info))

col = bpy.data.collections.new("Wreck_Bits"); bpy.context.scene.collection.children.link(col)
def panel(name, src, test, xform, thick=0.16):
    bm = bmesh.new(); bm.from_mesh(src); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not test(f)], context="FACES")
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    vs = [v.co for v in me.vertices]; c = sum(vs, Vector()) / len(vs)
    for v in me.vertices:
        v.co = xform(v.co - c)
    md = ob.modifiers.new("s", "SOLIDIFY"); md.thickness = thick; md.offset = 0
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me2; me2.name = name
    z = min(v.co.z for v in me2.vertices)
    for v in me2.vertices:
        v.co.z -= z
    smooth(ob, 38)
    return ob
def warp(p, a=0.5, s=0.16):
    n = MN.noise_vector(p * s + Vector((3, 1, 7))); return p + Vector((0.2 * n.x, 0.2 * n.y, a * n.z))
S = Spec("Sedan"); b = bpy.data.meshes["WKB_Sedan_Body"]
hood = panel("Bit_Hood_Body", b, lambda f: 5.4 < f.calc_center_median().x < 12.2 and abs(f.calc_center_median().y) < 4.35 and f.normal.z > 0.75 and f.calc_center_median().z > 4,
             lambda p: warp(Vector((p.x, p.y, p.z * 0.6 + 0.055 * p.x * p.x * (1 if p.x > 0 else 0.4))), 1.1))
S = Spec("Van"); b = bpy.data.meshes["WKB_Van_Body"]
door = panel("Bit_Door_Body", b, lambda f: 1.95 < f.calc_center_median().x < 7.3 and f.calc_center_median().y > 3.6 and f.normal.y > 0.35 and f.calc_center_median().z > 1.9,
             lambda p: warp(Vector((p.x, p.z, -p.y * 0.55)), 0.7))
KW = Kit("Bit_Wheel"); wheel(KW, 0, 0.001, 0, 1.85, 1.45)
for o in KW.finish(col):
    o.data.transform(Matrix.Rotation(math.radians(-90), 4, "X")); smooth(o, 30)
zs = min(v.co.z for o in col.objects if o.name.startswith("Bit_Wheel") for v in o.data.vertices)
for o in col.objects:
    if o.name.startswith("Bit_Wheel"):
        for v in o.data.vertices:
            v.co.z -= zs
bm = bmesh.new(); n = 14; prof = [(-.38, .55), (.12, .6), (.42, .35), (.45, -.3), (.1, -.55), (-.1, -.5), (.18, -.25), (.16, .2), (-.38, .38)]
rings = []
for i in range(n + 1):
    y = -5.2 + 10.4 * i / n; e = abs(y) / 5.2
    bend = 0.9 * max(0, 1 - abs(y - 1.4) / 1.8); nz = MN.noise(Vector((y * 0.4, 2, 5)))
    rings.append([bm.verts.new((px - 1.7 * max(0, e - 0.72) / 0.28 * 1.0 - bend * 1.5, y, pz + 0.25 * nz + 0.02 * y)) for px, pz in prof])
for a, c in zip(rings, rings[1:]):
    for k in range(len(prof)):
        bm.faces.new((a[k], a[(k + 1) % len(prof)], c[(k + 1) % len(prof)], c[k]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Bit_Bumper_Trim"); bm.to_mesh(me); bm.free(); me.transform(Matrix.Rotation(math.radians(82), 4, "Y"))
z = min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0, 0, -z))); bo = bpy.data.objects.new("Bit_Bumper_Trim", me); col.objects.link(bo); smooth(bo, 40)
for i, pre in enumerate(("Bit_Hood", "Bit_Door", "Bit_Wheel", "Bit_Bumper")):
    obs = [o for o in col.objects if o.name.startswith(pre)]
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(prev_mat(o.name.split("_")[-1])); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=r"D:\god\exports\wreck\Wreck_%s.fbx" % pre, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=False, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False)
    V = [v.co for o in obs for v in o.data.vertices]
    print("BIT", pre, sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons), [round(max(v[i] for v in V) - min(v[i] for v in V), 1) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=r"D:\god\exports\wreck\wreck_bits.blend")
