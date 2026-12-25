# 아바타 체형 견본: 네모(게임 R15 그대로) · 중간형(같은 관절, 겉만 다듬음) · 현실 체형(비율·관절 바꿈)을 나란히 렌더 (2026-12-26)
# 실행: blender -b --factory-startup --python-exit-code 1 --python scripts/avatar/body_compare.py -- <폭> <높이> <표본> <이름> [줄 번호들]
# 좌표: Blender 축, 1 = 1스터드, 캐릭터 앞 = +Y, 오른쪽 = +X, 발바닥 z = 0. 방어구는 게임 ArmorVisual 규칙(부위 크기 비율) 그대로 입힘.
import sys, os, math
TH = r"D:\god\scripts\thumbnail"
for f in ("thumb_lib.py", "player.py"):
    exec(open(os.path.join(TH, f), encoding="utf-8").read())
sys.path.insert(0, r"D:\god\scripts")
from progress import Progress
from mathutils.bvhtree import BVHTree
from mathutils import noise

a_ = sys.argv[sys.argv.index("--") + 1:]
W, HH, SPP, TAG = int(a_[0]), int(a_[1]), int(a_[2]), a_[3]
ROWS = [int(x) for x in a_[4:]] or [1, 2, 3]
OUT = os.path.join(ROOT, "exports", "avatar")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S, A = Store("man.json", "geo.bin"), Store("arm.json", "arm.bin")
RIG = {p["n"]: p for p in S.j["parts"] if p["k"] == "rig"}
sc = bpy.context.scene
V = Vector
H0 = 3.1924                      # 게임 몸의 HumanoidRootPart 높이


def rot(axis, d):
    return Matrix.Rotation(math.radians(d), 4, axis)


# ───────── 재질 ─────────
def cloth(name, col, rough=0.9, dirt=0.55, bump=0.25, weave=70, edge=0.35, split=None):
    """옷·가죽: 얼룩 + 아래쪽 흙먼지 + 닳은 모서리 + 잔 결. split=(높이, 색) 이면 그 높이 아래를 다른 색으로 (네모 몸의 장갑·장화 칠)."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    geo = N.new("ShaderNodeNewGeometry")
    tc = N.new("ShaderNodeTexCoord")

    def noise_(sc_, det=5):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = sc_, det
        L.new(tc.outputs["Object"], n.inputs["Vector"])
        return n.outputs[0]

    def ramp(src, lo, hi):
        r = N.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
        L.new(src, r.inputs["Value"])
        return r.outputs["Result"]

    def mix(fac, x, y, k=1.0):
        q = N.new("ShaderNodeMix")
        q.data_type = "RGBA"
        i = [s for s in q.inputs if s.type == "RGBA"]
        o = [s for s in q.outputs if s.type == "RGBA"][0]
        if k != 1.0:
            mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k
            L.new(fac, mu.inputs[0]); fac = mu.outputs[0]
        L.new(fac, q.inputs[0])
        for s, v in ((i[0], x), (i[1], y)):
            if isinstance(v, (list, tuple)):
                s.default_value = (*v[:3], 1)
            else:
                L.new(v, s)
        return o
    c = srgb(col)
    base = mix(ramp(noise_(3.1), 0.35, 0.7), [x * 0.72 for x in c], [min(x * 1.25, 1) for x in c])
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    if split:
        c2 = srgb(split[1])
        base = mix(ramp(sep.outputs["Z"], split[0] + 0.004, split[0] - 0.004), base, mix(ramp(noise_(3.7), 0.35, 0.7), [x * 0.7 for x in c2], [x * 1.3 for x in c2]))
    base = mix(ramp(noise_(1.7, 8), 0.52, 0.72), base, srgb("5a4a38"), dirt * 0.6)
    gz = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], gz.inputs[0])
    base = mix(ramp(gz.outputs["Z"], 1.5, 0.0), base, srgb("6b5b46"), dirt * 0.7)
    base = mix(ramp(geo.outputs["Pointiness"], 0.52, 0.60), base, [min(x * 2.2 + 0.03, 1) for x in c], edge)
    L.new(base, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in b.inputs and rough > 0.8:
        b.inputs["Sheen Weight"].default_value = 0.15
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.012
    L.new(noise_(weave, 3), bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    _mats[name] = m
    return m


JACKET, PANTS, BOOT, GLOVE, SKIN = "3b4452", "4a4a45", "3a2c22", "4b3a2b", "b98a68"


def mats():
    return dict(jacket=cloth("jacket", JACKET), pants=cloth("pants", PANTS), boot=cloth("boot", BOOT, 0.6, 0.7, 0.2, 40, 0.5),
                sole=cloth("sole", "1c1a18", 0.85, 0.8), glove=cloth("glove", GLOVE, 0.65, 0.4, 0.2, 40, 0.5),
                band=cloth("band", "5b5a4e", 0.95, 0.3), belt=cloth("belt", "3b2a1d", 0.55, 0.3, 0.2, 40, 0.6),
                pad=cloth("pad", "2d2e2c", 0.6, 0.6, 0.15, 30, 0.7), metal=material("buckle", srgb("8b8478"), rough=0.4, metal=0.9),
                skin=skin_mat(), hair=material("p_hair", srgb("3a2a20"), rough=0.5), eye=material("eye", srgb("17120f"), rough=0.2),
                white=material("white", srgb("d9d2c8"), rough=0.25), brow=material("brow", srgb("2c1f17"), rough=0.8))


def skin_mat():
    m = material("p_skin", srgb(SKIN), rough=0.5)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Subsurface Weight"].default_value = 0.12
    b.inputs["Subsurface Radius"].default_value = (0.05, 0.02, 0.01)
    return m


# ───────── 단면 고리를 잇는 도형 ─────────
def spline(t, P, q):
    """P(n×k)를 t 에서 부드럽게 이음 (Catmull-Rom, 간격 고려)."""
    P, t = np.asarray(P, float), np.asarray(t, float)
    m = np.zeros_like(P)
    dt = np.diff(t)[:, None]
    s = np.diff(P, axis=0) / dt
    m[0], m[-1] = s[0], s[-1]
    m[1:-1] = (s[:-1] * dt[1:] + s[1:] * dt[:-1]) / (dt[1:] + dt[:-1])
    i = np.clip(np.searchsorted(t, q, side="right") - 1, 0, len(t) - 2)
    h = (t[i + 1] - t[i])[:, None]
    u = ((q - t[i])[:, None]) / h
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1])


def loft(C, WD, X=None, Y=None, rings=60, seg=56, folds=(), linear=False, seed=0):
    """C=중심들, WD=(반폭, 반깊이, 네모 정도 n), X/Y=고리의 옆·앞 방향(없으면 X=(1,0,0), Y=(0,1,0)). folds=(자리 0~1, 퍼짐, 깊이, 주름 간격)."""
    C, WD = np.asarray(C, float), np.asarray(WD, float)
    k = len(C)
    X = np.tile([1., 0, 0], (k, 1)) if X is None else np.asarray(X, float)
    Y = np.tile([0., 1, 0], (k, 1)) if Y is None else np.asarray(Y, float)
    d = np.linalg.norm(np.diff(C, axis=0), axis=1) + 0.35 * np.abs(np.diff(WD[:, 0])) + 1e-4
    t = np.concatenate([[0], np.cumsum(d)])
    if linear:
        q, P = t, np.hstack([C, WD, X, Y])
    else:
        q = np.linspace(0, t[-1], rings)
        P = spline(t, np.hstack([C, WD, X, Y]), q)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    vs = []
    for j, r in enumerate(P):
        ce, (w, dd, n), x, y = r[:3], r[3:6], r[6:9], r[9:12]
        x, y = x / np.linalg.norm(x), y / np.linalg.norm(y)
        w, dd, e = max(w, 0.002), max(dd, 0.002), 2 / max(n, 2)
        a = w * np.sign(c) * np.abs(c) ** e
        b = dd * np.sign(s) * np.abs(s) ** e
        g = np.ones(seg)
        for f_i, (at, wid, amp, lam) in enumerate(folds):
            L_ = q[j]
            env = math.exp(-((L_ / t[-1] - at) / wid) ** 2)
            ph = seed * 1.7 + f_i * 2.1
            wv = np.sin(2 * np.pi * L_ / lam + 2.7 * np.cos(th - ph) + 1.1 * np.sin(2 * th + ph)) * (0.6 + 0.4 * np.sin(th * 1.0 + ph * 2 + L_ * 3))
            g += amp * env / max(w, 0.05) * (1 - 2 * np.abs(wv) ** 0.8)
        vs.append(ce + np.outer(a * g, x) + np.outer(b * g, y))
    R = len(vs)
    vv = np.concatenate(vs + [P[:1, :3], P[-1:, :3]])
    fs = []
    for j in range(R - 1):
        for i in range(seg):
            i2 = (i + 1) % seg
            fs.append((j * seg + i, j * seg + i2, (j + 1) * seg + i2, (j + 1) * seg + i))
    for i in range(seg):
        fs.append((R * seg, (i + 1) % seg, i))
        fs.append((R * seg + 1, (R - 1) * seg + i, (R - 1) * seg + (i + 1) % seg))
    return vv.tolist(), fs


def tube(pts, rad, seg=14, n=2.0, flat=1.0, side=(0, 0, 1)):
    """점들을 잇는 둥근 관 (손가락·어깨 메움)."""
    pts = [V(p) for p in pts]
    rad = list(rad) if hasattr(rad, "__len__") else [rad] * len(pts)
    a, b = (pts[0] - pts[1]).normalized(), (pts[-1] - pts[-2]).normalized()
    pts = [pts[0] + a * rad[0] * 0.95, pts[0] + a * rad[0] * 0.6] + pts + [pts[-1] + b * rad[-1] * 0.6, pts[-1] + b * rad[-1] * 0.95]
    rad = [rad[0] * 0.25, rad[0] * 0.78] + rad + [rad[-1] * 0.78, rad[-1] * 0.25]
    X, Y = [], []
    for i in range(len(pts)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x = V(side); x = (x - t * x.dot(t)); x = x.normalized() if x.length > 1e-3 else t.orthogonal().normalized()
        X.append(x); Y.append(t.cross(x))
    return loft(pts, [(r, r * flat, n) for r in rad], X, Y, rings=max(16, len(pts) * 4), seg=seg)


def merged(parts):
    v, f = [], []
    for a, b in parts:
        o = len(v)
        v += [tuple(x) for x in a]
        f += [tuple(i + o for i in q) for q in b]
    return v, f


def solid(name, parts, voxel=None, smooth=3, warp=0.0, floor=None, post=None):
    """도형들을 한 덩어리 메시로 (voxel = 이음매 없이 합치는 칸 크기)."""
    v, f = merged(parts)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if voxel:
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        r = o.modifiers.new("r", "REMESH"); r.mode, r.voxel_size = "VOXEL", voxel
        if smooth:
            s = o.modifiers.new("s", "SMOOTH"); s.factor, s.iterations = 0.5, smooth
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bpy.data.objects.remove(o); me = me2; me.name = name
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    if warp:
        nr = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
        k = np.array([noise.noise(V(p) * 2.3) + 0.5 * noise.noise(V(p) * 5.1) for p in co.tolist()], np.float32)
        co += nr * (k * warp)[:, None]
    if post:
        co = post(co)
    if floor is not None:
        co[:, 2] = np.maximum(co[:, 2], floor)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    me.shade_smooth()
    if not voxel:
        me.set_sharp_from_angle(angle=math.radians(50))
    return me


def hair(seed=4):
    """player.py 머리카락에서 앞머리만 눈썹 위로 짧게."""
    me = hair_mesh(seed)
    for v in me.vertices:
        k = min(max((v.co.y - 0.25) / 0.25, 0), 1) * min(max((0.62 - abs(v.co.x)) / 0.15, 0), 1)
        if v.co.z < 0.42 and k > 0:
            v.co.z += ((0.42 + (v.co.z - 0.42) * 0.34) - v.co.z) * k
    me.update()
    return me


class Fig:
    """한 사람: 메시는 모두 사람 자리 좌표로 굳혀 두고, 줄마다 통째로 옮김. layer = 늘(all) / 옷만(plain) / 방어구(armor)."""

    def __init__(self, name):
        self.name, self.items, self.G, self.size = name, [], {}, {}

    def add(self, n, me, mat, layer="all", M=None):
        if M is not None:
            me = me.copy(); me.transform(M)
        me.materials.clear(); me.materials.append(mat)
        o = bpy.data.objects.new(f"{self.name}_{n}", me)
        coll(self.name).objects.link(o)
        self.items.append((o, layer))
        return me

    def show(self, x, yaw, armor):
        for o, l in self.items:
            o.matrix_world = Matrix.Translation((x, 0, 0)) @ rot("Z", yaw)
            o.hide_render = not (l == "all" or l == ("armor" if armor else "plain"))
            if any(h and h in o.name for h in os.environ.get("HIDE", "").split(",")):      # 확인용: 이름에 든 것 숨김
                o.hide_render = True


def bvh(*mes):
    v, f = merged([([p.co[:] for p in m.vertices], [tuple(q.vertices) for q in m.polygons]) for m in mes])
    return BVHTree.FromPolygons(v, f)


def patch(tree, x, z, w, h, th=0.02, back=False, n=8.0, seg=40, dx=0.0, gather=0.0):
    """몸 겉면을 따라 붙는 얇은 조각 (주머니·무릎대·눈). n = 네모 정도, 2 = 타원."""
    sgn = -1 if back else 1
    v, f = [], []
    RR = [0, 0.35, 0.7, 0.9, 1.0, 1.02]
    last = None
    for j, r in enumerate(RR):
        for i in range(seg):
            t = 2 * math.pi * i / seg
            e = 2 / n
            px = x + dx * 0 + w / 2 * r * math.copysign(abs(math.cos(t)) ** e, math.cos(t))
            pz = z + h / 2 * r * math.copysign(abs(math.sin(t)) ** e, math.sin(t)) + dx * (px - x)
            hit = tree.ray_cast(V((px, 4 * sgn, pz)), V((0, -sgn, 0)))
            if hit[0] is not None:
                last = hit[0].y
            y = last if last is not None else 0
            off = th if r < 0.95 else (th * 0.7 if r < 1.01 else -0.02)
            v.append((px, y + sgn * off, pz))
    for j in range(len(RR) - 1):
        for i in range(seg):
            q = (j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
            f.append(q if not back else q[::-1])
    return v, f


# ───────── 뼈대와 자세 (셋 다 같은 각도) ─────────
POSE = {1: dict(ab=9, sw=10, el=30), -1: dict(ab=8, sw=-4, el=16)}      # 오른팔 / 왼팔: 벌림, 앞으로, 팔꿈치
LEG = {1: dict(ab=5, sw=-6, yaw=-16), -1: dict(ab=5, sw=6, yaw=12)}


def limbs(sk):
    """sk = 관절 치수. 부위마다 틀(4×4)을 돌려줌."""
    R = {}
    for s in (1, -1):
        p = POSE[s]
        U = Matrix.Translation((sk["sh"][0] * s, 0, sk["sh"][1])) @ rot("Y", -p["ab"] * s) @ rot("X", p["sw"])
        ax = U @ Matrix.Translation((sk["off"] * s, 0, 0))
        Lw = ax @ Matrix.Translation((0, 0, -sk["l1"])) @ rot("X", p["el"])
        R["arm", s] = (ax, Lw, Lw @ Matrix.Translation((0, 0, -sk["l2"])))
        q = LEG[s]
        T = Matrix.Translation((sk["hip"][0] * s, 0, sk["hip"][1])) @ rot("Y", -q["ab"] * s) @ rot("X", q["sw"])
        K = T @ Matrix.Translation((0, 0, -sk["t1"]))
        R["leg", s] = (T, K, K @ Matrix.Translation((0, 0, -sk["t2"])))
    drop = sk["ank"] - R["leg", 1][2].translation.z
    for k in R:                                       # 발바닥이 땅에 닿게 통째로 옮김
        R[k] = tuple(Matrix.Translation((0, 0, drop)) @ m for m in R[k])
    return R, drop


def limb_loft(fr, split, st, s, folds, seed, n):
    """st = (관절에서 내려온 길이, 반폭, 반깊이, 옆으로 옮김[안쪽 −], 앞으로 옮김)."""
    a, b, _ = fr
    C, WD, X, Y = [], [], [], []
    for d, w, dd, ox, oy in st:
        m, z = (a, -d) if d <= split else (b, -(d - split))
        C.append((m @ V((ox * s, oy, z)))[:])
        k = min(max((d - split) / 0.24 + 0.5, 0), 1)
        X.append((a.to_3x3().col[0].lerp(b.to_3x3().col[0], k))[:])
        Y.append((a.to_3x3().col[1].lerp(b.to_3x3().col[1], k))[:])
        WD.append((w, dd, n))
    return loft(C, WD, X, Y, rings=110, seg=64, folds=folds, seed=seed)


def hand(fr, s, rf, gap, grip, tight, vox, scale=1.0):
    """장갑 낀 손: 손등 판 + 손가락 넷 + 엄지. tight=쥔 손. 쥔 가운데 점과 앞 방향을 같이 돌려줌."""
    a = -(fr.to_3x3().col[2]).normalized()              # 팔 방향(아래)
    o = (fr.to_3x3().col[0] * s).normalized()           # 바깥(손등)
    g = (fr.to_3x3().col[1]).normalized()               # 앞(엄지 쪽)
    w = V(fr.translation)
    R = grip + rf * 0.95 if tight else rf * 2.6
    span = gap * 1.5
    c = w + a * (rf * 2.4 + R * 0.55) - o * (R * 0.55)
    parts = []
    kn = c + o * R * math.cos(math.radians(15)) + a * R * math.sin(math.radians(15))
    mid = (w + kn) / 2 + o * rf * 0.35
    # 손등: 손목에서 손가락 뿌리까지 납작한 덩어리
    parts.append(loft([(w - a * rf * 1.2)[:], (w + a * rf * 0.4)[:], mid[:], (kn - a * rf * 0.2)[:], (kn + a * rf * 0.4)[:]],
                      [(span * 0.72, rf * 1.35, 2.6), (span * 0.80, rf * 1.35, 2.6), (span * 1.10, rf * 1.3, 2.8), (span * 1.22, rf * 1.05, 2.8), (span * 1.1, rf * 0.6, 2.6)],
                      [g[:]] * 5, [o[:]] * 5, rings=24, seg=32))
    pal = c + (w - c) * 0.42 - o * R * 0.1                # 손바닥 살
    parts.append(tube([pal - g * span * 0.9, pal + g * span * 0.8], rf * (1.25 if tight else 1.05)))
    end = 262 if tight else 128
    for i in range(4):
        off = (i - 1.5) * gap
        r_ = rf * (1.0, 1.03, 1.0, 0.86)[3 - i] if False else rf * (0.86, 1.0, 1.04, 1.0)[i]
        e = end - (0 if tight else i * 7)
        pts = [c + (o * math.cos(math.radians(q)) + a * math.sin(math.radians(q))) * R * (1 if tight else 1.0 + 0.25 * math.sin(math.radians(q))) + g * off
               for q in np.linspace(8, e, 9)]
        parts.append(tube(pts, [r_ * k for k in (1.06, 1.0, 0.98, 1.03, 0.98, 0.95, 0.98, 0.92, 0.84)], side=g))
    b0 = w + a * rf * 0.9 + g * span * 0.75 - o * rf * 0.3   # 엄지
    if tight:
        pts = [b0, c + (-a * 0.75 - o * 0.35) * R + g * (span + gap * 0.75), c + (-a * 0.35 - o * 1.0) * R + g * (span + gap * 0.62), c + (a * 0.35 - o * 1.12) * R + g * (span + gap * 0.45)]
    else:
        pts = [b0, b0 + a * rf * 1.9 + g * rf * 1.5 - o * rf * 0.7, b0 + a * rf * 4.0 + g * rf * 1.7 - o * rf * 1.3]
    parts.append(tube(pts, [rf * 1.25, rf * 1.12, rf * 1.05, rf * 0.9][:len(pts)], side=o))
    return parts, c, g, a


def cuff(fr, w, d, n, h, out, z0=0.0):
    """소매 끝·장갑 목: 테두리가 있는 짧은 띠."""
    C = [(fr @ V((0, 0, z)))[:] for z in (z0 - h, z0 - h, z0 - h * 0.5, z0, z0)]
    X, Y = [fr.to_3x3().col[0][:]] * 5, [fr.to_3x3().col[1][:]] * 5
    return loft(C, [(w * 0.8, d * 0.8, n), (w + out, d + out, n), (w + out * 1.25, d + out * 1.25, n), (w + out, d + out, n), (w * 0.8, d * 0.8, n)], X, Y, linear=True)


def ring(zs, w, d, n, y=0.0, out=0.0):
    """허리띠처럼 몸을 두르는 띠."""
    z0, z1 = zs
    return loft([(0, y, z0), (0, y, z0), (0, y, z1), (0, y, z1)], [(w * 0.9, d * 0.9, n), (w + out, d + out, n), (w + out, d + out, n), (w * 0.9, d * 0.9, n)], linear=True, seg=96)


def sword(F, M_, c, g, up):
    """기사의 검을 손에 쥐임. c=손 가운데, g=칼끝 방향, up=날 폭 방향."""
    z = g.normalized(); x = (up - z * up.dot(z)).normalized(); y = z.cross(x)
    m = Matrix(((x.x, y.x, z.x, c.x), (x.y, y.y, z.y, c.y), (x.z, y.z, z.z, c.z), (0, 0, 0, 1)))
    for p in S.j["parts"]:
        if p["k"] == "sword":
            r, me_ = {"Blade": (0.32, 0.75), "Crystal": (0.2, 0.0), "Guard": (0.42, 0.7), "Handle": (0.7, 0.0)}[p["n"]]
            q = p["c"]
            F.add("Sword_" + p["n"], S.mesh(p, 35), material("sword_" + p["n"], tex=tex_path(p["sa"][0]), rough=r, metal=me_), "armor",
                  m @ Matrix.Translation((q[0], -q[2], q[1])))


def vest(F):
    """게임 ArmorVisual 과 같은 셈: 배율 = 새 부위 크기 ÷ 네모 부위 크기, 자리도 같은 배율."""
    for p in A.j["parts"]:
        if p["k"] != "vest":
            continue
        body, off = VEST[p["n"]]
        k = [a / b for a, b in zip(F.size[body], RIG[body]["s"])]
        c, nr, rg, mt = [tex_path(x) for x in p["sa"]]
        q = dict(p, s=[a * b for a, b in zip(p["s"], k)])
        o = [a * b for a, b in zip(off, k)]
        F.add(p["n"], A.mesh(q, 40), material("vest_" + p["n"], tex=c, nor=nr, rtex=rg, mtex=mt), "armor", F.G[body] @ Matrix.Translation((o[0], -o[2], o[1])))


def dress(F, M_, jacket, pants, sx, z, knee, kw, back_z):
    """셋 모두 같은 옷 장식: 앞섶, 가슴 주머니, 뒤 이음선, 무릎대. sx=가로 비율, z(높이 비율→실제)."""
    tj, tp = bvh(jacket), bvh(*pants)
    F.add("Placket", solid("pl", [patch(tj, 0, (z(0.02) + z(0.93)) / 2, 0.15 * sx, z(0.93) - z(0.02), 0.018, n=14, seg=80)]), M_["jacket"], "plain")
    ps, fl = [], []
    for s in (1, -1):
        ps.append(patch(tj, 0.47 * sx * s, z(0.60), 0.44 * sx, (z(1) - z(0)) * 0.24, 0.022, n=9))
        fl.append(patch(tj, 0.47 * sx * s, z(0.715), 0.48 * sx, (z(1) - z(0)) * 0.085, 0.045, n=9))
    F.add("Pocket", solid("pk", ps + fl), M_["jacket"], "plain")
    F.add("Yoke", solid("yk", [patch(tj, 0, z(0.80), 1.5 * sx, 0.05, 0.02, back=True, n=12, seg=80)]), M_["jacket"], "plain")
    F.add("KneePad", solid("kp", [patch(tp, k[0], k[1], kw, kw * 1.15, 0.055, n=4) for k in knee] + [patch(tp, k[0], k[1], kw * 0.62, kw * 0.72, 0.085, n=4) for k in knee]), M_["pad"])


def face(F, M_, tree, ex, ez, ew, eh, real=False):
    P = lambda *a, **k: patch(tree, *a, **k)
    if real:
        F.add("EyeW", solid("ew", [P(ex * s, ez, ew, eh, 0.004, n=2.2) for s in (1, -1)]), M_["white"])
        F.add("Eye", solid("ei", [P(ex * s, ez, eh * 0.95, eh * 0.95, 0.007, n=2) for s in (1, -1)]), M_["eye"])
        F.add("Lid", solid("el", [P(ex * s, ez + eh * 0.55, ew * 1.15, eh * 0.35, 0.010, n=2.4, dx=-0.10 * s) for s in (1, -1)]), M_["brow"])
    else:
        F.add("Eye", solid("ei", [P(ex * s, ez, ew, eh, 0.008, n=2.4) for s in (1, -1)]), M_["eye"])
        F.add("EyeW", solid("ew", [P(ex * s + ew * 0.16, ez + eh * 0.22, ew * 0.34, eh * 0.26, 0.012, n=2) for s in (1, -1)]), M_["white"])
    F.add("Brow", solid("eb", [P(ex * s, ez + eh * (1.75 if real else 0.86), ew * 1.35, eh * (0.42 if real else 0.2), 0.018 if not real else 0.012, n=3, dx=0.18 * s) for s in (1, -1)]), M_["brow"])


# ───────── 1. 네모 (게임 몸 그대로) ─────────
SK_BOX = dict(sh=(1.0, H0 + 0.8125), off=0.4722, l1=0.719, l2=0.797, hip=(0.4979, 2.1924), t1=0.9144, t2=1.012, ank=0.266)


def box():
    F, M_ = Fig("Box"), mats()
    R, dz = limbs(SK_BOX)
    G = {"LowerTorso": Matrix.Translation((0, 0, H0 - 0.7998 + dz)), "UpperTorso": Matrix.Translation((0, 0, H0 + 0.2495 + dz))}
    for s, sd in ((1, "Right"), (-1, "Left")):
        a, b, c = R["arm", s]
        G[sd + "UpperArm"] = a @ Matrix.Translation((0, 0, -0.385)); G[sd + "LowerArm"] = b @ Matrix.Translation((0, 0, -0.296)); G[sd + "Hand"] = c @ Matrix.Translation((0, 0, -0.16))
        a, b, c = R["leg", s]
        G[sd + "UpperLeg"] = a @ Matrix.Translation((0, 0, -0.471)); G[sd + "LowerLeg"] = b @ Matrix.Translation((0, 0, -0.419))
        G[sd + "Foot"] = Matrix.Translation((c.translation.x, c.translation.y, 0.156)) @ rot("Z", LEG[s]["yaw"])
    F.G, F.size = G, {n: RIG[n]["s"] for n in G}
    mt = {"UpperTorso": M_["jacket"], "LowerTorso": M_["pants"], "UpperArm": M_["jacket"], "Hand": M_["glove"], "UpperLeg": M_["pants"], "Foot": M_["boot"]}
    ms = {}
    for n, m in G.items():
        k = n.replace("Left", "").replace("Right", "")
        me = S.mesh(RIG[n], 40)
        if k in ("LowerArm", "LowerLeg"):              # 장갑·장화는 칠로 (로블록스 옷과 같은 방식) → 부위 좌표를 써야 해서 메시를 안 굳힘
            z0, c1, c2 = (-0.22, JACKET, GLOVE) if k == "LowerArm" else (0.05, PANTS, BOOT)
            me = me.copy(); cut = z0
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1))
            for up in (True, False):
                b2 = bm.copy()
                bmesh.ops.delete(b2, geom=[f for f in b2.faces if (f.calc_center_median().z > cut) != up], context="FACES")
                q = bpy.data.meshes.new(n); b2.to_mesh(q); b2.free(); q.shade_smooth(); q.set_sharp_from_angle(angle=math.radians(40))
                ms[n, up] = F.add(n + ("A" if up else "B"), q, M_[("jacket" if k == "LowerArm" else "pants") if up else ("glove" if k == "LowerArm" else "boot")], M=m)
            bm.free()
        else:
            ms[n] = F.add(n, me, mt[k], M=m)
    hz = H0 + 1.6744 + dz
    hd = F.add("Head", head_mesh(), M_["skin"], M=Matrix.Translation((0, 0, hz)))
    F.add("Hair", hair(), M_["hair"], M=Matrix.Translation((0, 0, hz)))
    F.add("Band", solid("bd", [loft([(0, 0, hz - 0.60), (0, 0, hz - 0.60), (0, 0, hz - 0.44), (0, 0, hz - 0.03), (0, 0, hz - 0.03)], [(0.3, 0.3, 2), (0.40, 0.40, 2), (0.612, 0.612, 2), (0.612, 0.612, 2), (0.5, 0.5, 2)], linear=True)]), M_["band"])
    face(F, M_, bvh(hd), 0.2, hz + 0.16, 0.11, 0.23)
    F.add("Belt", solid("bl", [ring((2.50 + dz, 2.64 + dz), 0.985, 0.505, 26, out=0.025)]), M_["belt"], "plain")
    F.add("Buckle", solid("bk", [ring((2.51 + dz, 2.63 + dz), 0.12, 0.02, 8, y=0.535)]), M_["metal"], "plain")
    lo, hi = 2.62 + dz, 4.27 + dz
    kn = [(R["leg", s][1].translation.x, R["leg", s][1].translation.z) for s in (1, -1)]
    dress(F, M_, ms["UpperTorso"], [ms["LeftUpperLeg"], ms["RightUpperLeg"], ms["LeftLowerLeg", True], ms["RightLowerLeg", True]], 1.0, lambda k: lo + (hi - lo) * k, kn, 0.56, 0)
    fr = R["arm", 1][2]
    vest(F)
    sword(F, M_, fr @ V((0, 0, -0.16)), GDIR, V((0, 0, 1)))
    return F


GDIR = V((0.02, 0.92, -0.37))


# ───────── 2·3. 다듬은 몸 ─────────
def shaped(name, sk, d):
    F, M_ = Fig(name), mats()
    R, dz = limbs(sk)
    n, vx = d["n"], d["vox"]
    up = lambda st: [(0, y, z + dz) for z, _, _, y in st]
    sleeves, legs, boots, soles, cuffs, gl = [], [], [], [], [], []
    for s in (1, -1):
        sleeves.append(limb_loft(R["arm", s], sk["l1"], d["arm"], s, d["afold"], 3 + s, n))
        a = R["arm", s][0]
        x, z, r = d["pit"]
        sleeves.append(tube([(x * 0.75 * s, 0, z + dz), a @ V((d["arm"][2][3] * s, 0, -d["arm"][2][0] - 0.02))], [r, r * 0.95], seg=32, n=n))
        (tx, tz_), (ux, uz), tr = d["trap"]
        sleeves.append(tube([(tx * s, -0.02, tz_ + dz), ((tx + ux) / 2 * s, -0.02, (tz_ + uz) / 2 + dz), (ux * s, 0, uz + dz)], [tr * 0.8, tr, tr], seg=32, n=n))
        legs.append(limb_loft(R["leg", s], sk["t1"], d["leg"], s, d["lfold"], 9 + s, n))
        an = R["leg", s][2].translation
        T = Matrix.Translation((an.x, an.y, 0)) @ rot("Z", LEG[s]["yaw"])
        kn = R["leg", s][1].translation
        lean = (V((kn.x, kn.y, 0)) - V((an.x, an.y, 0))) / (kn.z - an.z)      # 정강이가 기운 만큼 장화 목도 기울임
        C, WD, X, Y = [], [], [], []
        for y, zz, be, w, dd in d["boot"]:
            be = math.radians(be)
            C.append((T @ V((0, y, zz)) + lean * max(zz - an.z, 0))[:]); WD.append((w, dd, max(n - 0.3, 2.2)))
            X.append((T.to_3x3() @ V((1, 0, 0)))[:]); Y.append((T.to_3x3() @ V((0, math.cos(be), math.sin(be))))[:])
        boots.append(loft(C, WD, X, Y, rings=70, seg=56, folds=d["bfold"], seed=s))
        hy, hw, hd_, hh = d["heel"]
        ex, ey = T.to_3x3() @ V((1, 0, 0)), T.to_3x3() @ V((0, 1, 0))
        boots.append(loft([(T @ V((0, hy, q)))[:] for q in (0.05, 0.08, hh * 0.6, hh)], [(hw * 0.9, hd_ * 0.9, 3), (hw, hd_, 3), (hw, hd_, 3), (hw * 0.6, hd_ * 0.6, 3)], [ex[:]] * 4, [ey[:]] * 4, rings=20))
        sy, sw_, sl, sh = d["sole"]
        soles.append(loft([(T @ V((0, sy, q)))[:] for q in (0, 0, sh, sh)], [(sw_ * 0.93, sl * 0.96, 3), (sw_ * 0.97, sl * 0.98, 3), (sw_, sl, 3), (sw_ * 0.9, sl * 0.9, 3)], [ex[:]] * 4, [ey[:]] * 4, linear=True, seg=64))
        top = max(b[1] for b in d["boot"])
        soles_ = T @ V((0, 0, 0)) + lean * (top - an.z)
        rr = d["boot"][0]
        cuffs.append(loft([(soles_ + V((0, 0, q)))[:] for q in (top - 0.09, top - 0.09, top, top)], [(rr[3] * 0.8, rr[4] * 0.8, n), (rr[3] + 0.02, rr[4] + 0.02, n), (rr[3] + 0.025, rr[4] + 0.025, n), (rr[3] * 0.7, rr[4] * 0.7, n)], [ex[:]] * 4, [ey[:]] * 4, linear=True))
    torso = loft(up([(q[0], q[1], q[2], q[3]) for q in d["torso"]]), [(q[1], q[2], n) for q in d["torso"]], rings=100, seg=88, folds=d["tfold"], seed=2)
    pelvis = loft(up([(q[0], q[1], q[2], q[3]) for q in d["pelvis"]]), [(q[1], q[2], n) for q in d["pelvis"]], rings=40, seg=72)
    J = F.add("Jacket", solid("J", [torso] + sleeves, vx, d["sm"], d["warp"]), M_["jacket"])
    P = F.add("Pants", solid("P", [pelvis] + legs, vx, d["sm"], d["warp"]), M_["pants"])
    F.add("Boots", solid("B", boots, vx * 0.8, d["sm"], 0.0, floor=0.04), M_["boot"])
    F.add("Soles", solid("So", soles), M_["sole"])
    F.add("BootTop", solid("Bt", cuffs), M_["boot"])
    # 손
    hs, cs = [], []
    for s in (1, -1):
        fr = R["arm", s][2]
        parts, c, g, a = hand(fr, s, d["rf"], d["gap"], 0.088, s == 1, vx)
        hs += parts
        cw = d["arm"][-1]
        cs.append(cuff(fr, cw[1] * 0.97, cw[2] * 0.97, n, d["cuff"], 0.022, z0=d["cuff"] * 0.75))
        if s == 1:
            gc = c
    F.add("Hands", solid("Ha", hs, d["rf"] * 0.19, 3), M_["glove"])
    F.add("Cuffs", solid("Cu", cs), M_["glove"])
    # 목·머리
    hz = dz
    st = [(z + hz, w, (f + b) / 2, (f - b) / 2) for z, w, f, b in d["head"]]
    head = solid("He", [loft([(0, y, z) for z, w, y, dd in st], [(w, dd, d["hn"]) for z, w, y, dd in st], rings=70, seg=72)] + d["ears"](hz) +
                 [loft([(0, y, z + hz) for z, r, y in d["neck"]], [(r, r * 1.05, 2.2) for z, r, y in d["neck"]], rings=16, seg=36)], d["hvox"], 3, post=d["sculpt"](hz))
    hd = F.add("Head", head, M_["skin"])
    sx, sy, szz, hy, hzc = d["hair"]
    F.add("Hair", d["hairf"](), M_["hair"], M=Matrix.Translation((0, hy, hzc + hz)) @ Matrix.Diagonal((sx, sy, szz, 1)))
    F.add("Band", solid("Bd", [loft([(0, (f + b) / 2, z + hz) for z, w, f, b in d["band"]], [(w, (f - b) / 2, d["hn"]) for z, w, f, b in d["band"]], rings=60, seg=72, folds=d["bdfold"], seed=5)], post=d["bandpost"](hz)), M_["band"])
    face(F, M_, bvh(hd), *d["eye"][:1], d["eye"][1] + hz, *d["eye"][2:4], real=d["eye"][4])
    # 옷깃 (겉으로 올라갔다가 안으로 내려오는 고리)
    F.add("Collar", solid("Co", [loft([(0, y, z + dz) for z, w, dd, y in d["collar"]], [(w, dd, max(n - 0.4, 2.2)) for z, w, dd, y in d["collar"]], linear=True, seg=72)], vx * 0.7, 2), M_["jacket"], "plain")
    bz, bh, bw, bd, by = d["belt"]
    F.add("Belt", solid("Be", [ring((bz + dz, bz + bh + dz), bw, bd, n, y=by, out=0.025)]), M_["belt"], "plain")
    F.add("Buckle", solid("Bk", [ring((bz + dz + 0.01, bz + bh + dz - 0.01), bh * 0.8, 0.02, 8, y=by + bd + 0.035)]), M_["metal"], "plain")
    lo, hi = d["span"]
    kn = [(R["leg", s][1].translation.x, R["leg", s][1].translation.z) for s in (1, -1)]
    dress(F, M_, J, [P], d["sx"], lambda k: lo + dz + (hi - lo) * k, kn, d["kpad"], 0)
    # 방어구 자리: 게임처럼 부위 크기(가로, 높이, 깊이)만 넘김
    F.size = d["size"]
    F.G = {"UpperTorso": Matrix.Translation((0, 0, d["utz"] + dz)), "LowerTorso": Matrix.Translation((0, 0, d["ltz"] + dz)), "LeftUpperArm": R["arm", -1][0] @ Matrix.Translation((-d["uax"], 0, -d["uaz"]))}
    vest(F)
    sword(F, M_, gc, GDIR, V((0, 0, 1)))
    return F


def no_sculpt(hz):
    return lambda co: co


def ears(x, y, z, r, th):
    return lambda hz: [tube([(x * s, y - r * 0.2, z + hz - r * 0.8), (x * s, y - r * 0.35, z + hz + r * 0.6)], [r * 0.55, r * 0.75], flat=th, seg=20, side=(0, 1, 0)) for s in (1, -1)]


MID = dict(
    n=3.3, vox=0.021, sm=3, warp=0.018, sx=0.92, span=(2.46, 4.12), kpad=0.46,
    torso=[(2.28, .78, .455, 0), (2.36, .82, .475, 0), (2.56, .79, .46, 0), (2.76, .76, .445, 0), (3.1, .82, .465, .01), (3.5, .92, .505, .03), (3.85, .965, .51, .03), (4.06, .90, .455, .01), (4.20, .66, .38, -.01), (4.30, .40, .31, -.01)],
    tfold=[(.12, .16, .016, .21), (.36, .12, .011, .26)],
    pelvis=[(1.96, .60, .36, 0), (2.08, .76, .43, 0), (2.3, .80, .455, 0), (2.6, .75, .43, 0)],
    trap=((.30, 4.13), (1.00, 3.90), .21),
    arm=[(-.12, .16, .18, -.25, 0), (-.05, .29, .31, -.23, 0), (.13, .365, .385, -.17, 0), (.35, .335, .35, -.11, 0), (.60, .305, .32, -.06, 0), (.74, .30, .315, -.04, 0), (.95, .31, .325, -.02, 0), (1.22, .28, .295, 0, 0), (1.40, .255, .265, 0, 0), (1.50, .245, .255, 0, 0)],
    afold=[(.52, .10, .022, .17), (.88, .08, .014, .13), (.2, .08, .008, .2)], pit=(.92, 3.78, .30),
    leg=[(-.12, .33, .38, -.06, 0), (.12, .395, .43, -.03, 0), (.5, .37, .40, -.01, 0), (.90, .335, .365, 0, .01), (1.12, .345, .37, 0, 0), (1.30, .355, .38, 0, -.01), (1.42, .33, .355, 0, 0), (1.50, .24, .26, 0, 0)],
    lfold=[(.60, .09, .020, .18), (.90, .09, .022, .13), (.12, .08, .012, .2)],
    boot=[(0, .88, 0, .30, .33), (0, .62, 0, .285, .315), (0, .43, 14, .28, .32), (.02, .28, 45, .30, .39), (.24, .22, 75, .325, .25), (.44, .19, 90, .34, .19), (.64, .17, 90, .29, .155), (.74, .15, 90, .14, .09)],
    bfold=[(.33, .08, .012, .13)], heel=(-.14, .26, .23, .42), sole=(.19, .345, .58, .10),
    rf=.088, gap=.165, cuff=.20, hvox=.02,
    head=[(4.29, .16, .30, -.12), (4.33, .30, .42, -.26), (4.44, .41, .50, -.42), (4.65, .485, .535, -.50), (4.9, .52, .545, -.54), (5.12, .515, .53, -.54), (5.3, .45, .45, -.47), (5.40, .30, .29, -.32), (5.44, .12, .10, -.13)],
    hn=2.9, neck=[(4.05, .27, -.02), (4.45, .27, -.02)], ears=ears(.525, -.02, 4.84, .13, .45), sculpt=no_sculpt,
    hair=(.905, .93, .93, 0, 4.86), hairf=hair,
    band=[(4.24, .18, .34, -.15), (4.27, .35, .47, -.32), (4.42, .455, .55, -.47), (4.63, .53, .585, -.55), (4.80, .56, .595, -.58), (4.82, .55, .585, -.57), (4.80, .47, .50, -.50)],
    bdfold=[(.55, .3, .004, .23)], bandpost=no_sculpt, eye=(.185, 5.00, .10, .19, False),
    collar=[(4.12, .50, .40, 0), (4.24, .43, .38, .01), (4.42, .44, .40, .02), (4.44, .40, .36, .02), (4.38, .36, .33, .01), (4.15, .33, .30, 0)],
    belt=(2.50, .14, .795, .46, 0),
    size={"UpperTorso": (1.93, 1.698, 1.02), "LowerTorso": (1.60, .4007, .91), "LeftUpperArm": (.76, 1.2416, .77)}, utz=H0 + .2495, ltz=H0 - .7998, uax=-.13, uaz=.385)


def real_sculpt(hz):
    def f(co):
        g = lambda c, r: np.exp(-(((co - np.array(c, np.float32) - np.array([0, 0, hz], np.float32)) / np.array(r, np.float32)) ** 2).sum(1))
        fr = np.clip(co[:, 1] / 0.2, 0, 1)
        for s in (1, -1):
            co[:, 1] -= 0.040 * g((.098 * s, .25, 5.065), (.052, .09, .028)) * fr        # 눈자리
            co[:, 1] += 0.018 * g((.095 * s, .27, 5.118), (.07, .09, .018)) * fr         # 눈두덩
            co[:, 0] += s * 0.014 * g((.20 * s, .18, 4.985), (.07, .09, .04))            # 광대
        co[:, 1] += 0.075 * g((0, .29, 4.985), (.026, .09, .045)) * fr + 0.03 * g((0, .28, 5.05), (.020, .09, .04)) * fr   # 코
        return co
    return f


def real_band(hz):
    def f(co):
        g = lambda c, r: np.exp(-(((co - np.array(c, np.float32) - np.array([0, 0, hz], np.float32)) / np.array(r, np.float32)) ** 2).sum(1))
        co[:, 1] += 0.085 * g((0, .31, 4.985), (.045, .10, .06))
        up_ = np.clip((co[:, 2] - hz - 4.93) / 0.06, 0, 1) * np.clip(1 - np.abs(co[:, 0]) / 0.16, 0, 1) * (co[:, 1] > 0)
        co[:, 2] += 0.03 * up_
        return co
    return f


def real_hair():
    return hair(11)


SK_REAL = dict(sh=(.585, 4.34), off=0.0, l1=.95, l2=.80, hip=(.235, 2.80), t1=1.29, t2=1.25, ank=.26)
REAL = dict(
    n=2.35, vox=0.013, sm=3, warp=0.013, sx=0.55, span=(2.86, 4.44), kpad=0.27,
    torso=[(2.60, .50, .36, 0), (2.68, .535, .385, 0), (2.80, .505, .365, 0), (2.95, .45, .318, 0), (3.22, .405, .275, 0), (3.55, .455, .30, .01), (3.9, .545, .345, .03), (4.15, .56, .33, .02), (4.34, .49, .27, 0), (4.50, .33, .22, -.02), (4.60, .20, .19, -.02)],
    tfold=[(.12, .14, .013, .13), (.38, .13, .010, .17), (.75, .08, .006, .15)],
    pelvis=[(2.52, .28, .22, 0), (2.64, .41, .295, 0), (2.88, .435, .305, 0), (3.1, .41, .28, 0)],
    trap=((.13, 4.50), (.50, 4.31), .115),
    arm=[(-.085, .07, .08, -.08, 0), (-.045, .135, .15, -.065, 0), (.09, .19, .205, -.03, 0), (.35, .180, .190, 0, 0), (.70, .160, .168, 0, 0), (.96, .155, .165, 0, 0), (1.16, .160, .168, 0, 0), (1.45, .140, .148, 0, 0), (1.66, .125, .13, 0, 0), (1.74, .12, .125, 0, 0)],
    afold=[(.53, .10, .016, .095), (.90, .08, .012, .075), (.2, .08, .008, .12)], pit=(.50, 4.16, .17),
    leg=[(-.12, .22, .26, 0, 0), (.12, .272, .305, 0, 0), (.6, .245, .27, 0, .01), (1.0, .212, .23, 0, .015), (1.29, .195, .212, 0, .01), (1.58, .208, .23, 0, -.02), (1.82, .208, .228, 0, -.02), (1.96, .188, .203, 0, -.01), (2.04, .12, .13, 0, 0)],
    lfold=[(.60, .08, .016, .105), (.88, .10, .017, .08), (.1, .08, .010, .13)],
    boot=[(-.01, .87, 0, .165, .185), (-.015, .60, 0, .150, .175), (-.01, .36, 14, .128, .168), (.0, .21, 45, .135, .245), (.15, .165, 75, .150, .155), (.33, .135, 90, .165, .115), (.49, .115, 90, .140, .090), (.57, .10, 90, .07, .05)],
    bfold=[(.36, .08, .008, .08)], heel=(-.115, .118, .115, .30), sole=(.165, .168, .425, .07),
    rf=.046, gap=.086, cuff=.13, hvox=.0105,
    head=[(4.715, .05, .27, .14), (4.735, .10, .295, .06), (4.79, .155, .305, -.03), (4.87, .200, .295, -.14), (4.96, .225, .285, -.25), (5.06, .238, .275, -.315), (5.16, .245, .285, -.335), (5.28, .238, .262, -.325), (5.38, .195, .19, -.255), (5.44, .12, .10, -.16), (5.46, .04, .03, -.08)],
    hn=2.25, neck=[(4.42, .165, -.05), (4.60, .155, -.03), (4.95, .15, -.03)], ears=ears(.245, -.03, 5.02, .062, .4), sculpt=real_sculpt,
    hair=(.42, .50, .52, -.03, 5.125), hairf=real_hair,
    band=[(4.68, .06, .28, .10), (4.70, .13, .325, .0), (4.78, .185, .335, -.09), (4.87, .222, .322, -.18), (4.96, .243, .305, -.27), (4.995, .247, .297, -.30), (5.00, .240, .288, -.29), (4.985, .20, .24, -.24)],
    bdfold=[(.5, .3, .003, .13)], bandpost=real_band, eye=(.098, 5.063, .066, .030, True),
    collar=[(4.42, .29, .25, -.02), (4.52, .225, .215, -.01), (4.64, .215, .215, .01), (4.655, .195, .195, .01), (4.62, .18, .18, 0), (4.45, .17, .17, -.02)],
    belt=(2.95, .085, .452, .318, 0),
    size={"UpperTorso": (1.12, 1.42, .69), "LowerTorso": (.90, .40, .62), "LeftUpperArm": (.40, 1.12, .41)}, utz=3.90, ltz=2.98, uax=-.0, uaz=.41)


# ───────── 무대 ─────────
def stage():
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.50, 0.54, 0.60, 1); bg.inputs[1].default_value = 0.55
    v, f = [], []                                    # 뒤가 둥글게 올라가는 바닥 (앞뒤 모두)
    prof = [(0, 0), (9, 0)] + [(9 + 6 * math.sin(t), 6 - 6 * math.cos(t)) for t in np.linspace(0.1, math.pi / 2, 14)] + [(15, 40)]
    prof = [(-y, z) for y, z in prof[::-1]] + prof[1:]
    return prof


def ground(prof, front):
    v, f = [], []
    pr = [(y, z) for y, z in prof if (y <= 0 if front else y >= 0)] + ([(60, 0)] if front else [])
    if not front:
        pr = [(-60, 0)] + pr
    for y, z in pr:
        v += [(-60, y, z), (60, y, z)]
    for i in range(len(pr) - 1):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("Ground"); me.from_pydata(v, [], f); me.shade_smooth()
    m = cloth("ground", "77736c", 0.95, 0.35, 0.35, 9, 0.0)
    me.materials.append(m)
    o = bpy.data.objects.new("Ground", me); sc.collection.objects.link(o)
    return o


def lamp(name, e, size, loc, tgt, col):
    l = bpy.data.lights.new(name, "AREA"); l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


ROW = {1: (False, True, "옷만 앞"), 2: (True, True, "방어구 앞"), 3: (True, False, "방어구 뒤"), 4: (False, True, "얼굴 확대"), 5: (False, True, "상체 확대")}
import time
T0 = time.time()
with Progress("체형 견본", total=3 + len(ROWS)) as pg:
    figs = []
    for nm, fn in (("네모", box), ("중간형", lambda: shaped("Mid", SK_BOX, MID)), ("현실형", lambda: shaped("Real", SK_REAL, REAL))):
        pg.now(nm + " 몸"); figs.append(fn()); pg.step()
    print("만들기", round(time.time() - T0, 1), "초", flush=True)
    for F in figs:                                       # 확인용 숫자: 키, 바닥, 삼각형 수
        z = [(min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices)) for o, l in F.items if not o.name.split("_")[1].startswith(("Sword", "Hair"))]
        print("몸", F.name, "바닥 %.3f 키 %.2f" % (min(a for a, _ in z), max(b for _, b in z)), "면", sum(len(o.data.polygons) for o, _ in F.items), flush=True)
    prof = stage()
    c = sc.cycles if sc.render.engine == "CYCLES" else None
    sc.render.engine = "CYCLES"; c = sc.cycles
    c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.35
    sc.render.resolution_x, sc.render.resolution_y = W, HH
    cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    cam.lens = 100
    for r in ROWS:
        armor, front, label = ROW[r]
        pg.now(label)
        k = 1 if front else -1
        D = 4.8 if armor else 4.4
        for F, i in zip(figs, (1, 0, -1)):
            F.show(i * D * k - ((1.15 if front else 0.1) if armor else 0), -20, armor)
        tmp = [ground(prof, front), lamp("key", 2600, 5, (7 * k, 11 * k, 13), (0, 0, 2.6), (1, .93, .82)), lamp("fill", 700, 9, (-12 * k, 9 * k, 6), (0, 0, 2.6), (.75, .85, 1)),
               lamp("rim", 2200, 4, (-7 * k, -8 * k, 10), (0, 0, 3.2), (.85, .92, 1))]
        el = 6 if front else 14
        dist = 43
        tz = 2.72
        cam.lens, cam.shift_y = 100, 0
        if r in (4, 5):                                  # 확인용: 셋을 바짝 모아 얼굴·상체만
            for F, i in zip(figs, (1, 0, -1)):
                F.show(i * (1.9 if r == 4 else 3.4), -20, armor)
            tz, cam.lens = (4.95, 290) if r == 4 else (3.7, 165)
        co.location = (0, dist * math.cos(math.radians(el)) * k, tz + dist * math.sin(math.radians(el)))
        co.rotation_euler = (V((0, 0, tz)) - co.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, f"{TAG}_{r}.png")
        t = time.time(); bpy.ops.render.render(write_still=True); print("렌더", r, round(time.time() - t, 1), "초", flush=True)
        for o in tmp:
            bpy.data.objects.remove(o)
        pg.step()
