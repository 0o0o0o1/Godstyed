# 로딩 그림(상가) 마무리: python scripts/loading_art/shop/finish.py <이름> [--set 키=값 ...] [--out 이름] → exports/loading/shop/<이름>.png
# 렌더(npz)에 하늘 → 거리 안개 → 문 앞 빛무리 → 빛번짐 → 색 순으로 얹음. 다시 렌더하지 않고 색만 바꿀 수 있다. (scripts/thumbnail/finish.py 를 옮겨 고침)
import sys, os
import numpy as np
from PIL import Image, ImageFilter
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_sky as SKY
D = r"D:\god\exports\loading\shop"
P = dict(expo=1.95, fog=600.0, fogp=1.25, fogmax=0.93, fogred=0.32, glow=0.16, bloom=0.20, sat=1.05, contrast=1.10, lift=0.0, grain=1.0, vig=0.10, cool=0.07)
CX, HZ, HX = 48.0, 0.98, 36.0


def blur(a, s):
    """가우스 흐림 (큰 값은 줄여서)"""
    h, w = a.shape[:2]; k = max(1, int(s / 3))
    if k > 1:
        ph, pw = (-h) % k, (-w) % k; b = np.pad(a, ((0, ph), (0, pw), (0, 0)), mode="edge"); H, W = b.shape[0] // k, b.shape[1] // k
        b = b.reshape(H, k, W, k, -1).mean((1, 3)); b = blur(b, s / k)
        return np.stack([np.asarray(Image.fromarray(b[..., i].astype(np.float32)).resize((W * k, H * k), Image.BICUBIC))[:h, :w] for i in range(b.shape[-1])], -1)
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); g = np.exp(-x * x / (2 * s * s)); g /= g.sum(); out = 0
    p = np.pad(a, ((r, r), (0, 0), (0, 0)), mode="edge"); H = a.shape[0]
    for i, k_ in enumerate(g):
        out = out + p[i:i + H] * k_
    p = np.pad(out, ((0, 0), (r, r), (0, 0)), mode="edge"); W = a.shape[1]; out = 0
    for i, k_ in enumerate(g):
        out = out + p[:, i:i + W] * k_
    return out


def tone(x):
    """밝은 쪽만 부드럽게 눌러 따뜻한 빛 색이 바래지 않게 함"""
    a = 0.50; m = x.max(-1, keepdims=True); y = np.where(m > a, a + (1 - a) * (1 - np.exp(-(m - a) / (1 - a) * 0.75)), m); c = x * y / np.maximum(m, 1e-6)
    return c + (y - c) * np.clip((m - 1.2) / 5.0, 0, 1) * 0.75


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def main():
    a = sys.argv[1:]; tag = a[0]
    if "--set" in a:
        for kv in a[a.index("--set") + 1:]:
            if "=" in kv:
                k, v = kv.split("="); assert k in P, k; P[k] = float(v)
    z = np.load(os.path.join(D, tag + ".npz")); C = z["C"].astype(np.float32); E = z["E"].astype(np.float32); h, w = C.shape[:2]; al = np.clip(C[..., 3:], 0, 1)
    lens, yaw, sh, depth, camz = z["cam"]; d = SKY.camera_dirs(w, h, lens, yaw, sh); bg = SKY.sky(d).astype(np.float32); u = w / 2048.0
    # 안개 색 = 그 방향 지평선 쪽 하늘 (붉은 기운은 덜 섞음)
    dh = d.copy(); dh[..., 2] = np.clip(np.abs(dh[..., 2]) * 0.6, 0.05, 1); dh /= np.linalg.norm(dh, axis=-1, keepdims=True); hz = SKY.sky(dh, clouds=False).astype(np.float32)
    cool = np.array([0.105, 0.150, 0.215], np.float32); hz = cool + (hz - cool) * P["fogred"]
    dist = np.clip((z["mist"][..., None] - (1 - al)) / np.maximum(al, 1e-3), 0, 1) * depth
    dec = np.asarray(Image.fromarray((np.clip(z["decal"].astype(np.float32), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 8      # 바닥에 깐 반투명 조각은 땅까지의 거리를 계산해 넣음
    gnd = np.where(d[..., 2] < -1e-3, camz / np.maximum(-d[..., 2], 1e-3), depth); dist = np.where(dec[..., None], gnd[..., None], dist)
    f = np.minimum(1 - np.exp(-(np.maximum(dist - 60, 0) / P["fog"]) ** P["fogp"]), P["fogmax"])
    rgb = C[..., :3] * (1 - f) + hz * f * al + bg * (1 - al)
    # 문 앞 빛무리: 젖은 공기에 번진 따뜻한 빛 (문 자리에서 아래·앞으로 퍼짐)
    if P["glow"] > 0:
        ya = np.radians(yaw)

        def proj(X, Y, Z):
            rx, ry = X - 17.0, Y + 74.0; r = rx * np.cos(ya) - ry * np.sin(ya); f_ = rx * np.sin(ya) + ry * np.cos(ya)
            return (r / f_ * lens / 36 + .5) * w, (.5 + sh * w / h - (Z - camz) / f_ * lens / 36 * w / h) * h
        (ax, ay), (bx, by) = proj(37.5, 0, HZ + 8.6), proj(58.5, 0, HZ); src = np.zeros((h, w, 1), np.float32); src[int(ay):int(by), int(ax):int(bx)] = 1
        gl = blur(src, 38 * u) * .55 + blur(src, 95 * u) * .6 + blur(src, 210 * u) * .5
        rgb = rgb + gl * P["glow"] * np.array([1.0, 0.50, 0.20])
    hi = np.maximum(rgb - 0.9, 0); m = hi.max(-1, keepdims=True); hi = hi * np.minimum(1, 6 / np.maximum(m, 1e-6))
    rgb = rgb + (blur(hi, 4 * u) * .45 + blur(hi, 14 * u) * .35 + blur(hi, 48 * u) * .35) * P["bloom"] * 2
    x = srgb(tone(rgb * P["expo"])); l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = l + (x - l) * P["sat"]
    x = x * (1 + (np.array([-0.9, 0.1, 1.5]) * P["cool"]) * np.clip(1 - l * 2.2, 0, 1) * np.clip(1.15 - 3.0 * np.maximum(x[..., :1] - x[..., 2:], 0) / np.maximum(l, .03), 0, 1))      # 어두운 회색만 푸르게 (따뜻한 빛은 그대로)
    x = (x - .40) * P["contrast"] + .40 + P["lift"]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); q = ((xx / w - .5) ** 2 * 1.3 + (yy / h - .45) ** 2 * 1.0)[..., None]; x = x * (1 - P["vig"] * np.clip(q * 4, 0, 1))
    rn = np.random.default_rng(3); n = rn.normal(0, 1, (h, w, 1)) * 0.75 + rn.normal(0, 1, (h, w, 3)) * 0.35; x = np.clip(x, 0, 1) + n * P["grain"] * 1.6 / 255 * (1 - 0.5 * l)      # 어두운 하늘에 줄무늬가 안 생기게 아주 옅은 알갱이
    out = os.path.join(D, (a[a.index("--out") + 1] if "--out" in a else tag) + ".png"); Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(out, optimize=True); print(out)


main()
