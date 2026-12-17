# 경찰서 (Town2 남서 시내) 수치 한 곳 모음 (2026-12-17, docs/zones/Town_이어서할일.md ⑦-18)
#   python scripts/police_layout.py  → exports/town2_police.lua (Studio 상자 모형 = 나중에 투명 충돌) + 소품 겹침 검사
#   Blender 빌드(scripts/police_build.py)도 이 파일의 WALLS·SLABS·PROPS 를 그대로 씀 → 메시와 충돌이 어긋나지 않음.
# 좌표는 전부 월드 (x 동쪽+, y 위, z 남쪽+). 정면 = 동쪽(서쪽 길 x −440), 북쪽 = 상가 뒤 공터, 남쪽 = 맵 끝.
import math, os, json

G = 0.5                                  # 땅
ASP, PAV, WLK = 0.9, 0.95, 1.1           # 아스팔트 / 마당 콘크리트 / 앞 보도
F1, FH, TH = 2.1, 16.0, 1.2
F2, F3, R = F1 + FH, F1 + 2 * FH, F1 + 3 * FH         # 18.1, 34.1, 50.1 (2026-12-17 키움: 3층)
X0, X1, Z0, Z1 = -702.0, -570.0, -898.0, -842.0       # 남쪽 동(처음 지은 본관). Z0 = 옛 북쪽 바깥면 → 이제 북관과 사이 안벽 줄
ZN = -942.0                              # 새 북쪽 바깥면 (2026-12-17 키움: 깊이 56 → 100, 북쪽 공터로)
T, I = 1.2, 0.8                          # 바깥벽·안벽 두께
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
IZN = ZN + T
NCN, NCS = -925.0, -914.0                # 북관 복도 벽 가운데 z
HW0, HW1 = -611.6, -606.4                # 남쪽 동 → 북관 통로 (x −612 벽과 −606 벽 사이, 층마다)
PARA = 3.0
CN, CS = -875.4, -864.6                  # 복도 벽 가운데 z
BAYS = [-576.0 - 12 * k for k in range(11)]           # 창 가운데 x
VOID = (-596.0, IX1, -888.2, -852.0)     # 로비 뚫린 곳
# 무너진 지붕판 경사로: 윗 모서리 x = RTOP (y R), 동쪽으로 내려와 F2 바닥에 닿음
RHOLE = (-696.0, -670.0, -863.0, IZ1)
RL = 28.0
RZ0, RZ1 = -862.4, -844.4
A = 0.5
for _ in range(60):
    A = math.asin((FH - TH * math.cos(A)) / RL)
RTOP = RHOLE[0]
RAMP_END = RTOP + RL * math.cos(A)
RAMP_ENDY = R - RL * math.sin(A)
WEDGE = 2.2
# 차고
GX0, GX1, GZ0, GZ1, GR = -790.0, -738.0, -898.0, -858.0, 19.0
GBAY = [(-896.4, -885.4), (-883.5, -872.5), (-870.6, -859.6)]
GH = 12.5
# 정면 현관
PX, PZ0, PZ1 = -558.5, -883.0, -857.0    # 현관 단 동쪽 끝, 북·남
CANY = 15.2                              # 지붕 윗면
DOOR_H = 9.4

WALLS, SLABS, STAIRS, EXTRA, PROPS = [], [], [], [], []


def W(name, axis, t, a0, a1, y0, y1, th, mat, ops=()):
    """axis 'x' = x 를 따라가는 벽(z=t), 'z' = z 를 따라가는 벽(x=t). ops = [(u0,u1,y0,y1,종류,옵션)]"""
    WALLS.append(dict(name=name, ax=axis, t=t, a0=a0, a1=a1, y0=y0, y1=y1, th=th, mat=mat,
                      ops=sorted([(min(o[0], o[1]), max(o[0], o[1])) + tuple(o[2:]) for o in ops])))


def door(u0, u1, f, h=DOOR_H, **k):
    return (u0, u1, f, f + h, "door", k)


def win(c, f, st, w=3.0, lo=3.4, hi=11.2):
    """st: g 온전 / b 깨짐(지나갈 수 있음) / p 판자로 막음 / h 높고 작은 창살창"""
    return (c - w, c + w, f + lo, f + hi, "win", dict(st=st))


def rects(area, holes):
    """area(x0,x1,z0,z1) 에서 holes 를 뺀 사각형들."""
    xs = sorted({area[0], area[1]} | {min(max(v, area[0]), area[1]) for h in holes for v in h[:2]})
    out = []
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        cuts = sorted((max(h[2], area[2]), min(h[3], area[3])) for h in holes if h[0] < m < h[1])
        z = area[2]
        for c, d in cuts:
            if c > z + 1e-6:
                out.append([a, b, z, c])
            z = max(z, d)
        if z < area[3] - 1e-6:
            out.append([a, b, z, area[3]])
    merged = []
    for r in out:
        for m in merged:
            if abs(m[1] - r[0]) < 1e-6 and m[2] == r[2] and m[3] == r[3]:
                m[1] = r[1]; break
        else:
            merged.append(r)
    return merged


# ---------------- 바깥벽 ----------------
def _shell():
    hw = lambda c, f: win(c, f, "h", 1.6, 9.6, 12.2)
    cellwin = [hw(c, F1) for c in (-672, -684, -696)]
    zw = lambda z0, z1, f, st, lo=3.4, hi=11.2: (z0, z1, f + lo, f + hi, "win", dict(st=st))
    # 북쪽 (새 바깥면 ZN). 1층: 사격장(높은 창) · 장비실(북문) · 체력단련실 · 민원실
    n1 = [hw(c, F1) for c in (-696, -684, -672, -660)] + [door(-645.5, -638.5, F1, leaf="steel")] + \
         [win(c, F1, s) for c, s in zip((-624, -612, -600, -588, -576), "bgpgb")]
    W("북벽 1", "x", ZN + T / 2, X0, X1, G - 0.6, F2, T, "ext1", n1)
    W("북벽 2", "x", ZN + T / 2, X0, X1, F2, F3, T, "ext", [win(c, F2, s) for c, s in zip(BAYS, "gbgpgbggbgg")])
    W("북벽 3", "x", ZN + T / 2, X0, X1, F3, R, T, "ext", [win(c, F3, s) for c, s in zip(BAYS, "bggbgpgbggb")])
    # 남쪽
    g_s = [win(-576, F1, "b"), win(-588, F1, "p"), win(-600, F1, "g"), win(-612, F1, "p"), win(-624, F1, "b"), hw(-636, F1),
           door(-645.5, -640.5, F1, leaf="steel")] + cellwin
    W("남벽 1", "x", Z1 - T / 2, X0, X1, G - 0.6, F2, T, "ext1", g_s)
    W("남벽 2", "x", Z1 - T / 2, X0, X1, F2, F3, T, "ext", [win(c, F2, s) for c, s in zip(BAYS, "gbggbgpgbgg")])
    W("남벽 3", "x", Z1 - T / 2, -668.5, X1, F3, R, T, "ext", [win(c, F3, s) for c, s in zip(BAYS, "gpgbggbg")])
    W("남벽 3 서쪽", "x", Z1 - T / 2, X0, -695.5, F3, R, T, "ext")
    W("남벽 3 밑동", "x", Z1 - T / 2, -695.5, -668.5, F3, F3 + 2.6, T, "ext")
    # 동쪽 (정면). 북관: 민원실 창 · 북쪽 현관(복도 끝) · 당직실 창
    W("동벽 1", "z", X1 - T / 2, IZN, IZ1, G - 0.6, F2, T, "ext1",
      [zw(-936.0, -930.0, F1, "g"), door(-923.0, -917.0, F1, 10.4, leaf="glass2"), zw(-909.0, -903.0, F1, "b"),
       door(-875.0, -865.0, F1, 10.4, leaf="glass2"), (-882.5, -876.6, F1 + 0.9, F1 + 10.4, "win", dict(st="b")), (-863.4, -857.5, F1 + 0.9, F1 + 10.4, "win", dict(st="g")),
       zw(-853.5, -847.5, F1, "p")])
    W("동벽 2", "z", X1 - T / 2, IZN, IZ1, F2, F3, T, "ext",
      [zw(-936.0, -930.0, F2, "g"), zw(-922.5, -916.5, F2, "b"), zw(-909.0, -903.0, F2, "g"),
       (-882.0, -874.6, F2 + 1.4, F2 + 12.6, "win", dict(st="g")), (-873.4, -866.6, F2 + 1.4, F2 + 12.6, "win", dict(st="b")), (-865.4, -858.0, F2 + 1.4, F2 + 12.6, "win", dict(st="b")),
       (-851.0, -846.0, F2 + 3.4, F2 + 11.2, "win", dict(st="g"))])
    W("동벽 3", "z", X1 - T / 2, IZN, IZ1, F3, R, T, "ext",
      [zw(-936.0, -930.0, F3, "b"), zw(-922.5, -916.5, F3, "g"), zw(-909.0, -903.0, F3, "g"),
       zw(-891.0, -885.0, F3, "g"), zw(-873.4, -866.6, F3, "g"), zw(-860.0, -854.0, F3, "b"), (-851.0, -846.0, F3 + 3.4, F3 + 11.2, "win", dict(st="p"))])
    # 서쪽. 북관 1층: 사격장 막힘 · 비상문(복도 끝) · 압수품 창고 높은 창
    W("서벽 1", "z", X0 + T / 2, IZN, IZ1, G - 0.6, F2, T, "ext1",
      [door(-922.0, -917.0, F1, leaf="steel"), (-907.6, -904.4, F1 + 9.6, F1 + 12.2, "win", dict(st="h")), door(-873.0, -867.0, F1, leaf="steel")])
    W("서벽 2", "z", X0 + T / 2, IZN, IZ1, F2, F3, T, "ext",
      [zw(-936.0, -930.0, F2, "g"), zw(-909.0, -903.0, F2, "b"), zw(-891.0, -885.0, F2, "g"), zw(-873.0, -867.0, F2, "b")])
    W("서벽 3", "z", X0 + T / 2, IZN, IZ1, F3, R, T, "ext",
      [zw(-936.0, -930.0, F3, "b"), zw(-922.5, -916.5, F3, "g"), zw(-909.0, -903.0, F3, "g"), zw(-891.0, -885.0, F3, "p"), zw(-873.0, -867.0, F3, "g"),
       zw(-855.0, -849.0, F3, "b")])


# ---------------- 안벽 ----------------
def _inner():
    def iw(n, ax, t, a0, a1, f, ops=(), mat="plas"):
        W(n, ax, t, a0, a1, f, f + FH - TH, I, mat, ops)
    gap = lambda u0, u1, f, h=10.4: (u0, u1, f, f + h, "gap", {})
    nb, sb = (IZN, NCN - I / 2), (NCS + I / 2, Z0)            # 북관 북쪽 칸 / 남쪽 칸 z 범위
    # 옛 북벽 줄 (남쪽 동과 북관 사이, 두께 T) — 통로만 뚫음
    for f, k in ((F1, 1), (F2, 2), (F3, 3)):
        W("북관 경계벽 %d" % k, "x", Z0 + T / 2, IX0, IX1, f, f + FH - TH, T, "plas", [gap(HW0, HW1, f)])
        iw("통로 서벽 %d" % k, "z", -612.0, IZ0, CN - I / 2, f)               # 남쪽 동 안 통로 (복도 → 북관)
        iw("북관 통로 서벽 %d" % k, "z", -612.0, *sb, f)
        iw("북관 통로 동벽 %d" % k, "z", -606.0, *sb, f)
    # 1층 (남쪽 동)
    iw("로비 서벽", "z", -606.0, IZ0, IZ1, F1, [(-875.0, -865.0, F1, F1 + 11.4, "gap", {}), door(-849.5, -844.5, F1)], "plasB")
    iw("복도 북벽 1", "x", CN, -665.6, -606.4, F1, [door(-620, -615, F1, leaf="wood"), door(-645.5, -638.5, F1, leaf="cage"), gap(-663.5, -656.5, F1), gap(HW0, HW1, F1)])
    iw("복도 남벽 1", "x", CS, -665.6, -606.4, F1, [door(-628, -623, F1, leaf="wood"), door(-638, -633, F1), door(-662.5, -657.5, F1, leaf="vault")])
    iw("조사실 동벽", "z", -630.0, IZ0, CN - I / 2, F1)
    iw("증거실 서벽", "z", -654.0, IZ0, CN - I / 2, F1)
    iw("관찰실 벽", "x", -884.0, -629.6, -612.4, F1, [door(-628.5, -623.5, F1, leaf="wood"), (-621.0, -614.0, F1 + 3.6, F1 + 8.2, "win", dict(st="g", inner=1))])
    iw("순찰실 서벽", "z", -630.0, CS + I / 2, IZ1, F1)
    iw("탈의실 서벽", "z", -654.0, CS + I / 2, IZ1, F1)
    iw("유치장 동벽", "z", -666.0, IZ0, IZ1, F1, [(-873.5, -866.5, F1, F1 + 9.4, "door", dict(leaf="bars"))])
    for x in (-678.0, -690.0):
        iw("감방 칸막이 북", "z", x, IZ0, -882.0, F1)
        iw("감방 칸막이 남", "z", x, -858.0, IZ1, F1)
    # 1층 북관: 북쪽 칸 사격장 · 장비실 · 체력단련실 · 민원실 / 남쪽 칸 압수품 창고 · 화장실 · 기록실 · (통로) · 당직실
    iw("북관 복도 북벽 1", "x", NCN, IX0, IX1, F1, [door(-662, -657, F1, leaf="steel"), door(-636, -631, F1, leaf="cage"), door(-620, -615, F1, leaf="wood"), door(-600, -594, F1, leaf="wood")])
    iw("북관 복도 남벽 1", "x", NCS, IX0, IX1, F1, [door(-684, -679, F1, leaf="steel"), door(-660, -656, F1), door(-634, -629, F1, leaf="wood"), gap(HW0, HW1, F1),
                                                 door(-600, -595, F1, leaf="wood")])
    for x in (-654.0, -630.0, -606.0):
        iw("북관 1층 칸막이 북", "z", x, *nb, F1)
    for x in (-666.0, -642.0):
        iw("북관 1층 칸막이 남", "z", x, *sb, F1)
    # 2층 (남쪽 동)
    iw("회랑 서벽", "z", -606.0, IZ0, IZ1, F2, [(-875.0, -865.0, F2, F2 + 11.4, "gap", {})], "plasB")
    iw("복도 북벽 2", "x", CN, IX0, -606.4, F2, [door(-620, -615, F2, leaf="wood"), gap(HW0, HW1, F2), door(-642, -637, F2, leaf="wood"), gap(-663.5, -656.5, F2), door(-676, -671, F2, leaf="wood")])
    iw("복도 남벽 2", "x", CS, IX0, -606.4, F2, [door(-613, -608, F2, leaf="wood"), door(-636, -631, F2), door(-650, -645, F2, leaf="wood"), door(-684, -679, F2, leaf="wood")])
    iw("상황실 서벽", "z", -630.0, IZ0, CN - I / 2, F2)
    iw("휴게실 서벽", "z", -654.0, IZ0, CN - I / 2, F2)
    iw("계단실 서벽", "z", -666.0, IZ0, CN - I / 2, F2)
    iw("형사과 서벽", "z", -642.0, CS + I / 2, IZ1, F2)
    iw("서장실 서벽", "z", -666.0, CS + I / 2, IZ1, F2)
    # 2층 북관: 북쪽 칸 교통과 · 회의실 · 화장실 · 여성청소년과 / 남쪽 칸 전산실 · 탕비실 · 수사지원팀 · (통로) · 문서고
    iw("북관 복도 북벽 2", "x", NCN, IX0, IX1, F2, [door(-690, -685, F2, leaf="wood"), door(-662, -657, F2, leaf="wood"), door(-645, -640, F2, leaf="wood"), door(-620, -616, F2),
                                                 door(-596, -591, F2, leaf="wood")])
    iw("북관 복도 남벽 2", "x", NCS, IX0, IX1, F2, [door(-680, -675, F2, leaf="steel"), door(-656, -652, F2), door(-630, -625, F2, leaf="wood"), gap(HW0, HW1, F2),
                                                 door(-595, -590, F2, leaf="wood")])
    for x in (-654.0, -630.0, -606.0):
        iw("북관 2층 칸막이 북", "z", x, *nb, F2)
    for x in (-666.0, -642.0):
        iw("북관 2층 칸막이 남", "z", x, *sb, F2)
    # 3층 (남쪽 동): 북쪽 칸 교육실 · (계단) · 감찰실 · 회의실 · (통로) · 교통과 / 남쪽 칸 무너진 방 · 숙직실 · 생활안전과 · 전산실
    iw("복도 북벽 3", "x", CN, IX0, IX1, F3, [door(-676, -671, F3, leaf="wood"), gap(-663.5, -656.5, F3), door(-642, -637, F3, leaf="wood"), door(-620, -615, F3, leaf="wood"),
                                           gap(HW0, HW1, F3), door(-596, -591, F3, leaf="wood")])
    iw("복도 남벽 3", "x", CS, IX0, IX1, F3, [door(-656, -651, F3, leaf="wood"), door(-630, -625, F3), door(-615, -610, F3, leaf="wood"), door(-596, -591, F3, leaf="steel"),
                                           (-672.0, -666.6, F3, F3 + 10.4, "gap", {}), (-692.0, -679.0, F3 + 2.2, F3 + FH - TH, "hole", {})])
    for x in (-666.0, -654.0, -630.0, -606.0):
        iw("3층 칸막이 북", "z", x, IZ0, CN - I / 2, F3)
    for x in (-666.0, -642.0, -606.0):
        iw("3층 칸막이 남", "z", x, CS + I / 2, IZ1, F3)
    # 3층 북관: 북쪽 칸 강당 · 방송실 · 체력단련실 / 남쪽 칸 장비 창고 · 기록보관실 · (통로) · 샤워실
    iw("북관 복도 북벽 3", "x", NCN, IX0, IX1, F3, [door(-690, -684, F3, leaf="wood"), door(-650, -644, F3, leaf="wood"), door(-620, -616, F3, leaf="wood"), door(-596, -590, F3, leaf="wood")])
    iw("북관 복도 남벽 3", "x", NCS, IX0, IX1, F3, [door(-672, -667, F3, leaf="steel"), door(-636, -631, F3, leaf="wood"), gap(HW0, HW1, F3), door(-597, -593, F3)])
    for x in (-630.0, -606.0):
        iw("북관 3층 칸막이 북", "z", x, *nb, F3)
    iw("북관 3층 칸막이 남", "z", -654.0, *sb, F3)
    # 계단 머리집 (옥상)
    h = R + 11.0
    W("머리집 북", "x", Z0 + T / 2, -666.6, -653.4, R, h, T, "ext")
    W("머리집 동", "z", -654.0 + 0.1, Z0 + T, CN + 0.6, R, h, 1.0, "ext")
    W("머리집 서", "z", -666.0 - 0.1, Z0 + T, CN + 0.6, R, h, 1.0, "ext")
    W("머리집 남", "x", CN + 0.1, -665.6, -654.4, R, h, 1.0, "ext", [door(-663.0, -657.0, R, leaf="steel")])


# ---------------- 슬래브·난간턱 ----------------
def _slabs():
    stair_r = (-665.6, -654.4, IZ0, -879.5)
    SLABS.append(dict(name="1층 바닥", mat="floor1", y0=G - 0.6, y1=F1, r=[[IX0, IX1, IZN, IZ1]]))
    SLABS.append(dict(name="2층 바닥", mat="floor2", y0=F2 - TH, y1=F2, r=rects((IX0, IX1, IZN, IZ1), [VOID, (-602.0, IX1, IZ0, -888.2), stair_r])))
    SLABS.append(dict(name="3층 바닥", mat="floor2", y0=F3 - TH, y1=F3, r=rects((IX0, IX1, IZN, IZ1), [stair_r])))
    SLABS.append(dict(name="옥상", mat="roof", y0=R - TH, y1=R, r=rects((IX0, IX1, IZN, IZ1), [stair_r, RHOLE])))
    SLABS.append(dict(name="머리집 지붕", mat="roof", y0=R + 11.0, y1=R + 12.0, r=[[-667.2, -652.8, Z0 - 0.6, CN + 1.2]]))
    p = 0.8
    for (n, a) in (("북 턱", (X0, X1, ZN, ZN + p)), ("동 턱", (X1 - p, X1, ZN + p, Z1 - p)), ("서 턱", (X0, X0 + p, ZN + p, Z1 - p)), ("남 턱", (-668.5, X1, Z1 - p, Z1)), ("남 턱 서", (X0, -697.0, Z1 - p, Z1))):
        SLABS.append(dict(name=n, mat="para", y0=R, y1=R + PARA, r=[list(a)]))
    # 차고
    W("차고 북벽", "x", GZ0 + 0.5, GX0, GX1, G - 0.6, GR, 1.0, "ext1", [win(c, PAV, "b", 3.4, 8.6, 12.6) for c in (-780, -764, -748)])
    W("차고 남벽", "x", GZ1 - 0.5, GX0, GX1, G - 0.6, GR, 1.0, "ext1", [door(-745.5, -740.5, PAV, leaf="steel"), win(-764, PAV, "g", 3.4, 9.6, 13.0), win(-780, PAV, "b", 3.4, 9.6, 13.0)])
    W("차고 서벽", "z", GX0 + 0.5, GZ0 + 1, GZ1 - 1, G - 0.6, GR, 1.0, "ext1", [win(c, PAV, "g", 3.4, 8.6, 12.6) for c in (-888, -868)])
    W("차고 동벽", "z", GX1 - 0.5, GZ0 + 1, GZ1 - 1, G - 0.6, GR, 1.0, "ext1", [(a, b, PAV, PAV + GH, "bay", dict(st=s)) for (a, b), s in zip(GBAY, ("shut", "open", "torn"))])
    SLABS.append(dict(name="차고 바닥", mat="garage", y0=G - 0.6, y1=PAV, r=[[GX0 + 1, GX1 - 1, GZ0 + 1, GZ1 - 1]]))
    SLABS.append(dict(name="차고 지붕", mat="roof", y0=GR, y1=GR + 1.2, r=[[GX0 - 0.6, GX1 + 0.6, GZ0 - 0.6, GZ1 + 0.6]]))
    # 바깥 바닥
    SLABS.append(dict(name="마당", mat="yard", y0=G - 0.6, y1=PAV, r=[[GX1, X0, Z0, Z1], [GX0, GX1, GZ1, Z1]]))
    SLABS.append(dict(name="남쪽 진입로", mat="asph", y0=G - 0.6, y1=ASP, r=[[GX1, -557.0, Z1, -824.0]]))
    SLABS.append(dict(name="앞마당", mat="asph", y0=G - 0.6, y1=ASP, r=[[-557.0, -472.5, -950.0, -824.0]]))
    SLABS.append(dict(name="앞 보도", mat="walk", y0=G - 0.6, y1=WLK, r=[[X1, -557.0, -950.0, Z1]]))
    SLABS.append(dict(name="북쪽 띠", mat="walk", y0=G - 0.6, y1=0.8, r=[[GX0, X0, Z0 - 4.0, Z0], [X0 - 4.0, X1, ZN - 4.0, ZN]]))
    SLABS.append(dict(name="현관 단", mat="step", y0=WLK, y1=F1, r=[[X1, PX, PZ0, PZ1]]))
    SLABS.append(dict(name="현관 디딤", mat="step", y0=WLK, y1=(WLK + F1) / 2, r=[[PX, PX + 1.5, PZ0, PZ1]]))
    SLABS.append(dict(name="현관 지붕", mat="cano", y0=CANY - 1.6, y1=CANY, r=[[X1, PX + 0.5, PZ0 + 0.5, PZ1 - 0.5]]))
    for z in (PZ0 + 1.9, -874.6, -865.4, PZ1 - 1.9):
        EXTRA.append(("현관 기둥", "conc", PX - 1.5, (F1 + CANY - 1.6) / 2, z, 1.8, CANY - 1.6 - F1, 1.8, 0, 0, 0))
    # 뒷문 디딤 (마당·진입로·북쪽 띠 → 1층)
    for (n, r, y) in (("서문 디딤", [X0 - 2.6, X0, -874.0, -866.0], PAV), ("서문 디딤2", [X0 - 1.3, X0, -874.0, -866.0], PAV)):
        SLABS.append(dict(name=n, mat="step", y0=y, y1=y + (F1 - y) / 3 * (1 if n[-1] != "2" else 2), r=[r]))
    for (n, z0, z1) in (("북문 디딤", ZN - 2.6, ZN), ("북문 디딤2", ZN - 1.3, ZN)):
        SLABS.append(dict(name=n, mat="step", y0=0.8, y1=0.8 + (F1 - 0.8) / 3 * (1 if n[-1] != "2" else 2), r=[[-646.5, -637.5, z0, z1]]))
    for (n, z0, z1) in (("남문 디딤", Z1, Z1 + 2.6), ("남문 디딤2", Z1, Z1 + 1.3)):
        SLABS.append(dict(name=n, mat="step", y0=ASP, y1=ASP + (F1 - ASP) / 3 * (1 if n[-1] != "2" else 2), r=[[-646.5, -639.5, z0, z1]]))
    for (n, k) in (("북쪽 현관 디딤", 1), ("북쪽 현관 디딤2", 2)):          # 북관 동쪽 문 (보도 → 1층)
        SLABS.append(dict(name=n, mat="step", y0=WLK, y1=WLK + (F1 - WLK) / 3 * k, r=[[X1, X1 + 1.3 * (3 - k), -923.5, -916.5]]))
    for (n, k) in (("북서문 디딤", 1), ("북서문 디딤2", 2)):                # 북관 서쪽 비상문 (땅 → 1층)
        SLABS.append(dict(name=n, mat="step", y0=G, y1=G + (F1 - G) / 3 * k, r=[[X0 - 1.3 * (3 - k), X0, -922.5, -916.5]]))
    # 휠체어 경사로 (현관 남쪽, z 를 따라)
    L = 12.0
    EXTRA.append(("휠체어 경사로", "wedge", X1 + 3.6, (WLK + F1) / 2, PZ1 + L / 2, 5.2, F1 - WLK, L, 0, 180, 0))


# ---------------- 계단: (이름, 축, 방향, 시작 좌표, y0, 단 수, 단 높이, 디딤, 폭 범위) ----------------
def _stairs():
    r, t = 0.8, 1.35
    def fl(n, ax, d, s, y, w0, w1):
        STAIRS.append(dict(name=n, ax=ax, d=d, s=s, y=y, n=10, rise=r, tread=t, w0=w0, w1=w1))
    fl("중앙 계단 1", "x", -1, -574.5, F1, IZ0, -888.6)
    fl("중앙 계단 2", "x", -1, -589.85, F1 + 8, IZ0, -888.6)
    SLABS.append(dict(name="중앙 계단 참", mat="step", y0=F1 + 6.8, y1=F1 + 8, r=[[-589.85, -586.65, IZ0, -888.6]]))
    SLABS.append(dict(name="참 받침벽", mat="wallb", y0=F1, y1=F1 + 6.8, r=[[-588.8, -587.8, IZ0, -888.9]]))
    for f in (F1, F2, F3):
        fl("뒤 계단 오름", "z", -1, -879.5, f, -659.7, -654.4)
        fl("뒤 계단 돌아", "z", 1, -891.65, f + 8, -665.6, -660.3)
        SLABS.append(dict(name="뒤 계단 참", mat="step", y0=f + 6.8, y1=f + 8, r=[[-665.6, -654.4, IZ0, -891.65]]))
    for (x0, x1) in ((-660.3, -659.7),):
        for f in (F1, F2, F3):
            EXTRA.append(("계단 가운데 난간", "rail", (x0 + x1) / 2, f + 8 + 1.6, -886.0, 0.3, 3.2, 12.8, 0, 0, 0))   # ④: 참(z ≤ −891.65) 위까지 늘림 — 12.0 일 땐 참과 0.16 떠 있었음
        EXTRA.append(("계단 윗난간", "rail", -657.0, R + 1.75, -879.7, 5.2, 3.5, 0.3, 0, 0, 0))
        # (④ 뺌) 계단 윗난간 x −660 토막 (0.3×0.9) — 계단 구멍 위에 0.21 떠 있었음, 가운데 틈 0.6 이라 막을 필요 없음


def steps(s):
    """계단 단: (길이 방향 시작, 끝, 윗면 y). 마지막 단은 참·바닥이 대신함."""
    return [(s["s"] + s["d"] * s["tread"] * k, s["s"] + s["d"] * s["tread"] * (k + 1), s["y"] + s["rise"] * (k + 1)) for k in range(s["n"] - 1)]


# ---------------- 소품 ----------------
SIZE = {"desk": (7.0, 3.6, 3.3), "file": (1.9, 2.4, 5.2), "bunk": (8.6, 3.6, 7.4), "toilet": (1.8, 2.4, 2.6), "vend": (3.4, 2.8, 7.4), "gunrack": (6.0, 1.3, 7.6),
        "sofa": (7.0, 3.0, 3.4), "bookcase": (5.0, 1.5, 8.4), "podium": (2.4, 1.8, 4.0), "benchL": (7.0, 1.3, 1.6), "fridge": (2.8, 2.6, 7.0), "sinkunit": (8.0, 2.4, 3.3),
        "armchair": (3.2, 3.0, 3.4), "arch": (5.0, 1.4, 9.4), "ac": (7.0, 5.0, 5.0), "safe": (3.0, 2.8, 4.4), "tbench": (10.0, 3.0, 3.5), "tires": (3.2, 3.2, 3.6), "drum": (1.9, 1.9, 3.0),
        "copier": (3.4, 2.6, 3.9), "mast": (3.0, 3.0, 26.0), "gen": (6.0, 3.2, 4.2), "lockcage": (6.0, 2.2, 8.0), "cart": (3.0, 1.8, 3.2), "flag": (1.2, 1.2, 32.0), "sign": (14.0, 1.6, 5.4),
        "shower": (3.4, 3.4, 8.0), "evcounter": (8.0, 2.2, 3.8)}
NOCOL = ("chair", "board", "map", "paper", "tv", "fallchair", "screens")


def size(k, o):
    if k == "lockers": return (o.get("n", 3) * 2.2, 1.9, 8.2)
    if k == "seats": return (o.get("n", 4) * 2.1, 2.3, 3.7)
    if k == "rack": return (o.get("w", 6.0), 2.0, 8.6)
    if k == "table": return (o.get("w", 8.0), o.get("d", 3.6), 3.1)
    if k == "counter": return (o.get("w", 16.0), 2.8, 4.2)
    if k == "console": return (o.get("w", 9.0), 3.4, 3.4)
    if k == "crate": s = o.get("s", 2.0); return (s, s * 0.9, s * 0.75)
    if k in ("chair", "fallchair"): return (1.8, 1.8, 3.6)
    if k in ("board", "map", "screens", "tv"): return (o.get("w", 7.0), 0.3, 4.0)
    if k == "planter": return (o.get("w", 10.0), 4.0, 1.9)
    if k == "jersey": return (9.0, 2.2, 3.4)
    if k == "benchL" and "w" in o: return (o["w"], 1.3, 1.6)
    return SIZE[k]


def P(k, f, x, z, yaw=0, **o):
    """yaw 0 = 앞이 남쪽(+z), 90 = 동쪽(+x), 180 = 북쪽, −90 = 서쪽. (x, z) = 바닥 자리 가운데."""
    PROPS.append(dict(k=k, f=f, x=x, z=z, yaw=yaw, o=o))


def _props():
    a, b = F1, F2
    # --- 로비
    P("counter", a, -594.6, -857.0, 90, w=14.0); P("desk", a, -601.6, -859.4, 90); P("chair", a, -597.9, -859.0, -80)
    P("file", a, -604.2, -852.6, 90); P("file", a, -604.2, -854.6, 90)
    P("arch", a, -600.6, -870.0, 90)
    P("seats", a, -583.5, -880.2, 0, n=4); P("seats", a, -583.5, -876.6, 180, n=4)
    P("seats", a, -580.5, -845.0, 180, n=3)
    P("vend", a, -589.6, -845.0, 180); P("board", a, -603.0, -843.5, 180, w=4.0)
    P("crate", a, -575.2, -860.0, 12); P("crate", a, -575.6, -857.2, -20, s=1.5)
    # --- 관찰실·조사실
    P("table", a, -616.5, -881.2, 0, w=6.5, d=2.4); P("chair", a, -621.5, -880.5, 90); P("tv", a, -629.3, -880.0, 90, w=4.0)
    P("table", a, -616.0, -890.4, 0, w=6.0, d=3.4); P("chair", a, -616.5, -893.6, 0); P("fallchair", a, -614.4, -887.2, 150); P("file", a, -627.8, -894.2, 90)
    # --- 증거물 보관실
    for x in (-633.2, -637.4):
        P("rack", a, x, -889.4, 90, w=12.0)
    P("rack", a, -651.6, -889.4, 90, w=12.0); P("rack", a, -647.6, -889.4, 90, w=9.0)
    P("evcounter", a, -634.4, -878.0, 180); P("safe", a, -651.6, -878.2, 90)
    # --- 순찰대 사무실
    P("desk", a, -611.4, -858.8, 0); P("chair", a, -611.4, -855.8, 170); P("desk", a, -620.0, -858.8, 0); P("chair", a, -619.6, -855.6, 200)
    P("desk", a, -613.0, -849.6, 180); P("fallchair", a, -613.4, -853.0, 30); P("lockers", a, -628.3, -851.0, 90, n=5); P("board", a, -616.5, -863.9, 0, w=9.0)
    P("file", a, -622.2, -844.6, 180); P("file", a, -620.1, -844.6, 180); P("copier", a, -608.4, -861.9, 0)
    # --- 탈의실
    P("lockers", a, -631.7, -853.2, 90, n=6); P("lockers", a, -641.4, -856.4, 90, n=5); P("lockers", a, -643.5, -856.4, -90, n=5)
    P("benchL", a, -636.5, -853.6, 90); P("benchL", a, -648.6, -857.4, 90)
    P("shower", a, -651.7, -862.2, 90); P("shower", a, -651.7, -858.5, 90); P("shower", a, -651.7, -854.8, 90); P("sinkunit", a, -652.2, -848.2, 90, mb=0.20)
    # --- 무기고
    P("gunrack", a, -655.3, -858.6, -90); P("gunrack", a, -655.3, -851.8, -90); P("gunrack", a, -664.7, -851.8, 90); P("lockcage", a, -660.0, -844.6, 180)
    P("crate", a, -663.6, -846.8, 5, s=2.2); P("crate", a, -656.4, -846.6, -8, s=2.0)
    # --- 유치장
    for i, x in enumerate((-672.0, -684.0, -696.0)):
        wl = x + 12 / 2 - 0.5 if i else -666.5
        P("bunk", a, x - 3.6 if i < 2 else x - 2.9, -891.6 - 0.2, 90); P("toilet", a, x + 3.8, -895.2, 0)
        P("bunk", a, x - 3.6 if i < 2 else x - 2.9, -848.0, 90); P("toilet", a, x + 3.8, -844.8, 180)
    P("desk", a, -694.0, -862.6, 180); P("chair", a, -694.4, -865.8, 20); P("lockers", a, -699.7, -879.2, 90, n=2)
    P("benchL", a, -676.5, -881.0, 0, w=5.0)   # 창살 앞 서쪽으로 (④): 옛 −681, −878.6 은 가운데 감방 문을, 길이 7 은 동쪽 감방 들어가는 길(문짝 14 와 틈 3.9)을 막음
    # --- 2층 회랑
    P("seats", b, -604.2, -883.2, 90, n=3); P("file", b, -575.0, -844.6, 180); P("file", b, -577.2, -844.6, 180); P("desk", b, -586.0, -846.6, 180); P("chair", b, -586.6, -849.9, 15)
    P("planter", b, -603.4, -856.0, 90, w=7.0)
    # --- 상황실
    P("console", b, -621.0, -890.6, 180, w=12.0); P("chair", b, -624.0, -887.4, 170); P("chair", b, -618.0, -887.2, 200); P("screens", b, -621.0, -896.5, 0, w=12.0)
    P("console", b, -620.0, -882.6, 180, w=9.0); P("fallchair", b, -620.6, -879.6, 60); P("rack", b, -628.4, -889.0, 90, w=10.0); P("file", b, -614.0, -880.0, -90)
    # --- 휴게실
    P("table", b, -638.0, -886.4, 0, w=8.0, d=4.0); P("chair", b, -640.0, -889.8, 0); P("chair", b, -636.4, -883.0, 185); P("fallchair", b, -632.6, -889.4, 70)
    P("sinkunit", b, -644.6, -895.4, 0, mb=0.20); P("fridge", b, -651.9, -894.8, 90); P("vend", b, -651.9, -887.6, 90); P("vend", b, -651.9, -883.9, 90); P("sofa", b, -648.6, -878.0, 180)
    # --- 브리핑실
    P("podium", b, -698.0, -886.4, 90); P("board", b, -700.5, -880.2, 90, w=7.0)
    for x in (-690.0, -685.6, -681.2):
        P("seats", b, x, -890.6, -90, n=4); P("seats", b, x, -880.8, -90, n=4)
    P("table", b, -670.2, -893.6, 0, w=6.0, d=3.0)
    # --- 형사과
    for x in (-612.6, -624.4, -636.0):
        P("desk", b, x, -852.4, 0); P("desk", b, x, -856.1, 180)
        P("chair", b, x + 0.6, -849.4, 190); P("chair" if x != -624.4 else "fallchair", b, x - 0.6, -859.2, 12)
    for i in range(5):
        P("file", b, -616.6 - 2.1 * i, -844.5, 180)
    P("board", b, -641.3, -853.0, 90, w=10.0); P("copier", b, -639.4, -862.4, 0); P("file", b, -607.7, -845.6, -90)
    # --- 서장실
    P("desk", b, -657.0, -850.2, 180, boss=1); P("chair", b, -657.0, -846.9, 180); P("bookcase", b, -664.7, -848.0, 90); P("bookcase", b, -664.7, -853.6, 90)
    P("sofa", b, -650.2, -844.9, 180); P("table", b, -650.2, -849.4, 0, w=5.0, d=2.6); P("armchair", b, -645.2, -855.0, -90); P("safe", b, -664.0, -862.4, 90)
    P("map", b, -656.0, -863.9, 0, w=8.0)
    # --- 2층 기록실 (옛 무너진 방 자리)
    for x in (-698.6, -688.0, -678.0):
        P("rack", b, x, -853.0, 90, w=12.0)
    # --- 3층 교육실
    c = F3
    P("podium", c, -698.0, -886.4, 90); P("board", c, -700.5, -880.2, 90, w=7.0)
    for x in (-690.0, -685.6, -681.2):
        P("seats", c, x, -890.6, -90, n=4); P("seats", c, x, -880.8, -90, n=4)
    P("table", c, -670.2, -893.6, 0, w=6.0, d=3.0)
    # --- 3층 감찰실·회의실·교통과
    P("desk", c, -642.0, -890.0, 0); P("chair", c, -642.4, -886.8, 170); P("file", c, -652.4, -893.0, 90); P("file", c, -652.4, -890.9, 90)
    P("table", c, -621.0, -888.0, 0, w=10.0, d=4.0); P("chair", c, -624.0, -891.6, 0); P("chair", c, -618.0, -884.4, 180); P("fallchair", c, -627.6, -886.0, 80)
    P("desk", c, -598.0, -891.0, 0); P("desk", c, -586.0, -891.0, 0); P("desk", c, -598.0, -882.0, 180); P("desk", c, -586.0, -882.0, 180); P("file", c, -573.0, -894.0, -90)
    # --- 3층 숙직실·생활안전과·전산실
    P("bunk", c, -660.0, -845.2, 0); P("bunk", c, -648.0, -845.2, 0); P("table", c, -654.0, -855.0, 0, w=5.0, d=2.6)
    for x in (-634.0, -622.0):
        P("desk", c, x, -852.4, 0); P("desk", c, x, -856.1, 180)
    for i in range(4):
        P("file", c, -616.6 - 2.1 * i, -844.5, 180)
    for (x, z) in ((-596.0, -855.0), (-582.0, -855.0), (-596.0, -848.0), (-582.0, -848.0)):
        P("rack", c, x, z, 0, w=10.0)
    # --- 1층 북관
    P("counter", a, -664.0, -933.0, 90, w=12.0); P("board", a, -700.5, -933.0, 90, w=8.0); P("crate", a, -697.0, -928.6, 20)
    P("rack", a, -652.4, -933.0, 90, w=12.0); P("lockcage", a, -631.6, -933.0, 90); P("crate", a, -638.0, -929.4, 10)
    P("tbench", a, -624.0, -934.0, 0); P("rack", a, -614.0, -939.4, 0, w=8.0)
    P("counter", a, -588.0, -931.0, 0, w=16.0); P("desk", a, -595.0, -937.5, 180); P("desk", a, -581.0, -937.5, 180)
    P("rack", a, -692.0, -899.4, 0, w=14.0); P("rack", a, -676.0, -899.4, 0, w=14.0); P("crate", a, -694.0, -907.0, 15, s=2.4); P("crate", a, -690.4, -906.4, -10)
    for x in (-663.0, -660.0, -657.0):
        P("toilet", a, x, -899.4, 180)
    P("sinkunit", a, -648.0, -912.0, 0, mb=0.40)
    P("rack", a, -634.0, -899.4, 0, w=12.0); P("rack", a, -620.0, -899.4, 0, w=12.0); P("file", a, -614.0, -905.0, -90)
    P("bunk", a, -600.0, -900.0, 0); P("desk", a, -580.0, -906.0, 90); P("fridge", a, -572.6, -910.0, -90)
    # --- 2층 북관
    for x in (-694.0, -682.0, -670.0):
        P("desk", b, x, -936.0, 180); P("desk", b, x, -930.5, 0)
    P("file", b, -657.0, -939.0, 180); P("board", b, -700.5, -933.0, 90, w=8.0)
    P("table", b, -642.0, -933.0, 0, w=14.0, d=5.0); P("chair", b, -646.0, -936.6, 0); P("chair", b, -638.0, -929.4, 180)
    for x in (-627.0, -624.0, -621.0):
        P("toilet", b, x, -939.4, 0)
    P("sinkunit", b, -611.0, -927.0, 180, mb=0.40)
    P("desk", b, -596.0, -936.0, 180); P("desk", b, -584.0, -930.0, 0); P("sofa", b, -580.0, -938.8, 180)
    for (x, z) in ((-694.0, -906.0), (-682.0, -906.0), (-694.0, -900.0), (-682.0, -900.0)):
        P("rack", b, x, z, 0, w=10.0)
    P("console", b, -672.0, -900.0, 180, w=8.0)
    P("table", b, -654.0, -904.0, 0, w=6.0, d=3.4); P("fridge", b, -664.3, -900.0, 90); P("vend", b, -644.0, -900.0, -90)
    P("desk", b, -634.0, -903.0, 0); P("desk", b, -620.0, -903.0, 0)
    for (x, z) in ((-596.0, -900.0), (-582.0, -900.0), (-596.0, -907.0), (-582.0, -907.0)):
        P("rack", b, x, z, 0, w=12.0)
    # --- 3층 북관
    P("podium", c, -698.0, -933.0, 90); P("board", c, -700.5, -933.0, 90, w=10.0)
    for x in (-688.0, -683.0, -678.0, -673.0, -668.0, -663.0, -658.0, -653.0, -648.0, -643.0, -638.0):
        P("seats", c, x, -935.0, 90, n=4)
    P("console", c, -618.0, -937.0, 180, w=10.0); P("rack", c, -628.4, -933.0, 90, w=8.0)
    P("tbench", c, -594.0, -934.0, 0); P("tbench", c, -580.0, -934.0, 0); P("rack", c, -572.6, -931.0, 90, w=8.0)
    for x in (-694.0, -679.0, -664.0):
        P("rack", c, x, -900.0, 0, w=12.0)
    P("crate", c, -690.0, -908.0, 30, s=2.4)
    for x in (-650.0, -644.0, -638.0, -624.0, -618.0):
        P("rack", c, x, -905.0, 90, w=10.0)
    for x in (-601.0, -597.0, -593.0):
        P("shower", c, x, -899.9, 0)
    P("benchL", c, -585.0, -906.0, 0); P("lockers", c, -578.0, -899.2, 180, n=4)
    # --- 옥상
    P("ac", R, -620.0, -925.0, 0); P("ac", R, -600.0, -930.0, 90); P("crate", R, -650.0, -935.0, 25)
    P("ac", R, -590.0, -882.0, 0); P("ac", R, -600.0, -882.0, 0); P("mast", R, -640.0, -886.0, 0); P("ac", R, -620.0, -856.0, 90); P("gen", R, -690.0, -884.0, 0)
    P("crate", R, -576.0, -846.0, 8); P("table", R, -578.5, -852.6, 90, w=5.0, d=2.6); P("chair", R, -576.0, -852.6, -100)
    # --- 차고
    P("tbench", PAV, -781.6, -860.6, 180); P("rack", PAV, -787.8, -872.0, 90, w=10.0); P("rack", PAV, -787.8, -883.0, 90, w=10.0); P("tires", PAV, -786.6, -894.2, 20); P("tires", PAV, -782.8, -894.8, 0)
    P("drum", PAV, -778.6, -895.4); P("drum", PAV, -776.4, -894.8); P("cart", PAV, -768.0, -869.4, 25); P("tbench", PAV, -770.0, -895.2, 0)
    # --- 마당·앞마당
    P("gen", PAV, -735.0, -900.0 + 5.0, 0); P("jersey", ASP, -560.5 + 8, -836.0, 90); P("jersey", ASP, -531.0, -907.0, 8); P("jersey", ASP, -521.0, -906.4, -5)
    P("flag", WLK, -561.0, -895.0); P("flag", WLK, -561.0, -901.0); P("sign", ASP, -478.6, -892.0, 90); P("planter", WLK, -564.5, -848.5 + 0.0, 90, w=9.0) if False else None
    P("planter", WLK, -566.0, -890.6, 90, w=10.0)


# ---------------- 창살·난간·울타리 ----------------
BARS = []      # (축, t, a0, a1, y0, y1, 문 [(u0,u1,열림)])
RAILS = []     # (x0,z0,x1,z1,y)
FENCE = []     # (x0,z0,x1,z1)
RAMPRAIL = []


def _rails():
    doors = {-672.0: "open", -684.0: "open", -696.0: "open"}
    for zc in (-882.0, -858.0):
        BARS.append(dict(ax="x", t=zc, a0=IX0, a1=-666.4, y0=F1, y1=F1 + 11.0, posts=(-678.0, -690.0),
                         doors=[(c + 0.2, c + 4.8, "shut" if (c == -696.0 and zc == -858.0) else "open") for c in doors]))
    RAILS.extend([(-602.0, -888.4, VOID[0], -888.4, F2), (VOID[0] - 0.2, -888.0, VOID[0] - 0.2, VOID[3] + 0.4, F2), (VOID[0] + 0.2, VOID[3] + 0.2, IX1 - 0.1, VOID[3] + 0.2, F2)])
    FENCE.extend([(GX1, Z0 + 0.5, X0, Z0 + 0.5), (GX0 + 0.5, Z1 - 0.5, -724.0, Z1 - 0.5), (GX0 + 0.5, GZ1, GX0 + 0.5, Z1 - 1.0), (-706.0, Z1 - 0.5, X0, Z1 - 0.5)])


def build():
    for L in (WALLS, SLABS, STAIRS, EXTRA, PROPS, BARS, RAILS, FENCE):
        L.clear()
    _shell(); _inner(); _slabs(); _stairs(); _props(); _rails()


KEN = dict(x=(-788.6, -778.6, -768.6, -758.6), z0=GZ1 + 0.1, z1=-849.0, h=8.0)      # 견사 3칸


def wall_boxes(w):
    """벽 → 구멍을 뺀 상자 (u0,u1,y0,y1)."""
    out, u = [], w["a0"]
    for o in w["ops"]:
        if o[0] > u + 1e-6:
            out.append((u, o[0], w["y0"], w["y1"]))
        if o[2] > w["y0"] + 1e-6:
            out.append((o[0], o[1], w["y0"], o[2]))
        if o[3] < w["y1"] - 1e-6:
            out.append((o[0], o[1], o[3], w["y1"]))
        u = o[1]
    if u < w["a1"] - 1e-6:
        out.append((u, w["a1"], w["y0"], w["y1"]))
    return out


def blocks():
    B = []

    def b(name, kind, x0, x1, y0, y1, z0, z1):
        B.append((name, kind, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), y1 - y0, abs(z1 - z0), 0, 0, 0))

    def on(w, u0, u1, y0, y1, name, kind, th=None):
        h = (th or w["th"]) / 2
        if w["ax"] == "x":
            b(name, kind, u0, u1, y0, y1, w["t"] - h, w["t"] + h)
        else:
            b(name, kind, w["t"] - h, w["t"] + h, y0, y1, u0, u1)
    for w in WALLS:
        for (u0, u1, y0, y1) in wall_boxes(w):
            on(w, u0, u1, y0, y1, w["name"], w["mat"])
        for (u0, u1, y0, y1, k, o) in w["ops"]:
            if k == "win" and o["st"] in "gph":
                on(w, u0, u1, y0, y1, "창" if o["st"] != "p" else "막은 창", "glass" if o["st"] != "p" else "wood", 0.3)
            if k == "bay" and o["st"] != "open":
                on(w, u0, u1, y0 if o["st"] == "shut" else y0 + 6.4, y1, "셔터", "shut", 0.4)
    for s in SLABS:
        for (x0, x1, z0, z1) in s["r"]:
            b(s["name"], s["mat"], x0, x1, s["y0"], s["y1"], z0, z1)
    for s in STAIRS:
        for (p, q, y) in steps(s):
            lo, hi = min(p, q), max(p, q)
            if s["ax"] == "x":
                b(s["name"], "step", lo, hi, max(F1, y - 1.5), y, s["w0"], s["w1"])
            else:
                b(s["name"], "step", s["w0"], s["w1"], max(F1, y - 1.5), y, lo, hi)
    B.extend(EXTRA)
    # 무너진 슬래브 경사로 (x 를 따라 동쪽으로 내려감)
    mx, my = (RTOP + RAMP_END) / 2, (R + RAMP_ENDY) / 2
    zc, wz = (RZ0 + RZ1) / 2, RZ1 - RZ0
    B.append(("무너진 지붕판", "roof", mx - TH / 2 * math.sin(A), my - TH / 2 * math.cos(A), zc, RL, TH, wz, 0, 0, -math.degrees(A)))
    h = RAMP_ENDY - F3
    B.append(("부스러기 비탈", "wedge", RAMP_END + WEDGE / 2, F3 + h / 2, zc, wz, h, WEDGE, 0, -90, 0))
    # 난간
    for (x0, z0, x1, z1, y) in RAILS:
        b("난간", "rail", min(x0, x1) - (0.15 if x0 == x1 else 0), max(x0, x1) + (0.15 if x0 == x1 else 0), y, y + 3.5, min(z0, z1) - (0.15 if z0 == z1 else 0), max(z0, z1) + (0.15 if z0 == z1 else 0))
    for s in STAIRS[:2]:
        st = steps(s); L = abs(st[-1][1] - st[0][0]); H = st[-1][2] - st[0][2]
        an = math.atan2(s["rise"], s["tread"])
        B.append(("난간 중앙 계단", "rail", (st[0][0] + st[-1][1]) / 2, (st[0][2] + st[-1][2]) / 2 + 1.75, -888.8, L / math.cos(an) - 1.2, 3.0, 0.3, 0, 0, -math.degrees(an)))
    b("난간 중앙 참", "rail", -589.85, -586.65, F1 + 8, F1 + 11.5, -888.95, -888.65)
    # 창살
    for q in BARS:
        u = q["a0"]
        for (d0, d1, st) in sorted(q["doors"]):
            b("창살", "steel", u, d0, q["y0"], q["y1"], q["t"] - 0.15, q["t"] + 0.15)
            b("창살 위", "steel", d0, d1, q["y0"] + 9.0, q["y1"], q["t"] - 0.15, q["t"] + 0.15)
            if st == "shut":
                b("창살문", "steel", d0, d1, q["y0"], q["y0"] + 9.0, q["t"] - 0.15, q["t"] + 0.15)
            u = d1
        b("창살", "steel", u, q["a1"], q["y0"], q["y1"], q["t"] - 0.15, q["t"] + 0.15)
    for (x0, z0, x1, z1) in FENCE:
        b("울타리", "steel", min(x0, x1) - (0.15 if x0 == x1 else 0), max(x0, x1) + (0.15 if x0 == x1 else 0), PAV, PAV + 9.0, min(z0, z1) - (0.15 if z0 == z1 else 0), max(z0, z1) + (0.15 if z0 == z1 else 0))
    b("밀문", "steel", -735.0, -719.0, PAV + 0.3, PAV + 8.6, Z1 - 1.35, Z1 - 1.05)            # 열린 미닫이 정문 (울타리 안쪽으로 밀림)
    # 견사
    K = KEN
    for x in K["x"]:
        b("견사 칸막이", "steel", x - 0.15, x + 0.15, PAV, PAV + K["h"], K["z0"], K["z1"])
    for i in range(3):
        x0, x1 = K["x"][i] + 0.15, K["x"][i + 1] - 0.15
        b("견사 앞", "steel", x0, x0 + 4.4, PAV, PAV + K["h"], K["z1"] - 0.3, K["z1"])
        if i == 1:
            b("견사 앞", "steel", x0 + 4.4, x1, PAV, PAV + K["h"], K["z1"] - 0.3, K["z1"])
    b("견사 지붕", "shut", K["x"][0] - 0.5, K["x"][-1] + 0.5, PAV + K["h"], PAV + K["h"] + 0.5, K["z0"], K["z1"] + 0.8)
    # 소품
    for p in PROPS:
        k = p["k"]
        if k in NOCOL:
            continue
        w, d, h = size(k, p["o"])
        if k == "arch":
            r = math.radians(p["yaw"])
            for s in (-1, 1):
                B.append(("검색대", "prop", p["x"] + s * (w / 2 - 0.3) * math.cos(r), p["f"] + h / 2, p["z"] - s * (w / 2 - 0.3) * math.sin(r), 0.6, h, d, 0, p["yaw"], 0))
            continue
        if k == "flag":
            B.append(("깃대", "cyl", p["x"], p["f"] + h / 2, p["z"], h, 0.5, 0.5, 0, 0, 90)); continue
        if k == "mast":
            h = 12.0
        B.append((k, "prop", p["x"], p["f"] + h / 2, p["z"], w, h, d, 0, p["yaw"], 0))
    return B


# ---------------- 소품 자리 검사 ----------------
def _quad(cx, cz, w, d, yaw):
    r = math.radians(yaw); c, s = math.cos(r), math.sin(r)
    return [(cx + u * w / 2 * c + v * d / 2 * s, cz - u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _sep(P_, Q_):
    best = -1e9
    for S in (P_, Q_):
        for i in range(4):
            ax, az = S[(i + 1) % 4][0] - S[i][0], S[(i + 1) % 4][1] - S[i][1]
            L = math.hypot(ax, az); nx, nz = az / L, -ax / L
            a = [x * nx + z * nz for x, z in P_]; q = [x * nx + z * nz for x, z in Q_]
            best = max(best, max(min(a) - max(q), min(q) - max(a)))
    return best


def check():
    errs = []
    solid = [(n, k, x, y, z, sx, sy, sz, ry) for n, k, x, y, z, sx, sy, sz, rx, ry, rz in blocks() if abs(rx) < 1 and abs(rz) < 1 and k != "prop"]
    Q = [(p, _quad(p["x"], p["z"], *size(p["k"], p["o"])[:2], p["yaw"]), size(p["k"], p["o"])[2]) for p in PROPS]
    for i, (p, q, h) in enumerate(Q):
        for (n, k, x, y, z, sx, sy, sz, ry) in solid:
            if y + sy / 2 <= p["f"] + 0.05 or y - sy / 2 >= p["f"] + h:
                continue
            s = _sep(q, _quad(x, z, sx, sz, ry))
            if s < -0.01 and p["k"] != "flag":
                errs.append("%s(%.1f,%.1f,f%.0f) ↔ %s %.2f" % (p["k"], p["x"], p["z"], p["f"], n, s))
        for (p2, q2, h2) in Q[:i]:
            if abs(p2["f"] - p["f"]) < 1:
                s = _sep(q, q2)
                if s < -0.01:
                    errs.append("%s(%.1f,%.1f,f%.0f) ↔ %s(%.1f,%.1f) %.2f" % (p["k"], p["x"], p["z"], p["f"], p2["k"], p2["x"], p2["z"], s))
        # 문 앞 2.6 비우기
        for w in WALLS:
            for o in w["ops"]:
                if o[4] not in ("door", "gap") or abs(o[2] - p["f"]) > 1.6:
                    continue
                c = (o[0] + o[1]) / 2; L = o[1] - o[0]
                qd = _quad(c, w["t"], L, w["th"] + 5.2, 0) if w["ax"] == "x" else _quad(w["t"], c, w["th"] + 5.2, L, 0)
                if _sep(q, qd) < -0.01 and p["k"] not in ("board", "map"):
                    errs.append("문 앞 %s: %s(%.1f,%.1f)" % (w["name"], p["k"], p["x"], p["z"]))
    return errs


build()


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows = ["{%s}" % ",".join([json.dumps(r[0], ensure_ascii=False), json.dumps(r[1])] + ["%.4f" % v for v in r[2:]]) for r in blocks()]
    src = open(os.path.join(root, "scripts", "town2_police.lua"), encoding="utf-8").read()
    src = src.replace("--@DATA@", ",\n".join(rows))
    open(os.path.join(root, "exports", "town2_police.lua"), "w", encoding="utf-8").write(src)
    e = check()
    print("블록 %d, 소품 %d, 경사로 %.1f° 끝 x %.2f 높이 %.2f, 문제 %d" % (len(rows), len(PROPS), math.degrees(A), RAMP_END, RAMP_ENDY - F3, len(e)))
    for x in e:
        print(" -", x)


if __name__ == "__main__":
    main()
