#!/bin/bash
# 사용자 사진 무기 세 종류의 5단계(레전더리)·6단계(데이사이드)를 한 줄로 → exports/weapons/여섯자루_한줄.jpg.   lineup.sh [배율] [샘플]
cd /d/god/scripts/weapons; W=/d/god/exports/weapons; export BG=.006,.004,.012; K=${1:-.9}; N=${2:-10}
while read -r w e; do SRC=$w ENV=$e TIERS="1 4" bash prev.sh ln $K $N </dev/null | grep "Error"; cp $W/p1.png $W/ln_${w}_5.png; cp $W/p4.png $W/ln_${w}_6.png; done <<'L'
sword_hammer .35
sword_scythe .16
sword_great .16
L
python lineup.py
