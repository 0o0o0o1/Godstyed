# 공장 로딩 그림 렌더 (Blender 백그라운드, Cycles CPU)
#   D:/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 -t 스레드 --python scripts/loading_art/factory/scene.py -- 폭 높이 표본수 이름 [cam=C fov=64 ...]
# 결과 = exports/loading_factory/render/<이름>.npz (색·빛나는 부분·거리·몬스터 가림판) → finish.py 가 하늘·매연·안개·색을 얹음
import sys, time
T0 = time.time()
HERE = r"D:\god\scripts\loading_art\factory"; sys.path.insert(0, HERE)
exec(open(HERE + "\\fac_lib.py", encoding="utf-8").read())
import sky as SKY
arg = sys.argv[sys.argv.index("--") + 1:]
W_, H_, SPP, TAG = int(arg[0]), int(arg[1]), int(arg[2]), arg[3]
OPT = dict(a.split("=", 1) for a in arg[4:] if "=" in a)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- 카메라 (Roblox 좌표: 자리, 보는 곳(수평 방향만), 위아래 각, 세로 화각) ----------
CAMS = json.load(open(os.path.join(HERE, "cams.json"), encoding="utf-8"))
C = dict(CAMS[OPT.get("cam", "main")])
for k in ("fov", "pitch", "h"):
    if k in OPT:
        C[k] = float(OPT[k])
if "pos" in OPT:
    C["pos"] = [float(v) for v in OPT["pos"].split(",")]
if "look" in OPT:
    C["look"] = [float(v) for v in OPT["look"].split(",")]
px, pz = C["pos"]; lx, lz = C["look"]; GROUND = C.get("ground", 0.6); CH = C["h"]
d = Vector((lx - px, -(lz - pz), 0)).normalized()                     # Blender 수평 방향
YAW = math.atan2(d.x, d.y)                                            # +Y 를 향하게 돌릴 각
WM = Matrix.Rotation(YAW, 4, "Z") @ Matrix.Translation((-px, pz, -GROUND))   # Blender(맵) → 카메라 앞 = +Y, 길바닥 = 0
FOV, PITCH = C["fov"], C["pitch"]; LENS = 18.0 / (math.tan(math.radians(FOV / 2)) * W_ / H_)
HT = math.tan(math.radians(FOV / 2)) * W_ / H_


def rb(x, z, y=None):
    """Roblox (x, z[, y]) → 장면 자리"""
    return WM @ Vector((x, -z, GROUND if y is None else y))


S = Store(); ROT = YAW
skipn = set(json.load(open(os.path.join(HERE, "skip.json"), encoding="utf-8"))["names"]) if os.path.exists(os.path.join(HERE, "skip.json")) else set()
batch, count, failed, far = {}, 0, {}, 0
MW = WM @ R2B
for p in S.j["parts"]:
    if not p["k"].startswith("W/") or p["k"].startswith(("W/FactorySigns", "W/FactoryLighting/Interior", "W/CityRoadNetwork/RoadMarkings")) or p["n"] in skipn or p.get("t", 0) > 0.9:
        continue
    M = cf(p["c"]); q = MW @ M.translation; rad = Vector(p["s"]).length / 2
    # 화면 밖·너무 작은 것 버림 (그림자·반사를 만들 만큼은 남김)
    dist = max(1.0, q.length)
    if q.y < -rad - 8 or (abs(q.x) - rad * 1.2 - 14) > max(q.y, 0) * HT * 1.06 or rad / dist < 0.0011:
        far += 1; continue
    if p["cl"] == "MeshPart":
        if S.j["meshes"][p["mi"] - 1].get("fail"):
            failed.setdefault(p["n"], []).append(p); continue
        me = S.mesh(p, mat_of(p))
        o = bpy.data.objects.new(p["n"], me); o.matrix_world = MW @ M @ B2R; coll("World").objects.link(o); count += 1
    else:
        v, f = prim(p); m = mat_of(p); L = batch.setdefault(m.name, ([], [])); i = len(L[0]); T = MW @ M
        L[0].extend([tuple(T @ Vector(a)) for a in v]); L[1].extend([tuple(i + a for a in b) for b in f])
for k, (v, f) in batch.items():
    me = bpy.data.meshes.new("b_" + k); me.from_pydata(v, [], f); me.uv_layers.new(name="UVMap"); me.validate(); me.materials.append(_mats[k]); me.shade_flat()
    o = bpy.data.objects.new("b_" + k, me); coll("World").objects.link(o)
print("메시", count, "상자 묶음", len(batch), "화면 밖", far, "못 읽은 것", {k: len(v) for k, v in failed.items()}, flush=True)
if OPT.get("props", "1") == "1" and os.path.exists(HERE + "\\props.py"):
    exec(open(HERE + "\\props.py", encoding="utf-8").read())

# 화면 어디에 오는지 (0~1, 왼쪽 위가 0)
def scr(v):
    v = v - Vector((0, 0, CH)); p = math.radians(PITCH); f_ = v.y * math.cos(p) + v.z * math.sin(p); u_ = -v.y * math.sin(p) + v.z * math.cos(p); return round(.5 + v.x / f_ / HT / 2, 3), round(.5 - u_ / f_ / HT / 2 * W_ / H_, 3)


print("화면 자리: 용광로 꼭대기", scr(rb(-835, 792, 127)), "굴뚝", scr(rb(-935, 793, 140)), "경사로 밑", scr(rb(-760, 885, 5)), "해", [round(x, 1) for x in C.get("sun")], flush=True)
# ---------- 빛 ----------
SKY.SUN_AZ, SKY.SUN_EL = C.get("sun", [10.0, 14.0])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
eq = SKY.equirect(1024, 512); im = bpy.data.images.new("sky", 1024, 512, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
im.pixels.foreach_set(np.concatenate([eq, np.ones((512, 1024, 1))], -1).astype(np.float32).ravel())
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(OPT.get("amb", 0.9))


def light(kind, name, energy, color, d=None, loc=None, size=1.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    if kind == "SUN":
        l.angle = math.radians(size)
    elif kind == "AREA":
        l.shape = "DISK"; l.size = size
    else:
        l.shadow_soft_size = size
    if loc is not None:
        o.location = loc
    if d is not None:
        o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    return o


light("SUN", "sun", float(OPT.get("sunp", 14.0)), (1.0, 0.60, 0.30), d=-Vector(SKY.sun_dir()), size=2.0)
light("SUN", "fill", float(OPT.get("fill", 1.15)), (0.80, 0.76, 0.96), d=(0.35, 0.9, -0.45), size=70.0)       # 카메라 뒤쪽의 넓고 푸른 하늘빛

# ---------- 가림판·통로 ----------
vl = sc.view_layers[0]
for n in ("M_mon", "M_decal"):
    a = vl.aovs.add(); a.name = n; a.type = "VALUE"
seen = {}
for cn, tg in (("Mon", "M_mon"), ("Decal", "M_decal")):
    for o in (bpy.data.collections.get(cn).objects if bpy.data.collections.get(cn) else []):
        for s_ in o.material_slots:
            seen[s_.material.name] = tg
for name, tg in seen.items():
    n = bpy.data.materials[name].node_tree.nodes.new("ShaderNodeOutputAOV"); n.aov_name = tg; n.inputs["Value"].default_value = 1.0
MIST = 1600.0; vl.use_pass_mist = True; vl.use_pass_emit = True; ms = w.mist_settings; ms.start, ms.depth, ms.falloff = 0.0, MIST, "LINEAR"

# ---------- 렌더 ----------
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.lens, cam.sensor_width, cam.clip_start, cam.clip_end = LENS, 36, 0.3, 4000
co.location = (0, 0, CH); co.rotation_euler = (math.radians(90 + PITCH), 0, 0)
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100; r.film_transparent = True
c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02 if SPP > 100 else 0.06
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 12
c.sample_clamp_indirect = 6.0; c.caustics_reflective = c.caustics_refractive = False
s = r.image_settings
try:
    s.media_type = "MULTI_LAYER_IMAGE"
except Exception:
    pass
s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "16"
OUT = os.path.join(DATA, "render", TAG); r.filepath = OUT + ".exr"
print("준비", round(time.time() - T0, 1), "초, 물체", len(bpy.data.objects), "면", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "렌즈", round(LENS, 1), flush=True)
if OPT.get("check"):
    exec(open(HERE + "\\check_geo.py", encoding="utf-8").read()); sys.exit(0)
if OPT.get("save"):
    bpy.ops.wm.save_as_mainfile(filepath=OUT + ".blend")
t = time.time(); bpy.ops.render.render(write_still=True); print("렌더", round(time.time() - t, 1), "초", flush=True)
import OpenImageIO as oiio
f = OUT + ".exr"; f = f if os.path.exists(f) else OUT + "0001.exr"; L = {}
for i in range(oiio.ImageBuf(f).nsubimages):
    q = oiio.ImageBuf(f, i, 0); px_ = q.get_pixels(oiio.FLOAT)
    for k, n in enumerate(q.spec().channelnames):
        L[n.split(".", 1)[1]] = px_[..., k]
g = lambda k, cs: np.stack([L[k + "." + x] for x in cs], -1).astype(np.float16)
np.savez(OUT + ".npz", C=g("Combined", "RGBA"), E=g("Emission", "RGB"), mist=L["Mist.Z"].astype(np.float32), mon=L["M_mon.X"].astype(np.float16), decal=L["M_decal.X"].astype(np.float16),
         camz=CH, mons=np.array(globals().get('MONS', []), dtype=np.float32), cam=np.array([LENS, PITCH, 0.0, MIST]), sun=np.array([SKY.SUN_AZ, SKY.SUN_EL]))
q = px_ = None; os.remove(f); print("저장", OUT + ".npz", flush=True)
