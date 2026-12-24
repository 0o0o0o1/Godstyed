# 서리날개 레이피어 서 있기·들기·걷기·달리기 (되풀이 동작). 확정된 1~3타 파일은 건드리지 않고 공통 함수만 빌려 쓴다.
#   python scripts/rapier/move.py [idle|hold|walk|sprint]         → 검사 숫자 + move_<이름>.json (60프레임 관절 값, 키로 남길 프레임)
#   python scripts/rapier/move.py walk sheet                      → 빨리 보는 그림 (exports/anim_ref/rapier/이동_<이름>_*.png)
#   python scripts/rapier/move.py text walk                       → Studio 에 붙일 줄 (studio_motion.lua 가 읽음)
# 고치는 곳 = 아래 "값". 게임은 걷기·달리기를 발소리에 맞춰 돌린다 (FootstepController.StepSync): 한 주기 = 두 걸음 = 아래 D 스터드.
#   걷기 11 스터드/초 → 한 걸음 5.6 = D 11.2.  달리기 18 → 한 걸음 5.6 + 2.9 × (18-13)/12 = 6.81 = D 13.62.  (SoundConfig.FOOTSTEPS, 속도를 바꾸면 여기도)
import sys
from motion23 import *

TAU = 2 * np.pi
osc = lambda p, a, at=0., n=1: a * np.cos(TAU * n * (p - at))      # p = at 에서 가장 큼
def loop(keys):                               # 되풀이용 curve: 앞뒤로 한 주기씩 더 붙여 이음새에서 멈칫하지 않게
    return curve([(k[0] - 1, *k[1:]) for k in keys if k[0] < 1] + [k for k in keys if k[0] < 1] + [(k[0] + 1, *k[1:]) for k in keys])


# ── 값 ─────────────────────────────────────────────────────────────
STAND = dict(rightFoot=dict(x=.35, z=-.6), leftFoot=dict(x=-.4, z=.6))      # 팔 자세를 풀 때만 쓰는 발 (걷기·달리기에서는 안 나옴)
MEAN = {  # 되풀이 동작의 가운데 자세 (targets.py 와 같은 꼴)
    "걷기": dict(hip=(0, 1.86, 0), pelvis=(10, 4, 0), chest=(27, 5, -1), head=(6, 1, 1), **STAND,
        grip=(1.36, -34, 2), bladeAim=(33, 7), elbow=(.6, -1, .3), left=waist(x=-1.47, y=.40, z=.02, ey=-.1, ez=.6)),
    "달리기": dict(hip=(0, 1.80, 0), pelvis=(3, 9, 0), chest=(-4, 17, 0), head=(1, 6, 0), **STAND,      # 칼을 옆구리에 낮게 겨누고 돌진 (1타 당김과 닮아 바로 찌를 수 있음). 칼을 뒤로 끄는 모양은 걷기·공격과 섞일 때 칼이 땅과 몸을 지나가 버림
        grip=(1.34, -52, -30), bladeAim=(8, -7), elbow=(.55, -.05, 1), left=waist()),
    "들기": dict(hip=(0, 2.1, 0), pelvis=(0, 0, 0), chest=(26, -2, -2), head=(5, 0, 1), rightFoot=dict(x=.45, z=-.2), leftFoot=dict(x=-.45, z=.2),
        grip=(1.36, -28, 2), bladeAim=(36, 8), elbow=(.6, -1, .3), left=waist()),
}
GAIT = {  # 발: D 한 주기에 나아가는 거리, duty 한 발이 땅을 짚는 비율, z0 뒤꿈치가 닿을 때 발 자리, heel/toe 닿을 때·뗄 때 발 기울기, lift 뜬 발 높이, at 왼발이 닿는 때
    "걷기": dict(D=11.2, duty=.285, z0=-1.30, heel=16, toe=-60, lift=.20, fold=-74, x=.46, yaw=5, at=.25, bob=.075, sway=.05, k=(.22, .34)),
    "달리기": dict(D=13.62, duty=.24, z0=-1.30, heel=10, toe=-62, lift=.55, fold=-88, x=.45, yaw=3, at=.25, bob=.10, sway=.04, k=(.20, .28)),
}
LEN = {"서있기": 4.8, "들기": 2.4, "걷기": 2 * 5.6 / 11, "달리기": 13.62 / 18}      # 초
FILE = {"서있기": "idle", "들기": "hold", "걷기": "walk", "달리기": "sprint"}


def step(g, q):
    """발 하나. q = 뒤꿈치가 닿은 뒤 지난 비율(0~1). 짚는 동안은 몸이 나아가는 빠르기 그대로 뒤로 흘러 땅에서 안 미끄러진다"""
    d, D = g["duty"], g["D"]; h, b = g["heel"], g["toe"]
    if q < d: return dict(z=g["z0"] + D * q, up=0., pitch=curve([(0, h), (.2 * d, 0), (.46 * d, 0), (d * .8, b * .5), (d, b), (d * 1.2, b * 1.12)])(q))
    s = (q - d) / (1 - d); a, e = g["z0"] + D * d, g["z0"]; m0, m1 = (D * (1 - d) * k for k in g["k"]); s2, s3 = s * s, s**3
    z = (2 * s3 - 3 * s2 + 1) * a + (s3 - 2 * s2 + s) * m0 + (3 * s2 - 2 * s3) * e + (s3 - s2) * m1
    up = curve([(0, 0), (.38, g["lift"]), (.72, g["lift"] * .42 + .07), (1, 0)])(s)
    return dict(z=z, up=up, pitch=curve([(-.1, b * .8), (0, b), (.28, g["fold"]), (.66, -26), (.9, h + 3), (1, h), (1.08, 0)])(s))


class Move:
    def __init__(s, k):
        s.k, s.L = k, LEN[k]; s.mean = R0 if k == "서있기" else MEAN[k]; s.K = grab2(s.mean); s.sh0 = s.shoulder(*s.mean_trunk()[:3], 1)
    def mean_trunk(s): m = s.mean; return V(m["hip"][0], G + m["hip"][1], m["hip"][2]), V(*m["pelvis"]), V(*m["chest"]), V(*m["head"])
    @staticmethod
    def shoulder(hip, pel, ch, sd): return hip + body(*pel) @ V(0, .40055, 0) + body(*ch) @ V(.9716 * sd, 1.44651, 0)

    def parts(s, p):
        """p(0~1) 에서 몸통·발·손·칼끝. 몸통 = 가운데 자세 + 흔들림, 손 = 어깨를 조금 늦게 덜 따라감, 칼끝은 더 늦게"""
        hip, pel, ch, hd = s.mean_trunk(); aimd, dg, lag = V(*s.mean["bladeAim"]), V(0, 0, 0), .0
        if s.k in GAIT:
            g = GAIT[s.k]; a = g["at"]; run = s.k == "달리기"; mid = a + g["duty"] / 2      # mid = 왼발로 버티는 가운데 (몸이 가장 낮음, 왼발 위로 살짝 옮겨 감)
            hip = hip + V(-osc(p, g["sway"], mid), -osc(p, g["bob"], mid + .01, 2), osc(p, .03, mid + .1, 2))
            pel = pel + V(-osc(p, 13 if run else 10, a + .01), osc(p, 1.5, mid, 2), osc(p, 4 if run else 3, mid + .02))      # 왼발이 앞에 닿을 때 왼 골반이 앞, 뜬 다리 쪽 골반이 내려감
            ch = ch + V(osc(p, 9 if run else 6, a + .05), osc(p, 1.8, mid + .06, 2), -osc(p, 2.5 if run else 1.5, mid + .05)); hd = hd + V(osc(p, 1.5, a + .1), osc(p, 1.2, mid + .12, 2), 0)
            sk = -.49785 * np.sin(np.radians(s.mean["pelvis"][0]))      # 골반이 돌아 있는 만큼 두 발도 앞뒤로 어긋나게
            f = {n: dict((lambda q: dict(q, z=q["z"] + x * sk))(step(g, (p - a - o) % 1)), x=x * g["x"], yaw=y * g["yaw"], knee=y * g["yaw"] * .6) for n, o, x, y in (("Left", 0, -1, 1), ("Right", .5, 1, -1))}
            if run: aimd = aimd + V(osc(p, 1.6, mid + .16, 2), osc(p, 3, a + .15)); dg = V(osc(p, .05, a + .1), -osc(p, .03, mid + .10, 2), -osc(p, .12, a + .06))
            else: aimd = aimd + V(osc(p, 1.8, mid + .16, 2), osc(p, 2.2, a + .16)); dg = V(0, -osc(p, .035, mid + .10, 2), -osc(p, .05, a + .08))
            f_ = .75
        else:       # 숨쉬기: 한 바퀴에 숨 두 번(크기가 조금 다름) + 무게가 앞뒤로 한 번 옮겨 감. 골반 → 가슴 → 팔 → 칼끝 순서로 늦게 따라감
            br = lambda q: osc(q, 1, .18, 2) + osc(q, .22, .43); sh = lambda q: osc(q, 1, .62); air = s.k == "들기"; w = .5 if air else 1.
            hip = hip + V(sh(p) * .022, br(p) * .034 - .008, -sh(p) * .065) * w; pel = pel + V(sh(p - .02) * 1.2, 0, sh(p) * .5) * w
            ch = ch + V(sh(p - .05) * 1.6, -br(p - .03) * 1.9, sh(p - .04) * .7) * w; hd = hd + V(-sh(p - .08) * .8, -br(p - .08) * .7, 0) * w
            aimd = aimd + V(br(p - .10) * 2.2 + osc(p, .7, .3, 3), sh(p - .12) * 1.8 + osc(p, .8, .05, 3)) * w; dg = V(0, br(p - .06) * .04, 0) * w; f_ = .8
            m = s.mean; f = {n: dict(dict(yaw=0, pitch=0, up=0, knee=m[n.lower() + "Foot"].get("yaw", 0)), **m[n.lower() + "Foot"]) for n in ("Right", "Left")}
        return hip, pel, ch, hd, f, s.K["g"] + f_ * (s.shoulder(hip, pel, ch, 1) - s.sh0) + dg, aimd

    def leftarm(s, p, hip, pel, ch):
        """왼팔: 달리기는 팔꿈치를 접은 채 어깨에서 앞뒤로 흔들고 (오른발이 앞일 때 왼팔이 앞), 나머지는 허리에 얹음"""
        S = s.shoulder(hip, pel, ch, -1); C = body(*ch)
        if s.k != "달리기": return (*arm_dir(S, hip + body(*pel) @ s.K["lh"], -1, C @ s.K["eL"], 0), (0, 0, 0))
        a = GAIT[s.k]["at"]; u = .5 + .5 * osc(p, 1, a + .52); v = .5 + .5 * osc(p, 1, a + .58)      # 위팔이 먼저, 아래팔이 조금 늦게
        U = C @ rz(-11 + 5 * u) @ ry(-16 * u) @ rx(-58 + 84 * u); L = U @ rx(82 + 22 * v); return U, L, None, 0, .9, (6, 0, 0)

    def pose_at(s, t):
        p = (t / s.L) % 1; R = {"HumanoidRootPart": np.eye(3)}; reach = {}; hip, pel, ch, hd, f, g, am = s.parts(p)
        for n, k in zip(("LowerTorso", "UpperTorso", "Head"), (pel, ch, hd)): R[n] = body(*k)
        for sd, n in ((1, "Right"), (-1, "Left")): Rf, K = foot(f[n]); R[n + "UpperLeg"], R[n + "LowerLeg"], _, reach[n + "다리"] = leg(hip + R["LowerTorso"] @ V(.49785 * sd, 0, 0), K, ry(f[n]["knee"]) @ V(0, 0, -1), n); R[n + "Foot"] = Rf
        C = R["UpperTorso"]; b = aim(*am); y = s.K["y"]; y = unit(y - np.dot(y, b) * b); R["RightHand"] = np.column_stack([np.cross(y, -b), y, -b])
        R["RightUpperArm"], R["RightLowerArm"], _, el, reach["오른팔"] = arm_dir(s.shoulder(hip, pel, ch, 1), g + GRIP * y, 1, C @ s.K["eR"], s.K["tw"]); reach["팔꿈치 접힘"] = el
        R["LeftUpperArm"], R["LeftLowerArm"], _, _, reach["왼팔"], wr = s.leftarm(p, hip, pel, ch); R["LeftHand"] = R["LeftLowerArm"] @ frm(wr)
        return {"root": [round(float(v), 5) for v in hip + V(0, 1, 0)], "joints": {j: [round(v, 3) for v in euler(R[a].T @ R[c])] for j, (a, c, _, _) in J.items()}}, {k: round(float(v), 3) for k, v in reach.items()}
    def bake(s):
        n = round(s.L * 60); fr = [(s.L * i / n, *s.pose_at(s.L * i / n)) for i in range(n)]; return fr + [(s.L, *fr[0][1:])]      # 끝 = 처음과 똑같이


def play(fr, k, t):                           # 게임처럼 키 사이를 곧게 이은 자세
    i = min(max(int(np.searchsorted([fr[a][0] for a in k], t, "right")) - 1, 0), len(k) - 2); a, b = fr[k[i]], fr[k[i + 1]]; u = (t - a[0]) / (b[0] - a[0])
    return {"root": list(np.array(a[1]["root"]) * (1 - u) + np.array(b[1]["root"]) * u), "joints": {j: euler(slerp(frm(a[1]["joints"][j]), frm(b[1]["joints"][j]), u)) for j in J}}


def report(M, fr):
    k = keys(fr, .2 if M.k in ("서있기", "들기") else 1.6, .003 if M.k in ("서있기", "들기") else .01); L = M.L; z = V(*SIZE["Foot"]) / 2; print(f"── {M.k} ── 길이 {L:.3f}초, 키 {len(k)}장")
    F = [fk(play(fr, k, t)) for t in np.linspace(0, L, 121)]; P01 = np.linspace(0, 1, 121)
    print("  처음 = 끝:", fr[0][1] == fr[-1][1], " 이음새 앞뒤 한 프레임 도는 정도", [max(round(ang2(frm(fr[a][1]["joints"][j]), frm(fr[a + 1][1]["joints"][j])), 1) for j in J) for a in (-3, -2, 0, 1)])
    print("  뻗은 정도 최대", {q: max((r[q], round(t, 3)) for t, _, r in fr) for q in fr[0][2]})
    v = sorted(((max(ang2(frm(a[1]["joints"][j]), frm(b[1]["joints"][j])) for a, b in zip(fr, fr[1:])), j) for j in J), reverse=True)[:5]; print("  한 프레임에 많이 도는 관절", [(round(a), j) for a, j in v])
    for n, o in (("LeftFoot", 0), ("RightFoot", .5)):
        low = [min((P[n] + R[n] @ (z * V(i, -1, e)))[1] - G for i in (-1, 1) for e in (-1, 1)) for P, R in F]
        if M.k in GAIT:
            g = GAIT[M.k]; q = [(p - g["at"] - o) % 1 for p in P01]; w = [];
            for e, a, b in ((1, 0, .46), (-1, .2, 1)): w.append(max((np.ptp([(F[i][0][n] + F[i][1][n] @ (z * V(0, -1, e)))[c] - (g["D"] * q[i] if c == 2 else 0) for i in range(120) if a * g["duty"] <= q[i] <= b * g["duty"]]) for c in (0, 2))))
            print(f"  {n}: 짚는 동안 미끄러짐 뒤꿈치 {w[0]:.3f} · 발끝 {w[1]:.3f} 스터드, 바닥 아래로 {min(low):.3f}, 뜬 동안 가장 높이 {max(low):.2f}")
        else: q = np.array([P[n] + R[n] @ (z * V(0, -1, e)) for P, R in F for e in (-1,)]); print(f"  {n}: 발끝 움직임 {np.ptp(q, axis=0).max():.4f}, 바닥 아래로 {min(low):.3f}")
    g = [tipof(P, R) for P, R in F]; tp = np.array([b for _, b in g]); print(f"  칼끝 땅에서 {tp[:, 1].min() - G:.2f}~{tp[:, 1].max() - G:.2f}, 가장 빠를 때 {np.linalg.norm(np.diff(tp, axis=0), axis=1).max() / (L / 120):.1f} 스터드/초, 움직인 폭 {np.round(np.ptp(tp, axis=0), 2)}")
    seen = {}
    for p, (P, R), t in zip(P01, F, np.linspace(0, L, 121)):
        x = check("", {}, play(fr, k, t), {}).split("문제: ")
        for q in x[1].split(", ") if len(x) > 1 else (): c = "".join(c for c in q if not c.isdigit() and c not in "-.%()"); seen.setdefault(c, []).append((round(float(p), 2), q))
    num = lambda a: abs(float("".join(c for c in a[1].split()[-1] if c in "0123456789.") or 0))
    for c, q in seen.items(): print("  겹침", c, f"{len(q)}/121장, 심한 것", max(q, key=num))
    return k


if __name__ == "__main__":
    a = sys.argv[1:]; pick = [k for k, f in FILE.items() if f in a] or list(FILE); d = os.path.join(ROOT, "exports", "anim_ref", "rapier")
    for n in pick:
        M = Move(n); fr = M.bake()
        if "text" in a: k = keys(fr, 1.6, .01); print("\n".join(f"{i}:" + ",".join(f"{x * 1000:.0f}" for x in fr[i][1]["root"]) + "," + ",".join(f"{x * 10:.0f}" for j in J for x in fr[i][1]["joints"][j]) for i in k)); continue
        k = report(M, fr); json.dump({"길이": M.L, "되풀이": True, "왼발 닿는 때": GAIT[n]["at"] if n in GAIT else None, "키로 남길 프레임": k, "프레임": [{"t": round(t, 5), **s} for t, s, _ in fr]}, open(os.path.join(HERE, f"move_{FILE[n]}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        if "sheet" in a:
            import preview as pv; from preview import *
            pv.CAM["wide"] = (V(-60, -.4, .6 if n == "달리기" else -1.2), V(0, -.4, .6 if n == "달리기" else -1.2), 0, 7.4)
            N = 12; T = [M.L * i / N for i in range(N)]
            for v, w, h, c in (("wide", 400, 260, 4), ("zoom", 250, 260, 6), ("diag", 300, 250, 6), ("back", 300, 250, 6)):
                cv2.imencode(".png", grid([label(render(M.pose_at(t)[0], v, w, h), f"{t / M.L:.2f}") for t in T], c)[:, :, ::-1])[1].tofile(os.path.join(d, f"이동_{FILE[n]}_{v}.png"))
