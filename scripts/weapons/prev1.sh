#!/bin/bash
# 한손무기 빨리 보기: prev1.sh <파일 이름 one_*> <짧은 이름> "<단계들>" "<방향들>" [배율] [샘플]   → exports/weapons/<짧은 이름><단계>_<방향>.png
cd /d/god/scripts/weapons; W=/d/god/exports/weapons; export ENV=.16 BG=.006,.004,.012; for v in $4; do for t in $3; do (V=$v timeout ${LIM:-100} /d/Programs/Blender/blender.exe -b --factory-startup -P $1.py -- $t preview D:/god/exports/weapons/$2${t}_$v.png ${5:-.6} ${6:-6} > $W/$2log$t$v.txt 2>&1) & done; done; wait
for t in $3; do for v in $4; do grep -h "TRIS\|Error" $W/$2log$t$v.txt | cut -c1-240; done; done | sort -u
