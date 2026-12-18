# 주차 빌딩(Town2, 인수인계 ⑦-19) 전용 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/parking/<키>_<채널>.png
#   python scripts/parking_textures.py [이름...]
#   올리기: python scripts/upload_images.py Parking exports/textures/parking  → parking_place.lua PK 표
# UV 크기는 scripts/parking_build.py (planar_uv, UVSC) 그대로:
#   deck 16 · roof 16 · ramp 16 (윗면 = Blender x,y) · core 12 (옆면 u = 벽 따라, v = 높이; 층 바닥 높이 ≡ 0.5 mod 12)
#   stall·rstall = 한 칸 14 × 30 (u 0 = 칸 사이 세로선, v 0·1 = 머리 선 / 통로 끝 선)
#   hazard 4 (기둥 밑 1.2·요금소 섬 옆면, 바닥 높이 ≡ 0.5 mod 4) · stripe 2 (차단기 팔, 옆면은 u 가 길이, 윗면은 v 가 길이 → 45° 빗금)
#   signa..signf 층 표시 판 7 × 5 한 장 (u = 월드 x 오른쪽, 이미지 위 = 위) · psign P 간판 3 × 18 한 장 (양면 다 바로 읽힘)
# 경찰서 police_textures.py 처럼 바탕 + '낡은 결' 층 (사용자 "너무 깨끗해"). 긴 금 선은 바닥에도 옅게만.
# 반복 티 없앰 (2026-12-18 사용자 "텍스처가 반복적"): 타일에는 잔결·줄눈만, 기름·물·이끼·벗겨짐 같은 눈에 띄는 얼룩은
#   wearf (바닥)·wearw (천장·벽) 알파 아틀라스 4×4 → parking_build.py wear() 가 자리·방향·크기를 다르게 흩뿌림. 검사 = tile_tools.py.
# stall 은 deck 과, rstall 은 roof 와 같은 바탕 함수 (같은 결·톤) — 30 스터드 정사각 틀(2048 px)에서 14 × 30 을 잘라 늘림.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import office_textures as K
import police_textures as PT
import tile_tools as TT
from office_textures import smooth, blur, mix, rgb

K.OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "parking")   # police import 가 바꾼 것 되돌림
W = float(os.environ.get("PARKING_WEAR", "1.0"))
FONT = r"C:\Windows\Fonts"


def setN(n):
    K.N = n; PT.N = n


def nz(sc, aniso=(1.0, 1.0), rng=None):
    return K.noise(sc, aniso, rng)


def fb(sc, o=5, aniso=(1.0, 1.0), rng=None):
    return K.fbm(sc, o, aniso, rng)


def resize(a, w, h):
    """float 배열 (H,W) 또는 (H,W,3) → (h,w)."""
    if a.ndim == 3:
        return np.stack([resize(a[..., i], w, h) for i in range(a.shape[2])], -1)
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.LANCZOS), dtype=float)


def grid(Tu, Tv, n=None):
    n = n or K.N
    x = np.repeat(np.arange(n)[None, :] / n * Tu, n, 0)
    y = np.repeat(np.arange(n)[:, None] / n * Tv, n, 1)
    return x, y


# ---------- 바닥 콘크리트 바탕 (deck·stall / roof·rstall 같이 씀) ----------
def conc_base(T, seed, roof=False):
    """T × T 스터드 정사각 (K.N px). 크기는 스터드로 적어 틀 크기가 달라도 같은 결."""
    N = K.N; s = N / T; P = lambda st: st * s
    rng = np.random.default_rng(seed)
    x, y = grid(T, T)
    base = (134, 130, 121) if roof else (122, 120, 114)
    col = K.fill(base) * (0.93 + 0.10 * fb(P(7), 5, rng=rng))[..., None]           # 큰 톤
    col = mix(col, col * rgb((238, 230, 214)), 0.3 * fb(P(4), 4, rng=rng))         # 따뜻한 얼룩
    col *= (0.96 + 0.06 * nz(P(0.04), rng=rng))[..., None]                         # 시멘트 잔결
    trow = smooth(0.45, 0.75, fb(P(1.2), 4, aniso=(1.0, 3.0), rng=rng))            # 흙손 자국 (옅게)
    col = mix(col, col * 1.05, 0.35 * trow)
    h = 0.5 + 0.04 * fb(P(0.15), 3, rng=rng)
    agg = K.spots(rng, int(1.5 * T * T), P(0.025), P(0.06)) * smooth(0.35, 0.65, nz(P(3), rng=rng))
    agg = np.clip(blur(agg, 0.5), 0, 1)                                             # 드러난 골재 (닳은 자리)
    col = mix(col, col * rgb((176, 168, 156)) * (0.85 + 0.4 * nz(P(0.05), rng=rng))[..., None], 0.55 * agg)
    h -= 0.06 * agg
    rough = 0.82 + 0.08 * fb(P(1.5), 3, rng=rng)
    # ===== 낡은 결 =====
    rw = np.random.default_rng(seed + 1000)
    # 잔금은 안 그림 (구불한 검은 줄이 'AI 티' 로 보임, 2026-12-18 미리보기)
    # 흙먼지·부스러기
    dirt = smooth(0.5, 0.8, fb(P(0.8), 5, rng=rw))
    col = mix(col, rgb((104, 94, 78)), W * 0.35 * dirt)
    grit = K.spots(rw, int(0.5 * T * T), P(0.03), P(0.08)) * smooth(0.45, 0.7, nz(P(4), rng=rw))
    col = mix(col, rgb((84, 78, 70)), W * 0.3 * grit); h += 0.08 * grit
    rough = rough + W * (0.06 * dirt + 0.08 * grit)
    if roof:   # 옥상: 바램 (이끼는 wearf 조각)
        col = mix(col, rgb((168, 164, 152)), W * 0.25 * smooth(0.3, 0.8, fb(P(6), 5, rng=rw)))
    # 찌든 때 (1 스터드 안쪽 크기만 → 반복 안 보임): 구멍에 낀 검은 때·긁힌 밝은 자국 (2026-12-18 사용자 "너무 깔끔해")
    g1 = smooth(0.42, 0.7, fb(P(0.22), 5, rng=rw)); g2 = smooth(0.5, 0.72, fb(P(0.07), 4, rng=rw))
    col = mix(col, col * rgb((150, 142, 128)), W * 0.38 * g1)
    col = mix(col, col * 0.62, W * 0.3 * g2 * (0.4 + 0.6 * g1))
    scr = smooth(0.62, 0.8, fb(P(0.12), 4, aniso=(6.0, 1.0), rng=rw)); col = mix(col, col * 1.18, W * 0.35 * scr)
    h -= 0.05 * g2; rough = rough + W * 0.05 * g1
    col = TT.flatten(col, 1.0 / T)                                                  # 1 스터드보다 큰 얼룩 걷어냄
    return col, h, rough


def cell_crop(roof, seed):
    """30 스터드 틀(2048 px)에서 x 0..14 를 잘라 1024² 로 → 한 칸 UV 14 × 30."""
    setN(2048)
    col, h, rough = conc_base(30.0, seed, roof)
    w = int(round(2048 * 14 / 30))
    setN(1024)
    return resize(col[:, :w], 1024, 1024), resize(h[:, :w], 1024, 1024), resize(rough[:, :w], 1024, 1024)


def paint_lines(col, h, rough, seed, roof):
    """흰 주차선: u 0 세로선 (가장자리에 반씩), v 0·1 가로선. 좌표 = 한 칸 14 × 30."""
    rng = np.random.default_rng(seed)
    x, y = grid(14.0, 30.0)
    hw = 0.2                                                                        # 선 폭 0.4
    jit = 0.03 * (nz(20, aniso=(1.0, 2.14), rng=rng) - 0.5)                         # 붓 가장자리 흔들림
    dx = np.minimum(x, 14.0 - x) + jit; dy = np.minimum(y, 30.0 - y) + jit
    side = smooth(hw + 0.02, hw - 0.02, dx)
    head = smooth(hw + 0.02, hw - 0.02, dy)
    line = np.maximum(side, head)
    # 닳음: 바퀴가 지나는 끝쪽(통로 쪽 = 양 끝 4 스터드)과 바퀴 자리 위 가로선, 잘게 까짐
    ends = smooth(5.0, 0.5, np.minimum(y, 30.0 - y))
    wheel = smooth(1.4, 0.4, np.minimum(np.abs(x - 3.5), np.abs(x - 10.5)))
    chip = smooth(0.64, 0.68, fb(18, 5, aniso=(1.0, 2.14), rng=rng) + 0.05 * nz(1.5, rng=rng))
    worn = np.clip(chip + 0.5 * ends * side * smooth(0.4, 0.7, fb(40, 4, aniso=(1.0, 2.14), rng=rng))
                   + 0.6 * wheel * head * smooth(0.35, 0.65, fb(30, 4, aniso=(1.0, 2.14), rng=rng)), 0, 1)
    fade = 0.45 if roof else 0.3
    pcol = rgb((206, 202, 188)) * (0.92 + 0.08 * nz(3, rng=rng))[..., None]
    pcol = mix(pcol, rgb((170, 162, 140)), fade * fb(60, 4, rng=rng))              # 누렇게 바램
    a = line * (1 - worn) * (0.85 + 0.15 * nz(6, rng=rng))
    col = mix(col, mix(pcol, col, 0.15), a)                                         # 위에 쌓인 때 (밑색 조금 비침)
    h = h + 0.02 * a
    rough = rough * (1 - a) + 0.62 * a
    return col, h, rough


def deck():
    setN(1024); col, h, rough = conc_base(16.0, 301)
    K.save("deck", col, h, rough, 3.0)


def roof():
    setN(1024); col, h, rough = conc_base(16.0, 302, roof=True)
    K.save("roof", col, h, rough, 3.0)


def stall():
    col, h, rough = cell_crop(False, 301)
    col, h, rough = paint_lines(col, h, rough, 321, False)
    K.save("stall", col, h, rough, 3.0)


def rstall():
    col, h, rough = cell_crop(True, 302)
    col, h, rough = paint_lines(col, h, rough, 322, True)
    K.save("rstall", col, h, rough, 3.0)


def ramp():
    """경사로 16 × 16: deck 결 + 가로 미끄럼 방지 홈 (0.5 간격, 월드 z 방향으로 끊김 없음) + 바퀴 길 닳음."""
    setN(1024); col, h, rough = conc_base(16.0, 303)
    rng = np.random.default_rng(313)
    x, y = grid(16.0, 16.0)
    fy = (y + 0.02 * (nz(15, rng=rng) - 0.5)) % 0.5
    g = smooth(0.09, 0.05, np.abs(fy - 0.25))                                       # 홈 폭 0.1
    brk = smooth(0.62, 0.7, fb(20, 4, rng=rng) + 0.04 * nz(2, rng=rng))             # 홈 가장자리 부서짐
    g = np.clip(g + 0.6 * brk * smooth(0.16, 0.08, np.abs(fy - 0.25)), 0, 1)
    col = mix(col, col * 0.55, 0.75 * g)
    dirtg = g * smooth(0.4, 0.7, fb(20, 4, rng=rng))
    col = mix(col, rgb((76, 68, 56)), W * 0.5 * dirtg)                              # 홈에 낀 흙
    h = h - 0.25 * g
    col = TT.flatten(col, 1.0 / 16)
    rough = rough + 0.1 * g
    K.save("ramp", col, h, rough, 4.0)


def core():
    """계단·승강기 코어 벽 12 × 12: 도장 블록 (2 × 1, 반장 엇갈림), 아래 짙은 띠 (층 바닥 +0.5..+4) + 걸레받이."""
    setN(1024)
    rng = np.random.default_rng(304)
    T = 12.0; s = 1024 / T; P = lambda st: st * s
    x, y = grid(T, T)
    H = T - y                                                                       # 높이 (v)
    hf = (H - 0.5) % 12.0                                                           # 층 바닥에서 높이
    r = np.floor(y / 1.0).astype(int)
    xs = x / 2.0 + 0.5 * (r % 2)
    fx, fy = xs % 1.0, y % 1.0
    d = PT.edge_d(fx, fy, 2.0, 1.0)
    joint = smooth(0.06, 0.03, d)
    upper = rgb((176, 174, 164)); lower = rgb((84, 96, 94))
    band = smooth(4.0, 3.96, hf)
    col = mix(np.ones((1024, 1024, 3)) * upper, np.ones((1024, 1024, 3)) * lower, band)
    stripe = smooth(4.0, 3.97, hf) - smooth(3.7, 3.67, hf)                          # 띠 위 노란 줄 0.3
    col = mix(col, rgb((184, 150, 52)), stripe.clip(0, 1))
    base = smooth(0.9, 0.87, hf)                                                    # 걸레받이
    col = mix(col, rgb((52, 52, 50)), base)
    col *= (0.96 + 0.05 * nz(P(0.04), rng=rng))[..., None]                          # 블록 잔결 (도장 위로 비침)
    col *= (0.97 + 0.04 * fb(P(0.5), 3, rng=rng))[..., None]
    col = mix(col, col * 0.86, joint)
    h = 0.5 + 0.08 * smooth(0.0, 0.08, d) + 0.03 * fb(P(0.08), 3, rng=rng)
    rough = 0.7 + 0.08 * fb(P(1), 3, rng=rng) + 0.1 * joint
    # ===== 낡은 결 =====
    rw = np.random.default_rng(1304)
    g1 = smooth(0.45, 0.7, fb(P(0.2), 5, rng=rw)); g2 = smooth(0.55, 0.75, fb(P(0.06), 4, rng=rw))   # 찌든 때·잔 까짐 (작은 크기만)
    col = mix(col, col * rgb((178, 166, 142)), W * 0.55 * g1); col = mix(col, rgb((120, 116, 108)), W * 0.4 * g2)
    col = mix(col, rgb((74, 68, 58)), W * 0.45 * joint * smooth(0.35, 0.6, fb(P(0.3), 4, rng=rw)))   # 줄눈에 낀 때
    grime = smooth(2.2, 0.5, hf) * smooth(0.35, 0.7, fb(P(1.5), 4, rng=rw))          # 바닥 쪽 흙때
    col = mix(col, rgb((70, 64, 54)), W * 0.45 * grime)
    scuff = smooth(0.62, 0.8, fb(P(0.6), 4, aniso=(5.0, 1.0), rng=rw)) * smooth(1.0, 1.6, hf) * smooth(3.6, 3.0, hf)
    col = mix(col, rgb((60, 58, 56)), W * 0.3 * scuff)                              # 긁힌 자국
    mold = smooth(0.62, 0.8, fb(P(2), 5, rng=rw)) * (smooth(2.5, 0.6, hf) + smooth(9.5, 11.5, hf)).clip(0, 1)
    col = mix(col, rgb((46, 52, 40)), W * 0.4 * mold)
    rough = rough + W * 0.1 * grime
    col = TT.flatten(col, 1.0 / T, "u")                                             # 높이 띠는 남기고 가로 반복만 걷어냄
    K.save("core", col, h, rough, 3.0)


def diag_paint(T, P, cols, seed, scuff_h):
    """45° 빗금 도장 (주기 P 스터드, cols = 두 색). 바탕 금속/콘크리트 위. T 타일."""
    rng = np.random.default_rng(seed)
    x, y = grid(T, T)
    t = ((x + y) % P) / P
    w = 0.012 * T / P
    m = smooth(0.5 - w, 0.5 + w, t) * smooth(1.0, 1.0 - w, t)                      # 0 = 첫 색, 1 = 둘째 색
    col = mix(np.ones((1024, 1024, 3)) * rgb(cols[0]), np.ones((1024, 1024, 3)) * rgb(cols[1]), m)
    col *= (0.95 + 0.06 * nz(2, rng=rng))[..., None]
    return col, m, x, y


def hazard():
    """기둥 밑·섬 옆면 4 × 4: 노랑·검정 45° 빗금 (주기 1), 범퍼 긁힘·까짐·바닥 흙때."""
    setN(1024)
    col, m, x, y = diag_paint(4.0, 1.0, ((200, 160, 40), (34, 33, 31)), 305, 0)
    rng = np.random.default_rng(1305)
    H = 4.0 - y; hf = (H - 0.5) % 4.0                                                # 바닥에서 높이 (띠 = 0..1.2)
    col = mix(col, rgb((150, 128, 70)), W * 0.35 * smooth(0.3, 0.8, fb(120, 5, rng=rng)) * (1 - m))   # 바램
    cn = fb(40, 5, rng=rng) + 0.05 * nz(1.5, rng=rng)
    chip = smooth(0.64, 0.66, cn) * smooth(0.4, 0.6, nz(160, rng=rng)) * min(W, 1.0)
    col = mix(col, rgb((118, 114, 106)) * (0.85 + 0.25 * nz(3, rng=rng))[..., None], chip)   # 콘크리트 드러남
    scr = smooth(0.6, 0.78, fb(30, 4, aniso=(8.0, 1.0), rng=rng)) * smooth(0.3, 0.5, hf) * smooth(1.1, 0.8, hf)
    col = mix(col, rgb((56, 54, 52)), W * 0.45 * scr)                                # 범퍼 고무 자국
    scrape = smooth(0.66, 0.8, fb(20, 4, aniso=(10.0, 1.0), rng=rng)) * smooth(0.4, 0.6, hf) * smooth(1.0, 0.8, hf)
    col = mix(col, rgb((140, 136, 126)), W * 0.5 * scrape)                           # 긁혀 벗겨짐
    grime = smooth(0.45, 0.0, hf) * smooth(0.3, 0.7, fb(60, 4, rng=rng))
    col = mix(col, rgb((74, 66, 54)), W * 0.6 * np.clip(grime + 0.25 * smooth(0.5, 0.85, fb(80, 5, rng=rng)), 0, 1))
    h = 0.5 + 0.02 * nz(2, rng=rng) - 0.1 * chip - 0.05 * scrape
    rough = 0.6 + 0.1 * fb(40, 3, rng=rng) + 0.3 * chip + 0.2 * grime
    K.save("hazard", col, h, rough, 3.0)


def stripe():
    """차단기 팔 2 × 2: 빨강·흰 45° 빗금 (주기 2 = 한 색 1 스터드), 바램·까진 금속·때."""
    setN(1024)
    col, m, x, y = diag_paint(2.0, 2.0, ((168, 40, 34), (214, 210, 200)), 306, 0)
    rng = np.random.default_rng(1306)
    col = mix(col, rgb((190, 120, 110)), W * 0.35 * smooth(0.3, 0.8, fb(100, 5, rng=rng)) * (1 - m))   # 빨강 바램
    col = mix(col, col * rgb((200, 190, 170)), W * 0.4 * smooth(0.3, 0.8, fb(80, 5, rng=rng)) * m)      # 흰색 누렇게
    cn = fb(30, 5, rng=rng) + 0.05 * nz(1.5, rng=rng)
    chip = smooth(0.65, 0.67, cn) * min(W, 1.0)
    rust = smooth(0.71, 0.73, cn) * min(W, 1.0)
    col = mix(col, rgb((128, 128, 124)), chip); col = mix(col, rgb((104, 60, 36)), rust)
    drip = (PT.drag_down(np.clip(chip + rust, 0, 1), 5, 30, 0.93) - chip - rust).clip(0, 1)
    col = mix(col, rgb((110, 66, 40)), W * 0.4 * drip * smooth(0.45, 0.7, nz(8, aniso=(1.0, 20.0), rng=rng)))
    col = mix(col, rgb((48, 46, 42)), W * 0.35 * smooth(0.5, 0.8, fb(60, 5, rng=rng)))
    h = 0.5 + 0.02 * nz(1.5, rng=rng) - 0.1 * chip - 0.06 * rust
    metal = 0.8 * chip
    rough = 0.5 + 0.12 * fb(50, 3, rng=rng) + 0.2 * chip + 0.35 * rust
    K.save("stripe", col, h, rough, 3.0, metal)


# ---------- 간판 (PIL 로 그린 뒤 낡은 결) ----------
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT, name), size)


def ctext(d, cx, cy, text, f, fill):
    b = d.textbbox((0, 0), text, font=f)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), text, font=f, fill=fill)


def sign_wear(img, seed, hpx, vpx, screws):
    """그린 판 (PIL RGB, 실제 비율) → 1024² 로 늘린 뒤 낡은 결. hpx·vpx = 1024² 에서 스터드당 가로·세로 px."""
    ar = vpx / hpx
    col = np.asarray(img.resize((1024, 1024), Image.LANCZOS), dtype=float) / 255.0
    setN(1024)
    rng = np.random.default_rng(seed)
    A = (1.0, ar) if ar >= 1 else (1.0 / ar, 1.0)
    fade = smooth(0.3, 0.85, fb(140, 5, aniso=A, rng=rng))
    col = mix(col, col * 0.75 + rgb((150, 150, 146)) * 0.25, W * 0.5 * fade)           # 햇빛에 바램 (회색 쪽)
    col *= (0.96 + 0.05 * nz(1.5, rng=rng))[..., None]
    cn = fb(24, 5, aniso=A, rng=rng) + 0.05 * nz(1.5, rng=rng)
    reg = smooth(0.35, 0.65, nz(150, aniso=A, rng=rng))
    chip = smooth(0.655, 0.675, cn) * reg * min(W, 1.0)
    rust = smooth(0.715, 0.735, cn) * reg * min(W, 1.0)
    col = mix(col, rgb((130, 130, 124)) * (0.9 + 0.15 * nz(3, rng=rng))[..., None], chip)
    col = mix(col, rgb((100, 58, 34)) * (0.8 + 0.3 * nz(2, rng=rng))[..., None], rust)
    col = mix(col, col * 0.8, (smooth(0.63, 0.66, cn) * reg - chip).clip(0, 1) * 0.6)
    # 나사 구멍 녹 → 아래로 녹물
    sc = np.zeros((1024, 1024))
    yy, xx = np.mgrid[0:1024, 0:1024]
    for (u, v) in screws:
        px, py = u * 1023, (1 - v) * 1023
        rr = np.sqrt(((xx - px) / (0.06 * hpx)) ** 2 + ((yy - py) / (0.06 * vpx)) ** 2)   # 나사 반지름 0.06
        sc = np.maximum(sc, smooth(1.0, 0.4, rr))
    col = mix(col, rgb((70, 64, 58)), sc)
    allr = np.clip(rust + 0.8 * sc, 0, 1)
    step = max(1, int(round(0.03 * vpx)))
    drip = (PT.drag_down(allr, step, 60, 0.955) - allr).clip(0, 1) * smooth(0.4, 0.7, nz(8, aniso=(1.0, 20.0), rng=rng))
    col = mix(col, rgb((112, 66, 38)), W * 0.6 * drip)
    top = smooth(0.3, 0.0, yy / 1023.0)
    streak = PT.vstreak(rng, 14, 20.0) * (0.4 + 0.6 * top)
    col = mix(col, col * rgb((96, 90, 80)), W * 0.45 * streak)                          # 위에서 흘러내린 때
    col = mix(col, rgb((46, 44, 40)), W * 0.3 * smooth(0.5, 0.8, fb(60, 5, aniso=A, rng=rng)))
    h = 0.5 + 0.02 * nz(1.5, rng=rng) - 0.12 * chip - 0.08 * rust - 0.2 * sc
    metal = 0.5 * chip
    rough = 0.55 + 0.1 * fade + 0.25 * chip + 0.3 * rust + W * 0.15 * drip
    return col, h, rough, metal


SIGNS = {  # 키: (큰 글자, 아래 띠 글자 (영어 — 2026-12-18 사용자 "한글 말고 영어로"), 바탕 RGB, 글자 RGB)  — 바탕은 parking_build.py RGB signa..f
    "signa": ("1F", "LEVEL 1", (54, 104, 156), (236, 234, 226)),
    "signb": ("2F", "LEVEL 2", (52, 128, 92), (236, 234, 226)),
    "signc": ("3F", "LEVEL 3", (196, 160, 52), (34, 34, 32)),
    "signd": ("4F", "LEVEL 4", (164, 70, 58), (236, 234, 226)),
    "signe": ("5F", "LEVEL 5", (112, 84, 152), (236, 234, 226)),
    "signf": ("RF", "ROOF", (104, 104, 102), (236, 234, 226)),
}


def floor_sign(key):
    big, kor, bg, fg = SIGNS[key]
    Wp, Hp = 1400, 1000                                                              # 7 × 5
    img = Image.new("RGB", (Wp, Hp), bg); d = ImageDraw.Draw(img)
    d.rectangle([28, 28, Wp - 29, Hp - 29], outline=fg, width=14)                    # 안쪽 테두리
    ctext(d, Wp / 2, 360, big, font("arialbd.ttf", 560), fg)
    d.rectangle([70, 680, Wp - 71, 920], fill=fg)                                    # 아래 띠 (반전)
    ctext(d, Wp / 2, 800, kor, font("arialbd.ttf", 170), bg)
    # 7:5 → 1024² : 세로가 1.4배 늘어남 → noise 는 가로로 1.4 길게 (ar = 세로 px/스터드 ÷ 가로 = 205/146)
    col, h, rough, metal = sign_wear(img, 400 + list(SIGNS).index(key), 1024 / 7, 1024 / 5, [(0.03, 0.04), (0.97, 0.04), (0.03, 0.96), (0.97, 0.96)])
    K.save(key, col, h, rough, 3.0, metal)


def signa(): floor_sign("signa")
def signb(): floor_sign("signb")
def signc(): floor_sign("signc")
def signd(): floor_sign("signd")
def signe(): floor_sign("signe")
def signf(): floor_sign("signf")


def psign():
    """P 간판 3 × 18: 파란 판, 위 흰 네모 안 파란 P, 아래 세로로 쌓은 PARKING, 맨 아래 24H."""
    Wp, Hp = 600, 3600
    bg, fg = (36, 70, 140), (236, 234, 226)
    img = Image.new("RGB", (Wp, Hp), bg); d = ImageDraw.Draw(img)
    d.rectangle([18, 18, Wp - 19, Hp - 19], outline=fg, width=10)
    d.rounded_rectangle([60, 70, Wp - 61, 550], radius=50, fill=fg)
    ctext(d, Wp / 2, 312, "P", font("arialbd.ttf", 470), bg)
    fk = font("arialbd.ttf", 300)
    for i, ch in enumerate("PARKING"):
        ctext(d, Wp / 2, 800 + i * 315, ch, fk, fg)
    d.rectangle([80, 2920, Wp - 81, 2935], fill=fg)
    ctext(d, Wp / 2, 3220, "24H", font("arialbd.ttf", 230), fg)
    # 3:18 → 1024²: 세로가 6배 늘어남 쪽 반대 (가로 341 px/스터드, 세로 57) → ar = 57/341
    col, h, rough, metal = sign_wear(img, 499, 1024 / 3, 1024 / 18, [(0.08, 0.015), (0.92, 0.015), (0.08, 0.985), (0.92, 0.985)])
    K.save("psign", col, h, rough, 3.0, metal)


def ceil():
    """천장 16 × 16 (슬래브 밑면): 노출 콘크리트, 거푸집 합판 자국 (4 × 8, 이음 줄·결), 물 샌 얼룩·백화·그을음.
    2026-12-18: 처음엔 전망대 Observatory_ceil (텍스 천장 격자) 을 빌렸으나 주차장에 안 맞아 전용으로."""
    setN(1024)
    rng = np.random.default_rng(307)
    T = 16.0; s = 1024 / T; P = lambda st: st * s
    x, y = grid(T, T)
    col = K.fill((150, 147, 139)) * (0.93 + 0.09 * fb(P(6), 5, rng=rng))[..., None]
    col *= (0.96 + 0.05 * nz(P(0.04), rng=rng))[..., None]
    fx, fy = (x / 4.0) % 1.0, (y / 8.0) % 1.0
    pi = (np.floor(x / 4.0) + 4 * np.floor(y / 8.0)).astype(int) % 16
    tone = rng.uniform(0.94, 1.05, 16)[pi]                                           # 판마다 톤
    col *= tone[..., None]
    grain = fb(P(0.6), 4, aniso=(1.0, 12.0), rng=rng)                                # 합판 결 (세로)
    col *= (0.97 + 0.04 * grain)[..., None]
    d = PT.edge_d(fx, fy, 4.0, 8.0)
    seam = smooth(0.05, 0.02, d)
    col = mix(col, col * 0.8, 0.6 * seam)                                            # 판 이음 (조금 튀어나온 줄)
    tie = np.zeros_like(x)
    for cx in (1.0, 3.0):
        for cy in (2.0, 6.0):
            dd = np.sqrt(((fx * 4 - cx)) ** 2 + ((fy * 8 - cy)) ** 2)
            tie = np.maximum(tie, smooth(0.09, 0.05, dd))
    col = mix(col, col * 0.6, 0.7 * tie)                                             # 폼타이 구멍
    h = 0.5 + 0.03 * grain + 0.05 * seam - 0.15 * tie
    rough = 0.85 + 0.06 * fb(P(1), 3, rng=rng)
    rw = np.random.default_rng(1307)
    col = mix(col, rgb((70, 68, 64)), W * 0.2 * smooth(0.5, 0.85, fb(P(0.6), 5, rng=rw)))   # 옅은 그을음 (큰 물 얼룩은 wearw 조각)
    g1 = smooth(0.45, 0.7, fb(P(0.22), 5, rng=rw)); col = mix(col, col * rgb((168, 158, 138)), W * 0.3 * g1)   # 찌든 때 (작은 크기만)
    col = TT.flatten(col, 1.0 / T)
    K.save("ceil", col, h, rough, 3.0)


# ---------- 낡음 조각 아틀라스 (알파, 4 × 4, 칸 가장자리 알파 0) ----------
def _cells(rng):
    """칸 안 좌표 (-1..1), 칸 번호, 둥글지 않은 거리 (칸마다 다른 모양)."""
    N = 1024; C = N // 4
    p = (np.arange(N) + 0.5) % C / C * 2 - 1
    dx = np.repeat(p[None, :], N, 0); dy = np.repeat(p[:, None], N, 1)
    q = np.arange(N) // C; k = np.repeat(q[:, None], N, 1) * 4 + np.repeat(q[None, :], N, 0)
    big = fb(34, 5, rng=rng) - 0.5; big /= big.std(); fine = fb(7, 4, rng=rng) - 0.5; fine /= fine.std()
    r = np.sqrt(dx ** 2 + dy ** 2) + 0.15 * big + 0.04 * fine
    edge = smooth(0.97, 0.78, np.maximum(np.abs(dx), np.abs(dy)))
    return dx, dy, k, r, edge, big, fine


def _save_wear(name, col, a, h, rough):
    os.makedirs(K.OUT, exist_ok=True)
    u8 = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(u8(np.dstack([col, a])), "RGBA").save(os.path.join(K.OUT, name + "_Color.png"))
    Image.fromarray(u8(K.normal_from_height(h, 3.0))).save(os.path.join(K.OUT, name + "_Normal.png"))
    Image.fromarray(u8(rough * np.ones_like(a))).save(os.path.join(K.OUT, name + "_Roughness.png"))
    print("saved", name)


def wearf():
    """바닥 조각: 0~3 기름 · 4~7 마른 물웅덩이 · 8~11 타이어 줄 (u 방향) · 12~13 이끼 · 14~15 흙먼지."""
    setN(1024); rng = np.random.default_rng(351)
    dx, dy, k, r, edge, big, fine = _cells(rng); row = k // 4
    blob = smooth(0.74, 0.3, r); n = fb(10, 4, rng=rng); gr = (0.85 + 0.3 * nz(2, rng=rng))[..., None]
    ring = smooth(0.5, 0.66, r) * smooth(0.76, 0.69, r)
    oil = blob * (0.6 + 0.5 * n)
    pud = (0.34 + 0.2 * n) * smooth(0.74, 0.6, r) + 0.35 * ring
    t = smooth(0.17, 0.07, np.abs(np.abs(dy + 0.06 * np.sin(2 * dx + k)) - 0.5) + 0.02 * fine)
    tire = t * smooth(0.95, 0.35, np.abs(dx)) * smooth(0.25, 0.7, fb(16, 4, aniso=(5.0, 1.0), rng=rng)) * 0.75
    moss = smooth(0.72, 0.45, r + 0.10 * fine) * smooth(0.3, 0.55, n + 0.2 * blob) * 0.9
    dust = smooth(0.78, 0.25, r) * smooth(0.25, 0.7, n) * 0.85
    sel = [row == 0, row == 1, row == 2, (k == 12) | (k == 13), k >= 14]
    a = np.select(sel, [oil, pud, tire, moss, dust]) * edge
    col = np.select([m[..., None] for m in sel], [np.ones(a.shape + (3,)) * rgb(c) for c in
                    ((44, 41, 37), (78, 71, 60), (46, 44, 42), (60, 70, 42), (104, 94, 76))]) * gr
    h = 0.5 + 0.12 * moss * (row == 3) * n
    rough = np.select(sel, [0.5 + 0 * a, 0.75 + 0 * a, 0.75 + 0 * a, 0.95 + 0 * a, 0.95 + 0 * a])
    _save_wear("wearf", col, a, h, rough)


def wearw():
    """천장·벽 조각 (이미지 위 = 벽 위): 0~3 천장 물 얼룩+백화 테두리 · 4~7 그을음·곰팡이 · 8~11 흘러내린 물때 · 12~15 칠 벗겨짐 (블록 드러남)."""
    setN(1024); rng = np.random.default_rng(352)
    dx, dy, k, r, edge, big, fine = _cells(rng); row = k // 4
    n = fb(10, 4, rng=rng); gr = (0.85 + 0.3 * nz(2, rng=rng))[..., None]
    ring = smooth(0.52, 0.66, r) * smooth(0.76, 0.7, r); eff = ring * smooth(0.45, 0.65, n)
    leak = 0.5 * smooth(0.74, 0.6, r) * (0.6 + 0.6 * n) + 0.4 * ring
    soot = 0.65 * smooth(0.8, 0.15, r) * (0.5 + 0.7 * n)
    v = (dy + 1) / 2                                                                  # 0 = 위
    col1 = smooth(0.42, 0.66, fb(9, 4, aniso=(1.0, 14.0), rng=rng))
    run = 0.85 * col1 * smooth(0.02, 0.12, v) * smooth(0.95, 0.2, v + 0.12 * big) * smooth(0.85, 0.4, np.abs(dx))
    peel = smooth(0.60, 0.57, r + 0.05 * fine); lip = smooth(0.68, 0.6, r + 0.05 * fine) * (1 - peel)
    sel = [row == 0, row == 1, row == 2, row == 3]
    a = np.select(sel, [np.maximum(leak, 0.6 * eff), soot, run, np.maximum(0.95 * peel, 0.35 * lip)]) * edge
    J = lambda c: np.ones(a.shape + (3,)) * rgb(c)
    c0 = mix(J((98, 86, 66)), J((206, 204, 194)), eff)
    c1 = np.where((k % 4 < 2)[..., None], J((58, 56, 54)), J((54, 60, 46)))
    c3 = mix(J((62, 60, 54)), J((128, 124, 116)), peel)
    col = np.select([m[..., None] for m in sel], [c0, c1, J((88, 80, 66)), c3]) * gr
    _save_wear("wearw", col, a, 0.5 - 0.12 * peel * (row == 3), 0.85 + 0 * a)


def wearg():
    """찌든 때: 0~3 벽·기둥 밑에 쌓인 흙때 (아래쪽 진함) · 4~7 넓게 번진 얼룩 (아주 크게 깖) · 8~11 난간에서 흘러내린 긴 물때 (위쪽 진함) · 12~15 부스러기·낙엽."""
    setN(1024); rng = np.random.default_rng(353)
    dx, dy, k, r, edge, big, fine = _cells(rng); row = k // 4
    v = (dy + 1) / 2; side = smooth(0.98, 0.6, np.abs(dx) + 0.06 * big)
    n = fb(12, 5, rng=rng); n = (n - n.mean()) / n.std()
    pile = smooth(0.15, 1.0, v + 0.13 * big + 0.05 * n) ** 1.5 * (0.8 + 0.12 * n) * side * smooth(0.0, 0.12, v)
    m2 = fb(40, 6, rng=rng); m2 = (m2 - m2.mean()) / m2.std()
    mott = 0.68 * smooth(-1.2, 1.8, m2 + 0.25 * n) * smooth(1.0, 0.35, np.sqrt(dx ** 2 + dy ** 2) + 0.12 * big) * edge
    s1 = fb(7, 4, aniso=(1.0, 30.0), rng=rng); s1 = (s1 - s1.mean()) / s1.std()
    ln = nz(14, aniso=(1.0, 60.0), rng=rng); ln = (ln - ln.mean()) / ln.std()     # 줄마다 길이가 다름
    runs = 0.85 * smooth(-0.2, 1.6, s1 + 0.4 * ln) * smooth(0.0, -0.75, v - 0.62 - 0.2 * ln) ** 0.8 * side * smooth(0.99, 0.85, v)
    rd = np.sqrt(dx ** 2 + dy ** 2) + 0.2 * big
    bits = np.maximum(K.spots(rng, 9000, 0.8, 1.9), K.spots(rng, 2200, 1.9, 4.2))
    bits = bits * smooth(0.62, 0.5, rd + 0.9 * (nz(7, rng=rng) - 0.4)) * edge
    a = np.select([row == 0, row == 1, row == 2, row == 3], [pile, mott, runs, 0.95 * bits])
    J = lambda c: np.ones(a.shape + (3,)) * rgb(c)
    tone = nz(5, rng=rng)[..., None]
    c1 = np.select([(k == i)[..., None] for i in (4, 5, 6)], [J((52, 48, 42)), J((76, 64, 46)), J((58, 58, 50))], J((46, 44, 42)))
    cb = np.where(tone > 0.5, J((96, 68, 38)), J((54, 48, 40)))
    col = np.select([(row == i)[..., None] for i in range(4)], [J((62, 54, 42)), c1, J((50, 46, 40)), cb]) * (0.8 + 0.4 * nz(2, rng=rng))[..., None]
    _save_wear("wearg", col, np.clip(a, 0, 0.95), 0.5 + 0.1 * bits * (row == 3), 0.93 + 0 * a)


ALL = ["wearf", "wearw", "wearg", "deck", "roof", "stall", "rstall", "ramp", "ceil", "core", "hazard", "stripe",
       "signa", "signb", "signc", "signd", "signe", "signf", "psign"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
