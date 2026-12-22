"""Town2 트럭 길 찾기 (2026-12-22): Studio 에서 뽑은 부딪힘 칸 글(4스터드, x −900.., z −1476..)로 넓은 곳을 지나는 길을 구함.
쓰기: python scripts/town2_truck_path.py <칸 글> <그림.png> "x,z x,z x,z" ["다른 길"...]"""
import sys, heapq, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt
L = [l.strip() for l in open(sys.argv[1]) if set(l.strip()) <= set('.#') and len(l.strip()) > 100]
B = np.array([[c == '#' for c in l] for l in L]); H, W = B.shape; C = 4; X0, Z0 = -900, -1476; K = 4
clr = edt(~np.pad(B, 1, constant_values=True))[1:-1, 1:-1] * C - 2
ij = lambda x, z: (int(round((z - Z0) / C)), int(round((x - X0) / C)))
def astar(a, b, need):
    s, t = ij(*a), ij(*b); D, P, Q = {s: 0}, {}, [(0, s)]
    while Q:
        f, u = heapq.heappop(Q)
        if u == t: break
        for dy, dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            n = (u[0]+dy, u[1]+dx)
            if not (0 <= n[0] < H and 0 <= n[1] < W) or (clr[n] < need and n != t): continue
            w = D[u] + (dy*dy+dx*dx) ** .5 * (1 + 8 * max(0, (24 - clr[n]) / 24) ** 2)
            if w < D.get(n, 1e18): D[n] = w; P[n] = u; heapq.heappush(Q, (w + np.hypot(n[0]-t[0], n[1]-t[1]), n))
    if t not in D: return None
    o = [t]
    while o[-1] != s: o.append(P[o[-1]])
    return o[::-1]
rgb = np.full((H, W, 3), 45, np.uint8); rgb[clr >= 7.5] = (60, 110, 70); rgb[clr >= 14] = (70, 150, 90); rgb[B] = (200, 170, 130)
im = Image.fromarray(rgb).resize((W*K, H*K), 0); d = ImageDraw.Draw(im); col = [(255, 230, 0), (0, 220, 255), (255, 120, 220), (255, 150, 60)]
for k, (x, z) in {'S1': (440, -1460), 'S3': (-464, -1306), 'S4': (-226, -1411), 'S5': (-34, -1339), 'S6': (-690, -1198)}.items():
    i, j = ij(x, z); d.ellipse([j*K-5, i*K-5, j*K+5, i*K+5], fill=(255, 60, 60)); d.text((j*K+7, i*K-6), k, fill=(255, 130, 130))
for r, arg in enumerate(sys.argv[3:]):
    pts = [tuple(map(float, p.split(','))) for p in arg.split()]
    for A, E in zip(pts, pts[1:]):
        for need in (12, 10, 8, 7, 6, 5, 4):
            p = astar(A, E, need)
            if p: break
        if not p: print(r, A, E, '없음'); continue
        print(r, A, '→', E, '반폭', need, '길이', round(sum(np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(p, p[1:])) * C), [(X0 + j*C, Z0 + i*C, int(clr[i, j])) for i, j in p[::8]])
        d.line([(j*K, i*K) for i, j in p], fill=col[r % 4], width=3)
for x in range(-900, 901, 100): d.text((ij(x, 0)[1]*K, 2), str(x), fill=(255, 255, 255))
for z in range(-1400, -790, 100): d.text((2, ij(0, z)[0]*K), str(z), fill=(255, 255, 255))
im.save(sys.argv[2])
