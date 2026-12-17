# 경찰서 배치 코드 만들기: 가운데 좌표(exports/Police*_centers.json)·문짝 자리(Police_leaves.json)를 police_place.lua 에 채워 exports/police_place.lua 로.
#   python scripts/police_place.py && python scripts/upload_luau.py PolicePlace exports/police_place.lua
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
c = {}
for n in ("Police", "Police_IvyCH"):
    c.update(json.load(open(os.path.join(D, "exports", n + "_centers.json"), encoding="utf-8")))
lv = json.load(open(os.path.join(D, "exports", "Police_leaves.json"), encoding="utf-8"))
s = open(os.path.join(D, "scripts", "police_place.lua"), encoding="utf-8").read()
assert s.count("--@CENTERS@") == 1 and s.count("--@LEAVES@") == 1
s = s.replace("--@CENTERS@", "\n\t".join("%s = V(%s, %s, %s)," % (k, *v) for k, v in sorted(c.items())))
s = s.replace("--@LEAVES@", "\n\t".join("{ %s, %s }," % (d["y"], ", ".join("%s, %s" % (a, b) for a, b in d["quad"])) for d in lv))
open(os.path.join(D, "exports", "police_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(c), "개 메시,", len(lv), "문짝")
