# 출석 7일차("best") 전용 그림 2장 (2026-12-24 사용자: "2·5일차랑 똑같아 크기만 다르고 제대로 만들어줘").
#   attendance_banner.png : 아래가 뾰족한 핏빛 깃발 + 돋을새김 금테 + 칼날 관 + 불씨 보석. 색까지 칠한 그림이라 ImageColor3 는 흰색(받은 뒤에만 어둡게)
#   attendance_rays.png   : 아이콘 뒤에서 천천히 도는 칼날 빛살 (흰색, 색은 코드가)
# 실행: python scripts/ui/attendance_best.py -> exports/ui/
# 올리기: python scripts/upload_images.py AttendanceUI exports/ui/attendance_banner.png exports/ui/attendance_rays.png
# 자리: 칸 CARD_W x CARD_H (AttendanceController STYLES.best) 둘레로 MX·MY 만큼 여백을 둔 그림. 코드의 BANNER_MARGIN 과 같아야 한다
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "ui")
CARD_W, CARD_H = 150, 264
MX, MY = 16, 28
PX = 3   # 설계 1 = 그림 3px
SS = 2   # 크게 그려 줄이는 배수
K = PX * SS
W, H = (CARD_W + MX * 2) * K, (CARD_H + MY * 2) * K
rng = np.random.default_rng(7)
MID = CARD_W / 2


def noise(cell):
    g = rng.random((H // cell + 3, W // cell + 3))
    im = Image.fromarray((g * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255


def poly(*shapes, holes=()):
    """칸 왼쪽 위가 (0,0) 인 설계 좌표 → 0..1 마스크"""
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for pts in shapes:
        d.polygon([((x + MX) * K, (y + MY) * K) for x, y in pts], fill=255)
    for pts in holes:
        d.polygon([((x + MX) * K, (y + MY) * K) for x, y in pts], fill=0)
    return np.asarray(im, np.float32) / 255


def both(pts):
    """왼쪽 반을 오른쪽에도"""
    return [pts, [(CARD_W - x, y) for x, y in pts]]


def wobble(m, amount=0.7, cell=16):
    """손으로 두드려 만든 것처럼 가장자리를 조금 흔든다"""
    dx, dy = ((noise(cell * K) - 0.5) * 2 * amount * K for _ in range(2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return nd.map_coordinates(m, [yy + dy, xx + dx], order=1, mode="nearest")


def smooth(m, r):
    return nd.gaussian_filter(m, r * K)


def over(base, rgb, a):
    a = np.clip(a, 0, 1)[..., None]
    out_a = a + base[..., 3:] * (1 - a)
    out = (rgb * a + base[..., :3] * base[..., 3:] * (1 - a)) / np.maximum(out_a, 1e-4)
    return np.dstack([out, out_a])


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = [s[0] for s in stops]
    return np.dstack([np.interp(t, xs, [s[1][c] for s in stops]) for c in range(3)])


grain = noise(2 * SS) * 0.5 + noise(5 * SS) * 0.5
blotch = noise(30 * K)
# 비스듬한 잔 긁힘 (금속 결)
_line = rng.random((H + W, 1)).astype(np.float32)
_y, _x = np.mgrid[0:H, 0:W]
scratch = nd.gaussian_filter1d(_line[:, 0], 0.18 * K)[(_y + _x // 3) % (H + W)]
scratch = np.clip((scratch - scratch.mean()) / scratch.std() * 0.16 + 0.5, 0, 1)

GOLD = [(0, (30, 17, 7)), (0.25, (96, 58, 20)), (0.5, (178, 122, 46)), (0.72, (232, 186, 96)), (0.9, (255, 233, 172)), (1, (255, 250, 226))]


def gold(base, m, slope=1.0, outline=1.3):
    """마스크를 깎은 금속으로: 가장자리에서 가운데로 곧게 솟아 칼날처럼 능선이 선다. 왼쪽 위에서 오는 빛, 잔 긁힘, 어두운 둘레"""
    ys, xs = np.where(m > 0.02)
    pad = int(6 * K)
    box = np.s_[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]  # 필요한 자리만 계산
    m, part, fine, big = m[box], base[box], grain[box], blotch[box]
    solid = m > 0.5
    height = nd.gaussian_filter(nd.distance_transform_edt(solid) / K * slope, 0.16 * K)
    height = height + (scratch[box] - 0.5) * 0.16
    gy, gx = np.gradient(height, 1 / K)
    n = np.sqrt(gx * gx + gy * gy + 1)
    lam = (gx * 0.55 + gy * 0.72 + 0.42) / n / 0.92            # 왼쪽 위를 보는 면이 밝다
    t = 0.44 + 0.46 * lam + (big - 0.5) * 0.16 + (fine - 0.5) * 0.07
    t += np.clip(lam - 0.8, 0, 1) * 0.9                         # 번쩍이는 면
    t -= np.clip(0.30 - fine, 0, 1) * 0.9                       # 점점이 파인 자국 (조금만)
    shadow = nd.shift(nd.gaussian_filter(m, 1.3 * K), (2.2 * K, 1.2 * K), order=1)
    part = over(part, np.zeros(3), shadow * 0.8 * (part[..., 3] > 0.02))
    dark = nd.gaussian_filter((nd.distance_transform_edt(~solid) / K < outline).astype(np.float32), 0.25 * K)
    part = over(part, np.array([14, 7, 5.0]), dark)
    base = base.copy()
    base[box] = over(part, ramp(t, GOLD), np.clip(nd.gaussian_filter(m, 0.12 * K) * 2 - 0.5, 0, 1))
    return base


# ── 깃발 천 ──────────────────────────────────────────────
OUTLINE = [(0, 4), (CARD_W, 4), (CARD_W, 206), (CARD_W - 9, 218), (MID + 13, 249), (MID, CARD_H), (MID - 13, 249), (9, 218), (0, 206)]
cloth = wobble(poly(OUTLINE), 0.5)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = xx / K - MX, yy / K - MY
r = np.sqrt(((u - MID) / 74) ** 2 + ((v - 104) / 112) ** 2)
folds = 0.5 + 0.5 * np.sin((u - MID) * 0.27 + np.sin(v * 0.016) * 0.8 + 1.2)
weave = 0.5 + 0.25 * np.sin(u * 5.2) + 0.25 * np.sin(v * 5.2)
t = 1.02 - 0.86 * r + (folds - 0.5) * 0.10 + (weave - 0.5) * 0.05 + (grain - 0.5) * 0.10 + (blotch - 0.5) * 0.08
rgb = ramp(t, [(0, (20, 4, 7)), (0.3, (58, 9, 13)), (0.62, (118, 19, 20)), (0.85, (168, 38, 26)), (1, (206, 74, 36))])
img = np.zeros((H, W, 4), np.float32)
halo = smooth(np.maximum(cloth, 0), 2.4)
img = over(img, np.array([10, 5, 5.0]), np.clip(halo * 1.5, 0, 0.85))
img = over(img, rgb, cloth)

# 천에 새긴 무늬: 아래쪽에서 올라오는 칼날 (금실, 흐리게)
marks = poly(*both([(MID - 3, 246), (MID - 9, 214), (MID - 20, 200), (MID - 12, 224)]),
             *both([(MID - 16, 236), (MID - 32, 212), (MID - 50, 203), (MID - 30, 222)]),
             *both([(MID - 38, 222), (MID - 52, 211), (MID - 62, 209), (MID - 50, 218)]))
img = over(img, np.array([214, 140, 62.0]), marks * (0.30 + 0.35 * grain) * cloth)

# ── 금테 ────────────────────────────────────────────────
inside = nd.distance_transform_edt(cloth > 0.5) / K
trim = ((inside > 0) & (inside < 5.2)).astype(np.float32)
thread = ((inside > 8.2) & (inside < 9.5)).astype(np.float32) * np.clip(grain * 2.2 - 0.25, 0, 1)
img = over(img, np.array([222, 160, 78.0]), thread * 0.85)
img = gold(img, trim, 1.1)
# 옆 모서리 갈고리, 아래 끝 창날
img = gold(img, wobble(poly(*both([(-1, 196), (5, 192), (12, 214), (6, 224), (-9, 214), (-4, 208)]))))
img = gold(img, wobble(poly([(MID, 238), (MID + 11, 256), (MID + 4, 268), (MID, CARD_H + 24), (MID - 4, 268), (MID - 11, 256)],
                            holes=[[(MID, 249), (MID + 4, 256), (MID, 262), (MID - 4, 256)]])))
# 양옆 가운데 작은 가시
img = gold(img, wobble(poly(*both([(-2, 104), (5, 98), (5, 122), (-2, 116), (-9, 110)]))))

# ── 칼날 관 (위) ─────────────────────────────────────────
crown = [
    [(MID - 8, 14), (MID - 30, 14), (MID - 62, 8), (-13, -10), (-6, 3), (10, 17), (MID - 34, 23), (MID - 10, 22)],   # 옆으로 길게 뻗은 날
    [(MID - 9, 9), (MID - 26, 4), (MID - 52, -6), (13, -21), (18, -9), (MID - 36, 8), (MID - 16, 15)],               # 그 위 날
    [(MID - 7, 5), (MID - 17, -5), (MID - 30, -13), (MID - 37, -25), (MID - 22, -19), (MID - 10, -9)],                # 안쪽 짧은 날
]
for blade in crown:
    img = gold(img, wobble(poly(*both(blade)), 0.4))
img = gold(img, wobble(poly([(MID, -27), (MID + 7, -10), (MID + 15, 7), (MID + 7, 22), (MID, 34), (MID - 7, 22), (MID - 15, 7), (MID - 7, -10)]), 0.3), 0.9)

# 불씨 보석: 깎은 면마다 밝기가 다름 + 둘레로 번지는 빛
gx0, gy0, gw, gh = MID, 6, 8.6, 12.5
gem = [(gx0, gy0 - gh), (gx0 + gw, gy0), (gx0, gy0 + gh), (gx0 - gw, gy0)]
sock = poly([(gx0, gy0 - gh - 2.6), (gx0 + gw + 2, gy0), (gx0, gy0 + gh + 2.6), (gx0 - gw - 2, gy0)])
img = over(img, np.array([22, 6, 6.0]), sock)
c = (gx0 - 1, gy0 - 2)
for i, col in enumerate([(255, 126, 62), (196, 32, 26), (128, 14, 20), (244, 74, 40)]):  # 오른위, 오른아래, 왼아래, 왼위
    img = over(img, np.array(col, float), smooth(poly([gem[i], gem[(i + 1) % 4], c]), 0.12))
img = over(img, np.array([255, 226, 170.0]), smooth(poly([(gx0 - 1, gy0 - 8.5), (gx0 + 2.6, gy0 - 2), (gx0 - 1, gy0 + 1.4), (gx0 - 4.2, gy0 - 2)]), 0.35) * 0.95)
glow = np.exp(-(((u - gx0) / 24) ** 2 + ((v - gy0) / 24) ** 2) * 2.2) * 0.42
a = img[..., 3:] / 1.0
img[..., :3] = img[..., :3] + np.array([255, 96, 40.0]) * glow[..., None] * (1 - img[..., :3] / 255)
img[..., 3] = np.maximum(img[..., 3], glow * 0.55)

out = np.dstack([np.clip(img[..., :3], 0, 255), np.clip(img[..., 3], 0, 1) * 255]).astype("uint8")
Image.fromarray(out, "RGBA").resize((W // SS, H // SS), Image.LANCZOS).save(os.path.join(OUT, "attendance_banner.png"))

# ── 빛살 ────────────────────────────────────────────────
N = 512
yy, xx = np.mgrid[0:N * 2, 0:N * 2].astype(np.float32)
dx, dy = (xx - N) / N, (yy - N) / N
rad, ang = np.sqrt(dx * dx + dy * dy), np.arctan2(dy, dx)
alpha = np.zeros_like(rad)
count = 18
for i in range(count):
    center = i / count * 2 * np.pi + rng.uniform(-0.05, 0.05)
    length = 0.98 if i % 2 == 0 else rng.uniform(0.66, 0.78)
    width = 0.115 if i % 2 == 0 else 0.07
    d = np.abs((ang - center + np.pi) % (2 * np.pi) - np.pi)
    w = width * np.clip(1 - rad / length, 0, 1) ** 0.55          # 끝으로 갈수록 좁아지는 칼날
    alpha = np.maximum(alpha, np.clip((w - d) * rad * 90, 0, 1) * np.clip(1.12 - rad / length, 0, 1))
alpha *= 0.55 + 0.45 * np.clip(rad / 0.3, 0, 1)
ray = np.dstack([np.full_like(alpha, 255)] * 3 + [alpha * 255]).astype("uint8")
Image.fromarray(ray, "RGBA").resize((N, N), Image.LANCZOS).save(os.path.join(OUT, "attendance_rays.png"))
print("ok", W // SS, H // SS)
