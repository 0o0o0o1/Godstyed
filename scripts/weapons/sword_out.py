# sword_build.py 뒤에 이어 실행: 미리 보기 렌더 / 굽기 + FBX
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
for o, m, g in K.OBJ:
    if m not in bpy.data.materials: pass
USED = {m: wmat.make(m) for m in dict.fromkeys(x[1] for x in K.OBJ)}
for o, m, g in K.OBJ: o.data.materials.clear(); o.data.materials.append(USED[m]['mat'])


def studio(px=(620, 1500), samples=48, dist=1.0, zc=2.80, h=9.4, yaw=-24, x=0):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; e = nt.nodes.new('ShaderNodeTexEnvironment'); d = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'studiolights', 'world'); f = [q for q in os.listdir(d) if 'city' in q or 'interior' in q or 'studio' in q]; e.image = bpy.data.images.load(os.path.join(d, sorted(f)[0])); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get('ENV', .55))
    lp = nt.nodes.new('ShaderNodeLightPath'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = tuple(float(q) for q in os.environ.get('BG', '.045,.047,.052').split(',')) + (1,); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
    def L(p, t, s, en, c): l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.size = s; l.color = c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    L((7, -5, 8), (0, 0, 3), 3.5, 900, (1, .95, .88)); L((5, 7, 3), (0, 0, 3), 5, 320, (.80, .88, 1)); L((-6, 3, 7), (0, 0, 3), 2.5, 700, (.9, .95, 1))
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.ortho_scale = h; a = math.radians(yaw); co.location = (20 * math.cos(a), 20 * math.sin(a), zc); co.rotation_euler = (V((0, 0, zc)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = px; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'


if MODE == 'preview':
    s = float(A[3]) if len(A) > 3 else 1; studio((int(520 * s), int(1500 * s)), int(A[4]) if len(A) > 4 else 32, yaw=float(os.environ.get('YAW', -24))); sc.render.filepath = A[2]
    if len(A) > 5: z, h = map(float, A[5].split(',')); sc.camera.location.z = z; sc.camera.data.ortho_scale = h; sc.render.resolution_x = sc.render.resolution_y = int(1100 * s)
    if os.environ.get('FR'): z, h = map(float, os.environ['FR'].split(',')); sc.camera.location.z = z; sc.camera.data.ortho_scale = h; sc.render.resolution_x = int(float(os.environ.get('RX', 590)) * s)
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; bpy.ops.render.render(write_still=True); gp = A[2].replace('.png', '_g.png')
    if os.path.exists(gp): os.remove(gp)
    GC = {'g_glow': (1, 1, 1, 1), 's_glow': (1, 1, 1, 1), 'g_gem': (.10, .10, .10, 1), 's_ember': (1, .06, .012, 1), 's_blood': (1, .012, .055, 1), 's_ice': (.10, .42, 1, 1), 's_amber': (1, .24, .015, 1), 's_star': (.02, 1, .15, 1), 'n_gold': (1, .50, .08, 1), 'w_eye': (.16, .52, 1, 1), 'w_moon': (.022, .05, .085, 1), 'e_core': (.85, .16, .020, 1), 'e_edge': (.13, .003, .006, 1), 'r_hot': (.62, .035, .020, 1), 'r_rim': (.75, .020, .028, 1), 'r_md': (.10, .001, .003, 1), 'r_gem': (1, .025, .040, 1)}
    if set(GC) & set(USED):                                          # 빛만 따로 한 장 → prev.sh 가 번짐으로 얹음 (게임의 블룸 자리)
        for m, u in USED.items():
            nt = u['mat'].node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = GC.get(m, (0, 0, 0, 1)); e.inputs[1].default_value = 1.; nt.links.new(e.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0])
        for q in [q for q in sc.objects if q.type == 'LIGHT']: bpy.data.objects.remove(q)
        for q in sc.world.node_tree.nodes:
            if q.type == 'BACKGROUND':
                for l in list(q.inputs[0].links): sc.world.node_tree.links.remove(l)
                q.inputs[0].default_value = (0, 0, 0, 1)
        sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.filepath = gp; bpy.ops.render.render(write_still=True)
