# 굴뚝 연기 (입체 연기를 따로 렌더해 하늘 앞에만 얹음). blender -b ... --python smoke.py -- 폭 높이 표본수 이름 cam=main
import sys, time
HERE = r"D:\god\scripts\loading_art\factory"; sys.path.insert(0, HERE)
exec(open(HERE + "\\fac_lib.py", encoding="utf-8").read())
import sky as SKY
import openvdb
arg = sys.argv[sys.argv.index("--") + 1:]; W_, H_, SPP, TAG = int(arg[0]), int(arg[1]), int(arg[2]), arg[3]; OPT = dict(a.split("=", 1) for a in arg[4:] if "=" in a)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
C = json.load(open(os.path.join(HERE, "cams.json"), encoding="utf-8"))[OPT.get("cam", "main")]; px, pz = C["pos"]; lx, lz = C["look"]
d = Vector((lx - px, -(lz - pz), 0)).normalized(); WM = Matrix.Rotation(math.atan2(d.x, d.y), 4, "Z") @ Matrix.Translation((-px, pz, -C["ground"])); LENS = 18.0 / (math.tan(math.radians(C["fov"] / 2)) * W_ / H_)

PUFFS, PUFFD, EDGE = int(OPT.get("puffs", 140)), float(OPT.get("puffd", 1.7)), float(OPT.get("edge", 0.13))


def noise3(shape, cell, seed):
    """부드러운 3차원 잡음 (칸 크기 cell)"""
    r = np.random.default_rng(seed); g = [int(s / cell) + 3 for s in shape]; a = r.random(g).astype(np.float32); idx = []
    for s in shape:
        x = np.arange(s) / cell; i = x.astype(int); t = x - i; idx.append((i, (t * t * (3 - 2 * t)).astype(np.float32)))
    for ax, (i, t) in enumerate(idx):
        sh = [1, 1, 1]; sh[ax] = -1; a = np.take(a, i, ax) * (1 - t.reshape(sh)) + np.take(a, i + 1, ax) * t.reshape(sh)
    return a


def fbm(shape, cell, seed, o=4):
    return sum(noise3(shape, max(1.5, cell / 2 ** k), seed + k) * 0.5 ** k for k in range(o)) / sum(0.5 ** k for k in range(o))


def plume(name, top, wind, L, r0, grow, rise, dens, seed, vox=1.6):
    """top = 굴뚝 입 자리(장면), wind = 바람 방향(수평), L = 길이"""
    wd = Vector(wind).normalized(); side = Vector((-wd.y, wd.x, 0)); R = r0 + grow * L; n = (int((L + 14) / vox), int(2 * R * 1.5 / vox), int((R * 1.5 + rise + 0.12 * L + R * 1.3) / vox)); lo = np.array([-10.0, -R * 1.5, -R * 0.6])
    s = lo[0] + np.arange(n[0])[:, None, None] * vox; y = lo[1] + np.arange(n[1])[None, :, None] * vox; h = lo[2] + np.arange(n[2])[None, None, :] * vox; sp = np.maximum(s, 0)
    a = np.minimum(1, sp / 60); wy = (fbm(n, 34 / vox, seed) - .5) * 34 * a + 9 * np.sin(sp / 47 + seed) * a; wh = (fbm(n, 30 / vox, seed + 20) - .5) * 30 * a
    rad = r0 + grow * sp ** 0.92; cz = rise * (1 - np.exp(-sp / 26)) + 0.10 * sp; q = np.sqrt((y + wy) ** 2 + (h - cz + wh) ** 2) / rad; e = fbm(n, 17 / vox, seed + 40, 5)
    den = np.clip((1.12 - q) * 1.5 + (e - .5) * 3.9 * np.minimum(1, 0.35 + a), 0, 1) ** 1.3 * (s > -1.0) * np.clip((L - s) / (L * 0.55), 0, 1) * (r0 / rad) ** 0.85 * dens
    # 뭉게뭉게한 덩이: 연기 길을 따라 공을 많이 놓고 잡음으로 가장자리를 우툴두툴하게
    rg = np.random.default_rng(seed + 90); e2 = fbm(n, 9 / vox, seed + 60, 4) - .5; e3 = fbm(n, 26 / vox, seed + 70, 3) - .5; puff = np.zeros(n, np.float32)
    for k in range(PUFFS):
        sk = L * 0.92 * rg.random() ** 1.35 if k > 28 else 1.2 + k * 2.6; ak = min(1, sk / 60); rk = r0 + grow * sk ** 0.92; ii = min(n[0] - 1, int((sk - lo[0]) / vox)); jj, kk = n[1] // 2, min(n[2] - 1, int((rise * (1 - math.exp(-sk / 26)) + 0.10 * sk - lo[2]) / vox))
        cy = -float(wy[ii, jj, kk]) + rg.normal(0, .36) * rk; ch = lo[2] + kk * vox - float(wh[ii, jj, kk]) + rg.normal(0, .36) * rk; pr = rk * rg.uniform(.34, .62); b = []
        for c0, l0, m in ((sk, lo[0], n[0]), (cy, lo[1], n[1]), (ch, lo[2], n[2])):
            b.append(slice(max(0, int((c0 - pr * 1.5 - l0) / vox)), min(m, int((c0 + pr * 1.5 - l0) / vox) + 1)))
        if any(q_.stop <= q_.start for q_ in b):
            continue
        b = tuple(b); dd = np.sqrt((s[b[0]] - sk) ** 2 + (y[:, b[1]] - cy) ** 2 + (h[:, :, b[2]] - ch) ** 2) / pr + e2[b] * 1.15 + e3[b] * 0.5; puff[b] = np.maximum(puff[b], np.clip((1.0 - dd) / EDGE, 0, 1) * rg.uniform(.6, 1))
    fade = (s > -1.0) * np.clip((L - s) / (L * 0.7), 0, 1) ** 1.2 * (r0 / rad) ** 0.8 * dens; den = den * 0.30 + puff * fade * PUFFD
    den[(s < 1.5).repeat(n[1], 1).repeat(n[2], 2) & (q > 0.9)] = 0
    for ax in range(3):                                              # 알갱이가 지지 않게 부드럽게
        den = (np.roll(den, 1, ax) + 2 * den + np.roll(den, -1, ax)) / 4
    g = openvdb.FloatGrid(); g.copyFromArray(den.astype(np.float32), tolerance=1e-4); g.name = "density"; g.transform = openvdb.createLinearTransform([[vox, 0, 0, 0], [0, vox, 0, 0], [0, 0, vox, 0], [*lo.tolist(), 1]]); f = os.path.join(DATA, "render", TAG + name + ".vdb"); openvdb.write(f, grids=[g])
    v = bpy.data.volumes.new(name); v.filepath = f; o = bpy.data.objects.new(name, v); sc.collection.objects.link(o)
    M = Matrix.Identity(4); M.col[0] = (*wd, 0); M.col[1] = (*side, 0); M.col[2] = (0, 0, 1, 0); o.matrix_world = Matrix.Translation(top) @ M; v.materials.append(mat)


mat = bpy.data.materials.new("smoke"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); pv = nt.nodes.new("ShaderNodeVolumePrincipled"); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(pv.outputs[0], o_.inputs["Volume"])
pv.inputs["Color"].default_value = (0.40, 0.31, 0.26, 1); pv.inputs["Density"].default_value = 1.0; pv.inputs["Anisotropy"].default_value = 0.35
P = json.load(open(os.path.join(HERE, "plumes.json"), encoding="utf-8"))
for i, p in enumerate(P):
    x, z, y = p["top"]; plume("pl%d" % i, WM @ Vector((x, -z, y)), p["wind"], p["L"], p["r0"], p["grow"], p["rise"], p["dens"], p["seed"], p.get("vox", 1.6))
SKY.SUN_AZ, SKY.SUN_EL = C["sun"]; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.42, 0.27, 0.20, 1); bg.inputs[1].default_value = 0.75
l = bpy.data.lights.new("sun", "SUN"); l.energy = 8; l.color = (1, .55, .25); l.angle = .05; o = bpy.data.objects.new("sun", l); o.rotation_euler = (-Vector(SKY.sun_dir())).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.lens, cam.sensor_width, cam.clip_end = LENS, 36, 6000; co.location = (0, 0, C["h"]); co.rotation_euler = (math.radians(90 + C["pitch"]), 0, 0)
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W_, H_; r.film_transparent = True; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.volume_bounces = 2; c.use_adaptive_sampling = False; c.max_bounces = 3
r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; OUT = os.path.join(DATA, "render", TAG); r.filepath = OUT + ".exr"; t = time.time(); bpy.ops.render.render(write_still=True); print("연기 렌더", round(time.time() - t, 1), flush=True)
import OpenImageIO as oiio
px_ = oiio.ImageBuf(OUT + ".exr").get_pixels(oiio.FLOAT); np.savez(OUT + ".npz", C=px_[..., :4].astype(np.float16)); os.remove(OUT + ".exr")
