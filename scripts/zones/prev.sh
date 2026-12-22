#!/bin/bash
# 미리보기 그림 (둘로 나눠 동시에): bash scripts/zones/prev.sh <이름> a b c d ... → exports/zones/<이름>_sheet.jpg
cd /d/god; n=$1; shift; A=("$@"); h=$(( (${#A[@]}+1)/2 )); B=/d/Programs/Blender/blender.exe
go(){ [ $# = 0 ] && return; timeout 200 $B -b --factory-startup --python-exit-code 1 --python D:/god/scripts/zones/z_$n.py -- prev "$@" > exports/zones/prev_${n}_$1.log 2>&1 || grep -h "rror" exports/zones/prev_${n}_$1.log | head -3; }
go "${A[@]:0:$h}" & go "${A[@]:$h}" & wait
python - $n "${A[@]}" <<'P'
import sys
from PIL import Image
n,*L=sys.argv[1:]; ims=[Image.open(f'D:/god/exports/zones/prev_{n}_{c}.png').convert('RGB') for c in L]; w,h=ims[0].size; r=(len(L)+1)//2
o=Image.new('RGB',(w*(2 if len(L)>1 else 1),h*r)); [o.paste(im,((i%2)*w,(i//2)*h)) for i,im in enumerate(ims)]; o.save(f'D:/god/exports/zones/{n}_sheet.jpg',quality=88)
P
