# 작업복 그림을 게임 몸(AnimRig 메시)에 실제 옷 틀 표대로 입혀 앞·옆·뒤를 그린다. Studio 없이 확인용 (2026-12-26)
#   blender -b --factory-startup --python-exit-code 1 --python scripts/avatar/workwear_preview.py -- <나갈 png> [샘플]
# 틀 → 부위 그림 표 = Studio 설치 폴더 content/avatar/compositing/R15Composit*Base.mesh (읽기만)
import bpy, sys, os, glob, math, struct, json
import numpy as np
from mathutils import Matrix
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "thumbnail"))
from thumb_lib import Store, cf, R2B
arg = sys.argv[sys.argv.index("--") + 1:]
out, spp = arg[0], int(arg[1]) if len(arg) > 1 else 16
bpy.ops.wm.read_factory_settings(use_empty=True)
COMP = max(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions\*\content\avatar\compositing")), key=os.path.getmtime)
K = 4                                    # 부위 그림 배율


def comp_mesh(name):
    b = open(os.path.join(COMP, name), "rb").read()
    r = b.split(b"\n", 1)[1]
    hs, vs, fs, nv, nf = struct.unpack("<HBBII", r[:12])
    v = np.array([struct.unpack_from("<8f", r, hs + i * vs) for i in range(nv)])
    return v[:, :2], v[:, 6:8], np.frombuffer(r, "<u4", nf * 3, hs + nv * vs).reshape(-1, 3)


def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1]


def composite(mesh, size, src):
    """틀 그림 → 부위 그림 (삼각형마다 옮김)."""
    V, U, F = comp_mesh(mesh); W, H = size
    o = np.zeros((H * K, W * K, 4), np.float32); h, w = src.shape[:2]
    for t in F:
        p = np.c_[V[t, 0], H - V[t, 1]] * K; u = U[t]
        lo = np.maximum(np.floor(p.min(0) - .5).astype(int), 0); hi = np.minimum(np.ceil(p.max(0) + .5).astype(int), [W * K, H * K])
        if (hi <= lo).any(): continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        M = np.array([p[1] - p[0], p[2] - p[0]]).T
        if abs(np.linalg.det(M)) < 1e-6: continue
        s = np.linalg.inv(M) @ np.stack([x.ravel() - p[0, 0], y.ravel() - p[0, 1]])
        ok = (s[0] > -.01) & (s[1] > -.01) & (s.sum(0) < 1.01)
        q = u[0] + s[0][:, None] * (u[1] - u[0]) + s[1][:, None] * (u[2] - u[0])
        ix = np.clip((q[:, 0] * w).astype(int), 0, w - 1); iy = np.clip((q[:, 1] * h).astype(int), 0, h - 1)
        o[y.ravel().astype(int)[ok], x.ravel().astype(int)[ok]] = src[iy, ix][ok]
    im = bpy.data.images.new(mesh + str(len(bpy.data.images)), W * K, H * K)
    im.pixels.foreach_set(o[::-1].ravel()); im.pack()
    return im


E = os.path.join(ROOT, "exports", "avatar")
SH, PA = load(os.path.join(E, "Workwear_Shirt.png")), load(os.path.join(E, "Workwear_Pants.png"))
tex = {"Torso": composite("R15CompositTorsoBase.mesh", (388, 272), SH)}
for s in ("Left", "Right"):
    tex[s + "Arm"] = composite("R15Composit%sArmBase.mesh" % s, (264, 284), SH)
    tex[s + "Leg"] = composite("R15Composit%sArmBase.mesh" % s, (264, 284), PA)
part = lambda n: "Torso" if "Torso" in n else ("Left" if n[0] == "L" else "Right") + ("Arm" if "Arm" in n or "Hand" in n else "Leg")
mat = {}
for k, im in tex.items():
    m = bpy.data.materials.new(k); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im
    m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .85; mat[k] = m
skin = bpy.data.materials.new("skin"); skin.use_nodes = True
next(n for n in skin.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.48, .25, .14, 1)
S = Store("man.json", "geo.bin")
rot = lambda ax, d: Matrix.Rotation(math.radians(d), 4, ax)
for i, turn in enumerate((-28, 62, 152)):
    base = Matrix.Translation((i * 4.6, 0, 3.1924)) @ rot("Z", turn)
    for p in S.j["parts"]:
        if p["k"] != "rig" or p["p"] != "AnimRig" or "mi" not in p: continue
        n = p["n"]; me = S.mesh(p)
        if me is None:                                 # 머리는 메시 자료가 없음 → 둥근 통
            import bmesh
            me = bpy.data.meshes.new(n); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=.58, radius2=.58, depth=1.18)
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4], offset=.2, segments=6, affect="EDGES"); bm.to_mesh(me); bm.free(); me.shade_smooth()
        o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(skin if n == "Head" else mat[part(n)])
        g = R2B @ cf(p["c"]) @ R2B.inverted()
        if "Arm" in n or "Hand" in n:                  # 팔을 조금 벌려 옆구리와 안쪽도 보이게
            sg = 1 if n[0] == "R" else -1
            pv = Matrix.Translation((sg * .97, 0, .85)); g = pv @ rot("Y", -sg * 16) @ pv.inverted() @ g
            if "Upper" not in n:
                pv = Matrix.Translation((sg * 1.33, 0, .06)); g = pv @ rot("X", 24) @ pv.inverted() @ g
        if n[-3:] == "Leg" or n[-4:] == "Foot":
            sg = 1 if n[0] == "R" else -1
            pv = Matrix.Translation((sg * .5, 0, -1.0)); g = pv @ rot("X", 9 * sg) @ pv.inverted() @ g
        o.matrix_world = base @ g
fl = bpy.data.meshes.new("fl"); fl.from_pydata([(-20, -20, 0), (30, -20, 0), (30, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
bpy.context.collection.objects.link(bpy.data.objects.new("fl", fl))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.55, .60, .68, 1)
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.0; sun.angle = .1; so = bpy.data.objects.new("s", sun); so.rotation_euler = (math.radians(48), 0, math.radians(215)); bpy.context.collection.objects.link(so)
c = bpy.data.cameras.new("c"); c.lens = 85; co = bpy.data.objects.new("c", c); co.location = (4.6, 34, 4.4); co.rotation_euler = (math.radians(87.2), 0, math.pi); bpy.context.collection.objects.link(co)
sc = bpy.context.scene; sc.camera = co; sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1700, 760; sc.view_settings.view_transform = "Standard"; sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("ok", out)
