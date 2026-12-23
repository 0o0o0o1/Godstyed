# 한손무기 4 = 철퇴 "추락한 별" 1~6단계 (2026-12-23 사용자: "철퇴도 같이 하나 추가해서 만들어줘그러면 한손무기 4개야"). 견본, 게임 적용 전.
#   인터넷 사진에서 가져온 것은 공통 특징뿐: 긴 자루 끝에 여러 장의 날개 날이 둘러선 머리.   이 무기만의 꾸밈 = 머리 속에 갇힌 운석(깨진 돌 껍질 틈으로 푸른 초록빛) + 별처럼 뻗는 날 + 자루를 타고 흐르는 별똥별 꼬리
#   사용자: "한손무기인데 짧은건 안돼", "그치만 조금 가벼웠으면 좋겠어" → 자루는 길고 가늘게, 머리는 크되 속이 비치게 (처음엔 자루가 길고 머리가 작아 지팡이로 보였음 → 머리를 전체의 40%로)
#   V=<0 앞 | 1 옆 | 2 비스듬 | 3 머리 확대> blender -b --factory-startup -P one_mace.py -- <1~6> preview <out.png> [배율] [샘플]
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'one_kit.py'), encoding='utf-8').read()); W_ = 's_star'; D_ = ('x_black', 'x_trim'); S_ = 'h_stone'


def spin(a, f, *q, **k): moved(Matrix.Rotation(math.radians(a), 4, 'Z'), f, *q, **k)      # 자루를 축으로 a 도 돌려 놓기 (0 = 오른쪽, 180 = 왼쪽)
def flange(O, I, t=.085, mats=None, n=26, be=.07): edge(O, I, t, be, .03, mats or (C_, B1), n, ridge=.55, h1=.42)      # 날개 날 하나: O = 바깥 베는 선, I = 안쪽 선 (가운데에서 오른쪽으로 px)
def P_(P, k=1., cy=210, kx=None, dy=0): return [(x * (kx or k), cy + (y - cy) * k + dy) for x, y in P]
def pole(y0, y1, r, mat=None, seg=8): ring([(r * .96, z(y1)), (r, z((y0 + y1) / 2)), (r * .92, z(y0))], mat or C_, seg, ang=20)
def band(y, r, h=9, mat=None, seg=8): ring([(r * .80, z(y + h)), (r * 1.15, z(y + h * .55)), (r * 1.15, z(y - h * .55)), (r * .80, z(y - h))], mat or G_, seg, ang=14)
def grip_(y0, y1, r, k=0.): ring([(r * .94, z(y1)), (r * 1.06, z((y0 + y1) / 2 - 12)), (r * .92, z(y0))], L_, 10, ang=40); rag(y0 + 8, y1 - 8, r * .98, .036, int((y1 - y0) / 12.5), k); band(y0, r * 1.12); band(y1, r * 1.12)
def butt_(y, k=1., tail=34, mat=None): ring([(.055, z(y - 10)), (.12 * k, z(y + 4)), (.135 * k, z(y + 14)), (.05 * k, z(y + 26)), (0, z(y + tail))], mat or G_, 6, ang=12)
def meteor(c, ry, rz, seed=3, cells=11, gap=.86, glow=.80, mat=None, skip=(), core=None):      # 운석: 빛나는 속 + 어긋나게 갈라진 돌 껍질 조각들. skip = 떨어져 나간 조각
    rnd = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); C0 = V((0, 0, z(c))); D = lambda v: V((v.x * ry, v.y * ry, v.z * rz))
    J = {v.index: 1 + rnd.uniform(-.12, .12) for v in bm.verts}; bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); F = list(bm.faces); own = {}; q = []
    for i, f in enumerate(rnd.sample(F, cells)): own[f] = i; q.append(f)
    while q:
        f = q.pop(rnd.randrange(len(q)))
        for e in f.edges:
            for g_ in e.link_faces:
                if g_ not in own: own[g_] = own[f]; q.append(g_)
    for i in range(cells):
        if i in skip: continue
        fs = [f for f in F if own[f] == i]; vs = {v for f in fs for v in f.verts}; m = sum((v.co for v in vs), V((0, 0, 0))) / len(vs); up = rnd.uniform(1.0, 1.16); rim = {v for v in vs if any(own[f] != i for f in v.link_faces)}; b2 = bmesh.new(); top, low = {}, {}
        for v in vs: s_ = gap if v in rim else 1.; p = m + (v.co - m) * s_; top[v] = b2.verts.new(C0 + D(p) * J[v.index] * (up if v not in rim else up * .97)); low[v] = b2.verts.new(C0 + D(m + (v.co - m) * (s_ * .96)) * .66)
        for f in fs: b2.faces.new([top[v] for v in f.verts]); b2.faces.new([low[v] for v in reversed(f.verts)])
        for f in fs:
            for e in f.edges:
                if sum(own[g_] == i for g_ in e.link_faces) == 1: a, b_ = e.verts; b2.faces.new((top[a], top[b_], low[b_], low[a]))
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces); done(b2, mat or S_, 12)
    bm.free(); b3 = bmesh.new(); bmesh.ops.create_icosphere(b3, subdivisions=2, radius=1.)
    for v in b3.verts: v.co = C0 + D(v.co) * glow
    done(b3, core or W_, 40)
def glowline(P, w, t=.12, n=18):                                    # 날 위의 가는 빛줄기
    L = [tuple(v)[1:] for v in resample([V((0, *p)) for p in cr(P, 6)], n)]; f = lambda i: w * math.sin(PI * min(1, .05 + i / n * .95)) + .1; q = []
    for i, p in enumerate(L): a, b_ = L[max(0, i - 1)], L[min(n, i + 1)]; d = math.hypot(b_[0] - a[0], b_[1] - a[1]); q.append((p, (-(b_[1] - a[1]) / d, (b_[0] - a[0]) / d), f(i)))
    edge([(p[0] + m[0] * h, p[1] + m[1] * h) for p, m, h in q], [(p[0] - m[0] * h, p[1] - m[1] * h) for p, m, h in q], t, .006, .006, (W_, W_), n, h1=.9)
def crown(y, w, h, mat=None): ring([(w * .55, z(y)), (w, z(y - h * .18)), (w * .52, z(y - h * .42)), (w * .30, z(y - h * .70)), (0, z(y - h))], mat or B1, 4, rot=0, ang=12)      # 꼭대기 창끝


def trail(L):                                                       # 별똥별 꼬리: 머리 밑에서 자루에 바짝 붙어 내려가는 날 (술처럼 벌어지면 지팡이로 보임) [(각도, 시작 높이, 길이, 벌어짐, 폭, 빛)]
    for a, y, Lg, w, q, lit in L:
        P = [(6, y), (w * .92, y + Lg * .14), (w, y + Lg * .34), (w * .84, y + Lg * .66), (w * .70, y + Lg)]; spin(a, vane, P, q, .08, 0, (C_, B1), .28, 18, .7, 0., .04)
        if lit: spin(a, glowline, [(w * .96, y + Lg * .16), (w * 1.02, y + Lg * .36), (w * .90, y + Lg * .60), (w * .80, y + Lg * .80)], 1.5, .095, 12)
def fin_(P, t, mats, a, holes=(), bev=.036): spin(a, plate, G(P), 0, t, mats, holes=[G(h) for h in holes], bev=bev, ang=24)      # 각진 날개 판


def mac_1():                                                        # 녹슨: 쇠파이프에 용접한 날개 — 하나는 크게 떨어져 나가고 이가 빠짐, 헝겊 감은 자루
    pole(48, 1072, .098, 'gl_rustdk'); ring([(.11, z(438)), (.155, z(424)), (.155, z(400)), (.11, z(388))], 'gl_rust', 7, ang=14); ring([(.11, z(118)), (.15, z(108)), (.14, z(84)), (.06, z(56)), (0, z(50))], 'gl_rust', 7, ang=14)
    W1 = [(6, 122), (44, 146), (84, 190), (112, 236), (100, 262), (64, 312), (30, 372), (6, 392)]; W2 = [(6, 122), (40, 144), (62, 170), (52, 188), (70, 206), (60, 236), (74, 254), (48, 300), (54, 318), (26, 366), (6, 392)]
    for a, W in ((180, W1), (0, W2), (60, [(x * .94, y) for x, y in W1]), (122, W1), (238, [(x * .97, y + 3) for x, y in W1])): fin_(W, .10, 'gl_rust', a)
    rag(806, 1050, .106, .056, 18); rag(500, 546, .102, .052, 3, 1.); butt_(1080, 1.25, 42, 'gl_rust'); cloth([(6, 1046), (32, 1066), (36, 1096), (58, 1122)], .060, .05, 14, 'gl_hide')


def mac_2():                                                        # 벼린: 끝이 뾰족한 여섯 날개의 반듯한 강철 철퇴
    pole(70, 1080, .092, 'gl_dark', 10); crown(116, .15, 110, 'gl_steel'); band(436, .150, 14); band(462, .125, 7)
    for a in range(0, 360, 60): fin_([(6, 108), (30, 130), (66, 178), (122, 234), (74, 270), (40, 334), (18, 400), (6, 424)], .085, 'gl_steel', a, [[(24, 168), (52, 206), (66, 232), (50, 254), (30, 300), (20, 340), (18, 250)]], .032)
    [spin(a, vane, [(6, 464), (20, 506), (6, 580)], .080, .06, 0, ('gl_iron', 'gl_edge'), .3, 10, .9) for a in (0, 90, 180, 270)]; grip_(788, 1078, .112); butt_(1090, 1.15)


# 날개 하나 = 위 날 + 아래 날이 바늘 끝에서 만나고, 안쪽은 운석에 닿게 꽉 채움 (속이 비면 등불·지팡이로 보임)
def wing(a, w, T, c, H, ry, rz, star=1., t=.11, lit=0., mats=None, be=.075):      # T 위 끝, c 뾰족한 끝 높이, H 아래로 내려가는 길이, ry·rz 운석 크기, star 0 = 도톰한 날 ~ 1 = 별 모서리
    u = c - T; mx = lambda p, q: [(x0 * (1 - star) + x1 * star, y0 * (1 - star) + y1 * star) for (x0, y0), (x1, y1) in zip(p, q)]
    A = [(6, T)] + [(w * x, T + u * y) for x, y in mx([(.33, .15), (.60, .42), (.84, .73)], [(.17, .30), (.37, .62), (.63, .86)])] + [(w, c)]
    B = [(6, c + 2 - rz), (ry * .56, c + 6 - rz * .80), (ry * .88, c - rz * .30), (ry + (w - ry) * .32, c - 9), (w, c)]
    C = [(w, c)] + [(w * x, c + H * y) for x, y in mx([(.84, .15), (.62, .40), (.32, .74)], [(.68, .10), (.47, .31), (.27, .63)])] + [(6, c + H)]
    D_ = [(w, c), (ry + (w - ry) * .32, c + 11), (ry * .88, c + rz * .34), (ry * .56, c + 8 + rz * .80), (6, c + 12 + rz)]
    for E, S, n in ((A, B, 20), (C, D_, 24)): spin(a, edge, cr(E), cr(S), t, be, .03, mats or (C_, B1), n, 0, .5, .42)
    if lit:
        R = lambda P: [tuple(v)[1:] for v in resample([V((0, *p)) for p in cr(P, 5)], 12)]; mid = lambda P, Q, q: [(m[0] * (1 - q) + n_[0] * q, m[1] * (1 - q) + n_[1] * q) for m, n_ in zip(R(P), R(Q))]
        spin(a, glowline, mid(A, B, .50)[4:11], 1.9 * lit, t * 1.10); spin(a, glowline, mid(C, D_, .44)[2:9], 1.7 * lit, t * 1.10)


def mac_3():                                                        # 흑철: 검은 날개 여섯이 불 꺼진 검은 운석을 물고 있음, 날마다 길이가 다름
    pole(470, 1080, .098); pole(70, 476, .062); crown(92, .15, 98); [wing(a, w, 76, 246, 262, 40, 66, .35, .105) for a, w in ((180, 142), (0, 132), (60, 120), (120, 136), (240, 116), (300, 128))]; meteor(250, .42, .66, 3, 10, .93, .70, core='x_black')
    band(498, .158, 14); trail([(0, 512, 120, 17, .080, 0), (180, 508, 165, 18, .090, 0), (90, 512, 100, 16, .075, 0), (270, 512, 130, 16, .075, 0)]); grip_(788, 1078, .114); butt_(1090, 1.2, 42, C_)


def mac_4():                                                        # 균열: 돌이 갈라지며 속의 별빛이 새어 나옴, 날개 둘이 별 모서리처럼 길어짐
    pole(490, 1080, .100); pole(66, 496, .062); crown(86, .16, 106); wing(180, 176, 70, 252, 280, 48, 78, .85, .11); wing(0, 150, 72, 250, 276, 48, 78, .5, .11); [wing(a, w, 74, 250, 272, 48, 78, .5, .105) for a, w in ((60, 126), (120, 144), (240, 120), (300, 134))]; meteor(256, .50, .78, 5, 12, .90, .86)
    band(520, .164, 14); trail([(0, 534, 130, 18, .090, 0), (180, 530, 200, 20, .100, 1), (90, 534, 110, 17, .080, 0), (270, 534, 150, 17, .080, 0)]); grip_(790, 1078, .116); butt_(1090, 1.25, 44, C_)


def mac_5():                                                        # 레전더리: 여섯 날개가 모두 별 모서리로 뻗고, 갈라진 운석이 날개 사이에서 빛남
    pole(520, 1080, .102); crown(70, .175, 122); pole(56, 526, .066); wing(180, 206, 54, 262, 306, 57, 92, 1., .12, 1.); wing(0, 186, 56, 262, 302, 57, 92, 1., .12, 1.); [wing(a, w, 60, 262, 296, 57, 92, .9, .11) for a, w in ((60, 142), (120, 160), (240, 134), (300, 152))]; meteor(267, .59, .92, 7, 13, .875, .87)
    band(556, .172, 15); trail([(0, 570, 150, 20, .105, 1), (180, 566, 214, 22, .120, 1), (90, 570, 120, 19, .095, 0), (270, 570, 160, 19, .095, 0)]); grip_(796, 1076, .118); butt_(1088, 1.3, 50, C_); spin(180, vane, [(4, 1082), (18, 1106), (46, 1128)], .100, .08, 0, (C_, B1), .3, 12, .8)


def mac_6():                                                        # 데이사이드: 가장 큰 별, 날개 등마다 크기가 다른 가시가 하나씩 솟고, 껍질이 터진 큰 운석
    pole(560, 1080, .106); crown(62, .215, 136); pole(46, 566, .070); wing(180, 238, 44, 276, 342, 68, 106, 1., .13, 1.2); wing(0, 214, 46, 276, 336, 68, 106, 1., .13, 1.2); [wing(a, w, 50, 276, 328, 68, 106, .9, .12) for a, w in ((60, 164), (120, 188), (240, 156), (300, 176))]
    for a, w, q in ((180, 238, 1.), (0, 214, .82), (60, 164, .62), (120, 188, .74), (240, 156, .58), (300, 176, .70)):
        x, y = w * .37, 186; spin(a, vane, [(x - 26 * q, y + 14 * q), (x + 14 * q, y - 14 * q), (x + 42 * q, y - 50 * q), (x + 56 * q, y - 104 * q)], .20 * q, .11, 0, (C_, B1), .22, 18, .7, 0., .055)      # 날개 등에서 위로 솟는 가시
    for a, w, q in ((180, 238, .80), (0, 214, .64)): x, y = w * .47, 276 + 342 * .31; spin(a, vane, [(x - 24 * q, y - 10 * q), (x + 16 * q, y + 12 * q), (x + 40 * q, y + 48 * q), (x + 46 * q, y + 96 * q)], .18 * q, .11, 0, (C_, B1), .22, 18, .7, 0., .055)
    meteor(282, .70, 1.06, 9, 13, .885, .87); band(606, .182, 16); trail([(0, 622, 130, 22, .120, 1), (180, 618, 176, 24, .135, 1), (90, 622, 110, 21, .105, 0), (270, 622, 140, 21, .105, 0)]); grip_(804, 1074, .120); butt_(1086, 1.4, 58, C_)
    spin(180, vane, [(4, 1078), (22, 1106), (60, 1130)], .125, .09, 0, (C_, B1), .3, 12, .8); spin(0, vane, [(4, 1080), (16, 1100), (38, 1112)], .090, .08, 0, (C_, B1), .3, 12, .8)


show(globals()['mac_%d' % TIER]); exec("M = Matrix() if VW == 0" + AXE_.split("\nM = Matrix() if VW == 0")[1].replace("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3").replace("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'7.9,4.4'"))
