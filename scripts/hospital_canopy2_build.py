# 병원 본관 앞 응급 차양 2판 (2026-12-08, Blender, exec → build_canopy2())
# 먼저 hospital_main_build.py · hospital_main_detail.py 를 exec 해 둘 것 (_to_blender, Mesh, _chunk, _slab_piece, _bar 를 씀).
# 결정(사용자): 멀쩡함 + 낡음, 정문~응급실을 한 차양으로 덮고 동쪽 끝 지붕 위에 무너진 3·4층에서 떨어진 덩어리.
# 좌표 = 병원 설계 좌표 (lx 동쪽 +, y 위, lz 북쪽 + / 앞 바깥은 lz 음수). 월드 = (lx-666, y+0.5, -110-lz).
# 병원 본관처럼 "칸 격자"로 상자를 합쳐 경계면만 냄 → 같은 평면 겹침·맞붙은 면이 생기지 않음.
#   차양판은 본관 앞벽(lz 0..2) 안으로 0.3 박고, 정문 위 작은 차양(lx 112..148, y 13..15, lz -10..0)은 판 속에 완전히 묻힘.
# 재질 = 병원 것 그대로 (Studio 에서 HospitalMain 의 SA 복사): HC_ext←HM_ext(ext3), HC_trim←HM_trim, HC_roof←HM_roof,
#   HC_ceil←HM_ceil (천장 텍스, 16 칸마다 4 스터드 단위로 엇갈림 → 반복 안 보임), HC_metal←HM_metal, HC_sign←HM_sign,
#   HC_lamp (SmoothPlastic 꺼진 등), HC_Rubble←HM_ext, HC_Rebar←Rebar.
import bpy, bmesh, math, random, bisect
import numpy as np
from mathutils import Vector, Matrix

C_OPS = []
X0, X1 = 100.0, 226.0          # 차양 lx 범위
ZF = -36.0                      # 앞 끝 (lz)
YB, YT = 12.9, 15.2            # 판 밑·위
YF0, YF1 = 12.2, 16.4          # 테두리 보(파사드) 아래·위
PILLARS = [101.5, 132.5, 163.0, 194.0, 224.5]
PZ = -34.4                      # 기둥 중심 lz

DECK, FASC, CAP, PIL, TRIM, SIGN, METAL, LAMP = 1, 2, 3, 4, 5, 6, 7, 8
FM = {1: "HC_roof", 2: "HC_ceil", 3: "HC_ext", 4: "HC_trim", 5: "HC_sign", 6: "HC_metal", 7: "HC_lamp"}
UVS = {"HC_ext": (20.0, 16.0), "HC_trim": (10.0, 10.0), "HC_roof": (32.0, 32.0), "HC_ceil": (16.0, 16.0),
       "HC_sign": (6.0, 6.0), "HC_metal": (6.0, 6.0), "HC_lamp": (2.0, 2.0)}
RGB = {"HC_ext": (0.6, 0.6, 0.58), "HC_trim": (0.75, 0.74, 0.72), "HC_roof": (0.45, 0.45, 0.44), "HC_ceil": (0.85, 0.84, 0.8),
       "HC_sign": (0.55, 0.12, 0.1), "HC_metal": (0.35, 0.36, 0.38), "HC_lamp": (0.8, 0.8, 0.72)}


def cadd(m, x0, x1, y0, y1, z0, z1):
    C_OPS.append((m, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def cdesign():
    C_OPS.clear()
    # 판 (본관 벽 안으로 0.3)
    cadd(DECK, X0 + 0.6, X1 - 0.6, YB, YT, ZF + 0.6, 0.3)
    # 테두리 보: 앞 + 양 옆 (옆은 벽 안으로 0.3)
    cadd(FASC, X0, X1, YF0, YF1, ZF, ZF + 1.0)
    cadd(FASC, X0, X0 + 1.0, YF0, YF1, ZF, 0.3)
    cadd(FASC, X1 - 1.0, X1, YF0, YF1, ZF, 0.3)
    # 위 머리띠 + 아래 물끊기 띠 (바깥으로 0.2 튀어나옴)
    cadd(TRIM, X0 - 0.2, X1 + 0.2, YF1, YF1 + 0.4, ZF - 0.2, ZF + 1.2)
    cadd(TRIM, X0 - 0.2, X0 + 1.2, YF1, YF1 + 0.4, ZF + 1.2, 0.3)
    cadd(TRIM, X1 - 1.2, X1 + 0.2, YF1, YF1 + 0.4, ZF + 1.2, 0.3)
    cadd(TRIM, X0 - 0.15, X1 + 0.15, YF0 - 0.3, YF0, ZF - 0.15, ZF + 1.15)
    cadd(TRIM, X0 - 0.15, X0 + 1.15, YF0 - 0.3, YF0, ZF + 1.15, 0.3)
    cadd(TRIM, X1 - 1.15, X1 + 0.15, YF0 - 0.3, YF0, ZF + 1.15, 0.3)
    # 위로 솟은 보 (기둥 줄 → 벽)
    for x in PILLARS[1:-1]:
        cadd(TRIM, x - 0.8, x + 0.8, YT, YT + 0.8, ZF + 1.0, 0.3)
    # 기둥 + 받침 + 머리
    for x in PILLARS:
        cadd(PIL, x - 1.2, x + 1.2, -0.4, YF0 - 0.3, PZ - 1.2, PZ + 1.2)
        cadd(TRIM, x - 1.6, x + 1.6, -0.4, 1.0, PZ - 1.6, PZ + 1.6)
        cadd(TRIM, x - 1.55, x + 1.55, YF0 - 1.1, YF0 - 0.3, PZ - 1.55, PZ + 1.55)
    # 빗물 홈통 (양 끝 기둥 안쪽 면)
    for x in (PILLARS[0], PILLARS[-1]):
        cadd(METAL, x - 0.3, x + 0.3, 1.0, YF0 - 1.1, PZ + 1.2, PZ + 1.7)
    # 꺼진 매립등 2줄
    for z in (-13.0, -25.0):
        for x in np.arange(108.0, 222.0, 14.0):
            cadd(METAL, x - 0.8, x + 0.8, YB - 0.25, YB, z - 0.8, z + 0.8)
            cadd(LAMP, x - 0.55, x + 0.55, YB - 0.32, YB - 0.25, z - 0.55, z + 0.55)
    # 응급실 쪽 표시: 앞 보 바탕판 + 빨간 십자, 빨간 띠, 동쪽 옆 보 십자
    cadd(TRIM, 203.0, 217.0, 12.5, 16.1, ZF - 0.15, ZF)
    cadd(SIGN, 209.4, 210.6, 12.85, 15.75, ZF - 0.35, ZF - 0.15)
    cadd(SIGN, 208.05, 211.95, 13.7, 14.9, ZF - 0.35, ZF - 0.15)
    cadd(SIGN, 196.0, 203.0, 13.1, 13.7, ZF - 0.1, ZF)
    cadd(SIGN, 217.0, X1, 13.1, 13.7, ZF - 0.1, ZF)
    cadd(TRIM, X1, X1 + 0.15, 12.5, 16.1, -24.0, -12.0)
    cadd(SIGN, X1 + 0.15, X1 + 0.35, 12.85, 15.75, -18.6, -17.4)
    cadd(SIGN, X1 + 0.15, X1 + 0.35, 13.7, 14.9, -19.95, -16.05)


def _cgrid():
    xs = sorted({round(v, 4) for o in C_OPS for v in (o[1], o[2])} | {round(v, 4) for v in np.arange(96.0, 240.0, 16.0)})
    ys = sorted({round(v, 4) for o in C_OPS for v in (o[3], o[4])})
    zs = sorted({round(v, 4) for o in C_OPS for v in (o[5], o[6])} | {round(v, 4) for v in np.arange(-48.0, 1.0, 16.0)})
    xs = [v for v in xs if X0 - 1 <= v <= X1 + 1]; zs = [v for v in zs if ZF - 1 <= v <= 1]
    xs, ys, zs = np.array(xs), np.array(ys), np.array(zs)
    A = np.zeros((len(xs) - 1, len(ys) - 1, len(zs) - 1), dtype=np.uint8)
    for (m, x0, x1, y0, y1, z0, z1) in C_OPS:
        i0, i1 = np.searchsorted(xs, round(x0, 4)), np.searchsorted(xs, round(x1, 4))
        j0, j1 = np.searchsorted(ys, round(y0, 4)), np.searchsorted(ys, round(y1, 4))
        k0, k1 = np.searchsorted(zs, round(z0, 4)), np.searchsorted(zs, round(z1, 4))
        A[i0:i1, j0:j1, k0:k1] = m
    return xs, ys, zs, A


def _cface_mat(cell, sign_axis):
    up, down = sign_axis == 2, sign_axis == 3
    out = np.zeros(cell.shape, dtype=np.int32)
    out[cell == DECK] = 1 if up else (2 if down else 4)
    out[cell == FASC] = 3
    out[cell == PIL] = 3
    out[cell == TRIM] = 4
    out[cell == SIGN] = 5
    out[cell == METAL] = 6
    out[cell == LAMP] = 7
    return out


def _cquads(xs, ys, zs, A):
    quads = []
    cxs = (xs[:-1] + xs[1:]) / 2; czs = (zs[:-1] + zs[1:]) / 2
    P = np.zeros((A.shape[0] + 2, A.shape[1] + 2, A.shape[2] + 2), dtype=np.uint8); P[1:-1, 1:-1, 1:-1] = A
    for axis in range(3):
        cuts = (xs, ys, zs)[axis]
        for p in range(A.shape[axis] + 1):
            if axis == 0:
                L, R = P[p, 1:-1, 1:-1], P[p + 1, 1:-1, 1:-1]
            elif axis == 1:
                L, R = P[1:-1, p, 1:-1], P[1:-1, p + 1, 1:-1]
            else:
                L, R = P[1:-1, 1:-1, p], P[1:-1, 1:-1, p + 1]
            c = cuts[p]
            for sgn, mask, cell in ((+1, (L != 0) & (R == 0), L), (-1, (L == 0) & (R != 0), R)):
                if not mask.any():
                    continue
                if axis == 1 and sgn == -1 and c <= 0.0:
                    continue                                  # 땅에 묻힌 밑면
                if axis == 2 and sgn == +1 and c >= 0.29:
                    continue                                  # 본관 벽 속 끝면
                cellm = np.where(mask, cell, 0)
                fm = _cface_mat(cellm, axis * 2 + (0 if sgn > 0 else 1))
                fm[cellm == 0] = 0
                # 천장판(밑면 ceil)은 16 칸마다 따로 → 칸별 UV 엇갈림
                if axis == 1:
                    tile = (np.floor(cxs / 16.0).astype(int) + 20)[:, None] * 64 + (np.floor(czs / 16.0).astype(int) + 20)[None, :]
                    K = np.where(fm > 0, fm * 10000 + np.where(fm == 2, tile, 0), 0)
                else:
                    K = fm * 10000
                for (u0, u1, v0, v1, key) in _runs(K):
                    fmat, tl = key // 10000, key % 10000
                    if axis == 0:
                        a0, a1 = ys[u0], ys[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(c, a0, b0), (c, a1, b0), (c, a1, b1), (c, a0, b1)]
                    elif axis == 1:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = zs[v0], zs[v1]
                        pts = [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
                    else:
                        a0, a1 = xs[u0], xs[u1]; b0, b1 = ys[v0], ys[v1]
                        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
                    nrm = [0, 0, 0]; nrm[axis] = sgn
                    quads.append((pts, tuple(nrm), fmat, tl))
    return quads


def _ctj(quads):
    out = _fix_tjunctions([(p, n, f, t) for (p, n, f, t) in quads])
    return out


def _tile_shift(tl):
    r = random.Random(tl * 2654435761 % 4294967296)
    return r.choice((0.0, 0.25, 0.5, 0.75)), r.choice((0.0, 0.25, 0.5, 0.75)), r.choice((1, -1))


def build_canopy2(seed=31):
    cdesign()
    xs, ys, zs, A = _cgrid()
    polys = _ctj(_cquads(xs, ys, zs, A))
    col = bpy.data.collections.get("HospitalCanopy2")
    if col is None:
        col = bpy.data.collections.new("HospitalCanopy2"); bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    groups = {}
    for poly, nrm, fm, tl in polys:
        groups.setdefault(fm, []).append((poly, nrm, tl))
    report = []
    for fm, lst in sorted(groups.items()):
        mname = FM[fm]; su, sv = UVS[mname]
        name = "HospitalCanopy2_" + mname[3:]
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); vmap = {}
        def V(p):
            v = vmap.get(p)
            if v is None:
                v = bm.verts.new(_to_blender(p)); vmap[p] = v
            return v
        for poly, nrm, tl in lst:
            bv = [_to_blender(p) for p in poly]
            nw = Vector((0, 0, 0))
            for i in range(len(bv)):
                a, b = bv[i], bv[(i + 1) % len(bv)]
                nw += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            want = _to_blender(nrm) - _to_blender((0, 0, 0))
            seq = poly if nw.dot(want) > 0 else poly[::-1]
            try:
                f = bm.faces.new([V(p) for p in seq])
            except ValueError:
                continue
            ax = max(range(3), key=lambda i: abs(want[i]))
            ou, ov, fl = _tile_shift(tl) if mname == "HC_ceil" else (0.0, 0.0, 1)
            for lp in f.loops:
                c = lp.vert.co
                u, v = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
                lp[uv].uv = (fl * u / su + ou, v / sv + ov)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        m = bpy.data.materials.get("M_" + mname) or bpy.data.materials.new("M_" + mname)
        c = RGB[mname]; m.diffuse_color = (c[0], c[1], c[2], 1); ob.data.materials.append(m)
        report.append("%s %d" % (name, len(me.polygons)))
    report.append(build_canopy2_detail(col, seed))
    return "grid %s | %s" % (A.shape, ", ".join(report))


# ---------------- 격자 밖: 떨어진 덩어리·철근 (동쪽 끝 지붕 위), 떨어진/매달린 천장판 ----------------
def build_canopy2_detail(col, seed=31):
    rng = random.Random(seed)
    RB = Mesh("HospitalCanopy2_Rubble", "HM_ext", 9.0)
    RE = Mesh("HospitalCanopy2_Rebar", "HM_rebar", 4.0)
    PN = Mesh("HospitalCanopy2_Panel", "HC_ceil", 4.0)
    # 위로 솟은 보(x 194±0.8)와 테두리 보 사이 판 윗면(y 15.2)에 얹힘. 덩어리는 판에 조금 박힘(비스듬, 깜빡임 없음).
    placed = []
    n = 0
    for _ in range(400):
        if n >= 16:
            break
        x = rng.uniform(196.5, 223.5); z = rng.uniform(-33.0, -1.5)
        s = rng.uniform(1.0, 3.4) if n > 3 else rng.uniform(3.0, 4.4)
        if any(math.hypot(x - a, z - b) < (s + t) * 0.55 for a, b, t in placed):
            continue
        if abs(x - 194.0) < s * 0.6 + 1.0:
            continue
        placed.append((x, z, s))
        _chunk(RB, (x, YT + s * 0.2, z), (s, s * rng.uniform(0.4, 0.75), s * rng.uniform(0.6, 1.0)),
               (rng.uniform(-0.35, 0.35), rng.uniform(0, 6.3), rng.uniform(-0.35, 0.35)), rng)
        n += 1
    # 떨어진 바닥판 조각: 본관 벽에 기대 비스듬히 (벽 위쪽 끝 lz -0.2 → 앞쪽 판 위)
    #   2층 창(lx 184..196, 204..216) 사이 벽(필라스터 lx 198.5..201.5) 에 기댐: 위 끝 y 21, lz -0.3 → 아래 끝 판 위 lz -9.5
    _chunk(RB, (200.0, 18.3, -4.9), (6.6, 0.7, 10.6), (math.radians(-30.7), 0.0, 0.0), rng)
    # 철근: 판 조각 아래 끝과 큰 덩어리에서 삐져나옴
    for i in range(6):
        x = 197.6 + i * 1.0 + rng.uniform(-0.2, 0.2)
        p = Vector((x, YT + 0.9 + rng.uniform(-0.1, 0.2), -9.4))
        L = rng.uniform(1.2, 2.6)
        pts = [tuple(p + Vector((0, 0.1, 0.8))), tuple(p), tuple(p + Vector((rng.uniform(-0.3, 0.3), 0.2, -L * 0.5))),
               tuple(p + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.3), -L)))]
        _bar(RE, pts)
    for (x, z, s) in placed[:4]:
        for _ in range(2):
            a = rng.uniform(0, 6.3)
            p = Vector((x, YT + s * 0.35, z))
            d = Vector((math.cos(a), rng.uniform(0.2, 0.6), math.sin(a))).normalized()
            L = rng.uniform(1.0, 2.2)
            _bar(RE, [tuple(p), tuple(p + d * L * 0.5), tuple(p + d * L + Vector((0, -0.3, 0)))])

    # 천장판: 2×4×0.1. 매달린 것 2 (한쪽 모서리가 판 밑에 걸림), 떨어진 것 4 (땅 위, 길 가장자리)
    def panel(c, rot):
        _chunk_panel(PN, c, (4.0, 0.1, 2.0), rot)
    panel((207.0, YB - 1.75, -19.0), (0.0, 0.3, math.radians(62)))
    panel((152.0, YB - 1.4, -28.0), (math.radians(50), 1.4, 0.0))
    for (x, z) in ((205.5, -4.5), (146.0, -21.0), (186.0, -8.0), (118.0, -30.0)):
        panel((x, 0.12, z), (rng.uniform(-0.05, 0.05), rng.uniform(0, 6.3), rng.uniform(-0.05, 0.05)))
    a = RB.finish(col, (0.55, 0.55, 0.53)); b = RE.finish(col, (0.35, 0.2, 0.12)); c = PN.finish(col, (0.85, 0.84, 0.8))
    t = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    return "rubble %d chunks %d tris, rebar %d, panel %d" % (n, t(a), t(b), t(c))


def _chunk_panel(M, c, size, rot):
    """곧은 상자 (천장판). rot = (X, Y, Z) 라디안 (설계 좌표)."""
    sx, sy, sz = size
    R = Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z')
    cs = [Vector(c) + R @ Vector((dx * sx / 2, dy * sy / 2, dz * sz / 2)) for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
    cen = Vector(c)
    for q in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
        f = M.face([tuple(cs[i]) for i in q])
        if (f.calc_center_median() - _to_blender(tuple(cen))).dot(f.normal) < 0:
            f.normal_flip()


# 찌그러진 구급차 놓인 자리 (Studio WorldPivot 12 성분, 2026-12-08 바퀴 맞춤 후)
CRASHED_PIVOT = (-514.9484252929688, 0.5290851593017578, -71.91197967529297, -0.9064014554023743, 0.0025445111095905304,
                 -0.42240971326828003, 0.017443792894482613, 0.9993543028831482, -0.031410761177539825, 0.42205706238746643,
                 -0.03583918884396553, -0.9058606028556824)


def place_crashed(c=CRASHED_PIVOT):
    """ambulance2_build 로 만든 Ambulance2_Crashed 를 병원 Blender 좌표의 놓인 자리로 옮김."""
    O = Vector((-536.0, 0.5, -175.0))
    Mp = Matrix(((c[3], c[4], c[5], c[0]), (c[6], c[7], c[8], c[1]), (c[9], c[10], c[11], c[2]), (0, 0, 0, 1)))
    A = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    M = A @ Matrix.Translation(-O) @ Mp @ A
    for o in bpy.data.collections["Ambulance2_Crashed"].objects:
        o.matrix_world = M
    bpy.context.view_layer.update()


def _bvh(objs):
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in objs:
        if o.type != 'MESH':
            continue
        b = len(V); mw = o.matrix_world
        V += [mw @ v.co for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def cull_faces(ob, avoid_objs, near=0.12, islands=False):
    """ob 의 면 중 avoid 메시와 겹치거나 중심이 near 안인 면을 지움 (islands=True 면 붙은 덩어리째 — 이끼 원판)."""
    from mathutils.bvhtree import BVHTree
    at = _bvh(avoid_objs)
    mw = ob.matrix_world
    ot = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [list(p.vertices) for p in ob.data.polygons])
    bad = {j for i, j in at.overlap(ot)}
    for p in ob.data.polygons:
        h = at.find_nearest(mw @ p.center)
        if h[0] is not None and h[3] < near:
            bad.add(p.index); continue
        r = at.ray_cast(mw @ p.center, Vector((0, 0, 1)))       # 위로 쏴서 닿은 면이 위를 보면 = 덩어리 속
        if r[0] is not None and r[1].z > 0:
            bad.add(p.index)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    kill = {bm.faces[i] for i in bad}
    if islands:
        seen = set()
        for f0 in list(kill):
            stack = [f0]
            while stack:
                f = stack.pop()
                for v in f.verts:
                    for h in v.link_faces:
                        if h not in seen:
                            seen.add(h); stack.append(h)
        kill |= seen
    n = len(kill)
    bmesh.ops.delete(bm, geom=list(kill), context='FACES')
    bm.to_mesh(ob.data); bm.free()
    return n


def grow_canopy2(seed=57, with_crashed=True, avoid=("HospitalMain",)):
    """덩굴·이끼 (map_overgrowth.Grower 만, 먼저 exec 해 둘 것). 이끼는 병원 옥상과 같은 2×2 이끼 아틀라스 UV (원판 테두리 안 보이게).
    with_crashed: 찌그러진 구급차(place_crashed 로 놓은 것)를 표면에 넣어 덩굴이 차를 뚫지 않게 키움.
    avoid: 키운 뒤 이 컬렉션 메시(병원 본관)와 겹치는 잎·줄기·이끼를 지움 (+ 구급차 둘 다)."""
    col = bpy.data.collections["HospitalCanopy2"]
    amb = list(bpy.data.collections["Ambulance2_Crashed"].objects) if with_crashed else []
    for o in amb:
        col.objects.link(o)
    g = Grower("HospitalCanopy2", col, seed)
    a = g.ivy_walls(4, (5, 11))                                   # 기둥 타고 오름
    b = g.ivy_hang(14, (13.0, 16.0), (2, 6))                      # 앞·옆 보에서 늘어짐
    c = g.moss_tops(18, (1.0, 2.8), zmin=15.0)                    # 판 윗면·머리띠
    rep = g.finish()
    for o in amb:
        col.objects.unlink(o)
    ob = bpy.data.objects.get("HospitalCanopy2_Moss")
    if ob is not None:
        rng = random.Random(seed + 1)
        bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active
        bm.faces.ensure_lookup_table(); seen = set()
        for f0 in bm.faces:
            if f0.index in seen:
                continue
            stack = [f0]; isl = []; seen.add(f0.index)
            while stack:
                f = stack.pop(); isl.append(f)
                for v in f.verts:
                    for h in v.link_faces:
                        if h.index not in seen:
                            seen.add(h.index); stack.append(h)
            cx, cy = rng.choice((0.25, 0.75)), rng.choice((0.25, 0.75))
            th = rng.uniform(0, 2 * math.pi); cs, sn = math.cos(th), math.sin(th); fl = rng.choice((1, -1))
            for f in isl:
                for lp in f.loops:
                    u, v = lp[uv].uv
                    du, dv = (u - 0.5) * 0.5 * fl, (v - 0.5) * 0.5
                    lp[uv].uv = (cx + cs * du - sn * dv, cy + sn * du + cs * dv)
        bm.to_mesh(ob.data); bm.free()
    av = [o for cn in avoid for o in bpy.data.collections[cn].all_objects
          if o.type == 'MESH' and not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    av += amb
    cut = []
    for suf, isl in (("_IvyLeaves", False), ("_IvyStems", False), ("_Moss", True)):
        o = bpy.data.objects.get("HospitalCanopy2" + suf)
        if o is not None:
            cut.append("%s -%d" % (suf, cull_faces(o, av, 0.12 if suf != "_IvyStems" else 0.05, isl)))
    return "walls %d hang %d moss %d | %s | cull %s" % (a, b, c, rep, ", ".join(cut))


def cut_hospital_ivy():
    """본관 앞벽 덩굴 A·B 중 차양 판·보·기둥 속을 지나는 잎·줄기를 지움 → exports/HospitalMain_IvyAB_cut.fbx.
    (exports/HospitalMain.fbx 에서 A·B 덩굴만 불러옴. 덩굴이 판 밑에서 끝나고 판 위에서 다시 이어져 판 뒤로 지나가는 것처럼 보임)"""
    tmp = bpy.data.collections.get("HM_IvyAB") or bpy.data.collections.new("HM_IvyAB")
    if tmp.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(tmp)
    for o in list(tmp.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=r"D:\god\exports\HospitalMain.fbx")
    for o in [o for o in bpy.data.objects if o not in before]:
        base = o.name.split(".")[0]
        for c in list(o.users_collection):
            c.objects.unlink(o)
        if base in ("HospitalMain_A_IvyLeaves", "HospitalMain_A_IvyStems", "HospitalMain_B_IvyLeaves", "HospitalMain_B_IvyStems") and o.type == 'MESH':
            o.name = base; tmp.objects.link(o)
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    solid = [o for o in bpy.data.collections["HospitalCanopy2"].objects
             if not o.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss"))]
    rep = []
    for o in tmp.objects:
        rep.append("%s -%d" % (o.name, cull_faces(o, solid, 0.1)))
    return ", ".join(rep)


def canopy_colliders():
    """Roblox 로컬(병원 모델 기준) 상자: (중심, 크기). 기둥 5 + 차양 덩어리 1."""
    out = []
    for x in PILLARS:
        out.append(((x - 130.0, (YF0 - 0.3 - 0.4) / 2, 65.0 - PZ), (2.4, YF0 - 0.3 + 0.4, 2.4)))
    out.append((((X0 + X1) / 2 - 130.0, (YF0 - 0.3 + YF1 + 0.4) / 2, 65.0 - (ZF + 0.3) / 2), (X1 - X0, YF1 + 0.4 - YF0 + 0.3, 0.3 - ZF)))
    return out
