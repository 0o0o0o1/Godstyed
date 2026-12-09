# 폐차 키트 백그라운드 실행기 (저장소에 둠 — 다른 PC 에서도 같은 명령).
#   cd <스크래치> && timeout 590 D:/blender.exe -b --factory-startup --python D:/god/scripts/wreck_kit_run.py -- <차종> <단계...>
#   단계: build (상태 3개 새로, 몸통 UV 메시는 유지) | rebody (build 와 같이: 몸통 UV 도 새로) | bake | prev | export | check | all (= build bake prev export check)
#   build 가 아니면 exports/wreck/wreck_kit.blend 를 열어 이어 함. 결과는 print 몇 줄만.
import bpy, sys, time, traceback
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["Sedan", "all"]
name, steps = args[0], args[1:] or ["all"]
if "all" in steps:
    steps = ["build", "bake", "prev", "export", "check"]
BLEND = r"D:\god\exports\wreck\wreck_kit.blend"
if "build" in steps:
    import os
    if os.path.exists(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    for st in ("Rust", "Crash", "Burnt"):
        c = bpy.data.collections.get("Wreck_%s_%s" % (name, st))
        if c:
            for o in list(c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.get("WKB_%s_Body" % name)
    if me and "rebody" in steps:            # 몸통 모양(SPECS)을 바꿨을 때만 — UV 가 바뀌므로 bake·업로드 다시 해야 함
        bpy.data.meshes.remove(me)
else:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
exec(open(r"D:\god\scripts\wreck_kit_build.py", encoding="utf-8").read())
t = time.time()
try:
    if "build" in steps:
        for r in build_type(name):
            print("RES", r)
    if "bake" in steps:
        print("BAKED", len(bake_textures(name)), "%.0fs" % (time.time() - t))
    if "prev" in steps:
        for a in ("front", "rear", "crash"):
            preview_tex(name, r"D:\god\exports\wreck\tex_%s_%s.png" % (name.lower(), a), a)
        print("PREV done")
    if "export" in steps:
        for st in STATES:
            print("EXP", export_state(name, st))
    if "check" in steps:
        exec(open(r"D:\god\scripts\overlap_check.py", encoding="utf-8").read())
        exec(open(r"D:\god\scripts\coplanar_check.py", encoding="utf-8").read())
        for st in STATES:
            cn = "Wreck_%s_%s" % (name, st)
            print("OVERLAP", cn, check_overlaps([cn]))
            print("COPLANAR", cn, check_coplanar([cn]))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
except Exception:
    traceback.print_exc()
