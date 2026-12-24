# 로딩 화면 그림 "상가": 해가 막 진 네거리, 셔터가 반쯤 올라간 불 켜진 모퉁이 가게 (게임 안내문 "Find a lit shop with its shutter raised")
#   D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 [-t 6] --python scripts/loading_art/shop/scene.py -- 폭 높이 표본수 이름 [box|full] [x0,x1,y0,y1 잘라 렌더 0..1]
# 결과 = exports/loading/shop/<이름>.npz → finish.py 가 하늘·안개·빛번짐·색을 얹어 png 로
# 좌표: 불 켜진 가게 앞면 = y 0, 큰길 = +Y 로 뻗음(x ±27), 옆길 = y -63..-9, 카메라 = 네거리 앞쪽
import sys, time
T0 = time.time(); HERE = r"D:\god\scripts\loading_art\shop"; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
for _f in ("lib.py", "street.py"):
    exec(open(HERE + "\\" + _f, encoding="utf-8").read())
import shop_sky as SKY
arg = sys.argv[sys.argv.index("--") + 1:]; W_, H_, SPP, TAG = int(arg[0]), int(arg[1]), int(arg[2]), arg[3]; STAGE = arg[4] if len(arg) > 4 else "full"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

CAM = dict(loc=(17.0, -74.0, 4.2), yaw=13.0, lens=25.0, horizon=0.455)      # horizon = 지평선이 그림 위에서 몇 % (0..1)
C0, C1 = -63.0, -9.0
RAISE = 8.6                                                                 # 셔터가 올라간 높이 (구멍 14.6)
HX, HZ = 36.0, 0.98                                                         # 불 켜진 가게: 왼쪽 앞 모서리
OPEN = (HX + 1.5, HX + 22.5)                                                # 열린 칸의 양 끝 x
CX = sum(OPEN) / 2
MIST = 1200.0
PUD = [(CX - 4, -20, 15, 0.16), (CX - 13, -33, 13, 0.17), (CX - 17, -48, 11, 0.16), (30, -57, 9, 0.12), (6, -38, 12, 0.13), (-2, 20, 16, 0.10), (3, -58, 8, 0.10), (16, -55, 7, -0.16)]      # 음수 = 물이 안 고이게 (신호등 비친 그림자가 사람처럼 보이던 자리)

# ---------- 거리 ----------
MT = mats(); full = STAGE != "box"
ground(C0, C1, -140, 760, PUD)
rows = json.load(open(os.path.join(HERE, "street.json"), encoding="utf-8")); XF = {}
for r in rows["buildings"]:
    bays = r["bays"]; x = 36 + r.get("back", 0)
    if r["side"] < 0:
        p, yaw = V((-x, r["y"], HZ)), 90
    elif r["side"] > 0:
        p, yaw = V((x, r["y"] + bays * BAY, HZ)), -90
    else:
        p, yaw = V((r["x"], r["y"], HZ)), 0
    XF[r["seed"]] = building(p, yaw, bays, r["depth"], r["floors"], r["seed"], detail=r.get("detail", 2) if full else 0, collapse=r.get("collapse", False), cside=r.get("cside"), ivy_d=r.get("ivy", 0.7) if full else 0,
                             kinds=r.get("kinds"), signs=r.get("signs", True), raise_z=RAISE)
exec(open(HERE + "\\hero.py", encoding="utf-8").read())
if full:
    exec(open(HERE + "\\props.py", encoding="utf-8").read())

# ---------- 빛 ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
eq = SKY.equirect(); im = bpy.data.images.new("sky", 1024, 512, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(np.concatenate([eq, np.ones((512, 1024, 1))], -1).astype(np.float32).ravel())
nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im
bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0


def light(kind, name, energy, color, d=None, loc=None, size=1.0, size_y=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    if kind == "SUN":
        l.angle = math.radians(size)
    elif kind == "AREA":
        l.shape = "RECTANGLE" if size_y else "DISK"; l.size = size
        if size_y:
            l.size_y = size_y
    else:
        l.shadow_soft_size = size
    if loc:
        o.location = loc
    if d is not None:
        o.rotation_euler = V(d).to_track_quat("-Z", "Y").to_euler()
    return o


light("SUN", "sky_fill", 0.55, (0.50, 0.68, 1.0), d=(0.55, 0.75, -0.62), size=50.0)      # 카메라 뒤 왼쪽의 넓은 푸른 하늘빛 → 앞면이 읽히게
light("SUN", "sky_fill2", 0.30, (0.45, 0.62, 1.0), d=(-0.8, 0.45, -0.55), size=50.0)
for n_, e_, d_ in (("red_rimL", 0.95, (-0.30, -1.0, -0.10)), ("red_rimR", 0.50, (0.10, -1.0, -0.075))):
    light("SUN", n_, e_, (1.0, 0.24, 0.10), d=d_, size=24.0).visible_glossy = False      # 물웅덩이에는 진짜 하늘만 비치게        # 길 끝 붉은 기운이 벽·젖은 길을 스침
WARM = (1.0, 0.56, 0.22)
for x, y, z, e in HERO_LAMPS:
    light("POINT", "bulb", e, WARM, loc=(x, y, HZ + z), size=0.55)
sp = light("AREA", "spill", 21000, WARM, d=(-0.12, -1, -0.34), loc=(CX, 2.2, HZ + 7.4), size=18, size_y=1.6); sp.visible_camera = sp.visible_glossy = False      # 문밖으로 쏟아지는 빛 (빛 자체는 안 보이게)

for M_, u_ in LIT:                                                                       # 멀리 셔터가 올라간 다른 가게들의 불빛
    p_, d_ = M_ @ V((u_ + 12, 1.6, 6.5)), M_.to_3x3() @ V((0, -1, -0.45)); l_ = light("AREA", "far_spill", 6500, WARM, d=d_, loc=p_, size=17, size_y=1.5); l_.visible_camera = l_.visible_glossy = False

# ---------- 가림판 ----------
vl = sc.view_layers[0]
for n in ("M_decal", "M_room"):
    a = vl.aovs.add(); a.name = n; a.type = "VALUE"
for name, m in _mats.items():
    t = "M_decal" if name in ("k_rd1", "k_rd2", "k_payel", "k_pawhite") else "M_room" if name.startswith("rm_") else None
    if t:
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
cam.lens, cam.sensor_width, cam.clip_end = CAM["lens"], 36, 4000; cam.shift_y = (CAM["horizon"] - 0.5) * H_ / W_
co.location = CAM["loc"]; co.rotation_euler = (math.radians(90), 0, math.radians(-CAM["yaw"]))
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100; r.film_transparent = True
if len(arg) > 5:
    b = [float(x) for x in arg[5].split(",")]; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0], b[1], 1 - b[3], 1 - b[2]
c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.015 if SPP > 100 else 0.05
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transparent_max_bounces = 12
c.sample_clamp_indirect = 5.0; c.caustics_reflective = c.caustics_refractive = False
s = r.image_settings
try:
    s.media_type = "MULTI_LAYER_IMAGE"
except Exception:
    pass
s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "16"; OUT = os.path.join(OUTD, TAG); r.filepath = OUT + ".exr"
print("준비", round(time.time() - T0, 1), "초, 물체", len(bpy.data.objects), "면", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
t = time.time(); bpy.ops.render.render(write_still=True); print("렌더", round(time.time() - t, 1), "초", flush=True)
import OpenImageIO as oiio
f = OUT + ".exr"; f = f if os.path.exists(f) else OUT + "0001.exr"; L = {}
for i in range(oiio.ImageBuf(f).nsubimages):
    q = oiio.ImageBuf(f, i, 0); px = q.get_pixels(oiio.FLOAT)
    for k, n in enumerate(q.spec().channelnames):
        L[n.split(".", 1)[1]] = px[..., k]
g = lambda k, cs: np.stack([L[k + "." + x] for x in cs], -1).astype(np.float16)
np.savez(OUT + ".npz", C=g("Combined", "RGBA"), E=g("Emission", "RGB"), mist=L["Mist.Z"].astype(np.float32), decal=L["M_decal.X"].astype(np.float16), room=L["M_room.X"].astype(np.float16),
         cam=np.array([CAM["lens"], CAM["yaw"], cam.shift_y, MIST, CAM["loc"][2]]))
q = px = None; os.remove(f); print("저장", OUT + ".npz", flush=True)
