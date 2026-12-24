# 저장소 원본과 마을 편집본이 같은지 볼 때: 끝 빈 줄을 뺀 길이와 합. (Studio 쪽은 town_install.lua 가 같은 식으로 셈)   python checksum.py [git 커밋]
import os, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); C = 'scripts/packages/'
for n, f in (('FrostBurst', 'Controllers/Vfx_FrostBurst.lua'), ('Data', 'Controllers/Vfx_FrostBurst_Data.lua'), ('Preview', 'Controllers/Vfx_FrostBurst_Preview.lua'), ('Swarm', 'Controllers/Vfx_FrostBurst_Swarm.lua'), ('SwarmState', 'Services/Skill_SwarmState.lua'), ('OneHanded', 'Services/Skill_Weapons_OneHanded.lua'), ('OneHandedSkills', 'Shared/Skills_OneHandedSkills.lua')):
    if len(sys.argv) > 1: b = subprocess.run(['git', '-C', R, 'show', sys.argv[1] + ':' + C + f], capture_output=True).stdout
    else: b = open(os.path.join(R, C, f), 'rb').read()
    b = b.replace(b'\r\n', b'\n').rstrip(); h = 0
    for c in b: h = (h * 31 + c) % 4294967291
    print(n, len(b), h)
