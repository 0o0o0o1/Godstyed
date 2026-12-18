# 이어 붙이는(타일) 텍스처의 '반복 티' 없애기 공용 도구 (2026-12-18, 주차 빌딩에서 시작 — 새 건물도 이것을 씀).
# 규칙은 .claude/skills/blender-to-roblox/references/pbr_pipeline.md 5.6 절.
#   검사: python scripts/tile_tools.py exports/textures/<건물> [--sheet 그림.png] [--u core,wall] [--skip stall,sign]
#     점수 = 한 장 안의 큰 얼룩 세기(%). LIMIT 넘으면 '반복 티' → flatten() 하거나 얼룩을 낡음 조각(알파 아틀라스)으로 옮김.
#     --u = 높이가 정해진 벽(걸레받이·띠): 줄마다의 평균은 빼고 가로 반복만 잼.
import sys, os, glob
import numpy as np
from PIL import Image

LIMIT = 2.0   # 사용자가 반복 안 보인다고 한 병원 지붕 1.8 · 벽 1.6, 반복 티 난다고 한 주차 빌딩 4.7~8.1


def wblur(a, su, sv):
    """이음매를 감싸 도는 가우스 흐림 (픽셀 시그마 가로 su, 세로 sv)."""
    fu = np.fft.fftfreq(a.shape[1])[None, :]; fv = np.fft.fftfreq(a.shape[0])[:, None]
    g = np.exp(-2 * np.pi ** 2 * ((fu * su) ** 2 + (fv * sv) ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def flatten(col, frac=0.06, axis="uv", amount=1.0):
    """타일 폭의 frac 보다 큰 밝기·색 얼룩을 걷어냄 (잔결·줄눈은 그대로). axis 'u' = 줄(높이)마다 평균은 남김."""
    out = np.empty_like(col); n = col.shape[0]
    for c in range(3):
        a = col[..., c]
        lo = wblur(a, frac * a.shape[1], frac * n)
        ref = lo.mean(axis=1, keepdims=True) if axis == "u" else lo.mean()
        out[..., c] = a * (ref / np.maximum(lo, 1e-3)) ** amount
    return np.clip(out, 0, 1)


def score(col, axis="uv"):
    lum = col[..., :3] @ np.array([.3, .59, .11])
    lo = wblur(lum, lum.shape[1] / 20, lum.shape[0] / 20)
    if axis == "u":
        lo = lo - lo.mean(axis=1, keepdims=True)
    return 100 * lo.std() / lum.mean()


def main(av):
    opt = lambda k: av[av.index(k) + 1] if k in av else ""
    us, skip, sheet = opt("--u").split(","), [s for s in opt("--skip").split(",") if s], opt("--sheet")
    files, i = [], 0
    while i < len(av):
        if av[i].startswith("--"):
            i += 2; continue
        files += sorted(glob.glob(os.path.join(av[i], "*_Color.png"))) if os.path.isdir(av[i]) else [av[i]]; i += 1
    bad, shots = 0, []
    for f in files:
        k = os.path.basename(f).replace("_Color.png", "")
        if any(k.startswith(s) for s in skip):
            continue
        im = Image.open(f).convert("RGB")
        s = score(np.asarray(im, dtype=float) / 255, "u" if k in us else "uv"); hit = s > LIMIT; bad += hit
        print("%-10s %5.2f %s" % (k, s, "반복 티" if hit else "좋음")); shots.append(im.resize((110, 110), Image.LANCZOS))
    if sheet and shots:
        W = Image.new("RGB", (len(shots) * 340, 550))
        for i, t in enumerate(shots):
            for a in range(3):
                for b in range(5):
                    W.paste(t, (i * 340 + a * 110, b * 110))
        W.save(sheet)
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(1 if main(sys.argv[1:]) else 0)
