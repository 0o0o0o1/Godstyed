# 무기 재질 (Cycles 절차 무늬 → 나중에 구움). 재질마다 color/metal/rough/bump 를 만들고, 모서리 닳음(베벨 노드)·틈 때(AO)를 공통으로 입힌다.
import bpy
from mathutils import Vector as V


class N:
    def __init__(s, mat): s.t = mat.node_tree; s.n = s.t.nodes; s.l = s.t.links; s.c = {}
    def new(s, typ, **k):
        n = s.n.new(typ)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def link(s, a, b):
        if hasattr(a, 'node'): s.l.new(a, b)
        elif hasattr(b, 'default_value'):
            try: b.default_value = a
            except Exception: b.default_value = (*a, 1)
    def m(s, op, a, b=0., c=0., clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.link(v, n.inputs[i])
        return n.outputs[0]
    def add(s, a, b): return s.m('ADD', a, b)
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def sub(s, a, b): return s.m('SUBTRACT', a, b)
    def mx(s, a, b): return s.m('MAXIMUM', a, b)
    def st(s, x, lo, hi):                                       # 부드러운 문턱 0..1
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.link(x, n.inputs[0]); n.inputs[1].default_value = lo; n.inputs[2].default_value = hi; return n.outputs[0]
    def mix(s, f, a, b):
        n = s.new('ShaderNodeMix', data_type='RGBA'); s.link(f, n.inputs[0]); s.link(a, n.inputs[6]); s.link(b, n.inputs[7]); return n.outputs[2]
    def mixf(s, f, a, b):
        n = s.new('ShaderNodeMix', data_type='FLOAT'); s.link(f, n.inputs[0]); s.link(a, n.inputs[2]); s.link(b, n.inputs[3]); return n.outputs[0]
    def pos(s, sc=(1, 1, 1), off=(0, 0, 0), rot=(0, 0, 0)):
        k = ('p', sc, off, rot)
        if k not in s.c:
            g = s.new('ShaderNodeNewGeometry'); m = s.new('ShaderNodeMapping'); s.l.new(g.outputs['Position'], m.inputs[0]); m.vector_type = 'TEXTURE' if any(rot) else 'POINT'; m.inputs[3].default_value = tuple(1 / q for q in sc) if any(rot) else sc; m.inputs[1].default_value = off; m.inputs[2].default_value = rot; s.c[k] = m.outputs[0]
        return s.c[k]
    def noise(s, scale, det=4, rough=.55, sc=(1, 1, 1), off=(0, 0, 0), dist=0., rot=(0, 0, 0)):
        n = s.new('ShaderNodeTexNoise'); s.l.new(s.pos(sc, off, rot), n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; return n.outputs[0]
    def voro(s, scale, sc=(1, 1, 1), feat='F1', off=(0, 0, 0)):
        n = s.new('ShaderNodeTexVoronoi', feature=feat); s.l.new(s.pos(sc, off), n.inputs['Vector']); n.inputs['Scale'].default_value = scale; return n.outputs[0]
    def edge(s, r=.02):                                         # 0..1 모서리
        if ('e', r) not in s.c:
            b = s.new('ShaderNodeBevel', samples=6); b.inputs[0].default_value = r; g = s.new('ShaderNodeNewGeometry'); d = s.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); s.l.new(b.outputs[0], d.inputs[0]); s.l.new(g.outputs['Normal'], d.inputs[1]); s.c['e', r] = s.sub(1., d.outputs['Value'])
        return s.c['e', r]
    def ao(s, dist=.12):
        if ('a', dist) not in s.c:
            a = s.new('ShaderNodeAmbientOcclusion', samples=8); a.inputs['Distance'].default_value = dist; s.c['a', dist] = a.outputs['AO']
        return s.c['a', dist]
    def xyz(s):
        if 'x' not in s.c: g = s.new('ShaderNodeNewGeometry'); x = s.new('ShaderNodeSeparateXYZ'); s.l.new(g.outputs['Position'], x.inputs[0]); s.c['x'] = x.outputs
        return s.c['x']
    def uvx(s): return s.xyz()


def metal(n, base, base2, rough, rust, wear=.8, scratch=.6, grime=.7, pit=.5, bright=(.56, .55, .53), rustc=((.036, .018, .012), (.105, .048, .024), (.185, .092, .044)), brush=0., metalness=1.):
    # 큰 얼룩 → 녹 → 모서리 닳음 → 틈 때 순서. rust 0..1 = 녹 덮는 정도
    big = n.noise(1.7, 5, .6, off=(3, 1, 7)); mid = n.noise(6, 6, .62, off=(9, 4, 2)); fine = n.noise(38, 3, .6)
    e = n.st(n.add(n.edge(.022), n.mul(n.sub(mid, .5), .16)), .035, .16); cav = n.sub(1., n.ao(.11))
    r = n.add(n.add(n.mul(big, .62), n.mul(mid, .50)), n.add(n.mul(cav, .38), n.mul(e, -.24))); th = .98 - rust * .72; rm = n.st(r, th, th + .10); rm2 = n.st(r, th + .04, th + .30)
    sc = n.mx(n.st(n.noise(3.2, 2, .5, sc=(14, 26, .55), off=(1, 2, 3), rot=(.62, 0, 0)), .69, .75), n.st(n.noise(2.7, 2, .5, sc=(14, 30, .5), off=(4, 7, 5), rot=(-1.05, 0, 0)), .70, .76)) if scratch else 0.
    c = n.mix(n.st(big, .32, .68), base, base2); c = n.mix(n.mul(n.st(mid, .35, .75), .35), c, tuple(x * .55 for x in base)); c = n.mix(n.mul(sc, .30 * scratch), c, bright)
    if brush: g = n.noise(9, 3, .7, sc=(1, .35, 14)); c = n.mix(n.mul(n.st(g, .3, .7), .30 * brush), c, tuple(x * .62 for x in base)); 
    c = n.mix(n.mul(e, wear), c, bright)
    rc = n.mix(n.st(n.noise(9, 5, .65, off=(5, 5, 5)), .30, .62), rustc[0], rustc[1]); rc = n.mix(n.mul(n.st(n.noise(21, 4, .6, off=(2, 8, 1)), .52, .74), .75), rc, rustc[2]); c = n.mix(n.mul(rm, .94), c, rc)
    gr = n.mul(n.st(n.add(cav, n.mul(n.sub(mid, .5), .5)), .22, .85), grime); c = n.mix(gr, c, (.018, .015, .012))
    met = n.mul(n.mixf(gr, n.mixf(rm, metalness, .06), .15), 1.); ro = n.mixf(n.mul(e, wear), n.add(rough, n.mul(n.sub(mid, .5), .30)), rough * .72); ro = n.mixf(rm, ro, n.mixf(rm2, .72, .93)); ro = n.mixf(gr, ro, .9)
    h = n.add(n.mul(rm, n.add(.35, n.mul(n.noise(26, 5, .7), .9))), n.add(n.mul(n.mul(n.st(n.voro(22), .05, .28), n.st(n.noise(3.1, 4, .6, off=(6, 2, 9)), .50, .66)), .55 * pit), n.add(n.mul(sc, -.22), n.mul(fine, .10))))
    return c, met, ro, h, .012


def cloth(n, a, b, weave=150, dirt=.8, stain=(.05, .035, .022), rough=.95):
    x = n.xyz(); w = n.m('SINE', n.mul(n.add(x['Z'], n.mul(x['Y'], .4)), weave)); w2 = n.m('SINE', n.mul(n.add(x['Y'], n.mul(x['X'], 1.)), weave * 1.1)); wv = n.mul(n.add(n.mul(w, w2), 1.), .5)
    big = n.noise(3.5, 5, .6, off=(4, 4, 1)); mid = n.noise(12, 4, .6); cav = n.sub(1., n.ao(.07)); c = n.mix(n.st(big, .3, .7), a, b); c = n.mix(n.mul(wv, .22), c, tuple(q * .5 for q in a)); c = n.mix(n.mul(n.st(n.add(mid, n.mul(big, .5)), .62, 1.), dirt), c, stain); c = n.mix(n.mul(n.st(cav, .1, .75), .85), c, tuple(q * .25 for q in stain))
    c = n.mix(n.mul(n.st(n.edge(.02), .04, .2), .35), c, tuple(min(1, q * 1.7) for q in b)); return c, 0., rough, n.add(n.mul(wv, .6), n.mul(mid, .6)), .006


def leather(n, a, b, rough=.62):
    big = n.noise(3, 5, .6); mid = n.noise(14, 5, .65); cr = n.st(n.voro(34, feat='DISTANCE_TO_EDGE'), .0, .09); cav = n.sub(1., n.ao(.07)); e = n.st(n.add(n.edge(.02), n.mul(n.sub(mid, .5), .1)), .04, .17)
    c = n.mix(n.st(big, .3, .7), a, b); c = n.mix(n.mul(n.sub(1., cr), .35), c, tuple(q * .35 for q in a)); c = n.mix(n.mul(e, .55), c, tuple(min(1, q * 2.3 + .02) for q in b)); c = n.mix(n.mul(n.st(cav, .12, .8), .85), c, (.010, .007, .005)); return c, 0., n.add(rough, n.mul(n.sub(mid, .5), .35)), n.add(n.mul(cr, .5), n.mul(mid, .5)), .006


def boneish(n, a, b, dark, rough=.55, streak=9.):
    x = n.xyz(); big = n.noise(2.6, 5, .6); st = n.noise(streak, 5, .65, sc=(2.2, 2.2, .45), dist=.4); cr = n.st(n.noise(11, 5, .7, sc=(3, 3, .5)), .60, .66); cav = n.sub(1., n.ao(.10)); e = n.st(n.edge(.03), .04, .2)
    c = n.mix(n.st(st, .3, .7), a, b); c = n.mix(n.mul(n.st(big, .45, .75), .6), c, dark); c = n.mix(n.mul(cr, .55), c, tuple(q * .3 for q in dark)); c = n.mix(n.mul(n.st(cav, .1, .7), .9), c, tuple(q * .22 for q in dark)); c = n.mix(n.mul(e, .35), c, tuple(min(1, q * 1.25) for q in b)); return c, 0., n.add(rough, n.mul(n.sub(st, .5), .4)), n.add(n.mul(st, .8), n.mul(cr, -.7)), .012


def paint(n, base, stripe, amt=.5, stripes=True):                              # 도로 표지판을 잘라 낸 판: 벗겨진 흰 칠 + 검은 줄
    c0, m0, r0, h0, _ = metal(n, (.20, .195, .19), (.13, .128, .125), .5, .45); x = n.xyz(); d = n.m('FRACT', n.mul(n.add(x['Z'], n.mul(x['Y'], 1.)), 2.3)); s = n.st(d, .48, .50); s = n.mul(s, n.sub(1., n.st(d, .98, 1.)))
    pc = n.mix(s if stripes else n.mul(n.st(n.noise(2.2, 4), .4, .7), .5), base, stripe); pc = n.mix(n.mul(n.st(n.noise(5, 5, .6), .4, .8), .5), pc, tuple(q * .45 for q in base)); ch = n.add(n.add(n.mul(n.noise(4.5, 6, .68, off=(7, 7, 7)), .8), n.mul(n.edge(.035), -1.2)), n.mul(n.noise(17, 5, .6), .35)); k = n.st(ch, .60 - amt * .25, .63 - amt * .25)
    k = n.mul(k, n.sub(1., n.st(n.sub(1., n.ao(.09)), .3, .8))); return n.mix(k, c0, pc), n.mixf(k, m0, 0.), n.mixf(k, r0, .58), n.add(n.mul(k, .8), n.mul(h0, .6)), .010


def blood(n, o, amt, zc=5.2):                                    # 마른 피: 날과 칼끝 쪽에만 엉겨 붙음
    c, m, r, h, b = o; x = n.xyz(); g = n.add(n.add(n.mul(n.noise(2.3, 3, .5, off=(8, 3, 5), sc=(1, 1, .45)), .66), n.mul(n.noise(8, 7, .72, sc=(1, 1, .45), dist=.6), .58)), n.mul(n.st(x['Z'], 1., 7.), .10)); k = n.st(g, .86 - amt * .2, .885 - amt * .2)
    k = n.mul(k, n.st(n.noise(17, 5, .65), .30, .55)); return n.mix(n.mul(k, .80), c, (.0135, .0048, .0040)), n.mixf(k, m, .25), n.mixf(k, r, .80), h, b      # 마른 얼룩: 어둡고 광택 없음


def game(n, dark, mid, light, deep=(.010, .012, .018), rough=.36, met=.8, grad=(1., 6.8, .45), cuts=.8, patch=None, patchamt=.5, facet=1., edge=1.):
    # 게임 느낌: 자잘한 무늬 없이 넓은 붓질 2단 + 아래→위 밝아짐 + 굵고 또렷한 밝은 모서리 + 색 있는 그늘
    x = n.xyz(); br = n.noise(1.5, 2, .45, off=(3, 7, 1), dist=1.2); g = n.mul(n.st(x['Z'], grad[0], grad[1]), grad[2]); c = n.mix(n.m('MINIMUM', n.add(n.mul(n.st(br, .34, .66), .34), g), 1.), dark, mid)
    big = n.noise(3.4, 2, .5, off=(1, 1, 4), dist=.8); c = n.mix(n.mul(n.st(big, .56, .70), .16), c, tuple(q * .62 for q in dark)); r = rough
    if patch: pm = n.mul(n.st(n.add(n.noise(1.7, 3, .5, off=(9, 2, 6), dist=.9), n.mul(n.sub(.5, n.ao(.3)), .25)), .66 - patchamt * .25, .685 - patchamt * .25), 1.); pc = n.mix(n.st(n.noise(4., 2, .5, off=(2, 5, 5)), .45, .55), patch[0], patch[1]); c = n.mix(pm, c, pc); r = n.mixf(pm, r, .75); met = n.mixf(pm, met, .15)
    if cuts: sl = n.mx(n.st(n.noise(1.5, 1, .3, sc=(5, 9, .42), off=(1, 2, 3), rot=(.75, 0, 0)), .735, .750), n.st(n.noise(1.3, 1, .3, sc=(5, 9, .40), off=(4, 7, 5), rot=(-.95, 0, 0)), .745, .760)); c = n.mix(n.mul(sl, .65 * cuts), c, light)
    else: sl = 0.
    w = n.mul(n.sub(n.noise(5., 2, .5, off=(2, 2, 2)), .5), .10); e = n.mul(n.st(n.add(n.edge(.045), w), .055, .11), edge); cav = n.st(n.sub(1., n.ao(.22)), .18, .85); c = n.mix(n.mul(cav, .85), c, deep); c = n.mix(n.mul(e, .92), c, light)
    h = n.add(n.mul(n.voro(2.6, sc=(1, 1, .7)), .9 * facet), n.mul(sl, -.5)); return c, n.mixf(cav, met, .3), n.mixf(e, n.mixf(cav, r, .8), rough * .8), h, .035


def gsoft(n, dark, mid, light, deep=(.012, .007, .005), rough=.72, grad=None, axis='Z', stripe=0.):      # 가죽·천·뼈: 부드러운 그라데이션 + 밝은 능선
    x = n.xyz(); br = n.noise(2.2, 2, .45, off=(5, 3, 2), dist=1.0); c = n.mix(n.st(br, .40, .60), dark, mid)
    if grad: c = n.mix(n.st(n.add(x[axis], n.mul(n.sub(br, .5), .5)), grad[0], grad[1]), grad[2], c)
    if stripe: c = n.mix(n.mul(n.st(n.noise(3., 2, .5, sc=(3., 3., .35), off=(1, 4, 2), dist=.5), .56, .62), stripe), c, tuple(q * .6 for q in dark))
    e = n.st(n.edge(.05), .05, .16); cav = n.st(n.sub(1., n.ao(.16)), .12, .80); c = n.mix(n.mul(cav, .88), c, deep); c = n.mix(n.mul(e, .7), c, light); return c, 0., n.mixf(e, rough, rough * .8), n.mul(br, .6), .02


def hazard(n):
    c, m, r, h, b = game(n, (.10, .11, .13), (.17, .18, .21), (.62, .64, .68)); x = n.xyz(); d = n.m('FRACT', n.mul(n.add(x['Z'], n.mul(x['Y'], 1.1)), 1.55)); s = n.mul(n.st(d, .47, .49), n.sub(1., n.st(d, .98, 1.))); pc = n.mix(s, (.62, .37, .045), (.030, .030, .034)); k = n.sub(1., n.st(n.add(n.noise(2.4, 3, .55, off=(7, 7, 7), dist=.8), n.mul(n.edge(.06), 1.6)), .60, .625))
    cav = n.st(n.sub(1., n.ao(.22)), .18, .85); pc = n.mix(n.mul(cav, .8), pc, (.03, .015, .006)); return n.mix(k, c, pc), n.mixf(k, m, 0.), n.mixf(k, r, .55), n.add(h, n.mul(k, .35)), .025


def sharp(n, c0, c1, light, rough=.24, met=1., lines='z', la=.35, hair=.5, grad=(.7, 5.8, .35), scr=.25, tint=None):
    # 날카로운 검: 깨끗한 강철, 가는 숫돌 결(lines = 결이 달리는 방향), 실 같은 모서리 빛만. 얼룩·두꺼운 테두리 없음
    x = n.xyz(); g = n.noise(7., 3, .6, sc=(2, .5, 11) if lines == 'y' else (4, 13, .22), off=(2, 5, 1)); b = n.noise(1.1, 2, .4, off=(4, 1, 8)); f = n.m('MINIMUM', n.add(n.mul(n.st(g, .30, .70), la), n.add(n.mul(n.st(b, .35, .65), .22), n.mul(n.st(x['Z'], grad[0], grad[1]), grad[2]))), 1.)
    c = n.mix(f, c0, c1)
    if tint: c = n.mix(n.mul(n.st(n.add(n.noise(1.6, 3, .5, off=(8, 3, 3)), n.mul(n.sub(1., n.ao(.2)), .3)), .52, .70), tint[1]), c, tint[0])
    s = n.mul(n.mx(n.st(n.noise(2.2, 1, .3, sc=(6, 14, .5), off=(1, 2, 3), rot=(.55, 0, 0)), .755, .765), n.st(n.noise(2., 1, .3, sc=(6, 14, .5), off=(4, 7, 5), rot=(-.8, 0, 0)), .76, .77)), scr); c = n.mix(s, c, light)
    c = n.mix(n.mul(n.st(n.edge(.007), .05, .20), hair), c, light); return c, met, n.add(n.mixf(n.st(g, .3, .7), rough, rough * 1.35), 0.), n.mul(g, .5), .003



def field(n, c0, c1, light, rough=.32, met=1., lines='z', cloud=.6, la=.25, hair=.5, wear=.3, stain=None, scr=.3):
    # 예전 커먼·언커먼과 같은 결: 은은한 은빛 날 / 검게 태운 강철. 넓은 흐린 구름 + 가는 결 + 모서리만 살짝 닳음
    x = n.xyz(); b = n.noise(2.1, 4, .55, sc=(1, 1.6, .55), off=(4, 1, 8), dist=.4); g = n.noise(8., 3, .6, sc=(2, .6, 9) if lines == 'y' else (4, 11, .25), off=(2, 5, 1)); f = n.m('MINIMUM', n.add(n.mul(n.st(b, .32, .68), cloud), n.mul(n.st(g, .30, .70), la)), 1.); c = n.mix(f, c0, c1)
    if stain: c = n.mix(n.mul(n.st(n.add(n.noise(2.8, 4, .6, off=(7, 3, 1)), n.mul(n.sub(1., n.ao(.15)), .35)), .54, .74), stain[1]), c, stain[0])
    s = n.mul(n.mx(n.st(n.noise(2.4, 1, .3, sc=(6, 16, .6), off=(1, 2, 3), rot=(.5, 0, 0)), .745, .757), n.st(n.noise(2.2, 1, .3, sc=(6, 16, .6), off=(4, 7, 5), rot=(-.75, 0, 0)), .75, .762)), scr); c = n.mix(s, c, light)
    m = n.noise(9., 3, .55, off=(3, 3, 9)); e = n.st(n.add(n.edge(.012), n.mul(n.sub(m, .5), .16)), .05, .17); c = n.mix(n.mul(e, hair), c, light); cv = n.st(n.sub(1., n.ao(.10)), .25, .9); c = n.mix(n.mul(cv, .6), c, (.006, .005, .004))
    return c, met, n.add(n.mixf(f, rough * 1.25, rough), n.mul(cv, .2)), n.add(n.mul(g, .4), n.mul(m, wear)), .003


def horn(n):       # 짐승 뿔: 뿌리는 검고 끝으로 갈수록 바랜 뼈색, 길이 결과 때 낀 골
    x = n.xyz(); b = n.noise(1.6, 3, .5, off=(2, 7, 1)); g = n.noise(7., 3, .6, sc=(3, 3, .5), off=(5, 1, 4)); c = n.mix(n.st(n.add(x['Z'], n.mul(n.sub(b, .5), 1.1)), 1.7, 4.2), (.026, .019, .015), (.400, .335, .250))
    c = n.mix(n.mul(n.st(g, .46, .70), .55), c, (.018, .012, .009)); c = n.mix(n.mul(n.st(n.sub(1., n.ao(.12)), .15, .8), .8), c, (.008, .006, .005)); return c, 0., n.mixf(n.st(g, .4, .7), .40, .58), n.mul(g, .6), .008


def cells(n, scale, off=(0, 0, 0), sc=(1, 1, 1)):                    # 보로노이 칸마다 다른 밝기 (붓으로 나눠 칠한 면 느낌)
    v = n.new('ShaderNodeTexVoronoi'); n.l.new(n.pos(sc, off), v.inputs['Vector']); v.inputs['Scale'].default_value = scale; q = n.new('ShaderNodeSeparateColor'); n.l.new(v.outputs['Color'], q.inputs[0]); return q.outputs[0]


def paint_dir(n, lo=-.55, hi=.90):                                 # 손으로 칠한 듯한 명암: 위·왼쪽을 보는 면은 밝고 아래를 보는 면은 어둡게 (색에 구움)
    g = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.l.new(g.outputs['Normal'], d.inputs[0]); d.inputs[1].default_value = (.42, -.45, .79); return n.st(d.outputs['Value'], lo, hi)


def chip(n, dark, mid, light, deep, rough=.52, met=.30, crack=1., e0=.017):     # 깨져 나간 검은 돌쇠: 각진 면마다 밝기가 다르고, 금은 아주 드물게, 모서리는 가는 밝은 줄
    a = cells(n, 4.6, (3, 1, 2)); b = cells(n, 10., (1, 5, 4)); w = n.noise(2.4, 3, .55, off=(6, 2, 1), dist=.6); f = n.add(n.add(n.mul(a, .34), n.mul(b, .14)), n.add(n.mul(n.st(w, .35, .70), .20), n.mul(paint_dir(n), .42))); c = n.mix(n.m('MINIMUM', f, 1.), dark, mid)
    d = n.voro(4.6, feat='DISTANCE_TO_EDGE', off=(3, 1, 2)); k = n.mul(n.mul(n.sub(1., n.st(d, .006, .020)), n.st(n.noise(2.6, 2, .5, off=(8, 3, 5)), .60, .68)), crack); c = n.mix(n.mul(k, .75), c, deep)
    m = n.noise(11., 3, .55, off=(3, 3, 9)); e = n.st(n.add(n.edge(e0), n.mul(n.sub(m, .5), .05)), .030, .085); cv = n.st(n.sub(1., n.ao(.16)), .22, .92); c = n.mix(n.mul(cv, .86), c, deep); c = n.mix(n.mul(e, .85), c, light)
    return c, n.mixf(cv, met, .1), n.mixf(e, n.add(rough, n.mul(n.sub(b, .5), .16)), rough * .7), n.add(n.mul(a, .40), n.add(n.mul(k, -.9), n.mul(m, .22))), .008


def gilt(n, dk=(.030, .019, .014), md=(.190, .134, .098), lt=(.560, .450, .350), cv_=(.018, .010, .007)):       # 바랜 은금 테: 그늘진 면은 짙은 갈색, 빛 받는 면은 베이지, 능선은 크림빛 가는 줄
    b = n.noise(2.6, 3, .5, off=(3, 7, 1), dist=1.); a = cells(n, 6., (2, 4, 1)); f = n.add(n.mul(paint_dir(n, -.35, .95), .80), n.add(n.mul(n.sub(b, .5), .55), n.mul(n.sub(a, .5), .22))); c = n.mix(n.st(f, .0, .50), dk, md); c = n.mix(n.st(f, .42, .95), c, lt); m = n.noise(13., 3, .55, off=(3, 3, 9))
    cv = n.st(n.sub(1., n.ao(.16)), .14, .80); c = n.mix(n.mul(cv, .85), c, cv_); e = n.st(n.add(n.edge(.013), n.mul(n.sub(m, .5), .05)), .030, .085); c = n.mix(n.mul(e, .92), c, (1., .91, .78)); return c, n.mixf(cv, .55, .2), n.mixf(e, n.add(.38, n.mul(n.sub(b, .5), .2)), .26), n.add(n.mul(a, .30), n.mul(m, .3)), .006


def braid(n, k, f, two):       # 자루: 비스듬히 감은 검은 가죽끈 (two = 마름모로 엇갈려 감음)
    x = n.xyz(); t = n.mul(n.m('ARCTAN2', x['Y'], x['X']), k / 6.2832); z = n.mul(x['Z'], f); tri = lambda q: n.mul(n.m('ABSOLUTE', n.sub(n.m('FRACT', q), .5)), 2.); u = tri(n.add(t, z)); v = tri(n.sub(z, t)) if two else tri(n.add(n.mul(z, .5), n.mul(t, -1.))); h = n.m('MINIMUM', u, v) if two else n.m('MINIMUM', u, n.add(v, .06)); gr = n.sub(1., n.st(h, .05, .17)); hi = n.mul(n.st(h, .14, .22), n.sub(1., n.st(h, .24, .46)))
    b = n.noise(3., 3, .5, off=(2, 6, 1)); c = n.mix(n.mul(n.st(b, .30, .70), n.add(.35, n.mul(paint_dir(n), .65))), (.0085, .0068, .0068), (.036, .028, .027)); c = n.mix(n.mul(hi, .50), c, (.135, .104, .092)); c = n.mix(n.mul(gr, .95), c, (.002, .0015, .0015)); return c, 0., n.mixf(hi, .55, .42), n.add(n.st(h, .0, .34), n.mul(b, .1)), .028


def veins(n, scale, w, off=(0, 0, 0), sc=(1, 1, .45), amt=.5):        # 갈라진 틈으로 새는 빛줄기 0..1
    d = n.voro(scale, feat='DISTANCE_TO_EDGE', off=off, sc=sc); g = n.st(n.noise(1.9, 3, .55, off=(off[0] + 5, 2, off[2])), .62 - amt * .25, .74 - amt * .25); return n.mul(n.sub(1., n.st(d, w * .25, w)), g)


def pale(n):       # 옅은 유리 같은 칼날: 깎인 면마다 밝기가 다르고 그늘은 보랏빛, 모서리는 흰 줄
    a = cells(n, 3.4, (2, 1, 6), (1, 1, .55)); f = n.add(n.mul(paint_dir(n, -.7, .9), .55), n.add(n.mul(a, .30), n.mul(n.st(n.noise(2.2, 3, .5, off=(1, 4, 2), dist=.8), .35, .65), .25))); c = n.mix(n.st(f, .05, .55), (.180, .115, .400), (.560, .490, .720)); c = n.mix(n.st(f, .42, .90), c, (.95, .92, 1.)); v = veins(n, 2.6, .030, (3, 1, 2)); c = n.mix(n.mul(v, .5), c, (.45, .22, .95)); e = n.st(n.edge(.016), .03, .09); c = n.mix(n.mul(e, .9), c, (1., .97, 1.))
    cv = n.st(n.sub(1., n.ao(.2)), .3, .95); c = n.mix(n.mul(cv, .7), c, (.05, .02, .13)); return c, .25, .24, n.mul(a, .3), .006, n.mix(e, (.40, .20, .95), (.85, .75, 1.)), n.add(n.mul(v, .45), n.add(n.mul(e, .16), n.mul(cv, .08)))


def abyss(n, amt):   # 검은 결정 몸 + 새어 나오는 보랏빛 금
    r = chip(n, (.0050, .0036, .0085), (.040, .030, .058), (.46, .36, .62), (.0035, .002, .006), .40, .3, .5); v = veins(n, 2.1, .055, (4, 2, 1), amt=amt); v2 = veins(n, 4.4, .035, (1, 7, 3), amt=amt * .8); t = n.m('MINIMUM', n.add(v, n.mul(v2, .6)), 1.); return (*r, n.mix(n.st(t, .3, 1.), (.26, .045, 1.), (.80, .55, 1.)), n.mul(t, 1.5 * amt + .35))


def lit(n, lo, hi, s0, s1, a=None):   # 스스로 빛나는 결정: 정면은 희게, 가장자리는 짙은 보라
    w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; f = n.sub(1., n.st(w.outputs['Facing'], .05, .85)); g = n.st(n.noise(3.2, 4, .6, off=(2, 3, 5), dist=1.6), .35, .68); l_ = n.sub(1., n.st(n.m('ABSOLUTE', n.sub(n.noise(2.6, 3, .55, off=(7, 1, 2), dist=2.2), .5)), .004, .045)); k = n.m('MINIMUM', n.add(n.mul(n.m('POWER', f, 2.4), .62), n.add(n.mul(g, .12), n.mul(l_, .45))), 1.); e = n.st(n.edge(.014), .03, .10); k = n.mx(k, e); r = (n.mix(k, lo, hi), 0., .15, 0., 0., n.mix(k, lo, hi), n.mixf(k, s0, s1)); return r if a is None else (*r, a(n, g, e))


def silk(n):       # 보랏빛 불꽃 천: 가운데는 비치고 가장자리·길이 결은 밝음 (UV: x 길이, y 폭 0..1)
    t = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeSeparateXYZ'); n.l.new(t.outputs['UV'], q.inputs[0]); m = n.new('ShaderNodeMapping'); n.l.new(t.outputs['UV'], m.inputs[0]); m.inputs[3].default_value = (1.1, 3.4, 1); w = n.new('ShaderNodeTexNoise'); n.l.new(m.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 1.7; w.inputs['Detail'].default_value = 4; w.inputs['Distortion'].default_value = 1.3
    e = n.m('POWER', n.m('ABSOLUTE', n.sub(n.mul(q.outputs[1], 2.), 1.)), 5.); s = n.sub(1., n.st(n.m('ABSOLUTE', n.sub(w.outputs[0], .5)), .006, .050)); g = n.st(w.outputs[0], .36, .66); k = n.m('MINIMUM', n.add(n.mul(e, .85), n.add(n.mul(s, .34), n.mul(g, .20))), 1.); c = n.mix(k, (.050, .008, .230), (.560, .270, 1.)); return c, 0., .3, 0., 0., c, n.mixf(k, .55, 1.25), n.m('MINIMUM', n.add(.24, n.mul(k, .85)), 1.)


# ── 그레이트 소드 1~4단계 (2026-12-23 사용자: "ai티를 없애줘"): 다각형 얼룩·실금·자글자글한 점 없이, 넓고 차분한 명암이 모양을 따라가고 밝은 모서리는 군데군데 끊김
GL = dict(k=1., grad=(2.4, 8.6), zc=None, ns=1., bare=0.)      # 무기 크기에 맞추기: k = 모서리 줄 굵기 배, ns = 녹 무늬 크기, bare = 드러난 쇠 더하기, grad = 밝아지는 높이, zc = 녹이 몰리는 높이들 (None = 대검 가드)


def forge(n, dk, md, lt, hi, deep, rough=.42, met=.5, ew=.014, keep=.25, grad=0., k=(-.55, .95)):
    w = n.noise(.75, 2, .45, sc=(1.4, 1.4, .55), off=(3, 1, 7)); g = n.noise(2.2, 2, .5, sc=(4., 4., .14), off=(1, 6, 2)); f = n.add(n.mul(paint_dir(n, *k), .74), n.add(n.mul(n.st(w, .30, .70), .20), n.mul(n.st(g, .30, .70), .08)))
    if grad: f = n.add(f, n.mul(n.sub(n.st(n.xyz()['Z'], *GL['grad']), .5), grad))
    c = n.mix(n.st(f, .05, .58), dk, md); c = n.mix(n.st(f, .52, 1.02), c, lt); cv = n.st(n.sub(1., n.ao(.20)), .22, .92); c = n.mix(n.mul(cv, .86), c, deep)
    b = n.noise(1.5, 3, .55, off=(8, 2, 5)); e = n.mul(n.st(n.edge(ew * GL['k']), .03, .10), n.mixf(n.st(b, .44, .58), keep, 1.)); c = n.mix(n.mul(e, .88), c, hi); return c, n.mixf(cv, met, .1), n.mixf(e, n.add(rough, n.mul(n.sub(w, .5), .12)), rough * .7), n.mul(g, .25), .004


def oxide(n, more=0.):       # 1단계 녹: 가드·홈·이 빠진 자리에 짙은 녹딱지가 앉고, 날 가장자리로 갈수록 닳아 쇠가 드러남. 녹딱지 경계는 뜯긴 듯 또렷하고 안쪽은 차분
    w = n.noise(1.05 * GL['ns'], 4, .58, off=(2, 7, 1), dist=.5); w2 = n.noise(3.4 * GL['ns'], 5, .64, off=(4, 4, 1), dist=.3); d = n.noise(2.4 * GL['ns'], 3, .5, sc=(3.2, 3.2, .20), off=(1, 5, 2)); p = paint_dir(n, -.6, .9); cv = n.st(n.sub(1., n.ao(.30)), .10, .85); zg = n.sub(1., n.st(n.xyz()['Z'], 2.3, 5.4)) if GL['zc'] is None else n.sub(1., n.st(n.m('ABSOLUTE', n.sub(n.xyz()['Z'], GL['zc'])), .5, 3.)); rimw = n.st(n.edge(.075), .004, .075); r2 = n.sub(w2, .5)
    t = n.add(n.add(n.mul(w, .95), n.mul(r2, .62)), n.add(n.mul(cv, .28), n.add(n.mul(zg, .15), n.mul(n.sub(d, .5), .30)))); t = n.sub(n.add(t, more - GL['bare']), n.mul(rimw, .24)); m = n.st(t, .405, .445); thick = n.st(n.add(t, n.mul(r2, .35)), .600, .665)
    iron = n.mix(n.add(n.mul(p, .70), n.mul(n.st(w2, .3, .7), .30)), (.014, .0125, .0125), (.128, .116, .110)); f = n.add(n.mul(p, .55), n.mul(n.st(n.add(n.mul(w2, .6), n.mul(d, .4)), .34, .66), .45)); r = n.mix(n.st(f, .10, .85), (.034, .0092, .0050), (.200, .057, .0165)); crust = n.mix(n.st(f, .15, .95), (.0125, .0048, .0036), (.072, .0225, .0105)); lip = n.mul(n.st(t, .405, .44), n.sub(1., n.st(t, .45, .53)))
    r = n.mix(n.mul(lip, .60), r, (.315, .108, .0280)); r = n.mix(n.mul(thick, .90), r, crust); c = n.mix(m, iron, r); c = n.mix(n.mul(n.mul(n.st(t, .360, .400), n.sub(1., m)), .75), c, (.011, .0055, .0045)); c = n.mix(n.mul(n.st(cv, .30, 1.), .80), c, (.0070, .0032, .0026))
    e = n.mul(n.st(n.edge(.018 * GL['k']), .035, .11), n.st(n.noise(1.7, 3, .6, off=(6, 1, 4)), .42, .60)); c = n.mix(n.mul(e, .80), c, n.mix(m, (.50, .48, .46), (.36, .165, .070))); return c, n.mixf(m, .55, 0.), n.mixf(m, .42, .96), n.add(n.mul(m, .60), n.add(n.mul(w2, .85), n.mul(thick, .55))), .034


def frost(n, q):   # 대검 6단계 가시 날: 옅은 유리(pale)에 보랏빛을 q 만큼 더함
    r = list(pale(n)); r[0] = n.mix(q, r[0], (.25, .095, .82)); r[6] = n.add(r[6], q * .42); return tuple(r)


def deep_core(n):  # 대검 심: 거의 검은 결정에 가는 보랏빛 금만 드문드문
    r = chip(n, (.0040, .0028, .0075), (.034, .025, .052), (.42, .32, .60), (.0030, .0016, .006), .38, .3, .6); t = n.m('MINIMUM', n.add(n.mul(veins(n, 3.1, .022, (4, 2, 1), (1, 1, .32), .55), .8), n.mul(veins(n, 6.2, .020, (1, 7, 3), (1, 1, .40), .35), .5)), 1.); return (*r, n.mix(n.st(t, .3, 1.), (.17, .030, .95), (.46, .20, 1.)), n.mul(t, 1.35))


def red_core(n, amt=.55):  # 카타나: 검은 결정 몸에 핏빛 금 (대검 심의 붉은 짝)
    r = chip(n, (.0045, .0028, .0032), (.036, .025, .028), (.46, .36, .38), (.0030, .0014, .0018), .38, .3, .6); t = n.m('MINIMUM', n.add(n.mul(veins(n, 3.4, .024, (4, 2, 1), (1, 1, .30), amt), .9), n.mul(veins(n, 6.8, .022, (1, 7, 3), (1, 1, .38), amt * .7), .5)), 1.); return (*r, n.mix(n.st(t, .3, 1.), (.80, .006, .026), (1., .26, .20)), n.mul(t, 1.5))


def glowy(n, lo, hi, s):      # 무늬 없이 깎인 면마다만 밝기가 다른 스스로 빛나는 결정
    f = n.st(n.add(n.mul(paint_dir(n, -.7, .9), .75), n.mul(n.st(n.noise(1.1, 2, .5, sc=(1.2, 1.2, .4), off=(3, 2, 6)), .3, .7), .30)), .05, .95); c = n.mix(f, lo, hi); return c, .1, .28, 0., 0., c, s


def red_pale(n):   # 카타나: 얼룩진 은빛 강철 날, 그늘에만 붉은 기
    a = cells(n, 3.6, (2, 1, 6), (1, 1, .50)); f = n.add(n.mul(paint_dir(n, -.7, .9), .58), n.add(n.mul(a, .26), n.mul(n.st(n.noise(2.4, 3, .5, off=(1, 4, 2), dist=.8), .35, .65), .24))); c = n.mix(n.st(f, .05, .52), (.105, .060, .068), (.400, .372, .385)); c = n.mix(n.st(f, .44, .92), c, (.93, .92, .93)); e = n.st(n.edge(.014), .03, .09); c = n.mix(n.mul(e, .9), c, (1., .98, .97)); cv = n.st(n.sub(1., n.ao(.2)), .3, .95); c = n.mix(n.mul(cv, .75), c, (.060, .008, .014)); return c, .45, .25, n.mul(a, .3), .006, n.mix(e, (.5, .02, .04), (1., .80, .78)), n.mul(e, .10)


EM = dict(z=(1.6, 5.2), hot=1.)      # 속불이 가장 센 높이 (아래, 위) · 세기


def char(n):       # 숯이 된 뿌리: 결 따라 갈라진 검푸른 껍질, 솟은 결에는 잿빛 윤기, 갈라진 바닥은 새까맣고 붉은 잔불
    f1 = n.noise(5.5, 4, .60, sc=(1., 1., .13), off=(3, 1, 7), dist=.5); f2 = n.noise(16., 3, .60, sc=(1., 1., .10), off=(1, 6, 2), dist=.3); w = n.noise(1.6, 2, .5, off=(8, 2, 5)); cv = n.st(n.sub(1., n.ao(.055)), .16, .72); cv2 = n.st(n.sub(1., n.ao(.16)), .35, .95); f = n.add(n.mul(paint_dir(n, -.5, 1.), .50), n.add(n.mul(n.st(f1, .34, .68), .30), n.mul(n.st(f2, .35, .68), .26))); f = n.sub(f, n.mul(cv, .45))
    c = n.mix(n.st(f, .10, .58), (.0022, .0022, .0032), (.020, .021, .028)); c = n.mix(n.st(f, .50, .98), c, (.140, .144, .168)); e = n.mul(n.st(n.edge(.012), .03, .12), n.st(w, .30, .58)); c = n.mix(n.mul(e, .85), c, (.66, .67, .74)); c = n.mix(n.mul(cv, .90), c, (.0010, .0007, .0010))
    z = n.xyz()['Z']; m = n.mul(n.st(z, EM['z'][0] - .9, EM['z'][0]), n.sub(1., n.st(z, EM['z'][1], EM['z'][1] + 2.2))); g = n.mul(n.mul(n.st(cv2, .30, .90), n.st(n.noise(2.1, 3, .55, off=(4, 4, 1)), .42, .60)), n.mul(m, EM['hot'])); c = n.mix(n.mul(m, .10 * min(1., EM['hot'])), c, n.mix(n.st(f, .3, .9), (.040, .003, .006), (.30, .060, .075))); return c, n.mixf(cv, .45, .0), n.mixf(e, n.mixf(n.st(f, .3, .9), .66, .38), .28), n.add(n.mul(f1, .8), n.mul(f2, .75)), .026, n.mix(g, (.50, .002, .004), (1., .075, .012)), n.mul(g, .95)


def grain(n, dk, md, lt):    # 날 안쪽 면: 길이로 흐르는 결 + 물결처럼 겹친 밝고 어두운 층 (접어 두드린 쇠), 고르게 밋밋하지 않게
    a = n.noise(1.1, 3, .55, sc=(1., 1., .30), off=(2, 4, 1), dist=1.6); b = n.noise(9., 4, .62, sc=(1., 1., .035), off=(5, 1, 3), dist=.35); w = n.noise(3.2, 2, .5, sc=(1., 1., .16), off=(7, 3, 2), dist=2.2); f = n.add(n.mul(paint_dir(n, -.6, 1.), .34), n.add(n.mul(n.st(a, .34, .66), .34), n.add(n.mul(n.st(b, .36, .66), .20), n.mul(n.st(w, .47, .53), .16))))
    c = n.mix(n.st(f, .12, .56), dk, md); c = n.mix(n.st(f, .52, .96), c, lt); cv = n.st(n.sub(1., n.ao(.16)), .24, .85); c = n.mix(n.mul(cv, .8), c, tuple(v * .12 for v in dk)); return c, .55, n.mixf(n.st(b, .3, .7), .44, .28), n.add(n.mul(b, .6), n.mul(n.st(w, .47, .53), .25)), .008


def molten(n):     # 속불: 가장자리는 검붉고 가운데로 갈수록 노랗게 끓음. 식은 딱지가 떠 있음
    a = n.noise(2.6, 4, .58, sc=(1., 1., .42), off=(2, 3, 5), dist=.9); b = n.noise(8., 3, .6, sc=(1., 1., .5), off=(6, 1, 2), dist=.6); z = n.xyz()['Z']; m = n.mul(n.st(z, EM['z'][0] - 1.4, EM['z'][0]), n.sub(1., n.st(z, EM['z'][1] - 1.2, EM['z'][1] + 2.4))); t = n.mul(n.add(n.mul(m, .48), n.mul(n.st(a, .34, .68), .62)), n.st(n.ao(.17), .16, .80)); t = n.sub(t, n.mul(n.st(b, .54, .66), .28)); c = n.mix(n.st(t, .06, .46), (.16, .0012, .003), (1., .040, .006)); c = n.mix(n.st(t, .46, .92), c, (1., .32, .030)); return c, 0., .5, b, .02, c, n.mul(n.mixf(n.st(t, .05, .9), .55, 2.1), max(.12, EM['hot']))


def hotedge(n, q=1.):    # 달궈진 날: 검붉은 쇠에 결 따라 식은 줄, 날 끝과 껍질 곁이 더 뜨거움. q = 1 달궈짐 .. 0 식은 쇠
    a = n.noise(2.6, 4, .60, sc=(1., 1., .30), off=(5, 2, 1), dist=.7); b = n.noise(9., 4, .62, sc=(1., 1., .13), off=(2, 7, 4), dist=.6); e = n.st(n.edge(.016), .03, .12); cl = n.st(n.sub(1., n.ao(.14)), .22, .80); t = n.add(n.mul(n.st(a, .32, .70), .55), n.add(n.mul(cl, .40), n.mul(n.st(b, .36, .62), .30))); p = paint_dir(n, -.6, .95)
    c = n.mix(n.st(t, .15, .95), (.0085, .0028, .0042), (.150, .006, .014)); c = n.mix(n.mul(n.mul(p, n.st(b, .4, .62)), .30 + .40 * (1 - q)), c, (.26, .24 - .20 * q, .25 - .20 * q)); c = n.mix(n.mul(e, .85), c, (1., .50, .44)); em = n.mix(n.st(t, .35, 1.05), (.30, .0008, .006), (1., .030, .018)); return c, .55, .40, n.add(n.mul(a, .4), n.mul(b, .7)), .014, em, n.mul(n.mixf(n.st(t, .25, 1.), .10, 1.05), n.mul(q, n.add(.60, n.mul(e, .7))))


def eyeball(n):    # 칼날에 박힌 눈: 무늬 없이 가운데가 밝은 보랏빛
    w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .30; f = n.sub(1., n.st(w.outputs['Facing'], .02, .80)); c = n.mix(f, (.09, .013, .55), (.33, .14, 1.)); return c, 0., .12, 0., 0., c, n.mixf(f, .5, 1.2)


def lacquer(n):    # 자루: 검보라 옻칠
    b = n.noise(3., 3, .5, sc=(1, 1, .3), off=(2, 6, 1)); c = n.mix(n.mul(n.st(b, .3, .7), n.add(.3, n.mul(paint_dir(n), .7))), (.0055, .004, .009), (.050, .038, .068)); e = n.st(n.edge(.012), .03, .09); return n.mix(n.mul(e, .7), c, (.36, .28, .46)), .3, .26, n.mul(b, .1), .004


def ruby(n):       # 붉은 보석: 빛나지 않고 깎인 면마다 밝기만 다름
    ge = n.new('ShaderNodeNewGeometry'); dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; n.l.new(ge.outputs['True Normal'], dt.inputs[0]); dt.inputs[1].default_value = (.35, -.62, .70); c = n.mix(n.st(dt.outputs['Value'], -.45, .85), (.090, .002, .004), (.72, .020, .022)); return n.mix(n.mul(n.st(n.edge(.010), .04, .14), .55), c, (1., .36, .30)), 0., .12, 0., 0.


MATS = {
    'f_edge': lambda n: field(n, (.600, .600, .580), (.830, .830, .810), (.95, .95, .93), .34, lines='y', cloud=.55, la=.35, hair=.5, stain=((.20, .19, .175), .35)),
    'f_body': lambda n: field(n, (.0125, .0125, .0130), (.068, .067, .066), (.40, .40, .39), .36, cloud=.75, hair=.45),
    'f_steel': lambda n: field(n, (.022, .021, .0205), (.080, .076, .070), (.42, .40, .37), .44, hair=.8, scr=.55, stain=((.070, .038, .022), .5)),
    'f_black': lambda n: field(n, (.0075, .0075, .0085), (.034, .034, .037), (.34, .34, .36), .31, cloud=.75, hair=.45),
    'f_ring': lambda n: field(n, (.060, .060, .064), (.130, .130, .134), (.4, .4, .4), .34, hair=0, scr=0),
    'f_brass': lambda n: field(n, (.250, .135, .036), (.440, .265, .085), (.78, .58, .28), .33, hair=.5, la=.1, scr=.15, stain=((.080, .045, .018), .5)),
    'f_leather': lambda n: gsoft(n, (.058, .028, .014), (.115, .058, .030), (.24, .135, .075), (.010, .005, .003), .62),
    'f_leatherdk': lambda n: gsoft(n, (.014, .012, .0125), (.030, .026, .026), (.095, .082, .078), (.004, .003, .003), .56),
    'f_cord': lambda n: gsoft(n, (.026, .026, .027), (.055, .055, .056), (.14, .14, .14), (.006, .006, .006), .8),
    'f_red': lambda n: gsoft(n, (.070, .007, .006), (.130, .014, .011), (.24, .05, .04), (.012, .002, .002), .85),
    'f_horn': lambda n: horn(n),
    'f_flag': lambda n: gsoft(n, (.200, .180, .145), (.420, .385, .320), (.62, .58, .50), (.05, .035, .022), .92, stripe=.45),
    'f_cloth': lambda n: gsoft(n, (.360, .325, .265), (.500, .460, .385), (.68, .64, .56), (.05, .035, .022), .9),
    'h_stone': lambda n: chip(n, (.0075, .0064, .0070), (.058, .051, .053), (.62, .50, .40), (.006, .004, .0035)),
    'h_plate': lambda n: chip(n, (.028, .025, .027), (.235, .218, .224), (.86, .78, .68), (.022, .015, .012), .42, .4, .6),
    'h_trim': lambda n: gilt(n),
    'h_wrap': lambda n: braid(n, 2, 5.0, False),
    'h_quilt': lambda n: braid(n, 3, 4.8, True),
    'h_gem': lambda n: ruby(n),
    'v_trim': lambda n: gilt(n, (.070, .050, .072), (.340, .275, .268), (.820, .740, .690), (.022, .012, .030)),
    'v_blade': lambda n: pale(n),
    'v_core': lambda n: abyss(n, .45),
    'v_core2': lambda n: abyss(n, 1.),
    'v_lacq': lambda n: lacquer(n),
    'v_glow': lambda n: lit(n, (.20, .045, .90), (.46, .22, 1.), 1.0, 1.25),
    'v_glass': lambda n: frost(n, .72),
    'g_stone': lambda n: chip(n, (.012, .008, .015), (.088, .068, .106), (.74, .64, .90), (.005, .002, .009), .48, .25, 1.2),
    'g_trim': lambda n: gilt(n, (.052, .034, .070), (.310, .250, .318), (.88, .81, .92), (.016, .008, .030)),
    'g_core': lambda n: deep_core(n),
    'gl_rust': lambda n: oxide(n),
    'gl_rustdk': lambda n: oxide(n, .16),
    'gl_steel': lambda n: forge(n, (.040, .044, .053), (.170, .183, .208), (.400, .424, .468), (.86, .88, .92), (.012, .013, .017), .33, .55, grad=.30),
    'gl_edge': lambda n: forge(n, (.105, .115, .136), (.340, .363, .405), (.690, .715, .770), (.96, .97, 1.), (.030, .032, .040), .26, .55, keep=.8, grad=.25),
    'gl_dark': lambda n: forge(n, (.0085, .0088, .0105), (.046, .047, .054), (.115, .118, .135), (.31, .32, .36), (.003, .003, .004), .46, .45),
    'gl_iron': lambda n: forge(n, (.020, .018, .018), (.105, .095, .090), (.300, .275, .255), (.66, .62, .57), (.007, .006, .006), .40, .5),
    'gl_black': lambda n: forge(n, (.0052, .0055, .0078), (.030, .032, .042), (.092, .097, .122), (.40, .43, .52), (.0022, .0022, .0036), .40, .45),
    'gl_black2': lambda n: forge(n, (.0028, .0030, .0045), (.0145, .0155, .0215), (.046, .049, .064), (.42, .45, .55), (.0012, .0012, .0022), .40, .40),
    'x_black': lambda n: forge(n, (.0020, .0021, .0027), (.0088, .0092, .0115), (.030, .031, .037), (.50, .52, .57), (.0012, .0012, .0016), .38, .45),
    'x_edge': lambda n: forge(n, (.130, .139, .158), (.345, .364, .402), (.640, .662, .708), (.95, .97, 1.), (.030, .032, .038), .34, .55, keep=.85, grad=.2),
    'x_steel': lambda n: forge(n, (.050, .053, .061), (.190, .200, .222), (.450, .468, .505), (.90, .92, .95), (.012, .013, .016), .30, .55, grad=.25),
    'x_trim': lambda n: forge(n, (.020, .0195, .0205), (.098, .096, .099), (.330, .326, .328), (.84, .83, .81), (.007, .0065, .0065), .34, .55),
    'x_hide': lambda n: forge(n, (.0085, .0072, .0070), (.036, .029, .027), (.092, .077, .071), (.150, .125, .115), (.0025, .002, .002), .66, 0.),
    'gl_silver': lambda n: forge(n, (.028, .028, .035), (.165, .165, .188), (.500, .500, .545), (.90, .90, .95), (.009, .009, .013), .34, .55),
    'gl_silver4': lambda n: forge(n, (.026, .022, .034), (.150, .134, .176), (.470, .435, .530), (.88, .84, .95), (.009, .007, .014), .34, .5),
    'gl_edge4': lambda n: forge(n, (.090, .078, .150), (.320, .290, .435), (.690, .655, .820), (.96, .94, 1.), (.026, .020, .050), .26, .5, keep=.8, grad=.2),
    'gl_hide': lambda n: forge(n, (.013, .0078, .0055), (.056, .033, .022), (.135, .083, .055), (.20, .125, .085), (.004, .0022, .0016), .74, 0.),
    'gl_hide2': lambda n: forge(n, (.0095, .0072, .0065), (.044, .031, .026), (.110, .080, .066), (.17, .125, .105), (.003, .002, .002), .66, 0.),
    'gl_gem3': lambda n: forge(n, (.010, .0035, .026), (.066, .024, .155), (.230, .110, .450), (.55, .38, .86), (.004, .0015, .012), .14, 0.),
    'gl_gem4': lambda n: lit(n, (.065, .011, .330), (.300, .125, .820), .12, .62),
    'gl_seam': lambda n: ((.0022, .0014, .0042), 0., .8, 0., 0.),
    'g_barb': lambda n: frost(n, .30),
    'g_hot': lambda n: frost(n, .66),
    'g_rim': lambda n: (*[(.80, .68, 1.), 0., .2, 0., 0.], (.74, .56, 1.), 1.05),
    'g_eye': lambda n: eyeball(n),
    'g_void': lambda n: ((.0025, .001, .007), 0., 1., 0., 0.),
    'v_orb': lambda n: lit(n, (.055, .006, .300), (.66, .34, 1.), .45, 1.5),
    'v_gem': lambda n: lit(n, (.14, .022, .62), (.50, .24, 1.), .5, 1.2),
    'v_veil': lambda n: silk(n),
    's_edge': lambda n: sharp(n, (.50, .53, .58), (.74, .77, .82), (.95, .97, 1.), .17, lines='y', la=.30, hair=.6),
    's_body': lambda n: sharp(n, (.050, .055, .066), (.105, .114, .134), (.60, .64, .70), .27),
    's_groove': lambda n: sharp(n, (.012, .013, .017), (.022, .024, .030), (.10, .11, .13), .35, hair=0, scr=0),
    's_black': lambda n: sharp(n, (.0085, .0095, .013), (.022, .024, .032), (.42, .46, .54), .21, hair=.35),
    's_raw': lambda n: sharp(n, (.095, .095, .100), (.185, .185, .190), (.60, .60, .60), .38, scr=.5, tint=((.075, .052, .040), .65)),
    's_guard': lambda n: sharp(n, (.120, .128, .146), (.235, .248, .275), (.78, .81, .86), .23, la=.2, grad=(-1., 1.8, .4)),
    's_wire': lambda n: sharp(n, (.20, .20, .205), (.32, .32, .33), (.7, .7, .7), .3, hair=0, scr=0),
    's_leather': lambda n: gsoft(n, (.017, .015, .016), (.032, .028, .029), (.10, .090, .088), (.004, .003, .003), .58),
    's_cloth': lambda n: gsoft(n, (.115, .100, .080), (.185, .165, .135), (.33, .30, .25), (.02, .016, .012), .9),
    's_ember': lambda n: ((1., .10, .02), 0., .4, 0., 0.),      # 망치 4단계 돌 틈의 잉걸불 (5·6단계의 붉은 보석과 같은 색)
    'w_fur': lambda n: forge(n, (.0055, .0054, .0062), (.050, .050, .056), (.270, .272, .290), (.82, .84, .88), (.0010, .0010, .0014), .36, .55, ew=.010, keep=.55, k=(-.45, 1.)),      # 갈기: 검은 쇠, 솟은 결만 은빛
    'w_edge': lambda n: forge(n, (.190, .198, .222), (.540, .556, .590), (.900, .915, .940), (1., 1., 1.), (.085, .090, .104), .24, .55, ew=.012, keep=.9, grad=.1),      # 하얗게 간 날
    'w_face': lambda n: grain(n, (.018, .019, .023), (.085, .088, .098), (.300, .308, .330)),      # 날 안쪽 면: 어두운 쇠, 길이로 갈린 결
    'n_face': lambda n: grain(n, (.030, .031, .035), (.150, .153, .164), (.460, .468, .488)),
    'w_moonf': lambda n: (lambda r: (*r, (.20, .50, 1.), .07))(grain(n, (.050, .064, .086), (.190, .225, .280), (.520, .580, .660))),
    'w_eye': lambda n: ((.30, .65, 1.), 0., .2, 0., 0., (.16, .52, 1.), 3.2),
    'w_dim': lambda n: ((.10, .20, .32), 0., .16, 0., 0., (.16, .52, 1.), .30),
    'n_silver': lambda n: forge(n, (.105, .108, .118), (.420, .425, .440), (.860, .865, .880), (1., 1., 1.), (.0030, .0030, .0040), .29, .70, ew=.010, keep=.85, k=(-.5, 1.)),      # 은: 파인 곳은 검게 삭고 솟은 곳은 하얗게 닳음
    'n_blade': lambda n: forge(n, (.230, .236, .250), (.620, .630, .655), (.930, .940, .955), (1., 1., 1.), (.050, .052, .060), .18, .62, ew=.012, keep=.9),
    'n_dull': lambda n: (n.mix(n.st(n.noise(3.4, 3, .6, off=(4, 2, 1), dist=.8), .36, .70), (.030, .014, .004), (.30, .13, .025)), 0., .10, 0., 0.),
    'n_gold': lambda n: (lambda a: (n.mix(a, (.42, .11, .004), (1., .66, .16)), 0., .10, 0., 0., n.mix(a, (.62, .16, .008), (1., .62, .13)), n.mixf(a, .28, 1.25)))(n.st(n.add(n.noise(3.4, 3, .6, sc=(1., 1., .6), off=(4, 2, 1), dist=.8), n.mul(n.edge(.03), 1.2)), .36, .72)),
    'w_moon': lambda n: (lambda r: (*r, (.34, .62, 1.), .16))(forge(n, (.380, .400, .440), (.680, .710, .760), (.920, .945, .980), (1., 1., 1.), (.150, .165, .200), .22, .45, ew=.012, keep=.9)),      # 달빛을 머금은 날
    'e_char': char, 'e_core': molten, 'e_edge': hotedge, 'e_warm': lambda n: hotedge(n, .38),
    's_blood': lambda n: ((1., .02, .08), 0., .4, 0., 0.),      # 카타나: 핏빛 날 무늬
    's_ice': lambda n: ((.20, .60, 1.), 0., .4, 0., 0.),       # 레이피어: 서리 빛
    's_amber': lambda n: ((1., .45, .08), 0., .4, 0., 0.),     # 사슬검: 호박 불빛
    's_star': lambda n: ((.20, 1., .60), 0., .4, 0., 0.),      # 철퇴: 운석의 푸른 초록빛
    'x_crim': lambda n: forge(n, (.014, .0016, .0026), (.090, .0075, .0130), (.330, .030, .042), (.86, .30, .30), (.004, .0006, .0009), .30, .55, keep=.8),      # 검붉게 옻칠한 얇은 쇠 (꽃잎 가드)
    'x_cloth': lambda n: forge(n, (.022, .0022, .0034), (.105, .0090, .0140), (.270, .027, .036), (.42, .060, .070), (.005, .0008, .0011), .80, 0.),      # 검붉은 천·꽃잎
    'x_icd': lambda n: forge(n, (.004, .014, .040), (.020, .070, .160), (.085, .240, .440), (.62, .88, 1.), (.0015, .005, .014), .12, .25, keep=.7, grad=.3),      # 깊은 얼음 속
    'x_ice': lambda n: forge(n, (.035, .072, .125), (.165, .285, .415), (.470, .660, .820), (.92, .98, 1.), (.008, .020, .040), .16, .15, keep=.8, grad=.2),      # 서리 유리
    's_glow': lambda n: ((.85, .93, 1.), 0., .4, 0., 0.),      # 서늘한 흰빛 (모든 등급 같은 색)
    'g_edge': lambda n: game(n, (.23, .26, .33), (.52, .56, .64), (.96, .97, 1.), (.030, .038, .060), .22, .85, grad=(1., 6.8, .6), facet=.6),
    'g_edgeold': lambda n: game(n, (.21, .215, .235), (.42, .43, .455), (.84, .84, .83), (.040, .032, .030), .32, .8, patch=((.30, .105, .040), (.42, .165, .060)), patchamt=.12),
    'g_steel': lambda n: game(n, (.17, .185, .22), (.27, .29, .34), (.70, .73, .78), patch=((.25, .085, .032), (.36, .135, .05)), patchamt=.05, grad=(1., 6.8, .3)),
    'g_dark': lambda n: game(n, (.050, .057, .075), (.095, .105, .135), (.44, .47, .53), grad=(1., 6.8, .3)),
    'g_black': lambda n: game(n, (.022, .026, .038), (.050, .058, .080), (.36, .40, .48), rough=.30, grad=(1., 6.8, .4)),
    'g_rust': lambda n: game(n, (.085, .036, .023), (.165, .066, .034), (.52, .33, .21), (.016, .007, .006), .62, .35, cuts=.5, patch=((.13, .125, .13), (.20, .195, .20)), patchamt=1.0),
    'g_brass': lambda n: game(n, (.30, .165, .055), (.50, .300, .105), (.88, .66, .34), (.030, .014, .006), .32, .8, cuts=0, grad=(0, 1, .2), facet=0),
    'g_red': lambda n: game(n, (.20, .030, .018), (.33, .055, .030), (.62, .60, .60), (.018, .004, .004), .42, .25, cuts=.6, grad=(0, 1.6, .4)),
    'g_hazard': hazard,
    'g_gem': lambda n: ((.95, .80, .60), 0., .12, 0., 0.),
    'g_glow': lambda n: ((1., .86, .66), 0., .5, 0., 0.),      # 하얗게 달궈진 빛 (모든 등급 같은 색)
    'g_leather': lambda n: gsoft(n, (.115, .042, .020), (.200, .078, .036), (.46, .22, .105)),
    'g_leatherdk': lambda n: gsoft(n, (.030, .022, .024), (.060, .044, .045), (.22, .165, .155)),
    'g_cloth': lambda n: gsoft(n, (.36, .285, .200), (.50, .41, .30), (.76, .67, .53), (.060, .034, .020), .9),
    'g_canvas': lambda n: gsoft(n, (.165, .150, .115), (.250, .230, .180), (.46, .43, .35), (.03, .024, .016), .9),
    'g_cord': lambda n: gsoft(n, (.21, .150, .090), (.32, .235, .145), (.56, .44, .29), (.03, .018, .010), .85),
    'g_rubber': lambda n: gsoft(n, (.014, .015, .018), (.028, .030, .036), (.13, .14, .16), (.004, .004, .005), .55),
    'g_tooth': lambda n: gsoft(n, (.46, .385, .265), (.64, .565, .42), (.90, .85, .72), (.060, .026, .012), .42, (-.30, -.72, (.20, .095, .045)), 'Y', .35),
    'g_claw': lambda n: gsoft(n, (.44, .365, .25), (.62, .545, .40), (.90, .85, .72), (.060, .026, .012), .42, (4.9, 6.3, (.17, .080, .040)), 'Z', .45),
    'g_tusk': lambda n: gsoft(n, (.44, .365, .25), (.62, .545, .40), (.90, .85, .72), (.060, .026, .012), .42, (.35, 1.35, (.19, .090, .045)), 'Z', .45),
    'g_horn': lambda n: gsoft(n, (.022, .020, .026), (.060, .054, .062), (.36, .33, .34), (.006, .005, .006), .34, (1.9, .9, (.16, .13, .115)), 'Z', .3),
    'blade_rust': lambda n: metal(n, (.23, .215, .20), (.15, .135, .12), .50, .74, scratch=.7, pit=1.),
    'blade_worn': lambda n: metal(n, (.30, .29, .275), (.20, .19, .18), .44, .52, scratch=.9, pit=.8),
    'blade_spring': lambda n: metal(n, (.155, .148, .140), (.095, .090, .085), .46, .50, scratch=.8, pit=.8, bright=(.46, .45, .43)),
    'blade_steel': lambda n: metal(n, (.30, .295, .285), (.19, .187, .182), .40, .36, scratch=1., pit=.6),
    'blade_dark': lambda n: metal(n, (.135, .132, .13), (.085, .083, .082), .40, .30, scratch=.8, pit=.6, bright=(.46, .455, .44)),
    'blade_black': lambda n: blood(n, metal(n, (.060, .057, .055), (.032, .030, .029), .42, .22, scratch=.7, pit=.8, bright=(.40, .39, .375)), .55),
    'blade_onyx': lambda n: metal(n, (.070, .068, .067), (.040, .039, .039), .36, .12, scratch=.7, pit=.4, bright=(.50, .49, .475)),
    'edge_fine': lambda n: metal(n, (.66, .655, .64), (.54, .535, .52), .24, .03, scratch=.35, brush=1., pit=.08, bright=(.78, .77, .75)),
    'canvas': lambda n: cloth(n, (.135, .115, .088), (.20, .172, .135), dirt=.7),
    'edge_rough': lambda n: metal(n, (.50, .49, .47), (.38, .37, .35), .40, .26, scratch=.35, brush=1., pit=.3),
    'edge_clean': lambda n: metal(n, (.60, .595, .58), (.48, .475, .46), .30, .10, scratch=.35, brush=1., pit=.15, bright=(.72, .71, .69)),
    'edge_black': lambda n: blood(n, metal(n, (.44, .43, .415), (.27, .265, .255), .32, .10, scratch=.35, brush=1., pit=.3, bright=(.66, .65, .63)), .38),
    'steel_dark': lambda n: metal(n, (.115, .112, .108), (.075, .073, .07), .48, .42, pit=.6, bright=(.42, .41, .39)),
    'steel_plate': lambda n: metal(n, (.21, .205, .195), (.135, .13, .125), .46, .44, pit=.7),
    'steel_saw': lambda n: metal(n, (.36, .35, .335), (.24, .235, .225), .36, .30, scratch=1., pit=.3),
    'steel_zinc': lambda n: metal(n, (.46, .46, .45), (.34, .34, .335), .38, .22, scratch=.4, pit=.2, bright=(.62, .62, .60)),
    'rebar': lambda n: metal(n, (.14, .125, .115), (.09, .08, .072), .58, .72, wear=.6, pit=.8),
    'bolt': lambda n: metal(n, (.33, .325, .31), (.22, .215, .205), .40, .34, scratch=0, pit=.2),
    'weld': lambda n: metal(n, (.20, .19, .18), (.11, .10, .098), .45, .34, scratch=0, pit=.5),
    'chain': lambda n: metal(n, (.15, .147, .142), (.09, .087, .084), .36, .32, scratch=0, pit=.2, grime=.9, bright=(.48, .47, .45)),
    'sawchain': lambda n: metal(n, (.24, .235, .225), (.14, .137, .132), .32, .20, scratch=0, pit=.1, grime=.9, bright=(.62, .61, .59)),
    'wire': lambda n: metal(n, (.25, .24, .23), (.16, .155, .148), .46, .44, scratch=0, pit=.2),
    'pipe': lambda n: metal(n, (.25, .235, .215), (.13, .115, .10), .40, .46, scratch=.6, pit=.4),
    'sign': lambda n: paint(n, (.52, .50, .45), (.035, .033, .032)),
    'housing': lambda n: paint(n, (.30, .285, .25), (.17, .16, .145), .62, False),
    'rubber': lambda n: leather(n, (.014, .014, .014), (.026, .025, .025), .72),
    'wood': lambda n: boneish(n, (.085, .048, .026), (.165, .098, .055), (.030, .018, .010), .62, 13.),
    'bone_core': lambda n: blood(n, boneish(n, (.235, .205, .160), (.33, .295, .235), (.075, .056, .040), .60, 2.6), .30),
    'cloth': lambda n: cloth(n, (.30, .26, .20), (.40, .355, .28)),
    'rag': lambda n: cloth(n, (.075, .055, .045), (.115, .085, .068), dirt=.9, stain=(.028, .014, .010)),
    'tape': lambda n: cloth(n, (.115, .113, .11), (.17, .168, .163), weave=90, dirt=.55, rough=.6),
    'cord': lambda n: cloth(n, (.10, .09, .07), (.16, .145, .115), weave=240, dirt=.6),
    'leather': lambda n: leather(n, (.060, .032, .018), (.115, .064, .036)),
    'leather_black': lambda n: leather(n, (.024, .019, .016), (.045, .036, .030)),
    'ceramic': lambda n: boneish(n, (.62, .60, .55), (.70, .68, .63), (.20, .16, .12), .3),
    'bone': lambda n: blood(n, boneish(n, (.325, .278, .205), (.425, .375, .290), (.125, .088, .056), .55, 3.6), .12),
    'horn': lambda n: boneish(n, (.020, .017, .015), (.060, .050, .041), (.008, .0065, .0055), .30),
}


def make(name):
    mat = bpy.data.materials.new('W_' + name); mat.use_nodes = True; n = N(mat); n.n.clear(); c, m, r, h, bs, *ex = MATS[name](n)
    ao = n.ao(.35); c = n.mix(n.mul(n.sub(1., ao), .55), c, (.004, .0035, .003)); bv = n.new('ShaderNodeBevel', samples=6); bv.inputs[0].default_value = .024 if name[:2] == 'g_' else .005 if name[:2] in ('s_', 'f_') else .010 if name not in ('cloth', 'rag', 'leather', 'leather_black', 'cord') else .004
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = bs; n.link(h, bp.inputs['Height']); n.l.new(bv.outputs[0], bp.inputs['Normal'])
    p = n.new('ShaderNodeBsdfPrincipled'); n.link(c, p.inputs['Base Color']); n.link(m, p.inputs['Metallic']); n.link(r, p.inputs['Roughness']); n.l.new(bp.outputs[0], p.inputs['Normal']); out = n.new('ShaderNodeOutputMaterial'); n.l.new(p.outputs[0], out.inputs[0])
    if ex: n.link(ex[0], p.inputs['Emission Color']); n.link(ex[1], p.inputs['Emission Strength'])                    # 보라 무기: 스스로 빛나는 곳
    if len(ex) > 2: n.link(ex[2], p.inputs['Alpha'])
    if name == 'g_glow': p.inputs['Emission Color'].default_value = (1., .72, .40, 1); p.inputs['Emission Strength'].default_value = 4.2
    if name == 's_ember': p.inputs['Emission Color'].default_value = (1., .050, .010, 1); p.inputs['Emission Strength'].default_value = 1.7
    if name in ('s_blood', 's_ice', 's_amber', 's_star'): q_ = {'s_blood': (1., .014, .070, 1.7), 's_ice': (.13, .50, 1., 2.2), 's_amber': (1., .25, .018, 1.9), 's_star': (.030, 1., .16, 1.35)}[name]; p.inputs['Emission Color'].default_value = (*q_[:3], 1); p.inputs['Emission Strength'].default_value = q_[3]
    if name == 's_glow': p.inputs['Emission Color'].default_value = (.74, .88, 1., 1); p.inputs['Emission Strength'].default_value = 5.
    if name == 'g_gem':                                           # 결정: 깎인 면마다 밝기가 다른 같은 빛
        ge = n.new('ShaderNodeNewGeometry'); dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; n.l.new(ge.outputs['True Normal'], dt.inputs[0]); dt.inputs[1].default_value = (.45, -.55, .70)
        p.inputs['Emission Color'].default_value = (1., .66, .33, 1); n.link(n.add(n.mul(n.st(dt.outputs['Value'], -.5, .95), 2.3), .22), p.inputs['Emission Strength'])
    em = n.new('ShaderNodeEmission'); cb = n.new('ShaderNodeCombineColor'); n.link(m, cb.inputs[0]); n.link(r, cb.inputs[1]); n.link(ao, cb.inputs[2]); img = n.new('ShaderNodeTexImage')
    mat['w'] = 1; return dict(mat=mat, n=n, color=c, mra=cb.outputs[0], bsdf=p.outputs[0], em=em, out=out, img=img)
