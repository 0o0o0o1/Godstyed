#!/bin/bash
# 공장 보스 v3 텍스처 다섯 묶음을 셋씩 나눠 굽기:  bash scripts/foreman3_all.sh [크기 1024]
cd "$(dirname "$0")/.."; export FM_SIZE=${1:-1024}; B=/d/Programs/Blender/blender.exe
bk(){ $B -b -t 5 exports/foreman3/fm3.blend --python-exit-code 1 --python scripts/foreman3_tex.py -- bake "$@" 2>&1 | grep --line-buffered -E "^BAKED|Error|line "; }
( bk Cab Legs & bk Chassis Boom & bk Man & wait ) | python scripts/progress.py pipe "공장 보스 텍스처" --total 20 --match "^BAKED (\S+)"
