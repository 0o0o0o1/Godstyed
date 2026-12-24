# 견본(burst_swarm.py)이 정한 나비 길·얼음 조각·찬 김 숫자를 게임에서 읽을 Luau 표로 뽑음 (Blender 안 켬, 1초).   python burst_export.py
#   → scripts/packages/Controllers/Vfx_FrostBurst_Data.lua (Controllers SkillController.Vfx.FrostBurst.Data).   견본 숫자(burst_time.py GRADE 등)를 바꾸면 다시 돌릴 것.
#   자리는 게임 축으로 바꿔 적음: Blender (x, y, z) → (x, z, -(y - 9)) = (오른쪽, 위, 뒤).  원점 = 맞은 적 발밑, 앞(-Z) = 때린 사람이 보는 쪽.
import os, sys, math, json
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, '..', '..', 'exports', 'rapier_fx'); OUT = os.path.join(H, '..', 'packages', 'Controllers', 'Vfx_FrostBurst_Data.lua')
sys.path.insert(0, H); from burst_time import *; from burst_swarm import build; PI = math.pi


# ---- burst_render.py 의 도우미 가운데 숫자에만 쓰는 것 (같은 식) ----
def tab(k, p): return np.flipud(np.asarray(Image.open(os.path.join(IMG, f'wing_{k}_{p}.png')).convert('RGBA'), 'f4')[..., 3] / 255)
def seeds(k, n, r):
    R_ = []; t = {p: tab(k, p) for p in ROOT}
    while len(R_) < n:
        p = 'fore' if r.random() < .56 else 'hind'; u, v = r.random(2); w = 1 - v
        if t[p][int(w * 767), int(u * 767)] > .25 and u > .07: R_.append((p == 'fore', r.choice([-1, 1]), u, v, math.dist((u, w), ROOT[p][0]) / ROOT[p][1]))
    return np.array(R_, 'f8').T
def ang(ph): ph %= 1.; u = ph / .42 if ph < .42 else (ph - .42) / .58; e = .5 - .5 * math.cos(PI * u); return 74 - 96 * e if ph < .42 else -22 + 96 * e
def unit(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
SRC = open(os.path.join(H, 'burst_render.py'), encoding='utf-8').read(); NS = dict(np=np, math=math, PI=PI, unit=unit)
for name in ('wing_pt', 'basis', 'curl'): i = SRC.index(f'\ndef {name}('); exec(SRC[i:SRC.index('\n', SRC.index('return', i))], NS)
def cells(f): return dict(zip(f.__code__.co_freevars, (c.cell_contents for c in f.__closure__)))


def dump(g):
    G = dict(GR=g, add=None, raw=None, card=None, unit=unit, curl=NS['curl'], basis=NS['basis'], mtx=None, glit=None, shards=None, MA=None, EYE=np.zeros(3), seeds=seeds, wing_pt=NS['wing_pt'], KA=dict(ang=ang), KC=None, CM=None, fly_a=None, join=None, quad=None)
    fx = cells(build(G, 'fx')); path = cells(fx['frame'])['path']; p = cells(path); mi = cells(build(G, 'mist')); vec = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); at = lambda a: vec(np.asarray(a, 'f8') - [0, 9., 0]); T = {}
    T['fly'] = [np.array([p[k] for k in ('b', 'L', 'S', 'R', 'Hh', 'rate', 'ph0', 'a0', 'sw', 'r0', 'z0')]).T, 4]
    ga = cells(fx['gat']); ob = cells(ga['on_blade']); T['gather'] = [np.array([np.append(ob['fr'], 0)[:fx['ng']], ga['ga'], fx['gs']]).T, 3]
    T['spray'], T['ring'], T['arc'] = [], [], []
    for s in fx['ICES']:
        k = len(s['t0']); c = np.tile(at(s['c']), (k, 1))
        if 'ring' in s: T['arc'].append(np.concatenate([at(s['c']), vec(s['x']), vec(s['y']), vec(s['nr'])])); T['ring'].append(np.column_stack([np.full(k, len(T['arc'])), s['t0'], s['life'], s['ln'], s['w'], s['A'], s['R'], s['skew'], s['lift'], s['roll'], s['wob']]))
        else: T['spray'].append(np.column_stack([s['t0'], s['life'], s['ln'], s['w'], c, vec(s['d']), s['sp'], vec(s['a']), s['wob']]))
    T['spray'] = [np.concatenate(T['spray']), 3]; T['ring'] = [np.concatenate(T['ring']), 3]; T['arc'] = [np.array(T['arc']), 3]; T['ray'] = [np.column_stack([vec(fx['sd']), fx['sl'], fx['sq']]), 3]
    T['mist'] = [np.column_stack([mi[k] for k in ('a', 'R', 'b', 'L', 's0', 'rot', 'vr')]), 3]; T['puff'] = [np.column_stack([mi['pa'], mi['pz']]), 3]
    if g == 'd':                                                    # 큰 나비 날개에서 가루가 돋는 자리 40곳: 서로 멀리 떨어지게 골라 뿌리에서 먼 순서로 (앞날개?, 좌우, 가로, 세로, 먼 정도)
        q = seeds('c', 900, np.random.default_rng(5)).T; xy = np.column_stack([q[:, 1] * (q[:, 2] + .1), q[:, 3] + (q[:, 0] < .5) * .66]); i = [0]; m = np.full(len(q), 9.)
        while len(i) < 40: m = np.minimum(m, np.hypot(*(xy - xy[i[-1]]).T)); i.append(int(m.argmax()))
        q = q[i]; T['wingdust'] = [q[np.argsort(-q[:, 4])], 3]
    t = np.array([.1, .3, .6, .9]) + (.5 if g == 'd' else 0); chk = [np.concatenate([[i, x], at(path(np.array([i]), np.array([x]))[0])]) for i, x in zip((0, 3, 7, 15), t)]; T['check'] = [np.array(chk), 4]      # 게임 쪽 식이 맞는지 견주는 자리
    return T, {k: v for k, v in GRADE[g].items() if not isinstance(v, tuple)}


num = lambda x, d: ('%.*f' % (d, x)).rstrip('0').rstrip('.').replace('-0.', '-.').lstrip('0') or '0'
L = ['--!strict', '-- 서리 나비 폭발에 쓰는 숫자 (자동으로 뽑음: 저장소 scripts/rapier_fx/burst_export.py. 손으로 고치지 말고 burst_time.py 를 고친 뒤 다시 뽑을 것)', '-- 자리 = (오른쪽, 위, 뒤), 원점 = 맞은 적 발밑, 시각 0 = 터지는 순간. 줄마다 한 개, 칸 뜻은 FrostBurst 의 읽는 곳에 적음', 'return {']
for g, nm in (('u', 'small'), ('r', 'rare'), ('e', 'epic'), ('l', 'legend'), ('d', 'grand')):
    T, P = dump(g); L.append(f'\t{nm} = {{'); L.append('\t\tset = { ' + ', '.join(f'{k} = {v}' for k, v in P.items()) + ' },')
    for k, (a, d) in T.items(): L.append(f'\t\t{k} = {{ ' + ', '.join('{ ' + ', '.join(num(x, d) if num(x, d) not in ('-', '-0') else '0' for x in r) + ' }' for r in a) + ' },'); print(nm, k, a.shape)
    L.append('\t},')
L += ['}', '']; open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print(os.path.getsize(OUT), 'bytes')
