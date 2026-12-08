# 길모퉁이 카페 텍스처 (명령줄 python: python scripts/cafe_textures.py [sign blade soot menu])
# → exports/textures/cafe/*.png (MeshPart TextureID 로 씀).
# sign : 간판판 앞면 1024×64 (간판판 24×1.5 → 가로 늘임 약 1.0).
#        짙은 밤색 판 + 크림 컵 그림 + "COFFEE" (한글 없음 — 약국 때 사용자 지시와 같게), 그을음·녹물.
# blade: 모서리 돌출 원형 간판 512×512 — 크림 판 + 밤색 컵, 가장자리 그을음 (알파 없음, 원 밖은 판 테두리 색).
# soot : 그을음 아틀라스 1024 RGBA = 2×2 칸. 칸마다 아래 좁고 위로 퍼지는 연기 자국 (검정, 알파 = 진하기).
#        칸 0·1 = 창 위로 솟는 자국 (아래 가장자리 진함), 칸 2 = 둥근 얼룩 (천장·벽 가운데용), 칸 3 = 가로로 긴 띠 (천장 둘레용).
# menu : 바 뒤 메뉴 칠판 512×256 — 검은 칠판 + 분필 글씨 줄 (영어·숫자만), 반쯤 그을림.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "cafe")
FONT_B = r"C:\Windows\Fonts\georgiab.ttf"
FONT = r"C:\Windows\Fonts\georgia.ttf"
FONT_C = r"C:\Windows\Fonts\segoepr.ttf"


def _font(path, size, fallback=r"C:\Windows\Fonts\arialbd.ttf"):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(fallback, size)


def nz(shape, scale, rng):
    h, w = shape
    a = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None, :]
    r = np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-((fx ** 2 + fy ** 2) * scale ** 2) * 4.0)))
    r -= r.min(); return r / max(r.max(), 1e-9)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def weather(img, rng, streak=0.35, dirt=0.3, fade=0.25, soot=0.0, soot_side=1.0):
    a = np.asarray(img).astype(float) / 255.0
    h, w = a.shape[:2]
    lo = nz((h, w), max(h, w) / 6, rng)
    col = a[..., :3]
    col = col * (1 - fade) + (col * 0.6 + 0.4 * np.array([0.78, 0.76, 0.7])) * fade * sm(0.3, 0.8, lo)[..., None] + col * fade * (1 - sm(0.3, 0.8, lo))[..., None]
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
    if soot > 0:
        # 그을음: soot_side 쪽(1 = 오른쪽, 0 = 고르게)이 진하고 아래에서 위로 번짐
        xx = np.linspace(0, 1, w)[None, :]; yy = np.linspace(0, 1, h)[:, None]
        side = xx if soot_side > 0 else np.ones_like(xx)
        s = sm(0.35, 0.95, side * 0.8 + nz((h, w), max(h, w) / 10, rng) * 0.6) * (0.6 + 0.4 * (1 - yy))
        col = col * (1 - soot * s[..., None]) + np.array([0.05, 0.045, 0.04]) * soot * s[..., None]
    col *= (0.92 + 0.1 * nz((h, w), 3, rng))[..., None]
    return Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8))


def cup(d, cx, cy, s, fill, steam=True):
    """컵 그림 (가운데 cx, cy, 크기 s)."""
    w, h = s * 0.9, s * 0.75
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w * 0.38, cy + h / 2), (cx - w * 0.38, cy + h / 2)], fill=fill)
    d.ellipse([cx + w * 0.3, cy - h * 0.3, cx + w * 0.75, cy + h * 0.15], outline=fill, width=max(3, int(s * 0.09)))
    d.ellipse([cx - w * 0.7, cy + h * 0.42, cx + w * 0.7, cy + h * 0.62], fill=fill)
    if steam:
        for k in (-1, 0, 1):
            x = cx + k * w * 0.25
            pts = [(x + np.sin(t * 6.0 + k) * s * 0.06, cy - h / 2 - s * 0.08 - t * s * 0.42) for t in np.linspace(0, 1, 12)]
            d.line(pts, fill=fill, width=max(2, int(s * 0.06)))


def sign():
    rng = np.random.default_rng(41)
    W, H = 1024, 64
    im = Image.new("RGB", (W, H), (78, 46, 32))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, 3], fill=(52, 30, 20)); d.rectangle([0, H - 4, W - 1, H - 1], fill=(52, 30, 20))
    d.rectangle([6, 7, W - 7, H - 8], outline=(196, 170, 120), width=2)
    cup(d, 70, 34, 40, (226, 204, 160))
    f = _font(FONT_B, 42)
    word = "COFFEE"
    ws = [d.textbbox((0, 0), ch, font=f)[2] for ch in word]
    x0, x1 = 140, W - 50
    gap = (x1 - x0 - sum(ws)) / (len(word) - 1)
    x = x0
    for ch, w in zip(word, ws):
        bb = d.textbbox((0, 0), ch, font=f)
        d.text((x, (H - (bb[3] - bb[1])) // 2 - bb[1]), ch, font=f, fill=(232, 212, 168))
        x += w + gap
    im = weather(im, rng, streak=0.4, dirt=0.35, soot=0.75, soot_side=1.0)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, "sign.png")); print("sign")


def blade():
    rng = np.random.default_rng(42)
    n = 512
    im = Image.new("RGB", (n, n), (70, 42, 30))
    d = ImageDraw.Draw(im)
    d.ellipse([18, 18, n - 19, n - 19], fill=(228, 212, 176))
    d.ellipse([40, 40, n - 41, n - 41], outline=(78, 46, 32), width=10)
    cup(d, n // 2, n // 2 + 20, 250, (78, 46, 32))
    im = weather(im, rng, streak=0.5, dirt=0.4, soot=0.55, soot_side=0.0)
    im.save(os.path.join(OUT, "blade.png")); print("blade")


def soot():
    rng = np.random.default_rng(43)
    n = 1024; c = n // 2
    A = np.zeros((n, n))
    yy, xx = np.mgrid[0:c, 0:c].astype(float) / c        # 칸 안 (0..1), yy 0 = 위
    for cell in range(4):
        r0, c0 = (cell // 2) * c, (cell % 2) * c
        n1 = nz((c, c), c / 7, rng); n2 = nz((c, c), c / 12, rng)
        if cell < 2:
            # 창 위로 솟는 연기: 아래(yy=1) 가운데 좁고 진함 → 위로 퍼지며 옅어짐
            t = 1 - yy                                     # 0 = 아래 가장자리
            half = 0.16 + 0.34 * t ** 0.8 + 0.06 * (n1 - 0.5)
            off = 0.06 * np.sin(t * 5 + cell) * t
            prof = 1 - sm(half * 0.15, half * 1.1, np.abs(xx - 0.5 - off))   # 가장자리 넓게 번짐 (Studio 에서 딱딱해 보여 2026-12-09 고침)
            fade = (1 - sm(0.15, 0.95, t)) * 0.9 + 0.1
            a = prof * fade * (0.8 + 0.35 * (n2 - 0.5))
            a *= sm(0.0, 0.04, yy) * sm(0.0, 0.03, 1 - yy) * sm(0.0, 0.04, 1 - np.abs(xx - 0.5) * 2)
        elif cell == 2:
            r = np.hypot(xx - 0.5, yy - 0.5) * 2 + 0.35 * (n1 - 0.5)
            a = (1 - sm(0.1, 0.95, r)) * (0.85 + 0.3 * (n2 - 0.5))
        else:
            # 가로 띠: 위 가장자리 진함 (천장 둘레 / 문 위)
            a = (1 - sm(0.1, 0.85, yy + 0.25 * (n1 - 0.5))) * sm(0.0, 0.05, yy) * sm(0.0, 0.12, xx) * sm(0.0, 0.12, 1 - xx) * (0.85 + 0.3 * (n2 - 0.5))
        a = np.clip(a, 0, 1) ** 1.3 * 0.7                         # 진하기 최대 0.7
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(float) / 255
        A[r0:r0 + c, c0:c0 + c] = a
    col = np.zeros((n, n, 3)); col[...] = (0.06, 0.05, 0.045)
    col += 0.05 * nz((n, n), 6, rng)[..., None]
    rgba = np.dstack([col, A])
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "soot.png")); print("soot")


def menu():
    rng = np.random.default_rng(44)
    W, H = 512, 256
    im = Image.new("RGB", (W, H), (34, 38, 36))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(96, 70, 48), width=12)
    fh = _font(FONT_C, 30, FONT_B); fs = _font(FONT_C, 18, FONT)
    d.text((W // 2 - 50, 18), "MENU", font=fh, fill=(226, 224, 214))
    items = ["Espresso", "Americano", "Latte", "Cappuccino", "Mocha", "Tea", "Iced Coffee", "Cake"]
    for i, it in enumerate(items):
        col_ = i // 4; row = i % 4
        x = 34 + col_ * 236; y = 72 + row * 40
        d.text((x, y), it, font=fs, fill=(214, 212, 200))
        d.text((x + 170, y), "%d.%d" % (rng.integers(2, 6), rng.integers(0, 10)), font=fs, fill=(214, 212, 200))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im = weather(im, rng, streak=0.1, dirt=0.3, fade=0.1, soot=0.6, soot_side=1.0)
    im.save(os.path.join(OUT, "menu.png")); print("menu")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for nm in sys.argv[1:] or ["sign", "blade", "soot", "menu"]:
        globals()[nm]()
