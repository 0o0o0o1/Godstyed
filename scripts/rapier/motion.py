# 서리날개 레이피어 1타 움직임: 목표(발·골반·가슴·손·칼끝)를 시간표대로 움직이고 프레임마다 관절로 푼다.
#   python scripts/rapier/motion.py          → 검사 숫자 + scripts/rapier/motion1.json (관절 값, 60프레임)
#   python scripts/rapier/motion.py sheet    → 펼친 미리보기 그림도 (exports/anim_ref/rapier/미리보기_*.png)
#   python scripts/rapier/motion.py text     → Studio 에 붙일 줄 (studio_motion.lua 가 읽음)
# 고치는 곳 = 아래 "시간표". 자세 값은 targets.py 의 준비·1타당김·1타찌름을 그대로 쓴다 (R·P·S).
import copy, json, os, sys
import numpy as np
from pose import *

END, HIT = .70, .27
R0, P0, S0 = (copy.deepcopy(POSES[k]) for k in ("준비", "1타당김", "1타찌름"))


def curve(keys):
    """(시각, 값) 여러 개를 매끄럽게 잇는다 (넘치지 않는 3차 곡선, 꼭대기·바닥에서는 저절로 멈춤).
    (시각, 값, k) 로 적으면 앞 키에서 멈췄다가 한 번에 간다: k=1 가운데가 가장 빠름, 클수록 뒤에서 터짐"""
    e = [k[2] if len(k) > 2 else 0 for k in keys] + [0]
    t = np.array([k[0] for k in keys], float); y = np.array([np.atleast_1d(k[1]) for k in keys], float); h = np.diff(t); d = np.diff(y, axis=0) / h[:, None]; m = np.zeros_like(y)
    for i in range(1, len(t) - 1):
        for j in range(y.shape[1]):
            a, b = d[i - 1, j], d[i, j]
            if a * b > 0 and not e[i] and not e[i + 1]: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i, j] = (w1 + w2) / (w1 / a + w2 / b)
    def f(x):
        x = min(max(x, t[0]), t[-1]); i = min(np.searchsorted(t, x, "right") - 1, len(h) - 1); s = (x - t[i]) / h[i]
        if e[i + 1]: q = s**e[i + 1]; v = y[i] + (y[i + 1] - y[i]) * q * q * (3 - 2 * q); return v if len(v) > 1 else float(v[0])
        v = (2 * s**3 - 3 * s**2 + 1) * y[i] + (s**3 - 2 * s**2 + s) * h[i] * m[i] + (3 * s**2 - 2 * s**3) * y[i + 1] + (s**3 - s**2) * h[i] * m[i + 1]
        return v if len(v) > 1 else float(v[0])
    return f
def surge(pre, P, S, t0, tp, t1, post, p=1):
    """몸통용: t0 에 P 에서 밀기 시작 → tp 에 가장 빠름 → 맞는 순간(T1) 정확히 S 를 지나고 → 꼬리를 끌며 t1 에 멈춤. 손이 딱 서도 몸은 더 밀려 들어가 온몸이 같이 멈추지 않는다. p 가 크면 뒤에서 터짐"""
    x = np.linspace(t0, t1, 600); q = np.clip((x - t0) / (tp - t0), 0, 1)**p; v = np.where(x < tp, (3 - 2 * q) * q * q, np.clip(1 - (x - tp) / (t1 - tp), 0, 1)**3 * (1 + 3 * (x - tp) / (t1 - tp)))
    I = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); I /= np.interp(T1, x, I); P, S = np.array(P, float), np.array(S, float); a, e = curve(pre + [(t0, P, 1)]), P + (S - P) * I[-1]; b = curve([(t1, e)] + post)
    def f(t): y = a(t) if t <= t0 else b(t) if t >= t1 else P + (S - P) * np.interp(t, x, I); return y if np.ndim(y) else float(y)
    f.end = e; return f
T0, T1 = .13, 16 / 60                         # 손이 나가기 시작 / 다 뻗음 (0.27 에 가장 가까운 프레임)
def bez(a, b, c, d, s): return (1 - s)**3 * a + 3 * s * (1 - s)**2 * b + 3 * s**2 * (1 - s) * c + s**3 * d


def grab(p):                                  # 정한 자세를 풀어 손·팔꿈치 값을 뽑는다
    s, n, g = solve(copy.deepcopy(p)); P, R = fk(s); C = R["UpperTorso"]; o = {"g": g, "y": R["RightHand"][:, 1], "tw": n["아래팔비틀림"]}
    for sd, x in (("Right", 1), ("Left", -1)):
        S = P[sd + "UpperArm"] + R[sd + "UpperArm"] @ V(-.50053 * x, .41892, 0); E = P[sd + "UpperArm"] + R[sd + "UpperArm"] @ V(0, -.35501, 0); W = P[sd + "LowerArm"] + R[sd + "LowerArm"] @ V(0, -.53217, 0)
        b = unit(W - S); e = E - S; o["e" + sd[0]] = C.T @ unit(e - np.dot(e, b) * b)
    return o
KR, KP, KS = grab(R0), grab(P0), grab(S0); BS = aim(*S0["bladeAim"])
mix = lambda a, b, s: tuple(np.array(a, float) * (1 - s) + np.array(b, float) * s)

# ── 시간표 (초) ── 출발·정점이 발 → 골반 → 가슴 → 손 → 칼끝 순서로 어긋나 있다
hipR, hipP, hipS = R0["hip"], P0["hip"], S0["hip"]
T = {
    "hipZ": surge([(0, hipR[2])], hipP[2], hipS[2], .098, .226, .325, [(.57, -.25, 1), (END, hipR[2])], 1.3),
    "hipY": curve([(0, hipR[1]), (.11, hipP[1], 1), (.185, 1.69), (T1, hipS[1]), (.33, 1.545), (.58, 1.88, 1), (END, hipR[1])]),
    "hipX": curve([(0, hipR[0]), (.11, hipP[0]), (.264, hipS[0]), (.34, hipS[0]), (.57, hipR[0]), (END, hipR[0])]),
    "pelvis": surge([(0, R0["pelvis"])], P0["pelvis"], S0["pelvis"], .11, .231, .32, [(.575, (37, -3, 2), 1), (END, R0["pelvis"])], 1.3),
    "chest": surge([(0, R0["chest"])], P0["chest"], S0["chest"], .132, .24, .322, [(.60, (50, -6, -3), 1), (END, R0["chest"])], 1.5),
    "head": surge([(0, R0["head"])], P0["head"], S0["head"], .12, .20, .30, [(.34, S0["head"]), (.57, (7, 0, 2), 1), (END, R0["head"])]),
    # 앞발(오른발): 발끝 들기 → 들려서 나감 → 뒤꿈치 먼저 딛고 → 맞는 순간 발바닥이 붙음 → 들어서 돌아옴
    "ffZ": curve([(0, -1.3), (.12, -1.3), (.25, -1.75, 1.2), (.365, -1.75), (.525, -1.3, 1), (END, -1.3)]),
    "ffUp": curve([(0, 0), (.115, 0), (.19, .25), (.25, 0), (.365, 0), (.44, .17), (.525, 0), (END, 0)]),
    "ffPitch": curve([(0, 0), (.02, 0), (.105, 18, 1), (.18, 11), (.235, 15), (.248, 14), (.27, 0), (.355, 0), (.43, -9), (.525, 0), (END, 0)]),
    "ffYaw": curve([(0, 4), (.12, 4), (.25, 0), (.365, 0), (.525, 4), (END, 4)]),
    # 뒷발(왼발): 발끝은 붙은 채 뒤꿈치만. 가장 먼저 밀기 시작
    "rfPitch": curve([(0, -14), (.075, -11), (.095, -11.5), (.24, -26), (.31, -27), (.33, -27), (.54, -13, 1), (END, -14)]),
    "lift": curve([(0, 0), (.13, 1, 1), (.155, 1)]),                    # 준비 → 당김 (손)
    "armX": curve([(.13, 0), (.165, .12), (.205, .42), (.24, .87), (T1, 1)]), "armY": curve([(.13, 0), (.165, .18), (.20, .55), (.233, .85), (T1, 1)]),      # 당김 → 찌름: 옆·높이를 먼저 맞추고
    "armZ": curve([(.13, 0), (T1, 1, 1.8)]),              # 어깨에서 앞으로 뻗기는 마지막에 (칼 방향으로만 곧게)
    "push": curve([(0, 0), (T1, 0), (.305, .06), (.36, 0), (END, 0)]),            # 맞은 뒤 칼 방향으로 살짝 더 밀림
    "back": curve([(0, 0), (.345, 0), (.61, 1, 1), (END, 1)]),                      # 찌름 → 준비 (손)
    "aim": curve([(0, R0["bladeAim"]), (.01, R0["bladeAim"]), (.15, P0["bladeAim"], 1.1), (.264, S0["bladeAim"]), (.36, (9, 5)), (.63, (28, 6), 1), (END, R0["bladeAim"])]),
    "roll": curve([(0, 0), (.02, 0), (.14, 1, 1), (.155, 1), (.258, 2, 1.2), (.36, 2), (.62, 3, 1), (END, 3)]),     # 손 돌림·팔꿈치·비틀림: 0 준비 1 당김 2 찌름 3 준비
    "left": curve([(0, 0), (.02, 0), (.135, 1, 1), (.15, 1), (.285, 2, 1.4), (.37, 2), (.62, 3, 1), (END, 3)]),
}
def trunk(t): return V(T["hipX"](t), G + T["hipY"](t), T["hipZ"](t)), T["pelvis"](t), T["chest"](t), T["head"](t)      # 골반 자리, 골반·가슴·머리 방향 (손·발 계산이 모두 이것을 씀)
def between(k, x):                            # 0·1·2·3 = 준비·당김·찌름·준비 사이 값
    L = [KR[k], KP[k], KS[k], KR[k]]; i = min(int(x), 2); return np.array(L[i]) * (1 - (x - i)) + np.array(L[i + 1]) * (x - i)
def shoulder(t):
    hip, pel, ch, _ = trunk(t); return hip + body(*pel) @ V(0, .40055, 0) + body(*ch) @ V(.9716, 1.44651, 0)
OFF0, OFF1 = KP["g"] - shoulder(T0), KS["g"] - shoulder(T1)
def hand(t):                                  # 쥔 곳이 지나는 길 (HumanoidRootPart 기준)
    if t < T0: return bez(KR["g"], KR["g"] + V(.15, -.25, .2), KP["g"] + V(.1, -.05, -.45), KP["g"], T["lift"](t))
    if t < T1: return V(KP["g"][0] + (KS["g"][0] - KP["g"][0]) * T["armX"](t), KP["g"][1] + (KS["g"][1] - KP["g"][1]) * T["armY"](t), (shoulder(t) + OFF0 + (OFF1 - OFF0) * T["armZ"](t))[2])
    b = aim(*T["aim"](t))
    if t < .345: return KS["g"] + T["push"](t) * b
    return bez(KS["g"], KS["g"] - .8 * BS, KR["g"] + V(.15, -.12, -.1), KR["g"], T["back"](t)) + T["push"](t) * b


def pose_at(t):
    R = {"HumanoidRootPart": np.eye(3)}; reach = {}; hip, *dirs = trunk(t)
    for n, k in zip(("LowerTorso", "UpperTorso", "Head"), dirs): R[n] = body(*k)
    feet = {"Right": dict(x=.35, z=T["ffZ"](t), yaw=T["ffYaw"](t), pitch=T["ffPitch"](t), up=T["ffUp"](t)), "Left": dict(R0["leftFoot"], pitch=T["rfPitch"](t))}
    for s, n in ((1, "Right"), (-1, "Left")):
        f = feet[n]; Rf, K = foot(f); R[n + "UpperLeg"], R[n + "LowerLeg"], _, reach[n + "다리"] = leg(hip + R["LowerTorso"] @ V(.49785 * s, 0, 0), K, ry(f.get("knee", f["yaw"])) @ V(0, 0, -1), n); R[n + "Foot"] = Rf
    waist_ = hip + R["LowerTorso"] @ V(0, .40055, 0); C = R["UpperTorso"]; sh = lambda s: waist_ + C @ V(.9716 * s, 1.44651, 0)
    x = T["roll"](t); b = aim(*T["aim"](t)); y = between("y", x); y = unit(y - np.dot(y, b) * b); Rh = np.column_stack([np.cross(y, -b), y, -b])
    R["RightUpperArm"], R["RightLowerArm"], _, el, reach["오른팔"] = arm_dir(sh(1), hand(t) + GRIP * y, 1, C @ between("eR", x), float(between("tw", x))); R["RightHand"] = Rh; reach["팔꿈치 접힘"] = el
    x = T["left"](t); i = min(int(x), 2); L = [R0, P0, S0, R0]; hh = mix(L[i]["left"]["hipHand"], L[i + 1]["left"]["hipHand"], x - i); hh = (hh[0] - .32 * max(0, (x - i) * (1 - x + i)) * (i == 1), hh[1], hh[2])
    R["LeftUpperArm"], R["LeftLowerArm"], _, _, reach["왼팔"] = arm_dir(sh(-1), hip + R["LowerTorso"] @ (V(0, .20025, 0) + V(*hh)), -1, C @ between("eL", x), 0); R["LeftHand"] = R["LeftLowerArm"]
    return {"root": [round(float(v), 5) for v in hip + V(0, 1, 0)], "joints": {j: [round(v, 3) for v in euler(R[a].T @ R[c])] for j, (a, c, _, _) in J.items()}}, {k: round(float(v), 3) for k, v in reach.items()}


def bake(fps=60): return [(i / fps, *pose_at(i / fps)) for i in range(round(END * fps) + 1)]
def tipof(P, R): g = P["RightHand"] + R["RightHand"] @ V(0, -.15778, 0); return g, g - TIP * R["RightHand"][:, 2]


def report(fr):
    """프레임을 다시 조립해서 잰다: 정한 자세와 맞는지 · 발 미끄러짐 · 관절 튐 · 관절마다 출발/가장 빠름/멈춤 시각 · 칼끝 방향 · 겹침"""
    F = [(t, *fk(s)) for t, s, _ in fr]; dt = fr[1][0]
    def gap(a, b): return max(ang2(frm(a["joints"][j]), frm(b["joints"][j])) for j in J)
    for t, k in ((0, "준비"), (HIT, "1타찌름"), (END, "준비")): print(f"{t:.2f}초 = {k}: 가장 다른 관절 {gap(pose_at(t)[0], solve(copy.deepcopy(POSES[k]))[0]):.1f}도")
    m = min((gap(s, solve(copy.deepcopy(P0))[0]), t) for t, s, _ in fr); print(f"당김에 가장 가까운 때 {m[1]:.3f}초, 차이 {m[0]:.1f}도")
    z = V(*SIZE["Foot"]) / 2; pt = lambda P, R, n, k: P[n] + R[n] @ (z * V(0, -1, k))
    rear = np.array([pt(P, R, "LeftFoot", -1) for _, P, R in F]); print("뒷발 앞끝 움직임", round(float(np.linalg.norm(rear - rear[0], axis=1).max()), 4))
    for a, b in ((0, .115), (.27, .365), (.53, END)):
        q = np.array([pt(P, R, "RightFoot", 1) for t, P, R in F if a <= t <= b]); print(f"앞발 뒤꿈치 움직임 {a}~{b}초", round(float(np.linalg.norm(q - q[0], axis=1).max()), 4))
    print("팔다리 뻗은 정도 최대", {k: max((r[k], round(t, 3)) for t, _, r in fr) for k in fr[0][2]})
    v = {j: np.array([ang2(frm(a[1]["joints"][j]), frm(b[1]["joints"][j])) for a, b in zip(fr, fr[1:])]) for j in J}; print("관절   찌를 때 출발·가장 빠름·멈춤(초)   한 프레임 최대(도, 시각)   가장 급한 변화")
    for j in J:
        w = v[j]; i0, i1 = round(.10 / dt), round(.32 / dt); q = w[i0:i1]; hi = max(q.max(), .01); on = np.where(q >= min(.25 * hi, q.max()))[0]; k = int(w.argmax()); jerk = np.abs(np.diff(w)); print(f"  {j:14s} {.10 + on[0] * dt:.3f} {.10 + (q.argmax() + .5) * dt:.3f} {.10 + (on[-1] + 1) * dt:.3f}    {w[k]:5.1f} ({fr[k][0]:.3f})   {jerk.max():.1f} ({fr[int(jerk.argmax())][0]:.3f})")
    g = [tipof(P, R) for _, P, R in F]; tp = np.array([b for _, b in g]); print("칼끝: 시각, 자리, 한 프레임 이동, 가는 방향과 칼 방향의 차이(도)")
    for i in range(round(.13 / dt), round(.32 / dt)):
        d = tp[i + 1] - tp[i]; print(f"  {fr[i + 1][0]:.3f} {np.round(tp[i + 1], 2)} {np.linalg.norm(d):.2f} {ang(d, tp[i] - g[i][0]) if np.linalg.norm(d) > .02 else 0:.0f}")
    seen = {}
    for t, s, r in fr:
        x = check("", {}, s, {}).split("문제: ")
        if len(x) > 1:
            for q in x[1].split(", "): k = "".join(c for c in q if not c.isdigit() and c not in "-.%()"); seen.setdefault(k, []).append((round(t, 3), q))
    for k, q in seen.items(): print("겹침", k, f"{q[0][0]}~{q[-1][0]}초 {len(q)}장", "심한 것:", max(q, key=lambda a: abs(float("".join(c for c in a[1].split()[-1] if c in "0123456789.") or 0))))
def slerp(A, B, s):
    D = A.T @ B; a = np.radians(ang2(A, B)); return A if a < 1e-5 else A @ spin(unit(V(D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1])), a * s)
def keys(fr, deg=1.6, stud=.02):
    """키로 남길 프레임 고르기: 키 사이를 곧게 이었을 때 (게임이 하는 방식) 원래 움직임과 deg 도·stud 스터드 넘게 안 벌어질 만큼만 남긴다"""
    M = [{j: frm(s["joints"][j]) for j in J} for _, s, _ in fr]; rt = np.array([s["root"] for _, s, _ in fr]); k = [0]
    def ok(a, b): return all(np.abs(rt[i] - rt[a] - (rt[b] - rt[a]) * (i - a) / (b - a)).max() < stud and max(ang2(M[i][j], slerp(M[a][j], M[b][j], (i - a) / (b - a))) for j in J) < deg for i in range(a + 1, b))
    while k[-1] < len(fr) - 1:
        b = k[-1] + 1
        while b + 1 < len(fr) and ok(k[-1], b + 1): b += 1
        k.append(b)
    return k
def ang2(A, B): return float(np.degrees(np.arccos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1))))


if __name__ == "__main__":
    a = sys.argv[1:]; fr = bake(); d = os.path.join(ROOT, "exports", "anim_ref", "rapier"); os.makedirs(d, exist_ok=True)
    k = keys(fr)
    if "text" in a: print("\n".join(f"{round(fr[i][0] * 60)}:" + ",".join(f"{x * 1000:.0f}" for x in fr[i][1]["root"]) + "," + ",".join(f"{x * 10:.0f}" for j in J for x in fr[i][1]["joints"][j]) for i in k)); sys.exit()      # 프레임 번호:골반 자리(천분의 1),관절 각도(10분의 1도)…
    report(fr); print("키", len(k), "장:", [round(fr[i][0], 3) for i in k]); json.dump({"맞는 순간": HIT, "길이": END, "키로 남길 프레임": k, "프레임": [{"t": round(t, 4), **s} for t, s, _ in fr]}, open(os.path.join(HERE, "motion1.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if "sheet" in a:
        from preview import *
        tr = lambda i: [tipof(*fk(s))[1] for _, s, _ in fr[max(0, i - 5):i + 1]]
        for v, w, h in (("side", 370, 260), ("zoom", 250, 260), ("diag", 300, 250)):
            c = [label(render(s, v, w, h, trail=[tipof(*fk(q))[0] for _, q, _ in fr[:i + 1]] if v == "side" else None), f"{t:.3f}초" + (" ◀맞음" if abs(t - HIT) < .009 else "")) for i, (t, s, _) in enumerate(fr) if i <= 24 or i % 2 == 0]
            cv2.imencode(".png", grid(c, {"side": 5, "zoom": 7, "diag": 6}[v])[:, :, ::-1])[1].tofile(os.path.join(d, f"미리보기_{v}.png"))
