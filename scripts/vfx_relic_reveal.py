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
    g = build_glow()
    ry = build_rays()
    sh = build_burst()
    preview(sh, ry, g)
    print("saved ->", OUT)
