# 자리 예약 장부 (2026-12-09) — 조각을 "놓기 전에" 이미 놓인 조각과 겹치는지 보고, 겹치면 줄이기·밀기·건너뛰기.
# shopstrip_build.py 가 exec 해서 LEDGER 를 만들고, obox·prism(cyl 포함)·lathe·gshell/shell 이 한 줄 고리로 부름.
# 기본 LEDGER.mode = "off" → 고리가 아무것도 안 함 (모양·속도 그대로). 빌드 앞에 바꿔서 씀:
#   LEDGER.reset("report")  겹침만 기록 (모양 그대로) → LEDGER.summary()
#   LEDGER.reset("fix")     놓을 때 고침. 정책 = LEDGER.opts(policy="shrink"|"push"|"skip"|"keep")
# 조각 = 볼록 다면체 (꼭짓점 + 면 법선 + 모서리 방향), 검사 = SAT. 오목 단면 prism·lathe·관은 볼록 껍질(approx) → 기록만, 고치지 않음.
# 장부는 Acc(모델)마다 따로 (버스 로컬·SFB/SFC 처럼 좌표계가 달라도 섞이지 않음). 빌드의 rng 는 절대 안 씀.
# 표시 (with LEDGER.opts(...): 안에서 놓인 조각에 붙음):
#   group="이름"  같은 그룹끼리는 검사 안 함 (한 소품을 이루는 상자들)
#   touch=True    맞닿기 규칙 — 파고듦 GAP(0.05) 까지 허용
#   bury=True     base=True 조각(땅·포장·받침) 속으로는 얼마든 묻혀도 됨
#   tag="column"  이음 규칙이 찾는 이름표 (아래 trim_seg·clear_cut). tag 가 있으면 mode off 여도 기록함.
# 이음 규칙:
#   a, b = LEDGER.trim_seg(A, a, b, gap=0.07)   보·관 끝을 tag 조각(기둥) 바깥 면 + gap 에서 끝냄
#   LEDGER.clear_cut(A, x0,x1,y0,y1,z0,z1, gcut) 판 상자 안에 든 tag 조각 자리를 cut 함수로 비움 (gshell 의 gcut, shopstrip 의 cut)
#   LEDGER.slab_box(A, mats, x0,x1,y0,y1,z0,z1)  obox 판을 tag 조각 자리를 뺀 상자 여러 개로 놓음
import sys
import numpy as np
from mathutils import Vector

_PRIM = {"obox", "box", "ybox", "prism", "cyl", "lathe", "gshell", "shell", "bar", "hbeam", "tube", "tube_path", "hsweep",
         "bolts", "column", "_hook", "obox_hook", "prism_hook", "lathe_hook", "cells", "slab_box", "<lambda>"}


def _u(v):
    v = np.asarray(v, dtype=float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else None


def _dedupe(dirs):
    out = []
    for d in dirs:
        d = _u(d)
        if d is None:
            continue
        if all(abs(float(d @ e)) < 0.9999 for e in out):
            out.append(d)
    return out


def _hull2(P):
    """2D 볼록 껍질 (반시계)."""
    P = sorted(set((round(a, 9), round(b, 9)) for a, b in P))
    if len(P) < 3:
        return P
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


class Piece:
    __slots__ = ("V", "N", "E", "lo", "hi", "lt", "ht", "grp", "touch", "bury", "base", "tag", "approx", "src", "kind", "data", "idx")

    def __init__(self, V, N, E, kind, approx=False, data=None):
        self.V = np.asarray(V, dtype=float); self.N = np.array(_dedupe(N)).reshape(-1, 3); self.E = np.array(_dedupe(E)).reshape(-1, 3)
        self.lo, self.hi = self.V.min(0), self.V.max(0)
        self.lt, self.ht = tuple(self.lo.tolist()), tuple(self.hi.tolist())
        self.kind, self.approx, self.data = kind, approx, data


class Ledger:
    TOL = 0.005        # 이보다 얕은 파고듦은 맞닿음(수치 오차)으로 봄
    GAP = 0.05         # touch 표시 조각끼리 허용하는 파고듦 / 고칠 때 띄우는 틈
    DEEP = 0.06        # 겹침 검사(overlap_check, 0.03 줄임)가 잡기 시작하는 깊이 — 보고용
    CELL = 4.0
    MIN_H = 0.01       # 줄였을 때 이보다 얇아지면 건너뜀

    def __init__(self):
        self.mode = "off"; self._st = []; self.reset("off")

    # ---- 상태 ----
    def reset(self, mode="off"):
        self.mode = mode
        self.books = {}            # id(A) → (pieces, grid)
        self.hits, self.fixed, self.skipped = [], [], []
        self._st = [dict(group=None, touch=False, bury=False, base=False, tag=None, policy="shrink")]
        self._gid = 0

    @property
    def on(self):
        return self.mode != "off"

    @property
    def active(self):
        return self.mode != "off" or self._st[-1]["tag"] is not None

    class _Opts:
        def __init__(s, L, kw):
            s.L, s.kw = L, kw

        def __enter__(s):
            d = dict(s.L._st[-1]); d.update(s.kw)
            if d.get("group") is True:                   # group=True → 이 with 블록만의 새 그룹
                s.L._gid += 1; d["group"] = "g%d" % s.L._gid
            s.L._st.append(d); return s.L

        def __exit__(s, *a):
            s.L._st.pop()

    def opts(self, **kw):
        return Ledger._Opts(self, kw)

    def group(self, name=True, **kw):
        kw["group"] = name
        return Ledger._Opts(self, kw)

    # ---- 기록 ----
    def _src(self):
        f, out = sys._getframe(2), []
        while f is not None and len(out) < 3:
            n = f.f_code.co_name
            if n not in _PRIM and not n.startswith("build_"):
                out.append(n)
            if n.startswith("build_"):
                break
            f = f.f_back
        return ">".join(reversed(out)) or "?"

    def _book(self, A):
        return self.books.setdefault(id(A), ([], {}))

    def _keys(self, p):
        c = self.CELL
        i0, i1 = np.floor(p.lo / c).astype(int), np.floor(p.hi / c).astype(int)
        for i in range(i0[0], i1[0] + 1):
            for j in range(i0[1], i1[1] + 1):
                for k in range(i0[2], i1[2] + 1):
                    yield (i, j, k)

    def _stamp(self, p):
        s = self._st[-1]
        p.grp, p.touch, p.bury, p.base, p.tag = s["group"], s["touch"], s["bury"], s["base"], s["tag"]
        p.src = self._src() if self.on else ""

    def _add(self, A, p):
        P, G = self._book(A)
        p.idx = len(P); P.append(p)
        for k in self._keys(p):
            G.setdefault(k, []).append(p.idx)

    def _near(self, A, p):
        P, G = self._book(A)
        seen = set()
        for k in self._keys(p):
            for i in G.get(k, ()):
                if i in seen:
                    continue
                seen.add(i); q = P[i]
                if p.grp is not None and p.grp == q.grp:
                    continue
                a0, a1, b0, b1 = p.lt, p.ht, q.lt, q.ht
                if b0[0] <= a1[0] and b0[1] <= a1[1] and b0[2] <= a1[2] and a0[0] <= b1[0] and a0[1] <= b1[1] and a0[2] <= b1[2]:
                    yield q

    # ---- SAT ----
    @staticmethod
    def sat(p, q):
        """→ None(떨어짐) 또는 (깊이, 축, 누구 축 'p'|'q'|'e', p 를 밀 방향 부호)."""
        C = np.cross(p.E[:, None, :], q.E[None, :, :]).reshape(-1, 3)
        ln = np.linalg.norm(C, axis=1); C = C[ln > 1e-9] / ln[ln > 1e-9, None]
        Ax = np.concatenate((p.N, q.N, C))
        pp, qq = p.V @ Ax.T, q.V @ Ax.T
        p0, p1, q0, q1 = pp.min(0), pp.max(0), qq.min(0), qq.max(0)
        ov = np.minimum(p1, q1) - np.maximum(p0, q0)
        if ov.min() <= 0:
            return None
        k = int(ov.argmin()); np_, nq = len(p.N), len(q.N)
        who = "p" if k < np_ else ("q" if k < np_ + nq else "e")
        return (float(ov[k]), Ax[k], who, 1.0 if p0[k] + p1[k] >= q0[k] + q1[k] else -1.0)

    def _exempt(self, p, q):
        """깊이와 상관없이 검사 안 하는 짝 (같은 그룹·묻힘)."""
        return (p.grp is not None and p.grp == q.grp) or (p.bury and q.base) or (q.bury and p.base)

    def _allowed(self, p, q, d):
        return d <= self.TOL or ((p.touch or q.touch) and d <= self.GAP)

    def _conflicts(self, A, p):
        out = []
        for q in self._near(A, p):
            if self._exempt(p, q):
                continue
            r = self.sat(p, q)
            if r is not None and not self._allowed(p, q, r[0]):
                out.append((q, r))
        return out

    def _note(self, p, conf):
        for q, r in conf:
            c = (p.lo + p.hi) / 2
            self.hits.append((round(float(r[0]), 4), p.src, q.src, p.kind, q.kind, p.approx or q.approx,
                              tuple(round(float(v), 2) for v in c)))

    # ---- 고치기 (자기 면 축으로만) ----
    def _own_cut(self, p, q, gap):
        """p 의 면 축 중 q 와 겹침이 가장 얕은 축 → (축 번호, 줄일 쪽 +1/-1, 양). 겹침이 없으면 None."""
        best = None
        for k, a in enumerate(p.N):
            pp, qq = p.V @ a, q.V @ a
            p0, p1, q0, q1 = pp.min(), pp.max(), qq.min(), qq.max()
            ov = min(p1, q1) - max(p0, q0)
            if ov <= 0:
                return None
            hi_cut, lo_cut = p1 - (q0 - gap), (q1 + gap) - p0       # + 끝을 q 앞까지 / - 끝을 q 뒤까지
            for side, amt in ((1, hi_cut), (-1, lo_cut)):
                if amt > 0 and (best is None or amt < best[2]):
                    best = (k, side, amt)
        return best

    def _fix_loop(self, A, p, make, policy):
        """make(param) → Piece. param 을 고쳐 가며 겹침이 없어질 때까지 (4번). → 최종 param 또는 None(건너뜀)."""
        par = p.data
        for _ in range(4):
            conf = self._conflicts(A, p)
            if not conf:
                return par, p
            if policy == "keep" or p.approx or any(q.approx for q, _ in conf):
                self._note(p, conf); return par, p
            if policy == "skip":
                self.skipped.append(p.src); return None, None
            q, r = max(conf, key=lambda t: t[1][0])
            if r[2] == "e":                                # 모서리끼리 축 → 자기 면으로 못 고침, 기록만
                self._note(p, conf); return par, p
            cut = self._own_cut(p, q, self.GAP)
            if cut is None:
                self.skipped.append(p.src); return None, None
            par2 = self._apply(p, par, cut, policy)
            if par2 is None:
                self.skipped.append(p.src); return None, None
            par = par2; p2 = make(par); self._stamp(p2); p2.src = p.src; p = p2
        if self._conflicts(A, p):
            self.skipped.append(p.src); return None, None
        return par, p

    def _apply(self, p, par, cut, policy):
        k, side, amt = cut
        if p.kind == "obox":
            c, ax, h = par
            a = ax[k]; c = c.copy(); h = list(h)
            if policy == "push":
                c -= a * side * amt
            else:
                if 2 * h[k] - amt < self.MIN_H:
                    return None
                h[k] -= amt / 2; c -= a * side * amt / 2
            return (c, ax, h)
        if p.kind == "prism":
            prof, P, t0, t1, td, off = par
            a = p.N[k]
            if policy == "push":
                return (prof, P, t0, t1, td, off - a * side * amt)
            if abs(float(a @ td)) < 0.999:               # 줄이기는 길이 방향(t)으로만
                return None
            sgn = side * (1.0 if float(a @ td) > 0 else -1.0)
            if sgn > 0:
                t1 -= amt
            else:
                t0 += amt
            return None if t1 - t0 < self.MIN_H else (prof, P, t0, t1, td, off)
        return None

    # ---- 고리 (shopstrip_build·memorial_build 가 부름) ----
    @staticmethod
    def _obox_piece(par):
        c, ax, h = par
        s = [np.array([-1., 1.]) * h[i] for i in range(3)]
        V = [c + ax[0] * a + ax[1] * b + ax[2] * d for a in s[0] for b in s[1] for d in s[2]]
        p = Piece(V, ax, ax, "obox", data=par)
        return p

    def obox_hook(self, A, c, ax, ay, az, hx, hy, hz):
        """→ (c, hx, hy, hz) 그대로/고친 값, 또는 None (놓지 말 것)."""
        par = (np.array(tuple(c), float), [np.array(tuple(v), float) for v in (ax, ay, az)], [hx, hy, hz])
        p = self._obox_piece(par); self._stamp(p)
        if self.mode == "fix":
            par, p = self._fix_loop(A, p, self._obox_piece, self._st[-1]["policy"])
            if par is None:
                return None
        elif self.mode == "report":
            self._note(p, self._conflicts(A, p))
        self._add(A, p)
        if np.any(par[0] != np.array(tuple(c), float)) or list(par[2]) != [hx, hy, hz]:
            self.fixed.append(p.src)
            return Vector(tuple(par[0])), par[2][0], par[2][1], par[2][2]
        return c, hx, hy, hz

    @staticmethod
    def _prism_piece(par):
        prof, P, t0, t1, td, off = par
        hull = _hull2(prof)
        approx = len(hull) != len(set((round(a, 9), round(b, 9)) for a, b in prof))
        V = [np.array(P(a, b, t), float) + off for a, b in hull for t in (t0, t1)]
        n, N, E = len(hull), [td], [td]
        for i in range(n):
            p0 = np.array(P(*hull[i], t0), float); p1 = np.array(P(*hull[(i + 1) % n], t0), float)
            e = p1 - p0; E.append(e); N.append(np.cross(e, td))
        return Piece(V, N, E, "prism", approx=approx, data=par)

    def prism_hook(self, A, prof, P, t0, t1, tdir):
        """→ (P, t0, t1) 또는 None."""
        par = (prof, P, t0, t1, np.array(tuple(tdir), float), np.zeros(3))
        p = self._prism_piece(par); self._stamp(p)
        if self.mode == "fix":
            par2, p = self._fix_loop(A, p, self._prism_piece, self._st[-1]["policy"])
            if par2 is None:
                return None
            if par2 is not par:
                self.fixed.append(p.src)
            par = par2
        elif self.mode == "report":
            self._note(p, self._conflicts(A, p))
        self._add(A, p)
        _, P0, t0, t1, _, off = par
        if np.any(off != 0):
            o = tuple(off.tolist())
            P = lambda a, b, t, _P=P0, _o=o: tuple(x + y for x, y in zip(_P(a, b, t), _o))
        return P, t0, t1

    def points_hook(self, A, pts, axis=None, kind="hull"):
        """lathe·관처럼 점 구름으로만 아는 조각: 축 정렬 + (있으면) 축 방향 상자로 감쌈 → 기록만 (approx)."""
        V = np.array([tuple(p) for p in pts], float)
        ax = [np.array((1., 0, 0)), np.array((0, 1., 0)), np.array((0, 0, 1.))]
        if axis is not None:
            a = _u(tuple(axis)); s = _u(np.cross(a, (1, 0, 0) if abs(a[0]) < 0.9 else (0, 0, 1))); ax = [s, a, np.cross(a, s)]
        lo, hi = (V @ np.array(ax).T).min(0), (V @ np.array(ax).T).max(0)
        c = sum(ax[i] * (lo[i] + hi[i]) / 2 for i in range(3)); h = (hi - lo) / 2
        p = self._obox_piece((c, ax, list(h))); p.kind, p.approx = kind, True; self._stamp(p)
        if self.mode == "report" or self.mode == "fix":
            self._note(p, self._conflicts(A, p))
        self._add(A, p)

    def cells(self, A, xs, ys, zs, G):
        """칸 격자(gshell/shell) 찬 칸을 z 줄로 합쳐 상자로 기록. 같은 껍데기끼리는 한 그룹."""
        self._gid += 1
        with self.opts(group="shell%d" % self._gid, base=True):
            nz = G.shape[2]
            for i in range(G.shape[0]):
                for j in range(G.shape[1]):
                    row = G[i, j]
                    k = 0
                    while k < nz:
                        if row[k] == 0:
                            k += 1; continue
                        k0 = k
                        while k < nz and row[k] != 0:
                            k += 1
                        c = np.array(((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, (zs[k0] + zs[k]) / 2))
                        h = [(xs[i + 1] - xs[i]) / 2, (ys[j + 1] - ys[j]) / 2, (zs[k] - zs[k0]) / 2]
                        p = self._obox_piece((c, [np.array((1., 0, 0)), np.array((0, 1., 0)), np.array((0, 0, 1.))], h))
                        self._stamp(p)
                        if self.mode != "off":
                            self._note(p, self._conflicts(A, p))
                        self._add(A, p)

    # ---- 이음 규칙 ----
    def _tagged(self, A, tag):
        return [p for p in self._book(A)[0] if p.tag == tag]

    @staticmethod
    def _inside_range(p, o, d):
        """선 o + d·t 가 볼록 조각 p 안에 있는 t 구간 (없으면 None). 면 법선 = 꼭짓점 투영 범위로 판 두 장씩."""
        lo, hi = -1e18, 1e18
        for a in p.N:
            pv = p.V @ a; m0, m1 = pv.min(), pv.max()
            od, dd = float(o @ a), float(d @ a)
            if abs(dd) < 1e-12:
                if od < m0 - 1e-9 or od > m1 + 1e-9:
                    return None
                continue
            ta, tb = (m0 - od) / dd, (m1 - od) / dd
            lo, hi = max(lo, min(ta, tb)), min(hi, max(ta, tb))
        return (lo, hi) if lo <= hi + 1e-9 else None

    def trim_seg(self, A, a, b, gap=0.0, tag="column"):
        """a→b 막대의 양 끝이 tag 조각 속에 있으면, 그 조각(이어진 조각 포함) 바깥 면 + gap 까지 끝을 당김."""
        a = np.array(tuple(a), float); b = np.array(tuple(b), float)
        L = float(np.linalg.norm(b - a)); d = (b - a) / L
        T = self._tagged(A, tag)

        def walk(o, dv):
            t = 0.0; moved = True
            while moved:
                moved = False
                for p in T:
                    r = self._inside_range(p, o, dv)
                    if r and r[0] <= t + 1e-9 and r[1] > t + 1e-9:
                        t = r[1]; moved = True
            return t
        ta = walk(a, d); tb = walk(b, -d)
        ta = ta + gap if ta > 0 else 0.0; tb = tb + gap if tb > 0 else 0.0
        return Vector(tuple(a + d * ta)), Vector(tuple(b - d * tb))

    def clear_cut(self, A, x0, x1, y0, y1, z0, z1, cut, tag="column", pad=0.0):
        """판 상자와 겹치는 tag 조각마다 (조각 범위 ∩ 판) 를 cut(x0,x1,y0,y1,z0,z1) 로 비움. 돌린 조각은 범위 상자로."""
        n = 0
        for p in self._tagged(A, tag):
            lo = np.maximum(p.lo - pad, (x0, y0, z0)); hi = np.minimum(p.hi + pad, (x1, y1, z1))
            if np.all(hi - lo > 1e-6):
                cut(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]); n += 1
        return n

    def slab_box(self, A, mats, x0, x1, y0, y1, z0, z1, tag="column", pad=0.0):
        """y 두께 판 (x0..x1, z0..z1) 을 tag 조각 자리를 뺀 상자들로 놓음 (box 를 여러 번)."""
        holes = []
        for p in self._tagged(A, tag):
            if p.lo[1] < y1 and p.hi[1] > y0:
                hx0, hx1, hz0, hz1 = max(p.lo[0] - pad, x0), min(p.hi[0] + pad, x1), max(p.lo[2] - pad, z0), min(p.hi[2] + pad, z1)
                if hx1 > hx0 and hz1 > hz0:
                    holes.append((hx0, hx1, hz0, hz1))
        X = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
        Z = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
        fill = [[not any(h[0] <= (X[i] + X[i + 1]) / 2 <= h[1] and h[2] <= (Z[k] + Z[k + 1]) / 2 <= h[3] for h in holes)
                 for k in range(len(Z) - 1)] for i in range(len(X) - 1)]
        n = 0
        for i in range(len(X) - 1):                        # z 줄로 합침
            k = 0
            while k < len(Z) - 1:
                if not fill[i][k]:
                    k += 1; continue
                k0 = k
                while k < len(Z) - 1 and fill[i][k]:
                    k += 1
                box(A, mats, X[i], X[i + 1], y0, y1, Z[k0], Z[k]); n += 1
        return n

    # ---- 보고 ----
    def summary(self, top=12):
        H = self.hits
        deep = [h for h in H if h[0] > self.DEEP]
        exact = [h for h in H if not h[5]]
        lines = ["ledger %s: pieces %d, hits %d (>%.2f %d, 볼록 정확 %d), fixed %d, skipped %d" % (
            self.mode, sum(len(b[0]) for b in self.books.values()), len(H), self.DEEP, len(deep), len(exact),
            len(self.fixed), len(self.skipped))]
        by = {}
        for h in H:
            k = (h[1], h[2], h[5]); e = by.setdefault(k, [0, 0.0, h[6]]); e[0] += 1; e[1] = max(e[1], h[0])
        for k, (n, mx, at) in sorted(by.items(), key=lambda t: -t[1][1])[:top]:
            lines.append("  %-38s x %-38s %s n%-4d max %.3f at %s" % (k[0][:38], k[1][:38], "~" if k[2] else "=", n, mx, at))
        return "\n".join(lines)


LEDGER = Ledger()
