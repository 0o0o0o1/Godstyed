# 사무실 빌딩 데칼 자리 계산 (명령줄 python, Blender 필요 없음) → exports/Office_decals.json
#   python scripts/office_decals.py [seed]
# office_build.py 를 bpy·bmesh·mathutils 가짜 모듈로 막고 exec → design() → _grid() → faces_from_grid() 의 면
#   (점 4개, 법선, 면 재질, 층) 을 평면별로 모아, 종류마다 무작위 자리를 뽑고 데칼 사각형의 3×3 점이 전부
#   "같은 평면 · 허용 재질" 면 위일 때만 씀. 같은 종류 최소 간격.
# 이미지: scripts/office_decal_tex.py (decal_<종류>.png, 2×2 변형 = 칸 0..3).
# 결과 항목: t 종류, c 칸, p 중심(모델 로컬, 면에서 0.02 띄움), n 법선, u 위쪽, r 오른쪽(= u × −n), w 폭(r 방향), h 높이(u 방향), a 투명도.
#   Studio: Part CFrame = CFrame.fromMatrix(원점 + p, r, u, −n) → 앞면(Front) = 법선 쪽. 원점 월드 (−646.59, 0.5, 100).
import sys, os, types, json, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
for m in ("bpy", "bmesh", "mathutils"):
    mod = types.ModuleType(m)
    if m == "mathutils":
        mod.Vector = lambda v: tuple(v)
    sys.modules[m] = mod
G = {"__name__": "office_build"}
exec(open(os.path.join(HERE, "office_build.py"), encoding="utf-8").read(), G)

FM = G["FM"]; FTOP = G["FTOP"]; ROOF_TOP = G["ROOF_TOP"]; W = G["W"]; D = G["D"]
BAND_OUT = G["BAND_OUT"]
OTHER = {0: (1, 2), 1: (0, 2), 2: (0, 1)}
EPS = 0.04


def build_planes():
    G["design"](17)
    xs, ys, zs, A = G["_grid"]()
    quads = G["faces_from_grid"](xs, ys, zs, A)
    planes = {}
    for pts, nrm, fm, fl in quads:
        ax = next(i for i in range(3) if nrm[i] != 0)
        a, b = OTHER[ax]
        c = round(pts[0][ax], 3)
        A0 = min(p[a] for p in pts); A1 = max(p[a] for p in pts)
        B0 = min(p[b] for p in pts); B1 = max(p[b] for p in pts)
        planes.setdefault((ax, nrm[ax], c), []).append((FM[fm], fl, A0, A1, B0, B1))
    return planes, G["WINDOWS"]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Placer:
    def __init__(self, planes, rng):
        self.P = planes; self.rng = rng; self.out = []; self.byt = {}
        self.fail = {}

    def on(self, key, p, mats, fl=None):
        ax = key[0]; a, b = OTHER[ax]
        for (m, f, A0, A1, B0, B1) in self.P.get(key, ()):
            if m in mats and (fl is None or f == fl) and A0 + EPS < p[a] < A1 - EPS and B0 + EPS < p[b] < B1 - EPS:
                return True
        return False

    def rect_ok(self, key, ctr, r, u, w, h, mats, fl=None):
        for i in (-0.5, 0.0, 0.5):
            for j in (-0.5, 0.0, 0.5):
                p = tuple(ctr[k] + r[k] * w * i + u[k] * h * j for k in range(3))
                if not self.on(key, p, mats, fl):
                    return False
        return True

    def far(self, t, ctr, dmin):
        for q in self.byt.get(t, ()):
            if sum((q[k] - ctr[k]) ** 2 for k in range(3)) < dmin * dmin:
                return False
        return True

    def add(self, t, key, ctr, u, w, h, mats, fl=None, dmin=0.0, cell=None, alpha=(0.0, 0.25)):
        ax, sg, c = key
        n = [0.0, 0.0, 0.0]; n[ax] = float(sg)
        r = cross(u, tuple(-v for v in n))
        if not self.rect_ok(key, ctr, r, u, w, h, mats, fl) or not self.far(t, ctr, dmin):
            self.fail[t] = self.fail.get(t, 0) + 1
            return False
        p = list(ctr); p[ax] += 0.02 * sg
        self.out.append({"t": t, "c": self.rng.randrange(4) if cell is None else cell,
                         "p": [round(v, 3) for v in p], "n": n, "u": [round(v, 4) for v in u], "r": [round(v, 4) for v in r],
                         "w": round(w, 3), "h": round(h, 3), "a": round(self.rng.uniform(*alpha), 2)})
        self.byt.setdefault(t, []).append(ctr)
        return True


def keys_of(planes, ax, sg, mats, fl=None, cmin=-1e9, cmax=1e9):
    """그 축·방향 평면 중 허용 재질 면이 있는 것 [(key, 면 목록)]."""
    res = []
    for key, fs in planes.items():
        if key[0] == ax and key[1] == sg and cmin <= key[2] <= cmax:
            sel = [f for f in fs if f[0] in mats and (fl is None or f[1] == fl)]
            if sel:
                res.append((key, sel))
    return res


def pick_point(rng, kf):
    """면 넓이 비례로 평면·점 하나."""
    tot = sum((f[3] - f[2]) * (f[5] - f[4]) for _, fs in kf for f in fs)
    x = rng.uniform(0, tot)
    for key, fs in kf:
        for f in fs:
            ar = (f[3] - f[2]) * (f[5] - f[4])
            if x <= ar:
                ax = key[0]; a, b = OTHER[ax]
                p = [0.0, 0.0, 0.0]; p[ax] = key[2]
                p[a] = rng.uniform(f[2], f[3]); p[b] = rng.uniform(f[4], f[5])
                return key, p
            x -= ar
    return None, None


def rand_up_h(rng):
    a = rng.uniform(0, 2 * math.pi)
    return (math.cos(a), 0.0, math.sin(a))


def scatter(pl, t, kf, count, size, tries=400, dmin=3.0, grid=None, avoid=None, inside=None, up_fn=None, alpha=(0.0, 0.25)):
    """kf 평면들에 count 개. size() → (w, h). grid=2 면 2×2 칸 중심에 맞춤, up 은 축 방향."""
    rng = pl.rng; n = 0
    for _ in range(tries):
        if n >= count:
            break
        key, p = pick_point(rng, kf)
        if key is None:
            break
        w, h = size()
        if grid:
            p[0] = math.floor(p[0] / grid) * grid + grid / 2
            p[2] = math.floor(p[2] / grid) * grid + grid / 2
            if avoid and avoid(p, w, h):
                continue
            u = (0.0, 0.0, -1.0)
        else:
            u = up_fn(p) if up_fn else rand_up_h(rng)
        if inside and not inside(p):
            continue
        mats = {f[0] for _, fs in kf for f in fs}
        if pl.add(t, key, tuple(p), u, w, h, mats, None, dmin, alpha=alpha):
            n += 1
    return n


# ---------- 천장 텍스처 조명·디퓨저 자리 (office_textures.ceil, UV u = lx/16, 이미지 행 = 16 − lz mod 16) ----------
def ceil_light_hit(p, w, h):
    x0, x1 = p[0] - w / 2, p[0] + w / 2; z0, z1 = p[2] - h / 2, p[2] + h / 2
    for ox in range(-32, 33, 16):
        for oz in range(-32, 33, 16):
            bx = math.floor(p[0] / 16) * 16 + ox; bz = math.floor(p[2] / 16) * 16 + oz
            for (a0, a1, c0, c1) in ((2, 6, 12, 14), (10, 14, 4, 6), (6.8, 7.2, 7, 11)):
                if x0 < bx + a1 and x1 > bx + a0 and z0 < bz + c1 and z1 > bz + c0:
                    return True
    return False


def main(seed=23):
    planes, windows = build_planes()
    rng = random.Random(seed)
    pl = Placer(planes, rng)
    rep = {}

    # --- 빗물 줄: 창의 30%, 창턱 밑 바깥면 (띠 또는 1층 외벽) ---
    NRM = {"N": (2, -1), "S": (2, 1), "W": (0, -1), "E": (0, 1)}
    for (f, k, u0, u1, y0, y1, kind) in windows:
        if kind != "window" or rng.random() > 0.30:
            continue
        ax, sg = NRM[f]
        for out in (BAND_OUT, 0.0):
            c = round((-out if sg < 0 else (W if ax == 0 else D) + out), 3)
            key = (ax, sg, c)
            wd = (u1 - u0) * rng.uniform(0.3, 0.8)
            um = rng.uniform(u0 + wd / 2, u1 - wd / 2)
            top = y0 - 0.2
            done = False
            for hh in (rng.uniform(2.5, 6.0), 4.0, 3.0, 2.2, 1.6):
                ctr = list(G["fpt"](f, um, top - hh / 2, -out))
                if pl.add("rain", key, tuple(ctr), (0.0, 1.0, 0.0), wd, hh, {"band", "ext"}, None, 0.0, alpha=(0.0, 0.2)):
                    done = True; break
            if done:
                break
    # --- 갓돌 밑 빗물: 꼭대기 띠 77..83.5 ---
    n = 0
    for _ in range(300):
        if n >= 12:
            break
        f = rng.choice("NSWE"); ax, sg = NRM[f]
        c = round((-BAND_OUT if sg < 0 else (W if ax == 0 else D) + BAND_OUT), 3)
        L = W if f in "NS" else D
        hh = rng.uniform(3.0, 6.0); wd = rng.uniform(1.0, 3.0)
        ctr = G["fpt"](f, rng.uniform(2, L - 2), 83.42 - hh / 2, -BAND_OUT)
        if pl.add("rain", (ax, sg, c), tuple(ctr), (0.0, 1.0, 0.0), wd, hh, {"band"}, None, 10.0, alpha=(0.0, 0.2)):
            n += 1
    rep["rain"] = len(pl.byt.get("rain", ()))
    # --- 흙 튐: 1층 외벽 굽돌 위 y 1..3 ---
    n = 0
    for _ in range(400):
        if n >= 10:
            break
        f = rng.choice("NSWE"); ax, sg = NRM[f]
        c = round((0.0 if sg < 0 else (W if ax == 0 else D)), 3)
        L = W if f in "NS" else D
        wd = rng.uniform(6, 14); hh = rng.uniform(1.5, 2.5)
        ctr = G["fpt"](f, rng.uniform(wd / 2, L - wd / 2), 1.06 + hh / 2, 0.0)
        if pl.add("splash", (ax, sg, c), tuple(ctr), (0.0, 1.0, 0.0), wd, hh, {"ext"}, None, 16.0):
            n += 1
    rep["splash"] = n

    for k in range(5):
        ft = FTOP[k]
        ceil_y = 15.5 + 16.0 * k
        ceil = keys_of(planes, 1, -1, {"ceil"}, cmin=ceil_y - 0.6, cmax=ceil_y + 0.6)
        floor_all = keys_of(planes, 1, 1, {"carpet", "stone", "tile", "conc", "server"}, cmin=ft - 0.05, cmax=ft + 0.05)
        carpet = keys_of(planes, 1, 1, {"carpet"}, cmin=ft - 0.05, cmax=ft + 0.05)
        # 빠진 천장 텍스 + 밑 부스러기
        before = len(pl.byt.get("ceil_hole", ()))
        scatter(pl, "ceil_hole", ceil, 6, lambda: (1.9, 1.9), dmin=8.0, grid=2, avoid=ceil_light_hit, alpha=(0.0, 0.0))
        for ctr in pl.byt.get("ceil_hole", ())[before:]:
            if rng.random() < 0.7:
                for key, _ in floor_all:
                    p = (ctr[0] + rng.uniform(-0.6, 0.6), key[2], ctr[2] + rng.uniform(-0.6, 0.6))
                    s = rng.uniform(2.0, 3.0)
                    mats = {f[0] for f in planes[key]}
                    if pl.add("debris", key, p, rand_up_h(rng), s, s, mats, None, 0.0, alpha=(0.0, 0.1)):
                        break
        scatter(pl, "ceil_stain", ceil, 6, lambda: ((lambda s: (s, s * rng.uniform(0.75, 1.0)))(rng.uniform(3, 7))), dmin=10.0)
        # 깨진 조명 커버: 조명 중심 (lx ≡ 4, lz ≡ 13) / (lx ≡ 12, lz ≡ 5) mod 16
        n = 0
        for _ in range(200):
            if n >= 4:
                break
            key, p = pick_point(rng, ceil)
            if key is None:
                break
            ox, oz = rng.choice(((4.0, 13.0), (12.0, 5.0)))
            p[0] = math.floor(p[0] / 16) * 16 + ox; p[2] = math.floor(p[2] / 16) * 16 + oz
            if pl.add("troffer", key, tuple(p), (0.0, 0.0, -1.0), 3.95, 1.95, {"ceil"}, None, 12.0, alpha=(0.0, 0.0)):
                n += 1
        # 벽 물 얼룩: 실내 plaster 세로면, 위 = 천장 밑
        n = 0
        walls = [kf for ax in (0, 2) for sg in (-1, 1) for kf in keys_of(planes, ax, sg, {"plaster"}, fl=k)]
        for _ in range(300):
            if n >= 5:
                break
            key, p = pick_point(rng, walls)
            if key is None:
                break
            hh = rng.uniform(3, 8); wd = rng.uniform(2, 5)
            p[1] = ceil_y - 0.05 - hh / 2
            if pl.add("wall_stain", key, tuple(p), (0.0, 1.0, 0.0), wd, hh, {"plaster"}, k, 10.0):
                n += 1
        if carpet:
            scatter(pl, "carpet_stain", carpet, 8, lambda: ((lambda s: (s, s * rng.uniform(0.7, 1.0)))(rng.uniform(1.5, 4))), dmin=6.0)
            scatter(pl, "carpet_gone", carpet, 5, lambda: (2.0, 2.0), dmin=6.0, grid=2, alpha=(0.0, 0.0))
        # 창가 먼지: 바깥벽 3 스터드 안쪽
        def near_wall(p):
            return min(p[0] - 1, W - 1 - p[0], p[2] - 1, D - 1 - p[2]) < 3.0

        def along_wall(p):
            dists = [(p[0] - 1, (1.0, 0.0, 0.0)), (W - 1 - p[0], (-1.0, 0.0, 0.0)), (p[2] - 1, (0.0, 0.0, 1.0)), (D - 1 - p[2], (0.0, 0.0, -1.0))]
            return min(dists)[1]
        scatter(pl, "dust", floor_all, 6, lambda: (rng.uniform(3, 8), rng.uniform(2, 4)), dmin=10.0, inside=near_wall, up_fn=along_wall)
    rep.update({t: len(v) for t, v in pl.byt.items() if t not in rep})

    f1 = keys_of(planes, 1, 1, {"conc"}, cmin=FTOP[0] - 0.05, cmax=FTOP[0] + 0.05)
    scatter(pl, "oil", f1, 6, lambda: ((lambda s: (s, s * rng.uniform(0.6, 1.0)))(rng.uniform(2, 5))), dmin=6.0,
            inside=lambda p: p[0] > 131 and p[2] > 88)
    srv = keys_of(planes, 1, 1, {"server"})
    scatter(pl, "server_gone", srv, 3, lambda: (1.98, 1.98), dmin=5.0, grid=2, alpha=(0.0, 0.0))
    roof = keys_of(planes, 1, 1, {"roof"})
    scatter(pl, "roof_bare", roof, 6, lambda: ((lambda s: (s, s * rng.uniform(0.6, 1.0)))(rng.uniform(3, 8))), dmin=14.0)
    scatter(pl, "roof_puddle", roof, 5, lambda: ((lambda s: (s, s * rng.uniform(0.6, 1.0)))(rng.uniform(3, 6))), dmin=14.0)
    scatter(pl, "rust", roof, 8, lambda: ((lambda s: (s, s * rng.uniform(0.7, 1.0)))(rng.uniform(1.5, 3))), dmin=4.0,
            inside=lambda p: 128 < p[0] < 204 and (18 < p[2] < 30 or 34 < p[2] < 46))
    rep.update({t: len(v) for t, v in pl.byt.items()})
    path = os.path.join(HERE, "..", "exports", "Office_decals.json")
    json.dump({"origin": [-646.59, 0.5, 100.0], "decals": pl.out}, open(path, "w", encoding="utf-8"), separators=(",", ":"))
    print("total", len(pl.out), rep)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 23)
