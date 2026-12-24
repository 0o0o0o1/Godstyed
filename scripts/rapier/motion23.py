# 서리날개 레이피어 2타·3타 움직임. 1타(motion.py, 확정)는 건드리지 않고 그 안의 공통 함수만 빌려 쓴다.
#   python scripts/rapier/motion23.py [2|3]          → 검사 숫자 + motion2.json · motion3.json
#   python scripts/rapier/motion23.py 2 sheet        → 빨리 보는 그림 (exports/anim_ref/rapier/미리보기2_*.png)
#   python scripts/rapier/motion23.py text           → Studio 에 붙일 줄 (studio_motion.lua 가 읽음)
# 고치는 곳 = 아래 STRIKES 의 시간표. 자세 값은 targets.py 를 그대로 쓴다. 맞는 순간은 세 타 모두 T1 = 16/60초.
import sys
from motion import *

CH = ("x", "z", "yaw", "pitch", "up", "knee")


def grab2(p):
    o = grab(p); s, _, _ = solve(copy.deepcopy(p)); P, R = fk(s); W = P["LeftLowerArm"] + R["LeftLowerArm"] @ V(0, -.53217, 0); hip = V(*s["root"]) - V(0, 1, 0)
    o["lh"] = R["LowerTorso"].T @ (W - hip); o["lw"] = V(*p["left"].get("wrist", (0, 0, 0))); return o
KR = grab2(R0)
def feet(**k): return {c: curve(v) for c, v in k.items()}


class Strike:
    def __init__(s, n, end, T, right, left, c1, c2, c3, c4, tb, arc=0, rel=False):
        s.n, s.end, s.T, s.f, s.tb, s.arc, s.rel = n, end, T, {"Right": right, "Left": left}, tb, arc, rel; s.P, s.S = POSES[f"{n}타당김"], POSES[f"{n}타찌름"]; s.KP, s.KS = grab2(s.P), grab2(s.S)
        s.c = [V(*c) for c in (c1, c2, c3, c4)]; s.o0, s.o1 = s.KP["g"] - s.shoulder(T0), s.KS["g"] - s.shoulder(T1)
    def trunk(s, t): T = s.T; return V(T["hipX"](t), G + T["hipY"](t), T["hipZ"](t)), T["pelvis"](t), T["chest"](t), T["head"](t)
    def shoulder(s, t): hip, pel, ch, _ = s.trunk(t); return hip + body(*pel) @ V(0, .40055, 0) + body(*ch) @ V(.9716, 1.44651, 0)
    def between(s, k, x): L = [KR[k], s.KP[k], s.KS[k], KR[k]]; i = min(int(x), 2); return np.array(L[i]) * (1 - (x - i)) + np.array(L[i + 1]) * (x - i)
    def hand(s, t):
        A, B, R, T, c = s.KP["g"], s.KS["g"], KR["g"], s.T, s.c
        if t < T0: return bez(R, R + c[0], A + c[1], A, T["lift"](t))
        if t < T1: return V(A[0] + (B[0] - A[0]) * T["armX"](t), A[1] + (B[1] - A[1]) * T["armY"](t), (s.shoulder(t) + s.o0 + (s.o1 - s.o0) * T["armZ"](t))[2])
        b = aim(*T["aim"](t))
        if s.rel and t >= s.tb: o, q = B - s.shoulder(s.tb), R - s.shoulder(s.end); return s.shoulder(t) + bez(o, o + c[2], q + c[3], q, T["back"](t)) + T["push"](t) * b      # 몸이 많이 물러나는 3타: 어깨에 매달고 돌아옴 (안 그러면 팔이 늘어남)
        return (B if t < s.tb else bez(B, B + c[2], R + c[3], R, T["back"](t))) + T["push"](t) * b
    def pose_at(s, t):
        T = s.T; R = {"HumanoidRootPart": np.eye(3)}; reach = {}; hip, *dirs = s.trunk(t)
        for n, k in zip(("LowerTorso", "UpperTorso", "Head"), dirs): R[n] = body(*k)
        for sd, n in ((1, "Right"), (-1, "Left")):
            f = {c: q(t) for c, q in s.f[n].items()}; Rf, K = foot(f); R[n + "UpperLeg"], R[n + "LowerLeg"], _, reach[n + "다리"] = leg(hip + R["LowerTorso"] @ V(.49785 * sd, 0, 0), K, ry(f["knee"]) @ V(0, 0, -1), n); R[n + "Foot"] = Rf
        w = hip + R["LowerTorso"] @ V(0, .40055, 0); C = R["UpperTorso"]; sh = lambda sd: w + C @ V(.9716 * sd, 1.44651, 0)
        x = T["roll"](t); b = aim(*T["aim"](t)); y = s.between("y", x); y = unit(y - np.dot(y, b) * b); R["RightHand"] = np.column_stack([np.cross(y, -b), y, -b])
        R["RightUpperArm"], R["RightLowerArm"], _, el, reach["오른팔"] = arm_dir(sh(1), s.hand(t) + GRIP * y, 1, C @ s.between("eR", x), float(s.between("tw", x))); reach["팔꿈치 접힘"] = el
        x = T["left"](t); u = x - min(int(x), 2); h = s.between("lh", x) + V(-1, 0, 0) * (s.arc if x > 1 else 0) * 4 * u * (1 - u)
        R["LeftUpperArm"], R["LeftLowerArm"], _, _, reach["왼팔"] = arm_dir(sh(-1), hip + R["LowerTorso"] @ h, -1, C @ s.between("eL", x), 0); R["LeftHand"] = R["LeftLowerArm"] @ frm(s.between("lw", x))
        return {"root": [round(float(v), 5) for v in hip + V(0, 1, 0)], "joints": {j: [round(v, 3) for v in euler(R[a].T @ R[c])] for j, (a, c, _, _) in J.items()}}, {k: round(float(v), 3) for k, v in reach.items()}
    def bake(s, fps=60): return [(i / fps, *s.pose_at(i / fps)) for i in range(round(s.end * fps) + 1)]


def body_T(P, S, end, z, y, x, pel, ch, hd):
    """몸통 시간표: z·pel·ch·hd = (밀기 시작, 가장 빠른 때, 멈춤, 돌아오는 키, 터지는 정도)"""
    s = lambda k, i, a: surge([(0, a)], P[k] if i is None else P[k][i], S[k] if i is None else S[k][i], *z_(k)[:3], z_(k)[3] + [(end, a)], z_(k)[4]); z_ = lambda k: {"hip": z, "pelvis": pel, "chest": ch, "head": hd}[k]
    return {"hipZ": s("hip", 2, R0["hip"][2]), "hipY": curve(y), "hipX": curve(x), "pelvis": s("pelvis", None, R0["pelvis"]), "chest": s("chest", None, R0["chest"]), "head": s("head", None, R0["head"])}


P2, S2, P3, S3 = (POSES[k] for k in ("2타당김", "2타찌름", "3타당김", "3타찌름")); RA = R0["bladeAim"]
STRIKES = {
    2: lambda: Strike(2, .70, {
        **body_T(P2, S2, .70, z=(.105, .226, .325, [(.58, -.26, 1)], 1.3), pel=(.115, .231, .32, [(.585, (37, -3, 2), 1)], 1.3), ch=(.132, .24, .322, [(.61, (50, -6, -3), 1)], 1.5), hd=(.12, .20, .30, [(.34, S2["head"]), (.58, (7, 0, 2), 1)], 1),
                 y=[(0, 1.86), (.115, 2.02, 1), (.19, 1.93), (T1, 1.82), (.33, 1.765), (.58, 1.875, 1), (.70, 1.86)], x=[(0, 0), (.11, -.05), (.264, 0), (.70, 0)]),
        "lift": curve([(0, 0), (.13, 1, 1), (.155, 1)]),
        "armX": curve([(.13, 0), (.165, .12), (.205, .42), (.24, .87), (T1, 1)]), "armY": curve([(.13, 0), (.165, .18), (.20, .55), (.233, .85), (T1, 1)]), "armZ": curve([(.13, 0), (T1, 1, 1.8)]),
        "push": curve([(0, 0), (T1, 0), (.305, .06), (.36, 0), (.70, 0)]), "back": curve([(0, 0), (.345, 0), (.62, 1, 1), (.70, 1)]),
        "aim": curve([(0, RA), (.01, RA), (.125, P2["bladeAim"], 1), (.218, (4, 5), 1), (.264, S2["bladeAim"]), (.36, S2["bladeAim"]), (.63, (28, 6), 1), (.70, RA)]),
        "roll": curve([(0, 0), (.01, 0), (.13, 1, 1), (.135, 1), (.245, 2, 1), (.35, 2), (.63, 3, 1), (.70, 3)]),
        "left": curve([(0, 0), (.02, 0), (.135, 1, 1), (.15, 1), (.285, 2, 1.4), (.37, 2), (.62, 3, 1), (.70, 3)]),
    },  # 앞발(오른발): 뒤로 거두었다가 → 내디딤 → 들어서 돌아옴.  뒷발(왼발): 시작할 때 살짝 당겨 디디고, 돌아올 때 앞발에 무게가 있는 동안 제자리로
        right=feet(x=[(0, .35), (.13, .3), (.25, .32), (.40, .32), (.55, .35), (.70, .35)], z=[(0, -1.3), (.02, -1.3), (.13, .1, 1), (.138, .1), (.25, -1.6, 1.2), (.42, -1.6), (.57, -1.3, 1), (.70, -1.3)],
                   yaw=[(0, 4), (.14, 4), (.25, 0), (.42, 0), (.57, 4), (.70, 4)], pitch=[(0, 0), (.015, 0), (.12, -28, 1), (.145, -26), (.20, 6), (.235, 15), (.248, 14), (.27, 0), (.41, 0), (.48, -9), (.57, 0), (.70, 0)],
                   up=[(0, 0), (.02, 0), (.075, .22), (.13, .05), (.14, .05), (.195, .24), (.25, 0), (.42, 0), (.49, .16), (.57, 0), (.70, 0)], knee=[(0, 4), (.14, 4), (.25, 0), (.42, 0), (.57, 4), (.70, 4)]),
        left=feet(x=[(0, -.42), (.70, -.42)], z=[(0, 1.05), (.005, 1.05), (.075, .9, 1), (.335, .9), (.42, 1.05, 1), (.70, 1.05)], yaw=[(0, 52), (.075, 50), (.335, 50), (.42, 52), (.70, 52)],
                  pitch=[(0, -14), (.09, -8, 1), (.12, -8), (.24, -20), (.30, -21), (.33, -21), (.42, -22), (.57, -13, 1), (.70, -14)], up=[(0, 0), (.005, 0), (.04, .05), (.075, 0), (.335, 0), (.378, .06), (.42, 0), (.70, 0)], knee=[(0, 42), (.075, 40), (.335, 40), (.42, 42), (.70, 42)]),
        c1=(.35, .1, -.1), c2=(.15, -.5, -.25), c3=(.1, -.1, .5), c4=(.15, .5, -.3), tb=.345),
    3: lambda: Strike(3, 1.10, {
        **body_T(P3, S3, 1.10, z=(.11, .222, .315, [(.42, -1.05), (.72, .35, 1), (1.0, -.27, 1)], 1.3), pel=(.115, .228, .325, [(.43, S3["pelvis"]), (.74, (10, 3, 0), 1), (1.0, (37, -3, 2), 1)], 1.3), ch=(.132, .24, .33, [(.43, (40, 29, -4)), (.76, (34, 4, -3), 1), (1.02, (51, -6, -3), 1)], 1.5), hd=(.12, .20, .30, [(.43, S3["head"]), (.76, (7, 1, 2), 1), (1.0, (8, 0, 2), 1)], 1),
                 y=[(0, 1.86), (.12, 1.6, 1), (.19, 1.52), (.235, 1.34), (T1, 1.12), (.33, 1.10), (.43, 1.14), (.73, 1.80, 1), (1.0, 1.87), (1.10, 1.86)], x=[(0, 0), (.11, .05), (.264, .02), (.43, .02), (.72, .06), (1.0, 0), (1.10, 0)]),
        "lift": curve([(0, 0), (.13, 1, 1), (.155, 1)]),
        "armX": curve([(.13, 0), (.165, .12), (.205, .42), (.24, .87), (T1, 1)]), "armY": curve([(.13, 0), (.165, .18), (.20, .55), (.233, .85), (T1, 1)]), "armZ": curve([(.13, 0), (T1, 1, 1.8)]),
        "push": curve([(0, 0), (T1, 0), (.31, .08), (.40, 0), (1.10, 0)]), "back": curve([(0, 0), (.43, 0), (.88, 1, 1), (1.10, 1)]),
        "aim": curve([(0, RA), (.01, RA), (.14, P3["bladeAim"], 1.1), (.264, S3["bladeAim"]), (.44, S3["bladeAim"]), (.92, (28, 6), 1), (1.10, RA)]),
        "roll": curve([(0, 0), (.02, 0), (.14, 1, 1), (.155, 1), (.255, 2, 1.2), (.44, 2), (.90, 3, 1), (1.10, 3)]),
        "left": curve([(0, 0), (.02, 0), (.135, 1, 1), (.145, 1), (.29, 2, 1.3), (.43, 2), (.80, 3, 1), (1.10, 3)]),
    },  # 발 바꿔 딛기: 오른발을 뒤로 빼 디디는 동안 왼발이 떠서 앞으로 지나가 깊게 내디딤. 돌아올 때는 왼발부터 뒤로, 그다음 오른발을 앞으로
        right=feet(x=[(0, .35), (.12, .42), (.70, .42), (.94, .35), (1.10, .35)], z=[(0, -1.3), (.005, -1.3), (.12, 1.1, 1), (.70, 1.1), (.94, -1.3, 1), (1.10, -1.3)], yaw=[(0, 4), (.12, -24, 1), (.70, -24), (.94, 4, 1), (1.10, 4)],
                   pitch=[(0, 0), (.06, -16), (.12, -14), (.135, -14), (.20, -36), (T1, -48), (.33, -56), (.43, -54), (.66, -16, 1), (.70, -17), (.80, -10), (.90, 8), (.94, 0), (1.10, 0)], up=[(0, 0), (.005, 0), (.06, .22), (.12, 0), (.70, 0), (.82, .22), (.94, 0), (1.10, 0)], knee=[(0, 4), (.12, -16, 1), (.70, -16), (.94, 4, 1), (1.10, 4)]),
        left=feet(x=[(0, -.42), (.135, -.45), (.25, -.42), (1.10, -.42)], z=[(0, 1.05), (.05, 1.05), (.25, -2.15, 1.1), (.44, -2.15), (.72, 1.05, 1), (1.10, 1.05)], yaw=[(0, 52), (.01, 52), (.20, 2, 1), (.25, 0), (.44, 0), (.72, 52, 1), (1.10, 52)],
                  pitch=[(0, -14), (.05, -26), (.15, -14), (.20, 6), (.235, 15), (.248, 14), (.27, 0), (.43, 0), (.50, -14), (.72, -14), (1.10, -14)], up=[(0, 0), (.05, 0), (.16, .32), (.25, 0), (.44, 0), (.57, .22), (.72, 0), (1.10, 0)], knee=[(0, 42), (.01, 42), (.20, 2, 1), (.25, 0), (.44, 0), (.72, 42, 1), (1.10, 42)]),
        c1=(.3, -.2, .2), c2=(.15, -.1, -.5), c3=(.05, 0, .45), c4=(.1, .15, -.2), tb=.43, arc=.25, rel=True),
}
PLANT = {2: (("LeftFoot", -1, .08, .33), ("LeftFoot", -1, .425, .7), ("RightFoot", 1, .27, .415), ("RightFoot", 1, .575, .7)),       # 붙어 있어야 하는 발: 이름, 발끝(-1)/뒤꿈치(1), 부터, 까지
         3: (("LeftFoot", -1, 0, .03), ("RightFoot", -1, .125, .695), ("LeftFoot", 1, .27, .435), ("LeftFoot", -1, .725, 1.1), ("RightFoot", 1, .945, 1.1))}


def report2(n, S, fr):
    F = [(t, *fk(s)) for t, s, _ in fr]; dt = fr[1][0]; gap = lambda a, b: max((round(ang2(frm(a["joints"][j]), frm(b["joints"][j])), 1), j) for j in J)
    print(f"── {n}타 ──"); [print(f"  {t:.3f}초 = {k}: 가장 다른 관절 {gap(S.pose_at(t)[0], solve(copy.deepcopy(POSES[k]))[0])}") for t, k in ((0, "준비"), (T0, f"{n}타당김"), (T1, f"{n}타찌름"), (S.end, "준비"))]
    k = keys(fr); z = V(*SIZE["Foot"]) / 2
    def it(t):      # 게임처럼 키 사이를 곧게 이었을 때
        i = min(max(np.searchsorted([fr[a][0] for a in k], t, "right") - 1, 0), len(k) - 2); a, b = fr[k[i]], fr[k[i + 1]]; u = (t - a[0]) / (b[0] - a[0])
        return fk({"root": list(np.array(a[1]["root"]) * (1 - u) + np.array(b[1]["root"]) * u), "joints": {j: euler(slerp(frm(a[1]["joints"][j]), frm(b[1]["joints"][j]), u)) for j in J}})
    for f, e, a, b in PLANT[n]: q = np.array([P[f] + R[f] @ (z * V(0, -1, e)) for P, R in map(it, np.linspace(a, b, 60))]); print(f"  붙은 발 {f} {a}~{b}초: 미끄러짐 {np.linalg.norm((q - q[0])[:, [0, 2]], axis=1).max():.3f}, 위아래 {np.ptp(q[:, 1]):.3f}")
    print("  뻗은 정도 최대", {q: max((r[q], round(t, 3)) for t, _, r in fr) for q in fr[0][2]})
    v = {j: np.array([ang2(frm(a[1]["joints"][j]), frm(b[1]["joints"][j])) for a, b in zip(fr, fr[1:])]) for j in J}; print("  한 프레임에 많이 도는 관절", sorted(((round(float(w.max())), j, round(fr[int(w.argmax())][0], 3)) for j, w in v.items()), reverse=True)[:6])
    g = [tipof(P, R) for _, P, R in F]; tp = np.array([b for _, b in g]); d = np.diff(tp, axis=0); sp = np.linalg.norm(d, axis=1) / dt; i0 = round(.15 / dt)
    print(f"  칼끝 빠르기 최대: 당김 {sp[:8].max():.0f} 찌름 {sp[8:17].max():.0f} 돌아옴 {sp[18:].max():.0f} 스터드/초.  칼끝 가는 방향과 칼 방향 차이", [f"{fr[i + 1][0]:.3f}:{ang(d[i], tp[i] - g[i][0]):.0f}" for i in range(i0, 16)])
    seen = {}
    for t, s, r in fr:
        x = check("", {}, s, {}).split("문제: ")
        for q in x[1].split(", ") if len(x) > 1 else (): c = "".join(c for c in q if not c.isdigit() and c not in "-.%()"); seen.setdefault(c, []).append((round(t, 3), q))
    num = lambda a: abs(float("".join(c for c in a[1].split()[-1] if c in "0123456789.") or 0))
    for c, q in seen.items(): print("  겹침", c, f"{q[0][0]}~{q[-1][0]}초 {len(q)}장, 심한 것", max(q, key=num))
    print("  키", len(k), "장"); return k


if __name__ == "__main__":
    a = sys.argv[1:]; pick = [int(x) for x in a if x in ("2", "3")] or [2, 3]; d = os.path.join(ROOT, "exports", "anim_ref", "rapier")
    for n in pick:
        S = STRIKES[n](); fr = S.bake()
        if "text" in a: k = keys(fr); print(f"[{n}]\n" + "\n".join(f"{round(fr[i][0] * 60)}:" + ",".join(f"{x * 1000:.0f}" for x in fr[i][1]["root"]) + "," + ",".join(f"{x * 10:.0f}" for j in J for x in fr[i][1]["joints"][j]) for i in k)); continue
        k = report2(n, S, fr); json.dump({"맞는 순간": HIT, "길이": S.end, "키로 남길 프레임": k, "프레임": [{"t": round(t, 4), **s} for t, s, _ in fr]}, open(os.path.join(HERE, f"motion{n}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        if "sheet" in a:
            from preview import *
            for v, w, h, c in (("side", 370, 260, 5), ("zoom", 250, 260, 7), ("diag", 300, 250, 6)):
                L = [label(render(s, v, w, h, trail=[tipof(*fk(q))[0] for _, q, _ in fr[:i + 1]] if v == "side" else None), f"{t:.3f}" + (" 맞음" if abs(t - T1) < .009 else "")) for i, (t, s, _) in enumerate(fr) if (i <= 20 and i % 2 == 0) or i == 15 or (i > 20 and i % (3 if n == 2 else 4) == 0)]
                cv2.imencode(".png", grid(L, c)[:, :, ::-1])[1].tofile(os.path.join(d, f"미리보기{n}_{v}.png"))
