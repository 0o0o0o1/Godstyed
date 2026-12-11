# ⑦-2c 실사 스캔 균열 아틀라스 (Kit4) — ambientCG Asphalt026C (CC0) 스캔에서 균열 홈만 오려 알파 데칼로.
# 그린 선 없음: 균열 위치·폭·모양은 스캔 Displacement·AO 의 홈(고역 통과)에서, 색·노멀·거칠기는 스캔 그대로(색만 Town2 아스팔트 밝기로).
# 실행 (시스템 파이썬, cv2·scikit-image 필요; 내려받은 폴더 안 코드가 실행되지 않게 -E -P):
#   python -E -P D:/god/scripts/road_damage_scan_build.py
# 결과 exports/roaddmg/scan/: RoadDmg4_Color.png(RGBA) Normal Roughness (2048, 80 px/스터드), kit4_pieces.json, kit4_foot.lua, prev4_top.jpg
import json, math, os
import cv2
import numpy as np
from skimage.graph import route_through_array

SRC = "D:/god/exports/roaddmg/scan_dl/Asphalt026C_4K-JPG/Asphalt026C_4K-JPG_"
OUT = "D:/god/exports/roaddmg/scan/"
P = 160                 # 작업 px/스터드 (최종 2048 아틀라스는 80)
TILE_STUD = 14.0        # 스캔 한 장 = 14 스터드 (갈래 칸 ~0.85 스터드, 큰 금 폭 ~0.15; 원본 292 px/스터드라 늘림 없음)
ATLAS_STUD = 25.6
BASE = np.array([60, 60, 62], np.float32) / 255   # Town2 아스팔트 sRGB (Kit1~3 COLOR_GAIN 1.25 기준과 같은 밝기)
rng = np.random.default_rng(20261215)

# 아틀라스 칸 (스터드): 이름, x, y, w, h, 종류
PIECES = [
    ("RD_ScanL_A", 0.0, 0.0, 22.0, 3.0, "L"),
    ("RD_ScanL_B", 0.0, 3.0, 22.0, 3.0, "L"),
    ("RD_ScanL_C", 0.0, 6.0, 14.0, 3.0, "L"),
    ("RD_ScanL_D", 14.0, 6.0, 11.0, 3.0, "L"),
    ("RD_ScanG_A", 0.0, 9.0, 8.0, 7.0, "G"),
    ("RD_ScanG_B", 8.0, 9.0, 8.0, 7.0, "G"),
    ("RD_ScanG_C", 16.0, 9.0, 8.0, 7.0, "G"),
    ("RD_ScanG_D", 0.0, 16.0, 12.0, 9.0, "G"),
    ("RD_ScanL_E", 12.5, 16.0, 12.0, 3.0, "L"),
    ("RD_ScanL_F", 12.5, 19.0, 12.0, 3.0, "L"),
    ("RD_ScanL_G", 12.5, 22.0, 12.0, 3.0, "L"),
]


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def load():
    T = int(TILE_STUD * P)
    def ld(n, flag):
        im = cv2.imread(SRC + n, flag)
        return cv2.resize(im, (T, T), interpolation=cv2.INTER_AREA)
    col = ld("Color.jpg", cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255
    nor = ld("NormalGL.jpg", cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255
    rou = ld("Roughness.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    dis = ld("Displacement.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    ao = ld("AmbientOcclusion.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    t3 = lambda a: np.tile(a, (3, 3, 1)) if a.ndim == 3 else np.tile(a, (3, 3))
    col, nor, rou, dis, ao = map(t3, (col, nor, rou, dis, ao))
    # 홈 깊이: 주변(흐림)보다 낮은 만큼 (높이 60% + AO 40%)
    g = np.clip(cv2.GaussianBlur(dis, (0, 0), 12) - dis, 0, None) * 0.6 + np.clip(cv2.GaussianBlur(ao, (0, 0), 12) - ao, 0, None) * 0.4
    g = cv2.GaussianBlur(g, (0, 0), 1.4)
    L = col.mean(2)
    Lrel = np.clip(L / (cv2.GaussianBlur(L, (0, 0), 40) + 1e-4), 0.2, 1.35)
    c = slice(T, 2 * T)
    return col[c, c], nor[c, c], rou[c, c], g[c, c], Lrel[c, c]


# 스캔 한 장은 10 스터드마다 되풀이 → 기울여(atan 1/2, 1/3 방향) 뽑으면 되풀이 간격 22~32 스터드라 긴 금에도 같은 모양이 안 보임
ANGLES = [math.atan2(1, 2), -math.atan2(1, 2), math.atan2(1, 3), -math.atan2(1, 3), math.atan2(2, 1) - math.pi / 2 + math.atan2(1, 2)]


def sample(arr, cx, cy, th, W, H, interp=cv2.INTER_LINEAR):
    u = np.arange(W, dtype=np.float32)[None, :] - W / 2
    v = np.arange(H, dtype=np.float32)[:, None] - H / 2
    c, s_ = math.cos(th), math.sin(th)
    T = arr.shape[0]
    mx = np.mod(cx * P + u * c - v * s_, T).astype(np.float32)
    my = np.mod(cy * P + u * s_ + v * c, T).astype(np.float32)
    return cv2.remap(arr, mx, my, interp, borderMode=cv2.BORDER_WRAP)


def rot_normal(n, th):
    # n: GL 노멀(0..1). 이미지 좌표(x 오른쪽, y 아래)로 바꿔 돌린 뒤 GL 로
    ix = n[:, :, 0] * 2 - 1; iy = -(n[:, :, 1] * 2 - 1); z = n[:, :, 2] * 2 - 1
    c, s_ = math.cos(th), math.sin(th)
    ox = ix * c + iy * s_; oy = -ix * s_ + iy * c
    return np.dstack([ox, -oy, z])


def network(g, lo, hi):
    low = (g > lo).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(low, 8)
    keep = np.zeros(n, bool)
    keep[np.unique(lab[g > hi])] = True
    keep[0] = False
    keep &= st[:, cv2.CC_STAT_AREA] > 300
    return keep[lab], lab


def long_piece(G, GN, lab_c, netm_c, lo, hi, w, h):
    W, H = int(w * P), int(h * P)
    yy = (np.arange(H)[:, None] - H / 2) / (H * 0.3)
    cost = 1.0 / (0.03 + GN) ** 2 * (1 + yy ** 4)
    def best_y(col):
        s = cv2.GaussianBlur(G[:, col:col + 6].mean(1)[:, None], (0, 0), 3)[:, 0]
        s = s * np.exp(-((np.arange(H) - H / 2) / (H * 0.22)) ** 2)
        return int(np.argmax(s))
    path, _ = route_through_array(cost, (best_y(2), 1), (best_y(W - 8), W - 2), fully_connected=True, geometric=True)
    pm = np.ones((H, W), np.uint8)
    for r, c in path:
        pm[r, c] = 0
    dist = cv2.distanceTransform(pm, cv2.DIST_L2, 5)
    # 길이 방향 위치 (끝으로 갈수록 가늘게: 문턱을 올림)
    xs = np.arange(W)[None, :] / P
    endf = sstep(np.minimum(xs, w - xs), 0.2, 2.2)
    f = 1 + 1.6 * (1 - endf)
    crackA = sstep(G, lo * f, hi * f)
    # 경로에 붙은 균열 덩어리 + 갈래 (멀수록 흐려짐)
    near = np.unique(lab_c[(dist < 10) & netm_c])
    conn = np.isin(lab_c, near[near > 0])
    w_d = np.where(dist < 22, 1.0, np.exp(-(dist - 22) / 55.0)) * (dist < 200)   # 갈래는 짧게 흐려짐 (원 금이 먼저 읽히게)
    A = crackA * conn * w_d
    A = np.maximum(A, crackA * (dist < 6))           # 경로 자체는 덩어리가 끊겨도 이어지게 (홈 값 그대로)
    halo = 0.3 * np.exp(-dist / 18.0) * (dist < 60) * endf
    return A, halo


def gator_piece(G, netm_c, lo, hi, w, h):
    W, H = int(w * P), int(h * P)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    e = np.sqrt(((xx - W / 2) / (W * 0.46)) ** 2 + ((yy - H / 2) / (H * 0.46)) ** 2)
    nz = cv2.resize(rng.random((7, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    blob = sstep(1.0 - (e + (nz - 0.5) * 0.45), 0.0, 0.35)
    A = sstep(G, lo, hi) * netm_c * blob
    return A, np.zeros_like(A)


def main():
    os.makedirs(OUT, exist_ok=True)
    col, nor, rou, g, Lrel = load()
    lo, hi = np.percentile(g, 78), np.percentile(g, 96)
    netm, _ = network(g, lo, hi)
    S = int(ATLAS_STUD * P)
    aC = np.zeros((S, S, 3), np.float32); aC[:] = BASE; aA = np.zeros((S, S), np.float32)
    aN = np.zeros((S, S, 3), np.float32); aN[:] = (0.5, 0.5, 1.0)
    aR = np.full((S, S), 0.9, np.float32)
    meta, foot = [], {}
    for pi, (name, px, py, w, h, kind) in enumerate(PIECES):
        W, H = int(w * P), int(h * P)
        th = ANGLES[pi % 4] + (math.pi if pi % 3 == 2 else 0)
        best = None
        for _ in range(30 if kind == "G" else 12):   # 균열이 넉넉한 자리 고르기
            cx, cy = rng.uniform(0, TILE_STUD), rng.uniform(0, TILE_STUD)
            sc_ = float(sample(netm.astype(np.float32), cx, cy, th, W, H)[H // 3:2 * H // 3, W // 6:5 * W // 6].mean())
            if best is None or sc_ > best[0]:
                best = (sc_, cx, cy)
        _, cx, cy = best
        G = sample(g, cx, cy, th, W, H)
        netm_c, lab_c = network(G, lo, hi)
        if kind == "L":
            A, halo = long_piece(G, np.clip(G / np.percentile(g, 99), 0, 1), lab_c, netm_c, lo, hi, w, h)
        else:
            A, halo = gator_piece(G, netm_c, lo, hi, w, h)
        # 칸 가장자리 0 (0.25 스터드)
        e = int(0.25 * P)
        bx = sstep(np.minimum(np.arange(W), W - 1 - np.arange(W)), 0, e)[None, :]
        by = sstep(np.minimum(np.arange(H), H - 1 - np.arange(H)), 0, e)[:, None]
        A = A * bx * by; halo = halo * bx * by
        Atot = np.clip(np.maximum(A, halo), 0, 1)
        lr = sample(Lrel, cx, cy, th, W, H)
        crack_col = BASE[None, None, :] * (lr * (1 - 0.7 * A))[:, :, None]          # 사진의 밝고 어두움 그대로 + 홈 조금 더 어둡게
        halo_col = BASE[None, None, :] * 0.72 * lr[:, :, None]
        wC = np.where(Atot > 1e-4, A / np.maximum(Atot, 1e-4), 0)[:, :, None]
        C = crack_col * wC + halo_col * (1 - wC)
        n = rot_normal(sample(nor, cx, cy, th, W, H), th)
        k = sstep(Atot, 0.0, 0.6)[:, :, None]
        n = n * k + np.array([0, 0, 1.0]) * (1 - k)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        X, Y = int(px * P), int(py * P)
        aC[Y:Y + H, X:X + W] = C; aA[Y:Y + H, X:X + W] = Atot
        aN[Y:Y + H, X:X + W] = n * 0.5 + 0.5
        aR[Y:Y + H, X:X + W] = np.clip(sample(rou, cx, cy, th, W, H) * 0.9 + 0.1 * A, 0, 1)
        # FOOT: 알파 있는 1.5 스터드 칸 (조각 가운데 원점, x 오른쪽, 이미지 위쪽 = Blender +y = Roblox 지역 +Z)
        Gc = 1.5; cells = set()
        ys, xs = np.where(Atot > 0.12)
        for cxp, cyp in set(zip((xs // (P // 4)).tolist(), (ys // (P // 4)).tolist())):
            sx = (cxp + 0.5) * 0.25 - w / 2; sy = h / 2 - (cyp + 0.5) * 0.25
            cells.add((math.floor(sx / Gc), math.floor(sy / Gc)))
        foot[name] = sorted(cells)
        meta.append({"name": name, "x": px, "y": py, "w": w, "h": h, "kind": kind, "cover": float((Atot > 0.12).mean())})
        print("PIECE", name, kind, "cover %.3f cells %d" % ((Atot > 0.12).mean(), len(cells)))
    T = 2048
    rgba = np.dstack([aC, aA])
    rgba = cv2.resize(rgba, (T, T), interpolation=cv2.INTER_AREA)
    a = rgba[:, :, 3:4]   # 알파 0 쪽 색은 아스팔트(aC 바탕) → 번짐 없음
    cv2.imwrite(OUT + "RoadDmg4_Color.png", (np.clip(rgba[:, :, [2, 1, 0, 3]], 0, 1) * 255 + 0.5).astype(np.uint8))
    nn = cv2.resize(aN, (T, T), interpolation=cv2.INTER_AREA)
    cv2.imwrite(OUT + "RoadDmg4_Normal.png", (np.clip(nn[:, :, ::-1], 0, 1) * 255 + 0.5).astype(np.uint8))
    rr = cv2.resize(aR, (T, T), interpolation=cv2.INTER_AREA)
    cv2.imwrite(OUT + "RoadDmg4_Roughness.png", (np.clip(rr, 0, 1) * 255 + 0.5).astype(np.uint8))
    json.dump({"atlas_stud": ATLAS_STUD, "pieces": meta}, open(OUT + "kit4_pieces.json", "w"), indent=1)
    lines = ["return {"]
    for name in foot:
        lines.append("\t%s = { %s }," % (name, ", ".join("{%g,%g}" % ((cx + 0.5) * 1.5, (cy + 0.5) * 1.5) for cx, cy in foot[name])))
    lines.append("}")
    open(OUT + "kit4_foot.lua", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    # 미리보기: 아스팔트 바탕(스캔 결) 위에 얹은 위에서 본 모습
    base = np.clip(BASE[None, None, :] * np.tile(Lrel, (3, 3))[:S, :S, None] ** 0.35, 0, 1)
    base = cv2.resize(base, (T, T), interpolation=cv2.INTER_AREA)
    comp = base * (1 - a) + rgba[:, :, :3] * a
    cv2.imwrite(OUT + "prev4_top.jpg", (np.clip(comp[:, :, ::-1] * 1.6, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("DONE")


if __name__ == "__main__":
    main()
