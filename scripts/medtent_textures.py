# 응급 의료 천막 텍스처 (명령줄 python: python scripts/medtent_textures.py [canvas cross])
# → exports/textures/medtent/*_{Color,Normal,Roughness}.png, 1024.
# canvas: 올리브 군용 천, 이음매 없이 반복. 한 장 = 8×8 스터드 (UV u = 천막 길이 방향 /8, v = 아치 둘레 길이 /8, 위로 +).
#   광장 구호 천막(ReliefTent_canvas SA 138422372252634)과 같은 올리브 톤 (화면에서 본 색 약 (96,92,56)).
#   천을 이은 솔기: u 4 스터드마다(아치를 따라 도는 줄) 겹친 띠 + 두 줄 박음질. 빗물 자국은 v 방향(아래로 흐름).
# cross: 흰 판 + 빨간 십자 표시 (바래고 때 묻음, 테두리 벗겨짐 = 알파). 512×512 한 장 = 표시 하나.
import sys, os
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import hospital_textures as H

H.OUT = os.path.join(os.path.dirname(__file__), "..", "exports", "textures", "medtent")
N = H.N
RNG = np.random.default_rng(20261209)
H.RNG = RNG
PX = N / 8.0                    # 스터드당 픽셀


def canvas():
    rng = RNG
    u = H.cols_u() * 8.0                                     # 스터드 (가로 = 천막 길이 방향)
    v = np.repeat(((N - 1 - np.arange(N) + 0.5) / N * 8.0)[:, None], N, 1)   # 스터드 (세로 = 아치 위로)
    base = H.fill((96, 92, 57))
    # 천 무늬: 가는 날실·씨실 (주기 약 5 px) + 실 굵기 흔들림
    wx = np.sin(np.arange(N)[None, :] * 2 * np.pi / 5.12) * 0.5 + 0.5
    wy = np.sin(np.arange(N)[:, None] * 2 * np.pi / 5.12) * 0.5 + 0.5
    jit = H.noise(3, rng=rng)
    weave = (wx * (0.6 + 0.4 * jit) + wy * (0.6 + 0.4 * (1 - jit))) * 0.5
    # 큰 얼룩·바램
    lo = H.fbm(260, 4, rng=rng)
    mid = H.fbm(90, 4, rng=rng)
    fade = H.smooth(0.55, 0.8, H.noise(200, rng=rng))
    col = base * (0.86 + 0.22 * lo[..., None])
    col = H.mix(col, H.fill((128, 124, 92)), fade * 0.45)                     # 햇빛에 바랜 곳
    col = col * (0.95 + 0.07 * weave[..., None])
    # 솔기: u = 0, 4 스터드 (가로 위치 0, 512 px) — 겹친 띠 폭 0.35 스터드 + 박음질 두 줄
    seam = np.zeros((N, N)); stitch = np.zeros((N, N))
    for s0 in (0.0, 4.0):
        d = np.abs(((u - s0 + 4.0) % 8.0) - 4.0)                              # 솔기까지 거리 (스터드)
        seam = np.maximum(seam, H.smooth(0.2, 0.16, d))
        for off in (0.06, 0.14):
            line = H.smooth(0.022, 0.0, np.abs(d - off))
            dash = (np.sin(v * 2 * np.pi / 0.14) > -0.3).astype(float)
            stitch = np.maximum(stitch, line * dash)
    col = H.mix(col, col * 0.82, seam * 0.6)
    col = H.mix(col, H.fill((70, 68, 44)), stitch * 0.7)
    # 빗물 자국: 위에서 아래(v 감소)로 흐른 줄 (세로로 길쭉한 노이즈)
    streak = H.smooth(0.55, 0.85, H.noise(18, aniso=(1.0, 0.08), rng=rng)) * H.smooth(0.35, 0.7, H.noise(160, rng=rng))
    col = H.mix(col, col * 0.72, streak * 0.55)
    # 흙탕물·때 (얼룩 덩어리) + 곰팡이 점
    dirt = H.smooth(0.6, 0.85, mid) * H.smooth(0.4, 0.7, H.noise(240, rng=rng))
    col = H.mix(col, H.fill((72, 62, 44)), dirt * 0.5)
    spores = H.smooth(0.72, 0.9, H.noise(4, rng=rng)) * H.smooth(0.6, 0.8, H.noise(120, rng=rng))
    col = H.mix(col, H.fill((40, 46, 30)), spores * 0.7)
    for (cx, cy, w, h, tint) in ():   # 덧댄 조각은 반복이 눈에 띄어 뺌 (덧댄 천은 메시로)
        X = (np.arange(N)[None, :] / N - cx + 0.5) % 1.0 - 0.5
        Y = (np.arange(N)[:, None] / N - cy + 0.5) % 1.0 - 0.5
        inside = H.smooth(0.004, -0.004, np.maximum(np.abs(X) - w / 2, np.abs(Y) - h / 2))
        edge = H.smooth(0.004, 0.0, np.abs(np.maximum(np.abs(X) - w / 2 + 0.012, np.abs(Y) - h / 2 + 0.012)))
        col = H.mix(col, H.fill(tint) * (0.9 + 0.15 * lo[..., None]), inside)
        col = H.mix(col, H.fill((62, 60, 40)), edge * inside * 0.8)
        seam = np.maximum(seam, inside * 0.6)
    # 높이 → 노멀: 천 무늬 + 솔기 띠 볼록 + 박음질 오목 + 큰 주름 조금
    h = weave * 0.35 + seam * 1.2 - stitch * 0.6 + H.fbm(60, 3, rng=rng) * 1.5
    rough = 0.86 + 0.08 * lo - 0.1 * streak + 0.04 * weave
    H.save("canvas", col, h, rough, 3.0)


def cross():
    global N
    n = 512
    rng = np.random.default_rng(77)
    x = (np.arange(n)[None, :] + 0.5) / n * 2 - 1
    y = (np.arange(n)[:, None] + 0.5) / n * 2 - 1
    x = np.repeat(x, n, 0); y = np.repeat(y, n, 1)
    def nz(scale):
        w = rng.standard_normal((n, n))
        f = np.sqrt(np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2)
        r = np.real(np.fft.ifft2(np.fft.fft2(w) * np.exp(-(f * scale) ** 2 * 4.0)))
        r -= r.min(); return r / max(r.max(), 1e-9)
    sm = H.smooth
    # 흰 판 (둥근 모서리 사각, 가장자리 벗겨짐)
    d = np.maximum(np.abs(x), np.abs(y))
    edge_n = nz(14) * 0.12 + nz(40) * 0.1
    panel = sm(0.93, 0.9, d + edge_n - 0.08)
    # 빨간 십자 (팔 폭 0.42, 길이 0.72)
    arm = np.minimum(np.maximum(np.abs(x) - 0.21, np.abs(y) - 0.72), np.maximum(np.abs(x) - 0.72, np.abs(y) - 0.21))
    crs = sm(0.012, -0.012, arm + nz(10) * 0.03)
    lo = nz(120); mid = nz(40)
    white = np.ones((n, n, 3)) * H.rgb((214, 208, 190))
    red = np.ones((n, n, 3)) * H.rgb((150, 42, 34))
    col = white * (0.85 + 0.15 * lo[..., None])
    col = col * (1 - crs[..., None]) + red * (0.82 + 0.25 * lo[..., None]) * crs[..., None]
    # 빗물 자국 (아래로) + 때
    streak = sm(0.55, 0.85, nz(6) * 0.5 + 0.5 * np.repeat(nz(30)[:1, :], n, 0)) * sm(-0.2, 0.6, -y)
    dirt = sm(0.55, 0.8, mid)
    col = col * (1 - 0.18 * streak[..., None]) * (1 - 0.1 * dirt[..., None])
    col = col * (1 - 0.15 * sm(0.6, 0.95, d)[..., None])
    # 벗겨져 아래 천이 보이는 곳 = 알파 0 (판 안쪽 구멍 몇 개)
    holes = sm(0.78, 0.84, nz(22)) * sm(0.3, 0.7, nz(90))
    alpha = np.clip(panel * (1 - holes), 0, 1)
    os.makedirs(H.OUT, exist_ok=True)
    rgba = np.concatenate([np.clip(col, 0, 1), alpha[..., None]], -1)
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(H.OUT, "cross_Color.png"))
    h = crs * 0.3 - holes * 0.5 + nz(4) * 0.4
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.5; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.5
    nn = np.stack([-dx, dy, np.ones_like(h)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    Image.fromarray(((nn * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(H.OUT, "cross_Normal.png"))
    Image.fromarray((np.clip(0.8 + 0.1 * lo - 0.1 * crs, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(H.OUT, "cross_Roughness.png"))
    print("saved cross")


if __name__ == "__main__":
    for nm in sys.argv[1:] or ["canvas", "cross"]:
        globals()[nm]()
