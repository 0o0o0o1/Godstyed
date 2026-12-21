# 빌라 이끼·덩굴 배치 코드 만들기: 모델 ID(texture_ids.json _models.Villa_IvyCH)·가운데 좌표를 villa_ivy_place.lua 틀에 채워 exports/ 로.
#   python scripts/villa_ivy_place.py [모델 ID]   (ID 를 주면 texture_ids.json 에 먼저 적음)
import collections, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, "..", "exports"); J = os.path.join(E, "texture_ids.json")
ids = json.load(open(J, encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
if len(sys.argv) > 1:
    ids["_models"]["Villa_IvyCH"] = str(int(sys.argv[1]))
    json.dump(ids, open(J, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
cen = json.load(open(os.path.join(E, "Villa_IvyCH_centers.json"), encoding="utf-8"))
s = open(os.path.join(H, "villa_ivy_place.lua"), encoding="utf-8").read()
for k, v in {"MODEL": str(int(ids["_models"]["Villa_IvyCH"])), "CENTERS": "\n\t".join("%s = Vector3.new(%s, %s, %s)," % (k, *v) for k, v in sorted(cen.items()))}.items():
    assert s.count("--@%s@" % k) == 1, k
    s = s.replace("--@%s@" % k, v)
open(os.path.join(E, "villa_ivy_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(cen), "개,", len(s), "자")
