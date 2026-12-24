# 로딩 그림(상가) 도우미: 재질·모음·면 만들기·FBX 읽기 (scripts/thumbnail/thumb_lib.py·street.py 에서 필요한 것만 옮겨 고침)
import bpy, json, math, os, random
import numpy as np
import mathutils.noise as mnoise
from mathutils import Matrix, Vector, Euler

ROOT = r"D:\god"
EXP = os.path.join(ROOT, "exports")
OUTD = os.path.join(EXP, "loading", "shop")
TEX = os.path.join(OUTD, "tex")
V = Vector
_mats, _kits = {}, {}


def srgb(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]


def rgb(r, g, b):
    return srgb("%02x%02x%02x" % (int(r), int(g), int(b)))


def tx(n):
    p = os.path.join(TEX, n + ".png")
    return p if os.path.exists(p) else None


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data:
        i.colorspace_settings.name = "Non-Color"
    return i


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, color=(0.5, 0.5, 0.5), tex=None, nor=None, rough=0.6, rtex=None, metal=0.0, emit=None, estr=0.0, nstr=1.0, spec=0.5, tint=None, alpha=False):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = bsdf(m)

    def t(path, data):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(path, data); return n
    if tex:
        n = t(tex, False); src = n.outputs["Color"]
        if tint:
            src = Nodes(nt).mul(src, tint)
        nt.links.new(src, b.inputs["Base Color"])
        if alpha:
            nt.links.new(n.outputs["Alpha"], b.inputs["Alpha"])
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
    if nor:
        n, k = t(nor, True), nt.nodes.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = nstr
        nt.links.new(n.outputs["Color"], k.inputs["Color"]); nt.links.new(k.outputs["Normal"], b.inputs["Normal"])
    if rtex:
        nt.links.new(t(rtex, True).outputs["Color"], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    _mats[name] = m
    return m


class Nodes:
    """노드 몇 개를 짧게 쓰는 도우미"""

    def __init__(self, nt):
        self.nt = nt; self._pos = None

    @property
    def pos(self):
        if self._pos is None:
            self._pos = self.nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        return self._pos

    def _set(self, s, v):
        if hasattr(v, "links"):
            self.nt.links.new(v, s)
        elif s.type == "RGBA":
            s.default_value = (*v, 1) if not isinstance(v, (int, float)) else (v, v, v, 1)
        else:
            s.default_value = v

    def noise(self, sx, sy, sz, detail=4, lo=0.45, hi=0.65, off=(0, 0, 0), rough=0.5, smooth=True, to=(0, 1)):
        nt = self.nt; mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sy, sz); mp.inputs["Location"].default_value = off
        nt.links.new(self.pos, mp.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return self.rng(n.outputs[0], lo, hi, *to, smooth=smooth)

    def rng(self, v, lo, hi, a=0.0, b=1.0, smooth=True):
        r = self.nt.nodes.new("ShaderNodeMapRange")
        if smooth:
            r.interpolation_type = "SMOOTHSTEP"
        for k, x in (("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b)):
            r.inputs[k].default_value = x
        self._set(r.inputs["Value"], v)
        return r.outputs["Result"]

    def mix(self, a, b, fac, mode="MIX"):
        x = self.nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        c = [i for i in x.inputs if i.type == "RGBA"]; f = [i for i in x.inputs if i.type == "VALUE"][0]
        self._set(f, fac); self._set(c[0], a); self._set(c[1], b)
        return [o for o in x.outputs if o.type == "RGBA"][0]

    def mul(self, a, b, fac=1.0):
        return self.mix(a, b, fac, "MULTIPLY")

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        self._set(n.inputs[0], a); self._set(n.inputs[1], b)
        if c is not None:
            self._set(n.inputs[2], c)
        return n.outputs[0]

    def sep(self, v):
        n = self.nt.nodes.new("ShaderNodeSeparateXYZ"); self.nt.links.new(v, n.inputs[0]); return n.outputs


class Geo:
    """재질별 면 모음 (한 건물 = 재질 수만큼의 메시)."""

    def __init__(self):
        self.d = {}

    def quad(self, mat, pts, uv=None):
        v, f, u = self.d.setdefault(mat, ([], [], []))
        i = len(v); v.extend(pts); f.append(tuple(range(i, i + len(pts)))); u.extend(uv or [(0, 0)] * len(pts))

    def box(self, mat, a, b, s=8.0, M=None, skip="", uo=(0, 0)):
        (x0, y0, z0), (x1, y1, z1) = a, b
        P = lambda x, y, z: Vector((x, y, z))
        F = {"f": ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], 0, 2), "b": ([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], 0, 2),
             "l": ([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], 1, 2), "r": ([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], 1, 2),
             "t": ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], 0, 1), "d": ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)], 0, 1)}
        for k, (pts, i, j) in F.items():
            if k in skip:
                continue
            self.quad(mat, [M @ p for p in pts] if M else pts, [(p[i] / s + uo[0], p[j] / s + uo[1]) for p in pts])

    def cyl(self, mat, a, b, r, n=8, s=4.0, cap=True):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        x = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized(); y = d.cross(x)
        R = [x * math.cos(2 * math.pi * i / n) * r + y * math.sin(2 * math.pi * i / n) * r for i in range(n)]; L = (b - a).length
        for i in range(n):
            j = (i + 1) % n
            self.quad(mat, [a + R[j], a + R[i], b + R[i], b + R[j]], [((i + 1) / n, 0), (i / n, 0), (i / n, L / s), ((i + 1) / n, L / s)])
        if cap:
            self.quad(mat, [b + p for p in reversed(R)]); self.quad(mat, [a + p for p in R])

    def cable(self, mat, a, b, sag, r=0.07, n=22):
        """늘어진 전선"""
        a, b = Vector(a), Vector(b); P = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
        for p, q in zip(P, P[1:]):
            self.cyl(mat, p, q, r, 5, cap=False)

    def flush(self, name, M, where):
        for mat, (v, f, u) in self.d.items():
            me = bpy.data.meshes.new(name + "_" + mat.name); me.from_pydata([tuple(p) for p in v], [], f)
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(u, dtype=np.float32).ravel())
            me.materials.append(mat); o = bpy.data.objects.new(me.name, me); o.matrix_world = M; coll(where).objects.link(o)


def kit(path):
    """우리 원본 FBX 하나를 읽어 {이름: 메시}."""
    if path in _kits:
        return _kits[path]
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, path)); out = {}
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type == "MESH":
            me = o.data; me.transform(o.matrix_world.to_3x3().to_4x4()); out[o.name.split(".")[0]] = me
        bpy.data.objects.remove(o)
    _kits[path] = out
    return out


def place(me, mat, x, y, z, rot=0.0, s=1.0, tilt=(0, 0), where="Props"):
    if me.materials and me.materials[0] is not mat and me.materials[0] and me.materials[0].name in _mats:
        me = me.copy()
    if not me.materials or me.materials[0] is not mat:
        me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new("K_" + me.name, me); q = s if isinstance(s, (tuple, list)) else (s, s, s)
    o.matrix_world = Matrix.Translation((x, y, z)) @ Euler((math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))).to_matrix().to_4x4() @ Matrix.Diagonal((*q, 1))
    coll(where).objects.link(o)
    return o


def group(K, pre, matf, x, y, z, rot=0.0, s=1.0, tilt=(0, 0)):
    """이름이 pre_ 로 시작하는 조각을 한 물건으로 놓음. 조각끼리의 자리는 FBX 원점(모두 같은 원점)."""
    n = 0
    for k, me in K.items():
        if k.rsplit("_", 1)[0] == pre:
            place(me, matf(k.rsplit("_", 1)[1]), x, y, z, rot, s, tilt); n += 1
    assert n, pre
