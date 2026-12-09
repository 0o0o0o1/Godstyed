# 사무실 소품 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/office/p_<재질>_*.png
#   python scripts/office_prop_textures.py [재질...]
# 소품 메시 UV = 축마다 Blender 좌표 / 4 (scripts/office_props.py _uv) → 4 스터드 타일, 1024 px = 256 px/스터드.
# 타일이 작아 잔결(나뭇결·천 짜임·기공)과 아주 약한 먼지만 넣음. 큰 얼룩·균열·글자는 넣지 않음 (반복되면 AI 티).
# 평균 색은 Studio 지금 색(office_props.py P_RGB)에 맞춤 → SurfaceAppearance 붙이고 MeshPart 색은 흰색.
# 금속류(metal, steel, paint 벗겨진 점)는 Metalness 맵도 만듦. 이음매 없음 (FFT 주기 노이즈, office_textures.py 도구).
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from office_textures import N, noise, fbm, smooth, mix, rgb, fill, grid_xy, spots, save  # noqa: E402

P_RGB = {"wood": (0.46, 0.36, 0.27), "laminate": (0.72, 0.7, 0.66), "metal": (0.55, 0.56, 0.57), "dark": (0.12, 0.12, 0.13),
         "fabric": (0.36, 0.4, 0.45), "seat": (0.18, 0.2, 0.24), "paper": (0.86, 0.85, 0.8), "screen": (0.05, 0.06, 0.07),
         "leather": (0.32, 0.24, 0.19), "soil": (0.2, 0.15, 0.1), "plant": (0.38, 0.33, 0.2), "box": (0.62, 0.52, 0.38),
         "paint": (0.45, 0.5, 0.52), "frp": (0.62, 0.64, 0.6), "steel": (0.42, 0.43, 0.44)}
PX = np.arange(N)


def fin(name, col, h, rough, nstr, metal=None, dust=0.07, rng=None):
    """약한 먼지 → 평균 색을 P_RGB 에 맞춤 → 저장."""
    if dust > 0:
        d = dust * smooth(0.35, 0.8, fbm(140, 4, rng=rng)) + dust * 0.4 * noise(1.5, rng=rng)
        col = mix(col, fill((150, 145, 136)), d)
        rough = rough + 0.5 * d
        if metal is not None:
            metal = metal * (1 - d)
    tgt = np.array(P_RGB[name])
    col = np.clip(col, 0, None)
    col = col * (tgt / np.maximum(col.reshape(-1, 3).mean(0), 1e-4))
    save("p_" + name, col, h, rough, nstr, metal)


def lines_x(k, warp, rng, amp=1.2):
    """가로로 흐르는 결 (행 방향 k 줄, 흔들림 warp). 이음매 없음: k 정수."""
    rows = np.repeat(PX[:, None], N, 1) / N
    return 0.5 + 0.5 * np.sin(2 * np.pi * (rows * k + amp * warp))


def weave(P, rng):
    """평직: 실 굵기 P px. 반환 (높이, 실마다 색 흔들림)."""
    x, y = np.meshgrid(PX, PX)
    cx, cy = x // P, y // P
    fx, fy = (x % P + 0.5) / P, (y % P + 0.5) / P
    over = (cx + cy) % 2 == 0
    h = np.where(over, np.sin(np.pi * fy), np.sin(np.pi * fx))
    nt = N // P
    tone_r = rng.standard_normal(nt)[cy]; tone_c = rng.standard_normal(nt)[cx]
    tone = np.where(over, tone_r, tone_c)
    return h, tone


# ---------- 나무 무늬 무늬목 (책상·문) ----------
def wood():
    rng = np.random.default_rng(201)
    w = fbm(300, 5, aniso=(3.0, 1.0), rng=rng)
    ring = 0.6 * lines_x(28, w, rng, 5.0) + 0.4 * lines_x(45, fbm(200, 4, aniso=(5.0, 1.0), rng=rng), rng, 4.0)
    ring = smooth(0.5, 0.95, ring) * (0.55 + 0.6 * fbm(160, 3, aniso=(8.0, 1.0), rng=rng))
    fine = noise(1.5, aniso=(70.0, 1.0), rng=rng)
    pore = smooth(0.82, 0.92, noise(1.2, aniso=(25.0, 1.0), rng=rng))
    col = mix(fill((132, 104, 78)), fill((92, 68, 48)), 0.55 * ring)
    col *= (0.9 + 0.18 * fine)[..., None]
    col *= (0.92 + 0.14 * fbm(120, 3, aniso=(6.0, 1.0), rng=rng))[..., None]
    col = mix(col, col * 0.6, 0.6 * pore)
    h = 0.5 + 0.05 * fine - 0.2 * pore - 0.03 * ring
    rough = 0.5 + 0.1 * ring + 0.15 * pore + 0.08 * fbm(90, 3, rng=rng)
    fin("wood", col, h, rough, 1.6, rng=rng)


# ---------- 멜라민 상판·가림판 ----------
def laminate():
    rng = np.random.default_rng(202)
    col = fill((184, 178, 168))
    col *= (0.97 + 0.06 * fbm(70, 4, rng=rng))[..., None]
    sp = noise(1.0, rng=rng)
    col *= (0.96 + 0.08 * sp)[..., None]
    sc = (smooth(0.9, 0.96, noise(0.8, aniso=(60.0, 1.0), rng=rng)) +
          smooth(0.9, 0.96, noise(0.8, aniso=(1.0, 60.0), rng=rng))) * smooth(0.45, 0.7, noise(90, rng=rng))
    col = mix(col, col * 1.08, 0.6 * np.clip(sc, 0, 1))
    h = 0.5 + 0.02 * sp - 0.05 * sc
    rough = 0.48 + 0.06 * sp + 0.15 * sc
    fin("laminate", col, h, rough, 1.0, rng=rng)


# ---------- 알루미늄·회색 금속 테 (칸막이 테두리·다리·서랍 받침) ----------
def metal():
    rng = np.random.default_rng(203)
    br = noise(0.9, aniso=(90.0, 1.0), rng=rng)
    col = fill((140, 143, 145)) * (0.92 + 0.14 * br)[..., None]
    col *= (0.95 + 0.08 * fbm(80, 4, rng=rng))[..., None]
    ox = spots(rng, 260, 1.0, 3.5) * smooth(0.4, 0.7, noise(60, rng=rng))
    col = mix(col, fill((168, 166, 160)), 0.6 * ox)
    sc = smooth(0.9, 0.96, noise(0.8, aniso=(50.0, 3.0), rng=rng)) * smooth(0.5, 0.75, noise(100, rng=rng))
    col = mix(col, col * 1.15, 0.5 * sc)
    h = 0.5 + 0.03 * br + 0.05 * ox - 0.05 * sc
    met = 0.88 - 0.5 * ox
    rough = 0.4 + 0.1 * br + 0.35 * ox - 0.1 * sc
    fin("metal", col, h, rough, 1.5, met, rng=rng)


# ---------- 검은 플라스틱 (모니터 테·키보드·의자 다리) ----------
def dark():
    rng = np.random.default_rng(204)
    st = noise(1.6, rng=rng)
    col = fill((31, 31, 33)) * (0.93 + 0.14 * st)[..., None]
    col *= (0.96 + 0.08 * fbm(90, 3, rng=rng))[..., None]
    sc = smooth(0.91, 0.97, noise(0.8, aniso=(45.0, 2.0), rng=rng)) * smooth(0.5, 0.75, noise(80, rng=rng))
    col = mix(col, fill((70, 70, 72)), 0.5 * sc)
    h = 0.5 + 0.06 * st - 0.05 * sc
    rough = 0.6 + 0.08 * st + 0.1 * sc
    fin("dark", col, h, rough, 2.0, dust=0.1, rng=rng)


# ---------- 칸막이 천 (청회색 평직) ----------
def fabric():
    rng = np.random.default_rng(205)
    h, tone = weave(8, rng)
    a, b = fill((96, 106, 120)), fill((80, 90, 104))
    col = mix(a, b, np.clip(0.5 + 0.35 * tone, 0, 1))
    col *= (0.82 + 0.25 * h)[..., None]
    fz = noise(1.0, rng=rng)
    col *= (0.95 + 0.1 * fz)[..., None]
    col *= (0.95 + 0.08 * fbm(110, 4, rng=rng))[..., None]
    hh = 0.4 * h + 0.1 * fz
    rough = 0.88 + 0.06 * fz
    fin("fabric", col, hh, rough, 3.0, dust=0.09, rng=rng)


# ---------- 의자 천 (짙은 굵은 짜임) ----------
def seat():
    rng = np.random.default_rng(206)
    h, tone = weave(16, rng)
    col = mix(fill((50, 55, 66)), fill((38, 42, 52)), np.clip(0.5 + 0.35 * tone, 0, 1))
    col *= (0.75 + 0.35 * h)[..., None]
    fz = noise(1.2, rng=rng)
    col *= (0.94 + 0.12 * fz)[..., None]
    wear = smooth(0.55, 0.85, fbm(150, 4, rng=rng))
    col = mix(col, col * 1.25, 0.35 * wear)
    hh = 0.45 * h + 0.08 * fz
    rough = 0.85 + 0.05 * fz - 0.08 * wear
    fin("seat", col, hh, rough, 3.5, dust=0.06, rng=rng)


# ---------- 종이 ----------
def paper():
    rng = np.random.default_rng(207)
    fib = noise(1.2, aniso=(6.0, 1.0), rng=rng) * 0.5 + noise(1.2, aniso=(1.0, 6.0), rng=rng) * 0.5
    col = fill((222, 219, 205)) * (0.97 + 0.05 * fib)[..., None]
    yel = smooth(0.4, 0.85, fbm(180, 4, rng=rng))
    col = mix(col, fill((210, 196, 160)), 0.25 * yel)
    wr = fbm(70, 4, rng=rng)
    h = 0.5 + 0.06 * wr + 0.03 * fib
    rough = 0.85 + 0.05 * fib
    fin("paper", col, h, rough, 2.0, dust=0.05, rng=rng)


# ---------- 모니터 화면 (꺼짐, 어둡게 유지) ----------
def screen():
    rng = np.random.default_rng(208)
    sm = smooth(0.45, 0.8, fbm(60, 4, rng=rng))
    col = fill((13, 15, 18))
    col = mix(col, fill((30, 31, 33)), 0.3 * sm)
    sp = spots(rng, 500, 0.6, 1.4)
    col = mix(col, fill((60, 58, 55)), 0.5 * sp)
    h = 0.5 + 0.01 * sm + 0.02 * sp
    rough = 0.12 + 0.3 * sm + 0.4 * sp
    fin("screen", col, h, rough, 1.0, dust=0.0, rng=rng)


# ---------- 가죽 소파 ----------
def leather():
    rng = np.random.default_rng(209)
    n1 = noise(5, rng=rng)
    peb = smooth(0.3, 0.7, n1)
    cr = smooth(0.035, 0.0, np.abs(noise(9, rng=rng) - 0.5)) * 0.8                 # 잔주름 (2026-12-09 진하게)
    col = fill((60, 41, 30)) * (0.88 + 0.2 * peb)[..., None]
    col = mix(col, col * 0.7, cr)
    wear = smooth(0.55, 0.85, fbm(160, 4, rng=rng))
    col = mix(col, fill((104, 88, 76)), 0.15 * wear)                                # 닳아 바랜 곳 (밝게 — 화면에서 결이 보이게)
    h = 0.5 + 0.12 * peb - 0.1 * cr
    rough = 0.5 + 0.1 * peb + 0.2 * wear + 0.1 * cr
    fin("leather", col, h, rough, 3.0, dust=0.07, rng=rng)


# ---------- 화분 흙 ----------
def soil():
    rng = np.random.default_rng(210)
    g1 = noise(2.5, rng=rng); g2 = noise(6, rng=rng)
    col = mix(fill((60, 45, 31)), fill((38, 28, 19)), smooth(0.3, 0.7, g1))
    col *= (0.85 + 0.3 * g2)[..., None]
    dry = smooth(0.5, 0.8, fbm(120, 4, rng=rng))
    col = mix(col, fill((96, 82, 64)), 0.35 * dry)
    per = spots(rng, 120, 1.5, 3.0)
    col = mix(col, fill((200, 196, 186)), 0.8 * per)
    h = 0.4 + 0.25 * g1 + 0.15 * g2 + 0.2 * per
    rough = 0.95
    fin("soil", col, h, rough, 5.0, dust=0.0, rng=rng)


# ---------- 마른 덤불 ----------
def plant():
    rng = np.random.default_rng(211)
    m = fbm(6, 4, rng=rng)
    col = mix(fill((110, 98, 58)), fill((78, 64, 38)), smooth(0.35, 0.65, m))
    tan = smooth(0.6, 0.75, noise(4, rng=rng))
    col = mix(col, fill((150, 130, 88)), 0.45 * tan)
    vein = smooth(0.92, 0.98, noise(1.0, aniso=(1.0, 20.0), rng=rng))
    col = mix(col, col * 0.7, 0.5 * vein)
    h = 0.4 + 0.3 * m - 0.1 * vein
    rough = 0.8 + 0.1 * tan
    fin("plant", col, h, rough, 4.0, dust=0.08, rng=rng)


# ---------- 골판지 상자 ----------
def box():
    rng = np.random.default_rng(212)
    fib = noise(1.0, aniso=(8.0, 1.0), rng=rng)
    col = fill((160, 134, 98)) * (0.94 + 0.12 * fib)[..., None]
    col *= (0.94 + 0.1 * fbm(90, 4, rng=rng))[..., None]
    x, _ = grid_xy(4)
    flute = 0.5 + 0.5 * np.sin(2 * np.pi * x * 30)                                 # 안쪽 골이 살짝 비침
    h = 0.5 + 0.03 * flute + 0.03 * fib
    rough = 0.9
    fin("box", col, h, rough, 1.5, dust=0.08, rng=rng)


# ---------- 칠한 금속 (서류장·사물함) ----------
def paint():
    rng = np.random.default_rng(213)
    op = noise(3.0, rng=rng)                                                        # 오렌지 필
    col = fill((115, 128, 133)) * (0.97 + 0.06 * op)[..., None]
    col *= (0.95 + 0.08 * fbm(100, 4, rng=rng))[..., None]
    ch = spots(rng, 90, 1.0, 3.0) * smooth(0.5, 0.75, noise(70, rng=rng))           # 잔 벗겨짐 (작게)
    col = mix(col, fill((96, 94, 92)), ch)
    sc = smooth(0.92, 0.97, noise(0.8, aniso=(45.0, 2.0), rng=rng)) * smooth(0.5, 0.75, noise(90, rng=rng))
    col = mix(col, col * 1.12, 0.5 * sc)
    h = 0.5 + 0.03 * op - 0.08 * ch - 0.04 * sc
    met = 0.9 * ch
    rough = 0.45 + 0.05 * op + 0.0 * ch + 0.12 * sc
    fin("paint", col, h, rough, 2.0, met, rng=rng)


# ---------- FRP 판 (화장실 칸막이) ----------
def frp():
    rng = np.random.default_rng(214)
    pb = smooth(0.35, 0.75, noise(4.0, rng=rng))
    col = fill((160, 165, 155)) * (0.96 + 0.06 * pb)[..., None]
    col *= (0.95 + 0.08 * fbm(110, 4, rng=rng))[..., None]
    h = 0.5 + 0.1 * pb
    rough = 0.55 + 0.08 * pb
    fin("frp", col, h, rough, 2.5, dust=0.08, rng=rng)


# ---------- 아연 도금 강판 (선반·설비) ----------
def steel():
    rng = np.random.default_rng(215)
    q1 = np.floor(noise(22, rng=rng) * 7) / 7
    q2 = np.floor(noise(30, rng=rng) * 5) / 5
    sp = 0.6 * q1 + 0.4 * q2                                                        # 스팽글 결정 무늬
    col = fill((108, 111, 113)) * (0.88 + 0.22 * sp)[..., None]
    wh = smooth(0.55, 0.85, fbm(130, 4, rng=rng))                                   # 흰 산화 (옅게)
    col = mix(col, fill((150, 150, 146)), 0.3 * wh)
    h = 0.5 + 0.02 * sp
    met = 0.9 - 0.4 * wh
    rough = 0.35 + 0.15 * sp + 0.3 * wh
    fin("steel", col, h, rough, 1.0, met, rng=rng)


ALL = list(P_RGB)

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
