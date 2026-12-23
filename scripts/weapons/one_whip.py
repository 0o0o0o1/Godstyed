# 한손무기 3 = 사슬검 "호박 전갈" 1~6단계 (2026-12-23 사용자: "컨셉이 다른 한손무기 3개를 인터넷에서 사진보고 찾아서 1-6단계 다 만들어줘"). 견본, 게임 적용 전.
#   인터넷 사진에서 가져온 것은 공통 특징뿐: 마디로 나뉜 날이 줄 하나에 꿰여 채찍처럼 휨.   이 무기만의 꾸밈 = 전갈 꼬리처럼 끼워 맞춰지는 쇠 마디 + 마디 틈의 호박빛 + 끝의 휜 독침 + 집게 가드
#   사용자: "한손무기인데 짧은건 안돼", "그치만 조금 가벼웠으면 좋겠어"
#   V=<0 앞 | 1 옆 | 2 비스듬 | 3 가드 확대> blender -b --factory-startup -P one_whip.py -- <1~6> preview <out.png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'one_kit.py'), encoding='utf-8').read()); W_ = 's_amber'; D_ = ('x_black', 'x_trim')


class Line:                                                          # 날의 가운데 선 (픽셀, 아래 → 위). at(s, v) = 길이 s 자리에서 왼쪽으로 v 만큼
    def __init__(self, f, y0=866, y1=6, n=400):
        self.P = [(f(i / n), y0 + (y1 - y0) * i / n) for i in range(n + 1)]; self.S = [0.]
        for a, b in zip(self.P, self.P[1:]): self.S.append(self.S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.L = self.S[-1]
    def at(self, s, v=0.):
        s = max(0., min(self.L, s)); i = max(1, min(len(self.S) - 1, next((k for k, q in enumerate(self.S) if q >= s), len(self.S) - 1))); a, b = self.P[i - 1], self.P[i]; t = (s - self.S[i - 1]) / (self.S[i] - self.S[i - 1]); d = math.hypot(b[0] - a[0], b[1] - a[1]); tx, ty = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        return a[0] + (b[0] - a[0]) * t + ty * v, a[1] + (b[1] - a[1]) * t - tx * v
def seg_(C, s, L, w, gap=3., bl=1., br=1., t=.15, mats=None, spine=True, tw=0.):      # 마디 하나: 화살촉 모양, 아래는 V 로 파여 앞 마디의 끝을 문다. bl·br = 왼쪽·오른쪽 미늘이 뻗는 정도
    for m, b_ in ((1, bl), (-1, br)):
        E = [(-1.06 * w * b_, -.10 * L - .26 * L * (b_ - 1)), (-1.0 * w * (1 + (b_ - 1) * .35), .20 * L), (-.90 * w, .62 * L), (-.50 * w, .98 * L), (0, 1.34 * L - gap)]; S = [(0, .34 * L), (0, .50 * L), (0, .74 * L), (0, 1.02 * L), (0, 1.34 * L - gap)]
        f = lambda P: [C.at(s + u, -m * v + tw * u) for v, u in P]; edge(f(E), f(S), t * .72, .120 * w / 26, .01, mats or (C_, B1), 13, ridge=.80, h1=.40)
    if spine: edge([C.at(s + u, .18 * w * q) for u, q in ((.40 * L, .2), (.55 * L, 1), (.9 * L, .7), (1.22 * L, 0))], [C.at(s + u, -.18 * w * q) for u, q in ((.40 * L, .2), (.55 * L, 1), (.9 * L, .7), (1.22 * L, 0))], t * .94, .02, .02, (G_, G_), 9, h1=.7)
def cord(C, a, b_, w=3.2, t=.06, mat=None, n=46): f = lambda i: w * min(1, 6 * (n - i) / n + .12) * (.82 + .18 * math.sin(i * 2.1)); edge([C.at(a + (b_ - a) * i / n, f(i)) for i in range(n + 1)], [C.at(a + (b_ - a) * i / n, -f(i)) for i in range(n + 1)], t, .01, .01, (mat or 'gl_dark',) * 2, n, h1=.8)      # 마디를 꿰는 줄
def leak(C, s, L, w, gap, t, i=0):                                  # 마디 틈에서 새는 빛: V 홈을 따라 실처럼 얇게, 마디마다·좌우로 길이와 굵기가 다름 (똑같은 화살표가 되풀이되면 표지판처럼 보임)
    for m in (1, -1):
        e = (.56 + .40 * math.sin(i * 2.3 + m * 1.1) ** 2) * w; g_ = gap * (.34 + .26 * math.sin(i * 1.7 + m * .9) ** 2); q = lambda v: .34 * L * (1 - v / w * .98); P = [(e * a, a) for a in (0, .3, .65, 1)]
        edge([C.at(s + q(v) + .8, m * max(.1, v)) for v, a in P], [C.at(s + q(v) + .8 - g_ * (1 - a) ** .7 - .15, m * max(.1, v)) for v, a in P], t, .006, .006, (W_, W_), 8, h1=.9)
def tail(C, n, L0, L1, w0, w1, gap, bl=None, br=None, t=.15, mats=None, s0=4., skip=(), tw=None, spine=True, lit=0):      # 마디 n 개를 아래에서 위로. 돌려주는 값 = 끝 자리
    s = s0
    for i in range(n):
        u = i / max(1, n - 1); L = L0 + (L1 - L0) * u
        if i not in skip: seg_(C, s, L, w0 + (w1 - w0) * u ** .85, gap, (bl or {}).get(i, 1.), (br or {}).get(i, 1.), t * (1 - .25 * u), mats, spine, (tw or {}).get(i, 0.))
        if 0 < i <= lit: leak(C, s, L, w0 + (w1 - w0) * u ** .85, gap, t * .66, i)
        s += L
    return s
def sting(P, w, t=.13, mats=None): vane(P, w, t, 0, mats or (C_, B1), pk=.20, n=22, root=.62, be=.075)      # 끝의 휜 독침
def pincer(m, k=1., rot=0., x=0., lit=False, cy=884):               # 전갈 집게: 각진 팔 + 낫처럼 가는 큰 날 + 마주 보는 짧은 날. 통통하면 가재 집게처럼 보임 → 날씬하게, 팔꿈치는 뾰족하게
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); f = lambda P: [(m * k * (px * c - py * s), cy + k * (px * s + py * c)) for px, py in P]; k0 = len(K.OBJ)
    edge(f([(2, -9), (40, -13), (74, -33), (92, -62)]), f([(2, 9), (46, 6), (96, -12), (138, -8)][:3] + [(92, -62)]), .15, .03, .03, (C_, G_), 12)      # 팔
    vane(f([(94, 2), (98, -30), (92, -78), (100, -140), (134, -208), (182, -262)]), .185 * k, .15, 0, (C_, B1), pk=.24, n=24, root=.12, be=.055)      # 큰 날: 팔꿈치에서 뾰족하게 나와 위로 휘어 바깥으로
    vane(f([(92, -36), (120, -58), (152, -92), (166, -140), (160, -176)]), .125 * k, .13, 0, (C_, B1), pk=.30, n=18, root=.40, be=.045)      # 마주 보는 날
    vane(f([(100, -20), (126, -24), (158, -44)]), .070 * k, .10, 0, D_, pk=.3, n=10, root=.6)      # 팔꿈치 가시
    if lit: q = f([(98, -46), (96, -84), (102, -128), (122, -174)]); L = [tuple(v)[1:] for v in resample([V((0, *p)) for p in cr(q, 5)], 14)]; w = lambda i: 2.2 * k * math.sin(PI * min(1, .06 + i / 14 * .94)) + .1; edge([(px - w(i), py) for i, (px, py) in enumerate(L)], [(px + w(i), py) for i, (px, py) in enumerate(L)], .175, .008, .008, (W_, W_), 14, h1=.9)
    for o in K.OBJ[k0:]:
        for v in o[0].data.vertices: v.co.x += x + .05 * (abs(v.co.y) / 1.5) ** 1.4 * (1 if x >= 0 else -1)
def hilt(y0, y1, r, bands=2, wrap=None):                            # 자루: 겹쳐진 쇠 마디(목) + 감은 가죽 + 끝마디
    ring([(r * .96, z(y1)), (r * 1.06, z((y0 + y1) / 2)), (r * .94, z(y0))], wrap or L_, 10, ang=40); h = 15
    for i in range(bands): y = y0 - 4 + i * h; ring([(r * 1.0, z(y + h + 2)), (r * (1.52 - .10 * i), z(y + h - 3)), (r * 1.22, z(y))], G_ if i % 2 else C_, 8, rot=PI / 8, ang=14)
    rag(y0 + bands * h + 4, y1 - 8, r * .96, .034, int((y1 - y0 - bands * h) / 11.), 1.)
def heart(k=1., lit=False, y=876):                                  # 집게와 꼬리가 붙는 몸통 마디
    ring([(.085, z(y + 36 * k)), (.13 * k, z(y + 24 * k)), (.19 * k, z(y + 14 * k)), (.25 * k, z(y - 4 * k)), (.18 * k, z(y - 22 * k)), (.08, z(y - 34 * k))], C_, 8, .80, ang=14)
    for s_ in (1, -1): shard(pt(0, y + 16 * k, s_ * .205 * k), pt(0, y - 34 * k, s_ * .200 * k), .060 * k, W_ if lit else G_, .42, 4, .8)
def spur(P, w, mats=None, x=0.): vane(P, w, .10, x, mats or D_, pk=.3, n=12, root=.8)


def whp_1():                                                        # 녹슨: 마디 하나가 빠져 줄이 드러나고 끝마디는 부러짐, 쇠막대 가드
    C = Line(lambda u: 7 * math.sin(u * 5.2) * u); R = ('gl_rust', 'gl_rustdk'); cord(C, 0, 700, 3.4, .07, 'gl_dark'); tail(C, 9, 84, 70, 24, 16, 5, {2: 1.25, 6: 1.3}, {4: 1.3}, .13, R, skip=(5,), tw={4: .05, 6: -.08, 8: .06}, spine=False)
    x0, y0 = C.at(690); plate(G([(x0 - 13, y0 + 6), (x0 - 12, y0 - 30), (x0 - 4, y0 - 44), (x0 + 1, y0 - 78), (x0 + 6, y0 - 62), (x0 + 12, y0 - 50), (x0 + 13, y0 + 4), (x0, y0 - 14)]), 0, .10, 'gl_rust', bev=.03, ang=24)
    plate(G([(-70, 870), (-30, 862), (34, 863), (62, 858), (58, 872), (30, 880), (-36, 880), (-66, 882)]), 0, .24, 'gl_rustdk', bev=.045, ang=22); ring([(.085, z(1096)), (.095, z(990)), (.085, z(880))], 'gl_rustdk', 8, ang=30); rag(900, 1050, .090, .052, 13); ring([(.09, z(1086)), (.125, z(1094)), (.12, z(1112)), (0, z(1128))], 'gl_rust', 7, ang=16); cloth([(-6, 1052), (-30, 1070), (-34, 1100), (-54, 1122)], .055, .05, 14, 'gl_hide')


def whp_2():                                                        # 벼린: 빈틈없이 맞물린 강철 마디
    C = Line(lambda u: 0.); cord(C, 0, 800); s = tail(C, 9, 84, 70, 25, 17, 3, t=.14, mats=('gl_steel', 'gl_edge')); sting([C.at(s - 2), C.at(s + 60), C.at(C.L)], .165, .12, ('gl_steel', 'gl_edge')); [spur([(m * 8, 872), (m * 52, 868), (m * 92, 850)], .105, ('gl_iron', 'gl_edge')) for m in (-1, 1)]
    ring([(.11, z(888)), (.19, z(882)), (.20, z(868)), (.12, z(856))], G_, 8, rot=PI / 8, ang=14); hilt(898, 1088, .092, 1); ring([(.09, z(1086)), (.125, z(1094)), (.12, z(1110)), (0, z(1130))], G_, 6, ang=12)


def whp_3():                                                        # 흑철: 검은 마디에 창백한 날, 군데군데 길게 뻗은 미늘, 살짝 굽은 꼬리
    C = Line(lambda u: 12 * math.sin(u * 5.0) * u); cord(C, 0, 800); s = tail(C, 9, 88, 68, 27, 17, 5, {1: 1.35, 4: 1.45, 7: 1.3}, {3: 1.4, 6: 1.35}); a = [C.at(s - 2), C.at(s + 60)]; sting(a + [(a[1][0] - 9, 62), (-40, 8)], .185)
    pincer(-1, .60, 4); pincer(1, .50, 10); heart(.84); hilt(900, 1088, .094, 2); ring([(.09, z(1086)), (.13, z(1094)), (.12, z(1108)), (0, z(1132))], C_, 6, ang=12)


def whp_4():                                                        # 균열: 아래쪽 마디 틈에서만 호박빛, 집게가 벌어지기 시작
    C = Line(lambda u: 20 * math.sin(u * 5.2) * u); cord(C, 0, 800); s = tail(C, 9, 88, 68, 28, 17, 9, {1: 1.4, 4: 1.55, 7: 1.35}, {2: 1.3, 5: 1.5}, lit=4); a = [C.at(s - 2), C.at(s + 58)]; sting(a + [(a[1][0] - 12, 56), (-54, 4)], .200)
    pincer(-1, .82, 0, lit=True); pincer(1, .66, 6); heart(1., True); hilt(904, 1086, .096, 2); spur([(0, 1096), (-10, 1116), (-34, 1132)], .10, (C_, G_)); ring([(.09, z(1084)), (.13, z(1092)), (.11, z(1106)), (0, z(1118))], C_, 6, ang=12)


def whp_5():                                                        # 레전더리: 꼬리가 S 자로 휘고 모든 틈이 빛남, 끝은 낫처럼 굽은 독침
    C = Line(lambda u: 36 * math.sin(u * 5.3) * u ** .9, y1=40); cord(C, 0, C.L * .97); s = tail(C, 9, 92, 66, 31, 19, 11, {1: 1.45, 4: 1.65, 7: 1.4}, {2: 1.35, 5: 1.6, 8: 1.35}, .16, lit=9); a = [C.at(s - 2), C.at(s + 46)]; sting(a + [(a[1][0] - 10, 58), (-66, 4), (-112, -26)], .250, .15)
    pincer(-1, 1.10, -4, lit=True); pincer(1, .90, 2, lit=True); heart(1.2, True); [spur([(m * 14, 888), (m * 48, 906), (m * 60, 948)], .080, (C_, G_), .05) for m in (-1, 1)]; hilt(910, 1084, .098, 3); ring([(.09, z(1082)), (.135, z(1090)), (.11, z(1106)), (0, z(1116))], C_, 6, ang=12); spur([(2, 1092), (-12, 1120), (-48, 1134)], .13, (C_, B1))


def whp_6():                                                        # 데이사이드: 더 크게 굽이치는 꼬리, 길게 뻗은 미늘, 둘로 갈라진 빛나는 독침, 큰 집게와 다리
    C = Line(lambda u: 68 * math.sin(u * 5.6) * u ** .8, y1=66); cord(C, 0, C.L * .97); s = tail(C, 9, 96, 68, 38, 23, 13, {0: 1.2, 2: 1.75, 4: 2.15, 6: 1.3, 7: 1.95}, {1: 1.6, 3: 1.25, 5: 2.15, 8: 1.7}, .18, lit=9); a = [C.at(s - 2), C.at(s + 36)]
    P = a + [(a[1][0] - 6, 50), (a[1][0] - 62, -22), (a[1][0] - 138, -70)]; sting(P, .270, .16); sting([(a[1][0] + 8, a[1][1] + 16), (a[1][0] + 42, 62), (a[1][0] + 42, 2), (a[1][0] + 8, -56)], .135, .12)
    L = [tuple(v)[1:] for v in resample([V((0, *p)) for p in cr(P, 6)], 24)][3:19]; w = lambda i: 2.6 * math.sin(PI * min(1, .05 + i / 15 * .95)) + .1; edge([(px - w(i), py) for i, (px, py) in enumerate(L)], [(px + w(i), py) for i, (px, py) in enumerate(L)], .185, .008, .008, (W_, W_), 16, h1=.9)
    pincer(-1, 1.50, -10, lit=True); pincer(1, 1.24, -4, lit=True); heart(1.45, True)
    for m in (-1, 1): spur([(m * 16, 886), (m * 74, 896), (m * 104, 936), (m * 104, 990)], .105, (C_, B1), .06); spur([(m * 14, 894), (m * 44, 914), (m * 54, 962)], .080, (C_, G_), -.07)
    hilt(916, 1082, .100, 3); ring([(.09, z(1080)), (.14, z(1088)), (.11, z(1104)), (0, z(1114))], C_, 6, ang=12); spur([(2, 1090), (-14, 1122), (-62, 1140)], .16, (C_, B1)); spur([(0, 1092), (14, 1112), (38, 1118)], .09, (C_, G_))


show(globals()['whp_%d' % TIER]); exec("M = Matrix() if VW == 0" + AXE_.split("\nM = Matrix() if VW == 0")[1].replace("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3").replace("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'2.6,4.6'"))
