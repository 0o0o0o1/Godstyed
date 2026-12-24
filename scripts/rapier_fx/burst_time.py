# 터지는 장면의 시간표·자세·크기 (burst_render.py 와 burst_sheet.py 가 같이 씀).  t(초): 0 = 터지는 순간
#   크기·속도·나비 수를 바꾸려면 여기 GRADE 만 고치면 됨.
import math
import numpy as np
DT = .03                                                            # 한 장 = 30ms (gif 도 같은 빠르기)
HIT = -.15                                                          # 마지막 찌르기가 닿는 순간 → 나비가 칼을 타고 적에게 (0.15초)
GRADE = {                                                           # n 나비 수, R 퍼지는 거리(스터드), S 나비 크기(날개 폭 = 약 5배), sweep 도는 각도(라디안), top 끝 높이, life 나비가 사는 시간, gather 모이는 수(= 터지는 횟수)
    'u': dict(n=16, R=(2.4, 5.4), S=(.26, .50), sweep=(1.7, 3.3), top=(1.3, 6.6), life=(.66, .90), gather=6, ring=4.2, shard=34, flash=3.6, dust=260, mist=12, mistR=4.0, floor=3.4),
    'r': dict(n=22, R=(1.0, 6.2), S=(.26, .50), sweep=(3.0, 3.6), top=(1.4, 9.2), life=(.70, .98), gather=5, ring=4.8, shard=40, flash=4.0, dust=340, mist=14, mistR=4.7, floor=4.0),
    'e': dict(n=28, R=(2.8, 7.0), S=(.26, .50), sweep=(2.0, 3.2), top=(.9, 7.6), life=(.74, 1.04), gather=5, ring=5.3, shard=48, flash=4.4, dust=440, mist=17, mistR=5.4, floor=4.7),
    'l': dict(n=36, R=(4.6, 8.1), S=(.26, .52), sweep=(1.8, 3.2), top=(1.1, 3.8), life=(.78, 1.10), gather=4, ring=5.9, shard=56, flash=4.9, dust=560, mist=20, mistR=6.2, floor=5.4, wave=.34, second=17),      # wave = 두 번째 물결이 터지는 때, second = 그때 나오는 나비 수(36마리 가운데)
    'd': dict(n=46, R=(4.6, 9.2), S=(.22, .54), sweep=(1.2, 5.0), top=(1.2, 7.6), life=(.80, 1.20), gather=3, ring=6.8, shard=64, flash=5.6, dust=700, mist=22, mistR=7.0, floor=6.2)}
TIME = {'u': (-.75, 1.32), 'r': (-.75, 1.41), 'e': (-.75, 1.50), 'l': (-.75, 1.80), 'd': (-.75, 2.07)}                       # 처음·끝 시각
MID = dict(r=.25, e=.5, l=.75)                                       # 가운데 세 등급이 언커먼(0)과 데이사이드(1) 사이 어디쯤인지 (조각 크기·찬 김 두께 같은 자잘한 값)
BIG_AT, BIG_BREAK, BIG_D, BIG_S = .02, .44, .36, 1.52               # 큰 나비: 나타남, 흩어지기 시작, 흩어지는 시간, 크기(폭 약 8스터드)
N = {g: int(round((b - a) / DT)) + 1 for g, (a, b) in TIME.items()}
def tm(g, f): return TIME[g][0] + f * DT
ROOT = {'fore': ((.0625, .0625), 1.20), 'hind': ((.0625, .71875), .98)}      # 날개 그림에서 뿌리 자리와 끝까지 거리
ICE = np.array([(.020, .10, .30), (.16, .52, .95), (.86, .97, 1.)])
CEN = np.array([0., 9., 3.1])                                       # 적 가슴
SCALE, GRIP = .65, 1.26                                             # 레이피어 모델 줄이기, 손잡이 자리


def ez(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def sval(t):                                                        # 내 찌르기 정도
    if t < -.36: return 0.
    if t < -.24: return -.30 * ez((t + .36) / .12)
    if t < HIT: return -.30 + 1.30 * ez((t + .24) / .09) ** .7
    if t < .30: return 1. + .04 * ez((t - HIT) / .1)
    return 1.04 * (1 - ez((t - .30) / .36))
def eval_(t):                                                       # 적이 밀린 정도: 찔릴 때 움찔 → 터질 때 크게 → 돌아옴
    if t < HIT: return 0.
    if t < .03: return .22 * ez((t - HIT) / .05)
    if t < .15: return .22 + .78 * (1 - (1 - (t - .03) / .12) ** 3)
    return 1. - ez((t - .34) / .55)
def pose(g, f):                                                     # 몸 그림을 아끼려고 자세를 성기게 끊음 (빠른 동작은 그대로, 천천히 돌아오는 동작만 두 장에 한 번)
    t = tm(g, f); t = t if t < .30 else TIME[g][0] + (f // 2 * 2) * DT; q = lambda x, k: round(round(x / k) * k, 2) + 0.; return q(sval(t), .05), q(eval_(t), .06)
def key(g, f): return 's%+.2f_e%.2f' % pose(g, f)
ME0 = dict(pel=(0, 0, 1.9), neck=(0, .12, 3.85), head=(.02, .3, 4.95), rs=(1.28, .42, 3.5), re=(1.5, 1.05, 2.75), rh=(1.25, 1.95, 2.95), ls=(-1.28, -.35, 3.45), le=(-1.7, -.85, 2.75), lh=(-1.35, -.35, 2.1), rp=(.5, .08, 1.9), rk=(.62, .85, 1.15), rf=(.62, .85, .02), lp=(-.5, -.12, 1.9), lk=(-.62, -.3, 1.0), lf=(-.68, -1.0, .02))
ME1 = dict(pel=(0, 1.3, 1.55), neck=(.12, 1.95, 3.35), head=(.18, 2.5, 4.35), rs=(1.15, 2.6, 3.15), re=(1.0, 3.45, 3.12), rh=(.62, 4.45, 3.15), ls=(-1.0, 1.35, 3.05), le=(-1.55, .55, 2.7), lh=(-1.85, -.35, 2.85), rp=(.5, 1.45, 1.55), rk=(.6, 2.6, 1.35), rf=(.6, 2.75, .02), lp=(-.5, 1.1, 1.55), lk=(-.65, .05, .95), lf=(-.72, -1.15, .02))
def me_pose(s): return {j: tuple(a + (b - a) * s for a, b in zip(ME0[j], ME1[j])) for j in ME0}
def sword_at(s): d = np.array((-.10, .93, .32)) * (1 - s) + np.array((-.115, 1., -.02)) * s; return np.array(me_pose(s)['rh']), d / np.linalg.norm(d)


def big_ang(t):                                                     # 큰 나비 날개 (도): 접힘 → 확 펼침 → 숨 고르기 → 살짝 들었다가 → 힘껏 내려치며 흩어짐.  t = 나타난 뒤 초
    K = [(0, 80), (.03, 78), (.15, 2), (.20, 9), (.32, 17), (.40, 34), (.44, 38), (.53, -14), (.70, -8), (1.2, 6)]
    if t <= 0: return 80.
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: k = (t - a) / (b - a); return x + (y - x) * k * k * (3 - 2 * k)
    return 6.
def light(g, t):                                                    # 폭발 빛 세기 (몸·바닥에 비치는 푸른 빛)
    L = lambda t0, a: 0 if t < t0 - 1e-6 else a * (.75 * math.exp(-(t - t0) / .07) + .25 * math.exp(-(t - t0) / .32)); return L(HIT, .16) + L(0, 1.) + (L(BIG_AT, .5) + L(BIG_BREAK, .75) + .30 * ez(t / .1) * (1 - ez((t - .5) / .4)) if g == 'd' else L(GRADE['l']['wave'], .6) if g == 'l' else 0)
