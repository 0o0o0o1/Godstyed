# 물류 창고 배치 코드 만들기: 가운데 좌표·모델 ID·재질 표(warehouse_mats.py → texture_ids.json 숫자)를 warehouse_place.lua 틀에 채워 exports/warehouse_place.lua 로.
#   python scripts/warehouse_place.py   (빠진 재질·ID 가 있으면 여기서 멈춤)
import json, os, re, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, "..", "exports"); sys.path.insert(0, H)
from warehouse_mats import SA, ALPHA, PLAIN
cen = json.load(open(os.path.join(E, "Warehouse_centers.json"), encoding="utf-8"))
ids = json.load(open(os.path.join(E, "texture_ids.json"), encoding="utf-8"))
keys = {k.rsplit("_", 1)[1] for k in cen}
assert len(cen) == 81 and not keys - set(SA) - set(PLAIN), (len(cen), keys - set(SA) - set(PLAIN))


def tid(ref, field):
    if ref is None: return "nil"
    g, k = ref.split(":") if ":" in ref else ("Warehouse", ref)
    return str(int(ids[g][k][field]))


num = lambda v: ", ".join("%g" % x for x in v)
R = {
    "MODEL": str(int(ids["_models"]["Warehouse"])),
    "SA": "\n\t".join("%s = { %s, RGB(%s) }," % (k, ", ".join(tid(r, f) for r, f in zip(SA[k], ("Color", "Normal", "Roughness", "Metalness"))), num(SA[k][4])) for k in sorted(keys & set(SA))),
    "ALPHA": ", ".join("%s = true" % k for k in ALPHA),
    "PLAIN": "\n\t".join("%s = { Enum.Material.%s, RGB(%s), %g }," % (k, m, num(c), t) for k, (m, c, t) in PLAIN.items()),
    "CENTERS": "\n\t".join("%s = V(%s, %s, %s)," % (k, *v) for k, v in sorted(cen.items())),
}
s = open(os.path.join(H, "warehouse_place.lua"), encoding="utf-8").read()
for k, v in R.items():
    assert s.count("--@%s@" % k) == 1, k
    s = re.sub("--@%s@" % k, lambda m: v, s)
open(os.path.join(E, "warehouse_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(cen), "개 메시, 재질", len(keys), "가지,", len(s), "자")
