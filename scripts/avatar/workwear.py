# 게임 전용 작업복 그림 두 장 (로블록스 옷 틀 585x559) 을 그린다 (2026-12-26)
#
#   python scripts/avatar/workwear.py            → exports/avatar/Workwear_Shirt.png, Workwear_Pants.png (틀의 2배 1170x1118)
#   미리보기(실제 몸 메시에 입혀 봄)             → scripts/avatar/workwear_preview.py
#
# 생김새 기준 = docs/아바타_체형_견본.jpg 맨 왼쪽 네모 (복면은 없음). 색 = body_compare.py 의 JACKET, PANTS, BOOT, GLOVE.
# 틀 자리는 짐작이 아니라 Studio 설치 폴더의 R15Composit*Base.mesh (틀 → 부위 그림 표) 와 AnimRig 메시의 UV 로 계산한 것.
# 방법: 틀의 점마다 네모 몸 위의 실제 자리(스터드)를 구해 그 자리에서 무늬를 셈 → 앞·옆·뒤·위가 이음새 없이 이어짐.
#       주머니·허리띠·무릎대·주름은 높이로 쌓은 뒤 한 방향 빛으로 명암을 구움 (옷 그림에는 높낮이 재질을 못 넣음).
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "exports", "avatar")
S = 2 if "fast" in sys.argv or os.environ.get("WORKWEAR_FAST") else 4      # 그릴 때 배율 (내보낼 때 2배로 줄임). fast = 고치는 동안 빨리 보기
JACKET, PANTS, BOOT, GLOVE = "3b4452", "4a4a45", "3a2c22", "4b3a2b"
BELT, PAD, SOLE, METAL, DUST, MUD = "3b2a1d", "2d2e2c", "1c1a18", "8b8478", "5a4a38", "6b5b46"
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255

# 틀의 세로 줄 → 몸에서의 높이 y (AnimRig, 골반 뿌리 = 0)
ROWS = {"torso": ([74, 79.2, 165.4, 175, 197.5, 202], [1.10, 1.025, -.528, -.636, -.959, -1.0]),
        "arm": ([355, 358, 418.5, 462.8, 468.5, 480.8, 483], [1.04, .975, .100, -.683, -.773, -.98, -1.02]),
        "leg": ([355, 377, 418.5, 462.8, 469.7, 483], [-.80, -1.091, -1.919, -2.905, -2.995, -3.2])}


def faces(kind, x0, half, cols, uv_y, dn_y, wide):
    """한 덩어리(몸통·팔·다리)의 여섯 면. cols = 면마다 틀의 왼쪽 자리."""
    return dict(kind=kind, x0=x0, half=half, cols=cols, up=uv_y, dn=dn_y, wide=wide)


TORSO = faces("torso", 0.0, 1.0, dict(R=165, F=231, L=361, B=427), 8, 204, 128)
ARM_R = faces("arm", 1.4722, .5, dict(L=19, B=85, R=151, F=217), 289, 485, 64)
ARM_L = faces("arm", -1.4722, .5, dict(F=308, L=374, B=440, R=506), 289, 485, 64)
LEG_R = dict(ARM_R, kind="leg", x0=.4979)
LEG_L = dict(ARM_L, kind="leg", x0=-.4979)


# ───────── 무늬 ─────────
_lat = {}


def noise(P, f, oct_=4, seed=0, stretch=(1, 1, 1), gain=.5):
    """3차원 부드러운 잡음, 대략 0~1 (가운데 .5)."""
    if seed not in _lat:
        _lat[seed] = np.random.default_rng(1000 + seed).random((32, 32, 32), dtype=np.float32)
    T, out, amp, tot = _lat[seed], 0, 1.0, 0
    for o in range(oct_):
        q = [P[..., i] * (f * stretch[i] * 2 ** o) + 7.3 * o + 100 for i in range(3)]
        i = [np.floor(a).astype(np.int32) for a in q]
        t = [a - b for a, b in zip(q, i)]
        t = [a * a * (3 - 2 * a) for a in t]
        c = 0
        for dx in (0, 1):
            for dy in (0, 1):
                w = (t[0] if dx else 1 - t[0]) * (t[1] if dy else 1 - t[1])
                a, b = (i[0] + dx) & 31, (i[1] + dy) & 31
                c = c + w * (T[a, b, i[2] & 31] * (1 - t[2]) + T[a, b, (i[2] + 1) & 31] * t[2])
        out, tot, amp = out + c * amp, tot + amp, amp * gain
    return out / tot


def ss(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def box(a, y, ca, cy, w, h, r=.05):
    """둥근 네모까지의 거리 (안쪽이 -)."""
    qx, qy = np.abs(a - ca) - w / 2 + r, np.abs(y - cy) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def oval(a, y, ca, cy, w, h, n=4):
    return ((np.abs((a - ca) / (w / 2)) ** n + np.abs((y - cy) / (h / 2)) ** n) ** (1 / n) - 1) * min(w, h) / 2


def blur(a, r):
    """네모 평균을 세 번 (가우시안과 거의 같음)."""
    for _ in range(3):
        for ax in (0, 1):
            q = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge").cumsum(ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(q, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(q, np.arange(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


class Face:
    """틀의 한 칸. a = 칸 가운데에서 잰 가로(스터드, 보는 사람 오른쪽이 +), y = 몸에서의 높이."""

    def __init__(self, B, f, seed):
        self.B, self.f = B, f
        k, W, x0, h = B["kind"], B["wide"], B["x0"], B["half"]
        side = f in "RL"
        if f in "UD":
            px, py, pw, ph = B["cols"]["F"], B["up"] if f == "U" else B["dn"], W, 64
        else:
            px, py, pw, ph = B["cols"][f], 74 if k == "torso" else 355, 64 if side else W, 128
        self.rect = (px, py, pw, ph)
        u, v = np.meshgrid((np.arange(pw * S) + .5) / S, (np.arange(ph * S) + .5) / S)
        hw = .5 if side else h
        self.a = a = ((u / pw) * 2 - 1) * hw
        self.hw = hw
        r, ys = ROWS[k]
        if f in "UD":
            y = np.full_like(a, ys[0] if f == "U" else ys[-1])
            z = (-(v / 64 * 2 - 1) if f == "U" else (v / 64 * 2 - 1)) * .5
            P = (x0 - a, y, z)
            self.b = z
        else:
            y = np.interp(v + py, r, ys)
            P = {"F": (x0 - a, y, np.full_like(a, -.5)), "B": (x0 + a, y, np.full_like(a, .5)),
                 "R": (np.full_like(a, x0 + h), y, -a), "L": (np.full_like(a, x0 - h), y, a)}[f]
        self.y, self.row = y, v + py
        self.P = np.stack(P, -1).astype(np.float32)
        self.H = np.zeros_like(a, np.float32)          # 높이 (스터드)
        self.C = np.zeros((*a.shape, 3), np.float32)
        self.gloss = np.zeros_like(a, np.float32)
        self.edge = np.minimum(hw - np.abs(a), np.minimum(.5 - np.abs(self.b), 9) if f in "UD" else 9)

    # ── 바탕 ──
    def fabric(self, col, seed, dust=1.0, mask=None):
        P, c = self.P, rgb(col)
        big, mid = noise(P, 1.15, 4, seed), noise(P, 3.0, 4, seed + 1)
        t = ss(.55 * big + .45 * mid, .34, .66)
        C = c * (.80 + .42 * t)[..., None]
        fade = ss(noise(P, .9, 5, seed + 2), .50, .74)                        # 햇볕에 바랜 곳
        C = C + (C.mean(-1, keepdims=True) * 1.25 + .02 - C) * (fade * .30)[..., None]
        d = ss(noise(P, 1.35, 6, seed + 3, gain=.6), .53, .70) * ss(noise(P, .7, 2, seed + 4), .36, .62)      # 뭉친 흙먼지
        C = C + (rgb(DUST) * .98 - C) * (d * .34 * dust)[..., None]
        s = ss(noise(P, 2.1, 5, seed + 5, gain=.55), .615, .70) * ss(noise(P, .55, 2, seed + 6), .46, .62)    # 기름때 몇 군데
        C = C * (1 - .38 * s[..., None])
        tw = np.sin((P[..., 0] + P[..., 2] + P[..., 1] * .9) * 2 * np.pi * 30)       # 아주 옅은 능직 결
        C = C * (1 + .012 * tw + .035 * (noise(P, 26, 2, seed + 7) - .5))[..., None]
        self.put(C, mask)

    def leather(self, col, seed, mask=None, k=1.0):
        P, c = self.P, rgb(col)
        t = ss(.5 * noise(P, 1.9, 4, seed) + .5 * noise(P, 5.5, 3, seed + 1), .33, .67)
        C = c * (.76 + .46 * t)[..., None]
        C = C + (C.mean(-1, keepdims=True) - C) * .12
        scuff = ss(noise(P, 6.5, 4, seed + 2, stretch=(1, .45, 1)), .60, .72) * ss(noise(P, 1.2, 2, seed + 3), .42, .62)
        C = C + (c * 1.55 + .05 - C) * (scuff * .30 * k)[..., None]
        C = C * (1 + .05 * (noise(P, 21, 2, seed + 4) - .5))[..., None]
        self.put(C, mask)
        self.gloss = np.where(mask > .5, .5, self.gloss) if mask is not None else np.full_like(self.gloss, .5)

    def put(self, C, m):
        self.C = C if m is None else self.C + (C - self.C) * m[..., None]

    def tint(self, col, m):
        self.C = self.C + (rgb(col) - self.C) * np.clip(m, 0, 1)[..., None]

    def mul(self, k, m):
        self.C = self.C * (1 + (k - 1) * np.clip(m, 0, 1))[..., None]

    # ── 높이 ──
    def raise_(self, d, h, bevel=.022):
        """거리 d 안쪽을 h 만큼 올림 + 가장자리 바로 바깥에 그늘."""
        m = ss(-d, 0, bevel)
        self.H += h * m
        self.mul(.70, ss(-d, -.045, -.004) * ss(d, -.004, .004) * .9)
        return ss(-d, -.004, .004)

    def seam(self, d, stitch=None, w=.010, depth=.010):
        """선(거리 d=0)을 따라 파인 이음새. stitch = 선을 따라가는 좌표 → 바느질 땀."""
        self.H -= depth * np.exp(-(d / w) ** 2)
        self.mul(.72, np.exp(-(d / (w * 1.1)) ** 2) * .7)
        if stitch is not None:
            for s in (-1,):
                line = np.exp(-(((d - s * .035) / .0075) ** 2)) * ss(np.sin(stitch * 2 * np.pi * 13), -.35, .15)
                self.C = self.C + (self.C * 1.5 + .05 - self.C) * (line * .55)[..., None]

    def creases(self, amt, seed, tilt=.35):
        """주름: 비스듬한 접힘 몇 줄. amt = 자리마다의 세기(0~1)."""
        P = self.P
        q = np.stack([P[..., 0] * .55, P[..., 1] + tilt * (P[..., 0] - P[..., 2]) * .55, P[..., 2] * .55], -1)
        w = noise(P, 1.6, 2, seed + 1) * .55
        n = noise(np.stack([q[..., 0], q[..., 1] + w, q[..., 2]], -1), 3.1, 2, seed, stretch=(.55, 1.5, .55))
        r = 1 - np.abs(n - .5) * 2
        self.H += .050 * amt * ss(r, .72, 1.0) - .010 * amt

    # ── 마무리 ──
    def wear(self, seed, k=1.0):
        """네모 모서리의 닳음: 고르지 않게 끊김."""
        if self.f in "UD" and self.B["kind"] != "torso":
            e = self.edge
        else:
            e = self.edge
        n = noise(self.P, 4.2, 4, seed)
        m = ss(.105 * n - .012 - e, -.010, .022) * ss(noise(self.P, 2.3, 4, seed + 1), .44, .62)
        self.C = self.C + (self.C * 1.45 + .035 - self.C) * (m * .42 * k)[..., None]

    def bake(self):
        """높이 → 명암. 빛은 앞 위 왼쪽에서."""
        ry = np.gradient(self.y, axis=0) if self.f not in "UD" else np.full_like(self.y, -1 / 64 / S)
        gx = np.gradient(self.H, axis=1) / (self.a[0, 1] - self.a[0, 0])
        gy = np.gradient(self.H, axis=0) / np.where(np.abs(ry) < 1e-6, -1e-6, ry)
        n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        L = np.array([-.32, .62, .72]); L = L / np.linalg.norm(L)
        lam = n @ L / L[2]
        sh = np.clip(1 + (lam - 1) * .62, .52, 1.42)
        h = np.array([L[0], L[1], L[2] + 1]); h /= np.linalg.norm(h)
        spec = np.clip(n @ h, 0, 1) ** 28 - (h[2] ** 28)
        bl = blur(self.H, 2 * S)                                                  # 오목한 곳 그늘
        cav = np.clip((bl - self.H) * 9, 0, .28)
        self.C = np.clip(self.C * (sh * (1 - cav))[..., None] + (np.clip(spec, 0, 1) * self.gloss * .16)[..., None], 0, 1)


# ───────── 옷 ─────────
BELT_T, BELT_B = -.588, -.760            # 허리띠: 아래 몸통 윗부분 (틀 170~184째 줄)


def torso(F):
    a, y, f = F.a, F.y, F.f
    F.fabric(JACKET, 10)
    side = f in "FBRL"
    if side:
        low = ss(-y, .05, .50) * ss(y, -.60, -.50)                                # 허리띠 위로 부푼 옷감
        pit = ss(y, .25, .85) * (ss(np.abs(a), F.hw * .45, F.hw) if f in "FB" else .55)
        F.creases(.10 + .75 * low + .45 * pit, 40, .55 if f in "FB" else .2)
        F.mul(.74, ss(y, .35, 1.0) * (.75 if f in "RL" else 0))                   # 겨드랑이 그늘
    if f == "F":
        d = box(a, y, 0, .20, .165, 1.62, .012)                                   # 앞섶
        F.raise_(d, .016, .012)
        for s in (-1, 1):
            F.seam(np.abs(a - s * .062), y, .005, .004)
        for q in (.86, .52, .18, -.16, -.47):                                     # 단추
            r = np.hypot(a, y - q)
            F.raise_(r - .030, .014, .016)
            F.tint("23272e", ss(-(r - .030), -.004, .004) * .8)
            F.mul(.4, ss(-(r - .009), -.003, .003) * .6)
        for s in (-1, 1):                                                         # 가슴 주머니 둘 + 덮개
            px = .47 * s
            d = box(a, y, px, .405, .44, .44, .045)
            F.raise_(d, .020, .020); F.seam(d + .030, a + y, .005, .003)
            F.mul(.80, ss(-d, -.004, .004) * ss(y, .36, .54) * .8)                # 덮개 밑 그늘
            F.mul(.88, ss(-d, -.004, .004) * ss(-y, -.24, -.18) * .8)
            d2 = box(a, y + .012 * np.cos(a * 9), px, .610, .49, .155, .030)
            F.raise_(d2, .030, .020); F.seam(d2 + .026, a + y, .005, .003)
            r = np.hypot(a - px, y - .575)
            F.raise_(r - .026, .012, .014); F.tint("23272e", ss(-(r - .026), -.004, .004) * .8)
    if f == "B":
        F.seam(y - .748 + .02 * np.abs(a), a, .010, .012)                         # 등판 이음선
        for s in (-1, 1):
            F.seam(np.where(y < .74, a - s * .30, 9), None, .012, .010)           # 등 주름 두 줄
    if f in "RL":
        F.seam(np.where(y < 1.0, a, 9), y, .007, .008)
    if f == "U":                                                                 # 목둘레 깃
        d = oval(a, F.b, 0, 0, 1.12, .80, 2.6)
        F.raise_(d, .030, .05); F.seam(d + .05, None, .006, .005)
        d = oval(a, F.b, 0, 0, .84, .56, 2.4)
        F.mul(.42, ss(-d, -.02, .05)); F.H -= .03 * ss(-d, 0, .05)
        F.seam(np.abs(np.abs(a) - .80), F.b, .008, .008)
    F.wear(60)
    if side:
        F.seam(y + .462, a if f in "FB" else a + 3, .007, .007)                   # 밑단 바느질
        m = ss(-(y - BELT_T), -.004, .004)
        F.mul(.66, ss(-(y - BELT_T), -.050, 0) * (1 - m))                         # 허리띠 바로 위 그늘
    else:
        m = np.full_like(a, 1.0 if f == "D" else 0.0)
    if m.max() > 0:                                                               # 허리띠 아래 = 바지
        G = Face(F.B, f, 0); trousers_top(G); belt(G)
        F.C = F.C + (G.C - F.C) * m[..., None]
        F.H = F.H * (1 - m) + G.H * m
        F.gloss = F.gloss * (1 - m) + G.gloss * m


def trousers_top(F):
    F.fabric(PANTS, 20)
    if F.f == "F":
        F.seam(np.where(F.y < BELT_B, F.a - .035, 9), None, .008, .010)
    if F.f == "B":
        F.seam(np.where(F.y < BELT_B, F.a, 9), F.y, .008, .010)
    F.wear(62, .8)


def belt(F):
    if F.f in "UD":
        return
    a, y = F.a, F.y
    c, h = (BELT_T + BELT_B) / 2, BELT_T - BELT_B
    d = np.abs(y - c) - h / 2
    m = ss(-d, -.004, .004)
    F.mul(.62, ss(-d, -.05, 0) * (1 - m))
    F.leather(BELT, 70, m, 1.2)
    F.H = F.H * (1 - m) + (.030 * ss(-d, 0, .022)) * m
    for s in (-1, 1):                                                             # 가장자리 바느질
        e = y - c - s * (h / 2 - .028)
        line = np.exp(-((e / .006) ** 2)) * ss(np.sin(a * 2 * np.pi * 11), -.2, .3)
        F.C = F.C + (rgb("8a6f50") - F.C) * (line * .50)[..., None]
    loops = {"F": (-.60, .60), "B": (-.70, 0, .70), "R": (0,), "L": (0,)}[F.f]    # 허리띠 고리
    for q in loops:
        d2 = box(a, y, q, c, .085, h + .055, .012)
        k = F.raise_(d2, .016, .012)
        G = Face(F.B, F.f, 0); G.fabric(PANTS, 24)
        F.C = F.C + (G.C * .92 - F.C) * k[..., None]; F.gloss *= 1 - k
    if F.f == "F":                                                                # 쇠 버클
        d3 = box(a, y, 0, c, .27, h + .012, .022)
        k = F.raise_(d3, .030, .016)
        n = noise(F.P, 7, 4, 80)
        met = rgb(METAL) * (.66 + .62 * n)[..., None]
        met = met + (rgb("5b3a22") - met) * (ss(noise(F.P, 5, 4, 81), .54, .66) * .6)[..., None]
        F.C = F.C + (met - F.C) * k[..., None]; F.gloss = np.maximum(F.gloss, k)
        d4 = box(a, y, .005, c, .175, h - .068, .012)
        i = ss(-d4, -.004, .004); F.H -= .030 * i
        F.C = F.C + (rgb(BELT) * .75 - F.C) * i[..., None]; F.gloss *= 1 - .6 * i
        p = ss(-(box(a, y, .045, c, .15, .026, .010)), -.004, .004)
        F.C = F.C + (rgb(METAL) * .95 - F.C) * p[..., None]; F.H += .016 * p


GLOVE_T = -.420                          # 장갑이 시작하는 높이 (틀 450째 줄 언저리)


def arm(F):
    a, y, f = F.a, F.y, F.f
    F.fabric(JACKET, 10)
    if f in "UD":
        if f == "D":
            F.leather(GLOVE, 74)
            F.seam(np.abs(box(a, F.b, 0, 0, .74, .74, .12)), None, .010, .010)
        F.wear(64)
        return
    elbow = np.exp(-((y - .10) / .20) ** 2)
    cuff = ss(-y, .10, .36)
    F.creases(.14 + .80 * elbow + .55 * cuff, 44, .5)
    inner = (f == "L") == (F.B["x0"] > 0) and f in "RL"
    if inner:
        F.mul(.78, ss(y, .2, 1.0) * .7)
        F.seam(a, y, .007, .008)
    F.mul(.90, ss(y, .93, 1.02) * .5)
    F.wear(64)
    d = y - GLOVE_T + .012 * (noise(F.P, 3, 2, 90) - .5)
    m = ss(-d, -.004, .004)
    F.mul(.60, ss(-d, -.055, 0) * (1 - m))
    F.leather(GLOVE, 74, m)
    F.H = F.H * (1 - m) + .030 * ss(-d, 0, .025) * m
    F.H += .012 * np.exp(-((y - GLOVE_T + .030) / .020) ** 2)                      # 장갑 목 두툼한 단
    F.seam(y - GLOVE_T + .075, a, .006, .007)
    st = box(a * 0, y, 0, -.625, 9, .105, .01)                                    # 손목 조임띠
    k = F.raise_(st, .016, .016); F.mul(.78, k)
    if f == "B" or f == "F":
        F.seam(np.where(y < -.70, np.abs(a) - .25, 9), None, .008, .009)          # 손등 이음선
    G = ss(-y, .70, 1.0)
    F.mul(.86, G * .7)
    F.wear(66, .9)


BOOT_T = -2.284                          # 장화가 시작하는 높이 (틀 435째 줄)
KNEE = -1.900                            # 무릎이 접히는 자리 (주름)
PAD_Y, PAD_H, PAD_IN = -1.919, .68, .54  # 무릎대 = 허벅지·정강이 이음선(틀 418.5째 줄) 한가운데. 바깥 판·안쪽 판 높이.
                                         # 무릎을 굽히면 드러나는 둥근 끝면은 바로 옆 그림을 뒤집어 비춘다 (허벅지 쪽은 이음선에서 .21 까지).
                                         # 판의 위아래 테두리가 그 .21 안에 들면 무릎대가 두 개로 보이므로 반 높이를 .21 보다 크게 둘 것 (12-26 플레이에서 봄)


def leg(F):
    a, y, f = F.a, F.y, F.f
    F.fabric(PANTS, 20, 1.15)
    if f == "U":
        return
    if f == "D":
        F.C[:] = rgb(SOLE) * (.8 + .5 * noise(F.P, 5, 4, 91))[..., None]
        for q in np.arange(-.40, .41, .16):                                       # 밑창 홈
            F.H -= .02 * np.exp(-(((F.b - q) / .022) ** 2))
        F.tint(MUD, ss(noise(F.P, 2.4, 5, 92), .46, .74) * .40)
        return
    out = f in "RL" and (f == "R") == (F.B["x0"] > 0)
    knee = np.exp(-((y - KNEE) / .22) ** 2) * (1 if f == "B" else .55)
    stack = ss(-y, 2.02, 2.28)
    F.creases(.12 + .70 * knee + .60 * stack + .45 * ss(y, -1.25, -.85), 48, .45)
    F.mul(.70, ss(y, -1.25, -.80) * (.8 if f in "RL" and not out else .35))       # 가랑이 그늘
    if f in "RL":
        F.seam(a, y, .008, .009)
    F.wear(68)
    F.tint(MUD, ss(-y, 1.45, 2.30) * ss(noise(F.P, 1.6, 5, 93), .40, .70) * .34)   # 아래로 갈수록 흙먼지
    if f == "F":                                                                  # 무릎대: 큰 판 + 가운데 볼록한 판
        d = oval(a, y, 0, PAD_Y, .58, PAD_H, 6)
        k = F.raise_(d, .050, .045)
        G = Face(F.B, f, 0); G.leather(PAD, 78, None, .9)
        F.C = F.C + (G.C * .92 - F.C) * k[..., None]; F.gloss = F.gloss * (1 - k) + .8 * k
        F.seam(np.where(d < .01, d + .045, 9), a + y, .006, .006)
        d = oval(a, y, 0, PAD_Y, .38, PAD_IN, 6)
        F.raise_(d, .050, .050)
        F.C = F.C + (G.C * 1.30 - F.C) * (ss(-d, -.004, .004) * .8)[..., None]
        sc = ss(noise(F.P, 5, 5, 94, stretch=(1, 2.2, 1)), .56, .68) * k
        F.C = F.C + (rgb("77736a") - F.C) * (sc * .22)[..., None]                  # 긁힌 자국
        F.tint(MUD, ss(noise(F.P, 2.6, 5, 95), .52, .70) * k * .20)
    d = y - BOOT_T + .010 * (noise(F.P, 3, 2, 96) - .5)
    m = ss(-d, -.004, .004)
    F.mul(.58, ss(-d, -.055, 0) * (1 - m))
    F.leather(BOOT, 76, m, 1.1)
    F.H = F.H * (1 - m) + .034 * ss(-d, 0, .028) * m
    F.H += .014 * np.exp(-((y - BOOT_T + .034) / .024) ** 2)
    F.seam(y - BOOT_T + .092, a, .006, .008)
    w = noise(F.P, 2.6, 3, 97, stretch=(.6, 1.8, .6))                              # 발목 가죽 주름
    F.H += .020 * m * np.exp(-((y + 2.72) / .16) ** 2) * ss(1 - np.abs(w - .5) * 2, .70, 1)
    if f in "RL":
        F.seam(np.where(y < BOOT_T - .10, a - (.10 if f == "R" else -.10), 9), y, .008, .009)
    st = box(a * 0, y, 0, -2.86, 9, .085, .01)                                    # 발목 끈
    k = F.raise_(st, .018, .016); F.mul(.80, k)
    if out:
        d = box(a, y, 0, -2.86, .15, .115, .018)
        k = F.raise_(d, .020, .014) * (1 - ss(-(d + .030), -.004, .004))
        F.C = F.C + (rgb(METAL) * .72 - F.C) * k[..., None]; F.gloss = np.maximum(F.gloss, k)
    sm = ss(-(y + 3.125), -.006, .006)                                           # 밑창 띠
    F.C = F.C + (rgb(SOLE) * (.9 + .5 * noise(F.P, 8, 3, 98))[..., None] - F.C) * sm[..., None]
    F.gloss *= 1 - sm; F.H += .014 * sm
    F.wear(69, .9)
    F.tint(MUD, ss(-y, 2.55, 3.19) * ss(noise(F.P, 1.9, 6, 99, gain=.6), .42, .70) * .36)


PARTS = dict(shirt=[("torso", TORSO, torso), ("arm", ARM_R, arm), ("arm", ARM_L, arm)],
             pants=[("leg", LEG_R, leg), ("leg", LEG_L, leg)])


def _face(job):
    """한 칸 = 일꾼 하나. (몸통은 두 장이 똑같아서 한 번만 그림)"""
    k, i, f = job
    _, B, fn = PARTS[k][i]
    F = Face(B, f, 0)
    fn(F); F.bake()
    return k, i, F.rect, (F.C * 255 + .5).astype(np.uint8)


def finish(cells):
    im = np.zeros((559 * S, 585 * S, 3), np.uint8)
    for (x, y, w, h), C in cells:
        im[y * S:(y + h) * S, x * S:(x + w) * S] = C
    # 칸 밖으로 색을 번지게 (줄여 그릴 때 칸 가장자리에 검은 테가 안 생기게): 칸 사이 틈은 2칸 → 1칸씩
    for (x, y, w, h), _ in cells:
        x, y, w, h = x * S, y * S, w * S, h * S
        for q in range(1, S + 1):
            im[y - q, x:x + w] = im[y, x:x + w]; im[y + h - 1 + q, x:x + w] = im[y + h - 1, x:x + w]
        for q in range(1, S + 1):
            im[y - S:y + h + S, x - q] = im[y - S:y + h + S, x]; im[y - S:y + h + S, x + w - 1 + q] = im[y - S:y + h + S, x + w - 1]
    return Image.fromarray(im)


def build():
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(OUT, exist_ok=True)
    if S == 2: os.environ["WORKWEAR_FAST"] = "1"          # 일꾼들도 같은 배율로
    jobs = [(k, i, f) for k in PARTS for i in range(len(PARTS[k])) for f in "FBRLUD"]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(_face, jobs))
    body = [(r, c) for k, i, r, c in res if k == "shirt" and i == 0]
    for n, cells in (("Workwear_Shirt", body + [(r, c) for k, i, r, c in res if k == "shirt" and i]),
                     ("Workwear_Pants", body + [(r, c) for k, i, r, c in res if k == "pants"])):
        finish(cells).resize((1170, 1118), Image.LANCZOS).save(os.path.join(OUT, n + ".png"))


if __name__ == "__main__":
    build()
    print("ok", OUT)
