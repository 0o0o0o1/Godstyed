#!/bin/bash
# 망치 네 장(비스듬 둘 + 머리 둘)을 한 번에 렌더해 사용자 사진과 나란히: hammer_check.sh [배율] [샘플]
cd /d/god/scripts/weapons; export SRC=sword_hammer ENV=${ENV:-.40} BG=.012,.012,.013; TIERS="3 6 7 8" bash prev.sh hc ${1:-.7} ${2:-6}; cd /d/god/exports/weapons; grep -h "Error" -B5 log[3678].txt | cut -c1-260 | head -12
for a in "p3.png L 비스듬 cmpL.jpg" "p6.png D 비스듬 cmpD.jpg" "p7.png L 앞 cmpLh.jpg x" "p8.png D 앞 cmpDh.jpg x"; do python ../../scripts/weapons/hammer_cmp.py $a >/dev/null; done
python -c "
from PIL import Image
a,b=Image.open('cmpL.jpg'),Image.open('cmpD.jpg'); o=Image.new('RGB',(a.width+b.width+40,1000)); o.paste(a,(0,0)); o.paste(b,(a.width+40,0)); o.save('cmp1.jpg',quality=90)
a,b=Image.open('cmpLh.jpg'),Image.open('cmpDh.jpg'); w=max(a.width,b.width); o=Image.new('RGB',(w,2010)); o.paste(a,(0,0)); o.paste(b,(0,1010)); o.resize((w*3//4,1507)).save('cmp2.jpg',quality=90)"
