#!/bin/bash
# 1~4단계 그리기 → exports/weapons/<PRE><단계>_<방향>.png.   [SRC=sword_scythe_low PRE=scy | SRC=sword_axe PRE=axe] great_low.sh "<방향: 0 앞 1 옆 2 비스듬 3 확대>" [배율] [샘플] ["단계들"]     기본 = 대검(sword_great_low, low)  망치 = SRC=sword_hammer_low PRE=ham
B=/d/Programs/Blender/blender.exe; cd /d/god/exports/weapons; export ENV=.16 BG=.006,.004,.012; S=${SRC:-sword_great_low}; P=${PRE:-low}; rm -f ${P}log*.txt
N=$(( $(wc -w <<<"${1:-0}") * $(wc -w <<<"${4:-1 2 3 4}") )); { for v in ${1:-0}; do for t in ${4:-1 2 3 4}; do (V=$v timeout 200 $B -b --factory-startup -P D:/god/scripts/weapons/$S.py -- $t preview D:/god/exports/weapons/$P${t}_$v.png ${2:-.55} ${3:-6} > ${P}log${t}_$v.txt 2>&1; echo "끝 $t단계 방향$v") & done; done; wait; } | python ../../scripts/progress.py pipe "무기 그리기" --total $N --match "^끝 (.*)" >/dev/null
grep -h "TRIS" ${P}log?_${1:0:1}.txt; grep -h "Error" -B5 ${P}log*.txt | cut -c1-260 | head -20
