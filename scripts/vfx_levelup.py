# 레벨업 이펙트 프레임 시트 (2026-12-04, 기획: 인수인계 "레벨업 이펙트 — 기획 확정", 색 = 금빛 불씨)
# 시트 두 장, 발광만(빠름):
#   LevelUpRing   위에서 본 금빛 충격파 고리 8x8 = 64칸(칸 128px), 0.6초
#                 - 발밑에서 빠르게 퍼졌다 느려지는 고리(ease-out cubic). 앞 가장자리는 밝은 금빛 심, 안쪽으로 주황 → 녹슨 붉은 꼬리
#                 - 가장자리는 타 들어간 종이처럼 들쭉날쭉(노이즈 침식), 고리를 따라 불씨 점이 튐
#                 - 고리 반지름 0.15 → 0.9 (시트 칸 반지름 기준) — Roblox 판 크기 = 원하는 반지름 * 2 / 0.9
#   LevelUpEmber  불씨 한 알 4x4 = 16칸(칸 64px) 반복 — 뜨거운 심 + 일렁이는 가장자리, 파티클 Loop 플립북
# 실행(명령줄):
#   D:\blender.exe -b --factory-startup --python-expr "exec(open(r'D:\god\scripts\vfx_sheet_kit.py', encoding='utf-8').read()); exec(open(r'D:\god\scripts\vfx_levelup.py', encoding='utf-8').read()); build_ring(); render_sheet('LevelUpRing'); build_ember(); render_sheet('LevelUpEmber', frames=16, cell=64, grid=4)"
import bpy
import math as pymath

N = L = None


def _new_mat(name):
    global N, L
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    L = nt.links.new
    return mat


def m(op, a=None, b=None, clamp=False):
    node = N("ShaderNodeMath")
    node.operation = op
    node.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            node.inputs[i].default_value = v
        else:
            L(v, node.inputs[i])
    return node.outputs[0]


def smooth(v, lo, hi):
    node = N("ShaderNodeMapRange")
    node.clamp = True
    node.interpolation_type = "SMOOTHSTEP"
    for name, val in (("From Min", lo), ("From Max", hi)):
        if isinstance(val, (int, float)):
            node.inputs[name].default_value = val
        else:
            L(val, node.inputs[name])
    L(v, node.inputs["Value"])
    return node.outputs["Result"]


def value(v):
    node = N("ShaderNodeValue")
    node.outputs[0].default_value = v
    return node.outputs[0]


def noise(xs, ys, w=None, scale=1.0, detail=4.0, rough=0.55):
    vec = N("ShaderNodeCombineXYZ")
    L(xs, vec.inputs["X"])
    L(ys, vec.inputs["Y"])
    n = N("ShaderNodeTexNoise")
    n.noise_dimensions = "4D" if w is not None else "2D"
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    L(vec.outputs[0], n.inputs["Vector"])
    if w is not None:
        L(w, n.inputs["W"])
    return n.outputs["Fac"]


def _emit_out(inten, stops):
    """inten(0..) → 색 램프 → 발광 + 투명 섞기 (세기 = 알파)"""
    ramp = N("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0]
    els[1].position, els[1].color = stops[-1]
    for pos, col in stops[1:-1]:
        e = els.new(pos)
        e.color = col
    L(m("MINIMUM", inten, 1.0), ramp.inputs["Fac"])
    em = N("ShaderNodeEmission")
    L(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(m("MINIMUM", m("MULTIPLY", inten, 1.6), 1.0), mix.inputs["Fac"])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[0], out.inputs["Surface"])


# 금빛 불씨 색 (어두운 녹 → 주황 → 금 → 옅은 금빛 흰 심)
GOLD_STOPS = [
    (0.0, (0.22, 0.04, 0.02, 1)),
    (0.3, (0.75, 0.22, 0.04, 1)),
    (0.6, (1.0, 0.62, 0.16, 1)),
    (0.85, (1.0, 0.86, 0.45, 1)),
    (1.0, (1.0, 0.97, 0.85, 1)),
]


def _clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def _plane(name, mat):
    bpy.ops.mesh.primitive_plane_add(size=2.0)
    p = bpy.context.active_object
    p.name = name
    p.data.materials.append(mat)
    return p


def _key(sock, frame, v):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=frame)


def build_ring(frames=64):
    _clear()
    sc = vfx_scene("VFX_LevelUpRing", ortho_scale=2.0, cam_dir=(0, 0, 1))
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.samples = 8
    sc.camera.rotation_euler = (0.0, 0.0, 0.0)
    mat = _new_mat("LevelUpRingMat")
    tc = N("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    sep = N("ShaderNodeSeparateXYZ")
    L(obj, sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    ln = N("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L(obj, ln.inputs[0])
    r = ln.outputs["Value"]
    th = m("ARCTAN2", y, x)
    # 각도 방향 노이즈가 이음매 없게: (cos, sin) 을 좌표로
    cx, sy = m("COSINE", th), m("SINE", th)

    rad = value(0.15)    # 고리 앞 가장자리 반지름
    half = value(0.07)   # 밝은 띠 반폭
    trail = value(0.25)  # 안쪽 꼬리 길이
    gain = value(1.0)
    erode = value(0.0)   # 0 → 1: 갈라져 사라짐
    tw = value(0.0)      # 노이즈 시간

    # 들쭉날쭉한 앞 가장자리: 반지름을 각도 노이즈로 흔듦
    # v2: 완벽한 원(기계적)이 되지 않게 큰 굴곡 + 불길처럼 바깥으로 핥는 작은 혀
    wob = noise(m("MULTIPLY", cx, 2.2), m("MULTIPLY", sy, 2.2), tw, scale=1.0, detail=3.0, rough=0.5)
    lick = noise(m("MULTIPLY", cx, 9.0), m("MULTIPLY", sy, 9.0), m("MULTIPLY", tw, 2.0), scale=1.0, detail=4.0, rough=0.6)
    edge = m("ADD", rad, m("MULTIPLY", m("SUBTRACT", wob, 0.5), 0.16))
    edge = m("ADD", edge, m("MULTIPLY", smooth(lick, 0.5, 0.75), m("MULTIPLY", half, 1.4)))
    d = m("SUBTRACT", edge, r)  # >0 = 고리 안쪽, 0 = 앞 가장자리
    # ① 앞 띠: 앞 가장자리에서 가장 밝고 바깥쪽은 빠르게 끊김
    front = m("MULTIPLY", smooth(d, m("MULTIPLY", half, -0.35), 0.0), m("SUBTRACT", 1.0, smooth(d, m("MULTIPLY", half, 0.4), half)))
    # ② 안쪽 꼬리: 앞 띠 뒤로 길게 옅어짐 (주황 → 녹)
    tail = m("MULTIPLY", smooth(d, 0.0, 0.02), m("SUBTRACT", 1.0, smooth(d, m("MULTIPLY", trail, 0.2), trail)))
    # 결: 반지름 방향으로 길게 늘어난 줄(바깥으로 밀려나는 느낌) — 각도 방향 촘촘
    streak = noise(m("MULTIPLY", cx, 14.0), m("MULTIPLY", sy, 14.0), m("ADD", m("MULTIPLY", r, 1.5), tw), scale=1.0, detail=4.0)
    streak = m("ADD", 0.35, m("MULTIPLY", smooth(streak, 0.38, 0.68), 0.85))
    # 침식: 큰 덩어리가 시간 지날수록 구멍
    en = noise(m("MULTIPLY", x, 4.0), m("MULTIPLY", y, 4.0), tw, scale=1.0, detail=5.0, rough=0.6)
    keep = smooth(en, m("SUBTRACT", m("MULTIPLY", erode, 0.85), 0.05), m("ADD", m("MULTIPLY", erode, 0.85), 0.08))
    # ③ 불씨 점: 고리 근처 고주파 노이즈 문턱
    sp = noise(m("MULTIPLY", x, 16.0), m("MULTIPLY", y, 16.0), m("MULTIPLY", tw, 3.0), scale=1.0, detail=1.0, rough=0.3)
    spark_zone = m("MULTIPLY", smooth(d, m("MULTIPLY", half, -3.0), m("MULTIPLY", half, -0.5)), m("SUBTRACT", 1.0, smooth(d, 0.0, m("MULTIPLY", trail, 0.9))))
    sparks = m("MULTIPLY", smooth(sp, 0.64, 0.7), spark_zone)

    # v3: 안쪽 꼬리를 옅게 (Roblox 에서 판 안이 크림색으로 꽉 차 "부침개"처럼 보였음, 2026-12-04)
    inten = m("ADD", m("MULTIPLY", front, 1.15), m("MULTIPLY", m("MULTIPLY", tail, m("POWER", streak, 2.0)), 0.22))
    inten = m("MULTIPLY", inten, keep)
    inten = m("ADD", inten, m("MULTIPLY", sparks, 1.1))
    inten = m("MULTIPLY", inten, gain)
    _emit_out(inten, GOLD_STOPS)
    _plane("LevelUpRingPlane", mat)

    for f in range(1, frames + 1):
        t = (f - 1) / (frames - 1)
        e = 1 - (1 - t) ** 3
        _key(rad.node.outputs[0], f, 0.15 + 0.75 * e)
        _key(half.node.outputs[0], f, 0.075 - 0.05 * t)
        _key(trail.node.outputs[0], f, 0.12 + 0.3 * e)
        _key(gain.node.outputs[0], f, (1 - t) ** 0.7 * (0.6 + 0.4 * min(1, t * 12)))
        _key(erode.node.outputs[0], f, max(0.0, (t - 0.4) / 0.6) ** 1.6 * 0.9)
        _key(tw.node.outputs[0], f, t * 1.6)
    return sc


def build_ember(frames=16):
    _clear()
    sc = vfx_scene("VFX_LevelUpEmber", ortho_scale=2.0, cam_dir=(0, -1, 0))
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.samples = 8
    mat = _new_mat("LevelUpEmberMat")
    tc = N("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    sep = N("ShaderNodeSeparateXYZ")
    L(obj, sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    ln = N("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L(obj, ln.inputs[0])
    r = ln.outputs["Value"]
    th = m("ARCTAN2", y, x)
    cx, sy = m("COSINE", th), m("SINE", th)
    tw = value(0.0)
    # 반복 루프: 시간 노이즈를 원 위에서 돌려 16칸 끝 = 처음
    wa = value(0.0)
    wb = value(1.0)
    # v2: 뾰족한 별(그림 같음) 대신 둥글게 일렁이는 덩이
    shape = noise(m("ADD", m("MULTIPLY", cx, 1.2), wa), m("ADD", m("MULTIPLY", sy, 1.2), wb), tw, scale=1.0, detail=1.5, rough=0.4)
    rr = m("ADD", r, m("MULTIPLY", m("SUBTRACT", shape, 0.5), 0.16))
    core = m("SUBTRACT", 1.0, smooth(rr, 0.0, 0.32))
    glow = m("MULTIPLY", m("SUBTRACT", 1.0, smooth(r, 0.1, 0.95)), 0.35)
    inten = m("ADD", m("MULTIPLY", m("POWER", core, 1.4), 1.2), glow)
    _emit_out(inten, GOLD_STOPS)
    _plane("LevelUpEmberPlane", mat)
    p = bpy.data.objects["LevelUpEmberPlane"]
    p.rotation_euler = (pymath.pi / 2, 0, 0)
    for f in range(1, frames + 1):
        a = (f - 1) / frames * 2 * pymath.pi
        _key(wa.node.outputs[0], f, pymath.cos(a) * 0.6)
        _key(wb.node.outputs[0], f, pymath.sin(a) * 0.6)
        _key(tw.node.outputs[0], f, 0.0)
    return sc


# ───────────────────────── 이어진 도넛 연기 고리 (2026-12-04 사용자: "담배 연기 도넛처럼 원형으로 이어져 퍼지게")
#   LevelUpSmoke  위에서 본 볼륨 연기 도넛 8x8 = 64칸(칸 128px), 1.2초
#   - 한 줄로 이어진 관(토러스) 모양 연기가 바깥으로 퍼지며 굴러감(관 단면을 따라 노이즈가 돎 = 소용돌이 고리)
#   - 관이 점점 굵어지고 옅어지다가 끝에 결을 따라 풀어져 사라짐. 낮은 옆빛으로 관 위는 밝고 안쪽 아래는 그늘 → 위에서 봐도 둥근 관
#   - 고리 중심 반지름 0.12 → 0.8 (칸 반지름 기준). Roblox 판 크기 = 원하는 반지름 * 2 / 0.8
#   렌더: build_smoke() 로 .blend 저장 → 명령줄 Blender 4개 병렬 → pack_sheet (볼륨이라 프레임당 수십 초)
def _sun(sc, name, energy, rot):
    sun = bpy.data.lights.new(name, "SUN")
    sun.energy = energy
    sun.angle = 0.4
    o = bpy.data.objects.new(name, sun)
    o.rotation_euler = rot
    sc.collection.objects.link(o)


def build_smoke(frames=64, save_path=None):
    _clear()
    sc = vfx_scene("VFX_LevelUpSmoke", ortho_scale=2.0, cam_dir=(0, 0, 1))
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.samples = 32
    sc.render.resolution_x = sc.render.resolution_y = 128
    sc.render.resolution_percentage = 100
    try:
        sc.cycles.volume_step_rate = 1.0
        sc.cycles.volume_max_steps = 256
    except Exception:
        pass
    sc.camera.rotation_euler = (0.0, 0.0, 0.0)
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.7, 0.72, 0.76, 1)
    bg.inputs[1].default_value = 0.5
    _sun(sc, "SmokeSun", 7.0, (1.0, 0.0, 0.7))

    bpy.ops.mesh.primitive_cube_add(size=2.0)
    box = bpy.context.active_object
    box.name = "SmokeDonut"
    box.scale = (1.0, 1.0, 0.35)

    global N, L
    mat = bpy.data.materials.new("LevelUpSmokeVol")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputMaterial")
    vol = N("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
    vol.inputs["Anisotropy"].default_value = 0.2
    geo = N("ShaderNodeNewGeometry")
    sep = N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Position"], sep.inputs[0])
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    rxy = m("SQRT", m("ADD", m("MULTIPLY", x, x), m("MULTIPLY", y, y)))
    th = m("ARCTAN2", y, x)
    cth, sth = m("COSINE", th), m("SINE", th)

    R = value(0.12)       # 고리 중심 반지름
    rmin = value(0.05)    # 관 굵기
    roll = value(0.0)     # 관 단면을 따라 도는 각 (구름)
    tw = value(0.0)       # 노이즈 시간
    dens = value(30.0)
    erode = value(0.0)

    rr = m("SUBTRACT", rxy, R)
    ca, sa = m("COSINE", roll), m("SINE", roll)
    ra = m("SUBTRACT", m("MULTIPLY", rr, ca), m("MULTIPLY", z, sa))
    za = m("ADD", m("MULTIPLY", rr, sa), m("MULTIPLY", z, ca))

    def tnoise(kt, kr, scale, detail, rough, wofs=0.0):
        """고리를 따라(각도) + 관 단면(구르는 좌표) 노이즈. 각도는 cos/sin 이라 이음매 없음"""
        vec = N("ShaderNodeCombineXYZ")
        L(m("ADD", m("MULTIPLY", cth, kt), m("MULTIPLY", ra, kr)), vec.inputs["X"])
        L(m("ADD", m("MULTIPLY", sth, kt), m("MULTIPLY", za, kr)), vec.inputs["Y"])
        L(m("MULTIPLY", m("ADD", ra, za), kr * 0.5), vec.inputs["Z"])
        n = N("ShaderNodeTexNoise")
        n.noise_dimensions = "4D"
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        L(vec.outputs[0], n.inputs["Vector"])
        L(m("ADD", tw, wofs), n.inputs["W"])
        return n.outputs["Fac"]

    # 관 굵기를 고리 둘레로 조금씩 다르게 (뭉게뭉게 하지만 끊기지는 않게: 최소 0.7배)
    lump = tnoise(1.4, 0.0, 1.0, 2.0, 0.5)
    thick = m("MULTIPLY", rmin, m("ADD", 0.7, m("MULTIPLY", lump, 0.7)))
    # 관 안의 결: 구르는 좌표 노이즈 (소용돌이 감김)
    swirl = tnoise(3.0, 9.0, 1.0, 6.0, 0.62, 3.1)
    fine = tnoise(6.0, 22.0, 1.0, 8.0, 0.68, 7.7)
    # v2: 관 가장자리를 결 노이즈로 밀고 당겨 가닥이 풀려 나오게 (v1 은 매끈한 플라스틱 관 같았음)
    dq = m("SUBTRACT", m("SQRT", m("ADD", m("MULTIPLY", ra, ra), m("MULTIPLY", za, za))), thick)
    dq = m("SUBTRACT", dq, m("MULTIPLY", m("SUBTRACT", swirl, 0.5), m("MULTIPLY", thick, 1.3)))
    dq = m("SUBTRACT", dq, m("MULTIPLY", m("SUBTRACT", fine, 0.5), m("MULTIPLY", thick, 0.6)))
    # 가운데가 가장 진하고 바깥으로 길게 옅어짐 (단단한 벽 대신 부드러운 연기)
    core = m("SUBTRACT", 1.0, smooth(dq, m("MULTIPLY", thick, -0.9), m("MULTIPLY", thick, 0.5)))
    texture = m("MULTIPLY", smooth(swirl, m("ADD", 0.22, m("MULTIPLY", erode, 0.35)), m("ADD", 0.62, m("MULTIPLY", erode, 0.3))), m("ADD", 0.35, m("MULTIPLY", fine, 0.9)))
    d = m("MULTIPLY", m("MULTIPLY", core, texture), dens)
    L(d, vol.inputs["Density"])
    L(vol.outputs["Volume"], out.inputs["Volume"])
    box.data.materials.append(mat)

    for f in range(1, frames + 1):
        t = (f - 1) / (frames - 1)
        e = 1 - (1 - t) ** 3
        _key(R.node.outputs[0], f, 0.12 + 0.68 * e)
        _key(rmin.node.outputs[0], f, 0.05 + 0.08 * e)
        _key(roll.node.outputs[0], f, 5.0 * e)
        _key(tw.node.outputs[0], f, 1.4 * t)
        _key(dens.node.outputs[0], f, 18.0 * (1 - t) ** 1.2 + 0.4)
        _key(erode.node.outputs[0], f, max(0.0, (t - 0.45) / 0.55) ** 1.5)
    if save_path:
        bpy.ops.wm.save_as_mainfile(filepath=save_path)
    print("smoke scene ready")
    return sc
