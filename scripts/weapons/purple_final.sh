#!/bin/bash
# 보라 무기 견본 두 장: purple_final.sh <sword_scythe|sword_great> <파일 이름> <레전더리 제목> <데이사이드 제목> [배율] [샘플]
cd /d/god/scripts/weapons; export SRC=$1 ENV=.16 BG=.006,.004,.012 BLOOM=1; TIERS="3 6 7 8" bash prev.sh vf1 ${5:-.75} ${6:-9} >/dev/null; TIERS="1 2 4 5" bash prev.sh vf2 ${5:-.75} ${6:-9} | tail -8; cd /d/god/exports/weapons; grep -h "Error" -B5 log[1-8].txt | cut -c1-300 | head -14; S=../../scripts/weapons/two_sheet.py
python $S p3.png p1.png p2.png p7.png "$3" "레전더리" "$2_레전더리.jpg"; python $S p6.png p4.png p5.png p8.png "$4" "데이사이드" "$2_데이사이드.jpg"
python -c "
import sys
from PIL import Image
a,b=[Image.open(f'{sys.argv[1]}_{t}.jpg') for t in ('레전더리','데이사이드')]; o=Image.new('RGB',(a.width+b.width,1500)); o.paste(a,(0,0)); o.paste(b,(a.width,0)); o.resize((o.width*3//5,900),3).save('cmp3.jpg',quality=90); print(o.size)" "$2"
