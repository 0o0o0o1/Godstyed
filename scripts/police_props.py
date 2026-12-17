# 경찰서 소품 (2026-12-17, docs/zones/Town_이어서할일.md ⑦-18) — police_build.py 의 build() 끝에서 exec → props(AS, seed, cull).
# police_layout.PROPS 286개를 size() 상자 안에 만듦 (충돌 = 그 상자). 모양은 hospital_props·office_props 를 보고 옮겨 씀 (exec 안 함).
# 틀: 소품마다 Fr((x, f, z), yaw) — u 오른쪽, v 앞(+v), w 위. 상자 가장자리에서 PE(0.03) 들임 → 벽·이웃 소품과 안 닿음.
# 면 규칙 (coplanar_check·overlap_check 기준값을 안 늘리려고):
#   · 부품끼리는 닿기만 (파고들기 금지). 닿는 두 면은 "작은 면이 큰 면 안에 다 들어가게" → 작은 면을 PK 가 자동으로 뺌 (HIDDEN 0).
#   · 바닥에 닿는 면(월드 아래 방향, y = 바닥)은 자동으로 뺌.
#   · 겉에 붙인 판은 두께 0.06 이상 (SAME 은 같은 방향 면이 0.05 안에서 겹칠 때).
#   · 둥근 것·비스듬한 것(관·각기둥·돌린 상자)은 PK 밖이라 닿는 뚜껑은 손으로 끔.
# 벽에 거는 것(게시판·지도·TV·화면)과 책상 위 모니터는 위로만 상자를 넘음 (바닥 자리는 그대로 → 문짝 AVOID 와 안 겹침).
PP_RGB = {"laminate": (.70, .68, .64), "seat": (.18, .20, .24), "paper": (.86, .85, .80), "screen": (.05, .06, .07), "fabric": (.36, .40, .45),
          "leather": (.30, .23, .18), "paint": (.52, .55, .56), "box": (.62, .52, .38), "china": (.86, .86, .83), "rubber": (.08, .08, .08),
          "cloth": (.78, .76, .70), "soil": (.22, .17, .12), "vend": (.50, .22, .20)}
PP_UVSC = {"laminate": (6., 6.), "seat": (4., 4.), "paper": (3., 3.), "screen": (4., 4.), "fabric": (5., 5.), "leather": (5., 5.), "paint": (6., 6.),
           "box": (4., 4.), "china": (4., 4.), "rubber": (3., 3.), "cloth": (4., 4.), "soil": (6., 6.), "vend": (7., 7.)}
# glass·dark·white 는 건물도 쓰는 키라 UVSC 를 안 바꿈 (exec 순서에 따라 건물 UV 가 달라지지 않게)
RGB.update(PP_RGB); UVSC.update(PP_UVSC)
PE = 0.03
PP_WARN = []


def _pp_rot(pt, rot):
    if not rot:
        return pt
    a = math.radians(rot[0]); c, s = math.cos(a), math.sin(a)
    du, dv = pt[0] - rot[1], pt[1] - rot[2]
    return (rot[1] + du * c - dv * s, rot[2] + du * s + dv * c)


def _pp_inside(poly, q):
    n = len(poly); sg = 0
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        cr = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if abs(cr) < 1e-5:
            continue
        s = 1 if cr > 0 else -1
        if sg and s != sg:
            return False
        sg = s
    return True


FK = {"-u": (0, 0), "+u": (0, 1), "-v": (1, 0), "+v": (1, 1), "-w": (2, 0), "+w": (2, 1)}


class PK:
    """소품 하나의 부품 모음. b() = 틀 안 축 정렬 상자 (rot = (도, 회전 중심 u, v) 면 w 축으로 돌림)."""
    def __init__(s, fr, kind, floor):
        s.fr, s.kind, s.parts, s.floor = fr, kind, [], floor
        s.ext = [0.0, 0.0, 0.0, 0.0, 0.0]                             # 상자 부품이 닿은 |u| |v| 최대, w 최대 (넘침 검사)

    def b(s, mat, u0, u1, v0, v1, w0, w1, rot=None, drop=()):
        s.parts.append([mat, (min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1), min(w0, w1), max(w0, w1)), rot, set(drop)])

    def W(s, p):                                   # 틀 → 월드
        return s.fr.p(*p)

    def _resolve(s):
        P = s.parts; n = len(P); T = 1e-4
        for i in range(n):
            for j in range(i + 1, n):
                a, b = P[i], P[j]; A_, B_ = a[1], b[1]
                if a[2] == b[2]:                                     # 같은 돌림 무리 = 축 정렬
                    ov = [min(A_[2 * k + 1], B_[2 * k + 1]) - max(A_[2 * k], B_[2 * k]) for k in range(3)]
                    if all(o > T for o in ov):
                        PP_WARN.append((s.kind, "파고듦", A_, B_)); continue
                    for k in range(3):
                        for (p, q, fp, fq) in ((a, b, "+", "-"), (b, a, "+", "-")):
                            if abs(p[1][2 * k + 1] - q[1][2 * k]) > T:
                                continue
                            o = [m for m in range(3) if m != k]
                            if not all(ov[m] > T for m in o):
                                continue
                            ax = "uvw"[k]
                            pin = all(p[1][2 * m] >= q[1][2 * m] - T and p[1][2 * m + 1] <= q[1][2 * m + 1] + T for m in o)
                            qin = all(q[1][2 * m] >= p[1][2 * m] - T and q[1][2 * m + 1] <= p[1][2 * m + 1] + T for m in o)
                            if pin:
                                p[3].add(fp + ax)
                            elif qin:
                                q[3].add(fq + ax)
                            elif ov[o[0]] * ov[o[1]] > .01:
                                PP_WARN.append((s.kind, "반쯤 닿음", p[1], q[1]))
                else:                                                # 다른 무리: 위아래로만 쌓음
                    for (p, q) in ((a, b), (b, a)):
                        if abs(p[1][5] - q[1][4]) > T:
                            continue
                        fp = s._foot(p); fq = s._foot(q)
                        if all(_pp_inside(fp, c) for c in fq):
                            q[3].add("-w")
                        elif all(_pp_inside(fq, c) for c in fp):
                            p[3].add("+w")
                        else:
                            bp = (min(c[0] for c in fp), max(c[0] for c in fp), min(c[1] for c in fp), max(c[1] for c in fp))
                            bq = (min(c[0] for c in fq), max(c[0] for c in fq), min(c[1] for c in fq), max(c[1] for c in fq))
                            if bp[0] < bq[1] and bq[0] < bp[1] and bp[2] < bq[3] and bq[2] < bp[3]:
                                PP_WARN.append((s.kind, "쌓기 어긋남", p[1], q[1]))

    def _foot(s, p):
        u0, u1, v0, v1 = p[1][:4]
        return [_pp_rot(c, p[2]) for c in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]

    def emit(s, A):
        s._resolve()
        base = s.floor
        for mat, bx, rot, drop in s.parts:
            for c in ((bx[0], bx[2]), (bx[1], bx[2]), (bx[1], bx[3]), (bx[0], bx[3])):
                q = _pp_rot(c, rot); s.ext[0] = max(s.ext[0], abs(q[0])); s.ext[1] = max(s.ext[1], abs(q[1]))
            s.ext[2] = max(s.ext[2], bx[5])
        for mat, bx, rot, drop in s.parts:
            M = mat if isinstance(mat, dict) else {"*": mat}
            for key, (k, hi) in FK.items():
                if key in drop:
                    continue
                m = M.get(key, M.get("*"))
                if not m:
                    continue
                o = [x for x in range(3) if x != k]
                c = bx[2 * k + hi]
                pts = []
                for (i, jj) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]; q[k] = c; q[o[0]] = bx[2 * o[0] + i]; q[o[1]] = bx[2 * o[1] + jj]
                    uu, vv = _pp_rot((q[0], q[1]), rot)
                    pts.append(s.W((uu, vv, q[2])))
                nl = [0, 0, 0]; nl[k] = 1 if hi else -1
                if k < 2 and rot:
                    a = math.radians(rot[0]); c_, s_ = math.cos(a), math.sin(a)
                    nl = [nl[0] * c_ - nl[1] * s_, nl[0] * s_ + nl[1] * c_, 0]
                nw = s.fr.u * nl[0] + s.fr.v * nl[1] + s.fr.w * nl[2]
                if nw.y < -.999 and all(abs(p_[1] - base) < 1e-4 for p_ in pts):
                    continue                                          # 바닥에 닿는 밑면
                A.face(m, pts, tuple(nw))

    # ---- PK 밖 모양 (닿는 뚜껑은 손으로) ----
    def tube(s, A, mat, pts, r, seg=6, caps=(True, True)):
        tube_path(A, mat, [s.W(p) for p in pts], r, seg=seg, caps=caps)

    def pr(s, A, mats, prof, plane, t0, t1, caps=(True, True)):
        """prof = 2D 다각형, plane 'vw'(u 로 밀기) / 'uw'(v) / 'uv'(w). mats = 재질 또는 {변 번호: 재질|None, '*': 기본}."""
        fr = s.fr
        if plane == "vw":
            Pf = lambda a, b, t: fr.p(t, a, b); td = fr.u
        elif plane == "uw":
            Pf = lambda a, b, t: fr.p(a, t, b); td = fr.v
        else:
            Pf = lambda a, b, t: fr.p(a, b, t); td = fr.w
        M = dict(mats) if isinstance(mats, dict) else {"*": mats}
        cm = M.get("cap", M.get("*")); M["cap"] = None
        prism(A, M, prof, Pf, t0, t1, tuple(td))
        if caps[1]:
            A.face(cm, [Pf(a, b, t1) for a, b in prof], tuple(td))
        if caps[0]:
            A.face(cm, [Pf(a, b, t0) for a, b in prof], tuple(-td))

    def oct(s, A, mat, cu, cv, r, plane, t0, t1, caps=(True, True), n=8):
        prof = [(cu + r * math.cos(2 * math.pi * (i + .5) / n), cv + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
        s.pr(A, mat, prof, plane, t0, t1, caps)

    def ring(s, A, mat, cu, cv, w0, w1, r0, r1, seg=10, bottom=True, top=True):
        """세운 고리 (타이어 눕힌 것): 바깥·안 벽 + 위아래 도넛."""
        ang = [2 * math.pi * (i + .5) / seg for i in range(seg)]
        o = [(cu + r1 * math.cos(a), cv + r1 * math.sin(a)) for a in ang]; q = [(cu + r0 * math.cos(a), cv + r0 * math.sin(a)) for a in ang]
        W = lambda p, w: s.W((p[0], p[1], w))
        for i in range(seg):
            j = (i + 1) % seg
            mo = ((o[i][0] + o[j][0]) / 2 - cu, (o[i][1] + o[j][1]) / 2 - cv)
            no = s.fr.u * mo[0] + s.fr.v * mo[1]
            A.face(mat, [W(o[i], w0), W(o[j], w0), W(o[j], w1), W(o[i], w1)], tuple(no))
            A.face(mat, [W(q[i], w0), W(q[j], w0), W(q[j], w1), W(q[i], w1)], tuple(-no))
            if top:
                A.face(mat, [W(o[i], w1), W(o[j], w1), W(q[j], w1), W(q[i], w1)], tuple(s.fr.w))
            if bottom:
                A.face(mat, [W(o[i], w0), W(o[j], w0), W(q[j], w0), W(q[i], w0)], tuple(-s.fr.w))

    def ob(s, A, mats, c, au, av, hu, hw, hv):
        """틀 안 비스듬한 상자: c = (u,v,w), au = 길이 방향 (u,v,w), av = 두께 방향. 키 x=길이, y=au×av 쪽, z=두께."""
        a = (s.fr.u * au[0] + s.fr.v * au[1] + s.fr.w * au[2]).normalized()
        z = (s.fr.u * av[0] + s.fr.v * av[1] + s.fr.w * av[2]).normalized()
        y = z.cross(a).normalized()
        obox(A, mats, s.W(c), tuple(a), tuple(y), tuple(z), hu, hw, hv)


def pp_free(s, p, foot, y0=None, y1=None):
    """틀 안 바닥 사각형(4점, 순서대로)이 벽·문짝·창살문·다른 소품 자리(AVOID·DOOR_LEAVES)와 안 겹치나."""
    w_, d_, _ = Y.size(p["k"], p["o"])
    q0 = Y._quad(p["x"], p["z"], w_, d_, p["yaw"])
    q = [(s.W((u, v, 0))[0], s.W((u, v, 0))[2]) for u, v in foot]
    f = p["f"]
    for (a, b, q2) in list(AVOID) + [(y, y + 9.0, qq) for (y, qq) in DOOR_LEAVES]:
        if q2 == q0 or b <= f + .1 or a >= f + 9:
            continue
        if Y._sep(q, q2) < .02:
            return False
    return True


def pp_spot(rng, used, r, u0, u1, v0, v1, tries=30):
    for _ in range(tries):
        if u1 - u0 < 2 * r or v1 - v0 < 2 * r:
            return None
        u, v = rng.uniform(u0 + r, u1 - r), rng.uniform(v0 + r, v1 - r)
        if all(math.hypot(u - a, v - b) > r + q + .05 for a, b, q in used):
            used.append((u, v, r)); return (u, v)
    return None


# ---------------- 작은 것 ----------------
def pp_monitor(s, u, v, w, deg, big=1.0):
    """모니터 (화면이 돌림 앞 +v). 받침·목·몸통·화면 판(0.06)."""
    rot = (deg, u, v); B = big
    s.b("dark", u - .45 * B, u + .45 * B, v - .3, v + .3, w, w + .08, rot=rot)
    s.b("dark", u - .09, u + .09, v - .06, v + .06, w + .08, w + .6, rot=rot)
    s.b("dark", u - 1.0 * B, u + 1.0 * B, v - .08, v + .08, w + .6, w + .6 + 1.2 * B, rot=rot)
    s.b("screen", u - .92 * B, u + .92 * B, v + .08, v + .14, w + .68, w + .52 + 1.2 * B, rot=rot)


def pp_papers(s, rng, used, n, u0, u1, v0, v1, w):
    for _ in range(n):
        q = pp_spot(rng, used, .72, u0, u1, v0, v1)
        if not q:
            continue
        a = rng.uniform(0, 180); t = rng.uniform(.06, .16)
        s.b("paper", q[0] - .42, q[0] + .42, q[1] - .55, q[1] + .55, w, w + t, rot=(a, q[0], q[1]))


# ---------------- 종류별 모양 (W, D, H = 들인 크기, 가운데 원점) ----------------
def k_desk(s, A, rng, W, D, H, o, p):
    sg = p["_side"]; boss = o.get("boss")
    top, body = ("wood", "wood") if boss else ("laminate", "metal")
    t = .2; hb = H - t
    s.b(top, -W / 2, W / 2, -D / 2, D / 2, hb, H)
    s.b(body, -W / 2 + .1, -W / 2 + .28, -D / 2 + .15, D / 2 - .15, 0, hb)
    pu = W / 2 - 1.7
    s.b(body, pu, W / 2 - .1, -D / 2 + .2, D / 2 - .2, 0, hb)
    if sg > 0:
        s.b(top, -W / 2 + .28, pu, -D / 2 + .25, -D / 2 + .37, hb * .3, hb)
    else:
        s.b(top, -W / 2 + .28, pu, D / 2 - .37, D / 2 - .25, hb * .3, hb)
    fv = sg * (D / 2 - .2)
    for i in range(3):
        w0 = .25 + i * .95
        s.b(top if boss else "paint", pu + .1, W / 2 - .2, fv, fv + sg * .08, w0, w0 + .85)
        s.b("metal", pu + .55, pu + 1.05, fv + sg * .08, fv + sg * .14, w0 + .55, w0 + .68)
    used = []
    if not boss and rng.random() < .78:
        mu = rng.uniform(-W / 2 + 1.4, W / 2 - 1.4); mv = -sg * .62
        used.append((mu, mv, 1.05))
        if rng.random() < .82:
            pp_monitor(s, mu, mv, H, (0 if sg > 0 else 180) + rng.uniform(-14, 14))
        else:                                                        # 엎어진 모니터
            s.b("dark", mu - 1.0, mu + 1.0, mv - .55, mv + .55, H, H + .16, rot=(rng.uniform(-30, 30), mu, mv))
        ku = rng.uniform(-W / 2 + 1.2, W / 2 - 1.2); kv = sg * .75
        used.append((ku, kv, .8))
        s.b("dark", ku - .72, ku + .72, kv - .24, kv + .24, H, H + .08, rot=(rng.uniform(-10, 10), ku, kv))
    if boss:
        used.append((-1.6, -sg * .4, .5))
        s.b("dark", -1.9, -1.3, -sg * .4 - .25, -sg * .4 + .25, H, H + .5)
        s.b("white", -1.85, -1.35, -sg * .4 - .2, -sg * .4 + .2, H + .5, H + .9)
    pp_papers(s, rng, used, rng.randint(0, 3), -W / 2 + .2, W / 2 - .2, -D / 2 + .2, D / 2 - .2, H)


def pp_chair(s, rng, lean=0.0):
    for i in range(5):
        a = 72 * i + 18
        s.b("dark", .24, .84, -.07, .07, 0, .14, rot=(a, 0, 0))
    s.b("seat", -.78, .78, -.78, .78, 1.45, 1.73)
    s.b("metal", -.15, .15, -.78, -.66, 1.73, 2.0)
    s.b("seat", -.76, .76, -.84, -.64, 2.0, 3.5)


def k_chair(s, A, rng, W, D, H, o, p):
    pp_chair(s, rng)
    s.tube(A, "dark", [(0, 0, 0), (0, 0, .3)], .2, seg=8, caps=(False, True))
    s.tube(A, "metal", [(0, 0, .3), (0, 0, 1.45)], .08, seg=6, caps=(False, False))


def k_fallchair(s, A, rng, W, D, H, o, p):
    # 등받이로 넘어져 누운 의자 (길이 3.5): 네 방향·세 자리 중 문짝·벽·다른 소품(AVOID)과 안 겹치는 곳에 눕힘. 없으면 선 채로.
    q0 = Y._quad(p["x"], p["z"], 1.8, 1.8, p["yaw"])
    av = [a for a in AVOID if a[2] != q0]
    for dy in (0, 90, 180, 270):
        for sh in (0.0, .8, -.8):
            yaw = p["yaw"] + dy; r = math.radians(yaw)
            cx, cz = p["x"] + math.sin(r) * sh, p["z"] + math.cos(r) * sh
            if not _quad_ok(Y._quad(cx, cz, 1.9, 3.7, yaw), p["f"], av):
                continue
            f0 = Fr((cx, p["f"], cz), yaw)
            s.fr = Fr(tuple(f0.o + f0.v * 1.75 + f0.w * .85), yaw, tilt=("u", -90))
            s.tilted = True
            pp_chair(s, rng)
            s.tube(A, "dark", [(0, 0, 0), (0, 0, .3)], .2, seg=8, caps=(True, True))
            s.tube(A, "metal", [(0, 0, .3), (0, 0, 1.45)], .08, seg=6, caps=(False, False))
            return
    k_chair(s, A, rng, W, D, H, o, p)


def k_file(s, A, rng, W, D, H, o, p):
    F = D / 2 - .16
    s.b("paint", -W / 2, W / 2, -D / 2, F, 0, H)
    n = 4; hh = (H - .3) / n
    miss = rng.randrange(n) if rng.random() < .25 else -1
    for i in range(n):
        w0 = .2 + i * hh; w1 = w0 + hh - .1
        if i == miss:
            s.b("dark", -W / 2 + .08, W / 2 - .08, F, F + .06, w0, w1); continue
        s.b("paint", -W / 2 + .06, W / 2 - .06, F, F + .08, w0, w1)
        s.b("metal", -.35, .35, F + .08, F + .14, w0 + hh * .55, w0 + hh * .55 + .14)
        s.b("paper", -.3, .3, F + .08, F + .14, w1 - .3, w1 - .12)
    if rng.random() < .4:
        used = []
        q = pp_spot(rng, used, .66, -W / 2, W / 2, -D / 2, F)
        if q:
            s.b("box", q[0] - .5, q[0] + .5, q[1] - .4, q[1] + .4, H, H + rng.uniform(.4, .8), rot=(rng.uniform(-20, 20), q[0], q[1]))


def k_seats(s, A, rng, W, D, H, o, p):
    n = o.get("n", 4); pt = W / n
    s.b("metal", -W / 2 + .3, W / 2 - .3, -.2, .2, 1.3, 1.5)
    for c in (-(W / 2 - .7), W / 2 - .7):
        s.b("metal", c - .08, c + .08, -.12, .12, .12, 1.3)
        s.b("metal", c - .12, c + .12, -.9, .9, 0, .12)
    for i in range(n):
        xc = -W / 2 + pt * (i + .5)
        s.b("metal", xc - .3, xc + .3, -.15, .15, 1.5, 1.62)
        if rng.random() < .1:
            continue
        hw = pt / 2 - .08
        s.b("seat", xc - hw, xc + hw, -.95, .9, 1.62, 1.82)
        if rng.random() < .9:
            s.b("seat", xc - hw, xc + hw, -.95, -.77, 1.82, H - .15)


def k_rack(s, A, rng, W, D, H, o, p):
    f, x, z = p["f"], p["x"], p["z"]
    server = (abs(f - F3) < .1 and x > -605 and z > -864) or (abs(f - F2) < .1 and -700 < x < -676 and -910 < z < -896)
    if server:
        n = max(1, round(W / 3.3)); pw = W / n
        for i in range(n):
            u0 = -W / 2 + pw * i + .03; u1 = u0 + pw - .06
            fb = D / 2 - .16
            s.b("dark", u0, u1, -D / 2, fb, 0, H - .2)
            if rng.random() < .3:                                       # 문 떨어진 칸: 안쪽 서버 판
                for k in range(6):
                    w0 = .6 + k * 1.25
                    s.b("metal", u0 + .2, u1 - .2, fb, fb + .07, w0, w0 + .9)
                    s.b("screen", u0 + .3, u0 + .9, fb + .07, fb + .13, w0 + .25, w0 + .65)
            else:
                s.b("metal", u0 + .1, u1 - .1, fb, fb + .07, .3, H - .5)
                s.b("sign", u0 + .3, u0 + .6, fb + .07, fb + .13, H - 1.5, H - .8)
        return
    garage = f < 1.5
    lv = [.3, 2.35, 4.4, 6.45, H - .14]
    pu, pv = W / 2 - .1, D / 2 - .1
    w_prev = 0.0
    for k, w0 in enumerate(lv):
        s.b("metal", -W / 2, W / 2, -D / 2, D / 2, w0, w0 + .12)
        for su in (-1, 1):
            for sv in (-1, 1):
                s.b("metal", su * pu - .075, su * pu + .075, sv * pv - .075, sv * pv + .075, w_prev, w0)
        w_prev = w0 + .12
        if k == len(lv) - 1:
            break
        room = lv[k + 1] - (w0 + .12) - .1
        u = -W / 2 + .35; wb = w0 + .12
        while u < W / 2 - .6:
            r_ = rng.random()
            if r_ < .2:
                u += rng.uniform(.4, 1.4); continue
            if r_ < .55 and not garage:                                 # 서류철 줄
                m = rng.randint(3, 8)
                for _ in range(m):
                    bw = rng.uniform(.18, .32)
                    if u + bw > W / 2 - .35:
                        break
                    s.b(rng.choice(("paper", "dark", "sign", "box", "leather")), u, u + bw, -D / 2 + .25, -D / 2 + .25 + rng.uniform(1.1, 1.4), wb, wb + min(room, rng.uniform(1.0, 1.5)))
                    u += bw + .03
                u += .2; continue
            bw = rng.uniform(.8, 1.7)
            if u + bw > W / 2 - .45:
                break
            bh = min(room, rng.uniform(.6, 1.6)); bd = rng.uniform(1.0, 1.6)
            cu = u + bw / 2; cv = -D / 2 + .2 + bd / 2
            ang = rng.uniform(-6, 6)
            s.b("rubber" if garage and rng.random() < .25 else ("box" if rng.random() < .75 else "paper"), cu - bw / 2, cu + bw / 2, cv - bd / 2, cv + bd / 2, wb, wb + bh, rot=(ang, cu, cv))
            u += bw + rng.uniform(.25, .5)


def k_default(s, A, rng, W, D, H, o, p):
    s.b("box", -W / 2, W / 2, -D / 2, D / 2, 0, H)


def k_counter(s, A, rng, W, D, H, o, p):
    F = D / 2 - .08                                                 # +v = 민원인 쪽
    s.b("paint", -W / 2, W / 2, -D / 2, F, 0, 3.0)
    s.b("sign", -W / 2 + .2, W / 2 - .2, F, F + .08, 1.6, 2.2)
    s.b("laminate", -W / 2, W / 2, -D / 2, F, 3.0, 3.2)
    s.b("paint", -W / 2, W / 2, F - .6, F, 3.2, 3.45)
    s.b("laminate", -W / 2, W / 2, F - .8, F, 3.45, 3.65)
    u = -W / 2 + .2
    while u + 2.4 <= W / 2 - .2 + 1e-6:
        a, b = u, u + 2.4
        if rng.random() < .45:                                       # 깨진 칸막이: 아래에 남은 조각
            pts = [(a, 3.65), (b, 3.65), (b, 3.65 + rng.uniform(.1, .45))]
            x = b
            while x > a + .4:
                x -= rng.uniform(.3, .7); pts.append((max(x, a), 3.65 + rng.uniform(.05, .5)))
            pts.append((a, 3.65 + rng.uniform(.1, .5)))
            s.pr(A, {"*": "glass", 0: None}, pts, "uw", F - .45, F - .39)
        else:
            s.b("glass", a, b, F - .45, F - .39, 3.65, H)
        u += 2.6
    used = []
    mu = rng.uniform(-W / 2 + 1.5, W / 2 - 1.5); used.append((mu, -D / 2 + .7, 1.1))
    pp_monitor(s, mu, -D / 2 + .7, 3.2, 180 + rng.uniform(-12, 12))
    pp_papers(s, rng, used, rng.randint(1, 3), -W / 2 + .2, W / 2 - .2, -D / 2 + .15, F - .9, 3.2)


def k_arch(s, A, rng, W, D, H, o, p):
    fb = D / 2 - .07
    s.b("paint", -W / 2, -W / 2 + .55, -D / 2, fb, 0, H - .8)
    s.b("paint", W / 2 - .55, W / 2, -D / 2, fb, 0, H - .8)
    s.b("paint", -W / 2, W / 2, -D / 2, fb, H - .8, H)
    s.b("dark", -.7, .7, fb, fb + .07, H - .65, H - .2)
    for sg in (-1, 1):
        a = sg * (W / 2 - .55)
        s.b("dark", min(a, a - sg * .06), max(a, a - sg * .06), -D / 2 + .2, fb - .2, 1.0, H - 1.4)


def k_vend(s, A, rng, W, D, H, o, p):
    fb = D / 2 - .25
    for (a, b) in ((-W / 2 + .2, -W / 2 + .5), (W / 2 - .5, W / 2 - .2)):
        for (c, d) in ((-D / 2 + .2, -D / 2 + .5), (fb - .5, fb - .2)):
            s.b("dark", a, b, c, d, 0, .2)
    s.b("vend", -W / 2, W / 2, -D / 2, fb, .2, H)
    s.b("dark", -W / 2 + .25, W / 2 - 1.0, fb, fb + .08, 2.8, 6.6)
    if rng.random() < .55:
        s.b("glass", -W / 2 + .35, W / 2 - 1.1, fb + .08, fb + .14, 2.9, 6.5)
    else:
        a, b = -W / 2 + .35, W / 2 - 1.1
        pts = [(a, 2.9), (b, 2.9), (b, 2.9 + rng.uniform(.3, 1.2)), ((a + b) / 2, 2.9 + rng.uniform(.1, .5)), (a, 2.9 + rng.uniform(.4, 1.4))]
        s.pr(A, "glass", pts, "uw", fb + .08, fb + .14, caps=(False, True))
    s.b("metal", W / 2 - .85, W / 2 - .2, fb, fb + .08, 3.6, 5.6)
    s.b("dark", W / 2 - .7, W / 2 - .35, fb + .08, fb + .14, 4.6, 5.2)
    s.b("dark", -W / 2 + .4, W / 2 - .4, fb, fb + .08, .8, 1.7)
    s.b("white", -W / 2 + .1, W / 2 - .1, fb, fb + .07, H - .5, H - .15)


def pp_frame(s, mat, W, D, w0, w1, face, fw=.1):
    """벽에 거는 판 (뒤 −v 는 벽 쪽, 면 없음) + 테두리 4. 판 앞면 v = −D/2+.1, 테두리 앞 −D/2+.16."""
    b0 = -D / 2                                                      # 판은 닫힌 상자 (뒷면 있음 — 벽과 0.03 떨어짐), 테두리는 판 앞에 얹음
    s.b(face, -W / 2, W / 2, b0, b0 + .1, w0, w1)
    s.b(mat, -W / 2, W / 2, b0 + .1, b0 + .16, w1 - fw, w1)
    s.b(mat, -W / 2, W / 2, b0 + .1, b0 + .16, w0, w0 + fw)
    s.b(mat, -W / 2, -W / 2 + fw, b0 + .1, b0 + .16, w0 + fw, w1 - fw)
    s.b(mat, W / 2 - fw, W / 2, b0 + .1, b0 + .16, w0 + fw, w1 - fw)
    return b0 + .1


def pp_pins(s, rng, mats, n, u0, u1, w0, w1, v, sz=(.7, 1.1), bands=()):
    used = []
    for _ in range(n):
        a, b = rng.uniform(sz[0] * .7, sz[0] * 1.2), rng.uniform(sz[1] * .7, sz[1] * 1.2)
        q = pp_spot(rng, used, math.hypot(a, b) / 2 + .02, u0 + .03, u1 - .03, w0 + .03, w1 - .03)
        if q and all(abs(q[1] - c) > b / 2 + hb + .05 for c, hb in bands):
            s.b(rng.choice(mats), q[0] - a / 2, q[0] + a / 2, v, v + .06, q[1] - b / 2, q[1] + b / 2)


def k_board(s, A, rng, W, D, H, o, p):
    w0, w1 = (2.2, 6.6) if W > 8.5 else (2.4, 6.2)
    white = any(q["k"] == "podium" and abs(q["f"] - p["f"]) < .1 and math.hypot(q["x"] - p["x"], q["z"] - p["z"]) < 14 for q in Y.PROPS)
    v = pp_frame(s, "metal" if white else "wood", W, D, w0, w1, "white" if white else "box")
    if white:
        s.b("metal", -W / 2 + .6, W / 2 - .6, v + .06, v + .17, w0, w0 + .1)
        pp_pins(s, rng, ("dark", "sign", "vend"), rng.randint(3, 7), -W / 2 + .1, W / 2 - .1, w0 + .1, w1 - .1, v, sz=(1.4, .1))
    else:
        pp_pins(s, rng, ("paper", "paper", "paper", "white", "box"), int(W * 1.6), -W / 2 + .1, W / 2 - .1, w0 + .1, w1 - .1, v)


def k_map(s, A, rng, W, D, H, o, p):
    w0, w1 = 2.4, 6.4
    v = pp_frame(s, "wood", W, D, w0, w1, "paper")
    bands = []
    for k in range(4):                                              # 큰길 (가로 줄, 테두리와 안 닿음)
        w = w0 + .5 + k * (w1 - w0 - 1.0) / 3 + rng.uniform(-.1, .1)
        s.b("box", -W / 2 + .16, W / 2 - .16, v, v + .06, w - .06, w + .06); bands.append((w, .06))
    pp_pins(s, rng, ("sign", "vend", "sign", "white"), 14, -W / 2 + .1, W / 2 - .1, w0 + .1, w1 - .1, v, sz=(.25, .25), bands=bands)


def k_tv(s, A, rng, W, D, H, o, p):
    w0 = 4.4; b0 = -D / 2
    s.b("dark", -.4, .4, b0, b0 + .06, w0 + .6, w0 + 1.4)
    s.b("dark", -W / 2 + .1, W / 2 - .1, b0 + .06, b0 + .18, w0, w0 + 2.2)
    s.b("screen", -W / 2 + .2, W / 2 - .2, b0 + .18, b0 + .24, w0 + .1, w0 + 2.1)


def k_screens(s, A, rng, W, D, H, o, p):
    b0 = -D / 2; cw = (W - .2) / 3
    for r in range(2):
        for c in range(3):
            u0 = -W / 2 + .1 + c * cw + .05; u1 = u0 + cw - .1; w0 = 2.9 + r * 2.05; w1 = w0 + 1.9
            m = (u0 + u1) / 2
            s.b("dark", m - .3, m + .3, b0, b0 + .06, w0 + .6, w0 + 1.3)
            if rng.random() < .15:
                continue
            s.b("dark", u0, u1, b0 + .06, b0 + .16, w0, w1)
            if rng.random() < .85:
                s.b("screen", u0 + .1, u1 - .1, b0 + .16, b0 + .22, w0 + .1, w1 - .1)


def k_crate(s, A, rng, W, D, H, o, p):
    if p["f"] > 1.5 and p["f"] < R - 1 and rng.random() < .75:                 # 건물 안: 종이 상자
        s.b("box", -W / 2, W / 2, -D / 2, D / 2, 0, H - .07)
        s.b("paper", -W / 2 + .02, W / 2 - .02, -.12, .12, H - .07, H)
        return
    s.b("wood", -W / 2 + .06, W / 2 - .06, -D / 2 + .06, D / 2 - .06, 0, H)
    for k in range(2):
        w0 = .12 + k * (H - .44); w1 = w0 + .2
        for sg in (-1, 1):
            s.b("wood", -W / 2 + .16, W / 2 - .16, min(sg * (D / 2 - .06), sg * D / 2), max(sg * (D / 2 - .06), sg * D / 2), w0, w1)
            s.b("wood", min(sg * (W / 2 - .06), sg * W / 2), max(sg * (W / 2 - .06), sg * W / 2), -D / 2 + .16, D / 2 - .16, w0, w1)


def k_table(s, A, rng, W, D, H, o, p):
    steel = abs(p["f"] - F1) < .1 and -625 < p["x"] < -605 and -895 < p["z"] < -878
    top = "metal" if steel or p["f"] > R - 1 else "laminate"
    s.b(top, -W / 2, W / 2, -D / 2, D / 2, H - .2, H)
    if W > 9.5:
        for c in (-(W / 2 - 2.0), W / 2 - 2.0):
            s.b("metal", c - .25, c + .25, -D * .25, D * .25, .12, H - .2)
            s.b("metal", c - .8, c + .8, -D * .35, D * .35, 0, .12)
    else:
        for su in (-1, 1):
            for sv in (-1, 1):
                cu, cv = su * (W / 2 - .35), sv * (D / 2 - .35)
                s.b("metal", cu - .1, cu + .1, cv - .1, cv + .1, 0, H - .2)
    used = []
    pp_papers(s, rng, used, rng.randint(0, 2), -W / 2 + .2, W / 2 - .2, -D / 2 + .2, D / 2 - .2, H)
    for _ in range(rng.randint(0, 2)):
        q = pp_spot(rng, used, .25, -W / 2 + .2, W / 2 - .2, -D / 2 + .2, D / 2 - .2)
        if q:
            s.oct(A, "china", q[0], q[1], .17, "uv", H, H + .4, caps=(False, True))


def k_evcounter(s, A, rng, W, D, H, o, p):
    s.b("paint", -W / 2, W / 2, -D / 2, D / 2, 0, 3.0)
    s.b("laminate", -W / 2, W / 2, -D / 2, D / 2, 3.0, 3.2)
    s.b("steel", -W / 2 + .2, W / 2 - .2, -.08, .08, 3.2, 3.3)
    s.b("steel", -W / 2 + .2, W / 2 - .2, -.08, .08, H - .1, H)
    u = -W / 2 + .4
    while u < W / 2 - .4:
        if abs(u) > 1.0:
            s.b("steel", u - .03, u + .03, -.03, .03, 3.3, H - .1)
        u += .45
    for sg in (-1, 1):
        s.b("steel", sg * (W / 2 - .2) - (.1 if sg > 0 else 0), sg * (W / 2 - .2) + (0 if sg > 0 else .1), -.08, .08, 3.3, H - .1)


def k_safe(s, A, rng, W, D, H, o, p):
    ajar = rng.random() < .4
    fb = D / 2 - (.75 if ajar else .3)
    s.b("metal", -W / 2, W / 2, -D / 2, fb, 0, H)
    if ajar:
        s.b("dark", -W / 2 + .3, W / 2 - .3, fb, fb + .06, .4, H - .4)
        rot = (-rng.uniform(6, 10), W / 2 - .15, fb + .06)
        s.b("metal", -W / 2 + .15, W / 2 - .15, fb + .06, fb + .26, .2, H - .2, rot=rot)
        s.b("steel", .4, 1.0, fb + .26, fb + .34, H * .5, H * .5 + .2, rot=rot)
        return
    s.b("metal", -W / 2 + .15, W / 2 - .15, fb, fb + .18, .2, H - .2)
    s.oct(A, "dark", -.3, H * .6, .28, "uw", fb + .18, fb + .28, caps=(False, True))
    s.b("steel", .4, 1.0, fb + .18, fb + .26, H * .45, H * .45 + .2)


def k_lockers(s, A, rng, W, D, H, o, p):
    n = o.get("n", 3); pt = W / n; F = D / 2 - .28
    s.b("dark", -W / 2 + .1, W / 2 - .1, -D / 2 + .1, F - .15, 0, .4)
    s.b("paint", -W / 2, W / 2, -D / 2, F, .4, H)
    for i in range(n):
        u0 = -W / 2 + pt * i + .04; u1 = u0 + pt - .08
        if rng.random() < .22:                                          # 털린 칸: 문짝 떨어져 나감 (열린 문은 size 상자를 넘어서 안 만듦)
            s.b("dark", u0, u1, F, F + .06, .55, H - .15)
            continue
        s.b("paint", u0, u1, F, F + .08, .55, H - .15)
        for k in range(3):
            w = H - 1.3 + k * .3
            s.b("dark", u0 + .3, u1 - .3, F + .08, F + .14, w, w + .12)
        s.b("metal", u1 - .4, u1 - .25, F + .08, F + .14, 3.9, 4.6)
        s.b("white", u0 + .3, u0 + .7, F + .08, F + .14, H - 2.0, H - 1.7)


def k_copier(s, A, rng, W, D, H, o, p):
    fb = D / 2 - .2
    s.b("paint", -W / 2, W / 2, -D / 2, fb, 0, 2.4)
    s.b("laminate", -W / 2 + .1, W / 2 - .1, -D / 2 + .1, D / 2 - .3, 2.4, 3.5)
    s.b("dark", -W / 2 + .3, W / 2 - .7, -D / 2 + .3, D / 2 - .7, 3.5, 3.62)
    s.b("dark", W / 2 - .6, W / 2 - .2, D / 2 - .6, D / 2 - .35, 3.5, 3.6)
    for (a, b) in ((.2, .8), (.9, 1.5), (1.6, 2.25)):
        s.b("paint", -W / 2 + .1, W / 2 - .1, fb, fb + .08, a, b)
        s.b("metal", -.4, .4, fb + .08, fb + .14, b - .25, b - .12)


def k_benchL(s, A, rng, W, D, H, o, p):
    a, b = -W / 2, W / 2                                              # 열린 창살문·문짝과 겹치면 한쪽으로 줄임
    for L in (W, W * .75, W * .6, W * .45):
        ok = None
        for (x0, x1) in ((-W / 2, -W / 2 + L), (W / 2 - L, W / 2)):
            if pp_free(s, p, [(x0, -D / 2), (x1, -D / 2), (x1, D / 2), (x0, D / 2)]):
                ok = (x0, x1); break
        if ok:
            a, b = ok; break
    s.b("wood", a, b, -D / 2, D / 2, H - .3, H)
    for c in (a + .7, b - .7):
        s.b("metal", c - .1, c + .1, -D / 2 + .15, D / 2 - .15, 0, H - .3)


def k_shower(s, A, rng, W, D, H, o, p):
    b0 = -D / 2
    s.b("tile", -W / 2, W / 2, b0, b0 + .12, 0, H - .6)
    for sg in (-1, 1):
        a, b = (W / 2 - .12, W / 2) if sg > 0 else (-W / 2, -W / 2 + .12)
        s.b("laminate", a, b, b0 + .12, D / 2, .3, H - 1.0)
    s.b("china", -W / 2 + .12, W / 2 - .12, b0 + .12, D / 2 - .1, 0, .15)
    s.b("dark", -.25, .25, -.25, .25, .15, .21)
    s.b("metal", -.08, .08, b0 + .12, b0 + .24, 3.0, 6.9)
    s.b("metal", -.06, .06, b0 + .24, b0 + .7, 6.75, 6.87)
    s.b("metal", -.25, .25, b0 + .7, b0 + 1.0, 6.6, 6.95)
    s.b("metal", .4, .6, b0 + .12, b0 + .2, 4.0, 4.2)


def k_sinkunit(s, A, rng, W, D, H, o, p):
    fb = D / 2 - .18; b0 = -D / 2
    s.b("dark", -W / 2 + .1, W / 2 - .1, b0 + .1, fb - .15, 0, .3)
    s.b("paint", -W / 2, W / 2, b0, fb, .3, 3.0)
    s.b("laminate", -W / 2, W / 2, b0, D / 2 - .08, 3.0, 3.2)
    nd = max(2, int(W / 2.0)); dw = W / nd
    for i in range(nd):
        u0 = -W / 2 + dw * i + .04; u1 = u0 + dw - .08
        s.b("paint", u0, u1, fb, fb + .08, .4, 2.9)
        hu = u1 - .3 if i % 2 == 0 else u0 + .15
        s.b("metal", hu, hu + .15, fb + .08, fb + .14, 2.2, 2.6)
    nb = max(1, int(W / 2.8))
    for i in range(nb):
        cu = -W / 2 + W * (i + .5) / nb
        s.oct(A, "china", cu, .15, .85, "uv", 3.2, 3.5, caps=(False, True), n=10)
        s.oct(A, "dark", cu, .15, .22, "uv", 3.5, 3.56, caps=(False, True))
        s.b("metal", cu - .08, cu + .08, b0 + .15, b0 + .3, 3.2, 3.85)
        s.b("metal", cu - .06, cu + .06, b0 + .3, b0 + .75, 3.72, 3.84)
    mb = b0 - o.get("mb", 0.0)                                      # 거울은 벽 면까지 (몸체는 충돌 상자 자리 그대로) — 2026-12-18 뜬 거울 고침
    s.b("metal", -W / 2 + .3, W / 2 - .3, mb, mb + .06, 4.4, 7.4)
    if rng.random() < .5:
        s.b("glass", -W / 2 + .4, W / 2 - .4, mb + .06, mb + .12, 4.5, 7.3)
    else:
        a, b = -W / 2 + .4, W / 2 - .4
        pts = [(a, 4.5), (b, 4.5), (b, 7.3), (b - rng.uniform(1, 2.5), 7.3), ((a + b) / 2 + rng.uniform(-1, 1), rng.uniform(5.2, 6.6)), (a, rng.uniform(4.8, 6.0))]
        s.pr(A, "glass", pts, "uw", mb + .06, mb + .12, caps=(False, True))


def k_gunrack(s, A, rng, W, D, H, o, p):
    b0 = -D / 2
    s.b("steel", -W / 2, W / 2, b0, b0 + .12, 0, H)
    s.b("steel", -W / 2, W / 2, b0 + .12, D / 2, 0, .8)
    for sg in (-1, 1):
        a, b = (W / 2 - .12, W / 2) if sg > 0 else (-W / 2, -W / 2 + .12)
        s.b("steel", a, b, b0 + .12, D / 2, .8, H)
    s.b("steel", -W / 2 + .12, W / 2 - .12, D / 2 - .3, D / 2, H - .9, H - .6)
    for k in range(8):
        c = -W / 2 + .6 + k * (W - 1.2) / 7
        if rng.random() < .3:
            s.b("wood", c - .1, c + .1, -.3, .15, .8, 2.6)
            s.b("dark", c - .08, c + .08, -.15, .12, 2.6, 4.2)
            s.b("dark", c - .06, c + .06, .12, .4, 3.0, 3.8)
            s.b("dark", c - .05, c + .05, -.07, .03, 4.2, 6.4)
        else:
            s.b("dark", c - .12, c + .12, -.2, .2, .8, 1.0)


def k_lockcage(s, A, rng, W, D, H, o, p):
    pu, pv = W / 2 - .075, D / 2 - .075
    for su in (-1, 1):
        for sv in (-1, 1):
            s.b("steel", su * pu - .075, su * pu + .075, sv * pv - .075, sv * pv + .075, 0, H)
    lv = [(.1, .25), (3.9, 4.05), (H - .15, H)]
    for (a, b) in lv:
        for sv in (-1, 1):
            s.b("steel", -W / 2 + .15, W / 2 - .15, sv * pv - .05, sv * pv + .05, a, b)
        for su in (-1, 1):
            s.b("steel", su * pu - .05, su * pu + .05, -D / 2 + .15, D / 2 - .15, a, b)
    for (a, b) in ((.25, 3.9), (4.05, H - .15)):
        n = int((W - .3) / .4)
        for k in range(1, n):
            u = -W / 2 + .15 + (W - .3) * k / n
            for sv in (-1, 1):
                s.b("steel", u - .025, u + .025, sv * pv - .025, sv * pv + .025, a, b)
        m = int((D - .3) / .4)
        for k in range(1, m):
            v = -D / 2 + .15 + (D - .3) * k / m
            for su in (-1, 1):
                s.b("steel", su * pu - .025, su * pu + .025, v - .025, v + .025, a, b)
    used = []
    for _ in range(rng.randint(2, 4)):
        q = pp_spot(rng, used, .75, -W / 2 + .3, W / 2 - .3, -D / 2 + .3, D / 2 - .3)
        if q:
            a = rng.uniform(.8, 1.1); h = rng.uniform(.7, 1.6)
            s.b("box" if rng.random() < .7 else "wood", q[0] - a / 2, q[0] + a / 2, q[1] - a / 2 * .8, q[1] + a / 2 * .8, 0, h)


def k_bunk(s, A, rng, W, D, H, o, p):
    pu, pv = W / 2 - .08, D / 2 - .08
    fr = [(1.2, 1.45), (4.6, 4.85)]
    for (a, b) in fr:
        s.b("steel", -W / 2, W / 2, -D / 2, D / 2, a, b)
    segs = [(0, 1.2), (1.45, 4.6), (4.85, H - .2)]
    for su in (-1, 1):
        for sv in (-1, 1):
            for (a, b) in segs:
                s.b("steel", su * pu - .08, su * pu + .08, sv * pv - .08, sv * pv + .08, a, b)
    for sv in (-1, 1):
        s.b("steel", -W / 2 + .16, W / 2 - .16, sv * pv - .05, sv * pv + .05, 6.0, 6.15)
    for k, (a, b) in enumerate(fr):
        if k == 1 and rng.random() < .3:
            continue
        top = b + .6
        s.b("fabric", -W / 2 + .2, W / 2 - .2, -D / 2 + .2, D / 2 - .2, b, top)
        if rng.random() < .7:
            s.b("cloth", W / 2 - 1.7, W / 2 - .4, -D / 2 + .5, D / 2 - .5, top, top + .3)
        if rng.random() < .6:
            cu = rng.uniform(-W / 2 + 1.8, -.5); cv = rng.uniform(-.3, .3)
            s.b("seat", cu - 1.2, cu + 1.2, cv - .8, cv + .8, top, top + .18, rot=(rng.uniform(-20, 20), cu, cv))


def k_toilet(s, A, rng, W, D, H, o, p):
    s.b("china", -.42, .42, -.5, .6, 0, .8)
    s.b("china", -.72, .72, -1.1, 1.1, .8, 1.5)
    s.b("laminate", -.68, .68, -.4, 1.05, 1.5, 1.6)
    s.b("dark", -.4, .4, -.1, .8, 1.6, 1.66)
    s.b("china", -.7, .7, -1.1, -.5, 1.5, 2.5)
    s.b("china", -.72, .72, -1.12, -.48, 2.5, 2.6)
    s.b("metal", .4, .6, -.5, -.44, 2.2, 2.3)


def k_planter(s, A, rng, W, D, H, o, p):
    s.b("conc", -W / 2, W / 2, -D / 2, D / 2, 0, H - .2)
    s.b("soil", -W / 2 + .3, W / 2 - .3, -D / 2 + .3, D / 2 - .3, H - .2, H - .1)
    rr = random.Random(int(abs(p["x"]) * 7 + abs(p["z"]) * 13))
    used = []
    for _ in range(int(W * 1.6)):
        q = pp_spot(rr, used, .12, -W / 2 + .5, W / 2 - .5, -D / 2 + .5, D / 2 - .5)
        if not q:
            continue
        a = rr.uniform(0, 2 * math.pi); L = rr.uniform(1.2, 3.2); lean = rr.uniform(.15, .5)
        b = (q[0], q[1], H - .1)
        m = (q[0] + math.cos(a) * L * lean * .4, q[1] + math.sin(a) * L * lean * .4, H - .1 + L * .55)
        e = (q[0] + math.cos(a) * L * lean, q[1] + math.sin(a) * L * lean, H - .1 + L * .9)
        s.tube(A, "wood", [b, m, e], rr.uniform(.03, .05), seg=4, caps=(False, True))


def k_console(s, A, rng, W, D, H, o, p):
    sg = p["_side"]                                                 # 앉는 쪽
    t = 2.5
    if sg > 0:
        s.b("paint", -W / 2, W / 2, -D / 2, .2, 0, t)
        for c in (-1, 1):
            a, b = (W / 2 - .15, W / 2) if c > 0 else (-W / 2, -W / 2 + .15)
            s.b("paint", a, b, .2, D / 2, 0, t)
    else:
        s.b("paint", -W / 2, W / 2, -.2, D / 2, 0, t)
        for c in (-1, 1):
            a, b = (W / 2 - .15, W / 2) if c > 0 else (-W / 2, -W / 2 + .15)
            s.b("paint", a, b, -D / 2, -.2, 0, t)
    s.b("laminate", -W / 2, W / 2, -D / 2, D / 2, t, t + .2)
    n = max(2, int(W / 2.6)); used = []
    for i in range(n):
        cu = -W / 2 + W * (i + .5) / n; cv = -sg * .9
        used.append((cu, cv, 1.0))
        r_ = rng.random()
        if r_ < .72:
            pp_monitor(s, cu, cv, t + .2, (0 if sg > 0 else 180) + rng.uniform(-8, 8))
        elif r_ < .87:
            s.b("dark", cu - 1.0, cu + 1.0, cv - .55, cv + .55, t + .2, t + .36, rot=(rng.uniform(-8, 8), cu, cv * .85))
    for i in range(n):
        cu = -W / 2 + W * (i + .5) / n + rng.uniform(-.3, .3); cv = sg * .55
        s.b("dark", cu - .72, cu + .72, cv - .24, cv + .24, t + .2, t + .28, rot=(rng.uniform(-6, 6), cu, cv))
    s.b("dark", -W / 2 + .4, -W / 2 + 1.6, sg * 1.3 - .2, sg * 1.3 + .2, t + .2, t + .3)


def pp_sofa(s, rng, W, D, H, mat="leather"):
    for su in (-1, 1):
        for sv in (-1, 1):
            cu, cv = su * (W / 2 - .3), sv * (D / 2 - .3)
            s.b("dark", cu - .15, cu + .15, cv - .15, cv + .15, 0, .3)
    s.b(mat, -W / 2, W / 2, -D / 2, D / 2, .3, 1.0)
    s.b(mat, -W / 2, W / 2, -D / 2, -D / 2 + .8, 1.0, H)
    for su in (-1, 1):
        a, b = (W / 2 - .7, W / 2) if su > 0 else (-W / 2, -W / 2 + .7)
        s.b(mat, a, b, -D / 2 + .8, D / 2, 1.0, 2.2)
    inner = W - 1.5; n = max(1, round(inner / 2.6)); cw = inner / n
    for i in range(n):
        if rng.random() < .15:
            continue
        a = -W / 2 + .75 + cw * i + .03
        s.b(mat, a, a + cw - .06, -D / 2 + .85, D / 2 - .05, 1.0, 1.5)


def k_sofa(s, A, rng, W, D, H, o, p):
    pp_sofa(s, rng, W, D, H)


def k_armchair(s, A, rng, W, D, H, o, p):
    pp_sofa(s, rng, W, D, H, "fabric")


def k_fridge(s, A, rng, W, D, H, o, p):
    fb = D / 2 - .2
    s.b("paint", -W / 2, W / 2, -D / 2, fb, 0, H)
    for (a, b, aj) in ((H * .68, H - .08, False), (.15, H * .66, rng.random() < .35)):
        rot = (rng.uniform(6, 10), -W / 2 + .05, fb) if aj else None
        if rot and max(abs(_pp_rot(c, rot)[1]) for c in ((W / 2 - .05, fb + .14), (W / 2 - .05, fb))) > D / 2:
            rot = None                                                  # size 상자를 넘으면 닫힌 채로
        s.b("paint", -W / 2 + .05, W / 2 - .05, fb, fb + .08, a, b, rot=rot)
        s.b("metal", W / 2 - .45, W / 2 - .3, fb + .08, fb + .14, a + .3 if a > 1 else b - 2.2, b - .3 if a > 1 else b - .3, rot=rot)


def k_podium(s, A, rng, W, D, H, o, p):
    s.b("wood", -W / 2, W / 2, -D / 2, D / 2 - .08, 0, 3.4)
    s.pr(A, {"*": "wood", 0: None}, [(-D / 2, 3.4), (D / 2 - .08, 3.4), (D / 2 - .08, H), (-D / 2, 3.7)], "vw", -W / 2, W / 2)
    s.oct(A, "sign", 0, 2.4, .45, "uw", D / 2 - .08, D / 2 - .02, caps=(False, True))


def k_bookcase(s, A, rng, W, D, H, o, p):
    b0 = -D / 2; it = .12
    for sg in (-1, 1):
        a, b = (W / 2 - it, W / 2) if sg > 0 else (-W / 2, -W / 2 + it)
        s.b("wood", a, b, b0, D / 2, 0, H - it)
    s.b("wood", -W / 2, W / 2, b0, D / 2, H - it, H)
    s.b("wood", -W / 2 + it, W / 2 - it, b0, b0 + .1, 0, H - it)
    s.b("wood", -W / 2 + it, W / 2 - it, b0 + .1, D / 2, 0, .3)
    lv = [.3, 1.95, 3.6, 5.25, 6.9]
    for k, w0 in enumerate(lv):
        if k:
            s.b("wood", -W / 2 + it, W / 2 - it, b0 + .1, D / 2, w0, w0 + .1)
        wb = w0 + (.1 if k else 0); top = (lv[k + 1] if k + 1 < len(lv) else H - it) - .08
        u = -W / 2 + it + .05
        while u < W / 2 - it - .3:
            if rng.random() < .12:
                u += rng.uniform(.3, 1.0); continue
            bw = rng.uniform(.14, .3)
            if u + bw > W / 2 - it - .04:
                break
            h = min(top - wb, rng.uniform(.9, 1.45))
            s.b(rng.choice(("paper", "dark", "leather", "box", "sign", "seat", "vend")), u, u + bw, b0 + .15, b0 + .15 + rng.uniform(.9, 1.15), wb, wb + h)
            u += bw + .03


def k_tbench(s, A, rng, W, D, H, o, p):
    if p["f"] > 1.5:                                                # 체력단련실: 벤치 + 바벨 받침
        s.b("steel", -2.4, 2.4, -.6, .6, 1.2, 1.35)
        for c in (-2.2, 2.2):
            s.b("steel", c - .15, c + .15, -.55, .55, 0, 1.2)
        s.b("leather", -2.6, 2.6, -.6, .6, 1.35, 1.8)
        e = W / 2 - .1; pc = W / 2 - .35
        for sg in (-1, 1):
            c = sg * (W / 2 - .6)
            s.b("steel", c - .2, c + .2, -1.2, 1.2, 0, .15)
            s.b("steel", c - .12, c + .12, -.12, .12, .15, 2.9)
            s.b("steel", c - .12, c + .12, -.06, .06, 2.9, 3.0)
            s.pr(A, "dark", [(.7 * math.cos(2 * math.pi * (i + .5) / 8), 3.06 + .7 * math.sin(2 * math.pi * (i + .5) / 8)) for i in range(8)], "vw",
                 min(sg * (pc - .1), sg * (pc + .1)), max(sg * (pc - .1), sg * (pc + .1)))
            a, b = sorted((sg * (pc + .1), sg * e))
            s.b("metal", a, b, -.06, .06, 3.0, 3.12, drop={"-u" if sg > 0 else "+u"})
        s.b("metal", -(pc - .1), pc - .1, -.06, .06, 3.0, 3.12, drop={"-u", "+u"})
        return
    s.b("wood", -W / 2, W / 2, -D / 2, D / 2, H - .3, H)
    s.b("steel", -W / 2 + .1, W / 2 - .1, -D / 2 + .1, D / 2 - .1, .8, .95)
    for su in (-1, 1):
        for sv in (-1, 1):
            cu, cv = su * (W / 2 - .3), sv * (D / 2 - .3)
            s.b("steel", cu - .1, cu + .1, cv - .1, cv + .1, 0, .8)
            s.b("steel", cu - .1, cu + .1, cv - .1, cv + .1, .95, H - .3)
    s.b("dark", W / 2 - 1.6, W / 2 - .8, D / 2 - .9, D / 2 - .2, H, H + .5)
    s.b("vend", -W / 2 + .6, -W / 2 + 2.2, -D / 2 + .3, -D / 2 + 1.1, H, H + .7)
    s.b("metal", -W / 2 + 1.1, -W / 2 + 1.7, -D / 2 + .6, -D / 2 + .8, H + .7, H + .85)
    used = []
    for _ in range(rng.randint(2, 4)):
        q = pp_spot(rng, used, .7, -W / 2 + .7, W / 2 - .7, -D / 2 + .5, D / 2 - .5)
        if q:
            a = rng.uniform(.7, 1.1)
            s.b(rng.choice(("box", "rubber", "metal")), q[0] - a / 2, q[0] + a / 2, q[1] - a / 2 * .8, q[1] + a / 2 * .8, .95, .95 + rng.uniform(.5, 1.2), rot=(rng.uniform(-15, 15), q[0], q[1]))


def k_ac(s, A, rng, W, D, H, o, p):
    for c in (-(D / 2 - .6), D / 2 - .6):
        s.b("dark", -W / 2 + .2, W / 2 - .2, c - .15, c + .15, 0, .3)
    bw, bd, top = W / 2 - .1, D / 2 - .1, H - .6
    s.b("metal", -bw, bw, -bd, bd, .3, top)
    for sg in (-1, 1):
        a, b = (bw, bw + .06) if sg > 0 else (-bw - .06, -bw)
        for k in range(7):
            w = .8 + k * .45
            s.b("steel", a, b, -bd + .4, bd - .4, w, w + .15)
    s.b("paint", -1.0, 1.0, bd, bd + .1, 1.0, 2.6)
    for cu in (-1.5, 1.5):
        s.oct(A, "dark", cu, 0, 1.35, "uv", top, top + .15, caps=(False, True))
        for dv in (-.6, 0, .6):
            s.b("steel", cu - 1.0, cu + 1.0, dv - .05, dv + .05, top + .15, top + .23, drop={"-w"})


def k_mast(s, A, rng, W, D, H, o, p):
    s.b("conc", -1.4, 1.4, -1.4, 1.4, 0, .4)
    tp = H - 2.0; e = .5
    for su in (-1, 1):
        for sv in (-1, 1):
            s.b("steel", su * e - .07, su * e + .07, sv * e - .07, sv * e + .07, .4, tp)
    s.b("steel", -.75, .75, -.75, .75, tp, tp + .15)
    ys = [.4 + 3.0 * k for k in range(1, int((tp - .4) / 3.0) + 1)]
    for y in ys:
        if y > tp - .3:
            continue
        for sv in (-1, 1):
            s.b("steel", -e + .07, e - .07, sv * e - .05, sv * e + .05, y, y + .1)
        for su in (-1, 1):
            s.b("steel", su * e - .05, su * e + .05, -e + .07, e - .07, y, y + .1)
    yy = [.7] + [y for y in ys if 1.5 < y < tp - 1.0] + [tp - .3]
    for k, (y0, y1) in enumerate(zip(yy, yy[1:])):
        for face in range(4):
            sgn = 1 if (k + face) % 2 else -1
            L = math.hypot(2 * e, y1 - y0)
            ax, az = (2 * e) / L * sgn, (y1 - y0) / L
            off = .57 + .02 + .03
            c = ((0, off, (y0 + y1) / 2), (0, -off, (y0 + y1) / 2), (off, 0, (y0 + y1) / 2), (-off, 0, (y0 + y1) / 2))[face]
            au = (ax, 0, az) if face < 2 else (0, ax, az)
            av = (0, 1, 0) if face < 2 else (1, 0, 0)
            s.ob(A, "steel", c, au, av, L / 2 - .05, .05, .03)
    for (u, v, h) in ((.4, .4, 1.9), (-.4, .4, 1.4), (-.4, -.4, 1.9)):
        s.tube(A, "metal", [(u, v, tp + .15), (u, v, tp + .15 + h)], .05, seg=5, caps=(False, True))
    s.oct(A, "white", 0, tp - 1.4, .6, "uw", .66, .8, n=10)


def k_gen(s, A, rng, W, D, H, o, p):
    for c in (-(D / 2 - .3), D / 2 - .3):
        s.b("steel", -W / 2 + .3, W / 2 - .3, c - .15, c + .15, 0, .35)
    bw, bd = W / 2 - .2, D / 2 - .1
    s.b("paint", -bw, bw, -bd, bd, .35, 3.3)
    s.b("paint", -W / 2 + .1, W / 2 - .1, -D / 2 + .05, D / 2 - .05, 3.3, 3.45)
    for k in range(3):
        a = -bw + .5 + k * 1.6
        s.b("dark", a, a + 1.2, bd, bd + .06, 1.0, 2.6)
    s.b("dark", -bw - .06, -bw, -.6, .6, 1.4, 2.6)
    s.tube(A, "metal", [(W / 2 - 1.0, 0, 3.45), (W / 2 - 1.0, 0, H - .1)], .14, seg=6, caps=(False, True))
    s.b("metal", -1.5, -1.1, -.2, .2, 3.45, 3.6)


def k_tires(s, A, rng, W, D, H, o, p):
    n = rng.randint(3, 4); w = 0.0
    for k in range(n):
        du, dv = rng.uniform(-.08, .08), rng.uniform(-.08, .08)
        s.ring(A, "rubber", du, dv, w, w + .8, .55, 1.45, seg=12, bottom=k > 0)
        w += .82


def k_drum(s, A, rng, W, D, H, o, p):
    r = W / 2 - .07; m = "rebar" if rng.random() < .6 else "vend"
    s.oct(A, m, 0, 0, r, "uv", 0, H - .06, caps=(False, True), n=12)
    for w in (H * .33, H * .66):
        s.ring(A, m, 0, 0, w, w + .1, r + .005, r + .065, seg=12)
    s.oct(A, "metal", r * .5, 0, .12, "uv", H - .06, H, caps=(False, True))


def k_cart(s, A, rng, W, D, H, o, p):
    for (a, b) in ((.6, .7), (2.2, 2.3)):
        s.b("metal", -W / 2 + .3, W / 2 - .3, -D / 2, D / 2, a, b)
    for su in (-1, 1):
        for sv in (-1, 1):
            cu, cv = su * (W / 2 - .45), sv * (D / 2 - .15)
            s.b("dark", cu - .1, cu + .1, cv - .1, cv + .1, 0, .35)
            s.b("metal", cu - .05, cu + .05, cv - .05, cv + .05, .35, .6)
            s.b("metal", cu - .05, cu + .05, cv - .05, cv + .05, .7, 2.2)
    for sv in (-1, 1):
        s.b("metal", W / 2 - .4, W / 2 - .3, sv * (D / 2 - .15) - .05, sv * (D / 2 - .15) + .05, 2.3, 3.1)
    s.b("metal", W / 2 - .4, W / 2 - .3, -D / 2 + .1, D / 2 - .1, 3.1, 3.2)
    used = []
    for (wb, n) in ((.7, 2), (2.3, 2)):
        for _ in range(n):
            q = pp_spot(rng, used, .65, -W / 2 + .3, W / 2 - .5, -D / 2 + .1, D / 2 - .1)
            if q:
                a = rng.uniform(.4, .6)
                s.b(rng.choice(("box", "paper", "metal")), q[0] - a / 2, q[0] + a / 2, q[1] - a / 2 * .8, q[1] + a / 2 * .8, wb, wb + rng.uniform(.4, .9), rot=(rng.uniform(-20, 20), q[0], q[1]))
        used = []


def k_jersey(s, A, rng, W, D, H, o, p):
    d = D / 2
    s.pr(A, {"*": "conc", 0: None}, [(-d, 0), (d, 0), (d, .25), (.45, .9), (.3, H), (-.3, H), (-.45, .9), (-d, .25)], "vw", -W / 2, W / 2)


def k_flag(s, A, rng, W, D, H, o, p):
    s.b("conc", -.5, .5, -.5, .5, 0, .4)
    s.b("steel", -.3, .3, -.3, .3, .4, .5)
    s.tube(A, "metal", [(0, 0, .5), (0, 0, H - .4)], .1, seg=8, caps=(False, True))
    s.oct(A, "metal", 0, 0, .15, "uv", H - .35, H - .1)
    s.b("white", .16, .2, -.02, .02, 2.0, H - .6)
    top = H - .7; u = -.14; L0 = rng.uniform(2.5, 4.5) if rng.random() < .6 else rng.uniform(.6, 1.4)
    while u > -.5:
        L = L0 * rng.uniform(.55, 1.0)
        s.b("cloth", u - .1, u, -.03, .03, top - L, top)
        u -= .12


def k_sign(s, A, rng, W, D, H, o, p):
    s.b("conc", -W / 2, W / 2, -D / 2, D / 2, 0, .8)
    s.b("sign", -W / 2 + .4, W / 2 - .4, -.3, .3, .8, H - .25)
    s.b("metal", -W / 2 + .3, W / 2 - .3, -.4, .4, H - .25, H)
    for sg in (1, -1):
        f2 = Fr(s.W((0, sg * .3, 0)), p["yaw"] + (0 if sg > 0 else 180))
        letters(A, f2, "POLICE", 0.0, 1.7, 2.4, .15)
        s.b("white", -W / 2 + .7, W / 2 - .7, min(sg * .3, sg * .36), max(sg * .3, sg * .36), 1.15, 1.35)


WALL_HUNG, WALL_HUNG_IN = ("board", "map", "tv", "screens"), 0.15
UP_OK = ("desk", "board", "map", "tv", "screens", "console", "sinkunit", "file", "crate", "counter", "tbench", "drum", "mast", "table")
PP_OVER = []
KINDS = {}
for _n, _f in list(globals().items()):
    if _n.startswith("k_") and callable(_f):
        KINDS[_n[2:]] = _f


# ---------------- 전체 ----------------
def _pp_side(p, default):
    best = None
    for q in Y.PROPS:
        if q["k"] not in ("chair", "fallchair") or abs(q["f"] - p["f"]) > .1:
            continue
        d = math.hypot(q["x"] - p["x"], q["z"] - p["z"])
        if d < 4.6 and (best is None or d < best[0]):
            best = (d, q)
    if not best:
        return default
    r = math.radians(p["yaw"]); vx, vz = math.sin(r), math.cos(r)
    return 1 if (best[1]["x"] - p["x"]) * vx + (best[1]["z"] - p["z"]) * vz > 0 else -1


def _pp_acc(AS, p, cull):
    if not cull:
        k = "Xp" + p["k"]
        if k not in AS:
            AS[k] = Acc("PoliceXp" + p["k"], ORG)
        return AS[k]
    if "props" not in AS:                                            # 재질 하나가 가장 큰 것도 1.3만 → 하나로 (메시 수 줄임)
        AS["props"] = Acc("PoliceProps", ORG)
    return AS["props"]


def props(AS, seed, cull):
    rng = random.Random(seed + 100)
    PP_WARN.clear()
    cnt = {}; over = []
    for i, p in enumerate(Y.PROPS):
        w_, d_, h_ = Y.size(p["k"], p["o"])
        p["_side"] = _pp_side(p, -1 if p["k"] == "console" else 1)
        A = _pp_acc(AS, p, cull)
        px, pz = p["x"], p["z"]
        if p["k"] in WALL_HUNG:                                      # 벽걸이: 뒤를 벽 면 0.03 앞까지 (자리표는 판 두께 0.3 가운데라 0.18 떠 있었음)
            r_ = math.radians(p["yaw"]); px -= math.sin(r_) * WALL_HUNG_IN; pz -= math.cos(r_) * WALL_HUNG_IN
        fr = Fr((px, p["f"], pz), p["yaw"])
        s = PK(fr, p["k"], p["f"]); s.tilted = False
        fn = KINDS.get(p["k"], k_default)
        fn(s, A, rng, w_ - 2 * PE, d_ - 2 * PE, h_, p["o"], p)
        s.emit(A)
        if not s.tilted and (s.ext[0] > w_ / 2 + .01 or s.ext[1] > d_ / 2 + .01 + p["o"].get("mb", 0.0)):
            over.append("%s#%d 바닥 넘침 %.2f/%.2f %.2f/%.2f" % (p["k"], i, s.ext[0], w_ / 2, s.ext[1], d_ / 2))
        elif s.ext[2] > h_ + .01 and p["k"] not in UP_OK:
            over.append("%s#%d 위 넘침 %.2f/%.2f" % (p["k"], i, s.ext[2], h_))
        cnt[p["k"]] = cnt.get(p["k"], 0) + 1
    extras(AS, rng, cull)
    global PP_OVER
    PP_OVER = over
    return "소품 %d (종류 %d, 아직 상자 %s), 경고 %d, 넘침 %d" % (len(Y.PROPS), len(cnt), sorted(k for k in cnt if k not in KINDS), len(PP_WARN), len(over))


# ---------------- 현관 글자·간판 ----------------
FONT = {"P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
        "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
        "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
        "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
        "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
        "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"]}


def letters(A, fr, text, uc, w0, hgt, dep, mat="white", gap=1.6, d0=.005):
    """fr 의 +v 면에 입체 글자 (u = 오른쪽, w = 위). 칸 격자 → 바깥 면만 (칸 사이 면 없음). 뒷면은 면에서 d0 띄워 닫음."""
    cs = hgt / 7.0; dep = d0 + dep
    tot = sum(len(FONT[c][0]) for c in text) * cs + (len(text) - 1) * gap * cs
    u = uc - tot / 2
    for ch in text:
        g = FONT[ch]; nc = len(g[0])
        fill = lambda r, c: 0 <= r < 7 and 0 <= c < nc and g[r][c] == "#"
        for r in range(7):
            wt = w0 + (6 - r + 1) * cs; wb = wt - cs
            c = 0
            while c < nc:                                              # 앞면: 줄마다 이어진 칸
                if fill(r, c):
                    c1 = c
                    while fill(r, c1 + 1):
                        c1 += 1
                    A.face(mat, [fr.p(u + c * cs, dep, wb), fr.p(u + (c1 + 1) * cs, dep, wb), fr.p(u + (c1 + 1) * cs, dep, wt), fr.p(u + c * cs, dep, wt)], tuple(fr.v))
                    A.face(mat, [fr.p(u + c * cs, d0, wb), fr.p(u + (c1 + 1) * cs, d0, wb), fr.p(u + (c1 + 1) * cs, d0, wt), fr.p(u + c * cs, d0, wt)], tuple(-fr.v))
                    c = c1 + 1
                else:
                    c += 1
            for c in range(nc):
                if not fill(r, c):
                    continue
                ua, ub = u + c * cs, u + (c + 1) * cs
                if not fill(r - 1, c):
                    A.face(mat, [fr.p(ua, d0, wt), fr.p(ub, d0, wt), fr.p(ub, dep, wt), fr.p(ua, dep, wt)], tuple(fr.w))
                if not fill(r + 1, c):
                    A.face(mat, [fr.p(ua, d0, wb), fr.p(ub, d0, wb), fr.p(ub, dep, wb), fr.p(ua, dep, wb)], tuple(-fr.w))
                if not fill(r, c - 1):
                    A.face(mat, [fr.p(ua, d0, wb), fr.p(ua, d0, wt), fr.p(ua, dep, wt), fr.p(ua, dep, wb)], tuple(-fr.u))
                if not fill(r, c + 1):
                    A.face(mat, [fr.p(ub, d0, wb), fr.p(ub, d0, wt), fr.p(ub, dep, wt), fr.p(ub, dep, wb)], tuple(fr.u))
        u += (nc + gap) * cs


def extras(AS, rng, cull):
    A = _pp_acc(AS, dict(k="letters", f=0.0), cull)
    s = next(s for s in Y.SLABS if s["mat"] == "cano")
    x1 = s["r"][0][1]; z0, z1 = s["r"][0][2], s["r"][0][3]
    fr = Fr((x1, s["y0"], (z0 + z1) / 2), 90)                          # 현관 지붕 동쪽 면 (+v = 동쪽)
    hy = s["y1"] - s["y0"]
    letters(A, fr, "POLICE", 0.0, .2, hy - .4, .18)
