# 한손무기 2 = 레이피어 "서리 나비" 1~6단계 (2026-12-23 사용자: "컨셉이 다른 한손무기 3개를 인터넷에서 사진보고 찾아서 1-6단계 다 만들어줘"). 견본, 게임 적용 전.
#   인터넷 사진에서 가져온 것은 공통 특징뿐: 바늘처럼 곧고 긴 날, 종지 가드, 손등을 감싸는 활대.   이 무기만의 꾸밈 = 단계마다 펴지는 나비 날개 가드(검은 쇠 테 + 푸른 유리 결정), 손등 활대.   버린 안: 얼음 가시 부채(용설란 같음), 눈꽃 가지(사슴뿔·나뭇가지 같음)
#   사용자: "한손무기인데 짧은건 안돼", "그치만 조금 가벼웠으면 좋겠어"
#   V=<0 앞 | 1 옆 | 2 비스듬 | 3 가드 확대> blender -b --factory-startup -P one_rapier.py -- <1~6> preview <out.png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'one_kit.py'), encoding='utf-8').read()); W_ = 's_ice'; D_ = ('x_black', 'x_trim'); I_ = 'x_ice'


def hw(y, w, y0=6, yb=866): u = max(0, (y - y0) / (yb - y0)); return w * (.40 + .60 * u) * min(1, u / .13) ** .72 + .04      # 날 반폭: 아래가 넓고 위로 곧게 가늘어짐
def YS(y0, yb, n=34): return [y0 + (yb - y0) * (i / n) ** 1.5 for i in range(n + 1)]
def needle(w, t=.115, y0=6, yb=866, k=.44, lit=0.):                  # 마름모 단면 바늘 날: 양쪽 창백한 날 + 가운데 검은 홈 + 홈 속 빛줄기(lit = 아래에서 얼마나 올라오는지)
    H = [(hw(y, w, y0, yb), y) for y in YS(y0, yb)]
    for m in (-1, 1): edge([(m * h, y) for h, y in H], [(m * h * (k if i else 1), y) for i, (h, y) in enumerate(H)], t, .10, .02, (B1, E_), 34, ridge=.70, h1=.40)
    edge([(-h * k - .6, y) for h, y in H[1:]], [(h * k + .6, y) for h, y in H[1:]], t * .74, .03, .03, (C_, C_), 34, h1=.8)
    if lit: Y_ = [y for y in YS(y0 + 26, yb - 6, 26) if y > yb - (yb - y0) * lit]; m = len(Y_) - 1; f = lambda i: min(1, 3 * i / m) * 1.5 + .3; edge([(-f(i), y) for i, y in enumerate(Y_)], [(f(i), y) for i, y in enumerate(Y_)], t * .84, .008, .008, (W_, W_), 26, h1=.9)
def wire(y0, y1, r, turns, rr=.013, mat=None):                       # 촘촘히 한 방향으로 감은 쇠줄 손잡이
    ring([(r * .92, z(y1)), (r * 1.08, z((y0 + y1) / 2 - 10)), (r * .96, z(y0))], L_, 10, ang=40); n = int(turns * 10); f = lambda u: r * (.92 + .16 * math.sin(PI * min(1, u * 1.02))) + rr * .3
    tube([(f(i / n) * math.cos(2 * PI * turns * i / n), f(i / n) * math.sin(2 * PI * turns * i / n), z(y1 + (y0 - y1) * i / n)) for i in range(n + 1)], rr, mat or G_, 4, up=Z, ang=50)
    for y in (y0, y1): ring([(r * .9, z(y + 7)), (r * 1.26, z(y + 3)), (r * 1.26, z(y - 3)), (r * .9, z(y - 7))], G_, 8, ang=16)
def pommel(y, k=1., tail=30, mat=None): ring([(.055, z(y - 8)), (.115 * k, z(y + 6)), (.125 * k, z(y + 14)), (.060 * k, z(y + 26)), (0, z(y + tail))], mat or G_, 6, ang=12)
def cup(r, y=888, mat=None, v=1., seg=16): ring([(.075, z(y - 34)), (r * .40, z(y - 33)), (r * .74, z(y - 22)), (r * .95, z(y - 2)), (r * 1.04, z(y + 13)), (r * .98, z(y + 15)), (r * .80, z(y)), (r * .45, z(y - 12)), (.075, z(y - 14))], mat or G_, seg, v, ang=34 if v == 1 else 14)      # 종지 가드. v < 1 이면 네 방향으로 뾰족한 가드
def bow_(k=1., t=.10, mats=None, dy=0, x=0.): horn([(14, 872), (66 * k, 878), (100 * k, 922), (102 * k, 990), (66 * k, 1062 + dy), (8, 1100 + dy)], [(14, 890), (58 * k, 893), (88 * k, 928), (90 * k, 984), (56 * k, 1050 + dy), (8, 1098 + dy)], t, mats, 26, .035, .025)      # 손등을 감싸는 활대 (오른쪽에만)
def ice(L):                                                         # 앞뒤로 조금씩 돋은 작은 결정: [(x0, y0, x1, y1, 굵기, 앞뒤 뿌리, 앞뒤 끝)]
    for i, (x0, y0, x1, y1, r, d0, d1) in enumerate(L): shard(pt(x0, y0, d0), pt(x1, y1, d1), r, I_ if i % 2 else 'x_icd', .26 + .12 * ((i * .37) % 1), 5 + i % 2, .62, .45, i * 1.1)
def tilt(k0, f):                                                    # k0 뒤에 만든 것들의 앞뒤를 f(가운데에서 옆, 높이) 만큼 옮김
    for o in K.OBJ[k0:]:
        for v in o[0].data.vertices: v.co.x += f(abs(v.co.y), v.co.z)
FORE = ([[(8, -14), (52, -92), (126, -186), (236, -286)], [(236, -286), (216, -214), (184, -164)], [(184, -164), (194, -140), (222, -116)], [(222, -116), (150, -80), (78, -28), (8, 2)]],      # 앞날개 외곽: 뾰족한 곳에서 끊은 곡선들
    [([(28, -42), (70, -112), (134, -188), (212, -258)], [(28, -42), (86, -98), (150, -168), (212, -258)]), ([(36, -38), (94, -92), (154, -158), (194, -214)], [(36, -38), (76, -66), (134, -116), (172, -160), (194, -214)]), ([(42, -32), (80, -58), (136, -106), (196, -120)], [(42, -32), (86, -42), (144, -84), (196, -120)])])      # 유리 칸 (위 선, 아래 선)
HIND = ([[(8, -8), (72, -28), (140, -46), (222, -50)], [(222, -50), (182, -20), (168, 12)], [(168, 12), (178, 34), (204, 56)], [(204, 56), (156, 56), (128, 78)], [(128, 78), (138, 128), (176, 206)], [(176, 206), (112, 140), (82, 84), (48, 42), (8, 12)]],      # 뒷날개: 아래로 긴 꼬리
    [([(38, -12), (96, -30), (190, -42)], [(38, -12), (94, -14), (150, -20), (190, -42)]), ([(42, -4), (96, -7), (150, 0), (190, 48)], [(42, -4), (86, 18), (136, 40), (190, 48)]), ([(38, 6), (86, 32), (120, 66), (128, 118), (154, 172)], [(38, 6), (70, 44), (98, 88), (124, 136), (154, 172)])])
def wing_(W, m, k=1., rot=0., cy=872, t=.085, x=0., ln=.0, lit=(), pane=(0, 1, 2), blade=True, mats=None):      # 나비 날개 하나: 검은 쇠 테(칸은 뚫림) + 능선 선 유리 결정 + 창백한 앞날. lit = 빛줄기가 든 칸, pane 에 없는 칸은 깨져 비어 있음
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); f = lambda P: [(m * k * (px * c - py * s), cy + k * (px * s + py * c)) for px, py in P]; k0 = len(K.OBJ); segs = [cr(S, 4) for S in W[0]]; O = [p for S in segs for p in S[:-1]]
    big = lambda P, C, q: [((px - C[0]) * q + C[0], (py - C[1]) * q + C[1]) for px, py in P]; H = [(cr(A, 4), cr(B, 4)) for A, B in W[1]]; plate(G(f(O)), x, t, C_, holes=[G(f(A + B[-2:0:-1])) for A, B in H], bev=.016, ang=24)
    for i, (A, B) in enumerate(H):
        if i not in pane: continue
        C = (sum(p[0] for p in A + B) / len(A + B), sum(p[1] for p in A + B) / len(A + B)); edge(f(big(A, C, 1.04)), f(big(B, C, 1.04)), t * .80, .022, .022, mats or ('x_icd', I_), 15, x=x, ridge=.5, h1=.35)
        if i in lit: R = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(resample2(A, 16), resample2(B, 16))]; w = lambda j: 1.5 * math.sin(PI * min(1, (j + .5) / 16 * .96)) + .15; edge(f([(px - w(j) * .6, py - w(j)) for j, (px, py) in enumerate(R)]), f([(px + w(j) * .6, py + w(j)) for j, (px, py) in enumerate(R)]), t * .98, .006, .006, (W_, W_), 16, x=x, h1=.9)
    if blade: L = resample2(segs[0], 16); q = lambda j: 6.5 * math.sin(PI * min(1, .12 + j / 16 * .88)) ** .8; edge(f([(px - q(j) * .75, py - q(j) * .66) for j, (px, py) in enumerate(L)]), f([(px + 2.5 * (1 - j / 16), py + 2 * (1 - j / 16)) for j, (px, py) in enumerate(L)]), t * 1.15, .035, .01, ('x_steel', E_), 16, x=x, ridge=.7, h1=.4)
    tilt(k0, lambda y, z: ln * (y / 2) ** 1.25)
def resample2(P, n): return [tuple(q)[1:] for q in resample([V((0, *p)) for p in P], n)]
def thorax(k=1., lit=False):                                        # 날개가 붙는 몸통: 길쭉한 쇠 마디 + 앞뒤의 물방울 결정
    ring([(.08, z(876 + 26 * k)), (.15 * k, z(876 + 10 * k)), (.205 * k, z(876 - 6 * k)), (.165 * k, z(876 - 40 * k)), (.10, z(876 - 92 * k))], C_, 4, rot=0, ang=12); ring([(.10, z(876 + 34 * k)), (.17 * k, z(876 + 26 * k)), (.15 * k, z(876 + 16 * k))], G_, 6, ang=14)
    for s_ in (1, -1): shard(pt(0, 876 + 12 * k, s_ * .185 * k), pt(0, 876 - 70 * k, s_ * .150 * k), .050 * k, W_ if lit else I_, .36, 4, .8)
def sliv(L):                                                        # 날을 타고 나란히 솟은 얇은 결정 날 [(x0, y0, x1, y1, 반폭)]
    for x0, y0, x1, y1, w in L: U = [i / 20 for i in range(21)]; q = lambda u: w * min(1, .25 + u * 4) * (1 - max(0, (u - .5) / .5) ** 1.7); b_ = lambda u: x0 + (x1 - x0) * (1 - (1 - min(1, u * 1.5)) ** 2); edge([(b_(u) - q(u), y0 + (y1 - y0) * u) for u in U], [(b_(u) + q(u), y0 + (y1 - y0) * u) for u in U], .085, .022, .022, ('x_icd', I_), 24, ridge=.5, h1=.35)


def rap_1():                                                        # 녹슨: 끝이 휘고 부러진 바늘 날, 찌그러지고 한쪽이 뜯긴 종지 가드, 활대는 떨어져 나가고 밑동만
    b_ = lambda y: -9 * max(0, (300 - y) / 170) ** 1.6; Y_ = [128, 150, 190, 250, 330, 420, 520, 640, 760, 866]; w = lambda y: 7.5 + 8.5 * (y - 128) / 738
    L = [(b_(y) - w(y), y) for y in Y_[1:]]; R = [(b_(y) + w(y), y) for y in Y_[1:]]; L[4:4] = [(b_(372) - w(372), 366), (-3.5, 378), (-6, 392), (b_(400) - w(400), 402)]; R[6:6] = [(w(560), 556), (6, 566), (w(580) - 1, 588)]
    plate(G([(b_(128) + 7, 126)] + L + R[::-1]), 0, .11, 'gl_rust', bev=.030, ang=24); edge([(b_(y) - 1.6, y) for y in Y_[1:]], [(b_(y) + 1.6, y) for y in Y_[1:]], .165, .02, .02, ('gl_rustdk', 'gl_rustdk'), 24, h1=.7)
    cup(.46, 890, 'gl_rust', 1., 11); plate(G([(-74, 868), (-40, 862), (30, 864), (38, 870), (30, 878), (-44, 878), (-70, 880)]), 0, .12, 'gl_rustdk', bev=.035, ang=22); horn([(20, 872), (66, 878), (98, 916), (103, 968), (97, 1012)], [(20, 888), (60, 892), (86, 922), (91, 966), (97, 1012)], .10, ('gl_rust', 'gl_rust'), 16)
    ring([(.075, z(1100)), (.090, z(990)), (.078, z(884))], 'gl_rustdk', 8, ang=30); rag(906, 1040, .086, .050, 13); pommel(1096, 1., 30, 'gl_rust'); cloth([(6, 1040), (28, 1060), (32, 1090), (52, 1116)], .055, .05, 14, 'gl_hide')


def rap_2():                                                        # 벼린: 반듯한 종지 가드 + 곧은 코등이 + 손등 활대
    H = [(hw(y, 17), y) for y in YS(6, 866)]; edge([(-h, y) for h, y in H], [(h, y) for h, y in H], .125, .05, .05, ('gl_steel', 'gl_edge'), 34, h1=.40); ring([(.10, z(872)), (.17, z(866)), (.15, z(838)), (.06, z(826))], G_, 4, rot=0, ang=12)
    cup(.42, 890); [vane([(m * 10, 862), (m * 60, 861), (m * 108, 856)], .085, .11, 0, ('gl_iron', 'gl_edge'), pk=.55, n=12, root=.7) for m in (-1, 1)]; bow_(1.); wire(908, 1086, .088, 17); pommel(1094)


def rap_3():                                                        # 흑철: 접힌 날개 모양의 검은 가드 (유리 없음, 테만), 검은 홈이 파인 날
    needle(18); wing_(FORE, -1, .50, 26, pane=(), ln=.05); wing_(FORE, 1, .42, 34, pane=(), ln=.05); wing_(HIND, -1, .40, 4, pane=(), blade=False, x=-.03, ln=-.06); thorax(.92); bow_(1., .10, (C_, G_), 0); wire(910, 1086, .090, 17); pommel(1094, 1.05)


def rap_4():                                                        # 균열: 왼쪽 날개만 펴지며 유리가 맺히기 시작(한 칸은 깨져 빔), 아래쪽 홈에만 서리 빛
    needle(19, lit=.46); wing_(FORE, -1, .74, 6, pane=(0, 2), lit=(0,), ln=.10); wing_(HIND, -1, .62, -4, pane=(0, 2), x=-.04, ln=-.10, blade=False); wing_(FORE, 1, .50, 24, pane=(0, 1), ln=.06)
    thorax(1., True); bow_(1., .10, (C_, G_)); wire(912, 1086, .092, 17); pommel(1094, 1.1)


def rap_5():                                                        # 레전더리: 네 날개가 다 펴지고 유리 속으로 빛이 흐름
    needle(21, .125, lit=1.); wing_(FORE, -1, .98, 0, lit=(0, 1), ln=.16); wing_(HIND, -1, .88, 0, lit=(2,), x=-.05, ln=-.16, blade=False); wing_(FORE, 1, .86, 5, lit=(0, 1), ln=.16); wing_(HIND, 1, .78, 4, lit=(2,), x=-.05, ln=-.16, blade=False)
    thorax(1.14, True); sliv([(-17, 700, -30, 420, 7), (17, 600, 28, 300, 6)]); wire(914, 1084, .094, 17); pommel(1092, 1.15, 34, C_); shard(pt(0, 1096), pt(0, 1142), .065, 'x_icd', .3, 5)


def rap_6():                                                        # 데이사이드: 겹날개 — 뒤에 더 큰 검은 날개가 한 겹 더, 날을 타고 오른 결정이 두 번째·세 번째 날이 됨
    needle(24, .135, lit=1.); wing_(FORE, -1, 1.16, -3, lit=(0, 1, 2), ln=.22); wing_(HIND, -1, 1.02, 0, lit=(1, 2), x=-.05, ln=-.20, blade=False); wing_(FORE, 1, 1.02, 3, lit=(0, 1, 2), ln=.22); wing_(HIND, 1, .90, 4, lit=(1, 2), x=-.05, ln=-.20, blade=False)
    wing_(FORE, -1, 1.12, -27, pane=(), x=-.12, ln=-.10); wing_(FORE, 1, .98, -24, pane=(), x=-.12, ln=-.10)
    thorax(1.32, True); sliv([(-19, 740, -40, 290, 9), (19, 660, 38, 170, 8.5), (-17, 470, -27, 150, 6)]); wire(918, 1082, .096, 17); pommel(1090, 1.25, 34, C_); shard(pt(0, 1094), pt(0, 1158), .080, 'x_icd', .3, 5)


show(globals()['rap_%d' % TIER]); exec("M = Matrix() if VW == 0" + AXE_.split("\nM = Matrix() if VW == 0")[1].replace("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3").replace("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'2.6,4.6'"))
