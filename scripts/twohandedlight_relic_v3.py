# 양손 경량 성유물 아이콘 v3 (2026-12-02, 사용자: "기존 성유물 비석을 그대로 쓰고 룬 대신 아까 만든 무늬만")
# 1) 비석 = 기존 성유물 그림 rbxassetid://130318329623590 (1024x1024). Studio 에서
#    EditableImage:ReadPixelsBuffer → EncodingService zstd 압축 + Base64 → execute_luau 출력으로 받아
#    exports/icons/_relic_base_130318329623590.png 로 저장 (git 제외).
# 2) 무늬 = RELIC_GLYPH_ONLY=1 D:\blender.exe -b --factory-startup --python scripts/twohandedlight_relic_icons.py
#    → exports/icons/glyph/Glyph_<id>.png
# 3) python scripts/twohandedlight_relic_v3.py  (numpy, Pillow, opencv-python-headless)
#    → 흰 룬을 지우고(cv2 inpaint + 주변 돌 결) 무늬를 비석 크기에 맞춰 얹음 → exports/icons/Relic_<id>.png
import os, sys
import numpy as np, cv2
from PIL import Image

ICONS = r"D:\god\exports\icons"
S = os.path.join(ICONS, "_v3work")
os.makedirs(S, exist_ok=True)
Image.open(os.path.join(ICONS, "_relic_base_130318329623590.png")).save(os.path.join(S, "base.png"))
sys.argv = [sys.argv[0], S]

# ---- 1단계: 룬 지우기 ----

a=np.array(Image.open(S+"/base.png"))
rgb=a[...,:3].astype(np.float32); lum=rgb.mean(-1); sat=rgb.max(-1)-rgb.min(-1)
stone=((sat<40)&(lum>60)&(a[...,3]>250)).astype(np.uint8)
stone[:, :330]=0; stone[:, 700:]=0
# 비석 안쪽 채우기(구멍 메움): 닫기
stone_in=cv2.morphologyEx(stone,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
stone_in=cv2.erode(stone_in,np.ones((9,9),np.uint8))
box=np.zeros(lum.shape,np.uint8); box[225:860,405:615]=1
core=((lum>190)&(sat<45)&(box>0)).astype(np.uint8)
m=cv2.dilate(core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35)))
m&=stone_in
gold=(sat>35)&(rgb[...,0]>rgb[...,2]+25)
m[cv2.dilate(gold.astype(np.uint8),np.ones((11,11),np.uint8))>0]=0
bgr=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR)
low=cv2.inpaint(bgr,m*255,9,cv2.INPAINT_TELEA).astype(np.float32)
low=cv2.GaussianBlur(low,(0,0),8)
# 색: 비석 평균 색조로 (번진 흰/파랑 빼기)
ok=(stone>0)&(m==0)
ref=bgr[ok].astype(np.float32); refl=ref.mean(); refc=ref.mean(0)
L=low.mean(-1,keepdims=True)
low=L*(refc/refl)
# 밝기: 주변 비석보다 밝게 번지지 않게
L2=low.mean(-1); cap=np.percentile(ref.mean(-1),60)
low*=np.minimum(1,cap/np.maximum(L2,1))[...,None]
src=bgr.astype(np.float32)
med=cv2.medianBlur(bgr,7).astype(np.float32)
hp=med-cv2.GaussianBlur(med,(0,0),3)
hp=np.clip(hp,-10,10)
grain=np.zeros_like(src); got=np.zeros(m.shape,bool)
for dx,dy in [(-150,0),(150,0),(-120,60),(120,-60),(-100,-120),(100,120),(0,200),(0,-200),(-180,30),(180,-30),(-60,250),(60,-250)]:
    sh=np.roll(np.roll(hp,dy,0),dx,1); okk=np.roll(np.roll(ok,dy,0),dx,1)
    take=(m>0)&(~got)&okk
    grain[take]=sh[take]; got|=take
grain=grain.mean(-1,keepdims=True)
fill=low+grain*1.1
feather=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None]
out=src*(1-feather)+fill*feather
o=a.copy(); o[...,:3]=cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)
Image.fromarray(o).save(S+"/clean.png")
np.save(S+"/stone_in.npy",stone_in)
Image.fromarray(o[150:950,250:800]).save(S+"/clean_crop.png")

# ---- 2단계: 무늬 얹기 ----
G=r"D:\god\exports\icons\glyph"; OUT=r"D:\god\exports\icons"
base=np.array(Image.open(S+"/clean.png")).astype(np.float32)/255
stone=np.load(S+"/stone_in.npy").astype(np.float32)
clip=cv2.GaussianBlur(cv2.erode(stone,np.ones((15,15),np.uint8)),(0,0),5)
CX,CY,H,W=515,560,540,270
FIT={'flash_slash':1.1,'crescent_slash':1.0,'triple_slash':1.0,'blade_tempest':0.82,'phantom_edge':1.1}
names=["flash_slash","crescent_slash","triple_slash","blade_tempest","phantom_edge"]
row=[]
for n in names:
    g=np.array(Image.open(os.path.join(G,"Glyph_%s.png"%n))).astype(np.float32)/255
    al=g[...,3]
    ys,xs=np.where(al>0.7)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    s=min(H/(y1-y0),W/(x1-x0))*FIT[n]
    gc=((x0+x1)/2,(y0+y1)/2)
    M=np.float32([[s,0,CX-gc[0]*s],[0,s,CY-gc[1]*s]])
    # premultiplied warp
    pm=np.dstack([g[...,:3]*al[...,None],al])
    w=cv2.warpAffine(pm,M,(1024,1024),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    f=np.clip(w[...,3]/0.6,0,1)**1.6
    a=w[...,3]*clip*f; col=w[...,:3]*(clip*f)[...,None]
    # 비석에 빛이 비치게: 위에 덮기(over) + 약한 더하기
    out=base.copy()
    lum=col.max(-1)
    bloom=cv2.GaussianBlur(lum,(0,0),5)*0.3+cv2.GaussianBlur(lum,(0,0),16)*0.12
    bloom=bloom*clip
    tint=np.array([0.55,0.75,1.0],np.float32)
    out[...,:3]=col+base[...,:3]*(1-a[...,None])
    out[...,:3]=out[...,:3]+bloom[...,None]*tint*(1-a[...,None]*0.5)
    out=np.clip(out,0,1)
    img=(out*255+0.5).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT,"Relic_%s.png"%n))
    print(n,"scale %.2f"%s)
    row.append(img)
c=np.concatenate([cv2.resize(r,(400,400),interpolation=cv2.INTER_AREA) for r in row],1)
bg=np.zeros((400,2000,3),np.float32)+20
al=c[...,3:4]/255.0
Image.fromarray((c[...,:3]*al+bg*(1-al)).astype(np.uint8)).save(S+"/contact.png")
