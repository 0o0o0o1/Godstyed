"""exports/map_geo.npz (map_geo_dump.lua → map_geo_load.py) 에서 거의 같은 평면에 겹친 '같은 쪽을 보는 면'을 찾음 = 화면 돌릴 때 깜빡이는 자리 (2026-12-22).
python scripts/map_zfight.py [최대 틈 0.03] [최소 넓이 0.6]  → exports/zfight.json + 묶음별 요약. 파묻혀 안 보이는 면은 뺌."""
import sys, json, math, collections, numpy as np
GAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.03; AREA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
z = np.load('exports/map_geo.npz'); v = z['v']; sh = z['shape']; pid = z['pid']; look = z['look']; names = z['names']; looks = z['looks']; tri = z['tri']; tid = z['tid']
q = v[:, 3:7]; x, y, zz, w = q.T
R = np.stack([1 - 2 * (y * y + zz * zz), 2 * (x * y - zz * w), 2 * (x * zz + y * w), 2 * (x * y + zz * w), 1 - 2 * (x * x + zz * zz), 2 * (y * zz - x * w), 2 * (x * zz - y * w), 2 * (y * zz + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
BOX = [((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]), ((0, 1, 0), [(-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)]),
       ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]), ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((0, 0, -1), [(-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)])]
F = []   # (part index, normal, poly)
flat = np.sort(v[:, 7:10], 1)[:, 0] < 0.12
for i in range(len(v)):
    s = sh[i]; h = v[i, 7:10] / 2; c = v[i, :3]; M = R[i]
    if v[i, 10] > 0.93: continue
    if s in ('B', 'U') or (s == 'M' and flat[i] and v[i, 7:10].max() > 0.8):
        ax = int(np.argmin(h))
        for n, P in BOX:
            if s == 'M' and abs(n[ax]) != 1: continue
            F.append((i, M @ np.array(n, float), c + (np.array(P) * h) @ M.T))
    elif s == 'W':
        L = [((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]), ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((1, 0, 0), [(1, -1, -1), (1, 1, 1), (1, -1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1)]),
             (None, [(-1, -1, -1), (-1, 1, 1), (1, 1, 1), (1, -1, -1)])]
        for n, P in L:
            nn = np.array(n, float) if n else np.array([0, h[2], -h[1]]) / (math.hypot(h[1], h[2]) or 1)
            F.append((i, M @ nn, c + (np.array(P) * h) @ M.T))
    elif s == 'C':
        for sg in (1, -1):
            P = [(sg * h[0], h[1] * math.cos(a), h[2] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]; F.append((i, M @ np.array([sg, 0, 0], float), c + np.array(P) @ M.T))
nb = len(F)
for k in range(len(tri)):
    t = tri[k]; n = np.cross(t[1] - t[0], t[2] - t[0]); a = np.linalg.norm(n)
    if a < 1e-3: continue
    F.append((-1 - k, n / a, t))
def info(i):
    return (pid[i], look[i]) if i >= 0 else (tid[-1 - i][0], tid[-1 - i][1])
print('면', nb, '+ 합친 삼각형', len(F) - nb, flush=True)
bins = collections.defaultdict(list)
for f, (i, n, P) in enumerate(F):
    k = tuple(np.round(n * 40).astype(int)); bins[k].append(f)
# 큰 상자 (안에 파묻힘 검사)
big = [i for i in range(len(v)) if sh[i] == 'B' and v[i, 10] < 0.05 and v[i, 7:10].min() > 0.25]
G = collections.defaultdict(list); CS = 16.0
for i in big:
    e = np.abs(R[i]) @ (v[i, 7:10] / 2); lo = np.floor((v[i, :3] - e) / CS).astype(int); hi = np.floor((v[i, :3] + e) / CS).astype(int)
    if (hi - lo + 1).prod() > 4000: continue
    for a in range(lo[0], hi[0] + 1):
        for b in range(lo[1], hi[1] + 1):
            for c in range(lo[2], hi[2] + 1): G[(a, b, c)].append(i)
def buried(p, skip):
    for i in G.get(tuple(np.floor(p / CS).astype(int)), ()):
        if i in skip: continue
        if (np.abs(R[i].T @ (p - v[i, :3])) < v[i, 7:10] / 2 - 1e-3).all(): return True
    return False
def clip(A, B):
    """볼록 다각형 A 를 B 로 자름 (2D, 둘 다 반시계)"""
    out = A
    for i in range(len(B)):
        a, b = B[i], B[(i + 1) % len(B)]; e = b - a; I = out; out = []
        if len(I) == 0: return []
        sd = [e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0]) for p in I]
        for k in range(len(I)):
            p, r, s0, s1 = I[k], I[(k + 1) % len(I)], sd[k], sd[(k + 1) % len(I)]
            if s0 >= 0: out.append(p)
            if (s0 >= 0) != (s1 >= 0): out.append(p + (r - p) * (s0 / (s0 - s1)))
    return out
def area(P):
    P = np.array(P); return 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])) if len(P) > 2 else 0.0
res = []; seen = set()
for k, fs in bins.items():
    n0 = np.array(k, float); L = np.linalg.norm(n0)
    if L == 0: continue
    n0 /= L; ax = int(np.argmax(np.abs(n0))); u = np.eye(3)[(ax + 1) % 3]; u = u - n0 * (u @ n0); u /= np.linalg.norm(u); w_ = np.cross(n0, u)
    D = {}; grid = collections.defaultdict(list)
    for f in fs:
        i, n, P = F[f]; Q = np.stack([P @ u, P @ w_], 1)
        if area(Q) < 0: Q = Q[::-1]
        if area(Q) < AREA * 0.3: continue
        d = float((P @ n0).mean()); lo, hi = Q.min(0), Q.max(0); D[f] = (d, Q, lo, hi, n)
        c0 = np.floor(lo / 24).astype(int); c1 = np.floor(hi / 24).astype(int); dk = int(math.floor(d / 0.5))
        for a in range(c0[0], c1[0] + 1):
            for b in range(c0[1], c1[1] + 1):
                grid[(a, b)].append(f)
    for cell, l in grid.items():
        l.sort(key=lambda f: D[f][0])
        for a in range(len(l)):
            fa = l[a]; da, Qa, la, ha, na = D[fa]
            for b in range(a + 1, len(l)):
                fb = l[b]; db, Qb, lb, hb, nb_ = D[fb]
                if db - da > GAP + 0.25: break
                if F[fa][0] == F[fb][0] or (la > hb - 0.02).any() or (lb > ha - 0.02).any() or na @ nb_ < 0.99995: continue
                pr = (min(fa, fb), max(fa, fb))
                if pr in seen: continue
                seen.add(pr); I = clip(list(Qa), Qb)
                if len(I) < 3: continue
                ar = area(I)
                if ar < AREA: continue
                m = np.mean(I, 0); Pa = F[fa][2]; p = Pa[0] + u * (m[0] - Pa[0] @ u) + w_ * (m[1] - Pa[0] @ w_); p = p + na * ((Pa[0] - p) @ na)
                Pb = F[fb][2]; g = float((Pb[0] - p) @ nb_)
                if abs(g) > GAP: continue
                top = p + na * (max(g, 0) + 0.06)
                sk = {F[fa][0], F[fb][0]}
                if buried(top, sk): continue
                (pa, ka), (pb, kb) = info(F[fa][0]), info(F[fb][0])
                res.append(dict(a=int(F[fa][0]), b=int(F[fb][0]), na=str(names[pa]), nb=str(names[pb]), same=bool(ka == kb), gap=round(g, 4), area=round(ar, 1), p=[round(float(t), 2) for t in p], n=[round(float(t), 2) for t in na], la=str(looks[ka])[:60], lb=str(looks[kb])[:60]))
json.dump(res, open('exports/zfight.json', 'w'), ensure_ascii=False)
import re
g = collections.defaultdict(lambda: [0, 0.0, None, 9])
for r in res:
    s = lambda t: re.sub(r'[\d.]+', '#', t); k = tuple(sorted((s(r['na']), s(r['nb'])))) + ('같은재질' if r['same'] else '다른재질', '윗면' if r['n'][1] > .7 else '아랫면' if r['n'][1] < -.7 else '옆면')
    e = g[k]; e[0] += 1; e[1] += r['area']; e[2] = e[2] or r['p']; e[3] = min(e[3], abs(r['gap']))
print('겹친 쌍', len(res), '묶음', len(g))
for k, e in sorted(g.items(), key=lambda t: -t[1][1])[:int(sys.argv[3]) if len(sys.argv) > 3 else 60]: print(e[0], round(e[1]), round(e[3], 3), e[2], ' | '.join(k))
