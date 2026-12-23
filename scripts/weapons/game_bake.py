# 견본 한 자루 → 게임용: 줄인 메시 하나 + 구운 그림 한 벌(Color·Normal·Metal·Rough·Emis).
#   blender -b --factory-startup -P game_bake.py -- <one_ember|one_rapier|sword_axe> <코드 단계> <나올 이름> [그림 크기 2048] [샘플 6] [목표 삼각형 15000]
#   → exports/weapons/game/<이름>.fbx + <이름>_{Color,Normal,Metalness,Roughness,Emissive}.png + <이름>.json + <이름>.blend(견본 확인용)
#   고해상도 덩어리(불타는 재)는 줄인 뒤 재질끼리 짝지어 투영해 굽고, 나머지는 원래 면 그대로 굽는다. 원점·크기는 굽고 난 뒤 Studio 에서 맞춤 (재질 무늬가 높이를 씀)
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); B_ = sys.argv[sys.argv.index('--') + 1:]
SRC, TR, NAME = B_[0], int(B_[1]), B_[2]; PX = int(B_[3]) if len(B_) > 3 else 2048; SMP = int(B_[4]) if len(B_) > 4 else 6; TGT = int(B_[5]) if len(B_) > 5 else 15000
OUT = 'D:/god/exports/weapons/game/'; os.makedirs(OUT, exist_ok=True); T0 = time.time()
def say(*a): print('GB %5.0fs' % (time.time() - T0), *a, flush=True)
sys.argv = [sys.argv[0], '--', str(TR), 'bake', 'x.png']; __file__ = os.path.join(HERE, SRC + '.py'); src = open(__file__, encoding='utf-8').read()
if SRC == 'sword_axe': src = src.split("\n\nS = 9.6 / 11.32;")[0] + "\nK.GROUP[0] = 'Weapon'; moved(Matrix.Scale(9.6 / 11.32, 4), globals()['axe_%d' % TIER])\n"
elif SRC == 'one_ember': src = src.split("\n\nLT = ")[0] + "\nshow(globals()['ember_%d' % TIER])\n"
else: src = src.split("\n\nshow(")[0] + "\nshow(globals()['rap_%d' % TIER])\n"
exec(src)
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as MM
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); say('만듦', len(K.OBJ), '조각', K.tris())
USED = {m: wmat.make(m) for m in dict.fromkeys(q[1] for q in K.OBJ)}

# 1. 같은 재질끼리 한 덩어리로 (high)
HI = {}; bpy.context.view_layer.update()
for o, m, g_ in K.OBJ:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); HI.setdefault(m, []).append(me)
for o in list(sc.objects): bpy.data.objects.remove(o)
def join(L, name):
    ob = []
    for me in L: q = bpy.data.objects.new(name, me); sc.collection.objects.link(q); ob.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ob]; bpy.context.view_layer.objects.active = ob[0]
    if len(ob) > 1: bpy.ops.object.join()
    ob[0].name = name; return ob[0]
def tri(ob): bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return len(ob.data.polygons)
for m in HI: h = HI[m] = join(HI[m], 'H_' + m); h.data.materials.clear(); h.data.materials.append(USED[m]['mat']); h.data.polygons.foreach_set('material_index', [0] * len(h.data.polygons))
NT = {m: tri(h) for m, h in HI.items()}; tot = sum(NT.values()); PROJ = tot > TGT * 1.6; say('재질별', NT, '투영' if PROJ else '그대로')
def dec(ob, r):
    if r >= .999: return
    q = ob.modifiers.new('d', 'DECIMATE'); q.ratio = r; q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='d')

# 2. 게임용 (low): 안 보이는 면을 지우고 줄임
LO = {}
for m, h in HI.items(): q = h.copy(); q.data = h.data.copy(); q.name = 'L_' + m; sc.collection.objects.link(q); LO[m] = q
if PROJ:
    for m, q in LO.items(): dec(q, min(1., max(.02, 90000 / tot)) if NT[m] > 12000 else 1.)
def soup():
    global allv, allf, own
    allv, allf, own = [], [], []
    for m, q in LO.items():
        b0 = len(allv); allv += [v.co.copy() for v in q.data.vertices]
        for p in q.data.polygons: allf.append([b0 + i for i in p.vertices]); own.append((m, p.index))
    return BVHTree.FromPolygons(allv, allf)
bv = soup(); ga = math.pi * (3 - 5 ** .5); D = [V((math.sqrt(1 - z * z) * math.cos(ga * i), math.sqrt(1 - z * z) * math.sin(ga * i), z)) for i in range(72) for z in (1 - 2 * (i + .5) / 72,)]
def outward(ms=None):                                                      # 면의 안팎 바로잡기: 로블록스는 뒤집힌 면을 그리지 않음. 이어진 조각마다 하늘이 더 많이 보이는 쪽을 바깥으로, 얇은 판은 뒷면도 만듦
    global bv
    fl = ds = 0; ad = 0.
    def sky(f, sg):
        a, b, c = (v.co for v in f.verts); n = f.normal * sg; g0 = (a + b + c) / 3; h = k = 0
        for p in (g0, g0.lerp(a, .7), g0.lerp(b, .7), g0.lerp(c, .7)):
            for d in D[::2]:
                if d.dot(n) > .08: k += 1; h += bv.ray_cast(p + n * .0004, d, 12)[0] is None
        return h / max(k, 1)
    for m, q in LO.items():
        if ms is not None and m not in ms: continue
        bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); seen = set(); dup = []; B = {}
        for f0 in bm.faces:
            if f0 in seen: continue
            st = [f0]; seen.add(f0); comp = []
            while st:
                f = st.pop(); comp.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen: seen.add(g); st.append(g)
            sc_ = {f: (sky(f, 1), sky(f, -1)) for f in comp}
            if sum(f.calc_area() * (a - b) for f, (a, b) in sc_.items()) < 0: bmesh.ops.reverse_faces(bm, faces=comp); fl += len(comp); sc_ = {f: (b, a) for f, (a, b) in sc_.items()}
            dup += [f for f, (a, b) in sc_.items() if b > .12]
        ds += len(dup); ad += sum(f.calc_area() for f in dup)
        if dup:
            r = bmesh.ops.duplicate(bm, geom=dup); nf = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]; bmesh.ops.reverse_faces(bm, faces=nf); bm.normal_update()
            for v in {v for f in nf for v in f.verts}: v.co += v.normal * .0012        # 앞면과 똑같은 자리에 겹치지 않게
        bm.to_mesh(q.data); bm.free(); q.data.update()
    bv = soup(); say('안팎: 뒤집음', fl, '뒷면 더함', ds, '넓이 %.2f' % ad)
outward([m for m in LO if NT[m] <= 12000] if PROJ else None)      # 투영하는 자루도 얇은 날은 바로잡음 (뒤집힌 칼끝·갈고리 끝이 '안 보이는 면'으로 지워졌었음)
vis = {m: set() for m in LO}
for f, (m, i) in zip(allf, own):
    a, b, c = (allv[k] for k in f[:3]); n = (b - a).cross(c - a); 
    if n.length < 1e-12: continue
    n.normalize(); g0 = (a + b + c) / 3
    if PROJ: S_ = (g0, g0.lerp(a, .8), g0.lerp(b, .8), g0.lerp(c, .8))
    else:                                                           # 조금만 보이는 넓은 면을 놓치지 않게 0.035 간격으로 촘촘히
        k_ = min(60, max(2, math.ceil(max((b - a).length, (c - b).length, (a - c).length) / .035))); S_ = [g0] + [g0.lerp(a + (b - a) * (x_ / k_) + (c - a) * (y_ / k_), .985) for x_ in range(k_ + 1) for y_ in range(k_ + 1 - x_)]
    if any(bv.ray_cast(p + n * .0004, d, 12)[0] is None for d in D if d.dot(n) > .04 for p in S_): vis[m].add(i)
for m, q in LO.items():
    bm = bmesh.new(); bm.from_mesh(q.data); bm.faces.ensure_lookup_table(); keep = {bm.faces[i] for i in vis[m]}
    for _ in range(2 if PROJ and NT[m] <= 12000 else 1): keep |= {f for k in list(keep) for v in k.verts for f in v.link_faces} if PROJ else {f for k in list(keep) for e in k.edges for f in e.link_faces}      # 얇은 날은 넉넉히 남김 (칼끝·갈고리 끝이 지워졌었음)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context='FACES'); bm.to_mesh(q.data); bm.free()
for m in [m for m in LO if not len(LO[m].data.polygons)]: bpy.data.objects.remove(LO.pop(m))
now = {m: len(q.data.polygons) for m, q in LO.items()}; say('보이는 면만', now)
if sum(now.values()) > TGT:
    base = {m: min(v, 3500) for m, v in now.items()}; rest = max(0, TGT - sum(base.values()))    # 재질마다 3,500 은 남기고 나머지를 큰 것에 나눔 (고르게 줄이면 가는 칼끝이 뭉툭해짐)
    for m, q in LO.items(): dec(q, max(.01, min(1., (base[m] + rest * now[m] / sum(now.values())) / now[m])))
for m, q in LO.items():
    if PROJ:
        bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.dissolve_degenerate(bm, dist=.0008, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(75)
        bm.to_mesh(q.data); bm.free()
FIN = {m: len(q.data.polygons) for m, q in LO.items()}; say('줄임', FIN, sum(FIN.values()))

# 3. UV: 모두 함께 펴서 한 장에
bpy.ops.object.select_all(action='DESELECT')
for q in LO.values():
    while q.data.uv_layers: q.data.uv_layers.remove(q.data.uv_layers[0])
    q.data.uv_layers.new(name='UVMap'); q.select_set(True); bpy.context.view_layer.objects.active = q
zz = [v.co.z for q in LO.values() for v in q.data.vertices]; z0, z1 = min(zz), max(zz); BN = 4      # 긴 칼을 높이로 네 토막 내서 펴야 그림을 꽉 채움
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
for b_ in range(BN):
    n_ = 0
    for q in LO.values():
        me = q.data; c_ = np.empty(len(me.polygons) * 3, 'f4'); me.polygons.foreach_get('center', c_); k_ = np.clip(((c_[2::3] - z0) / (z1 - z0) * BN).astype(int), 0, BN - 1) == b_; n_ += int(k_.sum())
        me.vertices.foreach_set('select', np.zeros(len(me.vertices), bool)); me.edges.foreach_set('select', np.zeros(len(me.edges), bool)); me.polygons.foreach_set('select', k_)
    if not n_: continue
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66 if PROJ else 80), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=(3.0 if PROJ else 2.0) / PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
ua = 0.
for q in LO.values():
    uv = np.empty(len(q.data.loops) * 2, 'f4'); q.data.uv_layers[0].data.foreach_get('uv', uv); t = uv.reshape(-1, 3, 2); ua += np.abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum() / 2
say('그림 채움 %.2f' % ua)

# 4. 굽기
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SMP; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 12; sc.world = sc.world or bpy.data.worlds.new('w'); bk = sc.render.bake; bk.margin = 0; bk.use_clear = False; bk.normal_space = 'TANGENT'
bsdf = {m: next(x for x in u['mat'].node_tree.nodes if x.type == 'BSDF_PRINCIPLED') for m, u in USED.items()}
def emis(m):                                                        # (빛 색, 세기) 소켓이나 값
    p = bsdf[m]; f = lambda n: p.inputs[n].links[0].from_socket if p.inputs[n].links else p.inputs[n].default_value; return f('Emission Color'), f('Emission Strength')
if not PROJ:                                                        # 한 메시로 합쳐 원래 면에 바로 굽기 (재질 칸은 그대로)
    L = list(LO.values()); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    LO = {'*': L[0]}
    for h in HI.values(): h.hide_render = True
IMG = {}; cov = None
def bake(ch):
    im = bpy.data.images.new(NAME + '_' + ch, PX, PX, float_buffer=True, is_data=True); im.generated_color = (0, 0, 0, 0); mats = [u['mat'] for u in USED.values()]
    for m, u in USED.items():
        nt = u['mat'].node_tree; e, out = u['em'], u['out']; n = u['n']; u['img'].image = im; nt.nodes.active = u['img']; u['img'].select = True
        for l in list(e.inputs[0].links) + list(e.inputs[1].links): nt.links.remove(l)
        e.inputs[1].default_value = 1.
        if ch == 'Normal': nt.links.new(u['bsdf'], out.inputs[0]); continue
        if ch == 'Emis': c, s = emis(m); n.link(c if hasattr(c, 'node') else tuple(c)[:3], e.inputs[0]); n.link(s, e.inputs[1])
        else: n.link({'Color': u['color'], 'MRA': u['mra']}[ch], e.inputs[0])
        nt.links.new(e.outputs[0], out.inputs[0])
    tp = 'NORMAL' if ch == 'Normal' else 'EMIT'
    for m, q in LO.items():
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True)
        if m == '*': bpy.context.view_layer.objects.active = q; bpy.ops.object.bake(type=tp, use_clear=False, margin=0); continue
        t = bpy.data.materials.get('T') or bpy.data.materials.new('T'); t.use_nodes = True; ti = t.node_tree.nodes.get('I') or t.node_tree.nodes.new('ShaderNodeTexImage'); ti.name = 'I'; ti.image = im; t.node_tree.nodes.active = ti; q.data.materials.clear(); q.data.materials.append(t); q.data.polygons.foreach_set('material_index', [0] * len(q.data.polygons))
        for k, x in LO.items(): x.hide_render = k != m
        HI[m].select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.bake(type=tp, use_selected_to_active=True, cage_extrusion=.030, max_ray_distance=.075, use_clear=False, margin=0)
    a = np.empty(PX * PX * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); say('구움', ch); return a.reshape(PX, PX, 4)
C, MR, EMI, NO = (bake(c) for c in ('Color', 'MRA', 'Emis', 'Normal'))

# 5. 빈 자리 메우고 저장
cov = C[..., 3] > .5; say('덮음 %.2f' % cov.mean())
def spread(a, it=14):
    a = a.copy(); c = cov.copy()
    for _ in range(it):
        s = np.zeros_like(a); w = np.zeros(c.shape, 'f4')
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): cc = np.roll(c, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1)) * cc[..., None]; w += cc
        new = ~c & (w > 0); a[new] = s[new] / w[new][:, None]; c |= new
    a[~c] = a[c].mean(0); return a
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def save(a, ch):
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    n = a.shape[0]; im = bpy.data.images.new('s', n, n, is_data=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([a, np.ones((n, n), 'f4')]).astype('f4').ravel()); im.filepath_raw = f'{OUT}{NAME}_{ch}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def half(a): return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
C, MR, EMI = (spread(np.clip(x[..., :3], 0, 8)) for x in (C, MR, EMI)); NO = spread(NO[..., :3]); nv = NO * 2 - 1; nv[~np.isfinite(nv)] = 0; ln = np.linalg.norm(nv, axis=2, keepdims=True); nv = np.where(ln > .2, nv / np.maximum(ln, 1e-6), (0, 0, 1)); nv = np.where(nv[..., 2:3] < 0, -nv, nv) if PROJ else nv; NO = nv * .5 + .5      # 투영: 견본의 뒤집힌 면에서 구운 방향은 거꾸로라 되돌림 (칼끝이 검게 보였음)
es = EMI.max(2); q1 = np.minimum(es, 1)[..., None]; C = np.clip(C * (1 - q1) + EMI / np.maximum(es, 1)[..., None], 0, 1); es = np.where(es > .004, es / np.maximum(C.max(2), 1e-3), 0)      # 게임에서 색 × 발광 = 견본의 빛 색이 되게
top = float(np.percentile(es[cov], 99.7)) if (es[cov] > .02).any() else 0.
save(srgb(C), 'Color'); save(NO, 'Normal'); save(half(np.clip(MR[..., 0], 0, 1)), 'Metalness'); save(half(np.clip(MR[..., 1], .04, 1)), 'Roughness')
if top > .02: save(half(np.clip(es / top, 0, 1)), 'Emissive')

# 6. 한 메시로 합쳐 FBX
L = list(LO.values()); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = L[0]
if len(L) > 1: bpy.ops.object.join()
o = L[0]; o.name = NAME; o.data.name = NAME; o.hide_render = False; o.data.materials.clear(); mt = bpy.data.materials.new('M'); o.data.materials.append(mt); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); bpy.context.view_layer.update()
bb = [V(c) for c in o.bound_box]; lo = [min(c[i] for c in bb) for i in range(3)]; hi = [max(c[i] for c in bb) for i in range(3)]
json.dump(dict(tris=len(o.data.polygons), high=tot, lo=lo, hi=hi, emis=top, cover=float(cov.mean())), open(f'{OUT}{NAME}.json', 'w'))
bpy.ops.export_scene.fbx(filepath=f'{OUT}{NAME}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
for h in HI.values(): bpy.data.objects.remove(h)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{NAME}.blend', compress=True); say('끝', len(o.data.polygons), 'emis %.2f' % top, [round(b - a, 2) for a, b in zip(lo, hi)])
