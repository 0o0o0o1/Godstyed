# 무기별 1~6단계 한 줄 사진(great_line.py)을 위아래로 쌓아 한 장으로.   python all_line.py <나온 jpg> <한 줄 jpg…>
import sys
from PIL import Image, ImageDraw, ImageFont
I = [Image.open(f).convert('RGB') for f in sys.argv[2:]]; H = 1050; I = [i.resize((round(i.width * H / i.height), H), 3) for i in I]; W = max(i.width for i in I) + 60; o = Image.new('RGB', (W, len(I) * (H + 50) + 30), I[0].getpixel((4, 4))); d = ImageDraw.Draw(o)
for k, i in enumerate(I):
    y = 20 + k * (H + 50); o.paste(i, ((W - i.width) // 2, y))
    if k: d.line([(60, y - 26), (W - 60, y - 26)], fill=(58, 52, 74), width=2)
o.save(sys.argv[1], quality=90); print(o.size)
