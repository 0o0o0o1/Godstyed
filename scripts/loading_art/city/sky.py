# 흐린 새벽 하늘 (numpy 만 씀). 렌더의 하늘빛과 마무리의 배경·안개 색이 같은 함수를 써서 색이 맞는다. (scripts/thumbnail/sky.py 를 본떠 색을 새로 정함)
import numpy as np

SUN_AZ, SUN_EL = 5.0, 9.0     # 카메라 앞(+Y)에서 오른쪽으로, 위로 (도). 해는 구름과 안개 뒤라 동그라미는 안 보임


def sun_dir():
    a, e = np.radians(SUN_AZ), np.radians(SUN_EL)
    return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])


def fbm(x, y, seed, oct=6):
    out, amp, tot = 0, 1.0, 0
    for o in range(oct):
        r = np.random.default_rng(seed + o).random((256, 256))
        fx, fy = np.floor(x), np.floor(y); tx, ty = x - fx, y - fy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        ix, iy = fx.astype(int) & 255, fy.astype(int) & 255; jx, jy = (ix + 1) & 255, (iy + 1) & 255
        out = out + amp * ((r[iy, ix] * (1 - tx) + r[iy, jx] * tx) * (1 - ty) + (r[jy, ix] * (1 - tx) + r[jy, jx] * tx) * ty)
        tot += amp; amp *= 0.5; x, y = x * 2.03 + 7.1, y * 2.03 + 3.7
    return out / tot


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sky(d, clouds=True):
    """d = (...,3) 단위 방향 → 선형 색. 길 끝 = 크림빛, 옆과 위로 갈수록 바랜 회녹색"""
    z = np.clip(d[..., 2], 0, 1); el = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1)))
    th = np.degrees(np.arccos(np.clip((d * sun_dir()).sum(-1), -1, 1)))
    B = lambda *c: np.broadcast_to(np.array(c), d.shape)
    far = ss(4, 62, th)
    hor = mix(B(0.74, 0.735, 0.655), B(0.40, 0.455, 0.44), far)
    c = mix(hor, B(0.235, 0.295, 0.30), ss(4, 38, el) * (0.45 + 0.55 * far))
    c = mix(c, B(0.20, 0.25, 0.265), ss(35, 80, el))
    if clouds:
        k = 1.0 / (z + 0.10); u, v = d[..., 0] * k, d[..., 1] * k
        w = fbm(u * 0.7 + 11, v * 0.9 + 5, 91, 3) - 0.5; u, v = u + w * 0.8, v + w * 0.5
        n = fbm(u * 0.85 + 23, v * 1.9 + 3, 17, 6); m = fbm(u * 0.85 + 23.12, v * 1.9 + 3.35, 17, 6)
        den = ss(0.40, 0.68, n) * ss(3, 12, el); lit = np.clip((n - m) * 5 + 0.45, 0, 1)
        dark, hot = mix(B(0.42, 0.43, 0.40), B(0.175, 0.225, 0.235), far), mix(B(0.92, 0.90, 0.80), B(0.36, 0.42, 0.41), far)
        c = mix(c, mix(dark, hot, lit), den * 0.62)
    return c + np.array([0.34, 0.315, 0.235]) * np.exp(-(th / 12.0) ** 1.4)[..., None]


def equirect(w=1024, h=512):
    u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    az, el = -(u - 0.5) * 2 * np.pi, (v - 0.5) * np.pi
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], -1)
    c = sky(d).copy(); c[el < 0] = np.array([0.16, 0.17, 0.155])
    return c


def camera_dirs(w, h, lens, pitch, yaw=0.0, sensor=36.0):
    x, y = np.meshgrid((np.arange(w) + .5) / w - .5, .5 - (np.arange(h) + .5) / h)
    x = x * sensor / lens; y = y * sensor / lens * h / w
    p = np.radians(pitch); a = np.radians(yaw)
    f = np.array([0, np.cos(p), np.sin(p)]); up = np.array([0, -np.sin(p), np.cos(p)])
    d = f + x[..., None] * np.array([1.0, 0, 0]) + y[..., None] * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return np.stack([d[..., 0] * np.cos(a) + d[..., 1] * np.sin(a), -d[..., 0] * np.sin(a) + d[..., 1] * np.cos(a), d[..., 2]], -1)
