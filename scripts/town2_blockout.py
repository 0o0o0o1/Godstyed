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
box("바닥", "L0 바닥", "L0", R(-900, 900, -780, -1468), BOT, L0, lab="L0 시내 y0.5")
for i, r in enumerate(sub(R(-472, 900, -1468, -1500), [STAIR])):
    box("옹벽절벽", f"옹벽24_{i}", "WALL", r, BOT, L1)
box("바닥", "서쪽 비탈 위 평지", "L1", R(-900, -472, -1468, -1500), BOT, L1)
wedge("옹벽절벽", "서쪽 비탈 (PG 묶음)", "L1", R(-900, -472, -1360, -1468), L0, L1, "N", lab="서쪽 비탈 (기존 그대로)")
for i, r in enumerate(sub(R(-900, 900, -1500, -1880), [STAIR])):
    box("바닥", f"L1 바닥_{i}", "L1", r, BOT, L1, lab="L1 테라스 y24.5" if i == 0 else None)
box("옹벽절벽", "언덕길 밑", "CLIFF", R(-900, -700, -1880, -1940), BOT, L1)
wedge("오르내림", "서쪽 언덕길 L1→L2", "HILL", R(-900, -700, -1730, -1940), L1, L2, "N", lab="서쪽 언덕길 L1→L2")
for i, r in enumerate(sub(R(-700, 900, -1880, -1940), [CSTAIR, NOTCH])):
    box("옹벽절벽", f"절벽80_{i}", "CLIFF", r, BOT, L2)
box("옹벽절벽", "고가 절벽 홈 바닥", "CLIFF", NOTCH, BOT, L1)
for i, r in enumerate(sub(R(-900, 900, -1940, -2180), [NOTCH])):
    box("바닥", f"L2 바닥_{i}", "L2", r, BOT, L2, lab="L2 언덕 위 y104.5" if i == 0 else None)

# ---------- 오르내림 ----------
wedge("오르내림", "대계단 1", "STAIR", R(-44, 44, -1468, -1488), L0, 12.5, "N", lab="중앙 대계단 L0→L1")
box("오르내림", "대계단 참 1", "STAIR", R(-44, 44, -1488, -1500), BOT, 12.5)
box("오르내림", "대계단 밑", "STAIR", R(-44, 44, -1500, -1532), BOT, 12.5)
wedge("오르내림", "대계단 2", "STAIR", R(-44, 44, -1500, -1520), 12.5, L1, "N")
box("오르내림", "대계단 참 2", "STAIR", R(-44, 44, -1520, -1532), 12.5, L1)
RAMP = R(472, 800, -1436, -1468)
wedge("오르내림", "동쪽 도로 램프 L0→L1", "STAIR", RAMP, L0, L1, "E", lab="동쪽 도로 램프 8%")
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
HOLES = [STAIR, RAMP]
for n, horiz, car, sws, corr, rw, lv in RD:
    short = n.split(" (")[0]
    others = [o[2] for o in RD if o[0] != n and o[6] == lv]
    ew_corr = [o[4] for o in RD if o[0] != n and o[6] == lv and o[1]] if not horiz else []
    ctop = lv + (0.1 if horiz else 0.15)
    for i, r in enumerate(sub(car, HOLES)):
        box("길", f"{short} 차도_{i}", "ROAD", r, lv, ctop, lab=short if i == 0 else None)
    for s in sws:
        for r in sub(s, HOLES + others + ew_corr):
            box("길", f"{short} 보도", "WALK", r, lv, lv + 0.6, cut=near_rot(r))
            # 연석: 차도에 닿는 변
            if horiz:
                if abs(r[3] - car[2]) < 0.01: cb = (r[0], r[1], car[2] - 1, car[2])
                else: cb = (r[0], r[1], car[3], car[3] + 1)
            else:
                if abs(r[1] - car[0]) < 0.01: cb = (car[0] - 1, car[0], r[2], r[3])
                else: cb = (car[1], car[1] + 1, r[2], r[3])
            box("길", f"{short} 연석", "CURB", cb, lv, lv + 0.7, cut=near_rot(cb))
    # 차선: 가운데 노란 겹선, 넓은 길은 흰 점선
    mh = HOLES + [grow(o, 10) for o in others] + [ROTSQ]
    c = (car[2] + car[3]) / 2 if horiz else (car[0] + car[1]) / 2
    lines = [("YLINE", c - 0.7, 0.5, False), ("YLINE", c + 0.7, 0.5, False)]
    if rw >= 48: lines += [("LINE", c - rw / 4, 0.6, True), ("LINE", c + rw / 4, 0.6, True)]
    lines += [("LINE", c - rw / 2 + 1.5, 0.6, False), ("LINE", c + rw / 2 - 1.5, 0.6, False)]
    for col, o, w, dashed in lines:
        lr = (car[0], car[1], o - w / 2, o + w / 2) if horiz else (o - w / 2, o + w / 2, car[2], car[3])
        for r in sub(lr, mh):
            if dashed: P.append(("D", "길표시", "차선 점선", col, 0, r[0], r[1], ctop, ctop + 0.03, r[2], r[3], "x" if horiz else "z", 10, 10))
            else: box("길표시", "차선", col, r, ctop, ctop + 0.03)
# 횡단보도: 교차로마다 팔 바깥에
for a in RD:
    for b in RD:
        if not (a[1] and not b[1] and a[6] == b[6]): continue
        ca, cb_, lv = a[4], b[4], a[6]
        it = (max(ca[0], cb_[0]), min(ca[1], cb_[1]), max(ca[2], cb_[2]), min(ca[3], cb_[3]))
        if it[0] >= it[1] or it[2] >= it[3] or inside(it, ROTSQ): continue
        for x0 in (it[0] - 9, it[1] + 1):  # 동서 길 위
            r = (x0, x0 + 8, a[2][2] + 1, a[2][3] - 1)
            if inside(r, a[2]) and not any(hit_r(r, h) for h in HOLES):
                P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], lv + 0.1, lv + 0.13, *r[2:], "z"))
        for z0 in (it[2] - 9, it[3] + 1):  # 남북 길 위
            r = (b[2][0] + 1, b[2][1] - 1, z0, z0 + 8)
            if inside(r, b[2]) and not any(hit_r(r, h) for h in HOLES):
                P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], lv + 0.15, lv + 0.18, *r[2:], "x"))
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
P.append(("Q", "길표시", "로터리 차선 점선", "LINE", 0, cx, cz, 70, 44, 5, 0.6, L0 + 0.2, L0 + 0.23))
P.append(("Q", "길표시", "로터리 안쪽 선", "LINE", 0, cx, cz, 39, 60, 3.6, 0.6, L0 + 0.2, L0 + 0.23))
for o in arms:
    car = o[2]
    for s in (1, -1):
        if o[1]:
            x0 = cx + s * 106; r = (min(x0, x0 + s * 8), max(x0, x0 + s * 8), car[2] + 1, car[3] - 1)
            P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], L0 + 0.2, L0 + 0.23, *r[2:], "z"))
        else:
            z0 = cz + s * 106; r = (car[0] + 1, car[1] - 1, min(z0, z0 + s * 8), max(z0, z0 + s * 8))
            P.append(("Z", "길표시", "횡단보도", "LINE", 0, *r[:2], L0 + 0.2, L0 + 0.23, *r[2:], "x"))

# ---------- 고가도로 ----------
HX = 840
def hy(z):
    pr = T.HIGHWAY["profile"]
    for (za, ya), (zb, yb) in zip(pr, pr[1:]):
        if zb <= z <= za: return ya + (yb - ya) * (za - z) / (za - zb)
    return pr[-1][1]
def ground(z):
    if z > -1468: return L0
    if z > -1880: return L1
    if z > -1960 and True: return L1  # 절벽 홈
    return L2
box("고가도로", "고가 평평 구간", "HWY", R(820, 860, -880, -1160), 37.5, 40.5, lab="고가도로 y40.5 (남쪽 끝 끊김)")
tilt("고가도로", "고가 오르막 8%", "HWY", (HX, 40.5, -1160), (HX, 104.5, -1960), 40, 3, lab="고가 오르막 8%")
box("고가도로", "고가 L2 도착", "HWY", R(820, 860, -1960, -2000), 101.5, 104.5)
tilt("고가도로", "끊긴 남쪽 끝 (무너진 판)", "BROKEN", (HX, 38, -878), (HX, 2, -800), 38, 3, lab="끊긴 남쪽 끝")
for dx in (-19.5, 19.5):
    box("고가도로", "고가 난간", "HWY", R(HX + dx - 0.5, HX + dx + 0.5, -880, -1160), 40.5, 43.5)
    tilt("고가도로", "고가 난간", "HWY", (HX + dx, 43.5, -1160), (HX + dx, 107.5, -1960), 1, 3)
for o, col in ((-17, "LINE"), (17, "LINE"), (-0.7, "YLINE"), (0.7, "YLINE")):
    box("길표시", "고가 차선", col, R(HX + o - 0.3, HX + o + 0.3, -882, -1160), 40.5, 40.55)
    tilt("길표시", "고가 차선", col, (HX + o, 40.55, -1160), (HX + o, 104.55, -1960), 0.6, 0.05)
    box("길표시", "고가 차선", col, R(HX + o - 0.3, HX + o + 0.3, -1960, -2000), 104.5, 104.55)
z = -900
while z > -1960:
    top = hy(z) - 3
    g = ground(z)
    if top - g > 4 and not (-1500 <= z <= -1468):
        for px in (HX - 12, HX + 12):
            box("고가도로", "고가 기둥", "PIER", R(px - 3, px + 3, z - 3, z + 3), g, top)
    z -= 80
# 큰길로 내려오는 램프 (반쯤 무너짐)
tilt("고가도로", "내리막 램프 (남은 반)", "HWY", (800, 40.5, -1148), (560, 21.3, -1148), 24, 2, lab="큰길 내리막 램프 (반쯤 무너짐)")
tilt("고가도로", "내리막 램프 (무너진 반)", "BROKEN", (552, 19, -1148), (470, 0.6, -1148), 24, 2)
for px in (760, 680, 600):
    top = 40.5 - (800 - px) * 0.08 - 2
    box("고가도로", "램프 기둥", "PIER", R(px - 2.5, px + 2.5, -1150.5, -1145.5), L0, top)

# ---------- 건물 + 잔해 띠 ----------
LV = {"L0": L0, "L1": L1, "L2": L2}
BUNDLE_BASE = {"PG 건물 (보스 옥상)": L0, "버스 차고지": 24.0, "공사 중 철골": 0.7, "언덕 모퉁이 (급수탑)": L0}
NOBAND = ("검문소", "테라스 광장", "전망대", "마트 주차장")
COL = {"있음": "EXIST", "있음(묶음)": "BUNDLE", "기획": "PLAN", "새로": "NEW"}
for b in T.B:
    base = BUNDLE_BASE.get(b["name"], LV.get(b["level"], L0))
    x0, x1, zs, zn = T.rect(b)
    h = max(b["h"], 1)
    box("건물", b["name"], COL[b["state"]], R(x0, x1, zs, zn), base, base + h, tr=0.5, lab=f'{b["name"]} ({b["state"]}, 높이 {b["h"]})')
    if b["state"] != "있음(묶음)" and not b["name"].startswith(NOBAND):
        x0, x1, zs, zn = T.rect(b, BAND)
        rb = R(x0, x1, zs, zn)
        box("잔해띠", b["name"] + " 잔해 띠", "DEBRIS", rb, base, base + 0.25, tr=0.15, cut=near_rot(rb))

# ---------- Luau 출력 ----------
def fmt(v):
    if isinstance(v, str): return '"' + v.replace('"', '\\"') + '"'
    if isinstance(v, float): return f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)

rows = ",\n".join("{" + ",".join(fmt(v) for v in p) + "}" for p in P)
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town2_blockout_builder.lua"), encoding="utf-8").read()
lua = tpl.replace("--@@DATA@@", rows)
out = os.path.join(T.ROOT, "exports", "town2_blockout.lua")
open(out, "w", encoding="utf-8").write(lua)
print(f"파트 줄 {len(P)}, {len(lua)} 글자 → {out}")
