# 고가도로 콘크리트 새 텍스처 (Town2, 2026-12-22 사용자 "너무 자글자글하게 AI 티 나지 않게") → exports/textures/overpass/
#   python scripts/overpass_textures.py [base|stain ...]    올리기: python scripts/upload_images.py Overpass exports/textures/overpass
# 나눔 (blender-to-roblox pbr_pipeline.md 5.6): 바탕 타일은 차분하게, 물때·흙때는 조각(stain)으로 따로.
#   base  = 14 스터드로 그림, 맵에서는 26 스터드로 넓혀 씀 (MaterialVariant Town2_Overpass_Conc, Organic). 점무늬·갈색 얼룩 없음 — 넓고 옅은 톤 + 드문 기포 자국만.
#   stain = 알파 띠 한 장. u 는 24 스터드로 이어짐. 세로(위→아래) 스터드: 0~5 짧은 물때 · 5.5~17.5 긴 물때 · 18~23.5 바닥 흙때(아래쪽 진함)
#           물때는 노이즈를 늘린 것이 아니라 물줄기를 하나씩 흘려 그림 (폭·길이·휘어짐이 다 다름, 이음매 자리에 몰림).
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "overpass")
rgb = lambda c: np.array(c, float) / 255
mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(a) == 3 else t)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wave(rng, n, px, slope=1.6, aniso=(1, 1)):
    """이어지는 자연스러운 바탕 흔들림: 큰 결이 세고 잔결은 약함 (평균 0, 표준편차 1). px = 가장 큰 결 크기."""
    h, w = n
    fy = np.fft.fftfreq(h)[:, None] * aniso[1]; fx = np.fft.fftfreq(w)[None, :] * aniso[0]
    f = np.sqrt(fx * fx + fy * fy) + 1e-9
    amp = (f * px) ** (-slope) / (1 + (f * px) ** (-slope * 2)); amp[0, 0] = 0
    r = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal(n)) * amp))
    return (r - r.mean()) / r.std()


def warp(a, dx, dy):
    h, w = a.shape; y, x = np.mgrid[0:h, 0:w]
    return map_coordinates(a, [y + dy, x + dx], order=1, mode="wrap")


def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k
    v = np.stack([-dx, dy, np.ones_like(h)], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5


def put(name, a, mode=None):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), mode).save(os.path.join(OUT, name + ".png"))


def base():
    N = 1024; T = 14; s = N / T; n = (N, N); rng = np.random.default_rng(77)
    # 넓은 톤: 휘어서 구름 노이즈 티를 없앰
    d1, d2 = wave(rng, n, 5 * s, 2.6) * 0.16 * s, wave(rng, n, 5 * s, 2.6) * 0.16 * s   # 세게 휘면 대리석 소용돌이가 됨
    big = warp(wave(rng, n, 5 * s, 1.75), d1, d2)
    damp = smooth(0.2, 2.6, warp(wave(rng, n, 3.4 * s, 1.7), d2, d1))          # 물 먹어 어두운 자리 (드묾)
    pale = smooth(0.2, 2.8, warp(wave(rng, n, 3 * s, 1.7), d1, -d2))        # 시멘트 물이 말라 밝은 자리
    fine = gaussian_filter(rng.standard_normal(n), 0.9, mode="wrap"); fine /= fine.std()
    col = np.ones((N, N, 3)) * rgb((151, 147, 138))
    col *= (1 + 0.022 * big + 0.006 * fine)[..., None]
    col = mix(col, col * rgb((222, 218, 206)), 0.42 * damp)
    col = mix(col, rgb((172, 168, 158)) * np.ones_like(col), 0.34 * pale)
    h = 0.5 + 0.010 * big + 0.0035 * fine
    # 기포 자국: 거푸집에 붙었던 작은 공기 구멍. 몰린 자리에만, 크기 제각각, 깊이로 보이게 (색은 아주 옅게)
    pit = np.zeros(n); yy, xx = np.mgrid[-9:10, -9:10]
    dens = smooth(0.4, 1.8, wave(rng, n, 2.5 * s, 2.0)); k = 0
    while k < 210:
        y, x = rng.integers(0, N, 2)
        if rng.random() > dens[y, x] + 0.03: continue
        k += 1; r = np.clip(rng.lognormal(0.45, 0.45), 0.9, 4.2); e = rng.uniform(0.7, 1.0); t = rng.uniform(0, 3.14)
        u = (xx * np.cos(t) + yy * np.sin(t)); v = (-xx * np.sin(t) + yy * np.cos(t)) / e
        g = smooth(r + 0.8, r - 0.8, np.sqrt(u * u + v * v)) * rng.uniform(0.35, 1)
        iy, ix = (y + yy) % N, (x + xx) % N; pit[iy, ix] = np.maximum(pit[iy, ix], g)
    col = mix(col, col * 0.66, 0.75 * pit); h = h - 0.05 * pit
    # 흙손·거푸집에 쓸린 긴 옅은 자국 몇 개
    scr = np.zeros(n)
    for _ in range(16):
        L = rng.uniform(1.0, 3.5) * s; a = rng.normal(0, 0.12) + (np.pi / 2 if rng.random() < .3 else 0); x0, y0 = rng.uniform(0, N, 2); m = int(L)
        t = np.linspace(0, 1, m); b = rng.normal(0, 5); w = np.sin(np.pi * t) * rng.uniform(.3, .9)
        X = (x0 + np.cos(a) * L * t + b * t * t).astype(int) % N; Y = (y0 + np.sin(a) * L * t + b * t * (1 - t)).astype(int) % N
        np.maximum.at(scr, (Y, X), w)
    scr = gaussian_filter(scr, 1.1, mode="wrap") * 2.2
    col = mix(col, col * 1.07, np.clip(scr, 0, 1)); h = h + 0.012 * scr
    put("base_Color", col); put("base_Normal", normal(h, 14)); put("base_Roughness", 0.86 + 0.03 * big * 0.5 - 0.06 * damp + 0.04 * pit)


def run_lines(rng, H, W, s, count, len_mu, len_sig, wmax, strength, joints):
    """물줄기 하나하나를 위 끝에서 흘림. 돌려주는 값 = 덮임 0~1 (가로로 이어짐)."""
    out = np.zeros((H, W)); ys = np.arange(H); X = np.arange(W)
    for _ in range(count):
        x0 = (rng.choice(joints) + rng.normal(0, 0.45) * s) if rng.random() < 0.55 else rng.uniform(0, W)
        L = min(rng.lognormal(np.log(len_mu), len_sig), H / s * 0.96) * s
        w0 = np.clip(rng.lognormal(np.log(0.07), 0.75), 0.02, wmax) * s; a0 = strength * rng.uniform(0.25, 1) * (0.6 if w0 > 0.25 * s else 1)
        t = ys / L
        walk = np.cumsum(gaussian_filter(rng.standard_normal(H), 18)) * 0.16 * rng.uniform(.3, 1)
        cx = x0 + walk
        w = w0 * (1.15 - 0.55 * np.clip(t, 0, 1)) * (1 + 0.16 * gaussian_filter(rng.standard_normal(H), 14) * 7)
        w = np.maximum(w, 0.8)
        a = a0 * smooth(1.0, 0.25, t) * (1 + 0.5 * gaussian_filter(rng.standard_normal(H), 22) * 8)
        n = int(np.ceil(L)); n = min(n, H)
        d = (X[None, :] - cx[:n, None] + W / 2) % W - W / 2
        # 가장자리가 가운데보다 살짝 진한 마른 물자국
        q = np.abs(d) / w[:n, None]; p = smooth(1.35, 0.75, q) * (0.78 + 0.22 * smooth(0.3, 0.9, q))
        out[:n] = 1 - (1 - out[:n]) * (1 - np.clip(p * a[:n, None], 0, .95))
    return out


def stain():
    N = 2048; T = 24; s = N / T; rng = np.random.default_rng(4107)
    A = np.zeros((N, N)); C = np.ones((N, N, 3)) * rgb((74, 69, 60)); tone = wave(rng, (N, N), 3 * s, 2.0)
    P = lambda st: int(round(st * s))
    for y0, hh, cnt, mu, sg, wm, st in ((0, 5.0, 210, 1.25, 0.65, 0.30, 0.50), (5.5, 12.0, 190, 3.2, 0.75, 0.42, 0.50)):
        H = P(hh); joints = np.sort(rng.uniform(0, N, 7))
        r = run_lines(rng, H, N, s, cnt, mu, sg, wm, st, joints)
        v = np.arange(H)[:, None] / H
        # 넓게 젖었던 자리: 위에서 내려오며 끝이 들쭉날쭉
        edge = wave(rng, (8, N), 1.7 * s, 1.7)[0]; edge2 = wave(rng, (8, N), 0.6 * s, 1.8)[0]
        reach = np.clip(0.26 + 0.15 * edge + 0.035 * edge2, 0.02, 0.8)[None, :]
        curt = smooth(1.0, 0.0, v / reach) * 0.42
        # 물이 많이 흐른 구간과 거의 안 흐른 구간 (고르게 늘어서지 않게)
        act = smooth(-0.9, 1.0, wave(rng, (N, N), 4.5 * s, 2.0)[0])[None, :]
        a = 1 - (1 - r * (0.25 + 0.75 * act)) * (1 - curt * (0.15 + 0.85 * act))
        a *= smooth(1.0, 0.86, v) * (1 - 0.18 * np.clip(tone[P(y0):P(y0) + H], -1, 2))
        A[P(y0):P(y0) + H] = a
        # 흰 석회 물줄기와 녹물 몇 개
        w = run_lines(rng, H, N, s, 16, mu * 0.9, 0.5, 0.10, 0.55, joints[:3]); q = run_lines(rng, H, N, s, 9, mu, 0.5, 0.12, 0.6, joints[4:6])
        sl = slice(P(y0), P(y0) + H); tot = np.maximum(A[sl], 1e-3)
        C[sl] = mix(C[sl], np.ones_like(C[sl]) * rgb((176, 172, 160)), np.clip(w / (tot + w), 0, 1) * (w > .01)); C[sl] = mix(C[sl], np.ones_like(C[sl]) * rgb((104, 70, 44)), np.clip(1.3 * q / (tot + q), 0, 1))
        A[sl] = 1 - (1 - A[sl]) * (1 - w) * (1 - q)
    # 바닥 흙때: 아래로 갈수록 진하고 윗선이 불규칙, 튄 자국은 부드럽게
    y0, H = P(18), P(5.5); v = 1 - np.arange(H)[:, None] / H                                            # 0 = 땅
    e = wave(rng, (N, N), 3.0 * s, 1.9)[0]
    body = wave(rng, (N, N), 2.2 * s, 2.3)[:H]; b2 = wave(rng, (N, N), 0.7 * s, 1.9)[:H]
    top = np.clip(0.50 + 0.17 * e, 0.16, 0.95)[None, :]
    a = 0.74 * smooth(1.15, -0.25, v / top + 0.12 * body + 0.025 * b2) ** 1.5        # 높이에 얼룩 모양을 더해 윗선을 흐트러뜨림 (세로 줄무늬 금지)
    sp = gaussian_filter((rng.random((H, N)) < 0.0016 * (1 - v) ** 3).astype(float), 1.6) * 20
    a = 1 - (1 - np.clip(a, 0, .92)) * (1 - 0.30 * np.clip(sp, 0, 1)); a *= smooth(1.0, 0.85, v)
    moss = smooth(0.4, 2.2, wave(rng, (N, N), 1.8 * s, 2.0)[:H]) * smooth(0.5, 0.05, v)
    c = np.ones((H, N, 3)) * rgb((83, 73, 58)); c = mix(c, np.ones_like(c) * rgb((70, 74, 48)), 0.7 * moss)
    C[y0:y0 + H] = c; A[y0:y0 + H] = np.maximum(a, 0.45 * moss)
    A = np.clip(A, 0, 0.92); C = C * (1 + 0.03 * tone)[..., None]
    put("stain_Color", np.dstack([C, A]), "RGBA")
    put("stain_Roughness", np.ones((256, 256)) * 0.92); put("stain_Normal", np.ones((256, 256, 3)) * np.array([.5, .5, 1]))


if __name__ == "__main__":
    for k in (sys.argv[1:] or ["base", "stain"]):
        globals()[k](); print("끝", k, flush=True)
