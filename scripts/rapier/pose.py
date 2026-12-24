# 서리날개 레이피어 자세 풀이: 목표(발·골반·가슴·손·칼끝) → R15 관절 각도.   python scripts/rapier/pose.py [자세 이름…]
#   나오는 것: scripts/rapier/poses.json (다음 단계가 읽을 값), 화면에 검사 숫자, exports/anim_ref/rapier/poses.txt (Studio 에 붙일 한 줄)
# 좌표 = HumanoidRootPart 기준, 1 = 스터드. 앞 = -Z, 오른쪽 = +X, 바닥 y = G. 돌림(yaw) + = 왼쪽으로 돎(오른 어깨가 앞).
# 각도 = CFrame.Angles(x, y, z) 도 단위 → scripts/anim_kit.py 의 포즈와 같은 꼴.
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.linalg.norm(v)

# ── 마을 place 의 AnimRig 에서 잰 값 (2026-12-24) ──
J = {  # 관절: (부모, 자식, 부모 쪽 자리, 자식 쪽 자리)
    "Root": ("HumanoidRootPart", "LowerTorso", (0, -1, 0), (0, -.20025, 0)),
    "Waist": ("LowerTorso", "UpperTorso", (0, .2003, 0), (0, -.849, 0)),
    "Neck": ("UpperTorso", "Head", (0, .84903, 0), (0, -.5758, 0)),
    "RightShoulder": ("UpperTorso", "RightUpperArm", (.9716, .59751, 0), (-.50053, .41892, 0)),
    "RightElbow": ("RightUpperArm", "RightLowerArm", (0, -.35501, 0), (0, .27471, 0)),
    "RightWrist": ("RightLowerArm", "RightHand", (0, -.53217, 0), (0, .13157, 0)),
    "LeftShoulder": ("UpperTorso", "LeftUpperArm", (-.9716, .59751, 0), (.50053, .41892, 0)),
    "LeftElbow": ("LeftUpperArm", "LeftLowerArm", (0, -.35489, 0), (0, .27482, 0)),
    "LeftWrist": ("LeftLowerArm", "LeftHand", (0, -.53217, 0), (0, .13157, 0)),
    "RightHip": ("LowerTorso", "RightUpperLeg", (.49785, -.20025, 0), (0, .47139, 0)),
    "RightKnee": ("RightUpperLeg", "RightLowerLeg", (0, -.44917, 0), (0, .41336, 0)),
    "RightAnkle": ("RightLowerLeg", "RightFoot", (0, -.59649, 0), (0, .10602, 0)),
    "LeftHip": ("LowerTorso", "LeftUpperLeg", (-.49785, -.20025, 0), (0, .47139, 0)),
    "LeftKnee": ("LeftUpperLeg", "LeftLowerLeg", (0, -.44935, 0), (0, .41319, 0)),
    "LeftAnkle": ("LeftLowerLeg", "LeftFoot", (0, -.59649, 0), (0, .10602, 0)),
}
SIZE = {"UpperTorso": (1.943, 1.698, 1.004), "LowerTorso": (1.991, .401, 1.004), "Head": (1.159, 1.182, 1.161),
        "UpperArm": (1.001, 1.242, 1.002), "LowerArm": (1.001, 1.118, 1.002), "Hand": (.984, .316, 1.028),
        "UpperLeg": (.993, 1.363, .973), "LowerLeg": (.993, 1.301, .973), "Foot": (1.009, .312, 1.001)}
G = -3.1924                                   # 발바닥이 닿는 높이
GRIP = .28935                                 # 손목 → 쥐는 점 (손의 -Y)
TIP, POMMEL = 6.34, .86                       # 쥐는 점 → 칼끝 / 손잡이 끝
A1, A2, AX = .77393, .80688, .50053           # 위팔·아래팔 길이, 어깨 관절이 팔 가운데에서 비켜난 만큼
L1, L2 = .92056, 1.00985                      # 허벅지·정강이
FOOT_H, FOOT_A, FOOT_L = .156, .10602, .5     # 발 두께 절반, 발 가운데 → 발목, 발 길이 절반


def rx(d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def euler(R):                                 # 같은 회전을 나타내는 두 값 가운데 작은 쪽
    if abs(R[0, 2]) > .99999: return [float(np.degrees(np.arctan2(R[2, 1], R[1, 1]))), 90. * np.sign(R[0, 2]), 0.]      # y 가 ±90 이면 x·z 가 겹치므로 x 로 몰아 준다
    e = [float(np.degrees(a)) for a in (np.arctan2(-R[1, 2], R[2, 2]), np.arcsin(np.clip(R[0, 2], -1, 1)), np.arctan2(-R[0, 1], R[0, 0]))]
    w = lambda a: (a + 180) % 360 - 180; f = [w(e[0] + 180), w(180 - e[1]), w(e[2] + 180)]
    return min(e, f, key=lambda q: sum(abs(x) for x in q))
def frm(e): return rx(e[0]) @ ry(e[1]) @ rz(e[2])
def spin(ax, a): K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def body(yaw, lean=0, side=0): return rx(-lean) @ rz(-side) @ ry(yaw)      # lean + = 과녁 쪽(앞)으로, side + = 오른쪽으로 기움
def aim(pitch, yaw=0): p, y = np.radians(pitch), np.radians(yaw); return V(-np.sin(y) * np.cos(p), np.sin(p), -np.cos(y) * np.cos(p))
def ang(a, b): return float(np.degrees(np.arccos(np.clip(np.dot(unit(a), unit(b)), -1, 1))))
def twist_y(R): return 2 * np.degrees(np.arctan2(R[0, 2] - R[2, 0], 1 + np.trace(R)))   # 세로축으로 비튼 만큼


def leg(H, K, pole, name):
    d = K - H; D = np.linalg.norm(d); over = D / (L1 + L2)
    D = min(D, (L1 + L2) * .9995); u = unit(d); a = np.arccos((L1**2 + D**2 - L2**2) / (2 * L1 * D))
    p = unit(pole - np.dot(pole, u) * u); E = H + L1 * (np.cos(a) * u + np.sin(a) * p)
    K2 = H + D * u; y1, y2 = unit(H - E), unit(E - K2); x = unit(np.cross(p, u * -1));
    f = lambda y: np.column_stack([x, y, np.cross(x, y)])
    return f(y1), f(y2), E, over


def arm(S, W, C, s, pole, Rh=None, tw=(0,), wt=(1, 1, 1)):
    """S 어깨 관절, W 손목, C 가슴 회전, s 오른팔 +1/왼팔 -1. 팔꿈치 방향(pole)·손목 비틀림·어깨 비틀림을 보고 고른다"""
    d = W - S; D = np.linalg.norm(d); c = (D**2 - AX**2 - A1**2 - A2**2) / (2 * A1 * A2); over = D / np.sqrt(AX**2 + (A1 + A2)**2)
    t = np.degrees(np.arccos(np.clip(c, -1, 1))); v = V(AX * s, -A1, 0) + rx(t) @ V(0, -A2, 0)
    a, b = unit(v), unit(d); ax = np.cross(a, b); n = np.linalg.norm(ax)
    U0 = spin(ax / n, np.arctan2(n, np.dot(a, b))) if n > 1e-6 else np.eye(3); best = None
    RT, T0 = rx(t), list(tw)
    def scan(psis, taus):
        nonlocal best
        for psi in psis:
            U = spin(b, np.radians(psi)) @ U0; E = S + U @ V(AX * s, -A1, 0); el = E - S; el = el - np.dot(el, b) * b
            base = wt[0] * (1 - np.dot(unit(el), unit(pole))) + wt[1] * (1 - np.dot(U[:, 0], C[:, 0]))
            if best is not None and base > best[0]: continue
            for tau in taus:
                Lw = U @ RT @ ry(tau); cost = base + .15 * (tau / 90)**2
                if Rh is not None: cost += wt[2] * (twist_y(Lw.T @ Rh) / 90)**2
                if best is None or cost < best[0]: best = (cost, U, Lw, E, t, tau, psi)
    scan(range(0, 360, 10), T0); scan(range(best[6] - 9, best[6] + 10), [x for x in T0 if abs(x - best[5]) <= 20])      # 성기게 찾고 그 둘레만 촘촘히
    return best[1], best[2], best[3], best[4], best[5], over


def arm_dir(S, W, s, el, tw):
    """팔꿈치가 향할 쪽(el, 세상 기준)과 아래팔 비틀림(tw)을 정해 주고 바로 푼다. arm() 처럼 고르지 않으므로 이어지는 프레임에서 튀지 않음 (움직임용)"""
    d = W - S; D = np.linalg.norm(d); c = (D**2 - AX**2 - A1**2 - A2**2) / (2 * A1 * A2); t = np.degrees(np.arccos(np.clip(c, -1, 1)))
    a, b = unit(V(AX * s, -A1, 0) + rx(t) @ V(0, -A2, 0)), unit(d); side = lambda v, ax: unit(v - np.dot(v, ax) * ax)
    p, q = side(V(AX * s, -A1, 0), a), side(el, b); U = np.column_stack([b, q, np.cross(b, q)]) @ np.column_stack([a, p, np.cross(a, p)]).T
    return U, U @ rx(t) @ ry(tw), S + U @ V(AX * s, -A1, 0), t, D / np.sqrt(AX**2 + (A1 + A2)**2)


def foot(f):
    """발 하나: x, z = 바닥에 평평히 놓았을 때 발 가운데, yaw, pitch(- 뒤꿈치 듦 / + 발끝 듦), up(공중)"""
    yaw, p, up = f.get("yaw", 0), f.get("pitch", 0), f.get("up", 0); e = V(0, -FOOT_H, -FOOT_L if p < 0 else FOOT_L)
    P = V(f["x"], G + up, f["z"]) + ry(yaw) @ V(0, 0, e[2]); R = ry(yaw) @ rx(p); c = P - R @ e
    return R, c + R @ V(0, FOOT_A, 0)


def solve(p):
    R, W = {"HumanoidRootPart": np.eye(3)}, {}; note = {}
    hip = V(p["hip"][0], G + p["hip"][1], p["hip"][2])          # 두 다리 관절의 가운데
    R["LowerTorso"], R["UpperTorso"], R["Head"] = body(*p["pelvis"]), body(*p["chest"]), body(*p["head"])
    for s, n in ((1, "Right"), (-1, "Left")):
        f = p[n.lower() + "Foot"]; Rf, K = foot(f); H = hip + R["LowerTorso"] @ V(.49785 * s, 0, 0)
        R[n + "UpperLeg"], R[n + "LowerLeg"], kn, o = leg(H, K, unit(ry(f.get("knee", f.get("yaw", 0))) @ V(0, f.get("kneeUp", 0), -1)), n); R[n + "Foot"] = Rf
        note[n + "다리"] = round(o, 3)
    waist = hip + R["LowerTorso"] @ V(0, .40055, 0); sh = lambda s: waist + R["UpperTorso"] @ V(.9716 * s, 1.44651, 0)
    # 오른손: 쥐는 점·칼 방향이 먼저, 손목은 팔과 칼 사이가 가장 덜 꺾이는 쪽
    S = sh(1); b = p["blade"] = aim(*p["bladeAim"]); g = p["grip"]
    Gp = S + g[0] * aim(g[1], g[2]) if len(g) == 3 and p.get("gripFrom", "shoulder") == "shoulder" else V(*g)
    up = p.get("back")                                          # 손등 쪽(손목이 있는 쪽) 방향. 없으면 팔에서 자동
    y = unit(V(*up) - np.dot(V(*up), b) * b) if up else unit(V(0, 1, 0) - b[1] * b)
    for _ in range(1 if up else 12):
        Wr = Gp + GRIP * y; Rh = np.column_stack([np.cross(y, -b), y, -b])
        U, Lw, E, t, tau, o = arm(S, Wr, R["UpperTorso"], 1, V(*p["elbow"]), Rh, range(-120, 121, 10), p.get("wt", (1, 1, 1)))
        if up: break
        q = Lw[:, 1] - np.dot(Lw[:, 1], b) * b
        if np.linalg.norm(q) < .05: break
        y = unit(unit(y) * .5 + unit(q) * .5)
    R["RightUpperArm"], R["RightLowerArm"], R["RightHand"] = U, Lw, Rh
    note.update({"오른팔": round(o, 3), "팔꿈치": round(t), "아래팔비틀림": tau, "손목꺾임": round(ang(-Lw[:, 1], -Rh[:, 1])), "손목비틀림": round(twist_y(Lw.T @ Rh)), "팔-칼": round(ang(-Lw[:, 1], b))})
    # 왼손: 골반 기준 손목 자리(hipHand) 또는 어깨 기준(거리, 위아래, 좌우)
    l = p["left"]; S = sh(-1)
    Wl = hip + R["LowerTorso"] @ (V(0, .20025, 0) + V(*l["hipHand"])) if "hipHand" in l else S + l["arm"][0] * aim(*l["arm"][1:])
    U, Lw, E, t, _, o = arm(S, Wl, R["UpperTorso"], -1, V(*l["elbow"]), wt=l.get("wt", (1, .3, 0)))
    R["LeftUpperArm"], R["LeftLowerArm"], R["LeftHand"] = U, Lw, Lw @ frm(l.get("wrist", (0, 0, 0))); note["왼팔"] = round(o, 3); note["왼팔꿈치"] = round(t)
    # 관절 값
    out = {}
    for j, (a, c, _, _) in J.items(): out[j] = euler(R[a].T @ R[c])
    t0 = hip - V(0, -1, 0)
    return {"root": [round(float(x), 4) for x in t0], "joints": {k: [round(x, 2) for x in v] for k, v in out.items()}}, note, Gp


def fk(sol):
    P, R = {"HumanoidRootPart": V(0, 0, 0)}, {"HumanoidRootPart": np.eye(3)}
    for j, (a, c, a0, a1) in J.items():
        t = V(*sol["root"]) if j == "Root" else V(0, 0, 0); R[c] = R[a] @ frm(sol["joints"][j]); P[c] = P[a] + R[a] @ (V(*a0) + t) - R[c] @ V(*a1)
    return P, R


def check(name, p, sol, note):
    """다시 조립해서 잰 숫자: 발바닥 네 귀퉁이 높이, 칼끝 방향, 칼이 몸 상자를 지나는지"""
    P, R = fk(sol); bad = []; z = lambda n: np.array(SIZE[n.replace("Left", "").replace("Right", "")]) / 2
    for n in ("RightFoot", "LeftFoot"):
        cs = [(P[n] + R[n] @ (z(n) * V(i, -1, k)))[1] - G for i in (-1, 1) for k in (-1, 1)]; note[n] = f"{min(cs):+.2f}~{max(cs):+.2f}"
        if min(cs) < -.02: bad.append(n + " 바닥 뚫음")
    for n in P:
        if n.endswith(("LowerLeg", "UpperLeg", "Hand", "LowerArm")):
            lo = min((P[n] + R[n] @ (z(n) * V(i, j, k)))[1] - G for i in (-1, 1) for j in (-1, 1) for k in (-1, 1))
            if lo < -.03: bad.append(f"{n} 바닥 {lo:.2f}")
    g = P["RightHand"] + R["RightHand"] @ V(0, -.15778, 0); b = -R["RightHand"][:, 2]; tip = g + TIP * b
    note["쥔 곳"] = [round(float(x), 2) for x in g]; note["칼끝"] = [round(float(x), 2) for x in tip]
    if min(tip[1], (g - POMMEL * b)[1]) < G: bad.append("칼끝 바닥 뚫음")
    note["앞과 각도"] = round(ang(b, V(0, 0, -1)), 1)
    def hit(n, pts, m=0):
        q = (pts - P[n]) @ R[n]; h = np.all(np.abs(q) < z(n) - m, axis=1); return int(h.sum())
    blade = np.array([g + t * b for t in np.linspace(-POMMEL, TIP, 145)]); guard = np.array([g + R["RightHand"] @ V(0, w, 0) + t * b for t in np.linspace(.5, 2, 16) for w in np.linspace(-1.4, 1.4, 15)])
    for n in P:
        if n in ("HumanoidRootPart", "RightHand", "RightLowerArm"): continue
        a, c = hit(n, blade), hit(n, guard)
        if a: bad.append(f"칼이 {n} 지남({a})")
        if c > 3: bad.append(f"날개가 {n} 지남({c})")
    box = lambda n: P[n] + (np.stack(np.meshgrid(*[np.linspace(-1, 1, 9)] * 3), -1).reshape(-1, 3) * z(n)) @ R[n].T
    for a in ("RightLowerArm", "RightHand", "LeftLowerArm", "LeftHand", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg"):
        for b_ in ("UpperTorso", "Head", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg"):
            if a == b_ or (a[:-8] == b_[:-8] and "Leg" in a) or (a.endswith("UpperLeg") and b_ == "LowerTorso"): continue
            h = hit(b_, box(a), .06) / 729
            if h > .06: bad.append(f"{a}↔{b_} {h:.0%}")
    return f"[{name}] " + " ".join(f"{k}={v}" for k, v in note.items()) + "\n    " + ("문제: " + ", ".join(bad) if bad else "문제 없음")


def job(k): sol, note, _ = solve(POSES[k]); return k, sol, note, check(k, POSES[k], sol, note)


exec(open(os.path.join(HERE, "targets.py"), encoding="utf-8").read())

if __name__ == "__main__":
    pick = sys.argv[1:]; res = {}; lines = []
    for k, sol, note, txt in map(job, POSES):
        print(txt); res[k] = {"목표": {a: b for a, b in POSES[k].items() if a != "blade"}, "쥔 곳": note["쥔 곳"], "칼끝": note["칼끝"], **sol}
        lines.append(k + ":" + ",".join(f"{x:.2f}" for x in sol["root"]) + "," + ",".join(f"{x:.0f}" for j in J for x in sol["joints"][j]))
    json.dump(res, open(os.path.join(HERE, "poses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = os.path.join(ROOT, "exports", "anim_ref", "rapier"); os.makedirs(d, exist_ok=True); open(os.path.join(d, "poses.txt"), "w", encoding="utf-8").write("\n".join(lines))
    if "text" in pick: print("\n".join(lines))
