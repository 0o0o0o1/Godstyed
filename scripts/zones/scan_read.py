# Studio 기록에서 ZSCAN 줄을 읽어 exports/zones/scan.json 으로.  python scripts/zones/scan_read.py [구역이름]  → 표 출력
import glob, json, os, re, sys, collections
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "zones"); os.makedirs(E, exist_ok=True)
runs = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs\*Studio*last.log")), key=os.path.getmtime)[-3:]:
    for line in open(f, encoding="utf-8", errors="replace"):
        m = re.search(r"ZSCAN\|(\d+)\|(.*)", line)
        if m: runs[int(m[1])].append(m[2].rstrip())
t = max(runs); out = collections.defaultdict(list)
for l in runs[t]:
    if l.startswith("END"): print("묶음", l); continue
    for r in l.split(";"):
        a = r.rsplit(",", 9)
        if len(a) < 10: continue
        z, k = a[0].split("|", 1); out[z].append(dict(k=k, n=int(a[1]), vis=int(a[2]), b=[float(v) for v in a[3:9]], col=a[9] == "1"))
json.dump(out, open(os.path.join(E, "scan.json"), "w", encoding="utf-8"), ensure_ascii=False)
for z in out: print(z, len(out[z]))
if len(sys.argv) > 1:
    for e in sorted(out[sys.argv[1]], key=lambda e: -(e["b"][3] - e["b"][0]) * (e["b"][5] - e["b"][2])): print("%-70s n%d v%d c%d  x %.0f~%.0f y %.1f~%.1f z %.0f~%.0f" % (e["k"][:70], e["n"], e["vis"], e["col"], e["b"][0], e["b"][3], e["b"][1], e["b"][4], e["b"][2], e["b"][5]))
