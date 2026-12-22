# Town2 추돌 더미 물리 (Blender Bullet, 2026-12-22): 차들이 실제로 달려와 부딪혀 멈춘 자리를 구함.
#   cd <스크래치> && D:/blender.exe -b --factory-startup --python D:/god/scripts/town2_pileups/sim.py -- <이름,이름|all> [시드 수]
# 읽는 것: clusters.py(자리표) · hulls.json(wreck_bits_build.py) · ground.json(ground_load.py). 쓰는 것: exports/pileups/<이름>.json (가장 좋은 시드)
# 좌표: Blender (x, y, z) = Studio (-X, Z, Y) - 더미 가운데. 1 = 1 스터드.
import bpy, sys, json, math, random, os, time
from mathutils import Vector, Matrix, Quaternion
HERE = r"D:\god\scripts\town2_pileups"; OUT = r"D:\god\exports\pileups"
sys.path.insert(0, HERE)
from clusters import C
A = sys.argv[sys.argv.index("--") + 1:]
want = [c for c in C if A[0] == "all" or c["name"] in A[0].split(",")]
SEEDS = int(A[1]) if len(A) > 1 else 4
INFO = json.load(open(OUT + r"\hulls.json")); GND = json.load(open(OUT + r"\ground.json"))
PAINT = {"Sedan": ["White", "Red", "Blue"], "Hatch": ["Green", "Yellow", "White"], "Pickup": ["Blue", "Gray", "Red"], "Van": ["White", "Beige", "Sky"]}
sc = bpy.context.scene
FPS = 60; END = 840


def s2b(p, c):
    return Vector((-(p[0] - c["x"]), p[2] - c["z"], p[1] - c["y"]))


MAP = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))           # Studio 벡터 → Blender 벡터


def mesh_ob(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob


BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def rb(ob, typ, shape, fr, mass=1000.0, rest=0.02):
    sc.rigidbody_world.collection.objects.link(ob)
    r = ob.rigid_body; r.type = typ; r.collision_shape = shape; r.friction = fr; r.restitution = rest; r.use_margin = True; r.collision_margin = 0.03
    if typ == "ACTIVE":
        r.mass = mass; r.linear_damping = 0.06; r.angular_damping = 0.22
    return r


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = END; sc.gravity = (0, 0, -52)
    bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world
    w.collection = bpy.data.collections.new("RBW"); w.substeps_per_frame = 12; w.solver_iterations = 40
    w.point_cache.frame_start = 1; w.point_cache.frame_end = END


def ground(c):
    """바닥·난간·기둥을 삼각형 메시 하나로 (정확한 자리)"""
    V, F = [], []
    for g in GND[c["name"]]:
        sh, x, y, z, qx, qy, qz, qw, sx, sy, sz = g
        q = Quaternion((qw, qx, qy, qz)); R = q.to_matrix(); h = Vector((sx, sy, sz)) / 2; b = len(V)
        if sh == "W":
            pts = [(-1, -1, -1), (1, -1, -1), (-1, -1, 1), (1, -1, 1), (-1, 1, 1), (1, 1, 1)]; fc = [(0, 1, 3, 2), (2, 3, 5, 4), (0, 4, 5, 1), (0, 2, 4), (1, 5, 3)]
        elif sh == "C":
            n = 12; pts = [(sg, math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for sg in (-1, 1) for k in range(n)]
            fc = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
        else:
            pts = [(a, b_, d) for a in (-1, 1) for b_ in (-1, 1) for d in (-1, 1)]; fc = BOXF
        for p in pts:
            V.append(s2b(R @ Vector((p[0] * h.x, p[1] * h.y, p[2] * h.z)) + Vector((x, y, z)), c))
        F += [tuple(b + i for i in f) for f in fc]
    if not c.get("wall") and c["name"] != "H1":             # 둘레 흙바닥(지형)은 안 뽑히므로 판으로 대신
        rb(mesh_ob("P", [Vector((x, y, z)) for x in (-300, 300) for y in (-300, 300) for z in (-40, -0.35)], BOXF), "PASSIVE", "CONVEX_HULL", 0.9)
        b = len(V); V += [Vector((x, y, -0.36)) for x, y in ((-260, -260), (260, -260), (260, 260), (-260, 260))]; F.append((b, b + 1, b + 2, b + 3))
    ob = mesh_ob("G", V, F); rb(ob, "PASSIVE", "MESH", 0.9)
    a = math.radians(c["ang"]); d = MAP @ Vector((math.cos(a), 0, math.sin(a))); l = MAP @ Vector((-math.sin(a), 0, math.cos(a)))
    W = c["W"] + (0.3 if c.get("wall") else 5.0)
    M0 = Matrix((d, l, Vector((0, 0, 1)))).transposed()

    def wall(cx, cy, hx, hy):
        vs = [M0 @ Vector((cx + i * hx, cy + j * hy, k * 40 - 5)) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
        rb(mesh_ob("W", vs, BOXF), "PASSIVE", "CONVEX_HULL", 0.05)
    for sg in (1, -1):
        if not (sg == 1 and "s" in c["frm"]):                  # 옆길(+Z)에서 들어오는 곳은 그쪽 벽을 비움
            wall(0, sg * (W + 4), 200, 4)
        if c["W"] < 11:                                        # 좁은 언덕길은 앞뒤도 막음
            wall(sg * (c["L"] + 12), 0, 4, 40)
    for x0, x1, z0, z1 in c["keep"]:                           # 비워 둘 자리는 보이지 않는 벽으로 막음
        vs = [s2b((x, y, z), c) for x in (x0, x1) for y in (c["y"] - 5, c["y"] + 40) for z in (z0, z1)]
        rb(mesh_ob("K", vs, BOXF), "PASSIVE", "CONVEX_HULL", 0.05)
    return d, l


def heights(c):
    """길 높이 찾기용 (광선)"""
    from mathutils.bvhtree import BVHTree
    me = bpy.data.objects["G"].data
    return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def car(kind, M, vel, t0, i, w=(0, 0, 0)):
    """vel 로 움직이다가 t0 초에 물리로 넘김"""
    par = bpy.data.objects.new("Car%02d" % i, bpy.data.meshes.new("p")); sc.collection.objects.link(par)
    par.data.from_pydata([(0, 0, 0), (0.1, 0, 0), (0, 0.1, 0), (0, 0, 0.1)], [], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)])
    com = Vector((0, 0, 2.4)); hs = INFO[kind]["hulls"]
    f1 = 3
    par.rotation_mode = "QUATERNION"
    for k in (0, 1, 2, 3):
        t = k / FPS; q = Quaternion(Vector(w).normalized(), Vector(w).length * t) if Vector(w).length > 0 else Quaternion()
        par.location = M @ com + Vector(vel) * t; par.rotation_quaternion = q @ M.to_quaternion()
        par.keyframe_insert("location", frame=1 + k); par.keyframe_insert("rotation_quaternion", frame=1 + k)
    rb(par, "ACTIVE", "COMPOUND", 0.42, 1500 if "Van" in kind or "Pickup" in kind else 1150)
    for n, pts in enumerate(hs):
        ch = mesh_ob("h", [Vector((p[0] * 0.975, p[1] * 0.97, p[2])) - com for p in pts], [])
        bm_hull(ch); ch.parent = par; rb(ch, "ACTIVE", "CONVEX_HULL", 0.42)
    par.rigid_body.kinematic = True; par.rigid_body.keyframe_insert("kinematic", frame=1)
    par.rigid_body.kinematic = True; par.rigid_body.keyframe_insert("kinematic", frame=1 + f1)
    par.rigid_body.kinematic = False; par.rigid_body.keyframe_insert("kinematic", frame=2 + f1)
    return par, com


def bm_hull(ob):
    import bmesh
    bm = bmesh.new(); [bm.verts.new(v.co) for v in ob.data.vertices]; bmesh.ops.convex_hull(bm, input=bm.verts); bm.to_mesh(ob.data); bm.free()


def plan(c, rng):
    """어떤 차가 어떤 상태로 어디서 오는지"""
    n = c["n"]; types = ["Sedan", "Hatch", "Pickup", "Van"]; out = []; pool = []
    while len(pool) < n + 4:
        t = types[:]; rng.shuffle(t); pool += t
    last = {}
    for i in range(n):
        role = "core" if i < c["core"] else "chain"; typ = pool[i]
        out.append(dict(role=role, typ=typ))
    ch = [o for o in out if o["role"] == "chain"]
    late = ch[max(0, len(ch) - 2 * (c["roll"] + c["side"] + c["climb"]) - 1):] if ch else []
    pick = out[:c["core"]][:] + ch
    k = c["roll"]; cand = (late or pick)[:]; rng.shuffle(cand)
    if c["core"] and k and n <= 4:
        cand = [out[0]] + [x for x in cand if x is not out[0]]
    for o in cand[:k]:
        o["role"] = "roll"
    rest = [o for o in (late + ch) if o["role"] == "chain"]
    for o in rest[:c["side"]]:
        o["role"] = "side"
    rest = [o for o in (late[::-1] + ch) if o["role"] == "chain"]
    for o in rest[:c["climb"]]:
        o["role"] = "climb"
    for o in out:
        r = o["role"]
        o["st"] = {"core": rng.choice(["Side", "Side", "Front", "Rear"]), "roll": "Roof", "side": rng.choice(["Side", "Roof"]), "climb": rng.choice(["Front", "Front", "Crash"]),
                   "chain": rng.choice(["Front", "Front", "Rear", "Crash", "Crash", "Side"])}[r]
    chain = [o for o in out if o["role"] == "chain"]
    for o in chain[-max(1, len(chain) // 4):]:
        o["st"] = rng.choice(["Rust", "Crash", "Rust"])
    for o in out[:c["burn"]]:
        if o["role"] in ("core", "chain"):
            o["st"] = "Burnt"
    seen = {}
    for o in out:
        ps = PAINT[o["typ"]][:]; rng.shuffle(ps); ps.sort(key=lambda p: seen.get((o["typ"], o["st"], p), 0) * 3 + seen.get((o["typ"], p), 0))
        o["paint"] = "V" if o["st"] == "Burnt" else ps[0]
        seen[(o["typ"], o["st"], o["paint"])] = seen.get((o["typ"], o["st"], o["paint"]), 0) + 1; seen[(o["typ"], o["paint"])] = seen.get((o["typ"], o["paint"]), 0) + 1
    return out


def run(c, seed):
    reset(); rng = random.Random(seed * 1009 + sum(map(ord, c["name"]))); d, l = ground(c); tree = heights(c)
    up = Vector((0, 0, 1)); cars = []; P = plan(c, rng)
    slow = c["W"] < 11

    def gz(p):
        h = tree.ray_cast(p + up * 14, -up); return (h[0].z, h[1]) if h[0] else (None, None)
    def inkeep(p, m=8):
        X, Z = -p.x + c["x"], p.y + c["z"]
        return any(x0 - m < X < x1 + m and z0 - m < Z < z1 + m for x0, x1, z0, z1 in c["keep"])
    lanes = max(1, int(c["W"] * 2 // 13.5)); dist = {}
    for i, o in enumerate(P):
        kind = "Wreck_%s_%s" % (o["typ"], o["st"]); r = o["role"]
        if r == "core" or (r == "roll" and i < c["core"]):
            u = (i - (c["core"] - 1) / 2) * (25 if c["core"] < 4 else 23) + rng.uniform(-2, 2); v = rng.uniform(-0.45, 0.45) * c["W"] * (0.5 if slow else 1)
            if c["keep"]:
                v = rng.uniform(-0.75, 0.2) * c["W"] if c["name"].startswith("W") else v
            p = d * u + l * v
            while inkeep(p, 13) and abs(v) < 60:
                v -= 3 if (MAP @ Vector((0, 0, 1))).dot(l) > 0 else -3; p = d * u + l * v
            z, _ = gz(p); z = 0 if z is None else z
            hd = d if rng.random() < 0.5 else -d; yaw = math.radians(rng.choice([-1, 1]) * (rng.uniform(10, 30) if slow else rng.uniform(35, 95))); vel = Vector((0, 0, 0)); lift = 1.9 if c.get('wall') else 0.35; roll = 0; pit = 0
            if r == "roll":
                roll = math.pi + rng.uniform(-0.2, 0.2); lift = 8.8
        else:
            fr = rng.choice(c["frm"]) if len(c["frm"]) > 1 else c["frm"]; dist.setdefault(fr, []).append(i); k = len(dist[fr]) - 1
            sg = 1 if fr == "+" else -1
            if fr == "s":
                hd = MAP @ Vector((0, 0, -1)); lat = MAP @ Vector((1, 0, 0)); far = 34 + 30 * k; p = -hd * far + lat * rng.uniform(-8, 8)
            else:
                hd = d * sg; ln = (k % lanes) - (lanes - 1) / 2; far = 30 + c["core"] * 9 + (k // lanes) * 31 + rng.uniform(0, 9)
                far = min(far, c["L"] + 62)
                off = l * (ln * (18.4 if c['name'][0] == 'O' else 13.2) + rng.uniform(-2, 2) * (0.6 if c['name'][0] == 'O' else 1)); p = -hd * far + off; near = gz(-hd * 14 + off)[0] or 0
                while far > 26:                                # 건물 안·길 밖에서 출발하지 않게
                    zz = [gz(-hd * (far + e) + off)[0] for e in (-13, 0, 13)]
                    if all(q is not None and abs(q - near) < 1.2 + 0.2 * far for q in zz) and max(zz) - min(zz) < 5:
                        hit = tree.ray_cast(-hd * 14 + off + up * (near + 4.5), (-hd * (far - 14) + up * (zz[1] - near)).normalized(), far)
                        if not hit[0]:
                            break
                    far -= 5
                if c["keep"]:                                 # 비워 둘 자리와 겹치면 옆으로
                    for sh in (0, -7, 7, -14, 14, -21, 21, -28, 28):
                        if not inkeep(-hd * far + off + l * sh, 6.5):
                            off = off + l * sh; break
                p = -hd * far + off
                if slow:
                    far = min(far, c["L"] - 6) * rng.uniform(0.5, 1); p = -hd * far + l * rng.uniform(-1, 1)
            z, _ = gz(p); z = 0 if z is None else z; lift = 0.35; roll = pit = 0; yaw = math.radians(rng.uniform(-13, 13) * (0.4 if slow else 1))
            sp = (52 if slow else 66) + 0.62 * far + rng.uniform(-8, 14); vel = Matrix.Rotation(yaw * 0.6, 3, "Z") @ hd * sp
            if r == "roll":
                roll = math.pi + rng.uniform(-0.6, 0.6); lift = 10.5 + rng.uniform(0, 2); vel = vel * 0.75
            elif r == "side":
                roll = rng.choice([-1, 1]) * (math.pi / 2 + rng.uniform(-0.1, 0.25)); lift = 9; vel = vel * 0.7
            elif r == "climb":
                pit = -math.radians(rng.uniform(9, 17)); lift = 6.0 + rng.uniform(0, 2.0); vel = vel * 1.12 + up * 12
        if slow and r != "core":
            vel = vel * 0.45; lift += 1.6 + 8.5 * sum(1 for q in cars if (Vector((p.x, p.y)) - q).length < 28)
        elif r not in ("core",) and vel.length > 1:
            for q in cars:
                if (Vector((p.x, p.y)) - q).length < 27:
                    p = p - hd.normalized() * 28 if gz(p - hd.normalized() * 28)[0] is not None else p; lift += 0 if abs((Vector((p.x, p.y)) - q).length) >= 27 else 9
        cars.append(Vector((p.x, p.y))); z, _ = gz(p); z = 0 if z is None else z
        fwd = hd.normalized(); R0 = Matrix((fwd, up.cross(fwd), up)).transposed()
        # 길 기울기에 맞춤
        zf = gz(p + fwd * 9)[0]; zb = gz(p - fwd * 9)[0]
        slope = math.atan2(zf - zb, 18) if zf is not None and zb is not None and abs(zf - zb) < 8 else 0
        R = R0 @ Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-slope + pit, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
        M = Matrix.Translation(Vector((p.x, p.y, z + lift))) @ R.to_4x4()
        wv = (0, 0, 0)
        if r == "roll" and vel.length > 1:
            wv = tuple(fwd * rng.uniform(-2.2, 2.2))
        ob, com = car(kind, M, vel, 0, i, wv); o["ob"] = ob; o["com"] = com; o["kind"] = kind
    prev = {}
    for f in range(1, END + 1):
        sc.frame_set(f)
        if f == END - 30:
            dg = bpy.context.evaluated_depsgraph_get(); prev = {i: o["ob"].evaluated_get(dg).matrix_world.copy() for i, o in enumerate(P)}
    dg = bpy.context.evaluated_depsgraph_get(); res = []; bad = 0; score = 0; note = []
    a = math.radians(c["ang"]); us, ys = [], []
    for i, o in enumerate(P):
        m = o["ob"].evaluated_get(dg).matrix_world.copy(); mv = (m.translation - prev[i].translation).length
        org = m @ Matrix.Translation(-o["com"]); t = m.translation; upz = (m.to_3x3() @ up).z; g, _ = gz(Vector((t.x, t.y, 0)) if abs(t.z) < 14 else t)
        u, v = t.dot(d), t.dot(l); gap = t.z - (g if g is not None else 0)
        if mv > 0.25: score -= 3; note.append("움직임%d:%.1f" % (i, mv))
        if t.z < -30 or gap < -1 or gap > 17 or abs(v) > c["W"] + 6: score -= 14; note.append("벗어남%d" % i); bad += 1
        if abs(u) > c["L"] * 1.6 + 14: score -= 4; note.append("멀다%d" % i)
        if upz < -0.5: score += 3 if o["role"] == "roll" else 0
        elif abs(upz) < 0.5: score += 2 if o["role"] == "side" else 0.5
        if 0.5 < upz < 0.985 and o["role"] in ("climb", "chain", "core"): score += 1.0
        if abs((m.to_3x3() @ Vector((1, 0, 0))).z) > 0.6: score -= 20; note.append('세워짐%d' % i)
        if gap > 11.5: score -= 4
        us.append(u); q = org.to_quaternion(); w = Vector((-org.translation.x + c["x"], org.translation.z + c["y"], org.translation.y + c["z"]))
        # Blender 회전 → Studio 회전 (MAP 은 대칭 행렬이라 역 = 자신)
        Rs = MAP.transposed() @ org.to_3x3().normalized() @ MAP
        res.append(dict(kind=o["kind"], paint=o["paint"], role=o["role"], up=round(upz, 2), gap=round(gap, 1), p=[round(x, 3) for x in w], R=[round(Rs[r_][c_], 5) for r_ in range(3) for c_ in range(3)]))
    nb = sum(1 for i, o in enumerate(P) if min([(P[j]["ob"].evaluated_get(dg).matrix_world.translation - o["ob"].evaluated_get(dg).matrix_world.translation).length for j in range(len(P)) if j != i] or [0]) < 24)
    score += 6 * nb / len(P)
    return score, bad, res, note


os.makedirs(OUT, exist_ok=True)
for c in want:
    t = time.time(); best = None
    for s in range(1 + int(os.environ.get('SEED0', 0)), SEEDS + 1 + int(os.environ.get('SEED0', 0))):
        try:
            r = run(c, s)
        except Exception as e:
            import traceback; traceback.print_exc(); continue
        if best is None or r[0] > best[0]:
            best = r + (s,)
    if not best:
        print("FAIL", c["name"], flush=True); continue
    cnt = [sum(1 for q in best[2] if q["up"] < -0.5), sum(1 for q in best[2] if abs(q["up"]) <= 0.5), sum(1 for q in best[2] if 0.5 < q["up"] < 0.985)]
    json.dump(dict(name=c["name"], seed=best[4], cars=best[2]), open(OUT + "\\%s.json" % c["name"], "w"))
    NOTE = best[3]
    print("SIM %s 시드%d 점수%.1f 대수%d 뒤집힘%d 옆%d 기움%d 벗어남%d %s %.0fs" % (c["name"], best[4], best[0], len(best[2]), *cnt, best[1], " ".join(best[3][:6]), time.time() - t), flush=True)
