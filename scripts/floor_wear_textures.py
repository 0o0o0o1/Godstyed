# Town2 바닥 낡음 조각 (바닥 통일 4단계, 2026-12-22) — 새 그림은 타르로 메운 금 아틀라스 하나 (tarc).
#   기름·웅덩이·타이어·흙먼지·밑 흙때·부스러기는 주차 빌딩 wearf·wearg 를 그대로 씀 (texture_ids.json "Parking").
#   python scripts/floor_wear_textures.py   → exports/textures/floorwear/tarc_{Color,Normal,Roughness}.png
#   올리기: python scripts/upload_images.py FloorWear exports/textures/floorwear/tarc_*.png
# 사용자 결정: 가는 실금은 넣지 않음 (AI 티) → 검은 타르로 메운 굵고 무른 이음 자국만.
# 칸 (4 × 4, 칸마다 256 px, 이미지 가로 = 조각 길이 방향 u):
#   0~7 긴 한 줄 (구불, 폭 변함) · 8~11 갈라진 줄 (가지 1~2) · 12 잘라 메운 네모 땜질 · 13 옅은 먼지 (밝음)
#   14~15 연석 밑 모래·먼지 띠 (밝음, 이미지 아래 = 진함 = 연석 쪽; 주차 wearg 흙때는 아스팔트와 색이 같아 안 보여서 새로, 2026-12-22)
import sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import office_textures as K
import parking_textures as PKT
from office_textures import smooth, blur, mix, rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "floorwear")
N = 1024; C = N // 4


def _stroke(d, rng, x0, y0, x1, y1, w0, w1, wig):
    """구불구불한 굵은 선 (폭 w0 → w1, 중간에 굵어졌다 가늘어짐)."""
    n = 28; pts = []
    ang = np.arctan2(y1 - y0, x1 - x0); nx, ny = -np.sin(ang), np.cos(ang)
    ph = rng.uniform(0, 6.3, 3)
    for i in range(n + 1):
        t = i / n
        off = wig * (0.6 * np.sin(2.1 * np.pi * t + ph[0]) + 0.3 * np.sin(5.3 * np.pi * t + ph[1]) + 0.15 * np.sin(11 * np.pi * t + ph[2]))
        pts.append((x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off))
    for i in range(n):
        t = i / n
        w = (w0 + (w1 - w0) * t) * (0.75 + 0.5 * rng.random())
        d.line([pts[i], pts[i + 1]], fill=255, width=max(2, int(w)))
        d.ellipse([pts[i][0] - w / 2, pts[i][1] - w / 2, pts[i][0] + w / 2, pts[i][1] + w / 2], fill=255)
    return pts


def tarc():
    K.N = N; PKT.setN(N); rng = np.random.default_rng(461)
    core = Image.new("L", (N, N), 0); dc = ImageDraw.Draw(core)
    smear = Image.new("L", (N, N), 0); ds = ImageDraw.Draw(smear)
    patch = Image.new("L", (N, N), 0); dp = ImageDraw.Draw(patch)
    pale = Image.new("L", (N, N), 0); dd = ImageDraw.Draw(pale)
    for k in range(16):
        ox, oy = (k % 4) * C, (k // 4) * C; m = 18
        if k < 12:
            y0 = oy + C / 2 + rng.uniform(-25, 25); y1 = oy + C / 2 + rng.uniform(-25, 25)
            w = rng.uniform(13, 24)
            pts = _stroke(dc, rng, ox + m, y0, ox + C - m, y1, w * rng.uniform(.5, .9), w * rng.uniform(.6, 1.1), rng.uniform(8, 22))
            _stroke(ds, rng, ox + m + 6, y0, ox + C - m - 6, y1, w * 2.6, w * 2.4, rng.uniform(6, 14))
            if k >= 8:
                for _ in range(1 + (k % 2)):
                    p = pts[rng.integers(6, 22)]; ex = p[0] + rng.uniform(-60, 60); ey = oy + (m if rng.random() < .5 else C - m)
                    _stroke(dc, rng, p[0], p[1], ex, ey, w * .75, w * .5, rng.uniform(5, 12))
        elif k == 12:
            a, b = rng.uniform(40, 70), rng.uniform(35, 60); cx, cy = ox + C / 2, oy + C / 2
            th = rng.uniform(-.06, .06); q = [(-a, -b), (a, -b), (a, b), (-a, b)]
            poly = [(cx + x * np.cos(th) - y * np.sin(th) + rng.uniform(-3, 3), cy + x * np.sin(th) + y * np.cos(th) + rng.uniform(-3, 3)) for x, y in q]
            dp.polygon(poly, fill=255)
            for i in range(4):
                p0, p1 = poly[i], poly[(i + 1) % 4]
                _stroke(dc, rng, p0[0], p0[1], p1[0], p1[1], 7, 9, 1.5)
            ds.polygon([(x + (x - cx) * .15, y + (y - cy) * .15) for x, y in poly], fill=150)
        elif k == 13:
            for _ in range(12):
                cx, cy = ox + C / 2 + rng.uniform(-50, 50), oy + C / 2 + rng.uniform(-45, 45); r = rng.uniform(28, 62)
                dd.ellipse([cx - r, cy - r * .75, cx + r, cy + r * .75], fill=255)
    f = lambda im, r: blur(np.asarray(im, np.float64) / 255.0, r)
    n = K.fbm(14, 4, rng=rng); n = (n - n.mean()) / n.std(); fine = K.fbm(4, 3, rng=rng); fine = (fine - fine.mean()) / fine.std()
    tc = smooth(0.35, 0.65, f(core, 2) + 0.08 * fine)                       # 타르 (울퉁불퉁한 가장자리)
    sm = smooth(0.1, 0.8, f(smear, 6) + 0.12 * n) * smooth(-0.6, 0.6, n)    # 번진 실링·때 (얼룩덜룩)
    pa = smooth(0.4, 0.6, f(patch, 1.5))                                     # 땜질 판
    q = np.arange(N); k = (q[:, None] // C) * 4 + (q[None, :] // C)
    p = (q + 0.5) % C / C * 2 - 1
    edge = smooth(0.98, 0.86, np.maximum(np.abs(p)[None, :], np.abs(p)[:, None]))
    wear = 0.75 + 0.25 * smooth(-1.2, 1.0, n)                                # 닳아서 군데군데 옅음
    v = (q + 0.5) % C / C                                                    # 칸 안 세로 0 = 위, 1 = 아래
    big = K.fbm(40, 5, rng=rng); big = (big - big.mean()) / big.std()
    grain = K.noise(1.2, rng=rng); grain = (grain - grain.mean()) / grain.std()
    sand = smooth(0.25, 0.9, v[:, None] + 0.16 * big + 0.05 * fine) ** 1.1 * smooth(0.97, 0.6, np.abs(p)[None, :] + 0.08 * big)
    sand = sand * (0.85 + 0.12 * grain) * (k >= 14)
    pl = smooth(0.1, 0.7, f(pale, 10) + 0.15 * n) * smooth(-1.6, 0.6, n + 0.3 * fine) * (k == 13)
    a = np.maximum.reduce([0.92 * tc * wear, 0.32 * sm, 0.72 * pa * (0.8 + 0.15 * fine), 0.97 * sand, 0.8 * pl]) * edge
    J = lambda c: np.ones((N, N, 3)) * rgb(c)
    col = mix(J((46, 44, 41)), J((32, 27, 21)), tc[..., None])               # 번진 곳은 조금 밝게, 타르는 갈색빛 검정 (22,21,20 은 하늘 반사로 푸르게 보여 2026-12-22 바꿈)
    col = mix(col, J((52, 50, 46)) * (0.9 + 0.15 * fine[..., None].clip(-1, 1)), (pa * (1 - tc))[..., None])
    lite = np.maximum(sand, pl)[..., None]                                    # 모래·먼지 = 밝은 흙빛 (아스팔트 위에서 보임)
    col = np.where(lite > 1e-3, J((178, 165, 136)) * (0.9 + 0.1 * grain[..., None].clip(-1.5, 1.5)), col)
    col *= (0.92 + 0.1 * K.noise(3, rng=rng))[..., None]
    h = 0.5 + 0.18 * tc * wear + 0.04 * pa
    rough = 0.86 - 0.08 * tc - 0.06 * pa                                      # 타르 ≈ 0.78 (0.4·0.64 는 하늘을 비춰 푸르게 보임, 2026-12-22)
    os.makedirs(OUT, exist_ok=True)
    u8 = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(u8(np.dstack([col, a])), "RGBA").save(os.path.join(OUT, "tarc_Color.png"))
    Image.fromarray(u8(K.normal_from_height(h, 3.0))).save(os.path.join(OUT, "tarc_Normal.png"))
    Image.fromarray(u8(rough)).save(os.path.join(OUT, "tarc_Roughness.png"))
    # 미리보기: 아스팔트 색 바탕에 얹은 모습
    bg = J((74, 70, 64)); prev = mix(bg, col, a[..., None])
    Image.fromarray(u8(prev)).resize((512, 512)).save(os.path.join(OUT, "tarc_preview.png"))
    print("saved tarc", float(a.mean()))


if __name__ == "__main__":
    tarc()
