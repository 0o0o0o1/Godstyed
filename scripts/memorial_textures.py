# 0-16 성당 앞 추모 쉼터 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/memorial/<재질>_*.png
#   python scripts/memorial_textures.py [재질...]
# 맵 것 그대로 쓰는 재질 (여기서 안 구움):
#   stone·mortar = 성당 CH_stone SA Clone (mortar 는 SA.Color 0.7), cap = CH_trim SA Clone,
#   pave = Concrete + MV Sidewalk_Worn (보도와 같음), wood = WoodPlanks + MV Shop_Wood_Boards (CH_wood 색),
#   iron·rust = Metal (rust = CH_metal 색), soil = Ground. wax·glass·string·pin·ash·stem·frame = 색만.
# 아틀라스 (scripts/memorial_build.py plate(): 칸 i = cell % cu, j = cell // cu, v=0 이 이미지 아래):
#   photo 4×4, paper 4×4 (256 px 칸), cloth 4×2 (256×512 칸). 칸 안 그림은 위쪽 = 판 위쪽.
#   cloth 는 갓돌에 늘어뜨린 띠(planar UV 4 스터드)도 같이 씀 → 세로 줄(열)마다 같은 색 계열이라 띠가 칸 경계를 넘어도 색이 안 바뀜.
# 나머지 (planar UV): tarp 8 스터드, plush·plush2·wrap·flower 4 스터드 타일 (곰인형 ~0.6 스터드 → 털 결은 아주 잘게).
# 사진·쪽지는 얼굴·읽히는 글자 없음 (실루엣·풍경, 손글씨 줄 느낌만).
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import office_textures as ot  # noqa: E402
from office_textures import N, noise, fbm, smooth, mix, fill, spots, save, blur  # noqa: E402

ot.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "memorial")


def norm(col, tgt):
    col = np.clip(col, 0, None)
    return col * (np.array(tgt) / np.maximum(col.reshape(-1, 3).mean(0), 1e-4))


def arr(im):
    return np.asarray(im, dtype=float) / 255.0


def sub(a, y0, y1, x0, x1):
    return a[y0:y1, x0:x1]


def cell_box(i, j, cu, cv):
    """칸 (i, j) → 픽셀 (x0, y0, x1, y1). j=0 이 이미지 아래 (UV v=0)."""
    w, h = N // cu, N // cv
    return i * w, (cv - 1 - j) * h, (i + 1) * w, (cv - j) * h


# ---------- 사진 아틀라스 (바랜 사진, 흰 테두리, 실루엣·풍경) ----------
def _photo_scene(rng, w, h):
    S = 2
    W, H = w * S, h * S
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    kind = rng.choice(["beach", "field", "field", "house", "people", "people", "tree", "city", "dog"])
    sky_top = np.array(rng.choice([(150, 180, 205), (205, 185, 160), (170, 190, 200), (215, 200, 175)]))
    sky_bot = sky_top * 0.6 + np.array((235, 225, 210)) * 0.4
    hz = int(H * rng.uniform(0.45, 0.65))
    for y in range(H):
        t = min(y / max(hz, 1), 1.0)
        c = sky_top * (1 - t) + sky_bot * t
        d.line([(0, y), (W, y)], fill=tuple(int(v) for v in c))
    if kind == "beach":
        d.rectangle([0, hz, W, hz + H * 0.12], fill=(70, 110, 140))
        d.rectangle([0, hz + H * 0.12, W, H], fill=(205, 190, 155))
    elif kind in ("city",):
        x = 0
        while x < W:
            bw = rng.integers(W // 12, W // 5); bh = rng.integers(H // 8, H // 2)
            g = int(rng.integers(80, 130)); d.rectangle([x, hz - bh, x + bw, H], fill=(g, g - 4, g - 8)); x += bw + rng.integers(0, 6)
        d.rectangle([0, hz + H * 0.15, W, H], fill=(95, 92, 88))
    else:
        g = np.array(rng.choice([(95, 120, 70), (120, 130, 80), (110, 115, 75)]))
        pts = [(0, hz)] + [(x, hz - rng.uniform(0, H * 0.08)) for x in np.linspace(0, W, 7)] + [(W, hz)]
        d.polygon([(0, H)] + pts + [(W, H)], fill=tuple(int(v) for v in g * 0.8))
        d.rectangle([0, hz, W, H], fill=tuple(int(v) for v in g))
    if kind == "house":
        hx = rng.uniform(0.25, 0.6) * W; hw, hh = W * 0.3, H * 0.22
        wc = tuple(int(v) for v in rng.choice([(200, 190, 170), (170, 110, 90), (220, 215, 200)]))
        d.rectangle([hx, hz - hh, hx + hw, hz + H * 0.05], fill=wc)
        d.polygon([(hx - W * 0.03, hz - hh), (hx + hw / 2, hz - hh - H * 0.14), (hx + hw + W * 0.03, hz - hh)], fill=(110, 60, 50))
        d.rectangle([hx + hw * 0.4, hz - hh * 0.5, hx + hw * 0.6, hz + H * 0.05], fill=(80, 60, 45))
    if kind in ("tree", "field", "house"):
        for _ in range(int(rng.integers(1, 3))):
            tx = rng.uniform(0.1, 0.9) * W; th = H * rng.uniform(0.2, 0.35)
            d.rectangle([tx - W * 0.012, hz - th * 0.4, tx + W * 0.012, hz + 4], fill=(60, 45, 35))
            r = th * 0.35
            d.ellipse([tx - r, hz - th - r * 0.3, tx + r, hz - th * 0.35], fill=(55, 80, 45))
    if kind in ("people", "beach", "field", "city", "dog"):
        n = int(rng.integers(1, 4)) if kind != "dog" else 1
        base = hz + H * rng.uniform(0.15, 0.3)
        cx = W * rng.uniform(0.3, 0.7)
        for k in range(n):
            ph = H * rng.uniform(0.35, 0.5) * (0.6 if rng.random() < 0.3 else 1.0)    # 아이 / 어른
            px = cx + (k - (n - 1) / 2) * W * 0.17
            col = tuple(int(v) for v in rng.choice([(60, 55, 60), (90, 60, 50), (50, 60, 85), (120, 40, 40), (170, 160, 140)]))
            hr = ph * 0.11
            d.ellipse([px - hr, base - ph, px + hr, base - ph + 2 * hr], fill=(70, 55, 45))           # 머리 (뒤통수/역광, 얼굴 없음)
            d.rounded_rectangle([px - ph * 0.15, base - ph + 2 * hr, px + ph * 0.15, base - ph * 0.42], radius=int(ph * 0.06), fill=col)
            d.rectangle([px - ph * 0.12, base - ph * 0.45, px + ph * 0.12, base], fill=(50, 50, 55))
        if kind == "dog":
            d.ellipse([cx + W * 0.15, base - H * 0.12, cx + W * 0.32, base - H * 0.03], fill=(120, 85, 55))
            d.ellipse([cx + W * 0.29, base - H * 0.16, cx + W * 0.36, base - H * 0.08], fill=(120, 85, 55))
    im = im.filter(ImageFilter.GaussianBlur(S * 1.6)).resize((w, h), Image.LANCZOS)
    return arr(im)


def photo():
    rng = np.random.default_rng(1601)
    col = np.zeros((N, N, 3)); h = np.full((N, N), 0.5); rough = np.zeros((N, N))
    grain = noise(0.7, rng=rng); stain_n = fbm(40, 4, rng=rng); scr_n = noise(0.6, aniso=(1.0, 30.0), rng=rng)
    for j in range(4):
        for i in range(4):
            x0, y0, x1, y1 = cell_box(i, j, 4, 4); w, hh = x1 - x0, y1 - y0
            b = int(w * rng.uniform(0.06, 0.1))                                           # 흰 테두리
            bw = rng.random() < 0.35                                                     # 흑백 사진
            sc = _photo_scene(rng, w - 2 * b, hh - 2 * b)
            if bw:
                sc = sc.mean(-1, keepdims=True) * np.array((1.0, 0.97, 0.9))
            cast = np.array(rng.choice([(1.05, 0.95, 0.78), (1.0, 0.92, 0.85), (0.95, 0.98, 0.9)]))   # 바랜 색 (노랑·자홍 빠짐)
            sc = (sc * 0.75 + 0.25 * 0.72) * cast
            yy, xx = np.mgrid[0:hh - 2 * b, 0:w - 2 * b]
            vg = 1 - 0.25 * (((xx / (w - 2 * b) - 0.5) ** 2 + (yy / (hh - 2 * b) - 0.5) ** 2) * 2)
            sc *= vg[..., None]
            c = np.ones((hh, w, 3)) * np.array(rng.choice([(0.9, 0.88, 0.82), (0.86, 0.83, 0.74)]))
            c[b:hh - b, b:w - b] = sc
            col[y0:y1, x0:x1] = c
            rough[y0:y1, x0:x1] = 0.35
            rough[y0:y0 + b, x0:x1] = rough[y1 - b:y1, x0:x1] = 0.7
            rough[y0:y1, x0:x0 + b] = rough[y0:y1, x1 - b:x1] = 0.7
    # 비·햇볕: 물 얼룩 테두리, 잔 흠집, 먼지, 모서리 접힘 그늘
    st = smooth(0.55, 0.6, stain_n) - smooth(0.6, 0.66, stain_n)
    col = mix(col, col * np.array((0.82, 0.74, 0.6)), 0.3 * np.clip(st, 0, 1))
    col = mix(col, fill((225, 215, 195)), 0.15 * smooth(0.65, 0.88, stain_n))      # 물 먹어 하얗게 뜬 곳
    scr = smooth(0.93, 0.97, scr_n) * smooth(0.5, 0.7, noise(40, rng=rng))
    col = mix(col, fill((230, 228, 220)), 0.5 * scr)
    col *= (0.96 + 0.06 * grain)[..., None]
    h += 0.04 * smooth(0.5, 0.7, stain_n) - 0.05 * scr
    rough = rough + 0.35 * smooth(0.55, 0.8, stain_n) + 0.2 * scr
    save("photo", col, h, rough, 1.5)


# ---------- 쪽지 아틀라스 (젖고 바랜 종이, 손글씨 줄 느낌만) ----------
def _scribble(d, rng, x0, x1, y, amp, color, width):
    pts = []; x = x0
    while x < x1:
        pts.append((x, y + amp * np.sin(x * rng.uniform(0.25, 0.6)) + rng.uniform(-amp, amp) * 0.6))
        x += rng.uniform(1.5, 3.0)
        if rng.random() < 0.07:                                                          # 낱말 사이 띄움
            if len(pts) > 1:
                d.line(pts, fill=color, width=width)
            pts = []; x += rng.uniform(4, 9)
    if len(pts) > 1:
        d.line(pts, fill=color, width=width)


def paper():
    rng = np.random.default_rng(1602)
    S = 2
    big = Image.new("RGB", (N * S, N * S), (0, 0, 0)); d = ImageDraw.Draw(big)
    for j in range(4):
        for i in range(4):
            x0, y0, x1, y1 = [v * S for v in cell_box(i, j, 4, 4)]
            w, hh = x1 - x0, y1 - y0
            pc = tuple(int(v) for v in rng.choice([(226, 220, 200), (232, 228, 215), (214, 204, 170), (225, 205, 195), (205, 215, 225)]))
            d.rectangle([x0, y0, x1, y1], fill=pc)
            lined = rng.random() < 0.5
            if lined:
                for y in np.arange(y0 + hh * 0.12, y1 - hh * 0.05, hh * 0.075):
                    d.line([(x0, y), (x1, y)], fill=(150, 170, 200), width=1)
                d.line([(x0 + w * 0.12, y0), (x0 + w * 0.12, y1)], fill=(210, 140, 140), width=1)
            ink = tuple(int(v) for v in rng.choice([(30, 40, 90), (25, 25, 30), (40, 30, 70), (120, 30, 30)]))
            fs = hh * rng.uniform(0.055, 0.08)
            nl = int(rng.integers(3, 10))
            y = y0 + hh * rng.uniform(0.15, 0.22)
            for k in range(nl):
                xa = x0 + w * (0.16 if lined else 0.1) + (w * 0.1 if k == 0 else 0)
                xb = x0 + w * rng.uniform(0.55, 0.9)
                _scribble(d, rng, xa, xb, y, fs * 0.3, ink, max(1, int(S * 1.3)))
                y += fs * rng.uniform(1.3, 1.6)
                if y > y1 - hh * 0.1:
                    break
            if rng.random() < 0.4:                                                       # 하트·꽃 낙서 대신 서명 같은 굵은 줄
                _scribble(d, rng, x0 + w * 0.5, x0 + w * 0.85, y1 - hh * 0.12, fs * 0.5, ink, max(1, int(S * 1.8)))
    im = big.filter(ImageFilter.GaussianBlur(S * 0.7)).resize((N, N), Image.LANCZOS)
    col = arr(im)
    # 잉크 번짐 (젖음)
    wet = smooth(0.45, 0.8, fbm(70, 4, rng=rng))
    col = mix(col, blur(col, 2.5), wet)
    # 접힌 자국 (칸마다 가로·세로 한두 줄)
    crease = np.zeros((N, N))
    for j in range(4):
        for i in range(4):
            x0, y0, x1, y1 = cell_box(i, j, 4, 4)
            if rng.random() < 0.7:
                yc = int(y0 + (y1 - y0) * rng.uniform(0.3, 0.7)); crease[yc - 1:yc + 2, x0:x1] = 1
            if rng.random() < 0.5:
                xc = int(x0 + (x1 - x0) * rng.uniform(0.3, 0.7)); crease[y0:y1, xc - 1:xc + 2] = 1
    crease = blur(crease, 1.2) * 1.6
    n1 = fbm(90, 4, rng=rng)
    tide = np.clip(smooth(0.5, 0.55, n1) - smooth(0.55, 0.62, n1), 0, 1)                 # 물 자국 테두리
    col = mix(col, col * np.array((0.8, 0.72, 0.55)), 0.25 * tide)
    col = mix(col, col * np.array((0.88, 0.84, 0.72)), 0.3 * smooth(0.5, 0.8, n1))       # 누렇게
    col = mix(col, fill((110, 100, 85)), 0.15 * smooth(0.6, 0.9, fbm(30, 3, rng=rng)))   # 흙먼지
    col *= (1 - 0.1 * np.clip(crease, 0, 1))[..., None]
    fib = noise(0.8, rng=rng)
    col *= (0.97 + 0.05 * fib)[..., None]
    h = 0.5 + 0.03 * fib - 0.15 * np.clip(crease, 0, 1) + 0.06 * smooth(0.5, 0.8, n1) * noise(8, rng=rng)
    rough = 0.82 - 0.2 * wet + 0.05 * fib
    save("paper", col, h, rough, 2.0)


# ---------- 천 아틀라스 4×2 (열마다 색 계열: 노랑, 하양, 검정, 노랑) ----------
def cloth():
    rng = np.random.default_rng(1603)
    yy, xx = np.mgrid[0:N, 0:N]
    weave = 0.5 + 0.25 * np.sin(xx * np.pi / 2.0) * np.sign(np.sin(yy * np.pi / 4.0)) + 0.25 * np.sin(yy * np.pi / 2.0)
    weave = blur(weave, 0.6)
    fam = [(214, 175, 55), (222, 218, 205), (38, 36, 38), (200, 160, 50)]
    col = np.zeros((N, N, 3))
    for i in range(4):
        x0 = i * N // 4; x1 = (i + 1) * N // 4
        for j in range(2):
            c = np.array(fam[i], float)
            c = c * rng.uniform(0.9, 1.06)
            y0, y1 = (1 - j) * N // 2, (2 - j) * N // 2
            col[y0:y1, x0:x1] = c / 255.0
    fade = smooth(0.35, 0.85, fbm(120, 4, rng=rng))
    col = mix(col, fill((190, 184, 170)), 0.28 * fade)                                  # 햇볕에 바램 (검정은 회갈색으로)
    dirt = smooth(0.45, 0.85, fbm(80, 4, rng=rng))
    col = mix(col, fill((92, 82, 66)), 0.25 * dirt)
    run = smooth(0.6, 0.9, noise(2.0, aniso=(1.0, 25.0), rng=rng)) * smooth(0.5, 0.8, noise(60, rng=rng))   # 빗물 흘러내린 줄
    col = mix(col, col * 0.75, 0.4 * run)
    col *= (0.88 + 0.2 * weave)[..., None]
    h = 0.5 + 0.12 * weave
    rough = 0.88 + 0.05 * weave
    save("cloth", col, h, rough, 3.0)


# ---------- 방수포 (바랜 파란 방수포, 얼룩) — 8 스터드 타일 ----------
def tarp():
    rng = np.random.default_rng(1604)
    yy, xx = np.mgrid[0:N, 0:N]
    p = 6.0                                                                             # 짜임 6 px
    weave = 0.5 + 0.3 * np.sign(np.sin(xx * np.pi / p)) * np.sign(np.sin(yy * np.pi / p)) * 0.5 + 0.2 * np.sin(xx * 2 * np.pi / p)
    weave = blur(weave, 1.0)
    col = fill((52, 92, 140)) * (0.9 + 0.12 * fbm(150, 4, rng=rng))[..., None]
    fade = smooth(0.3, 0.85, fbm(260, 4, rng=rng))
    col = mix(col, fill((140, 160, 175)), 0.45 * fade)                                  # 바래서 희뿌연 파랑
    st = fbm(110, 5, rng=rng)
    ring = np.clip(smooth(0.55, 0.6, st) - smooth(0.6, 0.68, st), 0, 1)
    col = mix(col, fill((80, 72, 58)), 0.45 * ring + 0.25 * smooth(0.62, 0.85, st))    # 고인 물 얼룩
    mold = spots(rng, 220, 1.0, 3.5) * smooth(0.55, 0.75, noise(70, rng=rng))
    col = mix(col, fill((40, 42, 34)), 0.7 * np.clip(blur(mold, 1.2) * 1.5, 0, 1))
    wr = noise(25, aniso=(1.0, 4.0), rng=rng)                                           # 주름
    col *= (0.92 + 0.14 * wr)[..., None]
    col *= (0.93 + 0.1 * weave)[..., None]
    h = 0.5 + 0.06 * weave + 0.25 * wr
    rough = 0.55 + 0.25 * fade + 0.2 * smooth(0.6, 0.85, st) + 0.05 * weave
    save("tarp", col, h, rough, 3.0)


# ---------- 인형 털 (4 스터드 타일, 털 결 아주 잘게) ----------
def _fur(rng):
    f = np.zeros((N, N))
    for ang in (0.0, 0.6, 1.2, 2.0, 2.6):
        a = noise(0.6, aniso=(1.0 + 14 * abs(np.cos(ang)), 1.0 + 14 * abs(np.sin(ang))), rng=rng)
        f += a
    f /= 5
    clump = fbm(12, 3, rng=rng)
    return np.clip((f - f.mean()) * 3 + 0.5, 0, 1), clump


def _plush(name, base, tgt, seed):
    rng = np.random.default_rng(seed)
    fur, clump = _fur(rng)
    col = fill(base) * (0.75 + 0.45 * fur)[..., None] * (0.9 + 0.2 * clump)[..., None]
    wet = smooth(0.5, 0.8, fbm(60, 4, rng=rng))                                         # 비 맞아 뭉침·때
    col = mix(col, col * np.array((0.7, 0.66, 0.58)), 0.5 * wet)
    col = mix(col, fill((95, 88, 74)), 0.2 * smooth(0.55, 0.9, fbm(35, 3, rng=rng)))
    h = 0.5 + 0.25 * fur + 0.15 * clump - 0.1 * wet
    rough = 0.95 - 0.05 * fur
    save(name, norm(col, tgt), h, rough, 3.5)


def plush():
    _plush("plush", (150, 108, 72), (0.5, 0.37, 0.25), 1605)


def plush2():
    _plush("plush2", (225, 215, 200), (0.74, 0.7, 0.64), 1606)


# ---------- 꽃 포장지 (바랜 비닐, 구김 + 옅은 무늬) ----------
def wrap():
    rng = np.random.default_rng(1607)
    cr = np.zeros((N, N))
    for k in range(4):                                                                  # 구김 = 날카로운 접힘선 여러 겹
        n = noise(40 / (k + 1), rng=rng)
        cr += np.abs(n - 0.5) * (0.6 ** k)
    cr = 1 - cr / cr.max()
    yy, xx = np.mgrid[0:N, 0:N]
    dots = (np.sin(xx * 2 * np.pi / 64) * np.sin(yy * 2 * np.pi / 64) > 0.6).astype(float)    # 옅은 물방울 무늬 (인쇄)
    dots = blur(dots, 1.5)
    tint = np.where(((xx // 256 + yy // 256) % 2)[..., None] == 0, np.array((0.86, 0.78, 0.8)), np.array((0.84, 0.82, 0.72)))
    col = tint * (0.85 + 0.2 * cr)[..., None]
    col = mix(col, col * np.array((0.85, 0.6, 0.65)), 0.35 * dots)
    col = mix(col, fill((150, 138, 112)), 0.3 * smooth(0.5, 0.85, fbm(90, 4, rng=rng)))     # 누렇게 바램·흙
    h = 0.5 + 0.35 * cr
    rough = 0.3 + 0.25 * smooth(0.5, 0.85, fbm(90, 4, rng=rng)) + 0.1 * (1 - cr)
    save("wrap", norm(col, (0.74, 0.69, 0.63)), h, rough, 5.0)


# ---------- 시든 꽃 (갈색·검붉은 꽃잎 덩이) ----------
def flower():
    rng = np.random.default_rng(1608)
    pet = np.zeros((N, N))
    for k in range(3):                                                                  # 꽃잎 = 겹친 둥근 점 (여러 크기)
        pet = np.maximum(pet, spots(rng, 500 // (k + 1), 6 + 8 * k, 12 + 12 * k) * (0.6 + 0.2 * k))
    edge = np.clip(pet - blur(pet, 2.0), 0, 1) * 3
    wr = fbm(6, 4, rng=rng)
    hue = smooth(0.3, 0.7, fbm(50, 3, rng=rng))
    c1, c2, c3 = np.array((0.36, 0.1, 0.12)), np.array((0.42, 0.28, 0.16)), np.array((0.22, 0.08, 0.1))
    col = c1 * (1 - hue)[..., None] + c2 * hue[..., None]
    col = mix(col, c3[None, None, :] * np.ones((N, N, 3)), 0.5 * np.clip(edge, 0, 1))     # 꽃잎 끝 검게 마름
    col *= (0.75 + 0.45 * wr)[..., None]
    col = mix(col, fill((120, 105, 80)), 0.2 * smooth(0.6, 0.9, fbm(30, 3, rng=rng)))     # 마른 갈색 반점
    h = 0.5 + 0.3 * pet + 0.2 * wr - 0.15 * np.clip(edge, 0, 1)
    rough = 0.85 - 0.1 * wr
    save("flower", norm(col, (0.36, 0.17, 0.15)), h, rough, 4.0)


ALL = ["photo", "paper", "cloth", "tarp", "plush", "plush2", "wrap", "flower"]

if __name__ == "__main__":
    for nm in sys.argv[1:] or ALL:
        globals()[nm]()
