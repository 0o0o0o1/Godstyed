# 마을 place 병원 본관 (Blender, exec → build_hospital())
# 메시가 겹치거나 같은 평면에 맞붙어 깜빡이지 않게 "칸 격자" 방식으로 만든다:
#   모든 직각 부재(바닥판·벽·띠·창틀·계단 단)를 상자 목록(add/cut)으로 적고 → 상자 경계로 나눈 격자 칸마다 재질 하나 →
#   채워진 칸과 빈 칸 사이 면만 만든다. 그래서 안쪽 면·같은 평면에 겹친 면이 원리적으로 생기지 않고,
#   면 방향은 이웃 방향에서 바로 정해진다(recalc 없음). 큰 사각형으로 합친 뒤 T자 꼭짓점은 모서리를 나눠 없앤다.
# 설계 좌표(lx 동쪽 +, ly 위, lz 북쪽 +, 0..260 × 0..130) = 블록아웃과 같음.
#   Roblox 모델 로컬 = (lx-130, ly, 65-lz), 모델 원점 월드 (-536, 0.5, -175), 회전 없음.
#   Blender = (-rx, rz, ry) = (130-lx, 65-lz, ly).
# 재질(맵 건물 S1~S4·시청과 같은 SA, Studio 에서 복사):
#   HM_ext   바깥벽 콘크리트 SA 125301297105006 (UV 9)   HM_roof  지붕 윗면 같은 SA (UV 9)
#   HM_trim  띠·창틀·난간 SA 115364150156490 (UV 10)      HM_floor 바닥 SA 107024354157527 (UV 9)
#   HM_plaster 실내벽·천장 Concrete + MV Town_Plaster     HM_metal 엘리베이터 문 Metal    HM_sign 빨간 십자 SmoothPlastic
import bpy, bmesh, math, random, bisect
import numpy as np
from mathutils import Vector, Matrix

W, D, T, FH = 260.0, 130.0, 2.0, 16.0
ORIGIN_WORLD = (-536.0, 0.5, -175.0)
EXT, TRIM, SLAB, INT, STAIR, METAL, SIGN = 1, 2, 3, 4, 5, 6, 7
FMATS = ["", "HM_ext", "HM_trim", "HM_floor", "HM_plaster", "HM_roof", "HM_metal", "HM_sign", "HM_ceil"]
F_EXT, F_TRIM, F_FLOOR, F_PLASTER, F_ROOF, F_METAL, F_SIGN = 1, 2, 3, 4, 5, 6, 7
# UV 스터드/타일 (가로, 세로). 병원 전용 텍스처(scripts/hospital_textures.py)와 짝: 벽 세로 16 = 층 높이 → 걸레받이·띠가 층마다 같은 높이,
# 바깥벽 가로 20 = 창 칸 (창 가운데 = u 0). 천장(실내 아래 보는 면)은 HM_ceil 로 따로 뗌.
UVS = {"HM_ext": (20.0, 16.0), "HM_trim": (10.0, 10.0), "HM_floor": (16.0, 16.0), "HM_plaster": (16.0, 16.0), "HM_roof": (32.0, 32.0),
       "HM_metal": (6.0, 6.0), "HM_sign": (6.0, 6.0), "HM_ceil": (16.0, 16.0)}
RGB = {"HM_ext": (0.6, 0.6, 0.58), "HM_trim": (0.75, 0.74, 0.72), "HM_floor": (0.42, 0.42, 0.4), "HM_plaster": (0.82, 0.8, 0.76),
       "HM_roof": (0.45, 0.45, 0.44), "HM_metal": (0.35, 0.36, 0.38), "HM_sign": (0.55, 0.12, 0.1), "HM_ceil": (0.85, 0.84, 0.8)}
COLL = (196.0, W, 0.0, 52.0)          # 남동 모서리 무너짐 (lx0, lx1, lz0, lz1), 3층 바닥(y 32) 위
CORES = [(14.0, 4), (220.0, 3)]       # (x, 몇 층까지 계단) — 서쪽은 옥상까지
SIDE_WIN = [(6, 18), (24, 36), (44, 54), (62, 72), (76, 86), (92, 102), (111, 123)]
# 방 칸막이 (2026-12-08 사용자 "작은 방 2~3개를 합쳐 더 크게"): 층마다 남길 칸막이 x. 고정 표라 rng 순서·바깥 모양은 그대로.
#   앞 방(lz 2..40): 2층 이상 x ≥ 180 (무너진 동쪽·잔해 경사로 입구)은 예전 그대로 둠. 방문(복도 벽 구멍)은 예전 것 전부 유지.
FRONT_WALLS = [{40, 80}, {40, 100, 140, 180, 200, 220, 240}, {60, 100, 140, 180}, {40, 80, 140, 180}]
BACK_WALLS = [{40, 80, 140, 180, 220}, {60, 100, 140, 200}, {40, 120, 160, 200}, {40, 100, 140, 180, 220}]
# 방문 (2026-12-08 사용자 "한 방에 문 3개 → 큰 구멍 하나 또는 하나만, 어디는 왼쪽 어디는 오른쪽"):
#   합친 방마다 L(왼쪽 끝) / R(오른쪽 끝) / M(가운데) 문 하나(폭 10) 또는 W(큰 구멍, 폭 14~22) 하나. 옆방과 같은 종류가 연달아 안 나오게.
#   design 의 rng 와 따로인 난수라 바깥 모양은 그대로. 앞쪽 2층 이상 x ≥ 180 (무너진 쪽)은 예전 문 그대로.
FRONT_PLAN_MAX = [80, 180, 180, 180]          # 앞 복도 벽에서 방 단위 문을 쓰는 x 끝
FORCED_DOORS = {(0, "B", 80): (126.0, 134.0)}  # 1층 물품 하역실: 뒷문(124..132)과 일직선


def _spans(walls, hi):
    xs = [0.0] + sorted(float(w) for w in walls if w < hi) + [float(hi)]
    return list(zip(xs[:-1], xs[1:]))


def door_plan(k, side):
    """[(x0, x1, 종류)] — 복도 벽에 뚫을 구멍."""
    rng = random.Random(7000 + k * 10 + (0 if side == "F" else 1))
    spans = _spans(FRONT_WALLS[k], FRONT_PLAN_MAX[k]) if side == "F" else _spans(BACK_WALLS[k], W)
    out, prev = [], None
    for a, b in spans:
        if (k, side, int(a)) in FORCED_DOORS:
            x0, x1 = FORCED_DOORS[(k, side, int(a))]; out.append((x0, x1, "R")); prev = "R"; continue
        kind = rng.choice([c for c in "LRMW" if c != prev])
        prev = kind
        lo, hi = a + (T if a == 0 else 0.5), b - (T if b == W else 0.5)
        if kind == "L":
            x0 = lo + 3.0; x1 = x0 + 10.0
        elif kind == "R":
            x1 = hi - 3.0; x0 = x1 - 10.0
        elif kind == "M":
            m = round(((lo + hi) / 2 + rng.uniform(-3, 3)) * 2) / 2; x0, x1 = m - 5.0, m + 5.0
        else:
            w = min(rng.choice([14.0, 18.0, 22.0]), hi - lo - 8.0)
            x0 = rng.uniform(lo + 4.0, hi - 4.0 - w); x0 = round(x0 * 2) / 2; x1 = x0 + w
        out.append((x0, x1, kind))
    return out

OPS = []      # (mat or 0, x0, x1, y0, y1, z0, z1)
STAIR_RAMPS = []


def add(m, x0, x1, y0, y1, z0, z1):
    OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cut(x0, x1, y0, y1, z0, z1):
    add(0, x0, x1, y0, y1, z0, z1)


def ftop(k):            # k 층(0=1층) 바닥 윗면
    return k * FH + 1.0


def flight_x(cx, f):
    return (cx + 1.0, cx + 12.0) if f % 2 == 0 else (cx + 14.0, cx + 25.0)


def _jag(rng, a, b, h_start, h_end, dip=0.0):
    """a→b 구간을 폭 1~4.5 조각으로 나눠 (시작, 폭, 높이) 목록. 높이는 h_start→h_end 로 가며 들쭉날쭉,
    dip 이 있으면 가운데가 깊게 패임. b < a 면 거꾸로 감."""
    out = []
    L = abs(b - a); sgn = 1 if b > a else -1
    t = 0.0; h = h_start
    while t < L - 1e-6:
        w = min(rng.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.5]), L - t)
        if L - t - w < 1.0:
            w = L - t
        u = (t + w / 2) / L
        base = h_start + (h_end - h_start) * u - dip * math.sin(math.pi * u)
        h = max(0.0, round((0.55 * h + 0.45 * base + rng.uniform(-2.5, 2.5)) * 2) / 2)
        if rng.random() < 0.12:
            h = max(0.0, h - rng.choice([3.0, 4.5, 6.0]))
        x = a + sgn * t
        out.append((min(x, x + sgn * w), w, h))
        t += w
    return out


def design(seed=11):
    OPS.clear(); STAIR_RAMPS.clear()
    rng = random.Random(seed)
    # ---------- 바깥벽(난간벽까지) ----------
    for (x0, x1, z0, z1) in ((0, W, 0, T), (0, W, D - T, D), (0, T, T, D - T), (W - T, W, T, D - T)):
        add(EXT, x0, x1, 0, 68, z0, z1)
    # ---------- 바닥판 0..3 + 지붕 4 ----------
    for k in range(5):
        add(SLAB, T, W - T, k * FH, k * FH + 1, T, D - T)
    # ---------- 실내 (층마다) ----------
    for k in range(4):
        y0, y1 = ftop(k), (k + 1) * FH
        def gone(x, z):
            return k >= 2 and x >= COLL[0] - 0.01 and z <= COLL[3] + 0.01
        # 앞 방 칸막이 (lz 2..40)
        for j in range(1, 13):
            x = 20.0 * j
            if (k == 0 and x > 80) or gone(x, 1) or x not in FRONT_WALLS[k]:
                continue
            add(INT, x - 0.5, x + 0.5, y0, y1, T, 40)
        # 앞 복도 벽 lz 40..41 + 방문
        if k == 0:
            add(INT, T, 80, y0, y1, 40, 41)
        else:
            add(INT, T, W - T, y0, y1, 40, 41)
        for j in range(13):
            s = 20.0 * j
            if s < FRONT_PLAN_MAX[k] or (k == 0 and s >= 80):
                continue                                   # 방 단위 문 (아래 door_plan)
            cut(s + 6, s + 14, y0, y0 + 10, 40, 41)
        for (x0d, x1d, _) in door_plan(k, "F"):
            cut(x0d, x1d, y0, y0 + 10, 40, 41)
        # 1층 로비·응급실 기둥, 접수대
        if k == 0:
            for x in (100.0, 140.0, 180.0, 220.0):
                for z in (20.0, 40.5):
                    add(EXT, x - 1.2, x + 1.2, y0, y1, z - 1.2, z + 1.2)
            add(TRIM, 116, 144, y0, y0 + 4, 28, 31)
        # 뒤 복도 벽 lz 105..106 + 뒤 방 (3층은 수술실이라 40 폭)
        add(INT, T, W - T, y0, y1, 105, 106)
        step = 40.0 if k == 2 else 20.0
        n = int(W // step)
        for j in range(1, n):
            if step * j in BACK_WALLS[k]:
                add(INT, step * j - 0.5, step * j + 0.5, y0, y1, 106, D - T)
        for (x0d, x1d, _) in door_plan(k, "B"):
            cut(x0d, x1d, y0, y0 + 10, 105, 106)
        # 가운데 덩어리 lz 57..89 (lx 40..220): 벽 57..58 / 88..89
        for zz in ((57, 58), (88, 89)):
            add(INT, 40, 220, y0, y1, zz[0], zz[1])
        for (a, b) in ((56, 72), (188, 204)):              # 가로 통로
            cut(a, b, y0, y1, 57, 89)
            add(INT, a, a + 1, y0, y1, 58, 88); add(INT, b - 1, b, y0, y1, 58, 88)
        for (a, b) in ((116, 117), (139, 140)):            # 간호사실 옆벽
            add(INT, a, b, y0, y1, 58, 88)
        cut(117, 139, y0, y1, 57, 58)                      # 간호사실 트임 + 카운터
        add(TRIM, 117, 139, y0, y0 + 4, 57, 59)
        for (a, b) in ((44, 52), (90, 98), (166, 174), (208, 216)):   # 창고 방문
            cut(a, b, y0, y0 + 10, 57, 58)
        # 엘리베이터 문 (닫힘, 안으로 0.4 들어감)
        add(METAL, 143, 149, y0, y0 + 10, 88, 88.6)
        cut(143, 149, y0, y0 + 10, 88.6, 89)
    # 엘리베이터 통 (지붕 위 기계실까지)
    add(EXT, 140, 152, 0, 72, 77, 88)
    # ---------- 계단실 ----------
    for cx, top in CORES:
        for xx in ((cx, cx + 1), (cx + 25, cx + 26), (cx + 12, cx + 14)):     # 옆벽 2 + 가운데 칸막이 (1층~지붕)
            add(INT, xx[0], xx[1], 0, 65, 58, 88)
        for f in range(top):
            a, b = flight_x(cx, f)
            y0 = ftop(f)
            cut(a, b, (f + 1) * FH, (f + 1) * FH + 1, 57, 89)               # 위층 바닥판 구멍
            for i in range(16):
                z0 = 57 + 2 * i if f % 2 == 0 else 87 - 2 * i
                add(STAIR, a, b, y0 - 1 if f == 0 else f * FH, y0 + i + 1, z0, z0 + 2)
            yr = ftop(f + 1)
            if f == 3:
                STAIR_RAMPS.append(((a + b) / 2, b - a, y0, 89.0, yr, 57.0))
            elif f % 2 == 0:
                add(TRIM, a, b, yr, yr + 3.5, 56.6, 57)                      # 구멍 가장자리 난간
                STAIR_RAMPS.append(((a + b) / 2, b - a, y0, 57.0, yr, 89.0))
            else:
                add(TRIM, a, b, yr, yr + 3.5, 89, 89.4)
                STAIR_RAMPS.append(((a + b) / 2, b - a, y0, 89.0, yr, 57.0))
    # 옥상 계단탑 (서쪽)
    cx = CORES[0][0]
    for (x0, x1, z0, z1) in ((cx, cx + 26, 57, 58), (cx, cx + 26, 88, 89), (cx, cx + 1, 58, 88), (cx + 25, cx + 26, 58, 88)):
        add(EXT, x0, x1, 65, 80, z0, z1)
    add(EXT, cx, cx + 26, 80, 81, 57, 89)
    a, b = flight_x(cx, 3)
    cut(a, b, 65, 75, 57, 58)
    # ---------- 창 ----------
    def window(face, s0, s1, y0, y1, frames=True, mull=True):
        if face in ("S", "N"):
            z0, z1 = (0, T) if face == "S" else (D - T, D)
            cut(s0, s1, y0, y1, z0, z1)
            out = -0.5 if face == "S" else D + 0.5
            add(TRIM, s0 - 1, s1 + 1, y0 - 0.6, y0, min(z0 if face == "S" else z1, out), max(z0 if face == "S" else z1, out))
            if frames:
                zm0, zm1 = z0 + 0.8, z0 + 1.2
                add(TRIM, s0, s1, y0, y0 + 0.4, zm0, zm1); add(TRIM, s0, s1, y1 - 0.4, y1, zm0, zm1)
                add(TRIM, s0, s0 + 0.4, y0, y1, zm0, zm1); add(TRIM, s1 - 0.4, s1, y0, y1, zm0, zm1)
                if mull:
                    mc = (s0 + s1) / 2
                    add(TRIM, mc - 0.2, mc + 0.2, y0, y1, zm0, zm1)
        else:
            x0, x1 = (0, T) if face == "W" else (W - T, W)
            cut(x0, x1, y0, y1, s0, s1)
            out = -0.5 if face == "W" else W + 0.5
            add(TRIM, min(x0 if face == "W" else x1, out), max(x0 if face == "W" else x1, out), y0 - 0.6, y0, s0 - 1, s1 + 1)
            if frames:
                xm0, xm1 = x0 + 0.8, x0 + 1.2
                add(TRIM, xm0, xm1, y0, y0 + 0.4, s0, s1); add(TRIM, xm0, xm1, y1 - 0.4, y1, s0, s1)
                add(TRIM, xm0, xm1, y0, y1, s0, s0 + 0.4); add(TRIM, xm0, xm1, y0, y1, s1 - 0.4, s1)
                if mull:
                    mc = (s0 + s1) / 2
                    add(TRIM, xm0, xm1, y0, y1, mc - 0.2, mc + 0.2)
    for k in range(4):
        yb = k * FH
        for j in range(13):
            s = 20.0 * j
            fr = rng.random() > 0.2
            # 앞(남)
            if k == 0 and s in (120.0, 200.0):
                pass
            elif k == 3 and s == 120.0:
                pass                                       # 빨간 십자 자리
            elif k == 0 and 80 <= s < 200:
                window("S", s + 3, s + 17, yb + 3, yb + 12, fr)      # 로비 큰 창
            else:
                window("S", s + 4, s + 16, yb + 5, yb + 12, fr)
            # 뒤(북)
            if not (k == 0 and s == 120.0):
                window("N", s + 4, s + 16, yb + 5, yb + 12, rng.random() > 0.2)
        for (a, b) in SIDE_WIN:
            window("W", a, b, yb + 5, yb + 12, rng.random() > 0.2, mull=(b - a) > 11)
            if not (k == 1 and a < 42):                    # 2층 동쪽 앞은 깨진 벽(경사로 입구)
                window("E", a, b, yb + 5, yb + 12, rng.random() > 0.2, mull=(b - a) > 11)
    # 출입구
    cut(122, 138, 1, 12, 0, T)                             # 정문
    cut(204, 216, 1, 13, 0, T)                             # 응급실 (구급차)
    cut(124, 132, 1, 10, D - T, D)                         # 뒷문
    add(TRIM, 114, 146, 0, 1, -4, 0)                       # 정문 앞 단
    add(TRIM, 112, 148, 13, 14, -10, 0)                    # 정문 차양
    add(TRIM, 112, 148, 14, 15, -10, -9.4); add(TRIM, 112, 112.6, 14, 15, -9.4, 0); add(TRIM, 147.4, 148, 14, 15, -9.4, 0)
    for x in (113.0, 145.0):
        add(TRIM, x, x + 2, 0, 13, -9, -7)
    # ---------- 바깥 장식: 받침 띠, 층 띠, 처마, 기둥형 띠(필라스터) ----------
    for (x0, x1, z0, z1) in ((-0.4, W + 0.4, -0.4, 0), (-0.4, W + 0.4, D, D + 0.4), (-0.4, 0, 0, D), (W, W + 0.4, 0, D)):
        add(TRIM, x0, x1, 0, 1.5, z0, z1)
        for k in (1, 2, 3):
            add(TRIM, x0, x1, k * FH - 0.6, k * FH + 0.6, z0, z1)
        add(TRIM, x0 * 2 if x0 < 0 else x0, x1 if x1 <= W else W + 0.8, 64, 65.2,
            z0 * 2 if z0 < 0 else z0, z1 if z1 <= D else D + 0.8)
    for x in (40.0, 80.0, 160.0, 200.0, 240.0):
        add(TRIM, x - 1.5, x + 1.5, 0, 68, -0.6, 0)
        add(TRIM, x - 1.5, x + 1.5, 0, 68, D, D + 0.6)
    for z in (40.5, 88.5):
        add(TRIM, -0.6, 0, 0, 68, z - 1.5, z + 1.5)
        add(TRIM, W, W + 0.6, 0, 68, z - 1.5, z + 1.5)
    for (x0, x1, z0, z1) in ((-0.6, 3, -0.6, 3), (W - 3, W + 0.6, -0.6, 3), (-0.6, 3, D - 3, D + 0.6), (W - 3, W + 0.6, D - 3, D + 0.6)):
        add(TRIM, x0, x1, 0, 68, z0, z1)
    # 난간벽 머리
    for (x0, x1, z0, z1) in ((-0.3, W + 0.3, -0.3, T + 0.3), (-0.3, W + 0.3, D - T - 0.3, D + 0.3), (-0.3, T + 0.3, T + 0.3, D - T - 0.3), (W - T - 0.3, W + 0.3, T + 0.3, D - T - 0.3)):
        add(TRIM, x0, x1, 68, 68.6, z0, z1)
    # 문 앞 받침 띠 턱 없애기
    cut(122, 138, 1, 1.5, -0.4, 0); cut(204, 216, 1, 1.5, -0.4, 0); cut(124, 132, 1, 1.5, D, D + 0.4)
    # 빨간 십자 + 바탕판 (앞, 4층 가운데)
    add(TRIM, 120.5, 139.5, 48.5, 63.5, -0.3, 0)
    add(SIGN, 127, 133, 50, 62, -0.9, -0.3); add(SIGN, 123, 137, 53, 59, -0.9, -0.3)
    # 옥상 실외기·물탱크(상자)
    for (x, z) in ((70.0, 30.0), (90.0, 30.0), (170.0, 110.0), (190.0, 110.0)):
        add(METAL, x, x + 8, 65, 69, z, z + 5)
    add(EXT, 96, 112, 65, 66, 96, 112); add(METAL, 97, 111, 66, 76, 97, 111)
    # ---------- 2층 동쪽 깨진 벽 (잔해 경사로 입구) ----------
    cut(W - T, W + 1, 17, 34, 8, 42)
    for z, w, h in _jag(rng, 8.0, 42.0, 7.0, 7.0, dip=6.0):
        if h > 0.4:
            add(EXT, W - T, W, 17, 17 + h, z, z + w)

    # ---------- 남동 모서리 무너짐 ----------
    x0c, x1c, z0c, z1c = COLL
    cut(x0c, W + 1, 32, 82, -2, z1c)
    # 앞벽·동쪽 벽 남은 부분: 폭이 제각각인 조각으로 높이가 오르내리며 모서리로 갈수록 낮아짐 (톱니처럼 고르지 않게)
    for x, w, h in _jag(rng, x0c, W, 12.0, 0.0):
        add(EXT, x, x + w, 32, 32 + h, 0, T)
    for z, w, h in _jag(rng, z1c, 0.0, 12.0, 0.0):
        add(EXT, W - T, W, 32, 32 + h, z, z + w)
    for k in (2, 3, 4):                                    # 바닥판 가장자리 들쭉날쭉 (폭·깊이 제각각)
        y = k * FH
        for z, w, d in _jag(rng, T, z1c, 3.0, 3.0):
            d = min(d, 7.0)
            if d >= 0.5 and not (z + w > 38 and z < 44):     # 복도 벽 밑은 남김
                cut(x0c - d, x0c, y, y + 1, z, z + w)
        for x, w, d in _jag(rng, x0c, W - T, 3.0, 3.0):
            d = min(d, 4.5)
            if d >= 0.5:
                cut(x, x + w, y, y + 1, z1c, z1c + d)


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


def _inside(cx, cy, cz):
    ins = (cx > T - 0.01) & (cx < W - T + 0.01) & (cz > T - 0.01) & (cz < D - T + 0.01) & (cy < 64.0)
    coll = (cx > COLL[0]) & (cz < COLL[3] + 6) & (cy > 32.0)
    return ins & ~coll


def _face_mat(cell, sign_axis, cx, cy, cz, plane_y=None):
    """cell: 2D 칸 재질, sign_axis: 0..5 (+x,-x,+y,-y,+z,-z). 빈 이웃 칸 중심(cx,cy,cz)."""
    out = np.zeros(cell.shape, dtype=np.int32)
    ins = _inside(cx, cy, cz)
    up, down = sign_axis == 2, sign_axis == 3
    out[cell == TRIM] = F_TRIM
    out[cell == METAL] = F_METAL
    out[cell == SIGN] = F_SIGN
    out[cell == INT] = F_PLASTER
    e = cell == EXT
    if up:
        out[e] = F_EXT
    else:
        out[e & ins] = F_PLASTER; out[e & ~ins] = F_EXT
    s = (cell == SLAB) | (cell == STAIR)
    if up:
        roof = np.broadcast_to(cy, cell.shape) > 64.5
        out[s & roof] = F_ROOF; out[s & ~roof] = F_FLOOR
    elif down:
        out[s] = F_PLASTER
    else:
        out[s] = F_EXT
    return out


def _runs(K):
    """2D 키 배열 → 사각형 (u0,u1,v0,v1,key). 같은 키 줄을 아래로 이어 붙임."""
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


def _floor_idx(y):
    return int(min(max(math.floor((y - 0.5) / FH), 0), 4))


def faces_from_grid(xs, ys, zs, A):
    quads = []      # (pts[4] design coords, normal tuple, fmat, floor)
    cx = (xs[:-1] + xs[1:]) / 2; cy = (ys[:-1] + ys[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2
    nx, ny, nz = A.shape
    P = np.zeros((nx + 2, ny + 2, nz + 2), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = A
    BIG = 1e6
    def nbc(arr, i):    # 패딩 인덱스 i 의 칸 중심 (바깥이면 먼 값)
        return arr[i - 1] if 1 <= i <= len(arr) else (-BIG if i < 1 else BIG)
    for axis in range(3):
        ncut = A.shape[axis] + 1
        cuts = (xs, ys, zs)[axis]
        for p in range(ncut):
            if axis == 0:
                L, R = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, R = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, R = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            plus = (L != 0) & (R == 0)       # 면 방향 +axis, 재질 = L
            minus = (L == 0) & (R != 0)      # 면 방향 -axis, 재질 = R
            if not plus.any() and not minus.any():
                continue
            c = cuts[p]
            # 2D 칸 중심 (u,v) 와 빈 이웃 중심
            for sgn, mask, cell, nb_i in ((+1, plus, L, p + 1), (-1, minus, R, p)):
                if not mask.any():
                    continue
                if axis == 1 and sgn == -1 and abs(c) < 1e-6:
                    continue                   # 땅에 닿은 밑면은 만들지 않음
                cellm = np.where(mask, cell, 0)
                if axis == 0:
                    ex = nbc(cx, nb_i); ey = cy[:, None]; ez = cz[None, :]
                    FL = np.array([_floor_idx(y) for y in cy])[:, None] * np.ones((1, nz), int)
                elif axis == 1:
                    ex = cx[:, None]; ey = nbc(cy, nb_i); ez = cz[None, :]
                    FL = np.full((nx, nz), _floor_idx(c + (0.5 if sgn > 0 else -0.5)), int)
                else:
                    ex = cx[:, None]; ey = cy[None, :]; ez = nbc(cz, nb_i)
                    FL = np.ones((nx, 1), int) * np.array([_floor_idx(y) for y in cy])[None, :]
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
        P = [(R(p[0]), R(p[1]), R(p[2])) for p in pts]
        poly = []
        for i in range(4):
            a, b = P[i], P[(i + 1) % 4]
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


def _to_blender(p):
    return Vector((130.0 - p[0], 65.0 - p[2], p[1]))


def plaster_shift(ax, plane, sign):
    """실내벽(HM_plaster 세로 면) 평면마다 텍스처 가로 시작 위치·좌우 뒤집기 (2026-12-08, 벽 무늬 반복 숨김).
    ax = Blender 법선 축(0 x / 1 y), plane = 그 축 좌표, sign = 법선 부호. 같은 평면(긴 복도 벽)은 이어지고 평면끼리는 엇갈림.
    → (offset 0..1, flip ±1). u' = flip·u + offset."""
    r = random.Random((ax * 1000003 + int(round(plane * 20)) * 7 + (1 if sign > 0 else 0)) * 2654435761 % 4294967296)
    return r.random(), r.choice((1, -1))


def build_hospital(seed=11):
    design(seed)
    xs, ys, zs, A = _grid()
    quads = faces_from_grid(xs, ys, zs, A)
    polys = _fix_tjunctions(quads)
    col = bpy.data.collections.get("HospitalMain")
    if col is None:
        col = bpy.data.collections.new("HospitalMain"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        if o.name.startswith("HospitalMain_F"):                # 덩굴·잔해·철근은 그대로 둠
            bpy.data.objects.remove(o, do_unlink=True)
    groups = {}
    for poly, nrm, fm, fl in polys:
        if fm == F_PLASTER and nrm[1] < 0:
            fm = 8                                             # 천장
        groups.setdefault((fl, fm), []).append((poly, nrm))
    tris = 0; obs = []
    for (fl, fm), lst in sorted(groups.items()):
        name = "HospitalMain_F%d_%s" % (fl + 1, FMATS[fm][3:])
        mname = FMATS[fm]; su, sv = UVS[mname]
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        vmap = {}
        def V(p):
            v = vmap.get(p)
            if v is None:
                v = bm.verts.new(_to_blender(p)); vmap[p] = v
            return v
        for poly, nrm in lst:
            bv = [_to_blender(p) for p in poly]
            # Newell 법선으로 감는 방향 확인
            nw = Vector((0, 0, 0))
            for i in range(len(bv)):
                a, b = bv[i], bv[(i + 1) % len(bv)]
                nw += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            want = _to_blender(nrm) - _to_blender((0, 0, 0))
            seq = poly if nw.dot(want) > 0 else poly[::-1]
            try:
                f = bm.faces.new([V(p) for p in seq])
            except ValueError:
                continue
            ax = max(range(3), key=lambda i: abs(want[i]))
            for lp in f.loops:
                c = lp.vert.co
                u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
                lp[uv].uv = (u / su, v / sv)
            if mname == "HM_plaster" and ax != 2:
                off, fl_ = plaster_shift(ax, bv[0][ax], want[ax])
                for lp in f.loops:
                    lp[uv].uv = (fl_ * lp[uv].uv[0] + off, lp[uv].uv[1])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        m = bpy.data.materials.get("M_" + mname) or bpy.data.materials.new("M_" + mname)
        c = RGB[mname]; m.diffuse_color = (c[0], c[1], c[2], 1)
        ob.data.materials.append(m)
        t = sum(len(p.vertices) - 2 for p in me.polygons); tris += t
        obs.append("%s %d" % (name, t))
    return "grid %s, quads %d, objects %d, tris %d\n%s" % (A.shape, len(quads), len(obs), tris, ", ".join(obs))


# ---------------- 충돌 상자 ----------------
def colliders():
    xs, ys, zs, A = _grid()
    # 띠·창틀·필라스터 같은 얇은 장식(TRIM)은 빼서 상자 수를 줄임. 걷거나 막아야 하는 TRIM(난간·카운터·정문 단·차양)은 아래에서 따로 넣음.
    S = np.isin(A, (EXT, SLAB, INT, METAL))
    used = np.zeros_like(S)
    boxes = []
    nx, ny, nz = S.shape
    free = S & ~used
    for i, j, k in np.argwhere(S):
        if used[i, j, k]:
            continue
        k1 = k + 1
        while k1 < nz and S[i, j, k1] and not used[i, j, k1]:
            k1 += 1
        i1 = i + 1
        while i1 < nx and S[i1, j, k:k1].all() and not used[i1, j, k:k1].any():
            i1 += 1
        j1 = j + 1
        while j1 < ny and S[i:i1, j1, k:k1].all() and not used[i:i1, j1, k:k1].any():
            j1 += 1
        used[i:i1, j:j1, k:k1] = True
        boxes.append((xs[i], xs[i1], ys[j], ys[j1], zs[k], zs[k1]))
    for (m, x0, x1, y0, y1, z0, z1) in OPS:
        if m == TRIM and (y1 - y0 >= 3.4 and min(x1 - x0, z1 - z0) <= 0.45 and max(x1 - x0, z1 - z0) >= 10)                 or (m == TRIM and min(x1 - x0, z1 - z0) >= 1.9 and y1 - y0 <= 4.5):
            boxes.append((x0, x1, y0, y1, z0, z1))   # 계단 구멍 난간 / 카운터·접수대·정문 단·차양
    out = []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        if min(sx, sy, sz) < 0.3:
            continue                                   # 아주 얇은 창틀 등은 충돌 없음
        rx, ry, rz = (x0 + x1) / 2 - 130.0, (y0 + y1) / 2, 65.0 - (z0 + z1) / 2
        out.append("%g,%g,%g,%g,%g,%g" % (round(rx, 3), round(ry, 3), round(rz, 3), round(sx, 3), round(sy, 3), round(sz, 3)))
    ramps = []
    for (xc, w, y0, za, y1, zb) in STAIR_RAMPS:
        ramps.append("%g,%g,%g,%g,%g,%g,%g" % (xc - 130.0, y0, 65.0 - za, y1, 65.0 - zb, w, 0))
    return out, ramps
