# 서리날개 레이피어 2번 스킬 동작: 빠르게 3번 찌르고 → 왼손으로 겨누며 크게 당겨 → 깊게 한 번 더 찌르기. 처음부터 끝까지 한 동작 (2026-12-24).
#   python scripts/rapier/flurry.py [sheet]   → 검사 숫자 + flurry.json (make_anims.py 가 읽음), sheet = 빨리 보는 그림 (exports/anim_ref/rapier/flurry/)
# 고치는 곳 = 아래 HITS(닿는 때), Q(멈춘 자세), 채널마다 시간표. 찌르기 사이에 준비 자세로 돌아오지 않는다.
import sys
from motion23 import *
from chain import goals, KEYS, herm

F = lambda n: n / 60
HITS = (F(8), F(14), F(20), F(35)); END = F(80)                    # 빠른 세 번 / 마지막 / 준비 자세까지
H1, H2, H3, H4 = HITS
FR, RL = dict(x=.35, z=-1.6, yaw=0), dict(REAR1, pitch=-24)
Q = {   # 멈춘 자세 (뜻은 targets.py)
    "당김": dict(hip=(.05, 1.66, .02), pelvis=(28, -1, -3), chest=(18, -2, 5), head=(4, 2, -1), rightFoot=dict(x=.35, z=-1.3, yaw=4), leftFoot=REAR1,
        grip=(1.12, -38, -12), bladeAim=(9, 2), elbow=(.5, -.1, 1), left=waist(x=-1.45, y=.5, z=.05, ey=-.2, ez=.6)),
    "찌1": dict(hip=(.03, 1.62, -.52), pelvis=(44, 2, 2), chest=(62, 2, -5), head=(10, 2, 3), rightFoot=FR, leftFoot=RL,
        grip=(1.36, 6, -27), bladeAim=(7, 7), back=(1, .2, 0), elbow=(.6, -1, 0), left=waist()),
    "사1": dict(hip=(.03, 1.63, -.34), pelvis=(38, 1, 0), chest=(26, 0, 2), head=(7, 2, 1), rightFoot=FR, leftFoot=RL,
        grip=(1.02, -34, -22), bladeAim=(4, 9), back=(1, .1, 0), elbow=(.6, -.5, .6), left=waist(y=.3, z=0)),
    "찌2": dict(hip=(-.02, 1.56, -.62), pelvis=(44, 6, 2), chest=(58, 12, 2), head=(10, 4, 3), rightFoot=FR, leftFoot=RL,
        grip=(1.38, -20, -20), bladeAim=(6, 9), back=(1, .1, 0), elbow=(.6, -1, 0), left=waist(y=.42, z=-.1)),
    "사2": dict(hip=(.02, 1.62, -.42), pelvis=(38, 0, 0), chest=(26, -5, 3), head=(7, 0, 1), rightFoot=FR, leftFoot=RL,
        grip=(1.02, 8, -28), bladeAim=(10, 6), back=(1, .2, 0), elbow=(.7, -.5, .6), left=waist(y=.3, z=0)),
    "찌3": dict(hip=(.03, 1.60, -.70), pelvis=(47, 0, 2), chest=(68, -3, -8), head=(12, -1, 5), rightFoot=FR, leftFoot=dict(REAR1, pitch=-27),
        grip=(1.40, 33, -12), bladeAim=(4, 3), back=(1, .35, 0), elbow=(.6, -1, 0), left=waist()),
    "큰당김": dict(hip=(.06, 1.60, .60), pelvis=(-16, 3, 3), chest=(-40, 4, 5), head=(0, 2, 0), rightFoot=REAR3, leftFoot=dict(x=-.45, z=-.5, yaw=4, pitch=-10, up=.3),
        grip=(1.12, 9, -84), bladeAim=(2, 6), back=(1, .1, 0), elbow=(1, .15, .8), left=dict(arm=(1.45, 4, 2), elbow=(-.4, -1, 0), wrist=(0, 0, 0))),
    "큰찌름": dict(POSES["3타찌름"], hip=(.02, 1.13, -.98), chest=(40, 29, -4), grip=(1.55, 12, -15), bladeAim=(4, 2), left=dict(arm=(1.5, -8, 160), elbow=(-.8, -.6, 0), wrist=(-20, 0, 0))),
}
K = {k: goals(p) for k, p in Q.items()}
for n_, w_ in {"당김": -60, "찌1": -45, "사1": -70, "찌2": -50, "사2": -75, "찌3": -65, "큰당김": -105, "큰찌름": -100}.items(): K[n_]["tw"] = np.atleast_1d(float(w_))      # 아래팔 비틀림: 자세마다 따로 풀면 -120 ↔ 120 으로 뒤집혀 튀므로 이어지게 정해 줌
K["준비"] = GR0 = goals(R0)


def surge4(P, S, t0, tp, t1, p=1.3):
    """큰당김 P → 큰찌름 S. H4 에 정확히 S 를 지나고 t1 까지 더 밀려 들어가 멈춤 (motion.surge 와 같은 곡선, 맞는 때만 H4)"""
    x = np.linspace(t0, t1, 600); q = np.clip((x - t0) / (tp - t0), 0, 1)**p; v = np.where(x < tp, (3 - 2 * q) * q * q, np.clip(1 - (x - tp) / (t1 - tp), 0, 1)**3 * (1 + 3 * (x - tp) / (t1 - tp)))
    I = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); I /= np.interp(H4, x, I); return (lambda t: P + (S - P) * np.interp(t, x, I)), P + (S - P) * I[-1]


# ── 시간표 ── lead = 그 부위가 맞는 순간보다 얼마나 먼저 끝에 닿나 (골반 → 가슴 → 손 순서)
LEAD = {"hip": .016, "pelvis": .014, "chest": .004, "head": .02, "o": 0, "arm": 0, "aim": .004, "left": .008}
PULL4 = {"hip": .425, "pelvis": .43, "chest": .447, "head": .43, "o": .455, "arm": .455, "aim": .45, "left": .44}       # 크게 당김이 끝나는 때
GO4 = {"hip": (.44, .535, .655), "pelvis": (.445, .545, .65), "chest": (.462, .555, .655), "head": (.44, .52, .62)}      # 마지막: 밀기 시작, 가장 빠름, 멈춤
HOLD4 = {"hip": .765, "pelvis": .77, "chest": .78, "head": .77, "o": .775, "arm": .78, "aim": .78, "left": .77}           # 찌른 채 버티다 떠나는 때
BACK = {"hip": 1.20, "pelvis": 1.20, "chest": 1.22, "head": 1.18, "o": 1.23, "arm": 1.24, "aim": 1.25, "left": 1.16}
PASS = {"hip": V(.07, 1.78, .32), "pelvis": V(10, 3, 0), "chest": V(34, 4, -3), "head": V(7, 1, 2)}                       # 돌아올 때 지나는 몸 (3타와 같음)
grp = lambda c: next((g for g, q in KEYS.items() if c in q), c)


def channel(c):
    g = grp(c); L = LEAD[g]; k = lambda n: np.atleast_1d(K[n][c]); a = [(0, k("준비")), (.070 - L / 2, k("당김"), 1)]
    for h, n, m in ((H1, "찌1", "사1"), (H2, "찌2", "사2"), (H3, "찌3", None)):
        a.append((h - L, k(n), 1.0));  a += [(h - L + .052, k(m), 1)] if m else []
    p4, s4 = k("큰당김"), k("큰찌름"); a += [(H3 + .012, k("찌3")), (PULL4[g], p4, .9)] if g != "left" else [(PULL4[g], p4, .85)]; pre = curve(a)
    if g in GO4: t0, tp, t1 = GO4[g]; mid, e = surge4(p4, s4, t0, tp, t1)
    else: t0, t1, e = PULL4[g] + .015, H4, s4; w = curve([(t0, 0), (H4, 1, {"o": 1.7, "arm": 1.3, "aim": 1.1, "left": 1.2}[g])]); mid = lambda t: p4 + (s4 - p4) * w(t)
    post = [(t1, e), (HOLD4[g], s4)] + ([((HOLD4[g] + BACK[g]) / 2, PASS[c])] if c in PASS else []) + [(BACK[g], k("준비")), (END, k("준비"))]; back = curve(post)
    if t1 > HOLD4[g]: raise ValueError(c)
    return lambda t: np.atleast_1d(pre(t) if t <= t0 else back(t) if t >= t1 else mid(t))
CHS = {c: channel(c) for c in GR0}
D = H4 - T1                                                          # 마지막 발놀림은 3타(확정)를 이만큼 늦춘 것
f3 = STRIKES[3]().f; late = lambda f, a, b: (lambda t: f(max(0, t - D - (max(0, t - .75) * 0))) if t >= a else b(t))
RF0 = feet(x=[(0, .35), (F(80), .35)], z=[(0, -1.3), (.02, -1.3), (H1 - .012, -1.6, 1.1), (F(80), -1.6)], yaw=[(0, 4), (.02, 4), (H1, 0), (F(80), 0)], knee=[(0, 4), (.02, 4), (H1, 0), (F(80), 0)],
           pitch=[(0, 0), (.05, 10), (.105, 12), (H1 + .006, 0), (F(80), 0)], up=[(0, 0), (.015, 0), (.07, .16), (H1 - .012, 0), (F(80), 0)])
LF0 = feet(x=[(0, -.42), (F(80), -.42)], z=[(0, 1.05), (F(80), 1.05)], yaw=[(0, 52), (F(80), 52)], knee=[(0, 42), (F(80), 42)], up=[(0, 0), (F(80), 0)],
           pitch=[(0, -14), (.05, -12), (H1, -24), (H1 + .05, -20), (H2, -25), (H2 + .05, -21), (H3, -27), (H3 + .06, -26), (F(80), -26)])
SW = D + .005                                                          # 발 바꿔 딛기 시작 (= 3번째 찌르기 바로 뒤)
def join(a, b, c):                                                    # 빠른 찌르기 발 → 3타 발. 이어지는 자리의 차이를 .1초에 걸쳐 없앰
    d = a(SW) - b(SW - D); return lambda t: a(t) if t <= SW else b(t - D) + d * (1 - np.clip((t - SW) / .11, 0, 1))**2 * (1 + 2 * np.clip((t - SW) / .11, 0, 1))
FEET = {"Right": {c: join(RF0[c], f3["Right"][c], c) for c in CH}, "Left": {c: join(LF0[c], f3["Left"][c], c) for c in CH}}


# 왼팔: 허리에 얹음 → (3번째 찌르며) 앞으로 뻗어 겨눔 → (마지막) 바깥으로 크게 돌려 뒤로 → 허리.  손 자리를 어깨에서 본 방향·거리로 돌려서, 몸을 가로지르거나 어깨가 뒤집히지 않게 함
LA, LB = Q["큰당김"]["left"], Q["큰찌름"]["left"]
L1_, L2_, L3_ = curve([(H3 - .035, 0), (.445, 1, 1)]), curve([(.45, 0), (H4 + .012, 1, 1.15)]), curve([(.77, 0), (1.14, 1, 1)])
def turn(a, b, x):                                                    # 방향은 고르게 돌리고 거리는 곧게
    la, lb = np.linalg.norm(a), np.linalg.norm(b); u, v = a / la, b / lb; w = np.arccos(np.clip(u @ v, -1, 1)); return (np.sin((1 - x) * w) * u + np.sin(x * w) * v) / max(np.sin(w), 1e-6) * (la * (1 - x) + lb * x)
def left_arm(t, C, rest, elrest):                                     # rest = 어깨에서 허리에 얹은 손까지, elrest = 그때 팔꿈치 쪽 (세상 기준)
    a, b = LA["arm"][0] * aim(*LA["arm"][1:]), lambda x: (LA["arm"][0] * (1 - x) + LB["arm"][0] * x) * aim((1 - x) * LA["arm"][1] + x * LB["arm"][1] - 10 * np.sin(np.pi * x), (1 - x) * LA["arm"][2] + x * LB["arm"][2])
    ea, eb = unit(V(*LA["elbow"])), unit(V(*LB["elbow"])); x1, x2, x3 = L1_(t), L2_(t), L3_(t)
    if x2 <= 0: return turn(rest, a, x1), unit(turn(elrest, ea, x1))
    if x3 <= 0: return b(x2), unit(ea * (1 - x2) + eb * x2)
    return turn(b(1), rest, x3), unit(turn(eb, elrest, x3))


def pose_at(t):
    v = {c: f(t) for c, f in CHS.items()}; R = {"HumanoidRootPart": np.eye(3)}; reach = {}; hip = V(v["hip"][0], G + v["hip"][1], v["hip"][2])
    for n, k in zip(("LowerTorso", "UpperTorso", "Head"), ("pelvis", "chest", "head")): R[n] = body(*v[k])
    for sd, n in ((1, "Right"), (-1, "Left")):
        f = {c: float(np.atleast_1d(q(t))[0]) for c, q in FEET[n].items()}; Rf, Kn = foot(f); R[n + "UpperLeg"], R[n + "LowerLeg"], _, reach[n + "다리"] = leg(hip + R["LowerTorso"] @ V(.49785 * sd, 0, 0), Kn, ry(f["knee"]) @ V(0, 0, -1), n); R[n + "Foot"] = Rf
    w = hip + R["LowerTorso"] @ V(0, .40055, 0); C = R["UpperTorso"]; sh = lambda sd: w + C @ V(.9716 * sd, 1.44651, 0)
    b = aim(*v["aim"]); y = unit(v["y"] - np.dot(v["y"], b) * b); R["RightHand"] = np.column_stack([np.cross(y, -b), y, -b])
    R["RightUpperArm"], R["RightLowerArm"], _, el, reach["오른팔"] = arm_dir(sh(1), sh(1) + v["o"] + GRIP * y, 1, C @ v["eR"], float(v["tw"][0])); reach["팔꿈치 접힘"] = el
    rest = hip + R["LowerTorso"] @ K["준비"]["lh"] - sh(-1) if t > H3 else hip + R["LowerTorso"] @ v["lh"] - sh(-1); off, eL = left_arm(t, C, rest, C @ K["준비"]["eL"]); LW = sh(-1) + off
    R["LeftUpperArm"], R["LeftLowerArm"], _, _, reach["왼팔"] = arm_dir(sh(-1), LW, -1, eL, 0); R["LeftHand"] = R["LeftLowerArm"] @ frm(v["lw"])
    return {"root": [round(float(x), 5) for x in hip + V(0, 1, 0)], "joints": {j: [round(x, 3) for x in euler(R[a].T @ R[c])] for j, (a, c, _, _) in J.items()}}, {k: round(float(x), 3) for k, x in reach.items()}
def bake(fps=60): return [(i / fps, *pose_at(i / fps)) for i in range(round(END * fps) + 1)]


if __name__ == "__main__":
    fr = bake(); k = sorted(set(keys(fr)) | {round(h * 60) for h in HITS}); FK = [fk(s) for _, s, _ in fr]; z = V(*SIZE["Foot"]) / 2
    print("비틀림(tw)", {n: round(float(np.atleast_1d(q["tw"])[0])) for n, q in K.items()}); print("키", len(k), "장. 뻗은 정도 최대", {q: max((r[q], round(t, 3)) for t, _, r in fr) for q in fr[0][2]})
    v = {j: np.array([ang2(frm(a[1]["joints"][j]), frm(b[1]["joints"][j])) for a, b in zip(fr, fr[1:])]) for j in J}; print("한 프레임에 많이 도는 관절", sorted(((round(float(w.max())), j, round(fr[int(w.argmax())][0], 3)) for j, w in v.items()), reverse=True)[:8])
    g = [tipof(P, R) for P, R in FK]; tp = np.array([b for _, b in g]); d = np.diff(tp, axis=0); sp = np.linalg.norm(d, axis=1) * 60
    print("칼끝 앞뒤(z)", [f"{i}:{-tp[i][2]:.1f}" for i in range(0, 44)]); print("칼끝 빠르기", [round(float(x)) for x in sp[:44]])
    for f, e, a, b in (("RightFoot", 1, H1 + .01, SW), ("LeftFoot", -1, 0, SW + .04), ("RightFoot", -1, D + .125, D + .695), ("LeftFoot", 1, H4 + .005, D + .435), ("LeftFoot", -1, D + .73, END), ("RightFoot", 1, D + .945, END)):
        q = np.array([P[f] + R[f] @ (z * V(0, -1, e)) for (t, _, _), (P, R) in zip(fr, FK) if a <= t <= b]); print(f"  붙은 발 {f} {a:.2f}~{b:.2f}: 미끄러짐 {np.linalg.norm((q - q[0])[:, [0, 2]], axis=1).max():.3f} 위아래 {np.ptp(q[:, 1]):.3f}")
    seen = {}
    for t, s, r in fr:
        x = check("", {}, s, {}).split("문제: ")
        for q in x[1].split(", ") if len(x) > 1 else (): c = "".join(c for c in q if not c.isdigit() and c not in "-.%()"); seen.setdefault(c, []).append((round(t, 3), q))
    num = lambda a: abs(float("".join(c for c in a[1].split()[-1] if c in "0123456789.") or 0))
    for c, q in seen.items(): print("  겹침", c, f"{q[0][0]}~{q[-1][0]}초 {len(q)}장, 심한 것", max(q, key=num))
    json.dump({"맞는 순간": H4, "닿는 때": HITS, "길이": END, "키로 남길 프레임": k, "프레임": [{"t": round(t, 4), **s} for t, s, _ in fr]}, open(os.path.join(HERE, "flurry.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if "sheet" in sys.argv:
        from preview import *
        o = os.path.join(ROOT, "exports", "anim_ref", "rapier", "flurry"); os.makedirs(o, exist_ok=True); hf = [round(h * 60) for h in HITS]
        for v_, w, h, c, pick in (("side", 330, 230, 6, list(range(0, 40, 2)) + [35, 42, 50, 58]), ("zoom", 330, 230, 6, [0, 4, 8, 11, 14, 17, 20, 23, 26, 28, 30, 32, 34, 35, 38, 46, 56, 66]), ("diag", 330, 250, 6, [0, 4, 8, 11, 14, 17, 20, 23, 26, 28, 30, 32, 34, 35, 38, 46, 56, 66])):
            L = [label(render(fr[i][1], v_, w, h, trail=tp[max(0, i - 6):i + 1] if v_ == "side" else None), f"{i / 60:.2f}" + (f" {hf.index(i) + 1}번째" if i in hf else "")) for i in sorted(set(pick))]; cv2.imencode(".png", grid(L, c)[:, :, ::-1])[1].tofile(os.path.join(o, v_ + ".png"))
