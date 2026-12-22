# Studio 기록의 TWCOL| 줄 → exports/pileups/ground.json
import glob, os, json
logs = sorted(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Roblox\logs\*Studio*last.log')), key=os.path.getmtime)[::-1]
runs = {}
for log in logs[:2]:
    for line in open(log, encoding='utf-8', errors='replace'):
        i = line.find('TWCOL|')
        if i >= 0:
            f = line[i:].rstrip('\n').split('|', 4)
            if len(f) == 5: runs.setdefault(f[1], {}).setdefault(f[2], []).append(f[4])
    if runs: break
r = max(k for k in runs if 'END' in runs[k]); out = {}; bad = 0
for k, ls in runs[r].items():
    if k == 'END': continue
    out[k] = []
    for l in ls:
        for s in l.split(';'):
            q = s.split(',')
            if len(q) == 11: out[k].append([q[0]] + [float(x) for x in q[1:]])
            else: bad += 1
os.makedirs('exports/pileups', exist_ok=True); json.dump(out, open('exports/pileups/ground.json', 'w'))
print(len(out), sum(map(len, out.values())), '깨짐', bad)
