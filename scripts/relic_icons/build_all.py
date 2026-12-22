# 성유물 17개(라이트 제외) + 공격 아이콘 22개 모두 만들기 → exports/icons/rune3d/{Relic,Skill}_<id>.png, 모아 보기 _all.png  (돌은 run.sh 로 먼저)
import os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import runes, finish
SETS = {'TwoHandedLight': runes.LIGHT, **runes.SETS}
def job(t): what, k, r = t; return finish.relic(k, r) if what == 'relic' else finish.skill(k, r)
def sheet():
    c, L = 190, 150; W = Image.new('RGB', (L + c * 10 + 30, c * 5 + 60), (24, 26, 32)); d = ImageDraw.Draw(W); F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', s); d.text((L + 330, 12), '공격(스킬) 아이콘', font=F(28), fill=(255, 226, 120)); d.text((L + c * 5 + 380, 12), '성유물 아이콘', font=F(28), fill=(255, 226, 120))
    rows = [('라이트', 'TwoHandedLight'), ('헤비', 'TwoHandedHeavy'), ('창', 'Polearm'), ('단검', 'Dagger'), ('한손·공용', None)]
    for y, (nm, k) in enumerate(rows):
        d.text((16, 60 + y * c + 75), nm, font=F(24), fill=(255, 226, 120)); L2 = SETS[k] if k else ['holy_sunfire', 'judgment_halo']
        for j, r in enumerate(L2):
            for p, x, s in ((os.path.join(finish.OUT, f'Skill_{r}.png'), L + j * c, 150), (os.path.join(finish.OUT, '..' if k == 'TwoHandedLight' else '.', f'Relic_{r}.png'), L + 30 + (5 + j) * c, 186)): im = Image.open(p).convert('RGBA').resize((s, s), Image.LANCZOS); W.paste(im, (x + (c - s) // 2, 60 + y * c + (c - s) // 2), im)
    W.save(os.path.join(finish.OUT, '_all.png'))
if __name__ == '__main__':
    J = [('skill', k, r) for k, v in SETS.items() for r in v] + [('relic', k, r) for k, v in runes.SETS.items() for r in v]
    from progress import Progress
    with Pool(6) as p, Progress('아이콘 만들기', len(J)) as g:
        for i in p.imap_unordered(job, J): g.step(os.path.basename(i))
    sheet(); print(len(J), 'OK')
