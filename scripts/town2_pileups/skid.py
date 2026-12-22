# 타이어 급정거 자국: 텍스처(투명) + 휜 띠 메시 2종. python skid.py tex → exports/textures/skid/Skid_*.png / blender -b --python skid.py -- mesh → exports/wreck/Wreck_Bit_Skid*.fbx
import sys, os, math
if "tex" in sys.argv:
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(5); W, H = 2048, 512
    def nz(sx, sy, s):
        g = np.random.default_rng(s).random((max(2, H // sy), max(2, W // sx))).astype("f4"); return np.asarray(Image.fromarray((g * 255).astype("u1")).resize((W, H), Image.BICUBIC), "f4") / 255
    x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]; a = np.zeros((H, W), "f4")
    for cy, st, w in ((0.078, 0.06, 0.062), (0.922, 0.0, 0.066)):
        wob = 0.006 * np.sin(x * 9 + cy * 7); d = np.abs(y - cy - wob) / w
        edge = np.clip((1 - d) * 5, 0, 1); rib = 0.72 + 0.28 * np.cos(d * math.pi * 2.0) ** 2      # 양 어깨가 더 진함
        grow = np.clip((x - st) / 0.30, 0, 1) ** 1.3 * np.clip((1.0 - x) / 0.025, 0, 1)
        a = np.maximum(a, edge * rib * grow)
    skip = 0.55 + 0.45 * np.clip((nz(90, 512, 1) - 0.28) * 3.2, 0, 1); grit = np.clip(nz(5, 4, 2) * 1.5 - 0.12, 0, 1); streak = 0.6 + 0.4 * nz(160, 3, 3); worn = np.clip(nz(60, 40, 4) * 2.2 - 0.35, 0.15, 1)
    a = np.clip(a * skip * grit * streak * worn * 1.25, 0, 0.86); g = 17 + 9 * nz(12, 9, 6)
    os.makedirs("exports/textures/skid", exist_ok=True); Image.fromarray(np.dstack([g, g * .97, g * .95, a * 255]).astype("u1"), "RGBA").save("exports/textures/skid/Skid_Color.png"); print("TEX", a.mean(), a.max())
else:
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for nm, k in (("A", 0.0005), ("B", 0.0085)):
        n = 14; L = 46; w = 5.0; V, U, F = [], [], []
        for i in range(n + 1):
            s = L * i / n; ang = k * s * s / 2 * 0.25 if nm == "A" else k * s * 1.6
            if i == 0: px = py = 0.0; pa = 0.0
            else: px += (L / n) * math.cos((ang + pa) / 2); py += (L / n) * math.sin((ang + pa) / 2); pa = ang
            for sg, v in ((-1, 0), (1, 1)): V.append((px - sg * w * math.sin(ang), py + sg * w * math.cos(ang), 0)); U.append((i / n, v))
        for i in range(n): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        me = bpy.data.meshes.new("Skid_" + nm); me.from_pydata(V, [], F); uv = me.uv_layers.new(name="UVMap")
        for lp in me.loops: uv.data[lp.index].uv = U[lp.vertex_index]
        ex, ey, _ = V[-1]; ea = pa                             # 끝(차가 멈춘 곳)을 원점으로, 끝 방향 = +X
        from mathutils import Matrix
        me.transform(Matrix.Rotation(-ea, 4, "Z") @ Matrix.Translation((-(V[-1][0] + V[-2][0]) / 2, -(V[-1][1] + V[-2][1]) / 2, 0)))
        ob = bpy.data.objects.new("Skid_" + nm, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(bpy.data.materials.new("Skid"))
        for o in bpy.context.scene.objects: o.select_set(o == ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=r"D:\god\exports\wreck\Wreck_Bit_Skid%s.fbx" % nm, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", use_triangles=True, add_leaf_bones=False, bake_anim=False)
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; print("MESH", nm, round(min(xs), 2), round(max(xs), 2), round(min(ys), 2), round(max(ys), 2))
