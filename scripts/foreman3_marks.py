# 공장 보스 운전실에 쓸 손글씨 그림(흑백): 날짜 빗금 5개 묶음 + DAY 112, 균형추 글씨 → exports/foreman3/*.png   (python 으로 실행)
import random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "foreman3"); os.makedirs(OUT, exist_ok=True)
R = random.Random(112)


def stroke(d, a, b, w):
    n = 14; p = None
    for i in range(n + 1):
        t = i / n; q = (a[0] + (b[0] - a[0]) * t + R.uniform(-1.6, 1.6), a[1] + (b[1] - a[1]) * t + R.uniform(-1.6, 1.6))
        if p and R.random() > 0.05:
            d.line([p, q], fill=R.randint(170, 255), width=max(2, int(w * R.uniform(0.7, 1.2))))
        p = q


L = {"D": [((0, 0), (0, 1)), ((0, 0), (.6, .2)), ((.6, .2), (.65, .75)), ((.65, .75), (0, 1))], "A": [((0, 1), (.35, 0)), ((.35, 0), (.75, 1)), ((.12, .62), (.62, .6))],
     "Y": [((0, 0), (.35, .5)), ((.75, 0), (.3, 1))], "1": [((.1, .2), (.35, 0)), ((.35, 0), (.33, 1))], "2": [((0, .2), (.3, 0)), ((.3, 0), (.62, .25)), ((.62, .25), (0, 1)), ((0, 1), (.7, .95))]}


def word(d, s, x, y, h, w):
    for c in s:
        if c == " ":
            x += h * .4; continue
        for a, b in L[c]:
            stroke(d, (x + a[0] * h * .8, y + a[1] * h), (x + b[0] * h * .8, y + b[1] * h), w)
        x += h * .78 + R.uniform(-3, 5)


def tally(d, x, y, h, w, n=5):
    for i in range(min(n, 4)):
        stroke(d, (x + i * h * .24 + R.uniform(-3, 3), y + R.uniform(-4, 4)), (x + i * h * .24 + R.uniform(-5, 5), y + h + R.uniform(-5, 5)), w)
    if n == 5:
        stroke(d, (x - h * .14, y + h * .82), (x + h * .9, y + h * .16), w)


im = Image.new("L", (1024, 680), 0); d = ImageDraw.Draw(im); word(d, "DAY 112", 150, 40, 170, 17); left = 80
for row in range(4):
    for k in range(7):
        if left <= 0:
            break
        tally(d, 50 + k * 136 + R.uniform(-8, 8), 262 + row * 100 + R.uniform(-8, 8), 76, 8, min(5, left)); left -= 5
im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "scrawl_side.png"))
im = Image.new("L", (460, 720), 0); d = ImageDraw.Draw(im)
for row in range(5):
    for k in range(3):
        if (row, k) not in ((4, 2), (0, 0)):
            tally(d, 30 + k * 145 + R.uniform(-10, 10), 25 + row * 138 + R.uniform(-10, 10), 98, 10)
im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "scrawl_front.png"))
im = Image.new("L", (1024, 680), 0); d = ImageDraw.Draw(im)
f = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 118); d.text((170, 405), "SWL 20t   No.04", 255, font=f)
im.save(os.path.join(OUT, "stencil.png"))
