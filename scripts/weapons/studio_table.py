# 구운 무기의 올린 ID 와 크기를 Studio 조립용 Luau 표로: python studio_table.py [이름 앞부분…]   (메시 ID 는 Studio 에서 모델 에셋을 불러 읽음)
import json, sys, glob, os
G = 'D:/god/exports/weapons/game/'; d = json.load(open('D:/god/exports/texture_ids.json', encoding='utf-8')); T, M = d['Weapons3'], d['_models']; L = []
for f in sorted(glob.glob(G + '*.json')):
    n = os.path.basename(f)[:-5]; J = json.load(open(f)); t = T.get(n)
    if (sys.argv[1:] and not n.startswith(tuple(sys.argv[1:]))) or not t or n not in M: continue
    v = lambda a: '{' + ','.join('%.4f' % x for x in a) + '}'; L.append(f'["{n}"]={{model={M[n]},lo={v(J["lo"])},hi={v(J["hi"])},emis={J["emis"]:.2f},' + ','.join(f'{c}={i}' for c, i in t.items() if c != 'Emissive' or J['emis'] > .02) + '}')
print('local T={\n' + ',\n'.join(L) + '}')
