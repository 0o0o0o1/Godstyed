# Blender: 높이 지도 → 3D 돌 + 금테 + 수정 → Cycles.  blender -b --factory-startup --python stone_render.py -- <작업 폴더> <크기> <샘플>
import bpy, bmesh, sys, json, math, random, os
import numpy as np
from mathutils import Vector, Matrix
D, SIZE, SPP = sys.argv[sys.argv.index('--') + 1:][:3]; SIZE, SPP = int(SIZE), int(SPP); M = json.load(open(D + '/meta.json')); EXT = M['ext']; N = M['n']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
h = np.load(D + '/h.npy'); ins = np.load(D + '/ins.npy'); step = 2 if SIZE < 700 else 1
ys, xs = np.arange(0, N, step), np.arange(0, N, step); H = h[np.ix_(ys, xs)]; I = ins[np.ix_(ys, xs)]; ny, nx = H.shape
P = np.stack(np.broadcast_arrays(((xs + .5) / N * 2 - 1)[None] * EXT, (1 - (ys + .5) / N * 2)[:, None] * EXT, H), -1).reshape(-1, 3)
idx = np.arange(ny * nx).reshape(ny, nx); keep = I[:-1, :-1] | I[1:, :-1] | I[:-1, 1:] | I[1:, 1:]
q = np.stack([idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:], idx[:-1, :-1]], -1)[keep]; used, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4)
me = bpy.data.meshes.new('Stone'); me.from_pydata(P[used].tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); uv = me.uv_layers.new(name='UV'); L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L); U = P[used][L][:, :2] / EXT / 2 + .5; uv.data.foreach_set('uv', U.ravel().astype('f'))
st = bpy.data.objects.new('Stone', me); sc.collection.objects.link(st)


def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def tex(nt, f, cs):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(D + '/' + f); t.image.colorspace_settings.name = cs; return t
m, nt, b = mat('Stone'); a = tex(nt, 'alb.png', 'sRGB'); nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = M['rough']; b.inputs['Specular IOR Level'].default_value = .42
me.materials.append(m)

# ── 오래된 금테: 외곽을 따라가는 두들긴 납작 막대 + 각진 끝 ──
g, nt, b = mat('Gold'); b.inputs['Metallic'].default_value = .25; b.inputs['Roughness'].default_value = .5; b.inputs['Base Color'].default_value = (.60, .44, .17, 1)
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .03; n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 22; n2.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
def hz(x, y):
    i, j = int((1 - y / EXT) / 2 * N), int((x / EXT + 1) / 2 * N); w = h[max(0, i - 6):i + 7, max(0, j - 6):j + 7]; return float(w.max())
random.seed(5)
def edge(p):                                        # 바깥 점을 돌 가장자리 바로 안쪽으로
    p = Vector(p); d = -p.normalized()
    for k in range(200):
        i, j = int((1 - p.y / EXT) / 2 * N), int((p.x / EXT + 1) / 2 * N)
        if 0 <= i < N and 0 <= j < N and ins[i, j]: break
        p += d * .004
    return p + d * .012
for path in M['gold']:
    P2 = [edge(p) for p in path]; Z = []
    for i, p in enumerate(P2):
        zz = []
        for q2 in P2[max(0, i - 1):i + 2]:
            for t in range(0, 6): w = p.lerp(q2, t / 10); w = w - w.normalized() * .02; zz.append(hz(*w))
        Z.append(min(max(np.median(zz), M['T'] * .5), M['T'] * .86))
    bm = bmesh.new(); W, HH = .031, .026
    for i in range(len(P2) - 1):                     # 막대 하나 = 살짝 삐뚤고 두들긴 세모꼴 기둥
        p, q2 = Vector((*P2[i], Z[i])), Vector((*P2[i + 1], Z[i + 1])); t = (q2 - p).normalized(); p = p - t * .012; q2 = q2 + t * .012; nn = Vector((-t.y, t.x, 0)).normalized(); up = t.cross(nn); up = up if up.z > 0 else -up; n = max(3, int((q2 - p).length / .055)); rings = []
        for k in range(n + 1):
            c0 = p.lerp(q2, k / n) + nn * random.uniform(-.004, .004); j = [random.uniform(.86, 1.12) for _ in range(5)]; rings.append([bm.verts.new(c0 + nn * u * W * jj + up * v * HH * jj) for (u, v), jj in zip(((-1, -3), (-1, .1), (-.05, 1.1), (1, .1), (1, -3)), j)])
        for A, B in zip(rings, rings[1:]):
            for k in range(5): bm.faces.new((A[k], B[k], B[(k + 1) % 5], A[(k + 1) % 5]))
        bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    for i in (0, -1): n0 = len(bm.verts); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.047); bm.verts.ensure_lookup_table(); bmesh.ops.translate(bm, verts=[bm.verts[k] for k in range(n0, len(bm.verts))], vec=(*P2[i], Z[i] + .012))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); gm = bpy.data.meshes.new('Gold'); bm.to_mesh(gm); bm.free(); gm.materials.append(g); o = bpy.data.objects.new('Gold', gm); sc.collection.objects.link(o); md = o.modifiers.new('B', 'BEVEL'); md.width = .003; md.segments = 1; md.limit_method = 'ANGLE'; md.angle_limit = .7

# ── 카메라·빛 ──
tg = Vector((0, 0, M['T'] * .45)); cam = bpy.data.cameras.new('C'); cam.type = 'ORTHO'; cam.ortho_scale = M['view']; co = bpy.data.objects.new('C', cam); co.location = tg + Vector((1.75, .35, 6)); fw = (tg - co.location).normalized(); rt = fw.cross(Vector((0, 1, 0))).normalized(); up = rt.cross(fw); co.rotation_euler = Matrix((rt, up, -fw)).transposed().to_euler(); sc.collection.objects.link(co); sc.camera = co; json.dump(dict(rt=list(rt), up=list(up), loc=list(co.location)), open(D + '/cam.json', 'w'))
def sun(d, e, c, ang=6): l = bpy.data.lights.new('S', 'SUN'); l.energy = e; l.color = c; l.angle = math.radians(ang); o = bpy.data.objects.new('S', l); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
sun((-.75, 1.0, .85), 3.6, (1, .98, .95)); sun((.9, -.2, .8), .7, (.8, .86, 1), 30)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .23, .30, 1); bg.inputs[1].default_value = .8
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_denoising = False; cy.max_bounces = 5; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; sc.render.use_persistent_data = True
sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
try: sc.view_settings.look = 'None'
except TypeError: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = D + '/render.png'; bpy.ops.render.render(write_still=True); 
# 둘째 그림: 금테 자리만 (파랑)
for k, z in ((m, 0), (g, 1)): nt = k.node_tree; em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0, 0, z, 1); nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; cy.samples = 10; sc.render.filepath = D + '/mask.png'; bpy.ops.render.render(write_still=True); print('RENDER OK')
