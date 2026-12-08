# 확인용 렌더 (Blender, exec → shot(경로, 눈, 목표, 컬렉션들)) — 지정 컬렉션만 Workbench 로 찍음.
# Roblox 좌표로 주고 싶으면 R(x,y,z) 사용 (병원 모델 로컬: Blender = (-x, z, y)).
import bpy
from mathutils import Vector


def R(x, y, z):
    return (-x, z, y)


def shot(path, eye, tgt, colls=("HospitalMain",), lens=28, res=(1200, 700), engine='CYCLES', samples=12):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("HM_Cam")
    if cam is None:
        cd = bpy.data.cameras.new("HM_Cam"); cam = bpy.data.objects.new("HM_Cam", cd); sc.collection.objects.link(cam)
    cam.data.clip_start = 0.3; cam.data.clip_end = 5000; cam.data.lens = lens
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    keep = dict(camera=sc.camera, engine=sc.render.engine, comp=sc.render.use_compositing, fp=sc.render.filepath,
                rx=sc.render.resolution_x, ry=sc.render.resolution_y, ft=sc.render.film_transparent)
    sc.camera = cam
    try:
        sc.render.engine = engine           # 이 PC 의 Blender 는 화면 그리기(Workbench/look)가 빈 그림을 냄 → Cycles CPU 로 찍음
    except TypeError as e:
        print(e)
    if engine == 'CYCLES':
        keep['cy'] = (sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising)
        sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.use_compositing = False; sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    try:
        sh.show_cavity = True; sh.cavity_type = 'WORLD'
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    hidden = []
    for o in sc.objects:
        if o.type == 'MESH' and not o.hide_render and not any(c.name in colls for c in o.users_collection):
            o.hide_render = True; hidden.append(o)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    sc.camera = keep["camera"]; sc.render.engine = keep["engine"]; sc.render.use_compositing = keep["comp"]
    sc.render.filepath = keep["fp"]; sc.render.resolution_x = keep["rx"]; sc.render.resolution_y = keep["ry"]
    sc.render.film_transparent = keep["ft"]
    if 'cy' in keep:
        sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = keep['cy']
    return path
