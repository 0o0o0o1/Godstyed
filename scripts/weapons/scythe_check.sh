#!/bin/bash
# 보라 무기 앞모습+머리 → 사진과 비교.  scythe_check.sh <sword_scythe|sword_great> <scythe|great> [배율] [샘플]
cd /d/god/scripts/weapons; export SRC=$1 ENV=${ENV:-.16} BG=.006,.004,.012; TIERS="1 4 7 8" bash prev.sh vc ${3:-.55} ${4:-6} | grep -v "TRIS [2356]"; cd /d/god/exports/weapons; grep -h "Error" -B5 log[1478].txt | cut -c1-300 | head -14
for t in "5 1 7" "6 4 8"; do set -- $t $2 $2; python ../../scripts/weapons/glow_cmp.py ref/$4$1_up.png vc$1.jpg p$2.png p$3.png; set -- x $4; done
