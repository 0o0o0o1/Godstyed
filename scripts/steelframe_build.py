# 공사 중 철골 건물 + 쓰러진 타워 크레인 (2026-12-09, docs/zones/Town_이어서할일.md 0-17)
# 실행: 백그라운드 Blender — D:\blender.exe -b --factory-startup --python <러너>, 러너는 이 파일을 exec 한 뒤 build_steelframe() → export_steelframe().
# 원본 = scripts/steelframe_blockout.lua (Studio SteelFrame_Blockout 420 파트, 길 찾기 9/9). 수치는 그 파일 그대로 옮김.
#   땅 높이에 따라 정해진 파트(크레인·울타리·기둥 밑·비계 기둥 밑)는 Studio 에서 뽑은 scripts/data/steelframe_blockout_dump.txt 를 읽음.
# 모델 2개, 원점(월드, 회전 없음):  SFB (74, 0.5, −207) 건물·비계·울타리·마당   SFC (34, 17, −262) 쓰러진 크레인
#   로컬 = 월드 − 원점, Blender = (−lx, lz, ly). exports/SteelFrame_centers.json → MeshPart CFrame = 원점CF * CFrame.new(가운데).
# 도우미(Acc·obox·box·prism·cull_hidden·_col·lathe·rot_to·gadd/gcut/gshell)는 shopstrip_build.py·memorial_build.py 를 exec 해서 씀.
# 재질 키 (텍스처 단계: 맵 SA Clone) — steel/crane/cab/rebar/pipe/deck/fence/office = 가로등 철 SA 80247272746742 (UV 7) 에 색만,
#   conc = PG·병원 콘크리트 SA 125301297105006 (UV 9). 새 녹슨 PBR 금지 (컨테이너 시장 교훈).
# 바닥판·기초 = 칸 격자 (gshell) — 기둥 H 모양을 판에서 잘라내 기둥이 판을 그대로 지나감 (겹침 0).
# 충돌 = Studio 에서 블록아웃 파트 복제 (SteelFrame.Collision). 메시는 충돌 없음.
exec(open(r"D:\god\scripts\memorial_build.py", encoding="utf-8").read())
from mathutils import Matrix

V = Vector
ORIGINS = {"SFB": (74.0, 0.5, -207.0), "SFC": (34.0, 17.0, -262.0)}
c255 = lambda r, g, b: (r / 255, g / 255, b / 255)
RGB = {"steel": c255(119, 109, 84), "conc": c255(150, 146, 138), "deck": c255(107, 109, 112), "rebar": c255(110, 72, 52),
       "pipe": c255(140, 140, 135), "plank": c255(140, 110, 76), "net": c255(70, 110, 72), "fence": c255(120, 125, 118),
       "crane": c255(176, 150, 70), "cab": c255(190, 176, 122), "glass": c255(150, 170, 175), "dark": c255(26, 26, 27),
       "asphalt": c255(70, 70, 72), "plastic": c255(70, 92, 112), "drum": c255(92, 70, 56), "bag": c255(172, 165, 150),
       "office": c255(160, 160, 152), "wood": c255(120, 92, 62)}
UVSC = {k: (7.0, 7.0) for k in ("steel", "crane", "cab", "rebar", "pipe", "deck", "fence", "office", "drum")}
UVSC.update({"conc": (9.0, 9.0), "asphalt": (16.0, 16.0), "plank": (4.0, 4.0), "wood": (4.0, 4.0), "net": (4.0, 4.0),
             "plastic": (4.0, 4.0), "bag": (4.0, 4.0), "dark": (4.0, 4.0), "glass": (4.0, 4.0)})

XS = [54, 64, 74, 84, 94]
ZS = [-166, -182.5, -199, -215.5, -232, -248.5]
LV = [0.7, 12.7, 24.7, 36.7, 48.7, 60.7]
EDGE = 0.66                                   # 바닥판 바깥 가장자리 = 기둥 바깥면(0.6) + 0.06
X0E, X1E, ZSE, ZNE2 = XS[0] - EDGE, XS[-1] + EDGE, ZS[0] + EDGE, ZS[4] - EDGE
CW, CF, CWB = 0.6, 0.12, 0.05                 # 기둥 반폭, 플랜지 두께, 웨브 반두께
F3 = [(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2), (4, 2), (1, 3), (2, 3), (4, 3), (1, 4), (3, 4), (2, 5)]
F4 = [(1, 1), (2, 2), (1, 3), (3, 3), (2, 4)]


# ---------------- 블록아웃 덤프 ----------------
def load_dump():
    D, G = {}, {}
    for ln in open(r"D:\god\scripts\data\steelframe_blockout_dump.txt", encoding="utf-8"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        if ln.startswith("G "):
            for tok in ln[2:].split():
                k, v = tok.split(":"); G[k] = float(v)
            continue
        name, rest = ln.split("=", 1)
        t = rest.split(); kind = t[0]; nums = [float(v) for v in t[1:]]
        if kind == "A":
            x0, x1, y0, y1, z0, z1 = nums
            D[name] = ("A", V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)),
                       V((x1 - x0, y1 - y0, z1 - z0)))
        else:
            c = nums
            D[name] = (kind, V(c[0:3]), V((c[3], c[6], c[9])), V((c[4], c[7], c[10])), V((c[5], c[8], c[11])), V(c[12:15]))
    return D, G


# ---------------- 기본 도우미 ----------------
def frame(d, up=(0, 1, 0)):
    d = V(d).normalized(); u = V(up)
    if abs(d.dot(u)) > 0.98:
        u = V((1, 0, 0)) if abs(d.x) < 0.9 else V((0, 0, 1))
    s = d.cross(u).normalized(); u = s.cross(d).normalized()
    return s, u


def bar(A, mat, a, b, w, h=None, up=(0, 1, 0)):
    """두 점 사이 네모 막대 (w = 옆, h = 위)."""
    a, b = V(a), V(b); d = b - a; L = d.length
    s, u = frame(d, up)
    obox(A, mat, (a + b) / 2, s, u, d.normalized(), w / 2, (h or w) / 2, L / 2)


def hbeam(A, mat, a, b, depth, width, up=(0, 1, 0), tf=0.1, tw=0.08):
    """두 점 사이 H 빔 (웨브가 up 방향). 플랜지 2 + 웨브 = 상자 3."""
    a, b = V(a), V(b); d = b - a; L = d.length; dn = d.normalized()
    s, u = frame(d, up); c = (a + b) / 2
    obox(A, mat, c + u * (depth / 2 - tf / 2), s, u, dn, width / 2, tf / 2, L / 2)
    obox(A, mat, c - u * (depth / 2 - tf / 2), s, u, dn, width / 2, tf / 2, L / 2)
    obox(A, mat, c, s, u, dn, tw / 2, depth / 2 - tf, L / 2)


def tube(A, mat, a, b, r, seg=8, caps=(True, True)):
    a, b = V(a), V(b); L = (b - a).length
    prof = [(0.0, 0.0, mat if caps[0] else None), (r, 0.0, mat), (r, L, mat if caps[1] else None), (0.0, L, None)]
    lathe(A, prof, rot_to(b - a), a, seg)


def tube_path(A, mat, pts, r, seg=8, caps=(True, True)):
    """꺾인 선을 따라 둥근 관 (평행 이동 틀, 마디마다 고리 공유)."""
    pts = [V(p) for p in pts]
    n = len(pts)
    tang = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = (pts[i + 1] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()
        tang.append(t.normalized())
    s, u = frame(tang[0])
    rings = []
    for i in range(n):
        if i:
            q = tang[i - 1].rotation_difference(tang[i]); s = q @ s; u = q @ u
        sc = 1.0
        if 0 < i < n - 1:
            cosh = max(0.5, tang[i].dot((pts[i] - pts[i - 1]).normalized()))
            sc = 1.0 / cosh
        rings.append([pts[i] + (s * math.cos(2 * math.pi * k / seg) + u * math.sin(2 * math.pi * k / seg)) * r * sc for k in range(seg)])
    if LEDGER.active:                                   # 자리 예약 장부: 마디마다 감싼 상자 (기록만)
        for i in range(n - 1):
            LEDGER.points_hook(A, rings[i] + rings[i + 1], axis=pts[i + 1] - pts[i], kind="tube")
    for i in range(n - 1):
        for k in range(seg):
            j = (k + 1) % seg
            mid = (rings[i][k] + rings[i][j] + rings[i + 1][k] + rings[i + 1][j]) / 4
            ctr = (pts[i] + pts[i + 1]) / 2
            A.face(mat, [tuple(rings[i][k]), tuple(rings[i][j]), tuple(rings[i + 1][j]), tuple(rings[i + 1][k])], tuple(mid - ctr))
    if caps[0]:
        A.face(mat, [tuple(p) for p in rings[0]], tuple(-tang[0]))
    if caps[1]:
        A.face(mat, [tuple(p) for p in rings[-1]], tuple(tang[-1]))


def hsweep(A, mat, pts, ups, depth, width, tf=0.1, tw=0.08, caps=(True, True)):
    """H 단면을 꺾인 선을 따라 (처진 보·휜 기둥). ups = 마디마다 위 방향."""
    hd, hw, t2 = depth / 2, width / 2, tw / 2
    prof = [(-hw, -hd), (hw, -hd), (hw, -hd + tf), (t2, -hd + tf), (t2, hd - tf), (hw, hd - tf), (hw, hd), (-hw, hd),
            (-hw, hd - tf), (-t2, hd - tf), (-t2, -hd + tf), (-hw, -hd + tf)]
    pts = [V(p) for p in pts]; n = len(pts)
    rings = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s, u = frame(t, ups[i])
        rings.append([pts[i] + s * a + u * b for a, b in prof])
    m = len(prof)
    if LEDGER.active:
        for i in range(n - 1):
            LEDGER.points_hook(A, rings[i] + rings[i + 1], axis=pts[i + 1] - pts[i], kind="hsweep")
    for i in range(n - 1):
        ctr = (pts[i] + pts[i + 1]) / 2
        for k in range(m):
            j = (k + 1) % m
            (a0, b0), (a1, b1) = prof[k], prof[j]
            t = (pts[i + 1] - pts[i]).normalized(); s, u = frame(t, ups[i])
            nl = s * (b1 - b0) - u * (a1 - a0)          # 시계 반대 다각형 바깥
            A.face(mat, [tuple(rings[i][k]), tuple(rings[i][j]), tuple(rings[i + 1][j]), tuple(rings[i + 1][k])], tuple(nl))
    t0 = (pts[1] - pts[0]).normalized(); t1 = (pts[-1] - pts[-2]).normalized()
    if caps[0]:
        A.face(mat, [tuple(p) for p in rings[0]], tuple(-t0))
    if caps[1]:
        A.face(mat, [tuple(p) for p in rings[-1]], tuple(t1))


def wave(u, P, d, phase=0.0):
    s = ((u - phase) / P) % 1.0
    if s < 0.15 or s >= 0.85:
        return -d / 2
    if s < 0.35:
        return -d / 2 + d * (s - 0.15) / 0.2
    if s < 0.65:
        return d / 2
    return d / 2 - d * (s - 0.65) / 0.2


def corrugated(A, mat, O, U, N, W, u0, u1, w0, w1, P=0.8, d=0.12, t=0.04, phase=0.0, edge_mat=None):
    """골판 (물결 방향 U, 높이 N, 곧은 골 W). 판 가운데 n=0."""
    O, U, N, W = V(O), V(U), V(N), V(W)
    if LEDGER.active:                                   # 자리 예약 장부: 판 전체 감싼 상자 (기록만)
        hn = d / 2 + t
        LEDGER.points_hook(A, [O + U * a + N * b + W * c for a in (u0, u1) for b in (-hn, hn) for c in (w0, w1)], axis=N, kind="corrugated")
    br = {u0, u1}
    k0 = math.floor((u0 - phase) / P) - 1
    for k in range(k0, k0 + int((u1 - u0) / P) + 4):
        for f in (0.15, 0.35, 0.65, 0.85):
            uu = phase + (k + f) * P
            if u0 + 1e-4 < uu < u1 - 1e-4:
                br.add(uu)
    us = sorted(br)
    Pt = lambda u, n, w: tuple(O + U * u + N * n + W * w)
    em = edge_mat or mat
    for i in range(len(us) - 1):
        a, b = us[i], us[i + 1]
        na, nb = wave(a, P, d, phase), wave(b, P, d, phase)
        slope = (nb - na) / (b - a)
        nrm = N - U * slope
        A.face(mat, [Pt(a, na + t / 2, w0), Pt(b, nb + t / 2, w0), Pt(b, nb + t / 2, w1), Pt(a, na + t / 2, w1)], tuple(nrm))
        A.face(mat, [Pt(a, na - t / 2, w0), Pt(b, nb - t / 2, w0), Pt(b, nb - t / 2, w1), Pt(a, na - t / 2, w1)], tuple(-nrm))
        for w, sg in ((w0, -1), (w1, 1)):
            A.face(em, [Pt(a, na + t / 2, w), Pt(b, nb + t / 2, w), Pt(b, nb - t / 2, w), Pt(a, na - t / 2, w)], tuple(W * sg))
    for u, sg in ((u0, -1), (u1, 1)):
        n = wave(u, P, d, phase)
        A.face(em, [Pt(u, n - t / 2, w0), Pt(u, n + t / 2, w0), Pt(u, n + t / 2, w1), Pt(u, n - t / 2, w1)], tuple(U * sg))


def chunk(A, mat, rng, c, ax, ay, az, rx, ry, rz, n=7):
    """울퉁불퉁한 덩어리 (무작위 다각형 기둥, 위아래 모서리 깎음)."""
    c = V(c); ax, ay, az = V(ax), V(ay), V(az)
    prof = []
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
        k = rng.uniform(0.55, 1.0)
        prof.append((math.cos(a) * rx * k, math.sin(a) * rz * k))
    P = lambda a, b, t: tuple(c + ax * a + az * b + ay * t)
    prism(A, mat, prof, P, -ry, ry, tuple(ay))


# ---------------- 바닥판·기초 (칸 격자) ----------------
def slabs(A):
    global CODE_MAT, MATS, MID, PV, GOPS
    CODE_MAT = {1: ("conc", "conc")}
    MATS = ["conc"]; MID = {"conc": 1}
    PV = -100.0
    GOPS = []
    gadd(1, X0E, X1E, 0.45, 0.7, -190.0, ZSE)                         # 1층
    gadd(1, X0E, X1E, LV[1] - 0.5, LV[1], ZNE2, ZSE)                   # 2층
    gcut(56.0, 61.0, LV[1] - 0.5, LV[1], -188.0, -168.0)               # 계단 구멍
    for i, j in F3:                                                    # 3층 일부
        x0 = X0E if i == 1 else XS[i - 1]; x1 = X1E if i == 4 else XS[i]
        z1 = ZSE if j == 1 else ZS[j - 1]; z0 = ZS[j] - EDGE if j == 5 else ZS[j]
        gadd(1, x0, x1, LV[2] - 0.5, LV[2], z0, z1)
    for x in XS:                                                       # 기둥 H 를 판에서 잘라냄
        for z in ZS:
            for y0, y1 in ((0.45, 0.7), (LV[1] - 0.5, LV[1]), (LV[2] - 0.5, LV[2])):
                gcut(x - CW, x - CW + CF, y0, y1, z - CW, z + CW)
                gcut(x + CW - CF, x + CW, y0, y1, z - CW, z + CW)
                gcut(x - CW + CF, x + CW - CF, y0, y1, z - CWB, z + CWB)
    for x in XS:                                                       # 기초 받침 (비탈 위 기둥)
        for z in ZS:
            if z <= -190:
                g = GY[(x, z)] - 0.6
                ft = footing_top(x, z)
                gadd(1, x - 1.5, x + 1.5, min(g - 0.5, ft - 1.1), ft, z - 1.5, z + 1.5)
    gshell(A)


# ---------------- 기둥·보 ----------------
GY = {}          # (x, z) → 기둥 밑 y (블록아웃 = 땅 + 0.6)


def footing_top(x, z):
    """기초 윗면. z −232 줄은 땅이 2층 보(11..12.2)까지 올라와서 보 밑(10.95)으로 내림 — 기둥은 거기서 시작."""
    t = GY[(x, z)]
    return min(t, 10.95) if z == -232 else t


def column(A, rng, x, z, y0, top):
    """H 기둥 (플랜지 법선 = x). top 이 (a, b, c) 면 플랜지·웨브 끝이 들쭉날쭉 (끊긴 기둥)."""
    t = top if isinstance(top, tuple) else (top, top, top)
    box(A, "steel", x - CW, x - CW + CF, y0, t[0], z - CW, z + CW)
    box(A, "steel", x + CW - CF, x + CW, y0, t[2], z - CW, z + CW)
    box(A, "steel", x - CW + CF, x + CW - CF, y0, t[1], z - CWB, z + CWB)


def bolts(A, c, n, a_dir, b_dir, offs, r=0.07, h=0.07):
    for a, b in offs:
        p = V(c) + V(a_dir) * a + V(b_dir) * b
        tube(A, "steel", p, p + V(n) * h, r, seg=6, caps=(False, True))


def beams(A, rng):
    for li in range(1, 6):
        y1 = LV[5] if li == 5 else LV[li] - 0.5
        y0 = y1 - 1.2; ym = (y0 + y1) / 2
        withbolts = li in (1, 2)
        for z in ZS:                                                   # x 방향 보 → 기둥 플랜지 바깥면에 끝판
            for i in range(4):
                xa, xb = XS[i], XS[i + 1]
                skip = (li >= 3 and xa == 84 and z >= -182.5) or (li == 5 and xa == 74 and z == -166)
                if li == 5 and ((i + 1 + 6) % 3 == 0) and z < -200:
                    skip = True
                if li == 1 and z == -248.5:                            # 언덕 속에 묻힌 2층 보 (보이지 않음)
                    skip = True
                if skip:
                    continue
                hbeam(A, "steel", (xa + CW + 0.07, ym, z), (xb - CW - 0.07, ym, z), 1.2, 0.8)
                for xp, sg in ((xa + CW + 0.01, 1), (xb - CW - 0.01, -1)):
                    box(A, "steel", xp, xp + sg * 0.06, y0 - 0.08, y1 - 0.02 if li < 5 else y1 - 0.01, z - 0.45, z + 0.45)
                    if withbolts:
                        bolts(A, (xp + sg * 0.06, ym, z), (sg, 0, 0), (0, 0, 1), (0, 1, 0),
                              [(-0.25, -0.3), (0.25, -0.3), (-0.25, 0.3), (0.25, 0.3)])
        for x in XS:                                                   # z 방향 보 → 플랜지 사이로 들어가 웨브에 끝판
            for j in range(5):
                za, zb = ZS[j], ZS[j + 1]
                skip = (li >= 3 and x == 94 and za == -166) or (li == 5 and x == 84 and za == -166)
                if skip:
                    continue
                hbeam(A, "steel", (x, ym, zb + CWB + 0.07), (x, ym, za - CWB - 0.07), 1.2, 0.8)
                for zp, sg in ((zb + CWB + 0.01, 1), (za - CWB - 0.01, -1)):
                    box(A, "steel", x - 0.42, x + 0.42, y0 + 0.02, y1 - 0.04, zp, zp + sg * 0.06)
                    if withbolts:
                        bolts(A, (x, ym, zp + sg * 0.06), (0, 0, sg), (1, 0, 0), (0, 1, 0),
                              [(-0.22, -0.3), (0.22, -0.3), (-0.22, 0.3), (0.22, 0.3)])


def columns(A, rng):
    for x in XS:
        for z in ZS:
            y0 = footing_top(x, z) if z <= -190 else GY[(x, z)]
            top = LV[5]
            if (x, z) == (94, -166):
                top = (27.5, 26.9, 26.4)
            elif (x, z) == (84, -166):
                top = (52.0, 51.2, 51.6)
            column(A, rng, x, z, y0, top)
    # 끊긴 기둥 끝에 휜 플랜지 조각 (94, −166 동쪽 플랜지가 바깥으로 말림)
    prism(A, "steel", [(94.48, 26.4), (94.6, 26.4), (94.88, 26.82), (95.32, 27.08), (95.27, 27.2), (94.8, 26.94), (94.48, 26.52)],
          lambda a, b, t: (a, b, t), -166.6, -165.4, (0, 0, 1))


def decks(A):
    for i, j in F4:
        x0, x1 = XS[i - 1] + 0.7, XS[i] - 0.7
        z1, z0 = ZS[j - 1] - 0.1, ZS[j] + 0.1
        y = LV[3] - 0.5 + 0.15
        corrugated(A, "deck", (0, y, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), x0, x1, z0, z1, P=1.0, d=0.16, t=0.03, phase=x0)


def rebar_edges(A, rng):
    """3층 판 가장자리 철근 (옆으로 삐죽, 일부 아래로 휨)."""
    poured = set(F3)
    y = LV[2] - 0.22
    def run(fixed_axis, fv, a0, a1, outward, maxlen):
        a = a0 + 1.3
        while a < a1 - 1.3:
            if rng.random() < 0.8:
                L = rng.uniform(0.35, maxlen)
                if fixed_axis == "x":
                    p0 = V((fv, y, a)); d = V((outward, 0, 0))
                else:
                    p0 = V((a, y, fv)); d = V((0, 0, outward))
                if rng.random() < 0.35 and L > 1.0:
                    k = L * 0.55
                    p1 = p0 + d * k
                    p2 = p1 + d * (L - k) * 0.5 + V((0, -(L - k) * 0.85, 0))
                    tube_path(A, "rebar", [p0, p1, p2], 0.055, seg=5, caps=(False, True))
                else:
                    tube(A, "rebar", p0, p0 + d * L + V((0, rng.uniform(-0.08, 0.05), 0)), 0.055, seg=5, caps=(False, True))
            a += rng.uniform(0.7, 1.0)
    for i, j in F3:
        xa, xb = XS[i - 1], XS[i]; za, zb = ZS[j - 1], ZS[j]
        x0 = X0E if i == 1 else xa; x1 = X1E if i == 4 else xb
        z1 = ZSE if j == 1 else za; z0 = ZS[j] - EDGE if j == 5 else zb
        for (ni, nj, axis, fv, a0, a1, out, coll) in (
                (i - 1, j, "x", x0, zb, za, -1, False), (i + 1, j, "x", x1, zb, za, 1, (i + 1, j) == (4, 1)),
                (i, j - 1, "z", z1, xa, xb, 1, (i, j - 1) == (4, 1)), (i, j + 1, "z", z0, xa, xb, -1, False)):
            if (ni, nj) in poured or coll:
                continue
            outer = ni < 1 or ni > 4 or nj < 1 or nj > 5
            maxlen = 0.9 if (axis == "x" and out < 0 and outer) else 1.4
            run(axis, fv, a0, a1, out, maxlen)


# ---------------- 무너진 남동 칸 ----------------
def collapse(A, rng):
    # 처진 보 3: 서쪽 끝은 기둥 84 플랜지 옆 찢긴 끝판에서, 동쪽 끝은 아래로
    def sag(a, b, droop, up=(0, 1, 0), n=7):
        a, b = V(a), V(b); pts = []
        box(A, "steel", 84.61, 84.67, a.y - 0.75, a.y + 0.55, a.z - 0.42, a.z + 0.38)      # 기둥 면에 남은 찢긴 끝판
        ang = math.atan2(abs(a.y - b.y), abs(b.x - a.x))
        a = a + V((0.6 * math.sin(ang) + 0.12, 0, 0))
        for k in range(n + 1):
            t = k / n
            pts.append(a.lerp(b, t) + V((0, -droop * math.sin(math.pi * t) * 0.6 - droop * t * t * 0.4, 0)))
        hsweep(A, "steel", pts, [up] * len(pts), 1.2, 0.8)
    sag((84.68, 35.5, -166.4), (92.6, 27.6, -167.6), 0.9)
    sag((84.68, 35.5, -181.9), (93.0, 25.9, -180.2), 0.8)
    sag((84.68, 47.4, -166.9), (91.4, 34.5, -170.4), 1.2)
    # 4층 데크 철판: 기울어 처짐 (골판, 아래 끝 찢김)
    r = math.radians(-46)
    Dd = V((math.cos(r), math.sin(r), 0)); N = V((-math.sin(r), math.cos(r), 0))
    O = V((89, 30.8, -174)) + N * 0.75
    u = -5.6
    while u < 5.4 - 1e-6:
        u1 = min(u + 1.0, 5.4)
        corrugated(A, "deck", O, V((0, 0, 1)), N, Dd, u, u1, -6.0, 5.6 - rng.uniform(0.0, 2.4), P=1.0, d=0.16, t=0.03, phase=-5.6)
        u = u1
    # 3층 금 간 판: 세 조각 (서쪽은 보 위 그대로, 가운데·동쪽은 동쪽으로 꺾여 내려앉음)
    yb, yt = LV[2] - 0.5, LV[2]
    box(A, "conc", 84.66, 88.3, yb, yt, -181.95, -166.95)
    def tilted(x0, x1, z0, z1, hx, hy, ang, roll):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ax = V((ca, -sa, 0)); ay = V((sa, ca, 0))
        cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        ay2 = ay * cr + V((0, 0, 1)) * sr; az = V((0, 0, 1)) * cr - ay * sr
        L = x1 - x0
        c = V((hx, hy, (z0 + z1) / 2)) + ax * (L / 2) - ay2 * 0.25
        obox(A, "conc", c, ax, ay2, az, L / 2, 0.25, (z1 - z0) / 2)
    tilted(88.75, 91.9, -181.95, -172.5, 88.75, yt - 0.06, 9, 2)
    tilted(88.75, 92.6, -172.3, -166.95, 88.75, yt - 0.04, 14, -3)
    # 금에 드러난 철근 (조각 사이를 가로지름)
    for z in (-180.5, -178.0, -175.4, -170.5, -168.4):
        tube_path(A, "rebar", [(88.3, yt - 0.25, z), (88.5, yt - 0.27, z), (88.62, yt - 0.38, z + 0.05)], 0.05, seg=5, caps=(False, True))
    # 떨어진 보 2
    hbeam(A, "steel", (89.2, 1.1, -163.6), (92.6, 11.4, -164.9), 1.2, 0.8, up=(0, 0, -1))
    hbeam(A, "steel", (87.3, 0.95, -163.0), (80.2, 0.95, -164.4), 1.2, 0.8, up=(0, 0, 1))
    # 잔해 더미 (x 88..96, z −165..−162.5): 아래층 덩어리 + 위에 작은 것
    tops = []
    x = 88.2
    while x < 95.4:
        w = rng.uniform(1.0, 1.7)
        z = -164.8
        while z < -162.9:
            d = rng.uniform(0.8, 1.2)
            h = rng.uniform(0.35, 0.8)
            if x + w <= 95.8 and z + d <= -162.6 and x >= 90.8:
                chunk(A, "conc", rng, (x + w / 2, 0.5 + h / 2, z + d / 2), (1, 0, 0), (0, 1, 0), (0, 0, 1), w / 2 - 0.05, h / 2,
                      d / 2 - 0.05)
                tops.append((x + w / 2, z + d / 2, 0.5 + h, w, d))
            z += d + 0.08
        x += w + 0.08
    for (cx, cz, y, w, d) in tops:
        if rng.random() < 0.55:
            h = rng.uniform(0.25, 0.55)
            chunk(A, "conc", rng, (cx, y + h / 2, cz), (1, 0, 0), (0, 1, 0), (0, 0, 1), w * 0.3, h / 2, d * 0.3)
            if rng.random() < 0.5:
                tube(A, "rebar", (cx + 0.1, y + h, cz), (cx + rng.uniform(-0.5, 0.5), y + h + rng.uniform(0.5, 1.0), cz + 0.2), 0.05, seg=5)
    # 늘어진 쇠줄 (끊긴 기둥 옆)
    tube_path(A, "dark", [(94.9, 26.9, -166.8), (94.98, 24.0, -166.85), (95.05, 20.0, -166.75), (95.0, 16.5, -166.6), (94.9, 14.2, -166.7)],
              0.07, seg=6)


# ---------------- 가설 계단·난간 ----------------
def S_(z):
    return 0.7 + 12.0 * ((-168.0 - z) / 20.0)


def stair(A, rng):
    prof = [(-168.0, 0.7), (-169.33, 0.7), (-188.0, 11.9), (-188.0, 12.7)]
    for x0, x1 in ((56.3, 56.45), (60.85, 61.0)):
        P = lambda a, b, t: (t, b, a)
        prism(A, "steel", prof, P, x0, x1, (1, 0, 0))
    for k in range(20):
        zf, zb = -168.0 - k - 0.02, -169.0 - k + 0.02
        yt = 0.7 + 0.6 * k + 0.3
        box(A, "plank", 56.45, 60.85, yt - 0.12, yt, zb, zf)
    # 서쪽 난간 (계단 바깥, 보 BX_L2 z −182.5 피함)
    posts = [-169.2, -173.5, -178.4, -185.6, -187.6]
    for z in posts:
        tube(A, "pipe", (56.22, S_(z) - 0.6, z), (56.22, S_(z) + 3.5, z), 0.07, seg=6)
    for h in (1.2, 3.3):
        a = V((56.07, S_(-168.2) + h, -168.2)); b = V((56.07, S_(-187.9) + h, -187.9))
        tube(A, "pipe", a, b, 0.06, seg=6)
    # 2층 구멍 둘레 난간
    for z in (-187.8, -183.4, -178.0, -172.8, -167.85):
        tube(A, "pipe", (61.15, LV[1], z), (61.15, LV[1] + 3.6, z), 0.07, seg=6)
    for x in (56.4, 58.8):
        tube(A, "pipe", (x, LV[1], -167.85), (x, LV[1] + 3.6, -167.85), 0.07, seg=6)
    for h in (1.95, 3.45):
        tube(A, "pipe", (61.02, LV[1] + h, -188.0), (61.02, LV[1] + h, -167.92), 0.06, seg=6)
    for h in (1.8, 3.3):
        tube(A, "pipe", (56.0, LV[1] + h, -167.98), (61.08, LV[1] + h, -167.98), 0.06, seg=6)


# ---------------- 비계 + 그물 ----------------
POLE_Z = [-166, -174.25, -182.5, -190.75, -199, -207.25, -215.5, -223.75, -232]
PLANK_Y = [LV[1], LV[2], LV[3]]


def scaffold(A, rng, G):
    gnd = {}
    names = {}
    for k, v in G.items():
        if k.startswith("Pole_"):
            _, xs_, zs_ = k.split("_"); names[(float(xs_), int(zs_))] = v
    for z in POLE_Z:
        for x in (48.5, 51.5):
            gnd[(x, z)] = names[(x, int(-z))]
    for (x, z), g in gnd.items():
        box(A, "steel", x - 0.25, x + 0.25, g, g + 0.05, z - 0.25, z + 0.25)
        tube(A, "pipe", (x, g + 0.05, z), (x, 50.0, z), 0.1, seg=8)
    def ledger(x, y, inner=False):
        for b in range(len(POLE_Z) - 1):
            za, zb = POLE_Z[b], POLE_Z[b + 1]
            if max(gnd[(48.5 if not inner else 51.5, za)], gnd[(48.5 if not inner else 51.5, zb)]) + 0.6 > y:
                continue
            tube(A, "pipe", (x, y, za + 0.15 if b == 0 else za), (x, y, zb), 0.1, seg=8,
                 caps=(b == 0, b == len(POLE_Z) - 2))
    lifts = [6.4] + [py - 0.2 - 0.1 - 0.21 for py in PLANK_Y] + [44.0, 49.6]
    for y in lifts:
        ledger(48.3, y); ledger(51.7, y, True)
    for py in PLANK_Y:
        ledger(48.3, py + 2.0); ledger(48.3, py + 3.8)
        yt = py - 0.2 - 0.1                                            # 가로대 가운데 (윗면 = 발판 밑)
        for z in POLE_Z:
            tube(A, "pipe", (48.2, yt, z + 0.2), (51.8, yt, z + 0.2), 0.1, seg=8)
        for b in range(len(POLE_Z) - 1):
            za, zb = POLE_Z[b], POLE_Z[b + 1]
            for k, (bx0, bx1) in enumerate(((48.62, 49.5), (49.55, 50.43), (50.48, 51.38))):
                if py > LV[1] and rng.random() < 0.12:
                    continue
                z0, z1 = zb + 0.03, za - 0.03
                if b == 0:
                    z1 = -165.9
                box(A, "plank", bx0, bx1, py - 0.2, py, z0, z1)
    # 바깥면 가새 (x 48.1)
    for b in range(len(POLE_Z) - 1):
        za, zb = POLE_Z[b], POLE_Z[b + 1]
        for (ya, yb_) in ((19.6, 30.6), (31.6, 42.6), (43.2, 49.4)):
            if b % 2:
                ya, yb_ = yb_, ya
            tube(A, "pipe", (48.1, ya, za - 0.45), (48.1, yb_, zb + 0.45), 0.09, seg=6)


def net(A, rng):
    """초록 그물 (x 47.94 뒷면, 바깥으로 살짝 부풂). 1 스터드 칸, 찢긴 구멍 + 남쪽 끝 찢어져 늘어진 자락."""
    X0 = 47.94
    zs = [-232.0 + k for k in range(57)]          # −232..−176
    ys = [26.0 + k for k in range(25)]            # 26..50
    holes = [((-206.0, 37.5), 2.2, 1.6), ((-190.0, 31.0), 1.4, 2.4), ((-222.0, 45.0), 1.8, 1.2), ((-181.0, 41.5), 2.6, 3.4)]
    def keep(zc, yc):
        for (hz, hy), rz, ry in holes:
            if ((zc - hz) / rz) ** 2 + ((yc - hy) / ry) ** 2 < 1.0:
                return False
        if zc > -178.5 and yc < 26.0 + (zc + 178.5) * 6.0:       # 남쪽 끝 아래 모서리 찢겨 나감
            return False
        return True
    P = {}
    for i, z in enumerate(zs):
        for j, y in enumerate(ys):
            bil = 0.14 * math.sin(math.pi * (z + 232) / 8.25) ** 2 * math.sin(math.pi * (y - 26) / 12.0) ** 2
            jz = 0.0 if i in (0, len(zs) - 1) else rng.uniform(-0.18, 0.18)
            jy = 0.0 if j in (0, len(ys) - 1) else rng.uniform(-0.18, 0.18)
            P[(i, j)] = V((X0 - bil, y + jy, z + jz))
    K = {(i, j): keep(zs[i] + 0.5, ys[j] + 0.5) for i in range(len(zs) - 1) for j in range(len(ys) - 1)}
    for (i, j), p in P.items():
        adj = [K.get((i - a, j - b)) for a in (0, 1) for b in (0, 1)]
        adj = [k for k in adj if k is not None]
        if not (any(adj) and not all(adj)):
            continue
        z, y = p.z, p.y
        best = None
        for (hz, hy), rz, ry in holes:
            e = math.hypot((z - hz) / rz, (y - hy) / ry)
            if e < 1.6:
                best = (hz, hy, rz, ry, e)
        if best:
            hz, hy, rz, ry, e = best
            t = rng.uniform(0.9, 1.18) / max(e, 1e-3)
            nz_, ny_ = hz + (z - hz) * t, hy + (y - hy) * t
        else:                                                  # 남쪽 아래 찢긴 대각선
            nz_ = -178.5 + (y - 26.0) / 6.0 + rng.uniform(-0.25, 0.25); ny_ = y
        dz, dy = nz_ - z, ny_ - y
        L = math.hypot(dz, dy)
        if L > 0.45:
            dz, dy = dz * 0.45 / L, dy * 0.45 / L
        P[(i, j)] = V((p.x, y + dy, z + dz))
    for i in range(len(zs) - 1):
        for j in range(len(ys) - 1):
            if not K[(i, j)]:
                continue
            q = [P[(i, j)], P[(i + 1, j)], P[(i + 1, j + 1)], P[(i, j + 1)]]
            A.face("net", [tuple(p) for p in q], (-1, 0, 0))
            A.face("net", [tuple(p + V((0.06, 0, 0))) for p in q], (1, 0, 0))
    # 늘어진 자락: 위 y 44 에 걸려 남쪽으로 기울며 처짐 (z −176..−167.5)
    nz, ny = 9, 19
    F = {}
    vmax = [1.0 - rng.uniform(0.08, 0.4) - 0.2 * (i / nz) for i in range(nz + 1)]
    for i in range(nz + 1):
        for j in range(ny + 1):
            u = i / nz; v = j / ny * vmax[i]
            z = -176.0 + 8.5 * u + 2.2 * v * v
            y = 44.0 - 19.0 * v + 1.2 * u * v
            x = X0 - 0.2 - 0.9 * math.sin(math.pi * v) * (0.4 + 0.6 * u) - rng.uniform(0, 0.08)
            F[(i, j)] = V((x, y, z))
    for i in range(nz):
        for j in range(ny):
            if (i, j) in ((3, 8), (4, 8), (4, 9), (6, 13), (7, 12)):
                continue
            q = [F[(i, j)], F[(i + 1, j)], F[(i + 1, j + 1)], F[(i, j + 1)]]
            A.face("net", [tuple(p) for p in q], (-1, 0, 0))
            A.face("net", [tuple(p + V((0.06, 0, 0))) for p in q], (1, 0, 0))


# ---------------- 가설 울타리 ----------------
def fence_panel(A, a, b, y0, y1, inside, start_trim=0.0, end_trim=0.0):
    """선 a→b (수평), 안쪽 방향 inside. 골판 + 안쪽 띠 파이프 2."""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1]))
    U = (b - a).normalized(); L = (b - a).length
    N = V(inside)
    corrugated(A, "fence", a, U, N, V((0, 1, 0)), start_trim, L - end_trim, y0, y1, P=0.8, d=0.12, t=0.04)
    for h in (y0 + 1.6, y1 - 0.7):
        p0 = a + U * (start_trim + 0.12 + (0.3 if start_trim else 0)) + N * 0.16
        p1 = a + U * (L - end_trim - 0.12 - (0.3 if end_trim else 0)) + N * 0.16
        tube(A, "pipe", (p0.x, h, p0.z), (p1.x, h, p1.z), 0.06, seg=6)


def fence_post(A, p, y0, y1):
    tube(A, "pipe", (p[0], y0, p[1]), (p[0], y1, p[1]), 0.1, seg=8)


def fences(A, rng, D):
    runs = {"South": ((47.7, -152.0), (97.5, -152.0), (0, 0, -1)), "West": ((47.7, -152.0), (47.7, -268.0), (1, 0, 0)),
            "East": ((97.5, -152.0), (97.5, -268.0), (-1, 0, 0)), "North": ((47.7, -268.0), (97.5, -268.0), (0, 0, 1))}
    posts = {}
    for name, (a, b, ins) in runs.items():
        segs = sorted([(k, D[k]) for k in D if k.startswith(name + "_") and k.split("_")[1].isdigit()],
                      key=lambda kv: int(kv[0].split("_")[1]))
        for k, (_, c, _, _, _, s) in segs:
            y0, y1 = c.y - s.y / 2, c.y + s.y / 2
            if name in ("South", "North"):
                p0, p1 = (c.x - s.x / 2, a[1]), (c.x + s.x / 2, a[1])
            else:
                p0, p1 = (a[0], c.z + s.z / 2), (a[0], c.z - s.z / 2)
            st = 0.1 if (name in ("South", "North") and abs(p0[0] - 47.7) < 1e-3) else 0.0
            en = 0.1 if (name in ("South", "North") and abs(p1[0] - 97.5) < 1e-3) else 0.0
            fence_panel(A, p0, p1, y0, y1, ins, st, en)
            # 기둥: 칸 끝마다 안쪽 0.32 (모서리는 따로)
            for p in (p0, p1):
                corner = (abs(p[0] - 47.7) < 1e-3 or abs(p[0] - 97.5) < 1e-3) and (abs(p[1] + 152) < 1e-3 or abs(p[1] + 268) < 1e-3)
                if corner:
                    continue
                q = (round(p[0] + ins[0] * 0.32, 3), round(p[1] + ins[2] * 0.32, 3))
                lo, hi = posts.get(q, (1e9, -1e9))
                posts[q] = (min(lo, y0), max(hi, y1))
    for q, (y0, y1) in posts.items():
        fence_post(A, q, y0, y1 - 0.1)
    for cx, cz in ((47.7, -152.0), (97.5, -152.0), (47.7, -268.0), (97.5, -268.0)):
        ix = 0.32 if cx < 60 else -0.32; iz = -0.32 if cz > -200 else 0.32
        ys = [D[k][1].y - D[k][5].y / 2 for k in D if k.split("_")[0] in ("South", "West", "East", "North")
              and abs(D[k][1].x - cx) < 6 and abs(D[k][1].z - cz) < 6]
        yt = [D[k][1].y + D[k][5].y / 2 for k in D if k.split("_")[0] in ("South", "West", "East", "North")
              and abs(D[k][1].x - cx) < 6 and abs(D[k][1].z - cz) < 6]
        fence_post(A, (cx + ix, cz + iz), min(ys), max(yt) - 0.1)
    # 문짝: 열린 것 (x 82..82.3, z −152..−144), 넘어진 것 (보도 위에 누움)
    def leaf(O, U, Vv, N, L, H):
        O, U, Vv, N = V(O), V(U), V(Vv), V(N)
        f = 0.2
        for (a0, a1, b0, b1) in ((0, L, 0, f), (0, L, H - f, H), (0, f, f, H - f), (L - f, L, f, H - f)):
            c = O + U * ((a0 + a1) / 2) + Vv * ((b0 + b1) / 2)
            obox(A, "pipe", c, U, Vv, N, (a1 - a0) / 2, (b1 - b0) / 2, 0.1)
        corrugated(A, "fence", O, U, N, Vv, f, L - f, f, H - f, P=0.8, d=0.1, t=0.04)
        dg0 = O + U * (f + 0.1) + Vv * (f + 0.1) + N * 0.16; dg1 = O + U * (L - f - 0.1) + Vv * (H - f - 0.1) + N * 0.16
        tube(A, "pipe", dg0, dg1, 0.06, seg=6)
    leaf((82.15, 0.55, -151.9), (0, 0, 1), (0, 1, 0), (1, 0, 0), 7.8, 7.9)
    _, c, X, Y, Z, s = D["GateLeaf_Fallen"]
    leaf(c - X * 4.0 - Z * 3.75 + Y * 0.0, X, Z, Y, 8.0, 7.5)
    for gx in (69.3, 82.8):                                            # 문 기둥 (H)
        hbeam(A, "steel", (gx, 0.5, -152.0), (gx, 9.0, -152.0), 0.4, 0.4, up=(1, 0, 0), tf=0.05, tw=0.05)
    # 깔린 울타리 칸 (서쪽으로 넘어가 쓰러진 가로등 위)
    _, c, X, Y, Z, s = D["West_Crushed"]
    corrugated(A, "fence", c - X * (s.x / 2), X, Y, Z, 0.1, s.x - 0.1, -3.7, 3.7, P=0.8, d=0.12, t=0.04)


# ---------------- 마당·안 소품 ----------------
def drum(A, x, y, z, r=0.75, h=2.8, upright=True):
    prof = [(0.0, 0.0, "drum"), (r, 0.0, "drum"), (r, 0.05, "drum"), (r + 0.04, 0.12, "drum"), (r, 0.2, "drum"),
            (r, h * 0.33, "drum"), (r + 0.04, h * 0.33 + 0.06, "drum"), (r, h * 0.33 + 0.12, "drum"), (r, h * 0.66, "drum"),
            (r + 0.04, h * 0.66 + 0.06, "drum"), (r, h * 0.66 + 0.12, "drum"), (r, h - 0.2, "drum"), (r + 0.04, h - 0.12, "drum"),
            (r, h - 0.05, "drum"), (r, h, "drum"), (0.0, h - 0.03, None)]
    M = Matrix.Identity(3) if upright else rot_to((1, 0, 0))
    lathe(A, prof, M, (x, y, z), 12)


def yard(A, rng):
    # 현장 사무실 (컨테이너형, 문 서쪽)
    x0, x1, y0, y1, z0, z1 = 83.0, 96.0, 0.5, 8.5, -161.5, -153.5
    box(A, "steel", x0, x1, y0, y0 + 0.3, z0, z1)
    box(A, "steel", x0, x1, y1 - 0.3, y1, z0, z1)
    for cx in (x0, x1 - 0.3):
        for cz in (z0, z1 - 0.3):
            box(A, "steel", cx, cx + 0.3, y0 + 0.3, y1 - 0.3, cz, cz + 0.3)
    box(A, "office", x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, z0 + 0.06, z1 - 0.06)
    for (wx0, wx1) in ((85.0, 88.0), (91.0, 94.0)):                    # 남쪽 창 (한 장 깨짐)
        box(A, "steel", wx0 - 0.15, wx1 + 0.15, 3.6, 6.6, z1 - 0.06, z1 + 0.04)
        if wx0 < 90:
            box(A, "glass", wx0, wx1, 3.75, 6.45, z1 + 0.04, z1 + 0.1)
        else:
            box(A, "dark", wx0, wx1, 3.75, 6.45, z1 + 0.04, z1 + 0.1)
            A.face("glass", [(wx0, 3.75, z1 + 0.16), (wx0 + 1.3, 3.75, z1 + 0.16), (wx0, 5.2, z1 + 0.16)], (0, 0, 1))
    box(A, "steel", x0 + 0.06, x0 + 0.3, 1.5, 7.4, -158.9, -156.1)        # 문
    box(A, "steel", 82.0, 82.9, 0.5, 1.5, -159.0, -156.0)              # 계단 판
    # 간이 화장실 2
    for tx in (49.0, 52.5):
        box(A, "plastic", tx, tx + 3.0, 0.5, 7.0, -158.0, -155.0)
        prism(A, "plastic", [(tx - 0.1, 7.0), (tx + 3.1, 7.0), (tx + 3.1, 7.25), (tx + 1.5, 7.5), (tx - 0.1, 7.25)],
              lambda a, b, t: (a, b, t), -158.1, -154.9, (0, 0, 1))
        box(A, "plastic", tx + 0.3, tx + 2.7, 0.7, 6.4, -155.0, -154.94)
        box(A, "dark", tx + 1.1, tx + 1.9, 5.6, 6.0, -154.94, -154.88)
    # H 빔 더미 (침목 3 + 빔 두 층)
    for sx in (57.6, 64.2, 70.8):
        box(A, "wood", sx - 0.3, sx + 0.3, 0.5, 0.8, -164.5, -160.5)
    for cz in (-164.0, -162.9, -161.8):
        hbeam(A, "steel", (57.2, 1.2, cz), (71.8, 1.2, cz), 0.8, 0.8)
    hbeam(A, "steel", (57.5, 1.2, -160.85), (71.5, 1.2, -160.85), 0.8, 0.5)
    for sx in (59.0, 69.5):
        box(A, "wood", sx - 0.25, sx + 0.25, 1.6, 1.8, -164.4, -161.4)
    for cz in (-163.8, -162.6):
        hbeam(A, "steel", (57.6, 2.2, cz), (71.0, 2.2, cz), 0.8, 0.8)
    # 철근 묶음 2 (침목 위)
    for sx in (59.0, 64.0, 69.0):
        box(A, "wood", sx - 0.2, sx + 0.2, 0.5, 0.7, -159.5, -157.5)
    for bz in (-159.0, -158.0):
        rows = [(-0.2, 0), (-0.07, 0), (0.06, 0), (0.19, 0), (-0.135, 1), (-0.005, 1), (0.125, 1), (-0.07, 2), (0.06, 2)]
        for dz, row in rows:
            y = 0.7 + 0.06 + row * 0.115
            tube(A, "rebar", (58.0 + rng.uniform(0, 0.2), y, bz + dz), (70.0 - rng.uniform(0, 0.2), y, bz + dz), 0.055, seg=5)
    # 시멘트 포대 팔레트
    def pallet(x0, x1, y, z0, z1):
        for k in range(5):
            zc = z0 + (z1 - z0) * (k + 0.5) / 5
            box(A, "wood", x0, x1, y + 0.3, y + 0.4, zc - 0.25, zc + 0.25)
        for xc in (x0 + 0.2, (x0 + x1) / 2, x1 - 0.2):
            box(A, "wood", xc - 0.2, xc + 0.2, y, y + 0.3, z0, z1)
        return y + 0.4
    y = pallet(50.0, 54.0, 0.5, -164.0, -161.0)
    for layer in range(4):
        for k in range(3):
            if layer == 3 and k == 2:
                continue
            bx0 = 50.1 + k * 1.28; zz = (-163.9, -161.1)
            prism(A, "bag", [(bx0, y), (bx0 + 1.22, y), (bx0 + 1.24, y + 0.3), (bx0 + 1.18, y + 0.56), (bx0 + 0.04, y + 0.56),
                              (bx0 - 0.02, y + 0.3)], lambda a, b, t: (a, b, t), zz[0], zz[1], (0, 0, 1))
        y += 0.6
    # 1층 안: 거푸집 판 더미, 드럼통, 콘크리트 통
    box(A, "wood", 66.3, 71.7, 0.7, 0.95, -185.6, -185.1); box(A, "wood", 66.3, 71.7, 0.7, 0.95, -180.9, -180.4)
    y = 0.95
    for k in range(5):
        dx = rng.uniform(-0.15, 0.15); dz = rng.uniform(-0.15, 0.15)
        box(A, "plank", 66.2 + dx, 71.8 + dx, y, y + 0.22, -185.8 + dz, -180.2 + dz)
        y += 0.24 if k < 4 else 0
    ybs = y + 0.22
    ybox(A, "plank", 69.0, -183.0, 7.0, 4.8, ybs, ybs + 0.08, 2.6)
    drum(A, 86.8, 0.7, -186.6, 0.72, 2.9); drum(A, 88.3, 0.7, -186.0, 0.66, 2.9)
    bx0, bx1, by0, by1, bz0, bz1 = 74.0, 78.0, 0.7, 3.5, -176.0, -172.0
    box(A, "steel", bx0, bx1, by0, by0 + 0.12, bz0, bz1)
    for (a0, a1, c0, c1) in ((bx0, bx1, bz0, bz0 + 0.1), (bx0, bx1, bz1 - 0.1, bz1), (bx0, bx0 + 0.1, bz0 + 0.1, bz1 - 0.1),
                             (bx1 - 0.1, bx1, bz0 + 0.1, bz1 - 0.1)):
        box(A, "steel", a0, a1, by0 + 0.12, by1, c0, c1)
    box(A, "conc", bx0 + 0.1, bx1 - 0.1, by0 + 0.12, 2.4, bz0 + 0.1, bz1 - 0.1)
    # 2층: 작업대·블록 더미·외바퀴 수레
    y2 = LV[1]
    for sx in (68.6, 73.4):                                            # 받침 다리 (A 자)
        for sz in (-213.7, -211.3):
            box(A, "wood", sx - 0.12, sx + 0.12, y2, y2 + 2.8, sz - 0.12, sz + 0.12)
        box(A, "wood", sx - 0.12, sx + 0.12, y2 + 1.0, y2 + 1.2, -213.58, -211.42)
    box(A, "plank", 68.0, 74.0, y2 + 2.8, y2 + 3.0, -214.0, -211.0)
    box(A, "dark", 70.2, 71.4, y2 + 3.0, y2 + 3.45, -213.0, -212.2)
    pallet(80.2, 85.8, y2, -223.8, -219.2)
    for layer in range(3):
        yb_ = y2 + 0.4 + layer * 0.8
        for ix in range(4):
            for iz in range(3):
                if layer == 2 and (ix, iz) in ((3, 0), (3, 1), (2, 0), (0, 2)):
                    continue
                cx = 80.9 + ix * 1.35; cz = -223.2 + iz * 1.45
                box(A, "conc", cx - 0.62, cx + 0.62, yb_, yb_ + 0.76, cz - 0.68, cz + 0.68)
    # 외바퀴 수레 (바퀴 앞 = 북쪽 −z)
    prism(A, "steel", [(-1.0, 0.0), (1.0, 0.0), (1.2, 0.9), (-1.2, 0.9)], lambda a, b, t: (64.25 + t, y2 + 1.0 + b, -203.0 + a),
          -0.9, 0.9, (1, 0, 0))
    lathe(A, [(0.0, -0.12, "dark"), (0.55, -0.12, "dark"), (0.55, 0.12, "dark"), (0.0, 0.12, None)], rot_to((1, 0, 0)),
          (64.25, y2 + 0.55, -204.4), 10)
    for sx in (63.6, 64.9):
        bar(A, "steel", (sx, y2 + 0.93, -204.3), (sx, y2 + 0.93, -200.95), 0.1, 0.1)
        bar(A, "steel", (sx, y2, -201.9), (sx, y2 + 0.88, -201.9), 0.1, 0.1)
    # 언덕 → 2층 판 (도랑 위)
    for k, (bx0, bx1) in enumerate(((64.0, 64.95), (65.0, 65.95), (66.05, 67.0), (67.05, 68.0))):
        box(A, "plank", bx0, bx1, LV[1] - 0.3, LV[1], -239.5 + rng.uniform(0, 0.3), ZNE2)


# ---------------- 쓰러진 타워 크레인 ----------------
def truss(A, rng, path, chords, faces, panel, rch, rw, skip=(), torn=None, mat="crane", tw0=0.0):
    """path(i, t) → 줄 i 의 점 (t = 0..L). chords = 줄 수, faces = 면 (i, j) 목록. torn = {i: (t0, t1)} 줄마다 범위."""
    rng_ = torn or {}
    for i in range(chords):
        t0, t1 = rng_.get(i, (tw0, path.L))
        n = max(2, int((t1 - t0) / 1.0) + 1)
        tube_path(A, mat, [path(i, t0 + (t1 - t0) * k / n) for k in range(n + 1)], rch, seg=8)
    nodes = []
    t = tw0
    while t <= path.L - panel * 0.3:
        nodes.append(t); t += panel
    def strut(i, ti, j, tj):
        a, b = path(i, ti), path(j, tj)
        d = (b - a).normalized()
        def trim(k, tk, p, sg):
            ax = (path(k, tk + 0.05) - path(k, tk - 0.05)).normalized()
            sphi = max(0.25, math.sqrt(max(0.0, 1 - d.dot(ax) ** 2)))
            cphi = abs(d.dot(ax))
            return p + d * sg * (rch / sphi + rw * cphi / sphi + 0.012)
        a2, b2 = trim(i, ti, a, 1), trim(j, tj, b, -1)
        if (b2 - a2).dot(d) > 0.15:
            tube(A, mat, a2, b2, rw, seg=6)
    for fi, (i, j) in enumerate(faces):
        for k, tk in enumerate(nodes):
            ok = all(rng_.get(c, (tw0, path.L))[0] <= tk <= rng_.get(c, (tw0, path.L))[1] for c in (i, j))
            if ok and ("h", fi, k) not in skip:
                strut(i, tk, j, tk)
            if k + 1 < len(nodes):
                t1 = nodes[k + 1]
                ok = all(rng_.get(c, (tw0, path.L))[0] <= tt <= rng_.get(c, (tw0, path.L))[1] for c in (i, j) for tt in (tk, t1))
                if ok and ("d", fi, k) not in skip:
                    dl = 2 * rw + 0.05
                    if (k + fi) % 2:
                        strut(i, tk + dl, j, t1 - dl)
                    else:
                        strut(j, tk + dl, i, t1 - dl)


class Path:
    def __init__(self, O, U, S, T, offs, L, bow=None):
        self.O, self.U, self.S, self.T, self.offs, self.L, self.bow = V(O), V(U).normalized(), V(S), V(T), offs, L, bow

    def __call__(self, i, t):
        a, b = self.offs[i]
        p = self.O + self.U * t + self.S * a + self.T * b
        if self.bow:
            p = p + self.bow(t)
        return p


def crane(A, rng, D):
    g = lambda k: D[k]
    # 받침 + 앵커
    _, c, *_ , s = g("Base")
    box(A, "conc", c.x - 4, c.x + 4, c.y - 1, c.y + 1, c.z - 4, c.z + 4)
    yb = c.y + 1
    for dx in (-1.85, 1.85):
        for dz in (-1.85, 1.85):
            box(A, "steel", c.x + dx - 0.45, c.x + dx + 0.45, yb, yb + 0.12, c.z + dz - 0.45, c.z + dz + 0.45)
            for ax_ in (-0.3, 0.3):
                tube(A, "steel", (c.x + dx + ax_, yb + 0.12, c.z + dz + 0.3), (c.x + dx + ax_, yb + 0.35, c.z + dz + 0.3), 0.06, seg=6)
    # 아래 마스트 (y 20.56 → 50, 서쪽 줄 2 개는 위 토막으로 휘어 이어지고 동쪽 2 개는 찢김)
    ofs = [(-1.85, -1.85), (1.85, -1.85), (1.85, 1.85), (-1.85, 1.85)]          # (x, z)
    base_y = yb + 0.12
    LM = 50.0 - base_y
    PL = Path((66, base_y, -262), (0, 1, 0), (1, 0, 0), (0, 0, 1), ofs, LM)
    torn = {0: (0.0, LM), 3: (0.0, LM), 1: (0.0, LM + 0.6), 2: (0.0, LM - 0.7)}
    truss(A, rng, PL, 4, [(0, 1), (1, 2), (2, 3), (3, 0)], (LM - 0.35) / 10, 0.16, 0.07, torn=torn, tw0=0.35,
          skip={("d", 1, 9), ("h", 1, 9)})
    # 찢긴 동쪽 줄 끝: 서쪽으로 말림
    for i, top in ((1, LM + 0.6), (2, LM - 0.7)):
        p = PL(i, top)
        tube_path(A, "crane", [p + V((0, 0.01, 0)), p + V((0, 0.3, 0)), p + V((-0.25, 0.75, 0)), p + V((-0.75, 1.0, 0.1))], 0.16,
                  seg=8, caps=(True, True))
    # 위 토막 (꺾인 곳 → 머리): MastUpper 축
    _, cu, Xu, Yu, Zu, su = g("MastUpper")
    top_end = cu + Zu * (su.z / 2)                   # 꺾인 쪽 (63.5, 51.5)
    U = -Zu; S = Yu; T = Xu
    LU = su.z
    bow = lambda t: S * (-0.35 * math.sin(math.pi * t / LU))
    _, cs, Xs, Ys, Zs, ss = g("Slewing")
    LE = ((top_end - cs).dot(Ys) - (ss.y / 2 - 0.25) - 0.5 - 0.3) / (-U.dot(Ys))
    PU = Path(top_end, U, S, T, [(-1.85, -1.85), (1.85, -1.85), (1.85, 1.85), (-1.85, 1.85)], LE, bow)
    t0 = 2.4
    truss(A, rng, PU, 4, [(0, 1), (1, 2), (2, 3), (3, 0)], (LE - t0) / 13, 0.16, 0.07, tw0=t0,
          skip={("d", 0, 4), ("d", 2, 7), ("h", 2, 8), ("d", 3, 11)})
    # 꺾인 곳 이음: 아래 서쪽 줄 → 위 토막 −S 줄 (구부러진 고리)
    for (il, iu) in ((0, 3), (3, 0)):
        a = PL(il, LM); b = PU(iu, t0)
        m1 = a + V((0, 0.4, 0)); m3 = b - U * 0.35
        m2 = (m1 + m3) / 2 + V((-0.3, 0.3, 0))
        tube_path(A, "crane", [a + V((0, 0.01, 0)), m1, m2, m3, b - U * 0.01], 0.16, seg=8, caps=(True, True))
    # 위 토막 +S 줄의 찢긴 시작: 짧게 말린 끝
    for iu in (1, 2):
        b = PU(iu, t0)
        tube_path(A, "crane", [b - U * 0.01, b - U * 0.3, b - U * 0.75 + S * 0.3, b - U * 0.95 + S * 0.75], 0.16, seg=8)
    # 머리: 회전부 판 + 고리, 운전실(찌그러짐), 꼭대기 (부러져 누움)
    obox(A, "crane", cs, Xs, Ys, Zs, ss.x / 2, ss.y / 2 - 0.25, ss.z / 2)
    lathe(A, [(0.0, 0.0, "steel"), (2.3, 0.0, "steel"), (2.3, 0.5, "steel"), (0.0, 0.5, None)], rot_to(Ys), cs + Ys * (ss.y / 2 - 0.25), 16)
    _, cc, Xc, Yc, Zc, sc = g("Cab")
    cc = cc + V((0, 0.5, 0.7))                                         # 회전부와 안 겹치게 남쪽으로, 모서리가 도로에 덜 묻히게 위로
    hx_, hy_, hz_ = sc.x / 2, sc.y / 2, sc.z / 2
    prof = [(-hz_, -hy_), (hz_, -hy_), (hz_, hy_ * 0.35), (hz_ * 0.45, hy_), (-hz_ * 0.2, hy_ * 0.86), (-hz_, hy_ * 0.92)]
    P = lambda a, b, t: tuple(cc + Zc * a + Yc * b + Xc * t)
    prism(A, {"*": "cab", 2: "cab"}, prof, P, -hx_, hx_, tuple(Xc))
    # 창: 앞(+Z) 면 일부 + 옆 창 (0.06 띄움), 깨진 곳은 dark
    fr = cc + Zc * (hz_ + 0.06)
    A.face("dark", [tuple(fr + Xc * a + Yc * b) for a, b in ((-hx_ + 0.3, -hy_ + 1.6), (hx_ - 0.3, -hy_ + 1.6), (hx_ - 0.3, hy_ * 0.3), (-hx_ + 0.3, hy_ * 0.3))], tuple(Zc))
    A.face("glass", [tuple(fr + Zc * 0.06 + Xc * a + Yc * b) for a, b in ((-hx_ + 0.3, -hy_ + 1.6), (0.2, -hy_ + 1.6), (-hx_ + 0.3, 0.2))], tuple(Zc))
    for sgn in (1, -1):
        sd = cc + Xc * sgn * (hx_ + 0.06)
        q = [(-hz_ + 0.35, -hy_ * 0.15), (hz_ - 0.35, -hy_ * 0.15), (hz_ - 0.35, hy_ * 0.3), (-hz_ + 0.35, hy_ * 0.7)]
        A.face("dark", [tuple(sd + Zc * a + Yc * b) for a, b in q], tuple(Xc * sgn))
        sh = [(-hz_ + 0.5, -hy_ * 0.1), (0.3 * sgn, -hy_ * 0.1), (-hz_ + 0.5, hy_ * 0.45)]
        A.face("glass", [tuple(sd + Xc * sgn * 0.06 + Zc * a + Yc * b) for a, b in sh], tuple(Xc * sgn))
        for zz in (-hz_ + 0.35, hz_ - 0.35):                         # 창틀 기둥 (0.12 튀어나옴)
            obox(A, "cab", sd + Xc * sgn * 0.06 + Zc * zz + Yc * (hy_ * 0.15), Zc, Yc, Xc, 0.08, hy_ * 0.47, 0.06)
    for k, (a0, a1) in enumerate(((-hz_ + 0.3, -0.1), (0.1, hz_ - 0.3))):  # 뒤 (-Z) 창 2
        bk = cc - Zc * (hz_ + 0.06)
        A.face("dark", [tuple(bk + Xc * a + Yc * b) for a, b in ((a0 * 0.9, -hy_ * 0.1), (a1 * 0.9, -hy_ * 0.1), (a1 * 0.9, hy_ * 0.7), (a0 * 0.9, hy_ * 0.7))], tuple(-Zc))
    # 꼭대기 (2×2 격자, 부러진 끝)
    _, ca, Xa, Ya, Za, sa = g("Apex")
    PA = Path(ca - Za * (sa.z / 2), Za, Xa, Ya, [(-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8)], sa.z)
    truss(A, rng, PA, 4, [(0, 1), (1, 2), (2, 3), (3, 0)], sa.z / 5, 0.12, 0.05, torn={2: (0.0, sa.z - 1.4), 1: (0.0, sa.z - 0.5)})
    # 팔 세 토막 (삼각 트러스, 밑 줄 2 + 위 줄 1), 토막 끝 찢김
    tri = [(-1.3, -1.3), (1.3, -1.3), (0.0, 1.3)]
    for k, nm in enumerate(("Jib1", "Jib2", "Jib3")):
        _, cj, Xj, Yj, Zj, sj = g(nm)
        cj = cj + V((0, 0.22, 0))                                      # 블록아웃 상자는 도로에 0.3 까지 묻혀 있었음
        L = sj.z
        PJ = Path(cj + Zj * (L / 2), -Zj, Xj, Yj, tri, L)
        torn = {0: (0.0, L - rng.uniform(0, 0.8)), 1: (rng.uniform(0, 0.5), L), 2: (0.4, L - 0.9)}
        if k == 2:
            torn = {0: (0.0, L), 1: (0.6, L), 2: (0.0, L - 0.3)}
        truss(A, rng, PJ, 3, [(0, 1), (1, 2), (2, 0)], 2.4, 0.18, 0.07, torn=torn,
              skip={("d", 1, 2)} if k == 0 else ({("d", 2, 4), ("h", 2, 5)} if k == 1 else set()))
        if k < 2:                                                      # 찢긴 끝에 휜 위 줄
            p = PJ(2, L - 0.9); Uj = -Zj
            tube_path(A, "crane", [p + Uj * 0.01, p + Uj * 0.3, p + Uj * 0.7 - Yj * 0.4, p + Uj * 0.9 - Yj * 1.2 + Xj * 0.3], 0.18, seg=8)
    # 트롤리 (팔 위에 걸림), 줄
    _, ct, Xt, Yt, Zt, st = g("Trolley")
    ct = ct + V((0, 0.22, 0))
    obox(A, "steel", ct + Yt * 0.2, Xt, Yt, Zt, st.x / 2, st.y / 2 - 0.15, st.z / 2)
    wb = ct + Yt * (0.2 - (st.y / 2 - 0.15) + 0.3)
    for sx in (1, -1):
        for sz in (0.8, -0.8):
            c0 = wb + Xt * sx * (st.x / 2 + 0.01) + Zt * sz
            tube(A, "dark", c0, c0 + Xt * sx * 0.15, 0.26, seg=10)
    for nm, r_ in (("TieFront", 0.09), ("TieBack", 0.09), ("HookCable", 0.1)):
        _, cx_, X_, Y_, Z_, s_ = g(nm)
        a, b = cx_ - Z_ * (s_.z / 2), cx_ + Z_ * (s_.z / 2)
        if nm == "TieFront":                                           # 회전부 밑·아스팔트 조각을 피해 두 토막 (끊긴 줄)
            at = lambda x: a + (b - a) * ((x - a.x) / (b.x - a.x))
            tube(A, "dark", at(30.8), at(14.0), r_, seg=6); tube(A, "dark", at(10.0), at(max(min(a.x, b.x), 2.0)), r_, seg=6)
            continue
        tube(A, "dark", a, b, r_, seg=6)
    # 매달렸던 H 빔 3
    # 도로 (오르막, 평면) — Studio 레이캐스트 세 점으로 맞춤. 빔은 도로 경사를 따라 누움 (블록아웃 상자는 수평이라 한쪽 끝이 1.6 묻혔음)
    R3 = [V((20.91, 15.466, -256.44)), V((11.09, 13.561, -249.56)), V((24.64, 12.839, -246.95))]
    nr = (R3[1] - R3[0]).cross(R3[2] - R3[0]).normalized()
    if nr.y < 0:
        nr = -nr
    road = lambda x, z: R3[0].y - (nr.x * (x - R3[0].x) + nr.z * (z - R3[0].z)) / nr.y
    ends = {}
    for nm in ("Load1", "Load2", "Load3"):
        _, cl, Xl, Yl, Zl, sl = g(nm)
        ends[nm] = (V((cl.x, 0, cl.z)) - Xl * (sl.x / 2), V((cl.x, 0, cl.z)) + Xl * (sl.x / 2))
    for nm in ("Load2", "Load3"):
        e0, e1 = ends[nm]
        hbeam(A, "steel", V((e0.x, road(e0.x, e0.z) + 0.64, e0.z)), V((e1.x, road(e1.x, e1.z) + 0.64, e1.z)), 1.2, 1.0, up=tuple(nr))
    # Load1: 한 끝은 도로, 가운데는 Load2 위에 걸침
    (p0, p1), (q0, q1) = ends["Load1"], ends["Load2"]
    d1, d2 = p1 - p0, q1 - q0
    den = d1.x * d2.z - d1.z * d2.x
    t = ((q0.x - p0.x) * d2.z - (q0.z - p0.z) * d2.x) / den
    C = p0 + d1 * t
    hC = road(C.x, C.z) + 0.64 + 1.2 + 0.2
    for E, O in ((p0, p1), (p1, p0)) if t > 0.5 else ((p1, p0), (p0, p1)):
        yE = road(E.x, E.z) + 0.64
        yO = yE + (hC - yE) * (O - E).length / (C - E).length
        if yO >= road(O.x, O.z) + 0.64:
            hbeam(A, "steel", V((E.x, yE, E.z)), V((O.x, yO, O.z)), 1.2, 1.0)
            break
    # 깨진 아스팔트 조각
    for nm in ("Chunk1", "Chunk2", "Chunk3"):
        _, ck, Xk, Yk, Zk, sk = g(nm)
        chunk(A, "asphalt", rng, ck, Xk, Yk, Zk, sk.x / 2, sk.y / 2 * 0.7, sk.z / 2, n=10)
    # 뒤팔 (사각 격자 3×2) + 균형추 3
    _, cj, Xj, Yj, Zj, sj = g("CounterJib")
    PC = Path(cj + Zj * (sj.z / 2), -Zj, Xj, Yj, [(-1.3, -0.8), (1.3, -0.8), (1.3, 0.8), (-1.3, 0.8)], sj.z)
    truss(A, rng, PC, 4, [(0, 1), (1, 2), (2, 3), (3, 0)], sj.z / 6, 0.15, 0.06)
    for nm in ("CounterWeight1", "CounterWeight2", "CounterWeight3"):
        _, cw, Xw, Yw, Zw, sw = g(nm)
        hx2, hy2, hz2 = sw.x / 2, sw.y / 2, sw.z / 2
        ch_ = 0.15
        prof = [(-hx2 + ch_, -hy2), (hx2 - ch_, -hy2), (hx2, -hy2 + ch_), (hx2, hy2 - ch_), (hx2 - ch_, hy2), (-hx2 + ch_, hy2),
                (-hx2, hy2 - ch_), (-hx2, -hy2 + ch_)]
        prism(A, "conc", prof, lambda a, b, t: tuple(cw + Xw * a + Yw * b + Zw * t), -hz2, hz2, tuple(Zw))
        for lx in (-1.4, 1.4):
            p = cw + Xw * lx + Yw * hy2
            tube_path(A, "steel", [p - Zw * 0.35, p - Zw * 0.35 + Yw * 0.35, p + Zw * 0.35 + Yw * 0.35, p + Zw * 0.35], 0.06, seg=6)


# ---------------- 만들기 ----------------
SPLIT = True                     # 검사 때는 False (한 상자 면이 두 메시로 갈려 가짜 겹침이 나옴)
def _split(A):
    for mat in list(A.m.keys()):
        vs, fs, us = A.m[mat]
        tris = sum(len(f) - 2 for f in fs)
        if tris > 15000:
            parts = int(math.ceil(tris / 14000.0))
            key = lambda f: sum(vs[i].x for i in f) / len(f)
            order = sorted(range(len(fs)), key=lambda k: key(fs[k]))
            chunks = [order[k * len(order) // parts:(k + 1) * len(order) // parts] for k in range(parts)]
            for n, ch in enumerate(chunks):
                nm = mat if n == 0 else "%s%d" % (mat, n + 1)
                remap, nv, nf = {}, [], []
                for k in ch:                                           # 쓰는 꼭짓점만 (떠 있는 점이 크기·가운데를 바꾸지 않게)
                    f2 = []
                    for vi in fs[k]:
                        if vi not in remap:
                            remap[vi] = len(nv); nv.append(vs[vi])
                        f2.append(remap[vi])
                    nf.append(f2)
                A.m[nm] = (nv, nf, [us[k] for k in ch])
                RGB[nm] = RGB[mat]; UVSC[nm] = UVSC.get(mat, (4.0, 4.0))


def build_steelframe(seed=17):
    D, G = load_dump()
    GY.clear()
    for k, v in G.items():
        if k.startswith("Col_"):
            _, xs_, zs_ = k.split("_"); x = int(xs_); zi = int(zs_)
            z = next(zz for zz in ZS if int(-zz) == zi)
            GY[(x, z)] = v
    col = _col("SteelFrame")
    rep = []
    A = Acc("SFB", ORIGINS["SFB"]); rng = random.Random(seed)
    slabs(A)
    columns(A, rng)
    beams(A, rng)
    decks(A)
    rebar_edges(A, rng)
    collapse(A, rng)
    stair(A, rng)
    scaffold(A, rng, G)
    net(A, rng)
    fences(A, rng, D)
    yard(A, rng)
    cb = cull_hidden(A) if CULL else 0
    if SPLIT:
        _split(A)
    rep += A.finish(col)
    A = Acc("SFC", ORIGINS["SFC"]); rng = random.Random(seed + 1)
    crane(A, rng, D)
    cc = cull_hidden(A) if CULL else 0
    if SPLIT:
        _split(A)
    rep += A.finish(col)
    tot = sum(t for _, t in rep)
    return "tris %d, max %d, culled %d/%d | %s" % (tot, max(t for _, t in rep), cb, cc, ", ".join("%s %d" % r for r in rep))


def export_steelframe():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obs = [o for o in bpy.data.collections["SteelFrame"].objects if o.type == 'MESH']
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SteelFrame.fbx"), use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, use_triangles=True, add_leaf_bones=False, bake_anim=False)
    centers = {}
    for o in obs:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        centers[o.name] = [round(-c.x, 4), round(c.z, 4), round(c.y, 4)]
    json.dump(centers, open(os.path.join(OUT, "SteelFrame_centers.json"), "w"), indent=1)
    return "fbx %d objects" % len(obs)
