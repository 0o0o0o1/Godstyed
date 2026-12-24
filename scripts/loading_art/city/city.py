# 로딩 그림 "도시" 렌더 (Blender 백그라운드, Cycles CPU). 결과 = exports/loading_art_city/render/<이름>.npz → finish.py 가 하늘·안개·색을 얹음
#   D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 -t 6 --python scripts/loading_art/city/city.py -- 폭 높이 표본수 이름 [layout|full] [check] [crop=x0,y0,x1,y1]
#   crop = 그 네모(왼쪽 위 기준 픽셀)만 다시 렌더해 있던 <이름>.npz 에 끼워 넣음
import sys, time
T0 = time.time()
HERE = r"D:\god\scripts\loading_art\city"
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
for _f in ("base_lib.py", "base_street.py", "city_lib.py"):
    exec(open(HERE + "\\" + _f, encoding="utf-8").read())
import sky as SKY
arg = sys.argv[sys.argv.index("--") + 1:]
W_, H_, SPP, TAG = int(arg[0]), int(arg[1]), int(arg[2]), arg[3]
STAGE = arg[4] if len(arg) > 4 else "full"
FULL = STAGE == "full"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
CAM = dict(loc=(7.0, 0.0, 4.4), pitch=5.0, yaw=0.0, lens=24.0)
MIST = 2400.0
CROSS = [(176, 236), (430, 490)]            # 가로지르는 길 (y 시작, y 끝)
CM = cmats()
MT = {}

cground(-60, 1500)
exec(open(HERE + "\\layout.py", encoding="utf-8").read())
if FULL:
    exec(open(HERE + "\\props.py", encoding="utf-8").read())

# ---------- 빛 ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
eq = SKY.equirect(1024, 512); im = bpy.data.images.new("sky", 1024, 512, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(np.concatenate([eq, np.ones((512, 1024, 1))], -1).astype(np.float32).ravel())
nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im
bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0


def sun(name, energy, color, d, size):
    l = bpy.data.lights.new(name, "SUN"); l.energy = energy; l.color = color; l.angle = math.radians(size)
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()


sun("dawn", 3.4, (1.0, 0.92, 0.74), -Vector(SKY.sun_dir()) + Vector((-0.42, 0, -0.10)), 14.0)      # 안개에 번진 새벽빛 (오른쪽 뒤에서 비스듬히)
sun("fill", 0.55, (0.80, 0.92, 1.0), (0.35, 0.85, -0.45), 70.0)                                    # 카메라 쪽 하늘빛

# ---------- 카메라·렌더 ----------
vl = sc.view_layers[0]; vl.use_pass_mist = True
for a_ in ("M_decal", "M_water"):
    a = vl.aovs.add(); a.name = a_; a.type = "VALUE"
for name, m in _mats.items():
    for a_ in (["M_decal"] if name in ("k_rd1", "k_rd2", "k_pud", "k_payel", "k_pawhite") else []) + (["M_water"] if name == "k_pud" else []):
        n = m.node_tree.nodes.new("ShaderNodeOutputAOV"); n.aov_name = a_; n.inputs["Value"].default_value = 1.0
        if a_ == "M_water":                # 물이 있는 데만 (그림의 투명도)
            m.node_tree.links.new(next(x for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.outputs["Alpha"].links).outputs["Alpha"], n.inputs["Value"])
ms = w.mist_settings; ms.start, ms.depth, ms.falloff = 0.0, MIST, "LINEAR"
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.lens, cam.sensor_width, cam.clip_end = CAM["lens"], 36, 6000
co.location = CAM["loc"]; co.rotation_euler = (math.radians(90 + CAM["pitch"]), 0, math.radians(-CAM["yaw"]))
if "check" in arg:
    exec(open(HERE + "\\checks.py", encoding="utf-8").read()); sys.exit(0)
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100; r.film_transparent = True
c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02 if SPP > 100 else 0.06
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12
c.sample_clamp_indirect = 6.0; c.caustics_reflective = c.caustics_refractive = False
s = r.image_settings
try:
    s.media_type = "MULTI_LAYER_IMAGE"
except Exception:
    pass
s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "32"
CROP = next((tuple(int(v) for v in x[5:].split(",")) for x in arg if x.startswith("crop=")), None)
if CROP:
    r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x = CROP[0] / W_, CROP[2] / W_; r.border_min_y, r.border_max_y = 1 - CROP[3] / H_, 1 - CROP[1] / H_
OD = os.path.join(EXP, "loading_art_city", "render"); os.makedirs(OD, exist_ok=True); OUT = os.path.join(OD, TAG); r.filepath = OUT + ".exr"
print("준비", round(time.time() - T0, 1), "초, 물체", len(bpy.data.objects), "면", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
t = time.time(); bpy.ops.render.render(write_still=True); print("렌더", round(time.time() - t, 1), "초", flush=True)
import OpenImageIO as oiio
f = OUT + ".exr"; f = f if os.path.exists(f) else OUT + "0001.exr"; L = {}
for i in range(oiio.ImageBuf(f).nsubimages):
    q = oiio.ImageBuf(f, i, 0); px = q.get_pixels(oiio.FLOAT)
    for k, n in enumerate(q.spec().channelnames):
        L[n.split(".", 1)[1]] = px[..., k]
N = dict(C=np.stack([L["Combined." + x] for x in "RGBA"], -1).astype(np.float16), mist=L["Mist.Z"].astype(np.float32), decal=L["M_decal.X"].astype(np.float16), water=L["M_water.X"].astype(np.float16),
         camz=CAM["loc"][2], cam=np.array([CAM["lens"], CAM["pitch"], CAM["yaw"], MIST]))
if CROP:
    old = np.load(OUT + ".npz"); x0, y0, x1, y1 = CROP; x0, y0, x1, y1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    for k in ("C", "mist", "decal", "water"):
        a = old[k].copy(); assert a.shape == N[k].shape, "크기가 다름"; a[y0:y1, x0:x1] = N[k][y0:y1, x0:x1]; N[k] = a
    old.close()
np.savez(OUT + ".npz", **N)
q = px = None; os.remove(f); print("저장", OUT + ".npz", flush=True)
