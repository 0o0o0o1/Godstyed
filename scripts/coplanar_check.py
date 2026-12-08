# 같은 평면에 맞붙은 면 검사 (Blender, exec → check_coplanar(["HospitalMain"]))
# overlap_check.py 는 덩어리를 조금 줄여서 검사하므로 "닿기만 한 면"을 못 잡는다. 이 검사가 그걸 잡는다:
#   SAME   같은 방향을 보는 두 면이 같은 평면(또는 gap 안)에서 겹침 → Roblox 에서 깜빡임(z-fighting). 반드시 고칠 것.
#   HIDDEN 서로 마주 보는 두 면이 같은 평면에서 겹침 → 안 보이는 접촉면. 이음새·빛샘 원인이라 지움.
# 면 단위 볼록 다각형 교차 넓이로 판단. 잎·줄기·이끼(_IvyLeaves/_IvyStems/_Moss)는 제외(이끼는 일부러 0.04 띄움).
import bpy, math
from mathutils import Vector


def _faces(colls):
    out = []
    for cn in colls:
        for ob in bpy.data.collections[cn].all_objects:
            if ob.type != 'MESH' or ob.name.endswith(("_IvyLeaves", "_IvyStems", "_Moss")):
                continue
            mw = ob.matrix_world; n3 = mw.to_3x3().inverted().transposed()
            vs = [mw @ v.co for v in ob.data.vertices]
            for p in ob.data.polygons:
                n = (n3 @ p.normal).normalized()
                pts = [vs[i] for i in p.vertices]
                out.append((ob.name, p.index, n, pts, n.dot(pts[0])))
    return out


def _basis(n):
    a = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
    u = n.cross(a).normalized(); v = n.cross(u)
    return u, v


def _clip(poly, a, b):
    # poly 를 a->b 왼쪽 반평면으로 자름 (Sutherland–Hodgman)
    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))


def _inter_area(P, Q):
    if _area(P) < 0:
        P = P[::-1]
    if _area(Q) < 0:
        Q = Q[::-1]
    R = P
    for i in range(len(Q)):
        if not R:
            return 0.0
        R = _clip(R, Q[i], Q[(i + 1) % len(Q)])
    return abs(_area(R)) if len(R) >= 3 else 0.0


def check_coplanar(colls, gap=0.05, min_area=0.01, limit=60):
    F = _faces(colls)
    # 법선 방향(부호 무시) 으로 묶기
    buckets = {}
    for f in F:
        n = f[2]
        key = tuple(round(abs(c), 2) for c in n)
        s = 1 if (n.x, n.y, n.z) > (0, 0, 0) else -1
        # 대표 방향을 정해 평면 거리를 같은 축으로
        rep = n if (round(n.x, 3), round(n.y, 3), round(n.z, 3)) >= (0, 0, 0) else -n
        buckets.setdefault((key, tuple(round(c, 2) for c in rep)), []).append((f, rep.dot(f[3][0]), 1 if n.dot(rep) > 0 else -1))
    same, hidden = [], []
    for (key, repk), lst in buckets.items():
        rep = Vector(repk).normalized()
        u, v = _basis(rep)
        lst.sort(key=lambda t: t[1])
        proj = [[(p.dot(u), p.dot(v)) for p in t[0][3]] for t in lst]
        bb = [(min(q[0] for q in P), max(q[0] for q in P), min(q[1] for q in P), max(q[1] for q in P)) for P in proj]
        n = len(lst)
        for i in range(n):
            di = lst[i][1]
            j = i + 1
            while j < n and lst[j][1] - di <= gap:
                a, b = bb[i], bb[j]
                if not (a[1] <= b[0] or b[1] <= a[0] or a[3] <= b[2] or b[3] <= a[2]):
                    fi, fj = lst[i][0], lst[j][0]
                    if not (fi[0] == fj[0] and fi[1] == fj[1]):
                        ar = _inter_area(proj[i], proj[j])
                        if ar > min_area:
                            c = sum(fi[3], Vector()) / len(fi[3])
                            rec = (fi[0], fj[0], round(ar, 3), round(lst[j][1] - di, 3), (-c.x, c.z, c.y))
                            if lst[i][2] == lst[j][2]:
                                same.append(rec)
                            elif lst[j][1] - di <= 0.001:          # 마주 보는 면은 딱 붙었을 때만 (얇은 판의 앞뒤 면은 정상)
                                hidden.append(rec)
                j += 1
    lines = ["faces %d, SAME %d, HIDDEN %d" % (len(F), len(same), len(hidden))]
    for tag, L in (("SAME", same), ("HIDDEN", hidden)):
        for r in L[:limit]:
            lines.append("  %s %s x %s area %.3f gap %.3f at R(%.1f,%.1f,%.1f)" % (tag, r[0], r[1], r[2], r[3], *r[4]))
    return "\n".join(lines)
