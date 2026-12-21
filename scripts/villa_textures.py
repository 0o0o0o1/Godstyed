# 빌라 2동 + 놀이터 (Town2, 인수인계 ⑦-25) 새 텍스처 (명령줄 python: numpy + Pillow) → exports/textures/villa/<키>_<채널>.png
#   python scripts/villa_textures.py [이름...]      이름 없으면 전부 (프로세스 6개, 진행 막대)
#   검사: python scripts/tile_tools.py exports/textures/villa --skip playred,playblue,playyellow,door,rail,tank,sheet
#   어느 메시 재질이 어느 그림을 쓰는지 = scripts/villa_mats.py (창고·경찰서 것을 다시 쓰는 재질도 거기).
# 사용자 결정 (2026-12-21): 맵에 없는 것만 새로 — 붉은 벽돌·장판·놀이터 칠·물탱크·옹기·기와. 그 밖은 창고·경찰서 것.
#   천장·실내 미장은 맵 것이 사무실 텍스 천장·층 높이 띠 무늬라 집 안에 안 맞아 새로 (보고함). 옥상 녹색 방수 = 경찰서 roof 다시 씀.
# UV 크기 = scripts/villa_build.py UVSC (스터드/타일):
#   brick 8 × 8: 세로 v = 월드 높이/8 (가로만 평면마다 밀기). 벽돌 줄 36단 (0.222, 층 14 = 63단으로 딱 맞음) × 12장 (0.667), 반장 엇갈림.
#   plaster 10 · ceil 14 · floor 12 (장판 폭 6 이음) · sand 10 · soil 6 · cloth 4 · onggi 4 · giwa 8
#   칠한 쇠·놀이 기구 (door rail tank sheet playred playblue playyellow) = 색만, 노멀·거칠기는 창고 chip/chipb 그대로 (villa_mats.py)
# 큰 얼룩은 낡음 조각 (주차 빌딩 wearf·wearg·wearw) 몫 → 타일은 flat() 으로 고르게, 1 스터드보다 작은 때만 남김.
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import office_textures as K
import parking_textures as PK
import warehouse_textures as W
from office_textures import smooth, mix, rgb
from warehouse_textures import Tile, col0, flat, put, nrm, painted

W.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "textures", "villa")
N = W.N


def _put(n, ch, a): W.put(n, ch, a)


# ---------------- 벽돌 ----------------
def brick():
    """붉은 벽돌 8 × 8: 36단 × 12장 반장 엇갈림. 장마다 색 다름 (붉은 갈색 ↔ 짙게 탄 것 ↔ 주황), 귀 깨짐, 줄눈 회색 시멘트 (들어감), 잔 백화·때."""
    t = Tile(8, 8, 601); CH, BL = 8 / 36, 8 / 12
    r = np.floor(t.y / CH).astype(int); xs = t.x / BL + .5 * (r % 2); i = np.floor(xs).astype(int) % 12
    fx, fy = xs % 1, (t.y / CH) % 1
    wob = .02 * t.g(.3, o=2)
    dx = np.minimum(fx, 1 - fx) * BL; dy = np.minimum(fy, 1 - fy) * CH                       # 줄눈까지 거리 (스터드)
    mw = .016 + .006 * smooth(.5, 1.8, t.g(.2))                                             # 줄눈 반폭
    corner = np.hypot(np.maximum(mw + .03 - dx, 0), np.maximum(mw + .03 - dy, 0))
    chip = smooth(.022, .045, corner + .012 * t.g(.06, o=2)) * (t.g(.4) > -.3)                     # 귀 깨짐 (모서리에만, 군데군데)
    j = np.maximum(smooth(mw + .006, mw - .004, np.minimum(dx, dy) + wob * .2), chip * .9)
    k = i + 12 * (r % 36); rr = t.rng
    tone = rr.uniform(.85, 1.08, 432); burn = (rr.random(432) < .16) * rr.uniform(.35, .75, 432); org = (rr.random(432) < .14) * rr.uniform(.3, .7, 432)
    base = col0((132, 58, 42)) * tone[k][..., None]
    base = mix(base, col0((74, 36, 30)), burn[k]); base = mix(base, col0((160, 86, 56)), org[k])
    base *= (1 + .045 * t.grain() + .05 * t.g(.08, o=3))[..., None]
    sp = smooth(1.7, 2.4, t.g(.03, o=2)); base = mix(base, col0((58, 30, 24)), .5 * sp)                  # 굽힌 알갱이 점
    sh = np.clip(np.minimum(dx, dy) / .06, 0, 1)
    base = base * (.86 + .14 * sh)[..., None]                                               # 귀 쪽 살짝 어둡게 (닳음)
    mort = col0((128, 122, 112)) * (1 + .08 * t.g(.04, o=2) + .04 * t.grain())[..., None]
    mort = mix(mort, col0((86, 80, 72)), .45 * smooth(-.4, 1.6, t.g(.25)))
    c = mix(base, mort, j)
    eff = smooth(1.6, 2.6, t.g(.12, .5) + 1.2 * j) * (.4 + .6 * j); c = mix(c, col0((176, 168, 156)), .25 * eff)              # 줄눈에서 번진 잔 백화
    soot = smooth(-2, 2, t.g(.4)); c = mix(c, c * .86, .25 * soot)
    c = flat(np.clip(c, 0, 1), 1 / 8, hue=0)
    h = .55 + .03 * t.g(.05, o=2) - .32 * j - .10 * chip + .02 * t.grain() * .5
    _put("brick", "Color", c); nrm("brick", h, 4.0); _put("brick", "Roughness", .78 + .12 * j + .05 * t.g(.3) * .3)


# ---------------- 안쪽 ----------------
def plaster():
    """실내·계단실 미장 10 × 10: 수성 페인트 칠한 시멘트 미장 (미색), 흙손 자국, 잘게 벗겨져 회색 드러남, 누런 손때·곰팡이 점."""
    t = Tile(10, 10, 611)
    c = col0((196, 190, 174)) * (1 + .02 * t.grain() + .03 * t.g(.15, o=3) + .025 * t.g(1.2, .5))[..., None]
    tr = t.g(.9, .25, 3); c = mix(c, c * 1.04, .5 * smooth(.3, 1.6, tr)); c = mix(c, c * .95, .4 * smooth(.3, 1.6, -tr))
    c = mix(c, c * rgb((214, 196, 156)), .18 * smooth(-2.2, 2.2, t.g(.5)))
    q = .7 * t.g(.3) + .6 * t.g(.07, o=3); pe = smooth(1.78, 1.88, q); lip = smooth(1.5, 1.78, q) * (1 - pe)
    gray = col0((132, 128, 120)) * (1 + .1 * t.g(.04, o=2))[..., None]
    c = mix(c, c * 1.06, .5 * lip); c = mix(c, gray, pe)
    mold = smooth(2.0, 2.6, t.g(.05, o=2) + .5 * t.g(.6)); c = mix(c, col0((60, 62, 52)), .45 * mold)
    c = flat(np.clip(c, 0, 1), 1 / 10)
    h = .5 + .012 * tr + .015 * t.g(.05, o=2) - .06 * pe + .02 * lip
    _put("plaster", "Color", c); nrm("plaster", h, 3.0); _put("plaster", "Roughness", .82 + .08 * pe)


def ceil():
    """천장 도배지 14 × 14: 미색 엠보 벽지, 폭 2.8 띠 (이음 살짝 벌어짐), 누렇게 바램, 잔 곰팡이 점."""
    t = Tile(14, 14, 621); S = 14 / 5
    em = smooth(-.2, 1.0, t.g(.05, o=2)) * .6 + .4 * smooth(.2, 1.2, t.g(.12, o=2))
    c = col0((206, 200, 184)) * (1 + .03 * em + .015 * t.grain())[..., None]
    st = np.floor(t.x / S).astype(int) % 5; c *= t.rng.uniform(.975, 1.02, 5)[st][..., None]
    c = mix(c, c * rgb((222, 204, 160)), .2 * smooth(-2.2, 2.2, t.g(.6)))
    d = np.minimum(t.x % S, S - t.x % S); sm = smooth(.03, .008, d + .004 * t.g(.3)); lift = smooth(.25, 0, d) * smooth(.6, 1.6, t.g(.8, 2.0))
    c = mix(c, col0((110, 100, 82)), .55 * sm); c = mix(c, c * .9, .25 * lift)
    mold = smooth(2.1, 2.7, t.g(.04, o=2) + .6 * t.g(.7)); c = mix(c, col0((70, 66, 54)), .4 * mold)
    c = flat(np.clip(c, 0, 1), 1 / 14)
    h = .5 + .025 * em - .08 * sm + .03 * lift
    _put("ceil", "Color", c); nrm("ceil", h, 3.0); _put("ceil", "Roughness", .74 + .1 * sm)


def floor():
    """옛 장판 12 × 12: 누런 콩댐 무늬 비닐 장판 (폭 6 이음, 이음이 들뜸), 잔 사각 무늬, 바램·긁힘·담뱃불 자국 작게."""
    t = Tile(12, 12, 631)
    gx, gy = (t.x / .5) % 1, (t.y / .5) % 1                                                 # 0.5 스터드 한지 무늬 칸
    cell = np.floor(t.x / .5).astype(int) % 24 + 24 * (np.floor(t.y / .5).astype(int) % 24)
    c = col0((176, 128, 62)) * t.rng.uniform(.93, 1.07, 576)[cell][..., None]
    fib = t.g(.03, .12, 2); c *= (1 + .05 * fib + .03 * t.grain())[..., None]
    gl = smooth(.04, .01, np.minimum(np.minimum(gx, 1 - gx), np.minimum(gy, 1 - gy))); c = mix(c, c * .82, .35 * gl)
    c = mix(c, col0((196, 168, 112)), .15 * smooth(-2.2, 2.2, t.g(.7)))                        # 바램
    c = mix(c, c * rgb((150, 130, 100)), .25 * smooth(-1.5, 2.5, t.g(.08, o=3)))                     # 때
    sc = smooth(2.3, 3.0, np.maximum(t.g(.5, .02, 2), t.g(.02, .4, 2))); c = mix(c, c * 1.25, .45 * sc)
    burn = smooth(2.5, 2.9, t.g(.06, o=2)); c = mix(c, col0((50, 32, 20)), .8 * burn)
    c = flat(np.clip(c, 0, 1), 1 / 12)
    d = np.minimum(t.x % 6, 6 - t.x % 6); sm = smooth(.02, .006, d); lift = smooth(.3, 0, d) * smooth(.4, 1.4, t.g(.9, 2.5))
    c = mix(c, col0((60, 44, 28)), .75 * sm); c = mix(c, c * 1.08, .3 * lift)
    h = .5 + .01 * fib - .03 * gl - .12 * sm + .06 * lift - .03 * burn
    _put("floor", "Color", c); nrm("floor", h, 3.0); _put("floor", "Roughness", .42 + .15 * smooth(-.5, 1.5, t.g(.3)) + .25 * sc + .2 * sm + .2 * burn)


# ---------------- 바깥 땅 ----------------
def sand():
    """놀이터 모래 10 × 10: 고운 누런 모래, 잔돌, 발에 패인 결, 젖어 짙은 데·낙엽 부스러기."""
    t = Tile(10, 10, 641)
    c = col0((170, 150, 114)) * (1 + .06 * t.grain() + .05 * t.g(.04, o=2))[..., None]
    pit = t.g(.18, o=3); c = mix(c, c * .88, .3 * smooth(-1.5, 2.2, -pit)); c = mix(c, c * 1.04, .2 * smooth(-1.5, 2.2, pit))
    c = mix(c, c * rgb((150, 134, 110)), .15 * smooth(-2.2, 2.2, t.g(.8)))
    st = np.clip(K.blur(K.spots(t.rng, 900, 1.0, 3.2), .5), 0, 1); c = mix(c, col0((118, 112, 102)) * (1 + .15 * t.g(.03, o=2))[..., None], .85 * st)
    lf = smooth(2.2, 2.6, t.g(.06, o=2)); c = mix(c, col0((88, 62, 38)), .7 * lf)
    c = flat(np.clip(c, 0, 1), 1 / 10)
    h = .5 + .06 * pit + .015 * t.grain() + .12 * st
    _put("sand", "Color", c); nrm("sand", h, 3.0); _put("sand", "Roughness", .92 - .1 * st)


def soil():
    """화단·잔해 흙 6 × 6: 짙은 흙, 자갈, 마른 풀 부스러기."""
    t = Tile(6, 6, 651)
    c = col0((74, 60, 46)) * (1 + .08 * t.grain() + .08 * t.g(.05, o=2))[..., None]
    c = mix(c, col0((104, 88, 66)), .2 * smooth(-2.2, 2.2, t.g(.2, o=3)))
    st = np.clip(K.blur(K.spots(t.rng, 500, 1.2, 4.5), .6), 0, 1); c = mix(c, col0((120, 114, 104)) * (1 + .15 * t.g(.03, o=2))[..., None], .8 * st)
    gr = smooth(2.0, 2.5, t.g(.4, .03, 2)); c = mix(c, col0((128, 112, 70)), .6 * gr)
    c = flat(np.clip(c, 0, 1), 1 / 6)
    h = .5 + .04 * t.g(.2, o=3) + .14 * st + .02 * gr
    _put("soil", "Color", c); nrm("soil", h, 3.0); _put("soil", "Roughness", .94 - .08 * st)


# ---------------- 살림 ----------------
def cloth():
    """이불·소파 천 4 × 4: 짠 결 (0.06), 바랜 무늬 없는 무명, 때·곰팡이 점."""
    t = Tile(4, 4, 661); P = 4 / 64
    wx, wy = np.sin(t.x / P * np.pi * 2), np.sin(t.y / P * np.pi * 2); weave = (wx * wy) * .5 + .5
    c = col0((146, 132, 112)) * (1 + .06 * weave + .04 * t.g(.5, .03, 2) + .03 * t.grain())[..., None]
    c = mix(c, c * rgb((150, 136, 110)), .15 * smooth(-2.2, 2.2, t.g(.4)))
    c = mix(c, col0((62, 58, 48)), .4 * smooth(2.0, 2.6, t.g(.04, o=2)))
    c = flat(np.clip(c, 0, 1), 1 / 4)
    h = .5 + .06 * weave
    _put("cloth", "Color", c); nrm("cloth", h, 2.0); _put("cloth", "Roughness", .95 + 0 * h)


def onggi():
    """옹기 4 × 4: 짙은 고동 잿물 유약 (윤기), 흘러내린 유약 결, 먼지 앉은 데 거칠게."""
    t = Tile(4, 4, 671)
    run = t.g(.05, .5, 3)
    c = col0((70, 44, 30)) * (1 + .12 * run + .04 * t.grain())[..., None]
    c = mix(c, col0((40, 26, 20)), .5 * smooth(.2, 1.6, run)); c = mix(c, col0((104, 72, 46)), .35 * smooth(.6, 2.0, -run))
    dust = smooth(-.5, 2.6, t.g(.06, o=3)); c = mix(c, col0((136, 124, 104)), .14 * dust)
    c = flat(np.clip(c, 0, 1), 1 / 4)
    h = .5 + .03 * run + .01 * t.grain()
    _put("onggi", "Color", c); nrm("onggi", h, 2.5); _put("onggi", "Roughness", .28 + .55 * dust)


def giwa():
    """정자 기와 8 × 8: 짙은 회색 소성 흙, 바랜 데 밝게, 이끼·지의류 점, 빗물 줄 짧게. 골은 메시에 있음 → 안 그림."""
    t = Tile(8, 8, 681)
    c = col0((66, 68, 70)) * (1 + .06 * t.grain() + .07 * t.g(.06, o=3))[..., None]
    c = mix(c, col0((112, 112, 108)), .2 * smooth(-2.2, 2.2, t.g(.5)))
    li = smooth(1.8, 2.3, t.g(.07, o=3) + .4 * t.g(.6)); c = mix(c, col0((150, 150, 120)), .6 * li)
    ms = smooth(1.9, 2.5, t.g(.12, o=3) - .3 * t.g(.6)); c = mix(c, col0((58, 70, 40)), .65 * ms)
    c = flat(np.clip(c, 0, 1), 1 / 8)
    h = .5 + .02 * t.g(.05, o=2) + .04 * ms + .02 * li
    _put("giwa", "Color", c); nrm("giwa", h, 3.0); _put("giwa", "Roughness", .86 + .06 * ms)


# ---------------- 칠한 쇠·놀이 기구 (색만, 노멀·거칠기 = 창고 chip/chipb) ----------------
def door(): painted("door", (92, 70, 54), (120, 104, 92), big=True)            # 현관 철문 고동색
def rail(): painted("rail", (54, 74, 62), (96, 108, 100))                      # 베란다·계단 난간 짙은 초록
def tank(): painted("tank", (92, 138, 160), (150, 166, 170), .7, True)         # 옥상 물탱크 하늘색 (FRP 칠 바램)
def sheet(): painted("sheet", (98, 112, 122), (136, 142, 144), .7, True)       # 함석·슬레이트 덮개
def playred(): painted("playred", (176, 52, 42), (178, 120, 104))
def playblue(): painted("playblue", (46, 92, 152), (110, 134, 158))
def playyellow(): painted("playyellow", (210, 168, 44), (196, 178, 120))


ALL = ["brick", "plaster", "ceil", "floor", "sand", "soil", "cloth", "onggi", "giwa", "door", "rail", "tank", "sheet", "playred", "playblue", "playyellow"]


def _one(n):
    PK.setN(N); globals()[n](); return n


if __name__ == "__main__":
    from multiprocessing import Pool
    from progress import Progress
    names = sys.argv[1:] or ALL
    with Progress("빌라 텍스처 만들기", total=len(names)) as p, Pool(min(6, len(names))) as pool:
        for n in pool.imap_unordered(_one, names):
            p.now(n); p.step(); print("저장", n, flush=True)
