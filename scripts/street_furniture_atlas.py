# ⑦-5 시설물 Kit9 아틀라스 (1024², 표지판 글자면·표지판 뒷면·소화전 페인트·신호등 렌즈).
#   python scripts/street_furniture_atlas.py   (street_furniture_blender.py -- tex 가 소화전 타일을 먼저 구워 둬야 함)
# 철 부분(기둥·팔·신호등 상자·볼트)은 아틀라스가 아니라 맵 가로등 철 SA 80247272746742 를 씀 (Kit9 의 _Metal 물체).
# 결과 exports/furniture/: Kit9_{Color,Normal,Roughness,Metalness}.png, kit9_atlas.json (칸 px), prev9_atlas.jpg
# 손상 규칙 (AI 티 금지):
#   표지판판 = 알루미늄 → 녹 안 슮. 반사 시트가 바램(빨강 → 분홍·주황), 가장자리·볼트 둘레부터 들뜸(맨 알루미늄 회색).
#   녹물은 쇠 볼트 구멍에서 아래로만. 총알 자국 = 움푹 + 맨 금속 고리 + 시트 갈라짐. 스티커 잔해. 때는 아래·가장자리 쪽.
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

OUT = "D:/god/exports/furniture/"
SRC = "D:/god/exports/textures/furniture/"
os.makedirs(OUT, exist_ok=True)
S = 1024
PPS = 100                     # 글자면 px / 스터드
FONT_B = "C:/Windows/Fonts/ARIALNB.TTF"
FONT_C = "C:/Windows/Fonts/bahnschrift.ttf"

# 칸 (x, y, w, h) px — 위가 y 0
R = {
    "hydrant": (0, 0, 512, 512),
    "stop": (520, 6, 260, 260),
    "speed": (790, 6, 200, 260),
    "bus": (520, 276, 200, 280),
    "nopark": (730, 276, 200, 260),
    "oneway": (520, 566, 360, 120),
    "blade_oak": (520, 696, 400, 80),
    "blade_main": (520, 786, 400, 80),
    "back": (6, 518, 250, 250),
    "lens_r": (266, 518, 112, 112), "lens_y": (388, 518, 112, 112),
    "lens_g": (266, 640, 112, 112), "lens_b": (388, 640, 112, 112),
    "visor": (266, 762, 236, 120),
}
SIGNS = {   # 칸 → (씨앗, 바램, 들뜸, 총알 수, 스티커, 볼트 구멍 (u,v) 0..1 칸 안)
    "stop": (11, 0.55, 0.35, 2, False, [(0.5, 0.12), (0.5, 0.88)]),
    "speed": (12, 0.30, 0.25, 3, True, [(0.5, 0.08), (0.5, 0.92)]),
    "bus": (13, 0.40, 0.30, 0, True, [(0.5, 0.07), (0.5, 0.93)]),
    "nopark": (14, 0.35, 0.55, 1, False, [(0.5, 0.08), (0.5, 0.92)]),
    "oneway": (15, 0.25, 0.30, 1, True, [(0.5, 0.5)]),
    "blade_oak": (16, 0.45, 0.30, 0, False, [(0.5, 0.5)]),
    "blade_main": (17, 0.35, 0.25, 1, False, [(0.5, 0.5)]),
}

col = np.zeros((S, S, 3), np.float32)       # sRGB 0..1
hgt = np.zeros((S, S), np.float32)          # 높이 (노멀용)
rgh = np.full((S, S), 0.6, np.float32)
met = np.zeros((S, S), np.float32)


def fbm(h, w, cell, seed, oct=4, aniso=(1.0, 1.0)):
    """값 노이즈 fBm (0..1). cell = 가장 큰 덩어리 px. aniso = (세로, 가로) 배율 (세로 줄무늬는 (4,1))."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(oct):
        ch = max(2, int(h / (cell * aniso[0]) * 2 ** o) + 2); cw = max(2, int(w / (cell * aniso[1]) * 2 ** o) + 2)
        g = rng.random((ch, cw)).astype(np.float32)
        z = ndi.zoom(g, (h / (ch - 1) * 1.02, w / (cw - 1) * 1.02), order=3)[:h, :w]
        acc += amp * z; tot += amp; amp *= 0.5
    acc /= tot
    return np.clip((acc - acc.mean()) / (acc.std() * 4 + 1e-6) + 0.5, 0, 1)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def lerp(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a + (b - a) * t


def srgb(c):
    return np.array(c, np.float32) / 255.0


# ---------- 글자면 그리기 (4배로 그린 뒤 줄임) ----------
def draw_face(key, w, h):
    k = 4; W, H = w * k, h * k
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    shape = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(shape)
    WHITE, BLACK, RED, GREEN = (236, 233, 222), (22, 22, 22), (176, 30, 32), (0, 104, 66)

    def font(path, size):
        return ImageFont.truetype(path, int(size))

    def ctext(y, txt, f, fill, x=None):
        bb = d.textbbox((0, 0), txt, font=f); tw = bb[2] - bb[0]
        d.text(((W - tw) / 2 - bb[0] if x is None else x, y - bb[1]), txt, font=f, fill=fill)

    def rrect(dr, box, r, fill):
        dr.rounded_rectangle(box, radius=r, fill=fill)

    if key == "stop":
        cx, cy, rr = W / 2, H / 2, W / 2 - 2
        oct_ = [(cx + rr * math.cos(math.radians(22.5 + 45 * i)), cy + rr * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        d.polygon(oct_, fill=WHITE); ds.polygon(oct_, fill=255)
        r2 = rr * 0.93
        d.polygon([(cx + r2 * math.cos(math.radians(22.5 + 45 * i)), cy + r2 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)], fill=RED)
        f = font(FONT_B, H * 0.36); ctext(H * 0.31, "STOP", f, WHITE)
        bg = RED
    elif key in ("speed", "nopark", "bus"):
        rrect(d, (0, 0, W - 1, H - 1), 26, BLACK if key == "speed" else WHITE)
        rrect(ds, (0, 0, W - 1, H - 1), 26, 255)
        if key == "speed":
            rrect(d, (12, 12, W - 13, H - 13), 18, WHITE)
            f = font(FONT_B, H * 0.16); ctext(H * 0.07, "SPEED", f, BLACK); ctext(H * 0.25, "LIMIT", f, BLACK)
            ctext(H * 0.45, "25", font(FONT_B, H * 0.44), BLACK)
        elif key == "nopark":
            rrect(d, (12, 12, W - 13, H - 13), 18, RED); rrect(d, (22, 22, W - 23, H - 23), 12, WHITE)
            f = font(FONT_B, H * 0.17); ctext(H * 0.08, "NO", f, RED); ctext(H * 0.27, "PARKING", font(FONT_B, H * 0.135), RED)
            ctext(H * 0.47, "ANY", font(FONT_B, H * 0.12), RED); ctext(H * 0.60, "TIME", font(FONT_B, H * 0.12), RED)
            y = H * 0.84; d.line((W * 0.2, y, W * 0.8, y), fill=RED, width=14)
            for sx, tip in ((W * 0.2, -1), (W * 0.8, 1)):
                d.polygon([(sx + tip * 40, y), (sx - tip * 10, y - 30), (sx - tip * 10, y + 30)], fill=RED)
        else:
            rrect(d, (12, 12, W - 13, H - 13), 18, (24, 70, 140))
            d.rectangle((12, H * 0.30, W - 13, H * 0.70), fill=WHITE)
            f = font(FONT_B, H * 0.13); ctext(H * 0.07, "BUS", f, WHITE); ctext(H * 0.17, "STOP", f, WHITE)
            # 버스 그림 (옆모습)
            bx0, by0, bx1, by1 = W * 0.16, H * 0.36, W * 0.84, H * 0.60
            rrect(d, (bx0, by0, bx1, by1 - 20), 30, BLACK)
            for i in range(4):
                wx = bx0 + 28 + i * (bx1 - bx0 - 56) / 4
                d.rectangle((wx, by0 + 24, wx + (bx1 - bx0 - 56) / 4 - 16, by0 + 100), fill=WHITE)
            for wx in (bx0 + 90, bx1 - 90):
                d.ellipse((wx - 44, by1 - 70, wx + 44, by1 + 18), fill=BLACK); d.ellipse((wx - 18, by1 - 44, wx + 18, by1 - 8), fill=WHITE)
            ctext(H * 0.76, "ROUTE 12", font(FONT_C, H * 0.10), WHITE)
        bg = WHITE
    elif key == "oneway":
        d.rectangle((0, 0, W - 1, H - 1), fill=BLACK); ds.rectangle((0, 0, W - 1, H - 1), fill=255)
        y0, y1 = H * 0.22, H * 0.78; xh = W * 0.80
        d.polygon([(W * 0.05, y0), (xh, y0), (xh, H * 0.08), (W * 0.96, H / 2), (xh, H * 0.92), (xh, y1), (W * 0.05, y1)], fill=WHITE)
        ctext(H * 0.27, "ONE WAY", font(FONT_B, H * 0.42), BLACK, x=W * 0.11)
        bg = BLACK
    else:   # 거리 이름판
        rrect(d, (0, 0, W - 1, H - 1), 14, GREEN); rrect(ds, (0, 0, W - 1, H - 1), 14, 255)
        rrect(d, (6, 6, W - 7, H - 7), 10, WHITE); rrect(d, (12, 12, W - 13, H - 13), 7, GREEN)
        name, num = ("OAK", "ST") if key == "blade_oak" else ("MAIN", "ST")
        f = font(FONT_C, H * 0.62); ctext(H * 0.18, name + " " + num, f, WHITE)
        d.text((W * 0.04, H * 0.22), "300" if key == "blade_oak" else "100", font=font(FONT_C, H * 0.26), fill=WHITE)
        bg = GREEN
    im = im.resize((w, h), Image.LANCZOS); shape = shape.resize((w, h), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255; m = np.asarray(shape, np.float32) / 255
    a = a * m[..., None] + srgb(bg) * (1 - m[..., None])          # 바깥은 바탕색으로 번짐 (가장자리 틈 방지)
    return a, m


def stamp_disc(arr, cx, cy, r, val, soft=1.0, mode="max"):
    h, w = arr.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    m = sstep(r + soft, r - soft, d)
    return m, d


def wear_face(key, base, shape):
    seed, fade, peel, nbul, sticker, bolts = SIGNS[key]
    h, w = base.shape[:2]; rng = np.random.default_rng(seed)
    c = base.copy(); hh = np.zeros((h, w), np.float32); rr = np.full((h, w), 0.42, np.float32); mm = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    big = fbm(h, w, 70, seed); mid = fbm(h, w, 22, seed + 1); fine = fbm(h, w, 6, seed + 2, oct=3)
    # 1) 햇빛 바램: 위·한쪽이 더 바램. 빨강은 분홍·주황 쪽, 나머지는 회백색 쪽
    sun = np.clip(fade * (0.55 + 0.6 * big + 0.25 * (1 - yy / h)), 0, 1)
    red = (c[..., 0] > c[..., 1] + 0.25).astype(np.float32)
    faded = c * 0.72 + srgb((222, 196, 178)) * 0.28
    faded_r = c * 0.55 + srgb((214, 120, 104)) * 0.45
    c = lerp(c, lerp(faded, faded_r, red), sun * 0.85)
    # 2) 시트 들뜸 (맨 알루미늄): 가장자리 거리 + 볼트 둘레 + 덩어리 노이즈, 경계는 각지게 (mid 섞어 들쭉날쭉)
    inside = shape > 0.5
    edist = ndi.distance_transform_edt(inside).astype(np.float32)
    bd = np.full((h, w), 1e9, np.float32)
    for (u, v) in bolts:
        bd = np.minimum(bd, np.sqrt((xx - u * w) ** 2 + (yy - v * h) ** 2))
    # 가장자리 들뜸은 몇 군데만 (낮은 주파수로 폭이 0~18 px 사이를 오감), 볼트 둘레는 작게, 가운데 덩어리는 peel 큰 것만
    ew = np.clip((fbm(h, w, 90, seed + 7, oct=2) - 0.5) * 50, 0, 16)
    score = (edist < ew + 3 * mid) * 1.0 + (1 - sstep(5, 13, bd)) * (0.55 + 0.4 * big) + sstep(0.84 - 0.3 * peel, 0.98 - 0.3 * peel, big * 0.7 + mid * 0.3) - 0.5
    score = np.where(inside, score, -1.0)
    score = ndi.median_filter(score, 3)
    bare = sstep(0.0, 0.035, score - 0.25 * (fine - 0.5))
    lift = sstep(-0.12, 0.0, score - 0.25 * (fine - 0.5)) * (1 - bare)   # 들뜬 시트 테두리 (밝고 살짝 높음)
    alu = srgb((150, 150, 146)) * (0.86 + 0.22 * fine[..., None]) * (0.9 + 0.12 * mid[..., None])
    alu = lerp(alu, srgb((112, 114, 112)), sstep(0.55, 0.8, mid) * 0.6)    # 산화 얼룩
    c = lerp(c, np.clip(c * 1.12 + 0.05, 0, 1), lift * 0.6)
    c = lerp(c, alu, bare)
    hh += lift * 0.25 - bare * 0.35
    rr = rr * (1 - bare) + 0.55 * bare; mm = mm * (1 - bare) + 0.75 * bare
    # 3) 때: 아래·가장자리 + 세로 흐름 (위에서 빗물)
    streak = fbm(h, w, 30, seed + 3, oct=3, aniso=(5.0, 0.6))
    grime = np.clip(0.15 + 0.45 * (yy / h) ** 1.6 + 0.3 * (1 - sstep(0, 14, edist)) + 0.22 * sstep(0.62, 0.85, streak) - 0.25 * big, 0, 1) * 0.5
    c = c * (1 - grime[..., None] * 0.45) + srgb((70, 58, 42)) * grime[..., None] * 0.18
    rr += grime * 0.25
    # 4) 볼트 구멍 녹물 (아래로만): 볼트 쇠가 녹슬어 흘러내림
    for (u, v) in bolts:
        bx, by = u * w, v * h
        length = h * rng.uniform(0.18, 0.42)
        t = np.clip((yy - by) / length, 0, 1)
        width = 3.0 + 5.0 * t + 2.0 * fine
        wob = (mid - 0.5) * 6 * t
        ms = sstep(width, width * 0.3, np.abs(xx - bx - wob)) * (yy > by - 2) * (1 - t) ** 1.3
        ms *= 0.55 + 0.6 * streak
        ms = np.clip(ms, 0, 1) * 0.85
        c = lerp(c, srgb((122, 62, 30)) * (0.75 + 0.4 * fine[..., None]), ms)
        rr += ms * 0.35
        # 볼트 자리 (구멍 + 와셔 그늘)
        m, dd = stamp_disc(c, bx, by, 6.5, 1)
        c = lerp(c, srgb((40, 36, 32)), m * 0.8); hh -= m * 0.3
    # 5) 스티커 잔해 (찢겨 일부만 남음)
    if sticker:
        sw, sh = rng.uniform(0.28, 0.4) * w, rng.uniform(0.09, 0.14) * h
        sx, sy = rng.uniform(0.1, 0.9 - sw / w) * w, rng.uniform(0.55, 0.85) * h
        ang = rng.uniform(-0.25, 0.25)
        lx = (xx - sx - sw / 2) * math.cos(ang) + (yy - sy - sh / 2) * math.sin(ang)
        ly = -(xx - sx - sw / 2) * math.sin(ang) + (yy - sy - sh / 2) * math.cos(ang)
        box = sstep(1.5, -0.5, np.maximum(np.abs(lx) - sw / 2, np.abs(ly) - sh / 2))
        torn = sstep(0.42, 0.47, fbm(h, w, 14, seed + 5) + 0.15 * (lx / sw))
        st = box * torn * inside
        paper = srgb(rng.choice([(214, 206, 178), (226, 196, 86), (200, 205, 200)]))
        paper = paper * (0.8 + 0.25 * mid[..., None])
        # 글자 대신 바랜 띠 두 줄 (읽히지 않게)
        band = (sstep(0.2, 0.0, np.abs(ly / sh + 0.15) - 0.12) + sstep(0.2, 0.0, np.abs(ly / sh - 0.2) - 0.06)) * 0.35
        paper = lerp(paper, srgb((60, 60, 70)), np.clip(band, 0, 1) * torn)
        glue = box * (1 - torn) * sstep(0.35, 0.42, fbm(h, w, 8, seed + 6)) * inside
        c = lerp(c, paper, st); c = lerp(c, srgb((150, 140, 120)), glue * 0.5)
        hh += st * 0.08; rr = rr * (1 - st) + 0.85 * st; mm *= (1 - st)
    # 6) 총알 자국: 움푹(노멀), 가운데 어두운 구멍, 맨 금속 고리, 시트 갈라짐 몇 가닥
    for i in range(nbul):
        bx = rng.uniform(0.2, 0.8) * w; by = rng.uniform(0.2, 0.8) * h
        d = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
        dent = np.exp(-(d / 10.0) ** 2)
        hh -= dent * 1.6
        ring = sstep(7.5, 4.5, d) * (1 - sstep(3.2, 2.0, d))
        ang = np.arctan2(yy - by, xx - bx)
        spikes = np.zeros_like(d)
        for _ in range(rng.integers(3, 6)):
            a0 = rng.uniform(-math.pi, math.pi); L = rng.uniform(8, 16)
            da = np.abs(np.angle(np.exp(1j * (ang - a0))))
            spikes = np.maximum(spikes, sstep(0.12, 0.02, da) * sstep(L, L * 0.6, d) * (d > 4))
        bare_b = np.clip(ring + spikes * 0.8, 0, 1)
        c = lerp(c, srgb((168, 168, 162)), bare_b)
        hole = sstep(2.6, 1.6, d)
        c = lerp(c, srgb((8, 8, 8)), hole)
        rr = rr * (1 - bare_b) + 0.4 * bare_b; mm = mm * (1 - bare_b) + 0.8 * bare_b
        mm *= (1 - hole); rr = rr * (1 - hole) + 0.9 * hole
    hh += (fine - 0.5) * 0.04
    return np.clip(c, 0, 1), hh, np.clip(rr, 0, 1), np.clip(mm, 0, 1)


def put(key, c, h_, r_, m_):
    x, y, w, h = R[key]
    col[y:y + h, x:x + w] = c; hgt[y:y + h, x:x + w] = h_; rgh[y:y + h, x:x + w] = r_; met[y:y + h, x:x + w] = m_


def sign_back():
    x, y, w, h = R["back"]; rng = np.random.default_rng(31)
    big = fbm(h, w, 60, 31); mid = fbm(h, w, 18, 32); fine = fbm(h, w, 5, 33, oct=3)
    streak = fbm(h, w, 25, 34, oct=3, aniso=(5.0, 0.6))
    c = srgb((142, 143, 140)) * (0.85 + 0.2 * fine[..., None]) * (0.88 + 0.16 * big[..., None])
    c = lerp(c, srgb((104, 106, 103)), sstep(0.55, 0.78, mid) * 0.7)          # 산화 얼룩
    c = lerp(c, srgb((76, 66, 50)), sstep(0.6, 0.85, streak) * 0.18)          # 빗물 때
    # 공공 표시 스텐실 (작게, 바램)
    im = Image.new("L", (w * 4, h * 4), 0); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_C, 64)
    d.text((70, 620), "PUBLIC WORKS", font=f, fill=255); d.text((70, 700), "DEPT  07-14", font=f, fill=255)
    st = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255 * sstep(0.3, 0.5, fbm(h, w, 10, 35))
    c = lerp(c, srgb((40, 40, 40)), st * 0.6)
    r = 0.5 + 0.2 * mid + 0.15 * sstep(0.55, 0.75, streak); m = 0.75 - 0.3 * sstep(0.55, 0.78, mid)
    put("back", np.clip(c, 0, 1), (fine - 0.5) * 0.05, r, m)


def lens(key, tint, broken=False):
    x, y, w, h = R[key]; rng = np.random.default_rng(hash(key) % 1000)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx = cy = w / 2
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (w / 2)
    fine = fbm(h, w, 6, 41 + len(key), oct=3); mid = fbm(h, w, 20, 42 + len(key))
    # 꺼진 렌즈: 진한 색유리 + 프레넬 동심원 + 먼지막(아래쪽 더), 가장자리 고무 테
    c = srgb(tint) * (0.55 + 0.45 * (1 - d[..., None] ** 2))
    rings = 0.5 + 0.5 * np.sin(d * 46)
    c = c * (0.9 + 0.1 * rings[..., None])
    dust = np.clip(0.25 + 0.4 * (yy / h) + 0.4 * mid - 0.2, 0, 1) * 0.55
    c = lerp(c, srgb((118, 108, 92)), dust)
    hh = rings * 0.05 + (1 - d ** 2) * 0.3
    r = 0.12 + dust * 0.6; m = np.zeros_like(d)
    rim = sstep(0.9, 0.96, d)
    c = lerp(c, srgb((20, 20, 20)), rim); r = r * (1 - rim) + 0.8 * rim; hh = hh * (1 - rim) + 0.5 * rim
    if broken:   # 깨짐: 가운데가 비어 어두운 속, 남은 유리 조각 (각진 쐐기)
        ang = np.arctan2(yy - cy, xx - cx)
        rad = np.full_like(d, 0.55)
        for _ in range(9):
            a0 = rng.uniform(-math.pi, math.pi); da = np.abs(np.angle(np.exp(1j * (ang - a0))))
            rad = np.minimum(rad, 0.25 + da * rng.uniform(0.9, 2.2))
        rad = np.maximum(rad, 0.35)
        hole = (d < rad).astype(np.float32) * (1 - rim)
        hole = ndi.gaussian_filter(hole, 0.6)
        inner = srgb((14, 12, 10)) * (0.7 + 0.5 * fine[..., None])
        c = lerp(c, inner, hole); r = r * (1 - hole) + 0.9 * hole; hh = hh * (1 - hole) - 0.6 * hole
        crack = sstep(0.03, 0.0, np.abs(np.sin(ang * 5 + d * 3)) * d) * (1 - hole) * (1 - rim)
        c = lerp(c, srgb((150, 150, 140)), crack * 0.6)
    put(key, np.clip(c, 0, 1), hh, np.clip(r, 0, 1), m)


def visor():
    x, y, w, h = R["visor"]
    big = fbm(h, w, 40, 51); fine = fbm(h, w, 5, 52, oct=3)
    c = srgb((26, 27, 25)) * (0.8 + 0.4 * fine[..., None])
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    ru = sstep(0.7, 0.85, big * 0.6 + fine * 0.4) * (0.4 + 0.6 * (yy / h))            # 아래 가장자리 쪽 작은 녹
    c = lerp(c, srgb((84, 60, 40)), ru * 0.55)
    put("visor", np.clip(c, 0, 1), (fine - 0.5) * 0.1, 0.7 + 0.2 * big, 0.1 + 0.3 * ru)


def hydrant():
    x, y, w, h = R["hydrant"]
    def ld(n, srgbmode):
        im = Image.open(SRC + n).convert("RGB").resize((w, h), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255
    c = ld("Hydrant_Color.png", True)
    col[y:y + h, x:x + w] = c
    rgh[y:y + h, x:x + w] = ld("Hydrant_Roughness.png", False)[..., 0]
    met[y:y + h, x:x + w] = ld("Hydrant_Metalness.png", False)[..., 0]
    return ld("Hydrant_Normal.png", False)


def main():
    for key in SIGNS:
        x, y, w, h = R[key]
        base, shape = draw_face(key, w, h)
        put(key, *wear_face(key, base, shape))
    sign_back()
    lens("lens_r", (92, 14, 10)); lens("lens_y", (104, 64, 10)); lens("lens_g", (14, 70, 54)); lens("lens_b", (92, 14, 10), broken=True)
    visor()
    hn = hydrant() if os.path.exists(SRC + "Hydrant_Color.png") else None
    # 높이 → 노멀 (OpenGL: 초록 = 위)
    gy, gx = np.gradient(ndi.gaussian_filter(hgt, 0.7))
    k = 2.2
    n = np.dstack([-gx * k, gy * k, np.ones_like(hgt)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    nrm = n * 0.5 + 0.5
    if hn is not None:
        x, y, w, h = R["hydrant"]; nrm[y:y + h, x:x + w] = hn
    save = lambda a, nm: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT + nm)
    save(col, "Kit9_Color.png"); save(nrm, "Kit9_Normal.png"); save(rgh, "Kit9_Roughness.png"); save(met, "Kit9_Metalness.png")
    json.dump({"size": S, "pps": PPS, "rects": R}, open(OUT + "kit9_atlas.json", "w"), indent=1)
    Image.fromarray((col * 255).astype(np.uint8)).convert("RGB").save(OUT + "prev9_atlas.jpg", quality=90)
    print("ATLAS ok", "hydrant" if hn is not None else "no-hydrant")


if __name__ == "__main__":
    main()
