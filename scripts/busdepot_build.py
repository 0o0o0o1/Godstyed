# 버스 차고지 (2026-12-09, docs/zones/Town_이어서할일.md 0-18)
# 실행: 백그라운드 Blender — D:\blender.exe -b --factory-startup --python <러너>, 러너는 이 파일을 exec 한 뒤 build_busdepot() → export_busdepot().
# 원본 = scripts/busdepot_blockout.lua (Studio BusDepot_Blockout, 길 찾기 11/11). 수치는 그 파일 그대로. 좌표 전부 월드.
# 모델 1개 "BD", 원점(월드, 회전 없음) (220, 24.5, −306). 로컬 = 월드 − 원점, Blender = (−lx, lz, ly).
#   exports/BusDepot_centers.json → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 도우미는 steelframe_build.py (→ memorial_build → shopstrip_build) 를 exec 해서 씀: obox·box·prism·cyl·lathe·bar·hbeam·tube·tube_path·
#   hsweep·corrugated·chunk·drum·gshell·cull_hidden·_split·rack·table·counter. 버스는 shopstrip 의 bus() 를 BusXf(점·법선 변환 + 재질 바꿈)로 그대로 씀.
# 재질 키 (텍스처 단계: 맵 SA Clone) — steel·roof·metal·busburnt·busrust·busrust2 = 가로등 철 SA 80247272746742 (UV 7, BurntBus 와 같은 SA) 에 색만,
#   conc = 콘크리트 SA 125301297105006 (UV 9). block(허리벽)·owall(사무동 벽)·oroof·ofloor 는 텍스처 단계에서 맵 것으로.
# 걷는 면 = 블록아웃 윗면: 바닥 24.8 · 지붕 골판 꼭대기 39.5 · 사무동 2층 39.5 · 계단·다리 판 윗면 = 블록아웃 판 윗면.
# 충돌 = Studio 에서 블록아웃 파트 복제 (BusDepot.Collision). 메시는 충돌 없음.
exec(open(r"D:\god\scripts\steelframe_build.py", encoding="utf-8").read())

ORIGIN = (220.0, 24.5, -306.0)
RGB = {"steel": c255(110, 98, 84), "roof": c255(128, 124, 116), "conc": c255(150, 146, 138), "block": c255(168, 160, 144),
       "cap": c255(140, 136, 128), "owall": c255(176, 168, 150), "oroof": c255(90, 90, 92), "ofloor": c255(120, 116, 108),
       "metal": c255(120, 122, 124), "busburnt": c255(70, 60, 54), "busrust": c255(120, 100, 70), "busrust2": c255(96, 112, 96),
       "char": c255(30, 28, 26), "dark": c255(26, 26, 27), "glass": c255(150, 170, 175), "seat": c255(60, 70, 96),
       "rubber": c255(20, 20, 20), "lamp": c255(200, 190, 150), "wood": c255(120, 92, 62), "drum": c255(92, 70, 56),
       "box": c255(150, 125, 90), "paint": c255(200, 200, 196)}
UVSC = {k: (7.0, 7.0) for k in ("steel", "roof", "metal", "busburnt", "busrust", "busrust2", "drum")}
UVSC.update({"conc": (9.0, 9.0), "cap": (9.0, 9.0), "block": (8.0, 8.0), "owall": (12.0, 12.0), "oroof": (16.0, 16.0),
             "ofloor": (12.0, 12.0), "wood": (4.0, 4.0)})

G, FT = 24.5, 24.8                      # 보도 윗면, 바닥판 윗면
XS = list(range(110, 331, 20))
ZN, ZS = -330.0, -282.0
RT, RB, GB = 39.5, 38.0, 36.0
RTP = RT + 0.06                         # 지붕 위에 놓는 것 밑면 (골판 꼭대기와 같은 면 겹침 피함)
CX0, CX1 = 210, 230
SKY = (150, 270, 310)
PB = 25.4                               # 콘크리트 받침 윗면 (= 강판 밑)
WH = G + 7                              # 허리벽 윗면 31.5
OX0, OX1, OZ0, OZ1 = 331.0, 371.0, -330.0, -290.0
F2B, F2, ROF2 = 38.0, 39.5, 51.0
SHEET_C = RT - 0.07 - 0.02              # 골판 가운데 (꼭대기 = 39.5) — d 0.14, t 0.04
PUR_Y0, PUR_Y1 = RB + 0.06, SHEET_C - 0.07 - 0.02 - 0.06   # 도리 (보 위 0.06, 골판 밑 0.06)

# 무너진 지붕판 (블록아웃 RoofSlab 막대): 가운데 선, 윗면·밑면
RA, RBp = V((220, G - 0.3, -338)), V((220, RT - 0.75, ZS - 4))
RK = (RBp.y - RA.y) / (RBp.z - RA.z)    # dy/dz (z 가 늘면 올라감)
RCOS = abs(RBp.z - RA.z) / (RBp - RA).length
def ramp_c(z):
    return RA.y + (z - RA.z) * RK
def ramp_top(z):
    return ramp_c(z) + 0.75 / RCOS
def ramp_under(z):
    return ramp_c(z) - 0.75 / RCOS


# ---------------- 바닥·받침·허리벽·사무동 (칸 격자) ----------------
CONC_, BLOCK_, CAP_, OWALL_, OROOF_, OFLOOR_ = 1, 2, 3, 4, 5, 6


def H_cut(x, z, y0, y1):
    gcut(x - CW, x - CW + CF, y0, y1, z - CW, z + CW)
    gcut(x + CW - CF, x + CW, y0, y1, z - CW, z + CW)
    gcut(x - CW + CF, x + CW - CF, y0, y1, z - CWB, z + CWB)


WIN = []    # (축, 면 좌표, a0, a1, y0, y1, 바깥 방향 부호, 깨짐) — 창 유리·창턱은 grid 다음에


def grid(A, rng):
    global CODE_MAT, MATS, MID, PV, GOPS
    CODE_MAT = {CONC_: ("conc", "conc"), BLOCK_: ("cap", "block"), CAP_: ("cap", "cap"), OWALL_: ("owall", "owall"),
                OROOF_: ("oroof", "owall"), OFLOOR_: ("ofloor", "owall")}
    MATS = sorted({m for v in CODE_MAT.values() for m in v}); MID = {m: i + 1 for i, m in enumerate(MATS)}
    PV = G + 0.01
    GOPS = []
    gadd(CONC_, 108, 331, G, FT, -334, -279)
    gadd(CONC_, OX0, OX1, G, FT, OZ0, OZ1)
    for x in XS:
        for z in (ZN, ZS):
            gadd(CONC_, x - 1.2, x + 1.2, FT, PB, z - 1.2, z + 1.2)
    # 허리벽 (블록 + 갓돌, 갓돌은 양옆 0.1 넘침)
    gadd(BLOCK_, 108, 109, FT, WH, ZN, ZS + 1)
    gadd(CAP_, 107.9, 109.1, WH, WH + 0.3, ZN - 0.1, ZS + 1.6)
    for a, b in ((109, 158), (164, 262), (268, 331)):
        gadd(BLOCK_, a, b, FT, WH, ZS + 0.5, ZS + 1.5)
        gadd(CAP_, a if a > 109 else 109.1, b, WH, WH + 0.3, ZS + 0.4, ZS + 1.6)
    # 허리벽 윗부분 깨진 곳 (갓돌 빠짐 + 블록 몇 단)
    for (a, b, dd) in ((122.0, 125.5, 0.9), (183.0, 185.0, 0.6), (236.5, 241.0, 1.3), (296.0, 298.0, 0.6)):
        gcut(a, b, WH - dd, WH + 0.3, ZS + 0.3, ZS + 1.7)
    gcut(107.8, 109.2, WH - 1.0, WH + 0.3, -318.0, -314.5)
    # 사무동 (벽 1, 2층 바닥 1.5, 지붕 1, 남쪽 난간)
    gadd(OWALL_, OX0, OX1, FT, F2B, OZ0, OZ0 + 1); gadd(OWALL_, OX0, OX1, FT, F2B, OZ1 - 1, OZ1)
    gadd(OWALL_, OX0, OX0 + 1, FT, F2B, OZ0, OZ1); gadd(OWALL_, OX1 - 1, OX1, FT, F2B, OZ0, OZ1)
    gadd(OFLOOR_, OX0, OX1, F2B, F2, OZ0, OZ1)
    gcut(362, OX1 - 1, F2B, F2, -318, -298)                            # 안 계단 구멍
    gadd(OWALL_, OX0, OX1, F2, ROF2, OZ0, OZ0 + 1); gadd(OWALL_, OX0, OX1, F2, ROF2, OZ1 - 1, OZ1)
    gadd(OWALL_, OX0, OX0 + 1, F2, ROF2, OZ0, OZ1); gadd(OWALL_, OX1 - 1, OX1, F2, ROF2, OZ0, OZ1)
    gadd(OROOF_, OX0, OX1, ROF2, ROF2 + 1, OZ0, OZ1)
    gadd(OWALL_, OX0, OX1, ROF2 + 1, ROF2 + 3, OZ1 - 1, OZ1)
    # 문
    gcut(OX0, OX0 + 1, FT, FT + 9, -312, -306)                          # 1층 서 (→ 차고)
    gcut(345, 351, FT, FT + 9, OZ0, OZ0 + 1)                            # 1층 북 (→ 보도)
    gcut(OX0, OX0 + 1, F2, F2 + 9, -312, -306)                          # 2층 서 (→ 지붕)
    gcut(OX1 - 1, OX1, F2, F2 + 9, -328, -322)                          # 2층 동 (→ 바깥 철계단)
    # 창 (메시만 — 충돌 벽은 막힘)
    WIN.clear()
    wins = [("z", OZ0, 334.5, 341.5, FT + 3.4, FT + 7.6, -1), ("z", OZ0, 355.0, 361.0, FT + 3.4, FT + 7.6, -1),
            ("z", OZ1, 336.0, 344.0, FT + 3.4, FT + 7.6, 1), ("z", OZ1, 350.0, 358.0, FT + 3.4, FT + 7.6, 1),
            ("x", OX1, -314.0, -306.0, FT + 3.4, FT + 7.6, 1),
            ("z", OZ0, 336.0, 343.0, F2 + 3.2, F2 + 7.4, -1), ("z", OZ0, 350.0, 357.0, F2 + 3.2, F2 + 7.4, -1),
            ("z", OZ0, 361.0, 367.0, F2 + 3.2, F2 + 7.4, -1),
            ("z", OZ1, 336.0, 344.0, F2 + 3.2, F2 + 7.4, 1), ("z", OZ1, 350.0, 358.0, F2 + 3.2, F2 + 7.4, 1),
            ("x", OX1, -314.0, -300.0, F2 + 3.2, F2 + 7.4, 1), ("x", OX0, -326.0, -318.0, F2 + 3.2, F2 + 7.4, -1),
            ("x", OX0, -302.0, -294.0, F2 + 3.2, F2 + 7.4, -1)]
    for (ax, c, a0, a1, y0, y1, sg) in wins:
        if ax == "z":
            z0, z1 = (c, c + 1) if sg < 0 else (c - 1, c)
            gcut(a0, a1, y0, y1, z0, z1)
        else:
            x0, x1 = (c, c + 1) if sg < 0 else (c - 1, c)
            gcut(x0, x1, y0, y1, a0, a1)
        WIN.append((ax, c, a0, a1, y0, y1, sg, rng.random() < 0.6))
    # 기둥: 강판 자리 + H 자리를 벽·갓돌에서 뺌
    for x in XS:
        for z in (ZN, ZS):
            gcut(x - 0.8, x + 0.8, PB, PB + 0.1, z - 0.8, z + 0.8)
            H_cut(x, z, PB + 0.1, WH + 0.3)
    gshell(A)


def windows(A, rng):
    for (ax, c, a0, a1, y0, y1, sg, broken) in WIN:
        mid = c - sg * 0.5                                                 # 벽 두께 가운데
        if ax == "z":
            box(A, "conc", a0 - 0.25, a1 + 0.25, y0 - 0.25, y0, c, c + sg * 0.3)      # 창턱 (바깥)
            if broken:
                x = a0 + 0.1
                while x < a1 - 0.9:
                    w = rng.uniform(0.6, 1.3)
                    if x + w > a1 - 0.1:
                        break
                    tip = rng.uniform(x + 0.1, x + w - 0.1)
                    prism(A, "glass", [(x, y0), (x + w, y0), (tip, y0 + rng.uniform(0.4, 1.6))], lambda p, q, t: (p, q, t), mid - 0.04, mid + 0.04, (0, 0, 1))
                    x += w + rng.uniform(0.3, 1.0)
            else:
                box(A, "glass", a0 + 0.02, a1 - 0.02, y0 + 0.02, y1 - 0.02, mid - 0.04, mid + 0.04)
        else:
            box(A, "conc", c, c + sg * 0.3, y0 - 0.25, y0, a0 - 0.25, a1 + 0.25)
            if broken:
                z = a0 + 0.1
                while z < a1 - 0.9:
                    w = rng.uniform(0.6, 1.3)
                    if z + w > a1 - 0.1:
                        break
                    tip = rng.uniform(z + 0.1, z + w - 0.1)
                    prism(A, "glass", [(z, y0), (z + w, y0), (tip, y0 + rng.uniform(0.4, 1.6))], lambda p, q, t: (t, q, p), mid - 0.04, mid + 0.04, (1, 0, 0))
                    z += w + rng.uniform(0.3, 1.0)
            else:
                box(A, "glass", mid - 0.04, mid + 0.04, y0 + 0.02, y1 - 0.02, a0 + 0.02, a1 - 0.02)


# ---------------- 기둥·트러스 큰 보·테두리 보·도리 ----------------
STUB = {(CX0, ZN): (30.5, 30.9, 30.2), (CX1, ZN): (28.0, 28.6, 27.7)}


def columns_bd(A, rng):
    for x in XS:
        for z in (ZN, ZS):
            box(A, "steel", x - 0.8, x + 0.8, PB, PB + 0.1, z - 0.8, z + 0.8)               # 밑 강판
            for sx in (-0.7, 0.7):
                for sz in (-0.7, 0.7):
                    if z == ZS and sz > 0:                                   # 남쪽 허리벽 속 볼트는 뺌
                        continue
                    tube(A, "steel", (x + sx, PB + 0.1, z + sz), (x + sx, PB + 0.22, z + sz), 0.06, seg=6, caps=(False, True))
            column(A, rng, x, z, PB + 0.1, STUB.get((x, z), GB))


def truss_girder(A, rng, a, b, depth=2.0, hw=0.62, ch=0.3, panel=4.1, drop=0.0):
    """a→b 사이 트러스 보 (판 = a-b 와 y 가 있는 세로 평면). 위·아래 현 + 끝 기둥 + 세로재 + 사재. drop = 빠진 부재 확률."""
    a, b = V(a), V(b); d = (b - a); L = d.length; d.normalize()
    X = V((1, 0, 0)) if abs(d.x) < 0.5 else V((0, 0, 1))
    u = X.cross(d).normalized()
    if u.y < 0:
        u = -u
    hd = depth / 2
    for s in (1, -1):                                                      # 현
        obox(A, "steel", (a + b) / 2 + u * s * (hd - ch / 2), X, u, d, hw, ch / 2, L / 2)
    for t in (0.0, L):                                                     # 끝 기둥 (현 사이)
        c = a + d * (t + (0.15 if t == 0 else -0.15))
        obox(A, "steel", c, X, u, d, hw * 0.9, hd - ch - 0.01, 0.15)
    n = max(2, int(round((L - 0.3) / panel)))
    nodes = [0.3 + (L - 0.6) * k / n for k in range(n + 1)]
    inner = hd - ch
    def member(p, q, w=0.24, hx=0.14):
        e = q - p; ln = e.length; e.normalize()
        qv = X.cross(e).normalized()
        cu = abs(e.dot(u))
        pull = ((w / 2) * abs(qv.dot(u)) + 0.02) / max(cu, 0.2)
        p2, q2 = p + e * pull, q - e * pull
        if (q2 - p2).dot(e) > 0.2:
            obox(A, "steel", (p2 + q2) / 2, X, qv, e, hx, w / 2, (q2 - p2).length / 2)
    for k, t in enumerate(nodes):
        if 0 < k < n and rng.random() >= drop:
            member(a + d * t - u * inner, a + d * t + u * inner)
        if k < n and rng.random() >= drop:
            t0, t1 = t + 0.25, nodes[k + 1] - 0.25
            if k % 2 == 0:
                member(a + d * t0 - u * inner, a + d * t1 + u * inner)
            else:
                member(a + d * t0 + u * inner, a + d * t1 - u * inner)


def fallen_end(x, z_lo_check=-330.65):
    """무너진 칸 큰 보 북쪽 끝 y: 끊긴 기둥 꼭대기(최고점) + 0.06 위에 밑현이 얹히게."""
    top = max(STUB[(x, ZN)]) + 0.06
    a = V((x, 36.0, ZS - 4.6)); zb = ZN - 1.6
    yb = 31.0
    for _ in range(6):
        d = V((x, yb, zb)) - a; L = d.length
        cosp = abs(d.z) / L
        t = (z_lo_check - a.z) / (zb - a.z)
        yc = a.y + t * (yb - a.y)
        bottom = yc - 1.0 / cosp
        yb += (top - bottom) / max(t, 0.1)
    return a, V((x, yb, zb))


def girders(A, rng):
    for x in XS:
        if x in (CX0, CX1):
            a, b = fallen_end(x)
            truss_girder(A, rng, a, b, drop=0.3)
        else:
            truss_girder(A, rng, (x, GB + 1.0, ZS + 0.6), (x, GB + 1.0, ZN - 0.6))
    for i in range(len(XS) - 1):                                          # 테두리 H 보 (큰 보 현 옆, 0.02 띄움)
        xa, xb = XS[i], XS[i + 1]
        for z in (ZN, ZS):
            if z == ZN and xa == CX0:
                continue
            hbeam(A, "steel", (xa + 0.64, (GB + 0.5 + RB) / 2, z), (xb - 0.64, (GB + 0.5 + RB) / 2, z), RB - GB - 0.5, 0.8)


PZ = [ZN] + [ZN + 4 * k for k in range(1, 12)] + [ZS]       # −330, −326, … , −286, −282


def purlin(A, x0, x1, z):
    """ㄷ 도리 (웨브 세로, 날개는 남쪽)."""
    box(A, "steel", x0, x1, PUR_Y0, PUR_Y1, z - 0.2, z - 0.12)
    box(A, "steel", x0, x1, PUR_Y0, PUR_Y0 + 0.08, z - 0.12, z + 0.2)
    box(A, "steel", x0, x1, PUR_Y1 - 0.08, PUR_Y1, z - 0.12, z + 0.2)


def purlins(A):
    for z in PZ:
        if z >= -286.0:
            purlin(A, 109.38, 330.62, z)
        else:
            purlin(A, 109.38, CX0 - 0.0, z)
            purlin(A, CX1 + 0.0, 330.62, z)


# ---------------- 골판 지붕 · 채광창 · 턱 · 찢긴 판 ----------------
def sheet(A, x0, x1, z0, z1, mat="roof"):
    corrugated(A, mat, (0, SHEET_C, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), x0, x1, z0, z1, P=1.0, d=0.14, t=0.04, phase=0.0)


def roof(A, rng):
    holes = [(xa + 8, xa + 12) for xa in SKY]                              # 채광창 x 구멍
    def runs(lo, hi, cuts):
        out, a = [], lo
        for (c0, c1) in sorted(cuts):
            if c1 <= lo or c0 >= hi:
                continue
            if c0 > a:
                out.append((a, c0))
            a = max(a, c1)
        if a < hi:
            out.append((a, hi))
        return out
    col = [(CX0, CX1)]
    for (a, b) in runs(110, 331, col):
        sheet(A, a, b, ZN - 1, -314)                                       # 북 띠
        sheet(A, a, b, -298, -286)                                         # 남 띠 1
    for (a, b) in runs(110, 331, col + holes):
        sheet(A, a, b, -314, -298)                                         # 가운데 띠 (채광창 구멍)
    sheet(A, 110, 331, -286, ZS + 1)                                       # 남 띠 2 (무너진 칸도 남음 → 다리 길)
    for xa in SKY:                                                         # 채광창 테두리
        box(A, "steel", xa + 7.5, xa + 12.5, RTP, RTP + 1, -314.5, -314)
        box(A, "steel", xa + 7.5, xa + 12.5, RTP, RTP + 1, -298, -297.5)
        box(A, "steel", xa + 7.5, xa + 8, RTP, RTP + 1, -314, -298)
        box(A, "steel", xa + 12, xa + 12.5, RTP, RTP + 1, -314, -298)
    # 지붕 끝 턱 (ㄱ 앵글 느낌: 세운 판)
    box(A, "steel", 110, 110.6, RTP, RTP + 1.5, ZN - 1, ZS + 1)
    box(A, "steel", 110.6, CX0, RTP, RTP + 1.5, ZN - 1, ZN - 0.4)
    box(A, "steel", CX1, 331, RTP, RTP + 1.5, ZN - 1, ZN - 0.4)
    box(A, "steel", 110.6, 268, RTP, RTP + 1.5, ZS + 0.4, ZS + 1)
    box(A, "steel", 280, 331, RTP, RTP + 1.5, ZS + 0.4, ZS + 1)
    # 무너진 칸 가장자리에 매달린 찢긴 판 (서 x 210 → 동쪽으로, 동 x 230 → 서쪽으로)
    for (hx, sg, z0, z1, L) in ((CX0 + 0.15, 1, -329.0, -322.5, 2.6), (CX0 + 0.15, 1, -321.0, -317.0, 1.8),
                                (CX1 - 0.15, -1, -328.0, -323.0, 2.2), (CX1 - 0.15, -1, -320.5, -316.0, 2.9)):
        ang = math.radians(rng.uniform(14, 26))
        W = V((sg * math.sin(ang), -math.cos(ang), 0)); N = V((sg * math.cos(ang), math.sin(ang), 0))
        corrugated(A, "roof", (hx, SHEET_C - 0.15, 0), (0, 0, 1), N, W, z0, z1, 0.0, L, P=1.0, d=0.14, t=0.04)


# ---------------- 무너진 지붕판 (경사로) · 잔해 ----------------
def collapse_bd(A, rng):
    # 골판 4 조각 (가운데 선을 따라 조금씩 꺾임, 조각 사이 0.12 틈), 마지막 조각은 땅으로 꺾여 내려감
    zs = [-286.3, -298.5, -311.0, -322.5, -333.0]
    offs = [0.0, -0.08, 0.06, -0.05, 0.0]
    segs = []
    for i in range(4):
        za, zb = zs[i], zs[i + 1]
        pa = V((220, ramp_top(za) + offs[i], za)); pb = V((220, ramp_top(zb) + offs[i + 1], zb))
        segs.append((pa, pb))
    segs.append((V((220, ramp_top(-333.0), -333.0)), V((220, FT + 0.18, -336.4))))
    for i, (pa, pb) in enumerate(segs):
        W = (pb - pa); L = W.length; W.normalize()
        N = W.cross(V((1, 0, 0))).normalized()
        if N.y < 0:
            N = -N
        g0 = 0.06 if i > 0 else 0.0; g1 = 0.06 if i < len(segs) - 1 else 0.0
        O = V((0.0, pa.y, pa.z)) - N * (0.07 + 0.02)
        x0 = 210.7 + rng.uniform(0.0, 0.3); x1 = 229.3 - rng.uniform(0.0, 0.3)
        corrugated(A, "roof", O, (1, 0, 0), N, W, x0, x1, g0, L - g1, P=1.0, d=0.14, t=0.04, phase=0.0)
        if i < 4:                                                          # 같이 떨어진 도리 (판 밑, 판과 같이 기움)
            for f in (0.3, 0.75):
                c = pa + W * (L * f) - N * (0.24 + 0.5)
                obox(A, "steel", c, (1, 0, 0), N, W, 8.9, 0.5, 0.16)
    # 잔해 (경사로 옆 · 무너진 칸 밖)
    for (cx, cz, s) in ((206.0, -332.0, 1.0), (204.0, -327.5, 0.7), (234.5, -332.5, 1.1), (236.5, -328.0, 0.6)):
        h = 0.5 * s
        chunk(A, "conc", rng, (cx, FT + h, cz), (1, 0, 0), (0, 1, 0), (0, 0, 1), 1.6 * s, h, 1.3 * s)
    # 휜 도리 한 가닥 (북쪽 끝, 땅에 걸침)
    hsweep(A, "steel", [V((200.5, FT + 0.2, -332.6)), V((198.0, FT + 0.45, -331.6)), V((195.0, FT + 0.2, -332.9))],
           [V((0, 0, 1))] * 3, 0.36, 0.3)


# ---------------- 버스 (shopstrip bus() 를 점 변환해 그대로) ----------------
class BusXf:
    """bus() 가 버스 로컬로 그리는 면을 월드로: 로컬 앞 −x → 북(−z), 로컬 −z(문) → 동(+x). 그다음 Y 회전 yaw(Roblox 각도), 이동, 눌림."""
    def __init__(self, A, cx, y0, cz, yaw, matmap, crush=None):
        self.A, self.cx, self.y0, self.cz, self.mm, self.crush = A, cx, y0, cz, matmap, crush
        r = math.radians(yaw); self.c, self.s = math.cos(r), math.sin(r)

    def _rot(self, v):
        x, y, z = -v[2], v[1], v[0]
        return V((x * self.c + z * self.s, y, -x * self.s + z * self.c))

    def _pt(self, p):
        q = self._rot(p) + V((self.cx, self.y0, self.cz))
        if self.crush:
            q.y = self.y0 + (q.y - self.y0) * self.crush(q.z)
        return q

    def face(self, mat, pts, nrm=None, uv=None):
        m = self.mm.get(mat, mat)
        if m is None:
            return
        W = [self._pt(p) for p in pts]
        n = None
        if nrm is not None:
            n = self._rot(nrm)
            if self.crush:                                                 # J^-T n (y 만 z 에 따라 눌림)
                zc = sum(w.z for w in W) / len(W); yc = sum(w.y for w in W) / len(W) - self.y0
                s = self.crush(zc); ds = (self.crush(zc + 0.05) - self.crush(zc - 0.05)) / 0.1
                ys = yc / max(s, 1e-3)
                J = Matrix(((1, 0, 0), (0, s, ys * ds), (0, 0, 1)))
                n = J.inverted().transposed() @ n
        self.A.face(m, [tuple(w) for w in W], tuple(n) if n is not None else None, uv)


CZ_N, CZ_R = -324.95, -287.7          # 깔린 버스 코·꽁무니 z
CS_N = (ramp_under(CZ_N) - 0.08 - FT) / 11.12
def crush_fn(z):
    """z 에 대해 1차 (꺾임 없음 → 큰 면과 작은 면의 모서리가 같이 움직여 겹침이 안 생김). 지붕판 밑면 − 0.08 아래 (두 끝에서 확인 = 전 구간)."""
    t = min(1.0, max(0.0, (z - CZ_N) / (CZ_R - CZ_N)))
    return CS_N + (1.0 - CS_N) * t


BUSES = [  # 이름, cx, cz, yaw, 재질 바꿈, 바퀴 빠짐(림으로 내려앉음), 눌림
    ("140", 140.0, -309.5, 0.0, "burnt", True, False),
    ("180", 180.0, -310.0, 2.0, "rust", False, False),
    ("280", 280.0, -309.0, -1.0, "rust2", False, False),
    ("300", 300.0, -323.0, 6.0, "burnt", False, False),
    ("crushed", 220.0, -306.0, 0.0, "rust", False, True),
]


def buses(A, rng):
    mode = LEDGER.mode; LEDGER.mode = "off"                                # 장부 고리는 버스 로컬 좌표를 받으므로 끔
    for (nm, cx, cz, yaw, kind, rims, crushed) in BUSES:
        if kind == "burnt":
            mm = {"bus": "busburnt", "bus2": "busburnt", "paint": "char", "seat": "char", "glass": None, "lamp": "char"}
        else:
            body = "busrust" if kind == "rust" else "busrust2"
            mm = {"bus": body, "bus2": body, "paint": "paint", "seat": "seat"}
            if crushed:
                mm["glass"] = None
        if rims:
            mm["rubber"] = None
        y0 = FT - (0.8 if rims else 0.0)
        X = BusXf(A, cx, y0, cz, yaw, mm, crush_fn if crushed else None)
        bus(X, random.Random(rng.randint(0, 10 ** 6)))
    LEDGER.mode = mode


# ---------------- 정비 구역 소품 ----------------
def bench(A, rng, x0, x1, z0, z1):
    yt = FT + 3.0
    box(A, "wood", x0, x1, yt - 0.15, yt, z0, z1)
    for x in (x0 + 0.2, x1 - 0.35):
        for z in (z0 + 0.2, z1 - 0.35):
            box(A, "steel", x, x + 0.15, FT, yt - 0.15, z, z + 0.15)
    box(A, "wood", x0 + 0.35, x1 - 0.35, FT + 0.6, FT + 0.7, z0 + 0.35, z1 - 0.35)  # 아래 선반 (다리 사이)
    for k in range(rng.randint(2, 4)):                                       # 위 공구 상자·부품
        w = rng.uniform(0.8, 1.6); x = x0 + 0.5 + k * (x1 - x0 - 1.0) / 4 + rng.uniform(0, 0.4)
        box(A, rng.choice(("metal", "box", "dark")), x, x + w, yt, yt + rng.uniform(0.3, 0.8), z0 + 0.4, z0 + 0.4 + rng.uniform(0.6, 1.6))


def shop(A, rng):
    bench(A, rng, 112, 128, -286, -283)
    bench(A, rng, 192, 206, -286, -283)
    bench(A, rng, 238, 252, -286, -283)
    # 사물함 4칸 (x 112..115, z −310..−298), 문은 동쪽, 하나 열림
    box(A, {"*": "metal", "+x": None}, 112, 115, FT, FT + 7.3, -310, -298)
    for k in range(4):
        z0, z1 = -310 + k * 3 + 0.05, -310 + (k + 1) * 3 - 0.05
        if k == 2:
            box(A, "dark", 114.6, 115.0, FT + 0.05, FT + 7.25, z0, z1)      # 열린 칸 속
            r = math.radians(60); w = z1 - z0
            dv = V((math.sin(r), 0, math.cos(r))); nv = V((math.cos(r), 0, -math.sin(r)))
            obox(A, "metal", V((115.1, FT + 3.65, z0)) + dv * (w / 2) + nv * 0.03, dv, (0, 1, 0), nv, w / 2, 3.6, 0.02)
        else:
            box(A, "metal", 115.0, 115.04, FT + 0.05, FT + 7.25, z0, z1)
            box(A, "dark", 115.06, 115.13, FT + 5.6, FT + 6.4, z0 + 0.6, z1 - 0.6)  # 통풍구
    box(A, "metal", 115.0, 115.04, FT, FT + 7.3, -310.0, -309.95)
    # 타이어 더미
    for (cx, cz, n) in ((116.0, -323.0, 4), (122.0, -325.0, 3)):
        for k in range(n):
            cyl(A, "rubber", (cx + rng.uniform(-0.15, 0.15), FT + k * 0.92, cz + rng.uniform(-0.15, 0.15)), "y", 1.55, 0.9, seg=16)
    # 드럼통
    for (x, z) in ((313.2, -286.6), (315.0, -285.0), (316.8, -286.8)):
        drum(A, x, FT, z)
    # 리프트 기둥 2 + 팔
    for (x0, z0, sg) in ((245, -318, 1), (253, -302, -1)):
        box(A, "steel", x0, x0 + 2, FT, FT + 7.3, z0, z0 + 2)
        box(A, "steel", x0 + 0.6, x0 + 1.4, FT + 2.2, FT + 2.6, z0 + 2 if sg > 0 else z0 - 4.0, z0 + 6.0 if sg > 0 else z0)
    # 경사로 옆 타이어 하나 굴러감
    cyl(A, "rubber", (160.0, FT, -296.0), "y", 1.55, 0.9, seg=16)


# ---------------- 사무동 안 계단 · 소품 ----------------
def office_in(A, rng):
    # 안 계단 (1층 남 z −296 → 2층 북 z −318): 블록아웃 경사판 윗면에 맞춘 디딤판 + 옆판
    a, b = V((366, FT - 0.5, -296)), V((366, F2 - 0.5, -318.5))
    k = (b.y - a.y) / (b.z - a.z); cs = abs(b.z - a.z) / (b - a).length
    top = lambda z: a.y + (z - a.z) * k + 0.5 / cs
    n = 22; z0s = -296.0; run = 22.0 / n
    for i in range(n):
        zf = z0s - i * run; zb = zf - run
        yt = top(zb)
        yb = FT if i == 0 else top(zf)
        box(A, "wood", 362.5, 369.5, yb, yt, zb, zf)
    for x in (362.25, 369.75):                                             # 옆판 (디딤판과 0.1 띄움)
        bar(A, "wood", V((x, top(-297.6) - 0.5, -297.6)), V((x, top(-317.4) - 0.5, -317.4)), 0.3, 0.9)
    # 난간 (서쪽 옆판 위, 기둥 + 손잡이 관)
    tops = []
    for z in (-298.5, -304.0, -310.0, -315.5):
        yt = top(z) + 0.06
        tube(A, "metal", (362.25, yt, z), (362.25, yt + 3.2 - 0.065, z), 0.06, seg=6)
        tops.append(V((362.25, yt + 3.2, z)))
    tube_path(A, "metal", tops, 0.06, seg=6)
    # 1층: 접수대 · 열쇠판 · 의자
    counter(A, 336, 350, FT, FT + 3.5, -318, -315)
    box(A, "wood", 332, 332.2, FT + 3, FT + 8, -300, -292)
    for k in range(10):
        if rng.random() < 0.6:
            z = -299.5 + k * 0.75
            box(A, "metal", 332.2, 332.45, FT + 6.4 - (k % 2) * 1.6, FT + 6.5 - (k % 2) * 1.6, z, z + 0.08)
            box(A, "dark", 332.25, 332.4, FT + 5.6 - (k % 2) * 1.6, FT + 6.35 - (k % 2) * 1.6, z - 0.08, z + 0.16)
    # 2층: 책상 2, 선반, 쓰러진 의자
    table(A, 338, 346, F2, F2 + 3, -302, -296)
    table(A, 348, 356, F2, F2 + 3, -320, -314)
    rack(A, rng, 332, 335, F2, F2 + 7, -326, -316, levels=4, fill=0.5, mat="box")


# ---------------- 바깥 철계단 ----------------
def out_stair(A, rng):
    x0, x1 = OX1, OX1 + 7
    box(A, "steel", x0 + 0.02, x1, F2 - 0.15, F2, -331, -319)               # 발판 (격자판)
    for (a, b, c, d) in ((x0 + 0.02, x1, -331, -330.8), (x0 + 0.02, x1, -319.2, -319), (x1 - 0.2, x1, -330.8, -319.2)):
        box(A, "steel", a, b, F2 - 0.9, F2 - 0.15, c, d)                    # 테두리 ㄷ 보
    for z in (-330.5, -319.5):                                             # 받침 기둥
        box(A, "steel", x1 - 1.0, x1 - 0.3, G, F2 - 0.92, z - 0.35, z + 0.35)
    # 계단: 블록아웃 판 윗면 = 가운데 선 + 0.5/cos
    a, b = V((x0 + 3.5, G - 0.5, -284)), V((x0 + 3.5, F2 - 0.5, -319))
    k = (b.y - a.y) / (b.z - a.z); cs = abs(b.z - a.z) / (b - a).length
    top = lambda z: a.y + (z - a.z) * k + 0.5 / cs
    # 옆판 2 (ㄷ 보, 경사)
    zs0 = -285.6; zs1 = -318.9
    for x in (x0 + 0.4, x1 - 0.4):
        pa = V((x, top(zs0) - 0.6, zs0)); pb = V((x, top(zs1) - 0.6, zs1))
        bar(A, "steel", pa, pb, 0.2, 0.9)
    # 디딤판
    n = 20; za = -286.0; run = (319.0 - 286.0) / n
    for i in range(n):
        zf = za - i * run; zb = zf - run * 0.92
        yt = top(zb)
        if yt > F2 - 0.16:
            break
        box(A, "steel", x0 + 0.55, x1 - 0.55, yt - 0.12, yt, zb, zf)
    # 손잡이 (동쪽) + 발판 난간
    pts = [V((x1 - 0.4, top(z) + 3.0, z)) for z in (-286.5, -302.0, -318.8)]
    for p in pts:
        tube(A, "steel", (p.x, p.y - 3.09, p.z), (p.x, p.y - 0.065, p.z), 0.06, seg=6)
    tube_path(A, "steel", pts + [V((x1 - 0.4, F2 + 3.5, -319.4))], 0.06, seg=6)
    for z in (-330.6, -325.0, -319.6):
        tube(A, "steel", (x1 - 0.1, F2, z), (x1 - 0.1, F2 + 3.5 - 0.065, z), 0.06, seg=6)
    tube(A, "steel", (x1 - 0.1, F2 + 3.5, -330.6), (x1 - 0.1, F2 + 3.5, -319.6), 0.06, seg=6)


# ---------------- 무너진 다리 ----------------
def bridge(A, rng):
    BX = 274.0
    def tline(p, q, th):
        d = q - p; n = V((1, 0, 0)).cross(d).normalized()
        if n.y < 0:
            n = -n
        return p + n * (th / 2), q + n * (th / 2), n
    A0, A1 = V((BX, RT - 0.5, ZS + 1)), V((BX - 0.8, 37.4, -273))
    B0, B1 = V((BX - 0.8, 37.4, -273)), V((BX, 38.2, -266.2))
    ta0, ta1, na = tline(A0, A1, 1.0); tb0, tb1, nb = tline(B0, B1, 1.0)
    # 철판 (윗면 = 블록아웃 판 윗면), 두 장 — 꺾인 곳 0.1 틈
    for (p, q, n, g0, g1) in ((ta0, ta1, na, 0.0, 0.15), (tb0, tb1, nb, 0.15, 0.0)):
        d = (q - p); L = d.length; d.normalize()
        c = p + d * ((g0 + L - g1) / 2) - n * 0.1
        obox(A, "steel", c, V((1, 0, 0)), n, d, 3.9, 0.1, (L - g0 - g1) / 2)
        for sx in (-3.4, 3.4):                                             # 밑 ㄷ 보
            c2 = p + d * ((g0 + L - g1) / 2) - n * (0.26 + 0.35) + V((sx, 0, 0))
            obox(A, "steel", c2, V((1, 0, 0)), n, d, 0.2, 0.35, (L - g0 - g1) / 2 - 0.3)
    # 잔해 경사 (PG 옥상 쪽): 콘크리트 판 2 + 덩어리
    for (p, q, w) in (((BX - 1.5, 37.95, -265.6), (BX - 1.0, 36.75, -261.0), 3.0), ((BX + 1.8, 37.85, -265.4), (BX + 2.0, 36.7, -260.4), 2.6)):
        p, q = V(p), V(q); d = q - p; L = d.length; d.normalize()
        n = V((1, 0, 0)).cross(d).normalized()
        if n.y < 0:
            n = -n
        obox(A, "conc", (p + q) / 2 - n * 0.35, V((1, 0, 0)), n, d, w / 2, 0.35, L / 2)
    # 난간 (동쪽, 처진 판을 따라 하나는 휨)
    rp = [V((BX + 3.85, 38.0 + 0.0, -281.0 + 0.4)), V((BX + 3.85, 38.0 - 0.1, -276.5))]
    for p in rp:
        yb = ta0.y + (ta1.y - ta0.y) * ((p.z - ta0.z) / (ta1.z - ta0.z)) - 0.0
        tube(A, "steel", (p.x, yb, p.z), (p.x, yb + 3.0 - 0.075, p.z), 0.07, seg=6)
    y1 = ta0.y + 3.0; y2 = ta0.y + (ta1.y - ta0.y) * ((-276.5 - ta0.z) / (ta1.z - ta0.z)) + 3.0
    tube_path(A, "steel", [V((BX + 3.85, y1, -280.6)), V((BX + 3.85, y2, -276.5)), V((BX + 4.6, y2 - 1.2, -275.2))], 0.07, seg=6)
    # 비계 받침 (테라스 땅 → 판 밑) + 가새 + 받침판
    for x in (BX - 3.0, BX + 3.0):
        zb = -274.0
        yt = ta0.y + (ta1.y - ta0.y) * ((zb - ta0.z) / (ta1.z - ta0.z)) - 1.1
        box(A, "steel", x - 0.4, x + 0.4, G, G + 0.08, zb - 0.4, zb + 0.4)
        tube(A, "steel", (x, G + 0.08, zb), (x, yt - 0.1, zb), 0.15, seg=8)
        box(A, "steel", x - 0.45, x + 0.45, yt - 0.1, yt, zb - 0.45, zb + 0.45)
    pa = V((BX - 3.0 + 0.18, G + 1.0, -274.0 + 0.3)); pb = V((BX + 3.0 - 0.18, 35.5, -274.0 + 0.3))
    tube(A, "steel", pa, pb, 0.1, seg=6)


# ---------------- 지붕 엄폐물 ----------------
def roof_props(A, rng):
    for (x0, x1, h, z0, z1) in ((124, 132, 4.0, -322, -316), (186, 192, 3.5, -300, -290), (316, 322, 3.5, -296, -288)):
        box(A, "metal", x0 + 0.2, x1 - 0.2, RTP, RTP + 0.4, z0 + 0.2, z1 - 0.2)          # 받침
        box(A, "metal", x0, x1, RTP + 0.4, RTP + h, z0, z1)
        for k in range(6):                                                 # 루버 (북쪽 면)
            y = RTP + 0.9 + k * (h - 1.4) / 6
            box(A, "dark", x0 + 0.4, x1 - 0.4, y, y + 0.12, z0 - 0.1, z0)
        cyl(A, "metal", ((x0 + x1) / 2, RTP + h, (z0 + z1) / 2), "y", min(x1 - x0, z1 - z0) * 0.3, 0.6, seg=12)
    # 물탱크 + 받침 틀
    for (a, b, c, d) in ((295, 305, -323, -322.4), (295, 305, -313.6, -313), (295, 295.6, -322.4, -313.6), (304.4, 305, -322.4, -313.6)):
        box(A, "steel", a, b, RTP, RTP + 1, c, d)
    box(A, "steel", 295.6, 304.4, RTP + 0.8, RTP + 1.0, -318.2, -317.8)
    lathe(A, [(0.0, 0.0, "metal"), (3.9, 0.0, "metal"), (3.9, 5.6, "metal"), (3.4, 6.4, "metal"), (0.6, 6.8, "metal"), (0.0, 6.8, None)],
          Matrix.Identity(3), (300.0, RTP + 1.06, -318.0), 16)
    # 판넬 더미 (골판 5 장 + 나무 받침)
    for z in (-325.5, -320.8):
        box(A, "wood", 246.3, 255.7, RTP, RTP + 0.3, z, z + 0.3)
    for k in range(5):
        y = RTP + 0.37 + k * 0.28
        dx = rng.uniform(-0.2, 0.2)
        corrugated(A, "roof", (0, y + 0.09, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), 246.2 + dx, 255.8 + dx, -325.9, -320.1, P=1.0, d=0.14, t=0.04)


# ---------------- 만들기 ----------------
def build_busdepot(seed=18):
    col = _col("BusDepot")
    A = Acc("BD", ORIGIN); rng = random.Random(seed)
    grid(A, rng)
    windows(A, rng)
    columns_bd(A, rng)
    girders(A, rng)
    purlins(A)
    roof(A, rng)
    collapse_bd(A, rng)
    buses(A, rng)
    shop(A, rng)
    office_in(A, rng)
    out_stair(A, rng)
    bridge(A, rng)
    roof_props(A, rng)
    cb = cull_hidden(A) if CULL else 0
    if SPLIT:
        _split(A)
    rep = A.finish(col)
    tot = sum(t for _, t in rep)
    return "tris %d, max %d, culled %d | %s" % (tot, max(t for _, t in rep), cb, ", ".join("%s %d" % r for r in rep))


def export_busdepot():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["BusDepot"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "BusDepot.fbx"), use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(centers, open(os.path.join(OUT, "BusDepot_centers.json"), "w"), indent=1)
    return "fbx %d objects" % len(obs)
