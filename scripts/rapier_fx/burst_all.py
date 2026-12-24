# 터지는 장면 렌더를 나눠 나란히 돌림 (진행 막대 포함).   python burst_all.py <u,d> <game,side> <plate,fx,mist> [장 목록 | all] [동시에 몇 개=4]
#   이미 있는 그림은 건너뜀. 다시 그리려면 끝에 new.   Blender 하나 = 메모리 약 500MB, 이 PC(여유 2~3GB)는 4개까지.
import os, sys, re, subprocess, threading
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
from progress import Progress
from burst_time import N, key
A = [a for a in sys.argv[1:] if a != 'new']; NEW = 'new' in sys.argv; GS, VS, WS = (a.split(',') for a in A[:3]); FR = A[3] if len(A) > 3 else 'all'; J = int(A[4]) if len(A) > 4 else 4
O = os.path.join(H, '..', '..', 'exports', 'rapier_fx', 'burst'); B = os.environ.get('BLENDER', 'D:/Programs/Blender/blender.exe'); TODO = []
for g in GS:
    fs = list(range(N[g])) if FR == 'all' else [int(x) for x in FR.split(',') if int(x) < N[g]]
    for v in VS:
        for w in WS:
            if w == 'plate': u = {}; [u.setdefault(key(g, f), f) for f in fs]; q = [f for k, f in u.items() if NEW or not all(os.path.exists(os.path.join(O, f'{g}_{v}_{l}_{k}.png')) for l in ('dark', 'day', 'spill'))]
            else: q = [f for f in fs if NEW or not os.path.exists(os.path.join(O, f'{g}_{v}_{w}_{f:03d}.png'))]
            if q: TODO.append((g, v, w, q))
cost = {'plate': 5., 'fx': 1.2, 'mist': .5}; tot = sum(len(t[3]) for t in TODO); share = sum(len(q) * cost[w] for *_, w, q in TODO) / J or 1; JOB = []
for g, v, w, q in TODO: k = max(1, round(len(q) * cost[w] / share)); JOB += [(g, v, w, q[i::k]) for i in range(k)]
JOB.sort(key=lambda j: -len(j[3]) * cost[j[2]]); lock = threading.Lock(); bad = []; NM = {'u': '언커먼', 'd': '데이사이드', 'game': '게임 시점', 'side': '옆', 'plate': '몸·바닥', 'fx': '나비·얼음', 'mist': '찬 김'}
def work(p):
    while True:
        with lock:
            if not JOB: return
            g, v, w, q = JOB.pop(0)
        c = subprocess.Popen([B, '-b', '--factory-startup', '--python-exit-code', '1', '-t', str(max(2, 15 // J)), '-P', os.path.join(H, 'burst_render.py'), '--', g, v, w, ','.join(map(str, q))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); log = []
        for l in c.stdout:
            log.append(l)
            if l.startswith('SHOT'):
                with lock: p.now(' '.join(NM[x] for x in (g, v, w))); p.step()
        if c.wait(): bad.append((g, v, w)); print('실패', g, v, w, ''.join(log[-12:]), flush=True)
if tot:
    with Progress('서리 나비 장면 그리기', total=tot) as p: T = [threading.Thread(target=work, args=(p,)) for _ in range(J)]; [t.start() for t in T]; [t.join() for t in T]
print('끝', tot, '장, 실패', len(bad)); sys.exit(bool(bad))
