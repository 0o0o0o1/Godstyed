# 터지는 장면의 움직임: build(burst_render 의 이름들, 'fx' | 'mist') → 시각 t 의 메시를 놓는 함수
import math
import numpy as np
from burst_time import *
PI = math.pi
def back(x, k=1.9): x = np.clip(x, 0, 1) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2      # 살짝 넘쳤다 돌아오는 커짐


def between(g): return lambda lo, hi: lo if g == 'u' else hi if g == 'd' else lo + (hi - lo) * MID[g]      # 언커먼 값과 데이사이드 값 사이
def form(g, P, r):                                                  # 가운데 세 등급의 떼 모양 → (태어남, 시작 각도, 도는 각도, 끝 거리, 끝 높이, 시작 거리, 시작 높이).  언커먼 = 그냥 흩어짐, 데이사이드 = 큰 나비에서
    n = P['n']; i = np.arange(n); U = r.uniform; (R0, R1), (z0, z1) = P['R'], P['top']; sw = U(*P['sweep'], n)
    if g == 'r':                                                    # 레어: 두 줄기가 꼬이며 솟는 소용돌이 (아래는 좁고 위로 갈수록 넓게)
        k = (i // 2 + .5) / (n / 2); return .02 + .16 * k + U(0, .015, n), i % 2 * PI + .25 + 4.4 * k - sw + U(-.10, .10, n), sw, R0 + (R1 - R0) * k ** 1.15, z0 + (z1 - z0) * k ** .7, np.full(n, .35), 3.1 + U(-.4, .4, n)
    if g == 'e':                                                    # 에픽: 좌우로 갈라져 하나는 위로 하나는 아래로 (때린 사람이 보면 X 자, 기운 고리와 같은 결)
        end = i % 2 * PI + .25 + U(-.95, .95, n); R = R0 + (R1 - R0) * r.permutation((i + .5) / n) ** .8; z = 4.1 + np.where(i // 2 % 2, 1, -1) * (R * .60 * np.cos(end - .25) * np.where(i % 2, -1, 1) + .3); return .02 + .13 * i / n + U(0, .02, n), end - sw, sw, R, np.clip(z, z0, z1) + U(-.25, .25, n), np.full(n, .35), 3.1 + U(-.5, .5, n)
    a = n - P['second']; k = np.where(i < a, (i + .5) / a, (i - a + .5) / P['second']); two = i >= a      # 레전더리: 먼저 낮고 넓게 → 한 박자 뒤 그 가운데서 높은 기둥
    b = np.where(two, P['wave'] + .16 * k, .02 + .10 * k) + U(0, .02, n); end = 2.39996 * i + U(-.2, .2, n); R = np.where(two, 1.3 + 3.5 * k, R0 + (R1 - R0) * r.permutation(k * (i < a) + (i >= a) * .5) ** .8); z = np.where(two, 10.4 - 4.4 * k, z0 + (z1 - z0) * U(0, 1, n)); return b, end - sw, sw, R, z, np.where(two, .25, .35), np.where(two, 4.0, 3.1) + U(-.4, .4, n)


def build(G, what):
    g = G['GR']; P = GRADE[g]; big = g == 'd'; r = np.random.default_rng(dict(u=41, r=43, e=47, l=53, d=77)[g]); mid = between(g); add, raw, card, unit, curl, basis, mtx, glit, shards, MA, EYE = (G[k] for k in 'add raw card unit curl basis mtx glit shards MA EYE'.split()); U = r.uniform
    if what == 'mist': return mist(G, P, big, r, mid)
    n = P['n']; idx = np.arange(n)

    # ---- 큰 나비 (데이사이드) ----
    zb = unit(np.array([.46, -.84, .30])); yb = np.array([-.03, .30, .95]); yb = unit(yb - (yb @ zb) * zb); BB = np.stack([np.cross(yb, zb), yb, zb], 1)
    def big_at(t): k = np.asarray(t, 'f8') - BIG_AT; e = 1 - np.exp(-np.maximum(k, 0) / .055); p = np.stack([0 * e, 9.2 + .3 * e, 3.0 + 3.0 * e + .5 * np.clip(k - .4, 0, 1)], -1); return p, BIG_S * (.22 + .78 * back(k / .19, 1.5))
    def big_pt(S, t): p, s = big_at(t); return p + np.einsum('ij,nj->ni', BB, G['wing_pt'](*S[:4], t - BIG_AT, big_ang)) * np.asarray(s)[..., None]
    front = lambda d: 1 - d / 1.22                                   # 뿌리에서 거리 d 인 자리가 가루가 되는 때 (0~1)

    # ---- 퍼지는 나비 떼: 나선 (한쪽으로만 돎) ----
    S = P['S'][0] + (P['S'][1] - P['S'][0]) * r.random(n) ** 2.1; S[:2 if not big else 4] = P['S'][1] * U(.88, 1.06, 2 if not big else 4); L = U(*P['life'], n); R = P['R'][0] + (P['R'][1] - P['R'][0]) * r.permutation((idx + .5) / n) ** .85; zt = P['top'][0] + (P['top'][1] - P['top'][0]) * r.permutation((idx + .5) / n); rate = U(3.6, 5.6, n) * (.42 / (S + .16)) ** .35; ph0 = r.random(n)
    if big: Z = G['seeds']('c', n, r); b = BIG_BREAK + front(Z[4]) * BIG_D * .8 + U(-.02, .05, n); W0 = big_pt(Z, b) - np.array([0, 9., 0]); r0, a0, z0 = np.hypot(W0[:, 0], W0[:, 1]), np.arctan2(W0[:, 1], W0[:, 0]), W0[:, 2]; R = np.maximum(R, r0 + 1.6); fa = 2.39996 * idx + U(-.3, .3, n); sw = P['sweep'][0] + ((fa - a0 - P['sweep'][0]) % (2 * PI)) / (2 * PI) * (P['sweep'][1] - P['sweep'][0])      # 끝에서 사방으로 고르게 퍼지도록 도는 각도를 나눔
    else: q = idx / n; b = .02 + .13 * q + U(0, .02, n); a0 = 2.39996 * idx + U(-.25, .25, n); sw = U(*P['sweep'], n); r0 = np.full(n, .35); z0 = 3.1 + U(-.5, .5, n)
    if g in MID: b, a0, sw, R, zt, r0, z0 = form(g, P, r)
    Hh = zt - z0
    def path(i, t):
        u = np.maximum(t - b[i], 0) / L[i]; e = (1 - np.exp(-3.8 * u)) / .978; rr = r0[i] + (R[i] - r0[i]) * e + .5 * u; a = a0[i] + sw[i] * (1 - np.exp(-2.3 * u)) / .9; z = z0[i] + Hh[i] * (1 - np.exp(-2.6 * u)) / .926 + .7 * u * u + .13 * np.sin(2 * PI * (ph0[i] + rate[i] * (t - b[i]) - .3)) * np.minimum(1, u * 5) * (S[i] / .4); return np.stack([rr * np.cos(a), 9 + rr * np.sin(a), np.maximum(z, .75)], -1)
    def frame(i, t): h = .02; p0, p1, p2 = path(i, t - h), path(i, t), path(i, t + h); acc = (p2 - 2 * p1 + p0) / h / h; acc[..., 2] = 0; return p1, basis(p0, p2, 2 * h, 1.1, np.clip(acc * .012, -.7, .7))
    ph = lambda i, t: ph0[i] + rate[i] * (t - b[i]); tds, Dds = .50, .48

    # ---- 가루 (미리 자리·때를 정해 두고 나이만 계산) ----
    BAG = []
    def dust(p, v, t0, life, size, br): BAG.append((p, v, t0, life, size, br))
    m = 46 if not big else 40; i = np.repeat(idx, m); u = r.random(len(i)) ** 1.5 * .8; t0 = b[i] + u * L[i]; p = path(i, t0); v = (path(i, t0 + .02) - p) / .02; dust(p + r.normal(0, .10, p.shape), v * .16 + r.normal(0, .5, p.shape), t0, U(.22, .62, len(i)), U(.016, .046, len(i)), U(.7, 1.5, len(i)))      # 지나간 길
    m = 46 if not big else 34; X = G['seeds']('a', n * m, r); i = np.repeat(idx, m); t0 = b[i] + (tds + front(X[4]) * Dds) * L[i]; p, B = frame(i, t0); loc = G['wing_pt'](*X[:4], ph(i, t0), G['KA']['ang']); dust(p + np.einsum('nij,nj->ni', B, loc) * S[i][:, None], (path(i, t0 + .02) - p) / .02 * .30 + r.normal(0, .45, p.shape), t0, U(.22, .60, len(i)), U(.020, .050, len(i)), U(.9, 1.7, len(i)))      # 날개 끝에서부터 흩어지는 가루
    m = P['dust']; d = unit(r.normal(0, 1, (m, 3)) * [1, 1, .75] + [0, .15, .12]); sp = P['ring'] * 3.2 * r.random(m) ** .6; dust(np.tile(CEN, (m, 1)) + d * .5, d * sp[:, None], U(0, .05, m), U(.25, .75, m), U(.018, .055, m), U(.8, 2., m))
    if big:
        m = 3000; X = G['seeds']('c', m, r); t0 = BIG_BREAK + front(X[4]) * BIG_D + U(-.015, .03, m); p = big_pt(X, t0); c, _ = big_at(t0); o = p - c; v = unit(o) * U(1.5, 6.5, m)[:, None] + np.stack([-o[:, 1], o[:, 0], 0 * t0], 1) * 1.1 + r.normal(0, .6, p.shape); dust(p, v, t0, U(.30, .95, m), U(.018, .058, m), U(.8, 1.9, m))
        m = 500; X = G['seeds']('c', m, r); t0 = U(BIG_AT + .06, BIG_BREAK, m); dust(big_pt(X, t0), r.normal(0, .5, (m, 3)) + [0, 0, -.6], t0, U(.2, .5, m), U(.015, .035, m), U(.6, 1.3, m))      # 펼쳐 있는 동안 떨어지는 서리

    # ---- 칼 둘레에 모인 나비 → 적에게 ----
    ng = P['gather']; fr = np.linspace(.30, .92, max(ng - 1, 1)) + (0 if ng > 3 else -.12); ga = np.arange(ng) * 2.4 + .6; gs = U(.17, .23, ng) * (1.25 if big else 1.)
    def on_blade(i, t):
        if i == ng - 1: h, d = sword_at(1.); return h + d * 5.0 + np.array([.05, 0, .1])      # 마지막 한 마리는 찌른 자리에서 나옴
        h, d = sword_at(sval(t - .03)); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, d); a = ga[i] + 2.6 * t * (1 + .15 * i); q = .74 + .12 * math.sin(3.1 * t + i); return h + d * (5.4 * fr[i] + .22 * math.sin(2.2 * t + 2 * i)) + (x * math.cos(a) + y * math.sin(a)) * q
    def gat(i, t):
        if t <= HIT: return on_blade(i, t)
        k = min(1, (t - HIT) / -HIT); e = k ** 1.7; p = on_blade(i, HIT) if i < ng - 1 else on_blade(i, t); q = p * (1 - e) + CEN * e; a = ga[i] + 5 * k; w = 1.15 * math.sin(PI * k) * (.8 if i < ng - 1 else 1.5); return q + np.array([math.cos(a), -.25, math.sin(a)]) * w
    for i in range(ng):
        t0 = HIT + r.random(16) * -HIT; p = np.array([gat(i, x) for x in t0]); dust(p + r.normal(0, .07, p.shape), r.normal(0, .5, p.shape), t0, U(.08, .22, 16), U(.018, .038, 16), U(1., 1.8, 16))
        if i < ng - 1: t0 = U(-.95, HIT, 26); p = np.array([gat(i, x) for x in t0]); dust(p + r.normal(0, .08, p.shape), r.normal(0, .25, p.shape) + [0, 0, -.35], t0, U(.2, .5, 26), U(.012, .026, 26), U(.6, 1.2, 26))

    # ---- 얼음 조각 ----
    def tang(k, d): a = unit(np.cross(d, unit(r.normal(0, 1, (k, 3))))); return a, np.cross(d, a)
    def spray(k, t0, speed, size, life, c=CEN, fwd=.35):             # 사방으로 튀는 결정 (찌른 쪽으로 조금 더)
        d = unit(r.normal(0, 1, (k, 3)) * [1, .9, .75] + [0, fwd, .22]); ln = size * (.28 + .95 * r.random(k) ** 2.4); a, b_ = tang(k, d); return dict(t0=t0 + U(0, .03, k), d=d, sp=speed * U(.35, 1., k), ln=ln, w=ln * U(.07, .15, k), life=life * U(.6, 1.15, k), a=a, b=b_, wob=U(-5, 5, k), c=c)
    def broken(t0, nr, rad, arcs, life, dens, c=CEN, sz=1., thin=1.):         # 깨진 얼음 고리: 끊긴 호 몇 도막, 조각은 고리 결을 따라 누운 바늘 (바깥으로 뻗은 톱니 금지)
        nr = unit(np.array(nr, 'f8')); x = unit(np.cross(nr, [0, 1, .1])); y = np.cross(nr, x); A, W = [], []
        for s0, span in arcs:
            k = int(span / 360 * dens); q = np.sort(r.random(k)); A.append(np.radians(s0 + span * q)); W.append(np.sin(PI * np.clip(q, .04, .96)) ** .6)
        A, W = np.concatenate(A), np.concatenate(W); k = len(A); ln = sz * (.35 + 1.5 * r.random(k) ** 2.2) * (.45 + .75 * W); return dict(ring=1, t0=t0 + U(0, .02, k), A=A, x=x, y=y, nr=nr, R=rad * (1 + r.normal(0, .055, k)), ln=ln, w=ln * U(.06, .13, k) * thin, life=life * U(.7, 1.15, k), skew=r.normal(0, .30, k), lift=r.normal(0, .16, k) * sz, roll=U(0, 6.3, k), wob=U(-4, 4, k), c=c)
    ICES = [spray(P['shard'], 0., P['ring'] * 5.2, mid(1.5, 2.0), mid(.42, .55)), broken(.015, (.12, -.42, .90), P['ring'], [(8, 96), (128, 48), (196, 104), (322, 26)], mid(.40, .50), mid(78, 130), sz=mid(1., 1.35))]
    if g == 'r': up = spray(30, 0., 46, 2.3, .52); up['d'] = unit(np.stack([.62 * up['d'][:, 0], .62 * up['d'][:, 1], .75 + .45 * np.abs(up['d'][:, 2])], 1)); up['a'], up['b'] = tang(30, up['d']); up['w'] *= .72; ICES[0] = up; ICES.append(spray(P['shard'] - 30, 0., P['ring'] * 5.2, 1.5, .44))      # 레어: 조각이 거의 다 위로 솟구침
    if g in 'el': ICES.append(broken(.04, (.72, .06, .69), P['ring'] * (1.2 if g == 'e' else 1.1), [(-40, 112), (86, 46), (146, 112), (272, 34)], .62, 138, np.array([0, 9., 5.2 if g == 'e' else 5.4]), 1.45, .6))      # 에픽부터: 옆으로 가파르게 기운 고리 하나 더 (첫 고리와 엇갈림)
    if g == 'l': ICES += [broken(P['wave'] + .02, (-.10, -.36, .93), 4.9, [(-20, 90), (96, 62), (190, 100)], .52, 88, np.array([0, 9., 6.8]), 1.3, .7), spray(26, P['wave'], 22, 1.4, .48, np.array([0, 9., 5.4]), 0.)]      # 두 번째 물결: 더 높은 자리에서
    if big: ICES += [broken(BIG_BREAK + .06, (.46, -.70, .52), 5.6, [(30, 70), (140, 105), (285, 40)], .42, 90, np.array([0, 9.3, 5.6]), 1.1), spray(30, BIG_BREAK + .05, 26, 1.3, .5, np.array([0, 9.3, 5.8]), 0.)]
    ns = int(mid(16, 26)); sd = unit(r.normal(0, 1, (ns, 3)) * [1, .8, .8] + [0, .1, .1]); sd[:, 2] = np.maximum(sd[:, 2], -.10); sd = unit(sd); sl = U(.9, 2.6, ns) * mid(1, 1.6); sq = U(.6, 1.6, ns)

    def fx(t):
        X, F, K, base = [], [], [], 0
        for p, v, t0, life, size, br in BAG:                         # 가루
            a = t - t0; m = (a > 0) & (a < life)
            if not m.any(): continue
            a, q = a[m], a[m] / life[m]; p = p[m] + v[m] * ((1 - np.exp(-3.2 * a)) / 3.2)[:, None] + curl(p[m], t0[m]) * (.55 * a ** 1.3)[:, None]; p[:, 2] = np.maximum(p[:, 2] - .55 * a * a, .06); al = np.clip((1 - q) * 1.7, 0, 1) * (.72 + .28 * np.sin(40 * a + 9 * t0[m])); w = np.clip(br[m] - .7, 0, 1)[:, None]; c = np.array([.24, .60, 1.]) * (1 - w) + np.array([.88, .98, 1.]) * w; x, f, k = glit(p, size[m] * (1.25 - .7 * q), np.concatenate([c * 1.25, al[:, None]], 1)); X.append(x); F.append(f + base); K.append(k); base += len(x)
        if X: add(raw(np.concatenate(X), np.concatenate(F), np.concatenate(K), MA))
        X, F, K, base = [], [], [], 0
        for s in ICES:                                               # 얼음 조각·깨진 고리
            a = t - s['t0']; q = a / s['life']; m = (a > 0) & (q < 1)
            if not m.any(): continue
            a, q = a[m], q[m]; ln, w = s['ln'][m] * np.minimum(1, a / .035 + .35) * np.clip((1 - q) * 2.2, 0, 1) ** .7, s['w'][m] * np.clip((1 - q) * 1.6, 0, 1)
            if 'ring' in s: A = s['A'][m] + .55 * (1 - np.exp(-a / .16)); rr = s['R'][m] * (.18 + .82 * (1 - np.exp(-a / .062))) + .8 * q; o = s['x'] * np.cos(A)[:, None] + s['y'] * np.sin(A)[:, None]; tg = np.cross(s['nr'], o); p = s['c'] + o * rr[:, None] + s['nr'] * (s['lift'][m] * (1 + 3 * q))[:, None]; sk = s['skew'][m] * (1 + 1.6 * q); ax = unit(tg * np.cos(sk)[:, None] + o * np.sin(sk)[:, None] + s['nr'] * (.25 * s['skew'][m])[:, None]); an = s['roll'][m] + s['wob'][m] * a; b0 = unit(np.cross(ax, s['nr'])); sd_ = b0 * np.cos(an)[:, None] + np.cross(ax, b0) * np.sin(an)[:, None]
            else: p = s['c'] + s['d'][m] * (.5 + s['sp'][m] * (1 - np.exp(-6.5 * a)) / 6.5)[:, None]; an = s['wob'][m] * a; ax = unit(s['d'][m] + s['a'][m] * (.9 * an * q)[:, None]); sd_ = unit(np.cross(ax, s['b'][m] * np.cos(an)[:, None] + s['a'][m] * np.sin(an)[:, None] + 1e-4)); p[:, 2] -= 5.0 * a * a
            p[:, 2] = np.maximum(p[:, 2], .12); x, f, k = shards(p, ax, sd_, ln, w, .92 * np.clip((1 - q) * 3, 0, 1)); X.append(x); F.append(f + base); K.append(k); base += len(x)
        if 0 < t < .16: q = t / .16; e = 1 - (1 - q) ** 2; p = CEN + sd * (sq + e * sl * 1.5)[:, None]; a, _ = np.cross(sd, [0, 0, 1.]), 0; x, f, k = shards(p, sd, unit(a), sl * (.4 + .9 * q) * (1 - q) ** .4, .030 * np.ones(ns), np.full(ns, 1 - q ** 2)); k[:, :3] = (.85, .97, 1.); X.append(x); F.append(f + base); K.append(k); base += len(x)      # 바늘처럼 뻗는 빛줄
        if X: add(raw(np.concatenate(X), np.concatenate(F), np.concatenate(K), MA))
        to = lambda c, k: c + unit(EYE - c) * k
        for t0, c, s, ro in [(HIT, to(sword_at(1.)[0] + sword_at(1.)[1] * 5., .8), 1.1, .9), (0., to(CEN, 1.7), P['flash'], .0)] + ([(BIG_BREAK + .03, to(np.array([0, 9.3, 6.0]), 1.2), 3.4, 1.2)] if big else []):      # 번쩍임 (3장)
            k = (t - t0) / .09
            if -1e-6 <= k < .99: card('flash', c, s * (.62 + .60 * max(k, 0) ** .5), ro + .10 * k, (1.35, 1.7, 1.9, [1., .85, .38][min(2, int(k * 3 + 1e-6))]))
        if t < 0:                                                    # 모인 나비
            for i in range(ng):
                if i == ng - 1 and t < HIT - 1e-6: continue
                h = .012; p0, p1, p2 = (gat(i, t + d) for d in (-h, 0, h)); k = max(0, (t - HIT) / -HIT); B = basis(p0[None], p2[None], 2 * h, 1.3)[0]; add(G['fly_a'](i * .37 + t * (3.4 if t < HIT else 7)), mtx(p1, B, gs[i] * (1 - .35 * k)), (0, 1 + 1.6 * k, 1, 1))
        a = (t - b) / L
        for i in np.nonzero((a > 0) & (a < 1))[0]:                   # 퍼지는 떼
            i_ = np.array([i]); p, B = frame(i_, np.array([t])); s = S[i] * float(back((t - b[i]) / .10, 1.4) * .85 + .15); add(G['fly_a'](ph(i, t)), mtx(p[0], B[0], s), (float(np.clip((a[i] - tds) / Dds, 0, 1)), 1 + 1.1 * math.exp(-(t - b[i]) / .10), 1, 1))
        if big and BIG_AT <= t < BIG_BREAK + BIG_D * 1.02:            # 큰 나비
            p, s = big_at(t); ms = G['KC']['fly'](t - BIG_AT); add(G['join'](ms, G['CM']), mtx(p, BB, float(s)), (float(np.clip((t - BIG_BREAK) / BIG_D, 0, 1)), 1 + 1.3 * math.exp(-(t - BIG_AT) / .07) + .5 * math.exp(-abs(t - BIG_BREAK) / .05), 1, 1))
    return fx


def mist(G, P, big, r, mid):                                             # 찬 김 + 바닥 서리 (빛은 합칠 때 입힘)
    add, card, mtx, EYE = G['add'], G['card'], G['mtx'], G['EYE']; n = P['mist']; U = r.uniform; a = np.arange(n) * 2.399 + U(-.4, .4, n); R = P['mistR'] * (.35 + .75 * ((np.arange(n) + .5) / n) ** .7); b = U(.0, .16, n) + (np.arange(n) % 2) * (BIG_BREAK - .02 if big else P.get('wave', 0.)); L = U(.85, 1.25, n) * (1. if not big else np.where(np.arange(n) % 2, 1.40, 1.12)) * (1.08 if 'wave' in P else 1.); s0 = U(1.5, 2.3, n) * mid(1, 1.35); rot = U(0, 6.3, n); vr = U(.2, .7, n); nb = int(mid(5, 8))
    pa = U(0, 6.3, nb); pz = U(.2, 1.4, nb)
    def fx(t):
        if t > 0:
            e = min(1, .45 + .55 * (1 - math.exp(-t / .05))); T1 = TIME[G['GR']][1] - .02; al = min(1, t / .05) * float(np.clip((T1 - t) / .55, 0, 1)); al > .003 and add(G['quad']['floor'], mtx(np.array([0, 9.1, .03]), np.eye(3), P['floor'] * e), (1, 1, 1, 1.25 * al))
        o = []
        for i in range(n):
            q = (t - b[i]) / L[i]
            if 0 < q < 1: e = 1 - math.exp(-3.4 * q); an = a[i] + .75 * e; s = s0[i] * (.55 + .85 * e); o.append((np.array([R[i] * e * math.cos(an), 9 + R[i] * e * math.sin(an), .35 + s * .42 + .5 * q]), 'mist%d' % (i % 4), s, rot[i] + vr[i] * e, (.02 + mid(.42, .32) * q ** 1.6, 0, .62 * min(1, q / .06) * (1 - q) ** mid(.8, .7), 1)))
        for i in range(nb):                                          # 터지는 순간 솟는 짧은 김
            q = (t - .01 - .01 * i) / .42
            if 0 < q < 1: e = 1 - math.exp(-4 * q); w = 1.5 * e * mid(1, 1.7); o.append((CEN + np.array([w * math.cos(pa[i]), .5 * math.sin(pa[i]), pz[i] * e]), 'mist%d' % ((i + 1) % 4), (1.2 + 1.7 * e) * mid(1, 1.6), pa[i] + .8 * e, (.03 + .60 * q, 0, .70 * (1 - q), 1)))
        for p, k, s, ro, c in o: card(k, p, s, ro, c)
    return fx
