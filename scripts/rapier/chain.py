# 1·2·3타를 이어 칠 때 관절이 매끄럽게 이어지는 판 (2026-12-24 사용자: "연계할 때 관절이 부자연스럽다, 동작 자체는 좋다").
#   python scripts/rapier/chain.py [sheet]   → 검사 숫자(전 것과 나란히) + chain1~3.json · link1~2.json (게임에 올리는 값, make_anims.py 가 읽음) + 이음새 그림
# 당김 → 찌름은 motion.py · motion23.py 의 확정 시간표 그대로. 바꾼 것은 '돌아옴'과 '다음 당김' 뿐:
#   전: 찌름 → 준비 자세까지 다 돌아와 멈춤(.6초) → 다시 당김.   지금: 찌름 → 지나가는 자세 V(.6초, 안 멈춤) → 다음 당김.  다음 타가 없으면 V → 준비.
#   앞 타의 .6초 자세와 다음 타의 0초 자세가 같은 V 라, 게임이 0.1초 섞는 동안에도 어긋나지 않는다.
# 고치는 곳 = 아래 MIX(V 를 찌름·다음 당김·준비에서 얼마씩 섞을지), LEAVE(부위마다 찌름을 떠나는 때), 발 시간표.
import sys
from motion23 import *
import motion as M1

GAP, SETTLE = .6, .96                                     # 다음 타가 시작하는 때 / 다음 타가 없을 때 준비 자세에 닿는 때
#        찌름  다음 당김  준비     (엉덩이가 앞서고 손목·칼끝이 끌려오게: 아래로 갈수록 찌름 쪽이 많음)
MIX = {"hip": (.24, .44, .32), "pelvis": (.22, .48, .30), "chest": (.25, .52, .23), "head": (.25, .50, .25), "o": (.30, .47, .23), "arm": (.30, .48, .22), "aim": (.38, .37, .25), "left": (.28, .47, .25)}
LEAVE = {"hip": .325, "pelvis": .33, "chest": .342, "head": .34, "o": .35, "arm": .36, "aim": .37, "left": .365}
TP = {"hip": .10, "pelvis": .112, "chest": .13, "head": .12, "o": T0, "arm": .135, "aim": .14, "left": .14}          # 당김이 끝나는 때 (옛 시간표와 같음)
KEYS = {"arm": ("y", "eR", "tw"), "left": ("eL", "lh", "lw")}


def goals(p):                                             # 멈춘 자세 → 부위마다 목표 값
    k = grab2(p); hip = V(*p["hip"]); sh = V(hip[0], G + hip[1], hip[2]) + body(*p["pelvis"]) @ V(0, .40055, 0) + body(*p["chest"]) @ V(.9716, 1.44651, 0)
    return {"hip": hip, "pelvis": V(*p["pelvis"]), "chest": V(*p["chest"]), "head": V(*p["head"]), "aim": V(*p["bladeAim"]), "o": k["g"] - sh, **{c: np.atleast_1d(np.array(k[c], float)) for q in KEYS.values() for c in q}}
GR = goals(R0); GP = {n: goals(POSES[f"{n}타당김"]) for n in (1, 2, 3)}; GS = {n: goals(POSES[f"{n}타찌름"]) for n in (1, 2, 3)}
def via(n):                                               # n타 → n+1타 사이에 지나가는 자세
    v = {}
    for c in GR: a, b, r = MIX[next((g for g, q in KEYS.items() if c in q), c)]; v[c] = a * GS[n][c] + b * GP[n + 1][c] + r * GR[c]
    return v
GV = {1: via(1), 2: via(2)}


def herm(*k):
    """(시각, 값, 빠르기) 여러 개를 잇는 3차 곡선"""
    k = [(t, np.atleast_1d(np.array(v, float)), np.atleast_1d(np.array(m, float))) for t, v, m in k]
    def f(x):
        x = min(max(x, k[0][0]), k[-1][0]); i = max(i for i in range(len(k) - 1) if k[i][0] <= x); (a, y0, m0), (b, y1, m1) = k[i], k[i + 1]; h = b - a; q = (x - a) / h
        return (2 * q**3 - 3 * q * q + 1) * y0 + (q**3 - 2 * q * q + q) * h * m0 + (3 * q * q - 2 * q**3) * y1 + (q**3 - q * q) * h * m1
    return f
def flow(ta, a, tv, v, tb, b):                            # a → v → b 로 멈추지 않고 갈 때 v 에서의 빠르기 (넘치지 않는 만큼. 방향이 바뀌는 값은 0)
    a, v, b = (np.atleast_1d(np.array(x, float)) for x in (a, v, b)); h0, h1 = tv - ta, tb - tv; p, q = (v - a) / h0, (b - v) / h1; w1, w2 = 2 * h1 + h0, h1 + 2 * h0
    with np.errstate(divide="ignore", invalid="ignore"): return np.where(p * q > 1e-12, (w1 + w2) / (w1 / p + w2 / q), 0)


class Clip:
    """한 타. t0..맞음..멈춤은 옛 시간표(old)를 그대로 부르고, 앞뒤만 V 로 잇는다"""
    def __init__(s, n, old, end, feet_, leave=LEAVE, settle=SETTLE):
        s.n, s.old, s.end, s.f = n, old, end, feet_; pre, post = GV.get(n - 1), GV.get(n); S0_ = GS.get(n - 1); s.c = {}; s.has = pre is not None, post is not None
        for c in GR:
            g = next((g for g, q in KEYS.items() if c in q), c); lv = leave[g]
            if pre is not None: p = s.at_old(c, s.tp(g)); s.c[c, 0] = herm((0, pre[c], flow(LEAVE[g] - GAP, S0_[c], 0, pre[c], s.tp(g), p)), (s.tp(g), p, 0 * p))
            if post is not None: a = s.at_old(c, lv); s.c[c, 1] = herm((lv, a, 0 * a), (GAP, post[c], flow(lv, GS[n][c], GAP, post[c], GAP + TP[g], GP[n + 1][c])), (settle, GR[c], 0 * a), (end, GR[c], 0 * a))      # V 에서 빠르기도 다음 타와 같게 → 다음 타가 없으면 살짝 지나쳤다가 준비로 돌아옴
        s.lv = leave
    def tp(s, g): return TP[g]
    def at_old(s, c, t): return np.atleast_1d(np.array(s.old(c, t), float))
    def val(s, c, t):
        g = next((g for g, q in KEYS.items() if c in q), c)
        if s.has[0] and t < s.tp(g): return np.atleast_1d(s.c[c, 0](t))
        if s.has[1] and t > s.lv[g]: return np.atleast_1d(s.c[c, 1](t))
        return s.at_old(c, t)
    def pose_at(s, t):
        v = {c: s.val(c, t) for c in GR}; R = {"HumanoidRootPart": np.eye(3)}; reach = {}; hip = V(v["hip"][0], G + v["hip"][1], v["hip"][2])
        for n, k in zip(("LowerTorso", "UpperTorso", "Head"), ("pelvis", "chest", "head")): R[n] = body(*v[k])
        for sd, n in ((1, "Right"), (-1, "Left")):
            f = {c: q(t) for c, q in s.f[n].items()}; Rf, K = foot(f); R[n + "UpperLeg"], R[n + "LowerLeg"], _, reach[n + "다리"] = leg(hip + R["LowerTorso"] @ V(.49785 * sd, 0, 0), K, ry(f["knee"]) @ V(0, 0, -1), n); R[n + "Foot"] = Rf
        w = hip + R["LowerTorso"] @ V(0, .40055, 0); C = R["UpperTorso"]; sh = lambda sd: w + C @ V(.9716 * sd, 1.44651, 0)
        b = aim(*v["aim"]); y = unit(v["y"] - np.dot(v["y"], b) * b); R["RightHand"] = np.column_stack([np.cross(y, -b), y, -b])
        R["RightUpperArm"], R["RightLowerArm"], _, el, reach["오른팔"] = arm_dir(sh(1), sh(1) + v["o"] + GRIP * y, 1, C @ v["eR"], float(v["tw"][0])); reach["팔꿈치 접힘"] = el
        R["LeftUpperArm"], R["LeftLowerArm"], _, _, reach["왼팔"] = arm_dir(sh(-1), hip + R["LowerTorso"] @ v["lh"], -1, C @ v["eL"], 0); R["LeftHand"] = R["LeftLowerArm"] @ frm(v["lw"])
        return {"root": [round(float(x), 5) for x in hip + V(0, 1, 0)], "joints": {j: [round(x, 3) for x in euler(R[a].T @ R[c])] for j, (a, c, _, _) in J.items()}}, {k: round(float(x), 3) for k, x in reach.items()}
    def bake(s, fps=60): return [(i / fps, *s.pose_at(i / fps)) for i in range(round(s.end * fps) + 1)]


def old1(c, t):                                           # motion.py(1타) 의 시간표를 부위 목표로 읽기
    T = M1.T
    if c == "hip": return V(T["hipX"](t), T["hipY"](t), T["hipZ"](t))
    if c in ("pelvis", "chest", "head", "aim"): return T[c](t)
    if c == "o": return M1.hand(t) - M1.shoulder(t)
    if c in ("y", "eR", "tw"): return M1.between(c, T["roll"](t))
    x = T["left"](t)
    if c == "eL": return M1.between("eL", x)
    if c == "lw": return V(0, 0, 0)
    i = min(int(x), 2); L = [R0, P0, S0, R0]; h = mix(L[i]["left"]["hipHand"], L[i + 1]["left"]["hipHand"], x - i); return V(0, .20025, 0) + V(h[0] - .32 * max(0, (x - i) * (1 - x + i)) * (i == 1), h[1], h[2])
def old23(S):                                             # motion23.py(2·3타)
    def f(c, t):
        T = S.T
        if c == "hip": return V(T["hipX"](t), T["hipY"](t), T["hipZ"](t))
        if c in ("pelvis", "chest", "head", "aim"): return T[c](t)
        if c == "o": return S.hand(t) - S.shoulder(t)
        if c in ("y", "eR", "tw"): return S.between(c, T["roll"](t))
        x = T["left"](t); u = x - min(int(x), 2); return S.between(c, x) + (V(-1, 0, 0) * (S.arc if x > 1 else 0) * 4 * u * (1 - u) if c == "lh" else 0)
    return f


# ── 발 시간표 ── 이음새(.6초 = 다음 타 0초)에서 앞발이 땅에 섰다 다시 뜨지 않고, 뜬 채로 다음 자리로 바로 간다.  다음 타가 없으면 .81~.84초에 준비 자리로 내려디딤
V1R, V2R = dict(z=-1.0, up=.2, pitch=-10), dict(z=-.2, up=.22, pitch=-12)      # .6초에 오른발이 지나는 곳
K1, K2, K3 = M1.T, STRIKES[2](), STRIKES[3]()
def cut(f, a, tail): return lambda t: f(t) if t <= a else tail(t)
def head(lead, a, f): return lambda t: lead(t) if t < a else f(t)
F1 = {"Right": {"x": lambda t: .35, "knee": K1["ffYaw"], "yaw": K1["ffYaw"], "z": cut(K1["ffZ"], .365, curve([(.365, -1.75), (.42, -1.70), (GAP, V1R["z"]), (.84, -1.3), (.96, -1.3)])),
                "up": cut(K1["ffUp"], .365, curve([(.365, 0), (.50, .17), (GAP, V1R["up"]), (.84, 0), (.96, 0)])), "pitch": cut(K1["ffPitch"], .355, curve([(.355, 0), (.45, -16), (GAP, V1R["pitch"]), (.78, 5), (.84, 0), (.96, 0)]))},
      "Left": {c: (lambda v: lambda t: v)(v) for c, v in (("x", -.42), ("z", 1.05), ("yaw", 52), ("up", 0), ("knee", 42))} | {"pitch": cut(K1["rfPitch"], .33, curve([(.33, -27), (GAP, -15), (.90, -14), (.96, -14)]))}}
f2 = K2.f; F2 = {"Right": {**f2["Right"], "z": head(curve([(.365 - GAP, -1.75), (0, V1R["z"]), (.132, .1)]), .132, cut(f2["Right"]["z"], .42, curve([(.42, -1.6), (.47, -1.55), (GAP, V2R["z"]), (.81, -1.3), (.96, -1.3)]))),
                 "up": head(curve([(-.1, .17), (0, V1R["up"]), (.05, .2), (.132, .05)]), .132, cut(f2["Right"]["up"], .42, curve([(.42, 0), (.53, .2), (GAP, V2R["up"]), (.81, 0), (.96, 0)]))),
                 "pitch": head(curve([(-.15, -16), (0, V1R["pitch"]), (.122, -28)]), .122, cut(f2["Right"]["pitch"], .41, curve([(.41, 0), (.50, -16), (GAP, V2R["pitch"]), (.75, 5), (.81, 0), (.96, 0)]))),
                 "yaw": head(curve([(-.2, 0), (0, 3), (.14, 4)]), .14, f2["Right"]["yaw"]), "knee": head(curve([(-.2, 0), (0, 3), (.14, 4)]), .14, f2["Right"]["knee"]), "x": f2["Right"]["x"]},
      "Left": {**f2["Left"], "pitch": head(curve([(.33 - GAP, -27), (0, -15), (.09, -8)]), .09, f2["Left"]["pitch"])}}
f3 = K3.f; F3 = {"Right": {**f3["Right"], "z": head(curve([(.42 - GAP, -1.6), (0, V2R["z"]), (.14, 1.1)]), .14, f3["Right"]["z"]), "up": head(curve([(-.07, .2), (0, V2R["up"]), (.06, .2), (.14, 0)]), .14, f3["Right"]["up"]),
                 "pitch": head(curve([(-.1, -16), (0, V2R["pitch"]), (.07, -17), (.135, -14)]), .135, f3["Right"]["pitch"]), "yaw": head(curve([(-.18, 0), (0, -4), (.13, -24)]), .13, f3["Right"]["yaw"]), "knee": head(curve([(-.18, 0), (0, -3), (.13, -16)]), .13, f3["Right"]["knee"])},
      "Left": f3["Left"]}
CLIPS = {1: Clip(1, old1, 1.0, F1), 2: Clip(2, old23(K2), 1.0, F2), 3: Clip(3, old23(K3), 1.10, F3)}


FADE = .1
def blend(A, B, w): return {"root": [round(float(a * (1 - w) + b * w), 5) for a, b in zip(A["root"], B["root"])], "joints": {j: [round(v, 3) for v in euler(slerp(frm(A["joints"][j]), frm(B["joints"][j]), w))] for j in J}}
def combo(clips, ends, fps=60, last=2.3):                 # 게임처럼 .6초마다 다음 타, .1초 섞음
    out = []
    for i in range(round(last * fps) + 1):
        t = i / fps; n = min(int(t / GAP + 1e-6), 2); u = t - n * GAP; s = clips[n](min(u, ends[n]))
        out.append((t, blend(clips[n - 1](min(GAP + u, ends[n - 1])), s, u / FADE) if n and u < FADE - 1e-6 else s, {}))
    return out
NEW = lambda fps=60: combo([lambda t, n=n: CLIPS[n].pose_at(t)[0] for n in (1, 2, 3)], [CLIPS[n].end for n in (1, 2, 3)], fps)
OLD = lambda fps=60: combo([lambda t: M1.pose_at(t)[0], lambda t: K2.pose_at(t)[0], lambda t: K3.pose_at(t)[0]], [.70, .70, 1.10], fps)


# ── 움직이며 이어 칠 때 ── 게임은 .42초(attackRelease)에 다리를 걷기·달리기에 넘긴다. 그때 팔까지 준비 자세로 가지 않게, 상체만 V → 다음 당김 쪽으로 이어 가는 동작(Link1·2)을 겹쳐 튼다.
# 골반은 걷기 것을 쓰므로 허리 관절만 '걷기의 골반 위에서 가슴이 같은 쪽을 보게' 다시 셈한다. 끝(준비 자세)에서 .3초 더 멈춰 있어 게임이 천천히 끌 수 있음
REL, HOLD = .42, .30
def link(n):
    w = json.load(open(os.path.join(HERE, "move_walk.json"), encoding="utf-8"))["프레임"]; A = [frm(f["joints"]["Root"]) for f in w]; U, _, Vt = np.linalg.svd(np.mean(A, axis=0)); M = U @ Vt; out = []
    for i in range(round((SETTLE + HOLD - REL) * 60) + 1):
        s, _ = CLIPS[n].pose_at(min(REL + i / 60, CLIPS[n].end)); s = copy.deepcopy(s); C = frm(s["joints"]["Root"]) @ frm(s["joints"]["Waist"]); s["joints"]["Waist"] = [round(v, 3) for v in euler(M.T @ C)]; s["joints"]["Root"] = [round(v, 3) for v in euler(M)]; out.append((i / 60, s, {}))
    return out, M


if __name__ == "__main__":
    a = sys.argv[1:]; d = os.path.join(ROOT, "exports", "anim_ref", "rapier", "chain"); os.makedirs(d, exist_ok=True); new, old = NEW(), OLD()
    for n, (o, e) in {1: (M1.pose_at, .325), 2: (K2.pose_at, .325), 3: (K3.pose_at, 1.1)}.items():
        g = [max(ang2(frm(CLIPS[n].pose_at(t)[0]["joints"][j]), frm(o(t)[0]["joints"][j])) for j in J) for t in np.arange(0 if n == 1 else .1467, e + 1e-6, 1 / 60)]; print(f"{n}타 찌르는 부분이 확정본과 다른 정도: 최대 {max(g):.2f}도")
    v = lambda fr: {j: np.array([ang2(frm(p[1]["joints"][j]), frm(q[1]["joints"][j])) for p, q in zip(fr, fr[1:])]) for j in J}; vo, vn = v(old), v(new)
    print("이음새 구간에서 관절이 도는 양 (전 → 지금): 모두 더한 도수 | 한 프레임 최대 | 한 프레임 사이 빠르기 변화 최대")
    for a0, b0, nm in ((.345, .75, "1→2"), (.95, 1.35, "2→3")):
        i0, i1 = round(a0 * 60), round(b0 * 60); print(" ", nm)
        for j in J:
            x, y = vo[j][i0:i1], vn[j][i0:i1]; print(f"    {j:14s} {x.sum():4.0f} → {y.sum():4.0f} | {x.max():3.0f} → {y.max():3.0f} | {np.abs(np.diff(x)).max():4.1f} → {np.abs(np.diff(y)).max():4.1f}")
        print("    온몸 빠르기(도/프레임, 관절 평균)  전", [round(float(np.mean([vo[j][i] for j in J])), 1) for i in range(i0, i1)]); print("                                      지금", [round(float(np.mean([vn[j][i] for j in J])), 1) for i in range(i0, i1)])
    for n, C in CLIPS.items():
        fr = C.bake(); k = keys(fr); F = [fk(s) for _, s, _ in fr]; z = V(*SIZE["Foot"]) / 2
        print(f"── {n}타 ── 키 {len(k)}장, 길이 {C.end}, 뻗은 정도 최대", {q: max((r[q], round(t, 3)) for t, _, r in fr) for q in fr[0][2]})
        for f, e, p, q in {1: (("LeftFoot", -1, 0, 1.0), ("RightFoot", 1, .27, .36), ("RightFoot", 1, .845, 1.0)), 2: (("LeftFoot", -1, .08, .33), ("LeftFoot", -1, .425, 1.0), ("RightFoot", 1, .27, .415), ("RightFoot", 1, .815, 1.0)), 3: PLANT[3][1:]}[n]:
            w = np.array([P[f] + R[f] @ (z * V(0, -1, e)) for (t, _, _), (P, R) in zip(fr, F) if p <= t <= q]); print(f"  붙은 발 {f} {p}~{q}: 미끄러짐 {np.linalg.norm((w - w[0])[:, [0, 2]], axis=1).max():.3f} 위아래 {np.ptp(w[:, 1]):.3f}")
        seen = {}
        for t, s, r in fr:
            x = check("", {}, s, {}).split("문제: ")
            for q in x[1].split(", ") if len(x) > 1 else (): c = "".join(c for c in q if not c.isdigit() and c not in "-.%()"); seen.setdefault(c, []).append((round(t, 3), q))
        num = lambda a: abs(float("".join(c for c in a[1].split()[-1] if c in "0123456789.") or 0))
        for c, q in seen.items(): print("  겹침", c, f"{q[0][0]}~{q[-1][0]}초 {len(q)}장, 심한 것", max(q, key=num))
        json.dump({"맞는 순간": HIT, "길이": C.end, "키로 남길 프레임": k, "프레임": [{"t": round(t, 4), **s} for t, s, _ in fr]}, open(os.path.join(HERE, f"chain{n}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    UP = ("Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist")
    for n in (1, 2):
        fr, M = link(n); full = keys([(t, {"root": [0, 0, 0], "joints": {j: s["joints"][j] if j in UP else [0, 0, 0] for j in J}}, r) for t, s, r in fr]); print(f"상체만 이어 가기 {n}→{n + 1}: 키 {len(full)}장, 길이 {fr[-1][0]:.2f}초, 걷기 골반 {np.round(euler(M), 1)}")
        json.dump({"맞는 순간": HIT, "길이": fr[-1][0], "키로 남길 프레임": full, "프레임": [{"t": round(t, 4), **s} for t, s, _ in fr]}, open(os.path.join(HERE, f"link{n}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if "sheet" in a:
        from preview import *
        for v_ in ("side", "diag"):
            for nm, fr in (("전", old), ("지금", new)):
                L = [label(render(fr[i][1], v_, 300, 235), f"{nm} {i / 60:.2f}") for i in range(18, 90, 3)]; cv2.imencode(".png", grid(L, 8)[:, :, ::-1])[1].tofile(os.path.join(d, f"{v_}_{nm}.png"))
