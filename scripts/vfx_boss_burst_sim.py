# 상가 보스 셔터 폭발 — 유체 시뮬 단계 (Blender 5.3, 창 없는 실행). 전체 흐름·실행법은 vfx_boss_burst.py 맨 위 참고
#   blender -b --factory-startup -t 4 --python-exit-code 1 --python scripts/vfx_boss_burst_sim.py -- <종류> <해상도> <작업 폴더>
#   종류: smoke1 / smoke2 / fire  → <작업 폴더>/<종류>/raw/f###.npz (density, heat: float16, 축 x,y,z)
import bpy, sys, os, math, random, time, glob
import numpy as np
from mathutils import Vector

# 실행한 폴더에 waveletNoiseTile.bin (25MB) 이 생김 → 끝나면 지움

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

KIND, RES, WORK = sys.argv[sys.argv.index("--") + 1:][:3]
RES = int(RES)
SIZE = 4.0  # 시뮬 상자 한 변

# jets: 씨앗 덩이 수, spd: 튀어 나가는 빠르기, emit: 뿜는 프레임 수, up: 뜨는 힘
CFG = {
    "smoke1": dict(seed=11, frames=64, jets=9, spd=3.9, emit=5, up=0.25, r=(0.20, 0.36), spread=0.30, bias=(0.25, 0, 0.15), vort=0.25),
    "smoke2": dict(seed=47, frames=64, jets=7, spd=4.5, emit=4, up=0.15, r=(0.18, 0.42), spread=0.42, bias=(-0.35, 0, -0.05), vort=0.35),
    "fire": dict(seed=5, frames=34, jets=12, spd=7.0, emit=4, up=0.5, r=(0.14, 0.34), spread=0.34, bias=(0.1, 0, 0.1), vort=0.45),
}[KIND]


def main():
    from progress import Progress
    out = os.path.join(WORK, KIND)
    raw = os.path.join(out, "raw")
    cache = os.path.join(out, "cache_%d_%d" % (RES, int(time.time())))
    os.makedirs(raw, exist_ok=True)
    os.makedirs(cache, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, CFG["frames"]
    rnd = random.Random(CFG["seed"])

    # 씨앗 덩이들: 가운데에서 어긋난 자리, 제각각 방향·빠르기 → 고리나 별이 아니라 울퉁불퉁한 폭발
    for i in range(CFG["jets"]):
        z = 1 - 2 * (i + 0.5) / CFG["jets"]
        a = i * 2.39996 + rnd.uniform(-0.5, 0.5)
        k = math.sqrt(1 - z * z)
        d = Vector((k * math.cos(a), k * math.sin(a), z)) + Vector(CFG["bias"])
        d += Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4)))
        d.normalize()
        p = d * CFG["spread"] * rnd.uniform(0.35, 1.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rnd.uniform(*CFG["r"]), location=p)
        ob = bpy.context.active_object
        ob.scale = (rnd.uniform(0.7, 1.3), rnd.uniform(0.7, 1.3), rnd.uniform(0.7, 1.3))
        md = ob.modifiers.new("Flow", "FLUID")
        md.fluid_type = "FLOW"
        f = md.flow_settings
        f.flow_type = "SMOKE"
        f.flow_behavior = "INFLOW"
        f.density = 1.0
        f.temperature = rnd.uniform(0.6, 1.4)
        f.surface_distance = 0.6
        f.use_initial_velocity = True
        s = CFG["spd"] * rnd.uniform(0.35, 1.25)
        f.velocity_coord = tuple(d * s)
        f.velocity_normal = 0.6
        stop = CFG["emit"] + rnd.randint(-1, 2)
        f.use_inflow = True
        f.keyframe_insert("use_inflow", frame=stop)
        f.use_inflow = False
        f.keyframe_insert("use_inflow", frame=stop + 1)

    # 잔 소용돌이 (바람 난류)
    bpy.ops.object.effector_add(type="TURBULENCE")
    t = bpy.context.active_object.field
    t.strength, t.size, t.flow, t.seed = 2.2, 0.55, 0.0, CFG["seed"]

    bpy.ops.mesh.primitive_cube_add(size=SIZE)
    dom = bpy.context.active_object
    md = dom.modifiers.new("Domain", "FLUID")
    md.fluid_type = "DOMAIN"
    d = md.domain_settings
    d.domain_type = "GAS"
    d.resolution_max = RES
    d.use_adaptive_domain = False
    d.use_adaptive_timesteps = True
    d.timesteps_max, d.timesteps_min = 4, 1
    d.cfl_condition = 3.0
    d.alpha = 0.1                 # 무게
    d.beta = CFG["up"]            # 뜨는 힘
    d.vorticity = CFG["vort"]
    d.use_noise = True            # 잔결 (격자 2배)
    d.noise_scale = 2
    d.noise_strength = 1.2
    d.noise_pos_scale = 2.0
    d.cache_type = "ALL"
    d.cache_data_format = "OPENVDB"
    d.cache_directory = cache
    d.cache_frame_start, d.cache_frame_end = 1, CFG["frames"]
    for side in ("top", "bottom", "left", "right", "front", "back"):
        setattr(d, "use_collision_border_" + side, False)

    n = CFG["frames"]
    t0 = time.time()
    with Progress("폭발 시뮬 " + KIND, total=n, stall=600) as p:
        p.now("유체 계산")
        with bpy.context.temp_override(object=dom, active_object=dom, selected_objects=[dom]):
            print("bake:", bpy.ops.fluid.bake_all(), "%.0f초" % (time.time() - t0), flush=True)
        import openvdb
        files = sorted(glob.glob(os.path.join(cache, "**", "*.vdb"), recursive=True))
        noise = [f for f in files if os.path.basename(f).startswith("fluid_noise")]
        data = [f for f in files if os.path.basename(f).startswith("fluid_data")]
        print("vdb:", len(data), len(noise), [g.name for g in openvdb.readAllGridMetadata(data[0])],
              [g.name for g in openvdb.readAllGridMetadata(noise[0])] if noise else None, flush=True)
        for i, f in enumerate(noise or data):
            g = {m.name: m for m in openvdb.readAllGridMetadata(f)}
            dn = "density_noise" if "density_noise" in g else "density"
            r = RES * (2 if noise else 1)
            a = np.zeros((r, r, r), np.float32)
            openvdb.read(f, dn).copyToArray(a, ijk=(0, 0, 0))
            h = np.zeros((RES, RES, RES), np.float32)
            gd = {m.name for m in openvdb.readAllGridMetadata(data[i])}
            if "temperature" in gd:
                openvdb.read(data[i], "temperature").copyToArray(h, ijk=(0, 0, 0))
            np.savez(os.path.join(raw, "f%03d.npz" % i), density=a.astype(np.float16), heat=h.astype(np.float16))
            if i % 8 == 0 or i == n - 1:
                occ = np.argwhere(a > 0.02)
                ext = (occ.min(0) / r, occ.max(0) / r) if len(occ) else None
                print("f%03d 합 %.0f 최대 %.2f 온도 %.2f 범위 %s" % (i, a.sum(), a.max(), h.max(), None if ext is None else [np.round(e, 2).tolist() for e in ext]), flush=True)
            p.step()
    print("끝 %.0f초" % (time.time() - t0), flush=True)


main()
if os.path.exists("waveletNoiseTile.bin"):
    os.remove("waveletNoiseTile.bin")
