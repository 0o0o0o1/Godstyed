# 전망대 보이는 메시 윗면 vs 충돌 윗면 비교 (0.6 넘게 다르면 출력). 실행: D:/blender.exe -b --factory-startup --python scripts/observatory_collision_check.py
import sys; sys.argv=sys.argv[:1]
exec(open(r"D:\god\scripts\observatory_build.py",encoding="utf-8").read(),globals())
build(cull=False)
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Euler
import collections
SKIP=("paper","photo","lamp","rebar","lockA","lockB","brass")
Vv,Ff,nm=[],[],[]
for o in bpy.data.collections["Observatory"].objects:
    if o.type!="MESH" or o.name.split("_")[-1] in SKIP: continue
    b=len(Vv);Vv+=[v.co.copy() for v in o.data.vertices]
    for p in o.data.polygons: Ff.append([b+i for i in p.vertices]);nm.append(o.name.split("_")[-1])
M_=BVHTree.FromPolygons(Vv,Ff)
def W(x,y,z): return Vector((-(x-ORG[0]),z-ORG[2],y-ORG[1]))
cv,cf,cn=[],[],[]
for r in Y.blocks():
    n,k,x,y,z,sx,sy,sz,rx,ry,rz=r
    R_=(Euler((math.radians(rx),0,0)).to_matrix()); R_=Matrix.Rotation(math.radians(ry),3,'Y')@R_@Matrix.Rotation(math.radians(rz),3,'Z')
    if k=="cyl":
        ps=[(s*sx/2,sy/2*math.cos(t*math.pi/8),sz/2*math.sin(t*math.pi/8)) for s in(-1,1) for t in range(16)]
        fs=[[i,(i+1)%16,16+(i+1)%16,16+i] for i in range(16)]+[list(range(16)),list(range(16,32))]
    elif k=="wedge":
        ps=[(a*sx/2,-sy/2,c*sz/2) for a in(-1,1) for c in(-1,1)]+[(a*sx/2,sy/2,sz/2) for a in(-1,1)]
        fs=[[0,1,3,2],[1,4,5,3],[0,2,5,4],[0,4,1],[2,3,5]]
    else:
        ps=[(a*sx/2,b*sy/2,c*sz/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
        fs=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
    b=len(cv)
    for p in ps: q=R_@Vector(p); cv.append(W(x+q.x,y+q.y,z+q.z))
    for f in fs: cf.append([b+i for i in f]);cn.append(n)
C_=BVHTree.FromPolygons(cv,cf)
res=collections.defaultdict(list)
for lab,y0,ylo in(("위",Y.R+4.6,Y.R-1),("아래",Y.P+9.6,Y.P-3)):
    x=-55
    while x<66:
        z=-2000.0+.06
        while z<-1941:
            o=W(x+.03,y0,z); d=Vector((0,0,-1))
            h=M_.ray_cast(o,d,y0-ylo); c=C_.ray_cast(o,d,y0-ylo)
            ym=h[0].z+ORG[1] if h[0] else None; yc=c[0].z+ORG[1] if c[0] else None
            if ym is not None or yc is not None:
                df=(ym if ym is not None else ylo)-(yc if yc is not None else ylo)
                if abs(df)>.6: res[lab,"메시만" if df>0 else "충돌만",nm[h[2]] if h[0] else "-",cn[c[2]] if c[0] else "-",round(x/3)*3,round(z/3)*3].append((x,z,df))
            z+=.25
        x+=.25
for k,v in sorted(res.items(),key=lambda q:-len(q[1])):
    if len(v)>=4: print("COL",k,len(v),"x %.1f..%.1f z %.1f..%.1f 차 %.1f"%(min(a[0] for a in v),max(a[0] for a in v),min(a[1] for a in v),max(a[1] for a in v),max((a[2] for a in v),key=abs)))
