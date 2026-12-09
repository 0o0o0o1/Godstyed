#!/bin/sh
# Town2 블록아웃 생성 → 주석 뺀 실행본 → 모델 에셋 갱신 (Studio 에서 LoadAsset 으로 받아 실행, 인수인계 0-19 참고)
cd "$(dirname "$0")/.." && python scripts/town2_layout.py | tail -1 && python scripts/town2_blockout.py | tail -1 && python - <<'PY'
s=open('exports/town2_blockout.lua',encoding='utf-8').read().split('\n')
o=[l.strip() for l in s if l.strip() and not (l.strip().startswith('--') and not l.strip().startswith('--['))]
open('exports/town2_blockout_min.lua','w',encoding='utf-8').write('\n'.join(o))
PY
python scripts/upload_luau.py Town2Builder exports/town2_blockout_min.lua
