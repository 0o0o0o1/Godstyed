"""Studio 기록의 TWGEO| 줄(scripts/map_geo_dump.lua)을 읽어 exports/map_geo.npz 로 저장 (맵 겹침 검사·트럭 길 찾기에서 같이 씀)."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
logs = sorted(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Roblox\logs\*Studio*last.log')), key=os.path.getmtime)[::-1]
runs, best = {}, None
for log in logs[:3]:
    for line in open(log, encoding='utf-8', errors='replace'):
        i = line.find('TWGEO|')
        if i < 0: continue
        f = line[i:].rstrip('\n').split('|', 4)
        if len(f) < 5: continue
        runs.setdefault(f[1], {}).setdefault(f[2], []).append(f[4])
    if runs: break
run = max(r for r in runs if 'END' in runs[r]); d = runs[run]
names = dict(s.split('=', 1) for l in d['N'] for s in l.split(';')); looks = dict(s.split('=', 1) for l in d['L'] for s in l.split(';') if '=' in s)
P = [s.split(',') for l in d['P'] for s in l.split(';')]; T = [s.split(',') for l in d.get('T', []) for s in l.split(';')]
bad = sum(len(p) != 14 for p in P) + sum(len(t) != 11 for t in T)
P = [p for p in P if len(p) == 14]; T = [t for t in T if len(t) == 11]
np.savez_compressed('exports/map_geo.npz', shape=np.array([p[0] for p in P]), pid=np.array([p[1] for p in P], int), look=np.array([p[2] for p in P], int),
    v=np.array([p[3:] for p in P], float), tid=np.array([t[:2] for t in T], int), tri=np.array([t[2:] for t in T], float).reshape(-1, 3, 3),
    names=np.array([names.get(str(i), '?') for i in range(len(names) + 1)]), looks=np.array([looks.get(str(i), '?') for i in range(len(looks) + 1)]))
print('묶음', run, '파트', len(P), '삼각형', len(T), '이름', len(names), '재질', len(looks), '깨진 줄', bad, '끝표시', d['END'], '실패', d.get('E'))
