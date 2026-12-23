# 견본과 게임용을 나란히: python gcmp.py <나올 jpg> <견본 이름 em6> <게임 이름 ge6>
import sys, os
from PIL import Image
W='D:/god/exports/weapons/'; H=1150; o=[]
for v in (0,3):
    if not os.path.exists(f'{W}{sys.argv[2]}_{v}.png'): continue
    for n in sys.argv[2:4]: i=Image.open(f'{W}{n}_{v}.png').convert('RGB'); i=i.resize((round(i.width*H/i.height),H),3); o.append(i.crop((int(i.width*(.22 if v==0 else .15)),0,int(i.width*(.80 if v==0 else .85)),H)))
r=Image.new('RGB',(sum(i.width for i in o),H)); x=0
for i in o: r.paste(i,(x,0)); x+=i.width
r.save(W+sys.argv[1],quality=90); print(r.size)
