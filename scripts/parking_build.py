# 주차 빌딩 메시 (2026-12-18, docs/zones/Town_이어서할일.md ⑦-19)
# 실행: timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/parking_build.py -- check|export|prev <그림 폴더>
# 수치는 scripts/parking_layout.py 하나 (import parking_layout as Y, Y.build() 상자 = Studio 충돌 Town2_Parking.Collision 과 같음).
#   원점 ORG (558, 24.5, −1818), 회전 없음. 로컬 = 월드 − 원점, Blender = (−lx, lz, ly).
#   exports/Parking.fbx · Parking_centers.json → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 도우미 = observatory_build.py 의 `if __name__` 앞까지 exec (Acc·obox·box·prism·cyl·tube_path·Fr·rail·chunk·jag·_runs·fix_tj·cull_hidden·_col·gadd).
# 뼈대 = 칸 격자 한 덩어리 (바닥·난간벽·기둥·보·코어·계단·요금소 섬·부스) → 안쪽 면·같은 평면 겹침 없음.
#   주차선·층 표시·기둥 노란 띠는 칸 재질로 (stall/rstall 윗면 UV = 한 칸 14×30, sign a..f = 층마다 한 장, hazard 옆면).
# 따로 만든 것: 경사로 (끝·옆면 없음 — 바닥 모서리·벽에 맞닿음), 무너진 옥상판 3조각 + 금 사이·경첩 철근 + 부스러기 비탈,
#   구멍 가장자리 (북·동 = 칸 격자 홈 + 철근, 북쪽은 난간 없음), 부러진 기둥 머리, 코어 문틀·문짝·승강기 문, 계단 손잡이,
#   옥상 계단 난간·가로등·방호벽·모래주머니, 요금소 부스·차단기, 동쪽 P 간판. 폐차(CarSlots)는 넣지 않음.
# 재질 이름은 글자만 (배치 Lua 가 name:match("_([%a]+)$") 로 찾음).
import sys, math, random, json, os
sys.path.insert(0, r"D:\god\scripts")
_src = open(r"D:\god\scripts\observatory_build.py", encoding="utf-8").read().split('\nif __name__ ==')[0]
exec(_src, globals())
import parking_layout as Y
import tile_uv as TU

OUT = r"D:\god\exports"
YL, FH, TH, G, T = Y.Y, Y.FH, Y.TH, Y.G, Y.T
ORG = (558.0, G, -1818.0)
SX0, SX1, SZ0, SZ1 = 475.0, Y.LW0, Y.RN, Y.RS          # 주차 칸 두 줄 (x 475..643, z −1848..−1788)
RGB = {"conc": (.58, .57, .54), "deck": (.47, .47, .45), "stall": (.50, .50, .48), "rstall": (.44, .44, .42), "roof": (.42, .42, .40),
       "ceil": (.66, .65, .62), "cap": (.68, .67, .63), "hazard": (.80, .66, .18), "core": (.70, .70, .64), "step": (.55, .54, .51),
       "ramp": (.40, .40, .39), "dark": (.08, .08, .09), "metal": (.42, .43, .44), "lift": (.55, .56, .57), "door": (.36, .42, .40),
       "rail": (.30, .22, .18), "rebar": (.42, .26, .18), "glass": (.6, .72, .74), "booth": (.74, .73, .68), "stripe": (.75, .20, .18), "paint": (.93, .90, .82),
       "jersey": (.70, .69, .65), "sand": (.55, .48, .36), "lamp": (.88, .88, .84), "pipe": (.62, .18, .15), "psign": (.15, .30, .60),
       "signa": (.30, .50, .70), "signb": (.30, .60, .45), "signc": (.70, .60, .25), "signd": (.65, .35, .30), "signe": (.50, .40, .65), "signf": (.45, .45, .45)}
UVSC = {"conc": (9., 9.), "deck": (16., 16.), "roof": (16., 16.), "ceil": (16., 16.), "cap": (10., 10.), "hazard": (4., 4.), "core": (12., 12.),
        "step": (8., 8.), "ramp": (16., 16.), "metal": (6., 6.), "lift": (6., 6.), "door": (6., 6.), "rail": (4., 4.), "rebar": (7., 7.),
        "booth": (6., 6.), "stripe": (2., 2.), "jersey": (9., 9.), "sand": (4., 4.), "lamp": (4., 4.), "dark": (4., 4.), "pipe": (4., 4.)}
PANEL = {"stall": ((14., 30.), (475., -1788.)), "rstall": ((14., 30.), (475., -1788.)), "ceil": ((16., 16.), (558., -1818.))}   # 면을 자르는 칸 (간격 x·z, 원점)
SEE_THROUGH = ("glass",)
CHUNKS = []
LEAVES = []                                                              # 충돌 없는 문짝·떨어진 팔 자리 (y0, y1, 월드 4점) → Parking_leaves.json

# 칸 재질 코드 → (윗면, 옆면, 밑면)
CM = {}
def _c(t, s, b):
    CM[len(CM) + 1] = (t, s, b); return len(CM)
GRC = _c("deck", "conc", "conc")
DECKC = _c("deck", "conc", "ceil")
STALLC = _c("stall", "conc", "ceil")
ROOFC = _c("roof", "conc", "ceil")
RSTALLC = _c("rstall", "conc", "ceil")
PARAC = _c("cap", "conc", "ceil")
COLC = _c("conc", "conc", "ceil")
HAZC = _c("conc", "hazard", "ceil")
COREC = _c("conc", "core", "ceil")
STEPC = _c("step", "step", "ceil")
CURBC = _c("conc", "hazard", "conc")
DARKC = _c("dark", "dark", "dark")
BOOTHC = _c("booth", "booth", "booth")
BROOFC = _c("metal", "booth", "booth")
SIGNC = [_c("conc", "sign" + "abcdef"[k], "ceil") for k in range(6)]


def planar_uv(mat, bp, n):
    """평면마다 UV 시작·뒤집기를 다르게 (tile_uv.shift) → 층·벽끼리 같은 무늬가 줄 맞지 않음. 같은 평면 안은 이어짐."""
    pl = (mat, round(n.x, 2), round(n.y, 2), round(n.z, 2), round(bp[0].dot(n) + 0.137, 0))
    if mat in ("stall", "rstall"):                                      # 한 UV 칸 = 주차 한 칸 (14 × 30), 칸마다 뒤집기
        uv = [((ORG[0] - c.x - SX0) / 14.0, (c.y + ORG[2] + 1788.0) / 30.0) for c in bp]
        i, j = (math.floor(sum(q[k] for q in uv) / len(uv)) for k in (0, 1))
        fu, fv = TU.h01(pl, i, j, "u") < .5, TU.h01(pl, i, j, "v") < .5
        return [(i + 1 - (u - i) if fu else u, j + 1 - (v - j) if fv else v) for u, v in uv]
    if mat.startswith("sign") and len(mat) == 5:                         # 층 표시 판 7 × 5 (코어 남쪽 벽) = UV 0..1
        return [((round(ORG[0] - c.x, 3) - 521.0) % 84.0 / 7.0, (round(c.z + ORG[1], 3) - 27.5) % 12.0 / 5.0) for c in bp]
    su, sv = UVSC.get(mat, (4.0, 4.0))
    flat = abs(n.z) > 0.7
    if flat:
        uv = [(c.x / su, c.y / sv) for c in bp]
    else:
        t = Vector((-n.y, n.x, 0.0)).normalized()
        uv = [(c.dot(t) / su, c.z / sv) for c in bp]
    if mat in ("deck", "roof"):
        f = TU.shift(pl)
    elif mat == "ramp":                                                  # 홈 0.5 간격 = 1/32
        f = TU.shift(pl, (0, 1 / 32))
    elif mat == "core" and not flat:                                     # 블록 2 폭 = 1/6, 높이 띠가 있어 세로는 그대로
        f = TU.shift(pl, (1 / 6, None), (True, False))
    elif mat == "ceil" and flat:                                         # 거푸집 4 × 8 줄에 맞춰 칸(16 × 16)마다 다르게
        e = 1e-4; ij = [(math.floor(min(q[k] for q in uv) + e), math.floor(max(q[k] for q in uv) - e)) for k in (0, 1)]
        f = TU.shift(pl + ((ij[0][0], ij[1][0]) if ij[0][0] == ij[0][1] and ij[1][0] == ij[1][1] else ()), (.25, .5))
    else:
        return uv
    return [f(u, v) for u, v in uv]


def pshell(AS, skip):
    """GOPS → 경계면만 (재질 코드 표 크기 자동). x < 558 = 서쪽 덩어리, 나머지 동쪽."""
    r4 = lambda v: round(v, 4)
    ax = [np.array(sorted({r4(v) for o in GOPS for v in (o[1 + 2 * k], o[2 + 2 * k])})) for k in range(3)]
    Gd = np.zeros(tuple(len(a) - 1 for a in ax), dtype=np.uint8)
    for o in GOPS:
        sl = tuple(slice(np.searchsorted(ax[k], r4(o[1 + 2 * k])), np.searchsorted(ax[k], r4(o[2 + 2 * k]))) for k in range(3))
        Gd[sl] = o[0]
    names = sorted({m for v in CM.values() for m in v}); mid = {m: i + 1 for i, m in enumerate(names)}
    tab = np.zeros((3, max(CM) + 1), dtype=np.int32)
    for c, t in CM.items():
        for k in range(3):
            tab[k][c] = mid[t[k]]
    Q = np.zeros(tuple(s + 2 for s in Gd.shape), dtype=np.uint8); Q[1:-1, 1:-1, 1:-1] = Gd
    quads = []
    for axis in range(3):
        mv = np.moveaxis(Q, axis, 0)[:, 1:-1, 1:-1]
        oth = [k for k in range(3) if k != axis]
        for p in range(Gd.shape[axis] + 1):
            Lc, Rc = mv[p], mv[p + 1]; c = ax[axis][p]
            for sgn, mask, cell in ((1, (Lc != 0) & (Rc == 0), Lc), (-1, (Lc == 0) & (Rc != 0), Rc)):
                if not mask.any() or (axis == 1 and sgn < 0 and c <= skip + 1e-6):
                    continue
                kind = 1 if axis != 1 else (0 if sgn > 0 else 2)
                for (u0, u1, v0, v1, key) in _runs(np.where(mask, tab[kind][cell], 0)):
                    a0, a1 = ax[oth[0]][u0], ax[oth[0]][u1]; b0, b1 = ax[oth[1]][v0], ax[oth[1]][v1]
                    pts = []
                    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                        q = [0, 0, 0]; q[axis] = float(c); q[oth[0]] = float(a); q[oth[1]] = float(b); pts.append(tuple(q))
                    n = [0, 0, 0]; n[axis] = sgn
                    quads.append((pts, tuple(n), names[int(key) - 1]))
    cut = []
    for pts, n, m in quads:                                              # 주차 칸·천장 칸으로 자름 (칸마다 UV 를 다르게)
        if m in PANEL and n[1]:
            cut += [(q, n, m) for q in TU.split_rect(pts, (0, 2), *PANEL[m])]
        else:
            cut.append((pts, n, m))
    for poly, n, m in fix_tj(cut):
        cx = sum(p[0] for p in poly) / len(poly)
        (AS["frameW"] if cx < ORG[0] else AS["frameE"]).face(m, poly, n)
    GOPS.clear()


# ---------------- 낡음 조각 (기름·물웅덩이·타이어·이끼 = wearf, 천장 물 얼룩·그을음·벽 벗겨짐 = wearw, 찌든 때 = wearg) ----------------
def wear(col, seed=23):
    """타일에 없는 큰 얼룩·때를 불규칙하게: 넓은 얼룩(겹 0) → 벽·기둥 밑 흙때·물때(1) → 기름·웅덩이·이끼(2) → 부스러기(3).
    자리는 patchy 밀도 지도로 몰리고 비게, 큰 것 옆에 작은 것이 딸림. 텍스처 parking_textures.py wearf·wearw·wearg (4 × 4 칸)."""
    rng = random.Random(seed); A = Acc("ParkingWear", ORG); U = rng.uniform
    W = lambda p: (ORG[0] - p.x, p.z + ORG[1], p.y + ORG[2])             # Blender 로컬 → 월드
    L = lambda x, y, z: Vector((ORG[0] - x, z - ORG[2], y - ORG[1]))
    cols = [(r[2] - r[5] / 2, r[2] + r[5] / 2, r[3] - r[6] / 2, r[3] + r[6] / 2, r[4] - r[7] / 2, r[4] + r[7] / 2) for r in Y.build() if r[1] == "col"]
    def solid(p):
        x, y, z = W(p)
        return any(c[0] < x < c[1] and c[2] <= y <= c[3] + .7 and c[4] < z < c[5] for c in cols)
    S = TU.Scatter([o for o in col.objects if o.type == "MESH"], solid=solid)
    rep = {}
    def go(kind, mat, cells, x, y, z, n, up, w, h, allow, **k):
        nb = Vector((-n[0], n[2], n[1]))
        ok = S.add(lambda m, q, uv: A.face(m, [W(p) for p in q], n, uv=uv), mat, rng.choice(cells), L(x, y, z), nb,
                   Vector((-up[0], up[2], up[1])), w, h, allow, flipu=rng.random() < .5, **k)
        rep[kind] = rep.get(kind, 0) + ok
        return ok
    def spin():
        a = U(0, 2 * math.pi); return (math.cos(a), 0, math.sin(a))
    def size(lo, hi):                                                    # 작은 것이 많고 큰 것은 드묾
        return lo * (hi / lo) ** (rng.random() ** 1.6)
    FL = ("deck", "stall", "roof", "rstall"); UP = (0, 1, 0); WALL = ("conc", "core")
    def line(k, y, ax, c, a0, a1, n, hw, dens, floor=True, top=None):
        """벽 한 줄 (축 ax 를 따라 a0..a1, 다른 축 자리 c, 바깥 n, 높이 hw): 밑 흙때(바닥) + 벽 아래 때 + 위에서 흘러내린 물때."""
        P = lambda t, off: (t, c + n[2] * off) if ax == 0 else (c + n[0] * off, t)
        t = a0 + U(0, 6)
        while t < a1:
            w = U(6, 20); m = t + w / 2; q = TU.patchy(*P(m, 0), key=k, scale=.05); x, z = P(m, 0)
            if floor and m + w / 2 < a1 and rng.random() < dens * (.35 + .9 * q):
                h = U(1.5, 3) + 4 * q * rng.random(); fx, fz = P(m, h / 2 + .02)
                go("밑 흙때", "wearg", range(0, 4), fx, y, fz, UP, n, w, h, FL, shrink=.95, layer=1, gap=0)
                if q > .5:
                    fx, fz = P(m + U(-5, 5), U(1.5, 5)); d = U(3, 7); go("부스러기", "wearg", range(12, 16), fx, y, fz, UP, spin(), d, d, FL, layer=3, gap=.3)
            if floor and rng.random() < dens * .6:
                ww = U(4, 12); h = min(hw * .8, U(1, 3.2)); go("벽 밑 때", "wearg", range(0, 4), x, y + h / 2, z, n, UP, ww, h, WALL, shrink=.95, clear=.3, layer=0, gap=0)
            t += w * U(.5, 1.3)
        t = a0 + U(0, 4); yt = y + hw if top is None else top
        while t < a1:
            w = U(2.5, 9); q = TU.patchy(*P(t, 0), key=k + 20, scale=.06); x, z = P(t, 0)
            if rng.random() < dens * (.3 + .9 * q):
                h = min(hw * .97, U(1.6, 4) + 5 * q * rng.random()); go("벽 물때", "wearg", range(8, 12), x, yt - h / 2 - .01, z, n, UP, w, h, WALL, shrink=.95, clear=.3, layer=1, gap=0)
            t += w * U(.5, 1.6)
    for k in range(6):
        y, top = YL[k], k == 5; x0, x1, z0, z1 = Y.X0 + 3, Y.LW0 - 2, Y.RN - 19, Y.RS + 19
        # 겹 0: 넓게 번진 얼룩 (톤이 고르지 않게)
        for _ in range(60 if top else 42):
            w = U(14, 34); x, z = U(x0, x1), U(z0, z1)
            go("넓은 얼룩", "wearg", range(4, 8), x, y, z, UP, spin(), w, w * U(.5, .9), FL, layer=0, gap=.3)
        # 겹 1: 바깥 난간벽 안쪽·가르는 벽·코어 둘레
        line(k, y, 0, -1767.0, 449, 643, (0, 0, -1), Y.PARA, .95); line(k, y, 0, -1869.0, 449, 643, (0, 0, 1), Y.PARA, .95)
        line(k, y, 2, 449.0, -1869, -1767, (1, 0, 0), Y.PARA, .95); line(k, y, 2, 643.0, -1848, -1788, (-1, 0, 0), Y.PARA if top else 11.0, .9)
        for _, ca in Y.CORES:
            bx0, bx1, bz0, bz1 = Y.core_box(ca); hw = 10.0 if top else 11.0
            line(k, y, 0, bz1, bx0, bx1, (0, 0, 1), hw, .9); line(k, y, 0, bz0, bx0, bx1, (0, 0, -1), hw, .9)
            line(k, y, 2, bx0, bz0, bz1, (-1, 0, 0), hw, .9); line(k, y, 2, bx1, bz0, bz1, (1, 0, 0), hw, .9)
            for (n, fx) in (((0, 0, 1), None), ((0, 0, -1), None), ((-1, 0, 0), bx0), ((1, 0, 0), bx1)):   # 칠 벗겨짐·곰팡이 무리
                for _ in range(rng.choice((1, 2, 3, 5))):
                    w = size(1, 6); h = w * U(.6, 1.1); cy = y + (U(h / 2 + .2, 4) if rng.random() < .4 else U(h / 2 + .2, max(h / 2 + .3, hw - 1 - h / 2)))
                    cx, cz = (U(bx0 + w / 2, bx1 - w / 2), bz1 if n[2] > 0 else bz0) if fx is None else (fx, U(bz0 + w / 2, bz1 - w / 2))
                    go("벽 벗겨짐", "wearw", rng.choice((range(12, 16), range(12, 16), (6, 7))), cx, cy, cz, n, UP, w, h, ("core",), clear=.3, layer=2, gap=.2)
        # 바깥 면 (난간 + 슬래브 옆): 위에서 흘러내린 물때
        bot = y - (TH if k else 0); hw = y + Y.PARA - bot
        line(k + 6, bot, 0, -1766.0, 448, 668, (0, 0, 1), hw, 1.0, floor=False); line(k + 6, bot, 0, -1870.0, 448, 668, (0, 0, -1), hw, 1.0, floor=False)
        line(k + 6, bot, 2, 448.0, -1870, -1766, (-1, 0, 0), hw, 1.0, floor=False)
        # 기둥: 옆면 물때·둘레 흙때
        for c in cols:
            if abs(c[2] - y) > .1 or c[3] - c[2] < 8:
                continue
            for (n, cx, cz) in (((0, 0, 1), (c[0] + c[1]) / 2, c[5]), ((0, 0, -1), (c[0] + c[1]) / 2, c[4]), ((1, 0, 0), c[1], (c[4] + c[5]) / 2), ((-1, 0, 0), c[0], (c[4] + c[5]) / 2)):
                if rng.random() < .4:
                    h = U(3, 8); go("기둥 물때", "wearg", range(8, 12), cx, c[3] - .62 - h / 2, cz, n, UP, 1.96, h, ("conc",), shrink=.95, clear=.3, layer=1, gap=0)
                if rng.random() < .45:
                    h = U(1, 2.6); go("기둥 흙때", "wearg", range(0, 4), cx + n[0] * (h / 2 + .02), y, cz + n[2] * (h / 2 + .02), UP, n, U(2.6, 5), h, FL, shrink=.9, layer=1, gap=0)
        # 겹 2: 주차 칸 기름 (큰 것 + 딸린 작은 방울)
        for i in range(12):
            for j in range(2):
                if rng.random() > (.4 if top else .75):
                    continue
                cx, cz = SX0 + 14 * i + 7 + U(-2.5, 2.5), SZ0 + 30 * j + rng.choice((U(4, 10), U(20, 26))); d = size(2.2, 8.5)
                go("기름", "wearf", range(0, 4), cx, y, cz, UP, spin(), d, d * U(.6, 1), FL, layer=2, gap=0)
                for _ in range(rng.choice((0, 1, 2, 4))):
                    e = d * U(.18, .5); go("기름 방울", "wearf", range(0, 4), cx + U(-1, 1) * d, y, cz + U(-1, 1) * d, UP, spin(), e, e, FL, layer=2, gap=0)
        for kind, mat, cells, cnt, lo, hi, lay in (("물웅덩이", "wearf", range(4, 8), 46 if top else 26, 3, 17, 2), ("흙먼지", "wearf", (14, 15), 50 if top else 36, 4, 18, 2),
                                                   ("이끼", "wearf", (12, 13), 110 if top else (16 if k == 4 else 5), 1.5, 9, 2), ("부스러기", "wearg", range(12, 16), 46 if top else 34, 2.5, 9, 3)):
            for t in range(cnt * 3):
                x, z = U(x0, x1), U(z0, z1)
                if cnt <= 0 or rng.random() > TU.patchy(x, z, key=k * 5 + len(kind), sharp=4) ** 2:
                    continue
                d = size(lo, hi); cnt -= go(kind, mat, cells, x, y, z, UP, spin(), d, d * U(.55, 1.1), FL, layer=lay, gap=.25)
        for _ in range(8 if top else 18):                                # 타이어 줄: 남·북 통로 = x 방향, 서쪽 통로 = z 방향
            w = U(10, 22)
            if rng.random() < .75:
                go("타이어", "wearf", range(8, 12), U(465, 640), y, rng.choice((-1777.0, -1859.0)) + U(-5, 5), UP, (U(-.22, .22), 0, 1), w, U(7, 9), FL, layer=2, gap=0)
            else:
                go("타이어", "wearf", range(8, 12), 462.0 + U(-4, 4), y, U(-1850, -1786), UP, (1, 0, U(-.22, .22)), w, U(7, 9), FL, layer=2, gap=0)
        if k < 5:
            sl = (YL[k + 1] - YL[k]) / (Y.RN - Y.RS); nr = tuple(Vector((0, 1, -sl)).normalized())   # 경사로 (남 낮음 → 북 높음)
            for kind, mat, cells, cnt, lay in (("경사로 얼룩", "wearg", range(4, 8), 6, 0), ("경사로 기름", "wearf", range(0, 4), 5, 2), ("경사로 흙", "wearf", (14, 15), 6, 2),
                                               ("경사로 타이어", "wearf", range(8, 12), 6, 2), ("부스러기", "wearg", range(12, 16), 5, 3)):
                for _ in range(cnt):
                    z = U(Y.RN + 8, Y.RS - 8); x = U(Y.LW1 + 4, Y.X1 - T - 4); tire = "타이어" in kind; w = U(10, 16) if tire or lay == 0 else size(2, 8)
                    go(kind, mat, cells, x, YL[k] + (z - Y.RS) * sl, z, nr, (1, U(-.1, .1), 0) if tire else spin(), w, min(w, 8), ("ramp",), layer=lay, gap=0)
            yc = YL[k + 1] - TH
            for kind, mat, cells, cnt, lo, hi, lay in (("천장 넓은 얼룩", "wearg", range(4, 8), 34, 12, 26, 0), ("천장 물", "wearw", range(0, 4), 60 + 25 * (k == 4), 1.8, 13, 2),
                                                       ("천장 그을음", "wearw", range(4, 8), 40, 4, 16, 1)):
                for _ in range(cnt * 3):
                    x, z = U(x0, x1), U(z0, z1)
                    if cnt <= 0 or lay and rng.random() > TU.patchy(x, z, key=k * 5 + 40, sharp=4) ** 1.5:
                        continue
                    d = size(lo, hi); cnt -= go(kind, mat, cells, x, yc, z, (0, -1, 0), spin(), d, d * U(.55, 1.1), ("ceil",), clear=.3, layer=lay, gap=.25)
    # 무너진 옥상판 · 계단탑 지붕
    HTOP = max(r[3] + r[6] / 2 for r in Y.build() if r[0].startswith("코어"))
    for kind, mat, cells, cnt, lo, hi, lay in (("판 얼룩", "wearg", range(4, 8), 26, 8, 20, 0), ("판 웅덩이", "wearf", range(4, 8), 14, 3, 12, 2), ("판 이끼", "wearf", (12, 13), 34, 1.5, 8, 2),
                                               ("판 흙먼지", "wearf", (14, 15), 14, 4, 13, 2), ("부스러기", "wearg", range(12, 16), 24, 2.5, 8, 3)):
        for _ in range(cnt):
            d, sc = size(lo, hi), U(1, Y.HL - 1)
            go(kind, mat, cells, *ppt(sc, 0, U(450, 501), .04 if sc > 39.5 else 0.0), (0, PCA, -PSA), spin(), d, d * U(.55, 1), ("roof",), layer=lay, gap=.2)
        for _, ca in Y.CORES:
            x0, x1, z0, z1 = Y.core_box(ca)
            for _ in range(cnt // 3):
                d = size(lo, min(hi, 14)); go(kind, mat, cells, U(x0, x1), HTOP, U(z0, z1), UP, spin(), d, d * U(.55, 1), ("conc", "roof", "core"), layer=lay, gap=.2)
    # 바깥 벽 전체·경사로 안벽: 층 줄에 안 맞춘 넓은 얼룩, 꼭대기에서 길게 흘러내린 물때, 벽 중간 물때 (높이·길이 제각각)
    ytop = YL[5] + Y.PARA
    for n, ax, c, a0, a1, big in (((1, 0, 0), 2, 668.0, -1848, -1788, 1), ((0, 0, 1), 0, -1766.0, 448, 668, 0), ((0, 0, -1), 0, -1870.0, 448, 668, 0), ((-1, 0, 0), 2, 448.0, -1870, -1766, 0), ((1, 0, 0), 2, 668.0, -1870, -1848, 3), ((1, 0, 0), 2, 668.0, -1788, -1766, 3),
                                  ((1, 0, 0), 2, 644.0, -1848, -1788, 2), ((-1, 0, 0), 2, 667.0, -1848, -1788, 2), ((-1, 0, 0), 2, 643.0, -1848, -1788, 2)):
        P = lambda t: (t, c) if ax == 0 else (c, t)
        def put(kind, mat, cells, t, yy, w, h, **kw):
            x, z = P(t); go(kind, mat, cells, x, yy, z, n, UP, w, h, WALL, shrink=.95, clear=.2, gap=0, **kw)
        if big in (1, 2):
            for _ in range(60):
                w = U(8, 26); put("외벽 얼룩", "wearg", range(4, 8), U(a0, a1), U(G + 2, ytop - 2), w, w * U(.5, 1.2), layer=0)
            for _ in range(46):
                w, h = U(3, 12), size(4, 26); hi = big == 1 and rng.random() < .55      # 꼭대기에서 시작 = wearg (윗변 딱 붙음), 벽 중간 = wearw (위가 스르르 사라짐)
                put("외벽 긴 물때", *(("wearg", range(8, 12)) if hi else ("wearw", range(8, 12))), U(a0, a1), ytop - h / 2 - .02 if hi else U(G + h / 2, ytop - h / 2), w, h, layer=1)
            for _ in range(26):
                d = size(1, 6); put("외벽 이끼", "wearf", (12, 13), U(a0, a1), G + U(.3, 1) * 8 * rng.random() + d / 2, d, d * U(.5, 1), layer=2)
            t = a0 + 2
            while t < a1 and big == 1:
                w = U(7, 18); h = U(2, 6); put("외벽 밑 때", "wearg", range(0, 4), t + w / 2, G + .5 + h / 2, w, h, layer=1); t += w * U(.5, .9)
        else:
            for _ in range(70 if big == 3 else 260):                                         # 난간 바깥: 띠 안에서만 (걸치면 알아서 빠짐)
                k = rng.randrange(6); w = U(4, 16); h = U(2.2, 4.2); t = U(a0, a1)
                if rng.random() < .3 + .8 * TU.patchy(*P(t), key=k + 60, scale=.04):
                    put("난간 얼룩", "wearg", range(4, 8), t, YL[k] + 1.2 + U(-.3, .1), w, h, layer=0)
                    if rng.random() < .6:
                        h = U(2.4, 4.3); put("난간 물때", "wearg", range(8, 12), t + U(-3, 3), YL[k] + Y.PARA - h / 2 - .01, U(3, 11), h, layer=2)
    A.finish(col)
    for o in col.objects:
        if o.name.startswith("ParkingWear"):
            o.data.materials[0].diffuse_color = {"f": (.2, .12, .05, 1), "w": (.2, .3, .6, 1), "g": (.35, .3, .1, 1)}[o.name[-1]]
    return "낡음 조각 %d (못 놓음 %d) %s" % (S.n, S.miss, rep)


# ---------------- 칸 격자 (상자 모형 표 그대로 + 보·주차선·층 표시·승강기 홈·구멍 가장자리 홈) ----------------
def elev_x(ca):
    return ca + 16.0, ca + 21.5                                          # 승강기 문 홈 (x)


def grid(rows, rng):
    cuts = []
    for r in rows:
        n, k, cx, cy, cz, sx, sy, sz, rx, ry, rz = r
        if rx or ry or rz:
            continue
        x0, x1, y0, y1, z0, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2
        if k in ("ground", "deck", "roof"):
            gadd({"ground": GRC, "deck": DECKC, "roof": ROOFC}[k], x0, x1, y0, y1, z0, z1)
            if n.startswith("바닥") or n == "옥상 바닥":
                p, q, u, v = max(x0, SX0), min(x1, SX1), max(z0, SZ0), min(z1, SZ1)
                if q > p + 1e-6 and v > u + 1e-6:
                    gadd(RSTALLC if n == "옥상 바닥" else STALLC, p, q, y0, y1, u, v)
        elif k == "col":
            top = y0 + 2.4 if n == "부러진 기둥" else y1                    # 부러진 기둥 = 토막 + 따로 깨진 머리 (stub)
            gadd(COLC, x0, x1, y0, top, z0, z1); gadd(HAZC, x0, x1, y0, y0 + 1.2, z0, z1)
        elif k == "para":
            gadd(PARAC, x0, x1, y0, y1, z0, z1)
        elif k == "wall":
            gadd(COLC, x0, x1, y0, y1, z0, z1)
        elif k == "core":
            gadd(COREC, x0, x1, y0, y1, z0, z1)
        elif k == "step":
            gadd(STEPC, x0, x1, y0, y1, z0, z1)
        elif k == "curb":
            gadd(CURBC, x0, x1, y0, y1, z0, z1)
        elif k == "booth":                                               # 요금소 부스: 벽 0.25 · 창 띠 · 동쪽 문 · 지붕 처마
            gadd(BOOTHC, x0, x1, y0, y1 - 0.6, z0, z1)
            gadd(BROOFC, x0 - 0.4, x1 + 0.4, y1 - 0.6, y1, z0 - 0.4, z1 + 0.4)
            cuts.append((x0 + .25, x1 - .25, y0 + .3, y1 - .9, z0 + .25, z1 - .25))
            for (a, b) in ((x0 + .6, (x0 + x1) / 2 - .1), ((x0 + x1) / 2 + .1, x1 - .6)):
                cuts.append((a, b, y0 + 3.4, y1 - 1.4, z0, z0 + .25)); cuts.append((a, b, y0 + 3.4, y1 - 1.4, z1 - .25, z1))
            cuts.append((x0, x0 + .25, y0 + 3.4, y1 - 1.4, z0 + .7, z1 - .7))
            cuts.append((x1 - .25, x1, y0 + .3, y1 - 1.4, z0 + .9, z1 - .9))
    for _, ca in Y.CORES:                                               # 지상 코어 안 바닥 = 계단 콘크리트 (주차선 안 들어가게)
        gadd(STEPC, ca, ca + 24.0, YL[0] - 0.5, YL[0], Y.CN, Y.CS)
    # 보 (층 슬래브 밑, z 기둥 줄마다 x 를 따라, 깊이 0.6 — 밴 10.3 < 층 안 높이 10.4)
    for k in range(1, 6):
        yb = YL[k] - TH
        for zc in Y.CZ:
            spans = [(Y.X0, Y.LW0)]
            for _, ca in Y.CORES:
                bx0, bx1, bz0, bz1 = Y.core_box(ca)
                if bz0 < zc < bz1:
                    spans = [s for a, b in spans for s in ((a, min(b, bx0)), (max(a, bx1), b)) if s[1] > s[0] + 1e-6]
            if k == 5 and zc in (-1818.0, -1848.0):
                spans = [(max(a, Y.HX1), b) for a, b in spans if b > Y.HX1]   # 무너진 구멍 위는 보도 없음
            for a, b in spans:
                gadd(COLC, a, b, yb - 0.6, yb, zc - 0.5, zc + 0.5)
    # 코어: 층 표시 판 (남쪽 벽 바깥 면) · 승강기 문 홈 + 벌어진 틈 (어둠)
    for _, ca in Y.CORES:
        for k in range(6):
            y = YL[k]
            gadd(SIGNC[k], ca + 16.0, ca + 23.0, y + 2.5, y + 7.5, Y.CS + T - 0.1, Y.CS + T)
            if k < 5:
                zw = Y.CS - Y.LAND; ex0, ex1 = elev_x(ca)
                cuts.append((ex0, ex1, y, y + 8.0, zw - 0.25, zw))
                gadd(DARKC, ex0 + 2.6, ex0 + 2.95, y, y + 8.0, zw - 0.35, zw - 0.25)
    # 무너진 구멍 가장자리: 북쪽 (z −1848, x 449..502) · 동쪽 (x 502, z −1848..−1789.6) 깨진 홈 — 위만 떨어진 것 / 통째 떨어진 것
    y5 = YL[5]
    def notches(a0, a1, fn):
        a = a0
        while a < a1 - 0.3:
            w = rng.uniform(0.6, 2.4); b = min(a1, a + w); q = rng.random()
            if q < 0.3:
                pass
            elif q < 0.7:
                fn(a, b, rng.uniform(0.2, 0.5), y5 - rng.uniform(0.3, 0.65))
            else:
                fn(a, b, rng.uniform(0.2, 0.5), y5 - TH)
            a = b
    notches(449.0, Y.HX1, lambda a, b, d, yy: cuts.append((a, b, yy, y5, -1848.0 - d, -1848.0)))
    notches(-1848.0, Y.HZ - 0.6, lambda a, b, d, yy: cuts.append((Y.HX1, Y.HX1 + d, yy, y5, a, b)))
    # 같이 떨어진 서쪽 난간벽: 남은 두 끝 1.5 를 잘라 내고 깨진 덩어리(parapet_ends)로 채움
    for (zend, sgn) in ((-1848.0, -1), (Y.HZ, 1)):
        z_a, z_b = sorted((zend, zend + sgn * PBRK)); cuts.append((Y.X0, Y.X0 + T, y5, y5 + Y.PARA, z_a, z_b))
    for c in cuts:
        gcut(*c)


# ---------------- 경사로 (층마다 남쪽 RS 낮음 → 북쪽 RN 높음) ----------------
def ramps(A):
    xa, xb, zs, zn = Y.LW1, Y.X1 - T, Y.RS, Y.RN
    for k in range(5):
        y0, y1 = YL[k], YL[k + 1]
        A.face("ramp", [(xa, y0, zs), (xb, y0, zs), (xb, y1, zn), (xa, y1, zn)], (0, 1, 0.2))
        if k == 0:                                                       # 1층 = 꽉 찬 쐐기. 북쪽 면은 2층 슬래브 밑까지만
            A.face("conc", [(xa, y0, zn), (xb, y0, zn), (xb, y1 - TH, zn), (xa, y1 - TH, zn)], (0, 0, -1))
        else:                                                            # 판 (세로 두께 TH = 바닥 모서리와 딱 맞음 → 끝면 없음)
            A.face("ceil", [(xa, y0 - TH, zs), (xb, y0 - TH, zs), (xb, y1 - TH, zn), (xa, y1 - TH, zn)], (0, -1, -0.2))


# ---------------- 무너진 옥상판 · 부스러기 · 부러진 기둥 ----------------
PA = Y.A; PCA, PSA = math.cos(PA), math.sin(PA)


def ppt(s, t, x, lift=0.0):
    t += lift
    return (x, YL[5] - s * PSA + t * PCA, Y.HZ - s * PCA - t * PSA)


def plate(A, AR, rng):
    N, D = (0, PCA, -PSA), (0, -PSA, -PCA)                               # 판 위 방향 / 비탈 아래 방향 (월드)
    hinge = TH * PSA / PCA + 0.06                                        # 경첩 금: 밑 모서리가 남은 지붕(z > HZ) 안으로 안 들어가게
    cuts = [0.0, 20.0, 39.5, Y.HL]
    xs = jag(rng, 449.15, 501.85, 1.4, 3.0)
    for i in range(3):
        lift = 0.04 if i == 2 else 0.0                                   # 마지막 조각: 5층 바닥에서 0.04 띄움 (부스러기가 가림)
        e0 = [cuts[i] + (hinge + rng.uniform(0, .25) if i == 0 else 0.06 + rng.uniform(0, .35)) for _ in xs]
        e1 = [cuts[i + 1] - (0.06 + rng.uniform(0, .35) if i < 2 else 0.0) for _ in xs]
        X = list(xs); X[0] += rng.uniform(0, .1); X[-1] -= rng.uniform(0, .1)
        for j in range(len(X) - 1):
            xa, xb = X[j], X[j + 1]
            top = [ppt(e0[j], 0, xa, lift), ppt(e1[j], 0, xa, lift), ppt(e1[j + 1], 0, xb, lift), ppt(e0[j + 1], 0, xb, lift)]
            bot = [ppt(e0[j], -TH, xa, lift), ppt(e1[j], -TH, xa, lift), ppt(e1[j + 1], -TH, xb, lift), ppt(e0[j + 1], -TH, xb, lift)]
            A.face("roof", top, N); A.face("ceil", bot, tuple(-v for v in N))
            A.face("conc", [top[0], top[3], bot[3], bot[0]], tuple(-v for v in D))
            A.face("conc", [top[1], bot[1], bot[2], top[2]], D)
            if j == 0:
                A.face("conc", [top[0], top[1], bot[1], bot[0]], (-1, 0, 0))
            if j == len(X) - 2:
                A.face("conc", [top[3], top[2], bot[2], bot[3]], (1, 0, 0))
    # 금 사이 철근 (일부러 박음) · 경첩 철근 (남은 지붕 → 판)
    for i, sc in enumerate(cuts[1:3]):
        lift = 0.04 if i == 1 else 0.0
        for k in range(9):
            x = 451.5 + 5.6 * k + rng.uniform(-.5, .5); t = -rng.uniform(.35, .6)
            tube_path(AR, "rebar", [ppt(sc - .8, t, x), ppt(sc, t - .05, x + rng.uniform(-.06, .06), lift * .5), ppt(sc + .8, t, x, lift)], .06, seg=5)
    for k in range(14):
        x = 451.0 + 3.6 * k + rng.uniform(-.4, .4); yy = YL[5] - rng.uniform(.35, .65)
        tube_path(AR, "rebar", [(x, yy, Y.HZ + .7), (x, yy - .02, Y.HZ + .02), ppt(hinge + .3, -(YL[5] - yy) + .05, x), ppt(hinge + 1.0, -(YL[5] - yy), x)], .06, seg=5)


def rubble(A, rng):
    """판 아래 끝 → 5층 바닥 부스러기 비탈 (높이판, 밑면 없음)."""
    x0, x1 = 449.2, 501.7
    za, zb = Y.H_END - 0.03, Y.H_END - Y.WEDGE - 0.9
    H = Y.H_ENDY - YL[4]; nz, nx = 7, 26; g = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            x, z = x0 + (x1 - x0) * u, za + (zb - za) * v
            lim = 1.0 - .25 * abs(math.sin(u * 9.0 + 1.3)) * v
            h = H * (1 - v / lim * .98) if v < lim else 0.0
            if 0 < j < nz:
                h *= 1 + rng.uniform(-.09, .09) + .16 * math.sin(u * 23 + v * 7) * math.sin(u * 11 + 2)
                if 0 < i < nx:
                    x += rng.uniform(-.3, .3); z += rng.uniform(-.15, .15)
            if j == 0:
                h = H - .04 - rng.uniform(0, .12)
            row.append((x, YL[4] + (max(h, .05) if j < nz else .04), z))
        g.append(row)
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            for tri in (([a, b, c], [a, c, d]) if rng.random() < .5 else ([a, b, d], [b, c, d])):
                A.face("conc", tri, (0, 1, 0))
        for i, s in ((0, -1), (nx, 1)):
            a, b = g[j][i], g[j + 1][i]
            A.face("conc", [a, b, (b[0], YL[4] + .04, b[2]), (a[0], YL[4] + .04, a[2])], (s, 0, 0))
    # 5층 북쪽 통로에 굴러간 덩어리 (기둥 둘레 피함)
    CHUNKS.extend([(450.0, -1868.0, 1.6), (475.0, -1868.0, 1.6), (503.0, -1868.0, 1.6)])
    n = 0
    for _ in range(1200):
        if n >= 22:
            break
        x, z = rng.uniform(450.6, 500.5), rng.uniform(-1866.0, zb - 0.6)
        r = rng.uniform(.18, .7)
        n += chunk(A, rng, x, z, YL[4], r, r * rng.uniform(.5, .95))


def stub(A, AR, rng, x, z, y0):
    """부러진 기둥 머리: 칸 격자 토막(y0 까지) 위에 깨진 윗면 + 철근."""
    c = [(x - 1, z - 1), (x + 1, z - 1), (x + 1, z + 1), (x - 1, z + 1)]
    h = [y0 + rng.uniform(.2, .75) for _ in c]; hc = y0 + rng.uniform(.6, .8)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; o = ((a[0] + b[0]) / 2 - x, 0, (a[1] + b[1]) / 2 - z)
        if not (a[0] == b[0] and a[0] <= Y.X0 + T + 1e-6):               # 서쪽 면은 5층 난간벽 안쪽 면에 붙음 → 없음
            A.face("conc", [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], h[(i + 1) % 4], b[1]), (a[0], h[i], a[1])], o)
        A.face("conc", [(a[0], h[i], a[1]), (b[0], h[(i + 1) % 4], b[1]), (x, hc, z)], (0, 1, 0))
    for (dx, dz) in ((-.65, -.65), (.65, -.65), (.65, .65), (-.65, .65), (0, .7)):
        L = rng.uniform(.5, 1.2)
        tube_path(AR, "rebar", [(x + dx, y0 - .4, z + dz), (x + dx, hc + L * .6, z + dz), (x + dx * 1.6, hc + L, z + dz * 1.5 + rng.uniform(-.2, .2))], .06, seg=5)


PBRK = Y.PBRK


def parapet_ends(A, rng):
    """떨어진 서쪽 난간벽의 남은 두 끝: 들쭉날쭉 내려가는 깨진 윗면 (맞닿는 안쪽 면·밑면 없음)."""
    y5 = YL[5]
    for (zend, sgn) in ((-1848.0, -1), (Y.HZ, 1)):
        zc = zend + sgn * PBRK
        aim = lambda u: Y.PARA - 1.0 * u / (PBRK / 2) if u <= PBRK / 2 else 2.2 - 2.0 * (u - PBRK / 2) / (PBRK / 2)
        top = [(0.0, Y.PARA)]
        u = 0.0
        while u < PBRK - .2:                                             # 앞 반 2.4..3.4 (충돌 있음), 뒤 반 0.2..2.2 (충돌 열림)
            u = min(PBRK, u + rng.uniform(.18, .32)); top.append((u, min(Y.PARA, max(.2, aim(u) + rng.uniform(-.3, .3)))))
        if top[-1][0] < PBRK:
            top.append((PBRK, rng.uniform(.2, .45)))
        prof = [(0.0, 0.0), (PBRK, 0.0)] + top[::-1]
        mats = {"*": "conc", "cap": "conc", 0: None, len(prof) - 1: None}
        prism(A, mats, prof, lambda a, b, t: (t, y5 + b, zc - sgn * a), Y.X0, Y.X0 + T, (1, 0, 0))


def edge_rebar(AR, rng):
    y5 = YL[5]
    for k in range(26):                                                  # 북쪽 가장자리 (난간 없음, 구멍 쪽으로 처짐)
        x = 450.0 + 2.0 * k + rng.uniform(-.4, .4)
        if x > Y.HX1 - .5:
            break
        yy = y5 - rng.uniform(.3, .75); L = rng.uniform(.8, 1.9)
        tube_path(AR, "rebar", [(x, yy, -1849.6), (x, yy - .02, -1848.0 + L * .55), (x + rng.uniform(-.2, .2), yy - rng.uniform(.25, .9), -1848.0 + L)], .06, seg=5)
    for k in range(26):                                                  # 동쪽 가장자리 (판과 안 닿게 z < −1800 — 판 윗면이 0.9 아래, 끝 x ≥ 501.25)
        z = -1846.5 + 2.1 * k + rng.uniform(-.4, .4)
        if z > -1800.0:
            break
        yy = y5 - rng.uniform(.3, .75); L = rng.uniform(.4, .75)
        tube_path(AR, "rebar", [(Y.HX1 + 1.6, yy, z), (Y.HX1 - L * .55, yy - .02, z), (Y.HX1 - L, yy - rng.uniform(.15, .45), z + rng.uniform(-.2, .2))], .06, seg=5)
    for (zend, sgn) in ((-1848.0, -1), (Y.HZ, 1)):                       # 떨어진 서쪽 난간벽 끝
        for yy in (y5 + .5, y5 + 1.0):
            tube_path(AR, "rebar", [(Y.X0 + .5, yy, zend + sgn * 2.4), (Y.X0 + .5, yy + .02, zend - sgn * .3), (Y.X0 + .4, yy - .5, zend - sgn * .7)], .06, seg=5)


def prail(A, rng, a, b, y, span=3.2, h=2.5):
    """observatory rail() 과 같되 기둥 윗면 없음 (손잡이가 덮음, 맞닿은 면 안 남게) · 손잡이 폭 = 기둥 폭."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / span)); d = L / n
    f = Fr((a[0], y, a[1]), -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i in range(n + 1):
        f.box(A, {"*": "rail", "-y": None, "+y": None}, i * d - .14, i * d + .14, -.14, .14, 0, h - .22)
    for j in range(n):
        f.box(A, {"*": "rail", "-x": None, "+x": None}, j * d + .14, (j + 1) * d - .14, -.07, .07, h * .55 - .07, h * .55 + .07)
    f.box(A, "rail", -.14, n * d + .14, -.14, .14, h - .22, h)


# ---------------- 코어: 문틀·문짝·승강기 문·손잡이·옥상 난간 ----------------
def core_details(AD, AR, rng):
    for _, ca in Y.CORES:
        for k in range(6):
            y = YL[k]
            zf, zi = Y.CS + T, Y.CS                                      # 남쪽 벽 바깥 면 / 안 면
            x0, x1, H = ca + 0.5, ca + 0.5 + Y.DOOR_W, Y.DOOR_H
            box(AD, {"*": "metal", "-z": None, "-y": None}, x0 - .45, x0, y, y + H + .45, zf, zf + .1)
            box(AD, {"*": "metal", "-z": None, "-y": None}, x1, x1 + .45, y, y + H + .45, zf, zf + .1)
            box(AD, {"*": "metal", "-z": None, "-x": None, "+x": None}, x0, x1, y + H, y + H + .45, zf, zf + .1)
            if rng.random() < .75:                                       # 서쪽 짝: 안으로 90° 열려 벽 쪽에
                box(AD, {"*": "door", "-y": None}, x0 + .1, x0 + .25, y, y + H - .1, zi - 5.0, zi - .05)
                LEAVES.append((y, y + H - .1, [(x0 + .1, zi - 5.0), (x0 + .25, zi - 5.0), (x0 + .25, zi - .05), (x0 + .1, zi - .05)]))
            q = rng.random()
            if q < .55:                                                  # 동쪽 짝: 밖으로 180° 젖혀져 벽에 붙음
                box(AD, {"*": "door", "-y": None}, x1 + .5, x1 + 5.0, y, y + H - .1, zf + .14, zf + .29)
                LEAVES.append((y, y + H - .1, [(x1 + .5, zf), (x1 + 5.0, zf), (x1 + 5.0, zf + .29), (x1 + .5, zf + .29)]))
            elif q < .8:                                                 # 경첩 하나 빠져 기운 채 벽에 기댐
                f = Fr((x1 + 3.0, y, zf + .80), 0, ("u", -6.0))         # 밑 모서리 바닥, 윗 뒷모서리가 벽에서 0.006
                f.box(AD, {"*": "door", "-y": None}, -2.45, 2.45, 0.0, .16, 0.0, H - .4)
                LEAVES.append((y, y + H, [(x1 + .55, zf), (x1 + 5.45, zf), (x1 + 5.45, zf + .96), (x1 + .55, zf + .96)]))
            if k < 5:                                                    # 승강기 문 (홈 안, 살짝 벌어짐)
                zw = Y.CS - Y.LAND; ex0, ex1 = elev_x(ca)
                box(AD, {"*": "lift", "-z": None, "-x": None, "+y": None, "-y": None}, ex0, ex0 + 2.6, y, y + 8.0, zw - .23, zw - .1)
                box(AD, {"*": "lift", "-z": None, "+x": None, "+y": None, "-y": None}, ex0 + 2.95, ex1, y, y + 8.0, zw - .23, zw - .1)
                box(AD, {"*": "metal", "-z": None, "-y": None}, ex0 - .6, ex0, y, y + 8.6, zw, zw + .08)
                box(AD, {"*": "metal", "-z": None, "-y": None}, ex1, ex1 + .6, y, y + 8.6, zw, zw + .08)
                box(AD, {"*": "metal", "-z": None, "-x": None, "+x": None}, ex0, ex1, y + 8.0, y + 8.6, zw, zw + .08)
                box(AD, {"*": "metal", "-z": None}, ex1 + 1.0, ex1 + 1.5, y + 3.6, y + 4.6, zw, zw + .06)
                hand_rails(AR, ca, y, k)
        # 옥상: 계단 구멍 둘레 난간 (상자 모형 '옥상 계단 난간' 자리)
        y = YL[5]; zl = Y.CS - Y.LAND - Y.STEP_T * (Y.STEP_N - 1)
        prail(AR, rng, (ca + .2, Y.CS - Y.LAND + .16), (ca + 5.8, Y.CS - Y.LAND + .16), y, span=2.0, h=3.5)
        prail(AR, rng, (ca + 6.2, zl + .2), (ca + 6.2, Y.CS - Y.LAND - .5), YL[5] - TH, span=2.4, h=4.5)


def hand_rails(A, ca, y, k):
    """가운데 벽 양쪽에 벽 손잡이 (관 + 받침 3)."""
    zs = Y.CS - Y.LAND; zl = zs - Y.STEP_T * (Y.STEP_N - 1)
    for (wx, off, y0, z0, z1, sgn) in ((ca + 6.0, -.22, y, zs, zl, 1), (ca + 6.0 + Y.SPINE, .22, y + 6.0, zl, zs, -1)):
        def ry(z):
            return y0 + Y.STEP_R * (abs(z - z0) / Y.STEP_T + 1.0) + 3.0
        za, zb = z0 - sgn * .1 if sgn > 0 else z0 + .1, z1 + (.1 if sgn > 0 else -.1)
        x = wx + off
        tube_path(A, "rail", [(x, ry(za), za), (x, ry(zb), zb)], .06, seg=6)
        for t in (.15, .5, .85):
            z = za + (zb - za) * t; yt = ry(z) - .06
            if not ((yt - .12 >= y and yt <= y + FH - TH) or (k < 4 and yt - .12 >= y + FH)):
                continue                                                 # 받침은 가운데 벽(이 층 또는 위층 것)에만
            if off < 0:
                box(A, {"*": "rail", "+x": None}, wx - .22, wx, yt - .12, yt, z - .05, z + .05)
            else:
                box(A, {"*": "rail", "-x": None}, wx, wx + .22, yt - .12, yt, z - .05, z + .05)


# ---------------- 옥상 소품 · 요금소 차단기 · 간판 ----------------
def jersey(A, f):
    prof = [(-1.1, 0), (1.1, 0), (1.1, .25), (.6, .95), (.35, 3.4), (-.35, 3.4), (-.6, .95), (-1.1, .25)]
    prism(A, {"*": "jersey", 0: None}, prof, lambda a, b, t: f.p(t, a, b), -4.5, 4.5, tuple(f.u))


def bag(A, f, u, v, w, rng, L=1.9, W=1.15, H=.6):
    """자루 하나: 납작한 팔각 단면, 가운데 부풀고 두 끝 오므림 (밑면 없음 — 바닥·밑 자루 위)."""
    r = math.radians(rng.uniform(-3, 3)); o = Vector(f.p(u, v, w))
    U = f.u * math.cos(r) + f.v * math.sin(r); Vv = f.v * math.cos(r) - f.u * math.sin(r)
    c = .22; prof = [(-W / 2 + c, 0), (W / 2 - c, 0), (W / 2, c), (W / 2, H - c), (W / 2 - c, H), (-W / 2 + c, H), (-W / 2, H - c), (-W / 2, c)]
    st = [(-L / 2, .5, .45), (-L / 2 + .16, .86, .9), (-.35, 1.0, 1.0), (.35, 1.0, 1.0), (L / 2 - .16, .86, .9), (L / 2, .5, .45)]
    rings = []
    for (uu, sv, sw) in st:
        rings.append([tuple(o + U * uu + Vv * (pv * sv) + f.w * (pw * sw if pw < H / 2 else H - (H - pw) * sw - (1 - sw) * H * .35)) for pv, pw in prof])
    for i in range(len(st) - 1):
        ctr = o + U * ((st[i][0] + st[i + 1][0]) / 2) + f.w * (H / 2)
        for k in range(1, 8):
            j = (k + 1) % 8
            a, b = Vector(rings[i][k]), Vector(rings[i][j])
            A.face("sand", [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], tuple((a + b) / 2 - ctr))
    A.face("sand", rings[0], tuple(-U)); A.face("sand", rings[-1], tuple(U))


def sandbags(A, f, rng):
    for (w, vs, us) in ((0.0, (-.62, .62), (-2.05, 0.0, 2.05)), (.62, (-.62, .62), (-1.03, 1.03)), (1.24, (0.0,), (-2.05, 0.0, 2.05))):
        for v in vs:
            for u in us:
                bag(A, f, u + rng.uniform(-.03, .03), v, w, rng)


def pipes(A):
    """층마다 천장 스프링클러 관 (남·북 통로, x 를 따라) + 매달개 6 마다. 가르는 벽(x 643)에 끝이 닿음 → 그 끝 뚜껑 없음."""
    for k in range(5):
        ys = YL[k + 1] - TH                                              # 위층 슬래브 밑
        for z in (-1777.0, -1859.0):
            yc = ys - .9
            cyl(A, "pipe", (450.2, yc, z), "x", .12, Y.LW0 - 450.2, seg=8, caps=(True, False))
            x = 453.0
            while x < Y.LW0 - 1.0:
                cyl(A, "pipe", (x, yc + .12, z), "y", .04, .9 - .12, seg=5, caps=(False, False))
                x += 6.0


def lamp(A, rng, x, z):
    y = YL[5]; dx, dz = ORG[0] - x, ORG[2] - z
    f = Fr((x, y, z), math.degrees(math.atan2(-dz, dx)))
    f.box(A, {"*": "metal", "-y": None}, -.5, .5, -.5, .5, 0, .3)
    cyl(A, "metal", (x, y + .3, z), "y", .2, 12.7, seg=8, caps=(False, False))
    f.box(A, "metal", -.3, 2.8, -.22, .22, 13.0, 13.3)
    if rng.random() < .75:
        f.box(A, {"*": "metal", "+y": None, "-y": "lamp"}, 1.6, 2.8, -.4, .4, 12.7, 13.0)
    else:                                                                # 등갓 떨어짐: 전선만 늘어짐
        tube_path(A, "dark", [f.p(2.6, 0, 13.0), f.p(2.7, .05, 12.2), f.p(2.55, .12, 11.5)], .035, seg=6, caps=(False, True))


def barriers(A, rng):
    """요금소 차단기 두 벌 (parking_layout 의 BAR_OUT·BAR_IN·ISL·ISL_IN). 차로에는 아무것도 두지 않음 (2026-12-18 입구·출구 나눔)."""
    g = G + .8
    # 출구 (남쪽 섬 동쪽 끝 남쪽 가장자리): 함 + 축 머리 + 위로 들린 채 녹슬어 멈춘 팔 (충돌 '출구 차단기 (들림)' x +0.3..−0.3, y G+3.4..G+19.4, z ISL[3]−0.9..−0.5)
    bx0, bx1 = Y.BAR_OUT; bz0, bz1 = Y.ISL[3] - 1.2, Y.ISL[3] - .2
    box(A, {"*": "metal", "-y": None}, bx0, bx1, g, G + 4.0, bz0, bz1)
    box(A, {"*": "metal", "-y": None}, bx0 + .15, bx1 - .15, G + 4.0, G + 4.45, bz0 + .15, bz1 - .15)          # 축 머리
    ax0, ax1, az0, az1 = bx0 + .3, bx1 - .3, Y.ISL[3] - .9, Y.ISL[3] - .5
    box(A, {"*": "stripe", "-y": None, "+y": None}, ax0, ax1, G + 4.45, G + 19.15, az0, az1)
    box(A, {"*": "metal", "-y": None}, ax0 - .03, ax1 + .03, G + 19.15, G + 19.4, az0 - .03, az1 + .03)      # 팔 끝 고무 마개
    # 입구 (북쪽 섬 서쪽 끝 북쪽 가장자리): 함 + 축 + 부러진 팔 토막 (섬 쪽으로 꺾임) + 섬 위에 떨어진 팔
    bx0, bx1 = Y.BAR_IN; bz0, bz1 = Y.ISL_IN[2] + .2, Y.ISL_IN[2] + 1.2
    box(A, {"*": "metal", "-y": None}, bx0, bx1, g, G + 4.0, bz0, bz1)
    zc = (bz0 + bz1) / 2
    box(A, {"*": "metal", "-x": None, "+x": None}, bx1, bx1 + .15, G + 3.1, G + 3.4, zc - .15, zc + .15)        # 축 (함 → 토막)
    box(A, {"*": "stripe", "-x": None, "+z": "dark"}, bx1 + .15, bx1 + .55, G + 3.05, G + 3.45, zc - .2, zc + 1.1)  # 토막 (부러진 끝 = 어둠)
    f = Fr((679.6, g, (Y.ISL_IN[2] + Y.ISL_IN[3]) / 2 + .5), 96)                # 떨어진 팔: 길이 5.6 (v 방향 ≈ 동쪽), 섬 위 (차로 밖)
    f.box(A, {"*": "stripe", "-y": None, "-z": "dark", "+z": "dark"}, -.2, .2, -2.8, 2.8, 0, .4)
    LEAVES.append((g, g + .4, [(lambda q: (q[0], q[2]))(f.p(a, b, 0)) for a, b in ((-.2, -2.8), (.2, -2.8), (.2, 2.8), (-.2, 2.8))]))


def psign(A):
    """동쪽 경사로 벽 바깥 (x 668) 세로 간판: 판 3 × 18, 받침 팔 2."""
    xw, z = Y.X1, -1795.0; y0, y1 = 40.0, 58.0; xa, xb = xw + 1.0, xw + 4.0
    for (zz, s) in ((z + .2, 1), (z - .2, -1)):
        pts = [(xa, y0, zz), (xb, y0, zz), (xb, y1, zz), (xa, y1, zz)]
        uv = [((p[0] - xa) / 3.0 if s > 0 else (xb - p[0]) / 3.0, (p[1] - y0) / 18.0) for p in pts]
        A.face("psign", pts, (0, 0, s), uv=uv)
    box(A, "metal", xa, xb, y0 - .2, y0, z - .2, z + .2)
    box(A, "metal", xa, xb, y1, y1 + .2, z - .2, z + .2)
    box(A, "metal", xa - .2, xa, y0, y1, z - .2, z + .2)
    box(A, "metal", xb, xb + .2, y0, y1, z - .2, z + .2)
    for yy in (y0 + 2.0, y1 - 2.0):
        box(A, {"*": "metal", "-x": None, "+x": None}, xw, xa - .2, yy, yy + .4, z - .1, z + .1)


def booth_bits(A):
    """부스 두 벌: 남은 유리 한 장 (차로 반대쪽 창) + 안쪽 계산대 (차로 쪽 창 밑). 출구 = 차로 남쪽(+z), 입구 = 차로 북쪽(−z)."""
    g = G + .8
    for (isl, (x0, x1), lane) in ((Y.ISL, Y.BOOTH, 1), (Y.ISL_IN, Y.BOOTH_IN, -1)):
        z0, z1 = isl[2] + .3, isl[3] - .3
        a, b = ((x0 + .6, (x0 + x1) / 2 - .1) if lane > 0 else ((x0 + x1) / 2 + .1, x1 - .6))
        zg = z0 + .1 if lane > 0 else z1 - .15
        box(A, {"*": None, "-z": "glass", "+z": "glass"}, a, b, g + 3.4, g + 6.8, zg, zg + .05)
        if lane > 0:
            box(A, {"*": "booth", "-y": None, "+z": None}, x0 + .6, x1 - 1.6, g + .3, g + 3.0, z1 - .25 - .8, z1 - .25)
        else:
            box(A, {"*": "booth", "-y": None, "-z": None}, x0 + .6, x1 - 1.6, g + .3, g + 3.0, z0 + .25, z0 + .25 + .8)


ARROWS = [  # 지상 바닥 방향 화살표 (x, z, yaw: 0 남 · 90 동 · −90 서 · 180 북) — 차 흐름 = 입구 북쪽 통로 서쪽으로 → 서쪽 통로 남쪽으로 → 남쪽 통로 동쪽으로
    (632.0, -1857.5, -90), (560.0, -1857.5, -90), (488.0, -1857.5, -90),
    (462.5, -1836.0, 0), (462.5, -1800.0, 0),
    (492.0, -1777.5, 90), (560.0, -1777.5, 90), (626.0, -1777.5, 90),
    (659.0, -1777.5, 90)]                                                # 경사로 밑 '출구' 화살표 (EXIT 글자 뒤)
PAINT_Y = 0.02                                                           # 바닥 윗면 위 (겹침·깜빡임 없게)


def _pface(A, pts, c, d, ha, hl, swap=False):
    """칠 UV = Town2 RoadPaint 아틀라스 (126065911713552) 의 횡단보도 판 RP_Cross_B (u 0.703..0.801 · Roblox v 0..0.359) 가운데
    u 0.726..0.782 · Roblox v 0.09..0.31 — 알파를 세어 보니 81..100% 칠 (가장자리는 닳음). F 판(31%)은 거의 안 보였음.
    모양 하나(가운데 c, 진행 방향 d, 반폭 ha·반길이 hl)를 그 자리 안에 맞춤. swap = 진행 방향을 u 로 (넓은 글자)."""
    out = []
    for p in pts:
        rx, rz = p[0] - c[0], p[2] - c[1]
        al, ac = (rx * d[0] + rz * d[1]) / hl, (-rx * d[1] + rz * d[0]) / ha
        if swap:
            al, ac = ac, al
        out.append((0.754 + 0.028 * ac, 0.80 + 0.11 * al))                # Blender v = 1 − Roblox v
    A.face("paint", pts, (0, 1, 0), uv=out)


def arrows(A):
    y = YL[0] + PAINT_Y
    for (x, z, yaw) in ARROWS:
        f = Fr((x, y, z), yaw)
        P = lambda u, v: f.p(u, v, 0)
        d = (f.v.x, f.v.z); c = f.p(0, .1, 0); c = (c[0], c[2])
        _pface(A, [P(-.45, -3.6), P(.45, -3.6), P(.45, 1.2), P(-.45, 1.2)], c, d, 1.45, 3.7)
        _pface(A, [P(-1.45, 1.2), P(1.45, 1.2), P(0, 3.8)], c, d, 1.45, 3.7)
    # EXIT 글자 (경사로 밑, 동쪽으로 가는 운전자가 읽게 — Studio 화면으로 방향 확인함, 글자 x → 월드 +z (운전자 오른쪽 = 남) · 글자 y → 월드 +x (먼 쪽 = 동))
    cu = bpy.data.curves.new("exit_txt", "FONT"); cu.body = "EXIT"; cu.size = 2.6; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    for fp in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        try:
            cu.font = bpy.data.fonts.load(fp); break
        except Exception:
            pass
    ob = bpy.data.objects.new("exit_txt", cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
    cx, cz = 652.5, -1777.5
    for poly in me.polygons:
        _pface(A, [(cx + 2.0 * me.vertices[i].co.y, y, cz + me.vertices[i].co.x) for i in poly.vertices], (cx, cz), (1.0, 0.0), 4.2, 2.0, True)   # 운전 방향(동)으로 2배 늘림 (바닥 글자)
    ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)


def build(seed=19, cull=True):
    GOPS.clear(); CHUNKS.clear(); LEAVES.clear()
    col = _col("Parking"); rng = random.Random(seed)
    AS = {k: Acc("Parking" + k[0].upper() + k[1:], ORG) for k in ("frameW", "frameE", "ramp", "ruin", "detail")}
    if not cull:                                                         # 검사: 종류별로 따로 (겹침 목록에 이름이 남게)
        for k in ("Xplate", "Xrebar", "Xdoor", "Xrail", "Xprops"):
            AS[k] = Acc("Parking" + k, ORG)
    X = (lambda k, d: AS[k] if k in AS else AS[d])
    rows = Y.build()
    grid(rows, rng)
    pshell(AS, G + 0.01)
    ramps(AS["ramp"])
    plate(X("Xplate", "ruin"), X("Xrebar", "ruin"), rng); rubble(X("Xplate", "ruin"), rng)
    for r in rows:
        if r[0] == "부러진 기둥":
            stub(X("Xplate", "ruin"), X("Xrebar", "ruin"), rng, r[2], r[4], r[3] - r[6] / 2 + 2.4)
    parapet_ends(X("Xplate", "ruin"), rng); edge_rebar(X("Xrebar", "ruin"), rng)
    core_details(X("Xdoor", "detail"), X("Xrail", "detail"), rng)
    P = X("Xprops", "detail")
    for r in rows:
        if r[1] == "prop":
            f = Fr((r[2], r[3] - r[6] / 2, r[4]), r[9])
            jersey(P, f) if "방호벽" in r[0] else sandbags(P, f, rng)
        elif r[0] == "옥상 가로등":
            lamp(P, rng, r[2], r[4])
    barriers(P, rng); psign(P); booth_bits(P); pipes(P); arrows(P)
    cu = sum(cull_hidden(A) for A in AS.values()) if cull else 0
    rep = []
    for A in AS.values():
        rep += A.finish(col)
    for o in col.objects:                                                # 미리보기 색 (Workbench MATERIAL)
        m = o.data.materials[0]; c = RGB.get(o.name.split("_")[-1], (.5, .5, .5)); m.diffuse_color = (c[0], c[1], c[2], 1)
    big = max(rep, key=lambda t: t[1])
    return "메시 %d, 삼각형 %d, 가장 큰 것 %s %d, 숨은 면 지움 %d" % (len(rep), sum(t for _, t in rep), big[0], big[1], cu)


def export():
    obs = [o for o in bpy.data.collections["Parking"].objects if o.type == "MESH"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Parking.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", use_mesh_modifiers=True,
                             use_triangles=True, add_leaf_bones=False, bake_anim=False)
    C = {}
    for o in obs:
        vs = [v.co for v in o.data.vertices]
        c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]
        C[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    json.dump(C, open(os.path.join(OUT, "Parking_centers.json"), "w"), indent=1)
    json.dump([dict(y0=round(a, 3), y1=round(b, 3), quad=[[round(p, 3), round(q, 3)] for p, q in Q]) for a, b, Q in LEAVES],
              open(os.path.join(OUT, "Parking_leaves.json"), "w"), indent=0)
    return "내보냄 %d, 문짝·팔 자리 %d" % (len(obs), len(LEAVES))


VIEWS = {"1_se": ((725, 52, -1735), (660, 32, -1782)), "2_nw": ((405, 105, -1900), (478, 80, -1828)),
         "3_hole": ((532, 95, -1862), (478, 80, -1822)), "4_under": ((522, 79.5, -1860), (470, 77, -1815)),
         "5_ramp": ((655.5, 42.5, -1782), (655.5, 46, -1848)), "6_door": ((523, 32, -1790), (517, 29.5, -1806)),
         "7_lift": ((516, 32, -1808.5), (530, 29.5, -1811.5)), "8_aisle": ((452, 43, -1777), (600, 39, -1779)),
         "9_roof": ((690, 125, -1715), (560, 85, -1820)), "10_stub": ((492, 78.5, -1808), (462, 75, -1818)),
         "11_south": ((560, 62, -1690), (560, 50, -1766)), "12_booth": ((702, 33, -1760), (683, 28, -1785)), "15_inbooth": ((702, 33, -1872), (680, 28, -1850)),
         "16_arrows": ((672, 40, -1760), (600, 25, -1790)), "17_arrowsN": ((640, 40, -1868), (560, 25, -1857)),
         "13_stair": ((511, 33, -1808.5), (511, 34, -1822)), "14_lamp": ((600, 92, -1850), (620, 86, -1860))}


def preview(folder):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name in ("Cube", "Light", "Camera")]:
        bpy.data.objects.remove(o)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = os.environ.get("NOSHADOW") is None; sh.show_backface_culling = True
    sc.render.resolution_x, sc.render.resolution_y = 1200, 700
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 24; cam.data.clip_end = 2000
    B = lambda p: Vector((-(p[0] - ORG[0]), p[2] - ORG[2], p[1] - ORG[1]))
    only = os.environ.get("VIEW")
    for k, (a, b) in VIEWS.items():
        if only and k not in only.split(","):
            continue
        cam.location = B(a); cam.rotation_euler = (B(b) - B(a)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(folder, k + ".png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if "check" in args:
        print("BUILD", build(cull=False))
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read(), globals())
        obs = [o for o in bpy.data.collections["Parking"].objects if not o.name.startswith("ParkingX")]
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
        print("OVER", check_overlaps(["Parking"], limit=int(os.environ.get("OVL", "70"))))
    print("BUILD", build())
    if "check" in args:
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read(), globals())
        print("COPL", check_coplanar(["Parking"], limit=int(os.environ.get("OVL", "25"))))
    if "export" in args or "prev" in args:
        print("WEAR", wear(bpy.data.collections["Parking"]))
    if "export" in args:
        print(export())
    if "prev" in args:
        preview(args[args.index("prev") + 1])
