# 썸네일용 도우미: Studio 에서 읽어 온 모델 자료(exports/thumbnail)를 Blender 로 조립하고 관절 자세를 잡는다 (2026-12-24)
# 자료 = man.json/geo.bin (셔터 갑각·기사의 검·R15 몸) + arm.json/arm.bin (고철 판 조끼) + tex/<에셋번호>.png
# 좌표: Roblox (x, y, z) → Blender (x, -z, y). 1 스터드 = 1 단위. 캐릭터 앞(-Z) = Blender +Y.
import bpy, json, math, os
import numpy as np
from mathutils import Matrix, Vector, Euler

ROOT = r"D:\god"
DATA = os.path.join(ROOT, "exports", "thumbnail")
R2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
B2R = R2B.inverted()


def cf(c):
    x, y, z, a, b, c_, d, e, f, g, h, i = c
    return Matrix(((a, b, c_, x), (d, e, f, y), (g, h, i, z), (0, 0, 0, 1)))


def srgb(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]


class Store:
    """부품 목록 + 메시 자료 한 벌."""

    def __init__(self, man, geo):
        self.j = json.load(open(os.path.join(DATA, man)))
        self.raw = np.fromfile(os.path.join(DATA, geo), dtype=np.uint8)
        self.cache = {}

    def arrays(self, mi):
        m = self.j["meshes"][mi - 1]
        if m.get("fail"):
            return None
        o, nv, nu, nf = m["off"], m["nv"], m["nu"], m["nf"]

        def take(n):
            nonlocal o
            a = np.frombuffer(self.raw[o:o + n * 2].tobytes(), dtype="<u2")
            o += n * 2
            return a
        lo, hi = np.array(m["lo"]), np.array(m["hi"])
        ulo, uhi = np.array(m["ulo"]), np.array(m["uhi"])
        v = np.stack([take(nv) for _ in range(3)], 1) / 65535 * (hi - lo) + lo
        uv = np.stack([take(nu) for _ in range(2)], 1) / 65535 * (uhi - ulo) + ulo
        f = np.stack([take(nf) for _ in range(3)], 1).astype(np.int64)
        fu = np.stack([take(nf) for _ in range(3)], 1).astype(np.int64)
        return v, uv, f, fu, np.array(m["ms"])

    def mesh(self, p, smooth=35):
        """파트 크기에 맞춘 Blender 메시 (파트 로컬, Blender 축)."""
        key = (p["mi"], tuple(p["s"]))
        if key in self.cache:
            return self.cache[key]
        a = self.arrays(p["mi"])
        if a is None:
            return None
        v, uv, f, fu, ms = a
        v = v * (np.array(p["s"]) / ms)
        # 같은 자리 꼭짓점 합치기 (면마다 갈라진 것을 붙여야 모서리 음영이 자연스러움)
        k = np.round(v, 4)
        _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
        v, f = v[first], inv.reshape(-1)[f]
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
        f, fu = f[ok], fu[ok]
        vb = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
        me = bpy.data.meshes.new(p["n"])
        me.from_pydata(vb.tolist(), [], f.tolist())
        lay = me.uv_layers.new(name="UVMap")
        # from_pydata 는 면 순서를 지키므로 그대로 넣음
        c = uv[fu.reshape(-1)]
        if len(c) == len(lay.data):
            lay.data.foreach_set("uv", np.stack([c[:, 0], 1 - c[:, 1]], 1).astype(np.float32).ravel())
        me.validate()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
        self.cache[key] = me
        return me


def tex_path(s):
    n = "".join(ch for ch in s.split("/")[-1].split("=")[-1] if ch.isdigit())
    p = os.path.join(DATA, "tex", n + ".png")
    return p if n and os.path.exists(p) else None


def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data:
        i.colorspace_settings.name = "Non-Color"
    return i


_mats = {}


def material(name, color=(0.5, 0.5, 0.5), tex=None, nor=None, rough=0.6, rtex=None, metal=0.0, mtex=None, emit=None, estr=0.0,
             alpha=1.0, nstr=1.0, gain=1.0, coat=0.0):
    """Principled 재질 하나. tex/nor/rtex/mtex = 그림 경로, gain = 색 밝기 배율."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    if hasattr(m, "use_nodes"):
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def t(path, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img(path, data)
        return n
    if tex:
        n = t(tex, False)
        if gain != 1.0:
            h = nt.nodes.new("ShaderNodeHueSaturation")
            h.inputs["Value"].default_value = gain
            nt.links.new(n.outputs["Color"], h.inputs["Color"])
            nt.links.new(h.outputs["Color"], b.inputs["Base Color"])
        else:
            nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
    if nor:
        n, k = t(nor, True), nt.nodes.new("ShaderNodeNormalMap")
        k.inputs["Strength"].default_value = nstr
        nt.links.new(n.outputs["Color"], k.inputs["Color"])
        nt.links.new(k.outputs["Normal"], b.inputs["Normal"])
    if rtex:
        nt.links.new(t(rtex, True).outputs["Color"], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    if mtex:
        nt.links.new(t(mtex, True).outputs["Color"], b.inputs["Metallic"])
    else:
        b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    b.inputs["Alpha"].default_value = alpha
    _mats[name] = m
    return m


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def put(name, me, mat, world_r, where):
    """world_r = Roblox 축 행렬. 메시는 이미 Blender 축이라 회전만 바꿔 넣음."""
    o = bpy.data.objects.new(name, me)
    if mat and not me.materials:
        me.materials.append(mat)
    o.matrix_world = R2B @ world_r @ B2R
    coll(where).objects.link(o)
    return o


def ang(x, y, z):
    """CFrame.Angles (도)"""
    r = math.radians
    return Matrix.Rotation(r(x), 4, "X") @ Matrix.Rotation(r(y), 4, "Y") @ Matrix.Rotation(r(z), 4, "Z")


def fk(store, key, pose, root=Matrix.Identity(4)):
    """관절(Motor6D/Weld) 사슬을 따라 파트마다 새 CFrame 을 구함. pose[부위] = ((dx,dy,dz), (rx,ry,rz))."""
    rest = {p["n"]: cf(p["c"]) for p in store.j["parts"] if p["k"] == key}
    js = [x for x in store.j["joints"] if x["k"] == key and "c0" in x]
    out = {"HumanoidRootPart": root @ rest["HumanoidRootPart"]}
    left, moved = list(js), True
    while left and moved:
        moved = False
        for j in list(left):
            a, b = j["a"], j["b"]
            t = Matrix.Identity(4)
            if j["cl"] == "Motor6D" and b in pose:
                p, r = pose[b]
                t = Matrix.Translation(p) @ ang(*r)
            if a in out and b not in out:
                out[b] = out[a] @ cf(j["c0"]) @ t @ cf(j["c1"]).inverted()
            elif b in out and a not in out:
                out[a] = out[b] @ cf(j["c1"]) @ t.inverted() @ cf(j["c0"]).inverted()
            else:
                continue
            left.remove(j)
            moved = True
    return out, rest
