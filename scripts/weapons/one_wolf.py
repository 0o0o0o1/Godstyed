# 한손 새 안 B "늑대 갈기": 검은 늑대가 칼을 물고, 갈기가 가드와 칼등을 덮음. 날은 하얗게 드러남.  기준 = 인터넷 다크 판타지 칼 사진 (늑대 머리 + 갈기 + 흰 날). 견본, 게임 적용 전
#   V=<0 앞 | 1 옆 | 2 비스듬 | 3 확대> blender -b --factory-startup -P one_wolf.py -- <1~6> preview <out.png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'one_kit.py'), encoding='utf-8').read()); exec(open(os.path.join(HERE, 'sculpt.py'), encoding='utf-8').read())
CX = [(0, 108), (80, 82), (180, 54), (300, 28), (430, 10), (560, 1), (700, -2), (850, 0), (950, 4), (1050, 14), (1132, 28)]
def cx(y): return lerp(CX, y)
def bend(k0):                                                       # 곧게 만든 것을 칼 휨에 맞춰 옆으로 옮김
    for o in K.OBJ[k0:]:
        for v in o[0].data.vertices: v.co.y += cx(1132 - v.co.z * 100) / 100
def lock(P, N_, w, t, mat='w_fur', n=13, r0=.50, pk=.34):           # 갈기 한 뭉치: 가운데가 솟고 결이 둘 파인 털, 끝은 바늘처럼. P = (앞뒤, 옆, 높이) 점들, N_ = 바깥 방향
    Q = resample([P3(p) for p in cr([tuple(p) for p in P], 5)], n); N0 = V(N_).normalized(); bm = bmesh.new(); R = []
    for i, q in enumerate(Q):
        T = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); b = T.cross(N0); b = b.normalized() if b.length > .05 else Y; m = b.cross(T).normalized(); u = i / n; k = (r0 + (1 - r0) * math.sin(PI / 2 * min(1, u / pk))) if u < pk else max(.004, 1 - ((u - pk) / (1 - pk)) ** 1.15); W = w / 100 * k; H = t / 100 * k ** .75; R.append([bm.verts.new(q + b * W * a + m * H * h) for a, h in ((-1, 0), (-.68, .72), (-.36, .34), (0, 1.), (.36, .34), (.68, .72), (1, 0), (0, -.35))])
    for a, b in zip(R, R[1:]):
        for k in range(8): bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return mesh_(bm, mat, 42)
def ball(c, r, rot=0., mat='w_fur'):                                 # 둥근 덩어리 (앞뒤, 옆, 높이 반지름), rot = 앞에서 본 기울기
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1, matrix=Matrix.Translation(P3(c)) @ Matrix.Rotation(rad(rot), 4, 'X') @ Matrix.Diagonal((r[0] / 100, r[1] / 100, r[2] / 100, 1))); return mesh_(bm, mat, 80)
def carve(o, P, r, dep):                                            # 앞뒤 면에 줄을 파거나(+) 돋움(-): P = (옆, 높이) 점들
    Q = np.asarray([(p[0], p[1]) for p in cr(P, 6)]); C = np.asarray([(v.co.y * 100, 1132 - v.co.z * 100) for v in o.data.vertices]); D = np.full(len(C), 1e9)
    for a, b in zip(Q, Q[1:]): d = b - a; u = np.clip(((C - a) @ d) / max(1e-9, d @ d), 0, 1); D = np.minimum(D, np.hypot(*(C - a - u[:, None] * d).T))
    for v, k in zip(o.data.vertices, np.exp(-(D / r) ** 2)):
        if k > .02: v.co.x -= math.copysign(min(dep * k / 100, abs(v.co.x) * .8), v.co.x)


def sabre(we, ws, wav, th=8., edge_='w_edge', back='x_black', face='w_face', chips=(), tip=0, yb=880, hm=.10, E_=None):      # 외날 칼: 어두운 몸 + 물결선에서 비스듬히 갈려 내려간 넓은 흰 날. chips = (높이, 길이, 깊이, 'n' 톱니 | 'c' 이 빠짐)
    E = E_ or smp([(ws * .55, tip), (ws * .16, tip + 24), (-we * .30, tip + 66), (-we * .70, tip + 118), (-we * .96, tip + 184), (-we * 1.03, tip + 262), (-we * .98, 420), (-we * .90, 560), (-we * .86, 700), (-we * .84, 800), (-we * .66, yb)], 7)
    S = smp([(ws * .55, tip), (ws * .74, tip + 40), (ws * .92, tip + 130), (ws, tip + 260), (ws, 500), (ws, 700), (ws * .7, yb)], 7); ex = lambda y, q=[(b, a) for a, b in E]: lerp(q, y)
    if chips: E = [(x + sum((cd * max(0, 1 - (y - cy) / cw) if y >= cy else 0) if t == 'n' else cd * max(0, 1 - abs(y - cy) / cw) ** 1.3 for cy, cw, cd, t in chips), y) for x, y in dense(E, 3)[:-1] if y <= yb]; E = [p for i, p in enumerate(E) if i == 0 or p[1] > E[i - 1][1]]
    k0 = len(K.OBJ); T = lambda y: th * min(1, .22 + (y - tip) / 190)
    if not edge_: relief(E + S[::-1][:-1], lambda x, y, d: T(y) * min(1, d / 13) ** .7, back, 5.)
    else:
        sx = lambda y, q=[(b, a) for a, b in S]: lerp(q, y); y1 = tip + 30
        hx = lambda y: min(sx(y) - 1.5 * min(1, (y - y1) / 40), lerp([(y1, sx(y1)), (tip + 60, ws * .52), (tip + 120, ws * .10), (tip + 190, -we * hm * .7), (tip + 300, -we * hm), (600, -we * hm), (900, -we * .05)], y) + wav * (nz(y * .016, 3.1) * 1.3 + .7 * nz(y * .043, 6.)) * max(0, min(1, (y - tip - 60) / 120))); H = [(hx(y), y) for y in np.arange(y1, yb - 4, 6)]; F_ = [p for p in E if tip + 4 < p[1] < yb - 6]
        G = [(min(a, sx(b) - 1.2), b) for a, b in edge_in([(ws * .55, tip)] + F_, lambda y: 8.5 * min(1, (y - tip) / 90) + .6)]; gx = lambda y, q=[(b, a) for a, b in G]: lerp(q, y)      # 갈아 낸 밝은 날 끝 띠 + 그 안쪽의 어두운 결 있는 면
        hs = lambda x, y, d=0: .12 + T(y) * .46 * max(0, min(1, (x - ex2(y)) / max(2, gx(y) - ex2(y)))); ex2 = lambda y, q=sorted((b, a) for a, b in E): lerp(q, y); relief([(ws * .55, tip)] + F_ + [(a, b) for a, b in G[::-1]][:-1], hs, edge_, 3., rim=hs)
        hf_ = lambda x, y, d=0: .12 + T(y) * (.46 + .48 * max(0, min(1, (x - gx(y)) / max(5, hx(y) - gx(y))))); relief(G[1:] + [(min(a + 9, sx(b) - .4), b) for a, b in H[::-1]] + [p for p in S[::-1] if tip + 6 < p[1] < y1], hf_, face, 3.6, rim=hf_)
        relief(H + [p for p in S[::-1][:-1] if p[1] > y1 + 3], lambda x, y, d: T(y) * min(1, d / 5.5) ** .6, back, 4.5)
    bend(k0)
def grip_(y0, y1, r, turns=5., mat='x_hide'):                         # 가죽끈을 비스듬히 겹쳐 감은 자루
    ring([(r * .9 / 100, z(y1)), (r / 100, z((y0 + y1) / 2)), (r * .9 / 100, z(y0))], mat, 14, ang=60); n = int(16 * turns)
    for ph in (0, PI): root([((r - 1.4) * math.cos(ph + 2 * PI * i / 16), (r - 1.4) * math.sin(ph + 2 * PI * i / 16), y0 + (y1 - y0) * i / n) for i in range(n + 1)], 5.6, mat, seg=8, n=n, tip=(.8, .8), rough=.08)
def cuff(y, r, h, mat='w_fur'): ring([(r * .86 / 100, z(y + h / 2)), (r * 1.10 / 100, z(y + h * .30)), (r * 1.16 / 100, z(y)), (r * 1.10 / 100, z(y - h * .30)), (r * .86 / 100, z(y - h / 2))], mat, 12, ang=30)


def mane(env, rows, per, L, w, seed=2, lift=(3, 10), gap=None, wave=.13):      # env = [(높이, 가운데, 옆 반지름, 앞뒤 반지름)]: 비늘처럼 겹친 갈기. 뿌리는 칼끝 쪽, 끝은 자루 쪽
    R = random.Random(seed); c_ = lambda y, j: lerp([(q[0], q[j]) for q in env], y); y0, y1 = env[0][0], env[-1][0]
    root([(0, c_(y, 1), y) for y in np.linspace(y0, y1, 9)], lambda u: c_(y0 + (y1 - y0) * u, 2) * .80, 'w_fur', seg=16, tip=(1., 1.), rough=.05)
    b = K.OBJ[-1][0]; [setattr(v.co, 'x', v.co.x * c_(1132 - v.co.z * 100, 3) / max(1, c_(1132 - v.co.z * 100, 2))) for v in b.data.vertices]
    for r in range(rows):
        yr = y0 + (y1 - y0) * (r / rows) ** .92
        for i in range(per):
            a = 2 * PI * (i + .5 * (r % 2) + R.uniform(-.22, .22)) / per; y = yr + R.uniform(-9, 9); l = L * R.uniform(.72, 1.25) * (1. - .25 * r / rows)
            if gap and gap(math.sin(a), math.cos(a), y): continue
            P = []; sw = R.uniform(-.22, .22); ph = R.uniform(0, 6)
            for u in (0, .2, .4, .6, .8, 1.): yy = y + l * u; k = min(yy, y1 + 26); f = lift[0] * u + lift[1] * u ** 2.6 * (1 + .9 * abs(math.sin(a))); aa = a + sw * u + wave * math.sin(u * 5.2 + ph) * min(1, u * 2); P.append(((c_(k, 3) * .86 + f * .55) * math.cos(aa), c_(k, 1) + (c_(k, 2) * .86 + f * 1.3) * math.sin(aa), yy))
            lock(P, (math.cos(a) * 1.0, math.sin(a), 0.), w * R.uniform(.75, 1.25), w * .55)
def wisps(L, seed=4, m='w_fur', vox=.0115):                                      # 칼등을 타고 칼끝 쪽으로 타오르는 털 뭉치: L = [(뿌리 높이, 길이, 뿌리 옆, 끝 옆, 폭)]
    R = random.Random(seed); k0 = len(K.OBJ)
    for y, l, xa, xb, w in L:
        for s in (1, -1): b = (xb - xa); q = R.uniform(-2, 2); lock([(s * 6.5, xa - b * .10, y), (s * 9.5, xa - b * .22 + q, y - l * .26), (s * 10., xa + b * .02 - q, y - l * .52), (s * 7.5, xa + b * .42, y - l * .78), (s * 2.0, xb, y - l)], (s, 0, 0), w, 7.5, m, r0=.7, pk=.30)
    if vox: fuse([q[0] for q in K.OBJ[k0:]], vox, m, 1)
def gs(x, y, P, r):                                                 # 줄 P 에 가까울수록 1 (조각 얼굴의 솟음·파임)
    d = 1e9
    for a, b in zip(P, P[1:]) if len(P) > 1 else [(P[0], P[0])]: vx, vy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / ((vx * vx + vy * vy) or 1))); d = min(d, math.hypot(x - a[0] - vx * t, y - a[1] - vy * t))
    return math.exp(-(d / r) ** 2)


def head(nose=560, off=4, k=1.22, eye='w_eye', gape=9., ear=1., tilt=14., only='face', teeth='w_edge', seed=7, fat=1.):      # 옆얼굴 늑대. (u, v) = 코끝에서 뒤로, 콧등 쪽으로.  nose = 코끝 높이, tilt = 주둥이를 칼등 쪽으로 내민 각, gape = 턱을 벌린 각
    ct, st = math.cos(rad(tilt)), math.sin(rad(tilt)); yc = nose + 110 * k * ct
    def X_(u, v): return (off + (v * ct - (u - 110) * st) * k, yc + ((u - 110) * ct + v * st) * k)
    def UV(x, y): a, b = (x - off) / k, (y - yc) / k; return 110 + b * ct - a * st, a * ct + b * st
    top = [(0, 2), (-1, 8), (4, 13), (12, 12.5), (30, 14.5), (44, 17), (52, 22.5), (59, 27), (70, 31), (84, 35), (100, 38), (118, 38), (138, 32)]; bot = [(138, -34), (114, -38), (96, -36), (82, -33), (70, -26), (61, -18), (54, -11), (44, -9), (34, -11.5), (22, -9), (12, -10.5), (5, -7.5), (0, -3)]
    Tm = [(0, 9.5), (8, 13), (30, 14.5), (46, 17.5), (60, 23), (90, 27), (138, 24)]
    def hu(x, y, d):
        u, v = UV(x, y); g_ = lambda P, r: gs(u, v, P, r); h = lerp(Tm, u) * min(1, (d / k + .8) / 11) ** .52; h += 7.5 * g_([(40, 15.5), (51, 20), (66, 21.5), (80, 25)], 4.0) - 9.5 * g_([(57, 12.8)], 5.4) + 5.5 * g_([(45, 4), (58, 3.5), (78, 0)], 5.0) - 3.8 * g_([(46, 9), (28, 5.5), (13, 4)], 2.4) + 3.0 * g_([(8, -4), (24, -4.5), (46, -5)], 2.6) + 3 * g_([(4, 9), (9, 11)], 3.6) - 6 * g_([(3, 5.5), (6, 3.8)], 1.7) - 4.5 * g_([(66, -8), (74, 4)], 4)
        for a, b in (((15, 9.5), (19, 2)), ((21.5, 11), (26, 2)), ((28.5, 12), (33.5, 2)), ((36, 13), (41, 4))): h -= 3.2 * g_([a, b], 1.5)
        return max(1.5, h) * k
    if only == 'face': relief([X_(*p) for p in smp(top, 4)] + [X_(*p) for p in smp(bot, 4)], hu, 'w_fur', 1.9, rim=1.)
    ca, sa = math.cos(rad(gape)), math.sin(rad(gape)); J_ = lambda u, v: X_(62 + (u - 62) * ca - (v + 18) * sa, -18 + (v + 18) * ca + (u - 62) * sa)      # 아래턱: 턱관절 (62, -18) 둘레로 벌림
    if only == 'face': jaw = [(58, -12), (46, -14.5), (34, -17), (20, -19), (11, -19.5), (6, -24), (11, -31), (26, -33.5), (42, -34), (58, -35), (74, -36), (88, -33), (80, -18), (68, -11)]; relief([J_(*p) for p in smp(jaw + jaw[:1], 4)[:-1]], lambda x, y, d: (13.5 * min(1, (d / k + .8) / 7) ** .5) * k, 'w_fur', 2.1, rim=1.)
    R = random.Random(seed)
    for s in (1, -1):
        for u0, v0, l, w, dv in () if only != 'face' else ((12, -28, 34, 5, -9), (26, -31, 44, 6, -12), (42, -32, 46, 6.5, -11), (34, -25, 40, 5, -4)): lock([(s * 7 * k, *J_(u0, v0)), (s * 12.5 * k, *J_(u0 + l * .35, v0 + dv * .4)), (s * 13 * k, *J_(u0 + l * .7, v0 + dv * .7)), (s * 9 * k, *J_(u0 + l, v0 + dv * 1.4))], (s, -.3, 0), w * k, 5 * k, r0=.35)      # 턱 밑 털
        if only == 'face' and ear: q = lambda x, P: [(s * a * k, *X_(b, c)) for a, (b, c) in zip(x, P)]; lock(q((12, 21, 23, 17), [(72, 12), (84, 28), (95, 46 * ear), (110, 66 * ear)]), (s, .25, 0), 21 * k, 9 * k, r0=.35, pk=.26); lock(q((20, 28, 27.5, 21), [(82, 25), (90, 36), (98, 48 * ear), (108, 60 * ear)]), (s, .25, 0), 11 * k, 3.5 * k, 'x_black', r0=.5, pk=.3)
        for (a, b, c), r, f in () if only != 'face' else (([(12, -4), (14, -14), (18.5, -25)], 3.4, X_), ([(6.5, -4), (7.5, -8), (9, -12.5)], 1.8, X_), ([(26, -5), (27.5, -11), (30, -16)], 2.3, X_), ([(35, -6), (36, -11), (38.5, -15)], 2.0, X_), ([(44, -6), (45, -10), (47, -13)], 1.7, X_), ([(9.5, -23), (7.5, -14), (8.8, -5)], 3.0, J_), ([(21, -21), (21, -16), (22.5, -11.5)], 2.0, J_), ([(31, -20), (31, -14), (32.5, -10)], 1.8, J_), ([(41, -18), (41, -13), (42.5, -9.5)], 1.6, J_)): root([(s * 7.5 * k, *f(*a)), (s * 10 * k, *f(*b)), (s * 9.2 * k, *f(*c))], lambda v, r=r: r * k * (1 - v) ** .9 + .15, teeth, seg=8, tip=(1., 1.), rough=0.)
        if only == 'face' and eye: ey = [(49.5, 10.5), (53, 14.6), (59, 17.2), (66, 17.6), (62, 13), (56, 10.4)]; bm = bmesh.new(); q = [bm.verts.new(P3((s * 15.0 * k, *X_(*p)))) for p in ey]; m_ = bm.verts.new(P3((s * 19.5 * k, *X_(58, 13.8)))); [bm.faces.new((q[i], q[(i + 1) % 6], m_)) for i in range(6)]; mesh_(bm, eye, 70)
        if only == 'tuft':                                                  # 이마·볼에서 뒤로 눕는 짧은 털
            for u0, v0, l, w, dv in [(67, 30, 40, 5, 8), (71, 23, 62, 6.5, 4), (70, 15, 44, 5, 2), (75, 9, 70, 7, 1), (71, 1, 42, 5, -1), (72, -7, 66, 6.5, -3), (65, -13, 40, 5, -5), (66, -21, 64, 7, -9), (71, -29, 48, 6, -12), (84, 34, 60, 7, 10), (86, 19, 58, 6, 3), (90, 4, 72, 7.5, 0), (88, -13, 56, 6, -5), (90, -25, 74, 7.5, -10), (92, -35, 54, 6, -13), (100, 28, 60, 7, 6), (104, 12, 70, 7, 2), (106, -4, 58, 6.5, -2), (104, -19, 66, 7, -7)]:
                hh = lerp(Tm, u0) * min(1, (min(38 - abs(v0), 20) + 2) / 11) ** .52; a = R.uniform(-2.5, 2.5); lock([(s * (hh - 4.5) * k, *X_(u0 - 4, v0)), (s * (hh + 2.5) * k, *X_(u0 + l * .3, v0 + dv * .3 + a)), (s * (hh + 3.5) * k, *X_(u0 + l * .65, v0 + dv * .8 - a)), (s * (hh + 1.) * k, *X_(u0 + l, v0 + dv * 1.6))], (s, dv * .03, 0), w * k * .92, 5.5 * k, r0=.35, pk=.36)


M5 = [(676, 2, 44, 25), (724, 0, 56, 29), (786, -2, 52, 27), (846, -1, 34, 21), (893, 0, 19, 15), (925, 0, 13, 12)]
def body(env, rows, per, L, w, hd=None, lift=(4, 13), seed=2, vox=.0125):                 # 갈기 + 볼 털을 한 덩어리로 녹이고, 얼굴은 따로 또렷하게
    k0 = len(K.OBJ); mane(env, rows, per, L, w, seed, lift)
    if hd: head(only='tuft', **hd)
    fuse([q[0] for q in K.OBJ[k0:]], vox, 'w_fur', 1)
    if hd: head(**hd)
def tail(n=2, per=6, L=44, w=10, r=16):                              # 자루 끝 털 뭉치
    cuff(936, 15, 16); grip_(944, 1066, 11.5); cuff(1074, 14.5, 14); o0 = len(K.OBJ); mane([(1078, 0, 12, 12), (1096, 0, r, r * .9), (1112, 0, 8, 8)], n, per, L, w, seed=9, lift=(2, 6)); fuse([q[0] for q in K.OBJ[o0:]], .0135, 'w_fur', 1)
def claw(P, r, mat='w_fur', fl=.8): root(P, lambda u: r * (1 - u) ** .8 + .25, mat, seg=12, tip=(1., 1.), rough=.05, flat=fl)
def wolf_1():                                                       # 녹슨: 버려진 외날 칼, 찢어진 가죽 자루, 부러진 발톱 하나
    wmat.GL.update(ns=1.2, bare=.05); sabre(33, 23, 0, 7.5, None, 'gl_rust', chips=[(238, 20, 7, 'c'), (262, 9, 4, 'c'), (470, 30, 9, 'c'), (690, 13, 5, 'c')], yb=905); k0 = len(K.OBJ)
    cuff(900, 20, 26, 'gl_rust'); claw([(0, -14, 900), (0, -30, 892), (0, -41, 868), (0, -40, 838)], 9, 'gl_rust'); claw([(0, 14, 902), (0, 25, 900), (0, 31, 894)], 9, 'gl_rust')
    ring([(.09, z(1070)), (.105, z(1000)), (.09, z(912))], 'x_hide', 12, ang=60); grip_(930, 1040, 10.5, 4.2); cuff(1078, 13, 24, 'gl_rust'); bend(k0)
def wolf_2():                                                       # 벼린: 짧은 털 깃과 위로 솟은 송곳니 한 쌍
    sabre(38, 23, 3., hm=.42, chips=[(250, 26, 5, 'n')]); k0 = len(K.OBJ)
    body([(812, 0, 30, 19), (846, 0, 33, 21), (890, 0, 21, 16), (925, 0, 13, 12)], 4, 11, 72, 10, lift=(3, 9))
    for x, sg, h, r in ((-24, -1, 86, 9), (22, 1, 62, 7.5)): claw([(0, x * .7, 836), (0, x + sg * 14, 822), (0, x + sg * 21, 836 - h * .55), (0, x + sg * 12, 836 - h)], r, 'w_edge')
    tail(1, 6, 34, 8, 13); bend(k0)
def wolf_3():                                                       # 흑철: 갈기가 칼밑을 덮고 칼등을 타고 오르기 시작, 발톱 셋이 날을 움켜쥠
    sabre(41, 24, 4., hm=.42, chips=[(226, 26, 7, 'n')]); k0 = len(K.OBJ)
    body([(742, 4, 36, 21), (784, 0, 46, 25), (836, -1, 38, 22), (890, 0, 20, 16), (925, 0, 13, 12)], 6, 12, 92, 11.5, lift=(4, 12))
    for s in (1, -1):
        for x, y, l, r in ((-27, 776, 96, 8.5), (-6, 770, 120, 9.5), (15, 776, 88, 8)): claw([(s * 18, x, y), (s * 23, x - 2, y - l * .34), (s * 18, x - 7, y - l * .72), (s * 9, x - 15, y - l)], r, 'w_edge')
    wisps([(752, 150, 22, 45, 13), (690, 130, 16, 6, 9), (650, 130, 16, 42, 12), (576, 110, 14, 36, 10), (520, 84, 14, 30, 7)])
    tail(2, 6, 38, 9, 14); bend(k0)
def wolf_4():                                                       # 균열: 입 다문 늑대. 눈은 아직 희미함
    sabre(43, 25, 5., hm=.40, chips=[(214, 26, 8, 'n'), (296, 28, 6, 'n')]); k0 = len(K.OBJ); H = dict(nose=584, off=0, k=1.10, gape=-14., tilt=7., eye='w_dim')
    body([(684, 0, 41, 24), (730, 0, 52, 27), (790, -1, 46, 25), (848, -1, 32, 20), (893, 0, 19, 15), (925, 0, 13, 12)], 7, 13, 98, 12, H)
    wisps([(612, 150, 17, 50, 14), (590, 84, 12, 31, 7), (548, 130, 7, -6, 9), (482, 96, 14, 28, 9), (430, 116, 13, 31, 9), (400, 70, 11, 23, 6), (330, 92, 13, 29, 6.5)])
    tail(2, 7, 44, 10, 15); bend(k0)
def wolf_5():                                                       # 늑대가 이를 드러내고 칼등을 물음, 칼등 털이 칼끝까지 타오름
    sabre(46, 25, 5., hm=.38, chips=[(214, 26, 9, 'n'), (300, 30, 7, 'n')]); k0 = len(K.OBJ); H = dict(nose=560, off=4, k=1.22)
    body(M5, 7, 13, 108, 12.5, H)
    wisps([(584, 176, 18, 62, 16), (566, 92, 13, 34, 8), (560, 140, 6, -14, 10), (462, 100, 15, 31, 9), (426, 150, 14, 40, 12), (404, 88, 12, 27, 7.5), (452, 130, 8, -6, 8), (304, 90, 14, 32, 8), (276, 120, 13, 33, 8.5), (300, 104, 9, 4, 6), (190, 72, 13, 25, 5.5), (150, 66, 12, 24, 4.5)])
    tail(); bend(k0)
def wolf_6():                                                       # 포효: 턱을 크게 벌려 칼날을 토해 냄, 달빛 머금은 톱니 날, 칼등 갈기가 거대한 불길처럼 솟음
    E = smp([(20, -14), (6, 16), (-20, 60), (-46, 118), (-62, 190), (-66, 270), (-56, 380), (-48, 500), (-46, 640), (-44, 780), (-32, 880)], 7)
    sabre(54, 27, 6., hm=.34, tip=-14, E_=E, edge_='w_moon', face='w_moonf', chips=[(176, 34, 13, 'n'), (258, 36, 12, 'n'), (344, 34, 10, 'n'), (428, 30, 7, 'n'), (506, 26, 5, 'n')]); k0 = len(K.OBJ); H = dict(nose=528, off=8, k=1.40, gape=21., tilt=17., eye='w_eye', ear=1.12)
    body([(668, 4, 50, 28), (722, 0, 66, 33), (790, -3, 60, 30), (850, -2, 38, 23), (896, 0, 20, 16), (928, 0, 13, 12)], 8, 14, 128, 14, H, lift=(5, 18))
    wisps([(552, 236, 20, 104, 23), (536, 110, 16, 52, 10), (540, 150, 8, -18, 11), (440, 120, 18, 50, 11), (404, 170, 16, 54, 14), (384, 104, 13, 34, 8), (424, 140, 10, -10, 9.5), (300, 100, 9, 2, 7), (268, 90, 16, 38, 8.5), (240, 150, 14, 46, 11), (222, 84, 13, 33, 7), (132, 96, 14, 31, 7), (96, 74, 14, 28, 5.5)])
    tail(3, 8, 62, 12, 18); bend(k0)


LT = AXE_.split("\nM = Matrix() if VW == 0")[1]
for a, b in (("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3"), ("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'4.3,3.6'"), ("2.6, 800, (.74, .83, 1.)", "2.6, 900, (.74, .83, 1.)")): assert LT.count(a) == 1, a; LT = LT.replace(a, b)
show(globals()['wolf_%d' % TIER]); exec("M = Matrix() if VW == 0" + LT)
