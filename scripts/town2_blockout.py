# -*- coding: utf-8 -*-
"""Town2 회색 블록아웃 — town2_layout.py 자료로 파트 목록을 계산해 Luau 빌더를 만든다.
실행: python scripts/town2_blockout.py → exports/town2_blockout.lua (Studio execute_luau 에 그대로 붙여 실행)
만드는 것: Workspace.Town2_Blockout (다시 실행하면 지우고 새로 만듦). 좌표 규칙은 town2_layout.py 와 같음.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town2_layout as T

L0, L1, L2, BAND = T.L0, T.L1, T.L2, T.BAND
BOT = -1.5  # 땅 덩어리 바닥
P = []  # 파트 줄
BUILDINGS_CLONED = True  # 2026-12-10 ⑤: 있음·있음(묶음) 건물은 scripts/town2_buildings.lua 가 복제 → 상자 안 만듦 (잔해 띠는 그대로)
TERRAIN_FLOOR = True  # 2026-12-10 ④: 바닥 판·절벽·비탈 파트는 Roblox 지형(scripts/town2_terrain.lua)이 대신함 → 안 만듦. False 면 예전 파트 블록아웃
DECOR = False  # 아포칼립스 길 꾸밈(XA/XW/CB/FL/XR, 닳은 선, 데크 꾸밈). 2026-12-09 사용자: 지금은 빼고 나중에 → True 로 다시 켬

def R(x0, x1, za, zb):  # 정규화 사각형 (x0,x1,zmin,zmax)
    return (min(x0, x1), max(x0, x1), min(za, zb), max(za, zb))

def sub(r, holes):
    out = [r]
    for h in holes:
        nxt = []
        for a in out:
            if not (a[0] < h[1] and h[0] < a[1] and a[2] < h[3] and h[2] < a[3]):
                nxt.append(a); continue
            if a[0] < h[0]: nxt.append((a[0], h[0], a[2], a[3]))
            if h[1] < a[1]: nxt.append((h[1], a[1], a[2], a[3]))
            cx0, cx1 = max(a[0], h[0]), min(a[1], h[1])
            if a[2] < h[2]: nxt.append((cx0, cx1, a[2], h[2]))
            if h[3] < a[3]: nxt.append((cx0, cx1, h[3], a[3]))
        out = nxt
    return [a for a in out if a[1] - a[0] > 0.2 and a[3] - a[2] > 0.2]

def box(g, n, col, r, y0, y1, tr=0, lab=None, cut=False):
    row = ("B", g, n, col, tr, r[0], r[1], y0, y1, r[2], r[3], lab or "")
    if cut: row += (T.ROTUNDA[0], T.ROTUNDA[1], T.ROTUNDA[2] + 20)  # 로터리 보도 고리 바깥 원으로 자름
    P.append(row)

def hit_r(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]

def wedge(g, n, col, r, y0, y1, d, lab=None):  # d: 오르는 쪽 N/S/E/W (N = z−)
    P.append(("W", g, n, col, 0, r[0], r[1], y0, y1, r[2], r[3], d, lab or ""))

def tilt(g, n, col, a, b, w, th, lab=None):  # a,b = 윗면 가운데 선 끝점
    P.append(("T", g, n, col, 0, *a, *b, w, th, lab or ""))

def cyl(g, n, col, cx, cz, r, y0, y1, lab=None):
    P.append(("C", g, n, col, 0, cx, cz, r, y0, y1, lab or ""))

# ---------- 땅 ----------
STAIR = R(-44, 44, -1468, -1532)
CSTAIR = R(-68, 68, -1880, -1940)
NOTCH = R(800, 880, -1880, -1960)
if not TERRAIN_FLOOR: box("바닥", "L0 바닥", "L0", R(-900, 900, -780, -1468), BOT, L0, lab="L0 시내 y0.5")
RAMP = R(472, 800, -1468, -1500)   # 동쪽 도로 램프: 옹벽 자리 (북쪽 길은 전폭 그대로)
for i, r in enumerate(sub(R(-472, 900, -1468, -1500), [STAIR, RAMP])):
    box("옹벽절벽", f"옹벽24_{i}", "WALL", r, BOT, L1)
if not TERRAIN_FLOOR: box("바닥", "서쪽 비탈 위 평지", "L1", R(-900, -472, -1468, -1500), BOT, L1)
if not TERRAIN_FLOOR: wedge("옹벽절벽", "서쪽 비탈 (PG 묶음)", "L1", R(-900, -472, -1360, -1468), L0, L1, "N", lab="서쪽 비탈 (기존 그대로)")
for i, r in enumerate(sub(R(-900, 900, -1500, -1880), [STAIR])):
    if not TERRAIN_FLOOR: box("바닥", f"L1 바닥_{i}", "L1", r, BOT, L1, lab="L1 테라스 y24.5" if i == 0 else None)
if not TERRAIN_FLOOR: box("옹벽절벽", "언덕길 밑", "CLIFF", R(-900, -700, -1880, -1940), BOT, L1)
if not TERRAIN_FLOOR: wedge("오르내림", "서쪽 언덕길 L1→L2", "HILL", R(-900, -700, -1730, -1940), L1, L2, "N", lab="서쪽 언덕길 L1→L2")
for i, r in enumerate(sub(R(-700, 900, -1880, -1940), [CSTAIR, NOTCH])):
    if not TERRAIN_FLOOR: box("옹벽절벽", f"절벽80_{i}", "CLIFF", r, BOT, L2)
if not TERRAIN_FLOOR: box("옹벽절벽", "고가 절벽 홈 바닥", "CLIFF", NOTCH, BOT, L1)
for i, r in enumerate(sub(R(-900, 900, -1940, -2180), [NOTCH])):
    if not TERRAIN_FLOOR: box("바닥", f"L2 바닥_{i}", "L2", r, BOT, L2, lab="L2 언덕 위 y104.5" if i == 0 else None)

# ---------- 오르내림 ----------
wedge("오르내림", "대계단 1", "STAIR", R(-44, 44, -1468, -1488), L0, 12.5, "N", lab="중앙 대계단 L0→L1")
box("오르내림", "대계단 참 1", "STAIR", R(-44, 44, -1488, -1500), BOT, 12.5)
box("오르내림", "대계단 밑", "STAIR", R(-44, 44, -1500, -1532), BOT, 12.5)
wedge("오르내림", "대계단 2", "STAIR", R(-44, 44, -1500, -1520), 12.5, L1, "N")
box("오르내림", "대계단 참 2", "STAIR", R(-44, 44, -1520, -1532), 12.5, L1)
box("오르내림", "동쪽 램프 밑", "WALL", RAMP, BOT, L0)
wedge("오르내림", "동쪽 도로 램프 L0→L1", "STAIR", R(472, 760, -1468, -1500), L0, L1, "E", lab="동쪽 도로 램프 8.3%")
box("오르내림", "동쪽 램프 참", "STAIR", R(760, 800, -1468, -1500), BOT, L1)
RAMP_IN = R(472, 512, -1452, -1468)    # 램프 아래 입구: 북쪽 길 북쪽 보도 끊고 차도로
RAMP_OUT = R(760, 800, -1500, -1520)   # 램프 위 출구: L1 앞길 남쪽 보도 끊고 차도로
box("길", "램프 입구 차도", "ROAD", RAMP_IN, L0, L0 + 0.1)
box("길", "램프 출구 차도", "ROAD", RAMP_OUT, L1, L1 + 0.1)
# 절벽 지그재그 계단: 15 깊이 띠 4개, 20 씩
for k in range(4):
    z0 = -1880 - 15 * k
    h0, h1 = L1 + 20 * k, L1 + 20 * (k + 1)
    east = (k % 2 == 0)
    strip = (-68, 68, z0 - 15, z0)
    if k:
        box("오르내림", f"절벽계단 밑{k}", "STAIR", strip, L1, h0)
    lo_land = (-68, -56) if east else (56, 68)
    hi_land = (56, 68) if east else (-68, -56)
    box("오르내림", f"절벽계단 높은참{k}", "STAIR", (hi_land[0], hi_land[1], z0 - 15, z0), h0, h1)
    wedge("오르내림", f"절벽계단 {k}", "STAIR", (-56, 56, z0 - 15, z0), h0, h1, "E" if east else "W",
          lab="절벽 지그재그 계단 L1→L2" if k == 0 else None)

# ---------- 길 ----------
def road_parts(name, rect, rw, sw, lv):
    x0, x1, zs, zn = rect
    r = R(x0, x1, zs, zn)
    horiz = (r[1] - r[0]) > (r[3] - r[2])
    if horiz:
        c = (r[2] + r[3]) / 2
        car = (r[0], r[1], c - rw / 2, c + rw / 2)
        sws = [(r[0], r[1], r[2], c - rw / 2), (r[0], r[1], c + rw / 2, r[3])]
    else:
        c = (r[0] + r[1]) / 2
        car = (c - rw / 2, c + rw / 2, r[2], r[3])
        sws = [(r[0], c - rw / 2, r[2], r[3]), (c + rw / 2, r[1], r[2], r[3])]
    return horiz, car, sws, r, rw

RD = [(n, *road_parts(n, r, rw, sw, lv), lv) for n, r, rw, sw, lv in T.ROADS]
cx, cz, rr = T.ROTUNDA
RW = rr + 20  # 로터리 보도 고리 바깥 반지름
def near_rot(r):
    dx = max(r[0] - cx, 0, cx - r[1]); dz = max(r[2] - cz, 0, cz - r[3])
    return dx * dx + dz * dz < RW * RW
ROTSQ = R(cx - RW - 10, cx + RW + 10, cz - RW - 10, cz + RW + 10)
def grow(r, d): return (r[0] - d, r[1] + d, r[2] - d, r[3] + d)
def inside(a, b): return b[0] <= a[0] and a[1] <= b[1] and b[2] <= a[2] and a[3] <= b[3]
HOLES = [STAIR, RAMP, RAMP_IN, RAMP_OUT]
PLAZA = R(-80, 80, -1552, -1670)  # 테라스 광장: L1 앞길 북쪽 보도를 광장 포장으로 합침
LT = 0.025  # 차선·횡단보도 두께 (차도 윗면 위). 꾸밈 높이는 빌더 DK 표 (구멍 .04 / 땜질 .055 / 금 .07 / 맨홀 .09)
def seed(): return (len(P) * 7919 + 13) % 99991 if DECOR else None
CARP = {o[0]: sub(o[2], HOLES) for o in RD}   # 길 → 실제 차도 조각
CURBS = []
def curb_edges(r, lv):  # 보도 조각 r 의 변 중 어떤 차도(자기 길·다른 길)에 닿는 변 → (연석 사각형, 긴 축, 차도 쪽 부호, 그 차도 윗면)
    out = []
    for o in RD:
        if o[6] != lv: continue
        yc = lv + (0.1 if o[1] else 0.15)
        for c in CARP[o[0]]:
            a0, a1 = max(r[0], c[0]), min(r[1], c[1])
            if a1 - a0 > 0.5:
                if abs(r[3] - c[2]) < 0.01: out.append(((a0, a1, r[3] - 1, r[3]), "x", 1, yc))
                if abs(r[2] - c[3]) < 0.01: out.append(((a0, a1, r[2], r[2] + 1), "x", -1, yc))
            b0, b1 = max(r[2], c[2]), min(r[3], c[3])
            if b1 - b0 > 0.5:
                if abs(r[1] - c[0]) < 0.01: out.append(((r[1] - 1, r[1], b0, b1), "z", 1, yc))
                if abs(r[0] - c[1]) < 0.01: out.append(((r[0], r[0] + 1, b0, b1), "z", -1, yc))
    return out
for n, horiz, car, sws, corr, rw, lv in RD:
    short = n.split(" (")[0]
    others = [o[2] for o in RD if o[0] != n and o[6] == lv]
    ew_corr = [o[4] for o in RD if o[0] != n and o[6] == lv and o[1]] if not horiz else []
    ctop = lv + (0.1 if horiz else 0.15)
    for i, r in enumerate(CARP[n]):
        box("길", f"{short} 차도_{i}", "ROAD", r, lv, ctop, lab=short if i == 0 else None)
        # 아포칼립스 꾸밈: 땜질·지그재그 금·포트홀·맨홀 (빌더가 씨앗으로 펼침)
        if DECOR: P.append(("XA", "길꾸밈", f"{short} 차도 꾸밈", "ROAD", 0, *r, ctop, "x" if horiz else "z", seed(), 2 if rw >= 48 else 1, 1.0))
    for s in sws:
        for r in sub(s, HOLES + others + ew_corr + ([PLAZA] if lv == L1 else [])):
            box("길", f"{short} 보도", "WALK", r, lv, lv + 0.6, cut=near_rot(r))
            if DECOR: P.append(("XW", "길꾸밈", f"{short} 보도 꾸밈", "WALK", 0, *r, lv + 0.6, seed(), 1.0))
            # 연석: 차도에 닿는 모든 변 (교차로 모퉁이 돌아가는 연석 포함), 앞서 놓은 연석과 겹치는 곳은 뺌
            for cb0, ax, ns, yc in curb_edges(r, lv):
                for cb in sub(cb0, CURBS):
                    CURBS.append(cb)
                    if near_rot(cb): box("길", f"{short} 연석", "CURB", cb, lv, lv + 0.7, cut=True)
                    elif DECOR: P.append(("CB", "길", f"{short} 연석", "CURB", 0, *cb, lv, lv + 0.7, ax, ns, seed(), yc))
                    else: box("길", f"{short} 연석", "CURB", cb, lv, lv + 0.7)
    # 차선: 가운데 노란 겹선, 넓은 길은 흰 점선
    mh = HOLES + [grow(o, 10) for o in others] + [ROTSQ]
    c = (car[2] + car[3]) / 2 if horiz else (car[0] + car[1]) / 2
    lines = [("YLINE", c - 0.7, 0.5, False), ("YLINE", c + 0.7, 0.5, False)]
    if rw >= 48: lines += [("LINE", c - rw / 4, 0.6, True), ("LINE", c + rw / 4, 0.6, True)]
    lines += [("LINE", c - rw / 2 + 1.5, 0.6, False), ("LINE", c + rw / 2 - 1.5, 0.6, False)]
    for col, o, w, dashed in lines:
        lr = (car[0], car[1], o - w / 2, o + w / 2) if horiz else (o - w / 2, o + w / 2, car[2], car[3])
        for r in sub(lr, mh):
            if dashed: P.append(("D", "길표시", "차선 점선", col, 0, r[0], r[1], ctop, ctop + LT, r[2], r[3], "x" if horiz else "z", 10, 10, seed()))
            elif DECOR: P.append(("FL", "길표시", "차선", col, 0, r[0], r[1], ctop, ctop + LT, r[2], r[3], "x" if horiz else "z", seed()))
            else: box("길표시", "차선", col, r, ctop, ctop + LT)
# 횡단보도: 교차로마다 팔 바깥에
MASK = []
for a in RD:
    for b in RD:
        if not (a[1] and not b[1] and a[6] == b[6]): continue
        ca, cb_, lv = a[4], b[4], a[6]
        it = (max(ca[0], cb_[0]), min(ca[1], cb_[1]), max(ca[2], cb_[2]), min(ca[3], cb_[3]))
        if it[0] >= it[1] or it[2] >= it[3] or inside(it, ROTSQ): continue
        MASK.append(grow(it, 1))  # 교차로 안은 꾸밈 안 함 (동서·남북 차도 높이가 달라 겹침)
        for x0 in (it[0] - 9, it[1] + 1):  # 동서 길 위
            r = (x0, x0 + 8, a[2][2] + 1, a[2][3] - 1)
            if inside(r, a[2]) and not any(hit_r(r, h) for h in HOLES):
                P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], lv + 0.1, lv + 0.1 + LT, *r[2:], "z", seed())); MASK.append(grow(r, 1))
        for z0 in (it[2] - 9, it[3] + 1):  # 남북 길 위
            r = (b[2][0] + 1, b[2][1] - 1, z0, z0 + 8)
            if inside(r, b[2]) and not any(hit_r(r, h) for h in HOLES):
                P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], lv + 0.15, lv + 0.15 + LT, *r[2:], "x", seed())); MASK.append(grow(r, 1))
# 로터리: 도로 원판, 보도 고리(+연석), 섬, 고리 점선, 들어오는 길 횡단보도
arms = [o for o in RD if o[6] == L0 and hit_r(o[2], ROTSQ)]
opens = []
for o in arms:
    car = o[2]
    opens += [(car[0], car[1], cz - 300, cz + 300)] if not o[1] else [(cx - 300, cx + 300, car[2], car[3])]
cyl("길", "로터리", "ROAD", cx, cz, rr, L0, L0 + 0.2, lab="로터리 r104")
P.append(("R", "길", "로터리 보도 고리", "WALK", 0, cx, cz, rr + 1, RW, L0, L0 + 0.6, "", *[v for op in opens for v in op]))
P.append(("R", "길", "로터리 연석 고리", "CURB", 0, cx, cz, rr, rr + 1, L0, L0 + 0.7, "", *[v for op in opens for v in op]))
cyl("길", "로터리 섬 연석", "CURB", cx, cz, 36, L0, L0 + 1.3)
cyl("길", "로터리 섬", "GRASS", cx, cz, 34, L0, L0 + 1.5)
P.append(("Q", "길표시", "로터리 차선 점선", "LINE", 0, cx, cz, 70, 44, 5, 0.6, L0 + 0.2, L0 + 0.2 + LT, seed()))
P.append(("Q", "길표시", "로터리 안쪽 선", "LINE", 0, cx, cz, 39, 60, 3.6, 0.6, L0 + 0.2, L0 + 0.2 + LT, seed()))
# 로터리 꾸밈: 도로 고리 r37..103 + 보도 고리 r105..124 (연석 고리 안쪽 모래)
if DECOR: P.append(("XR", "길꾸밈", "로터리 꾸밈", "ROAD", 0, cx, cz, 37, rr - 1, L0 + 0.2, seed(), rr + 1, RW, L0 + 0.6))
for o in arms:
    car = o[2]
    for s in (1, -1):
        if o[1]:
            x0 = cx + s * 106; r = (min(x0, x0 + s * 8), max(x0, x0 + s * 8), car[2] + 1, car[3] - 1)
            P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], L0 + 0.2, L0 + 0.2 + LT, *r[2:], "z", seed()))
        else:
            z0 = cz + s * 106; r = (car[0] + 1, car[1] - 1, min(z0, z0 + s * 8), max(z0, z0 + s * 8))
            P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], L0 + 0.2, L0 + 0.2 + LT, *r[2:], "x", seed()))
        MASK.append(grow(r, 1))

# ---------- 고가도로 (상자형 거더, T자 교각, 분리대, 저지 방호벽, 신축이음, 가로등, 표지판 문, 무너진 칸) ----------
# 줄: G 데크 한 칸(a,b = 윗면 가운데 끝점, 깃발 J 이음 M 분리대 l/r 방호벽 없음) / P 교각 / LP 가로등 / S 표지판 문
#     RB 끊긴 면 철근 / RU 잔해 더미 / L 기울인 원기둥. 단면 수치는 빌더 G 에 있음 (윗판 40×1.5, 거더 밑폭 24, 깊이 5).
DECK = 6.5    # 데크 윗면 → 거더 밑
BEAR = 0.5    # 받침
def ground(h, s):
    if h["axis"] == "x": return L0 if h["c"] > -1468 else L1
    if s > -1468: return L0
    if s > -1960: return L1     # L1 + 절벽 홈 바닥
    return L2
def G(h, s0, s1, flags, col="HWY", a=None, b=None, lab=None):
    a = a or T.hy_pt(h, s0); b = b or T.hy_pt(h, s1)
    P.append(("G", "고가도로", h["name"] + " 데크", col, 0, *a, *b, flags, lab or "", seed()))
FALLEN_TOPS = []
for h in T.HIGHWAYS:
    st, gaps, jn = h["stations"], h.get("gaps", []), h["junctions"]
    out = lambda s: 1 if h["axis"] == "z" else -1  # noqa
    first = True
    for s0, s1 in zip(st, st[1:]):
        if (s0, s1) in gaps: continue
        cuts = sorted({s0, s1} | {v for j in jn for v in j if min(s0, s1) < v < max(s0, s1)}, reverse=(s1 < s0))
        for k, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
            fl = "M" + ("J" if k == 0 and s0 not in h["nopier"] else "")
            if any(min(j) <= min(u0, u1) and max(u0, u1) <= max(j) for j in jn): fl += "l"
            if h.get("grade_end") and u1 == st[-1]: fl += "E"  # 땅 위 접속로로 이어지는 끝: 방호벽·분리대 끝을 낮춤
            if (s0, s1) in h.get("open", []): fl += "lr"  # 갈림목 곡선 구간
            G(h, u0, u1, fl, lab=f'{h["name"]} (데크 y{T.hy_y(h, u0):.0f})' if first else None)
            first = False
    # 교각
    fx, fz = (0, -1) if h["axis"] == "z" else (-1, 0)
    for sp in T.hy_piers(h):
        x, y, z = T.hy_pt(h, sp)
        g = ground(h, sp)
        top = y - DECK - BEAR
        r = 2.5 if h["axis"] == "x" else (3 if top - g < 45 else 3.5)
        # 분리대 위 교각: 받침을 분리대 안으로 (길이 9, 분리대 끝에서 0.3 안쪽까지. 빌더 pierFooting)
        med = next((m for m in T.MEDIANS if m[0] < x < m[1] and abs(z - m[2]) < 0.5 and abs(m[4] - g) < 2), None) if h["axis"] == "x" else None
        foot = (med[4] + 0.9, round(min(4.5, x - med[0] - 0.3, med[1] - x - 0.3), 2)) if med else ()
        P.append(("P", "고가도로", h["name"] + " 교각", "PIER", 0, x, z, g, top, fx, fz, r, *foot))
    # 끊긴 면: 철근 + 밑 잔해
    for sf, sg in h["broken"]:
        x, y, z = T.hy_pt(h, sf)
        ox, oz = (0, sg) if h["axis"] == "z" else (sg, 0)
        P.append(("RB", "고가도로", h["name"] + " 끊긴 면 철근", "REBAR", 0, x, y, z, ox, oz, 16, int(abs(sf)) % 97, 40))
        gx, gz = x + ox * 10, z + oz * 10
        P.append(("RU", "고가도로", h["name"] + " 잔해", "RUBBLE", 0, gx, ground(h, sf), gz, 14, 12, 1.5, 6, int(abs(sf)) % 89 + 3))
    # 떨어진 칸
    for fa, fb in h["fallen"]:
        P.append(("G", "고가도로", h["name"] + " 떨어진 칸", "BROKEN", 0, *fa, *fb, "", h["name"] + " 무너진 칸", 0))
        P.append(("RU", "고가도로", h["name"] + " 떨어진 칸 잔해", "RUBBLE", 0, fb[0], ground(h, fb[2] if h["axis"] == "z" else fb[0]), fb[2], 16, 14, 1.5, 7, 11))
        FALLEN_TOPS.append(fa)
    # 내려앉은 칸 (gaps). gap_v: 가운데가 부러져 두 조각이 양쪽 교각에 걸리고 끝이 땅에 (V 자, 가운데 열림)
    for s0, s1 in (gaps if h.get("gap_v") else []):
        sg = 1 if s1 > s0 else -1
        half = (abs(s1 - s0) - 4) / 2 - 1
        for sh, d, tw in ((s0, sg, 3), (s1, -sg, -2)):
            ya = T.hy_y(h, sh) - 1.5
            yb = ground(h, sh) + DECK
            run = (half * half - (ya - yb) ** 2) ** 0.5
            sa = sh + d * 2
            fa, fb = T.hy_pt(h, sa, ya), T.hy_pt(h, sa + d * run, yb)
            fb = (fb[0], fb[1], fb[2] + tw) if h["axis"] == "x" else (fb[0] + tw, fb[1], fb[2])
            P.append(("G", "고가도로", h["name"] + " 내려앉은 칸", "BROKEN", 0, *fa, *fb, "M", h["name"] + " 부러져 내려앉은 칸 (가운데로 지나감)" if d == sg else "", 0))
            rx = fb[0] - d * 9 if h["axis"] == "x" else fb[0]
            rz = fb[2] if h["axis"] == "x" else fb[2] - d * 9
            P.append(("RU", "고가도로", h["name"] + " 내려앉은 칸 잔해", "RUBBLE", 0, rx, ground(h, sh), rz, 6, 7, 1, 3, 21 + tw))
    for s0, s1 in ([] if h.get("gap_v") else gaps):
        L = abs(s1 - s0) - 4
        ya = T.hy_y(h, s0) - 1.5
        yb = ground(h, s1) + DECK
        run = (L * L - (ya - yb) ** 2) ** 0.5
        sa = s0 - 2 * (1 if s1 < s0 else -1)
        sb = sa + run * (1 if s1 > s0 else -1)
        fa, fb = T.hy_pt(h, sa, ya), T.hy_pt(h, sb, yb)
        fb = (fb[0], fb[1], fb[2] + 3) if h["axis"] == "x" else fb  # 살짝 비틀림
        P.append(("G", "고가도로", h["name"] + " 내려앉은 칸", "BROKEN", 0, *fa, *fb, "M", h["name"] + " 내려앉은 칸 (밑으로 지나감)", 0))
        x, _, z = fb
        P.append(("RU", "고가도로", h["name"] + " 내려앉은 칸 잔해", "RUBBLE", 0, x - 8, ground(h, s1), z, 12, 12, 1.5, 6, 21))
        COLLAPSE = (fa, fb)
    # 가로등 40 간격, 양쪽 번갈아 (데크 위, 갈림목·끊긴 면·표지판 피함)
    lo, hi = min(st), max(st)
    avoid = [v for j in jn for v in j] + [sf for sf, _ in h["broken"]] + [h["gantry"]]
    n = 0
    sg = 1 if st[1] > st[0] else -1
    s = st[0] + sg * 20
    while lo + 10 < s < hi - 10:
        if not any(min(g) - 2 < s < max(g) + 2 for g in gaps + h.get("open", [])) and all(abs(s - v) > 8 for v in avoid)                 and not any(min(j) - 4 < s < max(j) + 4 for j in jn):
            side = 1 if n % 2 == 0 else -1
            x, y, z = T.hy_pt(h, s)
            if h["axis"] == "z": px, pz, dx, dz = x + side * 19.45, z, -side, 0
            else: px, pz, dx, dz = x, z + side * 19.45, 0, -side
            P.append(("LP", "고가도로", "가로등", "LAMP", 0, px, y + 3.5, pz, dx, dz))
        n += 1
        s += sg * 40
    x, y, z = T.hy_pt(h, h["gantry"])
    P.append(("S", "고가도로", h["name"] + " 표지판 문", "LAMP", 0, x, y, z, fx, fz, h["sign"][0], h["sign"][1]))
# 갈림목 곡선 판 (평면 T 자 대신 벌어진 합류부) + 곡선 방호벽
for (x0, x1, za, zb), (ccx, ccz, ), y, sgn in T.flares():
    r = R(x0, x1, za, zb)
    P.append(("B", "고가도로", "갈림목 곡선 판", "HWY", 0, r[0], r[1], y - 5, y, r[2], r[3], "", ccx, ccz, T.FLARE_R))
    xe = x1
    # 원 고리 중 사각형 안 1/4 만 남김 (나머지는 여는 사각형으로 뺌)
    keep_z = (r[2], ccz) if sgn > 0 else (ccz, r[3])
    opens = [(ccx - 40, ccx, ccz - 40, ccz + 40), (xe, xe + 40, ccz - 40, ccz + 40),
             (ccx - 40, xe + 40, ccz - 40, keep_z[0]), (ccx - 40, xe + 40, keep_z[1], ccz + 40)]
    P.append(("R", "고가도로", "갈림목 곡선 방호벽", "BARRIER", 0, ccx, ccz, T.FLARE_R, T.FLARE_R + 1.2, y, y + 3.5, "", *[v for o in opens for v in o]))
# 고가 밑 길 분리대
for x0, x1, zc, w, lv in T.MEDIANS:
    box("길", "분리대", "CURB", R(x0, x1, zc - w / 2, zc + w / 2), lv, lv + 0.9)

# 동쪽 고가 접속로: 보도 끝(z −1960, 밑은 절벽 홈 80 낭떠러지) 낮은 난간 + T자 정지선(북행 차로)
for n, horiz, car, sws, corr, rw, lv in RD:
    if not n.startswith("고가 접속로"): continue
    for x0, x1 in ((800, car[0]), (car[1], 880)):
        box("길", "접속로 끝 난간", "BARRIER", R(x0, x1, -1960, -1961.2), lv, lv + 1.8)
    box("길표시", "정지선", "LINE", R((car[0] + car[1]) / 2 + 1, car[1] - 1, -2052.2, -2053.6), lv + 0.15, lv + 0.15 + LT + 0.012)

# 교각 vs 실제 횡단보도 줄(Z) 검사 — 겹치면 생성 중단
bad = []
for h in T.HIGHWAYS:
    for sp in T.hy_piers(h):
        x, _, z = T.hy_pt(h, sp)
        pr = (x - 3, x + 3, z - 3, z + 3)
        for row in P:
            if row[0] == "Z" and hit_r(pr, (row[5], row[6], row[9], row[10])):
                bad.append(f"{h['name']} 교각 {sp} / 횡단보도 {row[5]:.0f},{row[9]:.0f}")
if bad:
    print("교각 겹침:", *bad, sep=chr(10) + " - "); sys.exit(1)

# ---------- 건물 + 잔해 띠 ----------
LV = {"L0": L0, "L1": L1, "L2": L2}
BUNDLE_BASE = {"PG 건물 (보스 옥상)": L0, "버스 차고지": 24.0, "공사 중 철골": 0.7, "언덕 모퉁이 (급수탑)": L0}
NOBAND = ("검문소", "테라스 광장", "전망대", "마트 주차장")
COL = {"있음": "EXIST", "있음(묶음)": "BUNDLE", "기획": "PLAN", "새로": "NEW"}
for b in T.B:
    base = BUNDLE_BASE.get(b["name"], LV.get(b["level"], L0))
    if b["name"].startswith("테라스 광장"):  # 광장 = 보도 높이 포장, L1 앞길에 바로 연석
        box("길", "테라스 광장 포장", "WALK", PLAZA, L1, L1 + 0.6, lab=f'{b["name"]} (포장, 보도와 합침)')
        for cb0, ax, ns, yc in curb_edges(PLAZA, L1):
            for cb in sub(cb0, CURBS):
                CURBS.append(cb); box("길", "광장 연석", "CURB", cb, L1, L1 + 0.7)
        continue
    x0, x1, zs, zn = T.rect(b)
    h = max(b["h"], 1)
    if not (BUILDINGS_CLONED and b["state"].startswith("있음")):
        box("건물", b["name"], COL[b["state"]], R(x0, x1, zs, zn), base, base + h, tr=0.5, lab=f'{b["name"]} ({b["state"]}, 높이 {b["h"]})')
    if b["state"] != "있음(묶음)" and not b["name"].startswith(NOBAND):
        x0, x1, zs, zn = T.rect(b, BAND)
        rb = R(x0, x1, zs, zn)
        box("잔해띠", b["name"] + " 잔해 띠", "DEBRIS", rb, base, base + 0.25, tr=0.15, cut=near_rot(rb))

# ---------- 꾸밈 빼는 곳 (맨 앞 줄): 폐차 자리(⑦) · 교차로 · 횡단보도 / 로터리 원 ----------
SLOTS = T.wreck_slots()
KROWS = [("K", "", "", "", 0, x0, x1, zn, zs) for x0, x1, zs, zn, y, nm in SLOTS] + [("K", "", "", "", 0, *m) for m in MASK]
KROWS.append(("KC", "", "", "", 0, cx, cz, rr + 1, RW))
P[:0] = KROWS
NDEC = sum(1 for p in P if p[0] in ("XA", "XW", "CB", "FL", "XR"))

# ---------- Luau 출력 ----------
def fmt(v):
    if v is None: return "nil"
    if isinstance(v, str): return '"' + v.replace('"', '\\"') + '"'
    if isinstance(v, float): return f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)

CHECK = [("동쪽 고가 z-1160", 840, -1160, 40.5), ("큰길 갈림목 x800", 800, -1160, 40.5),
         ("L1 갈림목 x800", 800, -1536, T.HY_A), ("L1 고가 x400", 400, -1536, T.HY_A),
         ("동쪽 고가 z-1700", 840, -1700, T.hy_y(T.HIGHWAYS[0], -1700)), ("큰길 고가 끝 x235", 235, -1150, 40.5),
         ("고가 끝 데크 z-1957", 832, -1957, 104.65), ("접속로 z-2000", 832, -2000, L2 + 0.15), ("접속로 T 가운데", 832, -2080, L2 + 0.15)]
chk = "{" + ",".join("{%s,%g,%g,%g}" % (fmt(n), x, z, y) for n, x, z, y in CHECK) + "}"
rows = ",\n".join("{" + ",".join(fmt(v) for v in p) + "}" for p in P)
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town2_blockout_builder.lua"), encoding="utf-8").read()
lua = tpl.replace("--@@DATA@@", rows).replace("--@@CHECK@@", chk)
out = os.path.join(T.ROOT, "exports", "town2_blockout.lua")
open(out, "w", encoding="utf-8").write(lua)
print(f"파트 줄 {len(P)} (빼는 곳 {len(KROWS)}, 꾸밈 줄 {NDEC}, 폐차 자리 {len(SLOTS)}), {len(lua)} 글자 → {out}")
