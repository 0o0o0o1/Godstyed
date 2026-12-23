# 사용자가 보낸 사진과 나란히: python hammer_cmp.py <렌더 png> <L|D> <앞|옆|비스듬> <나온 이름> [머리만]
import sys
from PIL import Image
f, g, v, out = sys.argv[1:5]; R = Image.open(f'D:/god/exports/weapons/ref/hammer_{g}.png').convert('RGB'); head = len(sys.argv) > 5
B = {('L', '앞'): (825, 240, 1060, 1222), ('L', '옆'): (1075, 215, 1178, 1222), ('L', '비스듬'): (230, 5, 815, 1300), ('D', '앞'): (798, 278, 1035, 1070), ('D', '옆'): (1056, 238, 1190, 1064), ('D', '비스듬'): (220, 5, 815, 1292)}[g, v]
if head: B = {('L', '앞'): (825, 240, 1060, 480), ('D', '앞'): (798, 278, 1035, 500), ('L', '비스듬'): (270, 5, 815, 560), ('D', '비스듬'): (290, 5, 815, 560)}[g, v]
a = R.crop(B); b = Image.open(f).convert('RGB'); bb = b.convert('L').point(lambda q: 255 * (q > 30)).getbbox(); b = b if head else b.crop(bb); h = 1000; a = a.resize((round(a.width * h / a.height), h), 3); b = b.resize((round(b.width * h / b.height), h), 3); o = Image.new('RGB', (a.width + b.width + 20, h)); o.paste(a, (0, 0)); o.paste(b, (a.width + 20, 0)); o.save(out, quality=90); print(o.size)
