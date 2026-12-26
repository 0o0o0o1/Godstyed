# 셔터 갑각 포효 먼지 벽 (2026-12-26, docs/보스등장연출_개선_계획서.md 9절)
# 카메라가 낮아 바닥 고리는 안 보임 → 보스 뒤에서 말려 솟으며 퍼지는 먼지 벽을 3D 유체 시뮬레이션으로 통째로 만듦.
# 한 장면에 포효 두 번(0초, 0.62초 = Roar.SURGE)이 다 들어 있어 이음매가 없음. 1 단위 = 10 스터드.
# Mantaflow·Cycles 로 먼저 해 봤으나 굽기 4분·칸당 렌더 30초 + 뿜는 힘 조절이 안 돼서 numpy 로 직접 풀고 직접 그림 (Blender 필요 없음).
# 실행:  python scripts/vfx_boss_roar.py sim [가로 칸 수, 기본 160]   → _npz
#        python scripts/vfx_boss_roar.py cells [칸 번호...]          → _frames (칸 0~31)
#        python scripts/vfx_boss_roar.py pack                        → RoarWall1~4.png (칸 512x256, 2열x4행)
import sys, os, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "vfx", "boss_roar")
FRAMES_DIR = os.path.join(OUT, "_frames")
NCELL, CW, CH = 32, 512, 256
LEN = 1.7                     # 전체 길이(초)
W, D, H = 9.6, 4.8, 4.8       # 상자 (보스 = 가로 가운데, 앞에서 1.6)
SURGE = 0.62


def sim(nx=160, sub=2):
    """땅을 훑고 지나가는 충격파가 흙먼지를 끌어 올림. MacCormack 이류 + FFT 압력 + 소용돌이 살리기"""
    import numpy as np, time
    from scipy import fft
    from scipy.ndimage import map_coordinates, gaussian_filter
    WK = 6
    t00 = time.time()
    vs = W / nx
    ny, nz = int(round(D / vs)), int(round(H / vs))
    f32 = np.float32
    I = np.indices((nx, ny, nz), dtype=f32)
    X = (I[0] + 0.5) * vs - W / 2
    Y = (I[1] + 0.5) * vs - 1.6
    Z = (I[2] + 0.5) * vs
    Rr = np.sqrt(X * X + Y * Y) + 1e-4
    TH = np.arctan2(Y, X)
    rng = np.random.default_rng(11)

    def fbm(scales, seed):
        r = np.random.default_rng(seed)
        o = 0
        for s, w in scales:
            n = gaussian_filter(r.standard_normal((nx, ny, nz)).astype(f32), s / vs, mode="wrap")
            o = o + n / n.std() * w
        return o
    nA = fbm(((0.34, 1.0), (0.15, 0.6), (0.07, 0.35)), 3)
    nB = fbm(((0.30, 1.0), (0.13, 0.6), (0.07, 0.35)), 5)
    nU = [fbm(((0.24, 0.9), (0.09, 1.0)), 20 + k) for k in range(3)]
    # 방향마다 뻗는 정도가 다름 (고른 원이면 가짜 같음)
    lob = 1 + 0.16 * np.sin(TH * 3 + 1.1) + 0.12 * np.sin(TH * 7 + 4.0) + 0.07 * np.sin(TH * 13 + 0.6)

    # 압력: x·y 는 주기(가장자리에서 힘을 뺌), z 는 바닥·천장 반사 = DCT
    kx = np.sin(np.pi * np.fft.fftfreq(nx))[:, None, None] ** 2
    ky = np.sin(np.pi * np.fft.rfftfreq(ny))[None, :, None] ** 2
    kz = np.sin(np.pi * np.arange(nz) / (2 * nz))[None, None, :] ** 2
    lap = (-4 * (kx + ky + kz) / vs ** 2).astype(f32)
    lap[0, 0, 0] = 1

    def project(u, v, w):
        # 칸 면 속도(왼쪽 면) 기준
        div = (np.roll(u, -1, 0) - u + np.roll(v, -1, 1) - v)
        div[:, :, :-1] += w[:, :, 1:] - w[:, :, :-1]
        div[:, :, -1] -= w[:, :, -1]
        div /= vs
        q = fft.dct(div, type=2, axis=2, workers=WK)
        q = fft.fft(fft.rfft(q, axis=1, workers=WK), axis=0, workers=WK) / lap
        q[0, 0, 0] = 0
        p = fft.irfft(fft.ifft(q, axis=0, workers=WK), n=ny, axis=1, workers=WK)
        p = fft.idct(p, type=2, axis=2, workers=WK).astype(f32)
        u -= (p - np.roll(p, 1, 0)) / vs
        v -= (p - np.roll(p, 1, 1)) / vs
        w[:, :, 1:] -= (p[:, :, 1:] - p[:, :, :-1]) / vs
        w[:, :, 0] = 0

    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(WK)

    def samp(f, c):
        # 덩이로 나눠 동시에
        parts = np.array_split(np.arange(nx), WK)
        out = np.empty_like(f)

        def job(ix):
            sl = slice(ix[0], ix[-1] + 1)
            map_coordinates(f, [q[sl] for q in c], output=out[sl], order=1, mode="nearest", prefilter=False)
        list(pool.map(job, parts))
        return out

    def advect(f, uc, dt, mac=True):
        k = dt / vs
        back = [I[a] - uc[a] * k for a in range(3)]
        g = samp(f, back)
        if not mac:
            return g
        h = samp(g, [I[a] + uc[a] * k for a in range(3)])
        o = g + 0.5 * (f - h)
        # 튀는 값 막기: 둘레 범위 안으로
        lo = np.minimum(f, np.minimum(np.roll(f, 1, 0), np.roll(f, -1, 0)))
        hi = np.maximum(f, np.maximum(np.roll(f, 1, 0), np.roll(f, -1, 0)))
        for ax in (1, 2):
            lo = np.minimum(lo, np.minimum(np.roll(f, 1, ax), np.roll(f, -1, ax)))
            hi = np.maximum(hi, np.maximum(np.roll(f, 1, ax), np.roll(f, -1, ax)))
        ib = [np.clip(np.rint(q), 0, n - 1).astype(np.int32) for q, n in zip(back, (nx, ny, nz))]
        idx = (ib[0] * ny + ib[1]) * nz + ib[2]
        return np.clip(o, lo.ravel()[idx], hi.ravel()[idx])

    u = np.zeros((nx, ny, nz), f32); v = u.copy(); w = u.copy(); rho = u.copy()
    edge = np.clip(np.minimum(np.minimum(I[0], nx - 1 - I[0]), np.minimum(I[1], ny - 1 - I[1])) / 8, 0, 1) * np.clip((nz - 1 - I[2]) / 8, 0, 1)
    pulses = (  # 시작, 닿는 거리, 빠르기(작을수록 빨리 뻗음), 짙기, 솟는 힘
        (0.0, 0.70, 2.9, 0.25, 0.62, 15.0, nA),
        (SURGE, 0.70, 2.5, 0.24, 0.60, 17.0, nB),
    )
    dst = os.path.join(OUT, "_npz")
    os.makedirs(dst, exist_ok=True)
    dt = LEN / (NCELL - 1) / sub
    np.save(os.path.join(dst, "000.npy"), rho)
    for n in range(1, (NCELL - 1) * sub + 1):
        t = n * dt
        for t0, r0, reach, tau, dens, up, ns in pulses:
            a = t - t0
            if a <= 0 or a > 0.75:
                continue
            e = math.exp(-a / tau)
            front = (r0 + reach * (1 - e)) * lob
            vel = reach / tau * e
            wid = 0.20 + 0.16 * (1 - e)
            band = np.exp(-((Rr - front + 0.08) / wid) ** 2)
            lay = np.exp(-(Z / (0.30 + 0.14 * e)) ** 2)
            patch = np.clip(0.62 + 0.62 * ns, 0.12, 2.4)
            m = band * lay * min(1.0, a / 0.10) * min(1.0, vel / 1.6)
            rho += m * patch * dens * 34 * dt
            g = np.clip(m * 26 * dt, 0, 1)
            u += (X / Rr * vel * 0.62 - u) * g
            v += (Y / Rr * vel * 0.62 - v) * g
            w += (up * (0.35 + 0.65 * e) * (0.25 + 0.75 * patch) - w) * g
        uc = [0.5 * (u + np.roll(u, -1, 0)), 0.5 * (v + np.roll(v, -1, 1)), 0.5 * (w + np.concatenate([w[:, :, 1:], w[:, :, :1] * 0], 2))]
        # 소용돌이 살리기 (잔 말림이 뭉개지지 않게)
        gd = lambda f, ax: (np.roll(f, -1, ax) - np.roll(f, 1, ax)) / (2 * vs)
        ox = gd(uc[2], 1) - gd(uc[1], 2); oy = gd(uc[0], 2) - gd(uc[2], 0); oz = gd(uc[1], 0) - gd(uc[0], 1)
        om = np.sqrt(ox * ox + oy * oy + oz * oz)
        gx, gy, gz = gd(om, 0), gd(om, 1), gd(om, 2)
        gm = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-3
        gx /= gm; gy /= gm; gz /= gm
        eps = 0.5 * vs * dt * 10
        busy = np.clip(rho * 3, 0, 1)
        fx, fy, fz = (gy * oz - gz * oy) * eps, (gz * ox - gx * oz) * eps, (gx * oy - gy * ox) * eps
        amp = 13.0 * dt * busy * math.exp(-0.8 * t)
        u += fx + nU[0] * amp; v += fy + nU[1] * amp; w += fz + nU[2] * amp * 0.8
        w += (0.9 * np.clip(rho, 0, 1)) * dt          # 살짝 떠오름
        drag = math.exp(-1.7 * dt)
        for f in (u, v, w):
            f *= edge * drag
        project(u, v, w)
        uc = [0.5 * (u + np.roll(u, -1, 0)), 0.5 * (v + np.roll(v, -1, 1)), 0.5 * (w + np.concatenate([w[:, :, 1:], w[:, :, :1] * 0], 2))]
        rho = np.clip(advect(rho, uc, dt), 0, 2.5) * math.exp(-1.15 * dt)
        u, v, w = advect(u, uc, dt, False), advect(v, uc, dt, False), advect(w, uc, dt, False)
        if n % sub == 0:
            np.save(os.path.join(dst, "%03d.npy" % (n // sub)), rho)
        if n % 10 == 0:
            print("step %d/%d %.0fs max %.2f speed %.1f" % (n, (NCELL - 1) * sub, time.time() - t00, rho.max(), np.abs(uc[0]).max()), flush=True)


# ───────── 볼륨 그리기 (numpy, 정면 정사영). 세 빛: 앞 위 오른쪽 하늘빛, 하늘 그늘, 틈에서 새는 주황빛(왼쪽 뒤)
SIGMA = 6.5                       # 1 단위(10 스터드)당 짙기
KEY = (1.0, 0.95, 0.88)
SKY = (0.42, 0.45, 0.50)
WARM = (0.8, 0.31, 0.11)
ALBEDO = (0.47, 0.405, 0.335)


def shade(rho, fade=1.0):
    import numpy as np, cv2
    nx, ny, nz = rho.shape
    vs = W / nx
    y0 = int((1.6 - 0.15) / vs)              # 카메라 쪽(보스 앞) 먼지는 뺌, 경계는 서서히
    ramp = np.clip((np.arange(ny) - y0) * vs / 0.5, 0, 1).astype(np.float32)
    rho = rho * ramp[None, :, None]
    pw, ph = CW, int(round(CW * nz / nx))
    # (y, z위→아래, x) 로, 화면 칸 수에 맞게 키움
    vol = np.stack([cv2.resize(rho[:, j, ::-1].T, (pw, ph), interpolation=cv2.INTER_CUBIC) for j in range(ny)])
    vol = np.clip(vol, 0, None)
    vol = vol * vol / (vol + 0.06)            # 옅은 안개를 깎아 가장자리를 또렷하게
    px = W / pw
    # 키 빛: 위에서 한 층씩 내려오며 가림을 쌓음 (층마다 오른쪽·앞으로 어긋남)
    kx, ky = 0.75, 0.55
    od = np.zeros((ny, pw), np.float32)
    key = np.empty_like(vol)
    M = np.float32([[1, 0, -kx], [0, 1, ky * px / vs]])
    step = px * math.sqrt(1 + kx * kx + ky * ky)
    sky = np.empty_like(vol)
    od2 = np.zeros((ny, pw), np.float32)
    for k in range(ph):
        key[:, k] = od
        sky[:, k] = od2
        od = cv2.warpAffine(od + vol[:, k] * SIGMA * step, M, (pw, ny))
        od2 = cv2.blur(od2 + vol[:, k] * SIGMA * px, (9, 3))
    ms = lambda o, k: 0.72 * np.exp(-o * k) + 0.28 * np.exp(-o * k * 0.18)
    kl = ms(key, 0.55)
    sl = np.exp(-sky * 0.16)
    # 틈 빛: 뒤에서 앞으로
    back = np.cumsum(vol[::-1], 0)[::-1] * SIGMA * vs
    X, Z = np.meshgrid((np.arange(pw) + 0.5) * px - W / 2, (ph - np.arange(ph) - 0.5) * px)
    fall = np.exp(-(((X + 0.75) / 1.25) ** 2 + ((Z - 1.3) / 1.7) ** 2)).astype(np.float32)
    wl = ms(back, 0.35) * fall[None]
    # 앞 → 뒤 합성
    T = np.ones((ph, pw), np.float32)
    rgb = np.zeros((ph, pw, 3), np.float32)
    for j in range(y0, ny):
        a = 1 - np.exp(-vol[j] * SIGMA * vs)
        w = T * a
        for c in range(3):
            rgb[..., c] += w * ALBEDO[c] * (1.05 * KEY[c] * kl[j] + 0.62 * SKY[c] * sl[j] + 0.95 * WARM[c] * wl[j])
        T *= 1 - a
    A = 1 - T
    col = rgb / np.maximum(A, 1e-4)[..., None]
    # 화면 세로 = CH (바닥 기준으로 아래에서 자름)
    A, col = A[ph - CH:], col[ph - CH:]
    # 가장자리 여백: 좌·우·위 끝은 완전히 투명
    e = lambda n, m: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / m, 0, 1)
    ex = e(CW, 36)
    ez = np.clip((np.arange(CH) - 3) / 30, 0, 1)
    A = A * (ex * ex * (3 - 2 * ex))[None] * (ez * ez * (3 - 2 * ez))[:, None] * fade
    col = np.clip(col, 0, 1) ** (1 / 1.5)
    # 투명한 곳의 색 = 둘레 색으로 채움 (검은 테두리 방지)
    b = cv2.GaussianBlur(np.dstack([col * A[..., None], A]), (0, 0), 14)
    fill = b[..., :3] / np.maximum(b[..., 3:], 1e-3)
    mean = (col * A[..., None]).sum((0, 1)) / max(A.sum(), 1e-3)
    fill = np.where(b[..., 3:] > 0.01, fill, mean)
    m = np.clip(A / 0.04, 0, 1)[..., None]
    col = col * m + fill * (1 - m)
    return np.dstack([col, A])


def cells(which=range(NCELL)):
    import numpy as np, cv2
    os.makedirs(FRAMES_DIR, exist_ok=True)
    for i in which:
        im = shade(np.load(os.path.join(OUT, "_npz", "%03d.npy" % i)), min(1.0, max(0.0, (NCELL - 1 - i) / 6)))
        cv2.imwrite(os.path.join(FRAMES_DIR, "f%03d.png" % i), (np.clip(im[..., [2, 1, 0, 3]], 0, 1) * 255 + 0.5).astype(np.uint8))


def pack():
    import numpy as np, cv2
    for s in range(4):
        sh = np.zeros((1024, 1024, 4), np.uint8)
        for k in range(8):
            f = cv2.imread(os.path.join(FRAMES_DIR, "f%03d.png" % (s * 8 + k)), -1)
            for y, m in ((1, 0.0), (2, 0.0), (3, 0.35), (4, 0.7)):   # 맨 아래(땅속) 줄은 비움: 아래 칸 위쪽에 가는 선으로 번지지 않게
                f[-y, :, 3] = (f[-y, :, 3] * m).astype(np.uint8)
            sh[k // 2 * CH:(k // 2 + 1) * CH, k % 2 * CW:(k % 2 + 1) * CW] = f
        cv2.imwrite(os.path.join(OUT, "RoarWall%d.png" % (s + 1)), sh)


def prev(which, cols=3):
    """밤·낮 바탕에 얹은 미리보기 _prev.jpg"""
    import numpy as np, cv2
    rows = []
    for bg, dim in (((52, 60, 58), 0.55), ((150, 160, 165), 1.0)):
        r = []
        for i in which:
            f = cv2.imread(os.path.join(FRAMES_DIR, "f%03d.png" % i), -1).astype(float)
            al = f[..., 3:] / 255
            g = (f[..., :3] * al * dim + np.array(bg) * (1 - al)).astype(np.uint8).copy()
            cv2.putText(g, str(i), (6, 18), 0, 0.5, (0, 255, 255), 1)
            r.append(g)
        rows += [np.hstack(r[k:k + cols]) for k in range(0, len(r), cols)]
    cv2.imwrite(os.path.join(OUT, "_prev.jpg"), np.vstack(rows))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if a[0] == "sim":
        sim(int(a[1]) if len(a) > 1 else 160)
    elif a[0] == "cells":
        want = [int(x) for x in a[1:]] or list(range(NCELL))
        if len(want) > 4:      # 셋으로 나눠 동시에 (한 칸 = 약 3초, 메모리 때문에 셋까지만)
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(3) as ex:
                list(ex.map(cells, [[i] for i in want]))
        else:
            cells(want)
    elif a[0] == "pack":
        pack()
    elif a[0] == "prev":
        prev([int(x) for x in a[1:]])
