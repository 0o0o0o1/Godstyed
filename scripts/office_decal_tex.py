# 사무실 빌딩 데칼 이미지 (명령줄 python: numpy + Pillow) → exports/textures/office/decal_<종류>.png
#   python scripts/office_decal_tex.py [종류...]
# 종류마다 1024 RGBA 한 장 = 2×2 변형 (칸 512, 가장자리 16px 투명 — 옆 칸 번짐 막기).
# 칸 순서: 0 = 왼위, 1 = 오른위, 2 = 왼아래, 3 = 오른아래 (Studio Texture OffsetStudsU/V 로 고름).
# 균열은 넣지 않음 (사용자: AI 티). 색은 어둡게·알파로 진하기 — 바탕 텍스처 위에 덮임.
# 배치: scripts/office_decals.py → exports/Office_decals.json, 설명은 docs/zones/Town_이어서할일.md 0-13 데칼 계획.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

C = 512
M = 16
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "office")


# ---------- 도구 ----------
def nz(rng, scale, shape=(C, C), aniso=(1.0, 1.0)):
    """부드러운 노이즈 0..1 (scale = 픽셀 크기). aniso 로 한 방향 늘이기."""
    w = rng.standard_normal(shape)
    fy = np.fft.fftfreq(shape[0])[:, None] * aniso[1]
    fx = np.fft.fftfreq(shape[1])[None, :] * aniso[0]
    r = np.real(np.fft.ifft2(np.fft.fft2(w) * np.exp(-(np.sqrt(fx * fx + fy * fy) * scale) ** 2 * 4.0)))
    r -= r.min(); r /= max(r.max(), 1e-9)
    return r


def fbm(rng, scale, oct=4, aniso=(1.0, 1.0)):
    o = np.zeros((C, C)); a = 1.0; t = 0.0
    for _ in range(oct):
        o += nz(rng, scale, aniso=aniso) * a; t += a; a *= 0.5; scale /= 2.0
    return o / t


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def gblur(a, r):
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.fftfreq(a.shape[1])[None, :]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (fx * fx + fy * fy))))


def uv():
    y, x = np.mgrid[0:C, 0:C].astype(float)
    return (x - M) / (C - 2 * M), (y - M) / (C - 2 * M)        # 0..1 (안쪽), y 0 = 위


def window(feather=0.03):
    x, y = uv()
    return sm(0, feather, x) * sm(0, feather, 1 - x) * sm(0, feather, y) * sm(0, feather, 1 - y)


def blob(rng, cx, cy, rx, ry, warp=0.35, soft=0.15, scale=60):
    x, y = uv()
    d = np.hypot((x - cx) / rx, (y - cy) / ry) + warp * (fbm(rng, scale) - 0.5) * 2
    return 1 - sm(1 - soft, 1 + soft, d)


def polys(rng, n, rmin, rmax, area=(0.1, 0.9, 0.1, 0.9), sides=(4, 7)):
    """작은 불규칙 조각들 마스크 (부스러기·자갈)."""
    im = Image.new("L", (C, C), 0); d = ImageDraw.Draw(im)
    for _ in range(n):
        cx = M + rng.uniform(area[0], area[1]) * (C - 2 * M); cy = M + rng.uniform(area[2], area[3]) * (C - 2 * M)
        r = rng.uniform(rmin, rmax); k = rng.integers(sides[0], sides[1] + 1); a0 = rng.uniform(0, 6.3)
        pts = [(cx + r * rng.uniform(0.55, 1.0) * np.cos(a0 + i * 6.283 / k), cy + r * rng.uniform(0.55, 1.0) * np.sin(a0 + i * 6.283 / k)) for i in range(k)]
        d.polygon(pts, fill=int(rng.uniform(160, 255)))
    return np.asarray(im, dtype=float) / 255.0


def cell_rgba(col, a):
    a = np.clip(a, 0, 1) * window()
    if np.ndim(col) == 1:
        col = np.ones((C, C, 3)) * np.asarray(col)
    return np.dstack([np.clip(col, 0, 1), a])


def tint(rng, base, var=0.08, scale=40):
    base = np.asarray(base, float) / 255.0
    return np.ones((C, C, 3)) * base * (1 - var + 2 * var * fbm(rng, scale))[..., None]


def save(name, cells):
    img = np.zeros((2 * C, 2 * C, 4))
    for i, c in enumerate(cells):
        r0, c0 = (i // 2) * C, (i % 2) * C
        img[r0:r0 + C, c0:c0 + C] = c
    os.makedirs(OUT, exist_ok=True)
    # 알파 0 인 곳 색도 이웃 색으로 (밉맵에서 검은 테 방지)
    a = img[..., 3:4]
    fill = np.stack([gblur(img[..., i] * a[..., 0], 12) for i in range(3)], -1) / np.maximum(gblur(a[..., 0], 12), 1e-3)[..., None]
    img[..., :3] = np.where(a > 0.02, img[..., :3], np.clip(fill, 0, 1))
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "decal_%s.png" % name))
    print("saved decal_%s" % name)


# ---------- 종류 ----------
def rain():
    """창턱·갓돌 밑 빗물 줄: 위 가장자리에서 시작, 아래로 가늘어지며 옅어짐. 줄 길이·폭 제각각."""
    rng = np.random.default_rng(301); cells = []
    for v in range(4):
        x, y = uv()
        a = np.zeros((C, C))
        n = [6, 9, 4, 12][v]
        for i in range(n):
            cx = rng.uniform(0.08, 0.92); L = rng.uniform(0.35, 1.0); w = rng.uniform(0.02, 0.07)
            wob = 0.015 * (nz(rng, 120)[:, 0][:, None] - 0.5) * 2
            core = 1 - sm(w * 0.3, w, np.abs(x - cx - wob * y))
            fall = (1 - sm(L * 0.35, L, y)) * (0.4 + 0.6 * rng.random())
            a = np.maximum(a, core * fall)
        top = (1 - sm(0.0, 0.18, y)) * (0.5 + 0.5 * fbm(rng, 30)) * 0.8       # 위 가장자리 번짐 띠
        a = np.maximum(a, top * sm(0.02, 0.12, x) * sm(0.02, 0.12, 1 - x))
        a *= 0.55 + 0.45 * fbm(rng, 8, aniso=(0.25, 1.0))                        # 세로로 늘인 잔결
        a = np.clip(gblur(a, 2.0) * 1.25, 0, 1) ** 0.85 * 0.95       # 2026-12-09 사용자: 더 진하게 (0.75 → 0.95, 진한 곳 넓게)
        cells.append(cell_rgba(tint(rng, (40, 37, 32), 0.1), a))
    save("rain", cells)


def splash():
    """굽돌 위 흙 튐: 아래 가장자리 진하고 위로 점·번짐. 좌우 끝은 흐려짐."""
    rng = np.random.default_rng(302); cells = []
    for v in range(4):
        x, y = uv()
        b = 1 - y
        base = (1 - sm(0.0, 0.45 + 0.25 * fbm(rng, 90), b)) * 0.7
        dots = polys(rng, 140 + 40 * v, 1.5, 5, area=(0.02, 0.98, 0.25, 0.98)) * (1 - sm(0.2, 0.9, b))
        a = np.maximum(base, dots * 0.6) * sm(0.0, 0.25, x) * sm(0.0, 0.25, 1 - x)
        a *= 0.6 + 0.4 * fbm(rng, 25)
        cells.append(cell_rgba(tint(rng, (88, 74, 58), 0.12), gblur(a, 1.2)))
    save("splash", cells)


def ceil_hole():
    """빠진 천장 텍스 (2×2 칸 하나, 1.9 스터드): 천장 속 어둠 + 덕트·전선 힌트. 변형: 통째 / 반쯤 깨짐 / 모서리 / 전선 늘어짐."""
    rng = np.random.default_rng(303); cells = []
    for v in range(4):
        x, y = uv()
        dark = tint(rng, (20, 19, 18), 0.25, 50)
        dark *= (0.75 + 0.5 * sm(0.0, 1.0, x * 0.6 + y * 0.4))[..., None]       # 위 속 빛 조금
        duct = (np.abs(y - rng.uniform(0.3, 0.7)) < 0.12) * 0.25 if v != 2 else 0
        dark = dark * (1 + duct)[..., None] if np.ndim(duct) else dark
        if v == 0:
            a = np.ones((C, C))
        elif v == 1:      # 깨진 가장자리: 남은 판 (불규칙 선 아래쪽만 빔)
            edge = 0.45 + 0.15 * (fbm(rng, 40)[0][None, :] - 0.5) * 2 + 0.25 * (x - 0.5)
            a = sm(edge - 0.01, edge + 0.01, y)
        elif v == 2:      # 모서리만 깨짐
            d = np.hypot(x - 1, y - 1) + 0.2 * (fbm(rng, 30) - 0.5)
            a = 1 - sm(0.62, 0.64, d)
        else:             # 통째 + 늘어진 전선
            a = np.ones((C, C))
        a = a * 0.97
        if v == 3:
            im = Image.new("L", (C, C), 0); d = ImageDraw.Draw(im)
            pts = [(M + 60 + 380 * t + 20 * np.sin(t * 9), M + 120 + 260 * t * t) for t in np.linspace(0, 1, 30)]
            d.line(pts, fill=255, width=6)
            wire = np.asarray(im, float) / 255.0
            dark = dark * (1 - wire[..., None]) + np.array([0.05, 0.05, 0.05]) * wire[..., None]
        cells.append(cell_rgba(dark, a))
    save("ceil_hole", cells)


def debris():
    """천장 텍스 부스러기 (바닥): 밝은 조각 + 먼지 번짐."""
    rng = np.random.default_rng(304); cells = []
    for v in range(4):
        dust = blob(rng, 0.5, 0.5, 0.42, 0.36, 0.5, 0.35) * 0.45
        big = polys(rng, 3 + v, 30, 60, area=(0.25, 0.75, 0.25, 0.75))
        mid = polys(rng, 18, 8, 20, area=(0.15, 0.85, 0.15, 0.85))
        crumbs = polys(rng, 160, 1.5, 5, area=(0.08, 0.92, 0.08, 0.92))
        pieces = np.clip(big + mid + crumbs * 0.8, 0, 1)
        col = tint(rng, (205, 202, 192), 0.06, 20)
        shade = gblur(pieces, 3)
        col = col * (0.92 + 0.08 * pieces)[..., None]
        dcol = np.array([150, 145, 135]) / 255.0
        col = col * pieces[..., None] + dcol * (1 - pieces[..., None])
        a = np.maximum(pieces * 0.95, dust * (0.5 + 0.5 * fbm(rng, 20)))
        a = np.maximum(a, shade * 0.3)
        cells.append(cell_rgba(col, a))
    save("debris", cells)


def _tide(rng, cx, cy, rx, ry, warp, rw=0.05, r2=0.3):
    """물 얼룩: 안쪽 옅은 바램 + 가장자리 진한 테(물자국 선). r2 = 안쪽 둘째 테 세기."""
    x, y = uv()
    d = np.hypot((x - cx) / rx, (y - cy) / ry) + warp * (fbm(rng, 70) - 0.5) * 2
    inner = (1 - sm(0.7, 1.0, d)) * 0.35
    ring = np.exp(-((d - 0.95) / rw) ** 2) * 0.7 * (0.6 + 0.4 * fbm(rng, 30))
    ring2 = np.exp(-((d - 0.72) / (rw * 0.9)) ** 2) * r2 * sm(0.35, 0.6, fbm(rng, 40))
    return np.maximum(inner, np.maximum(ring, ring2)) * (0.75 + 0.25 * fbm(rng, 15))


def ceil_stain():
    rng = np.random.default_rng(305); cells = []
    for v in range(4):
        a = _tide(rng, 0.5 + rng.uniform(-0.05, 0.05), 0.5, 0.42, 0.38 + 0.04 * v, 0.3, 0.06)
        if v % 2:
            a = np.maximum(a, _tide(rng, 0.3, 0.35, 0.18, 0.16, 0.25) * 0.8)
        cells.append(cell_rgba(tint(rng, (128, 98, 62), 0.15, 50), gblur(a, 1.5) * 0.8))
    save("ceil_stain", cells)


def troffer():
    """깨진 매입 조명 커버 (3.9 × 1.9 — 칸을 가로로 2배 늘여 붙임). 변형: 커버 빠짐(형광등 보임) / 반 깨짐 / 커버 누렇게 / 통째 검게."""
    rng = np.random.default_rng(306); cells = []
    for v in range(4):
        x, y = uv()
        inside = sm(0.0, 0.02, x - 0.03) * sm(0.0, 0.02, 0.97 - x) * sm(0.0, 0.04, y - 0.06) * sm(0.0, 0.04, 0.94 - y)
        housing = tint(rng, (70, 70, 68), 0.1, 30)
        # 형광등 두 줄 (세로 방향 = 칸 가로 = 3.9 쪽)
        tube = np.zeros((C, C))
        for ty in (0.33, 0.67):
            tube = np.maximum(tube, 1 - sm(0.03, 0.05, np.abs(y - ty)))
        col = housing * (1 - tube[..., None] * 0.8) + np.array([0.62, 0.62, 0.6]) * tube[..., None] * 0.8
        if v == 0:
            tube = 1 - sm(0.03, 0.05, np.abs(y - 0.33))                    # 한 줄은 통째 빠짐 (반만 자르면 글자처럼 보임)
            col = housing * (1 - tube[..., None] * 0.8) + np.array([0.62, 0.62, 0.6]) * tube[..., None] * 0.8
            a = inside * 0.97
        elif v == 1:
            edge = 0.5 + 0.2 * (fbm(rng, 50)[0][None, :] - 0.5) * 2 + 0.3 * (y - 0.5)
            keep = sm(edge - 0.01, edge + 0.01, x)                          # 남은 커버 = 투명 (바탕 그대로)
            a = inside * (1 - keep) * 0.97
        elif v == 2:
            col = tint(rng, (196, 182, 140), 0.1, 40)                       # 누렇게 바랜 커버 + 벌레 그림자
            bugs = polys(rng, 40, 2, 6, area=(0.1, 0.9, 0.15, 0.85)) * 0.8
            col = col * (1 - bugs[..., None] * 0.8)
            a = inside * 0.85
        else:
            col = tint(rng, (28, 28, 28), 0.2, 40)
            a = inside * 0.95
        cells.append(cell_rgba(col, a))
    save("troffer", cells)


def wall_stain():
    """실내 벽 물 얼룩: 위(천장 밑)에서 시작해 아래로 번짐, 물결 테."""
    rng = np.random.default_rng(307); cells = []
    for v in range(4):
        x, y = uv()
        edge = 0.45 + 0.4 * fbm(rng, 90)[0][None, :] * (1 - np.abs(x - 0.5) * 1.6)
        d = y / np.maximum(edge, 0.05)
        inner = (1 - sm(0.6, 1.0, d)) * 0.3
        ring = np.exp(-((d - 0.97) / 0.05) ** 2) * 0.75
        ring2 = np.exp(-((d - 0.7) / 0.04) ** 2) * 0.35
        drip = np.zeros((C, C))
        for i in range(2 + v):
            cx = rng.uniform(0.25, 0.75); L = rng.uniform(0.6, 0.98)
            drip = np.maximum(drip, (1 - sm(0.006, 0.018, np.abs(x - cx))) * (1 - sm(L * 0.6, L, y)) * 0.5)
        a = np.maximum(np.maximum(inner, ring), np.maximum(ring2, drip))
        a *= sm(0.0, 0.15, x) * sm(0.0, 0.15, 1 - x) * (0.7 + 0.3 * fbm(rng, 12))
        cells.append(cell_rgba(tint(rng, (120, 96, 64), 0.15, 50), gblur(a, 1.5) * 0.8))
    save("wall_stain", cells)


def carpet_stain():
    rng = np.random.default_rng(308); cells = []
    for v in range(4):
        a = blob(rng, 0.5, 0.5, 0.36, 0.3, 0.45, 0.08, 50) * 0.55
        a = np.maximum(a, _tide(rng, 0.5, 0.5, 0.38, 0.32, 0.45, 0.09, 0.0) * 0.35)
        for i in range(v + 1):
            a = np.maximum(a, blob(rng, rng.uniform(0.2, 0.8), rng.uniform(0.2, 0.8), 0.08, 0.07, 0.4, 0.2, 20) * 0.5)
        cells.append(cell_rgba(tint(rng, [(38, 34, 30), (60, 46, 30), (30, 32, 36), (52, 40, 28)][v], 0.15), gblur(a, 1.5)))
    save("carpet_stain", cells)


def carpet_gone():
    """빠진 카펫 타일 (2 스터드): 회색 슬래브 + 접착제 빗질 자국. 변형 3 = 반만 뜯김(남은 카펫 투명)."""
    rng = np.random.default_rng(309); cells = []
    for v in range(4):
        x, y = uv()
        col = tint(rng, (128, 124, 116), 0.08, 40)
        ang = rng.uniform(0, 3.14)
        s = x * np.cos(ang) + y * np.sin(ang)
        comb = sm(0.55, 0.9, np.sin(s * 110 + 9 * fbm(rng, 60))) * sm(0.35, 0.65, fbm(rng, 70)) * (0.5 + 0.5 * fbm(rng, 10))   # 접착제 빗질 (듬성듬성)
        glue = np.array([0.36, 0.33, 0.22])
        col = col * (1 - comb[..., None] * 0.45) + glue * comb[..., None] * 0.45
        fibers = polys(rng, 30, 3, 8, area=(0.05, 0.95, 0.05, 0.95)) * 0.8                # 남은 카펫 보풀
        col = col * (1 - fibers[..., None]) + np.array([0.24, 0.27, 0.31]) * fibers[..., None]
        a = np.ones((C, C)) * 0.98
        if v == 3:
            edge = 0.55 + 0.12 * (fbm(rng, 30)[:, 0][:, None] - 0.5) * 2
            a = a * (1 - sm(edge - 0.01, edge + 0.01, x))
        cells.append(cell_rgba(col, a))
    save("carpet_gone", cells)


def dust():
    """창가 먼지·마른 잎 (바닥): 길쭉한 먼지 띠 + 잎 몇 장."""
    rng = np.random.default_rng(310); cells = []
    for v in range(4):
        x, y = uv()
        a = blob(rng, 0.5, 0.5, 0.45, 0.4, 0.5, 0.4, 80) * (0.45 + 0.35 * fbm(rng, 10))
        col = tint(rng, (110, 100, 86), 0.15, 30)
        im = Image.new("L", (C, C), 0); d = ImageDraw.Draw(im)
        for i in range(4 + 3 * v):
            cx, cy = M + rng.uniform(0.15, 0.85) * (C - 2 * M), M + rng.uniform(0.15, 0.85) * (C - 2 * M)
            L = rng.uniform(14, 28); W = L * rng.uniform(0.35, 0.55); ang = rng.uniform(0, 6.28)
            pts = [(cx + L * np.cos(t) * np.cos(ang) - W * np.sin(t) * np.sin(ang) * (1 - 0.3 * np.cos(t)),
                    cy + L * np.cos(t) * np.sin(ang) + W * np.sin(t) * np.cos(ang) * (1 - 0.3 * np.cos(t))) for t in np.linspace(0, 6.28, 18)]
            d.polygon(pts, fill=int(rng.uniform(170, 255)))
        leaf = np.asarray(im, float) / 255.0
        lc = tint(rng, (96, 66, 36), 0.25, 8)
        col = col * (1 - leaf[..., None]) + lc * leaf[..., None]
        a = np.maximum(a, leaf * 0.95)
        cells.append(cell_rgba(col, a))
    save("dust", cells)


def oil():
    rng = np.random.default_rng(311); cells = []
    for v in range(4):
        a = blob(rng, 0.5, 0.5, 0.38, 0.32, 0.5, 0.1, 60) * 0.7
        a = np.maximum(a, _tide(rng, 0.5, 0.5, 0.4, 0.34, 0.5, 0.09, 0.0) * 0.3)
        drips = polys(rng, 12, 3, 10, area=(0.1, 0.9, 0.1, 0.9)) * 0.6
        a = np.maximum(a, drips) * (0.8 + 0.2 * fbm(rng, 15))
        cells.append(cell_rgba(tint(rng, (18, 16, 13), 0.2), gblur(a, 1.2)))
    save("oil", cells)


def server_gone():
    """들린 이중 바닥 판 (2 스터드): 바닥 밑 어둠 + 받침대 4개 + 케이블."""
    rng = np.random.default_rng(312); cells = []
    for v in range(4):
        x, y = uv()
        col = tint(rng, (34, 34, 36), 0.2, 50)
        for (px, py) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
            p = np.maximum(np.abs(x - px), np.abs(y - py)) < 0.06
            col[p] = (0.5, 0.5, 0.5)
        im = Image.new("L", (C, C), 0); d = ImageDraw.Draw(im)
        for i in range(2 + v):
            y0 = rng.uniform(0.15, 0.85)
            pts = [(M + t * (C - 2 * M), M + (y0 + 0.08 * np.sin(t * 5 + i)) * (C - 2 * M)) for t in np.linspace(0, 1, 20)]
            d.line(pts, fill=255, width=int(rng.integers(6, 12)))
        cab = np.asarray(im, float) / 255.0
        cc = np.array([[0.1, 0.1, 0.1], [0.12, 0.2, 0.35], [0.3, 0.28, 0.1], [0.1, 0.1, 0.1]][v])
        col = col * (1 - cab[..., None]) + cc * cab[..., None]
        cells.append(cell_rgba(col, np.ones((C, C)) * 0.97))
    save("server_gone", cells)


def roof_bare():
    """옥상 자갈이 쓸려 나가 드러난 검은 방수 시트: 가장자리 자갈 낱알."""
    rng = np.random.default_rng(313); cells = []
    for v in range(4):
        a = blob(rng, 0.5, 0.5, 0.4, 0.33 + 0.03 * v, 0.55, 0.06, 70)
        col = tint(rng, (34, 34, 36), 0.15, 30)
        x, y = uv()
        ring = blob(rng, 0.5, 0.5, 0.46, 0.4 + 0.03 * v, 0.55, 0.2, 70) * (1 - a)
        grav = polys(rng, 500, 2, 6, area=(0.03, 0.97, 0.03, 0.97)) * ring
        gc = tint(rng, (130, 126, 118), 0.2, 4)
        col = col * (1 - grav[..., None]) + gc * grav[..., None]
        cells.append(cell_rgba(col, np.maximum(a * 0.95, grav)))
    save("roof_bare", cells)


def roof_puddle():
    """마른 물웅덩이 자국: 고운 흙 테 + 안쪽 짙게."""
    rng = np.random.default_rng(314); cells = []
    for v in range(4):
        a = _tide(rng, 0.5, 0.5, 0.42, 0.3 + 0.05 * v, 0.4)
        inner = blob(rng, 0.5, 0.5, 0.3, 0.2 + 0.04 * v, 0.4, 0.2, 60) * 0.35
        col = tint(rng, (70, 66, 58), 0.15)
        cells.append(cell_rgba(col, gblur(np.maximum(a * 0.7, inner), 1.5)))
    save("roof_puddle", cells)


def rust():
    """녹물: 위에서 흘러내린 주황 갈색 자국 (실외기·물탱크 옆, 바닥에 고인 것)."""
    rng = np.random.default_rng(315); cells = []
    for v in range(4):
        x, y = uv()
        a = blob(rng, 0.5, 0.45, 0.32, 0.36, 0.5, 0.25, 40) * 0.6
        streak = (1 - sm(0.0, 0.25, np.abs(x - 0.5 - 0.1 * (fbm(rng, 80) - 0.5)) * 3)) * (1 - sm(0.3, 0.95, y)) * 0.4 * (v % 2)
        a = np.maximum(a, streak) * (0.6 + 0.4 * fbm(rng, 10))
        cells.append(cell_rgba(tint(rng, (118, 62, 28), 0.2, 30), gblur(a, 1.5)))
    save("rust", cells)


ALL = ["rain", "splash", "ceil_hole", "debris", "ceil_stain", "troffer", "wall_stain", "carpet_stain", "carpet_gone",
       "dust", "oil", "server_gone", "roof_bare", "roof_puddle", "rust"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
