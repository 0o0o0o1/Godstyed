#!/bin/bash
# 여섯 자루 한 번에 미리 보기 → exports/weapons/all_<이름>.jpg   사용: prev.sh <이름> [배율] [샘플] [zc,h]
B=/d/Programs/Blender/blender.exe; cd /d/god/exports/weapons
for t in ${TIERS:-1 2 3 4 5 6}; do (timeout 240 $B -b --factory-startup -P D:/god/scripts/weapons/${SRC:-sword_free}.py -- $t preview D:/god/exports/weapons/p$t.png ${2:-.6} ${3:-12} $4 > log$t.txt 2>&1) & done; wait
grep -h "TRIS\|Error\|HIDE" log[1-8].txt | cut -c1-200 | head -20
python - "$1" ${TIERS:-1 2 3 4 5 6} <<'P'
import sys, os
import numpy as np
from PIL import Image, ImageFilter
def load(t):
    i=Image.open(f'p{t}.png').convert('RGB'); g=f'p{t}_g.png'
    if not os.path.exists(g): return i
    m=Image.open(g).convert('L'); k=i.height/1000; a=np.asarray(i,float)/255; c=np.array([1.,.70,.40]); K=((3,.7),(11,1.25),(34,1.9))
    if os.environ.get('SRC') in ('sword_sharp','sword_line','sword_ring','sword_eight','sword_deco','sword_hammer','sword_scythe','sword_great'): c=np.array([.62,.82,1.]); K=((1.5,.6),(5,.8),(14,.8))
    for r,w in K: b=np.asarray(m.filter(ImageFilter.GaussianBlur(r*k)),float)[...,None]/255; a=1-(1-a)*(1-np.clip(b*w*c,0,1))
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
I=[load(t) for t in sys.argv[2:]]; o=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I))); x=0
for i in I: o.paste(i,(x,0)); x+=i.width
o.save(f'all_{sys.argv[1]}.jpg',quality=92)
P
