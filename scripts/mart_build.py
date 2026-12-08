# 대형 마트 (2026-12-09, Blender, exec → build_mart())
# 먼저 hospital_props.py · map_overgrowth.py · coplanar_check.py · pharmacy_build.py · cafe_build.py 를 exec 해 둘 것
#   (PAcc·pface·lbox·격자 함수(_grid·grid_faces·fix_tj·shell_to_acc)·tf·place·pbox·prod·gondola·acc_to_pacc,
#    cafe 의 WP·addw·cutw·door_rect·win_rect·face_n·lb_side·leaf_box·pane_glass·P_·foot·CAcc·desk_·chair_o·cabinet_f·ac_unit·
#    climb_wide·wide_clumps 를 그대로 쓰고, 여기서 상수·설계·재질·소품·충돌·내보내기를 덮어씀).
# **백그라운드 Blender 로 돌릴 것** (화면 Blender 는 MCP 작업 중 자주 멈춤): blender -b --factory-startup --python <러너>.
# 결정(사용자): 남쪽에 건물 + 북쪽 주차장 · 약탈 + 지붕 일부 무너짐 · 1층 매장 + 뒤 창고 + 2층 사무실.
# 블록아웃 Workspace.Mart_Blockout 과 같은 배치 (docs/zones/Town_이어서할일.md 0-11). 글씨는 영어만 (한글 없음).
# 좌표: 마트 로컬 (lx 동쪽, ly 위, lz 남쪽) = 월드 − (518, 0.5, 260). 몸통 x −115..115, z −60..60. Blender = (−lx, lz, ly).
#   Roblox 모델 원점 = 월드 (518, 0.5, 260), 회전 없음.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

MT_ORIGIN = (518.0, 0.5, 260.0)
CF_ORIGIN = MT_ORIGIN
PH_ORIGIN = MT_ORIGIN
FT, OB, OT, CH, RT, PT = 0.3, 9.5, 10.3, 19.5, 20.5, 23.5     # 바닥, 사무실 바닥판 밑/위, 천장, 지붕 위, 난간 위
F2B, F2T, RB = OB, OT, CH                                      # cafe 함수가 쓰는 이름
X0, X1, Z0, Z1 = -115.0, 115.0, -60.0, 60.0
EXT, TRIM, SLAB, INT, METAL, STAIR, FRZ = 1, 2, 3, 4, 5, 6, 7
# 무너진 지붕 구멍 (들쭉날쭉: 큰 네모 + 가장자리 작은 칸)
HOLE = (-106.0, -56.0, -32.0, 2.0)
HOLE_CUTS = [HOLE, (-100.0, -88.0, -36.0, -32.0), (-68.0, -60.0, 2.0, 6.0), (-56.0, -51.0, -22.0, -10.0),
             (-110.0, -106.0, -16.0, -6.0), (-84.0, -75.0, 2.0, 4.0), (-62.0, -56.0, -36.0, -32.0)]
PMAT_RGB = {"ext": (0.62, 0.6, 0.55), "trim": (0.72, 0.7, 0.66), "floor": (0.72, 0.72, 0.7), "ofloor": (0.45, 0.42, 0.38),
            "plaster": (0.85, 0.84, 0.8), "ceil": (0.6, 0.6, 0.6), "roof": (0.42, 0.42, 0.41), "metal": (0.55, 0.56, 0.57),
            "panel": (0.86, 0.87, 0.86), "stair": (0.4, 0.4, 0.41), "glass": (0.7, 0.8, 0.8), "sign": (0.6, 0.2, 0.15),
            "aisle": (0.16, 0.3, 0.5), "prod": (0.9, 0.9, 0.9), "paint": (0.85, 0.85, 0.83), "rack": (0.8, 0.42, 0.12),
            "wood_l": (0.62, 0.5, 0.34), "wood": (0.5, 0.36, 0.24), "box": (0.62, 0.52, 0.38), "wrap": (0.86, 0.87, 0.88),
            "dark": (0.12, 0.12, 0.13), "lamp": (0.95, 0.95, 0.9), "rubble": (0.6, 0.58, 0.54), "steel": (0.62, 0.63, 0.64),
            "red": (0.6, 0.15, 0.12), "paper": (0.86, 0.85, 0.8), "fabric": (0.2, 0.25, 0.35), "shutter": (0.55, 0.56, 0.57),
            "plant": (0.3, 0.26, 0.18), "seat": (0.15, 0.17, 0.2)}
UVSC = {"ext": (8.0, 8.0), "trim": (6.0, 6.0), "floor": (8.0, 8.0), "ofloor": (8.0, 8.0), "plaster": (8.0, 8.0),
        "ceil": (8.0, 8.0), "roof": (16.0, 16.0), "metal": (6.0, 6.0), "panel": (4.0, 4.0), "stair": (4.0, 4.0), "rubble": (6.0, 6.0)}
PCOLS = []
RAMPS = []
TILTS = []      # (월드 cx, cy, cz, sx, sy, sz, r00, r01, r02, r10, ..., r22) — 로컬 축 회전 (Roblox 축 그대로)
GLASS = []      # (side, a, b, y0, y1, broken)


def W(p):
    return (MT_ORIGIN[0] + p[0], MT_ORIGIN[1] + p[1], MT_ORIGIN[2] + p[2])


# ---------------- 창·문 ----------------
N_DOORS = [(-88.0, -74.0), (74.0, 88.0)]
DOOR_H = 10.3
WIN_Y = (2.5, 11.5)
N_WIN = [(-111.0, -91.0), (-71.0, 71.0), (91.0, 111.0)]
W_WIN = [(-38.0, -24.0), (2.0, 14.0)]
E_WIN = [(-46.0, -34.0)]
S_OFF_WIN = [(-110.0, -100.0), (-76.0, -66.0)]      # 사무실 바깥 창 (y 12.5..16.5)
OFF_Y = (12.5, 16.5)
W_DOOR = (-12.0, -4.0)
DOCK = [(-18.0, -6.0), (4.0, 16.0), (26.0, 38.0)]
DOCK_H = 12.3
BACK_DOOR = (-98.0, -92.0, 9.3)
P_Z = (20.0, 21.0)                                   # 매장/창고 칸막이
P_DOORS = [(-18.0, -8.0, 10.5), (27.0, 37.0, 10.5)]
FRZ_DOOR = (80.0, 88.0, 9.5)
OFF_VIEW = (-108.0, -52.0)                           # 사무실 → 매장 내려다보는 창 (칸막이)
FRZ_X = 65.0
STAIR_Z = (27.0, 53.5)
STAIR_X = (-46.0, -40.0)


def storefront(side, a, b, y0, y1, pane=7.0, broken_p=0.6, rng=None, inner=False):
    """알루미늄 진열창: 구멍 + 틀(METAL 칸) + 창턱(TRIM) + 유리 칸 기록."""
    cutw(side, a, b, y0, y1)
    w0, w1 = (-0.75, -0.25)
    for (p, q, r, s) in ((a, a + 0.35, y0, y1), (b - 0.35, b, y0, y1), (a, b, y0, y0 + 0.35), (a, b, y1 - 0.35, y1)):
        addw(METAL, side, p, q, r, s, w0, w1)
    n = max(1, int(round((b - a) / pane)))
    step = (b - a) / n
    edges = [a + 0.35] + [a + k * step for k in range(1, n)] + [b - 0.35]
    for k in range(1, n):
        u = a + k * step
        addw(METAL, side, u - 0.15, u + 0.15, y0 + 0.35, y1 - 0.35, w0, w1)
    if not inner:
        addw(TRIM, side, a - 0.3, b + 0.3, y0 - 0.3, y0, -0.2, 0.45)
    for k in range(n):
        p = edges[k] + (0.15 if k > 0 else 0.0)
        q = edges[k + 1] - (0.15 if k < n - 1 else 0.0)
        br = rng.random() < broken_p if rng else True
        GLASS.append((side, p, q, y0 + 0.35, y1 - 0.35, br))


def ring(m, y0, y1, out, inn):
    for (a, b, c, d) in ((X0 - out, X1 + out, Z1 - inn, Z1 + out), (X0 - out, X1 + out, Z0 - out, Z0 + inn),
                         (X0 - out, X0 + inn, Z0 - out, Z1 + out), (X1 - inn, X1 + out, Z0 - out, Z1 + out)):
        add(m, a, b, y0, y1, c, d)


def design():
    OPS.clear(); GLASS.clear()
    rng = random.Random(5)
    add(SLAB, X0, X1, 0.0, FT, Z0, Z1)
    add(EXT, X0, X1, FT, PT, Z0, Z0 + 1)
    add(EXT, X0, X1, FT, PT, Z1 - 1, Z1)
    add(EXT, X0, X0 + 1, FT, PT, Z0 + 1, Z1 - 1)
    add(EXT, X1 - 1, X1, FT, PT, Z0 + 1, Z1 - 1)
    add(SLAB, X0 + 1, X1 - 1, CH, RT, Z0 + 1, Z1 - 1)
    for (a, b, c, d) in HOLE_CUTS:
        cut(a, b, CH, RT, c, d)
    # 바깥 띠: 굽돌, 진열창 위 띠, 처마 띠, 난간 갓돌
    ring(TRIM, 0.0, 1.2, 0.2, 0.5)
    ring(TRIM, 12.4, 13.2, 0.25, 0.5)
    ring(TRIM, RT - 0.6, RT + 0.3, 0.35, 0.5)
    ring(TRIM, PT, PT + 0.3, 0.15, 1.15)
    # 벽기둥 (띠 사이, 바깥 0.3)
    for (side, us) in (("N", (-112.5, -89.5, -72.5, 72.5, 89.5, 112.5)), ("S", (-112.0, -86.0, -56.0, -30.0, 0.0, 22.0, 50.0, 80.0, 104.0)),
                       ("W", (-52.0, -18.0, 22.0, 42.0)), ("E", (-52.0, -20.0, 10.0, 40.0))):
        for u in us:
            addw(TRIM, side, u - 0.8, u + 0.8, 1.2, 12.4, 0.0, 0.3)
            addw(TRIM, side, u - 0.8, u + 0.8, 13.2, RT - 0.6, 0.0, 0.3)
    # 북쪽 정면
    for (a, b) in N_DOORS:
        door_rect("N", a, b, DOOR_H)
        addw(METAL, "N", a, b, DOOR_H, DOOR_H + 0.45, -0.75, -0.25)            # 문 위 틀
    for (a, b) in N_WIN:
        storefront("N", a, b, WIN_Y[0], WIN_Y[1], rng=rng, broken_p=0.7)
    for (a, b) in W_WIN:
        storefront("W", a, b, WIN_Y[0], WIN_Y[1], rng=rng, broken_p=0.5)
    for (a, b) in E_WIN:
        storefront("E", a, b, WIN_Y[0], WIN_Y[1], rng=rng, broken_p=0.5)
    for (a, b) in S_OFF_WIN:
        win_rect("S", a, b, OFF_Y[0], OFF_Y[1], mull=True)
        GLASS.append(("S", a + 0.3, (a + b) / 2 - 0.15, OFF_Y[0] + 0.3, OFF_Y[1] - 0.3, rng.random() < 0.5))
        GLASS.append(("S", (a + b) / 2 + 0.15, b - 0.3, OFF_Y[0] + 0.3, OFF_Y[1] - 0.3, rng.random() < 0.5))
    door_rect("W", W_DOOR[0], W_DOOR[1], DOOR_H)
    for (a, b) in DOCK:
        door_rect("S", a, b, DOCK_H)
    door_rect("S", BACK_DOOR[0], BACK_DOOR[1], BACK_DOOR[2])
    # 매장/창고 칸막이
    add(INT, X0 + 1, X1 - 1, FT, CH, P_Z[0], P_Z[1])
    for (a, b, h) in P_DOORS:
        cut(a, b, FT, h, P_Z[0] - 0.2, P_Z[1] + 0.2)
    cut(FRZ_DOOR[0], FRZ_DOOR[1], FT, FRZ_DOOR[2], P_Z[0] - 0.2, P_Z[1] + 0.2)
    a, b = OFF_VIEW
    cut(a, b, OFF_Y[0], OFF_Y[1], P_Z[0] - 0.2, P_Z[1] + 0.2)
    for (p, q, r, s) in ((a, a + 0.3, OFF_Y[0], OFF_Y[1]), (b - 0.3, b, OFF_Y[0], OFF_Y[1]), (a, b, OFF_Y[0], OFF_Y[0] + 0.3), (a, b, OFF_Y[1] - 0.3, OFF_Y[1])):
        add(METAL, p, q, r, s, P_Z[0] + 0.25, P_Z[0] + 0.75)
    n = 8
    for k in range(1, n):
        u = a + (b - a) * k / n
        add(METAL, u - 0.12, u + 0.12, OFF_Y[0] + 0.3, OFF_Y[1] - 0.3, P_Z[0] + 0.25, P_Z[0] + 0.75)
    # 냉동실 x 65..114, z 21..59 (지붕 y 11.5..12.1)
    add(FRZ, FRZ_X, FRZ_X + 1, FT, 11.5, P_Z[1], Z1 - 1)
    cut(FRZ_X - 0.2, FRZ_X + 1.2, FT, 9.5, 40.0, 46.0)
    add(FRZ, FRZ_X + 1, X1 - 1, 11.5, 12.1, P_Z[1], Z1 - 1)
    # 2층 사무실 x −114..−47, z 21..59 + 계단참 x −47..−39, z 53.5..59
    add(SLAB, X0 + 1, -47.0, OB, OT, P_Z[1], Z1 - 1)
    add(SLAB, -47.0, -39.0, OB, OT, STAIR_Z[1], Z1 - 1)
    add(INT, -48.0, -47.0, OT, CH, P_Z[1], Z1 - 1)
    cut(-48.2, -46.8, OT, 18.3, 54.0, 58.5)
    add(INT, -81.0, -80.0, OT, CH, P_Z[1], Z1 - 1)
    cut(-81.2, -79.8, OT, 18.3, 36.0, 42.0)
    for cx in (-98.0, -80.5, -63.0):
        add(INT, cx - 0.6, cx + 0.6, FT, OB, 39.4, 40.6)
    # 계단 10단 (단 높이 1, 깊이 2.65)
    x0, x1 = STAIR_X
    d = (STAIR_Z[1] - STAIR_Z[0]) / 10
    for i in range(10):
        add(STAIR, x0, x1, 0.0, FT + (i + 1) * 1.0, STAIR_Z[0] + i * d, STAIR_Z[0] + (i + 1) * d)


def _inside(cx, cy, cz):
    return (cx > X0 + 0.99) & (cx < X1 - 0.99) & (cz > Z0 + 0.99) & (cz < Z1 - 0.99) & (cy > FT - 0.01) & (cy < CH + 0.01)


FM = {1: "ext", 2: "trim", 3: "floor", 4: "plaster", 5: "roof", 6: "metal", 7: "ceil", 8: "panel", 9: "ofloor", 10: "stair"}


def _face_mat(cell, axis_sign, ex, ey, ez):
    sh = cell.shape
    EX, EY, EZ = (np.broadcast_to(np.asarray(v, dtype=float), sh) for v in (ex, ey, ez))
    out = np.zeros(sh, dtype=np.int32)
    ins = _inside(EX, EY, EZ)
    up, down = axis_sign == 2, axis_sign == 3
    side = not (up or down)
    out[cell == TRIM] = 2
    out[cell == METAL] = 6
    out[cell == FRZ] = 8
    e = cell == EXT
    if side:
        out[e & ins] = 4; out[e & ~ins] = 1
    else:
        out[e] = 1
    out[cell == INT] = 4
    st = cell == STAIR
    if up or axis_sign in (4, 5):
        out[st] = 10
    elif down:
        out[st] = 7
    else:
        out[st] = 6
    s = cell == SLAB
    if up:
        roof = EY > RT - 0.2
        off = (EY > OB) & (EY < OT + 0.3)
        out[s & roof] = 5; out[s & off] = 9; out[s & ~roof & ~off] = 3
    elif down:
        out[s & ins] = 7; out[s & ~ins] = 1
    else:
        out[s & ins] = 4; out[s & ~ins] = 1
    return out


# ---------------- 회전 상자 (무너진 판·쓰러진 랙 등) ----------------
def rotm(*steps):
    """로컬 축 회전 행렬 (3×3). steps = ('X', 도), ('Y', 도) ... 앞에서부터 차례로 적용."""
    R = Matrix.Identity(3)
    for ax, deg in steps:
        R = Matrix.Rotation(math.radians(deg), 3, ax) @ R
    return R


def tbox(PA, mats, c, s, R, collide=False):
    """로컬 중심 c, 크기 s, 회전 R 의 상자. mats: 재질 하나 또는 dict ('-u','+u'(x), '-y','+y', '-w','+w'(z))."""
    c = Vector(c)
    cs = []
    for i in (-0.5, 0.5):
        for j in (-0.5, 0.5):
            for k in (-0.5, 0.5):
                cs.append(tuple(c + R @ Vector((i * s[0], j * s[1], k * s[2]))))
    if isinstance(mats, str):
        mats = {k: mats for k in ("-u", "+u", "-y", "+y", "-w", "+w")}
    lbox(PA, mats, cs)
    if collide:
        w = W(tuple(c))
        TILTS.append(w + tuple(s) + tuple(R[r][q] for r in range(3) for q in range(3)))


def lseg(PA, mat, p0, p1, w, t, up=(0.0, 1.0, 0.0)):
    """로컬 두 점 사이 각재 (폭 w, 두께 t)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    if d.length < 1e-6:
        return
    x = d.normalized(); u = Vector(up)
    if abs(x.dot(u)) > 0.95:
        u = Vector((1, 0, 0))
    z = x.cross(u).normalized(); y = z.cross(x)
    R = Matrix((x, y, z)).transposed()
    tbox(PA, mat, (p0 + p1) / 2, (d.length, t, w), R)


# ---------------- 간판·차양·바깥 ----------------
def sign_board(PA, A):
    """지붕 난간 위 큰 간판 (96×5, 앞면 sign 텍스처) + 뒤 철골 다리."""
    a, b, y0, y1 = -48.0, 48.0, PT + 0.6, PT + 5.6
    w_f, w_b = -0.25, -0.75
    face = lambda u, y, w: WP("N", u, y, w)
    ctr = face(0, (y0 + y1) / 2, (w_f + w_b) / 2)
    # 북쪽에서 볼 때 왼쪽 = 동쪽(+x) → 텍스처 u 0 을 b(동) 에
    pface(PA, "sign", [face(b, y0, w_f), face(a, y0, w_f), face(a, y1, w_f), face(b, y1, w_f)], [(0, 0), (1, 0), (1, 1), (0, 1)], away=ctr)
    g = [(0.01, 0.5)] * 4
    pface(PA, "sign", [face(a, y1, w_b), face(b, y1, w_b), face(b, y1, w_f), face(a, y1, w_f)], g, away=ctr)
    pface(PA, "sign", [face(a, y0, w_b), face(a, y0, w_f), face(b, y0, w_f), face(b, y0, w_b)], g, away=ctr)
    pface(PA, "sign", [face(a, y0, w_b), face(a, y1, w_b), face(a, y1, w_f), face(a, y0, w_f)], g, away=ctr)
    pface(PA, "sign", [face(b, y0, w_b), face(b, y0, w_f), face(b, y1, w_f), face(b, y1, w_b)], g, away=ctr)
    pface(PA, "metal", [face(a, y0, w_b), face(b, y0, w_b), face(b, y1, w_b), face(a, y1, w_b)], away=ctr)
    MET = {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")}
    for u in (-44.0, -28.0, -12.0, 4.0, 20.0, 36.0, 46.0):
        lb_side(PA, "N", u - 0.25, u + 0.25, PT + 0.1, y1 - 0.3, -1.4, -0.7, "metal")           # 세로 다리 (난간 갓돌 위)
        lseg(PA, "metal", WP("N", u, RT - 0.2, -5.0), WP("N", u, y1 - 1.0, -1.0), 0.3, 0.3)       # 뒤 버팀 (지붕 속에서)
    lb_side(PA, "N", a, b, PT + 0.1, PT + 0.75, -1.35, -0.7, "metal")                              # 받침 보
    # 왼쪽 끝 간판 한 장 처짐 → 표현: 오른쪽 위 모서리 녹물 (텍스처) — 형태는 온전


def canopies(PA, A, rng):
    """정문 두 곳 차양 (x −94..−68, 66..92, 바깥 8, y 11.5..12.5) + 기둥."""
    for (a, b) in ((-94.0, -68.0), (66.0, 92.0)):
        lb_side(PA, "N", a, b, 11.7, 12.5, -0.3, 8.0, "metal", skip=("-w",))                     # 판 (벽 속 0.3)
        lb_side(PA, "N", a - 0.2, b + 0.2, 11.3, 12.9, 7.8, 8.2, "trim")                         # 앞 처마판
        for u in (a + 0.6, b - 0.6):
            lb_side(PA, "N", u - 0.25, u + 0.25, -0.05, 11.8, 7.25, 7.75, "metal", skip=("-y",))
            lb_side(PA, "N", u - 0.45, u + 0.45, -0.05, 0.25, 7.05, 7.95, "metal", skip=("-y",))
        for k in range(1, 4):
            u = a + (b - a) * k / 4
            lb_side(PA, "N", u - 0.12, u + 0.12, 11.45, 11.75, -0.2, 7.8, "metal", skip=("-w",))   # 밑 보


def dock_outside(PA, A, rng):
    """하역장 앞판 (x −24..44, z 60..72, 윗면 0.3) + 볼라드 + 범퍼."""
    lbox(PA, {"-u": "trim", "+u": "trim", "-y": None, "+y": "floor", "-w": None, "+w": "trim"},
         [(x, y, z) for x in (-24.0, 44.0) for y in (0.0, FT - 0.08) for z in (Z1, 72.0)])   # 문턱(FT) 보다 살짝 낮게 — 면 겹침 방지
    for x in (-20.0, 40.0):
        Mb = tf(x, 70.5, 0, FT - 0.05)
        A.cyl("red", Mb, (0, 0, 0), (0, 0, 3.6), 0.45, 10)
    for (a, b) in DOCK:
        for u in (a - 1.3, b + 1.3):
            lb_side(PA, "S", u - 0.6, u + 0.6, 1.0, 3.0, 0.0, 0.5, "dark", skip=("-w",))        # 고무 범퍼


def downpipes(PA, A):
    for (side, u) in (("S", -60.0), ("S", 60.0), ("E", 50.0), ("W", 50.0), ("E", -56.0), ("W", -56.0)):
        p0 = Vector(WP(side, u, 0.2, 0.45)); p1 = Vector(WP(side, u, RT - 0.4, 0.45))
        A.cyl("metal", Matrix.Identity(4), B(tuple(p0)), B(tuple(p1)), 0.3, 8)
        lb_side(PA, side, u - 0.5, u + 0.5, RT - 0.9, RT - 0.3, 0.0, 0.8, "metal", skip=("-w",))


def roof_stuff(PA, A, rng):
    for (x, z) in ((40.0, -30.0), (70.0, -30.0), (40.0, 35.0), (-20.0, 35.0), (90.0, 10.0)):
        P_(PA, A, ac_unit, x, z, rng.uniform(-5, 5), y=RT, collide=False)
    for (x, z) in ((0.0, -10.0), (20.0, 20.0), (-30.0, -40.0), (60.0, 45.0)):
        M = tf(x, z, 0, RT - 0.05)
        A.box("metal", M, (0, 0, 0.6), (2.4, 2.4, 1.2), bottom=False)
        A.box("metal", M, (0, 0, 1.45), (3.0, 3.0, 0.3))


# ---------------- 유리·문 ----------------
def glass_all(PA, rng):
    for (side, a, b, y0, y1, br) in GLASS:
        pane_glass(PA, rng, side, a, b, y0, y1, br)
    # 칸막이 사무실 창 (z 20.5 평면): 깨짐 — 틀 가장자리 조각만 (cafe pane_glass 는 바깥벽 전용이라 직접)
    a, b = OFF_VIEW
    for k in range(8):
        p = a + (b - a) * k / 8 + 0.3; q = a + (b - a) * (k + 1) / 8 - 0.3
        if rng.random() < 0.35:
            cs = [(x, y, z) for x in (p, q) for y in (OFF_Y[0] + 0.25, OFF_Y[1] - 0.25) for z in (P_Z[0] + 0.47, P_Z[0] + 0.53)]
            lbox(PA, {k_: "glass" for k_ in ("-u", "+u", "-y", "+y", "-w", "+w")}, cs)


def doors(PA, A, rng):
    # 정문 자동문: 왼짝은 열려 벽 안쪽에 (w −1.3..−1.15), 오른짝은 틀만 남고 유리 깨짐
    for (a, b) in N_DOORS:
        wd = (b - a) / 2
        y0, y1 = FT - 0.05, DOOR_H + 0.1
        def leaf(u0, u1, w0, w1, glass):
            for (p, q, r, s) in ((u0, u0 + 0.3, y0, y1), (u1 - 0.3, u1, y0, y1), (u0 + 0.3, u1 - 0.3, y0, y0 + 0.5), (u0 + 0.3, u1 - 0.3, y1 - 0.4, y1)):
                lb_side(PA, "N", p, q, r, s, w0, w1, "metal")
            if glass:
                lb_side(PA, "N", u0 + 0.3, u1 - 0.3, y0 + 0.5, y1 - 0.4, (w0 + w1) / 2 - 0.03, (w0 + w1) / 2 + 0.03, "glass")
        leaf(a - wd + 1.5, a + 1.5, -1.35, -1.15, glass=rng.random() < 0.5)
        leaf(b - wd, b, -0.6, -0.4, glass=False)
        pane_glass(PA, rng, "N", b - wd + 0.3, b - 0.3, y0 + 0.5, y1 - 0.4, True)
        lb_side(PA, "N", a - 0.5, b + 0.5, DOOR_H + 0.45, DOOR_H + 1.6, -1.6, -1.0, "metal", skip=("+w",))   # 문 위 레일 상자 (안)
    # 서쪽 옆문: 유리문 밖으로 70°
    a, b = W_DOOR
    leaf_box(PA, "W", a + 0.3, 1, 70, -0.5, b - a - 0.6, FT + 0.1, DOOR_H - 0.2,
             [(0.0, 0.3, FT + 0.1, DOOR_H - 0.2, -0.1, 0.1, "metal"), (b - a - 0.9, b - a - 0.6, FT + 0.1, DOOR_H - 0.2, -0.1, 0.1, "metal"),
              (0.3, b - a - 0.9, FT + 0.1, FT + 0.7, -0.09, 0.09, "metal"), (0.3, b - a - 0.9, DOOR_H - 0.6, DOOR_H - 0.2, -0.09, 0.09, "metal")], inward=False)
    # 뒷문 (사무실 아래 창고): 철문 안으로 95°
    a, b, h = BACK_DOOR
    leaf_box(PA, "S", b - 0.2, -1, 95, -0.5, b - a - 0.4, FT + 0.1, h - 0.2,
             [(0.0, b - a - 0.4, FT + 0.1, h - 0.2, -0.08, 0.08, "metal"), (b - a - 1.1, b - a - 0.8, 4.0, 4.4, -0.22, -0.08, "dark")])
    # 칸막이 창고 문 (쌍여닫이 고무문, 창 달림): 하나는 양쪽 열림, 하나는 한 짝 떨어져 누움
    for k, (a, b, h) in enumerate(P_DOORS):
        wd = (b - a) / 2 - 0.15
        for (hu, sgn, ang) in ((a + 0.1, 1, 80 if k == 0 else 40), (b - 0.1, -1, 85)):
            if k == 1 and sgn < 0:
                M = tf((a + b) / 2 + 1.0, P_Z[1] + 4.0, 20, FT + 0.12)
                A.box("dark", M, (0, 0, 0), (h - 1.0, wd, 0.2))
                continue
            pts = []
            hp = Vector((hu, 0, P_Z[1] + 0.05))
            d = Vector((sgn * math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))))
            nrm = Vector((d.z, 0, -d.x))
            for s_ in (0.0, wd):
                for y in (FT + 0.1, h - 0.5):
                    for t in (-0.08, 0.08):
                        q = hp + d * s_ + nrm * t; pts.append((q.x, y, q.z))
            lbox(PA, {k_: "dark" for k_ in ("-u", "+u", "-y", "+y", "-w", "+w")}, pts)
    # 냉동실 문 (칸막이 x 80..88): 두꺼운 문 안쪽(남)으로 100°
    a, b, h = FRZ_DOOR
    hp = Vector((a + 0.2, 0, P_Z[1] + 0.05))
    d = Vector((math.cos(math.radians(100)), 0, math.sin(math.radians(100))))
    nrm = Vector((d.z, 0, -d.x))
    pts = []
    for s_ in (0.0, b - a - 0.4):
        for y in (FT + 0.1, h - 0.2):
            for t in (0.0, 0.5):
                q = hp + d * s_ + nrm * t; pts.append((q.x, y, q.z))
    lbox(PA, {k_: "panel" for k_ in ("-u", "+u", "-y", "+y", "-w", "+w")}, pts)
    # 사무실 문 (동쪽 벽 x −48..−47, z 54..58.5): 안(서)으로 90°
    hp = Vector((-48.05, 0, 58.3))
    pts = []
    for s_ in (0.0, 4.1):
        for y in (OT + 0.1, 18.1):
            for t in (-0.08, 0.08):
                q = hp + Vector((-s_, 0, 0)) + Vector((0, 0, t)); pts.append((q.x, y, q.z))
    lbox(PA, {k_: "wood" for k_ in ("-u", "+u", "-y", "+y", "-w", "+w")}, pts)


def dock_shutters(PA, A, rng):
    """하역 셔터 3: 닫힘 / 반쯤 올라감 / 다 올라가고 한 장 떨어져 바깥 앞판에 찌그러져 누움. 셔터는 안쪽 면 (w −1.3..−1.12)."""
    for k, (a, b) in enumerate(DOCK):
        lb_side(PA, "S", a - 0.6, b + 0.6, DOCK_H + 0.1, DOCK_H + 1.9, -2.6, -1.0, "metal", skip=("+w",))     # 감김 상자 (벽에 붙음)
        for u in (a - 0.35, b + 0.05):
            lb_side(PA, "S", u, u + 0.3, FT, DOCK_H + 0.1, -1.48, -1.0, "metal", skip=("+w", "-y"))            # 레일
        bottom = (FT - 0.05, 6.5, DOCK_H - 0.6)[k]
        y = bottom; i = 0
        while y < DOCK_H - 0.02:
            t = min(0.6, DOCK_H - y)
            dw = 0.08 if i % 2 else 0.0
            lb_side(PA, "S", a - 0.15, b + 0.15, y, y + t + 0.05, -1.32 - dw, -1.14 - dw, "shutter")
            y += t; i += 1
        if k == 2:   # 떨어진 셔터 판 (찌그러짐: 두 판이 꺾임)
            c = Vector(((a + b) / 2, FT + 0.35, Z1 + 6.0))
            tbox(PA, "shutter", tuple(c + Vector((-2.8, 0, 0))), (6.0, 0.15, 5.0), rotm(("Z", 8), ("Y", 12)))
            tbox(PA, "shutter", tuple(c + Vector((2.7, 0.6, 0.2))), (5.6, 0.15, 5.0), rotm(("Z", -14), ("Y", 9)))


# ---------------- 천장 위 (철골 보·덕트·등·통로 표지) ----------------
def in_hole(x, z, pad=0.0):
    for (a, b, c, d) in HOLE_CUTS:
        if a - pad < x < b + pad and c - pad < z < d + pad:
            return True
    return False


def ibeam(PA, x, z0, z1, y_top=CH + 0.2, h=1.2):
    """N–S 철골 보 (I 모양: 위·아래 날개 + 몸통). 위는 지붕판 속 0.2."""
    yb = y_top - 0.2 - h
    lbox(PA, {"-u": "metal", "+u": "metal", "-y": "metal", "+y": None, "-w": "metal", "+w": "metal"},
         [(xx, yy, zz) for xx in (x - 0.5, x + 0.5) for yy in (y_top - 0.32, y_top) for zz in (z0, z1)])
    lbox(PA, {k: "metal" for k in ("-u", "+u", "-y", "+y", "-w", "+w")},
         [(xx, yy, zz) for xx in (x - 0.5, x + 0.5) for yy in (yb, yb + 0.12) for zz in (z0, z1)])
    lbox(PA, {"-u": "metal", "+u": "metal", "-y": None, "+y": None, "-w": "metal", "+w": "metal"},
         [(xx, yy, zz) for xx in (x - 0.09, x + 0.09) for yy in (yb + 0.1, y_top - 0.3) for zz in (z0, z1)])


def overhead(PA, A, rng):
    # 철골 보: x −100..110 (15 간격), 매장 z −59.2..19.8, 창고 z 21.2..58.8 (끝은 벽 속 0.2)
    for x in np.arange(-100.0, 111.0, 15.0):
        x = float(x)
        for (z0, z1) in ((Z0 + 0.8, P_Z[0] + 0.2), (P_Z[1] - 0.2, Z1 - 0.8)):
            if x < -50 and z0 < 0:      # 구멍을 지나는 보 → 구멍 가장자리에서 끊기고 끝이 처짐
                segs, edges = [], []
                zz = z0; inside = False; start = z0
                for zi in np.arange(z0, z1, 0.5):
                    h_ = in_hole(x, float(zi), 0.3)
                    if h_ and not inside:
                        segs.append((start, float(zi))); edges.append(float(zi)); inside = True
                    elif not h_ and inside:
                        start = float(zi); edges.append(float(zi)); inside = False
                segs.append((start, z1))
                for (p, q) in segs:
                    if q - p > 1.0:
                        ibeam(PA, x, p, q)
                for e in edges:     # 처진 끝: 구멍 쪽으로 꺾여 내려옴
                    sgn = 1 if in_hole(x, e + 1.0) else -1
                    p0 = Vector((x, CH - 0.7, e)); p1 = p0 + Vector((rng.uniform(-0.6, 0.6), -rng.uniform(3.0, 6.0), sgn * rng.uniform(2.0, 3.5)))
                    lseg(PA, "metal", tuple(p0 + Vector((0, 0, -sgn * 0.6))), tuple(p1), 1.0, 0.9)
                continue
            ibeam(PA, x, z0, z1)
    # 가로 보 (E–W) 매장 가운데 z −20, 창고 z 40 (사무실 위는 사무실 천장이라 생략)
    for (z, xa, xb) in ((-20.0, -55.5, X1 - 0.8), (40.0, -47.5, 70.4)):
        lbox(PA, {"-u": "metal", "+u": "metal", "-y": "metal", "+y": None, "-w": "metal", "+w": "metal"},
             [(xx, yy, zz) for xx in (xa, xb) for yy in (CH - 0.75, CH + 0.2) for zz in (z - 0.35, z + 0.35)])
    # 둥근 덕트 (x 60, 매장 북쪽 벽 → 칸막이)
    M = Matrix.Identity(4)
    A.cyl("steel", M, B((60.0, CH - 2.4, Z0 + 0.8)), B((60.0, CH - 2.4, P_Z[0] + 0.2)), 1.2, 16)
    for z in np.arange(Z0 + 8.0, P_Z[0], 12.0):
        A.box("metal", Matrix.Translation(B((60.0, 0, float(z)))), (0, 0, CH - 0.7), (0.15, 0.15, 1.6))  # 매다는 끈 (B 축: x,y,z = −lx, lz, ly)
    # 줄 조명 (진열대 사이 통로 위, y 16.8) — 몇 개 처지고 몇 개 떨어짐
    lights = [(x, z) for x in (-49.0, -35.0, -21.0, -7.0, 7.0, 21.0, 35.0, 49.0) for z in (-19.0, -6.0, 7.0)]
    lights += [(x, z) for x in (66.0, 84.0, 102.0) for z in (-40.0, -20.0, 0.0)]
    lights += [(x, -48.0) for x in (-40.0, -8.0, 24.0, 56.0)]
    lights += [(x, z) for x in (-20.0, 10.0, 40.0) for z in (32.0, 46.0)]
    for (x, z) in lights:
        r = rng.random()
        ystrip = 16.8 if z < P_Z[0] else 17.6
        if r < 0.08 and z < P_Z[0]:      # 떨어짐
            M = tf(x + rng.uniform(-1, 1), z + rng.uniform(-2, 2), rng.uniform(70, 110), FT + 0.05)
            A.box("metal", M, (0, 0, 0.18), (8.0, 0.6, 0.36))
            A.box("lamp", M, (0, 0, 0.42), (7.6, 0.4, 0.12))
            A.cyl("dark", Matrix.Identity(4), B((x, CH, z - 3.5)), B((x + 0.4, ystrip - 0.2, z - 3.6)), 0.04, 4, caps=False)
            continue
        Mf = Matrix.Translation(B((x, ystrip, z)))
        if r < 0.22:     # 한쪽 줄 끊겨 늘어짐
            Mf = Mf @ Matrix.Rotation(math.radians(-rng.uniform(15, 28)), 4, 'X')    # 줄 남은 쪽(−3.5) 이 위
        A.box("metal", Mf, (0, 0, 0.2), (0.6, 8.0, 0.4))
        A.box("lamp", Mf, (0, 0, -0.03), (0.4, 7.6, 0.1))
        for s in ((-3.5,) if r < 0.22 else (-3.5, 3.5)):
            top = B((x, CH + 0.1, z + s)); bot = Mf @ Vector((0, s, 0.4))
            A.cyl("dark", Matrix.Identity(4), top, bot, 0.04, 4, caps=False)
    # 통로 번호판 (진열대 사이·양끝 8개, 북쪽 끝 위 z −26, 아틀라스 4×2 칸)
    xs = [-49.0, -35.0, -21.0, -7.0, 7.0, 21.0, 35.0, 49.0]
    for i, x in enumerate(xs):
        cu, cv = i % 4, i // 4
        u0, u1 = cu / 4 + 0.004, (cu + 1) / 4 - 0.004
        v1, v0 = 1 - cv / 2 - 0.004, 1 - (cv + 1) / 2 + 0.004
        z = -26.0; ya, yb = 13.2, 16.7; xa, xb = x - 1.75, x + 1.75
        uvf = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        pface(PA, "aisle", [(xb, ya, z - 0.06), (xa, ya, z - 0.06), (xa, yb, z - 0.06), (xb, yb, z - 0.06)], uvf, away=(x, 15, z))   # 북쪽 면: 왼쪽 = 동
        pface(PA, "aisle", [(xa, ya, z + 0.06), (xb, ya, z + 0.06), (xb, yb, z + 0.06), (xa, yb, z + 0.06)], uvf, away=(x, 15, z))   # 남쪽 면: 왼쪽 = 서
        g = [(u0 + 0.01, v0 + 0.01)] * 4
        for (p, q) in (((xa, ya), (xa, yb)), ((xb, yb), (xb, ya)), ((xa, yb), (xb, yb)), ((xb, ya), (xa, ya))):
            pface(PA, "aisle", [(p[0], p[1], z - 0.06), (q[0], q[1], z - 0.06), (q[0], q[1], z + 0.06), (p[0], p[1], z + 0.06)], g, away=(x, 15, z))
        tilt = 0.0 if rng.random() > 0.25 else rng.uniform(-20, 20)
        for s in (-1.2, 1.2):
            A.cyl("dark", Matrix.Identity(4), B((x + s, CH + 0.1, z)), B((x + s + (0.0 if tilt == 0 else tilt * 0.02), yb - 0.05, z)), 0.04, 4, caps=False)


def stair_rail(PA, A):
    """계단 동쪽 난간 (기둥 + 기울어진 손잡이) + 계단참 동쪽 난간."""
    x = STAIR_X[1] - 0.25
    z0, z1 = STAIR_Z
    allm = {k_: "metal" for k_ in ("-u", "+u", "-y", "+y", "-w", "+w")}
    for k in range(6):
        z = z0 + 1.0 + k * (z1 - z0 - 2.0) / 5
        y = FT + math.floor((z - z0) / ((z1 - z0) / 10) + 1) * 1.0
        lbox(PA, allm, [(xx, yy, zz) for xx in (x - 0.1, x + 0.1) for yy in (y - 0.1, y + 3.3) for zz in (z - 0.1, z + 0.1)])
    lseg(PA, "metal", (x, FT + 1.0 + 3.3, z0 + 0.5), (x, OT + 3.3, z1), 0.16, 0.16)
    lseg(PA, "metal", (-39.25, OT + 3.3, 53.6), (-39.25, OT + 3.3, 58.9), 0.16, 0.16)
    for z in (53.8, 56.3, 58.8):
        lbox(PA, allm, [(xx, yy, zz) for xx in (-39.35, -39.15) for yy in (OT - 0.1, OT + 3.4) for zz in (z - 0.1, z + 0.1)])


# ---------------- 소품 (Acc/PAcc: 로컬 x 앞, y 왼, z 위) ----------------
def checkout(PA, A, M, rng, L=10.0):
    pbox(PA, "paint", M, (0, 0, 1.6), (L, 2.4, 3.2), bottom=False)
    pbox(PA, "dark", M, (-0.8, 0, 3.225), (L - 2.6, 1.6, 0.15))
    pbox(PA, "red", M, (0, 1.25, 1.6), (L - 0.4, 0.1, 0.5))
    pbox(PA, "dark", M, (L / 2 - 1.3, 0.4, 3.53), (1.1, 1.0, 0.7))
    pbox(PA, "dark", M, (L / 2 - 1.3, 0.55, 4.25), (0.15, 0.9, 0.7))
    A.cyl("metal", M, (L / 2 - 0.3, -1.0, 3.18), (L / 2 - 0.3, -1.0, 6.6), 0.08, 6, caps=False)
    pbox(PA, "lamp", M, (L / 2 - 0.3, -1.0, 6.85), (0.5, 0.5, 0.5))
    # 계산대 옆 작은 진열 (껌·과자 칸)
    pbox(PA, "metal", M, (1.0, -1.55, 1.5), (3.2, 0.7, 3.0), bottom=False)
    for z in (1.2, 2.2):
        for k in range(rng.randint(1, 4)):
            if rng.random() < 0.5:
                Mi = M @ Matrix.Translation((rng.uniform(-0.3, 2.3), -1.95, z + 0.25))
                prod(PA, Mi, (0, 0, 0), (0.6, 0.12, 0.5), rng, front="-y")
    return (L, 3.4, 3.4)


def cooler(PA, A, M, rng, L=48.0, H=7.0, D=5.0, loot=0.6):
    """벽 냉장 진열장 (앞 = +y). 받침·뒤판·윗덮개·끝판·칸막이·선반 3단·우유팩."""
    pbox(PA, "steel", M, (0, 0, 0.9), (L, D, 1.8), bottom=False)
    pbox(PA, "steel", M, (0, -D / 2 + 0.4, (1.75 + H) / 2), (L - 0.1, 0.6, H - 1.75))
    pbox(PA, "steel", M, (0, -0.25, H - 0.45), (L, 3.5, 0.8))
    pbox(PA, "lamp", M, (0, 0.9, H - 0.95), (L - 0.8, 0.3, 0.08))
    pbox(PA, "red", M, (0, D / 2 + 0.03, 1.2), (L - 0.2, 0.06, 0.4))
    for sx in (-1, 1):
        pbox(PA, "steel", M, (sx * (L / 2 - 0.05), 0, (H + 0.05) / 2), (0.3, D + 0.3, H + 0.05), bottom=False)
    n = max(1, int(round(L / 8.0)))
    for k in range(1, n):
        x = -L / 2 + k * L / n
        pbox(PA, "steel", M, (x, -0.47, (1.75 + H - 0.8) / 2), (0.12, 2.95, H - 0.8 - 1.75))
    for z in (2.9, 4.1, 5.3):
        pbox(PA, "metal", M, (0, -0.6, z), (L - 0.7, 2.4, 0.06))
        x = -L / 2 + 0.5
        while x < L / 2 - 0.8:
            w = rng.uniform(0.5, 0.8)
            if rng.random() > loot:
                Mi = M @ Matrix.Translation((x + w / 2, rng.uniform(-1.1, 0.0), z + 0.03 + 0.45))
                prod(PA, Mi, (0, 0, 0), (w, 0.6, 0.9), rng, front="+y")
            x += w + rng.uniform(0.05, 0.4)
    x = -L / 2 + 0.5
    while x < L / 2 - 1.2:                 # 받침 위 (아래 칸) 상자
        w = rng.uniform(0.8, 1.4)
        if rng.random() > loot + 0.1:
            Mi = M @ Matrix.Translation((x + w / 2, rng.uniform(-0.9, 0.9), 1.8 + 0.4))
            prod(PA, Mi, (0, 0, 0), (w, 1.0, 0.8), rng, front="+y")
        x += w + rng.uniform(0.2, 0.8)
    return (L, D, H)


def produce_table(PA, A, M, rng, L=10.0, Wd=6.0):
    pbox(PA, "wood", M, (0, 0, 1.2), (L, Wd, 2.4), bottom=False)
    for i in range(int(L // 2.4)):
        for j in (-1, 1):
            if rng.random() < 0.8:
                x = -L / 2 + 1.25 + i * 2.4
                Mt = M @ Matrix.Translation((x, j * 1.4, 2.4 + 0.02)) @ Matrix.Rotation(math.radians(j * -10), 4, 'X') @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, 'Z')
                pbox(PA, "wood_l", Mt, (0, 0, 0.4), (2.1, 2.6, 0.8), bottom=False)
                for k in range(rng.randint(0, 3)):
                    pbox(PA, "plant", Mt, (rng.uniform(-0.6, 0.6), rng.uniform(-0.8, 0.8), 0.85), (rng.uniform(0.4, 0.8), rng.uniform(0.4, 0.8), 0.35))
    return (L, Wd, 3.2)


def cart(PA, A, M, rng, tip=0.0):
    if tip:
        M = M @ Matrix.Translation((0, 0, 0.92)) @ Matrix.Rotation(math.radians(tip), 4, 'X')   # 옆으로 누움: 옆 난간이 바닥에
    for sx in (-1.2, 1.2):
        for sy in (-0.75, 0.75):
            A.box("dark", M, (sx, sy, 0.25), (0.45, 0.15, 0.5), bottom=False)
    for sy in (-0.75, 0.75):
        A.box("metal", M, (0, sy, 0.6), (2.8, 0.1, 0.1))
        A.box("metal", M, (-0.1, sy, 3.0), (2.8, 0.08, 0.08))
        A.box("metal", M, (-0.1, sy, 2.3), (2.8, 0.06, 0.06))
        for sx in (-1.45, 1.25):
            A.box("metal", M, (sx, sy, 2.3), (0.1, 0.1, 1.4))
    for sx in (-1.45, 1.25):
        A.box("metal", M, (sx, 0, 3.0), (0.08, 1.5, 0.08))
        A.box("metal", M, (sx, 0, 1.6), (0.08, 1.5, 0.06))
    A.box("metal", M, (-0.1, 0, 1.6), (2.7, 1.4, 0.05))
    A.box("metal", M, (-1.15, 0, 0.6), (0.1, 1.5, 0.1))
    A.box("red", M, (-1.8, 0, 3.45), (0.15, 1.7, 0.15))
    for sy in (-0.75, 0.75):
        A.box("metal", M, (-1.62, sy, 3.22), (0.4, 0.07, 0.07))
    return (3.6, 1.8, 3.5)


def pallet(PA, M, rng):
    """4×3 팔레트 (밑면 없음): 받침 3 + 윗판 5."""
    for sy in (-1.2, 0.0, 1.2):
        pbox(PA, "wood_l", M, (0, sy, 0.17), (4.0, 0.45, 0.34), bottom=False)
    for k in range(5):
        pbox(PA, "wood_l", M, (-1.6 + k * 0.8, 0, 0.42), (0.55, 3.0, 0.16), bottom=False)


def load(PA, M, rng, hmax, loot):
    """팔레트 위 짐: 상자 쌓음 / 비닐 감은 덩어리 / (약탈) 몇 개만 흩어짐."""
    r = rng.random()
    z = 0.5
    if r < loot:
        for k in range(rng.randint(0, 2)):
            Mi = M @ Matrix.Translation((rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 0.8), z)) @ Matrix.Rotation(math.radians(rng.uniform(0, 90)), 4, 'Z')
            pbox(PA, "box", Mi, (0, 0, 0.5), (rng.uniform(1.0, 1.6), rng.uniform(0.9, 1.4), 1.0), bottom=False)
        return
    if r < loot + 0.25:
        h = rng.uniform(2.0, hmax)
        pbox(PA, "wrap", M, (0, 0, z + h / 2), (3.8, 2.9, h), bottom=False)
        return
    rows = int(min(3, hmax // 1.1))
    for i in range(max(1, rows)):
        for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            if i == rows - 1 and rng.random() < 0.3:
                continue
            Mi = M @ Matrix.Translation((sx * 0.95, sy * 0.72, z + i * 1.1)) @ Matrix.Rotation(math.radians(rng.uniform(-3, 3)), 4, 'Z')
            pbox(PA, "box", Mi, (0, 0, 0.53), (1.8, 1.35, 1.06), bottom=False)


def rack(PA, A, M, rng, L=52.0, H=14.0, D=3.4, levels=(4.8, 9.3, 13.8), loot=0.45):
    """팔레트 랙 (로컬 x 길이, y 깊이, z 위). 기둥·가로대·보 = rack (주황), 팔레트·짐."""
    nb = max(1, int(round(L / 9.0)))
    bay = L / nb
    for k in range(nb + 1):
        x = max(-L / 2 + 0.15, min(L / 2 - 0.15, -L / 2 + k * bay))
        for sy in (-1, 1):
            pbox(PA, "rack", M, (x, sy * (D / 2 - 0.15), H / 2), (0.3, 0.3, H), bottom=False)
        for z in (1.5, 6.0, 10.5):
            pbox(PA, "rack", M, (x, 0, z), (0.12, D - 0.3, 0.12))
    for z in levels:
        for sy in (-1, 1):
            pbox(PA, "rack", M, (0, sy * (D / 2 - 0.15), z - 0.25), (L - 0.3, 0.18, 0.5))
    for lv in (0.0,) + tuple(levels):
        hmax = 3.6 if lv < levels[-1] else 4.4
        for k in range(nb):
            x0 = -L / 2 + k * bay
            np_ = 2 if bay > 8.5 else 1
            for j in range(np_):
                if rng.random() < loot * 0.5:
                    continue
                xc = x0 + bay * (j + 0.5) / np_
                Mp = M @ Matrix.Translation((xc + rng.uniform(-0.2, 0.2), rng.uniform(-0.1, 0.1), lv + (0.0 if lv == 0 else 0.0))) @ Matrix.Rotation(math.radians(rng.uniform(-3, 3)), 4, 'Z')
                pallet(PA, Mp, rng)
                load(PA, Mp, rng, hmax, loot)
    return (L, D, H)


def rack_(PA, A, M, rng, **kw):
    return rack(PA, A, M, rng, **kw)


def baler(PA, A, M, rng):
    A.box("dark", M, (0, 0, 3.5), (5.0, 4.0, 7.0), bottom=False)
    A.box("red", M, (2.55, 0, 3.0), (0.12, 3.6, 3.0))
    A.box("metal", M, (0, 0, 7.4), (4.0, 3.0, 0.8))
    return (5.2, 4.0, 8.0)


def pallet_jack(PA, A, M, rng):
    for sy in (-0.7, 0.7):
        A.box("red", M, (0, sy, 0.2), (4.0, 0.6, 0.3), bottom=False)
    A.box("red", M, (-2.1, 0, 0.6), (0.6, 2.0, 1.0), bottom=False)
    A.cyl("dark", M, (-2.1, 0, 1.1), (-2.9, 0, 4.0), 0.08, 6)
    A.box("dark", M, (-2.95, 0, 4.1), (0.15, 1.0, 0.15))
    return (5.0, 2.0, 4.2)


def safe_(PA, A, M, rng):
    A.box("dark", M, (0, 0, 1.8), (2.6, 2.6, 3.6), bottom=False)
    A.box("dark", M, (1.4, 0.9, 1.8), (0.1, 2.2, 3.0))     # 문 열림
    return (2.8, 2.6, 3.6)


def lockers_(PA, A, M, rng, n=4):
    return lockers(A, M, rng, n=n)


def vending_(PA, A, M, rng):
    return vending(A, M, rng)


def table_(PA, A, M, rng, L=8.0, Wd=3.6):
    return table(A, M, rng, L=L, Wd=Wd)


def freezer_shelf(PA, A, M, rng, L=30.0, H=8.0, D=2.6):
    for k in range(int(L // 6) + 1):
        x = max(-L / 2 + 0.1, min(L / 2 - 0.1, -L / 2 + k * 6))
        for sy in (-1, 1):
            pbox(PA, "steel", M, (x, sy * (D / 2 - 0.1), H / 2), (0.15, 0.15, H), bottom=False)
    for z in (1.0, 3.2, 5.4, 7.6):
        pbox(PA, "steel", M, (0, 0, z), (L - 0.1, D - 0.1, 0.08))
        x = -L / 2 + 0.6
        while x < L / 2 - 1.2:
            w = rng.uniform(1.0, 1.8)
            if rng.random() < 0.45:
                Mi = M @ Matrix.Translation((x + w / 2, rng.uniform(-0.3, 0.3), z + 0.04)) @ Matrix.Rotation(math.radians(rng.uniform(-5, 5)), 4, 'Z')
                pbox(PA, "box", Mi, (0, 0, 0.5), (w, 1.6, 1.0), bottom=False)
            x += w + rng.uniform(0.2, 0.7)
    return (L, D, H)


# ---------------- 무너진 지붕 ----------------
RUBBLE_COLS = [(-104.0, -60.0, FT, 5.3, -28.0, -6.0), (-98.0, -70.0, 5.3, 8.3, -22.0, -12.0)]


def collapse(PA, A, rng):
    # 잔해 더미: 아래층 (윗면 3.5~5.8) + 위층 (윗면 7~9), 덩어리마다 비스듬
    def chunk(x, z, top, size):
        sx, sz = size, size * rng.uniform(0.6, 1.2)
        sy = rng.uniform(1.2, 2.6)
        R = rotm(("Y", rng.uniform(0, 180)), ("X", rng.uniform(-28, 28)), ("Z", rng.uniform(-28, 28)))
        c = (x, top - sy / 2, z)
        mats = {"-u": "rubble", "+u": "rubble", "-y": "ceil", "+y": "roof", "-w": "rubble", "+w": "rubble"}
        if rng.random() < 0.55:
            mats = "rubble"
        tbox(PA, mats, c, (sx, sy, sz), R)
    for (x0, x1, y0, y1, z0, z1) in RUBBLE_COLS:
        nx, nz = int((x1 - x0) / 4.5), int((z1 - z0) / 4.5)
        for i in range(nx + 1):
            for j in range(nz + 1):
                x = x0 + (x1 - x0) * (i + rng.uniform(0.1, 0.9)) / (nx + 1)
                z = z0 + (z1 - z0) * (j + rng.uniform(0.1, 0.9)) / (nz + 1)
                edge = min(x - x0, x1 - x, z - z0, z1 - z) / 4.0
                top = y0 + (y1 - y0) * min(1.0, 0.45 + edge) + rng.uniform(-0.6, 0.5)
                chunk(x, z, top, rng.uniform(3.0, 6.5))
    for _ in range(26):     # 둘레 흩어진 작은 조각
        ang = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.0, 1.0)
        x = -82.0 + math.cos(ang) * (24 + rr * 6); z = -17.0 + math.sin(ang) * (13 + rr * 5)
        if not (X0 + 2 < x < -50 and -40 < z < 8):
            continue
        s = rng.uniform(0.6, 1.6)
        tbox(PA, "rubble", (x, FT + s * 0.25, z), (s, s * 0.6, s * rng.uniform(0.6, 1.1)), rotm(("Y", rng.uniform(0, 180)), ("X", rng.uniform(-20, 20))))
    # 떨어진 지붕판 A: 동쪽 끝이 구멍 가장자리(x −56) 아래에 걸리고 서쪽 끝이 더미 위로
    RA = rotm(("Z", 38.0))
    mats = {"-u": "rubble", "+u": "rubble", "-y": "ceil", "+y": "roof", "-w": "rubble", "+w": "rubble"}
    tbox(PA, mats, (-66.5, 8.6, -15.0), (26.0, 1.0, 26.0), RA, collide=True)
    # 판 B: 북서쪽, 두 축으로 기울어 더미에 기댐
    RB_ = rotm(("X", -20.0), ("Z", -14.0))
    tbox(PA, mats, (-94.0, 5.8, -24.0), (20.0, 1.0, 16.0), RB_, collide=True)
    # 철근: 판 A 위 끝 → 천장 가장자리, 구멍 가장자리에서 삐져나옴
    top_end = Vector((-66.5, 8.6, -15.0)) + RA @ Vector((13.0, 0.5, 0.0))
    for k in range(6):
        p0 = top_end + Vector((0, 0, -11 + k * 4.3))
        p1 = Vector((-55.6, CH + 0.1, -12 + k * 4.0 + rng.uniform(-1, 1)))
        mid = (p0 + p1) / 2 + Vector((rng.uniform(-0.6, 0.6), -rng.uniform(0.3, 1.2), 0))
        A.cyl("metal", Matrix.Identity(4), B(tuple(p0)), B(tuple(mid)), 0.07, 4, caps=False)
        A.cyl("metal", Matrix.Identity(4), B(tuple(mid)), B(tuple(p1)), 0.07, 4, caps=False)
    for _ in range(40):
        e = rng.choice(("x0", "x1", "z0", "z1"))
        a, b, c, d = HOLE
        if e in ("x0", "x1"):
            x = a if e == "x0" else b; z = rng.uniform(c + 1, d - 1)
            if in_hole(x + (-0.6 if e == "x0" else 0.6), z):
                continue
            p0 = Vector((x + (-0.3 if e == "x0" else 0.3), CH + 0.5, z)); dirv = Vector((1 if e == "x0" else -1, rng.uniform(-1.2, -0.2), rng.uniform(-0.3, 0.3)))
        else:
            z = c if e == "z0" else d; x = rng.uniform(a + 1, b - 1)
            if in_hole(x, z + (-0.6 if e == "z0" else 0.6)):
                continue
            p0 = Vector((x, CH + 0.5, z + (-0.3 if e == "z0" else 0.3))); dirv = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-1.2, -0.2), 1 if e == "z0" else -1))
        p1 = p0 + dirv.normalized() * rng.uniform(1.0, 3.2)
        A.cyl("metal", Matrix.Identity(4), B(tuple(p0)), B(tuple(p1)), 0.06, 4, caps=False)
    # 깔린 진열대 3 (구멍 남쪽 끝): 기울고 위에 덩어리
    for x in (-98.0, -84.0, -70.0):
        P_(PA, A, gondola, x, 8.0, 90 + rng.uniform(-8, 8), collide=False, L=8.0, loot=0.8, H=4.6)
        col_box(x, 8.0, 3.0, 8.0, 3.0, FT)
        tbox(PA, "rubble", (x + rng.uniform(-1, 1), 4.6 + 0.6, 8.0 + rng.uniform(-2, 2)), (3.5, 1.6, 3.0), rotm(("Y", rng.uniform(0, 90)), ("X", rng.uniform(-15, 15))))


# ---------------- 소품 배치 ----------------
FOOT = []


def blocked(x, z, y):
    for (fy, a, b, c, d) in FOOT:
        if abs(fy - y) < 1 and a - 0.4 < x < b + 0.4 and c - 0.4 < z < d + 0.4:
            return True
    if x < X0 + 1.6 or x > X1 - 1.6 or z < Z0 + 1.6 or z > Z1 - 1.6:
        return True
    if y < 1:
        if P_Z[0] - 0.6 < z < P_Z[1] + 0.6:
            return True
        if STAIR_X[0] - 0.6 < x < STAIR_X[1] + 0.6 and STAIR_Z[0] - 0.6 < z < STAIR_Z[1] + 0.6:
            return True
        if x > FRZ_X - 0.6 and z > P_Z[1]:
            return True if x < FRZ_X + 1.6 else False
        for (x0, x1, y0, y1, z0, z1) in RUBBLE_COLS:
            if x0 - 1 < x < x1 + 1 and z0 - 1 < z < z1 + 1:
                return True
        for cx in (-98.0, -80.5, -63.0):
            if abs(x - cx) < 1.2 and abs(z - 40) < 1.2:
                return True
    else:
        if x > -48.6 or z < P_Z[1] + 0.6:
            return True
        if -81.6 < x < -79.4:
            return True
    return False


def litter_mart(PA, A, rng, x0, x1, z0, z1, n, y=FT):
    k = tries = 0
    while k < n and tries < n * 30:
        tries += 1
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if blocked(x, z, y) or (y < 1 and in_hole(x, z)):
            continue
        k += 1
        r = rng.random()
        if r < 0.55:      # 상자 누움
            w, d, h = rng.uniform(0.5, 0.9), rng.uniform(0.5, 0.9), rng.uniform(0.4, 0.9)
            th = rng.uniform(0, 360)
            if rng.random() < 0.5:
                M = tf(x, z, th, y - 0.02)
                prod(PA, M, (0, 0, h / 2), (w, d, h), rng, front="+x", bottom=True)
            else:
                M = tf(x, z, th, y - 0.02) @ Matrix.Rotation(math.radians(90), 4, 'X')
                prod(PA, M, (0, h / 2, 0), (w, h, d), rng, front="+x", bottom=True)
        elif r < 0.8:
            flat_litter(A, tf(x, z, 0, y), rng, "paper", (rng.uniform(0.6, 1.1), rng.uniform(0.8, 1.3)), 0.03)
        else:     # 캔 굴러다님
            Mt = tf(x, z, rng.uniform(0, 360), y - 0.02) @ Matrix.Rotation(math.radians(90), 4, 'Y')
            A.cyl("steel", Mt, (-0.22, 0, 0), (-0.22, 0, 0.6), 0.22, 8)


def props(PA, PG, PR, A, rng):
    FOOT.clear()
    # ===== 매장 =====
    for i, x in enumerate((-42.0, -28.0, -14.0, 0.0, 14.0, 28.0, 42.0)):
        P_(PG[0 if x < 0 else 1], A, gondola, x, -6.0, 90, L=36.0, loot=0.55 + 0.1 * rng.random(), H=7.0)
    P_(PG[0], A, gondola_fallen, -52.0, -5.0, 90, L=34.0)
    for x in (-48.0, -32.0, -16.0, 0.0, 16.0, 32.0, 48.0):
        P_(PA, A, checkout, x, -43.0, 90, L=10.0)
    P_(PA, A, counter, -102.0, -48.0, 0, L=16.0)
    P_(PA, A, cooler, 111.45, -6.0, 90, L=48.0)
    P_(PA, A, cooler, 80.0, 17.45, 0, L=56.0)
    P_(PA, A, produce_table, 75.0, -20.0, 0)
    P_(PA, A, produce_table, 95.0, -20.0, 0)
    # 카트: 입구 안 줄, 바깥 모음, 흩어진 것
    for k in range(4):
        P_(PA, A, cart, -84.0 + k * 1.1, -54.0 + k * 0.07, 0, y=FT + k * 0.06, collide=(k == 0))   # 겹쳐 꽂힌 카트: 면이 겹치지 않게 조금씩 비킴
    for k in range(5):
        P_(PA, A, cart, 78.0 + k * 1.1, -71.0 + k * 0.07, 0, y=k * 0.06, collide=(k == 0))
    for (x, z, yaw, tip) in ((-10.0, -30.0, 35, 0), (22.0, -52.0, 160, 0), (60.0, -30.0, 80, 90), (-60.0, -50.0, 200, 90), (100.0, -50.0, 20, 0), (-30.0, -80.0, 120, 90)):
        P_(PA, A, cart, x, z, yaw, y=(FT if z > Z0 else 0.0), tip=tip)
    # ===== 창고 =====
    for (x, z, L) in ((-6.0, 28.5, 52.0), (46.0, 28.5, 32.0), (46.0, 39.5, 32.0), (-6.0, 50.5, 52.0), (53.0, 50.5, 18.0)):
        P_(PR, A, rack_, x, z, 0, L=L)
    # 쓰러진 랙: 남쪽 아래 모서리(z 41.5)를 축으로 북쪽으로 41.5° 기울어 첫 줄 랙(z 27..30)에 기댐
    th = 41.5
    # 북쪽 발(z 38.1)이 바닥에 닿고 남쪽 발이 들림 (처음 식은 남쪽 발을 축으로 해서 북쪽 발이 바닥 아래 2.25 로 파고들었음 → 그만큼 평행 이동)
    Mr = tf(-6.0, 41.5 - 0.853, 0, FT + 2.253) @ Matrix.Rotation(math.radians(-th), 4, 'X') @ Matrix.Translation((0, 1.7, 0))
    rack(PR, A, Mr, rng, L=50.0, loot=0.85)
    R = rotm(("X", -th))
    c_loc = Vector((-6.0, FT, 38.1)) + R @ Vector((0, 7.0, 1.7))
    TILTS.append(W(tuple(c_loc)) + (50.0, 14.0, 3.4) + tuple(R[r][q] for r in range(3) for q in range(3)))
    foot(FT, -6.0, 36.0, 50.0, 11.0)
    for _ in range(18):     # 쏟아진 상자
        x, z = rng.uniform(-30, 18), rng.uniform(42.5, 47.5)
        rot = rng.choice((0, 90)); sx_, sy_ = rng.uniform(1.0, 1.8), rng.uniform(0.9, 1.3)
        M = tf(x, z, rng.uniform(0, 360), FT - 0.02) @ Matrix.Translation((0, 0, (sy_ / 2 - 0.5) if rot else 0.0)) @ Matrix.Rotation(math.radians(rot), 4, 'X')
        pbox(PR, "box", M, (0, 0, 0.5 if not rot else 0.0), (sx_, sy_, 1.0), bottom=True)
    # 사무실 아래: 팔레트 더미, 압축기, 지게
    for (x, z) in ((-110.0, 47.0), (-110.0, 53.0), (-104.0, 47.0), (-72.0, 29.0), (-72.0, 33.0)):
        M = tf(x, z, rng.uniform(-4, 4), FT)
        for k in range(rng.randint(1, 4)):
            pallet(PR, M @ Matrix.Translation((0, 0, k * 0.5)), rng)
        load(PR, M @ Matrix.Translation((0, 0, rng.randint(0, 3) * 0.5)), rng, 3.0, 0.3)
        col_box(x, z, 4.0, 3.0, 4.0, FT)
        foot(FT, x, z, 4.4, 3.4)
    P_(PA, A, baler, -60.0, 52.0, 180)
    P_(PA, A, pallet_jack, 10.0, 55.0, 10, collide=False)
    # 냉동실 선반 (벽 따라)
    P_(PA, A, freezer_shelf, 90.0, 57.0, 0, L=44.0)
    P_(PA, A, freezer_shelf, 112.4, 34.0, 90, L=22.0)
    # ===== 2층 사무실 =====
    # 서쪽 방 (점장실 x −114..−81)
    P_(PA, A, desk_, -100.0, 48.0, 90, y=OT)
    P_(PA, A, chair_o, -100.0, 51.5, -90, y=OT)
    P_(PA, A, cabinet_f, -112.6, 30.0, 0, y=OT)
    P_(PA, A, cabinet_f, -112.6, 33.0, 0, y=OT)
    P_(PA, A, safe_, -112.4, 56.0, 0, y=OT)
    P_(PA, A, desk_, -90.0, 27.0, 90, y=OT)
    P_(PA, A, chair_o, -88.0, 30.0, 200, y=OT)
    # 동쪽 방 (직원실 x −80..−48)
    P_(PA, A, lockers_, -66.0, 57.6, 90, y=OT, n=5)
    P_(PA, A, table_, -64.0, 38.0, 0, y=OT)
    P_(PA, A, chair_o, -68.0, 35.0, 90, y=OT)
    P_(PA, A, chair_o, -60.0, 41.5, -90, y=OT)
    P_(PA, A, vending_, -51.0, 26.0, 180, y=OT)
    P_(PA, A, boxes_, -76.0, 26.0, 0, y=OT)
    # ===== 어지름 =====
    litter_mart(PA, A, rng, -50, 60, -30, 16, 70)
    litter_mart(PA, A, rng, -56, 60, -56, -34, 24)
    litter_mart(PA, A, rng, 60, 110, -55, 12, 26)
    litter_mart(PA, A, rng, -112, -52, -56, 18, 26)
    litter_mart(PA, A, rng, -40, 64, 22, 58, 22)
    litter_mart(PA, A, rng, -112, -50, 22, 58, 14, y=OT)


# ---------------- 만들기 ----------------
def build_mart(seed=41):
    global PCOLS, RAMPS, TILTS
    PCOLS = []; RAMPS = []; TILTS = []
    col = bpy.data.collections.get("Mart")
    if col is None:
        col = bpy.data.collections.new("Mart"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rng = random.Random(seed)
    PA = PAcc(); PG = (PAcc(), PAcc()); PR = PAcc()
    A = CAcc(); A.rng = random.Random(seed + 1)
    xs, ys, zs, G = shell_to_acc(PA)
    sign_board(PA, A)
    canopies(PA, A, rng)
    dock_outside(PA, A, rng)
    downpipes(PA, A)
    roof_stuff(PA, A, rng)
    glass_all(PA, rng)
    doors(PA, A, rng)
    dock_shutters(PA, A, rng)
    overhead(PA, A, rng)
    stair_rail(PA, A)
    props(PA, PG, PR, A, rng)
    collapse(PA, A, rng)
    acc_to_pacc(A, PA)
    res = PA.finish(col, prefix="Mart_") + PG[0].finish(col, prefix="MartGW_") + PG[1].finish(col, prefix="MartGE_") + PR.finish(col, prefix="MartR_")
    mart_shell_cols(xs, ys, zs, G)
    tot = sum(t for _, t in res)
    big = [r for r in res if r[1] > 18000]
    return "tris %d | %s | colliders %d ramps %d tilts %d | OVER18k %s" % (tot, ", ".join("%s %d" % r for r in res), len(PCOLS), len(RAMPS), len(TILTS), big)


def mart_shell_cols(xs, ys, zs, G):
    S = np.isin(G, (EXT, SLAB, INT, FRZ))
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
        PCOLS.append((MT_ORIGIN[0] + (x0 + x1) / 2, MT_ORIGIN[1] + (y0 + y1) / 2, MT_ORIGIN[2] + (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0.0))
    # 계단 = 경사 1 (윗면 가운데 선)
    ramp_col(((STAIR_X[0] + STAIR_X[1]) / 2, FT, STAIR_Z[0]), ((STAIR_X[0] + STAIR_X[1]) / 2, OT, STAIR_Z[1]), STAIR_X[1] - STAIR_X[0])
    # 잔해 더미 = 상자 2 (블록아웃과 같음)
    for (x0, x1, y0, y1, z0, z1) in RUBBLE_COLS:
        PCOLS.append((MT_ORIGIN[0] + (x0 + x1) / 2, MT_ORIGIN[1] + (y0 + y1) / 2, MT_ORIGIN[2] + (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0.0))
    # 하역 앞판
    PCOLS.append((MT_ORIGIN[0] + 10.0, MT_ORIGIN[1] + FT / 2, MT_ORIGIN[2] + 66.0, 68.0, FT, 12.0, 0.0))


def mart_overlap(skip=("_IvyLeaves", "_IvyStems", "_Moss")):
    from mathutils.bvhtree import BVHTree
    obs = [o for o in bpy.data.collections["Mart"].objects if o.type == 'MESH' and not o.name.endswith(skip)]
    trees = {}
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        trees[o.name] = BVHTree.FromBMesh(bm); bm.free()
    out = []
    for i in range(len(obs)):
        for j in range(i + 1, len(obs)):
            n = len(trees[obs[i].name].overlap(trees[obs[j].name]))
            if n:
                out.append("%s~%s %d" % (obs[i].name, obs[j].name, n))
    return out


def _cut_ivy_mart(col, prefixes, suffixes=("_IvyLeaves", "_IvyStems", "_Moss")):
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
                    lx, lz, ly = -c.x, c.y, c.z
                    if X0 + 0.4 < lx < X1 - 0.4 and Z0 + 0.4 < lz < Z1 - 0.4 and ly < CH + 0.5:
                        bad.add(f.index)
                    if -24.5 < lx < 44.5 and Z1 - 0.5 < lz < 72.5 and ly < 4.0:      # 하역장 앞 (트럭 자리)
                        bad.add(f.index)
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES')
            bm.to_mesh(ob.data); bm.free()
            cut_.append("%s -%d" % (pre + suf, len(bad)))
    return ", ".join(cut_)


def grow_mart(seed=63):
    """덩굴 (카페 4차와 같은 방식: climb_wide 로 옆으로 퍼짐). 둘레 약 700 → 카페(400)의 약 1.7 배 줄 수, 메시마다 잎 4.6천 이하."""
    col = bpy.data.collections["Mart"]
    for o in [o for o in col.objects if o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    rep = []
    ga = Grower("Mart", col, seed)
    rep.append("A walls %d" % wide_clumps(ga, 34, max_h=(5, 18), cap=4600))
    rep.append("A parapet %d" % wide_clumps(ga, 24, max_h=(3, 10), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4600))
    rep.append("moss %d" % ga.moss_tops(40, (1.0, 3.2), zmin=RT - 0.2))
    rep.append(ga.finish())
    gb = Grower("Mart_B", col, seed + 1)
    rep.append("B low %d" % wide_clumps(gb, 22, (2, 4), 6.0, (6, 16), cap=4400))
    rep.append(gb.finish())
    gc = Grower("Mart_C", col, seed + 2)
    rep.append("C parapet %d" % wide_clumps(gc, 26, (2, 4), 6.0, (4, 14), z_start=(PT - 0.3, PT + 0.2), down=True, cap=4400))
    rep.append(gc.finish())
    rep.append("cut " + _cut_ivy_mart(col, ("Mart", "Mart_B", "Mart_C")))
    # 줄기는 지움 (2026-12-09 사용자: 잎이 잘려 나간 줄기만 벽에 남아 "AI 티 나는 균열" 처럼 보임)
    for o in [o for o in col.objects if o.name.endswith("_IvyStems")]:
        bpy.data.objects.remove(o, do_unlink=True)
    return " || ".join(rep)


def export_mart(path=r"D:\god\exports\Mart.fbx", centers=r"D:\god\exports\Mart_centers.json"):
    import json
    objs = [o for o in bpy.data.collections["Mart"].objects if o.type == 'MESH']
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
    fmt = lambda L: ";".join(",".join("%g" % round(v, 4) for v in c) for c in L)
    open(r"D:\god\exports\Mart_cols.txt", "w").write(fmt(PCOLS))
    open(r"D:\god\exports\Mart_ramps.txt", "w").write(fmt(RAMPS))
    open(r"D:\god\exports\Mart_tilts.txt", "w").write(fmt(TILTS))
    return "%s, %d objects" % (path, len(objs))
