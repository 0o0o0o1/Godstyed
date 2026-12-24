# 도시 로딩 그림 마무리: python scripts/loading_art/city/finish.py <이름> [--out 이름] [--set 키=값 ...] → exports/loading_art_city/render/<이름>.png
# 렌더(npz)에 하늘 → 안개(멀수록·낮을수록 짙음, 덩어리짐) → 빛번짐 → 색 순으로 얹음. 다시 렌더하지 않고 색·안개만 바꿀 수 있다.
import sys, os
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky as SKY
D = r"D:\god\exports\loading_art_city\render"
P = dict(expo=1.13, fog=1000.0, fogp=1.4, low=1100.0, lowh=28.0, fogmax=0.94, noise=0.45, near=95.0, bloom=0.10, sat=1.12, contrast=1.24, lift=0.0, vig=0.10, grain=0.006, sky=1.0, haze=0.92)


def blur(a, s):
    h, w = a.shape[:2]; k = max(1, int(s / 3))
    if k > 1:
        H, W = h // k, w // k; b = blur(a[:H * k, :W * k].reshape(H, k, W, k, -1).mean((1, 3)), s / k)
        return np.stack([np.asarray(Image.fromarray(b[..., i].astype(np.float32)).resize((w, h), Image.BICUBIC)) for i in range(b.shape[-1])], -1)
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); g = np.exp(-x * x / (2 * s * s)); g /= g.sum(); p = np.pad(a, ((r, r), (r, r), (0, 0)), mode="edge")
    p = np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 1, p)


def tone(x):
    a = 0.60; m = x.max(-1, keepdims=True); y = np.where(m > a, a + (1 - a) * (1 - np.exp(-(m - a) / (1 - a))), m); return x * y / np.maximum(m, 1e-6)


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def main():
    a = sys.argv[1:]; tag = a[0]
    if "--set" in a:
        for kv in a[a.index("--set") + 1:]:
            if "=" in kv:
                k, v = kv.split("="); P[k] = float(v)
    z = np.load(os.path.join(D, tag + ".npz")); C = z["C"].astype(np.float32); h, w = C.shape[:2]; al = np.clip(C[..., 3:], 0, 1); lens, pitch, yaw, depth = z["cam"]; cz = float(z["camz"])
    d = SKY.camera_dirs(w, h, lens, pitch, yaw=yaw); bg = SKY.sky(d).astype(np.float32) * P["sky"]
    dh = d.copy(); dh[..., 2] = np.clip(dh[..., 2] * 0.55, 0.03, 1); dh /= np.linalg.norm(dh, axis=-1, keepdims=True); hz = SKY.sky(dh, clouds=False).astype(np.float32) * P["sky"] * P["haze"]
    dist = np.clip((z["mist"][..., None] - (1 - al)) / np.maximum(al, 1e-3), 0, 1) * depth
    dec = np.asarray(Image.fromarray((np.clip(z["decal"].astype(np.float32), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))) / 255.0      # 바닥 데칼은 거리값이 새어 땅 거리로 바꿈
    gr = np.where(d[..., 2] < -1e-3, cz / np.maximum(-d[..., 2], 1e-3), depth); dist = dist + (np.maximum(gr[..., None], dist) - dist) * np.clip(dec * 3, 0, 1)[..., None]
    md = dist[..., 0].astype(np.float32)
    for _ in range(2):                                      # 데칼 언저리에 튀는 점 지우기
        md = np.median(np.stack([np.roll(md, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)]), 0)
    zone = np.asarray(Image.fromarray((dec * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 2; dist = np.where(zone[..., None], md[..., None], dist)
    # 안개: 고르게 깔린 것 + 땅에 깔린 것(높이 lowh 마다 1/e 로 옅어짐). 시선을 따라 더한 값
    dz = d[..., 2:]; T = np.maximum(dist - P["near"], 0); e = np.where(np.abs(dz) < 1e-4, 1e-4, dz); H = P["lowh"]
    col = np.exp(-cz / H) * (1 - np.exp(-np.clip(e * T / H, -20, 20))) / (e / H)
    az = np.arctan2(d[..., 0], d[..., 1]); el = np.arcsin(np.clip(d[..., 2], -1, 1)); lay = np.log(np.maximum(dist[..., 0], 50) / 50)
    n = SKY.fbm(az * 5.5 + lay * 2.1 + 9, el * 17 + lay * 1.3 + 4, 41, 5) - 0.5
    tau = (T / P["fog"]) ** P["fogp"] + np.maximum(col, 0) / P["low"] * np.clip(1 + n[..., None] * 2.6 * P["noise"], 0.1, 3); f = np.minimum(1 - np.exp(-tau), P["fogmax"])
    wa = np.clip(z["water"].astype(np.float32), 0, 1)[..., None]                                                # 웅덩이에 비친 먼 건물에도 같은 안개 (지평선에서 뒤집은 자리의 안개)
    hy = (0.5 + np.tan(np.radians(pitch)) * lens / 36 * w / h) * h; my = np.clip(2 * hy - np.arange(h), 0, h - 1).astype(int)
    s = 1.6 * w / 2048; fm = blur((f * al + P["fogmax"] * (1 - al)), 2 * s)[my]; fr = (0.04 + 0.96 * (1 - np.clip(-d[..., 2:], 0, 1)) ** 5) * 0.9; L = hz[my] * fr * 1.15                                  # 비친 하늘은 하늘색 x 반사율을 넘지 않게
    near_w = blur(np.asarray(Image.fromarray((wa[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))).astype(np.float32)[..., None] / 255, 5 * w / 2048)   # 물 테두리·젖은 자리의 흰 줄도 같이 누름
    C[..., :3] = C[..., :3] * (1 - near_w) + np.minimum(C[..., :3], L * (0.42 + 0.58 * wa ** 2)) * near_w
    W = blur(C[..., :3] * wa, s) / np.maximum(blur(wa, s), 1e-3)
    C[..., :3] = C[..., :3] * (1 - wa) + (W * (1 - fm) + hz[my] * fm * fr) * wa
    rgb = C[..., :3] * (1 - f) + hz * f * al
    lowsky = np.clip(np.exp(-np.maximum(el, 0)[..., None] * 9.0), 0, 1); rgb = rgb + (bg * (1 - lowsky * 0.75) + hz * lowsky * 0.75) * (1 - al)
    u = w / 2048.0; hi = np.maximum(rgb - 0.55, 0); rgb = rgb + (blur(hi, 14 * u) * .5 + blur(hi, 60 * u) * .6) * P["bloom"] * 4
    x = srgb(tone(rgb * P["expo"])); l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = l + (x - l) * P["sat"]
    x = (x - .46) * P["contrast"] + .46 + P["lift"]
    x = x + (np.array([-0.010, 0.004, 0.004]) * (1 - l) + np.array([0.012, 0.006, -0.012]) * l)                    # 어두운 곳은 청록, 밝은 곳은 크림
    yy, xx = np.mgrid[0:h, 0:w]; rr = ((xx / w - .5) / .5) ** 2 * .8 + ((yy / h - .45) / .55) ** 2 * .5; x = x * (1 - P["vig"] * np.clip(rr[..., None], 0, 1.3))
    x = x + np.random.default_rng(3).normal(0, P["grain"], (h, w, 1)); im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8))
    out = os.path.join(D, (a[a.index("--out") + 1] if "--out" in a else tag) + ".png"); im.save(out, optimize=True); print(out)


main()
