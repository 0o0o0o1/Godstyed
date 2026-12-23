# 구운 자루가 견본에서 빠진 데가 없는지 재기 (칼끝이 지워졌던 일 때문에 만듦): 여섯 방향에서 0.012 간격으로 쏘아, 견본은 맞는데 게임용은 비어 있는 곳을 셈. 게임처럼 뒤집힌 면은 없는 것으로 침
#   blender -b --factory-startup -P game_check.py -- <코드> <단계> <이름>   [geo = 굽기 전에 줄인 모양만]  → CHK <이름> 빠진 비율 / 가장 큰 구멍(칸 수·자리)
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); A_ = sys.argv[sys.argv.index('--') + 1:]; NM = A_[2]; GEO = 'geo' in A_; f0 = os.path.join(HERE, 'game_bake.py')
G = {'__file__': f0, '__name__': '__main__'}; sys.argv = [sys.argv[0], '--'] + A_[:3]; sys.path.insert(0, HERE)
exec(compile(open(f0, encoding='utf-8').read().split("\n# 3. " if GEO else "\n# 2. ")[0], f0, 'exec'), G)
import bpy, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def tree(L):
    P, F = [], []
    for me in L: b = len(P); P += [v.co.copy() for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(P, F), P
hi, P = tree([h.data for h in G['HI'].values()])
if not GEO:
    with bpy.data.libraries.load(f'D:/god/exports/weapons/game/{NM}.blend') as (f, t): t.objects = [NM]
lo, Q = tree([q.data for q in G['LO'].values()] if GEO else [t.objects[0].data]); S = .012; n0 = n1 = 0; H = []
lo_ = [min(v[i] for v in P) for i in range(3)]; up = [max(v[i] for v in P) for i in range(3)]; c = V([(a + b) / 2 for a, b in zip(lo_, up)])
for az in (0, 60, 120, 180, 240, 300):
    a = math.radians(az); d = V((math.cos(a), math.sin(a), 0)); r = V((-d.y, d.x, 0)); us = [(v - c).dot(r) for v in P]; u0, u1 = min(us), max(us); nu = int((u1 - u0) / S) + 2; nz_ = int((up[2] - lo_[2]) / S) + 2; M = set()
    for i in range(nu):
        for k in range(nz_):
            o = c - d * 20 + r * (u0 + i * S) ; o.z = lo_[2] + k * S
            if hi.ray_cast(o, d)[0] is None: continue
            n0 += 1; p = o.copy(); ok = False
            for _ in range(40):
                q, n, _i, _d = lo.ray_cast(p, d)
                if q is None: break
                if n.dot(d) < 0: ok = True; break
                p = q + d * 1e-4
            if not ok: M.add((i, k))
    M = {(i, k) for i, k in M if sum((i + x, k + y) in M for x in (-1, 0, 1) for y in (-1, 0, 1)) >= 6}; n1 += len(M)      # 테두리 한 칸 어긋남은 뺌
    while M:
        st = [M.pop()]; C = []
        while st:
            q = st.pop(); C.append(q)
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    w = (q[0] + x, q[1] + y)
                    if w in M: M.discard(w); st.append(w)
        H.append((len(C), az, round(lo_[2] + sum(q[1] for q in C) / len(C) * S, 2), round(u0 + sum(q[0] for q in C) / len(C) * S, 2)))
H.sort(reverse=True); print('CHK %-26s 빠짐 %.3f%%  큰 구멍(칸, 방향, 높이, 옆): %s' % (NM, 100 * n1 / n0, H[:4]), flush=True)
