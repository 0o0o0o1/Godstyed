# Studio 기록의 ZGRID 줄(4스터드마다 땅 높이) → exports/zones/grid.json {구역: {x0, z0, t: [[지형]], f: [[바닥 파트 또는 null]]}}
import glob, json, os, re, collections
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "zones")
X0 = {"memorial": -160, "dept": -420, "gas": -150, "clock": -80, "alley": 50}
runs = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(str)))
for f in sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs\*Studio*last.log")), key=os.path.getmtime)[-3:]:
    for line in open(f, encoding="utf-8", errors="replace"):
        m = re.search(r"ZGRID\|(\d+)\|(\w+)\|(-?\d+)\|(.*)", line)
        if m: runs[int(m[1])][m[2]][int(m[3])] += m[4].rstrip()
out = {}
for z, rows in runs[max(runs)].items():
    t, fl = [], []
    for k in sorted(rows):
        a = [c.split(":") for c in rows[k].split(",")]
        t.append([None if c[0] == "n" else int(c[0]) / 100 for c in a]); fl.append([int(c[1]) / 100 if len(c) > 1 else None for c in a])
    out[z] = dict(x0=X0[z], z0=min(rows), t=t, f=fl); v = [h for r in t for h in r if h is not None and h < 30]
    print(z, len(t), len(t[0]), "지형 %.2f~%.2f" % (min(v), max(v)), "바닥 파트 칸", sum(h is not None for r in fl for h in r))
json.dump(out, open(os.path.join(E, "grid.json"), "w"))
