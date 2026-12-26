# 상가 보스 셔터 폭발 전용 플립북 그림 (2026-12-26)
#   BurstSmoke1 / BurstSmoke2  8x8 = 64칸(128px)  밀려 나와 말리며 찢겨 흩어지는 먼지 덩이, 중립 회색
#   BurstFire                  4x4 = 16칸(256px)  흰 주황 심 → 주황 → 검붉게 식는 폭발
#   BurstSpark                 4x4 = 16가지(256px) 불티 줄기 (움직임 없음, 칸마다 다른 모양, 위쪽 = 날아가는 앞)
# 1) 시뮬 (Blender 유체, 창 없는 실행):  vfx_boss_burst_sim.py  → 프레임마다 농도·온도 격자
# 2) 그림 (이 파일, 일반 파이썬 + numpy/scipy/PIL): 격자를 정면에서 직접 적분해 빛·그늘을 굽고 시트로 묶음
#      python scripts/vfx_boss_burst.py shade <종류|spark> <작업 폴더> [출력 폴더]
#      python scripts/vfx_boss_burst.py check <시트.png...>
#      python scripts/vfx_boss_burst.py preview <출력 폴더>   (칸 미리보기)  /  mock [wall]  (틈 앞 모의 장면)
import sys, os, glob
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "exports", "vfx", "boss_burst")
NAMES = {"smoke1": "BurstSmoke1", "smoke2": "BurstSmoke2", "fire": "BurstFire", "spark": "BurstSpark"}
GRID = {"BurstSmoke1": 8, "BurstSmoke2": 8, "BurstFire": 4, "BurstSpark": 4}


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ───────── 시트로 묶기 ─────────
def down2(pm):
    h, w = pm.shape[:2]
    return pm.reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3))


def save_sheet(cells, name, out):
    """cells: 미리 곱한(premultiplied) RGBA 0..1. 곱을 풀고, 투명한 곳은 가장 가까운 그림 색으로 채움"""
    g, c = GRID[name], cells[0].shape[0]
    sheet = np.zeros((g * c, g * c, 4), np.float32)
    acc = sum(x[..., :3].sum((0, 1)) for x in cells) / max(1e-6, sum(x[..., 3].sum() for x in cells))
    for i, pm in enumerate(cells):
        a = pm[..., 3]
        rgb = np.where(a[..., None] > 1e-4, pm[..., :3] / np.maximum(a[..., None], 1e-4), 0)
        solid = a > 6 / 255
        if solid.any():
            idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
            fill = rgb[idx[0], idx[1]]
            for ch in range(3):
                fill[..., ch] = np.where(solid, rgb[..., ch], ndi.gaussian_filter(fill[..., ch], 3))
            rgb = fill
        else:
            rgb = np.broadcast_to(acc, rgb.shape)
        r, q = divmod(i, g)
        sheet[r * c:(r + 1) * c, q * c:(q + 1) * c] = np.dstack([rgb, a])
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, name + ".png")
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(p)
    print("저장", p, flush=True)
    return p


# ───────── 격자 → 그림 ─────────
def frames_of(kind, work):
    f = sorted(glob.glob(os.path.join(work, kind, "raw", "f*.npz")))
    if not f:
        sys.exit("시뮬 결과 없음: " + kind)
    return f


_ball = {}


def load_density(f, ball=True):
    """시뮬 상자를 채운 연기가 네모나게 보이지 않게, 울퉁불퉁한 공 모양으로 바깥을 옅게 함"""
    d = np.load(f)["density"].astype(np.float32)
    n = d.shape[0]
    if not ball:                # 불덩이: 짧아서 상자를 채우기 전에 끝남 → 벽 가까이만 옅게
        e = np.minimum(np.arange(n), np.arange(n)[::-1]) / n
        m = sstep(e, 0.015, 0.17).astype(np.float32)
        return d * m[:, None, None] * m[None, :, None] * m[None, None, :]
    if n not in _ball:
        g = (np.arange(n, dtype=np.float32) + 0.5) / n - 0.5
        rr = np.sqrt(g[:, None, None] ** 2 + g[None, :, None] ** 2 + g[None, None, :] ** 2)
        rng = np.random.default_rng(77)
        lump = sum(w * ndi.zoom(rng.random((k, k, k), np.float32), n / k, order=1)[:n, :n, :n] for k, w in ((5, 1.0), (11, 0.6), (24, 0.35))) / 1.95
        _ball[n] = 1 - sstep(rr + 0.34 * (lump - 0.5), 0.27, 0.46)
    return d * _ball[n]


def framing(files, fill, ball=True):
    """모든 프레임이 칸 안에 들어오는 가운데·반지름 (격자 비율 0..1). 멀리 튄 아주 옅은 연기는 빼고 잡음"""
    acc = None
    for f in files[::3] + files[-1:]:
        d = load_density(f, ball).sum(1)
        d = d / max(d.max(), 1e-6)
        acc = d if acc is None else np.maximum(acc, d)
    occ = np.argwhere(acc > 0.08) / acc.shape[0]
    lo, hi = occ.min(0), occ.max(0)
    cx, cz = (lo + hi) / 2
    # 귀퉁이는 비므로 원 반지름으로
    r = np.percentile(np.hypot(occ[:, 0] - cx, occ[:, 1] - cz), 99)
    print("틀: 가운데 %.2f %.2f 반지름 %.2f" % (cx, cz, r), flush=True)
    return cx, cz, r / fill


def sample_view(vol, fr, px, rows=slice(None)):
    """격자(x,y,z) → (줄=위에서 아래, 칸=x, 깊이=y). 카메라는 -y 쪽"""
    n = vol.shape[0]
    cx, cz, r = fr
    s = (np.arange(px) + 0.5) / px * 2 - 1
    xi, zi = (cx + s * r) * n - 0.5, (cz - s[rows] * r) * n - 0.5

    def lin(v, ii, ax):
        i0 = np.floor(ii).astype(int)
        w = (ii - i0).astype(np.float32)
        ok = (i0 >= 0) & (i0 < n - 1)
        i0 = np.clip(i0, 0, n - 2)
        sh = [1, 1, 1]
        sh[ax] = -1
        # 부드러운 보간 (격자 티 줄이기)
        w = (w * w * (3 - 2 * w) * 0.5 + w * 0.5).reshape(sh)
        return (np.take(v, i0, ax) * (1 - w) + np.take(v, i0 + 1, ax) * w) * ok.reshape(sh)

    v = lin(lin(vol, zi, 2), xi, 0)
    return v.transpose(2, 0, 1)


def integrate(dens, chans, fr, px, k):
    """앞에서 뒤로 쌓기. 메모리를 아끼려고 줄 묶음으로 나눔 → (가림, 채널별 합)"""
    A, C = np.zeros((px, px), np.float32), np.zeros((px, px, len(chans)), np.float32)
    for y in range(0, px, 32):
        rows = slice(y, y + 32)
        step = sample_view(dens, fr, px, rows) * k
        if step.max() <= 0:
            continue
        w = np.exp(step - np.cumsum(step, 2)) * (1 - np.exp(-step))
        A[rows] = w.sum(2)
        for j, c in enumerate(chans):
            C[rows, :, j] = (w * sample_view(c, fr, px, rows)).sum(2)
    return A, C


def light_tau(d, dx, dy):
    """위에서 비스듬히 내려오는 빛이 지나온 두께. 한 층 내려올 때마다 (dx, dy) 칸 밀림"""
    tau = np.zeros_like(d)
    cur = np.zeros(d.shape[:2], np.float32)
    for z in range(d.shape[2] - 1, -1, -1):
        cur = ndi.shift(cur, (dx, dy), order=1, mode="constant")
        tau[:, :, z] = cur + d[:, :, z] * 0.5
        cur = cur + d[:, :, z]
    return tau


def edge_mask(px, a, b):
    s = (np.arange(px) + 0.5) / px * 2 - 1
    return 1 - sstep(np.hypot(*np.meshgrid(s, s)), a, b)


def breakup(n, seed):
    """찢기는 결: 크기 다른 노이즈를 겹친 0..1 격자"""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n, n), np.float32)
    for k, w in ((10, 1.0), (20, 0.6), (40, 0.35)):
        out += w * ndi.zoom(rng.random((k, k, k), np.float32), n / k, order=1)[:n, :n, :n]
    lo, hi = np.percentile(out, (2, 98))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def shade_smoke(kind, work, out):
    from progress import track
    files = frames_of(kind, work)
    n = np.load(files[0])["density"].shape[0]
    fr = framing(files[:35], 0.84)
    px = 256
    mask = edge_mask(px, 0.80, 0.93)
    tear = breakup(n, 3 if kind == "smoke1" else 8)
    cells = []
    for i in track(range(64), "연기 그림 " + kind):
        t = i / 63
        # 이미 부푼 덩이에서 시작해 앞쪽은 빠르게, 뒤는 느리게 (작은 공이 떠 있는 듯한 처음을 건너뜀)
        q = 6 + 28 * (1 - (1 - t) ** 1.45)
        j = min(int(q), len(files) - 2)
        d = load_density(files[j]) * (1 - q + j) + load_density(files[j + 1]) * (q - j)
        # 옅어지면서 결대로 찢김: 문턱이 노이즈를 따라 오름
        top = np.percentile(d[d > 0.03], 90) if (d > 0.03).any() else 1.0
        er = sstep(t, 0.25, 1.0)
        d = np.maximum(d - top * er * (0.02 + 1.0 * tear), 0)
        d = np.minimum(d, top * (1.6 - 0.9 * er))           # 가운데 짙은 심을 눌러 고르게 흩어짐
        d *= sstep(t, -0.006, 0.11) ** 1.5 * (1 - sstep(t, 0.55, 1.0))
        if i == 63:
            d[:] = 0
        k = 26.0 / n            # 격자 크기와 상관없는 짙기
        dd = d * k
        tau = light_tau(dd, 0.45, 0.55)
        amb = ndi.gaussian_filter(dd, n * 0.035) * n * 0.10
        # 여러 번 튕긴 빛 흉내: 깊이 들어갈수록 천천히 어두워지는 항을 더함
        lit = 0.62 * np.exp(-tau * 1.1) + 0.30 * np.exp(-tau * 0.28)
        shade = 0.13 + 0.80 * lit + 0.22 * np.exp(-amb * 1.6)
        a, c = integrate(dd, [shade.astype(np.float32)], fr, px, 1.5)
        c = c[..., 0]
        pm = np.dstack([c, c, c, a]) * mask[..., None]
        cells.append(down2(np.clip(pm, 0, 1).astype(np.float32)))
    return save_sheet(cells, NAMES[kind], out)


# 식는 색 (0 = 꺼짐, 1 = 가장 뜨거움) — 빛 세기(선형)
HOT = np.array([[0, 0, 0, 0], [0.12, 0.05, 0.004, 0.003], [0.28, 0.42, 0.035, 0.010], [0.48, 1.5, 0.28, 0.03],
                [0.70, 3.2, 1.15, 0.16], [0.88, 5.0, 2.9, 0.95], [1.0, 6.5, 4.8, 2.6]], np.float32)


def shade_fire(work, out):
    from progress import track
    files = frames_of("fire", work)
    n = np.load(files[0])["density"].shape[0]
    fr = framing(files[:20], 0.84, False)
    px = 512
    mask = edge_mask(px, 0.80, 0.93)
    tear = breakup(n, 21)
    cells = []
    for i in track(range(16), "불덩이 그림"):
        t = i / 15
        fi = min(int(round(i * 1.6)), len(files) - 1)
        d = load_density(files[fi], False)
        tmp = np.load(files[fi])["heat"].astype(np.float32)
        tmp = ndi.zoom(tmp, n / tmp.shape[0], order=1)
        # 온도: 덩이마다 다른 시뮬 온도 + 잔결. 껍질은 먼저 식고 깊은 틈이 뜨거움, 시간이 가며 결대로 식음
        cool = 0.55 * t + 0.45 * sstep(t, 0.05, 1.1)
        fine = d - ndi.gaussian_filter(d, n * 0.02)
        core = ndi.gaussian_filter(d, n * 0.03)
        heat = 0.30 * tmp + 0.34 * core + 0.30 * fine + 0.55 * (tear - 0.5)
        heat = np.clip(heat * (1.10 - 0.62 * cool) + 0.10 - cool * 0.20, 0, 1)
        if i == 0:
            heat *= 0.7
        # 처음엔 가운데 작은 불씨에서 시작
        body = d * sstep(t, -0.05, 0.22) * (0.22 * sstep(core, 0.35, 1.0) if i == 0 else 1)
        body = np.maximum(body - cool * (0.03 + 0.42 * tear), 0) * (1 - sstep(t, 0.62, 1.0))
        body *= 0.25 + 0.75 * sstep(heat, 0.02, 0.22)      # 다 식은 곳은 검은 그을음으로 남지 않고 사라짐
        if i == 15:
            body[:] = 0
        k = 17.0 / n
        a, em = integrate(body * k, [np.interp(heat, HOT[:, 0], HOT[:, j]).astype(np.float32) for j in (1, 2, 3)], fr, px, 1.6)
        rgb = 1 - np.exp(-em * 0.62)
        rgb = rgb ** (1 / 1.6)
        alpha = np.maximum(a, rgb.max(2) * sstep(a, 0.0, 0.25))
        rgb = np.maximum(rgb, np.array([0.16, 0.035, 0.015]) * alpha[..., None])   # 식은 끝도 검붉게
        pm = np.dstack([np.minimum(rgb, alpha[..., None]), alpha]) * mask[..., None]
        cells.append(down2(np.clip(pm, 0, 1).astype(np.float32)))
    return save_sheet(cells, NAMES["fire"], out)


# ───────── 불티 줄기 ─────────
def shade_spark(out):
    px = 512
    yy, xx = np.mgrid[0:px, 0:px].astype(np.float32)
    X, Y = (xx + 0.5) / px * 2 - 1, 1 - (yy + 0.5) / px * 2   # Y 위 = 앞
    cells = []
    for i in range(16):
        rng = np.random.default_rng(900 + i)
        E = np.zeros((px, px), np.float32)      # 세기
        H = np.zeros((px, px), np.float32)      # 뜨거움

        def streak(p0, ang, length, width, heat, breaks):
            nonlocal E, H
            m = 260
            u = np.linspace(0, 1, m)            # 0 = 머리, 1 = 꼬리
            wob = ndi.gaussian_filter1d(rng.normal(size=m), 26) * 26 ** 0.5
            kink = np.where(u > rng.uniform(0.3, 0.7), rng.normal(0, 0.10), 0)
            th = ang + rng.normal(0, 0.10) * u + wob * 0.05 + ndi.gaussian_filter1d(kink, 5)
            sx = p0[0] - np.cumsum(np.sin(th)) * length / m
            sy = p0[1] - np.cumsum(np.cos(th)) * length / m
            flick = np.clip(ndi.gaussian_filter1d(rng.normal(size=m), 15) * 15 ** 0.5, -0.9, 0.9)
            wd = width * (np.minimum(1, u / 0.10 + 0.30)) * (1 - u) ** 0.75 * (1 + 0.22 * flick)
            it = (1 - u) ** 0.8 * (1 + 0.35 * flick)
            for _ in range(breaks):             # 군데군데 끊겨 방울로
                c, w = rng.uniform(0.35, 0.95), rng.uniform(0.008, 0.03)
                it *= 1 - np.exp(-((u - c) / w) ** 2)
            wd, it = np.maximum(wd, 0.0025), np.maximum(it, 0)
            for a, b, w, q, uu in zip(sx, sy, wd, it, u):
                r = 7 * w
                x0, x1 = int((a - r + 1) / 2 * px), int((a + r + 1) / 2 * px) + 2
                y0, y1 = int((1 - b - r) / 2 * px), int((1 - b + r) / 2 * px) + 2
                x0, y0 = max(x0, 0), max(y0, 0)
                q2 = ((X[y0:y1, x0:x1] - a) ** 2 + (Y[y0:y1, x0:x1] - b) ** 2) / (w * w)
                g = q * (np.exp(-q2) + 0.05 * np.exp(-q2 / 9))
                E[y0:y1, x0:x1] = np.maximum(E[y0:y1, x0:x1], g)
                H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], g * heat * (1 - 0.65 * uu))

        L = rng.uniform(0.95, 1.6)
        W = rng.uniform(0.012, 0.024)
        top = (rng.uniform(-0.04, 0.04), min(0.80, L / 2 + 0.05))
        streak(top, rng.normal(0, 0.03), L, W, 1.0, int(rng.integers(0, 4)))
        kind = i % 4
        if kind == 1:                           # 쇳조각이 갈라지며 튐
            for _ in range(int(rng.integers(1, 3))):
                y = top[1] - L * rng.uniform(0.25, 0.55)
                streak((top[0] + rng.uniform(-0.12, 0.12), y + 0.12), rng.choice((-1, 1)) * rng.uniform(0.2, 0.45), L * rng.uniform(0.18, 0.32), W * 0.6, 0.8, 1)
        if kind in (2, 3):                      # 곁에 따라오는 잔 불티
            for _ in range(int(rng.integers(2, 5))):
                streak((rng.uniform(-0.16, 0.16), top[1] - L * rng.uniform(0.1, 0.8)), rng.normal(0, 0.1), rng.uniform(0.05, 0.22), W * rng.uniform(0.3, 0.6), 0.7, 0)
        E, H = np.clip(E, 0, 1), np.clip(H, 0, 1)
        em = np.dstack([np.interp(H ** 0.8, HOT[:, 0], HOT[:, j]) for j in (1, 2, 3)])
        rgb = (1 - np.exp(-em * 1.1)) ** (1 / 1.6)
        rgb = np.maximum(rgb, np.array([0.55, 0.12, 0.03]) * E[..., None])
        a = np.clip(np.maximum(rgb.max(2), E), 0, 1) * edge_mask(px, 0.84, 0.95) * sstep(E, 0.004, 0.05)
        rgb = np.minimum(rgb, 1) * (a / np.maximum(np.maximum(rgb.max(2), E), 1e-5))[..., None]
        cells.append(down2(np.dstack([np.minimum(rgb, a[..., None]), a]).astype(np.float32)))
    return save_sheet(cells, NAMES["spark"], out)


# ───────── 숫자 검사 ─────────
def cells_of(path):
    s = np.asarray(Image.open(path)).astype(np.float32) / 255
    g = GRID[os.path.splitext(os.path.basename(path))[0]]
    c = s.shape[0] // g
    return [s[r * c:(r + 1) * c, q * c:(q + 1) * c] for r in range(g) for q in range(g)]


def check(path):
    name = os.path.splitext(os.path.basename(path))[0]
    cs = cells_of(path)
    c = cs[0].shape[0]
    bad = []
    pad = c
    for x in cs:
        o = np.argwhere(x[..., 3] > 0)
        if len(o):
            pad = min(pad, o.min(), c - 1 - o.max())
    if pad < (6 if c == 128 else 10):
        bad.append("여백 %d" % pad)
    # 한 줄(칸)에서 알파가 한꺼번에 뚝 끊기는 곳 = 벽·칸에 잘린 자국
    cut = 0.0
    for x in cs:
        a = x[..., 3]
        for v in (a, a.T):
            jump = np.abs(np.diff(v, axis=0))
            cut = max(cut, float(((jump > 0.03) & (np.minimum(v[1:], v[:-1]) < 0.01)).sum(1).max()) / c)
    if cut > 0.12 and name != "BurstSpark":      # 불티는 줄기 자체가 세로로 곧음
        bad.append("곧게 잘린 가장자리 %.2f" % cut)
    # 네모꼴: 가로·세로 어느 칸에서나 테두리가 곧게 이어지면 (넓이 / 둘레 상자) 가 1 에 가까움. 동그라미 0.79, 찢긴 덩이 0.5~0.75
    box = 0.0
    for x in cs:
        o = x[..., 3] > 0.35 * x[..., 3].max()
        if x[..., 3].max() > 0.1:
            i, j = np.flatnonzero(o.any(1)), np.flatnonzero(o.any(0))
            box = max(box, float(o.sum() / ((np.ptp(i) + 1) * (np.ptp(j) + 1))))
    if box > 0.76 and "Smoke" in name:            # 약한 검사 (네모난 첫 판이 0.78~0.79) → 뒤쪽 칸은 꼭 눈으로 볼 것
        bad.append("네모꼴 %.2f" % box)
    dark = min(float(x[..., :3].max(2)[x[..., 3] == 0].min()) for x in cs)
    if dark < 0.02:
        bad.append("투명 칸 색이 검정 %.3f" % dark)
    A = np.array([x[..., 3].sum() for x in cs]) / c / c
    info = "%s: 칸 %d(%dpx) 여백 %dpx 투명 자리 최소 밝기 %.2f 곧은 자국 %.2f 네모꼴 %.2f" % (name, len(cs), c, pad, dark, cut, box)
    if name != "BurstSpark":
        yy, xx = np.mgrid[0:c, 0:c]
        w = [np.maximum(x[..., 3], 1e-9) for x in cs]
        cen = np.array([[(v * xx).sum() / v.sum(), (v * yy).sum() / v.sum()] for v in w]) / c
        rad = np.array([np.sqrt((v * ((xx / c - p[0]) ** 2 + (yy / c - p[1]) ** 2)).sum() / v.sum()) for v, p in zip(w, cen)])
        diff = np.array([np.abs(cs[i + 1][..., 3] - cs[i][..., 3]).sum() / max(cs[i][..., 3].sum(), cs[i + 1][..., 3].sum(), 1e-6) for i in range(len(cs) - 1)])
        live = A > A.max() * 0.05
        lv = live[:-1] & live[1:]
        info += "\n  첫 칸 최대 알파 %.2f(넓이 %.3f) 마지막 %.3f 가장 짙은 칸 %d(넓이 %.2f)" % (cs[0][..., 3].max(), A[0], cs[-1][..., 3].max(), A.argmax(), A.max())
        info += "\n  칸 사이 바뀜(알파 비율) 최대 %.2f @%d, 중간값 %.2f / 가운데 이동 최대 %.3f / 퍼짐 변화 최대 %.3f" % (
            diff[lv].max(), np.flatnonzero(lv)[diff[lv].argmax()], np.median(diff[lv]),
            np.linalg.norm(np.diff(cen, axis=0), axis=1)[lv].max(), np.abs(np.diff(rad))[lv].max())
        info += "\n  넓이: " + " ".join("%.2f" % v for v in A[:: max(1, len(A) // 16)])
        if cs[-1][..., 3].max() > 0:
            bad.append("마지막 칸이 안 비었음")
        if A[0] > A.max() * 0.2:
            bad.append("첫 칸이 이미 큼")
    print(info + "\n  → " + ("문제: " + ", ".join(bad) if bad else "통과"), flush=True)
    return not bad


# ───────── 미리보기 ─────────
NIGHT, DAY = np.array([24, 25, 34]) / 255, np.array([176, 172, 160]) / 255
TINT = np.array([0.66, 0.60, 0.55])


def over(bg, x, add=0.0, tint=1.0, op=1.0):
    a = x[..., 3:] * op
    return bg * (1 - a * (1 - add)) + x[..., :3] * tint * a


def preview(out):
    for name in GRID:
        p = os.path.join(out, name + ".png")
        if not os.path.exists(p):
            continue
        cs = cells_of(p)
        smoke = "Smoke" in name
        pick = list(range(0, 64, 4)) if smoke else list(range(16))
        z = 2 if smoke else 1
        rows = []
        for bg, add in ((NIGHT, 0.0 if smoke else 0.6), (DAY, 0.0 if smoke else 0.6)):
            for half in (pick[:8], pick[8:]):
                rows.append(np.hstack([over(bg, cs[i].repeat(z, 0).repeat(z, 1) if z > 1 else cs[i], add, TINT if smoke else 1.0) for i in half]))
        if name != "BurstSpark":               # 앞뒤 칸 반반 섞기 = 겹쳐 보이는지 (이른 칸 위주)
            q = list(range(1, 17, 2)) if smoke else list(range(1, 9))
            rows.append(np.hstack([over(NIGHT, np.dstack([(cs[i][..., :3] + cs[i + 1][..., :3]) / 2, (cs[i][..., 3] + cs[i + 1][..., 3]) / 2]).repeat(z, 0).repeat(z, 1),
                                        0.0 if smoke else 0.6, TINT if smoke else 1.0) for i in q]))
        im = Image.fromarray((np.clip(np.vstack(rows), 0, 1) * 255).astype(np.uint8))
        im = im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS)
        im.save(os.path.join(out, "preview", name + ".png"))


def mock(out, wall=False):
    """모의 장면: 23x30 틈 앞에서 세 그림을 권하는 값(메모와 같음)으로 뿌려 시간별로 봄. Roblox 화면을 대신하지는 못함"""
    S, W, H = 8, 72, 46                          # 1스터드 = 8px
    tex = {n: cells_of(os.path.join(out, n + ".png")) for n in GRID}
    rift = np.asarray(Image.open(os.path.join(out, "..", "RiftOpen.png") if os.path.exists(os.path.join(out, "..", "RiftOpen.png"))
                                 else os.path.join(OUT, "..", "RiftOpen.png")).convert("RGBA")).astype(np.float32) / 255
    rng = np.random.default_rng(4)
    P = []
    for i in range(8 if wall else 30):                          # 연기: 틈 가장자리와 아래에서 바깥으로
        a = rng.uniform(0, 2 * np.pi) if i < 19 else rng.uniform(1.15, 1.85) * np.pi
        e = np.array([np.cos(a) * 11, np.sin(a) * 14.5])
        v = e / np.linalg.norm(e) * rng.uniform(8, 34) + (0, 1.5)
        P.append(("BurstSmoke%d" % (1 + i % 2), e * 0.95, v, 2.5, 0, rng.uniform(1.5, 2.2), (rng.uniform(13, 18), rng.uniform(22, 30)), rng.uniform(-25, 25), 0.0))
    for i in range(7):                           # 불덩이
        a = rng.uniform(0, 2 * np.pi)
        e = np.array([np.cos(a) * 9, np.sin(a) * 12]) * rng.uniform(0.5, 1)
        P.append(("BurstFire", e, e * rng.uniform(0.8, 1.6), 2.0, 0, rng.uniform(0.35, 0.5), (12, 19), rng.uniform(-180, 180), 0.6))
    for i in range(46):                          # 불티
        a = rng.uniform(0, 2 * np.pi)
        P.append(("BurstSpark", np.array([np.cos(a) * 9, np.sin(a) * 12]) * rng.uniform(0.2, 1), np.array([np.cos(a), np.sin(a)]) * rng.uniform(30, 95), 0.8, -70,
                  rng.uniform(0.5, 1.2), (rng.uniform(3, 6), 1.5), None, 0.9))
    if wall:                                     # 전체 폭발 장면 (vfx_boss_burst_wall.py): 512x256 칸 32개, 72x36 스터드, 1.3초
        sh = [np.asarray(Image.open(os.path.join(out, "BurstWall%d.png" % k))).astype(np.float32) / 255 for k in (1, 2, 3, 4)]
        tex["BurstWall"] = [s[r * 256:(r + 1) * 256, q * 512:(q + 1) * 512] for s in sh for r in range(4) for q in range(2)]
        P.insert(0, ("BurstWall", np.array([0, 3.0]), np.zeros(2), 1, 0, 1.3, (72, 36), 0, 0.0))
    c0 = np.array([W / 2, H / 2 - 4])
    pics = []
    for bg in (NIGHT, DAY):
        row = []
        for tm in (0.03, 0.10, 0.20, 0.35, 0.6, 1.0, 1.5, 2.0):
            im = np.ones((H * S, W * S, 3), np.float32) * bg
            i = min(15, int(tm / 0.55 * 16))
            cell = rift[(i // 4) * 256:(i // 4 + 1) * 256, (i % 4) * 256:(i % 4 + 1) * 256]
            P0 = [("", np.zeros(2), None, 0, 0, 9, (27.6, 31.8), 0, 0.5)] + P
            for name, p, v, drag, g, life, size, rot, add in P0:
                if tm >= life:
                    continue
                k = tm / life
                if name:
                    f = (1 - np.exp(-drag * tm)) / drag
                    pos = p + v * f + np.array([0, g * tm * tm / 2])
                    sz = size[0] + (size[1] - size[0]) * (1 - (1 - k) ** 2.2)
                    n = len(tex[name])
                    if name == "BurstSpark":
                        cel = tex[name][int(abs(p[0] * 97 + p[1] * 31)) % 16]
                        vv = v * np.exp(-drag * tm) + np.array([0, g * tm])
                        rr, op = np.degrees(np.arctan2(-vv[0], vv[1])), 1 - k ** 3
                    else:
                        q = k * (n - 1)
                        j = int(q)
                        cel = tex[name][j] * (1 - q + j) + tex[name][min(j + 1, n - 1)] * (q - j)
                        rr, op = rot, 1.0 if name == "BurstWall" else 0.9 if "Smoke" in name else 1.0
                    w, h = (int(size[0] * S), int(size[1] * S)) if name == "BurstWall" else (max(2, int(sz * S)),) * 2
                else:
                    cel, pos, rr, op, w, h = cell, p, 0, 1.0, int(size[0] * S), int(size[1] * S)
                q8 = np.dstack([cel[..., :3] * cel[..., 3:], cel[..., 3]])
                chs = [np.asarray(Image.fromarray(q8[..., z]).resize((w, h), Image.BILINEAR).rotate(rr, Image.BILINEAR, expand=True)) for z in range(4)]
                x0, y0 = int((c0[0] + pos[0]) * S - chs[0].shape[1] / 2), int((H - c0[1] - pos[1]) * S - chs[0].shape[0] / 2)
                X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + chs[0].shape[1], W * S), min(y0 + chs[0].shape[0], H * S)
                if X1 <= X0 or Y1 <= Y0:
                    continue
                q4 = np.dstack(chs)[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * op
                amb = (0.45 if bg is NIGHT else 1.0) * (TINT if "Smoke" in name else 1.0) if "Smoke" in name or "Wall" in name else 1.0
                im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1] * (1 - q4[..., 3:] * (1 - add)) + q4[..., :3] * amb
            row.append(np.clip(im, 0, 1))
        pics += [np.hstack(row[:4]), np.hstack(row[4:])]
    im = Image.fromarray((np.vstack(pics) * 255).astype(np.uint8))
    im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS).save(os.path.join(out, "preview", "mock_wall.png" if wall else "mock.png"))


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "shade":
        kind, work = args[0], args[1]
        out = args[2] if len(args) > 2 else OUT
        p = shade_spark(out) if kind == "spark" else shade_fire(work, out) if kind == "fire" else shade_smoke(kind, work, out)
        check(p)
    elif cmd == "check":
        sys.exit(0 if all([check(p) for p in args]) else 1)
    elif cmd == "preview":
        out = args[0] if args else OUT
        os.makedirs(os.path.join(out, "preview"), exist_ok=True)
        preview(out)
    elif cmd == "mock":
        mock(OUT, wall="wall" in args)
