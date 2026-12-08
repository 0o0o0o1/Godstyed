# 카페 덩굴 시청 결 2차 (2026-12-09, 사용자 "카페 덩굴은 다른 거 같아") — 소방서·백화점·BK 와 같은 양·뭉침으로. 실행: D:\blender.exe -b --factory-startup --python scripts/cafe_ivy_ch.py
for f in ["hospital_props","map_overgrowth","coplanar_check","pharmacy_build","cafe_build"]:
    exec(open(r"D:\god\scripts\%s.py" % f, encoding="utf-8").read())
build_cafe(31)
exec(open(r"D:\god\scripts\map_overgrowth.py", encoding="utf-8").read())
exec(open(r"D:\god\scripts\hospital_ivy_ch.py", encoding="utf-8").read())
# 카페 설계 좌표: lx = x + 49, lz = 51 − z (남쪽 면 0). 차양(남쪽 큰 창 4개 위, y 11~13.5, 바깥 4.2) · 문 앞
NG = [(3.0, 17.0, 10.6, 14.0, -4.8, 0.3), (21.0, 35.0, 10.6, 14.0, -4.8, 0.3), (39.0, 53.0, 10.6, 14.0, -4.8, 0.3), (57.0, 71.0, 10.6, 14.0, -4.8, 0.3),
      (76.0, 90.0, -1, 12.5, -6, 1), (97.0, 104.0, -1, 11, 85, 93), (40.0, 50.0, -1, 11, 101, 108), (80.0, 90.0, 15.5, 27, 101, 108)]
configure("Cafe", "Cafe", 98.0, 102.0, 49.0, 51.0, 0.0, NG, None, 8.0, True)
LPS_SCALE = 0.55
print("GROW", grow_site_ch(35.5, [16.6], 313, f=0.46))
print("STATS", ivy_stats())
print("EXPORT", export_hospital_ivy(r"D:\god\exports\Cafe_IvyCH2.fbx", r"D:\god\exports\Cafe_IvyCH2_centers.json"))
