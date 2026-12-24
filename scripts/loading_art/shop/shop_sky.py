# 해가 막 진 하늘 (numpy 만 씀): 위는 짙은 푸른빛, 길 끝(+Y) 낮은 곳에만 붉은 기운. 렌더의 하늘빛과 마무리 배경이 같은 함수를 씀.
import numpy as np

GLOW_AZ = -2.0        # 붉은 기운의 가운데 (도, +Y 에서 오른쪽)
RED = np.array([1.00, 0.205, 0.062])


def _fbm(x, y, seed, oct=6):
    out, amp, tot = 0, 1.0, 0
    for o in range(oct):
        r = np.random.default_rng(seed + o).random((256, 256))
        fx, fy = np.floor(x), np.floor(y); tx, ty = x - fx, y - fy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        ix, iy = fx.astype(int) & 255, fy.astype(int) & 255; jx, jy = (ix + 1) & 255, (iy + 1) & 255
        out = out + amp * ((r[iy, ix] * (1 - tx) + r[iy, jx] * tx) * (1 - ty) + (r[jy, ix] * (1 - tx) + r[jy, jx] * tx) * ty)
        tot += amp; amp *= 0.5; x, y = x * 2.03 + 7.1, y * 2.03 + 3.7
    return out / tot


def _mix(a, b, t):
    return a + (b - a) * t[..., None]


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sky(d, clouds=True):
    """d = (...,3) 단위 방향 → 선형 색"""
    el = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1))); e = np.clip(el, 0, 90)
    az = (np.degrees(np.arctan2(d[..., 0], d[..., 1])) - GLOW_AZ + 180) % 360 - 180
    B = lambda *c: np.broadcast_to(np.array(c), d.shape)
    near = np.exp(-(az / 34.0) ** 2); wide = np.exp(-(az / 75.0) ** 2)
    c = _mix(B(0.135, 0.215, 0.315), B(0.052, 0.122, 0.245), _ss(0, 22, e)); c = _mix(c, B(0.020, 0.050, 0.122), _ss(16, 70, e))
    c = c * (1 - (near * np.exp(-e / 9.0))[..., None] * np.array([0.35, 0.62, 0.80]))              # 붉은 쪽 낮은 하늘은 푸른빛을 빼서 분홍이 안 되게
    c = c + np.array([0.052, 0.014, 0.020]) * (wide * np.exp(-e / 13.0))[..., None]                 # 붉은 쪽 둘레의 자줏빛
    if clouds:
        k = 1.0 / (np.clip(d[..., 2], 0, 1) + 0.16); u, v = d[..., 0] * k, d[..., 1] * k
        w = _fbm(u * 0.9 + 40, v * 1.5 + 9, 31, 3) - 0.5; u = u + w * 1.1; v = v + w * 0.4
        n = _fbm(u * 1.1 + 12, v * 2.6 + 3, 57, 6); n2 = _fbm(u * 1.1 + 12, v * 2.6 + 3.32, 57, 6)
        den = _ss(0.44, 0.64, n) * _ss(1.5, 9, el); lit = np.clip((n - n2) * 5.5 + 0.32, 0, 1)      # 붉은 빛을 아래에서 받은 가장자리
        body = B(0.060, 0.082, 0.120); hot = _mix(B(0.115, 0.135, 0.180), B(0.80, 0.21, 0.115), np.clip(near * np.exp(-e / 26.0) * 1.35, 0, 1))
        c = _mix(c, _mix(body, hot, lit), den * 0.82)
    g = near * np.exp(-(e / 6.0)) * 0.46 + np.exp(-(az / 14.0) ** 2) * np.exp(-(e / 3.6)) * 0.62
    return c + RED * g[..., None] + np.array([0.55, 0.26, 0.10]) * (np.exp(-(az / 9.0) ** 2) * np.exp(-(e / 2.2)))[..., None]


def equirect(w=1024, h=512):
    """Cycles 의 원통 펼침 배치 (아래 줄부터)."""
    u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); az, el = -(u - 0.5) * 2 * np.pi, (v - 0.5) * np.pi
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], -1); c = sky(d); c[el < 0] = np.array([0.03, 0.04, 0.055])
    return c


def camera_dirs(w, h, lens, yaw, shift_y, sensor=36.0):
    """카메라는 수평(세로줄이 곧게), 위아래는 shift 로. yaw + = 오른쪽"""
    x, y = np.meshgrid((np.arange(w) + .5) / w - .5, (.5 - (np.arange(h) + .5) / h) * h / w + shift_y); a = np.radians(yaw)
    d = np.stack([x * sensor / lens, np.ones_like(x), y * sensor / lens], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return np.stack([d[..., 0] * np.cos(a) + d[..., 1] * np.sin(a), -d[..., 0] * np.sin(a) + d[..., 1] * np.cos(a), d[..., 2]], -1)
