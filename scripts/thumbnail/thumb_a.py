# 썸네일 A안 "거신 앞의 한 사람" 렌더 (Blender 백그라운드, Cycles CPU)
#   D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python scripts/thumbnail/thumb_a.py -- 폭 높이 표본수 이름 [box|full]
# 결과 = exports/thumbnail/render/<이름>.npz (색·빛나는 부분·거리·가림판) → finish.py 가 하늘·안개·빛번짐·로고를 얹음
import sys, time
T0 = time.time()
HERE = r"D:\god\scripts\thumbnail"
sys.path.insert(0, HERE)
for _f in ("thumb_lib.py", "player.py", "boss.py", "street.py"):
    exec(open(HERE + "\\" + _f, encoding="utf-8").read())
import sky as SKY
arg = sys.argv[sys.argv.index("--") + 1:]
W_, H_, SPP, TAG = int(arg[0]), int(arg[1]), int(arg[2]), arg[3]
STAGE = arg[4] if len(arg) > 4 else "full"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- 배치 ----------
CAM = dict(loc=(0.0, -30.0, 1.5), pitch=8.0, yaw=0.0, lens=35.0)
PLAYER = dict(loc=(-8.8, -2.6, 0.0), yaw=-24.0)               # yaw - = 오른쪽(보스 쪽)을 봄
PLAYER_POSE = dict(torso=(-3, -4, 0), head=(5, -4, 0), hips=(0, -0.12, 0), hands=1, grip=(2.42, -0.42, -0.42), blade=(0.40, 0.90, -0.08), edge=(0.35, 0, 1),
                   left=(-2.25, -0.80, 0.15), feet=(((-1.3, -0.55), 18), ((1.3, 0.6), -22)))
BOSS = dict(loc=(8.4, 18.0, 0.0), yaw=-14.0)                  # yaw - = 사람 쪽으로 몸을 돌림
Z0 = (0, 0, 0)
BOSS_POSE = {"LowerTorso": ((0, -0.3, 0), (0, 0, 0)), "UpperTorso": (Z0, (-8, 6, 0)), "Head": (Z0, (-12, 6, 0)),
             "LeftUpperArm": (Z0, (14, 0, -24)), "LeftLowerArm": (Z0, (24, 0, 0)), "RightUpperArm": (Z0, (16, 0, 17)), "RightLowerArm": (Z0, (34, 0, 0)),
             "LeftUpperLeg": (Z0, (6, 0, -8)), "LeftLowerLeg": (Z0, (-10, 0, 0)), "LeftFoot": (Z0, (4, 0, 8)),
             "RightUpperLeg": (Z0, (10, 0, 8)), "RightLowerLeg": (Z0, (-14, 0, 0)), "RightFoot": (Z0, (4, 0, -8))}
STREET = dict(x=1.5, yaw=-3.0)                                # 길 가운데 줄과 방향
CROSS = (62, 150)                                             # 왼쪽 교차로 (길 방향 거리)
MIST = 900.0

STM = Matrix.Translation((STREET["x"], -30, 0)) @ Matrix.Rotation(math.radians(STREET["yaw"]), 4, "Z") @ Matrix.Translation((0, 30, 0))

# ---------- 사람·보스 ----------
S = Store("man.json", "geo.bin"); A = Store("arm.json", "arm.bin")
build_player(S, A, None, **PLAYER_POSE)
Tp = Matrix.Translation(PLAYER["loc"]) @ Matrix.Rotation(math.radians(PLAYER["yaw"]), 4, "Z")
for o in coll("Player").objects:
    o.matrix_world = Tp @ o.matrix_world
bx, by, _ = BOSS["loc"]
out, miss = build_boss(S, BOSS_POSE, Matrix.Translation((bx, 0, -by)) @ ang(0, 180 + BOSS["yaw"], 0), glow=0.42)
assert not miss, miss
low = {}
for o in coll("Boss").objects:
    if "Foot" in o.name:
        s = "L" if "Left" in o.name else "R"
        n = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get("co", n)
        m = np.array(o.matrix_world); low[s] = min(low.get(s, 99), float((n.reshape(-1, 3) @ m[2, :3] + m[2, 3]).min()))
print("보스 발바닥", low, flush=True)
dz = -min(low.values()) - 0.05
for o in coll("Boss").objects:
    o.matrix_world = Matrix.Translation((0, 0, dz)) @ o.matrix_world
# 푸른 칼빛: 날에 박힌 수정이 빛남 (게임 양손 라이트 색 0,110,240 + 흰)
cr = _mats["sword_Crystal"]; b = next(n for n in cr.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Emission Color"].default_value = (0.10, 0.42, 1.0, 1)
_n = cr.node_tree.nodes; _tc, _sx, _mr = _n.new("ShaderNodeTexCoord"), _n.new("ShaderNodeSeparateXYZ"), _n.new("ShaderNodeMapRange")   # 손잡이 끝 보석은 덜 빛나게
cr.node_tree.links.new(_tc.outputs["Object"], _sx.inputs[0]); cr.node_tree.links.new(_sx.outputs["Z"], _mr.inputs["Value"])
_mr.inputs["From Min"].default_value, _mr.inputs["From Max"].default_value, _mr.inputs["To Min"].default_value, _mr.inputs["To Max"].default_value = -1.9, -1.5, 0.4, 7.0
cr.node_tree.links.new(_mr.outputs["Result"], b.inputs["Emission Strength"])

# ---------- 거리 ----------
MT = mats()
ground(560, -40, CROSS)
rows = json.load(open(os.path.join(HERE, "street_a.json"), encoding="utf-8"))
dt = 0 if STAGE == "box" else 2
for r in rows["buildings"]:
    # side -1 = 왼쪽 줄(오른쪽을 봄), +1 = 오른쪽 줄. y = 길 방향 시작, 앞면은 가운데에서 36
    bays, depth = r["bays"], r["depth"]; x = 36 + r.get("back", 0)
    if r["side"] < 0:
        p, yaw = Vector((-x, r["y"], 0.98)), 90
    elif r["side"] > 0:
        p, yaw = Vector((x, r["y"] + bays * BAY, 0.98)), -90
    else:
        p, yaw = Vector((r["x"], r["y"], 0.98)), r.get("yaw", 0)
    building(STM @ p, yaw + STREET["yaw"], bays, depth, r["floors"], r["seed"], detail=min(dt, r.get("detail", 2)), collapse=r.get("collapse"), ivy_d=r.get("ivy", 0.7) if dt else 0,
             kinds=r.get("kinds"))
if STAGE != "box":
    exec(open(HERE + "\\props_a.py", encoding="utf-8").read())

# ---------- 빛 ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
eq = SKY.equirect(1024, 512); im = bpy.data.images.new("sky", 1024, 512, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(np.concatenate([eq, np.ones((512, 1024, 1))], -1).astype(np.float32).ravel())
nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im
bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.85


def light(kind, name, energy, color, d=None, loc=None, size=1.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    if kind == "SUN":
        l.angle = math.radians(size)
    elif kind == "AREA":
        l.shape = "DISK"; l.size = size
    else:
        l.shadow_soft_size = size
    if loc:
        o.location = loc
    if d is not None:
        o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    return o


sd = SKY.sun_dir()
light("SUN", "sun", 9.0, (1.0, 0.62, 0.30), d=-Vector(sd), size=2.0)
light("SUN", "fill", 0.85, (0.62, 0.76, 1.0), d=(0.25, 0.9, -0.35), size=60.0)     # 카메라 쪽의 넓고 푸른 하늘빛
PL = Vector(PLAYER["loc"])


def only(o, name):
    """이 빛은 한 묶음(사람 또는 보스)에만 닿게 함 (테두리 빛)"""
    o.light_linking.receiver_collection = coll(name); o.light_linking.blocker_collection = coll(name)


def aim(name, energy, color, src, dst, size, who):
    src, dst = Vector(src), Vector(dst); only(light("AREA", name, energy, color, d=dst - src, loc=src, size=size), who)


aim("p_rimL", 4200, (1.0, 0.60, 0.30), PL + Vector((-8, 9, 9)), PL + Vector((0, 0, 3.6)), 3, "Player")
aim("p_rimR", 4600, (1.0, 0.68, 0.38), PL + Vector((7, 10, 8)), PL + Vector((0, 0, 3.6)), 3, "Player")
aim("p_key", 520, (1.0, 0.90, 0.80), PL + Vector((-9, -13, 8)), PL + Vector((0, 0, 3)), 7, "Player")
BL = Vector((bx, by, 0))
aim("b_rimL", 95000, (1.0, 0.56, 0.26), BL + Vector((-20, 14, 30)), BL + Vector((0, 0, 13)), 8, "Boss")
aim("b_rimR", 85000, (1.0, 0.56, 0.26), BL + Vector((21, 13, 26)), BL + Vector((0, 0, 12)), 8, "Boss")
aim("b_key", 2300, (0.80, 0.86, 1.0), BL + Vector((-22, -30, 16)), BL + Vector((0, 0, 11)), 14, "Boss")
hd = PL + Vector((4.6, 0.6, 5.6))
light("POINT", "blade", 170, (0.25, 0.55, 1.0), loc=hd, size=0.8)
core = Vector((bx, by, 0)) + Matrix.Rotation(math.radians(BOSS["yaw"]), 3, "Z") @ Vector((0, -7.5, 11.5))
light("POINT", "core", 420, (1.0, 0.10, 0.04), loc=core, size=1.2)

# 불티: 보스 둘레에서 바람에 날림 (작고 적게)
if STAGE != "box":
    er = random.Random(12); eg = Geo(); em_ = material("ember", (1, .4, .1), emit=(1.0, 0.27, 0.05), estr=11.0)
    for i in range(46):
        c = Vector((bx + er.gauss(-3, 9), by + er.uniform(-16, 8), abs(er.gauss(8, 7)) + 0.6)); q = er.uniform(0.018, 0.05); L = q * er.uniform(1, 3.2); a = er.uniform(-0.3, 1.1)
        u, v = Vector((math.cos(a), 0, math.sin(a))) * L, Vector((-math.sin(a), 0, math.cos(a))) * q
        eg.quad(em_, [c - u, c - v, c + u, c + v])
    eg.flush("ember", Matrix.Identity(4), "Fx")

# ---------- 가림판(보스·사람·칼) ----------
vl = sc.view_layers[0]
for n in ("M_boss", "M_player", "M_sword", "M_decal"):
    a = vl.aovs.add(); a.name = n; a.type = "VALUE"
for name, m in _mats.items():
    tags = ["M_boss"] if name.startswith("boss_") else (["M_player"] if name.startswith(("p_", "vest_", "sword_")) else [])
    if name.startswith("sword_"):
        tags.append("M_sword")
    if name in ("k_rd1", "k_rd2", "k_pud", "k_payel", "k_pawhite"):
        tags = ["M_decal"]
    for t in tags:
        n = m.node_tree.nodes.new("ShaderNodeOutputAOV")
        if hasattr(n, "aov_name"):
            n.aov_name = t
        else:
            n.name = t
        n.inputs["Value"].default_value = 1.0
vl.use_pass_mist = True; vl.use_pass_emit = True
ms = w.mist_settings; ms.start, ms.depth, ms.falloff = 0.0, MIST, "LINEAR"

# ---------- 카메라·렌더 ----------
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.lens, cam.sensor_width, cam.clip_end = CAM["lens"], 36, 3000
co.location = CAM["loc"]; co.rotation_euler = (math.radians(90 + CAM["pitch"]), 0, math.radians(-CAM["yaw"]))
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100
r.film_transparent = True; r.use_persistent_data = False
c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02 if SPP > 100 else 0.05
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12
c.sample_clamp_indirect = 6.0; c.caustics_reflective = c.caustics_refractive = False
s = r.image_settings
try:
    s.media_type = "MULTI_LAYER_IMAGE"
except Exception:
    pass
s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "16"
OUT = os.path.join(DATA, "render", TAG); r.filepath = OUT + ".exr"
tri = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
print("준비", round(time.time() - T0, 1), "초, 물체", len(bpy.data.objects), "면", tri, flush=True)
t = time.time(); bpy.ops.render.render(write_still=True); print("렌더", round(time.time() - t, 1), "초", flush=True)
import OpenImageIO as oiio
f = OUT + ".exr"; f = f if os.path.exists(f) else OUT + "0001.exr"
L = {}
for i in range(oiio.ImageBuf(f).nsubimages):            # 통로마다 따로 들어 있음
    q = oiio.ImageBuf(f, i, 0); px = q.get_pixels(oiio.FLOAT)
    for k, n in enumerate(q.spec().channelnames):
        L[n.split(".", 1)[1]] = px[..., k]
g = lambda k, cs: np.stack([L[k + "." + x] for x in cs], -1).astype(np.float16)
np.savez(OUT + ".npz", C=g("Combined", "RGBA"), E=g("Emission", "RGB"), mist=L["Mist.Z"].astype(np.float32), boss=L["M_boss.X"].astype(np.float16),
         player=L["M_player.X"].astype(np.float16), sword=L["M_sword.X"].astype(np.float16), decal=L["M_decal.X"].astype(np.float16), camz=CAM["loc"][2], cam=np.array([CAM["lens"], CAM["pitch"], CAM["yaw"], MIST]))
q = px = None; os.remove(f)
print("저장", OUT + ".npz", flush=True)
