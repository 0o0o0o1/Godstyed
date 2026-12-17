# 경찰차 도색 그림 (PIL) — police_car_build.py 가 부름:  python police_car_livery.py <Patrol|PVan> <폴더>
#   <차>_L.png 왼쪽(+Y) · _R.png 오른쪽(−Y) · _T.png 위 · _B.png 뒤. 좌표 = 스터드 (x 앞, z 위, y 왼쪽).
import sys
from PIL import Image, ImageDraw, ImageFont
car, out = sys.argv[1], sys.argv[2]
PX = 44; XA, XB, ZT, YH = -14.0, 14.0, 12.0, 7.0; SS = 2; K = PX * SS
WHITE, BLACK, BLUE, INK = (206, 204, 196), (13, 14, 17), (24, 56, 124), (14, 15, 19)
FONT = "C:/Windows/Fonts/ariblk.ttf"


def text_img(s, h, col, stretch=1.0, font=FONT):
    """글자 높이 h 스터드 그림 (RGBA, 꽉 자름)."""
    f = ImageFont.truetype(font, 400); b = f.getbbox(s)
    im = Image.new("RGBA", (b[2] - b[0], b[3] - b[1]), col + (0,)); ImageDraw.Draw(im).text((-b[0], -b[1]), s, font=f, fill=col + (255,))
    H = int(h * K); return im.resize((max(1, int(im.width * H / im.height * stretch)), H), Image.LANCZOS)


def badge(h, body, ink):
    """방패 + 별."""
    import math
    H = int(h * K); W = int(H * 0.84); im = Image.new("RGBA", (W, H), body + (0,)); d = ImageDraw.Draw(im)
    def shield(m, c):
        pts = [(m, H * 0.12 + m), (W * 0.28, H * 0.12 + m * 0.6), (W / 2, m), (W * 0.72, H * 0.12 + m * 0.6), (W - m, H * 0.12 + m)]
        for j in range(13):
            t = j / 12; pts.append((W - m - (W / 2 - m) * t ** 2.2, H * 0.5 + (H * 0.5 - m) * t))
        for j in range(12, -1, -1):
            t = j / 12; pts.append((m + (W / 2 - m) * t ** 2.2, H * 0.5 + (H * 0.5 - m) * t))
        d.polygon(pts, fill=c + (255,))
    shield(0, ink); shield(H * 0.05, body); shield(H * 0.085, ink)
    cx, cy, r = W / 2, H * 0.46, H * 0.25
    d.polygon([(cx + r * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 5), cy - r * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(10)], fill=body + (255,))
    return im


class Side:
    """옆면 그림. 왼쪽 면은 보는 사람 오른쪽이 −X 라 x 를 뒤집어 놓음 (글자는 안 뒤집힘)."""
    def __init__(self, left, bg):
        self.l = left; self.im = Image.new("RGB", (int((XB - XA) * K), int(ZT * K)), bg); self.d = ImageDraw.Draw(self.im)

    def u(self, x):
        return (XB - x) * K if self.l else (x - XA) * K

    def rect(self, x0, x1, z0, z1, c):
        a, b = sorted((self.u(x0), self.u(x1))); self.d.rectangle([a, (ZT - z1) * K, b, (ZT - z0) * K], fill=c)

    def quad(self, pts, c):
        self.d.polygon([(self.u(x), (ZT - z) * K) for x, z in pts], fill=c)

    def put(self, t, xc, zc):
        self.im.paste(t, (int(self.u(xc) - t.width / 2), int((ZT - zc) * K - t.height / 2)), t)


def save(im, tag):
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save("%s/%s_%s.png" % (out, car, tag))


top = Image.new("RGB", (int((XB - XA) * K), int(2 * YH * K)), WHITE); td = ImageDraw.Draw(top)
back = Image.new("RGB", (int(2 * YH * K), int(ZT * K)), WHITE); bd = ImageDraw.Draw(back)


def top_put(t, x, y, ang):
    r = t.rotate(ang, expand=True); top.paste(r, (int((x - XA) * K - r.width / 2), int((YH - y) * K - r.height / 2)), r)


def back_put(t, y, z):
    back.paste(t, (int((YH - y) * K - t.width / 2), int((ZT - z) * K - t.height / 2)), t)


for left in (True, False):
    if car == "Patrol":
        s = Side(left, BLACK)
        s.rect(-5.75, 4.75, 0, 5.16, WHITE)                    # 앞뒤 문 = 흰색
        s.rect(-7.4, 5.4, 5.16, ZT, WHITE)                     # 유리방 기둥·지붕
        t = text_img("POLICE", 1.30, INK); s.put(t, -0.75, 3.42)
        s.put(text_img("27", 0.95, WHITE), -11.35, 3.85)
        s.put(badge(1.25, INK, (196, 168, 84)), 5.45, 4.15)
    else:
        s = Side(left, WHITE)
        s.rect(XA, XB, 2.95, 4.72, BLUE); s.rect(XA, XB, 2.62, 2.78, BLUE)
        t = text_img("POLICE", 1.28, WHITE, 1.12); s.put(t, -0.6, 3.84)
        s.put(text_img("04", 0.95, WHITE), -12.0, 3.86)
        s.put(badge(1.35, WHITE, BLUE), 5.75, 3.84)
    save(s.im, "L" if left else "R")
if car == "Patrol":
    x = lambda v: (v - XA) * K
    td.rectangle([x(5.4), 0, x(XB), top.height], fill=BLACK); td.rectangle([x(XA), 0, x(-7.45), top.height], fill=BLACK)
    top_put(text_img("27", 2.6, INK), -3.9, 0, -90)
    top_put(text_img("POLICE", 1.15, WHITE), 9.3, 0, 90)
    bd.rectangle([0, 0, back.width, back.height], fill=BLACK)
    back_put(text_img("POLICE", 0.62, WHITE), 0, 4.15)
else:
    top_put(text_img("04", 3.0, BLUE), -6.0, 0, -90)
    top_put(text_img("POLICE", 1.15, BLUE), 10.6, 0, 90)
    bd.rectangle([0, (ZT - 4.72) * K, back.width, (ZT - 4.15) * K], fill=BLUE); 
    back_put(text_img("POLICE", 0.66, BLUE), 0, 5.2)
save(top, "T"); save(back, "B")
