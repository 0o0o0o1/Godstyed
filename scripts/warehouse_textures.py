# 물류 창고(Town2, 인수인계 ⑦-24) 전용 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/warehouse/<키>_<채널>.png
#   python scripts/warehouse_textures.py [이름...]      이름 없으면 전부 (프로세스 6개, 진행 막대)
#   검사: python scripts/tile_tools.py exports/textures/warehouse --u sheet,sheetb,sheetr,roof,roofb,roofr,sky --skip sign,num,hazard,paint
#   어느 메시 재질이 어느 그림을 쓰는지 = scripts/warehouse_mats.py. 입힌 미리보기 = scripts/warehouse_texprev.py
# UV (scripts/warehouse_build.py patch·planar_uv):
#   sheet* 12 × 18 스터드 (이미지 아래 = 벽 밑 34.5, 위 = 처마) · roof*·sky 12 × 46.5 (v 0 = 용마루 = 이미지 아래 → 그릴 때는 위가 용마루, 저장할 때 뒤집음)
#     세로는 한 번만 이어짐 → 밑단·처마 녹과 긴 녹물을 그려도 됨. 골은 메시에 있음 → 안 그림. 장마다 가로로 엇갈리니 무늬가 골과 맞을 필요 없음.
#   floor 16 · core·lino 12 (core 세로는 안 움직임: 층 바닥이 로컬 높이 4·15 라 12 로 안 맞음 → 높이 띠·걸레받이 못 그림) · conc 9 · deck 8 · steel·metal 6
#   칠한 쇠 (rack shelf rail fork drum hazard 4 · door 6 · truck trucki 8) = 색만 따로, 까짐 무늬(Normal·Roughness)는 chip 하나 (넓은 판 door·truck·trucki 는 chipb)
#   sign 17 × 4.4 한 장 (영어) · num 1.7 × 1.1 판 넷 · paint 폭 .42 × 길이 4 (알파) · glass·sky 알파
# 큰 얼룩은 낡음 조각 (주차 빌딩 wearf·wearg·wearw 그대로) 몫 → 타일은 flat() 으로 고르게.
import sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import office_textures as K
import parking_textures as PK
import tile_tools as TT
from office_textures import smooth, mix, rgb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "warehouse")
N = 1024


class Tile:
    """가로 Tu × 세로 Tv 스터드 한 장. 무늬 크기를 스터드로 적음 (늘어나는 비율은 알아서)."""

    def __init__(s, Tu, Tv, seed):
        s.Tu, s.Tv, s.pu, s.pv, s.rng = Tu, Tv, N / Tu, N / Tv, np.random.default_rng(seed)
        s.x = np.repeat(((np.arange(N) + .5) / s.pu)[None, :], N, 0); s.y = np.repeat(((np.arange(N) + .5) / s.pv)[:, None], N, 1)   # y = 위에서 아래로

    def g(s, su, sv=None, o=5):
        """평균 0·표준편차 1 노이즈. su·sv = 무늬 크기 (스터드)."""
        a = K.fbm(1.0, o, (su * s.pu, (sv or su) * s.pv), s.rng); return (a - a.mean()) / a.std()

    def grain(s):
        a = K.noise(1.0, (1.2, 1.2), s.rng); return (a - a.mean()) / a.std()


def col0(c):
    return np.ones((N, N, 3)) * rgb(c)


def drip(mask, keep, wrap=True):
    """아래로 흐른 자국. keep = 줄(행)마다 남는 비율 (열마다 다르게 줄 수 있음)."""
    out = mask.copy(); run = np.zeros(N)
    for _ in range(2 if wrap else 1):
        for i in range(N):
            run = np.maximum(mask[i], run * (keep[i] if np.ndim(keep) == 2 else keep)); out[i] = np.maximum(out[i], run)
    return out


def flat(c, frac, axis="uv", hue=.2):
    """tile_tools.flatten 과 같되 밝기로만 고르게 (채널마다 따로 하면 녹 둘레가 푸르게 뜸). hue = 색 쪽도 고르게 할 정도."""
    k = TT.flatten(c, frac, axis); lum = c @ np.array([.3, .59, .11]); L = TT.flatten(np.dstack([lum] * 3), frac, axis)[..., 0]
    return np.clip(mix(c * (L / np.maximum(lum, 1e-3))[..., None], k, hue), 0, 1)


def put(name, ch, a):
    os.makedirs(OUT, exist_ok=True); a = np.clip(a, 0, 1)
    Image.fromarray((a * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, "%s_%s.png" % (name, ch)))


def nrm(name, h, k=3.0):
    put(name, "Normal", K.normal_from_height(h, k * 2.4))


def rust(t, deep=.5):
    """녹 색 (주황 갈색 ↔ 짙은 갈색, 잔결)."""
    a = smooth(-1.2, 1.2, t.g(.35)); b = smooth(0, 1.6, t.g(.09, o=3))
    c = mix(col0((122, 73, 42)), col0((80, 48, 34)), a * (.5 + deep)); c = mix(c, col0((158, 96, 50)), .45 * b * (1 - .6 * a))
    return c * (1 + .07 * t.grain())[..., None]


# ---------------- 골판 (벽·지붕) ----------------
RL = 46.5                                                            # 지붕 한 면 길이 (warehouse_build.RL)


def panel(kind, paint, seed, bleach, heavy, Tv, slope):
    """골판 한 장. bleach 바랜 정도, heavy 녹 심함. 그림은 위 = 물 흐르는 쪽 위."""
    t = Tile(12, Tv, seed); top, bot = t.y, t.Tv - t.y; L = Tv / 18.0
    pc = col0(paint) * (1 + .030 * t.g(.5, 5 * L) + .020 * t.grain())[..., None]
    chalk = smooth(-.4, 1.9, t.g(.22, 7 * L)); pc = mix(pc, mix(pc, col0((204, 202, 190)), .55), bleach * chalk)        # 햇빛에 바랜 세로 결
    pc = mix(pc, pc * rgb((206, 196, 176)), .55 * smooth(-.3, 1.6, t.g(.3, 2.2 * L)))                                       # 누런 때
    # 녹: 잔 까짐 + 밑단·윗단 + (심한 장은 전체)
    a = .75 * t.g(.42, .55) + .55 * t.g(.10, o=3); a /= a.std()
    low = smooth(3.2 * L, 0, bot + .8 * L * t.g(.6)); cap = smooth(1.3 * L, 0, top + .35 * L * t.g(.6))
    lev = 2.15 - 1.9 * low - 1.2 * cap if not heavy else .55 - 1.1 * low - .6 * cap - .35 * t.g(.45, 6 * L)
    rs = smooth(lev - .12, lev + .12, a); ring = smooth(lev - .55, lev - .05, a) * (1 - rs)                                  # 녹 / 부풀어 얼룩진 테두리
    # 못 자국 (띠장 높이마다) + 아래로 흐른 녹물
    nail = np.zeros((N, N)); rows = (1.0, 6.2, 11.6, 16.6) if not slope else tuple(1.2 + 5.6 * i for i in range(8))
    for yy in rows:
        for k in range(14):
            if t.rng.random() < .3:
                continue
            cx = (k + .5) * 12 / 14 + t.rng.uniform(-.06, .06); d = np.hypot(np.minimum(np.abs(t.x - cx), 12 - np.abs(t.x - cx)), t.y - yy - t.rng.uniform(-.05, .05))
            nail = np.maximum(nail, smooth(.15, .06, d) * t.rng.uniform(.55, 1))
    ln = smooth(-1.8, 1.8, t.g(.14, 60, 2)); src = np.maximum(.8 * rs * smooth(-.2, 1.2, t.g(.12, 60, 2)), nail)
    run = drip(src, np.exp(-1 / (t.pv * (.25 + (2.6 if slope else 1.7) * ln ** 2))), wrap=False) * (1 - rs)
    edge = smooth(0, .6, t.g(.07, 3.0, 3)) * .35 + .65
    R = rust(t, .75 if heavy else .45)
    c = mix(pc, pc * rgb((190, 158, 128)), .8 * ring); c = mix(c, mix(pc * .6, col0((128, 78, 46)), .7), .72 * run * edge); c = mix(c, R, rs)
    c = mix(c, col0((58, 42, 34)), .75 * nail)
    wash = smooth(-.2, 1.8, t.g(.16, 9 * L)) * smooth(Tv * .55, 0, top); c = mix(c, c * .62, .42 * wash)                      # 위에서 흐른 검은 때
    mud = smooth(2.4 * L, 0, bot + .7 * L * t.g(.5)); c = mix(c, col0((84, 74, 58)), .38 * mud * (1 - .5 * rs))             # 튄 흙
    h = .5 - .10 * rs * (1 - smooth(-.5, 1.5, t.g(.08, o=3))) + .05 * ring + .015 * t.grain()
    ro = .58 + .10 * chalk + .30 * rs + .12 * run + .12 * mud
    c = flat(np.clip(c, 0, 1), 1 / 24, "u")
    if slope:
        c, h, ro = c[::-1], h[::-1], ro[::-1]
    return c, h, ro


def _p(name, nr, *a):
    c, h, ro = panel(name, *a); put(name, "Color", c)
    if nr:
        nrm(name, h, 3.5); put(name, "Roughness", ro)


def sheet(): _p("sheet", 1, (130, 140, 141), 501, .40, False, 18, False)
def sheetb(): _p("sheetb", 0, (156, 163, 156), 501, .62, False, 18, False)
def sheetr(): _p("sheetr", 1, (122, 132, 132), 503, .35, True, 18, False)
def roof(): _p("roof", 1, (112, 84, 70), 504, .30, False, RL, True)
def roofb(): _p("roofb", 0, (138, 116, 100), 504, .55, False, RL, True)
def roofr(): _p("roofr", 0, (116, 88, 74), 506, .30, True, RL, True)


def sky():
    """유리섬유 채광판: 누렇게 바램, 실 결, 때 낀 자리는 덜 비침."""
    t = Tile(12, RL, 507)
    c = col0((196, 198, 172)) * (1 + .03 * t.g(.5, 6) + .025 * t.grain())[..., None]
    fib = smooth(.9, 2.2, t.g(.03, .5, 2)); c = mix(c, col0((222, 220, 200)), .4 * fib)
    d = smooth(-.8, 1.9, .7 * t.g(.3, 9) + .7 * t.g(.5, 1.2)); c = mix(c, col0((92, 88, 66)), .62 * d)
    c = mix(c, col0((62, 70, 44)), .55 * smooth(1.1, 2.1, t.g(.35, .9)))                                                     # 이끼 점
    al = .74 + .24 * d; c = flat(c, 1 / 24, "u"); al = flat(np.dstack([al] * 3), 1 / 24, "u")[..., 0]
    put("sky", "Color", np.dstack([c, al])[::-1])


def glass():
    """깨지고 남은 창유리: 먼지 막 (닦이지 않은 얼룩), 흐른 물자국."""
    t = Tile(4, 4, 508); a = smooth(-1.4, 1.8, .7 * t.g(.5) + .5 * t.g(.12, 1.2) + .3 * t.g(.05))
    c = mix(col0((150, 166, 162)), col0((146, 138, 116)), a) * (1 + .03 * t.grain())[..., None]
    spot = smooth(1.5, 2.2, t.g(.06, o=3)); c = mix(c, col0((92, 84, 68)), .5 * spot)
    put("glass", "Color", np.dstack([flat(c, .12), np.clip(flat(np.dstack([.36 + .26 * a + .2 * spot] * 3), .035)[..., 0], 0, .95)]))


# ---------------- 콘크리트·바닥·벽 ----------------
def _tone(c, to):
    m = c.reshape(-1, 3).mean(0); return np.clip(c * (rgb(to) / m), 0, 1)


def conc():
    """콘크리트 벽·계단·깨진 조각 9 × 9: 기포 구멍, 드러난 골재, 찌든 때. 색 = 기존 고가 (150,144,134) 쪽."""
    PK.setN(N); c, h, ro = PK.conc_base(9.0, 511); t = Tile(9, 9, 512)
    hole = np.clip(K.blur(K.spots(t.rng, 420, 1.6, 5.5), .7), 0, 1) * smooth(-.6, .9, t.g(1.2)); c = mix(c, c * .45, .8 * hole); h = h - .22 * hole
    sp = smooth(1.55, 1.75, t.g(.4) * .8 + .5 * t.g(.08, o=3))   # 겉이 떨어진 자리 (작게)
    c = mix(c, c * rgb((214, 206, 192)) * (1 + .10 * t.g(.07, o=2))[..., None], .9 * sp); h = h - .10 * sp + .03 * sp * t.g(.06, o=2)
    c = mix(c, c * rgb((176, 160, 132)), .5 * smooth(.1, 1.7, t.g(.18, .9)))                                                   # 짧게 흐른 때
    c = flat(_tone(c, (146, 140, 129)), 1 / 9)
    put("conc", "Color", c); nrm("conc", h, 3.5); put("conc", "Roughness", ro + .06 * sp)


def floor():
    """창고 바닥 16 × 16: 쇠흙손으로 문지른 짙은 콘크리트, 8 간격 톱자국 줄눈 (가장자리 이 빠짐), 긁힘."""
    PK.setN(N); c, h, ro = PK.conc_base(16.0, 515); t = Tile(16, 16, 516)
    c = _tone(c, (116, 113, 105))
    where = smooth(.5, 1.6, t.g(1.1))
    for a, b, k in ((.8, .03, .4), (.05, .5, .25)):
        s = smooth(2.2, 3.0, t.g(a, b, 2)) * where; c = mix(c, c * 1.3, k * s); h = h - .03 * s
    c = mix(c, col0((40, 37, 33)), .75 * smooth(2.0, 2.5, t.g(.16, o=3)))                                                      # 작은 기름 방울
    c = flat(c, 1 / 16)
    dj = np.minimum(np.abs((t.x + .01 * t.g(.6)) % 8 - 4), np.abs((t.y + .01 * t.g(.6)) % 8 - 4)); chipw = .035 + .05 * smooth(.6, 1.8, t.g(.18))
    j = smooth(chipw + .03, chipw, dj); c = mix(c, col0((50, 46, 40)), .85 * j); c = mix(c, c * .84, .6 * smooth(.35, .0, dj) * (1 - j)); h = h - .3 * j
    put("floor", "Color", c); nrm("floor", h, 3.0); put("floor", "Roughness", ro - .10 + .15 * j)


def core():
    """사무실 벽 12 × 12: 크림색 칠한 블록 (2 × 1 반장 엇갈림). 층 높이와 안 맞아 띠·걸레받이 없음."""
    t = Tile(12, 12, 520); r = np.floor(t.y).astype(int); fx = (t.x / 2 + .5 * (r % 2)) % 1; fy = t.y % 1
    d = np.minimum(np.minimum(fx, 1 - fx) * 2, np.minimum(fy, 1 - fy)); j = smooth(.075, .03, d)
    c = col0((178, 170, 146)) * (1 + .020 * t.grain() + .028 * t.g(.12, o=3))[..., None]
    bi = (np.floor(t.x / 2 + .5 * (r % 2)).astype(int) % 6) + 6 * r; c *= t.rng.uniform(.965, 1.03, 72)[bi][..., None]
    c = mix(c, c * rgb((196, 178, 142)), .55 * smooth(-.2, 1.6, t.g(.35))); c = mix(c, c * .6, .4 * smooth(.9, 2.2, t.g(.12, 1.1)))   # 누런 때·흐른 자국
    q = t.g(.32) * .75 + .6 * t.g(.07, o=3); pe = smooth(1.72, 1.82, q + .35 * j); lip = smooth(1.45, 1.72, q + .35 * j) * (1 - pe)
    c = mix(c, c * 1.10, .5 * lip); c = mix(c, col0((128, 123, 114)) * (1 + .09 * t.g(.05, o=2))[..., None], pe)               # 칠 벗겨져 블록 드러남
    c = mix(c, col0((92, 84, 68)), .55 * j * smooth(-.8, 1, t.g(.4))); c = mix(c, c * .82, .5 * smooth(.16, .05, d))
    c = flat(np.clip(c, 0, 1), 1 / 12)
    h = .5 - .16 * j - .07 * pe + .02 * lip + .012 * t.g(.06, o=2)
    put("core", "Color", c); nrm("core", h, 3.5); put("core", "Roughness", .62 + .2 * pe + .15 * j + .05 * t.g(.3) * .5)


def lino():
    """사무실 바닥 12 × 12: 2 스터드 장판 타일 두 색 (바둑판), 닳음·긁힘·들뜬 모서리."""
    t = Tile(12, 12, 524); i, jn = np.floor(t.x / 2).astype(int), np.floor(t.y / 2).astype(int); fx, fy = t.x % 2, t.y % 2
    d = np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)); c = np.where(((i + jn) % 2 == 0)[..., None], col0((124, 118, 100)), col0((106, 103, 90)))
    c = c * t.rng.uniform(.965, 1.035, 36)[i + 6 * jn][..., None] * (1 + .025 * t.grain())[..., None]
    fl = smooth(.9, 1.6, t.g(.06, o=2)); fk = smooth(1.0, 1.6, t.g(.07, o=2)); c = mix(c, c * 1.22, .4 * fl); c = mix(c, c * .72, .4 * fk)   # 알갱이 무늬
    dirt = smooth(-.3, 1.7, t.g(.4)); c = mix(c, c * rgb((176, 160, 132)), .6 * dirt); c = mix(c, c * .55, .35 * smooth(1.1, 2.2, t.g(.13)))
    sc = smooth(2.3, 3.0, np.maximum(t.g(.5, .025, 2), t.g(.03, .35, 2))); c = mix(c, c * 1.4, .4 * sc)
    c = flat(np.clip(c, 0, 1), .05)
    dd = np.minimum(np.hypot(np.minimum(fx, 2 - fx), np.minimum(fy, 2 - fy)), 9); br = smooth(.34, .30, dd + .07 * t.g(.12) + .3 * (t.g(1.6) < .9))   # 깨진 모서리
    s = np.maximum(smooth(.035, .012, d), 0); c = mix(c, col0((44, 40, 33)), .8 * s); c = mix(c, col0((84, 76, 62)) * (1 + .1 * t.g(.05, o=2))[..., None], br)
    h = .5 - .12 * s - .10 * br + .02 * smooth(.25, 0, d)
    put("lino", "Color", c); nrm("lino", h, 3.0); put("lino", "Roughness", .48 + .25 * dirt + .3 * br + .2 * s - .05 * sc)


# ---------------- 쇠 ----------------
def deck():
    """통로 바닥 8 × 8: 마름모 무늬 철판 (돋음 0.25 간격, 엇갈린 방향), 4 간격 판 이음. 돋은 데는 닳아 밝고 사이에 녹·때."""
    t = Tile(8, 8, 530); P = .25; i, j = np.floor(t.x / P).astype(int), np.floor(t.y / P).astype(int); fx, fy = t.x % P - P / 2, t.y % P - P / 2
    s = np.where((i + j) % 2 == 0, 1, -1); a, b = (fx + s * fy) * .7071, (fx - s * fy) * .7071
    lz = smooth(1.05, .65, (a / .125) ** 2 + (b / .036) ** 2)
    R = rust(t, .6); st = col0((98, 99, 98)) * (1 + .04 * t.g(.25) + .03 * t.grain())[..., None]
    q = .7 * t.g(.5) + .6 * t.g(.12, o=3); m = smooth(-.5, .9, q - .9 * lz); c = mix(st, R, .78 * m)
    c = mix(c, col0((50, 44, 37)), .45 * smooth(.1, 1.5, t.g(.22)) * (1 - lz)); c = mix(c, col0((142, 140, 134)), .55 * lz * smooth(-.9, .9, t.g(.45)))
    c = flat(c, .05); d = np.minimum(np.minimum(t.x % 4, 4 - t.x % 4), np.minimum(t.y % 4, 4 - t.y % 4)); sm = smooth(.035, .015, d)
    c = mix(c, col0((34, 29, 25)), .85 * sm); h = .4 + .22 * lz - .2 * sm - .03 * m * t.g(.06, o=2) * .5
    put("deck", "Color", c); nrm("deck", h, 4.0); put("deck", "Roughness", .52 + .34 * m - .12 * lz); put("deck", "Metalness", .55 * (1 - m) * (1 - sm))


def steel():
    """철골 6 × 6: 붉은 녹막이 칠이 삭아 얼룩덜룩, 녹 번짐."""
    t = Tile(6, 6, 534); pc = col0((104, 78, 66)) * (1 + .05 * t.g(.3) + .03 * t.grain())[..., None]
    pc = mix(pc, col0((122, 108, 96)), .35 * smooth(0, 1.8, t.g(.15, .6)))
    q = .75 * t.g(.45) + .6 * t.g(.10, o=3); m = smooth(.55, .85, q); ring = smooth(.1, .6, q) * (1 - m)
    c = mix(pc, pc * .74, .6 * ring); c = mix(c, rust(t, .6), m); c = mix(c, c * .6, .4 * smooth(.6, 2, t.g(.12, .9))); c = mix(c, col0((128, 116, 98)), .22 * smooth(0, 2, t.g(.2)))
    c = flat(np.clip(c, 0, 1), .045); h = .5 - .07 * m * (1 + .5 * t.g(.06, o=2)) + .04 * ring
    put("steel", "Color", c); nrm("steel", h, 3.0); put("steel", "Roughness", .68 + .22 * m)


def metal():
    """아연 도금 쇠·알루미늄 6 × 6: 칙칙한 회색, 흰 녹 얼룩, 작은 녹 점과 짧은 녹물."""
    t = Tile(6, 6, 538); c = col0((128, 130, 128)) * (1 + .035 * t.g(.18, o=2) + .04 * t.g(.5) + .025 * t.grain())[..., None]
    w = smooth(.5, 1.8, t.g(.22)); c = mix(c, col0((166, 166, 158)), .45 * w); c = mix(c, c * rgb((168, 156, 134)), .6 * smooth(-.1, 1.7, t.g(.3, .7)))
    q = .6 * t.g(.28) + .7 * t.g(.08, o=3); m = smooth(1.65, 1.9, q); dr = drip(m, np.exp(-1 / (t.pv * (.12 + .7 * smooth(-1, 2, t.g(.1, 20, 2)))))) * (1 - m)
    c = mix(c, col0((132, 90, 60)), .6 * dr); c = mix(c, rust(t), m); c = mix(c, col0((74, 72, 66)), .4 * smooth(1.9, 2.8, t.g(.3, .03, 2)))
    c = flat(np.clip(c, 0, 1), .045); h = .5 - .06 * m + .012 * t.g(.1, o=2)
    put("metal", "Color", c); nrm("metal", h, 2.5); put("metal", "Roughness", .5 + .16 * w + .35 * m + .15 * dr); put("metal", "Metalness", .45 * (1 - m) * (1 - .6 * dr))


_CH = {}


def chipmap(big=False):
    """칠한 쇠 공용 까짐 (씨앗 고정 → 색만 달라도 노멀·거칠기가 맞음). big = 넓은 판 (문·트레일러): 까짐이 몰려 있고 녹물 줄이 길게."""
    if big not in _CH:
        T = 7 if big else 4; t = Tile(T, T, 545 if big else 541)
        if big:
            q = .9 * t.g(.09, .14, 4) + .55 * t.g(.5, .8, 2) + .25 * t.g(.03, o=2); q /= q.std(); a, b, L, scr = 1.80, 1.98, .9, t.g(.5, .022, 2)
        else:
            q = .30 * t.g(.26) + .88 * t.g(.10, o=4); a, b, L, scr = 1.30, 1.50, .5, t.g(.22, .014, 2)
        chip = np.maximum(smooth(a, a + .08, q), .8 * smooth(2.6, 2.9, scr)); ru = smooth(b, b + .2, q)
        dr = drip(ru, np.exp(-1 / (t.pv * (.08 + L * smooth(-1, 2, t.g(.06, 20, 2)))))) * (1 - chip)
        fade, dirt = (smooth(-1.4, 2.2, t.g(.8, 1.0)), .20 * smooth(.2, 2.4, t.g(.28, 3.2, 3)) + .40 * smooth(0, 2.2, t.g(.35)) + .25 * smooth(.4, 2, t.g(.05, o=3))) if big else (smooth(-1, 1.8, t.g(.3)), smooth(-.1, 1.8, t.g(.16)))
        _CH[big] = dict(t=t, chip=chip, ru=ru, dr=dr, R=rust(t), fade=fade, dirt=dirt, spk=smooth(1.6, 2.6, t.g(.04, o=2)), gr=t.grain(), pr=1 + .08 * t.g(.05, o=2))
    return _CH[big]


def chip(name="chip", big=False):
    m = chipmap(big); nrm(name, .5 - .10 * m["chip"] - .05 * m["ru"] * m["pr"] + .006 * m["gr"], 3.0); put(name, "Roughness", .50 + .12 * m["fade"] + .12 * m["dirt"] + .22 * m["chip"] + .12 * m["ru"])


def chipb(): chip("chipb", True)


def painted(name, paint, fadeto, dirt=.55, big=False):
    m = chipmap(big); p = col0(paint) if isinstance(paint, tuple) else paint
    c = p * (1 + .025 * m["gr"])[..., None]; c = mix(c, col0(fadeto), .50 * m["fade"]); c = mix(c, c * rgb((170, 152, 122)), dirt * m["dirt"]); c = mix(c, c * .5, .22 * m["spk"])
    c = mix(c, col0((118, 70, 42)), .55 * m["dr"]); c = mix(c, col0((112, 106, 98)) * m["pr"][..., None], m["chip"]); c = mix(c, m["R"], m["ru"])
    c = flat(np.clip(c, 0, 1), .045, hue=0) if isinstance(paint, tuple) else c
    put(name, "Color", c)


def rack(): painted("rack", (52, 76, 108), (112, 122, 132))
def shelf(): painted("shelf", (150, 84, 50), (158, 124, 98))
def rail(): painted("rail", (166, 136, 60), (172, 158, 116))
def door(): painted("door", (146, 122, 74), (160, 148, 118), big=True)
def fork(): painted("fork", (178, 138, 46), (176, 156, 98))
def truck(): painted("truck", (116, 66, 56), (142, 106, 94), big=True)
def trucki(): painted("trucki", (158, 154, 142), (172, 166, 150), .75, True)
def drum(): painted("drum", (48, 88, 108), (104, 130, 138))


def hazard():
    t = Tile(4, 4, 1); s = ((t.x + t.y) % 1.0); w = .02
    k = smooth(.5 - w, .5 + w, s) * smooth(1, 1 - w, s)
    painted("hazard", mix(col0((172, 138, 52)), col0((38, 37, 35)), k), (132, 122, 92), .7)


# ---------------- 짐 ----------------
def wood():
    """팔레트·궤짝 나무 4 × 4: 잿빛으로 바랜 결 (가로), 옹이·갈라짐은 작게."""
    t = Tile(4, 4, 551); wv = t.g(.8, .5, 2); a = t.g(1.6, .05, 4); b = t.g(.7, .016, 2)
    c = col0((136, 112, 82)) * (1 + .085 * a + .05 * b + .02 * t.grain())[..., None]; c = mix(c, col0((132, 126, 114)), .5 * smooth(-1, 1.6, t.g(.9, .22)))
    cr = smooth(1.9, 2.3, t.g(.9, .022, 2) + .2 * wv); c = mix(c, col0((48, 38, 28)), .75 * cr); c = mix(c, c * .62, .5 * smooth(.6, 2.1, t.g(.28)))
    dots = smooth(2.3, 2.7, t.g(.09, .07, 2)); c = mix(c, col0((66, 46, 30)), .7 * dots)
    c = flat(np.clip(c, 0, 1), .05); h = .5 + .05 * a * .5 + .03 * b - .14 * cr
    put("wood", "Color", c); nrm("wood", h, 3.0); put("wood", "Roughness", .84 + .06 * cr)


def board():
    """합판 (OSB) 4 × 4: 나뭇조각이 아무 방향으로 겹친 무늬."""
    t = Tile(4, 4, 555); im = Image.new("RGB", (N, N), (142, 112, 74)); d = ImageDraw.Draw(im)
    for _ in range(15000):
        x, y, a = *t.rng.uniform(0, N, 2), t.rng.normal(0, .9); l, w = t.rng.uniform(11, 40), t.rng.uniform(4, 12); k = t.rng.uniform(.86, 1.10); hue = t.rng.uniform(-8, 8)
        ca, sa = np.cos(a), np.sin(a); pts = [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in ((-l, -w), (l * .9, -w * .7), (l, w * .8), (-l * .8, w))]
        f = tuple(int(min(255, max(0, q * k + o))) for q, o in zip((150, 118, 78), (hue, 0, -hue)))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -120 < x + ox < N + 120 and -120 < y + oy < N + 120:
                    d.polygon([(p + ox, q + oy) for p, q in pts], fill=f, outline=tuple(int(q * .86) for q in f))
    c = np.asarray(im, float) / 255; c = K.blur(c, .6) * (1 + .03 * t.grain())[..., None]; c = mix(c, col0((118, 108, 92)), .35 * smooth(-.6, 1.6, t.g(.4))); c = mix(c, c * .55, .45 * smooth(.9, 2.2, t.g(.2)))
    put("board", "Color", flat(np.clip(c, 0, 1), .05))


def box():
    """골판지 4 × 4: 골 자국 (세로 줄, 옅게), 눌린 자국·젖은 때·긁혀 드러난 속."""
    t = Tile(4, 4, 558); fl = np.sin(2 * np.pi * t.x / (4 / 50)); c = col0((150, 121, 86)) * (1 + .014 * fl + .03 * t.g(.1, o=3) + .022 * t.grain())[..., None]
    c = mix(c, c * rgb((190, 172, 144)), .28 * smooth(-.4, 1.6, t.g(.35))); wet = smooth(.9, 1.15, t.g(.5) + .25 * t.g(.1)); e = wet * (1 - smooth(1.15, 1.5, t.g(.5)))
    c = mix(c, c * .78, .28 * wet); sc = smooth(1.9, 2.4, np.maximum(t.g(.16, .02, 2), t.g(.03, .12, 2))); c = mix(c, col0((178, 150, 114)), .16 * sc); c = mix(c, col0((92, 78, 58)), .3 * smooth(1.7, 2.6, t.g(.08, o=3)))
    c = flat(np.clip(c, 0, 1), .05); dent = t.g(.45, .3, 3); h = .5 + .015 * fl + .036 * dent - .01 * sc
    put("box", "Color", c); nrm("box", h, 2.5); put("box", "Roughness", .86 + .05 * wet)


def wrap():
    """비닐 감은 짐 4 × 4: 가로로 감긴 띠, 당겨진 주름, 뿌연 먼지."""
    t = Tile(4, 4, 561); f = (t.y + .10 * t.g(1.6, .8, 2) * .6) % .8; lap = smooth(.05, .0, f) + .35 * smooth(.35, 0, f); r1, r2 = np.abs(t.g(1.1, .07, 3)), np.abs(t.g(.5, .05, 3)); cr = smooth(.28, 0, r1) + .6 * smooth(.2, 0, r2)
    c = col0((136, 142, 140)) * (1 + .02 * t.g(.3) + .02 * t.grain())[..., None]; c = mix(c, col0((204, 208, 204)), .50 * np.clip(cr * .6 + .35 * lap, 0, 1)); c = mix(c, col0((128, 118, 98)), .42 * smooth(-.5, 1.7, t.g(.3)))
    c = mix(c, col0((58, 54, 46)), .35 * smooth(1.6, 2.4, t.g(.14))); c = flat(np.clip(c, 0, 1), .05)
    put("wrap", "Color", c); nrm("wrap", .5 + .10 * cr + .06 * lap, 3.0); put("wrap", "Roughness", .34 + .3 * smooth(-.5, 1.7, t.g(.3)))


# ---------------- 간판·번호·칠 선 ----------------
def sign():
    Wp, Hp = 2550, 660; bg, fg = (44, 78, 104), (222, 218, 204); im = Image.new("RGB", (Wp, Hp), bg); d = ImageDraw.Draw(im); F = PK.font
    d.rectangle([0, Hp - 130, Wp, Hp], fill=(176, 92, 44)); d.rectangle([0, Hp - 148, Wp, Hp - 130], fill=fg)
    cx, cy, s = 270, 262, 165                                          # 상자 그림 (정육면체)
    P = lambda a, b: (cx + a * s, cy + b * s)
    d.polygon([P(0, -1), P(.87, -.5), P(0, 0), P(-.87, -.5)], fill=fg); d.polygon([P(-.87, -.42), P(-.05, .05), P(-.05, 1), P(-.87, .53)], fill=(176, 92, 44)); d.polygon([P(.87, -.42), P(.05, .05), P(.05, 1), P(.87, .53)], fill=(198, 190, 168))
    PK.ctext(d, 1500, 255, "NORTHGATE LOGISTICS", F("arialbd.ttf", 152), fg); PK.ctext(d, Wp / 2, Hp - 62, "DISTRIBUTION CENTER   WAREHOUSE 4", F("arialbd.ttf", 84), (236, 230, 214))
    scr = [(u, v) for u in (.015, .34, .66, .985) for v in (.05, .95)]
    c, h, ro, _ = PK.sign_wear(im, 571, N / 17, N / 4.4, scr); t = Tile(17, 4.4, 572)
    q = .7 * t.g(.5) + .6 * t.g(.12, o=3); edge = smooth(.5, 0, np.minimum(np.minimum(t.x, 17 - t.x), np.minimum(t.y, 4.4 - t.y))); m = smooth(1.55, 1.7, q + 1.1 * edge)   # 테두리부터 먹은 녹
    dr = drip(m, np.exp(-1 / (t.pv * (.15 + 1.1 * smooth(-1, 2, t.g(.1, 20, 2))))), wrap=False) * (1 - m)
    c = mix(c, c * rgb((206, 190, 160)), .6 * smooth(-.3, 1.6, t.g(.4, 1.6))); c = mix(c, col0((118, 72, 44)), .6 * dr); c = mix(c, rust(t), m)
    put("sign", "Color", c); nrm("sign", h - .08 * m, 3.0); put("sign", "Roughness", ro + .25 * m)


def num():
    w, hh = 680, 440; im = Image.new("RGB", (w * 4, hh), (200, 194, 174)); d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle([i * w + 22, 22, (i + 1) * w - 23, hh - 23], outline=(44, 42, 38), width=14); PK.ctext(d, (i + .5) * w, hh / 2, str(i + 1), PK.font("arialbd.ttf", 330), (44, 42, 38))
    c, _, _, _ = PK.sign_wear(im, 575, N / 6.8, N / 1.1, [((i + u) / 4, v) for i in range(4) for u in (.06, .94) for v in (.08, .92)]); t = Tile(6.8, 1.1, 576)
    m = smooth(1.5, 1.7, .6 * t.g(.25) + .7 * t.g(.06, o=3)); c = mix(c, c * rgb((190, 172, 138)), .6 * smooth(-.4, 1.5, t.g(.2, .5))); put("num", "Color", mix(c, rust(t), m))


def paint():
    """바닥 노란 선 (폭 .42 × 4): 알파로 닳아 끊김."""
    t = Tile(.42, 4, 578); x = t.x / .42; e = np.minimum(x, 1 - x) + .02 * t.g(.05, .12)
    w = .75 * t.g(.12, .30) + .6 * t.g(.03, o=3); a = smooth(.035, .075, e) * (1 - .97 * smooth(.35, .75, w)) * .93
    c = col0((184, 150, 58)) * (1 + .03 * t.grain())[..., None]; c = mix(c, col0((128, 112, 74)), .65 * smooth(-.6, 1.6, t.g(.15, .2)))
    put("paint", "Color", np.dstack([c, a]))


ALL = ["sheet", "sheetb", "sheetr", "roof", "roofb", "roofr", "sky", "glass", "conc", "floor", "core", "lino", "deck", "steel", "metal", "chip", "chipb", "rack", "shelf", "rail", "door", "fork",
       "truck", "trucki", "drum", "hazard", "wood", "board", "box", "wrap", "sign", "num", "paint"]


def _one(n):
    PK.setN(N); globals()[n](); return n


if __name__ == "__main__":
    from multiprocessing import Pool
    from progress import Progress
    names = sys.argv[1:] or ALL
    with Progress("창고 텍스처 만들기", total=len(names)) as p, Pool(min(6, len(names))) as pool:
        for n in pool.imap_unordered(_one, names):
            p.now(n); p.step(); print("저장", n, flush=True)
