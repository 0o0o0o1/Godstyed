# 부활 빛줄기 그림 (2026-12-24, 사용자: "퀄리티가 낮아 스킬을 만들던 방법으로 퀄리티 높여서")
# 빛 가닥 수천 줄을 흐름(위로 솟음 + 감김 + 난류) 속에 흘려 보내고, 지나간 길을 겹쳐 그린다 (numpy + Pillow).
#   땅을 훑으며 가운데로 모여듦 → 터지며 다발 여러 개가 서로 꼬여 하늘로 → 밑동이 땅을 떠나 위로 빨려 올라감
# Blender 불꽃 시뮬레이션도 해 봤지만 뭉게구름처럼 나와 버림 (사용자가 뭉게 덩이를 싫어함)
# 결과 (exports/vfx/revive):
#   ReviveColumn1..8  1024x1024 = 칸 256x1024 네 개씩 (모두 32칸, FRAME_T 시각). 칸 = 가로 24 × 세로 96 스터드, 아래 끝 = 땅
#   ReviveGround      1024x1024 4x4 (칸 256) 위에서 본 땅 빛. 칸 = 24 × 24 스터드, 시각 GROUND_T
#   ReviveSky         256x1024 기둥 위쪽으로 이어지는 빛 가닥 (Beam 은 그림의 세로가 길이 방향. 위아래가 이어짐)
# 실행: python scripts/vfx_revive.py [preview]   (preview = 훑어보기 그림만)
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from concurrent.futures import ProcessPoolExecutor

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exports", "vfx", "revive")
T_END, DT = 1.75, 1 / 240
STEPS = int(T_END / DT)
WIDE, TALL = 24.0, 96.0           # 칸이 덮는 스터드
CW, CH = 256, 1024
SS = 2                            # 두 배로 그려 줄임
BURST = 0.24                      # 터지는 시각
FRAMES = 32
# 터질 때는 촘촘히, 사라질 때는 성기게
T0 = 0.17                         # 그 앞은 땅만 훑어 옆에서 보이는 것이 없다 (땅 그림이 맡음)
FRAME_T = T0 + (T_END - 0.03 - T0) * (np.arange(FRAMES) / (FRAMES - 1)) ** 1.15
GROUND_T = np.linspace(0.05, 0.86, 16)
SAMPLES = 340                     # 빠른 가닥이 점점이 끊겨 보이지 않게 촘촘히


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Noise:
    """이어지는 3차원 난류 (격자 난수를 부드럽게 이음)"""
    def __init__(self, rng, n=24):
        g = rng.normal(size=(3, n, n, n)).astype(np.float32)
        self.g = np.stack([gaussian_filter(c, 0.8, mode="wrap") for c in g])
        self.g /= self.g.std()

    def at(self, p, scale):
        q = (p / scale).T
        return np.stack([map_coordinates(c, q, order=1, mode="grid-wrap") for c in self.g], 1)


def simulate(seed=11):
    rng = np.random.default_rng(seed)
    # 1) 땅을 훑으며 모이는 가닥: 방향을 몇 군데로 몰아 고른 고리처럼 보이지 않게
    ng = 620
    heads = rng.uniform(0, 2 * np.pi, 9)
    ang = heads[rng.integers(0, 9, ng)] + rng.normal(0, 0.24, ng)
    rad = rng.uniform(4.5, 11.0, ng)
    p1 = np.stack([np.cos(ang) * rad, np.sin(ang) * rad, rng.uniform(0.05, 0.9, ng) ** 1.5], 1)
    b1 = rng.uniform(0.0, 0.1, ng)
    # 2) 솟는 다발: 다발마다 굵기·세기·때가 다르다
    nc, bundles = 3600, 11
    share = rng.dirichlet(np.ones(bundles) * 1.6)
    who = rng.choice(bundles, nc, p=share)
    ba, br = rng.uniform(0, 2 * np.pi, bundles), rng.uniform(0.25, 1.5, bundles)
    bs, be = rng.uniform(BURST - 0.02, BURST + 0.1, bundles), rng.uniform(0.75, 1.12, bundles)
    spread = rng.uniform(0.05, 0.3, bundles)
    c = np.stack([np.cos(ba) * br, np.sin(ba) * br], 1)[who] + rng.normal(0, 1, (nc, 2)) * spread[who, None]
    p2 = np.column_stack([c, rng.uniform(0.0, 0.5, nc)])
    u = rng.uniform(0, 1, nc) ** 1.35           # 처음에 많이
    b2 = bs[who] + u * (be - bs)[who]
    # 3) 늦게 천천히 떠오르는 빛 알갱이
    nm = 150
    a3 = rng.uniform(0, 2 * np.pi, nm)
    r3 = rng.uniform(0.3, 5.5, nm)
    p3 = np.column_stack([np.cos(a3) * r3, np.sin(a3) * r3, rng.uniform(0.1, 2.5, nm)])
    b3 = rng.uniform(BURST, 1.0, nm)

    # 4) 터질 때 땅에서 왕관처럼 튀어 오르는 가닥 (몇 갈래로 몰려 들쭉날쭉)
    ns = 760
    dirs, force = rng.uniform(0, 2 * np.pi, 13), rng.lognormal(0, 0.38, 13)
    ws = rng.integers(0, 13, ns)
    a4 = dirs[ws] + rng.normal(0, 0.13, ns)
    p4 = np.column_stack([np.cos(a4), np.sin(a4), np.ones(ns)]) * rng.uniform(0.02, 0.6, ns)[:, None]
    b4 = BURST + rng.exponential(0.035, ns) + rng.uniform(0, 0.05, 13)[ws]
    out4 = rng.uniform(16, 44, ns) * force[ws]
    lift4 = rng.uniform(4, 40, ns) * rng.uniform(0.5, 1.3, 13)[ws]
    # 5) 기둥 바깥을 크게 감아 오르는 가닥 세 묶음
    nh = 540
    wh = rng.integers(0, 3, nh)
    a5 = np.array([0.4, 2.3, 4.6])[wh] + rng.normal(0, 0.16, nh)
    r5 = np.array([2.0, 3.0, 2.5])[wh] + rng.normal(0, 0.22, nh)
    p5 = np.column_stack([np.cos(a5) * r5, np.sin(a5) * r5, rng.uniform(0.0, 0.8, nh)])
    b5 = np.array([0.27, 0.36, 0.5])[wh] + rng.uniform(0, 1, nh) ** 1.4 * np.array([0.5, 0.36, 0.45])[wh]

    P = np.concatenate([p1, p2, p3, p4, p5]).astype(np.float32)
    birth = np.concatenate([b1, b2, b3, b4, b5])
    kind = np.repeat([0, 1, 2, 3, 4], [ng, nc, nm, ns, nh])
    vel4 = np.zeros((len(P), 3), np.float32)
    vel4[kind == 3] = np.column_stack([np.cos(a4) * out4, np.sin(a4) * out4, lift4])
    turn = np.zeros(len(P)); turn[kind == 4] = np.array([13.0, 9.5, 11.5])[wh]
    rise = np.zeros(len(P)); rise[kind == 4] = np.array([92.0, 70.0, 108.0])[wh]
    keep = np.zeros(len(P)); keep[kind == 4] = np.array([2.0, 3.0, 2.5])[wh]
    N = len(P)
    life = np.where(kind == 0, rng.uniform(0.45, 0.8, N), np.where(kind == 1, rng.uniform(0.35, 0.95, N), rng.uniform(0.5, 0.9, N)))
    life = np.where(kind == 3, rng.uniform(0.22, 0.6, N), np.where(kind == 4, rng.uniform(0.5, 0.95, N), life))
    speed = np.where(kind == 1, rng.uniform(0.65, 1.2, N), rng.uniform(0.7, 1.05, N))
    trail = np.where(kind == 1, rng.uniform(0.035, 0.12, N), np.where(kind == 0, rng.uniform(0.05, 0.11, N), 0.018))
    trail = np.where(kind == 3, rng.uniform(0.05, 0.12, N), np.where(kind == 4, rng.uniform(0.07, 0.16, N), trail))
    power = np.where(kind == 1, rng.lognormal(-0.35, 0.75, N), np.where(kind == 0, rng.lognormal(-0.5, 0.6, N), rng.uniform(1.5, 4.0, N)))
    power = np.where(kind == 3, rng.lognormal(-0.15, 0.7, N), np.where(kind == 4, rng.lognormal(-0.2, 0.6, N), power))
    warm = np.clip(rng.beta(1.6, 1.6, N) + np.where(kind == 0, 0.12, 0), 0, 1)
    width = np.where(kind == 1, rng.choice([0, 1, 2], N, p=[0.66, 0.26, 0.08]), np.where(kind == 0, rng.choice([0, 1], N, p=[0.8, 0.2]), 1))
    big, fine = Noise(rng), Noise(rng)
    hist = np.empty((STEPS + 1, N, 3), np.float32)
    hist[0] = P
    for s in range(STEPS):
        t = s * DT
        on = t >= birth
        r = np.hypot(P[:, 0], P[:, 1]) + 1e-4
        ux, uy = P[:, 0] / r, P[:, 1] / r
        z = P[:, 2]
        up = smooth(BURST - 0.05, BURST + 0.06, t)
        core = np.exp(-(r / (2.0 + 0.03 * z)) ** 2)
        surge = 1 + 0.35 * np.exp(-((t - BURST - 0.05) / 0.1) ** 2) + 0.55 * smooth(1.0, 1.5, t)
        vz = 175 * up * core * (0.2 + 0.8 * smooth(0, 16, z)) * speed * surge
        # 감김: 땅에서는 안쪽으로 빨려 들고, 위에서는 다발끼리 꼬인다
        swirl = np.where(kind == 0, 16 * smooth(0, 0.2, t) * speed, 0) + up * core * r * 15 * (1 - 0.45 * smooth(10, 70, z))
        pull = np.where(kind == 0, -(14 + 170 * smooth(0.0, 0.26, t)) * speed * smooth(0.2, 2.5, r) * (1 - smooth(2, 9, z)), 0)
        pull += np.where(kind == 1, -(r - (0.9 + 0.026 * z)) * 4.0 * core, 0)
        n1 = big.at(P + np.array([0, 0, -60 * t], np.float32) + 100, 7.0)
        n2 = fine.at(P + np.array([0, 0, -95 * t], np.float32) + 200, 2.6)
        amp = np.where(kind == 1, 2.0 + 13 * smooth(6, 80, z) + 9 * smooth(0.9, 1.6, t), np.where(kind == 0, 7.0, 9.0))[:, None]
        v = np.stack([ux * pull - uy * swirl, uy * pull + ux * swirl, vz], 1) + (n1 + n2 * 0.55) * amp * np.array([1, 1, 0.5])
        v[:, 2] += np.where(kind == 2, 13 * speed, 0)
        # 튀어 오른 가닥: 빨리 느려지고 끝이 위로 말려 기둥 쪽으로 끌린다
        lag = np.maximum(t - birth, 0)
        slow = np.exp(-lag * 5.5)[:, None]
        k3 = (kind == 3)[:, None]
        bend = np.stack([-ux * 26 * lag, -uy * 26 * lag, 70 * lag], 1)
        v = np.where(k3, vel4 * slow + bend + (n1 + n2 * 0.55) * 6.0 * smooth(0.02, 0.3, lag)[:, None], v)
        # 크게 감아 오르는 가닥: 반지름을 지키며 돌고, 위로 갈수록 풀린다
        k4 = (kind == 4)[:, None]
        w4 = turn * (1 - 0.45 * smooth(20, 80, z))
        hold = (keep + 0.022 * z - r) * 9
        helix = np.stack([ux * hold - uy * w4 * r, uy * hold + ux * w4 * r, rise * (0.35 + 0.65 * smooth(0, 10, z)) * speed * (1 + 0.5 * smooth(1.0, 1.5, t))], 1)
        v = np.where(k4, helix + (n1 + n2 * 0.5) * (2.5 + 7 * smooth(10, 80, z))[:, None], v)
        P = np.where(on[:, None], P + v * DT, P).astype(np.float32)
        P[:, 2] = np.maximum(P[:, 2], 0.03)
        hist[s + 1] = P
    return dict(hist=hist, birth=birth, life=life, trail=trail, power=power, warm=warm, width=width, kind=kind)


HOT = np.array([1.0, 0.87, 0.56])     # 흰 금빛
AMBER = np.array([1.0, 0.37, 0.055])   # 짙은 호박색


def splat(D, t, view):
    """t 순간의 모든 가닥을 더해 그린다. 반환 (h, w, 3) 밝기 (선형)"""
    age = t - D["birth"]
    alive = (age > 0.004) & (age < D["life"] + D["trail"])
    idx = np.nonzero(alive)[0]
    w, h = (CW * SS, CH * SS) if view == "side" else (CW * SS, CW * SS)
    img = np.zeros((3, h, w, 3), np.float32)
    if len(idx) == 0:
        return img.sum(0)
    k = np.linspace(0, 1, SAMPLES)[None]              # 0 = 머리, 1 = 꼬리
    length = np.minimum(D["trail"][idx], age[idx])[:, None]
    ts = np.clip((t - k * length) / DT, 0, STEPS - 1.001)
    i0 = ts.astype(int)
    f = (ts - i0)[..., None]
    q = D["hist"][i0, idx[:, None]] * (1 - f) + D["hist"][i0 + 1, idx[:, None]] * f
    a = np.clip(age[idx] / D["life"][idx], 0, 1)
    glow = smooth(0, 0.08, a) * (1 - smooth(0.45, 1.0, a))
    # 긴 가닥은 한 점이 옅어지지 않게 화면에서의 길이로 보정
    px = CW * SS / WIDE
    seg = np.linalg.norm(np.diff(q[..., [0, 2]] if view == "side" else q[..., [0, 1]], axis=1), axis=2).sum(1) * px
    e = (D["power"][idx] * glow * np.clip(seg / SAMPLES, 0.25, 3.0))[:, None] * (1 - k) ** 0.8 * smooth(0, 0.06, k + 0.02)
    if view == "side":
        X, Y = (q[..., 0] / WIDE + 0.5) * w, (1 - q[..., 2] / TALL) * h - 3 * SS
        e = e * (0.75 + 0.25 * np.clip(-q[..., 1], -1, 1))     # 앞쪽이 조금 더 밝게
    else:
        X, Y = (q[..., 0] / WIDE + 0.5) * w, (0.5 - q[..., 1] / WIDE) * h
        e = e * (1 - smooth(3, 14, q[..., 2]))
        # 기둥·감아 오르는 가닥은 위에서 보면 동그란 고리로 보여 뺀다
        e = e * np.isin(D["kind"][idx], (0, 2, 3))[:, None]
    col = HOT[None] * (1 - D["warm"][idx])[:, None] + AMBER[None] * D["warm"][idx][:, None]
    for layer in range(3):
        m = D["width"][idx] == layer
        if not m.any():
            continue
        x, y, en = X[m].ravel(), Y[m].ravel(), e[m]
        ok = (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2)
        xi, yi = x.astype(int), y.astype(int)
        fx, fy = x - xi, y - yi
        for ch in range(3):
            ee = (en * col[m][:, ch][:, None]).ravel()
            for dx, dy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                img[layer, ..., ch] += np.bincount(((yi + dy) * w + xi + dx)[ok], (ee * ww)[ok], minlength=w * h).reshape(h, w)
    out = np.zeros((h, w, 3), np.float32)
    for ch in range(3):
        thin, mid, fat = img[0, ..., ch], img[1, ..., ch], img[2, ..., ch]
        sharp = gaussian_filter(thin, 0.75) * 1.0 + gaussian_filter(mid, 1.7) * 1.9 + gaussian_filter(fat, 4.0) * 3.2
        halo = gaussian_filter(thin + mid + fat, 9) * 0.55 + gaussian_filter(thin + mid + fat, 26) * 0.42
        out[..., ch] = sharp + halo * (1.0 if ch == 0 else 0.8 if ch == 1 else 0.55)
    return out


def finish(lin, view, gain):
    h, w = lin.shape[:2]
    lin = lin.reshape(h // SS, SS, w // SS, SS, 3).mean((1, 3)) * gain
    h, w = lin.shape[:2]
    x = np.abs(np.linspace(-1, 1, w))
    if view == "sky":
        pass
    elif view == "side":
        y = np.linspace(1, 0, h)                       # 0 = 땅
        lin = lin * ((1 - smooth(0.8, 0.99, x))[None] * ((1 - smooth(0.74, 0.985, y)) * smooth(0, 0.006, y))[:, None])[..., None]
    else:
        lin = lin * (1 - smooth(0.78, 0.98, np.hypot(*np.meshgrid(x, x))))[..., None]
    rgb = 1 - np.exp(-lin)
    a = rgb.max(-1)
    col = rgb / np.maximum(a, 1e-4)[..., None]
    a = np.clip((a - 0.012) / 0.988, 0, 1)
    col = np.where(a[..., None] > 0.002, col, HOT)     # 빈 곳도 금빛으로 (가장자리가 검게 뜨지 않게)
    return (np.clip(np.dstack([col ** (1 / 1.35), a ** (1 / 1.35)]), 0, 1) * 255 + 0.5).astype(np.uint8)


_D = None
def _init():
    global _D
    _D = simulate()


def _frame(job):
    view, t, gain = job
    return finish(splat(_D, t, view), view, gain)


def sky(seed=5):
    """기둥 위로 이어지는 빛 가닥 (가로 = 하늘 쪽, 양 끝이 이어짐)"""
    rng = np.random.default_rng(seed)
    w, h = 2048, 512
    img = np.zeros((h, w, 3), np.float32)
    for i in range(300):
        n = int(rng.uniform(0.12, 0.55) * w)
        x = rng.uniform(0, w) + np.arange(n * 2) / 2
        th = x / w * 2 * np.pi
        mid = rng.normal(0, 0.13)
        y = mid + sum(rng.normal(0, 0.075 / k) * np.sin(k * th + rng.uniform(0, 6.3)) for k in (1, 2, 3, 5))
        u = np.linspace(0, 1, n * 2)
        e = rng.lognormal(-0.3, 0.8) * u ** 0.7 * (1 - smooth(0.93, 1, u)) * np.exp(-(y / 0.3) ** 2)
        c = HOT + (AMBER - HOT) * rng.beta(1.6, 1.6)
        yy = (y * 0.5 + 0.5) * h
        yi, xi = yy.astype(int), x.astype(int) % w
        ok = (yi > 0) & (yi < h - 2)
        for dy, ww in ((0, 1 - (yy - yi)), (1, yy - yi)):
            np.add.at(img, ((yi + dy)[ok], xi[ok]), (e * ww)[ok, None] * c)
    out = sum(gaussian_filter(img, (s, s, 0), mode=("constant", "wrap", "nearest")) * g for s, g in ((0.8, 1.0), (7, 0.7), (24, 0.5)))
    y = np.abs(np.linspace(-1, 1, h))
    return finish((out * (1 - smooth(0.6, 0.97, y))[:, None, None]).reshape(h, w, 3), "sky", 1.5)


def over(im, bg=(26, 27, 31)):
    a = im[..., 3:4] / 255.0
    return (im[..., :3] * a + np.array(bg) * (1 - a)).astype(np.uint8)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    preview = "preview" in sys.argv
    side_t = FRAME_T[::3] if preview else FRAME_T
    jobs = [("side", t, 0.26) for t in side_t] + [("top", t, 0.3) for t in (GROUND_T[::2] if preview else GROUND_T)]
    with ProcessPoolExecutor(6, initializer=_init) as ex:
        ims = list(ex.map(_frame, jobs))
    side, top = ims[:len(side_t)], ims[len(side_t):]
    Image.fromarray(np.concatenate([over(i) for i in side], 1)).resize((len(side) * 150, 600), Image.LANCZOS).save(os.path.join(OUT, "_preview_side.png"))
    Image.fromarray(np.concatenate([over(i) for i in top], 1)).save(os.path.join(OUT, "_preview_top.png"))
    if not preview:
        Image.fromarray(np.rot90(sky()).copy(), "RGBA").save(os.path.join(OUT, "ReviveSky.png"))
        for s in range(FRAMES // 4):
            Image.fromarray(np.concatenate(side[s * 4:s * 4 + 4], 1), "RGBA").save(os.path.join(OUT, "ReviveColumn%d.png" % (s + 1)))
        Image.fromarray(np.concatenate([np.concatenate(top[r * 4:r * 4 + 4], 1) for r in range(4)], 0), "RGBA").save(os.path.join(OUT, "ReviveGround.png"))
    print("완료", len(side), len(top), "가려짐 최대", [int(i[..., 3].max()) for i in side][:12])
