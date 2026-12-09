# 사무실 빌딩 전용 타일 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/office/*.png
#   python scripts/office_textures.py [이름...]
# 2026-12-09 재기획 (docs/zones/Town_이어서할일.md 0-13): 바탕 타일은 잔결만, 반복되는 큰 얼룩·빗물 줄·금은 넣지 않음
#   (줄무늬·균열 반복이 'AI 티' — 그런 것은 데칼로 띄엄띄엄 붙임). 병원과 겹치지 않는 재료로 고름.
# 모든 맵은 가로·세로로 이음매 없이 반복 (FFT 주기 노이즈). 노멀 = OpenGL(+Y 위). 1024 px.
# 셸 UV 와 짝 (scripts/office_build.py UVS):
#   ext     바깥 기둥·벽  32×32 스터드. 매끈한 프리캐스트 콘크리트(따뜻한 회색), 기포 구멍·잔얼룩만
#   band    층 사이 띠    16×8. 노출 골재 콘크리트(자갈 알갱이)
#   trim    창틀·문틀     8×8. 짙은 브론즈 알루미늄(가는 결, 산화 점) + 금속 맵
#   plaster 실내 벽       16×16, v = 층 바닥에서 높이. 미색 페인트 + 검은 고무 걸레받이(0..0.45), 의자 높이 긁힘, 아래 먼지
#   ceil    천장          16×16. 2×2 텍스(벌레 먹은 듯한 홈 무늬) + 흰 T바 + 2×4 매입 조명(꺼짐, 깨진 커버) + 선형 디퓨저
#   carpet  2~5층 바닥    16×16. 2 스터드 카펫 타일, 칸마다 결 90° 번갈아(톤 차), 얼룩·빠진 타일(접착제 자국)
#   stone   로비·홀       16×16. 4 스터드 화강석 판(반점), 가는 줄눈, 광택
#   tile    1층 나머지    8×8. 1 스터드 자기질 타일
#   conc    계단·하역장   16×16. 쇠흙손 마감 콘크리트 바닥, 흙손 자국·기름 얼룩
#   server  서버실        8×8. 2 스터드 이중 바닥 패널(일부 타공), 들린 판
#   metal   엘리베이터 문·난간·셔터  8×8. 헤어라인 스테인리스 + 금속 맵
#   roof    옥상          32×32. 자갈 누름 지붕 (병원 = 방수 시트 띠라 다르게)
import sys, os
import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "office")


# ---------- 기본 도구 (hospital_textures.py 와 같은 방식, 여기 따로 둠) ----------
def noise(scale, aniso=(1.0, 1.0), rng=None):
    w = rng.standard_normal((N, N))
    fy = np.fft.fftfreq(N)[:, None] * aniso[1]
    fx = np.fft.fftfreq(N)[None, :] * aniso[0]
    f = np.sqrt(fx * fx + fy * fy)
    r = np.real(np.fft.ifft2(np.fft.fft2(w) * np.exp(-(f * scale) ** 2 * 4.0)))
    r -= r.min(); r /= max(r.max(), 1e-9)
    return r


def fbm(scale, oct=5, aniso=(1.0, 1.0), rng=None):
    out = np.zeros((N, N)); amp = 1.0; tot = 0.0; s = scale
    for _ in range(oct):
        out += noise(s, aniso, rng) * amp; tot += amp; amp *= 0.5; s /= 2.0
    return out / tot


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, r):
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
    g = np.exp(-2 * (np.pi * r) ** 2 * (fx * fx + fy * fy))
    if a.ndim == 3:
        return np.stack([np.real(np.fft.ifft2(np.fft.fft2(a[..., i]) * g)) for i in range(a.shape[2])], -1)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 and np.ndim(a) == 3 else t
    return a * (1 - t) + b * t


def rgb(c):
    return np.array(c, dtype=float) / 255.0


def fill(c):
    return np.ones((N, N, 3)) * rgb(c)


def grid_xy(T):
    """픽셀 → 스터드 좌표 (x 오른쪽, y 아래로; 타일 크기 T 스터드)."""
    S = N / T
    x = np.repeat(np.arange(N)[None, :] / S, N, 0); y = np.repeat(np.arange(N)[:, None] / S, N, 1)
    return x, y


def height_rows(T):
    """행마다 높이(스터드, 이미지 아래 0 → 위 T). v = 높이/T 와 맞음."""
    return np.repeat(((N - 1 - np.arange(N) + 0.5) / N * T)[:, None], N, 1)


def spots(rng, count, rmin, rmax):
    """둥근 점 마스크 (반복 이음매 없음) — 크기 픽셀."""
    from PIL import ImageDraw
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = rng.uniform(0, N, 2); r = rng.uniform(rmin, rmax)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d.ellipse([x + ox - r, y + oy - r * rng.uniform(0.7, 1.0), x + ox + r, y + oy + r], fill=255)
    return np.asarray(im, dtype=float) / 255.0


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dyr = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    nx, ny, nz = -dx, dyr, np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5


def save(name, col, h, rough, nstr, metal=None):
    os.makedirs(OUT, exist_ok=True)
    col = np.clip(col, 0, 1); rough = np.clip(rough, 0, 1) * np.ones((N, N))
    Image.fromarray((col * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Color.png"))
    Image.fromarray((normal_from_height(h, nstr) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Normal.png"))
    Image.fromarray((rough * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Roughness.png"))
    if metal is not None:
        metal = np.clip(metal, 0, 1) * np.ones((N, N))
        Image.fromarray((metal * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + "_Metalness.png"))
    print("saved", name)


# ---------- 바깥 기둥·벽: 매끈한 프리캐스트 ----------
def ext():
    rng = np.random.default_rng(101)
    col = fill((143, 138, 129))                                                   # 2026-12-09: 띠와 톤 맞춤 (화면에서 너무 하얬음)
    col *= (0.95 + 0.07 * fbm(300, 5, rng=rng))[..., None]                       # 아주 옅은 큰 톤 (32 스터드 판 안)
    col = mix(col, col * rgb((236, 226, 206)), 0.25 * fbm(140, 4, rng=rng))     # 따뜻한 얼룩
    col *= (0.97 + 0.05 * noise(2.2, rng=rng))[..., None]                       # 시멘트 잔결
    h = 0.5 + 0.05 * fbm(4, 3, rng=rng)
    # 기포 구멍 (프리캐스트 표면 작은 구멍): 드문드문, 크기 여러 가지
    holes = spots(rng, 1400, 0.5, 1.3) * smooth(0.4, 0.65, noise(90, rng=rng))   # 2026-12-09: 작게·옅게 (가까이서 물방울무늬로 보였음)
    holes = np.clip(blur(holes, 0.4) * 1.2, 0, 1)
    col = mix(col, col * 0.72, holes * 0.6); h -= 0.25 * holes
    # 먼지 낀 결 (매우 약하게) — 빗물 줄은 데칼로
    col = mix(col, col * rgb((150, 140, 125)), 0.12 * smooth(0.55, 0.85, fbm(60, 5, rng=rng)))
    rough = 0.8 + 0.08 * fbm(30, 3, rng=rng) + 0.1 * holes
    save("ext", col, h, rough, 4.0)


# ---------- 층 사이 띠: 노출 골재 ----------
def band():
    rng = np.random.default_rng(102)
    col = fill((128, 124, 116)) * (0.92 + 0.1 * fbm(40, 4, rng=rng))[..., None]   # 시멘트 바탕 (알갱이 사이)
    h = 0.3 + 0.05 * noise(2, rng=rng)
    # 자갈: 크기 세 단계, 색 여러 가지 (회·황토·검정·흰)
    pal = [rgb(c) for c in ((150, 145, 136), (140, 128, 112), (112, 108, 102), (166, 160, 150), (128, 118, 106), (150, 136, 118))]
    from PIL import ImageDraw
    for rmin, rmax, cnt in ((2.8, 4.6, 3200), (1.8, 2.8, 6000), (1.0, 1.7, 9000)):
        lab = Image.new("L", (N, N), 0); d = ImageDraw.Draw(lab)
        hgt = Image.new("L", (N, N), 0); dh = ImageDraw.Draw(hgt)
        for _ in range(cnt):
            x, y = rng.uniform(0, N, 2); r = rng.uniform(rmin, rmax); e = rng.uniform(0.6, 1.0); a = rng.integers(1, len(pal) + 1)
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    box = [x + ox - r, y + oy - r * e, x + ox + r, y + oy + r * e]
                    d.ellipse(box, fill=int(a)); dh.ellipse(box, fill=255)
        L = np.asarray(lab); m = np.asarray(hgt, dtype=float) / 255.0
        m = blur(m, 0.7)
        for i, pc in enumerate(pal, 1):
            sel = (L == i)
            col = np.where(sel[..., None], pc * (0.85 + 0.25 * noise(3, rng=rng))[..., None], col)
        h = np.maximum(h, 0.3 + 0.35 * np.clip(m, 0, 1) * (rmin / 2.8 + 0.4))
    col *= (0.88 + 0.16 * fbm(200, 4, rng=rng))[..., None]                       # 띠 판 안 톤
    col = mix(col, col * rgb((130, 122, 108)), 0.25 * smooth(0.5, 0.85, fbm(50, 5, rng=rng)))   # 알갱이 사이 낀 때
    rough = 0.85 - 0.1 * (h > 0.5)
    save("band", col, h, rough, 4.0)


# ---------- 창틀·문틀: 짙은 브론즈 알루미늄 ----------
def trim():
    rng = np.random.default_rng(103)
    col = fill((62, 52, 42))
    brush = noise(1.5, aniso=(1.0, 60.0), rng=rng)                               # 가로로 긴 가는 결 (압출 방향)
    col *= (0.93 + 0.1 * brush)[..., None]
    col *= (0.94 + 0.08 * fbm(120, 4, rng=rng))[..., None]
    ox = smooth(0.62, 0.8, fbm(25, 5, rng=rng)) * smooth(0.4, 0.7, noise(150, rng=rng))   # 산화 (흰 가루 반점)
    col = mix(col, rgb((150, 140, 126)), ox * 0.55)
    pits = spots(rng, 400, 0.8, 1.8) * smooth(0.45, 0.6, noise(80, rng=rng))
    col = mix(col, rgb((170, 160, 146)), pits * 0.7)
    h = 0.5 + 0.03 * brush - 0.2 * pits + 0.05 * ox
    metal = 0.85 - 0.6 * ox - 0.6 * pits
    rough = 0.42 + 0.35 * ox + 0.25 * pits + 0.05 * brush
    save("trim", col, h, rough, 3.0, metal)


# ---------- 실내 벽 ----------
def plaster():
    rng = np.random.default_rng(104)
    H = height_rows(16.0)
    paint = rgb((181, 168, 144))                                                  # 2026-12-09: 화면에서 새하얗게 나와 누렇고 어둡게
    col = paint * (0.96 + 0.05 * fbm(260, 5, rng=rng))[..., None] * np.ones((N, N, 3))
    col = mix(col, col * rgb((240, 230, 205)), 0.4 * fbm(120, 4, rng=rng))      # 누렇게 바램
    grime = smooth(0.45, 0.8, fbm(220, 5, rng=rng))                              # 넓은 때·곰팡이 기운 (버려진 건물)
    col = mix(col, col * rgb((150, 145, 128)), 0.22 * grime)
    h = 0.5 + 0.03 * fbm(3, 3, rng=rng) + 0.02 * noise(1.2, rng=rng)            # 석고보드 롤러 결
    # 걸레받이 (검은 고무, 0..0.45, 위 끝 둥근 턱)
    bb = H < 0.45
    rub = rgb((30, 30, 31)) * (0.9 + 0.15 * fbm(20, 3, rng=rng))[..., None]
    col = np.where(bb[..., None], rub, col)
    h = np.where(bb, 0.75 - 0.25 * smooth(0.3, 0.45, H), h)
    lip = smooth(0.05, 0.0, np.abs(H - 0.45))
    col = mix(col, col * 0.7, lip * 0.6)
    # 걸레받이 위 먼지 띠 + 바닥 쪽 때
    dust = smooth(1.4, 0.45, H) * (H >= 0.45) * (0.5 + 0.5 * fbm(30, 4, rng=rng))
    col = mix(col, col * rgb((150, 140, 118)), 0.5 * dust)
    # 의자 등받이·책상 높이 긁힘 (가로로 짧은 선, 드문드문)
    sc = smooth(0.82, 0.92, noise(2.5, aniso=(30.0, 1.0), rng=rng)) * smooth(0.55, 0.75, noise(160, rng=rng)) * ((H > 2.0) & (H < 3.6))
    col = mix(col, col * 0.72, sc * 0.6); h -= 0.04 * sc
    # 손때 (문·스위치 높이, 아주 옅게)
    hand = smooth(0.6, 0.85, fbm(45, 4, rng=rng)) * smooth(2.5, 3.5, H) * smooth(5.5, 4.5, H)
    col = mix(col, col * rgb((190, 180, 160)), 0.25 * hand)
    # 천장 쪽 그을음 (정전 뒤 불 피운 자국 아님 — 먼지가 위로 쌓인 회색, 옅게)
    top = smooth(12.0, 15.4, H) * (0.5 + 0.5 * fbm(80, 4, rng=rng))
    col = mix(col, col * rgb((150, 147, 140)), 0.45 * top)
    rough = np.where(bb, 0.6, 0.78) + 0.1 * dust
    save("plaster", col, h, rough, 3.0)


# ---------- 천장 ----------
def ceil():
    rng = np.random.default_rng(105)
    T = 16.0
    x, y = grid_xy(T)
    tx, ty = np.floor(x / 2.0).astype(int), np.floor(y / 2.0).astype(int)        # 2×2 텍스 8×8
    fx, fy = x - tx * 2.0, y - ty * 2.0
    bar = (np.minimum(fx, 2.0 - fx) < 0.05) | (np.minimum(fy, 2.0 - fy) < 0.05)
    col = fill((222, 220, 212))
    col *= rng.uniform(0.94, 1.03, (8, 8))[tx, ty][..., None]
    # 벌레 먹은 듯한 홈 (fissured): 가는 지렁이 무늬
    fis = smooth(0.012, 0.0, np.abs(noise(6, rng=rng) - 0.5)) * smooth(0.4, 0.6, noise(3, rng=rng))
    fis2 = smooth(0.01, 0.0, np.abs(noise(4, rng=rng) - 0.5)) * 0.6
    f = np.clip(fis + fis2, 0, 1)
    col = mix(col, col * 0.72, f * 0.7)
    h = 0.5 - 0.25 * f + 0.03 * noise(1.5, rng=rng)
    edge = smooth(0.15, 0.05, np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)))   # 타일 가장자리 턱
    col *= (1 - 0.12 * edge)[..., None]; h -= 0.15 * edge
    # 매입 조명 2×4 (가로 2칸 × 세로 1칸 = 4×2 스터드): 16 스터드 안 두 개, 엇갈림
    light = np.zeros((N, N), bool); diff = np.zeros((N, N))
    for (lx0, ly0) in ((2.0, 2.0), (10.0, 10.0)):
        lm = (x >= lx0 + 0.05) & (x < lx0 + 3.95) & (y >= ly0 + 0.05) & (y < ly0 + 1.95)
        light |= lm
        gx = x - lx0; gy = y - ly0
        diff = np.maximum(diff, lm * ((np.abs((gx * 6) % 1 - 0.5) < 0.12) | (np.abs((gy * 6) % 1 - 0.5) < 0.12)))   # 루버 격자
    lc = rgb((200, 202, 200)) * (0.95 + 0.05 * noise(4, rng=rng))[..., None]
    col = np.where(light[..., None], mix(lc, rgb((120, 122, 124)), diff * 0.8), col)
    h = np.where(light, 0.35 - 0.15 * diff, h)
    # 깨진 커버 (조명 하나 일부 검게)
    broken = np.zeros((N, N), bool)                                               # 깨진 커버는 데칼로 (바탕엔 반복이 보임)
    col = np.where(broken[..., None], rgb((24, 24, 25)), col); h = np.where(broken, 0.1, h)
    # 선형 디퓨저 (8 스터드 간격 가는 홈)
    lin = (np.abs(x - 7.0) < 0.12) & ((y % 16) > 5.0) & ((y % 16) < 9.0)
    col = np.where(lin[..., None], rgb((40, 40, 42)), col); h = np.where(lin, 0.2, h)
    # 빠진 텍스 2장 (어두운 천장 속)
    missing = np.zeros((8, 8), bool)                                              # 빠진 텍스는 데칼로
    hole = missing[tx, ty] & ~light
    col = np.where(hole[..., None] & ~bar[..., None], rgb((22, 21, 20)) * (0.8 + 0.4 * fbm(30, 3, rng=rng))[..., None], col)
    h = np.where(hole & ~bar, -0.4, h)
    # 물 샌 얼룩 (두 장만, 테 있음)
    for (sx, sy, rr) in ():                                                       # 물 얼룩은 데칼로
        d = np.sqrt((x - sx) ** 2 + (y - sy) ** 2) / rr + 0.6 * (fbm(40, 5, rng=rng) - 0.5)
        ring = np.clip((smooth(0.8, 0.95, d) - smooth(0.95, 1.05, d)) + 0.4 * smooth(0.95, 0.3, d), 0, 1)
        col = mix(col, col * rgb((190, 160, 115)), ring * 0.45 * ~light)
    # T바 (흰 도장 금속, 살짝 녹 점)
    barc = rgb((232, 232, 228)) * (0.92 + 0.08 * noise(40, rng=rng))[..., None]
    col = np.where(bar[..., None], barc, col); h = np.where(bar, 0.7, h)
    col = mix(col, col * rgb((160, 155, 145)), 0.15 * smooth(0.55, 0.9, fbm(150, 5, rng=rng)))
    rough = np.where(bar, 0.45, np.where(light, 0.35, 0.95))
    save("ceil", col, h, rough, 4.0)


# ---------- 카펫 타일 ----------
def carpet():
    rng = np.random.default_rng(106)
    x, y = grid_xy(16.0)
    tx, ty = np.floor(x / 2.0).astype(int), np.floor(y / 2.0).astype(int)        # 2 스터드 타일 8×8
    fx, fy = x - tx * 2.0, y - ty * 2.0
    base = rgb((112, 98, 82))                                                     # 2026-12-09: 바닥은 화면에서 크게 파래짐(원본 회색 → 짙은 남색) → 원본을 따뜻하게 해 화면에서 청회색
    # 루프 파일 결: 칸마다 가로/세로 번갈아 (쿼터 턴)
    horiz = ((tx + ty) % 2 == 0)
    lg = noise(1.6, aniso=(1.0, 8.0), rng=rng); lh = noise(1.6, aniso=(8.0, 1.0), rng=rng)
    pile = np.where(horiz, lg, lh)
    col = base * (0.94 + 0.1 * pile)[..., None]
    col *= np.where(horiz, 1.0, 0.98)[..., None]                                  # 결 방향 톤 차 (체크무늬로 안 보이게 작게)
    col *= rng.uniform(0.98, 1.02, (8, 8))[tx, ty][..., None]
    fleck = smooth(0.8, 0.9, noise(1.0, rng=rng))                                 # 섞인 실 (밝은 점)
    col = mix(col, rgb((150, 138, 122)), fleck * 0.3)
    h = 0.5 + 0.2 * pile + 0.1 * fleck
    joint = smooth(0.03, 0.0, np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)))
    col = mix(col, col * 0.75, joint * 0.6); h -= 0.2 * joint
    # 빠진 타일 1장 (접착제 자국 있는 시멘트)
    gone = np.zeros((8, 8), bool)                                                 # 빠진 타일은 데칼로
    glue = smooth(0.4, 0.6, noise(3, aniso=(1.0, 1.0), rng=rng))
    scr = mix(fill((118, 114, 106)), fill((70, 66, 52)), glue * 0.6)
    col = np.where(gone[tx, ty][..., None], scr, col); h = np.where(gone[tx, ty], 0.1, h)
    # 얼룩 (커피·물), 드문드문, 칸 걸침
    st = spots(rng, 6, 10, 28) * 0.0                                              # 얼룩은 데칼로
    st = np.clip(blur(st, 4) * 1.2 + 0.3 * (fbm(20, 3, rng=rng) - 0.5) * (st > 0.1), 0, 1)
    col = mix(col, col * rgb((120, 100, 80)), st * 0.45 * ~gone[tx, ty])
    # 먼지 (넓게 옅게)
    col = mix(col, rgb((110, 104, 94)), 0.08 * smooth(0.5, 0.85, fbm(180, 5, rng=rng)))
    rough = 0.95 * np.ones((N, N))
    save("carpet", col, h, rough, 3.0)


# ---------- 화강석 ----------
def stone():
    rng = np.random.default_rng(107)
    x, y = grid_xy(16.0)
    tx, ty = np.floor(x / 4.0).astype(int), np.floor(y / 4.0).astype(int)        # 4 스터드 판 4×4
    fx, fy = x - tx * 4.0, y - ty * 4.0
    col = fill((132, 130, 128))
    # 반점: 검정·흰·분홍 장석, 판마다 톤 다름
    for c, sc, th, amt in (((28, 28, 30), 1.4, 0.72, 0.85), ((214, 212, 206), 1.2, 0.76, 0.7), ((150, 120, 112), 1.8, 0.74, 0.5), ((80, 80, 84), 3.0, 0.62, 0.5)):
        m = smooth(th, th + 0.05, noise(sc, rng=rng))
        col = mix(col, rgb(c), m * amt)
    col *= rng.uniform(0.92, 1.06, (4, 4))[tx, ty][..., None]
    joint = smooth(0.025, 0.0, np.minimum(np.minimum(fx, 4 - fx), np.minimum(fy, 4 - fy)))
    col = mix(col, rgb((88, 86, 82)), joint * 0.85)
    h = 0.5 - 0.35 * joint
    # 먼지·발자국 흐림 (광택 죽음) — 거칠기만 바꿈
    dull = smooth(0.4, 0.8, fbm(120, 5, rng=rng))
    col = mix(col, col * rgb((200, 192, 178)), 0.15 * dull)
    # 깨진 귀 1곳
    chip = np.zeros((N, N), bool)                                                 # 깨진 귀는 데칼로
    col = np.where(chip[..., None], rgb((110, 106, 100)), col); h = np.where(chip, 0.25, h)
    rough = 0.42 + 0.35 * dull + 0.3 * joint + 0.4 * chip
    save("stone", col, h, rough, 3.0)


# ---------- 자기질 타일 ----------
def tile():
    rng = np.random.default_rng(108)
    x, y = grid_xy(8.0)
    tx, ty = np.floor(x).astype(int), np.floor(y).astype(int)                     # 1 스터드 8×8
    fx, fy = x - tx, y - ty
    col = fill((176, 170, 158)) * rng.uniform(0.94, 1.05, (8, 8))[tx, ty][..., None]
    col *= (0.95 + 0.08 * noise(2.0, rng=rng))[..., None]
    col = mix(col, rgb((140, 134, 122)), 0.3 * smooth(0.7, 0.8, noise(1.0, rng=rng)))
    joint = smooth(0.035, 0.012, np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)))
    col = mix(col, rgb((96, 92, 84)), joint * 0.85)
    h = 0.5 - 0.4 * joint
    col = mix(col, rgb((100, 92, 78)), 0.08 * smooth(0.5, 0.85, fbm(60, 5, rng=rng)))
    col = mix(col, rgb((80, 74, 64)), 0.3 * smooth(0.5, 0.75, fbm(30, 4, rng=rng)) * joint)
    rough = 0.38 + 0.1 * noise(30, rng=rng) + 0.4 * joint
    save("tile", col, h, rough, 4.0)


# ---------- 콘크리트 바닥 ----------
def conc():
    rng = np.random.default_rng(109)
    col = fill((140, 137, 130)) * (0.92 + 0.12 * fbm(220, 5, rng=rng))[..., None]
    # 쇠흙손 자국 (부채꼴로 겹친 옅은 호)
    tr = np.zeros((N, N)); x, y = grid_xy(16.0)
    for _ in range(40):
        cx, cy = rng.uniform(0, 16, 2); r = rng.uniform(0.8, 1.6); a0 = rng.uniform(0, 2 * np.pi)
        for ox in (-16, 0, 16):
            for oy in (-16, 0, 16):
                d = np.sqrt((x - cx - ox) ** 2 + (y - cy - oy) ** 2)
                ang = np.arctan2(y - cy - oy, x - cx - ox)
                tr = np.maximum(tr, smooth(0.05, 0.0, np.abs(d - r)) * smooth(1.2, 0.6, np.abs(((ang - a0 + np.pi) % (2 * np.pi)) - np.pi)))
    col = mix(col, col * 1.08, tr * 0.5)
    col *= (0.97 + 0.05 * noise(2, rng=rng))[..., None]
    h = 0.5 + 0.04 * fbm(4, 3, rng=rng) + 0.04 * tr
    oil = smooth(0.62, 0.78, fbm(70, 5, rng=rng)) * 0.0                           # 기름 얼룩은 데칼로
    col = mix(col, rgb((110, 100, 84)), 0.08 * smooth(0.5, 0.85, fbm(120, 5, rng=rng)))
    rough = 0.72 - 0.25 * oil - 0.1 * tr
    save("conc", col, h, rough, 3.0)


# ---------- 이중 바닥 (서버실) ----------
def server():
    rng = np.random.default_rng(110)
    x, y = grid_xy(8.0)
    tx, ty = np.floor(x / 2.0).astype(int), np.floor(y / 2.0).astype(int)        # 2 스터드 판 4×4
    fx, fy = x - tx * 2.0, y - ty * 2.0
    col = fill((168, 170, 168)) * rng.uniform(0.95, 1.04, (4, 4))[tx, ty][..., None]
    col *= (0.95 + 0.06 * noise(1.5, rng=rng))[..., None]                         # 정전기 방지 비닐 반점
    col = mix(col, rgb((120, 122, 120)), 0.35 * smooth(0.72, 0.8, noise(1.0, rng=rng)))
    h = 0.5 * np.ones((N, N))
    edge = smooth(0.07, 0.04, np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)))     # 금속 테두리
    gap = smooth(0.02, 0.0, np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)))
    col = mix(col, rgb((110, 112, 114)), edge); col = mix(col, rgb((20, 20, 22)), gap)
    h = h + 0.1 * edge - 0.5 * gap
    # 타공판 2장 (구멍 격자)
    perf = np.zeros((4, 4), bool); perf[1, 2] = perf[3, 0] = True
    hx = (fx * 12) % 1; hy = (fy * 12) % 1
    holes = perf[tx, ty] & (np.sqrt((hx - 0.5) ** 2 + (hy - 0.5) ** 2) < 0.28) & (edge < 0.5)
    col = np.where(holes[..., None], rgb((18, 18, 20)), col); h = np.where(holes, 0.1, h)
    # 들려서 빠진 판 1장 (어두운 바닥 속 + 받침대 자리)
    gone = np.zeros((N, N), bool)                                                 # 들린 판은 데칼로
    ped = gone & ((np.abs(fx - 0.15) < 0.15) | (np.abs(fx - 1.85) < 0.15)) & ((np.abs(fy - 0.15) < 0.15) | (np.abs(fy - 1.85) < 0.15))
    col = np.where(gone[..., None], np.where(ped[..., None], rgb((90, 92, 94)), rgb((26, 26, 27))), col)
    h = np.where(gone, np.where(ped, 0.3, -0.6), h)
    col = mix(col, rgb((120, 112, 98)), 0.18 * smooth(0.5, 0.85, fbm(100, 5, rng=rng)))
    metal = np.where(edge > 0.5, 0.8, 0.0) * ~gone
    rough = np.where(edge > 0.5, 0.45, 0.6) + 0.2 * gone
    save("server", col, h, rough, 4.0, metal)


# ---------- 스테인리스 (엘리베이터 문·난간·셔터) ----------
def metal():
    rng = np.random.default_rng(111)
    col = fill((150, 152, 154))
    hl = noise(1.0, aniso=(1.0, 90.0), rng=rng)                                   # 헤어라인
    col *= (0.9 + 0.16 * hl)[..., None]
    col *= (0.93 + 0.1 * fbm(150, 4, rng=rng))[..., None]
    smear = 0.35 * smooth(0.55, 0.8, fbm(25, 5, rng=rng))                         # 손때 (잘게, 옅게)
    col = mix(col, col * rgb((150, 140, 125)), smear * 0.4)
    sc = smooth(0.85, 0.93, noise(1.5, aniso=(25.0, 3.0), rng=rng)) * smooth(0.5, 0.7, noise(100, rng=rng))
    col = mix(col, col * 1.2, sc * 0.5)
    h = 0.5 + 0.03 * hl - 0.05 * sc
    metal = 0.95 - 0.4 * smear
    rough = 0.3 + 0.25 * smear + 0.1 * hl - 0.1 * sc
    save("metal", col, h, rough, 2.5, metal)


# ---------- 옥상: 자갈 누름 ----------
def roof():
    rng = np.random.default_rng(112)
    col = fill((70, 68, 64)) * (0.9 + 0.1 * fbm(40, 4, rng=rng))[..., None]      # 자갈 사이 그늘
    h = 0.2 * np.ones((N, N))
    pal = [rgb(c) for c in ((150, 146, 138), (120, 116, 110), (170, 164, 152), (98, 94, 90), (140, 128, 112))]
    from PIL import ImageDraw
    for rmin, rmax, cnt in ((2.6, 4.2, 9000), (1.4, 2.4, 14000)):
        lab = Image.new("L", (N, N), 0); d = ImageDraw.Draw(lab)
        hgt = Image.new("L", (N, N), 0); dh = ImageDraw.Draw(hgt)
        for _ in range(cnt):
            x, y = rng.uniform(0, N, 2); r = rng.uniform(rmin, rmax); e = rng.uniform(0.65, 1.0); a = rng.integers(1, len(pal) + 1)
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    b = [x + ox - r, y + oy - r * e, x + ox + r, y + oy + r * e]
                    d.ellipse(b, fill=int(a)); dh.ellipse(b, fill=255)
        L = np.asarray(lab); m = blur(np.asarray(hgt, dtype=float) / 255.0, 0.8)
        for i, pc in enumerate(pal, 1):
            col = np.where((L == i)[..., None], pc * (0.85 + 0.25 * noise(2, rng=rng))[..., None], col)
        h = np.maximum(h, 0.25 + 0.6 * np.clip(m, 0, 1))
    # 자갈이 쓸려 나간 자리 (검은 방수층 드러남) — 작게 두어 곳
    bare = 0.0 * fbm(90, 5, rng=rng)                                              # 쓸려 나간 자리는 데칼로
    col = mix(col, rgb((34, 34, 35)) * (0.9 + 0.2 * noise(10, rng=rng))[..., None], bare)
    h = mix(h, 0.1, bare)
    col *= (0.95 + 0.06 * fbm(250, 4, rng=rng))[..., None]
    rough = 0.9 - 0.2 * bare
    save("roof", col, h, rough, 6.0)


ALL = ["ext", "band", "trim", "plaster", "ceil", "carpet", "stone", "tile", "conc", "server", "metal", "roof"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
