# 주차 빌딩 (Town2 L1 테라스 북동, 사무실 빌딩 북쪽) 수치 한 곳 모음 (2026-12-18, docs/zones/Town_이어서할일.md ⑦-19)
#   python scripts/parking_layout.py  → exports/town2_parking.lua (Studio 상자 모형 = 나중에 투명 충돌) + 자리 검사
#   Blender 빌드(나중 scripts/parking_build.py)도 이 파일의 blocks()/표를 그대로 씀 → 메시와 충돌이 어긋나지 않음.
# 좌표는 전부 월드 (x 동쪽+, y 위, z 남쪽+). 남쪽 = 사무실 빌딩(북쪽 면 z −1737.5), 북쪽 = 절벽(−1880), 동쪽 = 들어오는 샛길·고가(x 840).
# 사용자 결정: 주차 빌딩 먼저, 주변에 맞춰 크게 (220×104), 지상+4층+옥상 (층 높이 12), 동쪽 끝 직선 경사로, 서쪽 한 칸 무너짐 + 폐차.
import math, os, json

G = 24.5                                  # L1 땅
FH, TH = 12.0, 1.0                        # 층 높이, 슬래브 두께
Y = [G + 0.5 + FH * k for k in range(6)]  # 바닥 윗면: 지상 25.0 · 2층 37 · 3층 49 · 4층 61 · 5층 73 · 옥상 85
X0, X1, Z0, Z1 = 448.0, 668.0, -1766.0, -1870.0   # 바깥 (Z0 = 남쪽 면, Z1 = 북쪽 면)
T = 1.0                                   # 난간벽·벽 두께
PARA = 3.4                                # 층마다 바깥 난간벽 높이
# 경사로 칸 (동쪽 끝): 가르는 벽 x LW0..LW1, 차로 LW1..X1−T. 층마다 남쪽 RS(낮음) → 북쪽 RN(높음) 으로 12 오름
LW0, LW1 = 643.0, 644.0
RS, RN = -1788.0, -1848.0
RA = math.atan2(FH, RS - RN)              # 11.3°
# 기둥 격자 (2×2)
CX = [450.0, 475.0, 503.0, 531.0, 559.0, 587.0, 615.0]
CZ = [-1768.0, -1788.0, -1818.0, -1848.0, -1868.0]
CW = 2.0
# 주차 칸: 가운데 두 줄 (남쪽 줄 z −1788..−1818 은 남쪽 통로 보고, 북쪽 줄 −1818..−1848 은 북쪽 통로 봄), 칸 = 기둥 사이 28 에 두 대 (14)
BAYS = [(475.0, 503.0), (503.0, 531.0), (531.0, 559.0), (559.0, 587.0), (587.0, 615.0), (615.0, LW0)]
# 계단·승강기 코어 2개 (칸 1·4). 안쪽 x CA..CA+24, z CS..CN
CORES = [("코어 서", 505.0), ("코어 동", 589.0)]
CS, CN = -1806.0, -1830.0
STEP_R, STEP_T, STEP_N = 0.75, 1.4, 8     # 반 층 6 = 0.75 × 8 (마지막 단은 참이 대신)
LAND = 5.5                                # 층 참 깊이 (z CS..CS−5.5)
SPINE = 0.4                               # 두 계단 사이 벽
DOOR_W, DOOR_H = 10.0, 8.0
HEAD = 10.0                               # 옥상 계단탑 높이
# 무너진 옥상판 (서쪽 끝 한 칸): 남쪽 끝(HZ)이 경첩, 북쪽 끝이 5층 바닥에 내려앉음 → 5층에서 밟고 옥상으로
HX0, HX1, HZ, HL = 449.0, 502.0, -1789.0, 59.0
A = 0.2
for _ in range(60):
    A = math.asin((FH - TH * math.cos(A)) / HL)
H_END = HZ - HL * math.cos(A)             # 북쪽 끝 z (윗면 모서리)
H_ENDY = Y[5] - HL * math.sin(A)          # 북쪽 끝 윗면 y
WEDGE = 2.2
# 차 출입 (2026-12-18 입구·출구 나눔 — 예전 요금소 차로 8.4/9.6 < 차 폭 13): 동쪽 면 지상 두 틈
#   출구 = 남쪽 틈 (경사로 칸 남쪽 평지 앞, 내려온 차가 바로 동쪽으로), 입구 = 북쪽 틈 (북쪽 통로 끝, 들어와 북→서→남 통로 → 경사로)
#   섬은 건물 면(x 668)·문턱 경사(668..671)·배수구(671..672)에서 떨어진 x 674..692. 섬은 차 운전석 쪽 (우측통행: 나감=북쪽, 들어옴=남쪽).
ENT = (Z0 - T - 0.0, RS)                  # 출구 틈 z −1767 .. −1788
ENT_IN = (RN, Z1 + T + CW)                # 입구 틈 z −1848 .. −1867 (북쪽 끝 기둥 −1869..−1867 은 둠, 난간벽은 −1869..−1867 남김)
ISL = (674.0, 692.0, -1788.0, -1784.4)    # 출구 섬 x0,x1,z0,z1 (나가는 차로 z −1784.4..−1767 = 17.4)
ISL_IN = (674.0, 692.0, -1851.6, -1848.0) # 입구 섬 (들어오는 차로 z −1867..−1851.6 = 15.4, 건물 면 틈은 19 그대로)
BOOTH = (677.0, 683.0)                    # 출구 정산 부스 x (차가 서쪽에서 와서 부스 → 동쪽 끝 차단기)
BOOTH_IN = (683.0, 689.0)                 # 입구 발권 부스 x (차가 동쪽에서 와서 부스 → 서쪽 끝 차단기)
BAR_OUT = (690.4, 691.4)                  # 출구 차단기 함 x (섬 동쪽 끝 남쪽 가장자리) — 팔은 위로 들린 채 멈춤 (차로 안 막음)
BAR_IN = (674.6, 675.6)                   # 입구 차단기 함 x (섬 서쪽 끝 북쪽 가장자리) — 팔은 부러져 섬 위에 떨어짐 (차로 안 막음)
# 사람 출입 틈 (지상 난간벽): (벽, u0, u1)
GAPS = [("S", 507.0, 515.0), ("S", 591.0, 599.0), ("W", -1840.0, -1826.0)]

# 차 크기 (폐차 키트 실제 크기, 길이·높이·폭)
CAR = {"sedan": (26.8, 7.7, 12.9), "hatch": (23.4, 7.7, 12.6), "pickup": (27.8, 9.1, 13.4), "van": (28.0, 10.3, 13.2)}
# 폐차 자리 (층, x, z, yaw, 종류). yaw 0 = 앞이 남쪽(+z), 90 = 동쪽. 칸 가운데 x = 칸 시작 + 7 / + 21, 줄 가운데 z = −1803 / −1833
#   2026-12-19 폐차 배치: 칸에 딱 맞춰 나란하던 것을 비뚤게·앞뒤 섞어 (칸 혼자 쓰는 차만 크게), 변형 = ServerStorage.Assets.Wrecks 의 Wreck_<종>_<변형>
#   찌그러진 승합 (지붕 10.43) 은 기둥 줄 보 밑면 (바닥 위 10.4) 에 걸려 쓰지 않음
CARS = [
    (0, 485.0, -1802.0, 188, "sedan", "Rust_Blue"), (0, 492.0, -1834.5, 172, "van", "Rust_Beige"), (0, 547.0, -1801.0, 15, "hatch", "Crash_Green"),
    (0, 569.0, -1833.0, -5, "sedan", "Burnt_V"), (0, 624.0, -1802.5, -9, "pickup", "Rust_Red"), (0, 542.0, -1833.0, 167, "sedan", "Rust_White"),
    (1, 494.0, -1800.5, 192, "hatch", "Burnt_V"), (1, 541.0, -1833.0, 187, "pickup", "Rust_Gray"), (1, 576.0, -1803.0, -12, "sedan", "Crash_White"), (1, 632.0, -1834.0, 174, "van", "Rust_Sky"),
    (2, 485.0, -1832.5, 171, "sedan", "Crash_Red"), (2, 547.0, -1801.5, 5, "van", "Rust_White"), (2, 577.0, -1834.5, -17, "hatch", "Rust_Yellow"), (2, 626.0, -1803.0, 192, "sedan", "Burnt_V"),
    (2, 601.3, -1859.0, 97, "sedan", "Crash_Blue"),                                             # 북쪽 통로에서 기둥 박은 차
    (3, 490.0, -1802.0, -7, "pickup", "Crash_Blue"), (3, 571.0, -1835.0, 185, "sedan", "Rust_Blue"), (3, 633.0, -1800.0, -14, "hatch", "Rust_White"),
    (4, 542.0, -1800.0, 170, "sedan", "Crash_Red"), (4, 626.0, -1834.5, 188, "van", "Burnt_V"),
    (5, 566.0, -1800.0, 30, "sedan", "Rust_White"), (5, 628.0, -1830.0, -12, "pickup", "Burnt_V"),   # 옥상: 칸 무시하고 아무렇게나
]
# 옥상 바리케이드 (경사로 올라오는 북쪽 끝 막음, 생존자 망루 자리): (x, z, yaw, 종류)
JERSEY = (9.0, 3.4, 2.2)
SANDBAG = (6.0, 1.9, 2.4)                  # 메시 자루 3단 윗면 1.84 (2026-12-18 메시 때 2.4 → 1.9)
ROOF_PROPS = [
    (630.0, -1858.0, 90, "jersey"), (614.0, -1866.0, 0, "sandbag"), (614.0, -1852.0, 10, "sandbag"),
    (594.0, -1864.0, 0, "jersey"),
]
PBRK = 1.5                                 # 떨어진 서쪽 난간벽 남은 두 끝의 깨진 길이 (메시) — 충돌은 반(0.75)까지만 열림
LAMP = (0.8, 14.0)                         # 옥상 가로등 (폭, 높이)
LAMPS = [(470.0, -1868.0), (531.0, -1868.0), (587.0, -1768.0), (640.0, -1790.0)]   # 첫 등 (470,−1818) 은 무너진 구멍 위였음 → 북쪽 통로로 (2026-12-18 메시 때)

B = []


def b(name, kind, x0, x1, y0, y1, z0, z1):
    B.append((name, kind, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 0, 0, 0))


def rects(area, holes):
    """area(x0,x1,z0,z1, 작은 값부터) 에서 holes 를 뺀 사각형들."""
    xs = sorted({area[0], area[1]} | {min(max(v, area[0]), area[1]) for h in holes for v in h[:2]})
    out = []
    for a, c in zip(xs, xs[1:]):
        m = (a + c) / 2
        cuts = sorted((max(h[2], area[2]), min(h[3], area[3])) for h in holes if h[0] < m < h[1] and h[2] < area[3] and h[3] > area[2])
        z = area[2]
        for p, q in cuts:
            if p > z + 1e-6:
                out.append([a, c, z, p])
            z = max(z, q)
        if z < area[3] - 1e-6:
            out.append([a, c, z, area[3]])
    merged = []
    for r in out:
        for m in merged:
            if abs(m[1] - r[0]) < 1e-6 and m[2] == r[2] and m[3] == r[3]:
                m[1] = r[1]; break
        else:
            merged.append(r)
    return merged


def wall(name, kind, ax, t, u0, u1, y0, y1, ops=(), th=T):
    """ax 'x' = x 를 따라가는 벽(z=t 가 바깥쪽 면이 아닌 가운데), 'z' = z 를 따라가는 벽(x=t). ops = [(u0,u1,y0,y1)] 구멍."""
    u = u0
    pieces = []
    for (p, q, a, c) in sorted(ops):
        if p > u + 1e-6:
            pieces.append((u, p, y0, y1))
        if a > y0 + 1e-6:
            pieces.append((p, q, y0, a))
        if c < y1 - 1e-6:
            pieces.append((p, q, c, y1))
        u = q
    if u < u1 - 1e-6:
        pieces.append((u, u1, y0, y1))
    for (p, q, a, c) in pieces:
        if ax == "x":
            b(name, kind, p, q, a, c, t - th / 2, t + th / 2)
        else:
            b(name, kind, t - th / 2, t + th / 2, a, c, p, q)


def core_box(ca):
    return (ca - T, ca + 24 + T, CN - T, CS + T)


def build():
    B.clear()
    zS, zN = Z0 - T / 2, Z1 + T / 2          # 남·북 난간벽 가운데
    xW, xE = X0 + T / 2, X1 - T / 2
    lane_hole = (LW1, X1 - T, RN, RS)       # 경사로 칸 가운데 (층 바닥 없음)
    roof_hole = (X0, HX1, -1848.0, HZ)      # x 는 바깥면까지 (난간벽도 같이 떨어짐 — 1 짜리 띠 안 남게)
    for k in range(6):
        y = Y[k]
        # --- 바닥 ---
        holes = [(LW0, LW1, RN, RS)]       # 가르는 벽 자리
        if k > 0:
            holes.append(lane_hole)
            holes += [core_box(ca) for _, ca in CORES]
        if k == 5:
            holes.append(roof_hole)
        kind = "ground" if k == 0 else ("roof" if k == 5 else "deck")
        for (x0, x1, z0, z1) in rects((X0, X1, Z1, Z0), holes):
            b("바닥 %d층" % (k + 1) if k < 5 else "옥상 바닥", kind, x0, x1, y - (0.5 if k == 0 else TH), y, z0, z1)
        # --- 바깥 난간벽 ---
        top = y + PARA
        if k == 0:
            sops = [(p, q, y, top) for (w, p, q) in GAPS if w == "S"]
            wops = [(p, q, y, top) for (w, p, q) in GAPS if w == "W"]
            wall("난간벽", "para", "x", zS, X0, X1, y, top, sops)
            wall("난간벽", "para", "x", zN, X0, X1, y, top)
            wall("난간벽", "para", "z", xW, Z1 + T, Z0 - T, y, top, wops)
            wall("난간벽", "para", "z", xE, RS, Z0 - T, y, top, [(ENT[1], ENT[0], y, top)])  # 입구 = 남쪽 평지 앞 전부 열림
            wall("난간벽", "para", "z", xE, Z1 + T, RN, y, top, [(ENT_IN[1], ENT_IN[0], y, top)])  # 입구 = 북쪽 통로 끝 (끝 기둥 앞만 남김)
        else:
            wops = [(-1848.0 - PBRK / 2, HZ + PBRK / 2, y, top)] if k == 5 else []   # 무너진 옥상판 서쪽 끝: 난간벽도 같이 떨어짐 (깨진 끝 반까지)
            wall("난간벽", "para", "x", zS, X0, X1, y, top)
            wall("난간벽", "para", "x", zN, X0, X1, y, top)
            wall("난간벽", "para", "z", xW, Z1 + T, Z0 - T, y, top, wops)
            wall("난간벽", "para", "z", xE, RS, Z0 - T, y, top)
            wall("난간벽", "para", "z", xE, Z1 + T, RN, y, top)
        if k == 5:
            wall("옥상 경사로 끝 난간벽", "para", "x", RS + T / 2, LW1, X1 - T, y, top)   # 경사로 구멍 남쪽 끝
        # --- 기둥 (k 층 바닥 → 위층 바닥 밑) ---
        if k < 5:
            yt = Y[k + 1] - TH
            for x in CX:
                for z in CZ:
                    if k == 4 and x in (450.0, 475.0) and z in (-1818.0, -1848.0):
                        continue                                    # 무너진 옥상판 밑: 부러진 기둥 (토막만)
                    if any(core_box(ca)[0] - 0.01 < x < core_box(ca)[1] + 0.01 and core_box(ca)[2] < z < core_box(ca)[3] for _, ca in CORES):
                        continue
                    b("기둥", "col", x - CW / 2, x + CW / 2, y, yt, z - CW / 2, z + CW / 2)
            for z in (CZ[0], CZ[-1]):
                b("기둥", "col", LW0 - 0.5, LW1 + 0.5, y, yt, z - CW / 2, z + CW / 2)
                b("기둥", "col", X1 - T - CW, X1 - T, y, yt, z - CW / 2, z + CW / 2)
            if k == 4:
                for (x, z) in ((450.0, -1818.0), (475.0, -1818.0)):
                    b("부러진 기둥", "col", x - CW / 2, x + CW / 2, y, y + 3.2, z - CW / 2, z + CW / 2)
        # --- 경사로 (k → k+1) ---
        if k < 5:
            L = math.hypot(RS - RN, FH) + 0.6
            my, mz = y + FH / 2, (RS + RN) / 2
            if k == 0:
                B.append(("경사로 1층", "ramp0", (LW1 + X1 - T) / 2, y + FH / 2, mz, X1 - T - LW1, FH, RS - RN, 0, 180, 0))
            else:
                ny, nz = math.cos(RA), math.sin(RA)
                B.append(("경사로 %d층" % (k + 1), "ramp", (LW1 + X1 - T) / 2, my - ny * TH / 2, mz - nz * TH / 2,
                          X1 - T - LW1, TH, L, math.degrees(RA), 0, 0))
    # 경사로 칸 양쪽 벽 (지상 → 옥상 난간 높이, 통째)
    b("경사로 가르는 벽", "wall", LW0, LW1, G, Y[5] + PARA, RN, RS)
    b("경사로 바깥벽", "wall", X1 - T, X1, G, Y[5] + PARA, RN, RS)
    # --- 코어 ---
    for (nm, ca) in CORES:
        x0, x1, z0, z1 = core_box(ca)
        for k in range(6):
            y = Y[k]
            ylo = y if k == 0 else y - TH
            yhi = (Y[k + 1] - TH) if k < 5 else y + HEAD
            door = [(ca + 0.5, ca + 0.5 + DOOR_W, y, y + DOOR_H)]
            wall(nm + " 벽", "core", "x", CS + T / 2, x0, x1, ylo, yhi, door)
            wall(nm + " 벽", "core", "x", CN - T / 2, x0, x1, ylo, yhi)
            wall(nm + " 벽", "core", "z", ca - T / 2, CN, CS, ylo, yhi)
            wall(nm + " 벽", "core", "z", ca + 24 + T / 2, CN, CS, ylo, yhi)
            # 층 참 (지상은 땅 바닥이 대신) + 승강기 앞
            if k > 0:
                b(nm + " 층참", "step", ca, ca + 24, ylo, y, CS - LAND, CS)
            # 승강기 통 (안쪽 x ca+13.5..ca+24, z CN..CS−LAND−1)
            if k < 5:
                wall(nm + " 승강기", "core", "z", ca + 13.0, CN, CS - LAND, ylo, yhi)
                wall(nm + " 승강기", "core", "x", CS - LAND - T / 2, ca + 13.5, ca + 24, ylo, yhi)
            if k == 5:
                b(nm + " 옥상 계단 난간", "rail", ca, ca + 6.0, y, y + 3.5, CS - LAND - 0.3, CS - LAND)
                b(nm + " 옥상 계단 난간", "rail", ca + 6.0, ca + 6.0 + SPINE, y, y + 3.5, CS - LAND - STEP_T * (STEP_N - 1), CS - LAND - 0.3)
                b(nm + " 지붕", "roof", x0, x1, y + HEAD, y + HEAD + TH, z0, z1)
                b(nm + " 승강기 지붕", "core", ca + 12.5, ca + 24, y - TH, y, CN, CS - LAND)
                continue
            # 계단: 오름 1 (x ca..ca+6, 북쪽으로) · 참 · 오름 2 (x ca+6.4..ca+12.5, 남쪽으로)
            yn = Y[k + 1]
            for j in range(STEP_N - 1):
                z0s = CS - LAND - STEP_T * j
                yy = y + STEP_R * (j + 1)
                b(nm + " 계단", "step", ca, ca + 6.0, max(ylo, yy - 1.5) if k else y, yy, z0s - STEP_T, z0s)
                z2 = CS - LAND - STEP_T * (STEP_N - 1) + STEP_T * j
                yy2 = y + 6 + STEP_R * (j + 1)
                b(nm + " 계단", "step", ca + 6.0 + SPINE, ca + 12.5, yy2 - 1.5, yy2, z2, z2 + STEP_T)
            zl = CS - LAND - STEP_T * (STEP_N - 1)
            b(nm + " 반층참", "step", ca, ca + 12.5, y + 6 - TH, y + 6, CN, zl)
            b(nm + " 가운데 벽", "core", ca + 6.0, ca + 6.0 + SPINE, y, yn - TH, zl, CS - LAND)
    # --- 무너진 옥상판 ---
    mz, my = HZ - HL / 2 * math.cos(A), Y[5] - HL / 2 * math.sin(A)
    B.append(("무너진 옥상판", "roof", (HX0 + HX1) / 2, my - TH / 2 * math.cos(A), mz + TH / 2 * math.sin(A),
              HX1 - HX0, TH, HL, -math.degrees(A), 0, 0))
    h = H_ENDY - Y[4]
    B.append(("부스러기 비탈", "wedge", (HX0 + HX1) / 2, Y[4] + h / 2, H_END - WEDGE / 2, HX1 - HX0, h, WEDGE, 0, 0, 0))
    # --- 요금소 2곳 (출구 = 남쪽 틈 앞, 입구 = 북쪽 틈 앞) ---
    b("출구 요금소 섬", "curb", ISL[0], ISL[1], G, G + 0.8, ISL[2], ISL[3])
    b("출구 요금소", "booth", BOOTH[0], BOOTH[1], G + 0.8, G + 9.0, ISL[2] + 0.3, ISL[3] - 0.3)
    b("출구 차단기 기둥", "rail", BAR_OUT[0], BAR_OUT[1], G + 0.8, G + 4.0, ISL[3] - 1.2, ISL[3] - 0.2)
    b("출구 차단기 (들림)", "rail", BAR_OUT[0] + 0.3, BAR_OUT[1] - 0.3, G + 3.4, G + 3.4 + 16.0, ISL[3] - 0.9, ISL[3] - 0.5)  # 위로 선 채 녹슬어 멈춤
    b("입구 요금소 섬", "curb", ISL_IN[0], ISL_IN[1], G, G + 0.8, ISL_IN[2], ISL_IN[3])
    b("입구 요금소", "booth", BOOTH_IN[0], BOOTH_IN[1], G + 0.8, G + 9.0, ISL_IN[2] + 0.3, ISL_IN[3] - 0.3)
    b("입구 차단기 기둥", "rail", BAR_IN[0], BAR_IN[1], G + 0.8, G + 4.0, ISL_IN[2] + 0.2, ISL_IN[2] + 1.2)
    # --- 차 자리 ---
    for (k, x, z, yaw, c, _v) in CARS:
        Ln, H, W = CAR[c]
        B.append(("폐차 " + c, "car", x, Y[k] + H / 2, z, W, H, Ln, 0, yaw, 0))
    for (x, z, yaw, c) in ROOF_PROPS:
        w, hh, d = JERSEY if c == "jersey" else SANDBAG
        B.append(("옥상 " + ("방호벽" if c == "jersey" else "모래주머니"), "prop", x, Y[5] + hh / 2, z, w, hh, d, 0, yaw, 0))
    for (x, z) in LAMPS:
        b("옥상 가로등", "rail", x - LAMP[0] / 2, x + LAMP[0] / 2, Y[5], Y[5] + LAMP[1], z - LAMP[0] / 2, z + LAMP[0] / 2)
    return B


def _quad(cx, cz, w, d, yaw):
    r = math.radians(yaw)
    ux, uz = math.cos(r), -math.sin(r)
    vx, vz = math.sin(r), math.cos(r)
    return [(cx + sx * w / 2 * ux + sz * d / 2 * vx, cz + sx * w / 2 * uz + sz * d / 2 * vz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _sep(P_, Q_):
    best = -1e9
    for poly in (P_, Q_):
        for i in range(4):
            ax_, az_ = poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]
            nx, nz = -az_, ax_
            L = math.hypot(nx, nz); nx /= L; nz /= L
            a = [p[0] * nx + p[1] * nz for p in P_]
            c = [p[0] * nx + p[1] * nz for p in Q_]
            best = max(best, max(min(c) - max(a), min(a) - max(c)))
    return best


def check():
    """차·옥상 소품이 벽·기둥·코어·서로와 겹치는지 (바닥 위 높이 겹치는 것만)."""
    errs = []
    solid = [r for r in B if r[1] in ("para", "col", "core", "wall", "booth", "curb", "rail") or (r[1] in ("car", "prop"))]
    movers = [r for r in B if r[1] in ("car", "prop")]
    for i, p in enumerate(movers):
        q = _quad(p[2], p[4], p[5], p[7], p[9])
        for r in solid:
            if r is p or abs(r[8]) > 0.01 or abs(r[10]) > 0.01:
                continue
            if r[3] + r[6] / 2 <= p[3] - p[6] / 2 + 0.05 or r[3] - r[6] / 2 >= p[3] + p[6] / 2 - 0.05:
                continue
            if r in movers and movers.index(r) <= i:
                continue
            s = _sep(q, _quad(r[2], r[4], r[5], r[7], r[9]))
            if s < -0.01:
                errs.append("%s(%.0f,%.0f,%.0f) ↔ %s(%.1f,%.1f) %.2f" % (p[0], p[2], p[3], p[4], r[0], r[2], r[4], s))
        # 바닥 구멍 위에 떠 있지 않은지: 차 가운데가 경사로 칸·무너진 자리 안이면 문제
        if LW0 < p[2] < X1 and RN < p[4] < RS and p[1] == "car":
            errs.append("경사로 칸 안 " + p[0])
    return errs


CARBOX = (13.4, 4.0, 27.0)                 # 가장 큰 폐차(픽업) 폭 13.4 · 길이 27 — 차 흐름 검사 상자
# 지상 차 흐름 (2026-12-18, 경사로 판 ramp0 은 차가 올라타니 뺌 — 경사로 칸 벽·기둥만 봄): (이름, x0, z0, x1, z1, yaw) — 두 점 사이를 1 간격으로 훑음. yaw 90 = 길이가 x 방향, 0 = z 방향, ±30 = 모퉁이 (가장 넓게 비는 자리를 찾아 둠, 여유 2 안팎)
FLOW = [
    ("입구 틈→북쪽 통로", 706.0, -1859.0, 480.0, -1859.0, 90),
    ("북서 모퉁이", 464.0, -1851.0, 464.0, -1851.0, -30),
    ("서쪽 통로", 462.0, -1845.0, 462.0, -1791.0, 0),
    ("남서 모퉁이", 464.0, -1786.0, 464.0, -1786.0, 30),
    ("남쪽 통로→경사로 밑", 480.0, -1777.5, 655.0, -1777.5, 90),
    ("경사로 밑 모퉁이 (오름·내림 → 출구)", 659.0, -1784.0, 659.0, -1784.0, 30),
    ("경사로 칸 첫머리 (경사로 판 빼고 벽·기둥만)", 655.5, -1790.0, 655.5, -1830.0, 0),
    ("출구 틈→앞마당", 655.0, -1776.5, 706.0, -1776.5, 90),
]


def _ground_solids():
    y0, y1 = Y[0] + 0.15, Y[0] + 0.15 + CARBOX[1]
    out = []
    for r in B:
        if r[1] not in ("para", "col", "core", "wall", "booth", "curb", "rail", "car", "step") or abs(r[8]) > 0.01 or abs(r[10]) > 0.01:
            continue
        if r[3] + r[6] / 2 <= y0 or r[3] - r[6] / 2 >= y1:
            continue
        out.append(r)
    return out


def flow_check():
    """지상 차 흐름: 차 상자(13.4×27, 바닥 위 0.15..4.15)를 FLOW 를 따라 밀어 벽·기둥·섬·부스·폐차 자리와 겹치는지 + 두 틈의 차로 폭."""
    sol = _ground_solids()
    errs, n = [], 0
    for (nm, x0, z0, x1, z1, yaw) in FLOW:
        L = max(abs(x1 - x0), abs(z1 - z0)); k = max(1, int(L))
        for i in range(k + 1):
            t = i / k; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            # _quad(cx,cz,w,d,yaw): w 가 x 축 (yaw 0) — 차 폭 13.4 가 x, 길이 27 이 z
            q = _quad(x, z, CARBOX[0], CARBOX[2], yaw); n += 1
            for r in sol:
                s = _sep(q, _quad(r[2], r[4], r[5], r[7], r[9]))
                if s < -0.01:
                    errs.append("%s (%.1f,%.1f) ↔ %s(%.1f,%.1f) %.2f" % (nm, x, z, r[0], r[2], r[4], s)); break
    # 차로 폭: x 를 0.5 간격으로, 차로 가운데 zc 를 품는 빈 구간 (z 범위 안 solid 의 z 구간을 뺌)
    widths = {}
    for (nm, zc, zlo, zhi, xa, xb) in (("출구", -1776.5, -1800.0, -1755.0, 664.0, 700.0), ("입구", -1859.5, -1880.0, -1840.0, 664.0, 700.0)):
        mn = (1e9, 0)
        x = xa
        while x <= xb:
            lo, hi = zlo, zhi
            for r in sol:
                if r[1] == "car" or abs(r[9]) > 0.01:
                    continue
                if r[2] - r[5] / 2 < x < r[2] + r[5] / 2:
                    a, c = r[4] - r[7] / 2, r[4] + r[7] / 2
                    if c <= zc: lo = max(lo, c)
                    elif a >= zc: hi = min(hi, a)
                    else: lo = hi = zc
            if hi - lo < mn[0]:
                mn = (hi - lo, x)
            x += 0.5
        widths[nm] = mn
    return errs, n, widths


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows = build()
    rows = ["{%s}" % ",".join([json.dumps(r[0], ensure_ascii=False), json.dumps(r[1])] + ["%.4f" % v for v in r[2:]]) for r in rows]
    src = open(os.path.join(root, "scripts", "town2_parking.lua"), encoding="utf-8").read()
    src = src.replace("--@DATA@", ",\n".join(rows))
    src = src.replace("--@FLOW@", ",\n".join("{%s,%.2f,%.2f,%.2f,%.2f,%.1f}" % (json.dumps(f[0], ensure_ascii=False), *f[1:]) for f in FLOW))
    open(os.path.join(root, "exports", "town2_parking.lua"), "w", encoding="utf-8").write(src)
    cs = open(os.path.join(root, "scripts", "parking_cars.lua"), encoding="utf-8").read()     # 폐차 배치 코드 (execute_luau 에 그대로)
    cs = cs.replace("--@CARS@", "\n".join('\t{ %d, %.2f, %.2f, %.1f, "Wreck_%s_%s" },' % (k, x, z, yaw, c.capitalize(), v) for (k, x, z, yaw, c, v) in CARS))
    open(os.path.join(root, "exports", "parking_cars.lua"), "w", encoding="utf-8").write(cs)
    e = check()
    print("블록 %d, 차 %d, 경사로 %.1f°, 무너진 판 %.1f° 끝 z %.2f 높이차 %.2f, 문제 %d" % (len(rows), len(CARS), math.degrees(RA), math.degrees(A), H_END, H_ENDY - Y[4], len(e)))
    for x in e:
        print(" -", x)
    fe, n, w = flow_check()
    print("차 흐름 상자 %d곳, 막힘 %d; 차로 가장 좁은 곳: %s" % (n, len(fe), ", ".join("%s %.1f (x %.1f)" % (k, v[0], v[1]) for k, v in w.items())))
    for x in fe[:30]:
        print(" -", x)


if __name__ == "__main__":
    main()
