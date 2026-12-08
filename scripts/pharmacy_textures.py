# 병원 앞 약국 텍스처 (명령줄 python: python scripts/pharmacy_textures.py [sign blade products])
# → exports/textures/pharmacy/*.png (색만, MeshPart TextureID 로 씀 — 의료 천막 십자에서 SurfaceAppearance 가 안 보였음).
# sign: 간판 띠 앞면 1024×128 (26×3 스터드 → 가로 늘임 약 1.0). 짙은 초록 판 + 흰 "약국" + 흰 원 안 초록 십자 + "PHARMACY", 녹물·바램.
# blade: 모서리 돌출 간판 512×512 — 흰 판 + 초록 십자, 때·금.
# products: 약 상자 아틀라스 1024 = 8×8 칸. 칸마다 다른 상자 앞면(색 띠·알약 그림·글씨 줄 — 실제 상표 없음).
#   마지막 줄(행 7)은 단색 칸 8개 = 상자 옆·위·뒷면용 (UV 를 칸 가운데 한 점에 모음).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "pharmacy")
FONT_B = r"C:\Windows\Fonts\malgunbd.ttf"
FONT = r"C:\Windows\Fonts\malgun.ttf"


def nz(shape, scale, rng):
    h, w = shape
    a = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None, :]
    r = np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-((fx ** 2 + fy ** 2) * scale ** 2) * 4.0)))
    r -= r.min(); return r / max(r.max(), 1e-9)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def weather(img, rng, streak=0.35, dirt=0.3, fade=0.25):
    a = np.asarray(img).astype(float) / 255.0
    h, w = a.shape[:2]
    lo = nz((h, w), max(h, w) / 6, rng)
    col = a[..., :3]
    col = col * (1 - fade) + (col * 0.6 + 0.4 * np.array([0.78, 0.76, 0.7])) * fade * sm(0.3, 0.8, lo)[..., None] + col * fade * (1 - sm(0.3, 0.8, lo))[..., None]
    # 녹물 줄: 위에서 아래로
    xs = rng.integers(0, w, size=max(6, w // 60))
    st = np.zeros((h, w))
    for x0 in xs:
        L = rng.uniform(0.3, 1.0) * h; wd = rng.integers(2, 6)
        y = np.arange(h)[:, None]
        st[:, max(0, x0 - wd):x0 + wd] = np.maximum(st[:, max(0, x0 - wd):x0 + wd], np.clip(1 - y / L, 0, 1) * rng.uniform(0.4, 1.0))
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255
    col = col * (1 - streak * st[..., None]) + np.array([0.36, 0.22, 0.12]) * streak * st[..., None]
    d = sm(0.55, 0.85, nz((h, w), max(h, w) / 14, rng)) * sm(0.4, 0.7, nz((h, w), max(h, w) / 3, rng))
    col = col * (1 - dirt * d[..., None]) + np.array([0.25, 0.22, 0.17]) * dirt * d[..., None]
    col *= (0.92 + 0.1 * nz((h, w), 3, rng))[..., None]
    return Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8))


def sign():
    rng = np.random.default_rng(31)
    W, H = 1024, 128
    im = Image.new("RGB", (W, H), (34, 92, 58))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, 6], fill=(24, 64, 40)); d.rectangle([0, H - 7, W - 1, H - 1], fill=(24, 64, 40))
    # 흰 원 + 초록 십자 (왼쪽)
    cx, cy, r = 96, 64, 46
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 236, 228))
    a, b = 13, 33
    d.rectangle([cx - a, cy - b, cx + a, cy + b], fill=(40, 150, 80)); d.rectangle([cx - b, cy - a, cx + b, cy + a], fill=(40, 150, 80))
    f = ImageFont.truetype(FONT_B, 96)
    # 한글은 가로로 넓게 (간판 글씨처럼 장평 140%) → 따로 그려 늘림
    t = Image.new("L", (360, 128), 0); ImageDraw.Draw(t).text((0, -14), "약 국", font=f, fill=255)
    bb = t.getbbox(); t = t.crop(bb).resize((int((bb[2] - bb[0]) * 1.45), bb[3] - bb[1]))
    im.paste((240, 240, 232), (210, (H - t.size[1]) // 2), t)
    f2 = ImageFont.truetype(FONT_B, 40)
    d.text((660, 22), "PHARMACY", font=f2, fill=(220, 226, 214))
    f3 = ImageFont.truetype(FONT, 22)
    d.text((662, 74), "처방조제 · 일반의약품", font=f3, fill=(200, 210, 196))
    # 떨어진 글자 자국: '국' 일부 칠 벗겨짐
    im = weather(im, rng, streak=0.45, dirt=0.35)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, "sign.png")); print("sign")


def blade():
    rng = np.random.default_rng(32)
    n = 512
    im = Image.new("RGB", (n, n), (226, 226, 218))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, n - 1, n - 1], outline=(40, 120, 70), width=22)
    c = n // 2; a, b = 62, 170
    d.rectangle([c - a, c - b, c + a, c + b], fill=(36, 150, 78)); d.rectangle([c - b, c - a, c + b, c + a], fill=(36, 150, 78))
    im = weather(im, rng, streak=0.5, dirt=0.4)
    # 금 (깨진 아크릴판)
    d = ImageDraw.Draw(im)
    for _ in range(3):
        x, y = rng.integers(60, n - 60, 2); pts = [(int(x), int(y))]
        for _ in range(8):
            x += rng.integers(-40, 41); y += rng.integers(-40, 41); pts.append((int(x), int(y)))
        d.line(pts, fill=(70, 70, 66), width=2)
    im.save(os.path.join(OUT, "blade.png")); print("blade")


def products():
    rng = np.random.default_rng(33)
    n, C = 1024, 8
    cs = n // C
    im = Image.new("RGB", (n, n), (200, 200, 200))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 18); fs = ImageFont.truetype(FONT, 12)
    pal = [(214, 52, 48), (40, 96, 180), (44, 150, 90), (236, 170, 40), (120, 70, 160), (30, 160, 170), (230, 110, 40), (60, 60, 70)]
    names = ["감기약", "해열제", "소화제", "진통제", "파스", "연고", "비타민", "밴드", "소독약", "위장약", "기침약", "멀미약", "영양제", "안약", "붕대", "두통약"]
    for r in range(C - 1):
        for c in range(C):
            x0, y0 = c * cs, r * cs
            base = (244, 242, 236) if rng.random() < 0.6 else tuple(int(v) for v in rng.choice(pal))
            acc = tuple(int(v) for v in pal[rng.integers(0, len(pal))])
            d.rectangle([x0, y0, x0 + cs - 1, y0 + cs - 1], fill=base)
            light = sum(base) > 500
            kind = rng.integers(0, 4)
            if kind == 0:     # 위아래 색 띠
                d.rectangle([x0, y0 + cs * 0.62, x0 + cs - 1, y0 + cs - 1], fill=acc)
            elif kind == 1:   # 비스듬한 띠
                d.polygon([(x0, y0 + cs * 0.75), (x0 + cs, y0 + cs * 0.45), (x0 + cs, y0 + cs * 0.6), (x0, y0 + cs * 0.9)], fill=acc)
            elif kind == 2:   # 왼쪽 세로 띠
                d.rectangle([x0, y0, x0 + cs * 0.22, y0 + cs - 1], fill=acc)
            else:             # 알약 그림
                for k in range(rng.integers(2, 5)):
                    px, py = x0 + rng.uniform(0.25, 0.75) * cs, y0 + rng.uniform(0.55, 0.85) * cs
                    d.rounded_rectangle([px - 14, py - 6, px + 14, py + 6], radius=6, fill=acc, outline=(40, 40, 40))
            tc = (40, 40, 44) if light else (248, 248, 244)
            d.text((x0 + 12 + (24 if kind == 2 else 0), y0 + 16), names[rng.integers(0, len(names))], font=f, fill=tc)
            for k in range(rng.integers(1, 4)):
                yy = y0 + 46 + k * 14
                d.rectangle([x0 + 12 + (24 if kind == 2 else 0), yy, x0 + 12 + (24 if kind == 2 else 0) + rng.integers(30, 90), yy + 5], fill=tc)
            if rng.random() < 0.5:
                d.text((x0 + cs - 44, y0 + cs - 22), "%dT" % rng.choice([10, 20, 30, 60]), font=fs, fill=tc)
    # 마지막 줄: 단색 (옆면)
    for c in range(C):
        col = (236, 234, 228) if c < 3 else pal[c - 3]
        d.rectangle([c * cs, (C - 1) * cs, c * cs + cs - 1, n - 1], fill=col)
    im = weather(im, rng, streak=0.0, dirt=0.18, fade=0.15)
    im.save(os.path.join(OUT, "products.png")); print("products")


if __name__ == "__main__":
    for nm in sys.argv[1:] or ["sign", "blade", "products"]:
        globals()[nm]()
