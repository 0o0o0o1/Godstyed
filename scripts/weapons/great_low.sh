#!/bin/bash
# 대검 1~4단계 그리기 → exports/weapons/low<단계>_<방향>.png.   great_low.sh "<방향: 0 앞 1 옆 2 비스듬 3 확대>" [배율] [샘플] ["단계들"]
B=/d/Programs/Blender/blender.exe; cd /d/god/exports/weapons; export ENV=.16 BG=.006,.004,.012
for v in ${1:-0}; do for t in ${4:-1 2 3 4}; do (V=$v timeout 200 $B -b --factory-startup -P D:/god/scripts/weapons/sword_great_low.py -- $t preview D:/god/exports/weapons/low${t}_$v.png ${2:-.55} ${3:-6} > lowlog${t}_$v.txt 2>&1) & done; done; wait
grep -h "TRIS" lowlog?_${1:0:1}.txt; for f in lowlog*.txt; do grep -l "Error" $f; done; grep -h "Error" -B5 lowlog*.txt | cut -c1-260 | head -20
