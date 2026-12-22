"""exports/zfight.json 의 불투명끼리 거의 같은 평면(틈 0.004 아래)에 겹친 면 → 작은 쪽 면을 0.012 씩 안으로 물리는 목록을 만들어 town2_zfix_body.lua 앞에 붙임 (2026-12-22).
python scripts/map_zfix_make.py → scripts/town2_zfix.lua"""
import json, re, collections, numpy as np
z = np.load('exports/map_geo.npz'); v = z['v']; sh = z['shape']; pid = z['pid']; names = z['names']
r = json.load(open('exports/zfight.json'))
nb = collections.defaultdict(set); under = collections.Counter(); skipped = collections.Counter()


def dup(a, b):
    return np.abs(v[a, :3] - v[b, :3]).max() < .02 and np.abs(np.sort(v[a, 7:10]) - np.sort(v[b, 7:10])).max() < .02


for q in r:
    a, b = q['a'], q['b']
    if a < 0 or b < 0 or abs(q['gap']) > .004: continue
    n = q['na'] + q['nb']
    if any(t in n for t in ('Wreck', 'Office', 'WarehouseFrame', 'Puddles', '_PD_')): skipped['뺌'] += 1; continue
    if v[a, 10] > .02 or v[b, 10] > .02: continue
    if dup(a, b): skipped['통째중복'] += 1; continue
    if q['n'][1] < -.7:
        if not re.search('고가|데크|거더|Overpass', n) or '교각' in n or q['p'][1] < 8: continue
        under[re.sub('[0-9.]+', '#', q['na'] + '|' + q['nb'])] += 1
    k = tuple(q['n']); A, B = (a, k), (b, k); nb[A].add(B); nb[B].add(A)
lev = {}
for N in sorted(nb, key=lambda t: (not re.search('연석|난간', str(names[pid[t[0]]])), -np.prod(v[t[0], 7:10]))):   # 연석·난간은 그대로 두고 보도 쪽을 물림
    used = {lev[m] for m in nb[N] if m in lev}; l = 0
    while l in used: l += 1
    lev[N] = l
L = [(i, k, l) for (i, k), l in lev.items() if l]
print('면', len(lev), '옮길 면', len(L), '최대 단계', max(l for _, _, l in L), dict(skipped), under.most_common(8))
out = [';'.join(['%.3f,%.3f,%.3f' % tuple(v[i, :3]), '%.3f,%.3f,%.3f' % tuple(v[i, 7:10]), '%.2f,%.2f,%.2f' % k, str(l)]) for i, k, l in L]
c = collections.Counter(re.sub('[0-9.]+', '#', str(names[pid[i]])) + '/' + str(sh[i]) for i, _, _ in L)
for t in c.most_common(30): print(t)
open('scripts/town2_zfix.lua', 'w', encoding='utf-8', newline='\n').write('local DATA = [[\n' + '\n'.join(out) + '\n]]\n' + open('scripts/town2_zfix_body.lua', encoding='utf-8').read())
