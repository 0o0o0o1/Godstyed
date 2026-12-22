#!/bin/bash
# 구역 만들고 올리기: bash scripts/zones/build.sh <이름> [noup]   (Blender 짓기·검사 → 성공하면 모델+코드 올림)
cd /d/god; L=exports/zones/$1_build.log
timeout 280 /d/Programs/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python D:/god/scripts/zones/z_$1.py -- export > $L 2>&1; r=$?
grep -v "^Blender\|^$\|Read pre\|FBX\|^{\|export finished" $L | cut -c1-220 | tail -32
if [ $r != 0 ] || ! grep -q "내보냄" $L; then echo "실패 — 올리지 않음"; exit 1; fi
[ "$2" = noup ] || python scripts/zones/make_place.py $1
