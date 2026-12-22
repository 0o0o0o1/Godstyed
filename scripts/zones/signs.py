# 다섯 구역이 같이 쓰는 글자·간판 그림 한 장 (1024) → exports/textures/zones/sign_Color.png + scripts/zones/signs.json (칸 자리)
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "..", "exports", "textures", "zones"); os.makedirs(OUT, exist_ok=True)
S = 1024; im = Image.new("RGB", (S, S), (90, 86, 78)); d = ImageDraw.Draw(im); C = {}; rnd = random.Random(7); nr = np.random.RandomState(5)
F = lambda n, s: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % n, s)


def cell(n, x0, y0, x1, y1, col): C[n] = (x0, y0, x1, y1); d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=col); return x0, y0, x1, y1
def text(cx, cy, s, f, col, sp=0):
    if sp:
        w = sum(d.textlength(c, font=f) + sp for c in s) - sp; x = cx - w / 2
        for c in s: d.text((x, cy), c, font=f, fill=col, anchor="lm"); x += d.textlength(c, font=f) + sp
    else: d.text((cx, cy), s, font=f, fill=col, anchor="mm")


cell("banner", 0, 0, 1024, 150, (30, 29, 32)); text(512, 62, "WE REMEMBER", F("georgiab", 86), (222, 216, 200), 10); text(512, 124, "CANDLE VIGIL  -  FOR EVERYONE WHO DID NOT COME HOME", F("georgia", 24), (180, 172, 152), 2)
cell("plaque", 0, 150, 340, 420, (92, 74, 48)); d.rectangle((10, 160, 329, 409), outline=(140, 116, 76), width=4)
for i, (s, z) in enumerate((("IN MEMORY", 40), ("OF THOSE WHO BUILT", 22), ("THIS TOWN", 22), ("AND THOSE WHO", 22), ("STAYED BEHIND", 22))): text(170, 200 + i * 42, s, F("georgiab", z), (188, 162, 112), 3)
x0, y0, x1, y1 = cell("clock", 340, 150, 680, 490, (206, 200, 182)); cx, cy = 510, 320
d.ellipse((x0 + 6, y0 + 6, x1 - 7, y1 - 7), fill=(216, 210, 192), outline=(44, 42, 40), width=9)
for i in range(60):
    a = math.radians(i * 6); r0 = 138 if i % 5 else 126; d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + 150 * math.sin(a), cy - 150 * math.cos(a)), fill=(40, 38, 36), width=7 if i % 5 == 0 else 2)
for i, s in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")): a = math.radians(i * 30); text(cx + 102 * math.sin(a), cy - 102 * math.cos(a), s, F("georgiab", 32), (36, 34, 32))
cell("price", 680, 150, 900, 490, (226, 220, 204)); d.rectangle((680, 150, 899, 226), fill=(150, 44, 32)); text(790, 188, "HILLTOP", F("ariblk", 38), (232, 224, 206))
for i, (a, b) in enumerate((("REG", "9.99"), ("PLUS", "-.--"), ("DSL", "-.--"))):
    y = 262 + i * 76; text(722, y + 8, a, F("arialbd", 24), (40, 40, 42)); d.rectangle((764, y - 20, 890, y + 38), fill=(28, 29, 30)); text(827, y + 9, b, F("consolab", 46), (212, 188, 96) if i == 0 else (92, 88, 74))
cell("pump", 900, 150, 1024, 490, (188, 182, 168)); d.rectangle((900, 150, 1023, 210), fill=(150, 44, 32)); text(962, 180, "FUEL", F("ariblk", 30), (232, 224, 206)); d.rectangle((914, 226, 1010, 306), fill=(34, 38, 34)); text(962, 250, "0.00", F("consolab", 30), (104, 116, 82)); text(962, 284, "0.00", F("consolab", 30), (104, 116, 82))
for i in range(3): d.rectangle((914 + i * 34, 322, 940 + i * 34, 362), fill=((160, 48, 34), (62, 92, 60), (190, 156, 60))[i])
text(962, 400, "NO", F("ariblk", 40), (150, 36, 28)); text(962, 444, "GAS", F("ariblk", 40), (150, 36, 28))
cell("brand", 0, 490, 640, 640, (150, 44, 32)); d.rectangle((0, 604, 639, 639), fill=(222, 214, 194)); text(330, 548, "HILLTOP FUEL", F("ariblk", 66), (232, 224, 206), 2)
cell("mart", 640, 490, 1024, 590, (44, 66, 60)); text(832, 526, "QUICK STOP", F("ariblk", 40), (226, 216, 190)); text(832, 566, "SNACKS  ICE  BATTERIES", F("arialbd", 22), (206, 176, 96))
cell("cart", 640, 590, 1024, 640, (36, 72, 104)); text(832, 615, "RETURN CARTS HERE", F("arialbd", 30), (226, 222, 208))
cell("store", 0, 640, 700, 780, (206, 200, 186)); text(350, 696, "MERIDIAN", F("georgiab", 88), (72, 36, 40), 12); text(350, 756, "CUSTOMER PARKING", F("arialbd", 28), (72, 66, 60), 6)
cell("dock", 700, 640, 1024, 780, (196, 158, 52)); d.rectangle((708, 648, 1015, 771), outline=(34, 32, 30), width=5); text(862, 688, "RECEIVING", F("ariblk", 42), (34, 32, 30)); text(862, 738, "DOCK B - RING BELL", F("arialbd", 25), (34, 32, 30))
cell("noexit", 0, 780, 256, 902, (222, 216, 200)); text(128, 818, "NO PARKING", F("ariblk", 32), (156, 40, 32)); text(128, 862, "DELIVERIES ONLY", F("arialbd", 24), (40, 40, 40))
cell("staff", 256, 780, 512, 902, (52, 60, 66)); text(384, 822, "STAFF ONLY", F("ariblk", 34), (222, 216, 200)); text(384, 866, "KEEP DOOR CLOSED", F("arialbd", 22), (200, 180, 120))
cell("sale", 0, 902, 512, 1024, (156, 40, 36)); text(256, 950, "FINAL SALE", F("ariblk", 64), (232, 222, 200)); text(256, 1000, "EVERYTHING MUST GO", F("arialbd", 26), (232, 206, 140), 3)
cell("sash", 512, 780, 600, 1024, (222, 216, 202))
for i, c in enumerate("REST IN PEACE"): text(556, 794 + i * 18, c, F("georgiab", 19), (38, 34, 34))
cell("blank", 600, 780, 768, 1024, (196, 190, 176))
x0, y0, x1, y1 = cell("vend", 768, 780, 1024, 1024, (128, 34, 30)); d.rectangle((780, 792, 950, 1000), fill=(30, 32, 34))
for r in range(5):
    for c in range(6): d.rectangle((786 + c * 27, 798 + r * 40, 806 + c * 27, 828 + r * 40), fill=rnd.choice(((70, 72, 70), (46, 48, 50), (118, 84, 44), (58, 80, 66), (40, 42, 44), (34, 36, 38))))
d.rectangle((962, 830, 1012, 930), fill=(58, 58, 60)); text(987, 812, "COLD", F("arialbd", 17), (222, 214, 200))
# 바램·때·녹 흘러내림 (조각으로 뭉치게)
a = np.asarray(im).astype(np.float32) / 255
def noise(sc, seed):
    r = np.random.RandomState(seed); out = 0; amp = 1; tot = 0
    for o in range(5):
        n = max(2, int(S / sc * 2 ** o)); g = Image.fromarray((r.rand(n, n) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC); out = out + np.asarray(g).astype(np.float32) / 255 * amp; tot += amp; amp *= .55
    return out / tot
st = lambda v, a_, b_: np.clip((v - a_) / (b_ - a_), 0, 1) ** 2 * (3 - 2 * np.clip((v - a_) / (b_ - a_), 0, 1))
big, mid, fine = noise(260, 1), noise(80, 2), noise(18, 3)
a = a * (.86 + .22 * big[..., None]); g = a.mean(2, keepdims=True); a = a * .86 + g * .14                                                           # 햇볕에 바램
dirt = st(mid * .6 + big * .5, .56, .74)[..., None]; a = a * (1 - dirt * .5) + np.array([.24, .20, .15]) * dirt * .5
streak = np.asarray(Image.fromarray((nr.rand(3, 256) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)).astype(np.float32) / 255; streak = st(streak * .7 + mid * .4, .74, .92)[..., None]; a = a * (1 - streak * .55) + np.array([.30, .19, .11]) * streak * .55
chip = st(fine * .55 + mid * .55, .662, .69)[..., None]; a = a * (1 - chip * .8) + np.array([.33, .24, .18]) * chip * .8
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.35)).save(os.path.join(OUT, "sign_Color.png"))
json.dump({k: [round(v[0] / S + .002, 4), round(1 - v[3] / S + .002, 4), round(v[2] / S - .002, 4), round(1 - v[1] / S - .002, 4)] for k, v in C.items()}, open(os.path.join(H, "signs.json"), "w")); print(len(C), "칸")
