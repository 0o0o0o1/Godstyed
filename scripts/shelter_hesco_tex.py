# 흙 방벽(헤스코) 천·흙 그림 1024 → exports/textures/shelter/hesco_{Color,Normal,Roughness}.png  (shelter_kit_build.py 의 Hesco 재질)
# 칸 512×512 넷: 왼위·오위·왼아래 = 한 칸 앞면 천 (철망 줄 포함) 셋, 오른아래 = 윗면 흙. 얼룩은 칸마다 다르게 뭉쳐 놓음 (타일 반복 티 안 나게).
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "shelter"); N = 512
rs = np.random.default_rng(71)


def noise(w, h, cells, seed_oct=4, ax=1.0):                                # 부드러운 덩어리 무늬 0..1
    out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(seed_oct):
        cx, cy = max(2, int(cells * 2 ** o)), max(2, int(cells * 2 ** o * ax)); im = Image.fromarray((rs.random((cy + 1, cx + 1)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, float) / 255 * amp; tot += amp; amp *= .5
    out /= tot; return np.clip((out - out.min()) / (np.ptp(out) + 1e-6), 0, 1)


ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
mix = lambda a, b, t: a * (1 - t[..., None]) + np.array(b, float) * t[..., None]
Y, X = np.mgrid[0:N, 0:N] / (N - 1.0)                                       # Y 0 = 위


def face(k):
    c = np.ones((N, N, 3)) * np.array([(150, 140, 113), (143, 135, 111), (155, 143, 112)][k], float); hgt = np.zeros((N, N)); ro = np.full((N, N), .9)
    big = noise(N, N, 2, 3); c *= (.86 + .24 * big)[..., None]
    fold = noise(N, N, 5, 2, .35); hgt += fold * 3.2; c *= (.93 + .12 * fold)[..., None]                         # 세로 구김
    fade = ss(.25, .8, noise(N, N, 2, 2)) * (1 - Y); c = mix(c, (186, 176, 150), .38 * fade)                        # 햇볕에 바램
    for _ in range(7):                                                      # 위에서 흘러내린 물때 (굵기·길이 제각각)
        x0, w, l = rs.uniform(0, 1), rs.uniform(.015, .07), rs.uniform(.3, .95); xx = x0 + .02 * np.sin(Y * rs.uniform(3, 8) + rs.uniform(0, 6)); m = np.exp(-((X - xx) / w) ** 2) * (1 - ss(l * .5, l, Y)) * (.55 + .45 * fold); c = mix(c, (84, 74, 56), .62 * m)
    edge = noise(N, N, 5, 4); mud = ss(.0, .16, Y - (.70 + .30 * (edge - .5))); c = mix(c, (92, 76, 55), .82 * mud); c = mix(c, (62, 50, 37), .55 * ss(.86, 1.0, Y + .12 * (edge - .5)))
    sp = ss(.66, .82, noise(N, N, 9, 3)) * ss(.35, .75, Y); c = mix(c, (88, 72, 52), .6 * sp)                        # 흙탕물 튄 자국
    st = ss(.70, .80, noise(N, N, 3, 4)); c = mix(c, (70, 74, 48), .34 * st * ss(.3, .9, Y))                         # 이끼 낀 자리
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im); im2 = Image.new("L", (N, N), 0); d2 = ImageDraw.Draw(im2)          # 철망: 8칸, 살짝 휘고 군데군데 끊김
    G = 8
    for i in range(G + 1):
        for ax in (0, 1):
            ph, am = rs.uniform(0, 6), rs.uniform(1, 4.5); pts = [(min(N - 2, max(1, i * N / G + am * np.sin(t / 90 + ph))), t) for t in range(0, N + 8, 8)]
            if ax: pts = [(b, a) for a, b in pts]
            cut = rs.integers(0, 60) if rs.random() < .4 and 0 < i < G else -9
            for j in range(len(pts) - 1):
                if cut <= j < cut + 5: continue
                d.line([pts[j], pts[j + 1]], fill=255, width=3); d2.line([(pts[j][0] + 4, pts[j][1] + 5), (pts[j + 1][0] + 4, pts[j + 1][1] + 5)], fill=255, width=5)
    w = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), float) / 255; sh = np.asarray(im2.filter(ImageFilter.GaussianBlur(3)), float) / 255
    c *= (1 - .34 * sh * (1 - w))[..., None]; gx, gy = np.abs(np.sin(X * np.pi * G)), np.abs(np.sin(Y * np.pi * G)); hgt += 3.4 * (gx * gy) ** .5       # 망 사이로 배어 나온 천
    rust = noise(N, N, 7, 3); wc = mix(np.ones((N, N, 3)) * np.array((92, 88, 80.)), (96, 56, 34), ss(.35, .6, rust)); c = c * (1 - .85 * w[..., None]) + wc * (.85 * w[..., None]); hgt += 3.2 * w; ro -= .28 * w
    if k == 1:                                                              # 찢어져 흙이 보이는 구멍 하나
        cx, cy = .63, .46; r = np.hypot((X - cx) / .13, (Y - cy) / .17) + .7 * (noise(N, N, 7, 3) - .5); h = 1 - ss(.75, .85, r); lip = ss(.7, .85, r) * (1 - ss(.9, 1.15, r)); c = mix(c, (74, 58, 41), .95 * h * (1 - .7 * w)); c = mix(c, (190, 180, 152), .5 * lip * (1 - w)); hgt -= 5 * h
    return c, hgt, ro


def soil():
    n, f = noise(N, N, 4, 5), noise(N, N, 22, 3); c = mix(np.ones((N, N, 3)) * np.array((112, 92, 67.)), (76, 61, 44), n); c = mix(c, (138, 120, 92), .5 * ss(.62, .8, f)); im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    for _ in range(130): x, y, r = rs.uniform(0, N), rs.uniform(0, N), rs.uniform(1.5, 5); d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=int(rs.uniform(120, 255)))
    p = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255; c = mix(c, (134, 122, 102), .6 * p); g = ss(.62, .75, noise(N, N, 3, 4)); c = mix(c, (86, 88, 50), .5 * g); return c, n * 7 + f * 3 + p * 1.8, np.full((N, N), .96)


C, Hh, R = np.zeros((2 * N, 2 * N, 3)), np.zeros((2 * N, 2 * N)), np.zeros((2 * N, 2 * N)); Nr = np.zeros((2 * N, 2 * N, 3))
for i, q in enumerate((face(0), face(1), face(2), soil())):
    y, x = i // 2 * N, i % 2 * N; s = (slice(y, y + N), slice(x, x + N)); C[s], R[s] = q[0], q[2]; gy, gx = np.gradient(q[1]); k = 1.0; nn = np.dstack([-gx * k, gy * k, np.ones_like(gx)]); Nr[s] = nn / np.linalg.norm(nn, axis=2, keepdims=True)   # OpenGL (위 = +)
Image.fromarray(np.clip(C, 0, 255).astype("uint8")).save(OUT + "/hesco_Color.png"); Image.fromarray(((Nr * .5 + .5) * 255).astype("uint8")).save(OUT + "/hesco_Normal.png"); Image.fromarray((R * 255).clip(0, 255).astype("uint8")).save(OUT + "/hesco_Roughness.png")
print("hesco 텍스처 끝")
