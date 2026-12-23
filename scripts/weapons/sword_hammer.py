# 헤비 레전더리·데이사이드 = 전쟁 망치 (2026-12-23 사용자가 사진 두 장으로 정함: 첫째 = 레전더리, 둘째 = 데이사이드). 견본, 게임 적용 전.
#   검은 돌쇠 몸 + 바랜 은금 테·네 갈래 별·가시, 데이사이드는 붉은 보석·발톱 뿔·여러 겹 가시.   단위 = 스터드, 전체 9.6, 자루 = +Z, 머리 길이 = Y, 앞 = +X, z 0 = 아래 가시 끝
#   blender -b --factory-startup -P sword_hammer.py -- <1~8> preview <out.png> [배율] [샘플]     1 레전더리 앞 / 2 옆 / 3 비스듬히, 4 데이사이드 앞 / 5 옆 / 6 비스듬히, 7·8 머리만 크게
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); I = sys.argv.index('--'); NO = int(sys.argv[I + 1]); rd = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read(); DAY = NO in (4, 5, 6, 8); VIEW = (NO - 1) % 3 if NO < 7 else 0
sys.argv[I + 1] = '3'; exec(rd('sword_line.py').split("\n\ndef d3():")[0]); from mathutils.geometry import delaunay_2d_cdt
S_, P_, G_ = 'h_stone', 'h_plate', 'h_trim'; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def done(bm, mat, ang=20, out=None):                               # out = 바깥 방향 (열린 껍데기가 뒤집히지 않게)
    o = finish(bm, mat, ang)
    if out is not None and sum((f.normal.dot(out) * f.area for f in o.data.polygons)) < 0: o.data.flip_normals()
    return o


def basis(p, w, v=(0, 0, 1)): w = V(w).normalized(); v = V(v); v = (v - w * v.dot(w)).normalized(); u = v.cross(w); return Matrix(((u.x, v.x, w.x, p[0]), (u.y, v.y, w.y, p[1]), (u.z, v.z, w.z, p[2]), (0, 0, 0, 1)))      # 로컬 x 옆, y 위, z 바깥


def star(M, R, r0, H, mat=G_, n=None, p=1.35, skirt=.05):             # 네 갈래 별·가시. R = (위, 오른, 아래, 왼) 길이, r0 = 안쪽 모서리, H = 솟은 높이 (크면 튀어나온 가시)
    n = n or (2 if H < .07 else 3 if H < .15 else 4); bm = bmesh.new(); D = [V((0, 1, 0)), V((1, 0, 0)), V((0, -1, 0)), V((-1, 0, 0))]; c = bm.verts.new((0, 0, H)); vs = {}; loop = []
    def g(k, v): return vs.setdefault(k, None) or vs.__setitem__(k, bm.verts.new(v)) or vs[k]
    for a in range(4):
        d = D[a]; L = R[a]; ridge = [g(('r', a, i), d * (L * (1 - i / n) ** 1.25) + V((0, 0, H * (1 - (1 - i / n) ** 1.25) ** p))) for i in range(n)] + [c]
        for s in (-1, 1):
            b = (a + s) % 4; q = D[b]; dg = (d + q) * r0 * .7071; ct = d * min(r0 * 1.35, L * .6) + q * r0 * .32; out = [ridge[0]]
            for i in range(1, n + 1): t = i / n; e = d * L * (1 - t) ** 2 + ct * 2 * t * (1 - t) + dg * t * t; out.append(g(('d', min(a, b), max(a, b)) if i == n else ('o', a, s, i), e))
            for i in range(n): bm.faces.new([out[i], out[i + 1], ridge[i + 1], ridge[i]] if i else [out[0], out[1], ridge[1]])
            loop += [(out[i], out[i + 1]) for i in range(n)]
    lo = {}
    for a, b in loop:
        for v in (a, b):
            if v not in lo: lo[v] = bm.verts.new((v.co.x * .96, v.co.y * .96, -skirt))
        bm.faces.new((a, b, lo[b], lo[a]))
    bm.transform(M); return done(bm, mat, 16, M.to_3x3() @ V((0, 0, 1)))


def ring(prof, mat=G_, seg=8, v=1., rot=0., ang=20, M=None):        # prof = [(r, z[, 골 비율])…]. v < 1 이면 네 방향만 튀어나온 별 단면
    bm = bmesh.new(); R = []
    for q in prof: r, z = q[:2]; w = q[2] if len(q) > 2 else v; R.append([bm.verts.new((r * (1 if k % 2 == 0 or w == 1 else w) * math.cos(rot + 2 * PI * k / seg), r * (1 if k % 2 == 0 or w == 1 else w) * math.sin(rot + 2 * PI * k / seg), z)) for k in range(seg)] if r > 1e-5 else [bm.verts.new((0, 0, z))])
    for a, b in zip(R, R[1:]):
        for k in range(seg): q = list(dict.fromkeys([a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]])); bm.faces.new(q)
    for r in (R[0], R[-1]):
        if len(r) > 2: bm.faces.new(r)
    if M: bm.transform(M)
    return done(bm, mat, ang)


def collar(z, r, h, k=.80, mat=G_, seg=8): ring([(r * k, z - h / 2), (r, z - h * .22), (r, z + h * .22), (r * k, z + h / 2)], mat, seg, rot=PI / 8 if seg == 8 else 0)      # 각진 고리


def rib(P, N, w, h, mat=G_, e=(0., 0.), sk=.035, pw=.7):              # 면 위를 달리는 세모 능선. e = 양 끝 굵기 비율 (0 = 뾰족)
    P = [V(p) for p in P]; n = len(P) - 1; bm = bmesh.new(); R = []; N = [V(q).normalized() for q in (N if isinstance(N, list) else [N] * (n + 1))]
    for i, (p, q) in enumerate(zip(P, N)):
        t = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); b = t.cross(q).normalized(); u = i / n; k = max(.04, min(1, e[0] + (1 - e[0]) * min(1, u * 2.6) ** pw, e[1] + (1 - e[1]) * min(1, (1 - u) * 2.6) ** pw)); R.append([bm.verts.new(x) for x in (p - b * w / 2 * k - q * sk, p - b * w / 2 * k, p + q * h * k, p + b * w / 2 * k, p + b * w / 2 * k - q * sk)])
    for a, b in zip(R, R[1:]):
        for k in range(4): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return done(bm, mat, 16, sum(N, V((0, 0, 0))))


def claw(P, r, mat=G_, n=5, flat=.7, up=(1, 0, 0), pw=1.35):         # 휘어 뾰족해지는 뿔·발톱 (마름모 단면)
    P = resample([V(p) for p in P], n); return tube(P, lambda i, a: max(.002, r * (1 - i / n) ** pw), mat, 4, flat=flat, up=up, ang=16)


def oct8(y, hx, z0, z1, cx, cz): return [V(q) for q in ((hx, y, z0 + cz), (hx, y, z1 - cz), (hx - cx, y, z1), (-hx + cx, y, z1), (-hx, y, z1 - cz), (-hx, y, z0 + cz), (-hx + cx, y, z0), (hx - cx, y, z0))]
def skin(R, mat, ang=20):                                           # 팔각 고리들을 이은 닫힌 몸
    bm = bmesh.new(); B = [[bm.verts.new(p) for p in r] for r in R]; n = len(R[0])
    for a, b in zip(B, B[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(B[0]); bm.faces.new(B[-1]); return done(bm, mat, ang)


def panel(Q, out, w=.035, wc=.05, d=.022, h=.012, mat=P_, m=7, barb=None, seed=0, cl=.30):        # 테 두른 판: 모서리로 갈수록 테가 뾰족하게 넓어지고, 안쪽 판은 깨진 면으로 울퉁불퉁
    Q = [V(q) for q in Q]; out = V(out).normalized(); W = ((Q[1] - Q[0]).length + (Q[2] - Q[3]).length) / 2; L = ((Q[3] - Q[0]).length + (Q[2] - Q[1]).length) / 2; w = min(w, W * .16, L * .16); wc = min(wc, W * .13, L * .13); rnd = random.Random(seed)
    at_ = lambda u, v, k=0.: (Q[0] * (1 - u / W) + Q[1] * u / W) * (1 - v / L) + (Q[3] * (1 - u / W) + Q[2] * u / W) * v / L + out * k; ts = [0, .09, .22, .46, .5, .54, .78, .91]; A, B = [], []
    for s in range(4):
        E, F = (W, L) if s % 2 == 0 else (L, W); c = w * .75
        for t in ts:
            a = c + t * (E - 2 * c); x = min(a, E - a) - c; o = w + wc * (1. if E <= max(W, L) * .999 or abs(W - L) < .02 else .45) * (1 - max(0, 1 - x / (cl * E)) ** 2) + (barb if barb and s in (1, 3) and t == .5 else 0); ao = a if t else 0; f = lambda a, o: ((a, o), (W - o, a), (W - a, L - o), (o, L - a))[s]; A.append(f(ao, 0)); B.append(f(a, o))
    bm = bmesh.new(); n = len(A); r0 = [bm.verts.new(at_(*p)) for p in A]; r1 = [bm.verts.new(at_(p[0] * .5 + q[0] * .5, p[1] * .5 + q[1] * .5, h)) for p, q in zip(A, B)]; r2 = [bm.verts.new(at_(*q, 0)) for q in B]; r3 = [bm.verts.new(at_(*q, -d - .006)) for q in B]
    for a, b in ((r0, r1), (r1, r2), (r2, r3)):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    done(bm, G_, 16, out); I_ = [(rnd.uniform(.22, .78) * W, rnd.uniform(.12, .88) * L) for _ in range(m)]; co, _, fs, *_ = delaunay_2d_cdt([V(q) for q in B] + [V(q) for q in I_], [], [list(range(n))], 1, 1e-6); bm = bmesh.new(); vs = [bm.verts.new(at_(p.x, p.y, -d + (0 if i < n else rnd.uniform(-.35, .75) * d))) for i, p in enumerate(co)]
    for f in fs: bm.faces.new([vs[i] for i in f])
    done(bm, mat, 6, out)


def gem(M, w, h, t):                                               # 깎은 붉은 보석 + 둘레 테
    bm = bmesh.new(); O = [(0, h), (w, 0), (0, -h), (-w, 0)]; a = [bm.verts.new((*p, 0)) for p in O]; b = [bm.verts.new((p[0] * .42, p[1] * .42, t)) for p in O]; z = [bm.verts.new((*p, -.05)) for p in O]
    for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i])); bm.faces.new((z[i], z[j], a[j], a[i]))
    bm.faces.new(b); bm.transform(M); done(bm, 'h_gem', 5, M.to_3x3() @ Z); bm = bmesh.new(); L = [[bm.verts.new((p[0] * k, p[1] * k, q)) for p in O] for k, q in ((1.42, -.05), (1.34, .012), (1.12, .034), (.98, -.01))]
    for x, y in zip(L, L[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((x[i], x[j], y[j], y[i]))
    bm.transform(M); done(bm, G_, 16, M.to_3x3() @ Z)


def moved(M, f, *a, **k):
    n0 = len(K.OBJ); f(*a, **k)
    for o in K.OBJ[n0:]: xform(o[0], M)


DIR = [V((math.cos(a), math.sin(a), 0)) for a in (0, PI / 2, PI, 3 * PI / 2)]; DG = [V((math.cos(a), math.sin(a), 0)) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]
def spikes(z, r, R, r0, H, dirs=DIR, tilt=0., **k): [star(basis(d * r + Z * z, d + Z * tilt), R, r0, H, **k) for d in dirs]      # 자루 둘레 네 방향 가시


def body(st):                                                      # 머리 가운데 몸 + 앞면 위의 점을 찾는 함수
    F = sorted([(y, *q) for y, *q in st] + [(-y, *q) for y, *q in st if y > 0]); skin([oct8(*q) for q in F], S_)
    def on(y, z, s=1):
        y = max(F[0][0], min(F[-1][0], y)); i = next(i for i in range(len(F) - 1) if F[i + 1][0] >= y); a, b = F[i], F[i + 1]; k = (y - a[0]) / (b[0] - a[0]); hx, z0, z1, cx, cz = (p + (q - p) * k for p, q in zip(a[1:], b[1:])); x = hx - cx * max(0, z0 + cz - z, z - z1 + cz) / cz; nz = -cx / cz if z < z0 + cz else cx / cz if z > z1 - cz else 0; return V((s * x, y, z)), V((s, 0, nz)).normalized()
    return on


def vein(on, P, w, h, mat=G_, e=(0, 0), n=8):                        # 앞뒤 면, 좌우 대칭으로 능선
    for s in (1, -1):
        for m in (1, -1): q = [on(p.y * m, p.z, s) for p in resample([(0, *p) for p in P], n)]; rib([a for a, _ in q], [b for _, b in q], w, h, mat, e)


def ends(y0, y1, a, b, seed, **k):                                  # 양 끝 덩어리의 여덟 옆판: a, b = 안쪽·바깥쪽 팔각 (hx, z0, z1, cx, cz)
    for m in (1, -1):
        A, B = oct8(m * y0, *a), oct8(m * y1, *b)
        for i in range(8): j = (i + 1) % 8; c = (A[i] + A[j] + B[i] + B[j]) / 4; o = (A[j] - A[i]).cross(B[i] - A[i]); o = o if o.dot(V((c.x, 0, c.z))) > 0 else -o; panel([A[i], B[i], B[j], A[j]], o, seed=seed + i + (m > 0) * 8, **k)


def head_L():
    on = body([(0, .400, -.47, .45, .15, .19), (.22, .395, -.43, .44, .15, .18), (.42, .385, -.375, .44, .15, .17), (.60, .375, -.43, .465, .15, .16)]); K8 = lambda s, c=(.18, .165): (.43 * s, -.555 * s, .555 * s, c[0] * s, c[1] * s)
    for m in (1, -1):
        skin([oct8(m * y, *K8(s)) for y, s in ((.56, .84), (.585, .90), (.645, .90), (.660, .865), (.735, .865), (.75, .90), (.80, .90))], S_)                       # 안쪽 띠
        for y in (.578, .800): skin([oct8(m * (y + d), *K8(s)) for d, s in ((-.022, .87), (-.012, .945), (.012, .945), (.022, .87))], G_)
        skin([oct8(m * y, *K8(s)) for y, s in ((.79, .93), (1.05, .93), (1.062, .90))], S_)
        E = basis((0, m * 1.060, 0), (0, m, 0)); panel([E @ V(p) for p in ((-.235, -.47, .02), (.235, -.47, .02), (.235, .47, .02), (-.235, .47, .02))], (0, m, 0), w=.030, wc=.055, mat=S_, m=12, seed=40 + m, d=.020); star(E @ Matrix.Translation((0, 0, .012)), (.28, .175, .28, .175), .060, .065, n=3)
        for s in (1, -1): panel([E @ V(p) for p in ((s * .245, -.50, 0), (s * .405, -.355, 0), (s * .405, .355, 0), (s * .245, .50, 0))], (0, m, 0), w=.022, wc=.03, mat=S_, m=4, seed=60 + m + s, d=.016)
        for i, p in enumerate(oct8(m * .835, *K8(1.))): d = V((p.x * .55, 0, p.z)).normalized(); claw([p - d * .06, p + d * .03 - Y * m * .005, p + d * .115 - Y * m * .035], .085, n=3, up=(0, 1, 0), flat=.8)       # 모서리 가시
    ends(.822, 1.075, K8(1.), K8(1.), 1, w=.024, wc=.034, barb=.030, m=5)
    for s in (1, -1): star(basis((s * .385, 0, .15), (s, 0, 0)), (.40, .54, .72, .54), .165, .235, n=5, skirt=.10, p=1.05)
    vein(on, bz((.03, -.47), (.13, -.14), (.30, -.02), (.60, -.16), n=14), .050, .040, e=(.5, .5), n=9)                                    # 아치 테 + 가시
    for P in (((.23, -.150), (.255, -.05), (.325, .015)), ((.33, -.100), (.40, -.055), (.47, -.040)), ((.44, -.09), (.47, -.155), (.455, -.21)), ((.60, .24), (.50, .235), (.43, .175)), ((.60, .02), (.55, .045), (.50, .03)), ((.60, .33), (.45, .345), (.31, .285)), ((.36, .33), (.34, .26), (.29, .225))): vein(on, P, .050, .036, e=(1, 0), n=3)
    for k in (0, 1): vein(on, bz((.13 + .10 * k, -.43 + .015 * k), (.22 + .09 * k, -.27 - .03 * k), (.36 + .06 * k, -.19 - .06 * k), (.60, -.25 - .08 * k), n=12), .070, .034, S_, e=(.6, .8), n=7)       # 아래 겹 아치
    for m in (1, -1): rib([(0, m * y, z + .002) for y, z in ((.60, .465), (.42, .442), (.22, .442), (.05, .452))], Z, .060, .030, e=(1, 0))
    ring([(.20, .42, .8), (.215, .455, .72), (.120, .505, .74), (.115, .535, .8), (.205, .580, .56), (.115, .640, .62), (.055, .780, .70), (.0, 1.02)], rot=0)


def neck_L(z):                                                     # z = 머리 바닥. 아래로 내려가며 고리·가시·고리
    ring([(.235, z + .10), (.250, z), (.160, z - .30), (.150, z - .42), (.205, z - .60), (.205, z - .72), (.150, z - .86), (.175, z - 1.05), (.150, z - 1.20), (.150, z - 1.60)], S_, rot=PI / 8)
    collar(z - .06, .300, .15, .70, P_); collar(z - .16, .245, .05); collar(z - .28, .305, .13, .66); spikes(z - .66, .198, (.28, .125, .40, .125), .075, .262, n=5, p=2.8)
    for d in DG: rib([d * r + Z * (z + q) for r, q in ((.150, -.36), (.205, -.62), (.160, -.82), (.178, -1.02))], [d] * 4, .042, .024, e=(.7, .7))
    collar(z - 1.10, .285, .15, .70); collar(z - 1.21, .205, .07); collar(z - 1.33, .215, .11, .78); spikes(z - 1.38, .145, (.05, .075, .22, .075), .045, .045); spikes(z - 1.38, .145, (.05, .060, .14, .060), .04, .035, DG)


def shaft(z0, z1, r, mat): lathe([(r, z0), (r, z1)], mat, None, 16, 60)


def tail_L():
    spikes(2.05, .140, (.24, .080, .06, .080), .05, .05); spikes(2.05, .140, (.15, .06, .06, .06), .04, .04, DG); collar(1.99, .215, .08); collar(1.84, .285, .14, .66)
    ring([(.150, 2.0), (.165, 1.70), (.185, 1.42), (.245, 1.10), (.225, .96), (.165, .62), (.10, .45)], S_, rot=PI / 8)
    for D, w in ((DIR, .060), (DG, .040)):
        for d in D: rib([d * r + Z * q for r, q in ((.165, 1.78), (.175, 1.58), (.195, 1.38), (.245, 1.16), (.245, 1.02), (.205, .82), (.170, .62), (.15, .50))], [d] * 8, w, .035, e=(1, .8))
    for d in DIR: claw([d * .18 + Z * 1.36, d * .245 + Z * 1.36, d * .295 + Z * 1.45], .040, n=3, up=(0, 0, 1)); claw([d * .15 + Z * .72, d * .215 + Z * .66, d * .260 + Z * .70], .040, n=3, up=(0, 0, 1))
    spikes(1.08, .238, (.46, .190, .46, .190), .090, .275, n=5, p=2.6)
    ring([(.135, .70, .55), (.215, .56, .62), (.150, .40, .66), (.080, .20, .70), (.0, 0.)], rot=0); spikes(.56, .11, (.20, .06, .22, .06), .035, .10)


def mid_L(z): collar(z, .185, .10); spikes(z, .160, (.23, .115, .23, .115), .055, .125, p=1.6)


def head_D():
    on = body([(0, .50, -.56, .52, .17, .21), (.24, .49, -.50, .505, .17, .20), (.46, .475, -.44, .505, .17, .19), (.72, .475, -.52, .53, .18, .18)]); K8 = lambda s: (.70 * s, -.80 * s, .80 * s, .42 * s, .30 * s)
    def scal(y, s, k=.94):                                          # 여덟 모서리 사이가 오목한 물결 단면
        A = oct8(y, *K8(s)); R = []
        for i in range(8): a, b = A[i], A[(i + 1) % 8]; c = (a + b) / 2; R += [a, V((c.x * k, y, c.z * k))]
        return R
    for m in (1, -1):
        skin([scal(m * y, s) for y, s in ((.64, .70), (.68, .82), (.735, .86), (.75, .80), (.80, .80), (.815, .87), (.90, .90))], S_); skin([scal(m * (.845 + d), s, .92) for d, s in ((-.028, .84), (-.014, .925), (.014, .925), (.028, .84))], G_)
        skin([oct8(m * y, *K8(s)) for y, s in ((.88, .94), (1.18, .94), (1.20, .86), (1.35, .72), (1.37, .60))], S_)
        for i, (p, q) in enumerate(zip(oct8(m * 1.17, *K8(.96)), oct8(m * 1.36, *K8(.76)))):                                       # 바깥 물매: 모서리 능선 + 오목한 테
            d = V((p.x * .6, 0, p.z)).normalized(); rib([p, (p + q) / 2 + d * .01, q], [d + Y * m * .5] * 3, .060, .040, e=(1, 1)); A2 = oct8(m * 1.36, *K8(.76)); b = A2[(i + 1) % 8]; c = (q + b) / 2 * .955; c.y = m * 1.355; rib([q, (q + c) / 2 * .985 + Y * m * .012, c, (b + c) / 2 * .985 + Y * m * .012, b], [d * .5 + Y * m] * 5, .050, .036, e=(1, 1)); claw([q - d * .03, q + d * .04 + Y * m * .02, q + d * .12 + Y * m * .055], .048, n=3, up=(0, 1, 0), flat=.8)
        E = basis((0, m * 1.365, 0), (0, m, 0)); panel([E @ V(p) for p in ((-.175, -.56, .03), (.175, -.56, .03), (.175, .56, .03), (-.175, .56, .03))], (0, m, 0), w=.034, wc=.050, mat=P_, m=10, seed=70 + m, d=.022); star(E @ Matrix.Translation((0, 0, .02)), (.22, .125, .22, .125), .045, .12)
        for s in (1, -1): panel([E @ V(p) for p in ((s * .19, -.55, 0), (s * .50, -.38, 0), (s * .50, .38, 0), (s * .19, .55, 0))], (0, m, 0), w=.028, wc=.05, mat=S_, m=6, seed=80 + m + s, d=.018)
        for i, p in enumerate(oct8(m * .915, *K8(1.))):
            d = V((p.x * .55, 0, p.z)).normalized(); big = i in (2, 3, 6, 7)
            if big: t = p.z > 0; u = Z if t else -Z; claw([p - u * .30 - d * .05 + Y * m * .13, p - u * .02 + d * .01 + Y * m * .12, p + u * (.15 if t else .20) + d * .03 + Y * m * (.03 if t else .10), p + u * (.36 if t else .42) + d * .02 - Y * m * (.10 if t else -.06)], .225, n=6, up=(1, 0, 0), flat=.60, pw=1.45); claw([p - d * .02 + Y * m * .22, p + u * .03 + d * .05 + Y * m * .27, p + u * .09 + d * .09 + Y * m * .34], .080, n=3, up=(1, 0, 0), flat=.7)
            else: claw([p - d * .08, p + d * .06, p + d * .19 - Y * m * .06], .115, n=4, up=(0, 1, 0), flat=.8); claw([p - d * .06 + Y * m * .24, p + d * .04 + Y * m * .26, p + d * .12 + Y * m * .30], .080, n=3, up=(0, 1, 0), flat=.8)
        for s in (1, -1): star(basis((s * .705, m * 1.05, 0), (s, 0, 0)), (.17, .08, .17, .08), .032, .075)
    ends(.90, 1.185, K8(1.), K8(1.), 101, w=.026, wc=.050, barb=.034, m=6)
    for s in (1, -1):
        B = basis((s * .485, 0, .28), (s, 0, 0)); star(B, (.44, .66, .94, .66), .190, .215, n=5, skirt=.12, p=.95); star(B @ Matrix.Rotation(PI / 4, 4, 'Z'), (.27, .30, .30, .27), .15, .13, n=3); gem(B @ Matrix.Translation((0, .0, .185)), .105, .185, .060)
        for m in (1, -1):
            for P, r in ((((.26, .02, .46), (.32, .18, .50), (.33, .36, .56), (.30, .50, .70)), .085), (((.38, .06, .40), (.44, .20, .39), (.46, .34, .43), (.45, .43, .52)), .062), (((.46, .02, -.22), (.52, .12, -.26), (.53, .20, -.34), (.50, .24, -.46)), .062)): claw([(s * x, m * y, z) for x, y, z in P], r, n=5, up=(1, 0, 0), flat=.8)       # 별에서 자라난 가시
    vein(on, bz((.10, -.38), (.22, -.06), (.44, .04), (.72, -.04), n=14), .050, .042, e=(.5, .7), n=9)
    for k in range(3): vein(on, bz((.17 + .10 * k, -.50 + .01 * k), (.26 + .09 * k, -.26 - .06 * k), (.42 + .06 * k, -.12 - .09 * k), (.72, -.14 - .10 * k), n=12), .072, .040, S_, e=(.6, .8), n=7)
    for P in (((.72, .30), (.60, .29), (.50, .22)), ((.72, .12), (.63, .15), (.56, .12)), ((.50, .00), (.53, .08), (.60, .13)), ((.72, .42), (.55, .42), (.40, .36)), ((.56, .02), (.60, -.06), (.58, -.12))): vein(on, P, .052, .038, e=(1, 0), n=3)
    ring([(.24, .46, .8), (.250, .53, .70), (.130, .60, .76), (.105, .70, .8), (.180, .76, .58), (.095, .83, .64), (.075, .90, .74), (.125, .95, .58), (.070, 1.02, .66), (.032, 1.18, .72), (.0, 1.42)], rot=0)
    spikes(.77, .10, (.15, .10, .10, .10), .045, .27, n=4, p=2.5, tilt=.25); spikes(.57, .12, (.14, .08, .14, .08), .05, .14, n=4)


def neck_D(z):
    ring([(.270, z + .12), (.260, z), (.180, z - .24), (.175, z - .42), (.215, z - .62), (.200, z - .80), (.165, z - .92), (.165, z - 1.2), (.155, z - 1.62)], S_, rot=PI / 8); collar(z - .02, .330, .12); collar(z - .13, .255, .08)
    ring([(.20, z - .14, .9), (.30, z - .24, .70), (.24, z - .33, .74), (.18, z - .40, .9)], rot=0); spikes(z - .24, .205, (.18, .17, .34, .17), .080, .30, n=5, p=2.6, tilt=.12); spikes(z - .22, .17, (.10, .10, .20, .10), .05, .17, DG, n=4, p=1.6)
    for d in DG: rib([d * r + Z * (z + q) for r, q in ((.180, -.36), (.190, -.50), (.215, -.62), (.205, -.76))], [d] * 4, .060, .035, e=(.8, .8))
    ring([(.19, z - .62, .9), (.33, z - .75, .68), (.26, z - .83, .72), (.17, z - .92, .9)], rot=0); spikes(z - .76, .215, (.20, .19, .42, .19), .090, .30, n=5, p=2.6, tilt=-.05); spikes(z - .74, .18, (.16, .11, .26, .11), .055, .20, DG, n=4, p=1.6)
    for d in DIR: gem(basis(d * .262 + Z * (z - .580), d + Z * .30), .056, .105, .03)
    collar(z - 1.10, .225, .09); collar(z - 1.27, .260, .13, .72); collar(z - 1.39, .200, .08); spikes(z - 1.42, .150, (.05, .080, .22, .080), .045, .05); spikes(z - 1.42, .150, (.05, .06, .14, .06), .04, .04, DG)


def mid_D(z):
    for s in (1, -1): collar(z + s * .16, .225, .10, .72); spikes(z + s * .14, .15, (.18 if s > 0 else .08, .10, .08 if s > 0 else .18, .10), .045, .125, n=4, p=1.6)
    ring([(.17, z - .12), (.185, z), (.17, z + .12)], S_, rot=PI / 8); spikes(z, .15, (.10, .055, .10, .055), .03, .06)


def tail_D():
    spikes(2.55, .150, (.22, .080, .06, .080), .05, .05); spikes(2.55, .150, (.14, .06, .06, .06), .04, .04, DG); collar(2.50, .205, .07); collar(2.37, .260, .13, .68); collar(2.27, .200, .07)
    ring([(.16, 2.5), (.170, 2.2), (.215, 1.90), (.235, 1.66), (.190, 1.45), (.170, 1.20), (.150, .92), (.10, .75)], S_, rot=PI / 8); ring([(.19, 2.04, .9), (.31, 1.88, .70), (.24, 1.80, .74), (.19, 1.74, .9)], rot=0)
    spikes(2.00, .165, (.28, .165, .22, .165), .075, .160, n=5, p=1.2); [gem(basis(d * .262 + Z * 2.09, d + Z * .35), .046, .085, .028) for d in DIR]; spikes(1.88, .19, (.10, .10, .20, .10), .05, .17, DG, n=4, p=1.6, tilt=-.2)
    spikes(1.60, .225, (.26, .19, .52, .19), .090, .315, n=5, p=2.6); spikes(1.62, .18, (.14, .10, .24, .10), .05, .18, DG, n=4, p=1.6)
    for d in DIR + DG: rib([d * r + Z * q for r, q in ((.215, 1.56), (.180, 1.20), (.150, .84))], [d] * 3, .052, .036, e=(1, .8))
    for d in DIR: claw([d * .15 + Z * 1.38, d * .22 + Z * 1.30, d * .285 + Z * 1.34], .046, n=3, up=(0, 0, 1)); claw([d * .14 + Z * 1.16, d * .20 + Z * 1.07, d * .260 + Z * 1.10], .042, n=3, up=(0, 0, 1))
    ring([(.13, 1.04, .55), (.255, .90, .58), (.165, .72, .64), (.095, .38, .70), (.0, 0.)], rot=0); spikes(.90, .12, (.20, .07, .40, .07), .04, .12, n=5)


if DAY: HS, ZC_ = 1.17, 7.94; head, neck, mid, tail = head_D, neck_D, mid_D, tail_D; zb = ZC_ - .56 * HS
else: HS, ZC_ = 1.36, 8.21; head, neck, mid, tail = head_L, neck_L, mid_L, tail_L; zb = ZC_ - .47 * HS
K.GROUP[0] = 'Head'; moved(Matrix.Translation((0, 0, ZC_)) @ Matrix.Scale(HS, 4), head); K.GROUP[0] = 'Shaft'; q = 1.12 if DAY else 1.20; moved(Matrix.Translation((0, 0, zb)) @ Matrix.Diagonal((q * 1.05, q * 1.05, q, 1)), neck, 0.); moved(Matrix.Diagonal((q * 1.05, q * 1.05, q, 1)), tail); shaft(2.4 if not DAY else 2.8, zb - 1.62, .148 if not DAY else .154, 'h_quilt' if DAY else 'h_wrap'); moved(Matrix.Translation((0, 0, 4.30 if DAY else 4.35)) @ Matrix.Scale(1.15, 4), mid, 0.); print('TRIS', NO, K.tris(), 'zb %.2f' % zb)
if VIEW: M = Matrix.Rotation(PI / 2, 4, 'Z') if VIEW == 1 else Matrix.Translation((0, 0, 4.8)) @ Matrix.Rotation(rad(-13), 4, 'X') @ Matrix.Rotation(rad(20), 4, 'Y') @ Matrix.Rotation(rad(25), 4, 'Z') @ Matrix.Translation((0, 0, -4.8)); MI = M.inverted()
else: MI = Matrix()
os.environ['YAW'] = '0'; cl = NO > 6; os.environ['FR'] = ('%f,3.6' % (ZC_ - .15) if VIEW < 2 else '8.0,4.2') if cl else '4.8,10.2' if VIEW < 2 else '4.75,10.0'; os.environ['RX'] = '1400' if cl else ('520', '360', '900')[VIEW]
o_ = rd('sword_out.py'); a_ = "sc.render.threads_mode = 'FIXED'"; assert o_.count(a_) == 1
o_ = o_.replace('AgX - Medium High Contrast', 'AgX - High Contrast'); exec(o_.replace(a_, "bpy.context.view_layer.update(); [setattr(q, 'matrix_world', MI @ q.matrix_world) for q in sc.objects if q.type in ('CAMERA', 'LIGHT')]; " + a_).replace('L((7, -5, 8), (0, 0, 3), 3.5, 900, (1, .95, .88))', 'L((6, -8, 13), (0, 0, 6), 2.4, 1700, (1, .94, .86))').replace('L((5, 7, 3), (0, 0, 3), 5, 320', 'L((9, 5, 5), (0, 0, 5), 5, 420').replace('L((-6, 3, 7), (0, 0, 3), 2.5, 700', 'L((-6, 4, 11), (0, 0, 6), 2.2, 1700'))
