# 진한 녹 MaterialVariant "Town_RustDark" 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/rustdark/RustDark_<채널>.png
#   python scripts/rust_dark_texture.py
#   올리기: python scripts/upload_images.py RustDark exports/textures/rustdark/RustDark_*.png
# 쓰는 곳: 마을 place 의 MaterialService:SetBaseMaterialOverride(CorrodedMetal, "Town_RustDark")
#   → 변형 없이 CorrodedMetal 만 쓴 파트·메시 전부 (동쪽 경사로 난간 기둥 등, 2026-12-18 사용자 "녹이 너무 연함").
# 색 맵은 파트 Color 와 곱해진다. 그 재질 파트 대부분이 진한 갈색 (≈ 74,57,47) 이라
#   목표 최종색 / 그 색 = 맵 색 으로 잡음 (맵만 보면 밝은 주황이지만 곱하면 진한 녹).
#   곱셈이라 최종색은 파트 Color 를 넘지 못함 (R≤74 G≤57 B≤47). 첫 판(평균 45,24,15)은 사용자 "검정 같음" → 위로 올림.
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import office_textures as K
from office_textures import smooth, blur, mix, rgb

K.N = 1024
K.OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "rustdark")
N = K.N
BASE = np.array([74, 57, 47]) / 255.0          # 대부분 파트의 Color


def target(c):
    """원하는 최종(곱한 뒤) 색 → 맵 색."""
    return np.clip(rgb(c) / BASE, 0, 1)


def drag_down(mask, px, steps, decay):
    out = mask.copy()
    for k in range(1, steps + 1):
        out = np.maximum(out, np.roll(mask, k * px, 0) * decay ** k)
    return out


def rust_dark():
    rng = np.random.default_rng(1218)
    nz = lambda s, a=(1.0, 1.0): K.noise(s, a, rng)
    fb = lambda s, o=5, a=(1.0, 1.0): K.fbm(s, o, a, rng)

    big = fb(160, 4)                 # 큰 얼룩 (녹 두께)
    mid = fb(48, 4)
    fine = fb(8, 3)
    cell = nz(22)                    # 비늘처럼 일어난 녹

    # 층: 검게 산화된 쇠 바탕 → 진한 고동 녹 → 붉은 녹 → 군데군데 주황 꽃 → 일어난 녹 비늘 그림자 / 패인 곳
    deep = smooth(0.18, 0.50, big * 0.7 + mid * 0.3)                  # 녹 덮인 정도
    red = smooth(0.52, 0.72, mid * 0.6 + fine * 0.4) * deep
    bloom = smooth(0.70, 0.80, nz(30) * 0.6 + fine * 0.4) * deep      # 밝은 주황 꽃 (작게)
    flake = smooth(0.62, 0.66, cell) * deep
    flake_sh = np.clip(np.roll(flake, 3, 0) - flake, 0, 1)            # 비늘 아래 그림자
    pits = smooth(0.80, 0.86, nz(3) * 0.7 + fine * 0.3) * deep

    c_iron = target((44, 33, 27))        # 검게 탄 쇠
    c_deep = target((68, 34, 18))        # 진한 고동 녹 (주 색)
    c_red = target((74, 33, 15))         # 붉은 녹
    c_bloom = target((74, 44, 20))       # 주황 녹 꽃
    c_pit = target((36, 20, 12))

    col = np.ones((N, N, 3)) * c_iron
    col = mix(col, c_deep, deep)
    col = mix(col, c_red, red * 0.85)
    col = mix(col, c_bloom, bloom * 0.7)
    col = mix(col, c_pit, np.clip(pits + flake_sh * 0.8, 0, 1))
    # 녹물 흘러내린 자국 (옅게, 아래로)
    run = drag_down(smooth(0.6, 0.8, red), 4, 24, 0.9) * (0.5 + 0.5 * nz(60, (4.0, 0.3)))
    col = mix(col, c_deep * 0.85, np.clip(run - red, 0, 1) * 0.35)
    # 큰 밝기 변화
    col *= (0.90 + 0.14 * fb(220, 3))[..., None]
    col *= (0.86 + 0.24 * nz(1.2))[..., None]          # 잔 알갱이 (가까이서 흐릿하지 않게)

    h = 0.5 + 0.10 * deep * mid + 0.06 * flake - 0.12 * pits + 0.03 * fine
    rough = 0.55 + 0.35 * deep + 0.06 * fine + 0.04 * flake
    metal = np.clip(0.55 * (1 - smooth(0.15, 0.45, deep)), 0, 1)    # 녹 없는 곳만 쇠
    K.save("RustDark", col, h, rough, 9.0, metal)
    # 곱한 결과 평균 (확인용)
    print("final mean rgb", np.round(col.reshape(-1, 3).mean(0) * BASE * 255).astype(int))


if __name__ == "__main__":
    rust_dark()
