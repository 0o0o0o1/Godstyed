# 검은 그림자로 보기: python sil.py <나올 jpg> <높이> <그림 이름…>  → 폰 크기에서 모양만으로 무엇인지 읽히는지 확인
import sys
import numpy as np
from PIL import Image
W = 'D:/god/exports/weapons/'; H = int(sys.argv[2]); L = []
for f in sys.argv[3:]:
    i = Image.open(W + f + '.png').convert('RGB'); a = np.asarray(i, int); m = np.abs(a - a[4, 4]).max(2) > 5; ys, xs = np.where(m); i = Image.fromarray(np.where(m, 0, 255).astype('uint8')).crop((xs.min() - 8, ys.min() - 8, xs.max() + 8, ys.max() + 8)); L.append(i.resize((round(i.width * H / i.height), H), 3))
o = Image.new('L', (sum(i.width + 40 for i in L), H + 40), 255); x = 20
for i in L: o.paste(i, (x, 20)); x += i.width + 40
o.save(W + sys.argv[1], quality=90); print(o.size)
