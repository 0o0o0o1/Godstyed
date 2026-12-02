# 성유물 뽑기 연출 이펙트 (2026-12-02, docs/성유물_뽑기연출_계획서.md)
# 평소 이펙트 방식(vfx_shadow_chain_burst.py 와 같음): Python(numpy + Pillow)으로 부드러운 빛을 직접 계산해 그림.
# (Blender 원판 렌더는 빛 번짐이 계단처럼 끊겨서 바꿈)
# 색 = 양손 경량 무기 색 (흰 + 파랑). 다른 무기 풀에 쓰려면 TINT 를 바꿔 다시 실행.
#
# 실행: python scripts/vfx_relic_reveal.py → exports/vfx/relic_reveal/
#   burst_sheet.png  1024x1024, 4x4 칸(256) 16프레임: 가운데 섬광 → 빛줄기가 뻗고 고리가 퍼짐 → 불티가 흩어지며 사라짐
#                    (왼쪽 위부터 가로 순서. UI ImageLabel 의 ImageRectOffset 으로 한 칸씩 재생)
#   rays.png         512x512 결과 카드 뒤에서 천천히 도는 빛줄기 (원형 대칭)
#   glow.png         256x256 부드러운 빛 번짐 (룰렛 빛·카드 뒤)
#   _preview.png     시트 + 정지 이미지를 어두운 배경에 얹은 확인용
# 색은 흰색으로 두고 알파에 모양을 담는 것이 아니라, 색까지 구워 둔다 (UI 에서 ImageColor3 흰색으로 씀).

import math
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exports", "vfx", "relic_reveal")
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261202)

TINT = np.array([0.36, 0.62, 1.0])   # 파랑
PALE = np.array([0.78, 0.89, 1.0])   # 옅은 파랑
WHITE = np.array([1.0, 1.0, 1.0])


def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    c = (n - 1) / 2
    dx, dy = (x - c) / c, (y - c) / c   # -1..1
    r = np.sqrt(dx * dx + dy * dy)
    th = np.arctan2(dy, dx)
    return r, th


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


class Canvas:
    """빛을 더해 가는 캔버스 (선형 색 x 세기). 마지막에 밝기 → 알파, 색 = 빛 / 알파"""

    def __init__(self, n):
        self.n = n
        self.light = np.zeros((n, n, 3))

    def add(self, mask, color, strength=1.0):
        self.light += mask[..., None] * color[None, None, :] * strength

    def rgba(self, gain=1.0):
        l = 1 - np.exp(-self.light * gain)          # 부드럽게 포화 (흰색으로 날아가지 않게)
        a = np.clip(l.max(axis=2), 0, 1)
        safe = np.where(a > 1e-5, a, 1)[..., None]
        rgb = np.clip(l / safe, 0, 1)
        return np.concatenate([rgb, a[..., None]], axis=2)


def glow_mask(r, radius, power=2.0):
    """가운데가 밝고 radius 에서 0 이 되는 부드러운 번짐"""
    return np.clip(1 - r / max(radius, 1e-4), 0, 1) ** power


def ring_mask(r, radius, width):
    return np.exp(-((r - radius) / max(width, 1e-4)) ** 2)


def ray_mask(r, th, angle, length, width, root=0.0):
    """angle 방향으로 뻗는 빛줄기. 끝으로 갈수록 가늘고 흐려짐"""
    d = np.angle(np.exp(1j * (th - angle)))                 # -pi..pi
    w = width * np.clip(1 - r / max(length, 1e-4), 0, 1) + 1e-4
    across = np.exp(-(d * np.maximum(r, 0.02) / w) ** 2)
    along = (smoothstep(root, root + 0.05, r) if root > 0 else 1.0) * np.clip(1 - r / max(length, 1e-4), 0, 1) ** 1.3
    return across * along


def to_image(arr):
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ 정지 이미지

def build_glow(n=256):
    r, _ = grid(n)
    cv = Canvas(n)
    cv.add(glow_mask(r, 1.0, 2.2), TINT, 1.1)
    cv.add(glow_mask(r, 0.55, 2.0), PALE, 0.9)
    cv.add(glow_mask(r, 0.22, 1.6), WHITE, 1.6)
    img = cv.rgba()
    img[..., 3] *= smoothstep(1.0, 0.9, r)                 # 가장자리 0 보장
    to_image(img).save(os.path.join(OUT, "glow.png"))
    return img


def build_rays(n=512, count=18):
    r, th = grid(n)
    cv = Canvas(n)
    for i in range(count):
        ang = 2 * math.pi * i / count + RNG.uniform(-0.04, 0.04)
        major = i % 3 == 0
        length = RNG.uniform(0.85, 0.98) if major else RNG.uniform(0.6, 0.8)
        cv.add(ray_mask(r, th, ang, length, 0.11 if major else 0.075), WHITE if major else TINT, 1.6 if major else 1.3)
    cv.add(glow_mask(r, 0.4, 1.8), PALE, 1.4)
    cv.add(glow_mask(r, 0.16, 1.5), WHITE, 2.0)
    img = cv.rgba()
    img[..., 3] *= smoothstep(1.0, 0.92, r)
    to_image(img).save(os.path.join(OUT, "rays.png"))
    return img


# ------------------------------------------------------------------ 터짐 시트

def build_burst(frames=16, cell=256, cols=4):
    r, th = grid(cell)
    rays = []
    for i in range(16):
        ang = 2 * math.pi * i / 16 + RNG.uniform(-0.12, 0.12)
        major = i % 2 == 0
        rays.append((ang, RNG.uniform(0.7, 0.98) if major else RNG.uniform(0.4, 0.62), 0.07 if major else 0.045,
                     RNG.uniform(0.0, 0.1), WHITE if major else TINT))
    sparks = [(RNG.uniform(0, 2 * math.pi), RNG.uniform(0.5, 0.95), RNG.uniform(0.012, 0.03), RNG.uniform(0.0, 0.18),
               WHITE if RNG.random() < 0.5 else PALE) for _ in range(26)]
    n = cell
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    c = (n - 1) / 2
    tiles = []
    for f in range(frames):
        t = f / (frames - 1)
        ease = 1 - (1 - t) ** 3
        cv = Canvas(n)
        # 가운데 섬광: 처음 2프레임에 확 커지고 그 뒤 줄어들며 흐려짐
        pop = min(t / 0.1, 1.0)
        fade = max(0.0, 1 - max(0.0, t - 0.08) / 0.55)
        cv.add(glow_mask(r, 0.12 + 0.3 * pop * (1 - 0.6 * t), 1.6), WHITE, 3.0 * fade ** 1.5)
        cv.add(glow_mask(r, 0.35 + 0.55 * ease, 2.2), TINT, 1.2 * fade ** 1.3)
        # 고리: 퍼지면서 얇아지고 사라짐
        ring_r = 0.12 + 0.8 * ease
        cv.add(ring_mask(r, ring_r, 0.045 * (1 - 0.6 * t) + 0.01), TINT, 1.8 * max(0.0, 1 - t / 0.8) ** 1.5)
        cv.add(ring_mask(r, ring_r, 0.015), WHITE, 1.2 * max(0.0, 1 - t / 0.6) ** 1.5)
        # 가운데 남는 빛 (빛줄기 뿌리가 비어 보이지 않게)
        cv.add(glow_mask(r, 0.18, 1.6), PALE, 2.2 * max(0.0, 1 - t / 0.9) ** 1.2)
        # 빛줄기: 지연 뒤 뻗고 사라짐
        for ang, length, width, delay, col in rays:
            k = np.clip((t - delay) / 0.3, 0, 1)
            grow = 1 - (1 - k) ** 2
            if grow <= 0:
                continue
            life = max(0.0, 1 - max(0.0, t - 0.22) / 0.6) ** 1.4
            cv.add(ray_mask(r, th, ang, max(0.02, length * grow), width * (1 - 0.5 * t)), col, 2.6 * life)
        # 불티: 바깥으로 날아가며 줄어듦
        for ang, dist, size, delay, col in sparks:
            k = (t - delay) / 0.82
            if k <= 0 or k >= 1:
                continue
            d = dist * (1 - (1 - k) ** 2)
            px, py = c + math.cos(ang) * d * c, c + math.sin(ang) * d * c
            rr = np.sqrt((x - px) ** 2 + (y - py) ** 2) / c
            cv.add(glow_mask(rr, size * (1.3 - 0.8 * k) * 2.2, 1.8), col, 2.2 * (1 - k) ** 1.2)
        img = cv.rgba()
        img[..., 3] *= smoothstep(1.0, 0.94, r)
        tiles.append(img)
    rows = math.ceil(frames / cols)
    sheet = np.zeros((rows * cell, cols * cell, 4))
    for i, tile in enumerate(tiles):
        rr_, cc = divmod(i, cols)
        sheet[rr_ * cell:(rr_ + 1) * cell, cc * cell:(cc + 1) * cell] = tile
    to_image(sheet).save(os.path.join(OUT, "burst_sheet.png"))
    return sheet


# ------------------------------------------------------------------ v2 (2026-12-02 사용자: 뒤 빛줄기가 "너무 AI 같다" → 아우라처럼)
# 뾰족한 별 모양 빛줄기를 없애고, 카드 둘레에서 불꽃처럼 피어올라 일렁이는 아우라(반복 플립북) + 빛줄기 없는 터짐으로 바꿈.

def periodic_noise(n, gx, gy, rng):
    """가로 gx, 세로 gy 칸에서 이어지는(주기) 값 노이즈 n×n. 세로 주기 = 이미지 높이"""
    g = rng.random((gy, gx))
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    fx, fy = x / n * gx, y / n * gy
    x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - x0, fy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    x1, y1 = (x0 + 1) % gx, (y0 + 1) % gy
    x0, y0 = x0 % gx, y0 % gy
    a = g[y0, x0] * (1 - tx) + g[y0, x1] * tx
    b = g[y1, x0] * (1 - tx) + g[y1, x1] * tx
    return a * (1 - ty) + b * ty


def rect_distance(n, hx, hy, radius, oy=0.0):
    """둥근 사각형(카드) 바깥 거리 (-1..1 좌표). 안쪽은 0"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    c = (n - 1) / 2
    px, py = np.abs((x - c) / c), np.abs((y - c) / c - oy)
    qx, qy = np.maximum(px - (hx - radius), 0), np.maximum(py - (hy - radius), 0)
    return np.maximum(np.sqrt(qx * qx + qy * qy) - radius, 0), (y - c) / c - oy


def build_aura(frames=16, cell=256, cols=4, hx=0.22, hy=0.3, oy=0.2):
    # oy: 카드 가운데가 이미지 가운데보다 아래로 (위로 피어오르는 불꽃 자리). UI 에서 이만큼 위로 올려 맞춤
    """카드 둘레 아우라 루프 16프레임. 카드 크기 = 화면 무대에서 이 이미지 560 안의 카드(185x249)와 같은 비율.
    위쪽으로 갈수록 불꽃 혀가 길게 피어오르고, 노이즈가 위로 흘러 일렁임. 마지막 프레임 → 첫 프레임이 이어짐"""
    n = cell
    rng = np.random.default_rng(1202)
    octs = [(periodic_noise(n, 10, 4, rng), 0.55), (periodic_noise(n, 20, 8, rng), 0.3), (periodic_noise(n, 40, 16, rng), 0.15)]
    d, yy = rect_distance(n, hx, hy, 0.06, oy)
    up = np.clip(-yy, -1, 1)  # 위 +1, 아래 -1
    tiles = []
    for f in range(frames):
        shift = int(round(f / frames * n))
        # 노이즈를 위로 흘림 (세로 주기 = n 이라 한 바퀴 돌면 처음과 같음)
        nz = sum(np.roll(o, -shift * (k + 1), axis=0) * w for k, (o, w) in enumerate(octs))
        nz = (nz - 0.5) * 2  # -1..1
        # 아우라 두께: 기본 + 위쪽에서 길게, 노이즈로 혀 모양
        top = np.clip(up + 0.15, 0, 1)
        reach = 0.05 + 0.26 * top ** 1.5 + 0.06 * nz + 0.16 * top * nz
        reach = np.maximum(reach, 0.015)
        inner = np.exp(-d / 0.022)                      # 카드에 붙은 얇고 밝은 테
        flame = np.exp(-(d / reach) ** 1.6)             # 일렁이는 불꽃 몸통
        wisp = np.clip(nz, 0, 1) ** 2 * np.exp(-d / (reach * 1.8)) * (0.4 + 0.6 * np.clip(up, 0, 1))  # 위로 흩어지는 가는 혀
        cv = Canvas(n)
        cv.add(flame, TINT, 1.5)
        cv.add(wisp, PALE, 0.9)
        cv.add(inner, PALE, 1.3)
        cv.add(np.exp(-d / 0.008), WHITE, 0.8)
        img = cv.rgba(gain=1.1)
        gy_, gx_ = np.mgrid[0:n, 0:n].astype(np.float64)
        cc = (n - 1) / 2
        ax, ay = np.abs((gx_ - cc) / cc), np.abs((gy_ - cc) / cc - oy)
        inside_depth = np.minimum(hx - ax, hy - ay)  # 카드 안에서 가장자리까지 거리 (+ 안쪽)
        img[..., 3] *= 1 - smoothstep(0.0, 0.035, inside_depth)
        r = np.sqrt(((np.mgrid[0:n, 0:n][1] - (n - 1) / 2) / ((n - 1) / 2)) ** 2 + ((np.mgrid[0:n, 0:n][0] - (n - 1) / 2) / ((n - 1) / 2)) ** 2)
        img[..., 3] *= smoothstep(1.0, 0.85, np.maximum(np.abs(np.mgrid[0:n, 0:n][1] - (n - 1) / 2), np.abs(np.mgrid[0:n, 0:n][0] - (n - 1) / 2)) / ((n - 1) / 2))
        tiles.append(img)
    rows = math.ceil(frames / cols)
    sheet = np.zeros((rows * cell, cols * cell, 4))
    for i, tile in enumerate(tiles):
        rr_, cc = divmod(i, cols)
        sheet[rr_ * cell:(rr_ + 1) * cell, cc * cell:(cc + 1) * cell] = tile
    to_image(sheet).save(os.path.join(OUT, "aura_sheet.png"))
    return sheet


def build_burst_soft(frames=16, cell=256, cols=4):
    """빛줄기 없는 터짐: 가운데 섬광이 부풀었다 꺼지고, 부드러운 고리 두 겹이 퍼지며, 불티가 위로 떠오름"""
    r, th = grid(cell)
    n = cell
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    c = (n - 1) / 2
    sparks = [(RNG.uniform(-0.6, 0.6), RNG.uniform(-0.2, 0.35), RNG.uniform(0.35, 0.8), RNG.uniform(0.012, 0.026), RNG.uniform(0, 0.25),
               WHITE if RNG.random() < 0.5 else PALE) for _ in range(22)]
    tiles = []
    for f in range(frames):
        t = f / (frames - 1)
        ease = 1 - (1 - t) ** 3
        cv = Canvas(n)
        pop = min(t / 0.12, 1.0)
        fade = max(0.0, 1 - max(0.0, t - 0.1) / 0.55)
        cv.add(glow_mask(r, 0.2 + 0.45 * pop, 1.8), WHITE, 2.2 * fade ** 1.4)
        cv.add(glow_mask(r, 0.45 + 0.5 * ease, 2.4), TINT, 1.1 * fade ** 1.2)
        for delay, width, col, st in ((0.0, 0.07, TINT, 1.6), (0.12, 0.045, PALE, 1.0)):
            k = np.clip((t - delay) / (1 - delay), 0, 1)
            if k <= 0:
                continue
            rad = 0.15 + 0.8 * (1 - (1 - k) ** 3)
            cv.add(ring_mask(r, rad, width * (1 - 0.5 * k) + 0.012), col, st * (1 - k) ** 1.6)
        for sx, sy, rise, size, delay, col in sparks:
            k = (t - delay) / 0.75
            if k <= 0 or k >= 1:
                continue
            px, py = c + sx * c, c + (sy - rise * k) * c  # 위로 떠오름
            rr = np.sqrt((x - px) ** 2 + (y - py) ** 2) / c
            cv.add(glow_mask(rr, size * 2.2 * (1.2 - 0.7 * k), 1.8), col, 2.0 * (1 - k) ** 1.3)
        img = cv.rgba()
        img[..., 3] *= smoothstep(1.0, 0.94, r)
        tiles.append(img)
    rows = math.ceil(frames / cols)
    sheet = np.zeros((rows * cell, cols * cell, 4))
    for i, tile in enumerate(tiles):
        rr_, cc = divmod(i, cols)
        sheet[rr_ * cell:(rr_ + 1) * cell, cc * cell:(cc + 1) * cell] = tile
    to_image(sheet).save(os.path.join(OUT, "burst_soft_sheet.png"))
    return sheet


def preview_v2(aura, burst):
    bg = np.zeros((1024, 2048, 4))
    bg[..., :3] = [0.06, 0.06, 0.08]
    bg[..., 3] = 1
    for x0, img in ((0, aura), (1024, burst)):
        a = img[..., 3:4]
        bg[:, x0:x0 + 1024, :3] = bg[:, x0:x0 + 1024, :3] * (1 - a) + img[..., :3] * a
    to_image(bg).save(os.path.join(OUT, "_preview_v2.png"))


def preview(sheet, rays, glow):
    """어두운 배경(게임 화면처럼)에 얹어 본 확인용"""
    bg = np.zeros((1024 + 512, 1024, 4))
    bg[..., :3] = [0.06, 0.06, 0.08]
    bg[..., 3] = 1

    def paste(img, x0, y0):
        h, w = img.shape[:2]
        a = img[..., 3:4]
        bg[y0:y0 + h, x0:x0 + w, :3] = bg[y0:y0 + h, x0:x0 + w, :3] * (1 - a) + img[..., :3] * a

    paste(sheet, 0, 0)
    paste(rays, 0, 1024)
    paste(glow, 640, 1024 + 128)
    to_image(bg).save(os.path.join(OUT, "_preview.png"))


if __name__ == "__main__":
    import sys
    if "v2" in sys.argv:
        preview_v2(build_aura(), build_burst_soft())
        print("saved v2 ->", OUT)
        raise SystemExit
    g = build_glow()
    ry = build_rays()
    sh = build_burst()
    preview(sh, ry, g)
    print("saved ->", OUT)
