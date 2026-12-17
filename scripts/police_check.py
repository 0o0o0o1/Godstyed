# 경찰서 ④ 검사 (Blender, 메시 = police_build.build(), 충돌 = police_layout.blocks()).
#   (-- noflo: 뜬 조각 검사 빼기)
#   timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/police_check.py   (약 2~5분)
# 1) BOX  : 메시 전체 상자 vs 충돌 전체 상자
# 2) FLR  : 격자(1.5)마다 위에서 아래로 쏴 '위를 보는 면' 높이를 메시·충돌 따로 모아 비교 (소품 빼고).
#           MISS_COL = 메시 바닥인데 충돌 윗면 없음 (빠지는 곳), MISS_MESH = 충돌 윗면인데 메시 없음 (보이지 않는 턱)
# 3) FLO  : 메시 섬(이어진 면 덩어리)이 땅에 닿는 섬까지 0.09 안으로 이어지는지 (뜬 조각)
import sys, math
sys.argv_full = list(sys.argv); sys.argv = sys.argv[:1]
exec(open(r"D:\god\scripts\police_build.py", encoding="utf-8").read(), globals())
build()
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OX, OY, OZ = ORG
def b2w(v):  # Blender → Roblox 월드
    return (-v[0] + OX, v[2] + OY, v[1] + OZ)
def w2b(x, y, z):
    return Vector((-(x - OX), z - OZ, y - OY))

obs = [o for o in bpy.data.collections["Police"].objects if o.type == "MESH"]
print("OBJ", len(obs), sorted({o.name.split("_")[0] for o in obs}))

# ---------- 메시 BVH (소품 뺀 것 / 전체)
def bvh_of(objs):
    V, P = [], []
    for o in objs:
        mw = o.matrix_world; b = len(V)
        V += [mw @ v.co for v in o.data.vertices]
        P += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, P), V
arch = [o for o in obs if not o.name.startswith("PoliceProps_")]
TM, VM = bvh_of(arch)
lo = [min(v[k] for v in VM) for k in range(3)]; hi = [max(v[k] for v in VM) for k in range(3)]
wl, wh = b2w(lo), b2w(hi)

# ---------- 충돌 BVH
blks = [b for b in Y.blocks() if b[1] != "prop"]
CV, CP = [], []
for (n, k, x, y, z, sx, sy, sz, rx, ry, rz) in blks:
    R = Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X") @ Matrix.Rotation(math.radians(rz), 3, "Z")
    b = len(CV)
    def cw(cx, cy, cz):
        d = R @ Vector((cx * sx / 2, cy * sy / 2, cz * sz / 2)); return w2b(x + d.x, y + d.y, z + d.z)
    if k == "wedge":                  # Roblox WedgePart: 뒤(+Z)가 높고 앞(−Z) 아래 모서리로 비탈
        CV += [cw(-1, -1, -1), cw(1, -1, -1), cw(1, -1, 1), cw(-1, -1, 1), cw(-1, 1, 1), cw(1, 1, 1)]
        CP += [[b, b + 1, b + 2, b + 3], [b + 3, b + 2, b + 5, b + 4], [b, b + 4, b + 5, b + 1], [b, b + 3, b + 4], [b + 1, b + 5, b + 2]]
        continue
    for cx in (-1, 1):
        for cy in (-1, 1):
            for cz in (-1, 1):
                CV.append(cw(cx, cy, cz))
    idx = lambda cx, cy, cz: b + (cx > 0) * 4 + (cy > 0) * 2 + (cz > 0)
    for f in (((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
              ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)),
              ((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))):
        CP.append([idx(*c) for c in f])
TC = BVHTree.FromPolygons(CV, CP)
clo = [min(v[k] for v in CV) for k in range(3)]; chi = [max(v[k] for v in CV) for k in range(3)]
cwl, cwh = b2w(clo), b2w(chi)
print("BOX 메시(소품 빼고) x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (min(wl[0], wh[0]), max(wl[0], wh[0]), wl[1], wh[1], min(wl[2], wh[2]), max(wl[2], wh[2])))
print("BOX 충돌            x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (min(cwl[0], cwh[0]), max(cwl[0], cwh[0]), cwl[1], cwh[1], min(cwl[2], cwh[2]), max(cwl[2], cwh[2])))

# ---------- 2) 바닥 높이 비교
DOWN = Vector((0, 0, -1))
def hits(T, p):
    out = []; o = p.copy()          # 위에서 아래로: (높이, 위를 봄?)
    for _ in range(80):
        h = T.ray_cast(o, DOWN, 200)
        if h[0] is None: break
        out.append((round(h[0].z, 2), h[1].z > .5))
        o = h[0] + DOWN * .02
    return out
def walk(hs):                       # 위를 보고, 바로 위 면이 천장(아래를 봄)이면서 4.5 넘게 떨어짐
    return [h for i, (h, up) in enumerate(hs) if up and (i == 0 or (not hs[i - 1][1] and hs[i - 1][0] - h > 4.5))]
# 충돌 상자 안인지 (겹친 면 때문에 광선만으로는 벽 속을 못 가림) — 4 스터드 칸 해시
GRID = {}
INV = []
for bi, (n, k, x, y, z, sx, sy, sz, rx, ry, rz) in enumerate(blks):
    R = Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X") @ Matrix.Rotation(math.radians(rz), 3, "Z")
    INV.append((Vector((x, y, z)), R.transposed(), (sx / 2, sy / 2, sz / 2), k == "wedge"))
    e = max(sx, sy, sz) / 2 + .1
    for gx in range(int((x - e) // 4), int((x + e) // 4) + 1):
        for gz in range(int((z - e) // 4), int((z + e) // 4) + 1):
            GRID.setdefault((gx, gz), []).append(bi)
def inside(x, y, z):
    q = Vector((x, y, z))
    for bi in GRID.get((int(x // 4), int(z // 4)), ()):
        c, Ri, h, wd = INV[bi]; d = Ri @ (q - c)
        if abs(d.x) < h[0] - .01 and abs(d.y) < h[1] - .01 and abs(d.z) < h[2] - .01 and (not wd or (d.y + h[1]) / h[1] < (d.z + h[2]) / h[2] - .01): return True
    return False
def free(x, h, z):                  # 윗면 위 0.5·2.5 가 충돌 상자 밖
    return not inside(x, h + .37, z) and not inside(x, h + 2.31, z)
XA, XB = min(cwl[0], cwh[0]) - 2, max(cwl[0], cwh[0]) + 2
ZA, ZB = min(cwl[2], cwh[2]) - 2, max(cwl[2], cwh[2]) + 2
TOL = .3
miss_c, miss_m = {}, {}
EX = {}
ncol = 0
x = XA + .37
while x <= XB:
    z = ZA + .29
    while z <= ZB:
        p = w2b(x, 80, z); ncol += 1
        hm, hc = hits(TM, p), hits(TC, p)
        um, uc = [h for h, u in hm if u], [h for h, u in hc if u]
        for h in walk(hm):
            if not free(x, h + OY, z): continue
            if not any(abs(h - c) <= TOL for c in uc):
                miss_c.setdefault(round(h + OY, 1), []).append((x, z))
        for c in walk(hc):
            if not free(x, c + OY, z): continue
            if not any(abs(c - h) <= TOL for h in um):
                miss_m.setdefault(round(c + OY, 1), []).append((x, z))
                if len(EX.setdefault(round(c + OY, 1), [])) < 3: EX[round(c + OY, 1)].append((x, z, [(round(h + OY, 2), u) for h, u in hm][:8], [(round(h + OY, 2), u) for h, u in hc][:8]))
        z += 1.5
    x += 1.5
def rep(tag, d):
    tot = sum(len(v) for v in d.values()); print(tag, "칸", tot)
    for yv, pts in sorted(d.items(), key=lambda kv: -len(kv[1]))[:25]:
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        print("  %s y %.1f  %d칸  x %.1f..%.1f  z %.1f..%.1f" % (tag, yv, len(pts), min(xs), max(xs), min(zs), max(zs)))
print("FLR 기둥", ncol)
rep("MISS_COL", miss_c)
rep("MISS_MESH", miss_m)
for k in sorted(EX, key=lambda k: -len(miss_m.get(k, [])))[:5]:
    for e in EX[k]: print("  EX", k, e)

# ---------- 3) 뜬 조각
if 'noflo' in sys.argv_full: raise SystemExit
T = .09
isl = []
for o in obs:
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bm.verts.ensure_lookup_table()
    seen = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        st = [f0]; seen.add(f0.index); fs = []
        while st:
            f = st.pop(); fs.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        # 같은 자리 꼭짓점이 갈라진 경우가 있어 bvh 로만 판단
        vi = {}; ps = []
        for f in fs: ps.append([vi.setdefault(v.index, len(vi)) for v in f.verts])
        vs = [None] * len(vi)
        for k, i in vi.items(): vs[i] = bm.verts[k].co.copy()
        mn = [min(v[c] for v in vs) for c in range(3)]; mx = [max(v[c] for v in vs) for c in range(3)]
        isl.append(dict(o=o.name, v=vs, t=BVHTree.FromPolygons(vs, ps), mn=mn, mx=mx))
    bm.free()
n = len(isl); print("FLO 섬", n)
order = sorted(range(n), key=lambda i: isl[i]["mn"][0])
adj = [[] for _ in range(n)]
def touch(a, b):
    if a["t"].overlap(b["t"]): return True
    for s, o in ((a, b), (b, a)):
        for v in s["v"]:
            if all(o["mn"][c] - T <= v[c] <= o["mx"][c] + T for c in range(3)) and o["t"].find_nearest(v, T)[0] is not None:
                return True
    return False
for ii, i in enumerate(order):
    a = isl[i]
    for j in order[ii + 1:]:
        b = isl[j]
        if b["mn"][0] > a["mx"][0] + T: break
        if any(a["mn"][c] > b["mx"][c] + T or b["mn"][c] > a["mx"][c] + T for c in (1, 2)): continue
        if touch(a, b): adj[i].append(j); adj[j].append(i)
GZ = -.5   # 1층 바닥(ly 0)보다 0.5 아래까지 내려가는 섬 = 땅에 닿음
roots = [i for i in range(n) if isl[i]["mn"][2] <= GZ]
seen = set(roots); st = list(roots)
while st:
    for j in adj[st.pop()]:
        if j not in seen: seen.add(j); st.append(j)
fl = [i for i in range(n) if i not in seen]
print("FLO 땅 섬", len(roots), "뜬 것", len(fl))
left = set(fl)
while left:
    a = left.pop(); g = [a]; q = [a]
    while q:
        for j in adj[q.pop()]:
            if j in left: left.discard(j); g.append(j); q.append(j)
    mn = [min(isl[i]["mn"][c] for i in g) for c in range(3)]; mx = [max(isl[i]["mx"][c] for i in g) for c in range(3)]
    w0, w1 = b2w(mn), b2w(mx)
    best = 9
    for i in g:
        for k in seen:
            if any(isl[i]["mn"][c] > isl[k]["mx"][c] + 1 or isl[k]["mn"][c] > isl[i]["mx"][c] + 1 for c in range(3)): continue
            for v in isl[i]["v"]:
                h = isl[k]["t"].find_nearest(v, 1)
                if h[0] is not None and h[3] < best: best = h[3]
    print("FLO 무리 %d %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f 간격 %.3f" % (len(g), sorted({isl[i]["o"] for i in g})[:4],
          min(w0[0], w1[0]), max(w0[0], w1[0]), w0[1], w1[1], min(w0[2], w1[2]), max(w0[2], w1[2]), best))
