# 확정된 언커먼(small)·데이사이드(grand) 덩어리가 마지막 커밋과 글자까지 같은지.   python burst_same.py [커밋]
import os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); F = 'scripts/packages/Controllers/Vfx_FrostBurst_Data.lua'
old = subprocess.run(['git', '-C', R, 'show', (sys.argv[1] if len(sys.argv) > 1 else 'HEAD') + ':' + F], capture_output=True).stdout.decode('utf-8').replace('\r\n', '\n'); new = open(os.path.join(R, F), encoding='utf-8').read()
cut = lambda s, k: re.search(r'\n\t%s = \{\n.*?\n\t\},' % k, s, re.S).group(0)
for k in ('small', 'grand'): print(k, '같음' if cut(old, k) == cut(new, k) else '*** 다름 ***', len(cut(new, k)))
