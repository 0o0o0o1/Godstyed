#!/bin/bash
# 대검: 5단계는 처음 사진, 6단계 칼날은 "파쇄검" 사진과 나란히.  great_check.sh [배율] [샘플]
cd /d/god/scripts/weapons; export SRC=sword_great ENV=.16 BG=.006,.004,.012; TIERS="1 4 7 8" bash prev.sh g1 ${1:-.5} ${2:-5} | grep -v "TRIS [2356]"; cd /d/god/exports/weapons; grep -h "Error" -B6 log[1478].txt | cut -c1-300 | head -24
C=../../scripts/weapons/glow_cmp.py; python $C ref/great5_up.png gc5.jpg p1.png p7.png & python $C ref/breaker_blade.png gc6b.jpg p4.png p8.png & wait
