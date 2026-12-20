# -*- coding: utf-8 -*-
"""새 마을 맵(Town2) 배치 계획 — 자료 + 겹침 검사 + SVG 평면도/단면도.
실행: python scripts/town2_layout.py  → docs/zones/images/town2_plan.svg, town2_section.svg, exports/town2_layout.json
좌표 = Roblox 월드 (x 동쪽 +, z 북쪽 −). 사각형 = (x0, x1, z_south, z_north)  (z_south > z_north).
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- 단(높이) — 땅 윗면 (기존 맵 0.5 관례) ----------
L0, L1, L2 = 0.5, 24.5, 104.5
BAND = 20  # 건물 둘레 잔해·폐차 띠 (보도와 건물 사이)

MAP = (-900, 900, -780, -2180)          # 플레이 영역
OLD_NORTH = -378                         # 기존 맵 북쪽 끝 (틈 402)

# 띠(남→북)
BANDS = [
    ("L0 시내 (y 0.5)",        -780, -1468, L0),
    ("옹벽 24",               -1468, -1500, None),
    ("L1 테라스 (y 24.5)",    -1500, -1880, L1),
    ("절벽 80",               -1880, -1940, None),
    ("L2 언덕 위 (y 104.5)",  -1940, -2180, L2),
]

# ---------- 길 (복도 = 차도 + 양쪽 보도) ----------
# (이름, 사각형, 차도폭, 보도폭, 높이)
ROADS = [
    ("큰길 동서 (z -1160)",   (-900, 800, -1112, -1208), 56, 20, L0),
    ("북쪽 길 (옹벽 밑)",     (-472, 800, -1404, -1468), 32, 16, L0),
    ("중앙 대로 남북 x 0",    (-44, 44, -780, -1468), 48, 20, L0),
    ("서쪽 길 x -440",        (-472, -408, -780, -1404), 32, 16, L0),
    ("동쪽 길 x 440",         (408, 472, -780, -1468), 32, 16, L0),
    ("L1 앞길 (z -1536)",     (-470, 800, -1504, -1568), 32, 16, L1),
    ("L2 길 (z -2080)",       (-40, 900, -2048, -2112), 32, 16, L2),
    # 동쪽 고가 L2 끝(z −1960 교대)에서 L2 길까지 땅 위 접속로. 차도 38 → 연석이 데크 방호벽 자리(±19)와 맞음.
    # z 끝을 L2 길 차도 북쪽 가장자리(−2096)까지 → T자 교차로(남쪽 보도만 잘림, 북쪽 보도 그대로)
    ("고가 접속로 (x 840)",   (805, 875, -1960, -2096), 38, 16, L2),
]
ROTUNDA = (0, -1160, 104)   # 로터리 중심 x, z, 반지름 (기존 207 지름)

# 고가도로 3개 (2026-12-09 고급화). 자료 = 진행 방향 순 역(span 이음) 목록, 높이 profile (s, 데크 윗면 y).
# axis "z": x = c 고정, s = z (남→북). axis "x": z = c 고정, s = x (동→서). 데크 폭 40, 경간 ~80.
# 갈림목은 본선 profile 을 평평하게(①: z −1140..−1180 이 평평 구간 안, ②: −1504..−1568 평평 층계참).
HY_A = 68.5  # 동쪽 고가 층계참 높이 (= L1 고가 높이, L1 땅 위 44)
HIGHWAYS = [
    dict(name="동쪽 고가", axis="z", c=840, w=40,
         profile=[(-780, 40.5), (-1204, 40.5), (-1492, HY_A), (-1580, HY_A), (-1960, 104.65)],
         stations=[-905, -920, -1000, -1080, -1140, -1200, -1280, -1360, -1440, -1504, -1568,
                   -1648, -1728, -1808, -1880, -1960],
         nopier=[-905, -1960],  # −1960 = L2 교대 (북쪽은 땅 위 접속로 "고가 접속로")
         grade_end=True,        # 끝 칸 방호벽·분리대 낮춰 마무리
         junctions=[(-1116, -1204), (-1492, -1580)],  # 서쪽(왼쪽) 방호벽 열림 = 갈래 폭 40 + 양쪽 곡선 FLARE_R
         broken=[(-905, 1)],            # 끊긴 면 (s, 바깥 방향 부호)
         fallen=[((840, 40.3, -904), (843, 7, -830))],  # 남쪽 무너진 칸 (윗끝, 아랫끝) — 올라가는 비탈 (윗끝 단차 0.2)
         gantry=-1040, sign=("언덕 위 ↑", "도심 ←")),
    dict(name="큰길 고가", axis="x", c=-1160, w=40,
         profile=[(820, 40.5), (228, 40.5)],
         stations=[820, 796, 760, 680, 600, 488, 392, 312, 240, 228],  # 488·392: 동쪽 길 교차로·횡단보도 피함
         nopier=[820, 796, 228], junctions=[], broken=[(228, -1)],
         open=[(820, 796)],             # 갈림목 곡선 구간: 양쪽 방호벽 없음 (곡선 방호벽이 대신)
         fallen=[((226, 36, -1160), (150, 7, -1166))],  # 로터리 쪽 도로로 떨어진 칸 (로터리 r124 밖)
         gantry=700, sign=("로터리 ←", "고가 끝 — 통행 불가")),
    dict(name="L1 고가", axis="x", c=-1536, w=40,
         profile=[(820, HY_A), (-446, HY_A)],
         stations=[820, 796, 760, 680, 600, 520, 440, 360, 280, 200, 120, 56, -56, -136, -216, -296, -376, -440, -446],
         nopier=[820, 796, -446], junctions=[], open=[(820, 796)],
         gaps=[(56, -56)],              # 대계단 위 칸: 가운데가 부러져 V 자로 내려앉음 (두 조각이 양쪽 교각에 걸리고 가운데 x −15..15 열림)
         gap_v=True,
         broken=[(-446, -1)],
         fallen=[],                      # 내려앉은 칸은 blockout 에서 힌지로 계산
         gantry=640, sign=("시청 · 병원 ←", "버스 차고지")),
]
MEDIANS = [  # 고가 밑 길 가운데 분리대 (x0, x1, z중심, 폭, 높이단) — 교차로·횡단보도·중앙 축 비움
    (236, 396, -1160, 6, L0), (484, 800, -1160, 6, L0),
    (-446, -50, -1536, 6, L1), (50, 800, -1536, 6, L1),
]

def hy_y(h, s):
    pr = h["profile"]
    for (sa, ya), (sb, yb) in zip(pr, pr[1:]):
        if min(sa, sb) <= s <= max(sa, sb):
            return ya + (yb - ya) * (s - sa) / (sb - sa)
    return pr[-1][1]

def hy_pt(h, s, y=None):
    y = hy_y(h, s) if y is None else y
    return (h["c"], y, s) if h["axis"] == "z" else (s, y, h["c"])

def hy_piers(h):
    return [s for s in h["stations"] if s not in h["nopier"]]

def hy_rect(h, s0, s1, pad=0):  # 데크 평면 사각형 (x0, x1, z_south, z_north)
    a, b = min(s0, s1), max(s0, s1)
    hw = h["w"] / 2 + pad
    if h["axis"] == "z": return (h["c"] - hw, h["c"] + hw, b, a)
    return (a, b, h["c"] + hw, h["c"] - hw)

PIER_R = 3  # 교각 기둥 반지름(검사용, 여유 포함)
HIGHWAY = HIGHWAYS[0]  # 예전 이름 (단면도)
FLARE_R = 24  # 갈림목 모서리 곡선 반지름 (평면 T 자 대신 벌어진 합류부)

def flares():  # 동쪽 고가 갈림목마다 곡선 판 2개: (사각형 x0,x1,zmin,zmax, 원 중심 cx,cz, 데크 높이, 남/북 부호)
    m = HIGHWAYS[0]; xe = m["c"] - m["w"] / 2; out = []
    for ja, jb in m["junctions"]:
        zc = (ja + jb) / 2; y = hy_y(m, zc)
        out.append(((xe - FLARE_R, xe, zc + 20, zc + 20 + FLARE_R), (xe - FLARE_R, zc + 20 + FLARE_R), y, 1))
        out.append(((xe - FLARE_R, xe, zc - 20 - FLARE_R, zc - 20), (xe - FLARE_R, zc - 20 - FLARE_R), y, -1))
    return out

# 단 오르내림
LINKS = [
    ("중앙 대계단 L0→L1", (-44, 44, -1468, -1532), "24 오름, 폭 88, 중간 참 2"),
    ("동쪽 도로 램프 L0→L1", (472, 800, -1468, -1500), "옹벽 자리(북쪽 길 바깥)에서 x 472→760 동안 8.3% 로 24 오름, 760..800 참 → L1 앞길"),
    ("서쪽 비탈 (PG 묶음 그대로)", (-880, -472, -1390, -1500), "기존 맵 비탈 그대로 (110 동안 24)"),
    ("절벽 지그재그 계단 L1→L2", (-68, 68, -1880, -1940), "80 오름, 절벽면 파서 3번 꺾음"),
    ("서쪽 언덕길 L1→L2", (-880, -700, -1700, -1960), "풀 언덕 비탈 27%, 구불구불한 길"),
    ("고가도로 L0→L2", (800, 880, -1204, -1960), "9.7%·9.5% 로 64 오름 (z −1492..−1580 층계참), L1 위 40 이상 기둥"),
]

# ---------- 건물 (footprint = 실제 크기, 띠 BAND 는 그림에서 둘레로) ----------
# (이름, 상태, 단, 중심 x, 중심 z, 폭 x, 깊이 z, 높이, 메모)
B = []
def bld(name, state, lv, cx, cz, w, d, h, memo=""):
    B.append(dict(name=name, state=state, level=lv, cx=cx, cz=cz, w=w, d=d, h=h, memo=memo))

# L0 남서 안쪽 블록 x -408..-44, z -800..-1112
bld("백화점 DeptStore", "있음", "L0", -320, -900, 131, 170, 105)
bld("HT 탑", "있음", "L0", -146, -1010, 153, 86, 147, "가장 높음, 대로 옆")
# L0 남동 안쪽 x 44..408
bld("PS 건물", "있음", "L0", 160, -915, 175, 118, 79)
bld("검문소 Checkpoint", "있음", "L0", 0, -870, 96, 132, 12, "남쪽 입구(기존 맵 쪽)를 막는 바리케이드, 대로 위")
bld("구호 캠프 Camp", "있음", "L0", 300, -1040, 24, 90, 14)
# L0 남서 바깥 x -880..-472
bld("경찰서", "기획", "L0", -680, -870, 220, 60, 36)
bld("작은 상가 줄 ShopStrip", "있음", "L0", -680, -1054, 304, 68, 19)
# L0 남동 바깥 x 472..800
bld("대형 마트 Mart", "있음", "L0", 636, -1009.5, 238, 155, 30, "주차장과 한 묶음, 둘을 180° 돌려 복제 (⑤)")
bld("마트 주차장", "있음", "L0", 636, -863, 238, 136, 3, "⑤ 복제: 돌린 묶음 남쪽 끝 −795 (마트와 15 겹침은 원본 그대로라 빼고 적음)")
# L0 북서 안쪽 x -408..-44, z -1208..-1404
bld("BK 건물", "있음", "L0", -270, -1300, 195, 114, 62)
# L0 북서 바깥 = PG 묶음 (아래) + BT
bld("BT 건물", "있음", "L0", -620, -1280, 200, 79, 56, "PG 묶음 남쪽")
# L0 북동 안쪽 x 44..408
bld("상가 4채 S1~S4", "있음", "L0", 226, -1300, 262, 87, 88)
# L0 북동 바깥 x 472..800
bld("소방서", "있음", "L0", 580, -1310, 135, 127, 87)
bld("길모퉁이 카페", "있음", "L0", 730, -1310, 98, 102, 43, "고가 바로 옆 (기존처럼), ⑤ 실제 Cafe_ext 98×102")

# PG 묶음 — 기존 맵에서 그대로 옮김 (dx -864, dz -1210)
DX, DZ = -864, -1210
def moved(name, x0, x1, z0, z1, h, memo=""):
    cx, cz = (x0 + x1) / 2 + DX, (z0 + z1) / 2 + DZ
    bld(name, "있음(묶음)", "L0~L1", cx, cz, x1 - x0, abs(z1 - z0), h, memo)
moved("PG 건물 (보스 옥상)", 101, 306, -142, -271, 83, "데크 12/24/36, 옥상 보스")
moved("버스 차고지", 94, 384, -260, -342, 31, "지붕↔PG 옥상 무너진 다리")
moved("공사 중 철골", -20, 100, -144, -271, 61, "비탈 위")
moved("언덕 모퉁이 (급수탑)", 306, 392, -144, -287, 79)

# L1 x -880..800, z -1568..-1880
bld("시청 CityHall", "있음", "L1", 230, -1670, 237, 159, 101, "대계단 동쪽, 정면 서쪽(광장)·남쪽(난간)")
bld("병원 본관", "있음", "L1", -310, -1680, 312, 164, 64, "잔해 경사로 포함 크기")
bld("사무실 빌딩", "있음", "L1", 560, -1665, 231, 145, 98)
bld("주차 빌딩", "기획", "L1", 560, -1830, 220, 60, 36)
bld("CC 건물", "있음", "L1", -770, -1660, 120, 127, 116)
bld("물류 창고", "기획", "L1", -600, -1830, 200, 60, 30, "240 → 200 으로 줄임")  # 옛 자리 — 지금 기준은 warehouse_layout.py (⑦-24)
bld("테라스 광장 (기념비)", "새로", "L1", 0, -1611, 160, 118, 0, "대계단 끝, 축을 비워 둠 — 오벨리스크 옮겨 옴. 남쪽 끝 = L1 앞길 연석(−1552), 그 앞 보도는 광장 포장으로 합침")

# L2 x -900..900, z -1940..-2180
bld("전망대", "새로", "L2", 0, -1972, 80, 44, 6, "절벽 계단 위(−1940) 앞마당 10 북쪽, 축 정면 (빌라 띠와 안 겹치게 폭 80)")
bld("묘지 + 성당 + 추모 쉼터", "있음(묶음)", "L2", -420, -2050, 174, 180, 62, "언덕 위 묘지 (⑤ 원래 비탈대로 지형 +23 까지 올림)")
bld("빌라 2동 + 놀이터", "기획", "L2", -170, -2000, 220, 60, 30)  # 옛 자리 — 지금 기준은 villa_layout.py (⑦-25)
bld("무선 중계 철탑", "기획", "L2", 520, -1990, 120, 50, 60)


def rect(b, pad=0):
    return (b["cx"] - b["w"] / 2 - pad, b["cx"] + b["w"] / 2 + pad,
            b["cz"] + b["d"] / 2 + pad, b["cz"] - b["d"] / 2 - pad)

def hit(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[3] < b[2] and b[3] < a[2]

def check():
    errs = []
    flat = [x for x in B if x["state"] != "있음(묶음)" or True]
    # 건물 띠끼리
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            a, b = B[i], B[j]
            if {a["name"], b["name"]} == {"대형 마트 Mart", "마트 주차장"}:
                if hit(rect(a), rect(b)): errs.append(f"겹침: {a['name']} / {b['name']}")
                continue
            if a["state"] == "있음(묶음)" and b["state"] == "있음(묶음)" and a["level"] == b["level"]:
                if hit(rect(a), rect(b)): pass  # 묶음 안은 원래 붙어 있음
                continue
            if hit(rect(a, BAND / 2), rect(b, BAND / 2)):
                errs.append(f"띠 겹침: {a['name']} / {b['name']}")
    # 건물 ↔ 길 (띠 포함)
    for b in B:
        if b["name"].startswith(("검문소", "테라스 광장", "전망대")): continue
        for r in ROADS:
            if hit(rect(b, BAND) if b["state"] != "있음(묶음)" else rect(b), r[1]):
                errs.append(f"길에 걸림: {b['name']} / {r[0]}")
        for h in HIGHWAYS:
            if hit(rect(b), hy_rect(h, h["stations"][0], h["stations"][-1])): errs.append(f"고가에 걸림: {b['name']} / {h['name']}")
        x0, x1, zs, zn = rect(b)
        if x0 < MAP[0] or x1 > MAP[1] or zs > MAP[2] or zn < MAP[3]:
            errs.append(f"맵 밖: {b['name']}")
    errs += check_piers()
    return errs


def cars():  # 길마다 (이름, 가로인가, 차도 사각형, 높이)
    out = []
    for n, r, rw, sw, lv in ROADS:
        x0, x1, zs, zn = r
        if (x1 - x0) > (zs - zn):
            c = (zs + zn) / 2; out.append((n, True, (x0, x1, c + rw / 2, c - rw / 2), lv, r))
        else:
            c = (x0 + x1) / 2; out.append((n, False, (c - rw / 2, c + rw / 2, zs, zn), lv, r))
    return out

def crosswalks():  # blockout 과 같은 규칙: 교차로 팔 바깥 8 폭 + 로터리 입구 (사각형, 이름)
    cx, cz, rr = ROTUNDA
    RW = rr + 20
    rot = (cx - RW - 10, cx + RW + 10, cz + RW + 10, cz - RW - 10)
    out, inter = [], []
    C = cars()
    for na, ha, ca, la, ra in C:
        for nb, hb, cb, lb, rb in C:
            if not (ha and not hb and la == lb): continue
            it = (max(ra[0], rb[0]), min(ra[1], rb[1]), min(ra[2], rb[2]), max(ra[3], rb[3]))  # 복도 겹침
            if it[0] >= it[1] or it[3] >= it[2]: continue
            if rot[0] <= it[0] and it[1] <= rot[1] and rot[3] <= it[3] and it[2] <= rot[2]: continue
            inter.append((it, f"교차로 {na}/{nb}"))
            for x0 in (it[0] - 9, it[1] + 1): out.append(((x0, x0 + 8, ca[2] - 1, ca[3] + 1), f"횡단보도 {na}"))
            for z0 in (it[3] - 9, it[2] + 1): out.append(((cb[0] + 1, cb[1] - 1, z0 + 8, z0), f"횡단보도 {nb}"))
    for n, hz, c, lv, _ in C:
        if lv != L0 or not hit(c, rot): continue
        for sg in (1, -1):
            if hz: x0 = cx + sg * 106; out.append(((min(x0, x0 + sg * 8), max(x0, x0 + sg * 8), c[2], c[3]), "로터리 횡단보도"))
            else: z0 = cz + sg * 106; out.append(((c[0], c[1], max(z0, z0 + sg * 8), min(z0, z0 + sg * 8)), "로터리 횡단보도"))
    return out, inter

def check_piers():
    errs = []
    cw, inter = crosswalks()
    cx, cz, rr = ROTUNDA
    for h in HIGHWAYS:
        for s in hy_piers(h):
            x, _, z = hy_pt(h, s)
            pr = (x - PIER_R, x + PIER_R, z + PIER_R, z - PIER_R)
            tag = f"{h['name']} 교각 s={s}"
            for r, n in cw:
                if hit(pr, r): errs.append(f"{tag} / {n}")
            for r, n in inter:
                if hit(pr, (r[0] - 10, r[1] + 10, r[2] + 10, r[3] - 10)): errs.append(f"{tag} / {n}")
            for b in B:
                band = 0 if b["state"] == "있음(묶음)" or b["name"].startswith(("검문소", "테라스 광장", "전망대", "마트 주차장")) else BAND
                if hit(pr, rect(b, band)): errs.append(f"{tag} / 건물 {b['name']}")
            for n, r, memo in LINKS:
                if n.startswith("고가도로"): continue
                if hit(pr, r): errs.append(f"{tag} / {n}")
            if (x - cx) ** 2 + (z - cz) ** 2 < (rr + 20 + PIER_R) ** 2: errs.append(f"{tag} / 로터리")
            # 길 위 교각은 분리대 안에
            for n, hz, c, lv, _ in cars():
                if hit(pr, c) and not any(m[0] <= x - PIER_R and x + PIER_R <= m[1] and abs(z - m[2]) + PIER_R - 0.6 <= m[3] / 2 for m in MEDIANS):
                    errs.append(f"{tag} / 차도 {n} (분리대 밖)")
    for x0, x1, zc, w, lv in MEDIANS:
        for r, n in cw + inter:
            if hit((x0, x1, zc + w / 2, zc - w / 2), r): errs.append(f"분리대 x{x0}..{x1} / {n}")
    return errs


def wreck_slots():
    """⑦ 폐차·큰 잔해 자리 (길 꾸밈이 비워 둠). (x0, x1, z_south, z_north, 높이, 이름). 데크는 2D 사각형."""
    cw, inter = crosswalks()
    cx, cz, rr = ROTUNDA
    avoid = [r for r, _ in cw] + [(r[0] - 12, r[1] + 12, r[2] + 12, r[3] - 12) for r, _ in inter]
    avoid += [l[1] for l in LINKS if not l[0].startswith("고가도로")]
    out = []
    for n, hz, c, lv, _ in cars():
        rw = (c[2] - c[3]) if hz else (c[1] - c[0])
        nl = 2 if rw >= 48 else 1
        lanes = [sg * (k + 0.5) * rw / 2 / nl for sg in (1, -1) for k in range(nl)]
        a0, a1 = (c[0], c[1]) if hz else (c[3], c[2])
        k, t = 0, a0 + 70
        while t + 28 < a1 - 20:
            o = lanes[k % len(lanes)] + ((c[2] + c[3]) / 2 if hz else (c[0] + c[1]) / 2)
            r = (t, t + 28, o + 7, o - 7) if hz else (o - 7, o + 7, t + 28, t)
            mx, mz = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
            if not any(hit(r, a) for a in avoid) and (mx - cx) ** 2 + (mz - cz) ** 2 > (rr + 30) ** 2:
                out.append((*r, lv, n.split(" (")[0])); k += 1
            t += 230
    for h in HIGHWAYS:
        st = h["stations"]; sg = 1 if st[1] > st[0] else -1
        k, s = 0, st[0] + sg * 120
        while min(st) + 30 < s < max(st) - 30:
            if not any(min(g) - 20 < s < max(g) + 20 for g in h.get("gaps", []))                and not any(min(j) - 10 < s < max(j) + 10 for j in h["junctions"]) and abs(s - h["gantry"]) > 20:
                u = (13.5 if k % 2 == 0 else -5.5)
                x, y, z = hy_pt(h, s)
                r = (x + u - 6, x + u + 6, s + 14, s - 14) if h["axis"] == "z" else (s - 14, s + 14, z + u + 6, z + u - 6)
                out.append((*r, round(y, 1), h["name"])); k += 1
            s += sg * 290
    return out


# ---------- SVG ----------
S = 0.5  # 1 스터드 = 0.5 px
def X(x): return (x - MAP[0] + 60) * S
def Z(z): return (MAP[2] - z + 60) * S

LV_COL = {L0: "#d9d4c7", L1: "#c2c9b0", L2: "#a9b79a"}
ST_COL = {"있음": "#5b6f8c", "있음(묶음)": "#7a5b8c", "기획": "#c08a3e", "새로": "#3e8c6a"}

def plan_svg():
    W = (MAP[1] - MAP[0] + 120) * S
    H = (MAP[2] - MAP[3] + 120) * S
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" font-family="sans-serif">',
         f'<rect width="100%" height="100%" fill="#f4f1ea"/>']
    for name, zs, zn, lv in BANDS:
        col = LV_COL.get(lv, "#8a8070")
        o.append(f'<rect x="{X(MAP[0]):.1f}" y="{Z(zs):.1f}" width="{(MAP[1]-MAP[0])*S:.1f}" height="{(zs-zn)*S:.1f}" fill="{col}"/>')
        o.append(f'<text x="{X(MAP[0])+4:.1f}" y="{Z(zs)+12:.1f}" font-size="11" fill="#333">{name}</text>')
    for name, r, rw, sw, lv in ROADS:
        o.append(f'<rect x="{X(r[0]):.1f}" y="{Z(r[2]):.1f}" width="{(r[1]-r[0])*S:.1f}" height="{(r[2]-r[3])*S:.1f}" fill="#9b9a96"/>')
    cx, cz, rr = ROTUNDA
    o.append(f'<circle cx="{X(cx):.1f}" cy="{Z(cz):.1f}" r="{rr*S:.1f}" fill="#9b9a96"/><circle cx="{X(cx):.1f}" cy="{Z(cz):.1f}" r="{30*S:.1f}" fill="#7d9a6a"/>')
    for name, r, memo in LINKS:
        o.append(f'<rect x="{X(r[0]):.1f}" y="{Z(r[2]):.1f}" width="{(r[1]-r[0])*S:.1f}" height="{(r[2]-r[3])*S:.1f}" fill="none" stroke="#b5452b" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for h in HIGHWAYS:
        st = h["stations"]
        segs = list(zip(st, st[1:]))
        for s0, s1 in segs:
            col = "#b5452b" if (s0, s1) in h.get("gaps", []) else "#55534f"
            x0, x1, zs, zn = hy_rect(h, s0, s1)
            o.append(f'<rect x="{X(x0):.1f}" y="{Z(zs):.1f}" width="{(x1-x0)*S:.1f}" height="{(zs-zn)*S:.1f}" fill="{col}" opacity="0.8"/>')
        for a, b in h["fallen"]:
            o.append(f'<line x1="{X(a[0]):.1f}" y1="{Z(a[2]):.1f}" x2="{X(b[0]):.1f}" y2="{Z(b[2]):.1f}" stroke="#b5452b" stroke-width="{h["w"]*S:.1f}" opacity="0.7"/>')
        for sp in hy_piers(h):
            x, _, z = hy_pt(h, sp)
            o.append(f'<circle cx="{X(x):.1f}" cy="{Z(z):.1f}" r="2.5" fill="#222"/>')
        mx, _, mz = hy_pt(h, (st[0] + st[-1]) / 2)
        o.append(f'<text x="{X(mx):.1f}" y="{Z(mz)-12:.1f}" font-size="10" fill="#222" text-anchor="middle">{h["name"]} y{hy_y(h, (st[0]+st[-1])/2):.0f}</text>')
    for x0, x1, zc, w, lv in MEDIANS:
        o.append(f'<rect x="{X(x0):.1f}" y="{Z(zc + w/2):.1f}" width="{(x1-x0)*S:.1f}" height="{w*S:.1f}" fill="#d8d6cf"/>')
    for x0, x1, zs, zn, y, n in wreck_slots():  # ⑦ 폐차 자리
        o.append(f'<rect x="{X(x0):.1f}" y="{Z(zs):.1f}" width="{(x1-x0)*S:.1f}" height="{(zs-zn)*S:.1f}" fill="none" stroke="#c0392b" stroke-width="1"/>')
    for b in B:
        x0, x1, zs, zn = rect(b, BAND)
        if b["state"] != "있음(묶음)":
            o.append(f'<rect x="{X(x0):.1f}" y="{Z(zs):.1f}" width="{(x1-x0)*S:.1f}" height="{(zs-zn)*S:.1f}" fill="none" stroke="#6b5a3a" stroke-width="0.8" stroke-dasharray="2 2"/>')
        x0, x1, zs, zn = rect(b)
        o.append(f'<rect x="{X(x0):.1f}" y="{Z(zs):.1f}" width="{(x1-x0)*S:.1f}" height="{(zs-zn)*S:.1f}" fill="{ST_COL[b["state"]]}" opacity="0.85"/>')
        o.append(f'<text x="{X(b["cx"]):.1f}" y="{Z(b["cz"])+3:.1f}" font-size="8.5" fill="#fff" text-anchor="middle">{b["name"].split(" (")[0]}</text>')
    o.append('</svg>')
    return "\n".join(o)

def section_svg():
    # x = 0 축을 따라 남→북 단면 (z -700..-2250), 높이 0..250
    z0, z1, hmax = -700, -2250, 250
    sx, sy = 0.5, 1.2
    W, H = (z0 - z1) * sx + 40, hmax * sy + 40
    def PX(z): return (z0 - z) * sx + 20
    def PY(y): return H - 20 - y * sy
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" font-family="sans-serif"><rect width="100%" height="100%" fill="#f4f1ea"/>']
    ground = [(-700, -6), (-780, L0), (-1468, L0), (-1500, L1), (-1880, L1), (-1940, L2), (-2180, L2), (-2250, 200)]
    pts = " ".join(f"{PX(z):.1f},{PY(y):.1f}" for z, y in ground)
    o.append(f'<polygon points="{PX(-700):.1f},{PY(-10):.1f} {pts} {PX(-2250):.1f},{PY(-10):.1f}" fill="#b9ad95"/>')
    # 고가 (x 840 단면을 겹쳐 그림)
    hp = " ".join(f"{PX(z):.1f},{PY(y):.1f}" for z, y in HIGHWAY["profile"])
    o.append(f'<polyline points="{hp}" fill="none" stroke="#55534f" stroke-width="3" stroke-dasharray="6 3"/>')
    o.append(f'<text x="{PX(-1500):.1f}" y="{PY(80):.1f}" font-size="10" fill="#55534f">고가도로 (x 840, 겹쳐 그림)</text>')
    l1 = HIGHWAYS[2]
    o.append(f'<line x1="{PX(-1516):.1f}" y1="{PY(HY_A):.1f}" x2="{PX(-1556):.1f}" y2="{PY(HY_A):.1f}" stroke="#55534f" stroke-width="5"/>')
    o.append(f'<text x="{PX(-1536):.1f}" y="{PY(HY_A)-6:.1f}" font-size="10" fill="#55534f" text-anchor="middle">L1 고가 (x 0 위 무너짐)</text>')
    for name, z, w, h, lv in [("검문소", -870, 132, 12, L0), ("로터리", -1160, 0, 0, L0), ("HT 탑(옆)", -1010, 86, 147, L0),
                               ("시청(옆)", -1670, 159, 101, L1), ("전망대", -1972, 44, 6, L2)]:
        if h:
            o.append(f'<rect x="{PX(z + w/2):.1f}" y="{PY(lv + h):.1f}" width="{w*sx:.1f}" height="{h*sy:.1f}" fill="#5b6f8c" opacity="0.5"/>')
        o.append(f'<text x="{PX(z):.1f}" y="{PY(lv + h) - 4:.1f}" font-size="10" text-anchor="middle">{name}</text>')
    eye = L2 + 5
    o.append(f'<line x1="{PX(-1950):.1f}" y1="{PY(eye):.1f}" x2="{PX(-1160):.1f}" y2="{PY(L0):.1f}" stroke="#b5452b" stroke-dasharray="3 3"/>')
    o.append(f'<text x="{PX(-1400):.1f}" y="{PY(70):.1f}" font-size="10" fill="#b5452b">전망대 → 로터리 시선</text>')
    for y in (0, 24, 104):
        o.append(f'<text x="2" y="{PY(y)+3:.1f}" font-size="9">{y}</text>')
    o.append(f'<text x="{PX(-740):.1f}" y="{PY(-2)+14:.1f}" font-size="10">← 기존 맵 (남)</text></svg>')
    return "\n".join(o)


if __name__ == "__main__":
    errs = check()
    img = os.path.join(ROOT, "docs", "zones", "images")
    os.makedirs(img, exist_ok=True)
    open(os.path.join(img, "town2_plan.svg"), "w", encoding="utf-8").write(plan_svg())
    open(os.path.join(img, "town2_section.svg"), "w", encoding="utf-8").write(section_svg())
    os.makedirs(os.path.join(ROOT, "exports"), exist_ok=True)
    json.dump(dict(levels=dict(L0=L0, L1=L1, L2=L2), band=BAND, map=MAP, bands=BANDS, roads=ROADS,
                   rotunda=ROTUNDA, highways=HIGHWAYS, medians=MEDIANS, links=LINKS, buildings=B, wreck_slots=wreck_slots()),
              open(os.path.join(ROOT, "exports", "town2_layout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"건물 {len(B)}, 폐차 자리 {len(wreck_slots())}, 문제 {len(errs)}")
    for e in errs: print(" -", e)
