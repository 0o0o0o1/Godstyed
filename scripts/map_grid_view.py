"""맵 격자 재기 결과 보기 (2026-12-22). scripts/map_grid_scan.lua 가 Studio 기록 파일에 찍은 "TWMAP|" 줄을 읽어
exports/map_scan/ 에 위에서 본 지도(표면·높이·빈자리 열지도)를 만들고 빈 구역 표를 찍는다.
쓰기: python scripts/map_grid_view.py"""
import glob, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

X0, X1, Z0, Z1, S = -900, 900, -2180, -780, 8
W, H = (X1 - X0) // S, (Z1 - Z0) // S
OUT = 'exports/map_scan'
os.makedirs(OUT, exist_ok=True)
log = max(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Roblox\logs\*Studio*last.log')), key=os.path.getmtime)
rows = {}
for line in open(log, encoding='utf-8', errors='replace'):
    m = re.search(r'TWMAP\|(\d+)\|([^|]+)\|(\d+)\|(.*)$', line.rstrip('\n'))
    if m: rows.setdefault(int(m[1]), {}).setdefault(m[2], {})[int(m[3])] = m[4]
run = rows[max(rows)]
join = lambda k: ''.join(run[k][i] for i in sorted(run[k]))
cls = np.array(list(join('cls'))).reshape(H, W)
A = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'
hs = join('hei'); hei = np.array([A.index(hs[i]) * 64 + A.index(hs[i + 1]) for i in range(0, len(hs), 2)]).reshape(H, W) / 4 - 10
props = {k[5:]: np.array([tuple(map(int, p.split(','))) for p in join(k).split(';')]) for k in run if k.startswith('prop:')}
# 숨을 수 있거나 볼 만한 소품만 "채움"으로 (바닥 얼룩·잡초·보도 깨짐은 뺌)
BIG = ['Wrecks', 'WrecksOverpass', 'Abandoned16', 'Barricade13', 'Boarded14', 'Camp15', 'Overpass7', 'StreetFurniture', 'WallRubble12', 'Nature10', 'Props', 'Zones']
big = np.zeros((H, W), int)
for k in BIG:
    for x, z in props.get(k, []):
        i, j = (z - Z0) // S, (x - X0) // S
        if 0 <= i < H and 0 <= j < W: big[i, j] += 1
solid = np.isin(cls, list('BpWOS')) | (big > 0)
walk = np.isin(cls, list('grsftx')) 
slope = np.maximum(abs(np.gradient(hei, axis=0)), abs(np.gradient(hei, axis=1)))
play = np.isin(cls, list('grsftxBpWOS')) & ((slope < 6) | np.isin(cls, list('BpWOS')))
lab, n = ndi.label(np.isin(cls, list('grsfxp')) | ((cls == 't') & (slope < 4)))
dist = ndi.distance_transform_edt(~solid) * S
ground = (cls == 'g') | ((cls == 't') & (slope < 3)) | (cls == 'x')
tot = np.isin(cls, list('grsfxpBWOS')) | ((cls == 't') & (slope < 3))
print('표면 비율(%):', {c: round(100 * (cls == c).sum() / cls.size, 1) for c in np.unique(cls)})
print('평평한 놀이 땅 중 맨땅(흙·풀) %.0f%%, 가까운 엄폐·볼거리까지 40스터드 넘는 맨땅 %.0f%%, 64 넘는 %.0f%%' % (100 * ground.sum() / tot.sum(), 100 * (ground & (dist > 40)).sum() / tot.sum(), 100 * (ground & (dist > 64)).sum() / tot.sum()))
COL = {'g': (92, 110, 60), 't': (95, 88, 82), 'r': (52, 52, 58), 's': (140, 125, 118), 'f': (170, 165, 150), 'B': (200, 90, 70), 'p': (230, 200, 90), 'O': (120, 150, 190), 'W': (180, 180, 180), 'S': (210, 210, 200), 'x': (255, 140, 0), '~': (40, 90, 200), '.': (0, 0, 0)}
img = np.zeros((H, W, 3), np.uint8)
for c, v in COL.items(): img[cls == c] = v
heat = img.astype(float) * 0.45
e = np.clip((dist - 24) / 70, 0, 1) * ground
heat += e[..., None] * np.array([255, 40, 40])
def draw(a, name, labels=()):
    k = 6; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W * k, H * k), Image.NEAREST); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('malgun.ttf', 15)
    for x in range(-800, 900, 200): px = (x - X0) / S * k; d.line([(px, 0), (px, H * k)], fill=(255, 255, 255, 40), width=1); d.text((px + 2, 2), str(x), fill=(255, 255, 255), font=f)
    for z in range(-2100, -780, 200): py = (z - Z0) / S * k; d.line([(0, py), (W * k, py)], fill=(255, 255, 255), width=1); d.text((2, py + 2), str(z), fill=(255, 255, 255), font=f)
    for t, x, z in labels: d.text(((x - X0) / S * k, (z - Z0) / S * k), t, fill=(255, 255, 0), font=f, anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(f'{OUT}/{name}.png')
# 빈 덩어리: 엄폐까지 32 넘는 맨땅을 이어 붙임
lab, n = ndi.label(ground & (dist > 28))
res = []
for i in range(1, n + 1):
    m = lab == i; c = m.sum()
    if c < 12: continue
    ii, jj = np.where(m); res.append((c * S * S, X0 + (jj.mean() + .5) * S, Z0 + (ii.mean() + .5) * S, X0 + jj.min() * S, X0 + (jj.max() + 1) * S, Z0 + ii.min() * S, Z0 + (ii.max() + 1) * S, dist[m].max(), np.median(hei[m])))
res.sort(reverse=True)
print('빈 덩어리 %d개 (넓이 큰 순): 번호 넓이 | 가운데 x,z | x범위 | z범위 | 가장 먼 거리 | 높이' % len(res))
lb = []
for q, r in enumerate(res[:26], 1): print('%2d %6d | %5.0f,%6.0f | %d~%d | %d~%d | %3.0f | y%.0f' % (q, *r)); lb.append((str(q), r[1], r[2]))
draw(img, '표면'); draw(heat, '빈자리', lb)
print('소품', {k: len(v) for k, v in props.items()})
