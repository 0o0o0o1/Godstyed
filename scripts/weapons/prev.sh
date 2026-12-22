#!/bin/bash
# 여섯 자루 한 번에 미리 보기 → exports/weapons/all_<이름>.jpg   사용: prev.sh <이름> [배율] [샘플] [zc,h]
B=/d/Programs/Blender/blender.exe; cd /d/god/exports/weapons
for t in ${TIERS:-1 2 3 4 5 6}; do (timeout 240 $B -b --factory-startup -P D:/god/scripts/weapons/${SRC:-sword_free}.py -- $t preview D:/god/exports/weapons/p$t.png ${2:-.6} ${3:-12} $4 > log$t.txt 2>&1) & done; wait
grep -h "TRIS\|Error\|HIDE" log[1-6].txt | cut -c1-200 | head -20
python - "$1" ${TIERS:-1 2 3 4 5 6} <<'P'
import sys
from PIL import Image
I=[Image.open(f'p{t}.png').convert('RGB') for t in sys.argv[2:]]; o=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I))); x=0
for i in I: o.paste(i,(x,0)); x+=i.width
o.save(f'all_{sys.argv[1]}.jpg',quality=92)
P
