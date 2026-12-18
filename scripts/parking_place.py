# 주차 빌딩 배치 코드 만들기: 가운데 좌표(exports/Parking_centers.json)·문짝 자리(Parking_leaves.json)를 parking_place.lua 에 채워 exports/parking_place.lua 로.
#   python scripts/parking_place.py && python scripts/upload_luau.py ParkingPlace exports/parking_place.lua
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
c = json.load(open(os.path.join(D, "exports", "Parking_centers.json"), encoding="utf-8"))
lv = json.load(open(os.path.join(D, "exports", "Parking_leaves.json"), encoding="utf-8"))
s = open(os.path.join(D, "scripts", "parking_place.lua"), encoding="utf-8").read()
assert s.count("--@CENTERS@") == 1 and s.count("--@LEAVES@") == 1
a = s.index("local PK = {\n"); b = s.index("\n}\n", a)                        # 전용 텍스처 ID = texture_ids.json "Parking" (parking_place.lua 의 표도 같이 고침)
t = json.load(open(os.path.join(D, "exports", "texture_ids.json"), encoding="utf-8"))["Parking"]
s = s[:a] + "local PK = {\n" + "\n".join("\t%s = { %s }," % (k, ", ".join(str(v.get(x, "nil")) for x in ("Color", "Normal", "Roughness", "Metalness"))) for k, v in sorted(t.items())) + s[b:]
open(os.path.join(D, "scripts", "parking_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
s = s.replace("--@CENTERS@", "\n\t".join("%s = V(%s, %s, %s)," % (k, *v) for k, v in sorted(c.items())))
s = s.replace("--@LEAVES@", "\n\t".join("{ %s, %s, %s }," % (d["y0"], d["y1"], ", ".join("%s, %s" % (a, b) for a, b in d["quad"])) for d in lv))
open(os.path.join(D, "exports", "parking_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(c), "개 메시,", len(lv), "문짝·팔")
