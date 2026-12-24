# 칼 든 사람: R15 몸(게임 것) + 고철 판 조끼(게임 것) + 기사의 검(게임 것). 팔다리는 두 마디 역운동으로 자세를 잡음 (thumb_lib 먼저 exec)
import random, bmesh
VEST = {"Vest_Pauldron": ("LeftUpperArm", (-0.0620, 0.3139, 0.0018)), "Vest_Belt": ("LowerTorso", (0, -0.1163, -0.1016)),
        "Vest_Cloth": ("UpperTorso", (0, 0.0099, 0.0171)), "Vest_Metal": ("UpperTorso", (0, -0.1146, -0.0458))}
CLOTH = {"UpperTorso": "2c3546", "LowerTorso": "23262e", "UpperArm": "2c3546", "LowerArm": "2c3546", "Hand": "b98a68",
         "UpperLeg": "2f3238", "LowerLeg": "2f3238", "Foot": "2a211b"}


def limb_frame(a, b, fwd):
    """a→b 를 로컬 -Y 로 하는 회전 (fwd = 로컬 -Z 가 볼 쪽)."""
    y = (a - b).normalized()
    z = -(fwd - y * fwd.dot(y)).normalized()
    x = y.cross(z)
    return Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))


def ik(s, t, l1, l2, pole):
    d = t - s
    n = min(max(d.length, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    u = d.normalized()
    t = s + u * n
    a = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    p = (pole - u * pole.dot(u)).normalized()
    return s + u * a + p * h, t


def head_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.585, radius2=0.585, depth=1.18)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4], offset=0.2, segments=6, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new("Head"); bm.to_mesh(me); bm.free(); me.shade_smooth()
    return me


def hair_mesh(seed=4):
    """머리카락: 끝이 뾰족한 덩어리를 정수리에서 아래로 겹쳐 심음 (Blender 축, 머리 가운데 기준, 얼굴 = +Y)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    # 속 껍질: 얼굴 쪽을 뺀 머리덮개
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.68)
    for v in bm.verts:
        v.co.z = v.co.z * 0.98 + 0.06
    kill = [f for f in bm.faces if f.calc_center_median().z < -0.34 or (f.calc_center_median().y > 0.34 and f.calc_center_median().z < 0.26)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")

    def clump(base, direc, down, length, w):
        prev, side = None, direc.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
        p, d = base.copy(), direc.normalized()
        n = 7
        for i in range(n + 1):
            k = i / n
            ww = w * (0.75 + 0.6 * math.sin(k * 2.2)) * (1 - k ** 2.6) + 0.004
            up = side.cross(d).normalized()
            ring = [bm.verts.new(p + side * ww), bm.verts.new(p + up * ww * 0.55), bm.verts.new(p - side * ww), bm.verts.new(p - up * ww * 0.35)]
            if prev:
                for a in range(4):
                    bm.faces.new((prev[a], prev[(a + 1) % 4], ring[(a + 1) % 4], ring[a]))
            prev = ring
            p += d * (length / n)
            d = (d + down * 0.33).normalized()
    for lvl, (cnt, z, r, L, w) in enumerate([(9, 0.62, 0.20, 0.72, 0.17), (13, 0.46, 0.46, 0.80, 0.17), (16, 0.20, 0.62, 0.78, 0.15), (15, -0.06, 0.65, 0.56, 0.13)]):
        for i in range(cnt):
            a = 2 * math.pi * (i + 0.5 * (lvl % 2)) / cnt + rng.uniform(-0.12, 0.12)
            c, s = math.cos(a), math.sin(a)
            if s > 0.55 and lvl > 1:
                continue
            base = Vector((c * r, s * r, z + rng.uniform(-0.05, 0.05)))
            out_ = Vector((c, s, 0.35 - 0.28 * lvl)) + Vector((rng.uniform(-.25, .25), rng.uniform(-.25, .25), 0))
            clump(base, out_, Vector((c * 0.10, s * 0.10, -1)), L * rng.uniform(0.85, 1.2), w * rng.uniform(0.85, 1.2))
    me = bpy.data.meshes.new("Hair"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50))
    return me


def build_player(S, A, root, torso=(0, 0, 0), hips=(0, -0.35, 0), hip_rot=(0, 0, 0), head=(0, 0, 0), grip=(-0.3, 0.1, -1.2), blade=(-0.62, 0.75, -0.2),
                 edge=(0, 0, 1), feet=(((-0.95, 0.35), 12), ((0.95, -0.35), -20)), hands=2, left=None, pole_r=(0.7, -1, 0.5), pole_l=(-0.7, -1, 0.5),
                 blade_glow=1.0, where="Player"):
    """root = 발바닥 높이 0 인 자리(Roblox 축). torso/head = 몸통·머리 회전(도), grip/blade = 몸통 기준 손잡이 자리·칼끝 방향."""
    V = Vector
    base = {p["n"]: p for p in S.j["parts"] if p["k"] == "rig"}
    G = {}
    LT = Matrix.Translation(V(hips) + V((0, 3.195 - 0.8, 0))) @ ang(*hip_rot)
    UT = LT @ Matrix.Translation((0, 0.2, 0)) @ ang(*torso) @ Matrix.Translation((0, 0.85, 0))
    G["LowerTorso"], G["UpperTorso"] = LT, UT
    HD = UT @ Matrix.Translation((0, 0.85, 0)) @ ang(*head) @ Matrix.Translation((0, 0.575, 0))
    bdir = V(blade).normalized()
    gp = V(grip)
    # 다리
    for side, sx, ((fx, fz), yaw) in (("Left", -1, feet[0]), ("Right", 1, feet[1])):
        hp = LT @ V((0.5 * sx, -0.1, 0))
        ft = Matrix.Translation((fx, 0.156, fz)) @ ang(0, yaw, 0)
        ank = ft @ V((0, 0.17, 0))
        fw = ft.to_3x3() @ V((0, 0, -1))
        kn, ank2 = ik(hp, ank, 1.12, 1.12, fw)
        ra, rb = limb_frame(hp, kn, fw), limb_frame(kn, ank2, fw)
        G[side + "UpperLeg"] = Matrix.Translation((hp + kn) / 2 + (hp - kn).normalized() * -0.02) @ ra
        G[side + "LowerLeg"] = Matrix.Translation((kn + ank2) / 2 + (kn - ank2).normalized() * -0.02) @ rb
        G[side + "Foot"] = ft
    # 팔 (몸통 로컬에서 풀고 몸통을 곱함)
    tg = {"Right": gp}
    if hands == 2:
        tg["Left"] = gp - bdir * 0.42
    elif left:
        tg["Left"] = V(left)
    for side, sx, pole in (("Right", 1, pole_r), ("Left", -1, pole_l)):
        s = V((1.47 * sx, 0.5, 0))
        t = tg.get(side, V((1.75 * sx, -0.95, 0.1)))
        l1, l2 = 0.66, 0.92
        far = (t - s).length - (l1 + l2 - 0.02)
        if far > 0:
            s = s + (t - s).normalized() * min(far, 0.45)      # 어깨를 조금 당김 (게임 동작에서도 쓰는 방법)
        el, wr = ik(s, t, l1, l2, V(pole))
        fw = V((0, 0, -1)) if abs((wr - el).normalized().z) < 0.9 else V((0, 1, 0))
        ra, rb = limb_frame(s, el, fw), limb_frame(el, wr, fw)
        G[side + "UpperArm"] = UT @ Matrix.Translation(s + (el - s).normalized() * 0.32) @ ra
        G[side + "LowerArm"] = UT @ Matrix.Translation(el + (wr - el).normalized() * 0.32) @ rb
        G[side + "Hand"] = UT @ Matrix.Translation(wr) @ rb
    for n, p in base.items():
        if n not in G or p.get("mi") is None:
            continue
        me = S.mesh(p, 40)
        if me is None:
            continue
        k = n.replace("Left", "").replace("Right", "")
        put("P_" + n, me, material("p_" + k, srgb(CLOTH[k]), rough=0.55 if k == "Hand" else 0.85), G[n], where)
    skin = material("p_skin", srgb(CLOTH["Hand"]), rough=0.55)
    put("P_Head", head_mesh(), skin, HD, where)
    put("P_Hair", hair_mesh(), material("p_hair", srgb("3a2a20"), rough=0.5), HD, where)
    for p in A.j["parts"]:
        if p["k"] != "vest":
            continue
        body, off = VEST[p["n"]]
        c, nr, rg, mt = [tex_path(x) for x in p["sa"]]
        put("P_" + p["n"], A.mesh(p, 40), material("vest_" + p["n"], tex=c, nor=nr, rtex=rg, mtex=mt), G[body] @ Matrix.Translation(off), where)
    # 검: 손잡이 로컬 +Y = 칼끝, 로컬 X = 날 폭
    e = V(edge)
    z = (e - bdir * e.dot(bdir)).normalized()
    x = bdir.cross(z)
    SW = Matrix(((x.x, bdir.x, z.x, gp.x), (x.y, bdir.y, z.y, gp.y), (x.z, bdir.z, z.z, gp.z), (0, 0, 0, 1)))
    SW = UT @ SW
    for p in S.j["parts"]:
        if p["k"] != "sword":
            continue
        t = tex_path(p["sa"][0])
        r, m = {"Blade": (0.32, 0.75), "Crystal": (0.2, 0.0), "Guard": (0.42, 0.7), "Handle": (0.7, 0.0)}[p["n"]]
        put("P_Sword_" + p["n"], S.mesh(p, 35), material("sword_" + p["n"], tex=t, rough=r, metal=m), SW @ cf(p["c"]), where)
    return G, SW, HD
