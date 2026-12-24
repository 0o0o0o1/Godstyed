# 폭발 연출 모듈 네 개를 한 묶음으로 그룹에 올림 → Studio 에서 lookdev_setup.lua 가 받아 넣음.
#   $env:ROBLOX_API_KEY=[Environment]::GetEnvironmentVariable('ROBLOX_API_KEY','User'); python scripts/rapier_fx/studio/upload.py
import os, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); C = os.path.join(R, 'scripts', 'packages', 'Controllers')
s = ''.join('--@@@' + n + '\n' + open(os.path.join(C, f), encoding='utf-8').read() for n, f in (('FrostBurst', 'Vfx_FrostBurst.lua'), ('Data', 'Vfx_FrostBurst_Data.lua'), ('Preview', 'Vfx_FrostBurst_Preview.lua'), ('Swarm', 'Vfx_FrostBurst_Swarm.lua')))
p = os.path.join(R, 'exports', 'rapier_fx', 'bundle.lua'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(s)
sys.exit(subprocess.call([sys.executable, os.path.join(R, 'scripts', 'upload_luau.py'), 'FrostBurst', p]))
