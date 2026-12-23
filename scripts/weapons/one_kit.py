# 한손무기 3종(one_katana·one_rapier·one_mace)이 함께 쓰는 앞부분: 도구 이어받기, 재질 짝, 곡선, 그리기.   견본, 게임 적용 전.
#   점 = (가운데에서 옆으로 몇 픽셀, 높이 픽셀), 100 픽셀 = 1, 높이 0 = 맨 위 · 1132 = 맨 아래. 견본은 9.6 으로 그림 (게임에 넣을 때 한손 크기로 줄일 것)
AXE_ = open(os.path.join(HERE, 'sword_axe.py'), encoding='utf-8').read(); exec(AXE_.split("\n\ndef axe_1():")[0]); wmat.GL.update(k=1.05, grad=(3.0, 9.6), zc=2.6, ns=.50, bare=.06)
OLD_ = G_; G_, C_, L_, E_ = {1: ('gl_rust', 'gl_rustdk', 'gl_hide', 'gl_rust'), 2: ('gl_iron', 'gl_dark', 'gl_hide2', 'gl_edge')}.get(TIER, ('x_trim', 'x_black', 'x_hide', 'x_edge')); B1 = 'gl_steel' if TIER < 3 else 'x_steel'
for f_ in (star, ring, collar, rib, claw): f_.__defaults__ = tuple(G_ if d == OLD_ else d for d in f_.__defaults__)


def cr(P, k=5):                                                     # 점들을 지나는 매끈한 곡선
    f3 = len(P[0]) == 3; P = [V(p) if f3 else V((0, *p)) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): o += [(b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * .5 for t in (i / k for i in range(k))]
    return [tuple(q) if f3 else tuple(q)[1:] for q in o + [P[-1]]]
def horn(A, B, t=.22, mats=None, n=14, be=.05, bs=.05): edge(cr(A), cr(B), t, be, bs, mats or (G_, E_), n)      # 뿌리에서 자라나 휘며 뾰족해지는 뿔 (A·B = 양쪽 선, 끝점은 같음)
def ribbon(P, w, x=0., n=16, k=0., mat='x_cloth', torn=.8): flat_(G(cr(P)), lambda u, s: w * (1 + .16 * math.sin(7 * u + k + s)) * (1 if u < torn else max(.02, 1 - ((u - torn) / (1 - torn)) ** (1.6 if s else .7))) + .001, .030, n, x, mat, be=.008, h1=.9)      # 해진 천 자락



def fil(P, r, mat=None, seg=5, n=14, p=.75, flat=1., up=None, tip=.0, ang=40):      # 가늘어지는 줄기·꽃술 (P = 3차원 점, 단위 = 100 픽셀)
    Q = resample([V(q) for q in cr([V(q) for q in P], 6)], n); return tube(Q, lambda i, a: max(.0025, r * max(0, 1 - i / n) ** p + (tip if i >= n - 1 else 0)), mat or G_, seg, flat=flat, up=up, ang=ang)
def pol(a, P): return [(r * math.cos(a), r * math.sin(a), z(y)) for r, y in P]      # 둘레 각도 a 에서 (반지름, 높이 픽셀) 점들
def petal(a, P, w, th=.030, mat=None, n=12, pw=.8):                  # 뒤로 말리는 가는 꽃잎: 둘레 방향으로 넓고 얇음
    Q = resample([V(q) for q in cr(pol(a, P), 6)], n); f = lambda u: w * (math.sin(PI * min(1., .10 + u * .90)) ** pw) + .004; bm = bmesh.new(); T = V((-math.sin(a), math.cos(a), 0)); R = []
    for i, q in enumerate(Q): d = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); N_ = T.cross(d).normalized(); u = i / n; e = f(u); h = th * (1 - .8 * u); R.append([bm.verts.new(v) for v in (q + T * e, q + N_ * h - T * 0, q - T * e, q - N_ * h * .5)])
    for A, B in zip(R, R[1:]):
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return done(bm, mat or C_, 30)
def shard(p, q, r, mat='x_ice', k=.30, seg=5, fl=.62, r0=.35, rot=0.):      # 길쭉한 결정: p 에서 q 로 자람, k 자리에서 가장 굵음
    p, q = V(p), V(q); L = (q - p).length; w = (q - p).normalized(); u = (X - w * X.dot(w)); u = u.normalized() if u.length > .1 else Y; v = w.cross(u); M = Matrix(((u.x * fl, v.x, w.x, p.x), (u.y * fl, v.y, w.y, p.y), (u.z * fl, v.z, w.z, p.z), (0, 0, 0, 1))); return ring([(r * r0, 0), (r, L * k), (r * .62, L * (k + (1 - k) * .55)), (0, L)], mat, seg, rot=rot, ang=10, M=M)
def vane(P, w, t=.10, x=0., mats=None, pk=.38, n=26, root=.35, lean=0., be=.04):      # 얇은 칼날 꽃잎: 가운데 줄 P 를 따라 가다 pk 자리에서 가장 넓고 끝은 바늘처럼. lean = 끝으로 갈수록 앞뒤로 벌어짐
    Q = resample([V((0, *p)) for p in cr(P, 7)], n); f = lambda u: w * ((root + (1 - root) * math.sin(PI / 2 * min(1, u / pk))) if u < pk else max(0, 1 - ((u - pk) / (1 - pk)) ** 1.55)) * 88 + .10; A, B = [], []
    for i, q in enumerate(Q): d = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); v = V((0, -d.z, d.y)); u = i / n; A.append((q + v * f(u) * 1.15)[1:]); B.append((q - v * f(u) * .85)[1:])
    A[-1] = B[-1] = tuple(Q[-1])[1:]; k0 = len(K.OBJ); edge(A, B, t, be, be, mats or (C_, G_), n, x=x)
    if lean:
        for o in K.OBJ[k0:]:
            for v in o[0].data.vertices: q = min(range(n + 1), key=lambda i: (v.co.y - g(*Q[i][1:])[0]) ** 2 + (v.co.z - g(*Q[i][1:])[1]) ** 2); v.co.x += lean * (q / n) ** 1.5
def pt(x, y, d=0.): return (d, x / 100, z(y))
def cloth(P, w, x=0., n=22, mat='x_cloth'): flat_(G(cr(P)), lambda u, s: w * ((.35 + .65 * min(1, u * 2.4)) if u < .74 else (.03 + .97 * max(0, 1 - (u - .74) / .26) ** (.55 if s else 1.5))) + .001, .026, n, x, mat, be=.006, h1=.95)      # 바람에 날리는 천: 묶인 쪽은 좁고 끝은 비스듬히 찢김

def show(f):
    global M, MI
    K.GROUP[0] = 'Weapon'; moved(Matrix.Scale(9.6 / 11.32, 4), f); print('TRIS', TIER, K.tris())
