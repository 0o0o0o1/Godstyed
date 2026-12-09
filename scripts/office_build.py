# 사무실 빌딩 (2026-12-09 블록아웃 기준으로 다시 만듦)
# 실행: 백그라운드 Blender — D:\blender.exe -b --factory-startup --python <러너>, 러너는 이 파일을 exec 한 뒤 build_office() → export_office().
# 원본 = scripts/data/office_blockout.txt (Studio Workspace.Office_Blockout 1,609개, 길 찾기 시험을 통과한 설계). 다른 build 스크립트를 exec 하지 않음.
# 좌표 하나: 설계 lx(동+) ly(위, 0 = 월드 0.5) lz(남+) = Roblox 모델 로컬. 모델 원점 월드 (−646.59, 0.5, 100), 회전 없음.
#   Blender = (−lx, lz, ly). Office_centers.json 에 메시마다 꼭짓점 범위 가운데(Roblox 로컬)를 적음 → MeshPart 위치 = 원점 + 가운데.
# 칸 격자 방식 (hospital_main_build.py 와 같음): 직각 부재를 상자(add/cut)로 적고 격자 칸마다 재질 하나 → 채운 칸·빈 칸 사이 면만 만듦.
#   → 안쪽 면·같은 평면에 겹친 면이 원리적으로 안 생김. 큰 사각형으로 합친 뒤 T 자 꼭짓점은 모서리를 나눠 없앰.
# 블록아웃에 없는 것은 규칙으로 더함: 바깥 띠(층 사이 노출 골재 띠·굽돌·갓돌, 띠 이음 홈), 창틀·멀리언·창턱, 로비 유리벽 틀, 바깥문 틀·셔터,
#   실내 문틀, 계단 단(16단), 회의실 유리벽 틀, 아트리움 유리 난간, 계단 난간, 유리(일부 깨짐·조각).
# 충돌 = 블록아웃 상자 그대로(계단·출입 경사판은 쐐기 그대로) + 바깥 띠 + 깨지지 않은 창.
# 텍스처 UV (docs/zones/Town_이어서할일.md 0-13 텍스처 기획):
#   ext 32 스터드 타일, 벽면(평면)마다 오프셋 / band 16×8, 홈으로 나뉜 띠 판마다 오프셋 / plaster 16, v = 층 바닥에서 높이, 평면마다 오프셋·뒤집기
#   바닥·천장·지붕은 월드 좌표 그대로(타일 격자가 이어져야 하므로).
import bpy, bmesh, math, random, bisect, json, os
import numpy as np
from mathutils import Vector

ROOT = r"D:\god"
DATA = os.path.join(ROOT, "scripts", "data", "office_blockout.txt")
OUT = os.path.join(ROOT, "exports")
ORIGIN_WORLD = (-646.59, 0.5, 100.0)
W, D = 220.0, 130.0
FTOP = [0.3, 16.3, 32.3, 48.3, 64.3]
ROOF_TOP = 80.3

# 격자 재질
EXT, BAND, TRIM, SLAB, INT, STAIR, METAL, COL = 1, 2, 3, 4, 5, 6, 7, 8
# 면 재질
FM = ["", "ext", "band", "trim", "plaster", "ceil", "roof", "carpet", "stone", "tile", "conc", "server", "metal"]
F_EXT, F_BAND, F_TRIM, F_PLASTER, F_CEIL, F_ROOF, F_CARPET, F_STONE, F_TILE, F_CONC, F_SERVER, F_METAL = range(1, 13)
UVS = {"ext": (32.0, 32.0), "band": (16.0, 8.0), "trim": (8.0, 8.0), "plaster": (16.0, 16.0), "ceil": (16.0, 16.0),
       "roof": (32.0, 32.0), "carpet": (16.0, 16.0), "stone": (16.0, 16.0), "tile": (8.0, 8.0), "conc": (16.0, 16.0),
       "server": (8.0, 8.0), "metal": (8.0, 8.0), "glass": (8.0, 8.0)}
RGB = {"ext": (0.62, 0.6, 0.56), "band": (0.55, 0.53, 0.5), "trim": (0.24, 0.21, 0.18), "plaster": (0.84, 0.82, 0.76),
       "ceil": (0.86, 0.85, 0.8), "roof": (0.2, 0.2, 0.21), "carpet": (0.26, 0.3, 0.36), "stone": (0.3, 0.29, 0.28),
       "tile": (0.7, 0.68, 0.63), "conc": (0.55, 0.54, 0.52), "server": (0.6, 0.62, 0.64), "metal": (0.6, 0.61, 0.62),
       "glass": (0.6, 0.72, 0.74)}

GRID_MAT = {"Ext": EXT, "Parapet": EXT, "StairHouse": EXT, "MachineRoom": EXT,
            "Slab": SLAB, "StairHouseRoof": SLAB, "MachineRoomRoof": SLAB,
            "Wall": INT, "CoreWall": INT, "StairWall": INT, "PassageWall": INT, "StairDivider": INT,
            "Column": COL, "Canopy": TRIM, "StorefrontPost": TRIM,
            "ElevDoor": METAL, "ElevDoorPried": METAL, "ElevCar": METAL}
GLASS_WALLS = {"MeetingGlass", "BoardroomGlass"}
RAILS = {"AtriumRail", "StairRail"}
PROP_NAMES = {"Desk", "Cube", "CubeFallen", "Table", "Sofa", "Planter", "Reception", "Counter", "Shelf", "Lockers",
              "Pallet", "ServerRack", "ACUnit", "WaterTank", "TankLeg", "ExecDesk"}

OPS = []          # (격자재질 or 0, x0, x1, y0, y1, z0, z1)
ROWS = []
COLS = []         # 충돌 (월드 cx, cy, cz, sx, sy, sz, yaw도)
RAMPS = []        # 쐐기 충돌 (월드 cx, cy, cz, sx, sy, sz, r00..r22)
WINDOWS = []      # (면, u0, u1, y0, y1, 종류)
REPORT = {}


def add(m, x0, x1, y0, y1, z0, z1):
    OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cut(x0, x1, y0, y1, z0, z1):
    add(0, x0, x1, y0, y1, z0, z1)


def load_rows():
    rows = []
    for line in open(DATA, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        f = line.split("|")
        r = {"name": f[0], "fl": f[1], "wedge": f[2] == "W"}
        if f[4] == "A":
            r["box"] = tuple(float(v) for v in f[5:11])
        else:
            v = [float(t) for t in f[5:20]]
            r["c"], r["s"], r["rot"] = v[0:3], v[3:6], v[6:15]
        rows.append(r)
    return rows


def ftop_of(y):
    """y 가 속한 층 바닥 윗면."""
    if y >= ROOF_TOP - 0.01:
        return ROOF_TOP
    k = int(min(max((y + 0.2) // 16.0, 0), 4))
    return FTOP[k]


# ---------------- 바깥면 좌표 (면, 가로 u, 높이 y, 벽 깊이 d: 0 = 바깥 → 1 = 안) ----------------
def fbox(m, f, u0, u1, y0, y1, d0, d1):
    if f == "N":
        add(m, u0, u1, y0, y1, d0, d1)
    elif f == "S":
        add(m, u0, u1, y0, y1, D - d1, D - d0)
    elif f == "W":
        add(m, d0, d1, y0, y1, u0, u1)
    else:
        add(m, W - d1, W - d0, y0, y1, u0, u1)


def fpt(f, u, y, d):
    if f == "N":
        return (u, y, d)
    if f == "S":
        return (u, y, D - d)
    if f == "W":
        return (d, y, u)
    return (W - d, y, u)


def facade_rows(f):
    out = []
    for r in ROWS:
        if r["name"] != "Ext" or "box" not in r:
            continue
        x0, x1, y0, y1, z0, z1 = r["box"]
        if f == "N" and z0 < 0.01 and z1 < 1.01:
            out.append((x0, x1, y0, y1))
        elif f == "S" and z0 > 128.99:
            out.append((x0, x1, y0, y1))
        elif f == "W" and x0 < 0.01 and x1 < 1.01 and z0 > 0.99 and z1 < 129.01:
            out.append((z0, z1, y0, y1))
        elif f == "E" and x0 > 218.99 and z0 > 0.99 and z1 < 129.01:
            out.append((z0, z1, y0, y1))
    return out


def facade_openings():
    """블록아웃 바깥벽 조각 사이 빈 사각형 = 창·문. [(면, 층, u0, u1, y0, y1)]"""
    res = []
    for f in "NSWE":
        rows = facade_rows(f)
        ua, ub = (0.0, W) if f in "NS" else (1.0, D - 1.0)
        for k in range(5):
            yb = 0.0 if k == 0 else FTOP[k]
            yt = 15.5 + 16.0 * k
            rs = [(max(a, ua), min(b, ub), max(c, yb), min(d, yt)) for (a, b, c, d) in rows if c < yt - 0.01 and d > yb + 0.01]
            us = sorted({ua, ub} | {v for r in rs for v in (r[0], r[1])})
            ys = sorted({yb, yt} | {v for r in rs for v in (r[2], r[3])})
            E = np.ones((len(us) - 1, len(ys) - 1), dtype=np.int32)
            for (a, b, c, d) in rs:
                i0, i1 = us.index(a), us.index(b)
                j0, j1 = ys.index(c), ys.index(d)
                E[i0:i1, j0:j1] = 0
            for (i0, i1, j0, j1, _) in _runs(E):
                res.append((f, k, us[i0], us[i1], ys[j0], ys[j1]))
    return res


# ---------------- 설계 ----------------
def design(seed=17):
    global ROWS
    OPS.clear(); COLS.clear(); RAMPS.clear(); WINDOWS.clear(); REPORT.clear()
    GLASS.clear(); COLS_EXTRA.clear(); COLS_WIN.clear()
    ROWS = load_rows()
    rng = random.Random(seed)
    routed = {}
    for r in ROWS:
        nm = r["name"]
        if nm in GRID_MAT:
            add(GRID_MAT[nm], *_xyz(r["box"]))
            routed.setdefault("grid", {}).setdefault(nm, 0)
            routed["grid"][nm] += 1
        elif nm.startswith("Flight") or nm == "DoorRamp":
            routed.setdefault("ramp", {}).setdefault(nm, 0); routed["ramp"][nm] += 1
        elif nm in GLASS_WALLS or nm in RAILS:
            routed.setdefault("glass/rail", {}).setdefault(nm, 0); routed["glass/rail"][nm] += 1
        elif nm in PROP_NAMES:
            routed.setdefault("prop", {}).setdefault(nm, 0); routed["prop"][nm] += 1
        else:
            routed.setdefault("??", {}).setdefault(nm, 0); routed["??"][nm] += 1
    REPORT["routed"] = routed

    _bands()
    ops = facade_openings()
    REPORT["openings"] = len(ops)
    for (f, k, u0, u1, y0, y1) in ops:
        ft = 0.3 if k == 0 else FTOP[k]
        if k == 0 and f in "NS" and u0 >= 115.9 and u1 <= 130.1:
            kind = "passage"
        elif k == 0 and f == "N" and abs(u0 - 36.0) < 0.01:
            kind = "storefront"
        elif y0 > ft + 1.0:
            kind = "window"
        elif f == "S" and abs(u0 - 150.0) < 0.01:
            kind = "shutter"
        else:
            kind = "door"
        WINDOWS.append((f, k, u0, u1, y0, y1, kind))
        if kind == "window":
            _window(f, u0, u1, y0, y1, rng)
        elif kind == "storefront":
            _storefront(f, u0, u1, y0, y1, rng)
        elif kind == "door":
            _ext_door(f, u0, u1, max(y0, ft), y1)
        elif kind == "shutter":
            _shutter(f, u0, u1, max(y0, ft), y1)
    _canopy()
    _door_casings()
    _stairs()
    _glass_walls(rng)
    _rails(rng)
    _roof_details()
    _collision()


def _xyz(b):
    x0, x1, y0, y1, z0, z1 = b
    return (x0, x1, y0, y1, z0, z1)


# ---------------- 바깥 띠·굽돌·갓돌 ----------------
BAND_OUT = 0.5
BANDS = [(16.0 * k - 3.0, 16.0 * k + 3.3) for k in (1, 2, 3, 4)] + [(77.0, 83.5)]
PLINTH = (0.0, 1.0)


def _ring(m, y0, y1, out, inset=0.0):
    """건물 둘레 바깥으로 out 만큼 나온 띠 (모서리 감쌈)."""
    add(m, -out, W + out, y0, y1, -out, inset)
    add(m, -out, W + out, y0, y1, D - inset, D + out)
    add(m, -out, inset, y0, y1, 0.0, D)
    add(m, W - inset, W + out, y0, y1, 0.0, D)


def _bands():
    for (y0, y1) in BANDS:
        _ring(BAND, y0, y1, BAND_OUT)
        COLS_EXTRA.append((y0, y1, BAND_OUT))
    _ring(BAND, PLINTH[0], PLINTH[1], 0.35)
    # 갓돌 (난간벽 위, 바깥 띠까지 덮음)
    _ring(TRIM, 83.5, 83.85, BAND_OUT + 0.15, inset=1.2)
    # 필로티 통로 위: 띠를 통로 높이(15.5)까지 잘라 보처럼 남김
    for (z0, z1) in ((-BAND_OUT - 0.01, 0.0), (D, D + BAND_OUT + 0.01)):
        cut(116.0, 130.0, 12.9, 15.5, z0, z1)
    # 띠 이음 홈 (기둥 가운데 줄에 맞춤, 폭 0.16 깊이 0.1) — 띠 판마다 UV 를 엇갈리게 하는 실제 이음
    for (y0, y1) in BANDS + [(PLINTH[0], PLINTH[1])]:
        o = BAND_OUT if y1 > 2 else 0.35
        for x in [1.0 + 24.0 * i for i in range(10)]:
            if 0.5 < x < W - 0.5:
                cut(x - 0.08, x + 0.08, y0 - 0.01, y1 + 0.01, -o - 0.01, -o + 0.1)
                cut(x - 0.08, x + 0.08, y0 - 0.01, y1 + 0.01, D + o - 0.1, D + o + 0.01)
        for z in [2.0 + 24.0 * i for i in range(6)]:
            cut(-o - 0.01, -o + 0.1, y0 - 0.01, y1 + 0.01, z - 0.08, z + 0.08)
            cut(W + o - 0.1, W + o + 0.01, y0 - 0.01, y1 + 0.01, z - 0.08, z + 0.08)


COLS_EXTRA = []


# ---------------- 창 ----------------
GLASS = []        # (층, 점 4개(설계), 두께 방향(설계 단위벡터), 두께, 상태 "ok"/"broken"/"gone", 충돌 여부)
FRAME_D = (0.42, 0.72)
GLASS_D = 0.57


def _pane(k, f, u0, u1, y0, y1, d, state, rng):
    GLASS.append((k, ("F", f, u0, u1, y0, y1, d), state))


def _window(f, u0, u1, y0, y1, rng):
    k = int(min(max((y0 + 0.2) // 16.0, 0), 4))
    a, b = FRAME_D
    w, h = u1 - u0, y1 - y0
    fbox(TRIM, f, u0, u0 + 0.3, y0, y1, a, b)
    fbox(TRIM, f, u1 - 0.3, u1, y0, y1, a, b)
    fbox(TRIM, f, u0, u1, y1 - 0.3, y1, a, b)
    fbox(TRIM, f, u0, u1, y0, y0 + 0.35, a, b)
    n = max(1, int(round(w / 5.5)))
    ms = [u0 + w * i / n for i in range(1, n)]
    for m in ms:
        fbox(TRIM, f, m - 0.1, m + 0.1, y0, y1, a, b)
    yt = y0 + h * 0.72 if h > 5.0 else None
    if yt:
        fbox(TRIM, f, u0, u1, yt - 0.1, yt + 0.1, a, b)
    # 안쪽 창턱판, 바깥 물끊기
    fbox(TRIM, f, u0, u1, y0 - 0.12, y0 + 0.06, b, 1.2)
    fbox(TRIM, f, u0 - 0.1, u1 + 0.1, y0 - 0.1, y0 + 0.04, -BAND_OUT - 0.12 if y0 > 2.0 else -0.25, a)
    us = [u0 + 0.3] + [v for m in ms for v in (m - 0.1, m + 0.1)] + [u1 - 0.3]
    vs = [(y0 + 0.35, (yt - 0.1) if yt else y1 - 0.3)] + ([(yt + 0.1, y1 - 0.3)] if yt else [])
    lower_ok = False
    for i in range(0, len(us), 2):
        for j, (v0, v1) in enumerate(vs):
            r = rng.random()
            st = "ok" if r < 0.5 else ("broken" if r < 0.85 else "gone")
            if j == 0 and st == "ok":
                lower_ok = True
            _pane(k, f, us[i], us[i + 1], v0, v1, GLASS_D, st, rng)
    if lower_ok:
        COLS_WIN.append((f, u0, u1, y0, y1))


COLS_WIN = []


def _storefront(f, u0, u1, y0, y1, rng):
    """1층 로비 정면 유리벽 (기둥 = 블록아웃 StorefrontPost). 가운데 칸 = 출입문(문짝은 소품)."""
    posts = sorted(((r["box"][0], r["box"][1]) for r in ROWS if r["name"] == "StorefrontPost"))
    edges = [u0] + [v for p in posts for v in p] + [u1]
    bays = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    door = max(bays, key=lambda b: -abs((b[0] + b[1]) / 2 - 80.0))
    a, b = 0.3, 0.7
    fbox(TRIM, f, u0, u1, y1 - 0.5, y1, a, b)
    fbox(TRIM, f, u0, u0 + 0.3, y0, y1, a, b); fbox(TRIM, f, u1 - 0.3, u1, y0, y1, a, b)
    yt = 9.3
    fbox(TRIM, f, u0, u1, yt, yt + 0.3, 0.35, 0.65)
    for (p, q) in bays:
        if (p, q) != door:
            fbox(TRIM, f, p, q, y0, y0 + 0.5, a, b)
    for (p, q) in bays:
        p2 = p + (0.3 if p == u0 else 0.0); q2 = q - (0.3 if q == u1 else 0.0)
        if (p, q) != door:
            r = rng.random()
            st = "ok" if r < 0.3 else ("broken" if r < 0.75 else "gone")
            _pane(0, f, p2, q2, y0 + 0.5, yt, 0.5, st, rng)
            if st == "ok":
                COLS_WIN.append((f, p2, q2, y0, yt))
        r = rng.random()
        _pane(0, f, p2, q2, yt + 0.3, y1 - 0.5, 0.5, "ok" if r < 0.45 else ("broken" if r < 0.85 else "gone"), rng)
    REPORT["storefront_door"] = door


def _ext_door(f, u0, u1, y0, y1):
    fbox(TRIM, f, u0, u0 + 0.35, y0, y1, 0.0, 1.0)
    fbox(TRIM, f, u1 - 0.35, u1, y0, y1, 0.0, 1.0)
    fbox(TRIM, f, u0, u1, y1 - 0.35, y1, 0.0, 1.0)
    fbox(TRIM, f, u0 - 0.25, u1 + 0.25, y1, y1 + 0.3, -0.3, 0.0)        # 바깥 문 위 비 막이


def _shutter(f, u0, u1, y0, y1):
    """하역장 셔터: 7.8 까지 내려온 채 걸림 (밑으로 지나감)."""
    fbox(METAL, f, u0, u0 + 0.3, y0, y1, 0.25, 0.65)
    fbox(METAL, f, u1 - 0.3, u1, y0, y1, 0.25, 0.65)
    y = y1
    i = 0
    while y - 0.45 > 7.8 - 1e-6:
        dd = 0.0 if i % 2 == 0 else 0.04
        fbox(METAL, f, u0 + 0.3, u1 - 0.3, y - 0.45, y, 0.33 + dd, 0.53 + dd)
        y -= 0.45; i += 1
    fbox(METAL, f, u0 + 0.3, u1 - 0.3, y - 0.25, y, 0.3, 0.6)          # 아래 막대
    fbox(METAL, f, u0, u1, y1, y1 + 1.4, 1.0, 2.2)                      # 안쪽 감김 통


def _canopy():
    r = next(r for r in ROWS if r["name"] == "Canopy")
    x0, x1, y0, y1, z0, z1 = r["box"]
    add(TRIM, x0 - 0.3, x1 + 0.3, y0 - 0.4, y1 + 0.4, z0 - 0.3, z0)     # 앞 처마 띠
    add(TRIM, x0 - 0.3, x0, y0 - 0.4, y1 + 0.4, z0, z1 - BAND_OUT)
    add(TRIM, x1, x1 + 0.3, y0 - 0.4, y1 + 0.4, z0, z1 - BAND_OUT)


# ---------------- 실내 문틀 ----------------
def _door_casings():
    n = 0
    for r in ROWS:
        if r["name"] not in ("Wall", "StairWall", "CoreWall", "PassageWall", "StairHouse", "MachineRoom") or "box" not in r:
            continue
        x0, x1, y0, y1, z0, z1 = r["box"]
        ft = ftop_of(y0 - 1.0)
        if not (y0 > ft + 3.0 and y0 < ft + 15.0):
            continue
        m = METAL if r["name"] == "CoreWall" else TRIM
        if (x1 - x0) >= (z1 - z0):      # 벽이 x 로 김 → 문은 x 구간
            a, b, t0, t1 = x0, x1, z0, z1
            box = lambda u0, u1, v0, v1: add(m, u0, u1, v0, v1, t0 - 0.12, t1 + 0.12)
        else:
            a, b, t0, t1 = z0, z1, x0, x1
            box = lambda u0, u1, v0, v1: add(m, t0 - 0.12, t1 + 0.12, v0, v1, u0, u1)
        box(a - 0.3, a + 0.08, ft, y0 + 0.3)
        box(b - 0.08, b + 0.3, ft, y0 + 0.3)
        box(a - 0.3, b + 0.3, y0 - 0.08, y0 + 0.3)
        n += 1
    REPORT["door_casings"] = n


# ---------------- 계단 ----------------
def _stairs():
    n = 0
    for r in ROWS:
        if not r["name"].startswith("Flight"):
            continue
        cx, cy, cz = r["c"]; sx, sy, sz = r["s"]; rot = r["rot"]
        x0, x1 = cx - sx / 2, cx + sx / 2
        yb = cy - sy / 2
        zmin, zmax = cz - sz / 2, cz + sz / 2
        up_z = rot[8] > 0          # r22 > 0 → +z 로 올라감 (Studio 레이캐스트로 확인)
        run = sz / 16.0
        for i in range(16):
            top = yb + sy * (i + 1) / 16.0
            if up_z:
                z0, z1 = zmin + i * run, zmin + (i + 1) * run
            else:
                z0, z1 = zmax - (i + 1) * run, zmax - i * run
            add(STAIR, x0, x1, max(yb - 0.8, 0.0), top, z0, z1)
        n += 1
    REPORT["flights"] = n


# ---------------- 회의실 유리벽 ----------------
def _row_frame(box):
    """얇은 상자 → (길이축 'x'/'z', u0, u1, t0, t1)."""
    x0, x1, y0, y1, z0, z1 = box
    if (x1 - x0) >= (z1 - z0):
        return "x", x0, x1, z0, z1
    return "z", z0, z1, x0, x1


def _rbox(m, ax, u0, u1, y0, y1, t0, t1):
    if ax == "x":
        add(m, u0, u1, y0, y1, t0, t1)
    else:
        add(m, t0, t1, y0, y1, u0, u1)


def _glass_walls(rng):
    n = 0
    for r in ROWS:
        if r["name"] not in GLASS_WALLS:
            continue
        ax, u0, u1, t0, t1 = _row_frame(r["box"])
        y0, y1 = r["box"][2], r["box"][3]
        ft = ftop_of(y0 - 0.5)
        header = y0 > ft + 3.0
        _rbox(TRIM, ax, u0, u1, y1 - 0.25, y1, t0, t1)
        _rbox(TRIM, ax, u0, u1, y0, y0 + (0.2 if header else 0.35), t0, t1)
        L = u1 - u0
        nseg = max(1, int(math.ceil(L / 4.5)))
        cuts = [u0 + L * i / nseg for i in range(nseg + 1)]
        for c in cuts:
            _rbox(TRIM, ax, max(u0, c - 0.1), min(u1, c + 0.1), y0, y1, t0, t1)
        k = int(min(max((y0 + 0.2) // 16.0, 0), 4))
        for i in range(nseg):
            p0, p1 = cuts[i] + 0.1, cuts[i + 1] - 0.1
            if p1 - p0 < 0.3:
                continue
            rr = rng.random()
            st = "ok" if rr < 0.65 else ("broken" if rr < 0.9 else "gone")
            GLASS.append((k, ("R", ax, p0, p1, y0 + (0.2 if header else 0.35), y1 - 0.25, (t0 + t1) / 2), st))
        n += 1
    REPORT["glass_walls"] = n


# ---------------- 난간 ----------------
def _rails(rng):
    n = 0
    for r in ROWS:
        if r["name"] not in RAILS:
            continue
        ax, u0, u1, t0, t1 = _row_frame(r["box"])
        y0, y1 = r["box"][2], r["box"][3]
        tc = (t0 + t1) / 2
        L = u1 - u0
        if r["name"] == "AtriumRail":
            _rbox(METAL, ax, u0, u1, y1 - 0.2, y1, tc - 0.2, tc + 0.2)          # 손잡이
            _rbox(METAL, ax, u0, u1, y0, y0 + 0.2, tc - 0.12, tc + 0.12)        # 바닥 받침
            nseg = max(1, int(math.ceil(L / 4.0)))
            cuts = [u0 + L * i / nseg for i in range(nseg + 1)]
            for c in cuts:
                _rbox(METAL, ax, max(u0, c - 0.1), min(u1, c + 0.1), y0, y1, tc - 0.1, tc + 0.1)
            k = int(min(max((y0 + 0.2) // 16.0, 0), 4))
            for i in range(nseg):
                rr = rng.random()
                GLASS.append((k, ("R", ax, cuts[i] + 0.1, cuts[i + 1] - 0.1, y0 + 0.2, y1 - 0.2, tc), "ok" if rr < 0.8 else "broken"))
        else:
            _rbox(METAL, ax, u0, u1, y1 - 0.18, y1, tc - 0.09, tc + 0.09)
            _rbox(METAL, ax, u0, u1, y0 + 1.6, y0 + 1.72, tc - 0.06, tc + 0.06)
            nseg = max(1, int(math.ceil(L / 3.0)))
            for i in range(nseg + 1):
                c = u0 + L * i / nseg
                _rbox(METAL, ax, max(u0, c - 0.09), min(u1, c + 0.09), y0, y1, tc - 0.09, tc + 0.09)
        n += 1
    REPORT["rails"] = n


# ---------------- 옥상 ----------------
def _roof_details():
    for nm in ("StairHouseRoof", "MachineRoomRoof"):
        r = next(r for r in ROWS if r["name"] == nm)
        x0, x1, y0, y1, z0, z1 = r["box"]
        add(TRIM, x0 - 0.3, x1 + 0.3, y1 - 0.15, y1 + 0.25, z0 - 0.3, z0 + 0.3)
        add(TRIM, x0 - 0.3, x1 + 0.3, y1 - 0.15, y1 + 0.25, z1 - 0.3, z1 + 0.3)
        add(TRIM, x0 - 0.3, x0 + 0.3, y1 - 0.15, y1 + 0.25, z0, z1)
        add(TRIM, x1 - 0.3, x1 + 0.3, y1 - 0.15, y1 + 0.25, z0, z1)


# ---------------- 충돌 ----------------
def W2(p):
    return (ORIGIN_WORLD[0] + p[0], ORIGIN_WORLD[1] + p[1], ORIGIN_WORLD[2] + p[2])


def _yaw_of(rot):
    return math.degrees(math.atan2(-rot[2], rot[0]))   # Roblox Y 회전: r02 = sin(-θ)?? → atan2(r02 부호) 아래에서 확인


def _collision():
    for r in ROWS:
        nm = r["name"]
        if nm.startswith("Flight") or nm == "DoorRamp":
            c = W2(r["c"])
            RAMPS.append(tuple(c) + tuple(r["s"]) + tuple(r["rot"]))
            continue
        if "box" in r:
            x0, x1, y0, y1, z0, z1 = r["box"]
            if min(x1 - x0, y1 - y0, z1 - z0) < 0.05:
                continue
            c = W2(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            COLS.append(tuple(c) + (x1 - x0, y1 - y0, z1 - z0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0))
        else:
            c = W2(r["c"])
            COLS.append(tuple(c) + tuple(r["s"]) + tuple(r["rot"]))
    for (y0, y1, o) in COLS_EXTRA:
        for (x0, x1, z0, z1) in ((-o, W + o, -o, 0.0), (-o, W + o, D, D + o), (-o, 0.0, 0.0, D), (W, W + o, 0.0, D)):
            c = W2(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            COLS.append(tuple(c) + (x1 - x0, y1 - y0, z1 - z0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0))
    for (f, u0, u1, y0, y1) in COLS_WIN:
        a = fpt(f, u0, y0, 0.45); b = fpt(f, u1, y1, 0.75)
        lo = [min(a[i], b[i]) for i in range(3)]; hi = [max(a[i], b[i]) for i in range(3)]
        c = W2(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))
        COLS.append(tuple(c) + (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0))


# ---------------- 격자 → 면 ----------------
def _grid():
    xs = sorted({round(v, 4) for o in OPS for v in (o[1], o[2])})
    ys = sorted({round(v, 4) for o in OPS for v in (o[3], o[4])})
    zs = sorted({round(v, 4) for o in OPS for v in (o[5], o[6])})
    xs, ys, zs = np.array(xs), np.array(ys), np.array(zs)
    A = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in OPS:
        i0, i1 = np.searchsorted(xs, round(x0, 4)), np.searchsorted(xs, round(x1, 4))
        j0, j1 = np.searchsorted(ys, round(y0, 4)), np.searchsorted(ys, round(y1, 4))
        k0, k1 = np.searchsorted(zs, round(z0, 4)), np.searchsorted(zs, round(z1, 4))
        A[i0:i1, j0:j1, k0:k1] = m
    return xs, ys, zs, A


def _inside(X, Y, Z):
    body = (X > 0.5) & (X < W - 0.5) & (Z > 0.5) & (Z < D - 0.5) & (Y < ROOF_TOP)
    passage = (X > 116.0) & (X < 130.0) & (Y < 15.5)
    houses = (Y > ROOF_TOP) & (Y < 90.3) & (((X > 10) & (X < 30) & (Z > 47) & (Z < 87)) | ((X > 59) & (X < 107) & (Z > 63) & (Z < 79)))
    return (body & ~passage) | houses


def _level(Y):
    return np.clip(np.floor((Y + 0.2) / 16.0), 0, 5).astype(np.int32)


def _floor_kind(X, Y, Z):
    out = np.full(X.shape, F_CARPET, dtype=np.int32)
    k = _level(Y)
    f1 = k == 0
    up = (k >= 1) & (k <= 4)
    out[f1] = F_TILE                                                         # 경비실·화장실·복도·우편·식당·주방
    out[f1 & (X > 31) & (X < 115) & (Z > 1) & (Z < 64)] = F_STONE            # 로비
    out[f1 & (X > 131) & (Z > 88)] = F_CONC                                  # 하역장
    out[f1 & (X > 59) & (X < 115) & (Z > 78) & (Z < 88)] = F_CONC            # 설비실
    out[f1 & (X > 115) & (X < 131)] = F_CONC                                 # 통로
    out[up & (X > 31) & (X < 189) & (Z > 46) & (Z < 88)] = F_STONE
    out[up & (((X > 40) & (X < 58)) | ((X > 154) & (X < 180))) & (Z > 50) & (Z < 84)] = F_CARPET
    out[up & (X > 114) & (X < 146) & (Z > 50) & (Z < 84)] = F_TILE
    out[(k == 4) & (X < 58) & (Z > 96)] = F_SERVER
    stair = (((X > 9) & (X < 31)) | ((X > 189) & (X < 211))) & (Z > 46) & (Z < 88)
    out[stair & (Y < ROOF_TOP)] = F_CONC
    roof = Y > ROOF_TOP - 0.05
    out[roof] = F_ROOF
    house = roof & (Y < 89.0) & (((X > 10) & (X < 30) & (Z > 47) & (Z < 87)) | ((X > 59) & (X < 107) & (Z > 63) & (Z < 79)))
    out[house] = F_CONC
    return out


def _ceil_kind(X, Y, Z):
    out = np.full(X.shape, F_CEIL, dtype=np.int32)
    k = _level(Y)
    stair = (((X > 9) & (X < 31)) | ((X > 189) & (X < 211))) & (Z > 46) & (Z < 88)
    out[stair] = F_PLASTER
    out[(k == 0) & (X > 131) & (Z > 88)] = F_PLASTER
    out[(k == 0) & (X > 59) & (X < 115) & (Z > 78) & (Z < 88)] = F_PLASTER
    out[Y > ROOF_TOP] = F_PLASTER
    return out


def _face_mat(cell, sa, ex, ey, ez):
    X, Y, Z = np.broadcast_arrays(ex, ey, ez)
    X = np.broadcast_to(X, cell.shape); Y = np.broadcast_to(Y, cell.shape); Z = np.broadcast_to(Z, cell.shape)
    out = np.zeros(cell.shape, dtype=np.int32)
    ins = _inside(X, Y, Z)
    up, down = sa == 2, sa == 3
    out[cell == TRIM] = F_TRIM
    out[cell == METAL] = F_METAL
    out[cell == BAND] = F_BAND
    wall = (cell == EXT) | (cell == INT) | (cell == COL)
    if up:
        out[wall & (cell == EXT)] = F_EXT
        out[wall & (cell != EXT)] = F_PLASTER
    else:
        out[wall & ins] = F_PLASTER
        out[wall & ~ins] = F_EXT
    s = cell == SLAB
    st = cell == STAIR
    if up:
        fk = _floor_kind(X, Y, Z)
        out[s | st] = fk[s | st]
    elif down:
        ck = _ceil_kind(X, Y, Z)
        out[s & ins] = ck[s & ins]
        out[s & ~ins] = F_EXT
        out[st] = F_PLASTER
    else:
        out[s & ins] = F_PLASTER
        out[s & ~ins] = F_EXT
        out[st] = F_CONC
    return out


def _runs(K):
    nu, nv = K.shape
    active, out = {}, []
    for u in range(nu + 1):
        cur = set()
        if u < nu:
            row = K[u]
            ch = np.flatnonzero(np.diff(row)) + 1
            st = np.concatenate(([0], ch)); en = np.concatenate((ch, [nv]))
            for a, b in zip(st.tolist(), en.tolist()):
                k = int(row[a])
                if k:
                    cur.add((a, b, k))
        for r in list(active):
            if r not in cur:
                out.append((active.pop(r), u, r[0], r[1], r[2]))
        for r in cur:
            if r not in active:
                active[r] = u
    return out


def faces_from_grid(xs, ys, zs, A):
    quads = []
    cx = (xs[:-1] + xs[1:]) / 2; cy = (ys[:-1] + ys[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2
    nx, ny, nz = A.shape
    P = np.zeros((nx + 2, ny + 2, nz + 2), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = A
    BIG = 1e6
    lev_y = _level(cy)

    def nbc(arr, i):
        return arr[i - 1] if 1 <= i <= len(arr) else (-BIG if i < 1 else BIG)
    for axis in range(3):
        cuts = (xs, ys, zs)[axis]
        for p in range(A.shape[axis] + 1):
            if axis == 0:
                L, R = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, R = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, R = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            plus = (L != 0) & (R == 0)
            minus = (L == 0) & (R != 0)
            if not plus.any() and not minus.any():
                continue
            c = cuts[p]
            for sgn, mask, cell, nb_i in ((+1, plus, L, p + 1), (-1, minus, R, p)):
                if not mask.any():
                    continue
                if axis == 1 and sgn == -1 and abs(c) < 1e-6:
                    continue
                cellm = np.where(mask, cell, 0)
                if axis == 0:
                    ex = nbc(cx, nb_i); ey = cy[:, None]; ez = cz[None, :]
                    FL = np.broadcast_to(lev_y[:, None], cellm.shape)
                elif axis == 1:
                    ex = cx[:, None]; ey = nbc(cy, nb_i); ez = cz[None, :]
                    FL = np.full(cellm.shape, int(_level(np.array([c + (0.3 if sgn > 0 else -0.3)]))[0]))
                else:
                    ex = cx[:, None]; ey = cy[None, :]; ez = nbc(cz, nb_i)
                    FL = np.broadcast_to(lev_y[None, :], cellm.shape)
                fm = _face_mat(cellm, axis * 2 + (0 if sgn > 0 else 1), ex, ey, ez)
                fm[cellm == 0] = 0
                K = np.where(fm > 0, fm * 8 + FL, 0)
                for (u0, u1, v0, v1, key) in _runs(K):
                    fmat, fl = key // 8, key % 8
                    if axis == 0:
                        a0, a1 = ys[u0], ys[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(c, a0, b0), (c, a1, b0), (c, a1, b1), (c, a0, b1)]
                    elif axis == 1:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
                    else:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = ys[v0], ys[v1]
                        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
                    nrm = [0, 0, 0]; nrm[axis] = sgn
                    quads.append((pts, tuple(nrm), fmat, fl))
    return quads


def _fix_tjunctions(quads):
    R = lambda v: round(float(v), 4)
    lines = {}
    for pts, _, _, _ in quads:
        for p in pts:
            p = (R(p[0]), R(p[1]), R(p[2]))
            for ax in range(3):
                key = (ax,) + tuple(p[i] for i in range(3) if i != ax)
                lines.setdefault(key, set()).add(p[ax])
    lines = {k: sorted(v) for k, v in lines.items()}
    out = []
    for pts, nrm, fm, fl in quads:
        Pp = [(R(p[0]), R(p[1]), R(p[2])) for p in pts]
        poly = []
        for i in range(4):
            a, b = Pp[i], Pp[(i + 1) % 4]
            poly.append(a)
            ax = next(k for k in range(3) if a[k] != b[k])
            key = (ax,) + tuple(a[k] for k in range(3) if k != ax)
            lst = lines[key]
            lo, hi = min(a[ax], b[ax]), max(a[ax], b[ax])
            mids = lst[bisect.bisect_right(lst, lo):bisect.bisect_left(lst, hi)]
            if a[ax] > b[ax]:
                mids = mids[::-1]
            for m in mids:
                q = list(a); q[ax] = m; poly.append(tuple(q))
        out.append((poly, nrm, fm, fl))
    return out


# ---------------- UV ----------------
def _hash_rng(*keys):
    h = 2166136261
    for k in keys:
        h = ((h ^ (int(round(k * 20)) & 0xffffffff)) * 16777619) & 0xffffffff
    return random.Random(h)


def uv_of(name, fl, pts, nrm):
    su, sv = UVS[name]
    axis = next(i for i in range(3) if nrm[i] != 0)
    if axis == 1:
        return [(p[0] / su, p[2] / sv) for p in pts]
    t = (nrm[2], 0.0, -nrm[0])                    # 위(y) × 법선 = 바깥에서 볼 때 오른쪽
    plane = pts[0][axis]
    vb = 0.0; off_u = off_v = 0.0; flip = 1.0
    if name == "plaster":
        vb = FTOP[fl] if fl < 5 else ROOF_TOP
        r = _hash_rng(axis, plane, nrm[axis], 1)
        off_u, flip = r.random(), r.choice((1.0, -1.0))
    elif name == "ext":
        r = _hash_rng(axis, plane, nrm[axis], 2)
        off_u, off_v = r.random(), r.random()
    elif name == "band":
        cu = sum(p[0] * t[0] + p[2] * t[2] for p in pts) / len(pts)
        cvv = sum(p[1] for p in pts) / len(pts)
        r = _hash_rng(axis, plane, nrm[axis], math.floor((cu + 1.0) / 24.0), math.floor(cvv / 16.0), 3)
        off_u, off_v, flip = r.random(), r.random(), r.choice((1.0, -1.0))
    out = []
    for p in pts:
        u = (p[0] * t[0] + p[2] * t[2]) / su
        out.append((flip * u + off_u, (p[1] - vb) / sv + off_v))
    return out


def D2B(p):
    return Vector((-p[0], p[2], p[1]))


# ---------------- 유리 메시 ----------------
def _glass_polys():
    """GLASS → {층: [(점들, 바깥점)]} 설계 좌표. 판은 두께 0.06 상자, 깨진 판은 테두리에 붙은 조각."""
    out = {}
    rng = random.Random(91)
    for (k, g, st) in GLASS:
        if st == "gone":
            continue
        if g[0] == "F":
            _, f, u0, u1, y0, y1, d = g
            P = lambda u, y, dd: fpt(f, u, y, dd)
        else:
            _, ax, u0, u1, y0, y1, tc = g
            if ax == "x":
                P = lambda u, y, dd, tc=tc: (u, y, tc - 0.5 + dd)
            else:
                P = lambda u, y, dd, tc=tc: (tc - 0.5 + dd, y, u)
            d = 0.5
        t = 0.03
        if st == "ok":
            shapes = [[(u0, y0), (u1, y0), (u1, y1), (u0, y1)]]
        else:
            shapes = _shards(rng, u0, u1, y0, y1)
        for sh in shapes:
            lo = [P(u, y, d - t) for (u, y) in sh]
            hi = [P(u, y, d + t) for (u, y) in sh]
            out.setdefault(k, []).append((hi, lo))
    return out


def _shards(rng, u0, u1, y0, y1):
    """깨진 판: 틀 가장자리(아래·옆·모서리)에 남은 뾰족한 조각 2~5개."""
    w, h = u1 - u0, y1 - y0
    res = []
    for _ in range(rng.randint(2, 5)):
        side = rng.choice(["b", "b", "l", "r", "t"])
        s = min(w, h)
        if side == "b":
            a = rng.uniform(u0, u1 - 0.3); bb = min(u1, a + rng.uniform(0.4, max(0.5, w * 0.45)))
            ap = (rng.uniform(a, bb), y0 + rng.uniform(0.3, max(0.35, h * 0.5)))
            res.append([(a, y0), (bb, y0), ap])
        elif side == "t":
            a = rng.uniform(u0, u1 - 0.3); bb = min(u1, a + rng.uniform(0.4, max(0.5, w * 0.35)))
            ap = (rng.uniform(a, bb), y1 - rng.uniform(0.3, max(0.35, h * 0.3)))
            res.append([(bb, y1), (a, y1), ap])
        elif side == "l":
            a = rng.uniform(y0, y1 - 0.3); bb = min(y1, a + rng.uniform(0.4, max(0.5, h * 0.4)))
            ap = (u0 + rng.uniform(0.3, max(0.35, s * 0.5)), rng.uniform(a, bb))
            res.append([(u0, bb), (u0, a), ap])
        else:
            a = rng.uniform(y0, y1 - 0.3); bb = min(y1, a + rng.uniform(0.4, max(0.5, h * 0.4)))
            ap = (u1 - rng.uniform(0.3, max(0.35, s * 0.5)), rng.uniform(a, bb))
            res.append([(u1, a), (u1, bb), ap])
    return res


def _ramp_polys():
    """출입 경사판 (블록아웃 DoorRamp 쐐기 그대로, 0.03 내려 골목면과 같은 평면 피함)."""
    polys = []
    for r in ROWS:
        if r["name"] != "DoorRamp":
            continue
        c = Vector(r["c"]) - Vector((0, 0.03, 0)); s = r["s"]; m = r["rot"]
        Rm = [[m[0], m[1], m[2]], [m[3], m[4], m[5]], [m[6], m[7], m[8]]]
        def P(lx, ly, lz):
            v = (lx * s[0] / 2, ly * s[1] / 2, lz * s[2] / 2)
            return (c.x + Rm[0][0] * v[0] + Rm[0][1] * v[1] + Rm[0][2] * v[2],
                    c.y + Rm[1][0] * v[0] + Rm[1][1] * v[1] + Rm[1][2] * v[2],
                    c.z + Rm[2][0] * v[0] + Rm[2][1] * v[1] + Rm[2][2] * v[2])
        a, b, e, f_ = P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)
        g, h = P(1, 1, 1), P(-1, 1, 1)
        polys += [([a, b, g, h], tuple(c)), ([e, f_, h, g], tuple(c)), ([a, h, f_], tuple(c)), ([b, e, g], tuple(c))]
    return polys


# ---------------- 만들기 ----------------
def _mesh(col, name, mname, polys, uv_fn, centroid_out=True):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vmap = {}
    def V(p):
        key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        v = vmap.get(key)
        if v is None:
            v = bm.verts.new(D2B(p)); vmap[key] = v
        return v
    for (poly, want, uvs) in polys:
        bv = [D2B(p) for p in poly]
        nw = Vector((0, 0, 0))
        for i in range(len(bv)):
            a, b = bv[i], bv[(i + 1) % len(bv)]
            nw += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        seq = list(range(len(poly)))
        if want is not None and nw.dot(want) < 0:
            seq = seq[::-1]
        try:
            f = bm.faces.new([V(poly[i]) for i in seq])
        except ValueError:
            continue
        for lp, i in zip(f.loops, seq):
            lp[uvl].uv = uvs[i]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    m = bpy.data.materials.get("OF_" + mname) or bpy.data.materials.new("OF_" + mname)
    c = RGB[mname]; m.diffuse_color = (c[0], c[1], c[2], 1)
    ob.data.materials.append(m)
    return ob, sum(len(p.vertices) - 2 for p in me.polygons)


def _verify(xs, ys, zs, A):
    bad = []
    for r in ROWS:
        if r["name"] in GRID_MAT and "box" in r:
            x0, x1, y0, y1, z0, z1 = r["box"]
            if min(x1 - x0, y1 - y0, z1 - z0) < 0.05:
                continue
            p = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
            i = np.searchsorted(xs, p[0]) - 1; j = np.searchsorted(ys, p[1]) - 1; k = np.searchsorted(zs, p[2]) - 1
            if A[i, j, k] == 0:
                bad.append((r["name"], r["fl"], r["box"]))
    return bad


def build_office(seed=17):
    design(seed)
    xs, ys, zs, A = _grid()
    REPORT["grid"] = A.shape
    REPORT["grid_empty_rows"] = _verify(xs, ys, zs, A)
    quads = faces_from_grid(xs, ys, zs, A)
    polys = _fix_tjunctions(quads)
    col = bpy.data.collections.get("Office")
    if col is None:
        col = bpy.data.collections.new("Office"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    groups = {}
    for poly, nrm, fm, fl in polys:
        groups.setdefault((fl, FM[fm]), []).append((poly, nrm))
    tris = 0; info = []
    for (fl, mname), lst in sorted(groups.items()):
        items = []
        for poly, nrm in lst:
            want = D2B(nrm)
            items.append((poly, want, uv_of(mname, fl, poly, nrm)))
        name = "Office_%s_%s" % ("R" if fl == 5 else "F%d" % (fl + 1), mname)
        ob, t = _mesh(col, name, mname, items, None)
        tris += t; info.append((name, t))
    # 유리
    for k, lst in sorted(_glass_polys().items()):
        items = []
        for (hi, lo) in lst:
            n = len(hi)
            mid = tuple(sum(p[i] for p in hi + lo) / (2 * n) for i in range(3))
            fs = [hi, lo[::-1]] + [[lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]] for i in range(n)]
            for f in fs:
                cen = tuple(sum(p[i] for p in f) / len(f) for i in range(3))
                want = D2B(tuple(cen[i] - mid[i] for i in range(3)))
                items.append((f, want, [(p[0] / 8.0 + p[2] / 8.0, p[1] / 8.0) for p in f]))
        ob, t = _mesh(col, "Office_F%d_glass" % (k + 1), "glass", items, None)
        tris += t; info.append((ob.name, t))
    # 출입 경사판
    items = []
    for f, mid in _ramp_polys():
        cen = tuple(sum(p[i] for p in f) / len(f) for i in range(3))
        items.append((f, D2B(tuple(cen[i] - mid[i] for i in range(3))), [(p[0] / 16.0, p[2] / 16.0) for p in f]))
    ob, t = _mesh(col, "Office_F1_ramp", "conc", items, None)
    for p in ob.data.polygons:
        pass
    tris += t; info.append((ob.name, t))
    REPORT["tris"] = tris
    REPORT["objects"] = info
    big = [(n, t) for n, t in info if t > 18000]
    REPORT["over_18k"] = big
    return REPORT


def export_office():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["Office"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Office.fbx"), use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]      # Blender → Roblox 로컬
    json.dump(centers, open(os.path.join(OUT, "Office_centers.json"), "w"), indent=1)
    with open(os.path.join(OUT, "Office_cols.txt"), "w") as fh:
        for c in COLS:
            fh.write(" ".join("%.4f" % v for v in c) + "\n")
    with open(os.path.join(OUT, "Office_ramps.txt"), "w") as fh:
        for r in RAMPS:
            fh.write(" ".join("%.4f" % v for v in r) + "\n")
    return "fbx %d objects, cols %d, ramps %d" % (len(obs), len(COLS), len(RAMPS))
