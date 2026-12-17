# 경찰서(Town2) 전용 타일 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/police/*.png
#   python scripts/police_textures.py [이름...]
# 2026-12-18 사용자: 경찰서 전용 재질 "안팎 전부". 모양(메시·UV)은 그대로 → 셸 UV 크기 = scripts/police_build.py UVSC.
# 규칙 (office_textures.py 와 같음): 바탕 타일은 잔결만, 반복되는 큰 얼룩·빗물 줄·금은 넣지 않음 ('AI 티').
#   창 칸(12)과 ext 가로 주기(20)가 안 맞으므로 창 기준 무늬 없음 — 높이(v)·잔결만.
# 병원·사무실과 겹치지 않는 재료로 고름 (관공서 결):
#   ext     2·3층 바깥벽   20×16. 연회색 자기질 외장 타일(1×0.5, 반장 엇갈림), 때 낀 줄눈, 깨진 귀
#   band    1층·차고 벽    16×8.  버너구이 화강석 판(4×2), 검은 실런트 줄눈
#   trim    층 띠·갓       10×10. 흰 도장 콘크리트, 잘게 벗겨진 페인트
#   sign    파란 띠·간판   7×7.   경찰 파랑 도장 금속, 바래고 잘게 까진 자리(회색 프라이머·녹)
#   lobby   로비 벽        16×16. 베이지 대리석 판(4×2), 판마다 결 다름
#   stone   로비·계단 바닥 16×16. 테라조 + 4 스터드 황동 줄눈
#   tile    유치장·화장실  8×8.   1 스터드 회녹색 논슬립 자기질
#   plaster 실내 벽        16×16, v = 층 바닥에서 높이. 짙은 걸레받이 + 아래 회청색 페인트(..3.4) + 남색 줄 + 위 미색
#   floor   사무실 바닥    16×16. 2 스터드 마블 데코타일 (칸마다 결 90° 번갈아)
#   ceil    천장           16×16. 1×2 석고 텍스(V홈, 숨은 바) + 4×1 매입 형광등
#   roof    옥상           32×32. 녹색 우레탄 방수 도막(바램·잘게 닳은 자리)
import sys, os
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import office_textures as K
from office_textures import N, noise, fbm, smooth, blur, mix, rgb, fill, grid_xy, height_rows, spots

K.OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "police")
save = K.save


def grid2(Tu, Tv):
    """픽셀 → 스터드 (x 오른쪽 0..Tu, y 아래로 0..Tv)."""
    x = np.repeat(np.arange(N)[None, :] / N * Tu, N, 0)
    y = np.repeat(np.arange(N)[:, None] / N * Tv, N, 1)
    return x, y


def edge_d(fx, fy, w, h):
    """판 안 좌표 0..1 → 가장자리까지 거리(스터드)."""
    return np.minimum(np.minimum(fx, 1 - fx) * w, np.minimum(fy, 1 - fy) * h)


# ---------- 2·3층 바깥벽: 자기질 외장 타일 ----------
def ext():
    rng = np.random.default_rng(201)
    Tu, Tv, tw, th = 20.0, 16.0, 1.0, 0.5
    x, y = grid2(Tu, Tv)
    r = np.floor(y / th).astype(int)                                              # 32 줄
    xs = x / tw + 0.5 * (r % 2)                                                   # 반장 엇갈림
    c = np.floor(xs).astype(int) % int(Tu / tw)
    fx, fy = xs % 1.0, (y / th) % 1.0
    d = edge_d(fx, fy, tw, th)
    tone = rng.uniform(0.93, 1.05, (int(Tv / th), int(Tu / tw)))[r, c]
    warm = (rng.random((int(Tv / th), int(Tu / tw))) < 0.15)[r, c]               # 다른 생산분 (조금 누런 장)
    col = fill((170, 168, 162)) * tone[..., None]
    col = np.where(warm[..., None], col * rgb((255, 250, 240)), col)
    col *= (0.97 + 0.04 * noise(1.6, rng=rng))[..., None]                         # 유약 잔결
    col *= (0.95 + 0.06 * fbm(320, 5, rng=rng))[..., None]                        # 아주 옅은 큰 톤
    joint = smooth(0.04, 0.018, d)
    grout = rgb((112, 108, 100)) * (0.85 + 0.25 * fbm(12, 3, rng=rng))[..., None]
    col = mix(col, grout, joint)
    bevel = smooth(0.0, 0.07, d)
    h = 0.35 + 0.15 * bevel + 0.02 * noise(2, rng=rng)
    # 깨진 귀 (줄눈 가까이, 작게·드문드문) — 시멘트 몰탈 드러남
    ch = spots(rng, 260, 1.5, 3.5) * smooth(0.12, 0.05, d) * (1 - joint)
    ch = np.clip(blur(ch, 0.5) * 1.3, 0, 1)
    col = mix(col, rgb((128, 124, 116)) * (0.9 + 0.2 * noise(3, rng=rng))[..., None], ch)
    h -= 0.25 * ch
    # 줄눈에 낀 때 (넓게 옅게) + 먼지
    col = mix(col, col * rgb((150, 140, 122)), 0.35 * joint * smooth(0.45, 0.8, fbm(60, 5, rng=rng)))
    col = mix(col, col * rgb((160, 152, 138)), 0.12 * smooth(0.55, 0.85, fbm(90, 5, rng=rng)))
    rough = 0.5 + 0.08 * fbm(30, 3, rng=rng) + 0.4 * joint + 0.35 * ch
    save("ext", col, h, rough, 4.0)


# ---------- 1층·차고 벽: 버너구이 화강석 ----------
def band():
    rng = np.random.default_rng(202)
    Tu, Tv, pw, ph = 16.0, 8.0, 4.0, 2.0
    x, y = grid2(Tu, Tv)
    tx, ty = np.floor(x / pw).astype(int), np.floor(y / ph).astype(int)
    fx, fy = x / pw - tx, y / ph - ty
    d = edge_d(fx, fy, pw, ph)
    col = fill((112, 109, 106))
    for c, sc, t, amt in (((30, 30, 32), 1.1, 0.70, 0.8), ((176, 172, 166), 1.0, 0.74, 0.6),
                          ((138, 112, 104), 1.5, 0.73, 0.45), ((74, 74, 78), 2.6, 0.6, 0.45)):
        col = mix(col, rgb(c), smooth(t, t + 0.05, noise(sc, rng=rng)) * amt)
    col *= rng.uniform(0.92, 1.06, (int(Tv / ph), int(Tu / pw)))[ty, tx][..., None]
    pit = smooth(0.78, 0.86, noise(0.9, rng=rng))                                 # 버너 자국 잔구멍
    col = mix(col, col * 0.75, pit * 0.5)
    h = 0.5 + 0.05 * noise(1.2, rng=rng) - 0.1 * pit
    joint = smooth(0.05, 0.025, d)
    col = mix(col, rgb((34, 34, 35)), joint * 0.9); h -= 0.4 * joint
    col = mix(col, col * rgb((150, 140, 124)), 0.15 * smooth(0.5, 0.85, fbm(70, 5, rng=rng)))
    rough = 0.86 + 0.06 * pit
    save("band", col, h, rough, 4.0)


# ---------- 층 띠·갓: 흰 도장 콘크리트 ----------
def trim():
    rng = np.random.default_rng(203)
    paint = rgb((180, 178, 170))
    col = paint * (0.95 + 0.06 * fbm(200, 5, rng=rng))[..., None] * np.ones((N, N, 3))
    col *= (0.98 + 0.03 * noise(1.5, rng=rng))[..., None]                         # 롤러 결
    conc = rgb((128, 124, 116)) * (0.9 + 0.15 * fbm(10, 3, rng=rng))[..., None]
    pn = fbm(14, 5, rng=rng) + 0.04 * noise(2, rng=rng)
    peel = smooth(0.66, 0.68, pn) * smooth(0.45, 0.65, noise(120, rng=rng))       # 잘게 벗겨짐
    rim = smooth(0.62, 0.66, pn) * (1 - peel) * smooth(0.45, 0.65, noise(120, rng=rng))
    col = mix(col, col * 0.8, rim * 0.5)                                          # 벗겨진 가장자리 들뜬 그늘
    col = mix(col, conc, peel)
    h = 0.5 + 0.03 * fbm(3, 3, rng=rng) - 0.2 * peel
    col = mix(col, col * rgb((150, 144, 130)), 0.15 * smooth(0.5, 0.85, fbm(60, 5, rng=rng)))
    rough = 0.72 + 0.18 * peel
    save("trim", col, h, rough, 3.0)


# ---------- 파란 띠·간판: 경찰 파랑 도장 금속 ----------
def sign():
    rng = np.random.default_rng(204)
    col = fill((32, 60, 112)) * (0.96 + 0.05 * fbm(150, 5, rng=rng))[..., None]
    col = mix(col, rgb((70, 90, 124)), 0.25 * fbm(30, 5, rng=rng))   # 햇빛에 바램(분필처럼)
    col *= (0.97 + 0.04 * noise(1.4, rng=rng))[..., None]
    cn = fbm(10, 5, rng=rng) + 0.05 * noise(1.5, rng=rng)
    region = smooth(0.4, 0.6, noise(100, rng=rng))
    chip = smooth(0.66, 0.68, cn) * region                                        # 까진 자리 → 회색 프라이머
    rust = smooth(0.73, 0.75, cn) * region                                        # 더 깊은 곳 → 녹
    col = mix(col, rgb((132, 132, 126)) * (0.9 + 0.15 * noise(3, rng=rng))[..., None], chip)
    col = mix(col, rgb((104, 64, 40)) * (0.8 + 0.3 * noise(2, rng=rng))[..., None], rust)
    col = mix(col, col * 0.82, (smooth(0.62, 0.66, cn) - chip).clip(0, 1) * region * 0.6)   # 까진 테두리
    h = 0.5 + 0.02 * noise(1.5, rng=rng) - 0.12 * chip - 0.08 * rust
    metal = 0.25 * chip
    rough = 0.55 + 0.15 * smooth(0.35, 0.8, fbm(90, 5, rng=rng)) + 0.25 * chip + 0.2 * rust
    save("sign", col, h, rough, 3.0, metal)


# ---------- 로비 벽: 베이지 대리석 판 ----------
def lobby():
    rng = np.random.default_rng(205)
    T, pw, ph = 16.0, 4.0, 2.0
    x, y = grid2(T, T)
    tx, ty = np.floor(x / pw).astype(int), np.floor(y / ph).astype(int)
    fx, fy = x / pw - tx, y / ph - ty
    d = edge_d(fx, fy, pw, ph)
    # 결 두 가지 (굽은 노이즈) — 판마다 어느 것 + 톤
    def veins(seed_scale):
        w1 = fbm(seed_scale, 2, aniso=(1.0, 3.0), rng=rng); w2 = fbm(60, 2, rng=rng)
        v = np.abs(np.sin((w1 * 3.0 + w2 * 0.8) * np.pi))
        return smooth(0.025, 0.0, v) * 0.7 + smooth(0.14, 0.0, v) * 0.2
    va, vb = veins(160), veins(110)
    pick = (rng.random((int(T / ph), int(T / pw))) < 0.5)[ty, tx]
    vn = np.clip(np.where(pick, va, vb.T), 0, 1)
    col = fill((186, 174, 152)) * rng.uniform(0.94, 1.05, (int(T / ph), int(T / pw)))[ty, tx][..., None]
    col = mix(col, rgb((206, 196, 176)), 0.35 * fbm(60, 4, rng=rng))
    col = mix(col, rgb((150, 134, 110)), vn * 0.4)
    joint = smooth(0.03, 0.012, d)
    col = mix(col, rgb((120, 112, 98)), joint * 0.8)
    h = 0.5 - 0.3 * joint
    dust = smooth(0.45, 0.85, fbm(120, 5, rng=rng))
    col = mix(col, col * rgb((196, 188, 172)), 0.2 * dust)
    rough = 0.3 + 0.3 * dust + 0.4 * joint
    save("lobby", col, h, rough, 3.0)


# ---------- 로비·계단 바닥: 테라조 + 황동 줄눈 ----------
def stone():
    rng = np.random.default_rng(206)
    T, pw = 16.0, 4.0
    x, y = grid2(T, T)
    tx, ty = np.floor(x / pw).astype(int), np.floor(y / pw).astype(int)
    fx, fy = x / pw - tx, y / pw - ty
    d = edge_d(fx, fy, pw, pw)
    col = fill((150, 146, 138)) * (0.95 + 0.06 * fbm(40, 4, rng=rng))[..., None]   # 시멘트 바탕
    h = 0.5 * np.ones((N, N))
    pal = [rgb(c) for c in ((212, 208, 198), (60, 58, 56), (168, 134, 112), (120, 128, 120), (190, 180, 160), (96, 92, 88))]
    from PIL import ImageDraw
    for rmin, rmax, cnt in ((2.2, 4.0, 2600), (1.2, 2.2, 6000), (0.6, 1.2, 9000)):
        lab = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(lab)
        for _ in range(cnt):
            px, py = rng.uniform(0, N, 2); rr = rng.uniform(rmin, rmax); a = int(rng.integers(1, len(pal) + 1))
            pts = [(rr * rng.uniform(0.6, 1.0) * np.cos(t), rr * rng.uniform(0.6, 1.0) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 7)[:-1]]
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    dr.polygon([(px + ox + qx, py + oy + qy) for qx, qy in pts], fill=a)
        L = np.asarray(lab)
        for i, pc in enumerate(pal, 1):
            col = np.where((L == i)[..., None], pc * (0.9 + 0.15 * noise(2, rng=rng))[..., None], col)
    col *= rng.uniform(0.95, 1.04, (int(T / pw), int(T / pw)))[ty, tx][..., None]
    strip = smooth(0.05, 0.03, d)                                                 # 황동 줄눈
    brass = rgb((128, 102, 60)) * (0.85 + 0.25 * noise(4, rng=rng))[..., None]
    col = mix(col, brass, strip); h = h + 0.05 * strip
    dull = smooth(0.4, 0.8, fbm(120, 5, rng=rng))
    col = mix(col, col * rgb((196, 188, 172)), 0.18 * dull)
    metal = 0.75 * strip * (1 - 0.5 * dull)
    rough = 0.38 + 0.35 * dull
    save("stone", col, h, rough, 2.5, metal)


# ---------- 유치장·화장실 바닥: 논슬립 자기질 ----------
def tile():
    rng = np.random.default_rng(207)
    x, y = grid_xy(8.0)
    tx, ty = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - tx, y - ty
    col = fill((122, 128, 120)) * rng.uniform(0.94, 1.05, (8, 8))[tx, ty][..., None]
    col *= (0.95 + 0.06 * noise(1.8, rng=rng))[..., None]
    col = mix(col, rgb((92, 98, 92)), 0.35 * smooth(0.72, 0.8, noise(0.9, rng=rng)))   # 반점
    # 미끄럼 방지 돌기 (스터드당 6×6, 줄눈 가까이는 없음)
    gx, gy = (fx * 6) % 1 - 0.5, (fy * 6) % 1 - 0.5
    bump = smooth(0.24, 0.14, np.sqrt(gx * gx + gy * gy)) * (edge_d(fx, fy, 1, 1) > 0.08)
    col = mix(col, col * 1.08, bump * 0.5)
    joint = smooth(0.035, 0.012, edge_d(fx, fy, 1, 1))
    col = mix(col, rgb((70, 72, 68)), joint * 0.85)
    h = 0.5 + 0.12 * bump - 0.4 * joint
    col = mix(col, rgb((90, 84, 70)), 0.1 * smooth(0.5, 0.85, fbm(60, 5, rng=rng)))
    col = mix(col, rgb((60, 58, 50)), 0.3 * smooth(0.5, 0.75, fbm(30, 4, rng=rng)) * joint)
    rough = 0.55 + 0.1 * noise(30, rng=rng) + 0.35 * joint - 0.1 * bump
    save("tile", col, h, rough, 4.0)


# ---------- 실내 벽: 관공서 두 색 페인트 ----------
def plaster():
    rng = np.random.default_rng(208)
    H = height_rows(16.0)
    upper, lower = rgb((178, 174, 162)), rgb((104, 116, 124))
    line, base = rgb((48, 60, 82)), rgb((58, 62, 66))
    col = np.where((H < 3.4)[..., None], lower, upper) * np.ones((N, N, 3))
    col = np.where(((H >= 3.4) & (H < 3.55))[..., None], line, col)
    col = np.where((H < 0.5)[..., None], base, col)
    col *= (0.96 + 0.05 * fbm(260, 5, rng=rng))[..., None]
    col = mix(col, col * rgb((240, 230, 205)), 0.15 * fbm(120, 4, rng=rng) * (H >= 3.55))   # 위 미색 누렇게
    grime = smooth(0.45, 0.8, fbm(220, 5, rng=rng))
    col = mix(col, col * rgb((150, 145, 128)), 0.1 * grime)
    h = 0.5 + 0.03 * fbm(3, 3, rng=rng) + 0.02 * noise(1.2, rng=rng)
    h += np.where(H < 0.5, 0.2, 0.0) - 0.1 * smooth(0.04, 0.0, np.abs(H - 0.5))
    # 아래 유성 페인트: 의자·발 긁힘 (가로로 짧은 선) → 밑 미색 드러남
    sc = smooth(0.82, 0.92, noise(2.5, aniso=(30.0, 1.0), rng=rng)) * smooth(0.5, 0.75, noise(160, rng=rng)) * ((H > 0.6) & (H < 3.3))
    col = mix(col, rgb((160, 158, 150)), sc * 0.55); h -= 0.04 * sc
    dust = smooth(1.4, 0.5, H) * (H >= 0.5) * (0.5 + 0.5 * fbm(30, 4, rng=rng))
    col = mix(col, col * rgb((150, 140, 118)), 0.45 * dust)
    top = smooth(12.0, 15.4, H) * (0.5 + 0.5 * fbm(80, 4, rng=rng))
    col = mix(col, col * rgb((150, 147, 140)), 0.4 * top)
    rough = np.where(H < 3.55, 0.55, 0.8) + 0.1 * dust                             # 아래는 유성(덜 거침)
    save("plaster", col, h, rough, 3.0)


# ---------- 사무실 바닥: 마블 데코타일 ----------
def floor():
    rng = np.random.default_rng(209)
    x, y = grid_xy(16.0)
    tx, ty = np.floor(x / 2.0).astype(int), np.floor(y / 2.0).astype(int)
    fx, fy = x / 2.0 - tx, y / 2.0 - ty
    w = fbm(70, 2, aniso=(1.0, 4.0), rng=rng)
    m = np.abs(np.sin((w * 5.0 + 0.8 * fbm(40, 2, rng=rng)) * np.pi))
    mar = smooth(0.25, 0.0, m)
    turn = ((tx + ty) % 2 == 0)
    mar = np.where(turn, mar, mar.T)                                               # 칸마다 결 90°
    col = fill((146, 148, 136)) * rng.uniform(0.95, 1.04, (8, 8))[tx, ty][..., None]
    col = mix(col, rgb((120, 126, 114)), mar * 0.3)
    col = mix(col, rgb((172, 170, 158)), 0.3 * smooth(0.75, 0.82, noise(1.0, rng=rng)))
    joint = smooth(0.025, 0.0, edge_d(fx, fy, 2, 2))
    col = mix(col, col * 0.7, joint * 0.7)
    h = 0.5 - 0.25 * joint + 0.02 * noise(1.5, rng=rng)
    scuff = smooth(0.85, 0.93, noise(2.0, aniso=(12.0, 2.0), rng=rng)) * smooth(0.5, 0.7, noise(140, rng=rng))
    col = mix(col, rgb((60, 58, 56)), scuff * 0.35)
    dull = smooth(0.4, 0.85, fbm(150, 5, rng=rng))
    col = mix(col, col * rgb((190, 182, 166)), 0.18 * dull)
    rough = 0.5 + 0.3 * dull + 0.2 * joint
    save("floor", col, h, rough, 3.0)


# ---------- 천장: 석고 텍스 + 매입 형광등 ----------
def ceil():
    rng = np.random.default_rng(210)
    x, y = grid_xy(16.0)
    tx, ty = np.floor(x / 1.0).astype(int), np.floor(y / 2.0).astype(int)        # 1×2 텍스 (16×8)
    fx, fy = x - tx, y / 2.0 - ty
    d = edge_d(fx, fy, 1, 2)
    col = fill((206, 204, 196)) * rng.uniform(0.95, 1.03, (8, 16))[ty, tx][..., None]
    # 마이톤 잔구멍
    pin = spots(rng, 9000, 0.6, 1.1)
    col = mix(col, col * 0.7, pin * 0.6)
    h = 0.5 - 0.2 * pin + 0.02 * noise(1.5, rng=rng)
    groove = smooth(0.04, 0.0, d)
    col = mix(col, col * 0.62, groove * 0.8); h -= 0.3 * groove
    # 매입 형광등 4×1 (판 2개, 엇갈림): 테 + 젖빛 커버 + 관 두 줄 그림자
    light = np.zeros((N, N), bool); fr = np.zeros((N, N))
    for (lx0, ly0) in ((3.0, 3.0), (11.0, 11.0)):
        lm = (x >= lx0) & (x < lx0 + 1.0) & (y >= ly0) & (y < ly0 + 4.0)
        light |= lm
        ld = np.minimum(np.minimum(x - lx0, lx0 + 1.0 - x), np.minimum(y - ly0, ly0 + 4.0 - y))
        fr = np.maximum(fr, lm * smooth(0.08, 0.05, ld))
        tube = lm * (smooth(0.08, 0.0, np.abs(x - lx0 - 0.33)) + smooth(0.08, 0.0, np.abs(x - lx0 - 0.67)))
        fr = np.maximum(fr, 0.35 * tube)
    lc = rgb((214, 216, 214)) * (0.95 + 0.05 * noise(4, rng=rng))[..., None]
    col = np.where(light[..., None], mix(lc, rgb((150, 150, 148)), fr), col)
    h = np.where(light, 0.4 + 0.2 * fr, h)
    col = mix(col, col * rgb((160, 155, 145)), 0.15 * smooth(0.55, 0.9, fbm(150, 5, rng=rng)))
    rough = np.where(light, 0.35, 0.95)
    save("ceil", col, h, rough, 4.0)


# ---------- 옥상: 녹색 우레탄 방수 ----------
def roof():
    rng = np.random.default_rng(211)
    col = fill((96, 118, 100)) * (0.96 + 0.05 * fbm(260, 5, rng=rng))[..., None]
    col = mix(col, rgb((128, 140, 122)), 0.3 * fbm(25, 5, rng=rng))   # 햇빛에 바램
    col *= (0.97 + 0.05 * noise(2.0, rng=rng))[..., None]                         # 롤러·흙손 잔결
    h = 0.5 + 0.03 * fbm(4, 3, rng=rng)
    # 도막 잔금 (아주 가는 그물, 옅게)
    cr = smooth(0.012, 0.0, np.abs(noise(5, rng=rng) - 0.5)) * smooth(0.5, 0.7, noise(200, rng=rng))
    col = mix(col, col * 0.75, cr * 0.5); h -= 0.08 * cr
    # 닳아 회색 콘크리트 드러난 자리 (잘게)
    wn = fbm(12, 5, rng=rng) + 0.04 * noise(2, rng=rng)
    worn = smooth(0.70, 0.72, wn) * smooth(0.45, 0.7, noise(160, rng=rng))
    col = mix(col, rgb((122, 118, 110)) * (0.9 + 0.2 * noise(4, rng=rng))[..., None], worn)
    h -= 0.15 * worn
    col = mix(col, col * rgb((120, 112, 96)), 0.12 * smooth(0.55, 0.85, fbm(40, 5, rng=rng)))   # 흙먼지
    rough = 0.68 + 0.2 * worn + 0.08 * cr
    save("roof", col, h, rough, 3.0)


ALL = ["ext", "band", "trim", "sign", "lobby", "stone", "tile", "plaster", "floor", "ceil", "roof"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
