# 맵에 이미 있는 건물(FireStationNE·DeptStore·BK 등) 메시를 Blender 로 가져오기 (2026-12-09)
# Studio 에서 EditableMesh 로 읽은 월드 좌표 OBJ (exports/geo/<키>.obj, Blender 좌표 = (−X, Z, Y)) 를 컬렉션에 넣음.
# OBJ 만들기: Studio execute_luau 로 메시마다 CreateEditableMeshAsync → cf*(pos*Size/MeshSize), 같은 점 합치고 문자열을
#   _G 에 둔 뒤 95,000 자씩 돌려받아(도구 결과가 파일로 저장됨) 이어 붙임. (Studio HTTP 는 Assistant 허용 목록 때문에 막힘)
import bpy


def load_obj(path, col_name):
    col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    V, objs, cur = [], [], None
    for line in open(path, encoding="utf-8"):
        if line.startswith("o "):
            cur = [line[2:].strip(), []]; objs.append(cur)
        elif line.startswith("v "):
            V.append(tuple(map(float, line[2:].split())))
        elif line.startswith("f "):
            cur[1].append([int(i) - 1 for i in line[2:].split()])
    for name, faces in objs:
        used = sorted({i for f in faces for i in f}); remap = {o: n for n, o in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata([V[i] for i in used], [], [[remap[i] for i in f] for f in faces])
        me.validate(); me.update()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    return col
