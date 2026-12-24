# 서리날개 레이피어 1번 스킬 소리 만들기 (numpy 로 직접 만듦, 받아 온 소리 없음)
#   python scripts/rapier_fx/sound_make.py            → exports/rapier_sound/*.wav (모노 16비트 44.1kHz) + 재 본 값 표
# 씨앗(seed)이 고정이라 다시 돌려도 똑같은 파일이 나온다. 후보 설명·고른 결과 = docs/handoff/레이피어_소리.md
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "exports", "rapier_sound")
D7 = 2349.3  # 맞힐 때 제일 높은 음(한 대 남음). 터질 때 울림도 이 음에 맞춤
CAST, BEAT = 2.65, 0.62  # Vfx_FrostBurst_Swarm.lua 의 CAST_TIME, BEAT 와 같아야 함


def zeros(d): return np.zeros(int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR


def put(buf, s, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    n = min(len(s), len(buf) - i)
    buf[i:i + n] += g * s[:n]


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR * 0.49)], "band", fs=SR, output="sos"), x)


def high(x, f, order=2): return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def modes(rng, f0, ratios, amps, t60, d, spread=0.0, twin=0.0, attack=0.0006):
    """울림: 비율이 딱 떨어지지 않는 여러 음 (유리·얼음·쇠). twin = 살짝 어긋난 짝(Hz) → 반짝이며 흔들림"""
    t = tt(d); out = np.zeros_like(t)
    for r, a, k in zip(ratios, amps, t60):
        f = f0 * r * (1 + spread * rng.normal())
        if f > 19000: continue
        e = np.exp(-6.91 * t / k)
        out += a * e * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
        if twin: out += 0.6 * a * e * np.sin(2 * np.pi * (f + twin * rng.uniform(0.6, 1.5)) * t + rng.uniform(0, 6.28))
    return out * np.minimum(t / attack, 1)


GLASS = ([1, 2.32, 4.25, 6.63], [1, .55, .3, .16])       # 얇은 유리잔
PLATE = ([1, 1.52, 2.44, 3.17, 4.61], [1, .8, .6, .45, .3])  # 얼음 조각
STEEL = ([1, 2.756, 5.404, 8.933], [.8, 1, .6, .3])      # 가는 칼날


def tick(rng, d=0.012, lo=2500, hi=14000):
    """부딪는 순간의 아주 짧은 잡음"""
    t = tt(d * 4)
    return band(rng.normal(size=len(t)), lo, hi) * np.exp(-t / (d / 3))


def shard(rng, f0, k):
    return modes(rng, f0, PLATE[0], PLATE[1], [k, k * .8, k * .6, k * .45, k * .3], k * 1.1, spread=0.05, attack=0.0002)


def shards(rng, d, n, fall, lo=2600, hi=8200, k0=0.03, k1=0.16, start=0.0):
    """깨진 조각이 튀는 소리. 처음에 몰리고 뒤로 갈수록 드문드문, 작고 높게"""
    b = zeros(d + .3)
    for _ in range(n):
        at = start + rng.exponential(fall)
        if at > d: continue
        f = lo * (hi / lo) ** rng.uniform(0, 1)
        g = min(rng.lognormal(-1.2, .75), .8) * np.exp(-(at - start) / (fall * 1.7))
        put(b, shard(rng, f, rng.uniform(k0, k1)), at, g)
    return b


def crackle(rng, d, rate, lo=2800, hi=10500):
    """얼음이 자잘하게 금 가는 소리. rate(t 0~1) = 초당 개수. 몇 개씩 뭉쳐서 남"""
    b = zeros(d + .1); t = 0.0
    while t < d:
        t += rng.exponential(1 / max(rate(t / d), .1))
        for j in range(1 + rng.poisson(1.6)):
            at = t + j * rng.exponential(.009)
            if at < d:
                k = rng.uniform(.004, .022)
                f = lo * (hi / lo) ** rng.uniform(0, 1)
                put(b, modes(rng, f, [1, 1.61, 2.37], [1, .6, .4], [k, k * .7, k * .5], k * 1.3, attack=.0001), at, min(rng.lognormal(-1.1, .8), .9))
    return b


def air(rng, d, center, gain, width=0.55):
    """찬 바람. center(t)=가운데 높이(Hz), gain(t)=크기 (둘 다 초 단위 배열을 받음)"""
    t = tt(d); c = np.log2(center(t)); out = np.zeros_like(t)
    for f in np.geomspace(500, 13000, 22):
        out += band(rng.normal(size=len(t)), f * .89, f * 1.12, 1) * np.exp(-((np.log2(f) - c) / width) ** 2)
    return out * gain(t)


def flutter(rng, beats, rate, bright=1.0, slow=0.0):
    """나비 한 마리 날갯짓: 얇은 종이 같은 펄럭임. 내려칠 때 세고 올릴 때 약함"""
    d = beats / rate * (1 + slow) + .15
    b = zeros(d); at = .004
    for i in range(beats):
        for up in (0, 1):
            L = .05 if not up else .036
            t = tt(L)
            c0 = (3000 if not up else 4300) * bright * rng.uniform(.88, 1.14)
            n = band(rng.normal(size=len(t)), c0 * .55, c0 * 1.7, 1) + .35 * band(rng.normal(size=len(t)), 650, 1500, 1)
            e = np.minimum(t / .009, 1) * np.exp(-np.maximum(t - .009, 0) / (.012 if not up else .008))
            put(b, n * e, at + up * .45 / rate, (1 if not up else .45) * rng.uniform(.8, 1.1))
        at += (1 + slow * i / beats) / rate * rng.uniform(.93, 1.07)
    return sosfilt(butter(2, 8200, "low", fs=SR, output="sos"), b)


def swarm(rng, d, n, t0, t1, rate=(9, 13), bright=1.0):
    """여러 마리가 저마다 다른 박자로 퍼져 나감"""
    b = zeros(d + .3)
    for _ in range(n):
        s = flutter(rng, rng.integers(4, 9), rng.uniform(*rate), bright * rng.uniform(.8, 1.35), .3)
        s = s * np.linspace(1, .25, len(s))
        put(b, s, rng.uniform(t0, t1), rng.uniform(.35, 1))
    t = tt(len(b) / SR + .01)[:len(b)]
    return b * np.exp(-np.maximum(t - t0, 0) / (.42 * d)) * np.clip((d + .25 - t) / (.45 * d), 0, 1)  # 멀어지며 서서히 사라짐


def room(rng, x, t60=.5, wet=.16, lo=900):
    t = tt(t60)
    ir = high(rng.normal(size=len(t)), lo) * np.exp(-6.91 * t / t60) * np.minimum(t / .004, 1)
    ir /= np.sqrt((ir ** 2).sum())
    w = fftconvolve(x, ir)
    y = np.zeros(len(w)); y[:len(x)] = x
    return y + wet * w


def bell(t, at, w): return np.exp(-((t - at) / w) ** 2)


# ------------------------------------------------------------------ 후보
S = {}
def sound(slot):
    def deco(f):
        S[f.__name__] = (slot, f); return f
    return deco


# 1. 켤 때 ─ 가: 나비 한 마리씩 (날갯짓 → 칼에 스밈) / 나: 서리 숨 / 다: 유리 떨림. 끝(2.65초)에 저마다 마무리 울림
@sound("cast")
def cast_a_fly(r):
    s = flutter(r, 13, 11.5, 1.05, .15); t = tt(len(s) / SR + 1)[:len(s)]
    return s * (.25 + .75 * np.minimum(t / .9, 1) ** 1.3) * np.clip((len(s) / SR - t) / .3, 0, 1)
@sound("cast_soft")
def cast_a_soak(r):
    return room(r, modes(r, D7 * 1.5, *GLASS, [.3, .2, .12, .07], .42, .004, 5) * .8 + np.pad(tick(r, .006), (0, int(.42 * SR)))[:int(.42 * SR)] * .25, .35, .2)
@sound("cast_ring")
def cast_a_ring(r):
    b = zeros(1.5)
    for f, at, g in ((D7 / 2, 0, .7), (D7 * .75, .018, .8), (D7, .04, 1), (D7 * 1.125, .07, .5)):
        put(b, modes(r, f, *GLASS, [1.1, .8, .45, .25], 1.4, .004, 3), at, g)
    return room(r, b + .5 * np.pad(crackle(r, .35, lambda q: 60 * (1 - q)), (0, len(b)))[:len(b)], .7, .2)

@sound("cast")
def cast_b_bed(r):
    k = lambda t: np.clip(t / CAST, 0, 1)
    a = air(r, CAST + .12, lambda t: 1500 * 2 ** (1.7 * k(t) ** 1.4), lambda t: (.12 + .88 * k(t) ** 2.2) * np.clip((CAST + .1 - t) / .1, 0, 1) * (1 + .22 * np.sin(2 * np.pi * (1.1 * t + .6 * t ** 2))), .5)
    c = crackle(r, CAST, lambda q: 5 + 48 * q ** 2.2)[:len(a)]
    c = np.pad(c, (0, len(a) - len(c))) * (.25 + .75 * np.linspace(0, 1, len(a)) ** 1.5)
    return room(r, a / np.abs(a).max() + 1.1 * c, .5, .15)
@sound("cast_ring")
def cast_b_ring(r):
    b = zeros(1.0)
    put(b, shards(r, .5, 26, .05, 3000, 9000), 0, .9); put(b, tick(r, .01), 0, .5)
    put(b, modes(r, D7 * .75, *PLATE, [.5, .4, .3, .2, .15], .8, .01, 6), .004, .8)
    put(b, air(r, .7, lambda t: 6000 * 2 ** (-1.5 * t), lambda t: np.minimum(t / .01, 1) * np.exp(-t / .14)), 0, .7)
    return room(r, b, .5, .18)

@sound("cast")
def cast_c_bed(r):
    d = CAST + .12; t = tt(d); q = np.clip(t / CAST, 0, 1); b = np.zeros_like(t)
    for f, a, at in ((D7 * .5, .55, 0), (D7 * .75, .8, .18), (D7, 1, .4), (D7 * 1.125, .5, .55), (D7 * 1.5 * 1.004, .45, .62), (D7 * 2.31, .3, .7)):
        for off in (-1.7, 0, 2.3):
            ph = 2 * np.pi * np.cumsum(f * 2 ** ((-1.6 + 1.6 * q ** .8) / 12) + off) / SR
            b += a * np.clip((q - at) / (1.02 - at), 0, 1) ** 1.15 * np.sin(ph + r.uniform(0, 6.28)) * (1 + .3 * np.sin(2 * np.pi * r.uniform(4, 7) * t + r.uniform(0, 6)))
    b += 1.2 * air(r, d, lambda t: 7000 + 0 * t, lambda t: (t / CAST) ** 3, .4)
    return room(r, b * np.clip((d - t) / .1, 0, 1), .6, .2)
@sound("cast_ring")
def cast_c_ring(r):
    b = modes(r, D7, *STEEL, [1.0, .8, .4, .2], 1.4, .002, 4, attack=.002) + .6 * modes(r, D7 * 1.5, *GLASS, [.9, .6, .3, .2], 1.4, .003, 3)
    put(b, tick(r, .008, 4000), 0, .5)
    return room(r, b, .7, .18)


# 2. 맞힐 때 ─ 짧은 소리 하나를 재생 빠르기로 높여 감 (마지막 = 원래 높이)
@sound("hit")
def hit_a(r):  # 유리 톡
    b = modes(r, D7, *GLASS, [.34, .24, .13, .07], .4, .004, 7); put(b, tick(r, .006), 0, .45)
    return room(r, b, .3, .13)
@sound("hit")
def hit_b(r):  # 얼음 금
    b = zeros(.32); put(b, tick(r, .009, 2000), 0, .9)
    put(b, shards(r, .16, 16, .022, 2300, 7400, .015, .07), 0, 1); put(b, modes(r, D7 * .75, *PLATE, [.09, .08, .06, .05, .04], .16, .01), 0, .9)
    c = crackle(r, .16, lambda q: 90 * (1 - q)); put(b, c * np.exp(-tt(len(c) / SR + .01)[:len(c)] / .05), .02, .45)
    return room(r, b, .25, .12)
@sound("hit")
def hit_c(r):  # 가는 칼 울림
    b = modes(r, D7 * .5, *STEEL, [.5, .42, .26, .12], .55, .002, 5, attack=.0009)
    put(b, tick(r, .014, 3500), 0, .55)
    return room(r, b, .3, .1)


# 3. 한 대 남음 ─ 가: 한 번만 '키잉' / 나: 유리 심장 (첫 울림 + 두근거릴 때마다 팅-팅) / 다: 얼음 떨림 (두근거릴 때마다 부풀었다 꺼짐)
@sound("armed")
def armed_a_once(r):
    d = 1.15; t = tt(d); b = np.zeros_like(t)
    for f, a, k in ((D7, .5, .8), (D7 * 1.5, 1, .7), (D7 * 2.0 * 1.006, .7, .5), (D7 * 3.01, .35, .3)):
        for off in (0, 4.1):
            b += a * np.sin(2 * np.pi * np.cumsum(f * (1 - .055 * np.exp(-t / .05)) + off) / SR + r.uniform(0, 6)) * np.minimum(t / .07, 1) ** 1.5 * np.exp(-6.91 * np.maximum(t - .07, 0) / k)
    a = air(r, .5, lambda t: 5000 * 2 ** (1.2 * np.minimum(t / .1, 1)), lambda t: np.minimum(t / .08, 1) ** 2 * np.exp(-np.maximum(t - .08, 0) / .06))
    put(b, a, 0, 1.0)
    return room(r, b, .6, .2)
@sound("beat")
def armed_b_beat(r):  # beatAt: 0.05초 쿵, 0.21초 (약하게) 쿵
    b = zeros(.6)
    put(b, modes(r, D7, *GLASS, [.3, .22, .12, .06], .4, .004, 6, attack=.002), .045, 1); put(b, tick(r, .005, 5000), .045, .25)
    put(b, modes(r, D7 * 1.5, *GLASS, [.26, .18, .1, .05], .36, .004, 6, attack=.002), .205, .55)
    return room(r, b, .35, .2)
@sound("beat")
def armed_c_beat(r):
    d = .72; t = tt(d); e = bell(t, .07, .05) + .55 * bell(t, .23, .07) + .18 * bell(t, .36, .13); b = np.zeros_like(t)
    for f, a in ((D7 * 1.5, .6), (D7 * 2.24, 1), (D7 * 3.17, .8), (D7 * 4.1, .5)):
        for off in (-9, 0, 11): b += a * np.sin(2 * np.pi * (f + off) * t + r.uniform(0, 6))
    b = b * e * .25 + air(r, d, lambda t: 6500 + 0 * t, lambda t: bell(t, .07, .05) + .5 * bell(t, .23, .07), .35) * .9
    c = crackle(r, .3, lambda q: 70 * (1 - q)); put(b, c, .03, .5)
    return room(r, b, .35, .15)


# 4. 터질 때 ─ 작은 것(small)·큰 것(grand)·나중에 겹치는 것(wave: 레전더리 0.34초, 데이사이드 0.44초)
def crack(r, body, bright=1.0):
    """터지는 바로 그 순간. 짧고 날카롭게, 낮은 소리는 조금만"""
    d = .3; t = tt(d); n = r.normal(size=len(t))
    b = band(n, 2200 * bright, 12000) * np.exp(-t / .011) * 1.0 + band(n, 700, 2600) * np.exp(-t / .02) * .7
    b += body * np.sin(2 * np.pi * np.cumsum(190 + 330 * np.exp(-t / .012)) / SR) * np.exp(-t / .045) * np.minimum(t / .001, 1)
    return b * np.minimum(t / .0004, 1)

def glass_break(r, big):
    d = 1.9 if big else 1.15; b = zeros(d)
    put(b, crack(r, .8 if big else .5), 0, 2.6 if big else 2.0)
    put(b, shards(r, d * .8, 190 if big else 100, .13 if big else .085, 2300, 8800, .03, .2), 0, 1.0)
    put(b, shards(r, d * .85, 46 if big else 20, .33 if big else .22, 4200, 9500, .05, .24, .1), 0, .8)
    put(b, swarm(r, d - .4, 22 if big else 9, .08, d * .5), 0, .42)
    return room(r, b, .8 if big else .55, .16)
@sound("burst")
def burst_a_small(r): return glass_break(r, False)
@sound("grand")
def burst_a_grand(r): return glass_break(r, True)
@sound("wave")
def burst_a_wave(r):
    b = zeros(1.1); put(b, crack(r, .15, 1.4), 0, .8); put(b, shards(r, .8, 80, .11, 3300, 9800, .03, .18), 0, 1); put(b, swarm(r, .8, 14, .02, .45, bright=1.2), 0, .5)
    return room(r, b, .6, .16)

def frost_gust(r, big):
    d = 2.0 if big else 1.25; b = zeros(d)
    put(b, crack(r, .7 if big else .45, .8), 0, 1.5 if big else 1.1)
    g = .26 if big else .16
    a = air(r, d * .75, lambda t: 5200 * 2 ** (-2.1 * np.minimum(t / (g * 2.6), 1)), lambda t: np.minimum(t / .012, 1) * np.exp(-t / g), .7); put(b, a, 0, 1.5)
    put(b, swarm(r, d - .4, 40 if big else 17, .03, d * .55, (8.5, 13)), 0, .95)
    put(b, crackle(r, d * .8, lambda q: (130 if big else 90) * (1 - q) ** 2), 0, .8)
    return room(r, b, .6, .14)
@sound("burst")
def burst_b_small(r): return frost_gust(r, False)
@sound("grand")
def burst_b_grand(r): return frost_gust(r, True)
@sound("wave")
def burst_b_wave(r):
    b = zeros(1.2); put(b, air(r, .7, lambda t: 2500 * 2 ** (1.6 * np.minimum(t / .1, 1)), lambda t: np.minimum(t / .05, 1) ** 1.5 * np.exp(-np.maximum(t - .05, 0) / .13), .6), 0, 1.3)
    put(b, swarm(r, .9, 26, .0, .5, (9, 13.5), 1.15), 0, 1); put(b, crackle(r, .6, lambda q: 90 * (1 - q)), .02, .6)
    return room(r, b, .5, .14)

def ice_bell(r, big):
    d = 2.2 if big else 1.4; b = zeros(d); k = 1.5 if big else .95
    put(b, crack(r, .7 if big else .45), 0, 1.7 if big else 1.2)
    for f, at, g in ((D7 / 2, 0, 1), (D7 * .75, .012, .85), (D7 * 1.125, .03, .7), (D7 * 1.5, .055, .55)) + (((D7 / 4, 0, .5), (D7 * 2.25, .09, .3)) if big else ()):
        put(b, modes(r, f, PLATE[0], PLATE[1], [k, k * .62, k * .45, k * .3, k * .2], k * 1.1, .006, 3.5), at, .42 * g)
    put(b, shards(r, d * .7, 85 if big else 46, .1, 3200, 9200, .03, .15), 0, .75)
    put(b, swarm(r, d - .5, 16 if big else 7, .1, d * .45), 0, .32)
    return room(r, b, .9 if big else .6, .2)
@sound("burst")
def burst_c_small(r): return ice_bell(r, False)
@sound("grand")
def burst_c_grand(r): return ice_bell(r, True)
@sound("wave")
def burst_c_wave(r):
    b = zeros(1.4)
    for i, (f, g) in enumerate(((D7 * .75, .6), (D7, .8), (D7 * 1.125, .7), (D7 * 1.5, .7), (D7 * 2.0 * 1.004, .5))):
        put(b, modes(r, f, *GLASS, [.9, .55, .3, .18], 1.1, .004, 4), .028 * i, .5 * g)
    put(b, shards(r, .7, 40, .1, 4000, 9800, .03, .15), 0, .8); put(b, swarm(r, .8, 9, .03, .4, bright=1.2), 0, .35)
    return room(r, b, .8, .2)


# ------------------------------------------------------------------ 크기 맞추기·저장·재 보기
def aweight(x):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); f2 = f ** 2 + 1e-9
    A = 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.2589
    return np.fft.irfft(X * A, len(x))
def loud(x, win=.12):
    w = int(win * SR); y = np.pad(aweight(x), (0, w)) ** 2; c = np.cumsum(y)
    return 10 * np.log10(max((c[w:] - c[:-w]).max() / w, 1e-12))

# 자리마다 귀에 들리는 크기(0.12초 최대)를 똑같이 맞춤 → 큰 소리라서 고르게 되는 일이 없게
TARGET = {"cast": -25, "cast_soft": -27, "cast_ring": -21, "hit": -20, "armed": -20, "beat": -22, "burst": -15, "grand": -14, "wave": -17}

def limit(x, top):
    """제일 뾰족한 꼭대기만 눌러 담음 (0.7ms 앞을 보고)"""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, top / np.maximum(np.abs(x), 1e-9)); n = int(.0015 * SR) | 1
    return x * uniform_filter1d(minimum_filter1d(g, n), n)

def finish(x, slot):
    x = sosfiltfilt(butter(2, 110, "high", fs=SR, output="sos"), x)
    e = np.abs(x); last = np.nonzero(e > e.max() * 10 ** (-62 / 20))[0][-1]
    x = x[:min(last + int(.02 * SR), len(x))].copy()
    n = int(.03 * SR); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    x[:16] *= np.linspace(0, 1, 16)
    for _ in range(4):
        x *= 10 ** ((TARGET[slot] - loud(x)) / 20); x = limit(x, 10 ** (-3.2 / 20))
    return x

def make(name):
    slot, f = S[name]
    x = finish(f(np.random.default_rng(sum(map(ord, name)) * 7919)), slot); e = np.abs(x)
    P = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").tobytes())
    step = int(.04 * SR); env = [20 * np.log10(np.sqrt((x[i:i + step] ** 2).mean()) + 1e-6) for i in range(0, min(len(x), step * 14), step)]
    return "%-14s %5.2f %6.1f %6.1f %6.1f %7.1f %6.0f %4.1f%%  %s" % (name, len(x) / SR, 20 * np.log10(e.max()), loud(x), 1000 * np.nonzero(e > .1 * e.max())[0][0] / SR,
        1000 * e.argmax() / SR, (P * q).sum() / P.sum(), 100 * P[q < 200].sum() / P.sum(), " ".join("%d" % v for v in env))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(OUT, exist_ok=True)
    names = [n for n in S if not sys.argv[1:] or any(n.startswith(o) for o in sys.argv[1:])]
    print("이름             길이   꼭대기 들리는크기 시작ms 꼭대기ms 가운데Hz 200Hz아래  0.04초마다 크기(dB)")
    with ProcessPoolExecutor(4) as ex:
        for line in ex.map(make, names): print(line)
