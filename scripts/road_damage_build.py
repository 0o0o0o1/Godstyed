# Town2 ⑦ 도로 손상 키트 1묶음: 포트홀 5 + 맨홀 4 (덧씌우는 껍데기 메시 + 아틀라스 1장 공유).
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build.py -- <단계...>
#   단계: build | bake | prev | export | all (= build bake prev export)
# 원리 (2026-12-11, 인수인계 0-19 ⑦): 도로 판(0.1 두께, 윗면 0.6/0.65)은 그대로 두고 그 위에 얹는 껍데기.
#   - 메시 바닥 z = 0.004 (= 도로 윗면 + 0.004). 구멍 바닥 0.02~0.06, 깨진 가장자리 위 H 0.12~0.2, 바깥으로 갈수록 낮아지며
#     Color 알파가 0 으로 빠짐 (SurfaceAppearance AlphaMode Transparency) → 도로 Asphalt 와 이음새 안 보이게.
#   - 깊이는 실제 높이(가장자리 턱) + 구운 노멀·어두운 바닥·물웅덩이로.
#   - 9개 모두 같은 2048 아틀라스 (Color RGBA / Normal / Roughness / Metalness) — Studio 에서 SurfaceAppearance 하나 복제.
# Blender 좌표: z 위, 1 단위 = 1 스터드. 오브젝트 원점 = 손상 가운데 바닥(z 0).
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, noise

OUT = "D:\\god\\exports\\roaddmg\\"
BLEND = OUT + "road_damage_kit.blend"
TEX = 2048
Z0 = 0.004            # 메시 최저 높이 (도로 위)
COLOR_GAIN = 1.25     # 구운 Color 에 곱함 (Studio 큰길 비교: Roblox Asphalt 가 #3E3E40 보다 밝게 렌더 → 0.78 은 검은 얼룩처럼 보임)

# 이름, 종류, 인자
KIT = [
    ("RD_Pothole_A", "pot", dict(rx=0.95, ry=0.8, H=0.09, fw=0.9, jag=0.22, water=0.0, chunks=3, seed=11)),
    ("RD_Pothole_B", "pot", dict(rx=1.7, ry=1.25, H=0.11, fw=1.2, jag=0.25, water=0.55, chunks=4, seed=23)),
    ("RD_Pothole_C", "pot", dict(rx=2.6, ry=1.8, H=0.13, fw=1.5, jag=0.32, water=0.4, chunks=6, seed=37)),
    ("RD_Pothole_D", "pot", dict(rx=3.0, ry=0.85, H=0.1, fw=1.1, jag=0.3, water=0.0, chunks=5, seed=41)),
    ("RD_Pothole_E", "pot", dict(rx=1.35, ry=1.2, H=0.14, fw=1.3, jag=0.38, water=0.0, chunks=7, seed=53)),
    ("RD_Manhole_A", "man", dict(mode="sunk", seed=61)),
    ("RD_Manhole_B", "man", dict(mode="tilt", seed=73)),
    ("RD_Manhole_C", "man", dict(mode="patch", seed=89)),
    ("RD_Manhole_D", "man", dict(mode="dirt", seed=97)),
]


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ring_noise(th, seed, freq=1.6, oct=4):
    """각도 θ 의 매끈한 무작위 (원 위 노이즈 → 처음·끝 이어짐), 대략 −1..1."""
    v = Vector((math.cos(th) * freq, math.sin(th) * freq, seed * 7.31))
    return noise.fractal(v, 0.5, 2.0, oct, noise_basis='PERLIN_ORIGINAL') * 1.4


def pnoise(x, y, seed, f=1.0):
    return noise.noise(Vector((x * f, y * f, seed * 3.17)), noise_basis='PERLIN_ORIGINAL')


class MB:
    """bmesh 모음: 꼭짓점마다 M(바닥, 가장자리, 알파, 물), N(뚜껑, 틀, 땜질, 조각) 속성."""
    def __init__(self):
        self.bm = bmesh.new()
        self.lm = self.bm.loops.layers.float_color.new("M")
        self.ln = self.bm.loops.layers.float_color.new("N")
        self.vdat = {}

    def v(self, x, y, z, m=(0, 0, 1, 0), n=(0, 0, 0, 0)):
        vv = self.bm.verts.new((x, y, max(Z0, z)))
        self.vdat[vv] = (m, n)
        return vv

    def f(self, vs):
        try:
            fc = self.bm.faces.new(vs)
        except ValueError:
            return None
        for lp in fc.loops:
            m, n = self.vdat[lp.vert]
            lp[self.lm] = m
            lp[self.ln] = n
        return fc

    def polar(self, rings, seg, center):
        """rings: [[v...seg]...] 안→밖, center: 가운데 꼭짓점."""
        for i in range(seg):
            j = (i + 1) % seg
            self.f([center, rings[0][i], rings[0][j]])
        for r in range(len(rings) - 1):
            a, b = rings[r], rings[r + 1]
            for i in range(seg):
                j = (i + 1) % seg
                self.f([a[i], b[i], b[j], a[j]])

    def chunk(self, rng, cx, cy, cz, rad, th, tilt=0.12):
        """깨진 아스팔트 조각: 들쭉날쭉 다각형 기둥 (N.a = 1 → 조각 칸 UV)."""
        k = rng.randint(5, 7)
        ang = sorted(rng.uniform(0, 2 * math.pi) for _ in range(k))
        tx, ty = rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt)
        n = (0, 0, 0, 1)
        top, bot = [], []
        for a in ang:
            rr = rad * rng.uniform(0.55, 1.0)
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            dz = (x - cx) * tx + (y - cy) * ty
            top.append(self.v(x, y, cz + th + dz, (0, 0, 1, 0), n))
            bot.append(self.v(x, y, cz - 0.03 + dz, (0, 0, 1, 0), n))
        self.f(top)
        for i in range(k):
            j = (i + 1) % k
            self.f([bot[i], bot[j], top[j], top[i]])

    def finish(self, name):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        return ob


# ---------------------------------------------------------------- 포트홀
POT_S = [0.0, 0.3, 0.55, 0.74, 0.86, 0.93, 0.975, 1.0, 1.1, 1.28, 1.5, 1.75, 2.0]


def build_pothole(name, rx, ry, H, fw, jag, water, chunks, seed):
    rng = random.Random(seed)
    K = MB()
    seg = 36
    rh, fwv, hv, wn = [], [], [], []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        e = 1.0 / math.sqrt((math.cos(th) / rx) ** 2 + (math.sin(th) / ry) ** 2)
        rh.append(e * (1 + jag * ring_noise(th, seed, 1.3) + 0.035 * ring_noise(th, seed + 5, 4.0, 2)))
        fwv.append(fw * (1 + 0.45 * ring_noise(th, seed + 9, 1.2)))
        hv.append(H * (0.75 + 0.45 * (0.5 + 0.5 * ring_noise(th, seed + 3, 3.0, 2))))
    rings = []
    for s in POT_S[1:]:
        ring = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            c, sn = math.cos(th), math.sin(th)
            if s <= 1.0:
                r = rh[i] * s
            else:
                r = rh[i] + (s - 1.0) * fwv[i]
            x, y = c * r, sn * r
            fl = ed = wt = 0.0
            if s <= 0.93:   # 바닥: 가운데 낮고 벽 쪽 부스러기로 조금 높음
                fl = 1.0
                z = 0.022 + 0.02 * sstep(0.4, 0.93, s) + 0.012 * (0.5 + 0.5 * pnoise(x, y, seed, 1.7))
                if water > 0 and s < 0.8 and pnoise(x, y, seed + 2, 0.55) < water - 0.5:
                    wt = 1.0
            elif s <= 0.975:  # 깨진 벽 (안쪽 0.93 → 위 0.975)
                ed = 1.0
                z = 0.05 + (hv[i] * (0.8 + 0.2 * pnoise(x, y, seed + 4, 3)) - 0.05) * sstep(0.93, 0.975, s)
            elif s <= 1.0:
                ed = 0.6
                z = hv[i]
            else:              # 바깥: 높이 빠지고 알파도 빠짐
                t = (s - 1.0)
                z = hv[i] * (1 - sstep(0.0, 0.5, t)) ** 1.6 + 0.006 * pnoise(x, y, seed + 6, 2.2) * (1 - sstep(0.3, 0.6, t))
            a = 1.0 - sstep(1.35, 2.0, s)
            ring.append(K.v(x, y, z, (fl, ed, a, wt)))
        rings.append(ring)
    # 물 칸은 같은 높이 (물 = 평면)
    for ring in rings:
        for vv in ring:
            m, n = K.vdat[vv]
            if m[3] > 0.5:
                vv.co.z = 0.03
    cz = 0.024
    center = K.v(0, 0, cz, (1, 0, 1, 1.0 if water > 0.45 else 0.0))
    if water > 0.45:
        center.co.z = 0.03
    K.polar(rings, seg, center)
    # 조각: 바닥 안쪽 (벽 근처) + 바깥 윗면 몇 개
    for k in range(chunks):
        th = rng.uniform(0, 2 * math.pi)
        i = int(th / (2 * math.pi) * seg) % seg
        inside = k < chunks * 0.6
        if inside:
            s = rng.uniform(0.45, 0.82)
            r = rh[i] * s
            cz = 0.03
        else:
            s = rng.uniform(1.05, 1.35)
            r = rh[i] + (s - 1) * fwv[i]
            cz = hv[i] * (1 - sstep(0, 0.5, s - 1)) ** 1.6 - 0.01
        K.chunk(rng, math.cos(th) * r, math.sin(th) * r, cz, rng.uniform(0.1, 0.3) * (1.0 if inside else 0.8),
                rng.uniform(0.04, 0.09))
    return K.finish(name)


# ---------------------------------------------------------------- 맨홀
def build_manhole(name, mode, seed):
    rng = random.Random(seed)
    K = MB()
    seg = 40
    RL, RF = 1.1, 1.32           # 뚜껑, 틀 바깥
    lid_n = (1, 0, 0, 0)
    frm_n = (0, 1, 0, 0)
    zf = {"sunk": 0.03, "tilt": 0.07, "patch": 0.075, "dirt": 0.025}[mode]
    H = {"sunk": 0.13, "tilt": 0.09, "patch": 0.08, "dirt": 0.14}[mode]
    patch = (0, 0, 1, 0) if mode == "patch" else (0, 0, 0, 0)
    # 뚜껑 (가운데 살짝 볼록) — tilt 는 한쪽이 들림
    tax = rng.uniform(0, 2 * math.pi)
    def lidz(x, y):
        z = zf - 0.008 + 0.025 * (1 - (x * x + y * y) / (RL * RL))
        if mode == "tilt":
            z += 0.11 * (1 + (math.cos(tax) * x + math.sin(tax) * y) / RL) + 0.012
        return z
    lr = []
    for rr in (0.35, 0.7, 0.98, RL):
        ring = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            x, y = math.cos(th) * rr, math.sin(th) * rr
            ring.append(K.v(x, y, lidz(x, y), (0, 0, 1, 0), lid_n))
        lr.append(ring)
    c = K.v(0, 0, lidz(0, 0), (0, 0, 1, 0), lid_n)
    K.polar(lr, seg, c)
    # 뚜껑 옆면 (tilt 에서 들린 쪽이 보임)
    side = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        side.append(K.v(math.cos(th) * RL, math.sin(th) * RL, zf - 0.06, (0, 0, 1, 0), lid_n))
    for i in range(seg):
        j = (i + 1) % seg
        K.f([side[i], side[j], lr[-1][j], lr[-1][i]])
    # 틀 (뚜껑과 틈 0.03 — 틈 바닥은 어두운 틀)
    fr_in = [K.v(math.cos(2 * math.pi * i / seg) * (RL + 0.02), math.sin(2 * math.pi * i / seg) * (RL + 0.02), zf - 0.05,
                 (0, 0, 1, 0), frm_n) for i in range(seg)]
    fr_top_i = [K.v(math.cos(2 * math.pi * i / seg) * (RL + 0.05), math.sin(2 * math.pi * i / seg) * (RL + 0.05), zf + 0.012,
                    (0, 0, 1, 0), frm_n) for i in range(seg)]
    fr_top_o = [K.v(math.cos(2 * math.pi * i / seg) * RF, math.sin(2 * math.pi * i / seg) * RF, zf + 0.012,
                    (0, 0, 1, 0), frm_n) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        K.f([fr_in[i], fr_in[j], fr_top_i[j], fr_top_i[i]])
        K.f([fr_top_i[i], fr_top_i[j], fr_top_o[j], fr_top_o[i]])
    # 둘레 아스팔트: 틀 → 깨진 고리 → 바깥 (patch 는 네모 땜질판)
    rings = []
    if mode == "patch":
        half = rng.uniform(2.1, 2.4)
        rot = rng.uniform(-0.25, 0.25)
        prof = [(RF + 0.0, zf + 0.012, 1.0, 1.0), (RF + 0.15, zf + 0.03, 1.0, 1.0), (None, 0.0, 1.0, 1.0),
                (None, -0.02, 1.0, 1.0), (None, -0.045, 0.6, 0.0), (None, -0.06, 0.0, 0.0)]
        for k, (rr0, z0, a, pm) in enumerate(prof):
            ring = []
            for i in range(seg):
                th = 2 * math.pi * i / seg
                cth, sth = math.cos(th - rot), math.sin(th - rot)
                sq = half / max(abs(cth), abs(sth))   # 네모 둘레까지 거리
                jitter = 0.08 * ring_noise(th, seed + k, 4.0, 2)
                if rr0 is not None:
                    r = rr0
                    z = z0
                else:
                    off = {2: -0.05, 3: 0.12, 4: 0.55, 5: 1.0}[k]
                    r = sq + off + jitter
                    z = (0.08 + 0.01 * pnoise(th, k, seed)) if k == 2 else max(Z0, 0.08 + z0 * (1 + 0.3 * pnoise(th, k, seed + 1)))
                x, y = math.cos(th) * r, math.sin(th) * r
                ring.append(K.v(x, y, z, (0, 0.0 if k != 3 else 0.5, a, 0), (0, 0, pm, 0)))
            rings.append(ring)
    else:
        hv = [H * (0.7 + 0.5 * (0.5 + 0.5 * ring_noise(2 * math.pi * i / seg, seed, 3.0, 2))) for i in range(seg)]
        rb = [1.75 + 0.35 * ring_noise(2 * math.pi * i / seg, seed + 1, 1.5) for i in range(seg)]
        ro = [3.3 + 0.55 * ring_noise(2 * math.pi * i / seg, seed + 2, 1.3) for i in range(seg)]
        prof = [0.0, 0.25, 0.55, 0.8, 0.9, 1.0, 1.25, 1.55, 1.8, 2.0]   # 0..1 = 틀→깨진 턱, 1..2 = 턱→바깥
        for k, s in enumerate(prof):
            ring = []
            for i in range(seg):
                th = 2 * math.pi * i / seg
                if s <= 1.0:
                    r = RF + (rb[i] - RF) * s
                else:
                    r = rb[i] + (ro[i] - rb[i]) * (s - 1.0)
                x, y = math.cos(th) * r, math.sin(th) * r
                fl = ed = 0.0
                if s <= 0.8:      # 내려앉은 오목 (흙·물 고임)
                    fl = 1.0 if mode == "dirt" else 0.45 * (1 - s)
                    z = zf + 0.012 + 0.03 * s + 0.008 * pnoise(x, y, seed, 2.0)
                elif s <= 1.0:    # 깨진 턱
                    ed = 1.0
                    z = zf + 0.03 + (hv[i] - zf - 0.03) * sstep(0.8, 1.0, s)
                else:
                    z = hv[i] * (1 - sstep(1.0, 1.5, s)) ** 1.6
                wt = 1.0 if (mode in ("dirt", "sunk") and s <= 0.55 and pnoise(x, y, seed + 2, 0.7) < -0.12) else 0.0
                if wt:
                    z = zf + 0.03
                a = 1.0 - sstep(1.35, 2.0, s)
                ring.append(K.v(x, y, z, (fl, ed, a, wt)))
            rings.append(ring)
    for i in range(seg):
        j = (i + 1) % seg
        K.f([fr_top_o[i], rings[0][i], rings[0][j], fr_top_o[j]])
    for r in range(len(rings) - 1):
        a, b = rings[r], rings[r + 1]
        for i in range(seg):
            j = (i + 1) % seg
            K.f([a[i], b[i], b[j], a[j]])
    if mode != "patch":
        for k in range(rng.randint(3, 5)):
            th = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(1.45, 1.75) if k % 2 == 0 else rng.uniform(2.0, 2.5)
            K.chunk(rng, math.cos(th) * r, math.sin(th) * r, 0.05 if r < 1.8 else 0.1, rng.uniform(0.1, 0.24),
                    rng.uniform(0.04, 0.08))
    return K.finish(name)


# ---------------------------------------------------------------- UV 아틀라스 (위에서 투영, 선반 채우기)
CHUNK_CELL = 2.5   # 조각 윗면이 쓰는 아스팔트 칸 (스터드)


def atlas_uv(obs):
    items = []
    for ob in obs:
        xs = [v.co.x for v in ob.data.vertices]
        ys = [v.co.y for v in ob.data.vertices]
        items.append((ob, min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
    items.append((None, -CHUNK_CELL / 2, -CHUNK_CELL / 2, CHUNK_CELL, CHUNK_CELL))
    pad = 0.25
    best = None
    for W in [x * 0.25 for x in range(40, 160)]:
        x = y = rowh = 0.0
        place = []
        for it in sorted(items, key=lambda t: -t[4]):
            w, h = it[3] + pad, it[4] + pad
            if x + w > W:
                x, y, rowh = 0.0, y + rowh, 0.0
            place.append((it, x, y))
            x += w
            rowh = max(rowh, h)
        S = max(W, y + rowh)
        if best is None or S < best[0]:
            best = (S, place)
    S, place = best
    cells = {}
    for (ob, x0, y0, w, h), px, py in place:
        cells[ob.name if ob else "_CHUNK"] = (px + pad / 2, py + pad / 2, x0, y0, w, h)
    cx = cells["_CHUNK"]
    for ob in obs:
        me = ob.data
        uv = me.uv_layers.new(name="UVMap")
        px, py, x0, y0, w, h = cells[ob.name]
        nl = me.color_attributes["N"]
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if nl.data[li].color[3] > 0.5:   # 조각 → 조각 칸 (가운데 기준 감싸기)
                    u = cx[0] + ((co.x * 1.7) % (CHUNK_CELL - 0.1)) + 0.05
                    v = cx[1] + ((co.y * 1.7) % (CHUNK_CELL - 0.1)) + 0.05
                else:
                    u, v = px + co.x - x0, py + co.y - y0
                uv.data[li].uv = (u / S, v / S)
    return S, cx


# ---------------------------------------------------------------- 셰이더 (절차적 → 굽기)
def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def build_material():
    mat = bpy.data.materials.get("RD_Bake") or bpy.data.materials.new("RD_Bake")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial")
    tc = node(nt, "ShaderNodeTexCoord")
    oi = node(nt, "ShaderNodeObjectInfo")
    sh = node(nt, "ShaderNodeVectorMath", operation="SCALE")
    L(oi.outputs["Random"], sh.inputs["Scale"])
    one = node(nt, "ShaderNodeCombineXYZ", X=91.0, Y=57.0, Z=13.0)
    L(one.outputs[0], sh.inputs[0])
    P = node(nt, "ShaderNodeVectorMath", operation="ADD")
    L(tc.outputs["Object"], P.inputs[0]); L(sh.outputs[0], P.inputs[1])
    P = P.outputs[0]
    am = node(nt, "ShaderNodeAttribute", attribute_name="M")
    an = node(nt, "ShaderNodeAttribute", attribute_name="N")
    sm = node(nt, "ShaderNodeSeparateColor"); L(am.outputs["Color"], sm.inputs[0])
    sn = node(nt, "ShaderNodeSeparateColor"); L(an.outputs["Color"], sn.inputs[0])
    FLOOR, EDGE, ALPHA = sm.outputs[0], sm.outputs[1], sm.outputs[2]
    WATER = am.outputs["Alpha"]
    LID, FRAME, PATCH = sn.outputs[0], sn.outputs[1], sn.outputs[2]

    def noi(scale, detail=4, rough=0.55, dim=3):
        n = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        L(P, n.inputs["Vector"])
        return n.outputs["Fac"]

    def vor(scale, feat="F1", rand=1.0):
        n = node(nt, "ShaderNodeTexVoronoi", feature=feat)
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        L(P, n.inputs["Vector"])
        return n

    def math_(op, a, b=None, clamp=False):
        n = node(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L(x, n.inputs[k])
        return n.outputs[0]

    def mr(x, a, b, c=0.0, d=1.0):
        n = node(nt, "ShaderNodeMapRange", clamp=True)
        L(x, n.inputs["Value"]) if not isinstance(x, float) else None
        n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c; n.inputs["To Max"].default_value = d
        return n.outputs["Result"]

    def mixc(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MIX", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(x, tuple):
                sock.default_value = (*x, 1.0)
            else:
                L(x, sock)
        return n.outputs[2]

    def mixf(f, a, b):
        n = node(nt, "ShaderNodeMix", data_type="FLOAT", clamp_factor=True)
        if isinstance(f, (int, float)):
            n.inputs["Factor"].default_value = f
        else:
            L(f, n.inputs["Factor"])
        for sock, x in ((n.inputs[2], a), (n.inputs[3], b)):
            if isinstance(x, (int, float)):
                sock.default_value = x
            else:
                L(x, sock)
        return n.outputs[0]

    # --- 아스팔트 (도로 #3E3E40 에 맞춤: 선형 ~0.045)
    n_big = noi(0.9, 3)
    n_mid = noi(4.0, 5)
    agg = vor(38.0)
    agg_dot = mr(agg.outputs["Distance"], 0.0, 0.18, 1.0, 0.0)           # 골재 알갱이
    asph = mixc(mr(n_big, 0.35, 0.65), (0.027, 0.027, 0.029), (0.04, 0.039, 0.039))
    asph = mixc(math_("MULTIPLY", agg_dot, mr(n_mid, 0.45, 0.6, 0.2, 0.7)), asph, (0.075, 0.072, 0.068))
    # 금: 휘어진 선 (가장자리 위 아스팔트에만)
    crk_n = noi(1.3, 6, 0.6)
    crk = mr(math_("ABSOLUTE", math_("SUBTRACT", crk_n, 0.5)), 0.0, 0.018, 1.0, 0.0)
    crk_zone = math_("MULTIPLY", math_("SUBTRACT", 1.0, FLOOR), mr(ALPHA, 0.2, 0.9))
    crk = math_("MULTIPLY", crk, math_("MULTIPLY", crk_zone, mr(noi(0.7, 2), 0.42, 0.6)))
    crk = math_("MULTIPLY", crk, math_("SUBTRACT", 1.0, PATCH))
    asph = mixc(crk, asph, (0.012, 0.012, 0.012))
    # 땜질판 (밝고 고운 아스팔트)
    pat = mixc(mr(noi(2.5, 4), 0.3, 0.7), (0.062, 0.06, 0.057), (0.078, 0.075, 0.07))
    pat = mixc(math_("MULTIPLY", agg_dot, 0.5), pat, (0.12, 0.115, 0.11))
    top = mixc(PATCH, asph, pat)
    # 깨진 벽: 드러난 골재 (밝은 회갈)
    ed_c = mixc(mr(noi(9.0, 3), 0.3, 0.7), (0.07, 0.065, 0.058), (0.13, 0.12, 0.105))
    ed_c = mixc(math_("MULTIPLY", agg_dot, 0.8), ed_c, (0.2, 0.19, 0.17))
    # 바닥: 흙·자갈·젖은 얼룩·낙엽
    peb = vor(11.0)
    peb_h = mr(peb.outputs["Distance"], 0.0, 0.32, 1.0, 0.0)
    dirt = mixc(mr(noi(3.0, 4), 0.35, 0.65), (0.034, 0.029, 0.023), (0.052, 0.045, 0.035))
    dirt = mixc(math_("MULTIPLY", peb_h, mr(noi(1.8, 2), 0.4, 0.6, 0.3, 1.0)), dirt, (0.085, 0.078, 0.068))
    wet = mr(noi(1.2, 3), 0.35, 0.5)
    dirt = mixc(math_("MULTIPLY", wet, 0.6), dirt, (0.022, 0.02, 0.017))
    leaf_v = vor(7.0)
    leaf = math_("MULTIPLY", mr(leaf_v.outputs["Distance"], 0.0, 0.16, 1.0, 0.0), mr(noi(1.1, 2), 0.55, 0.62))
    dirt = mixc(leaf, dirt, mixc(mr(noi(15, 2), 0.3, 0.7), (0.11, 0.05, 0.015), (0.075, 0.055, 0.02)))
    # 물
    wat = (0.012, 0.014, 0.015)
    # 뚜껑·틀: 녹슨 주철, 둥근 홈 무늬 + 격자
    rad = node(nt, "ShaderNodeVectorMath", operation="LENGTH"); L(tc.outputs["Object"], rad.inputs[0])
    rad = rad.outputs["Value"]
    ring_p = math_("SINE", math_("MULTIPLY", rad, 40.0))
    grooves = mr(ring_p, 0.45, 0.8)
    sepo = node(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sepo.inputs[0])
    gx = mr(math_("ABSOLUTE", math_("SINE", math_("MULTIPLY", sepo.outputs[0], 12.0))), 0.7, 0.9)
    gy = mr(math_("ABSOLUTE", math_("SINE", math_("MULTIPLY", sepo.outputs[1], 12.0))), 0.7, 0.9)
    grid = math_("MAXIMUM", gx, gy)
    inner = mr(rad, 0.62, 0.6)        # 가운데 원판 안은 격자, 바깥 고리는 홈
    pat_lid = mixf(inner, grooves, grid)
    pat_lid = math_("MULTIPLY", pat_lid, mr(rad, 1.02, 0.98))
    rust_m = mr(noi(2.2, 5, 0.6), 0.42, 0.62)
    iron = mixc(rust_m, (0.035, 0.033, 0.031), (0.11, 0.045, 0.018))
    iron = mixc(math_("MULTIPLY", pat_lid, 0.9), iron, (0.012, 0.011, 0.01))
    iron = mixc(math_("MULTIPLY", math_("MULTIPLY", math_("SUBTRACT", 1.0, pat_lid), math_("SUBTRACT", 1.0, rust_m)), 0.6),
                iron, (0.12, 0.115, 0.11))   # 닳아 반짝이는 윗면
    metal_area = math_("MAXIMUM", LID, FRAME)
    # 합치기
    col = mixc(EDGE, top, ed_c)
    col = mixc(FLOOR, col, dirt)
    col = mixc(WATER, col, wat)
    col = mixc(metal_area, col, iron)
    # 거칠기·금속
    rough = mixf(EDGE, mixf(PATCH, mr(n_mid, 0.3, 0.7, 0.86, 0.96), 0.82), 0.95)
    rough = mixf(FLOOR, rough, mixf(wet, 0.95, 0.6))
    rough = mixf(WATER, rough, 0.06)
    rough = mixf(metal_area, rough, mixf(rust_m, 0.55, 0.9))
    metal = math_("MULTIPLY", metal_area, mixf(rust_m, 0.6, 0.05))
    # 높이 (노멀)
    hgt = math_("ADD", math_("MULTIPLY", agg_dot, 0.004), math_("MULTIPLY", crk, -0.02))
    hgt = mixf(FLOOR, hgt, math_("ADD", math_("MULTIPLY", peb_h, 0.03), math_("MULTIPLY", n_mid, 0.01)))
    hgt = mixf(EDGE, hgt, math_("MULTIPLY", noi(6, 4), 0.04))
    hgt = mixf(WATER, hgt, 0.0)
    hgt = mixf(metal_area, hgt, math_("ADD", math_("MULTIPLY", pat_lid, -0.03), math_("MULTIPLY", rust_m, 0.004)))
    bump = node(nt, "ShaderNodeBump", invert=False)
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 1.0
    L(hgt, bump.inputs["Height"])
    bsdf = node(nt, "ShaderNodeBsdfPrincipled")
    L(col, bsdf.inputs["Base Color"]); L(rough, bsdf.inputs["Roughness"]); L(metal, bsdf.inputs["Metallic"])
    L(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # 알파: 꼭짓점 알파 + 노이즈로 경계 흐트림
    al = math_("ADD", ALPHA, math_("MULTIPLY", math_("SUBTRACT", noi(2.2, 4), 0.5), 0.55))
    al = mr(al, 0.32, 0.62)
    al = math_("MAXIMUM", al, math_("MAXIMUM", metal_area, FLOOR))
    outs = {"Color": col, "Rough": rough, "Metal": metal, "Alpha": al}
    for k, s in outs.items():
        e = node(nt, "ShaderNodeEmission", name="OUT_" + k)
        e.name = "OUT_" + k
        L(s, e.inputs["Color"])
    nb = nt.nodes.new("ShaderNodeBsdfPrincipled"); nb.name = "OUT_Normal"
    L(bump.outputs["Normal"], nb.inputs["Normal"])
    bsdf.name = "PREVIEW"
    L(bsdf.outputs[0], out.inputs["Surface"])
    tgt = nt.nodes.new("ShaderNodeTexImage"); tgt.name = "BAKE_TARGET"
    return mat


# ---------------------------------------------------------------- 단계
def do_build():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    obs = []
    for name, kind, kw in KIT:
        ob = build_pothole(name, **kw) if kind == "pot" else build_manhole(name, **kw)
        obs.append(ob)
    S, cx = atlas_uv(obs)
    mat = build_material()
    x = 0.0
    for ob in obs:
        ob.data.materials.append(mat)
        w = max(v.co.x for v in ob.data.vertices) - min(v.co.x for v in ob.data.vertices)
        ob.location.x = x + w / 2
        x += w + 1.5
    for ob in obs:
        zs = [v.co.z for v in ob.data.vertices]
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print("RES %s tris %d  z %.3f..%.3f  xy %.2f x %.2f" % (ob.name, tris, min(zs), max(zs),
              max(v.co.x for v in ob.data.vertices) - min(v.co.x for v in ob.data.vertices),
              max(v.co.y for v in ob.data.vertices) - min(v.co.y for v in ob.data.vertices)))
    print("ATLAS %.2f studs -> %.0f px/stud" % (S, TEX / S))


def do_bake():
    sc = bpy.context.scene
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    sc.cycles.device = 'CPU'
    sc.render.bake.margin = 6
    sc.render.bake.normal_space = 'TANGENT'
    obs = [o for o in sc.objects if o.name.startswith("RD_")]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True); o.hide_render = False
    bpy.context.view_layer.objects.active = obs[0]
    mat = bpy.data.materials["RD_Bake"]
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tgt = nt.nodes["BAKE_TARGET"]
    imgs = {}
    for ch in ("Color", "Alpha", "Rough", "Metal", "Normal"):
        im = bpy.data.images.new("RD_" + ch, TEX, TEX, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "sRGB" if ch == "Color" else "Non-Color"
        if ch == "Normal":
            im.generated_color = (0.5, 0.5, 1.0, 1.0)
        else:
            im.generated_color = (0.0, 0.0, 0.0, 1.0)
        tgt.image = im; nt.nodes.active = tgt
        nt.links.new(nt.nodes["OUT_" + ch].outputs[0], out.inputs["Surface"])
        sc.cycles.samples = 4
        bpy.ops.object.bake(type='NORMAL' if ch == "Normal" else 'EMIT')
        imgs[ch] = im
        print("BAKED", ch)
    nt.links.new(nt.nodes["PREVIEW"].outputs[0], out.inputs["Surface"])
    # Color + Alpha → RGBA
    import array
    n = TEX * TEX * 4
    c = array.array('f', [0.0]) * n; imgs["Color"].pixels.foreach_get(c)
    a = array.array('f', [0.0]) * n; imgs["Alpha"].pixels.foreach_get(a)
    for i in range(0, n, 4):     # 색 줄임 (구운 아스팔트가 도로 #3E3E40 보다 밝게 나옴, 2026-12-11 표본 75 → 목표 ~58)
        c[i] *= COLOR_GAIN; c[i + 1] *= COLOR_GAIN; c[i + 2] *= COLOR_GAIN
        c[i + 3] = a[i]
    rgba = bpy.data.images.new("RD_ColorA", TEX, TEX, alpha=True)
    rgba.colorspace_settings.name = "sRGB"
    rgba.pixels.foreach_set(c)
    os.makedirs(OUT, exist_ok=True)
    for im, fn in ((rgba, "RoadDmg_Color"), (imgs["Normal"], "RoadDmg_Normal"), (imgs["Rough"], "RoadDmg_Roughness"),
                   (imgs["Metal"], "RoadDmg_Metalness")):
        im.filepath_raw = OUT + fn + ".png"; im.file_format = 'PNG'
        im.save()
    print("SAVED 4 png")


def do_prev():
    """구운 텍스처로 미리보기 (도로 판 위, Cycles)."""
    sc = bpy.context.scene
    mat = bpy.data.materials.get("RD_Prev") or bpy.data.materials.new("RD_Prev")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    def img(fn, cs):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(OUT + fn + ".png", check_existing=True)
        t.image.colorspace_settings.name = cs
        return t
    c = img("RoadDmg_Color", "sRGB"); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    r = img("RoadDmg_Roughness", "Non-Color"); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    m = img("RoadDmg_Metalness", "Non-Color"); nt.links.new(m.outputs["Color"], b.inputs["Metallic"])
    nm = img("RoadDmg_Normal", "Non-Color"); nn = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nm.outputs["Color"], nn.inputs["Color"]); nt.links.new(nn.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], o.inputs["Surface"])
    obs = [x for x in sc.objects if x.name.startswith("RD_")]
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(mat)
    # 도로 판
    xmax = max(ob.location.x for ob in obs) + 4
    bpy.ops.mesh.primitive_plane_add(size=1, location=(xmax / 2 - 2, 0, -0.001))
    pl = bpy.context.active_object; pl.scale = (xmax + 8, 12, 1)
    pm = bpy.data.materials.new("Road"); pm.use_nodes = True
    pb = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = (0.045, 0.045, 0.048, 1); pb.inputs["Roughness"].default_value = 0.9
    pl.data.materials.append(pm)
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.0
    so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.2, 0.6)
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
    sc.world = w
    cam = bpy.data.cameras.new("Cam"); cam.lens = 30
    co = bpy.data.objects.new("Cam", cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1600, 700
    sc.cycles.samples = 32
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    for tag, loc, rot in (("top", (xmax / 2 - 2, 0, 34), (0, 0, 0)), ("eye", (xmax / 2 - 2, -16, 5.5), (math.radians(78), 0, 0))):
        co.location = loc; co.rotation_euler = rot
        sc.render.filepath = OUT + "prev_%s.png" % tag
        bpy.ops.render.render(write_still=True)
        print("PREV", tag)
    bpy.data.objects.remove(pl, do_unlink=True)
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials["RD_Bake"])


def do_export():
    obs = [o for o in bpy.context.scene.objects if o.name.startswith("RD_")]
    plain = bpy.data.materials.get("RD_Plain") or bpy.data.materials.new("RD_Plain")
    keep = {}
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        keep[o.name] = list(o.data.materials)
        o.data.materials.clear(); o.data.materials.append(plain)
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = OUT + "RoadDamage_Kit1.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    for o in obs:
        o.data.materials.clear()
        for m in keep[o.name]:
            o.data.materials.append(m)
    print("EXP", path, len(obs))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in args:
        args = ["build", "bake", "prev", "export"]
    os.makedirs(OUT, exist_ok=True)
    if "build" not in args and os.path.exists(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    import traceback
    try:
        if "build" in args:
            do_build()
        if "bake" in args:
            do_bake()
        if "prev" in args:
            do_prev()
        if "export" in args:
            do_export()
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    except Exception:
        traceback.print_exc()
