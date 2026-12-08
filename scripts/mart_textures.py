# 대형 마트 텍스처 (명령줄 python: python scripts/mart_textures.py [sign aisle prod])
# → exports/textures/mart/*.png (MeshPart TextureID 용). **한글 없음** (2026-12-09 사용자 지시: 간판·상자에 한글 빼기), 실제 상표 없음.
# sign: 지붕 위 간판 2048×128 (96×5 스터드). 바랜 붉은 판 + 크림 "SUPERMARKET" + 왼쪽 카트 그림, 녹물·바램.
# aisle: 통로 번호판 아틀라스 1024×512 = 4×2 칸 (칸 256×256, 판 3.5×3.5). 파란 판 + 큰 숫자 + 영어 품목.
# prod: 식료품 상자 아틀라스 1024 = 8×8 (행 0..6 = 상자 앞면, 행 7 = 옆·위면 단색) — pharmacy_build.prod() 와 같은 배치.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pharmacy_textures import weather, FONT_B, FONT  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "mart")


def spaced(d, word, f, x0, x1, H, fill):
    ws = [d.textbbox((0, 0), ch, font=f)[2] - d.textbbox((0, 0), ch, font=f)[0] for ch in word]
    gap = min(44.0, (x1 - x0 - sum(ws)) / max(1, len(word) - 1))
    x = x0 + (x1 - x0 - sum(ws) - gap * (len(word) - 1)) / 2
    for ch, w in zip(word, ws):
        bb = d.textbbox((0, 0), ch, font=f)
        d.text((x - bb[0], (H - (bb[3] - bb[1])) // 2 - bb[1]), ch, font=f, fill=fill)
        x += w + gap


def sign():
    rng = np.random.default_rng(41)
    W, H = 2048, 128
    im = Image.new("RGB", (W, H), (150, 52, 38))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, 7], fill=(110, 36, 28)); d.rectangle([0, H - 8, W - 1, H - 1], fill=(110, 36, 28))
    # 카트 그림 (왼쪽)
    c = (236, 226, 200)
    d.line([(40, 30), (62, 30), (80, 86), (150, 86)], fill=c, width=8)
    d.polygon([(66, 42), (164, 42), (152, 78), (78, 78)], outline=c, width=7)
    for x in (92, 140):
        d.ellipse([x - 9, 92, x + 9, 110], fill=c)
    f = ImageFont.truetype(FONT_B, 104)
    spaced(d, "SUPERMARKET", f, 220, W - 60, H, (238, 228, 204))
    im = weather(im, rng, streak=0.5, dirt=0.35, fade=0.3)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, "sign.png")); print("sign")


def pylon():
    """주차장 기둥 간판 1024×512 (판 16×8). 위 2/3 바랜 붉은 판 + 카트 + "SUPER"/"MARKET", 아래 크림 띠 "PARKING · OPEN 24H"."""
    rng = np.random.default_rng(44)
    W, H = 1024, 512
    im = Image.new("RGB", (W, H), (150, 52, 38))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(110, 36, 28), width=14)
    c = (238, 228, 204)
    d.line([(60, 46), (96, 46), (122, 140), (236, 140)], fill=c, width=12)
    d.polygon([(102, 64), (258, 64), (240, 124), (116, 124)], outline=c, width=10)
    for x in (140, 220):
        d.ellipse([x - 14, 150, x + 14, 178], fill=c)
    f = ImageFont.truetype(FONT_B, 150)
    spaced(d, "SUPER", f, 300, W - 50, 200, c)
    im2 = Image.new("RGB", (W, 180), (150, 52, 38)); d2 = ImageDraw.Draw(im2)
    spaced(d2, "MARKET", ImageFont.truetype(FONT_B, 140), 90, W - 90, 180, c)
    im.paste(im2.crop((14, 0, W - 14, 180)), (14, 190))
    d.rectangle([14, 384, W - 15, H - 15], fill=(226, 218, 196))
    spaced(d, "PARKING   OPEN 24H", ImageFont.truetype(FONT_B, 72), 60, W - 60, 2 * 384 + 112, (60, 40, 34))
    im = weather(im, rng, streak=0.55, dirt=0.4, fade=0.3)
    im.save(os.path.join(OUT, "pylon.png")); print("pylon")


AISLES = ["BAKERY", "SNACKS", "DRINKS", "CANNED", "PASTA", "CEREAL", "HOUSEHOLD", "FROZEN"]


def aisle():
    rng = np.random.default_rng(42)
    W, H, cs = 1024, 512, 256
    im = Image.new("RGB", (W, H), (40, 78, 130))
    d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(FONT_B, 150)
    for i, word in enumerate(AISLES):
        x0, y0 = (i % 4) * cs, (i // 4) * cs
        d.rectangle([x0, y0, x0 + cs - 1, y0 + cs - 1], fill=(40, 78, 130))
        d.rectangle([x0 + 6, y0 + 6, x0 + cs - 7, y0 + cs - 7], outline=(230, 232, 226), width=6)
        num = str(i + 1)
        bb = d.textbbox((0, 0), num, font=fn)
        d.text((x0 + (cs - (bb[2] - bb[0])) // 2 - bb[0], y0 + 18 - bb[1]), num, font=fn, fill=(240, 240, 234))
        size = 40 if len(word) <= 7 else 30
        fw = ImageFont.truetype(FONT_B, size)
        bb = d.textbbox((0, 0), word, font=fw)
        d.rectangle([x0 + 18, y0 + 180, x0 + cs - 19, y0 + 236], fill=(232, 196, 60))
        d.text((x0 + (cs - (bb[2] - bb[0])) // 2 - bb[0], y0 + 208 - (bb[3] - bb[1]) // 2 - bb[1]), word, font=fw, fill=(30, 34, 40))
    im = weather(im, rng, streak=0.3, dirt=0.3, fade=0.2)
    im.save(os.path.join(OUT, "aisle.png")); print("aisle")


def prod():
    rng = np.random.default_rng(43)
    n, C = 1024, 8
    cs = n // C
    im = Image.new("RGB", (n, n), (200, 200, 200))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 19); fs = ImageFont.truetype(FONT, 12)
    pal = [(200, 50, 40), (40, 96, 170), (44, 140, 80), (232, 168, 40), (140, 70, 40), (30, 150, 160), (226, 110, 40), (70, 60, 90)]
    names = ["RICE", "SOUP", "BEANS", "PASTA", "CEREAL", "CHIPS", "COOKIE", "TEA", "COFFEE", "SUGAR", "FLOUR", "SALT", "JAM", "OIL", "SODA", "NOODLE"]
    for r in range(C - 1):
        for c in range(C):
            x0, y0 = c * cs, r * cs
            base = tuple(int(v) for v in pal[rng.integers(0, len(pal))]) if rng.random() < 0.65 else (240, 236, 222)
            acc = tuple(int(v) for v in pal[rng.integers(0, len(pal))])
            d.rectangle([x0, y0, x0 + cs - 1, y0 + cs - 1], fill=base)
            light = sum(base) > 500
            tc = (40, 36, 34) if light else (250, 246, 236)
            kind = rng.integers(0, 4)
            if kind == 0:     # 그릇 그림 (반원 + 김)
                cx, cy = x0 + cs // 2, y0 + int(cs * 0.72)
                d.pieslice([cx - 34, cy - 30, cx + 34, cy + 30], 0, 180, fill=acc, outline=tc, width=2)
                for k in (-14, 0, 14):
                    d.arc([cx + k - 6, cy - 34, cx + k + 6, cy - 10], 200, 340, fill=tc, width=2)
            elif kind == 1:   # 큰 원 (과일·캔 그림)
                cx, cy = x0 + cs // 2, y0 + int(cs * 0.68)
                d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=acc, outline=tc, width=2)
                d.ellipse([cx + 6, cy - 34, cx + 16, cy - 22], fill=(60, 130, 60))
            elif kind == 2:   # 아래 넓은 띠 + 물결
                d.rectangle([x0, y0 + int(cs * 0.6), x0 + cs - 1, y0 + cs - 1], fill=acc)
                d.line([(x0 + 8 + k * 16, y0 + int(cs * 0.6) + (6 if k % 2 else 0)) for k in range(8)], fill=tc, width=3)
            else:             # 별 딱지 + 비스듬 띠
                d.polygon([(x0, y0 + cs * 0.78), (x0 + cs, y0 + cs * 0.5), (x0 + cs, y0 + cs * 0.64), (x0, y0 + cs * 0.92)], fill=acc)
                d.regular_polygon((x0 + cs - 30, y0 + 70, 18), 8, fill=(240, 210, 60))
            d.text((x0 + 12, y0 + 14), names[rng.integers(0, len(names))], font=f, fill=tc)
            for k in range(rng.integers(1, 3)):
                d.rectangle([x0 + 12, y0 + 44 + k * 12, x0 + 12 + int(rng.integers(30, 80)), y0 + 48 + k * 12], fill=tc)
            if rng.random() < 0.5:
                d.text((x0 + cs - 46, y0 + cs - 20), "%dg" % rng.choice([100, 250, 500, 900]), font=fs, fill=tc)
    for c in range(C):
        col = (236, 232, 220) if c < 3 else pal[c - 3]
        d.rectangle([c * cs, (C - 1) * cs, c * cs + cs - 1, n - 1], fill=col)
    im = weather(im, rng, streak=0.0, dirt=0.2, fade=0.15)
    im.save(os.path.join(OUT, "prod.png")); print("prod")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for nm in sys.argv[1:] or ["sign", "aisle", "prod"]:
        globals()[nm]()
