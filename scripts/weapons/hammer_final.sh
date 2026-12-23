#!/bin/bash
# 망치 여덟 장 → 사용자 사진과 비교(cmp1·cmp2) + 견본 두 장
cd /d/god/scripts/weapons; export ENV=${ENV:-.45}; bash hammer_check.sh ${1:-.8} ${2:-10}; export SRC=sword_hammer BG=.012,.012,.013; TIERS="1 2 4 5" bash prev.sh hf .8 ${2:-10} >/dev/null; cd /d/god/exports/weapons; S=../../scripts/weapons/two_sheet.py
python $S p3.png p1.png p2.png p7.png "전쟁 망치" "레전더리" 망치_레전더리.jpg; python $S p6.png p4.png p5.png p8.png "전쟁 망치" "데이사이드" 망치_데이사이드.jpg
