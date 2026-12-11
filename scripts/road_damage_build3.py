# Town2 ⑦-2b 도로 균열 키트 3묶음: 긴 금 4 + 넓은 거북등 2 (Kit2 와 따로 아틀라스 — Kit2 UV 그대로 두기 위함).
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/road_damage_build3.py -- <단계...>
#   단계: build | bake | prev | export | all
# 2026-12-12 사용자 "균열이 더 많았으면, 크게" → Studio 배율로 키우면 텍스처가 흐려지므로 Blender 에서 긴 금을 새로 만듦.
# Kit2 (road_damage_build2.py) 의 walk·strip·disc·셰이더(cra_j·core·spm·sealm·gline)를 그대로 씀.
# AI 티 금지: 매끈한 곡선·고른 폭·밝은 테두리·반듯한 다각형 금지 → 짧게 곧다 꺾이는 선, 폭 크게 변함, 끝으로 갈수록 가늚.
import bpy, math, random, os, sys

sys.path.insert(0, r"D:\god\scripts")
import road_damage_build2 as R2   # __main__ 아니라 실행 안 됨
from road_damage_build import sstep, pnoise

OUT = R2.OUT
BLEND = OUT + "road_damage_kit3.blend"
R2.TEXN = "RoadDmg3_"             # do_bake 가 이 이름으로 저장

KIT = [
    ("RD_CrackL_A", "crackL", dict(form="longA", seed=501)),    # 22 스터드, 갈래 여러 개
    ("RD_CrackL_B", "crackL", dict(form="longB", seed=509)),    # 엇갈려 이어진 두 줄
    ("RD_CrackL_C", "crackL", dict(form="longC", seed=521)),    # 25 스터드, 많이 꺾이고 잡초 조금
    ("RD_CrackL_D", "crackL", dict(form="sealL", seed=523)),    # 길게 타르로 메운 금 + 다시 갈라진 금
    ("RD_Gator_A", "crackL", dict(form="gatorW", seed=541)),    # 넓은 거북등 판
    ("RD_Gator_B", "crackL", dict(form="gatorP", seed=547)),    # 바퀴 자국 따라 길쭉한 거북등
]


class MB3(R2.MB2):
    def strip(self, pts, hw, wbase, seed, weeds=0.0, fade_in=False, zoff=0.0, seal=0.0, wfn=None):
        """Kit2 strip + 길이 방향 폭 곡선 wfn(s) (끝으로 갈수록 가늚)."""
        if wfn is None:
            return R2.MB2.strip(self, pts, hw, wbase, seed, weeds, fade_in, zoff, seal)
        n = len(pts)
        cum = [0.0]
        for i in range(1, n):
            cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        L = cum[-1]
        isl = self.next_island
        self.next_island += 1
        self.islands[isl] = (L, 2 * hw)
        TS = (-1.0, -0.5, 0.0, 0.5, 1.0)
        secs = []
        for i in range(n):
            a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            s = cum[i] / L
            taper = sstep(0.0, 0.07 if not fade_in else 0.18, s) * (1 - sstep(0.9, 1.0, s))
            w = wbase * (0.25 + 1.2 * max(0.0, 0.5 + 0.6 * pnoise(cum[i], 0.3, seed, 1.3)) ** 1.5) * taper * wfn(s)
            # 군데군데 거의 끊길 만큼 가늘어짐 (고른 폭 금지)
            w *= 0.35 + 0.65 * sstep(-0.35, 0.1, pnoise(cum[i], 2.9, seed + 11, 0.45))
            w = max(0.0, w)
            am = sstep(0.0, 0.12, s) * (1 - sstep(0.9, 1.0, s)) if fade_in else sstep(0.0, 0.04, s) * (1 - sstep(0.94, 1.0, s))
            wd = weeds * max(0.0, pnoise(cum[i], 1.7, seed + 3, 0.35) * 1.6)   # 잡초는 몇 군데만
            sec = []
            for t in TS:
                wob = 1 + 0.25 * pnoise(cum[i], t, seed + 1, 2.0)
                x, y = pts[i][0] + nx * t * hw * wob, pts[i][1] + ny * t * hw * wob
                sec.append(self.v(x, y, R2.Z0 + zoff, M=(0, 0, 0.0, 0), Q=(abs(t), w, 0, 0), W=(min(1.0, wd), seal * am, 0, 0)))
            secs.append(sec)
        for i in range(n - 1):
            for k in range(len(TS) - 1):
                a, b, c, d = secs[i][k], secs[i][k + 1], secs[i + 1][k + 1], secs[i + 1][k]
                self.f([a, b, c, d], [(cum[i], (TS[k] + 1) * hw), (cum[i], (TS[k + 1] + 1) * hw),
                                      (cum[i + 1], (TS[k + 1] + 1) * hw), (cum[i + 1], (TS[k] + 1) * hw)], isl)
        return cum


def W_MID(s):    # 가운데 굵고 양 끝으로 가늚 (고르지 않게: 굵은 곳이 가운데에서 비켜남)
    return 0.3 + 0.7 * math.sin(math.pi * min(1.0, max(0.0, s * 0.9 + 0.04))) ** 0.7


def W_TIP(s):    # 갈래: 붙은 쪽 굵고 끝으로 가늚
    return 1.0 - 0.8 * s ** 0.8


def walk3(rng, x, y, h, L, wander, step=0.11, pull=0.14):
    """Kit2 walk + 큰 방향이 처음 방향으로 조금씩 돌아옴 (긴 금이 길게 휘어 나가지 않게, 꺾임은 그대로)."""
    pts = [(x, y)]
    d = 0.0
    hb = hs = h
    run = 0
    while d < L:
        if run <= 0:
            hb += rng.gauss(0, 0.08) * wander - pull * (hb - h)
            hs = hb + rng.gauss(0, 0.38) * (0.6 + 0.6 * wander)
            run = rng.randint(1, 4)
        run -= 1
        st = step * rng.uniform(0.7, 1.3)
        x += math.cos(hs) * st; y += math.sin(hs) * st
        pts.append((x, y)); d += st
    return pts


ST = 0.13   # 걸음 (긴 금이라 Kit2 0.11 보다 조금 김)


def build_long(name, form, seed):
    rng = random.Random(seed)
    K = MB3()

    def at(pts, s):
        i = min(len(pts) - 2, max(1, int(s * (len(pts) - 1))))
        hx, hy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        return pts[i], math.atan2(hy, hx)

    def branch(pts, s, side, L, hw=0.15, wb=0.28, depth=1, weeds=0.0, zoff=0.0015):
        (x, y), h0 = at(pts, s)
        h = h0 + side * rng.uniform(0.4, 1.05)
        bp = walk3(rng, x, y, h, L, 0.9, step=0.11)
        K.strip(bp, hw, wb, seed + int(s * 977) + int(L * 13), weeds=weeds, fade_in=True, zoff=zoff, wfn=W_TIP)
        if depth > 0 and L > 2.2:      # 잔금 (갈래의 갈래)
            for k in range(rng.randint(1, 2)):
                branch(bp, rng.uniform(0.25, 0.7), rng.choice((-1, 1)), L * rng.uniform(0.25, 0.45),
                       hw * 0.8, wb * 0.6, depth - 1, zoff=zoff + 0.0007)
        return bp

    def spurs(pts, n):                  # 짧은 털금
        for k in range(n):
            branch(pts, rng.uniform(0.08, 0.92), rng.choice((-1, 1)), rng.uniform(0.5, 1.3), 0.11, 0.16, 0)

    def branches(pts, n, lmin, lmax):
        ss = sorted(rng.uniform(0.1, 0.9) for _ in range(n))
        for s in ss:
            branch(pts, s, rng.choice((-1, 1)), rng.uniform(lmin, lmax))

    if form == "longA":
        p = walk3(rng, -11.0, 0.0, 0.0, 22.0, 0.5, step=ST)
        K.strip(p, 0.22, 0.44, seed, wfn=W_MID)
        branches(p, 5, 1.4, 4.5)
        spurs(p, 4)
    elif form == "longB":
        p = walk3(rng, -9.0, -0.4, 0.03, 15.0, 0.45, step=ST)
        K.strip(p, 0.22, 0.42, seed, wfn=W_MID)
        (x, y), h = at(p, 0.62)
        q = walk3(rng, x + 0.3, y + 0.85, -0.02, 11.0, 0.5, step=ST)      # 옆으로 비켜 이어지는 두 번째 줄
        K.strip(q, 0.2, 0.38, seed + 7, fade_in=True, zoff=0.001, wfn=W_MID)
        (x2, y2), _ = at(p, 0.8)
        c = walk3(rng, x2, y2, 1.15, 1.2, 1.2, step=0.09)                 # 두 줄 잇는 짧은 사선 금
        K.strip(c, 0.13, 0.22, seed + 13, fade_in=True, zoff=0.002, wfn=W_TIP)
        branches(p, 3, 1.2, 3.2)
        branches(q, 2, 1.0, 2.6)
        spurs(p, 3); spurs(q, 2)
    elif form == "longC":
        p = walk3(rng, -12.0, 0.0, 0.08, 25.0, 0.5, step=ST)
        K.strip(p, 0.24, 0.46, seed, weeds=0.7, wfn=W_MID)
        branches(p, 4, 1.6, 4.0)
        branch(p, rng.uniform(0.4, 0.6), 1, 3.0, 0.16, 0.3, weeds=0.5)
        spurs(p, 5)
    elif form == "sealL":
        p = walk3(rng, -10.0, 0.0, 0.0, 18.0, 0.55, step=ST)
        K.strip(p, 0.42, 0.3, seed, seal=1.0, wfn=W_MID)              # 타르 띠
        (x, y), h = at(p, 0.93)                                      # 타르 끝에서 다시 갈라져 이어짐
        q = walk3(rng, x, y, h + rng.uniform(-0.3, 0.3), 5.5, 0.7, step=0.11)
        K.strip(q, 0.2, 0.36, seed + 3, fade_in=True, zoff=0.0015, wfn=W_TIP)
        (x, y), h = at(p, 0.05)                                      # 앞쪽도 조금
        q2 = walk3(rng, x, y, h + math.pi + rng.uniform(-0.3, 0.3), 2.5, 0.7, step=0.11)
        K.strip(q2, 0.18, 0.3, seed + 5, fade_in=True, zoff=0.0015, wfn=W_TIP)
        for s in (rng.uniform(0.2, 0.35), rng.uniform(0.55, 0.75)):  # 타르 옆으로 새 금
            (x, y), h = at(p, s)
            side = rng.choice((-1, 1))
            nx, ny = -math.sin(h) * side, math.cos(h) * side
            b = walk3(rng, x + nx * 0.28, y + ny * 0.28, h + side * rng.uniform(0.5, 1.0), rng.uniform(1.8, 3.4), 0.9)
            K.strip(b, 0.15, 0.27, seed + int(s * 500), fade_in=True, zoff=0.002, wfn=W_TIP)
        spurs(q, 2)
    elif form in ("gatorW", "gatorP"):
        rx, ry = (3.4, 2.6) if form == "gatorW" else (4.3, 1.7)

        def prof(s, x, y):
            zone = (1 - sstep(0.45, 1.1, s))
            fl = 1.0 if (s < 0.3 and pnoise(x, y, seed + 5, 0.9) > 0.32) else 0.0   # 조각 빠진 자리 몇 군데
            return dict(z=R2.Z0 + (0.0 if fl else 0.004 * (1 - s)), M=(fl, 0, 0.0, 0), Q=(1, 0, zone, 0))
        R2.disc(K, rx, ry, seed, prof, seg=44, jag=0.3, S=(0.15, 0.3, 0.45, 0.6, 0.72, 0.84, 0.94, 1.03, 1.12, 1.2))
        # 판 둘레에서 바깥으로 번지는 금
        nout = 4 if form == "gatorW" else 3
        for k in range(nout):
            th = 2 * math.pi * (k + rng.uniform(0.1, 0.9)) / nout
            x, y = math.cos(th) * rx * 0.8, math.sin(th) * ry * 0.8
            b = walk3(rng, x, y, th + rng.uniform(-0.5, 0.5), rng.uniform(1.6, 3.6), 0.9)
            K.strip(b, 0.18, 0.32, seed + 30 + k, fade_in=True, zoff=0.002, wfn=W_TIP)
        if form == "gatorP":   # 길 방향으로 양 끝에서 이어지는 긴 금
            a = walk3(rng, rx * 0.6, rng.uniform(-0.4, 0.4), rng.uniform(-0.15, 0.15), rng.uniform(4.0, 6.0), 0.5, step=ST)
            K.strip(a, 0.2, 0.38, seed + 61, fade_in=True, zoff=0.002, wfn=W_TIP)
            b = walk3(rng, -rx * 0.6, rng.uniform(-0.4, 0.4), math.pi + rng.uniform(-0.15, 0.15), rng.uniform(3.0, 5.0), 0.5, step=ST)
            K.strip(b, 0.2, 0.34, seed + 67, fade_in=True, zoff=0.002, wfn=W_TIP)
        else:                  # 판을 가로질러 지나가는 금 하나
            a = walk3(rng, -rx - 3.0, rng.uniform(-0.8, 0.8), rng.uniform(-0.2, 0.2), 2 * rx + 6.0, 0.6, step=ST)
            K.strip(a, 0.2, 0.36, seed + 71, zoff=0.002, wfn=W_MID)
    return K.finish(name)


R2.KIT = KIT
R2.BUILDERS["crackL"] = build_long


def do_prev():
    sc = bpy.context.scene
    mat = bpy.data.materials.get("RD3_Prev") or bpy.data.materials.new("RD3_Prev")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")

    def img(fn, cs):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(OUT + R2.TEXN + fn + ".png", check_existing=True)
        t.image.colorspace_settings.name = cs
        return t
    c = img("Color", "sRGB"); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"])
    r = img("Roughness", "Non-Color"); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    m = img("Metalness", "Non-Color"); nt.links.new(m.outputs["Color"], b.inputs["Metallic"])
    nm = img("Normal", "Non-Color"); nn = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nm.outputs["Color"], nn.inputs["Color"]); nt.links.new(nn.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], o.inputs["Surface"])
    obs = [x for x in sc.objects if x.name.startswith("RD_")]
    # 긴 금은 위아래로 쌓고, 거북등은 오른쪽
    y = 0.0
    gx = 16.0
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(mat)
        ys = [v.co.y for v in ob.data.vertices]; xs = [v.co.x for v in ob.data.vertices]
        if "Gator" in ob.name:
            ob.location = (gx - min(xs), 0, 0); gx += max(xs) - min(xs) + 1.0
        else:
            ob.location = (0, y - max(ys), 0); y -= max(ys) - min(ys) + 0.8
    bpy.ops.mesh.primitive_plane_add(size=1, location=(10, -10, -0.001))
    pl = bpy.context.active_object; pl.scale = (70, 50, 1)
    pm = bpy.data.materials.new("Road"); pm.use_nodes = True
    pb = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = (0.045, 0.045, 0.048, 1); pb.inputs["Roughness"].default_value = 0.9
    pl.data.materials.append(pm)
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.0
    so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.2, 0.6)
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
    sc.world = w
    cam = bpy.data.cameras.new("Cam"); cam.lens = 30
    co = bpy.data.objects.new("Cam", cam); sc.collection.objects.link(co); sc.camera = co
    sc.cycles.samples = 32
    try:
        sc.render.engine = 'CYCLES'
    except TypeError:
        pass
    ymid = y / 2
    shots = [("topL", (0, ymid, 30), (0, 0, 0), max(27, -y + 2), (1600, 1600)),
             ("topG", ((16 + gx) / 2, 0, 30), (0, 0, 0), gx - 14, (2000, 900)),
             ("zoom", (-2, 0, 30), (0, 0, 0), 7, (1600, 1000)),
             ("eye", (4, ymid - 18, 4.0), (math.radians(78), 0, math.radians(-8)), 0, (2000, 900))]
    for tag, loc, rot, osc, res in shots:
        sc.render.resolution_x, sc.render.resolution_y = res
        cam.type = 'ORTHO' if osc else 'PERSP'
        if osc:
            cam.ortho_scale = osc
        co.location = loc; co.rotation_euler = rot
        sc.render.filepath = OUT + "prev3_%s.png" % tag
        bpy.ops.render.render(write_still=True)
        print("PREV", tag)
    bpy.data.objects.remove(pl, do_unlink=True)
    for ob in obs:
        ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials["RD2_Bake"])


def do_export():
    obs = [o for o in bpy.context.scene.objects if o.name.startswith("RD_")]
    for o in obs:
        o.location = (0, 0, 0)
    plain = bpy.data.materials.get("RD_Plain") or bpy.data.materials.new("RD_Plain")
    keep = {}
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        keep[o.name] = list(o.data.materials)
        o.data.materials.clear(); o.data.materials.append(plain)
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = OUT + "RoadDamage_Kit3.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="AUTO", embed_textures=False)
    for o in obs:
        o.data.materials.clear()
        for m in keep[o.name]:
            o.data.materials.append(m)
    print("EXP", path, len(obs))


def do_foot():
    """금이 지나가는 칸 (1.5 스터드 격자, 지역 좌표) → kit3_foot.lua. 배치 때 칸마다 겹침·길 검사 (Blender +y = Roblox 지역 +Z)."""
    G = 1.5
    lines = ["return {"]
    for ob in [o for o in bpy.context.scene.objects if o.name.startswith("RD_")]:
        me = ob.data
        alpha_cells = set()
        for v in me.vertices:
            alpha_cells.add((math.floor(v.co.x / G), math.floor(v.co.y / G)))
        cells = sorted(alpha_cells)
        lines.append(chr(9) + "%s = { %s }," % (ob.name, ", ".join("{%g,%g}" % ((cx + 0.5) * G, (cy + 0.5) * G) for cx, cy in cells)))
        print("FOOT", ob.name, len(cells))
    lines.append("}")
    open(OUT + "kit3_foot.lua", "w", encoding="utf-8").write(chr(10).join(lines) + chr(10))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if "all" in args:
        args = ["build", "bake", "prev", "export", "foot"]
    os.makedirs(OUT, exist_ok=True)
    if "build" not in args and os.path.exists(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    import traceback
    try:
        if "build" in args:
            R2.do_build()
        if "bake" in args:
            R2.do_bake()
        if "prev" in args:
            do_prev()
        if "export" in args:
            do_export()
        if "foot" in args:
            do_foot()
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    except Exception:
        traceback.print_exc()
