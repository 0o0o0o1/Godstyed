# 물류 창고 (Town2 L1 테라스 북서, 절벽 밑) 수치 한 곳 모음 (2026-12-21, docs/zones/Town_이어서할일.md ⑦-24)
#   python scripts/warehouse_layout.py → exports/town2_warehouse.lua (상자 모형 = 나중에 투명 충돌) + 겹침 검사
# 좌표는 전부 월드 (x 동쪽+, y 위, z 남쪽+). town2_layout.py 의 bld("물류 창고") 자리는 옛것 — 이 파일이 기준.
# 사용자 결정: 떨어진 서쪽 고가가 동쪽 끝을 덮침 / 높은 선반 + 2층 통로 / 골판 철판 + 박공지붕.
#   본 창고 x −682..−564 (서쪽은 언덕 흙 때문에 −682 가 한계), 동쪽 달개 −564..−522 는 교각 C~절벽 사이 빠진 고가 칸(F3)에 깔림.
import json, math, os, random

G, F, M = 24.5, 28.5, 39.5               # 땅 / 창고 바닥 (하역장 높이 4) / 2층 통로 윗면
X0, X1, Z0, Z1 = -682.0, -564.0, -1776.0, -1862.0   # 바깥면 (Z0 남쪽, Z1 북쪽)
T = 1.0
EAVE, RIDGE, ZR = 52.5, 62.5, -1819.0
BASE = 34.5                              # 여기까지 콘크리트 벽, 위는 골판
BAY = (X1 - X0) / 6
FX = [X0 + BAY * i for i in range(1, 6)] # 뼈대 줄
PIT = math.atan2(RIDGE - EAVE, ZR - Z1)
DOCKS = [-632.83, -613.17, -593.5, -573.83]   # 하역문 가운데 (10×11): 열림 / 닫힘 / 반 열림 / 열림 + 트레일러
RAMP_D = (-656.0, -645.5)                # 지게차 경사로 문
MAN = (-675.0, -669.0)
NEXIT = (-636.0, -630.0)
OX, OZ = -660.0, -1826.0                 # 사무실 동쪽 면 / 남쪽 면
RACKS = [("선반 A", -648.0), ("선반 B", -602.0), ("선반 C", -583.0)]   # 서쪽 x, 폭 8
RZ0, RZ1 = -1806.0, -1844.0
# 떨어진 고가 F3 (폭 40 = 원래 상판 폭)
SA_X, SA_LOW, SA_Z = -571.9, 26.4, (-1857.0, -1823.0)
SA_A = math.asin((M - SA_LOW) / 40.0)

B = []
random.seed(24)


def b(name, kind, x0, x1, y0, y1, z0, z1, rot=(0, 0, 0)):
    B.append((name, kind, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), *rot))


def wall(name, kind, ax, t0, t1, u0, u1, y0, y1, ops=()):
    """ops = [(u0,u1,y0,y1)] 구멍 (높이가 같은 열에 하나씩만)"""
    u = u0
    P = []
    for (p, q, a, c) in sorted(ops):
        a, c = max(a, y0), min(c, y1)
        if c <= a:
            continue
        P += [(u, p, y0, y1), (p, q, y0, a), (p, q, c, y1)]
        u = q
    P.append((u, u1, y0, y1))
    for (p, q, a, c) in P:
        if q - p > 1e-6 and c - a > 1e-6:
            b(name, kind, *((p, q, a, c, t0, t1) if ax == "x" else (t0, t1, a, c, p, q)))


def wall2(name, ax, t0, t1, u0, u1, ops=(), glass=()):
    wall(name + " 아래", "base", ax, t0, t1, u0, u1, F, BASE, ops)
    wall(name + " 골판", "sheet", ax, t0, t1, u0, u1, BASE, EAVE, list(ops) + list(glass))
    for (p, q, a, c) in glass:
        m = (t0 + t1) / 2
        b(name + " 창", "glass", *((p, q, a, c, m - .15, m + .15) if ax == "x" else (m - .15, m + .15, a, c, p, q)))


def holed(name, kind, x0, x1, y0, y1, z0, z1, holes):
    xs = sorted({x0, x1} | {min(max(v, x0), x1) for h in holes for v in h[:2]})
    for a, c in zip(xs, xs[1:]):
        z = z0
        for h in sorted([h for h in holes if h[0] < (a + c) / 2 < h[1]], key=lambda h: h[2]):
            p, q = max(h[2], z0), min(h[3], z1)
            if q <= p:
                continue
            if p > z + 1e-6:
                b(name, kind, a, c, y0, y1, z, p)
            z = q
        if z < z1 - 1e-6:
            b(name, kind, a, c, y0, y1, z, z1)


def rail(x0, x1, z0, z1, y=M):
    b("난간", "rail", x0, x1, y, y + 3.4, z0, z1)


def build():
    B.clear()
    xi0, xi1, zs, zn = X0 + T, X1 - T, Z0 - T, Z1 + T     # 안쪽 면
    b("바닥", "floor", X0, X1, G - .5, F, Z1, Z0)
    # --- 벽 ---
    dock = [(c - 5, c + 5, F, F + 11) for c in DOCKS]
    hi = lambda xs: [(x - 6, x + 6, 45.0, 49.0) for x in xs]
    wall2("남쪽 벽", "x", zs, Z0, X0, X1, [(MAN[0], MAN[1], F, F + 8), (RAMP_D[0], RAMP_D[1], F, F + 11)] + dock)
    wall2("북쪽 벽", "x", Z1, zn, X0, X1, [(NEXIT[0], NEXIT[1], F, F + 8)], hi([X0 + BAY * (i + .5) for i in (1, 3, 4)]))
    wall2("서쪽 벽", "z", X0, xi0, zn, zs, (), [(-1857, -1847, 43, 48), (-1842, -1832, 43, 48), (-1800, -1786, 43, 48)])
    # 동쪽 벽: 위 찢긴 구멍 (상판이 박힘) + 바닥에서 드나드는 구멍
    wall2("동쪽 벽", "z", xi1, X1, zn, zs, [(-1858, -1822, 31, EAVE), (-1821, -1805, F, F + 12)])
    b("하역문 2 (닫힘)", "door", DOCKS[1] - 5, DOCKS[1] + 5, F, F + 11, zs + .3, Z0 - .3)
    b("하역문 3 (반 열림)", "door", DOCKS[2] - 5, DOCKS[2] + 5, F + 6, F + 11, zs + .3, Z0 - .3)
    h = RIDGE - EAVE
    for (nm, x0, x1) in (("서쪽 박공", X0, xi0), ("동쪽 박공", xi1, X1)):
        b(nm, "w:sheet", x0, x1, EAVE, RIDGE, ZR, Z0, (0, 180, 0))
        if x0 == X0:                                  # 동쪽 북반은 상판에 뜯겨 없음
            b(nm, "w:sheet", x0, x1, EAVE, RIDGE, Z1, ZR)
    # --- 지붕: 칸 × 양면 × (골판·채광·골판) ---
    L = (Z0 + 2 - ZR) / math.cos(PIT)
    for i in range(6):
        xa, xb = X0 + BAY * i - (1.5 if i == 0 else 0), X0 + BAY * (i + 1) + (1.5 if i == 5 else 0)
        for s in (1, -1):                             # 1 남쪽 면, −1 북쪽 면
            for (u0, u1, kd) in ((0, .4, "roof"), (.4, .6, "glass"), (.6, 1, "roof")):
                if i == 5 and s == -1 and u1 > .4:    # 뜯긴 칸: 용마루 쪽만 남음
                    continue
                d = (u0 + u1) / 2 * L
                B.append(("지붕" if kd == "roof" else "지붕 채광창", kd, (xa + xb) / 2,
                          RIDGE - d * math.sin(PIT) + .4 * math.cos(PIT), ZR + s * (d * math.cos(PIT) + .4 * math.sin(PIT)),
                          xb - xa, .8, (u1 - u0) * L, math.degrees(PIT) * s, 0, 0))
    # 늘어진 지붕 골판 (통로 머리 위 8 이상)
    B.append(("늘어진 골판", "roof", -574.0, 52.0, -1846.0, 12.0, .4, 9.0, -48, 0, 0))
    # --- 뼈대 ---
    cols = []
    for x in FX:
        for (z0, z1) in ((zn, zn + 1.6), (zs - 1.6, zs)):
            b("뼈대 기둥", "steel", x - .6, x + .6, F, EAVE - .6, z0, z1)
            cols.append((x - .6, x + .6, z0, z1))
        for s in (1, -1):
            d = (ZR - Z1 - 3) / 2
            B.append(("뼈대 들보", "steel", x, RIDGE - d * math.tan(PIT) - 1.1, ZR + s * d, 1.0, 1.8, 2 * d / math.cos(PIT), math.degrees(PIT) * s, 0, 0))
    # --- 사무실 2층 + 데크 ---
    holed("2층 바닥", "deck", xi0, OX, M - 1, M, zn, -1797.0, cols)
    for (y0, y1, n) in ((F, M - 1, "1층"), (M, M + 10, "2층")):
        up = n == "2층"
        eo = [(-1858.5, -1853.5, y0, y0 + 8), (-1848, -1830, y0 + 3, y0 + 8)] if up else [(-1842, -1837, y0, y0 + 8)]
        wall("사무실 동벽 " + n, "core", "z", OX - T, OX, zn, OZ, y0, y1, eo)
        wall("사무실 남벽 " + n, "core", "x", OZ - T, OZ, xi0, OX - T, y0, y1, [(-673, -668, y0, y0 + 8)])
    b("사무실 지붕", "deck", xi0, OX, M + 10, M + 10.6, -1859.4, OZ)
    for z in (-1797.6, -1811.0):
        b("데크 기둥", "steel", OX - .9, OX - .1, F, M - 1, z - .4, z + .4)
    rail(OX - .3, OX, OZ, -1805.0)
    rail(OX - .3, OX, -1799.0, -1797.0)
    rail(-675.0, OX - .3, -1797.3, -1797.0)
    # 계단 서: 참 x −681..−675 → 동쪽으로 내려감
    b("계단 서 참", "deck", xi0, -675.0, M - 1, M, -1797.0, -1791.0)
    rail(xi0, -675.0, -1791.3, -1791.0)
    n, r = 16, (M - F) / 16
    for i in range(1, n):
        b("계단 서", "step", -675.0 + 1.4 * (i - 1), -675.0 + 1.4 * i, M - r * (i + 1), M - r * i, -1797.0, -1791.0)
        b("계단 동", "step", -576.0 - 1.4 * i, -576.0 - 1.4 * (i - 1), M - r * (i + 1), M - r * i, -1853.0, -1847.5)
    # 북쪽 통로 (사무실 → 동쪽 찢긴 곳, 고가 상판과 이어짐)
    holed("북쪽 통로", "deck", OX, SA_X - .1, M - .8, M, zn, -1853.0, cols)
    b("계단 동 참", "deck", -576.0, SA_X - .1, M - .8, M, -1853.0, -1847.5)
    rail(OX, -597.0, -1853.3, -1853.0); rail(-597.0, -576.0, -1853.3, -1853.0)
    rail(-576.0, SA_X - .1, -1847.8, -1847.5)
    for x in FX[1:]:
        b("통로 기둥", "steel", x - .4, x + .4, F, M - .8, -1854.2, -1853.4)
    # 가운데 다리 (동쪽 끝이 끊겨 뛰어내림)
    b("가운데 다리", "deck", OX, -592.0, M - .8, M, -1805.0, -1799.0)
    rail(OX, -594.0, -1805.0, -1804.7); rail(OX, -600.0, -1799.3, -1799.0)
    for x in (FX[1], FX[3]):
        for z in (-1804.5, -1799.5):
            b("다리 기둥", "steel", x - .4, x + .4, F, M - .8, z - .4, z + .4)
    # --- 선반 (폭 8, 4칸, 3단) ---
    bl = (RZ0 - RZ1) / 4
    for (nm, x) in RACKS:
        tiers = lambda j: 1 if (nm == "선반 C" and j < 2) else 2    # C 북쪽은 윗단이 떨어짐
        for j in range(5):
            z = RZ1 + bl * j
            z0 = min(max(z - .25, RZ1), RZ0 - .5)
            top = F + (17 if tiers(min(j, 3)) == 2 else 10)
            for xx in (x, x + 3.75, x + 7.5):
                b(nm + " 기둥", "rack", xx, xx + .5, F, top, z0, z0 + .5)
        for j in range(4):
            za, zb = RZ1 + bl * j + .3, RZ1 + bl * (j + 1) - .3
            for k in range(tiers(j) + 1):
                y = F + (.3 if k == 0 else 6 * k)
                if k:
                    b(nm + " 단", "shelf", x + .5, x + 7.5, y - .4, y, za, zb)
                for (xa, xb) in ((x + .7, x + 3.6), (x + 4.4, x + 7.3)):
                    for half in (0, 1):
                        if random.random() < .68:
                            w = (zb - za) / 2
                            b(nm + " 짐", "prop", xa, xb, y if k else F, y + random.choice((3.0, 3.8, 4.6)), za + w * half + .2, za + w * (half + 1) - .2)
    # --- 바닥 소품 (가운데 싸움터는 비움) ---
    for (x, z, w, hh, d, ry) in ((-628, -1838, 5, 4.2, 5, 14), (-612, -1812, 5, 3, 5, -22), (-634, -1786, 5, 4.2, 5, 8), (-606, -1783, 5, 5.4, 5, -6), (-588, -1786, 5, 3, 5, 31)):
        B.append(("팔레트 짐", "prop", x, F + hh / 2, z, w, hh, d, 0, ry, 0))
    B.append(("지게차", "fork", -622.0, F + 3.6, -1796.0, 5.0, 7.2, 9.0, 0, 35, 0))
    # --- 바깥: 차양·경사로·계단·트레일러 ---
    b("하역장 차양", "roof", -643.0, -565.0, F + 13, F + 13.6, Z0, Z0 + 9)
    b("지게차 경사로", "w:floor", *RAMP_D, G, F, Z0, Z0 + 10, (0, 180, 0))
    b("사람 문 참", "floor", MAN[0] - 1, MAN[1] + 1, G, F, Z0, Z0 + 3)
    b("북문 참", "floor", NEXIT[0] - 1, NEXIT[1] + 1, G, F, Z1 - 3, Z1)
    for i in range(1, 6):
        y = F - i * 4 / 6
        b("사람 문 계단", "step", MAN[0] - 1, MAN[1] + 1, G, y, Z0 + 3 + 1.1 * (i - 1), Z0 + 3 + 1.1 * i)
        b("북문 계단", "step", NEXIT[0] - 1, NEXIT[1] + 1, G, y, Z1 - 3 - i, Z1 - 2 - i)
    c = DOCKS[3]
    za, zb = Z0 + .4, Z0 + 28.4
    b("트레일러 바닥", "truck", c - 5.5, c + 5.5, F - 1.4, F, za, zb)
    for s in (-1, 1):
        b("트레일러 옆", "truck", c + s * 5.5, c + s * 5.1, F, F + 9, za, zb)
    b("트레일러 앞", "truck", c - 5.1, c + 5.1, F, F + 9, zb - .4, zb)
    b("트레일러 지붕", "truck", c - 5.5, c + 5.5, F + 9, F + 9.4, za, zb)
    b("트레일러 바퀴", "truck", c - 4.8, c + 4.8, G, F - 1.4, za + 3, za + 10)
    b("트레일러 받침", "truck", c - 3, c + 3, G, F - 1.4, zb - 7, zb - 6)
    # --- 동쪽 달개 (깔림) + 떨어진 고가 F3 ---
    P = 24.8
    b("달개 바닥", "floor", X1 + .01, -522.0, G - .5, P, zn, -1793.2)
    for (x0, x1, y) in ((X1, -552, 37.0), (-552, -540, 33.0), (-540, -522, 29.0)):
        b("달개 북벽 남은 것", "sheet", x0, x1, P, y, Z1, zn)
    b("달개 동벽 남은 것", "sheet", -523.0, -522.0, P, 29.0, zn, -1850.0)
    b("달개 동벽 남은 것", "base", -523.0, -522.0, P, 30.0, -1804.0, -1794.2)
    b("달개 남벽 남은 것", "base", -555.0, -535.0, P, 30.0, -1794.2, -1793.2)
    ca, sa = math.cos(SA_A), math.sin(SA_A)

    def onslab(nm, kd, u0, u1, h0, h1, z0, z1):       # u = 서쪽 윗 모서리에서 상판 따라, h = 윗면에서 위로
        u, hh = (u0 + u1) / 2, (h0 + h1) / 2
        B.append((nm, kd, SA_X + u * ca + hh * sa, M - u * sa + hh * ca, (z0 + z1) / 2, u1 - u0, h1 - h0, z1 - z0, 0, 0, -math.degrees(SA_A)))
    onslab("고가 F3 상판", "road", 0, 40, -1.5, 0, *SA_Z)
    onslab("고가 F3 방호벽", "fallen", 38.8, 40, 0, 3, SA_Z[0], -1847)
    onslab("고가 F3 방호벽", "fallen", 38.8, 40, 0, 3, -1831, SA_Z[1])
    b("고가 F3 밑 잔해", "rubble", X1 + .5, -556.0, P, 31.0, -1855.0, -1824.0)
    b("고가 F3 밑 잔해", "rubble", -556.0, -549.0, P, 28.6, -1852.0, -1827.0)
    a2 = math.atan2(30.0 - P - .1, 26.8)
    L2 = 30.0 / math.cos(a2)
    yb = P + .1 + 15 * math.tan(a2)
    B.append(("고가 F3 조각", "road", -538.5, yb + .75 / math.cos(a2), -1806.0, 29.0, 1.5, L2, -math.degrees(a2), 0, 0))
    B.append(("찢긴 곳 잔해 비탈", "w:rubble", -559.5, (P + F) / 2, -1813.0, 16.0, F - P, 9.0, 0, -90, 0))
    xe = SA_X + 40 * ca                               # 상판 아래쪽 끝 턱 → 잔해로 밟고 오름
    B.append(("상판 끝 잔해 비탈", "w:rubble", xe + 2.5, (P + SA_LOW) / 2, -1839.0, 15.0, SA_LOW - P, 5.0, 0, -90, 0))
    return B


def check():
    """돌리지 않은 상자끼리 파고든 곳 (0.05 넘게). 선반·소품·기둥·난간이 다른 것에 박히면 알림"""
    R = [r for r in B if abs(r[8]) + abs(r[9]) + abs(r[10]) < .01 and not r[1].startswith("w:")]
    e = {}
    for i, p in enumerate(R):
        for q in R[i + 1:]:
            d = min((p[5 + k] + q[5 + k]) / 2 - abs(p[2 + k] - q[2 + k]) for k in range(3))
            if d > .05:
                k = p[0] + " ↔ " + q[0]
                e[k] = max(e.get(k, 0), d)
    return e


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build()
    rows = ["{%s}" % ",".join([json.dumps(r[0], ensure_ascii=False), json.dumps(r[1])] + ["%.3f" % v for v in r[2:]]) for r in B]
    src = open(os.path.join(root, "scripts", "town2_warehouse.lua"), encoding="utf-8").read().replace("--@DATA@", ",\n".join(rows))
    open(os.path.join(root, "exports", "town2_warehouse.lua"), "w", encoding="utf-8").write(src)
    e = check()
    print("블록 %d, 상판 %.1f° 동쪽 끝 x %.1f, 겹침 %d" % (len(B), math.degrees(SA_A), SA_X + 40 * math.cos(SA_A), len(e)))
    for k, v in sorted(e.items(), key=lambda t: -t[1])[:40]:
        print(" - %s %.2f" % (k, v))


if __name__ == "__main__":
    main()
