# 한 자루 굽고 견본과 나란히: bash game_one.sh <코드> <단계> <게임 이름> <견본 그림 이름> [그림 크기] [샘플] → exports/weapons/chk_<견본 이름>.jpg  (메모리가 적어 한 번에 하나씩만)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 ENV=.16 BG=.006,.004,.012; B=/d/Programs/Blender/blender.exe
timeout 280 $B -b --factory-startup --python-exit-code 1 -P game_bake.py -- $1 $2 $3 ${5:-2048} ${6:-5} 15000 2>&1 | grep "안팎\|보이는 면만\|줄임\|GB .*끝\|Error\|line" | cut -c1-200
for v in 0 3; do rm -f ../../exports/weapons/g_$4_$v.png; V=$v timeout 80 $B -b --factory-startup --python-exit-code 1 -P game_view.py -- $1 $2 $3 D:/god/exports/weapons/g_$4_$v.png .7 6 2>&1 | grep "Error\|line"; done
python gcmp.py chk_$4.jpg $4 g_$4 && echo "끝 $3"
