# 출석 보상 그림 3장 (2026-12-24): 메뉴 달력 아이콘, 받음 체크 도장, 특별한 날 장식.
# 기존 메뉴 아이콘(HudMenu ITEMS, 닳은 고무도장 자국)과 같은 결: 흰 잉크 + 얼룩덜룩한 농담 + 뭉친 긁힘, 안쪽 검은 바탕, 어두운 둘레.
#   흰 잉크에만 ImageColor3 색이 입혀지고 어두운 받침은 그대로 남는다.
# 실행: python scripts/ui/attendance_stamps.py  -> exports/ui/attendance_{icon,check,crest}.png
# 올리기: python scripts/upload_images.py AttendanceUI exports/ui/attendance_*.png
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "ui")
DARK = np.array([22, 21, 18], float)
S = 3  # 크게 그려 줄이는 배수


def noise(shape, cell, rng):
    """부드러운 덩어리 무늬 0..1 (cell = 덩어리 크기 px)"""
    h, w = shape
    g = rng.random((max(2, h // cell + 2), max(2, w // cell + 2)))
    im = Image.fromarray((g * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    return np.asarray(im, float) / 255


def mask(size, draw):
    im = Image.new("L", size, 0)
    draw(ImageDraw.Draw(im))
    return im


def rough(im, rng, amount, cell):
    """가장자리를 조금씩 밀어 손으로 판 도장처럼"""
    a = np.asarray(im, float) / 255
    h, w = a.shape
    dx = (noise((h, w), cell, rng) - 0.5) * 2 * amount
    dy = (noise((h, w), cell, rng) - 0.5) * 2 * amount
    yy, xx = np.mgrid[0:h, 0:w]
    a = a[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]
    b = Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(S * 1.3))
    return np.clip((np.asarray(b, float) / 255 - 0.5) * 4 + 0.5, 0, 1)


def stamp(size, ink, plate, seed, name, wear=1.0, edge=7):
    """ink = 흰 잉크 그림, plate = 검게 메울 안쪽(없으면 None). size 는 최종 크기"""
    rng = np.random.default_rng(seed)
    big = (size[0] * S, size[1] * S)
    white = rough(mask(big, ink), rng, 2.2 * S, 26 * S)
    solid = white.copy()
    if plate:
        solid = np.maximum(solid, rough(mask(big, plate), rng, 1.5 * S, 12 * S))
    shape = white.shape
    # 긁힘: 작은 점이 군데군데 뭉친다 (고르게 뿌리지 않음)
    clump = noise(shape, 58 * S, rng)
    fine = noise(shape, 5 * S, rng) * 0.6 + noise(shape, 3 * S, rng) * 0.4
    cut = 0.83 - 0.15 * wear * np.clip((clump - 0.5) * 2.6, 0, 1)
    specks = np.clip((fine - cut) * 14, 0, 1)
    white = white * (1 - specks)
    tone = 0.84 + 0.16 * np.clip(noise(shape, 40 * S, rng) * 1.5 - 0.1, 0, 1)
    # 받침: 전체 모양을 조금 키우고 바깥만 부드럽게
    plate_im = Image.fromarray((solid * 255).astype("uint8"))
    plate_im = plate_im.filter(ImageFilter.MaxFilter(2 * (edge * S // 2) + 1)).filter(ImageFilter.GaussianBlur(2.2 * S))
    alpha = np.maximum(np.asarray(plate_im, float) / 255, solid)
    rgb = DARK[None, None] * (1 - white[..., None]) + 255 * (tone * white)[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype("uint8")
    Image.fromarray(out, "RGBA").resize(size, Image.LANCZOS).save(os.path.join(OUT, name))


def P(d, pts, fill=255):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


# 달력: 고리 두 개로 묶인 낡은 종이. 날짜 칸 일부는 비고, 마지막 칸은 칼로 그은 체크
def cal_plate(d):
    P(d, [(62, 96), (452, 88), (458, 300), (446, 462), (70, 470), (56, 300)])


def cal_ink(d):
    P(d, [(56, 98), (454, 86), (462, 300), (452, 470), (66, 478), (50, 300)])
    P(d, [(88, 204), (426, 198), (430, 310), (420, 438), (98, 446), (84, 310)], 0)  # 날짜 자리
    for x in (150, 338):  # 고리 (머리띠를 뚫고 위로 솟음)
        P(d, [(x - 17, 78), (x + 37, 76), (x + 37, 168), (x + 10, 182), (x - 17, 168)], 0)
        P(d, [(x - 4, 46), (x + 10, 32), (x + 24, 46), (x + 22, 150), (x + 10, 166), (x - 2, 150)])
    xs, ys = (112, 196, 280, 356), (226, 300, 374)
    for r, y in enumerate(ys):
        for c, x in enumerate(xs[:3] if r == 2 else xs):
            if (r, c) in ((1, 3), (2, 2), (1, 2)):
                continue
            j = ((r * 3 + c * 5) % 4) - 2
            P(d, [(x + j, y), (x + 50, y + j), (x + 48 + j, y + 46), (x - 1, y + 48 - j)])
    # 체크 (칼날 모양 획, 틀 밖으로 살짝 나감)
    mark = [(236, 348), (272, 326), (318, 384), (478, 236), (496, 244), (424, 348), (326, 456), (308, 452)]
    q = [(x * S, y * S) for x, y in mark]
    d.line(q + q[:2], fill=0, width=26 * S, joint="curve")  # 틀·날짜 칸과 떨어져 보이게 검은 홈
    P(d, mark)


# 받음 체크: 굵은 칼날 획 두 개
def check_ink(d):
    P(d, [(22, 128), (62, 100), (112, 164), (118, 214), (98, 214)])
    P(d, [(94, 206), (112, 152), (216, 40), (246, 18), (238, 48), (172, 140), (122, 218), (104, 222)])


# 특별한 날 장식: 가운데 마름모 + 양옆으로 뻗은 칼날
def crest_ink(d):
    P(d, [(256, 8), (300, 72), (256, 150), (212, 72)])
    P(d, [(256, 40), (278, 73), (256, 114), (234, 73)], 0)
    P(d, [(256, 56), (267, 73), (256, 96), (245, 73)])
    for s in (-1, 1):
        def m(pts):
            P(d, [(256 + s * x, y) for x, y in pts])
        m([(56, 58), (118, 62), (238, 84), (120, 94), (62, 92), (48, 76)])
        m([(60, 48), (92, 22), (112, 18), (98, 36), (84, 54)])
        m([(62, 102), (104, 104), (150, 118), (100, 118), (74, 116)])


os.makedirs(OUT, exist_ok=True)
stamp((512, 512), cal_ink, cal_plate, 11, "attendance_icon.png")
stamp((256, 256), check_ink, None, 5, "attendance_check.png", wear=1.15, edge=6)
stamp((512, 160), crest_ink, None, 8, "attendance_crest.png", wear=0.9, edge=5)
print("ok")
