# 무기 스킬 룬 문자 (2026-12-23). 사용자 피드백: "초딩게임 같다 / 굵어서 유아틱하다 / 나무 막대기 같다" → 지금 투핸드 라이트 성유물 룬의 말투로:
#   모든 획은 칼날 — 양 끝이 바늘처럼 가늘어지고 가운데만 살짝 두꺼움. 초승달·바늘·네 갈래 빛점 + 흐린 잔상 획(값 .3~.5)·머리카락 같은 가는 고리.
#   금지: 끝이 벌어지거나 잘린 막대, 같은 굵기 선, 떠다니는 마름모, 그림(방패·해골·눈).
# field(id, n, fat) → n×n 0..1 (1 = 주 획, .3~.6 = 잔상). fat 은 작은 아이콘에서 획을 조금 키움.
# python scripts/relic_icons/runes.py → exports/icons/rune3d/_runes.png (빛나는 완성 느낌으로 미리 보기)
import math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
rad = math.radians
V = lambda *a: np.array(a, float)
E = lambda a: V(math.cos(rad(a)), math.sin(rad(a)))


class G:
    def __init__(s, fat=1.0): s.fat, s.p = fat, []
    def _sweep(s, P, w, pk, v, sharp):
        P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[-d[:, 1], d[:, 0]]
        u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u /= u[-1]
        t = np.where(u < pk, u / pk, (1 - u) / (1 - pk)); k = (np.sin(np.clip(t, 0, 1) * math.pi / 2)) ** sharp * w * (s.fat if v > .8 else s.fat ** .5) / 2
        s.p.append((np.r_[P + n * k[:, None], (P - n * k[:, None])[::-1]], v)); return s
    # 칼날 획: a→b, w 가장 두꺼운 곳, pk 그 자리(0~1), bend 휘어짐
    def b(s, a, b, w, pk=.5, bend=0, v=1, sharp=1.35):
        a, b = V(*a), V(*b); d = b - a; n = V(-d[1], d[0]); u = np.linspace(0, 1, 160)[:, None]; return s._sweep(a + d * u + n * bend * 4 * u * (1 - u), w, pk, v, sharp)
    # 초승달: 중심 c, 반지름 r(또는 (rx, ry)), 각 a0→a1
    def c(s, c, r, a0, a1, w, pk=.5, v=1, tilt=0, sharp=1.25, grow=0):
        r = V(*r) if np.ndim(r) else V(r, r); q, z = math.cos(rad(tilt)), math.sin(rad(tilt)); P = []
        for i, a in enumerate(np.linspace(a0, a1, 260)): e = E(a) * r * (1 + grow * i / 259); P.append(V(*c) + V(e[0] * q - e[1] * z, e[0] * z + e[1] * q))
        return s._sweep(P, w, pk, v, sharp)
    # 머리카락 고리 (끝이 열린 가는 선)
    def hair(s, c, r, a0, a1, v=.42, w=.022, tilt=0): return s.c(c, r, a0, a1, w, .5, v, tilt, .5)
    # 빛점: 네 갈래, 세로·가로 길이
    def star(s, x, y, r, rx=None, v=1, rot=0):
        rx = rx or r * .72
        for L, a in ((r, 90), (rx, 0)): e = E(a + rot) * L; s.b((x - e[0], y - e[1]), (x + e[0], y + e[1]), L * .17, .5, 0, v, 2.6)
        s.p.append((np.array([(x + r * .085 * math.cos(t), y + r * .085 * math.sin(t)) for t in np.linspace(0, 6.283, 24)]), v)); return s
    def sym(s, f):
        for q in (1, -1): f(q)
        return s


R = {}
def rune(f): R[f.__name__] = f; return f

# ── 헤비: 위에서 아래로 떨어지는 무거운 칼날 ──
@rune
def ground_slam(g):          # 내리꽂힘 → 양옆으로 퍼지는 충격
    g.b((0, 1), (0, -.86), .2, .78); g.b((-1.0, -.5), (1.0, -.5), .11, .5); g.sym(lambda q: (g.b((q * .2, .86), (q * .2, -.2), .055, .7, 0, .45), g.b((q * .3, -.5), (q * .44, .2), .11, .12), g.b((q * .54, -.5), (q * .76, -.02), .09, .12), g.b((q * .76, -.5), (q * .98, -.22), .06, .12)))
    g.star(0, -.5, .3, .46); g.c((0, -.44), (.72, .3), 200, 340, .05, .5, .5); g.c((0, -.44), (.46, .46), 212, 328, .06, .5, .75)
@rune
def earth_breaker(g):        # 갈라지며 내려가는 균열
    g.b((.34, 1), (-.16, .22), .15, .74); g.b((-.3, .4), (.26, -.24), .2, .5); g.b((.16, -.16), (-.2, -1), .15, .2)
    g.b((-.2, .3), (-.98, .5), .09, .12); g.b((.2, -.2), (.98, -.42), .09, .12); g.b((-.12, .1), (-.86, -.04), .055, .12, 0, .6); g.b((.12, .02), (.86, .16), .055, .12, 0, .6); g.b((-.02, -.52), (.5, -.86), .06, .12, 0, .75); g.b((.12, .66), (-.42, .94), .06, .12, 0, .75)
    g.star(0, .06, .34, .3)
@rune
def shoulder_charge(g):      # 앞으로 겹겹이 밀고 들어감
    for x, r, w, v in ((.0, .92, .24, 1), (-.36, .7, .15, .62), (-.64, .5, .09, .4)): g.sym(lambda q: g.b((x - .3 * r, q * r), (x + .62 * r, 0), w, .66, q * .13, v))
    g.b((-1.0, 0), (.98, 0), .1, .82); g.star(.7, 0, .34, .46)
@rune
def execution_slam(g):       # 처형대 날처럼 떨어지는 초승달
    g.c((0, .42), (.98, 1.12), 196, 344, .29, .5); g.b((0, 1), (0, -1), .13, .62)
    g.sym(lambda q: (g.b((q * .3, .96), (q * .3, -.1), .07, .7, 0, .5), g.b((q * .55, .74), (q * .55, .1), .05, .7, 0, .36))); g.hair((0, .42), (.7, .72), 206, 334, .5, .03); g.star(0, -.16, .26, .3)
@rune
def iron_will(g):            # 두 초승달이 감싸 지키는 심지
    g.sym(lambda q: (g.b((0, 1), (0, -1), .22, .42, q * .3), g.b((q * .1, .84), (q * .1, -.84), .06, .45, q * .2, .42), g.b((q * .74, .46), (q * .62, -.62), .08, .4, -q * .1, .5)))
    g.b((0, .5), (0, -.56), .13, .4); g.star(0, .1, .3, .32); g.sym(lambda q: g.b((q * .56, .02), (q * .98, .02), .05, .3))

# ── 창: 길고 가는 바늘 ──
@rune
def piercing_lunge(g):       # 고리들을 꿰뚫는 창
    a = V(-.76, -.92); b = V(.78, .92); d = (b - a) / np.hypot(*(b - a)); g.b(a, b, .15, .74); g.b(a + V(.24, .02), a + V(.24, .02) + d * 1.2, .05, .6, 0, .42); g.b(a + V(-.12, .2), a + V(-.12, .2) + d * 1.15, .05, .6, 0, .42)
    for t, r, w, v in ((.3, .2, .05, .5), (.52, .32, .08, .75), (.76, .46, .13, 1)): g.c(a + (b - a) * t, (r * .5, r), 104, 256, w, .5, v, 50)
    g.star(*b * .98, .22, .22)
@rune
def chain_hook(g):           # 휘어 낚아채는 갈고리와 사슬
    g.c((-.16, -.36), (.54, .6), 52, -196, .21, .56); g.b((-.7, -.3), (-.28, -.02), .1, .3, -.12); g.b((.16, .1), (.46, .5), .1, .4, .1)
    for i, (x, y) in enumerate(((.5, .56), (.68, .78), (.84, .97))): g.c((x, y), (.14, .075), 20, 372, .045 - i * .006, .5, 1 - i * .22, 48, .45)
    g.hair((-.16, -.36), (.8, .84), 200, 300); g.star(-.72, -.2, .24, .2)
@rune
def leap_strike(g):          # 솟구쳤다 내리꽂힘
    g.c((-.1, .12), (.62, .82), 206, 22, .13, .72); g.b((.54, .62), (.36, -.84), .2, .5, -.03); g.b((.8, .5), (.66, -.3), .06, .5, 0, .45)
    g.sym(lambda q: g.b((.36 + q * .06, -.84), (.36 + q * .56, -.6), .09, .3, -q * .12)); g.hair((.36, -.86), (.6, .13), 175, 365); g.c((-.1, .12), (.42, .56), 200, 90, .05, .6, .4); g.star(.36, -.84, .26, .36)
@rune
def spear_sweep(g):          # 한 바퀴 휩쓰는 창
    g.c((0, 0), .84, 205, -82, .24, .62); g.c((0, 0), .56, 190, -30, .06, .6, .45); g.b((-.86, -.86), (.66, .66), .12, .78); g.b((-.6, -.86), (.2, -.06), .045, .6, 0, .42); g.star(.62, .62, .3, .3)
@rune
def god_spear(g):            # 하늘에서 내려온 창과 날개
    g.b((0, 1), (0, -1), .2, .8); g.sym(lambda q: (g.b((q * .06, -.5), (q * .52, .98), .13, .42, -q * .16), g.b((q * .2, -.42), (q * .84, .62), .07, .42, -q * .16, .55), g.b((q * .02, -.96), (q * .34, -.4), .08, .5, -q * .07)))
    g.hair((0, -.72), (.56, .15), 165, 375); g.star(0, .3, .3, .22)

# ── 단검: 휘어진 발톱 ──
@rune
def parry(g):                # 엇갈려 튕겨 내는 두 날
    g.sym(lambda q: (g.b((-q * .8, -.86), (q * .74, .92), .2, .58, -q * .13), g.b((-q * .52, -.9), (q * .2, -.1), .05, .5, -q * .1, .42), g.b((q * .3, .02), (q * .82, .1), .06, .3, q * .12, .6)))
    g.star(0, .12, .5, .3); g.b((0, -.42), (0, -.86), .05, .3, 0, .6)
@rune
def shadow_step(g):          # 그림자를 남기고 옮겨 간 날
    g.c((-.5, .02), (1.08, 1.0), 66, -66, .24, .5); g.c((-.92, .02), (1.02, .84), 60, -60, .15, .5, .6); g.c((-1.26, .02), (.96, .66), 54, -54, .09, .5, .36); g.b((-.86, .02), (.96, .02), .055, .8); g.star(.58, .02, .3, .38)
@rune
def blade_whirl(g):          # 세 날의 소용돌이
    for i in range(3):
        a = 90 + i * 120; g.c(E(a) * .4, .5, a + 168, a - 70, .22, .55); g.c(E(a) * .34, .34, a + 150, a - 40, .05, .55, .42)
    g.star(0, 0, .22, .22); g.hair((0, 0), .94, 20, 80); g.hair((0, 0), .94, 140, 200); g.hair((0, 0), .94, 260, 320)
@rune
def shadow_chain(g):         # 적과 적을 잇는 빛점
    P = [V(-.62, -.74), V(-.36, .5), V(.3, -.34), V(.58, .74)]
    for (a, b), w, q in zip(zip(P, P[1:]), (.12, .15, .19), (-.1, .1, -.1)): g.b(a, b, w, .62, q)
    for a, b in zip(P, P[1:]): g.b(a + V(.1, -.04), b + V(.1, -.06), .035, .5, 0, .36)
    for p, r in zip(P, (.18, .24, .28, .42)): g.star(*p, r, r * .8)
@rune
def vanish(g):               # 흩어지며 사라지는 초승달
    g.c((-.02, .02), .82, 78, 292, .25, .46); g.c((.1, .02), .56, 96, 262, .05, .5, .45)
    for a, l, v in ((58, .5, .8), (36, .42, .62), (12, .36, .48), (-14, .3, .38), (-40, .26, .3)): e = E(a); t = E(a - 78); p = e * .8; g.b(p - t * l * .3, p + t * l * .55 + e * .12, .1 * v, .4, .08, v)
    g.star(.22, .1, .34, .24); g.b((.22, .02), (.22, -.62), .05, .2, 0, .5)

# ── 한손: 태양 / 기타: 광륜 ──
@rune
def holy_sunfire(g):
    g.c((0, 0), .42, 100, 280, .12, .5); g.c((0, 0), .42, -80, 100, .12, .5)
    for i in range(8): e = E(90 + i * 45); L, w = ((1.0, .13), (.76, .085))[i % 2]; g.b(e * .40, e * L, w, .16)
    for i in range(8): e = E(112.5 + i * 45); g.b(e * .5, e * .72, .035, .3, 0, .5)
    g.star(0, 0, .32, .32)
@rune
def judgment_halo(g):
    g.c((0, .64), (.66, .2), 100, 262, .085, .5); g.c((0, .64), (.66, .2), 80, -82, .085, .5); g.b((0, 1), (0, -1), .16, .7)
    g.sym(lambda q: (g.b((q * .62, .34), (q * .05, -.84), .13, .36, q * .1), g.b((q * .86, .16), (q * .3, -.7), .06, .36, q * .08, .55), g.b((q * .27, .4), (q * .2, -.3), .055, .4, 0, .5))); g.star(0, .64, .32, .26)


# ── 라이트: 지금 라이트 성유물에 새겨진 문양과 같은 짜임 (공격 아이콘 전용 — 성유물 그림은 그대로 둠) ──
def chev(g, x, y, r, w, d=0, v=1):           # 꺾쇠: 끝이 바늘처럼 뾰족한 화살촉 (d=0 이면 위쪽)
    q, z = math.cos(rad(d)), math.sin(rad(d)); up = [(0, .62), (.30, .22), (1, -.52), (.26, -.02), (0, .62 - w * 5), (-.26, -.02), (-1, -.52), (-.30, .22)]; g.p.append((np.array([(x + r * (a * q - b * z), y + r * (a * z + b * q)) for a, b in up]), v))
@rune
def flash_slash(g):
    g.b((-.84, -.66), (.66, .80), .27, .52, .03); g.b((-.98, -.98), (.30, .16), .1, .52, .03, .8); g.b((-.70, -1.04), (.16, -.30), .09, .5, .03, .45); g.star(.66, .8, .42, .36)
@rune
def crescent_slash(g):
    g.c((-.08, .34), .84, 172, 366, .32, .5); g.c((.02, .46), .52, 186, 338, .085, .5, .8); g.c((.1, .56), .32, 190, 330, .06, .5, .45)
    for a in (214, 252, 290): c = V(-.08, .34) + E(a) * 1.13; chev(g, c[0], c[1], .17, .065, a - 90)
    g.star(.74, .40, .4, .36)
@rune
def triple_slash(g):
    chev(g, 0, .98, .24, .085); chev(g, 0, .76, .24, .085); g.c((-.04, -.10), .72, 164, 18, .25, .5); g.b((.64, .10), (-.6, -.30), .15, .5, .03); g.b((-.6, -.32), (.44, -.72), .14, .5, .03); g.star(.64, .12, .36, .32)
    for x, r in ((-.26, .13), (.02, .16), (.32, .22)): g.star(x, -.94, r, r)
@rune
def blade_tempest(g):
    for y in (1.0, .80, .60): chev(g, 0, y, .24, .085)
    for q in (1, -1): g.b((-q * .66, .54), (q * .66, -.42), .2, .5, q * .02)
    g.star(0, .06, .34, .44); g.c((0, -.84), .5, 158, 22, .12, .5); g.c((0, -1.16), .42, 152, 28, .09, .5, .7); g.b((0, .5), (0, -1.0), .05, .5, 0, .8)
@rune
def phantom_edge(g):
    g.b((-.6, -.46), (-.6, .84), .26, .24, 0, 1, .8); g.b((-.98, -.44), (-.22, -.44), .11, .5); g.b((-.6, -.40), (-.6, -1.0), .12, .4, 0, 1, .9)
    g.b((.34, -.36), (.46, .74), .22, .24, 0, .5, .8); g.b((.04, -.30), (.62, -.38), .08, .5, 0, .5); g.b((.33, -.36), (.29, -.72), .09, .4, 0, .5, .9)
    g.c((.38, .02), .56, 118, 298, .08, .5); g.c((.38, .02), .56, -62, 118, .08, .5); g.c((-.12, .46), .5, 152, 62, .09, .7); chev(g, .14, .90, .2, .07, -112); g.star(-.6, .84, .28, .26)


SETS = {'TwoHandedHeavy': ['ground_slam', 'earth_breaker', 'shoulder_charge', 'execution_slam', 'iron_will'], 'Polearm': ['piercing_lunge', 'chain_hook', 'leap_strike', 'spear_sweep', 'god_spear'],
        'Dagger': ['parry', 'shadow_step', 'blade_whirl', 'shadow_chain', 'vanish'], 'OneHanded': ['holy_sunfire'], 'Other': ['judgment_halo']}
# ── 스킬 칸 전용 배치 (slot_<id>): 같은 문양을 동그란 칸에 꽉 차게 — 획을 넓히고 긴 꼬리를 줄임. 성유물은 위의 원래 배치를 씀 ──
@rune
def slot_flash_slash(g):
    g.b((-.22, -.92), (.70, -.10), .11, .5, .03, .45); g.b((-.88, -.26), (.02, .66), .1, .5, -.03, .45); g.b((-.52, -.90), (.58, .14), .15, .52, .03, .8)
    g.b((-.84, -.80), (.76, .86), .40, .5, .03, -1); g.b((-.76, -.72), (.68, .78), .32, .5, .03); g.star(.68, .78, .44, .4)
@rune
def slot_piercing_lunge(g):
    a = V(-.74, -.82); b = V(.72, .82); d = (b - a) / np.hypot(*(b - a)); g.b(a + V(.34, -.02), a + V(.34, -.02) + d * .62, .07, .5, 0, .42); g.b(a + V(-.16, .26), a + V(-.16, .26) + d * .62, .07, .5, 0, .42)
    for t, r, w, v in ((.42, .40, .1, .6), (.60, .54, .13, .8), (.80, .68, .19, 1)): g.c(a + (b - a) * t, (r * .5, r), 104, 256, w, .5, v, 50)
    g.b(a - d * .1, b + d * .1, .30, .68, 0, -1); g.b(a, b, .21, .68); g.star(*b * .98, .30, .30)
@rune
def slot_chain_hook(g):
    g.c((-.12, -.22), (.62, .66), 48, -196, .29, .56); g.b((-.76, -.16), (-.24, .16), .14, .3, -.12); g.b((.22, .26), (.46, .56), .13, .4, .1)
    for i, (x, y) in enumerate(((.50, .60), (.66, .80))): g.c((x, y), (.16, .09), 20, 372, .06 - i * .008, .5, 1 - i * .2, 48, .45)
    g.hair((-.12, -.22), (.86, .88), 205, 330); g.star(-.76, -.06, .3, .24)
@rune
def slot_spear_sweep(g):
    g.c((0, 0), .82, 205, -82, .31, .66); g.c((0, 0), .50, 190, -30, .08, .6, .45); g.b((-.42, -.76), (.20, -.14), .06, .6, 0, .42)
    g.b((-.76, -.76), (.80, .80), .27, .70, 0, -1); g.b((-.70, -.70), (.70, .70), .17, .70); g.star(.70, .70, .36, .36)
@rune
def slot_shadow_chain(g):
    P = [V(-.80, -.62), V(-.42, .60), V(.30, -.56), V(.74, .62)]
    for (a, b), w, q in zip(zip(P, P[1:]), (.2, .25, .3), (-.1, .1, -.1)): g.b(a, b, w, .6, q)
    for a, b in zip(P, P[1:]): g.b(a + V(.15, -.04), b + V(.15, -.06), .055, .5, 0, .4)
    for p, r in zip(P, (.24, .32, .34, .46)): g.star(*p, r, r * .85)
@rune
def slot_vanish(g):
    g.c((0, 0), .80, 66, 294, .36, .5); g.c((.12, 0), .5, 92, 268, .07, .5, .45)
    for a, l, v in ((56, .58, .85), (34, .5, .7), (10, .44, .58), (-14, .38, .48), (-38, .34, .4)): e = E(a); t = E(a - 78); p = e * .76; g.b(p - t * l * .3, p + t * l * .55 + e * .08, .17 * v, .4, .08, v)
    g.star(.14, .02, .46, .34)


LIGHT = ['flash_slash', 'crescent_slash', 'triple_slash', 'blade_tempest', 'phantom_edge']
COLOR = {'TwoHandedLight': (74, 160, 255), 'TwoHandedHeavy': (255, 104, 20), 'Polearm': (30, 214, 104), 'Dagger': (142, 62, 255), 'OneHanded': (255, 40, 160), 'Other': (255, 184, 70)}


def field(name, n=1024, fat=1.0, fit=.96):
    g = G(fat); R[name](g); q = np.concatenate([p for p, v in g.p if v > 0]); lo, hi = q.min(0), q.max(0); c, k = (lo + hi) / 2, 2 * fit / max(hi - lo); m = n * 3; out = np.zeros((n, n))
    for p, v in g.p:
        im = Image.new('L', (m, m)); ImageDraw.Draw(im).polygon([((x + 1) / 2 * m, (1 - y) / 2 * m) for x, y in (p - c) * k], fill=255)
        a = np.asarray(im.resize((n, n), Image.BOX), float) / 255; out = np.maximum(out, a * v) if v > 0 else out * (1 - a)      # v < 0 = 먼저 그린 획을 파내 틈을 냄
    return out
def glow(f, col, bg, k=1.0):     # 미리 보기: 흰 심지 + 무기 색 빛
    n = f.shape[0]; col = np.array(col) / 255; o = np.array(bg, float)
    for s, a in ((n * .05, .55), (n * .018, .75), (n * .006, .8)): h = np.clip(nd.gaussian_filter(f, s) * a * 1.6 * k, 0, 1)[..., None]; o = 1 - (1 - o) * (1 - h * col)
    c = f[..., None]; return np.clip(o * (1 - c) + c * (col * .25 + .75), 0, 1)


if __name__ == '__main__':
    c = 260; W = np.zeros((c * 4, c * 5, 3)) + V(13, 14, 18) / 255; small = Image.new('RGB', (5 * c, 60), (13, 14, 18))
    for y, (k, v) in enumerate([(k, SETS[k]) for k in list(SETS)[:3]] + [('OneHanded', ['holy_sunfire', 'judgment_halo'])]):
        for j, n in enumerate(v):
            f = np.pad(field(n, 204), 28); col = COLOR['Other' if n == 'judgment_halo' else k]; W[y * c:y * c + c, j * c:j * c + c] = glow(f, col, W[y * c:y * c + c, j * c:j * c + c])
            s = np.pad(field(n, 32, 1.35), 6); W[y * c + c - 46:y * c + c - 2, j * c + c - 46:j * c + c - 2] = glow(s, col, np.zeros((44, 44, 3)) + .1, .7)
    Image.fromarray((W * 255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../exports/icons/rune3d/_runes.png'))
