# 서리 나비 3D 견본 렌더 (휘어진 날개 네 장 + 몸통, 날갯짓 한 번 16장).
#   blender -b --factory-startup --python-exit-code 1 -P butterfly_render.py -- <a|b|c|0> flap|swarm [시작 끝]   → exports/rapier_fx/r_<종류>_<무엇>_<장>.png   (0 = 지금 게임의 납작한 나비, swarm 만)
import bpy, sys, os, math, random
from mathutils import Vector as V, Matrix, Quaternion
A = sys.argv[sys.argv.index('--') + 1:]; KIND, MODE = A[0], A[1]; F0, F1 = (int(A[2]), int(A[3])) if len(A) > 3 else (0, 16)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'exports'); OUT = os.path.join(D, 'rapier_fx'); PI = math.pi
sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; sc.cycles.transparent_max_bounces = 48; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
sc.world = bpy.data.worlds.new('w')


def mat(name, img=None, c=(1, 1, 1), lo=.85, hi=1.55 if KIND in 'bc' else 1.9, cell=None):      # 스스로 빛나는 색 × (빛 방향에 따른 밝기) + 비스듬히 볼 때 번쩍임
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); n = lambda t, **k: [x := T.nodes.new(t), [setattr(x, a, b) for a, b in k.items()]][0]; L = T.links.new
    out, em, tr, mx = n('ShaderNodeOutputMaterial'), n('ShaderNodeEmission'), n('ShaderNodeBsdfTransparent'), n('ShaderNodeMixShader'); geo = n('ShaderNodeNewGeometry'); dot = n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); dot.inputs[1].default_value = V((-.35, -.45, .82)).normalized(); L(geo.outputs['Normal'], dot.inputs[0])
    ab = n('ShaderNodeMath', operation='ABSOLUTE'); L(dot.outputs['Value'], ab.inputs[0]); mr = n('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi; pw = n('ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 1.6; L(ab.outputs[0], pw.inputs[0]); L(pw.outputs[0], mr.inputs['Value']); L(mr.outputs['Result'], em.inputs['Strength'])
    if img:
        i = n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP'); i.image = bpy.data.images.load(img, check_existing=True); L(i.outputs['Color'], em.inputs['Color']); L(i.outputs['Alpha'], mx.inputs[0])
        if cell is not None: tc, mp = n('ShaderNodeTexCoord'), n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.25, .25, 1); mp.inputs['Location'].default_value = ((cell % 4) * .25, (3 - cell // 4) * .25, 0); L(tc.outputs['UV'], mp.inputs[0]); L(mp.outputs[0], i.inputs[0])
    else: em.inputs['Color'].default_value = (*c, 1); mx.inputs[0].default_value = 1
    L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); return m
def mesh(name, P, F, m, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]
    if uv: l = me.uv_layers.new(); [setattr(l.data[k], 'uv', uv[v.vertex_index]) for k, v in enumerate(me.loops)]
    return me


if KIND != '0':
    WM = {p: mat('wing_' + p, os.path.join(OUT, f'wing_{KIND}_{p}.png')) for p in ('fore', 'hind')}
    BM = mat('body', c={'a': (.012, .016, .03), 'b': (.36, .66, .95), 'c': (.30, .70, 1.)}[KIND], lo=.5, hi={'a': 5, 'b': 1.6, 'c': 1.8}[KIND]); GM = mat('gem', c={'a': (.25, .75, 1.), 'b': (.85, .97, 1.), 'c': (.8, .97, 1.)}[KIND], lo=1., hi=1.4)
G, ORG = 14, {'fore': (-20, -300), 'hind': (-20, -90)}
def ang(ph):                                                        # 날갯짓: 빠르게 내려치고 천천히 올림 (도, 위 +)
    ph %= 1.; u = ph / .42 if ph < .42 else (ph - .42) / .58; e = .5 - .5 * math.cos(PI * u); return 74 - 96 * e if ph < .42 else -22 + 96 * e
def wing(part, side, ph):                                           # 끝이 늦게 따라오며 휘는 날개
    ox, oy = ORG[part]; P, UV, F = [], [], []; amp = {'fore': 1., 'hind': .82}[part]; lag = {'fore': .0, 'hind': .06}[part]
    for i in range(G + 1):
        for j in range(G + 1):
            u, v = i / G, j / G; x, y = (ox + 320 * u) / 100, -(oy + 320 * v) / 100; r = max(0, x) / 2.9; t = math.radians(ang(ph - lag - .10 * r ** 1.5) * amp + (-6 if part == 'hind' else 0)); tw = .10 * r * math.sin(2 * PI * (ph - lag - .1)) * (y - .6)      # tw = 앞뒤 비틀림
            z = .16 * r * (1 - r) + tw; P.append((side * (x * math.cos(t) - z * math.sin(t)), y * .97, x * math.sin(t) + z * math.cos(t) - (.015 if part == 'hind' else 0))); UV.append((u, 1 - v))
    for i in range(G):
        for j in range(G): k = i * (G + 1) + j; F.append((k, k + 1, k + G + 2, k + G + 1))
    return mesh(part, P, F, WM[part], UV)
def lathe(L, m, n=8, off=(0, 0, 0)):                                # 앞뒤(Y)로 긴 몸통: [(y, 반지름)]
    P = [(r * math.cos(2 * PI * k / n) + off[0], y + off[1], r * 1.1 * math.sin(2 * PI * k / n) + off[2]) for y, r in L for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(L) - 1) for k in range(n)]; return mesh('b', P, F, m)
def feeler(s):                                                      # 더듬이
    Q = [V((s * (.03 + .30 * t ** 1.3), .52 + .62 * t - .10 * t * t, .04 + .16 * math.sin(PI * .6 * t))) for t in [k / 8 for k in range(9)]]; P, F = [], []
    for k, q in enumerate(Q): r = .010 * (1 - .6 * k / 8) + (.012 if k == 8 else 0); P += [q + V((r, 0, 0)), q + V((-r * .5, 0, r * .87)), q + V((-r * .5, 0, -r * .87))]
    for k in range(8): F += [(k * 3 + a, k * 3 + (a + 1) % 3, k * 3 + 3 + (a + 1) % 3, k * 3 + 3 + a) for a in range(3)]
    return mesh('f', [tuple(p) for p in P], F, GM if KIND == 'c' else BM)
def fly(ph):                                                        # 메시 목록 (한 순간의 나비 한 마리)
    return [wing(p, s, ph) for p in ('hind', 'fore') for s in (1, -1)] + [lathe([(-.92, .0), (-.70, .018), (-.40, .032), (-.12, .026), (.03, .052), (.22, .060), (.36, .030), (.44, .042), (.52, .026), (.57, .0)], BM), lathe([(.02, 0), (.10, .035), (.17, .045), (.27, 0)], GM, 5, (0, 0, .062)), feeler(1), feeler(-1)]
OBJ = []
def put(meshes, M):
    for me in meshes: o = bpy.data.objects.new('o', me); o.matrix_world = M; sc.collection.objects.link(o); OBJ.append(o)
def clear():
    for o in OBJ: me = o.data; bpy.data.objects.remove(o); (me.users == 0) and bpy.data.meshes.remove(me)
    OBJ.clear()
def cam(loc, at, lens=None, ortho=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.lens = lens
def E(x, y, z): return Matrix.Rotation(math.radians(z), 4, 'Z') @ Matrix.Rotation(math.radians(y), 4, 'Y') @ Matrix.Rotation(math.radians(x), 4, 'X')


if MODE == 'flap':                                                  # 네 방향을 한 장에: 뒤 비스듬 위 / 옆 / 앞 / 바로 위
    sc.render.resolution_x, sc.render.resolution_y = 1500, 420; cam((0, -30, 0), (0, 0, 0), ortho=22.4); W = [E(28, 0, 24), E(12, -6, 82), E(16, 0, 196), E(90, 0, 0)]
    for f in range(F0, F1):
        ph = f / 16; bob = .16 * math.sin(2 * PI * (ph - .30)); ms = fly(ph)
        for i, R in enumerate(W): put(ms, Matrix.Translation((-8.4 + 5.6 * i, 0, bob - .15)) @ R @ Matrix.Rotation(math.radians(5 * math.sin(2 * PI * (ph - .1))), 4, 'X'))
        sc.render.filepath = os.path.join(OUT, f'r_{KIND}_flap_{f:02d}.png'); bpy.ops.render.render(write_still=True); clear(); print('SHOT', KIND, f, flush=True)
else:                                                               # 한 점에서 터져 나와 나선으로 퍼지는 떼 (모든 종류가 같은 자리)
    sc.render.resolution_x, sc.render.resolution_y = 1140, 930; C = V((0, -15.5, 1.9)); cam(C, (0, 0, 1.35), lens=33); r = random.Random(11); bank = {}; tot = 34
    for k in range(tot):
        a = k * 2.39996 + r.uniform(-.25, .25); el = r.uniform(-.25, 1.15); rad = 1.1 + 4.6 * ((k + .5) / tot) ** .75; out = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * .8, math.sin(el))); p = out * rad + V((0, 0, .4)); tan = V((-math.sin(a), math.cos(a), .35)); d = (out * .75 + tan * .75 + V((0, 0, .25))).normalized(); s = r.uniform(.17, .34) * (1.25 - .35 * rad / 5.7); q = k % 8; roll = r.uniform(-35, 35)
        if KIND == '0':
            if q not in bank: bank[q] = [mesh('s', [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], mat('s%d' % q, os.path.join(D, 'weapons', 'fx', 'w3fx_frostfly.png'), cell=q * 2, lo=1., hi=1.), [(0, 0), (1, 0), (1, 1), (0, 1)])]
            f = (C - p).normalized(); R = (-f).to_track_quat('Y', 'Z').to_matrix().to_4x4(); put(bank[q], Matrix.Translation(p) @ R @ Matrix.Rotation(math.radians(r.uniform(-25, 25)), 4, 'Y') @ Matrix.Scale(s * 3.0, 4))
        else:
            if q not in bank: bank[q] = fly(q / 8)
            r.uniform(0, 1); put(bank[q], Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Scale(s, 4))
    sc.render.filepath = os.path.join(OUT, f'r_{KIND}_swarm.png'); bpy.ops.render.render(write_still=True); print('SHOT', KIND, 'swarm', flush=True)
