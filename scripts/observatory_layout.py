# 전망대 (Town2 언덕 위, 절벽 계단 끝) 수치 한 곳 모음 (2026-12-17, docs/zones/Town_이어서할일.md ⑦-17)
#   python scripts/observatory_layout.py  → exports/town2_observatory.lua (Studio 상자 모형 = 나중에 투명 충돌)
#   Blender 빌드(scripts/observatory_build.py)도 이 파일의 상수를 import 해서 씀 → 메시와 충돌이 어긋나지 않음.
# 좌표는 전부 월드 (x 동쪽+, y 위, z 남쪽+). 남쪽 = 절벽, 북쪽 = L2 길.
import math, os, json

G = 104.5                     # L2 지형 윗면
P = 104.95                    # 테라스 포장 윗면 (절벽 위 연석 윗면 105.05 보다 0.1 낮음)
R = P + 13.0                  # 옥상 데크 윗면
TH = 1.4                      # 옥상 슬래브 두께
CEIL = R - TH
TX0, TX1, TZN, TZS = -40.0, 40.0, -1994.0, -1949.8       # 테라스 (서쪽 −40 = 빌라 잔해 띠 경계)
PX0, PX1, PZS = -55.6, 66.0, -1941.5                      # 절벽 옆 산책로 (흙 꺼짐 103.3 을 덮음)
RX0, RX1, RZN, RZS = -28.0, 28.0, -1988.0, -1958.0        # 옥상
BREAK = -13.0                                            # 서쪽 무너진 칸 경계
STRIP = -1984.0                                          # 무너진 칸 북쪽에 남은 띠의 남쪽 끝
BR = 10.0                                                # 반원 발코니 반지름 (가운데 (0, RZS))
COLZ = (-1985.5, -1973.0, -1960.5)
CH = 0.8                                                 # 기둥 반폭
COLS = [(-25.5, COLZ[0]), (-12.0, COLZ[0]), (0.0, COLZ[0]), (12.0, COLZ[0]), (25.5, COLZ[0]),
        (-12.0, COLZ[1]), (0.0, COLZ[1]), (12.0, COLZ[1]), (25.5, COLZ[1]),
        (-12.0, COLZ[2]), (12.0, COLZ[2]), (25.5, COLZ[2])]
BCOL = (0.0, -1952.5, 1.5)                               # 발코니 둥근 기둥 (x, z, r)
# 무너진 슬래브 경사로: 윗 모서리 (z STRIP, y R), 길이 26, 아래 끝 밑모서리가 테라스에 닿음
RL = 26.0
RAMP_X0, RAMP_X1 = -27.8, -13.6
_drop = 13.0
A = math.asin(0.4)
for _ in range(50):
    A = math.asin((_drop - TH * math.cos(A)) / RL)
RAMP_END = STRIP + RL * math.cos(A)                      # 윗면 아래 끝 z
RAMP_ENDY = R - RL * math.sin(A)
WEDGE = 3.4                                              # 아래 끝 앞 부스러기 비탈 길이
# 동쪽 계단
SX0, SX1 = 28.0, 38.0
RISE = 13.0 / 16
TREAD = 1.6
SZ0 = -1953.5
LAND = 5.0
# 매점
KX0, KX1, KZN, KZS = 0.0, 25.5, COLZ[0], COLZ[1]
KW = 0.4                                                 # 벽 반두께
DOOR = (-1981.2, -1976.6, 9.4)                           # 서쪽 벽 문 (z, z, 높이)
COUNTER = (3.0, 10.0, 3.4, 8.6)                          # 남쪽 벽 판매 창 (x, x, 아래, 위) — 기둥 (12) 서쪽
COUNTER2 = (14.0, 23.5, 3.4, 8.6)
PARA, RAILH = 1.0, 3.5                                   # 옥상 난간: 콘크리트 턱 + 철 난간 윗끝
# 옥상 철골 그늘막
SH = dict(x0=6.0, x1=26.0, zn=-1986.0, zs=-1973.0, h=9.0)
# 북쪽 진입로
WALK = (-7.0, 7.0, -2048.0, TZN, 104.85)
PLANTERS = [(-37.0, -31.0, -1990.5, -1966.0), (-20.0, -11.0, -1993.0, -1990.0), (11.0, 24.0, -1993.0, -1990.0)]
BENCH = [(-6.4, -0.0, -1945.2, 0), (18.0, 24.4, -1945.2, 0), (46.0, 52.4, -1945.2, 0),       # 산책로 (x0, x1, z, 0 = 남쪽 봄)
         (-10.0, -3.6, -1969.5, 0)]
RBENCH = [(8.0, 14.4, -1978.0, 0), (17.0, 23.4, -1978.0, 0)]                               # 옥상 그늘막 밑
VIEWERS = [(-6.4, -1952.0), (0.0, -1949.7), (6.4, -1952.0), (19.0, -1960.2)]               # 망원경 (옥상)
VEND = [(2.0, 5.2), (5.8, 9.0)]                                                            # 자판기 x 범위 (매점 북쪽 바깥 벽에 붙음, 앞 = 북쪽)
VZ = (-1988.3, KZN - KW - 0.05)
FRIDGE = (20.6, 24.9, -1978.4, -1974.0)                                                    # 매점 안 냉동고
RPARA = (1.5, 17.0)                                                                        # 무너진 슬래브 서쪽 턱이 남은 구간 (위에서부터 길이)


def step_list():
    """계단 단 (z 북쪽, z 남쪽, 윗면 y)."""
    out, z, y = [], SZ0, P
    for k in range(16):
        y += RISE
        d = TREAD
        if k == 7:
            d = LAND
        if k == 15:
            d = z - RZN
        out.append((z - d, z, y)); z -= d
    return out


def arc(n=12, r=BR - 0.3):
    """발코니 난간 마디 (가운데 x, z, yaw°, 길이)."""
    out = []
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        p0 = (r * math.cos(a0), RZS + r * math.sin(a0)); p1 = (r * math.cos(a1), RZS + r * math.sin(a1))
        out.append(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])),
                    math.hypot(p1[0] - p0[0], p1[1] - p0[1])))
    return out


def blocks():
    B = []
    def b(name, kind, x0, x1, y0, y1, z0, z1):
        B.append((name, kind, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0, 0, 0))
    # 바닥
    b("테라스", "pave", TX0, TX1, G - 0.6, P, TZN, TZS)
    b("산책로", "pave", PX0, PX1, 102.4, P, TZS, PZS)
    b("진입로", "pave", WALK[0], WALK[1], G - 0.4, WALK[4], WALK[2], WALK[3])
    # 기둥
    for i, (x, z) in enumerate(COLS):
        b("기둥", "conc", x - CH, x + CH, P, CEIL, z - CH, z + CH)
    b("부러진 기둥", "conc", -25.5 - CH, -25.5 + CH, P, P + 3.6, COLZ[1] - CH, COLZ[1] + CH)
    B.append(("발코니 기둥", "cyl", BCOL[0], (P + CEIL) / 2, BCOL[1], CEIL - P, BCOL[2] * 2, BCOL[2] * 2, 0, 0, 90))
    B.append(("쓰러진 기둥", "conc", -34.0, P + CH, -1956.2, 9.0, CH * 2, CH * 2, 0, 12, 0))
    # 옥상
    b("옥상", "roof", BREAK, RX1, CEIL, R, RZN, RZS)
    b("옥상 북서 띠", "roof", RX0, BREAK, CEIL, R, RZN, STRIP)
    for k in range(10):
        x0 = -BR + 2 * k
        d = math.sqrt(BR * BR - (x0 + 1) ** 2)
        b("발코니", "roof", x0, x0 + 2, CEIL, R, RZS, RZS + d)
    # 무너진 슬래브 경사로
    mz, my = (STRIP + RAMP_END) / 2, (R + RAMP_ENDY) / 2
    B.append(("무너진 슬래브", "roof", (RAMP_X0 + RAMP_X1) / 2, my - TH / 2 * math.cos(A), mz - TH / 2 * math.sin(A),
              RAMP_X1 - RAMP_X0, TH, RL, math.degrees(A), 0, 0))
    h = RAMP_ENDY - P
    B.append(("부스러기 비탈", "wedge", (RAMP_X0 + RAMP_X1) / 2, P + h / 2, RAMP_END + WEDGE / 2, RAMP_X1 - RAMP_X0, h, WEDGE, 0, 180, 0))
    # 계단
    for (z0, z1, y) in step_list():
        b("계단", "conc", SX0, SX1, max(P, y - 1.5), y, z0, z1)
    st = step_list()
    b("참 받침", "conc", SX0 + 0.6, SX1 - 0.6, P, st[7][2] - 1.5, st[7][0] + 1.6, st[7][1] - 1.6)
    b("윗참 기둥", "conc", SX1 - 1.8, SX1 - 0.2, P, R - 1.5, -1986.3, -1984.7)
    # 매점 벽
    f0, f1 = P, CEIL
    b("매점 북벽", "wall", KX0 + CH, 12.0 - CH, f0, f1, KZN - KW, KZN + KW)
    b("매점 북벽", "wall", 12.0 + CH, KX1 - CH, f0, f1, KZN - KW, KZN + KW)
    b("매점 동벽", "wall", KX1 - KW, KX1 + KW, f0, f1, KZN + CH, KZS - CH)
    b("매점 서벽", "wall", KX0 - KW, KX0 + KW, f0, f1, KZN + CH, DOOR[0])
    b("매점 서벽", "wall", KX0 - KW, KX0 + KW, f0, f1, DOOR[1], KZS - CH)
    b("매점 문 위", "wall", KX0 - KW, KX0 + KW, f0 + DOOR[2], f1, DOOR[0], DOOR[1])
    for (a0, a1, c) in ((KX0 + CH, 12.0 - CH, COUNTER), (12.0 + CH, KX1 - CH, COUNTER2)):
        b("매점 남벽", "wall", a0, c[0], f0, f1, KZS - KW, KZS + KW)
        b("매점 남벽", "wall", c[1], a1, f0, f1, KZS - KW, KZS + KW)
        b("매점 창 아래", "wall", c[0], c[1], f0, f0 + c[2], KZS - KW, KZS + KW)
        b("매점 창 위", "wall", c[0], c[1], f0 + c[3], f1, KZS - KW, KZS + KW)
    b("매점 선반", "prop", 14.0, 24.0, P, P + 6.5, KZN + KW, KZN + KW + 2.0)
    # 옥상 난간
    t = 0.6
    r0, r1 = R, R + RAILH
    b("난간 북", "rail", RX0, RX1 + 10.0, r0, r1, RZN, RZN + t)
    b("난간 서", "rail", RX0, RX0 + t, r0, r1, RZN + t, STRIP)
    b("난간 동", "rail", RX1 - t, RX1, r0, r1, SZT := step_list()[15][1], RZS)
    b("난간 남서", "rail", BREAK + 0.2, -BR, r0, r1, RZS - t, RZS)
    b("난간 남동", "rail", BR, RX1 - t, r0, r1, RZS - t, RZS)
    for (x, z, yaw, L) in arc():
        B.append(("난간 발코니", "rail", x, (r0 + r1) / 2, z, L + 0.1, RAILH, t, 0, yaw, 0))
    # 계단 난간 (바깥쪽·윗참)
    b("난간 윗참 동", "rail", SX1 - 0.4, SX1, R, R + RAILH, RZN + t, SZT)
    for (za, zb, ya, yb) in ((st[6][0], SZ0, st[6][2], P + RISE), (st[14][0], st[8][1], st[14][2], st[8][2])):
        L = math.hypot(zb - za, ya - yb); an = math.degrees(math.atan2(ya - yb, zb - za))
        B.append(("난간 계단", "rail", SX1 - 0.2, (ya + yb) / 2 + 1.6, (za + zb) / 2, 0.4, 3.0, L, an, 0, 0))
    b("난간 참", "rail", SX1 - 0.4, SX1, st[7][2], st[7][2] + RAILH, st[7][0], st[7][1])
    # 그늘막 (기둥만 충돌, 지붕살은 높이 9)
    for x in (SH["x0"], (SH["x0"] + SH["x1"]) / 2, SH["x1"]):
        for z in (SH["zn"], SH["zs"]):
            b("그늘막 기둥", "steel", x - 0.35, x + 0.35, R, R + SH["h"], z - 0.35, z + 0.35)
    b("그늘막 지붕", "shade", SH["x0"] - 1, SH["x1"] + 1, R + SH["h"], R + SH["h"] + 0.8, SH["zn"] - 1, SH["zs"] + 1.5)
    # 소품
    for (x0, x1, z0, z1) in PLANTERS:
        b("화단", "conc", x0, x1, P, P + 1.7, z0, z1)
    for (x0, x1, z, _) in BENCH:
        b("벤치", "prop", x0, x1, P, P + 1.4, z - 1.0, z + 1.0)
    for (x0, x1, z, _) in RBENCH:
        b("벤치", "prop", x0, x1, R, R + 1.4, z - 1.0, z + 1.0)
    for (x, z) in VIEWERS:
        b("망원경", "prop", x - 0.6, x + 0.6, R, R + 4.8, z - 0.6, z + 0.6)
    b("방향 안내판", "prop", -2.0, 2.0, R, R + 2.8, -1959.0, -1955.0)
    for (x0, x1) in VEND:
        b("자판기", "prop", x0, x1, P, P + 7.0, VZ[0], VZ[1])
    b("냉동고", "prop", FRIDGE[0], FRIDGE[1], P, P + 3.0, FRIDGE[2], FRIDGE[3])
    s0, s1 = RPARA; sm = (s0 + s1) / 2
    B.append(("무너진 슬래브 턱", "roof", RAMP_X0 + 0.3, R - sm * math.sin(A) + 0.5 * math.cos(A), STRIP + sm * math.cos(A) + 0.5 * math.sin(A),
              0.6, 1.0, s1 - s0, math.degrees(A), 0, 0))
    b("안내 게시판", "prop", -24.0, -16.0, P, P + 8.0, -1948.6, -1948.0)
    # 문짝 (18° 열림)·쓰레기통·상자 — 수치는 observatory_build.py 의 kiosk·bins 와 같게
    r = math.radians(18)
    B.append(("매점 문짝", "steel", -0.56 - 2.125 * math.cos(r), P + 4.6, DOOR[1] + 0.1 + 2.125 * math.sin(r), 4.2, 9.2, 0.3, 0, 18, 0))
    for (x, z) in ((-10.5, -1946.0), (31.0, -1944.4)):
        B.append(("쓰레기통", "cyl", x, P + 1.575, z, 3.15, 1.95, 1.95, 0, 0, 90))
    for (x, z, sx, yaw, h) in ((2.4, -1983.4, 1.5, 8, 1.85), (4.8, -1984.0, 1.1, -14, 0.82), (9.6, -1983.9, 1.6, 4, 1.2), (12.6, -1978.0, 1.2, 33, 0.9)):
        B.append(("상자", "prop", x, P + h / 2, z, sx, h, sx * 0.85, 0, yaw, 0))
    return B


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows = ["{%s}" % ",".join([json.dumps(r[0], ensure_ascii=False), json.dumps(r[1])] + ["%.4f" % v for v in r[2:]]) for r in blocks()]
    src = open(os.path.join(root, "scripts", "town2_observatory.lua"), encoding="utf-8").read()
    src = src.replace("--@DATA@", ",\n".join(rows))
    open(os.path.join(root, "exports", "town2_observatory.lua"), "w", encoding="utf-8").write(src)
    print("블록 %d, 경사로 각 %.1f°, 아래 끝 z %.2f 높이 %.2f, 계단 맨 위 z %.2f" % (len(rows), math.degrees(A), RAMP_END, RAMP_ENDY - P, step_list()[15][1]))


if __name__ == "__main__":
    main()
