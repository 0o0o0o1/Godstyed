# 전망대 배치 코드 만들기: 가운데 좌표(exports/Observatory*_centers.json)를 observatory_place.lua 에 채워 exports/observatory_place.lua 로.
#   python scripts/observatory_place.py && python scripts/upload_luau.py ObservatoryPlace exports/observatory_place.lua
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
c = {}
for n in ("Observatory", "Observatory_IvyCH"):
    c.update(json.load(open(os.path.join(D, "exports", n + "_centers.json"), encoding="utf-8")))
s = open(os.path.join(D, "scripts", "observatory_place.lua"), encoding="utf-8").read()
assert s.count("--@CENTERS@") == 1
s = s.replace("--@CENTERS@", "\n\t".join("%s = V(%s, %s, %s)," % (k, *v) for k, v in sorted(c.items())))
open(os.path.join(D, "exports", "observatory_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(c), "개")
