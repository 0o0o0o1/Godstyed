# 무기별 성유물 돌 조각 (2026-12-23): numpy 로 1024 높이 지도·색 지도를 만들고 → Blender 가 진짜 3D 로 렌더 (stone_render.py)
# make(kind, rune) → 폴더에 h.npy(높이), alb.png(색), emi.png(빛나는 룬), meta.json(금테 길·보석 자리)
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runes
N = 1100; EXT = 1.12; VIEW = 2.66                       # 그림 −EXT..EXT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../exports/icons/rune3d')
ax = (np.arange(N) + .5) / N * 2 * EXT - EXT; X, Y = np.meshgrid(ax, -ax)


def fbm(seed, f, oct=5, gain=.5, stretch=(1, 1), rot=0):
    r = np.random.default_rng(seed); o = np.zeros((N, N)); a = 1; s = 0
    for i in range(oct):
        n = max(3, int(f * 2 * EXT)) + 3; g = r.standard_normal((n + 3, n + 3)); c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u, v = ((X * c + Y * z) * stretch[0], (-X * z + Y * c) * stretch[1]); o += a * nd.map_coordinates(g, [(v / EXT * .5 + .5) * n + 1, (u / EXT * .5 + .5) * n + 1], order=3, mode='wrap'); s += a * a; a *= gain; f *= 2
    return o / math.sqrt(s)
def cells(seed, k, warp=.05, sy=1.0):       # 갈라짐: 가장자리까지 거리, 칸마다 값
    r = np.random.default_rng(seed); p = r.uniform(-1.3, 1.3, (k, 2)); q = np.c_[(X + warp * fbm(seed + 1, 3)).ravel(), ((Y + warp * fbm(seed + 2, 3)) * sy).ravel()]; p[:, 1] *= sy
    d, i = cKDTree(p).query(q, 2); return (d[:, 1] - d[:, 0]).reshape(N, N), r.uniform(0, 1, k)[i[:, 0]].reshape(N, N), i[:, 0].reshape(N, N)
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t[..., None]
C = lambda h: (np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255) ** 2.2


def arcpts(c, r, a0, a1, n=24): return [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
# out = 외곽, T = 두께, rune = (x, y, 반크기), gold = 금테가 지나는 외곽 구간(점들), gems
COL = dict(col=('74767c', '8a8c92', 'bcbec4', '34363d'), rough=.85)
KIND = {   # out = 외곽(각진 점), T = 두께, chip = (떨어진 조각 수, 깊이), rune = (x, y, 반크기), gold = 곧은 금 막대가 지나는 점, gems = 수정 자리
    # 헤비: 넓고 두꺼운 바위
    'TwoHandedHeavy': dict(out=[(-.52, .80), (.30, .86), (.72, .62), (.86, .10), (.80, -.50), (.50, -.84), (-.40, -.86), (-.80, -.60), (-.88, .02), (-.80, .52)], T=.52, chip=(16, .20), rune=(0, -.03, .60), bev=1.25,
        gold=[[(-.86, .18), (-.80, .52), (-.52, .80), (.06, .835)], [(.82, -.28), (.80, -.50), (.50, -.84), (-.02, -.85)]], gems=[(-.98, .86), (1.04, .80), (-1.04, -.60), (1.05, -.06)], **COL),
    # 창: 길고 뾰족한 돌
    'Polearm': dict(out=[(.0, 1.08), (.34, .44), (.50, .0), (.40, -.52), (.14, -1.02), (-.10, -1.04), (-.40, -.56), (-.50, -.04), (-.36, .42)], T=.36, chip=(14, .12), rune=(.0, -.16, .40),
        gold=[[(-.42, .22), (-.36, .42), (.0, 1.08), (.34, .44), (.42, .24)], [(.40, -.50), (.14, -1.02), (-.10, -1.04), (-.20, -.88)]], gems=[(-.66, .78), (.74, .66), (-.80, -.46), (.78, -.66)], **COL),
    # 단검: 휘어진 칼날 모양
    'Dagger': dict(out=[(.72, 1.06), (.20, .92), (-.24, .62), (-.50, .20), (-.60, -.28), (-.46, -.76), (-.12, -1.04), (.22, -.96), (.42, -.60), (.44, -.12), (.46, .30), (.56, .68)], T=.36, chip=(14, .12), rune=(-.05, -.24, .41),
        gold=[[(-.55, -.02), (-.50, .20), (-.24, .62), (.20, .92), (.72, 1.06)], [(.43, -.36), (.42, -.60), (.22, -.96), (-.12, -1.04)]], gems=[(-.70, .84), (.92, .42), (-.92, -.42), (.80, -.62)], **COL),
    # 한손: 둥근 돌 (12각으로 다듬음)
    'OneHanded': dict(out=arcpts((0, 0), .86, 8, 338, 12), T=.42, chip=(14, .12), rune=(0, 0, .60),
        gold=[arcpts((0, 0), .86, 158, 68, 4), arcpts((0, 0), .86, -22, -112, 4)], gems=[(-.92, .88), (.98, .76), (-1.02, -.64), (.88, -.94)], **COL),
    # 공용(모든 무기): 위가 뾰족한 넓은 돌판
    'Other': dict(out=[(0, 1.02), (.50, .70), (.66, .28), (.62, -.44), (.50, -.92), (-.48, -.94), (-.62, -.42), (-.66, .30), (-.48, .70)], T=.38, chip=(14, .12), rune=(0, -.07, .60),
        gold=[[(-.655, .34), (-.48, .70), (0, 1.02), (.50, .70), (.655, .30)], [(.60, -.52), (.50, -.92), (.0, -.93)]], gems=[(-.84, .80), (.90, .72), (-.92, -.50), (.88, -.70)], **COL),
}


def make(kind, seed=3):
    K = KIND[kind]; d = os.path.join(OUT, '_work', kind); os.makedirs(d, exist_ok=True); r = np.random.default_rng(seed); px = 2 * EXT / N; T = K['T']
    w = .010; Xw, Yw = X + w * fbm(seed, 6, 5, .6), Y + w * fbm(seed + 9, 6, 5, .6); im = Image.new('L', (N * 2, N * 2)); ImageDraw.Draw(im).polygon([((x / EXT + 1) * N, (1 - y / EXT) * N) for x, y in K['out']], fill=255); m = np.asarray(im.resize((N, N), Image.BOX), float) / 255
    m = nd.map_coordinates(nd.gaussian_filter(m, 3), [(-Yw / EXT + 1) / 2 * N - .5, (Xw / EXT + 1) / 2 * N - .5], order=1); ins = m > .5; D = (nd.distance_transform_edt(ins) - nd.distance_transform_edt(~ins)) * px
    front = T + .012 * fbm(seed + 3, 1.6, 2); h = front.copy(); pts = np.array(K['out']); k, dep = K['chip']; rn = lambda i: .010 * fbm(seed + 200 + i, 7, 4, .6)
    for i in range(len(pts)):                    # 앞면 모서리: 거칠게 깨진 밝은 면 (구간마다 폭이 다름)
        p, q = pts[i], pts[(i + 1) % len(pts)]; t = (q - p) / np.hypot(*(q - p)); nn = np.array([-t[1], t[0]]); nn = nn if nn @ (-(p + q) / 2) > 0 else -nn
        for _ in range(1): ang = math.atan2(nn[1], nn[0]) + r.normal(0, .16); off = r.uniform(.028, .062); o = p + (q - p) * r.uniform(.2, .8); h = np.minimum(h, T - (off - (X - o[0]) * math.cos(ang) - (Y - o[1]) * math.sin(ang) + rn(i)) * r.uniform(.8, 1.3))
    for i in range(k):                           # 떨어져 나간 조각
        j = r.integers(len(pts)); p = pts[j] + (pts[(j + 1) % len(pts)] - pts[j]) * r.random(); a = math.atan2(-p[1], -p[0]) + r.normal(0, .6); h = np.minimum(h, T - (r.uniform(.02, dep * .62) - (X - p[0]) * math.cos(a) - (Y - p[1]) * math.sin(a) + rn(60 + i)) * r.uniform(.9, 1.8))
    bev = S(front - h, .004, .02); e, v, _ = cells(seed + 5, K.get('cells', 62), .010); h += (v - .5) * .022 * (1 - bev)
    crk = np.exp(-(e / .0100) ** 2) * (1 - .5 * bev) * S(fbm(seed + 7, 1.4, 2), -1.5, -.8); e2, _, _ = cells(seed + 8, 170, .012); crf = np.exp(-(e2 / .006) ** 2) * S(fbm(seed + 11, 1.8, 2), .7, 1.2)
    grain = fbm(seed + 12, 24, 4, .72); h -= .046 * crk + .020 * np.exp(-(e / .030) ** 2) + .016 * crf; h += .0052 * grain + .005 * fbm(seed + 13, 7, 3); q = np.clip(D / .045, 0, 1); h = h * (1 - (1 - q) ** 2.4); h[~ins] = -.02
    c0, c1, c2, c3 = map(C, K['col']); A = mix(np.broadcast_to(c0, (N, N, 3)), c1, S(fbm(seed + 20, 2.2, 4, .6) + (v - .5) * 1.2, -1.2, 1.2)); A = mix(A, c3, .42 * S(fbm(seed + 21, 2.6, 4, .55), .5, 1.7)); A = mix(A, c2, .40 * bev); A *= (1 + .13 * grain)[..., None]; A = mix(A, c3 * .12, np.clip(crk * 1.05 + crf * .6, 0, .97))
    Image.fromarray((np.clip(A, 0, 1) ** (1 / 2.2) * 255).astype('uint8')).save(d + '/alb.png'); np.save(d + '/h.npy', h.astype('float32')); np.save(d + '/ins.npy', ins)
    json.dump(dict(kind=kind, rune=K['rune'], ext=EXT, view=VIEW, n=N, gold=K['gold'], gems=K['gems'], T=T, rough=K['rough']), open(d + '/meta.json', 'w'))


if __name__ == '__main__': make(sys.argv[1])
