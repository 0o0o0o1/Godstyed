# 추돌 더미 결과(exports/pileups/*.json) + 가로등·조각 규칙 → Studio 배치 Lua (scripts/town2_pileups/place.lua) (2026-12-22)
import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from clusters import C
P = 'exports/pileups/'; I = json.load(open(P + 'hulls.json'))
rows = []; miss = []; drop = 0
for c in C:
    f = P + c['name'] + '.json'
    if not os.path.exists(f): miss.append(c['name']); continue
    d = json.load(open(f)); cars = []
    for q in d['cars']:
        if q['gap'] < -1.5 or q['gap'] > 17: drop += 1; continue           # 길 밖으로 떨어진 차는 뺌
        cars.append('%s|%s|%s' % (q['kind'][6:] + '_' + q['paint'], ','.join('%.2f' % x for x in q['p']), ','.join('%.4f' % x for x in q['R'])))
    rows.append('["%s"]={y=%g,ang=%g,x=%g,z=%g,n=%d,wall=%s,d=[[%s]]},' % (c['name'], c['y'], c['ang'], c['x'], c['z'], c['n'], 'true' if c.get('wall') else 'false', ';'.join(cars)))
B = ','.join('%s={%g,%g,%g}' % (k[6:], *I[k]['body']) for k in sorted(I))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'place_body.lua'), encoding='utf-8').read()
open('scripts/town2_pileups/place.lua', 'w', encoding='utf-8').write(src.replace('--@DATA', 'local PILE={\n' + '\n'.join(rows) + '\n}\nlocal BODY={' + B + '}'))
print('더미', len(rows), '뺀 차', drop, '없음', miss, os.path.getsize('scripts/town2_pileups/place.lua'))
