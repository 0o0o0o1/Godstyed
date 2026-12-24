# 구운 게임용 무기를 견본과 같은 카메라·조명으로 그리기 (비교용).   V=<0 앞|1 옆|2 비스듬|3 확대> blender -b --factory-startup -P game_view.py -- <one_ember|one_rapier|sword_axe> <코드 단계> <구운 이름> <나올 png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); B_ = sys.argv[sys.argv.index('--') + 1:]; SRC, NAME = B_[0], B_[2]; GD = 'D:/god/exports/weapons/game/'
sys.argv = [sys.argv[0], '--', B_[1], 'preview', B_[3]] + B_[4:]; __file__ = os.path.join(HERE, SRC + '.py'); SRCT_ = open(__file__, encoding='utf-8').read(); AXS_ = open(os.path.join(HERE, 'sword_axe.py'), encoding='utf-8').read()
exec(AXS_.split("\n\ndef axe_1():")[0]); AF_ = max(LONG.values()) if SRC == 'sword_axe' else 0; T_ = "M = Matrix() if VW == 0" + AXS_.split("\nM = Matrix() if VW == 0")[1]
if SRC == 'one_ember': exec('import re'); L_ = SRCT_.split("\nfor a, b in (")[1].split(")): assert LT.count")[0]; R_ = eval('(' + L_ + '),)')
elif SRC == 'one_rapier': R_ = (("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3"), ("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'2.6,4.6'"))
else: R_ = ()
for a, b in R_: assert T_.count(a) == 1, a; T_ = T_.replace(a, b)
with bpy.data.libraries.load(GD + NAME + '.blend') as (f, t): t.objects = [NAME]
o = t.objects[0]; bpy.context.scene.collection.objects.link(o); K.OBJ[:] = [[o, 'game', 'Weapon']]
def make(_):
    m = bpy.data.materials.new('G'); m.use_nodes = True; nt = m.node_tree; p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); J = __import__('json').load(open(GD + NAME + '.json'))
    def im(ch, nc=True): x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f'{GD}{NAME}_{ch}.png'); x.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return x.outputs[0]
    c = im('Color', False); nt.links.new(c, p.inputs['Base Color']); nt.links.new(im('Metalness'), p.inputs['Metallic']); nt.links.new(im('Roughness'), p.inputs['Roughness']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im('Normal'), nm.inputs['Color']); nt.links.new(nm.outputs[0], p.inputs['Normal'])
    if J['emis'] > .02: nt.links.new(c, p.inputs['Emission Color']); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = float(os.environ.get('ES', J['emis'])); nt.links.new(im('Emissive'), k.inputs[0]); nt.links.new(k.outputs[0], p.inputs['Emission Strength'])
    ge, tr, mx, ou = (nt.nodes.new(k) for k in ('ShaderNodeNewGeometry', 'ShaderNodeBsdfTransparent', 'ShaderNodeMixShader', 'ShaderNodeOutputMaterial')); ou.is_active_output = True; nt.links.new(ge.outputs['Backfacing'], mx.inputs[0]); nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])      # 로블록스처럼 뒤집힌 면은 안 보이게
    return dict(mat=m)
wmat.make = make; exec(T_)
