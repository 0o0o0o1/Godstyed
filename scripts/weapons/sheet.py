# 견본 한 장으로: python sheet.py <all_이름.jpg> <나온 파일> [grid]
import sys
from PIL import Image, ImageDraw, ImageFont
i = Image.open(sys.argv[1]); n = 6; w = i.width // n; h = i.height; grid = len(sys.argv) > 3; c = 3 if grid else 6; r = n // c; k = w / 520; H = int(112 * k * (1.3 if grid else 1)); o = Image.new('RGB', (w * c, (h + H) * r), (43, 45, 49)); d = ImageDraw.Draw(o)
f = lambda s, b=1: ImageFont.truetype('C:/Windows/Fonts/malgun%s.ttf' % ('bd' if b else ''), int(s * k * (1.3 if grid else 1)))
for t, (a, b) in enumerate((('커먼', '주워 만든 고철 날'), ('언커먼', '날을 갈고 칼등 보강'), ('레어', '톱니와 가드 날개'), ('에픽', '긴 톱니와 반쪽 손 보호대'), ('레전더리', '검은 강철과 완성된 가드'), ('데이사이드', '괴물 이빨과 뿔'))):
    x, y = t % c * w, t // c * (h + H); o.paste(i.crop((t * w, 0, t * w + w, h)), (x, y + H)); d.text((x + w / 2, y + H * .36), a, font=f(42), fill=(236, 234, 228), anchor='mm'); d.text((x + w / 2, y + H * .80), b, font=f(27, 0), fill=(168, 166, 160), anchor='mm')
o.save(sys.argv[2], quality=93); print(o.size)
