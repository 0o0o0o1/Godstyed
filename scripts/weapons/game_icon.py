# 구운 게임용 무기로 아이콘 뽑기: 손잡이 왼쪽 아래 → 끝 오른쪽 위, 투명 바탕, 짙은 테두리 (지금 게임 아이콘 모양새).   한 번에 여러 자루
#   blender -b --factory-startup -P game_icon.py -- <이름…> → exports/weapons/icons/raw_<이름>.png   그다음 python game_icon.py <이름…> → icon_<이름>.png (레전더리는 icon_<무기>_deicide.png 도: 빛 + 파티클)
import sys, os, math
G = 'D:/god/exports/weapons/game/'; O = 'D:/god/exports/weapons/icons/'; os.makedirs(O, exist_ok=True)
try: import bpy
except ImportError: bpy = None
if bpy:
    import json
    from mathutils import Matrix as M, Vector as V
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 12
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .68, .80, 1); b.inputs[1].default_value = 1.25
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    def light(p, e, s, c): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (-V(p)).to_track_quat('-Z', 'Y').to_euler()
    light((9, -6, 8), 2600, 5, (1, .97, .92)); light((8, 7, -2), 1100, 6, (.75, .84, 1)); light((-5, -2, 9), 1800, 5, (1, 1, 1)); light((12, 0, 0), 500, 9, (1, 1, 1))
    for name in sys.argv[sys.argv.index('--') + 1:]:
        with bpy.data.libraries.load(G + name + '.blend') as (f, t): t.objects = [name]
        o = t.objects[0]; sc.collection.objects.link(o); J = json.load(open(G + name + '.json')); m = bpy.data.materials.new('g'); m.use_nodes = True; nt = m.node_tree; p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); K = nt.links.new
        def im(ch, nc=True): x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f'{G}{name}_{ch}.png'); x.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return x.outputs[0]
        c = im('Color', False); ga = nt.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value = .72; K(c, ga.inputs[0]); K(ga.outputs[0], p.inputs['Base Color']); me = nt.nodes.new('ShaderNodeMath'); me.operation = 'MULTIPLY'; me.inputs[1].default_value = .75; K(im('Metalness'), me.inputs[0]); K(me.outputs[0], p.inputs['Metallic']); K(im('Roughness'), p.inputs['Roughness']); nm = nt.nodes.new('ShaderNodeNormalMap'); K(im('Normal'), nm.inputs['Color']); K(nm.outputs[0], p.inputs['Normal'])
        if J['emis'] > .02: K(c, p.inputs['Emission Color']); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = min(J['emis'], 1.5); K(im('Emissive'), k.inputs[0]); K(k.outputs[0], p.inputs['Emission Strength'])
        o.data.materials.clear(); o.data.materials.append(m); ctr = V([(a + b_) / 2 for a, b_ in zip(J['lo'], J['hi'])]); o.matrix_world = M.Rotation(math.radians(-45), 4, 'X') @ M.Translation(-ctr); bpy.context.view_layer.update()
        P = [o.matrix_world @ v.co for v in o.data.vertices]; ys, zs = [q.y for q in P], [q.z for q in P]; cy, cz = (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2; cam.data.ortho_scale = max(max(ys) - min(ys), max(zs) - min(zs)) * 1.12; cam.location = (30, cy, cz); cam.rotation_euler = (math.pi / 2, 0, math.pi / 2); cam.data.clip_end = 100
        sc.render.filepath = f'{O}raw_{name}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); print('ICON', name, flush=True)
else:
    import numpy as np
    from PIL import Image, ImageFilter
    FX = 'D:/god/exports/weapons/fx/w3fx_'; GL = {'cinderbrand': (255, 104, 24), 'frostwing_rapier': (96, 196, 255), 'battle_axe': (226, 232, 255)}
    def dil(a, r): return np.asarray(Image.fromarray(a).filter(ImageFilter.MaxFilter(r * 2 + 1)).filter(ImageFilter.GaussianBlur(1.6)))
    def outline(i, r=9, c=(18, 14, 24)): a = np.asarray(i)[..., 3]; e = Image.fromarray(np.dstack([np.full(a.shape, v, 'u1') for v in c] + [dil(a, r)])); e.alpha_composite(i); return e
    def cell(n, k): c = Image.open(f'{FX}{n}.png').convert('RGBA'); return c.crop((k % 4 * 256, k // 4 * 256, k % 4 * 256 + 256, k // 4 * 256 + 256))
    PT = [(.20, .30, .17, 20, 0), (.36, .16, .12, 70, 2), (.55, .12, .09, -30, 5), (.13, .52, .10, -60, 14), (.80, .52, .15, 40, 1), (.88, .34, .09, 110, 3), (.66, .74, .13, -20, 15), (.47, .88, .09, 80, 4), (.33, .40, .07, 15, 6), (.74, .64, .07, -75, 11)]
    for name in sys.argv[1:]:
        i = Image.open(f'{O}raw_{name}.png').convert('RGBA'); a = np.asarray(i).astype('f4'); rgb = a[..., :3] / 255; rgb = np.clip(rgb ** .88 * 1.06, 0, 1); i = Image.fromarray(np.dstack([rgb * 255, a[..., 3]]).astype('u1')); base = outline(i); base.resize((512, 512), Image.LANCZOS).save(f'{O}icon_{name}.png')
        if name.endswith('_legendary'):
            w = name[:-10]; al = np.asarray(base)[..., 3]; g = np.maximum(np.asarray(Image.fromarray(dil(al, 10)).filter(ImageFilter.GaussianBlur(26))).astype('f4') * .95, np.asarray(Image.fromarray(dil(al, 5)).filter(ImageFilter.GaussianBlur(9))).astype('f4')); o = Image.fromarray(np.dstack([np.full(al.shape, v, 'u1') for v in GL[w]] + [np.clip(g, 0, 255).astype('u1')])); o.alpha_composite(base)
            for q, (x, y, s, r, k) in enumerate(PT):
                n = {'cinderbrand': 'ash', 'frostwing_rapier': 'frostfly' if q in (0, 4, 6, 1) else 'sliver', 'battle_axe': 'sliver'}[w]; s = int(1024 * s * (1.25 if n == 'frostfly' else 1.)); k = {'frostfly': (0, 3, 13, 15)[q % 4], 'sliver': (1, 2, 0, 15)[q % 4]}.get(n, (0, 2, 7, 9, 14)[q % 5]); f = cell(n, k)
                if n == 'sliver' and w == 'frostwing_rapier': z = np.asarray(f).astype('f4'); z[..., :3] *= (.62, .88, 1.); f = Image.fromarray(z.astype('u1'))
                f = f.rotate(r if n != 'frostfly' else r * .5, Image.BICUBIC, expand=True); f = f.resize((s, s), Image.LANCZOS); f = outline(f, 4) if n != 'ash' else f; o.alpha_composite(f, (int(np.clip(x * 1024 - s / 2, 0, 1024 - s)), int(np.clip(y * 1024 - s / 2, 0, 1024 - s))))
            o.resize((512, 512), Image.LANCZOS).save(f'{O}icon_{w}_deicide.png')
        print('icon', name)
