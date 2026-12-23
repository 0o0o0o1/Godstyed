# 레전더리·데이사이드 8자루 — 날은 그 무기답게 두고 "꾸며 주는 장식"만 무기마다 다르게 (2026-12-23 사용자: "무기 날의 다양성이라기보다는 무기를 꾸며주는 것을 말한거야").
#   1 검 L 고리   2 검 D 박쥐 날개   3 창 L 깃발   4 창 D 가시덩굴   5 단검 L 떠 있는 칼날   6 단검 D 사슬   7 헤비 L 왕관   8 헤비 D 뿔      (L 레전더리, D 데이사이드)
#   blender -b --factory-startup -P sword_deco.py -- <1~8> preview <out.png> [배율] [샘플]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); I = sys.argv.index('--'); TT = int(sys.argv[I + 1]); rd = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read()
FRAME = {1: (2.45, 7.7, 0), 2: (2.45, 7.7, 0), 3: (1.50, 6.8, -.70), 4: (1.50, 6.8, 0), 5: (.62, 3.9, .30), 6: (.05, 5.0, -.28), 7: (2.05, 7.2, 0), 8: (2.05, 7.2, 0)}[TT]     # 화면 가운데 높이, 세로, 옆으로 옮길 양
os.environ['FR'] = '%f,%f' % FRAME[:2]; os.environ['RX'] = '930'; sys.argv[I + 1] = '3'
exec(rd('sword_line.py').split("\n\ndef d3():")[0]); r_ = rd('sword_ring.py'); exec(r_[r_.index('\ndef hilt():'):r_.index('\ndef d3():')])      # 검 손잡이는 앞서 본 것 그대로
BK = ('f_black', 'f_edge'); LEG = TT % 2; MT = BE if LEG else BK; T = 5 if LEG else 6


def pole(z0, z1, r, mat='f_steel'): lathe([(r, z0), (r, z1)], mat, None, 12)
def collar(z, r, h=.05, mat=None): lathe([(r * .8, -h), (r, -h * .7), (r, h * .7), (r * .8, h)], mat or ('f_brass' if LEG else 'f_steel'), Matrix.Translation((0, 0, z)), 18, 40)
def wound(z0, z1, r, turns): wrap(z0, z1, r, r, 'f_cloth' if LEG else 'f_leatherdk', .115, .014, 16, 5, 1, .003); spiral(r + .015, r + .015, z0 + .02, z1 - .02, turns, .0092, 'f_brass' if LEG else 'f_edge'); collar(z0 - .04, r * 1.27); collar(z1 + .04, r * 1.27)


def hoop(rx, ry, z0, z1, t, mat, n=48):                            # 얇은 띠 (왕관 테)
    bm = bmesh.new(); R = [[bm.verts.new(((rx + d) * math.cos(a), (ry + d) * math.sin(a), z)) for a in (2 * PI * i / n for i in range(n))] for d, z in ((0, z0), (0, z1), (-t, z1), (-t, z0))]
    for k in range(4):
        for i in range(n): bm.faces.new((R[k][i], R[k][(i + 1) % n], R[(k + 1) % 4][(i + 1) % n], R[(k + 1) % 4][i]))
    finish(bm, mat, 40)


def moved(M, f, *a, **k):                                          # 만든 조각을 3D 로 돌려 놓기
    n0 = len(K.OBJ); f(*a, **k)
    for o in K.OBJ[n0:]: xform(o[0], M)


def ring1():       # 고리: 칼날 테 + 놋쇠 안쪽 테 + 그 사이 실빛
    c0, R = (0, 1.585), .94; ring = lambda a, b, t, m, v=.004: plate(circ(*c0, b, 96), 0, t, m, [circ(*c0, a, 96)], v); ring(R + .015, R + .100, .022, 'f_edge', .008); ring(R - .045, R + .040, .056, 'f_steel', .012); ring(R - .098, R - .086, .020, 's_glow', .001); ring(R - .160, R - .130, .040, 'f_brass', .006)
    for i in range(12): a = 2 * PI * (i + .5) / 12; p = V((0, c0[0] + (R - .150) * math.cos(a), c0[1] + (R - .150) * math.sin(a))); d = V((0, math.cos(a), math.sin(a))); lathe([(.013, 0), (.013, .125)], 'f_brass', at(p, d), 8); lathe([(.001, -.03), (.024, 0), (.001, .03)], 'f_brass', at(p, d), 8, 60)
    for s in (1, -1): arm(bz((s * .14, .665), (s * .34, .665), (s * .50, .640), (s * .62, .580), n=10), .058, .036, 10, .050)


def wing2():       # 박쥐 날개: 뼈대 네 개 + 찢긴 막
    for s in (1, -1):
        A_ = (s * .08, .70); F = [bz(A_, (s * .50, .98), (s * .92, 1.42), (s * 1.12, 2.42), n=14), bz(A_, (s * .62, .92), (s * 1.12, 1.20), (s * 1.56, 1.72), n=14), bz(A_, (s * .62, .80), (s * 1.10, .84), (s * 1.62, .92), n=14), bz(A_, (s * .50, .64), (s * .86, .46), (s * 1.18, .10), n=14)]
        for P, w in zip(F, (.165, .125, .118, .125)): fin(P, w, .100, .034, BK, 16, .70, .9)
        for a, b, c in zip(F, F[1:], ((s * .84, 1.45), (s * .96, 1.03), (s * .82, .62))):
            e = bz(a[11], c, b[11], n=10); e = [(y + (.030 * s if i % 3 == 1 else -.012 * s), z) for i, (y, z) in enumerate(e)]; plate(a[1:12] + e[1:-1] + b[1:12][::-1], 0, .022, 'f_black', bev=.002)
        fin(bz((s * .46, 1.06), (s * .56, 1.22), (s * .50, 1.44), n=8), .11, .08, .026, BK, 8, .8, .9)      # 날개 마디 발톱


def flag3():       # 깃발: 자루에 묶여 바람에 날리는 찢어진 긴 천
    rnd = random.Random(5); L = 2.45; H = 1.25; W = lambda u, v: V((.30 * u ** .8 * math.sin(6.3 * u + 1.3 * v + .4) + .05 * u * math.sin(13 * u - 3 * v), .115 + L * u * (1 - .05 * math.sin(6.3 * u + 1.3 * v) ** 2), .66 - v * H * (1 - .20 * u) - .52 * u ** 1.4 + .09 * u * math.sin(5.2 * u + 2 * v)))
    for a, b, l, us, jag in ((0, .36, 1.0, .46, 1), (.36, .70, .80, .40, 2), (.70, 1., .92, .52, 3)):
        nu, nv = 64, 10; e0, e1 = [0], [0]; bm = bmesh.new(); G = []
        for i in range(nu + 1): e0.append(max(-.02, min(.03, e0[-1] + rnd.uniform(-.012, .012)))); e1.append(max(-.02, min(.03, e1[-1] + rnd.uniform(-.012, .012))))
        for i in range(nu + 1):
            u = l * i / nu; q = max(0, (u - us) / (l - us)); k = (1 - q ** 1.7) if u > us else 1; c = (a + b) / 2 + .03 * q; h = (b - a) / 2 * k; j0, j1 = (e0[i], e1[i]) if u > us - .03 else (e0[i] * .5 if a == 0 else 0, e1[i] * .5 if b == 1 else 0); lo, hi = c - h + j0 * k, c + h - j1 * k; G.append([W(u, lo + (max(hi, lo + .002) - lo) * j / nv) for j in range(nv + 1)])
        D = V((.007, 0, 0)); A1 = [[bm.verts.new(p + D) for p in g] for g in G]; B1 = [[bm.verts.new(p - D) for p in g] for g in G]
        for i in range(nu):
            for j in range(nv): bm.faces.new((A1[i][j], A1[i + 1][j], A1[i + 1][j + 1], A1[i][j + 1])); bm.faces.new((B1[i][j], B1[i][j + 1], B1[i + 1][j + 1], B1[i + 1][j]))
            for j in (0, nv): bm.faces.new((A1[i][j], A1[i + 1][j], B1[i + 1][j], B1[i][j]))
        for i in (0, nu):
            for j in range(nv): bm.faces.new((A1[i][j], A1[i][j + 1], B1[i][j + 1], B1[i][j]))
        finish(bm, 'f_flag', 55)
    for z in (.58, .17, -.24, -.53):                                                          # 철사로 묶은 자리
        for k in (0, .030): tube([(.108 * math.cos(q), .108 * math.sin(q) + (.030 if math.sin(q) > .5 else 0), z + k + .014 * math.sin(q)) for q in (2 * PI * i / 20 for i in range(20))], .0115, 'f_brass', 5, closed=True, ang=180)


def vine4():       # 가시덩굴: 자루를 감고 올라와 창날 밑에서 벌어짐
    for ph, up_ in ((0, 1.), (PI, .86)):
        N = 150; P = []
        for i in range(N + 1): u = i / N; q = smooth((u - .72) / .28); a = ph + (min(u, .74) + .22 * (1 - math.exp(-max(0, u - .74) / .10))) * 8.5 / .96 * PI + .12 * math.sin(u * 20) * (1 - q); R = .140 + .024 * math.sin(u * 23 + ph) * (1 - q) + .42 * q ** 1.1 - .10 * smooth((u - .92) / .08); P.append(V((R * .8 * math.cos(a), R * math.sin(a), -1.75 + u * (3.65 + .75 * up_))))
        tube(P, lambda i, a: (.058 * (1 - .80 * (i / N) ** 2) + .004) * (1 + .10 * math.sin(i * 1.7 + a)), 'f_ring', 8, ang=50); s = 0; nxt = .10; k = 0
        for i in range(1, N):
            s += (P[i] - P[i - 1]).length
            if s > nxt:
                nxt += .19 + .05 * math.sin(k * 2.4); d = (P[i + 1] - P[i - 1]).normalized(); o = V((P[i].x, P[i].y, 0)).normalized(); w = d.cross(o).normalized(); e = (o * 1. + w * (.55 if k % 2 else -.55) + d * .45).normalized(); l = (.25 + .06 * math.sin(k * 1.9)) * (1 - .30 * i / N); lathe([(.040, 0), (.025, l * .30), (.011, l * .68), (.0005, l)], 'f_edge' if k % 2 == 0 else 'f_ring', at(P[i], e), 6, 50); k += 1


def shards5():     # 떠 있는 칼날: 날 등을 따라오는 작은 칼날 조각들
    C = bz((.02, .50), (.16, 1.42), (-.40, 2.12), (-1.34, 1.86), n=60)
    for u, off, l, w, tl in ((.16, .42, .50, .150, -.42), (.33, .44, .60, .165, -.36), (.50, .45, .62, .165, -.30), (.67, .42, .54, .150, -.24), (.83, .36, .42, .125, -.16)):
        i = int(u * 59); d = (V((0, *C[i + 1])) - V((0, *C[i]))).normalized(); o = V((0, d.z, -d.y)); c = V((0, *C[i])) + o * off; a = math.atan2(d.z, d.y) + tl; f = lambda p, q: (c.y + p * math.cos(a) - q * math.sin(a), c.z + p * math.sin(a) + q * math.cos(a))
        loft([f(-l * .42, 0), f(-l * .10, w * .5), f(l * .20, w * .36), f(l * .58, 0)], [f(-l * .42, 0), f(-l * .10, -w * .5), f(l * .20, -w * .36), f(l * .58, 0)], .066, .034, .034, BE, .5, None, 18, .5); hair([f(-l * .24, 0), f(0, 0), f(l * .30, 0)], .014, .031, .010)
        for k, (p, q, z) in enumerate(((-.62, .10, .10), (-.80, -.06, .065))): b = l * z * 2; loft([f(l * p, q * l), f(l * p + b * .5, q * l + b * .24), f(l * p + b, q * l)], [f(l * p, q * l), f(l * p + b * .5, q * l - b * .24), f(l * p + b, q * l)], .030, .012, .012, BE, .5, None, 8, .5)


def chain6():      # 사슬: 손잡이 끝에서 휘날리는 끊어진 사슬 + 짧은 칼추
    def links(P, pitch=.150, cut=None):
        n = round(length([V(p) for p in P]) / pitch); Q = resample([V(p) for p in P], n)
        for i in range(n):
            d = (Q[i + 1] - Q[i]).normalized(); u = V((1, 0, 0)); w = d.cross(u).normalized(); s_ = (u * .75 + w * .66 if i % 2 else w * .75 - u * .66).normalized(); m = (Q[i] + Q[i + 1]) / 2; hl, hw = pitch * .56, .046; pts = [m + d * (hl * math.copysign(1, math.cos(a)) + hw * math.cos(a)) + s_ * hw * 1.25 * math.sin(a) for a in (2 * PI * (k + .5) / 16 for k in range(16))]
            if i == cut: tube(pts[:11], .021, 'f_edge', 7, ang=60)
            else: tube(pts, .0235, 'f_steel' if i % 5 else 'f_ring', 7, closed=True, ang=60)
        return Q
    Q = links([(0, *p) for p in bz((.0, -.98), (.06, -1.92), (1.02, -2.18), (1.50, -1.12), n=40)]); d = (Q[-1] - Q[-2]).normalized(); lathe([(.030, -.02), (.062, .03), (.062, .08), (.034, .12)], 'f_steel', at(Q[-1], d), 8, 30); e = Q[-1] + d * .10; fin([tuple(e[1:]), tuple((e + d * .26)[1:]), tuple((e + d * .56)[1:])], .19, .085, .045, BK, 12, .75, .55)
    n = 7; links([(.02, *p) for p in bz((-.03, -.98), (-.10, -1.36), (-.34, -1.60), (-.52, -1.98), n=30)], cut=7); tube([(.128 * math.cos(a), .155 * math.sin(a), .235 + .02 * math.sin(a)) for a in (2 * PI * i / 20 for i in range(20))], .020, 'f_steel', 6, closed=True, ang=180)


def crown7():      # 왕관: 톱날 머리에 씌운 뾰족한 테
    rx, ry, z = .40, .74, 3.62; hoop(rx, ry, z - .14, z + .14, .060, 'f_steel'); [hoop(rx + .022, ry + .022, q - .026, q + .026, .10, 'f_brass') for q in (z - .14, z + .14)]
    for k in range(10):
        a = 2 * PI * k / 10; big = k % 2 == 0; l, w = (1.42, .36) if big else (.92, .27); M = Matrix.Translation((rx * .97 * math.cos(a), ry * .97 * math.sin(a), z + .10)) @ Matrix.Rotation(math.atan2(math.sin(a) / ry, math.cos(a) / rx), 4, 'Z') @ Matrix.Rotation(.16, 4, 'Y')
        moved(M, loft, [(-w * .34, 0), (-w * .50, l * .22), (-w * .20, l * .58), (0, l)], [(w * .34, 0), (w * .50, l * .22), (w * .20, l * .58), (0, l)], .085, .060, .060, BE, .5, None, 20, .4)
        if big: moved(M, lz, 0, l * .27, .022, .13, .046, .010)
        else: moved(M, lathe, [(.001, -.05), (.040, 0), (.001, .05)], 'f_brass', Matrix.Translation((.045, 0, -.10)) @ Matrix.Rotation(PI / 2, 4, 'Y'), 8, 60)


def horn8():       # 뿔: 톱날 목에서 양옆으로 크게 휜 짐승 뿔
    for s in (1, -1):
        C = bez((0, s * .10, 1.62), (.10, s * 1.75, .95), (.16, s * 2.30, 2.55), (.02, s * 1.42, 4.35), n=84); tube(C, lambda i, a: (.285 * (1 - i / 84) ** .72 + .003) * (1 + .080 * (1 - smooth((i - 50) / 18)) * (2 * abs(math.sin(i * .48)) ** .7 - 1)), 'f_horn', 14, flat=.86, up=(1, 0, 0), ang=42)
        d = (C[6] - C[3]).normalized(); [lathe([(r * .92, -.055), (r, -.035), (r, .035), (r * .92, .055)], 'f_steel', at(C[i], C[i + 1] - C[i]), 16, 35) for i, r in ((7, .315), (11, .300))]
        for q in (.25, .9, 1.6, 2.2): p = C[9] + V((math.cos(q - .3), 0, math.sin(q - .3))) * .30; lathe([(.030, 0), (.030, .012), (.018, .022)], 'f_edge', at(p, V((math.cos(q - .3), 0, math.sin(q - .3)))), 8, 45)


def sword():
    if LEG:
        E = bz((-.185, .74), (-.15, 1.75), (-.280, 2.8), (-.240, 4.0), n=20) + bz((-.240, 4.0), (-.195, 5.0), (0, 5.90), n=10)[1:]; loft(E, mir(E), .100, .078, .078, BE, .5, lambda u: .026 * smooth((u - .08) / .05) * smooth((.80 - u) / .12), 40); z = 1.34
        for i in range(12): h = .065 + .050 * math.sin(i * PI / 11) + .016 * (i % 2); lz(0, z + h, .007 + .005 * math.sin(i * PI / 11), h, .026, .012); z += 2 * h + .045
    else:
        E = bz((-.185, .74), (-.15, 1.8), (-.285, 3.0), (-.225, 4.1), n=20) + bz((-.225, 4.1), (-.175, 5.0), (.03, 5.96), n=10)[1:]; S = bz((.185, .74), (.21, 1.8), (.19, 3.0), (.235, 3.9), n=20) + bz((.235, 3.9), (.205, 4.9), (.03, 5.96), n=10)[1:]; loft(E, S, .108, .062, .062, BK, .5, None, 40)
        hair([(0, 1.20), (.030, 1.62), (-.022, 2.02), (.034, 2.50), (-.020, 2.96), (.026, 3.42), (-.010, 3.86), (.012, 4.45)], .015, .048, .016)
        for y, z, dy, dz in ((.030, 1.62, .085, .30), (-.022, 2.02, -.095, .32), (.034, 2.50, .085, .34), (-.020, 2.96, -.110, .34), (.026, 3.42, .090, .32), (-.010, 3.86, -.085, .28)): hair([(y, z), (y + dy * .55, z + dz * .42), (y + dy, z + dz)], .010, .040, .022)
    hilt()


def spear():
    E = bz((-.075, 1.02), (-.42, 1.42), (-.36, 2.35), (-.24, 3.10), n=20) + bz((-.24, 3.10), (-.13, 3.85), (0, 4.62), n=10)[1:]; loft(E, mir(E), .140, .095, .095, MT, .5, lambda u: .024 * smooth((u - .14) / .06) * smooth((.66 - u) / .1), 42)
    if LEG: [lz(0, z, .015, h, .056, .016) for z, h in ((1.72, .10), (1.98, .13), (2.30, .16))]
    else: hair([(0, 1.55), (.012, 1.95), (-.010, 2.35), (.006, 2.85)], .018, .056, .016)
    lathe([(.100, .62), (.140, .70), (.140, .84), (.112, .94), (.085, 1.16)], 'f_steel', None, 14, 30); collar(.74, .158, .045); pole(-2.4, .66, .090, 'f_steel'); wound(-1.75, -.78, .100, 8) if LEG else None


def karambit():
    C = bz((.02, .50), (.16, 1.42), (-.40, 2.12), (-1.34, 1.86), n=22); fin(C, .50, .118, .110, MT, 24, .60, .74, .5, 0, .055); hair(bz((.03, .66), (.13, 1.40), (-.36, 1.98), (-1.06, 1.88), n=22)[4:19], .013, .059, .012); m = 'f_brass' if LEG else 'f_steel'
    plate([(-.25, .28), (-.22, .54), (-.05, .66), (.16, .60), (.19, .40), (.13, .28)], 0, .215, 'f_steel', bev=.022); [(rivet if LEG else bolt)(y, .45, .108, .034) for y in (-.09, .07)]; grip(-.52, .22, .090, .118, 'f_cloth' if LEG else 'f_leatherdk', .105, .013); spiral(.104, .132, -.50, .20, 6 if LEG else 5, .0085, 'f_brass' if LEG else 'f_edge'); ferrule(.245, m, .128); ferrule(-.545, m, .128)
    plate([(-.15, -.55), (.16, -.55), (.22, -.68), (.02, -1.06), (-.10, -1.02), (-.21, -.68)], 0, .10, 'f_steel', [[(-.095, -.655), (.10, -.655), (.115, -.70), (.005, -.90), (-.03, -.90), (-.115, -.70)]], .016)


def heavy():       # 고철 톱날 (게임의 Junkyard Ripper 처럼 둥근 톱날이 원래 날)
    c0, R, N = (0, 2.95), .98, 20; k = 2 * PI / N; P = []
    for i in range(N): a = k * i; P += [(c0[0] + R * math.cos(a), c0[1] + R * math.sin(a)), (c0[0] + (R + .175) * math.cos(a + k * .30), c0[1] + (R + .175) * math.sin(a + k * .30)), (c0[0] + (R + .02) * math.cos(a + k * .42), c0[1] + (R + .02) * math.sin(a + k * .42))]
    plate(P, 0, .050, 'f_edge', [circ(*c0, R - .12, 60)], .010); H = []
    for i in range(6): a0 = 2 * PI * i / 6; f = lambda r, a: (c0[0] + r * math.cos(a0 + a), c0[1] + r * math.sin(a0 + a)); H.append([f(.36, 0), f(.50, .10), f(.64, .25), f(.76, .46), f(.72, .52), f(.60, .32), f(.47, .17), f(.35, .08)])
    plate(circ(*c0, R - .06, 60), 0, .086, 'f_body' if LEG else 'f_black', H, .008); plate(circ(*c0, .80, 40), 0, .016, 's_glow', bev=.001)
    for s in (1, -1): plate([(-.17, .95), (-.21, 1.75), (-.13, 2.60), (-.16, 2.95), (0, 3.16), (.16, 2.95), (.13, 2.60), (.21, 1.75), (.17, .95)], s * .085, .070, 'f_steel', bev=.016)
    bolt(0, 2.95, .118, .085); bolt(0, 2.40, .118, .042); bolt(0, 1.30, .118, .050); collar(1.02, .185, .075); pole(-2.4, 1.05, .112, 'f_steel'); wound(-1.45, .55, .118, 12)


K.GROUP[0] = 'Weapon'; (sword, spear, karambit, heavy)[(TT - 1) // 2](); K.GROUP[0] = 'Deco'; (ring1, wing2, flag3, vine4, shards5, chain6, crown7, horn8)[TT - 1]()
for o in K.OBJ: o[1] = {'s_groove': 'f_black'}.get(o[1], o[1]); xform(o[0], Matrix.Translation((0, FRAME[2], 0)))
print('TRIS', TT, K.tris()); exec(rd('sword_out.py'))
