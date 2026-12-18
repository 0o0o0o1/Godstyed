# Blender 빌드 스크립트 공용: 타일 반복 티 없애기 — 면마다 UV 엇갈림 + 낡음 조각 흩뿌리기 (2026-12-18, 주차 빌딩에서 시작).
# 규칙·쓰는 법 = .claude/skills/blender-to-roblox/references/pbr_pipeline.md 5.6 절. 예 = parking_build.py (planar_uv · pshell · wear).
import math, zlib, random
from mathutils import noise as _noise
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


def patchy(x, z, key=0, scale=0.035, sharp=3.0):
    """0..1: 어디는 몰리고 어디는 비는 밀도 지도 (고르게 흩어진 물방울무늬 막음)."""
    v = _noise.noise(Vector((x * scale, z * scale, key * 7.3 + 0.5))) + 0.5 * _noise.noise(Vector((x * scale * 2.7, z * scale * 2.7, key * 3.1 + 9)))
    return max(0.0, min(1.0, 0.45 + sharp * 0.5 * v))


class Scatter:
    """지은 메시 위에 낡음 조각(알파 아틀라스 4×4 한 칸짜리 네모)을 흩뿌림. 좌표 = Blender 로컬.
    조각 전체가 허용 재질의 한 평면 위에 있고, 가리는 물건이 없고, 다른 조각과 안 겹칠 때만 놓음."""

    def __init__(s, obs, lift=0.02, solid=None):
        """solid(점) = 기둥 속이면 True → 조각이 기둥을 지나가도 됨 (속은 안 보임)."""
        s.solid = solid or (lambda p: False)
        vs, ps, s.mat = [], [], []
        for o in obs:
            b = len(vs); vs += [v.co.copy() for v in o.data.vertices]
            for p in o.data.polygons:
                ps.append([b + i for i in p.vertices]); s.mat.append(o.name.split("_")[-1])
        s.t = BVHTree.FromPolygons(vs, ps); s.lift, s.put, s.n, s.miss = lift, [], 0, 0

    def add(s, face, mat, cell, c, n, up, w, h, allow, clear=0.6, flipu=False, shrink=0.8, layer=0, gap=0.55):
        """face(mat, 점4, uv4) 로 내보냄. c = 면 위 가운데, n = 면 바깥 방향, up = 이미지 위 방향, w·h = 크기.
        layer = 겹 (0 넓은 얼룩 → 3 부스러기, 겹마다 0.02 씩 더 띄움), gap = 같은 겹끼리 떨어질 정도 (0 = 겹쳐도 됨)."""
        n, up = Vector(n).normalized(), Vector(up); up = (up - n * up.dot(n)).normalized(); r = up.cross(n); c = Vector(c)
        rad = 0.5 * max(w, h)
        if gap and any(l == layer and (c - q).length < gap * (rad + R) and abs((c - q).dot(n)) < 0.5 for q, R, l in s.put):
            s.miss += 1; return False
        K = 4
        for i in range(K + 1):
            for j in range(K + 1):
                p = c + r * ((i / K - .5) * w * shrink) + up * ((j / K - .5) * h * shrink)
                loc, nn, idx, d = s.t.ray_cast(p + n * clear, -n, clear + 0.02)
                if s.solid(p + n * 0.1):
                    continue
                if loc is None or abs(d - clear) > 0.01 or s.mat[idx] not in allow:
                    s.miss += 1; return False
        q = [c + n * (s.lift * (1 + layer)) + r * (a * w / 2) + up * (b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        e = 1.5 / 1024; u0, v1 = (cell % 4) / 4 + e, 1 - (cell // 4) / 4 - e; d = .25 - 2 * e     # 옆 칸이 번지지 않게 조금 안쪽
        uv = [(u0, v1 - d), (u0 + d, v1 - d), (u0 + d, v1), (u0, v1)]
        if flipu:
            uv = [uv[1], uv[0], uv[3], uv[2]]
        face(mat, q, uv); s.put.append((c, rad, layer)); s.n += 1
        return True
