# 병원 본관 전용 타일 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/hospital/*.png
#   python scripts/hospital_textures.py [이름...]
# 모든 맵은 가로·세로로 이음매 없이 반복 (주기 노이즈 = FFT 로 거른 무작위). 노멀 = OpenGL(+Y 위), 높이 기울기로 계산.
# 셸 UV 와 짝 (scripts/hospital_main_build.py UVS):
#   wall    실내벽     16×16 스터드/타일. v = 높이/16 → 층마다 같은 자리 (바닥 윗면 = 1 스터드): 걸레받이 1~1.5, 아래 페인트 1.5~5.2, 띠 5.2~5.45, 위 페인트
#   ceil    천장       16×16. 2×4 흡음 타일 + T바, 빠진 타일·얼룩
#   floor   바닥       16×16. 2×2 비닐 타일
#   ext     바깥벽     가로 20 × 세로 16 (창 칸 = 20, 창 가운데 = u 0). 흰 외장, 창턱 아래 빗물 자국
#   moss    이끼 조각 2×2 아틀라스 (알파, 반복 안 함)
#   roof    지붕       32×32. 4 스터드 띠 방수 시트(띠마다 톤·끝 겹침 엇갈림)·덧댄 조각·물 자국 (반복 숨김)
import sys, os
import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "hospital")
RNG = np.random.default_rng(20261208)


# ---------- 기본 도구 ----------
def noise(scale, aniso=(1.0, 1.0), rng=RNG, n=N):
    """주기 노이즈 0..1. scale = 한 덩어리 크기(픽셀), aniso = (가로, 세로) 늘림."""
    w = rng.standard_normal((n, n))
    fy = np.fft.fftfreq(n)[:, None] * aniso[1]
    fx = np.fft.fftfreq(n)[None, :] * aniso[0]
    f = np.sqrt(fx * fx + fy * fy)
    filt = np.exp(-(f * scale) ** 2 * 4.0)
    r = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    r -= r.min(); r /= max(r.max(), 1e-9)
    return r


def fbm(scale, oct=5, aniso=(1.0, 1.0), rng=RNG):
    out = np.zeros((N, N)); amp = 1.0; tot = 0.0; s = scale
    for _ in range(oct):
        out += noise(s, aniso, rng) * amp; tot += amp; amp *= 0.5; s /= 2.0
    return out / tot


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, r):
    """주기 가우시안 흐림 (픽셀 r)."""
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
    g = np.exp(-2 * (np.pi * r) ** 2 * (fx * fx + fy * fy))
    if a.ndim == 3:
        return np.stack([np.real(np.fft.ifft2(np.fft.fft2(a[..., i]) * g)) for i in range(a.shape[2])], -1)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def mix(a, b, t):
    t = t[..., None] if t.ndim == 2 and a.ndim == 3 else t
    return a * (1 - t) + b * t


def rgb(c):
    return np.array(c, dtype=float) / 255.0


def fill(c):
    return np.ones((N, N, 3)) * rgb(c)


def cracks(count, rng=RNG, length=(60, 260), width=(1, 2), branch=0.35, region=None):
    """갈라짐 선 마스크 0..1 — 각진 꺾은선(무작위 걸음) + 잔가지, 가장자리 넘어가면 반대편으로 이어짐(이음매 없음).
    region(x, y) → True 인 곳에서만 시작."""
    from PIL import ImageDraw
    im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im)
    def walk(x, y, a, L, w, depth):
        pts = [(x, y)]; t = 0
        while t < L:
            seg = rng.uniform(4, 14)
            a += rng.normal(0, 0.45)
            x += np.cos(a) * seg; y += np.sin(a) * seg; t += seg
            pts.append((x, y))
            if depth < 2 and rng.random() < branch * seg / 60:
                walk(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.2), L * rng.uniform(0.2, 0.45), max(1, w - 1), depth + 1)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dr.line([(px + ox, py + oy) for px, py in pts], fill=255, width=int(w))
    made = 0
    while made < count:
        x, y = rng.uniform(0, N), rng.uniform(0, N)
        if region is not None and not region(x, y):
            continue
        walk(x, y, rng.uniform(0, 2 * np.pi), rng.uniform(*length), rng.integers(width[0], width[1] + 1), 0)
        made += 1
    m = np.asarray(im, dtype=float) / 255.0
    return np.clip(blur(m, 0.6) * 1.6, 0, 1)


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dyr = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength   # 아래로 갈수록 +
    nx, ny, nz = -dx, dyr, np.ones_like(h)                          # 이미지 위 = +Y (OpenGL)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5


def save(name, col, h, rough, nstr):
    os.makedirs(OUT, exist_ok=True)
    col = np.clip(col, 0, 1); rough = np.clip(rough, 0, 1)
    Image.fromarray((col * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Color.png"))
    Image.fromarray((normal_from_height(h, nstr) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Normal.png"))
    Image.fromarray((rough * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Roughness.png"))
    print("saved", name)


def rows_h(height_studs):
    """행마다 높이(스터드, 아래 0 → 위 height). 이미지 0행 = 위."""
    return np.repeat(((N - 1 - np.arange(N) + 0.5) / N * height_studs)[:, None], N, 1)


def cols_u():
    return np.repeat(((np.arange(N) + 0.5) / N)[None, :], N, 0)


# ---------- 실내벽 ----------
def wall():
    rng = np.random.default_rng(11)
    H = rows_h(16.0)
    upper = rgb((206, 203, 186)); lower = rgb((112, 138, 124)); rail = rgb((176, 182, 170))
    base = rgb((58, 60, 58)); plaster = rgb((150, 144, 132))
    col = np.where((H < 5.2)[..., None], lower, upper) * np.ones((N, N, 3))
    col = np.where(((H >= 5.2) & (H < 5.45))[..., None], rail, col)
    col = np.where((H < 1.5)[..., None], base, col)
    h = np.zeros((N, N))
    h += np.where(H < 1.5, 0.35, 0.0) + np.where((H >= 5.2) & (H < 5.45), 0.25, 0.0)
    # 페인트 얼룩·결
    tone = fbm(220, 5, rng=rng)
    col *= (0.9 + 0.2 * tone)[..., None]
    col = mix(col, col * rgb((240, 232, 205)), 0.35 * fbm(90, 4, rng=rng))          # 누렇게 바램
    # 위에서 흘러내린 물 자국 (세로로 긴 노이즈)
    drip = fbm(18, 5, aniso=(1.0, 14.0), rng=rng)
    dripm = smooth(0.58, 0.8, drip) * smooth(4.0, 15.5, H) * smooth(0.4, 0.7, noise(260, rng=rng))
    col = mix(col, col * rgb((150, 130, 100)), 0.55 * dripm)
    tide = smooth(0.0, 0.015, np.abs(drip - 0.62)) < 0.5
    col = mix(col, col * 0.78, 0.5 * tide * smooth(6.0, 15.0, H) * smooth(0.45, 0.7, noise(260, rng=rng)))
    # 아래쪽 때 (바닥에서 튄 먼지·물)
    grime = smooth(3.2, 1.2, H) * (0.55 + 0.45 * fbm(40, 4, rng=rng))
    col = mix(col, col * rgb((105, 95, 80)), 0.55 * grime)
    # 곰팡이 (아래·위 모서리)
    mold = smooth(0.66, 0.82, fbm(35, 5, rng=rng)) * (smooth(4.5, 1.5, H) + smooth(12.5, 15.8, H) * 0.8)
    col = mix(col, rgb((52, 60, 44)), np.clip(mold, 0, 1) * 0.75)
    # 벗겨진 페인트 → 회색 미장
    pn = fbm(90, 6, rng=rng) + 0.06 * noise(3, rng=rng) + 0.035 * smooth(6, 1.5, H) - 0.03 * (H >= 5.45) - 1.0 * (H < 1.5)
    peel = smooth(0.705, 0.715, pn)
    lip = smooth(0.68, 0.705, pn) - peel
    plaster = np.where((H >= 5.45)[..., None], rgb((184, 178, 162)), plaster)       # 위쪽은 크림 밑 미장색
    # 2026-12-08: 큰 벗겨짐은 16 스터드마다 반복돼 티가 나서 텍스처에서 뺌 → 벽에 따로 붙이는 조각(peel() 아틀라스,
    #   scripts/hospital_peel.py). rng 순서 유지용으로 계산만 하고 0 으로 둠.
    fbm(20, 3, rng=rng)
    peel = peel * 0.0; lip = lip * 0.0
    # 긁힘 (아래 페인트, 가로로 긴 선)
    sc = smooth(0.8, 0.9, noise(3, aniso=(40.0, 1.0), rng=rng)) * smooth(0.55, 0.7, noise(120, rng=rng)) * ((H > 1.6) & (H < 5.1))
    col = mix(col, rgb((170, 172, 160)), sc * 0.6); h -= 0.08 * sc
    # 갈라짐 — 2026-12-08 사용자 요청으로 그리지 않음 (rng 순서 유지용 호출만)
    cracks(5, rng=rng, length=(120, 320))
    h += 0.05 * fbm(6, 3, rng=rng)                                                     # 미장 결
    rough = 0.72 - 0.12 * ((H >= 1.5) & (H < 5.2)) + 0.15 * peel + 0.1 * grime - 0.1 * dripm
    save("wall", col, h, rough, 6.0)


# ---------- 천장 ----------
def ceil():
    rng = np.random.default_rng(23)
    S = N / 16.0                                     # 픽셀/스터드
    x = np.arange(N)[None, :] / S; y = np.arange(N)[:, None] / S
    x = np.repeat(x, N, 0); y = np.repeat(y, N, 1)
    tx, ty = np.floor(x / 2.0).astype(int), np.floor(y / 4.0).astype(int)        # 타일 번호 (8 × 4)
    fx, fy = x - tx * 2.0, y - ty * 4.0
    bar = (np.minimum(fx, 2.0 - fx) < 0.045) | (np.minimum(fy, 4.0 - fy) < 0.045)
    tile_col = rgb((214, 210, 198))
    col = fill((214, 210, 198))
    per = rng.uniform(0.92, 1.04, (8, 4)); col *= per[tx, ty][..., None]
    # 흡음 타일 구멍 무늬 (잔 점)
    pin = smooth(0.78, 0.86, noise(1.2, rng=rng))
    col *= (1 - 0.18 * pin)[..., None]
    h = 0.5 - 0.3 * pin * 0.3
    # 타일 가장자리 살짝 그늘
    edge = smooth(0.25, 0.06, np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 4 - fy)))
    col *= (1 - 0.22 * edge)[..., None]; h -= 0.25 * edge
    # 얼룩 타일 (물 샌 고리)
    stained = rng.random((8, 4)) < 0.2
    cx = rng.uniform(0.4, 1.6, (8, 4)); cy = rng.uniform(0.8, 3.2, (8, 4)); rr = rng.uniform(0.5, 1.4, (8, 4))
    d = np.sqrt((fx - cx[tx, ty]) ** 2 + (fy - cy[tx, ty]) ** 2) / rr[tx, ty] + 0.9 * (fbm(40, 5, rng=rng) - 0.5)
    ring = (smooth(0.75, 0.95, d) - smooth(0.95, 1.05, d)) + 0.5 * smooth(0.95, 0.4, d)
    col = mix(col, col * rgb((176, 140, 92)), np.clip(ring, 0, 1) * stained[tx, ty] * 0.6)
    # 빠진 타일 2장, 귀 깨진 타일 2장
    missing = np.zeros((8, 4), bool); missing[2, 1] = True; missing[6, 3] = True
    broken = np.zeros((8, 4), bool); broken[4, 0] = True; broken[0, 2] = True
    bk = broken[tx, ty] & ((fx * 0.9 + (4 - fy) * 0.5 + 0.5 * noise(4, rng=rng) + 0.3 * noise(1.5, rng=rng)) < 1.0)
    hole = missing[tx, ty] | bk
    dark = rgb((26, 25, 24)) * (0.8 + 0.4 * fbm(30, 3, rng=rng))[..., None]
    col = np.where(hole[..., None] & ~bar[..., None], dark, col)
    h = np.where(hole & ~bar, -0.6, h)
    # T바
    barc = rgb((196, 196, 190)) * (0.9 + 0.1 * noise(40, rng=rng))[..., None]
    col = np.where(bar[..., None], barc, col); h = np.where(bar, 0.7, h)
    # 전체 때·곰팡이 점
    col = mix(col, col * rgb((150, 140, 120)), 0.25 * smooth(0.6, 0.9, fbm(160, 5, rng=rng)))
    col = mix(col, rgb((60, 62, 50)), 0.6 * smooth(0.8, 0.9, fbm(25, 5, rng=rng)) * ~hole)
    rough = np.where(bar, 0.45, 0.92) * np.ones((N, N))
    save("ceil", col, h, rough, 4.0)


# ---------- 바닥 ----------
def floor():
    rng = np.random.default_rng(37)
    S = N / 16.0
    x = np.repeat(np.arange(N)[None, :] / S, N, 0); y = np.repeat(np.arange(N)[:, None] / S, N, 1)
    tx, ty = np.floor(x / 2).astype(int), np.floor(y / 2).astype(int)              # 8 × 8 타일
    fx, fy = x - tx * 2, y - ty * 2
    cream = rgb((190, 184, 162)); green = rgb((122, 140, 128))
    pat = ((tx + ty) % 4 == 0) & ((tx % 2) == 0)                                     # 드문드문 초록 타일
    col = np.where(pat[..., None], green, cream) * np.ones((N, N, 3))
    col *= rng.uniform(0.93, 1.05, (8, 8))[tx, ty][..., None]
    # 비닐 얼룩무늬 (잔 반점)
    sp = noise(2.0, rng=rng)
    col *= (0.93 + 0.12 * sp)[..., None]
    col = mix(col, rgb((90, 88, 80)), 0.25 * smooth(0.75, 0.85, noise(1.5, rng=rng)))
    # 줄눈
    j = np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy))
    joint = smooth(0.03, 0.012, j)
    h = 0.5 - 0.4 * joint
    col = mix(col, rgb((70, 66, 58)), joint * 0.85)
    # 들뜨거나 떨어진 타일 → 시멘트 바탕
    gone = np.zeros((8, 8), bool); gone[1, 5] = gone[6, 2] = gone[5, 6] = True
    chip = rng.random((8, 8)) < 0.12
    cx_ = rng.integers(0, 2, (8, 8))[tx, ty]; cy_ = rng.integers(0, 2, (8, 8))[tx, ty]
    ex = np.where(cx_ == 1, 2 - fx, fx); ey = np.where(cy_ == 1, 2 - fy, fy)
    sz = rng.uniform(0.4, 1.0, (8, 8))[tx, ty]
    cut = gone[tx, ty] | (chip[tx, ty] & ((ex + ey + 0.5 * noise(3, rng=rng) + 0.25 * noise(1, rng=rng)) < sz))
    screed = rgb((128, 124, 116)) * (0.85 + 0.3 * fbm(12, 4, rng=rng))[..., None]
    col = np.where(cut[..., None], screed, col); h = np.where(cut, 0.1, h)
    lift = np.zeros((8, 8), bool); lift[3, 3] = True
    h = np.where(lift[tx, ty], h + 0.25 * fy / 2, h)
    # 금 — 2026-12-08 사용자 요청으로 그리지 않음 (rng 순서 유지용 호출만)
    cracks(3, rng=rng, length=(150, 400), branch=0.12)
    # 먼지·때 (넓게 + 줄눈에 낀 것)
    dirt = fbm(180, 6, rng=rng)
    col = mix(col, rgb((96, 86, 70)), 0.45 * smooth(0.45, 0.8, dirt))
    col = mix(col, rgb((80, 74, 64)), 0.35 * smooth(0.5, 0.75, fbm(40, 4, rng=rng)) * joint)
    scuff = smooth(0.82, 0.92, noise(2, aniso=(6.0, 1.0), rng=rng)) * smooth(0.6, 0.8, noise(150, rng=rng))
    col = mix(col, col * 0.75, scuff * 0.5)
    rough = 0.5 + 0.35 * smooth(0.45, 0.8, dirt) + 0.3 * cut + 0.2 * joint
    save("floor", col, h, rough, 5.0)


# ---------- 바깥벽 ----------
def ext():
    rng = np.random.default_rng(53)
    H = rows_h(16.0); U = cols_u()                    # U 0..1 = 20 스터드, 창 가운데 u=0
    du = np.minimum(U, 1 - U) * 20.0                  # 창 가운데에서 가로 거리(스터드)
    col = fill((206, 203, 192))
    col *= (0.92 + 0.12 * fbm(260, 5, rng=rng))[..., None]
    col = mix(col, rgb((196, 188, 168)), 0.4 * fbm(120, 4, rng=rng))
    # 외장 패널 이음 (세로 = 창 사이 u 0.5, 가로 = 높이 2.5)
    pj = smooth(0.07, 0.02, np.abs(du - 10.0)) + smooth(0.07, 0.02, np.abs(H - 2.5))
    pj = np.clip(pj, 0, 1)
    h = 0.5 - 0.35 * pj + 0.04 * fbm(5, 3, rng=rng)
    col = mix(col, col * 0.62, pj * 0.8)
    # 창턱 아래 빗물 자국 (창 폭 12 → |du| < 6.5)
    st = fbm(10, 5, aniso=(1.0, 18.0), rng=rng)
    under = smooth(7.0, 5.0, du) * smooth(5.4, 4.6, H) * smooth(-0.5, 2.5, H)
    vary = smooth(0.35, 0.65, noise(60, rng=rng)) * (0.5 + 0.5 * noise(25, aniso=(1.0, 6.0), rng=rng))
    under = smooth(7.0, 4.0, du) * smooth(5.4 - 1.2 * noise(30, rng=rng), 4.4 - 1.2 * noise(30, rng=rng), H) * smooth(-0.5, 2.5, H)
    streak = smooth(0.55, 0.78, st) * under * vary
    col = mix(col, col * rgb((120, 112, 100)), 0.75 * streak)
    # 위 띠 아래에서 번진 자국 (전체)
    st2 = fbm(14, 5, aniso=(1.0, 14.0), rng=rng)
    top = smooth(0.55, 0.78, st2) * smooth(9.0, 15.3, H)
    col = mix(col, col * rgb((140, 132, 118)), 0.5 * top)
    # 창 옆 세로 때 (창틀 양쪽)
    side = smooth(0.8, 0.0, np.abs(du - 6.2)) * smooth(4.5, 6.0, H) * smooth(12.5, 11.0, H)
    col = mix(col, col * 0.8, 0.5 * side * fbm(15, 3, rng=rng))
    # 띠 바로 위 튄 때
    splash = smooth(2.0, 0.2, H) * fbm(20, 4, rng=rng)
    col = mix(col, col * rgb((130, 120, 105)), 0.6 * splash)
    # 박락 (떨어져 나간 자리)
    sn = fbm(70, 6, rng=rng)
    spall = smooth(0.745, 0.755, sn + 0.05 * noise(3, rng=rng))
    col = mix(col, rgb((128, 124, 116)) * (0.8 + 0.4 * fbm(8, 3, rng=rng))[..., None], spall)
    h -= 0.35 * spall
    # 금 — 사용자 2026-12-08 "외관 벽 텍스처 균열 없애줘": 그리지 않음 (rng 순서는 그대로 두려고 만들기만 함)
    cracks(4, rng=rng, length=(100, 300))
    # 이끼 낀 아래쪽 얼룩 (옅게)
    col = mix(col, rgb((92, 104, 72)), 0.3 * smooth(0.62, 0.8, fbm(50, 5, rng=rng)) * (smooth(3.0, 0.5, H) + 0.6 * streak))
    rough = 0.82 + 0.1 * streak - 0.05 * top
    save("ext", col, h, rough, 5.0)


# ---------- 지붕 ----------
def roof():
    """32×32 스터드/타일 (2026-12-08 사용자: 16 타일 반복이 티 남). 바닥 타일처럼 규칙 있는 구조(4 스터드 폭 방수 시트 띠,
    띠마다 색 조금 다름, 끝 겹침 자리 엇갈림)로 반복을 숨기고, 눈에 띄는 얼룩·덧댐은 옅게."""
    rng = np.random.default_rng(71)
    T = 32.0; S = N / T; W = 4.0                          # 타일 크기, 픽셀/스터드, 띠 폭
    x = np.repeat(np.arange(N)[None, :] / S, N, 0); y = np.repeat(np.arange(N)[:, None] / S, N, 1)
    strip = (y // W).astype(int); ny = int(T // W)
    fy = y % W
    # 띠마다 톤·끝 겹침 자리
    tone = rng.uniform(0.96, 1.04, ny); warm = rng.uniform(-0.012, 0.012, ny)
    col = fill((86, 86, 83)) * (tone[strip])[..., None]
    col[..., 0] *= 1 + warm[strip]; col[..., 2] *= 1 - warm[strip]
    col *= (0.94 + 0.12 * fbm(60, 5, rng=rng))[..., None]          # 얼룩 (작고 옅게 — 큰 덩어리는 반복이 보임)
    h = 0.5 + 0.06 * fbm(3, 3, rng=rng)
    # 띠 이음 (겹친 턱: 위쪽 가장자리 밝은 선 + 그 아래 그림자)
    lap = smooth(0.14, 0.0, fy); shade = smooth(0.14, 0.4, fy) * smooth(0.7, 0.4, fy)
    col = mix(col, col * 1.16, lap * 0.7); col = mix(col, col * 0.86, shade * 0.5); h += 0.35 * lap
    # 끝 겹침 (띠마다 10~16 스터드 간격, 엇갈림)
    endm = np.zeros((N, N))
    for i in range(ny):
        pos = rng.uniform(0, T); 
        while True:
            for ox in (-T, 0, T):
                d = x - (pos + ox)
                m = (strip == i)
                endm = np.maximum(endm, m * smooth(0.12, 0.0, np.abs(d)))
            pos += rng.uniform(10, 16)
            if pos > T + rng.uniform(0, 4): break
    col = mix(col, col * 1.14, endm * 0.6); h += 0.25 * endm
    # 덧댄 조각 (띠에 맞춘 네모, 옅게)
    pm = np.zeros((N, N))
    for _ in range(3):
        i = rng.integers(ny); cx = rng.uniform(0, T); w = rng.uniform(1.2, 3.0)
        y0 = i * W + rng.uniform(0.3, 1.0); y1 = min((i + 1) * W - 0.3, y0 + rng.uniform(1.2, 2.6))
        for ox in (-T, 0, T):
            pm = np.maximum(pm, smooth(0.05, 0.0, np.abs(x - cx - ox) - w / 2) * smooth(0.05, 0.0, np.maximum(y0 - y, y - y1)))
    col = mix(col, col * 0.93, pm * 0.6); h += 0.08 * pm
    # 물 고였던 자리 (어두운 얼룩, 테 없이 부드럽게, 옅게)
    pd = fbm(45, 5, rng=rng)
    wet = smooth(0.55, 0.75, pd)                                  # 작은 젖은 자국 여럿 (큰 웅덩이 하나는 반복이 보임)
    col = mix(col, col * 0.86, wet * 0.4)
    # 자갈·먼지 (잘게, 고르게)
    grit = smooth(0.82, 0.92, noise(1.2, rng=rng))
    col = mix(col, rgb((140, 132, 118)), grit * 0.45); h += 0.12 * grit
    col = mix(col, rgb((112, 104, 90)), 0.25 * smooth(0.5, 0.8, fbm(70, 5, rng=rng)))
    cr = cracks(5, rng=rng, length=(40, 140))
    col = mix(col, col * 0.75, cr * 0.5); h -= 0.15 * cr
    rough = 0.88 - 0.3 * wet - 0.08 * pm
    save("roof", col, h, rough, 4.0)


def moss():
    """이끼 조각 2×2 아틀라스 (반복 안 함, 알파 있음 → SurfaceAppearance AlphaMode=Transparency).
    칸마다 가장자리가 들쭉날쭉한 덩어리 + 주변 작은 덩이. 이끼 원판 UV 반지름 = 칸의 0.44 (지름 0.22 → 칸 반 크기 0.25 안).
    Blender 에서 원판마다 칸 하나 + 무작위 회전·뒤집기 (scripts/hospital_moss_uv.py)."""
    rng = np.random.default_rng(97)
    x = np.repeat(((np.arange(N) + 0.5) / N)[None, :], N, 0); y = np.repeat(((np.arange(N) + 0.5) / N)[:, None], N, 1)
    qx = np.where(x < 0.5, 0.25, 0.75); qy = np.where(y < 0.5, 0.25, 0.75)
    dx = (x - qx) / 0.22; dy = (y - qy) / 0.22                     # 원판 가장자리 = 1
    r = np.sqrt(dx * dx + dy * dy); ang = np.arctan2(dy, dx)
    # 칸마다 다른 모양: 각도 따라 반지름 흔들기 + 노이즈
    q = (x >= 0.5).astype(int) + 2 * (y >= 0.5).astype(int)
    lob = np.zeros((N, N))
    for k in range(4):
        m = q == k
        a1, a2, a3 = rng.uniform(0, 6.3, 3); p1, p2 = rng.integers(2, 4), rng.integers(4, 7)
        sx, sy = rng.uniform(0.8, 1.15, 2)
        rr = np.sqrt((dx / sx) ** 2 + (dy / sy) ** 2)
        lob[m] = (rr - 0.06 * np.sin(p1 * ang + a1) - 0.04 * np.sin(p2 * ang + a2) - 0.02 * np.sin(9 * ang + a3))[m]
    n1 = fbm(45, 6, rng=rng); n2 = noise(5, rng=rng)
    shape = lob + 0.55 * (n1 - 0.5) + 0.14 * (n2 - 0.5)
    main = smooth(0.74, 0.66, shape)
    main *= 1 - 0.85 * smooth(0.66, 0.84, noise(40, rng=rng) + 0.15 * (n2 - 0.5))                       # 안쪽 빈 곳 (바닥 보임)
    specks = smooth(0.72, 0.8, noise(10, rng=rng)) * smooth(0.98, 0.8, r) * (1 - main)  # 가장자리 둘레 작은 덩이
    a = np.clip(np.maximum(main, specks), 0, 1) * smooth(1.0, 0.92, r)                  # 원판 밖은 반드시 0
    # 색: 어두운 올리브 ~ 밝은 연두 끝, 마른 갈색 섞임
    cl = fbm(8, 4, rng=rng); dry = smooth(0.55, 0.75, fbm(80, 4, rng=rng))
    col = mix(fill((44, 56, 28)), fill((96, 108, 48)), cl)
    col = mix(col, fill((112, 98, 60)), dry * 0.45)
    col = mix(col, col * 0.7, smooth(0.6, 0.95, 1 - main) * a)                          # 가장자리 얇고 어둡게
    hgt = (cl * 0.6 + 0.4) * smooth(0.0, 0.5, main)
    rough = 0.9 - 0.1 * cl
    os.makedirs(OUT, exist_ok=True)
    rgba = np.dstack([np.clip(col, 0, 1), a])
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "moss_Color.png"))
    Image.fromarray((normal_from_height(hgt, 6.0) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "moss_Normal.png"))
    Image.fromarray((np.clip(rough, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "moss_Roughness.png"))
    print("saved moss")


def peel():
    """벽 페인트 벗겨짐 조각 4×4 아틀라스 (알파, 반복 안 함 → AlphaMode=Transparency). 칸 256px, 칸 가장자리는 반드시 알파 0.
    칸 0~7 = 아래 청록 페인트용(어두운 미장), 8~15 = 위 크림 페인트용(밝은 미장). 칸 번호 k → 열 k%4, 행 k//4 (이미지 위가 행 0).
    벗겨진 곳 = 미장(결·얼룩) + 가장자리에 옛 페인트 층 띠 + 바깥 둘레 얇은 그림자. Blender 배치: scripts/hospital_peel.py."""
    rng = np.random.default_rng(131)
    C = N // 4
    px = (np.arange(N) + 0.5) % C / C * 2 - 1
    dx = np.repeat(px[None, :], N, 0); dy = np.repeat(px[:, None], N, 1)       # 칸 안 -1..1
    cx = np.repeat((np.arange(N) // C)[None, :], N, 0); cy = np.repeat((np.arange(N) // C)[:, None], N, 1)
    k = cy * 4 + cx
    ang = np.arctan2(dy, dx); r = np.sqrt(dx * dx + dy * dy)
    lob = np.zeros((N, N))
    for i in range(16):
        m = k == i
        a1, a2, a3 = rng.uniform(0, 6.3, 3); p1, p2 = rng.integers(2, 4), rng.integers(4, 8)
        sx, sy = rng.uniform(0.85, 1.2), rng.uniform(0.8, 1.15)
        ox, oy = rng.uniform(-0.08, 0.08, 2)
        rr = np.sqrt(((dx - ox) / sx) ** 2 + ((dy - oy) / sy) ** 2)
        lob[m] = (rr - 0.04 * np.sin(p1 * ang + a1) - 0.025 * np.sin(p2 * ang + a2))[m]
    n1 = fbm(48, 6, rng=rng); n2 = noise(3, rng=rng); n3 = noise(25, rng=rng)
    shape = lob + 1.0 * (n1 - 0.5) + 0.16 * (n2 - 0.5) + 0.12
    main = smooth(0.62, 0.58, shape)
    flakes = smooth(0.74, 0.8, n3 + 0.1 * (n2 - 0.5)) * smooth(0.95, 0.7, shape) * (1 - main)   # 둘레 작은 조각
    exposed = np.clip(np.maximum(main, flakes), 0, 1)
    old = smooth(0.52, 0.57, shape) * main * smooth(0.35, 0.6, n3)                                                     # 가장자리 옛 페인트 층
    lipm = np.clip(smooth(0.67, 0.6, shape) - exposed, 0, 1)                                  # 바깥 둘레 그림자
    edge = smooth(0.92, 0.8, np.maximum(np.abs(dx), np.abs(dy)))                              # 칸 밖으로 번짐 막음
    lower = (k < 8)[..., None]
    plaster = np.where(lower, rgb((146, 140, 128)), rgb((182, 176, 160)))
    grain = 0.86 + 0.22 * fbm(18, 4, rng=rng)
    col = plaster * grain[..., None]
    col = mix(col, col * rgb((150, 132, 104)), 0.35 * smooth(0.5, 0.75, fbm(90, 4, rng=rng)))   # 물 먹은 얼룩
    oldc = np.where(lower, rgb((176, 186, 168)), rgb((214, 208, 188)))
    col = mix(col, oldc, old * 0.85)
    col = mix(col, col * 0.72, smooth(0.5, 0.6, shape) * (1 - old) * main * 0.6)             # 페인트 턱 아래 그늘
    col = np.where((exposed > 0.02)[..., None], col, rgb((40, 40, 36)))
    a = np.clip(np.maximum(exposed, 0.22 * lipm), 0, 1) * edge
    hgt = -0.3 * exposed + 0.2 * old + 0.12 * lipm + 0.06 * grain
    rough = 0.86 - 0.08 * old
    os.makedirs(OUT, exist_ok=True)
    rgba = np.dstack([np.clip(col, 0, 1), a])
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "peel_Color.png"))
    Image.fromarray((normal_from_height(hgt, 6.0) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "peel_Normal.png"))
    Image.fromarray((np.clip(rough, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "peel_Roughness.png"))
    print("saved peel")


if __name__ == "__main__":
    names = sys.argv[1:] or ["wall", "ceil", "floor", "ext", "roof"]
    for n in names:
        globals()[n]()
