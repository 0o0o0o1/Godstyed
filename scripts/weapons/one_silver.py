# 한손 새 안 C "바람 은장": 은을 뚫어 새긴 휜 칼. 바람결 무늬가 칼등 반쪽을 비워 놓고, 네 갈래 가드와 속이 빈 꼬인 자루.  기준 = 인터넷 은빛 뚫새김 칼 사진. 견본, 게임 적용 전
#   V=<0 앞 | 1 옆 | 2 비스듬 | 3 확대> blender -b --factory-startup -P one_silver.py -- <1~6> preview <out.png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'one_kit.py'), encoding='utf-8').read()); exec(open(os.path.join(HERE, 'sculpt.py'), encoding='utf-8').read())
CX = [(-20, 92), (0, 86), (90, 64), (220, 38), (380, 15), (540, 3), (700, -2), (860, 0), (960, 5), (1060, 14), (1132, 24)]
def cx(y): return lerp(CX, y)
def bend(k0):
    for o in K.OBJ[k0:]:
        for v in o[0].data.vertices: v.co.y += cx(1132 - v.co.z * 100) / 100
def rib(P, w, t, mat='n_silver', n=None, prof=None, x3=0., sub=6):    # 은 줄기: 등이 선 날렵한 단면. P = (옆, 높이) 또는 (앞뒤, 옆, 높이), prof(u) = 굵기 배율
    P = [p if len(p) == 3 else (x3, *p) for p in P]; Q = [P3(p) for p in cr(P, sub)]; L = sum((b - a).length for a, b in zip(Q, Q[1:])); n = n or max(8, int(L * 100 / 4.2)); Q = resample(Q, n); prof = prof or (lambda u: min(1, .35 + u * 5) * (1 - u) ** .7); bm = bmesh.new(); R = []
    for i, q in enumerate(Q):
        T = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); b = T.cross(X); b = b.normalized() if b.length > .05 else Y; m = b.cross(T).normalized(); k = max(.02, prof(i / n)); W = w / 100 * k; H = t / 100 * k ** .6; R.append([bm.verts.new(q + b * W * a + m * H * h) for a, h in ((-1, 0), (-.52, .58), (-.10, 1.), (.10, 1.), (.52, .58), (1, 0), (.52, -.58), (.10, -1.), (-.10, -1.), (-.52, -.58))])
    for a, b in zip(R, R[1:]):
        for k in range(10): bm.faces.new((a[k], a[(k + 1) % 10], b[(k + 1) % 10], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return mesh_(bm, mat, 38)
def melt(k0, vox=.0100, mat='n_silver', it=1): fuse([q[0] for q in K.OBJ[k0:]], vox, mat, it)
full = lambda u: min(1, .3 + u * 8) * min(1, .15 + (1 - u) * 5)


def bez(a, b, c, d, n=9): return [tuple((1 - t) ** 3 * a[i] + 3 * t * (1 - t) ** 2 * b[i] + 3 * t * t * (1 - t) * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in (k / n for k in range(n))]
def flame(N0, L, fat=0.):                                                    # 바람 혀가 이어진 외곽선: N0 = 시작점, L = [(혀끝, 다음 골)]. 혀는 불룩하게 나갔다 바늘로 끝나고 오목하게 돌아옴
    o = []; a = N0
    for T, b in L:
        dx, dy = T[0] - a[0], T[1] - a[1]; o += bez(a, (a[0] + dx * .55, a[1] + dy * .18), (a[0] + dx * .92, a[1] + dy * .55), T); ex, ey = b[0] - T[0], b[1] - T[1]; o += bez(T, (T[0] + ex * (.12 + .28 * fat), T[1] + ey * (.42 - .17 * fat)), (T[0] + ex * (.52 + .33 * fat), T[1] + ey * (.92 - .30 * fat)), b); a = b
    return o + [a]
def drop(x, y, w, l, lean=0., sd=0):                                 # 바람 구멍: 아래가 둥글고 위(칼끝 쪽)가 길게 뾰족한 물방울, lean = 휘는 정도
    o = []; n = 12
    for sg, rg in ((1, range(n + 1)), (-1, range(n - 1, 0, -1))):
        for k in rg: t = k / n; r = w * math.sin(PI * t ** .62) ** .9 * (1 + .12 * sg); o.append((x + sg * r + lean * (t * t - .3), y + l * (.42 - t)))
    return o
def carved(out, holes, T, mat='n_silver', res=1.7, dome=.30, per=9., seed=1, dep=1.5, x0=0., rim=.8, rot=0.):      # 새긴 은판: 가장자리·구멍마다 도드라진 턱 + 그 안쪽 홈 + 바람결 줄
    def h(x, y, d):
        t = T(x, y, d); k = t * min(1, .25 + .75 * math.sin(PI / 2 * min(1, d / 2.4))); k -= 2.0 * math.exp(-((d - 5.6) / 1.5) ** 2); u = max(0, min(1, (d - 6.4) / 9)); k += t * dome * u ** .7
        q = x * math.cos(rad(rot)) - y * math.sin(rad(rot)) + 9 * nz(y * .011, seed + x * .012) + 4 * nz(y * .027, seed + 5 + x * .025); a = .30 + .70 * max(0, min(1, .5 + 1.3 * nz(y * .02, seed + 9 + x * .05))); return max(.4, k - dep * a * (.5 + .5 * math.cos(2 * PI * q / per)) ** 2.2 * min(1, max(0, d - 6.) / 3))
    return relief(out, h, mat, res, holes=holes, rim=rim, x0=x0, seed=seed, ang=62, ky=1.5, rings=(1.1, 2.4, 3.9, 5.6, 7.3))


def plate(E, I, th=6.4, mat='n_blade', face='n_face', holes=()):      # 베는 쪽 반: E = 날선, I = 안쪽(뚫린 쪽) 선. 밝게 갈아 낸 날 끝 띠 + 결 있는 어두운 면
    ex = lambda y, q=[(b, a) for a, b in E]: lerp(q, y); ix = lambda y, q=[(b, a) for a, b in I]: lerp(q, y); y0 = E[0][1]; T = lambda y: th * min(1, .25 + (y - y0) / 150)
    G = [(min(a, ix(b) - 1.2), b) for a, b in edge_in(E, lambda y: 8. * min(1, (y - y0) / 90) + .6)]; gx = lambda y, q=[(b, a) for a, b in G]: lerp(q, y)
    hs = lambda x, y, d=0: .12 + T(y) * .48 * max(0, min(1, (x - ex(y)) / max(2, gx(y) - ex(y)))); relief(E + G[::-1][:-1], hs, mat, 2.8, rim=hs)
    hb = lambda x, y: .12 + T(y) * (.48 + .52 * max(0, min(1, (x - gx(y)) / max(4, ix(y) - gx(y)))) ** .8); hole = lambda d: .35 + .65 * math.sin(PI / 2 * min(1, d / 3.4)); near = lambda x, y: x < gx(y) + 4.5
    relief(G + I[::-1][:-1], lambda x, y, d: hb(x, y) * (1 if near(x, y) else hole(d)), face, 2.6, holes=list(holes), rings=(1., 2.2, 3.6), rim=lambda x, y: hb(x, y) * (1 if near(x, y) else .35))
def prong(P, w, t=8., mat='n_silver', cut=True):                       # 가드 갈래: 뿌리가 넓고 끝이 바늘인 초승달 날 + 등줄기를 따라 겹친 가는 줄
    rib(P, w, t, mat, prof=lambda u: (.62 + .38 * math.sin(PI * min(1, u * 2.2 + .12))) * (1 - u) ** .85 + .01)
    if cut: q = [(p[0], p[1]) for p in cr(P, 6)]; m = len(q); [rib([(s * t * .62, *q[int(m * a)]) for a in (.04, .24, .44, .62)], w * .24, 3.6, mat, prof=lambda u: min(1, .3 + u * 4) * (1 - u) ** .7) for s in (1, -1)]
def star(c, w, h, t, mat='n_gold', fr='n_silver'):                      # 아몬드 보석 + 네모난 은 물림
    for s in (1, -1):
        bm = bmesh.new(); v = [bm.verts.new(P3((s * t, c[0] + a * w, c[1] + b * h))) for a, b in ((0, -1), (.62, -.42), (1, .06), (.5, .62), (0, 1), (-.5, .62), (-1, .06), (-.62, -.42))]; m = [bm.verts.new(P3((s * (t + w * .55), c[0] + a * w * .42, c[1] + b * h * .42))) for a, b in ((0, -1), (.62, -.42), (1, .06), (.5, .62), (0, 1), (-.5, .62), (-1, .06), (-.62, -.42))]
        for i in range(8): bm.faces.new((v[i], v[(i + 1) % 8], m[(i + 1) % 8], m[i]))
        bm.faces.new(m); mesh_(bm, mat, 20)
        for sg in (1, -1): rib([(s * (t + .6), c[0], c[1] - h * 1.34), (s * (t + 1.4), c[0] + sg * w * 1.12, c[1] - h * .30), (s * (t + 1.2), c[0] + sg * w * .86, c[1] + h * .62), (s * (t + .3), c[0], c[1] + h * 1.30)], 2.6, 3.4, fr, prof=lambda u: .25 + math.sin(PI * u))
def grip(y0, y1, r, n=4, tw=1.3, w=4.6, core=None, mat='n_silver'):                    # 속이 빈 자루: 은 줄기 n 가닥이 꼬여 올라감
    k0 = len(K.OBJ)
    for j in range(n): a = 2 * PI * j / n; rib([((r + 1.6 * math.sin(PI * i / 12)) * math.cos(a + tw * PI * i / 12), (r + 1.6 * math.sin(PI * i / 12)) * math.sin(a + tw * PI * i / 12), y0 + (y1 - y0) * i / 12) for i in range(13)], w, 4.4, prof=lambda u: .80 + .20 * math.sin(PI * u))
    melt(k0, .0105, mat)
    if core: core()
def collar(y, r, h, mat='n_silver', n=8): ring([(r * .80 / 100, z(y + h * .5)), (r * 1.04 / 100, z(y + h * .28)), (r * 1.22 / 100, z(y)), (r * 1.04 / 100, z(y - h * .28)), (r * .80 / 100, z(y - h * .5))], mat, n, ang=20)
def leaf(a, b, w, c=0.):                                             # 양 끝이 뾰족한 잎 모양 구멍, c = 휨
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); px, py = -dy / l, dx / l; o = []
    for sg, rg in ((1, range(11)), (-1, range(9, 0, -1))):
        for k in rg: t = k / 10; r = sg * w * math.sin(PI * t) + c * math.sin(PI * t); o.append((a[0] + dx * t + px * r, a[1] + dy * t + py * r))
    return o
def fin(y, k=1., mat='n_silver'):                                    # 자루 끝: 물고기 꼬리처럼 갈라진 은판
    o = flame((-6 * k, y - 10), [((-25 * k, y + 40 * k), (-7 * k, y + 23 * k)), ((0, y + 52 * k), (8 * k, y + 21 * k)), ((29 * k, y + 32 * k), (6 * k, y - 10))]); carved(o, [], lambda x, yy, d: 6.5 * min(1, .35 + d / 7), mat, dome=.5, seed=8, per=7.)
def guard(L, holes=(), t=9., seed=4, fat=.6, mat='n_silver', rot=30): carved(flame(*L, fat=fat), list(holes), lambda x, y, d: t * min(1, .30 + d / 8), mat, dome=.50, seed=seed, per=8., rot=rot)
def wings(k=1., two=True, up=170, dn=62, hole=True):                   # S 자 가드: 왼쪽 날개는 칼끝 쪽으로, 오른쪽 날개는 자루 쪽으로 휨. 두 겹
    guard(((-12, 928), [((-24 - 50 * k, 900 - up * k), (-22, 846)), ((0, 852), (22, 866)), ((26 + 26 * k, 866 - 58 * k), (40, 872)), ((26 + 66 * k, 922 + dn * k), (12, 932))]), [leaf((40, 896), (28 + 47 * k, 914 + 40 * k), 5.0 * k, -5 * k)] if hole else [], t=9.5)
    if two: guard(((-10, 924), [((-20 - 32 * k, 896 - 62 * k), (-18, 880)), ((0, 868), (18, 880)), ((22 + 44 * k, 912 + 30 * k), (10, 928))]), t=14., seed=6)
def hilt(gem=1, k=1., tw=1.35, n=4):
    collar(938, 12.5, 13); grip(942, 1066, 9.6, n, tw, 4.8, (lambda: star((0, 1004), 6, 20, 0.)) if gem > 1 else None); collar(1070, 12, 13); fin(1080, k)
    if gem: star((0, 899), 8.5, 21, 19.5, 'n_gold' if gem > 1 else 'n_dull')
def E_(w, st=None, tip=0): return smp([(30, tip - 6), (12, tip + 26), (-w * .23, tip + 70), (-w * .69, tip + 130), (-w * .91, tip + 220), (-w, 340), (-w, 500), (-w * 1.05, 640)], 6) + (st or smp([(-w * 1.06, 760), (-w, 850), (-w * .64, 890)], 5))
def I_(y1, tip=0): sp = lambda y: lerp([(tip - 6, 30), (40, 27), (130, 24), (300, 25), (600, 28), (890, 26)], y); return [(sp(y) + (12 - sp(y)) * max(0, min(1, (y - y1) / 60)) if y > tip + 12 else sp(y), y) for y in [tip - 6, *range(tip + 14, 890, 22), 890]]      # 안쪽 선: y1 아래는 은판에 자리를 내주고, 위는 칼등까지 꽉 참


def silver_1():                                                     # 녹슨: 삭아서 구멍이 숭숭 난 옛 칼, 풀린 자루
    wmat.GL.update(ns=1.2, bare=.05); w = 30; E = [(x + sum(c * max(0, 1 - abs(y - a) / b) for a, b, c in ((246, 16, 8), (268, 9, 5), (520, 26, 10), (704, 12, 6))), y) for x, y in dense(E_(w), 4)[:-1] if y <= 890]; E = [p for i, p in enumerate(E) if i == 0 or p[1] > E[i - 1][1]]
    relief(E + I_(2000)[::-1], lambda x, y, d: 7 * min(1, .25 + y / 200) * min(1, d / 11) ** .7, 'gl_rust', 3.6, holes=[drop(10, 650, 5.5, 58, 3), drop(16, 584, 3.6, 30, -2), drop(6, 566, 2.6, 18, 1), drop(13, 430, 4.6, 40, 2), drop(9, 300, 3.0, 24, -1), drop(-6, 736, 3.2, 26, 1)])
    guard(((-12, 926), [((-46, 838), (-24, 878)), ((0, 862), (24, 880)), ((40, 900), (12, 930))]), t=9., mat='gl_rust'); collar(938, 12, 13, 'gl_rustdk'); grip(942, 1066, 9.4, 3, 1.0, 5.4, mat='gl_rustdk'); collar(1070, 11.5, 13, 'gl_rustdk'); guard(((-7, 1070), [((-15, 1104), (-2, 1100)), ((16, 1112), (7, 1070))]), t=6., mat='gl_rust'); bend(0)
def silver_2():                                                     # 벼린: 맑은 강철 날에 좁은 바람 틈 셋, 작은 은 칼밑
    plate(E_(32), I_(2000), 6.4, holes=[drop(14, 728, 4.6, 96, 4), drop(15, 600, 3.8, 78, 3), drop(14, 496, 3.0, 58, 2)])
    carved(flame((-33, 884), [((-24, 770), (-8, 826)), ((9, 700), (18, 800)), ((33, 752), (30, 850))]) + [(30, 892), (-26, 896)], [drop(4, 838, 5.0, 62, 2)], lambda x, y, d: 10.5, seed=3, dome=.24)
    wings(.62, two=False, up=150, dn=50, hole=False); hilt(0, .85, 1.0, 3); bend(0)
def silver_3():                                                     # 은 세공이 칼등을 타고 절반 가까이 오름
    plate(E_(33), I_(560), 6.4)
    up = flame((-12, 720), [((-18, 590), (-4, 640)), ((-6, 500), (6, 548)), ((14, 420), (20, 480))]); back = flame((27, 740), [((50, 622), (30, 666)), ((40, 540), (26, 580))])
    carved(up + [(23, 470)] + back[::-1] + [(27, 773), (-12, 773)], [drop(11, 688, 6.0, 72, 4), drop(18, 604, 3.8, 48, 3), drop(5, 604, 3.4, 40, -2), drop(14, 540, 3.4, 40, 2)], lambda x, y, d: 8.4, seed=2)
    carved(flame((-36, 884), [((-34, 730), (-20, 800)), ((-4, 680), (10, 760)), ((44, 700), (34, 820))]) + [(33, 890), (-28, 896)], [drop(-13, 830, 5.6, 72, -3), drop(11, 822, 6.5, 80, 3)], lambda x, y, d: 11.5, seed=3, dome=.24)
    wings(.80, two=False); hilt(0, .95); bend(0)
def silver_4():                                                     # 두 겹 은판과 두 겹 가드, 보석은 아직 잠들어 있음
    plate(E_(34), I_(300), 6.4)
    up = flame((-14, 690), [((-20, 560), (-6, 606)), ((-11, 450), (-1, 500)), ((-10, 340), (4, 392)), ((10, 244), (20, 306))]); back = flame((27, 720), [((64, 560), (31, 646)), ((36, 516), (29, 546)), ((40, 408), (28, 462)), ((31, 334), (25, 360))])
    carved(up + [(24, 296)] + back[::-1] + [(27, 752), (15, 752), (4, 718), (-7, 752), (-14, 752)], [drop(12, 660, 6.2, 74, 4), drop(20, 586, 3.8, 46, 3), drop(5, 574, 4.0, 46, -3), drop(14, 520, 6.2, 62, 4), drop(4, 470, 3.0, 34, -2), drop(18, 452, 4.0, 48, 4), drop(9, 412, 4.6, 50, -2), drop(16, 368, 3.4, 40, 2)], lambda x, y, d: 8.6, seed=2)
    carved(flame((-40, 884), [((-37, 712), (-26, 780)), ((-22, 650), (-10, 720)), ((12, 640), (24, 740)), ((46, 716), (35, 814))]) + [(33, 890), (-30, 896)], [drop(-18, 812, 6.0, 76, -4), drop(4, 786, 7.0, 88, 2), drop(21, 826, 4.4, 56, 4)], lambda x, y, d: 12. * min(1, .55 + (y - 600) / 420), seed=3, dome=.24)
    wings(.92); hilt(1, 1.05); bend(0)
def silver_5():                                                     # 칼등 반쪽이 모두 바람결로 뚫리고, 층진 은판이 날 위로 핥아 올라감. 보석이 깨어남
    plate(E_(35, [(-40, 716), (-29, 726), (-31, 742)] + smp([(-39, 790), (-36, 850), (-22, 890)], 5)), I_(80), 6.2)
    up = flame((-14, 640), [((-21, 520), (-7, 566)), ((-12, 446), (-3, 482)), ((-15, 330), (-2, 384)), ((-7, 262), (2, 296)), ((-6, 168), (6, 214)), ((6, 96), (12, 132)), ((29, 2), (24, 78))]); back = flame((27, 700), [((74, 532), (31, 636)), ((37, 512), (30, 544)), ((45, 384), (28, 452)), ((33, 330), (26, 356)), ((35, 226), (24, 286)), ((28, 150), (22, 176))])
    H = [drop(12, 636, 6.5, 74, 5), drop(20, 574, 4.0, 48, 3), drop(5, 560, 4.2, 46, -3), drop(14, 508, 6.8, 66, 4), drop(4, 462, 3.0, 34, -2), drop(20, 446, 4.6, 54, 5), drop(9, 408, 5.4, 58, -3), drop(18, 368, 3.6, 40, 3), drop(8, 334, 4.4, 48, 2), drop(17, 304, 4.6, 52, 4), drop(9, 262, 3.2, 38, 0), drop(17, 236, 3.8, 44, 3), drop(15, 178, 3.6, 46, 3)]
    carved(up + [(20, 100)] + back[::-1] + [(27, 738), (14, 738), (3, 700), (-8, 738), (-14, 738)], H, lambda x, y, d: 8.6 * min(1, .30 + y / 260), seed=2)
    carved(flame((-44, 884), [((-42, 700), (-30, 776)), ((-31, 640), (-18, 706)), ((-8, 590), (0, 668)), ((17, 610), (17, 690)), ((44, 640), (33, 742)), ((48, 716), (36, 812))]) + [(34, 890), (-30, 896)], [drop(-20, 806, 6.5, 78, -5), drop(3, 772, 7.5, 92, 2), drop(21, 812, 5.0, 60, 5), drop(-4, 858, 4.0, 34, 0)], lambda x, y, d: 12.5 * min(1, .55 + (y - 600) / 420), seed=3, dome=.24)
    wings(1.05); hilt(2, 1.1); bend(0)
def silver_6():                                                     # 폭풍: 칼끝이 둘로 갈라져 보석이 떠 있고, 날과 은 사이로 금빛 한 줄기. 날도 층층이 꺾임
    w = 44; E = smp([(8, -34), (-10, 10), (-28, 66), (-42, 130), (-49, 210)], 6) + [(-37, 222), (-38, 240)] + smp([(-45, 290), (-47, 380), (-46, 452)], 5) + [(-34, 464), (-36, 484)] + smp([(-45, 540), (-48, 640), (-50, 716)], 5) + [(-37, 728), (-39, 746)] + smp([(-46, 800), (-42, 852), (-26, 890)], 5)
    I = smp([(8, -34), (6, 20), (2, 90), (4, 180), (8, 300), (10, 480), (12, 700), (10, 890)], 6); plate(E, I, 7.); ln = [(lerp([(b, a) for a, b in I], y) - 9 + 3 * nz(y * .012, 4.), y) for y in range(60, 700, 22)]
    for s in (1, -1): rib([(s * 6.4, a, b) for a, b in ln[::-1]], 2.0, 2.8, 'n_gold', prof=lambda u: min(1, .2 + u * 6) * (1 - .55 * u) * min(1, (1 - u) * 8 + .05))
    up = flame((-14, 660), [((-26, 520), (-7, 574)), ((-13, 440), (-3, 484)), ((-22, 312), (-2, 384)), ((-9, 246), (3, 290)), ((-12, 140), (8, 206)), ((12, 70), (22, 128))]); back = flame((28, 712), [((98, 500), (34, 628)), ((42, 488), (32, 520)), ((54, 344), (31, 440)), ((38, 292), (30, 326)), ((72, 128), (31, 262)), ((48, -22), (22, 118))], .15)
    H = [drop(12, 640, 7.5, 80, 5), drop(22, 570, 4.6, 54, 4), drop(5, 562, 4.6, 50, -3), drop(15, 502, 7.6, 72, 5), drop(3, 456, 3.4, 38, -2), drop(22, 430, 5.2, 60, 5), drop(9, 394, 6.2, 64, -3), drop(21, 350, 4.2, 46, 4), drop(8, 318, 4.8, 52, 2), drop(19, 280, 5.2, 58, 5), drop(9, 246, 3.6, 40, 0), drop(20, 206, 4.4, 56, 5), leaf((44, 672), (80, 580), 4.2), leaf((38, 292), (57, 226), 3.0)]
    carved(up + back[::-1] + [(28, 748), (15, 748), (3, 688), (-9, 748), (-14, 748)], H, lambda x, y, d: 9. * min(1, .42 + y / 300), seed=2)
    carved(flame((-50, 884), [((-53, 690), (-34, 776)), ((-38, 612), (-20, 700)), ((-10, 556), (0, 654)), ((20, 578), (20, 676)), ((52, 600), (35, 730)), ((58, 690), (38, 800))]) + [(36, 890), (-32, 896)], [drop(-23, 806, 7.5, 86, -6), drop(3, 766, 8.5, 104, 3), drop(24, 806, 6.0, 72, 6), drop(-4, 858, 4.4, 36, 0)], lambda x, y, d: 13.5 * min(1, .55 + (y - 600) / 420), seed=3, dome=.24)
    star((21, 36), 6.5, 24, 1.5); wings(1.32, up=176, dn=72); hilt(2, 1.35); bend(0)


LT = AXE_.split("\nM = Matrix() if VW == 0")[1]
for a, b in (("Matrix.Translation((0, .45, 0)) if VW == 3", "Matrix() if VW == 3"), ("'7.2,6.3' if TIER < 6 else '7.05,6.9'", "'3.0,3.9'"), ("2.6, 800, (.74, .83, 1.)", "2.6, 900, (.74, .83, 1.)")): assert LT.count(a) == 1, a; LT = LT.replace(a, b)
show(globals()['silver_%d' % TIER]); exec("M = Matrix() if VW == 0" + LT)
