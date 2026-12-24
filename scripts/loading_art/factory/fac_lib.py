# 공장 로딩 그림 도우미 (scripts/thumbnail/thumb_lib.py 를 본떠 공장용으로 고침, 2026-12-24)
# 자료 = exports/loading_factory/sw.json + sw.bin (공장 place 를 편집 모드에서 읽기만 해서 받은 모양·자리·재질) + tex/<그림번호>.png
# 좌표: Roblox (x, y, z) → Blender (x, -z, y) → 카메라가 원점에서 +Y 를 보도록 통째로 돌림. 1 스터드 = 1 단위
import bpy, json, math, os, random
import numpy as np
from mathutils import Matrix, Vector, Euler

ROOT = r"D:\god"
DATA = os.path.join(ROOT, "exports", "loading_factory")
EXP = os.path.join(ROOT, "exports")
T1K = os.path.join(EXP, "thumbnail", "t1k")          # 썸네일 때 줄여 둔 우리 도로·폐차 그림 (읽기만)
R2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
B2R = R2B.inverted()


def cf(c):
    x, y, z, a, b, c_, d, e, f, g, h, i = c
    return Matrix(((a, b, c_, x), (d, e, f, y), (g, h, i, z), (0, 0, 0, 1)))


def ang(x, y, z):
    r = math.radians
    return Matrix.Rotation(r(x), 4, "X") @ Matrix.Rotation(r(y), 4, "Y") @ Matrix.Rotation(r(z), 4, "Z")


def srgb(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


class Store:
    def __init__(self, man="sw.json", geo="sw.bin"):
        self.j = json.load(open(os.path.join(DATA, man)))
        self.raw = np.memmap(os.path.join(DATA, geo), dtype=np.uint8, mode="r")
        self.cache = {}

    def arrays(self, mi):
        m = self.j["meshes"][mi - 1]
        if m.get("fail"):
            return None
        o, nv, nu, nf = m["off"], m["nv"], m["nu"], m["nf"]

        def take(n):
            nonlocal o
            a = np.frombuffer(self.raw[o:o + n * 2].tobytes(), dtype="<u2"); o += n * 2
            return a
        lo, hi = np.array(m["lo"]), np.array(m["hi"]); ulo, uhi = np.array(m["ulo"]), np.array(m["uhi"])
        v = np.stack([take(nv) for _ in range(3)], 1) / 65535 * (hi - lo) + lo
        uv = np.stack([take(nu) for _ in range(2)], 1) / 65535 * (uhi - ulo) + ulo
        f = np.stack([take(nf) for _ in range(3)], 1).astype(np.int64)
        fu = np.stack([take(nf) for _ in range(3)], 1).astype(np.int64)
        return v, uv, f, fu, np.array(m["ms"])

    def mesh(self, p, mat, smooth=35):
        key = (p["mi"], tuple(p["s"]), mat.name)
        if key in self.cache:
            return self.cache[key]
        a = self.arrays(p["mi"])
        if a is None:
            return None
        v, uv, f, fu, ms = a
        v = v * (np.array(p["s"]) / np.maximum(ms, 1e-6))
        _, first, inv = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True)
        v, f = v[first], inv.reshape(-1)[f]
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, fu = f[ok], fu[ok]
        me = bpy.data.meshes.new(p["n"])
        nf = len(f); me.vertices.add(len(v)); me.loops.add(nf * 3); me.polygons.add(nf)
        me.vertices.foreach_set("co", np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(np.float32).ravel())
        me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
        me.polygons.foreach_set("loop_start", np.arange(0, nf * 3, 3, dtype=np.int32))
        lay = me.uv_layers.new(name="UVMap"); c = uv[fu.reshape(-1)]
        lay.data.foreach_set("uv", np.stack([c[:, 0], 1 - c[:, 1]], 1).astype(np.float32).ravel())
        me.update(calc_edges=True); me.validate(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
        me.materials.append(mat); self.cache[key] = me
        return me


# ---------- 재질 ----------
_img, _mats = {}, {}


def img(path, data=False):
    k = (path, data)
    if k not in _img:
        i = bpy.data.images.load(path, check_existing=False)
        if data:
            i.colorspace_settings.name = "Non-Color"
        _img[k] = i
    return _img[k]


def rtex(n):
    p = os.path.join(DATA, "tex", str(n) + ".png")
    return p if n and str(n).isdigit() and os.path.exists(p) else None


def t1(n):
    p = os.path.join(T1K, n + ".png")
    return p if os.path.exists(p) else None


class N:
    """노드 줄여 쓰기"""

    def __init__(self, name):
        m = bpy.data.materials.new(name); m.use_nodes = True; self.m, self.nt = m, m.node_tree
        self.b = next(n for n in self.nt.nodes if n.type == "BSDF_PRINCIPLED"); _mats[name] = m

    def new(self, t, **k):
        n = self.nt.nodes.new(t)
        for a, v in k.items():
            setattr(n, a, v)
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def tex(self, path, data=False, vec=None, box=False):
        n = self.new("ShaderNodeTexImage"); n.image = img(path, data)
        if box:
            n.projection = "BOX"; n.projection_blend = 0.25
        if vec:
            self.link(vec, n.inputs[0])
        return n

    def pos(self, scale):
        """세상 자리 좌표를 studs/scale 로"""
        g = self.new("ShaderNodeNewGeometry"); s = self.new("ShaderNodeVectorMath", operation="SCALE"); self.link(g.outputs["Position"], s.inputs[0]); s.inputs["Scale"].default_value = 1.0 / scale
        return s.outputs[0]

    def noise(self, vec, scale, detail=4, rough=0.6, lo=0.4, hi=0.65):
        n = self.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        self.link(vec, n.inputs["Vector"]); r = self.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
        self.link(n.outputs[0], r.inputs["Value"]); return r.outputs["Result"]

    def mix(self, a, b, f, mode="MIX"):
        x = self.new("ShaderNodeMix", data_type="RGBA", blend_type=mode); x.clamp_result = False
        fi = [i for i in x.inputs if i.type == "VALUE"][0]; c = [i for i in x.inputs if i.type == "RGBA"]
        for s, v in ((fi, f), (c[0], a), (c[1], b)):
            if hasattr(v, "links"):
                self.link(v, s)
            elif isinstance(v, (tuple, list)):
                s.default_value = (*v[:3], 1)
            else:
                s.default_value = v
        return [o for o in x.outputs if o.type == "RGBA"][0]

    def math(self, op, a, b):
        x = self.new("ShaderNodeMath", operation=op)
        for s, v in ((x.inputs[0], a), (x.inputs[1], b)):
            if hasattr(v, "links"):
                self.link(v, s)
            else:
                s.default_value = v
        return x.outputs[0]

    def side(self):
        """옆면 = 1, 위아래 면 = 0"""
        g = self.new("ShaderNodeNewGeometry"); s = self.new("ShaderNodeSeparateXYZ"); self.link(g.outputs["Normal"], s.inputs[0]); return self.math("LESS_THAN", self.math("ABSOLUTE", s.outputs[2], 0.0), 0.5)

    def streak(self, wide, tall, lo=0.40, hi=0.66):
        """세로로 흘러내린 얼룩 (가로 wide, 세로 tall studs)"""
        g = self.new("ShaderNodeNewGeometry"); s = self.new("ShaderNodeVectorMath", operation="MULTIPLY"); self.link(g.outputs["Position"], s.inputs[0]); s.inputs[1].default_value = (1 / wide, 1 / wide, 1 / tall)
        return self.noise(s.outputs[0], 1.0, 5, 0.62, lo, hi)

    def normal(self, col, strength=1.0):
        k = self.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = strength; self.link(col, k.inputs["Color"]); self.link(k.outputs[0], self.b.inputs["Normal"])

    def set(self, **k):
        for a, v in k.items():
            s = self.b.inputs[a.replace("_", " ")]
            if hasattr(v, "links"):
                self.link(v, s)
            else:
                s.default_value = (*v[:3], 1) if isinstance(v, (tuple, list)) else v
        return self.m


def flat(name, color, rough=0.7, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    if name in _mats:
        return _mats[name]
    n = N(name); n.set(Base_Color=color, Roughness=rough, Metallic=metal, Alpha=alpha)
    if emit:
        n.set(Emission_Color=emit, Emission_Strength=estr)
    return n.m


def sa_mat(p, metal_gain=0.75):
    """SurfaceAppearance: 게임 그림 그대로 (색 × 물들임, 노멀, 거칠기, 금속)"""
    s = p["sa"]; key = "sa_" + "_".join(s[:4]) + "_" + s[5] + ("_e" if p.get("em") and rtex(p["em"][0]) else "")
    if key in _mats:
        return _mats[key]
    c = rtex(s[0])
    if not c:                                    # 그림을 못 찾은 작은 소품: 이름에 맞는 색 + 녹
        q = dict(p); q["m"] = "Metal"; q["col"] = {"Prop_OilDrum": "5b4a3e", "Prop_PropaneTank": "8d5326", "Prop_BarrelStove": "4a3428", "Prop_StorageCart": "565a55", "Prop_ToolChest": "6b2f22", "Prop_MilitaryCrate": "4c4d38"}.get("_".join(p["n"].split("_")[:2]), p["col"])
        return plain(q)
    n = N(key); t = n.tex(c); col = t.outputs["Color"]
    if s[5].lower() != "ffffff":
        col = n.mix(col, srgb(s[5]), 1.0, "MULTIPLY")
    # 넓은 얼룩: 같은 무늬가 되풀이되어 보이지 않게 세상 자리 기준의 큰 그을음을 얹음
    if not key.endswith("_e") and p["k"].startswith("W/"):
        g = n.noise(n.pos(26), 1.0, 5, 0.62, 0.36, 0.70); col = n.mix(col, n.mix(col, (0.42, 0.36, 0.33), 1.0, "MULTIPLY"), g)
        g2 = n.noise(n.pos(7), 1.0, 3, 0.55, 0.52, 0.80); col = n.mix(col, n.mix(col, (1.35, 1.12, 0.92), 1.0, "MULTIPLY"), g2)
    n.set(Base_Color=col)
    if rtex(s[1]):
        n.normal(n.tex(rtex(s[1]), True).outputs["Color"])
    if rtex(s[2]):
        n.set(Roughness=n.tex(rtex(s[2]), True).outputs["Color"])
    else:
        n.set(Roughness=0.7)
    if rtex(s[3]):
        n.set(Metallic=n.math("MULTIPLY", n.tex(rtex(s[3]), True).outputs["Color"], metal_gain))
    if s[4] == "Transparency":
        n.link(t.outputs["Alpha"], n.b.inputs["Alpha"])
    if key.endswith("_e"):
        e = n.tex(rtex(p["em"][0]), True); n.set(Emission_Color=srgb(p["em"][2])); n.link(n.math("MULTIPLY", e.outputs["Color"], float(p["em"][1]) * 1.6), n.b.inputs["Emission Strength"])
    return n.m


KIND = {  # 재질: (거칠기, 금속, 그을음 세기, 얼룩 색)
    "Metal": (0.55, 0.45, 0.55, (0.17, 0.075, 0.035)), "CorrodedMetal": (0.8, 0.2, 0.8, (0.20, 0.08, 0.035)), "DiamondPlate": (0.5, 0.5, 0.5, (0.13, 0.07, 0.04)),
    "Concrete": (0.92, 0, 0.85, (0.075, 0.058, 0.045)), "SmoothPlastic": (0.7, 0, 0.4, (0.10, 0.07, 0.05)), "Plastic": (0.65, 0, 0.4, (0.10, 0.07, 0.05)), "Slate": (0.95, 0, 0.5, (0.05, 0.045, 0.04)),
    "Ground": (0.95, 0, 0.6, (0.06, 0.045, 0.03)), "Mud": (0.7, 0, 0.6, (0.05, 0.035, 0.025)), "Asphalt": (0.9, 0, 0.5, (0.05, 0.045, 0.045)), "Brick": (0.9, 0, 0.6, (0.07, 0.05, 0.04)),
    "Pebble": (0.95, 0, 0.5, (0.06, 0.05, 0.04)), "Basalt": (0.9, 0, 0.5, (0.04, 0.035, 0.035)), "Rubber": (0.85, 0, 0.3, (0.05, 0.045, 0.04)), "Fabric": (0.95, 0, 0.4, (0.08, 0.06, 0.05)),
    "WoodPlanks": (0.85, 0, 0.5, (0.06, 0.04, 0.03)), "Wood": (0.85, 0, 0.5, (0.06, 0.04, 0.03)), "Cardboard": (0.95, 0, 0.4, (0.10, 0.06, 0.04)), "Leather": (0.6, 0, 0.3, (0.05, 0.035, 0.025))}


def plain(p):
    """그림 없는 재질: 파트 색 + 세상 자리 기준 녹·때 (되풀이 없음)"""
    if p["m"] == "Glass":
        return flat("glass_%s" % p["col"], [c * 0.35 for c in srgb(p["col"])], 0.12)
    if p["m"] == "Neon":
        return flat("neon_" + p["col"], srgb(p["col"]), 0.6)
    key = "pl_%s_%s" % (p["m"], p["col"])
    if key in _mats:
        return _mats[key]
    r, mt, am, dirt = KIND.get(p["m"], (0.8, 0, 0.5, (0.08, 0.06, 0.05))); base = srgb(p["col"]); n = N(key)
    if p["m"] in ("Concrete", "Slate", "Pebble", "Basalt", "Brick", "Ground") and t1("conc_c"):
        t = n.tex(t1("conc_c"), False, n.pos(11), True); g = n.mix(t.outputs["Color"], (0.36, 0.35, 0.33), 0.35); col = n.mix(g, [min(1.6, c * 2.6) for c in base], 1.0, "MULTIPLY")
    else:
        col = n.mix(tuple(base), tuple(c * 0.72 for c in base), n.noise(n.pos(5), 1.0, 5, 0.65, 0.35, 0.65))
    if p["m"] == "Concrete":                          # 벽을 타고 흐른 빗물 줄 (세로로 긴 얼룩)
        col = n.mix(col, n.mix(col, (0.34, 0.29, 0.25), 1.0, "MULTIPLY"), n.math("MULTIPLY", n.streak(1.5, 16), n.side()))
    a = n.noise(n.pos(17), 1.0, 6, 0.66, 0.40, 0.68); b = n.noise(n.pos(3.1), 1.0, 4, 0.6, 0.48, 0.66)
    f = n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", a, 0.75), n.math("MULTIPLY", n.math("MULTIPLY", b, a), 0.7)), am)
    n.set(Base_Color=n.mix(col, dirt, f), Roughness=n.math("ADD", n.math("MULTIPLY", f, 0.25), r - 0.05), Metallic=mt)
    return n.m


def tex_mat(p):
    """TextureID 하나만 있는 메시 (소품·트럭 모음 그림)"""
    c = rtex(p["tex"]); key = "tx_" + str(p["tex"])
    if not c:
        return plain(p)
    if key in _mats:
        return _mats[key]
    n = N(key); t = n.tex(c); g = n.noise(n.pos(4), 1.0, 5, 0.65, 0.42, 0.68); n.set(Base_Color=n.mix(t.outputs["Color"], n.mix(t.outputs["Color"], (0.45, 0.33, 0.26), 1.0, "MULTIPLY"), g), Roughness=0.72, Metallic=0.1)
    return n.m


ROT = 0.0        # 장면이 맵에서 돌아간 각 (scene.py 가 넣음)


def ground_mat(p):
    """길·보도·부지: 우리 바닥 그림을 맵 방향에 맞춰 깔고, 큰 얼룩으로 되풀이를 지움"""
    key = "gd_%s_%s" % (p["mv"], p["col"])
    if key in _mats:
        return _mats[key]
    n = N(key); g = n.new("ShaderNodeNewGeometry"); r = n.new("ShaderNodeVectorRotate", rotation_type="Z_AXIS"); n.link(g.outputs["Position"], r.inputs["Vector"]); r.inputs["Angle"].default_value = -ROT + math.radians(45)

    def sc_(k):
        s = n.new("ShaderNodeVectorMath", operation="SCALE"); n.link(r.outputs[0], s.inputs[0]); s.inputs["Scale"].default_value = 1.0 / k
        return s.outputs[0]
    base = srgb(p["col"])
    if "Asphalt" in p["mv"]:
        c = n.tex(t1("asphalt_c"), False, sc_(15)).outputs["Color"]; c2 = n.tex(t1("asphalt_c"), False, sc_(43)).outputs["Color"]; col = n.mix(n.mix(c, c2, 0.35), (1.35, 1.24, 1.20), 1.0, "MULTIPLY")
        n.normal(n.tex(t1("asphalt_n"), True, sc_(15)).outputs["Color"], 1.0); wet = n.noise(n.pos(19), 1.0, 5, 0.6, 0.50, 0.66)
        col = n.mix(col, n.mix(col, (0.50, 0.47, 0.46), 1.0, "MULTIPLY"), wet); col = n.mix(col, (0.115, 0.085, 0.062), n.math("MULTIPLY", n.noise(n.pos(33), 1.0, 6, 0.65, 0.45, 0.70), 0.45))
        n.set(Base_Color=col, Roughness=n.math("SUBTRACT", 0.86, n.math("MULTIPLY", wet, 0.42)))
        return n.m
    lot = p["n"].startswith("Lot"); tx = t1("conc_c") if lot else t1("pave_c")
    c = n.tex(tx, False, sc_(12 if lot else 14)).outputs["Color"]; col = n.mix(c, [min(1.5, b * (2.0 if lot else 0.95)) for b in base], 1.0, "MULTIPLY")
    a = n.noise(n.pos(23), 1.0, 6, 0.66, 0.36, 0.64); b = n.noise(n.pos(4.2), 1.0, 5, 0.62, 0.45, 0.66); n.normal(n.tex(t1("conc_n"), True, sc_(9)).outputs["Color"], 0.8)
    col = n.mix(col, (0.085, 0.062, 0.044) if lot else (0.10, 0.078, 0.058), n.math("ADD", n.math("MULTIPLY", a, 0.62 if lot else 0.42), n.math("MULTIPLY", b, 0.22)))
    if not lot:                                       # 연석 옆면: 흙탕물 튄 때
        col = n.mix(col, n.mix(col, (0.42, 0.36, 0.30), 1.0, "MULTIPLY"), n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", n.streak(1.1, 1.6, 0.36, 0.60), 0.55), 0.45), n.side()))
    n.set(Base_Color=col, Roughness=0.93)
    return n.m


def mat_of(p):
    if p["mv"] in ("Road_AsphaltOld1", "Road_AsphaltOld3", "Sidewalk_Worn"):
        return ground_mat(p)
    if p.get("sa"):
        return sa_mat(p)
    if p.get("tex"):
        return tex_mat(p)
    return plain(p)


# ---------- 상자·원통·쐐기 파트 ----------
def prim(p):
    """(꼭짓점, 면) — Roblox 파트 로컬"""
    x, y, z = [q / 2 for q in p["s"]]; sh = "Wedge" if p["cl"] == "WedgePart" else p.get("sh", "Block")
    if sh == "Cylinder":
        n = 20; r = min(y, z); v, f = [], []
        for s in (-x, x):
            v += [(s, math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r) for i in range(n)]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        return v, f
    if sh == "Wedge":        # 경사: 앞(-Z) 아래 → 뒤(+Z) 위
        v = [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z), (-x, y, z), (x, y, z)]
        return v, [(0, 1, 2, 3), (2, 5, 4, 3), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)]
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


# ---------- 몬스터 자세 ----------
TREE = [("HumanoidRootPart", "LowerTorso", 0.0), ("LowerTorso", "UpperTorso", -0.5), ("UpperTorso", "Head", -0.5)] + [
    q for s in ("Left", "Right") for q in (("UpperTorso", s + "UpperArm", 0.34), (s + "UpperArm", s + "LowerArm", 0.36), (s + "LowerArm", s + "Hand", 0.4),
                                           ("LowerTorso", s + "UpperLeg", 0.42), (s + "UpperLeg", s + "LowerLeg", 0.42), (s + "LowerLeg", s + "Foot", 0.45))]


def fk(store, key, pose, root):
    """부위의 원래 자리에서 관절(부모, 아이, 아이 높이의 몇 배 위)을 세워 돌림. pose[부위] = ((dx,dy,dz), (rx,ry,rz)), 축은 캐릭터 기준(오른쪽 x, 위 y, 뒤 z)"""
    P = {p["n"]: p for p in store.j["parts"] if p["k"] == key}; rest = {n: cf(p["c"]) for n, p in P.items()}
    R0 = rest["HumanoidRootPart"]; rest = {n: R0.inverted() @ m for n, m in rest.items()}; D = {"HumanoidRootPart": root.copy()}      # D = 부위마다 원래 자리에서 옮긴 양
    for a, b, k in TREE:
        c = rest[b].translation + Vector((0, P[b]["s"][1] * k, 0)); d, r = pose.get(b, ((0, 0, 0), (0, 0, 0)))
        D[b] = D[a] @ Matrix.Translation(Vector(d) + c) @ ang(*r) @ Matrix.Translation(-c)
    return {n: D[n.split("__")[0]] @ m for n, m in rest.items() if n.split("__")[0] in D}, rest


def monster(store, key, pose, place, scale=1.0, glow=1.0, where="Mon", tag="mon"):
    """place = Blender 세상 행렬(발바닥 가운데, 앞 = +Y). 돌려줌: 물체 목록"""
    out, rest = fk(store, key, pose, Matrix.Identity(4)); obs = []; miss = []
    for p in store.j["parts"]:
        if p["k"] != key or p["cl"] != "MeshPart" or p["t"] >= 0.95:
            continue
        if p["n"] not in out:
            miss.append(p["n"]); continue
        if p["m"] == "Neon":
            m = flat("%s_glow_%s" % (tag, p["col"]), srgb(p["col"]), emit=srgb(p["col"]), estr=7.0 * glow)
        else:
            m = mat_of(p)
        me = store.mesh(p, m, 40)
        if me is None:
            miss.append(p["n"] + "!"); continue
        o = bpy.data.objects.new("%s_%s" % (key, p["n"]), me); o.matrix_world = R2B @ out[p["n"]] @ B2R; coll(where).objects.link(o); obs.append(o)
    lo = 1e9
    for o in obs:
        co = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get("co", co); m = np.array(o.matrix_world); lo = min(lo, float((co.reshape(-1, 3) @ m[2, :3] + m[2, 3]).min()))
    M = place @ Matrix.Scale(scale, 4) @ Matrix.Translation((0, 0, -lo))
    for o in obs:
        o.matrix_world = M @ o.matrix_world
    if miss:
        print("몬스터에서 빠진 것", key, miss, flush=True)
    return obs
