# 사무실 빌딩 (2026-12-09, Blender, exec → build_office())
# 먼저 hospital_props.py · map_overgrowth.py · coplanar_check.py · pharmacy_build.py · cafe_build.py 를 exec 해 둘 것
# **백그라운드 Blender 로 돌릴 것**: blender -b --factory-startup --python <러너>.
# 결정(사용자): 골목 위 필로티 통로 · 정전된 채 버려짐 · 콘크리트 + 띠창 · 칸막이 사무실+회의실+로비+서버실+임원실+옥상.
# 블록아웃 Workspace.Office_Blockout 과 같은 배치 (docs/zones/Town_이어서할일.md 0-13).
# 좌표: 로컬 (lx 동쪽, ly 위, lz 남쪽) = 월드 − (−646.59, 0.5, 100). 몸통 x −110..110, z −65..65. Blender = (−lx, lz, ly).
#   Roblox 모델 원점 = 월드 (−646.59, 0.5, 100), 회전 없음. 북쪽 = z 작은 쪽(-Z).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

OF_ORIGIN = (-646.59, 0.5, 100.0)
CF_ORIGIN = OF_ORIGIN
PH_ORIGIN = OF_ORIGIN

# 층 높이 (로컬 y, 블록아웃 기준)
FT   = 0.3        # 1층 슬래브 위
F2   = 16.0       # 2층 슬래브 밑 = 1층 천장 (블록아웃 F2 바닥 윗면 16.8 → 슬래브 0.8)
F2T  = 16.8       # 2층 슬래브 위
F3   = 32.0
F3T  = 32.8
F4   = 48.0
F4T  = 48.8
F5   = 64.0
F5T  = 64.8
RB   = 80.0       # 옥상 슬래브 밑
RT   = 80.8       # 옥상 슬래브 위
PT   = 84.0       # 난간벽 위
SLAB_T = 0.8

# 건물 범위 (블록아웃: 220×130, lx −110..110, lz −65..65)
X0, X1 = -110.0, 110.0
Z0, Z1 = -65.0, 65.0
WALL_T = 1.0      # 바깥벽 두께

# 재질 번호
EXT, TRIM, SLAB, INT, METAL, STAIR, GLASS_M, CEIL, ROOF = 1, 2, 3, 4, 5, 6, 7, 8, 9

PMAT_RGB = {
    "ext":    (0.60, 0.59, 0.56),   # 콘크리트 외벽 (짙은 회색)
    "trim":   (0.68, 0.67, 0.64),   # 띠·창틀
    "floor":  (0.65, 0.63, 0.60),   # 사무실 타일 바닥
    "ofloor": (0.42, 0.40, 0.38),   # 로비 짙은 타일
    "plaster":(0.82, 0.81, 0.78),   # 실내 벽
    "ceil":   (0.80, 0.80, 0.78),   # 천장판
    "roof":   (0.40, 0.40, 0.40),   # 옥상 콘크리트
    "metal":  (0.52, 0.53, 0.54),   # 금속 프레임·계단 난간
    "glass":  (0.65, 0.76, 0.80),   # 유리 (반투명)
    "stair":  (0.48, 0.47, 0.46),   # 계단 디딤판
    "dark":   (0.10, 0.10, 0.11),   # 어두운 소품
    "steel":  (0.60, 0.61, 0.62),   # 스테인리스·엘리베이터
    "wood":   (0.48, 0.34, 0.22),   # 나무 가구
    "fabric": (0.22, 0.24, 0.32),   # 의자 패브릭
    "lamp":   (0.92, 0.92, 0.88),   # 천장등
    "rubber": (0.18, 0.18, 0.18),   # 고무·케이블 트레이
    "screen": (0.08, 0.08, 0.10),   # 꺼진 모니터
    "paper":  (0.84, 0.83, 0.78),   # 종이·서류
    "box":    (0.60, 0.50, 0.36),   # 종이 박스
    "tile":   (0.55, 0.52, 0.50),   # 화장실 타일
    "server": (0.25, 0.26, 0.28),   # 서버 랙
}
UVSC = {
    "ext":    (8.0, 8.0),
    "trim":   (6.0, 6.0),
    "floor":  (8.0, 8.0),
    "ofloor": (8.0, 8.0),
    "plaster":(8.0, 8.0),
    "ceil":   (8.0, 8.0),
    "roof":   (16.0, 16.0),
    "metal":  (6.0, 6.0),
    "stair":  (4.0, 4.0),
    "tile":   (4.0, 4.0),
}

PCOLS = []     # (월드 cx,cy,cz, sx,sy,sz)  — 상자 충돌
RAMPS = []     # (월드 x0,y0,z0, x1,y1,z1, 폭)  — 경사 충돌
TILTS = []     # 비직교 충돌 (현재 없음)

# 격자 OPS (pharmacy_build.py 의 OPS/add/cut 를 여기서 덮어씌움)
OPS = []
GLASS = []


def add(m, x0, x1, y0, y1, z0, z1):
    OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cut(x0, x1, y0, y1, z0, z1):
    add(0, x0, x1, y0, y1, z0, z1)


def W(p):
    """로컬 → 월드 튜플."""
    return (OF_ORIGIN[0] + p[0], OF_ORIGIN[1] + p[1], OF_ORIGIN[2] + p[2])


# ───────────────────────────────────────────────────────────
# 띠창 패턴: 층마다 y0=층바닥+3, y1=층바닥+11, 24 간격마다 22 폭 창 + 2 기둥
# ───────────────────────────────────────────────────────────
# 띠창 열 위치 (동서 방향 = lx 기준, 남북 방향 = lz 기준)
# 기둥 위치: X0+1부터 24 간격 → X0+1, X0+25, ...  / Z 방향도 같은 방식
def _strip_win_positions(a, b, step=24.0, win=22.0):
    """a..b 범위를 step 으로 나눠 창 구간 [(u0,u1),...] 반환."""
    pos = []
    u = a
    while u + win <= b:
        pos.append((u, u + win))
        u += step
    return pos


FLOORS = [FT, F2T, F3T, F4T, F5T]            # 각 층 슬래브 위 (띠창 y0 기준)
WIN_BOT_OFF = 3.0                              # 슬래브 위에서 창 시작
WIN_TOP_OFF = 11.0                             # 슬래브 위에서 창 끝
WIN_H = (WIN_BOT_OFF, WIN_TOP_OFF)
FLOOR_H = 16.0                                 # 층 높이

# 필로티 통로 (골목 쪽, lx 116..130, 모든 층)
PILOTI_X = (116.0, 130.0)
PILOTI_DOORS = [
    ("W", PILOTI_X[0], (-5.0, 5.0)),   # 로비 쪽 (lz ≈ −45..−35 블록아웃: lz 20..30 → 로컬 lz offset)
    ("W", PILOTI_X[0], (43.0, 51.0)),  # 남쪽 복도 쪽
    ("E", PILOTI_X[1], (-10.0, 0.0)),  # 식당 쪽
    ("E", PILOTI_X[1], (39.0, 47.0)),  # 하역장 쪽
]

# 엘리베이터 칸 (lx 60..106, lz 64..78 → 로컬 −46..−22, 위치 블록아웃 lz 64 = 로컬 z −1?)
# 블록아웃 로컬 좌표: lx 는 서→동(+), lz 는 북→남(+)
# 모델 원점: 월드 x=−646.59, z=100 → lx=0 이 월드 x=−646.59, lz=0 이 월드 z=100
# 블록아웃 lx 60..106 = 월드 x=−646.59+60..−646.59+106 → 모델 로컬 x 60..106 → Blender x = −lx = −60..−106
# 블록아웃 lz 64..78 = 로컬 z = lz−65 = −1..13  (z0=−65 offset 적용)

# 계단 (서쪽, 블록아웃 lx 9..31, lz 46..88)
W_STAIR = (-100.0, -78.0, -19.0, 23.0)   # (x0, x1, z0, z1) 계단칸 로컬

# 계단 (동쪽, 블록아웃 lx 189..211, lz 46..88 → 로컬 x 79..101)
E_STAIR = (79.0, 101.0, -19.0, 23.0)

# 아트리움 구멍 (2층 바닥, 블록아웃 lx 40..110, lz 6..44 → 로컬 x −70..0, z −59..−21)
ATRIUM = (-70.0, 0.0, -59.0, -21.0)


def design():
    """사무실 빌딩 형상 — 격자(add/cut) + 창·문."""
    OPS.clear()
    rng = random.Random(7)

    # ── 1층 슬래브 ──────────────────────────────────────────
    add(SLAB, X0, X1, 0.0, FT, Z0, Z1)

    # ── 외벽 (콘크리트) ─────────────────────────────────────
    # 남·북 벽
    add(EXT, X0, X1, FT, RT, Z0, Z0 + WALL_T)
    add(EXT, X0, X1, FT, RT, Z1 - WALL_T, Z1)
    # 서·동 벽
    add(EXT, X0, X0 + WALL_T, FT, RT, Z0 + WALL_T, Z1 - WALL_T)
    add(EXT, X1 - WALL_T, X1, FT, RT, Z0 + WALL_T, Z1 - WALL_T)

    # ── 각 층 슬래브 ─────────────────────────────────────────
    for fb in (F2T, F3T, F4T, F5T, RT):
        add(SLAB, X0 + WALL_T, X1 - WALL_T, fb - SLAB_T, fb, Z0 + WALL_T, Z1 - WALL_T)
    # 2층 아트리움 구멍
    cut(ATRIUM[0], ATRIUM[1], F2T - SLAB_T - 0.1, F2T + 0.1, ATRIUM[2], ATRIUM[3])

    # ── 옥상 난간벽 ──────────────────────────────────────────
    add(EXT, X0, X1, RT, PT, Z0, Z0 + WALL_T + 0.2)
    add(EXT, X0, X1, RT, PT, Z1 - WALL_T - 0.2, Z1)
    add(EXT, X0, X0 + WALL_T + 0.2, RT, PT, Z0 + WALL_T, Z1 - WALL_T)
    add(EXT, X1 - WALL_T - 0.2, X1, RT, PT, Z0 + WALL_T, Z1 - WALL_T)

    # ── 외벽 수평 띠 (굽돌 · 처마띠 · 갓돌) ──────────────────
    # 굽돌 (1층 바닥 띠)
    ring(TRIM, 0.0, 1.0, 0.25, 0.4)
    # 각 층 슬래브 아래 띠 (창 위)
    for fb in (F2, F3, F4, F5, RB):
        ring(TRIM, fb - 1.2, fb, 0.25, 0.4)
    # 처마 띠
    ring(TRIM, RT - 0.5, RT + 0.2, 0.25, 0.4)
    # 갓돌
    ring(TRIM, PT, PT + 0.3, 0.15, 1.15)

    # ── 띠창 (남·북·서·동, 모든 층) ─────────────────────────
    # 남·북 방향 창 열 (lx 기준)
    win_x = _strip_win_positions(X0 + 1.0, X1 - 1.0, step=24.0, win=22.0)
    # 동·서 방향 창 열 (lz 기준)
    win_z = _strip_win_positions(Z0 + 1.0, Z1 - 1.0, step=24.0, win=22.0)

    for i, fb in enumerate(FLOORS):
        y0 = fb + WIN_BOT_OFF
        y1 = fb + WIN_TOP_OFF
        # 남쪽 (Z0 면)
        for (a, b) in win_x:
            win_rect("S", a, b, y0, y1, mull=True)
            br = rng.random() < 0.5
            GLASS.append(("S", a + 0.3, (a + b) / 2 - 0.15, y0 + 0.3, y1 - 0.3, br))
            GLASS.append(("S", (a + b) / 2 + 0.15, b - 0.3, y0 + 0.3, y1 - 0.3, rng.random() < 0.4))
        # 북쪽 (Z1 면)
        for (a, b) in win_x:
            win_rect("N", a, b, y0, y1, mull=True)
            br = rng.random() < 0.4
            GLASS.append(("N", a + 0.3, (a + b) / 2 - 0.15, y0 + 0.3, y1 - 0.3, br))
            GLASS.append(("N", (a + b) / 2 + 0.15, b - 0.3, y0 + 0.3, y1 - 0.3, rng.random() < 0.3))
        # 서쪽 (X0 면)
        for (a, b) in win_z:
            win_rect("W", a, b, y0, y1, mull=True)
            GLASS.append(("W", a + 0.3, (a + b) / 2 - 0.15, y0 + 0.3, y1 - 0.3, rng.random() < 0.4))
            GLASS.append(("W", (a + b) / 2 + 0.15, b - 0.3, y0 + 0.3, y1 - 0.3, rng.random() < 0.3))
        # 동쪽 (X1 면)
        for (a, b) in win_z:
            win_rect("E", a, b, y0, y1, mull=True)
            GLASS.append(("E", a + 0.3, (a + b) / 2 - 0.15, y0 + 0.3, y1 - 0.3, rng.random() < 0.4))
            GLASS.append(("E", (a + b) / 2 + 0.15, b - 0.3, y0 + 0.3, y1 - 0.3, rng.random() < 0.3))

    # ── 필로티 통로 (1층, 동쪽 벽 lx 116..130 구간 열기) ──────
    # 통로 높이 = 2층 슬래브 밑 (F2 = 16.0), 블록아웃 lx 116..130
    # 로컬: x 6..20 (lx−110+WALL_T ≈ X0+WALL_T 에서 offset 116-110=6), 실제로 lx=116 → 로컬 x=116−110=6
    # 그냥 lx 그대로: X0=−110, lx=0이 모델 원점 → 로컬 lx=lx
    # 로컬 x 6..20 (lx 116..130 → x = lx−OF_ORIGIN[0]+OF_ORIGIN[0] 이 아니라 그냥 lx−110+0 = lx−110)
    # 아, 좌표 체계: 로컬 lx=0이 월드 −646.59 → 모델 로컬 x = lx (블록아웃 lx = 로컬 x)
    # 그러므로 필로티: 로컬 x = 6..20 (lx 116..130 에서 lx=0 기준 → x = lx−(−110) = lx+110? 아니다)
    # 모델 원점이 월드(−646.59, 0.5, 100)이고 블록아웃에서 lx=0은 서쪽 끝(X0=−110) 아님
    # 블록아웃: 월드 x = −673..−530.59 ÷ −516.59..−365 → 건물 범위 −673..−365 폭 308 → 중심 −519
    # 모델 원점 −646.59, 건물 로컬 x −110..110(폭 220) → 월드 x = −646.59−110..−646.59+110 = −756.59..−536.59
    # 이게 블록아웃 −673..−365 와 맞지 않음. 다시 계산:
    # 블록아웃 lx 0..220 범위, 월드 x = −673+lx (서쪽 −673, 동쪽 −673+220=−453)
    # 모델 원점 −646.59: 로컬 lx = 월드 x − (−646.59) = 월드 x + 646.59
    # 필로티: 블록아웃 lx 116..130 → 월드 x = −673+116..−673+130 = −557..−543
    #   → 로컬 lx = −557+646.59..−543+646.59 = 89.59..103.59 ≈ 90..104
    # Z: 블록아웃 lz 0..130, 월드 z = 40+lz → 모델 원점 z=100 → 로컬 lz = 월드 z−100 = 40+lz−100 = lz−60
    # 건물 범위 lz 0..130 → 로컬 z = −60..70

    # 좌표 재정의 (블록아웃 lx,lz 로부터 로컬 계산)
    WX0 = -673.0   # 블록아웃 서쪽 월드 x
    WZ0 = 40.0     # 블록아웃 북쪽 월드 z
    OX = OF_ORIGIN[0]   # −646.59
    OZ = OF_ORIGIN[2]   # 100.0
    def lx2x(lx):  return lx + WX0 - OX    # 블록아웃 lx → 로컬 x
    def lz2z(lz):  return lz + WZ0 - OZ    # 블록아웃 lz → 로컬 z

    # 건물 실제 범위 재정의
    BX0 = lx2x(0);    BX1 = lx2x(220)   # ≈ −26.41 .. 193.59
    BZ0 = lz2z(0);    BZ1 = lz2z(130)   # ≈ −60.0  .. 70.0

    # (참고 수치 출력)
    print(f"[office] 로컬 범위 x {BX0:.2f}..{BX1:.2f}  z {BZ0:.2f}..{BZ1:.2f}")
    print(f"[office] 필로티 lx116..130 → 로컬 x {lx2x(116):.2f}..{lx2x(130):.2f}")

    # ── 필로티 통로 열기 (동쪽 벽 lx 116..130) ────────────────
    px0, px1 = lx2x(116), lx2x(130)
    # 통로 높이 = 2층 슬래브 밑 y = F2 = 16.0
    cut(px0 - 0.1, px1 + 0.1, FT - 0.1, F2 + 0.1, BZ0 - 0.5, BZ1 + 0.5)

    # ── 필로티 통로 문 (로비↔통로, 복도↔통로, 식당↔통로, 하역장↔통로) ──
    # 로비 쪽 (서쪽 통로 벽, lx=116, lz 20..30)
    cut(px0 - 0.5, px0 + 1.5, FT - 0.1, 10.5, lz2z(20), lz2z(30))
    # 남쪽 복도 쪽 (서쪽 통로 벽, lz 88..96)
    cut(px0 - 0.5, px0 + 1.5, FT - 0.1, 10.5, lz2z(88), lz2z(96))
    # 식당 쪽 (동쪽 통로 벽, lx=130, lz 16..26)
    cut(px1 - 1.5, px1 + 0.5, FT - 0.1, 10.5, lz2z(16), lz2z(26))
    # 하역장 쪽 (동쪽 통로 벽, lz 104..112)
    cut(px1 - 1.5, px1 + 0.5, FT - 0.1, 10.5, lz2z(104), lz2z(112))

    # ── 1층 정면 로비 유리 (북쪽 면 lz 0, lx 36..114) ──────────
    lobby_x0 = lx2x(36);  lobby_x1 = lx2x(114)
    lobby_door_a = lx2x(62); lobby_door_b = lx2x(98)
    cutw("N", lobby_x0, lobby_x1, FT, F2 - 1.0, 0.0, 0.3)   # 로비 유리 구멍
    # 기둥 5개 (문 양옆 포함)
    for ux in (lx2x(36), lx2x(55), lx2x(75), lx2x(95), lx2x(114)):
        addw(TRIM, "N", ux - 0.8, ux + 0.8, FT, F2, 0.0, 0.3)
    door_rect("N", lobby_door_a, lobby_door_b, 10.0)
    # 로비 유리 (문 양옆, 깨진 비율 높음)
    for (a, b) in ((lobby_x0, lobby_door_a - 0.5), (lobby_door_b + 0.5, lobby_x1)):
        GLASS.append(("N", a + 0.3, b - 0.3, FT + 0.3, F2 - 1.3, rng.random() < 0.6))

    # ── 차양 (정문 위, 로비 유리 위) ───────────────────────────
    addw(TRIM, "N", lx2x(62), lx2x(98), 13.5, 14.0, 0.0, 3.0)  # 차양 판

    # ── 출입구 (서계단 → 외부, lx 0 근처) ───────────────────────
    door_rect("N", lx2x(2), lx2x(14), 9.3)   # 경비실 출입문

    # ── 옥상 계단실 (lx 58..108, lz 62..80) ────────────────────
    hx0, hx1 = lx2x(58), lx2x(108)
    hz0, hz1 = lz2z(62), lz2z(80)
    add(EXT, hx0, hx1, RT, RT + 9.0, hz0, hz1)
    cut(hx0 - 0.1, hx1 + 0.1, RT - 0.1, RT + 9.1, hz0 - 0.1, hz0 + 1.1)  # 남쪽 문

    # ── 충돌 박스 등록 ────────────────────────────────────────
    # 각 층 내부 (슬래브 충돌은 메시로 처리, 벽·기둥만 추가)
    # 계단칸 서쪽
    sx0 = lx2x(9); sx1 = lx2x(31); sz0 = lz2z(46); sz1 = lz2z(88)
    col_box((sx0+sx1)/2, (FT+RT)/2, (sz0+sz1)/2, sx1-sx0, RT-FT, sz1-sz0)
    # 계단칸 동쪽
    ex0 = lx2x(189); ex1 = lx2x(211)
    col_box((ex0+ex1)/2, (FT+RT)/2, (sz0+sz1)/2, ex1-ex0, RT-FT, sz1-sz0)

    return lx2x, lz2z  # 좌표 변환 함수 반환 (칸막이·소품에서 사용)


def _stairs_west(lx2x, lz2z):
    """서쪽 계단 (lx 9..31, lz 46..88, 1층→옥상)."""
    # 블록아웃: 줄 A lx 10..19.5, 줄 B lx 20.5..30 / lz 54..80 경사, 참 lz 47..54·80..87
    # 짝수층: 줄 B 남→북, 홀수층: 줄 A 북→남
    # 계단 경사판 (각 런)
    runs = []
    for i, (fb, ft2) in enumerate(zip(
            [FT, F2T, F3T, F4T, F5T],
            [F2T, F3T, F4T, F5T, RT])):
        # 줄 A (북→남, lz 54→80, lx 10..19.5)
        ax0, ax1 = lx2x(10), lx2x(19.5)
        az0, az1 = lz2z(54), lz2z(80)
        y0, y1 = fb + 0.3, ft2
        ramp_col((ax0, y0, az0), (ax0, y1, az1), ax1 - ax0)
        runs.append(("stair", ax0, ax1, az0, az1, y0, y1))
        # 줄 B (남→북, lz 80→54, lx 20.5..30)
        bx0, bx1 = lx2x(20.5), lx2x(30)
        ramp_col((bx0, y0, az1), (bx0, y1, az0), bx1 - bx0)
        runs.append(("stair", bx0, bx1, az1, az0, y0, y1))
    return runs


def _stairs_east(lx2x, lz2z):
    """동쪽 계단 (lx 189..211, lz 46..88, 1층→5층)."""
    runs = []
    for i, (fb, ft2) in enumerate(zip(
            [FT, F2T, F3T, F4T],
            [F2T, F3T, F4T, F5T])):
        ax0, ax1 = lx2x(195), lx2x(205)
        az0, az1 = lz2z(54), lz2z(80)
        y0, y1 = fb + 0.3, ft2
        ramp_col((ax0, y0, az0), (ax0, y1, az1), ax1 - ax0)
        runs.append(("stair", ax0, ax1, az0, az1, y0, y1))
    return runs


def ramp_col(p0, p1, w):
    a, b = W(p0), W(p1)
    RAMPS.append(a + b + (w,))


def col_box(cx, cy, cz, sx, sy, sz):
    PCOLS.append(W((cx, cy, cz)) + (sx, sy, sz))


def build_office(seed=11):
    """사무실 빌딩 메시 생성 (격자 → Blender 오브젝트)."""
    global OPS, GLASS
    OPS = []
    GLASS = []
    PCOLS.clear()
    RAMPS.clear()

    lx2x, lz2z = design()
    stair_w = _stairs_west(lx2x, lz2z)
    stair_e = _stairs_east(lx2x, lz2z)

    # ── 격자 → 메시 ────────────────────────────────────────
    PA = PAcc()
    xs, ys, zs, G = shell_to_acc(PA)   # pharmacy_build 의 격자 처리 함수

    # ── 계단 경사판 ─────────────────────────────────────────
    for (kind, x0, x1, z0r, z1r, y0, y1) in stair_w + stair_e:
        # 경사판 메시 (상자 Ramp 형태)
        w = x1 - x0
        h = y1 - y0
        d = abs(z1r - z0r)
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        cz = (z0r + z1r) / 2
        # 단순 쐐기(Ramp): pbox 로 등록
        RAMPS.append(W((cx, cy, cz)) + W((cx, cy, z1r)) + (w,))

    # ── 소품 (PAcc 에 등록) ──────────────────────────────
    A = Acc(); A.rng = random.Random(seed + 1)
    acc_to_pacc(A, PA)

    # ── 컬렉션 → Blender 오브젝트 생성 ─────────────────
    col = bpy.data.collections.get("Office")
    if col is None:
        col = bpy.data.collections.new("Office")
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    res = PA.finish(col, prefix="Office_")
    shell_cols(xs, ys, zs, G)

    tot = sum(t for _, t in res)
    print(f"[office] 삼각형 집계:")
    for name, t in res:
        print(f"  {name}: {t}")
    print(f"[office] 합계 {tot} 삼각형 | 충돌 박스 {len(PCOLS)}, 경사 {len(RAMPS)}")
    return f"tris {tot} | colliders {len(PCOLS)}"


# ───────────────────────────────────────────────────────────
# 소품 함수들
# ───────────────────────────────────────────────────────────

def _props_lobby(lx2x, lz2z):
    """1층 로비 소품: 안내 데스크·소파·화분·넘어진 의자."""
    rng = random.Random(21)
    # 안내 데스크 (로컬 lx 60..90, lz 10..18)
    dx0, dx1 = lx2x(60), lx2x(90)
    dz0, dz1 = lz2z(10), lz2z(18)
    dy = FT + 0.3
    pbox((dx0, dy, dz0), (dx1 - dx0, 4.0, dz1 - dz0), "ext")     # 데스크 본체

    # 소파 2개 (로비 북쪽, lz 2..10)
    for lxc in (45.0, 85.0):
        sx = lx2x(lxc)
        sz = lz2z(5)
        pbox((sx, FT + 0.3, sz), (10.0, 3.0, 5.0), "fabric")

    # 화분 3개 (북쪽 유리 앞)
    for lxc in (40.0, 65.0, 90.0):
        px = lx2x(lxc)
        pz = lz2z(3)
        pbox((px, FT + 0.3, pz), (3.0, 5.0, 3.0), "plant")


def _props_offices(lx2x, lz2z):
    """2~5층 사무실 칸막이·책상·쓰러진 의자."""
    rng = random.Random(31)
    # 각 층 북쪽 사무실 (lz 1..46) + 남쪽 사무실 (lz 88..129) 에 창가 두 줄 칸막이
    for i, fb in enumerate(FLOORS):
        y0 = fb + SLAB_T
        # 북쪽 창가 칸막이 (lz 5..17, 16×12 묶음)
        for lxc in range(0, 220 - 24, 24):
            x = lx2x(lxc + 8)
            z = lz2z(5 + 6)
            pbox((x, y0, z), (12.0, 5.5, 8.0), "plaster")
            # 책상 4
            for di in range(4):
                dx = lx2x(lxc + 4 + di * 4)
                pbox((dx, y0, lz2z(8)), (3.5, 2.8, 5.0), "wood_l" if rng.random() < 0.5 else "wood")
        # 남쪽 창가 칸막이 (lz 113..125)
        for lxc in range(0, 220 - 24, 24):
            x = lx2x(lxc + 8)
            z = lz2z(119)
            pbox((x, y0, z), (12.0, 5.5, 8.0), "plaster")


def _props_server(lx2x, lz2z):
    """5층 서버실 (lx 1..58, lz 96..129) 서버 랙."""
    rng = random.Random(41)
    y0 = F5T + SLAB_T
    for lxc in range(5, 55, 8):
        x = lx2x(lxc)
        z = lz2z(100 + (lxc % 24) / 3)
        pbox((x, y0, z), (3.0, 11.0, 2.0), "server")


def _props_cafeteria(lx2x, lz2z):
    """1층 구내식당 (lx 131..219, lz 1..46) 탁자·의자."""
    rng = random.Random(51)
    y0 = FT + SLAB_T
    for row in range(3):
        for col in range(5):
            lxc = 140 + col * 15
            lzc = 8 + row * 12
            x = lx2x(lxc)
            z = lz2z(lzc)
            pbox((x, y0, z), (8.0, 2.8, 5.0), "wood")
            for s in (-3.0, 3.0):
                pbox((x + s, y0, z - 3.0), (2.5, 2.5, 2.5), "fabric")


def _props_roof(lx2x, lz2z):
    """옥상 소품: 실외기 8대·물탱크."""
    y0 = RT + SLAB_T
    # 실외기 8대 (lx 130..202, lz 20..44)
    for i in range(8):
        lxc = 133 + i * 9
        pbox((lx2x(lxc), y0, lz2z(28)), (6.0, 5.0, 8.0), "metal")
    # 물탱크 (lx 149..166, lz 94..111, 다리 높이 6)
    tx0, tx1 = lx2x(149), lx2x(166)
    tz0, tz1 = lz2z(94), lz2z(111)
    pbox(((tx0+tx1)/2, y0 + 6.0, (tz0+tz1)/2), (tx1-tx0, 8.0, tz1-tz0), "metal")
    # 다리 4개
    for (xlc, zlc) in ((149, 94), (149, 111), (166, 94), (166, 111)):
        pbox((lx2x(xlc), y0 + 3.0, lz2z(zlc)), (1.5, 6.0, 1.5), "metal")


def pbox(center, size, mat):
    """소품 단순 상자 메시 + 충돌 등록."""
    bx, by, bz = center
    sx, sy, sz = size
    # 충돌 박스 등록
    PCOLS.append(W((bx, by, bz)) + (sx, sy, sz))
    # (Blender 메시 생성은 acc_to_pacc / prod 함수 사용 — 여기선 충돌만)


def export_office():
    """FBX 내보내기 + 충돌·경사 텍스트 파일 저장."""
    import os, json
    out_dir = r"D:\god\exports"
    fbx_path = os.path.join(out_dir, "Office.fbx")
    cols_path = os.path.join(out_dir, "Office_cols.txt")
    ramps_path = os.path.join(out_dir, "Office_ramps.txt")
    centers_path = os.path.join(out_dir, "Office_centers.json")

    # FBX (Office_ 로 시작하는 오브젝트)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name.startswith("Office_"):
            ob.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        object_types={"MESH"},
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        mesh_smooth_type="FACE",
        use_mesh_modifiers=True,
        bake_anim=False,
    )

    # 충돌 텍스트
    with open(cols_path, "w") as f:
        for c in PCOLS:
            f.write(" ".join(f"{v:.4f}" for v in c) + "\n")
    with open(ramps_path, "w") as f:
        for r in RAMPS:
            f.write(" ".join(f"{v:.4f}" for v in r) + "\n")

    # 중심 JSON
    centers = {}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name.startswith("Office_"):
            c = ob.location
            centers[ob.name] = [round(c.x, 4), round(c.y, 4), round(c.z, 4)]
    with open(centers_path, "w") as f:
        json.dump(centers, f, indent=2)

    print(f"[office] 내보내기 완료: {fbx_path}")
    print(f"[office] 충돌 {len(PCOLS)}줄 → {cols_path}")
    print(f"[office] 경사 {len(RAMPS)}줄 → {ramps_path}")
    print(f"[office] 중심 {len(centers)}개 → {centers_path}")
