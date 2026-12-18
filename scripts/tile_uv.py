# Blender 빌드 스크립트 공용: 타일 반복 티 없애기 — 면마다 UV 엇갈림 + 낡음 조각 흩뿌리기 (2026-12-18, 주차 빌딩에서 시작).
# 규칙·쓰는 법 = .claude/skills/blender-to-roblox/references/pbr_pipeline.md 5.6 절. 예 = parking_build.py (planar_uv · pshell · wear).
import math, zlib, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def h01(*key):
    """열쇠 → 늘 같은 0..1 난수 (다시 빌드해도 같은 무늬)."""
    return random.Random(zlib.crc32(repr(key).encode())).random()


def shift(key, step=(0, 0), flip=(True, True)):
    """평면(key)마다 UV 바꿈 함수. step = 엇갈림 단위 (UV; 줄눈에 맞춤, 0 = 아무 값, None = 그 방향은 안 움직임), flip = 뒤집기 허용 (u, v)."""
    o, f = [], []
    for k in (0, 1):
        r = h01(key, "o", k)
        o.append(0.0 if step[k] is None else (r if step[k] == 0 else math.floor(r / step[k]) * step[k]))
        f.append(-1.0 if flip[k] and h01(key, "f", k) < 0.5 else 1.0)
    return lambda u, v: (u * f[0] + o[0], v * f[1] + o[1])


def split_rect(pts, axes, steps, origin):
    """축에 나란한 네모 (점 4개, 월드) 를 격자 선에서 자름 → 네모 목록. axes = 자를 두 축, steps = 간격, origin = 격자 원점."""
    lo = [min(p[a] for p in pts) for a in axes]; hi = [max(p[a] for p in pts) for a in axes]
    cuts = []
    for k in (0, 1):
        c, i = [lo[k]], math.floor((lo[k] - origin[k]) / steps[k] + 1e-6) + 1
        while origin[k] + i * steps[k] < hi[k] - 1e-4:
            c.append(origin[k] + i * steps[k]); i += 1
        cuts.append(c + [hi[k]])
    out = []
    for a0, a1 in zip(cuts[0], cuts[0][1:]):
        for b0, b1 in zip(cuts[1], cuts[1][1:]):
            q = []
            for p in pts:
                r = list(p)
                r[axes[0]] = a0 if abs(p[axes[0]] - lo[0]) < 1e-6 else a1
                r[axes[1]] = b0 if abs(p[axes[1]] - lo[1]) < 1e-6 else b1
                q.append(tuple(r))
            out.append(q)
    return out


class Scatter:
    """지은 메시 위에 낡음 조각(알파 아틀라스 4×4 한 칸짜리 네모)을 흩뿌림. 좌표 = Blender 로컬.
    조각 전체가 허용 재질의 한 평면 위에 있고, 가리는 물건이 없고, 다른 조각과 안 겹칠 때만 놓음."""

    def __init__(s, obs, lift=0.03):
        vs, ps, s.mat = [], [], []
        for o in obs:
            b = len(vs); vs += [v.co.copy() for v in o.data.vertices]
            for p in o.data.polygons:
                ps.append([b + i for i in p.vertices]); s.mat.append(o.name.split("_")[-1])
        s.t = BVHTree.FromPolygons(vs, ps); s.lift, s.put, s.n, s.miss = lift, [], 0, 0

    def add(s, face, mat, cell, c, n, up, w, h, allow, clear=0.6, flipu=False, shrink=0.8):
        """face(mat, 점4, uv4) 로 내보냄. c = 면 위 가운데, n = 면 바깥 방향, up = 이미지 위 방향, w·h = 크기."""
        n, up = Vector(n).normalized(), Vector(up); up = (up - n * up.dot(n)).normalized(); r = up.cross(n); c = Vector(c)
        rad = 0.5 * max(w, h)
        if any((c - q).length < 0.8 * (rad + R) and abs((c - q).dot(n)) < 0.5 for q, R in s.put):
            s.miss += 1; return False
        K = 4
        for i in range(K + 1):
            for j in range(K + 1):
                p = c + r * ((i / K - .5) * w * shrink) + up * ((j / K - .5) * h * shrink)
                loc, nn, idx, d = s.t.ray_cast(p + n * clear, -n, clear + 0.02)
                if loc is None or abs(d - clear) > 0.01 or s.mat[idx] not in allow:
                    s.miss += 1; return False
        q = [c + n * s.lift + r * (a * w / 2) + up * (b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        u0, v1 = (cell % 4) / 4, 1 - (cell // 4) / 4
        uv = [(u0, v1 - .25), (u0 + .25, v1 - .25), (u0 + .25, v1), (u0, v1)]
        if flipu:
            uv = [uv[1], uv[0], uv[3], uv[2]]
        face(mat, q, uv); s.put.append((c, rad)); s.n += 1
        return True
