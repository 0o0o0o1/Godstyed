# 동작끼리 섞이는 순간 검사 (게임이 하는 대로 관절마다 섞음): 칼끝이 땅에 닿는지, 칼이 몸을 지나는지.   python scripts/rapier/move_blend.py [sheet]   (경우마다 따로 나눠 한꺼번에 계산)
from move import *
import motion as M1
W, S, I = Move("걷기"), Move("달리기"), Move("서있기"); A = [M1.pose_at, STRIKES[2]().pose_at, STRIKES[3]().pose_at]; mv = lambda M, p: (lambda t: M.pose_at(p * M.L + t)[0]); at = lambda f, t0: (lambda t: f(t0 + t)[0])
def blend(a, b, w): return {"root": [x * (1 - w) + y * w for x, y in zip(a["root"], b["root"])], "joints": {j: euler(slerp(frm(a["joints"][j]), frm(b["joints"][j]), w)) for j in J}}
PH = [i / 8 for i in range(8)]
CASE = {"서있기→1타": [(mv(I, 0), at(A[0], 0), .1)], "걷기→1타": [(mv(W, p), at(A[0], 0), .1) for p in PH], "달리기→1타": [(mv(S, p), at(A[0], 0), .1) for p in PH], "서있기→걷기": [(mv(I, 0), mv(W, p), .2) for p in PH], "걷기→달리기": [(mv(W, p), mv(S, p), .2) for p in PH],
        "서있기→달리기": [(mv(I, 0), mv(S, p), .2) for p in PH], "1타 .42→걷기": [(at(A[0], .42), mv(W, p), .2) for p in PH], "2타 .42→걷기": [(at(A[1], .42), mv(W, p), .2) for p in PH], "3타 .43→걷기": [(at(A[2], .43), mv(W, p), .25) for p in PH], "3타 .43→달리기": [(at(A[2], .43), mv(S, p), .25) for p in PH], "1타 .42→달리기": [(at(A[0], .42), mv(S, p), .2) for p in PH]}
def job(n):
    lo, ft, sp, bad, st = 9, 9, 0, {}, []
    for i, (a, b, d) in enumerate(CASE[n]):
        prev = None; N = round(d * 60)
        for k in range(N + 1):
            q = blend(a(k / 60), b(k / 60), k / N); P, R = fk(q); g, t = tipof(P, R); lo = min(lo, t[1] - G); sp = max(sp, np.linalg.norm(t - prev) * 60 if prev is not None else 0); prev = t
            ft = min(ft, min((P[f] + R[f] @ (V(*SIZE["Foot"]) / 2 * V(x, -1, z)))[1] - G for f in ("LeftFoot", "RightFoot") for x in (-1, 1) for z in (-1, 1)))
            for w in check("", {}, q, {}).split("문제: ")[-1].split(", "):
                if "지남" in w: c = w.split("(")[0]; bad.setdefault(c, set()).add((i, k))
    return f"{n:14s} 칼끝 가장 낮게 {lo:.2f}  발 가장 낮게 {ft:.2f}  칼끝 빠르기 {sp:.0f}   {({c: f'{len(v)}장' for c, v in bad.items()})}"


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: print(*ex.map(job, CASE), sep="\n")
    if "sheet" in sys.argv:
        from preview import *
        for name, (a, b, d) in (("달리기→1타", CASE["달리기→1타"][3]), ("걷기→달리기", CASE["걷기→달리기"][1]), ("3타 .43→걷기", CASE["3타 .43→걷기"][2])):
            N = round(d * 60); L = [label(render(blend(a(k / 60), b(k / 60), min(k / N, 1)), v, 300, 260), f"{k}") for v in ("diag", "back") for k in range(0, N + 1, 1 if N < 8 else 2)]
            cv2.imencode(".png", grid(L, len(L) // 2)[:, :, ::-1])[1].tofile(os.path.join(ROOT, "exports", "anim_ref", "rapier", f"섞임_{name.replace('→', '_')}.png"))
