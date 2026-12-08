# 맵 기존 건물(FireStationNE·DeptStore·BK) 덩굴을 시청 결로 다시 (2026-12-09). 실행: D:\blender.exe -b --factory-startup --python scripts/map_bldg_ivy_ch.py [-- FS DS BK]
# 먼저 exports/geo/<키>.obj 가 있어야 함 (scripts/map_bldg_geo.py 설명대로 Studio 에서 받음). 결과 exports/<키>_IvyCH.fbx · _centers.json (월드 좌표 그대로).
import sys
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read())
exec(open(r"D:\god\scripts\map_bldg_geo.py", encoding="utf-8").read())
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["FS", "DS", "BK"]
SITES = {
 # key: (configure 인자, H, bands, seed)
 "FS": (dict(W=104.0, D=96.0, cx=-380.3, cz=-63.5, gy=0.5, ray_out=30.0, wall_tol=30.0, door_tol=30.0), 53.0, [22.5, 36.0], 411),
 "DS": (dict(W=70.0, D=125.0, cx=128.0, cz=308.0, gy=0.5, ray_out=8.0, wall_tol=16.0, door_tol=3.0, f=0.45, lps=0.55), 84.0, [19.9, 39.9, 59.9], 511),
 "BK": (dict(W=140.0, D=72.0, cx=290.0, cz=136.0, gy=4.45, ray_out=8.0, wall_tol=16.0, door_tol=3.0, tmp_ground=False), 52.0, [24.0], 611),
}
for k in ONLY:
    cfg, H, bands, seed = SITES[k]
    load_obj(r"D:\god\exports\geo\%s.obj" % k, k)
    configure(k, k + "_CH", cfg["W"], cfg["D"], cfg["cx"], cfg["cz"], cfg["gy"], (), None, cfg["ray_out"], True,
              cfg["door_tol"], cfg["wall_tol"], cfg.get("tmp_ground", True))
    LPS_SCALE = cfg.get("lps", 0.7)
    print(k, "GROW", grow_site_ch(H, bands, seed, f=cfg.get("f")))
    print(k, "STATS", ivy_stats())
    print(k, "EXPORT", export_hospital_ivy(r"D:\god\exports\%s_IvyCH.fbx" % k, r"D:\god\exports\%s_IvyCH_centers.json" % k))
