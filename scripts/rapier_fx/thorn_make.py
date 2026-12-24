# 서리날개 2번 스킬 '자라는 얼음 가시': 그림 두 장 + 등급마다 가시·조각·나비의 자리 → 게임용 표(Lua) + 빨리 보는 그림.
#   python scripts/rapier_fx/thorn_make.py tex            → exports/rapier_fx/game/fx_thorn0~1.png (thorn_render.py 가 구운 결정 네 가지. 한 장에 두 가지, 위 = 뿌리)
#   python scripts/rapier_fx/thorn_make.py lua            → scripts/packages/Controllers/Vfx_FrostFlurry_Data.lua
#   python scripts/rapier_fx/thorn_make.py look [등급] [보는 곳] → exports/anim_ref/rapier/flurry/thorn_<등급>_<보는 곳>.jpg (Studio 없이 몇 초)
# 자리는 몸 기준(오른쪽 +x, 위 +y, 앞 -z, 가운데 = 몸통 뿌리). 재생하는 쪽 = Vfx_FrostFlurry.lua 의 grow·fly 와 아래 grow·fly 를 같게 둘 것
import os, sys, math, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); GAME = os.path.join(ROOT, "exports", "rapier_fx", "game"); RAW = os.path.join(ROOT, "exports", "rapier_fx", "thorn")
V = lambda *a: np.array(a, float); unit = lambda v: v / (np.linalg.norm(v) + 1e-9)
HIT = (8 / 60, 14 / 60, 20 / 60, 35 / 60)                                 # 닿는 때 (scripts/rapier/flurry.py 와 같게)


def tex():
    for i in (0, 1):
        o = Image.new("RGBA", (128, 1024))
        for j in (0, 1):
            a = np.asarray(Image.open(os.path.join(RAW, f"raw_{i * 2 + j}.png")).convert("RGBA"), "f4") / 255; ys = np.where(a[..., 3].max(1) > .02)[0]; xs = np.where(a[..., 3].max(0) > .02)[0]; cx = (xs[0] + xs[-1]) / 2; a = a[ys[0]:ys[-1] + 1, int(cx - 56):int(cx + 56)][::-1]      # 뿌리를 위로
            y = np.linspace(0, 1, len(a))[:, None]; rgb, al = a[..., :3], a[..., 3]; lum = rgb @ V(.3, .59, .11)
            rgb = np.clip(rgb * V(.94, .98, 1.) + .05 * V(.3, .7, 1), 0, 1); al = al * np.clip(.80 + .35 * lum + .10 * y, 0, 1) * np.clip(y / .035, .0, 1)      # 뿌리 끝은 옅게 (다른 가시에서 돋은 자리가 뚝 잘려 보이지 않게)
            im = Image.fromarray((np.dstack([rgb * al[..., None], al]) * 255 + .5).astype("u1"), "RGBA").resize((122, 508), Image.LANCZOS); q = np.asarray(im, "f4") / 255; c = q[..., :3] / np.maximum(q[..., 3:], 1e-3)
            from scipy import ndimage as nd
            k = nd.distance_transform_edt(q[..., 3] < .03, return_distances=False, return_indices=True); c = np.clip(c, 0, 1)[tuple(k)]; o.paste(Image.fromarray((np.dstack([c, q[..., 3]]) * 255 + .5).astype("u1"), "RGBA"), (3, 512 * j + 2))
        o.save(os.path.join(GAME, f"fx_thorn{i}.png")); print("fx_thorn", i)


# ── 가시의 자리 ──────────────────────────────────────────────
def build(grade):
    r = np.random.default_rng({"Epic": 5, "Legendary": 8, "Deicide": 21}[grade]); big = {"Epic": 1., "Legendary": 1.14, "Deicide": 1.28}[grade]; T = []      # 가시 = [돋는 때, 뿌리 3, 방향 3, 길이, 폭, 그림(0~3), 다 자라는 데 걸리는 시간]
    def add(t, p, d, L, w=None, dur=.07): d = unit(d); T.append([t, *p, *d, L * big, (w or .10 * L + .22) * big, int(r.integers(4)), dur]); return p, d, L * big
    def at(s, k): return s[0] + s[1] * s[2] * k
    def frame(s): u = unit(np.cross(s[1], V(.3, .2, 1))); return u, np.cross(s[1], u)
    def bunch(t, p, d, L, w, n, spread=.30, dur=.07):                        # 다발: 굵은 결정 하나 + 같은 뿌리에서 조금씩 벌어진 짧은 결정 n 개 (수정 무더기처럼)
        s = add(t, p, d, L, w, dur); u, v = frame(s); a0 = r.uniform(0, 6.28)
        for i in range(n): a = a0 + 6.283 * (i + r.uniform(-.25, .25)) / n; o = u * math.cos(a) + v * math.sin(a); add(t + r.uniform(.0, .035), p + o * w * .22 + s[1] * L * r.uniform(.0, .10), s[1] + o * spread * r.uniform(.6, 1.35), L * r.uniform(.34, .68), w * r.uniform(.50, .78), .055)
        return s
    def thorns(s, t, n, lo=.22, hi=.8):                                     # 줄기 옆으로 돋는 가시: 끝 쪽일수록 짧게, 줄기 방향으로 누움
        u, v = frame(s); a = r.uniform(0, 6.283)
        for i in range(n): k = lo + (hi - lo) * (i + r.uniform(.1, .9)) / n; a += 2.4 + r.uniform(-.3, .3); add(t + .015 + .05 * k, at(s, k), s[1] * r.uniform(.8, 1.2) + (u * math.cos(a) + v * math.sin(a)) * r.uniform(.6, .9), r.uniform(1.0, 1.7) * (1.25 - .6 * k), None, .05)
    A = V(.50, .10, -6.1)
    s1 = bunch(HIT[0] - .015, A, V(.66, .62, -.42), 3.4, .74, 4, .42); add(HIT[0], A, V(-.40, .72, -.45), 2.3, .5); add(HIT[0] + .01, A, V(.95, -.10, -.35), 2.2, .46)
    s2 = bunch(HIT[1] - .015, at(s1, .34), V(-.50, .84, -.12), 4.1, .88, 4, .36); thorns(s2, HIT[1], 2, .4, .8); s2b = bunch(HIT[1], at(s1, .42), V(1, .42, -.1), 3.2, .66, 2, .34); add(HIT[1] + .01, A, V(-1, .34, -.35), 3.0, .58)
    s3 = bunch(HIT[2] - .02, at(s2, .26), V(.16, .97, -.10), 6.4, 1.25, 5, .30, .085); thorns(s3, HIT[2], 3, .3, .7); bunch(HIT[2], at(s2, .30), V(-.86, .60, -.15), 4.1, .82, 2, .3); bunch(HIT[2] + .01, at(s2b, .25), V(.70, .80, .05), 3.9, .78, 2, .3)
    if grade != "Epic": bunch(HIT[2] + .015, at(s3, .12), V(-.40, .92, .05), 5.0, .95, 3, .3); add(HIT[1] + .02, at(s1, .6), V(.85, .55, -.1), 3.2, .6); bunch(HIT[2] + .02, at(s3, .18), V(.55, .85, -.1), 4.4, .84, 2, .3)
    if grade == "Deicide":                                                   # 왼쪽 아래에서 두 번째 다발이 엇갈려 솟음 → 날개처럼 벌어진 두 갈래
        B = V(-.70, -.35, -6.6); m1 = bunch(HIT[0] + .02, B, V(-.90, .42, -.35), 3.2, .66, 3, .4); m2 = bunch(HIT[1] + .01, at(m1, .40), V(-.55, .84, -.1), 4.0, .84, 3, .35); m3 = bunch(HIT[2] - .01, at(m2, .25), V(-.80, .72, .02), 5.4, 1.05, 4, .28, .085); thorns(m3, HIT[2] + .01, 2); bunch(HIT[2] + .01, at(m1, .55), V(-1, .16, -.1), 3.6, .7, 2, .3)
    # 깨진 조각: 가시마다 길이만큼 나눔 = [시작 자리 3, 앞·옆·위 빠르기 3, 길이, 폭, 사는 시간, 도는 축 3, 도는 빠르기, 처음 방향 3, 늦게 떠나는 만큼]. 찌른 길(z)에 가까운 것부터, 앞으로 쏟아짐
    reach = {"Epic": 11, "Legendary": 14, "Deicide": 18}[grade]; S = []
    for c in T:
        p, d, L, w = V(*c[1:4]), V(*c[4:7]), c[7], c[8]; n = max(1, round(L / 1.7))
        for i in range(n):
            q = p + d * L * (i + .5) / n; out = unit(V(q[0] * 1.0, q[1] - .4, 0) + V(*r.normal(0, .9, 3)) * V(1, 1, .3)); f = r.beta(1.4, 1.6); fw = (reach - 5.) * 6.2 * (.22 + 1.05 * f); v = V(0, 0, -fw) + out * r.uniform(9, 34) * (1.15 - .5 * f) + V(0, r.uniform(0, 7), 0); far = np.linalg.norm(q - A)
            S.append([*q, *v, L / n * r.uniform(.75, 1.30), max(.24, w * r.uniform(.60, 1.05) * (1.1 - .55 * i / n)), r.uniform(.40, .95), *unit(r.normal(0, 1, 3)), r.uniform(9, 40) * r.choice([-1, 1]), *d, .0035 * far])
        if r.random() < .7:                                                # 잘게 튀는 부스러기
            for _ in range(2): q = p + d * L * r.uniform(.1, .9); out = unit(r.normal(0, 1, 3) * V(1, 1, .3)); S.append([*q, *(V(0, 0, -(reach - 5.) * 6.2 * r.uniform(.3, 1.5)) + out * r.uniform(14, 46)), r.uniform(.28, .55), r.uniform(.10, .18), r.uniform(.25, .55), *unit(r.normal(0, 1, 3)), r.uniform(20, 60), *unit(r.normal(0, 1, 3)), 0.])
    # 나비 (데이사이드): 찌른 길을 따라 깨진 자리에서 = [태어나는 때(마지막 찌르기 뒤), 자리 3, 가는 쪽 3(다 간 만큼), 크기, 사는 시간, 날갯짓 빠르기, 첫 위상, 휘는 폭]
    F = []
    if grade == "Deicide":
        side = r.permutation(18) / 17                                       # 옆으로 가는 만큼을 고르게 (한쪽에 몰려 덩어리로 보이지 않게)
        for i in range(18):
            s = (-1) ** i
            if i < 7: F.append([.03 + r.uniform(0, .10), s * r.uniform(.3, 2.8), r.uniform(1.2, 4.6), r.uniform(-8.2, -6.4), s * (.5 + 4.2 * side[i]), r.uniform(1.4, 4.4), -r.uniform(.2, 2.6), r.uniform(.30, .50), r.uniform(1.0, 1.55), r.uniform(4.6, 7.), r.random(), s * r.uniform(.3, .9)])      # 부서진 얼음 꽃에서
            else: z = -6.5 - 11.5 * (i - 7 + r.uniform(.1, .9)) / 11; F.append([.03 + .010 * (-z - 5.6) + r.uniform(0, .05), s * r.uniform(.4, 1.6), r.uniform(-.2, 1.4), z, s * (.8 + 5.4 * side[i]), r.uniform(1.8, 6.2), -r.uniform(.4, 2.6), r.uniform(.36, .60), r.uniform(1.0, 1.55), r.uniform(4.6, 7.), r.random(), s * r.uniform(.3, .9)])      # 찌른 길을 따라
    # 찌른 길의 바닥에서 앞으로 차례차례 솟는 서리 가시 = [솟는 때(마지막 찌르기 뒤), x, z, 방향 3, 길이, 폭, 그림, 서 있는 시간]
    G, n = [], {"Epic": 9, "Legendary": 15, "Deicide": 26}[grade]
    for i in range(n): k = (i + r.uniform(.1, .9)) / n; sd = (-1) ** i; L = r.uniform(1.5, 2.6) * (1 + .8 * math.sin(math.pi * k)) * big; G.append([.01 + .10 * k, sd * (r.uniform(.5, 1.5) + 1.3 * k), -4.2 - (reach - 4.0) * k, *unit(V(sd * r.uniform(.25, .75), 1, -r.uniform(.25, .75))), L, .11 * L + .22, int(r.integers(4)), r.uniform(.42, .72)])
    # 깨지는 순간 사방으로 뻗는 바늘 빛줄 = [방향 3, 길이, 폭, 늦게]
    Y = [[*unit(V(r.normal(0, 1), r.normal(.25, .9), -abs(r.normal(.2, .5)))), r.uniform(3.2, 7.5) * big, r.uniform(.07, .16), r.uniform(0, .03)] for _ in range({"Epic": 10, "Legendary": 14, "Deicide": 20}[grade])]
    return dict(thorn=T, shard=S, fly=F, lane=G, ray=Y, reach=reach)


# ── 재생 식 (Lua 와 같게) ─────────────────────────────────────
def backout(x, k=1.5): x = np.clip(x, 0, 1) - 1; return 1 + (k + 1) * x**3 + k * x * x
def grow(c, t):                                                            # 가시: 뿌리, 끝, 폭
    q = (t - c[0]) / c[10]
    if q <= 0: return None
    p, d = V(*c[1:4]), V(*c[4:7]); return p, p + d * c[7] * max(.05, backout(q)), c[8] * min(1, .35 + .65 * q)
def fly(s, a):                                                             # 조각: a = 깨진 뒤 시간
    a -= s[16]; q = a / s[8]
    if q >= 1: return None
    a = max(a, 0); e = (1 - math.exp(-6.2 * a)) / 6.2; p = V(*s[:3]) + V(*s[3:6]) * e - V(0, 9 * a * a, 0); d, n = V(*s[13:16]), V(*s[9:12]); w = s[12] * e; ax = d * math.cos(w) + np.cross(n, d) * math.sin(w) + n * (n @ d) * (1 - math.cos(w)); L = s[6] * min(1, (1 - max(q, 0)) * 2.4); return p - ax * L / 2, p + ax * L / 2, s[7] * min(1, (1 - max(q, 0)) * 1.8)


def lua():
    f = lambda x: ("%.3f" % x).rstrip("0").rstrip(".").replace("-0", "-0") if isinstance(x, float) else str(x); rows = lambda R: "{\n" + "".join("\t\t\t{ " + ", ".join(f(float(x)) for x in q) + " },\n" for q in R) + "\t\t}"
    o = ["--!strict", "-- 서리날개 2번 스킬 '자라는 얼음 가시'의 자리 표. 손으로 고치지 말고 저장소 scripts/rapier_fx/thorn_make.py 의 build 를 고쳐 다시 뽑을 것 (python scripts/rapier_fx/thorn_make.py lua)", "-- 몸 기준: 오른쪽 +x, 위 +y, 앞 -z", "--   thorn = { 돋는 때, 뿌리 3, 방향 3, 길이, 폭, 그림 0~3, 자라는 시간 }", "--   shard = { 자리 3, 빠르기 3, 길이, 폭, 사는 시간, 도는 축 3, 도는 빠르기, 처음 방향 3, 늦게 떠나는 만큼 }", "--   lane  = { 솟는 때(마지막 찌르기 뒤), x, z, 방향 3, 길이, 폭, 그림, 서 있는 시간 }   바닥에서 솟음", "--   ray   = { 방향 3, 길이, 폭, 늦게 }", "--   fly   = { 태어나는 때(마지막 찌르기 뒤), 자리 3, 가는 만큼 3, 크기, 사는 시간, 날갯짓 빠르기, 첫 위상, 휘는 폭 }", "return {"]
    for g in ("Epic", "Legendary", "Deicide"): b = build(g); o.append(f"\t{g} = {{\n\t\treach = {b['reach']},\n\t\tthorn = {rows(b['thorn'])},\n\t\tshard = {rows(b['shard'])},\n\t\tlane = {rows(b['lane'])},\n\t\tray = {rows(b['ray'])},\n\t\tfly = {rows(b['fly'])},\n\t}},"); print(g, "가시", len(b["thorn"]), "조각", len(b["shard"]), "나비", len(b["fly"]))
    p = os.path.join(ROOT, "scripts", "packages", "Controllers", "Vfx_FrostFlurry_Data.lua"); open(p, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n}\n"); print(os.path.getsize(p) // 1024, "KB")


def look(grade, view):
    import cv2; sys.path.insert(0, os.path.join(ROOT, "scripts", "rapier")); os.chdir(os.path.join(ROOT, "scripts", "rapier")); import flurry as FL; import preview as PV
    TX = [np.asarray(Image.open(os.path.join(GAME, f"fx_thorn{i // 2}.png")), "f4")[512 * (i % 2):512 * (i % 2) + 512] / 255 for i in range(4)]; sh = np.asarray(Image.open(os.path.join(GAME, "fx_shard.png")), "f4") / 255; SH = [sh[i * 256:i * 256 + 256] for i in range(4)]; WG = np.asarray(Image.open(os.path.join(GAME, "fx_wing_a.png")), "f4") / 255; FS = np.asarray(Image.open(os.path.join(GAME, "fx_flash.png")), "f4") / 255
    B = build(grade); W, H = 620, 440; cams = dict(back=(V(2.2, 5.2, 13.5), V(.4, 1.0, -8)), side=(V(24, 3.5, -6), V(0, 1.2, -8)), front=(V(-9, 3, -24), V(0, 1.2, -5))); eye, tgt = cams[view]; f = unit(tgt - eye); rt = unit(np.cross(f, V(0, 1, 0))); up = np.cross(rt, f); foc = H / 2 / math.tan(math.radians(35))
    def pr(p): d = p - eye; z = d @ f; return V(W / 2 + foc * (d @ rt) / z, H / 2 - foc * (d @ up) / z), z
    def quad(im, P4, T_, gain=1., add=0.):                                     # 세상 네 점에 그림 (위 = 뿌리)
        h, w = T_.shape[:2]; q = [pr(p) for p in P4]
        if min(z for _, z in q) < .5: return
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32([a for a, _ in q])); o = cv2.warpPerspective(np.dstack([T_[..., :3] * T_[..., 3:], T_[..., 3]]).astype("f4"), M, (W, H), flags=cv2.INTER_AREA); im[:] = im * (1 - o[..., 3:] * (1 - add)) + o[..., :3] * gain
    def card(im, a, b, w, T_, gain=1.25, add=.15): s = unit(np.cross(b - a, (a + b) / 2 - eye)) * w / 2; quad(im, [a - s, a + s, b + s, b - s], T_, gain, add)
    from pose import SIZE, fk; ims = []; times = [.14, .18, .235, .28, .335, .50, .585, .60, .617, .64, .67, .71, .76, .84, .95]; ex = V(0, FL.G * 0, 0)
    for t in times:
        im = np.zeros((H, W, 3), "f4"); yy = np.linspace(0, 1, H)[:, None]; im[:] = (V(.20, .22, .27) * (1 - yy) + V(.26, .25, .24) * yy)[:, None]; pose, _ = FL.pose_at(min(t, FL.END)); P, R = fk(pose)
        fl = [pr(p)[0] for p in (V(-7, -3.2, 3), V(7, -3.2, 3), V(7, -3.2, -26), V(-7, -3.2, -26))] if view != "front" else None
        if fl: cv2.fillPoly(im, [np.int32(fl)], (.30, .29, .27))
        F = []                                                              # 몸 상자
        for n, p in list(P.items()):
            z = SIZE.get(n) or SIZE.get(n.replace("Left", "").replace("Right", ""))
            if z is None: continue
            z = V(*z) / 2; c = {s: p + R[n] @ (z * V(*s)) for s in [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]}
            for ax in range(3):
                for s in (-1, 1): o = [x for x in range(3) if x != ax]; q = []; [q.append(c[tuple(s if x == ax else (a if x == o[0] else b) for x in range(3))]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; nn = R[n][:, ax] * s; m = sum(q) / 4; F.append((np.linalg.norm(m - eye), q, .25 + .45 * max(0, nn @ unit(V(.4, .8, .5))))) if nn @ (m - eye) < 0 else 0
        en = [V(x, y, z - 8.5) for x in (-1, 1) for y in (-3, 2) for z in (-.5, .5)]; hull = cv2.convexHull(np.float32([pr(p)[0] for p in en])); body = lambda: [cv2.fillConvexPoly(im, np.int32([pr(p)[0] for p in q]), tuple(float(x) for x in V(.34, .38, .46) * 1.4 * k)) for _, q, k in sorted(F, key=lambda a: -a[0])]
        if view != "back": body()
        cv2.fillConvexPoly(im, np.int32(hull), (.36, .30, .27)); a = t - HIT[3]; L = []
        if a < 0: L = [(np.linalg.norm((g[0] + g[1]) / 2 - eye), g, TX[c[9]]) for c in B["thorn"] if (g := grow(c, t))]
        else: L = [(np.linalg.norm((g[0] + g[1]) / 2 - eye), g, SH[i % 4] if g[2] < .5 else TX[i % 4]) for i, c in enumerate(B["shard"]) if (g := fly(c, a))]
        for _, g, T_ in sorted(L, key=lambda q: -q[0]): card(im, g[0], g[1], g[2], T_)
        if 0 <= a < .1: k = 1 - a / .1; card(im, V(.3, .3, -4.5), V(.3, .3, -B["reach"] - 3 * (1 - k)), .30 * k, np.ones((8, 8, 4), "f4") * V(.75, .92, 1, .9).astype("f4"), 1.4, .6); c = V(.4, .4, -7.2); s = 4.2 * (1.2 - .5 * k); quad(im, [c - rt * s + up * s, c + rt * s + up * s, c + rt * s - up * s, c - rt * s - up * s], FS * V(.8, .95, 1, k).astype("f4"), 1.5, .8)
        for b in B["fly"]:
            u = (a - b[0]) / b[8]
            if not 0 < u < 1: continue
            e = 1 - (1 - u)**2.2; p = V(*b[1:4]) + V(*b[4:7]) * e + V(b[11] * math.sin(3 * u), .12 * math.sin(6.28 * b[9] * u), 0); d = unit(V(*b[4:7]) + V(0, .8, 0)); Z = unit(V(0, 1, 0) + V(0, 0, .9) - d * (V(0, 1, .9) @ d)); X = np.cross(d, Z); th = math.radians(26 + 48 * math.cos(6.28 * (b[9] * u + b[10]))); s = b[7] * min(1, u * 9); st = int(np.clip((u - .62) / .38 * 8, 0, 7)); hh = WG.shape[0] // 8; Tw = WG[st * hh:(st + 1) * hh]
            for sd in (1, -1): q = X * sd * math.cos(th) + Z * math.sin(th); m = p + d * .35 * s; quad(im, [m - q * .2 * s + d * 2.65 * s, m - q * .2 * s - d * 2.65 * s, m + q * 3 * s - d * 2.65 * s, m + q * 3 * s + d * 2.65 * s], Tw, 1.2, .1)
        if view == "back": body()
        im = (np.clip(im, 0, 1) * 255).astype("u1").copy(); cv2.putText(im, f"{t:.2f}", (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); ims.append(im[30:360, 130:510] if view == "back" else im)
    o = np.concatenate([np.concatenate(ims[i:i + 3], 1) for i in range(0, 15, 3)], 0); p = os.path.join(ROOT, "exports", "anim_ref", "rapier", "flurry", f"thorn_{grade}_{view}.jpg"); Image.fromarray(o).resize((1500, int(o.shape[0] * 1500 / o.shape[1]))).save(p, quality=86); print(p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "tex" in a: tex()
    if "lua" in a: lua()
    if "look" in a: k = a[a.index("look") + 1:]; look(k[0] if k else "Epic", k[1] if len(k) > 1 else "back")
