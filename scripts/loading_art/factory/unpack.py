# Studio 기록(SWG| 줄)에서 공장 맵 자료를 꺼내 exports/loading_factory/sw.json + sw.bin 으로 저장. python scripts/loading_art/factory/unpack.py [묶음번호]
import base64, glob, json, os, sys
import zstandard
OUT = r"D:\god\exports\loading_factory"
runs = {}
for log in sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs\*Studio*last.log")), key=os.path.getmtime)[::-1][:4]:
    for line in open(log, encoding="utf-8", errors="replace"):
        i = line.find("SWG|")
        if i < 0:
            continue
        f = line[i:].split("|")
        if len(f) >= 7:
            runs.setdefault(f[1], {}).setdefault(f[2], {})[int(f[3])] = (int(f[4]), f[5])
run = sys.argv[1] if len(sys.argv) > 1 else max(r for r in runs if "J" in runs[r])
d = runs[run]


def get(k):
    p = d[k]; n = next(iter(p.values()))[0]
    assert len(p) == n, (k, len(p), n)
    return zstandard.ZstdDecompressor().decompress(base64.b64decode("".join(p[i][1] for i in range(1, n + 1))), max_output_size=1 << 28)


j = json.loads(get("J")); blob = bytearray(); bad = []
for i, m in enumerate(j["meshes"], 1):
    if m.get("fail"):
        continue
    try:
        b = get("M%d" % i)
    except Exception as e:
        bad.append((i, str(e)[:60])); m["fail"] = True; continue
    assert len(b) == (m["nv"] * 3 + m["nu"] * 2 + m["nf"] * 6) * 2, i
    m["off"] = len(blob); blob += b
json.dump(j, open(os.path.join(OUT, "sw.json"), "w")); open(os.path.join(OUT, "sw.bin"), "wb").write(blob)
print("묶음", run, "파트", len(j["parts"]), "메시", len(j["meshes"]), "실패", sum(1 for m in j["meshes"] if m.get("fail")), "깨짐", bad, "크기", len(blob))
