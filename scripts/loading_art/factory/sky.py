# 노을 하늘 (numpy 만 씀). 렌더의 하늘빛과 마무리의 배경이 같은 함수를 써서 색이 맞는다.
import numpy as np

SUN_AZ, SUN_EL = 10.5, 17.0     # 카메라 앞(+Y)에서 오른쪽으로, 위로 (도) → 보스 머리·어깨 뒤에 숨음


def sun_dir():
    a, e = np.radians(SUN_AZ), np.radians(SUN_EL)
    return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])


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
    """d = (...,3) 단위 방향 → 선형 색. 해 쪽 = 금빛, 멀어질수록 장미빛 → 위쪽은 어스름한 자줏빛"""
    z = np.clip(d[..., 2], -0.05, 1)
    el = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1)))
    th = np.degrees(np.arccos(np.clip((d * sun_dir()).sum(-1), -1, 1)))
    az = np.abs((np.degrees(np.arctan2(d[..., 0], d[..., 1])) - SUN_AZ + 180) % 360 - 180)
    far = _ss(6, 44, 0.3 * az + 0.7 * th)          # 방위만 쓰면 금빛 경계가 세로 기둥으로 섬 → 해에서 둥글게 멀어지는 거리를 섞음
    B = lambda *c: np.broadcast_to(np.array(c), d.shape)
    hor = _mix(B(1.05, 0.56, 0.21), B(0.66, 0.33, 0.18), far)
    mid = _mix(B(0.95, 0.39, 0.12), B(0.36, 0.165, 0.105), far)
    c = _mix(hor, mid, _ss(1, 15, el)); c = _mix(c, B(0.105, 0.078, 0.088), _ss(11, 40, el) * (0.35 + 0.65 * far))
    c = _mix(c, B(0.30, 0.36, 0.47), _ss(60, 150, th) * 0.9)       # 해 반대쪽은 푸른 회색 (앞을 채우는 빛)
    if clouds:
        k = 1.0 / (z + 0.13); u, v = d[..., 0] * k + 0.18 * d[..., 1] * k, d[..., 1] * k
        w = _fbm(u * 0.9 + 40, v * 1.6 + 9, 31, 3) - 0.5; u = u + w * 0.9
        n = _fbm(u * 1.25 + 23, v * 2.5 + 3, 5); n2 = _fbm(u * 1.25 + 23.10, v * 2.5 + 3.24, 5)
        den = _ss(0.47, 0.66, n) * _ss(4, 13, el); lit = np.clip((n - n2) * 6 + 0.40, 0, 1)
        dark = _mix(B(0.62, 0.24, 0.10), B(0.135, 0.080, 0.072), far); hot = _mix(B(1.75, 0.92, 0.38), B(0.66, 0.31, 0.165), far)
        c = _mix(c, _mix(dark, hot, lit), den * 0.80)
    return c + np.array([0.80, 0.43, 0.13]) * np.exp(-th / 12.0)[..., None] + np.array([1.05, 0.68, 0.25]) * np.exp(-(th / 7.5) ** 2)[..., None]


def equirect(w=1024, h=512):
    """Cycles 의 원통 펼침 배치 (아래 줄부터)."""
    u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    az, el = -(u - 0.5) * 2 * np.pi, (v - 0.5) * np.pi
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], -1)
    c = sky(d)
    c[el < 0] = np.array([0.30, 0.20, 0.13])                 # 땅 쪽 (거의 안 보임)
    return c


def camera_dirs(w, h, lens, pitch, sensor=36.0, yaw=0.0):
    x, y = np.meshgrid((np.arange(w) + .5) / w - .5, .5 - (np.arange(h) + .5) / h)
    x = x * sensor / lens; y = y * sensor / lens * h / w
    p = np.radians(pitch); a = np.radians(yaw)
    f = np.array([0, np.cos(p), np.sin(p)]); up = np.array([0, -np.sin(p), np.cos(p)])
    d = f + x[..., None] * np.array([1.0, 0, 0]) + y[..., None] * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return np.stack([d[..., 0] * np.cos(a) + d[..., 1] * np.sin(a), -d[..., 0] * np.sin(a) + d[..., 1] * np.cos(a), d[..., 2]], -1)
