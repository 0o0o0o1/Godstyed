# 썸네일 A안 마무리: python scripts/thumbnail/finish.py <이름> [--logo] [--set 키=값 ...] → exports/thumbnail/render/<이름>.png
# 렌더(npz)에 하늘 → 거리 안개 → 빛줄기 → 빛번짐 → 색 → 로고 순으로 얹음. 다시 렌더하지 않고 색만 바꿀 수 있다.
import sys, os
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky as SKY
D = r"D:\god\exports\thumbnail"
P = dict(expo=0.95, fog=230.0, fogp=1.7, fogmax=0.90, fog2=215.0, rays=0.30, bloom=0.22, red=1.1, blue=1.0, lift=0.0, sat=1.06, contrast=1.25, logo_w=0.235)


def blur(a, s):
    """가우스 흐림 (큰 값은 줄여서)"""
    h, w = a.shape[:2]; k = max(1, int(s / 3))
    if k > 1:
        H, W = h // k, w // k; b = a[:H * k, :W * k].reshape(H, k, W, k, -1).mean((1, 3)); b = blur(b, s / k)
        out = np.stack([np.asarray(Image.fromarray(b[..., i].astype(np.float32)).resize((w, h), Image.BICUBIC)) for i in range(b.shape[-1])], -1)
        return out
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); g = np.exp(-x * x / (2 * s * s)); g /= g.sum()
    p = np.pad(a, ((r, r), (r, r), (0, 0)), mode="edge")
    p = np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 1, p)


def tone(x):
    """밝은 쪽만 부드럽게 눌러 붉은 고리·주황 하늘 색이 바래지 않게 함 (0.55 아래는 그대로)"""
    a = 0.55; m = x.max(-1, keepdims=True); y = np.where(m > a, a + (1 - a) * (1 - np.exp(-(m - a) / (1 - a))), m)
    c = x * y / np.maximum(m, 1e-6)
    over = np.clip((m - 1.0) / 3.0, 0, 1) * 0.55 * np.clip(x.min(-1, keepdims=True) / np.maximum(m, 1e-6) * 6, 0.25, 1)      # 아주 밝으면 조금 희게
    return c + (y - c) * over


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def main():
    a = sys.argv[1:]; tag = a[0]
    if "--set" in a:
        for kv in a[a.index("--set") + 1:]:
            if "=" in kv:
                k, v = kv.split("="); P[k] = float(v)
    z = np.load(os.path.join(D, "render", tag + ".npz")); C = z["C"].astype(np.float32); E = z["E"].astype(np.float32)
    h, w = C.shape[:2]; al = np.clip(C[..., 3:], 0, 1); lens, pitch, yaw, depth = z["cam"]
    d = SKY.camera_dirs(w, h, lens, pitch, yaw=yaw); bg = SKY.sky(d).astype(np.float32)
    # 안개 색 = 그 방향 지평선 쪽 하늘
    dh = d.copy(); dh[..., 2] = np.clip(dh[..., 2] * 0.5, 0.03, 1); dh /= np.linalg.norm(dh, axis=-1, keepdims=True)
    hz = SKY.sky(dh, clouds=False).astype(np.float32)
    dist = np.clip((z["mist"][..., None] - (1 - al)) / np.maximum(al, 1e-3), 0, 1) * depth
    # 바닥에 깐 반투명 조각(균열·웅덩이·차선) 자리는 거리 자료가 자글거려서 땅까지의 거리를 계산해 넣음
    dec = np.asarray(Image.fromarray((np.clip(z["decal"].astype(np.float32), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 8
    ground = np.where(d[..., 2] < -1e-3, float(z["camz"]) / np.maximum(-d[..., 2], 1e-3), depth); dist = np.where(dec[..., None], ground[..., None], dist)
    f = np.minimum(1 - np.exp(-(dist / P["fog"]) ** P["fogp"]), P["fogmax"])
    fig = np.clip(z["boss"].astype(np.float32) + z["player"].astype(np.float32), 0, 1)[..., None]      # 배경만 안개를 조금 더해 사람·보스를 띄움 (땅은 빼고)
    f2 = np.minimum(1 - np.exp(-(dist / P["fog2"]) ** 1.25), P["fogmax"]); f = np.where((d[..., 2:] > -0.02), np.maximum(f, f2 * (1 - fig) + f * fig), f)
    sw, bo = z["sword"][..., None].astype(np.float32), z["boss"][..., None].astype(np.float32)
    em = E * (P["blue"] * sw + P["red"] * (1 - sw)); rgb = np.maximum(C[..., :3] - E, 0) + em
    rgb = rgb * (1 - f) + hz * f * al + bg * (1 - al)
    # 빛줄기: 해 자리에서 밝은 하늘을 방사로 번지게
    sd = SKY.sun_dir(); p = np.radians(pitch); y = np.radians(yaw)
    v = np.array([sd[0] * np.cos(y) - sd[1] * np.sin(y), sd[0] * np.sin(y) + sd[1] * np.cos(y), sd[2]])
    fw = v[1] * np.cos(p) + v[2] * np.sin(p); up = -v[1] * np.sin(p) + v[2] * np.cos(p)
    sx, sy = (v[0] / fw * lens / 36 + .5) * w, (.5 - up / fw * lens / 36 * w / h) * h
    if P["rays"] > 0:
        q = 4; s_ = bg * (1 - al); src = (s_ * np.clip(1 - 0.75 / np.maximum(s_.max(-1, keepdims=True), 1e-6), 0, 1))[::q, ::q]; hh, ww = src.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); acc = 0; tot = 0
        for i in range(48):
            t = 1 - 0.75 * i / 48; X = np.clip(((xx - sx / q) * t + sx / q), 0, ww - 1).astype(int); Y = np.clip(((yy - sy / q) * t + sy / q), 0, hh - 1).astype(int); k = 0.965 ** i; acc = acc + src[Y, X] * k; tot += k
        ray = blur(acc / tot, 1.5); ray = np.stack([np.asarray(Image.fromarray(ray[..., i].astype(np.float32)).resize((w, h), Image.BICUBIC)) for i in range(3)], -1)
        rgb = rgb + np.maximum(ray, 0) * P["rays"] * np.array([1, .72, .42])
    # 빛번짐: 빛나는 부분(붉은 고리·가슴·칼) + 아주 밝은 하늘 조금
    u = w / 1920.0; hi = np.maximum(rgb - 1.4, 0) * 0.25; src = np.minimum(em * al, 12) + hi
    bl = blur(src, 5 * u) * .5 + blur(src, 16 * u) * .36 + blur(src, 52 * u) * .34
    rgb = rgb + bl * P["bloom"] * 4
    x = tone(rgb * P["expo"]); x = srgb(x)
    l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = l + (x - l) * P["sat"]
    x = np.clip((x - .5) * P["contrast"] + .5 + P["lift"], 0, 1)
    im = Image.fromarray((x * 255 + .5).astype(np.uint8))
    if "--logo" in a:
        lg = Image.open(os.path.join(D, "tex", "74666450259435.png")).convert("RGBA"); lg = lg.crop(lg.getbbox())
        W = int(w * P["logo_w"]); lg = lg.resize((W, W * lg.height // lg.width), Image.LANCZOS)
        m = int(w * .022); base = im.convert("RGBA"); ly = Image.new("RGBA", base.size, (0, 0, 0, 0)); ly.paste(lg, (m, m))
        sh = np.asarray(ly)[..., 3:].astype(np.float32) / 255; sh = np.clip(blur(sh, 9 * u) * 1.1, 0, .62)
        b = np.asarray(im).astype(np.float32); b = b * (1 - sh) + np.array([34, 14, 6]) * sh
        im = Image.alpha_composite(Image.fromarray(b.astype(np.uint8)).convert("RGBA"), ly).convert("RGB")
    out = os.path.join(D, "render", (a[a.index("--out") + 1] if "--out" in a else tag) + ".png"); im.save(out, optimize=True); print(out)


main()
