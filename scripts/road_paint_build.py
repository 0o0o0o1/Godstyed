# ⑦-4 닳은 차선·횡단보도 페인트 아틀라스 (Kit6) — ambientCG RoadLines001~005 (CC0, 사진 기반 PBRApproximated) 에서.
# 그린 모양 없음: 페인트 가장자리·끝·균열은 사진(Opacity/밝기)에서, 닳아 빠지는 자리는 아스팔트 스캔 Asphalt026C 의
# 골재 높이 순서(높은 돌 위 페인트부터 벗겨짐)로, 어디가 많이 닳는지(끝·모서리·변형별 정도)만 수치로 정함.
# 실행 (내려받은 폴더 안 코드가 실행되지 않게 -E -P):
#   python -E -P D:/god/scripts/road_paint_build.py
# 결과 exports/roadpaint/: RoadPaint_Color.png(RGBA, 알파 = 페인트) Normal(GL) Roughness (1024, 40 px/스터드), kit6_pieces.json, prev6_*.jpg
# 이음매: 긴 선 가운데 칸(Mid)·끝 칸(End)의 이어지는 끝 0.6 스터드는 모두 같은 '기준 칸' 값으로 섞여 아무 칸끼리 붙여도 이어짐
#         (003 선은 6 스터드 주기, 아스팔트·저주파도 12 스터드 주기로 샘플). 링(Ring, 5 스터드)도 같은 방식.
import json, math, os
import cv2
import numpy as np

SRC = "D:/god/exports/roadpaint/src_dl/"
ASP = "D:/god/exports/roaddmg/scan_dl/Asphalt026C_4K-JPG/Asphalt026C_4K-JPG_"
OUT = "D:/god/exports/roadpaint/"
PW = 80                    # 작업 px/스터드 (최종 1024 아틀라스는 40)
ATLAS_STUD = 25.6
N = int(round(ATLAS_STUD * PW))
rng = np.random.default_rng(20261216)


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rd(p, gray=False):
    im = cv2.imread(p, cv2.IMREAD_GRAYSCALE if gray else cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit("못 읽음 " + p)
    if not gray:
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return im.astype(np.float32) / 255.0


def gblur_wrap(im, sig):
    pd = int(sig * 3.5) + 1
    big = np.pad(im, ((pd, pd), (pd, pd)), mode="wrap")
    return cv2.GaussianBlur(big, (0, 0), sig)[pd:-pd, pd:-pd]


def lum(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def eq(x):
    r = np.argsort(np.argsort(x.ravel()))
    return (r / (r.size - 1)).reshape(x.shape).astype(np.float32)


def remap(img, mx, my, wrap=True):
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_CONSTANT, borderValue=0)


def rl(i, m, gray=False):
    return rd(f"{SRC}RoadLines00{i}/RoadLines00{i}_2K-JPG_{m}.jpg", gray)


# ---------- 원본 ----------
L3 = {"a": rl(3, "Opacity", True), "c": rl(3, "Color"), "n": rl(3, "NormalGL"), "r": rl(3, "Roughness", True)}
L4 = {"a": rl(4, "Opacity", True), "c": rl(4, "Color"), "n": rl(4, "NormalGL"), "r": rl(4, "Roughness", True)}
L3_CX, L3_W = 262.5, 203.0
L4_CX, L4_W = 265.5, 211.0

# 아스팔트 골재 높이 (등화) — 굵은/가는 두 배율로 씀. 1024 로 줄여 둠 (4 스터드 이하 배율에선 충분)
asp_d = cv2.resize(rd(ASP + "Displacement.jpg", True), (2048, 2048), interpolation=cv2.INTER_AREA)
ASP_H = eq(asp_d)
asp_c = cv2.resize(lum(rd(ASP + "Color.jpg")), (512, 512), interpolation=cv2.INTER_AREA)
LF = gblur_wrap(asp_c, 38)
LF = (LF - LF.mean()) / (LF.std() + 1e-6)
LF = np.clip(LF / 2.2, -1, 1).astype(np.float32)             # 부드러운 -1..1 장 (주기 512)
DIRT = gblur_wrap(asp_c, 9)
DIRT = eq(DIRT)


def blocks():
    """002(Opacity 있음) 5개 + 001(밝기에서 알파) 3개 블록 → 세로(길이 = 행)로 돌린 {a,c,n,r,bw,bl,m}."""
    out = []
    a2 = rl(2, "Opacity", True); c2 = rl(2, "Color"); n2 = rl(2, "NormalGL"); r2 = rl(2, "Roughness", True)
    for x0, x1 in [(0, 340), (370, 720), (780, 1140), (1220, 1610), (1680, 2048)]:
        sub = a2[:, x0:x1]
        ys, xs = np.where(sub > 0.5)
        bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        out.append(("002", a2[:, x0:x1], c2[:, x0:x1], n2[:, x0:x1], r2[:, x0:x1], (bx0, bx1, by0, by1)))
    c1 = rl(1, "Color"); n1 = rl(1, "NormalGL"); r1 = rl(1, "Roughness", True)
    l1 = lum(c1)
    for x0, x1, (bx0, bx1, by0, by1) in [(0, 700, (106, 594, 69, 313)), (700, 1380, (94, 587, 75, 319)), (1380, 2048, (85, 591, 76, 316))]:
        sl = l1[:, x0:x1]
        inside = sl[by0 + 15:by1 - 15, bx0 + 15:bx1 - 15]
        outside = np.concatenate([sl[:max(by0 - 20, 1)].ravel(), sl[by1 + 20:].ravel()])
        t = (np.median(inside) + np.median(outside)) / 2
        a = sstep(sl, t - 0.05, t + 0.05)
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        _, lab = cv2.connectedComponents((a > 0.5).astype(np.uint8))
        cnt = np.bincount(lab.ravel()); cnt[0] = 0
        keep = lab == int(cnt.argmax())
        a = a * cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.5)
        out.append(("001", a, c1[:, x0:x1], n1[:, x0:x1], r1[:, x0:x1], (bx0, bx1, by0, by1)))
    res = []
    for src, a, c, n, r, (bx0, bx1, by0, by1) in out:
        # 블록 길이 방향(x)을 행으로: 시계 반대 90° 돌림. 노멀 (nx, ny) → (-ny, nx)
        rot = lambda im: np.ascontiguousarray(np.rot90(im, 1))
        nn = n * 2 - 1
        nr = np.stack([-nn[..., 1], nn[..., 0], nn[..., 2]], -1)
        H, W = a.shape
        # 돌린 뒤 bbox: 행 = W-1-x, 열 = y
        res.append({"src": src, "a": rot(a), "c": rot(c), "n": rot(nr), "r": rot(r),
                    "bb": (by0, by1, W - bx1, W - bx0)})   # (열0, 열1, 행0, 행1)
    return res


BL = blocks()

# ---------- 칸 ----------
# kind: Mid(긴 선 가운데, 12, 이음 양끝) End(끝 칸, 위쪽 = 선 끝, 아래 이음) Dash10 Dash5 Cross(2×8) Ring(5, 이음 양끝)
PIECES = []


def add(name, x, y, w, h, kind, **kw):
    PIECES.append(dict(name=name, x=x, y=y, w=w, h=h, kind=kind, **kw))


MID_W = [0.10, 0.20, 0.30, 0.42, 0.55, 0.16, 0.36, 0.25]
for i, wv in enumerate(MID_W):
    add(f"RP_Mid_{chr(65 + i)}", i * 1.1, 0.0, 1.0, 12.0, "Mid", wear=wv)
# 끝 칸: EndS = 선 시작(위 = 선 끝, 아래 이음), EndE = 선 마지막(아래 = 선 끝, 위 이음). 돌리지 않고 놓음 (이음 무늬가 맞게)
for i, (nm, wv, bi) in enumerate([("EndS_A", 0.35, 0), ("EndS_B", 0.5, 5), ("EndS_C", 0.5, 6),
                                  ("EndE_A", 0.4, 7), ("EndE_B", 0.55, 1), ("EndE_C", 0.3, 5)]):
    add(f"RP_{nm}", 8.8 + i * 1.1, 0.0, 1.0, 12.0, "End", wear=wv, block=bi, side="S" if "EndS" in nm else "E")
CROSS_W = [0.10, 0.16, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62]     # 0~2 약, 3~5 중, 6~7 바퀴 자리
CROSS_B = [0, 5, 1, 6, 2, 7, 3, 4]                                 # 블록: 002 3·4 는 균열 많음 → 무거운 칸
for i, wv in enumerate(CROSS_W):
    add(f"RP_Cross_{chr(65 + i)}", 15.5 + (i % 4) * 2.5, (i // 4) * 9.4, 2.5, 9.2, "Cross", wear=wv, block=CROSS_B[i])
for i, wv in enumerate([0.12, 0.22, 0.34, 0.18, 0.46, 0.28]):
    add(f"RP_Ring_{chr(65 + i)}", 15.5 + i * 1.1, 18.9, 1.0, 5.0, "Ring", wear=wv)
for i, wv in enumerate([0.10, 0.18, 0.26, 0.36, 0.46, 0.14, 0.32, 0.22, 0.40, 0.52]):
    add(f"RP_Dash10_{chr(65 + i)}", i * 1.1, 12.3, 1.0, 11.0, "Dash10", wear=wv)
for i, wv in enumerate([0.12, 0.24, 0.36, 0.48]):
    add(f"RP_Dash5_{chr(65 + i)}", 11.0 + i * 1.1, 12.3, 1.0, 6.0, "Dash5", wear=wv)

PERIOD_LINE = 6.0      # 003 선 주기 (스터드) → 선 폭 0.595
LINE_PAINT_W = L3_W * PERIOD_LINE / 2048


def grid(w, h):
    Wc, Hc = int(round(w * PW)), int(round(h * PW))
    j, i = np.meshgrid(np.arange(Wc), np.arange(Hc))
    sx = (j + 0.5) / PW - w / 2          # 옆 (스터드, 가운데 0)
    sy = (i + 0.5) / PW                  # 위에서부터 (스터드)
    return sx.astype(np.float32), sy.astype(np.float32)


def asph_fields(sx, sy, period, oy, ox):
    """골재 높이 H (등화, 주기 period 의 1 배·1/4 배 두 겹) + 저주파 LF 두 장 + 때 장. oy/ox = 변형별 밀기."""
    def samp(img, tile, extra=0.0):
        s = img.shape[0] / tile
        return remap(img, (sx + ox + extra) * s, (sy + oy) * s)
    h = eq(0.72 * samp(ASP_H, period / 4.0) + 0.28 * samp(ASP_H, period, 0.37))
    lf1 = samp(LF, period, 0.0)
    lf2 = samp(LF, period, 5.3)
    dirt = samp(DIRT, period / 2.0, 1.7)
    return {"H": h, "LF1": lf1, "LF2": lf2, "D": dirt}


def strip(src, cx, sx, sy, period, oy=0.0, flip=1.0):
    s = 2048 / period
    mx = cx + flip * sx * s
    my = (sy + oy) * s
    a = remap(src["a"], mx, my, True)
    c = remap(src["c"], mx, my, True)
    n = remap(src["n"] * 2 - 1, mx, my, True)
    n[..., 0] *= flip
    r = remap(src["r"], mx, my, True)
    # 옆으로 벗어난 곳(원본 밖)은 0
    a *= ((mx > 2) & (mx < 509)).astype(np.float32)
    return a, c, n, r


def block_sample(b, sx, sy, paint_w, paint_l, y0):
    """블록 b 를 페인트 사각(가로 paint_w, 세로 paint_l, 위 y0)에 맞춰 늘려 샘플."""
    c0, c1, r0, r1 = b["bb"]
    bx = (c0 + c1) / 2
    sxp = (c1 - c0) / paint_w
    syp = (r1 - r0) / paint_l
    mx = bx + sx * sxp
    my = r0 + (sy - y0) * syp
    a = remap(b["a"], mx, my, False)
    c = remap(b["c"], mx, my, False)
    n = remap(b["n"], mx, my, False)
    r = remap(b["r"], mx, my, False)
    return a, c, n, r


def end_mask(b, sx, sy, paint_w, y_end, depth=1.3):
    """선 끝 모양: 블록 b 의 위 끝 1.3 스터드를 선 폭에 맞춰(같은 비율) 가져옴. y_end 위쪽은 0, 깊이 넘으면 1."""
    c0, c1, r0, r1 = b["bb"]
    s = (c1 - c0) / paint_w
    mx = (c0 + c1) / 2 + sx * s
    my = r0 + (sy - y_end) * s
    a = remap(b["a"], mx, my, False)
    d = sy - y_end
    return np.where(d < 0, 0.0, a * (1 - sstep(d, depth * 0.6, depth)) + sstep(d, depth * 0.6, depth)).astype(np.float32)


def patchy(base, f):
    """닳음을 덩어리로: 저주파가 높은 곳은 많이, 낮은 곳은 거의 멀쩡 (전체 고른 점무늬 피함)."""
    return 0.45 * base + 0.62 * (f["LF1"] + 0.1) * (0.7 + base)


def wear_keep(f, W, e=0.04):
    """W(0..1) 만큼 골재 높은 곳부터 페인트 빠짐. 엷어짐(반투명)은 따로."""
    T = 1.0 - np.clip(W, 0, 1)
    keep = sstep(T - f["H"], -e, e)
    fade = 1.0 - 0.38 * sstep(W, 0.15, 0.75) * sstep(f["LF2"], -0.4, 0.6)
    return keep, fade


def cell_fields(p, oy, ox, canon=False):
    """칸 하나의 원재료(페인트 알파·색·노멀·거칠기 + 닳음 W + 아스팔트 장)."""
    k = p["kind"]
    sx, sy = grid(p["w"], p["h"])
    out = {"sx": sx, "sy": sy}
    if k in ("Mid", "End", "Ring", "Dash10", "Dash5"):
        period = 5.0 if k == "Ring" else 12.0
        pl = 5.0 if k == "Ring" else PERIOD_LINE
        a, c, n, r = strip(L3, L3_CX, sx, sy, pl, 0.0)
        f = asph_fields(sx, sy, period, oy, ox)
        W = patchy(p["wear"], f)
        if k in ("Mid", "End", "Dash10", "Dash5") and not canon and rng.random() < 0.75:
            # 004(많이 닳은 실사 선) 구간을 섞음: 구간 길이 3~4.8, 플립 무작위
            L = min(rng.uniform(3.0, 4.8), p["h"] - 2.0)
            y0 = rng.uniform(0.8, p["h"] - L - 0.8)
            off = rng.uniform(0.3, PERIOD_LINE - L - 0.3)
            fl = 1.0 if rng.random() < 0.5 else -1.0
            a4, c4, n4, r4 = strip(L4, L4_CX, sx * (L4_W / L3_W), sy, PERIOD_LINE, off - y0, fl)
            m = sstep(sy, y0, y0 + 0.5) * (1 - sstep(sy, y0 + L - 0.5, y0 + L))
            a = a * (1 - m) + a4 * m; c = c * (1 - m[..., None]) + c4 * m[..., None]
            n = n * (1 - m[..., None]) + n4 * m[..., None]; r = r * (1 - m) + r4 * m
        out.update(a=a, c=c, n=n, r=r, W=W, f=f, pw=LINE_PAINT_W if k != "Ring" else L3_W * 5.0 / 2048)
        return out
    # Cross
    b = BL[p["block"]]
    pw, pl = 2.0, 8.0
    y0 = (p["h"] - pl) / 2
    fl = -1.0 if (p["block"] % 2) else 1.0
    a, c, n, r = block_sample(b, sx * fl, sy, pw, pl, y0)
    n = n.copy(); n[..., 0] *= fl
    f = asph_fields(sx, sy, 12.0, oy, ox)
    d_end = np.minimum(sy - y0, y0 + pl - sy)
    d_side = pw / 2 - np.abs(sx)
    W = patchy(p["wear"], f) + 0.22 * (1 - sstep(d_end, 0.0, 1.4)) + 0.18 * (1 - sstep(d_end, 0, 1.0)) * (1 - sstep(d_side, 0, 0.5))
    out.update(a=a, c=c, n=n, r=r, W=W, f=f, pw=pw)
    return out


def blend(F, C, bnd):
    """F 를 기준 칸 C 쪽으로 bnd(0..1) 만큼."""
    for key in ("a", "W", "r"):
        F[key] = F[key] * (1 - bnd) + C[key] * bnd
    for key in ("c", "n"):
        F[key] = F[key] * (1 - bnd[..., None]) + C[key] * bnd[..., None]
    for key in ("H", "LF1", "LF2", "D"):
        F["f"][key] = F["f"][key] * (1 - bnd) + C["f"][key] * bnd


def render(p):
    k = p["kind"]
    oy, ox = rng.uniform(0, 12), rng.uniform(0, 12)
    F = cell_fields(p, oy, ox)
    sy, sx = F["sy"], F["sx"]
    hgt = p["h"]
    if k in ("Mid", "End", "Ring"):
        canon = dict(p); canon["wear"] = 0.2
        C = cell_fields(canon, 0.0, 0.0, canon=True)
        BAND = 1.6
        d_top, d_bot = sy, hgt - sy
        b_bot = 1 - sstep(d_bot, 0.12, BAND)
        b_top = 1 - sstep(d_top, 0.12, BAND)
        b_bot = 1 - sstep(d_bot, 0.12, BAND)
        if k == "End":
            (b_top if p["side"] == "S" else b_bot)[:] = 0
        blend(F, C, np.maximum(b_top, b_bot).astype(np.float32))
    a = F["a"]
    W = F["W"]
    pw = F["pw"]
    if k == "End":
        b = BL[p["block"]]
        y_end = 0.35
        if p["side"] == "S":
            a = a * end_mask(b, sx, sy, pw, y_end); dd = sy - y_end
        else:
            a = a * end_mask(b, -sx, hgt - sy, pw, y_end); dd = hgt - sy - y_end
        W = W + 0.35 * (1 - sstep(dd, 0.0, 2.5))
    if k in ("Dash10", "Dash5"):
        L = 10.0 if k == "Dash10" else 5.0
        y_top = (hgt - L) / 2
        bt, bb = BL[int(rng.integers(0, 8))], BL[int(rng.integers(0, 8))]
        a = a * end_mask(bt, sx, sy, pw, y_top)
        a = a * end_mask(bb, -sx, hgt - sy, pw, hgt - (y_top + L))
        d_end = np.minimum(sy - y_top, y_top + L - sy)
        W = W + 0.28 * (1 - sstep(d_end, 0.0, 1.5))
    keep, fade = wear_keep(F["f"], W)
    alpha = np.clip(a * keep * fade, 0, 1)
    # 색: 원본 페인트 밝기 (평균 0.84 로 맞춤) × 약간 누런 흰색 × 때 (저주파 때 + 벗겨진 둘레)
    L0 = lum(F["c"])
    m = alpha > 0.5
    mean = L0[m].mean() if m.any() else 0.8
    g = np.clip(L0 / max(mean, 1e-3) * 0.84, 0, 1)
    halo = cv2.GaussianBlur((1 - keep) * (a > 0.3), (0, 0), 0.12 * PW)
    dirt = np.clip(0.55 * sstep(F["f"]["D"], 0.35, 1.0) * (0.4 + 0.6 * sstep(W, 0.1, 0.7)) + 0.45 * halo, 0, 1)
    tint = np.array([1.0, 0.975, 0.92], np.float32)
    dcol = np.array([0.46, 0.43, 0.38], np.float32)
    col = g[..., None] * tint
    col = col * (1 - 0.42 * dirt[..., None]) + dcol * (0.42 * dirt[..., None]) * g[..., None]
    nrm = F["n"].copy()
    nrm[..., :2] *= 0.6
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-6
    rough = np.clip(F["r"] * 0.6 + 0.35 + 0.15 * dirt, 0, 1)
    return col, alpha, nrm, rough


def dilate_color(col, alpha):
    """알파 0 인 곳 색을 가까운 페인트 색으로 채움 (밉맵에서 검은 테 방지)."""
    w = (alpha > 0.02).astype(np.float32)
    out = col.copy(); done = w > 0
    for s in (2, 6, 18, 54):
        num = cv2.GaussianBlur(col * w[..., None], (0, 0), s); den = cv2.GaussianBlur(w, (0, 0), s)
        ok = (~done) & (den > 1e-4)
        out[ok] = num[ok] / den[ok][:, None]
        done |= ok
    out[~done] = 0.8
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    AC = np.zeros((N, N, 3), np.float32); AA = np.zeros((N, N), np.float32)
    AN = np.zeros((N, N, 3), np.float32); AN[..., 2] = 1
    AR = np.full((N, N), 0.9, np.float32)
    meta = []
    for p in PIECES:
        col, alpha, nrm, rough = render(p)
        x0, y0 = int(round(p["x"] * PW)), int(round(p["y"] * PW))
        h, w = alpha.shape
        assert x0 + w <= N and y0 + h <= N, p["name"]
        AC[y0:y0 + h, x0:x0 + w] = col; AA[y0:y0 + h, x0:x0 + w] = alpha
        AN[y0:y0 + h, x0:x0 + w] = nrm; AR[y0:y0 + h, x0:x0 + w] = rough
        k = p["kind"]
        if k == "Cross":
            paint = {"w": 2.0, "l": 8.0, "cy": 0.0}
        elif k in ("Mid", "Ring"):
            paint = {"w": LINE_PAINT_W if k == "Mid" else L3_W * 5.0 / 2048, "l": p["h"], "cy": 0.0}
        elif k == "End":
            paint = {"w": LINE_PAINT_W, "l": p["h"] - 0.35, "cy": -0.175 if p["side"] == "S" else 0.175}   # cy: 칸 가운데→페인트 가운데 (+ = 위 = Roblox +Z)
        else:
            L = 10.0 if k == "Dash10" else 5.0
            paint = {"w": LINE_PAINT_W, "l": L, "cy": 0.0}
        cov = float((alpha > 0.5).sum()) / max(float((cell_fields(p, 0, 0, True)["a"] > 0.5).sum()), 1)
        meta.append({"name": p["name"], "kind": k, "x": p["x"], "y": p["y"], "w": p["w"], "h": p["h"], "wear": p["wear"], "paint": paint, "keep": round(cov, 3)})
        print(p["name"], k, "남은 페인트", round(cov, 2))
    AC = dilate_color(AC, AA)
    S = 1024
    dn = lambda im: cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA)
    c8 = (np.clip(dn(AC), 0, 1) * 255 + 0.5).astype(np.uint8)
    a8 = (np.clip(dn(AA), 0, 1) * 255 + 0.5).astype(np.uint8)
    n8 = ((np.clip(dn(AN), -1, 1) * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)
    r8 = (np.clip(dn(AR), 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(OUT + "RoadPaint_Color.png", cv2.cvtColor(np.dstack([c8, a8]), cv2.COLOR_RGBA2BGRA))
    cv2.imwrite(OUT + "RoadPaint_Normal.png", cv2.cvtColor(n8, cv2.COLOR_RGB2BGR))
    cv2.imwrite(OUT + "RoadPaint_Roughness.png", r8)
    json.dump({"atlas_stud": ATLAS_STUD, "pieces": meta}, open(OUT + "kit6_pieces.json", "w"), ensure_ascii=False, indent=1)
    preview(c8, a8)


def preview(c8, a8):
    """아스팔트 위에 얹은 아틀라스 + 칸 이어 붙인 긴 선(이음매 확인)."""
    S = c8.shape[0]
    asp = cv2.resize(rd(ASP + "Color.jpg"), (S // 2, S // 2), interpolation=cv2.INTER_AREA)
    asp = np.tile(asp, (2, 2, 1)) * (60 / 255) / max(lum(asp).mean(), 1e-3)
    tw = lambda col, a, base: col * a[..., None] + base * (1 - a[..., None])
    white = np.array([238, 232, 214], np.float32) / 255
    img = tw(c8 / 255 * white, a8 / 255, asp)
    cv2.imwrite(OUT + "prev6_atlas.jpg", cv2.cvtColor((np.clip(img, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # 긴 선: End(뒤집음) + Mid 6개 + End, 노랑 두 줄 + 흰 줄
    P = 40
    def cell(name):
        m = next(q for q in json.load(open(OUT + "kit6_pieces.json"))["pieces"] if q["name"] == name)
        x0, y0, w, h = int(round(m["x"] * P)), int(round(m["y"] * P)), int(round(m["w"] * P)), int(round(m["h"] * P))
        return c8[y0:y0 + h, x0:x0 + w] / 255, a8[y0:y0 + h, x0:x0 + w] / 255
    seq = ["RP_EndS_B"] + [f"RP_Mid_{c}" for c in "DAHCFE"] + ["RP_EndE_A"]
    cols, als = [], []
    for nm in seq:
        c, a = cell(nm)
        cols.append(c); als.append(a)
    # 이어 붙이기 = 위→아래 (칸 아래 끝 → 다음 칸 위 끝)
    C = np.concatenate(cols, 0); A = np.concatenate(als, 0)
    Hh = C.shape[0]
    base = np.tile(asp, (Hh // asp.shape[0] + 1, 1, 1))[:Hh, :130]
    yel = np.array([214, 170, 60], np.float32) / 255
    out = base.copy()
    for x0, tint in ((0, yel), (40, yel), (80, white)):
        w = C.shape[1]
        out[:, x0:x0 + w] = tw(C * tint, A, out[:, x0:x0 + w])
    rot = np.rot90(out)   # 가로로 눕힘
    cv2.imwrite(OUT + "prev6_line.jpg", cv2.cvtColor((np.clip(rot, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("PREV ok")


if __name__ == "__main__":
    main()
