# 자세·움직임을 Studio 없이 바로 그려 보는 간단한 그림 (네모 몸 + 칼). 고치는 동안 빨리 보려는 것이고, 마지막 확인은 Studio 에서 한다.
#   render(sol, view, w, h) → RGB 배열.  view: side(왼쪽 옆, 원근 없음) / right(오른쪽 옆) / diag(앞 비스듬) / game(등 뒤, 시야각 70, 게임과 같은 자리) / top(위)
import numpy as np, cv2
from pose import fk, SIZE, V, unit, G, TIP, POMMEL

COL = {"Head": "e0b594", "RightHand": "f0a070", "LeftHand": "e0b594", "UpperTorso": "3d4a63", "LowerTorso": "2c3547", "RightUpperArm": "566a90", "LeftUpperArm": "3d4a63", "RightLowerArm": "f0c09c", "LeftLowerArm": "e0b594",
       "RightUpperLeg": "5e4a38", "RightLowerLeg": "5e4a38", "LeftUpperLeg": "a08a70", "LeftLowerLeg": "a08a70", "RightFoot": "26262b", "LeftFoot": "50505a"}
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
CAM = {"side": (V(-60, -.6, -1.6), V(0, -.6, -1.6), 0, 9.2), "right": (V(60, -.6, -1.6), V(0, -.6, -1.6), 0, 9.2), "top": (V(0, 60, -1.6), V(0, 0, -1.601), 0, 9.2),
       "diag": (V(-9.5, 3.4, -13), V(0, -.9, -1.2), 34, 0), "game": (V(0, 4.735, 12.07), V(0, 1.5, 0), 70, 0), "zoom": (V(0, 4.735, 12.07), V(0, 0, 0), 38, 0), "back": (V(-12, 1.5, 7), V(0, -.8, 0), 34, 0)}
IDX = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 5, 7, 6), (1, 0, 0)), ((0, 1, 5, 4), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (0, 0, -1)), ((1, 3, 7, 5), (0, 0, 1))]


def render(sol, view="side", w=420, h=400, trail=None, ground=True):
    pos, at, fov, orth = CAM[view]; f = unit(at - pos); r = unit(np.cross(f, V(0, 1, 0))); u = np.cross(r, f)
    S = h / orth if orth else (h / 2) / np.tan(np.radians(fov) / 2)
    def pj(p):
        q = np.asarray(p, float) - pos; d = q @ f; k = S if orth else S / np.maximum(d, .1)
        return np.stack([w / 2 + (q @ r) * k, h / 2 - (q @ u) * k], -1), d
    im = np.full((h, w, 3), 205, np.uint8); zb = np.full((h, w), 1e9); lt = unit(V(-.45, 1, -.55)); P, R = fk(sol)
    def poly(pts, col, n=None, edge=True, bias=0):
        q, d = pj(pts); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, (w, h))
        if x1 <= x0 or y1 <= y0: return
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, np.round(q * 16).astype(np.int32), 1, cv2.LINE_8, 4); m = m[y0:y1, x0:x1].astype(bool)
        N = np.cross(pts[1] - pts[0], pts[2] - pts[1]); X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))      # 픽셀마다 면까지 깊이
        if orth: o = pos + ((X - w / 2) / S)[..., None] * r + ((h / 2 - Y) / S)[..., None] * u; D = ((pts[0] - o) @ N) / (f @ N + 1e-9)
        else: ray = f + ((X - w / 2) / S)[..., None] * r + ((h / 2 - Y) / S)[..., None] * u; D = ((pts[0] - pos) @ N) / (ray @ N + 1e-9)
        ok = m & (D < zb[y0:y1, x0:x1] + bias) & (D > .1); s = .55 + .5 * max(0, np.dot(n, lt)) if n is not None else 1
        im[y0:y1, x0:x1][ok] = np.clip(col * s, 0, 255); zb[y0:y1, x0:x1][ok] = D[ok]
        if edge:
            e = np.zeros((h, w), np.uint8); cv2.polylines(e, [np.round(q * 16).astype(np.int32)], True, 1, 1, cv2.LINE_8, 4); e = e[y0:y1, x0:x1].astype(bool) & (D < zb[y0:y1, x0:x1] + .02); im[y0:y1, x0:x1][e] = np.clip(col * s * .6, 0, 255)
    if ground and view != "side" and view != "right":
        for i in range(-4, 5):
            for j in range(-6, 5): poly(np.array([V(i + a, G - .01, j * 1. + b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]), np.full(3, 150. if (i + j) % 2 else 165.), edge=False)
    elif ground: y = int(pj(V(0, G, 0))[0][1]); im[y:] = 120; [cv2.line(im, (int(pj(V(0, G, k / 2))[0][0]), y), (int(pj(V(0, G, k / 2))[0][0]), y + (10 if k % 2 == 0 else 5)), (60, 60, 60), 1) for k in range(-16, 8)]
    for n in P:
        if n == "HumanoidRootPart": continue
        z = np.array(SIZE[n.replace("Left", "").replace("Right", "")]) / 2; c = np.array([P[n] + R[n] @ (z * V(i, j, k)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
        for ix, nn in IDX:
            N = R[n] @ V(*nn)
            if (f @ N if orth else (c[ix[0]] - pos) @ N) < 0: poly(c[list(ix)], rgb(COL[n]), N)
        if n == "Head":
            for sx in (-.22, .22): cc = P[n] + R[n] @ V(sx, .08, -z[2] - .01); poly(np.array([cc + R[n] @ V(a, b, 0) for a, b in ((-.07, -.1), (.07, -.1), (.07, .1), (-.07, .1))]), np.zeros(3), edge=False)
    H = R["RightHand"]; g = P["RightHand"] + H @ V(0, -.15778, 0); b = -H[:, 2]; y, x = H[:, 1], H[:, 0]
    for a in (x, y): poly(np.array([g - POMMEL * b + .05 * a, g + 1 * b + .07 * a, g + TIP * b, g + 1 * b - .07 * a, g - POMMEL * b - .05 * a]), V(40, 130, 200), edge=False)
    for s in (-1, 1): poly(np.array([g + .5 * b + .1 * s * y, g + .7 * b + 1.4 * s * y, g + 2 * b + .9 * s * y, g + 1.2 * b + .1 * s * y]), V(30, 70, 110) if s > 0 else V(60, 110, 150))      # 진한 날개 = 손목 쪽
    if trail is not None and len(trail) > 1: q = np.round(pj(np.array(trail))[0] * 16).astype(np.int32); cv2.polylines(im, [q], False, (220, 60, 60), 1, cv2.LINE_AA, 4); [cv2.circle(im, tuple(int(v) for v in a), 40, (220, 60, 60), -1, cv2.LINE_AA, 4) for a in q]
    return im


def label(im, text, col=(20, 20, 20)):
    from PIL import Image, ImageDraw, ImageFont
    p = Image.fromarray(im); ImageDraw.Draw(p).text((6, 4), text, font=ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 17), fill=col); return np.array(p)


def grid(cells, cols):
    rows = [np.hstack(cells[i:i + cols] + [np.full_like(cells[0], 30)] * (cols - len(cells[i:i + cols]))) for i in range(0, len(cells), cols)]; return np.vstack(rows)
