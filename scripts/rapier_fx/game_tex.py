# 서리 나비 폭발의 게임용 그림 굽기: 흩어지는 단계까지 구운 날개 띠, 큰 나비 몸통, 얼음 조각, 찬 김 넘김 그림.   python game_tex.py [이름 ...]   (안 적으면 전부 나란히, 약 20초)
#   → exports/rapier_fx/game/fx_*.png   그 다음 python scripts/upload_images.py RapierFx exports/rapier_fx/game   (그룹 소유로 올리고 texture_ids.json 에 번호 기록)
#   날개·몸통·얼음 조각은 Beam 에 입힘. Beam 은 그림의 세로를 길이 방향으로 쓰므로(2026-12-24 화면으로 확인) 저장할 때 오른쪽으로 90도 돌림: 위 = 뿌리·온전한 날개, 아래 = 끝·흩어진 단계. 흩어지는 식은 burst_render.wing_mat 과 같음.
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from burst_time import ROOT, ICE, GRADE, BIG_BREAK; from wing_paint import noise, sm, N as WN
IMG = os.path.join(H, '..', '..', 'exports', 'rapier_fx'); OUT = os.path.join(IMG, 'game'); os.makedirs(OUT, exist_ok=True)
A_STAGES, C_STAGES = 8, 12


def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def save(n, rgb, a, turn=False):                                                # 투명한 자리의 색을 가까운 색으로 채움 (줄여 볼 때 검은·흰 테가 끼지 않게)
    a = np.clip(a, 0, 1); i = nd.distance_transform_edt(a < .02, return_distances=False, return_indices=True); rgb = np.clip(rgb, 0, 1)[tuple(i)]; im = Image.fromarray((np.dstack([rgb, a]) * 255 + .5).astype('u1'), 'RGBA'); im = im.transpose(Image.ROTATE_270) if turn else im; im.save(os.path.join(OUT, n + '.png')); print('OK', n, a.shape[::-1], flush=True)
def small(x, w, h): return np.asarray(Image.fromarray(x.astype('f4'), 'F').resize((w, h), Image.LANCZOS))
def wing(k, part, gain, sat, c):                                    # 흩어진 정도 c (0~1) 인 날개 한 장: 색, 투명도
    im = np.asarray(Image.open(os.path.join(IMG, f'wing_{k}_{part}.png')).convert('RGBA'), 'f4') / 255; n = im.shape[0]; Y, X = (np.mgrid[0:n, 0:n] + .5) / n; (ru, rv), mx = ROOT[part]; f = np.hypot(X - ru, 1 - Y - rv) / mx + (nd.zoom(noise(17, 60 + (part == 'hind'), 3), n / WN, order=1)[:n, :n] - .5) * .42; q = (1 - c) * 1.22 - f
    a = (1 - (1 - im[..., 3]) ** gain) * (q > 0); rim = np.clip(1 - q / .07, 0, 1) * (q > 0) * (c > .001); rgb = lin(im[..., :3]); g = rgb @ np.array([.2126, .7152, .0722]); rgb = np.clip(g[..., None] + (rgb - g[..., None]) * sat, 0, 9); rgb = rgb * (1 - .8 * rim[..., None]) + np.array([.62, .88, 1.]) * .8 * rim[..., None]; return rgb * (1 + .5 * rim[..., None]), a


def wing_a(W=256, UX=3.2, UY=5.3):                                  # 작은 나비: 앞·뒤 날개를 한 장에 (한쪽 날개 전체). 세로 = 앞(위) 3.0 → 뒤(아래) -2.3
    HH = int(round(W * UY / UX / 8) * 8); C, A = [], []; n = 768; hh = int(n * UY / UX)
    for s in range(A_STAGES):
        c = 0 if s == 0 else .10 + .80 * (s - 1) / (A_STAGES - 2); rgb, a = np.zeros((hh, n, 3)), np.zeros((hh, n))
        for part, top in (('hind', 2.1), ('fore', 0.)):              # 뒷날개를 먼저, 앞날개가 위
            r1, a1 = wing('a', part, 2.2, 1.12, c); y = int(top / UX * n); m = min(n, hh - y); a1 = a1[:m, :, None]; w = rgb[y:y + m]; rgb[y:y + m] = w * (1 - a1) + r1[:m] * a1; a[y:y + m] = a[y:y + m] * (1 - a1[..., 0]) + a1[..., 0]
        rgb = rgb / np.maximum(a, 1e-3)[..., None]; Y, X = np.mgrid[0:hh, 0:n]; x, y = X / n * UX - .2, 3. - Y / n * UX          # 몸통 반쪽 (뿌리를 따라 가는 검은 몸 + 푸른 보석)
        br = np.interp(y, [-.92, -.70, -.40, -.12, .03, .22, .36, .44, .52, .57], [0, .03, .05, .045, .075, .085, .05, .06, .04, 0]); body = np.clip((br - np.abs(x)) / .012, 0, 1) * (c < .85); gem = np.clip((.05 - np.hypot(x, (y - .14) * .5)) / .012, 0, 1) * (c < .85); rgb = rgb * (1 - body[..., None]) + np.array([.02, .035, .07]) * body[..., None]; rgb = rgb * (1 - gem[..., None]) + np.array([.35, .85, 1.]) * gem[..., None]; a = np.maximum(a, body)
        q = [small(rgb[..., i] * a, W - 4, HH - 4) for i in range(3)]; b = np.clip(small(a, W - 4, HH - 4), 0, 1); q = np.stack(q, -1) / np.maximum(b, 1e-3)[..., None]; C.append(np.pad(srgb(q), ((2, 2), (2, 2), (0, 0)))); A.append(np.pad(b, 2))
    save('fx_wing_a', np.concatenate(C, 1), np.concatenate(A, 1), True)
def wing_c(part, W=512):                                            # 큰 나비: 네 칸씩 세 장
    part = str(part); C, A = [], []
    for s in range(C_STAGES):
        c = 0 if s == 0 else .06 + .86 * (s - 1) / (C_STAGES - 2); rgb, a = wing('c', part, 1.75, 1.04, c); q = np.stack([small(rgb[..., i] * a, W - 4, W - 4) for i in range(3)], -1); b = np.clip(small(a, W - 4, W - 4), 0, 1); q /= np.maximum(b, 1e-3)[..., None]; C.append(np.pad(srgb(q), ((2, 2), (2, 2), (0, 0)))); A.append(np.pad(b, 2))
    for i in range(3): save(f'fx_wing_c_{part}{i + 1}', np.concatenate(C[i * 4:i * 4 + 4], 1), np.concatenate(A[i * 4:i * 4 + 4], 1), True)
def body_c(W=256, HH=512):                                          # 큰 나비 몸통 + 더듬이 (폭 1.2, 길이 y -1.0 → 1.4). 가로 = 꼬리 → 머리 방향으로 돌려 저장 (Beam 길이 방향)
    Z = 4; im = np.zeros((HH * Z, W * Z)); Y, X = np.mgrid[0:HH * Z, 0:W * Z]; x = (X + .5) / (W * Z) * 1.2 - .6; y = 1.4 - (Y + .5) / (HH * Z) * 2.4; br = np.interp(y, [-.92, -.70, -.40, -.12, .03, .22, .36, .44, .52, .57], [0, .022, .036, .030, .056, .064, .034, .046, .028, 0]); a = np.clip((br - np.abs(x)) / .006, 0, 1); k = np.clip(1 - np.abs(x) / np.maximum(br, 1e-3), 0, 1); lum = .45 + .9 * k ** 1.5
    fe = np.zeros_like(a)
    for t in np.linspace(0, 1, 160): X0, Y0 = .03 + .30 * t ** 1.3, .52 + .62 * t - .10 * t * t; r = .011 * (1 - .6 * t) + (.014 if t > .985 else 0); m = np.abs(y - Y0) < .05; fe[m] = np.maximum(fe[m], np.clip((r - np.hypot(np.abs(x[m]) - X0, y[m] - Y0)) / .006, 0, 1))
    g = np.exp(-(x / .16) ** 2 - ((y - .1) / .34) ** 2) * .55; al = np.maximum.reduce([a, fe, g]); rgb = np.array([.30, .72, 1.]) * lum[..., None]; w = np.clip(np.maximum(k * a, fe) * .8 + g * .5, 0, 1)[..., None]; rgb = rgb * (1 - w) + np.array([.80, .97, 1.]) * w; q = lambda z: small(z, W, HH); save('fx_body_c', np.rot90(srgb(np.stack([q(rgb[..., i]) for i in range(3)], -1)), -1), np.rot90(q(al), -1), True)
def shard(W=256, HH=64, K=4):                                       # 얼음 조각 네 가지: 양끝이 뾰족한 결정, 면마다 밝기가 다름 (burst_render.shards 의 색). 가로 = 꼬리 → 앞끝
    Z = 4; w, h = W * Z, HH * Z; C, A = [], []; r = np.random.default_rng(9)
    for k in range(K):
        Y, X = np.mgrid[0:h, 0:w]; u = (X + .5) / w; v = (Y + .5) / h * 2 - 1; pk = (.60, .52, .68, .57)[k]; pb = (.66, .45, .58, .72)[k]; half = np.minimum(u / pk, (1 - u) / (1 - pk)); half2 = np.minimum(u / pb, (1 - u) / (1 - pb)); top, bot = half * (.92, .70, .95, .80)[k], half2 * (.72, .95, .60, .90)[k]; ri = (.10, -.18, .22, -.05)[k] * half; a = np.clip(np.minimum(top + v, bot - v) * h * .25, 0, 1)
        up = v < ri; fr = u > pk; g = np.where(up, np.where(fr, (.95, .42, .78, .60)[k], (.55, .80, .40, .92)[k]), np.where(fr, (.34, .70, .20, .45)[k], (.16, .30, .62, .22)[k])); g = g + .35 * np.exp(-((v - ri) * h / 10) ** 2) + .25 * np.exp(-(np.minimum(top + v, bot - v) * h / 12) ** 2); g = np.clip(g + (u - .5) * .12, 0, 1.05)[..., None]; rgb = np.where(g < .5, ICE[0] + (ICE[1] - ICE[0]) * g * 2, ICE[1] + (ICE[2] - ICE[1]) * np.clip(g * 2 - 1, 0, 1)); a = a * .94
        q = np.stack([small(rgb[..., i], W, HH) for i in range(3)], -1); C.append(srgb(q)); A.append(small(a, W, HH) * (np.arange(W) > 0) * (np.arange(W) < W - 1))
    save('fx_shard', np.concatenate(C, 1), np.concatenate(A, 1), True)
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)), 'f4') / 255
def mist(k, N_=256):                                                # 찬 김 넘김 그림 4x4: 옅은 곳부터 뜯겨 나감, 가장자리는 흐리게(날카로우면 불꽃처럼 보임). 사라지는 진하기는 게임에서 입힘
    k = int(k); a = np.asarray(Image.open(os.path.join(IMG, f'burst_mist{k}.png')), 'f4')[..., 3] / 255; R = []
    for i in range(16): th = .02 + .40 * (i / 15) ** 1.6; b = np.clip((a - th) / .55, 0, 1); b = .3 * b + .8 * blur(b, 8); R.append(b * sm(1., .90, np.hypot(*(np.mgrid[0:N_, 0:N_] / (N_ - 1) * 2 - 1))))
    A = np.concatenate([np.concatenate(R[i * 4:i * 4 + 4], 1) for i in range(4)]); save(f'fx_mist{k}', np.ones((*A.shape, 3)), A)
def glit(n=64): Y, X = (np.mgrid[0:n * 4, 0:n * 4] + .5) / (n * 2) - 1; a = np.clip((.80 - np.abs(X) / .62 - np.abs(Y)) * 9, 0, 1) + .35 * np.exp(-(np.hypot(X, Y) / .42) ** 2) * sm(1., .7, np.hypot(X, Y)); a = small(np.clip(a, 0, 1), n, n); save('fx_glit', np.ones((n, n, 3)), a)
def copy(): [save('fx_' + k, np.ones((*(a := np.asarray(Image.open(os.path.join(IMG, f'burst_{k}.png')), 'f4')[..., 3] / 255).shape, 3)), a) for k in ('flash', 'floor')]


if __name__ == '__main__':
    JOBS = ['wing_a', 'wing_c fore', 'wing_c hind', 'body_c', 'shard', 'mist 0', 'mist 1', 'mist 2', 'mist 3', 'glit', 'copy']
    if len(sys.argv) > 1: a = sys.argv[1:]; globals()[a[0]](*a[1:])
    else:
        import subprocess; ps = [(j, subprocess.Popen([sys.executable, __file__, *j.split()])) for j in JOBS]; bad = [j for j, p in ps if p.wait()]; print('실패' if bad else '끝', bad or len(JOBS)); sys.exit(bool(bad))
