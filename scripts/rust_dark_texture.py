# 녹 MaterialVariant "Town_RustDark" 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/rustdark/RustDark_<채널>.png
#   python scripts/rust_dark_texture.py
#   올리기: python scripts/upload_images.py RustDark exports/textures/rustdark/RustDark_*.png
# 쓰는 곳: 마을 place 의 MaterialService:SetBaseMaterialOverride(CorrodedMetal, "Town_RustDark")
#   → 변형 없이 CorrodedMetal 만 쓴 파트·메시 전부 (동쪽 경사로 난간 기둥 등, 2026-12-18 사용자 "녹이 너무 연함").
# 색 맵은 파트 Color 와 곱해진다 → 최종색이 파트 Color 를 넘지 못함.
#   1판: 파트 색(≈74,57,47) 그대로 → "검정 같음" / 2판: 상한까지 → "갈색 나무 울타리 같음".
#   3판(지금): 갈색 계열 파트 Color 를 가장 밝은 채널이 252 가 되게 올림 (원래 색은 속성 OrigColor) → 74,57,47 은 ≈ 252,194,160.
#   그 색 기준으로 맵을 잡고, 나무처럼 안 보이게: 잔 알갱이 녹, 경계 날카로운 녹 덩이, 남은 검은 페인트·쇠(금속), 일어난 비늘·패임, 울퉁불퉁 노멀.
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import office_textures as K
from office_textures import smooth, mix, rgb

K.N = 1024
K.OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "rustdark")
N = K.N
BASE = np.array([252, 194, 160]) / 255.0       # 밝힌 뒤 대부분 파트의 Color


def target(c):
    """원하는 최종(곱한 뒤) 색 → 맵 색."""
    return np.clip(rgb(c) / BASE, 0, 1)


def rust_dark():
    rng = np.random.default_rng(1218)
    nz = lambda s, a=(1.0, 1.0): K.noise(s, a, rng)
    fb = lambda s, o=5, a=(1.0, 1.0): K.fbm(s, o, a, rng)

    big = fb(170, 4)
    mid = fb(55, 4)
    fine = fb(10, 3)
    zs = lambda a: np.clip(0.5 + (a - a.mean()) / (a.std() * 6), 0, 1)   # 0.5 ± 3σ 로 펴기
    grain = zs(nz(1.0))                   # 녹 알갱이 (한 픽셀 단위)
    grain2 = zs(nz(2.5))
    warp = fb(30, 3)

    # 녹 덮인 정도: 큰 얼룩 + 가장자리 거칠게 (경계 날카로움)
    cover_f = big * 0.55 + mid * 0.30 + fine * 0.15 + (grain2 - 0.5) * 0.10
    rust = smooth(0.40, 0.46, cover_f)                 # 녹 (나머지 = 남은 검은 페인트·쇠)
    thick = smooth(0.46, 0.66, cover_f)                # 두꺼운 녹 (더 진하고 울퉁불퉁)
    edge = np.clip(smooth(0.37, 0.41, cover_f) - smooth(0.41, 0.47, cover_f), 0, 1)  # 페인트 들뜬 테두리
    bright = smooth(0.60, 0.74, mid * 0.5 + warp * 0.3 + grain2 * 0.2) * rust        # 주황 녹 꽃
    # 일어난 녹 비늘 (두꺼운 곳에서 판처럼)
    cell = nz(14) * 0.7 + fine * 0.3
    flake = smooth(0.60, 0.63, cell) * thick
    flake_rim = np.clip(flake - np.roll(flake, -2, 0), 0, 1)          # 위 테두리 밝게
    flake_sh = np.clip(np.roll(flake, 3, 0) - flake, 0, 1)            # 아래 그림자
    pits = smooth(0.78, 0.84, nz(2.2) * 0.75 + fine * 0.25) * rust
    holes = smooth(0.86, 0.90, nz(5) * 0.8 + mid * 0.2) * thick       # 깊게 패인 곳

    c_paint = target((44, 42, 40))        # 남은 검은 페인트 (약간 푸른 회흑)
    c_iron = target((62, 56, 50))         # 드러난 쇠
    c_dark = target((70, 32, 16))         # 진한 고동 녹
    c_mid = target((118, 52, 22))         # 녹 (주 색)
    c_bri = target((160, 78, 30))         # 주황 녹
    c_pit = target((26, 15, 10))

    col = mix(np.ones((N, N, 3)) * c_paint, c_iron, smooth(0.5, 0.8, fine) * 0.5)
    col = mix(col, c_dark * 0.9, edge * 0.7)                         # 페인트 아래로 스민 녹 테두리
    rc = mix(np.ones((N, N, 3)) * c_mid, c_dark, smooth(0.40, 0.70, zs(fb(18, 3)) * 0.6 + grain2 * 0.4) * 0.85)
    rc = mix(rc, c_bri, bright * (0.5 + 0.5 * grain))
    rc *= (0.70 + 0.55 * grain)[..., None]                           # 알갱이 (녹의 거친 결)
    rc = mix(rc, c_bri * 1.1, flake_rim * 0.8)
    col = mix(col, rc, rust)
    col = mix(col, c_pit, np.clip(pits * 0.8 + holes + flake_sh * 0.9, 0, 1))
    col *= (0.92 + 0.12 * fb(240, 3))[..., None]

    h = (0.5 + 0.06 * rust + 0.10 * thick * (0.5 + 0.5 * mid) + 0.05 * grain * rust
         + 0.08 * flake - 0.10 * pits - 0.18 * holes + 0.03 * edge)
    rough = 0.42 + 0.48 * rust + 0.06 * grain * rust - 0.1 * flake_rim
    metal = np.clip(0.15 + 0.5 * smooth(0.5, 0.8, fine) * 0.6, 0, 1) * (1 - rust)   # 녹 아닌 곳만
    K.save("RustDark", col, h, rough, 14.0, metal)
    print("rust cover", round(float(rust.mean()), 2),
          "final mean rgb", np.round(col.reshape(-1, 3).mean(0) * BASE * 255).astype(int))


if __name__ == "__main__":
    rust_dark()
