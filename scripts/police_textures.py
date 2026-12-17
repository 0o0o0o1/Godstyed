# 경찰서(Town2) 전용 타일 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/police/*.png
#   python scripts/police_textures.py [이름...]
# 2026-12-18 사용자: 경찰서 전용 재질 "안팎 전부". 모양(메시·UV)은 그대로 → 셸 UV 크기 = scripts/police_build.py UVSC.
# 처음(2026-12-18 오전)엔 사무실처럼 바탕을 잔결만 두었으나 사용자 "너무 깨끗해, 포스트 아포칼립스에 맞게" →
#   함수마다 '낡은 결' 층(따로 rng)을 얹음: 빗물 줄·그을음·이끼·녹물·빠진 장 / 먼지·물 샌 얼룩·곰팡이·벗겨짐·흙. 긴 금 선은 안 넣음.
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


# ---------- 낡은 결 도구 (2026-12-18 사용자 "너무 깨끗해, 포스트 아포칼립스에 맞게") ----------
# 바탕(위 rng)은 그대로 두고, 함수마다 따로 rng(seed+1000)로 낡은 층만 얹음. 세기 = 환경 변수 POLICE_WEAR (기본 1).
# 바깥벽에 긴 금 선은 안 넣음 (병원 때 사용자 "외관 벽 균열 없애줘"). 큰 벗겨짐 덩어리 대신 잘게.
W = float(os.environ.get("POLICE_WEAR", "1.0"))
CEIL_CLEAN = True   # 2026-12-18 사용자 "천장은 그냥 깔끔하게" → ceil 은 낡은 결 층 안 얹음 (False 면 예전 낡은 천장)
CEIL_LIGHTS = False  # 2026-12-18 사용자 "전등 느낌은 빼줘, 전등은 직접 넣을 것" → 천장 텍스처에 매입 형광등 안 그림 (True 면 예전처럼 2개)


def vstreak(rng, scale=12, stretch=16.0, lo=0.52, hi=0.78):
    """세로로 긴 줄 (빗물·때), 줄마다 끊김."""
    st = smooth(lo, hi, fbm(scale, 5, aniso=(1.0, stretch), rng=rng))
    return st * smooth(0.3, 0.62, noise(scale * 7, aniso=(1.0, stretch), rng=rng))


def stains(rng, x, y, Tu, Tv, count, rmin, rmax):
    """물 마른 얼룩 (속 + 테두리 고리), 이음매 없이 감싸 돎. 크기 스터드."""
    inner = np.zeros((N, N)); ring = np.zeros((N, N))
    warp = (fbm(40, 5, rng=rng) - 0.5) * 1.8 + (noise(8, rng=rng) - 0.5) * 0.3
    for _ in range(count):
        cx, cy = rng.uniform(0, Tu), rng.uniform(0, Tv); r = rng.uniform(rmin, rmax); e = rng.uniform(0.6, 1.0)
        dx = (x - cx + Tu / 2) % Tu - Tu / 2; dy = (y - cy + Tv / 2) % Tv - Tv / 2
        dd = np.sqrt(dx * dx + (dy / e) ** 2) / r + 0.9 * warp
        inner = np.maximum(inner, smooth(1.0, 0.55, dd))
        ring = np.maximum(ring, (smooth(0.8, 0.97, dd) - smooth(0.97, 1.08, dd)) * rng.uniform(0.3, 1.0))
    return inner, ring


def runs(rng, x, y, Tu, Tv, count, wid, lmin, lmax):
    """점(못·앵커·녹)에서 아래로 흐른 가는 줄. 이미지 y 가 아래쪽."""
    m = np.zeros((N, N))
    wob = (noise(30, aniso=(1.0, 6.0), rng=rng) - 0.5) * 2.0
    for _ in range(count):
        cx, cy = rng.uniform(0, Tu), rng.uniform(0, Tv); L = rng.uniform(lmin, lmax); w = wid * rng.uniform(0.7, 1.4)
        dy = (y - cy) % Tv
        dx = np.abs((x - cx + Tu / 2) % Tu - Tu / 2 + 0.25 * w * wob)
        ww = w * (1.0 + 0.8 * dy / L)
        m = np.maximum(m, smooth(ww, 0.0, dx) * smooth(L, 0.2 * L, dy) * smooth(0.0, 0.05, dy))
    return m


def drag_down(mask, px, steps=40, decay=0.94):
    """마스크를 아래로 끌어 흐른 자국 (녹물)."""
    out = mask.copy()
    for k in range(1, steps + 1):
        out = np.maximum(out, np.roll(mask, k * px, 0) * decay ** k)
    return out


def missing(rng, R, C, n, avoid=None):
    a = np.zeros((R, C), bool)
    while a.sum() < n:
        i, j = rng.integers(R), rng.integers(C)
        if avoid is None or not avoid(i, j):
            a[i, j] = True
    return a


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
    col = fill((160, 155, 146)) * tone[..., None]                                  # 화면에서 희고 파래 보여 조금 어둡고 따뜻하게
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
    # ===== 낡은 결 =====  v = 월드 z/16, 층 슬래브 z = 2.1 + 16k → 층 띠 밑에서 빗물 줄이 시작
    rw = np.random.default_rng(1201)
    R, C = int(Tv / th), int(Tu / tw)
    H = Tv - y
    dd = (2.1 - H) % 16.0                                                         # 층 띠 밑으로 내려온 거리
    ln = 3.0 + 11.0 * noise(60, aniso=(1.0, 400.0), rng=rw)                       # 줄마다 길이 (가로로만 바뀜)
    streak = vstreak(rw, 12, 18.0) * smooth(ln, 0.0, dd)
    wash = smooth(8.0, 0.0, dd) * smooth(0.35, 0.7, fbm(130, 4, rng=rw))
    col = mix(col, col * rgb((104, 96, 84)), W * np.clip(0.8 * streak + 0.3 * wash, 0, 1))
    col = mix(col, col * rgb((120, 112, 100)), W * 0.4 * joint * smooth(10.0, 0.0, dd))   # 줄눈 따라 번진 물
    soot = smooth(0.6, 0.8, fbm(170, 5, rng=rw)) * (0.6 + 0.4 * fbm(25, 4, aniso=(1.0, 3.0), rng=rw))
    col = mix(col, rgb((40, 38, 36)), W * 0.45 * soot)                            # 그을음 (불 난 뒤)
    dirty = rw.random((R, C))[r, c]
    col = mix(col, col * rgb((150, 140, 124)), W * 0.3 * smooth(0.55, 1.0, dirty))   # 장마다 때 다름
    Hf = (H - 2.1) % 16.0
    damp = smooth(2.6, 0.2, Hf) * smooth(0.35, 0.7, fbm(50, 5, rng=rw))           # 층 띠 위 고인 물때
    col = mix(col, rgb((76, 80, 60)), W * 0.4 * damp)
    mossj = joint * smooth(0.5, 0.72, fbm(40, 5, rng=rw)) * (0.6 + 0.4 * smooth(4.0, 0.0, Hf))
    col = mix(col, rgb((56, 68, 42)), W * 0.6 * mossj)                            # 줄눈 이끼
    rust = runs(rw, x, y, Tu, Tv, 4, 0.1, 1.5, 5.0)
    col = mix(col, rgb((118, 70, 40)), W * 0.55 * rust)                           # 앵커 녹물
    gone = missing(rw, R, C, 3); broke = missing(rw, R, C, 5)                     # 빠진 장·귀 깨진 장 (드물게)
    bk = broke[r, c] & ((fx + (1 - fy) * 0.6 + 0.5 * (noise(4, rng=rw) - 0.5)) < 0.55)
    hole = (gone[r, c] | bk) & (joint < 0.5)
    mort = rgb((112, 108, 100)) * (0.8 + 0.3 * fbm(6, 3, rng=rw))[..., None]
    col = np.where(hole[..., None], mort, col); h = np.where(hole, 0.05, h)
    rough = rough + W * (0.25 * streak + 0.2 * soot + 0.3 * mossj)
    rough = np.where(hole, 0.95, rough)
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
    # ===== 낡은 결 =====  1층 화강석: 빗물 줄·그을음·백화·줄눈 이끼·깨진 모서리·흙탕 튄 자국
    rw = np.random.default_rng(1202)
    streak = vstreak(rw, 11, 16.0) * smooth(0.3, 0.6, noise(160, aniso=(1.0, 3.0), rng=rw))
    col = mix(col, col * rgb((96, 90, 82)), W * 0.65 * streak)
    soot = smooth(0.55, 0.78, fbm(150, 5, rng=rw)) * (0.5 + 0.5 * fbm(20, 4, aniso=(1.0, 4.0), rng=rw))
    col = mix(col, rgb((30, 29, 28)), W * 0.55 * soot)
    eff = smooth(0.7, 0.0, fy * ph) * smooth(0.55, 0.75, fbm(18, 4, aniso=(1.0, 8.0), rng=rw)) * smooth(0.4, 0.7, noise(110, rng=rw))
    col = mix(col, rgb((190, 186, 176)), W * 0.45 * eff * (1 - joint))          # 줄눈 밑 흰 백화
    mossj = joint * smooth(0.48, 0.7, fbm(35, 5, rng=rw))
    col = mix(col, rgb((54, 66, 40)), W * 0.7 * mossj)
    splash = smooth(0.5, 0.8, fbm(70, 5, rng=rw))
    col = mix(col, col * rgb((140, 124, 100)), W * 0.35 * splash)
    chip = spots(rw, 140, 2.0, 6.0) * smooth(0.35, 0.08, d) * (1 - joint)
    chip = np.clip(blur(chip, 0.6) * 1.3, 0, 1)
    col = mix(col, rgb((150, 146, 140)) * (0.9 + 0.2 * noise(3, rng=rw))[..., None], W * chip); h -= 0.25 * chip
    rust = runs(rw, x, y, Tu, Tv, 3, 0.1, 1.0, 3.5)
    col = mix(col, rgb((116, 68, 38)), W * 0.5 * rust)
    rough = rough + W * (0.05 * mossj - 0.1 * eff)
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
    # ===== 낡은 결 =====  흰 도장이 누렇게 바래고 더 벗겨짐, 검은 빗물 줄, 이끼·녹
    rw = np.random.default_rng(1203)
    x, y = grid_xy(10.0)
    col = mix(col, col * rgb((214, 204, 184)), W * 0.6 * fbm(120, 4, rng=rw))   # 누렇게
    pn2 = fbm(30, 5, rng=rw) + 0.05 * noise(2, rng=rw)
    reg = smooth(0.35, 0.6, noise(130, rng=rw))
    peel2 = smooth(0.64, 0.66, pn2) * reg * min(W, 1.0)
    lip2 = (smooth(0.6, 0.64, pn2) * reg - peel2).clip(0, 1)
    col = mix(col, col * 0.78, lip2 * 0.5 * W)
    col = mix(col, conc * 0.92, peel2); h -= 0.2 * peel2
    streak = vstreak(rw, 10, 16.0)
    col = mix(col, col * rgb((92, 88, 80)), W * 0.7 * streak)
    moss = smooth(0.6, 0.8, fbm(50, 5, rng=rw))
    col = mix(col, rgb((70, 78, 54)), W * 0.4 * moss)
    rust = runs(rw, x, y, 10.0, 10.0, 3, 0.08, 1.0, 3.0)
    col = mix(col, rgb((122, 72, 40)), W * 0.55 * rust)
    rough = rough + W * (0.15 * streak + 0.15 * peel2)
    save("trim", col, h, rough, 3.0)


# ---------- 파란 띠·간판: 경찰 파랑 도장 금속 ----------
def sign():
    rng = np.random.default_rng(204)
    col = fill((34, 54, 92)) * (0.96 + 0.05 * fbm(150, 5, rng=rng))[..., None]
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
    # ===== 낡은 결 =====  더 바래고 크게 까짐, 녹이 아래로 흘러내림, 그을음·먼지
    rw = np.random.default_rng(1204)
    fade = smooth(0.3, 0.8, fbm(90, 5, rng=rw))
    col = mix(col, rgb((92, 106, 128)), W * 0.4 * fade)
    cn2 = fbm(18, 5, rng=rw) + 0.05 * noise(1.5, rng=rw)
    reg2 = smooth(0.5, 0.7, noise(120, rng=rw))
    chip2 = smooth(0.645, 0.665, cn2) * reg2 * min(W, 1.0)
    rust2 = smooth(0.70, 0.72, cn2) * reg2 * min(W, 1.0)
    col = mix(col, rgb((128, 128, 122)) * (0.9 + 0.15 * noise(3, rng=rw))[..., None], chip2)
    col = mix(col, rgb((98, 56, 32)) * (0.8 + 0.3 * noise(2, rng=rw))[..., None], rust2)
    allr = np.clip(rust + rust2, 0, 1)
    drip = drag_down(allr, 6, 45, 0.95) * smooth(0.45, 0.72, noise(8, aniso=(1.0, 20.0), rng=rw))
    drip = (drip - allr).clip(0, 1)
    col = mix(col, rgb((112, 66, 38)), W * 0.6 * drip)                            # 녹물
    dirt = smooth(0.5, 0.8, fbm(60, 5, rng=rw))
    col = mix(col, rgb((44, 42, 40)), W * 0.45 * dirt)
    h = h - 0.12 * chip2 - 0.08 * rust2
    metal = metal + 0.25 * chip2
    rough = rough + 0.25 * chip2 + 0.25 * rust2 + W * (0.15 * drip + 0.1 * dirt)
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
    # ===== 낡은 결 =====  v = 층 바닥에서 높이. 위에서 샌 물·아래 때·곰팡이·그을음·떨어진 판
    rw = np.random.default_rng(1205)
    H = height_rows(T)
    drip = fbm(16, 5, aniso=(1.0, 14.0), rng=rw)
    reg = smooth(0.4, 0.7, noise(220, rng=rw))
    dm = smooth(0.58, 0.8, drip) * smooth(5.0, 15.5, H) * reg
    col = mix(col, col * rgb((150, 126, 92)), W * 0.6 * dm)
    tide = smooth(0.018, 0.0, np.abs(drip - 0.6)) * smooth(6.0, 15.0, H) * reg
    col = mix(col, col * 0.72, W * 0.5 * tide)
    grime = smooth(3.0, 0.6, H) * (0.5 + 0.5 * fbm(40, 4, rng=rw))
    col = mix(col, col * rgb((104, 94, 78)), W * 0.55 * grime)
    mold = smooth(0.66, 0.82, fbm(30, 5, rng=rw)) * (smooth(3.5, 0.8, H) + 0.8 * smooth(12.5, 15.8, H))
    col = mix(col, rgb((48, 56, 40)), W * 0.7 * np.clip(mold, 0, 1))
    soot = smooth(0.6, 0.8, fbm(150, 5, rng=rw)) * smooth(4.0, 12.0, H)
    col = mix(col, rgb((40, 38, 36)), W * 0.4 * soot)
    PR, PC = int(T / ph), int(T / pw)
    gone = missing(rw, PR, PC, 1); bro = missing(rw, PR, PC, 1)                   # 깨진 귀는 한 장만 (같은 삼각형 반복이 티 남)
    bk = bro[ty, tx] & ((fx * pw * 0.5 + (1 - fy) * ph * 0.6 + 1.2 * (fbm(24, 4, rng=rw) - 0.5)) < 0.9)
    hole = gone[ty, tx] | bk
    dabs = smooth(0.55, 0.68, fbm(14, 4, rng=rw)) * 0.8                          # 판 붙이던 몰탈 덩이
    wallc = rgb((116, 112, 104)) * (0.85 + 0.25 * fbm(8, 3, rng=rw))[..., None]
    col = np.where(hole[..., None], mix(wallc, rgb((150, 146, 136)), dabs * 0.8), col)
    h = np.where(hole, 0.1 + 0.25 * dabs, h)
    rough = rough + W * (0.25 * dm + 0.3 * grime + 0.3 * mold)
    rough = np.where(hole, 0.95, rough)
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
    # ===== 낡은 결 =====  흙먼지·들어온 흙·마른 물웅덩이·부스러기, 황동 줄눈 광택 죽음
    rw = np.random.default_rng(1206)
    dirt = smooth(0.42, 0.8, fbm(180, 5, rng=rw))
    col = mix(col, col * rgb((150, 136, 112)), W * 0.55 * dirt)
    mud = smooth(0.6, 0.78, fbm(70, 5, rng=rw)) * (0.7 + 0.3 * noise(3, rng=rw))
    col = mix(col, rgb((94, 82, 64)), W * 0.6 * mud)
    inner, ring = stains(rw, x, y, T, T, 5, 1.0, 3.2)
    col = mix(col, col * rgb((176, 164, 142)), W * 0.3 * inner)
    col = mix(col, col * 0.68, W * 0.45 * ring)
    grit = spots(rw, 1400, 0.8, 2.4)
    col = mix(col, rgb((66, 60, 52)), W * 0.6 * grit); h = h + 0.15 * grit
    grit2 = spots(rw, 600, 0.8, 2.0)
    col = mix(col, rgb((170, 164, 150)), W * 0.4 * grit2 * (1 - grit))
    metal = metal * (1 - min(W, 1.0) * np.clip(0.8 * dirt + mud, 0, 1))
    col = mix(col, col * rgb((110, 100, 90)), W * 0.4 * strip * dirt)            # 줄눈 검게 삭음
    rough = np.clip(rough + W * (0.3 * dirt + 0.3 * mud + 0.15 * ring), 0, 1)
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
    # ===== 낡은 결 =====  줄눈 검게·곰팡이, 깨진 장·빠진 장, 누런 물 얼룩, 녹 점, 흙
    rw = np.random.default_rng(1207)
    jg = joint * smooth(0.3, 0.65, fbm(30, 4, rng=rw))
    col = mix(col, rgb((40, 40, 34)), W * 0.6 * jg)
    col = mix(col, rgb((52, 64, 42)), W * 0.5 * joint * smooth(0.6, 0.8, fbm(25, 5, rng=rw)))
    dirt = smooth(0.4, 0.8, fbm(120, 5, rng=rw))
    col = mix(col, col * rgb((132, 118, 92)), W * 0.5 * dirt)
    inner, ring = stains(rw, x, y, 8.0, 8.0, 4, 0.6, 1.8)
    col = mix(col, col * rgb((176, 150, 96)), W * 0.4 * inner)
    col = mix(col, col * 0.75, W * 0.3 * ring)
    rsp = np.clip(blur(spots(rw, 10, 6, 14), 4.0) * 1.2, 0, 1) * (0.5 + 0.5 * noise(6, rng=rw))
    col = mix(col, rgb((116, 66, 36)), W * 0.6 * rsp)                             # 침대 다리 녹 자국
    gone = missing(rw, 8, 8, 1); bro = missing(rw, 8, 8, 3)
    bk = bro[tx, ty] & ((fx + fy * 0.7 + 0.5 * (noise(4, rng=rw) - 0.5)) < 0.6)
    cr = bro[tx, ty] & (smooth(0.012, 0.0, np.abs(fx - fy * 0.8 - 0.2 + 0.1 * noise(3, rng=rw))) > 0.3)
    hole = (gone[tx, ty] | bk) & (joint < 0.5)
    mort = rgb((104, 100, 92)) * (0.8 + 0.3 * fbm(6, 3, rng=rw))[..., None]
    col = mix(col, rgb((40, 40, 36)), cr * 0.7 * W)
    col = np.where(hole[..., None], mort, col); h = np.where(hole, 0.1, h) - 0.1 * cr
    rough = rough + W * (0.25 * dirt + 0.2 * inner)
    rough = np.where(hole, 0.95, rough)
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
    # ===== 낡은 결 =====  천장에서 샌 물(번진 띠·테두리), 아래 때·곰팡이, 잘게 벗겨진 페인트, 그을음
    #   평면마다 가로 시작·좌우 뒤집기(police_build.planar_uv)라 16 반복이 덜 보임. 그래도 큰 벗겨짐 덩어리는 안 넣음.
    rw = np.random.default_rng(1208)
    drip = fbm(18, 5, aniso=(1.0, 14.0), rng=rw)
    reg = smooth(0.4, 0.7, noise(240, rng=rw))
    dm = smooth(0.58, 0.8, drip) * smooth(4.0, 15.5, H) * reg
    col = mix(col, col * rgb((150, 128, 96)), W * 0.6 * dm)
    tide = smooth(0.018, 0.0, np.abs(drip - 0.6)) * smooth(5.0, 15.0, H) * reg
    col = mix(col, col * 0.72, W * 0.5 * tide)
    grime = smooth(3.2, 0.5, H) * (0.5 + 0.5 * fbm(40, 4, rng=rw))
    col = mix(col, col * rgb((104, 94, 78)), W * 0.5 * grime)
    mold = smooth(0.65, 0.82, fbm(32, 5, rng=rw)) * (smooth(4.0, 0.8, H) + 0.8 * smooth(12.0, 15.8, H))
    col = mix(col, rgb((46, 54, 38)), W * 0.7 * np.clip(mold, 0, 1))
    pn = fbm(26, 6, rng=rw) + 0.05 * noise(2.5, rng=rw)
    preg = smooth(0.35, 0.65, noise(180, rng=rw))
    peel = smooth(0.66, 0.675, pn) * preg * min(W, 1.0)
    lip = (smooth(0.63, 0.66, pn) * preg - peel).clip(0, 1)
    under = np.where((H < 3.55)[..., None], rgb((166, 162, 150)), rgb((150, 146, 136)))   # 밑칠 / 미장
    col = mix(col, col * 0.75, W * 0.5 * lip)
    col = mix(col, under * (0.85 + 0.2 * fbm(10, 3, rng=rw))[..., None], peel * (H >= 0.5))
    h = h - 0.15 * peel + 0.05 * lip
    soot = smooth(0.62, 0.8, fbm(160, 5, rng=rw)) * smooth(5.0, 13.0, H)
    col = mix(col, rgb((38, 36, 34)), W * 0.4 * soot)
    rough = rough + W * (0.15 * dm + 0.2 * mold + 0.25 * peel)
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
    # ===== 낡은 결 =====  먼지·흙, 빠진 장(검은 접착제 빗살)·들뜬 장, 물 얼룩, 부스러기
    rw = np.random.default_rng(1209)
    dirt = smooth(0.4, 0.8, fbm(170, 5, rng=rw))
    col = mix(col, col * rgb((150, 138, 116)), W * 0.55 * dirt)
    mud = smooth(0.62, 0.8, fbm(70, 5, rng=rw))
    col = mix(col, rgb((92, 82, 64)), W * 0.5 * mud)
    inner, ring = stains(rw, x, y, 16.0, 16.0, 4, 1.2, 3.0)
    col = mix(col, col * rgb((172, 158, 130)), W * 0.3 * inner)
    col = mix(col, col * 0.75, W * 0.3 * ring)
    gone = missing(rw, 8, 8, 3); lift = missing(rw, 8, 8, 4)
    ridge = 0.5 + 0.5 * np.sin((x * 0.8 + y * 0.6) * 2 * np.pi * 5)            # 접착제 빗살
    glue = rgb((62, 58, 50)) * (0.85 + 0.25 * ridge + 0.1 * noise(3, rng=rw))[..., None]
    conc = rgb((118, 114, 106)) * (0.9 + 0.15 * fbm(8, 3, rng=rw))[..., None]
    glue = mix(glue, conc, smooth(0.45, 0.62, fbm(30, 4, rng=rw)))                   # 접착제 떨어진 자리
    hole = gone[tx, ty]
    col = np.where(hole[..., None], glue, col); h = np.where(hole, 0.1 + 0.05 * ridge, h)
    le = lift[tx, ty] & ~hole
    edge = smooth(0.3, 0.0, np.minimum(fy, 1 - fx) * 2.0) * le * (0.6 + 0.4 * noise(10, rng=rw))
    col = mix(col, col * 0.55, W * 0.6 * edge); h = h + 0.25 * edge
    grit = spots(rw, 900, 0.8, 2.2)
    col = mix(col, rgb((70, 64, 56)), W * 0.55 * grit); h = h + 0.12 * grit
    rough = rough + W * (0.2 * dirt + 0.3 * mud)
    rough = np.where(hole, 0.9, rough)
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
    for (lx0, ly0) in (((3.0, 3.0), (11.0, 11.0)) if CEIL_LIGHTS else ()):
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
    if CEIL_CLEAN:                                                                # 2026-12-18 사용자 "천장은 그냥 깔끔하게"
        save("ceil", col, h, rough, 4.0)
        return
    # ===== 낡은 결 =====  물 샌 고리 얼룩·누렇게 처진 장·빠진 장(검은 구멍)·곰팡이 점, 등 하나 커버 깨짐
    rw = np.random.default_rng(1210)
    lit = lambda i, j: (j == 3 and 1 <= i <= 3) or (j == 11 and 5 <= i <= 7)     # 등 칸 (ty, tx)
    stn = rw.random((8, 16)) < 0.12
    cx = rw.uniform(0.0, 1.0, (8, 16)); cy = rw.uniform(0.2, 1.8, (8, 16)); rr = rw.uniform(0.6, 1.3, (8, 16))
    dd = np.sqrt((fx - cx[ty, tx]) ** 2 + (fy * 2 - cy[ty, tx]) ** 2) / rr[ty, tx] + 1.6 * (fbm(30, 5, rng=rw) - 0.5)
    ring = np.clip((smooth(0.75, 0.95, dd) - smooth(0.95, 1.05, dd)) + 0.5 * smooth(0.95, 0.4, dd), 0, 1)
    col = np.where(light[..., None], col, mix(col, col * rgb((172, 136, 88)), W * 0.65 * ring * stn[ty, tx]))
    sag = missing(rw, 8, 16, 6, lit)
    sg = sag[ty, tx] & ~light
    col = mix(col, col * rgb((196, 178, 140)), W * 0.5 * sg)
    col = mix(col, col * 0.6, W * 0.6 * sg * smooth(0.3, 0.0, d))                 # 처진 장 테두리 그늘
    gone = missing(rw, 8, 16, 3, lit)
    hole = gone[ty, tx] & ~light & (groove < 0.5)
    dark = rgb((24, 23, 22)) * (0.8 + 0.4 * fbm(30, 3, rng=rw))[..., None]
    col = np.where(hole[..., None], dark, col); h = np.where(hole, -0.4, h)
    mold = smooth(0.78, 0.9, fbm(22, 5, rng=rw)) * ~light
    col = mix(col, rgb((52, 56, 44)), W * 0.6 * mold)
    col = mix(col, col * rgb((176, 166, 146)), W * 0.35 * smooth(0.45, 0.85, fbm(140, 5, rng=rw)))
    br = (x >= 11.0) & (x < 12.0) & (y >= 11.0) & (y < 15.0)                       # 깨진 커버 (형광관 드러남)
    crack = br & (smooth(0.03, 0.0, np.abs(noise(12, rng=rw) - 0.5)) > 0.3)
    shard = br & (noise(20, rng=rw) > 0.55) & (fr < 0.5)
    col = np.where(shard[..., None], rgb((44, 44, 46)), col); col = mix(col, rgb((70, 70, 70)), crack * 0.8)
    rough = np.where(hole | shard, 0.9, rough)
    save("ceil", col, h, rough, 4.0)


# ---------- 옥상: 녹색 우레탄 방수 ----------
def roof():
    rng = np.random.default_rng(211)
    col = fill((102, 102, 80)) * (0.96 + 0.05 * fbm(260, 5, rng=rng))[..., None]   # 2026-12-18 (90,104,84)→ 올리브 회색: Studio 에서 청록으로 보여
    col = mix(col, rgb((140, 138, 118)), 0.3 * fbm(25, 5, rng=rng))   # 햇빛에 바램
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
    # ===== 낡은 결 =====  마른 물웅덩이 자국·이끼·지의류·크게 들뜬 도막·흙·부스러기
    rw = np.random.default_rng(1211)
    x, y = grid_xy(32.0)
    inner, ring = stains(rw, x, y, 32.0, 32.0, 6, 2.0, 6.0)
    col = mix(col, col * rgb((150, 140, 116)), W * 0.45 * inner)
    col = mix(col, col * 0.7, W * 0.35 * ring)
    moss = smooth(0.6, 0.78, fbm(60, 5, rng=rw)) * (0.6 + 0.4 * noise(4, rng=rw))
    col = mix(col, rgb((54, 64, 38)), W * 0.65 * np.clip(moss + 0.6 * inner * smooth(0.5, 0.7, fbm(20, 4, rng=rw)), 0, 1))
    lich = np.clip(blur(spots(rw, 260, 3, 10), 1.0) * 1.3, 0, 1) * smooth(0.4, 0.6, noise(150, rng=rw))
    col = mix(col, rgb((156, 154, 124)), W * 0.5 * lich)
    bn = fbm(40, 5, rng=rw) + 0.04 * noise(2, rng=rw)
    breg = smooth(0.4, 0.65, noise(220, rng=rw))
    blist = smooth(0.66, 0.68, bn) * breg * min(W, 1.0)
    bl = (smooth(0.62, 0.66, bn) * breg - blist).clip(0, 1)
    col = mix(col, col * 0.7, W * 0.5 * bl)
    col = mix(col, rgb((116, 112, 104)) * (0.85 + 0.2 * fbm(6, 3, rng=rw))[..., None], blist); h = h - 0.15 * blist + 0.05 * bl
    dirt = smooth(0.5, 0.8, fbm(90, 5, rng=rw))
    col = mix(col, rgb((96, 86, 68)), W * 0.4 * dirt)
    grit = spots(rw, 1200, 0.8, 2.6)
    col = mix(col, rgb((64, 60, 54)), W * 0.5 * grit); h = h + 0.1 * grit
    rough = rough + W * (0.1 * moss + 0.15 * blist + 0.1 * dirt) - W * 0.1 * inner
    rough = rough + 0.15                                                          # 현관 지붕이 하늘을 비춰 청록으로 보여 더 거칠게
    save("roof", col, h, rough, 3.0)


ALL = ["ext", "band", "trim", "sign", "lobby", "stone", "tile", "plaster", "floor", "ceil", "roof"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
