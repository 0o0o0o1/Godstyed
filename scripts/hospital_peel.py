# 병원 실내벽 페인트 벗겨짐 조각 + 벽 평면별 텍스처 엇갈림 (2026-12-08, 사용자 "벽 페인트 벗겨진 게 너무 반복적")
# 실행: exec(open(r"D:\god\scripts\hospital_peel.py", encoding="utf-8").read())
#   (씬에 HospitalMain_F*_plaster 와 HospitalProps 가 있어야 함 — 소품 뒤·안에 조각이 안 들어가게 광선 검사)
# 1) reuv_plaster(): 이미 있는 HospitalMain_F*_plaster 의 세로 면 UV 를 hospital_main_build.plaster_shift 규칙으로 바꿈
#    (build_hospital 을 다시 돌려도 같은 결과 — 규칙이 빌드 스크립트 안에 있음).
# 2) build_peel(seed): 벽 평면마다 무작위 개수로 벗겨짐 조각(사각판, 벽에서 0.04 띄움)을 붙임 → HospitalMain_Peel 한 객체.
#    UV = hospital_textures.peel() 4×4 아틀라스 칸 (0~7 아래 청록 페인트 띠 H 1.6~5.1, 8~15 위 크림 H 5.6~).
#    H = 층 바닥 기준 높이 (벽 텍스처 v = z/16, 바닥 윗면 = 16k+1 → 걸레받이 1~1.5, 띠 5.2~5.45).
#    조각 네 모서리·가장자리 점이 같은 평면 벽 면 안에 있어야 하고(문·창 피함), 조각끼리 안 겹치고,
#    벽 앞 1 스터드 안에 소품·띠 등 다른 물체가 있으면 뺌.
import bpy, bmesh, math, random, os
from mathutils import Vector

_B = {}
exec(open(r"D:\god\scripts\hospital_main_build.py", encoding="utf-8").read(), _B)
PEEL_OUT = r"D:\god\exports\HospitalMain_Peel.fbx"
OFF = 0.04
FBX_EXPORT = dict(use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                  apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                  bake_space_transform=False, use_mesh_modifiers=True, use_triangles=True,
                  mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)


def plaster_objs():
    return sorted([o for o in bpy.data.objects if o.name.startswith("HospitalMain_F") and o.name.endswith("_plaster")],
                  key=lambda o: o.name)


def reuv_plaster():
    su, sv = _B["UVS"]["HM_plaster"]
    n = 0
    for ob in plaster_objs():
        me = ob.data; uv = me.uv_layers.active.data
        for p in me.polygons:
            nr = p.normal
            ax = max(range(3), key=lambda i: abs(nr[i]))
            if ax == 2:
                continue
            off, fl = _B["plaster_shift"](ax, me.vertices[p.vertices[0]].co[ax], nr[ax])
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                u = (c.y if ax == 0 else c.x) / su
                uv[li].uv = (fl * u + off, c.z / sv)
            n += 1
        me.update()
    return n


def _pip(pt, poly):
    x, y = pt; inside = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                inside = not inside
    return inside


def _planes():
    """{(층, ax, 평면좌표, 부호): [면 2D 다각형 (t, z)]} — t = 평면 안 가로 좌표."""
    out = {}
    for ob in plaster_objs():
        k = int(ob.name.split("_F")[1].split("_")[0]) - 1
        me = ob.data
        for p in me.polygons:
            nr = p.normal
            ax = max(range(3), key=lambda i: abs(nr[i]))
            if ax == 2 or abs(nr[ax]) < 0.99:
                continue
            ta = 1 - ax
            pts = [me.vertices[i].co for i in p.vertices]
            key = (k, ax, round(pts[0][ax], 2), 1 if nr[ax] > 0 else -1, ob.name)
            out.setdefault(key, []).append([(v[ta], v.z) for v in pts])
    return out


def build_peel(seed=2026):
    rng = random.Random(seed)
    old = bpy.data.objects.get("HospitalMain_Peel")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    dg = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    planes = _planes()
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    stats = {"lower": 0, "upper": 0, "planes": 0, "rej_prop": 0, "rej_wall": 0}
    for key in sorted(planes, key=lambda k: (k[0], k[1], k[2], k[3])):
        k, ax, pc, sg, oname = key
        polys = planes[key]
        ts = [t for poly in polys for t, _ in poly]
        L = max(ts) - min(ts)
        if L < 4:
            continue
        stats["planes"] += 1
        base = 16.0 * k + 0.0
        m = rng.choice((0.3, 0.6, 1.0, 1.0, 1.3, 1.6, 2.0))           # 벽마다 상태 차이 (덜한 벽·심한 벽)
        want = {"lower": int(L / 45.0 * m + rng.random()),   # 아래 초록 띠: 사용자 "지금의 1/5 정도만"
                 "upper": int(L / 13.0 * m + rng.random())}
        stats["want"] = stats.get("want", 0) + want["lower"] + want["upper"]
        placed = []
        nvec = Vector((0, 0, 0)); nvec[ax] = sg
        for zone in ("lower", "upper"):
            got = 0; tries = 0
            while got < want[zone] and tries < want[zone] * 60:
                tries += 1
                sat = None
                if zone == "lower" and placed and rng.random() < 0.3:
                    sat = placed[-1]                                           # 앞 조각 옆 작은 조각 (무리 지게)
                if zone == "lower" and sat is None:
                    w = rng.uniform(4.0, 10.0); h = rng.uniform(2.3, 3.45); rot = rng.uniform(-0.12, 0.12)
                    z0, z1 = base + 1.65, base + 5.12
                    cell = rng.randrange(0, 8)
                elif zone == "lower":
                    w = rng.uniform(0.8, 2.2); h = w * rng.uniform(0.7, 1.1); rot = rng.uniform(-math.pi, math.pi)
                    z0, z1 = base + 1.65, base + 5.12
                    cell = rng.randrange(0, 8)
                else:
                    s = rng.uniform(1.0, 4.8); w = s * rng.uniform(0.85, 1.3); h = s * rng.uniform(0.85, 1.25)
                    rot = rng.uniform(-math.pi, math.pi)
                    z0, z1 = base + 5.6, base + 16.0
                    cell = rng.randrange(8, 16)
                if sat is not None:
                    sx0, sx1, sz0, sz1 = sat
                    side = rng.choice((-1, 1))
                    tc = (sx1 + w * 0.7 + rng.uniform(0, 0.8)) if side > 0 else (sx0 - w * 0.7 - rng.uniform(0, 0.8))
                    zc = rng.uniform(max(z0 + h, sz0), min(z1 - h, sz1))
                else:
                    tc = rng.uniform(min(ts), max(ts)); zc = rng.uniform(z0 + h / 2, z1 - h / 2)
                c, s_ = math.cos(rot), math.sin(rot)
                def P(a, b):
                    return (tc + a * c - b * s_, zc + a * s_ + b * c)
                corners = [P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)]
                if min(p[1] for p in corners) < z0 or max(p[1] for p in corners) > z1:
                    continue
                probe = corners + [P(0, -h / 2), P(0, h / 2), P(-w / 2, 0), P(w / 2, 0), P(0, 0)]
                if not all(any(_pip(q, poly) for poly in polys) for q in probe):
                    stats["rej_wall"] += 1; continue
                bx = (min(p[0] for p in corners), max(p[0] for p in corners), min(p[1] for p in corners), max(p[1] for p in corners))
                if any(not (bx[1] < o[0] or bx[0] > o[1] or bx[3] < o[2] or bx[2] > o[3]) for o in placed):
                    continue
                # 벽 앞 소품·다른 물체 검사
                blocked = False
                for (a, b) in [(-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3), (0, 0)]:
                    t, z = P(a * w, b * h)
                    o = Vector((0, 0, z)); o[ax] = pc + sg * 1.2; o[1 - ax] = t
                    hit, loc, nn, idx, hob, mat = scene.ray_cast(dg, o, -nvec, distance=1.25)
                    if hit and hob.name != oname:
                        blocked = True; break
                if blocked:
                    stats["rej_prop"] += 1; continue
                placed.append(bx)
                vs = []
                for (t, z) in corners:
                    v = Vector((0, 0, z)); v[ax] = pc + sg * OFF; v[1 - ax] = t
                    vs.append(bm.verts.new(v))
                # 바깥(법선 쪽)에서 볼 때 반시계: 법선 방향에 맞춰 순서
                e1 = vs[1].co - vs[0].co; e2 = vs[3].co - vs[0].co
                if e1.cross(e2).dot(nvec) < 0:
                    vs = [vs[0], vs[3], vs[2], vs[1]]; uvs_order = [0, 3, 2, 1]
                else:
                    uvs_order = [0, 1, 2, 3]
                f = bm.faces.new(vs)
                col_, row_ = cell % 4, cell // 4
                u0, v0 = col_ / 4.0, 1.0 - (row_ + 1) / 4.0
                flip = rng.random() < 0.5
                cuv = [(0, 0), (1, 0), (1, 1), (0, 1)]
                for lp, ci in zip(f.loops, uvs_order):
                    uu, vv = cuv[ci]
                    if flip:
                        uu = 1 - uu
                    lp[uvl].uv = (u0 + uu * 0.25, v0 + vv * 0.25)
                got += 1; stats[zone] += 1
    me = bpy.data.meshes.new("HospitalMain_Peel"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("HospitalMain_Peel", me)
    col = bpy.data.collections.get("HospitalMain"); col.objects.link(ob)
    mat = bpy.data.materials.get("M_HM_peel") or bpy.data.materials.new("M_HM_peel")
    mat.diffuse_color = (0.6, 0.58, 0.54, 1); ob.data.materials.append(mat)
    stats["tris"] = len(me.polygons) * 2
    return stats


def export_peel():
    bpy.ops.object.select_all(action="DESELECT")
    objs = plaster_objs() + [bpy.data.objects["HospitalMain_Peel"]]
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=PEEL_OUT, **FBX_EXPORT)
    out = {}
    for o in objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        cc = (mn + mx) / 2
        out[o.name] = (round(-cc.x, 4), round(cc.z, 4), round(cc.y, 4))   # Roblox 로컬 중심 (−bx, bz, by)
    return out
