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
]
ROTUNDA = (0, -1160, 104)   # 로터리 중심 x, z, 반지름 (기존 207 지름)

# 고가도로: 동쪽 x 800..880, 남쪽 끝 끊김 → 북쪽으로 오르며 L2 도착
HIGHWAY = {"rect": (800, 880, -780, -2000), "deck_width": 40,
           "profile": [(-780, 40.5), (-1160, 40.5), (-1960, 104.5), (-2000, 104.5)],
           "broken": (-790, -880), "offramp": "큰길(z -1160)에서 서쪽으로 내려오는 램프, 반쯤 무너짐"}

# 단 오르내림
LINKS = [
    ("중앙 대계단 L0→L1", (-44, 44, -1468, -1532), "24 오름, 폭 88, 중간 참 2"),
    ("동쪽 도로 램프 L0→L1", (472, 800, -1436, -1468), "북쪽 길이 x 472→800 동안 8% 로 24 오름"),
    ("서쪽 비탈 (PG 묶음 그대로)", (-880, -472, -1390, -1500), "기존 맵 비탈 그대로 (110 동안 24)"),
    ("절벽 지그재그 계단 L1→L2", (-68, 68, -1880, -1940), "80 오름, 절벽면 파서 3번 꺾음"),
    ("서쪽 언덕길 L1→L2", (-880, -700, -1700, -1960), "풀 언덕 비탈 27%, 구불구불한 길"),
    ("고가도로 L0→L2", (800, 880, -1160, -1960), "8% 로 64 오름, L1 위 40 이상 기둥"),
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
bld("대형 마트 Mart", "있음", "L0", 636, -1010, 238, 155, 30, "주차장과 한 묶음")
bld("마트 주차장", "있음", "L0", 636, -862, 238, 120, 3, "원래 153 → 120 으로 줄임")
# L0 북서 안쪽 x -408..-44, z -1208..-1404
bld("BK 건물", "있음", "L0", -270, -1300, 195, 114, 62)
# L0 북서 바깥 = PG 묶음 (아래) + BT
bld("BT 건물", "있음", "L0", -620, -1280, 200, 79, 56, "PG 묶음 남쪽")
# L0 북동 안쪽 x 44..408
bld("상가 4채 S1~S4", "있음", "L0", 226, -1300, 262, 87, 88)
# L0 북동 바깥 x 472..800
bld("소방서", "있음", "L0", 580, -1310, 135, 127, 87)
bld("길모퉁이 카페", "있음", "L0", 730, -1310, 120, 80, 40, "고가 바로 옆 (기존처럼)")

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
bld("물류 창고", "기획", "L1", -600, -1830, 200, 60, 30, "240 → 200 으로 줄임")
bld("테라스 광장 (기념비)", "새로", "L1", 0, -1610, 160, 120, 0, "대계단 끝, 축을 비워 둠 — 오벨리스크 옮겨 옴")

# L2 x -900..900, z -1940..-2180
bld("전망대", "새로", "L2", 0, -1925, 120, 50, 6, "절벽 끝에 걸침, 축 정면")
bld("묘지 + 성당 + 추모 쉼터", "있음(묶음)", "L2", -420, -2050, 148, 183, 62, "언덕 위 묘지")
bld("빌라 2동 + 놀이터", "기획", "L2", -170, -2000, 220, 60, 30)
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
        if hit(rect(b), HIGHWAY["rect"]): errs.append(f"고가에 걸림: {b['name']}")
        x0, x1, zs, zn = rect(b)
        if x0 < MAP[0] or x1 > MAP[1] or zs > MAP[2] or zn < MAP[3]:
            errs.append(f"맵 밖: {b['name']}")
    return errs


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
    h = HIGHWAY["rect"]
    o.append(f'<rect x="{X(h[0]):.1f}" y="{Z(h[2]):.1f}" width="{(h[1]-h[0])*S:.1f}" height="{(h[2]-h[3])*S:.1f}" fill="#55534f" opacity="0.85"/>')
    bz = HIGHWAY["broken"]
    o.append(f'<rect x="{X(h[0]):.1f}" y="{Z(bz[0]):.1f}" width="{(h[1]-h[0])*S:.1f}" height="{(bz[0]-bz[1])*S:.1f}" fill="#b5452b" opacity="0.7"/>')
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
    for name, z, w, h, lv in [("검문소", -870, 132, 12, L0), ("로터리", -1160, 0, 0, L0), ("HT 탑(옆)", -1010, 86, 147, L0),
                               ("시청(옆)", -1670, 159, 101, L1), ("전망대", -1925, 50, 6, L2)]:
        if h:
            o.append(f'<rect x="{PX(z + w/2):.1f}" y="{PY(lv + h):.1f}" width="{w*sx:.1f}" height="{h*sy:.1f}" fill="#5b6f8c" opacity="0.5"/>')
        o.append(f'<text x="{PX(z):.1f}" y="{PY(lv + h) - 4:.1f}" font-size="10" text-anchor="middle">{name}</text>')
    eye = L2 + 5
    o.append(f'<line x1="{PX(-1910):.1f}" y1="{PY(eye):.1f}" x2="{PX(-1160):.1f}" y2="{PY(L0):.1f}" stroke="#b5452b" stroke-dasharray="3 3"/>')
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
                   rotunda=ROTUNDA, highway=HIGHWAY, links=LINKS, buildings=B),
              open(os.path.join(ROOT, "exports", "town2_layout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"건물 {len(B)}, 문제 {len(errs)}")
    for e in errs: print(" -", e)
