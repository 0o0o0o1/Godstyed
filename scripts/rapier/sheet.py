# 자세 비교 그림: 기준 장면(내가 따라 그린 선그림) | 옆 | 앞 비스듬 | 게임 시점.   python scripts/rapier/sheet.py → exports/anim_ref/rapier/자세_1.png, 자세_2.png
#   찍은 그림은 exports/anim_ref/rapier/cap/ 에 둔다 (studio_stage.lua 의 카메라 값으로 찍은 1449×788): side, side3, diag1~3, game0~6
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "anim_ref", "rapier"); CAP = os.path.join(D, "cap")
F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf" if b else "C:/Windows/Fonts/malgun.ttf", s)
CW, GAP, HEAD, BG = 430, 10, 74, (28, 30, 36)

# 영상 화면에서 눈으로 짚은 관절 자리 (작게 자른 화면의 점 → 원래 화면으로 되돌림). 오른손잡이가 왼쪽을 봄: r = 칼 쥔 오른쪽(먼 쪽)
CROP = {1: (1130, 200, .4253), 2: (640, 200, .3429), 3: (480, 230, .336)}
REF = {
    "준비": (1, "5분 11.5초", dict(head=(213, 50), rs=(193, 92), re=(187, 125), rh=(152, 150), tip=(18, 87), ls=(262, 92), le=(296, 108), lh=(262, 145), hip=(210, 165), rk=(165, 215), ra=(150, 275), rt=(130, 285), lk=(262, 225), la=(286, 285), lt=(288, 299))),
    "1타당김": (1, "5분 12.7초 (발끝을 든 순간)", dict(head=(220, 50), rs=(205, 90), re=(175, 117), rh=(135, 120), tip=(-7, 77), ls=(280, 90), le=(310, 110), lh=(268, 145), hip=(222, 170), rk=(165, 220), ra=(140, 265), rt=(110, 263), lk=(272, 230), la=(288, 285), lt=(288, 300))),
    "1타찌름": (1, "5분 12.9초", dict(head=(188, 58), rs=(156, 93), re=(123, 88), rh=(73, 85), tip=(-72, 59), ls=(228, 95), le=(273, 115), lh=(233, 155), hip=(193, 170), rk=(136, 225), ra=(123, 275), rt=(96, 286), lk=(253, 235), la=(283, 283), lt=(286, 298))),
    "2타당김": (2, "5분 20.4초", dict(head=(255, 36), rs=(235, 68), re=(216, 84), rh=(198, 66), tip=(133, -34), ls=(285, 71), le=(312, 80), lh=(290, 104), hip=(257, 121), rk=(228, 161), ra=(213, 203), rt=(192, 213), lk=(268, 166), la=(266, 206), lt=(268, 216))),
    "2타찌름": (2, "5분 20.9초", dict(head=(202, 48), rs=(183, 68), re=(163, 61), rh=(134, 43), tip=(18, 52), ls=(236, 71), le=(260, 81), lh=(233, 108), hip=(208, 131), rk=(178, 171), ra=(171, 206), rt=(156, 215), lk=(243, 176), la=(266, 208), lt=(270, 216))),
    "3타당김": (3, "5분 27.0초 (뒷발이 지나가는 순간)", dict(head=(220, 31), rs=(212, 61), re=(190, 56), rh=(165, 43), tip=(50, 16), ls=(245, 61), le=(262, 79), lh=(248, 103), hip=(235, 126), rk=(215, 161), ra=(222, 196), rt=(210, 203), lk=(250, 161), la=(268, 201), lt=(270, 213))),
    "3타찌름": (3, "5분 27.5초", dict(head=(216, 36), rs=(193, 61), re=(163, 43), rh=(128, 26), tip=(20, 34), ls=(243, 66), le=(278, 86), lh=(243, 113), hip=(223, 131), rk=(213, 176), ra=(216, 201), rt=(204, 205), lk=(226, 186), la=(218, 236), lt=(216, 248))),
}
ROW = {  # 제목, 설명, (옆 그림, 자를 네모), (비스듬, 네모), 게임 시점 번호와 네모, 칸 높이
    "준비": ("준비 (서 있는 자세)", "발 넓게, 칼 쥔 손은 배 앞, 칼끝은 앞쪽 위. 왼손은 허리.", ("side", (60, 3, 490, 303)), ("diag1", (30, 270, 510, 605)), (307, 205, 1142, 788), 300),
    "1타당김": ("1타 ① 당김", "영상에는 당김이 거의 없어 새로 만듦: 손을 옆구리로 빼고 뒷발에 무게, 앞발끝을 듦.", ("side", (590, 60, 975, 303)), ("diag1", (510, 285, 942, 585)), (307, 205, 1142, 788), 300),
    "1타찌름": ("1타 ② 찌름 (맞는 순간)", "오른발을 내디디며 어깨 높이로 곧게. 몸은 옆으로 돌아 얇아짐.", ("side", (1010, 60, 1430, 303)), ("diag1", (925, 285, 1385, 585)), (307, 205, 1142, 788), 300),
    "2타당김": ("2타 ① 당김", "발을 모으고 칼을 얼굴 옆에 세움. 날개가 활짝 보이는 순간.", ("side", (115, 345, 545, 735)), ("diag2", (60, 185, 500, 585)), (290, 0, 1159, 788), 390),
    "2타찌름": ("2타 ② 찌름 (맞는 순간)", "손을 머리 높이까지 올려 얼굴을 찌름. 1타보다 몸이 서 있음.", ("side", (535, 460, 955, 745)), ("diag2", (445, 345, 945, 645)), (307, 205, 1142, 788), 300),
    "3타당김": ("3타 ① 당김", "뒤에 있던 왼발이 앞으로 지나가는 순간. 몸을 낮게 웅크리고 칼을 오른쪽 뒤로 뺌.", ("side", (1075, 460, 1449, 745)), ("diag2", (930, 345, 1390, 645)), (307, 205, 1142, 788), 300),
    "3타찌름": ("3타 ② 찌름 (맞는 순간)", "영상은 곧게 서서 끝나지만, 정하신 대로 1타보다 더 깊은 런지로 바꿈. 왼발이 앞, 왼팔은 뒤로 젖힘.", ("side3", (490, 330, 960, 545)), ("diag3", (480, 330, 1000, 585)), (307, 205, 1142, 788), 300),
}


def fit(im, box, w, h):
    c = im.crop(box); k = min(w / c.width, h / c.height); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    if box[:2] == (60, 185): ImageDraw.Draw(c).rectangle((round(396 * k), round(240 * k), c.width, round(280 * k)), fill=im.getpixel((500, 400)))      # 옆 자세의 칼끝이 걸친 곳 지우기
    o = Image.new("RGB", (w, h), im.getpixel((min(box[0] + 4, im.width - 1), box[1] + 4))); o.paste(c, ((w - c.width) // 2, h - c.height)); return o


def stick(name, w, h):
    n, t, p = REF[name]; x0, y0, s = CROP[n]; q = {k: (x0 + x / s, y0 + y / s) for k, (x, y) in p.items()}; K = .37; S = 3
    xs = [a for a, _ in q.values()]; ys = [b for _, b in q.values()]; ox = w / 2 - K * (min(xs) + max(xs)) / 2; oy = h - 42 - K * max(ys)
    P = {k: ((a * K + ox) * S, (b * K + oy) * S) for k, (a, b) in q.items()}; im = Image.new("RGB", (w * S, h * S), (238, 238, 234)); d = ImageDraw.Draw(im)
    def ln(ks, col, wd):
        pts = [P[k] for k in ks]; d.line(pts, fill=col, width=wd * S, joint="curve")
        for x, y in pts: r = wd * S / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    base = max(P["lt"][1], P["rt"][1]) + 5 * S; d.line((0, base, w * S, base), fill=(190, 190, 184), width=2 * S)
    P["neck"] = ((P["rs"][0] + P["ls"][0]) / 2, (P["rs"][1] + P["ls"][1]) / 2); dx = 9 * S; P["rp"] = (P["hip"][0] - dx, P["hip"][1]); P["lp"] = (P["hip"][0] + dx, P["hip"][1])
    ln(("rp", "rk", "ra", "rt"), (92, 74, 58), 13); ln(("rh", "tip"), (40, 130, 190), 3); ln(("rs", "re", "rh"), (190, 140, 105), 10)
    ln(("lp", "lk", "la", "lt"), (150, 125, 98), 13); d.polygon([P["rs"], P["ls"], P["lp"], P["rp"]], fill=(45, 58, 84)); ln(("rs", "ls", "lp", "rp", "rs"), (45, 58, 84), 14); ln(("ls", "le", "lh"), (214, 164, 128), 11)
    x, y = P["head"]; r = 17 * S; d.line((P["neck"], (x, y)), fill=(214, 164, 128), width=10 * S); d.ellipse((x - r, y - r * 1.15, x + r, y + r * 1.15), fill=(205, 205, 205))
    return im.resize((w, h), Image.LANCZOS), t


def sheet(names, out, title):
    W = CW * 4 + GAP * 5; H = 96 + sum(HEAD + ROW[n][5] + GAP for n in names); im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((GAP + 4, 10), title, font=F(30), fill=(255, 255, 255))
    for i, t in enumerate(("기준 영상 (따라 그린 선그림)", "우리 캐릭터 — 옆", "앞 비스듬", "게임 시점 (등 뒤)")): d.text((GAP + 4 + i * (CW + GAP), 60), t, font=F(20), fill=(140, 200, 235))
    y = 96
    for n in names:
        t, s, a, b, g, h = ROW[n]; d.rectangle((GAP, y + 6, GAP + 5, y + HEAD - 8), fill=(90, 190, 235)); d.text((GAP + 16, y + 4), t, font=F(25), fill=(255, 235, 170)); d.text((GAP + 16, y + 39), s, font=F(18, False), fill=(225, 225, 225)); y += HEAD
        r, tm = stick(n, CW, h); cells = [r] + [fit(Image.open(os.path.join(CAP, f + ".jpg")).convert("RGB"), bx, CW, h) for f, bx in (a, b, (f"game{list(ROW).index(n)}", g))]
        for i, c in enumerate(cells): im.paste(c, (GAP + i * (CW + GAP), y))
        d.text((GAP + 8, y + h - 27), tm, font=F(16), fill=(90, 90, 90)); y += h + GAP
    im.save(os.path.join(D, out)); print(out, im.size)


N = list(ROW); sheet(N[:3], "자세_1.png", "서리날개 레이피어 자세 — 준비 · 1타"); sheet(N[3:], "자세_2.png", "서리날개 레이피어 자세 — 2타 · 3타")
