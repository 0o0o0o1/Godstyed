# 길모퉁이 카페 (2026-12-09, Blender, exec → build_cafe())
# 먼저 hospital_props.py · map_overgrowth.py · coplanar_check.py · pharmacy_build.py 를 exec 해 둘 것
#   (PAcc·pface·lbox·격자 함수(_grid·grid_faces·fix_tj·_runs)·tf·place·acc_to_pacc 를 그대로 쓰고, 여기서 상수·재질 함수만 덮어씀).
# 결정(사용자): 빈 땅 거의 다 씀 · 불탄 흔적(1층 주방·바에서 불, 주방 위 2층 바닥 뚫림) · 오래된 베이지 미장 · 안 계단 + 바깥 철계단.
# 블록아웃 Workspace.Cafe_Blockout 과 같은 배치 (docs/zones/Town_이어서할일.md 0-10).
# 좌표: 카페 로컬 (lx 동쪽, ly 위, lz 남쪽) = 월드 − (607, 0.5, −109). 몸통 x −49..49, z −51..51. Blender = (−lx, lz, ly).
#   Roblox 모델 원점 = 월드 (607, 0.5, −109), 회전 없음.
# 껍데기 = 약국·병원과 같은 칸 격자. 1층 아치 창은 격자에 네모 구멍 + 아치 위 모서리 메움(spandrel)·곡선 창틀을 따로 만듦
#   (메움 조각은 구멍 옆면·윗면과 닿는 면을 만들지 않음 → 같은 평면 겹침 없음).
# 재질(이름 끝 → Studio, 텍스처 없이 맵 MaterialVariant): ext 베이지 미장(Town_Plaster), trim 띠·창틀(Shop_trim), plaster 실내 벽,
#   tile 주방 벽(Shop_WallTile_Weathered), floor 마루(Shop_Wood_Boards), kfloor 주방 바닥(OfficeF_FloorTile), ceil 천장, roof 옥상(Town_RoofConc),
#   stair 계단 디딤판(나무), char 탄 것, soot 그을음(TextureID 알파), sign/blade/menu (TextureID), 나머지 소품 기본 재질 + 색.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

CF_ORIGIN = (607.0, 0.5, -109.0)
PH_ORIGIN = CF_ORIGIN                       # pharmacy_build 의 col_box 가 씀
FT, F2B, F2T, RB, RT, PT = 0.3, 15.5, 16.3, 31.5, 32.3, 35.5
CH = F2B
X0, X1, Z0, Z1 = -49.0, 49.0, -51.0, 51.0
EXT, TRIM, SLAB, INT, METAL, STAIR = 1, 2, 3, 4, 5, 6
HUT = (-41.0, -29.0, -43.0, -11.0, 41.5)    # 옥상 계단실 x0, x1, z0, z1, 지붕 밑
PMAT_RGB = {"ext": (0.8, 0.73, 0.6), "trim": (0.86, 0.83, 0.76), "floor": (0.5, 0.38, 0.27), "plaster": (0.85, 0.81, 0.73),
            "ceil": (0.88, 0.86, 0.8), "roof": (0.45, 0.44, 0.42), "metal": (0.4, 0.41, 0.42), "glass": (0.7, 0.8, 0.8),
            "tile": (0.82, 0.82, 0.78), "kfloor": (0.6, 0.58, 0.55), "stair": (0.45, 0.34, 0.24), "char": (0.08, 0.07, 0.06),
            "soot": (0.05, 0.05, 0.05), "sign": (0.3, 0.18, 0.12), "blade": (0.85, 0.8, 0.68), "menu": (0.15, 0.16, 0.15),
            "wood": (0.5, 0.36, 0.24), "wood_l": (0.62, 0.48, 0.34), "dark": (0.12, 0.12, 0.13), "paper": (0.86, 0.85, 0.8),
            "box": (0.62, 0.52, 0.38), "fabric": (0.45, 0.25, 0.2), "seat": (0.35, 0.2, 0.16), "steel": (0.62, 0.63, 0.64),
            "canvas": (0.45, 0.16, 0.13), "lamp": (0.95, 0.92, 0.8), "ceramic": (0.9, 0.89, 0.85), "sack": (0.6, 0.5, 0.36),
            "plant": (0.3, 0.26, 0.18), "paint": (0.3, 0.33, 0.3), "fascia": (0.3, 0.2, 0.14), "rubble": (0.6, 0.57, 0.52)}
UVSC = {"ext": (8.0, 8.0), "trim": (6.0, 6.0), "floor": (8.0, 8.0), "plaster": (8.0, 8.0), "ceil": (8.0, 8.0), "roof": (16.0, 16.0),
        "tile": (8.0, 8.0), "kfloor": (8.0, 8.0), "stair": (4.0, 4.0), "char": (4.0, 4.0), "metal": (6.0, 6.0)}
PCOLS = []
RAMPS = []      # (월드 x0, y0, z0, x1, y1, z1, 폭) — 윗면 가운데 선, 폭
DECALS = []


def W(p):
    """로컬 → 월드 튜플."""
    return (CF_ORIGIN[0] + p[0], CF_ORIGIN[1] + p[1], CF_ORIGIN[2] + p[2])


def ramp_col(p0, p1, w):
    a, b = W(p0), W(p1)
    RAMPS.append(a + b + (w,))


# ---------------- 벽 좌표 ----------------
def WP(side, u, y, w):
    """벽 기준 점 → 로컬. u = 벽 따라 (S·N = x, E·W = z), w = 0 바깥 면, −1 안쪽 면, + 바깥으로."""
    if side == "S":
        return (u, y, Z1 + w)
    if side == "N":
        return (u, y, Z0 - w)
    if side == "E":
        return (X1 + w, y, u)
    return (X0 - w, y, u)


def wbox(side, a, b, y0, y1, w0, w1):
    p, q = WP(side, a, y0, w0), WP(side, b, y1, w1)
    return (min(p[0], q[0]), max(p[0], q[0]), y0, y1, min(p[2], q[2]), max(p[2], q[2]))


def addw(m, side, a, b, y0, y1, w0, w1):
    x0, x1, y0, y1, z0, z1 = wbox(side, a, b, y0, y1, w0, w1)
    add(m, x0, x1, y0, y1, z0, z1)


def cutw(side, a, b, y0, y1, w0=-1.3, w1=0.3):
    addw(0, side, a, b, y0, y1, w0, w1)


# ---------------- 창·문 배치 ----------------
# 1층 아치 창 (a, b, 창턱 y0, 아치 시작 ys, 꼭대기 yt)
ARCH12 = (2.8, 9.8, 12.3)
F1_ARCH = [("S", -45, -33) + ARCH12, ("S", -27, -15) + ARCH12, ("S", -9, 3) + ARCH12, ("S", 9, 21) + ARCH12,
           ("S", 42, 46, 2.8, 10.3, 12.3),
           ("E", 9, 21) + ARCH12, ("E", 27, 39) + ARCH12, ("W", 9, 21) + ARCH12, ("W", 31, 43) + ARCH12]
MAIN_DOOR = ("S", 29.0, 39.0, FT, 9.3, 11.3)
F2_WIN = [("S", a, b) for a, b in ((-43, -35), (-25, -17), (-7, 1), (11, 19), (29, 37))] + \
         [("E", a, b) for a, b in ((-23, -13), (-5, 5), (13, 23), (31, 41))] + [("W", a, b) for a, b in ((11, 21), (33, 43))] + \
         [("N", -19, -13)]
F2_Y = (19.3, 27.3)
KIT_WIN = ("N", 23.0, 33.0, 5.3, 9.3)
E_DOOR = ("E", -41.0, -35.0, 9.6)
N_DOOR = ("N", -7.0, -1.0, 9.6)
N2_DOOR = ("N", 33.0, 39.0, 25.6)
ROOF_GAP = (0.0, 7.0)
ARCHES = []        # (side, a, b, ys, yt, frame)


def win_arch(side, a, b, y0, ys, yt, mull=True, sill=True, frame=True):
    cutw(side, a, b, y0, yt)
    if frame:
        addw(TRIM, side, a, a + 0.3, y0, ys, -0.75, -0.2)
        addw(TRIM, side, b - 0.3, b, y0, ys, -0.75, -0.2)
        if y0 > FT + 0.01:
            addw(TRIM, side, a, b, y0, y0 + 0.3, -0.75, -0.2)
    if mull:
        m = (a + b) / 2
        addw(TRIM, side, m - 0.15, m + 0.15, y0 + 0.3, yt - 0.3, -0.75, -0.2)
        addw(TRIM, side, a + 0.3, b - 0.3, ys - 0.3, ys, -0.75, -0.2)
    if sill:
        addw(TRIM, side, a - 0.3, b + 0.3, y0 - 0.3, y0, -0.2, 0.45)
    ARCHES.append((side, a, b, ys, yt, frame))


def win_rect(side, a, b, y0, y1, mull=True, head=True):
    cutw(side, a, b, y0, y1)
    for (p, q, r, s) in ((a, a + 0.3, y0, y1), (b - 0.3, b, y0, y1), (a, b, y0, y0 + 0.3), (a, b, y1 - 0.3, y1)):
        addw(TRIM, side, p, q, r, s, -0.75, -0.2)
    if mull:
        m = (a + b) / 2
        addw(TRIM, side, m - 0.15, m + 0.15, y0, y1, -0.75, -0.2)
    addw(TRIM, side, a - 0.3, b + 0.3, y0 - 0.3, y0, -0.2, 0.45)
    if head:
        addw(TRIM, side, a - 0.45, b + 0.45, y1, y1 + 0.6, -0.5, 0.25)


def door_rect(side, a, b, y1, casing=True):
    cutw(side, a, b, FT, y1, -1.3, 0.6)
    if casing:
        for (p, q, r, s) in ((a - 0.4, a, FT, y1 + 0.4), (b, b + 0.4, FT, y1 + 0.4), (a - 0.4, b + 0.4, y1, y1 + 0.4)):
            addw(TRIM, side, p, q, r, s, -0.5, 0.2)
    addw(SLAB, side, a, b, 0.0, FT, -1.0, 0.0)          # 문턱 (바닥판과 이어짐)


# ---------------- 격자 설계 ----------------
def design():
    OPS.clear(); ARCHES.clear()
    add(SLAB, X0, X1, 0.0, FT, Z0, Z1)
    add(EXT, X0, X1, FT, PT, Z1 - 1, Z1)
    add(EXT, X0, X1, FT, PT, Z0, Z0 + 1)
    add(EXT, X0, X0 + 1, FT, PT, Z0 + 1, Z1 - 1)
    add(EXT, X1 - 1, X1, FT, PT, Z0 + 1, Z1 - 1)
    add(SLAB, X0 + 1, X1 - 1, F2B, F2T, Z0 + 1, Z1 - 1)
    add(SLAB, X0 + 1, X1 - 1, RB, RT, Z0 + 1, Z1 - 1)
    # 바깥 띠: 굽돌, 2층 띠, 처마 돌림띠, 난간 갓돌, 모서리 돌(quoin)
    def ring(m, y0, y1, out, inn):
        for (a, b, c, d) in ((X0 - out, X1 + out, Z1 - inn, Z1 + out), (X0 - out, X1 + out, Z0 - out, Z0 + inn),
                             (X0 - out, X0 + inn, Z0 - out, Z1 + out), (X1 - inn, X1 + out, Z0 - out, Z1 + out)):
            add(m, a, b, y0, y1, c, d)
    ring(TRIM, 0.0, 1.2, 0.2, 0.5)
    ring(TRIM, F2B - 0.2, F2T + 0.4, 0.25, 0.5)
    ring(TRIM, RB - 0.4, RT + 0.5, 0.4, 0.6)
    ring(TRIM, PT, PT + 0.3, 0.15, 1.15)
    for sx in (X0, X1):
        for sz in (Z0, Z1):
            for k in range(7):                                   # 모서리 돌: 번갈아 긴/짧은 돌, 2층 띠·처마 사이만
                y0 = 1.2 + k * 2.0 if k < 7 else 0
                if y0 + 1.7 > F2B - 0.2 and y0 < F2T + 0.4:
                    continue
                ln = 2.2 if k % 2 == 0 else 1.4
                dx = 1 if sx < 0 else -1; dz = 1 if sz < 0 else -1
                add(TRIM, sx - 0.15 * dx, sx + ln * dx, y0, y0 + 1.7, sz - 0.15 * dz, sz + 1.0 * dz)
                add(TRIM, sx - 0.15 * dx, sx + 1.0 * dx, y0, y0 + 1.7, sz - 0.15 * dz, sz + ln * dz)
    for k in range(7):
        y0 = F2T + 0.4 + 0.3 + k * 2.1
        if y0 + 1.7 > RB - 0.4:
            break
        for sx in (X0, X1):
            for sz in (Z0, Z1):
                ln = 2.2 if k % 2 == 0 else 1.4
                dx = 1 if sx < 0 else -1; dz = 1 if sz < 0 else -1
                add(TRIM, sx - 0.15 * dx, sx + ln * dx, y0, y0 + 1.7, sz - 0.15 * dz, sz + 1.0 * dz)
                add(TRIM, sx - 0.15 * dx, sx + 1.0 * dx, y0, y0 + 1.7, sz - 0.15 * dz, sz + ln * dz)
    # 2층 바닥 구멍: A 계단실 (L자), B 불탄 자리 / 지붕 구멍 C
    cut(-48, -39, F2B, F2T, -41, -13)
    cut(-48, -31, F2B, F2T, -50, -41)
    cut(23, 41, F2B, F2T, -43, -25)
    cut(-39, -31, RB, RT, -41, -13)
    # 1층 창·문
    for w in F1_ARCH:
        win_arch(*w, mull=(w[2] - w[1] > 8))
    s, a, b, y0, ys, yt = MAIN_DOOR
    cutw(s, a, b, 0.0, FT, -1.3, 0.6)
    win_arch(s, a, b, FT, ys, yt, mull=False, sill=False)
    addw(TRIM, s, a + 0.3, b - 0.3, ys - 0.3, ys, -0.75, -0.2)          # 문 위 가로대 (부채꼴 창 아래)
    addw(SLAB, s, a, b, 0.0, FT, -1.0, 0.0)
    door_rect(*E_DOOR); door_rect(*N_DOOR); door_rect("N", N2_DOOR[1], N2_DOOR[2], N2_DOOR[3], casing=True)
    s, a, b, y0, y1 = KIT_WIN
    win_rect(s, a, b, y0, y1, mull=False, head=False)
    # 2층 창
    for (s, a, b) in F2_WIN:
        win_rect(s, a, b, F2_Y[0], F2_Y[1] if s != "N" else 26.3, mull=(b - a > 6))
    # 옥상 난간 틈 (바깥 계단 끝)
    cutw("N", ROOF_GAP[0], ROOF_GAP[1], RT, PT + 0.5, -1.4, 0.5)
    # 1층 칸막이
    add(INT, -7, X1 - 1, FT, F2B, -12, -11)          # 주방 남벽
    cut(21, 31, FT, 9.6, -12.2, -10.8)               # 주방 문
    cut(35, 45, 4.0, 8.0, -12.2, -10.8)              # 배식 창
    add(TRIM, 34.8, 45.2, 3.8, 4.0, -12.3, -10.7)    # 배식 창 받침
    add(INT, 13, 14, FT, F2B, Z0 + 1, -12)           # 주방 서벽
    cut(12.8, 14.2, FT, 9.6, -37, -29)
    add(INT, -17, 13, FT, F2B, -22, -21)             # 창고 남벽
    cut(-9, -1, FT, 9.6, -22.2, -20.8)
    add(INT, -17, -16, FT, F2B, Z0 + 1, -22)         # 창고 서벽
    cut(-17.2, -15.8, FT, 9.6, -41, -33)
    # 2층 칸막이
    add(INT, -31, X1 - 1, F2T, RB, -12, -11)
    for (a, b) in ((-21, -13), (3, 11)):
        cut(a, b, F2T, 25.6, -12.2, -10.8)
    cut(25, 35, F2T, 25.0, -12.2, -10.8)             # 불에 타 뚫린 벽
    add(INT, -31, -30, F2T, RB, Z0 + 1, -12)         # 사무실 서벽 (계단 2단 옆)
    add(INT, -7, -6, F2T, RB, Z0 + 1, -12)           # 사무실 동벽
    cut(-7.2, -5.8, F2T, 25.6, -41, -33)
    # 안 계단: 1단 x −48..−39 (z −41 → −13), 2단 x −39..−31 (z −13 → −41), 단 높이 1, 깊이 1.75
    for i in range(16):
        add(STAIR, -48, -39, 0.0, FT + (i + 1) * 1.0, -41 + i * 1.75, -41 + (i + 1) * 1.75)
        add(STAIR, -39, -31, F2B, F2T + (i + 1) * 1.0, -13 - (i + 1) * 1.75, -13 - i * 1.75)
    # 옥상 계단실
    x0, x1, z0, z1, top = HUT
    add(EXT, x0, x0 + 1, RT, top, z0, z1)
    add(EXT, x1 - 1, x1, RT, top, z0, z1)
    add(EXT, x0 + 1, x1 - 1, RT, top, z1 - 1, z1)
    add(EXT, x0 + 1, x1 - 1, RT, top, z0, z0 + 1)
    cut(-39, -31, RT, 40.5, z0 - 0.2, z0 + 1.2)
    add(SLAB, x0 - 0.3, x1 + 0.3, top, top + 0.7, z0 - 0.3, z1 + 0.3)
    add(TRIM, x0 - 0.45, x1 + 0.45, top - 0.25, top + 0.05, z0 - 0.45, z1 + 0.45)


def _inside(cx, cy, cz):
    body = (cx > X0 + 0.99) & (cx < X1 - 0.99) & (cz > Z0 + 0.99) & (cz < Z1 - 0.99) & (cy > FT - 0.01) & (cy < RB + 0.01)
    x0, x1, z0, z1, top = HUT
    hut = (cx > x0 + 0.99) & (cx < x1 - 0.99) & (cz > z0 + 0.99) & (cz < z1 - 0.99) & (cy > RT - 0.01) & (cy < top + 0.01)
    return body | hut


FM = {1: "ext", 2: "trim", 3: "floor", 4: "plaster", 5: "roof", 6: "metal", 7: "ceil", 8: "tile", 9: "kfloor", 10: "stair", 11: "char"}


def _face_mat(cell, axis_sign, ex, ey, ez):
    sh = cell.shape
    EX, EY, EZ = (np.broadcast_to(np.asarray(v, dtype=float), sh) for v in (ex, ey, ez))
    out = np.zeros(sh, dtype=np.int32)
    ins = _inside(EX, EY, EZ)
    kit = (EX > 14) & (EX < 48) & (EZ > -50) & (EZ < -12) & (EY < F2B)
    holeB = (EX > 23) & (EX < 41) & (EZ > -43) & (EZ < -25) & (EY > F2B - 0.05) & (EY < F2T + 0.05)
    up, down = axis_sign == 2, axis_sign == 3
    side = not (up or down)
    out[cell == TRIM] = 2
    out[cell == METAL] = 6
    e = cell == EXT
    if side:
        out[e & ins & kit] = 8; out[e & ins & ~kit] = 4; out[e & ~ins] = 1
    else:
        out[e] = 1
    i_ = cell == INT
    out[i_] = 4
    if side:
        out[i_ & kit] = 8
    st = cell == STAIR
    if up:
        out[st] = 10
    elif down:
        out[st] = 7
    elif axis_sign in (4, 5):
        out[st] = 10
    else:
        out[st] = 4
    s = cell == SLAB
    if up:
        roof = EY > RT - 0.2
        out[s & roof] = 5; out[s & ~roof & kit] = 9; out[s & ~roof & ~kit] = 3
    elif down:
        out[s & ins] = 7; out[s & ~ins] = 1
    else:
        out[s & holeB] = 11; out[s & ~holeB & ins] = 4; out[s & ~holeB & ~ins] = 1
    return out


def planar_uv(mat, bpts, nrm_b):
    su, sv = UVSC.get(mat, (4.0, 4.0))
    if abs(nrm_b.z) > 0.7:
        return [(c.x / su, c.y / sv) for c in bpts]
    t = Vector((-nrm_b.y, nrm_b.x, 0.0)).normalized()
    return [(c.dot(t) / su, c.z / sv) for c in bpts]


# ---------------- 면 도우미 ----------------
def face_n(PA, mat, lpts, want, uv=None):
    """로컬 점 → 면, 로컬 법선 want 쪽을 보게 감음."""
    bp = [B(p) for p in lpts]
    n = Vector((0, 0, 0))
    for i in range(len(bp)):
        a, b = bp[i], bp[(i + 1) % len(bp)]
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    wb = B(want)
    if n.dot(wb) < 0:
        bp = bp[::-1]
        if uv is not None:
            uv = uv[::-1]
    if n.length < 1e-9:
        return
    PA.face(mat, bp, uv if uv is not None else planar_uv(mat, bp, wb.normalized()))


def side_n(side, sgn=1.0):
    """벽 바깥 법선 (로컬)."""
    return {"S": (0, 0, sgn), "N": (0, 0, -sgn), "E": (sgn, 0, 0), "W": (-sgn, 0, 0)}[side]


def arch_pts(a, b, ys, yt, n=14, inset=0.0):
    hw, m, rise = (b - a) / 2, (a + b) / 2, yt - ys
    r = (hw * hw + rise * rise) / (2 * rise); yc = yt - r
    t0 = math.asin(min(1.0, hw / r))
    pts = []
    for i in range(n + 1):
        t = -t0 + 2 * t0 * i / n
        pts.append((m + (r - inset) * math.sin(t), yc + (r - inset) * math.cos(t)))
    return pts, (m, yc)


def arches(PA):
    """아치 위 모서리 메움 (바깥 ext / 안 plaster / 곡면 ext) + 곡선 창틀 (trim)."""
    for (side, a, b, ys, yt, frame) in ARCHES:
        n = 14 if b - a > 6 else 8
        cv, (m, yc) = arch_pts(a, b, ys, yt, n)
        half = n // 2
        out_n, in_n = side_n(side), side_n(side, -1)
        for part in (cv[:half + 1], cv[half:][::-1]):          # 왼쪽: a → 꼭대기, 오른쪽: b → 꼭대기
            corner_u = part[0][0]
            poly2 = [(corner_u, part[0][1]), (corner_u, yt)] + [(part[-1][0], yt)] + [p for p in part[::-1][1:-1]]
            front = [WP(side, u, y, 0.0) for u, y in poly2]
            back = [WP(side, u, y, -1.0) for u, y in poly2]
            face_n(PA, "ext", front, out_n)
            face_n(PA, "plaster" if side != "X" else "ext", back, in_n)
            for i in range(len(part) - 1):
                (u0, y0), (u1, y1) = part[i], part[i + 1]
                um, ymid = (u0 + u1) / 2, (y0 + y1) / 2
                toward = Vector(WP(side, m, yc, -0.5)) - Vector(WP(side, um, ymid, -0.5))
                face_n(PA, "ext", [WP(side, u0, y0, 0.0), WP(side, u1, y1, 0.0), WP(side, u1, y1, -1.0), WP(side, u0, y0, -1.0)], tuple(toward))
        if not frame:
            continue
        ci, _ = arch_pts(a, b, ys, yt, n, inset=0.3)
        for i in range(n):
            (u0, y0), (u1, y1) = cv[i], cv[i + 1]
            (v0, z0), (v1, z1) = ci[i], ci[i + 1]
            face_n(PA, "trim", [WP(side, u0, y0, -0.2), WP(side, u1, y1, -0.2), WP(side, v1, z1, -0.2), WP(side, v0, z0, -0.2)], out_n)
            face_n(PA, "trim", [WP(side, u0, y0, -0.75), WP(side, u1, y1, -0.75), WP(side, v1, z1, -0.75), WP(side, v0, z0, -0.75)], in_n)
            toward = Vector(WP(side, m, yc, -0.5)) - Vector(WP(side, (v0 + v1) / 2, (z0 + z1) / 2, -0.5))
            face_n(PA, "trim", [WP(side, v0, z0, -0.2), WP(side, v1, z1, -0.2), WP(side, v1, z1, -0.75), WP(side, v0, z0, -0.75)], tuple(toward))
        if side != "S" and b - a > 6:                           # 동·서 창은 쐐기돌 (남쪽은 차양이 덮음)
            addq = [(m - 0.55, yt, -0.0), (m + 0.55, yt + 1.1, 0.2)]
            lb_side(PA, side, m - 0.55, m + 0.55, yt, yt + 1.1, 0.0, 0.2, "trim", skip=("-w",))


def lb_side(PA, side, a, b, y0, y1, w0, w1, mat, skip=()):
    """벽 기준 상자 (skip: 만들지 않을 면 '-w' 벽 쪽, '+w', '-y', '+y', '-u', '+u')."""
    cs = [WP(side, u, y, w) for u in (a, b) for y in (y0, y1) for w in (w0, w1)]
    lbox(PA, {k: (None if k in skip else mat) for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)


# ---------------- 간판·차양·덧창 ----------------
def signs(PA, A):
    # 남쪽 간판판 (24×1.5) — 정문 위, 나무 띠 위에
    for (side, a, b) in (("S", 15.0, 39.0), ("E", 10.0, 34.0)):
        lb_side(PA, side, a - 0.6, b + 0.6, 13.6, 15.2, 0.0, 0.3, "fascia", skip=("-w",))
        y0, y1 = 13.65, 15.15
        P = lambda u, y, w: WP(side, u, y, w)
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if side == "S":
            face_n(PA, "sign", [P(a, y0, 0.42), P(b, y0, 0.42), P(b, y1, 0.42), P(a, y1, 0.42)], side_n(side), uv)
        else:   # 동쪽: u = z 가 남쪽으로 커짐 → 바깥에서 보면 오른쪽이 북쪽 → u 뒤집기
            face_n(PA, "sign", [P(b, y0, 0.42), P(a, y0, 0.42), P(a, y1, 0.42), P(b, y1, 0.42)], side_n(side), uv)
        g = [(0.01, 0.5)] * 4
        for (u0, u1, yy0, yy1) in ((a, b, y1, y1), (a, b, y0, y0)):
            face_n(PA, "sign", [P(u0, yy0, 0.3), P(u1, yy0, 0.3), P(u1, yy0, 0.42), P(u0, yy0, 0.42)], (0, 1 if yy0 == y1 else -1, 0), g)
        for u in (a, b):
            face_n(PA, "sign", [P(u, y0, 0.3), P(u, y1, 0.3), P(u, y1, 0.42), P(u, y0, 0.42)], tuple(Vector(P(u, 0, 0)) - Vector(P((a + b) / 2, 0, 0))), g)
    # 모서리 원형 돌출 간판 (남쪽 벽 x 45, 2층 높이), 양면 (±x 를 봄)
    MET = {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}
    lb_side(PA, "S", 44.7, 45.3, 22.6, 22.9, -0.3, 4.4, "metal")
    lb_side(PA, "S", 44.5, 45.5, 22.2, 23.3, 0.0, 0.3, "metal", skip=("-w",))
    cz, cy, R = Z1 + 2.6, 20.6, 1.7
    for x, sgn in ((45.18, 1), (44.82, -1)):
        ring_ = [(x, cy + R * math.sin(2 * math.pi * k / 20), cz + R * math.cos(2 * math.pi * k / 20)) for k in range(20)]
        uv = [(0.5 + 0.5 * math.cos(2 * math.pi * k / 20) * (-sgn), 0.5 + 0.5 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
        face_n(PA, "blade", ring_, (sgn, 0, 0), uv)
    for k in range(20):
        a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
        p = [(44.82, cy + R * math.sin(a0), cz + R * math.cos(a0)), (45.18, cy + R * math.sin(a0), cz + R * math.cos(a0)),
             (45.18, cy + R * math.sin(a1), cz + R * math.cos(a1)), (44.82, cy + R * math.sin(a1), cz + R * math.cos(a1))]
        face_n(PA, "metal", p, (0, math.sin((a0 + a1) / 2), math.cos((a0 + a1) / 2)))
    for w in (1.4, 3.8):
        lbox(PA, MET, [(45 + sx * 0.05, yy, Z1 + w + sz * 0.05) for sx in (-1, 1) for yy in (cy + R - 0.05, 22.62) for sz in (-1, 1)])


def awnings(PA, A, rng):
    """남쪽 큰 창 4개 위 천 차양: 2개 멀쩡(바램), 1개 찢어짐, 정문 쪽 1개는 타서 뼈대만."""
    for i, (s, a, b, y0, ys, yt) in enumerate([w for w in F1_ARCH if w[0] == "S" and w[2] - w[1] > 8]):
        state = ("ok", "torn", "ok", "burnt")[i]
        xa, xb = a - 0.4, b + 0.4
        top, outw, low = 13.4, 4.2, 11.2
        # 받침 팔 (벽 속 0.2 → 바깥 끝), 위 가로대
        for x in (xa + 0.1, xb - 0.1):
            p0 = Vector(WP(s, x, top - 2.4, -0.2)); p1 = Vector(WP(s, x, low - 0.2, outw - 0.1))
            A.cyl("metal", Matrix.Identity(4), B(tuple(p0)), B(tuple(p1)), 0.06, 5)
        A.cyl("metal", Matrix.Identity(4), B(WP(s, xa, top - 0.2, 0.2)), B(WP(s, xb, top - 0.2, 0.2)), 0.08, 6)
        A.cyl("metal", Matrix.Identity(4), B(WP(s, xa, low - 0.2, outw - 0.1)), B(WP(s, xb, low - 0.2, outw - 0.1)), 0.06, 5)
        for x in (xa + 0.05, xb - 0.05):
            A.cyl("metal", Matrix.Identity(4), B(WP(s, x, top - 0.2, 0.3)), B(WP(s, x, low - 0.2, outw - 0.1)), 0.04, 4)
        if state == "burnt":
            # 남은 그을린 천 조각 2장 (가장자리에 매달림)
            for x0 in (xa + 0.2, xb - 2.2):
                pts = [WP(s, x0, top - 0.05, 0.3), WP(s, x0 + 1.8, top - 0.05, 0.3), WP(s, x0 + 1.4, top - 1.3, 0.9), WP(s, x0 + 0.3, top - 1.7, 0.7)]
                face_n(PA, "char", pts, (0, 1, 0.5))
            continue
        nu, nv = 16, 6
        holes = set()
        if state == "torn":
            cx, cv = rng.randrange(4, 12), rng.randrange(1, 5)
            for du in range(-2, 3):
                for dv in range(-1, 2):
                    if abs(du) + abs(dv) < 3:
                        holes.add((cx + du, cv + dv))
        def P(i, j):
            t, s_ = i / nu, j / nv
            x = xa + (xb - xa) * t
            w = 0.3 + (outw - 0.3) * s_
            y = top - (top - low) * s_ - 0.15 * math.sin(math.pi * t) * s_ - (0.25 * math.sin(t * 7) * s_ if state == "torn" else 0)
            return WP(s, x, y, w)
        for i in range(nu):
            for j in range(nv):
                if (i, j) in holes:
                    continue
                face_n(PA, "canvas", [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], (0, 1, 0.4), [(i / 4, j / 4), ((i + 1) / 4, j / 4), ((i + 1) / 4, (j + 1) / 4), (i / 4, (j + 1) / 4)])
        # 앞 늘어진 천 (가리비 끝)
        for i in range(nu):
            x0, x1 = xa + (xb - xa) * i / nu, xa + (xb - xa) * (i + 1) / nu
            p0, p1 = P(i, nv), P(i + 1, nv)
            dip = 0.75 if i % 2 == 0 else 0.55
            face_n(PA, "canvas", [p0, p1, (p1[0], p1[1] - dip, p1[2]), (p0[0], p0[1] - dip, p0[2])], side_n(s), [(0, 0), (0.25, 0), (0.25, 0.2), (0, 0.2)])


def shutters(PA, A, rng):
    """2층 창 양옆 나무 덧창 (벽에서 0.1 띄움). 몇 짝은 없거나 한쪽 경첩만 남아 기울어짐."""
    for (s, a, b) in F2_WIN:
        if s == "N":
            continue
        wd = (b - a) / 2
        for k, (u0, u1) in enumerate(((a - 0.5 - wd, a - 0.5), (b + 0.5, b + 0.5 + wd))):
            r = rng.random()
            if r < 0.18:
                continue
            tilt = rng.uniform(8, 22) if r > 0.85 else 0.0
            y0, y1 = F2_Y[0] - 0.1, F2_Y[1] + 0.1
            hinge_u = u1 if k == 0 else u0
            # 짝 = 틀 + 비늘살 (벽 기준 좌표, 기울면 경첩 위 점 둘레로 돌림)
            def put(ua, ub, ya, yb, wa, wb, mat):
                cs = []
                for u in (ua, ub):
                    for y in (ya, yb):
                        for w in (wa, wb):
                            if tilt:
                                du, dy = u - hinge_u, y - y1
                                ang = math.radians(tilt) * (1 if k == 0 else -1)
                                u2 = hinge_u + du * math.cos(ang) - dy * math.sin(ang); y2 = y1 + du * math.sin(ang) + dy * math.cos(ang)
                                cs.append(WP(s, u2, y2, w))
                            else:
                                cs.append(WP(s, u, y, w))
                lbox(PA, {kk: mat for kk in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)
            mat = "wood" if rng.random() < 0.75 else "char"
            put(u0, u0 + 0.3, y0, y1, 0.1, 0.3, mat); put(u1 - 0.3, u1, y0, y1, 0.1, 0.3, mat)
            put(u0 + 0.25, u1 - 0.25, y0 + 0.02, y0 + 0.3, 0.12, 0.28, mat); put(u0 + 0.25, u1 - 0.25, y1 - 0.3, y1 - 0.02, 0.12, 0.28, mat)
            yy = y0 + 0.5
            while yy < y1 - 0.5:
                put(u0 + 0.25, u1 - 0.25, yy, yy + 0.18, 0.14, 0.26, mat)
                yy += 0.42


# ---------------- 유리 ----------------
def pane_glass(PA, rng, side, a, b, y0, y1, broken):
    th = 0.05
    def P(t, y, w):
        return WP(side, a + (b - a) * t, y, -0.475 + w)
    if not broken:
        cs = [P(t, y, w) for t in (-0.1 / (b - a), 1 + 0.1 / (b - a)) for y in (y0 - 0.1, y1 + 0.1) for w in (-th, th)]
        lbox(PA, {k: "glass" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)
        return
    boxes_ = []
    for _ in range(rng.randint(3, 7)):
        edge = rng.choice(["l", "r", "b", "t"])
        if edge in "lr":
            t0 = 0.0 if edge == "l" else 1.0
            ya = rng.uniform(y0, y1 - 1.0); yb = ya + rng.uniform(0.6, 2.0)
            tri = [(t0 + (-0.02 if t0 == 0 else 0.02), ya), (t0 + (-0.02 if t0 == 0 else 0.02), min(yb, y1)), (abs(t0 - rng.uniform(0.08, 0.3)), rng.uniform(ya, min(yb, y1)))]
        else:
            yy = y0 if edge == "b" else y1
            ta = rng.uniform(0.0, 0.8); tb = ta + rng.uniform(0.1, 0.3)
            yy2 = yy + (-0.1 if edge == "b" else 0.1)
            tri = [(ta, yy2), (min(tb, 1.0), yy2), (rng.uniform(ta, min(tb, 1.0)), yy + (1 if edge == "b" else -1) * rng.uniform(0.4, 1.4))]
        bb = (min(t for t, _ in tri), max(t for t, _ in tri), min(y for _, y in tri), max(y for _, y in tri))
        if any(not (bb[1] < o[0] or o[1] < bb[0] or bb[3] < o[2] or o[3] < bb[2]) for o in boxes_):
            continue
        boxes_.append(bb)
        dw = rng.uniform(-0.04, 0.04)
        lo = [P(t, y, -th + dw) for t, y in tri]; hi = [P(t, y, th * 0.6 + dw) for t, y in tri]
        mid = tuple(sum((Vector(p) for p in lo + hi), Vector()) / 6)
        for pts in (hi, lo):
            face_n(PA, "glass", pts, tuple(Vector(sum((Vector(p) for p in pts), Vector()) / 3) - Vector(mid)), [(0, 0)] * 3)
        for i in range(3):
            j = (i + 1) % 3
            q = [lo[i], lo[j], hi[j], hi[i]]
            face_n(PA, "glass", q, tuple(Vector(sum((Vector(p) for p in q), Vector()) / 4) - Vector(mid)), [(0, 0)] * 4)


def glass_all(PA, rng):
    for (s, a, b) in F2_WIN:
        y0, y1 = F2_Y[0] + 0.3, (F2_Y[1] if s != "N" else 26.3) - 0.3
        m = (a + b) / 2
        segs = [(a + 0.3, m - 0.15), (m + 0.15, b - 0.3)] if b - a > 6 else [(a + 0.3, b - 0.3)]
        roast = (s == "E" and a < 0) or s == "N"
        for (p, q) in segs:
            pane_glass(PA, rng, s, p, q, y0, y1, broken=roast or rng.random() < 0.55)
    # 1층 아치 창: 불·폭발로 전부 깨짐 → 아래 틀 가장자리 조각만
    for (s, a, b, y0, ys, yt) in F1_ARCH:
        m = (a + b) / 2
        segs = [(a + 0.3, m - 0.15), (m + 0.15, b - 0.3)] if b - a > 8 else [(a + 0.3, b - 0.3)]
        for (p, q) in segs:
            pane_glass(PA, rng, s, p, q, y0 + 0.3, ys - 0.3, broken=True)


# ---------------- 문 짝 ----------------
def leaf_box(PA, side, hinge_u, sgn, ang, w_hinge, wd, y0, y1, parts, inward=True):
    """벽 기준 문짝: 경첩 (hinge_u, w_hinge), 닫힌 방향 = u 로 sgn, ang 만큼 안(−w) 또는 밖(+w) 으로 돌림.
    parts = [(s0, s1, ya, yb, t0, t1, mat)] (s = 경첩에서 거리, t = 두께 방향)."""
    hp = Vector(WP(side, hinge_u, 0, w_hinge))
    du = Vector(WP(side, hinge_u + sgn, 0, w_hinge)) - hp
    dw = Vector(WP(side, hinge_u, 0, w_hinge + (-1 if inward else 1))) - hp
    a = math.radians(ang)
    d = du * math.cos(a) + dw * math.sin(a)
    n = Vector((d.z, 0, -d.x))
    for (s0, s1, ya, yb, t0, t1, mat) in parts:
        cs = []
        for s_ in (s0, s1):
            for y in (ya, yb):
                for t in (t0, t1):
                    q = hp + d * s_ + n * t; cs.append((q.x, y, q.z))
        lbox(PA, {k: mat for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)


def doors(PA, A, rng):
    # 정문 (아치, 폭 10): 왼짝 안으로 100° 열림(유리 깨짐), 오른짝은 떨어져 안쪽 바닥에 누움(탐)
    s, a, b, _, ys, yt = MAIN_DOOR
    wd = (b - a - 0.7) / 2
    y0, y1 = FT + 0.1, ys - 0.35
    frame = [(0.0, 0.35, y0, y1, -0.1, 0.1, "wood"), (wd - 0.35, wd, y0, y1, -0.1, 0.1, "wood"),
             (0.35, wd - 0.35, y0, y0 + 2.6, -0.09, 0.09, "wood"), (0.35, wd - 0.35, y1 - 0.4, y1, -0.09, 0.09, "wood"),
             (0.35, wd - 0.35, 4.6, 4.9, -0.09, 0.09, "wood"), (wd - 0.9, wd - 0.6, 3.6, 5.6, -0.25, 0.25, "metal")]
    leaf_box(PA, s, a + 0.35, 1, 100, -0.5, wd, y0, y1, frame)
    pane_glass(PA, rng, s, 0, 0, 0, 0, True) if False else None
    M = tf(33.5, Z1 - 7.5, 15, FT + 0.12)
    for (c, sz) in (((0, 0, 0.1), (y1 - y0, wd, 0.2)),):
        A.k = 0
    Ac = CAcc(remap={"wood": "char"})
    Ac.box("wood", M, (0, 0, 0.0), (y1 - y0, wd, 0.2))
    Ac.box("wood", M @ Matrix.Translation((0.5, 0, 0.12)), (0, 0, 0), (2.0, wd - 0.8, 0.12))
    A.merge(Ac)
    # 동쪽 주방 철문: 밖으로 40° (그을림)
    s, a, b, y1 = E_DOOR
    leaf_box(PA, s, a + 0.2, 1, 40, -0.5, b - a - 0.4, FT + 0.1, y1 - 0.2,
             [(0.0, b - a - 0.4, FT + 0.1, y1 - 0.2, -0.08, 0.08, "char"), (b - a - 1.2, b - a - 0.9, 4.0, 4.4, 0.08, 0.2, "metal")], inward=False)
    # 북쪽 뒷문 (창고): 나무문 안으로 100°
    s, a, b, y1 = N_DOOR
    leaf_box(PA, s, b - 0.2, -1, 100, -0.5, b - a - 0.4, FT + 0.1, y1 - 0.2,
             [(0.0, b - a - 0.4, FT + 0.1, y1 - 0.2, -0.1, 0.1, "wood"), (b - a - 1.2, b - a - 0.9, 4.0, 4.4, -0.22, -0.1, "metal")])
    # 2층 북쪽 철문 (바깥 계단 참): 안으로 95°
    s, a, b, y1 = N2_DOOR
    leaf_box(PA, s, a + 0.2, 1, 95, -0.5, b - a - 0.4, F2T + 0.1, y1 - 0.2,
             [(0.0, b - a - 0.4, F2T + 0.1, y1 - 0.2, -0.08, 0.08, "metal"), (b - a - 1.2, b - a - 0.9, F2T + 3.8, F2T + 4.2, -0.2, -0.08, "dark")])


class CAcc(Acc):
    """재질 바꿔 쓰기 (탄 소품) 가능한 Acc."""
    def __init__(self, remap=None):
        super().__init__(); self.remap = remap or {}

    def _get(self, mat):
        return self.parts.setdefault((self.k, self.remap.get(mat, mat)), ([], []))

    def merge(self, other):
        for key, (vs, fs) in other.parts.items():
            mv, mf = self.parts.setdefault(key, ([], []))
            b = len(mv); mv.extend(vs); mf.extend([[i + b for i in f] for f in fs])
        other.parts = {}


# ---------------- 소품 (Acc: 로컬 x 앞, y 왼, z 위) ----------------
def disc(A, mat, M, c, r, h, seg=14):
    A.cyl(mat, M, (c[0], c[1], c[2]), (c[0], c[1], c[2] + h), r, seg)


def bistro_table(PA, A, M, rng):
    disc(A, "metal", M, (0, 0, 0), 0.9, 0.12, 10)
    A.cyl("metal", M, (0, 0, 0.12), (0, 0, 2.9), 0.12, 6, caps=False)
    disc(A, "wood", M, (0, 0, 2.9), 1.6, 0.15, 14)
    return (3.2, 3.2, 3.1)


def cafe_chair(PA, A, M, rng, tip=0.0):
    Mt = M
    if tip:
        Mt = M @ Matrix.Translation((0, 0, 0.0)) @ Matrix.Rotation(math.radians(tip), 4, 'Y')
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("wood", Mt, (sx * 0.6, sy * 0.6, 0.92), (0.14, 0.14, 1.84), bottom=False)
    A.box("wood", Mt, (0, 0, 1.92), (1.6, 1.6, 0.16))
    for sy in (-1, 1):
        A.box("wood", Mt, (-0.72, sy * 0.6, 2.9), (0.14, 0.14, 1.8))
    for z in (2.6, 3.3):
        A.box("wood", Mt, (-0.72, 0, z), (0.1, 1.06, 0.3))
    return (1.7, 1.7, 3.8)


def booth(PA, A, M, rng, L=7.0):
    """칸막이 의자 한쪽 (앞 = +x). 등받이 높이 4.6."""
    A.box("wood", M, (0, 0, 0.8), (2.4, L, 1.6), bottom=False)
    A.box("seat", M, (0.1, 0, 1.72), (2.3, L - 0.3, 0.3))
    A.box("wood", M, (-1.0, 0, 3.05), (0.5, L, 3.1))
    A.box("seat", M, (-0.62, 0, 3.1), (0.2, L - 0.3, 2.5))
    return (2.5, L, 4.6)


def booth_table(PA, A, M, rng, L=3.6):
    A.box("wood", M, (0, 0, 3.0), (3.0, L, 0.18))
    A.box("metal", M, (0, 0, 1.5), (0.3, 0.3, 2.9), bottom=False)
    A.box("metal", M, (0, 0, 0.05), (1.6, 1.0, 0.1), bottom=False)
    return (3.0, L, 3.1)


def bar_counter(PA, A, M, rng, L=30.0, menu=False):
    """바 (앞 = +x 손님 쪽), 높이 4.2, 깊이 2.6. 타서 앞판 일부가 숯."""
    A.box("wood", M, (0, 0, 2.0), (2.2, L, 4.0), bottom=False)
    A.box("wood_l", M, (0.1, 0, 4.08), (2.8, L + 0.3, 0.2))
    A.box("metal", M, (1.6, 0, 0.7), (0.12, L - 0.6, 0.12))
    for y in np.linspace(-L / 2 + 0.8, L / 2 - 0.8, max(2, int(L // 4))):
        A.box("metal", M, (1.35, y, 0.35), (0.6, 0.1, 0.1))
    return (2.8, L, 4.3)


def espresso(PA, A, M, rng):
    A.box("steel", M, (0, 0, 0.9), (1.8, 3.2, 1.8))
    A.box("steel", M, (0, 0, 1.9), (1.6, 3.0, 0.24))
    for y in (-0.8, 0.8):
        A.box("dark", M, (0.95, y, 1.1), (0.3, 0.5, 0.4))
        A.cyl("dark", M, (1.2, y, 1.1), (1.7, y, 1.1), 0.06, 4)
    A.box("metal", M, (0.95, 0, 0.12), (0.5, 2.8, 0.2))
    for i in range(rng.randint(2, 4)):
        disc(A, "ceramic", M, (rng.uniform(-0.5, 0.5), rng.uniform(-1.2, 1.2), 2.04), 0.18, 0.28, 6)
    return (2.0, 3.2, 2.4)


def grinder(PA, A, M, rng):
    A.box("dark", M, (0, 0, 0.7), (0.9, 0.9, 1.4))
    A.cyl("glass", M, (0, 0, 1.4), (0, 0, 2.2), 0.35, 6)
    return (0.9, 0.9, 2.2)


def register_(PA, A, M, rng):
    A.box("dark", M, (0, 0, 0.25), (1.2, 1.4, 0.5))
    A.box("dark", M @ Matrix.Translation((0.2, 0, 0.6)) @ Matrix.Rotation(math.radians(-25), 4, 'Y'), (0, 0, 0.25), (0.8, 1.1, 0.5))
    A.box("metal", M, (0.85, 0, 0.18), (0.5, 1.0, 0.3))
    return (1.6, 1.4, 1.0)


def back_bar(PA, A, M, rng, L=26.0, H=8.0):
    """바 뒤 선반 (앞 = +x). 아래 수납장 + 위 선반 2단 (컵·병·통), 가운데 메뉴 칠판."""
    A.box("wood", M, (0, 0, 1.8), (1.4, L, 3.6), bottom=False)
    A.box("wood_l", M, (0.05, 0, 3.68), (1.5, L, 0.2))
    A.box("wood", M, (-0.55, 0, (H + 3.8) / 2), (0.3, L, H - 3.8))
    for z in (5.4, 7.0):
        A.box("wood", M, (-0.1, 0, z), (0.9, L, 0.12))
        y = -L / 2 + 0.5
        while y < L / 2 - 0.5:
            if abs(y) < 3.2:
                y += 0.5; continue
            r = rng.random()
            if r < 0.45:
                disc(A, "glass" if rng.random() < 0.5 else "ceramic", M, (-0.1, y, z + 0.03), rng.uniform(0.15, 0.3), rng.uniform(0.4, 1.0), 6)
            elif r < 0.6:
                A.box("box", M @ Matrix.Rotation(math.radians(rng.uniform(-10, 10)), 4, 'Z'), (-0.1, y, z + 0.03 + 0.35), (0.6, 0.6, 0.7))
            y += rng.uniform(0.5, 0.9)
    # 메뉴 칠판 (위 선반 사이 가운데, 텍스처 면)
    A.box("wood", M, (-0.32, 0, 6.2), (0.15, 6.0, 3.0))
    return (1.6, L, H)


def menu_face(PA, M):
    """back_bar 의 칠판 앞면 (텍스처 0..1)."""
    pts = [M @ Vector((-0.24, y, z)) for (y, z) in ((2.85, 4.85), (-2.85, 4.85), (-2.85, 7.55), (2.85, 7.55))]
    PA.face("menu", pts, [(0, 0), (1, 0), (1, 1), (0, 1)])


def k_counter(PA, A, M, rng, L=8.0, stove=False, sink=False):
    """주방 조리대 (앞 = +x), 높이 3.6, 깊이 2.4. 그을린 스테인리스."""
    A.box("steel", M, (0, 0, 1.7), (2.3, L, 3.4), bottom=False)
    A.box("steel", M, (0.05, 0, 3.48), (2.4, L, 0.2))
    for y in np.linspace(-L / 2 + 1.0, L / 2 - 1.0, max(1, int(L // 2.5))):
        A.box("dark", M, (1.17, y, 2.6), (0.08, 1.6, 0.12))
    if stove:
        for (x, y) in ((-0.5, -L / 4), (0.5, -L / 4), (-0.5, L / 4), (0.5, L / 4)):
            A.cyl("dark", M, (x, y, 3.56), (x, y, 3.72), 0.4, 8)
    if sink:
        A.box("metal", M, (0.1, 0, 3.58), (1.6, 2.4, 0.1))
        A.cyl("metal", M, (-0.8, 0, 3.6), (-0.8, 0, 4.6), 0.07, 5)
        A.cyl("metal", M, (-0.8, 0, 4.6), (-0.2, 0, 4.6), 0.06, 5)
    return (2.4, L, 3.8)


def fridge(PA, A, M, rng):
    A.box("steel", M, (0, 0, 4.0), (2.6, 3.6, 8.0), bottom=False)
    Md = M @ Matrix.Translation((1.3, -1.75, 0)) @ Matrix.Rotation(math.radians(80), 4, 'Z')
    A.box("steel", Md, (0.1, 1.75, 4.6), (0.2, 3.4, 6.6))
    A.box("dark", M, (1.38, 0, 4.6), (0.08, 3.2, 6.4))
    for z in (2.4, 4.0, 5.6):
        A.box("metal", M, (0.4, 0, z), (1.6, 3.2, 0.08))
    return (2.8, 3.8, 8.0)


def hood(PA, A, M, rng, L=9.0):
    """천장에서 내려온 후드 (위가 천장 속 0.1). M 의 z 0 = 천장."""
    A.box("steel", M, (0, 0, -1.4), (3.0, L, 1.6))
    A.box("steel", M, (-0.5, 0, -0.3), (1.6, L * 0.4, 0.8))
    return (3.0, L, 2.2)


def shelf_k(PA, A, M, rng, L=6.0):
    for sx in (-1, 1):
        A.box("steel", M, (0, sx * (L / 2 - 0.1), 3.5), (1.4, 0.15, 7.0), bottom=False)
    for z in (0.5, 2.5, 4.5, 6.5):
        A.box("steel", M, (0, 0, z), (1.4, L, 0.1))
        if z < 6:
            for k in range(rng.randint(1, 3)):
                disc(A, rng.choice(["metal", "steel", "char"]), M, (0, rng.uniform(-L / 2 + 0.8, L / 2 - 0.8), z + 0.02), rng.uniform(0.3, 0.6), rng.uniform(0.4, 0.9), 8)
    return (1.4, L, 7.0)


def sacks(PA, A, M, rng, n=6):
    """나무 깔판 + 커피 자루 더미."""
    for i in range(5):
        A.box("wood", M, (0, -1.6 + i * 0.8, 0.45), (3.6, 0.5, 0.12))
    for x in (-1.6, 0, 1.6):
        A.box("wood", M, (x, 0, 0.2), (0.4, 3.6, 0.4), bottom=False)
    for i in range(n):
        lay = i // 3
        x = -0.9 + (i % 3 % 2) * 1.8 + rng.uniform(-0.15, 0.15)
        y = -1.0 + (i % 3) * 1.0 + rng.uniform(-0.1, 0.1)
        Mi = M @ Matrix.Translation((x * 0.5, y, 0.51 + lay * 0.88 + 0.45)) @ Matrix.Rotation(math.radians(rng.uniform(-14, 14)), 4, 'Z') @ Matrix.Rotation(math.radians(rng.uniform(-4, 4)), 4, 'X')
        A.box("sack", Mi, (0, 0, 0), (2.2, 1.3, 0.95))
        A.box("sack", Mi, (0, 0, 0.5), (1.9, 1.1, 0.12))
    return (3.6, 3.6, 2.6)


def roaster(PA, A, M, rng, ceil_rel=RB - F2T):
    """커피 로스터 (앞 = +x): 받침 상자, 가로 드럼, 위 깔때기, 옆 둥근 식힘 판, 굴뚝(천장 속 0.1)."""
    A.box("char", M, (0, 0, 1.6), (3.4, 3.4, 3.2), bottom=False)
    A.cyl("char", M, (1.9, -0.0, 4.6), (-1.6, 0.0, 4.6), 1.5, 14)
    A.box("metal", M, (1.95, 0, 4.6), (0.15, 2.4, 2.4))
    A.cyl("dark", M, (2.0, 0, 4.0), (2.6, 0, 4.0), 0.25, 6)
    for k in range(4):
        r0, r1, z0 = 0.4 + k * 0.25, 0.65 + k * 0.25, 6.0 + k * 0.4
        A.cyl("char", M, (0, 0, z0), (0, 0, z0 + 0.4), r1, 10, caps=(k == 3))
    disc(A, "char", M, (3.4, 0, 0), 0.5, 2.0, 8)
    disc(A, "char", M, (3.4, 0, 2.0), 2.0, 0.6, 18)
    A.cyl("metal", M, (-1.2, 0, 6.0), (-1.2, 0, ceil_rel + 0.1), 0.35, 8)
    return (5.6, 4.2, 7.6)


def sofa(PA, A, M, rng, L=8.0):
    A.box("wood", M, (0, 0, 0.3), (3.2, L, 0.6), bottom=False)
    A.box("fabric", M, (0.1, 0, 1.1), (2.9, L - 1.2, 1.1))
    A.box("fabric", M, (-1.2, 0, 1.88), (0.8, L - 0.1, 2.6))
    for sy in (-1, 1):
        A.box("fabric", M, (0.0, sy * (L / 2 - 0.4), 1.68), (3.1, 0.8, 2.2))
    return (3.2, L, 3.6)


def armchair(PA, A, M, rng):
    return sofa(PA, A, M, rng, L=3.6)


def coffee_table(PA, A, M, rng):
    A.box("wood", M, (0, 0, 1.6), (3.6, 2.2, 0.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("wood", M, (sx * 1.6, sy * 0.9, 0.78), (0.2, 0.2, 1.56), bottom=False)
    A.box("wood", M, (0, 0, 0.5), (3.2, 1.8, 0.1))
    return (3.6, 2.2, 1.7)


def bookcase(PA, A, M, rng, L=6.0, H=9.0):
    A.box("wood", M, (-0.55, 0, H / 2), (0.15, L, H), bottom=False)
    for sy in (-1, 1):
        A.box("wood", M, (0, sy * (L / 2 - 0.1), H / 2), (1.3, 0.2, H), bottom=False)
    for z in (0.3, 2.3, 4.3, 6.3, H - 0.1):
        A.box("wood", M, (0, 0, z), (1.3, L - 0.4, 0.15))
        if z < H - 1:
            y = -L / 2 + 0.4
            while y < L / 2 - 0.6:
                w = rng.uniform(0.15, 0.4); h = rng.uniform(1.0, 1.6)
                if rng.random() < 0.7:
                    A.box(rng.choice(["box", "paper", "seat", "fabric"]), M @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, 'X'),
                          (0.0, y + w / 2, z + 0.08 + h / 2 - 0.03), (0.9, w, h))
                y += w + rng.uniform(0.0, 0.2)
    return (1.4, L, H)


def pot_plant(PA, A, M, rng):
    A.cyl("ceramic", M, (0, 0, 0.0), (0, 0, 1.8), 0.8, 10, caps=False)
    disc(A, "ceramic", M, (0, 0, 0.0), 0.75, 0.1, 10)
    disc(A, "plant", M, (0, 0, 1.75), 0.7, 0.1, 8)
    for k in range(rng.randint(4, 7)):
        a = rng.uniform(0, 6.28); ln = rng.uniform(1.2, 2.6)
        A.cyl("plant", M, (math.cos(a) * 0.2, math.sin(a) * 0.2, 1.8), (math.cos(a) * 0.9, math.sin(a) * 0.9, 1.8 + ln), 0.05, 4, caps=False)
    return (1.7, 1.7, 4.0)


def planter(PA, A, M, rng, L=7.0):
    for sx in (-1, 1):
        A.box("wood", M, (sx * 1.05, 0, 1.2), (0.3, L, 2.4), bottom=False)
        A.box("wood", M, (0, sx * (L / 2 - 0.15), 1.2), (1.85, 0.3, 2.4), bottom=False)
    A.box("plant", M, (0, 0, 1.95), (1.85, L - 0.55, 0.2))
    for k in range(int(L * 1.2)):
        x, y = rng.uniform(-0.8, 0.8), rng.uniform(-L / 2 + 0.5, L / 2 - 0.5)
        A.cyl("plant", M, (x, y, 2.0), (x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), 2.4 + rng.uniform(0.8, 2.2)), 0.05, 4, caps=False)
    return (2.4, L, 2.4)


def desk_(PA, A, M, rng):
    return desk(A, M, rng)


def chair_o(PA, A, M, rng):
    return chair(A, M, rng)


def shelf_(PA, A, M, rng, L=5.0):
    return shelf(A, M, rng, L=L)


def boxes_(PA, A, M, rng):
    return boxes(A, M, rng)


def cabinet_f(PA, A, M, rng):
    A.box("paint", M, (0, 0, 3.0), (2.0, 2.4, 6.0), bottom=False)
    for k in range(4):
        out = 1.0 if (k == 1 and rng.random() < 0.6) else 0.0
        A.box("paint", M, (1.05 + out, 0, 0.8 + k * 1.45), (0.12, 2.1, 1.2))
    return (2.2, 2.4, 6.0)


def water_tank(PA, A, M, rng):
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("metal", M, (sx * 2.2, sy * 2.2, 1.0), (0.3, 0.3, 2.0), bottom=False)
    A.box("metal", M, (0, 0, 2.1), (5.0, 5.0, 0.25))
    A.cyl("steel", M, (0, 0, 2.22), (0, 0, 7.2), 2.3, 16)
    return (5.0, 5.0, 7.2)


def ac_unit(PA, A, M, rng):
    A.box("steel", M, (0, 0, 1.8), (4.0, 3.0, 3.6), bottom=False)
    A.cyl("dark", M, (0, 0, 3.56), (0, 0, 3.7), 1.1, 12)
    return (4.0, 3.0, 3.7)


def umbrella(PA, A, M, rng, closed=True):
    disc(A, "metal", M, (0, 0, 0), 0.9, 0.2, 10)
    A.cyl("metal", M, (0, 0, 0.2), (0, 0, 7.0), 0.08, 5, caps=False)
    if closed:
        for k in range(8):
            a = 2 * math.pi * k / 8
            A.poly("canvas", [M @ Vector((0, 0, 7.0)), M @ Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 3.2)),
                              M @ Vector((math.cos(a + 0.785) * 0.45, math.sin(a + 0.785) * 0.45, 3.2))])
    return (1.8, 1.8, 7.0)


def litter(A, rng, x0, x1, z0, z1, n, y, blocked_fn, kinds=("paper",)):
    k = tries = 0
    while k < n and tries < n * 30:
        tries += 1
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if blocked_fn(x, z, y):
            continue
        k += 1
        kind = rng.choice(kinds)
        if kind == "paper":
            flat_litter(A, tf(x, z, 0, y), rng, "paper", (rng.uniform(0.6, 1.1), rng.uniform(0.8, 1.3)), 0.03)
        elif kind == "cup":
            Mt = tf(x, z, rng.uniform(0, 360), y - 0.02) @ Matrix.Rotation(math.radians(90), 4, 'Y')
            A.cyl("ceramic", Mt, (-0.18, 0, 0), (-0.18, 0, 0.35), 0.17, 6)
        elif kind == "ash":
            Mt = tf(x, z, rng.uniform(0, 360), y - 0.03)
            for j in range(rng.randint(2, 4)):
                A.box("char", Mt @ Matrix.Rotation(math.radians(rng.uniform(0, 90)), 4, 'Z'),
                      (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0.05), (rng.uniform(0.4, 1.2), rng.uniform(0.3, 0.8), rng.uniform(0.1, 0.25)), bottom=False)
        elif kind == "board":
            Mt = tf(x, z, rng.uniform(0, 360), y - 0.02) @ Matrix.Rotation(math.radians(rng.uniform(2, 6)), 4, 'X')
            A.box("char", Mt, (0, 0, 0.1), (rng.uniform(2.0, 4.5), 0.5, 0.14))


# ---------------- 소품 배치 ----------------
FOOT = []    # (층 y, x0, x1, z0, z1) 바닥 차지 — 어지름이 피함


def foot(y, x, z, sx, sz):
    FOOT.append((y, x - sx / 2, x + sx / 2, z - sz / 2, z + sz / 2))


def blocked(x, z, y):
    for (fy, a, b, c, d) in FOOT:
        if abs(fy - y) < 1 and a - 0.4 < x < b + 0.4 and c - 0.4 < z < d + 0.4:
            return True
    if y < 1:
        if x < X0 + 1.6 or x > X1 - 1.6 or z < Z0 + 1.6 or z > Z1 - 1.6:
            return True
        if -48 < x < -38.6 and -41.5 < z < -12.5:       # 계단
            return True
        if 27 < x < 37 and -44 < z < -17:                # 잔해 경사로
            return True
        for (a, b, c, d) in ((-7.4, 48.6, -12.4, -10.6), (12.6, 14.4, -50, -12), (-17.4, 13.4, -22.4, -20.6), (-17.4, -15.6, -50, -22)):
            if a < x < b and c < z < d:
                return True
    elif y < 20:
        if x < X0 + 1.6 or x > X1 - 1.6 or z < Z0 + 1.6 or z > Z1 - 1.6:
            return True
        if (x < -38.6 and z < -12.5) or (x < -30.6 and z < -40.5) or (-39.4 < x < -30.6 and -41.4 < z < -12.6):
            return True
        if 22.5 < x < 41.5 and -43.5 < z < -24.5:
            return True
        for (a, b, c, d) in ((-31.4, 48.6, -12.4, -10.6), (-31.4, -29.6, -50, -12), (-7.4, -5.6, -50, -12)):
            if a < x < b and c < z < d:
                return True
    else:
        if x < X0 + 1.6 or x > X1 - 1.6 or z < Z0 + 1.6 or z > Z1 - 1.6:
            return True
        if -41.6 < x < -28.4 and -43.6 < z < -10.4:
            return True
    return False


def P_(PA, A, fn, x, z, yaw=0.0, y=FT, collide=True, burnt=False, **kw):
    if burnt:
        Ab = CAcc(remap={"wood": "char", "wood_l": "char", "seat": "char", "fabric": "char", "steel": "char", "paint": "char", "box": "char", "paper": "char"})
        Ab.rng = A.rng
        L, Wd, H = place(PA, Ab, fn, x, z, yaw, y=y, collide=collide, **kw)
        A.merge(Ab)
    else:
        L, Wd, H = place(PA, A, fn, x, z, yaw, y=y, collide=collide, **kw)
    a = math.radians(yaw)
    foot(y, x, z, abs(L * math.cos(a)) + abs(Wd * math.sin(a)), abs(L * math.sin(a)) + abs(Wd * math.cos(a)))
    return (L, Wd, H)


def pendant(A, x, z, ceil, drop=3.0, fallen=False, rng=None):
    """천장 늘어진 등 (줄 + 갓). fallen = 바닥에 떨어진 갓 + 늘어진 줄."""
    M = Matrix.Translation(B((x, 0, z)))
    if not fallen:
        A.cyl("dark", M, (0, 0, ceil + 0.1), (0, 0, ceil - drop), 0.04, 4, caps=False)
        A.cyl("dark", M, (0, 0, ceil + 0.1), (0, 0, ceil - 0.15), 0.35, 8)
        top, bot, r0, r1 = ceil - drop, ceil - drop - 1.0, 0.25, 0.9
        for k in range(10):
            a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
            q = [M @ Vector((math.cos(a0) * r0, math.sin(a0) * r0, top)), M @ Vector((math.cos(a1) * r0, math.sin(a1) * r0, top)),
                 M @ Vector((math.cos(a1) * r1, math.sin(a1) * r1, bot)), M @ Vector((math.cos(a0) * r1, math.sin(a0) * r1, bot))]
            A.poly("metal", q); A.poly("metal", q[::-1])
        disc(A, "lamp", M, (0, 0, bot + 0.3), 0.3, 0.3, 6)
        return
    A.cyl("dark", M, (0, 0, ceil + 0.1), (0, 0, ceil - 0.15), 0.35, 8)
    A.cyl("dark", M, (0, 0, ceil + 0.1), (0, 0, ceil - 5.0), 0.04, 4, caps=False)
    Mt = M @ Matrix.Translation((1.5, 0.5, FT + 0.55)) @ Matrix.Rotation(math.radians(70), 4, 'Y')
    for k in range(10):
        a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        q = [Mt @ Vector((math.cos(a0) * 0.25, math.sin(a0) * 0.25, 0.5)), Mt @ Vector((math.cos(a1) * 0.25, math.sin(a1) * 0.25, 0.5)),
             Mt @ Vector((math.cos(a1) * 0.9, math.sin(a1) * 0.9, -0.5)), Mt @ Vector((math.cos(a0) * 0.9, math.sin(a0) * 0.9, -0.5))]
        A.poly("char", q); A.poly("char", q[::-1])


def props(PA, A, rng):
    FOOT.clear()
    # ===== 1층 홀 =====
    # 바 (앞 z −3..0 → 손님 쪽 남), 서쪽 꺾임 x −11..−8
    P_(PA, A, bar_counter, 4.0, -1.6, -90, L=29.6, burnt=False)
    P_(PA, A, bar_counter, -9.6, -7.2, 180, L=8.2, burnt=True)
    P_(PA, A, back_bar, 6.0, -10.0, -90, L=25.4)
    menu_face(PA, tf(6.0, -10.0, -90, FT - 0.03))
    P_(PA, A, espresso, 9.0, -1.4, -90, y=FT + 4.12, collide=False, burnt=True)
    P_(PA, A, grinder, 13.0, -1.6, -90, y=FT + 4.12, collide=False, burnt=True)
    P_(PA, A, register_, -2.0, -1.5, -90, y=FT + 4.12, collide=False)
    # 창가 둥근 탁자 + 의자 (남쪽 창 앞, 가운데 비움)
    for i, x in enumerate((-39.0, -21.0, -3.0, 15.0)):
        burnt = x > 10
        P_(PA, A, bistro_table, x, 45.5, 0, burnt=burnt)
        P_(PA, A, cafe_chair, x - 2.6, 45.5, 0, collide=False, burnt=burnt)
        P_(PA, A, cafe_chair, x + 2.6, 45.5, 180 + rng.uniform(-20, 20), collide=False, burnt=burnt, tip=(85 if i == 2 else 0))
    # 동쪽 창가
    for z in (15.0, 33.0):
        P_(PA, A, bistro_table, 44.0, z, 0)
        P_(PA, A, cafe_chair, 44.0, z - 2.7, 90, collide=False)
        P_(PA, A, cafe_chair, 44.0, z + 2.7, -90 + rng.uniform(-30, 30), collide=False)
    # 서쪽 벽 칸막이 의자 2쌍
    # (칸막이: 서쪽 벽에 붙여 남북으로 마주봄 → booth 앞 = +x 라 yaw ±90, 가운데 탁자는 벽에 붙임)
    for zc in (15.0, 37.0):
        P_(PA, A, booth, -44.4, zc - 3.6, -90, L=6.8)
        P_(PA, A, booth, -44.4, zc + 3.6, 90, L=6.8)
        P_(PA, A, booth_table, -45.6, zc, 0, L=4.2)
    # 넘어지고 탄 탁자·의자 (주방 문 앞)
    P_(PA, A, bistro_table, 24.0, -4.0, 0, burnt=True, collide=False) if False else None
    Mt = tf(25.0, -5.5, 30, FT - 0.05) @ Matrix.Translation((0, 0, 1.6)) @ Matrix.Rotation(math.radians(88), 4, 'Y')
    Ab = CAcc(remap={"wood": "char", "metal": "char"}); bistro_table(PA, Ab, Mt @ Matrix.Translation((0, 0, -1.6)), rng); A.merge(Ab)
    foot(FT, 25.0, -5.5, 3.4, 3.4); col_box(25.0, -5.5, 3.0, 3.0, 3.0, FT)
    P_(PA, A, cafe_chair, 20.0, -6.0, 40, collide=False, burnt=True, tip=88)
    # 늘어진 등
    for (x, z) in ((-39, 38), (-21, 38), (-3, 38), (15, 38), (-30, 20), (0, 20), (30, 20), (40, 4)):
        pendant(A, x, z, F2B, drop=rng.uniform(2.5, 3.5))
    pendant(A, 20, 10, F2B, fallen=True)
    # ===== 주방 (x 14..48, z −50..−12) =====
    P_(PA, A, k_counter, 46.6, -16.0, 180, L=6.0, burnt=True)                    # 동벽 (배식 창 아래 쪽은 비움)
    P_(PA, A, k_counter, 46.6, -24.5, 180, L=9.0, stove=True, burnt=True)
    hood_M = tf(46.3, -24.5, 180, F2B)
    Ah = CAcc(remap={"steel": "char"}); hood(PA, Ah, hood_M, rng, L=9.0); A.merge(Ah)
    P_(PA, A, k_counter, 20.2, -48.6, 90, L=11.8, sink=True, burnt=False)        # 북벽 서쪽
    P_(PA, A, fridge, 16.0, -14.4, -90)
    P_(PA, A, shelf_k, 46.8, -46.0, 180, L=6.0, burnt=True)
    for (x, z) in ((24, -16), (20, -28), (44, -40)):
        pendant(A, x, z, F2B, drop=1.0) if False else None
    # ===== 창고 (x −16..13, z −50..−22) =====
    P_(PA, A, shelf_, -14.4, -30.0, 90, L=6.0)
    P_(PA, A, shelf_, -14.4, -44.0, 90, L=6.0)
    P_(PA, A, shelf_, 10.0, -48.4, 0, L=5.0)
    P_(PA, A, sacks, 4.0, -26.0, 10)
    P_(PA, A, sacks, -9.0, -46.6, 0, n=4)
    P_(PA, A, boxes_, 8.0, -36.0, 30)
    # 계단 밑 앞 (x −38..−17, z −50..−12): 상자 조금
    P_(PA, A, boxes_, -21.0, -47.0, 0)
    # ===== 2층 라운지 (z −11..50) =====
    for (x, z, yaw) in ((-38.0, 47.4, 90), (-18.0, 47.4, 90), (2.0, 47.4, 90), (22.0, 47.4, 90)):
        P_(PA, A, sofa, x, z, yaw + 180, y=F2T, L=8.0)
        P_(PA, A, coffee_table, x, z - 4.6, 0, y=F2T)
    for z in (6.0, 26.0):
        P_(PA, A, sofa, 46.2, z, 180, y=F2T, L=8.0, burnt=(z < 10))
        P_(PA, A, armchair, 41.0, z - 6.0, -90, y=F2T)
    for z in (6.0, 26.0):
        P_(PA, A, bookcase, -47.1, z, 0, y=F2T, L=6.0)
    P_(PA, A, armchair, -42.0, 16.0, 0, y=F2T)
    for (x, z) in ((-46.5, 46.5), (46.5, 46.5), (46.0, -8.0), (-28.0, -8.6)):
        P_(PA, A, pot_plant, x, z, 0, y=F2T)
    for (x, z) in ((-30, 34), (0, 34), (30, 34), (-15, 12), (15, 12)):
        pendant(A, x, z, RB, drop=rng.uniform(2.5, 3.2))
    # ===== 사무실 (x −30..−7, z −50..−12) =====
    P_(PA, A, desk_, -18.5, -46.5, 90, y=F2T)
    P_(PA, A, chair_o, -18.5, -43.0, 90, y=F2T, collide=False)
    P_(PA, A, cabinet_f, -8.6, -30.0, 180, y=F2T)
    P_(PA, A, cabinet_f, -8.6, -27.4, 180, y=F2T)
    P_(PA, A, boxes_, -27.0, -46.0, 0, y=F2T)
    # ===== 로스터리 (x −6..48, z −50..−12) =====
    P_(PA, A, roaster, 2.0, -45.0, 90, y=F2T)
    P_(PA, A, sacks, 13.0, -46.4, 0, y=F2T)
    P_(PA, A, sacks, -2.0, -18.0, 0, y=F2T, n=5)
    P_(PA, A, sacks, 45.6, -17.0, 0, y=F2T, n=4, burnt=True)
    P_(PA, A, shelf_k, 46.8, -47.0, 180, y=F2T, L=5.0, burnt=True)
    # ===== 옥상 =====
    for (x, z) in ((-14.0, 30.0), (2.0, 30.0), (18.0, 30.0), (-6.0, 18.0), (10.0, 18.0)):
        P_(PA, A, bistro_table, x, z, 0, y=RT + 0.3)
        P_(PA, A, cafe_chair, x - 2.6, z, 0, y=RT + 0.3, collide=False, tip=(80 if x == 10.0 else 0))
        P_(PA, A, cafe_chair, x + 2.6, z, 180, y=RT + 0.3, collide=False)
    for x in (-40.0, -28.0, -16.0, 16.0, 28.0, 40.0):
        P_(PA, A, planter, x, 47.6, 90, y=RT, L=7.0)
    P_(PA, A, water_tank, 40.0, -44.0, 0, y=RT)
    P_(PA, A, ac_unit, 25.0, -46.0, 0, y=RT)
    P_(PA, A, umbrella, 34.0, 24.0, 0, y=RT)
    # ===== 바깥 =====
    P_(PA, A, cafe_chair, 6.0, Z1 + 3.0, 200, y=0.0, collide=False, tip=86)
    P_(PA, A, bistro_table, 0.0, Z1 + 3.5, 0, y=0.0)
    # ===== 바닥 어지름 =====
    litter(A, rng, -46, 46, 0, 48, 34, FT, blocked, kinds=("paper", "paper", "cup", "ash"))
    litter(A, rng, 15, 46, -48, -14, 18, FT, blocked, kinds=("ash", "ash", "board", "cup"))
    litter(A, rng, -15, 12, -48, -23, 8, FT, blocked, kinds=("paper",))
    litter(A, rng, -46, 46, -10, 48, 22, F2T, blocked, kinds=("paper", "cup"))
    litter(A, rng, -5, 46, -48, -13, 16, F2T, blocked, kinds=("ash", "board", "paper"))
    for (x, z) in ((-39, 50.0), (-21, 49.8), (-3, 50.2), (15, 49.6), (47.6, 15), (47.6, 33)):
        shards(A, tf(x, z - (1.4 if z > 49 else 0), rng.uniform(0, 90), FT), rng, rng.randint(6, 10))
    for (x, z) in ((-39, Z1 + 1.6), (-3, Z1 + 1.8), (15, Z1 + 2.2), (X1 + 1.8, 15)):
        shards(A, tf(x, z, rng.uniform(0, 90), 0.0), rng, rng.randint(5, 9))


# ---------------- 불탄 자리: 2층 구멍 둘레 · 잔해 경사로 ----------------
def beam(PA, mat, p0, p1, w, t, up=(0.0, 1.0, 0.0)):
    """로컬 점 p0 → p1 막대 (폭 w, 두께 t, 두께 방향 ≈ up)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    u = Vector(up); u = (u - d * u.dot(d)).normalized()
    sd = d.cross(u).normalized()
    cs = [tuple(p + sd * (sw * w / 2) + u * (su * t / 2)) for p in (p0, p1) for sw in (-1, 1) for su in (-1, 1)]
    lbox(PA, {k: mat for k in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)


def burn_hole(PA, A, rng):
    # 구멍 가장자리에서 삐져나온 탄 마루판: 바닥판 두께 속 0.3 에서 시작 → 구멍 쪽으로 0.6~2.4, 끝이 아래로 처짐
    edges = (((23.0, -43.0), (1, 0), (0, 1)), ((23.0, -25.0), (1, 0), (0, -1)), ((23.0, -43.0), (0, 1), (1, 0)), ((41.0, -43.0), (0, 1), (-1, 0)))
    for (o, along, into) in edges:
        k = 0.0
        while k < 17.5:
            wd = rng.uniform(0.6, 1.0)
            if rng.random() < 0.55 and k + wd < 17.8:
                ln = rng.uniform(0.6, 2.4); drop = math.radians(rng.uniform(2, 14))
                y = F2T - 0.16
                cx, cz = o[0] + along[0] * (k + wd / 2), o[1] + along[1] * (k + wd / 2)
                p0 = (cx - into[0] * 0.3, y, cz - into[1] * 0.3)
                p1 = (cx + into[0] * ln * math.cos(drop), y - ln * math.sin(drop), cz + into[1] * ln * math.cos(drop))
                beam(PA, "char", p0, p1, wd - 0.08, 0.14)
            k += wd
    # 서쪽 가장자리에서 주방으로 꺾여 매달린 탄 장선 3
    for (z, ang) in ((-40.0, 38), (-33.0, 52), (-28.0, 30)):
        a = math.radians(ang)
        beam(PA, "char", (22.75, F2B + 0.35, z), (23.0 + 6.0 * math.cos(a), F2B + 0.35 - 6.0 * math.sin(a), z), 0.7, 0.9)
    # 잔해 경사로: 떨어진 2층 바닥 덩어리 (윗면 = 탄 마루, 밑 = 천장)
    p_top, p_bot = Vector((32.0, 16.25, -42.95)), Vector((32.0, 0.9, -19.0))
    d = (p_top - p_bot); L = d.length; d.normalize()
    nrm = Vector((0, 1, 0)) - d * d.y; nrm.normalize()
    side = d.cross(nrm).normalized()
    def P(s, t, h):
        q = p_bot + d * s + side * t + nrm * h
        return (q.x, q.y, q.z)
    lbox(PA, {"-u": "char", "+u": "char", "-y": "char", "+y": "char", "-w": "ceil", "+w": "char"},
         [P(s, t, h) for s in (0.0, L) for t in (-4.0, 4.0) for h in (-0.7, 0.0)])
    # 경사로 위 걸친 들보 3 (윗면에 0.03 박힘)
    for (s_, t_, rot) in ((6.0, -1.0, 25), (13.0, 1.5, -15), (20.0, -1.8, 8)):
        q = Vector(P(s_, t_, 0.3)); r = math.radians(rot)
        dirv = side * math.cos(r) + d * math.sin(r)
        beam(PA, "char", tuple(q - dirv * 2.6), tuple(q + dirv * 2.6), 0.6, 0.66, up=tuple(nrm))
    # 경사로 발치·옆 콘크리트·회반죽 덩어리
    Ac = CAcc()
    for k in range(9):
        x = rng.uniform(28.5, 35.5); z = rng.uniform(-18.6, -15.5)
        if rng.random() < 0.5:
            x = rng.choice([rng.uniform(25.5, 27.4), rng.uniform(36.6, 38.5)]); z = rng.uniform(-30, -17)
        s_ = rng.uniform(0.6, 1.6)
        M = tf(x, z, rng.uniform(0, 360), FT - 0.1) @ Matrix.Rotation(math.radians(rng.uniform(-20, 20)), 4, 'X')
        Ac.box(rng.choice(["rubble", "char", "rubble"]), M, (0, 0, s_ * 0.35), (s_ * rng.uniform(1.0, 1.8), s_, s_ * 0.8), bottom=False)
    A.merge(Ac)
    ramp_col((32.0, FT, -18.06), (32.0, 16.25, -42.95), 8.0)
    col_box(26.6, -23.0, 2.2, 10, 1.4, FT)
    col_box(37.4, -23.0, 2.2, 10, 1.4, FT)


# ---------------- 그을음 ----------------
SOOT_K = [0]


def soot_q(PA, pts, nrm, cell, flip=False):
    """그을음 판. 판마다 법선 쪽으로 0~0.024 더 띄워 판끼리 같은 평면이 안 되게."""
    SOOT_K[0] += 1
    e = 0.006 * (SOOT_K[0] % 5)
    nv = Vector(nrm).normalized()
    pts = [tuple(Vector(p) + nv * e) for p in pts]
    row, col = cell // 2, cell % 2
    u0, u1 = col * 0.5 + 0.01, col * 0.5 + 0.49
    v0, v1 = 1 - (row + 1) * 0.5 + 0.01, 1 - row * 0.5 - 0.01
    if flip:
        u0, u1 = u1, u0
    face_n(PA, "soot", pts, nrm, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def soot_wall(PA, side, um, y0, wd, ht, cell, inner=False, flip=False, off=0.04):
    """벽 바깥(inner=False) 또는 안쪽 면에 그을음 (아래 y0, 가운데 um)."""
    w = off if not inner else -1.0 - off
    a, b = um - wd / 2, um + wd / 2
    pts = [WP(side, a, y0, w), WP(side, b, y0, w), WP(side, b, y0 + ht, w), WP(side, a, y0 + ht, w)]
    if not inner and side in ("E", "N") or inner and side in ("S", "W"):
        pts = [pts[1], pts[0], pts[3], pts[2]]
    soot_q(PA, pts, side_n(side, -1 if inner else 1), cell, flip)


def soot_plane(PA, axis, c, a0, a1, b0, b1, nsgn, cell, flip=False):
    """축 평면 (axis 0 = x=c 면 (a=z, b=y), 1 = y=c 면 (a=x, b=z), 2 = z=c 면 (a=x, b=y))."""
    if axis == 0:
        pts = [(c, b0, a0), (c, b0, a1), (c, b1, a1), (c, b1, a0)]
        if nsgn < 0:
            pts = [(c, b0, a1), (c, b0, a0), (c, b1, a0), (c, b1, a1)]
        n = (nsgn, 0, 0)
    elif axis == 1:
        pts = [(a0, c, b1), (a1, c, b1), (a1, c, b0), (a0, c, b0)] if nsgn < 0 else [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
        n = (0, nsgn, 0)
    else:
        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
        if nsgn < 0:
            pts = [(a1, b0, c), (a0, b0, c), (a0, b1, c), (a1, b1, c)]
        n = (0, 0, nsgn)
    soot_q(PA, pts, n, cell, flip)


def soot_all(PA, rng):
    o = 0.04
    # 바깥: 주방 북쪽 창 위 (진함), 동쪽 뒷문 위, 동쪽 2층 로스터리 창 위, 남쪽 정문·바 쪽 창 위
    soot_wall(PA, "N", 28.0, 9.0, 13.0, 14.0, 0)
    soot_wall(PA, "E", -38.0, 9.4, 9.0, 11.0, 1)
    soot_wall(PA, "E", -18.0, 27.0, 11.0, 7.5, 0, flip=True)
    soot_wall(PA, "E", 0.0, 27.0, 10.0, 6.0, 1)
    soot_wall(PA, "N", 36.0, 25.4, 8.0, 7.0, 1)
    soot_wall(PA, "S", 15.0, 12.0, 13.0, 9.0, 0)
    soot_wall(PA, "S", 34.0, 11.0, 11.0, 8.0, 1, flip=True)
    soot_wall(PA, "E", 15.0, 12.0, 12.0, 7.0, 1)
    # 주방 안 (벽·천장)
    soot_plane(PA, 2, -50.0 + o, 15.0, 47.0, 4.0, 15.4, 1, 3)                    # 북벽 안쪽 (z = −50 면, +z 를 봄)
    soot_plane(PA, 0, 48.0 - o, -49.5, -12.5, 5.0, 15.4, -1, 3)                  # 동벽 안쪽
    soot_plane(PA, 0, 14.0 + o, -49.5, -12.5, 6.0, 15.4, 1, 3, flip=True)       # 주방 서벽 (주방 쪽)
    soot_plane(PA, 2, -12.0 - o, 14.5, 47.5, 7.0, 15.4, -1, 3)                   # 주방 남벽 (주방 쪽)
    soot_plane(PA, 1, F2B - o, 14.5, 47.5, -49.5, -43.2, -1, 2)                  # 천장 (구멍 북쪽)
    soot_plane(PA, 1, F2B - o, 14.5, 22.8, -49.5, -12.5, -1, 2)
    soot_plane(PA, 1, F2B - o, 41.2, 47.5, -49.5, -12.5, -1, 2, flip=True)
    soot_plane(PA, 1, F2B - o, 14.5, 47.5, -24.8, -12.5, -1, 2)
    # 홀: 주방 문 위·배식 창 위 (주방 남벽 홀 쪽), 홀 천장
    soot_plane(PA, 2, -11.0 + o, 18.0, 34.0, 8.6, 15.2, 1, 0)
    soot_plane(PA, 2, -11.0 + o, 33.0, 47.0, 7.5, 13.5, 1, 1)
    soot_plane(PA, 1, F2B - o, 12.0, 47.5, -10.8, 6.0, -1, 2)
    # 2층 로스터리: 구멍 둘레 바닥, 벽, 천장
    soot_plane(PA, 1, F2T + o, 19.0, 45.0, -49.5, -43.1, 1, 2)
    soot_plane(PA, 1, F2T + o, 19.0, 22.9, -42.9, -25.1, 1, 2, flip=True)
    soot_plane(PA, 1, F2T + o, 41.1, 47.5, -42.9, -25.1, 1, 2)
    soot_plane(PA, 1, F2T + o, 19.0, 45.0, -24.9, -12.5, 1, 2, flip=True)
    soot_plane(PA, 1, RB - o, 14.0, 47.5, -49.5, -12.5, -1, 2)
    soot_plane(PA, 0, 48.0 - o, -49.5, -12.5, F2T + 4.0, RB - 0.1, -1, 3)
    soot_plane(PA, 2, -50.0 + o, 14.0, 47.5, F2T + 5.0, RB - 0.1, 1, 3)
    soot_plane(PA, 2, -11.0 + o, 22.0, 38.0, F2T + 3.0, RB - 0.1, 1, 0)          # 뚫린 벽 위 (라운지 쪽)
    soot_plane(PA, 2, -12.0 - o, 22.0, 38.0, F2T + 3.0, RB - 0.1, -1, 3)         # 같은 벽 로스터리 쪽


# ---------------- 바깥 철계단 ----------------
def ext_stair(PA, A, rng):
    Ac = CAcc()
    I = Matrix.Identity(4)
    def flight(x0, y0, x1, y1, z0, z1):
        n = 16
        dx = (x1 - x0) / n; dy = (y1 - y0) / n
        for i in range(n):
            xa = x0 + dx * i; xb = xa + dx
            y = y0 + dy * (i + 1)
            Ac.box("metal", Matrix.Translation(B(((xa + xb) / 2, y - 0.06, (z0 + z1) / 2))), (0, 0, 0), (abs(dx) + 0.1, z1 - z0 - 0.5, 0.12))
        for z in (z0 + 0.1, z1 - 0.1):
            a = Vector(B((x0, y0 - 0.5, z))); b = Vector(B((x1, y1 - 0.5, z)))
            Ac.cyl("metal", I, tuple(a), tuple(b), 0.22, 4)
            # 손잡이 + 기둥
            ha = Vector(B((x0, y0 + 3.2, z))); hb = Vector(B((x1, y1 + 3.2, z)))
            Ac.cyl("metal", I, tuple(ha), tuple(hb), 0.08, 5)
            for k in range(0, 9):
                t = k / 8
                p = Vector(B((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 0.3, z))); q = Vector(B((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 3.2, z)))
                Ac.cyl("metal", I, tuple(p), tuple(q), 0.05, 4, caps=False)
        ramp_col(((x0 + x1) / 2 - (x1 - x0) / 2, y0, (z0 + z1) / 2), ((x0 + x1) / 2 + (x1 - x0) / 2, y1, (z0 + z1) / 2), z1 - z0 - 0.4)
    flight(5.0, 0.0, 31.0, F2T, -63.0, -57.0)
    flight(31.0, F2T, 6.0, RT, -57.0, -51.45)
    # 참 (2층 x 31..41, z −63..−51.1 / 옥상 x 0..6, z −57..−51.1), 기둥
    for (x0, x1, z0, z1, y) in ((31.0, 41.0, -63.0, -51.45, F2T), (0.0, 6.0, -57.0, -51.6, RT)):
        Ac.box("metal", Matrix.Translation(B(((x0 + x1) / 2, y - 0.15, (z0 + z1) / 2))), (0, 0, 0), (x1 - x0, z1 - z0, 0.3))
        for (x, z) in ((x0 + 0.2, z0 + 0.2), (x1 - 0.2, z0 + 0.2), (x0 + 0.2, z1 - 0.3), (x1 - 0.2, z1 - 0.3)):
            Ac.box("metal", Matrix.Translation(B((x, 0.0, z))), (0, 0, (y - 0.28) / 2), (0.35, 0.35, y - 0.28), bottom=False)
        col_box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, 0.3, y - 0.3)
    # 2층 참 바깥 난간
    for (pa, pb) in (((41.0, -63.0), (41.0, -51.6)), ((31.0, -63.0), (41.0, -63.0))):
        Ac.cyl("metal", I, B((pa[0], F2T + 3.2, pa[1])), B((pb[0], F2T + 3.2, pb[1])), 0.08, 5)
        for t in np.linspace(0, 1, 6):
            x = pa[0] + (pb[0] - pa[0]) * t; z = pa[1] + (pb[1] - pa[1]) * t
            Ac.cyl("metal", I, B((x, F2T, z)), B((x, F2T + 3.2, z)), 0.05, 4, caps=False)
    Ac.cyl("metal", I, B((0.0, RT + 3.2, -57.0)), B((0.0, RT + 3.2, -51.8)), 0.08, 5)
    for k in range(4):
        z = -57 + k * 1.9
        Ac.cyl("metal", I, B((0.0, RT, z)), B((0.0, RT + 3.2, z)), 0.05, 4, caps=False)
    A.merge(Ac)


# ---------------- 옥상 데크·퍼걸러 ----------------
def roof_deck(PA, A, rng):
    Ac = CAcc()
    x0, x1, z0, z1 = -24.0, 30.0, 12.0, 38.0
    z = z0
    while z < z1 - 0.1:
        Ac.box("wood", Matrix.Translation(B(((x0 + x1) / 2, RT + 0.15, z + 0.45))), (0, 0, 0), (x1 - x0, 0.85, 0.3), bottom=False)
        z += 1.0
    col_box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, 0.3, RT)
    # 퍼걸러: 기둥 6, 보 2, 살 (한쪽 살 몇 개 떨어져 데크 위에)
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        for zz in (z0 + 0.5, z1 - 0.5):
            Ac.box("wood", Matrix.Translation(B((x, RT + 0.3, zz))), (0, 0, 4.5), (0.6, 0.6, 9.0), bottom=False)
            col_box(x, zz, 0.6, 0.6, 9.0, RT + 0.3)
    for zz in (z0 + 0.5, z1 - 0.5):
        Ac.box("wood", Matrix.Translation(B(((x0 + x1) / 2, RT + 9.6, zz))), (0, 0, 0), (x1 - x0 + 1.0, 0.5, 0.9))
    x = x0 + 1.5
    while x < x1 - 1.0:
        if rng.random() < 0.82:
            Ac.box("wood", Matrix.Translation(B((x, RT + 10.25, (z0 + z1) / 2))), (0, 0, 0), (0.35, z1 - z0 + 1.6, 0.4))
        elif rng.random() < 0.6:
            M = Matrix.Translation(B((x + 0.8, RT + 0.62, (z0 + z1) / 2 + rng.uniform(-6, 6)))) @ Matrix.Rotation(math.radians(rng.uniform(-30, 30)), 4, 'Z') @ Matrix.Rotation(math.radians(3), 4, 'X')
            Ac.box("wood", M, (0, 0, 0), (0.35, rng.uniform(8, 14), 0.4))
        x += 2.0
    A.merge(Ac)


# ---------------- 실내 나무 징두리 (홀 벽 아래, 벽에서 띄움 0, 뒷면 없음) ----------------
def wainscot(PA):
    y0, y1 = FT + 0.05, 4.2
    segs = [("x", -48.0, X0 + 1.0, -10.0, 50.0, 1), ("x", 48.0, X1 - 1.0, -10.6, 50.0, -1)]
    # 서·동 벽 안쪽 (창 구간은 창턱 아래만 → 창턱 2.8 아래로 높이 2.5)
    for (_, x, _, z0, z1, sgn) in segs:
        lb = []
        holes = [(w[1], w[2]) for w in F1_ARCH if w[0] == ("W" if sgn > 0 else "E")]
        cur = z0
        for (a, b) in sorted(holes):
            lb.append((cur, a, y1)); lb.append((a, b, 2.4)); cur = b
        lb.append((cur, z1, y1))
        for (a, b, top) in lb:
            if b - a < 0.2:
                continue
            xs = (x, x + 0.15 * sgn)
            cs = [(xx, yy, zz) for xx in sorted(xs) for yy in (y0, top) for zz in (a, b)]
            lbox(PA, {"-u": None if sgn > 0 else "wood", "+u": "wood" if sgn > 0 else None, "-y": None, "+y": "wood", "-w": "wood", "+w": "wood"}, cs)


# ---------------- 만들기 ----------------
def build_cafe(seed=31):
    global PCOLS, RAMPS
    PCOLS = []; RAMPS = []
    col = bpy.data.collections.get("Cafe")
    if col is None:
        col = bpy.data.collections.new("Cafe"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed)
    PA = PAcc()
    A = CAcc(); A.rng = random.Random(seed + 1)
    xs, ys, zs, G = shell_to_acc(PA)
    arches(PA)
    signs(PA, A)
    awnings(PA, A, rng)
    shutters(PA, A, rng)
    glass_all(PA, rng)
    doors(PA, A, rng)
    props(PA, A, rng)
    burn_hole(PA, A, rng)
    ext_stair(PA, A, rng)
    roof_deck(PA, A, rng)
    SOOT_K[0] = 0
    soot_all(PA, rng)
    acc_to_pacc(A, PA)
    res = PA.finish(col, prefix="Cafe_")
    cafe_shell_cols(xs, ys, zs, G)
    tot = sum(t for _, t in res)
    return "tris %d | %s | colliders %d ramps %d" % (tot, ", ".join("%s %d" % r for r in res), len(PCOLS), len(RAMPS))


def cafe_shell_cols(xs, ys, zs, G):
    S = np.isin(G, (EXT, SLAB, INT))
    used = np.zeros_like(S)
    nx, ny, nz = S.shape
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
        x0, x1, y0, y1, z0, z1 = xs[i], xs[i1], ys[j], ys[j1], zs[k], zs[k1]
        if min(x1 - x0, y1 - y0, z1 - z0) < 0.3:
            continue
        PCOLS.append((CF_ORIGIN[0] + (x0 + x1) / 2, CF_ORIGIN[1] + (y0 + y1) / 2, CF_ORIGIN[2] + (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0.0))
    # 안 계단 = 경사 2
    ramp_col((-43.5, FT, -41.0), (-43.5, F2T, -13.0), 9.0)
    ramp_col((-35.0, F2T, -13.0), (-35.0, RT, -41.0), 8.0)


def cafe_overlap(skip=("_IvyLeaves", "_IvyStems", "_Moss", "_soot")):
    from mathutils.bvhtree import BVHTree
    obs = [o for o in bpy.data.collections["Cafe"].objects if o.type == 'MESH' and not o.name.endswith(skip)]
    trees = {}
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        trees[o.name] = BVHTree.FromBMesh(bm); bm.free()
    out = []
    for i in range(len(obs)):
        for j in range(i + 1, len(obs)):
            n = len(trees[obs[i].name].overlap(trees[obs[j].name]))
            if n:
                out.append("%s~%s %d" % (obs[i].name[5:], obs[j].name[5:], n))
    return out


def grow_cafe(seed=57, count=10):
    from mathutils.bvhtree import BVHTree
    col = bpy.data.collections["Cafe"]
    g = Grower("Cafe", col, seed)
    a = g.ivy_walls(count, (3, 14), z_start=(0.5, 1.1))
    rep = g.finish()
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for suf in ("_IvyLeaves", "_IvyStems"):
        ob = bpy.data.objects.get("Cafe" + suf)
        if ob is None:
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        t = BVHTree.FromBMesh(bm)
        bad = set()
        for tt in trees:
            for i, j in t.overlap(tt):
                bad.add(i)
        for f in bm.faces:                      # 창·문으로 들어가 건물 안에 생긴 잎·줄기도 지움
            c = f.calc_center_median()
            if -48.6 < -c.x < 48.6 and -50.6 < c.y < 50.6 and c.z < RB + 0.5:
                bad.add(f.index)
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
        bm.to_mesh(ob.data); bm.free()
        cut_.append("%s -%d" % (suf, len(bad)))
    return "walls %d | %s | cut %s" % (a, rep, ", ".join(cut_))


def export_cafe(path=r"D:\god\exports\Cafe.fbx", centers=r"D:\god\exports\Cafe_centers.json"):
    import json
    objs = [o for o in bpy.data.collections["Cafe"].objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        out[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(out, open(centers, "w"), indent=1)
    open(r"D:\god\exports\Cafe_cols.txt", "w").write(";".join(",".join("%g" % round(v, 3) for v in c) for c in PCOLS))
    open(r"D:\god\exports\Cafe_ramps.txt", "w").write(";".join(",".join("%g" % round(v, 3) for v in c) for c in RAMPS))
    return "%s, %d objects" % (path, len(objs))


# ---- 덩굴 많이 (2026-12-09 사용자 "덩쿨 많이 추가") ----
# grow_cafe 대신 씀: 같은 Grower 로 벽 타고 오르는 줄 + 난간·띠·계단실에서 늘어지는 줄 + 옥상·처마 이끼.
# 덩굴·이끼 메시(Cafe_IvyLeaves/_IvyStems/_Moss)만 export_cafe_ivy() 로 따로 내보내 Studio 에서 바꿔 넣는다.
def grow_cafe2(seed=58):
    from mathutils.bvhtree import BVHTree
    col = bpy.data.collections["Cafe"]
    g = Grower("Cafe", col, seed)
    rep = []
    rep.append("walls %d" % g.ivy_walls(34, (5, 26), z_start=(0.5, 1.1)))          # 땅에서 2층·난간까지
    rep.append("parapet %d" % g.ivy_hang(28, (PT - 0.3, PT + 0.2), (3, 15)))        # 난간에서 늘어짐
    rep.append("band %d" % g.ivy_hang(12, (F2T + 0.2, F2T + 1.2), (2, 6)))          # 2층 띠에서 늘어짐
    rep.append("hut %d" % g.ivy_hang(8, (HUT[4] - 0.6, HUT[4] - 0.1), (3, 8)))      # 옥상 계단실
    rep.append("moss %d" % g.moss_tops(36, (1.0, 3.0), zmin=RT - 0.2))              # 옥상 바닥·난간 위
    rep.append("moss_low %d" % g.moss_tops(14, (0.8, 2.0), zmin=F2T - 1.0))         # 처마·창턱·띠 위
    rep.append(g.finish())
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for suf in ("_IvyLeaves", "_IvyStems", "_Moss"):
        ob = bpy.data.objects.get("Cafe" + suf)
        if ob is None:
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        t = BVHTree.FromBMesh(bm)
        bad = set()
        for tt in trees:
            for i, j in t.overlap(tt):
                bad.add(i)
        if suf != "_Moss":
            for f in bm.faces:                      # 창·문으로 들어가 건물 안에 생긴 잎·줄기
                c = f.calc_center_median()
                if -48.6 < -c.x < 48.6 and -50.6 < c.y < 50.6 and c.z < RB + 0.5:
                    bad.add(f.index)
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
        bm.to_mesh(ob.data); bm.free()
        cut_.append("%s -%d" % (suf, len(bad)))
    return " | ".join(rep) + " | cut " + ", ".join(cut_)


def ivy_clumps(g, clumps, per=(6, 9), spread=4.0, max_h=(8, 30), z_start=(0.5, 1.1), down=False, cap=4800, tries=60):
    """덩굴 덩어리: 벽 한 점을 고르고 그 둘레 ±spread 안에서 줄 여러 개를 키워 빽빽한 무더기로 (맵 옆 건물처럼).
    down=True 면 z_start 높이에서 아래로 늘어뜨림. cap = 이 Grower 의 잎 상한 (MeshPart 삼각형 2만 = 잎 5천)."""
    made = 0
    cx, cy = (g.mn.x + g.mx.x) / 2, (g.mn.y + g.mx.y) / 2
    far = max(g.mx.x - g.mn.x, g.mx.y - g.mn.y)
    for _ in range(clumps * tries):
        if made >= clumps or g.nleaf >= cap:
            break
        ang = g.rng.uniform(0, 2 * math.pi)
        zs = g.rng.uniform(*z_start)
        o = Vector((cx + math.cos(ang) * far, cy + math.sin(ang) * far, zs))
        tgt = Vector((cx + g.rng.uniform(-0.45, 0.45) * (g.mx.x - g.mn.x), cy + g.rng.uniform(-0.45, 0.45) * (g.mx.y - g.mn.y), zs))
        hit = g.tree.ray_cast(o, (tgt - o).normalized(), far * 2)
        if hit[0] is None or abs(hit[1].z) > 0.3:
            continue
        n = hit[1].normalized(); t = Vector((0, 0, 1)).cross(n).normalized()
        grown = 0
        hmax = g.rng.uniform(*max_h)
        for k in range(g.rng.randint(*per)):
            if g.nleaf >= cap:
                break
            q = hit[0] + t * g.rng.uniform(-spread, spread) + Vector((0, 0, g.rng.uniform(0, 1.5) * (-1 if down else 1)))
            h = g.tree.ray_cast(q + n * 1.0, -n, 2.0)
            if h[0] is None or h[1].dot(n) < 0.9:
                continue
            if g.climb(h[0], h[1], hmax * g.rng.uniform(0.45, 1.0), down=down) >= 3:
                grown += 1
        if grown:
            made += 1
    return made


def grow_cafe3(seed=58):
    """덩굴 더 많이 (사용자 2차 "많이"): grow_cafe2 의 Cafe_* + 덩어리 Cafe_B_* · Cafe_C_* (메시당 잎 5천 이하)."""
    from mathutils.bvhtree import BVHTree
    col = bpy.data.collections["Cafe"]
    rep = [grow_cafe2(seed)]
    gb = Grower("Cafe_B", col, seed + 1)
    rep.append("B walls %d" % ivy_clumps(gb, 16, (6, 9), 4.0, (10, 30)))
    rep.append("B parapet %d" % ivy_clumps(gb, 10, (5, 8), 3.5, (6, 16), z_start=(PT - 0.3, PT + 0.2), down=True))
    rep.append(gb.finish())
    gc = Grower("Cafe_C", col, seed + 2)
    rep.append("C walls %d" % ivy_clumps(gc, 16, (6, 9), 4.5, (8, 26)))
    rep.append("C band %d" % ivy_clumps(gc, 8, (4, 7), 3.0, (3, 8), z_start=(F2T + 0.2, F2T + 1.2), down=True))
    rep.append(gc.finish())
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for pre in ("Cafe_B", "Cafe_C"):
        for suf in ("_IvyLeaves", "_IvyStems"):
            ob = bpy.data.objects.get(pre + suf)
            if ob is None:
                continue
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
            t = BVHTree.FromBMesh(bm)
            bad = set()
            for tt in trees:
                for i, j in t.overlap(tt):
                    bad.add(i)
            for f in bm.faces:
                c = f.calc_center_median()
                if -48.6 < -c.x < 48.6 and -50.6 < c.y < 50.6 and c.z < RB + 0.5:
                    bad.add(f.index)
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
            bm.to_mesh(ob.data); bm.free()
            cut_.append("%s -%d" % (pre + suf, len(bad)))
    return " || ".join(rep) + " | cut " + ", ".join(cut_)


def grow_cafe4(seed=58):
    """덩굴 3차 (사용자 "더 추가"): grow_cafe3 + 2층·난간까지 덮는 큰 덩어리 Cafe_D_* · 난간에서 늘어지는 덩어리 Cafe_E_*."""
    from mathutils.bvhtree import BVHTree
    col = bpy.data.collections["Cafe"]
    rep = [grow_cafe3(seed)]
    gd = Grower("Cafe_D", col, seed + 3)
    rep.append("D walls %d" % ivy_clumps(gd, 14, (7, 10), 5.0, (20, 34)))
    rep.append(gd.finish())
    ge = Grower("Cafe_E", col, seed + 4)
    rep.append("E parapet %d" % ivy_clumps(ge, 20, (6, 9), 4.5, (8, 22), z_start=(PT - 0.3, PT + 0.2), down=True))
    rep.append("E hut %d" % ivy_clumps(ge, 4, (4, 6), 3.0, (4, 9), z_start=(HUT[4] - 0.6, HUT[4] - 0.1), down=True))
    rep.append(ge.finish())
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for pre in ("Cafe_D", "Cafe_E"):
        for suf in ("_IvyLeaves", "_IvyStems"):
            ob = bpy.data.objects.get(pre + suf)
            if ob is None:
                continue
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
            t = BVHTree.FromBMesh(bm)
            bad = set()
            for tt in trees:
                for i, j in t.overlap(tt):
                    bad.add(i)
            for f in bm.faces:
                c = f.calc_center_median()
                if -48.6 < -c.x < 48.6 and -50.6 < c.y < 50.6 and c.z < RB + 0.5:
                    bad.add(f.index)
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
            bm.to_mesh(ob.data); bm.free()
            cut_.append("%s -%d" % (pre + suf, len(bad)))
    return " || ".join(rep) + " | cut " + ", ".join(cut_)


# ---- 덩굴 4차 (2026-12-09 사용자: "일직선으로만 퍼지지 말고 수를 조금 줄여서 가로로 더 퍼지게") ----
# Grower.climb 은 거의 곧게 위로만 자람 → 여기서는 줄기가 S 자로 크게 흔들리며(좌우 약 ±3) 오르고,
# 걸음마다 일정 확률로 옆으로 뻗는 가지(거의 가로, 2~7 스터드)를 내서 넓게 퍼지게 한다. 잎은 걸음당 3장.
def climb_wide(g, start, normal, max_h, down=False, step=0.45, sway=1.3, freq=0.12, branch_p=0.14,
               branch_len=(2.0, 7.0), hdir=None, lps=3):
    pts, p, n = [], start.copy(), normal.normalized()
    up = Vector((0, 0, -1 if down else 1))
    phase = g.rng.uniform(0, 2 * math.pi)
    h0 = start.z
    steps = 200 if hdir is None else int(g.rng.uniform(*branch_len) / step)
    for i in range(steps):
        sp = p + n * 0.16
        if not g.clear(sp, 0.12):
            break
        pts.append(sp)
        t = Vector((0, 0, 1)).cross(n)
        t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
        for _ in range(lps):
            off = t * g.rng.uniform(-1.0, 1.0) + up * g.rng.uniform(-0.5, 0.5)
            g.leaf(p + n * g.rng.uniform(0.28, 0.42) + off, n, g.rng.uniform(0.85, 1.3))
        if hdir is None:
            dirv = up + t * (sway * math.sin(i * freq + phase)) + Vector((g.rng.uniform(-0.3, 0.3), g.rng.uniform(-0.3, 0.3), 0))
            if i > 2 and g.rng.random() < branch_p:      # 옆 가지
                side = t * (1 if g.rng.random() < 0.5 else -1)
                climb_wide(g, p, n, 0, down=down, step=step, hdir=side, branch_len=branch_len, lps=lps)
        else:
            dirv = hdir + up * g.rng.uniform(0.1, 0.45) + Vector((0, 0, g.rng.uniform(-0.2, 0.2)))
        dirv -= n * dirv.dot(n)
        if dirv.length < 1e-4:
            break
        q = p + dirv.normalized() * step
        hit = g.tree.ray_cast(q + n * 0.8, -n, 1.6)
        if hit[0] is None or hit[1].dot(n) < 0.8:
            if not down or hdir is not None:
                break
            p = p + Vector((g.rng.uniform(-0.1, 0.1), g.rng.uniform(-0.1, 0.1), -step)) + n * 0.03
            if h0 - p.z > max_h:
                break
            continue
        p, n = hit[0], hit[1]
        if hdir is None and ((not down and p.z - h0 > max_h) or (down and h0 - p.z > max_h)):
            break
    if len(pts) >= 2:
        g.tube(pts, 0.07 if hdir is None else 0.05)
    return len(pts)


def wide_clumps(g, clumps, per=(1, 1), spread=0.0, max_h=(8, 30), z_start=(0.5, 1.1), down=False, cap=3800, tries=60):
    """ivy_clumps 와 같되 climb_wide 로 키움. per=(1,1)·spread=0 이면 낱줄."""
    made = 0
    cx, cy = (g.mn.x + g.mx.x) / 2, (g.mn.y + g.mx.y) / 2
    far = max(g.mx.x - g.mn.x, g.mx.y - g.mn.y)
    for _ in range(clumps * tries):
        if made >= clumps or g.nleaf >= cap:
            break
        ang = g.rng.uniform(0, 2 * math.pi)
        zs = g.rng.uniform(*z_start)
        o = Vector((cx + math.cos(ang) * far, cy + math.sin(ang) * far, zs))
        tgt = Vector((cx + g.rng.uniform(-0.45, 0.45) * (g.mx.x - g.mn.x), cy + g.rng.uniform(-0.45, 0.45) * (g.mx.y - g.mn.y), zs))
        hit = g.tree.ray_cast(o, (tgt - o).normalized(), far * 2)
        if hit[0] is None or abs(hit[1].z) > 0.3:
            continue
        n = hit[1].normalized(); t = Vector((0, 0, 1)).cross(n).normalized()
        hmax = g.rng.uniform(*max_h)
        grown = 0
        for k in range(g.rng.randint(*per)):
            if g.nleaf >= cap:
                break
            q = hit[0] + t * g.rng.uniform(-spread, spread) + Vector((0, 0, g.rng.uniform(0, 1.5) * (-1 if down else 1)))
            h = g.tree.ray_cast(q + n * 1.0, -n, 2.0)
            if h[0] is None or h[1].dot(n) < 0.9:
                continue
            if climb_wide(g, h[0], h[1], hmax * g.rng.uniform(0.5, 1.0), down=down) >= 3:
                grown += 1
        if grown:
            made += 1
    return made


def _cut_ivy(col, prefixes, suffixes=("_IvyLeaves", "_IvyStems")):
    from mathutils.bvhtree import BVHTree
    others = [o for o in col.objects if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    trees = []
    for o in others:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    cut_ = []
    for pre in prefixes:
        for suf in suffixes:
            ob = bpy.data.objects.get(pre + suf)
            if ob is None:
                continue
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
            t = BVHTree.FromBMesh(bm)
            bad = set()
            for tt in trees:
                for i, j in t.overlap(tt):
                    bad.add(i)
            if suf != "_Moss":
                for f in bm.faces:
                    c = f.calc_center_median()
                    if -48.6 < -c.x < 48.6 and -50.6 < c.y < 50.6 and c.z < RB + 0.5:
                        bad.add(f.index)
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
            bm.to_mesh(ob.data); bm.free()
            cut_.append("%s -%d" % (pre + suf, len(bad)))
    return ", ".join(cut_)


def grow_cafe5(seed=61):
    """덩굴 4차: 전부 climb_wide. A = 낱줄(벽·난간·띠·계단실)+이끼, B = 아래 덩어리, C = 2층까지 덩어리, D = 난간 늘어짐 덩어리.
    3차(약 2.4만 장, 메시 5개)보다 조금 적게 (약 1.4만) — 메시마다 잎 상한 4천~4.6천."""
    col = bpy.data.collections["Cafe"]
    for o in [o for o in col.objects if o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    rep = []
    ga = Grower("Cafe", col, seed)
    rep.append("A walls %d" % wide_clumps(ga, 24, max_h=(6, 26), cap=4600))
    rep.append("A parapet %d" % wide_clumps(ga, 16, max_h=(3, 12), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4600))
    rep.append("A band %d" % wide_clumps(ga, 6, max_h=(2, 6), z_start=(F2T + 0.2, F2T + 1.2), down=True, cap=4600))
    rep.append("A hut %d" % wide_clumps(ga, 5, max_h=(3, 8), z_start=(HUT[4] - 0.6, HUT[4] - 0.1), down=True, cap=4600))
    rep.append("moss %d" % ga.moss_tops(36, (1.0, 3.0), zmin=RT - 0.2))
    rep.append("moss_low %d" % ga.moss_tops(14, (0.8, 2.0), zmin=F2T - 1.0))
    rep.append(ga.finish())
    gb = Grower("Cafe_B", col, seed + 1)
    rep.append("B low %d" % wide_clumps(gb, 14, (2, 4), 6.0, (8, 22), cap=4000))
    rep.append(gb.finish())
    gc = Grower("Cafe_C", col, seed + 2)
    rep.append("C tall %d" % wide_clumps(gc, 16, (3, 5), 6.0, (18, 32), cap=4000))
    rep.append(gc.finish())
    gd = Grower("Cafe_D", col, seed + 3)
    rep.append("D parapet %d" % wide_clumps(gd, 20, (2, 4), 6.0, (5, 16), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4000))
    rep.append(gd.finish())
    rep.append("cut " + _cut_ivy(col, ("Cafe", "Cafe_B", "Cafe_C", "Cafe_D"), ("_IvyLeaves", "_IvyStems", "_Moss")))
    return " || ".join(rep)


def export_cafe_ivy(path=r"D:\god\exports\Cafe_Ivy2.fbx", centers=r"D:\god\exports\Cafe_Ivy2_centers.json", prefixes=None):
    import json
    objs = [o for o in bpy.data.collections["Cafe"].objects if o.type == 'MESH' and o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))
            and (prefixes is None or o.name.rsplit("_", 1)[0] in prefixes)]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (mn + mx) / 2
        out[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
        out[o.name + "_tris"] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    json.dump(out, open(centers, "w"), indent=1)
    return "%s %s" % (path, out)


# ---- 덩굴 5차 (2026-12-09 사용자: "카페 firestationNE 같은 느낌으로 덩쿨 다시") ----
# 소방서(FS_IvyLeaves*) 메시를 재 보니 같은 육각 잎·아틀라스지만: 잎이 약 1.35배 크고(가운데 변 1.04 vs 0.77),
# 벽에서 크게 들려 기울어 있음(|노멀 y| 평균 0.26 vs 0.08 ≈ 기울기 ±1.0), 줄기 마디가 길고(약 2.2 스터드) 적음.
# 모양은 거의 세로 — 바닥에서 오르는 줄 + 처마·띠에서 늘어지는 커튼, 잎이 커서 줄 폭이 몇 스터드.
# map_overgrowth.Grower 는 다른 건물 재현에 쓰이니 건드리지 않고 여기 함수로만.
FS_LEAF = dict(size=(1.15, 1.75), tilt=1.0, stand=(0.5, 1.0), side=1.2)
LEAF_TRY = [0, 0]


def leaf_fs(g, c, n, size, tilt):
    t, b, n = _frame(n)
    a = g.rng.uniform(0, 2 * math.pi)
    tl = g.rng.uniform(-tilt, tilt)
    rt = t * math.cos(a) + b * math.sin(a)
    rn = (n + rt * tl + Vector((0, 0, g.rng.uniform(0.0, FS_LEAF.get("lift", 0.5))))).normalized()   # 조금 위로 들림 (하늘빛 받음)
    rt = (rt - rn * rt.dot(rn)).normalized(); rb = rn.cross(rt).normalized()
    pts = [c + (rt * x + rb * y) * size for x, y in LEAF_POS]
    LEAF_TRY[0] += 1
    if not all(g.clear(p, 0.06) for p in pts):
        return False
    LEAF_TRY[1] += 1
    q = QUADS[g.rng.randrange(4)]
    f = g.leaves.faces.new([g.leaves.verts.new(p) for p in pts])
    for lp, (u, v) in zip(f.loops, LEAF_HEX):
        lp[g.luv].uv = (q[0] + u * 0.5, q[1] + v * 0.5)
    g.nleaf += 1
    return True


def climb_fs(g, start, normal, max_h, down=False, step=0.5, lps=2, sway=0.35, cap=4800):
    """거의 곧은 세로 줄. 잎은 큰 것을 옆으로 넓게(±side), 벽에서 띄워 기울임. 줄기는 5 걸음마다 한 마디."""
    pts, p, n = [], start.copy(), normal.normalized()
    up = Vector((0, 0, -1 if down else 1))
    drift = g.rng.uniform(-sway, sway)
    h0 = start.z
    k = FS_LEAF
    air = 0
    for i in range(240):
        if g.nleaf >= cap:
            break
        sp = p + n * 0.16
        if not g.clear(sp, 0.12):
            # 띠·창틀에 막히면 바깥으로 조금 밀어 넘어감
            # 0.9 스터드까지만 — 차양처럼 크게 튀어나온 것은 넘지 않음 (넘으면 차양 위에 잎이 얹힘)
            for _o in range(3):
                p = p + n * 0.3; sp = p + n * 0.16
                if g.clear(sp, 0.12):
                    break
            else:
                break
        pts.append(sp)
        t = Vector((0, 0, 1)).cross(n)
        t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
        if "extra" in k:      # 5차-2: 걸음당 1장 + extra 확률로 1장 더 (덜 촘촘)
            dense = 1 + (1 if g.rng.random() < k["extra"] else 0)
        else:
            dense = lps + (2 if g.rng.random() < 0.12 else 0)      # 가끔 뭉치
        for _ in range(dense):
            off = t * g.rng.uniform(-k["side"], k["side"]) + up * g.rng.uniform(-0.4, 0.4)
            leaf_fs(g, p + n * g.rng.uniform(*k["stand"]) + off, n, g.rng.uniform(*k["size"]), k["tilt"])
        dirv = up + t * (drift + g.rng.uniform(-0.25, 0.25))
        dirv -= n * dirv.dot(n)
        if dirv.length < 1e-4:
            break
        q = p + dirv.normalized() * step
        hit = g.tree.ray_cast(q + n * 0.8, -n, 1.6)
        if hit[0] is None or hit[1].dot(n) < 0.8:
            if not down:
                # 창 구멍 등: 같은 면 높이로 몇 걸음 공중을 건너 다시 벽을 찾음
                air += 1
                if air > 9:
                    break
                p = q
                if p.z - h0 > max_h:
                    break
                continue
            p = p + Vector((g.rng.uniform(-0.08, 0.08), g.rng.uniform(-0.08, 0.08), -step)) + n * 0.03
            if h0 - p.z > max_h:
                break
            continue
        air = 0
        p, n = hit[0], hit[1]
        if (not down and p.z - h0 > max_h) or (down and h0 - p.z > max_h):
            break
    while pts and air > 0 and not down:      # 공중에서 끝났으면 그 끝은 버림
        pts.pop(); air -= 1
    if len(pts) >= 2:
        sp = pts[::5]
        if sp[-1] is not pts[-1]:
            sp.append(pts[-1])
        if len(sp) >= 2:
            g.tube(sp, 0.09)
    return len(pts)


def fs_strands(g, count, per=(1, 1), spread=0.0, max_h=(8, 30), z_start=(0.5, 1.1), down=False, cap=4800, tries=60, below=False):
    """벽 한 점에서 줄 per 개 (옆으로 ±spread). down=True 면 z_start 높이 바깥 면에서 늘어짐."""
    made = 0
    cx, cy = (g.mn.x + g.mx.x) / 2, (g.mn.y + g.mx.y) / 2
    far = max(g.mx.x - g.mn.x, g.mx.y - g.mn.y)
    for _ in range(count * tries):
        if made >= count or g.nleaf >= cap:
            break
        ang = g.rng.uniform(0, 2 * math.pi)
        zs = g.rng.uniform(*z_start)
        o = Vector((cx + math.cos(ang) * far, cy + math.sin(ang) * far, zs))
        tgt = Vector((cx + g.rng.uniform(-0.45, 0.45) * (g.mx.x - g.mn.x), cy + g.rng.uniform(-0.45, 0.45) * (g.mx.y - g.mn.y), zs))
        hit = g.tree.ray_cast(o, (tgt - o).normalized(), far * 2)
        if hit[0] is None or abs(hit[1].z) > 0.3:
            continue
        n = hit[1].normalized(); t = Vector((0, 0, 1)).cross(n).normalized()
        hmax = g.rng.uniform(*max_h)
        grown = 0
        for _k in range(g.rng.randint(*per)):
            if g.nleaf >= cap:
                break
            q = hit[0] + t * g.rng.uniform(-spread, spread) + Vector((0, 0, g.rng.uniform(0, 1.0) * (-1 if down else 1)))
            h = g.tree.ray_cast(q + n * 1.0, -n, 2.0)
            if h[0] is None or h[1].dot(n) < 0.9:
                continue
            # 늘어질 자리 바로 밑(1.5·3·4.5 스터드)이 차양 등으로 막혀 있으면 짧은 뭉치만 생기니 건너뜀
            if below and not all(g.clear(h[0] + h[1] * 0.4 - Vector((0, 0, dz)), 0.15) for dz in (1.5, 3.0, 4.5)):
                continue
            if climb_fs(g, h[0], h[1], hmax * g.rng.uniform(0.6, 1.0), down=down, cap=cap) >= 3:
                grown += 1
        if grown:
            made += 1
    return made


def grow_cafe6(seed=71):
    """덩굴 5차 (소방서 결): A = 바닥에서 오르는 줄 + 이끼, B = 처마 커튼, C = 2층 띠·계단실에서 늘어짐, D = 모서리 쪽 큰 덩어리.
    4차 메시 이름(Cafe/_B/_C/_D)을 그대로 씀."""
    col = bpy.data.collections["Cafe"]
    for o in [o for o in col.objects if o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    LEAF_TRY[0] = LEAF_TRY[1] = 0
    rep = []
    ga = Grower("Cafe", col, seed)
    rep.append("A climb %d" % fs_strands(ga, 26, (1, 2), 1.5, (8, 26), cap=4600))
    rep.append("moss %d" % ga.moss_tops(36, (1.0, 3.0), zmin=RT - 0.2))
    rep.append("moss_low %d" % ga.moss_tops(14, (0.8, 2.0), zmin=F2T - 1.0))
    rep.append(ga.finish())
    gb = Grower("Cafe_B", col, seed + 1)
    rep.append("B eave %d" % fs_strands(gb, 26, (2, 3), 2.5, (8, 24), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4600))
    rep.append(gb.finish())
    gc = Grower("Cafe_C", col, seed + 2)
    rep.append("C band %d" % fs_strands(gc, 14, (1, 3), 2.0, (4, 12), z_start=(F2T + 0.2, F2T + 1.2), down=True, cap=4600, below=True))
    rep.append("C hut %d" % fs_strands(gc, 4, (1, 2), 1.5, (3, 8), z_start=(HUT[4] - 0.6, HUT[4] - 0.1), down=True, cap=4600))
    rep.append(gc.finish())
    gd = Grower("Cafe_D", col, seed + 3)
    rep.append("D big %d" % fs_strands(gd, 7, (3, 4), 3.5, (20, 34), cap=4600))
    rep.append(gd.finish())
    rep.append("leaf ok %d / %d" % (LEAF_TRY[1], LEAF_TRY[0]))
    rep.append("cut " + _cut_ivy(col, ("Cafe", "Cafe_B", "Cafe_C", "Cafe_D"), ("_IvyLeaves", "_IvyStems", "_Moss")))
    return " || ".join(rep)


# ---- 덩굴 5차-2 (2026-12-09 사용자: "너무 촘촘하게 붙어 있어 밀도를 줄이고 건물 전체에 퍼지게") ----
# 시작점을 무작위 각도 대신 네 벽을 따라 일정 간격(±흔들림)으로 → 남쪽에 몰리지 않음.
# 잎은 걸음당 평균 1.5장(1장 + 50% 한 장 더), 옆 퍼짐 ±1.6 → 줄 폭은 비슷하고 잎 사이가 비어 보임.
def fs_even(g, gap, z_start, max_h, per=(1, 1), spread=1.5, down=False, cap=4600, below=False, keep=1.0):
    made = 0
    sides = [((X0, Z0), (X1, Z0)), ((X1, Z0), (X1, Z1)), ((X1, Z1), (X0, Z1)), ((X0, Z1), (X0, Z0))]   # 로컬 (lx, lz)
    for (ax, az), (bx, bz) in sides:
        L = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / L, (bz - az) / L
        ox, oz = dz, -dx                     # 바깥 방향 (가운데에서 멀어지게 아래서 맞춤)
        if ox * (ax + bx) / 2 + oz * (az + bz) / 2 < 0:
            ox, oz = -ox, -oz
        u = g.rng.uniform(0.3, 1.0) * gap
        while u < L - 1.0:
            if g.nleaf >= cap:
                return made
            if g.rng.random() < keep:
                lx, lz = ax + dx * u, az + dz * u
                zs = g.rng.uniform(*z_start)
                # Blender = (−lx, lz, ly)
                o = Vector((-(lx + ox * 6), lz + oz * 6, zs))
                hit = g.tree.ray_cast(o, Vector((ox, -oz, 0)).normalized(), 12)   # 안쪽 (Blender x = −lx)
                if hit[0] is not None and abs(hit[1].z) <= 0.3:
                    n = hit[1].normalized(); t = Vector((0, 0, 1)).cross(n).normalized()
                    hmax = g.rng.uniform(*max_h); grown = 0
                    for _k in range(g.rng.randint(*per)):
                        q = hit[0] + t * g.rng.uniform(-spread, spread) + Vector((0, 0, g.rng.uniform(0, 1.0) * (-1 if down else 1)))
                        h = g.tree.ray_cast(q + n * 1.0, -n, 2.0)
                        if h[0] is None or h[1].dot(n) < 0.9:
                            continue
                        if below and not all(g.clear(h[0] + h[1] * 0.4 - Vector((0, 0, dz_)), 0.15) for dz_ in (1.5, 3.0, 4.5)):
                            continue
                        if climb_fs(g, h[0], h[1], hmax * g.rng.uniform(0.6, 1.0), down=down, cap=cap) >= 3:
                            grown += 1
                    made += 1 if grown else 0
            u += gap * g.rng.uniform(0.7, 1.3)
    return made


def grow_cafe7(seed=81):
    """5차-2: 네 벽 고르게, 잎 덜 촘촘. A = 바닥에서 오르는 줄 + 이끼, B = 처마 커튼, C = 2층 띠·계단실 늘어짐, D = 2층까지 오르는 큰 줄 몇 개."""
    col = bpy.data.collections["Cafe"]
    for o in [o for o in col.objects if o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    LEAF_TRY[0] = LEAF_TRY[1] = 0
    FS_LEAF.update(side=1.6, lift=0.25, extra=0.5)
    rep = []
    ga = Grower("Cafe", col, seed)
    rep.append("A climb %d" % fs_even(ga, 10.0, (0.5, 1.1), (8, 22), per=(1, 1), keep=0.8))
    rep.append("moss %d" % ga.moss_tops(36, (1.0, 3.0), zmin=RT - 0.2))
    rep.append("moss_low %d" % ga.moss_tops(14, (0.8, 2.0), zmin=F2T - 1.0))
    rep.append(ga.finish())
    gb = Grower("Cafe_B", col, seed + 1)
    rep.append("B eave %d" % fs_even(gb, 9.0, (PT - 0.3, PT + 0.2), (6, 18), per=(1, 2), spread=2.0, down=True))
    rep.append(gb.finish())
    gc = Grower("Cafe_C", col, seed + 2)
    rep.append("C band %d" % fs_even(gc, 12.0, (F2T + 0.2, F2T + 1.2), (4, 11), per=(1, 1), down=True, below=True))
    rep.append("C hut %d" % fs_strands(gc, 4, (1, 1), 1.5, (3, 8), z_start=(HUT[4] - 0.6, HUT[4] - 0.1), down=True, cap=4600))
    rep.append(gc.finish())
    gd = Grower("Cafe_D", col, seed + 3)
    rep.append("D tall %d" % fs_even(gd, 30.0, (0.5, 1.1), (22, 34), per=(2, 2), spread=2.0))
    rep.append(gd.finish())
    rep.append("leaf ok %d / %d" % (LEAF_TRY[1], LEAF_TRY[0]))
    rep.append("cut " + _cut_ivy(col, ("Cafe", "Cafe_B", "Cafe_C", "Cafe_D"), ("_IvyLeaves", "_IvyStems", "_Moss")))
    return " || ".join(rep)


# ---- 덩굴 5차-3 (2026-12-09 사용자: "군데군데 랜덤으로 수직으로 자유롭게 내려가는 덩굴 조금 더") ----
# grow_cafe7 결과는 그대로 두고 Cafe_E 만 더함. 시작점은 무작위(fs_strands), 처마·2층 띠·창 위에서 길이 제각각으로 늘어짐.
def grow_cafe7e(seed=91, prefix="Cafe_E"):
    """같은 양을 더 넣을 때는 seed·prefix 만 바꿔 다시 부름 (F = grow_cafe7e(97, "Cafe_F"))."""
    col = bpy.data.collections["Cafe"]
    for o in [o for o in col.objects if o.name.startswith(prefix + "_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    ge = Grower(prefix, col, seed)
    rep = []
    rep.append("E eave %d" % fs_strands(ge, 18, (1, 1), 0.0, (6, 28), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4600))
    rep.append("E band %d" % fs_strands(ge, 8, (1, 1), 0.0, (4, 13), z_start=(F2T + 0.2, F2T + 1.2), down=True, cap=4600, below=True))
    rep.append("E mid %d" % fs_strands(ge, 8, (1, 1), 0.0, (3, 10), z_start=(F2B + 8.0, RB - 1.0), down=True, cap=4600, below=True))
    rep.append(ge.finish())
    rep.append("cut " + _cut_ivy(col, (prefix,)))
    return " || ".join(rep)
