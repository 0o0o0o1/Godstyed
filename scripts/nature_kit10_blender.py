# ⑦-6a 자연이 덮음 1: 도로 틈 풀 + 어린 나무 Kit10 (2026-12-12).
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/nature_kit10_blender.py -- all|export|prev
# 재료는 새로 받지 않고 승인된 것만 씀 (맵 결):
#   - 풀: 보도 틈 잡초 Kit7 아틀라스 (exports/sidewalk/weeds/Weeds_*.png, Roblox SA = texture_ids.json "Weeds7") 를 크게 (아스팔트 틈은 몇 해 자라 무릎 높이).
#     카드 함수 card() 는 sidewalk_weeds_blender.py 것을 그대로 불러 씀 (양면·노멀 위로 기울임).
#   - 어린 나무 잎: 맵 나무·덤불·덩굴 잎과 같은 육각 카드 + 아틀라스 rbxassetid://77669247244330 (2×2 사분면, 불투명 초록 —
#     잎 모양은 카드 윤곽이 냄, map_overgrowth.py 의 LEAF_HEX/LEAF_POS). Studio: Plastic, DoubleSided, TextureID 그 ID, Color 흰색.
#     미리보기는 그 이미지를 받을 수 없어 사분면 평균색(Studio EditableImage 로 잰 값)으로 만든 대용 아틀라스를 씀.
#   - 줄기: 덩굴 줄기와 같은 Wood + MaterialVariant Tree_Bark, 색 149,140,130.
#   - 들린 아스팔트 조각 (_Chunks): Studio 에서 그 자리 도로 파트의 Material·Color·MaterialVariant 를 복사.
# 잎 없는 맨 가지 금지 (no-bare-ivy-stems): 가는 가지 끝은 모두 잎 뭉치 안에서 끝남. 가지 반지름 0.035 밑으로 안 내려감.
# 원점 = 뿌리 (아스팔트 윗면 z 0). 줄기·풀 밑동은 z −0.05 까지 묻힘.
# 내보내기: 메시를 돌리지 않음. Roblox 지역 축은 업로드 뒤 Studio 에서 Sap_D 기욺 방향(Blender +x)으로 먼저 확인할 것.
# 결과 exports/nature/: Nature_Kit10.fbx, kit10_mesh.json (물체마다 bl_center·bl_size·tris), 미리보기 prev10_*.png
import bpy, bmesh, json, math, sys, random
from mathutils import Vector, Matrix

OUT = "D:/god/exports/nature/"
SCAN = "D:/god/exports/roaddmg/scan/"
WEEDS = "D:/god/exports/sidewalk/weeds/"

# Kit7 함수·조각표 불러오기 (__main__ 이 아니라 실행 부분은 안 돎)
_K7 = {"__name__": "kit7"}
exec(open("D:/god/scripts/sidewalk_weeds_blender.py", encoding="utf-8").read(), _K7)
card, PC = _K7["card"], _K7["PC"]

LEAF_HEX = [(0.5, 0.02), (0.14, 0.40), (0.20, 0.76), (0.5, 0.98), (0.80, 0.76), (0.86, 0.40)]
LEAF_POS = [(0.0, -0.56), (-0.47, -0.12), (-0.40, 0.33), (0.0, 0.62), (0.40, 0.33), (0.47, -0.12)]
QUADS = [(0.0, 0.5), (0.5, 0.5), (0.0, 0.0), (0.5, 0.0)]
LEAF_MUL = 1.9   # 잎 크기를 줄인 만큼 장 수를 늘림
QUAD_RGB = [(24, 47, 14), (54, 77, 24), (31, 58, 17), (44, 74, 22)]   # Studio 에서 잰 사분면 평균 (Q0 왼위, Q1 오른위, Q2 왼아래, Q3 오른아래)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_ob(name, bm, nrm_fn=None):
    me = bpy.data.meshes.new(name)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); me.update()
    if nrm_fn:
        cn = []
        for poly in me.polygons:
            for li in poly.loop_indices:
                cn.append(nrm_fn(me.vertices[me.loops[li].vertex_index].co, poly.normal))
        me.normals_split_custom_set(cn)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- 풀 (Kit7 카드)
def grass_bm(spec, seed, bm=None, uvl=None, nrm=None):
    R = random.Random(seed)
    if bm is None:
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nrm = {}
    for item in spec:
        kind, pcs, n, sc = item["kind"], item["pieces"], item["n"], item.get("scale", 1.0)
        off = item.get("at", (0, 0))
        a0 = R.uniform(0, math.tau)
        for i in range(n):
            pc = PC[pcs[i % len(pcs)]]
            if kind == "fan":
                az = a0 + math.tau * i / n + R.uniform(-0.6, 0.6)
                sp = item.get("spread", 0.05)
                root = (off[0] + R.uniform(-sp, sp), off[1] + R.uniform(-sp, sp), 0)
                card(bm, uvl, nrm, pc, root, az, R.uniform(*item.get("elev", (55, 82))), R.uniform(12, 38), R.uniform(-25, 25),
                     sc * R.uniform(0.7, 1.1), segs=3)
            elif kind == "rosette":
                az = a0 + math.tau * i / n + R.uniform(-0.35, 0.35)
                root = (off[0] + math.cos(az) * 0.03, off[1] + math.sin(az) * 0.03, 0)
                card(bm, uvl, nrm, pc, root, az, R.uniform(10, 30), R.uniform(8, 22), R.uniform(-18, 18), sc * R.uniform(0.8, 1.1))
            elif kind == "path":       # 굽은 금을 따라 (지역 x 방향, y 로 물결)
                ln, wav = item["len"], item.get("wave", 0.25)
                t = i / max(1, n - 1)
                x = off[0] + (t - 0.5) * ln + R.uniform(-0.05, 0.05)
                y = off[1] + math.sin(t * math.pi * item.get("bends", 1.6) + 0.7) * wav + R.uniform(-0.04, 0.04)
                # 금 가운데가 더 우거지고 끝으로 갈수록 작게
                grow = 0.55 + 0.45 * math.sin(t * math.pi)
                az = (math.pi / 2 if R.random() < 0.5 else -math.pi / 2) + R.uniform(-0.8, 0.8)
                card(bm, uvl, nrm, pc, (x, y, 0), az, R.uniform(48, 80), R.uniform(12, 38), R.uniform(-25, 25), sc * grow * R.uniform(0.7, 1.05), segs=3)
            elif kind == "flower":
                c = Vector((off[0], off[1], item.get("h", 0.08) * sc))
                s = pc["length"] * sc / 2
                tilt = math.radians(R.uniform(15, 35)); az = R.uniform(0, math.tau)
                M = Matrix.Rotation(az, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")
                u0, v0, u1, v1 = pc["uv"]
                cs = [Vector((-s, -s, 0)), Vector((s, -s, 0)), Vector((s, s, 0)), Vector((-s, s, 0))]
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                f = bm.faces.new([bm.verts.new(c + M @ p) for p in cs])
                for lp, uv in zip(f.loops, uvs):
                    lp[uvl].uv = uv
                b = bm.faces.new([bm.verts.new(c + M @ p) for p in reversed(cs)])
                for lp, uv in zip(b.loops, list(reversed(uvs))):
                    lp[uvl].uv = uv
    return bm, uvl, nrm


def grass_nrm(co, fn):
    return (fn + Vector((0, 0, 0.9))).normalized()


GR = ["G_Bundle", "G_Blade4", "G_Blade2", "G_Dry1", "G_Bundle", "G_Blade3", "G_Blade4", "G_Dry2"]
DRY = ["G_Dry1", "G_Bundle", "G_Dry2", "G_Dry1", "G_Blade4", "G_Dry2", "G_Blade2"]
DAND = ["D_LeafA", "D_LeafC", "D_LeafB", "D_LeafD", "D_LeafC", "D_LeafA", "D_LeafB", "D_LeafD"]
GRASS = [
    ("RG_Tuft_A", [dict(kind="fan", pieces=GR, n=20, scale=2.1, spread=0.09)]),                         # 무릎 아래 풀 포기
    ("RG_Tuft_B", [dict(kind="fan", pieces=DRY, n=12, scale=1.7, spread=0.06, elev=(42, 72))]),         # 마른 풀 (누렇게 처짐)
    ("RG_Tuft_C", [dict(kind="fan", pieces=GR, n=14, scale=2.6, spread=0.12),                           # 큰 포기 + 마른 잎 섞음
                   dict(kind="fan", pieces=DRY, n=8, scale=1.9, spread=0.1, at=(0.18, -0.1), elev=(38, 66))]),
    ("RG_Line_A", [dict(kind="path", pieces=GR + DRY, n=34, scale=1.6, len=3.6, wave=0.28, bends=1.7)]),  # 긴 금 따라
    ("RG_Line_B", [dict(kind="path", pieces=DRY + GR, n=20, scale=1.25, len=2.2, wave=0.16, bends=1.2)]),
    ("RG_Dand_A", [dict(kind="rosette", pieces=DAND, n=8, scale=1.55),                                  # 큰 민들레 + 꽃 2
                   dict(kind="flower", pieces=["D_Flower"], n=1, scale=1.6, at=(0.05, -0.04)),
                   dict(kind="flower", pieces=["D_Flower"], n=1, scale=1.4, at=(-0.09, 0.07), h=0.1)]),
    ("RG_Patch_A", [dict(kind="rosette", pieces=DAND, n=6, scale=1.2, at=(-0.45, 0.1)),                 # 아스팔트 깨진 자리 넓은 무더기
                    dict(kind="fan", pieces=GR, n=12, scale=1.9, spread=0.1, at=(0.35, -0.05)),
                    dict(kind="fan", pieces=DRY, n=7, scale=1.4, spread=0.08, at=(-0.05, -0.4)),
                    dict(kind="fan", pieces=GR, n=6, scale=1.2, spread=0.06, at=(0.75, 0.35))]),
]


# ---------------------------------------------------------------- 어린 나무
def tube(bm, uvl, pts, radii, sides=6, tip_cap=True):
    """굽은 관: 점마다 고리 (평행 이동 틀). 밑은 열어 둠 (땅 속), 끝은 뾰족하게 닫음."""
    rings = []
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((1, 0, 0)) if abs(t0.x) < 0.9 else Vector((0, 1, 0))
    n = t0.cross(ref).normalized()
    vacc = 0.0
    for k, p in enumerate(pts):
        t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        n = (n - t * n.dot(t)).normalized()
        b = t.cross(n)
        if k:
            vacc += (pts[k] - pts[k - 1]).length
        ring = []
        for s in range(sides + 1):
            a = math.tau * s / sides
            ring.append((bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * radii[k]), (s / sides, vacc / 2.0)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(sides):
            q = [rings[k][s], rings[k][s + 1], rings[k + 1][s + 1], rings[k + 1][s]]
            f = bm.faces.new([v for v, _ in q])
            for lp, (_, uv) in zip(f.loops, q):
                lp[uvl].uv = uv
    if tip_cap:
        tipv = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.8)
        last = rings[-1]
        for s in range(sides):
            f = bm.faces.new([last[s][0], last[s + 1][0], tipv])
            for lp, uv in zip(f.loops, [last[s][1], last[s + 1][1], (last[s][1][0], last[s][1][1] + 0.05)]):
                lp[uvl].uv = uv


class Sapling:
    def __init__(self, name, seed, leaf_size=(0.75, 1.1)):
        self.name, self.R = name, random.Random(seed)
        self.bb = bmesh.new(); self.buv = self.bb.loops.layers.uv.new("UVMap")
        self.lb = bmesh.new(); self.luv = self.lb.loops.layers.uv.new("UVMap")
        self.leaf_size = leaf_size
        self.leaves = 0
        self.crown = []          # 잎 위치 (노멀 가운데 계산용)
        self.trunk_r = 0.0

    def branch(self, p0, d, length, r0, r1, segs, wander=0.18, up_pull=0.0):
        """굽은 가지 하나 → 점·반지름 목록 반환 (관도 만듦)."""
        R = self.R
        pts, rad = [Vector(p0)], []
        d = Vector(d).normalized()
        for k in range(1, segs + 1):
            d = (d + Vector((R.uniform(-wander, wander), R.uniform(-wander, wander), R.uniform(-wander, wander) * 0.5 + up_pull))).normalized()
            pts.append(pts[-1] + d * (length / segs))
        for k in range(len(pts)):
            rad.append(r0 + (r1 - r0) * k / (len(pts) - 1))
        tube(self.bb, self.buv, pts, rad, sides=6 if r0 > 0.07 else 5)
        return pts, rad

    def leaf(self, at, out_dir, size):
        """육각 잎 카드 하나. 잎자루 쪽 꼭짓점(LEAF_POS[0])이 at 근처, 잎은 out_dir 쪽으로 펼침."""
        R = self.R
        o = Vector(out_dir).normalized()
        # 잎 면 노멀: 위 + 바깥 섞고 흔들기
        nn = (Vector((0, 0, 1)) * R.uniform(0.6, 1.2) + o * R.uniform(0.3, 0.9) +
              Vector((R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), 0))).normalized()
        # 잎 길이 방향 = o 를 면에 투영
        ax = (o - nn * o.dot(nn))
        if ax.length < 1e-3:
            ax = nn.orthogonal()
        ax.normalize()
        side = nn.cross(ax)
        center = Vector(at) + ax * (0.56 * size)
        u0, v0 = QUADS[R.randrange(4)]
        flip = R.random() < 0.5
        vs = []
        for (lx, ly) in LEAF_POS:
            lx = -lx if flip else lx
            vs.append(self.lb.verts.new(center + side * (lx * size) + ax * (ly * size)))
        f = self.lb.faces.new(vs)
        if f.normal.dot(nn) < 0:
            f.normal_flip()
            uvs = list(reversed(LEAF_HEX))
        else:
            uvs = LEAF_HEX
        for lp, (u, v) in zip(f.loops, uvs):
            lp[self.luv].uv = (u0 + u * 0.5, v0 + v * 0.5)
        self.leaves += 1
        self.crown.append(center)

    def foliate(self, pts, start=0.35, per=7.0, tip=5):
        """가지 점 목록을 따라 잎: start 비율부터 길이당 per 장 + 끝에 tip 장 뭉치 (가지 끝은 잎 안에서 끝남)."""
        R = self.R
        L = sum((pts[k] - pts[k - 1]).length for k in range(1, len(pts)))
        n = max(1, int(L * (1 - start) * per * LEAF_MUL))
        for i in range(n):
            t = start + (1 - start) * (i + R.random()) / n
            # 점 보간
            s, acc = t * L, 0.0
            for k in range(1, len(pts)):
                seg = (pts[k] - pts[k - 1]).length
                if acc + seg >= s:
                    p = pts[k - 1].lerp(pts[k], (s - acc) / seg); tg = (pts[k] - pts[k - 1]).normalized(); break
                acc += seg
            else:
                p, tg = pts[-1], (pts[-1] - pts[-2]).normalized()
            side = tg.orthogonal(); side.rotate(Matrix.Rotation(R.uniform(0, math.tau), 3, tg))
            self.leaf(p, side + tg * 0.6, R.uniform(*self.leaf_size))
        tg = (pts[-1] - pts[-2]).normalized()
        for i in range(int(tip * 1.4)):
            side = tg.orthogonal(); side.rotate(Matrix.Rotation(math.tau * i / int(tip * 1.4) + R.uniform(-0.4, 0.4), 3, tg))
            self.leaf(pts[-1] + tg * 0.06, tg * 0.8 + side * R.uniform(0.6, 1.0), R.uniform(*self.leaf_size) * 0.85)

    def twigs(self, pts, rad, count, frac=(0.35, 0.95), length=(0.6, 1.3), ang=(35, 65), depth=1, leaf_per=6.0):
        """가지 pts 위에 잔가지 count 개 (위쪽 frac 구간), 깊이 1 = 잎 달린 끝가지."""
        R = self.R
        ga = R.uniform(0, math.tau)
        for i in range(count):
            t = frac[0] + (frac[1] - frac[0]) * (i + R.uniform(0.2, 0.8)) / count
            k = max(1, min(len(pts) - 1, int(t * (len(pts) - 1)) + 1))
            p = pts[k - 1].lerp(pts[k], R.random())
            tg = (pts[k] - pts[k - 1]).normalized()
            pr = rad[k - 1]
            side = tg.orthogonal(); ga += 2.39996; side.rotate(Matrix.Rotation(ga, 3, tg))
            a = math.radians(R.uniform(*ang))
            d = (tg * math.cos(a) + side * math.sin(a)).normalized()
            d.z = max(d.z, 0.15); d.normalize()
            L = R.uniform(*length)
            r0 = max(0.035, pr * 0.55)
            # 시작점은 부모 가지 속 (반지름 0.6 만큼 안) → 이음이 떠 보이지 않음
            sp, sr = self.branch(p + side * pr * 0.4, d, L, r0, 0.035, 3 if L < 1.2 else 4, wander=0.22, up_pull=0.12)
            if depth > 1:
                self.twigs(sp, sr, max(2, count - 1), frac=(0.3, 0.95), length=(L * 0.35, L * 0.6), ang=ang, depth=depth - 1, leaf_per=leaf_per)
                self.foliate(sp, start=0.35, per=leaf_per * 0.7, tip=4)
            else:
                self.foliate(sp, start=0.15, per=leaf_per, tip=5)

    def finish(self, extra=None):
        bark = new_ob(self.name + "_Bark", self.bb)
        # 잎 노멀: 수관 가운데에서 바깥 + 위 (맵 나무처럼 부드러운 그늘)
        c = sum(self.crown, Vector()) / max(1, len(self.crown))
        leaves = new_ob(self.name + "_Leaves", self.lb, lambda co, fn: ((co - c).normalized() * 0.8 + Vector((0, 0, 0.7)) + fn * 0.3).normalized())
        return [bark, leaves]


def chunks(name, seed, n, r_in, r_out):
    """뿌리에 들린 아스팔트 조각: 안쪽 변이 들려(최대 0.22) 바깥은 땅 속. 두께 0.1."""
    R = random.Random(seed)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    a0 = R.uniform(0, math.tau)
    for i in range(n):
        ac = a0 + math.tau * i / n + R.uniform(-0.3, 0.3)
        span = math.tau / n * R.uniform(0.55, 0.8)
        ro = r_out * R.uniform(0.8, 1.15)
        poly = []
        for j in range(6):                          # 안쪽 2점 + 바깥 4점 (깨진 윤곽)
            if j < 2:
                a = ac - span / 2 + span * j; rr = r_in + R.uniform(0.0, 0.06)
            else:
                a = ac + span / 2 - span * (j - 2) / 3; rr = ro * R.uniform(0.85, 1.05)
            poly.append((a, rr))
        lift = R.uniform(0.12, 0.22)
        top, bot = [], []
        for a, rr in poly:
            z = lift * (1 - (rr - r_in) / (ro - r_in + 1e-6))     # 안쪽 들림, 바깥 0
            z -= 0.02
            x, y = math.cos(a) * rr, math.sin(a) * rr
            top.append(bm.verts.new((x, y, z))); bot.append(bm.verts.new((x, y, z - 0.1)))
        ft = bm.faces.new(top); fb = bm.faces.new(list(reversed(bot)))
        for k in range(len(top)):
            k2 = (k + 1) % len(top)
            bm.faces.new([top[k2], top[k], bot[k], bot[k2]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x / 4 + 0.5, lp.vert.co.y / 4 + 0.5)
    return new_ob(name, bm)


def base_grass(name, seed, ring_r):
    """줄기 밑동 둘레 풀 (줄기와 안 겹치게 ring_r 밖)."""
    R = random.Random(seed)
    spec = []
    for i in range(3):
        a = R.uniform(0, math.tau)
        spec.append(dict(kind="fan", pieces=GR if i else DRY, n=6, scale=R.uniform(1.0, 1.4), spread=0.04,
                         at=(math.cos(a) * (ring_r + 0.15), math.sin(a) * (ring_r + 0.15))))
    bm, uvl, nrm = grass_bm(spec, seed)
    return new_ob(name, bm, grass_nrm)


def build_saplings():
    obs = []
    # Sap_A: 외줄기 회초리 나무 4.6 — 위쪽 절반에 짧은 잔가지 + 잎
    s = Sapling("Sap_A", 1001, leaf_size=(0.42, 0.62))
    pts, rad = s.branch((0, 0, -0.05), (0.05, 0.02, 1), 4.6, 0.09, 0.035, 7, wander=0.07, up_pull=0.05)
    s.twigs(pts, rad, 6, frac=(0.45, 0.92), length=(0.5, 1.0), ang=(35, 60))
    s.foliate(pts, start=0.55, per=5, tip=6)
    obs += s.finish(); obs.append(base_grass("Sap_A_Grass", 1101, 0.09))
    # Sap_B: 어린 나무 7.2 — 3.2 에서 세 갈래, 갈래마다 잔가지 (깊이 2)
    s = Sapling("Sap_B", 1002, leaf_size=(0.48, 0.74))
    pts, rad = s.branch((0, 0, -0.05), (0.04, -0.03, 1), 3.3, 0.21, 0.15, 5, wander=0.05)
    for i, (dx, dy) in enumerate([(0.55, 0.15), (-0.4, 0.45), (-0.2, -0.6)]):
        d = Vector((dx, dy, 1.15)).normalized()
        bp, br = s.branch(pts[-1] - Vector((0, 0, 0.08)), d, 3.4 - i * 0.35, 0.13, 0.04, 5, wander=0.12, up_pull=0.05)
        s.twigs(bp, br, 4, frac=(0.3, 0.9), length=(0.9, 1.6), ang=(35, 60), depth=2, leaf_per=5.5)
        s.foliate(bp, start=0.6, per=4, tip=6)
    obs += s.finish(); obs.append(base_grass("Sap_B_Grass", 1102, 0.21))
    obs.append(chunks("Sap_B_Chunks", 1202, 3, 0.29, 1.05))
    # Sap_C: 밑에서 여러 줄기 (덤불처럼) 3.2
    s = Sapling("Sap_C", 1003, leaf_size=(0.42, 0.66))
    for i in range(5):
        a = math.tau * i / 5 + s.R.uniform(-0.3, 0.3)
        d = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 1)).normalized()
        L = s.R.uniform(2.2, 3.3)
        bp, br = s.branch((math.cos(a) * 0.08, math.sin(a) * 0.08, -0.05), d, L, 0.065, 0.035, 5, wander=0.14, up_pull=0.04)
        s.twigs(bp, br, 3, frac=(0.35, 0.9), length=(0.5, 0.9), ang=(40, 70))
        s.foliate(bp, start=0.3, per=6.5, tip=5)
    obs += s.finish(); obs.append(base_grass("Sap_C_Grass", 1103, 0.2))
    # Sap_D: 연석 틈에서 길 쪽으로 기울었다 다시 위로 (빛 따라) — 기욺 방향 = Blender +x
    s = Sapling("Sap_D", 1004, leaf_size=(0.45, 0.7))
    p1, r1 = s.branch((0, 0, -0.05), (0.55, 0.0, 1), 2.4, 0.14, 0.1, 4, wander=0.04)
    p2, r2 = s.branch(p1[-1] - (p1[-1] - p1[-2]).normalized() * 0.05, (0.25, 0.05, 1), 3.0, 0.1, 0.04, 5, wander=0.08, up_pull=0.1)
    s.twigs(p1, r1, 2, frac=(0.6, 0.95), length=(0.8, 1.2), ang=(45, 70))
    s.twigs(p2, r2, 5, frac=(0.2, 0.9), length=(0.8, 1.4), ang=(40, 65), depth=2, leaf_per=5)
    s.foliate(p2, start=0.5, per=4.5, tip=6)
    obs += s.finish(); obs.append(base_grass("Sap_D_Grass", 1104, 0.14))
    obs.append(chunks("Sap_D_Chunks", 1204, 2, 0.22, 0.85))
    return obs


def build():
    obs = []
    for k, (name, spec) in enumerate(GRASS):
        bm, uvl, nrm = grass_bm(spec, 10100 + k)
        obs.append(new_ob(name, bm, grass_nrm))
    obs += build_saplings()
    return obs


def mesh_info(obs):
    info = {}
    for o in obs:
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        info[o.name] = {"bl_center": [round((min(a) + max(a)) / 2, 4) for a in (xs, ys, zs)],
                        "bl_size": [round(max(a) - min(a), 4) for a in (xs, ys, zs)],
                        "tris": len(o.data.polygons)}
    return info


def check_chunks(obs):
    """들린 조각이 줄기를 뚫는지: 조각 꼭짓점과 줄기 축(밑 1 스터드) 거리 > 줄기 반지름."""
    res = {}
    by = {o.name: o for o in obs}
    for nm, r in (("Sap_B", 0.21), ("Sap_D", 0.14)):
        ch = by[nm + "_Chunks"]
        dmin = min(math.hypot(v.co.x, v.co.y) for v in ch.data.vertices if v.co.z > -0.15)
        res[nm] = round(dmin - r, 3)
    return res


def do_export():
    clear()
    obs = build()
    plain = bpy.data.materials.new("Kit10_Plain")
    for o in obs:
        o.data.materials.append(plain); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + "Nature_Kit10.fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="OFF", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    info = mesh_info(obs)
    sap_leaves = {o.name: len(o.data.polygons) // 4 for o in obs if o.name.endswith("_Leaves")}
    json.dump({"objects": info, "chunk_clear": check_chunks(obs), "leaf_cards": sap_leaves}, open(OUT + "kit10_mesh.json", "w"), indent=1)
    print("EXP", len(obs), "sum tris", sum(v["tris"] for v in info.values()))
    for k, v in info.items():
        print("  ", k, v["bl_size"], v["tris"])
    print("CHUNK clearance", check_chunks(obs), "leaves", sap_leaves)


# ---------------------------------------------------------------- 미리보기
def leaf_standin():
    """대용 잎 아틀라스 (사분면 평균색 + 잎맥) — Blender 밖에서 만든 exports/nature/leaf_standin.png (만드는 법은 인수인계 ⑦-6a)."""
    im = bpy.data.images.load(OUT + "leaf_standin.png"); im.colorspace_settings.name = "sRGB"
    return im


def mat_img(name, files, folder, blend="DITHERED"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def img(n, cs):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(folder + n); t.image.colorspace_settings.name = cs
        return t
    c = img(files[0], "sRGB"); nt.links.new(c.outputs["Color"], b.inputs["Base Color"]); nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    nr = img(files[1], "Non-Color"); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nr.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    r = img(files[2], "Non-Color"); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    try:
        m.surface_render_method = blend
    except Exception:
        pass
    return m


def leaf_mat(im):
    m = bpy.data.materials.new("Leaf"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.75
    m.use_backface_culling = False
    return m


def flat_mat(name, rgb, rough=0.9, noise=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = tuple((c / 255.0) ** 2.2 for c in rgb)
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = tuple(c * (1 - noise) for c in col) + (1,); cr.color_ramp.elements[1].color = col + (1,)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = col + (1,)
    b.inputs["Roughness"].default_value = rough
    return m


def road_mat():
    m = bpy.data.materials.new("Road"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.036, 0.036, 0.039, 1); cr.color_ramp.elements[1].color = (0.06, 0.059, 0.06, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def crack_decal(name, x, y, rot, dm):
    meta = json.load(open(SCAN + "kit4_pieces.json")); A = meta["atlas_stud"]
    p = next(q for q in meta["pieces"] if q["name"] == name)
    w, h = p["w"], p["h"]
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    u0, u1 = p["x"] / A, (p["x"] + w) / A; v1, v0 = 1 - p["y"] / A, 1 - (p["y"] + h) / A
    for li, (u, v) in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        uv.data[li].uv = (u, v)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, 0.004); ob.rotation_euler[2] = rot; ob.data.materials.append(dm)
    return ob


def do_prev():
    clear()
    obs = build()
    by = {o.name: o for o in obs}
    sc = bpy.context.scene
    wm = mat_img("Weeds", ("Weeds_Color.png", "Weeds_Normal.png", "Weeds_Roughness.png"), WEEDS)
    lm = leaf_mat(leaf_standin())
    bk = flat_mat("Bark", (149, 140, 130), 0.85, noise=0.45)
    am = road_mat()
    dm = mat_img("Kit4", ("RoadDmg4_Color.png", "RoadDmg4_Normal.png", "RoadDmg4_Roughness.png"), SCAN, "BLENDED")
    for o in obs:
        if o.name.endswith("_Leaves"):
            o.data.materials.append(lm)
        elif o.name.endswith("_Bark"):
            o.data.materials.append(bk)
        elif o.name.endswith("_Chunks"):
            o.data.materials.append(am)
        else:
            o.data.materials.append(wm)
    # 길: 폭 24 (y −12..12), 길이 방향 x. 금 데칼 위에 풀·나무
    bpy.ops.mesh.primitive_plane_add(size=1, location=(10, 0, 0)); rd = bpy.context.object
    rd.scale = (80, 24, 1); bpy.ops.object.transform_apply(scale=True); rd.data.materials.append(road_mat())
    # 보도 턱 (y 12..18, 높이 0.6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(10, 15, 0.3)); sw = bpy.context.object
    sw.scale = (80, 6, 0.6); bpy.ops.object.transform_apply(scale=True); sw.data.materials.append(flat_mat("SW", (150, 146, 138), 0.95, 0.2))
    crack_decal("RD_ScanL_A", -2, -3, 0.12, dm); crack_decal("RD_ScanG_D", 14, 4, 0.3, dm); crack_decal("RD_ScanL_E", 26, -5, -0.1, dm)
    crack_decal("RD_ScanG_A", 2, 7, 0.0, dm)
    lay = {"RG_Line_A": (-2, -3, 0.12), "RG_Tuft_A": (6, -2.2, 0.4), "RG_Tuft_B": (-8, -3.6, 1.1), "RG_Tuft_C": (13, 3.2, 2.0),
           "RG_Dand_A": (16.5, 5.4, 0.5), "RG_Line_B": (26, -5, -0.1), "RG_Patch_A": (2, 7, 0.3),
           "Sap_A": (9, 9.5, 0.0), "Sap_B": (20, 1.0, 0.0), "Sap_C": (-6, 6.5, 0.0), "Sap_D": (30, 11.0, -math.pi / 2)}
    for o in obs:
        key = o.name if o.name in lay else "_".join(o.name.split("_")[:2])
        x, y, r = lay[key]
        o.location = (x, y, 0); o.rotation_euler[2] = r
    # 사람 5 스터드 (크기 비교)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.9, depth=5, location=(23, -3, 2.5)); bpy.context.object.data.materials.append(flat_mat("P", (90, 80, 70)))
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4; so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(30))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    cam = bpy.data.cameras.new("C"); co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e; break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "Standard"   # 어두운 초록이 AgX 에서 회색으로 빠지지 않게 (Roblox 처럼)
    shots = [("prev10_eye.png", (-22, -6, 5.2), (82, 0, -72), 28),        # 사람 눈높이, 길 따라
             ("prev10_eye2.png", (38, -10, 5.2), (80, 0, 52), 28),
             ("prev10_saps.png", (20, -9, 4.0), (82, 0, 8), 24),          # 어린 나무 가까이
             ("prev10_grass.png", (-1, -9.5, 2.6), (72, 0, 0), 30),         # 금 따라 풀 가까이
             ("prev10_top.png", (10, 2, 55), (0, 0, 0), 30)]
    for nm, loc, rot, lens in shots:
        co.location = loc; co.rotation_euler = tuple(math.radians(a) for a in rot); cam.lens = lens
        sc.render.filepath = OUT + nm; bpy.ops.render.render(write_still=True); print("PREV", nm)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if a[0] in ("all", "export"):
        do_export()
    if a[0] in ("all", "prev"):
        do_prev()
