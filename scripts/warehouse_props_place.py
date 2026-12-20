# 물류 창고 폐차·소품 배치 코드 만들기 (인수인계 ⑦-24 ⑥). 자리 표 ITEMS 는 여기가 원본.
#   python scripts/warehouse_props_place.py → exports/warehouse_props_place.lua  (먼저 warehouse_props_build.py -- export, 모델 ID 는 texture_ids.json _models.Warehouse_Kit17)
import json, os, re, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, "..", "exports"); sys.path.insert(0, H)
from warehouse_mats import SA, PLAIN
d = json.load(open(os.path.join(E, "WarehouseProps_centers.json"), encoding="utf-8")); cen, cols = d["centers"], d["cols"]
ids = json.load(open(os.path.join(E, "texture_ids.json"), encoding="utf-8"))
keys = {k.rsplit("_", 1)[1] for k in cen}
assert not keys - set(SA) - set(PLAIN), keys - set(SA) - set(PLAIN)
Y_, I_, U_ = 33, 33, 44                    # 레이 시작 높이: 마당(땅 24.5) / 창고 안(28.5, 통로 밑면 38) / 2층 사무실(39.5)
W, K, K3, K5, K6 = "Wrecks", "Kit17", "Kit13", "Kit15", "Kit16"
ITEMS = [
    # 폐차 (앞 = 모델 −X → yaw 0 이면 앞이 서쪽)
    (W, "Wreck_Van_Rust_White", -606, -1754, 9, Y_), (W, "Wreck_Pickup_Crash_Gray", -500, -1812, 64, Y_), (W, "Wreck_Sedan_Burnt_V", -497.5, -1858, -158, Y_),
    # 앞마당 (하역문 사이 벽 밑 · 트레일러 옆)
    (K, "WP_Skip", -583.6, -1764, 1.5, Y_), (K, "WP_PalletStack", -623, -1767, 4, Y_), (K, "WP_Tires", -604, -1767.5, 200, Y_), (K, "WP_ReelFlat", -642, -1767, 0, Y_),
    (K, "WP_BoxSpill", -586, -1751.5, 25, Y_), (K, "WP_Cone", -643.4, -1761.5, 12, Y_), (K, "WP_ConeFallen", -625.5, -1758.5, 130, Y_), (K, "WP_Cone", -580.8, -1748.6, 40, Y_),
    (K3, "DR_Fallen", -624.5, -1761.5, 70, Y_), (K3, "DR_Blue", -601.5, -1763.2, 0, Y_),
    # 뒷골목 (북문 양옆은 비움)
    (K, "WP_PalletStack", -650, -1869, 93, Y_), (K3, "DR_Burnt", -642.8, -1867.0, 0, Y_), (K3, "DR_Red", -645.6, -1866.4, 40, Y_), (K, "WP_PalletLow", -587, -1869, 12, Y_), (K3, "DR_BurntFallen", -592, -1867.4, 20, Y_),
    # 동쪽 들 (폐차 둘레)
    (K, "WP_ReelRoll", -513, -1801, 25, Y_), (K, "WP_LoadCrate", -511.5, -1866, 18, Y_), (K6, "AB_CaseOpen", -490, -1818, 40, Y_), (K6, "AB_Clothes", -489, -1823, 110, Y_), (K3, "DR_OD", -515.5, -1864, 0, Y_),
    # 창고 안 1층 (벽 쪽만)
    (K, "WP_PalletLean", -680.9, -1783, 90, I_), (K, "WP_LoadWrap", -677.4, -1802.6, -9, I_), (K, "WP_PalletStack", -676.6, -1809.2, 76, I_), (K, "WP_LoadCrate", -677.2, -1817.4, 13, I_),
    (K, "WP_RollCage", -664, -1817, -90, I_), (K, "WP_RollCage", -664, -1821.2, -84, I_), (K, "WP_Cone", -644.5, -1788, 5, I_), (K, "WP_ConeFallen", -630, -1801, 50, I_),
    (K, "WP_Jack", -613, -1789, 64, I_), (K, "WP_PalletLean", -659, -1777.1, 180, I_), (K, "WP_LoadBox", -568.6, -1797.5, 6, I_), (K, "WP_PalletLow", -568.2, -1788, 14, I_),
    (K, "WP_BoxSpill", -594.6, -1795, 60, I_), (K3, "DR_Blue", -585.8, -1778.9, 0, I_), (K3, "DR_Red", -581.6, -1779.4, 0, I_),
    # 1층 사무실
    (K, "WP_BoxSpill", -677, -1857, 15, I_), (K5, "ST_ChairFallen", -664, -1830, 40, I_), (K6, "AB_Case", -679, -1847, 80, I_),
    # CK_StoveTop 은 DR_Burnt 위에 얹는 것 (같은 자리, 드럼 yaw = +180)
    # 2층 사무실 = 생존자가 머물던 자리 (서쪽 벽, 문 사이 길은 비움)
    (K5, "SL_Mattress", -677.5, -1855.5, 4, U_), (K5, "SL_Bedroll", -678.6, -1847, -8, U_), (K3, "DR_Burnt", -674.2, -1850.6, 210, U_), (K5, "CK_StoveTop", -674.2, -1850.6, 30, U_), (K5, "CK_Cans", -673.8, -1845.4, 70, U_), (K5, "ST_Crate", -679.3, -1839.9, 88, U_),
    (K6, "AB_Duffel", -674.5, -1858.6, 20, U_), (K5, "ST_Chair", -678.5, -1836.5, 60, U_), (K5, "ST_Pack", -678.4, -1831, 90, U_),
]


def tid(ref, field):
    if ref is None: return "nil"
    g, k = ref.split(":") if ":" in ref else ("Warehouse", ref)
    return str(int(ids[g][k][field]))


num = lambda v: ", ".join("%g" % x for x in v)
R = {
    "MODEL": str(int(ids["_models"]["Warehouse_Kit17"])),
    "SA": "\n\t".join("%s = { %s, RGB(%s) }," % (k, ", ".join(tid(r, f) for r, f in zip(SA[k], ("Color", "Normal", "Roughness", "Metalness"))), num(SA[k][4])) for k in sorted(keys & set(SA))),
    "PLAIN": "\n\t".join("%s = { Enum.Material.%s, RGB(%s) }," % (k, m, num(c)) for k, (m, c, t) in PLAIN.items() if k in keys),
    "CENTERS": "\n\t".join("%s = V(%s)," % (k, num(v)) for k, v in sorted(cen.items())),
    "COLS": "\n\t".join("%s = { %s }," % (k, ", ".join("{ %s }" % num(b) for b in v)) for k, v in cols.items()),
    "ITEMS": "\n\t".join('{ "%s", "%s", %s },' % (i[0], i[1], num(i[2:])) for i in ITEMS),
}
s = open(os.path.join(H, "warehouse_props_place.lua"), encoding="utf-8").read()
for k, v in R.items():
    assert s.count("--@%s@" % k) == 1, k
    s = s.replace("--@%s@" % k, v)
open(os.path.join(E, "warehouse_props_place.lua"), "w", encoding="utf-8", newline="\n").write(s)
print(len(ITEMS), "개 자리,", len(cen), "메시,", len(s), "자")
