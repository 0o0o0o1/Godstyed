# 콘크리트 옹벽 빗물 얼룩 텍스처 (2026-12-17, Town2 동쪽 램프 ⑦-15) → exports/textures/wallstain/*.png
#   python scripts/wall_stain_textures.py
# run_1..3  = 위에서 흘러내린 자국. 72×24 스터드 한 장을 24 씩 자른 것 (1→2→3→1 로 이어짐, 위 끝이 벽 윗면)
# damp_1..3 = 벽 밑 흙탕물·습기·이끼 때 72×4 (아래 끝이 바닥)
# rust_1..4 = 철근·물구멍 밑 녹물 2×6 (위 가운데에서 시작)
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom
OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "wallstain")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1217)
PX = 1024 / 24.0
W, H = 3072, 1024

def noise(h, w, cy, cx, octs=4, gain=0.55):
    """가로로 이어지는 값 노이즈 0..1"""
    out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octs):
        ny, nx = max(2, int(cy * 2 ** o)), max(2, int(cx * 2 ** o))
        if nx > w: break
        ny = min(ny, max(h, 2))
        g = rng.random((ny + 3, nx))
        g = np.concatenate([g[:, -2:], g, g[:, :3]], 1)
        yy = np.linspace(1, ny + 1, h); xx = 2 + np.arange(w) * nx / w
        from scipy.ndimage import map_coordinates
        Y, X = np.meshgrid(yy, xx, indexing="ij")
        out += amp * map_coordinates(g, [Y, X], order=3, mode="nearest"); tot += amp; amp *= gain
    out /= tot
    lo, hi = np.percentile(out, [1, 99])
    return np.clip((out - lo) / (hi - lo), 0, 1)

def smooth1(n, cells):
    g = rng.normal(size=cells + 4)
    return np.interp(np.linspace(1, cells + 1, n), np.arange(cells + 4), gaussian_filter1d(g, 0.8))

def streak(acc, x0, wpx, L, a, start=0, ring=0.35):
    """한 줄기: 가장자리가 조금 진하고 아래로 갈수록 옅어짐"""
    h, w = acc.shape
    n = int(min(L, h - start))
    if n < 6: return
    y = np.arange(n)
    cx = x0 + smooth1(n, max(2, n // 130)) * wpx * 0.35 + smooth1(n, max(3, n // 30)) * 0.5
    t = y / L
    ww = wpx * (1 - 0.45 * t) * (1 + 0.22 * smooth1(n, max(3, n // 60)))
    ww = np.maximum(ww, 0.7)
    inten = a * np.clip(1 - t, 0, 1) ** 0.9 * np.clip(1 + 0.35 * smooth1(n, max(3, n // 45)), 0.1, 1.7)
    if start > 2: inten = inten * np.clip(y / (n * 0.3 + 4), 0, 1)
    half = int(wpx * 2.2 + 8)
    xs = np.arange(-half, half + 1)
    ix = np.round(cx).astype(int)
    d = np.abs((ix[:, None] + xs[None, :]) - cx[:, None]) / ww[:, None]
    soft = 1 / (1 + np.exp((d - 1) * (3.2 + 0.25 * wpx)))
    prof = soft * (1 + ring * np.exp(-((d - 0.85) / 0.25) ** 2))
    cols = (ix[:, None] + xs[None, :]) % w
    rows = np.broadcast_to((y + start)[:, None], cols.shape)
    val = np.clip(prof * inten[:, None], 0, 0.95)
    acc[rows, cols] = 1 - (1 - acc[rows, cols]) * (1 - val)

def save(name, rgb, al):
    im = np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(os.path.join(OUT, name + ".png"))

def runs():
    dens = noise(1, W, 2, 14, 3)[0] ** 2.0  # 물이 몰리는 자리
    dens = dens / dens.sum()
    dark = np.zeros((H, W)); lime = np.zeros((H, W))
    for _ in range(95):   # 넓고 옅은 번짐
        streak(dark, rng.choice(W, p=dens), PX * rng.uniform(0.35, 1.3), PX * np.clip(rng.lognormal(1.9, 0.5), 2, 22), rng.uniform(0.07, 0.2), ring=0.15)
    for _ in range(420):  # 중간 줄기
        streak(dark, rng.choice(W, p=dens), PX * np.clip(rng.lognormal(-2.1, 0.5), 0.05, 0.4), PX * np.clip(rng.lognormal(1.6, 0.7), 0.8, 23), rng.uniform(0.1, 0.36))
    for _ in range(900):  # 가는 줄기
        streak(dark, (rng.choice(W, p=dens) + rng.normal() * PX * 0.8) % W, rng.uniform(0.8, 2.4), PX * np.clip(rng.lognormal(1.1, 0.8), 0.4, 18), rng.uniform(0.08, 0.3), start=int(abs(rng.normal()) * PX * 0.3))
    for _ in range(34):   # 하얀 석회 자국
        streak(lime, rng.choice(W, p=dens), PX * rng.uniform(0.04, 0.16), PX * rng.uniform(1.5, 9), rng.uniform(0.15, 0.42), start=int(rng.uniform(0, 4) * PX), ring=0.6)
    # 갓돌 바로 밑 때 띠 (아래 끝이 들쭉날쭉)
    yy = np.arange(H)[:, None] / PX
    reach = 0.35 + 2.6 * noise(1, W, 2, 60, 4)[0] ** 1.8 + 2.2 * dens[None, :][0] / dens.max()
    band = 0.34 * np.exp(-(yy / reach[None, :]) ** 1.4)
    band *= 0.5 + 0.7 * noise(H, W, 10, 60, 4)
    dark = 1 - (1 - dark) * (1 - band)
    # 콘크리트 결을 따라 끊김: 큰 얼룩 + 잔구멍
    big = noise(H, W, 8, 26, 5); fine = gaussian_filter(rng.random((H, W)), (1.6, 0.8), mode=("nearest", "wrap")); fine = (fine - fine.mean()) / fine.std()
    al = dark * (0.5 + 0.75 * big) * np.clip(1 + 0.16 * fine, 0.4, 1.5)
    al *= np.clip((24 - yy) / 5, 0, 1)
    lm = lime * (0.45 + 0.8 * noise(H, W, 14, 60, 4)) * np.clip(1 + 0.25 * fine, 0.2, 1.6) * np.clip((24 - yy) / 5, 0, 1)
    tint = noise(H, W, 4, 12, 3)[..., None]
    c1, c2 = np.array([58, 55, 48.]), np.array([64, 63, 51.])  # 먼지 검댕 ↔ 이끼 섞인 때
    rgb = c1 * (1 - tint) + c2 * tint
    tot = 1 - (1 - al) * (1 - lm)
    k = (lm / np.maximum(tot, 1e-4))[..., None]
    rgb = rgb * (1 - k) + np.array([186, 182, 170.]) * k
    tot = np.clip(tot, 0, 0.82)
    for i in range(3): save("run_%d" % (i + 1), rgb[:, i * 1024:(i + 1) * 1024], tot[:, i * 1024:(i + 1) * 1024])

def damp():
    h, w = 256, 3072 # 4 스터드 높이 (세로 64px/스터드, 가로 43)
    y = (np.arange(h)[::-1] / 64.0)[:, None]  # 바닥에서 높이
    reach = 0.25 + 1.5 * noise(1, w, 2, 18, 5)[0] ** 1.5
    a = 0.62 * np.exp(-(y / reach[None, :]) ** 1.7)
    a *= 0.45 + 0.75 * noise(h, w, 8, 130, 5)
    spl = np.zeros((h, w))                       # 튄 흙탕물 점
    for _ in range(2600):
        py = rng.exponential(0.55); 
        if py > 3: continue
        r = rng.uniform(0.6, 2.6); cy = int((h - 1) - py * 64); cx = rng.integers(w); R = int(r * 2 + 2)
        yy = np.arange(max(0, cy - R * 2), min(h, cy + R * 2)); xx = np.arange(cx - R, cx + R + 1)
        d = np.hypot((yy[:, None] - cy) / 1.4, xx[None, :] - cx) / r
        v = rng.uniform(0.1, 0.4) / (1 + np.exp((d - 1) * 4))
        spl[np.ix_(yy, xx % w)] = np.maximum(spl[np.ix_(yy, xx % w)], v)
    fine = gaussian_filter(rng.random((h, w)), 0.9, mode=("nearest", "wrap")); fine = (fine - fine.mean()) / fine.std()
    al = (1 - (1 - a) * (1 - spl)) * np.clip(1 + 0.18 * fine, 0.3, 1.5) * np.clip((4 - y) / 1, 0, 1)
    moss = np.clip(noise(h, w, 3, 40, 5) * 1.6 - 0.75, 0, 1)[..., None] * np.exp(-y / 0.9)[..., None]
    rgb = np.array([72, 63, 50.]) * (1 - moss) + np.array([62, 72, 42.]) * moss
    rgb = np.broadcast_to(rgb, (h, w, 3)) * (1 + 0.05 * fine[..., None])
    for i in range(3): save("damp_%d" % (i + 1), rgb[:, i * 1024:(i + 1) * 1024], np.clip(al, 0, 0.8)[:, i * 1024:(i + 1) * 1024])

def rust():
    w, h = 256, 768; px = 128.0
    for i in range(4):
        a = np.zeros((h, w * 3))
        for _ in range(rng.integers(2, 4)):
            streak(a, w * 1.5 + rng.normal() * 10, rng.uniform(12, 24), rng.uniform(260, 620), rng.uniform(0.2, 0.36), ring=0.2)
        for _ in range(rng.integers(14, 22)):
            streak(a, w * 1.5 + rng.normal() * 20, rng.uniform(1.5, 6), rng.uniform(120, 740), rng.uniform(0.18, 0.5))
        a = a[:, w:2 * w]
        y = np.arange(h)[:, None]; x = np.abs(np.arange(w) - w / 2)[None, :]
        a = 1 - (1 - a) * (1 - 0.6 * np.exp(-(np.hypot(x, y * 0.8) / 24) ** 2))
        fine = gaussian_filter(rng.random((h, w)), 1.2); fine = (fine - fine.mean()) / fine.std()
        a *= (0.55 + 0.6 * noise(h, w, 12, 5, 4)) * np.clip(1 + 0.15 * fine, 0.4, 1.5)
        a *= np.clip((w / 2 - x) / 24, 0, 1) * np.clip((h - y) / 80, 0, 1)
        t = np.clip(a * 1.5, 0, 1)[..., None]
        save("rust_%d" % (i + 1), np.array([128, 84, 52.]) * (1 - t) + np.array([88, 46, 26.]) * t, np.clip(a, 0, 0.85))

runs(); damp(); rust()
# 미리 보기
def over(bg, p, x, y, s):
    im = Image.open(os.path.join(OUT, p + ".png")); im = im.resize(s, Image.LANCZOS); bg.alpha_composite(im, (x, y))
n = (noise(700, 1500, 12, 26, 5)[..., None] - 0.5) * 16 + np.array([140, 134, 124.])
bg = Image.fromarray(np.dstack([n, np.full((700, 1500), 255)]).astype(np.uint8), "RGBA")
for i in range(3): over(bg, "run_%d" % (i + 1), i * 500, 0, (500, 500))
for i in range(3): over(bg, "damp_%d" % (i + 1), i * 500, 700 - 83, (500, 83))
for i in range(4): over(bg, "rust_%d" % (i + 1), 120 + i * 330, 470, (42, 125))
bg.convert("RGB").save(os.path.join(OUT, "_preview.jpg"), quality=88)
