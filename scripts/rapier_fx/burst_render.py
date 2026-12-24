# 서리 나비가 터지는 장면 견본 렌더 (레이피어 1번 스킬). 1 = 1스터드, 나 = (0,0) 에서 +Y 를 봄, 적 = (0,9).
#   blender -b --factory-startup --python-exit-code 1 -t 5 -P burst_render.py -- <u|d> <game|side> <plate|fx|mist> <장 목록 0,1,2 | 시작:끝:간격> [배율]
#   u = 언커먼(작은 폭발), d = 데이사이드(큰 나비 → 떼).   결과 exports/rapier_fx/burst/<등급>_<시점>_<fx|mist>_<장>.png, 몸·바닥 = <등급>_<시점>_<dark|day|spill>_<자세>.png
#   시각 t(초): 0 = 터지는 순간. 모든 위치는 (번호, t) 만으로 정해짐 → 장을 나눠 여러 개를 나란히 돌려도 같은 그림.
import bpy, sys, os, math
import numpy as np
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '..', '..', 'exports'); IMG = os.path.join(D, 'rapier_fx'); OUT = os.path.join(IMG, 'burst'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, H); from burst_time import *
A = sys.argv[sys.argv.index('--') + 1:]; GR, VIEW, WHAT, FR = A[:4]; Q = float(A[4]) if len(A) > 4 else 1.; BIG = GR == 'd'; T = TIME[GR]; PI = math.pi
FR = [int(x) for x in FR.split(',')] if ':' not in FR else list(range(*map(int, FR.split(':'))))


# ---- 나비 만드는 코드 두 벌(a = 무기 날개, c = 서리 혼)을 butterfly_render.py 에서 그대로 가져옴 ----
SRC = open(os.path.join(H, 'butterfly_render.py'), encoding='utf-8').read().split("if MODE == 'flap'")[0]
def kit(k): old = sys.argv; sys.argv = ['x', '--', k, 'kit']; g = {'__file__': os.path.join(H, 'butterfly_render.py'), '__name__': 'kit_' + k}; exec(compile(SRC, 'kit_' + k, 'exec'), g); sys.argv = old; return g
KA = kit('a'); KC = kit('c') if BIG else None
sc = bpy.context.scene; sc.cycles.samples = 20 if WHAT != 'plate' else 9; sc.cycles.transparent_max_bounces = 90; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.render.image_settings.compression = 20


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
    def n(ty, *inp, **k):
        x = t.nodes.new('ShaderNode' + ty); [setattr(x, a, b) for a, b in k.items()]
        for i, v in enumerate(inp):
            if v is None: continue
            L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v)
        return x
    ma = lambda op, *v: n('Math', *v, operation=op).outputs[0]; return m, n, ma, L
def finish(n, L, col, st, al): e = n('Emission', col, st); tr = n('BsdfTransparent'); mx = n('MixShader', al, tr.outputs[0], e.outputs[0]); o = n('OutputMaterial'); L(mx.outputs[0], o.inputs[0])
def wing_mat(k, part, gain, sat, lo, hi):                            # 원래 날개 그림 + 끝에서부터 흩어짐. 물체 색 R = 흩어진 정도, G = 밝기, B = 진하기
    m, n, ma, L = nodes(f'd_{k}_{part}'); im = n('TexImage', interpolation='Cubic', extension='CLIP'); im.image = bpy.data.images.load(os.path.join(IMG, f'wing_{k}_{part}.png'), check_existing=True); oi = n('ObjectInfo'); sp = n('SeparateColor', oi.outputs['Color']); uv = n('TexCoord').outputs['UV']
    root, mx = ROOT[part]; r = ma('DIVIDE', n('VectorMath', uv, (*root, 0), operation='DISTANCE').outputs['Value'], mx); nz = n('TexNoise', None, None, 17., 3., .6); L(uv, nz.inputs['Vector']); f = ma('ADD', r, ma('MULTIPLY', ma('SUBTRACT', nz.outputs[0], .5), .42)); lim = ma('MULTIPLY', ma('SUBTRACT', 1., sp.outputs[0]), 1.22); q = ma('SUBTRACT', lim, f)      # q > 0 이면 아직 남은 자리
    keep = ma('MULTIPLY', ma('GREATER_THAN', q, 0.), 1.); rim = ma('MULTIPLY', ma('SUBTRACT', 1., n('MapRange', q, 0., .07, 0., 1.).outputs[0]), ma('GREATER_THAN', sp.outputs[0], .001)); al = ma('SUBTRACT', 1., ma('POWER', ma('SUBTRACT', 1., im.outputs['Alpha']), gain)); al = ma('MULTIPLY', ma('MULTIPLY', al, keep), sp.outputs[2])
    nr = n('VectorMath', n('NewGeometry').outputs['Normal'], tuple(V((-.35, -.45, .82)).normalized()), operation='DOT_PRODUCT').outputs['Value']; st = ma('ADD', lo, ma('MULTIPLY', ma('POWER', ma('ABSOLUTE', nr), 1.6), hi - lo)); st = ma('ADD', ma('MULTIPLY', st, sp.outputs[1]), ma('MULTIPLY', rim, 1.2)); hs = n('HueSaturation', .5, sat, 1., 1., im.outputs['Color']); c = n('MixRGB', ma('MULTIPLY', rim, .8), hs.outputs[0], (.62, .88, 1., 1)); finish(n, L, c.outputs[0], st, al); return m
def body_mat(k, c, lo, hi):                                         # 몸통은 맨 나중에 사라짐
    m, n, ma, L = nodes(f'd_{k}_{c}'); oi = n('ObjectInfo'); sp = n('SeparateColor', oi.outputs['Color']); fr = n('LayerWeight', .35).outputs[1]; st = ma('MULTIPLY', ma('ADD', lo, ma('MULTIPLY', fr, hi - lo)), sp.outputs[1]); finish(n, L, (*c, 1), st, ma('MULTIPLY', n('MapRange', sp.outputs[0], .78, .98, 1., 0.).outputs[0], sp.outputs[2])); return m
def attr_mat():                                                     # 가루·얼음 조각: 꼭짓점 색 그대로
    m, n, ma, L = nodes('attr'); a = n('VertexColor', layer_name='Col'); finish(n, L, a.outputs[0], 1., a.outputs[1]); return m
def card_mat(name, erode=False):                                    # 카메라를 보는 그림판. 물체 색 RGB = 색, A = 진하기
    m, n, ma, L = nodes(name); im = n('TexImage', extension='CLIP'); im.image = bpy.data.images.load(os.path.join(IMG, f'burst_{name}.png'), check_existing=True); im.image.colorspace_settings.name = 'Non-Color'; oi = n('ObjectInfo'); al = im.outputs['Alpha']
    if erode: sp = n('SeparateColor', oi.outputs['Color']); al = ma('MULTIPLY', n('MapRange', al, sp.outputs[0], ma('ADD', sp.outputs[0], .55), 0., 1.).outputs[0], sp.outputs[2]); finish(n, L, (1, 1, 1, 1), 1., al)
    else: finish(n, L, oi.outputs['Color'], 1., ma('MULTIPLY', al, oi.outputs['Alpha']))
    return m


# ---- 메시 도우미 ----
OBJ = []
def add(me, M=None, col=None, keep=False):
    o = bpy.data.objects.new('o', me); o.matrix_world = M or Matrix(); sc.collection.objects.link(o); (keep or OBJ.append(o))
    if col: o.color = col
    return o
def clear():
    for o in OBJ: me = o.data; bpy.data.objects.remove(o); (me.users == 0) and bpy.data.meshes.remove(me)
    OBJ.clear()
def raw(P, F, C, m):                                                # 넘파이 배열로 한 번에: P (n,3), F (k,3|4), C 꼭짓점마다 (n,4)
    me = bpy.data.meshes.new('raw'); n, k, w = len(P), len(F), F.shape[1]; me.vertices.add(n); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(k * w); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * w, w, dtype='i4')); me.update(calc_edges=True)
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.astype('f4').ravel()); me.materials.append(m); return me
def join(ms, mats):                                                 # 나비 한 마리(여덟 조각)를 메시 하나로
    P, F, U, S = [], [], [], []
    for me in ms:
        b = len(P); P += [tuple(v.co) for v in me.vertices]; l = me.uv_layers[0].data if me.uv_layers else None; nm = me.materials[0].name.split('.')[0]
        for p in me.polygons: F.append([b + v for v in p.vertices]); U += [tuple(l[i].uv) if l else (.5, .5) for i in p.loop_indices]; S.append(['wing_fore', 'wing_hind', 'body', 'gem'].index(nm))
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('fly'); me.from_pydata(P, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', S); me.polygons.foreach_set('use_smooth', [True] * len(F)); uv = me.uv_layers.new(); uv.data.foreach_set('uv', np.array(U, 'f4').ravel()); return me


# ---- 카메라: 게임 = 등 뒤 위, 거리 14, 세로 시야각 70 (1250x703 화면에서 가운데 730x510 만), 옆 = 오른쪽 ----
PW, PH = 730, 510
if True:
    c = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', c); sc.collection.objects.link(CAM); sc.camera = CAM; c.sensor_fit = 'VERTICAL'; rd = sc.render
    if VIEW == 'game': tgt = V((0, .3, 4.6)); p, y = math.radians(27), math.radians(11); loc = tgt + 14 * V((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); c.angle_y = math.radians(70); full = (1250, 703); foc = V((0, 7.2, 3.6))
    else: tgt = V((0, 7.0, 4.3)); loc = tgt + V((33.5, -3.5, 3.2)); c.angle_y = math.radians(25.5); full = (PW, PH); foc = tgt
    CAM.location = loc; CAM.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); rd.resolution_x, rd.resolution_y = full; rd.resolution_percentage = int(100 * Q); bpy.context.view_layer.update()
    if VIEW == 'game': s = world_to_camera_view(sc, CAM, foc); w, h = PW / full[0], PH / full[1]; rd.use_border = rd.use_crop_to_border = True; rd.border_min_x = s.x - w / 2; rd.border_max_x = s.x + w / 2; rd.border_min_y = s.y - h * .52; rd.border_max_y = s.y + h * .48
RIGHT, UP, BACK = [np.array(CAM.matrix_world.to_3x3().col[i]) for i in range(3)]; EYE = np.array(loc)


# ---- 몸 둘 (단순한 상자 몸) + 진짜 레이피어 모델 ----
def pbr(name, c, rough=.75, metal=0.): m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
SKIN = {'me': [pbr('me_top', (.16, .20, .27)), pbr('me_leg', (.055, .06, .075)), pbr('me_skin', (.46, .36, .29))], 'foe': [pbr('foe_top', (.20, .075, .055)), pbr('foe_leg', (.075, .055, .05)), pbr('foe_skin', (.27, .30, .22))]}
def box(p0, p1, w, d, m, side=None):                                # p0 → p1 로 뻗은 모서리 둥근 상자
    p0, p1 = V(p0), V(p1); z = (p1 - p0); ln = z.length; z.normalize(); s = V(side or (1, 0, 0)); s = (s - s.dot(z) * z).normalized(); y = z.cross(s); me = bpy.data.meshes.new('box'); X, Y = w / 2, d / 2; me.from_pydata([(a * X, b * Y, k * ln) for k in (0, 1) for b in (-1, 1) for a in (-1, 1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); me.materials.append(m)
    o = add(me, Matrix.Translation(p0) @ Matrix((s, y, z)).transposed().to_4x4()); b = o.modifiers.new('b', 'BEVEL'); b.width = .09; b.segments = 3; o['body'] = 1; return o
def person(J, mats, side):                                          # J = 관절 자리
    top, leg, sk = mats; r = V(J['rs']) - V(J['ls']); box(J['pel'], J['neck'], 1.9, 1.0, top, r); n, h = V(J['neck']), V(J['head']); u = (h - n).normalized(); box(n + u * .06, n + u * 1.26, 1.16, 1.14, sk, r)
    for a in 'rl':
        for p, q, w, m, e in ((a + 's', a + 'e', .86, top, .30), (a + 'e', a + 'h', .78, sk, .38), (a + 'p', a + 'k', .92, leg, .1), (a + 'k', a + 'f', .84, leg, 0)): p, q = V(J[p]), V(J[q]); d = (q - p).normalized(); box(p - d * (.42 if p.z > 2 and e == .30 else .15), q + d * e, w, w, m, r)
def lerpJ(a, b, k): return {j: tuple(V(a[j]).lerp(V(b[j]), k)) for j in a}
FOE0 = dict(pel=(0, 9, 1.95), neck=(0, 8.95, 3.9), head=(0, 8.85, 5), rs=(-1.35, 8.95, 3.5), re=(-1.6, 8.55, 2.75), rh=(-1.45, 7.75, 2.75), ls=(1.35, 9.0, 3.5), le=(1.65, 8.8, 2.65), lh=(1.5, 8.05, 2.35), rp=(-.5, 9, 1.95), rk=(-.6, 8.7, 1.05), rf=(-.65, 8.85, .02), lp=(.5, 9, 1.95), lk=(.6, 9.1, 1.0), lf=(.7, 9.45, .02))
FOE1 = dict(pel=(0, 9.35, 1.8), neck=(.05, 10.05, 3.5), head=(.1, 10.85, 4.25), rs=(-1.3, 9.85, 3.2), re=(-1.95, 9.05, 3.3), rh=(-2.2, 8.25, 3.75), ls=(1.35, 9.95, 3.2), le=(2.05, 9.2, 3.2), lh=(2.4, 8.45, 3.5), rp=(-.5, 9.35, 1.8), rk=(-.65, 8.75, 1.0), rf=(-.7, 8.8, .02), lp=(.5, 9.4, 1.8), lk=(.65, 9.9, 1.05), lf=(.8, 10.6, .02))
def sword_obj():
    f = os.path.join(D, 'weapons', 'game', 'frostwing_rapier_%s' % ('legendary' if BIG else 'uncommon'))
    with bpy.data.libraries.load(f + '.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith('frostwing')][:1]
    me = b.objects[0].data; m, n, ma, L = nodes('sword'); T_ = lambda k, nc=True: (x := n('TexImage'), setattr(x, 'image', bpy.data.images.load(f + f'_{k}.png')), nc and setattr(x.image.colorspace_settings, 'name', 'Non-Color'))[0].outputs[0]
    p = n('BsdfPrincipled'); L(T_('Color', False), p.inputs['Base Color']); L(T_('Roughness'), p.inputs['Roughness']); mt = ma('MULTIPLY', T_('Metalness'), .55); L(mt, p.inputs['Metallic']); nm = n('NormalMap', 1., T_('Normal')); L(nm.outputs[0], p.inputs['Normal'])
    if os.path.exists(f + '_Emissive.png'): e = n('MixRGB', 1., T_('Emissive'), (.30, .72, 1., 1), blend_type='MULTIPLY'); L(e.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.6
    o = n('OutputMaterial'); L(p.outputs[0], o.inputs[0]); me.materials.clear(); me.materials.append(m); me.use_fake_user = True; return me
SW = sword_obj()
def bodies(s, e):                                                   # s = 내 찌르기 (0 준비, 1 찌름, 음수 = 당김), e = 적이 밀린 정도
    J = me_pose(s); person(J, SKIN['me'], 1); person(lerpJ(FOE0, FOE1, e), SKIN['foe'], -1); hand, d = sword_at(s); d = V(d); x = d.cross(V((0, 0, 1))).normalized(); w = (x * .80 + d.cross(x) * -.60).normalized(); o = add(SW, Matrix.Translation(V(hand)) @ Matrix((w.cross(d), w, d)).transposed().to_4x4() @ Matrix.Scale(SCALE, 4) @ Matrix.Translation((0, 0, -GRIP))); o['body'] = 1


if WHAT == 'plate':                                                 # 몸 + 바닥 (어두운 곳 / 밝은 낮 / 폭발 빛만)
    sc.render.film_transparent = False; sc.cycles.max_bounces = 1; sc.cycles.use_denoising = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; W = sc.world; W.use_nodes = True; bgn = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND')
    m, n, ma, L = nodes('ground'); r = np.random.default_rng(1); N = 512; g = np.full((N, N), .5, 'f4')
    for k in (8, 16, 32, 64, 128): z = r.random((k, k)); z = np.kron(z, np.ones((N // k, N // k))); f = np.fft.fft2(z); fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None]; g += (np.real(np.fft.ifft2(f * np.exp(-(fx ** 2 + fy ** 2) * (N / k) ** 2 * 6))) - .5) * .16
    ln = np.minimum(np.arange(N), N - np.arange(N)); ln = np.exp(-(np.minimum(ln[:, None], ln[None]) / 2.2) ** 2); g = np.clip(g * (1 - .42 * ln), 0, 1); im = bpy.data.images.new('g', N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([g, g, g, np.ones_like(g)]).astype('f4').ravel())
    tc = n('TexCoord'); mp = n('Mapping', tc.outputs['Object']); mp.inputs['Scale'].default_value = (.25, .25, 1); tx = n('TexImage', mp.outputs[0]); tx.image = im; cr = n('MixRGB', tx.outputs[0], (.05, .05, .052, 1), (.25, .25, .235, 1)); p = n('BsdfPrincipled'); L(cr.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .85; R = n('VectorMath', tc.outputs['Object'], (0, 6, 0), operation='DISTANCE').outputs['Value']; mx = n('MixShader', n('MapRange', R, 22., 62., 0., 1.).outputs[0], p.outputs[0], n('BsdfTransparent').outputs[0]); o = n('OutputMaterial'); L(mx.outputs[0], o.inputs[0])
    gp = bpy.data.meshes.new('g'); gp.from_pydata([(-70, -70, 0), (70, -70, 0), (70, 80, 0), (-70, 80, 0)], [], [(0, 1, 2, 3)]); gp.materials.append(m); add(gp, keep=True)
    def lamp(ty, loc, c, e, size, at=(0, 5, 2)): l = bpy.data.lights.new('l', ty); l.energy = e; l.color = c; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); (setattr(l, 'angle', size) if ty == 'SUN' else setattr(l, 'shadow_soft_size', size)); sc.collection.objects.link(o); return o
    LT = {'day': ((.52, .58, .62), .95, [lamp('SUN', (-14, -10, 24), (1, .94, .84), 3.0, .03)]), 'dark': ((.030, .038, .056), 1.0, [lamp('SUN', (16, 14, 14), (.55, .68, 1.), .42, .08), lamp('SUN', (-10, -16, 14), (.6, .7, .95), .10, .3)]), 'spill': ((0, 0, 0), 0., [lamp('POINT', (0, 8.6, 5.2), (.28, .62, 1.), 2600, .8)])}
    for f in FR:
        s, e = pose(GR, f); bodies(s, e)
        for k, (c, st, ls) in LT.items():
            bgn.inputs[0].default_value = (*c, 1); bgn.inputs[1].default_value = st; [setattr(o, 'hide_render', o not in ls) for _, _, q in LT.values() for o in q]; sc.render.filepath = os.path.join(OUT, f'{GR}_{VIEW}_{k}_{key(GR, f)}.png'); bpy.ops.render.render(write_still=True)
        clear(); print('SHOT', GR, VIEW, WHAT, f, flush=True)
    sys.exit()


# ==== 이펙트 ====
sc.cycles.max_bounces = 0; MA = attr_mat(); FM = [wing_mat('a', 'fore', 2.2, 1.12, 1.0, 2.5), wing_mat('a', 'hind', 2.2, 1.12, 1.0, 2.5), body_mat('a', (.02, .03, .055), .6, 5.), body_mat('a', (.25, .75, 1.), 1., 1.5)]; BANK = {}
if BIG: CM = [wing_mat('c', 'fore', 1.75, 1.04, .82, 1.32), wing_mat('c', 'hind', 1.75, 1.04, .82, 1.32), body_mat('c', (.30, .70, 1.), .6, 1.9), body_mat('c', (.8, .97, 1.), 1., 1.4)]; KC['ang'] = big_ang
CM_ = {k: card_mat(k, k.startswith('mist')) for k in ('flash', 'mist0', 'mist1', 'mist2', 'mist3', 'floor')}; quad = {}
for k, m in CM_.items(): q = bpy.data.meshes.new(k); q.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = q.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; q.materials.append(m); q.use_fake_user = True; quad[k] = q
def fly_a(ph):                                                      # 작은 나비: 날갯짓 24단계를 한 번씩만 만들어 나눠 씀
    k = int(ph % 1. * 24) % 24
    if k not in BANK: BANK[k] = join(KA['fly'](k / 24), FM); BANK[k].use_fake_user = True
    return BANK[k]
def mtx(p, B, s): M = Matrix([[*(B[i] * s), p[i]] for i in range(3)] + [[0, 0, 0, 1]]); return M
def card(k, p, size, rot, col): c, s = math.cos(rot), math.sin(rot); B = np.stack([RIGHT * c + UP * s, UP * c - RIGHT * s, BACK], 1); return add(quad[k], mtx(p, B, size), col)
def alpha_tab(k, part):                                             # 날개 그림의 투명도 (가루가 돋을 자리 고르기)
    im = bpy.data.images[f'wing_{k}_{part}.png']; n = im.size[0]; a = np.empty(n * n * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(n, n, 4)[..., 3]
def seeds(k, n, r):                                                 # 날개 위 점 n 개: (앞/뒤, 좌우, u, v, 뿌리에서 거리 0~1)
    R_ = []; tab = {p: alpha_tab(k, p) for p in ROOT}
    while len(R_) < n:
        p = 'fore' if r.random() < .56 else 'hind'; u, v = r.random(2); w = 1 - v
        if tab[p][int(w * 767), int(u * 767)] > .25 and u > .07: R_.append((p == 'fore', r.choice([-1, 1]), u, v, math.dist((u, w), ROOT[p][0]) / ROOT[p][1]))
    return np.array(R_, 'f8').T
def wing_pt(fore, side, u, v, ph, angf):                            # butterfly_render.wing 과 같은 식을 여러 점에 한 번에
    oy = np.where(fore > 0, -300., -90.); x = (-20 + 320 * u) / 100; y = -(oy + 320 * v) / 100; r = np.maximum(0, x) / 2.9; lag = np.where(fore > 0, 0., .06); amp = np.where(fore > 0, 1., .82); t = np.radians(np.vectorize(angf)(ph - lag - .10 * r ** 1.5) * amp + np.where(fore > 0, 0., -6.)); z = .16 * r * (1 - r) + .10 * r * np.sin(2 * PI * (ph - lag - .1)) * (y - .6); return np.stack([side * (x * np.cos(t) - z * np.sin(t)), y * .97, x * np.sin(t) + z * np.cos(t)], -1)
def glit(P, s, C):                                                  # 가루: 카메라를 보는 작은 마름모
    n = len(P); O = np.array([RIGHT * .62, UP, -RIGHT * .62, -UP]); X = (P[:, None] + O[None] * s[:, None, None]).reshape(-1, 3); return X, np.arange(4 * n).reshape(-1, 4), np.repeat(C, 4, 0)
def shards(P, ax, sd, ln, w, C, wide=.34, flat=.32):                # 얼음 조각: 양끝이 뾰족한 납작한 결정. ax 길이 방향, sd 옆 방향. 면마다 밝기가 다름
    n = len(P); nr = np.cross(ax, sd); a, b = P + ax * ln[:, None] * .62, P - ax * ln[:, None] * .38; m = P + ax * ((wide - .38) * ln)[:, None]; q = [m + sd * w[:, None], m + nr * (w * flat)[:, None], m - sd * w[:, None], m - nr * (w * flat)[:, None]]; X, K = [], []; lt = np.array([-.35, -.45, .82]); lt /= np.linalg.norm(lt)
    for tip in (a, b):
        for i in range(4):
            u, v = q[i], q[(i + 1) % 4]; X.append(np.stack([tip, u, v], 1)); N_ = np.cross(u - tip, v - tip); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9; h = np.abs(N_ @ lt); view = EYE - m; view /= np.linalg.norm(view, axis=1)[:, None]; fr = 1 - np.abs((N_ * view).sum(1)); g = np.clip(.10 + .85 * h ** 2.2 + .35 * fr ** 3, 0, 1.25)[:, None]; K.append(np.where(g < .5, ICE[0] + (ICE[1] - ICE[0]) * g * 2, ICE[1] + (ICE[2] - ICE[1]) * (g * 2 - 1)))
    X = np.stack(X, 1).reshape(-1, 3); K = np.stack(K, 1); al = np.broadcast_to(C[:, None, None], (n, 8, 1)); K = np.concatenate([K, al], 2).repeat(3, 1).reshape(-1, 4); return X, np.arange(len(X)).reshape(-1, 3), K
def unit(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def curl(P, t): x, y, z = P.T; return np.stack([np.sin(1.3 * y + 2.1 * t) + .6 * np.sin(2.9 * z - 1.7 * t), np.sin(1.1 * z + 1.7 * t + 2) + .6 * np.sin(2.7 * x + 2.3 * t), .7 * np.sin(1.2 * x - 1.9 * t + 4) + .5 * np.sin(2.3 * y + t)], -1)
def basis(P0, P1, h, lift=.45, bank=None):                          # 나는 방향으로 머리를 두고, 도는 안쪽으로 기울임
    d = (P1 - P0) / h; sp = np.linalg.norm(d, axis=-1, keepdims=True); y = unit(d + np.array([0, 0, lift]) * np.maximum(sp, 1.5)); up = np.array([0, 0, 1.]) + (bank if bank is not None else 0); z = unit(up - (up * y).sum(-1, keepdims=True) * y); return np.stack([np.cross(y, z), y, z], -1)
from burst_swarm import build
FXF = build(globals(), WHAT)
for f in FR:
    t = tm(GR, f); s, e = pose(GR, f); bodies(s, e); [setattr(o, 'is_holdout', True) for o in OBJ]; FXF(t); sc.render.filepath = os.path.join(OUT, f'{GR}_{VIEW}_{WHAT}_{f:03d}.png'); bpy.ops.render.render(write_still=True); clear(); print('SHOT', GR, VIEW, WHAT, f, flush=True)
