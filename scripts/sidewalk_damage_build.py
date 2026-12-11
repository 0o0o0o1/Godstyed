# ⑦-3b 판 맞춤 인도 손상 Kit5 아틀라스 — Town2 보도 MaterialVariant(PavingStones112) 판 격자에 맞춘 손상.
# 모든 조각은 타일 안 판 한 장 (i,j) 에 묶임 → 그 판 사진(SW_Color × 보도 파트 색)을 그대로 써서 둘레와 똑같이 보임.
#   C 판 균열 데칼 4 · M 빠진 판 데칼 4 · L 들린/어긋난 판 상자 4 (+ 밑 흙 데칼) · B 깨진 판 3~5 조각 4 (+ 밑 흙 데칼)
# 실행: python -E -P D:/god/scripts/sidewalk_damage_build.py   (cv2·scikit-image 필요, 약 10초)
# 입력: exports/sidewalk/SW_{Color,Normal,Roughness}.png (MaterialVariant 와 같은 그림 그대로 복사),
#       scan_dl/Asphalt026C (균열 홈 결), scan_dl/Ground091 (흙·모래)
# 결과 exports/sidewalk/dmg/: SWDmg_Color.png(RGBA) Normal Roughness (2048, 102.4 px/스터드 = 보도와 같은 해상도),
#       kit5_pieces.json (판·칸·UV 위치, Blender 스크립트가 읽음), prev5_top.jpg (타일 위 합성 미리보기)
# 좌표: 타일 (u,v) 스터드, u = 그림 열(오른쪽), v = 그림 행(아래). 보도 파트 위 월드 x = xmax − u, z = zmax − v (10 마다 되풀이).
import json, math, os
import cv2
import numpy as np
from skimage.graph import route_through_array

ROOT = "D:/god/exports/"
OUT = ROOT + "sidewalk/dmg/"
P = 102.4                      # px/스터드 (SW 타일 1024 px = 10 스터드)
S = 2048
PAD = 32                       # 타일 둘레 되풀이 여백 px (판 0 번 줄은 u<0 로 넘어감)
TINT = np.array([238, 232, 220], np.float32) / 255   # Town2 보도 파트 Color (MaterialVariant ColorMap 에 곱해짐)
# 줄눈 가운데 (SW_Color 에서 잰 값, mod 10). 판 (i,j) = U[i]..U[i+1], V[j]..V[j+1]
U = [-0.03, 1.815, 3.85, 5.89, 7.94, 9.97]
V = [-0.02, 1.97, 3.975, 5.975, 7.97, 9.98]
JW = 0.08                      # 줄눈 폭
rng = np.random.default_rng(20261216)

# 판 배정 (사진에 이미 금 간 판 (0,3)·(2,4) 은 뺌). 종류, 이름, i, j, 변형 수치
PIECES = [
    ("C", "SW_Crack_A", 1, 0, {"n": 1}), ("C", "SW_Crack_B", 3, 1, {"n": 2}),
    ("C", "SW_Crack_C", 0, 2, {"n": 1}), ("C", "SW_Crack_D", 4, 3, {"n": 2}),
    ("M", "SW_Miss_A", 2, 1, {}), ("M", "SW_Miss_B", 4, 0, {}),
    ("M", "SW_Miss_C", 1, 3, {}), ("M", "SW_Miss_D", 3, 4, {}),
    ("L", "SW_Lift_A", 0, 0, {"mode": "tilt", "edge": "+u", "rise": 0.26}),
    ("L", "SW_Lift_B", 2, 2, {"mode": "tilt", "edge": "-v", "rise": 0.16}),
    ("L", "SW_Lift_C", 3, 2, {"mode": "shift", "du": 0.14, "dv": -0.06, "rot": 3.5, "rise": 0.06}),
    ("L", "SW_Lift_D", 0, 1, {"mode": "shift", "du": -0.05, "dv": 0.16, "rot": -2.5, "rise": 0.09}),
    ("B", "SW_Break_A", 1, 1, {"n": 3}), ("B", "SW_Break_B", 4, 4, {"n": 4}),
    ("B", "SW_Break_C", 2, 3, {"n": 5}), ("B", "SW_Break_D", 1, 4, {"n": 4}),
]

# 아틀라스 칸 (px): 오른쪽 기둥 3×3 + 아래 6×3, 칸 320 px = 3.125 스터드
CELL = 320
CELLS = [(1088 + c * CELL, r * CELL) for r in range(3) for c in range(3)] + [(c * CELL, 1088 + r * CELL) for r in range(3) for c in range(6)]
SIDE_Y0, SIDE_H = 960, 64      # 옆면 띠 (x 1088..2048, y 960..1024 / 1024..1088), 0.625 스터드 높이


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rd(path, flag=cv2.IMREAD_COLOR):
    im = cv2.imread(path, flag)
    if im.ndim == 3:
        im = im[:, :, ::-1]
    return im.astype(np.float32) / 255


def tile_at(arr, u0, v0, W, H):
    """타일 (u0,v0) 스터드부터 W×H px 를 되풀이로 잘라 옴."""
    T = arr.shape[0]
    xs = (np.round(u0 * P).astype(int) + np.arange(W)) % T
    ys = (np.round(v0 * P).astype(int) + np.arange(H)) % T
    return arr[np.ix_(ys, xs)]


def height_normal(h, k):
    """높이(px 단위 비례) → GL 노멀 (x 오른쪽 = +u, 그림 위 = +G)."""
    h = h.astype(np.float32)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * k
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * k
    n = np.dstack([-gx, gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def wobble_line(p0, p1, amp, levels=6):
    """중간점 흔들기: 큰 굽음은 작게, 잔 떨림 — 사진 속 판 금처럼 거의 곧고 조금 꺾임. 좌표는 아무 단위."""
    pts = [np.array(p0, np.float64), np.array(p1, np.float64)]
    for _ in range(levels):
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
            q += [(a + b) / 2 + n * rng.normal(0, amp), b]
        pts = q; amp *= 0.5
    return np.array(pts)


def fracture(i, j, n):
    """판 (i,j) 안쪽을 흔들린 금 n-1 줄로 갈라 조각 n 개 (첫 금은 줄눈→줄눈, 다음부터는 줄눈→앞 금 T 자).
    조각 = 금(틈 폭 0.02~0.035) 뺀 연결 영역의 윤곽선 → 타일 (u,v) 다각형 목록."""
    K = 4 * P                                      # 4 배 촘촘히
    sh = JW / 2 + 0.008
    u0, u1, v0, v1 = U[i] + sh, U[i + 1] - sh, V[j] + sh, V[j + 1] - sh
    W, H = int((u1 - u0) * K), int((v1 - v0) * K)
    for _ in range(60):
        m = np.full((H, W), 255, np.uint8)
        lines = []
        def ept(k):
            t = rng.uniform(0.2, 0.8)
            return [(-2, t * H), (W + 1, t * H), (t * W, -2), (t * W, H + 1)][k]
        a, b = rng.choice(4, 2, replace=False)
        lines.append(wobble_line(ept(a), ept(b), 0.06 * K))
        while len(lines) < n - 1:
            base = lines[rng.integers(len(lines))]
            lines.append(wobble_line(ept(rng.integers(4)), base[rng.integers(len(base) // 5, 4 * len(base) // 5)], 0.06 * K))
        for pl in lines:
            cv2.polylines(m, [np.round(pl).astype(np.int32)], False, 0, int(rng.uniform(0.02, 0.035) * K), cv2.LINE_8)
        cnt, lab, st, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8), connectivity=4)
        areas = st[1:, cv2.CC_STAT_AREA] / K ** 2
        if cnt - 1 == n and areas.min() > 0.18:
            break
    polys = []
    for k in range(1, cnt):
        cs, _ = cv2.findContours((lab == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        c = cv2.approxPolyDP(c, 0.010 * K, True)[:, 0, :].astype(np.float64)
        polys.append([[round(u0 + (x + 0.5) / K, 4), round(v0 + (y + 0.5) / K, 4)] for x, y in c])
    print("  fracture", (i, j), "pieces", len(polys), "verts", [len(q) for q in polys])
    return polys


def main():
    os.makedirs(OUT, exist_ok=True)
    swC = rd(ROOT + "sidewalk/SW_Color.png") * TINT
    swN = rd(ROOT + "sidewalk/SW_Normal.png")
    swR = rd(ROOT + "sidewalk/SW_Roughness.png", cv2.IMREAD_GRAYSCALE)
    T = swC.shape[0]
    # 흙 (Ground091 한 장 = 8 스터드 → 102.4 px/스터드로)
    gs = int(8 * P)
    gd = "roaddmg/scan_dl/Ground091_2K-JPG/Ground091_2K-JPG_"
    grC = cv2.resize(rd(ROOT + gd + "Color.jpg"), (gs, gs), interpolation=cv2.INTER_AREA)
    grN = cv2.resize(rd(ROOT + gd + "NormalGL.jpg"), (gs, gs), interpolation=cv2.INTER_AREA)
    grR = cv2.resize(rd(ROOT + gd + "Roughness.jpg", cv2.IMREAD_GRAYSCALE), (gs, gs), interpolation=cv2.INTER_AREA)
    grA = cv2.resize(rd(ROOT + gd + "AmbientOcclusion.jpg", cv2.IMREAD_GRAYSCALE), (gs, gs), interpolation=cv2.INTER_AREA)
    # 흙 색: 모래 밝기 그대로 두면 판보다 밝음 → 판 그늘 밑 젖은 흙처럼 어둡고 조금 회색으로
    grey = grC.mean(2, keepdims=True)
    grC = (grC * 0.8 + grey * 0.2) * 0.78 * (0.55 + 0.45 * grA[:, :, None])
    # 균열 홈 결 (Asphalt026C 홈 = 흐림 − 높이), 판 균열 굵기 변화에 씀
    ad = "roaddmg/scan_dl/Asphalt026C_4K-JPG/Asphalt026C_4K-JPG_"
    dis = cv2.resize(rd(ROOT + ad + "Displacement.jpg", cv2.IMREAD_GRAYSCALE), (1434, 1434), interpolation=cv2.INTER_AREA)
    groove = np.clip(cv2.GaussianBlur(dis, (0, 0), 8) - dis, 0, None)
    groove /= np.percentile(groove, 99.5) + 1e-6

    aC = np.zeros((S, S, 3), np.float32); aC[:] = swC.mean((0, 1)); aA = np.zeros((S, S), np.float32)
    aN = np.zeros((S, S, 3), np.float32); aN[:] = (0.5, 0.5, 1.0); aR = np.full((S, S), 0.85, np.float32)
    # 1) 타일 (여백 PAD 되풀이) — 상자 윗면이 여기를 그대로 씀
    TT = T + 2 * PAD
    idx = (np.arange(TT) - PAD) % T
    aC[:TT, :TT] = swC[np.ix_(idx, idx)]; aA[:TT, :TT] = 1
    aN[:TT, :TT] = swN[np.ix_(idx, idx)]; aR[:TT, :TT] = swR[np.ix_(idx, idx)]
    # 2) 옆면 띠 2개: 판 안쪽 조각을 거울로 이어 붙인 콘크리트 (줄눈 없음), 아래로 갈수록 흙 때
    for k, (su, sv) in enumerate([(2.2, 2.5), (6.3, 6.6)]):
        patch = tile_at(swC, su, sv, int(1.4 * P), SIDE_H)
        strip = np.concatenate([patch, patch[:, ::-1]] * 4, axis=1)[:, :2048 - 1088]
        yy = (np.arange(SIDE_H) / SIDE_H)[:, None, None]
        # (2026-12-12 사용자 "옆면이 밝고 깨끗해 튐") → 땅에 묻혀 있던 면: 전체 어둡게, 세로 물때 줄, 위 가장자리만 살짝 밝은 깨진 날,
        # 아래로 갈수록 그늘(AO) + 흙이 덮음 (흙 섞임 문턱을 들쭉날쭉하게)
        Wd = strip.shape[1]
        r2 = np.random.default_rng(5150 + k)   # 전역 rng 를 쓰면 뒤 조각 모양이 바뀜 → 따로
        gtile = np.tile(grC, (1, 2, 1))[(np.arange(SIDE_H) + 40 * k) % gs][:, :Wd]
        streak = cv2.GaussianBlur(r2.random((1, Wd)).astype(np.float32), (0, 0), 3.0)
        streak = (streak - streak.min()) / (np.ptp(streak) + 1e-6)          # 세로 물때 줄 0..1
        blot = cv2.GaussianBlur(r2.random((SIDE_H, Wd)).astype(np.float32), (0, 0), 5.0)
        blot = (blot - blot.min()) / (np.ptp(blot) + 1e-6)
        edge = cv2.GaussianBlur(r2.random((1, Wd)).astype(np.float32), (0, 0), 6.0)
        edge = 0.35 + 0.4 * (edge - edge.min()) / (np.ptp(edge) + 1e-6)      # 흙 시작 높이 (위에서 35~75%)
        grey = strip.mean(2, keepdims=True)
        conc = (strip * 0.7 + grey * 0.3) * 0.62                                 # 회색 콘크리트 → 어둡게, 채도 낮춤
        conc *= (1 - 0.28 * streak[:, :, None] * sstep(yy, 0.05, 0.5))           # 위에서 흘러내린 물때
        conc *= (1 - 0.45 * sstep(yy, 0.15, 1.0))                                # 아래로 갈수록 그늘
        conc *= 1 + 0.18 * (1 - sstep(yy, 0.0, 0.08))                            # 위 가장자리 깨진 날만 살짝 밝게
        dirt = sstep(yy, edge[:, :, None] - 0.12 + 0.12 * blot[:, :, None], edge[:, :, None] + 0.25)
        strip = conc * (1 - 0.85 * dirt) + gtile * 0.75 * (0.7 + 0.3 * blot[:, :, None]) * 0.85 * dirt
        strip = np.clip(strip, 0, 1)
        y0 = SIDE_Y0 + k * SIDE_H
        aC[y0:y0 + SIDE_H, 1088:2048] = strip[:, :960]; aA[y0:y0 + SIDE_H, 1088:2048] = 1
        aR[y0:y0 + SIDE_H, 1088:2048] = 0.92

    meta = {"P": P, "S": S, "pad_px": PAD, "U": U, "V": V, "JW": JW, "side_y0": SIDE_Y0, "side_h": SIDE_H, "pieces": []}
    ci = 0
    prev_ops = []   # 미리보기용 (데칼만 타일 위에 합성)

    def cell_for(i, j, margin):
        """판 (i,j) 를 칸 하나에 담음: 칸 (x0,y0) px, 판 사각 u0..u1, v0..v1, 칸 안 판 원점 px."""
        nonlocal ci
        x0, y0 = CELLS[ci]; ci += 1
        u0, u1, v0, v1 = U[i] - margin, U[i + 1] + margin, V[j] - margin, V[j + 1] + margin
        W, H = int(round((u1 - u0) * P)), int(round((v1 - v0) * P))
        assert W <= CELL and H <= CELL, (W, H)
        return x0, y0, u0, v0, W, H

    def put(x0, y0, C, A, N, R):
        H, W = A.shape
        aC[y0:y0 + H, x0:x0 + W] = C; aA[y0:y0 + H, x0:x0 + W] = A
        aN[y0:y0 + H, x0:x0 + W] = N; aR[y0:y0 + H, x0:x0 + W] = R

    def slab_dist(u0, v0, W, H, i, j):
        """칸 안 px 마다 판 (i,j) 줄눈 가운데 사각까지 부호 거리 (스터드, 안 = 음수)."""
        uu = u0 + (np.arange(W) + 0.5)[None, :] / P
        vv = v0 + (np.arange(H) + 0.5)[:, None] / P
        dx = np.maximum(U[i] - uu, uu - U[i + 1]); dy = np.maximum(V[j] - vv, vv - V[j + 1])
        out = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))
        return np.where((dx < 0) & (dy < 0), np.maximum(dx, dy), out), uu, vv

    for kind, name, i, j, prm in PIECES:
        rec = {"name": name, "kind": kind, "i": i, "j": j, "u0": U[i], "u1": U[i + 1], "v0": V[j], "v1": V[j + 1], "prm": prm}
        if kind == "C":
            # 판 균열: 줄눈 → 줄눈 한두 줄, 갈래 거의 없음. 사진 속 금(판 (2,4) 대각) 처럼 폭 0.03~0.05, 아주 어둡게
            x0, y0, u0, v0, W, H = cell_for(i, j, 0.0)
            sd, uu, vv = slab_dist(u0, v0, W, H, i, j)
            inside = sd < -JW / 2
            gy0, gx0 = rng.integers(0, groove.shape[0] - H), rng.integers(0, groove.shape[1] - W)
            G = groove[gy0:gy0 + H, gx0:gx0 + W]
            core = np.zeros((H, W), np.float32)
            e = JW / 2 * P + 1
            def edge_pt(k):
                t = rng.uniform(0.15, 0.85)
                return [(e, t * H), (W - 1 - e, t * H), (t * W, e), (t * W, H - 1 - e)][k]
            pairs = [(0, 1), (2, 3)] if prm["n"] == 2 else [tuple(rng.choice(4, 2, replace=False))]
            first = None
            for a, b in pairs:
                # 줄눈 → 줄눈: 중간점 흔들기(큰 굽음 작게, 잔 떨림) — 사진 속 금처럼 거의 곧고 조금 꺾임
                pts = [np.array(edge_pt(a), np.float64), np.array(edge_pt(b), np.float64)]
                if first is not None:   # 둘째 금은 첫 금에서 갈라져 나옴 (T 자)
                    pts[1] = first[rng.integers(len(first) // 4, 3 * len(first) // 4)].copy()
                amp = 0.07 * P
                for lv in range(6):
                    q = [pts[0]]
                    for p0, p1 in zip(pts[:-1], pts[1:]):
                        dv_ = p1 - p0; nrm = np.array([-dv_[1], dv_[0]]) / (np.linalg.norm(dv_) + 1e-6)
                        q += [(p0 + p1) / 2 + nrm * rng.normal(0, amp), p1]
                    pts = q; amp *= 0.5
                pl = np.array(pts)
                pl[:, 0] = np.clip(pl[:, 0], e, W - 1 - e); pl[:, 1] = np.clip(pl[:, 1], e, H - 1 - e)
                if first is None: first = pl
                pm = np.full((H * 4, W * 4), 255, np.uint8)
                cv2.polylines(pm, [np.round(pl * 4).astype(np.int32)], False, 0, 1, cv2.LINE_8)
                d = cv2.resize(cv2.distanceTransform(pm, cv2.DIST_L2, 5), (W, H), interpolation=cv2.INTER_AREA) / 4
                # 폭: 반폭 0.6~1.5 px (0.012~0.03 스터드) — 아스팔트 스캔 홈 결로 굵어졌다 가늘어짐
                Gs = cv2.GaussianBlur(G, (0, 0), 5); Gs = Gs / (Gs.max() + 1e-6)
                wv = 0.6 + 0.9 * Gs
                core = np.maximum(core, sstep(wv - d, -0.7, 0.7) * (0.75 + 0.25 * Gs))
            core *= inside
            halo = cv2.GaussianBlur(core, (0, 0), 2.2) * 0.25 * inside
            A = np.clip(np.maximum(core, halo), 0, 1)
            under = tile_at(swC, u0, v0, W, H)
            w_ = np.where(A > 1e-4, core / np.maximum(A, 1e-4), 0)[:, :, None]
            C = under * (0.40 * w_ + 0.80 * (1 - w_))
            N = height_normal(-cv2.GaussianBlur(core, (0, 0), 0.8), 2.5) * 0.5 + 0.5
            R = np.clip(tile_at(swR, u0, v0, W, H) + 0.08 * core, 0, 1)
            put(x0, y0, C, A, N, R)
            rec["decal"] = {"x": x0, "y": y0, "w": W, "h": H, "u0": u0, "v0": v0}
            prev_ops.append((u0, v0, C, A))
        elif kind == "M":
            # 빠진 판: 판 자리 흙·모래 + 둘레(벽) 그늘 + 이웃 판 모서리 깨짐(밖으로 0~0.2)
            m = 0.32
            x0, y0, u0, v0, W, H = cell_for(i, j, m)
            sd, uu, vv = slab_dist(u0, v0, W, H, i, j)
            # 이웃 판 모서리 깨짐: 각진 조각 3~6개 (모서리에 더 많이), 밖으로 0.05~0.2 · 둘레 0.1~0.4
            chipm = np.zeros((H, W), np.uint8)
            for _ in range(rng.integers(3, 7)):
                side = rng.integers(4)
                t = rng.choice([rng.uniform(0.0, 0.18), rng.uniform(0.82, 1.0), rng.uniform(0.2, 0.8)], p=[0.35, 0.35, 0.3])
                L_ = rng.uniform(0.20, 0.60); D_ = rng.uniform(0.10, 0.30)
                n_ = rng.integers(3, 6)
                ts = np.sort(rng.uniform(-0.5, 0.5, n_)) * L_
                ds = rng.uniform(0.35, 1.0, n_) * D_
                us, vs = U[i + 1] - U[i], V[j + 1] - V[j]
                poly = []
                for tt, dd in [(-L_ / 2, -0.02)] + list(zip(ts, ds)) + [(L_ / 2, -0.02)]:
                    if side == 0: q = (U[i] - dd, V[j] + t * vs + tt)
                    elif side == 1: q = (U[i + 1] + dd, V[j] + t * vs + tt)
                    elif side == 2: q = (U[i] + t * us + tt, V[j] - dd)
                    else: q = (U[i] + t * us + tt, V[j + 1] + dd)
                    poly.append(((q[0] - u0) * P * 4, (q[1] - v0) * P * 4))
                big_ = np.zeros((H * 4, W * 4), np.uint8)
                cv2.fillPoly(big_, [np.round(np.array(poly)).astype(np.int32)], 255)
                chipm = np.maximum(chipm, cv2.resize(big_, (W, H), interpolation=cv2.INTER_AREA))
            chipd = cv2.distanceTransform((chipm < 128).astype(np.uint8), cv2.DIST_L2, 5) / P   # 깨진 자리 밖 거리
            chip = np.where(chipm >= 128, np.maximum(sd, 0) + 0.001, 0)
            hole_m = ((sd < 0) | (chipm >= 128)).astype(np.float32)
            sd = np.where(hole_m > 0, -cv2.distanceTransform(hole_m.astype(np.uint8), cv2.DIST_L2, 5) / P,
                          cv2.distanceTransform((1 - hole_m).astype(np.uint8), cv2.DIST_L2, 5) / P)
            chip = np.zeros_like(sd)
            hole = sd < chip
            hole_s = sstep(chip - sd, -0.008, 0.012)
            go = rng.integers(0, gs - W), rng.integers(0, gs - H)
            dC = grC[go[1]:go[1] + H, go[0]:go[0] + W]
            dN = grN[go[1]:go[1] + H, go[0]:go[0] + W]
            dR = grR[go[1]:go[1] + H, go[0]:go[0] + W]
            # 구멍 벽 그늘: 가장자리에서 0.35 안쪽까지 어둡게 (깊이 0.2 정도로 보이게)
            wall = sstep(-(sd - chip), 0.0, 0.35)
            C = dC * (0.50 + 0.50 * wall[:, :, None])
            # 깨진 모서리 테두리 (구멍 바로 밖 0.02~0.04): 갓 깨진 콘크리트는 밝고 거침
            rim = sstep(sd - chip, -0.002, 0.004) * (1 - sstep(sd - chip, 0.02, 0.05)) * (chip > 0.01)
            under = tile_at(swC, u0, v0, W, H)
            C = C * (1 - rim[:, :, None]) + under * 1.12 * rim[:, :, None]
            A = np.clip(np.maximum(hole_s, rim * 0.9), 0, 1)
            # 구멍 밖 0.1 그늘 (흙 튐·때)
            soot = sstep(-(sd - chip), -0.12, 0.0) * (1 - hole_s) * (1 - rim) * 0.25
            C = C * (1 - soot[:, :, None]) + under * 0.6 * soot[:, :, None]
            A = np.clip(A + soot, 0, 1)
            N = dN * hole_s[:, :, None] + np.array([0.5, 0.5, 1.0]) * (1 - hole_s[:, :, None])
            R = np.clip((0.6 + 0.4 * dR) * hole_s + tile_at(swR, u0, v0, W, H) * (1 - hole_s), 0, 1)
            put(x0, y0, C, A, N, R)
            rec["decal"] = {"x": x0, "y": y0, "w": W, "h": H, "u0": u0, "v0": v0}
            prev_ops.append((u0, v0, C, A))
        else:
            # L·B: 밑 흙 데칼 (판 사각 전부 + 0.14 밖으로 그늘) — 상자 사이 틈·들린 쪽 쐐기로 보임
            m = 0.18
            x0, y0, u0, v0, W, H = cell_for(i, j, m)
            sd, uu, vv = slab_dist(u0, v0, W, H, i, j)
            go = rng.integers(0, gs - W), rng.integers(0, gs - H)
            dC = grC[go[1]:go[1] + H, go[0]:go[0] + W] * 0.55
            A = sstep(-sd, -0.14, 0.02)
            inner = sstep(-sd, -0.01, 0.03)[:, :, None]
            under = tile_at(swC, u0, v0, W, H)
            C = dC * inner + under * 0.45 * (1 - inner)
            A = A * (0.55 + 0.45 * inner[:, :, 0])
            N = grN[go[1]:go[1] + H, go[0]:go[0] + W] * inner + np.array([0.5, 0.5, 1.0]) * (1 - inner)
            R = np.full((H, W), 0.95, np.float32)
            put(x0, y0, C, A, N, R)
            rec["skirt"] = {"x": x0, "y": y0, "w": W, "h": H, "u0": u0, "v0": v0}
            if kind == "B":
                rec["polys"] = fracture(i, j, prm["n"])
        meta["pieces"].append(rec)
        print("PIECE", name, kind, (i, j))

    # 저장
    cv2.imwrite(OUT + "SWDmg_Color.png", (np.clip(np.dstack([aC[:, :, ::-1], aA]), 0, 1) * 255 + 0.5).astype(np.uint8))
    cv2.imwrite(OUT + "SWDmg_Normal.png", (np.clip(aN[:, :, ::-1], 0, 1) * 255 + 0.5).astype(np.uint8))
    cv2.imwrite(OUT + "SWDmg_Roughness.png", (np.clip(aR, 0, 1) * 255 + 0.5).astype(np.uint8))
    json.dump(meta, open(OUT + "kit5_pieces.json", "w"), indent=1)
    # 미리보기: 타일 2×2 위에 데칼 합성 (위에서 본 그림, u 오른쪽·v 아래)
    big = np.tile(swC, (2, 2, 1)).copy()
    for u0, v0, C, A in prev_ops:
        for du in (0, 10):
            for dv in (0, 10):
                X, Y = int(round((u0 + du) * P)), int(round((v0 + dv) * P))
                if X < 0 or Y < 0 or X + C.shape[1] > big.shape[1] or Y + C.shape[0] > big.shape[0]:
                    continue
                a = A[:, :, None]
                big[Y:Y + C.shape[0], X:X + C.shape[1]] = big[Y:Y + C.shape[0], X:X + C.shape[1]] * (1 - a) + C * a
    cv2.imwrite(OUT + "prev5_top.jpg", (np.clip(big[:, :, ::-1], 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("DONE cells", ci)


if __name__ == "__main__":
    main()
