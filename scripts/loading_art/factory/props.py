# 길 소품과 몬스터 (scene.py 가 불러 씀). 자동차·풀·포트홀은 게임 맵의 그 자리에 우리 원본 모양으로 바꿔 놓음 (맵 것은 친구 계정 소유라 못 읽음).
rg = random.Random(11)
_kits = {}


def kit(path):
    if path in _kits:
        return _kits[path]
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, path)); out = {}
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type == "MESH":
            me = o.data; me.transform(o.matrix_world.to_3x3().to_4x4()); out[o.name.split(".")[0]] = me
        bpy.data.objects.remove(o)
    _kits[path] = out
    return out


def alpha_mat(name, tex, nor=None, rough=0.8, rt=None, tint=None, spec=0.5, keep=1.0):
    if name in _mats:
        return _mats[name]
    n = N(name); t = n.tex(tex); col = t.outputs["Color"]
    n.set(Base_Color=n.mix(col, tint, 1.0, "MULTIPLY") if tint else col, Specular_IOR_Level=spec); n.link(t.outputs["Alpha"], n.b.inputs["Alpha"])
    if nor:
        n.normal(n.tex(nor, True).outputs["Color"])
    n.set(Roughness=n.tex(rt, True).outputs["Color"] if rt else rough)
    return n.m


def put(me, mat, M, where="Props"):
    """M = 장면 행렬"""
    if not me.materials or me.materials[0] is not mat:
        if me.users > 0:
            me = me.copy()
        me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new("K_" + me.name, me); o.matrix_world = M; coll(where).objects.link(o)
    return o


_same = {}


def putk(path, name, mat, x, z, rot=0.0, s=1.0, y=0.0, where="Props", tilt=(0, 0)):
    """Roblox (x, z) 자리에 놓기. rot = 장면 기준 도"""
    k = (path, name, mat.name)
    if k not in _same:
        me = kit(path)[name].copy(); me.materials.clear(); me.materials.append(mat); _same[k] = me
    s = s if isinstance(s, (tuple, list)) else (s, s, s); p = rb(x, z, y)
    M = Matrix.Translation(p) @ Euler((math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))
    return put(_same[k], mat, M, where)


RDIR = Vector((-1, -1)).normalized(); RORG = Vector((px + pz - 1811, px + pz + 1811)) / 2; RN = Vector((-RDIR.y, RDIR.x))      # 대각선 길: 방향, 기준점(가운데 줄), 옆(+ = 진행 방향의 왼쪽)
RSIDE = 1 if rb(*(RORG + RN)).x > rb(*RORG).x else -1
ROADROT = math.degrees(math.atan2(*(lambda v: (v.y, v.x))((rb(*(RORG + RDIR * 10)) - rb(*RORG)).to_2d()))) - 90   # 길 방향이 장면 +Y 에서 돌아간 각


def road(a, b):
    """길 앞으로 a, 오른쪽으로 b → Roblox (x, z)"""
    p = RORG + RDIR * a + RN * (b * RSIDE); return p.x, p.y


m1 = alpha_mat("k_rd1", t1("rd1_c"), t1("rd1_n"), 0.85, tint=(0.8, 0.78, 0.8)); m2 = alpha_mat("k_rd2", t1("rd2_c"), t1("rd2_n"), 0.85, tint=(0.8, 0.78, 0.8))
mp = alpha_mat("k_pud", t1("pud_c"), t1("pud_n"), 0.05, rt=t1("pud_r"), spec=0.9); mw = alpha_mat("k_pawhite", t1("paint_c"), rough=0.7, tint=(0.62, 0.58, 0.52))
_w = _mats["k_pawhite"]; _x = _w.node_tree; _b = next(q for q in _x.nodes if q.type == "BSDF_PRINCIPLED"); _n = object.__new__(N); _n.m, _n.nt, _n.b = _w, _x, _b      # 차선: 군데군데 닳아 없어지게
_al = _b.inputs["Alpha"].links[0].from_socket; _n.link(_n.math("MULTIPLY", _al, _n.math("SUBTRACT", 1.0, _n.math("MULTIPLY", _n.math("ADD", _n.noise(_n.pos(2.6), 1.0, 6, 0.72, 0.44, 0.56), _n.noise(_n.pos(0.35), 1.0, 4, 0.7, 0.50, 0.62)), 0.72))), _b.inputs["Alpha"])
gr = []
for i, h in enumerate(("7b7440", "8a7d4c", "666a3a")):         # 역광에 비치는 마른 풀
    x = N("k_grass%d" % i); x.set(Base_Color=srgb(h), Roughness=0.75); tr, mx = x.new("ShaderNodeBsdfTranslucent"), x.new("ShaderNodeMixShader"); tr.inputs[0].default_value = (0.40, 0.30, 0.10, 1); mx.inputs[0].default_value = 0.45
    o_ = next(q for q in x.nt.nodes if q.type == "OUTPUT_MATERIAL"); x.link(x.b.outputs[0], mx.inputs[1]); x.link(tr.outputs[0], mx.inputs[2]); x.link(mx.outputs[0], o_.inputs[0]); gr.append(x.m)
RD1, RD2, PD, RP, NG = r"roaddmg\RoadDamage_Kit1.fbx", r"roaddmg\RoadDamage_Kit2.fbx", r"puddle\Puddle_Kit11.fbx", r"roadpaint\RoadPaint_Kit6.fbx", r"nature\Nature_Kit10.fbx"

# 맵에 있던 자리: 차선 → 닳은 차선 판
nl = 0
for p in S.j["parts"]:
    if p["k"] == "W/CityRoadNetwork/RoadMarkings":
        M = cf(p["c"]); q = MW @ M.translation; s = p["s"]
        if q.y < -6 - max(s[0], s[2]) / 2 or q.length > 420 or abs(q.x) > max(q.y, 0) * HT * 1.1 + 24:
            continue
        L = max(s[0], s[2]); W = min(s[0], s[2]); ax = Vector((1, 0, 0)) if s[0] >= s[2] else Vector((0, 0, 1))
        dv = (MW.to_3x3() @ (M.to_3x3() @ ax)); rot = math.degrees(math.atan2(dv.y, dv.x)) - 90
        if W > 1.5:
            nm = "RP_Cross_" + rg.choice("ABCDEFGH"); sc_ = (W / 2.5, L / 9.2, 1)
        else:
            nm = "RP_Mid_" + rg.choice("ABCDEFGH") if L > 11 else "RP_Dash10_" + rg.choice("ABCDEFGHIJ"); sc_ = (max(W, 0.45) / 0.55, L / (12 if L > 11 else 10.4), 1)
        k = (RP, nm, "k_pawhite")
        if k not in _same:
            me = kit(RP)[nm].copy(); me.materials.clear(); me.materials.append(mw); _same[k] = me
        put(_same[k], mw, Matrix.Translation((q.x, q.y, 0.014)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Diagonal((*sc_, 1)), "Decal"); nl += 1
# 자동차 → 우리 폐차 (같은 자리·방향)
WK = {"Glass": ("1a2022", 0.1, 0), "GlassCrack": ("39403f", 0.4, 0), "Interior": ("17140f", 0.9, 0), "Light": ("6a665c", 0.3, 0), "TailLight": ("3a0d08", 0.3, 0), "Metal": ("4a3626", 0.6, 0.6), "Trim": ("151412", 0.8, 0),
      "Hub": ("54483c", 0.6, 0.5), "Tire": ("131211", 0.9, 0)}
nc = 0; PAINT = {"Sedan": ("Red", "White", "Blue"), "Hatch": ("Green", "Yellow", "White"), "Pickup": ("Blue", "Gray", "Red"), "Van": ("White", "Beige", "Sky")}
for nm, ps in failed.items():
    if not (nm.startswith("Car_") and nm.endswith("_Paint")):
        continue
    for p in ps:
        ty = {"Sedan": "Sedan", "Hatch": "Hatch", "Truck": "Pickup"}.get(nm.split("_")[1], "Van"); M = cf(p["c"]); q = MW @ M.translation; dv = MW.to_3x3() @ (M.to_3x3() @ Vector((1, 0, 0))); rot = math.degrees(math.atan2(dv.y, dv.x)); va = rg.choice(("Rust", "Crash", "Rust", "Front")); co_ = rg.choice(PAINT[ty])
        for n, me in kit(r"wreck\Wreck_%s_%s.fbx" % (ty, va)).items():
            tg = n.split("_")[-1]
            if tg == "Body":
                kn = "k_w%s_%s" % (ty, co_)
                if kn not in _mats:
                    x = N(kn); x.set(Base_Color=x.tex(t1("w%s_%s" % (ty, co_))).outputs["Color"], Roughness=x.tex(t1("w%s_r" % ty), True).outputs["Color"], Metallic=0.15); x.normal(x.tex(t1("w%s_n" % ty), True).outputs["Color"])
                m = _mats[kn]
            else:
                c_ = WK.get(tg, WK["Metal"]); m = flat("k_wk_" + tg, srgb(c_[0]), c_[1], c_[2])
            put(me, m, Matrix.Translation((q.x, q.y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z"))
        nc += 1


def tuft(x, z, y, s, n=4, r=1.1):
    s *= 0.6 if rb(x, z).length < 45 else 1.0
    for _ in range(n):
        putk(NG, rg.choice(("RG_Tuft_A", "RG_Tuft_C", "RG_Patch_A", "RG_Tuft_B", "RG_Tuft_A")), rg.choice(gr), x + rg.gauss(0, r), z + rg.gauss(0, r), rg.uniform(0, 360), s * rg.uniform(0.6, 1.05), y - 0.05)


for p in failed.get("Foliage_GrassClump_Grass", []):
    y = p["c"][1] - p["s"][1] / 2; tuft(p["c"][0], p["c"][2], 0.5 if y > 0.2 else 0.0, 1.25)
# 이 길에 새로 깐 것 (맵의 대각선 길은 비어 있음): 균열·구멍·자갈·웅덩이·연석 풀
for K, n, m, a, b, r, s in [(RD2, "RD_Crack_D", m2, 7, -6, 20, 1.5), (RD2, "RD_Crack_A", m2, 13, 5, 70, 1.6), (RD1, "RD_Pothole_C", m1, 22, 8.5, 10, 1.0), (RD2, "RD_Crack_C", m2, 26, -8, 120, 1.7), (RD2, "RD_Crack_F", m2, 34, 2, 160, 1.8),
                            (RD1, "RD_Pothole_B", m1, 44, -7, 0, 1.3), (RD2, "RD_Gravel_D", m2, 17, -10, 0, 1.2), (RD2, "RD_Gravel_B", m2, 30, 11, 60, 1.2), (RD2, "RD_Debris_B", m2, 48, 8, 40, 1.3),
                            (RD2, "RD_Crack_D", m2, 58, 3, 45, 1.9), (RD2, "RD_Gravel_A", m2, 9, 9, 0, 1.2), (RD1, "RD_Pothole_D", m1, 70, 4, 0, 1.5), (RD2, "RD_Crack_A", m2, 84, -5, 10, 2.0), (RD2, "RD_Debris_A", m2, 38, -12, 0, 1.0)]:
    x, z = road(a, b); putk(K, n, m, x, z, r, s, 0.03, "Decal")
for n, a, b, r, s in [("PD_Large_A", 16, -3.5, 14, 1.25), ("PD_Mid_B", 20.0, 5.6, 60, 1.2), ("PD_Rut_A", 40, -3, 4, 1.9), ("PD_Small_A", 9.5, 7.5, 20, 0.9), ("PD_Gutter_B", 33, 12.0, 90 + ROADROT, 1.6), ("PD_Large_A", 60, -6, 170, 2.0), ("PD_Mid_A", 82, 5, 0, 2.2), ("PD_Gutter_A", 52, -12.0, 90 + ROADROT, 1.8)]:
    x, z = road(a, b); putk(PD, n, mp, x, z, r, (s, s, 1), 0.045, "Decal")
for i in range(150):
    a = rg.uniform(4, 190); sd = rg.choice((-1, 1)); x, z = road(a, sd * (13.6 + rg.uniform(-0.5, 0.3)) if rg.random() < 0.7 else sd * rg.uniform(26, 34)); k = rg.choice(("RG_Line_A", "RG_Line_B", "RG_Tuft_B", "RG_Tuft_A", "RG_Patch_A"))
    putk(NG, k, rg.choice(gr), x, z, ROADROT + rg.uniform(-20, 20) + (90 if "Line" in k else rg.uniform(0, 360)), rg.uniform(0.55, 1.15), 0.0 if a and abs((Vector((x, z)) - RORG).dot(RN)) < 14 else 0.48)
print("차선", nl, "자동차", nc, "길 회전", round(ROADROT, 1), flush=True)

# ---------- 몬스터 ----------
Z0 = (0, 0, 0)
POSE = {
    "walk": {"LowerTorso": ((0, -0.10, 0), (0, 0, 0)), "UpperTorso": (Z0, (-14, 6, 5)), "Head": (Z0, (-2, -10, 9)), "LeftUpperArm": (Z0, (20, 0, -7)), "LeftLowerArm": (Z0, (22, 0, 0)), "RightUpperArm": (Z0, (4, 0, 10)), "RightLowerArm": (Z0, (8, 0, 0)),
             "LeftUpperLeg": (Z0, (24, 0, -3)), "LeftLowerLeg": (Z0, (-12, 0, 0)), "LeftFoot": (Z0, (-10, 0, 0)), "RightUpperLeg": (Z0, (-14, 0, 4)), "RightLowerLeg": (Z0, (-20, 0, 0)), "RightFoot": (Z0, (22, 0, 0))},
    "stand": {"LowerTorso": (Z0, (0, 0, 0)), "UpperTorso": (Z0, (-9, -8, -4)), "Head": (Z0, (-14, 6, -10)), "LeftUpperArm": (Z0, (8, 0, -10)), "LeftLowerArm": (Z0, (14, 0, 0)), "RightUpperArm": (Z0, (10, 0, 12)), "RightLowerArm": (Z0, (12, 0, 0)),
              "LeftUpperLeg": (Z0, (6, 0, -7)), "LeftLowerLeg": (Z0, (-5, 0, 0)), "RightUpperLeg": (Z0, (-3, 0, 8)), "RightLowerLeg": (Z0, (-4, 0, 0))},
    "drag": {"LowerTorso": ((0, -0.15, 0), (0, 0, 4)), "UpperTorso": (Z0, (-20, -10, 7)), "Head": (Z0, (8, 14, 6)), "LeftUpperArm": (Z0, (34, 0, -6)), "LeftLowerArm": (Z0, (30, 0, 0)), "RightUpperArm": (Z0, (-12, 0, 12)), "RightLowerArm": (Z0, (6, 0, 0)),
             "LeftUpperLeg": (Z0, (-18, 0, -5)), "LeftLowerLeg": (Z0, (-22, 0, 0)), "LeftFoot": (Z0, (24, 0, 0)), "RightUpperLeg": (Z0, (22, 0, 5)), "RightLowerLeg": (Z0, (-10, 0, 0)), "RightFoot": (Z0, (-10, 0, 0))}}
MONS = []
if OPT.get("mon", "1") == "1":
    for kind, a, b, yaw, pose, sc_ in json.load(open(os.path.join(HERE, "mons.json"), encoding="utf-8")):
        x, z = road(a, b); q = rb(x, z, 0.0 if abs(b) < 13.5 else 0.5); monster(S, kind, POSE[pose], Matrix.Translation(q) @ Matrix.Rotation(math.radians(180 + yaw), 4, "Z"), sc_, glow=1.0, tag="mon_" + kind)
        MONS.append((q.x, q.y))
        print("몬스터", kind, "거리", round(q.y), "옆", round(q.x), flush=True)

# 떠 있거나 물건 속에 든 풀 빼기 (check_geo.py 가 적어 둔 번호)
_gs = os.path.join(HERE, "grass_skip.json")
if os.path.exists(_gs) and OPT.get("check") != "save":
    RG = [o for o in coll("Props").objects if "RG_" in o.name]; ix = json.load(open(_gs)); print("풀", len(RG), "뺌", len(ix), flush=True)
    for i in ix:
        bpy.data.objects.remove(RG[i])
