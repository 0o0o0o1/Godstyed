# 사무실 빌딩(0-13) · 작은 상가 줄(0-14) 덩굴 — 카페·소방서·백화점·BK 와 같은 시청 결 (2026-12-09)
# 사용자 "이끼 패턴대로" → 물어보니 "덩쿨만 해줘" → 땅 이끼(G_Moss)·옥상 이끼 없이 덩굴(잎·줄기)만.
# 실행: D:\blender.exe -b --factory-startup --python scripts/office_shop_ivy_ch.py -- Office ShopW ShopE
# 결과: exports/<키>_IvyCH.fbx · _centers.json (centers = 모델 로컬, MeshPart CFrame = 모델 원점 + 가운데, 회전 없음)
#   Office 원점 (−646.59, 0.5, 100) · ShopW (−668, 0.5, 290) · ShopE (−512, 0.5, 290)
import sys, bpy
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["Office", "ShopW", "ShopE"]


def _load_common():
    exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read(), globals())
    exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read(), globals())
    # 덩굴만: 땅 이끼 끔
    globals()["ground_moss"] = lambda gm, count, rng: 0
    globals()["_moss_atlas"] = lambda name, seed: None


def _box_face(f, u0, u1, y1, W, D, pad=1.0, depth=6.0, inside=1.2):
    """사무실 면(N: 로컬 z 0, S: z D, W: x 0, E: x W)의 열린 곳 → 설계 좌표 NOGO 상자. 설계 lz = D − 로컬 z."""
    y0 = -1.0
    if f == "N":
        return (u0 - pad, u1 + pad, y0, y1, D - inside, D + depth)
    if f == "S":
        return (u0 - pad, u1 + pad, y0, y1, -depth, inside)
    if f == "W":
        return (-depth, inside, y0, y1, D - u1 - pad, D - u0 + pad)
    return (W - inside, W + depth, y0, y1, D - u1 - pad, D - u0 + pad)


def site_office():
    exec(open(r"D:\god\scripts\office_build.py", encoding="utf-8").read(), globals())
    print("BUILD", str(build_office(17))[:120])
    _load_common()
    W, D = 220.0, 130.0
    ng = []
    for (f, k, u0, u1, y0, y1, kind) in WINDOWS:
        if kind != "window":
            ng.append(_box_face(f, u0, u1, y1 + 1.5, W, D))
    # 북쪽 정문 앞 경사판·차양 (로컬 z −8.3..0) 전체
    ng.append((30.0, 100.0, -1.0, 16.0, D - 0.5, D + 10.0))
    print("NOGO", len(ng))
    configure("Office", "Office_CH", W, D, 0.0, D, 0.0, ng, None, 8.0, True, 2.5, 16.0, True)
    globals()["LPS_SCALE"] = 0.6
    return "Office", 83.5, [19.3, 35.3, 51.3, 67.3], 711, 1.1


SHOP = {
    # 키: (블록 x0, 원점 x, 앞 입구 NOGO (lx0, lx1, 높이), 뒷문 lx, 추가 NOGO)
    "ShopW": (-668.0, [(1.0, 51.0, 10.5), (51.0, 93.0, 19.0)], [44, 78, 123],
              [(51.0, 93.0, -1.0, 19.0, -6.0, 30.0),       # 분식집(내려앉은 칸) 안 기울어진 지붕판 — 잎이 흩어져 떠 보임
               (52.0, 84.0, -1.0, 12.0, -15.0, -2.5)]),     # 버스 정류장·표지 기둥 자리 (월드 x −616..−584, z 324.5..337) — 덤불이 정류장에 들어감
    "ShopE": (-512.0, [(1.0, 39.0, 10.5), (41.0, 87.0, 7.8), (89.0, 139.0, 10.5)], [32, 80, 96],
              [(106.0, 141.0, -1.0, 19.0, 30.0, 39.0)]),       # 뒤 철계단
}


def site_shop(key):
    exec(open(r"D:\god\scripts\shopstrip_build.py", encoding="utf-8").read(), globals())
    print("BUILD", str(build_shopstrip(14))[:120])
    _load_common()
    col = bpy.data.collections.new(key); bpy.context.scene.collection.children.link(col)
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            continue
        if o.name.startswith(key + "_"):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    x0, fronts, backs, extra = SHOP[key]
    W, D = 132.0 if key == "ShopW" else 140.0, 32.0
    ng = [(a, b, -1.0, h, -6.0, 1.5) for a, b, h in fronts]
    ng += [(u - 1.5, u + 5.5, -1.0, 9.5, D - 1.2, D + 6.0) for u in backs]
    ng += extra
    # 설계 lx = 로컬 x, lz = 32 − 로컬 z (앞 = 남쪽 = lz 0), Blender = (−lx, 32 − lz, ly)
    configure(key, key + "_CH", W, D, 0.0, D, 0.0, ng, None, 8.0, True, 2.5, 3.0, True)
    globals()["LPS_SCALE"] = 0.55
    return key, 17.3, [13.6], 811 if key == "ShopW" else 821, (0.27 if key == "ShopW" else 0.32)


for k in ONLY:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col, H, bands, seed, f = site_office() if k == "Office" else site_shop(k)
    print(k, "GROW", grow_site_ch(H, bands, seed, f=f))
    print(k, "STATS", ivy_stats())
    print(k, "EXPORT", export_hospital_ivy(r"D:\god\exports\%s_IvyCH.fbx" % k, r"D:\god\exports\%s_IvyCH_centers.json" % k))
