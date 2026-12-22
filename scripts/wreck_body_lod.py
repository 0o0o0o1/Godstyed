# Town2 최적화 2단계: 폐차 차체(Body) 12종 삼각형 줄이기 — 보이는 모양 그대로 (2026-12-22)
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/wreck_body_lod.py
#   입력: exports/wreck/wreck_kit.blend (컬렉션 Wreck_<종>_<상태> 안 *_Body)
#   출력: exports/wreck/lod/WreckLod_<종>_<상태>.fbx (오브젝트 이름은 원래 Body 이름 그대로) — upload_models.py 로 올림
# 방법: 거의 평평한 곳의 잘게 쪼개진 면만 합침 (bmesh dissolve_limit, UV·이음매·날카로운 모서리·재질 경계 유지).
#   각도는 2° → 1.5° → 1° 중 표면 어긋남(원래 꼭짓점 ↔ 새 표면)이 MAXDEV 이하인 가장 큰 것.
#   꼭짓점은 옮기지 않고, 테두리 상자를 정하는 맨 끝 꼭짓점은 합치지 않음 → Studio 크기·가운데 그대로.
#   법선은 원래 모서리 값을 면 모서리 속성(src_nrm)에 담아 합친 뒤에도 그대로 씀.
#   (DataTransfer 최근접 방식은 각진 모서리에서 약 15% 가 옆 면 법선을 잡아 명암이 달라짐 → 쓰지 않음)
#   아랫면·바퀴집은 지우지 않음 (뒤집힌 폐차에서 보임).
import bpy, bmesh, math, os
from mathutils.bvhtree import BVHTree

BLEND = r"D:\god\exports\wreck\wreck_kit.blend"
OUT = r"D:\god\exports\wreck\lod"
MAXDEV = 0.05
ANGLES = (2.0, 1.5, 1.0)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
res = []
for typ in ("Sedan", "Hatch", "Pickup", "Van"):
    for st in ("Rust", "Crash", "Burnt"):
        col = bpy.data.collections.get("Wreck_%s_%s" % (typ, st))
        src = [o for o in col.objects if o.type == "MESH" and o.name.endswith("_Body")][0]
        # 모디파이어까지 적용한 원래 모양
        dg = bpy.context.evaluated_depsgraph_get()
        me0 = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
        bm0 = bmesh.new(); bm0.from_mesh(me0)
        nl = bm0.loops.layers.float_vector.new("src_nrm")
        cn = [tuple(c.vector) for c in me0.corner_normals]
        for f in bm0.faces:
            for l in f.loops:
                l[nl] = cn[l.index]
        cos = [v.co for v in bm0.verts]
        lo = [min(c[i] for c in cos) for i in range(3)]; hi = [max(c[i] for c in cos) for i in range(3)]
        def edge_vert(v):
            return any(v.co[i] < lo[i] + 1e-4 or v.co[i] > hi[i] - 1e-4 for i in range(3))
        t0 = bmesh.new(); t0.from_mesh(me0); bmesh.ops.triangulate(t0, faces=t0.faces)
        tris0 = len(t0.faces); t0.free()
        pick = None
        for ang in ANGLES:
            bm = bm0.copy()
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ang),
                                     verts=[v for v in bm.verts if not edge_vert(v)],
                                     edges=[e for e in bm.edges if not any(edge_vert(v) for v in e.verts)],
                                     delimit={"UV", "SEAM", "SHARP", "MATERIAL", "NORMAL"})
            bmesh.ops.triangulate(bm, faces=bm.faces)
            nb = BVHTree.FromBMesh(bm)
            dev = max((nb.find_nearest(v.co)[3] or 0) for v in bm0.verts)
            if dev <= MAXDEV:
                pick = (ang, bm, dev); break
            bm.free()
        if not pick:
            res.append("%s_%s 줄이지 않음" % (typ, st)); continue
        ang, bm, dev = pick
        me1 = bpy.data.meshes.new(src.data.name + "_lod")
        bm.to_mesh(me1); bm.free()
        for p in me1.polygons:
            p.use_smooth = True
        nrm = [tuple(d.vector) for d in me1.attributes["src_nrm"].data]
        me1.attributes.remove(me1.attributes["src_nrm"])
        me1.normals_split_custom_set(nrm)
        for m in me0.materials:
            me1.materials.append(m)
        name = src.name
        src.name = name + "_orig"
        ob = bpy.data.objects.new(name, me1)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = src.matrix_world
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True); bpy.context.view_layer.objects.active = ob
        path = os.path.join(OUT, "WreckLod_%s_%s.fbx" % (typ, st))
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                                 use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False,
                                 bake_anim=False, path_mode="AUTO", embed_textures=False)
        tris1 = sum(len(p.vertices) - 2 for p in me1.polygons)
        res.append("%s_%s %s: %d → %d (%.0f%%) %.1f° dev%.3f" % (typ, st, name, tris0, tris1, 100 * tris1 / tris0, ang, dev))
        bpy.data.objects.remove(ob)
        src.name = name
        bm0.free()
print("\n".join("LOD " + r for r in res))
