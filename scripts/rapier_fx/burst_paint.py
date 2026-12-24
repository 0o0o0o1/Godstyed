# 터지는 장면에 쓰는 그림: 번쩍임(바늘 별) · 찬 김 네 가지 · 바닥 서리.   python burst_paint.py <flash | mist 0~3 | floor>   → exports/rapier_fx/burst_<flash|mist0~3|floor>.png
#   모두 흰색 + 투명도만 (색은 Blender·게임에서 입힘). 매끈한 원·띠 금지: 번쩍임은 길이가 제각각인 바늘, 바닥 서리는 언 자국 + 가장자리에서 돋는 짧은 바늘.
import os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from wing_paint import noise as _n, sm, N as WN
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'exports', 'rapier_fx')
def save(name, a, n=512):
    a = np.clip(a, 0, 1).astype('f4'); k = a.shape[0] // n; a = a.reshape(n, k, n, k).mean((1, 3)); Image.fromarray((np.dstack([np.ones((n, n, 3)), a]) * 255 + .5).astype('u1'), 'RGBA').save(os.path.join(OUT, name + '.png')); print('OK', name, flush=True)
def noise(f, seed, n, oct=4):
    z = _n(f, seed, oct); return nd.zoom(z, n / WN, order=1)[:n, :n]


def flash(n=1024):                                                  # 가는 바늘 별: 긴 것 넷은 비스듬한 십자, 나머지는 짧고 고르지 않게
    Y, X = np.mgrid[0:n, 0:n].astype('f4'); X = (X + .5) / n * 2 - 1; Y = (Y + .5) / n * 2 - 1; R = np.hypot(X, Y); r = np.random.default_rng(4); A = np.zeros((n, n), 'f4')
    L = [(14, .97, .020), (196, .80, .017), (101, .66, .014), (283, .52, .014)] + [(a + r.uniform(-11, 11), r.uniform(.16, .44), r.uniform(.007, .013)) for a in np.arange(0, 360, 27)]
    for a, ln, w in L: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); al = X * c + Y * s; ac = np.abs(-X * s + Y * c); t = np.clip(al / ln, 0, 1); ww = w * (1 - t) ** 1.15 + 1e-4; A = np.maximum(A, np.where(al > 0, np.clip(1.25 - ac / ww, 0, 1) * (1 - t) ** .35 * (t < 1), 0)); A = np.maximum(A, np.where(al > 0, np.exp(-(ac / (ww * 3.2)) ** 2) * (1 - t) ** 1.4 * .38, 0))
    core = np.exp(-(R / .075) ** 2) * 1.2 + np.exp(-R / .11) * .55; save('burst_flash', np.maximum(A, core) * sm(1., .82, R))


def mist(k, n=768):                                                # 결이 풀어지는 찬 김: 부드러운 덩어리를 흐름 따라 여러 번 조금씩 밀어 가장자리를 뜯음
    Y, X = np.mgrid[0:n, 0:n].astype('f4'); u = (X + .5) / n * 2 - 1; v = (Y + .5) / n * 2 - 1; psi = nd.gaussian_filter(noise(4, 100 + k, n, 4), 5); gy, gx = np.gradient(psi); q = noise(9, 300 + k, n, 5); R = np.hypot(u * (.95 + .1 * k % 3), v * 1.15); q = sm(.80, .05, R + (noise(3, 500 + k, n, 3) - .5) * .7) * (.25 + .75 * sm(.28, .78, q)); PX, PY = X.copy(), Y.copy()
    for _ in range(14): PX, PY = PX + 420 * nd.map_coordinates(gy, [PY, PX], order=1, mode='mirror'), PY - 420 * nd.map_coordinates(gx, [PY, PX], order=1, mode='mirror')
    f = nd.map_coordinates(q, [PY, PX], order=1, mode='mirror'); save(f'burst_mist{k}', (f * .75 + nd.gaussian_filter(f, 12) * .4) * sm(1., .72, np.hypot(u, v)), 256)


def floor(n=2048):                                                  # 바닥 서리: 언 자국이 먼저, 그 가장자리에서만 짧고 가는 서리 바늘이 돋음. 바깥선은 원이 아니라 길쭉길쭉 갈라짐
    r = np.random.default_rng(21); Y, X = np.mgrid[0:n, 0:n].astype('f4'); X = (X + .5) / n * 2 - 1; Y = (Y + .5) / n * 2 - 1; th = np.degrees(np.arctan2(Y, X)) % 360; R = np.hypot(X, Y); reach = np.full(360, .26); L = []; a = 0.
    while a < 352:
        ln, w = r.choice([.95, .72, .54, .40], p=[.2, .3, .3, .2]) * r.uniform(.9, 1.02), r.uniform(7, 15); j = np.arange(360); dd = np.abs((j - a + 180) % 360 - 180); reach = np.maximum(reach, ln * np.clip(1 - (dd / w) ** .8, 0, 1)); L.append((a, ln)); a += r.uniform(13, 30)
    n1, n2, n3 = noise(7, 31, n, 5), noise(46, 32, n, 3), noise(18, 33, n, 4); E = np.interp(th + (n3 - .5) * 16, np.arange(360), nd.gaussian_filter1d(reach, 1.2, mode='wrap'), period=360); q = R / E + (n1 - .5) * .35; ice = sm(1.02, .55, q); edge = np.exp(-((q - .93) / .07) ** 2) * sm(.35, .6, n3)
    im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
    for a, ln in L:
        for _ in range(int(26 * ln)):
            t = r.uniform(.25, 1.) * ln; g = math.radians(a + r.normal(0, 7)); x, y = t * math.cos(g), t * math.sin(g); h = g + r.choice([-1, 1]) * r.uniform(.25, .95) * (r.random() < .8); l2 = r.uniform(.03, .13); d.polygon([((x + 1) * n / 2 - 3 * math.sin(h), (y + 1) * n / 2 + 3 * math.cos(h)), ((x + 1) * n / 2 + 3 * math.sin(h), (y + 1) * n / 2 - 3 * math.cos(h)), ((x + l2 * math.cos(h) + 1) * n / 2, (y + l2 * math.sin(h) + 1) * n / 2)], fill=int(r.uniform(120, 255)))
    A = nd.gaussian_filter(np.asarray(im, 'f4') / 255, 1.); cr = np.exp(-(np.abs(n1 - .5) / .012) ** 2) * ice * sm(.4, .6, n3); save('burst_floor', np.maximum.reduce([ice * (.34 + .34 * n2) * (.6 + .4 * n3), edge * .75, A * .85, cr * .7]) * sm(1., .94, R), 1024)


if __name__ == '__main__':                                          # 따로따로 나란히: python burst_paint.py flash | mist 0 | floor
    import sys; A = sys.argv[1:]; globals()[A[0]](*map(int, A[1:]))
