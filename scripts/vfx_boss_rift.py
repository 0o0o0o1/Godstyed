# 셔터 갑각 등장 "차원 균열" 플립북 (2026-12-04, 기획: docs/보스등장연출_개선_계획서.md 2단계)
# 사용자 결정: 열림 1회 + 속 차원 반복 두 장, 색 = 녹슨 주황 가장자리 + 검붉은 속.
# 시트 두 장 (발광 + 알파, 칸 256px, 4x4 = 16칸, 1024 시트):
#   RiftOpen  셔터가 터진 뒤 틈이 벌어짐 1회 (~0.55초). 0칸 = 빛 선, 끝 칸 = RiftLoop 0칸과 같은 모양·같은 시간
#   RiftLoop  열린 틈 반복 (~1.3초, 끝 칸 → 0칸 이음매 없음: 시간 노이즈를 원 위에서 돌림)
# 판 = 균열 평면, 실제 크기 PW x PH 스터드 (Rift 모듈 RIFT_SIZE 23x30 기준 W*1.2, H*1.06).
#   셰이더는 스터드 단위 좌표(u, v)로 그림 → Roblox 에서 판을 PW x PH 로 늘리면 비율이 맞음.
# 모양: 세로로 찢긴 틈(가운데가 넓은 렌즈꼴, 좌우 가장자리가 다르게 뜯김) / 속 = 거의 검은 진홍 + 소용돌이 결 + 먼 곳 붉은 빛 /
#   가장자리 = 달군 쇠처럼 흰 주황 심 → 주황 → 녹 / 틈에서 공간으로 번지는 가는 금(깨진 유리처럼) / 가장자리에서 튀는 불씨
# 실행:
#   D:\blender.exe -b --factory-startup --python-expr "exec(open(r'D:\god\scripts\vfx_sheet_kit.py', encoding='utf-8').read()); exec(open(r'D:\god\scripts\vfx_boss_rift.py', encoding='utf-8').read()); build_rift('open'); render_sheet('RiftOpen', frames=16, cell=256, grid=4); build_rift('loop'); render_sheet('RiftLoop', frames=16, cell=256, grid=4)"
# 가장자리만 (2026-12-26, 틈 깊이감 — scripts/vfx_boss_rift_depth.py 의 깊이 겹을 덮음): 위 명령에서
#   build_rift('open', mode='rim'); render_sheet('RiftRimOpen', ...); build_rift('loop', mode='rim'); render_sheet('RiftRimLoop', ...)
#   build_rift('loop', mode='mask'); render_sheet('RiftMask', frames=1, cell=1024, grid=1)
import bpy
import math as pymath

PW, PH = 27.6, 31.8  # 판 크기 (스터드)
OPEN_SPAN = 1.4      # 열림 시트가 도는 시간 각 (끝 = 0 → 반복 시트 0칸과 같은 시간)
LOOP_R = 0.4         # 시간 원 반지름 (클수록 한 바퀴 동안 많이 변함)

N = L = None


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


def add(*xs):
    out = xs[0]
    for x in xs[1:]:
        out = m("ADD", out, x)
    return out


def mul(*xs):
    out = xs[0]
    for x in xs[1:]:
        out = m("MULTIPLY", out, x)
    return out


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


def noise(x, y, z=None, w=None, scale=1.0, detail=4.0, rough=0.55):
    vec = N("ShaderNodeCombineXYZ")
    L(x, vec.inputs["X"]) if not isinstance(x, (int, float)) else None
    L(y, vec.inputs["Y"]) if not isinstance(y, (int, float)) else None
    if z is not None:
        if isinstance(z, (int, float)):
            vec.inputs["Z"].default_value = z
        else:
            L(z, vec.inputs["Z"])
    n = N("ShaderNodeTexNoise")
    n.noise_dimensions = "4D" if w is not None else "3D"
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    L(vec.outputs[0], n.inputs["Vector"])
    if w is not None:
        if isinstance(w, (int, float)):
            n.inputs["W"].default_value = w
        else:
            L(w, n.inputs["W"])
    return n.outputs["Fac"]


def voronoi_edge(x, y, z, scale):
    """깨진 금: 보로노이 칸 경계까지 거리 (0 = 금 위)"""
    vec = N("ShaderNodeCombineXYZ")
    L(x, vec.inputs["X"])
    L(y, vec.inputs["Y"])
    if isinstance(z, (int, float)):
        vec.inputs["Z"].default_value = z
    else:
        L(z, vec.inputs["Z"])
    v = N("ShaderNodeTexVoronoi")
    feats = [i.identifier for i in v.bl_rna.properties["feature"].enum_items]
    v.feature = next(f for f in feats if "EDGE" in f)
    v.inputs["Scale"].default_value = scale
    try:
        v.inputs["Randomness"].default_value = 0.9
    except Exception:
        pass
    L(vec.outputs[0], v.inputs["Vector"])
    return v.outputs["Distance"]


def _key(sock, frame, v):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=frame)


def _clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def _rift_material(mode="full"):
    """반환: 재질, 애니메이션 값 소켓들 dict
    mode: full = 틈 속까지 한 장 / rim = 틈 속이 투명한 가장자리만 (깊이 겹을 덮는 맨 위 그림) / mask = 틈 속만 흰색"""
    global N, L
    mat = bpy.data.materials.new("BossRiftMat")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    L = nt.links.new

    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    u = mul(sep.outputs["X"], PW / 2)  # 스터드
    v = mul(sep.outputs["Y"], PH / 2)

    op = value(1.0)     # 틈 열림 0..1 (1.0 넘으면 살짝 더 벌어짐)
    heat = value(1.0)   # 가장자리 달굼 (열릴 때 높음)
    crackr = value(9.0) # 금이 퍼진 거리 (스터드)
    tz = value(LOOP_R)  # 시간: (tz, tw) 가 원 위를 돎
    tw = value(0.0)

    # ── 틈 가운데 선: 세로로 굽이침 (시간 무관 = 모양 고정)
    cx = mul(m("SUBTRACT", noise(mul(v, 0.05), 0.0, 3.3, scale=1.0, detail=2.0, rough=0.5), 0.5), 5.0)
    du = m("SUBTRACT", u, cx)
    side = m("SIGN", du)
    adu = m("ABSOLUTE", du)
    # ── 폭: 위아래 끝은 가늘게, 좌우가 따로 불룩·잘록 (v2: 매끈한 달걀꼴이 만화 포털 같았음)
    # v3: 보스(폭 19, 높이 21)가 지나가게 — 가장 넓은 곳 = 몸통 높이(v −3), 발밑(v −15)도 9 스터드쯤 열림
    vv = mul(m("SUBTRACT", v, -3.0), 1.0 / 13.8)
    prof = m("POWER", m("MAXIMUM", m("SUBTRACT", 1.0, mul(vv, vv)), 0.0), 0.5)
    swell = noise(mul(v, 0.09), mul(side, 4.0), 7.1, scale=1.0, detail=2.0, rough=0.5)
    hw = mul(op, 8.4, prof, add(0.6, mul(smooth(swell, 0.3, 0.72), 0.55)))
    # ── 뜯긴 가장자리: 2D 노이즈 등고선(가로 줄무늬 없이) + 보로노이 칸 경계로 각진 이빨 + 잔 떨림(시간)
    jagA = noise(mul(u, 0.30), mul(v, 0.21), 1.7, scale=1.0, detail=6.0, rough=0.64)
    jagB = voronoi_edge(mul(u, 0.26), mul(v, 0.17), 2.2, 1.0)
    jitter = noise(mul(u, 0.9), mul(v, 0.9), tz, tw, scale=1.0, detail=2.0, rough=0.5)
    jamp = mul(m("MINIMUM", mul(op, 2.2), 1.0), m("POWER", prof, 0.5))
    jag = add(mul(m("SUBTRACT", jagA, 0.5), 4.2), mul(m("SUBTRACT", 0.16, jagB), 4.0), mul(m("SUBTRACT", jitter, 0.5), 0.45))
    d = add(m("SUBTRACT", adu, hw), mul(jag, jamp))  # <0 = 틈 안, 0 = 가장자리
    d = m("MAXIMUM", d, m("SUBTRACT", 0.06, hw))  # 폭 0 인 곳(끝)은 안 열림
    inside = m("SUBTRACT", 1.0, smooth(d, -0.1, 0.1))
    # 틈 끝에서 판 끝까지 이어지는 가는 빛 선
    tip = mul(m("SUBTRACT", 1.0, smooth(adu, 0.0, add(0.12, mul(heat, 0.05)))), m("SUBTRACT", 1.0, smooth(v, 10.0, 15.8)), m("SUBTRACT", 1.0, inside))

    # ── 틈 속: 거의 검정 + 먼 곳 진홍 결 (도메인 왜곡) + 가장자리 쪽 열기
    q = noise(mul(u, 0.09), mul(v, 0.07), tz, tw, scale=1.0, detail=3.0, rough=0.5)
    wu = add(u, mul(m("SUBTRACT", q, 0.5), 14.0))
    wv = add(v, mul(m("SUBTRACT", q, 0.5), 10.0))
    f = noise(mul(wu, 0.2), mul(wv, 0.13), mul(tz, 1.6), mul(tw, 1.6), scale=1.0, detail=3.0, rough=0.45)  # 2026-12-04 detail 7→3: 가까이서 얼룩덜룩
    depth = m("MAXIMUM", m("SUBTRACT", 0.0, d), 0.0)  # 가장자리에서 안쪽으로 스터드
    ridge = m("SUBTRACT", 1.0, smooth(m("ABSOLUTE", m("SUBTRACT", f, 0.5)), 0.0, 0.07))  # 결 폭 넓고 부드럽게
    core_glow = m("EXPONENT", mul(add(mul(du, du, 1.0 / 14.0), mul(v, v, 1.0 / 70.0)), -1.0))
    deep = smooth(depth, 0.6, 4.0)
    swirl = m("POWER", smooth(f, 0.35, 0.8), 2.0)
    inner_heat = mul(m("SUBTRACT", 1.0, smooth(depth, 0.0, 1.3)), inside)

    # ── 가장자리: 달군 구간(흰 주황 심)과 식은 구간(검은 녹 딱지)이 섞임
    flick = noise(mul(u, 0.18), mul(v, 0.16), mul(tz, 1.4), mul(tw, 1.4), scale=1.0, detail=3.0, rough=0.55)
    hot = smooth(flick, 0.36, 0.62)
    rimw = mul(add(0.3, mul(hot, 0.55)), add(0.65, mul(heat, 0.35)))
    dout = m("MAXIMUM", d, 0.0)
    rim = mul(m("SUBTRACT", 1.0, smooth(dout, 0.0, rimw)), smooth(d, -0.4, 0.0))
    rim_core = m("SUBTRACT", 1.0, smooth(m("ABSOLUTE", d), 0.0, mul(rimw, 0.4)))
    # 틈 밖: 그을린 어두운 기운 + 달군 구간 앞의 열기
    scorch = mul(m("EXPONENT", mul(dout, -0.75)), m("GREATER_THAN", d, 0.0), m("MINIMUM", op, 1.0))
    halo = mul(m("EXPONENT", mul(dout, -1.1)), m("GREATER_THAN", d, 0.0), hot, m("MINIMUM", op, 1.0))

    # ── 공간에 번지는 가는 금 (틈 주변 crackr 스터드 안, 깨진 유리)
    ce = voronoi_edge(mul(u, 0.11), mul(v, 0.08), 5.5, 1.0)
    cn = noise(mul(u, 0.2), mul(v, 0.2), 8.8, scale=1.0, detail=3.0, rough=0.5)
    crack_line = m("SUBTRACT", 1.0, smooth(ce, 0.0, 0.01))
    crack_fade = m("SUBTRACT", 1.0, smooth(dout, mul(crackr, 0.25), crackr))
    crack = mul(crack_line, crack_fade, smooth(cn, 0.45, 0.56), m("GREATER_THAN", d, 0.25))

    # ── 불씨: 가장자리 근처 작은 점 (시간에 따라 반짝)
    sp = noise(mul(u, 1.3), mul(v, 1.3), mul(tz, 5.0), mul(tw, 5.0), scale=1.0, detail=1.0, rough=0.3)
    ember = mul(smooth(sp, 0.72, 0.76), m("SUBTRACT", 1.0, smooth(dout, 0.3, 3.0)), m("GREATER_THAN", d, 0.3), m("MINIMUM", op, 1.0))

    # ── 빛 + 알파 합성 (층별 세기 x 색, 선형값 — Standard 보기)
    heatk = add(0.7, mul(heat, 0.3))
    cold = m("SUBTRACT", 1.0, hot)
    layers = [
        # 틈 속 (불투명): 바닥 거의 검정, 진홍 결은 아주 어둡게, 가운데 먼 빛 약하게
        (inside, (0.004, 0.0, 0.002)),
        (mul(inside, swirl, deep), (0.05, 0.002, 0.007)),
        (mul(inside, ridge, m("POWER", swirl, 0.5), deep), (0.34, 0.025, 0.016)),
        (mul(inside, core_glow, deep), (0.045, 0.002, 0.007)),
        (mul(inner_heat, hot, heatk), (0.55, 0.09, 0.02)),
        (mul(inner_heat, cold, 0.4), (0.12, 0.02, 0.01)),
        # 가장자리: 달군 구간 / 식은 녹 딱지
        (mul(rim, hot, heatk), (1.0, 0.34, 0.07)),
        (mul(rim, cold), (0.09, 0.025, 0.012)),
        (mul(rim_core, hot, heatk, 1.5), (1.0, 0.8, 0.55)),
        (mul(rim_core, cold, 0.5), (0.5, 0.12, 0.03)),
        (mul(tip, heatk), (1.0, 0.6, 0.3)),
        # 틈 밖
        (mul(halo, 0.6, heatk), (0.85, 0.2, 0.05)),
        (mul(crack, heatk), (1.0, 0.5, 0.18)),
        (mul(ember, 1.6), (1.0, 0.7, 0.35)),
    ]
    # 가장자리만: 틈 속은 안쪽 1.7 스터드까지만 그을려 스며들고 그 뒤는 투명
    lip = mul(inside, m("POWER", m("SUBTRACT", 1.0, smooth(depth, 0.0, 1.7)), 1.3))
    if mode == "rim":
        layers = [layers[0]] + layers[4:]
    elif mode == "mask":
        layers = [(inside, (1.0, 1.0, 1.0))]
    rgb = []
    for ch in range(3):
        acc = None
        for s, col in layers:
            t = mul(s, col[ch])
            acc = t if acc is None else m("ADD", acc, t)
        rgb.append(acc)
    alpha = lip if mode == "rim" else inside
    for a_ in () if mode == "mask" else (rim, tip, mul(scorch, 0.4), mul(halo, 0.35), mul(crack, 0.95), ember):
        alpha = m("MAXIMUM", alpha, a_)
    alpha = m("MINIMUM", alpha, 1.0)

    col = N("ShaderNodeCombineXYZ")
    for i, k in enumerate(("X", "Y", "Z")):
        L(rgb[i], col.inputs[k])
    em = N("ShaderNodeEmission")
    L(col.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(alpha, mix.inputs["Fac"])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[0], out.inputs["Surface"])
    sock = lambda s: s.node.outputs[0]
    return mat, {"op": sock(op), "heat": sock(heat), "crackr": sock(crackr), "tz": sock(tz), "tw": sock(tw)}


def build_rift(kind="loop", frames=16, mode="full"):
    _clear()
    sc = vfx_scene("VFX_BossRift_" + kind, ortho_scale=2.0, cam_dir=(0, -1, 0))
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.samples = 24
    mat, k = _rift_material(mode)
    bpy.ops.mesh.primitive_plane_add(size=2.0)
    p = bpy.context.active_object
    p.name = "RiftPlane"
    p.data.materials.append(mat)
    p.rotation_euler = (pymath.pi / 2, 0, 0)  # 정면 카메라(−Y 쪽)를 봄, 오브젝트 X = 오른쪽, Y = 위

    def time_at(a):
        return LOOP_R * pymath.cos(a), LOOP_R * pymath.sin(a)

    for fr in range(1, frames + 1):
        if kind == "loop":
            a = (fr - 1) / frames * 2 * pymath.pi
            o, h, cr = 1.0, 1.0, 9.0
        else:
            t = (fr - 1) / (frames - 1)
            a = -OPEN_SPAN * (1 - t)
            # 빛 선(0.04) → 확 벌어졌다(1.06) → 제자리(1.0)
            e = 1 - (1 - t) ** 3
            o = 0.04 + 0.96 * e + 0.08 * pymath.sin(pymath.pi * min(1, t / 0.85)) * (t > 0.35)
            o = min(o, 1.07) if t < 1 else 1.0
            h = 1.0 + 2.2 * (1 - t) ** 1.5
            cr = 9.0 * min(1.0, 0.15 + t * 1.6)
        z, w = time_at(a)
        _key(k["op"], fr, o)
        _key(k["heat"], fr, h)
        _key(k["crackr"], fr, cr)
        _key(k["tz"], fr, z)
        _key(k["tw"], fr, w)
    print("rift scene ready:", kind)
    return sc
