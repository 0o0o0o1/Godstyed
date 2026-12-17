# 전망대 메시 뜬 조각 검사 (표면에 점을 찍어 0.09 안에 닿는지, 포장까지 이어지는지). 실행: D:/blender.exe -b --factory-startup --python scripts/observatory_float_check.py
import sys; sys.argv=sys.argv[:1]
exec(open(r"D:\god\scripts\observatory_build.py",encoding="utf-8").read(),globals())
build(cull=False)
from mathutils.bvhtree import BVHTree
obs=[o for o in bpy.data.collections["Observatory"].objects if o.type=="MESH"]
V_=[];F_=[];
for o in obs:
    b=len(V_); V_+=[v.co.copy() for v in o.data.vertices]; F_+=[([b+i for i in p.vertices],o.name) for p in o.data.polygons]
key={};rep=[]
for v in V_: rep.append(key.setdefault((round(v.x,3),round(v.y,3),round(v.z,3)),len(key)))
par=list(range(len(key)))
def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for f,_ in F_:
    for i in f[1:]: par[fd(rep[i])]=fd(rep[f[0]])
P_={}
for f,n in F_: P_.setdefault(fd(rep[f[0]]),[]).append((f,n))
L_=[]
for fs in P_.values():
    idx={};ps=[]
    for f,_ in fs: ps.append([idx.setdefault(i,len(idx)) for i in f])
    vs=[V_[i] for i in idx]
    L_.append((vs,BVHTree.FromPolygons(vs,ps),[min(v[k] for v in vs) for k in range(3)],[max(v[k] for v in vs) for k in range(3)],fs[0][1]))
SM=[]
for i,(vs,bv,lo,hi,nm) in enumerate(L_): SM.append(None)
PS=list(P_.values())
def smp(i):
    if SM[i] is None:
        out=[]
        for f,_ in PS[i]:
            p=[V_[k] for k in f]
            for a in range(1,len(p)-1):
                A,B,C=p[0],p[a],p[a+1]; m=min(60,int(max((B-A).length,(C-A).length,(C-B).length)/.12)+1)
                out+=[A+(B-A)*(u/m)+(C-A)*(w/m) for u in range(m+1) for w in range(m+1-u)] if m<60 else [A+(B-A)*(u/60)+(C-A)*(w/60) for u in range(0,61) for w in range(0,61-u,4)]
        SM[i]=out
    return SM[i]
T=.09;n=len(L_);adj=[[] for _ in L_]
def touch(a,b):
    if any(a[2][k]>b[3][k]+T or b[2][k]>a[3][k]+T for k in range(3)): return False
    if a[1].overlap(b[1]): return True
    if any(b[1].find_nearest(v,T)[0] is not None for v in a[0]) or any(a[1].find_nearest(v,T)[0] is not None for v in b[0]): return True
    ia,ib=L_.index(a),L_.index(b)
    def q(i,o): return any(o[1].find_nearest(v,T)[0] is not None for v in smp(i) if all(o[2][k]-T<=v[k]<=o[3][k]+T for k in range(3)))
    return q(ia,b) or q(ib,a)
for i in range(n):
    for j in range(i):
        if touch(L_[i],L_[j]): adj[i].append(j);adj[j].append(i)
st=[max(range(n),key=lambda i:(L_[i][3][0]-L_[i][2][0])*(L_[i][3][1]-L_[i][2][1]))]; seen=set(st); print("FLO 바닥",L_[st[0]][4],L_[st[0]][2],L_[st[0]][3])
while st:
    for j in adj[st.pop()]:
        if j not in seen: seen.add(j);st.append(j)
fl=[i for i in range(n) if i not in seen]
print("FLO 조각",n,"뜬 것",len(fl))
left=set(fl)
while left:
    a=left.pop();g=[a];q=[a]
    while q:
        for j in adj[q.pop()]:
            if j in left: left.discard(j);g.append(j);q.append(j)
    lo=[min(L_[i][2][k] for i in g) for k in range(3)];hi=[max(L_[i][3][k] for i in g) for k in range(3)]
    best=1
    for i in g:
        for k in seen:
            if any(L_[i][2][c]>L_[k][3][c]+1 or L_[k][2][c]>L_[i][3][c]+1 for c in range(3)): continue
            for v in L_[i][0]:
                h=L_[k][1].find_nearest(v,1)
                if h[0] is not None and h[3]<best: best=h[3]
    print("FLO 무리",len(g),sorted({L_[i][4][12:] for i in g}),[round(x,2) for x in lo],[round(x,2) for x in hi],"간격 %.3f"%best)
