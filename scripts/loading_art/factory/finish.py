# 공장 로딩 그림 마무리: python scripts/loading_art/factory/finish.py <이름> [--smoke 연기이름] [--out 이름] [--set 키=값 ...] → exports/loading_factory/render/<이름>.png
# 렌더(npz)에 하늘 → 굴뚝 연기 → 거리 매연 → 땅 안개 → 빛줄기 → 빛번짐 → 색 순으로 얹음 (다시 렌더하지 않고 색만 바꿀 수 있음)
import sys, os
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky as SKY
D = r"D:\god\exports\loading_factory\render"
P = dict(expo=1.0, fog=1500.0, fogp=1.15, fogmax=0.93, gden=0.0085, gh=6.5, gfar=520.0, gcol=0.72, rays=0.20, bloom=0.20, glow=1.0, lift=0.0, sat=1.08, contrast=1.22, smoke=0.75, vig=0.12, cool=0.7)


def blur(a, s):
    h, w = a.shape[:2]; k = max(1, int(s / 3))
    if k > 1:
        H, W = h // k, w // k; b = a[:H * k, :W * k].reshape(H, k, W, k, -1).mean((1, 3)); b = blur(b, s / k)
        return np.stack([np.asarray(Image.fromarray(b[..., i].astype(np.float32)).resize((w, h), Image.BICUBIC)) for i in range(b.shape[-1])], -1)
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); g = np.exp(-x * x / (2 * s * s)); g = (g / g.sum()).astype(np.float32)
    p = np.pad(a, ((r, r), (r, r), (0, 0)), mode="edge").astype(np.float32); o = np.zeros((h, p.shape[1], a.shape[2]), np.float32)
    for i in range(2 * r + 1):
        o += p[i:i + h] * g[i]
    q = np.zeros((h, w, a.shape[2]), np.float32)
    for i in range(2 * r + 1):
        q += o[:, i:i + w] * g[i]
    return q


def tone(x):
    a = 0.55; m = x.max(-1, keepdims=True); y = np.where(m > a, a + (1 - a) * (1 - np.exp(-(m - a) / (1 - a))), m); c = x * y / np.maximum(m, 1e-6)
    over = np.clip((m - 1.0) / 3.0, 0, 1) * 0.55 * np.clip(x.min(-1, keepdims=True) / np.maximum(m, 1e-6) * 6, 0.25, 1)
    return c + (y - c) * over


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def up(a, w, h):
    return np.stack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((w, h), Image.BICUBIC)) for i in range(a.shape[-1])], -1)


def main():
    a = sys.argv[1:]; tag = a[0]
    if "--set" in a:
        for kv in a[a.index("--set") + 1:]:
            if "=" in kv:
                k, v = kv.split("="); P[k] = float(v)
    z = np.load(os.path.join(D, tag + ".npz")); C = z["C"].astype(np.float32); E = z["E"].astype(np.float32); h, w = C.shape[:2]; al = np.clip(C[..., 3:], 0, 1)
    lens, pitch, yaw, depth = z["cam"]; SKY.SUN_AZ, SKY.SUN_EL = z["sun"]; camz = float(z["camz"])
    d = SKY.camera_dirs(w, h, lens, pitch).astype(np.float32); bg = SKY.sky(d).astype(np.float32)
    if "--smoke" in a:
        q = np.load(os.path.join(D, a[a.index("--smoke") + 1] + ".npz"))["C"].astype(np.float32); q = blur(q, 0.7 * q.shape[1] / 1024); q = up(q, w, h) if q.shape[1] != w else q
        sa = np.clip(q[..., 3:], 0, 1) * P["smoke"]; bg = bg * (1 - sa) + np.maximum(q[..., :3], 0) * P["smoke"]
    # 매연 색 = 그 방향 지평선 쪽 하늘 (해 둘레의 눈부심은 줄여서 용광로가 하얗게 묻히지 않게)
    dh = d.copy(); dh[..., 2] = np.clip(dh[..., 2] * 0.5, 0.03, 1); dh /= np.linalg.norm(dh, axis=-1, keepdims=True); hz = SKY.sky(dh, clouds=False).astype(np.float32); m = hz.max(-1, keepdims=True); hz = hz * np.minimum(1, 0.80 / m) ** 0.85 * np.array([1.0, 0.88, 0.80], np.float32)
    dist = np.clip((z["mist"][..., None] - (1 - al)) / np.maximum(al, 1e-3), 0, 1) * depth
    dec = np.asarray(Image.fromarray((np.clip(z["decal"].astype(np.float32), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 4
    ground = np.where(d[..., 2] < -1e-3, camz / np.maximum(-d[..., 2], 1e-3), depth)
    # 웅덩이·균열(반투명) 자리는 거리 값이 튀므로 땅까지의 거리를 계산해 넣고, 그 앞에 선 몬스터는 몬스터까지의 실제 거리를 넣음
    mon = np.clip(z["mon"].astype(np.float32), 0, 1)
    if len(z["mons"]):
        ax = d[..., 0] / d[..., 1]; q = np.array([m[0] / m[1] for m in z["mons"]]); L = np.array([float(np.hypot(*m)) for m in z["mons"]]); wd = np.array([3.6 / m[1] for m in z["mons"]]); i = np.argmin(np.abs(ax[..., None] - q) / wd, -1); dm = L[i]
    else:
        dm = ground
    dist = np.where(dec[..., None], (ground * (1 - mon) + dm * mon)[..., None], dist)
    f = np.minimum(1 - np.exp(-(dist / P["fog"]) ** P["fogp"]), P["fogmax"])
    # 땅 안개: 높이에 따라 옅어지는 층을 시선 따라 더함. 자리마다 짙고 옅게 (덩어리)
    def gfog(L):
        dz = d[..., 2:] * L; H = P["gh"]; k = np.where(np.abs(dz) < 1e-3, 1.0, (1 - np.exp(-np.clip(dz / H, -8, 60))) / np.where(np.abs(dz) < 1e-3, 1, dz / H)); mid = d[..., :2] * np.minimum(L, 260) * 0.72
        n = SKY._fbm(mid[..., 0] / 46 + 11.3, mid[..., 1] / 60 + 5.1, 71, 4); n2 = SKY._fbm(mid[..., 0] / 15 + 3.3, mid[..., 1] / 22 + d[..., 2] * 9 + 1.7, 83, 4)
        far = 1 - np.exp(-(L / 34.0) ** 2)                                      # 카메라 바로 앞은 맑게
        return 1 - np.exp(-P["gden"] * L * k * np.exp(-camz / H) * far * (0.35 + 1.5 * n[..., None] * (0.55 + 0.9 * n2[..., None])))
    gc = hz * P["gcol"] * np.array([1.12, 0.90, 0.78], np.float32)
    em = E * P["glow"]; rgb = np.maximum(C[..., :3] - E, 0) + em; rgb = rgb * (1 - f) + hz * f * al; g = gfog(np.minimum(dist, P["gfar"])); rgb = rgb * (1 - g) + gc * g * al
    gb = gfog(np.full_like(dist, P["gfar"])); rgb = rgb + (bg * (1 - gb) + gc * gb) * (1 - al)
    # 빛줄기
    sd = SKY.sun_dir(); p = np.radians(pitch); fw = sd[1] * np.cos(p) + sd[2] * np.sin(p); u_ = -sd[1] * np.sin(p) + sd[2] * np.cos(p); sx, sy = (sd[0] / fw * lens / 36 + .5) * w, (.5 - u_ / fw * lens / 36 * w / h) * h
    if P["rays"] > 0:
        q = 4 if w > 1300 else 2; s_ = bg * (1 - al); src = (s_ * np.clip(1 - 0.75 / np.maximum(s_.max(-1, keepdims=True), 1e-6), 0, 1))[::q, ::q]; hh, ww = src.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); acc = 0; tot = 0
        for i in range(56):
            t = 1 - 0.78 * i / 56; X = np.clip(((xx - sx / q) * t + sx / q), 0, ww - 1).astype(int); Y = np.clip(((yy - sy / q) * t + sy / q), 0, hh - 1).astype(int); k = 0.965 ** i; acc = acc + src[Y, X] * k; tot += k
        ray = up(blur(acc / tot, 1.5), w, h); rgb = rgb + np.maximum(ray, 0) * P["rays"] * np.array([1, .72, .42])
    u = w / 1920.0; hi = np.maximum(rgb - 1.4, 0) * 0.25; src = np.minimum(em * al * (1 - f) * (1 - g), 12) + hi
    rgb = rgb + (blur(src, 4 * u) * .5 + blur(src, 13 * u) * .36 + blur(src, 46 * u) * .34) * P["bloom"] * 4
    x = srgb(tone(rgb * P["expo"])); l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = l + (x - l) * P["sat"]; q_ = np.clip(1 - l / 0.42, 0, 1) ** 1.2 * P["cool"]; x = x * (1 - q_) + l * np.array([0.90, 0.93, 1.24]) * q_      # 그늘에 찬 기운 (주황 일색이 되지 않게)
    x = (x - .5) * P["contrast"] + .5 + P["lift"]
    yy, xx = np.mgrid[0:h, 0:w]; r2 = ((xx / w - .5) * 2) ** 2 * .7 + ((yy / h - .45) * 2) ** 2 * .3; x = np.clip(x * (1 - P["vig"] * r2[..., None]), 0, 1)
    rg = np.random.default_rng(5); x = x + rg.normal(0, 0.5 / 255, x.shape)      # 하늘에 띠가 지지 않게 아주 약한 알갱이
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); out = os.path.join(D, (a[a.index("--out") + 1] if "--out" in a else tag) + ".png"); im.save(out); print(out, im.size)


main()
