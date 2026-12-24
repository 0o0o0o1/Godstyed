# 1·2·3타를 게임처럼 이어 붙인 한 줄 (0.6초마다 다음 타, 앞 타와 0.1초 동안 섞임 = CombatConfig 간격·COMBO_FADE).
#   python scripts/rapier/combo.py           → 이음새 검사 (관절 튐·발 미끄러짐)
#   python scripts/rapier/combo.py sheet     → 이음새 둘레 그림 (exports/anim_ref/rapier/미리보기_이음새.png)
#   python scripts/rapier/combo.py text      → Studio 에 붙일 줄 (2타 시작 = 36번 프레임부터. 1타는 전에 찍은 것을 씀. 보여 주기용이라 키를 성기게)
from motion23 import *
import motion as M1
GAP, FADE = .6, .1; CLIP = [M1.pose_at, STRIKES[2]().pose_at, STRIKES[3]().pose_at]; LEN = [END, .70, 1.10]; TOTAL = 2 * GAP + LEN[2]


def blend(A, B, w): return {"root": [round(float(a * (1 - w) + b * w), 5) for a, b in zip(A["root"], B["root"])], "joints": {j: [round(v, 3) for v in euler(slerp(frm(A["joints"][j]), frm(B["joints"][j]), w))] for j in J}}
def at(t):
    n = min(int(t / GAP + 1e-6), 2); u = t - n * GAP; s = CLIP[n](u)[0]
    return blend(CLIP[n - 1](min(GAP + u, LEN[n - 1]))[0], s, u / FADE) if n and u < FADE - 1e-6 else s
def bake_combo(): return [(i / 60, at(i / 60), {}) for i in range(round(TOTAL * 60) + 1)]


if __name__ == "__main__":
    a = sys.argv[1:]; fr = bake_combo(); k = keys(fr)
    if "text" in a: k = [i + 36 for i in keys(fr[36:], 2.5, .03)]; print("\n".join(f"{round(fr[i][0] * 60)}:" + ",".join(f"{x * 1000:.0f}" for x in fr[i][1]["root"]) + "," + ",".join(f"{x * 10:.0f}" for j in J for x in fr[i][1]["joints"][j]) for i in k)); sys.exit()
    F = [fk(s) for _, s, _ in fr]; z = V(*SIZE["Foot"]) / 2
    for n in (1, 2):
        i0 = round(n * GAP * 60); print(f"{n} → {n + 1}타 이음새 ({n * GAP:.1f}초)")
        for j in ("RightShoulder", "RightElbow", "RightWrist", "Waist", "RightHip", "RightKnee", "LeftHip", "LeftKnee"): print(f"  {j:14s}", [round(ang2(frm(fr[i][1]["joints"][j]), frm(fr[i + 1][1]["joints"][j]))) for i in range(i0 - 4, i0 + 9)])
        for f in ("RightFoot", "LeftFoot"): print(f"  {f} 앞끝 z, 바닥에서 높이", [(round(float(q[2]), 2), round(float(q[1] - G), 2)) for q in (F[i][0][f] + F[i][1][f] @ (z * V(0, -1, -1)) for i in range(i0 - 2, i0 + 10))])
    print("이어 붙인 키", len(k), "장, 전체", round(TOTAL, 2), "초")
    if "sheet" in a:
        from preview import *
        L = [label(render(fr[i][1], v, w, 260), f"{i / 60:.3f}") for v, w in (("side", 370), ("diag", 370)) for i0 in (36, 72) for i in range(i0 - 1, i0 + 9)]
        cv2.imencode(".png", grid(L, 5)[:, :, ::-1])[1].tofile(os.path.join(ROOT, "exports", "anim_ref", "rapier", "미리보기_이음새.png"))
