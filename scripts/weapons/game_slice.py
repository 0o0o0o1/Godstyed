# 구운 무기의 높이별 폭 (손잡이 자리·검흔 자리 정하기): blender -b --factory-startup -P game_slice.py -- <이름…>
import bpy, sys
for n in sys.argv[sys.argv.index('--') + 1:]:
    with bpy.data.libraries.load(f'D:/god/exports/weapons/game/{n}.blend') as (f, t): t.objects = [n]
    V = [v.co for v in t.objects[0].data.vertices]; o = []
    for k in range(40):
        z = k * .25; q = [v for v in V if z <= v.z < z + .25]
        if q: o.append('%.2f y %.2f~%.2f x %.2f' % (z, min(v.y for v in q), max(v.y for v in q), max(v.x for v in q) - min(v.x for v in q)))
    print('SL', n, ' | '.join(o), flush=True)
