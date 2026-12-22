# 마무리: 렌더 + 빛 번짐 + 얇은 어두운 가장자리 + 무기 색 바깥 빛 → Relic_<id>.png,  공격 아이콘(룬만 3D 칼날로) → Skill_<id>.png
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runes
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../exports/icons/rune3d')
G = nd.gaussian_filter
load = lambda p: np.asarray(Image.open(p).convert('RGBA'), float) / 255
def over(d, da, c, a):                       # 아래(d, da) 위에 c 를 a 만큼
    o = a + da * (1 - a); return (c * a[..., None] + d * (da * (1 - a))[..., None]) / np.maximum(o, 1e-5)[..., None], o
def save(rgb, a, path, size):
    im = Image.fromarray((np.clip(np.dstack([rgb * a[..., None], a]), 0, 1) * 65535 / 257).round().astype('uint8')); im = im.resize((size, size), Image.LANCZOS); q = np.asarray(im, float); al = q[..., 3:]; q = np.dstack([np.where(al > 0, np.clip(q[..., :3] / np.maximum(al, 1) * 255, 0, 255), 0), al[..., 0]]); Image.fromarray(q.round().astype('uint8')).save(path)


# ── 기준 = 기존 라이트 비석: 돌 밝기·색, 금 색, 테두리(남색 15,20,38 · 13px), 바깥 빛(크림 230,230,206), 수정 네 개를 그대로 가져와 맞춤 ──
_B = np.asarray(Image.open(os.path.join(OUT, '../_relic_base_130318329623590.png')).convert('RGBA'), float) / 255
def _ref():
    c, a = _B[..., :3], _B[..., 3]; s = a > .98; mx = c.max(-1); gold = s & (c[..., 0] > c[..., 2] + .18); L = c.mean(-1); st = s & ~gold & (mx > .25) & (nd.maximum_filter(L, 61) < .93) & ((mx - c.min(-1)) < .16); lb, n = nd.label(s); sl = nd.find_objects(lb); sz = nd.sum(s, lb, range(1, n + 1)); big = int(np.argmax(sz))
    gems = [(_B[q[0].start - 0:q[0].stop, q[1].start:q[1].stop], lb[q] == i + 1) for i, q in enumerate(sl) if i != big and sz[i] > 900]; gems.sort(key=lambda g: -g[1].sum()); return np.sort(L[st]), c[st].mean(0) / c[st].mean(), np.sort(L[gold]), c[gold].mean(0) / c[gold].mean(), gems
SL, SC, GL, GC, GEMS = _ref(); NAVY, CREAM = np.array([15, 20, 38]) / 255, np.array([230, 230, 206]) / 255
def match(L, m, ref, k=.85):                 # 밝기 분포를 기준 그림과 같게
    v = L[m]; r = np.argsort(np.argsort(v)) / max(1, len(v) - 1); o = L.copy(); o[m] = v * (1 - k) + np.interp(r, np.linspace(0, 1, len(ref)), ref) * k; return o


TINT = {'Polearm': (90, 104, 94), 'Dagger': (95, 88, 112), 'OneHanded': (110, 94, 100), 'Other': (126, 116, 98)}      # 돌 평균 색 (헤비 = 원래 갈색 돌 그대로)
HB = os.path.join(OUT, '../_relic_base_135920852712158.png'); HC = os.path.join(OUT, '../_relic_base_135920852712158_clean.png')
def heavy_clean():                            # 사용자가 마음에 든다고 한 기존 헤비 돌: 룬과 빛만 걷어 내고 돌결은 그대로 이어 붙임
    im = np.asarray(Image.open(HB).convert('RGBA'), float); c, al = im[..., :3].copy(), im[..., 3]; so = nd.binary_closing(nd.median_filter(al, 3) > 236, iterations=2); lb, n = nd.label(so); big = nd.binary_fill_holes(lb == 1 + int(np.argmax(nd.sum(so, lb, range(1, n + 1)))))
    run = big & (c[..., 0] > 236) & (c[..., 1] > 190) & (c[..., 2] > 105); run = nd.binary_opening(run, iterations=2); lb, n = nd.label(run); ys = nd.center_of_mass(run, lb, range(1, n + 1)); sz = nd.sum(run, lb, range(1, n + 1)); run = np.isin(lb, [i + 1 for i in range(n) if sz[i] > 400 and 340 < ys[i][0] < 835]); d = nd.distance_transform_edt(~run)
    front = nd.distance_transform_edt(big) > 34; far = front & (d > 42); base = np.median(c[far], 0); glow = np.array([255, 178, 84.]); b = np.zeros(80)
    for i in range(1, 80): q = front & (d > i - 1) & (d <= i); b[i] = max(0, np.mean([(np.median(c[q][:, j]) - base[j]) / (glow[j] - base[j]) for j in (0, 1)]))
    b = nd.gaussian_filter1d(b, 1.2); b[46:] = 0; k = np.interp(d, np.arange(80), b)[..., None] * (d < 46)[..., None]; un = np.clip((c - k * glow) / np.maximum(1 - k, .25), 8, 200); hole = big & (d < 9); print('빛 세기', b[[4, 9, 14, 20, 30, 40]].round(2)); known = ~hole; r = np.random.default_rng(1); out = np.where(big[..., None] & (d < 46)[..., None], un, c); P = 16
    ok = nd.minimum_filter((front & (d > 15)).astype('uint8'), 2 * P + 1).astype(bool); cy, cx = np.where(ok); print('원본 조각', len(cy))
    todo = hole.copy()
    while todo.any():                         # 이미 아는 이웃과 가장 잘 이어지는 조각을 골라 붙임
        kd = nd.uniform_filter(known.astype(float), 2 * P + 1); kd[~todo] = -1; y, x = np.unravel_index(np.argmax(kd), kd.shape); s = np.s_[y - P:y + P + 1, x - P:x + P + 1]; kn = known[s]; t = out[s]; sel = r.integers(0, len(cy), 700); best = min(sel, key=lambda i: (((out[cy[i] - P:cy[i] + P + 1, cx[i] - P:cx[i] + P + 1] - t) ** 2).sum(-1) * kn).sum()); q = out[cy[best] - P:cy[best] + P + 1, cx[best] - P:cx[best] + P + 1].copy()
        a = np.where(kn, 0, 1.0); a = np.maximum(a, np.clip(1 - nd.distance_transform_edt(kn) / 4, 0, 1) * (d[s] < 14)); out[s] = t * (1 - a[..., None]) + q * a[..., None]; inn = np.zeros_like(kn); inn[4:-4, 4:-4] = True; known[s] |= inn & hole[s]; todo = hole & ~known; out[s][~known[s] & hole[s]] = t[~known[s] & hole[s]]
    Image.fromarray(np.dstack([np.clip(out, 0, 255), al]).round().astype('uint8')).save(HC)
# 룬 색: 헤비 = 기존 그림에서 잰 값 그대로. 다른 무기는 같은 밝기·같은 빛 세기로 무기 색만 (창은 기존 창 성유물 룬 색)
RUNE = {'TwoHandedHeavy': ((254, 231, 167), (255, 178, 84)), 'Polearm': ((222, 255, 232), (84, 240, 140)), 'Dagger': ((234, 218, 255), (172, 108, 255)), 'OneHanded': ((255, 218, 238), (255, 92, 184)), 'Other': ((255, 246, 212), (255, 206, 104))}
def glowrune(c, f, kind, u):                 # 기존 헤비 돌과 같은 새김: 거리마다 빛 세기 b(d), 잔상 획은 옅게
    core, glow = (np.array(v) / 255 for v in RUNE[kind]); prof = lambda d: np.interp(d / u, [0, 2, 4, 9, 14, 20, 30, 42], [.80, .70, .60, .35, .21, .12, .04, 0]); b = np.maximum(prof(nd.distance_transform_edt(f < .75)), .55 * prof(nd.distance_transform_edt(f < .25) * 1.4)); b = G(b, 1.0 * u)[..., None]
    c = c * (1 - b) + glow * b; k = np.clip(f * 1.25, 0, 1)[..., None]; t = np.clip((f - .35) / .5, 0, 1)[..., None]; return c * (1 - k) + (glow * (1 - t) + core * t) * k
def project(K, C, rune, n):                 # 룬을 돌 앞면(평평한 면 z = T)에 붙였을 때 화면 자리
    rx, ry, rs = K['rune']; rt, up, loc = np.array(C['rt']), np.array(C['up']), np.array(C['loc']); J, I = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); u, v = (J / n - .5) * K['view'], (.5 - I / n) * K['view']; z = K['T'] - loc[2]; u = u + loc[0] * rt[0] + loc[1] * rt[1] - z * rt[2]; v = v + loc[0] * up[0] + loc[1] * up[1] - z * up[2]
    A = np.linalg.inv(np.array([[rt[0], rt[1]], [up[0], up[1]]])); x, y = A[0, 0] * u + A[0, 1] * v, A[1, 0] * u + A[1, 1] * v; m = 1024; F = runes.field(rune, m, 1.12); return np.clip(nd.map_coordinates(G(F, .7), [((1 - (y - ry) / rs) / 2) * m - .5, (((x - rx) / rs + 1) / 2) * m - .5], order=1), 0, 1)
def relic(kind, rune, size=1024):
    col = np.array(runes.COLOR[kind]) / 255; p = os.path.join(OUT, f'Relic_{rune}.png')
    if kind == 'TwoHandedHeavy':
        if not os.path.exists(HC): heavy_clean()
        B = load(HC); f = np.zeros((1024, 1024)); k = 430; x, y = 512, 566; f[y - k // 2:y + k // 2, x - k // 2:x + k // 2] = runes.field(rune, k, 1.12); a = B[..., 3]; save(np.where((a > .97)[..., None], glowrune(B[..., :3], f, kind, 1), B[..., :3]), a, p, size); return p
    d = os.path.join(OUT, '_work', kind); K = json.load(open(d + '/meta.json')); R, M = load(d + '/render.png'), load(d + '/mask.png'); n = R.shape[0]; u = n / 1024; a = R[..., 3]; c = R[..., :3]; L = c.mean(-1); s = a > .5; g3 = np.clip(M[..., 2] / np.maximum(a, .01), 0, 1)[..., None]; gold = s & (g3[..., 0] > .5); st = s & ~gold
    ref = HL / HL.mean(); t = np.array(TINT[kind]) / 255; c = np.clip(match(L, st, ref * t.mean(), .8)[..., None] * t / t.mean() * (1 - g3) + match(L, gold, HG, .8)[..., None] * HGC * g3, 0, 1); f = project(K, json.load(open(d + '/cam.json')), rune, n) * (1 - g3[..., 0]) * a; sol, sa = glowrune(c, f, kind, u), a.copy(); body = np.zeros((n, n), bool)
    for (g, gm), (x, y) in zip(GEMS, K['gems']):                                                              # 수정: 라이트 것을 무기 색으로
        lum = g[..., :3].max(-1); q = np.clip((g[..., 2] - g[..., 0]) / np.maximum(g[..., 2], .01) * 1.5, 0, 1)[..., None]; nc = np.where((lum < .3)[..., None], NAVY, lum[..., None] * (1 - q + q * (col / col.max() * .9 + .1))); im = Image.fromarray((np.clip(np.dstack([nc, gm]), 0, 1) * 255).astype('uint8'))
        if u != 1: im = im.resize((max(1, int(im.width * u)), max(1, int(im.height * u))), Image.LANCZOS)
        g2 = np.asarray(im, float) / 255; h, w = g2.shape[:2]; i, j = int(n / 2 - y / K['view'] * n - h / 2), int(n / 2 + x / K['view'] * n - w / 2); r = np.s_[i:i + h, j:j + w]; sol[r], sa[r] = over(sol[r], sa[r], g2[..., :3], g2[..., 3]); body[r] |= g2[..., 3] > .5
    D = nd.distance_transform_edt(a < .5); line = np.clip(12.5 * u - D + .5, 0, 1); body |= D < 12.5 * u; H = nd.distance_transform_edt(~body); halo = .60 * np.exp(-(H / (29 * u)) ** 1.15) * np.clip((78 * u - H) / (24 * u), 0, 1)
    o, oa = (col * .62 + .38 * np.array([1, .97, .9])) * np.ones((n, n, 3)), halo; o, oa = over(o, oa, NAVY * np.ones((n, n, 3)), line); o, oa = over(o, oa, sol, sa); save(o, oa, p, size); return p
def _href():
    im = np.asarray(Image.open(HB).convert('RGBA'), float) / 255; c, a = im[..., :3], im[..., 3]; s = a > .98; mx = c.max(-1); L = c.mean(-1); st = s & (nd.maximum_filter(mx, 45) < .62) & (mx > .12); st |= s & (mx < .56) & (mx > .2) & (c[..., 0] - c[..., 2] < .13); Y = np.arange(1024)[:, None]; gold = s & (c[..., 0] - c[..., 2] > .12) & (mx > .4) & (mx < .99) & ((Y < 340) & (Y > 255) | (Y > 838)); return np.sort(L[st]), np.sort(L[gold]), c[gold].mean(0) / c[gold].mean()
HL, HG, HGC = _href()


def ball(P):                                         # 점들을 감싸는 가장 작은 원
    c = (P.min(0) + P.max(0)) / 2.
    for i in range(1, 1500): c = c + (P[np.argmax(((P - c) ** 2).sum(1))] - c) / (i + 1)
    return c, np.sqrt(((P - c) ** 2).sum(1).max())


FILL, TIP, MASS, WIDE = .452, .488, .45, 1.16          # 굵은 획이 닿는 반지름 · 바늘 끝 한계 · 무게 중심 쪽으로 옮기는 정도 · 홀쭉한 룬을 넓히는 한계
def fit(f, n):                                       # 동그란 스킬 칸용: 원 기준으로 꽉 차게, 가운데로 (2026-12-23 사용자 "조금 더 꽉 차고 중앙에")
    from scipy.ndimage import affine_transform, binary_opening, binary_erosion
    m = binary_opening(f > .3, iterations=max(2, len(f) // 200)); q = lambda t: np.argwhere(t & ~binary_erosion(t)).astype(float); P, T = q(m), q(f > .3)
    h, w = np.ptp(P, axis=0); S = np.array([1., np.clip(.86 * h / w, 1, WIDE)]) if w < h else np.array([np.clip(.86 * w / h, 1, WIDE), 1.]); P, T = P * S, T * S
    c, r = ball(P); g = f * np.where(f > .8, 1, .35) * m; yy, xx = np.mgrid[:len(f), :len(f)]; c = c + (np.array([(g * yy).sum(), (g * xx).sum()]) / g.sum() * S - c) * MASS
    R = lambda Q: np.sqrt(((Q - c) ** 2).sum(1).max()); z = min(FILL * n / R(P), TIP * n / R(T)); return np.clip(affine_transform(f, 1 / (S * z), (c - (n - 1) / 2 / z) / S, (n, n), order=1), 0, 1)


def skill(kind, rune, size=512, n=1024):             # 공격 아이콘: 룬만 크게. 흰 칼날(가운데가 솟은 3D 면) + 무기 색 빛, 잔상 획은 무기 색
    col = np.array(runes.COLOR[kind]) / 255; f = fit(np.pad(runes.field('slot_' + rune if 'slot_' + rune in runes.R else rune, n, 1.12), n // 8), n); u = n / 1024
    on = np.clip(f / .3, 0, 1); d = G(nd.distance_transform_edt(f > .15), 2.5 * u); gy, gx = np.gradient(G(d, 1.5 * u)); s = np.clip(.5 + .62 * (gx * .55 + gy * .83), 0, 1) * np.clip(d / (4 * u), 0, 1) + .5 * (1 - np.clip(d / (4 * u), 0, 1)); s = G(s, 1.6 * u)[..., None]
    white, shade = col * .03 + .97, col * .42 + .58; face = white * s ** .7 + shade * (1 - s ** .7); gh = np.clip((.86 - f) / .4, 0, 1)[..., None]; face = face * (1 - gh) + (col * .62 + .38) * gh
    g1 = np.clip(G(f, 5 * u) * 1.2 + G(f, 13 * u) * 1.0, 0, 1); g2 = np.clip(G(f, 30 * u) * 1.05 + G(f, 62 * u) * .6, 0, 1); dk = np.clip(G(on, 9 * u) * 1.5, 0, 1) * .55
    yy, xx = np.mgrid[:n, :n]; rr = np.hypot(yy - n / 2, xx - n / 2) / n; e = np.clip((.5 - rr) / .06, 0, 1); g1, g2, dk = g1 * e, g2 * e, dk * e      # 빛은 원 가장자리에서 사라지게 (네모난 끝이 안 보이게)
    o, oa = col * .10 * np.ones((n, n, 3)), dk; o, oa = over(o, oa, col * np.ones((n, n, 3)), np.clip(g1 * .85 + g2 * .55, 0, .96)); o, oa = over(o, oa, np.clip(face, 0, 1), on * np.clip(.25 + f, 0, 1)); p = os.path.join(OUT, f'Skill_{rune}.png'); save(o, oa, p, size); return p
