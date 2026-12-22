# 군 대피소 전단·표지판 그림 한 장 (1024) → exports/textures/shelter/poster_Color.png  (shelter_kit_build.py 의 Poster 재질)
# 칸: 위 두 줄 256×256 여덟 = 실종자 전단, 셋째 줄 넷 = 안내문, 넷째 줄 위 1024×160 = 정문 간판, 아래 1024×96 을 셋으로 = 작은 표지.
import random, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT = r"D:\god\exports\textures\shelter"; os.makedirs(OUT, exist_ok=True)
W = r"C:\Windows\Fonts" + "\\"
F = lambda n, s: ImageFont.truetype(W + n, s)
rng = random.Random(33); S = Image.new("RGB", (1024, 1024), (150, 140, 118))
INK = (38, 34, 32)


def paper(w, h, base):
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(5):                                                     # 물 얼룩
        x, y, r = rng.randrange(w), rng.randrange(h), rng.randrange(20, 90); c = (rng.randrange(90, 130), rng.randrange(70, 95), rng.randrange(35, 60))
        for k in range(6): d.ellipse([x - r + k * 3, y - r * .7 + k * 2, x + r - k * 3, y + r * .7 - k * 2], outline=(*c, 26 if k else 70))
        d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=(*c, 22))
    return im


def weather(im, amt=26):
    n = Image.effect_noise(im.size, 60).convert("L"); n2 = Image.effect_noise((im.width // 8 + 1, im.height // 8 + 1), 90).resize(im.size, Image.BICUBIC)
    im = ImageChops.multiply(im, Image.merge("RGB", [n.point(lambda v: 255 - int((255 - v) * amt / 255))] * 3)); return ImageChops.multiply(im, Image.merge("RGB", [n2.point(lambda v: 255 - int((255 - v) * .28))] * 3))


def face(d, x, y, w, h, tone):                                             # 흑백 사진 자리: 사람 윤곽만
    g = rng.randrange(120, 165); d.rectangle([x, y, x + w, y + h], fill=(g, g - 4, g - 14)); cx = x + w / 2 + rng.randrange(-5, 6); c = (tone, tone - 5, tone - 10); hr = w * rng.uniform(.17, .2)
    d.ellipse([cx - w * .4, y + h * .68, cx + w * .4, y + h * 1.4], fill=(tone - 14, tone - 18, tone - 20)); d.rectangle([cx - hr * .45, y + h * .5, cx + hr * .45, y + h * .75], fill=c)
    d.ellipse([cx - hr, y + h * .2, cx + hr, y + h * .62], fill=c); k = rng.choice(("short", "long", "cap", "bun")); hc = (34, 30, 28)
    if k == "long": d.pieslice([cx - hr * 1.3, y + h * .13, cx + hr * 1.3, y + h * .85], 180, 360, fill=hc); d.rectangle([cx - hr * 1.3, y + h * .46, cx - hr * .8, y + h * .74], fill=hc); d.rectangle([cx + hr * .8, y + h * .46, cx + hr * 1.3, y + h * .74], fill=hc)
    elif k == "cap": d.pieslice([cx - hr * 1.1, y + h * .14, cx + hr * 1.1, y + h * .6], 180, 360, fill=(70, 62, 52)); d.rectangle([cx - hr * 1.5, y + h * .35, cx + hr, y + h * .385], fill=(60, 52, 44))
    else:
        d.pieslice([cx - hr * 1.12, y + h * .15, cx + hr * 1.12, y + h * .62], 190, 350, fill=hc)
        if k == "bun": d.ellipse([cx - hr * .4, y + h * .07, cx + hr * .4, y + h * .22], fill=hc)
    d.rectangle([x, y + h + 1, x + w, y + h * 1.42], fill=PB)


NAMES = ["MARA L.", "DANIEL K.", "OLD TOM", "SARAH + EVE", "JONAH", "RUTH A.", "MIN-HO", "PETER W."]; PB = (0, 0, 0)
for i in range(8):
    PB = b = rng.choice(((206, 196, 166), (196, 188, 164), (214, 206, 182), (188, 172, 134))); im = paper(256, 256, b); d = ImageDraw.Draw(im); red = (138, 34, 26)
    d.text((128, 26), rng.choice(("MISSING", "HAVE YOU SEEN", "MISSING", "LOST")), font=F("impact.ttf", 40 if i % 4 != 1 else 32), fill=red if i % 3 else INK, anchor="mm")
    face(d, 74, 50, 108, 116, rng.randrange(78, 112)); d.text((128, 188), NAMES[i], font=F("impact.ttf", 28), fill=INK, anchor="mm")
    for k in range(3): y = 212 + k * 12; d.line([(38, y), (38 + rng.randrange(110, 180), y)], fill=(92, 84, 76), width=3)
    if i in (2, 5): d.line([(30, 44), (226, 236)], fill=red, width=9); d.line([(226, 40), (34, 240)], fill=red, width=9)
    if i in (0, 6): d.text((150, 222), "FOUND" if i == 6 else "TENT 4", font=F("segoesc.ttf", 26), fill=(30, 46, 96), anchor="mm")
    S.paste(weather(im), ((i % 4) * 256, (i // 4) * 256))
for i, (t, col, lines) in enumerate((("CURFEW", (138, 34, 26), ("20:00 - 06:00", "STAY INSIDE", "LIGHTS OUT")), ("RATIONS", INK, ("ONE PER PERSON", "SHOW YOUR TAG", "NO EXCEPTIONS")), ("QUARANTINE", (150, 96, 10), ("REPORT FEVER", "TENT 7 CLOSED", "DO NOT ENTER")), ("EVAC MAP", INK, ()))):
    im = paper(256, 256, (204, 196, 172) if i != 2 else (196, 166, 72)); d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 247, 247], outline=col, width=5); d.text((128, 40), t, font=F("impact.ttf", 44 if len(t) < 9 else 38), fill=col, anchor="mm")
    for k, l in enumerate(lines): d.text((128, 100 + k * 46), l, font=F("arialbd.ttf", 24), fill=INK, anchor="mm")
    if not lines:
        for k in range(5): d.line([(24, 78 + k * 36), (232, 72 + k * 38)], fill=(120, 112, 98), width=6); d.line([(40 + k * 44, 70), (36 + k * 46, 238)], fill=(120, 112, 98), width=6)
        d.line([(60, 226), (84, 150), (128, 148), (172, 110), (214, 96)], fill=(150, 34, 26), width=7); d.ellipse([200, 82, 228, 110], outline=(150, 34, 26), width=6)
    S.paste(weather(im), (i * 256, 512))


def sign(w, h, base, txt, font, col, x=None):
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im); d.text((w / 2 if x is None else x, h / 2 - 3), txt, font=font, fill=col, anchor="mm"); d.rectangle([5, 5, w - 6, h - 6], outline=col, width=4)
    m = Image.effect_noise((w // 5, h // 5), 110).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1)); rust = Image.new("RGB", (w, h), (92, 50, 28))
    im.paste(rust, mask=m.point(lambda v: 235 if v > 205 else 0)); im.paste(Image.new("RGB", (w, h), (58, 50, 40)), mask=Image.linear_gradient("L").resize((w, h)).point(lambda v: int(v * .38)))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(26): x_ = rng.randrange(w); y = rng.randrange(h // 2); d.line([(x_, y), (x_ + rng.randrange(-3, 4), y + rng.randrange(20, 90))], fill=(74, 46, 28, 90), width=rng.randrange(1, 5))
    return weather(im, 40)


S.paste(sign(1024, 160, (88, 92, 66), "RELIEF  SHELTER  03", F("impact.ttf", 96), (206, 200, 176)), (0, 768))
for i, (t, b, c) in enumerate((("REGISTRATION", (196, 190, 170), INK), ("MEDICAL", (196, 190, 170), (138, 34, 26)), ("NO ENTRY", (176, 134, 34), INK))): S.paste(sign(341, 96, b, t, F("impact.ttf", 50), c), (i * 341, 928))
S.save(OUT + r"\poster_Color.png"); print("전단 그림", S.size)
