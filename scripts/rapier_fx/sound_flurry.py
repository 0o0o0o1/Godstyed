# 서리날개 레이피어 2번 스킬(빠르게 3번 + 강하게 1번 찌르기) 소리 만들기. 도구는 1번 스킬의 sound_make.py 를 그대로 빌려 씀 (그 파일은 안 고침)
#   python scripts/rapier_fx/sound_flurry.py          → exports/rapier_sound/thrust_*·rise·break_*.wav + 재 본 값 표
#   python scripts/rapier_fx/sound_flurry.py check    → 1번의 폭발 소리와 겹쳤을 때 (게임과 같은 크기·빠르기): 꼭대기가 넘치는지, 깨지는 소리가 묻히는지
#   python scripts/rapier_fx/sound_flurry.py see      → exports/rapier_sound/see_flurry.png (소리를 그림으로: 가로 = 시간, 세로 = 높이)
# 씨앗이 고정이라 다시 돌려도 똑같음. 후보 설명·고른 결과 = docs/handoff/레이피어_소리.md
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound_make as M
from sound_make import SR, D7, PLATE, GLASS, OUT, zeros, tt, put, band, high, modes, tick, shard, shards, crackle, air, swarm, room, bell

QUICK, HEAVY = (8 / 60, 14 / 60, 20 / 60), 35 / 60  # Skills_OneHandedSkills.lua 의 quickAt·heavyAt 와 같아야 함
PRE = .03         # 찌르는 소리는 파일의 이 자리에서 얼음이 돋음 (그 앞은 칼이 뻗는 바람). 게임에서는 이만큼 먼저 틂
RISE = .235       # 차오르는 소리 길이. 끝나는 때 = 깨지는 때

M.S.clear()
sound = M.sound
M.TARGET.update({"t1": -22.5, "t2": -20.8, "t3": -18.8, "rise": -22, "break": -15.5, "bgrand": -14})  # 찌를 때마다 커짐


def swish(r, power, top=5200, tail=.02, d=.2):
    """가는 칼이 뻗는 바람: PRE 까지 확 차오르고 바로 꺼짐"""
    return power * air(r, d, lambda t: top * 2 ** (-1.2 + 1.2 * np.minimum(t / PRE, 1) - .8 * np.maximum(t - PRE, 0) / .06),
                       lambda t: np.minimum(t / PRE, 1) ** 2.4 * np.exp(-np.maximum(t - PRE, 0) / tail), .42)


def sprout(r, d, n, f0, f1, k0=.012, k1=.05):
    """얼음이 돋으며 자라는 소리: 작은 결정이 다다닥, 갈수록 높게. 마지막 하나가 제일 또렷"""
    b = zeros(d + .35)
    ats = np.sort(r.uniform(0, 1, n) ** 1.25) * d; ats[0] = 0; ats[-1] = d
    for i, at in enumerate(ats):
        f = f0 * (f1 / f0) ** (at / d) * r.uniform(.86, 1.16)
        g = .35 + .35 * at / d + (.55 if i in (0, n - 1) else 0)
        put(b, shard(r, f, r.uniform(k0, k1) * (1.8 if i == n - 1 else 1)), at, g * r.uniform(.6, 1))
    return b


def clink(r, f, k, g=1.0):
    """잔 속 얼음끼리 부딪는 소리"""
    b = modes(r, f, *PLATE, [k, k * .7, k * .5, k * .35, k * .22], k * 1.2, spread=.012, twin=.004, attack=.0003)
    put(b, tick(r, .005, 3500), 0, .5)
    return g * b


def falling(r, d, n, t0, spread, lo=2600, hi=8000):
    """날아간 조각이 바닥에 떨어져 통통 튀는 소리"""
    b = zeros(d + .3)
    for _ in range(n):
        at, gap, f, g = t0 + r.exponential(spread), r.uniform(.05, .13), lo * (hi / lo) ** r.uniform(0, 1), min(r.lognormal(-1.2, .6), .7)
        for j in range(r.integers(2, 6)):
            if at > d: break
            put(b, shard(r, f * r.uniform(.98, 1.02), r.uniform(.03, .1)), at, g * np.exp(-(at - t0) / (.55 * d)))
            at += gap; gap *= .62; g *= .6
    return b


def pieces(r, n, t0, t1, lo, hi, k0=.1, k1=.24):
    """굵은 조각 몇 개: 폭발 바람 속에서도 한 개씩 또렷하게 들리는 '챙·짤랑'. 뒤로 갈수록 드문드문, 저마다 한두 번 튐"""
    b = zeros(t1 + .7)
    for i in range(n):
        at = t0 + (t1 - t0) * ((i + r.uniform(.1, .9)) / n) ** 1.7; f = lo * (hi / lo) ** r.uniform(0, 1); gap = r.uniform(.055, .11); g = r.uniform(.6, 1) * (1 - .55 * i / n)
        for j in range(r.integers(1, 4)):
            k = r.uniform(k0, k1) * .8 ** j
            put(b, modes(r, f * r.uniform(.985, 1.015), [1, 1.52, 2.44, 3.17], [1, .45, .3, .15], [k, k * .6, k * .4, k * .3], k * 1.2, spread=.03, attack=.0003), at, g); put(b, tick(r, .003, 3000), at, .35 * g)
            at += gap; gap *= .6; g *= .5
    return b


def fracture(r, n, d, f0, k):
    """쩍: 두꺼운 얼음이 갈라지는 순간. 아주 짧은 금이 몇 번 겹침"""
    b = zeros(d + .5)
    for i, at in enumerate(np.concatenate([[0], np.sort(r.uniform(.001, d, n - 1))])):
        g = 1 if i == 0 else r.uniform(.35, .85)
        put(b, modes(r, f0 * r.uniform(.8, 1.35), *PLATE, [k, k * .75, k * .55, k * .4, k * .3], k * 1.2, spread=.06, attack=.0002), at, g)
        put(b, tick(r, .004, 1800, 13000), at, 1.3 * g)
    return b


def weight(r, f, k):
    """데이사이드의 무게: 200~500Hz. 더 낮으면 휴대폰에서 안 들리고 둔해짐"""
    t = tt(.4)
    b = modes(r, f, [1, 1.47, 2.09, 2.83], [1, .8, .55, .35], [k, k * .8, k * .6, k * .4], .4, spread=.02, attack=.0008)
    return b + 1.1 * np.sin(2 * np.pi * np.cumsum(f * .9 * (1 + 1.1 * np.exp(-t / .014))) / SR) * np.exp(-t / .05) * np.minimum(t / .001, 1)


# ------------------------------------------------------------------ 1. 빠른 찌르기 세 번
# 가: 얼음이 돋음 (다다닥 자라며 갈수록 길고 높게)
def thrust_a(r, k):
    d, n, f1, w = ((.045, 8, 3900, .75), (.065, 17, 5400, .85), (.115, 36, 7800, 1.0))[k]
    b = zeros(.75); put(b, swish(r, .55 * w), 0); put(b, tick(r, .006, 3000), PRE, .7)
    put(b, sprout(r, d, n, 2100 + 250 * k, f1), PRE, 1.0)
    if k == 2: put(b, clink(r, D7 * 1.5, .26, .35), PRE + d, 1)
    return room(r, b, .28, .13)
@sound("t1")
def thrust_a_1(r): return thrust_a(r, 0)
@sound("t2")
def thrust_a_2(r): return thrust_a(r, 1)
@sound("t3")
def thrust_a_3(r): return thrust_a(r, 2)

# 나: 얼음 챙 (잔 속 얼음처럼 맑게 부딪힘. 한 번, 두 번, 세 번 겹치며 높아짐)
def thrust_b(r, k):
    b = zeros(.8); put(b, swish(r, .45), 0)
    for i, (f, at, g) in enumerate((((D7 * .75, 0, 1),), ((D7, 0, 1), (D7 * 1.5, .016, .6)), ((D7 * 1.125, 0, 1), (D7 * 1.5, .014, .85), (D7 * 2.25, .034, .6)))[k]):
        put(b, clink(r, f, (.13, .17, .34)[k]), PRE + at, g)
    if k: put(b, sprout(r, .05 + .04 * k, 6 * k, 3600, 7800, .008, .03), PRE + .02, .4)
    return room(r, b, .32, .15)
@sound("t1")
def thrust_b_1(r): return thrust_b(r, 0)
@sound("t2")
def thrust_b_2(r): return thrust_b(r, 1)
@sound("t3")
def thrust_b_3(r): return thrust_b(r, 2)

# 다: 칼바람 (쉭 쉭 쉬익. 얼음은 끝에 살얼음 어는 소리만)
def thrust_c(r, k):
    b = zeros(.6); put(b, swish(r, 1.5, (4300, 5200, 6300)[k], (.022, .027, .05)[k], .32), 0)
    put(b, band(r.normal(size=int(.02 * SR)), 5000, 15000) * np.exp(-tt(.02) / .003), PRE, .5)
    c = crackle(r, (.05, .08, .17)[k], lambda q: (90, 120, 150)[k] * (1 - .6 * q), 3600, 11000); put(b, c, PRE, (.35, .45, .6)[k])
    return room(r, b, .25, .1)
@sound("t1")
def thrust_c_1(r): return thrust_c(r, 0)
@sound("t2")
def thrust_c_2(r): return thrust_c(r, 1)
@sound("t3")
def thrust_c_3(r): return thrust_c(r, 2)


# ------------------------------------------------------------------ 2. 깨지기 직전 (넣기·빼기): 빛이 차오르며 얼음이 팽팽해지다 뚝 끊김
@sound("rise")
def rise(r):
    t = tt(RISE); q = t / RISE; b = np.zeros_like(t)
    for f, a in ((D7 * .75, .6), (D7 * 1.125, 1), (D7 * 1.5, .8), (D7 * 2.24, .5)):
        for off in (-7, 0, 9):
            b += a * np.sin(2 * np.pi * np.cumsum(f * 2 ** (-5 / 12 * (1 - q) ** 1.5) + off) / SR + r.uniform(0, 6.28))
    b *= .07 * q ** 2.2 * (1 + .35 * np.sin(2 * np.pi * 15 * t))
    a = air(r, RISE, lambda t: 3200 * 2 ** (1.3 * t / RISE), lambda t: (t / RISE) ** 3, .45)[:len(t)]
    c = crackle(r, RISE, lambda q: 30 + 170 * q ** 1.5, 3400, 9500)[:len(t)] * (.2 + .8 * q)
    return (b + .9 * a + 1.0 * c) * np.clip((RISE - t) / .006, 0, 1)


# ------------------------------------------------------------------ 3. 마지막 찌르기: 깨짐 (big = 에픽·레전더리, grand = 데이사이드)
#   바로 뒤에 1번의 서리 돌풍(바람·날갯짓)이 이어지므로 여기는 '깨지는 울림'이 주인공. 바람은 거의 안 넣음. 헛찌르면 조각이 떨어지며 혼자 끝남
# 가: 유리 와장창
def break_a(r, g):
    d = 1.5 if g else 1.15; b = zeros(d + .3)
    put(b, fracture(r, 6 if g else 4, .014, 2100, .07), 0, 1.25)
    put(b, shards(r, d * .7, 210 if g else 130, .075 if g else .06, 2300, 9000, .04, .22), .002, 1.0)
    put(b, pieces(r, 15 if g else 10, .045, .62 if g else .48, 1700, 5400), 0, 3.6)
    put(b, falling(r, d, 26 if g else 15, .22, .2, 2800, 8800), 0, 1.1)
    if g: put(b, weight(r, 270, .16), 0, 1.0); put(b, swarm(r, .8, 9, .08, .5), 0, .3)
    return room(r, b, .7 if g else .5, .15)
@sound("break")
def break_a_big(r): return break_a(r, False)
@sound("bgrand")
def break_a_grand(r): return break_a(r, True)

# 나: 두꺼운 얼음 쩍 (낮고 단단하게 갈라지고 굵은 덩어리가 굴러 떨어짐)
def break_b(r, g):
    d = 1.45 if g else 1.1; b = zeros(d + .3)
    put(b, fracture(r, 7 if g else 5, .03, 820, .1), 0, 1.7)
    put(b, weight(r, 300 if g else 390, .14 if g else .09), 0, 1.05 if g else .6)
    put(b, shards(r, d * .6, 120 if g else 75, .06, 1300, 6200, .03, .13), .004, .95)
    put(b, pieces(r, 13 if g else 8, .05, .6 if g else .46, 850, 3000, .07, .16), 0, 2.4)
    put(b, falling(r, d, 18 if g else 11, .2, .2, 1300, 4600), 0, 1.1)
    if g: put(b, swarm(r, .8, 9, .08, .5), 0, .3)
    put(b, crackle(r, .3, lambda q: 160 * (1 - q), 2600, 9000), .01, .8)
    return room(r, b, .6 if g else .45, .14)
@sound("break")
def break_b_big(r): return break_b(r, False)
@sound("bgrand")
def break_b_grand(r): return break_b(r, True)

# 다: 얼음 종이 깨짐 (맑은 화음이 울리며 산산조각)
def break_c(r, g):
    d = 1.8 if g else 1.35; k = .95 if g else .65; b = zeros(d + .3)
    put(b, fracture(r, 4, .01, 2400, .05), 0, 1.0)
    for f, at, a in ((D7 / 2, 0, 1), (D7 * .75, .003, .9), (D7 * 1.125, .007, .8), (D7 * 1.5, .012, .7), (D7 * 2.25, .02, .4)) + (((D7 / 4, 0, .8),) if g else ()):
        put(b, modes(r, f, *PLATE, [k, k * .6, k * .4, k * .28, k * .18], k * 1.1, .008, .003), at, .75 * a)
    put(b, shards(r, d * .6, 95 if g else 60, .08, 3000, 9200, .04, .18), .004, .85)
    put(b, pieces(r, 9 if g else 6, .06, .6 if g else .45, 2300, 5600, .14, .3), 0, 1.5)
    put(b, falling(r, d, 18 if g else 11, .25, .24, 3400, 9000), 0, .8)
    if g: put(b, weight(r, D7 / 8, .16), 0, .7); put(b, swarm(r, .8, 9, .08, .5), 0, .25)
    return room(r, b, .9 if g else .65, .18)
@sound("break")
def break_c_big(r): return break_c(r, False)
@sound("bgrand")
def break_c_grand(r): return break_c(r, True)


# ------------------------------------------------------------------ 게임과 같게 섞기 (들어 보는 화면 sound_page2/index.html 의 GAME 과 같은 값)
#   크기·빠르기: 폭발은 Vfx_FrostBurst.lua 의 SOUNDS·AGAIN 그대로 (안 바꿈). 찌르기·깨짐은 고른 뒤 Vfx_FrostFlurry.lua 에 넣을 값
GAME = {
    "Epic": dict(thrust=(.85, 1.05), brk=("big", .8, 1.05), burst=(.9, 1.08), wave=None),
    "Legendary": dict(thrust=(.9, 1.0), brk=("big", .85, .97), burst=(.95, 1.03), wave=(.34, .85, 1.04)),
    "Deicide": dict(thrust=(.95, .96), brk=("grand", .8, 1), burst=(1, .98), wave=(.44, .9, .96)),
}


def load(name, speed=1.0):
    with wave.open(os.path.join(OUT, name + ".wav")) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    n = int(len(x) / speed); return np.interp(np.arange(n) * speed, np.arange(len(x)), x)


def mix(grade, th, br, rises=True, burst_at=None):
    """(찌르기+차오름, 깨짐, 폭발) 을 따로 돌려줌. burst_at = 깨진 뒤 폭발이 들리는 때 (None = 헛찌름)"""
    g = GAME[grade]; n = 3.4; a, b, c = zeros(n), zeros(n), zeros(n); v, s = g["thrust"]
    for i, at in enumerate(QUICK): put(a, load("thrust_%s_%d" % (th, i + 1), s), at - PRE / s, v)
    if rises: put(a, load("rise"), HEAVY - RISE, v)
    k, v, s = g["brk"]; put(b, load("break_%s_%s" % (br, k), s), HEAVY, v)
    if burst_at is not None:
        v, s = g["burst"]; put(c, load("burst_b_grand", s), HEAVY + burst_at, v)
        if g["wave"]: at, v, s = g["wave"]; put(c, load("burst_b_wave", s), HEAVY + burst_at + at, v)
    return a, b, c


def bands(x, t0, t1, step=.02):
    """사람 귀와 비슷하게 나눈 높이 칸(1/3 옥타브) × 0.02초마다의 세기 (dB)"""
    out = []
    for f in np.geomspace(250, 12000, 17):
        y = M.sosfiltfilt(M.butter(2, [f / 1.122, min(f * 1.122, 21000)], "band", fs=SR, output="sos"), x) ** 2
        out.append([10 * np.log10(y[int(t * SR):int((t + step) * SR)].mean() + 1e-10) for t in np.arange(t0, t1, step)])
    return np.array(out)


def measure(job):
    grade, br = job; pk = []
    for off in (-.02, 0, .02, .035, .05, .07, .1): a, b, c = mix(grade, "a", br, True, off); pk.append(20 * np.log10(np.abs(a + b + c).max()))
    a, b, c = mix(grade, "a", br, True, .035); B, C = bands(b, HEAVY, HEAVY + .6), bands(c, HEAVY, HEAVY + .6)
    loud_ = B > B.max() - 45; w = lambda i, j: 100 * ((B[:, i:j] > C[:, i:j] - 1) & loud_[:, i:j]).mean()
    back = 100 * ((C[:, 2:30] > B[:, 2:30] - 1) & (C[:, 2:30] > C.max() - 45)).mean()
    return "%-9s %s | %s | %3.0f%% %3.0f%% %3.0f%% | %3.0f%% | %.1f %.1f %.1f" % (grade, br, " ".join("%5.1f" % p for p in pk), w(0, 3), w(0, 10), w(10, 30), back, M.loud(b), M.loud(c), M.loud(a))


def check():
    from concurrent.futures import ProcessPoolExecutor
    print("등급 깨짐 | 폭발이 -0.02·0·0.02·0.035·0.05·0.07·0.1초 뒤일 때 꼭대기(dB, 0 을 넘으면 찌그러짐) | 깨짐이 폭발보다 또렷한 칸: 처음 0.06초·0.2초·0.2~0.6초 | 폭발이 또렷한 칸 | 들리는 크기 깨짐·폭발·찌르기")
    with ProcessPoolExecutor(6) as ex:
        for line in ex.map(measure, [(g, b) for g in GAME for b in "abc"]): print(line)


def see():
    from PIL import Image, ImageDraw
    from scipy.signal import stft
    def pic(x, w=520, h=150):
        f, _, Z = stft(x, SR, nperseg=512, noverlap=512 - 64, nfft=2048); S_ = 20 * np.log10(np.abs(Z) + 1e-6)
        ys = np.geomspace(150, 16000, h)[::-1]; xs = np.linspace(0, Z.shape[1] - 1, w).astype(int)
        v = np.clip((S_[np.searchsorted(f, ys)][:, xs] + 92) / 62, 0, 1); return np.uint8(np.dstack([255 * v ** 1.6, 255 * v ** .9 * .85, 255 * np.minimum(1, v * 1.3 + .05)]))
    cut = lambda x, a, b: x[int(a * SR):int(b * SR)]
    rows = [[("찌르기 %s (0~0.9초)" % n, pic(cut(mix("Deicide", k, "a", True)[0], 0, .9))) for n, k in zip("가나다", "abc")]]
    for g, t in (("Epic", "에픽"), ("Deicide", "데이사이드")): rows.append([("깨짐 %s %s 혼자 (1.2초)" % (n, t), pic(cut(mix(g, "a", k, True)[1], HEAVY - .05, HEAVY + 1.15))) for n, k in zip("가나다", "abc")])
    rows.append([("깨짐 %s + 폭발 데이사이드" % n, pic(cut(sum(mix("Deicide", "a", k, True, .035)), HEAVY - .05, HEAVY + 1.15))) for n, k in zip("가나다", "abc")])
    rows.append([("폭발만 데이사이드", pic(cut(mix("Deicide", "a", "a", True, .035)[2], HEAVY - .05, HEAVY + 1.15)))])
    im = Image.new("RGB", (3 * 530, len(rows) * 175), (30, 34, 42)); dr = ImageDraw.Draw(im)
    from PIL import ImageFont; font = ImageFont.truetype("malgun.ttf", 15)
    for j, row in enumerate(rows):
        for i, (t, p) in enumerate(row): im.paste(Image.fromarray(p), (i * 530, j * 175 + 22)); dr.text((i * 530 + 4, j * 175 + 1), t, fill=(255, 255, 255), font=font)
    p = os.path.join(OUT, "see_flurry.png"); im.save(p); print(p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if "check" in a: check()
    elif "see" in a: see()
    else:
        print("이름             길이   꼭대기 들리는크기 시작ms 꼭대기ms 가운데Hz 200Hz아래  0.04초마다 크기(dB)")
        for n in M.S:
            if not a or any(n.startswith(o) for o in a): print(M.make(n))
