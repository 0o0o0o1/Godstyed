# 0-14 작은 상가 줄 + 버스 정류장 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/shopstrip/<재질>_*.png
#   python scripts/shopstrip_textures.py [재질...]
# UV = scripts/shopstrip_build.py planar_uv: UVSC (metal·shutter 6, bus·bus2 12, 나머지 소품·간판 4 스터드 타일).
#   벽면 v = 높이/타일 (이미지 아래 = 낮은 쪽, office_textures.height_rows 와 같음).
# 맵 SA 그대로 쓰는 것 (여기서 안 구움): trim floor plaster ceil roof = 약국 SA Clone, ext = 약국처럼 Concrete + Town_Plaster.
# 사무실 소품 p_ 재사용: wood box paper dark(rubber 도) fabric(색 곱해 따뜻한 회색).
# 간판 sign1..6 = 글자 없는 바랜 색 판 — Color 만 6장, Normal·Roughness 는 sign 하나 공유.
# 4~6 스터드 타일이라 큰 얼룩·흘러내림은 반복돼 보임 → 잔결·작은 녹 점·옅은 먼지만. 균열·글자 없음.
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import office_textures as ot  # noqa: E402
from office_textures import N, noise, fbm, smooth, mix, fill, spots, height_rows, save  # noqa: E402

ot.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "shopstrip")

# 평균 색 목표 (옆 약국·마트 것과 맞춤: 셔터 ~0.55, 금속 ~0.43)
TGT = {"shutter": (0.52, 0.52, 0.5), "metal": (0.44, 0.45, 0.45), "paint": (0.76, 0.76, 0.73),
       "plastic": (0.78, 0.78, 0.77), "bus": (0.27, 0.42, 0.32), "bus2": (0.7, 0.69, 0.64), "seat": (0.2, 0.27, 0.42)}
SIGN = {"sign1": (0.27, 0.4, 0.52), "sign2": (0.6, 0.33, 0.24), "sign3": (0.32, 0.5, 0.56),
        "sign4": (0.55, 0.38, 0.45), "sign5": (0.62, 0.52, 0.26), "sign6": (0.32, 0.46, 0.32)}


def norm(col, tgt):
    col = np.clip(col, 0, None)
    return col * (np.array(tgt) / np.maximum(col.reshape(-1, 3).mean(0), 1e-4))


def dust(col, rough, amt, rng, metal=None):
    d = amt * smooth(0.35, 0.8, fbm(150, 4, rng=rng)) + amt * 0.4 * noise(1.5, rng=rng)
    col = mix(col, fill((150, 144, 134)), d)
    rough = rough + 0.5 * d
    if metal is not None:
        metal = metal * (1 - d)
    return col, rough, metal


def rust_spots(rng, count, rmin, rmax, bloom=10):
    """작은 녹 점 + 번짐 (점 하나하나 작게 — 타일 반복 안 보이게)."""
    s = spots(rng, count, rmin, rmax)
    b = np.clip(ot.blur(s, bloom) * 6, 0, 1) * smooth(0.3, 0.7, noise(6, rng=rng))
    return np.clip(s + 0.5 * b, 0, 1)


RUST = (112, 64, 38)


# ---------- 셔터 (아연 도금 골판, 녹 점·잔 줄무늬) ----------
def shutter():
    rng = np.random.default_rng(401)
    q = np.floor(noise(18, rng=rng) * 6) / 6                                   # 도금 결정
    col = fill((132, 134, 133)) * (0.9 + 0.16 * q)[..., None]
    col *= (0.93 + 0.12 * fbm(120, 4, rng=rng))[..., None]
    wh = smooth(0.5, 0.85, fbm(90, 4, rng=rng))                                  # 흰 산화
    col = mix(col, fill((168, 166, 158)), 0.35 * wh)
    st = noise(1.2, aniso=(1.0, 40.0), rng=rng) * smooth(0.45, 0.8, noise(40, rng=rng))  # 세로 잔 때 줄 (짧게)
    col = mix(col, col * 0.78, 0.5 * st)
    r = rust_spots(rng, 160, 1.0, 4.0)
    col = mix(col, fill(RUST), 0.85 * r)
    h = 0.5 + 0.02 * q + 0.08 * r - 0.02 * st
    met = 0.75 - 0.45 * wh - 0.7 * r
    rough = 0.42 + 0.12 * q + 0.3 * wh + 0.4 * r + 0.1 * st
    col, rough, met = dust(col, rough, 0.1, rng, met)
    save("shutter", norm(col, TGT["shutter"]), h, rough, 2.0, met)


# ---------- 금속 (알루미늄 창틀·셔터 통·철계단·홈통) ----------
def metal():
    rng = np.random.default_rng(402)
    br = noise(0.9, aniso=(80.0, 1.0), rng=rng)
    col = fill((122, 124, 125)) * (0.92 + 0.12 * br)[..., None]
    col *= (0.92 + 0.12 * fbm(110, 4, rng=rng))[..., None]
    ox = spots(rng, 240, 1.0, 3.0) * smooth(0.4, 0.7, noise(50, rng=rng))      # 흰 산화 점
    col = mix(col, fill((160, 158, 152)), 0.55 * ox)
    r = rust_spots(rng, 90, 1.0, 3.0, bloom=7)
    col = mix(col, fill(RUST), 0.75 * r)
    sc = smooth(0.9, 0.96, noise(0.8, aniso=(50.0, 3.0), rng=rng)) * smooth(0.5, 0.75, noise(90, rng=rng))
    col = mix(col, col * 1.12, 0.4 * sc)
    h = 0.5 + 0.03 * br + 0.05 * ox + 0.06 * r - 0.04 * sc
    met = 0.45 - 0.3 * ox - 0.4 * r                                              # 산화 알루미늄: 하늘 반사 줄임 (0.85 면 화면에서 하늘색)
    rough = 0.62 + 0.08 * br + 0.2 * ox + 0.3 * r - 0.08 * sc
    col, rough, met = dust(col, rough, 0.12, rng, met)
    save("metal", norm(col, TGT["metal"]), h, rough, 1.6, met)


# ---------- 간판 6색 (글자 없는 바랜 칠 판) — Normal·Roughness 공유 ----------
def sign():
    rng = np.random.default_rng(403)
    chalk = smooth(0.3, 0.85, fbm(45, 5, rng=rng))                                # 햇볕에 바램 (가루, 작게 — 4 스터드 반복)
    grain = noise(1.2, rng=rng)
    sc = np.clip(smooth(0.9, 0.96, noise(0.8, aniso=(60.0, 2.0), rng=rng)) +
                 smooth(0.92, 0.97, noise(0.8, aniso=(3.0, 50.0), rng=rng)), 0, 1) * smooth(0.45, 0.7, noise(80, rng=rng))
    ch = spots(rng, 70, 1.0, 3.0) * smooth(0.5, 0.75, noise(60, rng=rng))        # 잔 칠 벗겨짐
    dirt = smooth(0.4, 0.85, fbm(160, 4, rng=rng))
    h = 0.5 + 0.03 * grain - 0.04 * sc - 0.08 * ch
    rough = 0.6 + 0.2 * chalk + 0.05 * grain + 0.1 * sc + 0.15 * dirt
    save("sign", fill((128, 128, 128)), h, rough, 1.5)                            # Color 는 안 씀 (sign_Color 지움)
    os.remove(os.path.join(ot.OUT, "sign_Color.png"))
    for nm, c in SIGN.items():
        base = fill(tuple(int(v * 255) for v in c))
        col = mix(base, fill((196, 192, 182)), 0.18 * chalk)                      # 바랜 쪽은 희끗
        col *= (0.95 + 0.08 * grain)[..., None]
        col = mix(col, col * 1.15, 0.5 * sc)
        col = mix(col, fill((150, 146, 138)), 0.8 * ch)                          # 밑칠(회색) 드러남
        col = mix(col, fill((96, 90, 80)), 0.18 * dirt)
        faded = np.array(c) * 0.82 + np.array((0.6, 0.59, 0.56)) * 0.18
        col = norm(col, faded)
        from PIL import Image
        Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(ot.OUT, nm + "_Color.png"))
        print("saved", nm)


# ---------- 흰 칠 금속 (냉장고·세탁기·진열대·버스 안쪽) ----------
def paint():
    rng = np.random.default_rng(404)
    op = noise(3.0, rng=rng)
    col = fill((206, 205, 198)) * (0.97 + 0.05 * op)[..., None]
    yl = smooth(0.4, 0.85, fbm(140, 4, rng=rng))                                  # 누렇게 바램
    col = mix(col, fill((190, 180, 150)), 0.3 * yl)
    ch = spots(rng, 80, 1.0, 3.0) * smooth(0.5, 0.75, noise(70, rng=rng))
    col = mix(col, fill((90, 86, 82)), 0.8 * ch)
    r = rust_spots(rng, 40, 1.0, 2.0, bloom=6) * ch.clip(0, 1).max()
    col = mix(col, fill(RUST), 0.6 * r)
    h = 0.5 + 0.02 * op - 0.08 * ch
    met = 0.85 * ch * (1 - r)
    rough = 0.42 + 0.05 * op + 0.1 * yl + 0.2 * ch
    col, rough, met = dust(col, rough, 0.1, rng, met)
    save("paint", norm(col, TGT["paint"]), h, rough, 1.6, met)


# ---------- 흰 플라스틱 (옷 비닐·상품) ----------
def plastic():
    rng = np.random.default_rng(405)
    g = noise(1.4, rng=rng)
    col = fill((212, 212, 210)) * (0.97 + 0.05 * g)[..., None]
    col = mix(col, fill((200, 192, 170)), 0.25 * smooth(0.4, 0.85, fbm(130, 4, rng=rng)))
    sc = smooth(0.91, 0.97, noise(0.8, aniso=(45.0, 2.0), rng=rng)) * smooth(0.5, 0.75, noise(80, rng=rng))
    h = 0.5 + 0.03 * g - 0.04 * sc
    rough = 0.38 + 0.06 * g + 0.15 * sc
    col, rough, _ = dust(col, rough, 0.1, rng)
    save("plastic", norm(col, TGT["plastic"]), h, rough, 1.2)


def bus_paint(name, base, seed, grime_low):
    """버스 차체 칠: 분필처럼 바램, 작은 녹 점, 짧은 세로 때 줄, (bus2) 바퀴 쪽 길 때."""
    rng = np.random.default_rng(seed)
    op = noise(2.5, rng=rng)
    chalk = smooth(0.35, 0.85, fbm(200, 5, rng=rng))
    col = fill(base) * (0.97 + 0.05 * op)[..., None]
    col = mix(col, fill((190, 188, 178)), 0.28 * chalk)
    st = noise(1.5, aniso=(1.0, 60.0), rng=rng) * smooth(0.5, 0.8, noise(30, rng=rng))
    col = mix(col, col * 0.75, 0.45 * st)
    ch = spots(rng, 45 if grime_low else 110, 1.0, 3.0) * smooth(0.45, 0.75, noise(60, rng=rng))
    col = mix(col, fill((120, 118, 112)), 0.8 * ch)
    r = rust_spots(rng, 70, 1.0, 3.0, bloom=8)
    col = mix(col, fill(RUST), 0.75 * r)
    rough = 0.45 + 0.25 * chalk + 0.05 * op + 0.1 * st + 0.35 * r
    if grime_low:
        z = height_rows(12.0)                                                     # 차체 아래(바퀴 쪽) 길 때
        g = (1 - smooth(1.2, 3.2, z)) * (0.6 + 0.4 * fbm(60, 4, rng=rng))
        col = mix(col, fill((88, 80, 68)), 0.55 * g)
        rough = rough + 0.2 * g
    h = 0.5 + 0.02 * op - 0.07 * ch + 0.06 * r
    met = 0.8 * ch * (1 - r)
    col, rough, met = dust(col, rough, 0.1, rng, met)
    save(name, norm(col, TGT[name]), h, rough, 1.8, met)


def bus():
    bus_paint("bus", (76, 124, 92), 406, False)


def bus2():
    bus_paint("bus2", (206, 204, 192), 407, True)


# ---------- 버스 좌석 (파란 플라스틱 의자) ----------
def seat():
    rng = np.random.default_rng(408)
    g = noise(1.6, rng=rng)
    col = fill((56, 74, 116)) * (0.96 + 0.07 * g)[..., None]
    col = mix(col, fill((120, 130, 150)), 0.25 * smooth(0.4, 0.85, fbm(120, 4, rng=rng)))  # 바램
    sc = smooth(0.9, 0.96, noise(0.8, aniso=(40.0, 2.0), rng=rng)) * smooth(0.45, 0.75, noise(70, rng=rng))
    col = mix(col, fill((150, 156, 170)), 0.5 * sc)
    h = 0.5 + 0.04 * g - 0.05 * sc
    rough = 0.5 + 0.08 * g + 0.15 * sc
    col, rough, _ = dust(col, rough, 0.14, rng)
    save("seat", norm(col, TGT["seat"]), h, rough, 1.5)


ALL = ["shutter", "metal", "sign", "paint", "plastic", "bus", "bus2", "seat"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
