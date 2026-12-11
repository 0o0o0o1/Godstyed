# ⑦-3b 2번 보도 틈 잡초 아틀라스 — 사진 잎(CC0)만 오려 1024 아틀라스로.
# 자료 exports/roaddmg/scan_dl/weeds/: Poly Haven dandelion_01 · grass_medium_02 (diff png 16비트 RGBA, arm jpg, 풀은 nor_gl jpg)
#   Foliage004 (ambientCG) 는 맨 씨앗 줄기뿐이라 안 씀 (잎 없는 줄기 금지).
# 뺀 것: 민들레 시트의 맨 줄기 3개·꽃잎 조각 띠·늘어난 UV 찌꺼기·꽃봉오리, 풀 시트의 맨 흰 줄기·마른 껍질.
# 실행: python -E -P D:/god/scripts/sidewalk_weeds_build.py   (cv2, 몇 초)
# 결과 exports/sidewalk/weeds/: Weeds_Color.png(RGBA 8비트) · Weeds_Normal.png(GL) · Weeds_Roughness.png (1024),
#       weeds_pieces.json (조각마다 아틀라스 칸 px·UV·실제 길이 스터드, Blender 가 읽음), prev_weeds_atlas.jpg
# 조각 방향: 아틀라스 칸에서 밑동 = 칸 아래, 잎 끝 = 칸 위.
# 색: Studio 에서 잰 값 (2026-12-12) 지형 Grass (100,101,66), 덩굴 잎 텍스처 평균 (39,64,19), 이끼 (87,87,29)·(70,81,38)
#     → 녹색 잎은 평균을 GREEN 쪽으로 (Lab 색상 100%, 밝기 60%), 마른 잎은 DRY 쪽으로. 잎 안 무늬는 그대로.
import json, os
import cv2
import numpy as np

SRC = "D:/god/exports/roaddmg/scan_dl/weeds/"
OUT = "D:/god/exports/sidewalk/weeds/"
S = 1024
GAP = 6                     # 칸 사이 여백 px
GREEN = (64, 80, 34)        # RGB 목표 평균 (덩굴·이끼·지형 풀 사이)
DRY = (120, 102, 70)
FLOWER_DESAT = 0.25

# 이름, 시트, 자르기 (x0,y0,x1,y1) 원본 px, 돌리기, 종류, 실제 길이(스터드, 밑동→끝)
#   돌리기: 0 그대로 · 180 · "cw" (오른쪽 → 아래) · "ccw" (왼쪽 → 아래)
PIECES = [
    ("D_LeafA", "dand", (15, 222, 182, 958), 0, "green", 0.80),
    ("D_LeafB", "dand", (198, 318, 412, 812), 180, "green", 0.62),
    ("D_LeafC", "dand", (332, 800, 950, 1016), "cw", "green", 0.72),
    ("D_LeafD", "dand", (585, 676, 990, 870), "ccw", "green", 0.52),
    ("D_Flower", "dand", (592, 18, 808, 246), 0, "flower", 0.24),
    ("G_Bundle", "grass", (28, 12, 190, 992), 0, "green", 0.85),
    ("G_Blade1", "grass", (360, 232, 428, 748), 0, "green", 0.45),
    ("G_Blade2", "grass", (148, 164, 312, 836), 0, "green", 0.60),
    ("G_Blade3", "grass", (678, 170, 852, 918), 0, "green", 0.66),
    ("G_Blade4", "grass", (918, 14, 1010, 1004), 0, "green", 0.88),
    ("G_Blade5", "grass", (284, 932, 800, 996), "cw", "green", 0.46),
    ("G_Dry1", "grass", (452, 52, 634, 784), 0, "dry", 0.66),
    ("G_Dry2", "grass", (558, 452, 652, 828), 0, "dry", 0.34),
]


def load_sheet(name):
    if name == "dand":
        d = SRC + "dandelion_01/dandelion_01_"
    else:
        d = SRC + "grass_medium_02/grass_medium_02_"
    rgba = cv2.imread(d + "diff_1k.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
    rgba = rgba[..., [2, 1, 0, 3]]                       # BGRA → RGBA
    arm = cv2.imread(d + "arm_1k.jpg")[..., ::-1].astype(np.float32) / 255.0
    nor = None
    if os.path.exists(d + "nor_gl_1k.jpg"):
        nor = cv2.imread(d + "nor_gl_1k.jpg")[..., ::-1].astype(np.float32) / 255.0
    return rgba, arm, nor


def rot(img, r):
    if r == 0:
        return img
    code = {180: cv2.ROTATE_180, "cw": cv2.ROTATE_90_CLOCKWISE, "ccw": cv2.ROTATE_90_COUNTERCLOCKWISE}[r]
    return cv2.rotate(img, code)


def rot_normal(n, r):
    # GL 탄젠트 공간: R = 오른쪽, G = 위. 그림을 돌리면 벡터도 돌림.
    n = rot(n, r).copy()
    x, y = n[..., 0] * 2 - 1, n[..., 1] * 2 - 1
    if r == 180:
        x, y = -x, -y
    elif r == "cw":        # 옛 오른쪽 → 아래, 옛 위 → 오른쪽
        x, y = y, -x
    elif r == "ccw":       # 옛 오른쪽 → 위, 옛 위 → 왼쪽
        x, y = -y, x
    n[..., 0], n[..., 1] = x * 0.5 + 0.5, y * 0.5 + 0.5
    return n


def height_normal(lum, alpha, k=2.5):
    # 민들레는 nor_gl 을 안 받음 → 밝기 + 가장자리 둥글림으로 약한 노멀
    h = cv2.GaussianBlur(lum, (0, 0), 1.2) * 0.5 + cv2.GaussianBlur(alpha, (0, 0), 3.0) * 0.5
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    nx, ny, nz = -gx * k, gy * k, np.ones_like(h)       # 그림 y 는 아래, GL G 는 위
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.dstack([nx / l, ny / l, nz / l]) * 0.5 + 0.5


def srgb2lab(rgb):
    return cv2.cvtColor(np.clip(rgb, 0, 1).astype(np.float32), cv2.COLOR_RGB2Lab)


def lab2srgb(lab):
    return np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_Lab2RGB), 0, 1)


def recolor(rgb, a, kind):
    m = a > 0.6
    lab = srgb2lab(rgb)
    if kind == "flower":
        lab[..., 1:] *= (1 - FLOWER_DESAT)
        lab[..., 0] *= 0.92
        return lab2srgb(lab)
    tgt = GREEN if kind == "green" else DRY
    t = srgb2lab(np.array([[tgt]], np.float32) / 255.0)[0, 0]
    mean = lab[m].mean(0)
    lab[..., 0] += (t[0] - mean[0]) * 0.6
    lab[..., 1] += t[1] - mean[1]
    lab[..., 2] += t[2] - mean[2]
    return lab2srgb(lab)


def keep_main(a):
    # 자르기 칸 안 가장 큰 덩어리만 (이웃 조각·찌꺼기 빼기), 작은 붙은 조각(같은 잎의 떨어진 끝)은 남김
    # 0.5 로 나눠야 반투명 가는 선(UV 찌꺼기 테두리)으로 이어진 이웃이 떨어짐
    m = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 4)
    big = np.argmax(st[1:, cv2.CC_STAT_AREA]) + 1
    # 가장 큰 덩어리 + 그 bbox 안에 거의 들어가는 작은 조각(같은 잎의 끊긴 끝)만
    bx, by, bw, bh = st[big, :4]
    keep = np.zeros(n, bool)
    keep[big] = True
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if i != big and ar < st[big, 4] * 0.03 and x >= bx and y >= by and x + w <= bx + bw and y + h <= by + bh:
            keep[i] = True
    k = cv2.dilate(keep[lab].astype(np.uint8), np.ones((5, 5), np.uint8))   # 부드러운 가장자리 살림
    return a * k


def bleed(rgb, a):
    # 알파 0 자리를 잎 색으로 채움 (밉맵 회색 테두리 막기): 큰 sigma 부터 정규화 흐림을 겹침
    w = (a > 0.5).astype(np.float32)
    out = np.zeros_like(rgb)
    filled = np.zeros_like(w)
    for s in (2, 6, 18, 60, 200):
        num = cv2.GaussianBlur(rgb * w[..., None], (0, 0), s)
        den = cv2.GaussianBlur(w, (0, 0), s)[..., None]
        c = num / np.maximum(den, 1e-6)
        ok = (den[..., 0] > 1e-3) & (filled == 0)
        out[ok] = c[ok]
        filled[ok] = 1
    out[filled == 0] = rgb[w > 0].mean(0) if w.sum() else 0.3
    return np.where(w[..., None] > 0, rgb, out)


# 1) 조각 오리기
sheets = {k: load_sheet(k) for k in ("dand", "grass")}
cuts = []
for name, sh, (x0, y0, x1, y1), r, kind, length in PIECES:
    rgba, arm, nor = sheets[sh]
    c = rgba[y0:y1, x0:x1].copy()
    a = keep_main(c[..., 3])
    rgb = c[..., :3] * (0.55 + 0.45 * arm[y0:y1, x0:x1, 0:1])     # AO 살짝 곱함
    rough = arm[y0:y1, x0:x1, 1]
    if nor is not None:
        nn = rot_normal(nor[y0:y1, x0:x1], r)
    else:
        nn = None
    rgb, a, rough = rot(rgb, r), rot(a, r), rot(rough, r)
    if nn is None:
        lum = rgb.mean(2)
        nn = height_normal(lum, a)
    # 알파 둘레로 바짝 자르기
    ys, xs = np.where(a > 0.05)
    by0, by1, bx0, bx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cut = dict(name=name, kind=kind, length=length,
               rgb=rgb[by0:by1, bx0:bx1], a=a[by0:by1, bx0:bx1],
               rough=rough[by0:by1, bx0:bx1], nor=nn[by0:by1, bx0:bx1])
    cut["rgb"] = recolor(cut["rgb"], cut["a"], kind)
    cuts.append(cut)

# 2) 크기: 같은 시트 안에서는 같은 배율 (실제 크기 비율 유지) → 1024 에 들어가는 가장 큰 배율을 이분 탐색
src_h = {c["name"]: c["a"].shape for c in cuts}


def pack(scale):
    # 높이 큰 순 선반 쌓기. 성공하면 [(cut, x, y, w, h)]
    items = []
    for c in cuts:
        h, w = c["a"].shape
        f = scale * (1.0 if c["name"].startswith("D_") else 0.9)
        items.append((c, max(8, int(w * f)), max(8, int(h * f))))
    items.sort(key=lambda t: -t[2])
    # 스카이라인 (아래-왼쪽): 열마다 쌓인 높이, 가장 낮게 들어가는 x 에 놓음
    sky = np.zeros(S, int)
    placed = []
    for c, w, h in items:
        best = None
        for x in range(0, S - w + 1, 4):
            y = sky[x:x + w + GAP].max() if x + w + GAP <= S else sky[x:].max()
            if y + h <= S and (best is None or y < best[1]):
                best = (x, y)
        if best is None:
            return None
        x, y = int(best[0]), int(best[1])
        placed.append((c, x, y, w, h))
        sky[x:min(S, x + w + GAP)] = y + h + GAP
    return placed


lo, hi = 0.1, 2.0
for _ in range(30):
    mid = (lo + hi) / 2
    if pack(mid):
        lo = mid
    else:
        hi = mid
placed = pack(lo)
print("배율", round(lo, 3))

# 3) 아틀라스 그리기
col = np.zeros((S, S, 3), np.float32)
alp = np.zeros((S, S), np.float32)
nor = np.zeros((S, S, 3), np.float32)
nor[...] = (0.5, 0.5, 1.0)
rou = np.full((S, S), 0.8, np.float32)
meta = []
for c, x, y, w, h in placed:
    ip = cv2.INTER_AREA
    rgb = cv2.resize(c["rgb"], (w, h), interpolation=ip)
    a = cv2.resize(c["a"], (w, h), interpolation=ip)
    col[y:y + h, x:x + w] = rgb
    alp[y:y + h, x:x + w] = a
    n = cv2.resize(c["nor"], (w, h), interpolation=ip)
    nor[y:y + h, x:x + w] = n
    rou[y:y + h, x:x + w] = np.clip(cv2.resize(c["rough"], (w, h), interpolation=ip) * 0.9 + 0.1, 0, 1)
    # 칸 안 잎 너비 윤곽 (밑동→끝 10 칸, 0..1) — Blender 카드 모양에 씀
    prof = []
    for k in range(10):
        r0, r1 = int(h * (1 - (k + 1) / 10)), int(h * (1 - k / 10))
        cols = np.where(a[r0:max(r1, r0 + 1)].max(0) > 0.3)[0]
        prof.append([round(cols.min() / w, 3), round((cols.max() + 1) / w, 3)] if len(cols) else [0.5, 0.5])
    meta.append(dict(name=c["name"], kind=c["kind"], length=c["length"], px=[x, y, w, h],
                     uv=[x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S],     # u0 v0(밑동) u1 v1(끝), Blender UV(아래 0)
                     width=round(c["length"] * w / h, 3), profile=prof))

col = bleed(col, alp)
os.makedirs(OUT, exist_ok=True)
to8 = lambda im: np.clip(im * 255 + 0.5, 0, 255).astype(np.uint8)
rgba8 = np.dstack([to8(col), to8(alp)])
cv2.imwrite(OUT + "Weeds_Color.png", cv2.cvtColor(rgba8, cv2.COLOR_RGBA2BGRA))
cv2.imwrite(OUT + "Weeds_Normal.png", to8(nor)[..., ::-1])
cv2.imwrite(OUT + "Weeds_Roughness.png", to8(rou))
meta.sort(key=lambda m: m["name"])
json.dump(dict(size=S, pieces=meta), open(OUT + "weeds_pieces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 미리보기: 회색 바탕 위 합성 + 칸 이름
bg = np.full((S, S, 3), 0.55, np.float32)
bg[(np.indices((S, S)).sum(0) // 32) % 2 == 0] = 0.6
pv = to8(col * alp[..., None] + bg * (1 - alp[..., None]))[..., ::-1].copy()
for m in meta:
    x, y, w, h = m["px"]
    cv2.rectangle(pv, (x, y), (x + w, y + h), (0, 0, 255), 1)
    cv2.putText(pv, m["name"], (x + 2, y + 12), 0, 0.35, (255, 255, 255), 1)
cv2.imwrite(OUT + "prev_weeds_atlas.jpg", pv)
g = col[alp > 0.6]
print("조각", len(meta), "불투명 평균 RGB", (g.mean(0) * 255).astype(int), "채운 바탕(알파0) 평균", (col[alp < 0.01].mean(0) * 255).astype(int))
