# 군 대피소 배치표 → exports/shelter_place.lua (2026-12-22, docs/zones/Town2_외관기획.md 1번). 자리·각도는 여기가 원본.
#   python scripts/shelter_place.py  → 겹침 검사(위에서 본 네모) + 배치 그림 exports/shelter_plan.png + lua (틀 = shelter_place.lua)
# 좌표 = Studio 월드 (x 동, z 남). yaw = CFrame.Angles(0, rad(yaw), 0). 새 소품(Kit18)·헬기의 앞(간판 면·문)은 로컬 −X: 서 0, 남 90, 동 180, 북 −90.
import json, math, os, random, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, "..", "exports")
ids = json.load(open(os.path.join(E, "texture_ids.json"), encoding="utf-8")); kit = json.load(open(os.path.join(E, "shelter_kit_info.json"))); heli = json.load(open(os.path.join(E, "heli", "heli_info.json")))
rng = random.Random(2203)
P, A, R, F, Q, W, S = "Plaza", "Kit13", "Kit15", "Kit16", "Kit17", "Wrecks", "Kit18"
# 겹침 검사용 반폭 (로컬 x, z)
HALF = {"HescoA": (6.4, 2.2), "HescoB": (6.5, 2.4), "HescoC": (6.5, 2.4), "SandbagWall": (6.5, 1.1), "BarbedWire": (5, 1.1), "JerseyBarrier": (5, 1.1), "IronFence": (6.3, .3), "ReliefTent": (8, 5), "Cot": (3.2, 1.3), "SupplyCrates": (3.3, 1.4), "MilitaryTruck": (13, 5), "BurntBus": (18, 5), "TreeA": (2, 2), "TreeB": (2, 2),
        "CheckpointBooth": (3.5, 3.5), "TentA": (17.6, 9.6), "TentB": (17.6, 9.8), "TentC": (17.2, 9.2), "Gate": (1.3, 13.8), "WatchTower": (6.6, 6), "LightTower": (3.2, 3.2), "MissingBoard": (2.6, 7.4), "Latrine": (2, 2), "Generator": (5, 2.5), "WaterTank": (7.2, 5), "Jerry": (2.4, 1.3),
        "CamoNet": (.1, .1), "Table": (3.1, 1.3), "Duck": (.1, .1), "SignPost": (.4, .4), "SB_Wall_S": (3.5, 1), "SB_Wall_L": (6.5, 1.2), "SB_Wall_Burst": (5, 2.4), "SB_Loose": (4, 3), "BW_Coil_S": (3, 1.4), "BW_Coil_L": (4.5, 1.4), "Heli": (24, 6.5)}
HALF_W = {"Sedan": (13.2, 5.4), "Hatch": (11.5, 5.2), "Van": (13.6, 5.5), "Pickup": (13.6, 5.6)}
ITEMS = []                                                                 # (묶음 모델, 재고, 이름, x, z, yaw, dy, roll)


def put(zone, src, name, x, z, yaw=0, dy=0.0, roll=0, chk=True): ITEMS.append((zone, src, name, round(x, 2), round(z, 2), round(yaw, 1), dy, roll, chk))


class At:                                                                  # 어떤 자리 기준으로 놓기 (Studio 로컬 lx, lz)
    def __init__(s, x, z, yaw): s.x, s.z, s.y = x, z, yaw; r = math.radians(yaw); s.c, s.s = math.cos(r), math.sin(r)
    def put(s, zone, src, name, lx, lz, yaw=0, dy=0.0, roll=0, chk=False): put(zone, src, name, s.x + lx * s.c + lz * s.s, s.z - lx * s.s + lz * s.c, s.y + yaw, dy, roll, chk)


# ---------------- 방벽 둘레 ----------------
def hes(): return rng.choice(("HescoA", "HescoA", "HescoA", "HescoB", "HescoB"))


def wall(ax, fix, a, b, gaps=(), swap=(), stack=(), wire=(), burst=()):              # ax x = 동서 줄(z 고정), z = 남북 줄(x 고정)
    n = round((b - a) / 13.0); st = (b - a) / n
    for i in range(n):
        c = a + st * (i + .5)
        if any(g0 < c < g1 for g0, g1 in gaps): continue
        j, yw = rng.uniform(-.35, .35), rng.uniform(-1.6, 1.6); x, z, y = (c, fix + j, yw) if ax == "x" else (fix + j, c, 90 + yw)
        if i in swap: put("Perimeter", A, "SB_Wall_L", x, z, y); put("Perimeter", A, "SB_Wall_S", x + (rng.uniform(-.8, .8) if ax == "x" else 0), z, y + rng.uniform(-2, 2), 2.55, 0, False); continue
        if i in burst: put("Perimeter", S, "HescoC", x, z, y + rng.choice((0, 180))); continue
        k = "HescoA" if i in stack else hes(); put("Perimeter", S, k, x, z, y + rng.choice((0, 180)))
        if i in stack: put("Perimeter", S, hes(), x + (.9 if ax == "x" else 0), z + (0 if ax == "x" else .9), y + rng.uniform(-2, 2) + rng.choice((0, 180)), 3.85, 0, False)
        elif i in wire: put("Perimeter", P, "BarbedWire", x, z, y + rng.uniform(-3, 3), 3.75, 0, False)


wall("x", -1088, 153.5, 217.5, swap=(2,), stack=(4,), wire=(0, 3))
wall("x", -1088, 246.4, 396, stack=(0, 7), wire=(1, 5, 6), burst=(8,))
wall("z", 394, -1085.6, -806, gaps=((-914, -866),), swap=(5,), stack=(0, 8, 20), wire=(1, 2, 6, 11, 18), burst=(10, 17))
wall("x", -806, 306, 392, gaps=((330, 342),), wire=(1,), burst=(4,))
wall("z", 150, -1085.6, -1001, gaps=((-1052, -1036),), wire=(0, 1))
for s, n, x, z, y in ((S, "HescoB", 382.5, -919, 38), (S, "HescoC", 385, -861.5, 128), (A, "SB_Wall_Burst", 399.5, -904, 70), (A, "SB_Loose", 388, -875, 20), (A, "BW_Coil_L", 400, -896, 74), (A, "SB_Loose", 372.5, -923, 120), (A, "SB_Wall_Burst", 151, -1043.2, 96), (A, "SB_Loose", 157.5, -1038, 200), (A, "BW_Coil_S", 146, -1037, 60)):
    put("Perimeter", s, n, x, z, y)
# ---------------- 정문·등록 ----------------
G = "Gate"
put(G, S, "Gate", 232, -1088, -90); put(G, S, "WatchTower", 254.5, -1077, 180); put(G, S, "LightTower", 207, -1080, 25); put(G, S, "SignPost", 244.5, -1064, -82)
put(G, P, "JerseyBarrier", 240, -1096, 8); put(G, P, "JerseyBarrier", 228, -1100, -11); put(G, P, "JerseyBarrier", 226, -1070, 5); put(G, P, "JerseyBarrier", 238.5, -1077.5, -14)
put(G, A, "SB_Wall_L", 217, -1079, 74); put(G, S, "MissingBoard", 254, -1036, 0); put(G, S, "CamoNet", 273, -1060, 4)
c = At(273, -1060, 4); c.put(G, S, "Table", -4, -1.5, 86, chk=True); c.put(G, S, "Table", 3.5, 1.5, 95, chk=True); c.put(G, P, "SupplyCrates", 8, -5.2, 5, chk=True); c.put(G, R, "ST_ChairFallen", -7.5, .8, 40); c.put(G, R, "ST_Chair", 6.8, 2.4, 80); c.put(G, F, "AB_CaseOpen", .4, 5.8, 60); c.put(G, S, "Jerry", -8, 5.6, 20, chk=True)
for i, (x, z, y) in enumerate(((230.5, -1054, 88), (231.6, -1045.5, 93), (229.8, -1037, 84), (233, -1028, 97), (231, -1019.5, 90))): put(G, S, "Duck", x, z, y, -.06, 0, False)
# ---------------- 천막 줄 ----------------
T = "Tents"


def bunks(t, side, back, seed):                                            # 큰 천막 안 침대·짐
    r = random.Random(seed)
    for i, lx in enumerate(side):
        if i == r.randrange(len(side)): t.put(T, P, "Cot", lx, 5.6, r.uniform(-25, 25), 1.25, 96)
        else: t.put(T, P, "Cot", lx, 7.0, r.uniform(-4, 4))
    for lx in back: t.put(T, P, "Cot", lx, -7.0, r.uniform(-6, 6))
    for nm, lx, lz in (("AB_Case", side[0] + 2.2, 4.3), ("AB_Duffel", side[-1] - 1.5, 4.2), ("AB_Clothes", 2.0, 2.2)): t.put(T, F, nm, lx, lz, r.uniform(0, 360))
    t.put(T, R, "SL_Bedroll", 11, -3.2, r.uniform(70, 110)); t.put(T, R, "SL_Mattress", -12.6, -.4, r.uniform(0, 20))


t = At(180, -1064, 180.0); t.put(T, S, "TentA", 0, 0, chk=True); bunks(t, (-12.6, -4.4, 3.8, 12), (11.6,), 4)
put(T, S, "TentB", 181, -1036, 178); put(T, S, "TentC", 184, -1008.5, 184)
c = At(184, -1008.5, 184); c.put(T, P, "Cot", 3, 6, 12); c.put(T, P, "Cot", -9, -5, 160, 1.25, 94); c.put(T, F, "AB_Clothes", -2, 1.5, 50); c.put(T, P, "WeedBush", 10, 4, 0)
t = At(376, -1062, 90); t.put(T, S, "TentA", 0, 0, chk=True); bunks(t, (-12.2, -4, 4.2, 12.4), (12,), 9)
put(T, S, "TentB", 376, -1020, 92); put(T, S, "TentC", 291, -897, 101)
c = At(291, -897, 101); c.put(T, P, "Cot", 9, 5.5, 8); c.put(T, P, "SupplyCrates", -10, 5, 80); c.put(T, F, "AB_Duffel", 2, -3, 0)
for x, z, y in ((337, -1041, 98), (333, -1021, 83)): put(T, P, "ReliefTent", x, z, y)
put(T, S, "WaterTank", 338, -1068, 90)
for x, z, y in ((160, -1082.6, 92), (165.2, -1082.9, 88), (170.6, -1082.4, 95)): put(T, S, "Latrine", x, z, y)
c = At(319, -1047, 0); c.put(T, R, "CF_FireBrick", 0, 0, 20); c.put(T, R, "ST_Log", 4.6, 1.0, 80); c.put(T, R, "ST_Crate", -2.6, 3.6, 30); c.put(T, R, "ST_ChairFallen", 1.4, -4.6, 110); c.put(T, R, "CK_Cans", -3.4, -1.8, 0); c.put(T, R, "ST_Wood", 3.8, 4.8, 15)
put(T, A, "DR_Burnt", 327.6, -1052, 0); put(T, F, "AB_Cart", 246, -1012, 200); put(T, A, "SB_Loose", 320, -1003, 8); put(T, A, "SB_Wall_S", 342, -1000, 100)
# ---------------- 추락한 헬기 ----------------
C = "CrashSite"; HX, HZ, HY = 332, -938, -41
put(C, "Heli", "Heli", HX, HZ, HY, -.35); h = At(HX, HZ, HY)
h.put(C, P, "SupplyCrates", 6.5, 17.5, 30, chk=True); h.put(C, Q, "WP_BoxSpill", -1.0, 13.5, 60); h.put(C, F, "AB_Duffel", -12, 11.5, 0); h.put(C, Q, "WP_LoadBox", 0.5, -14.5, 20, chk=True); h.put(C, P, "SupplyCrates", -28.5, 9, 74, chk=True); h.put(C, F, "AB_Case", 17, 12.5, 40)
for n, lx, lz, y in (("AB_Duffel", 2.2, -2.4, 30), ("AB_Clothes", -4.6, -2.2, 110), ("AB_CaseOpen", .2, 1.2, 200)): h.put(C, F, n, lx, lz, y, 99)          # 99 = 헬기 바닥 위 (기울기 따라감)
put(C, S, "HescoC", 308.5, -921, 62); put(C, A, "SB_Wall_L", 303, -962, 24); put(C, A, "SB_Wall_Burst", 288, -953, -40); put(C, P, "JerseyBarrier", 361.5, -958, 70); put(C, P, "JerseyBarrier", 281, -935, 96); put(C, A, "DR_BurntFallen", 356, -929, 30); put(C, A, "DR_Fallen", 364, -893, 110)
put(C, W, "Wreck_Pickup_Burnt_V", 368, -975, 108); put(C, S, "LightTower", 283, -972, 200)
# ---------------- 학교 앞마당: 야외 진료소·수송 트럭 (정문 x 154~160 앞은 비움) ----------------
Y = "Yard"
put(Y, S, "CamoNet", 211, -968, -5); c = At(211, -968, -5)
for lx, lz, y in ((-9, -5, 88), (-4.4, -5.6, 93), (.6, -5, 86), (-8.6, 4, 95), (-3.8, 4.4, 88)): c.put(Y, P, "Cot", lx, lz, y, chk=True)
c.put(Y, P, "Cot", 3.4, 5.2, 40, 1.25, 95); c.put(Y, S, "Table", 9.4, -3.5, 4, chk=True); c.put(Y, P, "SupplyCrates", 9.6, 4.6, 82, chk=True); c.put(Y, R, "ST_ChairFallen", 6, -.6, 200)
for n, lx, lz, y in (("AB_Clothes", -12.8, -.4, 30), ("AB_CaseOpen", 4.3, -2.5, 95), ("AB_Duffel", 1.0, .2, 60)): c.put(Y, F, n, lx, lz, y)
for x, z, y in ((218, -1003, 38), (210.5, -996.5, 44), (194.5, -983.6, 36), (186.6, -977.5, 41), (171.5, -966.4, 34)): put(Y, S, "Duck", x, z, y, -.06, 0, False)
put(Y, A, "SB_Wall_L", 143, -964, 14); put(Y, A, "SB_Wall_Burst", 174.5, -963, -12); put(Y, A, "SB_Wall_S", 133, -971, 66); put(Y, A, "BW_Coil_S", 146, -970, 20)
put(Y, P, "MilitaryTruck", 106, -975, -9); put(Y, P, "SupplyCrates", 125, -984, 28); put(Y, Q, "WP_LoadBox", 89, -987, 12); put(Y, Q, "WP_PalletLow", 97, -990, -20); put(Y, F, "AB_Duffel", 122, -978, 0); put(Y, A, "DR_OD", 86, -969, 0)
put(Y, S, "HescoB", 273, -1003, 33); put(Y, A, "SB_Loose", 262.5, -1003, 80); put(Y, P, "JerseyBarrier", 214, -985.6, 24); put(Y, F, "AB_StrollerFallen", 203, -990.4, 250)
# ---------------- 차량·보급 ----------------
D = "Depot"
put(D, P, "MilitaryTruck", 318, -823, 9); put(D, P, "MilitaryTruck", 365, -846, 72); put(D, S, "WatchTower", 382, -817.5, 0); put(D, S, "Generator", 341, -866, 17); put(D, S, "CamoNet", 303, -852, 12)
c = At(303, -852, 12)
for s, n, x, z, y in ((Q, "WP_LoadBox", -7, -3.6, 6), (Q, "WP_LoadWrap", -1.4, -4.2, -8), (Q, "WP_PalletStack", 5.0, -3.6, 12), (P, "SupplyCrates", -6.4, 3.4, 4), (P, "SupplyCrates", 6.2, 4.6, -10), (S, "Jerry", 10.4, -1.2, 80), (Q, "WP_LoadCrate", .3, 1.8, 14)): c.put(D, s, n, x, z, y, chk=True)
for s, n, x, z, y in ((Q, "WP_Tires", 338, -832, 40), (Q, "WP_PalletLow", 344, -815, 10), (A, "DR_OD", 349.5, -818, 0), (A, "DR_OD", 352.9, -816.2, 50), (A, "DR_Red", 352, -821.6, 0), (Q, "WP_ReelRoll", 384, -836, 30), (P, "JerseyBarrier", 297, -808, 40), (P, "JerseyBarrier", 283, -803, -8), (P, "JerseyBarrier", 336, -845, 100)): put(D, s, n, x, z, y)
# ---------------- 문 밖 줄: 못 들어온 사람들 ----------------
L = "Queue"
for x, y, r in ((158, 1, 0), (171, -2, 0), (184, 3, 0), (203, -4, 0), (215, 14, 0)): put(L, P, "IronFence", x, -1099.6, y)
put(L, P, "IronFence", 193.4, -1096.6, 24, .35, 82, False)
put(L, P, "BurntBus", 99, -1060, 66); put(L, W, "Wreck_Van_Rust_Beige", 126, -1030, 24); put(L, W, "Wreck_Sedan_Rust_White", 70, -1036, 81); put(L, W, "Wreck_Hatch_Crash_Green", 129, -1080, 162); put(L, P, "CheckpointBooth", 141, -1064, 90)
for n, x, z, y in (("AB_Case", 164, -1095, 20), ("AB_CaseOpen", 176, -1095.4, 200), ("AB_Clothes", 185, -1093.6, 70), ("AB_Stroller", 200, -1093.2, 140), ("AB_Duffel", 207.4, -1095, 0), ("AB_Cart", 212, -1093.6, 250), ("AB_Case", 139, -1090, 100), ("AB_Duffel", 112, -1088, 10), ("AB_Duffel", 109, -1041, 80), ("AB_CartFallen", 84, -1019, 60)): put(L, F, n, x, z, y)
# ---------------- 학교 뒤·나무 ----------------
N = "Plants"
for n, x, z, y in (("TreeB", 78, -1086, 40), ("TreeA", 132, -1003, 200), ("TreeB", 236, -812, 10), ("TreeA", 112, -808, 140), ("TreeA", 281, -790, 300)): put(N, P, n, x, z, y)
put(N, W, "Wreck_Hatch_Rust_Yellow", 168, -812, 14); put(N, Q, "WP_Skip", 200, -820, 82); put(N, P, "Bench", 140, -805, 180); put(N, P, "JerseyBarrier", 262, -826, 30)
TUFT = []


def tuft(x, z, bush=.12): TUFT.append(("WeedBush" if rng.random() < bush else rng.choice(("GrassTuft", "GrassTuft", "GrassStrip")), round(x, 1), round(z, 1), rng.randrange(360), round(rng.uniform(.7, 1.15), 2)))


for zone, s, n, x, z, y, dy, roll, chk in list(ITEMS):                     # 벽·천막 발치에 풀 (고르지 않게)
    if n in ("HescoA", "HescoB", "HescoC", "SB_Wall_L") and dy == 0 and rng.random() < .42:
        a = At(x, z, y); lx, lz = rng.uniform(-5, 5), rng.choice((-1, 1)) * rng.uniform(3.4, 4.6); tuft(a.x + lx * a.c + lz * a.s, a.z - lx * a.s + lz * a.c)
    if n in ("TentB", "TentC", "BurntBus", "MilitaryTruck", "Gate") or n.startswith("Wreck"):
        a = At(x, z, y); hx, hz = HALF.get(n) or HALF_W[n.split("_")[1]]
        for _ in range(3): lx, lz = (rng.uniform(-hx, hx), rng.choice((-1, 1)) * (hz + rng.uniform(1.2, 2.6))); tuft(a.x + lx * a.c + lz * a.s, a.z - lx * a.s + lz * a.c, .3)
for cx, cz, n in ((215, -806, 6), (130, -822, 5), (92, -1010, 5), (274, -915, 4), (108, -1096, 3), (386, -950, 4), (352, -996, 3)):
    for _ in range(n): tuft(cx + rng.gauss(0, 7), cz + rng.gauss(0, 4), .22)


# 구역 모델을 100스터드 안팎 덩어리로 나눔 (멀리서 SLIM 한 덩어리로 그려지게)
def split(zone, x, z):
    if zone == "Perimeter": return "Perimeter_" + ("W" if x < 160 else "N1" if z < -1070 and x < 235 else "N2" if z < -1070 else "S" if z > -812 else "E1" if z < -985 else "E2" if z < -890 else "E3")
    if zone == "Tents": return "Tents_" + ("W" if x < 250 else "E")
    if zone == "Yard": return "Yard_" + ("W" if x < 150 else "E")
    return zone


ITEMS = [(split(i[0], i[3], i[4]),) + i[1:] for i in ITEMS]
# ---------------- 검사: 위에서 본 네모끼리 ----------------
def rect(x, z, yaw, hx, hz): a = At(x, z, yaw); return [(x + lx * a.c + lz * a.s, z - lx * a.s + lz * a.c) for lx, lz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz))]


def depth(p, q):                                                           # 겹친 깊이 (분리축)
    best = 1e9
    for poly in (p, q):
        for i in range(4):
            ex, ez = poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]; l = math.hypot(ex, ez); nx, nz = -ez / l, ex / l
            a = [v[0] * nx + v[1] * nz for v in p]; b = [v[0] * nx + v[1] * nz for v in q]; best = min(best, min(max(a), max(b)) - max(min(a), min(b)))
    return best


half = lambda n: HALF.get(n) or (HALF_W[n.split("_")[1]] if n.startswith("Wreck") else (1.6, 1.6))
RS = [("%s@%d,%d" % (n, x, z), rect(x, z, y, *half(n))) for zone, s, n, x, z, y, dy, roll, chk in ITEMS if chk]
hx = At(HX, HZ, HY); tail = At(HX + 30 * hx.c + 11.5 * hx.s, HZ - 30 * hx.s + 11.5 * hx.c, HY - 27); RS.append(("헬기 꼬리", rect(tail.x, tail.z, tail.y, 13, 3)))
RS += [("헬기 문", rect(HX - 5.5 * hx.c + 15.2 * hx.s, HZ + 5.5 * hx.s + 15.2 * hx.c, HY - 24, 4.4, 3)), ("학교", rect(157, -910, 0, 83, 47)), ("학교 동쪽 덩굴", rect(236, -910, 0, 6, 44))]
RS += [("캠프 천막", rect(x, z, 90, 8, 5.2)) for x, z in ((304, -1065), (301, -1041), (297, -1001))] + [("캠프 상자", rect(297, -1078, 90, 3.3, 1.4)), ("캠프 모래", rect(304, -1074, 0, 3.6, 1)), ("캠프 모래2", rect(292, -1015, 0, 3.6, 1)), ("큰길 보도", rect(230, -1112, 0, 180, 8)), ("동쪽 보도", rect(411, -940, 90, 180, 8)), ("검문소 벽", rect(39, -916, 90, 6, 2))]
bad = 0
for i in range(len(RS)):
    for j in range(i + 1, len(RS)):
        d = depth(RS[i][1], RS[j][1]); wallish = all(k in ("HescoA", "HescoB", "HescoC", "SB_Wall_L") for k in (RS[i][0].split("@")[0], RS[j][0].split("@")[0]))
        if d > (.9 if wallish else .15): bad += 1; print("겹침 %.1f  %s × %s" % (d, RS[i][0], RS[j][0]))
boxes = [r for n, r in RS if not n.startswith("큰길")]
TUFT = [t for t in TUFT if all(depth(rect(t[1], t[2], 0, .8, .8), r) < .1 for r in boxes)]
print("놓을 것 %d, 풀 %d, 겹침 %d" % (len(ITEMS), len(TUFT), bad))
# ---------------- 그림 ----------------
from PIL import Image, ImageDraw
k = 4; X = lambda x: (x - 40) * k; Z = lambda z: (z + 1125) * k; im = Image.new("RGB", (380 * k, 350 * k), (120, 104, 82)); d = ImageDraw.Draw(im)
col = {"Perimeter": (190, 175, 130), "Gate": (220, 190, 70), "Tents": (110, 130, 80), "CrashSite": (200, 80, 60), "Depot": (90, 120, 150), "Queue": (170, 110, 160), "Plants": (60, 130, 60), "Yard": (90, 170, 170)}
d.polygon([(X(a), Z(b)) for a, b in rect(157, -910, 0, 83, 47)], fill=(80, 80, 84))
for zone, s, n, x, z, y, dy, roll, chk in ITEMS: d.polygon([(X(a), Z(b)) for a, b in rect(x, z, y, *half(n))], fill=col[zone.split("_")[0]], outline=(20, 20, 20))
for n, r in RS[-13:]: d.polygon([(X(a), Z(b)) for a, b in r], outline=(255, 255, 255))
for t in TUFT: d.ellipse([X(t[1]) - 4, Z(t[2]) - 4, X(t[1]) + 4, Z(t[2]) + 4], fill=(120, 170, 70))
im.save(os.path.join(E, "shelter_plan.png"))
# ---------------- lua ----------------
num = lambda v: ", ".join("%g" % q for q in v)


def tex(k):
    if k == "HullA" or k.endswith("B") and k in ("TopB", "TailB", "LooseB"): g = ids["Heli"]["Heli" + k[-1]]; return "%s = { %s, %s, %s, %s, RGB(255, 255, 255) }," % (k, g["Color"], g["Normal"], g["Roughness"], g["Metalness"])
    g, cn, nn, rn, mn, tone, _ = kit["skin"][k]; I = lambda n, ch: str(ids[g][n][ch]) if n and ch in ids[g].get(n, {}) else "false"; return "%s = { %s, %s, %s, %s, RGB(%s) }," % (k, I(cn, "Color"), I(nn, "Normal"), I(rn, "Roughness"), I(mn, "Metalness"), num(tone))


HP = {"Inner": ("Fabric", (74, 74, 60)), "Floor": ("CorrodedMetal", (112, 106, 92)), "Seat": ("Fabric", (86, 80, 54)), "Trim": ("SmoothPlastic", (40, 40, 40)), "Tire": ("Rubber", (36, 35, 34)), "Glass": ("Glass", (60, 70, 74)), "GlassCrack": ("Glass", (165, 170, 165))}
C_ = {"SH" + n: v for n, v in kit["cols"].items()}
R_ = {"KIT": str(int(ids["_models"]["ShelterKit"])), "HELI": str(int(ids["_models"]["CrashedHeli"])), "SA": "\n\t".join(tex(k) for k in list(kit["skin"]) + ["HullA", "TopB", "TailB", "LooseB"]),
      "PLAIN": "\n\t".join("%s = { Enum.Material.%s, RGB(%s) }," % (k, v[0], num(v[1])) for k, v in {**kit["plain"], **HP}.items()), "CENTERS": "\n\t".join("%s = V(%s)," % (k, num(v)) for k, v in sorted({**kit["centers"], **heli["centers"]}.items())),
      "COLS": "\n\t".join("%s = { %s }," % (k, ", ".join("{ %s }" % num(b) for b in v)) for k, v in C_.items()), "HCOLS": "\n\t".join('{ "%s", CFrame.new(%s, %s), V(%s) },' % (n, num(p), num(m), num(s)) for n, p, s, m in heli["cols"]),
      "ITEMS": "\n\t".join('{ "%s", "%s", "%s", %s },' % (a, b, c, num((x, z, y, dy, r))) for a, b, c, x, z, y, dy, r, _ in ITEMS), "TUFT": "\n\t".join('{ "%s", %s },' % (t[0], num(t[1:])) for t in TUFT), "HPOS": num((HX, HZ, HY))}
s = open(os.path.join(H, "shelter_place.lua"), encoding="utf-8").read()
for k_, v in R_.items(): assert s.count("--@%s@" % k_) == 1, k_; s = s.replace("--@%s@" % k_, v)
open(os.path.join(E, "shelter_place.lua"), "w", encoding="utf-8", newline="\n").write(s); print("lua", len(s))
