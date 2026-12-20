# 빌라 2동 + 놀이터 (Town2 L2 언덕 위, 전망대 서쪽) 수치 한 곳 모음 (2026-12-21, docs/zones/Town_이어서할일.md ⑦-25)
#   python scripts/villa_layout.py → exports/town2_villa.lua (상자 모형 = 나중에 투명 충돌) + 겹침 검사
# 좌표는 전부 월드 (x 동쪽+, y 위, z 남쪽+). 북쪽 = L2 길(대문), 남쪽 = 절벽(시내 전망). town2_layout.py 의 bld("빌라…") 자리는 옛것 — 이 파일이 기준.
# 사용자 결정: 붉은 벽돌 옛 빌라 / 동쪽 동의 놀이터 쪽(남서) 모서리 붕괴 + 잔해 비탈로 2층 / 두 동 전 층 + 옥상 들어감.
# 동 안쪽 좌표: u = 서쪽 면에서 동쪽으로 0..76, v = 북쪽 면에서 남쪽으로 0..56 (베란다 56..62).
import json, math, os, random

G = 104.5                                # 땅
F1, FH, ST = 106.5, 14.0, 1.0            # 1층 바닥 윗면 / 층 높이 / 슬래브 두께
FL = [F1 + FH * i for i in range(4)]     # 106.5 · 120.5 · 134.5 · 옥상 148.5
R = FL[3]
W, D, VD = 76.0, 56.0, 6.0               # 동 폭 / 깊이 / 베란다 깊이
WEST, EAST = (-288.0, -2036.0), (-152.0, -2030.0)     # 동의 북서 모서리 (x, z)
T = 1.0
PAVE = 104.75                            # 마당 포장 윗면
HALL = 104.85                            # 현관 안 바닥
C0, C1, CV = 30.0, 46.0, 27.0            # 계단실 u 바깥 / v 남쪽 끝
MIDV, FLV = 7.0, 17.5                    # 중간 참 남쪽 끝 / 층 참 북쪽 끝
NS, TREAD = 8, 1.5                       # 한 줄 계단 수 (마지막 칸 = 참), 디딤 폭
DH = 8.0                                 # 문 높이
PH = 3.4                                 # 난간벽 높이
# 동쪽 동 붕괴 (u 0.. , v ..56): 층 바닥 index 1(2층)·2(3층)·3(옥상) 에서 없어진 곳
GONE = {1: (0, 20, 33, D), 2: (0, 24, 30, D), 3: (0, 27, 28, D)}
RAMP = (-14.0, 20.0, 36.0, 52.0)         # 잔해 비탈 u0, u1, v0, v1 (땅 → 2층)
HOLE_W3 = (52, 60, 36, 44)               # 서쪽 동 3층 동쪽 집 바닥 구멍 (2층으로 뛰어내림)
YARD = (-294.0, -69.0, -2058.5, -1947.0) # 담 바깥 x0, x1, z 북, z 남
GATE, BREACH = (-191.0, -171.0), (-262.0, -250.0)      # 차 대문 / 북쪽 담 무너진 틈
PIT = (-206.0, -166.0, -2043.0, -2000.0)               # 놀이터 모래밭

B = []


def b(name, kind, x0, x1, y0, y1, z0, z1, rot=(0, 0, 0)):
    B.append((name, kind, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), *rot))


def rb(name, kind, x, y, z, sx, sy, sz, rx=0, ry=0, rz=0):
    B.append((name, kind, x, y, z, sx, sy, sz, rx, ry, rz))


def holed(name, kind, x0, x1, y0, y1, z0, z1, holes):
    """holes = [(x0,x1,z0,z1)] 을 뺀 판"""
    xs = sorted({x0, x1} | {min(max(v, x0), x1) for h in holes for v in h[:2]})
    for a, c in zip(xs, xs[1:]):
        z = z0
        for h in sorted([h for h in holes if h[0] < (a + c) / 2 < h[1]], key=lambda h: h[2]):
            p, q = max(h[2], z0), min(h[3], z1)
            if q <= p:
                continue
            if p > z + 1e-6:
                b(name, kind, a, c, y0, y1, z, p)
            z = max(z, q)
        if z < z1 - 1e-6:
            b(name, kind, a, c, y0, y1, z, z1)


class Bld:
    """한 동. 좌표 (u, v) → 월드. mir=True 면 동쪽 집 (u 를 뒤집음)"""

    def __init__(s, nm, org):
        s.nm, (s.x, s.z) = nm, org

    def box(s, name, kind, u0, u1, y0, y1, v0, v1, mir=False):
        if mir:
            u0, u1 = W - u1, W - u0
        b(s.nm + " " + name, kind, s.x + u0, s.x + u1, y0, y1, s.z + v0, s.z + v1)

    def slab(s, name, kind, u0, u1, y0, y1, v0, v1, holes):
        holed(s.nm + " " + name, kind, s.x + u0, s.x + u1, y0, y1, s.z + v0, s.z + v1,
              [(s.x + h[0], s.x + h[1], s.z + h[2], s.z + h[3]) for h in holes])

    def wall(s, name, kind, ax, t0, t1, a0, a1, y0, y1, ops=(), glass=(), mir=False):
        """ax 'u' = u 방향으로 긴 벽 (t = v), 'v' = v 방향으로 긴 벽 (t = u). ops/glass = [(a0,a1,아래,위)]"""
        def put(nm, kd, p, q, lo, hi, u0, u1):
            if q - p > 1e-6 and hi - lo > 1e-6:
                s.box(nm, kd, *((p, q, lo, hi, u0, u1) if ax == "u" else (u0, u1, lo, hi, p, q)), mir=mir)
        a = a0
        for (p, q, lo, hi) in sorted(list(ops) + list(glass)):
            lo, hi = max(lo, y0), min(hi, y1)
            put(name, kind, a, p, y0, y1, t0, t1)
            put(name, kind, p, q, y0, lo, t0, t1)
            put(name, kind, p, q, hi, y1, t0, t1)
            a = q
        put(name, kind, a, a1, y0, y1, t0, t1)
        m = (t0 + t1) / 2
        for (p, q, lo, hi) in glass:
            put(name + " 창", "glass", p, q, lo, hi, m - .12, m + .12)


def stair(h, k):
    """k층 → k+1층: 서쪽 줄이 북쪽으로 오르고, 중간 참에서 돌아 동쪽 줄이 남쪽으로"""
    y, r = FL[k], FH / 2 / NS
    for i in range(1, NS):
        v = FLV - TREAD * (i - 1)
        h.box("계단", "step", C0 + T, 37.5, (y if k == 0 else y + r * (i - 1.6)) if i > 1 or k == 0 else y, y + r * i, v - TREAD, v)
        v = MIDV + TREAD * (i - 1)
        h.box("계단", "step", 38.5, C1 - T, y + FH / 2 + r * (i - 1.6), y + FH / 2 + r * i, v, v + TREAD)
    h.box("계단 중간 참", "slab", C0 + T, C1 - T, y + FH / 2 - .6, y + FH / 2, T, MIDV)
    run = TREAD * (NS - 1)
    a = math.atan2(r * NS, TREAD * NS)
    for (u, s, y0) in ((37.65, 1, y), (38.35, -1, y + FH / 2)):
        rb(h.nm + " 계단 난간", "rail", h.x + u, y0 + r * NS / 2 + 1.9, h.z + (MIDV + FLV) / 2, .25, 2.6, (run - 1) / math.cos(a), math.degrees(a) * s, 0, 0)


def unit(h, k, mir, gone, rnd):
    """한 집: 북쪽 방 + 욕실 + 부엌 + 큰 거실. gone = 이 집이 무너진 쪽인가"""
    y, top = FL[k], FL[k + 1] - ST
    g = lambda a0, a1, lo, hi, p=.6: [(a0, a1, y + lo, y + hi)] if rnd.random() < p else []
    nm = "%d층 " % (k + 1)
    # 창: 유리가 남은 것 / 깨진 것
    def win(a0, a1, lo, hi, p=.6):
        o = (a0, a1, y + lo, y + hi)
        return ([], [o]) if rnd.random() < p else ([o], [])
    o1, g1 = win(8, 20, 3, 9)
    h.wall(nm + "북쪽 벽", "brick", "u", 0, T, 0, C0, y, top, o1, g1, mir)
    o1, g1 = win(4, 11, 3, 9)
    if gone:                                          # 옆벽: 남쪽이 들쭉날쭉하게 남음
        j = [(30, 33, 8, 99), (33, 36, 4.5, 99), (36, 52, 0, 99), (52, 54, 3, 99), (54, 55, 6, 99)] if k == 0 else [(26, 29, 9, 99), (29, 55, 0, 99)]
        h.wall(nm + "옆벽", "brick", "v", 0, T, T, 55, y, top, o1 + [(p, q, y + lo, y + hi) for p, q, lo, hi in j], g1)
        j = [(1, 6, 5.5, 99), (6, 13, 2, 99), (13, 20, 6.5, 99)] if k == 0 else [(0, GONE[k][1], 0, 99)]
        if k == 0:
            h.wall(nm + "남쪽 벽", "brick", "u", 55, D, 0, 37.5, y, top, [(0, 1, y + 6, y + 99)] + [(p, q, y + lo, y + hi) for p, q, lo, hi in j] + [(22, 32, y, y + 9)])
        else:
            h.wall(nm + "남쪽 벽", "brick", "u", 55, D, GONE[k][1], 37.5, y, top, [(27, 34, y, y + 9)] if k == 1 else [(GONE[k][1], 27, y + 5, y + 99), (28.5, 34, y, y + 9)])
    else:
        o2, g2 = win(34, 46, 3, 9)
        h.wall(nm + "옆벽", "brick", "v", 0, T, T, 55, y, top, o1 + o2, g1 + g2, mir)
        o2, g2 = win(21, 32, .6, 9)
        h.wall(nm + "남쪽 벽", "brick", "u", 55, D, 0, 37.5, y, top, [(7, 18, y, y + 9)] + o2, g2, mir)
    # 칸막이
    h.wall(nm + "방 벽", "plaster", "u", 13.5, 14.5, T, C0, y, top, [(21, 27, y, y + DH)], (), mir)
    h.wall(nm + "욕실 벽", "plaster", "v", 10, 11, 14.5, 26, y, top, [(17, 22, y, y + DH)], (), mir)
    if not (gone and k):
        h.box(nm + "욕실 벽", "plaster", T, 10, y, top, 25, 26, mir)
    # 큰 가구 (벽에 붙임, 싸울 자리는 비움)
    h.box(nm + "싱크대", "furn", 11.2, 20.5, y, y + 3.4, 14.6, 17.0, mir)
    h.box(nm + "장롱", "furn", 1.1, 3.6, y, y + 8, 12.4 - 8, 12.4, mir) if not (o1 or g1) else h.box(nm + "장롱", "furn", 21, 28.8, y, y + 8, 1.1, 3.5, mir)
    h.box(nm + "침대", "furn", 5, 10, y, y + 2, 5, 13, mir)
    if rnd.random() < .75:
        h.box(nm + "소파", "furn", 34.2, 37.3, y, y + 2.6, 43.5, 52.5, mir)
    if not gone and rnd.random() < .75:
        h.box(nm + "거실장", "furn", 1.1, 3, y, y + 2.2, 47, 54, mir)


def building(nm, org, east):
    h, rnd = Bld(nm, org), random.Random(25 + east)
    void = (C0 + T, C1 - T, T, FLV)
    # --- 바닥판 ---
    h.slab("1층 바닥", "slab", 0, W, G - .4, F1, 0, D, [(39, 44.5, 0, T), (38.5, C1 - T, T, 13)])
    h.box("현관 바닥", "slab", 39, 44.5, G - .4, HALL, 0, T)
    h.box("현관 바닥", "slab", 38.5, C1 - T, G - .4, HALL, T, 13)
    r = (F1 - HALL) / 3
    for i in (1, 2):
        h.box("현관 계단", "step", 38.5, C1 - T, HALL, HALL + r * i, 10 + 1.5 * (i - 1), 10 + 1.5 * i)
    for k in (1, 2, 3):
        holes = [void] + ([GONE[k]] if east else [])
        if not east and k == 2:
            holes.append(HOLE_W3)
        h.slab(("%d층 바닥" % (k + 1)) if k < 3 else "옥상 바닥", "slab", 0, W, FL[k] - ST, FL[k], 0, D, holes)
    # --- 층 ---
    for k in range(3):
        y, top = FL[k], FL[k + 1] - ST
        n = "%d층 " % (k + 1)
        if k == 0:
            h.box(n + "현관 벽", "brick", C0, 39, y, top, 0, T)
            h.box(n + "현관 벽", "brick", 44.5, C1, y, top, 0, T)
            h.box(n + "현관 벽", "brick", 39, 44.5, HALL + DH - .3, top, 0, T)
        else:
            h.wall(n + "계단 벽", "brick", "u", 0, T, C0, C1, y, top, (), [(34, 42, y + 8.5, y + 12)])
        for (a, c) in ((C0, C0 + T), (C1 - T, C1)):
            h.wall(n + "계단실 벽", "plaster", "v", a, c, T, CV, y, top, [(19, 24.5, y, y + DH)])
        h.box(n + "계단실 벽", "plaster", C0 + T, C1 - T, y, top, CV - T, CV)
        hole = [] if (k == 0) else [(30, 37, y, y + 9)]      # 두 집 사이 벽 구멍 (막다른 곳 없애기)
        h.wall(n + "집 사이 벽", "plaster", "v", 37.5, 38.5, CV, D, y, top, hole)
        stair(h, k)
        for mir in (False, True):
            unit(h, k, mir, east and not mir, rnd)
            verandah(h, k, mir, east)
    # --- 계단실 꼭대기 (옥탑) ---
    y, top = R, R + 10
    h.wall("옥탑 벽", "brick", "u", 0, T, C0, C1, y, top, (), [(34, 42, y + 3, y + 7)])
    h.box("옥탑 벽", "brick", C0, C0 + T, y, top, T, CV)
    h.box("옥탑 벽", "brick", C1 - T, C1, y, top, T, CV)
    h.wall("옥탑 벽", "brick", "u", CV - T, CV, C0 + T, C1 - T, y, top, [(35, 41, y, y + DH)])
    h.box("옥탑 지붕", "slab", C0 - .8, C1 + .8, top, top + .9, -.8, CV + .8)
    h.box("계단 꼭대기 막이", "rail", C0 + T, 37.4, y, y + PH, FLV, FLV + .3)
    h.box("물탱크 받침", "steel", 33, 43, top + .9, top + 1.9, 4, 14)
    h.box("물탱크", "tank", 33.5, 42.5, top + 1.9, top + 9.4, 4.5, 13.5)
    # --- 옥상 난간벽 ---
    gu, gv = (GONE[3][1], GONE[3][2]) if east else (0, D)
    h.box("옥상 난간벽", "brick", 0, C0, R, R + PH, 0, T)
    h.box("옥상 난간벽", "brick", C1, W, R, R + PH, 0, T)
    h.box("옥상 난간벽", "brick", W - T, W, R, R + PH, T, D - T)
    h.box("옥상 난간벽", "brick", 0, T, R, R + PH, T, gv if east else D - T)
    h.box("옥상 난간벽", "brick", gu, W, R, R + PH, D - T, D)
    # --- 현관 차양 ---
    h.box("현관 차양", "slab", 37, 47, HALL + DH + .4, HALL + DH + 1.2, -5, 0)
    for u in (37.4, 46.0):
        h.box("차양 기둥", "brick", u, u + .6, PAVE, HALL + DH + .4, -4.8, -4.2)
    if not east:                                      # 옥탑방
        h.wall("옥탑방 벽", "plaster", "u", 4, 5, 52, 74, R, R + 9, (), [(58, 66, R + 3, R + 7)])
        h.wall("옥탑방 벽", "plaster", "u", 25, 26, 52, 74, R, R + 9, [(55, 61, R, R + DH)], [(64, 71, R + 3, R + 7)])
        h.box("옥탑방 벽", "plaster", 52, 53, R, R + 9, 5, 25)
        h.box("옥탑방 벽", "plaster", 73, 74, R, R + 9, 5, 25)
        h.box("옥탑방 지붕", "roof", 50.5, 74.9, R + 9, R + 9.8, 2.5, 29)
        h.box("평상", "furn", 8, 18, R, R + 1.6, 34, 42)
        h.box("빨래 기둥", "steel", 24, 24.5, R, R + 7, 40, 40.5)
        h.box("빨래 기둥", "steel", 24, 24.5, R, R + 7, 50, 50.5)
    else:
        h.box("장독대", "furn", 62, 73, R, R + 1.4, 4, 12)
        h.box("옥상 텃밭 상자", "furn", 56, 72, R, R + 1.8, 46, 50)
    return h


def verandah(h, k, mir, east):
    y, n = FL[k], "%d층 베란다 " % (k + 1)
    u0, u1 = 4.0, 34.0
    if east and not mir:
        return                                        # 무너진 쪽은 베란다가 다 떨어짐
    if not east and not mir and k == 2:
        return                                        # 서쪽 동 3층 서쪽 집: 떨어져 마당에 기대 있음
    y0 = G - .4 if k == 0 else y - ST
    h.box(n + "바닥", "slab", u0, u1, y0, y, D, D + VD, mir)
    h.box(n + "옆 난간", "rail", u0, u0 + .6, y, y + PH, D, D + VD, mir)
    h.box(n + "옆 난간", "rail", u1 - .6, u1, y, y + PH, D, D + VD, mir)
    if k == 0:                                        # 마당으로 내려가는 계단
        h.box(n + "앞 난간", "rail", u0 + .6, 9, y, y + PH, D + VD - .6, D + VD, mir)
        h.box(n + "앞 난간", "rail", 16, u1 - .6, y, y + PH, D + VD - .6, D + VD, mir)
        for i in range(1, 4):
            h.box(n + "계단", "step", 9, 16, G - .2, y - .5 * i, D + VD + 1.4 * (i - 1), D + VD + 1.4 * i, mir)
    else:
        h.box(n + "앞 난간", "rail", u0 + .6, u1 - .6, y, y + PH, D + VD - .6, D + VD, mir)


def collapse(h):
    """동쪽 동 남서 모서리 잔해"""
    u0, u1, v0, v1 = RAMP
    rb(h.nm + " 잔해 비탈", "w:rubble", h.x + (u0 + u1) / 2, (G + FL[1]) / 2, h.z + (v0 + v1) / 2, v1 - v0, FL[1] - G, u1 - u0, 0, 90, 0)
    # 옥상에서 꺾여 늘어진 판: 윗 모서리 (u 27, 옥상 밑면)
    L, a = 13.0, math.radians(58)
    rb(h.nm + " 늘어진 옥상 판", "slab", h.x + 26.6 - L / 2 * math.cos(a), R - .6 - L / 2 * math.sin(a), h.z + 42, L, .9, 18, 0, 0, math.degrees(a))
    # 마당에 떨어진 판과 벽돌 더미
    rb(h.nm + " 떨어진 판", "slab", h.x - 6, G + 3.0, h.z + 60.5, 15, 1, 10, 0, 14, 22)
    b(h.nm + " 벽돌 더미", "rubble", h.x + 4, h.x + 18, G - .2, G + 2.4, h.z + 57, h.z + 63)


def playground():
    x0, x1, z0, z1 = PIT
    b("모래밭", "sand", x0, x1, G - .4, G + .15, z0, z1)
    for (a, c, p, q) in ((x0 - .8, x1 + .8, z0 - .8, z0), (x0 - .8, x1 + .8, z1, z1 + .8), (x0 - .8, x0, z0, z1), (x1, x1 + .8, z0, z1)):
        b("모래밭 테두리", "slab", a, c, G - .4, G + .7, p, q)
    g = G + .15
    # 조합 놀이대: 단 2개 + 다리 + 계단 + 미끄럼틀 (가운데 x −186, z −2013)
    for (x, hh) in ((-198.0, 5.6), (-180.0, 7.0)):
        for dx in (-3.8, 3.3):
            for dz in (-3.8, 3.3):
                b("놀이대 기둥", "play1", x + dx, x + dx + .5, g, g + hh + 8.5, -2011 + dz, -2011 + dz + .5)
        b("놀이대 단", "play2", x - 3.2, x + 3.2, g + hh - .5, g + hh, -2014.2, -2007.8)
        rb("놀이대 지붕", "play3", x, g + hh + 9.0, -2011, 9.5, .6, 9.5, 8 if x < -190 else 0, 0, 0)
    a = math.atan2(1.4, 11.6)
    rb("놀이대 다리", "play2", -189.0, g + 6.05, -2011, 11.2 / math.cos(a), .5, 5, 0, 0, math.degrees(a))
    for i in range(1, 7):
        b("놀이대 계단", "play2", -201.2 - 0 + .7, -195.5, g, g + .8 * i, -2007.8 + 1.1 * (6 - i), -2007.8 + 1.1 * (7 - i))
    S, a = 13.5, math.radians(30)
    for (dx, w, up) in ((0, 3.6, 0), (-2.1, .5, .6), (2.1, .5, .6)):
        rb("미끄럼틀", "play3", -180 + dx, g + 6.9 - S / 2 * math.sin(a) - .25 + up, -2014.4 - S / 2 * math.cos(a), w, .5 + up, S, -math.degrees(a), 0, 0)
    # 그네 (한쪽 줄 끊김)
    for x in (-203.0, -187.0):
        for s in (-1, 1):
            rb("그네 다리", "play1", x, g + 4.9, -2034 + s * 2.2, .6, 10.2, .6, -s * 24, 0, 0)
    b("그네 가로대", "play1", -203.6, -186.4, g + 9.5, g + 10.1, -2034.3, -2033.7)
    b("그네 자리", "play3", -200.2, -196.8, g + 1.8, g + 2.1, -2034.7, -2033.3)
    # 시소 · 정글짐 · 철봉
    b("시소 받침", "play1", -175.4, -174.6, g, g + 2.0, -2037, -2035)
    rb("시소 판", "play2", -175, g + 2.45, -2036, 14, .4, 1.6, 0, 0, 15)
    for i in range(3):
        for j in range(3):
            b("정글짐 기둥", "play1", -176 + 3.6 * i, -175.6 + 3.6 * i, g, g + 8, -2027 + 3.6 * j, -2026.6 + 3.6 * j)
    for y in (2.6, 5.2, 8.0):
        b("정글짐 가로대", "play1", -176, -168.4, g + y, g + y + .3, -2027, -2026.6) if y == 8.0 else None
        b("정글짐 가로대", "play1", -176, -168.4, g + y, g + y + .3, -2019.8, -2019.4) if y == 8.0 else None
    # 남쪽: 정자 + 긴 의자
    cx, cz = -192.0, -1968.0
    b("정자 마루", "furn", cx - 8, cx + 8, G - .2, G + 1.8, cz - 7, cz + 7)
    b("정자 디딤돌", "step", cx - 3, cx + 3, G - .2, G + .9, cz + 7, cz + 9)
    b("정자 디딤돌", "step", cx - 3, cx + 3, G - .2, G + .9, cz - 9, cz - 7)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b("정자 기둥", "furn", cx + sx * 7 - .5, cx + sx * 7 + .5, G + 1.8, G + 11, cz + sz * 6 - .5, cz + sz * 6 + .5)
    b("정자 지붕", "roof", cx - 10, cx + 10, G + 11, G + 12, cz - 9, cz + 9)
    rb("정자 지붕 위", "roof", cx, G + 13, cz, 12, 2, 10)
    for x in (-209.0,):
        b("긴 의자", "furn", x - 1, x + 1, PAVE, PAVE + 1.8, -2030, -2022)
        b("긴 의자", "furn", x - 1, x + 1, PAVE, PAVE + 1.8, -2016, -2008)


def yard():
    x0, x1, zn, zs = YARD
    eb, wb = EAST, WEST
    holed("마당 포장", "pave", x0 + 1, x1 - 1, G - .4, PAVE, zn + 1, -1998.0,
          [(wb[0], wb[0] + W, wb[1], wb[1] + D), (eb[0], eb[0] + W, eb[1], eb[1] + D), (PIT[0] - .8, PIT[1] + .8, PIT[2] - .8, PIT[3] + .8)])
    top = G + 6
    segs = [(x0, BREACH[0], top), (BREACH[1], -216.0, top), (-216.0, GATE[0] - 2, top), (GATE[1] + 2, -120.0, top), (-120.0, -104.0, G + 3.2), (-104.0, x1, top)]
    for (a, c, t) in segs:
        b("담 북쪽", "brick", a, c, G - .4, t, zn, zn + 1)
    for x in GATE:
        s = -1 if x == GATE[0] else 1
        b("대문 기둥", "slab", min(x, x + 2 * s), max(x, x + 2 * s), G - .4, G + 9, zn - .5, zn + 1)
    for (a, c, t) in ((zn + 1, -2012.0, top), (-2012.0, -2000.0, G + 2.6), (-2000.0, -1962.0, top)):
        b("담 서쪽", "brick", x0, x0 + 1, G - .4, t, a, c)
    for (a, c, t) in ((zn + 1, -2004.0, top), (-1988.0, -1962.0, top)):      # 틈 = 전망대 쪽 샛길
        b("담 동쪽", "brick", x1 - 1, x1, G - .4, t, a, c)
    b("담 무너진 벽돌", "rubble", BREACH[0] + 1, BREACH[1] - 1, G - .2, G + .9, zn - 2, zn + 1)
    b("담 무너진 벽돌", "rubble", BREACH[0] + 2, BREACH[1] - 2, PAVE, G + .8, zn + 1, zn + 4)
    # 절벽 쪽 난간 (한 칸 떨어짐)
    for (a, c) in ((x0, -232.0), (-222.0, -78.0)):
        b("절벽 난간", "rail", a, c, G - .4, G + .6, zs - .5, zs)
        b("절벽 난간 살", "rail", a, c, G + .6, G + 4.0, zs - .4, zs - .1)
    # 마당 물건
    b("분리수거장", "furn", -291.5, -289.0 + 13, PAVE, PAVE + 5.5, -2056.5, -2051.0)
    b("자전거 거치대", "steel", -134.0, -120.0, PAVE, PAVE + 5, -2054.5, -2050.5)
    b("가스통 벽장", "furn", -232.0, -224.0, PAVE, PAVE + 6, -2038.6, -2036.1)


def build():
    B.clear()
    building("서쪽 동", WEST, False)
    e = building("동쪽 동", EAST, True)
    collapse(e)
    # 서쪽 동 3층에서 떨어진 베란다 (마당에 비스듬히)
    rb("서쪽 동 떨어진 베란다", "slab", WEST[0] + 26, G + 2.1, WEST[1] + D + VD + 9, 22, 1, 6, 12, 9, 8)
    playground()
    yard()
    return B


def check():
    """돌리지 않은 상자끼리 파고든 곳 (0.05 넘게)"""
    Q = [r for r in B if abs(r[8]) + abs(r[9]) + abs(r[10]) < .01 and not r[1].startswith("w:")]
    e = {}
    for i, p in enumerate(Q):
        for q in Q[i + 1:]:
            d = min((p[5 + k] + q[5 + k]) / 2 - abs(p[2 + k] - q[2 + k]) for k in range(3))
            if d > .05:
                k = p[0] + " ↔ " + q[0]
                e[k] = max(e.get(k, 0), d)
    return e


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build()
    rows = ["{%s}" % ",".join([json.dumps(r[0], ensure_ascii=False), json.dumps(r[1])] + [("%.3f" % v).rstrip("0").rstrip(".") for v in r[2:]]) for r in B]
    src = open(os.path.join(root, "scripts", "town2_villa.lua"), encoding="utf-8").read().replace("--@DATA@", ",\n".join(rows))
    open(os.path.join(root, "exports", "town2_villa.lua"), "w", encoding="utf-8").write(src)
    e = check()
    bad = [r for r in B if min(r[5:8]) <= 0]
    print("블록 %d (크기 0 이하 %d), 겹침 %d" % (len(B), len(bad), len(e)))
    for k, v in sorted(e.items(), key=lambda t: -t[1])[:40]:
        print(" - %s %.2f" % (k, v))


if __name__ == "__main__":
    main()
